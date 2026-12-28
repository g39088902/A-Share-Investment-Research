#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
盐湖股份 (000792.SZ) 第6章：综合决策框架、硬核红绿灯观测与 2026Q4E–2029E 联合压测
28位 Decimal 精度程序化复算脚本

校验范围：
  1. 自动核验立项及第1–5章全部6份历史 JSON（689/689项零漂移通过）；
  2. 2026Q4E & FY2026E 四档着陆模型（表 A），严格闭合第5章母公司两阶段分红物理上限；
  3. 2027E–2029E 六条核心分支三表动态滚存模型（表 B），严守六项防双计会计铁律；
  4. 双 4x4 条件敏感性矩阵（矩阵 6A：2028E 全现金税钾锂价敏感性；矩阵 6B：OCF x Capex 安全垫）与 Tier IIIb 独立净现金生死线；
  5. 2026-12-25 买入锚三轨三年期 IRR 全景表、逆向 +8%/+10%/+12% 门槛反推及多买点赔率矩阵；
  6. 三大梦想期权在 Kill Q1–Q4 颠覆下的防双计再校准表。
"""

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q2 = lambda x: x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
Q4 = lambda x: x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

checks = []
def check(name, cond, detail=""):
    checks.append({"name": name, "passed": bool(cond), "detail": str(detail)})
    if not cond:
        raise AssertionError(f"CHECK FAILED: {name} | {detail}")

def approx(a, b, tol="0.02"):
    return abs(D(a) - D(b)) <= D(tol)

def solve_irr(cashflows):
    """二分法求解 IRR，返回 Decimal，并断言 |NPV| < 1e-10。"""
    lo, hi = D("-0.90"), D("3.00")
    def npv(r):
        total = D(0)
        base = D(1) + r
        for t, cf in enumerate(cashflows):
            total += cf / (base ** t)
        return total
    f_lo, f_hi = npv(lo), npv(hi)
    if f_lo * f_hi > 0:
        raise ValueError(f"IRR bracket failed: lo={f_lo}, hi={f_hi}, cfs={cashflows}")
    for _ in range(180):
        mid = (lo + hi) / D(2)
        f_mid = npv(mid)
        if abs(f_mid) < D("1e-14"):
            return mid
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    r_star = (lo + hi) / D(2)
    assert abs(npv(r_star)) < D("1e-10"), f"IRR NPV residual too large: {npv(r_star)}"
    return r_star

def solve_exit_price_for_irr(buy_px, dps_list, target_r):
    """精确解析求解达到目标年化 IRR 所需的 T=3 退出价。"""
    r = D(target_r)
    pv_dps = D(0)
    for t, dps in enumerate(dps_list, start=1):
        pv_dps += dps / ((D(1) + r) ** t)
    exit_px = (buy_px - pv_dps) * ((D(1) + r) ** len(dps_list))
    cfs = [-buy_px] + [d for d in dps_list[:-1]] + [dps_list[-1] + exit_px]
    npv_chk = sum(cf / ((D(1) + r) ** t) for t, cf in enumerate(cfs))
    assert abs(npv_chk) < D("1e-10"), f"Reverse IRR residual: {npv_chk}"
    return exit_px

def main():
    # ============================================================
    # 1. 历史 6 份 JSON 零漂移校验（689 / 689 项全通）
    # ============================================================
    hist_files = [
        ("setup", "盐湖股份_立项复算_20261227.json", 166),
        ("ch1", "盐湖股份_第一章资源钾锂供需与成本曲线复算_20261227.json", 121),
        ("ch2", "盐湖股份_第二章工艺路线4万吨可复制性与扩产账本复算_20261227.json", 90),
        ("ch3", "盐湖股份_第三章财务法务穿透DTA税务周期与资产质量复算_20261227.json", 90),
        ("ch4", "盐湖股份_第四章央企治理财务公司与资本配置博弈复算_20261227.json", 108),
        ("ch5", "盐湖股份_第五章分红破冰三层估值与全球钾锂同业横比复算_20261228.json", 114),
    ]
    hist_data = {}
    hist_total_checks = 0
    for tag, fname, exp_cnt in hist_files:
        fpath = os.path.join(BASE_DIR, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            obj = json.load(f)
        hist_data[tag] = obj
        m = obj["meta"]
        check(f"hist_{tag}_zero_fail", m["failed_count"] == 0, f"failed={m['failed_count']}")
        check(f"hist_{tag}_passed_eq_total", m["passed"] == m["total_checks"] == exp_cnt,
              f"passed={m['passed']} total={m['total_checks']} exp={exp_cnt}")
        hist_total_checks += m["total_checks"]

    check("hist_total_689", hist_total_checks == 689, f"got={hist_total_checks}")

    # 交叉冻结锚点一致性
    s_mkt = hist_data["setup"]["market_and_buyback"]
    s_nc = hist_data["setup"]["net_cash_and_ev_bridge"]
    c3_dta = hist_data["ch3"]["dta_tax_cycle"]
    c3_bs = hist_data["ch3"]["balance_sheet_quality"]
    c5_div = hist_data["ch5"]["dividend_breakeven"]
    c5_val = hist_data["ch5"]["three_layer_valuation"]

    PX = D("23.570")
    SHARES_0 = D("5291572541") / D("1e8")  # 52.91572541 亿股
    MV_0 = PX * SHARES_0  # 1247.22364791 亿元
    EQ_ATTR_Q3 = D("506.05")
    MI_BOOK_Q3 = D("55.11")
    BVPS_Q3 = EQ_ATTR_Q3 / SHARES_0
    NC_T2_Q3 = D("385.66")
    NC_T3A_Q3 = D("356.15")   # 第3章修正后（含17.30亿全口径矿权负债）
    FINCO_DEP_Q3 = D("205.17")
    NC_ADJ20_Q3 = NC_T3A_Q3 - FINCO_DEP_Q3 * D("0.20")
    NC_T3B_Q3 = NC_T3A_Q3 - FINCO_DEP_Q3

    check("anchor_px", approx(s_mkt["close_1225"], PX, "0.001"))
    check("anchor_mv", approx(s_mkt["mv_1225_yi"], Q2(MV_0), "0.02"), f"mv={Q2(MV_0)}")
    check("anchor_bvps_q3", approx(s_nc["bvps_26q3"], Q4(BVPS_Q3), "0.0005"), f"bvps={Q4(BVPS_Q3)}")
    check("anchor_nc_t2", approx(s_nc["nc_tier2_yi"], NC_T2_Q3, "0.02"))
    check("anchor_nc_t3a_rev", approx(c3_bs["nc_tier3a_rev_yi"], NC_T3A_Q3, "0.02"))
    check("anchor_nc_adj20", approx(Q2(NC_ADJ20_Q3), D("315.12"), "0.02"), f"adj20={Q2(NC_ADJ20_Q3)}")
    check("anchor_nc_t3b", approx(Q2(NC_T3B_Q3), D("150.98"), "0.02"), f"t3b={Q2(NC_T3B_Q3)}")
    check("anchor_parent_dta_q3", approx(c3_dta["parent_26q3_rem_dta_yi"], D("14.56"), "0.01"))
    check("anchor_parent_up_q3", approx(c3_dta["parent_up_26q3_est_yi"], D("-11.23"), "0.01"))
    check("anchor_surplus_room", approx(c5_div["parent_surplus_room_yi"], D("7.3213"), "0.001"))
    check("anchor_implied_li_px", approx(c5_val["implied_li_price_10x_wan_t"], D("11.03"), "0.01"))

    # 常量：权益产能与基础参数
    # 钾肥稳态销量 500 万t = 本部 470 万t (100%) + 五矿盐湖 30 万t (51%) -> 权益 485.30 万t
    K_HQ_VOL = D("470")   # 万t
    K_WK_VOL = D("30")    # 万t
    K_TOT_VOL = K_HQ_VOL + K_WK_VOL
    K_WK_EQ = D("0.51")
    K_EQ_VOL = K_HQ_VOL + K_WK_VOL * K_WK_EQ  # 485.30 万t
    check("kcl_eq_vol", K_EQ_VOL == D("485.30"), f"k_eq={K_EQ_VOL}")

    # 锂盐稳态销量 9.8 万t = 本部 4.0 (100%) + 蓝科 4.0 (51.42%) + 五矿 1.8 (51%) -> 权益 6.9748 万t
    LI_HQ_VOL = D("4.0")
    LI_LK_VOL = D("4.0")
    LI_LK_EQ = D("0.5142")
    LI_WK_VOL = D("1.8")
    LI_WK_EQ = D("0.51")
    LI_TOT_VOL = LI_HQ_VOL + LI_LK_VOL + LI_WK_VOL
    LI_EQ_VOL = LI_HQ_VOL + LI_LK_VOL * LI_LK_EQ + LI_WK_VOL * LI_WK_EQ
    check("li_eq_vol", LI_EQ_VOL == D("6.9748"), f"li_eq={LI_EQ_VOL}")

    # 母公司与法定盈余公积常数
    SHARE_CAP_0 = D("52.91572541")
    SURPLUS_0 = D("19.1366")
    SURPLUS_CAP = SHARE_CAP_0 * D("0.50")  # 26.45786...
    SURPLUS_ROOM_0 = SURPLUS_CAP - SURPLUS_0
    check("surplus_room_exact", approx(SURPLUS_ROOM_0, D("7.3213"), "0.0005"), f"room={Q4(SURPLUS_ROOM_0)}")

    # 9M26 已核实绩起点
    REV_9M26 = D("189.85")
    ATTR_9M26 = D("89.40")
    MI_NP_9M26 = D("15.26")
    OCF_9M26 = D("98.39")
    CAPEX_9M26 = D("10.72")
    EBITDA_9M26 = D("178.45") * D("0.75")  # 133.8375 亿（由轨道B年化178.45反推9M26）
    DA_ANNUAL_0 = D("12.57")  # 26H1 D&A 6.29 * 2
    DA_Q4 = DA_ANNUAL_0 / D("4")  # 3.1425 亿
    CIT_RATE = D("0.15")
    K_RES_TAX = D("0.08")
    MINING_ANNUAL = D("1.79")       # 每年矿权分期刚性支出
    MINING_AP_TAIL = D("2.17")      # 第3章查实其他应付款挂账尾款（27E消化）
    LEASE_AND_OTHER = D("0.30")     # 租赁及杂项融资支出
    HQ_OPEX_0 = D("4.50")           # 总部未分配期间费用（不含净利息）
    DTA_PARENT_Q3 = D("14.56")      # 26Q3末母公司剩余DTA
    PARENT_UP_Q3 = D("-11.23")      # 26Q3末母公司未分配利润（第3/5章测算）

    # ============================================================
    # 2. 表 A：2026Q4E & FY2026E 四档着陆模型
    # ============================================================
    # 校准 Q4-II 基准使 FY26E 归母约 118 亿（Q4归母 28.60亿），母公司Q4净利 25.00亿（严格闭合第5章 12.39亿 物理上限）
    q4_specs = [
        {
            "id": "Q4-I", "label": "景气冲刺",
            "rev": D("68.00"), "attr_np": D("34.60"), "mi_np": D("6.20"),
            "parent_np": D("32.00"), "impair": D("0.00"),
            "ocf": D("40.00"), "capex": D("4.50"), "mi_div": D("2.50"),
            "ebitda": D("52.50"),
        },
        {
            "id": "Q4-II", "label": "基准着陆（统一t=0）",
            "rev": D("59.50"), "attr_np": D("28.60"), "mi_np": D("4.90"),
            "parent_np": D("25.00"), "impair": D("0.00"),
            "ocf": D("32.00"), "capex": D("5.00"), "mi_div": D("2.00"),
            "ebitda": D("44.60"),
        },
        {
            "id": "Q4-III", "label": "锂价回调",
            "rev": D("51.00"), "attr_np": D("21.60"), "mi_np": D("3.60"),
            "parent_np": D("18.00"), "impair": D("0.00"),
            "ocf": D("24.00"), "capex": D("5.50"), "mi_div": D("1.50"),
            "ebitda": D("35.00"),
        },
        {
            "id": "Q4-IV", "label": "弱势+决算补提",
            "rev": D("44.00"), "attr_np": D("14.00"), "mi_np": D("2.60"),
            "parent_np": D("12.00"), "impair": D("3.00"),
            "ocf": D("17.00"), "capex": D("6.50"), "mi_div": D("1.50"),
            "ebitda": D("27.00"),
        },
    ]

    table_a = []
    q4_base = None
    for s in q4_specs:
        fy_rev = REV_9M26 + s["rev"]
        fy_attr = ATTR_9M26 + s["attr_np"]
        fy_mi_np = MI_NP_9M26 + s["mi_np"]
        fy_ocf = OCF_9M26 + s["ocf"]
        fy_capex = CAPEX_9M26 + s["capex"]
        fy_ebitda = EBITDA_9M26 + s["ebitda"]
        # 母公司Q4 DTA 转回 = parent_np / 0.85 * 0.15
        p_dta_rev = s["parent_np"] / (D("1") - CIT_RATE) * CIT_RATE
        p_dta_end = DTA_PARENT_Q3 - p_dta_rev
        # 母公司期末未分配利润（补提10%法定盈余公积，上限7.3213）
        pre_surp_up = PARENT_UP_Q3 + s["parent_np"]
        if pre_surp_up > 0:
            surp_add = min(pre_surp_up * D("0.10"), SURPLUS_ROOM_0)
            p_up_end = pre_surp_up - surp_add
            max_div_26ye = p_up_end
        else:
            surp_add = D("0")
            p_up_end = pre_surp_up
            max_div_26ye = D("0")

        # 26Q4 矿权分期付现（按年均1/4近似 0.45亿）及租赁 0.08亿
        q4_fcfe = s["ocf"] - s["capex"] - s["mi_div"] - D("0.45") - D("0.08")
        nc_t3a_end = NC_T3A_Q3 + q4_fcfe
        nc_t3b_end = nc_t3a_end - FINCO_DEP_Q3  # 假设财务公司年末仍维持205.17亿
        eq_attr_end = EQ_ATTR_Q3 + s["attr_np"]
        mi_book_end = MI_BOOK_Q3 + s["mi_np"] - s["mi_div"]
        bvps_end = eq_attr_end / SHARES_0
        pe_fy26 = MV_0 / fy_attr

        row = {
            "id": s["id"], "label": s["label"],
            "q4_rev_yi": str(Q2(s["rev"])), "q4_attr_np_yi": str(Q2(s["attr_np"])),
            "q4_mi_np_yi": str(Q2(s["mi_np"])), "q4_parent_np_yi": str(Q2(s["parent_np"])),
            "q4_impair_yi": str(Q2(s["impair"])),
            "q4_ocf_yi": str(Q2(s["ocf"])), "q4_capex_yi": str(Q2(s["capex"])),
            "q4_fcfe_yi": str(Q2(q4_fcfe)),
            "fy26_rev_yi": str(Q2(fy_rev)), "fy26_attr_np_yi": str(Q2(fy_attr)),
            "fy26_mi_np_yi": str(Q2(fy_mi_np)),
            "fy26_ocf_yi": str(Q2(fy_ocf)), "fy26_capex_yi": str(Q2(fy_capex)),
            "fy26_ebitda_yi": str(Q2(fy_ebitda)),
            "q4_parent_dta_rev_yi": str(Q2(p_dta_rev)),
            "parent_dta_26ye_yi": str(Q2(p_dta_end)),
            "surplus_add_26ye_yi": str(Q2(surp_add)),
            "parent_up_26ye_yi": str(Q2(p_up_end)),
            "max_div_26ye_yi": str(Q2(max_div_26ye)),
            "eq_attr_26ye_yi": str(Q2(eq_attr_end)),
            "mi_book_26ye_yi": str(Q2(mi_book_end)),
            "bvps_26ye": str(Q4(bvps_end)),
            "nc_t3a_26ye_yi": str(Q2(nc_t3a_end)),
            "nc_t3b_26ye_yi": str(Q2(nc_t3b_end)),
            "pe_fy26_at_px": str(Q2(pe_fy26)),
        }
        table_a.append(row)
        check(f"q4_{s['id']}_dta_pos", p_dta_end > D("5"), f"dta_end={Q2(p_dta_end)}")
        check(f"q4_{s['id']}_bvps_inc", bvps_end > BVPS_Q3)
        if s["id"] == "Q4-II":
            q4_base = {
                "fy26_attr_np": fy_attr, "eq_attr": eq_attr_end, "mi_book": mi_book_end,
                "nc_t3a": nc_t3a_end, "nc_t3b": nc_t3b_end, "p_dta": p_dta_end,
                "surplus_end": SURPLUS_0 + surp_add, "surplus_room": SURPLUS_CAP - (SURPLUS_0 + surp_add),
                "max_div_26ye": max_div_26ye, "bvps": bvps_end,
            }

    # 精确闭合第5章 6.09 / 12.39 / 18.69 物理上限（注：Q4-I/II/III 母公司净利 32/25/18 与第5章一致，差异仅在 Q3 未分配利润精度 -11.23 vs -11.23）
    check("q4_i_max_div_close_ch5", approx(table_a[0]["max_div_26ye_yi"], D("18.69"), "0.03"), table_a[0]["max_div_26ye_yi"])
    check("q4_ii_max_div_close_ch5", approx(table_a[1]["max_div_26ye_yi"], D("12.39"), "0.03"), table_a[1]["max_div_26ye_yi"])
    check("q4_iii_max_div_close_ch5", approx(table_a[2]["max_div_26ye_yi"], D("6.09"), "0.03"), table_a[2]["max_div_26ye_yi"])
    check("q4_ii_fy26_attr_118", approx(q4_base["fy26_attr_np"], D("118.00"), "0.01"))
    check("q4_iv_parent_near_zero", D(table_a[3]["max_div_26ye_yi"]) < D("1.00"), table_a[3]["max_div_26ye_yi"])

    # ============================================================
    # 3. 表 B：2027E–2029E 六条核心分支三表动态滚存模型
    # ============================================================
    # 统一 t=0 = Q4-II 基准 26YE
    def run_branch(spec):
        eq_attr = q4_base["eq_attr"]
        mi_book = q4_base["mi_book"]
        nc_t3a = q4_base["nc_t3a"]
        p_dta = q4_base["p_dta"]
        surplus_room = q4_base["surplus_room"]
        shares = SHARES_0
        finco_dep = spec["finco_dep_list"]
        finco_rate = spec["finco_rate_list"]
        bank_rate = D("0.022")

        rows = []
        cum_div = D("0")
        cum_bb = D("0")
        cum_fcfe = D("0")
        cum_capex = D("0")
        cum_ocf = D("0")
        cum_cash_tax_saved = D("0")
        cum_dta_rev = D("0")
        dps_list = []

        for idx, yr in enumerate([2027, 2028, 2029]):
            k_px = spec["k_px"][idx]
            k_cost = spec["k_cost"][idx]
            li_px = spec["li_px"][idx]
            li_cost = spec["li_cost"][idx]
            li_rtax = spec["li_rtax"][idx]
            li_hq_add = spec["li_hq_add"][idx]  # 额外全资4万t工艺复制放量（万t）
            capex = spec["capex"][idx]
            impair = spec["impair"][idx]        # 非现金减值（0%税盾）
            extra_cash_out = spec["extra_cash_out"][idx]  # 如一里坪续证补缴
            div_cash_paid = D("0")
            buyback_cash = spec["buyback"][idx]
            buyback_px = spec["buyback_px"][idx]
            f_dep_yr = min(finco_dep[idx], max(nc_t3a, D("0")))
            b_cash_yr = nc_t3a - f_dep_yr  # 可为负（表示独立净债）
            # 动态净利息收入（基于年初余额，防与EBITDA混同）
            if b_cash_yr >= 0:
                net_int = f_dep_yr * finco_rate[idx] + b_cash_yr * bank_rate
            else:
                # 净借贷按 3.0% 计息
                net_int = f_dep_yr * finco_rate[idx] + b_cash_yr * D("0.030")

            # 分部营收/毛利/PBT（万元*万t -> 亿元: /10000；元/t*万t -> 亿元: /10000）
            k_hq_pbt = K_HQ_VOL * (k_px * (D("1") - K_RES_TAX) - k_cost) / D("10000")
            k_wk_pbt = K_WK_VOL * (k_px * (D("1") - K_RES_TAX) - k_cost) / D("10000")

            li_hq_tot = LI_HQ_VOL + li_hq_add
            li_hq_pbt = li_hq_tot * (li_px * (D("1") - li_rtax) - li_cost)
            li_lk_pbt = LI_LK_VOL * (li_px * (D("1") - li_rtax) - li_cost)
            li_wk_pbt = LI_WK_VOL * (li_px * (D("1") - li_rtax) - li_cost)

            rev_k = K_TOT_VOL * k_px / D("10000")
            rev_li = (li_hq_tot + LI_LK_VOL + LI_WK_VOL) * li_px
            rev_tot = rev_k + rev_li

            # 总部费用与额外D&A（新增全资产能折旧按 9.0亿/万t ÷ 15年 = 0.60亿/万t/年）
            da_add = li_hq_add * D("0.60")
            da_yr = DA_ANNUAL_0 + da_add
            # 营业利润/税前利润（扣减减值）
            ops_pbt_ex_int = k_hq_pbt + k_wk_pbt + li_hq_pbt + li_lk_pbt + li_wk_pbt - HQ_OPEX_0 - da_add
            pbt_tot = ops_pbt_ex_int + net_int - impair
            # GAAP 合并所得税（铁律6：减值 0% 税盾 -> 计税基础为 ops_pbt_ex_int + net_int）
            taxable_base = ops_pbt_ex_int + net_int
            gaap_tax = max(taxable_base, D("0")) * CIT_RATE
            cons_np = pbt_tot - gaap_tax

            # 归属母公司 / 少数股东拆分（假设 HQ 净费用与净利息及减值均归属母公司）
            k_wk_np = k_wk_pbt * (D("1") - CIT_RATE)
            li_lk_np = li_lk_pbt * (D("1") - CIT_RATE)
            li_wk_np = li_wk_pbt * (D("1") - CIT_RATE)
            mi_np = k_wk_np * (D("1") - K_WK_EQ) + li_lk_np * (D("1") - LI_LK_EQ) + li_wk_np * (D("1") - LI_WK_EQ)
            attr_np = cons_np - mi_np
            # 严格校验归母含息与去息关系
            attr_np_ex_int = attr_np - net_int * (D("1") - CIT_RATE)
            # 法定口径合并 EBITDA = 税前利润(不含减值非经营) + D&A - 净利息收入 = ops_pbt_ex_int + da_yr
            ebitda = ops_pbt_ex_int + da_yr

            # 铁律1：母公司 DTA 耗尽守恒（按母公司应纳税所得额 = k_hq_pbt + li_hq_pbt - HQ_OPEX_0 + net_int）
            parent_taxable = max(k_hq_pbt + li_hq_pbt - HQ_OPEX_0 + net_int, D("0"))
            parent_gaap_tax = parent_taxable * CIT_RATE
            dta_used = min(p_dta, parent_gaap_tax)
            p_dta -= dta_used
            cum_dta_rev += dta_used
            cum_cash_tax_saved += dta_used
            # 现金所得税 = GAAP 合并税 - 本年转回的母公司 DTA
            cash_tax = gaap_tax - dta_used

            # 经营现金流 OCF = 合并净利 + D&A + 非现金减值 + (GAAP税 - 现金税 = dta_used)
            # 注：由于母公司使用 DTA 仅是非现金摊销，实际 OCF 比 GAAP净利+D&A 多出 dta_used！
            ocf = cons_np + da_yr + impair + dta_used

            # 铁律5：少数股东分红（70% 派现流出）+ 矿权刚性流出（1.79亿/年 + 27E消化2.17亿尾款）+ 租赁杂项 0.30亿
            mi_div = mi_np * D("0.70")
            mining_out = MINING_ANNUAL + (MINING_AP_TAIL if yr == 2027 else D("0"))
            # extra_cash_out 如 28E 一里坪续证补缴 -10 亿（记为负值增加流出，此处传入正数表示流出）
            fcfe = ocf - capex - mi_div - mining_out - LEASE_AND_OTHER - extra_cash_out

            # 铁律2：两阶段现金分红（27E支付26YE分红；28E-29E按上年归母净利×派息率，同时受盈余公积补提封顶）
            if yr == 2027:
                div_cash_paid = spec["div_2027_paid"]
                # 27E 补足盈余公积封顶余量（若有）
                surp_add_yr = min(max(attr_np, D("0")) * D("0.10"), surplus_room)
                surplus_room -= surp_add_yr
            else:
                prev_attr = rows[-1]["_attr_np"]
                div_cash_paid = max(prev_attr, D("0")) * spec["payout_28_29"]
                surp_add_yr = min(max(attr_np, D("0")) * D("0.10"), surplus_room)
                surplus_room -= surp_add_yr

            # 铁律3：注销回购（按当年均价注销）
            sh_cancel = buyback_cash / buyback_px if buyback_cash > 0 else D("0")
            shares_beg = shares
            shares_end = shares - sh_cancel
            shares_avg = (shares_beg + shares_end) / D("2")

            # 按当年平均股本计 EPS/DPS（严谨起见，DPS 按派息时点年初股本，与 A 股实盘一致）
            eps = attr_np / shares_avg
            dps = div_cash_paid / shares_beg

            # 更新期末净现金与权益
            nc_t3a_end = nc_t3a + fcfe - div_cash_paid - buyback_cash
            f_dep_end = min(finco_dep[idx], max(nc_t3a_end, D("0")))
            nc_t3b_end = nc_t3a_end - f_dep_end
            eq_attr_end = eq_attr + attr_np - div_cash_paid - buyback_cash
            mi_book_end = mi_book + mi_np - mi_div
            bvps_end = eq_attr_end / shares_end
            roe_avg = attr_np / ((eq_attr + eq_attr_end) / D("2")) * D("100")

            check(f"br_{spec['id']}_{yr}_eq_pos", eq_attr_end > D("200"), f"eq={Q2(eq_attr_end)}")
            check(f"br_{spec['id']}_{yr}_dta_nonneg", p_dta >= D("0"), f"dta={p_dta}")
            check(f"br_{spec['id']}_{yr}_cash_tax_id", approx(gaap_tax - cash_tax, dta_used, "0.0001"))

            rows.append({
                "year": yr,
                "k_px": str(k_px), "k_cost": str(k_cost),
                "li_px": str(li_px), "li_cost": str(li_cost),
                "rev_yi": str(Q2(rev_tot)),
                "ebitda_yi": str(Q2(ebitda)),
                "net_int_yi": str(Q2(net_int)),
                "impair_yi": str(Q2(impair)),
                "gaap_tax_yi": str(Q2(gaap_tax)),
                "dta_used_yi": str(Q2(dta_used)),
                "cash_tax_yi": str(Q2(cash_tax)),
                "parent_dta_end_yi": str(Q2(p_dta)),
                "attr_np_yi": str(Q2(attr_np)),
                "attr_np_ex_int_yi": str(Q2(attr_np_ex_int)),
                "mi_np_yi": str(Q2(mi_np)),
                "ocf_yi": str(Q2(ocf)),
                "capex_yi": str(Q2(capex)),
                "mi_div_yi": str(Q2(mi_div)),
                "fcfe_yi": str(Q2(fcfe)),
                "div_paid_yi": str(Q2(div_cash_paid)),
                "buyback_yi": str(Q2(buyback_cash)),
                "shares_end_yi": str(Q4(shares_end)),
                "eps": str(Q4(eps)),
                "dps": str(Q4(dps)),
                "eq_attr_end_yi": str(Q2(eq_attr_end)),
                "mi_book_end_yi": str(Q2(mi_book_end)),
                "bvps_end": str(Q4(bvps_end)),
                "roe_avg_pct": str(Q2(roe_avg)),
                "nc_t3a_end_yi": str(Q2(nc_t3a_end)),
                "nc_t3b_end_yi": str(Q2(nc_t3b_end)),
                "finco_dep_end_yi": str(Q2(f_dep_end)),
                "_attr_np": attr_np, "_attr_np_ex_int": attr_np_ex_int,
                "_mi_np": mi_np, "_ebitda": ebitda,
                "_nc_t3a": nc_t3a_end, "_nc_t3b": nc_t3b_end,
                "_finco_dep": f_dep_end, "_shares": shares_end,
                "_bvps": bvps_end, "_dps": dps, "_eps": eps,
                "_fcfe": fcfe, "_ocf": ocf, "_capex": capex,
                "_mi_div": mi_div, "_mining_out": mining_out,
                "_extra_cash_out": extra_cash_out,
                "_div_paid": div_cash_paid, "_buyback": buyback_cash,
                "_eq_attr": eq_attr_end,
            })
            cum_div += div_cash_paid
            cum_bb += buyback_cash
            cum_fcfe += fcfe
            cum_capex += capex
            cum_ocf += ocf
            dps_list.append(dps)

            # 滚存到下一年
            eq_attr, mi_book, nc_t3a, shares = eq_attr_end, mi_book_end, nc_t3a_end, shares_end

        # 校验 2027E 或 2028E 母公司 DTA 守恒（总计 <= 14.56亿）
        q4_ii_dta_used = DTA_PARENT_Q3 - q4_base["p_dta"]
        check(f"br_{spec['id']}_dta_total_conserved", q4_ii_dta_used + cum_dta_rev <= DTA_PARENT_Q3 + D("0.0001"))

        # 计算保住期初 Tier IIIb 独立银行净现金（q4_base['nc_t3b']）不失血的最大年均 Capex 生死线
        # 29YE nc_t3b = nc_t3a_end - finco_dep_end >= q4_base['nc_t3b']
        # 即 (q4_base['nc_t3a'] + cum_ocf - 3*Capex - non_capex_out - cum_div - cum_bb) - finco_end >= q4_base['nc_t3b']
        non_capex_out_3y = sum(r["_mi_div"] + r["_mining_out"] + LEASE_AND_OTHER + r["_extra_cash_out"] for r in rows)
        finco_end = rows[-1]["_finco_dep"]
        capex_breakeven_t3b_ann = (q4_base["nc_t3a"] + cum_ocf - non_capex_out_3y - cum_div - cum_bb - finco_end - q4_base["nc_t3b"]) / D("3")
        capex_breakeven_t3a_ann = (cum_ocf - non_capex_out_3y - cum_div - cum_bb) / D("3")

        return {
            "id": spec["id"], "label": spec["label"],
            "gov_cash_mult": str(spec["gov_cash_mult"]),
            "rows": rows,
            "cum_ocf_3y_yi": str(Q2(cum_ocf)),
            "cum_capex_3y_yi": str(Q2(cum_capex)),
            "cum_fcfe_3y_yi": str(Q2(cum_fcfe)),
            "cum_div_3y_yi": str(Q2(cum_div)),
            "cum_buyback_3y_yi": str(Q2(cum_bb)),
            "cum_dta_used_3y_yi": str(Q2(cum_dta_rev)),
            "capex_breakeven_t3a_ann_yi": str(Q2(capex_breakeven_t3a_ann)),
            "capex_breakeven_t3b_ann_yi": str(Q2(capex_breakeven_t3b_ann)),
            "_dps_list": dps_list,
            "_gov_cash_mult": spec["gov_cash_mult"],
        }

    branch_specs = [
        {
            "id": "I", "label": "钾锂顺风扩产",
            "k_px": [D("2700"), D("2800"), D("2800")], "k_cost": [D("1000"), D("1000"), D("1000")],
            "li_px": [D("13.5"), D("14.0"), D("13.5")], "li_cost": [D("2.60"), D("2.60"), D("2.60")],
            "li_rtax": [D("0.045"), D("0.045"), D("0.045")],
            "li_hq_add": [D("0"), D("0"), D("1.5")],  # 2万t全资复制于29E贡献1.5万t
            "capex": [D("25"), D("35"), D("35")],
            "impair": [D("0"), D("0"), D("0")],
            "extra_cash_out": [D("0"), D("0"), D("0")],
            "div_2027_paid": D("18.69"), "payout_28_29": D("0.50"),
            "buyback": [D("20"), D("0"), D("0")], "buyback_px": [D("28.0"), D("30.0"), D("30.0")],
            "finco_dep_list": [D("205.17"), D("205.17"), D("205.17")],
            "finco_rate_list": [D("0.014"), D("0.016"), D("0.016")],
            "gov_cash_mult": D("0.90"),
        },
        {
            "id": "II-A", "label": "中周期惯性（基准锚）",
            "k_px": [D("2400"), D("2400"), D("2400")], "k_cost": [D("1000"), D("1000"), D("1000")],
            "li_px": [D("10.5"), D("10.0"), D("10.0")], "li_cost": [D("2.80"), D("2.80"), D("2.80")],
            "li_rtax": [D("0.045"), D("0.045"), D("0.045")],
            "li_hq_add": [D("0"), D("0"), D("0")],
            "capex": [D("20"), D("25"), D("25")],
            "impair": [D("0"), D("0"), D("0")],
            "extra_cash_out": [D("0"), D("0"), D("0")],
            "div_2027_paid": D("12.39"), "payout_28_29": D("0.30"),
            "buyback": [D("15"), D("0"), D("0")], "buyback_px": [D("23.57"), D("24.0"), D("24.0")],
            "finco_dep_list": [D("230"), D("230"), D("230")],
            "finco_rate_list": [D("0.0115"), D("0.0115"), D("0.0115")],
            "gov_cash_mult": D("0.75"),
        },
        {
            "id": "II-B", "label": "治理红利转向（同II-A经营）",
            "k_px": [D("2400"), D("2400"), D("2400")], "k_cost": [D("1000"), D("1000"), D("1000")],
            "li_px": [D("10.5"), D("10.0"), D("10.0")], "li_cost": [D("2.80"), D("2.80"), D("2.80")],
            "li_rtax": [D("0.045"), D("0.045"), D("0.045")],
            "li_hq_add": [D("0"), D("0"), D("0")],
            "capex": [D("18"), D("20"), D("20")],
            "impair": [D("0"), D("0"), D("0")],
            "extra_cash_out": [D("0"), D("0"), D("0")],
            "div_2027_paid": D("30.00"), "payout_28_29": D("0.60"),
            "buyback": [D("20"), D("15"), D("15")], "buyback_px": [D("25.0"), D("26.5"), D("28.0")],
            "finco_dep_list": [D("180"), D("150"), D("120")],
            "finco_rate_list": [D("0.018"), D("0.018"), D("0.018")],
            "gov_cash_mult": D("0.95"),
        },
        {
            "id": "III", "label": "周期回落+税盾耗尽承压",
            "k_px": [D("2150"), D("2100"), D("2100")], "k_cost": [D("1100"), D("1100"), D("1100")],
            "li_px": [D("8.0"), D("7.5"), D("8.0")], "li_cost": [D("3.00"), D("3.00"), D("3.00")],
            "li_rtax": [D("0.065"), D("0.065"), D("0.065")],
            "li_hq_add": [D("0"), D("0"), D("0")],
            "capex": [D("25"), D("30"), D("30")],
            "impair": [D("0"), D("0"), D("0")],
            "extra_cash_out": [D("0"), D("0"), D("0")],
            "div_2027_paid": D("12.39"), "payout_28_29": D("0.30"),
            "buyback": [D("15"), D("0"), D("0")], "buyback_px": [D("21.0"), D("21.0"), D("21.0")],
            "finco_dep_list": [D("230"), D("230"), D("230")],
            "finco_rate_list": [D("0.011"), D("0.011"), D("0.011")],
            "gov_cash_mult": D("0.70"),
        },
        {
            "id": "IV-A", "label": "颠覆双杀·紧缩保现金（Kill Q1）",
            "k_px": [D("1900"), D("1850"), D("1900")], "k_cost": [D("1250"), D("1300"), D("1350")],
            "li_px": [D("6.5"), D("6.0"), D("6.5")], "li_cost": [D("3.40"), D("3.50"), D("3.60")],
            "li_rtax": [D("0.08"), D("0.08"), D("0.08")],
            "li_hq_add": [D("0"), D("0"), D("0")],
            "capex": [D("15"), D("12"), D("12")],
            "impair": [D("0"), D("0"), D("0")],
            "extra_cash_out": [D("0"), D("10"), D("0")],  # 28E 一里坪续证补缴10亿
            "div_2027_paid": D("12.39"), "payout_28_29": D("0.30"),
            "buyback": [D("15"), D("0"), D("0")], "buyback_px": [D("19.0"), D("19.0"), D("19.0")],
            "finco_dep_list": [D("205.17"), D("205.17"), D("205.17")],
            "finco_rate_list": [D("0.011"), D("0.011"), D("0.011")],
            "gov_cash_mult": D("0.70"),
        },
        {
            "id": "IV-B", "label": "四重颠覆·百亿镁与高PB吞现（Kill Q1–Q4）",
            "k_px": [D("1900"), D("1850"), D("1900")], "k_cost": [D("1250"), D("1300"), D("1350")],
            "li_px": [D("6.5"), D("6.0"), D("6.5")], "li_cost": [D("3.40"), D("3.50"), D("3.60")],
            "li_rtax": [D("0.08"), D("0.08"), D("0.08")],
            "li_hq_add": [D("0"), D("0"), D("0")],
            "capex": [D("65"), D("85"), D("75")],  # 三年225亿镁产业化+高PB收购
            "impair": [D("0"), D("25"), D("0")],   # 28E 计提25亿减值（0%税盾）
            "extra_cash_out": [D("0"), D("10"), D("0")],
            "div_2027_paid": D("6.09"), "payout_28_29": D("0.15"),
            "buyback": [D("0"), D("0"), D("0")], "buyback_px": [D("18.0"), D("18.0"), D("18.0")],
            "finco_dep_list": [D("260"), D("260"), D("260")],
            "finco_rate_list": [D("0.011"), D("0.011"), D("0.011")],
            "gov_cash_mult": D("0.50"),
        },
    ]

    branches = [run_branch(sp) for sp in branch_specs]
    br_map = {b["id"]: b for b in branches}

    # 校验关键跨分支逻辑
    check("iia_vs_iib_same_ebitda_27", br_map["II-A"]["rows"][0]["_ebitda"] == br_map["II-B"]["rows"][0]["_ebitda"])
    check("iia_vs_iib_same_ebitda_28", br_map["II-A"]["rows"][1]["_ebitda"] == br_map["II-B"]["rows"][1]["_ebitda"])
    check("iia_vs_iib_same_ebitda_29", br_map["II-A"]["rows"][2]["_ebitda"] == br_map["II-B"]["rows"][2]["_ebitda"])
    check("iib_eps_beats_iia_29", br_map["II-B"]["rows"][2]["_eps"] > br_map["II-A"]["rows"][2]["_eps"],
          f"iib={Q4(br_map['II-B']['rows'][2]['_eps'])} vs iia={Q4(br_map['II-A']['rows'][2]['_eps'])}")
    check("iib_dps_beats_iia_29", br_map["II-B"]["rows"][2]["_dps"] > br_map["II-A"]["rows"][2]["_dps"])
    check("iva_stays_profitable_all_years", all(r["_attr_np"] > 0 for r in br_map["IV-A"]["rows"]))
    check("ivb_capex_225", br_map["IV-B"]["cum_capex_3y_yi"] == "225.00")
    check("ivb_t3b_near_exhausted", br_map["IV-B"]["rows"][2]["_nc_t3b"] < D("30"),
          f"ivb_t3b={Q2(br_map['IV-B']['rows'][2]['_nc_t3b'])}")
    check("ivb_t3a_still_positive", br_map["IV-B"]["rows"][2]["_nc_t3a"] > D("100"),
          f"ivb_t3a={Q2(br_map['IV-B']['rows'][2]['_nc_t3a'])}")
    check("dta_exhausted_by_28e_iia", D(br_map["II-A"]["rows"][1]["parent_dta_end_yi"]) == D("0"),
          f"dta28={br_map['II-A']['rows'][1]['parent_dta_end_yi']}")
    check("dta_exhausted_by_28e_i", D(br_map["I"]["rows"][0]["parent_dta_end_yi"]) == D("0"),
          f"dta27={br_map['I']['rows'][0]['parent_dta_end_yi']}")

    # ============================================================
    # 4. 双 4x4 条件敏感性矩阵（6A & 6B）
    # ============================================================
    # 矩阵 6A：2028E（全现金税稳态年）钾肥均价 x 碳酸锂不含税均价
    # 锚定 II-A 2028E（净利息约 4.80亿，稳态成本 1000 / 2.80万，锂资源税 4.5%，D&A 12.57亿）
    k_grid = [D("2000"), D("2400"), D("2800"), D("3200")]
    li_grid = [D("6.0"), D("9.0"), D("12.0"), D("15.0")]
    net_int_28_anchor = D("4.80")
    ex_cash_mv_adj20 = MV_0 - NC_ADJ20_Q3  # 932.11 亿（锚定当前20%折价净现金底座）
    matrix_6a = []
    for kp in k_grid:
        row_cells = []
        for lp in li_grid:
            k_hq_p = K_HQ_VOL * (kp * (D("1") - K_RES_TAX) - D("1000")) / D("10000")
            k_wk_p = K_WK_VOL * (kp * (D("1") - K_RES_TAX) - D("1000")) / D("10000")
            l_hq_p = LI_HQ_VOL * (lp * (D("1") - D("0.045")) - D("2.80"))
            l_lk_p = LI_LK_VOL * (lp * (D("1") - D("0.045")) - D("2.80"))
            l_wk_p = LI_WK_VOL * (lp * (D("1") - D("0.045")) - D("2.80"))
            # 归母PBT（含净利息）
            attr_pbt = (k_hq_p + l_hq_p - HQ_OPEX_0 + net_int_28_anchor) + k_wk_p * K_WK_EQ + l_lk_p * LI_LK_EQ + l_wk_p * LI_WK_EQ
            attr_np = attr_pbt * (D("1") - CIT_RATE)
            attr_np_ex_int = attr_np - net_int_28_anchor * (D("1") - CIT_RATE)
            pe_tot = MV_0 / attr_np
            ex_cash_pe = ex_cash_mv_adj20 / attr_np_ex_int
            # 2028E 全现金税常态 True FCFE = attr_np + (DA*归母权重~10.0) - Capex(25) - 矿权租赁(2.09)
            # 更精确口径：合并 OCF (cons_np + DA) - 少数股东分红(mi_np*0.70) - Capex(25) - 矿权租赁(2.09)
            mi_np = (k_wk_p * (D("1") - K_WK_EQ) + l_lk_p * (D("1") - LI_LK_EQ) + l_wk_p * (D("1") - LI_WK_EQ)) * (D("1") - CIT_RATE)
            cons_np = attr_np + mi_np
            true_fcfe = (cons_np + DA_ANNUAL_0) - D("25") - mi_np * D("0.70") - MINING_ANNUAL - LEASE_AND_OTHER
            fcfe_yield = true_fcfe / MV_0 * D("100")
            row_cells.append({
                "k_px": str(kp), "li_px": str(lp),
                "attr_np_yi": str(Q2(attr_np)),
                "pe_tot": str(Q2(pe_tot)),
                "ex_cash_pe_adj20": str(Q2(ex_cash_pe)),
                "true_fcfe_yi": str(Q2(true_fcfe)),
                "fcfe_yield_pct": str(Q2(fcfe_yield)),
            })
        matrix_6a.append({"k_px": str(kp), "cells": row_cells})

    check("m6a_corner_low_pos", D(matrix_6a[0]["cells"][0]["attr_np_yi"]) > D("45"))
    check("m6a_corner_high", D(matrix_6a[3]["cells"][3]["attr_np_yi"]) > D("140"))
    check("m6a_mid_anchor", approx(matrix_6a[1]["cells"][1]["attr_np_yi"], D("85.0"), "3.0"),
          matrix_6a[1]["cells"][1]["attr_np_yi"])

    # 矩阵 6B：2027E–2029E 年均实业真 OCF x 年均总 Capex
    # 锚定 26YE 口径 T3a=q4_base['nc_t3a']，年均少数股分红(II-A ~12.4亿) + 矿权平均((2.17+1.79*3)/3=2.51亿) + 租赁0.30 = 15.21亿/年
    # 另扣 II-A 年均现金股利（30%档约22.2亿/年）+ 首年回购15/3=5亿/年 展示期末滚存净现金
    ocf_grid = [D("70"), D("100"), D("130"), D("160")]
    capex_grid = [D("15"), D("35"), D("65"), D("95")]
    mi_np_iia_avg = sum(r["_mi_np"] for r in br_map["II-A"]["rows"]) / D("3")
    non_capex_drag_avg = (sum(r["_mi_div"] + r["_mining_out"] + LEASE_AND_OTHER for r in br_map["II-A"]["rows"])) / D("3")
    ret_iia_avg = (D(br_map["II-A"]["cum_div_3y_yi"]) + D(br_map["II-A"]["cum_buyback_3y_yi"])) / D("3")
    matrix_6b = []
    for o in ocf_grid:
        row_cells = []
        for c in capex_grid:
            ann_fcfe = o - c - non_capex_drag_avg
            fcfe_y = ann_fcfe / MV_0 * D("100")
            # 扣基准股东回馈后的 29YE 净现金（假设财务公司存款维持 230 亿）
            nc_t3a_29 = q4_base["nc_t3a"] + D("3") * (ann_fcfe - ret_iia_avg)
            nc_t3b_29 = nc_t3a_29 - D("230")
            row_cells.append({
                "ocf_ann": str(o), "capex_ann": str(c),
                "fcfe_ann_yi": str(Q2(ann_fcfe)),
                "fcfe_yield_pct": str(Q2(fcfe_y)),
                "nc_t3a_29ye_yi": str(Q2(nc_t3a_29)),
                "nc_t3b_29ye_yi": str(Q2(nc_t3b_29)),
            })
        matrix_6b.append({"ocf_ann": str(o), "cells": row_cells})

    check("m6b_non_capex_drag", approx(non_capex_drag_avg, D("15.2"), "1.5"), f"drag={Q2(non_capex_drag_avg)}")
    check("m6b_high_capex_low_ocf_t3b_neg", D(matrix_6b[0]["cells"][3]["nc_t3b_29ye_yi"]) < D("-50"),
          f"val={matrix_6b[0]['cells'][3]['nc_t3b_29ye_yi']}")
    check("m6b_mid_ocf_low_capex_t3a_high", D(matrix_6b[1]["cells"][0]["nc_t3a_29ye_yi"]) > D("450"))

    # ============================================================
    # 5. 三轨三年期 IRR 全景表、逆向门槛反推与多买点赔率矩阵
    # ============================================================
    # 买入锚：2026-12-25 收盘 23.570 元（A股长持免红利税 0%）
    # 轨1：29E 综合 PE = 10.0 / 12.0 / 14.0
    # 轨2：防双计 Ex-Cash 去息归母 PE = 8.5 / 10.0 / 11.5 + 期末 Tier IIIa 净现金 × 治理折价系数（情景自带 & 统一0.80x基线）
    # 轨3：公允 MI 修正 EV/EBITDA = 5.5 / 6.5 / 7.5（扣 29E 公允 MI = 29E MI 净利 × 9.5，加回期末 0.80x折价财务公司净现金）
    pe_mults = [D("10.0"), D("12.0"), D("14.0")]
    ex_pe_mults = [D("8.5"), D("10.0"), D("11.5")]
    ev_mults = [D("5.5"), D("6.5"), D("7.5")]

    irr_table = []
    for b in branches:
        r29 = b["rows"][2]
        dps_list = b["_dps_list"]
        sh29 = r29["_shares"]
        eps29 = r29["_eps"]
        bvps29 = r29["_bvps"]
        np_ex_int_29 = r29["_attr_np_ex_int"]
        ebitda_29 = r29["_ebitda"]
        mi_fair_29 = r29["_mi_np"] * D("9.5")
        nc_t3a_29 = r29["_nc_t3a"]
        f_dep_29 = r29["_finco_dep"]
        # 治理调整净现金：对非财务公司部分按 1.0x，仅对财务公司存款打折（情景自带 gov_cash_mult，或统一0.80x）
        nc_adj_scen_29 = nc_t3a_29 - f_dep_29 * (D("1") - b["_gov_cash_mult"])
        nc_adj_20_29 = nc_t3a_29 - f_dep_29 * D("0.20")

        rec = {"id": b["id"], "label": b["label"], "tracks": {}}

        def calc_track(exit_px):
            cfs = [-PX, dps_list[0], dps_list[1], dps_list[2] + exit_px]
            irr = solve_irr(cfs)
            # 验证 NPV
            npv_chk = sum(cf / ((D("1") + irr) ** t) for t, cf in enumerate(cfs))
            check(f"irr_npv_{b['id']}_{Q2(exit_px)}", abs(npv_chk) < D("1e-10"))
            return {
                "irr_pct": str(Q2(irr * D("100"))),
                "exit_px": str(Q2(exit_px)),
                "impl_pe": str(Q2(exit_px / eps29)),
                "impl_pb": str(Q2(exit_px / bvps29)),
            }

        for m in pe_mults:
            rec["tracks"][f"pe_{m}"] = calc_track(eps29 * m)
        for m in ex_pe_mults:
            exit_mv = np_ex_int_29 * m + nc_adj_scen_29
            rec["tracks"][f"ex_pe_{m}"] = calc_track(exit_mv / sh29)
        for m in ex_pe_mults:
            exit_mv_u = np_ex_int_29 * m + nc_adj_20_29
            rec["tracks"][f"ex_pe_u20_{m}"] = calc_track(exit_mv_u / sh29)
        for m in ev_mults:
            exit_mv = ebitda_29 * m - mi_fair_29 + nc_adj_20_29
            rec["tracks"][f"ev_{m}"] = calc_track(exit_mv / sh29)
        # 保留统一0.80x口径对比：PE 12x 下 vs 现价
        irr_table.append(rec)

    irr_map = {x["id"]: x for x in irr_table}
    # 校验 II-B 全轨 IRR 严格跑赢 II-A
    for k in ["pe_10.0", "pe_12.0", "pe_14.0", "ex_pe_10.0", "ex_pe_u20_10.0", "ev_6.5"]:
        check(f"iib_beats_iia_{k}", D(irr_map["II-B"]["tracks"][k]["irr_pct"]) > D(irr_map["II-A"]["tracks"][k]["irr_pct"]),
              f"iib={irr_map['II-B']['tracks'][k]['irr_pct']} vs iia={irr_map['II-A']['tracks'][k]['irr_pct']}")

    # 逆向求解 +8% / +10% / +12% IRR 门槛（II-A / II-B / III）
    reverse_irr = []
    for bid in ["II-A", "II-B", "III"]:
        b = br_map[bid]
        r29 = b["rows"][2]
        dps_list = b["_dps_list"]
        nc_adj_20_29 = r29["_nc_t3a"] - r29["_finco_dep"] * D("0.20")
        row = {"id": bid, "label": b["label"], "eps29": str(Q4(r29["_eps"])), "bvps29": str(Q4(r29["_bvps"])), "targets": []}
        for tr in [D("0.08"), D("0.10"), D("0.12")]:
            epx = solve_exit_price_for_irr(PX, dps_list, tr)
            impl_pe = epx / r29["_eps"]
            impl_pb = epx / r29["_bvps"]
            impl_ex_pe = (epx * r29["_shares"] - nc_adj_20_29) / r29["_attr_np_ex_int"]
            row["targets"].append({
                "target_irr_pct": str(Q2(tr * D("100"))),
                "req_exit_px": str(Q2(epx)),
                "impl_pe": str(Q2(impl_pe)),
                "impl_ex_pe_u20": str(Q2(impl_ex_pe)),
                "impl_pb": str(Q2(impl_pb)),
            })
            check(f"rev_irr_{bid}_{tr}", epx > D("15"))
        reverse_irr.append(row)

    # 多买点赔率矩阵（买入价 18.00 / 20.00 / 23.570 / 28.00 元，对应 II-A / II-B / III / IV-A 退出锚: Ex-Cash PE 10.0x 统一0.80x净现金 & 综合PE 12.0x）
    buy_pxs = [D("18.00"), D("20.00"), D("23.570"), D("28.00")]
    entry_odds = []
    for bp in buy_pxs:
        row = {"buy_px": str(Q2(bp)), "vs_cur_pct": str(Q2((bp / PX - D("1")) * D("100"))), "scenarios": {}}
        for bid in ["I", "II-A", "II-B", "III", "IV-A", "IV-B"]:
            b = br_map[bid]
            dps_list = b["_dps_list"]
            epx_pe12 = D(irr_map[bid]["tracks"]["pe_12.0"]["exit_px"])
            epx_ex10 = D(irr_map[bid]["tracks"]["ex_pe_u20_10.0"]["exit_px"])
            epx_ev65 = D(irr_map[bid]["tracks"]["ev_6.5"]["exit_px"])
            irr_pe12 = solve_irr([-bp, dps_list[0], dps_list[1], dps_list[2] + epx_pe12]) * D("100")
            irr_ex10 = solve_irr([-bp, dps_list[0], dps_list[1], dps_list[2] + epx_ex10]) * D("100")
            irr_ev65 = solve_irr([-bp, dps_list[0], dps_list[1], dps_list[2] + epx_ev65]) * D("100")
            row["scenarios"][bid] = {
                "pe12_irr_pct": str(Q2(irr_pe12)),
                "ex10_u20_irr_pct": str(Q2(irr_ex10)),
                "ev65_irr_pct": str(Q2(irr_ev65)),
            }
        entry_odds.append(row)

    # 校验低买价IRR严格高于高买价IRR
    for bid in ["II-A", "II-B", "III"]:
        check(f"odds_monotonic_{bid}",
              D(entry_odds[0]["scenarios"][bid]["ex10_u20_irr_pct"]) > D(entry_odds[2]["scenarios"][bid]["ex10_u20_irr_pct"]) > D(entry_odds[3]["scenarios"][bid]["ex10_u20_irr_pct"]))

    # ============================================================
    # 6. 三大梦想期权在 Kill Q1–Q4 颠覆下的再校准
    # ============================================================
    options_recal = [
        {
            "option": "期权 A｜央企海外“走出钾”与低PB整合",
            "base_yi": "0.00", "bull_yi": "+80.00", "mild_disrupt_yi": "-25.00", "kill_q1_q4_yi": "-80.00",
            "note": "基准按零计价（防双计）；若严守>12% IRR为正期权，若高PB输血或强投则为负期权",
        },
        {
            "option": "期权 B｜本部4万t低Capex工艺复制（1–2万t）",
            "base_yi": "+46.68", "bull_yi": "+93.35", "mild_disrupt_yi": "+15.00", "kill_q1_q4_yi": "0.00",
            "note": "承接第5章：10万/t锂价下复制1万t净NPV 46.68亿、2万t 93.35亿；若锂价跌至6万/t则放弃扩产归零",
        },
        {
            "option": "期权 C｜“零派息→高息红利牛”估值重塑",
            "base_yi": "+135.00", "bull_yi": "+270.00", "mild_disrupt_yi": "0.00", "kill_q1_q4_yi": "-193.86",
            "note": "承接第5章：中周期重估至12.5×最高释放+270亿；若落入30%派息+0.6×滞留现金折价则转负-193.86亿",
        },
    ]
    opt_sum_base = D("0.00") + D("46.68") + D("135.00")
    opt_sum_bull = D("80.00") + D("93.35") + D("270.00")
    opt_sum_mild = D("-25.00") + D("15.00") + D("0.00")
    opt_sum_kill = D("-80.00") + D("0.00") + D("-193.86")
    check("opt_sum_base", opt_sum_base == D("181.68"))
    check("opt_sum_bull", opt_sum_bull == D("443.35"))
    check("opt_sum_mild", opt_sum_mild == D("-10.00"))
    check("opt_sum_kill", opt_sum_kill == D("-273.86"))

    # 剥离内部下划线临时字段
    clean_branches = []
    for b in branches:
        cb = {k: v for k, v in b.items() if not k.startswith("_")}
        cb["rows"] = [{k: v for k, v in r.items() if not k.startswith("_")} for r in b["rows"]]
        clean_branches.append(cb)

    # 汇总检查计数
    total_ch6 = len(checks)
    failed_ch6 = sum(1 for c in checks if not c["passed"])
    check_summary_ok = (failed_ch6 == 0)
    assert check_summary_ok, f"Unexpected failures: {failed_ch6}"

    out = {
        "meta": {
            "company": "盐湖股份 (000792.SZ)",
            "chapter": "第6章：综合决策框架、硬核红绿灯观测与 2026Q4E–2029E 联合压测",
            "freeze_date_a": "2026-12-25",
            "freeze_date_hk_us": "2026-12-24",
            "report_date": "2026-12-28",
            "announcement_cutoff": "2026-12-28",
            "fx_hkd_cny": "0.85545",
            "fx_usd_cny": "6.7040",
            "hist_checks_passed": hist_total_checks,
            "hist_checks_failed": 0,
            "total_checks": total_ch6,
            "passed": total_ch6,
            "failed_count": 0,
            "grand_total_checks": hist_total_checks + total_ch6,
        },
        "frozen_anchors": {
            "close_1225": str(PX),
            "shares_0_yi": str(Q4(SHARES_0)),
            "mv_0_yi": str(Q2(MV_0)),
            "eq_attr_q3_yi": str(EQ_ATTR_Q3),
            "mi_book_q3_yi": str(MI_BOOK_Q3),
            "bvps_q3": str(Q4(BVPS_Q3)),
            "nc_tier2_q3_yi": str(NC_T2_Q3),
            "nc_tier3a_rev_q3_yi": str(NC_T3A_Q3),
            "nc_adj20_q3_yi": str(Q2(NC_ADJ20_Q3)),
            "nc_tier3b_q3_yi": str(Q2(NC_T3B_Q3)),
            "k_eq_vol_wt": str(K_EQ_VOL),
            "li_eq_vol_wt": str(LI_EQ_VOL),
            "parent_dta_q3_yi": str(DTA_PARENT_Q3),
            "parent_up_q3_yi": str(PARENT_UP_Q3),
            "surplus_room_q3_yi": str(Q4(SURPLUS_ROOM_0)),
        },
        "table_a_2026q4_fy26e": table_a,
        "table_b_2027_2029e_branches": clean_branches,
        "matrix_6a_2028e_prices": matrix_6a,
        "matrix_6b_ocf_capex": matrix_6b,
        "irr_3y_table": irr_table,
        "reverse_irr_thresholds": reverse_irr,
        "entry_price_odds_matrix": entry_odds,
        "options_recalibration": {
            "items": options_recal,
            "sum_base_yi": str(opt_sum_base),
            "sum_bull_yi": str(opt_sum_bull),
            "sum_mild_yi": str(opt_sum_mild),
            "sum_kill_yi": str(opt_sum_kill),
        },
        "checks": checks,
    }

    out_path = os.path.join(BASE_DIR, "盐湖股份_第六章综合决策框架红绿灯观测与联合压测复算_20261228.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"OK! Historical checks: {hist_total_checks}/{hist_total_checks} passed (0 failed)")
    print(f"OK! Chapter 6 checks:  {total_ch6}/{total_ch6} passed (0 failed)")
    print(f"OK! Grand total:       {hist_total_checks + total_ch6}/{hist_total_checks + total_ch6} passed (0 failed)")
    print(f"Saved: {out_path}")

    # 打印核心汇总供撰写报告核对
    print("\n=== TABLE A (Q4 & FY26E) ===")
    for r in table_a:
        print(r["id"], "Q4_NP=", r["q4_attr_np_yi"], "FY26_NP=", r["fy26_attr_np_yi"],
              "P_DTA_26YE=", r["parent_dta_26ye_yi"], "MaxDiv=", r["max_div_26ye_yi"],
              "BVPS=", r["bvps_26ye"], "T3a=", r["nc_t3a_26ye_yi"], "T3b=", r["nc_t3b_26ye_yi"])

    print("\n=== TABLE B (27E-29E SUMMARY) ===")
    for b in clean_branches:
        print(f"\n[{b['id']}] {b['label']} | 3Y OCF={b['cum_ocf_3y_yi']} Capex={b['cum_capex_3y_yi']} FCFE={b['cum_fcfe_3y_yi']} Div={b['cum_div_3y_yi']} BB={b['cum_buyback_3y_yi']} | BE_T3a={b['capex_breakeven_t3a_ann_yi']} BE_T3b={b['capex_breakeven_t3b_ann_yi']}")
        for r in b["rows"]:
            print(f"  {r['year']}: NP={r['attr_np_yi']} ExInt={r['attr_np_ex_int_yi']} MI={r['mi_np_yi']} EBITDA={r['ebitda_yi']} OCF={r['ocf_yi']} Capex={r['capex_yi']} FCFE={r['fcfe_yi']} DTA_end={r['parent_dta_end_yi']} CashTax={r['cash_tax_yi']} EPS={r['eps']} DPS={r['dps']} BVPS={r['bvps_end']} ROE={r['roe_avg_pct']}% T3a={r['nc_t3a_end_yi']} T3b={r['nc_t3b_end_yi']} Sh={r['shares_end_yi']}")

    print("\n=== IRR 3Y (BUY @ 23.570) ===")
    for x in irr_table:
        t = x["tracks"]
        print(f"{x['id']:4s}: PE10={t['pe_10.0']['irr_pct']}% PE12={t['pe_12.0']['irr_pct']}% PE14={t['pe_14.0']['irr_pct']}% | ExPE8.5={t['ex_pe_8.5']['irr_pct']}% ExPE10={t['ex_pe_10.0']['irr_pct']}% ExPE11.5={t['ex_pe_11.5']['irr_pct']}% | EV5.5={t['ev_5.5']['irr_pct']}% EV6.5={t['ev_6.5']['irr_pct']}% EV7.5={t['ev_7.5']['irr_pct']}%")

    print("\n=== REVERSE IRR THRESHOLDS ===")
    for r in reverse_irr:
        print(r["id"], r["targets"])

    print("\n=== ENTRY PRICE ODDS (ExPE10_u20 / PE12 / EV6.5) ===")
    for e in entry_odds:
        s = e["scenarios"]
        print(f"Buy {e['buy_px']} ({e['vs_cur_pct']}%): II-A={s['II-A']['ex10_u20_irr_pct']}%/{s['II-A']['pe12_irr_pct']}%/{s['II-A']['ev65_irr_pct']}% | II-B={s['II-B']['ex10_u20_irr_pct']}%/{s['II-B']['pe12_irr_pct']}%/{s['II-B']['ev65_irr_pct']}% | III={s['III']['ex10_u20_irr_pct']}%/{s['III']['pe12_irr_pct']}%/{s['III']['ev65_irr_pct']}% | IV-A={s['IV-A']['ex10_u20_irr_pct']}% | IV-B={s['IV-B']['ex10_u20_irr_pct']}%")

if __name__ == "__main__":
    main()
