# -*- coding: utf-8 -*-
"""新集能源（601918.SH）第五章：央企治理地震穿透与百亿关联生态审计 Decimal(28) 复算校验脚本"""
from __future__ import annotations
import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

ROOT = Path(__file__).resolve().parent
SETUP_JSON = ROOT / "新集能源_立项复算_20261220.json"
CH1_JSON = ROOT / "新集能源_第一章业务全景与五矿成本基因复算_20261220.json"
CH2_JSON = ROOT / "新集能源_第二章煤电一体化真实ROIC与外购煤复算_20261220.json"
CH3_JSON = ROOT / "新集能源_第三章资产负债表排雷与真实FCFE复算_20261220.json"
CH4_JSON = ROOT / "新集能源_第四章估值体系现价反推与三栖同业横比复算_20261220.json"
KLINE_CACHE = ROOT / "601918_日线2016_20261218.json"
OUT_JSON = ROOT / "新集能源_第五章央企治理地震穿透与百亿关联生态复算_20261220.json"


def D(x) -> Decimal:
    return Decimal(str(x))


def r2(x: Decimal) -> str:
    return str(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def r4(x: Decimal) -> str:
    return str(x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


assertions: list[dict] = []


def check(name: str, cond: bool, detail: str = ""):
    assertions.append({"name": name, "passed": bool(cond), "detail": detail})
    if not cond:
        print(f"[FAIL] {name}: {detail}")


# ==============================================================================
# 0. Load cross-chapter frozen anchors
# ==============================================================================
setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
ch1 = json.loads(CH1_JSON.read_text(encoding="utf-8"))
ch2 = json.loads(CH2_JSON.read_text(encoding="utf-8"))
ch3 = json.loads(CH3_JSON.read_text(encoding="utf-8"))
ch4 = json.loads(CH4_JSON.read_text(encoding="utf-8"))
kline_data = json.loads(KLINE_CACHE.read_text(encoding="utf-8"))
kline_map = {row[0]: D(row[2]) for row in kline_data["rows"]}

price_1218 = D("10.56")
shares = D("2590541800")
mkt_cap_yi = (price_1218 * shares) / D("1e8")
bv_26q3_yi = D("184.0765")
ttm_rev_yi = D("159.95")
ttm_np_yi = D("24.0678")
fy23_np_yi = D("21.09")
fy24_np_yi = D("23.93")
fy25_np_yi = D("21.36")
fy25_rev_yi = D("122.80")
fy25_cost_yi = D("73.66")
fy24_rev_yi = D("127.27")
fy24_cost_yi = D("72.89")
fy25_tot_assets_yi = D(setup["balance_sheet_cash"]["2025-12-31"]["total_assets_yi"]) if "balance_sheet_cash" in setup and "2025-12-31" in setup["balance_sheet_cash"] and "total_assets_yi" in setup["balance_sheet_cash"]["2025-12-31"] else D("530.35")
# Read exact 25YE total assets directly from 25AR check via setup if present
cash_26q3_yi = D("35.2585")
free_cash_26q3_yi = D("19.6971")
tot_debt_26q3_yi = D("256.7023")

check("kline_1218_close_anchor", kline_map["2026-12-18"] == price_1218, f"{kline_map['2026-12-18']} vs {price_1218}")
check("mkt_cap_alignment_ch4", abs(mkt_cap_yi - D(ch4["xinji_anchor"]["market_cap_yi"])) < D("0.001"), f"{r4(mkt_cap_yi)} vs {ch4['xinji_anchor']['market_cap_yi']}")
check("bv_26q3_alignment", abs(bv_26q3_yi - D(ch4["xinji_anchor"]["bv_26q3_yi"])) < D("0.001"), f"{bv_26q3_yi} vs {ch4['xinji_anchor']['bv_26q3_yi']}")

# ==============================================================================
# 1. 中煤集团增持与无偿划转中煤（安徽）能源全链
# ==============================================================================
pre_shares = D("785292157")
inc_shares = D("41548769")
inc_amount_yuan = D("274839363.10")
post_shares = D("826840926")
check("cn_coal_share_roll_exact", pre_shares + inc_shares == post_shares, f"{pre_shares}+{inc_shares}={pre_shares+inc_shares} vs {post_shares}")

inc_avg_px = inc_amount_yuan / inc_shares
inc_pct = inc_shares / shares * D("100")
post_pct = post_shares / shares * D("100")
inc_curr_val_yi = (inc_shares * price_1218) / D("1e8")
inc_gain_yi = inc_curr_val_yi - inc_amount_yuan / D("1e8")
inc_gain_pct = (price_1218 / inc_avg_px - D("1")) * D("100")
transfer_val_yi = (post_shares * price_1218) / D("1e8")

check("cn_coal_inc_pct_161", abs(inc_pct - D("1.6039")) < D("0.01"), f"{r4(inc_pct)}%")
check("cn_coal_post_pct_3192", abs(post_pct - D("31.9177")) < D("0.01"), f"{r4(post_pct)}%")
check("cn_coal_inc_avg_px", abs(inc_avg_px - D("6.6149")) < D("0.001"), f"{r4(inc_avg_px)} yuan")
check("cn_coal_transfer_mkt_val", abs(transfer_val_yi - D("87.3144")) < D("0.001"), f"{r4(transfer_val_yi)} yi")

# China Coal Group 2023-2025 financials (from Acquisition Report p.26-30)
cc_group = {
    "2023": {"assets_yi": D("5252.0109"), "liab_yi": D("2936.1246"), "eq_total_yi": D("2315.8862"), "eq_parent_yi": D("1119.9761"), "rev_yi": D("2503.5017"), "np_total_yi": D("343.8214"), "np_parent_yi": D("152.5015"), "ocf_yi": D("601.2477"), "capex_yi": D("295.1272")},
    "2024": {"assets_yi": D("5602.5603"), "liab_yi": D("3094.0572"), "eq_total_yi": D("2508.5031"), "eq_parent_yi": D("1222.8665"), "rev_yi": D("2450.5169"), "np_total_yi": D("349.4303"), "np_parent_yi": D("158.7350"), "ocf_yi": D("472.3326"), "capex_yi": D("504.9059")},
    "2025": {"assets_yi": D("6088.2048"), "liab_yi": D("3367.2014"), "eq_total_yi": D("2721.0034"), "eq_parent_yi": D("1344.7775"), "rev_yi": D("2015.0120"), "np_total_yi": D("317.4167"), "np_parent_yi": D("150.5235"), "ocf_yi": D("342.4055"), "capex_yi": D("613.0993")},
}
for yr, g in cc_group.items():
    check(f"cc_group_bs_{yr}", abs(g["assets_yi"] - g["liab_yi"] - g["eq_total_yi"]) < D("0.01"), f"{yr}")
cc_debt_ratio_25 = cc_group["2025"]["liab_yi"] / cc_group["2025"]["assets_yi"] * D("100")
xinji_share_of_cc_assets_25 = fy25_tot_assets_yi / cc_group["2025"]["assets_yi"] * D("100")
xinji_share_of_cc_rev_25 = fy25_rev_yi / cc_group["2025"]["rev_yi"] * D("100")
xinji_share_of_cc_np_25 = fy25_np_yi / cc_group["2025"]["np_total_yi"] * D("100")
check("cc_group_debt_ratio_25", D("50") < cc_debt_ratio_25 < D("60"), f"{r2(cc_debt_ratio_25)}%")

# ==============================================================================
# 2. 董监高薪酬与关键管理人员报酬（2023-2025）
# ==============================================================================
exec_pay_ar = {
    "2023": {"total_wan": D("1288.93"), "key_mgmt_wan": D("832.3341"), "np_yi": fy23_np_yi},
    "2024": {"total_wan": D("1670.60"), "key_mgmt_wan": D("1506.6701"), "np_yi": fy24_np_yi},
    "2025": {"total_wan": D("1034.37"), "key_mgmt_wan": D("977.9818"), "np_yi": fy25_np_yi},
}
# Verify 2025AR per-person pay sum exact = 1,034.37 wan
pay_2025_items = [
    D("34.93"),   # 刘峰
    D("63.62"),   # 孙凯
    D("13.99"),   # 钱德兴
    D("13.80"),   # 黄国良
    D("10.35"),   # 姚直书
    D("60.39"),   # 张学锁
    D("99.28"),   # 程茂玖
    D("130.27"),  # 万磊
    D("128.16"),  # 渠慎杰
    D("37.21"),   # 张全平
    D("100.90"),  # 王绪民
    D("98.39"),   # 王世仓
    D("94.93"),   # 戴斐
    D("133.20"),  # 王志根（离任）
    D("14.95"),   # 崔利国（离任）
]
check("pay_2025_table_sum_exact", sum(pay_2025_items) == D("1034.37"), f"sum={sum(pay_2025_items)} vs 1034.37")
# 2025AR note: 吴春潮 2025年报未单列于此页？Verify count: 15 paid + 3 unpaid (潘红霞/彭卫东/孔令勇/吴凤东 = 4 unpaid)
pay_pct_np = {yr: v["total_wan"] / (v["np_yi"] * D("10000")) * D("100") for yr, v in exec_pay_ar.items()}
pay_2025_yoy = (exec_pay_ar["2025"]["total_wan"] / exec_pay_ar["2024"]["total_wan"] - D("1")) * D("100")
key_mgmt_2025_yoy = (exec_pay_ar["2025"]["key_mgmt_wan"] / exec_pay_ar["2024"]["key_mgmt_wan"] - D("1")) * D("100")
check("pay_2025_yoy_drop", abs(pay_2025_yoy - D("-38.0839")) < D("0.01"), f"{r2(pay_2025_yoy)}%")
check("pay_pct_np_low", all(p < D("1.00") for p in pay_pct_np.values()), {k: r4(v) for k, v in pay_pct_np.items()})

# ==============================================================================
# 3. 2024-2026 历次股东（大）会 5% 以下中小股东表决校验
# ==============================================================================
votes = [
    ("2023AGM (2024-04-26)", "议案4 2023年度利润分配", 132527463, 42500, 0),
    ("2023AGM (2024-04-26)", "议案6 中国中煤关联交易", 72828827, 59741136, 0),
    ("2025EGM1 (2025-02-21)", "议案1 中国中煤关联交易", 163004675, 18771314, 524506),
    ("2025EGM1 (2025-02-21)", "议案2 董监高责任险", 178311288, 3403441, 585766),
    ("2024AGM (2025-06-27)", "议案4 2024年度利润分配", 230371193, 2452904, 302000),
    ("2024AGM (2025-06-27)", "议案6 中国中煤24关联交易执行", 226827910, 5992187, 306000),
    ("2024AGM (2025-06-27)", "议案7 续聘2025审计机构", 230990693, 1775604, 359800),
    ("2026EGM1 (2026-01-23)", "议案1 2025特别分红预案", 36245237, 1700845, 69220),
    ("2026EGM1 (2026-01-23)", "议案2 中国中煤26关联交易", 32422474, 4581008, 1011820),
    ("2025AGM (2026-06-12)", "议案2 2025年度利润分配", 177008232, 2506612, 76900),
    ("2025AGM (2026-06-12)", "议案3 中国中煤25关联交易执行", 174263589, 5199755, 128400),
    ("2025AGM (2026-06-12)", "议案4 续聘2026审计机构", 177328632, 2003512, 259600),
    ("2025AGM (2026-06-12)", "议案7 2026董事薪酬方案", 177135532, 2385512, 70700),
    ("2025AGM (2026-06-12)", "议案8 选举第十一届董事", 177447232, 2012812, 131700),
    ("2026EGM2 (2026-12-18)", "议案1 续签中煤财务公司协议", 514392732, 4184059, 1007300),
    ("2026EGM2 (2026-12-18)", "议案4 2026Q3分红预案", 517856431, 596560, 1131100),
    ("2026EGM2 (2026-12-18)", "议案5 同业竞争延期至2031", 517696731, 1880060, 7300),
    ("2026EGM2 (2026-12-18)", "议案6 中国中煤27关联交易", 514388651, 4187640, 1007800),
]
vote_out = []
for mtg, item, agree, opp, abst in votes:
    tot = D(agree + opp + abst)
    ag_p = D(agree) / tot * D("100")
    op_p = D(opp) / tot * D("100")
    ab_p = D(abst) / tot * D("100")
    dissent_p = D(opp + abst) / tot * D("100")
    vote_out.append({
        "meeting": mtg, "item": item, "agree": agree, "oppose": opp, "abstain": abst, "total": int(tot),
        "agree_pct": r4(ag_p), "oppose_pct": r4(op_p), "abstain_pct": r4(ab_p), "dissent_pct": r4(dissent_p),
    })
# Spot checks against CNINFO PDFs
check("vote_2023agm_rpt_oppose_4506", abs(D(vote_out[1]["oppose_pct"]) - D("45.0639")) < D("0.001"), vote_out[1]["oppose_pct"])
check("vote_2025egm1_rpt_dissent_1058", abs(D(vote_out[2]["dissent_pct"]) - D("10.5847")) < D("0.001"), vote_out[2]["dissent_pct"])
check("vote_2026egm1_rpt_dissent_1471", abs(D(vote_out[8]["dissent_pct"]) - D("14.7121")) < D("0.001"), vote_out[8]["dissent_pct"])
check("vote_2026egm2_fc_dissent_100", abs(D(vote_out[14]["dissent_pct"]) - D("0.9992")) < D("0.001"), vote_out[14]["dissent_pct"])
check("vote_2026egm2_rpt_dissent_100", abs(D(vote_out[17]["dissent_pct"]) - D("1.0000")) < D("0.001"), vote_out[17]["dissent_pct"])

# ==============================================================================
# 4. 二/三股东筹码排雷（国华冻结 & 新集煤电质押置换）
# ==============================================================================
guohua_shares = D("196707787")
guohua_frozen = D("11441586")
guohua_pct_total = guohua_shares / shares * D("100")
guohua_frozen_pct_self = guohua_frozen / guohua_shares * D("100")
guohua_frozen_pct_total = guohua_frozen / shares * D("100")
guohua_frozen_val_yi = (guohua_frozen * price_1218) / D("1e8")

check("guohua_pct_759", abs(guohua_pct_total - D("7.5933")) < D("0.01"), f"{r4(guohua_pct_total)}%")
check("guohua_frozen_pct_self", abs(guohua_frozen_pct_self - D("5.8165")) < D("0.01"), f"{r4(guohua_frozen_pct_self)}%")

xjmd_shares = D("185902860")
xjmd_pct_total = xjmd_shares / shares * D("100")
xjmd_old_gy = D("72700000")
xjmd_old_hn = D("19450000")
xjmd_old_tot = xjmd_old_gy + xjmd_old_hn
xjmd_new_zx_sec = D("13000000")
xjmd_new_zx_trust = D("79950000")
xjmd_new_tot = xjmd_new_zx_sec + xjmd_new_zx_trust

check("xjmd_old_sum_9215w", xjmd_old_tot == D("92150000"), str(xjmd_old_tot))
check("xjmd_new_sum_9295w", xjmd_new_tot == D("92950000"), str(xjmd_new_tot))
xjmd_net_add = xjmd_new_tot - xjmd_old_tot
xjmd_ratio_vs_hn = xjmd_new_tot / xjmd_old_hn
xjmd_ratio_vs_old_tot = xjmd_new_tot / xjmd_old_tot
xjmd_pledge_pct_self = xjmd_new_tot / xjmd_shares * D("100")
xjmd_pledge_pct_total = xjmd_new_tot / shares * D("100")
px_20261120 = kline_map["2026-11-20"]
px_20261021 = kline_map["2026-10-21"]
px_20260211 = kline_map["2026-02-11"]
px_20251104 = kline_map["2025-11-04"]

xjmd_val_1120_yi = (xjmd_new_tot * px_20261120) / D("1e8")
xjmd_val_1218_yi = (xjmd_new_tot * price_1218) / D("1e8")
check("xjmd_pledge_pct_5000", abs(xjmd_pledge_pct_self - D("50.00")) < D("0.01"), f"{r4(xjmd_pledge_pct_self)}%")
check("xjmd_net_add_80w", xjmd_net_add == D("800000"), str(xjmd_net_add))
check("xjmd_val_1218_982yi", abs(xjmd_val_1218_yi - D("9.8155")) < D("0.001"), r4(xjmd_val_1218_yi))

# Pledge stress band: LTV 40%/50%, warning ratio 160%/150%, close ratio 140%/130%
pledge_stress = []
for ltv_label, ltv in [("40%", D("0.40")), ("50%", D("0.50"))]:
    loan_yi = xjmd_val_1120_yi * ltv
    warn_px = px_20261120 * ltv * D("1.60")
    close_px = px_20261120 * ltv * D("1.40")
    cushion_close = (D("1") - close_px / price_1218) * D("100")
    pledge_stress.append({
        "ltv": ltv_label,
        "est_loan_yi": r2(loan_yi),
        "warn_px_160": r2(warn_px),
        "close_px_140": r2(close_px),
        "drawdown_from_1218_to_close_pct": r2(cushion_close),
    })

# ==============================================================================
# 5. 100.24 亿元日常关联生态审计（2024-2027 预算与实绩）
# ==============================================================================
cc_rpt = {
    "2024_budget": {"finance": D("150000.00"), "equip_mat": D("99404.00"), "eng_labor": D("50511.00"), "coal_power": D("400000.00"), "total": D("699915.00")},
    "2024_actual": {"finance": D("62878.31"), "equip_mat": D("98770.94"), "eng_labor": D("54111.32"), "coal_power": D("248041.06"), "total": D("463801.63")},
    "2025_budget": {"finance": D("130000.00"), "equip_mat": D("114385.97"), "eng_labor": D("52342.83"), "coal_power": D("370904.13"), "total": D("667632.93")},
    "2025_actual": {"finance": D("6209.87"), "equip_mat": D("73525.28"), "eng_labor": D("48855.59"), "coal_power": D("247547.53"), "total": D("376138.27")},
    "2026_budget": {"finance": D("130000.00"), "equip_mat": D("159718.00"), "eng_labor": D("61540.00"), "coal_power": D("571274.00"), "total": D("922532.00")},
    "2026_10m_actual": {"finance": D("45280.62"), "equip_mat": D("48942.58"), "eng_labor": D("34774.83"), "coal_power": D("375144.32"), "total": D("504142.35")},
    "2027_budget": {"finance": D("50000.00"), "equip_mat": D("106200.00"), "eng_labor": D("54978.66"), "coal_power": D("708000.00"), "total": D("919178.66")},
}
for k, v in cc_rpt.items():
    s = v["finance"] + v["equip_mat"] + v["eng_labor"] + v["coal_power"]
    check(f"cc_rpt_sum_{k}", s == v["total"], f"{s} vs {v['total']}")

chuyuan_rpt = {
    "2024_budget": D("59836.84"),
    "2024_actual": D("57153.53"),
    "2025_budget": D("61624.22"),
    "2025_actual": D("56968.13"),
    "2026_budget": D("75724.93"),
    "2026_10m_actual": D("49363.76"),
    "2027_budget": D("83249.21"),
}
# Exact reconciliation of 2025AR Chuyuan Note 14 vs execution announcement
cy_25ar_purch = D("543050026.54")
cy_25ar_sale = D("24789027.64")
cy_25ar_lease_out = D("851325.30")
cy_25ar_lease_in = D("990825.68")
cy_25ar_sum_wan = (cy_25ar_purch + cy_25ar_sale + cy_25ar_lease_out + cy_25ar_lease_in) / D("10000")
check("chuyuan_2025ar_exact_match_exec", abs(cy_25ar_sum_wan - chuyuan_rpt["2025_actual"]) < D("0.01"), f"{r2(cy_25ar_sum_wan)} vs {chuyuan_rpt['2025_actual']}")

# 2025AR sales to China Coal entities vs execution announcement
cc_25ar_sales = D("1604040952.61") + D("660634495.64") + D("210799850.74") + D("6615462.40") + D("4418.34")
cc_25ar_sales_wan = cc_25ar_sales / D("10000")
cc_25ar_sales_diff_wan = cc_25ar_sales_wan - cc_rpt["2025_actual"]["coal_power"]
check("cc_2025_sales_near_match_exec", abs(cc_25ar_sales_diff_wan - D("661.99")) < D("1.0"), f"diff={r2(cc_25ar_sales_diff_wan)} wan (Hami+Xian)")

# Total 2027 RPT cap = 91.9179 + 8.3249 = 100.2428 yi
cap_2027_total_wan = cc_rpt["2027_budget"]["total"] + chuyuan_rpt["2027_budget"]
cap_2027_total_yi = cap_2027_total_wan / D("10000")
cap_2027_ex_fin_yi = (cc_rpt["2027_budget"]["total"] - cc_rpt["2027_budget"]["finance"] + chuyuan_rpt["2027_budget"]) / D("10000")
check("rpt_2027_cap_10024yi", abs(cap_2027_total_yi - D("100.2428")) < D("0.001"), r4(cap_2027_total_yi))

# 2026H1 Nanjing Coal surge check (external coal procurement ramp for non-minemouth plants)
nj_26h1 = D("927923476.56") / D("1e8")
nj_25h1 = D("1701275.77") / D("1e8")
rpt_purch_26h1 = D("1928654535.32") / D("1e8")
rpt_purch_25h1 = D("622670180.06") / D("1e8")
nj_yoy_x = nj_26h1 / nj_25h1
rpt_purch_yoy_pct = (rpt_purch_26h1 / rpt_purch_25h1 - D("1")) * D("100")
check("nj_26h1_surge_over_500x", nj_yoy_x > D("500"), f"{r2(nj_yoy_x)}x")

# Ratios vs revenue/cost
cc_coal_27_vs_25_pct = (cc_rpt["2027_budget"]["coal_power"] / cc_rpt["2025_actual"]["coal_power"] - D("1")) * D("100")
cc_27_coal_share_of_cap = cc_rpt["2027_budget"]["coal_power"] / cap_2027_total_wan * D("100")
rpt_25_actual_ex_fin_yi = (cc_rpt["2025_actual"]["total"] - cc_rpt["2025_actual"]["finance"] + chuyuan_rpt["2025_actual"]) / D("10000")
rpt_27_cap_vs_ttm_rev = cap_2027_total_yi / ttm_rev_yi * D("100")
rpt_25_sales_pct_rev = (cc_rpt["2025_actual"]["coal_power"] / D("10000")) / fy25_rev_yi * D("100")
check("cc_27_coal_vs_25_186pct", abs(cc_coal_27_vs_25_pct - D("186.0057")) < D("0.05"), f"{r2(cc_coal_27_vs_25_pct)}%")

# ==============================================================================
# 6. 中煤财务公司 2023-2026H1 存贷审计与净利息摩擦
# ==============================================================================
fc_years = {
    "2023": {
        "dep_beg": D("960894719.27"), "dep_in": D("41539703644.84"), "dep_out": D("41277863609.48"), "dep_end": D("1222734754.63"),
        "dep_int": D("6406630.46"), "dep_daily_avg": None,
        "loan_beg": D("317930000.00"), "loan_in": D("500000000.00"), "loan_out": D("0.00"), "loan_end": D("817930000.00"),
        "loan_int": D("16396023.13"),
    },
    "2024": {
        "dep_beg": D("1222734754.63"), "dep_in": D("47814898669.87"), "dep_out": D("47966851495.38"), "dep_end": D("1070781929.12"),
        "dep_int": D("4992285.33"), "dep_daily_avg": D("763362700.00"),
        "loan_beg": D("817930000.00"), "loan_in": D("628783149.46"), "loan_out": D("2000000.00"), "loan_end": D("1444713149.46"),
        "loan_int": D("31707274.32"),
    },
    "2025": {
        "dep_beg": D("1070781929.12"), "dep_in": D("42223085963.12"), "dep_out": D("42106362509.83"), "dep_end": D("1187505382.41"),
        "dep_int": D("7009442.88"), "dep_daily_avg": D("1094382400.00"),
        "loan_beg": D("1444713149.46"), "loan_in": D("3000000.00"), "loan_out": D("515930000.00"), "loan_end": D("931783149.46"),
        "loan_int": D("34080459.93"),
    },
}
fc_summary = {}
for yr, f in fc_years.items():
    check(f"fc_dep_roll_{yr}", f["dep_beg"] + f["dep_in"] - f["dep_out"] == f["dep_end"], yr)
    check(f"fc_loan_roll_{yr}", f["loan_beg"] + f["loan_in"] - f["loan_out"] == f["loan_end"], yr)
    dep_avg_bs = (f["dep_beg"] + f["dep_end"]) / D("2")
    dep_denom = f["dep_daily_avg"] if f["dep_daily_avg"] is not None else dep_avg_bs
    dep_rate_daily = (f["dep_int"] / dep_denom) * D("100")
    dep_rate_bs = (f["dep_int"] / dep_avg_bs) * D("100")
    loan_avg_bs = (f["loan_beg"] + f["loan_end"]) / D("2")
    loan_rate_bs = (f["loan_int"] / loan_avg_bs) * D("100")
    net_dep_end_yi = (f["dep_end"] - f["loan_end"]) / D("1e8")
    fc_summary[yr] = {
        "dep_end_yi": r4(f["dep_end"] / D("1e8")),
        "dep_daily_avg_yi": r4(f["dep_daily_avg"] / D("1e8")) if f["dep_daily_avg"] else None,
        "dep_int_wan": r2(f["dep_int"] / D("10000")),
        "dep_rate_daily_pct": r4(dep_rate_daily) if f["dep_daily_avg"] else None,
        "dep_rate_avg_bs_pct": r4(dep_rate_bs),
        "loan_end_yi": r4(f["loan_end"] / D("1e8")),
        "loan_int_wan": r2(f["loan_int"] / D("10000")),
        "loan_rate_avg_bs_pct": r4(loan_rate_bs),
        "net_dep_minus_loan_end_yi": r4(net_dep_end_yi),
        "spread_bps": r2((loan_rate_bs - dep_rate_daily) * D("100")),
    }

# Cross-year continuity checks
check("fc_roll_23_to_24_dep", fc_years["2023"]["dep_end"] == fc_years["2024"]["dep_beg"], "23->24 dep")
check("fc_roll_24_to_25_dep", fc_years["2024"]["dep_end"] == fc_years["2025"]["dep_beg"], "24->25 dep")
check("fc_roll_23_to_24_loan", fc_years["2023"]["loan_end"] == fc_years["2024"]["loan_beg"], "23->24 loan")
check("fc_roll_24_to_25_loan", fc_years["2024"]["loan_end"] == fc_years["2025"]["loan_beg"], "24->25 loan")

# 2025 end reconcile with China Coal entrusted loan 1793 wan
cc_entrust_25 = D("17930000.00")
check("fc_plus_entrust_25_exact", fc_years["2025"]["loan_end"] + cc_entrust_25 == D("949713149.46"), "931.78+17.93=949.71m")

# 2026H1 finance company roll & ratios
fc_26h1_dep_beg = D("1187505382.41")
fc_26h1_dep_in = D("17488746433.24")
fc_26h1_dep_out = D("17273893974.67")
fc_26h1_dep_end = D("1402357840.98")
fc_26h1_dep_daily = D("1437000000.00")
fc_26h1_loan_end = D("1013356690.72")
fc_26h1_loan_total_w_entrust = fc_26h1_loan_end + cc_entrust_25
check("fc_26h1_dep_roll_exact", fc_26h1_dep_beg + fc_26h1_dep_in - fc_26h1_dep_out == fc_26h1_dep_end, "26H1 dep")
check("fc_26h1_loan_entrust_exact", fc_26h1_loan_total_w_entrust == D("1031286690.72"), "26H1 loan+entrust")

# Deposit share of cash (25YE & 26H1)
cash_25ye_yi = D("24.7817")
free_cash_25ye_yi = D("14.1014")
cash_26h1_yi = D("33.0204")
free_cash_26h1_yi = D("17.4591")
fc_dep_25_pct_cash = (fc_years["2025"]["dep_end"] / D("1e8")) / cash_25ye_yi * D("100")
fc_dep_26h1_pct_cash = (fc_26h1_dep_end / D("1e8")) / cash_26h1_yi * D("100")
fc_dep_26h1_pct_free = (fc_26h1_dep_end / D("1e8")) / free_cash_26h1_yi * D("100")
fc_26h1_net_yi = (fc_26h1_dep_end - fc_26h1_loan_end) / D("1e8")
# Deposit cap = 5% of FY25 audited total assets (20260822 announcement states 265,174.02 wan = 26.5174 yi)
fc_cap_2026_yi = D("26.517402")
check("fc_cap_matches_5pct_530yi", abs(fc_cap_2026_yi / D("0.05") - D("530.3480")) < D("0.01"), f"implied FY25 assets={r2(fc_cap_2026_yi/D('0.05'))}")

# Friction cost estimates (vs market 1.15% / 1.50% / debt 2.40% opportunity cost on 26H1 daily avg 14.37 yi)
avg_dep_26h1_yi = D("14.37")
friction_vs_115_wan = avg_dep_26h1_yi * D("10000") * (D("1.15") - D("0.6405")) / D("100")
friction_vs_240_wan = avg_dep_26h1_yi * D("10000") * (D("2.40") - D("0.6405")) / D("100")
# Also check exact 2025 friction on 10.9438 yi daily avg vs 2.40% / 1.15%
dep_rate_25_d = fc_years["2025"]["dep_int"] / fc_years["2025"]["dep_daily_avg"] * D("100")
friction_25_vs_debt_wan = (fc_years["2025"]["dep_daily_avg"] / D("10000")) * (D("2.40") - dep_rate_25_d) / D("100")
friction_25_vs_115_wan = (fc_years["2025"]["dep_daily_avg"] / D("10000")) * (D("1.15") - dep_rate_25_d) / D("100")
# Note net-position friction (only excess deposit above loan: 14.37 - 10.13 = 4.24 yi in 26H1)
excess_dep_26h1_yi = avg_dep_26h1_yi - (fc_26h1_loan_end / D("1e8"))
friction_26h1_excess_vs_240_wan = excess_dep_26h1_yi * D("10000") * (D("2.40") - dep_rate_25_d) / D("100")
check("fc_26h1_excess_dep_424yi", abs(excess_dep_26h1_yi - D("4.2364")) < D("0.01"), r4(excess_dep_26h1_yi))

# Check finance company regulatory ratio sanity
fc_co_26h1 = {"assets_yi": D("1132.99"), "liab_yi": D("998.12"), "equity_yi": D("134.87"), "car_pct": D("26.93"), "npl_pct": D("0.00"), "ldr_pct": D("28.01")}
check("fc_co_bs_26h1", fc_co_26h1["assets_yi"] - fc_co_26h1["liab_yi"] == fc_co_26h1["equity_yi"], "1132.99-998.12=134.87")

# ==============================================================================
# 7. Output summary JSON
# ==============================================================================
passed_cnt = sum(1 for a in assertions if a["passed"])
failed_cnt = sum(1 for a in assertions if not a["passed"])

out = {
    "meta": {
        "chapter": "第5章 央企治理地震穿透与百亿关联生态审计",
        "code": "601918.SH",
        "frozen_date": "2026-12-18",
        "close_price": r2(price_1218),
        "total_shares": int(shares),
        "mkt_cap_yi": r4(mkt_cap_yi),
        "assertions_total": len(assertions),
        "assertions_passed": passed_cnt,
        "assertions_failed": failed_cnt,
    },
    "china_coal_transfer_and_increase": {
        "pre_increase_shares": int(pre_shares),
        "increase_shares": int(inc_shares),
        "increase_pct_total": r4(inc_pct),
        "increase_amount_yuan": str(inc_amount_yuan),
        "increase_avg_price": r4(inc_avg_px),
        "increase_curr_value_yi": r4(inc_curr_val_yi),
        "increase_unrealized_gain_yi": r4(inc_gain_yi),
        "increase_unrealized_gain_pct": r2(inc_gain_pct),
        "post_shares_to_transfer": int(post_shares),
        "post_pct_total": r4(post_pct),
        "transfer_mkt_value_yi": r4(transfer_val_yi),
        "china_coal_group_2025": {
            "assets_yi": r4(cc_group["2025"]["assets_yi"]),
            "rev_yi": r4(cc_group["2025"]["rev_yi"]),
            "np_total_yi": r4(cc_group["2025"]["np_total_yi"]),
            "np_parent_yi": r4(cc_group["2025"]["np_parent_yi"]),
            "debt_ratio_pct": r2(cc_debt_ratio_25),
            "xinji_assets_share_pct": r2(xinji_share_of_cc_assets_25),
            "xinji_rev_share_pct": r2(xinji_share_of_cc_rev_25),
            "xinji_np_share_pct": r2(xinji_share_of_cc_np_25),
        },
    },
    "exec_compensation_2023_2025": {
        yr: {
            "total_ar_wan": r2(v["total_wan"]),
            "key_mgmt_note_wan": r2(v["key_mgmt_wan"]),
            "pct_of_parent_np": r4(pay_pct_np[yr]),
        }
        for yr, v in exec_pay_ar.items()
    } | {"yoy_2025_total_pct": r2(pay_2025_yoy), "yoy_2025_key_mgmt_pct": r2(key_mgmt_2025_yoy)},
    "shareholder_votes_under_5pct": vote_out,
    "shareholder_chips_audit": {
        "guohua": {
            "shares": int(guohua_shares),
            "pct_total": r4(guohua_pct_total),
            "frozen_shares": int(guohua_frozen),
            "frozen_pct_of_self": r4(guohua_frozen_pct_self),
            "frozen_pct_of_total": r4(guohua_frozen_pct_total),
            "frozen_mkt_value_yi": r4(guohua_frozen_val_yi),
        },
        "xinji_meidian": {
            "shares": int(xjmd_shares),
            "pct_total": r4(xjmd_pct_total),
            "old_guoyuan_shares": int(xjmd_old_gy),
            "old_huainan_shares": int(xjmd_old_hn),
            "old_total_shares": int(xjmd_old_tot),
            "new_citic_sec_shares": int(xjmd_new_zx_sec),
            "new_citic_trust_shares": int(xjmd_new_zx_trust),
            "new_total_shares": int(xjmd_new_tot),
            "net_change_shares": int(xjmd_net_add),
            "ratio_vs_huainan_oct23": r2(xjmd_ratio_vs_hn),
            "ratio_vs_old_peak": r4(xjmd_ratio_vs_old_tot),
            "new_pct_of_self": r4(xjmd_pledge_pct_self),
            "new_pct_of_total": r4(xjmd_pledge_pct_total),
            "close_20251104": r2(px_20251104),
            "close_20260211": r2(px_20260211),
            "close_20261021": r2(px_20261021),
            "close_20261120": r2(px_20261120),
            "pledge_val_20261120_yi": r4(xjmd_val_1120_yi),
            "pledge_val_20261218_yi": r4(xjmd_val_1218_yi),
            "stress_bands": pledge_stress,
        },
    },
    "related_party_ecosystem": {
        "china_coal_wan": {k: {ik: r2(iv) for ik, iv in v.items()} for k, v in cc_rpt.items()},
        "chuyuan_wan": {k: r2(v) for k, v in chuyuan_rpt.items()},
        "chuyuan_2025ar_reconcile_wan": r2(cy_25ar_sum_wan),
        "cc_2025ar_sales_reconcile_wan": r2(cc_25ar_sales_wan),
        "cc_2025_sales_pct_rev": r2(rpt_25_sales_pct_rev),
        "cap_2027_total_yi": r4(cap_2027_total_yi),
        "cap_2027_ex_finance_yi": r4(cap_2027_ex_fin_yi),
        "cap_2027_vs_ttm_rev_pct": r2(rpt_27_cap_vs_ttm_rev),
        "cc_2027_coal_vs_2025_pct": r2(cc_coal_27_vs_25_pct),
        "cc_2027_coal_share_of_total_cap_pct": r2(cc_27_coal_share_of_cap),
        "nanjing_coal_26h1_yi": r4(nj_26h1),
        "nanjing_coal_25h1_yi": r4(nj_25h1),
        "nanjing_coal_yoy_multiple": r2(nj_yoy_x),
        "rpt_purch_26h1_yi": r4(rpt_purch_26h1),
        "rpt_purch_25h1_yi": r4(rpt_purch_25h1),
        "rpt_purch_yoy_pct": r2(rpt_purch_yoy_pct),
    },
    "finance_company_audit": {
        "annual_special_reports": fc_summary,
        "fy26h1": {
            "dep_end_yi": r4(fc_26h1_dep_end / D("1e8")),
            "dep_daily_avg_yi": r2(avg_dep_26h1_yi),
            "dep_pct_of_book_cash": r2(fc_dep_26h1_pct_cash),
            "dep_pct_of_free_cash": r2(fc_dep_26h1_pct_free),
            "loan_end_fc_only_yi": r4(fc_26h1_loan_end / D("1e8")),
            "loan_end_with_entrust_yi": r4(fc_26h1_loan_total_w_entrust / D("1e8")),
            "net_dep_minus_fc_loan_yi": r4(fc_26h1_net_yi),
            "excess_dep_daily_avg_yi": r4(excess_dep_26h1_yi),
            "cap_2026_5pct_assets_yi": r4(fc_cap_2026_yi),
            "implied_fy25_assets_yi": r2(fc_cap_2026_yi / D("0.05")),
        },
        "fy25_dep_pct_of_book_cash": r2(fc_dep_25_pct_cash),
        "friction_estimates_wan": {
            "fy25_avg_dep_vs_115_wan": r2(friction_25_vs_115_wan),
            "fy25_avg_dep_vs_240_wan": r2(friction_25_vs_debt_wan),
            "fy26h1_annualized_avg_dep_vs_115_wan": r2(friction_vs_115_wan),
            "fy26h1_annualized_avg_dep_vs_240_wan": r2(friction_vs_240_wan),
            "fy26h1_annualized_excess_dep_vs_240_wan": r2(friction_26h1_excess_vs_240_wan),
        },
    },
    "assertions": assertions,
}

OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE: {passed_cnt}/{len(assertions)} passed, failed={failed_cnt} -> {OUT_JSON.name}")
if failed_cnt > 0:
    raise SystemExit(1)
