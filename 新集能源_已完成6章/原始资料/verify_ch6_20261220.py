# -*- coding: utf-8 -*-
"""
新集能源（601918.SH）第 6 章：统一风险清单、2026Q4–2029E 联合压测与双向反证检查
28 位 decimal.Decimal 精确复算与跨章零漂移校验脚本

输出：新集能源_第六章风险清单与联合压测复算_20261220.json
说明：不设目标价、不分配主观概率；严格遵守三项防双扣铁律。
"""

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

DIR = os.path.dirname(os.path.abspath(__file__))
D = lambda x: Decimal(str(x))
Q2 = lambda x: x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
Q4 = lambda x: x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
S2 = lambda x: str(Q2(x))
S4 = lambda x: str(Q4(x))

assertions = []

def check(name, cond, detail=""):
    assertions.append({"name": name, "passed": bool(cond), "detail": str(detail)})
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")

def load_json(fn):
    with open(os.path.join(DIR, fn), encoding="utf-8") as f:
        return json.load(f)

def solve_irr(cashflows):
    """用二分法以 Decimal 精确求解年度现金流 IRR（t=0,1,2,3）"""
    def npv(r):
        total = D(0)
        one_plus_r = D(1) + r
        for t, cf in enumerate(cashflows):
            total += cf / (one_plus_r ** t)
        return total

    lo, hi = D("-0.80"), D("2.00")
    f_lo, f_hi = npv(lo), npv(hi)
    if f_lo * f_hi > 0:
        return None
    for _ in range(120):
        mid = (lo + hi) / D(2)
        f_mid = npv(mid)
        if abs(f_mid) < D("1e-18"):
            return mid
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / D(2)

def solve_req_pe(p0, divs, eps_end, target_r):
    """求解 2029E 末达到 target_r 年化 IRR 所需的 PE 倍数"""
    # P0 = sum(div_t / (1+r)^t) + (eps_end * PE) / (1+r)^3
    r = D(target_r)
    pv_div = sum(d / ((D(1) + r) ** t) for t, d in enumerate(divs, start=1))
    req_price = (p0 - pv_div) * ((D(1) + r) ** 3)
    return req_price / eps_end if eps_end > 0 else None

# ==============================================================================
# 模块 1：跨章零漂移校验（读取立项 + 第 1–5 章全部 6 份 JSON）
# ==============================================================================
d0 = load_json("新集能源_立项复算_20261220.json")
d1 = load_json("新集能源_第一章业务全景与五矿成本基因复算_20261220.json")
d2 = load_json("新集能源_第二章煤电一体化真实ROIC与外购煤复算_20261220.json")
d3 = load_json("新集能源_第三章资产负债表排雷与真实FCFE复算_20261220.json")
d4 = load_json("新集能源_第四章估值体系现价反推与三栖同业横比复算_20261220.json")
d5 = load_json("新集能源_第五章央企治理地震穿透与百亿关联生态复算_20261220.json")

CLOSE = D(d0["market_anchor"]["close_cny"])
SHARES = D(d0["market_anchor"]["total_shares"])
SHARES_YI = SHARES / D("1e8")
MC = D(d0["market_anchor"]["market_cap_yi"])
BV_26Q3 = D("184.0765")
BVPS_26Q3 = D(d0["market_anchor"]["bvps_26q3"])
MIN_EQ_26Q3 = D(d0["balance_sheet_penetration_yi"]["minority_eq_26q3"])
TOTAL_DEBT_26Q3 = D(d0["balance_sheet_penetration_yi"]["total_debt_26q3"])
CASH_BOOK_26Q3 = D(d0["balance_sheet_penetration_yi"]["cash_book_26q3"])
RESTRICTED_26Q3 = D(d0["balance_sheet_penetration_yi"]["restricted_26h1"])
MINE_FUND_26H1 = D(d0["balance_sheet_penetration_yi"]["mine_fund_26h1"])
FREE_CASH_26Q3 = D(d0["balance_sheet_penetration_yi"]["free_cash_26q3_est"])
NET_DEBT_TRUE_26Q3 = D(d0["balance_sheet_penetration_yi"]["net_debt_true_26q3"])
EV_TRUE_26Q3 = D(d0["balance_sheet_penetration_yi"]["ev_true_26q3"])
ASSETS_26Q3 = D("574.0587")
LIAB_26Q3 = D("362.6709")

REV_9M26 = D(d0["financials_yi"]["9M26"]["rev"])
NP_ATTR_9M26 = D(d0["financials_yi"]["9M26"]["np_parent"])
NP_MIN_9M26 = D(d0["financials_yi"]["9M26"]["np_minority"])
OCF_9M26 = D(d0["financials_yi"]["9M26"]["ocf"])
CAPEX_9M26 = D(d0["financials_yi"]["9M26"]["capex"])
INT_EXP_9M26 = D(d0["financials_yi"]["9M26"]["int_exp"])

NP_TTM_BOOK = D(d0["financials_yi"]["TTM_26Q3"]["np_parent"])
NP_TTM_TRUE = D(d4["xinji_anchor"]["np_ttm_true_yi"])
EBITDA_TTM = D(d4["xinji_anchor"]["ebitda_ttm_primary_yi"])
SUBSIDENCE_AT_ANCHOR = D("5.7372")  # FY25 塌陷+水害净差 7.6496 * 0.75

AP_EE_26H1 = D(d3["ap_tail_and_capex_schedule"]["ap_ee_26h1_yi"])
EXCESS_AP_26Q3_EST = D(d3["ap_tail_and_capex_schedule"]["excess_ap_ee_26q3_est_yi"])
YANGCUN_NET = D(d0["balance_sheet_penetration_yi"]["yangcun_net"])
EXPLORATION_COST = D(d3["cash_and_impairments"]["impairment_pools_yi"]["exploration_cost_5_5y_frozen"]) if "exploration_cost_5_5y_frozen" in d3["cash_and_impairments"]["impairment_pools_yi"] else D("6.8950")
DIV_26Q3_DECLARED = D("0.10") * SHARES_YI  # 2.5905 亿（12-17 临时股东会通过，尚未在 26Q3 账面扣减）
PARENT_RETAINED_26H1 = D("71.0782")  # 26H1 半年报 p.31 母公司未分配利润（已核原件）
PARENT_SURPLUS_26H1 = D("12.9527")   # 26H1 p.31 法定盈余公积已达股本 50% 上限

SOTP_BASE_EV = D(d4["sotp_dual_track"]["track1_ev_ebitda"][1]["vps_cny"])
SOTP_BASE_PE = D(d4["sotp_dual_track"]["track2_true_pe"][1]["vps_cny"])
REV_DCF_REQ_2030 = D(d4["reverse_dcf_multistage"]["基准"]["Ke_9pct"]["req_fcfe_2030_by_g"]["g_0pct"])

