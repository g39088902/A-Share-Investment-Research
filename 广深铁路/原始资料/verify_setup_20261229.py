# -*- coding: utf-8 -*-
"""
广深铁路 (601333.SH / 00525.HK) 立项复算与口径校验脚本
Valuation & Audit Date: 2026-12-29
Pure Python stdlib + 28-digit Decimal arithmetic. Zero third-party dependencies.
Outputs: 广深铁路_立项复算_20261229.json
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MARKET_PATH = os.path.join(BASE_DIR, "market_20261229.json")
OUT_PATH = os.path.join(BASE_DIR, "广深铁路_立项复算_20261229.json")


def D(x):
    return Decimal(str(x))


def q(val, digits="0.01"):
    return str(val.quantize(D(digits), rounding=ROUND_HALF_UP))


def qf(val, digits="0.0001"):
    return float(val.quantize(D(digits), rounding=ROUND_HALF_UP))


results_checks = {"passed": 0, "failed": 0, "failures": []}


def check_eq(name, actual, expected, tol=D("1e-6")):
    diff = abs(actual - expected)
    if diff <= tol:
        results_checks["passed"] += 1
    else:
        results_checks["failed"] += 1
        results_checks["failures"].append(
            f"EQ FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}"
        )


def check_true(name, cond, detail=""):
    if cond:
        results_checks["passed"] += 1
    else:
        results_checks["failed"] += 1
        results_checks["failures"].append(f"TRUE FAIL [{name}]: {detail}")


with open(MARKET_PATH, "r", encoding="utf-8") as fh:
    market = json.load(fh)

# ==============================================================================
# 1. FROZEN MARKET ANCHOR (2026-12-29) & SHARE CAPITAL
# ==============================================================================
hkd_cny = D(market["cfets_frozen_20261229_0915"]["HKD_CNY"])
check_eq("CFETS_HKD_CNY", hkd_cny, D("0.85475"), D("1e-9"))

q_a = market["quotes_20261229"]["sh601333"]
q_h = market["quotes_20261229"]["hk00525"]
k_a = market["klines_52w"]["sh601333"]
k_h = market["klines_52w"]["hk00525"]

px_a = D(q_a["price"])
px_a_prev = D(q_a["prev_close"])
px_h_hkd = D(q_h["price"])
px_h_prev_hkd = D(q_h["prev_close"])
px_h_cny = px_h_hkd * hkd_cny

check_eq("A_close_20261229", px_a, D("3.24"), D("1e-6"))
check_eq("H_close_20261229_HKD", px_h_hkd, D("2.150"), D("1e-6"))
check_eq("H_close_20261229_CNY", px_h_cny, D("1.8377125"), D("1e-8"))

ah_premium = (px_a / px_h_cny - D("1")) * D("100")
ha_discount = (px_h_cny / px_a - D("1")) * D("100")
check_eq("AH_premium_pct", ah_premium, D("76.30615"), D("0.01"))
check_eq("HA_discount_pct", ha_discount, D("-43.28048"), D("0.01"))

check_eq("A_52w_trading_days", D(k_a["filtered_count"]), D("242"), D("0"))
check_eq("H_52w_trading_days", D(k_h["filtered_count"]), D("247"), D("0"))
check_true("A_52w_bounds", D(k_a["min_intraday"]) < px_a < D(k_a["max_intraday"]))
check_true("H_52w_bounds", D(k_h["min_intraday"]) < px_h_hkd < D(k_h["max_intraday"]))

# Shares: pre-cancellation vs post-cancellation (2026-11-11)
shares_a_pre = D("5652237000")
shares_h_pre = D("1431300000")
shares_tot_pre = shares_a_pre + shares_h_pre
check_eq("Total_shares_pre", shares_tot_pre, D("7083537000"), D("0"))

buyback_tranches = [
    ("2026-07-17", D("9918200"), D("3.02")),
    ("2026-08-27", D("10094100"), D("2.97")),
    ("2026-10-19", D("9587800"), D("3.13")),
    ("2026-11-09", D("3053600"), D("3.28")),
]
buyback_shares_q3 = D("9918200") + D("10094100")
buyback_shares_post_q3 = D("9587800") + D("3053600")
buyback_shares_tot = buyback_shares_q3 + buyback_shares_post_q3
check_eq("Buyback_total_shares", buyback_shares_tot, D("32653700"), D("0"))
check_eq("Buyback_Q3_shares", buyback_shares_q3, D("20012300"), D("0"))
check_eq("Buyback_OctNov_shares", buyback_shares_post_q3, D("12641400"), D("0"))

buyback_cost_q3 = D("59999817")         # 26Q3 BS 减：库存股
buyback_cost_oct29 = D("89993363")      # 26Q3披露日累计
buyback_cost_nov09 = D("10005808")      # 20261223 翌日披露重报 (11-09单日)
buyback_cost_tot = D("99999171")        # 20261111 回购实施结果公告
check_eq("Buyback_cost_recon", buyback_cost_oct29 + buyback_cost_nov09, buyback_cost_tot, D("0"))
buyback_cost_post_q3 = buyback_cost_tot - buyback_cost_q3
check_eq("Buyback_cost_post_Q3", buyback_cost_post_q3, D("39999354"), D("0"))

shares_a_post = shares_a_pre - buyback_shares_tot
shares_h_post = shares_h_pre
shares_tot_post = shares_a_post + shares_h_post
check_eq("Shares_A_post", shares_a_post, D("5619583300"), D("0"))
check_eq("Shares_Total_post", shares_tot_post, D("7050883300"), D("0"))

grgc_shares = D("2629451300")
grgc_pct_pre = grgc_shares / shares_tot_pre * D("100")
grgc_pct_post = grgc_shares / shares_tot_post * D("100")
check_eq("GRGC_pct_pre", grgc_pct_pre, D("37.1206"), D("0.01"))
check_eq("GRGC_pct_post", grgc_pct_post, D("37.2925"), D("0.01"))

# 3-basis Market Capitalization (post-cancellation shares)
mcap_all_a = px_a * shares_tot_post
mcap_a_slice = px_a * shares_a_post
mcap_h_slice_cny = px_h_cny * shares_h_post
mcap_h_slice_hkd = px_h_hkd * shares_h_post
mcap_ah_blend = mcap_a_slice + mcap_h_slice_cny
mcap_all_h_cny = px_h_cny * shares_tot_post
mcap_all_h_hkd = px_h_hkd * shares_tot_post

check_eq("Mcap_All_A_yi", mcap_all_a / D("1e8"), D("228.4486"), D("0.01"))
check_eq("Mcap_AH_Blend_yi", mcap_ah_blend / D("1e8"), D("208.3777"), D("0.01"))
check_eq("Mcap_All_H_CNY_yi", mcap_all_h_cny / D("1e8"), D("129.5750"), D("0.01"))
check_eq("Mcap_All_H_HKD_yi", mcap_all_h_hkd / D("1e8"), D("151.5940"), D("0.01"))

# ==============================================================================
# 2. MULTI-PERIOD INCOME STATEMENT & CASH FLOW (FY21-9M26 + TTM(26Q3))
# ==============================================================================
# Exact CNY Yuan from 2022AR, 2023AR, 2024AR, 2025AR, 2025Q3, 2026H1, 2026Q3
is_data = {
    "FY21": {"rev": D("20206156783"), "ebt": D("-1249586898"), "np": D("-973119082"), "rec_np": D("-1057673671"), "ocf": D("1002468547"), "capex": D("1060262296")},
    "FY22": {"rev": D("19943429883"), "ebt": D("-2579793106"), "np": D("-1994665063"), "rec_np": D("-2030067217"), "ocf": D("-193449258"), "capex": D("1652415179"), "da": D("1835959644")+D("52613043")+D("23595883")+D("16246411"), "lease_cf": D("63257852")},
    "FY23": {"rev": D("26194897332"), "ebt": D("1456575909"), "np": D("1058289071"), "rec_np": D("934311708"), "ocf": D("1116364342"), "capex": D("1022308696"), "da": D("1863679286")+D("52566929")+D("22954417")+D("16246409"), "lease_cf": D("64411934")},
    "FY24": {"rev": D("27090074926"), "ebt": D("1471973632"), "np": D("1060161237"), "rec_np": D("1022942988"), "int_exp": D("104227316"), "ocf": D("2710300274"), "capex": D("1294830513"), "da": D("1903347313")+D("16246410")+D("52790092")+D("31820317"), "lease_cf": D("270053"), "div_total": D("495847590")},
    "FY25": {"rev": D("28685832411"), "ebt": D("1783991647"), "np": D("1425789018"), "rec_np": D("1062284265"), "int_exp": D("74345861"), "tax": D("358553141"), "ocf": D("3461509454"), "capex": D("686146456"), "da": D("1905794862")+D("16084567")+D("53937460")+D("134393"), "lease_cf": D("78015"), "asset_disp": D("373313067"), "div_total": D("637518330")},
    "25H1": {"rev": D("13968981131"), "ebt": D("1388551911"), "np": D("1108915456"), "rec_np": D("1058194826"), "tax": D("279800565"), "ocf": D("1822525971"), "da": D("866871478")+D("8075421")+D("26395047")+D("109259")},
    "26H1": {"rev": D("14788868480"), "ebt": D("1643339224"), "np": D("1190083105"), "rec_np": D("1187679451"), "int_exp": D("34231701"), "tax": D("453490080"), "ocf": D("1418187384"), "da": D("813889536")+D("8009146")+D("26395046")+D("25134")},
    "9M25": {"rev": D("21233691430"), "ebt": D("1829480849"), "np": D("1456266050"), "rec_np": D("1103490432"), "int_exp": D("56944879"), "tax": D("373974089"), "ocf": D("2087253892"), "capex": D("424998989"), "asset_disp": D("372350900")},
    "9M26": {"rev": D("22187976038"), "ebt": D("1886185924"), "np": D("1359060714"), "rec_np": D("1364880358"), "int_exp": D("51351848"), "tax": D("528343715"), "ocf": D("1727689198"), "capex": D("818533656")},
    "26Q3": {"rev": D("7399107558"), "ebt": D("242846700"), "np": D("168977609"), "rec_np": D("177200907")},
    "25Q3": {"rev": D("7264710299"), "ebt": D("440928938"), "np": D("347350594"), "rec_np": D("45295606")},
    "25Q4": {"rev": D("7452140981"), "np": D("-30477032"), "rec_np": D("-41206167"), "ocf": D("1374255562")},
}

# Reconcile 25Q1..Q4 and 26H1+26Q3=9M26
check_eq("25Q4_rev_check", is_data["FY25"]["rev"] - is_data["9M25"]["rev"], is_data["25Q4"]["rev"], D("0"))
check_eq("25Q4_np_check", is_data["FY25"]["np"] - is_data["9M25"]["np"], is_data["25Q4"]["np"], D("0"))
check_eq("25Q4_rec_np_check", is_data["FY25"]["rec_np"] - is_data["9M25"]["rec_np"], is_data["25Q4"]["rec_np"], D("0"))
check_eq("25Q4_ocf_check", is_data["FY25"]["ocf"] - is_data["9M25"]["ocf"], is_data["25Q4"]["ocf"], D("0"))
check_eq("9M26_rev_check", is_data["26H1"]["rev"] + is_data["26Q3"]["rev"], is_data["9M26"]["rev"], D("0"))
check_eq("9M26_np_check", is_data["26H1"]["np"] + is_data["26Q3"]["np"], is_data["9M26"]["np"], D("0"))
check_eq("9M26_rec_np_check", is_data["26H1"]["rec_np"] + is_data["26Q3"]["rec_np"], is_data["9M26"]["rec_np"], D("0"))

# Tax jump in 26H1
etr_25h1 = is_data["25H1"]["tax"] / is_data["25H1"]["ebt"] * D("100")
etr_26h1 = is_data["26H1"]["tax"] / is_data["26H1"]["ebt"] * D("100")
etr_9m25 = is_data["9M25"]["tax"] / is_data["9M25"]["ebt"] * D("100")
etr_9m26 = is_data["9M26"]["tax"] / is_data["9M26"]["ebt"] * D("100")
check_eq("ETR_25H1", etr_25h1, D("20.15"), D("0.05"))
check_eq("ETR_26H1", etr_26h1, D("27.60"), D("0.05"))
check_eq("ETR_9M26", etr_9m26, D("28.01"), D("0.05"))

# TTM (26Q3) = 9M26 + FY25 - 9M25
ttm = {
    "rev": is_data["9M26"]["rev"] + is_data["FY25"]["rev"] - is_data["9M25"]["rev"],
    "ebt": is_data["9M26"]["ebt"] + is_data["FY25"]["ebt"] - is_data["9M25"]["ebt"],
    "np": is_data["9M26"]["np"] + is_data["FY25"]["np"] - is_data["9M25"]["np"],
    "rec_np": is_data["9M26"]["rec_np"] + is_data["FY25"]["rec_np"] - is_data["9M25"]["rec_np"],
    "int_exp": is_data["9M26"]["int_exp"] + is_data["FY25"]["int_exp"] - is_data["9M25"]["int_exp"],
    "ocf": is_data["9M26"]["ocf"] + is_data["FY25"]["ocf"] - is_data["9M25"]["ocf"],
    "capex": is_data["9M26"]["capex"] + is_data["FY25"]["capex"] - is_data["9M25"]["capex"],
    # Proxy D&A for TTM (FY25 - 25H1 + 26H1), tagged conditional estimate because 26Q3 omits D&A
    "da_proxy": is_data["FY25"]["da"] - is_data["25H1"]["da"] + is_data["26H1"]["da"],
}
ttm["ebit"] = ttm["ebt"] + ttm["int_exp"]
ttm["ebitda_proxy"] = ttm["ebit"] + ttm["da_proxy"]
ttm["simple_fcf"] = ttm["ocf"] - ttm["capex"]

# Lease cash adjustment & True FCFE
# Annual GRGC land lease payment settled non-cash against AR: FY22 63.26M, FY23 64.41M, 24YE->25YE cash equiv ~66-68M (26H1 non-cash reduction 33,773,585; 25FY cash 78,015 + non-cash lease settlement)
annual_lease_est = D("33773585") * D("2")   # ~67.55M (approx 68M/yr non-cash GRGC rent)
nci_div_fy25 = D("1469999")
ttm["true_fcfe_est"] = ttm["simple_fcf"] - annual_lease_est - nci_div_fy25

fy25_ebit = is_data["FY25"]["ebt"] + is_data["FY25"]["int_exp"]
fy25_ebitda = fy25_ebit + is_data["FY25"]["da"]
fy25_ebitda_ex_disp = fy25_ebitda - is_data["FY25"]["asset_disp"]
fy25_simple_fcf = is_data["FY25"]["ocf"] - is_data["FY25"]["capex"]
# FY25 non-cash GRGC land lease reduction: check FY25 AR note or use 26H1*2 ~67.55M
fy25_true_fcfe_est = fy25_simple_fcf - annual_lease_est - nci_div_fy25

check_eq("TTM_rev_yi", ttm["rev"] / D("1e8"), D("296.4012"), D("0.01"))
check_eq("TTM_np_yi", ttm["np"] / D("1e8"), D("13.2858"), D("0.01"))
check_eq("TTM_rec_np_yi", ttm["rec_np"] / D("1e8"), D("13.2367"), D("0.01"))
check_eq("TTM_ocf_yi", ttm["ocf"] / D("1e8"), D("31.0194"), D("0.01"))
check_eq("TTM_capex_yi", ttm["capex"] / D("1e8"), D("10.7968"), D("0.01"))
check_eq("TTM_simple_fcf_yi", ttm["simple_fcf"] / D("1e8"), D("20.2226"), D("0.01"))
check_eq("Capex_9M26_YoY_pct", (is_data["9M26"]["capex"] / is_data["9M25"]["capex"] - D("1")) * D("100"), D("92.60"), D("0.1"))

# Payroll rigidity check (FY25)
payroll_cogs_25 = D("9301435087")
payroll_cash_25 = D("10060698374")
payroll_cash_9m26 = D("7498583089")
check_true("Payroll_cash_ratio_25", payroll_cash_25 / is_data["FY25"]["rev"] > D("0.35"))

# ==============================================================================
# 3. BALANCE SHEET, PRO-FORMA EQUITY & 3-TIER NET CASH (26Q3 -> 2026-12)
# ==============================================================================
bs_26q3 = {
    "cash": D("4571706531"),
    "ar": D("6190923302"),
    "other_ar": D("384894417"),
    "ppe": D("19676880645"),
    "cip": D("1341614976"),
    "rou": D("1260393092"),
    "intangibles": D("1543110536"),
    "goodwill": D("281254606"),
    "lt_equity": D("353734681"),
    "fvoci": D("704611354"),
    "total_assets": D("37469222829"),
    "ap": D("2347887352"),
    "contract_liab": D("642337388"),
    "other_payables_total": D("2427074433"),
    "cur_non_cur_liab": D("68396226"),
    "lease_lt": D("1329343626"),
    "deferred_inc": D("688655294"),
    "other_non_cur_liab": D("171685628"),
    "total_liab": D("8402713163"),
    "treasury_stock": D("59999817"),
    "parent_equity": D("29109563723"),
    "nci": D("-43054057"),
}
check_eq("BS_identity_26Q3", bs_26q3["total_liab"] + bs_26q3["parent_equity"] + bs_26q3["nci"], bs_26q3["total_assets"], D("0"))

bank_debt_26q3 = D("0")
lease_liab_26q3 = bs_26q3["cur_non_cur_liab"] + bs_26q3["lease_lt"]
check_eq("Lease_liab_26Q3", lease_liab_26q3, D("1397739852"), D("0"))

# Pro-forma equity after cancelling Oct-Nov buyback (39,999,354)
pf_parent_equity = bs_26q3["parent_equity"] - buyback_cost_post_q3
pf_bvps = pf_parent_equity / shares_tot_post
rep_bvps_pre = bs_26q3["parent_equity"] / shares_tot_pre
pb_a_pf = px_a / pf_bvps
pb_h_pf = px_h_cny / pf_bvps

check_eq("PF_equity_yi", pf_parent_equity / D("1e8"), D("290.6956"), D("0.01"))
check_eq("PF_BVPS", pf_bvps, D("4.1228"), D("0.001"))
check_eq("PF_PB_A", pb_a_pf, D("0.7859"), D("0.001"))
check_eq("PF_PB_H", pb_h_pf, D("0.4457"), D("0.001"))

# Buyback cash top-up reconciliation: 9M26 CF already transferred 95,435,530 in 支付其他与筹资活动有关的现金
cf_9m26_other_fin_out = D("95435530")
buyback_cash_topup = buyback_cost_tot - cf_9m26_other_fin_out  # ~4.56M incremental cash vs 9/30 cash balance
check_eq("Buyback_cash_topup", buyback_cash_topup, D("4563641"), D("0"))

# Unpaid GRGC FY25 dividend (2,629,451,300 * 0.09) + legacy NCI dividend (12,875,501) + 26H1 union/party deposits (32,960,521)
grgc_fy25_div = grgc_shares * D("0.09")
non_grgc_a_fy25_div = (shares_a_pre - grgc_shares) * D("0.09")
h_fy25_div = shares_h_pre * D("0.09")
check_eq("FY25_div_total_check", grgc_fy25_div + non_grgc_a_fy25_div + h_fy25_div, D("637518330"), D("0"))
check_eq("FY25_div_non_GRGC_A_paid_H1", non_grgc_a_fy25_div, D("272050713"), D("0")) # Matches 26H1 CF 272,050,713 exactly!

union_party_cash_26h1 = D("32960521")
legacy_div_payable = D("12881464")    # 12,875,501 NCI + 5,963 parent
net_cash_t1 = bs_26q3["cash"] - bank_debt_26q3
net_cash_t2 = net_cash_t1 - lease_liab_26q3
net_cash_t3 = net_cash_t2 - grgc_fy25_div - legacy_div_payable - buyback_cash_topup - union_party_cash_26h1

check_eq("NetCash_Tier1_yi", net_cash_t1 / D("1e8"), D("45.7171"), D("0.01"))
check_eq("NetCash_Tier2_yi", net_cash_t2 / D("1e8"), D("31.7397"), D("0.01"))
check_eq("NetCash_Tier3_yi", net_cash_t3 / D("1e8"), D("28.8691"), D("0.01"))

# ==============================================================================
# 4. VALUATION MULTIPLES (PE / EV/EBITDA / FCFE YIELD / 4-TRACK DIVIDEND YIELD)
# ==============================================================================
ev_all_a = mcap_all_a - net_cash_t2
ev_ah_blend = mcap_ah_blend - net_cash_t2
ev_all_h = mcap_all_h_cny - net_cash_t2

pe_ttm_a = mcap_all_a / ttm["np"]
pe_ttm_ah = mcap_ah_blend / ttm["np"]
pe_ttm_h = mcap_all_h_cny / ttm["np"]

pe_ttm_rec_a = mcap_all_a / ttm["rec_np"]
pe_ttm_rec_ah = mcap_ah_blend / ttm["rec_np"]
pe_ttm_rec_h = mcap_all_h_cny / ttm["rec_np"]

ev_ebitda_ttm_a = ev_all_a / ttm["ebitda_proxy"]
ev_ebitda_ttm_ah = ev_ah_blend / ttm["ebitda_proxy"]
ev_ebitda_ttm_h = ev_all_h / ttm["ebitda_proxy"]

fcfe_yield_a = ttm["true_fcfe_est"] / mcap_all_a * D("100")
fcfe_yield_ah = ttm["true_fcfe_est"] / mcap_ah_blend * D("100")
fcfe_yield_h = ttm["true_fcfe_est"] / mcap_all_h_cny * D("100")

# 4-Track Dividend Yield: FY25 DPS = 0.09 RMB
dps_fy25_rmb = D("0.09")
payout_fx_hkd_per_rmb = D("1.14931")  # 20260610 HKEX announcement: HK$0.10344/sh
dps_fy25_hkd_declared = D("0.10344")
dps_fy25_hkd_spot = dps_fy25_rmb / hkd_cny

div_yield = {
    "FY25_DPS_0.09_RMB": {
        "A_exempt_gt1y_pct": qf(dps_fy25_rmb / px_a * D("100")),
        "A_tax10_pct": qf(dps_fy25_rmb * D("0.9") / px_a * D("100")),
        "H_pretax_spot_pct": qf(dps_fy25_rmb / px_h_cny * D("100")),
        "H_pretax_declaredHKD_pct": qf(dps_fy25_hkd_declared / px_h_hkd * D("100")),
        "H_tax10_spot_pct": qf(dps_fy25_rmb * D("0.9") / px_h_cny * D("100")),
        "H_stock_connect_tax20_spot_pct": qf(dps_fy25_rmb * D("0.8") / px_h_cny * D("100")),
        "H_stock_connect_tax20_declaredHKD_pct": qf(dps_fy25_hkd_declared * D("0.8") / px_h_hkd * D("100")),
    }
}
# Scenarios on TTM recurring EPS (post-cancel shares)
ttm_rec_eps_post = ttm["rec_np"] / shares_tot_post
for pr_label, pr in [("payout_45pct", D("0.45")), ("payout_55pct", D("0.55")), ("payout_70pct", D("0.70"))]:
    dps_s = ttm_rec_eps_post * pr
    div_yield[f"TTM_rec_{pr_label}"] = {
        "dps_rmb": qf(dps_s),
        "A_exempt_pct": qf(dps_s / px_a * D("100")),
        "H_tax10_pct": qf(dps_s * D("0.9") / px_h_cny * D("100")),
        "H_connect20_pct": qf(dps_s * D("0.8") / px_h_cny * D("100")),
    }

# ==============================================================================
# 5. TWO 4x4 CONDITIONAL SENSITIVITY MATRICES (ZERO SUBJECTIVE PROBABILITIES)
# ==============================================================================
# Matrix A: Normalized Revenue (亿元) x Recurring Net Margin (%) -> NP, A-PE, H-PE
rev_grid = [D("270"), D("290"), D("310"), D("330")]
npm_grid = [D("0.030"), D("0.045"), D("0.055"), D("0.070")]
matrix_a = []
for r in rev_grid:
    row_cells = []
    for m in npm_grid:
        np_yi = r * m
        eps_s = np_yi * D("1e8") / shares_tot_post
        pe_a_s = px_a / eps_s
        pe_h_s = px_h_cny / eps_s
        row_cells.append({
            "rev_yi": float(r), "margin_pct": float(m * D("100")),
            "np_yi": qf(np_yi, "0.01"), "eps": qf(eps_s, "0.0001"),
            "pe_a": qf(pe_a_s, "0.1"), "pe_h": qf(pe_h_s, "0.1")
        })
    matrix_a.append(row_cells)

# Matrix B: Normalized OCF (亿元) x Annual Capex (亿元) -> True FCFE (after 0.68亿 lease) & Div Coverage vs 0.09元/股 (~6.35亿)
div_outlay_fy25_post_yi = shares_tot_post * D("0.09") / D("1e8")  # 6.3458 亿元
ocf_grid = [D("20"), D("26"), D("31"), D("36")]
capex_grid = [D("8"), D("12"), D("18"), D("25")]
lease_yi = annual_lease_est / D("1e8")  # 0.6755 亿元
matrix_b = []
for o in ocf_grid:
    row_cells = []
    for c in capex_grid:
        fcfe_yi = o - c - lease_yi
        cov = fcfe_yi / div_outlay_fy25_post_yi
        row_cells.append({
            "ocf_yi": float(o), "capex_yi": float(c),
            "true_fcfe_yi": qf(fcfe_yi, "0.01"),
            "ah_blend_fcfe_yield_pct": qf(fcfe_yi * D("1e8") / mcap_ah_blend * D("100"), "0.01"),
            "h_fcfe_yield_pct": qf(fcfe_yi * D("1e8") / mcap_all_h_cny * D("100"), "0.01"),
            "div009_coverage_x": qf(cov, "0.01"),
        })
    matrix_b.append(row_cells)

# ==============================================================================
# 6. PEER COMPARISON SNAPSHOT (2026-12-29)
# ==============================================================================
def peer_ah(sym_a, sym_h=None, fx=hkd_cny):
    qa = market["quotes_20261229"][sym_a]
    res = {
        "name": qa["name"], "code_a": qa["code"], "px_a": qa["price"],
        "pe_ttm_a": qa["pe_ttm"], "pb_a": qa["pb"], "mcap_a_100m": qa["total_mkt_cap_100m"]
    }
    if sym_h:
        qh = market["quotes_20261229"][sym_h]
        pa = D(qa["price"])
        ph_cny = D(qh["price"]) * fx
        res.update({
            "code_h": qh["code"], "px_h": qh["price"],
            "px_h_cny": qf(ph_cny, "0.0001"),
            "pe_ttm_h": qh["pe_ttm"],
            "ah_prem_pct": qf((pa / ph_cny - D("1")) * D("100"), "0.01")
        })
    return res

peers = [
    peer_ah("sh601333", "hk00525"),
    peer_ah("sh601816"),
    peer_ah("sh601006"),
    peer_ah("sh600125"),
    {"name": market["quotes_20261229"]["hk00066"]["name"], "code_h": "00066", "px_h": market["quotes_20261229"]["hk00066"]["price"], "pe_ttm_h": market["quotes_20261229"]["hk00066"]["pe_ttm"], "mcap_h_hkd_100m": market["quotes_20261229"]["hk00066"]["total_mkt_cap_100m"]},
    peer_ah("sh600377", "hk00177"),
    peer_ah("sh600548", "hk00548"),
    peer_ah("sz000429", "sz200429"),
    peer_ah("sz001965"),
    peer_ah("sz000089"),
]

# ==============================================================================
# 7. EXPORT AUDIT JSON
# ==============================================================================
out = {
    "meta": {
        "company": "广深铁路股份有限公司",
        "codes": {"A": "601333.SH", "H": "00525.HK"},
        "benchmark_date": "2026-12-29",
        "accounting_standard": "CASBE_only (境内外准则零差异)",
        "cfets_hkd_cny": str(hkd_cny),
        "assertions": results_checks,
    },
    "market_and_shares": {
        "px_a": qf(px_a, "0.01"), "px_h_hkd": qf(px_h_hkd, "0.001"), "px_h_cny": qf(px_h_cny, "0.0001"),
        "ah_premium_pct": qf(ah_premium, "0.01"), "ha_discount_pct": qf(ha_discount, "0.01"),
        "a_52w": k_a, "h_52w": k_h,
        "shares_pre": int(shares_tot_pre), "shares_post": int(shares_tot_post),
        "shares_a_post": int(shares_a_post), "shares_h_post": int(shares_h_post),
        "buyback_shares": int(buyback_shares_tot), "buyback_cost_rmb": int(buyback_cost_tot),
        "grgc_pct_pre": qf(grgc_pct_pre, "0.01"), "grgc_pct_post": qf(grgc_pct_post, "0.01"),
        "mcap_all_a_yi": qf(mcap_all_a / D("1e8"), "0.01"),
        "mcap_ah_blend_yi": qf(mcap_ah_blend / D("1e8"), "0.01"),
        "mcap_all_h_cny_yi": qf(mcap_all_h_cny / D("1e8"), "0.01"),
        "mcap_all_h_hkd_yi": qf(mcap_all_h_hkd / D("1e8"), "0.01"),
    },
    "balance_sheet_and_net_cash_26Q3": {
        "reported_parent_equity_yi": qf(bs_26q3["parent_equity"] / D("1e8"), "0.01"),
        "pf_parent_equity_yi": qf(pf_parent_equity / D("1e8"), "0.01"),
        "pf_bvps": qf(pf_bvps, "0.0001"),
        "pf_pb_a": qf(pb_a_pf, "0.0001"), "pf_pb_h": qf(pb_h_pf, "0.0001"),
        "cash_yi": qf(bs_26q3["cash"] / D("1e8"), "0.01"),
        "ar_yi": qf(bs_26q3["ar"] / D("1e8"), "0.01"),
        "bank_debt": 0,
        "lease_liab_yi": qf(lease_liab_26q3 / D("1e8"), "0.01"),
        "net_cash_t1_yi": qf(net_cash_t1 / D("1e8"), "0.01"),
        "net_cash_t2_yi": qf(net_cash_t2 / D("1e8"), "0.01"),
        "net_cash_t3_yi": qf(net_cash_t3 / D("1e8"), "0.01"),
        "grgc_unpaid_fy25_div_yi": qf(grgc_fy25_div / D("1e8"), "0.01"),
        "buyback_cash_topup_wan": qf(buyback_cash_topup / D("1e4"), "0.01"),
        "union_party_cash_wan": qf(union_party_cash_26h1 / D("1e4"), "0.01"),
    },
    "earnings_and_cash_flow": {
        "annual_series_yi": {
            k: {
                "rev_yi": qf(v["rev"] / D("1e8"), "0.01"),
                "np_yi": qf(v["np"] / D("1e8"), "0.01"),
                "rec_np_yi": qf(v["rec_np"] / D("1e8"), "0.01"),
                "ocf_yi": qf(v["ocf"] / D("1e8"), "0.01"),
                "capex_yi": qf(v["capex"] / D("1e8"), "0.01") if "capex" in v else None,
                "da_yi": qf(v["da"] / D("1e8"), "0.01") if "da" in v else None,
            }
            for k, v in is_data.items() if k in ["FY21", "FY22", "FY23", "FY24", "FY25", "9M25", "9M26"]
        },
        "ttm_26Q3": {
            "rev_yi": qf(ttm["rev"] / D("1e8"), "0.01"),
            "ebit_yi": qf(ttm["ebit"] / D("1e8"), "0.01"),
            "ebitda_proxy_yi": qf(ttm["ebitda_proxy"] / D("1e8"), "0.01"),
            "da_proxy_yi": qf(ttm["da_proxy"] / D("1e8"), "0.01"),
            "np_yi": qf(ttm["np"] / D("1e8"), "0.01"),
            "rec_np_yi": qf(ttm["rec_np"] / D("1e8"), "0.01"),
            "ocf_yi": qf(ttm["ocf"] / D("1e8"), "0.01"),
            "capex_yi": qf(ttm["capex"] / D("1e8"), "0.01"),
            "simple_fcf_yi": qf(ttm["simple_fcf"] / D("1e8"), "0.01"),
            "true_fcfe_est_yi": qf(ttm["true_fcfe_est"] / D("1e8"), "0.01"),
        },
        "fy25_ebitda_yi": qf(fy25_ebitda / D("1e8"), "0.01"),
        "fy25_ebitda_ex_disp_yi": qf(fy25_ebitda_ex_disp / D("1e8"), "0.01"),
        "etr_25h1_pct": qf(etr_25h1, "0.01"),
        "etr_26h1_pct": qf(etr_26h1, "0.01"),
        "etr_9m25_pct": qf(etr_9m25, "0.01"),
        "etr_9m26_pct": qf(etr_9m26, "0.01"),
    },
    "valuation_multiples": {
        "pe_ttm": {"All_A": qf(pe_ttm_a, "0.01"), "AH_Blend": qf(pe_ttm_ah, "0.01"), "All_H": qf(pe_ttm_h, "0.01")},
        "pe_ttm_rec": {"All_A": qf(pe_ttm_rec_a, "0.01"), "AH_Blend": qf(pe_ttm_rec_ah, "0.01"), "All_H": qf(pe_ttm_rec_h, "0.01")},
        "ev_yi": {"All_A": qf(ev_all_a / D("1e8"), "0.01"), "AH_Blend": qf(ev_ah_blend / D("1e8"), "0.01"), "All_H": qf(ev_all_h / D("1e8"), "0.01")},
        "ev_ebitda_ttm_proxy": {"All_A": qf(ev_ebitda_ttm_a, "0.01"), "AH_Blend": qf(ev_ebitda_ttm_ah, "0.01"), "All_H": qf(ev_ebitda_ttm_h, "0.01")},
        "ev_ebitda_fy25_ex_disp": {
            "All_A": qf(ev_all_a / fy25_ebitda_ex_disp, "0.01"),
            "AH_Blend": qf(ev_ah_blend / fy25_ebitda_ex_disp, "0.01"),
            "All_H": qf(ev_all_h / fy25_ebitda_ex_disp, "0.01"),
        },
        "true_fcfe_yield_pct": {"All_A": qf(fcfe_yield_a, "0.01"), "AH_Blend": qf(fcfe_yield_ah, "0.01"), "All_H": qf(fcfe_yield_h, "0.01")},
        "dividend_yields_4track": div_yield,
    },
    "matrix_a_rev_x_margin": matrix_a,
    "matrix_b_ocf_x_capex": matrix_b,
    "peers_20261229": peers,
}

with open(OUT_PATH, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)

print(f"Checks passed: {results_checks['passed']}, failed: {results_checks['failed']}")
if results_checks["failures"]:
    for f in results_checks["failures"]:
        print("  ", f)
    raise SystemExit(1)
print("Summary:")
print("  Mcap (All-A / AH-Blend / All-H CNY):", out["market_and_shares"]["mcap_all_a_yi"], "/", out["market_and_shares"]["mcap_ah_blend_yi"], "/", out["market_and_shares"]["mcap_all_h_cny_yi"])
print("  PF BVPS / A-PB / H-PB:", out["balance_sheet_and_net_cash_26Q3"]["pf_bvps"], "/", out["balance_sheet_and_net_cash_26Q3"]["pf_pb_a"], "/", out["balance_sheet_and_net_cash_26Q3"]["pf_pb_h"])
print("  Net Cash T1 / T2 / T3 (yi):", out["balance_sheet_and_net_cash_26Q3"]["net_cash_t1_yi"], "/", out["balance_sheet_and_net_cash_26Q3"]["net_cash_t2_yi"], "/", out["balance_sheet_and_net_cash_26Q3"]["net_cash_t3_yi"])
print("  PE_TTM_rec (A / Blend / H):", out["valuation_multiples"]["pe_ttm_rec"])
print("  EV/EBITDA_TTM_proxy (A / Blend / H):", out["valuation_multiples"]["ev_ebitda_ttm_proxy"])
print("  True FCFE Yield % (A / Blend / H):", out["valuation_multiples"]["true_fcfe_yield_pct"])
print("  4-Track FY25 Div Yield:", out["valuation_multiples"]["dividend_yields_4track"]["FY25_DPS_0.09_RMB"])
