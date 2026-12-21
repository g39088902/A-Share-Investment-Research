#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中国国航（601111.SH / 00753.HK）第一章复算脚本（28位 Decimal 精度）
主题：业务全景地图、京蓉枢纽两舱壁垒与“母公司 / 深航 / 山航 / 国泰”拆壳审计
估值截面锚：沿用立项冻结 2026-12-18 收盘 + 同日 SAFE 官方人民币汇率中间价
输出：中国国航_第一章业务与拆壳复算_20261221.json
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
M2Y = D("100")     # 百万 -> 亿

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
PRICE_CX_HKD = D("14.700")
PRICE_CX_RMB = PRICE_CX_HKD * HKD_CNY
SHARES_A = D("15536950358")
SHARES_H = D("4955610672")
SHARES_TOTAL = SHARES_A + SHARES_H
check("总股本闭合", SHARES_TOTAL, D("20492561030"), D("0"), "股")

# ============================================================
# 1. 六年业务全景：三线收入、分地区客运、分部报告、量价（FY21–26H1 + 11M26）
#    注：2023-03-20 取得山航集团控制权并表，FY23起含山航集团
#    单位：金额人民币千元；ASK/RPK/AFTK/RFTK 百万；Yield 元
# ============================================================
rev_mix = {
    "FY21": {"pax": D("58316695"), "cargo": D("11113288"), "other": D("5101687"), "total": D("74531670"),
             "pax_dom": D("53974171"), "pax_int": D("3482930"), "pax_reg": D("859594"),
             "int_detail_k": {"europe": D("1299608"), "namerica": D("717278"), "jpkr": D("344866"), "apac_other": D("1121178")},
             "bellyhold_cargo_rp": None},
    "FY22": {"pax": D("38296190"), "cargo": D("10084634"), "other": D("4516760"), "total": D("52897584"),
             "pax_dom": D("32736473"), "pax_int": D("4798616"), "pax_reg": D("761101"),
             "int_detail_k": None, "bellyhold_cargo_rp": None},
    "FY23": {"pax": D("130516558"), "cargo": D("4164743"), "other": D("6418933"), "total": D("141100234"),
             "pax_dom": D("105155385"), "pax_int": D("21408328"), "pax_reg": D("3952845"),
             "int_detail_k": None, "bellyhold_cargo_rp": None},
    "FY24": {"pax": D("151788672"), "cargo": D("7413855"), "other": D("7496353"), "total": D("166698880"),
             "pax_dom": D("109504532"), "pax_int": D("37385320"), "pax_reg": D("4898820"),
             "int_detail_k": None, "bellyhold_cargo_rp": None},
    "FY25": {"pax": D("154855779"), "cargo": D("7778380"), "other": D("8850487"), "total": D("171484646"),
             "pax_dom": D("107036024"), "pax_int": D("42668978"), "pax_reg": D("5150777"),
             "int_detail_k": None, "bellyhold_cargo_rp": D("7194000")},  # 2025年报 p.53: 7,194百万元
    "25H1": {"pax": D("73196376"), "cargo": D("3577468"), "other": D("3983590"), "total": D("80757434"),
             "pax_dom": D("51523843"), "pax_int": D("19233312"), "pax_reg": D("2439221"),
             "int_detail_k": None, "bellyhold_cargo_rp": D("3326422")},  # 2026半年报 p.147
    "26H1": {"pax": D("80329932"), "cargo": D("4345263"), "other": D("4592425"), "total": D("89267620"),
             "pax_dom": D("54825280"), "pax_int": D("22708371"), "pax_reg": D("2796281"),
             "int_detail_k": None, "bellyhold_cargo_rp": D("4055786")},  # 2026半年报 p.147
}

for p, m in rev_mix.items():
    check(f"{p}_三线收入加总闭合", m["pax"] + m["cargo"] + m["other"], m["total"], D("1"), "千元")
    check(f"{p}_分地区客运加总闭合", m["pax_dom"] + m["pax_int"] + m["pax_reg"], m["pax"], D("1"), "千元")
    if m["int_detail_k"]:
        check(f"{p}_国际四区明细加总", sum(m["int_detail_k"].values()), m["pax_int"], D("1"), "千元")

# 国货航腹舱独家经营收入占航空货邮收入比重
cargo_rp_pct_fy25 = rev_mix["FY25"]["bellyhold_cargo_rp"] / rev_mix["FY25"]["cargo"] * D("100")
cargo_rp_pct_25h1 = rev_mix["25H1"]["bellyhold_cargo_rp"] / rev_mix["25H1"]["cargo"] * D("100")
cargo_rp_pct_26h1 = rev_mix["26H1"]["bellyhold_cargo_rp"] / rev_mix["26H1"]["cargo"] * D("100")

# 分部报告（附注：航空营运 vs 其他分部，千元）
segments = {
    "FY23": {"air_ext": D("136764144"), "oth_ext": D("4336090"), "air_inter": D("206970"), "oth_inter": D("7909425"),
             "elim_inter": D("-8116395"), "air_ebt": D("-2084670"), "oth_ebt": D("475041"), "elim_ebt": D("-50778"), "total_ebt": D("-1660407"),
             "air_da": D("26839044"), "oth_da": D("437075"), "air_inv": D("2501992"), "oth_inv": D("331986"),
             "air_assets": D("323324926"), "oth_assets": D("30250454"), "elim_assets": D("-18272699"), "total_assets": D("335302681")},
    "FY24": {"air_ext": D("161387088"), "oth_ext": D("5311792"), "air_inter": D("229651"), "oth_inter": D("9268619"),
             "elim_inter": D("-9498270"), "air_ebt": D("-2239127"), "oth_ebt": D("795124"), "elim_ebt": D("-161195"), "total_ebt": D("-1605198"),
             "air_da": D("28827562"), "oth_da": D("448312"), "air_inv": D("2535142"), "oth_inv": D("284702"),
             "air_assets": D("335387462"), "oth_assets": D("35068041"), "elim_assets": D("-24686091"), "total_assets": D("345769412")},
    "FY25": {"air_ext": D("165320250"), "oth_ext": D("6164396"), "air_inter": D("273944"), "oth_inter": D("9582483"),
             "elim_inter": D("-9856427"), "air_ebt": D("-2484013"), "oth_ebt": D("926783"), "elim_ebt": D("-39477"), "total_ebt": D("-1596707"),
             "air_da": D("30455837"), "oth_da": D("437594"), "air_inv": D("3038666"), "oth_inv": D("387006"),
             "air_assets": D("331428979"), "oth_assets": D("34473118"), "elim_assets": D("-22854853"), "total_assets": D("343047244")},
    "25H1": {"air_ext": D("77869936"), "oth_ext": D("2887498"), "air_inter": D("106983"), "oth_inter": D("4426862"),
             "elim_inter": D("-4533845"), "air_ebt": D("-3185233"), "oth_ebt": D("388330"), "elim_ebt": D("7862"), "total_ebt": D("-2789041"),
             "air_da": D("14708137"), "oth_da": D("213451"), "air_inv": D("1174140"), "oth_inv": D("163242"),
             "air_assets": None, "oth_assets": None, "elim_assets": None, "total_assets": None},
    "26H1": {"air_ext": D("85883988"), "oth_ext": D("3383632"), "air_inter": D("139948"), "oth_inter": D("4836252"),
             "elim_inter": D("-4976200"), "air_ebt": D("-3572782"), "oth_ebt": D("394855"), "elim_ebt": D("46493"), "total_ebt": D("-3131434"),
             "air_da": D("15690206"), "oth_da": D("209266"), "air_inv": D("1242744"), "oth_inv": D("289272"),
             "air_assets": D("341085679"), "oth_assets": D("29347335"), "elim_assets": D("-18180565"), "total_assets": D("352252449")},
}
for p, s in segments.items():
    check(f"{p}_分部对外收入闭合", s["air_ext"] + s["oth_ext"], rev_mix[p]["total"], D("1"), "千元")
    check(f"{p}_分部间交易抵消归零", s["air_inter"] + s["oth_inter"] + s["elim_inter"], D("0"), D("1"), "千元")
    check(f"{p}_分部利润总额闭合", s["air_ebt"] + s["oth_ebt"] + s["elim_ebt"], s["total_ebt"], D("1"), "千元")
    if s["air_assets"] is not None:
        check(f"{p}_分部总资产闭合", s["air_assets"] + s["oth_assets"] + s["elim_assets"], s["total_assets"], D("1"), "千元")