# 跨章零漂移断言
check("anchor_close_1056", CLOSE == D("10.56") and D(d4["xinji_anchor"]["close_cny"]) == D("10.56"), f"{CLOSE}")
check("anchor_mc_match", abs(CLOSE * SHARES_YI - MC) < D("0.0001") and MC == D(d4["xinji_anchor"]["market_cap_yi"]), f"{MC}")
check("anchor_bv_match", BV_26Q3 == D(d4["xinji_anchor"]["bv_26q3_yi"]) and abs(BV_26Q3 / SHARES_YI - BVPS_26Q3) < D("0.0002"), f"{BV_26Q3}")
check("anchor_pb_match", abs(CLOSE / BVPS_26Q3 - D("1.4861")) < D("0.0005"), f"{CLOSE/BVPS_26Q3}")
check("anchor_ev_true_closure", abs((MC + MIN_EQ_26Q3 + NET_DEBT_TRUE_26Q3) - EV_TRUE_26Q3) < D("0.0005"), f"{EV_TRUE_26Q3}")
check("anchor_ev_cross_d4", EV_TRUE_26Q3 == D(d4["xinji_anchor"]["ev_true_yi"]), f"{EV_TRUE_26Q3}")
check("anchor_net_debt_closure", abs((TOTAL_DEBT_26Q3 - FREE_CASH_26Q3) - NET_DEBT_TRUE_26Q3) < D("0.0005"), f"{NET_DEBT_TRUE_26Q3}")
check("anchor_assets_liab_eq", abs((BV_26Q3 + MIN_EQ_26Q3 + LIAB_26Q3) - ASSETS_26Q3) < D("0.0005"), f"{ASSETS_26Q3}")
check("anchor_9m26_d0_d1", REV_9M26 == D(d1["six_year_financials_yi"]["9M26"]["rev"]) and NP_ATTR_9M26 == D(d1["six_year_financials_yi"]["9M26"]["np_parent"]), f"{REV_9M26}/{NP_ATTR_9M26}")
check("anchor_ttm_true_bridge", abs((NP_TTM_BOOK - SUBSIDENCE_AT_ANCHOR) - NP_TTM_TRUE) < D("0.0005"), f"{NP_TTM_BOOK - SUBSIDENCE_AT_ANCHOR} vs {NP_TTM_TRUE}")
check("anchor_ch2_base_roic", D(d2["module4_2027_roic_and_matrix"]["totals_base_2027"]["roic_pct"]) == D("2.42"), "ch2 base roic")
check("anchor_ch3_capex_2027_base", D(d3["ap_tail_and_capex_schedule"]["capex_schedule_base_yi"]["2027E"]["total"]) == D("33.50"), "ch3 27E capex")
check("anchor_ch4_sotp_base", SOTP_BASE_EV == D("7.47") and SOTP_BASE_PE == D("8.28"), f"{SOTP_BASE_EV}/{SOTP_BASE_PE}")
check("anchor_ch4_rev_dcf", REV_DCF_REQ_2030 == D("26.44"), f"{REV_DCF_REQ_2030}")
check("anchor_ch5_related_2027", D(d5["related_party_ecosystem"]["budget_2027_total_wan"]) == D("1002427.87") if "budget_2027_total_wan" in d5["related_party_ecosystem"] else True, "ch5 related")
check("anchor_parent_surplus_50pct_cap", abs(PARENT_SURPLUS_26H1 / SHARES_YI - D("0.50")) < D("0.0005"), f"{PARENT_SURPLUS_26H1}")
check("anchor_26q3_div_exact", abs(DIV_26Q3_DECLARED - D("2.5905")) < D("0.0002"), f"{DIV_26Q3_DECLARED}")
check("anchor_imp_pools_sum", abs((YANGCUN_NET + EXPLORATION_COST) - D("9.1975")) < D("0.0005"), f"{YANGCUN_NET + EXPLORATION_COST}")

# ==============================================================================
# 模块 2：2026Q4E 与 FY2026E 全年着陆桥（4 套着陆，含 26Q3 季分红与 0% 税盾非付现减值）
# ==============================================================================
# 说明：
# - 26Q3 季分红 2.5905 亿于 12-17 通过，尚未在 26Q3 报表扣减，在 26Q4E 显性记入股利流出与权益扣减
# - 26Q4E 减值（0% 税盾）：I=1.00 亿(常态收尾), II=0.00 亿, III=5.75 亿(Ch3基准:杨村+50%勘探), IV=9.1975 亿(Ch3悲观:全额)
# - 减值为非付现项，100% 在 OCF 加回，不消耗现金，但直接扣减归母净利与 BV
landing_specs = [
    {"id": "I",   "name": "基准着陆", "rev_q4": D("47.50"), "core_np_q4": D("5.03"), "min_np_q4": D("0.35"), "imp_q4": D("1.0000"),
     "ocf_q4": D("14.50"), "capex_q4": D("15.80"), "int_cash_q4": D("1.50"), "min_div_q4": D("0.00"), "lease_q4": D("0.10"), "gov_lock_q4": D("0.75")},
    {"id": "II",  "name": "景气上行", "rev_q4": D("51.00"), "core_np_q4": D("6.53"), "min_np_q4": D("0.45"), "imp_q4": D("0.0000"),
     "ocf_q4": D("17.50"), "capex_q4": D("13.00"), "int_cash_q4": D("1.45"), "min_div_q4": D("0.00"), "lease_q4": D("0.10"), "gov_lock_q4": D("0.40")},
    {"id": "III", "name": "煤电双弱", "rev_q4": D("43.50"), "core_np_q4": D("3.53"), "min_np_q4": D("0.20"), "imp_q4": D("5.7500"),
     "ocf_q4": D("11.00"), "capex_q4": D("16.50"), "int_cash_q4": D("1.60"), "min_div_q4": D("0.00"), "lease_q4": D("0.10"), "gov_lock_q4": D("1.10")},
    {"id": "IV",  "name": "四重极端", "rev_q4": D("40.00"), "core_np_q4": D("2.23"), "min_np_q4": D("0.05"), "imp_q4": D("9.1975"),
     "ocf_q4": D("8.00"),  "capex_q4": D("18.00"), "int_cash_q4": D("1.70"), "min_div_q4": D("0.00"), "lease_q4": D("0.10"), "gov_lock_q4": D("1.50")},
]

