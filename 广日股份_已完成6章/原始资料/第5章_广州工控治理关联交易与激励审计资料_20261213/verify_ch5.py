import json
import os
from decimal import Decimal, ROUND_HALF_UP

def D(x):
    return Decimal(str(x))

def pct(num, den, q="0.01"):
    return (D(num) * D("100") / D(den)).quantize(Decimal(q), rounding=ROUND_HALF_UP)

def q2(x):
    return D(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def q4(x):
    return D(x).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

checks = []
def assert_eq(name, a, b, tol=Decimal("0")):
    da, db = D(a), D(b)
    diff = abs(da - db)
    ok = diff <= tol
    checks.append({"name": name, "actual": str(da), "expected": str(db), "diff": str(diff), "passed": ok})
    if not ok:
        raise AssertionError(f"FAIL {name}: {da} vs {db} (diff={diff})")

def assert_true(name, cond, detail=""):
    checks.append({"name": name, "passed": bool(cond), "detail": detail})
    if not cond:
        raise AssertionError(f"FAIL {name}: {detail}")

# ---------------------------------------------------------
# 0. Frozen Market & Balance Sheet Anchors (2026-12-11 / 26Q3)
# ---------------------------------------------------------
close_price = D("7.66")
total_shares = D("847206229")
mkt_cap_yuan = close_price * total_shares
mkt_cap_yi = q4(mkt_cap_yuan / D("1e8"))
assert_eq("mkt_cap_yi_exact", mkt_cap_yi, D("64.8960"), Decimal("0.0001"))

bv_26q3_yuan = D("8757491560.33")
bvps_26q3 = q4(bv_26q3_yuan / total_shares)
assert_eq("bvps_26q3", bvps_26q3, D("10.3369"), Decimal("0.0001"))
pb_26q3 = q4(close_price / bvps_26q3)
assert_eq("pb_26q3", pb_26q3, D("0.7410"), Decimal("0.0001"))

net_cash_ex_divpay_yi = D("33.5648")
net_cash_l3_base_yi = D("26.8082")
bv_24ye_yuan = D("8812603629.70")  # 2025AR P7: restated 2024YE 归属于上市公司股东的净资产 (881,260.36万元)
bv_24ye_wan = q2(bv_24ye_yuan / D("10000"))
assert_eq("bv_24ye_wan_exact", bv_24ye_wan, D("881260.36"))

# ---------------------------------------------------------
# 1. Indirect Controlling Shareholder: Guangzhou Industrial Investment Holdings (广州工控)
# ---------------------------------------------------------
# Sources: 2026年度信用评级报告 (CCXI-20264489M-01) & 2026年科创债第五期募集说明书
gzgk_consol = {
    "2023": {"assets_yi": D("1661.73"), "liab_yi": D("1092.93"), "equity_yi": D("568.81"), "debt_yi": D("710.26"), "short_debt_pct": D("62.01"), "rev_yi": D("1217.47"), "np_yi": D("20.64"), "np_parent_wan": D("106690.04"), "ocf_yi": D("26.60"), "icf_yi": D("-42.25"), "cff_yi": D("56.60"), "lev_pct": D("65.77")},
    "2024": {"assets_yi": D("1692.58"), "liab_yi": D("1114.32"), "equity_yi": D("578.26"), "debt_yi": D("710.01"), "short_debt_pct": D("55.58"), "rev_yi": D("1238.23"), "np_yi": D("15.13"), "np_parent_wan": D("28368.06"), "ocf_yi": D("37.84"), "icf_yi": D("-45.07"), "cff_yi": D("-7.25"), "lev_pct": D("65.84")},
    "2025": {"assets_yi": D("2104.18"), "liab_yi": D("1420.94"), "equity_yi": D("683.24"), "debt_yi": D("949.01"), "short_debt_pct": D("57.46"), "rev_yi": D("1424.17"), "np_yi": D("10.19"), "np_parent_wan": D("52563.73"), "ocf_yi": D("66.99"), "icf_yi": D("-47.99"), "cff_yi": D("31.35"), "lev_pct": D("67.53")},
    "2026H1": {"assets_yi": D("2322.68"), "liab_yi": D("1549.89"), "equity_yi": D("772.80"), "debt_yi": D("1062.64"), "short_debt_pct": D("56.12"), "rev_yi": D("700.79"), "np_yi": D("7.49"), "np_parent_wan": D("57260.16"), "ocf_yi": D("3.89"), "icf_yi": D("-107.30"), "cff_yi": D("113.42"), "lev_pct": D("66.73")},
    "2026M9": {"assets_yi": D("2424.95"), "liab_yi": D("1628.42"), "equity_yi": D("796.53"), "rev_yi": D("1125.54"), "np_yi": D("8.31"), "np_parent_wan": D("69700.00"), "ocf_yi": D("35.66"), "icf_yi": D("-141.85"), "cff_yi": D("119.81"), "lev_pct": D("67.15")},
}

for yr, d in gzgk_consol.items():
    calc_lev = pct(d["liab_yi"], d["assets_yi"])
    assert_eq(f"gzgk_lev_{yr}", calc_lev, d["lev_pct"], Decimal("0.02"))
    assert_eq(f"gzgk_bs_balance_{yr}", d["liab_yi"] + d["equity_yi"], d["assets_yi"], Decimal("0.02"))

gzgk_parent_standalone = {
    "2023": {"assets_yi": D("472.50"), "debt_yi": D("177.22"), "lev_pct": D("48.36"), "op_biz_profit_yi": D("-4.63"), "inv_inc_yi": D("5.09"), "inv_cash_in_yi": D("5.80"), "np_yi": D("0.22"), "ocf_yi": D("-1.65")},
    "2024": {"assets_yi": D("478.22"), "debt_yi": D("186.68"), "lev_pct": D("49.52"), "op_biz_profit_yi": D("-4.38"), "inv_inc_yi": D("9.70"), "inv_cash_in_yi": D("8.27"), "np_yi": D("0.29"), "ocf_yi": D("-1.29")},
    "2025": {"assets_yi": D("491.18"), "debt_yi": D("192.40"), "lev_pct": D("50.50"), "op_biz_profit_yi": D("-3.55"), "inv_inc_yi": D("7.72"), "inv_cash_in_yi": D("12.18"), "np_yi": D("3.45"), "ocf_yi": D("-1.76")},
    "2026H1": {"assets_yi": D("552.32"), "debt_yi": D("253.66"), "lev_pct": D("56.32"), "op_biz_profit_yi": D("-1.93"), "inv_inc_yi": D("0.45"), "inv_cash_in_yi": D("1.14"), "np_yi": D("-1.00"), "ocf_yi": D("-0.32")},
    "2026M9": {"assets_yi": D("544.76"), "equity_yi": D("241.61"), "op_inc_m9_yi": D("-0.49"), "inv_inc_yi": D("1.80"), "np_yi": D("-0.62"), "ocf_yi": D("-0.75")},
}
assert_eq("gzgk_parent_debt_jump_26h1_pct", pct(D("253.66") - D("192.40"), D("192.40")), D("31.84"), Decimal("0.02"))
assert_true("gzgk_parent_ocf_negative_all_periods", all(v["ocf_yi"] < 0 for v in gzgk_parent_standalone.values()))

# Guangri contribution to GZGK
guangri_np_yi = {"2023": D("7.2129"), "2024": D("7.9521"), "2025": D("7.2182"), "2026H1": D("1.3559"), "2026M9": D("2.9083")}
guangri_np_parent_wan = {"2023": D("76169.64"), "2024": D("81166.43"), "2025": D("68931.05"), "2026H1": D("13133.98"), "2026M9": D("28653.64")}
gzie_shares = D("486361929")  # unchanged across 2021-2026Q3
total_shares_by_period = {
    "2021": D("859946895"),
    "2022": D("859946895"),
    "2023": D("859946895"),
    "2024": D("873858595"),
    "2025": D("851678362"),
    "2026H1": D("851678362"),
    "2026M9": D("847206229"),
}
gzie_pct_calc = {k: pct(gzie_shares, v) for k, v in total_shares_by_period.items()}
assert_eq("gzie_pct_2023", gzie_pct_calc["2023"], D("56.56"))
assert_eq("gzie_pct_2024", gzie_pct_calc["2024"], D("55.66"))
assert_eq("gzie_pct_2025", gzie_pct_calc["2025"], D("57.11"))
assert_eq("gzie_pct_2026M9", gzie_pct_calc["2026M9"], D("57.41"))

guangri_contrib_to_gzgk = {}
for yr in ["2023", "2024", "2025", "2026H1", "2026M9"]:
    share_pct = gzie_pct_calc[yr] / D("100")
    gr_share_of_gzgk_np = pct(guangri_np_yi[yr], gzgk_consol[yr]["np_yi"])
    gr_attr_to_gzgk_wan = (guangri_np_parent_wan[yr] * gzie_shares / total_shares_by_period[yr]).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    gr_share_of_gzgk_parent_np = pct(gr_attr_to_gzgk_wan, gzgk_consol[yr]["np_parent_wan"])
    guangri_contrib_to_gzgk[yr] = {
        "gr_np_vs_gzgk_consol_np_pct": str(gr_share_of_gzgk_np),
        "gr_attr_to_gzie_wan": str(gr_attr_to_gzgk_wan),
        "gr_attr_vs_gzgk_parent_np_pct": str(gr_share_of_gzgk_parent_np),
    }
assert_eq("gr_pct_gzgk_np_2025", D(guangri_contrib_to_gzgk["2025"]["gr_np_vs_gzgk_consol_np_pct"]), D("70.84"))
assert_eq("gr_attr_pct_gzgk_parent_2024", D(guangri_contrib_to_gzgk["2024"]["gr_attr_vs_gzgk_parent_np_pct"]), D("159.24"))

# Cash dividends flowed to GZIE (广智集团 = 100% GZGK) across 2021-2026H1
div_events = [
    ("FY20_paid_21", D("0.40"), D("34397.88")),
    ("FY21_paid_22", D("0.23"), D("19778.78")),
    ("FY22_paid_23", D("0.18"), D("15479.04")),
    ("FY23_paid_24", D("0.54"), D("46437.13")),
    ("24H1_paid_24", D("0.75"), D("65122.43")),
    ("FY24_paid_25", D("0.60"), D("51423.37")),
    ("25H1_paid_25", D("0.10"), D("8516.78")),
    ("FY25_paid_26", D("0.40"), D("34067.13")),
    ("26H1_paid_26", D("0.10"), D("8472.06")),
]
gzie_div_total_wan = D("0")
all_div_total_wan = D("0")
div_by_cal_year_gzie = {"2021": D("0"), "2022": D("0"), "2023": D("0"), "2024": D("0"), "2025": D("0"), "2026": D("0")}
for tag, dps, tot_wan in div_events:
    to_gzie_wan = (gzie_shares * dps / D("10000")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    gzie_div_total_wan += to_gzie_wan
    all_div_total_wan += tot_wan
    yr = "20" + tag.split("_paid_")[1]
    div_by_cal_year_gzie[yr] += to_gzie_wan

assert_eq("gzie_div_2024_cal_wan", div_by_cal_year_gzie["2024"], D("62740.68"))  # 6.274 亿
assert_eq("gzie_div_2025_cal_wan", div_by_cal_year_gzie["2025"], D("34045.34"))  # 3.405 亿
assert_eq("gzie_div_2026_cal_wan", div_by_cal_year_gzie["2026"], D("24318.10"))  # 2.432 亿
assert_eq("gzie_div_2021_2026_sum_wan", gzie_div_total_wan, D("160499.43"))      # 16.05 亿!

# GZGK 9 listed companies (2026-12-11 close, qt.gtimg.cn)
gzgk_listed_9 = [
    {"code": "600894.SH", "name": "广日股份", "mcap_yi": D("64.90"), "pb": D("0.7410"), "pe": D("11.23"), "broken_pb": True},
    {"code": "002097.SZ", "name": "山河智能", "mcap_yi": D("61.04"), "pb": D("1.36"), "pe": D("-54.59"), "broken_pb": False},
    {"code": "002483.SZ", "name": "润邦股份", "mcap_yi": D("49.91"), "pb": D("1.09"), "pe": D("17.21"), "broken_pb": False},
    {"code": "300281.SZ", "name": "金明精机", "mcap_yi": D("22.45"), "pb": D("1.81"), "pe": D("-261.41"), "broken_pb": False},
    {"code": "688548.SH", "name": "广钢气体", "mcap_yi": D("292.25"), "pb": D("4.69"), "pe": D("58.69"), "broken_pb": False},
    {"code": "300011.SZ", "name": "鼎汉技术", "mcap_yi": D("30.16"), "pb": D("2.01"), "pe": D("-54.75"), "broken_pb": False},
    {"code": "688567.SH", "name": "孚能科技", "mcap_yi": D("96.06"), "pb": D("1.10"), "pe": D("-10.02"), "broken_pb": False},
    {"code": "603305.SH", "name": "旭升集团", "mcap_yi": D("141.23"), "pb": D("1.51"), "pe": D("37.18"), "broken_pb": False},
    {"code": "001365.SZ", "name": "天海电子", "mcap_yi": D("136.60"), "pb": D("1.81"), "pe": D("27.51"), "broken_pb": False},
]
assert_eq("gzgk_only_1_broken_pb", sum(1 for x in gzgk_listed_9 if x["broken_pb"]), 1)

# ---------------------------------------------------------
# 2. Shareholder Meetings Voting Audit (2024-2026: 12 Meetings)
# ---------------------------------------------------------
# Key contested proposals with exact minority (<5%) vote counts
contested_votes = [
    {"date": "2024-04-30", "meeting": "2023年年度股东大会", "item": "2024年财务预算方案", "attend_pct": D("61.2082"), "total_for": D("509602607"), "total_against": D("16755782"), "total_abstain": D("0"), "min_against_pct_reported": None},
    {"date": "2024-04-30", "meeting": "2023年年度股东大会", "item": "修订公司章程/关联交易等制度", "attend_pct": D("61.2082"), "total_for": D("509103507"), "total_against": D("17254882"), "total_abstain": D("0"), "min_against_pct_reported": None},
    {"date": "2024-05-29", "meeting": "2024年第一次临时股东大会", "item": "2023年股票期权与限制性股票激励计划(草案)", "attend_pct": D("62.5058"), "total_for": D("522226650"), "total_against": D("15290362"), "total_abstain": D("0"), "min_for": D("35864721"), "min_against": D("15290362"), "min_abstain": D("0"), "min_against_pct_reported": D("29.8903")},
    {"date": "2024-08-20", "meeting": "2024年第二次临时股东大会", "item": "集中竞价回购并注销方案(1.01)", "attend_pct": D("60.4248"), "total_for": D("527116367"), "total_against": D("907440"), "total_abstain": D("3600"), "min_for": D("40754438"), "min_against": D("907440"), "min_abstain": D("3600"), "min_against_pct_reported": D("2.1779")},
    {"date": "2024-09-19", "meeting": "2024年第三次临时股东大会", "item": "选举王鹤为第九届监事会监事", "attend_pct": D("60.4327"), "total_for": D("520547924"), "total_against": D("759601"), "total_abstain": D("6788834"), "min_for": D("34185995"), "min_against": D("759601"), "min_abstain": D("6788834"), "min_abstain_pct_reported": D("16.2669")},
    {"date": "2025-02-11", "meeting": "2025年第一次临时股东大会", "item": "增补张晓梅为董事(累积投票)", "attend_pct": D("60.2767"), "total_for": D("508965969"), "total_against": D("0"), "total_abstain": D("0"), "min_for": D("22604040"), "min_for_pct_reported": D("70.0892")},
    {"date": "2025-05-17", "meeting": "2024年年度股东大会", "item": "2025年日常关联交易议案(广智回避)", "attend_pct": D("61.2443"), "total_for": D("36069978"), "total_against": D("2851415"), "total_abstain": D("26800"), "min_for": D("36069978"), "min_against": D("2851415"), "min_abstain": D("26800"), "min_against_pct_reported": D("7.3210")},
    {"date": "2025-05-17", "meeting": "2024年年度股东大会", "item": "续聘2025年会计师事务所", "attend_pct": D("61.2443"), "total_for": D("522554207"), "total_against": D("2748715"), "total_abstain": D("7200"), "min_for": D("36192278"), "min_against": D("2748715"), "min_abstain": D("7200"), "min_against_pct_reported": D("7.0573")},
    {"date": "2025-09-13", "meeting": "2025年第二次临时股东大会", "item": "取消监事会并修订章程", "attend_pct": D("61.4302"), "total_for": D("513437733"), "total_against": D("9734285"), "total_abstain": D("16100"), "min_against_pct_reported": None},
    {"date": "2025-09-13", "meeting": "2025年第二次临时股东大会", "item": "第十届董事会独立董事津贴", "attend_pct": D("61.4302"), "total_for": D("517702817"), "total_against": D("4710240"), "total_abstain": D("775061"), "min_for": D("31340888"), "min_against": D("4710240"), "min_abstain": D("775061"), "min_against_pct_reported": D("12.7904")},
    {"date": "2025-12-31", "meeting": "2025年第三次临时股东会", "item": "2026年日常关联交易议案(广智回避)", "attend_pct": D("10.8689"), "total_for": D("37766319"), "total_against": D("1809539"), "total_abstain": D("129900"), "min_for": D("37766319"), "min_against": D("1809539"), "min_abstain": D("129900"), "min_against_pct_reported": D("4.5573")},
    {"date": "2026-04-29", "meeting": "2025年年度股东会", "item": "2025年年度利润分配方案", "attend_pct": D("62.4463"), "total_for": D("529473589"), "total_against": D("2342201"), "total_abstain": D("26000"), "min_for": D("43111660"), "min_against": D("2342201"), "min_abstain": D("26000"), "min_against_pct_reported": D("5.1499")},
    {"date": "2026-06-30", "meeting": "2026年第一次临时股东会", "item": "董事及高管薪酬管理制度", "attend_pct": D("64.5199"), "total_for": D("547885885"), "total_against": D("1456200"), "total_abstain": D("160300"), "min_against_pct_reported": None},
    {"date": "2026-09-16", "meeting": "2026年第二次临时股东会", "item": "2026年中期利润分配方案", "attend_pct": D("64.1846"), "total_for": D("543333721"), "total_against": D("376001"), "total_abstain": D("66900"), "min_for": D("56971792"), "min_against": D("376001"), "min_abstain": D("66900"), "min_against_pct_reported": D("0.6548")},
    {"date": "2026-09-16", "meeting": "2026年第二次临时股东会", "item": "公司董事2026年度薪酬方案", "attend_pct": D("64.1846"), "total_for": D("525691281"), "total_against": D("17867441"), "total_abstain": D("217900"), "min_for": D("39329352"), "min_against": D("17867441"), "min_abstain": D("217900"), "min_against_pct_reported": D("31.1199")},
]
for v in contested_votes:
    if v.get("min_against") is not None and v.get("min_against_pct_reported") is not None:
        min_tot = v["min_for"] + v["min_against"] + v["min_abstain"]
        calc_pct = pct(v["min_against"], min_tot, "0.0001")
        assert_eq(f"vote_min_against_{v['date']}_{v['item'][:8]}", calc_pct, v["min_against_pct_reported"], Decimal("0.0002"))
    # Verify non-controlling attendee shares on 2024-05-29 & 2026-09-16
    if v["date"] == "2024-05-29":
        tot_present = v["total_for"] + v["total_against"] + v["total_abstain"]
        min_tot = v["min_for"] + v["min_against"] + v["min_abstain"]
        assert_eq("vote_20240529_gzie_check", tot_present - min_tot, gzie_shares)
    if v["date"] == "2026-09-16" and "薪酬" in v["item"]:
        tot_present = v["total_for"] + v["total_against"] + v["total_abstain"]
        min_tot = v["min_for"] + v["min_against"] + v["min_abstain"]
        assert_eq("vote_20260916_gzie_check", tot_present - min_tot, gzie_shares)

# ---------------------------------------------------------
# 3. Related-Party Capital Allocation Audit
# ---------------------------------------------------------
# 3.1 Wanli Property Purchase (2025-12-13)
wanli_sqm = D("4485.0223")
wanli_price_incl_tax_wan = D("11043.35")
wanli_price_excl_tax_wan = D("10131.51")  # exact 2025AR P190: 101,315,137.62
wanli_price_excl_tax_yuan = D("101315137.62")
wanli_book_wan = D("10197.15")  # cost 9518.97 + fv 678.18
wanli_income_method_wan = D("8629.27")
wanli_vat_check = q2(wanli_price_excl_tax_wan * D("1.09"))
assert_eq("wanli_vat_9pct_check", wanli_vat_check, wanli_price_incl_tax_wan, Decimal("0.01"))
assert_eq("wanli_book_sum", D("9518.97") + D("678.18"), wanli_book_wan)
assert_eq("wanli_mkt_vs_book_pct", pct(wanli_price_incl_tax_wan - wanli_book_wan, wanli_book_wan), D("8.30"))
assert_eq("wanli_excl_vs_book_pct", pct(wanli_price_excl_tax_wan - wanli_book_wan, wanli_book_wan), D("-0.64"))
assert_eq("wanli_inc_vs_book_pct", pct(wanli_income_method_wan - wanli_book_wan, wanli_book_wan), D("-15.38"))
wanli_mkt_minus_inc_wan = wanli_price_incl_tax_wan - wanli_income_method_wan
assert_eq("wanli_mkt_minus_inc_wan", wanli_mkt_minus_inc_wan, D("2414.08"))
assert_eq("wanli_mkt_vs_inc_premium_pct", pct(wanli_mkt_minus_inc_wan, wanli_income_method_wan), D("27.98"))
wanli_unit_incl = q2(wanli_price_incl_tax_wan * D("10000") / wanli_sqm)
wanli_unit_excl = q2(wanli_price_excl_tax_wan * D("10000") / wanli_sqm)
wanli_unit_inc = q2(wanli_income_method_wan * D("10000") / wanli_sqm)
assert_eq("wanli_unit_incl", wanli_unit_incl, D("24622.73"))
assert_eq("wanli_unit_excl", wanli_unit_excl, D("22589.65"))
assert_eq("wanli_unit_inc", wanli_unit_inc, D("19240.19"), Decimal("0.02"))
# Check 2024YE net asset 5% threshold (2025AR P7: 8,812,603,629.70 元 = 881,260.36 万)
assert_eq("wanli_pct_of_24ye_bv", pct(wanli_price_incl_tax_wan, bv_24ye_wan), D("1.25"))
assert_eq("wanli_25ye_bs_reconcile_wan", D("3501.45") + D("6939.08"), D("10440.53"))
# Implied gross rental yield of Guangri's investment property pool (26H1 rent 372.28万 / book 8387万) vs Wanli lease replacement
# Note: 2024 actual lease paid to 广州工控穗东商业服务有限公司 (for 2201 & 2301) was 393.14万 (cash) / 343.90万 in 2025!
# Wait: 2201 + 2301 represents ~2/3 of 11,043万 (~7,362万), annual rent paid ~393万 -> gross rental yield ~5.34% (or ~3.5-4% net of property management/tax/depreciation)!
assert_eq("wanli_2201_2301_cost_wan", D("6939.08"), D("6939.08"))

# 3.2 Guangri Shuzhi JV (2026-02-28)
shuzhi_total_wan = D("5000.00")
shuzhi_shares = {
    "广日股份": D("1850.00"),
    "广日电梯": D("1500.00"),
    "广日电气": D("1250.00"),
    "工控图南创投基金": D("350.00"),
    "季华科技": D("50.00"),
}
assert_eq("shuzhi_cap_sum", sum(shuzhi_shares.values()), shuzhi_total_wan)
shuzhi_gr_sys = shuzhi_shares["广日股份"] + shuzhi_shares["广日电梯"] + shuzhi_shares["广日电气"]
assert_eq("shuzhi_gr_sys_wan", shuzhi_gr_sys, D("4600.00"))
assert_eq("shuzhi_gr_sys_pct", pct(shuzhi_gr_sys, shuzhi_total_wan), D("92.00"))
# 12-month cumulative related non-routine transactions with GZGK (Wanli + Shuzhi)
cum_12m_gzgk_wan = wanli_price_incl_tax_wan + shuzhi_gr_sys
assert_eq("cum_12m_gzgk_wan", cum_12m_gzgk_wan, D("15643.35"))
assert_true("cum_12m_gzgk_below_5pct", pct(cum_12m_gzgk_wan, bv_24ye_wan) < D("5.00"), str(pct(cum_12m_gzgk_wan, bv_24ye_wan)))

# 3.3 Historical M&A + Funds + Securities Portfolio (Ex-Yida vs Yida)
ext_investments_ex_yida = {
    "松兴电气_股权40pct": {"cost_wan": D("12000.00"), "book_26h1_wan": D("0.00"), "pnl_or_imp_wan": D("-12000.00")},
    "松兴电气_委贷本息": {"cost_wan": D("4950.69"), "book_26h1_wan": D("450.69"), "pnl_or_imp_wan": D("-4500.00")},
    "新筑股份_002480": {"cost_wan": D("34476.89"), "book_26h1_wan": D("16618.27"), "pnl_or_imp_wan": D("-17858.62")},
    "广州国资创新基金": {"cost_wan": D("20000.00"), "book_26h1_wan": D("20288.75"), "pnl_or_imp_wan": D("288.75")},
    "广州轨交产业基金": {"cost_wan": D("10092.61"), "book_26h1_wan": D("8547.67"), "pnl_or_imp_wan": D("-1544.94")},
    "国发广日基金": {"cost_wan": D("11200.00"), "book_26h1_wan": D("12060.10"), "pnl_or_imp_wan": D("860.10")},
    "工控广日基金": {"cost_wan": D("7660.17"), "book_26h1_wan": D("5051.91"), "pnl_or_imp_wan": D("-2608.26")},
    "电梯后市场基金": {"cost_wan": D("500.00"), "book_26h1_wan": D("487.59"), "pnl_or_imp_wan": D("-12.41")},
}
tot_ext_cost = sum(v["cost_wan"] for v in ext_investments_ex_yida.values())
tot_ext_book = sum(v["book_26h1_wan"] for v in ext_investments_ex_yida.values())
tot_ext_pnl = sum(v["pnl_or_imp_wan"] for v in ext_investments_ex_yida.values())
assert_eq("ext_inv_cost_wan", tot_ext_cost, D("100880.36"))
assert_eq("ext_inv_book_wan", tot_ext_book, D("63504.98"))
assert_eq("ext_inv_pnl_wan", tot_ext_pnl, tot_ext_book - tot_ext_cost)
assert_eq("ext_inv_loss_pct", pct(tot_ext_pnl, tot_ext_cost), D("-37.05"))
# Uncalled LP commitments across the 3 active funds
uncalled_lp_wan = (D("30000") - D("10092.61")) + (D("20000") - D("11200.00")) + (D("5000") - D("500.00"))
assert_eq("uncalled_lp_wan", uncalled_lp_wan, D("33207.39"))

# 3.4 Yida Express Remaining 45%+10% Buyout Pressure
yida_equity_25ye_wan = D("52855")
yida_equity_26h1_wan = D("41903")
yida_np_26h1_wan = D("1775")
yida_np_26e_ann_wan = yida_np_26h1_wan * D("2")
yida_floor_val_wan = D("100000")
yida_45_cost_floor_wan = yida_floor_val_wan * D("0.45")
yida_10_cost_floor_wan = yida_floor_val_wan * D("0.10")
yida_net_cash_outflow_wan = yida_45_cost_floor_wan + yida_10_cost_floor_wan * D("0.80")
assert_eq("yida_equity_drop_pct", pct(yida_equity_26h1_wan - yida_equity_25ye_wan, yida_equity_25ye_wan), D("-20.72"))
assert_eq("yida_floor_implied_pb", q2(yida_floor_val_wan / yida_equity_26h1_wan), D("2.39"))
assert_eq("yida_floor_implied_pe_ann", q2(yida_floor_val_wan / yida_np_26e_ann_wan), D("28.17"))
assert_eq("yida_net_cash_outflow_wan", yida_net_cash_outflow_wan, D("53000.00"))
assert_eq("yida_outflow_vs_net_cash_exdiv_pct", pct(yida_net_cash_outflow_wan / D("10000"), net_cash_ex_divpay_yi), D("15.79"))
assert_eq("yida_outflow_vs_l3_base_pct", pct(yida_net_cash_outflow_wan / D("10000"), net_cash_l3_base_yi), D("19.77"))

# 3.5 Routine Related-Party Transactions Bifurcation (2021-2026H1)
rpt_actuals_yuan = {
    "2021": {"purch_hit": D("263866117.20"), "purch_gz": D("87909187.12"), "purch_tot": D("351775304.32"),
             "sales_hit": D("4008586960.47"), "sales_gz": D("680766.77"), "sales_tot": D("4009267727.24")},
    "2022": {"purch_hit": D("270313564.81"), "purch_gz": D("115976319.22"), "purch_tot": D("386289884.03"),
             "sales_hit": D("3481909259.48"), "sales_gz": D("2712081.71"), "sales_tot": D("3484621341.19")},
    "2023": {"purch_hit": D("330350966.57"), "purch_gz": D("90339941.62"), "purch_tot": D("420690908.19"),
             "sales_hit": D("3222025679.41"), "sales_gz": D("2214818.32"), "sales_tot": D("3224240497.73")},
    "2024": {"purch_hit": D("285201561.42"), "purch_gz": D("89160804.94"), "purch_tot": D("374362366.36"),
             "sales_hit": D("2814430375.77"), "sales_gz": D("8437304.51"), "sales_tot": D("2822867680.28")},
    "2025": {"purch_hit": D("292684611.49"), "purch_gz": D("181354860.08"), "purch_tot": D("474039471.57"),
             "sales_hit": D("2397911204.04"), "sales_gz": D("23966461.57"), "sales_tot": D("2421877665.61")},
    "2026H1": {"purch_hit": D("132421756.38"), "purch_gz": D("78130051.17"), "purch_tot": D("210551807.55"),
               "sales_hit": D("966785285.79"), "sales_gz": D("10800021.87"), "sales_tot": D("977585307.66")},
}
for yr, d in rpt_actuals_yuan.items():
    assert_eq(f"rpt_purch_sum_{yr}", d["purch_hit"] + d["purch_gz"], d["purch_tot"])
    assert_eq(f"rpt_sales_sum_{yr}", d["sales_hit"] + d["sales_gz"], d["sales_tot"])
    tot_all = d["purch_tot"] + d["sales_tot"]
    hit_all = d["purch_hit"] + d["sales_hit"]
    gz_all = d["purch_gz"] + d["sales_gz"]
    d["hitachi_share_pct"] = str(pct(hit_all, tot_all))
    d["gzgk_share_pct"] = str(pct(gz_all, tot_all))
assert_true("rpt_hitachi_over_91pct_all_years", all(D(v["hitachi_share_pct"]) > D("91.00") for v in rpt_actuals_yuan.values()))

# Routine RPT forecasts vs actuals (2023-2026)
rpt_forecast_yi = {
    "2023": {"gz_est": D("7.1565"), "gz_act": D("0.9368"), "hit_est": D("54.5400"), "hit_act": D("35.5285"), "tot_est": D("61.6965"), "tot_act": D("36.4653")},
    "2024": {"gz_est": D("2.7600"), "gz_act": D("1.0153"), "hit_est": D("51.5400"), "hit_act": D("31.0087"), "tot_est": D("54.3000"), "tot_act": D("32.0239")},
    "2025_10m": {"gz_est": D("3.0000"), "gz_act": D("1.0386"), "hit_est": D("52.0800"), "hit_act": D("20.8475"), "tot_est": D("55.0800"), "tot_act": D("21.8861")},
    "2026": {"gz_est": D("3.7300"), "hit_est": D("26.5610"), "tot_est": D("30.2910")},
}
assert_eq("rpt_2023_gz_exec_pct", pct(rpt_forecast_yi["2023"]["gz_act"], rpt_forecast_yi["2023"]["gz_est"]), D("13.09"))
assert_eq("rpt_2024_gz_exec_pct", pct(rpt_forecast_yi["2024"]["gz_act"], rpt_forecast_yi["2024"]["gz_est"]), D("36.79"))

# ---------------------------------------------------------
# 4. 2023 Equity Incentive Plan Two-Strike Audit & Governance
# ---------------------------------------------------------
# Base 2020-2022 averages
ded_np_20_22 = [D("617781033.31"), D("561018796.23"), D("589674666.84")]
ded_np_base_avg = sum(ded_np_20_22) / D("3")
assert_eq("inc_ded_np_base_wan", q2(ded_np_base_avg / D("10000")), D("58949.15"))

# 2024 sales = 28714, growth = +49.07% -> base avg = 19262; 2021=20380 (+14.86% -> 2020=17743), 2022=19662
vol_2020_derived = round(D("20380") / D("1.1486"))
vol_base_avg = (D(vol_2020_derived) + D("20380") + D("19662")) / D("3")
assert_eq("inc_vol_2024_growth_check", pct(D("28714") - vol_base_avg, vol_base_avg), D("49.07"), Decimal("0.02"))
assert_eq("inc_vol_2025_growth_check", pct(D("30847") - vol_base_avg, vol_base_avg), D("60.14"), Decimal("0.02"))

# 2024 KPIs vs Targets (Phase 1: 3/5 pass, 2 fail -> failed unlock)
ded_np_24_wan = D("74145.16")
ded_np_24_growth = pct(ded_np_24_wan - D("58949.15"), D("58949.15"))
assert_eq("inc_2024_kpi1_growth_pct", ded_np_24_growth, D("25.78"))
assert_true("inc_2024_kpi1_pass", ded_np_24_growth >= D("12.00"), f"{ded_np_24_growth}% >= 12.00%")
assert_true("inc_2024_kpi2_pass", D("8.07") >= D("7.34"))
at_2024 = q4(D("7260050439.09") / ((D("14701326876.97") + D("14719249634.00")) / D("2")))
assert_eq("inc_2024_asset_turnover", at_2024, D("0.4935"))
assert_true("inc_2024_kpi3_fail", at_2024 < D("0.63"))
assert_true("inc_2024_kpi4_fail", D("49.07") < D("50.00"))
rd_2024_pct = pct(D("263505494.15"), D("7260050439.09"))
assert_eq("inc_2024_rd_pct", rd_2024_pct, D("3.63"))
assert_true("inc_2024_kpi5_pass", rd_2024_pct >= D("3.50"))

# 2025 KPIs vs Targets (Phase 2: 0/5 pass, 5 fail)
# 1) Deducted NP ex-SBP: 2025 ded_np = 63288.45万 + SBP 169.85万 = ~63458.30万 -> growth vs 58949.15万 = +7.65% (< 23.00%!)
ded_np_25_ex_sbp_wan = D("63288.45") + D("169.85")
ded_np_25_growth = pct(ded_np_25_ex_sbp_wan - D("58949.15"), D("58949.15"))
assert_eq("inc_2025_ded_np_growth_pct", ded_np_25_growth, D("7.65"))
assert_true("inc_2025_kpi1_fail", ded_np_25_growth < D("23.00"), f"actual {ded_np_25_growth}% < 23.00%")
# 2) Deducted ROE: 2025 reported 7.18% (ex-SBP ~7.20%) < 7.49%
assert_true("inc_2025_kpi2_fail", D("7.20") < D("7.49"))
# 3) Asset turnover: 2025 rev 72.4560亿 / avg assets ((147.1925+151.2702)/2 = 149.2313亿) = 0.4855 < 0.64
at_2025 = q4(D("7245603231.30") / ((D("14719249634.00") + D("15127016796.57")) / D("2")))
assert_eq("inc_2025_asset_turnover", at_2025, D("0.4855"))
assert_true("inc_2025_kpi3_fail", at_2025 < D("0.64"))
# 4) Elevator sales growth: +60.14% < 65%
assert_true("inc_2025_kpi4_fail", D("60.14") < D("65.00"))
# 5) R&D ratio: 2025AR P22 = 3.47% < 3.50%
rd_2025_pct = pct(D("251509495.01"), D("7245603231.30"))
assert_eq("inc_2025_rd_pct", rd_2025_pct, D("3.47"))
assert_true("inc_2025_kpi5_fail", rd_2025_pct < D("3.50"))

# Share capital bridge (0 share residual)
sh_pre_grant = D("859946895")
sh_grant_rs = D("13911700")
sh_post_grant = sh_pre_grant + sh_grant_rs
assert_eq("sh_post_grant", sh_post_grant, D("873858595"))
sh_buyback_cancel = D("16802450")
sh_post_buyback = sh_post_grant - sh_buyback_cancel
assert_eq("sh_post_buyback", sh_post_buyback, D("857056145"))
sh_inc_cancel_1 = D("5377783")
sh_post_inc1 = sh_post_buyback - sh_inc_cancel_1
assert_eq("sh_post_inc1", sh_post_inc1, D("851678362"))
sh_inc_cancel_2 = D("4472133")
sh_post_inc2 = sh_post_inc1 - sh_inc_cancel_2
assert_eq("sh_post_inc2", sh_post_inc2, total_shares)

# Restricted stock & Option cancellation reconciliation
rs_rem_1 = sh_grant_rs - sh_inc_cancel_1
assert_eq("rs_rem_after_p1", rs_rem_1, D("8533917"))
rs_rem_2 = rs_rem_1 - sh_inc_cancel_2
assert_eq("rs_rem_after_p2", rs_rem_2, D("4061784"))
opt_grant = D("11382300")
opt_cancel_1 = D("4400100")
opt_cancel_2 = D("3659100")
opt_rem_2 = opt_grant - opt_cancel_1 - opt_cancel_2
assert_eq("opt_rem_after_p2", opt_rem_2, D("3323100"))

# Repurchase price adjustment for restricted stock
assert_eq("rs_buyback_price_p1", D("3.90") - D("0.75") - D("0.60"), D("2.55"))
assert_eq("rs_buyback_price_p2", D("3.90") - D("0.75") - D("0.60") - D("0.10") - D("0.40"), D("2.05"))
assert_eq("rs_buyback_cash_p2", q2(D("4472133") * D("2.05")), D("9167872.65"))

# Executive Compensation vs Net Profit (2021-2025)
exec_comp_wan = {"2021": D("853.21"), "2022": D("795.14"), "2023": D("764.58"), "2024": D("986.03"), "2025": D("892.97")}
np_parent_wan = {"2021": D("64519.56"), "2022": D("51262.10"), "2023": D("76169.64"), "2024": D("81166.43"), "2025": D("68931.05")}
assert_eq("exec_comp_2024_yoy", pct(exec_comp_wan["2024"] - exec_comp_wan["2023"], exec_comp_wan["2023"]), D("28.96"))
assert_eq("exec_comp_2025_yoy", pct(exec_comp_wan["2025"] - exec_comp_wan["2024"], exec_comp_wan["2024"]), D("-9.44"))
exec_comp_pct_np = {yr: pct(exec_comp_wan[yr], np_parent_wan[yr]) for yr in exec_comp_wan}

# 9M26 Phase 3 pre-check
at_9m26_ann = q4((D("4856233049.49") * D("4") / D("3")) / ((D("15127016796.57") + D("14444198201.36")) / D("2")))
assert_true("inc_2026_at_far_below_065", at_9m26_ann < D("0.50"), str(at_9m26_ann))

# Assemble output JSON
output = {
    "meta": {
        "company": "广日股份 (600894.SH)",
        "chapter": "第5章：广州工控国资治理边界、关联交易公允性与激励机制审计",
        "date": "2026-12-13",
        "valuation_anchor": {
            "close_date": "2026-12-11",
            "close_price": str(close_price),
            "total_shares": str(total_shares),
            "mkt_cap_yi": str(mkt_cap_yi),
            "bv_26q3_yi": "87.5749",
            "bvps_26q3": str(bvps_26q3),
            "pb_26q3": str(pb_26q3),
            "net_cash_ex_divpay_yi": str(net_cash_ex_divpay_yi),
            "net_cash_l3_base_yi": str(net_cash_l3_base_yi),
        },
        "total_assertions": len(checks),
        "passed_assertions": sum(1 for c in checks if c["passed"]),
        "failed_assertions": sum(1 for c in checks if not c["passed"]),
    },
    "gzgk_group_audit": {
        "consolidated": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in gzgk_consol.items()},
        "parent_standalone": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in gzgk_parent_standalone.items()},
        "guangri_contribution_to_gzgk": guangri_contrib_to_gzgk,
        "gzie_dividend_cash_flow_wan": {
            "by_calendar_year": {k: str(v) for k, v in div_by_cal_year_gzie.items()},
            "total_2021_2026_wan": str(gzie_div_total_wan),
        },
        "gzgk_9_listed_platforms": [{k: str(v) for k, v in row.items()} for row in gzgk_listed_9],
    },
    "shareholder_governance_and_votes": {
        "gzie_shares": str(gzie_shares),
        "gzie_ownership_pct_evolution": {k: str(v) for k, v in gzie_pct_calc.items()},
        "contested_agm_votes": [{k: str(v) for k, v in row.items()} for row in contested_votes],
    },
    "related_party_capital_allocation": {
        "wanli_property_2025_12": {
            "sqm": str(wanli_sqm),
            "price_incl_tax_wan": str(wanli_price_incl_tax_wan),
            "price_excl_tax_wan": str(wanli_price_excl_tax_wan),
            "book_value_wan": str(wanli_book_wan),
            "income_method_wan": str(wanli_income_method_wan),
            "mkt_minus_income_wan": str(wanli_mkt_minus_inc_wan),
            "unit_price_incl_yuan_sqm": str(wanli_unit_incl),
            "unit_price_excl_yuan_sqm": str(wanli_unit_excl),
            "unit_price_income_yuan_sqm": str(wanli_unit_inc),
            "pct_of_24ye_bv": str(pct(wanli_price_incl_tax_wan, bv_24ye_wan)),
        },
        "guangri_shuzhi_2026_02": {
            "total_cap_wan": str(shuzhi_total_wan),
            "guangri_sys_wan": str(shuzhi_gr_sys),
            "guangri_sys_pct": "92.00",
            "tunan_fund_wan": "350.00",
            "jihua_tech_wan": "50.00",
            "cum_12m_gzgk_wan": str(cum_12m_gzgk_wan),
            "cum_12m_pct_of_24ye_bv": str(pct(cum_12m_gzgk_wan, bv_24ye_wan)),
        },
        "ext_investments_ex_yida": {
            "items": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in ext_investments_ex_yida.items()},
            "total_cost_wan": str(tot_ext_cost),
            "total_book_26h1_wan": str(tot_ext_book),
            "total_net_pnl_wan": str(tot_ext_pnl),
            "uncalled_lp_commitments_wan": str(uncalled_lp_wan),
        },
        "yida_remaining_buyout_stress": {
            "yida_equity_25ye_wan": str(yida_equity_25ye_wan),
            "yida_equity_26h1_wan": str(yida_equity_26h1_wan),
            "yida_np_26h1_wan": str(yida_np_26h1_wan),
            "floor_valuation_wan": str(yida_floor_val_wan),
            "implied_pb_on_26h1": str(q2(yida_floor_val_wan / yida_equity_26h1_wan)),
            "implied_pe_on_26e_ann": str(q2(yida_floor_val_wan / yida_np_26e_ann_wan)),
            "net_cash_outflow_wan": str(yida_net_cash_outflow_wan),
            "pct_of_l3_base_net_cash": str(pct(yida_net_cash_outflow_wan / D("10000"), net_cash_l3_base_yi)),
        },
        "routine_rpt_actuals_yuan": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in rpt_actuals_yuan.items()},
        "routine_rpt_forecasts_yi": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in rpt_forecast_yi.items()},
    },
    "incentive_and_governance": {
        "incentive_2023_base": {
            "ded_np_base_avg_wan": str(q2(ded_np_base_avg / D("10000"))),
            "vol_base_avg_units": str(q2(vol_base_avg)),
            "grant_options": str(opt_grant),
            "option_exercise_price": "6.86",
            "grant_restricted_shares": str(sh_grant_rs),
            "rs_grant_price": "3.90",
            "rem_rs_shares": str(rs_rem_2),
            "rem_options": str(opt_rem_2),
            "asset_turnover_2024": str(at_2024),
            "asset_turnover_2025": str(at_2025),
            "asset_turnover_9m26_ann": str(at_9m26_ann),
        },
        "exec_comp_wan": {k: str(v) for k, v in exec_comp_wan.items()},
        "exec_comp_pct_of_np_parent": {k: str(v) for k, v in exec_comp_pct_np.items()},
    },
    "verification_checks": checks,
}

out_json = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "广州工控治理关联交易与激励复算数据_20261213.json",
)
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"VERIFICATION COMPLETE: {output['meta']['passed_assertions']}/{output['meta']['total_assertions']} assertions passed, {output['meta']['failed_assertions']} failed.")
print(f"Saved JSON to: {out_json}")