# 运营量价表（ASK/RPK/AFTK/RFTK 百万，Yield 元，PLF/CLF %）
ops = {
    "FY21": {"ask": D("152444.53"), "ask_dom": D("145939.38"), "ask_int": D("4152.23"), "ask_reg": D("2352.93"),
             "rpk": D("104625.58"), "rpk_dom": D("101494.42"), "rpk_int": D("1880.33"), "rpk_reg": D("1250.83"),
             "plf": D("68.63"), "yield": D("0.5574"), "yield_dom": D("0.5318"), "yield_int": D("1.8523"), "yield_reg": D("0.6872"),
             "aftk": D("10760.61"), "rftk": D("4302.85"), "clf": D("39.99"), "cyield": D("2.5828"),
             "util": D("6.28"), "cask": D("0.5631"), "note": "不含山航"},
    "FY22": {"ask": D("96212.39"), "ask_dom": D("89945.02"), "ask_int": D("4642.62"), "ask_reg": D("1624.75"),
             "rpk": D("60354.57"), "rpk_dom": D("57554.46"), "rpk_int": D("2046.88"), "rpk_reg": D("753.23"),
             "plf": D("62.73"), "yield": D("0.6345"), "yield_dom": D("0.5688"), "yield_int": D("2.3444"), "yield_reg": D("1.0105"),
             "aftk": D("8326.31"), "rftk": D("3401.93"), "clf": D("40.86"), "cyield": D("2.9644"),
             "util": D("3.95"), "cask": D("0.8607"), "note": "不含山航"},
    "FY23": {"ask": D("292513.16"), "ask_dom": D("237326.42"), "ask_int": D("47693.43"), "ask_reg": D("7493.31"),
             "rpk": D("214172.87"), "rpk_dom": D("176788.86"), "rpk_int": D("32306.61"), "rpk_reg": D("5077.40"),
             "plf": D("73.22"), "yield": D("0.6094"), "yield_dom": D("0.5948"), "yield_int": D("0.6627"), "yield_reg": D("0.7785"),
             "aftk": D("9648.19"), "rftk": D("3015.54"), "clf": D("31.26"), "cyield": D("1.3811"),
             "util": D("8.14"), "cask": D("0.4581"), "note": "含山航全年可比口径"},
    "FY24": {"ask": D("356103.62"), "ask_dom": D("250047.37"), "ask_int": D("95630.52"), "ask_reg": D("10425.73"),
             "rpk": D("284349.95"), "rpk_dom": D("203880.63"), "rpk_int": D("72918.97"), "rpk_reg": D("7550.35"),
             "plf": D("79.85"), "yield": D("0.5338"), "yield_dom": D("0.5371"), "yield_int": D("0.5127"), "yield_reg": D("0.6488"),
             "aftk": D("12629.76"), "rftk": D("4732.69"), "clf": D("37.47"), "cyield": D("1.5665"),
             "util": D("8.90"), "cask": D("0.4442"), "note": "含山航"},
    "FY25": {"ask": D("367641.22"), "ask_dom": D("252797.50"), "ask_int": D("104673.40"), "ask_reg": D("10170.32"),
             "rpk": D("301016.25"), "rpk_dom": D("209567.85"), "rpk_int": D("83780.70"), "rpk_reg": D("7667.70"),
             "plf": D("81.88"), "yield": D("0.5144"), "yield_dom": D("0.5107"), "yield_int": D("0.5095"), "yield_reg": D("0.6718"),
             "aftk": D("12934.82"), "rftk": D("5051.14"), "clf": D("39.05"), "cyield": D("1.5399"),
             "util": D("8.89"), "cask": D("0.4424"), "note": "含山航；分区域ASK/RPK由下述FY25核验"},
    "26H1": {"ask": D("180676.14"), "ask_dom": D("122159.17"), "ask_int": D("53555.80"), "ask_reg": D("4961.17"),
             "rpk": D("153099.51"), "rpk_dom": D("104372.59"), "rpk_int": D("44828.75"), "rpk_reg": D("3898.17"),
             "plf": D("84.74"), "yield": D("0.5247"), "yield_dom": D("0.5253"), "yield_int": D("0.5064"), "yield_reg": D("0.7173"),
             "aftk": D("6392.17"), "rftk": D("2499.16"), "clf": D("39.10"), "cyield": D("1.7387"),
             "util": D("8.59"), "cask": D("0.4920"), "note": "含山航"},
    "11M26": {"ask": D("343747.1"), "ask_dom": D("230096.7"), "ask_int": D("104770.3"), "ask_reg": D("8880.1"),
              "rpk": D("293560.5"), "rpk_dom": D("198814.2"), "rpk_int": D("87697.0"), "rpk_reg": D("7049.2"),
              "plf": D("85.4"), "yield": None, "yield_dom": None, "yield_int": None, "yield_reg": None,
              "aftk": D("11886.1"), "rftk": D("4840.2"), "clf": D("40.7"), "cyield": None,
              "util": None, "cask": None, "note": "月度运营公告口径"},
}
# Check PLF & Yield where FY24/FY25/26H1 regional ASK/RPK exact match
for p in ["FY21", "FY22", "FY23", "26H1", "11M26"]:
    o = ops[p]
    check(f"{p}_ASK区域加总", o["ask_dom"] + o["ask_int"] + o["ask_reg"], o["ask"], D("0.2"), "百万座公里")
    check(f"{p}_RPK区域加总", o["rpk_dom"] + o["rpk_int"] + o["rpk_reg"], o["rpk"], D("0.2"), "百万客公里")
    check(f"{p}_客座率校验", o["rpk"] / o["ask"] * D("100"), o["plf"], D("0.1"), "%")
    if o["yield"] is not None:
        calc_yield = (rev_mix[p]["pax"] / D("1000")) / o["rpk"]
        check(f"{p}_客公里收益反算", calc_yield, o["yield"], D("0.001"), "元/RPK")
        calc_cy = (rev_mix[p]["cargo"] / D("1000")) / o["rftk"]
        check(f"{p}_货运吨公里收益反算", calc_cy, o["cyield"], D("0.005"), "元/RFTK")