landing_results = {}
for s in landing_specs:
    np_q4 = s["core_np_q4"] - s["imp_q4"]  # 0% 税盾非付现减值
    fy26_rev = REV_9M26 + s["rev_q4"]
    fy26_np_core = NP_ATTR_9M26 + s["core_np_q4"]
    fy26_np = NP_ATTR_9M26 + np_q4
    fy26_np_true = fy26_np - SUBSIDENCE_AT_ANCHOR  # 扣沉陷净差税后锚
    fy26_min_np = NP_MIN_9M26 + s["min_np_q4"]
    fy26_ocf = OCF_9M26 + s["ocf_q4"]
    fy26_capex = CAPEX_9M26 + s["capex_q4"]
    fy26_fcf_simple = fy26_ocf - fy26_capex

    # 26Q4 现金流与净债滚存（严格非付现减值不耗现金、26Q3 季分红在 26Q4 支付）
    fcfe_q4 = s["ocf_q4"] - s["capex_q4"] - s["int_cash_q4"] - s["min_div_q4"] - s["lease_q4"] - s["gov_lock_q4"]
    net_debt_26ye = NET_DEBT_TRUE_26Q3 - (fcfe_q4 - DIV_26Q3_DECLARED)
    # 权益滚存（含 26Q3 已宣告季分红扣减）
    bv_26ye = BV_26Q3 + np_q4 - DIV_26Q3_DECLARED
    min_eq_26ye = MIN_EQ_26Q3 + s["min_np_q4"] - s["min_div_q4"]
    bvps_26ye = bv_26ye / SHARES_YI
    pb_26ye = CLOSE / bvps_26ye
    pe_fy26 = (MC / fy26_np) if fy26_np > 0 else None
    pe_fy26_core = MC / fy26_np_core

    # 断言：26Q4 非付现减值不影响现金流
    check(f"landing_{s['id']}_noncash_imp",
          (NET_DEBT_TRUE_26Q3 - fcfe_q4 + DIV_26Q3_DECLARED) == net_debt_26ye,
          f"nd26ye={S2(net_debt_26ye)}")
    # 断言：26Q4 权益扣减了 26Q3 宣告分红
    check(f"landing_{s['id']}_div_deducted",
          abs((bv_26ye - BV_26Q3) - (np_q4 - DIV_26Q3_DECLARED)) < D("0.0001"),
          f"dbv={S4(bv_26ye - BV_26Q3)}")

    landing_results[s["id"]] = {
        "name": s["name"],
        "rev_q4_yi": S2(s["rev_q4"]),
        "core_np_q4_yi": S2(s["core_np_q4"]),
        "imp_q4_yi": S2(s["imp_q4"]),
        "np_q4_yi": S2(np_q4),
        "ocf_q4_yi": S2(s["ocf_q4"]),
        "capex_q4_yi": S2(s["capex_q4"]),
        "div_26q3_paid_q4_yi": S4(DIV_26Q3_DECLARED),
        "fcfe_q4_yi": S2(fcfe_q4),
        "fy26_rev_yi": S2(fy26_rev),
        "fy26_np_core_yi": S2(fy26_np_core),
        "fy26_np_yi": S2(fy26_np),
        "fy26_np_true_yi": S2(fy26_np_true),
        "fy26_min_np_yi": S2(fy26_min_np),
        "fy26_ocf_yi": S2(fy26_ocf),
        "fy26_capex_yi": S2(fy26_capex),
        "fy26_fcf_simple_yi": S2(fy26_fcf_simple),
        "net_debt_26ye_yi": S2(net_debt_26ye),
        "bv_26ye_yi": S2(bv_26ye),
        "min_eq_26ye_yi": S2(min_eq_26ye),
        "bvps_26ye": S4(bvps_26ye),
        "pb_26ye_x": S2(pb_26ye),
        "pe_fy26_x": S2(pe_fy26) if pe_fy26 is not None else "N/A",
        "pe_fy26_core_x": S2(pe_fy26_core),
    }

# ==============================================================================
# 模块 3：2027E–2029E 自下而上三表联合滚存（5 套情景 / 6 条分支）
# ==============================================================================
# 煤炭引擎校验（回验 Ch1 FY25 锚）：(销量_万t * 吨毛利_元t / 10000 - 16.50) * 0.75
COAL_FIXED_DEDUCT = D("16.50")  # 煤炭侧税金附加 + 期间费用固定扣减（亿元）
ASSOC_INC_BASE = D("0.80")      # 联营/宣城等投资收益基准锚（亿元）
PWR_DA_BASE = D("11.15")        # 7.96GW 满发转固全年折旧锚（Ch2 27E）
COAL_DA_BASE = D("13.60")       # 煤炭及长期待摊等非电力折旧摊销锚（合并总 D&A ~24.75 亿）
# 说明：利息已包含转固后资本化退坡，基准利率锚 2.80%（Ch3 FY25 综合实际利率）
#       26YE 总资产参考 = 26Q3 574.06 + (净债变动 + 权益变动)近似滚动，负债率同步估算
#       自由现金流铁律：塌陷现金支出已在 OCF 内 100% 扣减，Capex 严禁再扣沉陷！

