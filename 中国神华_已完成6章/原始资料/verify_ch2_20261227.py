# -*- coding: utf-8 -*-
"""
中国神华（601088.SH / 01088.HK）第 2 章自动化复算与口径校验脚本
主题：一体化护城河重估（铁路/港口 vs 72 GW 煤电失速、煤化工转型）与三大梦想期权审计
基准日：2026-12-24（同步收盘，A 股 51.370 元 / H 股 42.100 港元）
精度：decimal.Decimal(prec=28)
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext
from math import sqrt

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q1 = lambda x: x.quantize(D("0.1"), rounding=ROUND_HALF_UP)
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
# 模块 0：冻结市场基准日锚与股本口径（与立项 JSON / 第 1 章 JSON 完全对齐）
# ==============================================================================
a_close = D("51.370")
h_close_hkd = D("42.100")
fx_hkd_cny = D("0.85545")
h_close_cny = h_close_hkd * fx_hkd_cny  # 36.014445 元
ah_premium_pct = (a_close / h_close_cny - D("1")) * D("100")

sh_total = D("21866434304")
sh_a = D("18311952304")
sh_h = D("3554482000")
mv_all_a = sh_total * a_close / D("1e8")
mv_hybrid = (sh_a * a_close + sh_h * h_close_cny) / D("1e8")
mv_all_h_cny = sh_total * h_close_cny / D("1e8")
mv_all_h_hkd = sh_total * h_close_hkd / D("1e8")

check_eq("A/H溢价(%)", Q2(ah_premium_pct), "42.64", "0.01")
check_eq("全A总市值(亿元)", Q2(mv_all_a), "11232.79", "0.01")
check_eq("A+H混合市值(亿元)", Q2(mv_hybrid), "10686.98", "0.01")
check_eq("全H折人民币市值(亿元)", Q2(mv_all_h_cny), "7875.07", "0.01")

# ==============================================================================
# 模块 1：26H1 六大分部全景效率、内部转移抵销与 26Q3 单季精确反推
# 来源：2026H1 p.210-211（CAS），HKEX 2026H1 p.126-127（IFRS），2026Q3 p.10-12
# ==============================================================================
# 单位：亿元（由百万元/100）
segs_26h1_cas = {
    "煤炭": {"ext": D("1123.75"), "inter": D("231.95"), "cost": D("916.43"), "ebt": D("269.98"),
             "net_int": D("11.62"), "assoc": D("0.79"), "da": D("63.45"), "capex": D("62.71"),
             "assets": D("4552.40"), "liab": D("2556.47"), "ebt_25h1": D("266.63")},
    "发电": {"ext": D("523.63"), "inter": D("1.43"), "cost": D("447.60"), "ebt": D("58.04"),
             "net_int": D("9.73"), "assoc": D("2.63"), "da": D("60.29"), "capex": D("116.54"),
             "assets": D("3047.03"), "liab": D("1579.03"), "ebt_25h1": D("60.12")},
    "铁路": {"ext": D("69.47"), "inter": D("157.86"), "cost": D("137.04"), "ebt": D("76.62"),
             "net_int": D("1.44"), "assoc": D("0.00"), "da": D("27.94"), "capex": D("12.86"),
             "assets": D("1443.66"), "liab": D("501.42"), "ebt_25h1": D("70.37")},
    "港口": {"ext": D("12.49"), "inter": D("23.26"), "cost": D("17.13"), "ebt": D("15.61"),
             "net_int": D("0.48"), "assoc": D("0.01"), "da": D("4.74"), "capex": D("10.02"),
             "assets": D("234.38"), "liab": D("61.37"), "ebt_25h1": D("13.51")},
    "航运": {"ext": D("26.51"), "inter": D("26.23"), "cost": D("46.68"), "ebt": D("4.27"),
             "net_int": D("0.27"), "assoc": D("0.00"), "da": D("3.08"), "capex": D("0.01"),
             "assets": D("119.84"), "liab": D("41.11"), "ebt_25h1": D("2.82")},
    "煤化工": {"ext": D("137.53"), "inter": D("9.71"), "cost": D("104.83"), "ebt": D("21.32"),
               "net_int": D("1.69"), "assoc": D("2.53"), "da": D("13.87"), "capex": D("29.01"),
               "assets": D("771.24"), "liab": D("471.27"), "ebt_25h1": D("-3.38")},
}

unalloc_26h1 = {"ext": D("0"), "inter": D("4.36"), "cost": D("0"), "ebt": D("12.35"),
                "net_int": D("6.16"), "assoc": D("11.04"), "da": D("0.69"), "capex": D("1.75"),
                "assets": D("6210.66"), "liab": D("3171.84")}
elim_26h1 = {"ext": D("0"), "inter": D("-454.80"), "cost": D("-448.18"), "ebt": D("-3.25"),
             "net_int": D("-7.18"), "assoc": D("-0.46"), "da": D("0"), "capex": D("0"),
             "assets": D("-7170.16"), "liab": D("-4673.77")}  # note: 26H1 p.210 lists liab as negative numbers except elim positive 4673.77

# 核对合并总数
tot_ext = sum(s["ext"] for s in segs_26h1_cas.values())
tot_inter_6 = sum(s["inter"] for s in segs_26h1_cas.values())
tot_inter_all = tot_inter_6 + unalloc_26h1["inter"]
tot_rev_gross_6 = tot_ext + tot_inter_6
tot_cost_cons = sum(s["cost"] for s in segs_26h1_cas.values()) + elim_26h1["cost"]
tot_ebt_6 = sum(s["ebt"] for s in segs_26h1_cas.values())
tot_ebt_cons = tot_ebt_6 + unalloc_26h1["ebt"] + elim_26h1["ebt"]
tot_da_cons = sum(s["da"] for s in segs_26h1_cas.values()) + unalloc_26h1["da"]
tot_capex_cons = sum(s["capex"] for s in segs_26h1_cas.values()) + unalloc_26h1["capex"]
tot_assets_cons = sum(s["assets"] for s in segs_26h1_cas.values()) + unalloc_26h1["assets"] + elim_26h1["assets"]
tot_liab_cons = sum(s["liab"] for s in segs_26h1_cas.values()) + unalloc_26h1["liab"] + elim_26h1["liab"]

check_eq("26H1六分部对外收入=合并1893.38", tot_ext, "1893.38", "0.01")
check_eq("26H1六分部内部收入=450.44", tot_inter_6, "450.44", "0.01")
check_eq("26H1含未分配内部抵销=454.80", tot_inter_all, "454.80", "0.01")
check_eq("26H1合并营业成本=1221.53", tot_cost_cons, "1221.53", "0.01")
check_eq("26H1六分部EBT合计=445.84", tot_ebt_6, "445.84", "0.01")
check_eq("26H1合并利润总额=454.94", tot_ebt_cons, "454.94", "0.01")
check_eq("26H1合并D&A=174.06", tot_da_cons, "174.06", "0.01")
check_eq("26H1合并分部Capex=232.90", tot_capex_cons, "232.90", "0.01")
check_eq("26H1合并总资产=9209.05", tot_assets_cons, "9209.05", "0.01")
check_eq("26H1合并总负债=3708.74", tot_liab_cons, "3708.74", "0.01")

# 计算各分部效率指标（26H1）
seg_efficiency_26h1 = {}
for k, s in segs_26h1_cas.items():
    tot_rev = s["ext"] + s["inter"]
    gp = tot_rev - s["cost"]
    gm = gp / tot_rev * D("100")
    inter_pct = s["inter"] / tot_rev * D("100")
    net_assets = s["assets"] - s["liab"]
    ebitda = s["ebt"] + s["net_int"] + s["da"] - s["assoc"]
    ebitda_margin = ebitda / tot_rev * D("100")
    ann_pretax_roa = (s["ebt"] * D("2")) / s["assets"] * D("100")
    ann_pretax_roe = (s["ebt"] * D("2")) / net_assets * D("100")
    capex_share = s["capex"] / tot_capex_cons * D("100")
    capex_to_da = s["capex"] / s["da"]
    ebt_yoy = (s["ebt"] / s["ebt_25h1"] - D("1")) * D("100") if s["ebt_25h1"] > 0 else None
    seg_efficiency_26h1[k] = {
        "tot_rev_yi": str(Q2(tot_rev)),
        "ext_rev_yi": str(Q2(s["ext"])),
        "inter_rev_yi": str(Q2(s["inter"])),
        "inter_pct": str(Q2(inter_pct)),
        "gp_yi": str(Q2(gp)),
        "gm_pct": str(Q2(gm)),
        "ebt_yi": str(Q2(s["ebt"])),
        "ebt_share_6seg_pct": str(Q2(s["ebt"] / tot_ebt_6 * D("100"))),
        "ebitda_yi": str(Q2(ebitda)),
        "ebitda_margin_pct": str(Q2(ebitda_margin)),
        "net_assets_yi": str(Q2(net_assets)),
        "ann_pretax_roa_pct": str(Q2(ann_pretax_roa)),
        "ann_pretax_roe_pct": str(Q2(ann_pretax_roe)),
        "capex_yi": str(Q2(s["capex"])),
        "capex_share_pct": str(Q2(capex_share)),
        "capex_to_da_x": str(Q2(capex_to_da)),
        "ebt_yoy_pct": str(Q2(ebt_yoy)) if ebt_yoy is not None else "扭亏",
    }

check_eq("26H1发电Capex占总Capex(%)", seg_efficiency_26h1["发电"]["capex_share_pct"], "50.04", "0.01")
check_eq("26H1铁路内部收入占比(%)", seg_efficiency_26h1["铁路"]["inter_pct"], "69.44", "0.01")
check_eq("26H1铁路Capex/D&A(倍)", seg_efficiency_26h1["铁路"]["capex_to_da_x"], "0.46", "0.01")
check_eq("26H1港口EBITDA率(%)", seg_efficiency_26h1["港口"]["ebitda_margin_pct"], "58.24", "0.02")
check_eq("26H1发电年化税前ROE(%)", seg_efficiency_26h1["发电"]["ann_pretax_roe_pct"], "7.91", "0.02")
check_eq("26H1铁路年化税前ROE(%)", seg_efficiency_26h1["铁路"]["ann_pretax_roe_pct"], "16.26", "0.02")
check_eq("26H1港口年化税前ROE(%)", seg_efficiency_26h1["港口"]["ann_pretax_roe_pct"], "18.05", "0.02")
check_eq("26H1铁路+港口Capex占总Capex(%)", Q2((segs_26h1_cas["铁路"]["capex"] + segs_26h1_cas["港口"]["capex"]) / tot_capex_cons * D("100")), "9.82", "0.01")

# 9M26 & 26Q3 单季反推（9M - H1）
# 来源：26Q3 p.10-12 及 26H1 p.25-34, 210
segs_9m = {
    "煤炭": {"rev_26": D("2111.40"), "cost_26": D("1438.42"), "ebt_26": D("415.24"),
             "rev_25": D("1980.02"), "cost_25": D("1351.58"), "ebt_25": D("389.43"),
             "h1_rev_26": D("1355.70"), "h1_cost_26": D("916.43"), "h1_ebt_26": D("269.98"),
             "h1_rev_25": D("1278.14"), "h1_cost_25": D("852.32"), "h1_ebt_25": D("266.63")},
    "发电": {"rev_26": D("824.10"), "cost_26": D("713.80"), "ebt_26": D("78.35"),
             "rev_25": D("792.97"), "cost_25": D("647.58"), "ebt_25": D("115.04"),
             "h1_rev_26": D("525.06"), "h1_cost_26": D("447.60"), "h1_ebt_26": D("58.04"),
             "h1_rev_25": D("502.31"), "h1_cost_25": D("425.83"), "h1_ebt_25": D("60.12")},
    "铁路": {"rev_26": D("339.48"), "cost_26": D("206.07"), "ebt_26": D("111.83"),
             "rev_25": D("327.65"), "cost_25": D("201.46"), "ebt_25": D("103.07"),
             "h1_rev_26": D("227.33"), "h1_cost_26": D("137.04"), "h1_ebt_26": D("76.62"),
             "h1_rev_25": D("214.34"), "h1_cost_25": D("127.95"), "h1_ebt_25": D("70.37")},
    "港口": {"rev_26": D("52.23"), "cost_26": D("26.21"), "ebt_26": D("21.62"),
             "rev_25": D("53.71"), "cost_25": D("26.44"), "ebt_25": D("22.45"),
             "h1_rev_26": D("35.75"), "h1_cost_26": D("17.13"), "h1_ebt_26": D("15.61"),
             "h1_rev_25": D("35.19"), "h1_cost_25": D("18.31"), "h1_ebt_25": D("13.51")},
    "航运": {"rev_26": D("77.77"), "cost_26": D("69.30"), "ebt_26": D("5.72"),
             "rev_25": D("64.19"), "cost_25": D("56.20"), "ebt_25": D("4.80"),
             "h1_rev_26": D("52.74"), "h1_cost_26": D("46.68"), "h1_ebt_26": D("4.27"),
             "h1_rev_25": D("39.63"), "h1_cost_25": D("34.52"), "h1_ebt_25": D("2.82")},
    "煤化工": {"rev_26": D("237.39"), "cost_26": D("170.56"), "ebt_26": D("31.01"),
               "rev_25": D("158.21"), "cost_25": D("146.08"), "ebt_25": D("-9.18"),
               "h1_rev_26": D("147.24"), "h1_cost_26": D("104.83"), "h1_ebt_26": D("21.32"),
               "h1_rev_25": D("111.32"), "h1_cost_25": D("100.75"), "h1_ebt_25": D("-3.38")},
}

q3_derived = {}
for k, d in segs_9m.items():
    r26 = d["rev_26"] - d["h1_rev_26"]
    c26 = d["cost_26"] - d["h1_cost_26"]
    gp26 = r26 - c26
    gm26 = gp26 / r26 * D("100")
    ebt26 = d["ebt_26"] - d["h1_ebt_26"]

    r25 = d["rev_25"] - d["h1_rev_25"]
    c25 = d["cost_25"] - d["h1_cost_25"]
    gp25 = r25 - c25
    gm25 = gp25 / r25 * D("100")
    ebt25 = d["ebt_25"] - d["h1_ebt_25"]

    ebt_yoy = (ebt26 / ebt25 - D("1")) * D("100") if ebt25 > 0 else None
    q3_derived[k] = {
        "q3_26_rev_yi": str(Q2(r26)),
        "q3_26_gp_yi": str(Q2(gp26)),
        "q3_26_gm_pct": str(Q2(gm26)),
        "q3_26_ebt_yi": str(Q2(ebt26)),
        "q3_25_rev_yi": str(Q2(r25)),
        "q3_25_gp_yi": str(Q2(gp25)),
        "q3_25_gm_pct": str(Q2(gm25)),
        "q3_25_ebt_yi": str(Q2(ebt25)),
        "q3_ebt_yoy_pct": str(Q2(ebt_yoy)) if ebt_yoy is not None else "扭亏",
        "q3_gm_chg_pp": str(Q2(gm26 - gm25)),
    }

check_eq("26Q3发电单季EBT(亿元)", q3_derived["发电"]["q3_26_ebt_yi"], "20.31", "0.01")
check_eq("25Q3重述发电单季EBT(亿元)", q3_derived["发电"]["q3_25_ebt_yi"], "54.92", "0.01")
check_eq("26Q3发电单季EBT同比(%)", q3_derived["发电"]["q3_ebt_yoy_pct"], "-63.02", "0.05")
check_eq("26Q3发电单季毛利率(%)", q3_derived["发电"]["q3_26_gm_pct"], "11.00", "0.05")
check_eq("25Q3重述发电单季毛利率(%)", q3_derived["发电"]["q3_25_gm_pct"], "23.71", "0.05")
check_eq("26Q3煤化工单季EBT(亿元)", q3_derived["煤化工"]["q3_26_ebt_yi"], "9.69", "0.01")

# 反推 26Q3 vs 25Q3(重述) 单季售电单位成本（元/MWh）
# 26H1 售电 128.08 TWh @ 335.5 元/MWh；9M26 售电 203.68 TWh @ 337.5 元/MWh；26Q3 售电 75.60 TWh
# 25H1(重) 售电 121.37 TWh @ 336.1 元/MWh；9M25(重) 售电 199.25 TWh @ 312.1 元/MWh；25Q3(重) 售电 77.88 TWh
cost_power_9m26 = D("203.68") * D("337.5")
cost_power_h1_26 = D("128.08") * D("335.5")
cost_power_q3_26 = cost_power_9m26 - cost_power_h1_26
unit_cost_q3_26 = cost_power_q3_26 / D("75.60")

cost_power_9m25 = D("199.25") * D("312.1")
cost_power_h1_25 = D("121.37") * D("336.1")
cost_power_q3_25 = cost_power_9m25 - cost_power_h1_25
unit_cost_q3_25 = cost_power_q3_25 / D("77.88")
unit_cost_q3_yoy = (unit_cost_q3_26 / unit_cost_q3_25 - D("1")) * D("100")

check_eq("26Q3单季单位售电成本(元/MWh)", Q1(unit_cost_q3_26), "340.9", "0.2")
check_eq("25Q3重述单季单位售电成本(元/MWh)", Q1(unit_cost_q3_25), "274.7", "0.2")
check_eq("26Q3单季单位售电成本同比(%)", Q1(unit_cost_q3_yoy), "24.1", "0.2")

# ==============================================================================
# 模块 2：跨周期抗波动“稳压系数”实证（神华 vs 中煤能源 / 新集能源 / 华阳股份）
# 来源：神华 23AR/24AR摘要/25AR摘要/26Q3；中煤立项；新集立项；华阳业务结构与26Q3
# ==============================================================================
def sample_std(vals):
    n = len(vals)
    mean = sum(vals) / D(n)
    var = sum((x - mean) ** 2 for x in vals) / D(n - 1)
    return D(str(sqrt(float(var))))

peers_volatility = {
    "中国神华(一体化龙头)": {
        "gm_pct": [D("35.90"), D("34.10"), D("35.08"), D("34.99")],  # FY23原, FY24重杭锦, FY25原, 9M26重11标的
        "np_yoy_pct": [D("-14.3"), D("-1.7"), D("-5.3"), D("3.8")],  # FY23(-14.3% 23AR p7), FY24(-1.7% 24AR摘要 p8), FY25(-5.3% 25AR摘要 p8), 9M26重(+3.8%)
    },
    "中煤能源(煤电化一体)": {
        "gm_pct": [D("25.07"), D("24.86"), D("27.49"), D("27.28")],
        "np_yoy_pct": [D("7.0"), D("-1.3"), D("-7.3"), D("2.1")],   # FY23(+7.0% 23AR p7), FY24((192.86/195.34-1)=-1.3%), FY25(-7.3%), 9M26(+2.1%)
    },
    "新集能源(坑口煤电一体)": {
        "gm_pct": [D("39.66"), D("42.73"), D("40.02"), D("33.04")],
        "np_yoy_pct": [D("2.2"), D("13.4"), D("-10.7"), D("18.3")],  # FY23约+2.2%, FY24(23.93/21.09-1=+13.4%), FY25(21.36/23.93-1=-10.7%), 9M26(17.47/14.77-1=+18.3%)
    },
    "华阳股份(纯无烟煤+新材)": {
        "gm_pct": [D("44.90"), D("34.43"), D("39.45"), D("43.02")],  # FY23(128.05/285.18), FY24(86.28/250.60), FY25(84.60/214.44), 9M26((161.69-92.13)/161.69)
        "np_yoy_pct": [D("-26.3"), D("-57.0"), D("-23.5"), D("49.7")],  # FY23(51.79/70.24-1=-26.3%), FY24(22.25/51.79-1=-57.0%), FY25(17.03/22.25-1=-23.5%), 9M26(+49.7%)
    },
}

vol_summary = {}
for name, d in peers_volatility.items():
    gm_range = max(d["gm_pct"]) - min(d["gm_pct"])
    gm_std = sample_std(d["gm_pct"])
    np_range = max(d["np_yoy_pct"]) - min(d["np_yoy_pct"])
    np_std = sample_std(d["np_yoy_pct"])
    vol_summary[name] = {
        "gm_series": [str(x) for x in d["gm_pct"]],
        "gm_range_pp": str(Q2(gm_range)),
        "gm_std_pp": str(Q2(gm_std)),
        "np_yoy_series": [str(x) for x in d["np_yoy_pct"]],
        "np_yoy_range_pp": str(Q2(np_range)),
        "np_yoy_std_pp": str(Q2(np_std)),
    }

check_eq("神华FY23-9M26毛利率极差(pp)", vol_summary["中国神华(一体化龙头)"]["gm_range_pp"], "1.80", "0.02")
check_eq("华阳FY23-9M26毛利率极差(pp)", vol_summary["华阳股份(纯无烟煤+新材)"]["gm_range_pp"], "10.47", "0.05")
check_eq("神华FY23-9M26归母净利增速振幅(pp)", vol_summary["中国神华(一体化龙头)"]["np_yoy_range_pp"], "18.10", "0.10")
check_eq("华阳FY23-9M26归母净利增速振幅(pp)", vol_summary["华阳股份(纯无烟煤+新材)"]["np_yoy_range_pp"], "106.70", "0.10")

# ==============================================================================
# 模块 3：运输板块（铁路/港口/航运）少数股东截留与单位经济性
# 来源：26H1 p.31-33, p.38-39, p.185, p.210
# ==============================================================================
# 朔黄铁路(53%控股, 47% MI), 黄骅港务(70%控股, 30% MI), 远海航运(51%控股, 49% MI)
transport_subs_26h1 = {
    "朔黄铁路": {"parent_pct": D("53"), "mi_pct": D("47"), "rev": D("117.11"), "np": D("37.14"),
                 "mi_np": D("17.56"), "eq_tot": D("414.88"), "mi_eq": D("203.09")},
    "黄骅港务": {"parent_pct": D("70"), "mi_pct": D("30"), "rev": D("26.67"), "np": D("9.79"),
                 "mi_np": D("2.96"), "eq_tot": D("135.91"), "mi_eq": D("42.36")},
    "远海航运": {"parent_pct": D("51"), "mi_pct": D("49"), "rev": D("20.84"), "np": D("1.72"),
                 "mi_np": D("0.84"), "eq_tot": D("70.26"), "mi_eq": D("34.42")},
}

mi_transport_26h1 = sum(x["mi_np"] for x in transport_subs_26h1.values())  # 21.36 亿
# 26H1 运输三板块 EBT = 76.62 + 15.61 + 4.27 = 96.50 亿；按约 21.9% 实际税率折合并净利约 75.35 亿
transport_ebt_26h1 = D("76.62") + D("15.61") + D("4.27")
est_transport_np_26h1 = transport_ebt_26h1 * (D("1") - D("0.219"))  # ~75.37 亿
est_transport_mi_ratio = mi_transport_26h1 / est_transport_np_26h1 * D("100")

# 铁路单位经济性 (26H1)
rail_vol_26h1_btkm = D("163.2")
rail_unit_rev_26h1 = D("227.33") / rail_vol_26h1_btkm / D("10")  # 亿元 / 十亿吨公里 -> 元/吨公里需除以10 (1亿=0.1十亿)
rail_main_cost_26h1 = D("131.71")
rail_unit_cost_disclosed = D("0.081")  # 131.71 / 163.2 / 10 = 0.0807 -> 0.081 元/吨公里
rail_ext_rev_yoy = (D("69.47") / D("56.62") - D("1")) * D("100")  # +22.70%

check_eq("26H1三大运输非全资子公司少数股东损益(亿元)", mi_transport_26h1, "21.36", "0.01")
check_eq("26H1运输板块EBT(亿元)", transport_ebt_26h1, "96.50", "0.01")
check_eq("26H1铁路主营单位成本验算(元/吨公里)", Q3(rail_main_cost_26h1 / rail_vol_26h1_btkm / D("10")), "0.081", "0.001")
check_eq("26H1铁路外部运输收入同比(%)", Q2(rail_ext_rev_yoy), "22.70", "0.02")

# ==============================================================================
# 模块 4：72.08 GW 煤电容量电价防线拆解与 4×4 条件敏感性矩阵 A
# 来源：26H1 p.26-30, 26Q3 p.10-12
# ==============================================================================
# 26H1 发电总售电 128.08 TWh (燃煤 123.87 TWh)，发电分部总营收 525.06 亿，毛利 77.46 亿，EBT 58.04 亿
# 26H1 容量电费收入 52.0 亿(含税)，获得率 98.6%；辅助服务收入 3.6 亿(含税)
cap_rev_incl_tax_26h1 = D("52.00")
anc_rev_incl_tax_26h1 = D("3.60")
vat_power = D("1.13")
cap_rev_ex_tax_26h1 = cap_rev_incl_tax_26h1 / vat_power      # 46.02 亿
anc_rev_ex_tax_26h1 = anc_rev_incl_tax_26h1 / vat_power      # 3.19 亿
policy_rev_ex_tax_26h1 = cap_rev_ex_tax_26h1 + anc_rev_ex_tax_26h1  # 49.20 亿

power_gp_26h1 = D("525.06") - D("447.60")  # 77.46 亿
power_ebt_26h1 = D("58.04")
policy_share_of_gp = policy_rev_ex_tax_26h1 / power_gp_26h1 * D("100")
policy_share_of_ebt = policy_rev_ex_tax_26h1 / power_ebt_26h1 * D("100")
pure_energy_ebt_26h1 = power_ebt_26h1 - policy_rev_ex_tax_26h1  # 8.84 亿

# 26H1 燃煤发电燃煤单位成本 vs 售电价拆分：
# 26H1 燃煤售电 123.87 TWh，燃煤售电收入 474.09 亿（含容量电费与售热），燃料及动力成本 295.47 亿（占比 71.8%）
# 燃煤折旧+人工+修理+其他 = 411.83 - 295.47 = 116.36 亿（半年）；折算度电燃料 238.5 元/MWh，度电非燃料固定成本 93.9 元/MWh
coal_power_fuel_26h1 = D("295.47")
coal_power_nonfuel_26h1 = D("411.83") - coal_power_fuel_26h1  # 116.36 亿
coal_power_sold_26h1 = D("123.87")  # TWh
unit_fuel_26h1 = coal_power_fuel_26h1 * D("100") / coal_power_sold_26h1  # 238.53 元/MWh
unit_nonfuel_26h1 = coal_power_nonfuel_26h1 * D("100") / coal_power_sold_26h1  # 93.94 元/MWh
# 燃煤售电均价 367 元/MWh（仅电量口径约 367 - 46.02*100/123.87 = 329.8 元/MWh -> 纯电量点火价差约 329.8 - 238.5 = 91.3 元/MWh）
implied_energy_tariff_26h1 = D("367") - cap_rev_ex_tax_26h1 * D("100") / coal_power_sold_26h1
implied_spark_spread_26h1 = implied_energy_tariff_26h1 - unit_fuel_26h1

check_eq("26H1不含税容量+辅助服务收入(亿元)", Q2(policy_rev_ex_tax_26h1), "49.20", "0.02")
check_eq("26H1容量+辅助占发电分部EBT(%)", Q2(policy_share_of_ebt), "84.77", "0.05")
check_eq("26H1剔除容量+辅助后纯电量EBT(亿元)", Q2(pure_energy_ebt_26h1), "8.84", "0.02")
check_eq("26H1燃煤度电燃料成本(元/MWh)", Q1(unit_fuel_26h1), "238.5", "0.1")

# 矩阵 A（4×4 条件敏感性）：66.96 GW 燃煤装机年度煤电 EBT 与税前 ROE（分母：发电分部 26H1 净资产 1,468.00 亿）
# 校准参数（【条件测算】）：
# - 燃煤装机 66.958 GW，厂用电率 5.32% -> 上网系数 0.9468
# - 年不含税容量+辅助电费：以 66.96 GW 按 26H1 年化约 100 亿元（~150 元/kW·年不含税）
# - 燃煤电厂非燃料固定营业成本（折旧+人工+修理+其他）+ 净财务与分部三费 - 联营及非煤小水风光/燃气净贡献：
#   26H1 非燃料成本 116.36*2 = 232.7 亿 + 分部期费及净利息约 40 亿 - 联营/气电/新能源微利约 10 亿 ≈ 263 亿元/年固定扣除
# 校准验算：若全年利用小时 4,200 h (上网 266.2 TWh)，纯电量点火价差 95 元/MWh -> 266.2*0.95 + 100 - 263 = 90 亿（接近 26H1 年化 116 亿与 9M26 年化 104 亿区间中枢）
coal_cap_gw = D("66.958")
aux_loss_factor = D("1") - D("0.0532")  # 0.9468
annual_cap_policy_yi = D("100.0")
annual_fixed_deduct_yi = D("263.0")
power_net_assets_yi = D("1468.00")

hours_list = [D("3600"), D("4000"), D("4400"), D("4800")]
spreads_list = [D("80"), D("100"), D("120"), D("140")]  # 纯电量电价 - 度电燃料成本 (元/MWh)
matrix_a_power = []
for h in hours_list:
    row = {"util_hours": str(h), "cells": []}
    sold_twh = coal_cap_gw * h * aux_loss_factor / D("1000")
    for sp in spreads_list:
        ebt = sold_twh * sp / D("100") + annual_cap_policy_yi - annual_fixed_deduct_yi
        pretax_roe = ebt / power_net_assets_yi * D("100")
        row["cells"].append({
            "spark_spread_yuan_mwh": str(sp),
            "sold_twh": str(Q1(sold_twh)),
            "ebt_yi": str(Q1(ebt)),
            "pretax_roe_pct": str(Q2(pretax_roe)),
        })
    matrix_a_power.append(row)

# ==============================================================================
# 模块 5：煤化工巨额在建资本开支汇总、准东煤制气盈亏平衡与 4×4 矩阵 B
# 来源：26H1 p.34-35, 149-150；26Q3 p.8, 12；11月运营数据；新疆煤制气收购公告
# ==============================================================================
# 煤化工三大在建巨头预算（亿元）
capex_chem_projects = {
    "包头煤化工煤制烯烃升级示范项目": {"budget": D("171.51"), "invested_26h1": D("49.85"), "pct": "29%"},
    "陕西榆林循环经济煤炭综合利用项目(二阶段)": {"budget": D("798.36"), "invested_26h1": D("14.78"), "pct": "2%"},
    "新疆准东20亿方/年煤制天然气项目(100%口径)": {"budget": D("150.77"), "invested_26q1": D("17.75"), "pct": "11.8%"},
}
chem_big3_budget = sum(x["budget"] for x in capex_chem_projects.values())
chem_big3_invested = D("49.85") + D("14.78") + D("17.75")
chem_big3_rem = chem_big3_budget - chem_big3_invested
pga_budget = D("14.93")  # 榆林化工 PGA 可降解塑料 (已投 11.95 亿, 80%)

check_eq("三大煤化工在建总预算(亿元)", chem_big3_budget, "1120.64", "0.01")
check_eq("三大煤化工剩余待投资本开支(亿元)", chem_big3_rem, "1038.26", "0.01")

# 准东 20 亿方/年煤制气单方完全成本测算（【条件测算】）
# 总投 150.77 亿：假设 30% 资本金 + 70% 贷款（105.54 亿 @ 2.8% 年息 = 2.96 亿/年），20 年直线折旧（145 亿可折旧资产 -> 7.25 亿/年），
# 满产 20 亿方/年 -> 折旧 0.363 元/方 + 利息 0.148 元/方 = 资本成本 0.511 元/方；
# 煤炭消耗约 3.2 kg/方（新疆坑口煤 180 元/t -> 0.576 元/方）+ 水电人工维修运维 ~0.45 元/方 -> 完全成本 ~1.54 元/方（不含管输费）
sng_capex = D("150.77")
sng_dep_per_m3 = (sng_capex * D("0.96") / D("20")) / D("20")  # ~0.362 元/方
sng_int_per_m3 = (sng_capex * D("0.70") * D("0.028")) / D("20")  # ~0.148 元/方
sng_coal_per_m3 = D("3.2") * D("180") / D("1000")  # 0.576 元/方
sng_om_per_m3 = D("0.45")
sng_full_cost_per_m3 = sng_dep_per_m3 + sng_int_per_m3 + sng_coal_per_m3 + sng_om_per_m3

check_eq("准东煤制气单方完全成本估算(元/方)", Q2(sng_full_cost_per_m3), "1.54", "0.02")

# 26H1 煤化工四大产品线收入/毛利校对 (26H1 p.35)
chem_26h1_products = {
    "聚烯烃": {"rev": D("81.05"), "cost": D("55.79"), "gp": D("25.26"), "gm": D("31.2")},
    "油品": {"rev": D("31.09"), "cost": D("21.28"), "gp": D("9.81"), "gm": D("31.6")},
    "甲醇": {"rev": D("7.64"), "cost": D("6.31"), "gp": D("1.33"), "gm": D("17.4")},
    "乙二醇": {"rev": D("5.82"), "cost": D("4.32"), "gp": D("1.50"), "gm": D("25.8")},
}
chem_4prod_gp = sum(x["gp"] for x in chem_26h1_products.values())  # 37.90 亿（占分部毛利 42.41 亿的 89.4%）
check_eq("26H1煤化工四大主产品毛利之和(亿元)", chem_4prod_gp, "37.90", "0.01")
chem_gp_delta_26h1 = (D("147.24") - D("104.83")) - (D("111.32") - D("100.75"))
oil_gp_delta_26h1 = D("9.81") - D("-7.56")
check_eq("26H1油品毛利增量占煤化工毛利增量(%)", Q2(oil_gp_delta_26h1 / chem_gp_delta_26h1 * D("100")), "54.55", "0.02")

# 矩阵 B（4×4 条件敏感性）：现有煤化工稳态体量（188 万t 聚烯烃 + 108 万t 煤制油，折等效化工品约 300 万吨/年，年耗煤约 2,000 万吨/年；9M26 分部年化 EBT = 41.35 亿）
# 变量：原料煤综合成本（200 / 260 / 320 / 380 元/t） × 油价锚定产品综合均价情景（Brent 55 / 70 / 85 / 100 USD/bbl）
# 校准逻辑：26H1 内部煤化工耗煤均价 340 元/t（8.9/10.2 Mt 内部采购，综合耗煤成本约 320–340 元/t），Brent ~70-75 USD 对应稳态年化 EBT ~35–42 亿
# 设定：等效 300 万吨主产品基座 + 年耗煤 2,000 万吨（每吨煤价涨 60 元 -> 成本增 12.0 亿元）；油价每升 15 USD 对应全产品综合售价增收约 16% -> 毛利增约 28 亿元
coal_feed_prices = [D("200"), D("260"), D("320"), D("380")]
brent_anchors = [
    {"brent": "55", "label": "55美元(低油价红海)", "rev_adj_yi": D("-32.0")},
    {"brent": "70", "label": "70美元(当前基准)", "rev_adj_yi": D("0.0")},
    {"brent": "85", "label": "85美元(温和景气)", "rev_adj_yi": D("28.0")},
    {"brent": "100", "label": "100美元(高油价红利)", "rev_adj_yi": D("56.0")},
]
base_chem_ebt_yi = D("38.0")  # 对应煤价 320 元/t + Brent 70 USD/bbl 稳态校准锚（9M26 年化 41.35 亿）
chem_net_assets_yi = D("299.97")  # 771.24 - 471.27

matrix_b_chem = []
for cp in coal_feed_prices:
    row = {"coal_price_yuan_t": str(cp), "cells": []}
    coal_cost_diff = (cp - D("320")) * D("0.20")  # 2,000 万吨 * (cp - 320) / 1e4 亿元
    for b in brent_anchors:
        ebt = base_chem_ebt_yi + b["rev_adj_yi"] - coal_cost_diff
        pretax_roe = ebt / chem_net_assets_yi * D("100")
        row["cells"].append({
            "brent_usd": b["brent"],
            "ebt_yi": str(Q1(ebt)),
            "pretax_roe_pct": str(Q2(pretax_roe)),
        })
    matrix_b_chem.append(row)

# ==============================================================================
# 模块 6：三大梦想期权条件价值分层量化与 H 股 10% 回购反直觉校验
# ==============================================================================
# 期权 1：新街一二井(1,600 万t, 总投 118.71+150.42 = 269.13 亿, 进9%-12%) + 塔然高勒(1,000 万t, 预算 91.71 亿, 原值 32.90 亿已减值 18.38 亿) + 12 标的协同
taran_gross = D("32.90")
taran_imp = D("18.38")
taran_imp_pct = taran_imp / taran_gross * D("100")
check_eq("塔然高勒累计减值率(%)", Q2(taran_imp_pct), "55.87", "0.02")

# 期权 3：H 股 10% 回购授权测算（2025 AGM 已授 10% H股回购，现 H 股 3,554,482,000 股，10% = 355,448,200 股）
# 若按 2026-12-24 H 股收盘 HK$42.100（折 36.014445 元）满额回购并注销 3.5545 亿股：
buyback_h_shares = sh_h * D("0.10")
buyback_cost_hkd_yi = buyback_h_shares * h_close_hkd / D("1e8")
buyback_cost_cny_yi = buyback_h_shares * h_close_cny / D("1e8")
sh_after_bb = sh_total - buyback_h_shares
share_reduction_pct = (sh_after_bb / sh_total - D("1")) * D("100")
eps_accretion_gross_pct = (sh_total / sh_after_bb - D("1")) * D("100")  # 未扣利息成本

# 若以税后 2.2% 债务融资（税前 2.8% * (1 - 21.6%)）完成回购：
net_income_anchor = D("592.04")  # 轨道 B 年化 CAS 归母
bv_proforma = D("4503.23")  # 26Q3 4445.69 + 12月配售净额 57.54
eps_before = net_income_anchor / (sh_total / D("1e8"))
bvps_before = bv_proforma / (sh_total / D("1e8"))

after_tax_int_cost = buyback_cost_cny_yi * D("0.022")
eps_after_debt = (net_income_anchor - after_tax_int_cost) / (sh_after_bb / D("1e8"))
eps_net_accretion_pct = (eps_after_debt / eps_before - D("1")) * D("100")

bvps_after = (bv_proforma - buyback_cost_cny_yi) / (sh_after_bb / D("1e8"))
bvps_chg_pct = (bvps_after / bvps_before - D("1")) * D("100")

# 对比 12-01 闪电配售 1.77 亿股 @ HK$38.10（净募 57.54 亿，稀释 -0.81%）
h_place_shares = D("177000000")
h_place_net_cny = D("57.54")
h_place_price_cny = D("38.10") * fx_hkd_cny  # 32.5926 元

check_eq("10% H股回购耗资(亿港元)", Q2(buyback_cost_hkd_yi), "149.64", "0.02")
check_eq("10% H股回购耗资(亿元人民币)", Q2(buyback_cost_cny_yi), "128.01", "0.02")
check_eq("H股回购后总股本变动(%)", Q2(share_reduction_pct), "-1.63", "0.01")
check_eq("H股回购(举债2.2%税后成本)净增厚EPS(%)", Q2(eps_net_accretion_pct), "1.17", "0.02")
check_eq("H股回购(PB=1.75x>1)对BVPS反直觉稀释(%)", Q2(bvps_chg_pct), "-1.24", "0.02")

# ==============================================================================
# 输出与校验汇总
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = [c for c in checks if not c["ok"]]

out = {
    "meta": {
        "chapter": "第2章：一体化护城河重估（铁路/港口 vs 72 GW 煤电失速、煤化工转型）与三大梦想期权审计",
        "freeze_date": "2026-12-24",
        "a_close_cny": str(a_close),
        "h_close_hkd": str(h_close_hkd),
        "h_close_cny": str(Q4(h_close_cny)),
        "ah_premium_pct": str(Q2(ah_premium_pct)),
        "total_shares": str(sh_total),
        "checks_passed": passed,
        "checks_total": len(checks),
        "checks_failed": len(failed),
    },
    "module1_segment_efficiency_26h1": seg_efficiency_26h1,
    "module1_q3_derived": {
        "segments_q3": q3_derived,
        "unit_power_cost_q3_26": str(Q1(unit_cost_q3_26)),
        "unit_power_cost_q3_25_restated": str(Q1(unit_cost_q3_25)),
        "unit_power_cost_q3_yoy_pct": str(Q1(unit_cost_q3_yoy)),
    },
    "module2_peer_volatility": vol_summary,
    "module3_transport_economics": {
        "mi_top3_transport_26h1_yi": str(mi_transport_26h1),
        "transport_ebt_26h1_yi": str(transport_ebt_26h1),
        "est_transport_mi_ratio_pct": str(Q2(est_transport_mi_ratio)),
        "rail_unit_rev_26h1": str(Q3(rail_unit_rev_26h1)),
        "rail_unit_cost_26h1": str(rail_unit_cost_disclosed),
        "rail_ext_rev_yoy_pct": str(Q2(rail_ext_rev_yoy)),
    },
    "module4_power_audit": {
        "cap_rev_ex_tax_26h1_yi": str(Q2(cap_rev_ex_tax_26h1)),
        "anc_rev_ex_tax_26h1_yi": str(Q2(anc_rev_ex_tax_26h1)),
        "policy_rev_ex_tax_26h1_yi": str(Q2(policy_rev_ex_tax_26h1)),
        "policy_share_of_gp_pct": str(Q2(policy_share_of_gp)),
        "policy_share_of_ebt_pct": str(Q2(policy_share_of_ebt)),
        "pure_energy_ebt_26h1_yi": str(Q2(pure_energy_ebt_26h1)),
        "unit_fuel_26h1_yuan_mwh": str(Q1(unit_fuel_26h1)),
        "unit_nonfuel_26h1_yuan_mwh": str(Q1(unit_nonfuel_26h1)),
        "implied_spark_spread_26h1_yuan_mwh": str(Q1(implied_spark_spread_26h1)),
        "matrix_a_power_4x4": matrix_a_power,
    },
    "module5_chem_audit": {
        "big3_capex_budget_yi": str(chem_big3_budget),
        "big3_capex_invested_yi": str(chem_big3_invested),
        "big3_capex_remaining_yi": str(chem_big3_rem),
        "pga_budget_yi": str(pga_budget),
        "sng_full_cost_est_yuan_m3": str(Q2(sng_full_cost_per_m3)),
        "chem_4prod_gp_26h1_yi": str(chem_4prod_gp),
        "matrix_b_chem_4x4": matrix_b_chem,
    },
    "module6_dream_options": {
        "taran_impairment_pct": str(Q2(taran_imp_pct)),
        "h_buyback_10pct_shares": str(buyback_h_shares),
        "h_buyback_cost_hkd_yi": str(Q2(buyback_cost_hkd_yi)),
        "h_buyback_cost_cny_yi": str(Q2(buyback_cost_cny_yi)),
        "eps_gross_accretion_pct": str(Q2(eps_accretion_gross_pct)),
        "eps_net_accretion_with_debt_pct": str(Q2(eps_net_accretion_pct)),
        "bvps_dilution_pct": str(Q2(bvps_chg_pct)),
        "h_place_price_cny": str(Q2(h_place_price_cny)),
    },
    "checks": checks,
}

out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "中国神华_第二章一体化护城河与期权复算_20261227.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Checks: {passed}/{len(checks)} PASSED, {len(failed)} FAILED")
for f_item in failed:
    print("FAIL:", f_item)