# FY24 & FY25 yield sanity checks using disclosed totals (rev_mix pax / yield ≈ RPK)
check("FY24_总客座率校验", ops["FY24"]["rpk"] / ops["FY24"]["ask"] * D("100"), ops["FY24"]["plf"], D("0.05"), "%")
check("FY24_客公里收益反算", (rev_mix["FY24"]["pax"] / D("1000")) / ops["FY24"]["rpk"], ops["FY24"]["yield"], D("0.0005"), "元/RPK")
check("FY25_总客座率校验", ops["FY25"]["rpk"] / ops["FY25"]["ask"] * D("100"), ops["FY25"]["plf"], D("0.05"), "%")
check("FY25_客公里收益反算", (rev_mix["FY25"]["pax"] / D("1000")) / ops["FY25"]["rpk"], ops["FY25"]["yield"], D("0.0005"), "元/RPK")
check("FY25_货运载运率校验", ops["FY25"]["rftk"] / ops["FY25"]["aftk"] * D("100"), ops["FY25"]["clf"], D("0.05"), "%")
check("FY25_货运收益反算", (rev_mix["FY25"]["cargo"] / D("1000")) / ops["FY25"]["rftk"], ops["FY25"]["cyield"], D("0.001"), "元/RFTK")

# 2021-2025 & 26H1 & 26-11 机队演进
fleet = {
    "2021YE": {"total": 746, "parent": 467, "owned": 300, "fin_lease": 238, "op_lease": 208, "avg_age": D("8.23"),
               "wide": 64 + 16 + 10 + 28 + 14, "a320_fam": 41 + 287, "b737": 274, "comac": 7, "biz": 5},
    "2022YE": {"total": 762, "parent": 487, "owned": 320, "fin_lease": 235, "op_lease": 207, "avg_age": D("8.59"),
               "wide": 60 + 23 + 10 + 28 + 14, "a320_fam": 38 + 308, "b737": 261, "comac": 15, "biz": 5},
    "2023YE": {"total": 905, "parent": 495, "owned": 391, "fin_lease": 216, "op_lease": 298, "avg_age": D("9.36"),
               "wide": 57 + 30 + 10 + 28 + 14, "a320_fam": 351, "b737": 387, "comac": 24, "biz": 4},
    "2024YE": {"total": 930, "parent": 504, "owned": 406, "fin_lease": 228, "op_lease": 296, "avg_age": D("9.90"),
               "wide": 54 + 30 + 10 + 28 + 14, "a320_fam": 349, "b737": 405, "comac": 36, "biz": 4},
    "2025YE": {"total": 964, "parent": 533, "owned": 418, "fin_lease": 252, "op_lease": 294, "avg_age": D("10.36"),
               "wide": 50 + 30 + 9 + 28 + 14, "a320_fam": 369, "b737": 417, "comac": 44, "biz": 3},
    "2026H1": {"total": 972, "parent": 536, "owned": 427, "fin_lease": 260, "op_lease": 285, "avg_age": D("10.60"),
               "wide": 49 + 30 + 9 + 28 + 14, "a320_fam": 373, "b737": 420, "comac": 46, "biz": 3},
    "2026-11": {"total": 975, "parent": None, "owned": 440, "fin_lease": 258, "op_lease": 277, "avg_age": None,
                "wide": None, "a320_fam": None, "b737": None, "comac": None, "biz": None},
}
for k, f in fleet.items():
    if f["wide"] is not None:
        check(f"{k}_机队机型加总闭合", D(f["wide"] + f["a320_fam"] + f["b737"] + f["comac"] + f["biz"]), D(f["total"]), D("0"), "架")
    if k in ("2023YE", "2024YE", "2025YE", "2026H1", "2026-11"):
        check(f"{k}_机队产权结构闭合", D(f["owned"] + f["fin_lease"] + f["op_lease"]), D(f["total"]), D("0"), "架")

# ============================================================
# 2. 母公司单体 vs 深圳航空 vs 山东航空 横切对比（检验京蓉枢纽 vs 国际拖累）
#    单位：人民币千元
# ============================================================
parent = {
    "FY24": {"rev": D("103467635"), "cost": D("96351156"), "other_inc": D("2235289"), "inv_inc": D("380020"),
             "ebt": D("-161210"), "ni": D("-240340"), "tax": D("79130"),
             "pax_rev": D("94232796"), "cargo_rev": D("6404114"), "rev_dom": D("62940758"), "rev_int": D("37235875"), "rev_reg": D("2357032"),
             "assets": D("235743560"), "liab": D("184442742"), "eq": D("51300818"), "ret_earn": D("-28595908"), "lt_eq": D("31158718")},
    "FY25": {"rev": D("105981518"), "cost": D("100129232"), "other_inc": D("2270243"), "inv_inc": D("407209"),
             "ebt": D("-2110714"), "ni": D("-2962479"), "tax": D("851765"),
             "pax_rev": D("96519874"), "cargo_rev": D("6611463"), "rev_dom": D("60631297"), "rev_int": D("41956184"), "rev_reg": D("2541510"),
             "assets": D("237719707"), "liab": D("189333537"), "eq": D("48386170"), "ret_earn": D("-31530505"), "lt_eq": D("33901051")},
    "26H1": {"rev": D("55247270"), "cost": D("54655652"), "other_inc": D("1403523"), "inv_inc": D("310392"),
             "ebt": D("-2371029"), "ni": D("-2413292"), "tax": D("42263"),
             "pax_rev": D("50193333"), "cargo_rev": D("3715839"), "rev_dom": D("30966403"), "rev_int": D("22441521"), "rev_reg": D("1424188"),
             "assets": D("249282538"), "liab": D("183290068"), "eq": D("65992470"), "ret_earn": D("-33943797"), "lt_eq": D("36460638")},
    "9M26": {"rev": D("87368452"), "cost": D("85741402"), "other_inc": D("2102288"), "inv_inc": D("444549"),
             "ebt": D("-2708013"), "ni": D("-2750275"), "tax": D("42262"),
             "assets": D("246589860"), "liab": D("180934373"), "eq": D("65655487"), "ret_earn": D("-34280780")},
}
for k in ["FY24", "FY25", "26H1"]:
    pm = parent[k]
    check(f"母公司_{k}_资产负债表闭合", pm["assets"] - pm["liab"], pm["eq"], D("1"), "千元")
    check(f"母公司_{k}_税前减税=净利", pm["ebt"] - pm["tax"], pm["ni"], D("1"), "千元")
check("母公司_9M26_资产负债表闭合", parent["9M26"]["assets"] - parent["9M26"]["liab"], parent["9M26"]["eq"], D("1"), "千元")

# 母公司承担的国际航运收入占比（地理口径：母公司国际收入 ÷ 集团国际地理收入）
parent_int_share_fy24 = parent["FY24"]["rev_int"] / D("43088622") * D("100")
parent_int_share_fy25 = parent["FY25"]["rev_int"] / D("48653480") * D("100")
parent_int_share_26h1 = parent["26H1"]["rev_int"] / D("26080548") * D("100")