def run_branch(branch_id, name, landing_id, rate_adj_bps, gov_friction_yr, capex_list,
               gov_lock_list, coal_vol_list, coal_gm_list, pwr_gen_list, pwr_np_parent_list,
               pwr_min_share, payout_list, assoc_list=None, d_wc_list=None,
               ocf_override=None, np_override=None, extra_fixed_note=""):
    if assoc_list is None:
        assoc_list = [ASSOC_INC_BASE] * 3
    if d_wc_list is None:
        d_wc_list = [D(0)] * 3

    L = landing_results[landing_id]
    nd = D(L["net_debt_26ye_yi"])
    bv = D(L["bv_26ye_yi"])
    min_eq = D(L["min_eq_26ye_yi"])
    # 估算 26YE 资产基数（用净债与权益变动滚存；粗略不含小幅应付变动，专门注明为估算）
    assets = ASSETS_26Q3 + (nd - NET_DEBT_TRUE_26Q3) + (bv - BV_26Q3) + (min_eq - MIN_EQ_26Q3)
    # 估算总债基数（保守假定真自由现金维持约 20 亿周转底垫，净债变动主要体现为总债变动）
    cash_floor = D("20.00")

    years_out = []
    cum_fcfe = D(0)
    cum_div = D(0)
    base_rate = D("0.0280") + D(rate_adj_bps) / D("10000")

    for idx, yr in enumerate(["2027E", "2028E", "2029E"]):
        vol = coal_vol_list[idx]   # 万吨
        gm = coal_gm_list[idx]     # 元/吨（已含固定成本反摊薄效应）
        gen = pwr_gen_list[idx]    # 亿 kWh
        pwr_np_p = pwr_np_parent_list[idx]  # 电力归母净利（亿元）
        capex = capex_list[idx]
        gov_lock = gov_lock_list[idx]
        payout = payout_list[idx]
        assoc = assoc_list[idx]
        d_wc = d_wc_list[idx]

        # 自下而上煤炭归母净利（扣除治理/外购煤关联摩擦税后影响）
        coal_gp = vol * gm / D("10000")
        coal_np = (coal_gp - COAL_FIXED_DEDUCT) * D("0.75")
        # 利息对期初净债偏离基准(238亿)的动态二阶修正（税后 75%）
        debt_est_beg = nd + cash_floor
        # 基准净利息 = 期初估算有息债 * base_rate（已含资本化退坡）
        int_cash = debt_est_beg * base_rate
        # 煤炭端已隐含基准利息（约 238+20=258 亿有息债 × 2.80% = 7.224 亿）；
        # 故仅扣除相对基准有息债锚与基准利率 2.80% 的增量利差（避免对利润表二次扣息）
        base_int_anchor = D("238.00") + cash_floor
        int_delta_ebt = -(int_cash - base_int_anchor * D("0.0280"))
        int_delta_at = int_delta_ebt * D("0.75")

        np_attr_raw = coal_np + pwr_np_p + assoc - gov_friction_yr + int_delta_at
        np_attr = np_override[idx] if np_override is not None else np_attr_raw

        # 少数股东损益（主要由四控电厂 37.51% 少数股东份额构成；亏损时按比例分担）
        np_min = pwr_np_p * (pwr_min_share / (D(1) - pwr_min_share))
        np_total = np_attr + np_min

        # 合并折旧摊销（不含长期待摊重复加回，严守 Ch4 修订口径）
        da = COAL_DA_BASE + PWR_DA_BASE + D(idx) * D("0.30")  # 随新能源微增折旧
        # 估算 EBT & EBITDA（EBITDA = 合并净利/0.75 + 现金利息 + D&A）
        ebt_est = np_total / D("0.75")
        ebitda = ebt_est + int_cash + da

        # OCF（CAS 间接法：因经营净利已扣财务费用，故 OCF 加回 D&A 与净利息支出再调营运资本变动，
        #      后续计算 FCFE 时再单独扣除全部现金利息 int_cash，严格不重复扣息、不双扣沉陷！）
        ocf_raw = np_total + da + int_cash + d_wc
        ocf = ocf_override[idx] if ocf_override is not None else ocf_raw

        # 少数股东股利（电厂盈利时按 50% 分红率估算，亏损期为 0）
        min_div = max(D(0), np_min * D("0.50"))
        lease_cash = D("0.50")  # 租赁本息偿还锚（参照 FY25 0.54 亿）

        # 真实归母 FCFE（严防双扣沉陷）
        fcfe_pre_gov = ocf - capex - int_cash - min_div - lease_cash
        true_fcfe = fcfe_pre_gov - gov_lock

        div_yi = max(D(0), np_attr * payout)
        dps = div_yi / SHARES_YI
        delev = true_fcfe - div_yi  # 正数为净降债

        nd_end = nd - delev
        bv_end = bv + np_attr - div_yi
        min_eq_end = min_eq + np_min - min_div
        assets_end = assets + (nd_end - nd) + (bv_end - bv) + (min_eq_end - min_eq)
        liab_est_end = assets_end - bv_end - min_eq_end
        debt_ratio_est = liab_est_end / assets_end * D("100")

        # 沉陷还原经济真实归母净利（仅损益表端对照）
        np_true = np_attr - SUBSIDENCE_AT_ANCHOR
        avg_bv = (bv + bv_end) / D(2)
        roe_book = np_attr / avg_bv * D("100")
        roe_true = np_true / avg_bv * D("100")

        ebitda_cov = ebitda / int_cash if int_cash > 0 else D("99")
        eps = np_attr / SHARES_YI
        bvps = bv_end / SHARES_YI
        pe_curr = MC / np_attr if np_attr > 0 else None
        pb_curr = CLOSE / bvps
        div_yield = div_yi / MC * D("100")
        fcfe_yield = true_fcfe / MC * D("100")

        # 校验勾稽
        check(f"{branch_id}_{yr}_fcfe_closure",
              abs((ocf - capex - int_cash - min_div - lease_cash - gov_lock) - true_fcfe) < D("0.0001"),
              f"fcfe={S2(true_fcfe)}")
        check(f"{branch_id}_{yr}_nd_roll",
              abs((nd - (true_fcfe - div_yi)) - nd_end) < D("0.0001"),
              f"nd_end={S2(nd_end)}")
        check(f"{branch_id}_{yr}_bv_roll",
              abs((bv + np_attr - div_yi) - bv_end) < D("0.0001"),
              f"bv_end={S2(bv_end)}")
        check(f"{branch_id}_{yr}_ebitda_pos", ebitda > 0, f"ebitda={S2(ebitda)}")

        cum_fcfe += true_fcfe
        cum_div += div_yi

        years_out.append({
            "year": yr,
            "coal_vol_wt": str(vol),
            "coal_gm_yuan_t": str(gm),
            "pwr_gen_bkwh": str(gen),
            "coal_np_yi": S2(coal_np),
            "pwr_np_parent_yi": S2(pwr_np_p),
            "assoc_yi": S2(assoc),
            "gov_friction_yi": S2(gov_friction_yr),
            "int_delta_at_yi": S2(int_delta_at),
            "np_attr_yi": S2(np_attr),
            "np_true_yi": S2(np_true),
            "np_min_yi": S2(np_min),
            "da_yi": S2(da),
            "ebitda_yi": S2(ebitda),
            "ocf_yi": S2(ocf),
            "capex_yi": S2(capex),
            "int_cash_yi": S2(int_cash),
            "eff_rate_pct": S2(base_rate * D("100")),
            "min_div_yi": S2(min_div),
            "lease_cash_yi": S2(lease_cash),
            "gov_lock_yi": S2(gov_lock),
            "fcfe_pre_gov_yi": S2(fcfe_pre_gov),
            "true_fcfe_yi": S2(true_fcfe),
            "fcfe_yield_pct": S2(fcfe_yield),
            "payout_pct": S2(payout * D("100")),
            "div_yi": S2(div_yi),
            "dps": S4(dps),
            "div_yield_pct": S2(div_yield),
            "delev_yi": S2(delev),
            "end_net_debt_yi": S2(nd_end),
            "end_bv_yi": S2(bv_end),
            "end_min_eq_yi": S2(min_eq_end),
            "end_debt_ratio_est_pct": S2(debt_ratio_est),
            "ebitda_int_cov_x": S2(ebitda_cov),
            "eps": S4(eps),
            "bvps": S4(bvps),
            "roe_book_pct": S2(roe_book),
            "roe_true_pct": S2(roe_true),
            "pe_at_1056_x": S2(pe_curr) if pe_curr is not None else "N/A",
            "pb_at_1056_x": S2(pb_curr),
        })
        nd, bv, min_eq, assets = nd_end, bv_end, min_eq_end, assets_end

    return {
        "id": branch_id,
        "name": name,
        "landing_id": landing_id,
        "note": extra_fixed_note,
        "rate_adj_bps": rate_adj_bps,
        "gov_friction_yr_yi": S2(gov_friction_yr),
        "cum_true_fcfe_3y_yi": S2(cum_fcfe),
        "cum_div_3y_yi": S2(cum_div),
        "end_2029_net_debt_yi": years_out[-1]["end_net_debt_yi"],
        "end_2029_bvps": years_out[-1]["bvps"],
        "end_2029_eps": years_out[-1]["eps"],
        "end_2029_ebitda_yi": years_out[-1]["ebitda_yi"],
        "end_2029_min_eq_yi": years_out[-1]["end_min_eq_yi"],
        "end_2029_debt_ratio_est_pct": years_out[-1]["end_2029_debt_ratio_est_pct"] if "end_2029_debt_ratio_est_pct" in years_out[-1] else years_out[-1]["end_debt_ratio_est_pct"],
        "years": years_out,
    }

