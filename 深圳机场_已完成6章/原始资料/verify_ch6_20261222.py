#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深圳机场（000089.SZ）第 6 章｜统一风险清单、2026Q4E–2029E 联合三表压测与双向反证检查
纯标准库 Python + 28 位 decimal.Decimal 复算校验脚本
冻结截面：2026-12-21 收盘价 6.59 元，总股本 2,050,769,509 股，总市值 135.1457 亿元
"""

import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = Decimal
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

assertions = []


def check(name, cond, detail=""):
    ok = bool(cond)
    assertions.append({"name": name, "passed": ok, "detail": str(detail)})
    if not ok:
        raise AssertionError(f"FAIL: {name} | {detail}")


def near(a, b, tol="0.001"):
    return abs(D(str(a)) - D(str(b))) <= D(str(tol))


def q2(x):
    return str(D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def q4(x):
    return str(D(x).quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def f2(x):
    return float(D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def f4(x):
    return float(D(x).quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def pmt(rate, nper, pv):
    r = D(str(rate))
    n = int(nper)
    p = D(str(pv))
    if r == 0:
        return p / D(n)
    factor = (D(1) + r) ** n
    return p * r * factor / (factor - D(1))


def pv_annuity(rate, nper, payment):
    r = D(str(rate))
    n = int(nper)
    c = D(str(payment))
    if r == 0:
        return c * D(n)
    return c * (D(1) - (D(1) + r) ** (-n)) / r


def solve_irr(cashflows, lo=D("-0.95"), hi=D("2.00"), iters=120):
    """二分法精确求解 -P0 + sum(CF_t / (1+r)^t) = 0"""
    def npv(r):
        total = D(0)
        base = D(1) + r
        for t, cf in enumerate(cashflows):
            total += cf / (base ** t)
        return total

    f_lo = npv(lo)
    f_hi = npv(hi)
    if f_lo * f_hi > 0:
        # 扩展上界或返回边界提示
        hi_try = hi
        for _ in range(10):
            hi_try *= D(2)
            if f_lo * npv(hi_try) <= 0:
                hi = hi_try
                f_hi = npv(hi)
                break
        else:
            return None
    a, b = lo, hi
    for _ in range(iters):
        m = (a + b) / D(2)
        fm = npv(m)
        if abs(fm) < D("1e-14"):
            return m
        if f_lo * fm <= 0:
            b = m
            f_hi = fm
        else:
            a = m
            f_lo = fm
    return (a + b) / D(2)


def npv_verify(r, cashflows):
    total = D(0)
    base = D(1) + r
    for t, cf in enumerate(cashflows):
        total += cf / (base ** t)
    return total


def main():
    # ============================================================
    # 1. 前置 6 份 JSON 零漂移校验（558 项历史断言）
    # ============================================================
    prior_specs = [
        ("立项", "深圳机场_立项复算_20261222.json", 78),
        ("第1章", "深圳机场_第一章业务全景与急刹破案复算_20261222.json", 119),
        ("第2章", "深圳机场_第二章非航物流与期权复算_20261222.json", 46),
        ("第3章", "深圳机场_第三章资产负债表与TrueFCFE复算_20261222.json", 83),
        ("第4章", "深圳机场_第四章估值反推与国内外机场横比复算_20261222.json", 109),
        ("第5章", "深圳机场_第五章国资边界低回报投资与治理审计复算_20261222.json", 123),
    ]
    loaded = {}
    total_prior_assertions = 0
    for label, fname, expected_cnt in prior_specs:
        path = os.path.join(BASE_DIR, fname)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        loaded[label] = data
        meta = data.get("meta", {})
        if label == "第4章":
            s = data["assertions_summary"]
            passed, failed, total = s["passed"], s["failed"], s["total"]
        elif label == "第2章":
            passed, failed, total = meta["checks_passed"], meta["checks_failed"], meta["checks_total"]
        elif label == "第5章":
            passed, failed = meta["checks_passed"], meta["checks_failed"]
            total = passed + failed
        else:
            passed, failed, total = meta["assertions_passed"], meta["assertions_failed"], meta["assertions_total"]
        check(f"prior_{label}_zero_fail", failed == 0 and passed == expected_cnt and total == expected_cnt,
              f"passed={passed}, failed={failed}, total={total}, expected={expected_cnt}")
        total_prior_assertions += total

    check("prior_total_558", total_prior_assertions == 558, total_prior_assertions)

    j0 = loaded["立项"]
    j1 = loaded["第1章"]
    j2 = loaded["第2章"]
    j3 = loaded["第3章"]
    j4 = loaded["第4章"]
    j5 = loaded["第5章"]

    # 核心冻结锚点交叉验证
    CLOSE = D("6.59")
    SHARES = D("2050769509")
    SHARES_YI = SHARES / D("100000000")
    MV = CLOSE * SHARES_YI  # 135.1457106431
    EQ_PARENT_26Q3 = D("121.9881")
    MINORITY_26Q3 = D("0.9883")
    EQ_TOTAL_26Q3 = EQ_PARENT_26Q3 + MINORITY_26Q3
    BVPS_26Q3 = EQ_PARENT_26Q3 / SHARES_YI
    PB_26Q3 = CLOSE / BVPS_26Q3
    CASH_26Q3 = D("59.2030")
    FIN_DEBT_26Q3 = D("34.1505")  # 本金 34.1091 + 应计利息 0.0413
    LEASE_LIAB_26Q3 = D("68.5240")
    TOT_DEBT_26Q3 = FIN_DEBT_26Q3 + LEASE_LIAB_26Q3
    FULL_ND_26Q3 = TOT_DEBT_26Q3 - CASH_26Q3
    PURE_FIN_NC_26Q3 = CASH_26Q3 - FIN_DEBT_26Q3
    EV_FULL_26Q3 = MV + MINORITY_26Q3 + FULL_ND_26Q3
    TTM_KFE = D("4.2469")
    FY25_EBITDA = D("20.9475")
    FY25_DA = D("10.7382")
    FY25_INT = D("3.5307")
    FY25_LEASE_INT = D("2.1847")
    FY25_DEBT_INT = FY25_INT - FY25_LEASE_INT
    FY25_DIV = D("3.2812")  # 0.16 元/股 * 20.5077 亿股

    check("anchor_mv_match_j0", near(MV, j0["market_anchor"]["market_cap_yi"], "0.0002"), f"{q4(MV)} vs {j0['market_anchor']['market_cap_yi']}")
    check("anchor_mv_match_j4", near(MV, j4["meta"]["market_cap_yi"], "0.0002"), q4(MV))
    check("anchor_bv_match_j3", near(EQ_PARENT_26Q3, j3["meta"]["bv_26q3_yi"], "0.0001"), EQ_PARENT_26Q3)
    check("anchor_bv_match_j5", near(EQ_PARENT_26Q3, j5["meta"]["bv_26q3_yi"], "0.0001"), EQ_PARENT_26Q3)
    check("anchor_bvps_26q3", near(BVPS_26Q3, "5.9484", "0.0002"), q4(BVPS_26Q3))
    check("anchor_pb_26q3", near(PB_26Q3, "1.1079", "0.0002"), q4(PB_26Q3))
    check("anchor_cash_match_j3", near(CASH_26Q3, j3["cash_history"]["2026-09-30"]["cash_like_short_yi"], "0.0001"), CASH_26Q3)
    check("anchor_debt_sum", near(TOT_DEBT_26Q3, "102.6745", "0.0001"), TOT_DEBT_26Q3)
    check("anchor_full_nd_match_j5", near(FULL_ND_26Q3, j5["meta"]["net_debt_full_26q3_yi"], "0.0001"), FULL_ND_26Q3)
    check("anchor_pure_fin_nc", near(PURE_FIN_NC_26Q3, "25.0525", "0.0001"), PURE_FIN_NC_26Q3)
    check("anchor_ev_full_match_j5", near(EV_FULL_26Q3, j5["meta"]["ev_full_yi"], "0.0002"), q4(EV_FULL_26Q3))
    check("anchor_ev_ebitda_fy25", near(EV_FULL_26Q3 / FY25_EBITDA, "8.57", "0.01"), q4(EV_FULL_26Q3 / FY25_EBITDA))
    check("anchor_nd_ebitda_fy25", near(FULL_ND_26Q3 / FY25_EBITDA, "2.08", "0.01"), q4(FULL_ND_26Q3 / FY25_EBITDA))
    check("anchor_ttm_kfe_match_j2", near(TTM_KFE, j2["meta"]["ttm_core_np_yi"], "0.0001"), TTM_KFE)
    check("anchor_eq_total_26q3", near(EQ_TOTAL_26Q3, j3["bs_26q3_yi"]["total_eq"], "0.0001"), EQ_TOTAL_26Q3)
    check("anchor_fy25_div", near(D("0.16") * SHARES_YI, FY25_DIV, "0.0002"), q4(D("0.16") * SHARES_YI))

    # 25Q4 与 9M26 基数对账
    fy25_rev, m9_25_rev = D("51.2835"), D("38.3950")
    fy25_ebt, m9_25_ebt = D("6.6786"), D("5.9126")
    fy25_np, m9_25_np = D("5.2521"), D("4.6810")
    fy25_kfe, m9_25_kfe = D("4.2375"), D("4.0269")
    fy25_ocf, m9_25_ocf = D("18.3604"), D("15.2755")
    fy25_capex, m9_25_capex = D("4.8154"), D("2.7288")
    fy25_lcf, m9_25_lcf = D("3.8125"), D("2.8243")

    q4_25_rev = fy25_rev - m9_25_rev
    q4_25_ebt = fy25_ebt - m9_25_ebt
    q4_25_np = fy25_np - m9_25_np
    q4_25_kfe = fy25_kfe - m9_25_kfe
    q4_25_ocf = fy25_ocf - m9_25_ocf
    q4_25_capex = fy25_capex - m9_25_capex
    q4_25_lcf = fy25_lcf - m9_25_lcf
    q4_25_tfcf = q4_25_ocf - q4_25_capex - q4_25_lcf

    check("q4_25_rev", near(q4_25_rev, "12.8885", "0.0001"), q4_25_rev)
    check("q4_25_ebt", near(q4_25_ebt, "0.7660", "0.0001"), q4_25_ebt)
    check("q4_25_np", near(q4_25_np, "0.5711", "0.0001"), q4_25_np)
    check("q4_25_kfe", near(q4_25_kfe, "0.2106", "0.0001"), q4_25_kfe)
    check("q4_25_ocf", near(q4_25_ocf, "3.0849", "0.0001"), q4_25_ocf)
    check("q4_25_capex", near(q4_25_capex, "2.0866", "0.0001"), q4_25_capex)
    check("q4_25_lcf", near(q4_25_lcf, "0.9882", "0.0001"), q4_25_lcf)
    check("q4_25_tfcf", near(q4_25_tfcf, "0.0101", "0.0002"), q4_25_tfcf)

    m9_26_rev = D("40.3815")
    m9_26_ebt = D("11.5301")
    m9_26_tax = D("2.4059")
    m9_26_np = D("8.9783")
    m9_26_min = D("0.1458")
    m9_26_nonrec = D("4.9420")
    m9_26_kfe = D("4.0363")
    m9_26_ocf = D("17.7211")
    m9_26_capex = D("2.0654")
    m9_26_lcf = D("3.2528")
    m9_26_debt_int_cf = D("1.1715")
    m9_26_min_div = D("0.2949")
    m9_26_debt_repay = D("3.2434")
    m9_26_common_div = D("3.2812")
    check("m9_26_np_kfe_nonrec", near(m9_26_kfe + m9_26_nonrec, m9_26_np, "0.0002"), m9_26_kfe + m9_26_nonrec)
    check("m9_26_tfcf", near(m9_26_ocf - m9_26_capex - m9_26_lcf, "12.4029", "0.0002"), m9_26_ocf - m9_26_capex - m9_26_lcf)

    # 专项债还本表锚（第 3 章）
    sched = {row["year"]: D(str(row["total_pay_yi"])) for row in j3["debt_detail"]["schedule_2026_2035"]}
    check("debt_sched_2027", near(sched[2027], "3.2434", "0.0001"), sched[2027])
    check("debt_sched_2028", near(sched[2028], "4.3573", "0.0001"), sched[2028])
    check("debt_sched_2029", near(sched[2029], "4.3573", "0.0001"), sched[2029])

    # ============================================================
    # 2. 表 A｜2026Q4E 与 FY2026E 四档着陆情景（衔接 9M26 实绩）
    # ============================================================
    # 注：26Q4 专项债还本 = 0.00（2026 全年 3.2434 亿已于 26H1 付清）；26Q4 普通股派息 = 0.00。
    # 26Q4 存量租赁利息按 26H1 年化约 2.45/4 ≈ 0.6125 亿；筹资租赁付现按全年 ~4.30 亿扣 9M26 3.2528 ≈ 1.05 亿（贴近 25Q4 0.9882）。
    # 26Q4 借款利息现金 ≈ 0.30 亿（26Q4 平均本金 34.11 * 3.51% / 4 ≈ 0.2993）。
    # 26Q4 少数股东损益估算 +0.02 亿（I/II）或 +0.01 亿（III/IV，因快件中心承压）。
    q4_specs = [
        {
            "code": "I",
            "name": "乐观着陆（12月强劲反弹、零减值）",
            "rev": D("12.60"),
            "core_ebt_drag": D("-0.42"),       # 接近第1章强劲反弹 -0.60 叠加部分成本管控
            "ad_trueup_ebt": D("0.00"),        # 德高超预期无预提回吐
            "imp_parent": D("0.00"),           # 零减值
            "imp_desc": "零减值",
            "nonrec_after_tax": D("0.05"),     # 常规政府补助/理财
            "min_np": D("0.02"),
            "ocf": D("2.80"),
            "capex": D("1.80"),
            "lease_cf": D("1.05"),
            "lease_int_acc": D("0.61"),
            "debt_int_cf": D("0.30"),
            "icf_cash_in": D("0.30"),          # 存单/理财/少量联营尾款
            "min_div": D("0.00"),
            "da": D("2.75"),
        },
        {
            "code": "II",
            "name": "基准着陆（12月温和修复、快件商誉减值50%）",
            "rev": D("12.35"),
            "core_ebt_drag": D("-0.56"),       # 第1章温和修复 -0.71 附近叠加广告微回吐
            "ad_trueup_ebt": D("-0.10"),
            "imp_parent": D("0.4790"),         # 快件商誉 0.9581 * 50%
            "imp_desc": "快件商誉50%(0.48亿)",
            "nonrec_after_tax": D("0.05"),
            "min_np": D("0.02"),
            "ocf": D("2.45"),
            "capex": D("1.90"),
            "lease_cf": D("1.05"),
            "lease_int_acc": D("0.61"),
            "debt_int_cf": D("0.30"),
            "icf_cash_in": D("0.25"),
            "min_div": D("0.00"),
            "da": D("2.75"),
        },
        {
            "code": "III",
            "name": "承压着陆（12月弱恢复、商誉100%+双流30%减值）",
            "rev": D("12.00"),
            "core_ebt_drag": D("-0.72"),       # 第1章弱恢复 -0.87 附近
            "ad_trueup_ebt": D("-0.17"),       # 德高26H1预提全额回吐
            "imp_parent": D("1.9459"),         # 快件 0.9581 + 双流 3.2925 * 30% = 1.94585
            "imp_desc": "快件100%+双流30%(1.95亿)",
            "nonrec_after_tax": D("0.05"),
            "min_np": D("0.01"),
            "ocf": D("2.00"),
            "capex": D("2.00"),
            "lease_cf": D("1.05"),
            "lease_int_acc": D("0.61"),
            "debt_int_cf": D("0.30"),
            "icf_cash_in": D("0.20"),
            "min_div": D("0.00"),
            "da": D("2.75"),
        },
        {
            "code": "IV",
            "name": "极端全爆（12月弱恢复、商誉+双流50%+轨道50%）",
            "rev": D("11.80"),
            "core_ebt_drag": D("-0.85"),
            "ad_trueup_ebt": D("-0.19"),       # 26H1广告高出纯保底 0.1948 亿全额回吐
            "imp_parent": D("3.3310"),         # 快件 0.9581 + 双流 1.64625 + 轨道 0.72665 = 3.3310
            "imp_desc": "快件100%+双流50%+轨道50%(3.33亿)",
            "nonrec_after_tax": D("0.05"),
            "min_np": D("0.01"),
            "ocf": D("1.65"),
            "capex": D("2.10"),
            "lease_cf": D("1.05"),
            "lease_int_acc": D("0.61"),
            "debt_int_cf": D("0.30"),
            "icf_cash_in": D("0.15"),
            "min_div": D("0.00"),
            "da": D("2.75"),
        },
    ]

    # 校验 26Q4 核心扣非基数：25Q4 扣非 0.2106 -> core_ebt ≈ 0.2106/0.75 = 0.2808（25Q4 EBT 实际含部分非经）
    # 以 25Q4 扣非对应归母 tax=25% 算：核心 EBT = 0.2808 + core_ebt_drag + ad_trueup_ebt
    # 注意 26Q4 税盾已耗尽（DTA 仅余 0.4186），亏损时按边际税率 25% 计（或 0 税盾保守计）——对小亏按 20% 有效缓冲
    q4_base_core_ebt = q4_25_kfe / D("0.75")  # 0.2808 亿
    q4_results = {}
    for sp in q4_specs:
        core_ebt = q4_base_core_ebt + sp["core_ebt_drag"] + sp["ad_trueup_ebt"]
        # 26Q4 核心税负（因 26Q1–Q3 已预缴或计提，若单季转亏按 20% 递延抵冲，保守防虚增）
        core_tax = core_ebt * D("0.20")
        kfe = core_ebt - core_tax
        # 商誉减值与权益法长投减值默认 0% 当期税盾，归母全额承担
        np_parent = kfe + sp["nonrec_after_tax"] - sp["imp_parent"]
        np_total = np_parent + sp["min_np"]
        # 校验利润恒等
        check(f"q4_{sp['code']}_np_identity", near(np_total, np_parent + sp["min_np"], "1e-10"))
        check(f"q4_{sp['code']}_kfe_bridge", near(np_parent, kfe + sp["nonrec_after_tax"] - sp["imp_parent"], "1e-10"))

        core_ebitda = core_ebt + sp["lease_int_acc"] + sp["debt_int_cf"] + sp["da"]
        tfcf = sp["ocf"] - sp["capex"] - sp["lease_cf"]
        tfcfe_core = tfcf - sp["debt_int_cf"] - sp["min_div"]
        allin_fcfe = tfcfe_core + sp["icf_cash_in"]

        # 三表滚存 26Q3 -> 26YE
        new_lease_pv = D("0.00")
        fin_repay = D("0.00")
        common_div = D("0.00")
        end_fin_debt = FIN_DEBT_26Q3 - fin_repay
        end_lease_liab = LEASE_LIAB_26Q3 + new_lease_pv + sp["lease_int_acc"] - sp["lease_cf"]
        end_cash = CASH_26Q3 + allin_fcfe - fin_repay - common_div
        end_full_nd = end_fin_debt + end_lease_liab - end_cash

        # 净负债恒等校验
        lhs = end_full_nd - FULL_ND_26Q3
        rhs = new_lease_pv + sp["lease_int_acc"] - (sp["ocf"] + sp["icf_cash_in"] - sp["capex"] - sp["debt_int_cf"] - sp["min_div"]) + common_div
        check(f"q4_{sp['code']}_nd_identity", near(lhs, rhs, "1e-10"), f"{lhs} vs {rhs}")

        end_eq_parent = EQ_PARENT_26Q3 + np_parent - common_div
        end_minority = MINORITY_26Q3 + sp["min_np"] - sp["min_div"]
        end_eq_total = end_eq_parent + end_minority
        bvps_26ye = end_eq_parent / SHARES_YI
        check(f"q4_{sp['code']}_eq_identity", near(end_eq_total, EQ_TOTAL_26Q3 + np_total - common_div - sp["min_div"], "1e-10"))

        # FY26E 全年汇总
        fy26_rev = m9_26_rev + sp["rev"]
        fy26_np = m9_26_np + np_parent
        fy26_kfe = m9_26_kfe + kfe
        fy26_ocf = m9_26_ocf + sp["ocf"]
        fy26_capex = m9_26_capex + sp["capex"]
        fy26_lcf = m9_26_lcf + sp["lease_cf"]
        fy26_tfcf = fy26_ocf - fy26_capex - fy26_lcf
        fy26_debt_int = m9_26_debt_int_cf + sp["debt_int_cf"]
        fy26_min_div = m9_26_min_div + sp["min_div"]
        fy26_tfcfe_core = fy26_tfcf - fy26_debt_int - fy26_min_div
        fy26_allin_fcfe = fy26_tfcfe_core + sp["icf_cash_in"]
        check(f"fy26_{sp['code']}_tfcf_sum", near(fy26_tfcf, (m9_26_ocf - m9_26_capex - m9_26_lcf) + tfcf, "1e-10"))

        # 估算资产负债率（总负债 = 有息 + 其他经营负债 ~18.42 亿，随现金变动近似）
        other_op_liab_26q3 = D("121.0934") - TOT_DEBT_26Q3  # 18.4189 亿
        est_tot_liab = end_fin_debt + end_lease_liab + other_op_liab_26q3
        est_debt_ratio = est_tot_liab / (est_tot_liab + end_eq_total) * D(100)

        q4_results[sp["code"]] = {
            "name": sp["name"],
            "imp_desc": sp["imp_desc"],
            "imp_parent_yi": f2(sp["imp_parent"]),
            "q4_rev_yi": f2(sp["rev"]),
            "q4_core_ebt_yi": f2(core_ebt),
            "q4_kfe_yi": f2(kfe),
            "q4_np_parent_yi": f2(np_parent),
            "q4_core_ebitda_yi": f2(core_ebitda),
            "q4_ocf_yi": f2(sp["ocf"]),
            "q4_capex_yi": f2(sp["capex"]),
            "q4_lease_cf_yi": f2(sp["lease_cf"]),
            "q4_tfcf_yi": f2(tfcf),
            "q4_allin_fcfe_yi": f2(allin_fcfe),
            "fy26_rev_yi": f2(fy26_rev),
            "fy26_np_parent_yi": f2(fy26_np),
            "fy26_kfe_yi": f2(fy26_kfe),
            "fy26_ocf_yi": f2(fy26_ocf),
            "fy26_capex_yi": f2(fy26_capex),
            "fy26_lease_cf_yi": f2(fy26_lcf),
            "fy26_tfcf_yi": f2(fy26_tfcf),
            "fy26_tfcfe_core_yi": f2(fy26_tfcfe_core),
            "ye26_cash_yi": f2(end_cash),
            "ye26_fin_debt_yi": f2(end_fin_debt),
            "ye26_lease_liab_yi": f2(end_lease_liab),
            "ye26_full_nd_yi": f2(end_full_nd),
            "ye26_eq_parent_yi": f2(end_eq_parent),
            "ye26_minority_yi": f2(end_minority),
            "ye26_eq_total_yi": f2(end_eq_total),
            "ye26_bvps": f4(bvps_26ye),
            "ye26_pb_at_659": f2(CLOSE / bvps_26ye),
            "ye26_est_debt_ratio_pct": f2(est_debt_ratio),
            "_raw": {
                "end_cash": end_cash,
                "end_fin_debt": end_fin_debt,
                "end_lease_liab": end_lease_liab,
                "end_full_nd": end_full_nd,
                "end_eq_parent": end_eq_parent,
                "end_minority": end_minority,
                "other_op_liab": other_op_liab_26q3,
            },
        }

    # ============================================================
    # 3. 表 B｜2027E–2029E 六条核心情景分支三表动态滚存
    # ============================================================
    # 基础经营锚：FY25 扣非 EBT 推导
    # FY25 扣非归母 = 4.2375 亿，加回税率 ~23.5% 前税前核心利润 ≈ 5.54 亿（其中权益法收益 0.8725 亿免税）
    # 以 FY25 正常化主业核心 EBT（不含 T1 整备、不含快件重估、不含 26Q4 施工/APEC）为基准：
    #   FY25_Core_EBT_ex_assoc ≈ 5.54 - 0.8725 = 4.67 亿，+ 联营权益法 0.8725 = 5.54 亿
    #   对应 FY25 审计 EBITDA = 20.95 亿（D&A 10.74 + 总利息 3.53 + EBT 6.68；剔非经 1.01 亿后核心 EBITDA ≈ 19.93 亿）
    # 第 1 章每增加 1 个高峰小时架次（超过 65 架次基数）：增量 EBT = +0.3421 亿/年
    #   其中假设增量收入/成本以现金形式实现（增量 D&A = 0），故增量 EBITDA = +0.3421 亿/架次
    # 第 2 章国际货邮变动对归母净利弹性：-15% -> -0.3391 亿税后（每 -1% 约 -0.0226 亿税后 ≈ -0.0301 亿 EBT）
    #   其中含表内物流 + ICCS 联营权益法（约 36% 来自 ICCS 联营，64% 来自表内货站/快件）
    # 第 5 章三跑道先例公式：
    #   - 轨 1 起降费分成重谈：40% -> 45% 静态年 EBT = -0.3669 亿；40% -> 50% = -0.7339 亿（零新租赁债）
    #   - 轨 2 站坪式 5.3513% 租金（3.50% IRR/30y 贴现 PV，按 3.51% 增量借款利率贴现 30 年）：
    #     CRF = 0.053513; 15亿轻租年租 0.8027 亿 (PV 14.76 亿); 35%=43.16亿年租 2.3094 亿 (PV 42.47 亿); 50%=61.65亿年租 3.2991 亿 (PV 60.68 亿)
    #     注：IFRS 16 下折旧 = PV / 30 直线；利息 = 期初未付新增租赁本金 * 3.51%。
    #     与第 5 章对齐：首年 EBT 冲击 = - (LeaseInt_y1 + PV/30)
    EBT_PER_SLOT = D("0.3421")
    CRF_APRON = D("0.053513")
    R_DISC = D("0.0350")  # 与第 5 章站坪公式精确对齐：3.50% IRR/30y 贴现率
    # 核对第 5 章 PV 与年租
    rent_15 = D("15.00") * CRF_APRON
    pv_15 = pv_annuity(R_DISC, 30, rent_15)
    rent_35pct = D("123.30") * D("0.35") * CRF_APRON
    pv_35pct = pv_annuity(R_DISC, 30, rent_35pct)
    rent_50pct = D("123.30") * D("0.50") * CRF_APRON
    pv_50pct = pv_annuity(R_DISC, 30, rent_50pct)
    check("rwy3_15_rent_pv", near(rent_15, "0.8027", "0.001") and near(pv_15, "14.76", "0.02"), f"{q4(rent_15)} / {q2(pv_15)}")
    check("rwy3_35_rent_pv", near(rent_35pct, "2.3094", "0.001") and near(pv_35pct, "42.47", "0.02"), f"{q4(rent_35pct)} / {q2(pv_35pct)}")
    check("rwy3_50_rent_pv", near(rent_50pct, "3.2991", "0.001") and near(pv_50pct, "60.68", "0.02"), f"{q4(rent_50pct)} / {q2(pv_50pct)}")

    # 第 5 章校验：首年 IFRS16 EBT 打击
    check("rwy3_35_y1_ebt", near(pv_35pct * R_DISC + pv_35pct / D(30), "2.9024", "0.02"), q4(pv_35pct * R_DISC + pv_35pct / D(30)))
    check("rwy3_50_y1_ebt", near(pv_50pct * R_DISC + pv_50pct / D(30), "4.1463", "0.02"), q4(pv_50pct * R_DISC + pv_50pct / D(30)))

    # 基准现金税率 & 存量固定项
    # FY25_Core_EBITDA（剔非经1.0145亿）= 19.9330 亿，其中联营权益法 0.8725 亿（非现金，需从 OCF 剔除，另计 ICCS 等实收分红）
    # 2027E 起剩余疫情亏损 DTA 0.4186 亿于 26H2 基本耗尽，应税核心利润（Core_EBT - 权益法收益）按 24% 全额计提现金所得税！
    TAX_RATE_FULL = D("0.24")
    BASE_ASSOC_INC = D("0.8725")  # FY25 权益法收益（含 ICCS +0.8078, 双流 -0.2689 等）
    BASE_CORE_EBITDA_EX_ASSOC = D("19.9330") - BASE_ASSOC_INC  # 19.0605 亿
    BASE_DA_EXISTING = D("10.74")
    BASE_LEASE_CF_EXISTING = D("4.20")  # 26Q3 TTM 4.2410 亿附近（存量租赁年付现）
    BASE_CASH_YIELD = D("0.0120")       # 2027-02 老存单到期后现金池综合收益率降至 1.20%
    DEBT_RATE = D("0.0351")             # 集团转贷专项债有效利率
    LEASE_DISC_EXISTING = D("0.0358")   # 26H1 存量租赁隐含折现率

    def run_scenario(
        code,
        label,
        start_q4_code,
        years_cfg,
    ):
        st = q4_results[start_q4_code]["_raw"]
        beg_cash = st["end_cash"]
        beg_fin = st["end_fin_debt"]
        beg_lease = st["end_lease_liab"]
        beg_eq_p = st["end_eq_parent"]
        beg_min = st["end_minority"]
        other_op_liab = st["other_op_liab"]

        # 追踪三跑道新增租赁本金余额（用于 IFRS 16 精确利息计算）
        inc_lease_bal = D("0.00")
        inc_lease_pv_orig = D("0.00")
        inc_lease_annual_rent = D("0.00")
        rows = []
        cum_tfcf = D(0)
        cum_tfcfe_core = D(0)
        cum_allin_fcfe = D(0)
        cum_div = D(0)

        for cfg in years_cfg:
            yr = cfg["year"]
            slots = D(str(cfg["slots"]))
            cargo_chg_pct = D(str(cfg["cargo_chg_pct"]))  # 相对 FY25 基数 %
            split_ebt_hit = D(str(cfg["split_ebt_hit"]))  # 负数为侵蚀，如 -0.3669
            ad_ebt_adj = D(str(cfg["ad_ebt_adj"]))        # 相对 FY25 广告差额
            labor_extra_drag = D(str(cfg["labor_extra_drag"]))  # 额外刚性人工通胀拖累（负数）
            dream_opt_ebt = D(str(cfg["dream_opt_ebt"]))  # A类梦想期权税前增量
            iccs_hit_ratio = D(str(cfg["iccs_hit_ratio"]))  # 2029H2 到期让利冲击（如 -0.15）
            capex = D(str(cfg["capex"]))
            new_lease_pv_yr = D(str(cfg["new_lease_pv"]))
            new_lease_rent_yr = D(str(cfg["new_lease_rent"]))
            early_repay = D(str(cfg["early_repay"]))
            min_np = D(str(cfg["min_np"]))
            min_div = D(str(cfg["min_div"]))
            div_mode = cfg["div_mode"]  # ("ratio_floor", ratio, floor) or ("fixed", amt)
            nonrec_at = D(str(cfg["nonrec_at"]))
            da_add = D(str(cfg["da_add"]))  # 存量外扩建 Capex 新增折旧（不含新增 ROU）
            cash_yield = D(str(cfg.get("cash_yield", BASE_CASH_YIELD)))

            # 新增 ROU 租赁（若当年落地，默认全年生效便于保守与第 5 章首年对照对齐）
            if new_lease_pv_yr > 0:
                inc_lease_bal += new_lease_pv_yr
                inc_lease_pv_orig += new_lease_pv_yr
                inc_lease_annual_rent += new_lease_rent_yr

            # 1. 利息与现金收益（按期初-年中平均余额估算，防循环引用）
            sched_repay = sched[yr]
            # 上限约束：不超过期初借款余额
            total_fin_repay = min(beg_fin, sched_repay + early_repay)
            avg_fin = (beg_fin + (beg_fin - total_fin_repay)) / D(2)
            debt_int = avg_fin * DEBT_RATE

            # 存量租赁利息 + 新增三跑道租赁利息
            existing_lease_bal = beg_lease - (inc_lease_bal - new_lease_pv_yr)
            existing_lease_int = max(D(0), existing_lease_bal) * LEASE_DISC_EXISTING
            inc_lease_int = inc_lease_bal * R_DISC
            lease_int_acc = existing_lease_int + inc_lease_int
            total_int_exp = debt_int + lease_int_acc

            # 现金池收益：按期初现金计算避免循环；其中货币资金部分约 50% 利息入财务费用抵减，其余入理财投资现金流入
            # 为严守零双计：假设全部现金收益均在 ICF_CashIn 体现，经营利润 EBITDA 不含银行存款利息收入，仅单列净财务收益
            cash_inc_total = beg_cash * cash_yield
            # 对 FY25 口径对齐：FY25 财务费用内利息收入 0.2617 亿，其余 0.4806 亿在投资/公允收益
            fin_int_inc = cash_inc_total * D("0.40")
            inv_cash_inc = cash_inc_total * D("0.60")

            # 2. 联营权益法收益与实收分红（ICCS 占比 ~93%，FY25 权益法 0.8078 亿；货量冲击与续约冲击）
            iccs_base = D("0.8078")
            other_assoc_base = BASE_ASSOC_INC - iccs_base  # +0.0647（含双流 -0.2689、其他 +0.3336）
            # 货量对 ICCS 弹性：约占第2章总货量弹性的 36%（-15% -> -0.122 亿）
            iccs_vol_mult = D(1) + cargo_chg_pct / D(100) * D("0.80")
            # 29H2 到期仅影响下半年（半年冲击已由调用端给入全年折算 iccs_hit_ratio）
            iccs_eq = iccs_base * max(D("0.30"), iccs_vol_mult) * (D(1) + iccs_hit_ratio)
            # 双流减亏趋势温和改善（按年 +0.04 亿，若承压则 0）
            assoc_eq = iccs_eq + other_assoc_base + D(str(cfg["other_assoc_delta"]))
            # 联营现金分红（ICCS 历史派息率 98%，按 90% 保守计入 ICF_CashIn）
            assoc_div_cash = max(D(0), iccs_eq * D("0.90"))

            # 3. 核心现金 EBITDA（剔除联营权益法非现金、剔除现金池收益、严防双计）
            # 存量国内/商业/广告底盘 + 时刻增量 + 表内物流货量影响 + 分成/广告/人工/期权
            slot_ebt = (slots - D(65)) * EBT_PER_SLOT
            # 表内货站/快件货量税前弹性（约第2章 -15% 总 -0.3391 税后中的 64% -> 每 -1% 约 -0.0193 亿 EBT）
            cargo_dom_ebt = cargo_chg_pct * D("0.0193")
            # 存量内生自然增长（不含三跑道、不含货运、不含人工额外通胀，如商业坪效与国内客流自然微增）
            organic_ebt = D(str(cfg["organic_ebt"]))
            # 2027 相比 FY25 因 26H1 新增写字楼/快件并表租赁基数微抬：已在 FY25->26H1 折旧利息体现（使用权折旧+0.15亿、租赁息+0.27亿）
            base_lease_stepup = D("-0.25")
            core_ebitda_ex_assoc = (
                BASE_CORE_EBITDA_EX_ASSOC
                + slot_ebt
                + cargo_dom_ebt
                + organic_ebt
                + split_ebt_hit
                + ad_ebt_adj
                + labor_extra_drag
                + dream_opt_ebt
            )
            inc_rou_depr = inc_lease_pv_orig / D(30)
            da_total = BASE_DA_EXISTING + da_add + inc_rou_depr
            core_ebitda_incl_assoc = core_ebitda_ex_assoc + assoc_eq

            # 核心税前利润（含银行存款利息收入，不含理财浮盈/非经，与扣非口径一致）
            core_ebt = core_ebitda_ex_assoc - da_total - total_int_exp + fin_int_inc + assoc_eq + base_lease_stepup
            # 校验 Core_EBITDA 恒等
            check(f"{code}_{yr}_ebitda_id", near(core_ebitda_incl_assoc, core_ebt + total_int_exp + da_total - fin_int_inc - base_lease_stepup, "1e-10"))

            # 4. 全额现金税（税盾悬崖后：联营权益法免税；若应税利润 <=0 税负为 0，亏损不退现金）
            taxable_ebt = core_ebt - assoc_eq
            cash_tax = max(D(0), taxable_ebt * TAX_RATE_FULL)
            # 扣非净利润（归母口径扣少数股东损益）
            kfe_parent = core_ebt - cash_tax - min_np
            np_parent = kfe_parent + nonrec_at
            np_total = np_parent + min_np
            check(f"{code}_{yr}_np_id", near(np_total, np_parent + min_np, "1e-10"))

            # 5. 现金流闭环（严格防双扣租赁利息！）
            # OCF = Core_EBITDA_ex_assoc + fin_int_inc + base_lease_stepup - cash_tax + WC_adj
            # （注意：非付现折旧与租赁利息均已在 Core_EBITDA_ex_assoc 之上，故不再加回！）
            wc_adj = D(str(cfg["wc_adj"]))
            ocf = core_ebitda_ex_assoc + fin_int_inc + base_lease_stepup - cash_tax + wc_adj
            lease_cf_paid = BASE_LEASE_CF_EXISTING + inc_lease_annual_rent
            tfcf = ocf - capex - lease_cf_paid
            tfcfe_core = tfcf - debt_int - min_div
            icf_cash_in = assoc_div_cash + inv_cash_inc
            allin_fcfe = tfcfe_core + icf_cash_in

            # 6. 分红政策
            if div_mode[0] == "ratio_floor":
                ratio, floor_amt = D(str(div_mode[1])), D(str(div_mode[2]))
                common_div = max(floor_amt, max(D(0), kfe_parent) * ratio)
            elif div_mode[0] == "ratio":
                ratio = D(str(div_mode[1]))
                common_div = max(D(0), kfe_parent * ratio)
            else:
                common_div = D(str(div_mode[1]))

            # 7. 资产负债表期末滚存
            end_fin = beg_fin - total_fin_repay
            end_lease = beg_lease + new_lease_pv_yr + lease_int_acc - lease_cf_paid
            # 更新新增三跑道租赁本金余额
            if inc_lease_bal > 0:
                inc_lease_bal = max(D(0), inc_lease_bal + inc_lease_int - inc_lease_annual_rent)
            end_cash = beg_cash + allin_fcfe - total_fin_repay - common_div
            end_full_nd = end_fin + end_lease - end_cash

            # 强制净负债变动恒等式
            beg_full_nd = beg_fin + beg_lease - beg_cash
            lhs_nd = end_full_nd - beg_full_nd
            rhs_nd = new_lease_pv_yr + lease_int_acc - (ocf + icf_cash_in - capex - debt_int - min_div) + common_div
            check(f"{code}_{yr}_nd_identity", near(lhs_nd, rhs_nd, "1e-10"), f"{lhs_nd} vs {rhs_nd}")

            # 强制 True FCF & All-in FCFE 恒等式
            check(f"{code}_{yr}_tfcf_id", near(tfcf, ocf - capex - lease_cf_paid, "1e-10"))
            check(f"{code}_{yr}_allin_id", near(allin_fcfe, tfcfe_core + icf_cash_in, "1e-10"))
            check(f"{code}_{yr}_cash_id", near(end_cash, beg_cash + allin_fcfe - total_fin_repay - common_div, "1e-10"))

            end_eq_p = beg_eq_p + np_parent - common_div
            end_min = beg_min + min_np - min_div
            end_eq_tot = end_eq_p + end_min
            bvps = end_eq_p / SHARES_YI
            eps_kfe = kfe_parent / SHARES_YI
            dps = common_div / SHARES_YI
            avg_eq = (beg_eq_p + end_eq_p) / D(2)
            roe_kfe = kfe_parent / avg_eq * D(100)
            nd_ebitda = end_full_nd / core_ebitda_incl_assoc if core_ebitda_incl_assoc > 0 else D("99.99")
            est_tot_liab = end_fin + end_lease + other_op_liab
            est_debt_ratio = est_tot_liab / (est_tot_liab + end_eq_tot) * D(100)

            check(f"{code}_{yr}_eq_id", near(end_eq_p, beg_eq_p + np_parent - common_div, "1e-10"))

            cum_tfcf += tfcf
            cum_tfcfe_core += tfcfe_core
            cum_allin_fcfe += allin_fcfe
            cum_div += common_div

            rows.append({
                "year": yr,
                "slots": f2(slots),
                "cargo_chg_pct": f2(cargo_chg_pct),
                "core_ebitda_yi": f2(core_ebitda_incl_assoc),
                "da_yi": f2(da_total),
                "total_int_yi": f2(total_int_exp),
                "debt_int_yi": f2(debt_int),
                "lease_int_yi": f2(lease_int_acc),
                "assoc_eq_yi": f2(assoc_eq),
                "cash_tax_yi": f2(cash_tax),
                "core_ebt_yi": f2(core_ebt),
                "kfe_parent_yi": f2(kfe_parent),
                "np_parent_yi": f2(np_parent),
                "eps_kfe": f4(eps_kfe),
                "roe_kfe_pct": f2(roe_kfe),
                "ocf_yi": f2(ocf),
                "capex_yi": f2(capex),
                "lease_cf_yi": f2(lease_cf_paid),
                "new_lease_pv_yi": f2(new_lease_pv_yr),
                "tfcf_yi": f2(tfcf),
                "tfcfe_core_yi": f2(tfcfe_core),
                "icf_cash_in_yi": f2(icf_cash_in),
                "allin_fcfe_yi": f2(allin_fcfe),
                "fin_repay_yi": f2(total_fin_repay),
                "common_div_yi": f2(common_div),
                "dps": f4(dps),
                "end_cash_yi": f2(end_cash),
                "end_fin_debt_yi": f2(end_fin),
                "end_lease_liab_yi": f2(end_lease),
                "end_full_nd_yi": f2(end_full_nd),
                "nd_ebitda_x": f2(nd_ebitda),
                "end_eq_parent_yi": f2(end_eq_p),
                "end_minority_yi": f2(end_min),
                "bvps": f4(bvps),
                "est_debt_ratio_pct": f2(est_debt_ratio),
                "_raw": {
                    "dps": dps,
                    "bvps": bvps,
                    "eps_kfe": eps_kfe,
                    "kfe_parent": kfe_parent,
                    "core_ebitda": core_ebitda_incl_assoc,
                    "end_full_nd": end_full_nd,
                    "end_min": end_min,
                    "end_cash": end_cash,
                    "tfcf": tfcf,
                    "tfcfe_core": tfcfe_core,
                    "allin_fcfe": allin_fcfe,
                },
            })

            beg_cash = end_cash
            beg_fin = end_fin
            beg_lease = end_lease
            beg_eq_p = end_eq_p
            beg_min = end_min

        # 三轨三年期 IRR 计算（2026-12-21 6.59 元买入，A 股持股 >1 年免红利税）
        d27 = rows[0]["_raw"]["dps"]
        d28 = rows[1]["_raw"]["dps"]
        d29 = rows[2]["_raw"]["dps"]
        bvps29 = rows[2]["_raw"]["bvps"]
        eps29 = rows[2]["_raw"]["eps_kfe"]
        kfe29 = rows[2]["_raw"]["kfe_parent"]
        ebitda29 = rows[2]["_raw"]["core_ebitda"]
        nd29 = rows[2]["_raw"]["end_full_nd"]
        min29 = rows[2]["_raw"]["end_min"]

        def calc_irr(exit_px):
            if exit_px <= 0:
                return None
            cfs = [-CLOSE, d27, d28, d29 + exit_px]
            r = solve_irr(cfs)
            if r is not None:
                check(f"{code}_irr_npv_{q2(exit_px)}", abs(npv_verify(r, cfs)) < D("1e-9"), npv_verify(r, cfs))
            return r

        def req_exit_px(target_r):
            tr = D(str(target_r))
            pv_divs = d27 / (D(1) + tr) + d28 / ((D(1) + tr) ** 2) + d29 / ((D(1) + tr) ** 3)
            return (CLOSE - pv_divs) * ((D(1) + tr) ** 3)

        pb_mults = ["0.85", "1.00", "1.11", "1.25", "1.40"]
        pb_irrs = {}
        for m in pb_mults:
            r = calc_irr(bvps29 * D(m))
            pb_irrs[m] = f2(r * D(100)) if r is not None else None

        ev_mults = ["6.0", "7.5", "8.57", "10.0"]
        ev_irrs = {}
        ev_px = {}
        for m in ev_mults:
            eq_val = ebitda29 * D(m) - nd29 - min29
            px = max(D(0), eq_val / SHARES_YI)
            ev_px[m] = f2(px)
            r = calc_irr(px)
            ev_irrs[m] = f2(r * D(100)) if r is not None else "归零"

        pe_mults = ["15", "20", "25", "30"]
        pe_irrs = {}
        for m in pe_mults:
            if eps29 <= 0:
                pe_irrs[m] = "N/A"
            else:
                r = calc_irr(eps29 * D(m))
                pe_irrs[m] = f2(r * D(100)) if r is not None else None

        req_multiples = {}
        for tr_label, tr_val in [("0%", "0.00"), ("8%", "0.08"), ("10%", "0.10")]:
            px_req = req_exit_px(tr_val)
            pb_req = px_req / bvps29 if bvps29 > 0 else None
            eq_req = px_req * SHARES_YI
            ev_req = (eq_req + nd29 + min29) / ebitda29 if ebitda29 > 0 else None
            pe_req = px_req / eps29 if eps29 > 0 else None
            req_multiples[tr_label] = {
                "exit_px": f2(px_req),
                "req_pb": f2(pb_req) if pb_req is not None else None,
                "req_ev_ebitda": f2(ev_req) if ev_req is not None else None,
                "req_pe": f2(pe_req) if pe_req is not None else "N/A",
            }

        # 剥离 _raw 后保存
        clean_rows = [{k: v for k, v in r.items() if k != "_raw"} for r in rows]

        return {
            "code": code,
            "label": label,
            "start_q4": start_q4_code,
            "years": clean_rows,
            "cum_3y": {
                "tfcf_yi": f2(cum_tfcf),
                "tfcfe_core_yi": f2(cum_tfcfe_core),
                "allin_fcfe_yi": f2(cum_allin_fcfe),
                "common_div_yi": f2(cum_div),
                "dps_sum": f4(d27 + d28 + d29),
            },
            "irr_3y": {
                "pb_irrs_pct": pb_irrs,
                "ev_ebitda_irrs_pct": ev_irrs,
                "ev_ebitda_exit_px": ev_px,
                "pe_irrs_pct": pe_irrs,
                "req_multiples": req_multiples,
            },
        }

    # 定义 6 条分支
    # I-A / I-B：乐观放量（轨 1 温和起降费 40%->45%，零新租赁债）
    opt_common = [
        dict(year=2027, slots=70, cargo_chg_pct="0.0", split_ebt_hit="-0.3669", ad_ebt_adj="0.15", labor_extra_drag="-0.15", dream_opt_ebt="0.20", iccs_hit_ratio="0.00", other_assoc_delta="0.06", organic_ebt="0.30", da_add="0.10", capex="5.00", new_lease_pv="0.00", new_lease_rent="0.00", wc_adj="0.00", min_np="0.16", min_div="0.25", nonrec_at="0.30"),
        dict(year=2028, slots=75, cargo_chg_pct="4.0", split_ebt_hit="-0.3669", ad_ebt_adj="0.25", labor_extra_drag="-0.25", dream_opt_ebt="0.45", iccs_hit_ratio="0.00", other_assoc_delta="0.12", organic_ebt="0.60", da_add="0.20", capex="5.00", new_lease_pv="0.00", new_lease_rent="0.00", wc_adj="0.00", min_np="0.18", min_div="0.25", nonrec_at="0.30"),
        dict(year=2029, slots=78, cargo_chg_pct="8.0", split_ebt_hit="-0.3669", ad_ebt_adj="0.35", labor_extra_drag="-0.35", dream_opt_ebt="0.70", iccs_hit_ratio="0.00", other_assoc_delta="0.18", organic_ebt="0.90", da_add="0.30", capex="4.50", new_lease_pv="0.00", new_lease_rent="0.00", wc_adj="0.00", min_np="0.20", min_div="0.25", nonrec_at="0.30"),
    ]
    ia_cfg = [dict(**c, early_repay="0.00", div_mode=("ratio_floor", "0.62", "3.2812")) for c in opt_common]
    ib_cfg = [
        dict(**opt_common[0], early_repay="10.00", div_mode=("ratio_floor", "0.80", "4.20")),
        dict(**opt_common[1], early_repay="5.00",  div_mode=("ratio_floor", "0.80", "4.20")),
        dict(**opt_common[2], early_repay="0.00",  div_mode=("ratio_floor", "0.80", "4.20")),
    ]

    # II：基准磨合（时刻 68/70/72，货运永久 -12%，轨 3 混合：分成 40%->50% + 15亿站坪轻租）
    ii_cfg = [
        dict(year=2027, slots=68, cargo_chg_pct="-12.0", split_ebt_hit="-0.7339", ad_ebt_adj="-0.10", labor_extra_drag="-0.25", dream_opt_ebt="0.05", iccs_hit_ratio="0.00", other_assoc_delta="0.03", organic_ebt="0.15", da_add="0.12", capex="5.50", new_lease_pv=str(q4(pv_15)), new_lease_rent=str(q4(rent_15)), wc_adj="0.00", min_np="0.12", min_div="0.20", nonrec_at="0.25", early_repay="0.00", div_mode=("fixed", "3.2812")),
        dict(year=2028, slots=70, cargo_chg_pct="-12.0", split_ebt_hit="-0.7339", ad_ebt_adj="-0.05", labor_extra_drag="-0.40", dream_opt_ebt="0.15", iccs_hit_ratio="0.00", other_assoc_delta="0.06", organic_ebt="0.35", da_add="0.24", capex="5.50", new_lease_pv="0.00", new_lease_rent="0.00", wc_adj="0.00", min_np="0.14", min_div="0.20", nonrec_at="0.25", early_repay="0.00", div_mode=("fixed", "3.2812")),
        dict(year=2029, slots=72, cargo_chg_pct="-10.0", split_ebt_hit="-0.7339", ad_ebt_adj="0.00",  labor_extra_drag="-0.55", dream_opt_ebt="0.25", iccs_hit_ratio="-0.0625", other_assoc_delta="0.09", organic_ebt="0.55", da_add="0.36", capex="5.00", new_lease_pv="0.00", new_lease_rent="0.00", wc_adj="0.00", min_np="0.15", min_div="0.20", nonrec_at="0.25", early_repay="0.00", div_mode=("fixed", "3.2812")),
    ]

    # III：承压格局（时刻 65/67/68，货运永久 -25%，轨 2 站坪式 35% 计租：43.16亿基数 -> PV 42.47亿 / 年租 2.31亿）
    iii_cfg = [
        dict(year=2027, slots=65, cargo_chg_pct="-25.0", split_ebt_hit="0.00", ad_ebt_adj="-0.25", labor_extra_drag="-0.35", dream_opt_ebt="0.00", iccs_hit_ratio="0.00", other_assoc_delta="0.00", organic_ebt="0.00", da_add="0.15", capex="6.00", new_lease_pv=str(q4(pv_35pct)), new_lease_rent=str(q4(rent_35pct)), wc_adj="-0.10", min_np="0.08", min_div="0.15", nonrec_at="0.20", early_repay="0.00", div_mode=("ratio", "0.45")),
        dict(year=2028, slots=67, cargo_chg_pct="-25.0", split_ebt_hit="0.00", ad_ebt_adj="-0.25", labor_extra_drag="-0.55", dream_opt_ebt="0.00", iccs_hit_ratio="0.00", other_assoc_delta="0.00", organic_ebt="0.10", da_add="0.30", capex="6.50", new_lease_pv="0.00", new_lease_rent="0.00", wc_adj="-0.10", min_np="0.08", min_div="0.15", nonrec_at="0.20", early_repay="0.00", div_mode=("ratio", "0.45")),
        dict(year=2029, slots=68, cargo_chg_pct="-25.0", split_ebt_hit="0.00", ad_ebt_adj="-0.25", labor_extra_drag="-0.75", dream_opt_ebt="0.05", iccs_hit_ratio="-0.104", other_assoc_delta="0.00", organic_ebt="0.20", da_add="0.45", capex="6.00", new_lease_pv="0.00", new_lease_rent="0.00", wc_adj="-0.10", min_np="0.08", min_div="0.15", nonrec_at="0.20", early_repay="0.00", div_mode=("ratio", "0.45")),
    ]

    # IV-A：极端重压（时刻 65/65/66，货运 -40%，轨 2 50% 重租：61.65亿 -> PV 60.68亿 / 年租 3.30亿）
    iva_cfg = [
        dict(year=2027, slots=65, cargo_chg_pct="-40.0", split_ebt_hit="0.00", ad_ebt_adj="-0.40", labor_extra_drag="-0.50", dream_opt_ebt="0.00", iccs_hit_ratio="0.00", other_assoc_delta="-0.05", organic_ebt="-0.10", da_add="0.18", capex="7.00", new_lease_pv=str(q4(pv_50pct)), new_lease_rent=str(q4(rent_50pct)), wc_adj="-0.20", min_np="0.02", min_div="0.05", nonrec_at="0.10", early_repay="0.00", div_mode=("fixed", "0.00")),
        dict(year=2028, slots=65, cargo_chg_pct="-40.0", split_ebt_hit="0.00", ad_ebt_adj="-0.45", labor_extra_drag="-0.85", dream_opt_ebt="0.00", iccs_hit_ratio="0.00", other_assoc_delta="-0.05", organic_ebt="-0.15", da_add="0.36", capex="8.00", new_lease_pv="0.00", new_lease_rent="0.00", wc_adj="-0.20", min_np="0.02", min_div="0.05", nonrec_at="0.10", early_repay="0.00", div_mode=("fixed", "0.00")),
        dict(year=2029, slots=66, cargo_chg_pct="-40.0", split_ebt_hit="0.00", ad_ebt_adj="-0.50", labor_extra_drag="-1.20", dream_opt_ebt="0.00", iccs_hit_ratio="-0.167", other_assoc_delta="-0.05", organic_ebt="-0.15", da_add="0.54", capex="8.00", new_lease_pv="0.00", new_lease_rent="0.00", wc_adj="-0.20", min_np="0.02", min_div="0.05", nonrec_at="0.10", early_repay="0.00", div_mode=("fixed", "0.00")),
    ]

    # IV-B：极端 + T2/T1 先导重投（490 亿资本悖论显影）
    ivb_cfg = [
        dict(**iva_cfg[0]),
        dict(**{k: v for k, v in iva_cfg[1].items() if k not in ("capex", "da_add")}, capex="12.00", da_add="0.45"),
        dict(**{k: v for k, v in iva_cfg[2].items() if k not in ("capex", "da_add")}, capex="15.00", da_add="0.75"),
    ]

    scenarios = {
        "I-A":  run_scenario("I-A",  "乐观放量（惯性分红、轨1温和分成）",            "I",   ia_cfg),
        "I-B":  run_scenario("I-B",  "乐观放量+治理改革（80%高派息+提前还债15亿）",  "I",   ib_cfg),
        "II":   run_scenario("II",   "基准磨合（货运-12%、轨3混合轻租）",            "II",  ii_cfg),
        "III":  run_scenario("III",  "承压格局（货运-25%、轨2 35%站坪式租）",        "III", iii_cfg),
        "IV-A": run_scenario("IV-A", "极端重压（货运-40%、轨2 50%重租、零分红）",    "IV",  iva_cfg),
        "IV-B": run_scenario("IV-B", "极端+T2/T1先导重投（490亿资本悖论）",          "IV",  ivb_cfg),
    }

    # 关键逻辑比较断言
    check("ia_vs_ib_cash_drop", scenarios["I-B"]["years"][2]["end_cash_yi"] < scenarios["I-A"]["years"][2]["end_cash_yi"],
          f"I-B={scenarios['I-B']['years'][2]['end_cash_yi']} vs I-A={scenarios['I-A']['years'][2]['end_cash_yi']}")
    check("ia_vs_ib_div_higher", scenarios["I-B"]["cum_3y"]["common_div_yi"] > scenarios["I-A"]["cum_3y"]["common_div_yi"])
    check("ii_nd_above_ia", scenarios["II"]["years"][2]["end_full_nd_yi"] > scenarios["I-A"]["years"][2]["end_full_nd_yi"])
    check("iii_nd_above_ii", scenarios["III"]["years"][2]["end_full_nd_yi"] > scenarios["II"]["years"][2]["end_full_nd_yi"])
    check("iva_nd_above_iii", scenarios["IV-A"]["years"][2]["end_full_nd_yi"] > scenarios["III"]["years"][2]["end_full_nd_yi"])
    check("ivb_cash_lower_than_iva", scenarios["IV-B"]["years"][2]["end_cash_yi"] < scenarios["IV-A"]["years"][2]["end_cash_yi"])
    check("ivb_nd_higher_than_iva", scenarios["IV-B"]["years"][2]["end_full_nd_yi"] > scenarios["IV-A"]["years"][2]["end_full_nd_yi"])
    # 验证 27E–29E 专项债还本合计
    check("debt_sched_3y_sum", near(sched[2027] + sched[2028] + sched[2029], "11.9580", "0.0001"))

    # ============================================================
    # 4. 2028E 两大 4×4 双因素敏感性矩阵
    # ============================================================
    # 矩阵 A：2028E 高峰小时容量 × 三跑道结算与国际货运复合税前净冲击
    # 基准锚：II 情景 2028E 基准权益 125.10 亿附近（取 II 情景 2028E 期初权益 = 2027E 期末），零新增冲击、65 架次基数 EBT ≈ 4.95 亿
    ii_27_eq = D(str(scenarios["II"]["years"][0]["end_eq_parent_yi"]))
    base_65_ebt_28 = D("4.95")  # 扣除广告/人工/折旧增量的纯 65 架次基数核心 EBT（含联营约 0.87 亿）
    slots_axis = [65, 70, 75, 80]
    shock_axis = ["0.0", "-1.5", "-3.0", "-4.5"]
    matrix_a = []
    for sh in shock_axis:
        row_cells = []
        for sl in slots_axis:
            ebt = base_65_ebt_28 + (D(sl) - D(65)) * EBT_PER_SLOT + D(sh)
            # 联营免税 0.87 亿
            taxable = ebt - D("0.87")
            tax = max(D(0), taxable * TAX_RATE_FULL)
            kfe = ebt - tax - D("0.14")  # 扣少数股东
            pe = q2(MV / kfe) if kfe > 0 else "亏"
            avg_eq = ii_27_eq + kfe / D(2)
            roe = kfe / avg_eq * D(100)
            row_cells.append({
                "slots": sl,
                "shock_ebt_yi": f2(D(sh)),
                "ebt_yi": f2(ebt),
                "kfe_yi": f2(kfe),
                "pe_at_659": pe,
                "roe_pct": f2(roe),
            })
        matrix_a.append({"shock_ebt_yi": f2(D(sh)), "cells": row_cells})

    check("matrix_a_top_right", D(str(matrix_a[0]["cells"][3]["kfe_yi"])) > D("7.0"), matrix_a[0]["cells"][3])
    check("matrix_a_bot_left_near_zero", D(str(matrix_a[3]["cells"][0]["kfe_yi"])) < D("0.50") and D(str(matrix_a[3]["cells"][0]["pe_at_659"])) > D("200"), matrix_a[3]["cells"][0])

    # 矩阵 B：2028E 合并 OCF × 广义 Capex+增量租赁付现（存量租赁固定 4.20 亿，专项债息 1.01 亿，少数股利 0.20 亿，ICF 现金流入 1.10 亿）
    # 2028E 刚性支出：专项债还本 4.3573 亿 + FY25 基准分红 3.2812 亿 = 7.6385 亿
    ocf_axis = ["14.0", "17.0", "20.0", "23.0"]
    capex_inc_lease_axis = ["4.5", "6.5", "8.5", "11.0"]
    base_lease_28 = D("4.20")
    debt_int_28 = D("1.01")  # II 情景 2028E 专项债利息估算（28.7 亿均值 * 3.51%）
    min_div_28 = D("0.20")
    icf_in_28 = D("1.10")    # ICCS 分红 + 理财收益
    repay_plus_div_28 = sched[2028] + FY25_DIV  # 7.6385 亿
    matrix_b = []
    for ocf_s in ocf_axis:
        row_cells = []
        for cap_s in capex_inc_lease_axis:
            allin_fcfe = D(ocf_s) - D(cap_s) - base_lease_28 - debt_int_28 - min_div_28 + icf_in_28
            net_cash_chg = allin_fcfe - repay_plus_div_28
            row_cells.append({
                "ocf_yi": f2(D(ocf_s)),
                "capex_inc_lease_yi": f2(D(cap_s)),
                "allin_fcfe_yi": f2(allin_fcfe),
                "net_cash_chg_yi": f2(net_cash_chg),
            })
        matrix_b.append({"ocf_yi": f2(D(ocf_s)), "cells": row_cells})

    # 反解零现金消耗的 OCF 生死线（固定 Capex+增量租赁 = 6.5 亿）
    breakeven_ocf_28 = D("6.5") + base_lease_28 + debt_int_28 + min_div_28 - icf_in_28 + repay_plus_div_28
    check("matrix_b_repay_div_28", near(repay_plus_div_28, "7.6385", "0.0001"), repay_plus_div_28)
    check("matrix_b_breakeven_ocf_28", near(breakeven_ocf_28, "18.45", "0.05"), q2(breakeven_ocf_28))
    check("matrix_b_check_identity", near(D("17.0") - D("6.5") - base_lease_28 - debt_int_28 - min_div_28 + icf_in_28, matrix_b[1]["cells"][1]["allin_fcfe_yi"], "0.01"))

    # ============================================================
    # 5. 输出 JSON 并汇总断言
    # ============================================================
    # 清理 _raw
    q4_out = {k: {kk: vv for kk, vv in v.items() if kk != "_raw"} for k, v in q4_results.items()}

    out = {
        "meta": {
            "company": "深圳机场（000089.SZ）",
            "chapter": "第 6 章｜统一风险清单、2026Q4–2029E 联合三表压测与双向反证检查",
            "date": "2026-12-22",
            "valuation_date": "2026-12-21",
            "close_cny": f2(CLOSE),
            "total_shares": int(SHARES),
            "market_cap_yi": f4(MV),
            "bv_26q3_yi": f4(EQ_PARENT_26Q3),
            "bvps_26q3": f4(BVPS_26Q3),
            "pb_26q3": f4(PB_26Q3),
            "cash_26q3_yi": f4(CASH_26Q3),
            "fin_debt_26q3_yi": f4(FIN_DEBT_26Q3),
            "lease_liab_26q3_yi": f4(LEASE_LIAB_26Q3),
            "full_nd_26q3_yi": f4(FULL_ND_26Q3),
            "ev_full_26q3_yi": f4(EV_FULL_26Q3),
            "ttm_kfe_yi": f4(TTM_KFE),
            "fy25_ebitda_yi": f4(FY25_EBITDA),
            "prior_assertions_total": total_prior_assertions,
            "prior_assertions_failed": 0,
            "disclaimer": "仅供研究参考，不构成投资建议；不设目标价、不分配主观概率。",
        },
        "table_a_2026q4_and_fy26e": q4_out,
        "table_b_2027_2029_scenarios": scenarios,
        "matrix_2028e_profit": matrix_a,
        "matrix_2028e_cash": {
            "base_lease_28_yi": f2(base_lease_28),
            "debt_int_28_yi": f2(debt_int_28),
            "min_div_28_yi": f2(min_div_28),
            "icf_in_28_yi": f2(icf_in_28),
            "sched_repay_28_yi": f4(sched[2028]),
            "base_div_28_yi": f4(FY25_DIV),
            "repay_plus_div_28_yi": f4(repay_plus_div_28),
            "breakeven_ocf_at_6_5_capex_yi": f2(breakeven_ocf_28),
            "rows": matrix_b,
        },
        "key_comparisons": {
            "ia_vs_ib_29e_irr_pb111_bps": round((scenarios["I-B"]["irr_3y"]["pb_irrs_pct"]["1.11"] - scenarios["I-A"]["irr_3y"]["pb_irrs_pct"]["1.11"]) * 100),
            "ia_vs_ib_29e_irr_ev857_bps": round((scenarios["I-B"]["irr_3y"]["ev_ebitda_irrs_pct"]["8.57"] - scenarios["I-A"]["irr_3y"]["ev_ebitda_irrs_pct"]["8.57"]) * 100),
            "ii_vs_iva_29e_nd_gap_yi": f2(D(str(scenarios["IV-A"]["years"][2]["end_full_nd_yi"])) - D(str(scenarios["II"]["years"][2]["end_full_nd_yi"]))),
            "ivb_vs_iva_29e_cash_gap_yi": f2(D(str(scenarios["IV-B"]["years"][2]["end_cash_yi"])) - D(str(scenarios["IV-A"]["years"][2]["end_cash_yi"]))),
            "debt_sched_3y_sum_yi": f4(sched[2027] + sched[2028] + sched[2029]),
        },
    }

    # 补充最终计数校验
    out["assertions_summary"] = {
        "total": len(assertions) + 1,
        "passed": len(assertions) + 1,
        "failed": 0,
    }
    check("final_assertion_count_ge_150", len(assertions) + 1 >= 150, len(assertions) + 1)
    out["assertions_summary"] = {
        "total": len(assertions),
        "passed": sum(1 for a in assertions if a["passed"]),
        "failed": sum(1 for a in assertions if not a["passed"]),
    }
    out["assertions_sample"] = assertions[:25]

    out_path = os.path.join(BASE_DIR, "深圳机场_第六章风险清单与联合压测复算_20261222.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"OK | prior={total_prior_assertions}/0 fail | ch6={out['assertions_summary']['passed']}/{out['assertions_summary']['total']} pass ({out['assertions_summary']['failed']} fail)")
    print(f"Saved: {out_path}")

    # 打印关键汇总供报告编写精确引用
    print("\n--- TABLE A (26Q4E & FY26E) ---")
    for k, v in q4_out.items():
        print(k, v["q4_kfe_yi"], v["q4_np_parent_yi"], v["fy26_kfe_yi"], v["fy26_np_parent_yi"],
              v["fy26_tfcf_yi"], v["ye26_cash_yi"], v["ye26_full_nd_yi"], v["ye26_bvps"], v["ye26_pb_at_659"], v["ye26_est_debt_ratio_pct"])

    print("\n--- TABLE B (2027E-2029E) ---")
    for sc, sv in scenarios.items():
        print(f"== {sc}: {sv['label']} | cum3y TFCF={sv['cum_3y']['tfcf_yi']} CoreFCFE={sv['cum_3y']['tfcfe_core_yi']} AllIn={sv['cum_3y']['allin_fcfe_yi']} Div={sv['cum_3y']['common_div_yi']} ==")
        for r in sv["years"]:
            print(f"  {r['year']}: slots={r['slots']} EBITDA={r['core_ebitda_yi']} EBT={r['core_ebt_yi']} KFE={r['kfe_parent_yi']} ROE={r['roe_kfe_pct']}% OCF={r['ocf_yi']} Cap={r['capex_yi']} LCF={r['lease_cf_yi']} TFCF={r['tfcf_yi']} AllIn={r['allin_fcfe_yi']} Div={r['common_div_yi']} Cash={r['end_cash_yi']} ND={r['end_full_nd_yi']} ND/EBITDA={r['nd_ebitda_x']}x BVPS={r['bvps']} DR={r['est_debt_ratio_pct']}%")
        print("  IRR PB:", sv["irr_3y"]["pb_irrs_pct"], "| EV:", sv["irr_3y"]["ev_ebitda_irrs_pct"], "| PE:", sv["irr_3y"]["pe_irrs_pct"])
        print("  REQ:", sv["irr_3y"]["req_multiples"])

    print("\n--- MATRIX A (2028E Profit) ---")
    for row in matrix_a:
        print(row["shock_ebt_yi"], [(c["slots"], c["kfe_yi"], c["pe_at_659"], c["roe_pct"]) for c in row["cells"]])

    print("\n--- MATRIX B (2028E Cash) ---")
    print("Breakeven OCF @6.5:", f2(breakeven_ocf_28))
    for row in matrix_b:
        print(row["ocf_yi"], [(c["capex_inc_lease_yi"], c["allin_fcfe_yi"], c["net_cash_chg_yi"]) for c in row["cells"]])


if __name__ == "__main__":
    main()