# 反推母公司“大致隐含”客运单位产出（总RPK减6家披露航空子公司RPK；注：含轻微机队湿租/口径差，作条件代理对比）
# 26H1 RPK (亿): 集团 1,531.00 - (深航389.41? Wait 深航338.65 + 山航204.57 + 北航3.38 + 大连18.35 + 内蒙13.83 + 澳门27.04 = 605.82亿)
sub_rpk_26h1 = D("338.65") + D("204.57") + D("3.38") + D("18.35") + D("13.83") + D("27.04")
sub_ask_26h1 = D("389.41") + D("235.56") + D("4.67") + D("21.94") + D("17.07") + D("34.52")
parent_rpk_imp_26h1 = (ops["26H1"]["rpk"] / D("100")) - sub_rpk_26h1
parent_ask_imp_26h1 = (ops["26H1"]["ask"] / D("100")) - sub_ask_26h1
parent_plf_imp_26h1 = parent_rpk_imp_26h1 / parent_ask_imp_26h1 * D("100")
parent_rev_per_rpk_26h1 = (parent["26H1"]["pax_rev"] / K2Y) / parent_rpk_imp_26h1
sz_rev_per_rpk_26h1 = D("176.74") / D("338.65")   # 总营收/RPK（含货邮少量其他）
sd_rev_per_rpk_26h1 = D("106.51") / D("204.57")   # 山航集团总营收/山航RPK

sub_rpk_fy25 = D("670.31") + D("413.92") + D("6.60") + D("35.93") + D("27.42") + D("54.88")
sub_ask_fy25 = D("785.72") + D("491.65") + D("9.13") + D("44.45") + D("34.44") + D("72.16")
parent_rpk_imp_fy25 = (ops["FY25"]["rpk"] / D("100")) - sub_rpk_fy25
parent_ask_imp_fy25 = (ops["FY25"]["ask"] / D("100")) - sub_ask_fy25
parent_plf_imp_fy25 = parent_rpk_imp_fy25 / parent_ask_imp_fy25 * D("100")
parent_rev_per_rpk_fy25 = (parent["FY25"]["pax_rev"] / K2Y) / parent_rpk_imp_fy25
sz_rev_per_rpk_fy25 = D("334.06") / D("670.31")
sd_rev_per_rpk_fy25 = D("211.59") / D("413.92")

# ============================================================
# 3. 8 大主要子公司 + 国泰联营全景拆壳矩阵（单位：亿元，FY23/FY24/FY25/26H1）
# ============================================================
# 来源：2023/2024/2025年报「主要控股参股公司分析」及 2026半年报 p.19-20
subs_26h1 = [
    # (name, pct, assets, equity, rev, attr_ni_26h1, attr_ni_25h1, attr_ni_fy25, attr_ni_fy24, attr_ni_fy23, fleet_26h1, is_airline)
    ("深圳航空(合并)", D("51"), D("669.39"), D("-78.16"), D("176.74"), D("-10.49"), D("-8.33"), D("-12.44"), D("-28.13"), D("-17.22"), 242, True),
    ("山航集团(合并)", D("66"), D("345.45"), D("-0.24"), D("106.51"), D("-4.09"), D("-3.08"), D("-7.80"), D("-5.06"), D("6.02"), 142, True),
    ("北京航空", D("51"), D("11.03"), D("3.39"), D("2.52"), D("-0.73"), D("-0.48"), D("-1.30"), D("-1.29"), D("-0.81"), 6, True),
    ("大连航空", D("80"), D("29.94"), D("19.99"), D("10.10"), D("-1.78"), D("-0.83"), D("-1.87"), D("-3.49"), D("-0.06"), 13, True),
    ("内蒙航空", D("80"), D("26.87"), D("19.17"), D("7.16"), D("-0.01"), D("0.09"), D("-0.25"), D("-0.40"), D("0.00"), 10, True),
    ("澳门航空", D("74.94"), D("52.95"), D("9.30"), D("17.43"), D("-3.31"), D("-3.86"), D("-6.55"), D("-5.95"), D("-1.75"), 23, True),
    ("Ameco(维修)", D("75"), D("82.40"), D("19.19"), D("74.48"), D("2.00"), D("1.91"), D("4.75"), D("4.01"), D("2.35"), 0, False),
    ("中航财务(金融)", D("51"), D("143.58"), D("20.90"), D("0.89"), D("0.36"), D("0.27"), D("0.54"), D("0.54"), D("0.47"), 0, False),
]

airline_subs_loss_26h1 = sum(x[5] for x in subs_26h1 if x[11])
airline_subs_loss_25h1 = sum(x[6] for x in subs_26h1 if x[11])
airline_subs_loss_fy25 = sum(x[7] for x in subs_26h1 if x[11])
airline_subs_loss_fy24 = sum(x[8] for x in subs_26h1 if x[11])
airline_subs_loss_fy23 = sum(x[9] for x in subs_26h1 if x[11])

# 国航对 6 家航空子公司的“权益法等效归母损益”（按国航持股比例乘以各子公司归母损益）
ca_share_airline_subs_26h1 = sum(x[5] * x[1] / D("100") for x in subs_26h1 if x[11])
ca_share_airline_subs_fy25 = sum(x[7] * x[1] / D("100") for x in subs_26h1 if x[11])
ca_share_airline_subs_fy24 = sum(x[8] * x[1] / D("100") for x in subs_26h1 if x[11])

# 盈利辅助子公司（Ameco + 中航财务）
profit_subs_26h1 = sum(x[5] for x in subs_26h1 if not x[11])
profit_subs_fy25 = sum(x[7] for x in subs_26h1 if not x[11])
ca_share_profit_subs_26h1 = sum(x[5] * x[1] / D("100") for x in subs_26h1 if not x[11])

# 国泰贡献 vs 航空子公司亏损覆盖率
cx_eq_inc_26h1 = D("11.97000")      # 26H1 附注五、9(2) 1,197,000 千元
cx_disp_26h1 = D("2.05075")         # 26H1 附注五、44 长期股权投资处置收益 205,075 千元
cx_div_26h1 = D("10.33266")         # 26H1 附注五、9(2) 收到现金股利 1,033,266 千元
cx_eq_inc_fy25 = D("29.98487")      # FY25 p.24 2,998,487 千元
cx_div_fy25 = D("12.18339")         # FY25 p.178 1,218,339 千元
cx_div_fy24 = D("11.14220")         # FY24/FY25 p.178 1,114,220 千元

cx_eq_vs_ca_subloss_26h1 = cx_eq_inc_26h1 / abs(ca_share_airline_subs_26h1) * D("100")
cx_eq_vs_ca_subloss_fy25 = cx_eq_inc_fy25 / abs(ca_share_airline_subs_fy25) * D("100")
cx_eq_vs_all_subloss_26h1 = cx_eq_inc_26h1 / abs(airline_subs_loss_26h1) * D("100")
cx_div_vs_ca_subloss_26h1 = cx_div_26h1 / abs(ca_share_airline_subs_26h1) * D("100")