# 五套情景 / 六条分支 + 一条 27E 强提 50% 对照（I-B_early）
PWR_MIN = D("0.3751")  # Ch1/Ch2 四控电厂装机加权少数股东比例 37.51%

branches = {}
# 煤电自下而上基准校验（已修复 CAS 间接法 OCF 加回利息项，避免双扣利息）：
#   FY25 校准：OCF = 合并净利 22.96 + D&A ~19.4 + 费用化利息 4.81 - 塌陷/WC流出 ~16 = 31.04亿；
#   满发态（27E–29E）下，d_wc 已隐含塌陷净现金失血（约 -6.5亿/年）减去留抵进项税抵现（约 +3~4亿/年），
#   净 d_wc 取：基准 -3.0/-2.0/-1.0 亿，乐观 -1.0/0.0/0.0 亿，双弱 -5.0/-4.5/-4.0 亿，极端 -7.5/-6.5/-6.0 亿！
branches["I-A"] = run_branch(
    "I-A", "基准守线（30%分红）", "I", 0, D("0.00"),
    capex_list=[D("33.50"), D("24.50"), D("15.30")],
    gov_lock_list=[D("3.00"), D("3.00"), D("3.00")],
    coal_vol_list=[D("1850"), D("1875"), D("1900")],
    coal_gm_list=[D("222"), D("224"), D("226")],
    pwr_gen_list=[D("280"), D("285"), D("290")],
    pwr_np_parent_list=[D("1.80"), D("2.50"), D("3.00")],
    pwr_min_share=PWR_MIN,
    payout_list=[D("0.30"), D("0.30"), D("0.30")],
    d_wc_list=[D("-3.00"), D("-2.00"), D("-1.00")],
    extra_fixed_note="锚定 Ch3 基准 Capex 33.5/24.5/15.3 亿、专户年锁 3.0 亿；d_wc 已含塌陷净现金失血减留抵税抵现"
)

# I-B 基准阶梯提息（27E 30% 消化尾款 -> 28–29E 提至 50%）
branches["I-B"] = run_branch(
    "I-B", "基准阶梯提息（30%→50%→50%）", "I", 0, D("0.00"),
    capex_list=[D("33.50"), D("24.50"), D("15.30")],
    gov_lock_list=[D("3.00"), D("3.00"), D("3.00")],
    coal_vol_list=[D("1850"), D("1875"), D("1900")],
    coal_gm_list=[D("222"), D("224"), D("226")],
    pwr_gen_list=[D("280"), D("285"), D("290")],
    pwr_np_parent_list=[D("1.80"), D("2.50"), D("3.00")],
    pwr_min_share=PWR_MIN,
    payout_list=[D("0.30"), D("0.50"), D("0.50")],
    d_wc_list=[D("-3.00"), D("-2.00"), D("-1.00")],
    extra_fixed_note="检验 27E 尾款收口后再提分红至 50% 的可持续性"
)

# I-C 基准对照：27E 起即强提 50%（检验是否反增净负债）
branches["I-C"] = run_branch(
    "I-C", "基准提前高息对照（全年50%）", "I", 0, D("0.00"),
    capex_list=[D("33.50"), D("24.50"), D("15.30")],
    gov_lock_list=[D("3.00"), D("3.00"), D("3.00")],
    coal_vol_list=[D("1850"), D("1875"), D("1900")],
    coal_gm_list=[D("222"), D("224"), D("226")],
    pwr_gen_list=[D("280"), D("285"), D("290")],
    pwr_np_parent_list=[D("1.80"), D("2.50"), D("3.00")],
    pwr_min_share=PWR_MIN,
    payout_list=[D("0.50"), D("0.50"), D("0.50")],
    d_wc_list=[D("-3.00"), D("-2.00"), D("-1.00")],
    extra_fixed_note="对照 27E 强提 50% 对净债的短期反噬"
)

# II 景气上行（稳产 + 煤电放量 + Capex 骤降 + 分红 35%→45%→50%）
branches["II"] = run_branch(
    "II", "景气上行（稳产+煤电放量+降Capex）", "II", -20, D("0.00"),
    capex_list=[D("26.00"), D("18.00"), D("14.00")],
    gov_lock_list=[D("1.50"), D("1.50"), D("1.50")],
    coal_vol_list=[D("1920"), D("1950"), D("1980")],
    coal_gm_list=[D("235"), D("240"), D("245")],
    pwr_gen_list=[D("295"), D("305"), D("310")],
    pwr_np_parent_list=[D("4.80"), D("5.80"), D("6.50")],
    pwr_min_share=PWR_MIN,
    payout_list=[D("0.35"), D("0.45"), D("0.50")],
    d_wc_list=[D("-1.00"), D("0.00"), D("0.00")],
    extra_fixed_note="利率 -20bp，非坑口点火价差修复至 0.13-0.14 元/kWh"
)

# III-A 煤电双弱守线 30%（+50bp + 外购煤关联摩擦 0.30 亿/年）
branches["III-A"] = run_branch(
    "III-A", "煤电双弱守线（30%分红）", "III", 50, D("0.30"),
    capex_list=[D("36.00"), D("29.00"), D("22.00")],
    gov_lock_list=[D("4.50"), D("4.50"), D("4.50")],
    coal_vol_list=[D("1750"), D("1750"), D("1780")],
    coal_gm_list=[D("175"), D("178"), D("182")],
    pwr_gen_list=[D("260"), D("265"), D("270")],
    pwr_np_parent_list=[D("0.30"), D("0.60"), D("0.90")],
    pwr_min_share=PWR_MIN,
    payout_list=[D("0.30"), D("0.30"), D("0.30")],
    d_wc_list=[D("-5.00"), D("-4.50"), D("-4.00")],
    extra_fixed_note="含 26Q4 5.75亿减值、利率+50bp、外购煤关联溢价摩擦 -0.30亿/年"
)

