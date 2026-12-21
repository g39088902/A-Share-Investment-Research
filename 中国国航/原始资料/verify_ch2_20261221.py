#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中国国航（601111.SH / 00753.HK）第二章复算脚本（28位 Decimal 精度）
主题：单位成本曲线（CASK / 非油 CASK）、燃油附加费传导与非对称盈利模型
估值截面锚：沿用立项冻结 2026-12-18 收盘 + 同日 SAFE 官方人民币汇率中间价
输出：中国国航_第二章单位成本与油汇盈利模型复算_20261221.json
"""
from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
R = lambda x, nd=2: str(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))
RF = lambda x, nd=2: float(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))

K2Y = D("100000")  # 千元 -> 亿元
M2Y = D("100")     # 百万元 -> 亿元

checks: list[dict] = []


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.01"), unit: str = ""):
    diff = abs(actual - expected)
    ok = diff <= tol
    checks.append({
        "name": name,
        "actual": str(actual),
        "expected": str(expected),
        "diff": str(diff),
        "tol": str(tol),
        "unit": unit,
        "passed": ok,
    })
    if not ok:
        print(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff} > tol={tol}")


# ============================================================
# 0. 立项截面锚（2026-12-18 收盘，沿用 verify_setup_20261221.py）
# ============================================================
VALUATION_DATE = "2026-12-18"
USD_CNY = D("6.7060")
HKD_CNY = D("0.85591")
PRICE_A = D("6.300")
PRICE_H_HKD = D("3.625")
PRICE_H_RMB = PRICE_H_HKD * HKD_CNY
SHARES_TOTAL = D("20492561030")
MCAP_FULL_A = SHARES_TOTAL * PRICE_A / D("100000000")       # 1,291.03 亿
MCAP_FULL_H = SHARES_TOTAL * PRICE_H_RMB / D("100000000")   # 635.82 亿
check("全A总市值", MCAP_FULL_A, D("1291.03"), D("0.01"), "亿元")
check("全H折算总市值", MCAP_FULL_H, D("635.82"), D("0.01"), "亿元")

# 立项 TTM 基准（26Q3）
TTM_PBT = D("-59.98")
TTM_NP_PARENT = D("-56.56")
TTM_FUEL_26H1_ANN = D("32766300") / K2Y * D("2")  # 655.326 亿元
check("26H1年化航油成本", TTM_FUEL_26H1_ANN, D("655.33"), D("0.01"), "亿元")

# ============================================================
# 模块 A｜FY21–26H1 CAS 营业成本 8 项构成 + 期间费用 + CASK 曲线
#          + FY24 15.6357 亿元重分类 + CAS <-> IFRS 经营费用桥接
#          单位：千元（金额）、百万（ASK/ATK/飞行公里）、千（轮挡小时）
# ============================================================
# 注：2023-03-20 山航并表断点；2025年报 p.18 将 FY24 其他主营业务成本中 1,563,573 千元重分类至折旧
cas_costs = {
    "FY21": {
        "fuel": D("20703780"), "landing": D("9667650"), "depr": D("19403358"),
        "mro": D("6910741"), "staff": D("18967241"), "catering": D("1650028"),
        "other_main": D("7178620"),   # 含民航发展基金 813,986 + 其他主营 6,364,634 (2021AR p.19)
        "other_biz": D("1362177"), "total": D("85843595"),
        "selling": D("4451687"), "admin": D("4498803"), "rd": D("152566"),
        "finance": D("4127075"), "caac_fund": D("813986"),
        "ask": D("152444.53"), "atk": D("24490.45"), "rpk": D("104625.58"),
        "pax_rev": D("58316695"), "total_rev": D("74531670"),
        "pax_num_k": D("69045.17"), "pax_dom_rpk": D("101494.42"), "pax_dom_num_k": D("67995.09"),
        "block_hours_k": D("1590.15"), "flight_km_m": D("994.20"), "departures": D("572264"),
        "util_h": D("6.28"), "avg_age": D("8.23"), "fleet_end": D("746"),
        "rep_cask": D("0.5631"), "rep_catk": D("3.5052"), "rep_yield": D("0.5574"),
        "fuel_sens_5pct_yi": D("10.35"), "fx_sens_1pct_usd_k": D("316775"), "ir_sens_50bp_k": D("-222196"),
    },
    "FY22": {
        "fuel": D("22762814"), "landing": D("6499775"), "depr": D("19280357"),
        "mro": D("5640163"), "staff": D("19613786"), "catering": D("872189"),
        "other_main": D("6801344"), "other_biz": D("1341837"), "total": D("82812265"),
        "selling": D("3530000"), "admin": D("4799000"), "rd": None,  # 2022AR p.18 文字口径 35.30/47.99 亿
        "finance": None, "caac_fund": None,
        "ask": D("96212.39"), "atk": D("16990.72"), "rpk": D("60354.57"),
        "pax_rev": D("38296190"), "total_rev": D("52897584"),
        "pax_num_k": D("38605.77"), "pax_dom_rpk": D("57554.46"), "pax_dom_num_k": D("37809.82"),
        "block_hours_k": D("1031.79"), "flight_km_m": D("664.31"), "departures": D("363886"),
        "util_h": D("3.95"), "avg_age": D("8.59"), "fleet_end": D("762"),
        "rep_cask": D("0.8607"), "rep_catk": D("4.8740"), "rep_yield": D("0.6345"),
        "fuel_sens_5pct_yi": D("11.38"), "fx_sens_1pct_usd_k": D("274000"), "ir_sens_50bp_k": None,
    },
    "FY23": {
        "fuel": D("46725219"), "landing": D("15554795"), "depr": D("24531097"),
        "mro": D("9921853"), "staff": D("23413609"), "catering": D("3002720"),
        "other_main": D("9790954"), "other_biz": D("1074435"), "total": D("134014682"),
        "selling": D("5333114"), "admin": D("5082610"), "rd": D("373482"),
        "finance": D("7452923"), "caac_fund": None,
        "ask": D("292513.16"), "atk": D("36002.19"), "rpk": D("214172.87"),
        "pax_rev": D("130516558"), "total_rev": D("141100234"),
        "pax_num_k": D("125454.54"), "pax_dom_rpk": D("176788.86"), "pax_dom_num_k": D("115547.16"),
        "block_hours_k": D("2529.46"), "flight_km_m": D("1565.96"), "departures": D("902517"),
        "util_h": D("8.14"), "avg_age": D("9.36"), "fleet_end": D("905"),
        "rep_cask": D("0.4581"), "rep_catk": D("3.7224"), "rep_yield": D("0.6094"),
        "fuel_sens_5pct_yi": None, "fx_sens_1pct_usd_k": D("229032"), "ir_sens_50bp_k": D("-288306"),
    },
    "FY24_orig": {
        "fuel": D("53720436"), "landing": D("20915459"), "depr": D("26403292"),
        "mro": D("12848288"), "staff": D("27788824"), "catering": D("4165874"),
        "other_main": D("10704591"), "other_biz": D("1642168"), "total": D("158188932"),
        "selling": D("6937054"), "admin": D("5485391"), "rd": D("432098"),
        "finance": D("6766999"), "caac_fund": None,
        "ask": D("356103.62"), "atk": D("44726.10"), "rpk": D("284349.95"),
        "pax_rev": D("151788672"), "total_rev": D("166698880"),
        "pax_num_k": D("155315.51"), "pax_dom_rpk": D("203880.63"), "pax_dom_num_k": D("134256.06"),
        "block_hours_k": D("2950.89"), "flight_km_m": D("1856.98"), "departures": D("1024492"),
        "util_h": D("8.90"), "avg_age": D("9.90"), "fleet_end": D("930"),
        "rep_cask": D("0.4442"), "rep_catk": D("3.5368"), "rep_yield": D("0.5338"),
        "fuel_sens_5pct_yi": D("26.86"), "fx_sens_1pct_usd_k": D("177552"), "ir_sens_50bp_k": D("-336116"),
    },
    "FY24_restated": {  # 2025年报 p.18 重分类后可比列
        "fuel": D("53720436"), "landing": D("20915459"), "depr": D("27966865"),
        "mro": D("12848288"), "staff": D("27788824"), "catering": D("4165874"),
        "other_main": D("9141018"), "other_biz": D("1642168"), "total": D("158188932"),
        "selling": D("6937054"), "admin": D("5485391"), "rd": D("432098"),
        "finance": D("6766999"), "caac_fund": None,
        "ask": D("356103.62"), "atk": D("44726.10"), "rpk": D("284349.95"),
        "pax_rev": D("151788672"), "total_rev": D("166698880"),
        "pax_num_k": D("155315.51"), "pax_dom_rpk": D("203880.63"), "pax_dom_num_k": D("134256.06"),
        "block_hours_k": D("2950.89"), "flight_km_m": D("1856.98"), "departures": D("1024492"),
        "util_h": D("8.90"), "avg_age": D("9.90"), "fleet_end": D("930"),
        "rep_cask": D("0.4442"), "rep_catk": D("3.5368"), "rep_yield": D("0.5338"),
        "fuel_sens_5pct_yi": D("26.86"), "fx_sens_1pct_usd_k": D("177552"), "ir_sens_50bp_k": D("-336116"),
    },
    "FY25": {
        "fuel": D("50041444"), "landing": D("21967914"), "depr": D("29649818"),
        "mro": D("14813651"), "staff": D("30402218"), "catering": D("4505386"),
        "other_main": D("9612292"), "other_biz": D("1654557"), "total": D("162647280"),
        "selling": D("7188655"), "admin": D("5559792"), "rd": D("470779"),
        "finance": D("4853956"), "caac_fund": None,
        "ask": D("367641.22"), "atk": D("46060.88"), "rpk": D("301015.56"),
        "pax_rev": D("154855779"), "total_rev": D("171484646"),
        "pax_num_k": D("160596.53"), "pax_dom_rpk": D("209605.32"), "pax_dom_num_k": D("136880.24"),
        "block_hours_k": D("3013.26"), "flight_km_m": D("1909.34"), "departures": D("1037949"),
        "util_h": D("8.89"), "avg_age": D("10.36"), "fleet_end": D("964"),
        "rep_cask": D("0.4424"), "rep_catk": D("3.5311"), "rep_yield": D("0.5144"),
        "fuel_sens_5pct_yi": D("25.02"), "fx_sens_1pct_usd_k": D("139903"), "ir_sens_50bp_k": D("-374750"),
    },
    "24H1": {
        "fuel": D("27132269"), "landing": D("9963482"), "depr": D("13556368"),
        "mro": D("6862447"), "staff": D("13879629"), "catering": D("1973435"),
        "other_main": D("3400617"), "other_biz": D("701322"), "total": D("77469569"),
        "selling": D("3354534"), "admin": D("2552949"), "rd": D("200398"),
        "finance": D("3442740"), "caac_fund": None,
        "ask": D("171790.89"), "atk": None, "rpk": None,
        "pax_rev": D("73137116"), "total_rev": D("79520332"),
        "pax_num_k": None, "pax_dom_rpk": None, "pax_dom_num_k": None,
        "block_hours_k": D("1438.31"), "flight_km_m": D("896.88"), "departures": D("498613"),
        "util_h": D("8.79"), "avg_age": None, "fleet_end": None,
        "rep_cask": D("0.4510"), "rep_catk": D("3.5854"), "rep_yield": D("0.5369"),
        "fuel_sens_5pct_yi": None, "fx_sens_1pct_usd_k": None, "ir_sens_50bp_k": None,
    },
    "25H1": {
        "fuel": D("24327485"), "landing": D("10613810"), "depr": D("14350308"),
        "mro": D("7292075"), "staff": D("14640619"), "catering": D("2104979"),
        "other_main": D("4256636"), "other_biz": D("763362"), "total": D("78349274"),
        "selling": D("3530958"), "admin": D("2611667"), "rd": D("190555"),
        "finance": D("2507203"), "caac_fund": None,
        "ask": D("177576.14"), "atk": D("22428.25"), "rpk": D("143336.58"),
        "pax_rev": D("73196376"), "total_rev": D("80757434"),
        "pax_num_k": D("77114.33"), "pax_dom_rpk": D("100349.17"), "pax_dom_num_k": D("65835.77"),
        "block_hours_k": D("1465.36"), "flight_km_m": D("922.72"), "departures": D("504285"),
        "util_h": D("8.76"), "avg_age": None, "fleet_end": None,
        "rep_cask": D("0.4412"), "rep_catk": D("3.4933"), "rep_yield": D("0.5107"),
        "fuel_sens_5pct_yi": D("12.16"), "fx_sens_1pct_usd_k": D("133000"), "ir_sens_50bp_k": None,
    },
    "26H1": {
        "fuel": D("32766300"), "landing": D("10522014"), "depr": D("15554797"),
        "mro": D("7907645"), "staff": D("14829985"), "catering": D("2107399"),
        "other_main": D("4498471"), "other_biz": D("699308"), "total": D("88885919"),
        "selling": D("3440980"), "admin": D("2622615"), "rd": D("229906"),
        "finance": D("1722434"), "caac_fund": None,
        "ask": D("180676.14"), "atk": D("22674.46"), "rpk": D("153109.27"),
        "pax_rev": D("80329932"), "total_rev": D("89267620"),
        "pax_num_k": D("79698.35"), "pax_dom_rpk": D("104372.59"), "pax_dom_num_k": D("67599.78"),
        "block_hours_k": D("1469.66"), "flight_km_m": D("934.55"), "departures": D("503561"),
        "util_h": D("8.59"), "avg_age": D("10.60"), "fleet_end": D("972"),
        "rep_cask": D("0.4920"), "rep_catk": D("3.9201"), "rep_yield": D("0.5247"),
        "fuel_sens_5pct_yi": D("16.38"), "fx_sens_1pct_usd_k": D("150692"), "ir_sens_50bp_k": D("-362002"),
    },
}

# Verify FY24 reclassification
fy24_reclass_depr_diff = cas_costs["FY24_restated"]["depr"] - cas_costs["FY24_orig"]["depr"]
fy24_reclass_other_diff = cas_costs["FY24_restated"]["other_main"] - cas_costs["FY24_orig"]["other_main"]
check("FY24重分类折旧增加", fy24_reclass_depr_diff, D("1563573"), D("0"), "千元")
check("FY24重分类其他主营减少对冲", fy24_reclass_depr_diff + fy24_reclass_other_diff, D("0"), D("0"), "千元")

cask_series = {}
cost_items = ["fuel", "landing", "depr", "mro", "staff", "catering", "other_main", "other_biz"]
for p, m in cas_costs.items():
    s = sum(m[k] for k in cost_items)
    check(f"{p}_CAS营业成本8项闭合", s, m["total"], D("1"), "千元")
    # CASK = 千元 / (百万座公里 * 1000) = 元/座公里
    ask_1000 = m["ask"] * D("1000")
    item_cask = {k: m[k] / ask_1000 for k in cost_items}
    calc_cask = m["total"] / ask_1000
    check(f"{p}_分项CASK加总=总CASK", sum(item_cask.values()), calc_cask, D("0.00001"), "元/ASK")
    check(f"{p}_总CASK对账官方披露", calc_cask, m["rep_cask"], D("0.0002"), "元/ASK")
    non_fuel_total = m["total"] - m["fuel"]
    non_fuel_cask = non_fuel_total / ask_1000
    fuel_cask = m["fuel"] / ask_1000
    sga_cask = (m["selling"] + m["admin"] + (m["rd"] or D("0"))) / ask_1000 if m["selling"] is not None else None
    all_in_cask = calc_cask + sga_cask if sga_cask is not None else None
    all_in_non_fuel_cask = non_fuel_cask + sga_cask if sga_cask is not None else None
    catk = m["total"] / (m["atk"] * D("1000")) if m["atk"] is not None else None
    if catk is not None:
        check(f"{p}_总CATK对账官方披露", catk, m["rep_catk"], D("0.0005"), "元/ATK")
    if m["fuel_sens_5pct_yi"] is not None:
        check(f"{p}_航油5%敏感性=0.05×航油成本", m["fuel"] / K2Y * D("0.05"), m["fuel_sens_5pct_yi"], D("0.01"), "亿元")
    rask = m["pax_rev"] / ask_1000
    mro_per_bh = m["mro"] / m["block_hours_k"]  # 千元 / 千小时 = 元/轮挡小时
    mro_per_dep = m["mro"] * D("1000") / m["departures"]  # 元/起降
    cask_series[p] = {
        "total_yi": RF(m["total"] / K2Y, 2),
        "fuel_yi": RF(m["fuel"] / K2Y, 2),
        "non_fuel_yi": RF(non_fuel_total / K2Y, 2),
        "ask_yi": RF(m["ask"] / D("100"), 2),
        "total_cask": RF(calc_cask, 4),
        "fuel_cask": RF(fuel_cask, 4),
        "non_fuel_cask": RF(non_fuel_cask, 4),
        "sga_cask": RF(sga_cask, 4) if sga_cask is not None else None,
        "all_in_cask": RF(all_in_cask, 4) if all_in_cask is not None else None,
        "all_in_non_fuel_cask": RF(all_in_non_fuel_cask, 4) if all_in_non_fuel_cask is not None else None,
        "catk": RF(catk, 4) if catk is not None else None,
        "rask_pax": RF(rask, 4),
        "rask_minus_cask": RF(rask - calc_cask, 4),
        "item_cask": {k: RF(item_cask[k], 4) for k in cost_items},
        "item_share_pct": {k: RF(m[k] / m["total"] * D("100"), 2) for k in cost_items},
        "mro_per_block_hour_rmb": RF(mro_per_bh, 0),
        "mro_per_departure_rmb": RF(mro_per_dep, 0),
        "util_h": RF(m["util_h"], 2),
        "avg_age": RF(m["avg_age"], 2) if m["avg_age"] is not None else None,
        "block_hours_k": RF(m["block_hours_k"], 2),
        "departures": int(m["departures"]),
        "flight_km_m": RF(m["flight_km_m"], 2),
        "avg_stage_km": RF(m["flight_km_m"] * D("1000000") / m["departures"], 1),
    }

# Verify key YoY changes quoted in plan & report
fy25_mro_yoy = (cas_costs["FY25"]["mro"] / cas_costs["FY24_restated"]["mro"] - D("1")) * D("100")
fy25_staff_yoy = (cas_costs["FY25"]["staff"] / cas_costs["FY24_restated"]["staff"] - D("1")) * D("100")
h26_fuel_yoy = (cas_costs["26H1"]["fuel"] / cas_costs["25H1"]["fuel"] - D("1")) * D("100")
h26_fuel_cask_yoy = (D(str(cask_series["26H1"]["fuel_cask"])) / D(str(cask_series["25H1"]["fuel_cask"])) - D("1")) * D("100")
h26_nf_cask_yoy = (
    ((cas_costs["26H1"]["total"] - cas_costs["26H1"]["fuel"]) / (cas_costs["26H1"]["ask"] * D("1000"))) /
    ((cas_costs["25H1"]["total"] - cas_costs["25H1"]["fuel"]) / (cas_costs["25H1"]["ask"] * D("1000"))) - D("1")
) * D("100")
h26_mro_yoy = (cas_costs["26H1"]["mro"] / cas_costs["25H1"]["mro"] - D("1")) * D("100")
check("FY25维修成本同比+15.30%", fy25_mro_yoy, D("15.30"), D("0.02"), "%")
check("FY25员工薪酬同比+9.40%", fy25_staff_yoy, D("9.40"), D("0.02"), "%")
check("26H1航油成本同比+34.69%", h26_fuel_yoy, D("34.69"), D("0.02"), "%")
check("26H1航油CASK同比+32.4%", h26_fuel_cask_yoy, D("32.38"), D("0.05"), "%")
check("26H1非油CASK同比+2.10%", h26_nf_cask_yoy, D("2.10"), D("0.02"), "%")
check("26H1维修成本同比+8.44%", h26_mro_yoy, D("8.44"), D("0.02"), "%")

# CAS <-> IFRS 经营费用精确桥接（FY25 与 26H1）
ifrs_bridge = {
    "FY25": {
        "cas_op_cost": D("162647280"),
        "cas_selling": D("7188655"), "cas_admin": D("5559792"), "cas_rd": D("470779"),
        "cas_tax_surcharge": D("416741"), "cas_impair_asset": D("586080"), "cas_impair_credit": D("-18911"),
        "ifrs_total": D("177143143"),  # 2025年度业绩公告_HKEX p.2
        "ifrs_fuel": D("50041444"), "ifrs_staff": D("37047474"), "ifrs_da": D("30717739"),
        "ifrs_landing": D("21967914"), "ifrs_mro": D("14813651"), "ifrs_catering": D("4505386"),
        "ifrs_ac_lease": D("764843"), "ifrs_other_lease": D("724421"), "ifrs_other_flight": D("9158771"),
        "ifrs_selling": D("4918115"), "ifrs_admin": D("1922452"),
        "ifrs_impair_nca": D("96292"), "ifrs_ecl": D("-18911"), "ifrs_gw_impair": D("483552"),
        # 销管研中工资+折旧
        "sga_staff": D("2062990") + D("3722984") + D("373927"),  # 6,159,901
        "sga_depr": D("481443"),
    },
    "26H1": {
        "cas_op_cost": D("88885919"),
        "cas_selling": D("3440980"), "cas_admin": D("2622615"), "cas_rd": D("229906"),
        "cas_tax_surcharge": D("218777"), "cas_impair_asset": D("47230"), "cas_impair_credit": D("7616"),
        "ifrs_total": D("95603088"),  # H股2026中报 p.34 (印刷页032)
        "ifrs_fuel": D("32766300"), "ifrs_staff": D("18110952"), "ifrs_da": D("15805992"),
        "ifrs_landing": D("10522014"), "ifrs_mro": D("7907645"), "ifrs_catering": D("2107399"),
        "ifrs_ac_lease": D("603713"), "ifrs_other_lease": D("318252"), "ifrs_other_flight": D("4208129"),
        "ifrs_selling": D("2287036"), "ifrs_admin": D("910803"),
        "ifrs_impair_nca": D("47237"), "ifrs_ecl": D("7616"), "ifrs_gw_impair": D("0"),
        "sga_staff": D("1047545") + D("1786953") + D("192291"),  # 3,026,789
        "sga_depr": D("235592"),
    },
}

ifrs_bridge_out = {}
for p, b in ifrs_bridge.items():
    ifrs_sum = sum(b[k] for k in [
        "ifrs_fuel", "ifrs_staff", "ifrs_da", "ifrs_landing", "ifrs_mro", "ifrs_catering",
        "ifrs_ac_lease", "ifrs_other_lease", "ifrs_other_flight", "ifrs_selling", "ifrs_admin",
        "ifrs_impair_nca", "ifrs_ecl", "ifrs_gw_impair"
    ])
    check(f"{p}_IFRS经营费用14项闭合", ifrs_sum, b["ifrs_total"], D("1"), "千元")
    cas_ex_fin = b["cas_op_cost"] + b["cas_selling"] + b["cas_admin"] + b["cas_rd"] + b["cas_tax_surcharge"] + b["cas_impair_asset"] + b["cas_impair_credit"]
    bridge_gap = b["ifrs_total"] - cas_ex_fin
    staff_gap = b["ifrs_staff"] - cas_costs[p]["staff"]
    da_gap = b["ifrs_da"] - cas_costs[p]["depr"]
    ask_1000 = cas_costs[p]["ask"] * D("1000")
    ifrs_bridge_out[p] = {
        "cas_op_cost_yi": RF(b["cas_op_cost"] / K2Y, 2),
        "cas_sga_rd_yi": RF((b["cas_selling"] + b["cas_admin"] + b["cas_rd"]) / K2Y, 2),
        "cas_all_op_ex_fin_yi": RF(cas_ex_fin / K2Y, 2),
        "ifrs_op_exp_yi": RF(b["ifrs_total"] / K2Y, 2),
        "ifrs_minus_cas_all_yi": RF(bridge_gap / K2Y, 2),
        "ifrs_minus_cas_op_cost_yi": RF((b["ifrs_total"] - b["cas_op_cost"]) / K2Y, 2),
        "staff_gap_ifrs_minus_cas_yi": RF(staff_gap / K2Y, 2),
        "sga_rd_staff_yi": RF(b["sga_staff"] / K2Y, 2),
        "da_gap_ifrs_minus_cas_yi": RF(da_gap / K2Y, 2),
        "sga_depr_yi": RF(b["sga_depr"] / K2Y, 2),
        "ifrs_cask": RF(b["ifrs_total"] / ask_1000, 4),
        "ifrs_non_fuel_cask": RF((b["ifrs_total"] - b["ifrs_fuel"]) / ask_1000, 4),
    }

# FY25 IFRS 0.4818 vs 2025年度业绩公告_HKEX p.20
check("FY25_IFRS单位ASK经营费用对账官方", D(str(ifrs_bridge_out["FY25"]["ifrs_cask"])), D("0.4818"), D("0.0002"), "元/ASK")
# 核验 IFRS 与 CAS 员工薪酬差额：销管研薪酬可解释 90%+ 差额
check("26H1_销管研工资占IFRS-CAS薪酬差额合理(>85%)",
      D(str(ifrs_bridge_out["26H1"]["sga_rd_staff_yi"])) / D(str(ifrs_bridge_out["26H1"]["staff_gap_ifrs_minus_cas_yi"])),
      D("0.9225"), D("0.05"), "比例")

# ============================================================
# 模块 B｜五大 A 股航司 FY25 & 26H1 CASK / 非油 CASK / RASK 横比底座
#          全部统一口径：营业成本 / ASK（元/座公里），亿元 / 亿座公里
# ============================================================
peers = {
    "FY25": {
        "中国国航": {"ask_m": D("367641.22"), "rpk_m": D("301015.56"), "plf": D("81.88"), "yield": D("0.5144"),
                     "op_cost_yi": D("1626.47280"), "fuel_yi": D("500.41444"), "pax_rev_yi": D("1548.55779"),
                     "total_rev_yi": D("1714.84646"), "util_h": D("8.89"), "age": D("10.36"), "fleet": D("964"),
                     "fuel_hedge": "零套保"},
        "南方航空": {"ask_m": D("386429.36"), "rpk_m": D("331305.73"), "plf": D("85.74"), "yield": D("0.46"),
                     "op_cost_yi": D("1637.80"), "fuel_yi": D("525.26"), "pax_rev_yi": D("1536.44"),
                     "total_rev_yi": D("1822.56"), "util_h": D("9.79"), "age": D("9.30"), "fleet": D("972"),
                     "fuel_hedge": "零套保(无有效途径)"},
        "中国东航": {"ask_m": D("316930.52"), "rpk_m": D("272103.81"), "plf": D("85.86"), "yield": D("0.493"),
                     "op_cost_yi": D("1326.55"), "fuel_yi": D("436.90"), "pax_rev_yi": None,  # 2025AR p.24未单列客运服务收入
                     "total_rev_yi": D("1399.41"), "util_h": D("9.34"), "age": D("9.40"), "fleet": D("826"),
                     "fuel_hedge": "小额试点(年末3.75M公允值)"},
        "春秋航空": {"ask_m": D("61749.0018"), "rpk_m": D("56519.0999"), "plf": D("91.53"), "yield": D("0.370"),
                     "op_cost_yi": D("185.441648"), "fuel_yi": D("62.286365"), "pax_rev_yi": D("209.373042"),
                     "total_rev_yi": D("214.595314"), "util_h": D("9.97"), "age": D("8.20"), "fleet": D("134"),
                     "fuel_hedge": "零套保"},
        "吉祥航空": {"ask_m": D("57178.0275"), "rpk_m": D("48961.2604"), "plf": D("85.63"), "yield": D("0.45"),
                     "op_cost_yi": D("196.987812"), "fuel_yi": D("64.883579"), "pax_rev_yi": D("214.174773"),
                     "total_rev_yi": D("224.994382"), "util_h": D("9.64"), "age": D("8.08"), "fleet": D("129"),
                     "fuel_hedge": "零套保"},
    },
    "26H1": {
        "中国国航": {"ask_m": D("180676.14"), "rpk_m": D("153109.27"), "plf": D("84.74"), "yield": D("0.5247"),
                     "op_cost_yi": D("888.85919"), "fuel_yi": D("327.66300"), "pax_rev_yi": D("803.29932"),
                     "total_rev_yi": D("892.67620"), "util_h": D("8.59"), "age": D("10.60"), "fleet": D("972"),
                     "fuel_hedge": "零套保"},
        "南方航空": {"ask_m": D("192498.89"), "rpk_m": D("163326.55"), "plf": D("84.85"), "yield": D("0.49"),
                     "op_cost_yi": D("923.68"), "fuel_yi": D("348.86"), "pax_rev_yi": D("794.71"),
                     "total_rev_yi": D("946.79"), "util_h": None, "age": D("9.40"), "fleet": D("973"),
                     "fuel_hedge": "零套保"},
        "中国东航": {"ask_m": D("157720.13"), "rpk_m": D("137119.90"), "plf": D("86.94"), "yield": D("0.516"),
                     "op_cost_yi": D("742.06"), "fuel_yi": D("291.65"), "pax_rev_yi": D("685.94"),
                     "total_rev_yi": D("742.34"), "util_h": None, "age": D("9.60"), "fleet": D("833"),
                     "fuel_hedge": "期末0万桶已全部交割"},
        "春秋航空": {"ask_m": D("33810.9268"), "rpk_m": D("31306.7482"), "plf": D("92.59"), "yield": D("0.385"),
                     "op_cost_yi": D("110.534233"), "fuel_yi": D("45.773594"), "pax_rev_yi": D("120.649693"),
                     "total_rev_yi": D("123.361453"), "util_h": D("10.73"), "age": D("8.70"), "fleet": D("138"),
                     "fuel_hedge": "零套保"},
        "吉祥航空": {"ask_m": D("28787.0109"), "rpk_m": D("25044.9524"), "plf": D("87.00"), "yield": D("0.48"),
                     "op_cost_yi": D("112.374942"), "fuel_yi": D("44.87"), "pax_rev_yi": D("114.709535"),
                     "total_rev_yi": D("120.810140"), "util_h": D("9.64"), "age": D("8.51"), "fleet": D("130"),
                     "fuel_hedge": "零套保"},
    },
}

peer_out = {}
for pd_name, grp in peers.items():
    peer_out[pd_name] = {}
    for co, m in grp.items():
        # 亿元 / (百万/100 亿) = 元/ASK
        ask_yi = m["ask_m"] / D("100")
        cask = m["op_cost_yi"] / ask_yi
        fuel_cask = m["fuel_yi"] / ask_yi
        nf_cask = (m["op_cost_yi"] - m["fuel_yi"]) / ask_yi
        rask_pax = m["pax_rev_yi"] / ask_yi if m["pax_rev_yi"] is not None else (m["rpk_m"] * m["yield"] / m["ask_m"])
        rask_tot = m["total_rev_yi"] / ask_yi
        fuel_share = m["fuel_yi"] / m["op_cost_yi"] * D("100")
        peer_out[pd_name][co] = {
            "ask_yi": RF(ask_yi, 2),
            "plf_pct": RF(m["plf"], 2),
            "yield": RF(m["yield"], 4),
            "cask": RF(cask, 4),
            "fuel_cask": RF(fuel_cask, 4),
            "non_fuel_cask": RF(nf_cask, 4),
            "fuel_share_pct": RF(fuel_share, 2),
            "rask_pax": RF(rask_pax, 4),
            "rask_tot": RF(rask_tot, 4),
            "pax_spread": RF(rask_pax - cask, 4),
            "tot_spread": RF(rask_tot - cask, 4),
            "util_h": RF(m["util_h"], 2) if m["util_h"] is not None else None,
            "age": RF(m["age"], 2),
            "fleet": int(m["fleet"]),
            "fuel_hedge": m["fuel_hedge"],
        }

# 关键同业对标断言
check("26H1春秋官方披露CASK=0.327元", D(str(peer_out["26H1"]["春秋航空"]["cask"])), D("0.327"), D("0.001"), "元/ASK")
check("26H1春秋官方披露非油CASK=0.192元", D(str(peer_out["26H1"]["春秋航空"]["non_fuel_cask"])), D("0.192"), D("0.001"), "元/ASK")
check("26H1国航vs春秋非油CASK溢价", D(str(peer_out["26H1"]["中国国航"]["non_fuel_cask"])) - D(str(peer_out["26H1"]["春秋航空"]["non_fuel_cask"])), D("0.1191"), D("0.001"), "元/ASK")
check("26H1国航vs东航非油CASK溢价", D(str(peer_out["26H1"]["中国国航"]["non_fuel_cask"])) - D(str(peer_out["26H1"]["中国东航"]["non_fuel_cask"])), D("0.0250"), D("0.001"), "元/ASK")
check("26H1国航vs南航非油CASK溢价", D(str(peer_out["26H1"]["中国国航"]["non_fuel_cask"])) - D(str(peer_out["26H1"]["南方航空"]["non_fuel_cask"])), D("0.0120"), D("0.001"), "元/ASK")

# ============================================================
# 模块 C｜机龄老化、维修单耗、退租大修与日利用率非线性摊薄模型
# ============================================================
# 26H1 退租大修准备（含一年内到期应付账款内部分）
ret_maint_24ye = D("15939406") / K2Y   # 159.39 亿
ret_maint_25ye = D("18166010") / K2Y   # 181.66 亿
ret_maint_26h1 = D("17666648") / K2Y   # 176.67 亿
op_lease_fleet_26h1 = D("285")
ret_maint_per_op_lease_wan = ret_maint_26h1 * D("10000") / op_lease_fleet_26h1  # 万元/架

# 固定/变动拆分假设（基于 26H1 非油 CASK = 0.3106 元/ASK）
# 折旧 0.0861 + 约50%固定人工 0.0410 + 约50%其他主营/业务固定 0.0144 + 约20%基础定检日历维修 0.0088 ≈ 0.1503 (48.4%)
# 取 45% / 50% / 55% 三档敏感性做利用率曲线，检验 9.5+h 是否压破 0.29 元！
base_nf_cask_26h1 = (cas_costs["26H1"]["total"] - cas_costs["26H1"]["fuel"]) / (cas_costs["26H1"]["ask"] * D("1000"))
base_util = D("8.59")
base_ask_ann_yi = cas_costs["26H1"]["ask"] * D("2") / D("100")  # 3,613.52 亿 ASK（26H1 年化）

util_curve = []
for u in [D("8.00"), D("8.59"), D("8.89"), D("9.20"), D("9.50"), D("9.80"), D("10.00"), D("10.50")]:
    row = {"util_h": RF(u, 2), "ask_ann_yi": RF(base_ask_ann_yi * u / base_util, 2)}
    for f_ratio_lbl, f_ratio in [("f45", D("0.45")), ("f50", D("0.50")), ("f55", D("0.55"))]:
        fixed_part = base_nf_cask_26h1 * f_ratio
        var_part = base_nf_cask_26h1 * (D("1") - f_ratio)
        new_nf = var_part + fixed_part * (base_util / u)
        # 单位成本下降对基准 ASK (3,613.52 亿) 的税前成本节约（亿元）
        cost_save_yi = (base_nf_cask_26h1 - new_nf) * base_ask_ann_yi
        row[f"nf_cask_{f_ratio_lbl}"] = RF(new_nf, 4)
        row[f"save_yi_{f_ratio_lbl}"] = RF(cost_save_yi, 2)
    util_curve.append(row)

# 校验：在 50% 固定比例下，9.50h 时的非油 CASK 为多少（预期 ~0.2957 > 0.29！）
u95 = [r for r in util_curve if r["util_h"] == 9.5][0]
u100 = [r for r in util_curve if r["util_h"] == 10.0][0]
check("利用率升至9.5h(50%固定)仍高于0.29元", D(str(u95["nf_cask_f50"])), D("0.2957"), D("0.001"), "元/ASK")
check("利用率升至10.0h(50%固定)仍接近0.289元", D(str(u100["nf_cask_f50"])), D("0.2887"), D("0.001"), "元/ASK")
# 反解在50%固定池下非油CASK压至0.2900元需要的日利用率
u_target_029_f50 = base_util * D("0.50") / (D("0.2900") / base_nf_cask_26h1 - D("0.50"))
check("压至0.2900元(50%固定)所需日利用率", u_target_029_f50, D("9.90"), D("0.05"), "小时/天")

# ============================================================
# 模块 D｜发改委燃油附加费公式 + 25H1->26H1 真实回收率实证 + 分段非对称盈利模型
# ============================================================
# 官方联动公式：发改价格〔2009〕2879号 + 发改价格〔2015〕571号
SURCHARGE_BASE_PRICE = D("5000")          # 元/吨起征点
SURCHARGE_UNIT_RATE = D("0.00002908")     # 每客公里每元
SURCHARGE_THRESHOLD = D("250")            # 调价门槛元/吨

# 2025-2026 国内航线燃油附加费已核节点（元/成人，<=800km / >800km）
# 按月历反推区间航煤综合采购成本上限: P = 5000 + Fee / (0.00002908 * dist)
surcharge_schedule_2026 = [
    {"eff": "2026-01-05", "short": 10, "long": 20, "note": "2026年初低位"},
    {"eff": "2026-04-05", "short": 60, "long": 120, "note": "中东冲突推高"},
    {"eff": "2026-05-16", "short": 90, "long": 170, "note": "年内最高峰"},
    {"eff": "2026-06-05", "short": 80, "long": 150, "note": "高位小幅回落"},
    {"eff": "2026-07-05", "short": 50, "long": 100, "note": "暑运前显著回调"},
    {"eff": "2026-08-05", "short": 40, "long": 70, "note": "年内次低点(延续至9月)"},
    {"eff": "2026-10-10", "short": 50, "long": 90, "note": "节后重拾上调"},
    {"eff": "2026-11-05", "short": 80, "long": 140, "note": "冬季油价再飙"},
    {"eff": "2026-12-05", "short": 80, "long": 150, "note": "年末高位维持"},
]
for item in surcharge_schedule_2026:
    # 以 >800km 公式反推对应航煤综合采购成本区间（含四舍五入 ±5 元取整带）
    p_mid_long = SURCHARGE_BASE_PRICE + D(item["long"]) / (SURCHARGE_UNIT_RATE * D("1500"))
    p_mid_short = SURCHARGE_BASE_PRICE + D(item["short"]) / (SURCHARGE_UNIT_RATE * D("800"))
    item["implied_jet_fuel_rmb_t_long"] = RF(p_mid_long, 0)
    item["implied_jet_fuel_rmb_t_short"] = RF(p_mid_short, 0)

# 计算 26H1 时间加权平均国内燃油附加费（按 181 天）vs 25H1（参考节点：01-05 20/40? 注：仅核实到 04-05 10/20, 06-05 0/10, 07-05 10/20, 12-05 20/40）
# 26H1 天数分布：1/1-1/4 (4天, 延续25-12-05的20/40), 1/5-4/4 (90天, 10/20), 4/5-5/15 (41天, 60/120), 5/16-6/4 (20天, 90/170), 6/5-6/30 (26天, 80/150)
h1_26_days = [
    (D("4"), D("20"), D("40")),
    (D("90"), D("10"), D("20")),
    (D("41"), D("60"), D("120")),
    (D("20"), D("90"), D("170")),
    (D("26"), D("80"), D("150")),
]
check("26H1日历天数闭合", sum(x[0] for x in h1_26_days), D("181"), D("0"), "天")
avg_surcharge_26h1_short = sum(d * s for d, s, l in h1_26_days) / D("181")
avg_surcharge_26h1_long = sum(d * l for d, s, l in h1_26_days) / D("181")
# 假设成人长航段占 75%、短航段占 25%，有效收费折算系数 0.92（考虑儿童减半、婴儿免收及出票滞后）
w_surcharge_26h1_gross = D("0.25") * avg_surcharge_26h1_short + D("0.75") * avg_surcharge_26h1_long
w_surcharge_26h1_eff = w_surcharge_26h1_gross * D("0.92")
# 25H1 估算基准（1-4月约 10/20~20/40、4/5起 10/20、6/5起 0/10，保守取 25H1 均值为 12/23 元加权约 20 元 * 0.92 = 18.4 元）
w_surcharge_25h1_eff_est = D("18.40")
delta_surcharge_per_pax_dom = w_surcharge_26h1_eff - w_surcharge_25h1_eff_est
dom_pax_26h1_m = cas_costs["26H1"]["pax_dom_num_k"] / D("1000")  # 67.60 百万人次
dom_avg_haul_26h1 = cas_costs["26H1"]["pax_dom_rpk"] / cas_costs["26H1"]["pax_dom_num_k"] * D("1000")  # 1,544.0 km
theo_dom_surcharge_inc_yi = delta_surcharge_per_pax_dom * dom_pax_26h1_m / D("100")  # 亿元
theo_dom_yield_inc = theo_dom_surcharge_inc_yi * D("100") / cas_costs["26H1"]["pax_dom_rpk"]  # 元/RPK
actual_dom_yield_25h1 = D("0.5134")
actual_dom_yield_26h1 = D("0.5253")
actual_dom_yield_inc = actual_dom_yield_26h1 - actual_dom_yield_25h1  # +0.0119 元/RPK
base_fare_crowding_out = theo_dom_yield_inc - actual_dom_yield_inc
crowding_out_ratio = base_fare_crowding_out / theo_dom_yield_inc * D("100")

# 实证回收率（25H1 -> 26H1，直接来自官方收入拆桥 2026H1 p.14-15）
fuel_inc_26h1_yi = (cas_costs["26H1"]["fuel"] - cas_costs["25H1"]["fuel"]) / K2Y   # +84.3882 亿
ask_growth_26h1 = cas_costs["26H1"]["ask"] / cas_costs["25H1"]["ask"] - D("1")    # +1.7457%
fuel_vol_inc_yi = (cas_costs["25H1"]["fuel"] / K2Y) * ask_growth_26h1             # +4.2469 亿
fuel_price_inc_yi = fuel_inc_26h1_yi - fuel_vol_inc_yi                            # +80.1413 亿
pax_yield_inc_yi = D("21.43")   # 2026半年报 p.14 官方拆桥：收益水平上升增加客运收入 21.43 亿元
cargo_yield_inc_yi = D("6.33")  # 2026半年报 p.15 官方拆桥：收益水平上升增加货运收入 6.33 亿元

rec_pax_price_only = pax_yield_inc_yi / fuel_price_inc_yi * D("100")              # 26.74%
rec_pax_total_fuel = pax_yield_inc_yi / fuel_inc_26h1_yi * D("100")               # 25.39%
rec_pax_cargo_price_only = (pax_yield_inc_yi + cargo_yield_inc_yi) / fuel_price_inc_yi * D("100")  # 34.64%
rec_pax_cargo_total_fuel = (pax_yield_inc_yi + cargo_yield_inc_yi) / fuel_inc_26h1_yi * D("100")   # 32.90%

check("26H1官方客运收入增幅闭合", D("12.78") + D("37.13") + D("21.43"), (cas_costs["26H1"]["pax_rev"] - cas_costs["25H1"]["pax_rev"]) / K2Y, D("0.01"), "亿元")
check("26H1纯客运实测净回收率≈26.74%", rec_pax_price_only, D("26.74"), D("0.05"), "%")
check("26H1含货运实测净回收率≈34.64%", rec_pax_cargo_price_only, D("34.64"), D("0.05"), "%")
check("26H1国内平均航距≈1544km", dom_avg_haul_26h1, D("1544.0"), D("1.0"), "km")

# 修正版：三段非对称燃油传导盈利函数（基准 TTM 归母 -56.56 亿、26H1 年化航油 655.33 亿、年化客运收入 1,606.60 亿）
PAX_REV_ANN = cas_costs["26H1"]["pax_rev"] / K2Y * D("2")  # 1,606.59864 亿元
PASS_UP = D("0.27")          # 上行段 ΔFuel > 0%：实证锚 27% 回收（航司扛 73%）
PASS_MID_DOWN = D("0.40")    # 中段回调 -30% <= ΔFuel < 0%：附加费机械回吐 40%（航司留 60%）
PASS_BELOW_5000 = D("0.00")  # 深跌破阈 ΔFuel < -30%：跌破 5,000 元/吨起征点，附加费归零（航司边际留 100%）
BREAK_PCT = D("-0.30")       # 估算当前高油回落至 5,000 元/吨综合采购成本门槛 ≈ -30%


def asym_fuel_pbt_impact(df: Decimal, pass_up: Decimal = PASS_UP,
                         pass_mid: Decimal = PASS_MID_DOWN,
                         pass_below: Decimal = PASS_BELOW_5000) -> Decimal:
    """给定航油价格相对变动 df（如 -0.25 或 +0.15），返回年化税前利润变动（亿元）。"""
    if df >= D("0"):
        return -TTM_FUEL_26H1_ANN * df * (D("1") - pass_up)
    elif df >= BREAK_PCT:
        return -TTM_FUEL_26H1_ANN * df * (D("1") - pass_mid)
    else:
        mid_part = -TTM_FUEL_26H1_ANN * BREAK_PCT * (D("1") - pass_mid)
        deep_part = -TTM_FUEL_26H1_ANN * (df - BREAK_PCT) * (D("1") - pass_below)
        return mid_part + deep_part


def linear45_fuel_pbt_impact(df: Decimal) -> Decimal:
    return -TTM_FUEL_26H1_ANN * df * (D("1") - D("0.45"))


# 生成修正版矩阵：「航油变动 × 剔除附加费真实 Yield 变动」（税后留存 0.75 与零税盾压力 1.00 双口径）
df_grid = [D("-0.35"), D("-0.25"), D("-0.15"), D("0.00"), D("0.15")]
dy_grid = [D("-0.03"), D("0.00"), D("0.03"), D("0.05")]
asym_matrix = []
for df in df_grid:
    row = {"df_pct": int(df * D("100")), "cells": {}}
    fuel_pbt = asym_fuel_pbt_impact(df)
    fuel_pbt_lin45 = linear45_fuel_pbt_impact(df)
    for dy in dy_grid:
        yield_pbt = PAX_REV_ANN * dy
        np_075 = TTM_NP_PARENT + (fuel_pbt + yield_pbt) * D("0.75")
        np_100 = TTM_NP_PARENT + (fuel_pbt + yield_pbt) * D("1.00")
        np_lin45_075 = TTM_NP_PARENT + (fuel_pbt_lin45 + yield_pbt) * D("0.75")
        a_pe = RF(MCAP_FULL_A / np_075, 1) if np_075 > D("0") else None
        h_pe = RF(MCAP_FULL_H / np_075, 1) if np_075 > D("0") else None
        row["cells"][f"y_{int(dy * D('100')):+d}%"] = {
            "asym_np_075": RF(np_075, 2),
            "asym_np_100": RF(np_100, 2),
            "lin45_np_075": RF(np_lin45_075, 2),
            "diff_vs_lin45": RF(np_075 - np_lin45_075, 2),
            "a_pe_075": a_pe,
            "h_pe_075": h_pe,
        }
    asym_matrix.append(row)

# 校验几个关键锚点
c_m25_p3 = [r for r in asym_matrix if r["df_pct"] == -25][0]["cells"]["y_+3%"]
c_p15_0 = [r for r in asym_matrix if r["df_pct"] == 15][0]["cells"]["y_+0%"]
c_m35_0 = [r for r in asym_matrix if r["df_pct"] == -35][0]["cells"]["y_+0%"]
check("线性45%复核(-25%,+3%)=+47.17亿", D(str(c_m25_p3["lin45_np_075"])), D("47.17"), D("0.02"), "亿元")
check("非对称修正(-25%,+3%)高于线性45%", D(str(c_m25_p3["asym_np_075"])) - D(str(c_m25_p3["lin45_np_075"])), D("6.14"), D("0.05"), "亿元")
check("非对称修正(+15%,0%)比线性45%更亏", D(str(c_p15_0["asym_np_075"])) - D(str(c_p15_0["lin45_np_075"])), D("-13.27"), D("0.05"), "亿元")
check("破阈段(-35%,0%)相对-25%每10%释放加速", D(str(c_m35_0["asym_np_075"])) - D(str([r for r in asym_matrix if r["df_pct"] == -25][0]["cells"]["y_+0%"]["asym_np_075"])), D("39.32"), D("0.05"), "亿元")

# ============================================================
# 模块 E｜利率/汇率风险穿透 + 四因子标准弹性表 + FY24→FY25 / 25H1→26H1 利润桥
# ============================================================
# H股 2026中报 Note 19 (p.55) 银行及其他贷款+债券利率结构（千元）
debt_rate_26h1 = {
    "fixed_bank_other": D("25863428"),   # 1.00% - 3.38%
    "fixed_bonds_scp": D("40332498"),    # 1.38% - 2.25%
    "float_bank_other": D("70221368"),   # 1.00% - 3.85%
    "loans_bonds_total": D("136417294"),
    "total_ibd_mgmt": D("215400254"),    # H股 2026中报 p.21
    "lease_liab_implied": D("215400254") - D("136417294"),  # 78,982,960 (对账租赁负债 78,284,298 + 其他 698,662)
    "rmb_ibd": D("192840679"),
    "usd_ibd": D("22218784"),
    "other_fx_ibd": D("340791"),
}
check("H股中报贷款+债券合计闭合", debt_rate_26h1["fixed_bank_other"] + debt_rate_26h1["fixed_bonds_scp"] + debt_rate_26h1["float_bank_other"], debt_rate_26h1["loans_bonds_total"], D("1"), "千元")
check("H股中报带息债币种闭合", debt_rate_26h1["rmb_ibd"] + debt_rate_26h1["usd_ibd"] + debt_rate_26h1["other_fx_ibd"], debt_rate_26h1["total_ibd_mgmt"], D("1"), "千元")

float_share_loans = debt_rate_26h1["float_bank_other"] / debt_rate_26h1["loans_bonds_total"] * D("100")  # 51.48%
fixed_share_loans = D("100") - float_share_loans  # 48.52%
fixed_share_all_if_lease_fixed = (debt_rate_26h1["fixed_bank_other"] + debt_rate_26h1["fixed_bonds_scp"] + debt_rate_26h1["lease_liab_implied"]) / debt_rate_26h1["total_ibd_mgmt"] * D("100")

# 反推法定利率 +50 bps = -3.62002 亿对应的隐含净浮息敞口
ir_hit_26h1 = D("3.62002")  # 亿元
implied_net_float_0tax = ir_hit_26h1 / D("0.005")          # 724.00 亿元（按 0% 有效税盾）
implied_net_float_25tax = ir_hit_26h1 / D("0.005") / D("0.75")  # 965.34 亿元（按 25% 法定税率）
check("26H1反推隐含净浮息敞口(0%税盾)接近浮息贷款702亿", implied_net_float_0tax, D("724.00"), D("0.05"), "亿元")

# 26H1 利率债比 25YE 变化
debt_rate_25ye = {
    "fixed_bank_other": D("37043798"),
    "fixed_bonds_scp": D("43335235"),
    "float_bank_other": D("67439580"),
    "loans_bonds_total": D("147818613"),
}
check("25YE贷款+债券合计闭合", debt_rate_25ye["fixed_bank_other"] + debt_rate_25ye["fixed_bonds_scp"] + debt_rate_25ye["float_bank_other"], debt_rate_25ye["loans_bonds_total"], D("1"), "千元")
float_share_loans_25ye = debt_rate_25ye["float_bank_other"] / debt_rate_25ye["loans_bonds_total"] * D("100")

# 外币敏感到美元债压降轨迹（FY21–26H1）
fx_sens_track = [
    {"period": "2021YE", "usd_1pct_yi": 3.17, "ir_50bp_yi": -2.22},
    {"period": "2022YE", "usd_1pct_yi": 2.74, "ir_50bp_yi": None},
    {"period": "2023YE", "usd_1pct_yi": 2.29, "ir_50bp_yi": -2.88},
    {"period": "2024YE", "usd_1pct_yi": 1.78, "ir_50bp_yi": -3.36},
    {"period": "2025YE", "usd_1pct_yi": 1.40, "ir_50bp_yi": -3.75},
    {"period": "2026H1", "usd_1pct_yi": 1.51, "ir_50bp_yi": -3.62},
]

# 25H1 -> 26H1 与 FY24 -> FY25 四因子利润桥（营业利润/利润总额拆桥，万元->亿元）
def build_profit_bridge(p0: str, p1: str, op_pbt_0: Decimal, op_pbt_1: Decimal,
                        rev_pax_vol_yi: Decimal, rev_pax_lf_yi: Decimal, rev_pax_yield_yi: Decimal,
                        rev_cargo_yi: Decimal, rev_other_yi: Decimal,
                        fx_0_yi: Decimal, fx_1_yi: Decimal,
                        int_exp_0_yi: Decimal, int_exp_1_yi: Decimal,
                        int_inc_0_yi: Decimal, int_inc_1_yi: Decimal,
                        other_fin_0_yi: Decimal, other_fin_1_yi: Decimal,
                        subsidy_0_yi: Decimal, subsidy_1_yi: Decimal,
                        inv_0_yi: Decimal, inv_1_yi: Decimal):
    c0, c1 = cas_costs[p0], cas_costs[p1]
    d_fuel = -(c1["fuel"] - c0["fuel"]) / K2Y
    d_non_fuel = -((c1["total"] - c1["fuel"]) - (c0["total"] - c0["fuel"])) / K2Y
    d_sga_rd = -((c1["selling"] + c1["admin"] + c1["rd"]) - (c0["selling"] + c0["admin"] + c0["rd"])) / K2Y
    d_fx = fx_1_yi - fx_0_yi
    d_int_exp = -(int_exp_1_yi - int_exp_0_yi)
    d_int_inc = int_inc_1_yi - int_inc_0_yi
    d_other_fin = -(other_fin_1_yi - other_fin_0_yi)
    d_subsidy = subsidy_1_yi - subsidy_0_yi
    d_inv = inv_1_yi - inv_0_yi
    explained = (rev_pax_vol_yi + rev_pax_lf_yi + rev_pax_yield_yi + rev_cargo_yi + rev_other_yi
                 + d_fuel + d_non_fuel + d_sga_rd + d_fx + d_int_exp + d_int_inc + d_other_fin + d_subsidy + d_inv)
    actual_diff = op_pbt_1 - op_pbt_0
    residual = actual_diff - explained  # 税金附加、减值、资产处置、营业外等小项
    return {
        "period_pair": f"{p0} -> {p1}",
        "pbt_start_yi": RF(op_pbt_0, 2),
        "pbt_end_yi": RF(op_pbt_1, 2),
        "pbt_change_yi": RF(actual_diff, 2),
        "pax_ask_vol_yi": RF(rev_pax_vol_yi, 2),
        "pax_plf_yi": RF(rev_pax_lf_yi, 2),
        "pax_yield_yi": RF(rev_pax_yield_yi, 2),
        "cargo_rev_yi": RF(rev_cargo_yi, 2),
        "other_rev_yi": RF(rev_other_yi, 2),
        "fuel_cost_impact_yi": RF(d_fuel, 2),
        "non_fuel_cost_impact_yi": RF(d_non_fuel, 2),
        "sga_rd_impact_yi": RF(d_sga_rd, 2),
        "fx_impact_yi": RF(d_fx, 2),
        "int_exp_saving_yi": RF(d_int_exp, 2),
        "int_inc_change_yi": RF(d_int_inc, 2),
        "other_fin_impact_yi": RF(d_other_fin, 2),
        "subsidy_change_yi": RF(d_subsidy, 2),
        "inv_income_change_yi": RF(d_inv, 2),
        "residual_tax_impair_disp_yi": RF(residual, 2),
    }

# FY24 -> FY25 (2025AR p.16, 19, 80, 164)
bridge_fy25 = build_profit_bridge(
    "FY24_restated", "FY25", D("-16.05198"), D("-15.96707"),
    D("49.18"), D("39.78"), D("-58.29"), D("3.64525"), D("13.54134"),
    D("-7.59523"), D("3.27561"),
    D("63.98748"), D("55.53051"),
    D("5.21356"), D("5.68911"),
    D("1.30084"), D("1.97377"),
    D("42.95552"), D("45.18005"),
    D("28.97364"), D("34.87409"),
)
# 25H1 -> 26H1 (2026H1 p.14, 16, 48, 130)
bridge_26h1 = build_profit_bridge(
    "25H1", "26H1", D("-27.89041"), D("-31.31434"),
    D("12.78"), D("37.13"), D("21.43"), D("7.67795"), D("6.08835"),
    D("1.76308"), D("6.51669"),
    D("28.90954"), D("24.09381"),
    D("2.85792"), D("1.59478"),
    D("0.78349"), D("1.24200"),
    D("24.07102"), D("27.77023"),
    D("13.70349"), D("17.66488"),
)
# 校对两座桥中利息/汇兑加总 = 财务费用变动
check("FY25财务费用变动桥闭合",
      -(D(str(bridge_fy25["fx_impact_yi"])) + D(str(bridge_fy25["int_exp_saving_yi"])) + D(str(bridge_fy25["int_inc_change_yi"])) + D(str(bridge_fy25["other_fin_impact_yi"]))),
      (cas_costs["FY25"]["finance"] - cas_costs["FY24_restated"]["finance"]) / K2Y, D("0.02"), "亿元")
check("26H1财务费用变动桥闭合",
      -(D(str(bridge_26h1["fx_impact_yi"])) + D(str(bridge_26h1["int_exp_saving_yi"])) + D(str(bridge_26h1["int_inc_change_yi"])) + D(str(bridge_26h1["other_fin_impact_yi"]))),
      (cas_costs["26H1"]["finance"] - cas_costs["25H1"]["finance"]) / K2Y, D("0.02"), "亿元")

# 四因子标准冲击弹性表（26H1 年化口径）
# 1pct 客座率 -> 增量 RPK = 3,613.52亿 * 0.01 = 36.1352亿 * Yield(0.5247) = +18.96 亿 PBT（变动客运成本约餐食/代理极小）
plf_1pct_pbt = base_ask_ann_yi * D("0.01") * D("0.5247")
yield_1pct_pbt = PAX_REV_ANN * D("0.01")
util_05h_pbt_f50 = (base_nf_cask_26h1 * D("0.50") * (D("1") - base_util / (base_util + D("0.50")))) * base_ask_ann_yi
std_elasticity = {
    "fuel_up_10pct_asym_pbt_yi": RF(asym_fuel_pbt_impact(D("0.10")), 2),
    "fuel_down_10pct_mid_asym_pbt_yi": RF(asym_fuel_pbt_impact(D("-0.10")), 2),
    "fuel_down_10pct_below5000_pbt_yi": RF(TTM_FUEL_26H1_ANN * D("0.10"), 2),
    "yield_1pct_pbt_yi": RF(yield_1pct_pbt, 2),
    "yield_1pct_np075_yi": RF(yield_1pct_pbt * D("0.75"), 2),
    "plf_1pct_gross_pbt_yi": RF(plf_1pct_pbt, 2),
    "util_plus_05h_f50_pbt_yi": RF(util_05h_pbt_f50, 2),
    "rmb_usd_1pct_stock_np_yi": 1.51,
    "ir_50bp_np_yi": -3.62,
}
check("1%Yield年化税前弹性≈16.07亿", yield_1pct_pbt, D("16.07"), D("0.02"), "亿元")
check("1pct客座率年化毛收入弹性≈18.96亿", plf_1pct_pbt, D("18.96"), D("0.02"), "亿元")

# 汇总校验
passed_cnt = sum(1 for c in checks if c["passed"])
failed_cnt = len(checks) - passed_cnt

out = {
    "meta": {
        "company": "中国国航",
        "codes": ["601111.SH", "00753.HK"],
        "chapter": "第2章：单位成本曲线（CASK/非油CASK）、燃油附加费传导与非对称盈利模型",
        "valuation_date": VALUATION_DATE,
        "usd_cny": str(USD_CNY),
        "hkd_cny": str(HKD_CNY),
        "price_a_rmb": str(PRICE_A),
        "price_h_hkd": str(PRICE_H_HKD),
        "price_h_rmb": R(PRICE_H_RMB, 4),
        "mcap_full_a_yi": R(MCAP_FULL_A, 2),
        "mcap_full_h_yi": R(MCAP_FULL_H, 2),
        "generated_by": "verify_ch2_20261221.py",
    },
    "checks_summary": {
        "total": len(checks),
        "passed": passed_cnt,
        "failed": failed_cnt,
    },
    "module_a_cask_series": cask_series,
    "module_a_fy24_reclass": {
        "depr_increase_k": int(fy24_reclass_depr_diff),
        "other_main_decrease_k": int(fy24_reclass_other_diff),
        "note": "2025年报 p.18 将 FY24 同期列中 15.6357 亿元从其他主营业务成本重分类至折旧，总营业成本不变",
    },
    "module_a_ifrs_bridge": ifrs_bridge_out,
    "module_b_peer_comparison": peer_out,
    "module_c_maintenance_and_utilization": {
        "ret_maint_24ye_yi": R(ret_maint_24ye, 2),
        "ret_maint_25ye_yi": R(ret_maint_25ye, 2),
        "ret_maint_26h1_yi": R(ret_maint_26h1, 2),
        "ret_maint_per_op_lease_ac_wan": R(ret_maint_per_op_lease_wan, 0),
        "base_nf_cask_26h1": R(base_nf_cask_26h1, 4),
        "base_util_26h1_h": R(base_util, 2),
        "u_target_029_f50_h": R(u_target_029_f50, 2),
        "utilization_curve": util_curve,
    },
    "module_d_surcharge_and_asymmetric_model": {
        "surcharge_formula": {
            "base_price_rmb_t": 5000,
            "unit_rate": "0.00002908",
            "threshold_rmb_t": 250,
            "dist_short_km": 800,
            "dist_long_km": 1500,
        },
        "surcharge_schedule_2026": surcharge_schedule_2026,
        "empirical_25h1_to_26h1": {
            "avg_surcharge_26h1_short": R(avg_surcharge_26h1_short, 2),
            "avg_surcharge_26h1_long": R(avg_surcharge_26h1_long, 2),
            "weighted_26h1_gross_pax": R(w_surcharge_26h1_gross, 2),
            "weighted_26h1_eff_pax": R(w_surcharge_26h1_eff, 2),
            "delta_surcharge_per_dom_pax": R(delta_surcharge_per_pax_dom, 2),
            "dom_avg_haul_km": R(dom_avg_haul_26h1, 1),
            "theo_dom_surcharge_inc_yi": R(theo_dom_surcharge_inc_yi, 2),
            "theo_dom_yield_inc": R(theo_dom_yield_inc, 4),
            "actual_dom_yield_inc": R(actual_dom_yield_inc, 4),
            "base_fare_crowding_out_yield": R(base_fare_crowding_out, 4),
            "crowding_out_ratio_pct": R(crowding_out_ratio, 2),
            "fuel_inc_26h1_yi": R(fuel_inc_26h1_yi, 2),
            "fuel_vol_inc_yi": R(fuel_vol_inc_yi, 2),
            "fuel_price_inc_yi": R(fuel_price_inc_yi, 2),
            "pax_yield_inc_yi": R(pax_yield_inc_yi, 2),
            "cargo_yield_inc_yi": R(cargo_yield_inc_yi, 2),
            "rec_pax_price_only_pct": R(rec_pax_price_only, 2),
            "rec_pax_total_fuel_pct": R(rec_pax_total_fuel, 2),
            "rec_pax_cargo_price_only_pct": R(rec_pax_cargo_price_only, 2),
            "rec_pax_cargo_total_fuel_pct": R(rec_pax_cargo_total_fuel, 2),
        },
        "asymmetric_params": {
            "pass_up_pct": 27,
            "pass_mid_down_pct": 40,
            "pass_below_5000_pct": 0,
            "break_threshold_pct": -30,
        },
        "asymmetric_matrix": asym_matrix,
    },
    "module_e_rates_fx_and_bridges": {
        "debt_rate_26h1": {
            "fixed_bank_other_yi": R(debt_rate_26h1["fixed_bank_other"] / K2Y, 2),
            "fixed_bonds_scp_yi": R(debt_rate_26h1["fixed_bonds_scp"] / K2Y, 2),
            "float_bank_other_yi": R(debt_rate_26h1["float_bank_other"] / K2Y, 2),
            "loans_bonds_total_yi": R(debt_rate_26h1["loans_bonds_total"] / K2Y, 2),
            "lease_liab_implied_yi": R(debt_rate_26h1["lease_liab_implied"] / K2Y, 2),
            "total_ibd_mgmt_yi": R(debt_rate_26h1["total_ibd_mgmt"] / K2Y, 2),
            "float_share_loans_pct": R(float_share_loans, 2),
            "fixed_share_loans_pct": R(fixed_share_loans, 2),
            "fixed_share_all_if_lease_fixed_pct": R(fixed_share_all_if_lease_fixed, 2),
            "float_share_loans_25ye_pct": R(float_share_loans_25ye, 2),
            "implied_net_float_0tax_yi": R(implied_net_float_0tax, 2),
            "implied_net_float_25tax_yi": R(implied_net_float_25tax, 2),
            "usd_ibd_share_pct": R(debt_rate_26h1["usd_ibd"] / debt_rate_26h1["total_ibd_mgmt"] * D("100"), 2),
        },
        "fx_ir_sensitivity_track": fx_sens_track,
        "standard_elasticity": std_elasticity,
        "bridge_fy24_to_fy25": bridge_fy25,
        "bridge_25h1_to_26h1": bridge_26h1,
    },
    "checks": checks,
}

out_path = Path(__file__).parent / "中国国航_第二章单位成本与油汇盈利模型复算_20261221.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE: {passed_cnt}/{len(checks)} checks passed, {failed_cnt} failed -> {out_path.name}")
assert failed_cnt == 0, f"{failed_cnt} checks failed!"