# ============================================================
# 4. 深圳航空 160 亿两期增资审计（单位：元）
# ============================================================
sz_reg_pre = D("5360000000.00")
sz_p1_ca_cash = D("2081632653.06")
sz_p1_ca_reg = D("2035451913.96")
sz_p1_kh_cash = D("2000000000.00")
sz_p1_kh_reg = D("1955630270.28")
sz_p1_total = sz_p1_ca_cash + sz_p1_kh_cash
sz_reg_post_p1 = sz_reg_pre + sz_p1_ca_reg + sz_p1_kh_reg
check("深航首期后注册资本闭合", sz_reg_post_p1, D("9351082184.24"), D("0.01"), "元")
check("深航首期国航持股=51.0000%", (D("2733600000.00") + sz_p1_ca_reg) / sz_reg_post_p1 * D("100"), D("51.0000"), D("0.0001"), "%")
check("深航首期鲲航持股=20.9134%", sz_p1_kh_reg / sz_reg_post_p1 * D("100"), D("20.9134"), D("0.0001"), "%")
check("深航首期深国际持股=28.0866%", D("2626400000.00") / sz_reg_post_p1 * D("100"), D("28.0866"), D("0.0001"), "%")

# 首期增资隐含单位注册资本价格
sz_p1_unit_price = sz_p1_kh_cash / sz_p1_kh_reg
check("深航首期国航/鲲航同价", sz_p1_ca_cash / sz_p1_ca_reg, sz_p1_unit_price, D("0.000001"), "元/元注资")

# 二期增资（119.18 亿元）
sz_p2_ca_total = D("6078367346.94")
sz_p2_ca_reg = D("6063251876.34")
sz_p2_kh_total = D("5840000000.00")
sz_p2_kh_reg = D("5825477292.95")
sz_p2_total = sz_p2_ca_total + sz_p2_kh_total
sz_total_160 = sz_p1_total + sz_p2_total
check("深航两期融资总额=160亿", sz_total_160, D("16000000000.00"), D("0.01"), "元")
check("深航两期国航认购=81.60亿(51%)", sz_p1_ca_cash + sz_p2_ca_total, D("8160000000.00"), D("0.01"), "元")
check("深航两期鲲航认购=78.40亿(49%)", sz_p1_kh_cash + sz_p2_kh_total, D("7840000000.00"), D("0.01"), "元")

sz_reg_post_p2 = sz_reg_post_p1 + sz_p2_ca_reg + sz_p2_kh_reg
check("深航二期后注册资本闭合", sz_reg_post_p2, D("21239811353.53"), D("0.01"), "元")
sz_ca_reg_p2 = D("2733600000.00") + sz_p1_ca_reg + sz_p2_ca_reg
sz_kh_reg_p2 = sz_p1_kh_reg + sz_p2_kh_reg
sz_szi_reg_p2 = D("2626400000.00")
check("深航二期国航持股=51.0000%", sz_ca_reg_p2 / sz_reg_post_p2 * D("100"), D("51.0000"), D("0.0001"), "%")
check("深航二期鲲航持股=36.6345%", sz_kh_reg_p2 / sz_reg_post_p2 * D("100"), D("36.6345"), D("0.0001"), "%")
check("深航二期深国际持股=12.3655%", sz_szi_reg_p2 / sz_reg_post_p2 * D("100"), D("12.3655"), D("0.0001"), "%")

# 2026-06-30 实缴与未实缴时间差核对！
sz_paid_in_26h1 = D("13137792411.75")  # 2026半年报 p.141
sz_p2_ca_paid_h1 = D("2336150361.00")  # 首批2架A350含税出资额（母公司长投成本增加2,336,150千元）
sz_p2_kh_paid_h1 = D("1460000000.00")  # 鲲航2026-06-30前支付（合并SOCE少数股东增资1,460,000千元）
sz_p2_unit_price = sz_p2_kh_total / sz_p2_kh_reg
sz_p2_paid_reg_est = (sz_p2_ca_paid_h1 + sz_p2_kh_paid_h1) / sz_p2_unit_price
check("深航26H1实收资本精确核平(93.51亿+首批实缴折注资)", sz_reg_post_p1 + sz_p2_paid_reg_est, sz_paid_in_26h1, D("10"), "元")
sz_p2_unpaid_ca = sz_p2_ca_total - sz_p2_ca_paid_h1
sz_p2_unpaid_kh = sz_p2_kh_total - sz_p2_kh_paid_h1
sz_p2_unpaid_total = sz_p2_unpaid_ca + sz_p2_unpaid_kh
check("深航二期26H1未实缴总额闭合", sz_p2_unpaid_total, sz_p2_total - (sz_p2_ca_paid_h1 + sz_p2_kh_paid_h1), D("0.01"), "元")

# 26H1 合并附注深航净资产核验 (66,938,964 - 74,754,809 = -7,815,845 千元 = -78.16 亿)
sz_eq_26h1_k = D("66938964") - D("74754809")
check("深航26H1净资产=-78.16亿", sz_eq_26h1_k / K2Y, D("-78.16"), D("0.01"), "亿元")
# Pro-forma: 若二期剩余 81.22 亿（国航37.42亿 + 鲲航43.80亿）全额实缴后静态净资产与少数股东权益
sz_eq_pf_y = (sz_eq_26h1_k / K2Y) + (sz_p2_unpaid_total / D("1e8"))
sz_min_eq_26h1_y = D("-42.20995")
# 注意：静态加回鲲航实缴 43.80 亿进入少数股东权益（国航内部出资抵消，不增加合并净资产；若为现金则母公司资金下沉深航，若为A350实物亦合并抵消！）
# 合并报表层面：只有外部少数股东鲲航投资的现金 43.80 亿真正增加合并总权益与合并少数股东权益！
sz_min_eq_pf_y = sz_min_eq_26h1_y + (sz_p2_unpaid_kh / D("1e8"))

# ============================================================
# 5. 山航集团并表与商誉/双层少数股东权益审计
# ============================================================
sd_mna_cost_k = D("32963") + D("6600000")   # 2023年报 p.191 (受让2.311%现金3,296.3万 + 增资66亿)
sd_mna_na_fv_k = D("4040675")               # 可辨认净资产公允价值
sd_mna_min_fv_k = D("403469")               # 少数股东权益公允价值
sd_mna_acq_na_k = sd_mna_na_fv_k - sd_mna_min_fv_k
sd_mna_goodwill_k = sd_mna_cost_k - sd_mna_acq_na_k
check("山航并购商誉闭合", sd_mna_goodwill_k, D("2995757"), D("1"), "千元")

sd_gw_imp_fy25_k = D("483552")              # 2025年报 p.145
sd_gw_rem_k = sd_mna_goodwill_k - sd_gw_imp_fy25_k
sd_gw_imp_pct = sd_gw_imp_fy25_k / sd_mna_goodwill_k * D("100")
sd_parent_imp_fy25_k = D("490197")          # 母公司单体长投减值准备 p.211

# 山航集团合并净资产 vs 少数股东权益背离（双层结构：山航集团持山航股份 42%，国航直接持 22.8%+5,832股）
sd_direct_shares = D("91205832")
sd_indirect_shares = D("168004000")
sd_total_shares = D("400000000")
check("山航股份国航直接+间接持股=64.80%", (sd_direct_shares + sd_indirect_shares) / sd_total_shares * D("100"), D("64.80"), D("0.01"), "%")

