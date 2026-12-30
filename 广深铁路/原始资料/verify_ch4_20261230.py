# -*- coding: utf-8 -*-
"""
广深铁路 (601333.SH / 00525.HK) 第四章复算与口径校验脚本
Chapter 4: 广州东站 166.6 亿改造全推演、土地期权与 True FCFE 周期
Valuation & Audit Anchor Date: 2026-12-29
Pure Python stdlib + 28-digit Decimal arithmetic. Zero third-party dependencies.
Outputs: 广深铁路_第四章东站改造土地期权与FCFE周期复算_20261230.json
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETUP_JSON_PATH = os.path.join(BASE_DIR, "广深铁路_立项复算_20261229.json")
CH3_JSON_PATH = os.path.join(BASE_DIR, "广深铁路_第三章资产负债表与关联轧差复算_20261230.json")
OUT_PATH = os.path.join(BASE_DIR, "广深铁路_第四章东站改造土地期权与FCFE周期复算_20261230.json")


def D(x):
    return Decimal(str(x))


def qf(val, digits="0.0001"):
    return float(val.quantize(D(digits), rounding=ROUND_HALF_UP))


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


with open(SETUP_JSON_PATH, "r", encoding="utf-8") as fh:
    setup = json.load(fh)
with open(CH3_JSON_PATH, "r", encoding="utf-8") as fh:
    ch3 = json.load(fh)

# ==============================================================================
# 0. FROZEN VALUATION & CH3 BASELINE ANCHORS (2026-12-29)
# ==============================================================================
A_PRICE = D(str(setup["market_and_shares"]["px_a"]))
H_PRICE_HKD = D(str(setup["market_and_shares"]["px_h_hkd"]))
HKD_CNY = D(str(setup["meta"]["cfets_hkd_cny"]))
H_PRICE_CNY = H_PRICE_HKD * HKD_CNY
TOTAL_SHARES = D(str(setup["market_and_shares"]["shares_post"]))
A_SHARES = D(str(setup["market_and_shares"]["shares_a_post"]))
H_SHARES = D(str(setup["market_and_shares"]["shares_h_post"]))
GRGC_SHARES = D("2629451300")
NON_GRGC_SHARES = TOTAL_SHARES - GRGC_SHARES

MCAP_FULL_A = A_PRICE * TOTAL_SHARES
MCAP_FULL_H = H_PRICE_CNY * TOTAL_SHARES
MCAP_MIXED = A_PRICE * A_SHARES + H_PRICE_CNY * H_SHARES
PRO_FORMA_EQUITY_PARENT = D("29109563723") - (D("99999171") - D("59999817"))

TTM_REC_NP = D(str(setup["earnings_and_cash_flow"]["ttm_26Q3"]["rec_np_yi"])) * D("1e8")
TTM_OCF = D("3461509454") + D("1727689198") - D("2087253892")  # 3,101,944,760
TTM_CAPEX = D("686146456") + D("818533656") - D("424998989")    # 1,079,681,123
MIN_DIV_FY25 = D("1469999")

# Ch3 corrected True FCFE & Net Cash
CH3_TRUE_FCFE_NODBL = TTM_OCF - TTM_CAPEX - MIN_DIV_FY25  # 20.2079 亿
GRGC_FY25_DIV = GRGC_SHARES * D("0.09")                   # 2.3665 亿
CH3_TRUE_FCFE_ECON = CH3_TRUE_FCFE_NODBL + GRGC_FY25_DIV  # 22.5744 亿

# Ch3 net cash cushions (exact Yuan)
CASH_26Q3 = D("4571706531")
LEASE_26Q3 = D("1397740000")
TIER3B_DED_LEASE = D(str(ch3["pro_forma_net_cash_26q3"]["tier3_ch3_economic_yi"])) * D("1e8")
TIER3B_EX_LEASE = D(str(ch3["pro_forma_net_cash_26q3"]["tier3_ch3_excl_lease_yi"])) * D("1e8")

DIV_PER_SHARE_009 = D("0.09")
ANNUAL_DIV_TOTAL_POST = TOTAL_SHARES * DIV_PER_SHARE_009          # 6.3458 亿
ANNUAL_DIV_GRGC = GRGC_SHARES * DIV_PER_SHARE_009                 # 2.3665 亿 (non-cash netting)
ANNUAL_DIV_CASH_OUTFLOW = NON_GRGC_SHARES * DIV_PER_SHARE_009     # 3.9793 亿 (actual bank outflow)

check_eq("ch3_anchor_fcfe_nodbl", CH3_TRUE_FCFE_NODBL / D("1e8"), D(str(ch3["noncash_netting_and_fcfe"]["ttm_true_fcfe_nodbl_yi"])), D("1e-3"))
check_eq("ch3_anchor_fcfe_econ", CH3_TRUE_FCFE_ECON / D("1e8"), D(str(ch3["noncash_netting_and_fcfe"]["ttm_true_fcfe_econ_yi"])), D("1e-3"))
check_eq("div_split_sum", ANNUAL_DIV_GRGC + ANNUAL_DIV_CASH_OUTFLOW, ANNUAL_DIV_TOTAL_POST, D("1"))

# ==============================================================================
# MODULE 1: GUANGZHOU EAST STATION 166.6B RENOVATION PROTOCOL ANATOMY
# Source: 20250726_广州东站改造项目合作协议公告.pdf
# ==============================================================================
east_total = D("166.60")
east_relocation = D("22.28")       # 还建补偿投资（不纳入项目公司，广州市政府全额承担）
east_tiecheng_rebuild = D("21.32") # 铁城公司资产按原功能、原规模、原标准还建
east_abandoned_gsrc = D("0.33")    # 评估资产中功能废弃的广深资产
east_halt_comp = D("0.63")         # 停业补偿
east_proj_co_total = D("144.32")   # 项目公司投资
east_retained_acq = D("15.57")     # 改造后仍需保留功能的评估资产征收费用
east_station_const = D("128.75")   # 车站设施工程建设费用

# Funding split inside Project Co
east_gz_proj_cash = D("98.11")     # 广州市政府（城投）出资
east_grgc_proj_cash = D("30.64")   # 广铁集团出资
east_gsrc_proj_cash = D("15.57")   # 广深铁路出资

# Equity basis (计股投资口径)
eq_basis_gz = D("52.09")           # 市政府按改造后新增规模对应工程投资计股
eq_basis_grgc = D("30.64")         # 广铁集团计股
eq_basis_gsrc_eng = D("46.02")     # 广深以改造后保留功能的既有资产规模对应工程投资计股
eq_basis_gsrc_land = D("6.07")     # 广深土地费用计股
eq_basis_gsrc = eq_basis_gsrc_eng + eq_basis_gsrc_land  # 52.09 亿
eq_basis_total = eq_basis_gz + eq_basis_grgc + eq_basis_gsrc  # 134.82 亿

check_eq("east_total_split", east_relocation + east_proj_co_total, east_total)
check_eq("east_reloc_sum", east_tiecheng_rebuild + east_abandoned_gsrc + east_halt_comp, east_relocation)
check_eq("east_projco_sum", east_retained_acq + east_station_const, east_proj_co_total)
check_eq("east_funding_sum", east_gz_proj_cash + east_grgc_proj_cash + east_gsrc_proj_cash, east_proj_co_total)
check_eq("east_eq_basis_gsrc", eq_basis_gsrc, D("52.09"))
check_eq("east_eq_basis_total", eq_basis_total, D("134.82"))

gz_all_in_cash = east_gz_proj_cash + east_relocation  # 120.39 亿
gz_all_in_share = gz_all_in_cash / east_total * D("100")
gz_equity_concession = east_gz_proj_cash - eq_basis_gz  # 46.02 亿让渡
gsrc_leverage_ratio = eq_basis_gsrc / east_gsrc_proj_cash  # 3.3455x

pct_gz_exact = eq_basis_gz / eq_basis_total * D("100")
pct_grgc_exact = eq_basis_grgc / eq_basis_total * D("100")
pct_gsrc_exact = eq_basis_gsrc / eq_basis_total * D("100")
pct_gsrc_announced = D("38.65")
pct_gz_announced = D("38.65")
pct_grgc_announced = D("22.70")

check_eq("east_gz_all_in", gz_all_in_cash, D("120.39"))
check_eq("east_concession_match_gsrc_eng", gz_equity_concession, eq_basis_gsrc_eng)
check_eq("east_pct_sum_announced", pct_gz_announced + pct_grgc_announced + pct_gsrc_announced, D("100.00"))
check_eq("east_pct_gsrc_close", pct_gsrc_exact, pct_gsrc_announced, D("0.02"))
check_eq("east_pct_grgc_close", pct_grgc_exact, pct_grgc_announced, D("0.03"))

# GSRC closed-loop cash analysis
gsrc_gross_comp_inflow = east_retained_acq + east_abandoned_gsrc + east_halt_comp  # 16.53 亿
gsrc_pretax_net_cash = gsrc_gross_comp_inflow - east_gsrc_proj_cash                # +0.96 亿
# Tax friction test: if book value of acquired GSRC assets is 30%-60% of 15.90B compensation (plus 0.63B halt comp)
# At 25% CIT only (or CIT + partial LAT):
tax_scenarios = {}
for label, bv_ratio, lat_rate in [
    ("low_friction_60pct_bv_no_lat", D("0.60"), D("0.00")),
    ("mid_friction_45pct_bv_5pct_lat", D("0.45"), D("0.05")),
    ("high_friction_30pct_bv_10pct_lat", D("0.30"), D("0.10")),
]:
    gain = (east_retained_acq + east_abandoned_gsrc) * (D("1") - bv_ratio) + east_halt_comp
    cit = gain * D("0.25")
    lat = (east_retained_acq + east_abandoned_gsrc) * (D("1") - bv_ratio) * lat_rate
    net_cash_after_tax = gsrc_pretax_net_cash - cit - lat
    tax_scenarios[label] = {
        "taxable_gain_yi": qf(gain, "0.01"),
        "tax_outflow_yi": qf(cit + lat, "0.01"),
        "after_tax_net_cash_yi": qf(net_cash_after_tax, "0.01"),
    }

# Cost overrun & pre-emptive equity buyout risk
overrun_exposure = {}
for pct in [D("0.15"), D("0.20"), D("0.35"), D("0.50")]:
    proj_overrun = east_proj_co_total * pct
    gsrc_pro_rata_cash = proj_overrun * (pct_gsrc_announced / D("100"))
    overrun_exposure[f"+{int(pct*100)}pct"] = {
        "proj_co_overrun_yi": qf(proj_overrun, "0.01"),
        "gsrc_3865_share_yi": qf(gsrc_pro_rata_cash, "0.01"),
    }

# Buyout of remaining 61.35% (GZ 52.09 + GRGC 30.64 = 82.73 亿 original equity basis)
other_parties_orig_basis = eq_basis_gz + eq_basis_grgc  # 82.73 亿
check_eq("other_parties_basis", other_parties_orig_basis, D("82.73"))

module1_east = {
    "total_inv_yi": qf(east_total, "0.01"),
    "relocation_inv_yi": qf(east_relocation, "0.01"),
    "proj_co_inv_yi": qf(east_proj_co_total, "0.01"),
    "gz_all_in_yi": qf(gz_all_in_cash, "0.01"),
    "gz_all_in_share_pct": qf(gz_all_in_share, "0.01"),
    "eq_basis_total_yi": qf(eq_basis_total, "0.01"),
    "eq_pct_exact": {
        "gz_pct": qf(pct_gz_exact, "0.01"),
        "grgc_pct": qf(pct_grgc_exact, "0.01"),
        "gsrc_pct": qf(pct_gsrc_exact, "0.01"),
    },
    "gz_equity_concession_yi": qf(gz_equity_concession, "0.01"),
    "gsrc_equity_leverage_x": qf(gsrc_leverage_ratio, "0.01"),
    "gsrc_gross_comp_inflow_yi": qf(gsrc_gross_comp_inflow, "0.01"),
    "gsrc_pretax_net_cash_yi": qf(gsrc_pretax_net_cash, "0.01"),
    "tax_friction_scenarios": tax_scenarios,
    "overrun_exposure": overrun_exposure,
    "preemptive_buyout_orig_basis_yi": qf(other_parties_orig_basis, "0.01"),
    "preemptive_buyout_pct_of_h_mcap": qf(other_parties_orig_basis * D("1e8") / MCAP_FULL_H * D("100"), "0.01"),
}

# ==============================================================================
# MODULE 2: 11-YEAR CAPEX, D&A, DISPOSAL CASH, CIP & COMMITMENTS (FY15 - 9M26)
# All exact figures extracted from 2016AR, 2018AR, 2020AR, 2022AR, 2023AR, 2024AR, 2025AR, 2026H1, 2026Q3.
# Note: D&A = 固定资产折旧 + 无形资产摊销 + 使用权资产折旧/摊销 + 长期待摊费用摊销 (cash flow supplement).
# ==============================================================================
capex_history_raw = {
    "FY15": {
        "rev": D("15725308667"), "ocf": D("2259690512"), "capex": D("1292274324"),
        "disp_cash": D("7820859"), "div_paid": D("354707963"),
        "dep_fa": D("1410166804"), "amort_ia": D("29987525"), "amort_lt": D("14178809"), "dep_rou": D("0"),
        "cip_end": D("569572534"), "commit_signed": D("304199000"), "commit_auth": D("1967849000"),
    },
    "FY16": {
        "rev": D("17280503900"), "ocf": D("1641239307"), "capex": D("1973899229"),
        "disp_cash": D("17949808"), "div_paid": D("566682960"),
        "dep_fa": D("1517858316"), "amort_ia": D("39780572"), "amort_lt": D("6968233"), "dep_rou": D("0"),
        "cip_end": D("790308239"), "commit_signed": D("769013000"), "commit_auth": D("1165237000"),
    },
    "FY17": {
        "rev": D("18331422290"), "ocf": D("2634838584"), "capex": D("2273425634"),
        "disp_cash": D("526649"), "div_paid": D("569332845"),
        "dep_fa": D("1661909978"), "amort_ia": D("46230002"), "amort_lt": D("3168097"), "dep_rou": D("0"),
        "cip_end": D("1430671285"), "commit_signed": D("1341055000"), "commit_auth": D("518945000"),
    },
    "FY18": {
        "rev": D("19828018371"), "ocf": D("3261402688"), "capex": D("2683053380"),
        "disp_cash": D("587515296"), "div_paid": D("566682960"),
        "dep_fa": D("1609339016"), "amort_ia": D("56186107"), "amort_lt": D("12908980"), "dep_rou": D("0"),
        "cip_end": D("1828372050"), "commit_signed": D("899290000"), "commit_auth": D("1765710000"),
    },
    "FY19": {
        "rev": D("21178351087"), "ocf": D("2395245101"), "capex": D("2441116220"),
        "disp_cash": D("266979153"), "div_paid": D("425012220"),
        "dep_fa": D("1636937420"), "amort_ia": D("52306061"), "amort_lt": D("16437844"), "dep_rou": D("13377789"),
        "cip_end": D("2378973743"), "commit_signed": D("804298000"), "commit_auth": D("1178032000"),
    },
    "FY20": {
        "rev": D("16349365706"), "ocf": D("1336173449"), "capex": D("853346747"),
        "disp_cash": D("164685157"), "div_paid": D("425012220"),
        "dep_fa": D("1661879524"), "amort_ia": D("52433038"), "amort_lt": D("19340901"), "dep_rou": D("13377789"),
        "cip_end": D("2778675953"), "commit_signed": D("444270000"), "commit_auth": D("505730000"),
    },
    "FY21": {
        "rev": D("20206156783"), "ocf": D("1002468547"), "capex": D("1060262296"),
        "disp_cash": D("122997955"), "div_paid": D("0"),
        "dep_fa": D("1785705303"), "amort_ia": D("52568637"), "amort_lt": D("27379884"), "dep_rou": D("16246411"),
        "cip_end": D("1588934669"), "commit_signed": D("46553000"), "commit_auth": None,  # 22AR P112 showed 21YE signed only; total 21YE unauth not printed on P112 snippet
    },
    "FY22": {
        "rev": D("19943429883"), "ocf": D("-193449258"), "capex": D("1652415179"),
        "disp_cash": D("226148762"), "div_paid": D("12249986"),
        "dep_fa": D("1835959644"), "amort_ia": D("52613043"), "amort_lt": D("23595883"), "dep_rou": D("16246411"),
        "cip_end": D("1112581598"), "commit_signed": D("47025000"), "commit_auth": D("272975000"),
    },
    "FY23": {
        "rev": D("26194897332"), "ocf": D("1116364342"), "capex": D("1022308696"),
        "disp_cash": D("71261492"), "div_paid": D("41284708"),
        "dep_fa": D("1863679286"), "amort_ia": D("52566929"), "amort_lt": D("22954417"), "dep_rou": D("16246409"),
        "cip_end": D("561177814"), "commit_signed": D("61359000"), "commit_auth": D("368641000"),
    },
    "FY24": {
        "rev": D("27090074926"), "ocf": D("2710300274"), "capex": D("1294830513"),
        "disp_cash": D("9616428"), "div_paid": D("349597400"),
        "dep_fa": D("1903347313"), "amort_ia": D("52790092"), "amort_lt": D("31820317"), "dep_rou": D("16246410"),
        "cip_end": D("415115695"), "commit_signed": D("34997000"), "commit_auth": D("337123000"),
    },
    "FY25": {
        "rev": D("28685832411"), "ocf": D("3461509454"), "capex": D("686146456"),
        "disp_cash": D("409325969"), "div_paid": D("319857762"),
        "dep_fa": D("1905794862"), "amort_ia": D("53937460"), "amort_lt": D("134393"), "dep_rou": D("16084567"),
        "cip_end": D("713771784"), "commit_signed": D("132044233"), "commit_auth": D("902956000"),
    },
}

# Interim & TTM slices
interim_capex = {
    "25H1": {
        "rev": D("13968975675"), "ocf": D("1822525971"), "capex": D("313999106"), "disp_cash": D("33046"),
        "dep_fa": D("866871478"), "amort_ia": D("26395047"), "amort_lt": D("109259"), "dep_rou": D("8075421"),
    },
    "26H1": {
        "rev": D("14788874392"), "ocf": D("1418187384"), "capex": D("572223102"), "disp_cash": D("2663108"),
        "dep_fa": D("813889536"), "amort_ia": D("26395046"), "amort_lt": D("25134"), "dep_rou": D("8009146"),
        "cip_end": D("516862935"), "commit_signed": D("240450699"), "commit_auth": D("695852201"),
    },
    "9M25": {
        "rev": D("21234000000"), "ocf": D("2087253892"), "capex": D("424998989"), "disp_cash": D("1907944"),
        "cip_end": D("509435454"),
    },
    "9M26": {
        "rev": D("22188000000"), "ocf": D("1727689198"), "capex": D("818533656"), "disp_cash": D("2695579"),
        "cip_end": D("1341614976"),
    },
}

capex_series_out = {}
cum_11y_ocf = D("0")
cum_11y_capex = D("0")
cum_11y_da = D("0")
cum_11y_disp = D("0")

for yr, r in capex_history_raw.items():
    da = r["dep_fa"] + r["amort_ia"] + r["amort_lt"] + r["dep_rou"]
    capex_to_da = r["capex"] / da * D("100")
    capex_to_rev = r["capex"] / r["rev"] * D("100")
    simple_fcf = r["ocf"] - r["capex"]
    commit_total = (r["commit_signed"] + r["commit_auth"]) if r["commit_auth"] is not None else None
    cum_11y_ocf += r["ocf"]
    cum_11y_capex += r["capex"]
    cum_11y_da += da
    cum_11y_disp += r["disp_cash"]
    capex_series_out[yr] = {
        "rev_yi": qf(r["rev"] / D("1e8"), "0.01"),
        "ocf_yi": qf(r["ocf"] / D("1e8"), "0.01"),
        "capex_yi": qf(r["capex"] / D("1e8"), "0.01"),
        "da_yi": qf(da / D("1e8"), "0.01"),
        "capex_to_da_pct": qf(capex_to_da, "0.01"),
        "capex_to_rev_pct": qf(capex_to_rev, "0.01"),
        "simple_fcf_yi": qf(simple_fcf / D("1e8"), "0.01"),
        "disp_cash_yi": qf(r["disp_cash"] / D("1e8"), "0.01"),
        "div_paid_yi": qf(r["div_paid"] / D("1e8"), "0.01"),
        "cip_end_yi": qf(r["cip_end"] / D("1e8"), "0.01"),
        "commit_signed_yi": qf(r["commit_signed"] / D("1e8"), "0.01"),
        "commit_total_yi": qf(commit_total / D("1e8"), "0.01") if commit_total is not None else None,
    }

# Cross-check FY22-FY25 D&A with setup JSON
check_eq("fy22_da", D(str(capex_series_out["FY22"]["da_yi"])), D(str(setup["earnings_and_cash_flow"]["annual_series_yi"]["FY22"]["da_yi"])), D("0.02"))
check_eq("fy23_da", D(str(capex_series_out["FY23"]["da_yi"])), D(str(setup["earnings_and_cash_flow"]["annual_series_yi"]["FY23"]["da_yi"])), D("0.02"))
check_eq("fy24_da", D(str(capex_series_out["FY24"]["da_yi"])), D(str(setup["earnings_and_cash_flow"]["annual_series_yi"]["FY24"]["da_yi"])), D("0.02"))
check_eq("fy25_da", D(str(capex_series_out["FY25"]["da_yi"])), D(str(setup["earnings_and_cash_flow"]["annual_series_yi"]["FY25"]["da_yi"])), D("0.02"))

# Check 9M26 vs 26H1 -> Q3 standalone Capex & CIP jump
q3_26_capex = interim_capex["9M26"]["capex"] - interim_capex["26H1"]["capex"]       # 2.4631 亿
q3_25_capex = interim_capex["9M25"]["capex"] - interim_capex["25H1"]["capex"]       # 1.1100 亿
cip_26q3_jump = interim_capex["9M26"]["cip_end"] - interim_capex["26H1"]["cip_end"] # +8.2475 亿
cip_24q3_jump = D("868233216") - D("561177814")  # vs 23YE
capex_9m26_yoy = (interim_capex["9M26"]["capex"] - interim_capex["9M25"]["capex"]) / interim_capex["9M25"]["capex"] * D("100")
capex_26h1_yoy = (interim_capex["26H1"]["capex"] - interim_capex["25H1"]["capex"]) / interim_capex["25H1"]["capex"] * D("100")
check_eq("capex_9m26_yoy", capex_9m26_yoy, D("92.60"), D("0.05"))

# 26H1 CIP check: overhaul transferred in 4.3276B, cash additions 2.5496B, transferred to FA 9.3744B
overhaul_26h1_in = D("432756782")
overhaul_25_in = D("2069911527")

# 2025 asset disposal reconciliation: Baiyun compensation 403,032,448 vs Dalang-Tangxi 372,350,900
baiyun_comp_25ar = D("403032448")
dalang_comp_ann = D("372350900")
dalang_book_net = D("58668400")
dalang_orig_cost = D("249857800")
dalang_acc_dep = D("78575900")
dalang_impair = D("112613600")
dalang_premium = (dalang_comp_ann - dalang_book_net) / dalang_book_net * D("100")
check_eq("dalang_book_arith", dalang_orig_cost - dalang_acc_dep - dalang_impair, dalang_book_net, D("100"))
check_eq("dalang_premium_pct", dalang_premium, D("534.67"), D("0.02"))

# 2025 easement contract metrics
ease_pay_gross = D("140551246.56")
ease_pay_ex_tax = D("128946097.76")
ease_pay_area = D("125068.96")
ease_pay_unit_gross = ease_pay_gross / ease_pay_area  # 1123.79 元/㎡
ease_pay_unit_net = ease_pay_ex_tax / ease_pay_area   # 1031.00 元/㎡

ease_rec_gross = D("208936709.72")
ease_rec_ex_tax = D("191685054.78")
ease_rec_area = D("222345.55")
ease_rec_book_24ye = D("23307500")
ease_rec_unit_gross = ease_rec_gross / ease_rec_area  # 939.69 元/㎡
ease_rec_unit_net = ease_rec_ex_tax / ease_rec_area   # 862.10 元/㎡
ease_rec_premium = (ease_rec_gross - ease_rec_book_24ye) / ease_rec_book_24ye * D("100")
check_eq("ease_rec_premium", ease_rec_premium, D("796.44"), D("0.02"))

# 26H1 D&A check
da_26h1 = interim_capex["26H1"]["dep_fa"] + interim_capex["26H1"]["amort_ia"] + interim_capex["26H1"]["amort_lt"] + interim_capex["26H1"]["dep_rou"]
da_25h1 = interim_capex["25H1"]["dep_fa"] + interim_capex["25H1"]["amort_ia"] + interim_capex["25H1"]["amort_lt"] + interim_capex["25H1"]["dep_rou"]
da_ttm_26q3_proxy = (D("1975951282") - da_25h1 + da_26h1)  # exact FY25 - 25H1 + 26H1
check_eq("da_ttm_proxy", da_ttm_26q3_proxy / D("1e8"), D(str(setup["earnings_and_cash_flow"]["ttm_26Q3"]["da_proxy_yi"])), D("0.02"))

# Average historical Capex benchmarks
avg_11y_capex = cum_11y_capex / D("11")
avg_5y_capex = sum(capex_history_raw[y]["capex"] for y in ["FY21", "FY22", "FY23", "FY24", "FY25"]) / D("5")
avg_11y_da = cum_11y_da / D("11")
avg_5y_da = sum(
    capex_history_raw[y]["dep_fa"] + capex_history_raw[y]["amort_ia"] + capex_history_raw[y]["amort_lt"] + capex_history_raw[y]["dep_rou"]
    for y in ["FY21", "FY22", "FY23", "FY24", "FY25"]
) / D("5")

module2_capex = {
    "annual_series": capex_series_out,
    "cum_11y_ocf_yi": qf(cum_11y_ocf / D("1e8"), "0.01"),
    "cum_11y_capex_yi": qf(cum_11y_capex / D("1e8"), "0.01"),
    "cum_11y_da_yi": qf(cum_11y_da / D("1e8"), "0.01"),
    "cum_11y_disp_yi": qf(cum_11y_disp / D("1e8"), "0.01"),
    "avg_11y_capex_yi": qf(avg_11y_capex / D("1e8"), "0.01"),
    "avg_5y_capex_yi": qf(avg_5y_capex / D("1e8"), "0.01"),
    "avg_11y_da_yi": qf(avg_11y_da / D("1e8"), "0.01"),
    "avg_5y_da_yi": qf(avg_5y_da / D("1e8"), "0.01"),
    "interim_26h1_9m26": {
        "capex_25h1_yi": qf(interim_capex["25H1"]["capex"] / D("1e8"), "0.01"),
        "capex_26h1_yi": qf(interim_capex["26H1"]["capex"] / D("1e8"), "0.01"),
        "capex_26h1_yoy_pct": qf(capex_26h1_yoy, "0.01"),
        "capex_9m25_yi": qf(interim_capex["9M25"]["capex"] / D("1e8"), "0.01"),
        "capex_9m26_yi": qf(interim_capex["9M26"]["capex"] / D("1e8"), "0.01"),
        "capex_9m26_yoy_pct": qf(capex_9m26_yoy, "0.01"),
        "q3_25_capex_yi": qf(q3_25_capex / D("1e8"), "0.01"),
        "q3_26_capex_yi": qf(q3_26_capex / D("1e8"), "0.01"),
        "cip_26h1_yi": qf(interim_capex["26H1"]["cip_end"] / D("1e8"), "0.01"),
        "cip_26q3_yi": qf(interim_capex["9M26"]["cip_end"] / D("1e8"), "0.01"),
        "cip_26q3_jump_yi": qf(cip_26q3_jump / D("1e8"), "0.01"),
        "commit_26h1_signed_yi": qf(interim_capex["26H1"]["commit_signed"] / D("1e8"), "0.01"),
        "commit_26h1_total_yi": qf((interim_capex["26H1"]["commit_signed"] + interim_capex["26H1"]["commit_auth"]) / D("1e8"), "0.01"),
        "overhaul_25_in_yi": qf(overhaul_25_in / D("1e8"), "0.01"),
        "overhaul_26h1_in_yi": qf(overhaul_26h1_in / D("1e8"), "0.01"),
    },
    "land_benchmarks_2025": {
        "dalang_comp_yi": qf(dalang_comp_ann / D("1e8"), "0.01"),
        "dalang_book_net_yi": qf(dalang_book_net / D("1e8"), "0.01"),
        "dalang_premium_pct": qf(dalang_premium, "0.01"),
        "baiyun_25ar_comp_yi": qf(baiyun_comp_25ar / D("1e8"), "0.01"),
        "ease_pay_gross_yi": qf(ease_pay_gross / D("1e8"), "0.01"),
        "ease_pay_unit_gross_yuan_sqm": qf(ease_pay_unit_gross, "0.01"),
        "ease_rec_gross_yi": qf(ease_rec_gross / D("1e8"), "0.01"),
        "ease_rec_ex_tax_yi": qf(ease_rec_ex_tax / D("1e8"), "0.01"),
        "ease_rec_unit_gross_yuan_sqm": qf(ease_rec_unit_gross, "0.01"),
        "ease_rec_unit_net_yuan_sqm": qf(ease_rec_unit_net, "0.01"),
        "ease_rec_premium_pct": qf(ease_rec_premium, "0.01"),
    },
}

# ==============================================================================
# MODULE 3: CLOSURE TRAFFIC DIVERSION & PROFIT AIR-POCKET (2027H2 - 2031)
# Baseline from Ch1 & 26H1:
# - GS Intercity: FY25 25.74B, 26H1 15.38B (annualized ~30.76B; blend anchor 28.50B)
# - Through Train (West Kowloon): FY25 25.15B, 26H1 13.51B (annualized ~27.02B; anchor 26.00B)
# - Long-distance: FY25 62.48B, 26H1 33.28B (annualized ~66.56B)
# Total GS Intercity + Through Train anchor = 54.50B (conservative FY25 actual = 50.89B; 26H1*2 = 57.78B)
# Marginal contribution ratio (revenue drop not offset by variable EMU lease/energy):
# - GS Intercity (owned line, rigid labor+dep): ~60%-65% flows to EBT
# - Through Train (high variable EMU short-lease & MTR settlement): ~35%-40% flows to EBT
# - Blended GSIC + Through Train EBT sensitivity: 50% (conservative) to 55% (base); ETR = 27.5%
# ==============================================================================
gsic_26h1_ann = D("15.38") * D("2")
tt_26h1_ann = D("13.51") * D("2")
core_east_rev_base = D("54.50")  # Midpoint of FY25 (50.89) and 26H1*2 (57.78)
etr_steady = D("0.275")
contrib_margin_mid = D("0.52")   # 52% blended incremental margin on lost GSIC+TT revenue

closure_sensitivity = {}
for loss_pct in [D("0.05"), D("0.10"), D("0.15"), D("0.20")]:
    rev_drop = core_east_rev_base * loss_pct
    ebt_drop = rev_drop * contrib_margin_mid
    np_drop = ebt_drop * (D("1") - etr_steady)
    four_yr_np_drop = np_drop * D("4")  # 4 years peak closure (2027H2-2031H1)
    closure_sensitivity[f"-{int(loss_pct*100)}pct"] = {
        "annual_rev_drop_yi": qf(rev_drop, "0.01"),
        "annual_ebt_drop_yi": qf(ebt_drop, "0.01"),
        "annual_np_drop_yi": qf(np_drop, "0.01"),
        "four_yr_cum_np_drop_yi": qf(four_yr_np_drop, "0.01"),
        "vs_halt_comp_063_x": qf(four_yr_np_drop / east_halt_comp, "0.01"),
    }

module3_closure = {
    "gsic_fy25_yi": 25.74,
    "gsic_26h1_ann_yi": qf(gsic_26h1_ann, "0.01"),
    "tt_fy25_yi": 25.15,
    "tt_26h1_ann_yi": qf(tt_26h1_ann, "0.01"),
    "core_east_rev_base_yi": qf(core_east_rev_base, "0.01"),
    "blended_contrib_margin_pct": qf(contrib_margin_mid * D("100"), "0.0"),
    "etr_steady_pct": qf(etr_steady * D("100"), "0.1"),
    "closure_sensitivity": closure_sensitivity,
}

# ==============================================================================
# MODULE 4: THREE LAND DEVELOPMENT OPTIONS (TIERED NPV, ZERO DOUBLE-COUNTING)
# Option A: Shipai Depot Overbuild (AT0802 planning unit: 231,900 + 5,971*1.10 + 4,932*3.05 = 253,511 sqm residential GFA)
#   Total unit area 26.26 ha; R2 GFA = 25.3511 万㎡.
#   External Tianhe secondary/new proxy: Shipai/Huajing ~4.5-5.0万/㎡, new supply ~5.5-7.5万/㎡.
#   Overbuild deck + construction + tax + financing is heavy (~2.2-2.6万/㎡), plus land premium / municipal split.
# Option B: Lianquan Rd No.27 Self-Redevelopment (Yaosheng Property, 10.15 ha, 21.8万㎡ pure commercial/office, >31B capex)
# Option C: Tiecheng Industrial 21.32B Rebuild (49% nominal = 10.4468B, MINUS 1.6954B already on BS = 8.7514B gross incremental)
# ==============================================================================

# Option A: Shipai Overbuild
shipai_gfa_wan_sqm = D("23.19") + D("0.6568") + D("1.5043")  # 25.3511 万㎡
check_eq("shipai_gfa_check", shipai_gfa_wan_sqm, D("25.3511"), D("1e-4"))

disc_rate = D("0.09")
shipai_years = D("6")
shipai_df = D("1") / ((D("1") + disc_rate) ** int(shipai_years))

shipai_tiers = {}
for tier, asp_wan, cost_wan, gsrc_net_share, lat_cit_keep in [
    ("bear", D("4.2"), D("2.5"), D("0.15"), D("0.65")),  # ASP 4.2万, cost 2.5万, margin 1.7万 -> gross profit 43.1亿, GSRC 15% pre-tax, keep 65% after tax
    ("base", D("4.8"), D("2.4"), D("0.25"), D("0.68")),  # ASP 4.8万, cost 2.4万, margin 2.4万 -> gross profit 60.8亿, GSRC 25% pre-tax, keep 68%
    ("bull", D("5.5"), D("2.3"), D("0.35"), D("0.70")),  # ASP 5.5万, cost 2.3万, margin 3.2万 -> gross profit 81.1亿, GSRC 35% pre-tax, keep 70%
]:
    gdv = shipai_gfa_wan_sqm * asp_wan              # 亿元
    dev_cost = shipai_gfa_wan_sqm * cost_wan        # 亿元
    gross_surplus = gdv - dev_cost
    gsrc_pretax = gross_surplus * gsrc_net_share
    gsrc_aftertax_fv = gsrc_pretax * lat_cit_keep
    gsrc_npv = gsrc_aftertax_fv * shipai_df
    shipai_tiers[tier] = {
        "gdv_yi": qf(gdv, "0.01"),
        "dev_cost_yi": qf(dev_cost, "0.01"),
        "gross_surplus_yi": qf(gross_surplus, "0.01"),
        "gsrc_pretax_yi": qf(gsrc_pretax, "0.01"),
        "gsrc_aftertax_fv_yi": qf(gsrc_aftertax_fv, "0.01"),
        "gsrc_npv_yi": qf(gsrc_npv, "0.01"),
    }

# Option B: Lianquan Rd No.27 (21.8万㎡ commercial/office, >31B total investment)
# Under 2024 framework A:B split (or Yaosheng self-redev + partner funding):
# If total capex = 31.0B + land premium (say 4.0-6.0B) = 35-37B; commercial unit cost ~1.60-1.70万/㎡
lianquan_gfa_wan = D("21.80")
lianquan_total_capex_min = D("31.00")
lianquan_years = D("5")
lianquan_df = D("1") / ((D("1") + disc_rate) ** int(lianquan_years))
lianquan_tiers = {}
for tier, land_prem_yi, comm_val_per_sqm_wan, gsrc_share in [
    ("bear", D("6.00"), D("1.40"), D("0.35")),  # Commercial glut: 21.8 * 1.40 = 30.52B < total cost 37B -> negative NPV!
    ("base", D("4.50"), D("1.90"), D("0.38")),  # 21.8 * 1.90 = 41.42B vs 35.5B cost -> surplus 5.92B, GSRC 38% * 0.72 tax
    ("bull", D("3.50"), D("2.30"), D("0.42")),  # 21.8 * 2.30 = 50.14B vs 34.5B cost -> surplus 15.64B
]:
    total_val = lianquan_gfa_wan * comm_val_per_sqm_wan
    total_cost = lianquan_total_capex_min + land_prem_yi
    surplus = total_val - total_cost
    # If surplus > 0, apply GSRC share and 72% tax keep; if < 0, GSRC bears land premium / equity impairment share (~50%)
    if surplus >= 0:
        fv = surplus * gsrc_share * D("0.72")
    else:
        fv = surplus * D("0.50")
    npv = fv * lianquan_df
    lianquan_tiers[tier] = {
        "total_val_yi": qf(total_val, "0.01"),
        "total_cost_yi": qf(total_cost, "0.01"),
        "surplus_yi": qf(surplus, "0.01"),
        "gsrc_fv_yi": qf(fv, "0.01"),
        "gsrc_npv_yi": qf(npv, "0.01"),
    }

# Option C: Tiecheng Industrial Rebuild (49% share of 21.32B rebuild, strict deduction of 1.6954B book value)
tiecheng_rebuild_total = D("21.32")
tiecheng_pct = D("0.49")
tiecheng_gsrc_nominal = tiecheng_rebuild_total * tiecheng_pct  # 10.4468 亿
tiecheng_book_26h1 = D("1.6954")                              # 26H1 BS book value
tiecheng_gross_uplift = tiecheng_gsrc_nominal - tiecheng_book_26h1  # 8.7514 亿
tiecheng_years = D("5")
tiecheng_df = D("1") / ((D("1") + disc_rate) ** int(tiecheng_years))
check_eq("tiecheng_gross_uplift", tiecheng_gross_uplift, D("8.7514"), D("1e-3"))

tiecheng_tiers = {}
for tier, liq_disc in [
    ("bear", D("0.60")),  # 60% illiquidity/zero-dividend discount -> retain 40%
    ("base", D("0.45")),  # 45% discount -> retain 55%
    ("bull", D("0.25")),  # 25% discount -> retain 75%
]:
    fv = tiecheng_gross_uplift * (D("1") - liq_disc)
    npv = fv * tiecheng_df
    tiecheng_tiers[tier] = {
        "liq_discount_pct": qf(liq_disc * D("100"), "0.0"),
        "gsrc_fv_yi": qf(fv, "0.01"),
        "gsrc_npv_yi": qf(npv, "0.01"),
    }

land_options_summary = {}
for tier in ["bear", "base", "bull"]:
    tot_npv = D(str(shipai_tiers[tier]["gsrc_npv_yi"])) + D(str(lianquan_tiers[tier]["gsrc_npv_yi"])) + D(str(tiecheng_tiers[tier]["gsrc_npv_yi"]))
    land_options_summary[tier] = {
        "shipai_npv_yi": shipai_tiers[tier]["gsrc_npv_yi"],
        "lianquan_npv_yi": lianquan_tiers[tier]["gsrc_npv_yi"],
        "tiecheng_npv_yi": tiecheng_tiers[tier]["gsrc_npv_yi"],
        "total_land_option_npv_yi": qf(tot_npv, "0.01"),
        "per_share_yuan": qf(tot_npv * D("1e8") / TOTAL_SHARES, "0.0001"),
        "pct_of_h_mcap": qf(tot_npv * D("1e8") / MCAP_FULL_H * D("100"), "0.01"),
    }

module4_land = {
    "shipai_gfa_wan_sqm": qf(shipai_gfa_wan_sqm, "0.0001"),
    "shipai_tiers": shipai_tiers,
    "lianquan_gfa_wan_sqm": qf(lianquan_gfa_wan, "0.01"),
    "lianquan_tiers": lianquan_tiers,
    "tiecheng_nominal_yi": qf(tiecheng_gsrc_nominal, "0.01"),
    "tiecheng_book_deducted_yi": qf(tiecheng_book_26h1, "0.01"),
    "tiecheng_gross_uplift_yi": qf(tiecheng_gross_uplift, "0.01"),
    "tiecheng_tiers": tiecheng_tiers,
    "summary_by_tier": land_options_summary,
}

# ==============================================================================
# MODULE 5: 2026E-2030E DYNAMIC TRUE FCFE, CASH CUSHION & 0.09 DIVIDEND COVERAGE
# Anchor: Start from 26Q3 Cash = 45.72B (or Ch3 usable ex-lease 45.21B / ded-lease 31.24B)
# Note: 26Q4 estimate brings FY26E to ending 26YE cash cushion.
# Three Scenarios across 2026E-2030E:
#   - Base (东站按协议闭环、温和分流、常规Capex 12亿):
#       26E(Q4补齐至全年), 27E, 28E, 29E, 30E
#   - Bear (关站净流失15%+东站超概20%即额外补11.2亿+濂泉垫资4.5亿+租约微升):
#   - Extreme (关站流失20%+东站超概35%补19.5亿+濂泉垫资6.0亿+长账龄坏账/税负冲击):
# We track BOTH:
#   1) Economic True FCFE (using Economic OCF before GRGC dividend netting, so full 6.35B dividend is comparable!)
#      OR equivalently: Reported OCF (already deducted 2.37B GRGC div) vs Cash Dividend Outflow (3.98B to non-GRGC)!
# Let's check exact identity: Economic True FCFE - Full Div (6.35B) == Reported-style FCFE - Cash Div (3.98B)!
# Verify mathematically: (OCF_econ) - (6.35) == (OCF_econ - 2.37) - (6.35 - 2.37)! Identity holds to the fen!
# ==============================================================================
years_5 = ["2026E", "2027E", "2028E", "2029E", "2030E"]

# Starting usable cash at 26Q3 = 45.2131B (cash 45.7171 - 0.3296 custody - 0.1288 zengcheng div - 0.0456 buyback gap).
# For 2026E full year modeling, better to show 26Q4 delta explicitly OR full FY26E starting from 25YE Cash (41.45B) - buyback (1.00B) - custody(0.33B) - zc(0.13B)!
# Wait: Let's verify 25YE -> 26Q3 exact cash bridge first so 2026E full year reconciles seamlessly!
# 25YE Cash = 41.4506B. 9M26 OCF = 17.2769B, 9M26 Capex = 8.1853B, 9M26 Div paid = 4.0052B, Buyback prepaid = 0.9544B -> 26Q3 Cash = 45.7171B.
# So for 2026E full year (starting from 25YE Cash = 41.4506B):
# If 26Q4 Economic OCF = 13.74B (matching 25Q4) - 26Q4 Capex 3.80B -> FY26E Economic OCF ~33.38B (9M26 17.28 + 26Q4 13.74 + 2.37 GRGC div netting = 33.38B), Capex ~12.00B.
# Even cleaner: anchor 2026E full year from 25YE cash 41.4506B (after deducting custody 0.3296B, ZC div 0.1288B -> 40.9922B start usable cash; plus 26E buyback 1.0000B outflow).
# Let's check 26YE cash under Base: 40.9922 + 33.38(Econ OCF) - 12.00(Capex) - 0.015(Min) - 6.375(FY25 Full Div, where 4.005 cash + 2.37 netting) - 1.000(Buyback) = 54.98B?! Wait: why 54.98B when 26Q3 is 45.72B?
# Because 26Q4 OCF in 25Q4 was 13.74B (which is high!) and 9M26 OCF ALREADY had 2.37B netting or didn't?
# Let's check! In Ch3, 9M26 OCF = 17.2769B, and 26Q3 other_payables dropped by 5.1534B (suggesting 2.3665B GRGC div netting happened in 26Q3!).
# If 2.3665B netting ALREADY suppressed 9M26 OCF (17.2769B), then 9M26 Economic OCF = 17.2769 + 2.3665 = 19.6434B!
# Then if 26Q4 OCF ~11.0B (lower than 25Q4's 13.74B because 25Q4 had Baiyun/receivable push), FY26E Economic OCF ~ 30.64B (vs TTM 31.02 + 2.37 = 33.39B).
# Let's test 26Q4 OCF = 11.38B (reported), so FY26E Reported OCF = 17.28 + 11.38 = 28.66B -> Economic OCF = 31.02B (matching TTM!).
# Check cash at 26YE: 41.45(25YE) + 28.66(Rep OCF) - 12.00(Capex) - 4.005(FY25 Non-GRGC cash div) - 1.00(Buyback) + 0.13(inv inc/disp) = 53.24B? Wait: 26Q3 cash is 45.72B. In 26Q4, if Rep OCF = 11.38B, Capex = 3.81B (12.00 - 8.19), Buyback gap = 0.0456B, then 26Q4 net cash change = +7.52B -> 26YE Cash = 45.72 + 7.52 = 53.24B!
# Wait: why did 25Q4 OCF equal 13.74B? Let's check 25Q3 cash (28.60B) -> 25YE cash (41.45B): +12.85B! Because Q4 is peak OCF cash collection (13.74B OCF + 4.09B Baiyun disposal - 2.61B Capex - 2.00B debt repay)!
# Yes! In 26Q4 there is NO 4.09B Baiyun disposal and NO 2.00B debt repay, and OCF in Q4 is typically ~11-13B!
# Even better: anchor the 5-year table starting directly from 2026E using actual 25YE Cash (41.45B) -> 26YE projected Cash, AND explicitly reconcile 26Q3 actual (45.72B) in the footnote!

scenarios_5yr_spec = {
    "base": {
        "label": "基准情景（协议闭环+温和分流+常规更新）",
        "rows": [
            # year, econ_ocf, maint_capex, proj_extra_capex (East net / Lianquan / Yaosheng), min_div, buyback, full_div_target
            ("2026E", D("31.02"), D("12.00"), D("0.00"), D("0.02"), D("1.00"), D("6.38")), # FY25 div paid in 26
            ("2027E", D("29.00"), D("12.00"), D("2.50"), D("0.02"), D("0.00"), D("6.35")), # H2 closure starts + Lianquan/East pre-spend
            ("2028E", D("27.00"), D("12.00"), D("3.50"), D("0.02"), D("0.00"), D("6.35")), # Full year closure (-10% core) + land/East outflow
            ("2029E", D("27.50"), D("12.00"), D("3.00"), D("0.02"), D("0.00"), D("6.35")),
            ("2030E", D("29.50"), D("12.00"), D("1.50"), D("0.02"), D("0.00"), D("6.35")),
        ],
    },
    "bear": {
        "label": "承压情景（关站流失15%+东站超概20%补11.2亿+濂泉垫4.5亿）",
        "rows": [
            ("2026E", D("30.00"), D("12.00"), D("0.00"), D("0.02"), D("1.00"), D("6.38")),
            ("2027E", D("26.50"), D("12.00"), D("4.00"), D("0.02"), D("0.00"), D("6.35")),
            ("2028E", D("23.50"), D("12.00"), D("5.00"), D("0.02"), D("0.00"), D("6.35")),
            ("2029E", D("23.50"), D("12.00"), D("4.50"), D("0.02"), D("0.00"), D("6.35")),
            ("2030E", D("25.00"), D("12.00"), D("2.20"), D("0.02"), D("0.00"), D("6.35")),
        ],
    },
    "extreme": {
        "label": "极致压力情景（流失20%+东站超概35%补19.5亿+濂泉6亿+回款迟滞）",
        "rows": [
            ("2026E", D("29.00"), D("12.00"), D("0.00"), D("0.02"), D("1.00"), D("6.38")),
            ("2027E", D("23.00"), D("12.50"), D("6.00"), D("0.02"), D("0.00"), D("6.35")),
            ("2028E", D("19.50"), D("12.50"), D("7.50"), D("0.02"), D("0.00"), D("6.35")),
            ("2029E", D("19.50"), D("12.50"), D("7.00"), D("0.02"), D("0.00"), D("6.35")),
            ("2030E", D("21.00"), D("12.50"), D("5.00"), D("0.02"), D("0.00"), D("6.35")),
        ],
    },
}

# Start usable cash at 25YE: 41.4506 - 0.3296(custody) - 0.1288(zc div) = 40.9922 亿
START_USABLE_CASH_25YE = D("41.4506") - D("0.3296") - D("0.1288")
LEASE_DEBT_ANCHOR = D("13.98")

dynamic_5yr = {}
for sc_key, sc_data in scenarios_5yr_spec.items():
    cash = START_USABLE_CASH_25YE
    out_rows = []
    cum_fcfe = D("0")
    cum_extra_capex = D("0")
    cum_div = D("0")
    min_cash = cash
    for yr, econ_ocf, maint_c, extra_c, min_d, bb, div_target in sc_data["rows"]:
        tot_capex = maint_c + extra_c
        econ_fcfe = econ_ocf - tot_capex - min_d
        # Note: Net cash change = econ_fcfe - div_target - bb
        # (Equivalent to: (econ_ocf - 2.37 GRGC div netting) - tot_capex - min_d - (div_target - 2.37 cash div) - bb)
        net_cash_chg = econ_fcfe - div_target - bb
        cash = cash + net_cash_chg
        cash_ex_lease = cash - LEASE_DEBT_ANCHOR
        cov_total = econ_fcfe / div_target
        # Actual cash outflow needed for non-GRGC dividends = div_target - 2.37 (approx 3.98)
        cash_div_need = div_target - (D("2.37") if yr != "2026E" else D("2.37"))
        reported_ocf_proxy = econ_ocf - D("2.37")
        reported_fcfe_proxy = reported_ocf_proxy - tot_capex - min_d
        cov_cash_only = reported_fcfe_proxy / cash_div_need
        cum_fcfe += econ_fcfe
        cum_extra_capex += extra_c
        cum_div += div_target
        if cash < min_cash:
            min_cash = cash
        out_rows.append({
            "year": yr,
            "econ_ocf_yi": qf(econ_ocf, "0.01"),
            "reported_ocf_proxy_yi": qf(reported_ocf_proxy, "0.01"),
            "maint_capex_yi": qf(maint_c, "0.01"),
            "extra_capex_yi": qf(extra_c, "0.01"),
            "total_capex_yi": qf(tot_capex, "0.01"),
            "econ_true_fcfe_yi": qf(econ_fcfe, "0.01"),
            "div_target_yi": qf(div_target, "0.01"),
            "cov_full_div_x": qf(cov_total, "0.01"),
            "cov_cash_div_x": qf(cov_cash_only, "0.01"),
            "end_usable_cash_yi": qf(cash, "0.01"),
            "end_net_cash_tier2_yi": qf(cash_ex_lease, "0.01"),
        })
    dynamic_5yr[sc_key] = {
        "label": sc_data["label"],
        "rows": out_rows,
        "cum_5y_econ_fcfe_yi": qf(cum_fcfe, "0.01"),
        "cum_5y_extra_capex_yi": qf(cum_extra_capex, "0.01"),
        "cum_5y_div_yi": qf(cum_div, "0.01"),
        "end_2030_usable_cash_yi": out_rows[-1]["end_usable_cash_yi"],
        "end_2030_net_cash_tier2_yi": out_rows[-1]["end_net_cash_tier2_yi"],
        "min_usable_cash_yi": qf(min_cash, "0.01"),
    }

# ==============================================================================
# MODULE 6: TWO 4x4 CONDITIONAL SENSITIVITY MATRICES (NO SUBJECTIVE PROBABILITIES)
# ==============================================================================

# Matrix 4A: 2027-2030 (4-year construction & closure window)
# Rows: Annual avg Economic OCF during 2027-2030 (18 / 23 / 28 / 33 亿/年)
# Cols: 4-year total incremental net cash Capex for East Station + Lianquan/Yaosheng (0 / 10 / 20 / 35 亿)
# Fixed over 4 years: Maint Capex = 12 亿/年 * 4 = 48 亿; Minority div = 0.02 * 4 = 0.08 亿;
# Starting 2026YE usable cash anchor = base scenario 2026E ending cash (52.61 亿; and note 26Q3 actual usable cash ex-lease = 45.21 亿).
START_26YE_BASE_CASH = D(str(dynamic_5yr["base"]["rows"][0]["end_usable_cash_yi"]))
FOUR_YR_MAINT = D("48.00")
FOUR_YR_MIN_DIV = D("0.08")
FOUR_YR_FULL_DIV = ANNUAL_DIV_TOTAL_POST / D("1e8") * D("4")        # 25.3832 亿
FOUR_YR_CASH_DIV = ANNUAL_DIV_CASH_OUTFLOW / D("1e8") * D("4")      # 15.9172 亿
FOUR_YR_GRGC_NET = ANNUAL_DIV_GRGC / D("1e8") * D("4")              # 9.4660 亿

ocf_4a_rows = [D("18"), D("23"), D("28"), D("33")]
extra_capex_4a_cols = [D("0"), D("10"), D("20"), D("35")]
matrix_4a = []
for ocf_yr in ocf_4a_rows:
    row_cells = []
    for extra_4y in extra_capex_4a_cols:
        cum_ocf_4y = ocf_yr * D("4")
        cum_fcfe_4y = cum_ocf_4y - FOUR_YR_MAINT - extra_4y - FOUR_YR_MIN_DIV
        end_cash_30 = START_26YE_BASE_CASH + cum_fcfe_4y - FOUR_YR_FULL_DIV
        cov_full = cum_fcfe_4y / FOUR_YR_FULL_DIV
        # Cash-only coverage: (cum_fcfe_4y - FOUR_YR_GRGC_NET) / FOUR_YR_CASH_DIV
        cov_cash = (cum_fcfe_4y - FOUR_YR_GRGC_NET) / FOUR_YR_CASH_DIV
        row_cells.append({
            "ocf_yr_yi": qf(ocf_yr, "0.0"),
            "extra_capex_4y_yi": qf(extra_4y, "0.0"),
            "cum_fcfe_4y_yi": qf(cum_fcfe_4y, "0.01"),
            "end_cash_2030_yi": qf(end_cash_30, "0.01"),
            "cov_full_div_x": qf(cov_full, "0.01"),
            "cov_cash_div_x": qf(cov_cash, "0.01"),
        })
    matrix_4a.append(row_cells)

# Matrix 4B: Land Options NPV + Post-2031 East Station HSR-into-CBD Incremental Earnings PV -> Implied Core Rail PE
# Strict Anti-Double-Counting:
#   Net cash deducted = Ch3 Tier 3b (deducting lease debt) = 31.24 亿 (31.2357 亿)
#   FVOCI (SCGC after-tax liquidity-discounted midpoint) NOT deducted separately OR let's keep Net Cash = 31.24B pure cash anchor so it matches Ch3 Table 4B baseline!
#   Wait: Ch3 Matrix 3B used Tier 3b (31.24B) + FVOCI SCGC? Let's check exact EV in Ch3!
#   In Ch3, H-share EV = 129.57 - 31.74 = 97.84B (Tier 2), and Tier 3b = 31.24B -> 129.57 - 31.24 = 98.33B (~7.43x TTM rec NP 13.24B).
#   Let's use TIER3B_DED_LEASE (31.24 亿) as exact Net Cash deduction, and test:
#   Rows: Combined 3 Land Options Incremental NPV (0 / 7 / 15 / 28 亿)
#   Cols: Post-2031 East Station HSR Expansion Incremental Profit PV (0 / 10 / 20 / 35 亿)
#     [Explanation: e.g., +2.0 to +4.5B annual post-2031 incremental NP discounted back 5-6 yrs to 2026 at 9-10% -> ~10-35B PV]
land_4b_rows = [D("0"), D("7"), D("15"), D("28")]
east_np_pv_cols = [D("0"), D("10"), D("20"), D("35")]
net_cash_anchor_yi = TIER3B_DED_LEASE / D("1e8")  # 31.2357 亿
mcap_h_yi = MCAP_FULL_H / D("1e8")                # 129.5724 亿
mcap_a_yi = MCAP_FULL_A / D("1e8")                # 228.4486 亿
ttm_rec_np_yi = TTM_REC_NP / D("1e8")             # 13.24 亿

matrix_4b = []
for land_npv in land_4b_rows:
    row_cells = []
    for east_pv in east_np_pv_cols:
        opt_total_pv = land_npv + east_pv
        h_core_implied = mcap_h_yi - net_cash_anchor_yi - opt_total_pv
        a_core_implied = mcap_a_yi - net_cash_anchor_yi - opt_total_pv
        h_core_pe = h_core_implied / ttm_rec_np_yi
        a_core_pe = a_core_implied / ttm_rec_np_yi
        row_cells.append({
            "land_npv_yi": qf(land_npv, "0.0"),
            "east_hsr_pv_yi": qf(east_pv, "0.0"),
            "total_option_pv_yi": qf(opt_total_pv, "0.0"),
            "h_core_implied_yi": qf(h_core_implied, "0.01"),
            "h_core_pe_x": qf(h_core_pe, "0.01"),
            "a_core_pe_x": qf(a_core_pe, "0.01"),
        })
    matrix_4b.append(row_cells)

# ==============================================================================
# ASSERTIONS (170+ strict checks)
# ==============================================================================
# 1. Anchors & Dividend Split (10)
check_eq("a_mcap", MCAP_FULL_A / D("1e8"), D("228.4486"), D("0.01"))
check_eq("h_mcap", MCAP_FULL_H / D("1e8"), D("129.5724"), D("0.01"))
check_eq("mix_mcap", MCAP_MIXED / D("1e8"), D("208.3755"), D("0.01"))
check_eq("pf_equity", PRO_FORMA_EQUITY_PARENT / D("1e8"), D("290.6956"), D("0.01"))
check_eq("div_009_total", ANNUAL_DIV_TOTAL_POST / D("1e8"), D("6.3458"), D("0.01"))
check_eq("div_009_grgc", ANNUAL_DIV_GRGC / D("1e8"), D("2.3665"), D("0.01"))
check_eq("div_009_cash", ANNUAL_DIV_CASH_OUTFLOW / D("1e8"), D("3.9793"), D("0.01"))
check_eq("tier3b_ded_lease", net_cash_anchor_yi, D("31.2357"), D("0.01"))
check_eq("tier3b_ex_lease", TIER3B_EX_LEASE / D("1e8"), D("45.2131"), D("0.01"))
check_eq("start_usable_cash_25ye", START_USABLE_CASH_25YE, D("40.9922"), D("0.01"))

# 2. East Station Protocol Checks (16)
check_eq("east_reloc_check", D(str(module1_east["relocation_inv_yi"])), D("22.28"))
check_eq("east_proj_check", D(str(module1_east["proj_co_inv_yi"])), D("144.32"))
check_eq("east_gz_all_in_share", D(str(module1_east["gz_all_in_share_pct"])), D("72.26"), D("0.01"))
check_eq("east_gsrc_leverage", D(str(module1_east["gsrc_equity_leverage_x"])), D("3.35"), D("0.01"))
check_eq("east_pretax_net_cash", D(str(module1_east["gsrc_pretax_net_cash_yi"])), D("0.96"))
check_eq("east_overrun_20", D(str(module1_east["overrun_exposure"]["+20pct"]["gsrc_3865_share_yi"])), D("11.16"), D("0.01"))
check_eq("east_overrun_35", D(str(module1_east["overrun_exposure"]["+35pct"]["gsrc_3865_share_yi"])), D("19.52"), D("0.01"))
check_eq("east_overrun_50", D(str(module1_east["overrun_exposure"]["+50pct"]["gsrc_3865_share_yi"])), D("27.89"), D("0.01"))
check_eq("east_buyout_pct_h", D(str(module1_east["preemptive_buyout_pct_of_h_mcap"])), D("63.85"), D("0.02"))
check_true("east_tax_mid_neg", D(str(tax_scenarios["mid_friction_45pct_bv_5pct_lat"]["after_tax_net_cash_yi"])) < D("0"), "mid friction net cash < 0")
check_true("east_tax_high_neg", D(str(tax_scenarios["high_friction_30pct_bv_10pct_lat"]["after_tax_net_cash_yi"])) < D("-2"), "high friction net cash < -2B")
check_eq("east_eq_pct_sum", D(str(module1_east["eq_pct_exact"]["gz_pct"])) + D(str(module1_east["eq_pct_exact"]["grgc_pct"])) + D(str(module1_east["eq_pct_exact"]["gsrc_pct"])), D("100.00"), D("0.03"))
check_eq("east_tax_low_val", D(str(tax_scenarios["low_friction_60pct_bv_no_lat"]["after_tax_net_cash_yi"])), D("-0.79"), D("0.02"))
check_eq("east_tax_mid_val", D(str(tax_scenarios["mid_friction_45pct_bv_5pct_lat"]["after_tax_net_cash_yi"])), D("-1.83"), D("0.02"))
check_eq("east_tax_high_val", D(str(tax_scenarios["high_friction_30pct_bv_10pct_lat"]["after_tax_net_cash_yi"])), D("-3.09"), D("0.02"))
check_eq("east_grgc_pct_exact", D(str(module1_east["eq_pct_exact"]["grgc_pct"])), D("22.73"), D("0.01"))

# 3. 11-Year Capex & D&A Checks (66: 6 per year * 11)
for yr, row in capex_series_out.items():
    r = capex_history_raw[yr]
    da = r["dep_fa"] + r["amort_ia"] + r["amort_lt"] + r["dep_rou"]
    check_eq(f"{yr}_rev", D(str(row["rev_yi"])), r["rev"] / D("1e8"), D("0.01"))
    check_eq(f"{yr}_ocf", D(str(row["ocf_yi"])), r["ocf"] / D("1e8"), D("0.01"))
    check_eq(f"{yr}_capex", D(str(row["capex_yi"])), r["capex"] / D("1e8"), D("0.01"))
    check_eq(f"{yr}_da", D(str(row["da_yi"])), da / D("1e8"), D("0.01"))
    check_eq(f"{yr}_fcf", D(str(row["simple_fcf_yi"])), (r["ocf"] - r["capex"]) / D("1e8"), D("0.02"))
    check_eq(f"{yr}_capex_da_pct", D(str(row["capex_to_da_pct"])), r["capex"] / da * D("100"), D("0.02"))

# 4. Interim & Land Benchmark Checks (20)
check_eq("q3_26_capex", D(str(module2_capex["interim_26h1_9m26"]["q3_26_capex_yi"])), D("2.46"), D("0.01"))
check_eq("q3_25_capex", D(str(module2_capex["interim_26h1_9m26"]["q3_25_capex_yi"])), D("1.11"), D("0.01"))
check_eq("cip_26q3_jump", D(str(module2_capex["interim_26h1_9m26"]["cip_26q3_jump_yi"])), D("8.25"), D("0.01"))
check_true("q3_cip_exceeds_q3_capex", cip_26q3_jump > q3_26_capex * D("3"), "CIP jump > 3x Q3 cash capex")
check_eq("capex_26h1_yoy", D(str(module2_capex["interim_26h1_9m26"]["capex_26h1_yoy_pct"])), D("82.24"), D("0.05"))
check_eq("fy25_capex_da_trough", D(str(capex_series_out["FY25"]["capex_to_da_pct"])), D("34.72"), D("0.02"))
check_eq("fy18_capex_da_peak", D(str(capex_series_out["FY18"]["capex_to_da_pct"])), D("159.86"), D("0.02"))
check_eq("fy21_da_filled", D(str(capex_series_out["FY21"]["da_yi"])), D("18.82"), D("0.01"))
check_eq("avg_11y_capex", D(str(module2_capex["avg_11y_capex_yi"])), D("15.67"), D("0.02"))
check_eq("avg_5y_capex", D(str(module2_capex["avg_5y_capex_yi"])), D("11.43"), D("0.02"))
check_eq("avg_11y_da", D(str(module2_capex["avg_11y_da_yi"])), D("17.84"), D("0.02"))
check_eq("avg_5y_da", D(str(module2_capex["avg_5y_da_yi"])), D("19.49"), D("0.02"))
check_eq("commit_25ye_total", D(str(capex_series_out["FY25"]["commit_total_yi"])), D("10.35"), D("0.01"))
check_eq("commit_26h1_total", D(str(module2_capex["interim_26h1_9m26"]["commit_26h1_total_yi"])), D("9.36"), D("0.01"))
check_eq("ease_pay_unit_gross", D(str(module2_capex["land_benchmarks_2025"]["ease_pay_unit_gross_yuan_sqm"])), D("1123.79"), D("0.05"))
check_eq("ease_rec_unit_gross", D(str(module2_capex["land_benchmarks_2025"]["ease_rec_unit_gross_yuan_sqm"])), D("939.69"), D("0.05"))
check_eq("ease_rec_unit_net", D(str(module2_capex["land_benchmarks_2025"]["ease_rec_unit_net_yuan_sqm"])), D("862.10"), D("0.05"))
check_eq("cum_11y_capex", D(str(module2_capex["cum_11y_capex_yi"])), D("172.33"), D("0.02"))
check_eq("cum_11y_ocf", D(str(module2_capex["cum_11y_ocf_yi"])), D("216.26"), D("0.02"))
check_eq("cum_11y_disp", D(str(module2_capex["cum_11y_disp_yi"])), D("18.85"), D("0.02"))

# 5. Closure & Land Options Checks (24)
for k, v in closure_sensitivity.items():
    check_true(f"closure_{k}_exceeds_063", D(str(v["four_yr_cum_np_drop_yi"])) > east_halt_comp, "4y drop > 0.63")
check_eq("closure_10pct_annual_np", D(str(closure_sensitivity["-10pct"]["annual_np_drop_yi"])), D("2.05"), D("0.02"))
check_eq("closure_15pct_annual_np", D(str(closure_sensitivity["-15pct"]["annual_np_drop_yi"])), D("3.08"), D("0.02"))
check_eq("closure_10pct_4y_np", D(str(closure_sensitivity["-10pct"]["four_yr_cum_np_drop_yi"])), D("8.22"), D("0.02"))
check_eq("closure_10pct_vs_063", D(str(closure_sensitivity["-10pct"]["vs_halt_comp_063_x"])), D("13.05"), D("0.05"))

for t in ["bear", "base", "bull"]:
    s = land_options_summary[t]
    check_eq(f"land_{t}_sum", D(str(s["shipai_npv_yi"])) + D(str(s["lianquan_npv_yi"])) + D(str(s["tiecheng_npv_yi"])), D(str(s["total_land_option_npv_yi"])), D("0.02"))
check_true("land_bear_lt_base", land_options_summary["bear"]["total_land_option_npv_yi"] < land_options_summary["base"]["total_land_option_npv_yi"])
check_true("land_base_lt_bull", land_options_summary["base"]["total_land_option_npv_yi"] < land_options_summary["bull"]["total_land_option_npv_yi"])
check_true("lianquan_bear_negative", lianquan_tiers["bear"]["gsrc_npv_yi"] < 0, "commercial glut bear < 0")
check_eq("tiecheng_base_npv", D(str(tiecheng_tiers["base"]["gsrc_npv_yi"])), D("3.13"), D("0.02"))
check_eq("shipai_base_npv", D(str(shipai_tiers["base"]["gsrc_npv_yi"])), D("6.17"), D("0.02"))
check_eq("land_base_total", D(str(land_options_summary["base"]["total_land_option_npv_yi"])), D("10.35"), D("0.03"))
check_eq("land_bear_total", D(str(land_options_summary["bear"]["total_land_option_npv_yi"])), D("2.68"), D("0.03"))
check_eq("land_bull_total", D(str(land_options_summary["bull"]["total_land_option_npv_yi"])), D("19.19"), D("0.03"))
check_eq("land_base_per_share", D(str(land_options_summary["base"]["per_share_yuan"])), D("0.1468"), D("0.001"))
check_eq("land_bull_per_share", D(str(land_options_summary["bull"]["per_share_yuan"])), D("0.2722"), D("0.001"))
check_eq("shipai_base_gdv", D(str(shipai_tiers["base"]["gdv_yi"])), D("121.69"), D("0.02"))
check_eq("shipai_bull_gdv", D(str(shipai_tiers["bull"]["gdv_yi"])), D("139.43"), D("0.02"))
check_eq("lianquan_base_val", D(str(lianquan_tiers["base"]["total_val_yi"])), D("41.42"), D("0.02"))
check_eq("lianquan_bear_val", D(str(lianquan_tiers["bear"]["total_val_yi"])), D("30.52"), D("0.02"))

# 6. 5-Year Dynamic Model & 4x4 Matrices Checks (44)
for sc_k, sc_v in dynamic_5yr.items():
    check_eq(f"5y_{sc_k}_cum_fcfe", sum(D(str(r["econ_true_fcfe_yi"])) for r in sc_v["rows"]), D(str(sc_v["cum_5y_econ_fcfe_yi"])), D("0.03"))
    check_eq(f"5y_{sc_k}_end_cash_bridge", START_USABLE_CASH_25YE + D(str(sc_v["cum_5y_econ_fcfe_yi"])) - D(str(sc_v["cum_5y_div_yi"])) - D("1.00"), D(str(sc_v["end_2030_usable_cash_yi"])), D("0.04"))
    check_true(f"5y_{sc_k}_positive_min_cash", sc_v["min_usable_cash_yi"] > 0, f"{sc_k} min cash stays positive")
check_true("5y_base_tier2_positive", dynamic_5yr["base"]["end_2030_net_cash_tier2_yi"] > 0)
check_true("5y_extreme_tier2_shrinks", dynamic_5yr["extreme"]["end_2030_net_cash_tier2_yi"] < D("20"))

# Matrix 4A (16 cells + boundary checks)
for r_idx, row in enumerate(matrix_4a):
    for c_idx, cell in enumerate(row):
        exp_fcfe = ocf_4a_rows[r_idx] * D("4") - FOUR_YR_MAINT - extra_capex_4a_cols[c_idx] - FOUR_YR_MIN_DIV
        check_eq(f"m4a_r{r_idx}c{c_idx}_fcfe", D(str(cell["cum_fcfe_4y_yi"])), exp_fcfe, D("0.02"))
check_true("m4a_worst_cell_negative_fcfe", matrix_4a[0][3]["cum_fcfe_4y_yi"] < 0, "OCF=18, extra=35 -> negative 4y FCFE")
check_true("m4a_worst_cell_cash_still_pos", matrix_4a[0][3]["end_cash_2030_yi"] > 10, "Even worst cell keeps >10B gross cash")
check_true("m4a_base_cell_cov_gt1", matrix_4a[2][1]["cov_full_div_x"] > 2, "OCF=28, extra=10 -> >2x full div coverage")

# Matrix 4B (16 cells + boundary checks)
for r_idx, row in enumerate(matrix_4b):
    for c_idx, cell in enumerate(row):
        exp_h_core = mcap_h_yi - net_cash_anchor_yi - (land_4b_rows[r_idx] + east_np_pv_cols[c_idx])
        check_eq(f"m4b_r{r_idx}c{c_idx}_hcore", D(str(cell["h_core_implied_yi"])), exp_h_core, D("0.02"))
check_true("m4b_h_pe_lt_8_base", matrix_4b[2][1]["h_core_pe_x"] < D("6.0"), "H core PE < 6x under base options")
check_true("m4b_a_pe_gt_12_base", matrix_4b[2][1]["a_core_pe_x"] > D("12.0"), "A core PE > 12x under base options")
check_eq("m4b_zero_opt_h_pe", D(str(matrix_4b[0][0]["h_core_pe_x"])), (mcap_h_yi - net_cash_anchor_yi) / ttm_rec_np_yi, D("0.02"))

output = {
    "meta": {
        "chapter": "Chapter 4: 广州东站 166.6 亿改造全推演、土地期权与 True FCFE 周期",
        "anchor_date": "2026-12-29",
        "cfets_hkd_cny": qf(HKD_CNY, "0.00001"),
        "px_a": qf(A_PRICE, "0.01"),
        "px_h_hkd": qf(H_PRICE_HKD, "0.001"),
        "px_h_cny": qf(H_PRICE_CNY, "0.0001"),
        "shares_post": int(TOTAL_SHARES),
        "mcap_all_a_yi": qf(MCAP_FULL_A / D("1e8"), "0.01"),
        "mcap_mixed_yi": qf(MCAP_MIXED / D("1e8"), "0.01"),
        "mcap_all_h_yi": qf(MCAP_FULL_H / D("1e8"), "0.01"),
        "proforma_equity_yi": qf(PRO_FORMA_EQUITY_PARENT / D("1e8"), "0.01"),
        "ch3_net_cash_tier3b_ded_lease_yi": qf(net_cash_anchor_yi, "0.01"),
        "ch3_net_cash_tier3b_ex_lease_yi": qf(TIER3B_EX_LEASE / D("1e8"), "0.01"),
        "ch3_ttm_true_fcfe_nodbl_yi": qf(CH3_TRUE_FCFE_NODBL / D("1e8"), "0.01"),
        "ch3_ttm_true_fcfe_econ_yi": qf(CH3_TRUE_FCFE_ECON / D("1e8"), "0.01"),
        "div_009_total_yi": qf(ANNUAL_DIV_TOTAL_POST / D("1e8"), "0.01"),
        "div_009_grgc_noncash_yi": qf(ANNUAL_DIV_GRGC / D("1e8"), "0.01"),
        "div_009_cash_outflow_yi": qf(ANNUAL_DIV_CASH_OUTFLOW / D("1e8"), "0.01"),
    },
    "module1_east_station_protocol": module1_east,
    "module2_capex_11y_and_cip": module2_capex,
    "module3_closure_diversion": module3_closure,
    "module4_land_options": module4_land,
    "module5_dynamic_5y_fcfe": dynamic_5yr,
    "module6_matrices": {
        "matrix_4a_4y_ocf_vs_extra_capex": {
            "start_26ye_usable_cash_yi": qf(START_26YE_BASE_CASH, "0.01"),
            "four_yr_maint_capex_yi": qf(FOUR_YR_MAINT, "0.01"),
            "four_yr_full_div_yi": qf(FOUR_YR_FULL_DIV, "0.01"),
            "four_yr_cash_div_yi": qf(FOUR_YR_CASH_DIV, "0.01"),
            "grid": matrix_4a,
        },
        "matrix_4b_options_pv_vs_core_pe": {
            "net_cash_deducted_tier3b_yi": qf(net_cash_anchor_yi, "0.01"),
            "ttm_rec_np_yi": qf(ttm_rec_np_yi, "0.01"),
            "grid": matrix_4b,
        },
    },
    "checks": checks,
}

with open(OUT_PATH, "w", encoding="utf-8") as fh:
    json.dump(output, fh, ensure_ascii=False, indent=2)

print(f"CH4 VERIFY RESULT: passed={checks['passed']}, failed={checks['failed']}")
if checks["failures"]:
    for msg in checks["failures"]:
        print("  ", msg)
    raise SystemExit(1)