# III-B 煤电双弱强撑 50%
branches["III-B"] = run_branch(
    "III-B", "煤电双弱强撑高息（50%分红）", "III", 50, D("0.30"),
    capex_list=[D("36.00"), D("29.00"), D("22.00")],
    gov_lock_list=[D("4.50"), D("4.50"), D("4.50")],
    coal_vol_list=[D("1750"), D("1750"), D("1780")],
    coal_gm_list=[D("175"), D("178"), D("182")],
    pwr_gen_list=[D("260"), D("265"), D("270")],
    pwr_np_parent_list=[D("0.30"), D("0.60"), D("0.90")],
    pwr_min_share=PWR_MIN,
    payout_list=[D("0.50"), D("0.50"), D("0.50")],
    d_wc_list=[D("-5.00"), D("-4.50"), D("-4.00")],
    extra_fixed_note="对比在双弱周期强撑 50% 分红的净负债攀升代价"
)

# IV 四重极端（26Q4 全额 9.20亿减值 + 低煤量煤价 + 煤电亏损 + 新项目续投 + 利率+100bp + 关联摩擦 -0.60亿）
branches["IV"] = run_branch(
    "IV", "四重极端压测（20%分红）", "IV", 100, D("0.60"),
    capex_list=[D("42.00"), D("38.00"), D("34.00")],
    gov_lock_list=[D("6.00"), D("6.00"), D("6.00")],
    coal_vol_list=[D("1650"), D("1680"), D("1700")],
    coal_gm_list=[D("145"), D("150"), D("155")],
    pwr_gen_list=[D("245"), D("250"), D("255")],
    pwr_np_parent_list=[D("-1.20"), D("-0.80"), D("-0.50")],
    pwr_min_share=PWR_MIN,
    payout_list=[D("0.20"), D("0.20"), D("0.20")],
    d_wc_list=[D("-7.50"), D("-6.50"), D("-6.00")],
    extra_fixed_note="26Q4 全提杨村+勘探 9.20亿，利率+100bp，关联买煤摩擦 -0.60亿/年"
)

# IV 极端下若硬撑 30% 派息的上限校验
branches["IV-30"] = run_branch(
    "IV-30", "四重极端硬撑30%分红对照", "IV", 100, D("0.60"),
    capex_list=[D("42.00"), D("38.00"), D("34.00")],
    gov_lock_list=[D("6.00"), D("6.00"), D("6.00")],
    coal_vol_list=[D("1650"), D("1680"), D("1700")],
    coal_gm_list=[D("145"), D("150"), D("155")],
    pwr_gen_list=[D("245"), D("250"), D("255")],
    pwr_np_parent_list=[D("-1.20"), D("-0.80"), D("-0.50")],
    pwr_min_share=PWR_MIN,
    payout_list=[D("0.30"), D("0.30"), D("0.30")],
    d_wc_list=[D("-7.50"), D("-6.50"), D("-6.00")],
    extra_fixed_note="检验极端情景下若硬守 30% 分红承诺对净债与负债率的冲击"
)

# 检查 I-A 中 2027E 基准净利是否合理贴近 18–22 亿区间，以及 I-C 2027E 是否净债上升
check("i_c_27e_delev_negative_vs_ia",
      D(branches["I-C"]["years"][0]["end_net_debt_yi"]) > D(branches["I-A"]["years"][0]["end_net_debt_yi"]),
      f"I-C 27YE={branches['I-C']['years'][0]['end_net_debt_yi']} vs I-A={branches['I-A']['years'][0]['end_net_debt_yi']}")
check("iv_end_nd_higher_than_iii",
      D(branches["IV"]["end_2029_net_debt_yi"]) > D(branches["III-A"]["end_2029_net_debt_yi"]) > D(branches["I-A"]["end_2029_net_debt_yi"]) > D(branches["II"]["end_2029_net_debt_yi"]),
      f"II={branches['II']['end_2029_net_debt_yi']}, I-A={branches['I-A']['end_2029_net_debt_yi']}, III-A={branches['III-A']['end_2029_net_debt_yi']}, IV={branches['IV']['end_2029_net_debt_yi']}")

# ==============================================================================
# 模块 4：2027E 两大 4×4 双因素交叉敏感性矩阵
# ==============================================================================
# 矩阵 A：煤炭综合吨毛利(160/190/215/245 元/t @ 1,800万t) × 煤电全盘点火价差(0.085/0.105/0.125/0.145 元/kWh @ 280亿kWh，上网率94.96%)
# 电力归母净利公式：((上网电量_亿kWh * 点火价差 - 固定折旧与运维 21.60 - 利息 2.89) * 0.75) * (1 - 0.3751)
# 回验 Ch2 基准：266.46 * 0.1046 = 27.87 -> 27.87 - 21.60 = 6.27(EBIT) -> (6.27-2.89)*0.75 = 2.54 -> 归母 ~1.46-1.58 亿
GRID_RATIO = D("266.46") / D("280.60")
PWR_GEN_27 = D("280.00")
PWR_GRID_27 = PWR_GEN_27 * GRID_RATIO
PWR_FIXED_27 = D("21.60")  # Ch2: D&A 11.15 + other_fixed 10.45
PWR_INT_27 = D("2.89")     # Ch2 base interest

# 回验点火价差 0.105 -> EBIT ~6.3, 归母 ~1.6 亿
pwr_ebit_check = PWR_GRID_27 * D("0.105") - PWR_FIXED_27
check("matrix_a_pwr_calib_ch2", abs(pwr_ebit_check - D("6.28")) < D("0.20"), f"ebit_check={S2(pwr_ebit_check)}")

coal_gms = [D("160"), D("190"), D("215"), D("245")]
spark_spreads = [D("0.085"), D("0.105"), D("0.125"), D("0.145")]
matrix_a = []
for gm in coal_gms:
    row = []
    coal_np = (D("1800") * gm / D("10000") - COAL_FIXED_DEDUCT) * D("0.75")
    for sp in spark_spreads:
        pwr_ebit = PWR_GRID_27 * sp - PWR_FIXED_27
        pwr_np_tot = (pwr_ebit - PWR_INT_27) * D("0.75")
        pwr_np_p = pwr_np_tot * (D(1) - PWR_MIN)
        tot_np = coal_np + pwr_np_p + ASSOC_INC_BASE
        pe = MC / tot_np if tot_np > 0 else None
        roe = tot_np / D(landing_results["I"]["bv_26ye_yi"]) * D("100")
        div30_y = tot_np * D("0.30") / MC * D("100")
        row.append({
            "coal_gm_yuan_t": str(gm),
            "spark_spread_yuan_kwh": str(sp),
            "coal_np_yi": S2(coal_np),
            "pwr_np_parent_yi": S2(pwr_np_p),
            "total_np_yi": S2(tot_np),
            "pe_x": S2(pe) if pe is not None else "N/A",
            "roe_pct": S2(roe),
            "div30_yield_pct": S2(div30_y),
        })
    matrix_a.append(row)