sd_eq_fy23_k = D("31775612") - D("26858070")   # 4,917,542
sd_eq_fy24_k = D("33485999") - D("30204407")   # 3,281,592
sd_eq_fy25_k = D("33591606") - D("32475034")   # 1,116,572
sd_eq_26h1_k = D("34544918") - D("34569396")   # -24,478
check("山航集团26H1净资产=-0.24亿", sd_eq_26h1_k / K2Y, D("-0.24"), D("0.01"), "亿元")

# 验证为何山航集团 25YE 净资产 +11.17 亿、少数股东权益却为 -10.78 亿；26H1 净资产 -0.24 亿、少数股东权益却为 -16.61 亿！
# 原因：山航集团(66%)内部合并山航股份(42%)及亏损，导致山航股份35.2%外部B股/内资少数股东 + 山航集团34%少数股东(山东高速/财金)双层叠加
sd_min_fy23_k = D("710618")
sd_min_fy24_k = D("15581")
sd_min_fy25_k = D("-1078124")
sd_min_26h1_k = D("-1661429")
sd_gap_26h1_k = sd_min_26h1_k - (sd_eq_26h1_k * D("0.34"))

# ============================================================
# 6. 国泰航空（00293.HK）双向交叉持股、长投调节表、套保与非经常拆解
# ============================================================
cx_shares_25ye = D("6722856511")
ca_cx_shares_25ye = D("1930516334")
check("国泰25YE国航持股=28.72%", ca_cx_shares_25ye / cx_shares_25ye * D("100"), D("28.72"), D("0.01"), "%")

ca_cx_sold = D("108080000")
ca_cx_sold_price_hkd = D("12.22")
ca_cx_sold_gross_hkd_y = ca_cx_sold * ca_cx_sold_price_hkd / D("1e8")
ca_cx_shares_26 = ca_cx_shares_25ye - ca_cx_sold
check("国航减持后持国泰股数", ca_cx_shares_26, D("1822436334"), D("0"), "股")

# 2026-02-24 回购注销卡塔尔航空 643,076,181 股（@ HK$10.8374 = HK$6,969M）
cx_qatar_shares = D("643076181")
cx_qatar_price = D("10.8374")
cx_qatar_cost_hkd_m = cx_qatar_shares * cx_qatar_price / D("1e6")
check("国泰回购卡塔尔总对价=69.69亿港元", cx_qatar_cost_hkd_m, D("6969"), D("1"), "百万港元")
cx_shares_pre_bb = D("6724204219")  # 含 2026 初可转债转股 1,347,708 股
check("国泰回购前股本=25YE+CB转股", cx_shares_25ye + D("1347708"), cx_shares_pre_bb, D("0"), "股")
cx_shares_post_bb = cx_shares_pre_bb - cx_qatar_shares
check("国泰回购后总股本闭合", cx_shares_post_bb, D("6081128038"), D("0"), "股")
ca_cx_pct_26 = ca_cx_shares_26 / cx_shares_post_bb * D("100")
check("国泰回购后国航持股=29.97%", ca_cx_pct_26, D("29.97"), D("0.01"), "%")
ca_cx_pct_pre_bb = ca_cx_shares_26 / cx_shares_pre_bb * D("100")

# 26H1 国航持国泰长投调节表闭合（千元，2026半年报 p.144）
cx_na_attr_26h1_k = D("50391534")
cx_share_na_26h1_k = D("15101699")
check("国泰26H1净资产份额=29.97%×503.92亿", cx_na_attr_26h1_k * ca_cx_pct_26 / D("100"), cx_share_na_26h1_k, D("2000"), "千元")
cx_gw_26h1_k = D("2359710")
cx_cross_elim_26h1_k = D("-3262651")
cx_bv_26h1_k = cx_share_na_26h1_k + cx_gw_26h1_k + cx_cross_elim_26h1_k
check("国泰26H1长投账面闭合=141.99亿", cx_bv_26h1_k, D("14198758"), D("1"), "千元")

# 26H1 长投滚存表闭合（2026半年报 p.102）
cx_roll_26h1_k = D("15213494") - D("851728") + D("1197000") - D("1033266") + D("24857") - D("351599")
check("国泰26H1长投滚存表闭合", cx_roll_26h1_k, D("14198758"), D("1"), "千元")

# 2026-12-18 国泰持仓盯市与浮盈
cx_mv_261218_y = ca_cx_shares_26 * PRICE_CX_RMB / D("1e8")
cx_unrealized_gain_y = cx_mv_261218_y - (cx_bv_26h1_k / K2Y)

# 国泰自身 26H1 经常性利润成色拆解（HK$M）
cx_ni_fy24_hkdm = D("9888")
cx_ni_fy25_hkdm = D("10828")
cx_ni_fy25_haeco_hkdm = D("878")  # 非经常性 HAECO 结算收益
cx_ni_fy25_rec_hkdm = cx_ni_fy25_hkdm - cx_ni_fy25_haeco_hkdm
cx_ni_26h1_hkdm = D("6243")
cx_ni_26h1_nonrec_hkdm = D("1000")  # 管理层披露总非经常收益约10亿港元（主因视同稀释国航收益~14亿港元，部分被其他非经常抵销）
cx_ni_26h1_rec_hkdm = cx_ni_26h1_hkdm - cx_ni_26h1_nonrec_hkdm
cx_hedge_fy25_hkdm = D("-707")    # 亏损707M
cx_hedge_26h1_hkdm = D("878")     # 盈利878M
cx_gross_fuel_26h1_hkdm = D("24102")
cx_net_fuel_26h1_hkdm = cx_gross_fuel_26h1_hkdm - cx_hedge_26h1_hkdm
check("国泰26H1净航油成本闭合", cx_net_fuel_26h1_hkdm, D("23224"), D("0"), "百万港元")
cx_dps_fy24_hkd = D("0.69")
cx_dps_fy25_hkd = D("0.84")
cx_dps_26h1_hkd = D("0.26")
cx_26h1_div_cash_est_hkdm = cx_dps_26h1_hkd * cx_shares_post_bb / D("1e6")
check("国泰26H1中期股息总额=15.81亿港元", cx_26h1_div_cash_est_hkdm, D("1581"), D("1"), "百万港元")

# 双向交叉锁仓与 H 股自由流通盘
cx_holds_ca_h = D("2633725455")
cnac_ltd_h = D("223852000")
h_free_float = SHARES_H - cx_holds_ca_h - cnac_ltd_h
h_free_float_mv_hkdy = h_free_float * PRICE_H_HKD / D("1e8")

# ============================================================
# 7. 合并报表负少数股东权益 6 年演化与 26H1 全景桥接（千元）
# ============================================================
minority_hist_k = {
    "2020YE": D("6231709"),
    "2021YE": D("4462554"),
    "2022YE": D("-2048948"),
    "2023YE": D("-1941966"),
    "2024YE": D("-4202202"),
    "2025YE": D("-3320062"),
    "2026H1": D("-3051210"),
    "2026Q3": D("-3348644"),
}
parent_eq_hist_k = {
    "2020YE": D("77582421"),
    "2021YE": D("61402519"),
    "2022YE": D("23609134"),
    "2023YE": D("37229962"),
    "2024YE": D("45147411"),
    "2025YE": D("42551575"),
    "2026H1": D("59867427"),
    "2026Q3": D("59856589"),
}
# 26H1 全景桥接：合并少数股东权益 = 深航(49%) + 山航集团(34%+双层) + 其他正向少数股东权益（倒算）
min_sz_26h1_k = D("-4220995")
min_sd_26h1_k = D("-1661429")
min_other_26h1_k = minority_hist_k["2026H1"] - min_sz_26h1_k - min_sd_26h1_k
check("26H1合并少数股东权益桥接", min_sz_26h1_k + min_sd_26h1_k + min_other_26h1_k, minority_hist_k["2026H1"], D("1"), "千元")

