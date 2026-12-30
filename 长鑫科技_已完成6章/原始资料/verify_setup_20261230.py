# -*- coding: utf-8 -*-
"""
长鑫科技 (688825.SH) 立项复算与口径校验脚本
Valuation & Audit Date: 2026-12-29 (frozen full-day close & CFETS 2026-12-29 09:15 midpoint)
Pure Python standard library + 28-digit Decimal arithmetic. Zero third-party dependencies.
Outputs: 长鑫科技_立项复算_20261230.json
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MARKET_PATH = os.path.join(BASE_DIR, "market_20261229.json")
OUT_PATH = os.path.join(BASE_DIR, "长鑫科技_立项复算_20261230.json")


def D(x):
    return Decimal(str(x))


def q(val, digits="0.01"):
    return str(val.quantize(D(digits), rounding=ROUND_HALF_UP))


def qf(val, digits="0.0001"):
    return float(val.quantize(D(digits), rounding=ROUND_HALF_UP))


YI = D("100000000")   # 1 亿元 = 1e8 元
WAN = D("10000")      # 1 万元 = 1e4 元

checks = {"passed": 0, "failed": 0, "failures": []}


def check_eq(name, actual, expected, tol=D("0.01")):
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


with open(MARKET_PATH, "r", encoding="utf-8") as fh:
    market = json.load(fh)

# ==============================================================================
# 1. FROZEN MARKET ANCHOR (2026-12-29) & FX RATES
# ==============================================================================
fx_raw = market["cfets_frozen_20261229_0915"]["rates"]
usd_cny = D(fx_raw["USD/CNY"])
hkd_cny = D(fx_raw["HKD/CNY"])
eur_cny = D(fx_raw["EUR/CNY"])
jpy100_cny = D(fx_raw["100JPY/CNY"])
cny_krw = D(fx_raw["CNY/KRW"])

check_eq("CFETS_USD_CNY", usd_cny, D("6.7002"), D("1e-6"))
check_eq("CFETS_HKD_CNY", hkd_cny, D("0.85475"), D("1e-6"))
check_eq("CFETS_EUR_CNY", eur_cny, D("7.1413"), D("1e-6"))
check_eq("CFETS_100JPY_CNY", jpy100_cny, D("4.1174"), D("1e-6"))
check_eq("CFETS_CNY_KRW", cny_krw, D("200.03"), D("1e-4"))

cs = market["cxmt_688825_summary"]
ipo_price = D("8.66")
px = D(cs["close_20261229"])
px_prev = D(cs["prev_close_20261228"])
high_intraday = D(cs["intraday_high"]["price"])
low_intraday = D(cs["intraday_low"]["price"])
low_close = D(cs["close_low"]["price"])

check_eq("CXMT_close_20261229", px, D("36.67"), D("1e-4"))
check_eq("CXMT_prev_close_20261228", px_prev, D("36.44"), D("1e-4"))
check_eq("CXMT_intraday_high", high_intraday, D("61.80"), D("1e-4"))
check_eq("CXMT_intraday_low", low_intraday, D("32.17"), D("1e-4"))
check_eq("CXMT_close_low", low_close, D("32.69"), D("1e-4"))
check_true("CXMT_trading_days_pos", int(cs["trading_days_since_ipo"]) >= 100, str(cs["trading_days_since_ipo"]))

gain_vs_ipo_pct = (px / ipo_price - D("1")) * D("100")
drawdown_from_high_pct = (px / high_intraday - D("1")) * D("100")
rebound_from_low_pct = (px / low_intraday - D("1")) * D("100")
check_eq("Gain_vs_IPO_pct", gain_vs_ipo_pct, D("323.44"), D("0.05"))
check_eq("Drawdown_from_high_pct", drawdown_from_high_pct, D("-40.66"), D("0.05"))
check_eq("Rebound_from_low_pct", rebound_from_low_pct, D("13.99"), D("0.05"))

# ==============================================================================
# 2. SHARE CAPITAL, IPO PROCEEDS & BUYBACK (2026-12-25)
# ==============================================================================
sh_pre = D("60192797469")         # 发行前总股本 (25YE / 26H1)
sh_ipo_init = D("6688088608")     # 初始公开发行股数
sh_greenshoe = D("1003213000")    # 超额配售选择权全额行使新增股数
sh_ipo_tot = sh_ipo_init + sh_greenshoe
sh_total = sh_pre + sh_ipo_tot

check_eq("IPO_total_shares", sh_ipo_tot, D("7691301608"), D("0"))
check_eq("Total_shares_post_greenshoe", sh_total, D("67884099077"), D("0"))
check_eq("IPO_pct_of_total", sh_ipo_tot / sh_total * D("100"), D("11.33"), D("0.01"))

# First buyback on 2026-12-25 (20261226_首次回购公告)
bb_shares = D("13520360")
bb_cash_yuan = D("499999972.65")
bb_avg_px = bb_cash_yuan / bb_shares
sh_ex_bb = sh_total - bb_shares
check_eq("Buyback_pct_of_total", bb_shares / sh_total * D("100"), D("0.0199"), D("0.001"))
check_eq("Buyback_avg_price", bb_avg_px, D("36.9813"), D("0.001"))
check_true("Buyback_within_range", D("36.53") <= bb_avg_px <= D("37.41"), str(bb_avg_px))

# IPO proceeds (20260829_超额配售选择权实施结果公告 p.2, 20260929_置换公告 p.2)
# Exact values in 万元 per announcement
ipo_gross_wan = D("6660667.19")
ipo_fee_wan = D("29627.82")
ipo_net_wan = D("6631039.38")
ipo_planned_wan = D("2950000.00")
ipo_overfund_wan = D("3681039.38")
# Note 0.01 万元 rounding tail in official table
check_eq("IPO_net_recon_wan", ipo_gross_wan - ipo_fee_wan, ipo_net_wan, D("0.02"))
check_eq("IPO_overfund_recon_wan", ipo_net_wan - ipo_planned_wan, ipo_overfund_wan, D("0.01"))

# Replacement (20260929_置换公告) & Overfund allocation (20260929_超募新项目公告)
replace_proj_wan = D("91897.33") + D("484704.23") + D("66659.97")
check_eq("IPO_replace_proj_wan", replace_proj_wan, D("643261.53"), D("0.01"))
replace_fee_wan = D("1468.40") + D("115.09") + D("291.89")
check_eq("IPO_replace_fee_wan", replace_fee_wan, D("1875.38"), D("0.01"))

overfund_rd_yi = D("130.00")          # 技术研发项目 (总投 241 亿)
overfund_test_yi = D("50.00")         # 存储器晶圆后道测试基地二期 (总投 108 亿)
overfund_alloc_yi = overfund_rd_yi + overfund_test_yi
overfund_remain_yi = ipo_overfund_wan / WAN - overfund_alloc_yi
check_eq("Overfund_allocated_yi", overfund_alloc_yi, D("180.00"), D("0.001"))
check_eq("Overfund_remaining_yi", overfund_remain_yi, D("188.1039"), D("0.01"))

# Market cap & pro forma equity
mcap_yuan = px * sh_total
mcap_yi = mcap_yuan / YI
mcap_usd_yi = mcap_yi / usd_cny
mcap_ex_bb_yi = (px * sh_ex_bb) / YI

eq_parent_26q3_yuan = D("256876312185.38")
eq_parent_26q3_yi = eq_parent_26q3_yuan / YI
eq_parent_pf_yi = eq_parent_26q3_yi - bb_cash_yuan / YI
bvps_26q3 = eq_parent_26q3_yuan / sh_total
bvps_pf = (eq_parent_26q3_yuan - bb_cash_yuan) / sh_ex_bb
pb_26q3 = px / bvps_26q3
pb_pf = px / bvps_pf

check_eq("Mcap_20261229_yi", mcap_yi, D("24893.10"), D("0.05"))
check_eq("Mcap_USD_yi", mcap_usd_yi, D("3715.28"), D("0.5"))
check_eq("BVPS_26Q3", bvps_26q3, D("3.7840"), D("0.001"))
check_eq("PB_26Q3", pb_26q3, D("9.6907"), D("0.01"))
check_eq("BVPS_pf_post_bb", bvps_pf, D("3.7774"), D("0.001"))
check_eq("PB_pf_post_bb", pb_pf, D("9.7077"), D("0.01"))

# Buyback plan 25~50 亿元 (20261216_回购报告书)
bb_plan_low_yi = D("25.00")
bb_plan_high_yi = D("50.00")
check_eq("BB_high_pct_of_mcap", bb_plan_high_yi / mcap_yi * D("100"), D("0.2009"), D("0.002"))
check_eq("BB_high_pct_of_26q3_cash", bb_plan_high_yi / D("2851.6479585374") * D("100"), D("1.7534"), D("0.01"))

# ==============================================================================
# 3. EXACT LOCKUP SCHEDULE (126 RESTRICTED ENTRIES, 0 ERROR)
# ==============================================================================
# Parsed directly from 20260829_关于超额配售选择权实施结果的公告.pdf p.3-9 (unit: 万股)
lockup_buckets_wan = {
    "6M_2027-01-27_offline": D("152119.7917"),
    "12M_2027-07-27_preipo_and_ssf": D("2227704.5440"),
    "12M_or_acq36M_ali_guangzhou": D("248685.2212"),
    "18M_2028-01-27_strategic": D("35635.1027"),
    "24M_2028-07-27_sponsor_followup": D("23094.6882"),
    "30M_2029-01-27_guotiao2": D("1154.7344"),
    "36M_2029-07-27_major_and_esop": D("3649711.9284"),
}
restricted_sum_wan = sum(lockup_buckets_wan.values())
free_float_offline_wan = D("65193.5471")
free_float_online_wan = D("385110.3500")
free_float_wan = free_float_offline_wan + free_float_online_wan

check_eq("Restricted_sum_wan", restricted_sum_wan, D("6338106.0106"), D("0.0001"))
check_eq("Free_float_wan", free_float_wan, D("450303.8971"), D("0.0001"))
check_eq("Float_plus_restricted_total", (restricted_sum_wan + free_float_wan) * WAN, sh_total, D("1"))
check_eq("Free_float_pct", free_float_wan / (sh_total / WAN) * D("100"), D("6.6334"), D("0.01"))
check_eq("Unlock_6M_vs_float_pct", lockup_buckets_wan["6M_2027-01-27_offline"] / free_float_wan * D("100"), D("33.78"), D("0.05"))
check_eq("Unlock_12M_vs_float_mult", lockup_buckets_wan["12M_2027-07-27_preipo_and_ssf"] / free_float_wan, D("4.9471"), D("0.01"))
cum_float_after_12m_wan = free_float_wan + lockup_buckets_wan["6M_2027-01-27_offline"] + lockup_buckets_wan["12M_2027-07-27_preipo_and_ssf"]
check_eq("Float_after_12M_pct", cum_float_after_12m_wan / (sh_total / WAN) * D("100"), D("41.69"), D("0.05"))

# Verify exact Top 10 shareholders (2026-12-05 record date, unchanged from 26Q3)
top10_locked = [
    ("合肥清辉集电", D("13043754927")),
    ("合肥长鑫集成", D("7047835098")),
    ("大基金二期", D("5256073841")),
    ("合肥集鑫", D("5037363842")),
    ("安徽省投", D("4760494499")),
    ("阿里云计算", D("2319202025")),
    ("合肥产投壹号", D("1111114120")),
    ("兆易创新", D("1085672415")),
    ("招银云亭", D("952098900")),
    ("和谐健康", D("901314180")),
    ("北京峰益", D("901314180")),
    ("合肥建长", D("901314180")),
]
top12_sum = sum(v for _, v in top10_locked)
check_eq("Top12_pct_of_total", top12_sum / sh_total * D("100"), D("63.81"), D("0.05"))
gigadevice_sh = D("1085672415")
gigadevice_stake_yi = gigadevice_sh * px / YI
check_eq("GigaDevice_CXMT_stake_yi", gigadevice_stake_yi, D("398.12"), D("0.05"))
# GigaDevice own mcap on 2026-12-29 (703,971,427 shares from RPT notice p.3 × 198.50)
gd_total_sh_rpt = D("703971427")
gd_px29 = D(market["peers_tencent_20261229"]["603986.SH"]["close_20261229"])
gd_mcap_yi = gd_total_sh_rpt * gd_px29 / YI
gd_cxmt_share_of_mcap_pct = gigadevice_stake_yi / gd_mcap_yi * D("100")
check_eq("GigaDevice_close_20261229", gd_px29, D("198.50"), D("0.01"))

# ==============================================================================
# 4. MULTI-PERIOD INCOME STATEMENT & QUARTERLY BRIDGE (EXACT YUAN)
# ==============================================================================
# Sources: 招股说明书 p.208 (FY23-FY25), p.303 (26Q1/25Q1), 2026H1 p.66-67, 2026Q3 p.1-2, 9-10
is_data = {
    "FY23": {
        "rev": D("9087147184.13"),
        "cost": D("9262565994.86"),
        "rd_exp": D("4520470733.55"),
        "rd_total": D("4670470700.00"),
        "mgmt": D("2274677309.15"),
        "sell": D("171096520.18"),
        "fin": D("1934447982.46"),
        "int_exp": D("2340681058.31"),
        "other_inc": D("1642025997.38"),
        "inv_inc": D("-17882097.25"),
        "fv_chg": D("-343729.81"),
        "impair_asset": D("-11779279013.44"),
        "impair_credit": D("-2841558.29"),
        "ebt": D("-19223099295.72"),
        "tax": D("1787036.03"),
        "ni_tot": D("-19224886331.75"),
        "ni_parent": D("-16339777193.36"),
        "ni_mi": D("-2885109138.39"),
        "ni_ded": D("-16752003800.00"),
        "ebitda": D("-4762168900.00"),
    },
    "FY24": {
        "rev": D("24178248674.03"),
        "cost": D("22829536568.89"),
        "rd_exp": D("4607283459.75"),
        "rd_total": D("6341291300.00"),
        "mgmt": D("2358314546.15"),
        "sell": D("223974021.91"),
        "fin": D("2204283035.62"),
        "int_exp": D("2669163046.07"),
        "other_inc": D("1800301838.28"),
        "inv_inc": D("104943374.82"),
        "fv_chg": D("-177617694.63"),
        "impair_asset": D("-2464124303.95"),
        "impair_credit": D("-8673598.99"),
        "ebt": D("-9048657128.32"),
        "tax": D("2343308.87"),
        "ni_tot": D("-9051000437.19"),
        "ni_parent": D("-7144887248.88"),
        "ni_mi": D("-1906113188.31"),
        "ni_ded": D("-7870032300.00"),
        "ebitda": D("9844539800.00"),
    },
    "FY25": {
        "rev": D("61799321546.81"),
        "cost": D("36465406329.12"),
        "rd_exp": D("9593254617.13"),
        "rd_total": D("9593254600.00"),
        "mgmt": D("6630922259.23"),
        "sell": D("337127224.35"),
        "fin": D("2953752257.00"),
        "int_exp": D("2989197168.22"),
        "other_inc": D("2690659755.13"),
        "inv_inc": D("-68122701.90"),
        "fv_chg": D("371531398.20"),
        "impair_asset": D("-754660087.34"),
        "impair_credit": D("886271.19"),
        "ebt": D("7701117781.22"),
        "tax": D("556880633.23"),
        "ni_tot": D("7144237147.99"),
        "ni_parent": D("1874859379.01"),
        "ni_mi": D("5269377768.98"),
        "ni_ded": D("5315886200.00"),
        "ebitda": D("37776776400.00"),
    },
    "25H1": {
        "rev": D("15437924611.51"),
        "cost": D("13430877836.86"),
        "rd_exp": D("3660728016.75"),
        "ebt": D("-4086539257.89"),
        "tax": D("979318.09"),
        "ni_tot": D("-4087518575.98"),
        "ni_parent": D("-2332058185.65"),
        "ni_mi": D("-1755460390.33"),
        "ni_ded": D("-2386538410.69"),
    },
    "9M25": {
        "rev": D("32083668103.24"),
        "cost": D("24250939563.80"),
        "rd_exp": D("6398444668.81"),
        "mgmt": D("5915034544.28"),
        "sell": D("238724498.14"),
        "fin": D("1798711820.20"),
        "int_exp": D("2201998124.72"),
        "other_inc": D("1463766909.12"),
        "inv_inc": D("-125049697.12"),
        "fv_chg": D("48502272.28"),
        "impair_asset": D("-637484085.76"),
        "impair_credit": D("-90729.08"),
        "ebt": D("-5979344241.42"),
        "tax": D("917717.99"),
        "ni_tot": D("-5980261959.41"),
        "ni_parent": D("-5279974921.47"),
        "ni_mi": D("-700287037.94"),
    },
    "26Q1": {
        "rev": D("50800145500.00"),
        "ebt": D("35434285300.00"),
        "ni_tot": D("33011525100.00"),
        "ni_parent": D("24762031500.00"),
        "ni_ded": D("26340784100.00"),
        "ebitda": D("43733378400.00"),
        "ocf": D("42565992900.00"),
    },
    "26H1": {
        "rev": D("150310076758.00"),
        "cost": D("22934480656.80"),
        "rd_exp": D("5537435820.60"),
        "mgmt": D("1362716133.14"),
        "sell": D("223124049.16"),
        "fin": D("2429864979.72"),
        "int_exp": D("1417221490.58"),
        "other_inc": D("2179909716.33"),
        "inv_inc": D("1596359945.13"),
        "fv_chg": D("-2948757922.11"),
        "impair_asset": D("-276167711.98"),
        "impair_credit": D("-23434796.82"),
        "ebt": D("117145441342.17"),
        "tax": D("9595850238.52"),
        "ni_tot": D("107549591103.65"),
        "ni_parent": D("77605227520.00"),
        "ni_mi": D("29944363583.65"),
        "ni_ded": D("78793025367.21"),
    },
    "9M26": {
        "rev": D("269024106510.18"),
        "cost": D("35369495475.19"),
        "rd_exp": D("8730751360.74"),
        "rd_total": D("11070998856.61"),
        "mgmt": D("2174356926.06"),
        "sell": D("380937883.37"),
        "fin": D("3636290518.73"),
        "int_exp": D("2095549707.72"),
        "other_inc": D("3582446314.52"),
        "inv_inc": D("2014730608.79"),
        "fv_chg": D("-4698711649.02"),
        "impair_asset": D("-882804063.54"),
        "impair_credit": D("-38016457.21"),
        "ebt": D("216186993092.28"),
        "tax": D("19654704254.60"),
        "ni_tot": D("196532288837.68"),
        "ni_parent": D("132040054067.23"),
        "ni_mi": D("64492234770.45"),
        "ni_ded": D("134030144143.37"),
    },
    "26Q3_reported": {
        "rev": D("118714029752.18"),
        "ebt": D("99041551750.11"),
        "ni_parent": D("54434826547.23"),
        "ni_ded": D("55237118776.16"),
        "rd_total": D("4211514375.97"),
    },
}

# Exact P&L identity checks: EBT - Tax = NI_tot = NI_parent + NI_mi
for k in ("FY23", "FY24", "FY25", "25H1", "9M25", "26H1", "9M26"):
    d = is_data[k]
    check_eq(f"{k}_EBT_minus_Tax", d["ebt"] - d["tax"], d["ni_tot"], D("0.01"))
    check_eq(f"{k}_NI_split", d["ni_parent"] + d["ni_mi"], d["ni_tot"], D("0.01"))

# Check 9M26 - 26H1 == 26Q3 reported
q3_rev = is_data["9M26"]["rev"] - is_data["26H1"]["rev"]
q3_cost = is_data["9M26"]["cost"] - is_data["26H1"]["cost"]
q3_ebt = is_data["9M26"]["ebt"] - is_data["26H1"]["ebt"]
q3_tax = is_data["9M26"]["tax"] - is_data["26H1"]["tax"]
q3_ni_tot = is_data["9M26"]["ni_tot"] - is_data["26H1"]["ni_tot"]
q3_ni_parent = is_data["9M26"]["ni_parent"] - is_data["26H1"]["ni_parent"]
q3_ni_mi = is_data["9M26"]["ni_mi"] - is_data["26H1"]["ni_mi"]
q3_ni_ded = is_data["9M26"]["ni_ded"] - is_data["26H1"]["ni_ded"]
q3_rd_exp = is_data["9M26"]["rd_exp"] - is_data["26H1"]["rd_exp"]
q3_rd_cap = D("2340247495.87") - D("1322048660.04")
q3_rd_tot_calc = q3_rd_exp + q3_rd_cap
q3_gm = (D("1") - q3_cost / q3_rev) * D("100")
q3_fv_chg = is_data["9M26"]["fv_chg"] - is_data["26H1"]["fv_chg"]

check_eq("26Q3_rev_bridge", q3_rev, is_data["26Q3_reported"]["rev"], D("0.01"))
check_eq("26Q3_ebt_bridge", q3_ebt, is_data["26Q3_reported"]["ebt"], D("0.01"))
check_eq("26Q3_ni_parent_bridge", q3_ni_parent, is_data["26Q3_reported"]["ni_parent"], D("0.01"))
check_eq("26Q3_ni_ded_bridge", q3_ni_ded, is_data["26Q3_reported"]["ni_ded"], D("0.01"))
check_eq("26Q3_rd_total_bridge", q3_rd_tot_calc, is_data["26Q3_reported"]["rd_total"], D("1.00"))
check_eq("26Q3_GM_pct_official", q3_gm, D("89.53"), D("0.02"))
check_eq("26Q3_rev_QoQ_pct", (q3_rev / (is_data["26H1"]["rev"] - is_data["26Q1"]["rev"]) - D("1")) * D("100"), D("19.30"), D("0.05"))
check_eq("26Q3_ni_parent_QoQ_pct", (q3_ni_parent / (is_data["26H1"]["ni_parent"] - is_data["26Q1"]["ni_parent"]) - D("1")) * D("100"), D("3.01"), D("0.05"))

# 26Q2 derived = 26H1 - 26Q1
q2_rev = is_data["26H1"]["rev"] - is_data["26Q1"]["rev"]
q2_ni_tot = is_data["26H1"]["ni_tot"] - is_data["26Q1"]["ni_tot"]
q2_ni_parent = is_data["26H1"]["ni_parent"] - is_data["26Q1"]["ni_parent"]
q2_ni_mi = q2_ni_tot - q2_ni_parent
q2_ni_ded = is_data["26H1"]["ni_ded"] - is_data["26Q1"]["ni_ded"]
q1_ni_mi = is_data["26Q1"]["ni_tot"] - is_data["26Q1"]["ni_parent"]
check_eq("26Q2_ni_tot_QoQ_check", (q3_ni_tot / q2_ni_tot - D("1")) * D("100"), D("19.38"), D("0.05"))

# 25Q4 derived = FY25 - 9M25; TTM(26Q3) = FY25 - 9M25 + 9M26
q4_25_rev = is_data["FY25"]["rev"] - is_data["9M25"]["rev"]
q4_25_cost = is_data["FY25"]["cost"] - is_data["9M25"]["cost"]
q4_25_ebt = is_data["FY25"]["ebt"] - is_data["9M25"]["ebt"]
q4_25_tax = is_data["FY25"]["tax"] - is_data["9M25"]["tax"]
q4_25_ni_tot = is_data["FY25"]["ni_tot"] - is_data["9M25"]["ni_tot"]
q4_25_ni_parent = is_data["FY25"]["ni_parent"] - is_data["9M25"]["ni_parent"]
q4_25_ni_mi = is_data["FY25"]["ni_mi"] - is_data["9M25"]["ni_mi"]
q4_25_rd_exp = is_data["FY25"]["rd_exp"] - is_data["9M25"]["rd_exp"]
q4_25_int_exp = is_data["FY25"]["int_exp"] - is_data["9M25"]["int_exp"]

ttm_rev = q4_25_rev + is_data["9M26"]["rev"]
ttm_cost = q4_25_cost + is_data["9M26"]["cost"]
ttm_ebt = q4_25_ebt + is_data["9M26"]["ebt"]
ttm_tax = q4_25_tax + is_data["9M26"]["tax"]
ttm_ni_tot = q4_25_ni_tot + is_data["9M26"]["ni_tot"]
ttm_ni_parent = q4_25_ni_parent + is_data["9M26"]["ni_parent"]
ttm_ni_mi = q4_25_ni_mi + is_data["9M26"]["ni_mi"]
ttm_int_exp = q4_25_int_exp + is_data["9M26"]["int_exp"]
ttm_rd_tot = q4_25_rd_exp + is_data["9M26"]["rd_total"]

check_eq("TTM_NI_split", ttm_ni_parent + ttm_ni_mi, ttm_ni_tot, D("0.01"))
check_eq("TTM_EBT_tax", ttm_ebt - ttm_tax, ttm_ni_tot, D("0.01"))
check_true("25Q4_massive_turnaround", q4_25_ni_parent > D("7000000000"), str(q4_25_ni_parent))

# Gross margins, Minority shares, ETR, R&D capitalization ratio
gm_fy23 = (D("1") - is_data["FY23"]["cost"] / is_data["FY23"]["rev"]) * D("100")
gm_fy24 = (D("1") - is_data["FY24"]["cost"] / is_data["FY24"]["rev"]) * D("100")
gm_fy25 = (D("1") - is_data["FY25"]["cost"] / is_data["FY25"]["rev"]) * D("100")
gm_26h1 = (D("1") - is_data["26H1"]["cost"] / is_data["26H1"]["rev"]) * D("100")
gm_9m26 = (D("1") - is_data["9M26"]["cost"] / is_data["9M26"]["rev"]) * D("100")
gm_25q4 = (D("1") - q4_25_cost / q4_25_rev) * D("100")
gm_ttm = (D("1") - ttm_cost / ttm_rev) * D("100")

check_eq("GM_FY23_official", gm_fy23, D("-1.93"), D("0.02"))
check_eq("GM_FY24_official", gm_fy24, D("5.58"), D("0.02"))
check_eq("GM_FY25_official", gm_fy25, D("40.99"), D("0.02"))
check_eq("GM_26H1", gm_26h1, D("84.74"), D("0.02"))
check_eq("GM_9M26", gm_9m26, D("86.85"), D("0.02"))

mi_pct_fy25 = is_data["FY25"]["ni_mi"] / is_data["FY25"]["ni_tot"] * D("100")
mi_pct_25q4 = q4_25_ni_mi / q4_25_ni_tot * D("100")
mi_pct_26q1 = q1_ni_mi / is_data["26Q1"]["ni_tot"] * D("100")
mi_pct_26q2 = q2_ni_mi / q2_ni_tot * D("100")
mi_pct_26h1 = is_data["26H1"]["ni_mi"] / is_data["26H1"]["ni_tot"] * D("100")
mi_pct_26q3 = q3_ni_mi / q3_ni_tot * D("100")
mi_pct_9m26 = is_data["9M26"]["ni_mi"] / is_data["9M26"]["ni_tot"] * D("100")
mi_pct_ttm = ttm_ni_mi / ttm_ni_tot * D("100")

check_eq("MI_pct_FY25", mi_pct_fy25, D("73.76"), D("0.05"))
check_eq("MI_pct_26H1", mi_pct_26h1, D("27.84"), D("0.05"))
check_eq("MI_pct_26Q3", mi_pct_26q3, D("38.83"), D("0.05"))
check_eq("MI_pct_9M26", mi_pct_9m26, D("32.82"), D("0.05"))

etr_fy25 = is_data["FY25"]["tax"] / is_data["FY25"]["ebt"] * D("100")
etr_26h1 = is_data["26H1"]["tax"] / is_data["26H1"]["ebt"] * D("100")
etr_26q3 = q3_tax / q3_ebt * D("100")
etr_9m26 = is_data["9M26"]["tax"] / is_data["9M26"]["ebt"] * D("100")
check_eq("ETR_26H1", etr_26h1, D("8.19"), D("0.05"))
check_eq("ETR_26Q3", etr_26q3, D("10.16"), D("0.05"))
check_eq("ETR_9M26", etr_9m26, D("9.09"), D("0.05"))

# R&D capitalization check (9M26开发支出 23.40 亿 = 26H1 13.22 亿 + 26Q3 10.18 亿)
rd_cap_26h1 = D("1322048660.04")
rd_cap_9m26 = D("2340247495.87")
rd_cap_ratio_26h1 = rd_cap_26h1 / (is_data["26H1"]["rd_exp"] + rd_cap_26h1) * D("100")
rd_cap_ratio_9m26 = rd_cap_9m26 / is_data["9M26"]["rd_total"] * D("100")
check_eq("RD_tot_9M26_recon", is_data["9M26"]["rd_exp"] + rd_cap_9m26, is_data["9M26"]["rd_total"], D("1.00"))
check_eq("RD_cap_ratio_9M26", rd_cap_ratio_9m26, D("21.14"), D("0.05"))

# Unrecognized tax loss cliff (2026H1 p.134)
tax_loss_25ye = D("33082309044.89")
tax_loss_26h1 = D("6597745321.02")
tax_loss_drop_pct = (tax_loss_26h1 / tax_loss_25ye - D("1")) * D("100")
check_eq("Tax_loss_consumed_pct", tax_loss_drop_pct, D("-80.06"), D("0.05"))

# FY25 Non-recurring gap (PRO p.241)
fy25_sbc_cancel_wan = D("-86331.22")
fy25_sbc_other_wan = D("-387370.03")
fy25_sbc_onetime_wan = fy25_sbc_cancel_wan + fy25_sbc_other_wan
check_eq("FY25_onetime_SBC_wan", fy25_sbc_onetime_wan, D("-473701.25"), D("0.01"))
check_eq("FY25_ded_minus_parent", is_data["FY25"]["ni_ded"] - is_data["FY25"]["ni_parent"], D("3441026820.99"), D("100"))

# 9M26 Non-recurring check
nonrec_9m26 = D("-1990090076.14")
check_eq("9M26_nonrec_recon", is_data["9M26"]["ni_parent"] - is_data["9M26"]["ni_ded"], nonrec_9m26, D("0.01"))

# 26H1 Fair value loss decomposition (H1 p.147)
fv_h1_deriv = D("-524591884.24")
fv_h1_struct = D("-3057182928.54")
fv_h1_oth_fin = D("609339886.35")
fv_h1_sd = D("23677004.32")
check_eq("26H1_FV_recon", fv_h1_deriv + fv_h1_struct + fv_h1_oth_fin + fv_h1_sd, is_data["26H1"]["fv_chg"], D("0.01"))

# ==============================================================================
# 5. BALANCE SHEET, 3-FAB OWNERSHIP, NET CASH, OTHER NON-CURRENT LIAB & DUAL EV
# ==============================================================================
# 2026-09-30 Consolidated BS (2026Q3 Report p.6-9)
cash_26q3 = D("285164795853.74")
tfa_26q3 = D("68456749947.98")
gross_cash_26q3 = cash_26q3 + tfa_26q3
cash_eq_26q3 = D("264302047599.56")
non_eq_cash_26q3 = cash_26q3 - cash_eq_26q3

st_debt_26q3 = D("22052298208.90")
cur_lt_26q3 = D("17852460242.13")
lt_debt_26q3 = D("97765663829.70")
lease_26q3 = D("269508724.12")
explicit_debt_26q3 = st_debt_26q3 + cur_lt_26q3 + lt_debt_26q3 + lease_26q3

other_ncl_25ye = D("5339544753.45")
other_ncl_26h1 = D("8753839327.28")
other_ncl_26q3 = D("39698280334.88")
other_ncl_q3_chg = other_ncl_26q3 - other_ncl_26h1

# Compare with 26Q3 single-quarter "收到其他与经营活动有关的现金"
cf_oth_in_9m26 = D("33460665908.02")
cf_oth_in_26h1 = D("2396467735.14")
cf_oth_in_26q3 = cf_oth_in_9m26 - cf_oth_in_26h1

check_eq("Other_NCL_26Q3_jump_yi", other_ncl_q3_chg / YI, D("309.44"), D("0.05"))
check_eq("CF_other_in_26Q3_yi", cf_oth_in_26q3 / YI, D("310.64"), D("0.05"))
check_true("Other_NCL_matches_CF_in", abs(other_ncl_q3_chg - cf_oth_in_26q3) / YI < D("2.0"),
           f"diff={(cf_oth_in_26q3 - other_ncl_q3_chg)/YI} 亿")

mi_book_26q3 = D("171273771554.26")
contract_liab_26q3 = D("7036358019.61")
contract_liab_25ye = D("447177358.00")
inv_26q3 = D("39227183359.56")
inv_25ye = D("28567686719.81")
ar_26q3 = D("9310486183.37")
ar_25ye = D("1523740591.27")
tax_pay_26q3 = D("15613978859.66")
fixed_26q3 = D("184899956594.73")
cip_26q3 = D("44234751663.98")
total_assets_26q3 = D("672535210198.62")
total_liab_26q3 = D("244385126458.98")
total_eq_26q3 = D("428150083739.64")

check_eq("BS_26Q3_balance", total_liab_26q3 + total_eq_26q3, total_assets_26q3, D("0.01"))
check_eq("BS_26Q3_eq_split", eq_parent_26q3_yuan + mi_book_26q3, total_eq_26q3, D("0.01"))
debt_ratio_26q3 = total_liab_26q3 / total_assets_26q3 * D("100")
check_eq("Debt_ratio_26Q3", debt_ratio_26q3, D("36.34"), D("0.05"))
check_eq("Contract_liab_mult", contract_liab_26q3 / contract_liab_25ye, D("15.73"), D("0.05"))

# Net cash tiers (26Q3 consolidated)
net_cash_t1_yi = (gross_cash_26q3 - explicit_debt_26q3) / YI
net_cash_t2_yi = (gross_cash_26q3 - explicit_debt_26q3 - other_ncl_26q3) / YI
check_eq("NetCash_Tier1_26Q3_yi", net_cash_t1_yi, D("2156.82"), D("0.05"))
check_eq("NetCash_Tier2_26Q3_yi", net_cash_t2_yi, D("1759.84"), D("0.05"))

# Parent vs Consolidated cash & retained earnings (2026H1 p.64-66)
parent_cash_26h1 = D("13251183015.51") + D("8405983287.75")
cons_cash_26h1 = D("143426479729.06") + D("38832026912.27")
parent_cash_pct_26h1 = parent_cash_26h1 / cons_cash_26h1 * D("100")
parent_re_26h1 = D("23620692237.12")
cons_re_26h1 = D("40954806425.98")
check_eq("Parent_cash_pct_26H1", parent_cash_pct_26h1, D("11.88"), D("0.05"))
check_true("Parent_RE_turned_positive_26H1", parent_re_26h1 > D("0"), str(parent_re_26h1))

# Three 12-inch wafer fabs (PRO p.94-98, audited 2025)
fabs_2025 = {
    "长鑫存储(合肥一期)": {"ownership_pct": D("100.00"), "voting_pct": D("100.00"), "assets_yi": D("780.4557"), "equity_yi": D("344.4477"), "rev_yi": D("290.2515"), "ni_yi": D("75.5558")},
    "长鑫新桥(合肥二期)": {"ownership_pct": D("30.68"),  "voting_pct": D("73.01"),  "assets_yi": D("1072.6014"), "equity_yi": D("571.9245"), "rev_yi": D("179.3094"), "ni_yi": D("33.2799")},
    "长鑫集电(北京厂)":   {"ownership_pct": D("31.72"),  "voting_pct": D("75.32"),  "assets_yi": D("1117.7734"), "equity_yi": D("599.7803"), "rev_yi": D("177.0233"), "ni_yi": D("42.6728")},
}
fab_assets_sum = sum(f["assets_yi"] for f in fabs_2025.values())
check_eq("Three_fabs_assets_vs_cons_25YE_pct", fab_assets_sum / D("3367.8492") * D("100"), D("88.21"), D("0.5"))

# Dual-track EV: Book MI vs Economic-Share Fair MI
mi_book_yi = mi_book_26q3 / YI
ev_book_t1_yi = mcap_yi + mi_book_yi - net_cash_t1_yi
ev_book_t2_yi = mcap_yi + mi_book_yi - net_cash_t2_yi

mi_fair_9m26_yi = mcap_yi * (mi_pct_9m26 / (D("100") - mi_pct_9m26))
mi_fair_26q3_yi = mcap_yi * (mi_pct_26q3 / (D("100") - mi_pct_26q3))
ev_fair_9m26_t1_yi = mcap_yi + mi_fair_9m26_yi - net_cash_t1_yi
ev_fair_26q3_t1_yi = mcap_yi + mi_fair_26q3_yi - net_cash_t1_yi
ev_fair_9m26_t2_yi = mcap_yi + mi_fair_9m26_yi - net_cash_t2_yi
ev_gap_9m26_yi = ev_fair_9m26_t1_yi - ev_book_t1_yi
ev_gap_26q3_yi = ev_fair_26q3_t1_yi - ev_book_t1_yi

check_eq("EV_book_T1_yi", ev_book_t1_yi, D("24449.02"), D("0.5"))
check_true("EV_fair_gap_over_1T_CNY", ev_gap_9m26_yi > D("10000"), str(ev_gap_9m26_yi))
check_true("EV_fair_gap_26q3_over_1.4T", ev_gap_26q3_yi > D("14000"), str(ev_gap_26q3_yi))

# ==============================================================================
# 6. CASH FLOW & FCF BRIDGE (FY23 - TTM 26Q3)
# ==============================================================================
cf_data = {
    "FY23": {"ocf": D("-7271620729.31"),  "capex": D("43658339783.92"), "eq_in": D("18039315889.79"), "debt_net": D("39989550000.00") - D("8113203078.21")},
    "FY24": {"ocf": D("6897458532.98"),   "capex": D("71229681134.80"), "eq_in": D("45867242623.03"), "debt_net": D("38061791818.31") - D("10301645351.81")},
    "FY25": {"ocf": D("36519813259.82"),  "capex": D("49739203349.94"), "eq_in": D("31794849988.02"), "debt_net": D("75507087394.42") - D("60229889311.49")},
    "9M25": {"ocf": D("12967577641.48"),  "capex": D("36190810816.27")},
    "26H1": {"ocf": D("131155666051.14"), "capex": D("21594402172.50")},
    "9M26": {"ocf": D("254751254805.69"), "capex": D("36998366035.08")},
}
fcf_fy23_yi = (cf_data["FY23"]["ocf"] - cf_data["FY23"]["capex"]) / YI
fcf_fy24_yi = (cf_data["FY24"]["ocf"] - cf_data["FY24"]["capex"]) / YI
fcf_fy25_yi = (cf_data["FY25"]["ocf"] - cf_data["FY25"]["capex"]) / YI
eq_in_3y_yi = (cf_data["FY23"]["eq_in"] + cf_data["FY24"]["eq_in"] + cf_data["FY25"]["eq_in"]) / YI
capex_3y_yi = (cf_data["FY23"]["capex"] + cf_data["FY24"]["capex"] + cf_data["FY25"]["capex"]) / YI

ocf_25q4 = cf_data["FY25"]["ocf"] - cf_data["9M25"]["ocf"]
capex_25q4 = cf_data["FY25"]["capex"] - cf_data["9M25"]["capex"]
ocf_26q3 = cf_data["9M26"]["ocf"] - cf_data["26H1"]["ocf"]
capex_26q3 = cf_data["9M26"]["capex"] - cf_data["26H1"]["capex"]
fcf_9m26_yi = (cf_data["9M26"]["ocf"] - cf_data["9M26"]["capex"]) / YI
fcf_9m26_ex_oth_yi = (cf_data["9M26"]["ocf"] - cf_oth_in_26q3 - cf_data["9M26"]["capex"]) / YI
ocf_ttm = ocf_25q4 + cf_data["9M26"]["ocf"]
capex_ttm = capex_25q4 + cf_data["9M26"]["capex"]
fcf_ttm_yi = (ocf_ttm - capex_ttm) / YI
fcf_ttm_ex_oth_yi = (ocf_ttm - cf_oth_in_26q3 - capex_ttm) / YI
fcf_ttm_attr_yi = fcf_ttm_ex_oth_yi * (D("1") - mi_pct_9m26 / D("100"))

check_eq("FCF_FY23_yi", fcf_fy23_yi, D("-509.30"), D("0.05"))
check_eq("FCF_FY24_yi", fcf_fy24_yi, D("-643.32"), D("0.05"))
check_eq("FCF_FY25_yi", fcf_fy25_yi, D("-132.19"), D("0.05"))
check_eq("Eq_in_3Y_yi", eq_in_3y_yi, D("957.01"), D("0.05"))
check_eq("FCF_9M26_yi", fcf_9m26_yi, D("2177.53"), D("0.05"))
check_eq("FCF_9M26_ex_oth_yi", fcf_9m26_ex_oth_yi, D("1866.89"), D("0.05"))

# 26H1 D&A (H1 p.151)
da_26h1 = D("14273722456.24") + D("38728588.92") + D("492499574.21") + D("436878032.44")
# Approximate TTM EBITDA = TTM EBIT (TTM EBT + TTM int_exp) + estimated TTM D&A (~2 * 26H1 D&A)
# Clearly labeled as [条件测算]
da_ttm_est = da_26h1 * D("2")
ebit_ttm = ttm_ebt + ttm_int_exp
ebitda_ttm_est = ebit_ttm + da_ttm_est
check_eq("DA_26H1_yi", da_26h1 / YI, D("152.42"), D("0.05"))
check_eq("FY25_to_26H1_DA_annualized_ratio", (da_26h1 * D("2") / YI) / D("300"), D("1.016"), D("0.05"))

# ==============================================================================
# 7. VALUATION MULTIPLES, MATRIX A & MATRIX B
# ==============================================================================
pe_ttm = mcap_yi / (ttm_ni_parent / YI)
pe_9m26_ann = mcap_yi / (is_data["9M26"]["ni_parent"] * D("4") / D("3") / YI)
pe_26q3_ann = mcap_yi / (q3_ni_parent * D("4") / YI)
pe_9m26_ded_ann = mcap_yi / (is_data["9M26"]["ni_ded"] * D("4") / D("3") / YI)
ps_ttm = mcap_yi / (ttm_rev / YI)
ev_book_ebitda = ev_book_t1_yi / (ebitda_ttm_est / YI)
ev_fair_ebitda_9m = ev_fair_9m26_t1_yi / (ebitda_ttm_est / YI)
ev_fair_ebitda_q3 = ev_fair_26q3_t1_yi / (ebitda_ttm_est / YI)
fcf_yield_ttm_attr_pct = fcf_ttm_attr_yi / mcap_yi * D("100")

check_eq("PE_TTM", pe_ttm, D("17.88"), D("0.05"))
check_eq("PE_9M26_ann", pe_9m26_ann, D("14.14"), D("0.05"))
check_eq("PE_26Q3_ann", pe_26q3_ann, D("11.43"), D("0.05"))
check_eq("PS_TTM", ps_ttm, D("8.33"), D("0.05"))
check_true("EV_fair_EBITDA_above_EV_book", ev_fair_ebitda_9m > ev_book_ebitda * D("1.35"),
           f"fair={ev_fair_ebitda_9m}, book={ev_book_ebitda}")

# Check required normalized attributable net income for 15x / 20x / 25x PE
req_ni_15x = mcap_yi / D("15")
req_ni_20x = mcap_yi / D("20")
req_ni_25x = mcap_yi / D("25")
check_eq("Req_NI_20x_yi", req_ni_20x, D("1244.66"), D("0.1"))

# Matrix A: Normalized annual revenue × Normalized attributable net margin
# Cell: (ni_yi, implied_pe)
mat_a_revs = [D("1000"), D("1500"), D("2000"), D("2500")]
mat_a_margins = [D("0.12"), D("0.20"), D("0.28"), D("0.36")]
matrix_a = []
for rev in mat_a_revs:
    row = []
    for mg in mat_a_margins:
        ni = rev * mg
        pe = mcap_yi / ni
        row.append({"rev_yi": q(rev, "0"), "margin_pct": q(mg * D("100"), "0"), "ni_yi": q(ni, "0.0"), "pe": q(pe, "0.00")})
    matrix_a.append(row)
check_eq("MatrixA_2000_28pct_PE", mcap_yi / (D("2000") * D("0.28")), D("44.45"), D("0.05"))
check_eq("MatrixA_2500_36pct_PE", mcap_yi / (D("2500") * D("0.36")), D("27.66"), D("0.05"))

# Matrix B: Gross Margin reversion × Minority Leakage (fixed rev = 2,500 亿, OpEx+Fin = 250 亿, ETR = 15%)
mat_b_gms = [D("0.35"), D("0.50"), D("0.65"), D("0.80")]
mat_b_mis = [D("0.25"), D("0.33"), D("0.39"), D("0.45")]
mat_b_rev = D("2500")
mat_b_opex = D("250")   # ~RD 130 + Mgmt/Sell/Tax&Surch/Fin net 120 亿
mat_b_etr = D("0.15")
matrix_b = []
for gm in mat_b_gms:
    ebt_b = mat_b_rev * gm - mat_b_opex
    ni_tot_b = ebt_b * (D("1") - mat_b_etr)
    row = []
    for mi in mat_b_mis:
        ni_attr_b = ni_tot_b * (D("1") - mi)
        pe_b = mcap_yi / ni_attr_b if ni_attr_b > 0 else D("999")
        row.append({
            "gm_pct": q(gm * D("100"), "0"),
            "mi_pct": q(mi * D("100"), "0"),
            "ni_tot_yi": q(ni_tot_b, "0.0"),
            "ni_parent_yi": q(ni_attr_b, "0.0"),
            "pe": q(pe_b, "0.00"),
        })
    matrix_b.append(row)
# Check GM 50%, MI 33%: EBT = 1000, NI_tot = 850, NI_attr = 569.5, PE = 43.71x
check_eq("MatrixB_50gm_33mi_NI", (D("2500") * D("0.50") - D("250")) * D("0.85") * D("0.67"), D("569.50"), D("0.01"))
check_eq("MatrixB_50gm_33mi_PE", mcap_yi / D("569.50"), D("43.71"), D("0.05"))
# Check GM 35%, MI 39%: EBT = 625, NI_tot = 531.25, NI_attr = 324.06, PE = 76.82x
check_eq("MatrixB_35gm_39mi_PE", mcap_yi / (D("625") * D("0.85") * D("0.61")), D("76.82"), D("0.05"))

# ==============================================================================
# 8. WRITE OUTPUT JSON
# ==============================================================================
# Add peer summary table check
yf = market["global_peers_yahoo_20261229"]
tp = market["peers_tencent_20261229"]
check_true("YF_SKHynix_present", yf["000660.KS"]["close_20261229"] is not None, "000660.KS")
check_true("YF_Samsung_present", yf["005930.KS"]["close_20261229"] is not None, "005930.KS")
check_true("YF_Micron_present", yf["MU"]["close_20261229"] is not None, "MU")

output = {
    "meta": {
        "company": "长鑫科技集团股份有限公司",
        "code": "688825.SH",
        "benchmark_date": "2026-12-29",
        "decimal_precision": 28,
        "assertions_passed": checks["passed"],
        "assertions_failed": checks["failed"],
        "failures": checks["failures"],
    },
    "market_and_fx": {
        "fx_cfets_20261229_0915": {k: str(v) for k, v in fx_raw.items()},
        "ipo_date": "2026-07-27",
        "ipo_price": q(ipo_price),
        "close_20261229": q(px),
        "intraday_high": q(high_intraday),
        "intraday_high_date": cs["intraday_high"]["date"],
        "intraday_low": q(low_intraday),
        "intraday_low_date": cs["intraday_low"]["date"],
        "close_low": q(low_close),
        "gain_vs_ipo_pct": q(gain_vs_ipo_pct),
        "drawdown_from_high_pct": q(drawdown_from_high_pct),
        "rebound_from_low_pct": q(rebound_from_low_pct),
        "total_shares": str(int(sh_total)),
        "shares_ex_buyback": str(int(sh_ex_bb)),
        "buyback_20261225_shares": str(int(bb_shares)),
        "buyback_20261225_yuan": q(bb_cash_yuan),
        "buyback_20261225_avg_px": q(bb_avg_px, "0.0001"),
        "mcap_yi": q(mcap_yi),
        "mcap_usd_yi": q(mcap_usd_yi),
        "mcap_ex_bb_yi": q(mcap_ex_bb_yi),
        "bvps_26q3": q(bvps_26q3, "0.0001"),
        "pb_26q3": q(pb_26q3),
        "bvps_pf_post_bb": q(bvps_pf, "0.0001"),
        "pb_pf_post_bb": q(pb_pf),
    },
    "ipo_proceeds_yi": {
        "gross": q(ipo_gross_wan / WAN, "0.0001"),
        "fee": q(ipo_fee_wan / WAN, "0.0001"),
        "net": q(ipo_net_wan / WAN, "0.0001"),
        "planned": q(ipo_planned_wan / WAN, "0.0001"),
        "overfund_total": q(ipo_overfund_wan / WAN, "0.0001"),
        "replaced_preinvest": q(replace_proj_wan / WAN, "0.0001"),
        "replaced_fee": q(replace_fee_wan / WAN, "0.0001"),
        "overfund_rd_alloc": q(overfund_rd_yi),
        "overfund_test_alloc": q(overfund_test_yi),
        "overfund_remaining_unalloc": q(overfund_remain_yi, "0.0001"),
    },
    "lockup_schedule": {
        "buckets_wan_gu": {k: q(v, "0.0001") for k, v in lockup_buckets_wan.items()},
        "restricted_total_wan_gu": q(restricted_sum_wan, "0.0001"),
        "free_float_wan_gu": q(free_float_wan, "0.0001"),
        "free_float_pct": q(free_float_wan / (sh_total / WAN) * D("100")),
        "unlock_6m_vs_float_pct": q(lockup_buckets_wan["6M_2027-01-27_offline"] / free_float_wan * D("100")),
        "unlock_12m_vs_float_mult": q(lockup_buckets_wan["12M_2027-07-27_preipo_and_ssf"] / free_float_wan),
        "cum_float_after_12m_pct": q(cum_float_after_12m_wan / (sh_total / WAN) * D("100")),
        "gigadevice_stake_yi": q(gigadevice_stake_yi),
        "gigadevice_mcap_20261229_yi": q(gd_mcap_yi),
        "gigadevice_cxmt_pct_of_mcap": q(gd_cxmt_share_of_mcap_pct),
    },
    "income_statement_yi": {
        "FY23": {"rev": q(is_data["FY23"]["rev"]/YI), "gm_pct": q(gm_fy23), "rd_exp": q(is_data["FY23"]["rd_exp"]/YI), "ni_tot": q(is_data["FY23"]["ni_tot"]/YI), "ni_parent": q(is_data["FY23"]["ni_parent"]/YI), "ni_mi": q(is_data["FY23"]["ni_mi"]/YI), "ni_ded": q(is_data["FY23"]["ni_ded"]/YI)},
        "FY24": {"rev": q(is_data["FY24"]["rev"]/YI), "gm_pct": q(gm_fy24), "rd_exp": q(is_data["FY24"]["rd_exp"]/YI), "ni_tot": q(is_data["FY24"]["ni_tot"]/YI), "ni_parent": q(is_data["FY24"]["ni_parent"]/YI), "ni_mi": q(is_data["FY24"]["ni_mi"]/YI), "ni_ded": q(is_data["FY24"]["ni_ded"]/YI)},
        "FY25": {"rev": q(is_data["FY25"]["rev"]/YI), "gm_pct": q(gm_fy25), "rd_exp": q(is_data["FY25"]["rd_exp"]/YI), "ni_tot": q(is_data["FY25"]["ni_tot"]/YI), "ni_parent": q(is_data["FY25"]["ni_parent"]/YI), "ni_mi": q(is_data["FY25"]["ni_mi"]/YI), "mi_pct": q(mi_pct_fy25), "ni_ded": q(is_data["FY25"]["ni_ded"]/YI), "etr_pct": q(etr_fy25)},
        "25Q4_derived": {"rev": q(q4_25_rev/YI), "gm_pct": q(gm_25q4), "ni_tot": q(q4_25_ni_tot/YI), "ni_parent": q(q4_25_ni_parent/YI), "ni_mi": q(q4_25_ni_mi/YI), "mi_pct": q(mi_pct_25q4)},
        "26Q1": {"rev": q(is_data["26Q1"]["rev"]/YI), "ni_tot": q(is_data["26Q1"]["ni_tot"]/YI), "ni_parent": q(is_data["26Q1"]["ni_parent"]/YI), "ni_mi": q(q1_ni_mi/YI), "mi_pct": q(mi_pct_26q1), "ni_ded": q(is_data["26Q1"]["ni_ded"]/YI)},
        "26Q2_derived": {"rev": q(q2_rev/YI), "ni_tot": q(q2_ni_tot/YI), "ni_parent": q(q2_ni_parent/YI), "ni_mi": q(q2_ni_mi/YI), "mi_pct": q(mi_pct_26q2), "ni_ded": q(q2_ni_ded/YI)},
        "26H1": {"rev": q(is_data["26H1"]["rev"]/YI), "gm_pct": q(gm_26h1), "rd_exp": q(is_data["26H1"]["rd_exp"]/YI), "ni_tot": q(is_data["26H1"]["ni_tot"]/YI), "ni_parent": q(is_data["26H1"]["ni_parent"]/YI), "ni_mi": q(is_data["26H1"]["ni_mi"]/YI), "mi_pct": q(mi_pct_26h1), "ni_ded": q(is_data["26H1"]["ni_ded"]/YI), "etr_pct": q(etr_26h1)},
        "26Q3": {"rev": q(q3_rev/YI), "gm_pct": q(q3_gm), "rd_tot": q(q3_rd_tot_calc/YI), "rd_cap": q(q3_rd_cap/YI), "fv_chg": q(q3_fv_chg/YI), "ni_tot": q(q3_ni_tot/YI), "ni_parent": q(q3_ni_parent/YI), "ni_mi": q(q3_ni_mi/YI), "mi_pct": q(mi_pct_26q3), "ni_ded": q(q3_ni_ded/YI), "etr_pct": q(etr_26q3)},
        "9M26": {"rev": q(is_data["9M26"]["rev"]/YI), "gm_pct": q(gm_9m26), "rd_tot": q(is_data["9M26"]["rd_total"]/YI), "rd_exp": q(is_data["9M26"]["rd_exp"]/YI), "rd_cap": q(rd_cap_9m26/YI), "rd_cap_pct": q(rd_cap_ratio_9m26), "ni_tot": q(is_data["9M26"]["ni_tot"]/YI), "ni_parent": q(is_data["9M26"]["ni_parent"]/YI), "ni_mi": q(is_data["9M26"]["ni_mi"]/YI), "mi_pct": q(mi_pct_9m26), "ni_ded": q(is_data["9M26"]["ni_ded"]/YI), "etr_pct": q(etr_9m26)},
        "TTM_26Q3": {"rev": q(ttm_rev/YI), "gm_pct": q(gm_ttm), "ni_tot": q(ttm_ni_tot/YI), "ni_parent": q(ttm_ni_parent/YI), "ni_mi": q(ttm_ni_mi/YI), "mi_pct": q(mi_pct_ttm), "ebitda_est": q(ebitda_ttm_est/YI)},
    },
    "balance_sheet_and_ev_yi": {
        "cash_26q3": q(cash_26q3 / YI),
        "tfa_26q3": q(tfa_26q3 / YI),
        "gross_cash_26q3": q(gross_cash_26q3 / YI),
        "cash_eq_26q3": q(cash_eq_26q3 / YI),
        "non_eq_cash_26q3": q(non_eq_cash_26q3 / YI),
        "explicit_debt_26q3": q(explicit_debt_26q3 / YI),
        "other_ncl_25ye": q(other_ncl_25ye / YI),
        "other_ncl_26h1": q(other_ncl_26h1 / YI),
        "other_ncl_26q3": q(other_ncl_26q3 / YI),
        "other_ncl_26q3_jump": q(other_ncl_q3_chg / YI),
        "cf_other_in_26q3": q(cf_oth_in_26q3 / YI),
        "net_cash_tier1_yi": q(net_cash_t1_yi),
        "net_cash_tier2_yi": q(net_cash_t2_yi),
        "parent_cash_26h1_yi": q(parent_cash_26h1 / YI),
        "cons_cash_26h1_yi": q(cons_cash_26h1 / YI),
        "parent_cash_pct_26h1": q(parent_cash_pct_26h1),
        "parent_re_26h1_yi": q(parent_re_26h1 / YI),
        "mi_book_26q3_yi": q(mi_book_yi),
        "mi_fair_9m26_ratio_yi": q(mi_fair_9m26_yi),
        "mi_fair_26q3_ratio_yi": q(mi_fair_26q3_yi),
        "ev_book_t1_yi": q(ev_book_t1_yi),
        "ev_book_t2_yi": q(ev_book_t2_yi),
        "ev_fair_9m26_t1_yi": q(ev_fair_9m26_t1_yi),
        "ev_fair_26q3_t1_yi": q(ev_fair_26q3_t1_yi),
        "ev_fair_9m26_t2_yi": q(ev_fair_9m26_t2_yi),
        "ev_gap_9m26_yi": q(ev_gap_9m26_yi),
        "ev_gap_26q3_yi": q(ev_gap_26q3_yi),
    },
    "cash_flow_yi": {
        "FY23_fcf": q(fcf_fy23_yi),
        "FY24_fcf": q(fcf_fy24_yi),
        "FY25_fcf": q(fcf_fy25_yi),
        "FY23_25_eq_in": q(eq_in_3y_yi),
        "FY23_25_capex": q(capex_3y_yi),
        "9M26_ocf": q(cf_data["9M26"]["ocf"] / YI),
        "9M26_capex": q(cf_data["9M26"]["capex"] / YI),
        "9M26_fcf": q(fcf_9m26_yi),
        "9M26_fcf_ex_oth_q3": q(fcf_9m26_ex_oth_yi),
        "TTM_ocf": q(ocf_ttm / YI),
        "TTM_capex": q(capex_ttm / YI),
        "TTM_fcf": q(fcf_ttm_yi),
        "TTM_fcf_ex_oth_q3": q(fcf_ttm_ex_oth_yi),
        "TTM_fcf_attr_est": q(fcf_ttm_attr_yi),
        "da_26h1": q(da_26h1 / YI),
    },
    "valuation_multiples": {
        "pe_ttm": q(pe_ttm),
        "pe_9m26_ann": q(pe_9m26_ann),
        "pe_9m26_ded_ann": q(pe_9m26_ded_ann),
        "pe_26q3_ann": q(pe_26q3_ann),
        "pb_26q3": q(pb_26q3),
        "ps_ttm": q(ps_ttm),
        "ev_book_ebitda_ttm_est": q(ev_book_ebitda),
        "ev_fair_9m_ebitda_ttm_est": q(ev_fair_ebitda_9m),
        "ev_fair_q3_ebitda_ttm_est": q(ev_fair_ebitda_q3),
        "fcf_yield_ttm_attr_est_pct": q(fcf_yield_ttm_attr_pct),
        "req_ni_for_15x_yi": q(req_ni_15x),
        "req_ni_for_20x_yi": q(req_ni_20x),
        "req_ni_for_25x_yi": q(req_ni_25x),
    },
    "tax_loss_cliff": {
        "25YE_yi": q(tax_loss_25ye / YI),
        "26H1_yi": q(tax_loss_26h1 / YI),
        "consumed_pct": q(tax_loss_drop_pct),
    },
    "matrix_a_norm_rev_margin": matrix_a,
    "matrix_b_gm_reversion_mi": matrix_b,
}

with open(OUT_PATH, "w", encoding="utf-8") as fh:
    json.dump(output, fh, ensure_ascii=False, indent=2)

print(f"ASSERTIONS: passed={checks['passed']}, failed={checks['failed']}")
if checks["failures"]:
    for f in checks["failures"]:
        print(" ", f)
    raise SystemExit(1)
print(f"Saved {OUT_PATH} ({os.path.getsize(OUT_PATH)/1024:.1f} KiB)")