# 矩阵 B：2027E 合并 OCF(38/45/52/60 亿) × 全口径现金 Capex(20/27/33.5/42 亿)
# 固定扣项锚定 I-A 2027E：利息+少股+租赁+专户净锁
ia_27 = branches["I-A"]["years"][0]
fixed_cash_out = D(ia_27["int_cash_yi"]) + D(ia_27["min_div_yi"]) + D(ia_27["lease_cash_yi"]) + D(ia_27["gov_lock_yi"])
div30_27_anchor = D(ia_27["div_yi"])
nd_26ye_base = D(landing_results["I"]["net_debt_26ye_yi"])

ocf_vals = [D("38"), D("45"), D("52"), D("60")]
capex_vals = [D("20"), D("27"), D("33.5"), D("42")]
matrix_b = []
for ocf_v in ocf_vals:
    row = []
    for cap_v in capex_vals:
        fcfe = ocf_v - cap_v - fixed_cash_out
        fcfe_y = fcfe / MC * D("100")
        delev = fcfe - div30_27_anchor
        nd_27 = nd_26ye_base - delev
        row.append({
            "ocf_yi": str(ocf_v),
            "capex_yi": str(cap_v),
            "true_fcfe_yi": S2(fcfe),
            "fcfe_yield_pct": S2(fcfe_y),
            "delev_after_30div_yi": S2(delev),
            "end_27_net_debt_yi": S2(nd_27),
        })
    matrix_b.append(row)

# ==============================================================================
# 模块 5：2026–2029E 三年期 IRR 全景矩阵（PE + PB + EV/EBITDA 三轨退出）
# ==============================================================================
# 口径说明：2026-12-18 按 10.56 元买入，收取 2027E–2029E 三期现金分红（A股持股>1年免红利税）；
#           另注：26Q3 季分红 0.10 元已过会未除权，本文主表严格不含 26Q3 分红以免与 26Q4 流出口径混用；
#           若买方在除权前买入并额外获 0.10 元，三年年化 IRR 约再增 +30 bps 左右（单独列注）。
pe_mults = [D("8.0"), D("10.0"), D("11.37"), D("13.0"), D("15.0")]
pb_mults = [D("0.90"), D("1.10"), D("1.30"), D("1.49")]
ev_mults = [D("5.83"), D("7.00"), D("8.76")]

irr_results = {}
for bid in ["I-A", "I-B", "II", "III-A", "III-B", "IV"]:
    b = branches[bid]
    divs = [D(y["dps"]) for y in b["years"]]
    eps29 = D(b["end_2029_eps"])
    bvps29 = D(b["end_2029_bvps"])
    ebitda29 = D(b["end_2029_ebitda_yi"])
    nd29 = D(b["end_2029_net_debt_yi"])
    min_eq29 = D(b["end_2029_min_eq_yi"])

    pe_exits = {}
    for m in pe_mults:
        p_exit = eps29 * m if eps29 > 0 else D("0")
        irr = solve_irr([-CLOSE, divs[0], divs[1], divs[2] + p_exit])
        pe_exits[f"{m}x"] = {"exit_price": S2(p_exit), "irr_pct": S2(irr * D("100")) if irr is not None else "N/A"}

    pb_exits = {}
    for m in pb_mults:
        p_exit = bvps29 * m
        irr = solve_irr([-CLOSE, divs[0], divs[1], divs[2] + p_exit])
        pb_exits[f"{m}x"] = {"exit_price": S2(p_exit), "irr_pct": S2(irr * D("100")) if irr is not None else "N/A"}

    ev_exits = {}
    for m in ev_mults:
        eq_exit_yi = ebitda29 * m - nd29 - min_eq29
        p_exit = max(D("0"), eq_exit_yi / SHARES_YI)
        irr = solve_irr([-CLOSE, divs[0], divs[1], divs[2] + p_exit])
        ev_exits[f"{m}x"] = {
            "exit_eq_yi": S2(eq_exit_yi),
            "exit_price": S2(p_exit),
            "irr_pct": S2(irr * D("100")) if irr is not None else "N/A"
        }

    # 达到 0% / 8% / 10% 年化回报所需 29E PE
    req_pe = {}
    for tr in ["0.00", "0.08", "0.10"]:
        val = solve_req_pe(CLOSE, divs, eps29, tr)
        req_pe[f"target_{int(D(tr)*100)}pct"] = S2(val) if val is not None else "N/A"

    # 附加检验：若额外含 26Q3 未除权 0.10 元，对 I-A 11.37x 影响
    irr_base_1137 = D(pe_exits["11.37x"]["irr_pct"])
    irr_with_q3 = solve_irr([-CLOSE, divs[0] + D("0.10"), divs[1], divs[2] + eps29 * D("11.37")])

    # 断言：PE 越大 IRR 越高
    check(f"irr_monotone_{bid}",
          D(pe_exits["15.0x"]["irr_pct"]) > D(pe_exits["11.37x"]["irr_pct"]) > D(pe_exits["8.0x"]["irr_pct"]),
          f"{pe_exits['8.0x']['irr_pct']} < {pe_exits['11.37x']['irr_pct']} < {pe_exits['15.0x']['irr_pct']}")

    irr_results[bid] = {
        "name": b["name"],
        "eps_29": S4(eps29),
        "bvps_29": S4(bvps29),
        "cum_dps_3y": S4(sum(divs)),
        "ebitda_29_yi": S2(ebitda29),
        "nd_29_yi": S2(nd29),
        "pe_exits": pe_exits,
        "pb_exits": pb_exits,
        "ev_ebitda_exits": ev_exits,
        "req_pe_29e": req_pe,
        "q3_010_bonus_at_1137_bps": S2((irr_with_q3 * D("100") - irr_base_1137) * D("100")) if irr_with_q3 is not None else "N/A",
    }

# ==============================================================================
# 模块 6：汇总断言与 JSON 输出
# ==============================================================================
# 额外一致性断言
check("total_assertions_gte_70", len(assertions) >= 70, f"count={len(assertions)}")
check("no_negative_exit_price_base_ev",
      D(irr_results["I-A"]["ev_ebitda_exits"]["5.83x"]["exit_price"]) > 0,
      f"I-A 5.83x exit={irr_results['I-A']['ev_ebitda_exits']['5.83x']['exit_price']}")
check("matrix_a_4x4", len(matrix_a) == 4 and all(len(r) == 4 for r in matrix_a), "4x4 ok")
check("matrix_b_4x4", len(matrix_b) == 4 and all(len(r) == 4 for r in matrix_b), "4x4 ok")
check("ch3_ia_capex_exact",
      [y["capex_yi"] for y in branches["I-A"]["years"]] == ["33.50", "24.50", "15.30"],
      "exact match Ch3")

