# -*- coding: utf-8 -*-
"""
宁德时代（300750.SZ / 03750.HK）第三章自动化复算与口径校验脚本
主题：财务法务穿透——26Q3 单季 14.09 亿 OCF 塌方破案、千亿预计负债、存贷双高与实业真 True FCFE
基准日：2026-12-28（最新完整 A+H 同步收盘日）
精度：decimal.Decimal(prec=28)
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
Q3 = lambda x: x.quantize(D("0.001"), rounding=ROUND_HALF_UP)
Q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)

checks = []

def check_eq(name, actual, expected, tol="0.02"):
    a = D(actual)
    e = D(expected)
    diff = abs(a - e)
    ok = diff <= D(tol)
    checks.append({
        "name": name,
        "ok": ok,
        "actual": str(a),
        "expected": str(e),
        "diff": str(diff),
        "tol": str(tol),
    })
    return ok

def check_true(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    return bool(cond)

# ==============================================================================
# 0. 继承立项 JSON、第一章 JSON 与第二章 JSON 核心基准锚点（零误差衔接）
# ==============================================================================
base_dir = os.path.dirname(__file__)
with open(os.path.join(base_dir, "宁德时代_立项复算_20261229.json"), "r", encoding="utf-8") as f:
    setup = json.load(f)
with open(os.path.join(base_dir, "宁德时代_第一章动储格局产能与毛利剪刀差复算_20261229.json"), "r", encoding="utf-8") as f:
    ch1 = json.load(f)
with open(os.path.join(base_dir, "宁德时代_第二章技术路线极限制造与四大梦想期权复算_20261229.json"), "r", encoding="utf-8") as f:
    ch2 = json.load(f)

a_close = D(setup["market_and_fx"]["a_close_cny"])
h_close_hkd = D(setup["market_and_fx"]["h_close_hkd"])
fx_hkd_cny = D(setup["market_and_fx"]["fx_hkd_cny"])
fx_usd_cny = D(setup["market_and_fx"]["fx_usd_cny"])
fx_eur_cny = D(setup["market_and_fx"]["fx_eur_cny"])
mv_all_a = D(setup["shares_and_mv"]["mv_all_a_100m"])
mv_all_h_cny = D(setup["shares_and_mv"]["mv_all_h_cny_100m"])
eq_parent_26q3 = D(ch2["inherited_anchors"]["equity_parent_26q3_100m"])
tier2_net_cash_26q3 = D(setup["balance_sheet_tiers_100m"]["net_cash_t2"])
tier3a_net_cash_26q3 = D(setup["balance_sheet_tiers_100m"]["net_cash_t3a"])
tier3b_net_cash_26q3 = D(setup["balance_sheet_tiers_100m"]["net_cash_t3b"])
ttm_rev = D(setup["income_statement_100m"]["TTM"]["rev"])
ttm_cost = D(setup["income_statement_100m"]["TTM"]["cost"])
ttm_np_p = D(setup["income_statement_100m"]["TTM"]["np_p"])
ttm_np_k = D(setup["income_statement_100m"]["TTM"]["np_k"])
ttm_ocf = D(setup["cashflow_100m"]["ttm_ocf"])
ttm_capex = D(setup["cashflow_100m"]["ttm_capex"])

check_eq("继承A股收盘价", a_close, "208.880", "0")
check_eq("继承H股收盘价", h_close_hkd, "298.000", "0")
check_eq("继承全A总市值(亿元)", mv_all_a, "9665.40", "0.01")
check_eq("继承26Q3归母净资产(亿元)", eq_parent_26q3, "3868.81", "0.01")
check_eq("继承26Q3可用广义净现金Tier2(亿元)", tier2_net_cash_26q3, "2333.60", "0.01")
check_eq("继承TTM归母净利润(亿元)", ttm_np_p, "876.97", "0.01")
check_eq("继承TTM扣非归母净利润(亿元)", ttm_np_k, "787.64", "0.01")
check_eq("继承TTM经营活动现金流(亿元)", ttm_ocf, "1141.85", "0.02")
check_eq("继承TTM资本开支(亿元)", ttm_capex, "544.24", "0.02")

# ==============================================================================
# 模块 A：2024Q1–2026Q3（11 季）营运资金周转天数与 26Q3 OCF 塌方破案
# 原始单位校验：24Q1/24H1/24Q3 为万元，24AR 及 25Q1–26Q3 为千元；此处统一折算为精准亿元（千元/100,000）
# ==============================================================================
# 截面资产负债表科目（12个时点：23YE 及 24Q1–26Q3）
bs_snap = {
    "23YE": {"ar": D("640.2053"), "nr": D("17.5173"), "rf": D("552.8932"), "prep": D("69.6287"), "inv": D("454.3389"), "np": D("775.1494"), "ap": D("1170.3877"), "cl": D("239.8235"), "prov": D("516.3891")},
    "24Q1": {"ar": D("511.8690"), "nr": D("8.1704"), "rf": D("562.6186"), "prep": D("78.8655"), "inv": D("439.7931"), "np": D("726.3173"), "ap": D("1125.0718"), "cl": D("205.9951"), "prov": D("572.9641")},
    "24Q2": {"ar": D("580.9948"), "nr": D("2.2838"), "rf": D("439.4744"), "prep": D("78.2647"), "inv": D("480.5068"), "np": D("660.5216"), "ap": D("1169.7964"), "cl": D("224.6299"), "prov": D("591.6582")},
    "24Q3": {"ar": D("667.0271"), "nr": D("2.9244"), "rf": D("404.0323"), "prep": D("68.8734"), "inv": D("552.1528"), "np": D("636.5154"), "ap": D("1231.4001"), "cl": D("226.5166"), "prov": D("654.3021")},
    "24Q4": {"ar": D("641.3551"), "nr": D("1.3040"), "rf": D("533.0970"), "prep": D("59.6969"), "inv": D("598.3553"), "np": D("673.5632"), "ap": D("1309.7741"), "cl": D("278.3445"), "prov": D("719.2694")},
    "25Q1": {"ar": D("601.8243"), "nr": D("1.6848"), "rf": D("439.1096"), "prep": D("74.1771"), "inv": D("656.3967"), "np": D("798.4416"), "ap": D("1286.6249"), "cl": D("370.8853"), "prov": D("735.0758")},
    "25Q2": {"ar": D("638.0037"), "nr": D("3.1483"), "rf": D("363.8821"), "prep": D("97.5280"), "inv": D("722.7214"), "np": D("769.6865"), "ap": D("1334.2015"), "cl": D("366.4166"), "prov": D("801.3712")},
    "25Q3": {"ar": D("664.8124"), "nr": D("4.1884"), "rf": D("320.8283"), "prep": D("135.5717"), "inv": D("802.1156"), "np": D("829.6767"), "ap": D("1319.5848"), "cl": D("406.7820"), "prov": D("858.4305")},
    "25Q4": {"ar": D("764.0326"), "nr": D("13.8002"), "rf": D("432.0529"), "prep": D("142.8234"), "inv": D("945.2624"), "np": D("1032.7700"), "ap": D("1603.2896"), "cl": D("492.3338"), "prov": D("853.2436")},
    "26Q1": {"ar": D("777.1010"), "nr": D("7.3846"), "rf": D("554.5176"), "prep": D("191.5884"), "inv": D("1089.4093"), "np": D("1198.2095"), "ap": D("1806.2507"), "cl": D("455.4967"), "prov": D("942.1181")},
    "26Q2": {"ar": D("884.1798"), "nr": D("7.7984"), "rf": D("519.2347"), "prep": D("227.9318"), "inv": D("1308.1921"), "np": D("1529.7793"), "ap": D("2025.0878"), "cl": D("364.8266"), "prov": D("986.0724")},
    "26Q3": {"ar": D("1129.1165"), "nr": D("4.6425"), "rf": D("257.8356"), "prep": D("264.6000"), "inv": D("1447.6954"), "np": D("1529.2988"), "ap": D("1804.4168"), "cl": D("406.6891"), "prov": D("1041.1097")},
}

# 累计损益及现金流量表原件数（用于精确推算 11 个单季流量）
ytd_flow = {
    "24Q1": {"rev": D("797.7078"), "cost": D("586.9891"), "cash_in": D("1024.1359"), "cash_out": D("689.6993"), "ocf": D("283.5791"), "capex": D("70.8155"), "fx_cce": D("-1.0116"), "other_inc": D("32.0582"), "np_p": D("105.0992")},
    "24H1": {"rev": D("1667.6683"), "cost": D("1225.1785"), "cash_in": D("2100.7882"), "cash_out": D("1442.5050"), "ocf": D("447.0895"), "capex": D("138.3013"), "other_inc": D("53.6417"), "np_p": D("228.6499")},
    "24Q3": {"rev": D("2590.4475"), "cost": D("1860.3290"), "cash_in": D("3175.3994"), "cash_out": D("2206.3702"), "ocf": D("674.4360"), "capex": D("212.6835"), "fx_cce": D("-2.2650"), "other_inc": D("67.3073"), "np_p": D("360.0107")},
    "24FY": {"rev": D("3620.1255"), "cost": D("2735.1896"), "cash_in": D("4175.2538"), "cash_out": D("2854.5563"), "ocf": D("969.9035"), "capex": D("311.7994"), "fx_cce": D("-15.9665"), "other_inc": D("99.6763"), "np_p": D("507.4468")},
    "25Q1": {"rev": D("847.0459"), "cost": D("640.3011"), "cash_in": D("1111.3984"), "cash_out": D("695.7737"), "ocf": D("328.6826"), "capex": D("103.4261"), "fx_cce": D("3.4199"), "other_inc": D("30.8296"), "np_p": D("139.6256")},
    "25H1": {"rev": D("1788.8625"), "cost": D("1341.2360"), "cash_in": D("2229.3236"), "cash_out": D("1399.6989"), "ocf": D("586.8707"), "capex": D("202.1292"), "fx_cce": D("6.0038"), "other_inc": D("60.5949"), "np_p": D("304.8514")},
    "25Q3": {"rev": D("2830.7199"), "cost": D("2114.2715"), "cash_in": D("3381.2657"), "cash_out": D("2241.2083"), "ocf": D("806.6043"), "capex": D("300.8778"), "fx_cce": D("-6.2125"), "other_inc": D("76.9324"), "np_p": D("490.3411")},
    "25FY": {"rev": D("4237.0183"), "cost": D("3123.8330"), "cash_in": D("4777.9652"), "cash_out": D("3003.8183"), "ocf": D("1332.1998"), "capex": D("423.4456"), "fx_cce": D("-26.6476"), "other_inc": D("106.0048"), "np_p": D("722.0128")},
    "26Q1": {"rev": D("1291.3104"), "cost": D("970.8637"), "cash_in": D("1233.7889"), "cash_out": D("768.3365"), "ocf": D("336.8085"), "capex": D("124.1630"), "fx_cce": D("-33.9494"), "other_inc": D("32.8248"), "np_p": D("207.3771")},
    "26H1": {"rev": D("2769.1658"), "cost": D("2106.5489"), "cash_in": D("2624.3034"), "cash_out": D("1694.0002"), "ocf": D("602.1685"), "capex": D("250.7277"), "fx_cce": D("-69.4155"), "other_inc": D("45.8963"), "np_p": D("432.8400")},
    "26Q3": {"rev": D("4421.3742"), "cost": D("3416.9501"), "cash_in": D("4072.3146"), "cash_out": D("2962.0720"), "ocf": D("616.2549"), "capex": D("421.6747"), "fx_cce": D("-59.7179"), "other_inc": D("63.8813"), "np_p": D("645.3006")},
}

q_pairs = [
    ("24Q1", "23YE", None, "24Q1"),
    ("24Q2", "24Q1", "24Q1", "24H1"),
    ("24Q3", "24Q2", "24H1", "24Q3"),
    ("24Q4", "24Q3", "24Q3", "24FY"),
    ("25Q1", "24Q4", None, "25Q1"),
    ("25Q2", "25Q1", "25Q1", "25H1"),
    ("25Q3", "25Q2", "25H1", "25Q3"),
    ("25Q4", "25Q3", "25Q3", "25FY"),
    ("26Q1", "25Q4", None, "26Q1"),
    ("26Q2", "26Q1", "26Q1", "26H1"),
    ("26Q3", "26Q2", "26H1", "26Q3"),
]

# 应付账款中工程设备款占比（24AR p.188: 188.57/1309.77=14.40%; 25AR p.187: 255.08/1603.29=15.91%; 26H1 p.143: 336.41/2025.09=16.61%）
equip_ap_ratio_24 = D("18857247") / D("130977408")
equip_ap_ratio_25 = D("25507769") / D("160328962")
equip_ap_ratio_26h1 = D("33641213") / D("202508781")
check_eq("24YE工程设备款占AP比(%)", Q2(equip_ap_ratio_24 * 100), "14.40", "0.01")
check_eq("25YE工程设备款占AP比(%)", Q2(equip_ap_ratio_25 * 100), "15.91", "0.01")
check_eq("26H1工程设备款占AP比(%)", Q2(equip_ap_ratio_26h1 * 100), "16.61", "0.01")

# 供应商融资安排（反向保理 + 融单，24AR p.205 / 25AR p.202-203 / 26H1 p.158）
sfa = {
    "24YE_total": D("443.62409"), "24YE_received": D("330.88172"),
    "25H1_total": D("460.46295"), "25H1_received": D("319.70527"),
    "25YE_rongdan": D("239.02653"), "25YE_rfact": D("133.20128"), "25YE_total": D("372.22781"), "25YE_received": D("307.28127"),
    "26H1_rongdan": D("203.91072"), "26H1_rfact": D("373.73152"), "26H1_total": D("577.64224"), "26H1_received": D("504.06338"),
}
check_eq("25YE供应商融资闭合(亿元)", sfa["25YE_rongdan"] + sfa["25YE_rfact"], sfa["25YE_total"], "0.001")
check_eq("26H1供应商融资闭合(亿元)", sfa["26H1_rongdan"] + sfa["26H1_rfact"], sfa["26H1_total"], "0.001")
check_eq("26H1供应商融资较25YE增幅(%)", Q2((sfa["26H1_total"] - sfa["25YE_total"]) / sfa["25YE_total"] * 100), "55.18", "0.01")
check_eq("26H1供应商融资占AP比例(%)", Q2(sfa["26H1_total"] / bs_snap["26Q2"]["ap"] * 100), "28.52", "0.01")
check_eq("26H1反向保理较25YE翻倍倍数", Q2(sfa["26H1_rfact"] / sfa["25YE_rfact"]), "2.81", "0.01")

quarterly_wc = []
DAYS_Q = D("91.25")  # 365 / 4，单季流量年化至全年365天
for q, prev_bs, prev_ytd, curr_ytd in q_pairs:
    c = ytd_flow[curr_ytd]
    p = ytd_flow[prev_ytd] if prev_ytd else None
    rev_q = c["rev"] - (p["rev"] if p else D("0"))
    cost_q = c["cost"] - (p["cost"] if p else D("0"))
    ci_q = c["cash_in"] - (p["cash_in"] if p else D("0"))
    co_q = c["cash_out"] - (p["cash_out"] if p else D("0"))
    ocf_q = c["ocf"] - (p["ocf"] if p else D("0"))
    capex_q = c["capex"] - (p["capex"] if p else D("0"))
    fcf_q = ocf_q - capex_q
    np_p_q = c["np_p"] - (p["np_p"] if p else D("0"))

    b0 = bs_snap[prev_bs]
    b1 = bs_snap[q]
    avg_ar = (b0["ar"] + b1["ar"]) / 2
    avg_broad_ar = ((b0["ar"] + b0["nr"] + b0["rf"]) + (b1["ar"] + b1["nr"] + b1["rf"])) / 2
    avg_inv = (b0["inv"] + b1["inv"]) / 2
    avg_ap_np = ((b0["ap"] + b0["np"]) + (b1["ap"] + b1["np"])) / 2

    # 剥离工程设备款后的纯货款 AP+NP 口径
    r0 = equip_ap_ratio_24 if prev_bs.startswith("23") or prev_bs.startswith("24") else (equip_ap_ratio_25 if prev_bs.startswith("25") else equip_ap_ratio_26h1)
    r1 = equip_ap_ratio_24 if q.startswith("24") else (equip_ap_ratio_25 if q.startswith("25") else equip_ap_ratio_26h1)
    goods_ap_np_0 = b0["np"] + b0["ap"] * (1 - r0)
    goods_ap_np_1 = b1["np"] + b1["ap"] * (1 - r1)
    avg_goods_ap_np = (goods_ap_np_0 + goods_ap_np_1) / 2

    dso_narrow = avg_ar / rev_q * DAYS_Q
    dso_broad = avg_broad_ar / rev_q * DAYS_Q
    dio = avg_inv / cost_q * DAYS_Q
    dpo_total = avg_ap_np / cost_q * DAYS_Q
    dpo_goods = avg_goods_ap_np / cost_q * DAYS_Q
    ccc_narrow = dso_narrow + dio - dpo_total
    ccc_broad = dso_broad + dio - dpo_total

    broad_ar_end = b1["ar"] + b1["nr"] + b1["rf"]
    ap_np_end = b1["ap"] + b1["np"]
    d_ap_np = ap_np_end - (b0["ap"] + b0["np"])
    d_inv = b1["inv"] - b0["inv"]
    d_broad_ar = broad_ar_end - (b0["ar"] + b0["nr"] + b0["rf"])
    d_prep = b1["prep"] - b0["prep"]
    d_cl = b1["cl"] - b0["cl"]

    cash_in_ratio = ci_q / rev_q * 100
    cash_out_ratio = co_q / cost_q * 100

    quarterly_wc.append({
        "q": q,
        "rev_q": str(Q2(rev_q)), "cost_q": str(Q2(cost_q)),
        "ocf_q": str(Q2(ocf_q)), "capex_q": str(Q2(capex_q)), "fcf_q": str(Q2(fcf_q)),
        "np_p_q": str(Q2(np_p_q)),
        "cash_in_q": str(Q2(ci_q)), "cash_out_q": str(Q2(co_q)),
        "cash_in_ratio_pct": str(Q2(cash_in_ratio)), "cash_out_ratio_pct": str(Q2(cash_out_ratio)),
        "broad_ar_end": str(Q2(broad_ar_end)), "inv_end": str(Q2(b1["inv"])),
        "prep_end": str(Q2(b1["prep"])), "ap_np_end": str(Q2(ap_np_end)),
        "d_broad_ar": str(Q2(d_broad_ar)), "d_inv": str(Q2(d_inv)),
        "d_prep": str(Q2(d_prep)), "d_ap_np": str(Q2(d_ap_np)), "d_cl": str(Q2(d_cl)),
        "dso_narrow": str(Q2(dso_narrow)), "dso_broad": str(Q2(dso_broad)),
        "dio": str(Q2(dio)), "dpo_total": str(Q2(dpo_total)), "dpo_goods": str(Q2(dpo_goods)),
        "ccc_narrow": str(Q2(ccc_narrow)), "ccc_broad": str(Q2(ccc_broad)),
    })

qmap = {x["q"]: x for x in quarterly_wc}
check_eq("25Q3单季OCF(亿元)", qmap["25Q3"]["ocf_q"], "219.73", "0.02")
check_eq("26Q1单季OCF(亿元)", qmap["26Q1"]["ocf_q"], "336.81", "0.02")
check_eq("26Q2单季OCF(亿元)", qmap["26Q2"]["ocf_q"], "265.36", "0.02")
check_eq("26Q3单季OCF(亿元)", qmap["26Q3"]["ocf_q"], "14.09", "0.02")
check_eq("26Q3单季OCF同比增速(%)", Q2((D(qmap["26Q3"]["ocf_q"]) - D(qmap["25Q3"]["ocf_q"])) / D(qmap["25Q3"]["ocf_q"]) * 100), "-93.59", "0.05")
check_eq("26Q3单季简化FCF(亿元)", qmap["26Q3"]["fcf_q"], "-156.86", "0.03")
check_eq("26Q3单季AP+NP环比变化(亿元)", qmap["26Q3"]["d_ap_np"], "-221.15", "0.02")
check_eq("26H1累计AP+NP增量(亿元)", D(qmap["26Q1"]["d_ap_np"]) + D(qmap["26Q2"]["d_ap_np"]), "918.81", "0.03")
check_eq("26Q3 vs 26H1平均单季应付净流向摆幅(亿元)", (D(qmap["26Q1"]["d_ap_np"]) + D(qmap["26Q2"]["d_ap_np"])) - D(qmap["26Q3"]["d_ap_np"]), "1139.96", "0.05")
check_eq("26Q3广义应收环比变化(亿元)", qmap["26Q3"]["d_broad_ar"], "-19.62", "0.05")
check_eq("26Q2购买商品付现占成本比(%)", qmap["26Q2"]["cash_out_ratio_pct"], "81.51", "0.05")
check_eq("26Q3购买商品付现占成本比(%)", qmap["26Q3"]["cash_out_ratio_pct"], "96.77", "0.05")
check_eq("26Q3销售收现占营收比(%)", qmap["26Q3"]["cash_in_ratio_pct"], "87.64", "0.05")

# 26H1 现金表补充资料非现金/营运资金验证 & 26H1 终止确认银行承兑汇票
ocf_26h1_supp = {
    "np": D("470.30638"), "imp_asset": D("18.83748"), "imp_cred": D("4.64365"),
    "da_fa": D("142.82273"), "da_rou": D("2.76258"), "da_ia": D("2.58901"), "da_ltde": D("10.21822"),
    "disp_fa": D("-0.22053"), "scrap_fa": D("0.00172"), "fv_chg": D("-12.40685"),
    "fin_exp_adj": D("42.02318"), "inv_inc_adj": D("-61.52679"),
    "dta_chg": D("-30.40085"), "dtl_chg": D("0.92779"),
    "inv_chg": D("-378.59085"), "op_rec_chg": D("-330.26925"), "op_pay_chg": D("716.90439"), "other": D("3.54649"),
}
check_eq("26H1现金流补充资料闭合(亿元)", sum(ocf_26h1_supp.values()), "602.16851", "0.02")
check_eq("26H1末已终止确认银行承兑汇票(亿元)", D("84142378") / 100000, "841.42", "0.01")
check_eq("25YE末已终止确认银行承兑汇票(亿元)", D("68880369") / 100000, "688.80", "0.01")

# ==============================================================================
# 模块 B：千亿预计负债（1,041.11 亿）拆壳与跨期计提核验
# 来源：24AR p.193; 25AR p.192; 26H1 p.148, 137; 26Q3 p.8
# ==============================================================================
prov = {
    "23YE": {"warranty": D("283.90014"), "rebate": D("231.18593"), "disposal": D("1.30307"), "total": D("516.38913")},
    "24YE": {"warranty": D("390.70181"), "rebate": D("327.21169"), "disposal": D("1.35592"), "total": D("719.26943")},
    "25H1": {"warranty": D("446.18950"), "rebate": D("354.23522"), "disposal": D("0.94650"), "total": D("801.37122")},
    "25YE": {"warranty": D("512.33080"), "rebate": D("339.44295"), "disposal": D("1.46983"), "total": D("853.24358")},
    "26H1": {"warranty": D("591.31359"), "rebate": D("393.27759"), "disposal": D("1.48125"), "total": D("986.07243")},
    "26Q3_total": D("1041.10971"),
}
for pd_k in ["23YE", "24YE", "25H1", "25YE", "26H1"]:
    s = prov[pd_k]["warranty"] + prov[pd_k]["rebate"] + prov[pd_k]["disposal"]
    check_eq(f"{pd_k}预计负债明细闭合", s, prov[pd_k]["total"], "0.001")

warr_share_26h1 = prov["26H1"]["warranty"] / prov["26H1"]["total"]
reb_share_26h1 = prov["26H1"]["rebate"] / prov["26H1"]["total"]
check_eq("26H1质保占比(%)", Q2(warr_share_26h1 * 100), "59.97", "0.01")
check_eq("26H1销售返利占比(%)", Q2(reb_share_26h1 * 100), "39.88", "0.01")
check_eq("26Q3按26H1结构估销售返利(亿元)", Q2(prov["26Q3_total"] * reb_share_26h1), "415.23", "0.05")
check_eq("26Q3按26H1结构估质保准备金(亿元)", Q2(prov["26Q3_total"] * warr_share_26h1), "624.32", "0.05")

# 净增额占动储电池主营营收比例（FY24: 2530.41+572.90=3103.31; FY25: 3165.06+624.40=3789.46; 26H1: 1921.25+532.61=2453.86）
bat_rev_24 = D("2530.41") + D("572.90")
bat_rev_25 = D("3165.06") + D("624.40")
bat_rev_26h1 = D("1921.25") + D("532.61")
dw_24 = prov["24YE"]["warranty"] - prov["23YE"]["warranty"]
dw_25 = prov["25YE"]["warranty"] - prov["24YE"]["warranty"]
dw_26h1 = prov["26H1"]["warranty"] - prov["25YE"]["warranty"]
dr_24 = prov["24YE"]["rebate"] - prov["23YE"]["rebate"]
dr_25 = prov["25YE"]["rebate"] - prov["24YE"]["rebate"]
dr_26h1 = prov["26H1"]["rebate"] - prov["25YE"]["rebate"]

check_eq("FY24质保净增占动储营收比(%)", Q2(dw_24 / bat_rev_24 * 100), "3.44", "0.02")
check_eq("FY25质保净增占动储营收比(%)", Q2(dw_25 / bat_rev_25 * 100), "3.21", "0.02")
check_eq("26H1质保净增占动储营收比(%)", Q2(dw_26h1 / bat_rev_26h1 * 100), "3.22", "0.02")
check_eq("26H1预计负债DTA核验(质保+返利)(亿元)", D("89.83094") + D("59.33863"), "149.17", "0.01")
check_eq("26Q3预计负债占归母净资产(%)", Q2(prov["26Q3_total"] / eq_parent_26q3 * 100), "26.91", "0.01")

# ==============================================================================
# 模块 C：存贷双高、500亿低息绿科债台账与千亿未对冲外币裸敞口
# ==============================================================================
# 母公司单体广义现金与合并广义现金占比（25YE & 26H1）
parent_cash_25 = D("1776.87854") + D("449.74875")  # 2226.63
parent_cash_26h1 = D("2153.76839") + D("339.38367")  # 2493.15
cons_cash_25 = D("3335.12927") + D("589.93528")  # 3925.06
cons_cash_26h1 = D("3720.53275") + D("681.58325")  # 4402.12
check_eq("26H1母公司广义现金占合并比(%)", Q2(parent_cash_26h1 / cons_cash_26h1 * 100), "56.64", "0.01")
check_eq("26H1银行透支账户余额(亿元)", D("-6210332") / 100000, "-62.10", "0.01")
check_eq("26H1受限资金合计(亿元)", (D("8581399") + D("753851")) / 100000, "93.35", "0.01")

# 9M26 全部 10 笔新增国内债券发行台账（8 期绿科 MTN + 2 期科创公司债 26CATLK1/K2）
# 验证点：26Q1 发行债券收现 79.9848亿（MTN001 50 + CATLK1 30 = 80亿）; 26H1 收现 254.9363亿（+MTN002 50 + MTN003 50 + MTN004 55 + CATLK2 20 = 255亿）;
# 9M26 收现 499.8468亿（+MTN005 80 + MTN006 70 + MTN007 45 + MTN008 50 = 500亿）!
bonds_2026 = [
    {"name": "26宁德时代MTN001(科创债)", "date": "2026-02-09", "term": "3+2Y", "amt": D("50"), "rate": D("1.70")},
    {"name": "26CATLK1(科创公司债一期)", "date": "2026-02-12", "term": "3+2Y", "amt": D("30"), "rate": D("1.69")},
    {"name": "26宁德时代MTN002(科创债)", "date": "2026-04-30", "term": "3+2Y", "amt": D("50"), "rate": D("1.57")},
    {"name": "26宁德时代MTN003(科创债)", "date": "2026-05-29", "term": "3+2Y", "amt": D("50"), "rate": D("1.50")},
    {"name": "26CATLK2(科创公司债二期)", "date": "2026-06-18", "term": "3+2Y", "amt": D("20"), "rate": D("1.49")},
    {"name": "26宁德时代MTN004A(科创债)", "date": "2026-06-26", "term": "3+2Y", "amt": D("45"), "rate": D("1.48")},
    {"name": "26宁德时代MTN004B(科创债)", "date": "2026-06-26", "term": "5Y", "amt": D("10"), "rate": D("1.60")},
    {"name": "26宁德时代MTN005A(科创债)", "date": "2026-07-24", "term": "3+2Y", "amt": D("70"), "rate": D("1.52")},
    {"name": "26宁德时代MTN005B(科创债)", "date": "2026-07-24", "term": "5Y", "amt": D("10"), "rate": D("1.58")},
    {"name": "26宁德时代MTN006A(科创债)", "date": "2026-08-27", "term": "3+2Y", "amt": D("58"), "rate": D("1.50")},
    {"name": "26宁德时代MTN006B(科创债)", "date": "2026-08-27", "term": "5Y", "amt": D("12"), "rate": D("1.55")},
    {"name": "26宁德时代MTN007A(科创债)", "date": "2026-09-22", "term": "3+2Y", "amt": D("40"), "rate": D("1.49")},
    {"name": "26宁德时代MTN007B(科创债)", "date": "2026-09-22", "term": "5Y", "amt": D("5"), "rate": D("1.55")},
    {"name": "26宁德时代MTN008(科创债)", "date": "2026-09-28", "term": "3+2Y", "amt": D("50"), "rate": D("1.49")},
]
bond_amt_q1 = sum(b["amt"] for b in bonds_2026 if b["date"] <= "2026-03-31")
bond_amt_h1 = sum(b["amt"] for b in bonds_2026 if b["date"] <= "2026-06-30")
bond_amt_9m = sum(b["amt"] for b in bonds_2026)
bond_wavg_rate = sum(b["amt"] * b["rate"] for b in bonds_2026) / bond_amt_9m
bond_ann_interest = sum(b["amt"] * b["rate"] / 100 for b in bonds_2026)
bond_after_tax_rate = bond_wavg_rate * (1 - D("0.15"))  # 按母公司15%高新税率估算税后融资成本

check_eq("26Q1债券发行面值(亿元)", bond_amt_q1, "80", "0")
check_eq("26H1债券发行面值(亿元)", bond_amt_h1, "255", "0")
check_eq("9M26债券发行面值合计(亿元)", bond_amt_9m, "500", "0")
check_eq("9M26加权平均债券票面利率(%)", Q3(bond_wavg_rate), "1.543", "0.002")
check_eq("500亿债券年化税前利息(亿元)", Q2(bond_ann_interest), "7.71", "0.01")
check_eq("500亿债券15%税后成本率(%)", Q2(bond_after_tax_rate), "1.31", "0.01")

# 存款收益率 vs 借债成本套利核验（25FY 平均广义现金 = (3177.94 + 3925.06)/2 = 3551.50; 利息收入 105.95）
avg_cash_25 = (D("3035.11993") + D("142.82253") + cons_cash_25) / 2
avg_cash_26h1 = (cons_cash_25 + cons_cash_26h1) / 2
int_yield_25 = D("105.94657") / ((D("3035.11993") + D("3335.12927")) / 2) * 100  # 仅货币资金分母
int_yield_26h1_ann = (D("48.87257") * 2) / ((D("3335.12927") + D("3720.53275")) / 2) * 100
check_eq("FY25货币资金平均生息率(%)", Q2(int_yield_25), "3.33", "0.01")
check_eq("26H1年化货币资金生息率(%)", Q2(int_yield_26h1_ann), "2.77", "0.01")

# 外币货币性项目与外汇套期裸敞口核算（25YE 附注 P203-204 & 26H1 P165）
fx_25ye = {
    "cash_usd_orig": D("22036045") / 100000,   # 亿美元 -> 220.36 亿美元
    "cash_usd_rmb": D("1548.86952"),
    "cash_eur_rmb": D("211.74536"),
    "cash_hkd_rmb": D("12.23461"),
    "cash_total_rmb": D("1780.90537"),
    "ar_total_rmb": D("46.45553"),
    "or_total_rmb": D("4.11616"),
    "ap_total_rmb": D("37.23289"),
    "op_total_rmb": D("19.65247"),
    "st_debt_rmb": D("17.36556"),
    "lt_debt_rmb": D("172.64873"),
    "bonds_rmb": D("34.33702"),
    "due1y_rmb": D("36.20191"),
}
fx_assets_25ye = fx_25ye["cash_total_rmb"] + fx_25ye["ar_total_rmb"] + fx_25ye["or_total_rmb"]
fx_liab_25ye = fx_25ye["ap_total_rmb"] + fx_25ye["op_total_rmb"] + fx_25ye["st_debt_rmb"] + fx_25ye["lt_debt_rmb"] + fx_25ye["bonds_rmb"] + fx_25ye["due1y_rmb"]
fx_net_long_25ye = fx_assets_25ye - fx_liab_25ye
usd_net_long_25ye_rmb = (
    D("1548.86952") + D("38.66498") + D("2.57888")
    - D("10.81247") - D("8.11052") - D("17.36556") - D("107.93989") - D("34.33702") - D("36.20191")
)
usd_net_long_25ye_usd = usd_net_long_25ye_rmb / D("7.0288")  # 亿美元

hedge_fx_25ye = D("1262.64723")
hedge_fx_26h1 = D("1036.86117")
hk_placing_cny_equiv = D("391.2327") * D("0.88")  # 2026-04-30 近似汇率 ~0.88 折约 344 亿；按 12-28 现价折 334.53 亿
check_eq("25YE外币货币资金占总货币资金比(%)", Q2(fx_25ye["cash_total_rmb"] / D("3335.12927") * 100), "53.40", "0.01")
check_eq("25YE表内外币货币性净多头(亿元)", Q2(fx_net_long_25ye), "1514.09", "0.10")
check_eq("25YE表内美元货币性净多头(亿元)", Q2(usd_net_long_25ye_rmb), "1375.35", "0.10")
check_eq("25YE表内美元净多头(亿美元)", Q2(usd_net_long_25ye_usd), "195.67", "0.10")
check_eq("26H1外汇套期名义金额较25YE变动(%)", Q2((hedge_fx_26h1 - hedge_fx_25ye) / hedge_fx_25ye * 100), "-17.88", "0.01")
check_eq("USD/CNY 25YE(7.0288)至26-12-28(6.7017)贬值幅度(%)", Q2((fx_usd_cny - D("7.0288")) / D("7.0288") * 100), "-4.65", "0.01")
check_eq("26H1财务费用内汇兑损益恶化(亿元)", D("28.10093") - D("-23.32087"), "51.42", "0.01")
check_eq("9M26现金表汇率变动影响(亿元)", ytd_flow["26Q3"]["fx_cce"], "-59.72", "0.01")

# ==============================================================================
# 模块 D：其他收益、271.74亿递延收益与 2027-12-31 5% 增值税加计抵减到期评估
# ==============================================================================
def_inc = {
    "FY24": {"open": D("214.48987"), "inc": D("53.46435"), "dec": D("47.54353"), "close": D("220.41069"), "other_inc": D("99.67630"), "nonrec_other": D("81.28318")},
    "FY25": {"open": D("220.41069"), "inc": D("110.23642"), "dec": D("57.43158"), "close": D("273.21553"), "other_inc": D("106.00477"), "nonrec_other": D("87.04038")},
    "26H1": {"open": D("273.21553"), "inc": D("33.84866"), "dec": D("32.72778"), "close": D("274.33641"), "other_inc": D("45.89631"), "nonrec_other": D("45.40958")},
}
for k, v in def_inc.items():
    check_eq(f"{k}递延收益余额闭合", v["open"] + v["inc"] - v["dec"], v["close"], "0.01")

check_eq("26H1递延收益摊销占其他收益比(%)", Q2(def_inc["26H1"]["dec"] / def_inc["26H1"]["other_inc"] * 100), "71.31", "0.01")
check_eq("26H1非经其他项覆盖其他收益比例(%)", Q2(def_inc["26H1"]["nonrec_other"] / def_inc["26H1"]["other_inc"] * 100), "98.94", "0.01")
check_eq("9M26非经其他项(63.93亿)对其他收益(63.88亿)覆盖", D("63.93467") / D("63.88126") * 100, "100.08", "0.02")

# 估算 5% 先进制造进项税加计抵减理论上限与 2027-12-31 到期敏感性（适用国内约 68.54% 收入，出口免抵退部分不适用）
dom_share_26h1 = D("1897.87392") / D("2769.16580")
est_cogs_ttm_dom = ttm_cost * dom_share_26h1
# 假设国内营业成本中约 82% 为可抵扣进项采购（不含折旧/人工），按 13% 增值税率：可抵扣进项税 ≈ 国内成本×82%×13%；加计 5% 即×5%
est_vat_credit_ttm = est_cogs_ttm_dom * D("0.82") * D("0.13") * D("0.05")
check_eq("26H1境内营收占比(%)", Q2(dom_share_26h1 * 100), "68.54", "0.01")
check_eq("TTM境内5%加计抵减理论极值估算(亿元)", Q2(est_vat_credit_ttm), "16.18", "0.10")

# ==============================================================================
# 模块 E：实业真 True FCFE 四步法务重构（FY24 / FY25 / 26H1 / 9M26 / TTM）
# 来源：24AR p.123,200-202; 25AR p.119-120,199-201; 26H1 p.81-82,155-157; 26Q3 p.11-12
# ==============================================================================
# 精确核算各期：报告OCF, Capex, 费用化利息, 少数股东股利, 融资租赁付现, 收到利息, 收到其他收益(补助现金), D&A
fcfe_data = {
    "FY24": {"ocf": D("969.9035"), "capex": D("311.7994"), "int_exp": D("38.7908"), "mi_div": D("4.9605"), "lease_out": D("3.0077"), "int_rec": D("58.3993"), "grant_rec": D("87.7574"), "da": D("224.3787") + D("2.3927") + D("4.7040") + D("17.9038"), "wc_chg": D("-166.0685") + D("6.3497") + D("312.0694")},
    "FY25": {"ocf": D("1332.1998"), "capex": D("423.4456"), "int_exp": D("27.3402"), "mi_div": D("23.0218"), "lease_out": D("2.2655"), "int_rec": D("115.6293"), "grant_rec": D("139.7228"), "da": D("243.2278") + D("3.3737") + D("5.1200") + D("17.6451"), "wc_chg": D("-398.3799") + D("-169.1154") + D("899.6574")},
    "26H1": {"ocf": D("602.1685"), "capex": D("250.7277"), "int_exp": D("13.9223"), "mi_div": D("26.5068"), "lease_out": D("2.0336"), "int_rec": D("49.1258"), "grant_rec": D("45.8963"), "da": D("142.8227") + D("2.7626") + D("2.5890") + D("10.2182"), "wc_chg": D("-378.5909") + D("-330.2693") + D("716.9044")},  # 26H1未单列收到其他收益，以损益表其他收益45.90代理并在注释标明
}
# 9M26 补充：lease_out 半年 2.03，按 Q3 同速估 3.05；收到利息/补助现金三季报未附注单列，用 9M26 损益表利息收入 74.13 亿 + 其他收益 63.88 亿近似代理（T3标明）
# TTM（25Q4 + 9M26）精准拼装：
# TTM OCF = 1332.20 - 806.60 + 616.25 = 1141.85; TTM Capex = 423.45 - 300.88 + 421.67 = 544.24
# TTM int_exp = 27.34 - 21.83 + 25.29 = 30.80; TTM mi_div = 23.02 - 17.14 + 27.86 = 33.74
# TTM int_rec 代理 = 115.63 - (25H1 49.72 * 1.5?) -> 用损益利息收入 TTM 99.46 亿 + 补助近似 92.95 亿? 更严谨：FY25现金实收 115.63+139.72=255.35 亿；26H1 利息49.13；9M26 损益利息74.13+其他收益63.88=138.01。TTM 稳态非实业现金税前约 192.41 亿（损益利息99.46+其他收益92.95），税后（15%）约 163.55 亿。
fcfe_summary = {}
for k, v in fcfe_data.items():
    simple_fcf = v["ocf"] - v["capex"]
    total_true_fcfe = simple_fcf - v["int_exp"] - v["mi_div"] - v["lease_out"]
    # 纯实业（剥离税后收到利息及收到补助；注：收到利息与补助已包含在税后净利润与OCF中，按15%有效税率估计税盾对应现金留存）
    non_op_cash_after_tax = (v["int_rec"] + v["grant_rec"]) * (1 - D("0.15"))
    ind_true_fcfe = total_true_fcfe - non_op_cash_after_tax
    # 剔除营运资金波动的常年稳态纯实业FCFE（去掉wc_chg，并扣除仅维持D&A所需Capex）
    ind_ex_wc_actual_capex = ind_true_fcfe - v["wc_chg"]
    ind_ex_wc_maint_capex = (v["ocf"] - v["wc_chg"] - non_op_cash_after_tax) - v["da"] - v["int_exp"] - v["mi_div"] - v["lease_out"]
    fcfe_summary[k] = {
        "ocf": str(Q2(v["ocf"])),
        "capex": str(Q2(v["capex"])),
        "simple_fcf": str(Q2(simple_fcf)),
        "total_true_fcfe": str(Q2(total_true_fcfe)),
        "non_op_cash_after_tax": str(Q2(non_op_cash_after_tax)),
        "ind_true_fcfe": str(Q2(ind_true_fcfe)),
        "wc_chg": str(Q2(v["wc_chg"])),
        "da": str(Q2(v["da"])),
        "ind_ex_wc_actual_capex": str(Q2(ind_ex_wc_actual_capex)),
        "ind_ex_wc_maint_capex": str(Q2(ind_ex_wc_maint_capex)),
        "yield_total_a_pct": str(Q2(total_true_fcfe / mv_all_a * 100)),
        "yield_ind_a_pct": str(Q2(ind_true_fcfe / mv_all_a * 100)),
    }

check_eq("FY24简化FCF(亿元)", fcfe_summary["FY24"]["simple_fcf"], "658.10", "0.02")
check_eq("FY25简化FCF(亿元)", fcfe_summary["FY25"]["simple_fcf"], "908.75", "0.02")
check_eq("FY25总口径True FCFE含租赁(亿元)", fcfe_summary["FY25"]["total_true_fcfe"], "856.12", "0.05")
check_eq("FY25营运资金顺风贡献(亿元)", fcfe_summary["FY25"]["wc_chg"], "332.16", "0.05")
check_eq("FY25剥离利息与补助税后现金(亿元)", fcfe_summary["FY25"]["non_op_cash_after_tax"], "217.05", "0.05")
check_eq("FY25纯实业True FCFE(含WC)(亿元)", fcfe_summary["FY25"]["ind_true_fcfe"], "639.07", "0.05")
check_eq("FY25纯实业稳态(剔WC且按实际Capex)(亿元)", fcfe_summary["FY25"]["ind_ex_wc_actual_capex"], "306.91", "0.05")
check_eq("FY25纯实业Owner Earnings(剔WC且仅扣D&A)(亿元)", fcfe_summary["FY25"]["ind_ex_wc_maint_capex"], "460.99", "0.05")

# TTM 实业真 True FCFE（26H1年化D&A = 316.79亿，TTM int_exp 30.80, mi_div 33.74, lease ~3.00）
ttm_lease_est = D("3.00")
ttm_true_fcfe_tot = ttm_ocf - ttm_capex - D("30.80") - D("33.74") - ttm_lease_est
ttm_non_op_after_tax = (D("99.46") + D("92.95")) * (1 - D("0.15"))
ttm_ind_fcfe = ttm_true_fcfe_tot - ttm_non_op_after_tax
ttm_da_ann = fcfe_data["26H1"]["da"] * 2
ttm_maint_owner_fcfe = ttm_ind_fcfe + (ttm_capex - ttm_da_ann)
check_eq("TTM总口径True FCFE含租赁(亿元)", Q2(ttm_true_fcfe_tot), "530.07", "0.10")
check_eq("TTM总口径True FCFE Yield(全A %)", Q2(ttm_true_fcfe_tot / mv_all_a * 100), "5.48", "0.02")
check_eq("TTM剥离利息补助后纯实业FCFE(亿元)", Q2(ttm_ind_fcfe), "366.52", "0.10")
check_eq("TTM纯实业FCFE Yield(全A %)", Q2(ttm_ind_fcfe / mv_all_a * 100), "3.79", "0.02")
check_eq("TTM还原扩张性Capex后维持性Owner FCFE(亿元)", Q2(ttm_maint_owner_fcfe), "593.97", "0.15")
check_eq("TTM维持性Owner FCFE Yield(全A %)", Q2(ttm_maint_owner_fcfe / mv_all_a * 100), "6.15", "0.02")

# ==============================================================================
# 模块 F：三大 4x4 条件敏感性矩阵（不分配主观概率、不设目标价）
# ==============================================================================
# 矩阵 3A：应付浮存金永久性压缩天数 (-10/-25/-40/-60天) x 年化营业成本 (4000/4500/5000/5500亿)
# 单元格：一次性浮存金流出(亿) / 占当前Tier2可用净现金(2333.60亿)比例(%)
matrix_3a = []
for d_dpo in [D("10"), D("25"), D("40"), D("60")]:
    row = {"dpo_drop_days": str(d_dpo), "cells": []}
    for ann_cost in [D("4000"), D("4500"), D("5000"), D("5500")]:
        outflow = ann_cost * d_dpo / D("365")
        pct_nc = outflow / tier2_net_cash_26q3 * 100
        row["cells"].append({
            "ann_cost": str(ann_cost),
            "outflow_100m": str(Q2(outflow)),
            "pct_tier2_cash": str(Q2(pct_nc)),
        })
    matrix_3a.append(row)

# 矩阵 3B：未对冲外币净多头敞口 ($100亿 / $150亿 / $200亿 / $250亿 等值，按现价6.7017) x 人民币对一篮子外币升贬幅 (+6% / +3% / -3% / -6%)
# 备注：人民币升值 +x% 意味着外币资产折 RMB 缩水约 x/(1+x) 或近似 -x%，按常规外币汇兑敏感性 ΔRMB = 敞口RMB * (-fx_appreciation)
matrix_3b = []
for usd_b in [D("100"), D("150"), D("200"), D("250")]:
    exp_rmb = usd_b * fx_usd_cny  # 亿元
    row = {"usd_equiv_100m": str(usd_b), "rmb_equiv_100m": str(Q2(exp_rmb)), "cells": []}
    for rmb_chg_pct in [D("6"), D("3"), D("-3"), D("-6")]:
        # 正升值导致汇兑损失（负损益），按远期敞口线性敏感度 -rmb_chg_pct/100
        fx_pnl = -exp_rmb * rmb_chg_pct / 100
        pct_np = fx_pnl / ttm_np_p * 100
        row["cells"].append({
            "rmb_chg_pct": str(rmb_chg_pct),
            "fx_pnl_100m": str(Q2(fx_pnl)),
            "pct_ttm_np": str(Q2(pct_np)),
        })
    matrix_3b.append(row)

# 矩阵 3C：稳态合并 OCF (900/1150/1400/1650亿) x 年度现金 Capex (350/550/750/950亿)
# 固定扣除项 = 70 亿（利息32 + 少数股东股利34 + 租赁4）；股东回报锚：50%常规+特别分红(438.5亿) + 200亿注销回购下限 = 638.50 亿
fric = D("70")
ret_anchor = D("438.50") + D("200.00")
matrix_3c = []
for ocf_s in [D("900"), D("1150"), D("1400"), D("1650")]:
    row = {"ocf_100m": str(ocf_s), "cells": []}
    for capex_s in [D("350"), D("550"), D("750"), D("950")]:
        fcfe_s = ocf_s - capex_s - fric
        yld_a = fcfe_s / mv_all_a * 100
        gap = fcfe_s - ret_anchor
        row["cells"].append({
            "capex_100m": str(capex_s),
            "true_fcfe_100m": str(Q2(fcfe_s)),
            "yield_a_pct": str(Q2(yld_a)),
            "surplus_vs_div_bb_100m": str(Q2(gap)),
        })
    matrix_3c.append(row)

check_eq("矩阵3A(压缩40天×5000亿成本)流出(亿元)", matrix_3a[2]["cells"][2]["outflow_100m"], "547.95", "0.02")
check_eq("矩阵3B($200亿×人民币升3%)汇兑损益(亿元)", matrix_3b[2]["cells"][1]["fx_pnl_100m"], "-40.21", "0.02")
check_eq("矩阵3C(OCF 1150×Capex 550)真FCFE(亿元)", matrix_3c[1]["cells"][1]["true_fcfe_100m"], "530.00", "0.01")
check_eq("矩阵3C(OCF 1400×Capex 550)对638.5亿分红+回购盈余(亿元)", matrix_3c[2]["cells"][1]["surplus_vs_div_bb_100m"], "141.50", "0.01")

# ==============================================================================
# 汇总输出与断言校验
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = [c for c in checks if not c["ok"]]

out = {
    "meta": {
        "company": "宁德时代新能源科技股份有限公司",
        "tickers": ["300750.SZ", "03750.HK"],
        "chapter": "第3章：财务法务穿透（26Q3 OCF塌方、千亿预计负债、存贷双高与真True FCFE）",
        "benchmark_date": "2026-12-28",
        "summary": {"total_checks": len(checks), "passed": passed, "failed": len(failed)},
    },
    "module_a_working_capital_11q": quarterly_wc,
    "module_a_sfa_and_notes": {
        "sfa_24_26h1": {k: str(Q2(v)) for k, v in sfa.items()},
        "endorse_derecog_25ye_100m": "688.80",
        "endorse_derecog_26h1_100m": "841.42",
        "equip_ap_pct_24_25_26h1": [str(Q2(equip_ap_ratio_24 * 100)), str(Q2(equip_ap_ratio_25 * 100)), str(Q2(equip_ap_ratio_26h1 * 100))],
    },
    "module_b_provisions": {
        "history_100m": {k: ({kk: str(Q2(vv)) for kk, vv in v.items()} if isinstance(v, dict) else str(Q2(v))) for k, v in prov.items()},
        "warr_share_26h1_pct": str(Q2(warr_share_26h1 * 100)),
        "reb_share_26h1_pct": str(Q2(reb_share_26h1 * 100)),
        "est_26q3_rebate_100m": str(Q2(prov["26Q3_total"] * reb_share_26h1)),
        "est_26q3_warranty_100m": str(Q2(prov["26Q3_total"] * warr_share_26h1)),
        "net_warr_pct_bat_rev": [str(Q2(dw_24 / bat_rev_24 * 100)), str(Q2(dw_25 / bat_rev_25 * 100)), str(Q2(dw_26h1 / bat_rev_26h1 * 100))],
    },
    "module_c_cash_debt_fx": {
        "parent_broad_cash_26h1_100m": str(Q2(parent_cash_26h1)),
        "parent_cash_share_26h1_pct": str(Q2(parent_cash_26h1 / cons_cash_26h1 * 100)),
        "overdraft_26h1_100m": "-62.10",
        "restricted_26h1_100m": "93.35",
        "bonds_2026_9m_tranches": [{k: str(v) for k, v in b.items()} for b in bonds_2026],
        "bonds_wavg_rate_pct": str(Q3(bond_wavg_rate)),
        "bonds_after_tax_rate_pct": str(Q2(bond_after_tax_rate)),
        "bonds_ann_interest_100m": str(Q2(bond_ann_interest)),
        "cash_yield_25_and_26h1_pct": [str(Q2(int_yield_25)), str(Q2(int_yield_26h1_ann))],
        "fx_cash_25ye_100m": str(Q2(fx_25ye["cash_total_rmb"])),
        "fx_net_long_25ye_100m": str(Q2(fx_net_long_25ye)),
        "usd_net_long_25ye_usd100m": str(Q2(usd_net_long_25ye_usd)),
        "fx_hedge_25ye_vs_26h1_100m": [str(Q2(hedge_fx_25ye)), str(Q2(hedge_fx_26h1))],
        "fx_loss_pl_26h1_100m": "28.10",
        "fx_loss_cce_9m26_100m": "-59.72",
    },
    "module_d_other_income_vat": {
        "deferred_income": {k: {kk: str(Q2(vv)) for kk, vv in v.items()} for k, v in def_inc.items()},
        "dom_rev_share_26h1_pct": str(Q2(dom_share_26h1 * 100)),
        "est_vat_plus5_ttm_cap_100m": str(Q2(est_vat_credit_ttm)),
    },
    "module_e_true_fcfe": {
        "periods": fcfe_summary,
        "ttm": {
            "ocf": str(Q2(ttm_ocf)),
            "capex": str(Q2(ttm_capex)),
            "total_true_fcfe": str(Q2(ttm_true_fcfe_tot)),
            "yield_total_a_pct": str(Q2(ttm_true_fcfe_tot / mv_all_a * 100)),
            "non_op_cash_after_tax_est": str(Q2(ttm_non_op_after_tax)),
            "ind_true_fcfe": str(Q2(ttm_ind_fcfe)),
            "yield_ind_a_pct": str(Q2(ttm_ind_fcfe / mv_all_a * 100)),
            "da_26h1_ann": str(Q2(ttm_da_ann)),
            "maint_owner_fcfe": str(Q2(ttm_maint_owner_fcfe)),
            "yield_maint_a_pct": str(Q2(ttm_maint_owner_fcfe / mv_all_a * 100)),
        },
    },
    "module_f_matrices": {
        "matrix_3a_dpo_compression": matrix_3a,
        "matrix_3b_fx_shock": matrix_3b,
        "matrix_3c_ocf_x_capex_fcfe": matrix_3c,
    },
    "checks": checks,
}

out_path = os.path.join(base_dir, "宁德时代_第三章财务法务现金流塌方与真FCFE复算_20261229.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"第3章复算完成：总检查 {len(checks)} 项，通过 {passed} 项，失败 {len(failed)} 项。")
if failed:
    for item in failed:
        print("FAIL:", item)
    raise SystemExit(1)
print("输出文件：", out_path)
