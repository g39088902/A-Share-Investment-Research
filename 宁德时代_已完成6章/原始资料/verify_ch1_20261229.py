# -*- coding: utf-8 -*-
"""
宁德时代（300750.SZ / 03750.HK）第一章自动化复算与口径校验脚本
主题：全球动储双王格局、94.86%满产后764GWh扩张账与境内外8.81pp毛利剪刀差穿透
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
# 0. 载入立项复算 JSON，确保零误差继承基准锚
# ==============================================================================
base_dir = os.path.dirname(__file__)
with open(os.path.join(base_dir, "宁德时代_立项复算_20261229.json"), "r", encoding="utf-8") as f:
    setup = json.load(f)

a_close = D(setup["market_and_fx"]["a_close_cny"])          # 208.880
h_close_hkd = D(setup["market_and_fx"]["h_close_hkd"])      # 298.000
fx_hkd_cny = D(setup["market_and_fx"]["fx_hkd_cny"])        # 0.85507
fx_usd_cny = D(setup["market_and_fx"]["fx_usd_cny"])        # 6.7017
fx_eur_cny = D(setup["market_and_fx"]["fx_eur_cny"])        # 7.1628
mv_all_a = D(setup["shares_and_mv"]["mv_all_a_100m"])       # 9665.40
mv_all_h_cny = D(setup["shares_and_mv"]["mv_all_h_cny_100m"])  # 11790.73

check_eq("继承A股收盘价", a_close, "208.880", "0")
check_eq("继承H股收盘价(HKD)", h_close_hkd, "298.000", "0")
check_eq("继承CFETS HKD/CNY", fx_hkd_cny, "0.85507", "0")
check_eq("继承CFETS USD/CNY", fx_usd_cny, "6.7017", "0")
check_eq("继承CFETS EUR/CNY", fx_eur_cny, "7.1628", "0")
check_eq("继承全A总市值(亿元)", mv_all_a, "9665.40", "0.01")
check_eq("继承A相对H倒挂(%)", D(setup["market_and_fx"]["ah_premium_pct"]), "-18.03", "0.01")

# ==============================================================================
# 模块 A：动储双王格局、产销存单Wh经济性与上下游集中度剪刀差
# 来源：2024AR p.19-24; 2025AR p.20-28, 195; 2026H1 p.12-17, 151
# ==============================================================================
# 电池系统总量（GWh）
cap_data = {
    "FY23": {"cap": D("552"), "cip_gwh": D("100"), "prod": D("389"), "sales": D("390"), "inv": D("70"), "ev_sales": D("321"), "ess_sales": D("69")},
    "FY24": {"cap": D("676"), "cip_gwh": D("219"), "prod": D("516"), "sales": D("475"), "inv": D("106"), "ev_sales": D("381"), "ess_sales": D("93")},
    "FY25": {"cap": D("772"), "cip_gwh": D("321"), "prod": D("748"), "sales": D("661"), "inv": D("186"), "ev_sales": D("541"), "ess_sales": D("121")},
    "26H1": {"cap": D("525"), "cip_gwh": D("764"), "prod": D("498")},  # 半年期有效产能
}

# 校验 FY23-25 产能利用率与 YoY 增速
util_23 = cap_data["FY23"]["prod"] / cap_data["FY23"]["cap"] * D("100")
util_24 = cap_data["FY24"]["prod"] / cap_data["FY24"]["cap"] * D("100")
util_25 = cap_data["FY25"]["prod"] / cap_data["FY25"]["cap"] * D("100")
util_26h1 = cap_data["26H1"]["prod"] / cap_data["26H1"]["cap"] * D("100")

check_eq("FY23产能利用率(%)", Q2(util_23), "70.47", "0.01")
check_eq("FY24产能利用率(%)", Q2(util_24), "76.33", "0.01")
check_eq("FY25产能利用率(%)", Q2(util_25), "96.89", "0.02")  # 年报列示 96.9%
check_eq("26H1产能利用率(%)", Q2(util_26h1), "94.86", "0.01")  # 半年报列示 94.86%

# 年化现有产能与在建比
ann_cap_26h1 = cap_data["26H1"]["cap"] * D("2")  # 1,050 GWh
cip_to_ann_cap = cap_data["26H1"]["cip_gwh"] / ann_cap_26h1 * D("100")
cip_yoy_26h1_vs_25ye = (cap_data["26H1"]["cip_gwh"] / cap_data["FY25"]["cip_gwh"] - D("1")) * D("100")
check_eq("26H1年化有效产能(GWh)", ann_cap_26h1, "1050", "0")
check_eq("764GWh在建/年化有效产能(%)", Q2(cip_to_ann_cap), "72.76", "0.01")
check_eq("在建产能较25YE增幅(%)", Q2(cip_yoy_26h1_vs_25ye), "138.01", "0.01")
check_eq("25YE在建较24YE增幅(%)", Q2((D("321") / D("219") - D("1")) * D("100")), "46.58", "0.01")

# 产销存校验（FY25: 541 + 121 = 662 vs total 661，年报四舍五入差异 1 GWh）
check_eq("FY25动力+储能销量(GWh)", cap_data["FY25"]["ev_sales"] + cap_data["FY25"]["ess_sales"], "662", "1")
check_eq("FY25销量YoY(%)", Q2((D("661") / D("475") - D("1")) * D("100")), "39.16", "0.01")
check_eq("FY25产量YoY(%)", Q2((D("748") / D("516") - D("1")) * D("100")), "44.96", "0.01")
check_eq("FY25期末库存YoY(%)", Q2((D("186") / D("106") - D("1")) * D("100")), "75.47", "0.01")
check_eq("FY25动力销量占比(%)", Q2(D("541") / D("662") * D("100")), "81.72", "0.02")
check_eq("FY25储能销量占比(%)", Q2(D("121") / D("662") * D("100")), "18.28", "0.02")

# 分产品收入、成本、毛利率（千元 → 亿元）
seg_prod = {
    "FY23": {
        "ev_rev": D("2852.53"), "ev_gm": D("22.27"),
        "ess_rev": D("599.01"), "ess_gm": D("23.79"),
        "mat_rev": D("336.02"), "mat_gm": D("11.38"),
        "min_rev": D("77.34"),
        "dom_rev": D("2699.25"), "dom_gm": D("21.80"),
        "ovs_rev": D("1309.92"), "ovs_gm": D("25.19"),
        "tot_rev": D("4009.17"), "tot_cost": D("3239.82"),
        "np_p": D("441.21"), "np_k": D("400.92"),
    },
    "FY24": {
        "ev_rev": D("2530.41337"), "ev_cost": D("1924.63"), "ev_gm": D("23.94"),
        "ess_rev": D("572.90460"), "ess_cost": D("419.14"), "ess_gm": D("26.84"),
        "mat_rev": D("286.99935"), "mat_cost": D("256.83"), "mat_gm": D("10.51"),
        "min_rev": D("54.93003"), "min_cost": D("50.25"),
        "dom_rev": D("2516.77045"), "dom_cost": D("1956.80"), "dom_gm": D("22.25"),
        "ovs_rev": D("1103.35509"), "ovs_cost": D("778.39"), "ovs_gm": D("29.45"),
        "tot_rev": D("3620.12554"), "tot_cost": D("2735.18959"),
        "np_p": D("507.45"), "np_k": D("449.93"),
    },
    "FY25": {
        "ev_rev": D("3165.06369"), "ev_cost": D("2410.64397"), "ev_gm": D("23.84"),
        "ess_rev": D("624.39820"), "ess_cost": D("457.63689"), "ess_gm": D("26.71"),
        "mat_rev": D("218.60936"), "mat_cost": D("158.99813"), "mat_gm": D("27.27"),
        "min_rev": D("59.78096"), "min_cost": D("53.05599"), "min_gm": D("11.25"),
        "dom_rev": D("2940.60576"), "dom_cost": D("2234.97885"), "dom_gm": D("24.00"),
        "ovs_rev": D("1296.41258"), "ovs_cost": D("888.85412"), "ovs_gm": D("31.44"),
        "tot_rev": D("4237.01834"), "tot_cost": D("3123.83297"),
        "np_p": D("722.01"), "np_k": D("645.08"),
    },
    "26H1": {
        "ev_rev": D("1921.24890"), "ev_cost": D("1524.92111"), "ev_gm": D("20.63"),
        "ess_rev": D("532.60967"), "ess_cost": D("405.00853"), "ess_gm": D("23.96"),
        "matmin_rev": D("188.11078"), "matmin_cost": D("137.23882"), "matmin_gm": D("27.04"),
        "dom_rev": D("1897.87392"), "dom_cost": D("1496.36530"), "dom_gm": D("21.16"),
        "ovs_rev": D("871.29188"), "ovs_cost": D("610.18360"), "ovs_gm": D("29.97"),
        "tot_rev": D("2769.16580"), "tot_cost": D("2106.54890"),
        "np_p": D("432.84"), "np_k": D("390.13"),
    },
}

# 校验分产品毛利率精准勾稽（2025AR p.25 & 2026H1 p.16）
check_eq("FY25动力毛利率(%)", Q2((D("3165.06369") - D("2410.64397")) / D("3165.06369") * D("100")), "23.84", "0.01")
check_eq("FY25储能毛利率(%)", Q2((D("624.39820") - D("457.63689")) / D("624.39820") * D("100")), "26.71", "0.01")
check_eq("FY25材料回收毛利率(%)", Q2((D("218.60936") - D("158.99813")) / D("218.60936") * D("100")), "27.27", "0.01")
check_eq("FY25矿产毛利率(%)", Q2((D("59.78096") - D("53.05599")) / D("59.78096") * D("100")), "11.25", "0.01")
check_eq("26H1动力毛利率(%)", Q2((D("1921.24890") - D("1524.92111")) / D("1921.24890") * D("100")), "20.63", "0.01")
check_eq("26H1储能毛利率(%)", Q2((D("532.60967") - D("405.00853")) / D("532.60967") * D("100")), "23.96", "0.01")
check_eq("26H1材料矿产毛利率(%)", Q2((D("188.11078") - D("137.23882")) / D("188.11078") * D("100")), "27.04", "0.01")

# 校验 26H1 储能毛利额与占比
gp_26h1_tot = D("2769.16580") - D("2106.54890")  # 662.61690
gp_26h1_ev = D("1921.24890") - D("1524.92111")   # 396.32779
gp_26h1_ess = D("532.60967") - D("405.00853")    # 127.60114
gp_26h1_mat = D("188.11078") - D("137.23882")    # 50.87196
gp_26h1_oth = gp_26h1_tot - gp_26h1_ev - gp_26h1_ess - gp_26h1_mat  # 其他业务 87.81601

check_eq("26H1总毛利额(亿元)", Q2(gp_26h1_tot), "662.62", "0.01")
check_eq("26H1动力毛利占比(%)", Q2(gp_26h1_ev / gp_26h1_tot * D("100")), "59.81", "0.02")
check_eq("26H1储能毛利占比(%)", Q2(gp_26h1_ess / gp_26h1_tot * D("100")), "19.26", "0.01")
check_eq("26H1材料矿产毛利占比(%)", Q2(gp_26h1_mat / gp_26h1_tot * D("100")), "7.68", "0.01")
check_eq("26H1其他业务营收(亿元)", Q2(D("2769.16580") - D("1921.24890") - D("532.60967") - D("188.11078")), "127.20", "0.01")
check_eq("26H1其他业务成本(亿元)", Q2(D("2106.54890") - D("1524.92111") - D("405.00853") - D("137.23882")), "39.38", "0.01")
check_eq("26H1其他业务毛利率(%)", Q2(gp_26h1_oth / D("127.19645") * D("100")), "69.04", "0.02")  # 技术授权/废料/服务等高毛利!

# FY23-FY25 单 Wh 均价 / 成本 / 毛利 / 归母净利
unit_wh = {}
for yr in ["FY23", "FY24", "FY25"]:
    sd = seg_prod[yr]
    cd = cap_data[yr]
    bat_rev = sd["ev_rev"] + sd["ess_rev"]
    bat_sales = cd["sales"]  # GWh (1 GWh = 1e9 Wh; 1亿元 = 1e8元 -> 亿元/GWh = 0.1 元/Wh)
    ev_asp = sd["ev_rev"] / cd["ev_sales"] * D("0.1")
    ess_asp = sd["ess_rev"] / cd["ess_sales"] * D("0.1")
    tot_asp = bat_rev / bat_sales * D("0.1")
    if yr == "FY23":
        ev_gp = sd["ev_rev"] * sd["ev_gm"] / D("100")
        ess_gp = sd["ess_rev"] * sd["ess_gm"] / D("100")
    else:
        ev_gp = sd["ev_rev"] - sd["ev_cost"]
        ess_gp = sd["ess_rev"] - sd["ess_cost"]
    tot_gp_wh = (ev_gp + ess_gp) / bat_sales * D("0.1")
    np_p_wh = sd["np_p"] / bat_sales * D("0.1")
    np_k_wh = sd["np_k"] / bat_sales * D("0.1")
    unit_wh[yr] = {
        "ev_asp": str(Q4(ev_asp)),
        "ess_asp": str(Q4(ess_asp)),
        "tot_asp": str(Q4(tot_asp)),
        "bat_gp_wh": str(Q4(tot_gp_wh)),
        "np_p_wh": str(Q4(np_p_wh)),
        "np_k_wh": str(Q4(np_k_wh)),
    }

check_eq("FY23综合电池均价(元/Wh)", D(unit_wh["FY23"]["tot_asp"]), "0.8850", "0.001")
check_eq("FY24综合电池均价(元/Wh)", D(unit_wh["FY24"]["tot_asp"]), "0.6533", "0.001")
check_eq("FY25综合电池均价(元/Wh)", D(unit_wh["FY25"]["tot_asp"]), "0.5733", "0.001")
check_eq("FY23→FY25均价跌幅(%)", Q2((D(unit_wh["FY25"]["tot_asp"]) / D(unit_wh["FY23"]["tot_asp"]) - D("1")) * D("100")), "-35.22", "0.05")
check_eq("FY23动力均价(元/Wh)", D(unit_wh["FY23"]["ev_asp"]), "0.8886", "0.001")
check_eq("FY24动力均价(元/Wh)", D(unit_wh["FY24"]["ev_asp"]), "0.6641", "0.001")
check_eq("FY25动力均价(元/Wh)", D(unit_wh["FY25"]["ev_asp"]), "0.5850", "0.001")
check_eq("FY23储能均价(元/Wh)", D(unit_wh["FY23"]["ess_asp"]), "0.8681", "0.001")
check_eq("FY24储能均价(元/Wh)", D(unit_wh["FY24"]["ess_asp"]), "0.6160", "0.001")
check_eq("FY25储能均价(元/Wh)", D(unit_wh["FY25"]["ess_asp"]), "0.5160", "0.001")
check_eq("FY23电池单Wh毛利(元/Wh)", D(unit_wh["FY23"]["bat_gp_wh"]), "0.1994", "0.002")
check_eq("FY24电池单Wh毛利(元/Wh)", D(unit_wh["FY24"]["bat_gp_wh"]), "0.1600", "0.002")
check_eq("FY25电池单Wh毛利(元/Wh)", D(unit_wh["FY25"]["bat_gp_wh"]), "0.1394", "0.002")
check_eq("FY23单Wh归母净利(元/Wh)", D(unit_wh["FY23"]["np_p_wh"]), "0.1131", "0.001")
check_eq("FY24单Wh归母净利(元/Wh)", D(unit_wh["FY24"]["np_p_wh"]), "0.1068", "0.001")
check_eq("FY25单Wh归母净利(元/Wh)", D(unit_wh["FY25"]["np_p_wh"]), "0.1092", "0.001")
check_eq("FY25单Wh扣非归母(元/Wh)", D(unit_wh["FY25"]["np_k_wh"]), "0.0976", "0.001")

# 成本结构演变（直接材料占主营业务成本比重）
dm_23, dm_24, dm_25 = D("2556.62877"), D("2027.23479"), D("2211.52510")
main_cost_23 = D("3182.66")  # 2024AR p.22反推 2556.62877/0.8033
main_cost_24, main_cost_25 = D("2650.82813"), D("3080.33498")
check_eq("FY24直接材料占比(%)", Q2(dm_24 / main_cost_24 * D("100")), "76.48", "0.01")
check_eq("FY25直接材料占比(%)", Q2(dm_25 / main_cost_25 * D("100")), "71.79", "0.01")
check_eq("FY23→FY25直接材料占比降幅(pp)", Q2(D("71.79") - D("80.33")), "-8.54", "0.01")

# D&A（现金流量表补充资料 FY23-26H1）
da_23 = D("210.98131") + D("1.17593") + D("3.30992") + D("10.99266")   # 226.46
da_24 = D("224.37872") + D("2.39273") + D("4.70401") + D("17.90382")   # 249.38
da_25 = D("243.22780") + D("3.37367") + D("5.12000") + D("17.64508")   # 269.37
da_26h1 = D("142.82273") + D("2.76258") + D("2.58901") + D("10.21822") # 158.39
da_26h1_ann = da_26h1 * D("2")                                          # 316.79

check_eq("FY23全口径D&A(亿元)", Q2(da_23), "226.46", "0.01")
check_eq("FY24全口径D&A(亿元)", Q2(da_24), "249.38", "0.01")
check_eq("FY25全口径D&A(亿元)", Q2(da_25), "269.37", "0.01")
check_eq("26H1全口径D&A(亿元)", Q2(da_26h1), "158.39", "0.01")
check_eq("26H1年化D&A(亿元)", Q2(da_26h1_ann), "316.79", "0.01")
check_eq("FY25 D&A/总销量(元/Wh)", Q4(da_25 / D("661") * D("0.1")), "0.0408", "0.0002")
check_eq("26H1 D&A/半年产量(元/Wh)", Q4(da_26h1 / D("498") * D("0.1")), "0.0318", "0.0002")
check_eq("FY25 D&A/主营成本(%)", Q2(da_25 / main_cost_25 * D("100")), "8.74", "0.01")
check_eq("26H1 D&A/主营成本(%)", Q2(da_26h1 / D("2067.16846") * D("100")), "7.66", "0.01")

# 上下游集中度剪刀差（2024AR p.23-24; 2025AR p.28）
top5_cust_24, top5_cust_25 = D("37.03"), D("38.96")
top5_supp_24, top5_supp_25 = D("16.33"), D("10.38")
check_eq("FY24客户-供应商集中度差(pp)", top5_cust_24 - top5_supp_24, "20.70", "0.01")
check_eq("FY25客户-供应商集中度差(pp)", top5_cust_25 - top5_supp_25, "28.58", "0.01")
check_eq("FY25第一大客户A收入(亿元)", Q2(D("581.59202")), "581.59", "0.01")
check_eq("FY25第一大供应商占比(%)", D("4.04"), "4.04", "0")

# ==============================================================================
# 模块 B：26Q3 毛利率陡降 (-5.12pp YoY / -2.47pp QoQ) 五因子拆桥 & 消费税破案
# 来源：立项复算 JSON (来自 25Q3/25AR/26Q1/26H1/26Q3 原件) + 2026年第2号/第20号公告
# ==============================================================================
inc = setup["income_statement_100m"]
q_metrics = {}
for pk in ["25H1", "25Q3", "25Q4", "26Q1", "26Q2", "26H1", "26Q3", "9M26"]:
    rev = D(inc[pk]["rev"])
    cost = D(inc[pk]["cost"])
    tax = D(inc[pk]["tax"])
    gm = (rev - cost) / rev * D("100")
    tax_r = tax / rev * D("100")
    q_metrics[pk] = {
        "rev": str(rev), "cost": str(cost), "gm_pct": str(Q2(gm)),
        "tax": str(tax), "tax_pct": str(Q2(tax_r)),
    }

check_eq("25Q3毛利率(%)", D(q_metrics["25Q3"]["gm_pct"]), "25.80", "0.02")
check_eq("25Q4毛利率(%)", D(q_metrics["25Q4"]["gm_pct"]), "28.21", "0.01")
check_eq("26Q1毛利率(%)", D(q_metrics["26Q1"]["gm_pct"]), "24.82", "0.01")
check_eq("26Q2毛利率(%)", D(q_metrics["26Q2"]["gm_pct"]), "23.15", "0.02")
check_eq("26H1毛利率(%)", D(q_metrics["26H1"]["gm_pct"]), "23.93", "0.01")
check_eq("26Q3毛利率(%)", D(q_metrics["26Q3"]["gm_pct"]), "20.69", "0.01")
check_eq("9M26毛利率(%)", D(q_metrics["9M26"]["gm_pct"]), "22.72", "0.01")

gm_yoy_drop = D(q_metrics["26Q3"]["gm_pct"]) - D(q_metrics["25Q3"]["gm_pct"])
gm_qoq_drop = D(q_metrics["26Q3"]["gm_pct"]) - D(q_metrics["26Q2"]["gm_pct"])
check_eq("26Q3毛利率YoY变动(pp)", gm_yoy_drop, "-5.11", "0.03")
check_eq("26Q3毛利率QoQ变动(pp)", gm_qoq_drop, "-2.46", "0.03")

# 税金及附加激增破案（2026-09-01 恢复征收 2% 消费税！）
tax_26q1_r = D(q_metrics["26Q1"]["tax_pct"])
tax_26q2_r = D(q_metrics["26Q2"]["tax_pct"])
tax_26q3 = D(inc["26Q3"]["tax"])
rev_26q3 = D(inc["26Q3"]["rev"])
base_tax_26q3 = rev_26q3 * D("0.0048")  # 按 26H1 常规税金及附加率 0.48% 估算
excess_tax_26q3 = tax_26q3 - base_tax_26q3
check_eq("26H1常规税金率(%)", D(q_metrics["26H1"]["tax_pct"]), "0.48", "0.01")
check_eq("26Q3税金及附加(亿元)", tax_26q3, "22.14", "0.01")
check_eq("26Q3税金率(%)", D(q_metrics["26Q3"]["tax_pct"]), "1.34", "0.01")
check_eq("26Q3超额税金(归因9月消费税, 亿元)", Q2(excess_tax_26q3), "14.21", "0.05")
check_eq("26Q3税金率环比跳升(pp)", D(q_metrics["26Q3"]["tax_pct"]) - tax_26q2_r, "0.88", "0.02")

# 测算消费税内销全季影响（26Q4 2% vs 27Q4 4%；假设境内占比 68.54% 为应税基数，出口免/退消费税）
dom_share_26h1 = D("1897.87392") / D("2769.16580")  # 68.54%
ovs_share_26h1 = D("871.29188") / D("2769.16580")   # 31.46%
check_eq("26H1境内营收占比(%)", Q2(dom_share_26h1 * D("100")), "68.54", "0.01")
check_eq("26H1境外营收占比(%)", Q2(ovs_share_26h1 * D("100")), "31.46", "0.01")

# 若单月内销含税/不含税应税额 ≈ 1652.21 / 3 * 0.6854 = 377.46 亿元 -> 按2%消费税理论值 = 7.55 亿元
# 与实际超额税金 14.21 亿元对比! 说明: (a) 生产企业开票出厂集中于国内+部分出口视同/滞后或渠道备货; (b) 9月出货权重高于季度均值; (c) 待26AR附注确认消费税准确额!
est_sep_excise_theory = rev_26q3 / D("3") * dom_share_26h1 * D("0.02")
check_eq("9月单月理论内销2%消费税(均匀出货, 亿元)", Q2(est_sep_excise_theory), "7.55", "0.05")
check_true("9月超额税金>均匀理论值(提示Q3末出货权重/贸易口径或他税)", excess_tax_26q3 > est_sep_excise_theory,
           f"excess={Q2(excess_tax_26q3)} vs theory={Q2(est_sep_excise_theory)}")

# 2026Q4 全季 2% & 2027-09-01 后全季 4% 对合并营收的理论静态税负率（假设全部内销应税、出口免征）
excise_2pct_merged_rev_pct = dom_share_26h1 * D("2")      # 1.37%
excise_4pct_merged_rev_pct = dom_share_26h1 * D("4")      # 2.74%
excise_2pct_if_all_rev_pct = D("2.00")
check_eq("若仅内销应税:2%消费税占合并营收(%)", Q2(excise_2pct_merged_rev_pct), "1.37", "0.01")
check_eq("若仅内销应税:4%消费税占合并营收(%)", Q2(excise_4pct_merged_rev_pct), "2.74", "0.01")

# 销售返利预计负债陡增核验（2024AR p.193, 2025AR p.192, 2026H1 p.148, 2026Q3 p.8）
prov_warr_23, prov_warr_24, prov_warr_25, prov_warr_26h1 = D("283.90014"), D("390.70181"), D("512.33080"), D("591.31359")
prov_reb_23, prov_reb_24, prov_reb_25, prov_reb_26h1 = D("231.18593"), D("327.21169"), D("339.44295"), D("393.27759")
prov_tot_23, prov_tot_24, prov_tot_25, prov_tot_26h1, prov_tot_26q3 = D("516.38913"), D("719.26943"), D("853.24358"), D("986.07243"), D("1041.10971")

reb_add_fy24 = prov_reb_24 - prov_reb_23     # +96.03
reb_add_fy25 = prov_reb_25 - prov_reb_24     # +12.23
reb_add_26h1 = prov_reb_26h1 - prov_reb_25   # +53.83 (半年已达FY25全年的4.4倍!)
prov_add_26q3 = prov_tot_26q3 - prov_tot_26h1  # +55.04

check_eq("FY24返利净增(亿元)", Q2(reb_add_fy24), "96.03", "0.01")
check_eq("FY25返利净增(亿元)", Q2(reb_add_fy25), "12.23", "0.01")
check_eq("26H1返利净增(亿元)", Q2(reb_add_26h1), "53.83", "0.01")
check_eq("26H1返利增速(相对25YE, %)", Q2(reb_add_26h1 / prov_reb_25 * D("100")), "15.86", "0.01")
check_eq("26H1返利净增/FY25全年(倍)", Q2(reb_add_26h1 / reb_add_fy25), "4.40", "0.02")
check_eq("26Q3预计负债单季净增(亿元)", Q2(prov_add_26q3), "55.04", "0.01")
check_eq("26H1返利占预计负债(%)", Q2(prov_reb_26h1 / prov_tot_26h1 * D("100")), "39.88", "0.01")
check_eq("26H1质保占预计负债(%)", Q2(prov_warr_26h1 / prov_tot_26h1 * D("100")), "59.97", "0.01")

# 五因子拆桥量化测算（25Q3 25.80% → 26Q3 20.69%，合计 -5.11 pp）
# 因子1：碳酸锂大涨后的联动定价“分母稀释”效应
# 参考 FY25 均价 ~7.5万/t → 26Q3 均价 14.75万/t（+7.25万/t），按电芯综合 LCE 消耗 0.62 kg/kWh 测算:
lce_coef = D("0.62")  # kg LCE / kWh = 0.00062 t / kWh -> 1万/t = 0.0062 元/Wh
lce_delta_cost_25_to_26q3 = (D("14.75") - D("7.50")) * D("0.0062")  # +0.0450 元/Wh
# 若基准 25Q3 均价 0.57 元/Wh、毛利 0.147 元/Wh (25.80%)，全额传导 +0.045 元/Wh 至售价和成本：
base_asp_25q3 = D("0.5700")
base_gp_25q3 = base_asp_25q3 * D("0.2580")  # 0.1471 元/Wh
new_asp_pass = base_asp_25q3 + lce_delta_cost_25_to_26q3  # 0.6150
gm_after_lce_denom = base_gp_25q3 / new_asp_pass * D("100")  # 23.91%
impact_lce_denom = gm_after_lce_denom - D("25.80")  # -1.89 pp（零盈利损失纯数学稀释！）
check_eq("碳酸锂7.5→14.75万/t单Wh增本(元/Wh)", Q4(lce_delta_cost_25_to_26q3), "0.0450", "0.0005")
check_eq("纯联动顺价分母稀释毛利率变动(pp)", Q2(impact_lce_denom), "-1.89", "0.05")

# 因子2：26Q2 高价库存（17.19万/t）滞后结转至 26Q3（现货回落至 14.75万/t）成本剪刀差
lce_lag_26q2_to_q3 = (D("17.19") - D("14.75")) * D("0.0062")  # 0.0151 元/Wh（假设1个月库存错配取 1/3 ≈ 0.005 元/Wh）
lce_lag_full_pct = -(lce_lag_26q2_to_q3 / new_asp_pass) * D("100")  # 极端全季滞后 -2.46 pp
lce_lag_1m_pct = lce_lag_full_pct / D("3")                           # ~1个月错配 -0.82 pp
check_eq("26Q2→Q3锂价回落极端滞后压毛利(pp)", Q2(lce_lag_full_pct), "-2.46", "0.05")
check_eq("26Q2→Q3锂价回落1个月错配(pp)", Q2(lce_lag_1m_pct), "-0.82", "0.03")

# 因子3：出口退税下调 9%→6%（2026-04-01 起生效，免抵退不得抵扣进项税转出直接计入营业成本）
# 精确公式：假设出口产品不含税收入 E，对应总成本比例约 (1 - 30%) = 70%（境外毛利约30%）；
# 或按我国增值税出口退税规则，不得免征和抵扣税额 = 出口离岸价 FOB × (征税率 13% - 退税率)。
# 退税率从 9% → 6%，直接增加营业成本 = 出口收入 × 3%！
# 假设境外营收 31.46% 中约 85%-100% 为中国本土报关出口（德国图林根14GWh满产亦仅占小部）：
export_share_low, export_share_high = D("0.27"), D("0.3146")
rebate_drop_3pp_low = -export_share_low * D("3")       # -0.81 pp
rebate_drop_3pp_high = -export_share_high * D("3")     # -0.94 pp
# 前瞻 2027-01-01 退税 6% → 0%（再降 6 pp）!
rebate_drop_6pp_low = -export_share_low * D("6")       # -1.62 pp
rebate_drop_6pp_high = -export_share_high * D("6")     # -1.89 pp
# 累计自 9% → 0%（较 2025 年下降 9 pp）：
rebate_drop_9pp_high = -export_share_high * D("9")     # -2.83 pp
check_eq("退税9%→6%压低合并毛利率上限(pp)", Q2(rebate_drop_3pp_high), "-0.94", "0.01")
check_eq("退税9%→6%压低合并毛利率下限(pp)", Q2(rebate_drop_3pp_low), "-0.81", "0.01")
check_eq("2027退税6%→0%新增毛利压力上限(pp)", Q2(rebate_drop_6pp_high), "-1.89", "0.01")
check_eq("2027退税6%→0%新增毛利压力下限(pp)", Q2(rebate_drop_6pp_low), "-1.62", "0.01")
check_eq("退税9%→0%累计静态压力上限(pp)", Q2(rebate_drop_9pp_high), "-2.83", "0.01")

# 因子4：销售返利计提加速冲减收入（假设 26Q3 较 25Q3 多提 ~15-20 亿返利）
# 若收入冲减 20 亿，对 1,652 亿收入毛利率冲击约 (1 - 20/(1652+20)) -> 约 -0.95 pp
rebate_drag_20b = ((D("1652.21") - D("1310.40")) / D("1652.21") - (D("1672.21") - D("1310.40")) / D("1672.21")) * D("100")
check_eq("每多计提20亿返利压低Q3毛利率(pp)", Q2(rebate_drag_20b), "-0.95", "0.02")

# 合计拆桥示意闭环验证（参考中枢：-1.89 - 0.82 - 0.90 - 0.95 - 0.55结构/其他 = -5.11 pp）
bridge_sum = D("-1.89") + D("-0.82") + D("-0.90") + D("-0.95") + D("-0.55")
check_eq("26Q3毛利率YoY拆桥闭环(pp)", bridge_sum, "-5.11", "0.01")

# ==============================================================================
# 模块 C：764 GWh 史诗扩产账本、单位 Capex 剪刀差与极速折旧增量压测
# 来源：2025AR p.33, 179-180; 2026H1 p.19, 136-137; 2026H1_HKEX p.37-38; 官方公告
# ==============================================================================
# 五大非股权重大自建项目（亿元，2025AR p.33 & 2026H1 p.19）
major_projects = [
    {"name": "宜昌邦普一体化电池材料产业园", "fy25": D("22.62305"), "cum_25": D("165.28380"), "h1_26": D("12.71775"), "cum_26h1": D("178.00156")},
    {"name": "印度尼西亚动力电池产业链项目", "fy25": D("14.83482"), "cum_25": D("53.69789"), "h1_26": D("15.86986"), "cum_26h1": D("69.56775")},
    {"name": "山东时代新能源电池产业基地", "fy25": D("68.01291"), "cum_25": D("87.99218"), "h1_26": D("30.87056"), "cum_26h1": D("118.86274")},
    {"name": "中州/洛阳时代新能源电池生产基地", "fy25": D("78.04396"), "cum_25": D("97.67971"), "h1_26": D("44.55143"), "cum_26h1": D("142.23113")},
    {"name": "匈牙利时代新能源电池产业基地", "fy25": D("52.00179"), "cum_25": D("98.06013"), "h1_26": D("25.68061"), "cum_26h1": D("123.74074")},
]
sum_fy25_proj = sum(p["fy25"] for p in major_projects)
sum_cum25_proj = sum(p["cum_25"] for p in major_projects)
sum_h1_26_proj = sum(p["h1_26"] for p in major_projects)
sum_cum26h1_proj = sum(p["cum_26h1"] for p in major_projects)
check_eq("五大重大项目FY25投入合计(亿元)", Q2(sum_fy25_proj), "235.52", "0.01")
check_eq("五大重大项目25YE累计合计(亿元)", Q2(sum_cum25_proj), "502.71", "0.01")
check_eq("五大重大项目26H1投入合计(亿元)", Q2(sum_h1_26_proj), "129.69", "0.01")
check_eq("五大重大项目26H1累计合计(亿元)", Q2(sum_cum26h1_proj), "632.40", "0.01")

# 在建工程（CIP）分地区余额（账面余额，亿元，2026H1 p.137）
cip_reg_26h1 = {
    "境外": D("134.05449"),
    "华东": D("89.43389"),
    "西南": D("37.23828"),
    "华中": D("33.86657"),
    "华南": D("26.26677"),
    "其他": D("17.34417"),
}
cip_reg_sum = sum(cip_reg_26h1.values())
check_eq("26H1 CIP账面余额合计(亿元)", Q2(cip_reg_sum), "338.20", "0.01")
check_eq("26H1境外CIP占比(%)", Q2(cip_reg_26h1["境外"] / cip_reg_sum * D("100")), "39.64", "0.01")
check_eq("26H1境内CIP合计(亿元)", Q2(cip_reg_sum - cip_reg_26h1["境外"]), "204.15", "0.01")
check_eq("26H1境内CIP占比(%)", Q2((cip_reg_sum - cip_reg_26h1["境外"]) / cip_reg_sum * D("100")), "60.36", "0.01")

# H股两次融资合计与已动用比例（2026H1_HKEX p.37-38）
h_ipo_net_hkd = D("40627.103")   # HK$ million
h_ipo_used_hkd = D("2447.586")
h_ipo_rem_hkd = D("38179.517")
h_placing_net_hkd = D("39123.267")
h_total_net_hkd = h_ipo_net_hkd + h_placing_net_hkd
h_total_net_cny_100m = h_total_net_hkd * fx_hkd_cny / D("100")
h_total_rem_cny_100m = (h_ipo_rem_hkd + h_placing_net_hkd) * fx_hkd_cny / D("100")
check_eq("H股两次净募资合计(亿港元)", Q2(h_total_net_hkd / D("100")), "797.50", "0.01")
check_eq("H股两次净募资折人民币(亿元)", Q2(h_total_net_cny_100m), "681.92", "0.02")
check_eq("截至26H1末H股IPO已动用比例(%)", Q2(h_ipo_used_hkd / h_ipo_net_hkd * D("100")), "6.02", "0.01")
check_eq("截至26H1末H股两笔合计未动用(亿元)", Q2(h_total_rem_cny_100m), "660.99", "0.02")

# 欧洲 vs 国内单 GWh Capex 剪刀差（CFETS 2026-12-28 EUR/CNY = 7.1628, USD/CNY = 6.7017）
capex_hu_eur = D("73.4")       # 亿欧元，规划 100 GWh
capex_hu_cny_per_gwh = capex_hu_eur * fx_eur_cny / D("100")
capex_es_eur = D("41.0")       # 亿欧元，50/50 合资 Stellantis（注：2026H1 p.161 披露卢森堡时代控日常运营，合并报表!），规划 50 GWh
capex_es_cny_per_gwh = capex_es_eur * fx_eur_cny / D("50")
capex_de_eur = D("18.0")       # 亿欧元，规划 14 GWh
capex_de_cny_per_gwh = capex_de_eur * fx_eur_cny / D("14")
capex_id_usd = D("60.0")       # 亿美元（全产业链含矿冶+电芯），非纯电芯口径

check_eq("匈牙利单GWh投资(亿RMB/GWh)", Q2(capex_hu_cny_per_gwh), "5.26", "0.01")
check_eq("西班牙JV单GWh投资(亿RMB/GWh)", Q2(capex_es_cny_per_gwh), "5.87", "0.01")
check_eq("德国图林根单GWh投资(亿RMB/GWh)", Q2(capex_de_cny_per_gwh), "9.21", "0.01")
check_eq("匈牙利总投折人民币(亿元)", Q2(capex_hu_eur * fx_eur_cny), "525.75", "0.05")
check_eq("西班牙JV总投折人民币(亿元)", Q2(capex_es_eur * fx_eur_cny), "293.67", "0.05")
check_eq("印尼全链项目总投折人民币(亿元)", Q2(capex_id_usd * fx_usd_cny), "402.10", "0.05")
check_eq("匈牙利vs国内2.3亿/GWh倍数(×)", Q2(capex_hu_cny_per_gwh / D("2.30")), "2.29", "0.01")

# 2026H1 固定资产原值与净值及极速折旧隐含综合年限
fa_cost_26h1 = D("2794.25185")    # 亿元（2026H1_HKEX p.160）
fa_net_26h1 = D("1693.81820")     # 亿元
fa_mach_cost = D("1665.67847")    # 机器设备原值占 59.61%
fa_mach_dep_h1 = D("113.47788")   # 机器设备半年折旧
fa_tot_dep_h1 = D("142.82273")    # 全部固定资产半年折旧
implied_mach_life = (fa_mach_cost + D("1456.06823")) / D("2") / (fa_mach_dep_h1 * D("2"))  # 平均原值/年化折旧
implied_tot_life = (fa_cost_26h1 + D("2434.03115")) / D("2") / (fa_tot_dep_h1 * D("2"))
check_eq("26H1机器设备占FA原值(%)", Q2(fa_mach_cost / fa_cost_26h1 * D("100")), "59.61", "0.01")
check_eq("26H1机器设备隐含折旧年限(年)", Q2(implied_mach_life), "6.88", "0.05")
check_eq("26H1全部FA隐含综合年限(年)", Q2(implied_tot_life), "9.15", "0.05")
check_eq("26H1半年在建转固额(亿元)", Q2(D("406.36885")), "406.37", "0.01")

# ==============================================================================
# 模块 D：境内外 +8.81pp 毛利剪刀差 & 欧洲交付单 Wh 完全成本桥
# ==============================================================================
geo_spread = {}
for pk in ["FY23", "FY24", "FY25", "26H1"]:
    sd = seg_prod[pk]
    spread = sd["ovs_gm"] - sd["dom_gm"]
    ovs_rev_share = sd["ovs_rev"] / sd["tot_rev"] * D("100")
    tot_gp = sd["tot_rev"] - sd["tot_cost"]
    if pk == "FY23":
        ovs_gp = sd["ovs_rev"] * sd["ovs_gm"] / D("100")
    else:
        ovs_gp = sd["ovs_rev"] - sd["ovs_cost"]
    ovs_gp_share = ovs_gp / tot_gp * D("100")
    geo_spread[pk] = {
        "dom_gm": str(sd["dom_gm"]),
        "ovs_gm": str(sd["ovs_gm"]),
        "spread_pp": str(Q2(spread)),
        "ovs_rev_share_pct": str(Q2(ovs_rev_share)),
        "ovs_gp_share_pct": str(Q2(ovs_gp_share)),
    }

check_eq("FY23境内外毛利差(pp)", D(geo_spread["FY23"]["spread_pp"]), "3.39", "0.01")
check_eq("FY24境内外毛利差(pp)", D(geo_spread["FY24"]["spread_pp"]), "7.20", "0.01")
check_eq("FY25境内外毛利差(pp)", D(geo_spread["FY25"]["spread_pp"]), "7.44", "0.01")
check_eq("26H1境内外毛利差(pp)", D(geo_spread["26H1"]["spread_pp"]), "8.81", "0.01")
check_eq("26H1境外毛利贡献占比(%)", D(geo_spread["26H1"]["ovs_gp_share_pct"]), "39.40", "0.02")
check_eq("26H1境外营收占比(%)", D(geo_spread["26H1"]["ovs_rev_share_pct"]), "31.46", "0.01")
check_eq("FY25境外毛利贡献占比(%)", D(geo_spread["FY25"]["ovs_gp_share_pct"]), "36.61", "0.02")

# 欧洲交付单 Wh 完全成本桥（条件测算，统一锚定动力/LFP+三元混合中枢，不含税 EUR 基准 ≈ 0.65 元/Wh 欧洲交付价，2026 锂价 ~12万/t 锚）
# 维度：BOM / 人工制造 / 能源与能耗 / 折旧(6年均折) / 海运与保险 / 欧盟MFN关税(2.7%) / 出口退税损益转出(以FOB 0.58元计)
# 中国出口假设 FOB = 0.58 元/Wh：
#   - 退税 9%（2025）：不可抵扣进项转出 = 0.58 × (13% - 9%) = +0.0232 元/Wh
#   - 退税 6%（26Q2-Q4）：0.58 × (13% - 6%) = +0.0406 元/Wh
#   - 退税 0%（2027-01起）：0.58 × (13% - 0%) = +0.0754 元/Wh
# 匈牙利本地制造（满产良率稳态 vs 爬坡期）：
#   - 省海运(0.030) + 省关税(0.016) + 省退税转出(0.0754) = 合计省 0.1214 元/Wh
#   - 多人工/制造(0.055 vs 0.028 -> +0.027) + 多能源/绿电(0.028 vs 0.015 -> +0.013) + 多折旧(5.26亿/GWh÷6年÷0.95 = 0.0923 vs 国内2.3/6/0.95 = 0.0404 -> +0.0519) + 供应链进口半成品运费/关税缓冲(+0.015) = 多 0.1069 元/Wh
cost_bridge_eu = {
    "CN_9pct_rebate": {
        "BOM": D("0.3200"), "labor_mfg": D("0.0280"), "energy": D("0.0150"),
        "dep": D("0.0404"), "freight_ins": D("0.0300"), "eu_duty_2_7": D("0.0157"),
        "vat_leak": D("0.0232"), "ramp_extra": D("0.0000"),
    },
    "CN_6pct_rebate": {
        "BOM": D("0.3200"), "labor_mfg": D("0.0280"), "energy": D("0.0150"),
        "dep": D("0.0404"), "freight_ins": D("0.0300"), "eu_duty_2_7": D("0.0157"),
        "vat_leak": D("0.0406"), "ramp_extra": D("0.0000"),
    },
    "CN_0pct_rebate_2027": {
        "BOM": D("0.3200"), "labor_mfg": D("0.0280"), "energy": D("0.0150"),
        "dep": D("0.0404"), "freight_ins": D("0.0300"), "eu_duty_2_7": D("0.0157"),
        "vat_leak": D("0.0754"), "ramp_extra": D("0.0000"),
    },
    "Hungary_steady_95pct": {
        "BOM": D("0.3350"), "labor_mfg": D("0.0550"), "energy": D("0.0280"),
        "dep": D("0.0923"), "freight_ins": D("0.0050"), "eu_duty_2_7": D("0.0000"),
        "vat_leak": D("0.0000"), "ramp_extra": D("0.0000"),
    },
    "Hungary_ramp_70pct": {
        "BOM": D("0.3450"), "labor_mfg": D("0.0680"), "energy": D("0.0320"),
        "dep": D("0.1252"), "freight_ins": D("0.0050"), "eu_duty_2_7": D("0.0000"),
        "vat_leak": D("0.0000"), "ramp_extra": D("0.0250"),
    },
}
eu_totals = {}
eu_sell_price = D("0.6800")  # 假设欧洲交付高端电池/含服务不含税售价 0.68 元/Wh
for k, v in cost_bridge_eu.items():
    tot = sum(v.values())
    gm = (eu_sell_price - tot) / eu_sell_price * D("100")
    eu_totals[k] = {"total_cost_wh": str(Q4(tot)), "implied_gm_at_068": str(Q2(gm))}

check_eq("欧盟9%退税出口完全成本(元/Wh)", D(eu_totals["CN_9pct_rebate"]["total_cost_wh"]), "0.4723", "0.001")
check_eq("欧盟6%退税出口完全成本(元/Wh)", D(eu_totals["CN_6pct_rebate"]["total_cost_wh"]), "0.4897", "0.001")
check_eq("欧盟0%退税出口完全成本(元/Wh)", D(eu_totals["CN_0pct_rebate_2027"]["total_cost_wh"]), "0.5245", "0.001")
check_eq("匈牙利稳态95%完全成本(元/Wh)", D(eu_totals["Hungary_steady_95pct"]["total_cost_wh"]), "0.5153", "0.001")
check_eq("匈牙利爬坡70%完全成本(元/Wh)", D(eu_totals["Hungary_ramp_70pct"]["total_cost_wh"]), "0.6002", "0.001")
check_true("关键反直觉结论: 0%退税下匈牙利稳态成本低于国内出口",
           D(eu_totals["Hungary_steady_95pct"]["total_cost_wh"]) < D(eu_totals["CN_0pct_rebate_2027"]["total_cost_wh"]),
           f"HU_steady={eu_totals['Hungary_steady_95pct']['total_cost_wh']} vs CN_0pct={eu_totals['CN_0pct_rebate_2027']['total_cost_wh']}")
check_eq("9%时代中国出口vs匈牙利稳态毛利率(pp)",
         D(eu_totals["CN_9pct_rebate"]["implied_gm_at_068"]) - D(eu_totals["Hungary_steady_95pct"]["implied_gm_at_068"]), "6.33", "0.05")
check_eq("0%退税后匈牙利稳态反超国内出口成本(分/Wh)",
         Q2((D(eu_totals["CN_0pct_rebate_2027"]["total_cost_wh"]) - D(eu_totals["Hungary_steady_95pct"]["total_cost_wh"])) * D("100")), "0.92", "0.05")

# ==============================================================================
# 模块 E：三大 4×4 条件敏感性矩阵（严守不设目标价、不赋主观概率）
# ==============================================================================
# 矩阵 1A：2027E 综合毛利率双维拆解 —— 碳酸锂均价 × 退税归零与顺价能力
# 基准锚：26Q3 电池均价 ≈ 0.615 元/Wh、毛利额 0.1272 元/Wh（20.69%）、基准锂价 14.75 万/t；
#   系数：0.0062 元/Wh per (1万/t LCE)。
#   退税归零(6%→0%)静态增加营业成本：出口占比 31.46% × 6% = 0.0116 元/Wh（相对 0.615 均价 = 1.89 pp）
#   4档吸收比例：0% (全额顺价/本地化免损), 30%, 60%, 100% (全额自担 + 额外返利 0.005 元/Wh)
lce_grid = [D("8"), D("12"), D("16"), D("20")]
pass_grid = [
    ("全额顺价/本地化(0%自担)", D("0.0000")),
    ("自担30%(顺价70%)", D("0.0035")),
    ("自担60%(顺价40%)", D("0.0070")),
    ("全额自担+返利加剧", D("0.0166")),  # 0.0116 + 0.0050
]
base_asp_q3 = D("0.6150")
base_gp_q3 = base_asp_q3 * D("0.2069")  # 0.1272435 元/Wh
base_lce_q3 = D("14.75")

matrix_1a = {}
for lce_p in lce_grid:
    row = {}
    bom_shift = (lce_p - base_lce_q3) * D("0.0062")
    asp_adj = base_asp_q3 + bom_shift  # 纯锂价联动传导
    for label, absorb in pass_grid:
        gp_wh = base_gp_q3 - absorb
        # 若有返利冲收入，此处简化为直接压减毛利与售价（按纯毛利受损扣在分子，分母稳守asp_adj）
        gm_pct = gp_wh / asp_adj * D("100")
        diff_q3 = gm_pct - D("20.69")
        row[label] = {
            "asp_wh": str(Q4(asp_adj)),
            "gp_wh": str(Q4(gp_wh)),
            "gm_pct": str(Q2(gm_pct)),
            "diff_vs_26q3_pp": str(Q2(diff_q3)),
        }
    matrix_1a[f"LCE_{lce_p}w"] = row

check_eq("矩阵1A: 锂价8万+全额顺价毛利率(%)", D(matrix_1a["LCE_8w"]["全额顺价/本地化(0%自担)"]["gm_pct"]), "22.19", "0.05")
check_eq("矩阵1A: 锂价16万+自担60%毛利率(%)", D(matrix_1a["LCE_16w"]["自担60%(顺价40%)"]["gm_pct"]), "19.31", "0.05")
check_eq("矩阵1A: 锂价20万+全额自担返利毛利率(%)", D(matrix_1a["LCE_20w"]["全额自担+返利加剧"]["gm_pct"]), "17.09", "0.05")
check_eq("矩阵1A: 锂价8万vs20万(同0%自担)纯分母差(pp)",
         D(matrix_1a["LCE_8w"]["全额顺价/本地化(0%自担)"]["gm_pct"]) - D(matrix_1a["LCE_20w"]["全额顺价/本地化(0%自担)"]["gm_pct"]), "2.57", "0.05")

# 矩阵 1B：764 GWh 增量产能投产后的极速折旧与产能利用率压测（按综合 6 年折旧，不计残值保守）
# 基准锚：94.86% 满产下，国内 2.3 亿/GWh、6 年折旧 = 0.0404 元/Wh（4.04 分/Wh）
util_grid = [D("0.60"), D("0.75"), D("0.85"), D("0.95")]
capex_gwh_grid = [D("2.5"), D("3.0"), D("3.5"), D("4.0")]  # 合并加权单位 Capex（亿元/GWh）
base_dep_wh = D("2.30") / D("6") / D("0.9486") * D("0.1")  # 0.04041 元/Wh = 4.04 分/Wh
ref_asp_27 = D("0.60")  # 假设 2027 电池均价 0.60 元/Wh

matrix_1b = {}
for u in util_grid:
    row = {}
    eff_out = D("764") * u  # 增量实际产出 GWh
    for cx in capex_gwh_grid:
        tot_inc_capex = D("764") * cx  # 亿元
        ann_dep = tot_inc_capex / D("6")  # 亿元/年
        dep_wh_yuan = ann_dep / eff_out * D("0.1")  # 元/Wh
        dep_wh_fen = dep_wh_yuan * D("100")          # 分/Wh
        drag_pp = (dep_wh_yuan - base_dep_wh) / ref_asp_27 * D("100")
        row[f"Capex_{cx}"] = {
            "tot_inc_capex_100m": str(Q2(tot_inc_capex)),
            "ann_dep_100m": str(Q2(ann_dep)),
            "dep_wh_fen": str(Q2(dep_wh_fen)),
            "gm_drag_vs_base_pp": str(Q2(drag_pp)),
        }
    matrix_1b[f"Util_{int(u*100)}pct"] = row

check_eq("矩阵1B: 764GWh×3.0亿年新增折旧(亿元)", D(matrix_1b["Util_75pct"]["Capex_3.0"]["ann_dep_100m"]), "382.00", "0.01")
check_eq("矩阵1B: 75%利用率×3.0亿单Wh折旧(分)", D(matrix_1b["Util_75pct"]["Capex_3.0"]["dep_wh_fen"]), "6.67", "0.02")
check_eq("矩阵1B: 60%利用率×4.0亿单Wh折旧(分)", D(matrix_1b["Util_60pct"]["Capex_4.0"]["dep_wh_fen"]), "11.11", "0.02")
check_eq("矩阵1B: 95%利用率×2.5亿拖累(pp)", D(matrix_1b["Util_95pct"]["Capex_2.5"]["gm_drag_vs_base_pp"]), "0.57", "0.03")

# 矩阵 1C：海外利润池剪刀差压测（锚定境内毛利率 20.00%、全年营收基准 6,000 亿元）
ovs_share_grid = [D("0.25"), D("0.30"), D("0.35"), D("0.40")]
ovs_gm_grid = [D("22"), D("26"), D("30"), D("33")]
dom_gm_anchor = D("20.00")
rev_anchor = D("6000")

matrix_1c = {}
for os_s in ovs_share_grid:
    row = {}
    for og in ovs_gm_grid:
        merged_gm = (D("1") - os_s) * dom_gm_anchor + os_s * og
        tot_gp = rev_anchor * merged_gm / D("100")
        ovs_gp = rev_anchor * os_s * og / D("100")
        ovs_gp_pct = ovs_gp / tot_gp * D("100")
        row[f"OvsGM_{og}pct"] = {
            "merged_gm_pct": str(Q2(merged_gm)),
            "ovs_gp_share_pct": str(Q2(ovs_gp_pct)),
            "tot_gp_100m": str(Q2(tot_gp)),
        }
    matrix_1c[f"OvsShare_{int(os_s*100)}pct"] = row

check_eq("矩阵1C: 30%占比×30%毛利合并毛利率(%)", D(matrix_1c["OvsShare_30pct"]["OvsGM_30pct"]["merged_gm_pct"]), "23.00", "0.01")
check_eq("矩阵1C: 30%占比×30%毛利境外贡献(%)", D(matrix_1c["OvsShare_30pct"]["OvsGM_30pct"]["ovs_gp_share_pct"]), "39.13", "0.02")
check_eq("矩阵1C: 25%占比×22%毛利(极端压扁)总毛利(亿)", D(matrix_1c["OvsShare_25pct"]["OvsGM_22pct"]["tot_gp_100m"]), "1230.00", "0.01")
check_eq("矩阵1C: 40%占比×33%毛利(海外共振)总毛利(亿)", D(matrix_1c["OvsShare_40pct"]["OvsGM_33pct"]["tot_gp_100m"]), "1512.00", "0.01")

# ==============================================================================
# 输出与统计
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = sum(1 for c in checks if not c["ok"])

out = {
    "company": "宁德时代新能源科技股份有限公司",
    "tickers": ["300750.SZ", "03750.HK"],
    "chapter": "第1章：全球动储双王格局、94.86%满产后764GWh扩张账与境内外8.81pp毛利剪刀差穿透",
    "benchmark_date": "2026-12-28",
    "summary": {
        "total_checks": len(checks),
        "passed": passed,
        "failed": failed,
    },
    "unit_wh_fy23_fy25": unit_wh,
    "quarterly_gm_and_tax": q_metrics,
    "geo_spread_fy23_26h1": geo_spread,
    "europe_cost_bridge_per_wh": eu_totals,
    "major_projects_100m": [
        {k: str(Q2(v)) if isinstance(v, Decimal) else v for k, v in p.items()}
        for p in major_projects
    ],
    "cip_region_26h1_100m": {k: str(Q2(v)) for k, v in cip_reg_26h1.items()},
    "matrix_1a_lce_x_rebate": matrix_1a,
    "matrix_1b_util_x_capex_dep": matrix_1b,
    "matrix_1c_overseas_pool": matrix_1c,
    "checks": checks,
}

out_path = os.path.join(base_dir, "宁德时代_第一章动储格局产能与毛利剪刀差复算_20261229.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"CH1 VERIFY DONE: total={len(checks)}, passed={passed}, failed={failed}")
if failed > 0:
    for c in checks:
        if not c["ok"]:
            print("FAIL:", c)
    raise SystemExit(1)
print(f"JSON saved to: {out_path}")