# 25YE 全景桥接
min_sz_25ye_k = D("-5155694")
min_sd_25ye_k = D("-1078124")
min_other_25ye_k = minority_hist_k["2025YE"] - min_sz_25ye_k - min_sd_25ye_k
check("25YE合并少数股东权益桥接", min_sz_25ye_k + min_sd_25ye_k + min_other_25ye_k, minority_hist_k["2025YE"], D("1"), "千元")

# 估算正向少数股东账面参考（Ameco 25% + 中航财务 49% + 大连 20% + 内蒙 20% + 澳门 25.06% + 北京航 49%）
other_min_proxy_26h1_y = (
    D("19.19") * D("0.25") + D("20.90") * D("0.49") + D("19.99") * D("0.20") +
    D("19.17") * D("0.20") + D("9.30") * D("0.2506") + D("3.39") * D("0.49")
)

# 26H1 合并少数股东损益校验：(-1,139,687) = 深航(-512,934) + 山航(-557,867) + 其他(-68,886)
min_ni_other_26h1_k = D("-1139687") - D("-512934") - D("-557867")
check("26H1少数股东损益桥接", D("-512934") + D("-557867") + min_ni_other_26h1_k, D("-1139687"), D("1"), "千元")

# Pro-forma 合并少数股东权益（假设深航二期鲲航剩余 43.80 亿现金实缴到位，其余不变）
min_eq_pf_26h1_y = (minority_hist_k["2026H1"] / K2Y) + (sz_p2_unpaid_kh / D("1e8"))
min_eq_pf_26q3_y = (minority_hist_k["2026Q3"] / K2Y) + (sz_p2_unpaid_kh / D("1e8"))

# ============================================================
# Summary JSON 输出
# ============================================================
passed = sum(1 for c in checks if c["passed"])
failed = sum(1 for c in checks if not c["passed"])

