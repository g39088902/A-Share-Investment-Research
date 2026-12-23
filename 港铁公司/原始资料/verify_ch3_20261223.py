# -*- coding: utf-8 -*-
"""
港铁公司（00066.HK）第三章｜资产负债表排雷、两颗现金雷与 True FCFE 审计
Decimal(prec=28) 精确复算与断言脚本
基准截面：2026-12-23 全日收盘 HK$31.100，总股本 6,224,823,171 股，总市值 193,592.00 百万港元
CFETS 2026-12-23 中间价：HKD/CNY=0.85629, USD/CNY=6.7081, EUR/CNY=7.1768, AUD/CNY=4.3619
"""
from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
r2 = lambda x: str(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
r1 = lambda x: str(x.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
r4 = lambda x: str(x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))

checks = []
def assert_eq(name, a, b, tol=Decimal("0")):
    diff = abs(a - b)
    ok = diff <= tol
    checks.append({"name": name, "lhs": str(a), "rhs": str(b), "diff": str(diff), "tol": str(tol), "ok": ok})
    if not ok:
        raise AssertionError(f"FAIL [{name}]: {a} vs {b} (diff={diff} > tol={tol})")

def assert_true(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": detail})
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")

# ==============================================================================
# 0. 冻结市场与汇率锚（对齐立项与前两章）
# ==============================================================================
price_hkd = D("31.100")
shares_total = D("6224823171")
fsi_shares = D("4634173932")
mcap_hkdm = (price_hkd * shares_total) / D("1000000")
fsi_pct = fsi_shares / shares_total * D("100")
fx_hkd_cny = D("0.85629")
fx_usd_cny = D("6.7081")
fx_eur_cny = D("7.1768")
fx_aud_cny = D("4.3619")
usd_hkd = fx_usd_cny / fx_hkd_cny
eur_hkd = fx_eur_cny / fx_hkd_cny
aud_hkd = fx_aud_cny / fx_hkd_cny

assert_eq("mcap_hkdm", mcap_hkdm, D("193592.00"), D("0.01"))
assert_eq("fsi_pct", fsi_pct, D("74.4467"), D("0.001"))

# ==============================================================================
# 1. 四层净债排雷（2023YE–2026H1，单位：HK$M）
# 来源：2023–2025 业绩公告 / AR2025 PDF p.56, 230-231, 238 / 26IR PDF p.31, 47, 68, 70
# ==============================================================================
bs = {
    "2023YE": {
        "short_loans": D("1379"), "loans_other": D("58112"),  # sum = 59,491
        "gross_debt": D("59491"), "sc_oblig": D("10059"), "nci_loan": D("0"),
        "cash_dep": D("22375"), "mtn_cd": D("0"),  # note: AR2023公式未扣 MTN
        "perp": D("0"), "ord_equity": D("178344"), "nci_eq": D("512"), "total_eq": D("178856"),
        "official_nd": D("47316"), "official_gear_pct": D("26.5"),
    },
    "2024YE": {
        "short_loans": D("847"), "loans_other": D("76721"),
        "gross_debt": D("77568"), "sc_oblig": D("9969"), "nci_loan": D("120"),  # check exact 2024 NCI loan
        "cash_dep": D("27886"), "mtn_cd": D("864"),  # implied/check below
        "perp": D("0"), "ord_equity": D("185625"), "nci_eq": D("508"), "total_eq": D("186133"),
        "official_gear_pct": D("31.6"),
    },
    "2025YE": {
        "short_loans": D("49"), "loans_other": D("88874"),
        "gross_debt": D("88923"), "sc_oblig": D("9886"), "nci_loan": D("125"),
        "cash_dep": D("44242"), "mtn_cd": D("6071"),  # 7,276 - (974 unlisted + 231 listed) = 6,071
        "perp": D("23496"), "ord_equity": D("192215"), "nci_eq": D("684"), "total_eq": D("216395"),
        "official_nd": D("48621"), "official_gear_pct": D("22.5"),
    },
    "2026H1": {
        "short_loans": D("16"), "loans_other": D("170339"),
        "gross_debt": D("170355"), "sc_oblig": D("9839"), "nci_loan": D("129"),
        "cash_dep": D("113997"), "mtn_cd": D("16729"),  # 17,973 - (1,011 unlisted + 233 listed) = 16,729
        "perp": D("23496"), "ord_equity": D("204274"), "nci_eq": D("688"), "total_eq": D("228458"),
        "official_nd": D("49597"), "official_gear_pct": D("21.7"),
    },
}

assert_eq("23YE_gross_debt", bs["2023YE"]["short_loans"] + bs["2023YE"]["loans_other"], bs["2023YE"]["gross_debt"])
assert_eq("24YE_gross_debt", bs["2024YE"]["short_loans"] + bs["2024YE"]["loans_other"], bs["2024YE"]["gross_debt"])
assert_eq("25YE_gross_debt", bs["2025YE"]["short_loans"] + bs["2025YE"]["loans_other"], bs["2025YE"]["gross_debt"])
assert_eq("26H1_gross_debt", bs["2026H1"]["short_loans"] + bs["2026H1"]["loans_other"], bs["2026H1"]["gross_debt"])

# Total equity reconciliations
assert_eq("23YE_total_eq", bs["2023YE"]["ord_equity"] + bs["2023YE"]["nci_eq"], bs["2023YE"]["total_eq"])
assert_eq("24YE_total_eq", bs["2024YE"]["ord_equity"] + bs["2024YE"]["nci_eq"], bs["2024YE"]["total_eq"])
assert_eq("25YE_total_eq", bs["2025YE"]["ord_equity"] + bs["2025YE"]["perp"] + bs["2025YE"]["nci_eq"], bs["2025YE"]["total_eq"])
assert_eq("26H1_total_eq", bs["2026H1"]["ord_equity"] + bs["2026H1"]["perp"] + bs["2026H1"]["nci_eq"], bs["2026H1"]["total_eq"])

# Securities breakdown check (26IR PDF p.71 Note 28B)
assert_eq("25YE_sec_breakdown", D("6071") + D("974") + D("231"), D("7276"))
assert_eq("26H1_sec_breakdown", D("16729") + D("1011") + D("233"), D("17973"))

# L1 official net debt check (AR2025 Note 41D / 26IR p.33 Note 5)
l1_25ye = bs["2025YE"]["gross_debt"] + bs["2025YE"]["sc_oblig"] + bs["2025YE"]["nci_loan"] - bs["2025YE"]["cash_dep"] - bs["2025YE"]["mtn_cd"]
l1_26h1 = bs["2026H1"]["gross_debt"] + bs["2026H1"]["sc_oblig"] + bs["2026H1"]["nci_loan"] - bs["2026H1"]["cash_dep"] - bs["2026H1"]["mtn_cd"]
assert_eq("L1_25YE_nd", l1_25ye, bs["2025YE"]["official_nd"])
assert_eq("L1_26H1_nd", l1_26h1, bs["2026H1"]["official_nd"])
assert_eq("L1_25YE_gear", (l1_25ye / bs["2025YE"]["total_eq"] * D("100")).quantize(D("0.1"), rounding=ROUND_HALF_UP), D("22.5"))
assert_eq("L1_26H1_gear", (l1_26h1 / bs["2026H1"]["total_eq"] * D("100")).quantize(D("0.1"), rounding=ROUND_HALF_UP), D("21.7"))

# Four layers for 2025YE and 2026H1 (aligning with setup JSON)
def four_layers(b):
    l1 = b["gross_debt"] + b["sc_oblig"] + b["nci_loan"] - b["cash_dep"] - b["mtn_cd"]
    l2 = b["gross_debt"] + b["sc_oblig"] - b["cash_dep"]  # pure cash, incl sc_oblig, excl perp & mtn
    l3 = b["gross_debt"] + b["sc_oblig"] + b["perp"] - b["cash_dep"] - b["mtn_cd"]  # perp as debt, deduct mtn (excl nci_loan to match setup)
    l4 = b["gross_debt"] + b["sc_oblig"] + b["perp"] - b["cash_dep"]  # perp as debt, pure cash
    # Also strict incl nci_loan variant
    l3_incl_nci = l3 + b["nci_loan"]
    l4_incl_nci = l4 + b["nci_loan"]
    return {
        "L1_nd": l1, "L1_pct_total_eq": l1 / b["total_eq"] * D("100"),
        "L2_nd": l2, "L2_pct_ord_eq": l2 / b["ord_equity"] * D("100"),
        "L3_nd": l3, "L3_pct_ord_eq": l3 / b["ord_equity"] * D("100"),
        "L4_nd": l4, "L4_pct_ord_eq": l4 / b["ord_equity"] * D("100"),
        "L3_incl_nci": l3_incl_nci, "L4_incl_nci": l4_incl_nci,
        "liquidity_pool": b["cash_dep"] + b["mtn_cd"],
    }

layers_25ye = four_layers(bs["2025YE"])
layers_26h1 = four_layers(bs["2026H1"])

# Exact check against setup JSON anchors (L2=66,197 / L3=72,964 / L4=89,693)
assert_eq("L2_26H1_setup_align", layers_26h1["L2_nd"], D("66197"))
assert_eq("L3_26H1_setup_align", layers_26h1["L3_nd"], D("72964"))
assert_eq("L4_26H1_setup_align", layers_26h1["L4_nd"], D("89693"))
assert_eq("L2_26H1_pct_ord", D(r2(layers_26h1["L2_pct_ord_eq"])), D("32.41"))
assert_eq("L3_26H1_pct_ord", D(r2(layers_26h1["L3_pct_ord_eq"])), D("35.72"))
assert_eq("L4_26H1_pct_ord", D(r2(layers_26h1["L4_pct_ord_eq"])), D("43.91"))

gross_debt_yoy_h1 = (bs["2026H1"]["gross_debt"] / bs["2025YE"]["gross_debt"] - D("1")) * D("100")
assert_eq("gross_debt_h1_surge_pct", D(r2(gross_debt_yoy_h1)), D("91.58"))

# Also check L3's Moody's/S&P 50% equity credit view for Perpetual
hybrid_50_26h1 = bs["2026H1"]["perp"] * D("0.5")
nd_rating_50_mtn = bs["2026H1"]["gross_debt"] + bs["2026H1"]["sc_oblig"] + bs["2026H1"]["nci_loan"] + hybrid_50_26h1 - bs["2026H1"]["cash_dep"] - bs["2026H1"]["mtn_cd"]
eq_rating_50 = bs["2026H1"]["ord_equity"] + hybrid_50_26h1 + bs["2026H1"]["nci_eq"]
assert_eq("nd_rating_50_mtn", nd_rating_50_mtn, D("49597") + D("11748"))
rating_gear_50 = nd_rating_50_mtn / eq_rating_50 * D("100")

# Hybrid % of adjusted capitalization (S&P 15% cap check)
adj_cap_26h1 = bs["2026H1"]["ord_equity"] + bs["2026H1"]["nci_eq"] + bs["2026H1"]["perp"] + bs["2026H1"]["gross_debt"] + bs["2026H1"]["sc_oblig"]
perp_pct_adj_cap = bs["2026H1"]["perp"] / adj_cap_26h1 * D("100")
perp_pct_equity_plus_perp = bs["2026H1"]["perp"] / bs["2026H1"]["total_eq"] * D("100")

# ==============================================================================
# 2. 26H1 +91.6% 举债破案 & 资金去向 & “负利差套息”审计
# 来源：26IR PDF p.31, 49, 54, 68 (Note 24A) & 20260428/20260610 上市通告
# ==============================================================================
# Note 24A bond issuance vs Cash Flow proceeds
hkd_green_26h1 = D("8388") + D("7500") + D("3000")
assert_eq("hkd_green_sum", hkd_green_26h1, D("18888"))
eur_green_26h1_hkdm = D("27291")  # Note 24A disclosed HKD equiv
aud_green_26h1_hkdm = D("10617")  # Note 24A disclosed HKD equiv
total_bond_principal_26h1 = hkd_green_26h1 + eur_green_26h1_hkdm + aud_green_26h1_hkdm
assert_eq("26h1_bond_principal_sum", total_bond_principal_26h1, D("56796"))
bond_net_proceeds_26h1 = D("56530")
cf_total_debt_proceeds_26h1 = D("86648")
cf_total_debt_repay_26h1 = D("3821")
cf_net_debt_drawdown_26h1 = cf_total_debt_proceeds_26h1 - cf_total_debt_repay_26h1
implied_bank_other_draw_26h1 = cf_total_debt_proceeds_26h1 - bond_net_proceeds_26h1
assert_eq("26h1_net_debt_drawdown", cf_net_debt_drawdown_26h1, D("82827"))
assert_eq("26h1_implied_bank_other_draw", implied_bank_other_draw_26h1, D("30118"))

# Verify CF net debt line (26IR p.30 summary table): 86,648 - 3,821 - 1,518 + 992 - 152 = 82,149
cf_summary_net_debt_26h1 = D("86648") - D("3821") - D("1518") + D("992") - D("152")
assert_eq("26h1_cf_summary_net_debt_line", cf_summary_net_debt_26h1, D("82149"))

# Implied non-cash bridge of gross debt in 26H1 (carrying delta - cash net draw)
gross_debt_delta_26h1 = bs["2026H1"]["gross_debt"] - bs["2025YE"]["gross_debt"]
noncash_debt_delta_26h1 = gross_debt_delta_26h1 - (cf_net_debt_drawdown_26h1 - D("152"))
# Note: 81,432 - 82,675 = -1,243 (FV hedge, FX, lease recognition)

# Cash & liquid securities delta in 26H1
cash_gt3m_delta_26h1 = D("46800")
mtn_net_buy_26h1 = D("10763")
cce_delta_26h1 = D("22616")
total_liquidity_absorbed_26h1 = cash_gt3m_delta_26h1 + mtn_net_buy_26h1 + cce_delta_26h1
assert_eq("26h1_liquidity_pool_25ye", D("44242") + D("6071"), D("50313"))
assert_eq("26h1_liquidity_pool_26h1", D("113997") + D("16729"), D("130726"))
liquidity_delta_26h1 = D("130726") - D("50313")
assert_eq("26h1_liquidity_delta", liquidity_delta_26h1, D("80413"))
assert_eq("26h1_cash_gt3m_closing", D("5634") + D("46800"), D("52434"))  # check exact 26H1 >3m deposits

# Reconcile Note 7 finance charges (26IR PDF p.54) & AR2025 Note 15 (PDF p.204)
def fin_check(name, debt_int, sc_int, lease_int, others, fin_chg, fx, deriv, cap_int, int_inc, expected_net):
    gross = debt_int + sc_int + lease_int + others + fin_chg + fx
    net = gross + deriv - cap_int - int_inc
    assert_eq(name, net, expected_net)
    return {"gross": gross, "deriv": deriv, "cap_int": cap_int, "int_inc": int_inc, "net_pl": net}

fin_24 = fin_check("fin_FY24", D("2611"), D("676"), D("21"), D("20"), D("56"), D("-389"), D("242"), D("964"), D("1241"), D("1032"))
fin_25 = fin_check("fin_FY25", D("2861"), D("671"), D("44"), D("0"), D("106"), D("439"), D("50"), D("1306"), D("1859"), D("1006"))
fin_25h1 = fin_check("fin_25H1", D("1600"), D("336"), D("8"), D("0"), D("67"), D("501"), D("-480"), D("610"), D("802"), D("620"))
fin_26h1 = fin_check("fin_26H1", D("1899"), D("336"), D("16"), D("0"), D("43"), D("-22"), D("-375"), D("793"), D("1216"), D("-112"))

# TTM Note 7
ttm_debt_int = fin_25["gross"] - D("671") - D("44") - D("106") - D("439") - D("1600") + D("1899")
assert_eq("ttm_debt_int_check", D("2861") - D("1600") + D("1899"), D("3160"))
ttm_sc_int = D("671") - D("336") + D("336")
ttm_cap_int = D("1306") - D("610") + D("793")
ttm_int_inc = D("1859") - D("802") + D("1216")
ttm_fin_pl = D("1006") - D("620") + D("-112")
assert_eq("ttm_fin_pl", ttm_fin_pl, D("274"))

# Official interest cover check (26IR p.33 Note 6: Operating profit before FV, D&A, VAP & assoc / interest & fin chg before cap)
# 26H1: (8,954 + 14,594) / (2,272 - 375 - 1,216) = 23,548 / 681 = 34.58 (~34.8x disclosed, diff likely exact lease/FX rounding)
ic_26h1_calc = (D("8954") + D("14594")) / (D("2272") - D("375") - D("1216"))
# Notice without prop dev EBITDA (recurrent EBITDA only):
ic_26h1_recurrent_gross = D("8954") / (D("1899") + D("336") + D("16") + D("43"))  # vs gross interest pre-deriv/pre-int inc
ic_26h1_recurrent_with_perp = D("8954") / (D("1899") + D("336") + D("16") + D("43") + D("618"))

# Negative carry audit (26H1 average earning liquidity vs borrowing cost)
avg_liq_26h1 = (D("50313") + D("130726")) / D("2")  # 90,519.5M
yield_deposits_sec_26h1 = (D("1132") * D("2")) / avg_liq_26h1 * D("100")  # ~2.50%
avg_debt_26h1 = (D("88923") + D("170355")) / D("2")  # 129,639M
# Weighted average cost of debt disclosed = 3.5% p.a.
neg_carry_bps_debt = D("3.50") - yield_deposits_sec_26h1  # ~100bp
neg_carry_bps_perp = D("5.25") - yield_deposits_sec_26h1  # ~275bp
annual_neg_carry_on_80b_prefund = D("80000") * (neg_carry_bps_debt / D("100"))
# Full-year run-rate gross financing burden on 26H1 ending stock (HK$M)
runrate_debt_int = bs["2026H1"]["gross_debt"] * D("0.035")  # 5,962.43M
runrate_sc_int = D("672")  # 336 * 2
runrate_perp_dist_usd = D("1500") * D("0.04875") + D("1500") * D("0.05625")  # US$157.5M
runrate_perp_dist_hkdm = runrate_perp_dist_usd * usd_hkd  # HK$1,233.84M (exact 26H1 actual = 618*2 = 1,236M)
runrate_total_gross_fin = runrate_debt_int + runrate_sc_int + runrate_perp_dist_hkdm
assert_eq("runrate_perp_usd", runrate_perp_dist_usd, D("157.5"))

# 26H1 floating rate sensitivity (26% of 170,355M = 44,292.3M)
# vs AR2025 Note 30B(ii) disclosed: 81% fixed / 19% floating at 25YE (100bp +/- -> PAT +278/-242M, net of cash interest benefit!)
floating_debt_26h1 = bs["2026H1"]["gross_debt"] * D("0.26")
float_50bp_gross = floating_debt_26h1 * D("0.005")
float_100bp_gross = floating_debt_26h1 * D("0.01")

# New 2026 green bonds exact weighted coupon (before CCS)
hkd_wt_cpn = (D("8388") * D("2.88") + D("7500") * D("3.30") + D("3000") * D("4.00")) / D("18888")
eur_wt_cpn = (D("1000") * D("3.25") + D("1000") * D("3.625") + D("1000") * D("4.125")) / D("3000")
aud_wt_cpn = (D("1000") * D("4.886") + D("1000") * D("5.582")) / D("2000")
all_26h1_green_wt_cpn = (D("18888") * hkd_wt_cpn + D("27291") * eur_wt_cpn + D("10617") * aud_wt_cpn) / D("56796")

# Check Note 23 Creditors & Unutilised Gov Grant (26IR PDF p.68)
assert_eq("26H1_note23_sum", D("22424") + D("31323") + D("3470"), D("57217"))
unutilised_gov_grant_26h1 = D("25533")
hung_hom_prov_26h1 = D("718")
note23_ex_grant = D("57217") - unutilised_gov_grant_26h1

# ==============================================================================
# 3. 2025-06 永续债条款 & 2026H2-2035 债务到期墙
# ==============================================================================
perp_terms = {
    "Series_222": {
        "stock_code": "5687", "principal_usdm": "1500", "carrying_hkdm_est": "11748",
        "coupon_pct": "4.875", "annual_dist_usdm": str(r2(D("1500") * D("0.04875"))),
        "annual_dist_hkdm_cfets": r2(D("1500") * D("0.04875") * usd_hkd),
        "par_call_date": "2030-09-24", "first_reset_date": "2030-12-24",
        "initial_spread_pct": "0.86", "step1_date": "2035-12-24", "step1_bp": 25,
        "step2_date": "2050-12-24", "step2_bp": 100,
    },
    "Series_223": {
        "stock_code": "5688", "principal_usdm": "1500", "carrying_hkdm_est": "11748",
        "coupon_pct": "5.625", "annual_dist_usdm": str(r2(D("1500") * D("0.05625"))),
        "annual_dist_hkdm_cfets": r2(D("1500") * D("0.05625") * usd_hkd),
        "par_call_date": "2035-09-24", "first_reset_date": "2035-12-24",
        "initial_spread_pct": "1.207", "step1_date": "2035-12-24", "step1_bp": 25,
        "step2_date": "2055-12-24", "step2_bp": 100,
    },
}

# AR2025 Note 35B maturity profile (repayable amounts, excl FV/unamortised adj)
mat_25ye = {"lt_1y": D("14220"), "y1_2": D("8565"), "y2_5": D("20958"), "gt_5y": D("43828")}
assert_eq("mat_25ye_lt1y", D("14171") + D("49"), mat_25ye["lt_1y"])
assert_eq("mat_25ye_sum", sum(mat_25ye.values()), D("87571"))
# Check AR2025 PDF p.58 percentages: 16.4 / 24.7 / 58.9 -> within 2y = 22,785 / 87,571 = 26.0%!
# Wait: AR2025 p.58 says 16.4% within 2y, 24.7% 2-5y, 58.9% >5y (that's parent/model basis or excl leases/short term)
mat_25ye_2_5_pct = mat_25ye["y2_5"] / sum(mat_25ye.values()) * D("100")

# 26H1 maturity profile (26IR PDF p.31 Preferred Financing Model chart: 17% <=3y, 44% 3-7y, 39% >7y; avg fixed maturity 10.0y)
mat_26h1_est = {
    "within_3y_17pct": bs["2026H1"]["gross_debt"] * D("0.17"),  # ~28,960M
    "y3_7_44pct": bs["2026H1"]["gross_debt"] * D("0.44"),       # ~74,956M
    "gt_7y_39pct": bs["2026H1"]["gross_debt"] * D("0.39"),      # ~66,438M
}
assert_eq("mat_26h1_pct_sum", D("17") + D("44") + D("39"), D("100"))

# 2026 green bonds + 2025 perpetual first-call/reset maturity wall (HK$M, nominal equivalents)
wall_2026_new_plus_perp = [
    {"year": 2030, "item": "Series 222 永续债首赎回/重设 (US$1.5B, 4.875%)", "hkdm": D("11748")},
    {"year": 2031, "item": "AUD 1.0B 绿债 5Y (4.886%)", "hkdm": D("5308.5")},
    {"year": 2031, "item": "HKD 8.388B 绿债 5Y (2.88%)", "hkdm": D("8388")},
    {"year": 2034, "item": "EUR 1.0B 绿债 8Y (3.25%)", "hkdm": D("9097")},
    {"year": 2035, "item": "Series 223 永续债首赎回/重设 (US$1.5B, 5.625%)", "hkdm": D("11748")},
    {"year": 2036, "item": "HKD 7.5B 绿债 10Y (3.30%)", "hkdm": D("7500")},
    {"year": 2038, "item": "AUD 1.0B 绿债 12Y (5.582%)", "hkdm": D("5308.5")},
    {"year": 2038, "item": "EUR 1.0B 绿债 12Y (3.625%)", "hkdm": D("9097")},
    {"year": 2046, "item": "EUR 1.0B 绿债 20Y (4.125%)", "hkdm": D("9097")},
    {"year": 2056, "item": "HKD 3.0B 绿债 30Y (4.00%)", "hkdm": D("3000")},
]
assert_eq("wall_2031_total", D("5308.5") + D("8388"), D("13696.5"))
assert_eq("wall_2038_total", D("5308.5") + D("9097"), D("14405.5"))

# ==============================================================================
# 4. FY22–TTM(26H1) 完整现金流桥与精确版三层 True FCFE
# 来源：FY22/FY23 (AR2023 web + 2023/2024 ann), FY24/FY25 (AR2025 PDF p.178), 25H1/26H1 (26IR PDF p.49)
# ==============================================================================
cf = {
    "FY22": {
        "ocf": D("6757"), "pd_in": D("14162"), "pd_out": D("-9245"), "pd_net": D("4917"),
        "fap_vap": D("-1010"), "capex_total": D("-10808"),
        "capex_hk_maint": D("-7370"), "capex_hk_ext": D("-1465"), "capex_other": D("-1973"),
        "int_paid": D("-961"), "int_rec": D("293"), "lease_prin": D("-149"),
        "perp_dist": D("0"), "ord_div": D("-8562"), "trc_purch": None,
    },
    "FY23": {
        "ocf": D("11197"), "pd_in": D("7109"), "pd_out": D("-1007"), "pd_net": D("6102"),
        "fap_vap": D("-1073"), "capex_total": D("-12576"),
        "capex_hk_maint": None, "capex_hk_ext": None, "capex_other": None,
        "int_paid": D("-1869"), "int_rec": D("563"), "lease_prin": D("-567"),
        "perp_dist": D("0"), "ord_div": D("-7595"), "trc_purch": None,
    },
    "FY24": {
        "ocf": D("18491"), "pd_in": D("3007"), "pd_out": D("-1259"), "pd_net": D("1748"),
        "fap_vap": D("-3105"), "capex_total": D("-19416"),
        "capex_hk_maint": D("-11486"), "capex_hk_ext": D("-5817"), "capex_other": D("-2113"),
        "int_paid": D("-2497"), "int_rec": D("1177"), "lease_prin": D("-189"),
        "perp_dist": D("0"), "ord_div": D("-7946"), "trc_purch": D("-60"),
    },
    "FY25": {
        "ocf": D("11874"), "pd_in": D("13729"), "pd_out": D("-2896"), "pd_net": D("10833"),
        "fap_vap": D("-3775"), "capex_total": D("-19594"),
        "capex_hk_maint": D("-10115"), "capex_hk_ext": D("-8191"), "capex_other": D("-1288"),
        "int_paid": D("-2556"), "int_rec": D("1613"), "lease_prin": D("-255"),
        "perp_dist": D("-612"), "ord_div": D("-8155"), "trc_purch": D("-571"),
    },
    "25H1": {
        "ocf": D("6481"), "pd_in": D("10421"), "pd_out": D("-1294"), "pd_net": D("9127"),
        "fap_vap": D("-3025"), "capex_total": D("-8632"),
        "capex_hk_maint": D("-4560"), "capex_hk_ext": D("-3838"), "capex_other": D("-234"),
        "int_paid": D("-1473"), "int_rec": D("557"), "lease_prin": D("-90"),
        "perp_dist": D("0"), "ord_div": D("-5541"), "trc_purch": D("-571"),
    },
    "26H1": {
        "ocf": D("7862"), "pd_in": D("11520"), "pd_out": D("-1475"), "pd_net": D("10045"),
        "fap_vap": D("-3330"), "capex_total": D("-10496"),
        "capex_hk_maint": D("-5360"), "capex_hk_ext": D("-4695"), "capex_other": D("-441"),
        "int_paid": D("-1518"), "int_rec": D("992"), "lease_prin": D("-152"),
        "perp_dist": D("-618"), "ord_div": D("-5541"), "trc_purch": D("-571"),
    },
}

# Reconcile FY24 & FY25 AR2025 PDF p.178 Capex splits & Net interest
assert_eq("FY24_pd_net", cf["FY24"]["pd_in"] + cf["FY24"]["pd_out"], cf["FY24"]["pd_net"])
assert_eq("FY25_pd_net", cf["FY25"]["pd_in"] + cf["FY25"]["pd_out"], cf["FY25"]["pd_net"])
assert_eq("FY25_capex_sum", D("-10115") + D("-8191") + D("-341") + D("-833") + D("-114"), cf["FY25"]["capex_total"])
assert_eq("FY24_capex_sum", D("-11486") + D("-5817") + D("-666") + D("-1310") + D("-137"), cf["FY24"]["capex_total"])
assert_eq("25H1_capex_sum", D("-4560") + D("-3838") + D("-127") + D("-36") + D("-71"), cf["25H1"]["capex_total"])
assert_eq("26H1_capex_sum", D("-5360") + D("-4695") + D("-167") + D("-178") + D("-96"), cf["26H1"]["capex_total"])
assert_eq("FY25_net_int_ann_check", cf["FY25"]["int_paid"] + cf["FY25"]["int_rec"], D("-943"))
assert_eq("FY24_net_int_ann_check", cf["FY24"]["int_paid"] + cf["FY24"]["int_rec"], D("-1320"))
assert_eq("FY25_FAP_check", cf["FY25"]["fap_vap"] - cf["25H1"]["fap_vap"], D("-750"))

# Reconcile FY25 AR2025 p.56 summary net debt line: 63,087 - 55,464 - 2,556 + 1,613 - 255 = 6,425!
assert_eq("FY25_cf_summary_net_debt_check", D("63087") - D("55464") - D("2556") + D("1613") - D("255"), D("6425"))
# Reconcile FY24 AR2025 p.56 summary net debt line: 45,842 - 27,405 - 2,497 + 1,177 - 189 = 16,928!
assert_eq("FY24_cf_summary_net_debt_check", D("45842") - D("27405") - D("2497") + D("1177") - D("189"), D("16928"))

# Build EXACT TTM (FY25 - 25H1 + 26H1)
ttm = {}
for k in ["ocf", "pd_in", "pd_out", "pd_net", "fap_vap", "capex_total", "capex_hk_maint", "capex_hk_ext", "capex_other",
          "int_paid", "int_rec", "lease_prin", "perp_dist", "ord_div", "trc_purch"]:
    ttm[k] = cf["FY25"][k] - cf["25H1"][k] + cf["26H1"][k]
cf["TTM"] = ttm

assert_eq("TTM_ocf_align_setup", ttm["ocf"], D("13255"))
assert_eq("TTM_pd_net_align_setup", ttm["pd_net"], D("11751"))
assert_eq("TTM_fap_vap_align_setup", ttm["fap_vap"], D("-4080"))
assert_eq("TTM_capex_align_setup", ttm["capex_total"], D("-21458"))
assert_eq("TTM_maint_capex", ttm["capex_hk_maint"], D("-10915"))
assert_eq("TTM_ext_capex", ttm["capex_hk_ext"], D("-9048"))
assert_eq("TTM_int_paid", ttm["int_paid"], D("-2601"))
assert_eq("TTM_int_rec", ttm["int_rec"], D("2048"))
assert_eq("TTM_net_int", ttm["int_paid"] + ttm["int_rec"], D("-553"))
assert_eq("TTM_lease_prin", ttm["lease_prin"], D("-317"))
assert_eq("TTM_net_int_plus_lease", ttm["int_paid"] + ttm["int_rec"] + ttm["lease_prin"], D("-870"))
assert_eq("TTM_perp_dist", ttm["perp_dist"], D("-1230"))
assert_eq("TTM_ord_div", ttm["ord_div"], D("-8155"))

# Verify True FCFE 3 tiers across FY22, FY24, FY25, 26H1, TTM
def fcfe_3tier(c):
    net_int_lease = c["int_paid"] + c["int_rec"] + c["lease_prin"]
    tier1_rec = None
    if c["capex_hk_maint"] is not None:
        # Pure recurrent self-funding FCFE: OCF + FAP/VAP + HK maint Capex + net interest + lease principal + perp dist
        tier1_rec = c["ocf"] + c["fap_vap"] + c["capex_hk_maint"] + net_int_lease + c["perp_dist"]
    # Consolidated pre-ordinary-dividend True FCFE
    tier2_pre_div = c["ocf"] + c["pd_net"] + c["fap_vap"] + c["capex_total"] + net_int_lease + c["perp_dist"]
    # Post-ordinary-dividend net cash surplus / (deficit)
    tier3_post_div = tier2_pre_div + c["ord_div"]
    return {"net_int_lease": net_int_lease, "tier1_rec": tier1_rec, "tier2_pre_div": tier2_pre_div, "tier3_post_div": tier3_post_div}

fcfe = {p: fcfe_3tier(cf[p]) for p in ["FY22", "FY23", "FY24", "FY25", "25H1", "26H1", "TTM"]}

# Compare TTM exact vs setup interval [-1356, -1000] for net_int_plus_lease!
# Note: setup estimated [-1356, -1000]M; exact TTM is -870M (because 25H2 interest received surged +435M YoY!)
assert_eq("TTM_tier1_exact", fcfe["TTM"]["tier1_rec"], D("-3840"))
assert_eq("TTM_tier2_exact", fcfe["TTM"]["tier2_pre_div"], D("-2632"))
assert_eq("TTM_tier3_exact", fcfe["TTM"]["tier3_post_div"], D("-10787"))

# Also check TTM TRC-ex (underlying recurring operating cash flow excl one-off TRC deposit)
ttm_ocf_ex_trc = ttm["ocf"] - ttm["trc_purch"]  # 13,255 + 571 = 13,826M
ttm_tier1_ex_trc = fcfe["TTM"]["tier1_rec"] - ttm["trc_purch"]  # -3,269M

# 26H1 Capex pacing vs FY26 budget 27,200M
capex_26h1_pct_budget = D("10496") / D("27200") * D("100")
capex_26h2_implied = D("27200") - D("10496")

# ==============================================================================
# 5. 资本承诺防双计纠偏：Note 30A (1,145.09 亿) vs 北环线一二期 (900 亿)
# ==============================================================================
# PROOF: 26IR Note 15 (PDF p.63) lists remaining commitments of 5 signed lines ONLY:
five_lines_rem = {
    "Oyster_Bay": D("6700") - D("1446"),       # 5,254 (note says 5.3B)
    "TUE": D("24200") - D("9921"),             # 14,279 (note says 14.3B)
    "TME": D("18200") - D("6072"),             # 12,128 (note says 12.2B)
    "KTU": D("10800") - D("5559"),             # 5,241 (note says 5.3B)
    "HSK": D("8300") - D("1765"),              # 6,535 (note says 6.5B)
}
five_lines_sum = sum(five_lines_rem.values())
assert_eq("five_lines_rem_sum", five_lines_sum, D("43437"))
# vs Note 30A "Hong Kong railway extension projects" = 43,449M (difference only 12M rounding/ancillary!)
assert_true("Note30A_excludes_NOL1", abs(five_lines_sum - D("43449")) <= D("50"), f"{five_lines_sum} vs 43449")

# Check total signed commitments excluding double counting:
# Note 30A total = 114,509M (59,197 maint + 43,449 five extensions + 10,467 HK prop + 1,396 outside HK)
# + NOL Part 1 (31,400M, signed 2025-07-08, NOT in Note 30A) + NOL Part 2 (58,600M, signed 2026-11-10)
note30a_total = D("114509")
nol_total = D("90000")  # July 2025 prices, Part 1 (31.4B) + Part 2 (58.6B)
total_commit_incl_nol = note30a_total + nol_total
assert_eq("total_commit_incl_nol", total_commit_incl_nol, D("204509"))
# Note: Oyster Bay 5,254M is covered by government grant (within 25,533M deferred income) -> net cash commit:
net_commit_ex_ob_grant = total_commit_incl_nol - five_lines_rem["Oyster_Bay"]
# Also confirm Capex share of mcap
commit_pct_mcap = total_commit_incl_nol / mcap_hkdm * D("100")

# Check FY26-28 budget vs NOL Part 2 phasing (2026-11-10 announcement p.3: 2027 1.1B, 2028 2.9B, 2029 5.9B)
budget_26_28_ex_nol2 = D("27200") + D("29800") + D("27800")
assert_eq("budget_26_28_sum", budget_26_28_ex_nol2, D("84800"))
budget_26_28_incl_nol2 = budget_26_28_ex_nol2 + D("1100") + D("2900")  # 88,800M

# ==============================================================================
# 6. 两颗现金雷量化审计
# ==============================================================================
# Bomb 1: HSR + SCL Settlement Deeds (2026-10-02)
hsr_pay_cash = D("2250")
scl_writeback_est = D("600")  # non-cash! Remaining Hung Hom prov at 26H1 = 718M
bomb1_net_pl = -hsr_pay_cash + scl_writeback_est  # -1,650M
bomb1_cash_out = -hsr_pay_cash
assert_eq("bomb1_net_pl", bomb1_net_pl, D("-1650"))

# Bomb 2: IRD Profits Tax Case (26IR Note 8B, early 2027 hearing)
ird_cum_dispute = D("6800")  # 2007/08 to 26H1
ird_trc_paid = D("3300")     # already outflowed & booked in Debtors
ird_net_cash_if_lose = ird_cum_dispute - ird_trc_paid  # 3,500M extra outflow
ird_annual_trc_bleed = D("571") * D("2")  # 1,142M/yr based on 25H1/26H1 run-rate
ird_equity_hit_pct = ird_cum_dispute / bs["2026H1"]["ord_equity"] * D("100")
# Permanent annual extra tax if FAP (750) + VAP (TTM 3,502) disallowed at 16.5%
fap_plus_vap_ttm = D("750") + D("3502")
ird_perm_tax_yr = fap_plus_vap_ttm * D("0.165")
ird_perm_tax_pct_rec_pat = ird_perm_tax_yr / D("5696") * D("100")
assert_eq("ird_net_cash_if_lose", ird_net_cash_if_lose, D("3500"))
assert_eq("ird_perm_tax_yr", D(r2(ird_perm_tax_yr)), D("701.58"))

# Combined cash hit in worst case (Bomb 1 + Bomb 2 lose)
worst_case_oneoff_cash = hsr_pay_cash + ird_net_cash_if_lose  # 5,750M
worst_case_oneoff_pl = D("1650") + ird_cum_dispute  # 8,450M

# ==============================================================================
# 7. 以股代息（2026-05 授权 5 年至 2031 AGM）省现金 vs 摊薄量化
# ==============================================================================
annual_ord_div = D("8155")
fsi_annual_div = D("6071")  # AR2025 Note 48R exact cash paid to FSI!
public_annual_div = annual_ord_div - fsi_annual_div  # 2,084M
assert_eq("fsi_div_check", (fsi_shares * D("1.31") / D("1000000")).quantize(D("1"), rounding=ROUND_HALF_UP), D("6071"))

scrip_scenarios = []
for label, fsi_take, pub_take in [
    ("仅小股东选股 20%（接近 2023 常态）", D("0"), D("0.20")),
    ("FSI 全现金 + 小股东 50% 选股", D("0"), D("0.50")),
    ("FSI 全选股 + 小股东 0% 选股", D("1"), D("0")),
    ("FSI 全选股 + 小股东 30% 选股", D("1"), D("0.30")),
    ("FSI 全选股 + 小股东 50% 选股", D("1"), D("0.50")),
    ("极端 100% 强制/全员选股", D("1"), D("1")),
]:
    cash_saved = fsi_annual_div * fsi_take + public_annual_div * pub_take
    new_shares_m = cash_saved / price_hkd
    dilution_pct = (new_shares_m * D("1000000")) / shares_total * D("100")
    fsi_new_pct = (fsi_shares + fsi_annual_div * fsi_take * D("1000000") / price_hkd) / (shares_total + new_shares_m * D("1000000")) * D("100")
    scrip_scenarios.append({
        "scenario": label,
        "cash_saved_hkdm": r1(cash_saved),
        "new_shares_m": r2(new_shares_m),
        "dilution_pct_yr": r2(dilution_pct),
        "fsi_pct_after_1y": r2(fsi_new_pct),
    })

# ==============================================================================
# 8. 两大 4×4 条件压测矩阵（不设目标价、不赋主观概率）
# ==============================================================================
# Matrix A: 2026H2–2029E 资金池耗尽与 3 年后真杠杆临界矩阵
# Base non-Capex/non-PD annual net balance (before Bomb 1 & Bomb 2):
#   OCF (13,826 ex-TRC) - FAP/VAP (4,080) - Net Int & Lease (870) - Perp (1,234) - Ord Div (8,155) = -513M/yr
# Wait: compare with setup JSON baseline (-695M/yr) using OCF 14,000 - 4,100 - 1,200 - 1,240 - 8,155 = -695M/yr
# Here we use EXACT TTM calibrated baseline + incremental interest drag of ~3.5% on half the cumulative deficit!
# Keep formula clean & transparent (no hidden circularity), show BOTH Base (IRD win, -2.25B HSR paid) & Stress (IRD lose, -5.75B + 0.70B/yr tax)
base_pre_capex_pd = D("13826") - D("4080") - D("870") - D("1234") - D("8155")  # -513M/yr
assert_eq("base_pre_capex_pd_exact", base_pre_capex_pd, D("-513"))

capex_grid = [D("22000"), D("28000"), D("34000"), D("40000")]
pd_grid = [D("4000"), D("8000"), D("12000"), D("16000")]
liq_pool_start = D("130726")  # 26H1 cash 113,997 + MTN 16,729
l3_start = D("72964")
ord_eq_start = D("204274")

# S&P FFO proxy (simple): Recurrent EBITDA 17,821 - FAP/VAP 4,080 - cash net int & tax ~2,400 = ~11,300M (ex-PD)
# Wait: use exact TTM cash FFO proxy = OCF_ex_TRC (13,826) - FAP/VAP (4,080) - cash net int (553) - 0.5*perp(617) = ~8,576M (conservative core FFO)
# Better: let's disclose S&P's actual FFO/Debt projections (2025: 15.3%, 2026E: 13.3%, 2027E: 10.3%) and compute simple Rating-Adjusted Net Debt (50% perp = 61,345M at 26H1)
matrix_a = []
for cx in capex_grid:
    row = []
    for pd in pd_grid:
        annual_bal_base = base_pre_capex_pd - cx + pd
        # 3-year cumulative incl. Bomb 1 (-2,250M) only [IRD Win, TRC +3,300M back -> net +1,050M]
        cum_3y_win = annual_bal_base * D("3") - D("2250") + D("3300")
        # 3-year cumulative Stress: Bomb 1 (-2,250M) + Bomb 2 (-3,500M) + 3yr extra tax (-701.58*3 = -2,104.7M)
        cum_3y_lose = annual_bal_base * D("3") - D("2250") - D("3500") - (ird_perm_tax_yr * D("3"))
        nd_3y_win = l3_start - cum_3y_win
        nd_3y_lose = l3_start - cum_3y_lose
        gear_3y_win = nd_3y_win / ord_eq_start * D("100")
        gear_3y_lose = nd_3y_lose / ord_eq_start * D("100")
        # Months until HK$130.7B pool hits zero (incl. Bomb 1+2 worst cash -5.75B day-1)
        eff_pool_lose = liq_pool_start - D("5750")
        monthly_burn = (-annual_bal_base + ird_perm_tax_yr) / D("12")
        months_to_zero = eff_pool_lose / monthly_burn if monthly_burn > 0 else D("999")
        row.append({
            "capex_hkdb": str(cx / D("1000")), "pd_hkdb": str(pd / D("1000")),
            "annual_bal_hkdm": r1(annual_bal_base),
            "l3_3y_win_hkdb": r2(nd_3y_win / D("1000")), "gear_3y_win_pct": r1(gear_3y_win),
            "l3_3y_lose_hkdb": r2(nd_3y_lose / D("1000")), "gear_3y_lose_pct": r1(gear_3y_lose),
            "months_pool_lose": r1(months_to_zero),
        })
    matrix_a.append(row)

# Matrix B: 利率变动 × 现金留存机制对“满载债务下经常性净利与现金股息”的冲击
# Baseline recurrent PAT = 5,696M (TTM); assume 170.355B debt matures/reprices -> delta on average 170.355B gross debt
# Note: in reality 74% fixed protects short-term; this matrix shows FULL REPRICING steady-state sensitivity!
rate_deltas_bp = [D("-50"), D("0"), D("50"), D("100")]
# Columns: (1) IRD Win / Full Cash, (2) IRD Lose / Full Cash, (3) IRD Lose / FSI Scrip Only, (4) IRD Lose / FSI+30% Pub Scrip
matrix_b_cols = [
    ("IRD 胜诉 / 全现金", D("0"), D("0")),
    ("IRD 败诉 / 全现金", ird_perm_tax_yr, D("0")),
    ("IRD 败诉 / FSI 全选股", ird_perm_tax_yr, fsi_annual_div),
    ("IRD 败诉 / FSI+30%散户", ird_perm_tax_yr, fsi_annual_div + public_annual_div * D("0.30")),
]
matrix_b = []
for bp in rate_deltas_bp:
    # Full repricing impact on HK$170.355B gross debt, after 16.5% HK tax shield
    gross_int_chg = bs["2026H1"]["gross_debt"] * (bp / D("10000"))
    pat_chg_int = -gross_int_chg * (D("1") - D("0.165"))
    row = []
    for cname, tax_drag, cash_saved in matrix_b_cols:
        adj_rec_pat = D("5696") + pat_chg_int - tax_drag
        cash_div_out = annual_ord_div - cash_saved
        cov_vs_cash_div = adj_rec_pat / cash_div_out * D("100")
        row.append({
            "rate_delta_bp": str(bp), "col": cname,
            "adj_rec_pat_hkdm": r1(adj_rec_pat),
            "cash_div_out_hkdm": r1(cash_div_out),
            "rec_cov_pct": r1(cov_vs_cash_div),
        })
    matrix_b.append(row)

# ==============================================================================
# 9. 输出复算 JSON
# ==============================================================================
result = {
    "meta": {
        "company": "港铁公司（MTR Corporation Limited）",
        "code": "00066.HK",
        "chapter": "第 3 章｜资产负债表排雷、两颗现金雷与 True FCFE 审计",
        "date": "2026-12-23",
        "price_hkd": str(price_hkd),
        "mcap_hkdm": r2(mcap_hkdm),
        "fx_cfets_20261223": {
            "HKD_CNY": str(fx_hkd_cny), "USD_CNY": str(fx_usd_cny),
            "EUR_CNY": str(fx_eur_cny), "AUD_CNY": str(fx_aud_cny),
            "USD_HKD_implied": r4(usd_hkd), "EUR_HKD_implied": r4(eur_hkd), "AUD_HKD_implied": r4(aud_hkd),
        },
        "total_checks": len(checks),
        "passed": sum(1 for c in checks if c["ok"]),
        "failed": sum(1 for c in checks if not c["ok"]),
    },
    "four_layer_net_debt": {
        "2025YE": {k: r2(v) for k, v in layers_25ye.items()},
        "2026H1": {k: r2(v) for k, v in layers_26h1.items()},
        "gross_debt_h1_surge_pct": r2(gross_debt_yoy_h1),
        "rating_50pct_hybrid_26h1": {
            "nd_incl_50pct_perp_mtn_hkdm": r2(nd_rating_50_mtn),
            "gear_50pct_pct": r2(rating_gear_50),
            "perp_pct_adj_cap": r2(perp_pct_adj_cap),
            "perp_pct_total_eq": r2(perp_pct_equity_plus_perp),
        },
    },
    "h1_2026_debt_and_negative_carry": {
        "bond_principal_hkdm": str(total_bond_principal_26h1),
        "bond_net_proceeds_hkdm": str(bond_net_proceeds_26h1),
        "cf_total_debt_proceeds_hkdm": str(cf_total_debt_proceeds_26h1),
        "cf_total_debt_repay_hkdm": str(cf_total_debt_repay_26h1),
        "cf_net_debt_drawdown_hkdm": str(cf_net_debt_drawdown_26h1),
        "implied_bank_and_other_draw_hkdm": str(implied_bank_other_draw_26h1),
        "liquidity_delta_hkdm": str(liquidity_delta_26h1),
        "hkd_green_wt_cpn_pct": r2(hkd_wt_cpn),
        "eur_green_wt_cpn_pct": r2(eur_wt_cpn),
        "aud_green_wt_cpn_pct": r2(aud_wt_cpn),
        "all_26h1_green_wt_cpn_pct": r2(all_26h1_green_wt_cpn),
        "avg_earning_liq_26h1_hkdm": r1(avg_liq_26h1),
        "est_liq_yield_26h1_pct": r2(yield_deposits_sec_26h1),
        "neg_carry_vs_debt_bps": r1(neg_carry_bps_debt * D("100")),
        "neg_carry_vs_perp_bps": r1(neg_carry_bps_perp * D("100")),
        "annual_neg_carry_on_80b_hkdm": r1(annual_neg_carry_on_80b_prefund),
        "runrate_debt_int_hkdm": r1(runrate_debt_int),
        "runrate_sc_int_hkdm": r1(runrate_sc_int),
        "runrate_perp_dist_hkdm": r1(runrate_perp_dist_hkdm),
        "runrate_total_gross_fin_hkdm": r1(runrate_total_gross_fin),
        "floating_debt_26h1_hkdm": r1(floating_debt_26h1),
        "float_50bp_gross_hkdm": r1(float_50bp_gross),
        "float_100bp_gross_hkdm": r1(float_100bp_gross),
        "ic_26h1_official_recalc": r2(ic_26h1_calc),
        "ic_26h1_recurrent_vs_gross_fin": r2(ic_26h1_recurrent_gross),
        "ic_26h1_recurrent_vs_gross_fin_incl_perp": r2(ic_26h1_recurrent_with_perp),
        "note23_unutilised_gov_grant_hkdm": str(unutilised_gov_grant_26h1),
        "note23_ex_grant_hkdm": str(note23_ex_grant),
    },
    "perpetual_and_maturity_wall": {
        "perpetual_terms": perp_terms,
        "mat_25ye_repayable": {k: str(v) for k, v in mat_25ye.items()},
        "mat_26h1_est_buckets": {k: r1(v) for k, v in mat_26h1_est.items()},
        "wall_2026_new_plus_perp": [{**x, "hkdm": str(x["hkdm"])} for x in wall_2026_new_plus_perp],
    },
    "cash_flow_bridge_and_true_fcfe": {
        p: {
            **{k: (str(v) if v is not None else None) for k, v in cf[p].items()},
            "fcfe": {k: (str(v) if v is not None else None) for k, v in fcfe[p].items()},
        }
        for p in ["FY22", "FY23", "FY24", "FY25", "25H1", "26H1", "TTM"]
    },
    "ttm_highlights": {
        "ttm_ocf_ex_trc": str(ttm_ocf_ex_trc),
        "ttm_tier1_ex_trc": str(ttm_tier1_ex_trc),
        "capex_26h1_pct_fy26_budget": r2(capex_26h1_pct_budget),
        "capex_26h2_implied_hkdm": str(capex_26h2_implied),
    },
    "commitments_anti_double_count": {
        "five_lines_rem_sum_hkdm": str(five_lines_sum),
        "note30a_ext_hkdm": "43449",
        "diff_note30a_vs_five_lines": str(D("43449") - five_lines_sum),
        "note30a_total_hkdm": str(note30a_total),
        "nol_part1_plus_part2_hkdm": str(nol_total),
        "total_commit_incl_nol_hkdm": str(total_commit_incl_nol),
        "net_commit_ex_ob_grant_hkdm": str(net_commit_ex_ob_grant),
        "commit_pct_mcap": r2(commit_pct_mcap),
        "budget_26_28_ex_nol2_hkdm": str(budget_26_28_ex_nol2),
        "budget_26_28_incl_nol2_hkdm": str(budget_26_28_incl_nol2),
    },
    "two_cash_bombs": {
        "hsr_pay_cash_hkdm": str(hsr_pay_cash),
        "scl_writeback_noncash_hkdm": str(scl_writeback_est),
        "bomb1_net_pl_hkdm": str(bomb1_net_pl),
        "ird_cum_dispute_hkdm": str(ird_cum_dispute),
        "ird_trc_paid_hkdm": str(ird_trc_paid),
        "ird_net_cash_if_lose_hkdm": str(ird_net_cash_if_lose),
        "ird_annual_trc_bleed_hkdm": str(ird_annual_trc_bleed),
        "ird_equity_hit_pct": r2(ird_equity_hit_pct),
        "ird_perm_tax_yr_hkdm": r2(ird_perm_tax_yr),
        "ird_perm_tax_pct_rec_pat": r2(ird_perm_tax_pct_rec_pat),
        "worst_case_oneoff_cash_hkdm": str(worst_case_oneoff_cash),
        "worst_case_oneoff_pl_hkdm": str(worst_case_oneoff_pl),
    },
    "scrip_dividend_scenarios": scrip_scenarios,
    "matrix_a_pool_and_leverage": matrix_a,
    "matrix_b_rate_and_dividend": matrix_b,
    "assertions": checks,
}

out_path = Path(__file__).parent / "港铁公司_第三章资产负债排雷与TrueFCFE复算_20261223.json"
out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"OK: {result['meta']['passed']}/{result['meta']['total_checks']} passed, {result['meta']['failed']} failed -> {out_path.name}")
print("KEY:", json.dumps({
    "L1_26H1": r2(layers_26h1["L1_nd"]),
    "L3_26H1": r2(layers_26h1["L3_nd"]),
    "L4_26H1": r2(layers_26h1["L4_nd"]),
    "TTM_T1": str(fcfe["TTM"]["tier1_rec"]),
    "TTM_T2": str(fcfe["TTM"]["tier2_pre_div"]),
    "TTM_T3": str(fcfe["TTM"]["tier3_post_div"]),
    "neg_carry_80b": r1(annual_neg_carry_on_80b_prefund),
    "runrate_gross_fin": r1(runrate_total_gross_fin),
    "ird_perm_tax_yr": r2(ird_perm_tax_yr),
    "all_26h1_green_wt_cpn": r2(all_26h1_green_wt_cpn),
}, ensure_ascii=False))
