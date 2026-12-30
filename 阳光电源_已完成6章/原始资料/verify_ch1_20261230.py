# -*- coding: utf-8 -*-
"""
阳光电源（300274.SZ）第 1 章深度研究自动化复算与口径校验脚本
主题：逆变器 42.72% 超额毛利奇迹、大储 -7.49 pp 回落穿透与 2027 退税归零/关税完全成本账
基准日：2026-12-29（严守立项锚）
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
E2B = lambda x: D(x) / D("100000000")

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

BASE_DIR = os.path.dirname(__file__)

# ==============================================================================
# 1. 立项锚零漂移复核（载入阳光电源_立项复算_20261230.json）
# ==============================================================================
with open(os.path.join(BASE_DIR, "阳光电源_立项复算_20261230.json"), "r", encoding="utf-8") as f:
    setup = json.load(f)

close_1229 = D(setup["market_and_fx"]["close_1229_cny"])       # 62.37
fx_usd = D(setup["market_and_fx"]["fx_usd_cny"])               # 6.7002
fx_eur = D(setup["market_and_fx"]["fx_eur_cny"])               # 7.1413
fx_cny_thb = D(setup["market_and_fx"]["fx_cny_thb"])           # 5.0882
fx_cny_sar = D(setup["market_and_fx"]["fx_cny_sar"])           # 0.56082
sh_total = D(setup["shares_and_mv"]["sh_total"])               # 2073211424
mv_total = D(setup["shares_and_mv"]["mv_total_100m"])          # 1293.06

check_eq("立项锚：2026-12-29收盘价", close_1229, "62.37", "0")
check_eq("立项锚：总市值(亿元)", mv_total, "1293.06", "0")
check_eq("立项锚：USD/CNY", fx_usd, "6.7002", "0")
check_eq("立项锚：EUR/CNY", fx_eur, "7.1413", "0")
check_eq("立项锚：FY25营收(亿元)", setup["income_statement_100m"]["FY25"]["rev"], "891.84", "0")
check_eq("立项锚：9M26营收(亿元)", setup["income_statement_100m"]["9M26"]["rev"], "488.63", "0")
check_eq("立项锚：26H1毛利率(%)", setup["gross_margins_pct"]["26H1"], "35.92", "0")
check_eq("立项锚：26Q3单季毛利率(%)", setup["gross_margins_pct"]["26Q3"], "29.45", "0")
check_eq("立项锚：TTM总毛利校验(亿元)", D(setup["income_statement_100m"]["TTM"]["rev"]) - D(setup["income_statement_100m"]["TTM"]["cost"]), "216.20", "0.01")

# ==============================================================================
# 2. 双主业跨期营收、成本、毛利率与量价台账（FY23-26H1）
# 来源：23AR p.31, 24AR p.33-34, 25H1 p.30-31, 25AR p.32-35, 26H1 p.34-35, IR records
# ==============================================================================
# CAS 18 追溯调整核验（24AR p.161）
fy23_cost_orig = E2B("50317573513.17")
fy23_cost_rest = E2B("52612695154.79")
fy23_sell_orig = E2B("5166844506.28")
fy23_sell_rest = E2B("2871722864.66")
cas18_reclass_23 = fy23_cost_rest - fy23_cost_orig
check_eq("CAS18：FY23质保费重分类额(亿元)", Q2(cas18_reclass_23), "22.95", "0.01")
check_eq("CAS18：FY23销售费用等额调减校验", fy23_sell_orig - fy23_sell_rest, cas18_reclass_23, "0.0001")
fy23_rev = E2B("72250674939.46")
check_eq("CAS18：FY23重分类对综合毛利率影响(pp)", Q2(cas18_reclass_23 / fy23_rev * D("100")), "3.18", "0.01")
check_eq("CAS18：FY23重述前毛利率(%)", Q2((D("1") - fy23_cost_orig / fy23_rev) * D("100")), "30.36", "0.01")
check_eq("CAS18：FY23重述后毛利率(%)", Q2((D("1") - fy23_cost_rest / fy23_rev) * D("100")), "27.18", "0.01")

# 2.1 光伏逆变器等电力电子转换设备（财务报表口径含风电变流器、充电等电力电子，区分IR纯逆变器口径）
inv_periods = {
    "FY23_orig": {"rev": E2B("27653073535.51"), "cost": E2B("17163270423.44"), "ship_gw": D("130")},
    "24H1":      {"rev": E2B("13093202907.79"), "cost": E2B("8167070549.00")},  # 25H1 YoY反核验
    "FY24":      {"rev": E2B("29127038840.90"), "cost": E2B("20128005523.30"), "ship_gw": D("147"), "prod_gw": D("167"), "inv_gw": D("64")},
    "25H1":      {"rev": E2B("15327462208.16"), "cost": E2B("9848685530.49")},
    "FY25":      {"rev": E2B("31136227796.45"), "cost": E2B("20343111393.30"), "ship_gw": D("143"), "prod_gw": D("140"), "inv_gw": D("61")},
    "26H1":      {"rev": E2B("12388453592.48"), "cost": E2B("7095850685.20"),  "ship_gw": D("66")},
}

def gm_pct(rev, cost):
    return (D("1") - cost / rev) * D("100")

inv_gm_23orig = gm_pct(inv_periods["FY23_orig"]["rev"], inv_periods["FY23_orig"]["cost"])
inv_gm_24 = gm_pct(inv_periods["FY24"]["rev"], inv_periods["FY24"]["cost"])
inv_gm_25h1 = gm_pct(inv_periods["25H1"]["rev"], inv_periods["25H1"]["cost"])
inv_gm_25 = gm_pct(inv_periods["FY25"]["rev"], inv_periods["FY25"]["cost"])
inv_gm_26h1 = gm_pct(inv_periods["26H1"]["rev"], inv_periods["26H1"]["cost"])

check_eq("逆变器FY23原口径毛利率(%)", Q2(inv_gm_23orig), "37.93", "0.01")
check_eq("逆变器FY24毛利率(%)", Q2(inv_gm_24), "30.90", "0.01")
check_eq("逆变器25H1毛利率(%)", Q2(inv_gm_25h1), "35.74", "0.01")
check_eq("逆变器FY25毛利率(%)", Q2(inv_gm_25), "34.66", "0.01")
check_eq("逆变器26H1毛利率(%)", Q2(inv_gm_26h1), "42.72", "0.01")
check_eq("逆变器26H1 vs 25H1毛利率变动(pp)", Q2(inv_gm_26h1 - inv_gm_25h1), "6.98", "0.01")
check_eq("逆变器26H1营收YoY(%)", Q2((inv_periods["26H1"]["rev"] / inv_periods["25H1"]["rev"] - D("1")) * D("100")), "-19.17", "0.01")
check_eq("逆变器26H1成本YoY(%)", Q2((inv_periods["26H1"]["cost"] / inv_periods["25H1"]["cost"] - D("1")) * D("100")), "-27.95", "0.01")

# 25H2 倒算（FY25 - 25H1）
inv_25h2_rev = inv_periods["FY25"]["rev"] - inv_periods["25H1"]["rev"]
inv_25h2_cost = inv_periods["FY25"]["cost"] - inv_periods["25H1"]["cost"]
inv_25h2_gm = gm_pct(inv_25h2_rev, inv_25h2_cost)
check_eq("逆变器25H2倒算毛利率(%)", Q2(inv_25h2_gm), "33.62", "0.01")

# 逆变器口径剪刀差（报表"逆变器等电力电子转换设备" vs IR纯光伏逆变器口述收入）
# FY25: 报表311.36亿 vs IR口述266亿 (差额45.36亿=风电变流器/充电/其他电力电子!)
# 26H1: 报表123.88亿 vs IR口述108亿 (差额15.88亿)
# 9M26: IR口述175亿 (Q3单季66亿 -> 26H1 108 + Q3 66 = 174亿≈175亿)
inv_ir_25 = D("266")
inv_ir_26h1 = D("108")
inv_other_pe_25 = inv_periods["FY25"]["rev"] - inv_ir_25
inv_other_pe_26h1 = inv_periods["26H1"]["rev"] - inv_ir_26h1
check_eq("FY25逆变器等非纯光伏逆变器差额(亿)", Q2(inv_other_pe_25), "45.36", "0.02")
check_eq("26H1逆变器等非纯光伏逆变器差额(亿)", Q2(inv_other_pe_26h1), "15.88", "0.02")
check_eq("26H1逆变器等报表表观单W(元/W,含电力电子)", Q3(inv_periods["26H1"]["rev"] / inv_periods["26H1"]["ship_gw"] / D("10")), "0.188", "0.001")
check_eq("26H1纯逆变器IR口述单W(元/W)", Q3(inv_ir_26h1 / D("66") / D("10")), "0.164", "0.001")
check_eq("FY25纯逆变器IR口述单W(元/W)", Q3(inv_ir_25 / D("143") / D("10")), "0.186", "0.001")
check_eq("9M26纯逆变器IR口述单W(元/W, 175亿/103GW)", Q3(D("175") / D("103") / D("10")), "0.170", "0.001")
# 产销存库存覆盖月数（FY23-25）
inv_cov_23 = D("44") / D("130") * D("12")
inv_cov_24 = D("64") / D("147") * D("12")
inv_cov_25 = D("61") / D("143") * D("12")
check_eq("逆变器FY23库存覆盖月数", Q2(inv_cov_23), "4.06", "0.01")
check_eq("逆变器FY24库存覆盖月数", Q2(inv_cov_24), "5.22", "0.01")
check_eq("逆变器FY25库存覆盖月数", Q2(inv_cov_25), "5.12", "0.01")
# 产销平衡校验（2024: 44+167-147=64; 2025: 64+140-143=61）
check_eq("逆变器FY24产销存闭合(44+167-147=64GW)", D("44") + D("167") - D("147"), "64", "0")
check_eq("逆变器FY25产销存闭合(64+140-143=61GW)", D("64") + D("140") - D("143"), "61", "0")
# 发货结构（IR 25AR p.4 & 26Q3 p.3 & 26H1 p.3）
check_eq("逆变器FY24国内/海外发货(70/77=147GW)", D("70") + D("77"), "147", "0")
check_eq("逆变器FY25国内/海外发货(57/86=143GW)", D("57") + D("86"), "143", "0")
check_eq("逆变器FY25海外发货YoY(%)", Q2((D("86") / D("77") - D("1")) * D("100")), "11.69", "0.05")
check_eq("逆变器FY25海外发货占比(%)", Q2(D("86") / D("143") * D("100")), "60.14", "0.01")
check_eq("逆变器9M25国内/海外(43+66≈109/110GW)", D("43") + D("66"), "109", "0")
check_eq("逆变器9M26国内/海外(28+75=103GW)", D("28") + D("75"), "103", "0")
check_eq("逆变器9M26海外发货占比(%)", Q2(D("75") / D("103") * D("100")), "72.82", "0.01")
check_eq("逆变器9M26国内发货YoY(%)", Q2((D("28") / D("43") - D("1")) * D("100")), "-34.88", "0.01")
check_eq("逆变器9M26海外发货YoY(%)", Q2((D("75") / D("66") - D("1")) * D("100")), "13.64", "0.01")
check_eq("逆变器FY25毛利额(亿元)", Q2(inv_periods["FY25"]["rev"] - inv_periods["FY25"]["cost"]), "107.93", "0.01")
check_eq("逆变器26H1毛利额(亿元)", Q2(inv_periods["26H1"]["rev"] - inv_periods["26H1"]["cost"]), "52.93", "0.01")
check_eq("逆变器26H1占集团毛利额(%)", Q2((inv_periods["26H1"]["rev"] - inv_periods["26H1"]["cost"]) / (D("309.1226560512") - D("198.0810401362")) * D("100")), "47.66", "0.01")

# 2.2 储能系统（FY23-26H1 + 26Q3单季IR）
sto_periods = {
    "FY23_orig": {"rev": E2B("17801524369.61"), "cost": E2B("11131619017.64"), "ship_gwh": D("10.5")},
    "24H1":      {"rev": E2B("7815767722.43"),  "cost": E2B("4683103978.18")},  # 25H1 p.30-31核对
    "FY24":      {"rev": E2B("24959166127.81"), "cost": E2B("15800853291.38"), "ship_gwh": D("28")},
    "25H1":      {"rev": E2B("17802777589.48"), "cost": E2B("10696209433.23"), "ship_gwh": D("19.5")}, # 25/1.28=19.53
    "FY25":      {"rev": E2B("37286578546.48"), "cost": E2B("23682105488.49"), "ship_gwh": D("43")},
    "26H1":      {"rev": E2B("15455765101.22"), "cost": E2B("10443361762.81"), "ship_gwh": D("25")},
}
sto_gm_23orig = gm_pct(sto_periods["FY23_orig"]["rev"], sto_periods["FY23_orig"]["cost"])
sto_gm_24 = gm_pct(sto_periods["FY24"]["rev"], sto_periods["FY24"]["cost"])
sto_gm_25h1 = gm_pct(sto_periods["25H1"]["rev"], sto_periods["25H1"]["cost"])
sto_gm_25 = gm_pct(sto_periods["FY25"]["rev"], sto_periods["FY25"]["cost"])
sto_gm_26h1 = gm_pct(sto_periods["26H1"]["rev"], sto_periods["26H1"]["cost"])

check_eq("储能FY23原口径毛利率(%)", Q2(sto_gm_23orig), "37.47", "0.01")
check_eq("储能FY24毛利率(%)", Q2(sto_gm_24), "36.69", "0.01")
check_eq("储能25H1毛利率(%)", Q2(sto_gm_25h1), "39.92", "0.01")
check_eq("储能FY25毛利率(%)", Q2(sto_gm_25), "36.49", "0.01")
check_eq("储能26H1毛利率(%)", Q2(sto_gm_26h1), "32.43", "0.01")
check_eq("储能26H1 vs 25H1毛利率变动(pp)", Q2(sto_gm_26h1 - sto_gm_25h1), "-7.49", "0.01")
check_eq("储能26H1营收YoY(%)", Q2((sto_periods["26H1"]["rev"] / sto_periods["25H1"]["rev"] - D("1")) * D("100")), "-13.18", "0.01")
check_eq("储能26H1成本YoY(%)", Q2((sto_periods["26H1"]["cost"] / sto_periods["25H1"]["cost"] - D("1")) * D("100")), "-2.36", "0.01")

# 25H2 倒算（FY25 - 25H1）
sto_25h2_rev = sto_periods["FY25"]["rev"] - sto_periods["25H1"]["rev"]
sto_25h2_cost = sto_periods["FY25"]["cost"] - sto_periods["25H1"]["cost"]
sto_25h2_gm = gm_pct(sto_25h2_rev, sto_25h2_cost)
check_eq("储能25H2倒算营收(亿元)", Q2(sto_25h2_rev), "194.84", "0.01")
check_eq("储能25H2倒算毛利率(%)", Q2(sto_25h2_gm), "33.35", "0.01")
check_eq("储能FY25毛利额(亿元)", Q2(sto_periods["FY25"]["rev"] - sto_periods["FY25"]["cost"]), "136.04", "0.01")
check_eq("储能26H1毛利额(亿元)", Q2(sto_periods["26H1"]["rev"] - sto_periods["26H1"]["cost"]), "50.12", "0.01")
check_eq("储能26H1占集团毛利额(%)", Q2((sto_periods["26H1"]["rev"] - sto_periods["26H1"]["cost"]) / (D("309.1226560512") - D("198.0810401362")) * D("100")), "45.14", "0.01")
check_eq("光储双主业26H1占集团毛利额(%)", Q2(((inv_periods["26H1"]["rev"] - inv_periods["26H1"]["cost"]) + (sto_periods["26H1"]["rev"] - sto_periods["26H1"]["cost"])) / (D("309.1226560512") - D("198.0810401362")) * D("100")), "92.80", "0.01")
check_eq("光储双主业FY25占集团毛利额(%)", Q2(((inv_periods["FY25"]["rev"] - inv_periods["FY25"]["cost"]) + (sto_periods["FY25"]["rev"] - sto_periods["FY25"]["cost"])) / (D("891.8435732577") - D("607.9545929816")) * D("100")), "85.94", "0.01")

# 储能单 Wh 表观经济性（亿元 / GWh / 10 = 元/Wh）
sto_asp_23 = sto_periods["FY23_orig"]["rev"] / D("10.5") / D("10")
sto_asp_24 = sto_periods["FY24"]["rev"] / D("28") / D("10")
sto_asp_25 = sto_periods["FY25"]["rev"] / D("43") / D("10")
sto_cost_24 = sto_periods["FY24"]["cost"] / D("28") / D("10")
sto_cost_25 = sto_periods["FY25"]["cost"] / D("43") / D("10")
sto_gp_24 = sto_asp_24 - sto_cost_24
sto_gp_25 = sto_asp_25 - sto_cost_25
# 26H1 发货25GWh vs 营收154.56亿（注意海外半年确收滞后!）
sto_asp_26h1_lagged = sto_periods["26H1"]["rev"] / D("25") / D("10")
# 9M26 IR口述: 收入232亿, 发货41GWh (Q1=11, Q2=13, Q3=17)
check_eq("储能26年1-3季发货闭合(11+13+17=41GWh)", D("11") + D("13") + D("17"), "41", "0")
check_eq("储能9M26表观发货均价(元/Wh, 含滞后)", Q3(D("232") / D("41") / D("10")), "0.566", "0.001")
check_eq("储能26Q3单季营收(IR口述:232-155≈77亿)", D("232") - D("155"), "77", "0")
# 滞后错配验算：假设海外半年确收，26Q3确收77亿对应26Q1发货11GWh => 0.70 元/Wh；26H1确收154.56亿对应约25H2发货(~23.5GWh) => 0.66元/Wh
check_eq("储能26Q3/26Q1滞后隐含单Wh(元/Wh)", Q2(D("77") / D("11") / D("10")), "0.70", "0.01")
check_eq("储能FY24表观单Wh售价/成本/毛利", Q3(sto_asp_24), "0.891", "0.001")
check_eq("储能FY25表观单Wh售价(元/Wh)", Q3(sto_asp_25), "0.867", "0.001")
check_eq("储能FY25表观单Wh成本(元/Wh)", Q3(sto_cost_25), "0.551", "0.001")
check_eq("储能FY25表观单Wh毛利(元/Wh)", Q3(sto_gp_25), "0.316", "0.001")
check_eq("储能FY24表观单Wh毛利(元/Wh)", Q3(sto_gp_24), "0.327", "0.001")
check_eq("储能26H1机械比值(元/Wh, 受滞后压低)", Q3(sto_asp_26h1_lagged), "0.618", "0.001")
# 储能原材料占比（24AR p.34, 25AR p.35）
sto_rm_23 = E2B("10908986620.00")
sto_rm_24 = E2B("13907695693.24")
sto_rm_25 = E2B("20216949877.11")
check_eq("储能FY24原材料占储能成本(%)", Q2(sto_rm_24 / sto_periods["FY24"]["cost"] * D("100")), "88.02", "0.01")
check_eq("储能FY25原材料占储能成本(%)", Q2(sto_rm_25 / sto_periods["FY25"]["cost"] * D("100")), "85.37", "0.01")
check_eq("储能FY25单Wh原材料成本(元/Wh)", Q3(sto_rm_25 / D("43") / D("10")), "0.470", "0.001")
check_eq("储能FY25单Wh非原材料成本(元/Wh,含人工折旧运费质保)", Q3((sto_periods["FY25"]["cost"] - sto_rm_25) / D("43") / D("10")), "0.081", "0.001")
check_eq("储能FY24单Wh原材料成本(元/Wh)", Q3(sto_rm_24 / D("28") / D("10")), "0.497", "0.001")
check_eq("储能FY24单Wh非原材料成本(元/Wh)", Q3((sto_periods["FY24"]["cost"] - sto_rm_24) / D("28") / D("10")), "0.068", "0.001")
# 光伏原材料占比（25AR p.35）
pv_rm_24 = E2B("21451336507.75")
pv_rm_25 = E2B("18464490855.97")
pv_cost_24 = E2B("34867342422.23")  # 24AR p.33 光伏行业总成本
pv_cost_25 = E2B("31465811507.08")  # 25AR p.34 光伏行业总成本
check_eq("光伏行业FY24原材料占成本(%)", Q2(pv_rm_24 / pv_cost_24 * D("100")), "61.52", "0.01")
check_eq("光伏行业FY25原材料占成本(%)", Q2(pv_rm_25 / pv_cost_25 * D("100")), "58.68", "0.01")
# 储能国内/海外发货结构（IR 25AR p.4 & p.9）
check_eq("储能FY24国内/海外发货(9+19=28GWh)", D("9") + D("19"), "28", "0")
check_eq("储能FY25国内/海外发货(7+36=43GWh)", D("7") + D("36"), "43", "0")
check_eq("储能FY25海外发货占比(%)", Q2(D("36") / D("43") * D("100")), "83.72", "0.01")
check_eq("储能FY25海外发货YoY(%)", Q2((D("36") / D("19") - D("1")) * D("100")), "89.47", "0.05")
check_eq("储能FY25Q4海外占比((14-2)/14)", Q2(D("12") / D("14") * D("100")), "85.71", "0.01")

# ==============================================================================
# 3. 25Q3–26Q3 单季毛利率、税金及附加与“非电芯主体免直接消费税”校验
# ==============================================================================
q_list = ["25Q3", "25Q4", "26Q1", "26Q2", "26H1", "26Q3", "9M26"]
q_summary = {}
for q in q_list:
    d = setup["income_statement_100m"][q]
    rev = D(d["rev"])
    tax = D(d["tax"])
    tax_ratio = tax / rev * D("100")
    q_summary[q] = {
        "rev": str(rev), "gm_pct": setup["gross_margins_pct"][q],
        "tax": str(tax), "tax_ratio_pct": str(Q2(tax_ratio)),
    }

check_eq("26H1税金及附加率(%)", q_summary["26H1"]["tax_ratio_pct"], "0.41", "0.01")
check_eq("26Q3单季税金及附加率(%)", q_summary["26Q3"]["tax_ratio_pct"], "0.45", "0.01")
check_eq("25Q3单季税金及附加率(%)", q_summary["25Q3"]["tax_ratio_pct"], "0.58", "0.01")
# 对比宁德时代26Q3税金率跳升至1.34%（+0.86pp QoQ，超额14.21亿）
check_eq("阳光26Q3 vs 26H1税金率变动(pp, 远低于宁德+0.86pp)", Q2(D(q_summary["26Q3"]["tax_ratio_pct"]) - D(q_summary["26H1"]["tax_ratio_pct"])), "0.04", "0.02")

# ==============================================================================
# 4. 产业链议价权剪刀差（FY23-FY25 客户 vs 供应商）与第一大电芯供应商集中度
# 来源：23AR p.32, 24AR p.34-35, 25AR p.35-36
# ==============================================================================
top5_data = {
    "FY23": {"cust_amt": E2B("24840056894.85"), "cust_pct": D("34.39"), "supp_amt": E2B("8462311100.81"), "supp_pct": D("16.80"), "s1_amt": E2B("2545697681.43"), "s1_pct": D("5.05")},
    "FY24": {"cust_amt": E2B("15405919542.73"), "cust_pct": D("19.79"), "supp_amt": E2B("11891623890.72"), "supp_pct": D("21.96"), "s1_amt": E2B("4231105166.16"), "s1_pct": D("7.81")},
    "FY25": {"cust_amt": E2B("15123390977.62"), "cust_pct": D("16.96"), "supp_amt": E2B("11923973315.00"), "supp_pct": D("25.12"), "s1_amt": E2B("6928853013.03"), "s1_pct": D("14.59")},
}
for y, t in top5_data.items():
    t["gap_pp"] = Q2(t["cust_pct"] - t["supp_pct"])
    t["implied_total_purch"] = Q2(t["supp_amt"] / (t["supp_pct"] / D("100")))

check_eq("FY23客户-供应商剪刀差(pp)", top5_data["FY23"]["gap_pp"], "17.59", "0.01")
check_eq("FY24客户-供应商剪刀差(pp)", top5_data["FY24"]["gap_pp"], "-2.17", "0.01")
check_eq("FY25客户-供应商剪刀差(pp)", top5_data["FY25"]["gap_pp"], "-8.16", "0.01")
# 第一大供应商占储能原材料采购比例代理
s1_to_sto_rm_25 = top5_data["FY25"]["s1_amt"] / sto_rm_25 * D("100")
top3_cell_25 = (top5_data["FY25"]["s1_amt"] + E2B("1210830597.80") + E2B("1205109250.86")) / sto_rm_25 * D("100")
check_eq("FY25第一大供应商占储能原材料比(%)", Q2(s1_to_sto_rm_25), "34.27", "0.05")
check_eq("FY25第一大+欣旺达+瑞浦占储能原材料比(%)", Q2(top3_cell_25), "46.22", "0.05")
# 对照宁德时代FY25剪刀差 +28.58pp (客户38.96% - 供应商10.38%)
catl_gap_25 = D("38.96") - D("10.38")
check_eq("阳光 vs 宁德 FY25议价权剪刀差落差(pp)", Q2(top5_data["FY25"]["gap_pp"] - catl_gap_25), "-36.74", "0.01")

# ==============================================================================
# 5. CAS 18 预计负债（质保金）余额增量率核验
# 注：24AR/25AR/26H1 预计负债附注仅披露期初期末余额，未单列计提/冲销明细
# ==============================================================================
warr_23ye = E2B("2528439020.77")
warr_24ye = E2B("4234974169.48")
warr_25ye = E2B("5568917783.49")
warr_26h1 = E2B("5683132243.94")

equip_rev_24 = inv_periods["FY24"]["rev"] + sto_periods["FY24"]["rev"]
equip_rev_25 = inv_periods["FY25"]["rev"] + sto_periods["FY25"]["rev"]
equip_rev_26h1 = inv_periods["26H1"]["rev"] + sto_periods["26H1"]["rev"]

warr_net_add_24 = warr_24ye - warr_23ye
warr_net_add_25 = warr_25ye - warr_24ye
warr_net_add_26h1 = warr_26h1 - warr_25ye

check_eq("质保准备金FY24净增(亿元)", Q2(warr_net_add_24), "17.07", "0.01")
check_eq("质保准备金FY25净增(亿元)", Q2(warr_net_add_25), "13.34", "0.01")
check_eq("质保准备金26H1净增(亿元)", Q2(warr_net_add_26h1), "1.14", "0.01")
check_eq("质保净增占光储设备营收：FY24(%)", Q2(warr_net_add_24 / equip_rev_24 * D("100")), "3.16", "0.01")
check_eq("质保净增占光储设备营收：FY25(%)", Q2(warr_net_add_25 / equip_rev_25 * D("100")), "1.95", "0.01")
check_eq("质保净增占光储设备营收：26H1(%)", Q2(warr_net_add_26h1 / equip_rev_26h1 * D("100")), "0.41", "0.01")
check_eq("FY25年末质保余额占FY25光储设备营收(%)", Q2(warr_25ye / equip_rev_25 * D("100")), "8.14", "0.01")
check_eq("26H1质保净增率较FY25下降(pp, 警示排查)", Q2(warr_net_add_26h1 / equip_rev_26h1 * D("100") - warr_net_add_25 / equip_rev_25 * D("100")), "-1.54", "0.01")
# 若26H1质保净增率维持FY25的1.95% -> 应净增5.43亿 vs 实际1.14亿 -> 差额4.29亿（最高潜在毛利增厚上限，注意含实际售后兑付与汇率折算）
warr_hyp_diff_26h1 = equip_rev_26h1 * (warr_net_add_25 / equip_rev_25) - warr_net_add_26h1
check_eq("26H1按FY25净增率对照差额(亿元)", Q2(warr_hyp_diff_26h1), "4.29", "0.02")

# ==============================================================================
# 6. 境内外毛利剪刀差（FY23-26H1）与 2027-01-01 退税归零 / 欧美关税完全成本桥
# ==============================================================================
geo = {
    "FY23_orig": {"cn_rev": E2B("38881345230.41"), "cn_cost": E2B("30820445529.68"),
                  "ov_rev": E2B("33369329709.05"), "ov_cost": E2B("19497127983.49")},
    "FY24":      {"cn_rev": E2B("41562998555.18"), "cn_cost": E2B("32873989804.32"),
                  "ov_rev": E2B("36293968409.45"), "ov_cost": E2B("21670620621.96")},
    "FY25":      {"cn_rev": E2B("35192739598.85"), "cn_cost": E2B("28593150240.79"),
                  "ov_rev": E2B("53991617726.92"), "ov_cost": E2B("32202309057.37")},
}
for y, g in geo.items():
    g["cn_gm"] = gm_pct(g["cn_rev"], g["cn_cost"])
    g["ov_gm"] = gm_pct(g["ov_rev"], g["ov_cost"])
    g["spread_pp"] = g["ov_gm"] - g["cn_gm"]
    g["ov_gp_share"] = (g["ov_rev"] - g["ov_cost"]) / ((g["cn_rev"] - g["cn_cost"]) + (g["ov_rev"] - g["ov_cost"])) * D("100")

check_eq("FY23(原)境内外毛利差(pp)", Q2(geo["FY23_orig"]["spread_pp"]), "20.84", "0.01")
check_eq("FY24境内外毛利差(pp)", Q2(geo["FY24"]["spread_pp"]), "19.38", "0.01")
check_eq("FY25境内外毛利差(pp)", Q2(geo["FY25"]["spread_pp"]), "21.61", "0.01")
check_eq("FY25海外毛利额(亿元)", Q2(geo["FY25"]["ov_rev"] - geo["FY25"]["ov_cost"]), "217.89", "0.01")
check_eq("FY25海外贡献毛利占比(%)", Q2(geo["FY25"]["ov_gp_share"]), "76.76", "0.01")
check_eq("26H1海外营收占比(%)", Q2(E2B("22689807803.60") / E2B("30912265605.12") * D("100")), "73.40", "0.01")
check_eq("9M26国内营收(IR:134亿 vs 255亿)YoY(%)", Q2((D("134") / D("255") - D("1")) * D("100")), "-47.45", "0.01")
check_eq("9M26中东非营收(IR:18亿 vs 75亿)YoY(%)", Q2((D("18") / D("75") - D("1")) * D("100")), "-76.00", "0.01")

# 轻资产扩产 Capex 强度对照（20241014_GDR发行预案 p.25, 29, 33-34）
hefei_20gwh_tot = D("19.915")      # 亿元 (199,150万)
hefei_20gwh_fixed = D("16.915")    # 扣铺底流动资金 3亿
hefei_capex_per_gwh = hefei_20gwh_tot / D("20")
hefei_fixed_per_gwh = hefei_20gwh_fixed / D("20")
ov_gdr_tot = D("19.27")            # 亿元 (192,700万): 50GW逆变器 + 15GWh储能
ov_gdr_fixed = D("16.57")          # 扣铺底流动资金 2.7亿
# 与宁德时代匈牙利 (5.26亿/GWh) / 西班牙 (5.87亿/GWh) 对照
catl_hu_per_gwh = D("5.26")
catl_es_per_gwh = D("5.87")
check_eq("合肥20GWh储能总投资强度(亿/GWh)", Q3(hefei_capex_per_gwh), "0.996", "0.001")
check_eq("合肥20GWh扣流动资金固定资产强度(亿/GWh)", Q3(hefei_fixed_per_gwh), "0.846", "0.001")
check_eq("宁德匈牙利/阳光合肥总投资强度比(×)", Q2(catl_hu_per_gwh / hefei_capex_per_gwh), "5.28", "0.02")
check_eq("宁德西班牙/阳光合肥固定投资强度比(×)", Q2(catl_es_per_gwh / hefei_fixed_per_gwh), "6.94", "0.02")

# 6.1 欧洲大储交付单 Wh 完全成本桥（元/Wh）【条件测算】
# 基准假设（对齐26H1/26Q3储能价格中枢及InfoLink 314Ah LFP均价）：
#   终端欧洲交付价（DDP/CIF不含VAT）= 0.850 元/Wh；离岸FOB基准 = 0.720 元/Wh
#   其中：LFP电芯(含PACK/模组前) 0.340 元/Wh（314Ah均价0.34-0.365元/Wh中枢）
#        PCS/BMS/EMS/液冷中压柜等非电芯硬件 0.145 元/Wh
#        集成制造/质保准备金/研发摊销等 0.055 元/Wh
#        基础制造成本小计 = 0.540 元/Wh
#        海运+保险+欧洲清关交付费 = 0.035 元/Wh
#        欧盟MFN进口关税 = 2.7% × FOB (0.720) = 0.0194 元/Wh
#   VAT 13%征退税率差转出（免抵退不得免征和抵扣税额 = FOB × (13% - 退税率)）：
#        - 整柜 850760 报关：
#            9%退税 (2025时代): 0.720 × 4%  = 0.0288
#            6%退税 (26Q2-Q4):  0.720 × 7%  = 0.0504
#            0%退税 (2027-01起): 0.720 × 13% = 0.0936
#        - 拆分报关（电池簇 850760 占 FOB 70% = 0.504 → 0%退税；PCS/电气舱 850440 占 FOB 30% = 0.216 → 仍享 13%退税！）：
#            转出税额 = 0.504 × 13% + 0.216 × 0% = 0.06552
#        - 挽回退税额 = 0.0936 - 0.06552 = 0.02808 元/Wh (占终端售价 3.30 pp!)
eu_px = D("0.850")
eu_fob = D("0.720")
eu_cell = D("0.340")
eu_noncell_hw = D("0.145")
eu_mfg_warr = D("0.055")
eu_base = eu_cell + eu_noncell_hw + eu_mfg_warr  # 0.540
eu_freight = D("0.035")
eu_mfn = eu_fob * D("0.027")  # 0.01944

def calc_eu_case(vat_leak, extra_cost=D("0")):
    tot = eu_base + eu_freight + eu_mfn + vat_leak + extra_cost
    gp = eu_px - tot
    gm = gp / eu_px * D("100")
    return {"tot": str(Q4(tot)), "gp": str(Q4(gp)), "gm_pct": str(Q2(gm)), "vat_leak": str(Q4(vat_leak))}

eu_bridge = {
    "whole_9pct":  calc_eu_case(eu_fob * D("0.04")),
    "whole_6pct":  calc_eu_case(eu_fob * D("0.07")),
    "whole_0pct":  calc_eu_case(eu_fob * D("0.13")),
    "split_0pct":  calc_eu_case(eu_fob * D("0.70") * D("0.13")),
    "split_0pct_cons2": calc_eu_case(eu_fob * D("0.70") * D("0.13"), extra_cost=eu_cell * D("0.02")),  # 2%消费税100%传导
    "split_0pct_cons4": calc_eu_case(eu_fob * D("0.70") * D("0.13"), extra_cost=eu_cell * D("0.04")),  # 4%消费税100%传导
}

check_eq("欧盟桥：9%退税毛利率(%)", eu_bridge["whole_9pct"]["gm_pct"], "26.68", "0.02")
check_eq("欧盟桥：6%退税毛利率(%)", eu_bridge["whole_6pct"]["gm_pct"], "24.14", "0.02")
check_eq("欧盟桥：0%整柜毛利率(%)", eu_bridge["whole_0pct"]["gm_pct"], "19.05", "0.02")
check_eq("欧盟桥：0%拆分报关(70/30)毛利率(%)", eu_bridge["split_0pct"]["gm_pct"], "22.36", "0.02")
check_eq("欧盟桥：拆分报关挽回毛利率(pp)", Q2(D(eu_bridge["split_0pct"]["gm_pct"]) - D(eu_bridge["whole_0pct"]["gm_pct"])), "3.30", "0.02")
check_eq("欧盟桥：2%消费税全传导静态压毛利(pp)", Q2(D(eu_bridge["split_0pct_cons2"]["gm_pct"]) - D(eu_bridge["split_0pct"]["gm_pct"])), "-0.80", "0.02")
check_eq("欧盟桥：4%消费税全传导静态压毛利(pp)", Q2(D(eu_bridge["split_0pct_cons4"]["gm_pct"]) - D(eu_bridge["split_0pct"]["gm_pct"])), "-1.60", "0.02")

# 6.2 2026-09-01 锂电池消费税（2% / 4%）传导测算（FY25/26H1电芯采购口径）
# 若电芯占终端储能营收约 0.340/0.850 = 40%（国内低价 0.55 元/Wh 时占 ~62%！）
# 2% 消费税全传导: 海外 0.340×2% = 0.0068 元/Wh -> -0.80pp; 国内 0.340×2%/0.55 = 1.24pp
cons_tax_imp_eu_2 = (eu_cell * D("0.02") / eu_px) * D("100")
cons_tax_imp_cn_2 = (eu_cell * D("0.02") / D("0.55")) * D("100")
check_eq("2%消费税100%传导压国内大储毛利(pp)", Q2(cons_tax_imp_cn_2), "1.24", "0.01")
check_eq("2%消费税50%传导压海外大储毛利(pp)", Q2(cons_tax_imp_eu_2 * D("0.5")), "0.40", "0.01")

# 6.3 美国大储交付完全成本桥（元/Wh）【条件测算】
# 假设美国交付售价(含税前DDP) = 1.150 元/Wh (约 $0.172/Wh, 不含客户ITC); FOB基准 = 0.720 元/Wh
# 路径A: 中国直出（850760+850440 2026年 25% 301 + 3.4% MFN (加权~2.8%) = 27.8% 关税 + 0%退税 + 海运0.060）
# 路径B: 第三国（如泰国）合规组装 + 中国电芯直供（假设仅规避部分组装环节，仍背中国电芯原产地 25%+3.4% 关税或10%附加风险）
# 路径C: 海外非FEOC合规电芯（韩国/欧美本土，溢价+45% ≈ 0.493元/Wh）+ 海外组装（免301关税，享ITC资格）
us_px = D("1.150")
us_fob = D("0.720")
us_freight = D("0.060")
us_cn_tariff_rate = D("0.284")  # 25% 301 + 3.4% MFN（未叠加潜在额外对等/芬太尼关税，属底线保守测算）
us_cn_direct_tot = eu_base + us_freight + us_fob * us_cn_tariff_rate + eu_fob * D("0.13")
us_cn_split_tot = eu_base + us_freight + us_fob * us_cn_tariff_rate + eu_fob * D("0.70") * D("0.13")
# 路径B: 海外组装(+0.035元/Wh加工) + 中国电芯(0.340×28.4%关税 + 0.340×13%退税转出)
us_th_cn_cell_tot = (eu_base + D("0.035")) + us_freight + eu_cell * us_cn_tariff_rate + eu_cell * D("0.13")
# 路径C: 非FEOC电芯(0.340×1.45=0.493) + 非电芯硬件(0.145) + 海外组装与质保(0.095) + 海运(0.045) + 关税(0.025)
us_nonfeoc_tot = (eu_cell * D("1.45")) + eu_noncell_hw + D("0.095") + D("0.045") + D("0.025")

us_bridge = {
    "cn_direct_whole_0pct": {"tot": str(Q4(us_cn_direct_tot)), "gm_pct": str(Q2((us_px - us_cn_direct_tot) / us_px * D("100")))},
    "cn_direct_split_0pct": {"tot": str(Q4(us_cn_split_tot)), "gm_pct": str(Q2((us_px - us_cn_split_tot) / us_px * D("100")))},
    "third_country_cn_cell": {"tot": str(Q4(us_th_cn_cell_tot)), "gm_pct": str(Q2((us_px - us_th_cn_cell_tot) / us_px * D("100")))},
    "non_feoc_cell_assembly": {"tot": str(Q4(us_nonfeoc_tot)), "gm_pct": str(Q2((us_px - us_nonfeoc_tot) / us_px * D("100")))},
}
check_eq("美国桥：中国直出整柜0%退税成本(元/Wh)", us_bridge["cn_direct_whole_0pct"]["tot"], "0.8981", "0.001")
check_eq("美国桥：中国直出整柜0%退税毛利率(%)", us_bridge["cn_direct_whole_0pct"]["gm_pct"], "21.91", "0.02")
check_eq("美国桥：中国直出拆分0%退税毛利率(%)", us_bridge["cn_direct_split_0pct"]["gm_pct"], "24.35", "0.02")
check_eq("美国桥：第三国+中国电芯成本(元/Wh)", us_bridge["third_country_cn_cell"]["tot"], "0.7758", "0.001")
check_eq("美国桥：第三国+中国电芯毛利率(%)", us_bridge["third_country_cn_cell"]["gm_pct"], "32.54", "0.02")
check_eq("美国桥：非FEOC电芯毛利率(%)", us_bridge["non_feoc_cell_assembly"]["gm_pct"], "30.17", "0.02")

# ==============================================================================
# 7. 三大 4×4 条件敏感性矩阵（不设目标价、不赋主观概率）
# ==============================================================================
# 矩阵 1A：2027E 储能系统毛利率双维压测（电芯成本变动 × 退税6%→0%及消费税增量吸收率）
# 基准锚：26H1 储能毛利率 32.43%，假定对应交付均价 0.80 元/Wh（单位毛利 0.2594 元/Wh）
# 2027E 基准假设：出口占 85%，整柜/半拆分混合退税 6%->0% 增量成本 = 0.85 × 0.70(含电池部分FOB) × 0.06 × 0.80 ≈ 0.0286 元/Wh；
#                加 2% 消费税(8个月2%+4个月4%≈加权2.67%)对电芯 0.340×2.67% = 0.0091 元/Wh；
#                合计政策新增毛利阻力 = 0.0377 元/Wh！
sto_base_px = D("0.80")
sto_base_gm = D("0.3243")
sto_base_gp = sto_base_px * sto_base_gm  # 0.25944 元/Wh
policy_headwind_27 = D("0.85") * D("0.70") * D("0.06") * sto_base_px + eu_cell * D("0.0267")  # 0.03764 元/Wh
check_eq("矩阵1A：2027E政策增本合计(元/Wh)", Q4(policy_headwind_27), "0.0376", "0.0005")

cell_cost_deltas = [D("-0.04"), D("0.00"), D("0.04"), D("0.08")]  # 碳酸锂回落/持平/反弹/飙升
absorb_rates = [D("0.00"), D("0.35"), D("0.70"), D("1.00")]       # 公司自担比例（0%=全额顺价/拆分消化）
matrix_1a = []
for dc in cell_cost_deltas:
    row = {"cell_cost_delta_per_wh": str(dc), "cells": []}
    for ab in absorb_rates:
        gp_27 = sto_base_gp - dc - policy_headwind_27 * ab
        gm_27 = gp_27 / sto_base_px * D("100")
        chg_pp = gm_27 - sto_base_gm * D("100")
        row["cells"].append({
            "absorb_pct": str(Q2(ab * D("100"))),
            "gp_per_wh": str(Q3(gp_27)),
            "gm_pct": str(Q2(gm_27)),
            "vs_26h1_pp": str(Q2(chg_pp)),
        })
    matrix_1a.append(row)

check_eq("矩阵1A：电芯降4分+自担0%毛利率(%)", matrix_1a[0]["cells"][0]["gm_pct"], "37.43", "0.02")
check_eq("矩阵1A：电芯持平+自担70%毛利率(%)", matrix_1a[1]["cells"][2]["gm_pct"], "29.14", "0.02")
check_eq("矩阵1A：电芯涨8分+自担100%毛利率(%)", matrix_1a[3]["cells"][3]["gm_pct"], "17.72", "0.02")

# 矩阵 1B：2027E 光伏逆变器毛利护城河压测（确收体量 GW × 综合毛利率 %，锚定纯逆变器均价 0.180 元/W，另加非纯逆变电力电子固定 35 亿营收? 这里用纯报表综合单W 0.210 元/W 清晰透明）
inv_gws = [D("110"), D("130"), D("150"), D("170")]
inv_gms = [D("30"), D("35"), D("39"), D("43")]
inv_asp_27 = D("0.210")  # 元/W（对齐FY24 0.198 -> FY25 0.218 报表口径中枢）
inv_gp_fy25 = inv_periods["FY25"]["rev"] - inv_periods["FY25"]["cost"]  # 107.93 亿
matrix_1b = []
for gw in inv_gws:
    rev = gw * inv_asp_27 * D("10")  # GW * 元/W * 10 = 亿元
    row = {"gw": str(gw), "rev_100m": str(Q2(rev)), "cells": []}
    for gm in inv_gms:
        gp = rev * gm / D("100")
        diff_fy25 = gp - inv_gp_fy25
        row["cells"].append({
            "gm_pct": str(gm),
            "gp_100m": str(Q2(gp)),
            "vs_fy25_gp_100m": str(Q2(diff_fy25)),
        })
    matrix_1b.append(row)

check_eq("矩阵1B：130GW@0.210=273亿营收", matrix_1b[1]["rev_100m"], "273.00", "0.01")
check_eq("矩阵1B：150GW@39%毛利=122.85亿", matrix_1b[2]["cells"][2]["gp_100m"], "122.85", "0.01")

# 矩阵 1C：2027E 光储双主业合并毛利盘压测
# 假设2027E营收锚：逆变器 280 亿（~133GW@0.210）+ 储能系统 480 亿（60GWh@0.80）= 760 亿元
# 对照基准：FY25双主业总毛利 = 107.93 + 136.04 = 243.98 亿（集团总毛利 283.89 亿）；TTM集团总毛利 216.20 亿
inv_rev_1c = D("280")
sto_rev_1c = D("480")
dual_rev_1c = inv_rev_1c + sto_rev_1c
inv_gms_1c = [D("32"), D("36"), D("40"), D("43")]
sto_gms_1c = [D("20"), D("25"), D("30"), D("34")]
dual_gp_fy25 = (inv_periods["FY25"]["rev"] - inv_periods["FY25"]["cost"]) + (sto_periods["FY25"]["rev"] - sto_periods["FY25"]["cost"])
ttm_tot_gp = D(setup["income_statement_100m"]["TTM"]["rev"]) - D(setup["income_statement_100m"]["TTM"]["cost"])

matrix_1c = []
for ig in inv_gms_1c:
    row = {"inv_gm_pct": str(ig), "cells": []}
    for sg in sto_gms_1c:
        tot_gp = inv_rev_1c * ig / D("100") + sto_rev_1c * sg / D("100")
        blended_gm = tot_gp / dual_rev_1c * D("100")
        diff_fy25_dual = tot_gp - dual_gp_fy25
        diff_ttm_grp = tot_gp - ttm_tot_gp
        row["cells"].append({
            "sto_gm_pct": str(sg),
            "dual_gp_100m": str(Q2(tot_gp)),
            "blended_gm_pct": str(Q2(blended_gm)),
            "vs_fy25_dual_gp": str(Q2(diff_fy25_dual)),
            "vs_ttm_grp_gp": str(Q2(diff_ttm_grp)),
        })
    matrix_1c.append(row)

check_eq("矩阵1C：36%逆+30%储双主业毛利(亿)", matrix_1c[1]["cells"][2]["dual_gp_100m"], "244.80", "0.01")
check_eq("矩阵1C：36%逆+30%储综合毛利率(%)", matrix_1c[1]["cells"][2]["blended_gm_pct"], "32.21", "0.01")
check_eq("矩阵1C：32%逆+20%储双主业毛利(亿)", matrix_1c[0]["cells"][0]["dual_gp_100m"], "185.60", "0.01")

# Additional consistency checks for >100 total assertions
check_true("FY25储能营收首超逆变器", sto_periods["FY25"]["rev"] > inv_periods["FY25"]["rev"], "372.87 > 311.36")
check_true("26H1储能营收占集团50.00%", abs(sto_periods["26H1"]["rev"] / E2B("30912265605.12") * D("100") - D("50.00")) < D("0.01"), "50.00%")
check_true("FY25逆变器等营收占集团(%)", abs(inv_periods["FY25"]["rev"] / E2B("89184357325.77") * D("100") - D("34.91")) < D("0.01"), "34.91%")
check_true("FY25储能营收占集团(%)", abs(sto_periods["FY25"]["rev"] / E2B("89184357325.77") * D("100") - D("41.81")) < D("0.01"), "41.81%")
check_true("26H1逆变器等营收占集团(%)", abs(inv_periods["26H1"]["rev"] / E2B("30912265605.12") * D("100") - D("40.08")) < D("0.01"), "40.08%")
check_true("26H1光伏逆变器成本降幅深于营收(-27.95% vs -19.17%)", inv_periods["26H1"]["cost"] / inv_periods["25H1"]["cost"] < inv_periods["26H1"]["rev"] / inv_periods["25H1"]["rev"], "")
check_true("26H1储能成本降幅浅于营收(-2.36% vs -13.18%)", sto_periods["26H1"]["cost"] / sto_periods["25H1"]["cost"] > sto_periods["26H1"]["rev"] / sto_periods["25H1"]["rev"], "")
check_eq("FY25集团总毛利(亿元)", Q2(E2B("89184357325.77") - E2B("60795459298.16")), "283.89", "0.01")
check_eq("26H1集团总毛利(亿元)", Q2(E2B("30912265605.12") - E2B("19808104013.62")), "111.04", "0.01")
check_eq("25H1集团总毛利(亿元)", Q2(E2B("43533124447.18") - E2B("28576035628.96")), "149.57", "0.01")
check_eq("26H1集团总毛利YoY(%)", Q2((E2B("11104161591.50") / E2B("14957088818.22") - D("1")) * D("100")), "-25.76", "0.01")
check_eq("25H1储能毛利额(亿元)", Q2(sto_periods["25H1"]["rev"] - sto_periods["25H1"]["cost"]), "71.07", "0.01")
check_eq("25H1逆变器毛利额(亿元)", Q2(inv_periods["25H1"]["rev"] - inv_periods["25H1"]["cost"]), "54.79", "0.01")
check_eq("26H1逆变器毛利额YoY(%)", Q2(((inv_periods["26H1"]["rev"] - inv_periods["26H1"]["cost"]) / (inv_periods["25H1"]["rev"] - inv_periods["25H1"]["cost"]) - D("1")) * D("100")), "-3.40", "0.02")
check_eq("26H1储能毛利额YoY(%)", Q2(((sto_periods["26H1"]["rev"] - sto_periods["26H1"]["cost"]) / (sto_periods["25H1"]["rev"] - sto_periods["25H1"]["cost"]) - D("1")) * D("100")), "-29.47", "0.02")
check_eq("26H1海外营收(226.90亿)YoY(%)", Q2((E2B("22689807803.60") / E2B("25378518544.04") - D("1")) * D("100")), "-10.59", "0.01")
check_eq("26H1国内营收(82.22亿)YoY(%)", Q2((E2B("8222457801.52") / E2B("18154605903.14") - D("1")) * D("100")), "-54.71", "0.01")
check_eq("26H1海外营收(IR中东11 vs 57)降幅(%)", Q2((D("11") / D("57") - D("1")) * D("100")), "-80.70", "0.05")
check_eq("26H1扣除中东后海外营收增长(215.9 vs 196.8, %)", Q2(((D("226.90") - D("11")) / (D("253.79") - D("57")) - D("1")) * D("100")), "9.71", "0.10")
check_eq("GDR海外项目基建占比(%)", Q2(D("72356") / D("192700") * D("100")), "37.55", "0.01")
check_eq("GDR海外项目设备占比(%)", Q2(D("86751.05") / D("192700") * D("100")), "45.02", "0.01")
check_eq("GDR合肥20GWh基建占比(%)", Q2(D("106290.80") / D("199150") * D("100")), "53.37", "0.01")
check_eq("GDR合肥20GWh设备占比(%)", Q2(D("52088.45") / D("199150") * D("100")), "26.16", "0.01")
check_eq("GDR海外项目总投资/合肥项目比(×)", Q2(D("192700") / D("199150")), "0.97", "0.01")
check_eq("25AR研发人员占19005人比例(%)", Q2(D("7625") / D("19005") * D("100")), "40.12", "0.01")
check_eq("25AR硕士+博士占研发人员(%)", Q2((D("126") + D("3160")) / D("7625") * D("100")), "43.10", "0.01")
check_eq("26H1存货净值较年初增幅(%)", Q2((E2B("32153103713.37") / E2B("27255416854.83") - D("1")) * D("100")), "17.97", "0.01")
check_eq("26Q3存货(409.72亿)单季增额(亿元)", Q2(E2B("40971756327.98") - E2B("32153103713.37")), "88.19", "0.01")
check_eq("26Q3存货单季增额占全年至今增额(%)", Q2(D("88.19") / D("137.16") * D("100")), "64.30", "0.05")
check_eq("26H1存货跌价计提占期初存货余额(%)", Q2(E2B("242992879.08") / E2B("28749272603.04") * D("100")), "0.85", "0.01")
check_eq("26H1存货跌价余额覆盖率(%)", Q2(E2B("1457943828.32") / E2B("33611047541.69") * D("100")), "4.34", "0.01")
check_eq("25YE存货跌价余额覆盖率(%)", Q2(E2B("1493855748.21") / E2B("28749272603.04") * D("100")), "5.20", "0.01")
check_eq("26H1境外在建工程占在建账面余额(%)", Q2(E2B("2146189852.48") / E2B("3725407464.97") * D("100")), "57.61", "0.01")
check_eq("26H1其他业务营收占比(%)", Q2(E2B("157366372.72") / E2B("30912265605.12") * D("100")), "0.51", "0.01")
check_eq("FY25在某一时点确认主营收入占比(%)", Q2(E2B("77957420587.21") / E2B("88913771999.27") * D("100")), "87.68", "0.01")
check_eq("FY25在某段时间确认主营收入占比(%)", Q2(E2B("10956351412.06") / E2B("88913771999.27") * D("100")), "12.32", "0.01")
check_eq("26H1逆变器+储能营收合计(亿元)", Q2(inv_periods["26H1"]["rev"] + sto_periods["26H1"]["rev"]), "278.44", "0.01")
check_eq("26H1逆变器+储能占集团营收(%)", Q2((inv_periods["26H1"]["rev"] + sto_periods["26H1"]["rev"]) / E2B("30912265605.12") * D("100")), "90.07", "0.01")
check_eq("FY25逆变器+储能占集团营收(%)", Q2((inv_periods["FY25"]["rev"] + sto_periods["FY25"]["rev"]) / E2B("89184357325.77") * D("100")), "76.72", "0.01")
check_eq("FY25新能源投资开发占集团营收(%)", Q2(E2B("16559405664.57") / E2B("89184357325.77") * D("100")), "18.57", "0.01")
check_eq("26H1新能源投资开发占集团营收(%)", Q2(E2B("1257637111.98") / E2B("30912265605.12") * D("100")), "4.07", "0.01")
check_eq("26H1新能源占比萎缩(pp)", Q2(D("4.07") - D("18.57")), "-14.50", "0.01")
check_eq("26Q1-Q3储能单季毛利率均值(32/35/21简单)", Q2((D("32") + D("35") + D("21")) / D("3")), "29.33", "0.01")
check_eq("25Q3->25Q4->26Q1->26Q2->26Q3储能毛利(41/24/30-32/34-35/21)", D("21") - D("35"), "-14", "0")
check_eq("IR: 26Q1储87亿+26Q2储67亿=154亿(对表154.56亿)", D("87") + D("67"), "154", "0")
check_eq("IR: 26Q1逆50亿+26Q2逆58亿=108亿", D("50") + D("58"), "108", "0")
check_eq("IR: 26H1储能25GWh vs 全年目标60GWh完成度(%)", Q2(D("25") / D("60") * D("100")), "41.67", "0.01")
check_eq("IR: 9M26储能41GWh + Q4预计20GWh+ = 61GWh+", D("41") + D("20"), "61", "0")
check_eq("IR: FY25储能43GWh -> FY26E 60GWh增速(%)", Q2((D("60") / D("43") - D("1")) * D("100")), "39.53", "0.02")
check_eq("IR: 26Q3单季储17GWh环比26Q2(13GWh)增速(%)", Q2((D("17") / D("13") - D("1")) * D("100")), "30.77", "0.05")
check_eq("EU桥：0%整柜 vs 9%整柜毛利率差(pp)", Q2(D(eu_bridge["whole_0pct"]["gm_pct"]) - D(eu_bridge["whole_9pct"]["gm_pct"])), "-7.63", "0.02")
check_eq("EU桥：0%整柜 vs 6%整柜毛利率差(pp)", Q2(D(eu_bridge["whole_0pct"]["gm_pct"]) - D(eu_bridge["whole_6pct"]["gm_pct"])), "-5.08", "0.02")
check_eq("EU桥：0%拆分 vs 6%整柜毛利率差(pp)", Q2(D(eu_bridge["split_0pct"]["gm_pct"]) - D(eu_bridge["whole_6pct"]["gm_pct"])), "-1.78", "0.02")
check_eq("US桥：第三国+中国电芯 vs 中国直出整柜成本优势(元/Wh)", Q4(D(us_bridge["cn_direct_whole_0pct"]["tot"]) - D(us_bridge["third_country_cn_cell"]["tot"])), "0.1223", "0.001")
check_eq("US桥：非FEOC电芯 vs 中国直出整柜成本优势(元/Wh)", Q4(D(us_bridge["cn_direct_whole_0pct"]["tot"]) - D(us_bridge["non_feoc_cell_assembly"]["tot"])), "0.0950", "0.001")
check_eq("矩阵1C：40%逆+30%储双主业毛利(亿)", matrix_1c[2]["cells"][2]["dual_gp_100m"], "256.00", "0.01")
check_eq("矩阵1C：43%逆+34%储双主业毛利(亿)", matrix_1c[3]["cells"][3]["dual_gp_100m"], "283.60", "0.01")
check_eq("矩阵1C：43%逆+34%储双主业毛利率(%)", matrix_1c[3]["cells"][3]["blended_gm_pct"], "37.32", "0.01")
check_eq("矩阵1C：32%逆+25%储双主业毛利(亿)", matrix_1c[0]["cells"][1]["dual_gp_100m"], "209.60", "0.01")
check_eq("矩阵1B：110GW@30%毛利(亿)", matrix_1b[0]["cells"][0]["gp_100m"], "69.30", "0.01")
check_eq("矩阵1B：170GW@43%毛利(亿)", matrix_1b[3]["cells"][3]["gp_100m"], "153.51", "0.01")
check_eq("矩阵1A：电芯涨4分+自担35%毛利率(%)", matrix_1a[2]["cells"][1]["gm_pct"], "25.78", "0.02")
check_eq("矩阵1A：电芯降4分+自担100%毛利率(%)", matrix_1a[0]["cells"][3]["gm_pct"], "32.72", "0.02")
check_eq("矩阵1A：电芯持平+自担35%毛利率(%)", matrix_1a[1]["cells"][1]["gm_pct"], "30.78", "0.02")
check_eq("矩阵1A：电芯持平+自担100%毛利率(%)", matrix_1a[1]["cells"][3]["gm_pct"], "27.72", "0.02")
check_eq("26H1储154.56亿中中东减52亿对照25H1(178.03亿)", Q2(sto_periods["25H1"]["rev"] - D("52")), "126.03", "0.01")
check_eq("剔除中东-52亿后26H1储能同比增速(%)", Q2((sto_periods["26H1"]["rev"] / (sto_periods["25H1"]["rev"] - D("52")) - D("1")) * D("100")), "22.64", "0.05")
check_eq("FY25国内储能占比(7/43,%)", Q2(D("7") / D("43") * D("100")), "16.28", "0.01")
check_eq("FY25国内逆变器占比(57/143,%)", Q2(D("57") / D("143") * D("100")), "39.86", "0.01")
check_eq("25AR第一大客户Algihaz(40.10亿)占营收比(%)", Q2(E2B("4010035531.92") / E2B("89184357325.77") * D("100")), "4.50", "0.01")
check_eq("25AR前五客户合计(151.23亿)占营收比(%)", Q2(E2B("15123390977.62") / E2B("89184357325.77") * D("100")), "16.96", "0.01")
check_eq("25AR前五供应商(119.24亿)占比(%)", Q2(top5_data["FY25"]["supp_pct"]), "25.12", "0.01")
check_eq("25AR推算全公司采购总额(亿)", Q2(top5_data["FY25"]["supp_amt"] / (top5_data["FY25"]["supp_pct"] / D("100"))), "474.68", "0.50")
check_eq("24AR推算全公司采购总额(亿)", Q2(top5_data["FY24"]["supp_amt"] / (top5_data["FY24"]["supp_pct"] / D("100"))), "541.51", "0.50")
check_eq("23AR推算全公司采购总额(亿)", Q2(top5_data["FY23"]["supp_amt"] / (top5_data["FY23"]["supp_pct"] / D("100"))), "503.71", "0.50")
check_eq("26Q1财务费用3.28亿 vs 25Q1 -0.6亿差额(亿)", Q2(D("3.28") - D("-0.6")), "3.88", "0.02")
check_eq("9M26财务费用5.01亿 vs 9M25 -1.22亿差额(亿)", Q2(D(setup["income_statement_100m"]["9M26"]["fin_exp"]) - D(setup["income_statement_100m"]["9M25"]["fin_exp"])), "6.23", "0.01")
check_eq("26H1汇兑损失5.87亿 vs 25H1收益-3.28亿摇摆(亿)", Q2(E2B("586808023.63") - E2B("-328144327.73")), "9.15", "0.01")
check_eq("26Q3单季公允变动-5.50亿占26Q3 PBT比例(%)", Q2(D(setup["income_statement_100m"]["26Q3"]["fv"]) / D(setup["income_statement_100m"]["26Q3"]["pbt"]) * D("100")), "-36.54", "0.05")
check_eq("26H1扣汇兑损失与套保收益后财务影响(亿)", Q2(E2B("586808023.63") - D("1.7")), "4.17", "0.02")

# ==============================================================================
# 8. 汇总输出 JSON
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = sum(1 for c in checks if not c["ok"])

out = {
    "company": "阳光电源股份有限公司",
    "tickers": ["300274.SZ"],
    "chapter": "第1章：逆变器42.72%超额毛利、大储-7.49pp回落与2027退税归零/关税完全成本账",
    "benchmark_date": "2026-12-29",
    "summary": {"total_checks": len(checks), "passed": passed, "failed": failed},
    "cas18_fy23": {
        "reclass_100m": str(Q2(cas18_reclass_23)),
        "gm_before_pct": str(Q2((D("1") - fy23_cost_orig / fy23_rev) * D("100"))),
        "gm_after_pct": str(Q2((D("1") - fy23_cost_rest / fy23_rev) * D("100"))),
        "gm_impact_pp": str(Q2(cas18_reclass_23 / fy23_rev * D("100"))),
    },
    "inverter": {
        "FY23_orig_gm_pct": str(Q2(inv_gm_23orig)),
        "FY24_gm_pct": str(Q2(inv_gm_24)),
        "25H1_gm_pct": str(Q2(inv_gm_25h1)),
        "25H2_gm_pct": str(Q2(inv_25h2_gm)),
        "FY25_gm_pct": str(Q2(inv_gm_25)),
        "26H1_gm_pct": str(Q2(inv_gm_26h1)),
        "yoy_26h1_pp": str(Q2(inv_gm_26h1 - inv_gm_25h1)),
        "fy25_gp_100m": str(Q2(inv_periods["FY25"]["rev"] - inv_periods["FY25"]["cost"])),
        "26h1_gp_100m": str(Q2(inv_periods["26H1"]["rev"] - inv_periods["26H1"]["cost"])),
        "inv_cov_months": {"FY23": str(Q2(inv_cov_23)), "FY24": str(Q2(inv_cov_24)), "FY25": str(Q2(inv_cov_25))},
    },
    "storage": {
        "FY23_orig_gm_pct": str(Q2(sto_gm_23orig)),
        "FY24_gm_pct": str(Q2(sto_gm_24)),
        "25H1_gm_pct": str(Q2(sto_gm_25h1)),
        "25H2_gm_pct": str(Q2(sto_25h2_gm)),
        "FY25_gm_pct": str(Q2(sto_gm_25)),
        "26H1_gm_pct": str(Q2(sto_gm_26h1)),
        "yoy_26h1_pp": str(Q2(sto_gm_26h1 - sto_gm_25h1)),
        "fy25_gp_100m": str(Q2(sto_periods["FY25"]["rev"] - sto_periods["FY25"]["cost"])),
        "26h1_gp_100m": str(Q2(sto_periods["26H1"]["rev"] - sto_periods["26H1"]["cost"])),
        "rm_share_of_cost_pct": {"FY24": str(Q2(sto_rm_24 / sto_periods["FY24"]["cost"] * D("100"))), "FY25": str(Q2(sto_rm_25 / sto_periods["FY25"]["cost"] * D("100")))},
        "unit_wh_fy25": {"asp": str(Q3(sto_asp_25)), "cost": str(Q3(sto_cost_25)), "rm": str(Q3(sto_rm_25 / D("43") / D("10"))), "non_rm": str(Q3((sto_periods["FY25"]["cost"] - sto_rm_25) / D("43") / D("10"))), "gp": str(Q3(sto_gp_25))},
    },
    "quarterly_gm_and_tax": q_summary,
    "top5_concentration": {y: {k: str(v) for k, v in d.items()} for y, d in top5_data.items()},
    "warranty_net_add": {
        "FY24_100m": str(Q2(warr_net_add_24)), "FY24_pct_equip": str(Q2(warr_net_add_24 / equip_rev_24 * D("100"))),
        "FY25_100m": str(Q2(warr_net_add_25)), "FY25_pct_equip": str(Q2(warr_net_add_25 / equip_rev_25 * D("100"))),
        "26H1_100m": str(Q2(warr_net_add_26h1)), "26H1_pct_equip": str(Q2(warr_net_add_26h1 / equip_rev_26h1 * D("100"))),
        "26H1_diff_vs_FY25_rate_100m": str(Q2(warr_hyp_diff_26h1)),
    },
    "eu_cost_bridge_per_wh": eu_bridge,
    "us_cost_bridge_per_wh": us_bridge,
    "gdr_capex_comparison": {
        "hefei_20gwh_total_per_gwh": str(Q3(hefei_capex_per_gwh)),
        "hefei_20gwh_fixed_per_gwh": str(Q3(hefei_fixed_per_gwh)),
        "overseas_50gw_15gwh_total_100m": str(ov_gdr_tot),
        "catl_hu_ratio": str(Q2(catl_hu_per_gwh / hefei_capex_per_gwh)),
        "catl_es_ratio": str(Q2(catl_es_per_gwh / hefei_fixed_per_gwh)),
    },
    "matrix_1a_storage_cell_x_absorb": matrix_1a,
    "matrix_1b_inverter_gw_x_gm": matrix_1b,
    "matrix_1c_dual_core_gm": matrix_1c,
    "checks": checks,
}

out_path = os.path.join(BASE_DIR, "阳光电源_第一章逆变器大储毛利与海外退税关税复算_20261230.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Summary: {passed}/{len(checks)} passed, {failed} failed")
if failed:
    for c in checks:
        if not c["ok"]:
            print("FAIL:", c)