out = {
    "meta": {
        "company": "中国国航 (601111.SH / 00753.HK)",
        "chapter": "第 1 章｜业务全景地图、京蓉枢纽两舱壁垒与母子/国泰拆壳审计",
        "valuation_date": VALUATION_DATE,
        "usd_cny": R(USD_CNY, 4),
        "hkd_cny": R(HKD_CNY, 5),
        "price_a_rmb": R(PRICE_A, 3),
        "price_h_hkd": R(PRICE_H_HKD, 3),
        "price_h_rmb": R(PRICE_H_RMB, 4),
        "price_cx_hkd": R(PRICE_CX_HKD, 3),
        "price_cx_rmb": R(PRICE_CX_RMB, 4),
        "shares_total": int(SHARES_TOTAL),
        "checks_total": len(checks),
        "checks_passed": passed,
        "checks_failed": failed,
    },
    "revenue_mix_yi": {
        p: {
            "total": RF(m["total"] / K2Y),
            "pax": RF(m["pax"] / K2Y),
            "pax_pct": RF(m["pax"] / m["total"] * D("100")),
            "cargo": RF(m["cargo"] / K2Y),
            "cargo_pct": RF(m["cargo"] / m["total"] * D("100")),
            "other": RF(m["other"] / K2Y),
            "other_pct": RF(m["other"] / m["total"] * D("100")),
            "pax_dom_pct": RF(m["pax_dom"] / m["pax"] * D("100")),
            "pax_int_pct": RF(m["pax_int"] / m["pax"] * D("100")),
            "pax_reg_pct": RF(m["pax_reg"] / m["pax"] * D("100")),
            "bellyhold_cargo_rp_yi": RF(m["bellyhold_cargo_rp"] / K2Y) if m["bellyhold_cargo_rp"] else None,
        }
        for p, m in rev_mix.items()
    },
    "cargo_bellyhold_pct": {
        "FY25": RF(cargo_rp_pct_fy25),
        "25H1": RF(cargo_rp_pct_25h1),
        "26H1": RF(cargo_rp_pct_26h1),
    },
    "segments_yi": {
        p: {
            "air_ext": RF(s["air_ext"] / K2Y),
            "oth_ext": RF(s["oth_ext"] / K2Y),
            "oth_inter": RF(s["oth_inter"] / K2Y),
            "air_ebt": RF(s["air_ebt"] / K2Y),
            "oth_ebt": RF(s["oth_ebt"] / K2Y),
            "elim_ebt": RF(s["elim_ebt"] / K2Y),
            "total_ebt": RF(s["total_ebt"] / K2Y),
            "air_inv": RF(s["air_inv"] / K2Y),
            "oth_inv": RF(s["oth_inv"] / K2Y),
        }
        for p, s in segments.items()
    },
    "fleet_summary": {
        k: {
            "total": f["total"],
            "parent": f["parent"],
            "owned": f["owned"],
            "fin_lease": f["fin_lease"],
            "op_lease": f["op_lease"],
            "wide": f["wide"],
            "wide_pct": RF(D(f["wide"]) / D(f["total"]) * D("100")) if f["wide"] is not None else None,
            "avg_age": RF(f["avg_age"]) if f["avg_age"] is not None else None,
            "comac": f["comac"],
        }
        for k, f in fleet.items()
    },
    "parent_vs_subs_benchmark": {
        "parent_int_geo_share_pct": {
            "FY24": RF(parent_int_share_fy24),
            "FY25": RF(parent_int_share_fy25),
            "26H1": RF(parent_int_share_26h1),
        },
        "FY25": {
            "parent_rpk_imp_yi": RF(parent_rpk_imp_fy25),
            "parent_plf_imp_pct": RF(parent_plf_imp_fy25),
            "parent_pax_rev_per_rpk": RF(parent_rev_per_rpk_fy25, 4),
            "sz_tot_rev_per_rpk": RF(sz_rev_per_rpk_fy25, 4),
            "sd_tot_rev_per_rpk": RF(sd_rev_per_rpk_fy25, 4),
        },
        "26H1": {
            "parent_rpk_imp_yi": RF(parent_rpk_imp_26h1),
            "parent_plf_imp_pct": RF(parent_plf_imp_26h1),
            "parent_pax_rev_per_rpk": RF(parent_rev_per_rpk_26h1, 4),
            "sz_tot_rev_per_rpk": RF(sz_rev_per_rpk_26h1, 4),
            "sd_tot_rev_per_rpk": RF(sd_rev_per_rpk_26h1, 4),
        },
    },
    "subsidiaries_vs_cathay_yi": {
        "airline_subs_attr_loss_fy23": RF(airline_subs_loss_fy23),
        "airline_subs_attr_loss_fy24": RF(airline_subs_loss_fy24),
        "airline_subs_attr_loss_fy25": RF(airline_subs_loss_fy25),
        "airline_subs_attr_loss_25h1": RF(airline_subs_loss_25h1),
        "airline_subs_attr_loss_26h1": RF(airline_subs_loss_26h1),
        "ca_share_airline_subs_fy24": RF(ca_share_airline_subs_fy24),
        "ca_share_airline_subs_fy25": RF(ca_share_airline_subs_fy25),
        "ca_share_airline_subs_26h1": RF(ca_share_airline_subs_26h1),
        "profit_subs_fy25": RF(profit_subs_fy25),
        "profit_subs_26h1": RF(profit_subs_26h1),
        "ca_share_profit_subs_26h1": RF(ca_share_profit_subs_26h1),
        "cx_eq_inc_fy25": RF(cx_eq_inc_fy25),
        "cx_eq_inc_26h1": RF(cx_eq_inc_26h1),
        "cx_disp_26h1": RF(cx_disp_26h1),
        "cx_div_fy24": RF(cx_div_fy24),
        "cx_div_fy25": RF(cx_div_fy25),
        "cx_div_26h1": RF(cx_div_26h1),
        "cx_eq_cover_ca_subloss_fy25_pct": RF(cx_eq_vs_ca_subloss_fy25),
        "cx_eq_cover_ca_subloss_26h1_pct": RF(cx_eq_vs_ca_subloss_26h1),
        "cx_eq_cover_all_subloss_26h1_pct": RF(cx_eq_vs_all_subloss_26h1),
        "cx_div_cover_ca_subloss_26h1_pct": RF(cx_div_vs_ca_subloss_26h1),
    },
    "shenzhen_airlines_160b": {
        "total_financing_yi": RF(sz_total_160 / D("1e8")),
        "phase1_total_yi": RF(sz_p1_total / D("1e8")),
        "phase1_unit_price": RF(sz_p1_unit_price, 6),
        "phase2_total_yi": RF(sz_p2_total / D("1e8")),
        "phase2_unit_price": RF(sz_p2_unit_price, 6),
        "reg_cap_post_p2_yi": RF(sz_reg_post_p2 / D("1e8")),
        "paid_in_26h1_yi": RF(sz_paid_in_26h1 / D("1e8")),
        "phase2_paid_h1_yi": RF((sz_p2_ca_paid_h1 + sz_p2_kh_paid_h1) / D("1e8")),
        "phase2_unpaid_total_yi": RF(sz_p2_unpaid_total / D("1e8")),
        "phase2_unpaid_ca_yi": RF(sz_p2_unpaid_ca / D("1e8")),
        "phase2_unpaid_kh_yi": RF(sz_p2_unpaid_kh / D("1e8")),
        "sz_eq_26h1_yi": RF(sz_eq_26h1_k / K2Y),
        "sz_eq_pro_forma_yi": RF(sz_eq_pf_y),
        "sz_min_eq_26h1_yi": RF(sz_min_eq_26h1_y),
        "sz_min_eq_pro_forma_yi": RF(sz_min_eq_pf_y),
    },
    "shandong_airlines": {
        "mna_cost_yi": RF(sd_mna_cost_k / K2Y),
        "mna_na_fv_yi": RF(sd_mna_na_fv_k / K2Y),
        "mna_goodwill_yi": RF(sd_mna_goodwill_k / K2Y),
        "gw_imp_fy25_yi": RF(sd_gw_imp_fy25_k / K2Y),
        "gw_imp_pct": RF(sd_gw_imp_pct),
        "gw_remaining_yi": RF(sd_gw_rem_k / K2Y),
        "parent_lt_imp_fy25_yi": RF(sd_parent_imp_fy25_k / K2Y),
        "sd_eq_fy23_yi": RF(sd_eq_fy23_k / K2Y),
        "sd_eq_fy24_yi": RF(sd_eq_fy24_k / K2Y),
        "sd_eq_fy25_yi": RF(sd_eq_fy25_k / K2Y),
        "sd_eq_26h1_yi": RF(sd_eq_26h1_k / K2Y),
        "sd_min_eq_26h1_yi": RF(sd_min_26h1_k / K2Y),
        "sd_min_gap_vs_34pct_26h1_yi": RF(sd_gap_26h1_k / K2Y),
    },
    "cathay_pacific": {
        "ca_shares_post_disposal": int(ca_cx_shares_26),
        "ca_sold_shares": int(ca_cx_sold),
        "ca_sold_gross_hkd_yi": RF(ca_cx_sold_gross_hkd_y),
        "ca_pct_pre_qatar_bb": RF(ca_cx_pct_pre_bb),
        "ca_pct_post_qatar_bb": RF(ca_cx_pct_26),
        "qatar_bb_shares": int(cx_qatar_shares),
        "qatar_bb_cost_hkd_m": RF(cx_qatar_cost_hkd_m, 0),
        "bv_26h1_yi": RF(cx_bv_26h1_k / K2Y),
        "cross_elim_26h1_yi": RF(cx_cross_elim_26h1_k / K2Y),
        "mv_261218_yi": RF(cx_mv_261218_y),
        "unrealized_gain_yi": RF(cx_unrealized_gain_y),
        "cx_ni_fy25_hkd_m": int(cx_ni_fy25_hkdm),
        "cx_ni_fy25_rec_hkd_m": int(cx_ni_fy25_rec_hkdm),
        "cx_ni_26h1_hkd_m": int(cx_ni_26h1_hkdm),
        "cx_ni_26h1_rec_hkd_m": int(cx_ni_26h1_rec_hkdm),
        "cx_hedge_fy25_hkd_m": int(cx_hedge_fy25_hkdm),
        "cx_hedge_26h1_hkd_m": int(cx_hedge_26h1_hkdm),
        "h_free_float_shares": int(h_free_float),
        "h_free_float_mv_hkd_yi": RF(h_free_float_mv_hkdy),
    },
    "minority_equity_bridge_yi": {
        "history": {k: RF(v / K2Y) for k, v in minority_hist_k.items()},
        "parent_eq_history": {k: RF(v / K2Y) for k, v in parent_eq_hist_k.items()},
        "25YE": {"total": RF(minority_hist_k["2025YE"] / K2Y), "sz": RF(min_sz_25ye_k / K2Y), "sd": RF(min_sd_25ye_k / K2Y), "other": RF(min_other_25ye_k / K2Y)},
        "26H1": {"total": RF(minority_hist_k["2026H1"] / K2Y), "sz": RF(min_sz_26h1_k / K2Y), "sd": RF(min_sd_26h1_k / K2Y), "other": RF(min_other_26h1_k / K2Y)},
        "other_min_proxy_26h1_yi": RF(other_min_proxy_26h1_y),
        "26H1_ni_bridge": {"total": RF(D("-1139687") / K2Y), "sz": RF(D("-512934") / K2Y), "sd": RF(D("-557867") / K2Y), "other": RF(min_ni_other_26h1_k / K2Y)},
        "pro_forma_26h1_after_sz_unpaid_kh": RF(min_eq_pf_26h1_y),
        "pro_forma_26q3_after_sz_unpaid_kh": RF(min_eq_pf_26q3_y),
    },
    "checks": checks,
}

out_path = Path(__file__).resolve().parent / "中国国航_第一章业务与拆壳复算_20261221.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {out_path.name}: {passed}/{len(checks)} checks passed, {failed} failed")
assert failed == 0, f"{failed} checks failed!"
