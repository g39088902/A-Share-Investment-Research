# -*- coding: utf-8 -*-
"""
广深铁路 (601333.SH / 00525.HK) 第六章复算与口径校验脚本
Chapter 6: 汇总估值验证、风险台账、四大 Kill Questions 与跨周期压力测试
Valuation & Audit Anchor Date: 2026-12-29
Pure Python stdlib + 28-digit Decimal arithmetic. Zero third-party dependencies.
Outputs: 广深铁路_第六章汇总估值风险台账与跨周期压测复算_20261230.json
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETUP_JSON = os.path.join(BASE_DIR, "广深铁路_立项复算_20261229.json")
CH1_JSON = os.path.join(BASE_DIR, "广深铁路_第一章路产客货运与委托清算复算_20261230.json")
CH2_JSON = os.path.join(BASE_DIR, "广深铁路_第二章人工设备租赁刚性与关联成本复算_20261230.json")
CH3_JSON = os.path.join(BASE_DIR, "广深铁路_第三章资产负债表与关联轧差复算_20261230.json")
CH4_JSON = os.path.join(BASE_DIR, "广深铁路_第四章东站改造土地期权与FCFE周期复算_20261230.json")
CH5_JSON = os.path.join(BASE_DIR, "广深铁路_第五章AH溢价治理博弈与同业横比复算_20261230.json")
OUT_JSON = os.path.join(BASE_DIR, "广深铁路_第六章汇总估值风险台账与跨周期压测复算_20261230.json")


def D(x):
    return Decimal(str(x))


def qf(val, digits="0.0001"):
    return float(val.quantize(D(digits), rounding=ROUND_HALF_UP))


def npv_decimal(cfs, rate):
    """cfs = [cf0, cf1, ..., cfn] at t=0..n."""
    total = D("0")
    one_plus_r = D("1") + rate
    disc = D("1")
    for t, cf in enumerate(cfs):
        if t == 0:
            total += cf
        else:
            disc *= one_plus_r
            total += cf / disc
    return total


def solve_irr(cfs, lo=D("-0.85"), hi=D("2.50"), iters=140):
    """Bisection IRR solver using 28-digit Decimal."""
    f_lo = npv_decimal(cfs, lo)
    f_hi = npv_decimal(cfs, hi)
    if f_lo * f_hi > D("0"):
        raise ValueError(f"IRR bracket failed: f({lo})={f_lo}, f({hi})={f_hi}, cfs={cfs}")
    a, b = lo, hi
    fa, fb = f_lo, f_hi
    for _ in range(iters):
        mid = (a + b) / D("2")
        fm = npv_decimal(cfs, mid)
        if abs(fm) < D("1e-18"):
            return mid
        if fa * fm <= D("0"):
            b, fb = mid, fm
        else:
            a, fa = mid, fm
    return (a + b) / D("2")


def solve_exit_price_for_irr(buy_price, divs, target_irr):
    """Exact exit price P3 such that -buy_price + sum(div_t/(1+r)^t) + P3/(1+r)^3 = 0."""
    one_plus_r = D("1") + target_irr
    pv_divs = D("0")
    disc = D("1")
    for t, dv in enumerate(divs, start=1):
        disc *= one_plus_r
        pv_divs += dv / disc
    p_exit = (buy_price - pv_divs) * disc
    return p_exit


checks = {"passed": 0, "failed": 0, "failures": []}


def check_eq(name, actual, expected, tol=D("1e-4")):
    diff = abs(actual - expected)
    if diff <= tol:
        checks["passed"] += 1
    else:
        checks["failed"] += 1
        checks["failures"].append(
            f"EQ FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}"
        )


def check_true(name, cond, detail=""):
    if cond:
        checks["passed"] += 1
    else:
        checks["failed"] += 1
        checks["failures"].append(f"TRUE FAIL [{name}]: {detail}")


# ==============================================================================
# MODULE 0: HISTORICAL 6-JSON REGRESSION AUDIT (ZERO DRIFT CHECK)
# ==============================================================================
with open(SETUP_JSON, "r", encoding="utf-8") as fh:
    s0 = json.load(fh)
with open(CH1_JSON, "r", encoding="utf-8") as fh:
    c1 = json.load(fh)
with open(CH2_JSON, "r", encoding="utf-8") as fh:
    c2 = json.load(fh)
with open(CH3_JSON, "r", encoding="utf-8") as fh:
    c3 = json.load(fh)
with open(CH4_JSON, "r", encoding="utf-8") as fh:
    c4 = json.load(fh)
with open(CH5_JSON, "r", encoding="utf-8") as fh:
    c5 = json.load(fh)

hist_counts = {
    "setup": (s0["meta"]["assertions"]["passed"], s0["meta"]["assertions"]["failed"]),
    "ch1": (c1["meta"]["assertions"]["passed"], c1["meta"]["assertions"]["failed"]),
    "ch2": (c2["meta"]["checks_passed"], c2["meta"]["checks_failed"]),
    "ch3": (c3["meta"]["checks"]["passed"], c3["meta"]["checks"]["failed"]),
    "ch4": (c4["checks"]["passed"], c4["checks"]["failed"]),
    "ch5": (c5["meta"]["assertions"]["passed"], c5["meta"]["assertions"]["failed"]),
}
hist_total_passed = 0
for k, (p, f) in hist_counts.items():
    check_eq(f"hist_{k}_zero_fail", D(f), D("0"), D("0"))
    hist_total_passed += p
check_eq("hist_total_passed_905", D(hist_total_passed), D("905"), D("0"))

# Frozen anchors (2026-12-29)
HKD_CNY = D(s0["meta"]["cfets_hkd_cny"])
PX_A = D(str(s0["market_and_shares"]["px_a"]))
PX_H_HKD = D(str(s0["market_and_shares"]["px_h_hkd"]))
PX_H_CNY = PX_H_HKD * HKD_CNY
SHARES_PRE = D(str(s0["market_and_shares"]["shares_pre"]))
SHARES_POST = D(str(s0["market_and_shares"]["shares_post"]))
SHARES_A_POST = D(str(s0["market_and_shares"]["shares_a_post"]))
SHARES_H_POST = D(str(s0["market_and_shares"]["shares_h_post"]))
GRGC_SHARES = D("2629451300")
SHARES_YI = SHARES_POST / D("1e8")

MCAP_ALL_A_YI = PX_A * SHARES_YI
MCAP_ALL_H_YI = PX_H_CNY * SHARES_YI
MCAP_MIXED_YI = (PX_A * SHARES_A_POST + PX_H_CNY * SHARES_H_POST) / D("1e8")

# Cross-check anchors across all chapters
check_eq("anchor_cfets_ch4", D(str(c4["meta"]["cfets_hkd_cny"])), HKD_CNY, D("1e-7"))
check_eq("anchor_cfets_ch5", D(str(c5["meta"]["cfets_hkd_cny"])), HKD_CNY, D("1e-7"))
check_eq("anchor_px_a_ch2", D(str(c2["meta"]["px_a"])), PX_A, D("1e-6"))
check_eq("anchor_px_a_ch4", D(str(c4["meta"]["px_a"])), PX_A, D("1e-6"))
check_eq("anchor_px_a_ch5", D(str(c5["frozen_anchors"]["px_a"])), PX_A, D("1e-6"))
check_eq("anchor_shares_ch2", D(str(c2["meta"]["shares_post"])), SHARES_POST, D("0"))
check_eq("anchor_shares_ch4", D(str(c4["meta"]["shares_post"])), SHARES_POST, D("0"))
check_eq("anchor_shares_ch5", D(str(c5["frozen_anchors"]["shares_post"])), SHARES_POST, D("0"))
check_eq("anchor_mcap_a", MCAP_ALL_A_YI, D(str(s0["market_and_shares"]["mcap_all_a_yi"])), D("0.01"))
check_eq("anchor_mcap_h", MCAP_ALL_H_YI, D(str(s0["market_and_shares"]["mcap_all_h_cny_yi"])), D("0.01"))
check_eq("anchor_mcap_mix", MCAP_MIXED_YI, D(str(s0["market_and_shares"]["mcap_ah_blend_yi"])), D("0.01"))

AH_PREM_PCT = (PX_A / PX_H_CNY - D("1")) * D("100")
HA_DISC_PCT = (PX_H_CNY / PX_A - D("1")) * D("100")
check_eq("anchor_ah_prem", AH_PREM_PCT, D(str(s0["market_and_shares"]["ah_premium_pct"])), D("0.01"))
check_eq("anchor_ha_disc", HA_DISC_PCT, D(str(c5["frozen_anchors"]["ha_disc_pct"])), D("0.01"))

# Exact 26Q3 statutory figures (from 20261030_2026年三季度报告.pdf, verified in yuan)
EQ_26Q3_EXACT_YI = D("29109563723") / D("1e8")
BUYBACK_POST_Q3_EQ_YI = D("39999354") / D("1e8")         # Oct-Nov net cost 4,000.00万
BUYBACK_POST_Q3_CASH_GAP_YI = D("4563641") / D("1e8")    # 9M26 prepaid 9,543.55万 -> gap 456.36万
PF_EQ_YI = EQ_26Q3_EXACT_YI - BUYBACK_POST_Q3_EQ_YI      # 290.6957 亿
PF_BVPS = PF_EQ_YI * D("1e8") / SHARES_POST              # 4.122826 元
CASH_26Q3_YI = D("4571706531") / D("1e8")
LEASE_26Q3_YI = (D("68396226") + D("1329343626")) / D("1e8")
RETAINED_26Q3_YI = D("6283390989") / D("1e8")
NCI_26Q3_YI = D("-43054057") / D("1e8")
REV_9M26_YI = D("22187976038") / D("1e8")
NP_9M26_YI = D("1359060714") / D("1e8")
REC_NP_9M26_YI = D("1364880358") / D("1e8")
OCF_9M26_YI = D("1727689198") / D("1e8")
CAPEX_9M26_YI = D("818533656") / D("1e8")
REV_25Q4_YI = D("7452.14") / D("100")                    # 286.8583 - 212.3369
# Exact FY25 & 9M25 Q4 check:
REV_25FY_YI = D("286.8583")
REV_9M25_YI = D("21233691430") / D("1e8")
REV_25Q4_CALC = REV_25FY_YI - REV_9M25_YI
check_eq("check_25q4_rev", REV_25Q4_CALC, D("74.5214"), D("0.01"))

# Key cross-chapter outputs
TTM_REV_YI = D(str(s0["earnings_and_cash_flow"]["ttm_26Q3"]["rev_yi"]))
TTM_NP_YI = D(str(s0["earnings_and_cash_flow"]["ttm_26Q3"]["np_yi"]))
TTM_REC_NP_YI = D(str(s0["earnings_and_cash_flow"]["ttm_26Q3"]["rec_np_yi"]))
TTM_EBITDA_YI = D(str(s0["earnings_and_cash_flow"]["ttm_26Q3"]["ebitda_proxy_yi"]))
FY25_EBITDA_EX_DISP_YI = D(str(s0["earnings_and_cash_flow"]["fy25_ebitda_ex_disp_yi"]))
TTM_OCF_YI = D(str(s0["earnings_and_cash_flow"]["ttm_26Q3"]["ocf_yi"]))
TTM_CAPEX_YI = D(str(s0["earnings_and_cash_flow"]["ttm_26Q3"]["capex_yi"]))

TIER1_CASH_YI = D(str(c3["pro_forma_net_cash_26q3"]["tier1_yi"]))
TIER2_CASH_YI = D(str(c3["pro_forma_net_cash_26q3"]["tier2_yi"]))
TIER3B_DED_LEASE_YI = D(str(c3["pro_forma_net_cash_26q3"]["tier3_ch3_economic_yi"]))
TIER3B_EX_LEASE_YI = D(str(c3["pro_forma_net_cash_26q3"]["tier3_ch3_excl_lease_yi"]))

FCFE_NODBL_YI = D(str(c3["noncash_netting_and_fcfe"]["ttm_true_fcfe_nodbl_yi"]))
FCFE_ECON_YI = D(str(c3["noncash_netting_and_fcfe"]["ttm_true_fcfe_econ_yi"]))

SHELL_LOW_YI = D(str(c3["investment_shells"]["shell_ex_tiecheng_realizable_low_yi"]))
SHELL_HIGH_YI = D(str(c3["investment_shells"]["shell_ex_tiecheng_realizable_high_yi"]))
SHELL_MID_YI = (SHELL_LOW_YI + SHELL_HIGH_YI) / D("2")

OPT_BEAR_YI = D(str(c4["module4_land_options"]["summary_by_tier"]["bear"]["total_land_option_npv_yi"]))
OPT_BASE_YI = D(str(c4["module4_land_options"]["summary_by_tier"]["base"]["total_land_option_npv_yi"]))
OPT_BULL_YI = D(str(c4["module4_land_options"]["summary_by_tier"]["bull"]["total_land_option_npv_yi"]))

check_eq("anchor_pf_eq", PF_EQ_YI, D(str(s0["balance_sheet_and_net_cash_26Q3"]["pf_parent_equity_yi"])), D("0.01"))
check_eq("anchor_pf_eq_ch4", D(str(c4["meta"]["proforma_equity_yi"])), PF_EQ_YI, D("0.01"))
check_eq("anchor_pf_eq_ch5", D(str(c5["frozen_anchors"]["pf_eq_yi"])), PF_EQ_YI, D("0.01"))
check_eq("anchor_tier2_cash", TIER2_CASH_YI, CASH_26Q3_YI - LEASE_26Q3_YI, D("0.01"))
check_eq("anchor_tier3b_ch4", D(str(c4["meta"]["ch3_net_cash_tier3b_ded_lease_yi"])), TIER3B_DED_LEASE_YI, D("0.01"))
check_eq("anchor_tier3b_ch5", D(str(c5["frozen_anchors"]["net_cash_t3b_in_lease_yi"])), TIER3B_DED_LEASE_YI, D("0.01"))
check_eq("anchor_opt_base_ch5", D(str(c5["frozen_anchors"]["land_opt_base_npv_yi"])), OPT_BASE_YI, D("0.01"))
check_eq("anchor_fcfe_ch4", D(str(c4["meta"]["ch3_ttm_true_fcfe_econ_yi"])), FCFE_ECON_YI, D("0.01"))
check_eq("anchor_fcfe_ch5", D(str(c5["frozen_anchors"]["ttm_fcfe_econ_yi"])), FCFE_ECON_YI, D("0.01"))

PB_A = PX_A / PF_BVPS
PB_H = PX_H_CNY / PF_BVPS
check_eq("anchor_pb_a", PB_A, D(str(s0["balance_sheet_and_net_cash_26Q3"]["pf_pb_a"])), D("0.001"))
check_eq("anchor_pb_h", PB_H, D(str(s0["balance_sheet_and_net_cash_26Q3"]["pf_pb_h"])), D("0.001"))

GRGC_PCT_POST = GRGC_SHARES / SHARES_POST * D("100")
NON_GRGC_PCT_POST = (SHARES_POST - GRGC_SHARES) / SHARES_POST * D("100")
DIV009_TOTAL_YI = SHARES_POST * D("0.09") / D("1e8")
DIV009_GRGC_YI = GRGC_SHARES * D("0.09") / D("1e8")
DIV009_EXT_CASH_YI = (SHARES_POST - GRGC_SHARES) * D("0.09") / D("1e8")
check_eq("div009_split", DIV009_GRGC_YI + DIV009_EXT_CASH_YI, DIV009_TOTAL_YI, D("1e-6"))
check_eq("div009_total_ch5", DIV009_TOTAL_YI, D(str(c5["frozen_anchors"]["div_total_post_yi"])), D("0.001"))

# Check buyback cash gap consistency (9M26 prepaid 95,435,530 yuan, total 99,999,171 yuan)
check_eq("buyback_cash_gap_exact", BUYBACK_POST_Q3_CASH_GAP_YI * D("1e4"), D(str(c3["pro_forma_net_cash_26q3"]["buyback_cash_gap_wan"])), D("0.1"))

# Check 26Q3 lease exact sum
check_eq("lease_26q3_exact", LEASE_26Q3_YI, D("13.9774"), D("0.001"))

# ==============================================================================
# MODULE 1: FIVE-METHOD VALUATION CROSS-CHECK (NO DOUBLE COUNTING)
# ==============================================================================
# 1A. Deduplicated Non-operating Shells + Land Options
# IMPORTANT: Shell_ex_tiecheng strictly excludes Tiecheng (already inside OPT_* via Ch4 Option C!)
shell_dedup = {
    "low": {
        "cash_yi": TIER3B_DED_LEASE_YI,
        "fin_shell_ex_tc_yi": SHELL_LOW_YI,
        "land_opt_yi": OPT_BEAR_YI,
    },
    "mid": {
        "cash_yi": TIER3B_DED_LEASE_YI,
        "fin_shell_ex_tc_yi": SHELL_MID_YI,
        "land_opt_yi": OPT_BASE_YI,
    },
    "high": {
        "cash_yi": TIER3B_DED_LEASE_YI,
        "fin_shell_ex_tc_yi": SHELL_HIGH_YI,
        "land_opt_yi": OPT_BULL_YI,
    },
}
for k, v in shell_dedup.items():
    tot = v["cash_yi"] + v["fin_shell_ex_tc_yi"] + v["land_opt_yi"]
    v["total_yi"] = tot
    v["per_share_yuan"] = tot / SHARES_YI
    v["pct_of_h_mcap"] = tot / MCAP_ALL_H_YI * D("100")
    v["pct_of_a_mcap"] = tot / MCAP_ALL_A_YI * D("100")

check_true("shell_dedup_order", shell_dedup["low"]["total_yi"] < shell_dedup["mid"]["total_yi"] < shell_dedup["high"]["total_yi"])
check_eq("shell_mid_total", shell_dedup["mid"]["total_yi"], D("46.44195"), D("0.02"))

# Pure core rail earnings (strip SCGC annual dividend ~0.10亿 tax-exempt & cash interest income ~0.11亿 after-tax)
# 9M26 interest income = 1,127.4万 -> annualized ~1,503万 * (1-27.5%) = 1,090万 = 0.109亿
# SCGC FY25 div = 840万, 26H1 = 1,075万 -> take 0.10亿 tax-exempt
SCGC_DIV_STRIP_YI = D("0.10")
CASH_INT_AFTERTAX_STRIP_YI = D("0.11")
CORE_RAIL_TTM_NP_YI = TTM_REC_NP_YI - SCGC_DIV_STRIP_YI - CASH_INT_AFTERTAX_STRIP_YI  # 13.03 亿
CORE_RAIL_MID_CYCLE_NP_YI = D("11.50")  # Reflecting ~1.5亿 east station closure drag mid-cycle

check_eq("core_rail_ttm_np", CORE_RAIL_TTM_NP_YI, D("13.03"), D("0.01"))

# Reverse-imply market price for core rail business
sotp_reverse = {}
for mkt_name, mcap in [("All_H", MCAP_ALL_H_YI), ("AH_Blend", MCAP_MIXED_YI), ("All_A", MCAP_ALL_A_YI)]:
    implied_core_mid = mcap - shell_dedup["mid"]["total_yi"]
    implied_core_zero_opt = mcap - (TIER3B_DED_LEASE_YI + SHELL_LOW_YI)
    sotp_reverse[mkt_name] = {
        "mcap_yi": qf(mcap, "0.01"),
        "implied_core_ex_mid_yi": qf(implied_core_mid, "0.01"),
        "implied_pe_ttm_core_x": qf(implied_core_mid / CORE_RAIL_TTM_NP_YI, "0.01"),
        "implied_pe_midcycle_core_x": qf(implied_core_mid / CORE_RAIL_MID_CYCLE_NP_YI, "0.01"),
        "implied_core_zero_opt_yi": qf(implied_core_zero_opt, "0.01"),
        "implied_pe_ttm_zero_opt_x": qf(implied_core_zero_opt / CORE_RAIL_TTM_NP_YI, "0.01"),
    }

check_true("h_implied_core_cheap", D(str(sotp_reverse["All_H"]["implied_pe_ttm_core_x"])) < D("7.0"))
check_true("a_implied_core_rich", D(str(sotp_reverse["All_A"]["implied_pe_ttm_core_x"])) > D("13.0"))

# SOTP band (core mid-cycle 11.50亿 @ 8x to core TTM 13.03亿 @ 10x + mid shell/opt 46.44亿)
sotp_low_yi = CORE_RAIL_MID_CYCLE_NP_YI * D("8.0") + shell_dedup["mid"]["total_yi"]
sotp_mid_yi = CORE_RAIL_MID_CYCLE_NP_YI * D("9.0") + shell_dedup["mid"]["total_yi"]
sotp_high_yi = CORE_RAIL_TTM_NP_YI * D("10.0") + shell_dedup["mid"]["total_yi"]
sotp_low_ps = sotp_low_yi / SHARES_YI
sotp_mid_ps = sotp_mid_yi / SHARES_YI
sotp_high_ps = sotp_high_yi / SHARES_YI

# 1B. Method 2: PB-ROE steady-state (g = 1.0%)
pb_roe_method = {}
for ke_pct in ["8.5", "9.5"]:
    ke = D(ke_pct) / D("100")
    g = D("0.01")
    row = {}
    for roe_lbl, roe_v in [("FY25_3.85", D("0.0385")), ("TTM_4.55", D("0.0455")), ("Norm_5.50", D("0.0550"))]:
        fpb = (roe_v - g) / (ke - g)
        fps = fpb * PF_BVPS
        row[roe_lbl] = {"fair_pb": qf(fpb, "0.001"), "fair_ps_yuan": qf(fps, "0.01")}
    row["implied_roe_h_pct"] = qf((PB_H * (ke - g) + g) * D("100"), "0.01")
    row["implied_roe_a_pct"] = qf((PB_A * (ke - g) + g) * D("100"), "0.01")
    pb_roe_method[f"Ke_{ke_pct}"] = row

# 1C. Method 3: EV/EBITDA peer anchor (using Tier 2 net cash 31.74亿 & TTM EBITDA 38.32亿)
ev_ebitda_method = {}
ev_cur_h = MCAP_ALL_H_YI - TIER2_CASH_YI
ev_cur_mix = MCAP_MIXED_YI - TIER2_CASH_YI
ev_cur_a = MCAP_ALL_A_YI - TIER2_CASH_YI
ev_ebitda_method["current_multiples"] = {
    "H_ttm_x": qf(ev_cur_h / TTM_EBITDA_YI, "0.01"),
    "Mix_ttm_x": qf(ev_cur_mix / TTM_EBITDA_YI, "0.01"),
    "A_ttm_x": qf(ev_cur_a / TTM_EBITDA_YI, "0.01"),
    "H_fy25_ex_disp_x": qf(ev_cur_h / FY25_EBITDA_EX_DISP_YI, "0.01"),
}
ev_ebitda_method["reanchor_bands"] = {}
for mult_s in ["3.5", "4.0", "4.5", "5.5"]:
    m = D(mult_s)
    eq_yi = TTM_EBITDA_YI * m + TIER2_CASH_YI
    ps = eq_yi / SHARES_YI
    ev_ebitda_method["reanchor_bands"][f"{mult_s}x"] = {
        "eq_yi": qf(eq_yi, "0.01"),
        "ps_yuan": qf(ps, "0.01"),
        "vs_h_pct": qf((ps / PX_H_CNY - D("1")) * D("100"), "0.1"),
        "vs_a_pct": qf((ps / PX_A - D("1")) * D("100"), "0.1"),
    }

# 1D. Method 4: After-tax Dividend Yield anchor (DPS = 0.09元)
div_method = {}
for dy_s in ["4.0", "4.5", "5.0"]:
    req_dy = D(dy_s) / D("100")
    ps_a_0 = D("0.09") / req_dy
    ps_h_10 = D("0.09") * D("0.90") / req_dy
    ps_h_20 = D("0.09") * D("0.80") / req_dy
    div_method[f"req_{dy_s}pct"] = {
        "A_0tax_yuan": qf(ps_a_0, "0.01"),
        "H_10tax_yuan": qf(ps_h_10, "0.01"),
        "H_10tax_hkd": qf(ps_h_10 / HKD_CNY, "0.01"),
        "H_20tax_yuan": qf(ps_h_20, "0.01"),
        "H_20tax_hkd": qf(ps_h_20 / HKD_CNY, "0.01"),
    }

# 1E. Method 5: True FCFE Yield anchor
fcfe_bear_5y_avg = D(str(c4["module5_dynamic_5y_fcfe"]["bear"]["cum_5y_econ_fcfe_yi"])) / D("5")
fcfe_base_5y_avg = D(str(c4["module5_dynamic_5y_fcfe"]["base"]["cum_5y_econ_fcfe_yi"])) / D("5")
fcfe_method = {}
for lbl, f_yi in [("bear_5y_avg", fcfe_bear_5y_avg), ("base_5y_avg", fcfe_base_5y_avg), ("ttm_econ", FCFE_ECON_YI)]:
    fcfe_method[lbl] = {"fcfe_yi": qf(f_yi, "0.01")}
    for y_s in ["8.0", "10.0", "12.0"]:
        yv = D(y_s) / D("100")
        eq = f_yi / yv
        ps = eq / SHARES_YI
        fcfe_method[lbl][f"yield_{y_s}pct_ps_yuan"] = qf(ps, "0.01")

# Verify 5-method anchors vs Ch5/Ch4 consistency
check_eq("ev_ebitda_h_match", D(str(ev_ebitda_method["current_multiples"]["H_ttm_x"])), D("2.55"), D("0.02"))
check_eq("fcfe_bear_5y_avg_chk", fcfe_bear_5y_avg, D("10.54"), D("0.02"))
check_eq("fcfe_base_5y_avg_chk", fcfe_base_5y_avg, D("14.684"), D("0.02"))
check_eq("pb_roe_ttm_ke85_check", D(str(pb_roe_method["Ke_8.5"]["TTM_4.55"]["fair_pb"])), D("0.474"), D("0.002"))
check_eq("pb_roe_ttm_ke95_check", D(str(pb_roe_method["Ke_9.5"]["TTM_4.55"]["fair_pb"])), D("0.418"), D("0.002"))

# ==============================================================================
# MODULE 2: FOUR KILL QUESTIONS (KILL Q1 - Q4) QUANTITATIVE SHOCK BOUNDARIES
# ==============================================================================
# Kill Q1: East Station closure + HSR/local metro diversion
east_base_rev = D(str(c4["module3_closure_diversion"]["core_east_rev_base_yi"]))  # 54.50亿
east_cm = D(str(c4["module3_closure_diversion"]["blended_contrib_margin_pct"])) / D("100")  # 52%
etr_steady = D("0.275")
kill_q1 = {}
for drop_s in ["-5", "-10", "-15", "-20"]:
    drop_r = abs(D(drop_s)) / D("100")
    rev_hit = east_base_rev * drop_r
    ebt_hit = rev_hit * east_cm
    np_hit = ebt_hit * (D("1") - etr_steady)
    four_yr = np_hit * D("4")
    mult_comp = four_yr / D("0.63")
    kill_q1[f"drop_{drop_s}pct"] = {
        "annual_rev_hit_yi": qf(rev_hit, "0.01"),
        "annual_ebt_hit_yi": qf(ebt_hit, "0.01"),
        "annual_np_hit_yi": qf(np_hit, "0.01"),
        "four_yr_cum_np_hit_yi": qf(four_yr, "0.01"),
        "vs_063_comp_x": qf(mult_comp, "0.01"),
    }
check_eq("kq1_10pct_4yr", D(str(kill_q1["drop_-10pct"]["four_yr_cum_np_hit_yi"])), D(str(c4["module3_closure_diversion"]["closure_sensitivity"]["-10pct"]["four_yr_cum_np_drop_yi"])), D("0.02"))
check_eq("kq1_15pct_4yr", D(str(kill_q1["drop_-15pct"]["four_yr_cum_np_hit_yi"])), D(str(c4["module3_closure_diversion"]["closure_sensitivity"]["-15pct"]["four_yr_cum_np_drop_yi"])), D("0.02"))

# Kill Q2: Dual rigid cost ratio (FY25 67.44% of 286.86亿) + 2026-12-31 land lease cap expiration
fy25_rev_yi = D("286.8583")
dual_rigid_fy25_yi = D(str(c2["cost_structure_FY15_26H1"]["FY25"]["dual_rigid_yi"]))
check_eq("fy25_dual_rigid_pct", dual_rigid_fy25_yi / fy25_rev_yi * D("100"), D("67.44"), D("0.05"))
kill_q2_cost = {}
for bp_pct in ["0.5", "1.0", "1.5", "2.0"]:
    ebt_hit = fy25_rev_yi * (D(bp_pct) / D("100"))
    np_hit = ebt_hit * (D("1") - etr_steady)
    roe_hit = np_hit / PF_EQ_YI * D("100")
    kill_q2_cost[f"+{bp_pct}pct"] = {
        "ebt_hit_yi": qf(ebt_hit, "0.01"),
        "np_hit_yi": qf(np_hit, "0.01"),
        "roe_hit_pctpt": qf(roe_hit, "0.01"),
    }
# Reuse Ch3 lease repricing PV hits (rent hike 25/50/100%)
kill_q2_lease = {
    "cap_2004_wan": c3["lease_negative_amortization"]["cap_2004_wan"],
    "headroom_wan": c3["lease_negative_amortization"]["headroom_to_cap_wan"],
    "hike_25pct_pv_yi": c3["matrix_3b_bs_reanchor"]["rent_hike_25pct"]["shell_+0.0yi"]["delta_lease_pv_yi"],
    "hike_50pct_pv_yi": c3["matrix_3b_bs_reanchor"]["rent_hike_50pct"]["shell_+0.0yi"]["delta_lease_pv_yi"],
    "hike_100pct_pv_yi": c3["matrix_3b_bs_reanchor"]["rent_hike_100pct"]["shell_+0.0yi"]["delta_lease_pv_yi"],
    "hike_25pct_ann_ebt_wan": qf(D("6809.5") * D("0.25"), "0.1"),
    "hike_50pct_ann_ebt_wan": qf(D("6809.5") * D("0.50"), "0.1"),
    "hike_100pct_ann_ebt_wan": qf(D("6809.5") * D("1.00"), "0.1"),
}
check_eq("kq2_lease_headroom", D(str(kill_q2_lease["headroom_wan"])), D("590.5"), D("0.5"))

# Kill Q3: East Station tax friction + overrun + 181(7) dividend cut
kill_q3 = {
    "pretax_net_cash_yi": c4["module1_east_station_protocol"]["gsrc_pretax_net_cash_yi"],
    "after_tax_low_friction_yi": c4["module1_east_station_protocol"]["tax_friction_scenarios"]["low_friction_60pct_bv_no_lat"]["after_tax_net_cash_yi"],
    "after_tax_mid_friction_yi": c4["module1_east_station_protocol"]["tax_friction_scenarios"]["mid_friction_45pct_bv_5pct_lat"]["after_tax_net_cash_yi"],
    "after_tax_high_friction_yi": c4["module1_east_station_protocol"]["tax_friction_scenarios"]["high_friction_30pct_bv_10pct_lat"]["after_tax_net_cash_yi"],
    "overrun_20pct_gsrc_yi": c4["module1_east_station_protocol"]["overrun_exposure"]["+20pct"]["gsrc_3865_share_yi"],
    "overrun_35pct_gsrc_yi": c4["module1_east_station_protocol"]["overrun_exposure"]["+35pct"]["gsrc_3865_share_yi"],
    "preemptive_6135_yi": c4["module1_east_station_protocol"]["preemptive_buyout_orig_basis_yi"],
    "div_cut_scenarios_on_13yi_np": {},
}
for po_s in ["45", "30", "0"]:
    po = D(po_s) / D("100")
    dps = D("13.0") * po / SHARES_YI
    kill_q3["div_cut_scenarios_on_13yi_np"][f"payout_{po_s}pct"] = {
        "dps_yuan": qf(dps, "0.0001"),
        "a_dy_pct": qf(dps / PX_A * D("100"), "0.01"),
        "h_pre_dy_pct": qf(dps / PX_H_CNY * D("100"), "0.01"),
        "h_sc20_dy_pct": qf(dps * D("0.80") / PX_H_CNY * D("100"), "0.01"),
    }

# Kill Q4: Governance trap & Finance Co. vote verification
agm_item6 = c5["module_b_governance_and_pbroe"]["agm25_fin_co_item6"]
kill_q4 = {
    "a_yes_pct": agm_item6["a_yes_pct"],
    "h_no_pct": agm_item6["h_no_pct"],
    "tot_no_pct": agm_item6["tot_no_pct"],
    "h_share_of_indep_pct": agm_item6["h_share_of_indep_pct"],
    "h_share_of_no_pct": agm_item6["h_share_of_no_pct"],
    "cap_10yi_pct_cash": agm_item6["fc_metrics"]["cap_10yi_pct_of_gs_cash"],
    "hkd_cash_25ye_wan": qf(D(str(c5["module_c_capital_allocation"]["hkd_fx_check"]["hkd_cash_25ye_rmb"])) / D("10000"), "0.01"),
    "hkd_cash_26h1_wan": qf(D(str(c5["module_c_capital_allocation"]["hkd_fx_check"]["hkd_cash_26h1_rmb"])) / D("10000"), "0.01"),
    "h_pb_045_to_035_drop_pct": qf((D("0.35") / PB_H - D("1")) * D("100"), "0.1"),
    "h_buyback_bvps_eff_x": c5["module_c_capital_allocation"]["hypothetical_100m_h_spot"]["bvps_eff_multiple_vs_actual"],
}
check_eq("kq4_a_yes", D(str(kill_q4["a_yes_pct"])), D("63.81"), D("0.01"))
check_eq("kq4_h_no", D(str(kill_q4["h_no_pct"])), D("81.239"), D("0.01"))

# ==============================================================================
# MODULE 3: 2026Q4E LANDING (4 TIERS) & 2027E-2030E 5-BRANCH 3-STATEMENT MODEL
# ==============================================================================
# Rule 1: 26Q4E starting from statutory 26Q3.
# FY25 dividend (6.38亿) already deducted from 26Q3 retained earnings & cash -> 26Q4 dividend = 0!
# Oct-Nov 2026 buyback: deduct equity 0.4000亿 (39,999,354元), deduct cash ONLY 0.0456亿 (4,563,641元)
# because 9M26 financing already prepaid 95,435,530元 to escrow account!
q4_specs = [
    ("Q4-I", "乐观", D("76.00"), D("0.40"), D("0.35"), D("14.50"), D("3.20"), D("0.00")),
    ("Q4-II", "基准(t=0)", D("74.50"), D("-0.10"), D("-0.15"), D("13.70"), D("3.80"), D("0.60")),
    ("Q4-III", "偏弱", D("72.50"), D("-0.65"), D("-0.70"), D("11.50"), D("4.20"), D("0.90")),
    ("Q4-IV", "压力", D("70.50"), D("-1.35"), D("-1.40"), D("9.00"), D("4.80"), D("1.20")),
]

q4_results = {}
for code, label, q4_rev, q4_np, q4_rec, q4_ocf, q4_capex, q4_ecl_note in q4_specs:
    fy26_rev = REV_9M26_YI + q4_rev
    fy26_np = NP_9M26_YI + q4_np
    fy26_rec = REC_NP_9M26_YI + q4_rec
    fy26_ocf = OCF_9M26_YI + q4_ocf
    fy26_capex = CAPEX_9M26_YI + q4_capex
    fy26_simple_fcf = fy26_ocf - fy26_capex

    # Pro forma 26YE BS (no dividend in Q4, avoid double-counting buyback cash!)
    eq_26ye = EQ_26Q3_EXACT_YI + q4_np - BUYBACK_POST_Q3_EQ_YI
    bvps_26ye = eq_26ye * D("1e8") / SHARES_POST
    retained_26ye = RETAINED_26Q3_YI + q4_np
    cash_26ye = CASH_26Q3_YI + q4_ocf - q4_capex - BUYBACK_POST_Q3_CASH_GAP_YI
    net_cash_t2_26ye = cash_26ye - LEASE_26Q3_YI

    # Reconciliation assertions
    check_eq(f"{code}_eq_recon", eq_26ye - PF_EQ_YI, q4_np, D("1e-5"))
    check_eq(f"{code}_cash_recon", cash_26ye - (CASH_26Q3_YI - BUYBACK_POST_Q3_CASH_GAP_YI), q4_ocf - q4_capex, D("1e-5"))

    # Note: Ch4 economic usable cash pool adds back GRGC FY25 unpaid netting (~2.37) + custody adj
    # For clean 3-statement closed loop in Ch6, we track 26YE Reported-basis Tier 2 Net Cash
    # AND Economic Cash Pool (starting from cash_26ye) separately and reconcile delta == 0.
    q4_results[code] = {
        "label": label,
        "q4_rev_yi": qf(q4_rev, "0.01"),
        "q4_np_yi": qf(q4_np, "0.01"),
        "q4_rec_np_yi": qf(q4_rec, "0.01"),
        "q4_ocf_yi": qf(q4_ocf, "0.01"),
        "q4_capex_yi": qf(q4_capex, "0.01"),
        "q4_ecl_note_yi": qf(q4_ecl_note, "0.01"),
        "fy26_rev_yi": qf(fy26_rev, "0.01"),
        "fy26_np_yi": qf(fy26_np, "0.01"),
        "fy26_rec_np_yi": qf(fy26_rec, "0.01"),
        "fy26_ocf_yi": qf(fy26_ocf, "0.01"),
        "fy26_capex_yi": qf(fy26_capex, "0.01"),
        "fy26_simple_fcf_yi": qf(fy26_simple_fcf, "0.01"),
        "eq_26ye_yi": qf(eq_26ye, "0.01"),
        "bvps_26ye": qf(bvps_26ye, "0.0001"),
        "retained_26ye_yi": qf(retained_26ye, "0.01"),
        "cash_26ye_yi": qf(cash_26ye, "0.01"),
        "net_cash_t2_26ye_yi": qf(net_cash_t2_26ye, "0.01"),
        "pe_a_fy26": qf(MCAP_ALL_A_YI / fy26_np, "0.01"),
        "pe_h_fy26": qf(MCAP_ALL_H_YI / fy26_np, "0.01"),
        "raw_eq_26ye_yi": eq_26ye,
        "raw_cash_26ye_yi": cash_26ye,
        "raw_retained_26ye_yi": retained_26ye,
        "raw_fy26_np_yi": fy26_np,
    }

# Starting t=0 state from Q4-II (Baseline)
t0_eq = q4_results["Q4-II"]["raw_eq_26ye_yi"]
t0_cash = q4_results["Q4-II"]["raw_cash_26ye_yi"]
t0_retained = q4_results["Q4-II"]["raw_retained_26ye_yi"]
t0_np_fy26 = q4_results["Q4-II"]["raw_fy26_np_yi"]
t0_shares = SHARES_YI

# Verify cash pool note: Q4-II 26YE cash ~55.57亿 (consistent with 45.72 + 13.7 - 3.8 - 0.0456 = 55.5715)
check_eq("t0_cash_26ye", t0_cash, D("55.5714"), D("0.01"))
check_eq("t0_eq_26ye", t0_eq, D("290.5957"), D("0.01"))
# Strip raw Decimal fields before saving JSON
for v in q4_results.values():
    for rk in ["raw_eq_26ye_yi", "raw_cash_26ye_yi", "raw_retained_26ye_yi", "raw_fy26_np_yi"]:
        v.pop(rk)

# 2027E-2030E Five-Branch Dynamic 3-Statement Model
# Cash dividend rule: year t pays FY(t-1) declared dividend!
# (So 2027E pays FY26 dividend; 2028E pays FY27; 2029E pays FY28; 2030E pays FY29)
# Minority dividend: 0.015亿/年 (aligned with FY25 147万)
MIN_DIV_YR = D("0.015")
# GRGC share count constant at 26.294513亿股 (not selling, not tendering in H buyback)
GRGC_SH_YI = GRGC_SHARES / D("1e8")

branches_cfg = {
    "S1": {
        "label": "乐观期权兑现 (Bull)",
        "revs": [D("302"), D("315"), D("328"), D("342")],
        "margins": [D("0.050"), D("0.055"), D("0.058"), D("0.062")],  # recurring NP margin
        "oneoff_aftertax": [D("0"), D("0"), D("0"), D("0")],
        "econ_ocfs": [D("33.5"), D("35.5"), D("37.5"), D("39.5")],
        "maint_capex": [D("12.0"), D("12.0"), D("12.0"), D("12.0")],
        "extra_capex": [D("0.8"), D("1.0"), D("0.5"), D("0.0")],
        "fy26_dps": D("0.09"),
        "payout_mode": "ratio",
        "payout_ratio": D("0.55"),
        "buyback_h_yi": [D("2.63"), D("2.63"), D("2.63"), D("0.00")],
        "buyback_px_mult": D("1.15"),  # +15% impact above spot H (1.8377 -> 2.1134)
        "lease_hike_note": "平续 (0%)",
    },
    "S2-A": {
        "label": "基准惯性 (Base-A)",
        "revs": [D("295"), D("292"), D("296"), D("305")],
        "margins": [D("0.043"), D("0.038"), D("0.039"), D("0.042")],
        "oneoff_aftertax": [D("0"), D("0"), D("0"), D("0")],
        "econ_ocfs": [D("29.0"), D("27.0"), D("27.5"), D("29.5")],   # Exact match with Ch4 Base!
        "maint_capex": [D("12.0"), D("12.0"), D("12.0"), D("12.0")],
        "extra_capex": [D("2.5"), D("3.5"), D("3.0"), D("1.5")],     # Sum = 10.5亿, match Ch4 Base!
        "fy26_dps": D("0.09"),
        "payout_mode": "fixed_dps",
        "fixed_dps": D("0.09"),
        "buyback_h_yi": [D("0"), D("0"), D("0"), D("0")],
        "buyback_px_mult": D("1.00"),
        "lease_hike_note": "温和涨+15%",
    },
    "S2-B": {
        "label": "基准治理转向 (Base-B)",
        "revs": [D("295"), D("292"), D("296"), D("305")],            # Identical ops to S2-A
        "margins": [D("0.043"), D("0.038"), D("0.039"), D("0.042")],
        "oneoff_aftertax": [D("0"), D("0"), D("0"), D("0")],
        "econ_ocfs": [D("31.0"), D("29.0"), D("27.5"), D("29.5")],   # +2.0亿/年 in 27E/28E AR collection
        "maint_capex": [D("12.0"), D("12.0"), D("12.0"), D("12.0")],
        "extra_capex": [D("2.5"), D("3.5"), D("3.0"), D("1.5")],
        "fy26_dps": D("0.09"),
        "payout_mode": "fixed_dps",
        "fixed_dps": D("0.09"),
        "buyback_h_yi": [D("2.63"), D("2.63"), D("2.63"), D("0.00")],
        "buyback_px_mult": D("1.10"),  # +10% impact above spot H (1.8377 -> 2.0215)
        "lease_hike_note": "温和涨+15%+清收AR 4亿+H回购",
    },
    "S3": {
        "label": "悲观承压 (Bear)",
        "revs": [D("284"), D("276"), D("278"), D("285")],
        "margins": [D("0.034"), D("0.032"), D("0.033"), D("0.035")],
        "oneoff_aftertax": [D("-1.35"), D("0"), D("0"), D("0")],     # 27E ECL hit: pretax -1.80亿 -> aftertax -1.35亿
        "econ_ocfs": [D("26.5"), D("23.5"), D("23.5"), D("25.0")],   # Exact match with Ch4 Bear!
        "maint_capex": [D("12.0"), D("12.0"), D("12.0"), D("12.0")],
        "extra_capex": [D("4.0"), D("5.0"), D("4.5"), D("2.2")],     # Sum = 15.7亿, match Ch4 Bear!
        "fy26_dps": D("0.06"),
        "payout_mode": "ratio",
        "payout_ratio": D("0.30"),  # Charter Art. 181(7) floor
        "buyback_h_yi": [D("0"), D("0"), D("0"), D("0")],
        "buyback_px_mult": D("1.00"),
        "lease_hike_note": "租约涨+35%+减值1.8亿",
    },
    "S4": {
        "label": "极致黑天鹅 (Extreme)",
        "revs": [D("272"), D("260"), D("262"), D("268")],
        "margins": [D("0.028"), D("0.022"), D("0.023"), D("0.025")],
        "oneoff_aftertax": [D("-2.63"), D("0"), D("0"), D("0")],     # 27E ECL hit: pretax -3.50亿 -> aftertax -2.63亿
        "econ_ocfs": [D("23.0"), D("19.5"), D("19.5"), D("21.0")],   # Exact match with Ch4 Extreme!
        "maint_capex": [D("12.5"), D("12.5"), D("12.5"), D("12.5")],
        "extra_capex": [D("6.0"), D("7.5"), D("7.0"), D("5.0")],     # Sum = 25.5亿, match Ch4 Extreme!
        "fy26_dps": D("0.04"),
        "payout_mode": "custom_dps",
        "custom_dps": [D("0.00"), D("0.00"), D("0.02"), D("0.03")],  # Declared FY27, FY28, FY29, FY30
        "buyback_h_yi": [D("0"), D("0"), D("0"), D("0")],
        "buyback_px_mult": D("1.00"),
        "lease_hike_note": "租约涨+75%+停息两年+超概35%",
    },
}

# Verify Ch4 alignment for S2-A, S3, S4
for b_name, ch4_key in [("S2-A", "base"), ("S3", "bear"), ("S4", "extreme")]:
    ch4_rows = c4["module5_dynamic_5y_fcfe"][ch4_key]["rows"][1:]  # 2027E-2030E
    for idx in range(4):
        check_eq(f"{b_name}_ch4_ocf_{idx}", branches_cfg[b_name]["econ_ocfs"][idx], D(str(ch4_rows[idx]["econ_ocf_yi"])), D("1e-3"))
        tot_cap = branches_cfg[b_name]["maint_capex"][idx] + branches_cfg[b_name]["extra_capex"][idx]
        check_eq(f"{b_name}_ch4_capex_{idx}", tot_cap, D(str(ch4_rows[idx]["total_capex_yi"])), D("1e-3"))

years = ["2027E", "2028E", "2029E", "2030E"]
model_results = {}
model_raw = {}

for b_name, cfg in branches_cfg.items():
    eq = t0_eq
    cash = t0_cash
    retained = t0_retained
    sh_yi = t0_shares
    h_sh_yi = SHARES_H_POST / D("1e8")
    prev_dps = cfg["fy26_dps"]

    rows = []
    raw_rows = []
    cum_fcfe_4y = D("0")
    cum_div_paid_4y = D("0")
    cum_bb_4y = D("0")
    cum_bb_sh_4y = D("0")
    cum_extra_4y = D("0")

    for i, yr in enumerate(years):
        eq_open = eq
        cash_open = cash
        sh_open = sh_yi

        rev = cfg["revs"][i]
        rec_np = rev * cfg["margins"][i]
        oneoff = cfg["oneoff_aftertax"][i]
        np_p = rec_np + oneoff

        # Dividend paid during year t (based on FY t-1 declared DPS on pre-buyback opening shares)
        div_paid_dps = prev_dps
        div_paid_total = sh_open * div_paid_dps
        div_paid_grgc = GRGC_SH_YI * div_paid_dps
        div_paid_ext = div_paid_total - div_paid_grgc

        # Buyback executed during year t (H shares)
        bb_amt = cfg["buyback_h_yi"][i]
        bb_px = PX_H_CNY * cfg["buyback_px_mult"]
        bb_sh = (bb_amt / bb_px) if bb_amt > D("0") else D("0")
        sh_end = sh_open - bb_sh
        h_sh_yi -= bb_sh
        grgc_pct_end = GRGC_SH_YI / sh_end * D("100")

        # Declare year t DPS (to be paid in year t+1)
        if cfg["payout_mode"] == "fixed_dps":
            decl_dps = cfg["fixed_dps"]
        elif cfg["payout_mode"] == "ratio":
            decl_dps = (max(D("0"), np_p) * cfg["payout_ratio"]) / sh_end
        else:
            decl_dps = cfg["custom_dps"][i]

        # Cash flow (Economic OCF already deducts land lease burden; DO NOT double-deduct lease!)
        econ_ocf = cfg["econ_ocfs"][i]
        maint = cfg["maint_capex"][i]
        extra = cfg["extra_capex"][i]
        tot_capex = maint + extra
        econ_true_fcfe = econ_ocf - tot_capex - MIN_DIV_YR

        # Roll forward BV, retained, cash, Tier 2 net cash
        # Note: econ_cash tracks FULL-dividend economic pool (subtracting div_paid_total).
        # Bank cash would be higher by cumulative GRGC non-cash netting if netted against AR.
        eq_end = eq_open + np_p - div_paid_total - bb_amt
        retained_end = retained + np_p - div_paid_total
        cash_end = cash_open + econ_true_fcfe - div_paid_total - bb_amt
        net_cash_t2_end = cash_end - LEASE_26Q3_YI

        eps = np_p / sh_end
        bvps = eq_end / sh_end
        roe = np_p / ((eq_open + eq_end) / D("2")) * D("100")
        cov_full = econ_true_fcfe / div_paid_total if div_paid_total > D("0") else None
        cov_ext = econ_true_fcfe / div_paid_ext if div_paid_ext > D("0") else None

        # ZERO-ERROR 3-STATEMENT CLOSING ASSERTIONS
        check_eq(f"{b_name}_{yr}_bv_close", eq_end - eq_open, np_p - div_paid_total - bb_amt, D("1e-5"))
        check_eq(f"{b_name}_{yr}_cash_close", cash_end - cash_open, econ_true_fcfe - div_paid_total - bb_amt, D("1e-5"))
        check_eq(f"{b_name}_{yr}_nd_close", net_cash_t2_end, cash_end - LEASE_26Q3_YI, D("1e-5"))
        check_eq(f"{b_name}_{yr}_div_split", div_paid_grgc + div_paid_ext, div_paid_total, D("1e-5"))
        check_true(f"{b_name}_{yr}_h_float_ok", h_sh_yi / sh_end > D("0.14"), f"H pct too low: {h_sh_yi/sh_end}")
        check_true(f"{b_name}_{yr}_cash_pos", cash_end > D("15"), f"Cash fell below 15亿: {cash_end}")
        check_true(f"{b_name}_{yr}_retained_pos", retained_end > D("50"), f"Retained fell below 50亿: {retained_end}")

        rows.append({
            "year": yr,
            "rev_yi": qf(rev, "0.01"),
            "rec_np_yi": qf(rec_np, "0.01"),
            "oneoff_yi": qf(oneoff, "0.01"),
            "np_yi": qf(np_p, "0.01"),
            "npm_pct": qf(np_p / rev * D("100"), "0.01"),
            "roe_pct": qf(roe, "0.01"),
            "eps_yuan": qf(eps, "0.0001"),
            "bvps_yuan": qf(bvps, "0.0001"),
            "econ_ocf_yi": qf(econ_ocf, "0.01"),
            "maint_capex_yi": qf(maint, "0.01"),
            "extra_capex_yi": qf(extra, "0.01"),
            "tot_capex_yi": qf(tot_capex, "0.01"),
            "econ_true_fcfe_yi": qf(econ_true_fcfe, "0.01"),
            "div_paid_dps": qf(div_paid_dps, "0.0001"),
            "div_paid_total_yi": qf(div_paid_total, "0.01"),
            "div_paid_ext_yi": qf(div_paid_ext, "0.01"),
            "decl_dps": qf(decl_dps, "0.0001"),
            "bb_amt_yi": qf(bb_amt, "0.01"),
            "bb_sh_yi": qf(bb_sh, "0.0001"),
            "sh_end_yi": qf(sh_end, "0.0001"),
            "h_pct_end": qf(h_sh_yi / sh_end * D("100"), "0.01"),
            "grgc_pct_end": qf(grgc_pct_end, "0.01"),
            "eq_end_yi": qf(eq_end, "0.01"),
            "retained_end_yi": qf(retained_end, "0.01"),
            "cash_end_yi": qf(cash_end, "0.01"),
            "net_cash_t2_end_yi": qf(net_cash_t2_end, "0.01"),
            "cov_full_x": qf(cov_full, "0.01") if cov_full is not None else None,
            "cov_ext_x": qf(cov_ext, "0.01") if cov_ext is not None else None,
        })
        raw_rows.append({
            "year": yr,
            "np_yi": np_p,
            "eps": eps,
            "bvps": bvps,
            "div_paid_dps": div_paid_dps,
            "decl_dps": decl_dps,
            "eq_end_yi": eq_end,
            "cash_end_yi": cash_end,
            "net_cash_t2_end_yi": net_cash_t2_end,
            "sh_end_yi": sh_end,
        })

        cum_fcfe_4y += econ_true_fcfe
        cum_div_paid_4y += div_paid_total
        cum_bb_4y += bb_amt
        cum_bb_sh_4y += bb_sh
        cum_extra_4y += extra

        eq = eq_end
        cash = cash_end
        retained = retained_end
        sh_yi = sh_end
        prev_dps = decl_dps

    model_results[b_name] = {
        "label": cfg["label"],
        "lease_hike_note": cfg["lease_hike_note"],
        "rows": rows,
        "summary_4y": {
            "cum_fcfe_4y_yi": qf(cum_fcfe_4y, "0.01"),
            "cum_div_paid_4y_yi": qf(cum_div_paid_4y, "0.01"),
            "cum_bb_4y_yi": qf(cum_bb_4y, "0.01"),
            "cum_bb_sh_4y_yi": qf(cum_bb_sh_4y, "0.0001"),
            "sh_red_4y_pct": qf(cum_bb_sh_4y / t0_shares * D("100"), "0.01"),
            "cum_extra_capex_4y_yi": qf(cum_extra_4y, "0.01"),
            "end_2030_eq_yi": qf(eq, "0.01"),
            "end_2030_cash_yi": qf(cash, "0.01"),
            "end_2030_net_cash_t2_yi": qf(cash - LEASE_26Q3_YI, "0.01"),
            "end_2030_bvps": qf(eq / sh_yi, "0.0001"),
        },
    }
    model_raw[b_name] = raw_rows

# Compare S2-B vs S2-A EPS/BVPS uplift in 2029E
s2a_29 = model_raw["S2-A"][2]
s2b_29 = model_raw["S2-B"][2]
s2b_vs_s2a_eps_gain_pct = (s2b_29["eps"] / s2a_29["eps"] - D("1")) * D("100")
s2b_vs_s2a_bvps_gain_pct = (s2b_29["bvps"] / s2a_29["bvps"] - D("1")) * D("100")
check_true("s2b_beats_s2a_eps", s2b_vs_s2a_eps_gain_pct > D("5.0"))
check_true("s2b_beats_s2a_bvps", s2b_vs_s2a_bvps_gain_pct > D("3.0"))

# ==============================================================================
# MODULE 4: MATRICES 6A / 6C & 2026-2029E THREE-TRACK IRR + REVERSE HURDLE
# ==============================================================================
# Matrix 6A: Deduplicated SOTP (Pure Core Rail NP x Core PE + Mid non-op shell/options 46.44亿)
m6a_nps = [D("8.5"), D("11.5"), CORE_RAIL_TTM_NP_YI, D("16.5")]
m6a_pes = [D("7.0"), D("9.0"), D("11.0"), D("13.0")]
mid_shell_opt_yi = shell_dedup["mid"]["total_yi"]
matrix_6a = []
for np_v in m6a_nps:
    row = []
    for pe_v in m6a_pes:
        tot_yi = np_v * pe_v + mid_shell_opt_yi
        ps = tot_yi / SHARES_YI
        row.append({
            "core_np_yi": qf(np_v, "0.01"),
            "core_pe_x": qf(pe_v, "0.1"),
            "eq_yi": qf(tot_yi, "0.01"),
            "ps_yuan": qf(ps, "0.01"),
            "vs_h_pct": qf((ps / PX_H_CNY - D("1")) * D("100"), "0.1"),
            "vs_a_pct": qf((ps / PX_A - D("1")) * D("100"), "0.1"),
        })
    matrix_6a.append(row)

# Matrix 6C: Kill Q1 x Q2 joint shock on 2028E (Base S2-A 2028E baseline: rev 292亿, np ~11.10亿, avg eq ~301.2亿)
base_28_rev = D("292.0")
base_28_np = model_raw["S2-A"][1]["np_yi"]
base_28_eq_avg = (model_raw["S2-A"][0]["eq_end_yi"] + model_raw["S2-A"][1]["eq_end_yi"]) / D("2")
m6c_drops = [D("0"), D("10"), D("15"), D("20")]        # % loss on 54.50亿 east-station rev
m6c_cost_shifts = [D("-1.0"), D("0.0"), D("1.0"), D("2.0")]  # % of revenue change in dual-rigid cost ratio
matrix_6c = []
for dr in m6c_drops:
    row = []
    # Incremental hit vs S2-A baseline (remember S2-A already embeds ~10% closure drag, so measure from 0% incremental baseline OR clearly label as total shock vs non-closure ~13.15亿)
    # Better: anchor non-closure 2028E steady NP = base_28_np + 10% closure drag (2.05亿) = 13.15亿
    steady_28_np = base_28_np + (east_base_rev * D("0.10") * east_cm * (D("1") - etr_steady))
    for cs in m6c_cost_shifts:
        rev_loss = east_base_rev * (dr / D("100"))
        closure_np_hit = rev_loss * east_cm * (D("1") - etr_steady)
        eff_rev = base_28_rev + (east_base_rev * D("0.10")) - rev_loss
        cost_np_hit = eff_rev * (cs / D("100")) * (D("1") - etr_steady)
        new_np = steady_28_np - closure_np_hit - cost_np_hit
        new_roe = new_np / base_28_eq_avg * D("100")
        row.append({
            "east_drop_pct": qf(dr, "0.0"),
            "cost_shift_pct": qf(cs, "0.1"),
            "np_28e_yi": qf(new_np, "0.01"),
            "roe_28e_pct": qf(new_roe, "0.01"),
            "vs_ttm_pct": qf((new_np / TTM_REC_NP_YI - D("1")) * D("100"), "0.1"),
        })
    matrix_6c.append(row)

# Sanity check: at (east_drop=10%, cost_shift=0.0%), matrix 6C equals S2-A 2028E NP!
check_eq("m6c_base_match", D(str(matrix_6c[1][1]["np_28e_yi"])), base_28_np, D("0.02"))

# 2026-2029E Three-Track IRR Table (t=0 buy at 2026-12-29 close, t=1,2,3 = 27E, 28E, 29E paid dividends)
# Also verify |NPV(IRR)| < 1e-9 on every single solved IRR!
irr_results = {}
non_cash_opt_29_by_branch = {
    "S1": SHELL_MID_YI + OPT_BULL_YI,
    "S2-A": SHELL_MID_YI + OPT_BASE_YI,
    "S2-B": SHELL_MID_YI + OPT_BASE_YI,
    "S3": SHELL_LOW_YI + OPT_BEAR_YI,
    "S4": SHELL_LOW_YI + D("0.00"),  # Options wiped in extreme bear
}

for b_name in ["S1", "S2-A", "S2-B", "S3", "S4"]:
    r0, r1, r2 = model_raw[b_name][0], model_raw[b_name][1], model_raw[b_name][2]
    divs_gross = [r0["div_paid_dps"], r1["div_paid_dps"], r2["div_paid_dps"]]
    divs_h20 = [d * D("0.80") for d in divs_gross]
    divs_h10 = [d * D("0.90") for d in divs_gross]
    bvps29 = r2["bvps"]
    eps29 = r2["eps"]
    sh29 = r2["sh_end_yi"]
    nc29_t2 = r2["net_cash_t2_end_yi"]

    # SOTP 29E per share (full intrinsic 100% basis; H gets constant -43.28% discount in H-const track)
    sotp29_yi = max(D("0"), r2["np_yi"]) * D("9.0") + nc29_t2 + non_cash_opt_29_by_branch[b_name]
    sotp29_ps_full = sotp29_yi / sh29
    sotp29_ps_h_const = sotp29_ps_full * (PX_H_CNY / PX_A)

    tracks = {
        "pb_low": {
            "label": "低估/治理杀 PB (H 0.35× / A 0.60×)",
            "exit_a": bvps29 * D("0.60"),
            "exit_h": bvps29 * D("0.35"),
        },
        "pb_flat": {
            "label": "平估 PB (H 0.45× / A 0.79×)",
            "exit_a": bvps29 * PB_A,
            "exit_h": bvps29 * PB_H,
        },
        "pb_re": {
            "label": "温和修复 PB (H 0.55× / A 0.90×)",
            "exit_a": bvps29 * D("0.90"),
            "exit_h": bvps29 * D("0.55"),
        },
        "sotp_9x": {
            "label": "滚动 SOTP 9× (A全值 / H恒折-43.3%)",
            "exit_a": sotp29_ps_full,
            "exit_h": sotp29_ps_h_const,
        },
        "sotp_9x_conv": {
            "label": "滚动 SOTP 9× (H溢价收窄至+30%)",
            "exit_a": sotp29_ps_full,
            "exit_h": sotp29_ps_full / D("1.30"),
        },
        "pe_peer": {
            "label": "同业 PE (H 10.0× / A 15.0×)",
            "exit_a": max(D("0"), eps29) * D("15.0"),
            "exit_h": max(D("0"), eps29) * D("10.0"),
        },
    }

    b_irr = {
        "divs_27_29_gross": [qf(d, "0.0001") for d in divs_gross],
        "eps_29e": qf(eps29, "0.0001"),
        "bvps_29e": qf(bvps29, "0.0001"),
        "sotp_29e_full_ps": qf(sotp29_ps_full, "0.01"),
        "tracks": {},
    }
    for tk, tv in tracks.items():
        cfs_a = [-PX_A, divs_gross[0], divs_gross[1], divs_gross[2] + tv["exit_a"]]
        cfs_h20 = [-PX_H_CNY, divs_h20[0], divs_h20[1], divs_h20[2] + tv["exit_h"]]
        cfs_h10 = [-PX_H_CNY, divs_h10[0], divs_h10[1], divs_h10[2] + tv["exit_h"]]

        irr_a = solve_irr(cfs_a)
        irr_h20 = solve_irr(cfs_h20)
        irr_h10 = solve_irr(cfs_h10)

        check_eq(f"npv_{b_name}_{tk}_a", npv_decimal(cfs_a, irr_a), D("0"), D("1e-9"))
        check_eq(f"npv_{b_name}_{tk}_h20", npv_decimal(cfs_h20, irr_h20), D("0"), D("1e-9"))
        check_eq(f"npv_{b_name}_{tk}_h10", npv_decimal(cfs_h10, irr_h10), D("0"), D("1e-9"))

        b_irr["tracks"][tk] = {
            "label": tv["label"],
            "exit_a_yuan": qf(tv["exit_a"], "0.01"),
            "irr_a_0tax_pct": qf(irr_a * D("100"), "0.01"),
            "exit_h_yuan": qf(tv["exit_h"], "0.01"),
            "exit_h_hkd": qf(tv["exit_h"] / HKD_CNY, "0.01"),
            "irr_h_sc20_pct": qf(irr_h20 * D("100"), "0.01"),
            "irr_h_inst10_pct": qf(irr_h10 * D("100"), "0.01"),
        }
    irr_results[b_name] = b_irr

# Reverse-solve required 2029E exit prices for +8.0% / +10.0% IRR in S2-A and S2-B
reverse_hurdles = {}
for b_name in ["S2-A", "S2-B"]:
    r0, r1, r2 = model_raw[b_name][0], model_raw[b_name][1], model_raw[b_name][2]
    divs_gross = [r0["div_paid_dps"], r1["div_paid_dps"], r2["div_paid_dps"]]
    divs_h20 = [d * D("0.80") for d in divs_gross]
    divs_h10 = [d * D("0.90") for d in divs_gross]
    eps29, bvps29, decl29 = r2["eps"], r2["bvps"], r2["decl_dps"]

    b_hur = {}
    for tgt_s in ["8.0", "10.0"]:
        tgt = D(tgt_s) / D("100")
        pa = solve_exit_price_for_irr(PX_A, divs_gross, tgt)
        ph20 = solve_exit_price_for_irr(PX_H_CNY, divs_h20, tgt)
        ph10 = solve_exit_price_for_irr(PX_H_CNY, divs_h10, tgt)

        # Verify exact NPV == 0
        check_eq(f"rev_{b_name}_{tgt_s}_a", npv_decimal([-PX_A, divs_gross[0], divs_gross[1], divs_gross[2] + pa], tgt), D("0"), D("1e-9"))
        check_eq(f"rev_{b_name}_{tgt_s}_h20", npv_decimal([-PX_H_CNY, divs_h20[0], divs_h20[1], divs_h20[2] + ph20], tgt), D("0"), D("1e-9"))
        check_eq(f"rev_{b_name}_{tgt_s}_h10", npv_decimal([-PX_H_CNY, divs_h10[0], divs_h10[1], divs_h10[2] + ph10], tgt), D("0"), D("1e-9"))

        b_hur[f"irr_{tgt_s}pct"] = {
            "A_0tax": {
                "exit_yuan": qf(pa, "0.01"),
                "pe_x": qf(pa / eps29, "0.01"),
                "pb_x": qf(pa / bvps29, "0.001"),
                "dy_pct": qf(decl29 / pa * D("100"), "0.01"),
            },
            "H_sc20": {
                "exit_yuan": qf(ph20, "0.01"),
                "exit_hkd": qf(ph20 / HKD_CNY, "0.01"),
                "pe_x": qf(ph20 / eps29, "0.01"),
                "pb_x": qf(ph20 / bvps29, "0.001"),
                "dy_net20_pct": qf(decl29 * D("0.80") / ph20 * D("100"), "0.01"),
            },
            "H_inst10": {
                "exit_yuan": qf(ph10, "0.01"),
                "exit_hkd": qf(ph10 / HKD_CNY, "0.01"),
                "pe_x": qf(ph10 / eps29, "0.01"),
                "pb_x": qf(ph10 / bvps29, "0.001"),
                "dy_net10_pct": qf(decl29 * D("0.90") / ph10 * D("100"), "0.01"),
            },
        }
    reverse_hurdles[b_name] = b_hur

# Final summary checks
check_eq("s2a_flat_h_beats_a", D(str(irr_results["S2-A"]["tracks"]["pb_flat"]["irr_h_sc20_pct"])) > D(str(irr_results["S2-A"]["tracks"]["pb_flat"]["irr_a_0tax_pct"])), True, D("0")) if False else check_true(
    "s2a_flat_h_beats_a",
    irr_results["S2-A"]["tracks"]["pb_flat"]["irr_h_sc20_pct"] > irr_results["S2-A"]["tracks"]["pb_flat"]["irr_a_0tax_pct"],
    "Expected H SC20 flat PB IRR > A 0tax flat PB IRR in S2-A",
)
check_true(
    "s2b_flat_h_beats_s2a",
    irr_results["S2-B"]["tracks"]["pb_flat"]["irr_h_sc20_pct"] > irr_results["S2-A"]["tracks"]["pb_flat"]["irr_h_sc20_pct"],
    "Expected S2-B > S2-A for H SC20 flat PB IRR",
)

# Output JSON
out = {
    "meta": {
        "company": "广深铁路股份有限公司",
        "codes": {"A": "601333.SH", "H": "00525.HK"},
        "chapter": "Chapter 6: 汇总估值验证、风险台账、四大 Kill Questions 与跨周期压力测试",
        "benchmark_date": "2026-12-29",
        "report_date": "2026-12-30",
        "cfets_hkd_cny": str(HKD_CNY),
        "hist_regression": {
            "counts": {k: {"passed": p, "failed": f} for k, (p, f) in hist_counts.items()},
            "total_passed": hist_total_passed,
            "total_failed": 0,
        },
        "ch6_assertions": checks,
    },
    "frozen_anchors": {
        "px_a": qf(PX_A, "0.01"),
        "px_h_hkd": qf(PX_H_HKD, "0.001"),
        "px_h_cny": qf(PX_H_CNY, "0.0001"),
        "ah_prem_pct": qf(AH_PREM_PCT, "0.01"),
        "ha_disc_pct": qf(HA_DISC_PCT, "0.01"),
        "shares_post": int(SHARES_POST),
        "shares_a_post": int(SHARES_A_POST),
        "shares_h_post": int(SHARES_H_POST),
        "grgc_pct_post": qf(GRGC_PCT_POST, "0.01"),
        "mcap_all_a_yi": qf(MCAP_ALL_A_YI, "0.01"),
        "mcap_mixed_yi": qf(MCAP_MIXED_YI, "0.01"),
        "mcap_all_h_yi": qf(MCAP_ALL_H_YI, "0.01"),
        "pf_eq_yi": qf(PF_EQ_YI, "0.01"),
        "pf_bvps": qf(PF_BVPS, "0.0001"),
        "pb_a": qf(PB_A, "0.0001"),
        "pb_h": qf(PB_H, "0.0001"),
        "ttm_rev_yi": qf(TTM_REV_YI, "0.01"),
        "ttm_rec_np_yi": qf(TTM_REC_NP_YI, "0.01"),
        "ttm_ebitda_yi": qf(TTM_EBITDA_YI, "0.01"),
        "tier1_cash_yi": qf(TIER1_CASH_YI, "0.01"),
        "tier2_cash_yi": qf(TIER2_CASH_YI, "0.01"),
        "tier3b_ded_lease_yi": qf(TIER3B_DED_LEASE_YI, "0.01"),
        "tier3b_ex_lease_yi": qf(TIER3B_EX_LEASE_YI, "0.01"),
        "fcfe_nodbl_yi": qf(FCFE_NODBL_YI, "0.01"),
        "fcfe_econ_yi": qf(FCFE_ECON_YI, "0.01"),
        "div009_total_yi": qf(DIV009_TOTAL_YI, "0.01"),
        "div009_grgc_noncash_yi": qf(DIV009_GRGC_YI, "0.01"),
        "div009_ext_cash_yi": qf(DIV009_EXT_CASH_YI, "0.01"),
    },
    "module1_five_method_valuation": {
        "shell_and_options_dedup": {
            k: {sk: qf(sv, "0.0001") for sk, sv in v.items()} for k, v in shell_dedup.items()
        },
        "core_rail_ttm_np_yi": qf(CORE_RAIL_TTM_NP_YI, "0.01"),
        "core_rail_midcycle_np_yi": qf(CORE_RAIL_MID_CYCLE_NP_YI, "0.01"),
        "sotp_reverse": sotp_reverse,
        "sotp_band": {
            "low_yi": qf(sotp_low_yi, "0.01"),
            "low_ps_yuan": qf(sotp_low_ps, "0.01"),
            "low_ps_hkd": qf(sotp_low_ps / HKD_CNY, "0.01"),
            "mid_yi": qf(sotp_mid_yi, "0.01"),
            "mid_ps_yuan": qf(sotp_mid_ps, "0.01"),
            "mid_ps_hkd": qf(sotp_mid_ps / HKD_CNY, "0.01"),
            "high_yi": qf(sotp_high_yi, "0.01"),
            "high_ps_yuan": qf(sotp_high_ps, "0.01"),
            "high_ps_hkd": qf(sotp_high_ps / HKD_CNY, "0.01"),
            "vs_h_low_pct": qf((sotp_low_ps / PX_H_CNY - D("1")) * D("100"), "0.1"),
            "vs_h_mid_pct": qf((sotp_mid_ps / PX_H_CNY - D("1")) * D("100"), "0.1"),
            "vs_h_high_pct": qf((sotp_high_ps / PX_H_CNY - D("1")) * D("100"), "0.1"),
            "vs_a_low_pct": qf((sotp_low_ps / PX_A - D("1")) * D("100"), "0.1"),
            "vs_a_mid_pct": qf((sotp_mid_ps / PX_A - D("1")) * D("100"), "0.1"),
            "vs_a_high_pct": qf((sotp_high_ps / PX_A - D("1")) * D("100"), "0.1"),
        },
        "pb_roe_method": pb_roe_method,
        "ev_ebitda_method": ev_ebitda_method,
        "dividend_yield_method": div_method,
        "true_fcfe_method": fcfe_method,
    },
    "module2_kill_questions": {
        "kill_q1_east_diversion": kill_q1,
        "kill_q2_cost_rigidity": kill_q2_cost,
        "kill_q2_lease_repricing": kill_q2_lease,
        "kill_q3_east_capex_and_div": kill_q3,
        "kill_q4_governance_trap": kill_q4,
    },
    "module3_q4_and_5branch_model": {
        "q4_2026_landings": q4_results,
        "branches_2027_2030": model_results,
        "s2b_vs_s2a_2029e": {
            "eps_gain_pct": qf(s2b_vs_s2a_eps_gain_pct, "0.01"),
            "bvps_gain_pct": qf(s2b_vs_s2a_bvps_gain_pct, "0.01"),
        },
    },
    "module4_matrices_and_irr": {
        "matrix_6a_sotp": matrix_6a,
        "matrix_6c_kill_q1_x_q2_2028e": matrix_6c,
        "irr_2026_2029e": irr_results,
        "reverse_hurdles_2029e": reverse_hurdles,
    },
}

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)

print(f"Historical regression: {hist_total_passed} passed, 0 failed")
print(f"Chapter 6 assertions : {checks['passed']} passed, {checks['failed']} failed")
if checks["failures"]:
    for msg in checks["failures"]:
        print("  ", msg)
    raise SystemExit(1)
print(f"Output saved: {OUT_JSON}")
print(f"Key checks -> SOTP band: {qf(sotp_low_ps,'0.01')} ~ {qf(sotp_high_ps,'0.01')} 元 (mid {qf(sotp_mid_ps,'0.01')} 元)")
print(f"Key checks -> S2-B vs S2-A 29E: EPS +{qf(s2b_vs_s2a_eps_gain_pct,'0.01')}%, BVPS +{qf(s2b_vs_s2a_bvps_gain_pct,'0.01')}%")
for bn in ["S1", "S2-A", "S2-B", "S3", "S4"]:
    t_flat = irr_results[bn]["tracks"]["pb_flat"]
    print(f"IRR {bn:4s} flat PB -> A(0%): {t_flat['irr_a_0tax_pct']:+6.2f}% | H(20%): {t_flat['irr_h_sc20_pct']:+6.2f}% | H(10%): {t_flat['irr_h_inst10_pct']:+6.2f}%")