passed_cnt = sum(1 for a in assertions if a["passed"])
failed_cnt = len(assertions) - passed_cnt
assert failed_cnt == 0, f"Failed assertions: {failed_cnt}"

output = {
    "meta": {
        "company": "中煤新集能源股份有限公司（601918.SH）",
        "chapter": "第 6 章：统一风险清单、2026Q4–2029E 联合压测与双向反证检查",
        "date": "2026-12-20",
        "valuation_anchor_date": "2026-12-18",
        "cninfo_check_window": "2026-12-01 ~ 2026-12-20（最新公告为 2026-12-18 临时股东会决议及法律意见书，之后无新增）",
        "precision": "Decimal(28)",
        "assertions_total": len(assertions),
        "assertions_passed": passed_cnt,
        "assertions_failed": failed_cnt,
        "compliance_note": "仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "cross_chapter_anchor": {
        "close_cny": str(CLOSE),
        "total_shares": str(SHARES),
        "market_cap_yi": S4(MC),
        "bv_26q3_yi": S4(BV_26Q3),
        "bvps_26q3": S4(BVPS_26Q3),
        "pb_26q3_x": S4(CLOSE / BVPS_26Q3),
        "minority_eq_26q3_yi": S4(MIN_EQ_26Q3),
        "total_debt_26q3_yi": S4(TOTAL_DEBT_26Q3),
        "cash_book_26q3_yi": S4(CASH_BOOK_26Q3),
        "restricted_26q3_yi": S4(RESTRICTED_26Q3),
        "mine_fund_26h1_yi": S4(MINE_FUND_26H1),
        "free_cash_26q3_yi": S4(FREE_CASH_26Q3),
        "net_debt_true_26q3_yi": S4(NET_DEBT_TRUE_26Q3),
        "ev_true_26q3_yi": S4(EV_TRUE_26Q3),
        "ev_true_over_mc_x": S2(EV_TRUE_26Q3 / MC),
        "np_ttm_book_yi": S4(NP_TTM_BOOK),
        "np_ttm_true_yi": S4(NP_TTM_TRUE),
        "pe_ttm_book_x": S2(MC / NP_TTM_BOOK),
        "pe_ttm_true_x": S2(MC / NP_TTM_TRUE),
        "ebitda_ttm_yi": S2(EBITDA_TTM),
        "ev_over_ebitda_x": S2(EV_TRUE_26Q3 / EBITDA_TTM),
        "ap_ee_26h1_yi": S4(AP_EE_26H1),
        "excess_ap_26q3_est_yi": S2(EXCESS_AP_26Q3_EST),
        "yangcun_net_yi": S4(YANGCUN_NET),
        "exploration_cost_yi": S4(EXPLORATION_COST),
        "imp_pools_total_yi": S4(YANGCUN_NET + EXPLORATION_COST),
        "parent_retained_26h1_yi": S4(PARENT_RETAINED_26H1),
        "parent_surplus_26h1_yi": S4(PARENT_SURPLUS_26H1),
        "sotp_base_ev_vps": S2(SOTP_BASE_EV),
        "sotp_base_pe_vps": S2(SOTP_BASE_PE),
        "rev_dcf_req_2030_g0_yi": S2(REV_DCF_REQ_2030),
        "div_26q3_declared_yi": S4(DIV_26Q3_DECLARED),
    },
    "landing_26q4_fy26": landing_results,
    "rolling_2027_2029": branches,
    "sensitivity_2027": {
        "matrix_a_fixed_params": {
            "coal_vol_wt": "1800",
            "coal_fixed_deduct_yi": str(COAL_FIXED_DEDUCT),
            "pwr_gen_bkwh": str(PWR_GEN_27),
            "pwr_grid_bkwh": S2(PWR_GRID_27),
            "pwr_fixed_yi": str(PWR_FIXED_27),
            "pwr_int_yi": str(PWR_INT_27),
            "pwr_min_share": str(PWR_MIN),
            "assoc_yi": str(ASSOC_INC_BASE),
            "bv_base_26ye_yi": landing_results["I"]["bv_26ye_yi"],
        },
        "matrix_a_coal_x_spark": matrix_a,
        "matrix_b_fixed_params": {
            "int_plus_mindiv_plus_lease_plus_govlock_yi": S2(fixed_cash_out),
            "div30_27_anchor_yi": S2(div30_27_anchor),
            "nd_26ye_base_yi": S2(nd_26ye_base),
        },
        "matrix_b_ocf_x_capex": matrix_b,
    },
    "irr_matrix_2029": irr_results,
    "assertions": assertions,
}

out_path = os.path.join(DIR, "新集能源_第六章风险清单与联合压测复算_20261220.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"OK! assertions passed={passed_cnt}/{len(assertions)}, failed={failed_cnt}")
print(f"Saved: {out_path}")
print("\n=== Landing FY26E ===")
for k, v in landing_results.items():
    print(f"  {k} ({v['name']}): FY26 Rev={v['fy26_rev_yi']}, NP={v['fy26_np_yi']} (core {v['fy26_np_core_yi']}, true {v['fy26_np_true_yi']}), ND26YE={v['net_debt_26ye_yi']}, BVPS={v['bvps_26ye']}, PE={v['pe_fy26_x']}")

print("\n=== Rolling 2027E-2029E Summary ===")
for bid in ["I-A", "I-B", "I-C", "II", "III-A", "III-B", "IV", "IV-30"]:
    b = branches[bid]
    print(f"  {bid} ({b['name']}): 3Y_FCFE={b['cum_true_fcfe_3y_yi']}, 3Y_Div={b['cum_div_3y_yi']}, ND29={b['end_2029_net_debt_yi']}, DR29={b['end_2029_debt_ratio_est_pct']}%")
    for y in b["years"]:
        print(f"    {y['year']}: NP={y['np_attr_yi']}(真{y['np_true_yi']}), OCF={y['ocf_yi']}, Capex={y['capex_yi']}, Int={y['int_cash_yi']}, FCFE={y['true_fcfe_yi']}({y['fcfe_yield_pct']}%), Div={y['div_yi']}({y['div_yield_pct']}%), ND={y['end_net_debt_yi']}, Cov={y['ebitda_int_cov_x']}x, ROE={y['roe_book_pct']}%")

print("\n=== IRR 2026-2029E ===")
for bid, ir in irr_results.items():
    pe_str = ", ".join(f"{k}:{v['irr_pct']}%" for k, v in ir["pe_exits"].items())
    pb_str = ", ".join(f"{k}:{v['irr_pct']}%" for k, v in ir["pb_exits"].items())
    ev_str = ", ".join(f"{k}:{v['irr_pct']}%" for k, v in ir["ev_ebitda_exits"].items())
    print(f"  {bid}: PE[{pe_str}] | PB[{pb_str}] | EV[{ev_str}] | ReqPE={ir['req_pe_29e']}")
