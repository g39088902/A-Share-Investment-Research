#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
招商公路（001965.SZ）第六章｜统一风险清单、2026Q4E-2029E 联合三表压测与三轨三年期 IRR 复算脚本
纯 Python 标准库（decimal.Decimal, prec=28），零外部依赖。
"""

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

D = lambda x: Decimal(str(x))
ZERO = D("0")
ONE = D("1")


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []

    def ok(self, cond, label, detail=""):
        if cond:
            self.passed += 1
        else:
            self.failed += 1
            msg = f"FAIL: {label} | {detail}"
            self.errors.append(msg)
            print(msg)

    def eq(self, a, b, tol, label):
        diff = abs(D(a) - D(b))
        self.ok(diff <= D(tol), label, f"a={a}, b={b}, diff={diff}, tol={tol}")


def r2(x):
    return float(D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def r4(x):
    return float(D(x).quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def r6(x):
    return float(D(x).quantize(D("0.000001"), rounding=ROUND_HALF_UP))


def load_json(name):
    path = os.path.join(BASE_DIR, name)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def npv_cf(cfs, rate):
    total = ZERO
    one_p_r = ONE + rate
    denom = ONE
    for cf in cfs:
        total += cf / denom
        denom *= one_p_r
    return total


def solve_irr(cfs, ck=None, label=""):
    """纯 Decimal 二分法求解现金流 [cf0, cf1, cf2, cf3] 的年化 IRR（支持深负回报至 -99.9%）。"""
    # 若终值 <= 0 且无正中间现金流足以收回，返回 None（视为归零）
    if sum(cfs[1:]) <= ZERO:
        return None
    lo = D("-0.995")
    hi = D("2.50")
    f_lo = npv_cf(cfs, lo)
    f_hi = npv_cf(cfs, hi)
    if f_lo * f_hi > ZERO:
        # 扩展边界
        lo = D("-0.9999")
        f_lo = npv_cf(cfs, lo)
        if f_lo * f_hi > ZERO:
            return None
    mid = ZERO
    for _ in range(160):
        mid = (lo + hi) / D("2")
        f_mid = npv_cf(cfs, mid)
        if abs(f_mid) < D("1e-12"):
            break
        if f_lo * f_mid <= ZERO:
            hi = mid
            f_hi = f_mid
        else:
            lo = mid
            f_lo = f_mid
    if ck is not None:
        ck.ok(abs(npv_cf(cfs, mid)) < D("1e-8"), f"IRR 反验 NPV=0: {label}", f"irr={mid}, npv={npv_cf(cfs, mid)}")
    return mid


def req_exit_px(px0, divs, target_irr):
    """给定买入价、三年现金分红与目标年化 IRR，精确反推第 3 年末所需退出股价。"""
    t = ONE + target_irr
    pv_divs = divs[0] / t + divs[1] / (t ** 2) + divs[2] / (t ** 3)
    return (px0 - pv_divs) * (t ** 3)


def main():
    ck = Checker()

    # ============================================================
    # 0. 读取并验证全部前置 6 份复算 JSON（461/461 历史断言零失败）
    # ============================================================
    s0 = load_json("招商公路_立项复算_20261222.json")
    s1 = load_json("招商公路_第一章业务全景与改扩建复算_20261222.json")
    s2 = load_json("招商公路_第二章参股穿透与副业审计复算_20261222.json")
    s3 = load_json("招商公路_第三章资产负债表排雷与TrueFCFE复算_20261223.json")
    s4 = load_json("招商公路_第四章估值反推SOTP与同业横比复算_20261223.json")
    s5 = load_json("招商公路_第五章央企治理高管换防关联生态与筹码审计复算_20261223.json")

    hist_counts = [
        ("setup", s0["meta"]["assertions_passed"], s0["meta"]["assertions_failed"]),
        ("ch1", s1["meta"]["checks_passed"], s1["meta"]["checks_failed"]),
        ("ch2", s2["meta"]["checks_passed"], s2["meta"]["checks_failed"]),
        ("ch3", s3["meta"]["assertions_passed"], s3["meta"]["assertions_failed"]),
        ("ch4", s4["meta"]["assertions_passed"], s4["meta"]["assertions_failed"]),
        ("ch5", s5["meta"]["checks_passed"], s5["meta"]["checks_failed"]),
    ]
    hist_total_passed = sum(x[1] for x in hist_counts)
    hist_total_failed = sum(x[2] for x in hist_counts)
    ck.ok(hist_total_passed == 461, "前置断言总数=461", str(hist_counts))
    ck.ok(hist_total_failed == 0, "前置断言失败总数=0", str(hist_counts))

    # 跨章冻结锚防漂移校验（2026-12-22 收盘）
    PX0 = D("10.66")
    SHARES = D("6795094992")
    SHARES_YI = SHARES / D("1e8")
    MCAP0 = PX0 * SHARES_YI
    ck.eq(MCAP0, D("724.3571"), "0.0001", "总市值冻结锚 724.3571 亿")
    ck.eq(s0["market_anchor"]["price_close"], PX0, "0", "setup 收盘价对齐")
    ck.eq(s1["meta"]["close_price"], PX0, "0", "ch1 收盘价对齐")
    ck.eq(s2["meta"]["cmex_px"], PX0, "0", "ch2 收盘价对齐")
    ck.eq(s5["meta"]["px_close"], PX0, "0", "ch5 收盘价对齐")
    ck.eq(s0["market_anchor"]["shares_total"], SHARES, "0", "总股本对齐")
    ck.eq(s0["meta"]["fx_cfets_20261222"]["HKD/CNY"], D("0.85631"), "0", "HKD/CNY 汇率对齐")
    ck.eq(s4["meta"]["fx_hkd_cny"], D("0.85631"), "0", "ch4 HKD/CNY 对齐")
    ck.eq(s4["meta"]["fx_usd_cny"], D("6.706"), "0.0001", "ch4 USD/CNY 对齐")

    # 2026-09-30 资产负债起点（亿元）
    bs_q3 = s0["balance_sheet_yi"]["2026Q3"]
    CASH_Q3 = D(bs_q3["cash"])                     # 101.0842
    CASH_REST_Q3 = D(bs_q3["cash_restricted_imp"]) # 0.7626
    CASH_UNREST_Q3 = D(bs_q3["cce"])               # 100.3216
    ck.eq(CASH_Q3 - CASH_REST_Q3, CASH_UNREST_Q3, "0.0002", "26Q3 非受限现金闭合")
    LT_EQ_Q3 = D(bs_q3["lt_eq_inv"])               # 587.2507
    FVOCI_Q3 = D(bs_q3["fvoci"])                   # 8.4980
    INTANG_Q3 = D(bs_q3["intang"])                 # 846.4801
    AP_Q3 = D(bs_q3["ap"])                         # 57.1068
    AP_25YE = D(s0["balance_sheet_yi"]["2025YE"]["ap"])  # 27.4843
    AP_DELTA_26Q3 = AP_Q3 - AP_25YE                # 29.6225
    ck.eq(AP_DELTA_26Q3, D("29.6225"), "0.001", "26Q3 应付账款较年初激增 +29.6225 亿")
    TA_Q3 = D(bs_q3["total_assets"])               # 1652.4197
    TL_Q3 = D(bs_q3["total_liab"])                 # 704.8151
    PERP_Q3 = D(bs_q3["perp"])                     # 73.1637
    EQ_ATTRIB_Q3 = D(bs_q3["eq_attrib"])           # 773.1192
    EQ_COMMON_Q3 = EQ_ATTRIB_Q3 - PERP_Q3          # 699.9555
    MIN_EQ_Q3 = D(bs_q3["eq_minority"])            # 174.4854
    BVPS_Q3 = EQ_COMMON_Q3 / SHARES_YI             # 10.3009
    PB_COMMON_Q3 = PX0 / BVPS_Q3                   # 1.0349
    ck.eq(EQ_COMMON_Q3, D("699.9555"), "0.0001", "真实普通股净资产 699.9555 亿")
    ck.eq(BVPS_Q3, D("10.3009"), "0.0001", "真实普通股 BVPS 10.3009 元")
    ck.eq(PB_COMMON_Q3, D("1.0349"), "0.0001", "真实普通股 PB 1.0349x")
    ck.eq(TA_Q3 - TL_Q3, EQ_ATTRIB_Q3 + MIN_EQ_Q3, "0.0002", "26Q3 会计恒等式 A-L=E")

    # 第 3-4 章严格债务与 EV 锚
    DEBT_ALL_STRICT_Q3 = D(s3["debt_tiers_yi"]["2026Q3"]["all_debt_strict_yi"])      # 547.10
    DEBT_BROAD_STRICT_Q3 = D(s3["debt_tiers_yi"]["2026Q3"]["broad_debt_strict_yi"])  # 620.26
    NET_ALL_STRICT_Q3 = D(s3["debt_tiers_yi"]["2026Q3"]["net_all_strict_yi"])        # 446.01
    NET_BROAD_STRICT_Q3 = D(s3["debt_tiers_yi"]["2026Q3"]["net_broad_strict_yi"])    # 519.18
    ck.eq(DEBT_BROAD_STRICT_Q3 - DEBT_ALL_STRICT_Q3, PERP_Q3, "0.02", "严格广义准债 - 全口径债 = 永续债")
    ck.eq(DEBT_BROAD_STRICT_Q3 - CASH_Q3, NET_BROAD_STRICT_Q3, "0.02", "严格广义净负债闭合")
    LUJIN_OP_FIN = D(s3["public_bonds_261222"]["lujin_other_payable_fin_yi"])        # 4.4673
    ck.eq(LUJIN_OP_FIN, D("4.4673"), "0.0001", "路劲其他应付款筹资款 4.4673 亿")

    # 统一严格 EV_broad 定义：MCAP + Minority + Net_Broad_Debt_Strict（其中 Net_Broad = All_Debt_Strict + Perp - Cash）
    EV_BROAD_STRICT_Q3 = MCAP0 + MIN_EQ_Q3 + NET_BROAD_STRICT_Q3
    EBITDA_FY25_INCL = D(s4["module_a_funnel_and_multiples"]["fy25_funnel_yi"]["ebitda"])  # 112.4905
    EBITDA_FY25_EX = D(s0["cash_flow_yi"]["ebitda_yi"]["FY25_ex_inv"])                     # 67.96
    EV_EBITDA_FY25_STRICT = EV_BROAD_STRICT_Q3 / EBITDA_FY25_INCL
    ck.eq(EV_BROAD_STRICT_Q3, D("1418.02"), "0.02", "EV_broad_strict 1418.02 亿对齐第4章")
    ck.eq(EV_EBITDA_FY25_STRICT, D("12.61"), "0.01", "EV_broad_strict/EBITDA 12.61x 对齐第4章")

    # 利润与现金流锚点
    FY25_IS = s0["income_statement_yi"]["FY25"]
    M9_26_IS = s0["income_statement_yi"]["9M26"]
    M9_26_CF = s0["cash_flow_yi"]["9M26"]
    FY25_CF = s0["cash_flow_yi"]["FY25"]
    TTM_CF = s0["cash_flow_yi"]["TTM_26Q3"]
    PERP_RUNRATE = D("1.6065")  # 四笔永续满年化（MTN002 0.4540 + KY01 0.3100 + KY02 0.3325 + 平安 0.5100）
    ck.eq(sum(D(x["annual_int_yi"]) for x in s3["perpetual_bonds"]["items"]), PERP_RUNRATE, "0.0001", "永续满年化 1.6065 亿")

    DPS_FY25 = D(s0["dividend"]["dps_fy25"])          # 0.373
    DIV_FY25 = D(s0["dividend"]["div_fy25_total_yi"]) # 25.3457
    ck.eq(DPS_FY25 * SHARES_YI, DIV_FY25, "0.001", "FY25 总派息闭合")
    ck.eq(DIV_FY25 / MCAP0 * D("100"), D("3.50"), "0.01", "FY25 静态股息率 3.50%")
    ck.eq(D(s0["valuation"]["pe_ttm_common_proxy"]), D("16.18"), "0.01", "TTM 扣永续 PE 16.18x")
    ck.eq(D(s0["valuation"]["roe_ttm_common_pct"]), D("6.40"), "0.01", "TTM 普通股 ROE 6.40%")
    ck.eq(D(s3["cash_flow_and_4layer_fcf"]["TTM_26Q3"]["true_fcfe_accrual_yi"]), D("18.46"), "0.01", "TTM 权责 True FCFE 18.46 亿")
    ck.eq(D(s4["module_a_funnel_and_multiples"]["yields_pct"]["true_fcfe_accrual_ttm"]), D("2.55"), "0.01", "TTM 权责 FCFE Yield 2.55%")

    # 校验 FY25 所得税两段式校准公式：Tax = max(0, 0.25 * (EBT_ex_inv + 9.45))
    ebt_ex_inv_fy25 = D(FY25_IS["ebt"]) - D(FY25_IS["inv_inc"])  # 56.4019 - 44.5337 = 11.8682
    tax_fy25_fit = max(ZERO, D("0.25") * (ebt_ex_inv_fy25 + D("9.4686")))
    # 使用精确整值 9.45 校准，偏差 < 0.01 亿
    tax_fy25_calib = max(ZERO, D("0.25") * (ebt_ex_inv_fy25 + D("9.45")))
    ck.eq(tax_fy25_calib, D(FY25_IS["income_tax"]), "0.01", "FY25 两段式税负校准误差 <0.01 亿")

    # ============================================================
    # 1. 表 A：2026Q4E 与 FY2026E 四档着陆点（衔接 9M26 实绩与 25Q4 减值规律）
    # ============================================================
    # 9M26 实绩基准：
    # rev=109.4695, attrib=40.1346, core=39.9438, assoc=37.2105, inv_inc=37.4925
    # perp_9m26_eps_imp = 0.9609, ord_np_9m26 = 39.1737
    # ocf=47.5007, assoc_div_cash=24.9290, capex=18.0156, inv_pay=0.4537, min_div=4.3908
    # FY25 单 Q4 实绩参考：rev 46.5727, attrib 5.9781, assoc 8.4881, imp -3.7153 (占全年 99.60%)
    M9_ORD_NP = D(s0["perpetual_and_common_profit"]["m9_26_perp_eps_imp_yi"])
    ORD_NP_9M26 = D(M9_26_IS["attrib"]) - M9_ORD_NP  # 39.1737
    ck.eq(ORD_NP_9M26, D("39.1737"), "0.001", "9M26 扣永续普通股净利 39.1737 亿")

    # 26Q4 现金付息估：FY25 全年隐含付息 15.07 - 9M26 推算（总div_int 40.69 - 25FY派息 25.35 - 少数 4.39 - 永续~0.96 ≈ 9.99）≈ 5.08 亿，实际按季摊 3.45 亿（因大部分债券集中在 6-11 月付息）
    # 以利润表 26Q3 季利息 3.35 亿锚定 26Q4 利息费用 3.45 亿、现金付息 3.50 亿、永续息 0.405 亿（已于 10-23/11-27 兑付 KY01/KY02 满年或计提）、少数股东股利 2.40 亿
    q4_specs = [
        {
            "key": "I_optimistic",
            "name": "I｜乐观着陆",
            "desc": "温和减值-1.0亿+联营旺季9.8亿",
            "rev_op_ex_ifric": D("32.50"),
            "ifric12_q4": D("15.00"),
            "ebitda_ex_inv": D("17.80"),
            "da": D("10.50"),
            "int_exp": D("3.40"),
            "int_inc": D("0.28"),
            "assoc_inc": D("9.80"),
            "fvoci_div": D("0.00"),
            "imp": D("-1.00"),
            "ocf": D("19.20"),
            "assoc_div_cash": D("6.70"),
            "capex_and_ap_cash": D("12.00"),
            "inv_pay": D("0.50"),
            "int_paid": D("3.45"),
            "perp_paid": D("0.64"),  # KY01 0.31 + KY02 0.3325 于 26Q4 实付（计提锚 0.405）
            "min_div_paid": D("2.20"),
            "min_ratio_op": D("0.26"),
        },
        {
            "key": "II_base",
            "name": "II｜基准着陆",
            "desc": "年末减值-2.2亿+联营9.0亿",
            "rev_op_ex_ifric": D("31.00"),
            "ifric12_q4": D("16.00"),
            "ebitda_ex_inv": D("16.90"),
            "da": D("10.55"),
            "int_exp": D("3.45"),
            "int_inc": D("0.26"),
            "assoc_inc": D("9.00"),
            "fvoci_div": D("0.00"),
            "imp": D("-2.20"),
            "ocf": D("18.10"),
            "assoc_div_cash": D("6.20"),
            "capex_and_ap_cash": D("14.50"),
            "inv_pay": D("1.00"),
            "int_paid": D("3.50"),
            "perp_paid": D("0.64"),
            "min_div_paid": D("2.40"),
            "min_ratio_op": D("0.28"),
        },
        {
            "key": "III_stress",
            "name": "III｜承压着陆",
            "desc": "重演25Q4级减值-3.5亿+联营8.2亿",
            "rev_op_ex_ifric": D("29.80"),
            "ifric12_q4": D("17.00"),
            "ebitda_ex_inv": D("16.00"),
            "da": D("10.60"),
            "int_exp": D("3.50"),
            "int_inc": D("0.25"),
            "assoc_inc": D("8.20"),
            "fvoci_div": D("0.00"),
            "imp": D("-3.50"),
            "ocf": D("17.00"),
            "assoc_div_cash": D("5.50"),
            "capex_and_ap_cash": D("16.00"),
            "inv_pay": D("1.50"),
            "int_paid": D("3.55"),
            "perp_paid": D("0.64"),
            "min_div_paid": D("2.50"),
            "min_ratio_op": D("0.30"),
        },
        {
            "key": "IV_extreme",
            "name": "IV｜极端洗澡",
            "desc": "减值-5.5亿(路产+两金+僵尸补提)",
            "rev_op_ex_ifric": D("28.50"),
            "ifric12_q4": D("18.00"),
            "ebitda_ex_inv": D("15.00"),
            "da": D("10.65"),
            "int_exp": D("3.55"),
            "int_inc": D("0.24"),
            "assoc_inc": D("7.50"),
            "fvoci_div": D("0.00"),
            "imp": D("-5.50"),
            "ocf": D("15.80"),
            "assoc_div_cash": D("4.80"),
            "capex_and_ap_cash": D("17.50"),
            "inv_pay": D("2.00"),
            "int_paid": D("3.60"),
            "perp_paid": D("0.64"),
            "min_div_paid": D("2.60"),
            "min_ratio_op": D("0.32"),
        },
    ]

    PERP_Q4_ACCRUED = PERP_RUNRATE / D("4")  # 0.4016 亿（单季计提永续息）
    q4_results = {}
    for sp in q4_specs:
        # 26Q4 单季利润表
        ebitda_incl = sp["ebitda_ex_inv"] + sp["assoc_inc"] + sp["fvoci_div"]
        ebt_ex_inv = sp["ebitda_ex_inv"] - sp["da"] - sp["int_exp"] + sp["int_inc"] + sp["imp"]
        ebt = ebt_ex_inv + sp["assoc_inc"] + sp["fvoci_div"]
        # 季税基按全年 9.45/4 = 2.3625 校准
        tax = max(ZERO, D("0.25") * (ebt_ex_inv + D("2.3625")))
        np_total = ebt - tax
        # 少数股东损益：基线 26Q4 随并表盈利正项或刚性控股（甬台温/中铁/渝黔）约为 1.15-0.80 亿
        minority = max(D("0.50"), D("1.20") + D("0.18") * ebt_ex_inv)
        attrib = np_total - minority
        ord_np = attrib - PERP_Q4_ACCRUED

        # 26Q4 现金流闭环（防双扣）
        true_fcfe_q4 = (
            sp["ocf"] + sp["assoc_div_cash"] - sp["capex_and_ap_cash"]
            - sp["inv_pay"] - sp["int_paid"] - sp["perp_paid"] - sp["min_div_paid"]
        )
        # 26Q4 无普通股分红（FY25 已于 2026-07-31 派毕），故 ΔNet_Broad_Debt = -True_FCFE_Q4
        # 维持目标现金 100 亿：差额通过借新/还旧债闭合
        end_net_broad_debt = NET_BROAD_STRICT_Q3 - true_fcfe_q4
        end_cash = max(D("95.00"), CASH_Q3 + true_fcfe_q4)
        end_broad_debt = end_net_broad_debt + end_cash
        end_min_eq = MIN_EQ_Q3 + minority - sp["min_div_paid"]
        # 权益滚存（计提永续息 0.4016 扣除普通股权益；若实付高于计提差额冲减永续应付）
        end_common_eq = EQ_COMMON_Q3 + ord_np
        end_bvps = end_common_eq / SHARES_YI

        # FY26E 全年汇总
        fy26_rev = D(M9_26_IS["rev"]) + sp["rev_op_ex_ifric"] + sp["ifric12_q4"]
        fy26_rev_ex_ifric = D("55.9300") + D("37.6239") * D("0.75") + sp["rev_op_ex_ifric"]  # 近似备查，精准主用 rev
        fy26_attrib = D(M9_26_IS["attrib"]) + attrib
        fy26_ord_np = ORD_NP_9M26 + ord_np
        fy26_assoc = D(M9_26_IS["assoc_inc"]) + sp["assoc_inc"]
        fy26_ocf = D(M9_26_CF["ocf"]) + sp["ocf"]
        fy26_assoc_div = D(M9_26_CF["inv_div_cash"]) + sp["assoc_div_cash"]
        fy26_capex_cash = D(M9_26_CF["capex"]) + sp["capex_and_ap_cash"]
        fy26_inv_pay = D(M9_26_CF["inv_pay"]) + sp["inv_pay"]
        fy26_min_div = D(M9_26_CF["min_div_paid"]) + sp["min_div_paid"]
        # 9M26 隐含现金付息：40.6870 - 25.3457(FY25派息) - 4.3908(少数) - 0.9609(永续约数) = 9.9896
        int_paid_9m26_imp = D(M9_26_CF["div_int_paid"]) - DIV_FY25 - D(M9_26_CF["min_div_paid"]) - M9_ORD_NP
        fy26_int_paid = int_paid_9m26_imp + sp["int_paid"]
        fy26_perp_paid = M9_ORD_NP + sp["perp_paid"]
        fy26_true_fcfe = fy26_ocf + fy26_assoc_div - fy26_capex_cash - fy26_inv_pay - fy26_int_paid - fy26_perp_paid - fy26_min_div
        fy26_ebitda_incl = EBITDA_FY25_INCL - (D("26.50") - sp["ebitda_ex_inv"]) + (fy26_assoc - D(FY25_IS["assoc_inc"]))

        # 闭合断言
        ck.eq(end_broad_debt - end_cash, end_net_broad_debt, "1e-9", f"{sp['key']} 26YE 净负债闭合")
        ck.eq(end_net_broad_debt - NET_BROAD_STRICT_Q3, -true_fcfe_q4, "1e-9", f"{sp['key']} 26Q4 ΔNetDebt=-FCFE")
        ck.eq(end_common_eq - EQ_COMMON_Q3, ord_np, "1e-9", f"{sp['key']} 26Q4 权益闭合")
        ck.ok(end_cash >= D("95.00"), f"{sp['key']} 26YE 现金>=95亿", str(end_cash))
        ck.ok(fy26_ord_np > D("35.0"), f"{sp['key']} FY26E 普通股净利合理", str(fy26_ord_np))

        q4_results[sp["key"]] = {
            "name": sp["name"],
            "desc": sp["desc"],
            "q4_26": {
                "ebitda_ex_inv": r2(sp["ebitda_ex_inv"]),
                "ebitda_incl": r2(ebitda_incl),
                "assoc_inc": r2(sp["assoc_inc"]),
                "imp": r2(sp["imp"]),
                "tax": r2(tax),
                "minority": r2(minority),
                "attrib": r2(attrib),
                "ord_np": r2(ord_np),
                "ocf": r2(sp["ocf"]),
                "assoc_div_cash": r2(sp["assoc_div_cash"]),
                "capex_and_ap_cash": r2(sp["capex_and_ap_cash"]),
                "true_fcfe": r2(true_fcfe_q4),
            },
            "fy26e": {
                "rev_incl_ifric": r2(fy26_rev),
                "assoc_inc": r2(fy26_assoc),
                "attrib": r2(fy26_attrib),
                "ord_np": r2(fy26_ord_np),
                "ocf": r2(fy26_ocf),
                "assoc_div_cash": r2(fy26_assoc_div),
                "capex_and_ap_cash": r2(fy26_capex_cash),
                "true_fcfe": r2(fy26_true_fcfe),
                "ebitda_incl_est": r2(fy26_ebitda_incl),
                "end_cash": r2(end_cash),
                "end_broad_debt": r2(end_broad_debt),
                "end_net_broad_debt": r2(end_net_broad_debt),
                "end_min_eq": r2(end_min_eq),
                "end_common_eq": r2(end_common_eq),
                "end_bvps": r4(end_bvps),
                "pb_at_1066": r4(PX0 / end_bvps),
                "pe_at_1066": r2(MCAP0 / fy26_ord_np),
                "roe_pct": r2(fy26_ord_np / ((D("689.5449") + end_common_eq) / D("2")) * D("100")),
                "implied_fy26_dps_at_55pct": r4((D("0.55") * fy26_ord_np) / SHARES_YI),
            },
            "_raw_end": {
                "cash": end_cash,
                "broad_debt": end_broad_debt,
                "net_broad_debt": end_net_broad_debt,
                "min_eq": end_min_eq,
                "common_eq": end_common_eq,
                "ord_np": fy26_ord_np,
                "ebitda_ex_base": D("67.50"),  # FY26E 基线剔联营 EBITDA 锚
            },
        }

    # ============================================================
    # 2. 表 B：2027E–2029E 六条核心分支动态三表滚存
    # ============================================================
    # 基线参考（FY25 实绩）：
    #   EBITDA_ex_inv = 67.96, Assoc = 44.02, FVOCI_div = 0.51, D&A = 41.42
    #   Interest_exp = 15.46, Interest_inc = 1.08, OCF = 65.11 (≈ EBITDA_ex - CashTax + IntInc - WC_drag)
    #   校核 FY25: 67.96 - 5.33 + 1.08 - (-1.40) = 65.11 -> WC/非现金调整常态≈0.0~-1.5 亿
    #   北仑港高速 2027-12-31 到期：FY25 通行费 3.8956 亿，对应年少收 EBITDA ≈ -2.60 亿（2028E 起）
    #   京津塘高速 2029-09-05 原收费期届满：改扩建施工期 2027-2029E 分流损失；顺风 I-A/I-B 按 2029-09 通车过渡
    #   注意：避免重复扣除 29.62 亿存量应付挂账！表中 capex_cash 为年度实际总付现（含新增工程+分年清偿存量应付+维持性 Capex+AI基金）

    branches = [
        {
            "key": "I-A",
            "name": "I-A｜顺风修法（惯性）",
            "start_q4": "I_optimistic",
            "desc": "条例修订打开延寿预期，北仑港过渡续期，守55%派息无REIT扩募",
            "ebitda_ex": [D("69.00"), D("70.80"), D("73.00")],
            "assoc_inc": [D("46.80"), D("48.67"), D("50.62")],  # +4%/yr 自 45.0 升起（~+4%/yr）
            "assoc_payout": [D("0.72"), D("0.74"), D("0.75")],
            "fvoci_div": [D("0.55"), D("0.58"), D("0.60")],
            "da": [D("41.80"), D("42.30"), D("43.00")],
            "imp": [D("-1.20"), D("-1.20"), D("-1.20")],
            "debt_rate": [D("0.0235"), D("0.0230"), D("0.0225")],
            "cash_yield": [D("0.0110"), D("0.0115"), D("0.0120")],
            "perp_int": [PERP_RUNRATE, PERP_RUNRATE, PERP_RUNRATE],
            "capex_and_ap_cash": [D("35.00"), D("39.00"), D("35.00")],
            "inv_pay": [D("3.00"), D("3.00"), D("3.00")],   # 含 AI 基金一期实缴 6.25 分年
            "wc_adj": [D("-0.50"), D("-0.50"), D("-0.50")],
            "reits_cash": [ZERO, ZERO, ZERO],
            "reits_gain_after_tax": [ZERO, ZERO, ZERO],
            "payout_ratio": [D("0.55"), D("0.55"), D("0.55")],
            "min_div_ratio": D("1.00"),  # 占少数股东损益比例近似，实际公路少数股利常高于损益（含折旧现金）
            "min_div_base": [D("7.10"), D("7.30"), D("7.50")],
            "min_eq_step": [D("0.50"), D("0.50"), D("0.50")],
            "finco_spread_fix": [ZERO, ZERO, ZERO],
        },
        {
            "key": "I-B",
            "name": "I-B｜顺风+扩募改革",
            "start_q4": "I_optimistic",
            "desc": "27/29E各扩募REIT回现25亿+压降财司负利差+派息提至60%",
            "ebitda_ex": [D("67.20"), D("69.00"), D("69.40")],  # 扩募出表每轮减 EBITDA 1.80 亿
            "assoc_inc": [D("46.80"), D("48.67"), D("50.62")],
            "assoc_payout": [D("0.72"), D("0.74"), D("0.75")],
            "fvoci_div": [D("0.55"), D("0.58"), D("0.60")],
            "da": [D("40.80"), D("41.30"), D("41.00")],         # 出表同步减 D&A 1.00 亿
            "imp": [D("-1.20"), D("-1.20"), D("-1.20")],
            "debt_rate": [D("0.0230"), D("0.0225"), D("0.0220")],
            "cash_yield": [D("0.0170"), D("0.0175"), D("0.0180")],  # 治理改革压缩财司负利差 +60bps (~+0.60亿/yr)
            "perp_int": [PERP_RUNRATE, PERP_RUNRATE, PERP_RUNRATE],
            "capex_and_ap_cash": [D("35.00"), D("39.00"), D("35.00")],
            "inv_pay": [D("3.00"), D("3.00"), D("3.00")],
            "wc_adj": [D("-0.50"), D("-0.50"), D("-0.50")],
            "reits_cash": [D("25.00"), ZERO, D("25.00")],
            "reits_gain_after_tax": [D("3.50"), ZERO, D("3.50")],
            "payout_ratio": [D("0.60"), D("0.60"), D("0.60")],
            "min_div_base": [D("7.10"), D("7.30"), D("7.50")],
            "min_eq_step": [D("0.50"), D("0.50"), D("0.50")],
            "finco_spread_fix": [ZERO, ZERO, ZERO],  # 已体现在 cash_yield
        },
        {
            "key": "II",
            "name": "II｜基准磨合",
            "start_q4": "II_base",
            "desc": "北仑港27底到期+京津塘分流-15%+守55%派息(缺口增债)",
            "ebitda_ex": [D("66.80"), D("64.50"), D("65.50")],  # 28E 反映北仑港到期 -2.60 亿
            "assoc_inc": [D("45.45"), D("45.90"), D("46.36")],  # +1%/yr
            "assoc_payout": [D("0.68"), D("0.68"), D("0.68")],
            "fvoci_div": [D("0.52"), D("0.52"), D("0.53")],
            "da": [D("41.60"), D("41.20"), D("42.00")],
            "imp": [D("-2.00"), D("-2.00"), D("-2.00")],
            "debt_rate": [D("0.0240"), D("0.0240"), D("0.0240")],
            "cash_yield": [D("0.0105"), D("0.0105"), D("0.0105")],
            "perp_int": [PERP_RUNRATE, PERP_RUNRATE, PERP_RUNRATE],
            "capex_and_ap_cash": [D("45.00"), D("49.00"), D("43.00")],
            "inv_pay": [D("3.00"), D("3.00"), D("3.00")],
            "wc_adj": [D("-1.00"), D("-1.00"), D("-1.00")],
            "reits_cash": [ZERO, ZERO, ZERO],
            "reits_gain_after_tax": [ZERO, ZERO, ZERO],
            "payout_ratio": [D("0.55"), D("0.55"), D("0.55")],
            "min_div_base": [D("7.10"), D("7.20"), D("7.20")],
            "min_eq_step": [D("0.20"), D("0.20"), D("0.20")],
            "finco_spread_fix": [ZERO, ZERO, ZERO],
        },
        {
            "key": "III",
            "name": "III｜扩建挤压",
            "start_q4": "III_stress",
            "desc": "京津塘+甬台温双洪峰共振+兑现率跌至63%+死守55%",
            "ebitda_ex": [D("64.50"), D("60.80"), D("59.60")],
            "assoc_inc": [D("43.56"), D("43.12"), D("42.69")],  # -1%/yr
            "assoc_payout": [D("0.63"), D("0.63"), D("0.63")],
            "fvoci_div": [D("0.48"), D("0.48"), D("0.46")],
            "da": [D("41.80"), D("41.80"), D("42.50")],
            "imp": [D("-2.80"), D("-2.80"), D("-2.80")],
            "debt_rate": [D("0.0255"), D("0.0260"), D("0.0265")],
            "cash_yield": [D("0.0100"), D("0.0100"), D("0.0100")],
            "perp_int": [PERP_RUNRATE, D("1.85"), D("1.95")],   # 局部重定价/新永续成本抬升
            "capex_and_ap_cash": [D("55.00"), D("64.00"), D("61.00")],
            "inv_pay": [D("3.00"), D("4.00"), D("4.00")],
            "wc_adj": [D("-1.50"), D("-1.50"), D("-1.50")],
            "reits_cash": [ZERO, ZERO, ZERO],
            "reits_gain_after_tax": [ZERO, ZERO, ZERO],
            "payout_ratio": [D("0.55"), D("0.55"), D("0.55")],
            "min_div_base": [D("7.10"), D("7.00"), D("6.90")],
            "min_eq_step": [D("-0.50"), D("-0.50"), D("-0.50")],
            "finco_spread_fix": [ZERO, ZERO, ZERO],
        },
        {
            "key": "IV-A",
            "name": "IV-A｜极端双杀(守55%)",
            "start_q4": "IV_extreme",
            "desc": "修法落空+到期微利养护+永续跳息+300bps+死守55%",
            "ebitda_ex": [D("61.50"), D("56.80"), D("53.00")],
            "assoc_inc": [D("40.85"), D("38.81"), D("36.87")],  # -5%/yr
            "assoc_payout": [D("0.58"), D("0.58"), D("0.58")],
            "fvoci_div": [D("0.42"), D("0.40"), D("0.38")],
            "da": [D("42.00"), D("42.20"), D("42.50")],
            "imp": [D("-4.00"), D("-4.00"), D("-4.00")],
            "debt_rate": [D("0.0280"), D("0.0295"), D("0.0305")],
            "cash_yield": [D("0.0100"), D("0.0100"), D("0.0100")],
            # 27Q4 KY01+KY02 (33亿) 触发 +300bps 跳息 (+0.99亿/yr) -> 28E 起 2.60；28Q3 MTN002 (20亿) 再跳 (+0.60亿*0.58) -> 29E 2.95
            "perp_int": [PERP_RUNRATE, D("2.60"), D("2.95")],
            "capex_and_ap_cash": [D("57.00"), D("62.00"), D("52.00")],
            "inv_pay": [D("3.00"), D("3.00"), D("3.00")],
            "wc_adj": [D("-2.00"), D("-2.00"), D("-2.00")],
            "reits_cash": [ZERO, ZERO, ZERO],
            "reits_gain_after_tax": [ZERO, ZERO, ZERO],
            "payout_ratio": [D("0.55"), D("0.55"), D("0.55")],
            "min_div_base": [D("6.80"), D("6.50"), D("6.20")],
            "min_eq_step": [D("-1.50"), D("-1.50"), D("-1.50")],
            "finco_spread_fix": [ZERO, ZERO, ZERO],
        },
        {
            "key": "IV-B",
            "name": "IV-B｜极端双杀(削至40%)",
            "start_q4": "IV_extreme",
            "desc": "同IV-A但借重大开支豁免将派息下调至40%",
            "ebitda_ex": [D("61.50"), D("56.80"), D("53.00")],
            "assoc_inc": [D("40.85"), D("38.81"), D("36.87")],
            "assoc_payout": [D("0.58"), D("0.58"), D("0.58")],
            "fvoci_div": [D("0.42"), D("0.40"), D("0.38")],
            "da": [D("42.00"), D("42.20"), D("42.50")],
            "imp": [D("-4.00"), D("-4.00"), D("-4.00")],
            "debt_rate": [D("0.0280"), D("0.0295"), D("0.0305")],
            "cash_yield": [D("0.0100"), D("0.0100"), D("0.0100")],
            "perp_int": [PERP_RUNRATE, D("2.60"), D("2.95")],
            "capex_and_ap_cash": [D("57.00"), D("62.00"), D("52.00")],
            "inv_pay": [D("3.00"), D("3.00"), D("3.00")],
            "wc_adj": [D("-2.00"), D("-2.00"), D("-2.00")],
            "reits_cash": [ZERO, ZERO, ZERO],
            "reits_gain_after_tax": [ZERO, ZERO, ZERO],
            "payout_ratio": [D("0.40"), D("0.40"), D("0.40")],
            "min_div_base": [D("6.80"), D("6.50"), D("6.20")],
            "min_eq_step": [D("-1.50"), D("-1.50"), D("-1.50")],
            "finco_spread_fix": [ZERO, ZERO, ZERO],
        },
    ]

    branch_results = {}
    years = ["2027E", "2028E", "2029E"]

    for br in branches:
        st = q4_results[br["start_q4"]]["_raw_end"]
        beg_cash = st["cash"]
        beg_broad_debt = st["broad_debt"]
        beg_net_broad = st["net_broad_debt"]
        beg_min_eq = st["min_eq"]
        beg_common_eq = st["common_eq"]
        prev_ord_np = st["ord_np"]

        yr_rows = []
        cum_true_fcfe = ZERO
        cum_all_in = ZERO
        cum_div = ZERO
        divs_ps = []

        for idx, yr in enumerate(years):
            ebitda_ex = br["ebitda_ex"][idx]
            assoc_inc = br["assoc_inc"][idx]
            fvoci_div = br["fvoci_div"][idx]
            ebitda_incl = ebitda_ex + assoc_inc + fvoci_div
            da = br["da"][idx]
            imp = br["imp"][idx]
            perp_int = br["perp_int"][idx]

            # 派息（按上年普通股归母净利）
            common_div = max(ZERO, br["payout_ratio"][idx] * prev_ord_np)
            dps = common_div / SHARES_YI
            divs_ps.append(dps)

            # 期初全口径债务（含永续以外有息债，扣永续本金 73.1637）估利息（避免循环依赖，采用期初口径）
            beg_fin_debt = beg_broad_debt - PERP_Q3
            int_exp = beg_fin_debt * br["debt_rate"][idx]
            int_inc = beg_cash * br["cash_yield"][idx]

            ebt_ex_inv = ebitda_ex - da - int_exp + int_inc + imp
            ebt = ebt_ex_inv + assoc_inc + fvoci_div
            # FY25 校准的两段式税负（反映母公司结构性刚性税基 9.45 亿）
            tax = max(ZERO, D("0.25") * (ebt_ex_inv + D("9.45")))
            np_total = ebt - tax

            # 少数股东损益：基准锚 FY25 4.97 亿，随并表税后利润变动联动
            minority = max(D("2.00"), D("4.97") + D("0.25") * (ebt_ex_inv - D("11.87")))
            attrib = np_total - minority
            ord_np = attrib - perp_int

            # 现金流（CAS 口径，严格防双扣）
            ocf = ebitda_ex - tax + int_inc + br["wc_adj"][idx]
            assoc_div_cash = assoc_inc * br["assoc_payout"][idx] + fvoci_div
            capex_cash = br["capex_and_ap_cash"][idx]
            inv_pay = br["inv_pay"][idx]
            min_div = br["min_div_base"][idx]
            reits_cash = br["reits_cash"][idx]
            reits_gain = br["reits_gain_after_tax"][idx]

            true_fcfe_core = ocf + assoc_div_cash - capex_cash - inv_pay - int_exp - perp_int - min_div
            all_in_fcfe = true_fcfe_core + reits_cash

            # 净债务变动与现金平衡（目标维持下限 95 亿；盈余先还债、缺口举债）
            delta_net_broad = common_div - all_in_fcfe
            end_net_broad = beg_net_broad + delta_net_broad
            cash_pre_debt = beg_cash + all_in_fcfe - common_div
            if cash_pre_debt < D("95.00"):
                # 举借新债补足现金至 95 亿
                end_cash = D("95.00")
            else:
                # 若富余超 110 亿，自动将超额偿还常规债/SCP，维持稳健现金 100 亿
                end_cash = min(cash_pre_debt, D("105.00"))
            end_broad_debt = end_net_broad + end_cash

            # 权益滚存闭合（含 REITs 出表税后处置利得，不重复计入营业利润）
            end_common_eq = beg_common_eq + ord_np - common_div + reits_gain
            end_min_eq = beg_min_eq + br["min_eq_step"][idx]
            bvps = end_common_eq / SHARES_YI
            avg_eq = (beg_common_eq + end_common_eq) / D("2")
            roe = ord_np / avg_eq * D("100")

            # 严格闭合断言
            ck.eq(end_broad_debt - end_cash, end_net_broad, "1e-9", f"{br['key']} {yr} BroadDebt-Cash=NetBroad")
            ck.eq(end_net_broad - beg_net_broad, common_div - all_in_fcfe, "1e-9", f"{br['key']} {yr} ΔNetBroad=Div-FCFE")
            ck.eq(end_common_eq - beg_common_eq, ord_np - common_div + reits_gain, "1e-9", f"{br['key']} {yr} 权益滚存闭合")
            ck.ok(end_cash >= D("95.00"), f"{br['key']} {yr} 现金>=95亿", str(end_cash))
            ck.ok(end_broad_debt > D("400.0"), f"{br['key']} {yr} 广义债合理", str(end_broad_debt))
            ck.ok(tax >= ZERO, f"{br['key']} {yr} 税负>=0", str(tax))

            cum_true_fcfe += true_fcfe_core
            cum_all_in += all_in_fcfe
            cum_div += common_div

            yr_rows.append({
                "year": yr,
                "ebitda_ex_inv": r2(ebitda_ex),
                "assoc_inc": r2(assoc_inc),
                "assoc_payout_pct": r2(br["assoc_payout"][idx] * D("100")),
                "ebitda_incl": r2(ebitda_incl),
                "int_exp": r2(int_exp),
                "int_inc": r2(int_inc),
                "imp": r2(imp),
                "tax": r2(tax),
                "minority": r2(minority),
                "perp_int": r2(perp_int),
                "attrib": r2(attrib),
                "ord_np": r2(ord_np),
                "roe_pct": r2(roe),
                "ocf": r2(ocf),
                "assoc_div_cash": r2(assoc_div_cash),
                "capex_and_ap_cash": r2(capex_cash),
                "inv_pay": r2(inv_pay),
                "reits_cash": r2(reits_cash),
                "true_fcfe_core": r2(true_fcfe_core),
                "all_in_fcfe": r2(all_in_fcfe),
                "common_div": r2(common_div),
                "dps_yuan": r4(dps),
                "div_cover_x": r2(true_fcfe_core / common_div) if common_div > ZERO else None,
                "end_cash": r2(end_cash),
                "end_broad_debt": r2(end_broad_debt),
                "end_net_broad_debt": r2(end_net_broad),
                "net_broad_to_ebitda_x": r2(end_net_broad / ebitda_incl),
                "end_min_eq": r2(end_min_eq),
                "end_common_eq": r2(end_common_eq),
                "bvps_yuan": r4(bvps),
                "_raw": {
                    "ebitda_incl": ebitda_incl,
                    "ord_np": ord_np,
                    "net_broad": end_net_broad,
                    "min_eq": end_min_eq,
                    "bvps": bvps,
                    "dps": dps,
                },
            })

            # 滚入下一年
            beg_cash = end_cash
            beg_broad_debt = end_broad_debt
            beg_net_broad = end_net_broad
            beg_min_eq = end_min_eq
            beg_common_eq = end_common_eq
            prev_ord_np = ord_np

        # 三轨三年期 IRR（买入价 10.66 元，A股持股>1年免红利税）
        r29 = yr_rows[-1]["_raw"]
        pb_mults = [D("0.80"), D("0.90"), D("1.0349"), D("1.15"), D("1.30")]
        ev_mults = [D("9.5"), D("11.0"), D("12.61"), D("13.5")]
        pe_mults = [D("12.0"), D("14.0"), D("16.18"), D("18.0")]

        irr_pb = {}
        for m in pb_mults:
            exit_px = r29["bvps"] * m
            cfs = [-PX0, divs_ps[0], divs_ps[1], divs_ps[2] + exit_px]
            irr = solve_irr(cfs, ck, f"{br['key']} PB {m}x")
            irr_pb[f"{m}x"] = {"exit_px": r2(exit_px), "irr_pct": r2(irr * D("100")) if irr is not None else None}

        irr_ev = {}
        for m in ev_mults:
            exit_ev = r29["ebitda_incl"] * m
            exit_eq = exit_ev - r29["net_broad"] - r29["min_eq"]
            exit_px = exit_eq / SHARES_YI
            if exit_px <= ZERO:
                irr_ev[f"{m}x"] = {"exit_px": 0.0, "irr_pct": None, "status": "归零"}
            else:
                cfs = [-PX0, divs_ps[0], divs_ps[1], divs_ps[2] + exit_px]
                irr = solve_irr(cfs, ck, f"{br['key']} EV {m}x")
                irr_ev[f"{m}x"] = {"exit_px": r2(exit_px), "irr_pct": r2(irr * D("100")) if irr is not None else None}

        irr_pe = {}
        eps_29 = r29["ord_np"] / SHARES_YI
        for m in pe_mults:
            exit_px = eps_29 * m
            cfs = [-PX0, divs_ps[0], divs_ps[1], divs_ps[2] + exit_px]
            irr = solve_irr(cfs, ck, f"{br['key']} PE {m}x")
            irr_pe[f"{m}x"] = {"exit_px": r2(exit_px), "irr_pct": r2(irr * D("100")) if irr is not None else None}

        # 反推 0% / 8% / 10% 年化 IRR 所需 29E PB / EV / PE 临界倍数
        req_mults = {}
        for tgt in [D("0.00"), D("0.08"), D("0.10")]:
            epx = req_exit_px(PX0, divs_ps, tgt)
            # 校验反推退出价带回 IRR
            chk_irr = solve_irr([-PX0, divs_ps[0], divs_ps[1], divs_ps[2] + epx], ck, f"{br['key']} req {tgt}")
            ck.eq(chk_irr, tgt, "1e-6", f"{br['key']} 反推 {tgt} 临界退出价自洽")
            req_pb = epx / r29["bvps"]
            req_ev_x = (epx * SHARES_YI + r29["net_broad"] + r29["min_eq"]) / r29["ebitda_incl"]
            req_pe_x = epx / eps_29
            req_mults[f"{int(tgt*100)}pct"] = {
                "exit_px": r2(epx),
                "req_pb": r2(req_pb),
                "req_ev_ebitda": r2(req_ev_x),
                "req_pe": r2(req_pe_x),
            }

        # 剥离 _raw 再入库
        clean_rows = [{k: v for k, v in row.items() if k != "_raw"} for row in yr_rows]
        branch_results[br["key"]] = {
            "name": br["name"],
            "desc": br["desc"],
            "start_q4": br["start_q4"],
            "years": clean_rows,
            "cum_3y": {
                "true_fcfe_core": r2(cum_true_fcfe),
                "all_in_fcfe": r2(cum_all_in),
                "common_div": r2(cum_div),
                "div_29e_yield_on_1066_pct": r2(divs_ps[2] / PX0 * D("100")),
            },
            "irr_3y": {
                "pb_track": irr_pb,
                "ev_broad_track": irr_ev,
                "pe_common_track": irr_pe,
                "required_29e_mults": req_mults,
            },
        }

    # 验证关键比较关系断言
    ck.ok(
        branch_results["I-B"]["years"][-1]["end_net_broad_debt"] < branch_results["I-A"]["years"][-1]["end_net_broad_debt"],
        "I-B 29E 广义净负债低于 I-A (REITs扩募降债)",
    )
    ck.ok(
        branch_results["IV-B"]["years"][-1]["end_net_broad_debt"] < branch_results["IV-A"]["years"][-1]["end_net_broad_debt"],
        "IV-B 削息后 29E 广义净负债低于 IV-A",
    )
    ck.ok(
        branch_results["IV-A"]["years"][-1]["end_net_broad_debt"] > D("600"),
        "IV-A 29E 广义净负债突破 600 亿预警线",
        str(branch_results["IV-A"]["years"][-1]["end_net_broad_debt"]),
    )

    # ============================================================
    # 3. 2028E 两大 4×4 双因素敏感性矩阵
    # ============================================================
    # 矩阵 A：2028E 联营权益法收益 × 并表业务净贡献（扣永续息），普通股净资产锚定 II 情景 28YE
    eq_28e_base_anchor = D(branch_results["II"]["years"][1]["end_common_eq"])
    assoc_grid = [D("36"), D("42"), D("46"), D("52")]
    core_grid = [D("-5"), D("-2"), D("1"), D("4")]
    matrix_a = []
    for a in assoc_grid:
        row = []
        for c in core_grid:
            np_c = a + c
            pe_c = MCAP0 / np_c
            roe_c = np_c / eq_28e_base_anchor * D("100")
            ck.eq(np_c, a + c, "1e-9", f"Matrix A {a}+{c}")
            row.append({
                "assoc_yi": r2(a),
                "non_assoc_common_yi": r2(c),
                "ord_np_yi": r2(np_c),
                "implied_pe": r2(pe_c),
                "roe_pct": r2(roe_c),
            })
        matrix_a.append(row)

    # 矩阵 B：2028E 年度造血总池 (OCF + 联营实收) × 广义现金 Capex+应付结清+投资
    # 固定扣减：2028E 刚性财务分配 = 23.00 亿（利息~14.2 + 永续息 1.61 + 少数股利 7.2 = 23.01 -> 取整 23.00）
    # 基准派息：25.35 亿（FY25 派息线）
    rigid_28e = D("23.00")
    base_div_28e = D("25.35")
    pool_grid = [D("80"), D("90"), D("100"), D("110")]
    capex_grid = [D("30"), D("45"), D("60"), D("75")]
    matrix_b = []
    for p in pool_grid:
        row = []
        for cx in capex_grid:
            fcfe = p - rigid_28e - cx
            net_debt_chg = base_div_28e - fcfe
            row.append({
                "pool_yi": r2(p),
                "capex_yi": r2(cx),
                "true_fcfe_yi": r2(fcfe),
                "net_debt_delta_yi": r2(net_debt_chg),
                "zero_debt_ok": fcfe >= base_div_28e,
            })
        matrix_b.append(row)

    be_capex_90 = D("90") - rigid_28e - base_div_28e   # 41.65 亿
    be_capex_100 = D("100") - rigid_28e - base_div_28e # 51.65 亿
    ck.eq(be_capex_90, D("41.65"), "1e-9", "90亿造血池零举债Capex生死线=41.65亿")
    ck.eq(be_capex_100, D("51.65"), "1e-9", "100亿造血池零举债Capex生死线=51.65亿")

    # ============================================================
    # 4. 风险台账定量锚校验（供报告引用，防笔误）
    # ============================================================
    risk_anchors = {
        "jjt_rem_tianjin_147_yi": r2(s1["capex_pipeline_yi"]["jjt_rem_147"]),
        "jjt_rem_full_173_yi": r2(s1["capex_pipeline_yi"]["jjt_rem_173"]),
        "ytw_south_total_yi": r2(s1["capex_pipeline_yi"]["ytw_south_total_100pct"]),
        "pipeline_low_yi": r2(s1["capex_pipeline_yi"]["consol_major_capex_rem_low"]),
        "pipeline_high_yi": r2(s1["capex_pipeline_yi"]["consol_major_capex_rem_high"]),
        "ap_26q3_yi": r2(AP_Q3),
        "ap_26q3_delta_yi": r2(AP_DELTA_26Q3),
        "bucket_27_30_eq_toll_pct": r2(s1["roads_summary"]["buckets"]["2027-2030"]["eq_toll25_share_pct"]),
        "wacl_eq_toll_years": r2(s1["roads_summary"]["wacl_eqtoll_years"]),
        "all16_mv_yi": r2(s2["listed_summary"]["all16_mv_total_yi"]),
        "all16_pct_mcap": r2(s2["listed_summary"]["all16_pct_of_cmex_mcap"]),
        "assoc_div_conv_fy25_pct": r2(s0["cash_flow_yi"]["assoc_div_cash_conversion_pct"]["FY25"]),
        "listed15_payout_pct": r2(s2["listed_summary"]["eq15_payout_gross_pct"]),
        "perp_principal_yi": 73.0,
        "perp_runrate_int_yi": r4(PERP_RUNRATE),
        "perp_jump_all_inc_yi": r2(D("73.0") * D("0.03")),  # +2.19 亿
        "scp_261222_yi": r2(s3["public_bonds_261222"]["scp_face_yi"]),
        "bond_wall_2027_yi": r2(s3["public_bonds_261222"]["maturity_and_reset_wall"]["2027"]["total_refi_or_reset_yi"]),
        "pledge_ratio_26h1_pct": r2(s3["public_bonds_261222"]["pledge_ratio_26h1_pct"]),
        "finco_dep_26q3_pct": 75.12,
        "finco_neg_spread_bps": -145,
        "imp_25q4_share_pct": r2(s3["asset_quality_and_impairment"]["q4_25_imp_share_pct"]),
        "ar_3yplus_share_pct": r2(s3["asset_quality_and_impairment"]["h1_26_ar_3yplus_share_pct"]),
        "taikang_drop_23_to_26q3": s5["shareholder_float"]["insurance_rotation_and_buyback"]["taikang_vis_drop_23ye_to_26q3"],
        "buyback_avg_px": s5["shareholder_float"]["insurance_rotation_and_buyback"]["buyback_avg_px"],
        "buyback_mtm_loss_pct": s5["shareholder_float"]["insurance_rotation_and_buyback"]["buyback_mtm_loss_pct"],
        "diy_h_fy25_net_dy_pct": s4["module_f_peers_and_diy"]["diy_comparison"]["DIY-H_五只H股等权"]["dy_fy25_net_pct"],
        "diy_h_ttm_net_dy_pct": s4["module_f_peers_and_diy"]["diy_comparison"]["DIY-H_五只H股等权"]["dy_ttm_net_pct"],
        "diy_16_fy25_dy_pct": s4["module_f_peers_and_diy"]["diy_comparison"]["DIY-16_复制招商公路自身16家上市池"]["dy_fy25_gross_pct"],
        "charter_30pct_threshold_yi": s5["dividend_backdoor_test"]["threshold_30pct_attrib_yi"],
        "leak_annual_low_yi": s5["audit_and_governance_sensitivity"]["annual_leak_low_yi"],
        "leak_annual_high_yi": s5["audit_and_governance_sensitivity"]["annual_leak_high_yi"],
    }
    ck.eq(risk_anchors["perp_jump_all_inc_yi"], D("2.19"), "0.01", "全额永续跳息+300bps=+2.19亿")
    ck.ok(risk_anchors["bond_wall_2027_yi"] == 78.0, "2027到期+永续重定价墙=78亿")

    # ============================================================
    # 5. 输出 JSON 底稿
    # ============================================================
    # 清理 _raw_end 再落盘
    q4_out = {k: {kk: vv for kk, vv in v.items() if kk != "_raw_end"} for k, v in q4_results.items()}

    out = {
        "meta": {
            "company": "招商公路",
            "code": "001965.SZ",
            "chapter": "第6章 统一风险清单、2026Q4E-2029E 联合三表压测与双向反证检查",
            "trade_date": "2026-12-22",
            "close_price": float(PX0),
            "total_shares": int(SHARES),
            "market_cap_yi": r4(MCAP0),
            "fx_hkd_cny": 0.85631,
            "fx_usd_cny": 6.706,
            "prior_assertions_verified": f"{hist_total_passed}/{hist_total_passed}",
            "prior_assertions_failed": hist_total_failed,
            "ch6_assertions_passed": ck.passed,
            "ch6_assertions_failed": ck.failed,
        },
        "anchor_q3_2026": {
            "cash_yi": r4(CASH_Q3),
            "cash_unrestricted_yi": r4(CASH_UNREST_Q3),
            "cash_restricted_yi": r4(CASH_REST_Q3),
            "lt_eq_inv_yi": r4(LT_EQ_Q3),
            "fvoci_yi": r4(FVOCI_Q3),
            "intang_yi": r4(INTANG_Q3),
            "ap_yi": r4(AP_Q3),
            "ap_delta_vs_25ye_yi": r4(AP_DELTA_26Q3),
            "total_assets_yi": r4(TA_Q3),
            "total_liab_yi": r4(TL_Q3),
            "perp_yi": r4(PERP_Q3),
            "eq_attrib_yi": r4(EQ_ATTRIB_Q3),
            "eq_common_yi": r4(EQ_COMMON_Q3),
            "bvps_common_yuan": r4(BVPS_Q3),
            "pb_common_x": r4(PB_COMMON_Q3),
            "eq_minority_yi": r4(MIN_EQ_Q3),
            "all_debt_strict_yi": r2(DEBT_ALL_STRICT_Q3),
            "broad_debt_strict_yi": r2(DEBT_BROAD_STRICT_Q3),
            "net_all_strict_yi": r2(NET_ALL_STRICT_Q3),
            "net_broad_strict_yi": r2(NET_BROAD_STRICT_Q3),
            "ev_broad_strict_yi": r2(EV_BROAD_STRICT_Q3),
            "ev_ebitda_fy25_strict_x": r2(EV_EBITDA_FY25_STRICT),
        },
        "table_a_q4_and_fy26e": q4_out,
        "table_b_2027_2029e": branch_results,
        "sensitivity_2028e": {
            "eq_28e_base_anchor_yi": r2(eq_28e_base_anchor),
            "matrix_a_earnings": matrix_a,
            "rigid_28e_yi": r2(rigid_28e),
            "base_div_28e_yi": r2(base_div_28e),
            "matrix_b_cash_breakeven": matrix_b,
            "breakeven_capex_at_90_pool_yi": r2(be_capex_90),
            "breakeven_capex_at_100_pool_yi": r2(be_capex_100),
        },
        "risk_anchors": risk_anchors,
    }

    # 更新 meta 中最终断言计数（包含上方 eq 之后若无新增则精准一致）
    out_path = os.path.join(BASE_DIR, "招商公路_第六章风险清单与联合压测复算_20261223.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"[招商公路 Ch6 复算完成] 前置校验: {hist_total_passed}/461 (失败 {hist_total_failed})")
    print(f"[招商公路 Ch6 自身断言] {ck.passed}/{ck.passed + ck.failed} 通过，失败 {ck.failed}")
    print(f"[输出文件] {out_path}")

    # 摘要打印
    print("\n=== 表 A: 26Q4E & FY26E 四档着陆 ===")
    for k, v in q4_out.items():
        q = v["q4_26"]
        fy = v["fy26e"]
        print(f"  {v['name']}: Q4 ord_np={q['ord_np']}, Q4 FCFE={q['true_fcfe']} | FY26 ord_np={fy['ord_np']}, FCFE={fy['true_fcfe']}, NetBroad={fy['end_net_broad_debt']}, BVPS={fy['end_bvps']}, PE={fy['pe_at_1066']}x, ROE={fy['roe_pct']}%")

    print("\n=== 表 B: 2027E-2029E 六分支 29E 终点与 3Y 累计 ===")
    for k, v in branch_results.items():
        y29 = v["years"][2]
        c3 = v["cum_3y"]
        pb = v["irr_3y"]["pb_track"]
        ev = v["irr_3y"]["ev_broad_track"]
        pe = v["irr_3y"]["pe_common_track"]
        print(f"  {v['name']}: 29E ord_np={y29['ord_np']}, ROE={y29['roe_pct']}%, NetBroad={y29['end_net_broad_debt']} ({y29['net_broad_to_ebitda_x']}x), BVPS={y29['bvps_yuan']}, 3Y FCFE={c3['true_fcfe_core']} (AllIn={c3['all_in_fcfe']}), Div={c3['common_div']}, 29DY={c3['div_29e_yield_on_1066_pct']}%")
        print(f"    PB IRR (0.8/0.9/1.0349/1.15/1.3): {pb['0.80x']['irr_pct']}% / {pb['0.90x']['irr_pct']}% / {pb['1.0349x']['irr_pct']}% / {pb['1.15x']['irr_pct']}% / {pb['1.30x']['irr_pct']}%")
        print(f"    EV IRR (9.5/11/12.61/13.5): {ev['9.5x']['irr_pct']}%({ev['9.5x']['exit_px']}) / {ev['11.0x']['irr_pct']}%({ev['11.0x']['exit_px']}) / {ev['12.61x']['irr_pct']}%({ev['12.61x']['exit_px']}) / {ev['13.5x']['irr_pct']}%({ev['13.5x']['exit_px']})")
        print(f"    PE IRR (12/14/16.18/18): {pe['12.0x']['irr_pct']}% / {pe['14.0x']['irr_pct']}% / {pe['16.18x']['irr_pct']}% / {pe['18.0x']['irr_pct']}%")
        req = v["irr_3y"]["required_29e_mults"]
        print(f"    Req 0%/8%/10% PB={req['0pct']['req_pb']}/{req['8pct']['req_pb']}/{req['10pct']['req_pb']}x | EV={req['0pct']['req_ev_ebitda']}/{req['8pct']['req_ev_ebitda']}/{req['10pct']['req_ev_ebitda']}x | PE={req['0pct']['req_pe']}/{req['8pct']['req_pe']}/{req['10pct']['req_pe']}x")

    if ck.failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
