#!/usr/bin/env python3
"""
新集能源（601918.SH）立项阶段 28 位 Decimal 零残差复算脚本。
基准截面：2026-12-18 全日收盘（10.56 元/股，2,590,541,800 股，零库存股/零永续债/零可转债）。
严守四组口径隔离：账面货币资金 vs 扣矿山恢复治理专户真自由现金；
煤炭单矿（刘庄） vs 煤电 250 亿资产池；报表折旧 vs 58.2 亿沉陷长期待摊；市值 vs 穿透 EV。
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")

assertions = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0.01")):
    diff = abs(lhs - rhs)
    ok = diff <= tol
    assertions.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    assert ok, f"ASSERTION FAILED [{name}]: lhs={lhs} rhs={rhs} diff={diff} > tol={tol}"


def check_true(name: str, cond: bool, detail: str = ""):
    assertions.append({
        "name": name,
        "detail": detail,
        "passed": bool(cond),
    })
    assert cond, f"ASSERTION FAILED [{name}]: {detail}"


def q2(x: Decimal) -> Decimal:
    return x.quantize(D("0.01"))


def q4(x: Decimal) -> Decimal:
    return x.quantize(D("0.0001"))


# =====================================================================
# 1. 2026-12-18 截面市场、股本与同业静态快照
# =====================================================================
close_price = D("10.56")
total_shares = D("2590541800")
treasury_shares = D("0")
market_cap = q2(close_price * total_shares)
market_cap_yi = q4(market_cap / YI)

# 不复权 52 周日线区间（2025-12-18 至 2026-12-18，243 交易日）
high_52w = D("12.16")   # 2026-06-02
low_52w = D("6.56")     # 2025-12-30
rebound_from_low_pct = q2((close_price / low_52w - D("1")) * D("100"))
drawdown_from_high_pct = q2((close_price / high_52w - D("1")) * D("100"))

# 2026Q3 期末资产负债与权益锚
total_assets_26q3 = D("57405867483.75")
total_liab_26q3 = D("36267087227.29")
equity_26q3 = D("18407650011.53")
minority_eq_26q3 = D("2731130244.93")
total_eq_26q3 = D("21138780256.46")
check("26Q3 资产 == 负债 + 所有者权益", total_assets_26q3, total_liab_26q3 + total_eq_26q3)
check("26Q3 所有者权益 == 归母 + 少数", total_eq_26q3, equity_26q3 + minority_eq_26q3)

bvps_26q3 = q4(equity_26q3 / total_shares)
pb_26q3 = q4(close_price / bvps_26q3)
debt_ratio_26q3_pct = q2(total_liab_26q3 / total_assets_26q3 * D("100"))
check("市值/归母净资产 == PB", q4(market_cap / equity_26q3), pb_26q3, D("0.0002"))

# 2025YE / 2026H1 / 2026Q3 关键对比锚
equity_25ye = D("16960575516.25")
total_assets_25ye = D("53034803860.03")
total_liab_25ye = D("33691640882.62")
debt_ratio_25ye_pct = q2(total_liab_25ye / total_assets_25ye * D("100"))
check("25YE 资产负债率 == 63.53%", debt_ratio_25ye_pct, D("63.53"))

peers_static_20261218 = [
    {"code": "601918", "name": "新集能源", "type": "煤电一体化（央企）", "close": "10.56", "pe_ttm_api": "11.37", "pb_api": "1.49", "mv_yi_api": "273.56"},
    {"code": "601088", "name": "中国神华", "type": "煤电运一体化龙头", "close": "50.99", "pe_ttm_api": "20.47", "pb_api": "2.51", "mv_yi_api": "11149.69"},
    {"code": "601225", "name": "陕西煤业", "type": "动力煤龙头", "close": "29.44", "pe_ttm_api": "13.52", "pb_api": "2.67", "mv_yi_api": "2854.21"},
    {"code": "601898", "name": "中煤能源", "type": "母集团上市旗舰", "close": "14.08", "pe_ttm_api": "10.29", "pb_api": "1.11", "mv_yi_api": "1866.82"},
    {"code": "002128", "name": "电投能源", "type": "煤电铝一体化", "close": "26.21", "pe_ttm_api": "10.57", "pb_api": "1.48", "mv_yi_api": "819.45"},
    {"code": "600985", "name": "淮北矿业", "type": "安徽两淮同区煤企", "close": "14.40", "pe_ttm_api": "15.02", "pb_api": "0.90", "mv_yi_api": "387.83"},
    {"code": "600348", "name": "华阳股份", "type": "高瓦斯无烟煤+新矿", "close": "8.38", "pe_ttm_api": "13.37", "pb_api": "1.07", "mv_yi_api": "302.31"},
    {"code": "600546", "name": "山煤国际", "type": "山西动力煤", "close": "11.37", "pe_ttm_api": "13.70", "pb_api": "1.31", "mv_yi_api": "225.41"},
    {"code": "601699", "name": "潞安环能", "type": "山西喷吹煤", "close": "12.91", "pe_ttm_api": "17.22", "pb_api": "0.81", "mv_yi_api": "386.19"},
    {"code": "601666", "name": "平煤股份", "type": "焦煤", "close": "7.58", "pe_ttm_api": "30.13", "pb_api": "0.83", "mv_yi_api": "187.18"},
    {"code": "000543", "name": "皖能电力", "type": "安徽火电（六安电厂伙伴）", "close": "7.56", "pe_ttm_api": "13.70", "pb_api": "0.98", "mv_yi_api": "171.37"},
    {"code": "600011", "name": "华能国际", "type": "全国火电龙头", "close": "7.51", "pe_ttm_api": "15.95", "pb_api": "1.79", "mv_yi_api": "1178.93"},
    {"code": "600023", "name": "浙能电力", "type": "华东区域火电", "close": "5.45", "pe_ttm_api": "26.63", "pb_api": "0.99", "mv_yi_api": "730.78"},
    {"code": "600795", "name": "国电电力", "type": "央企综合电力", "close": "5.34", "pe_ttm_api": "21.92", "pb_api": "1.55", "mv_yi_api": "952.42"},
    {"code": "600027", "name": "华电国际", "type": "全国火电", "close": "5.04", "pe_ttm_api": "16.53", "pb_api": "1.16", "mv_yi_api": "585.23"},
]

# =====================================================================
# 2. 利润表、单季拆桥与 TTM 勾稽（精确元）
# =====================================================================
pl = {
    "FY23": {
        "rev": D("12844786669.41"), "cost": D("7750061840.51"),
        "tax_add": D("420745290.15"), "s_exp": D("58401002.68"),
        "m_exp": D("778738960.73"), "rd_exp": D("7979040.12"),
        "fin_exp": D("538968332.27"), "int_exp": D("552245080.64"),
        "int_inc": D("14221578.97"), "inv_inc": D("92645781.24"),
        "assoc_inc": D("90767184.16"), "asset_imp": D("-23968499.33"),
        "credit_imp": D("7272698.01"), "nonop_exp": D("32480910.67"),
        "op_profit": D("3389332386.38"), "ebt": D("3437567928.90"),
        "tax": D("1032606817.46"), "np": D("2404961111.44"),
        "np_parent": D("2109359683.01"), "np_minority": D("295601428.43"),
        "np_kfe": D("2053469301.97"),
        "ocf": D("3795941247.44"), "capex": D("3006045168.06"),
    },
    "FY24": {
        "rev": D("12727176117.02"), "cost": D("7289130970.14"),
        "tax_add": D("445722304.63"), "s_exp": D("57724386.18"),
        "m_exp": D("840637568.48"), "rd_exp": D("926059.20"),
        "fin_exp": D("503329133.09"), "int_exp": D("513374282.27"),
        "int_inc": D("10702922.38"), "inv_inc": D("125803149.45"),
        "assoc_inc": D("123907835.70"), "asset_imp": D("-13150207.60"),
        "credit_imp": D("3309434.53"), "nonop_exp": D("47773676.24"),
        "op_profit": D("3728743797.64"), "ebt": D("3726404368.46"),
        "tax": D("1043042767.83"), "np": D("2683361600.63"),
        "np_parent": D("2392941073.83"), "np_minority": D("290420526.80"),
        "np_kfe": D("2388130123.99"),
        "ocf": D("3457872553.63"), "capex": D("7014937918.81"),
    },
    "FY25": {
        "rev": D("12280256580.88"), "cost": D("7365620594.61"),
        "tax_add": D("513238529.79"), "s_exp": D("61025136.29"),
        "m_exp": D("831594446.95"), "rd_exp": D("4948326.94"),
        "fin_exp": D("468150394.38"), "int_exp": D("481189348.27"),
        "int_inc": D("15169278.68"), "inv_inc": D("90097794.65"),
        "assoc_inc": D("87392261.66"), "asset_imp": D("-73018967.17"),
        "credit_imp": D("-33096135.67"), "nonop_exp": D("18747578.61"),
        "op_profit": D("3030392771.58"), "ebt": D("3058383847.16"),
        "tax": D("761988804.55"), "np": D("2296395042.61"),
        "np_parent": D("2136092612.96"), "np_minority": D("160302429.65"),
        "np_kfe": D("2140395015.47"),
        "ocf": D("3103598704.57"), "capex": D("7292564376.58"),
    },
    "25H1": {
        "rev": D("5810913716.05"), "cost": D("3583081931.33"),
        "tax_add": D("223101328.07"), "s_exp": D("25842029.36"),
        "m_exp": D("363258365.57"), "rd_exp": D("630000.00"),
        "fin_exp": D("244457675.13"), "int_exp": D("254068669.88"),
        "int_inc": D("10830041.91"), "inv_inc": D("32532664.00"),
        "assoc_inc": D("30328285.38"), "asset_imp": D("-3014.20"),
        "credit_imp": D("2768374.29"), "nonop_exp": D("10817405.86"),
        "op_profit": D("1410529771.54"), "ebt": D("1401264109.00"),
        "tax": D("398779830.52"), "np": D("1002484278.48"),
        "np_parent": D("920423593.11"), "np_minority": D("82060685.37"),
        "np_kfe": D("934633593.76"),
        "ocf": D("1626727649.05"), "capex": D("2969381021.52"),
    },
    "9M25": {
        "rev": D("9009711894.63"), "cost": D("5563343740.09"),
        "tax_add": D("347408697.60"), "s_exp": D("40388449.95"),
        "m_exp": D("561632479.15"), "rd_exp": D("630000.00"),
        "fin_exp": D("364781169.55"), "int_exp": D("377599095.57"),
        "int_inc": D("14093089.82"), "inv_inc": D("72322088.99"),
        "assoc_inc": D("70117710.37"), "asset_imp": D("-17156614.20"),
        "credit_imp": D("2768374.29"), "nonop_exp": D("14948186.74"),
        "op_profit": D("2188636662.69"), "ebt": D("2205719866.66"),
        "tax": D("603929373.78"), "np": D("1601790492.88"),
        "np_parent": D("1476571222.72"), "np_minority": D("125219270.17"),
        "np_kfe": D("1482444310.60"),
        "ocf": D("2623275108.84"), "capex": D("5270349406.22"),
    },
    "26Q1": {
        "rev": D("3606871165.63"), "cost": D("2315091193.45"),
        "tax_add": D("135154401.95"), "s_exp": D("13330082.96"),
        "m_exp": D("198437582.14"), "rd_exp": D("0.00"),
        "fin_exp": D("131821712.30"), "int_exp": D("133436185.36"),
        "int_inc": D("1671964.64"), "inv_inc": D("17915503.58"),
        "assoc_inc": D("16274414.58"), "asset_imp": D("2253370.33"),
        "credit_imp": D("0.00"), "nonop_exp": D("19859225.09"),
        "op_profit": D("834440393.03"), "ebt": D("832296235.84"),
        "tax": D("237119091.15"), "np": D("595177144.69"),
        "np_parent": D("548208016.81"), "np_minority": D("46969127.88"),
        "np_kfe": D("550455525.11"),
        "ocf": D("759191832.77"), "capex": D("1563972415.40"),
    },
    "26H1": {
        "rev": D("7892396536.35"), "cost": D("5166863910.46"),
        "tax_add": D("317727696.06"), "s_exp": D("27968018.79"),
        "m_exp": D("406846429.83"), "rd_exp": D("0.00"),
        "fin_exp": D("277095267.16"), "int_exp": D("284379998.34"),
        "int_inc": D("7400119.57"), "inv_inc": D("95584118.15"),
        "assoc_inc": D("23903044.51"), "asset_imp": D("-2210878.57"),
        "credit_imp": D("-10881171.94"), "nonop_exp": D("55929573.20"),
        "op_profit": D("1777787321.02"), "ebt": D("1743283314.56"),
        "tax": D("471822199.93"), "np": D("1271461114.63"),
        "np_parent": D("1217453050.32"), "np_minority": D("54008064.31"),
        "np_kfe": D("1222016020.77"),
        "ocf": D("2228250457.30"), "capex": D("2816647933.19"),
    },
    "9M26": {
        "rev": D("12724584496.71"), "cost": D("8519893758.40"),
        "tax_add": D("454678243.31"), "s_exp": D("44213239.12"),
        "m_exp": D("644440697.25"), "rd_exp": D("405048.54"),
        "fin_exp": D("418757901.77"), "int_exp": D("428026623.46"),
        "int_inc": D("9532580.72"), "inv_inc": D("109112664.05"),
        "assoc_inc": D("36094521.76"), "asset_imp": D("-107072291.13"),
        "credit_imp": D("-10881171.94"), "nonop_exp": D("67559730.85"),
        "op_profit": D("2640422094.59"), "ebt": D("2600652852.59"),
        "tax": D("764077253.46"), "np": D("1836575599.13"),
        "np_parent": D("1747254974.71"), "np_minority": D("89320624.42"),
        "np_kfe": D("1761000673.82"),
        "ocf": D("4006223583.20"), "capex": D("3543504842.92"),
    },
}

# 校验各期利润恒等式
for k, d in pl.items():
    check(f"{k} 净利润 == 利润总额 - 所得税", d["np"], d["ebt"] - d["tax"])
    check(f"{k} 净利润 == 归母 + 少数", d["np"], d["np_parent"] + d["np_minority"])

# 校验 2025 分季度（年报披露原数）加总
q25_rev = [D("2909615284.74"), D("2901298431.31"), D("3198798178.58"), D("3270544686.25")]
q25_np = [D("531834538.12"), D("388589054.99"), D("556147629.61"), D("659521390.24")]
q25_kfe = [D("537673244.04"), D("396960349.72"), D("547810716.84"), D("657950704.87")]
q25_ocf = [D("749040692.36"), D("877686956.69"), D("996547459.79"), D("480323595.73")]

check("25Q1+25Q2 == 25H1 营收", q25_rev[0] + q25_rev[1], pl["25H1"]["rev"])
check("25Q1-Q3 == 9M25 营收", sum(q25_rev[:3]), pl["9M25"]["rev"])
check("25Q1-Q4 == FY25 营收", sum(q25_rev), pl["FY25"]["rev"])
check("25Q1+25Q2 == 25H1 归母", q25_np[0] + q25_np[1], pl["25H1"]["np_parent"])
check("25Q1-Q3 == 9M25 归母", sum(q25_np[:3]), pl["9M25"]["np_parent"])
check("25Q1-Q4 == FY25 归母", sum(q25_np), pl["FY25"]["np_parent"])
check("25Q1-Q4 == FY25 扣非", sum(q25_kfe), pl["FY25"]["np_kfe"])
check("25Q1-Q4 == FY25 OCF", sum(q25_ocf), pl["FY25"]["ocf"])

# 倒算并校验单季 26Q2 与 26Q3
q26_2 = {k: pl["26H1"][k] - pl["26Q1"][k] for k in ["rev", "cost", "ebt", "np", "np_parent", "np_kfe", "ocf", "capex", "asset_imp"]}
q26_3 = {k: pl["9M26"][k] - pl["26H1"][k] for k in ["rev", "cost", "ebt", "np", "np_parent", "np_kfe", "ocf", "capex", "asset_imp"]}

# 与 26Q3 报告直接披露单季数字交叉验证
check("26Q3 倒算营收 == 季报单季", q26_3["rev"], D("4832187960.36"))
check("26Q3 倒算利润总额 == 季报单季", q26_3["ebt"], D("857369538.03"))
check("26Q3 倒算归母 == 季报单季", q26_3["np_parent"], D("529801924.39"))
check("26Q3 倒算扣非 == 季报单季", q26_3["np_kfe"], D("538984653.05"))

# TTM（26Q3）= FY25 + 9M26 - 9M25
ttm = {k: pl["FY25"][k] + pl["9M26"][k] - pl["9M25"][k] for k in ["rev", "cost", "int_exp", "ebt", "np", "np_parent", "np_minority", "np_kfe", "ocf", "capex", "asset_imp"]}

# 核对毛利率与简化 FCF
def gm_pct(d):
    return q2((D("1") - d["cost"] / d["rev"]) * D("100"))

gm_summary = {
    "FY23": str(gm_pct(pl["FY23"])),
    "FY24": str(gm_pct(pl["FY24"])),
    "FY25": str(gm_pct(pl["FY25"])),
    "25H1": str(gm_pct(pl["25H1"])),
    "26Q1": str(gm_pct(pl["26Q1"])),
    "26Q2": str(gm_pct(q26_2)),
    "26H1": str(gm_pct(pl["26H1"])),
    "26Q3": str(gm_pct(q26_3)),
    "9M26": str(gm_pct(pl["9M26"])),
    "TTM": str(gm_pct(ttm)),
}
check("FY25 综合毛利率 == 40.02%", D(gm_summary["FY25"]), D("40.02"))
check("9M26 综合毛利率 == 33.04%", D(gm_summary["9M26"]), D("33.04"))

fcf_simple_yi = {
    "FY23": str(q4((pl["FY23"]["ocf"] - pl["FY23"]["capex"]) / YI)),
    "FY24": str(q4((pl["FY24"]["ocf"] - pl["FY24"]["capex"]) / YI)),
    "FY25": str(q4((pl["FY25"]["ocf"] - pl["FY25"]["capex"]) / YI)),
    "25H1": str(q4((pl["25H1"]["ocf"] - pl["25H1"]["capex"]) / YI)),
    "9M25": str(q4((pl["9M25"]["ocf"] - pl["9M25"]["capex"]) / YI)),
    "26Q1": str(q4((pl["26Q1"]["ocf"] - pl["26Q1"]["capex"]) / YI)),
    "26Q2": str(q4((q26_2["ocf"] - q26_2["capex"]) / YI)),
    "26H1": str(q4((pl["26H1"]["ocf"] - pl["26H1"]["capex"]) / YI)),
    "26Q3": str(q4((q26_3["ocf"] - q26_3["capex"]) / YI)),
    "9M26": str(q4((pl["9M26"]["ocf"] - pl["9M26"]["capex"]) / YI)),
    "TTM": str(q4((ttm["ocf"] - ttm["capex"]) / YI)),
}

# =====================================================================
# 3. 煤电双主业量价、装机权益与子公司盈利穿透
# =====================================================================
# 煤炭经营数据（单位：万吨，万元）
coal_op = {
    "FY23": {"raw_prod": D("2139.99"), "prod": D("1936.91"), "sales": D("1968.61"), "ext_sales": D("1501.23"),
             "rev_wan": D("1085455.53"), "ext_rev_wan": D("828291.97"), "cost_wan": D("690954.72"), "gp_wan": D("394500.81")},
    "FY24": {"raw_prod": D("2152.22"), "prod": D("1905.51"), "sales": D("1887.20"), "ext_sales": D("1309.63"),
             "rev_wan": D("1070860.13"), "ext_rev_wan": D("740211.10"), "cost_wan": D("641036.10"), "gp_wan": D("429824.03"),
             "note": "2025年度经营公告上年同期列示煤炭主营成本646,137.82万/毛利424,722.31万，较2024经营公告重述+5,101.72万"},
    "FY25": {"raw_prod": D("2216.96"), "prod": D("1975.82"), "sales": D("1969.29"), "ext_sales": D("1299.67"),
             "rev_wan": D("1048594.35"), "ext_rev_wan": D("673683.42"), "cost_wan": D("635577.14"), "gp_wan": D("413017.21")},
    "25H1": {"raw_prod": D("1119.65"), "prod": D("993.72"), "sales": D("943.37"), "ext_sales": D("638.74"),
             "rev_wan": D("498580.06"), "ext_rev_wan": D("327919.76"), "cost_wan": D("308580.34"), "gp_wan": D("189999.72")},
    "9M25": {"raw_prod": D("1680.37"), "prod": D("1468.07"), "sales": D("1446.85"), "ext_sales": D("949.87"),
             "rev_wan": D("756978.75"), "ext_rev_wan": D("482898.47"), "cost_wan": D("473664.41"), "gp_wan": D("283314.34")},
    "26Q1": {"raw_prod": D("555.87"), "prod": D("499.41"), "sales": D("479.50"), "ext_sales": D("280.23"),
             "rev_wan": D("259632.38"), "ext_rev_wan": D("149380.94"), "cost_wan": D("155661.27"), "gp_wan": D("103971.11")},
    "26H1": {"raw_prod": D("1133.13"), "prod": D("1025.43"), "sales": D("1012.00"), "ext_sales": D("615.81"),
             "rev_wan": D("565537.11"), "ext_rev_wan": D("344722.85"), "cost_wan": D("342378.73"), "gp_wan": D("223158.38")},
    "9M26": {"raw_prod": D("1647.69"), "prod": D("1495.43"), "sales": D("1489.88"), "ext_sales": D("857.90"),
             "rev_wan": D("866602.35"), "ext_rev_wan": D("519309.96"), "cost_wan": D("521253.82"), "gp_wan": D("345348.53")},
}

coal_metrics = {}
for p, c in coal_op.items():
    check(f"煤炭 {p} 毛利 == 收入 - 成本", c["gp_wan"], c["rev_wan"] - c["cost_wan"])
    internal_sales = c["sales"] - c["ext_sales"]
    internal_rev = c["rev_wan"] - c["ext_rev_wan"]
    coal_metrics[p] = {
        "raw_prod_wt": str(c["raw_prod"]),
        "prod_wt": str(c["prod"]),
        "sales_wt": str(c["sales"]),
        "ext_sales_wt": str(c["ext_sales"]),
        "internal_sales_wt": str(q2(internal_sales)),
        "internal_ratio_pct": str(q2(internal_sales / c["sales"] * D("100"))),
        "avg_price_yuan_t": str(q2(c["rev_wan"] / c["sales"])),
        "ext_price_yuan_t": str(q2(c["ext_rev_wan"] / c["ext_sales"])),
        "internal_price_yuan_t": str(q2(internal_rev / internal_sales)),
        "unit_cost_yuan_t": str(q2(c["cost_wan"] / c["sales"])),
        "unit_gp_yuan_t": str(q2(c["gp_wan"] / c["sales"])),
        "gm_pct": str(q2(c["gp_wan"] / c["rev_wan"] * D("100"))),
    }

# 26Q3 单季煤炭派生
q26_3_coal_sales = coal_op["9M26"]["sales"] - coal_op["26H1"]["sales"]
q26_3_coal_ext = coal_op["9M26"]["ext_sales"] - coal_op["26H1"]["ext_sales"]
q26_3_coal_int = q26_3_coal_sales - q26_3_coal_ext
q26_3_coal_rev = coal_op["9M26"]["rev_wan"] - coal_op["26H1"]["rev_wan"]
q26_3_coal_ext_rev = coal_op["9M26"]["ext_rev_wan"] - coal_op["26H1"]["ext_rev_wan"]
q26_3_coal_cost = coal_op["9M26"]["cost_wan"] - coal_op["26H1"]["cost_wan"]
coal_metrics["26Q3_derived"] = {
    "sales_wt": str(q2(q26_3_coal_sales)),
    "ext_sales_wt": str(q2(q26_3_coal_ext)),
    "internal_sales_wt": str(q2(q26_3_coal_int)),
    "internal_ratio_pct": str(q2(q26_3_coal_int / q26_3_coal_sales * D("100"))),
    "avg_price_yuan_t": str(q2(q26_3_coal_rev / q26_3_coal_sales)),
    "ext_price_yuan_t": str(q2(q26_3_coal_ext_rev / q26_3_coal_ext)),
    "internal_price_yuan_t": str(q2((q26_3_coal_rev - q26_3_coal_ext_rev) / q26_3_coal_int)),
    "unit_cost_yuan_t": str(q2(q26_3_coal_cost / q26_3_coal_sales)),
    "gm_pct": str(q2((q26_3_coal_rev - q26_3_coal_cost) / q26_3_coal_rev * D("100"))),
}

# 电力经营数据（亿千瓦时，不含税元/kWh）
power_op = {
    "FY23": {"gen": "104.79", "on_grid": "98.95", "price_ex_tax": "0.4098"},
    "FY24": {"gen": "129.72", "on_grid": "122.55", "price_ex_tax": "0.4065"},
    "FY25_op_notice": {"gen": "146.08", "on_grid": "137.91", "price_ex_tax": "0.3762"},
    "FY25_audited_AR": {"gen": "142.23", "on_grid": "134.46", "price_ex_tax": "0.37665"},
    "25H1": {"gen": "66.66", "on_grid": "62.78", "price_ex_tax": "0.3716"},
    "9M25": {"gen": "110.31", "on_grid": "103.80", "price_ex_tax": "0.3715"},
    "26Q1": {"gen": "59.56", "on_grid": "56.42", "price_ex_tax": "0.3589"},
    "26H1": {"gen": "123.02", "on_grid": "116.24", "price_ex_tax": "0.3655"},
    "9M26": {"gen": "208.21", "on_grid": "196.60", "price_ex_tax": "0.3699"},
}
check_true("FY25 经营公告与年报发电量差异已登记", D(power_op["FY25_op_notice"]["gen"]) != D(power_op["FY25_audited_AR"]["gen"]), "146.08 vs 142.23 亿 kWh")

# 装机容量与权益 MW
plants = [
    {"name": "利辛电厂一期", "gross_mw": D("2000"), "stake": D("0.55"), "type": "控股坑口"},
    {"name": "利辛电厂二期", "gross_mw": D("1320"), "stake": D("0.55"), "type": "控股坑口"},
    {"name": "上饶电厂", "gross_mw": D("2000"), "stake": D("0.65"), "type": "控股非坑口（江西）"},
    {"name": "滁州电厂", "gross_mw": D("1320"), "stake": D("0.85"), "type": "控股非坑口（安徽）"},
    {"name": "六安电厂", "gross_mw": D("1320"), "stake": D("0.55"), "type": "控股非坑口（安徽）"},
]
ctrl_gross_mw = sum(x["gross_mw"] for x in plants)
ctrl_equity_mw = sum(x["gross_mw"] * x["stake"] for x in plants)
xuancheng_gross_mw = D("1290")  # 660 + 630
xuancheng_equity_mw = xuancheng_gross_mw * D("0.49")
total_equity_mw = ctrl_equity_mw + xuancheng_equity_mw
check("控股煤电总装机 == 7,960 MW", ctrl_gross_mw, D("7960"))
check("控股权益煤电 == 4,974 MW", ctrl_equity_mw, D("4974"))
check("含宣城总权益煤电 == 5,606.1 MW", total_equity_mw, D("5606.1"))

# 26H1 子公司净利与分部勾稽（万元）
subs_26h1 = {
    "liuzhuang_coal": {"rev": D("304088.58"), "np": D("100705.86"), "stake": D("1.00")},
    "fuyang_coal": {"rev": D("110333.08"), "np": D("19967.69"), "stake": D("1.00")},
    "lixin_coal": {"rev": D("72793.02"), "np": D("11297.90"), "stake": D("1.00")},
    "lixin_power": {"rev": D("217236.34"), "np": D("6489.66"), "stake": D("0.55")},
    "chuzhou_power": {"rev": D("74411.57"), "np": D("3457.53"), "stake": D("0.85")},
    "shangrao_power": {"rev": D("113126.55"), "np": D("3826.79"), "stake": D("0.65")},
    "liuan_power": {"rev": D("20582.23"), "np": D("1271.90"), "stake": D("0.55")},
    "sales_power": {"rev": D("3032.01"), "np": D("1676.51"), "stake": D("1.00")},
    "bozhou_wind": {"rev": D("172.23"), "np": D("172.15"), "stake": D("1.00")},
}
coal3_np_wan = subs_26h1["liuzhuang_coal"]["np"] + subs_26h1["fuyang_coal"]["np"] + subs_26h1["lixin_coal"]["np"]
pwr4_np_wan = subs_26h1["lixin_power"]["np"] + subs_26h1["chuzhou_power"]["np"] + subs_26h1["shangrao_power"]["np"] + subs_26h1["liuan_power"]["np"]
pwr4_attr_np_wan = sum(subs_26h1[k]["np"] * subs_26h1[k]["stake"] for k in ["lixin_power", "chuzhou_power", "shangrao_power", "liuan_power"])
pwr4_rev_wan = sum(subs_26h1[k]["rev"] for k in ["lixin_power", "chuzhou_power", "shangrao_power", "liuan_power"])
pwr4_plus_sales_rev_wan = pwr4_rev_wan + subs_26h1["sales_power"]["rev"]
pwr_implied_rev_yi = D("116.24") * D("0.3655")

# 26H1 附注十八.6 电力分部净利润与四家控股电厂净利润闭合校验（允许万元四舍五入容差 0.02 万）
check("26H1 四控电厂净利合计 == 电力分部净利", pwr4_np_wan, D("15045.874329"), D("0.02"))
liuzhuang_share_of_parent_pct = q2(subs_26h1["liuzhuang_coal"]["np"] / (pl["26H1"]["np_parent"] / WAN) * D("100"))
# 记录分部对外收入归类疑点：电力分部对外收入 23.27 亿 vs 四厂合计 42.54 亿 vs 上网电量×均价 42.49 亿
seg_pwr_ext_rev_yi = D("23.2658")
check_true(
    "26H1 分部电力对外收入存在归类疑点（待第1章核查）",
    abs(seg_pwr_ext_rev_yi - pwr4_rev_wan / WAN) > D("15"),
    f"分部附注={seg_pwr_ext_rev_yi}亿 vs 四控电厂合计={q2(pwr4_rev_wan/WAN)}亿 vs 上网×均价={q2(pwr_implied_rev_yi)}亿",
)

# 2027 行动方案产量目标降幅校验
prod_25_wt = D("1975.82")
target_27_wt = D("1750.00")
coal_27_target_chg_pct = q2((target_27_wt / prod_25_wt - D("1")) * D("100"))

# 五对生产矿井核定产能与可采储量（25AR p.8, p.16）
mines = [
    {"name": "新集一矿", "cap_wt": D("180"), "res_mt": D("433.946"), "rec_mt": D("138.011")},
    {"name": "新集二矿", "cap_wt": D("270"), "res_mt": D("395.382"), "rec_mt": D("172.764")},
    {"name": "刘庄煤矿", "cap_wt": D("1100"), "res_mt": D("1389.315"), "rec_mt": D("588.929")},
    {"name": "口孜东矿", "cap_wt": D("500"), "res_mt": D("724.894"), "rec_mt": D("355.207")},
    {"name": "板集煤矿", "cap_wt": D("300"), "res_mt": D("517.979"), "rec_mt": D("191.968")},
]
check("五对生产矿井核定产能 == 2,350 万吨/年", sum(m["cap_wt"] for m in mines), D("2350"))
yangcun_res_mt = D("882.930")
yangcun_rec_mt = D("384.205")
check("全部矿井（含杨村）资源量 == 4,344.446 百万吨", sum(m["res_mt"] for m in mines) + yangcun_res_mt, D("4344.446"))
check("全部矿井（含杨村）可采储量 == 1,831.084 百万吨", sum(m["rec_mt"] for m in mines) + yangcun_rec_mt, D("1831.084"))

# =====================================================================
# 4. 分层现金排雷、有息债/EV、沉陷长期待摊与资本化利息校验
# =====================================================================
# 26H1 现金与专户
cash_book_26h1 = D("3302041545.00")
restricted_26h1 = D("44797308.87")
cce_26h1 = D("3257244236.13")
mine_fund_26h1 = D("1511335412.24")
mine_fund_25ye = D("952754804.06")
check("26H1 货币资金 - 受限 == CCE", cash_book_26h1 - restricted_26h1, cce_26h1)
free_cash_26h1 = cce_26h1 - mine_fund_26h1
mine_fund_yoy_pct = q2((mine_fund_26h1 / mine_fund_25ye - D("1")) * D("100"))

# 26Q3 现金与专户（专户余额季报未单列，沿用 26H1 锚作为估算）
cash_book_26q3 = D("3525845383.82")
cce_26q3 = D("3481045026.57")
implied_restricted_26q3 = cash_book_26q3 - cce_26q3
check("26Q3 隐含抵质押冻结与 26H1 基本一致", implied_restricted_26q3, restricted_26h1, D("5000"))
free_cash_26q3_est = cce_26q3 - mine_fund_26h1

# 其他流动资产为待抵扣进项税额（严禁计入现金）
other_ca_26q3 = D("1415927810.52")

# 26Q3 广义有息债务（零永续债、零债券、零票据）
st_loan_26q3 = D("1951176914.70")
curr_ncl_26q3 = D("4429682389.14")
lt_loan_26q3 = D("19192242381.36")
lease_26q3 = D("73000081.59")
lt_payable_26q3 = D("24128070.00")

short_debt_26q3 = st_loan_26q3 + curr_ncl_26q3
total_debt_26q3 = short_debt_26q3 + lt_loan_26q3 + lease_26q3 + lt_payable_26q3
short_debt_ratio_pct = q2(short_debt_26q3 / total_debt_26q3 * D("100"))
short_debt_cov_free_cash = q2(short_debt_26q3 / free_cash_26q3_est)

# 25YE 广义有息债务对比
total_debt_25ye = D("1970937477.79") + D("4154172820.07") + D("17900153859.71") + D("21537501.86") + D("303972514.38")
# 穿透净负债与 EV
net_debt_book_26q3 = total_debt_26q3 - cash_book_26q3
net_debt_true_26q3 = total_debt_26q3 - free_cash_26q3_est
ev_book_26q3 = market_cap + minority_eq_26q3 + net_debt_book_26q3
ev_true_26q3 = market_cap + minority_eq_26q3 + net_debt_true_26q3
ev_true_over_mv = q2(ev_true_26q3 / market_cap)

# 沉陷长期待摊、预计负债与杨村煤矿减值
lt_def_26q3 = D("5818720842.22")
lt_def_25ye = D("5886139615.81")
lt_def_over_eq_pct = q2(lt_def_26q3 / equity_26q3 * D("100"))
subsidence_add_25 = D("788507402.40")
subsidence_amort_25 = D("93241772.83")
subsidence_add_over_amort_25 = q2(subsidence_add_25 / subsidence_amort_25)
provisions_26q3 = D("2064389627.40")

yangcun_gross = D("2125996308.34")
yangcun_imp = D("1895746661.62")
yangcun_net = D("230249646.72")
check("杨村煤矿净值 == 原值 - 减值", yangcun_net, yangcun_gross - yangcun_imp)

# 资本化利息与转固折旧
cap_int_25 = D("130651496.29")
int_exp_25 = pl["FY25"]["int_exp"]
cap_rate_25_pct = q2(cap_int_25 / (cap_int_25 + int_exp_25) * D("100"))

cap_int_26h1 = D("39083647.06")
int_exp_26h1 = pl["26H1"]["int_exp"]
cap_rate_26h1_pct = q2(cap_int_26h1 / (cap_int_26h1 + int_exp_26h1) * D("100"))

ppe_25ye = D("29016743284.12")
ppe_26q3 = D("38696734574.52")
cip_25ye = D("8136757073.51")
cip_26q3 = D("1296889181.62")
cip_transfer_26h1 = D("10810217990.09")

dep_ppe_25h1 = D("785548381.47")
dep_ppe_26h1 = D("968000555.71")
dep_ppe_yoy_pct = q2((dep_ppe_26h1 / dep_ppe_25h1 - D("1")) * D("100"))

da_25h1 = dep_ppe_25h1 + D("25215530.18") + D("24578814.81") + D("59875798.57")
da_26h1 = dep_ppe_26h1 + D("23488620.65") + D("23851960.38") + D("62657406.46")
check("26H1 D&A 合计 == 分部附注", da_26h1, D("1077998543.20"))
pwr_da_26h1 = D("396408148.59")
pwr_da_25fy = D("413845471.87")

# =====================================================================
# 5. 估值基准、分红收益率与双条件反推矩阵
# =====================================================================
pe_ttm = q2(market_cap / ttm["np_parent"])
pe_ttm_kfe = q2(market_cap / ttm["np_kfe"])
ev_true_ebitda_proxy_note = "TTM完整D&A待2026年报核准，立项阶段不强造EBITDA倍数"

# PB-ROE 隐含永续 ROE：ROE = g + PB * (Ke - g)
implied_roe = {}
for g_label, g in [("g0", D("0.00")), ("g2", D("0.02"))]:
    implied_roe[g_label] = {}
    for ke in [D("0.08"), D("0.09"), D("0.10")]:
        implied_roe[g_label][f"Ke_{int(ke*100)}pct"] = str(q2((g + pb_26q3 * (ke - g)) * D("100")))

# 分红与股息率
div_23_total = D("388581270.00")   # 0.15 元/股
div_24_total = D("414486688.00")   # 0.16 元/股
div_25_spec = D("129527090.00")    # 0.05 元/股
div_25_final = D("310865016.00")   # 0.12 元/股
div_25_total = div_25_spec + div_25_final
div_26q3 = D("259054180.00")       # 0.10 元/股
check("FY25 合计派现 == 4.4039 亿", div_25_total, D("440392106.00"))
check("近三年累计分红 == 1,243,460,064 元", div_23_total + div_24_total + div_25_total, D("1243460064.00"))
payout_25_pct = q2(div_25_total / pl["FY25"]["np_parent"] * D("100"))
three_yr_avg_np = (pl["FY23"]["np_parent"] + pl["FY24"]["np_parent"] + pl["FY25"]["np_parent"]) / D("3")
three_yr_cum_ratio = q2((div_23_total + div_24_total + div_25_total) / three_yr_avg_np * D("100"))
check("近三年累计分红/年均净利 == 56.19%", three_yr_cum_ratio, D("56.19"))

yield_fy25_pct = q2(D("0.17") / close_price * D("100"))
yield_ttm_declared_pct = q2(D("0.22") / close_price * D("100"))  # 25末0.12 + 26Q3 0.10
# 27E 条件假设：归母 24 亿 × 30% 分红 = 7.20 亿
div_27e_cond_dps = q4(D("720000000") / total_shares)
yield_27e_cond_pct = q2(div_27e_cond_dps / close_price * D("100"))

# 矩阵 A：10.56 元现价隐含常态盈利（煤炭归母净利 × 电力归母净利）
matrix_a_coal = [D("15.0"), D("18.0"), D("21.0"), D("24.0")]
matrix_a_power = [D("1.5"), D("3.5"), D("5.5"), D("7.5")]
matrix_a = []
for c_np in matrix_a_coal:
    row = []
    for p_np in matrix_a_power:
        tot = c_np + p_np
        pe = q2(market_cap_yi / tot)
        roe = q2(tot / (equity_26q3 / YI) * D("100"))
        row.append({"coal_yi": str(c_np), "power_yi": str(p_np), "total_np_yi": str(tot), "pe": str(pe), "roe_pct": str(roe)})
    matrix_a.append(row)

# 矩阵 B：2027E 真实归母 FCFE 与 ≥30% 分红/去杠杆空间
# 扣减锚：利息付现 ~6.0 亿 + 少数股东分红 ~1.5 亿 = 7.5 亿；30% 分红条件锚 = 7.5 亿
matrix_b_ocf = [D("35.0"), D("45.0"), D("55.0"), D("65.0")]
matrix_b_capex = [D("15.0"), D("25.0"), D("35.0"), D("45.0")]
int_and_min_div = D("7.5")
div_30_anchor = D("7.5")
matrix_b = []
for ocf in matrix_b_ocf:
    row = []
    for capex in matrix_b_capex:
        fcfe = ocf - capex - int_and_min_div
        delev = fcfe - div_30_anchor
        row.append({"ocf_yi": str(ocf), "capex_yi": str(capex), "fcfe_yi": str(fcfe), "after_div_delev_yi": str(delev)})
    matrix_b.append(row)

# 2027 行动方案 ROE 目标（12%-14%）对应 2026Q3 归母权益隐含利润区间
roe_target_implied_np_low = q2((equity_26q3 / YI) * D("0.12"))
roe_target_implied_np_high = q2((equity_26q3 / YI) * D("0.14"))

# =====================================================================
# 6. 输出 JSON
# =====================================================================
passed_count = sum(1 for a in assertions if a["passed"])
failed_count = len(assertions) - passed_count
assert failed_count == 0, f"ASSERTION FAILURES: passed={passed_count}, failed={failed_count}"

out = {
    "meta": {
        "company": "中煤新集能源股份有限公司（新集能源）",
        "code": "601918.SH",
        "benchmark_date": "2026-12-18",
        "created": "2026-12-20",
        "precision": "Decimal(28)",
        "assertions_total": len(assertions),
        "assertions_passed": passed_count,
        "assertions_failed": failed_count,
    },
    "market_anchor": {
        "close_cny": str(close_price),
        "total_shares": str(total_shares),
        "treasury_shares": str(treasury_shares),
        "market_cap_cny": str(market_cap),
        "market_cap_yi": str(market_cap_yi),
        "unadj_52w_high": str(high_52w),
        "unadj_52w_high_date": "2026-06-02",
        "unadj_52w_low": str(low_52w),
        "unadj_52w_low_date": "2025-12-30",
        "rebound_from_low_pct": str(rebound_from_low_pct),
        "drawdown_from_high_pct": str(drawdown_from_high_pct),
        "bvps_26q3": str(bvps_26q3),
        "pb_26q3": str(pb_26q3),
        "pe_ttm": str(pe_ttm),
        "pe_ttm_kfe": str(pe_ttm_kfe),
        "debt_ratio_26q3_pct": str(debt_ratio_26q3_pct),
        "debt_ratio_25ye_pct": str(debt_ratio_25ye_pct),
        "peers_static_20261218": peers_static_20261218,
    },
    "financials_yi": {
        p: {k: str(q4(v / YI)) for k, v in d.items()}
        for p, d in list(pl.items()) + [("26Q2_derived", q26_2), ("26Q3_derived", q26_3), ("TTM_26Q3", ttm)]
    },
    "gross_margin_pct": gm_summary,
    "fcf_simple_yi": fcf_simple_yi,
    "coal_metrics": coal_metrics,
    "power_op": power_op,
    "power_capacity": {
        "ctrl_gross_mw": str(ctrl_gross_mw),
        "ctrl_equity_mw": str(ctrl_equity_mw),
        "xuancheng_gross_mw": str(xuancheng_gross_mw),
        "xuancheng_equity_mw": str(xuancheng_equity_mw),
        "total_equity_mw": str(total_equity_mw),
    },
    "subsidiaries_26h1_wan": {
        "coal3_np_wan": str(q2(coal3_np_wan)),
        "liuzhuang_np_wan": str(subs_26h1["liuzhuang_coal"]["np"]),
        "liuzhuang_share_of_parent_pct": str(liuzhuang_share_of_parent_pct),
        "pwr4_np_wan": str(q2(pwr4_np_wan)),
        "pwr4_attr_np_wan": str(q2(pwr4_attr_np_wan)),
        "sales_power_np_wan": str(subs_26h1["sales_power"]["np"]),
        "pwr4_rev_wan": str(q2(pwr4_rev_wan)),
        "pwr4_plus_sales_rev_wan": str(q2(pwr4_plus_sales_rev_wan)),
        "pwr_implied_rev_yi": str(q2(pwr_implied_rev_yi)),
        "seg_pwr_ext_rev_yi": str(seg_pwr_ext_rev_yi),
    },
    "coal_2027_target_check": {
        "prod_25_wt": str(prod_25_wt),
        "target_27_wt": str(target_27_wt),
        "chg_pct": str(coal_27_target_chg_pct),
    },
    "balance_sheet_penetration_yi": {
        "cash_book_26h1": str(q4(cash_book_26h1 / YI)),
        "restricted_26h1": str(q4(restricted_26h1 / YI)),
        "cce_26h1": str(q4(cce_26h1 / YI)),
        "mine_fund_25ye": str(q4(mine_fund_25ye / YI)),
        "mine_fund_26h1": str(q4(mine_fund_26h1 / YI)),
        "mine_fund_growth_pct": str(mine_fund_yoy_pct),
        "free_cash_26h1": str(q4(free_cash_26h1 / YI)),
        "cash_book_26q3": str(q4(cash_book_26q3 / YI)),
        "cce_26q3": str(q4(cce_26q3 / YI)),
        "free_cash_26q3_est": str(q4(free_cash_26q3_est / YI)),
        "other_ca_26q3_vat_credit": str(q4(other_ca_26q3 / YI)),
        "total_debt_25ye": str(q4(total_debt_25ye / YI)),
        "st_loan_26q3": str(q4(st_loan_26q3 / YI)),
        "curr_ncl_26q3": str(q4(curr_ncl_26q3 / YI)),
        "lt_loan_26q3": str(q4(lt_loan_26q3 / YI)),
        "lease_26q3": str(q4(lease_26q3 / YI)),
        "lt_payable_26q3": str(q4(lt_payable_26q3 / YI)),
        "short_debt_26q3": str(q4(short_debt_26q3 / YI)),
        "total_debt_26q3": str(q4(total_debt_26q3 / YI)),
        "short_debt_ratio_pct": str(short_debt_ratio_pct),
        "short_debt_cov_free_cash_x": str(short_debt_cov_free_cash),
        "net_debt_book_26q3": str(q4(net_debt_book_26q3 / YI)),
        "net_debt_true_26q3": str(q4(net_debt_true_26q3 / YI)),
        "minority_eq_26q3": str(q4(minority_eq_26q3 / YI)),
        "ev_book_26q3": str(q4(ev_book_26q3 / YI)),
        "ev_true_26q3": str(q4(ev_true_26q3 / YI)),
        "ev_true_over_mv_x": str(ev_true_over_mv),
        "lt_def_25ye": str(q4(lt_def_25ye / YI)),
        "lt_def_26q3": str(q4(lt_def_26q3 / YI)),
        "lt_def_over_eq_pct": str(lt_def_over_eq_pct),
        "subsidence_add_25": str(q4(subsidence_add_25 / YI)),
        "subsidence_amort_25": str(q4(subsidence_amort_25 / YI)),
        "subsidence_add_over_amort_x": str(subsidence_add_over_amort_25),
        "provisions_26q3": str(q4(provisions_26q3 / YI)),
        "yangcun_gross": str(q4(yangcun_gross / YI)),
        "yangcun_imp": str(q4(yangcun_imp / YI)),
        "yangcun_net": str(q4(yangcun_net / YI)),
        "ppe_25ye": str(q4(ppe_25ye / YI)),
        "ppe_26q3": str(q4(ppe_26q3 / YI)),
        "cip_25ye": str(q4(cip_25ye / YI)),
        "cip_26q3": str(q4(cip_26q3 / YI)),
        "cip_transfer_26h1": str(q4(cip_transfer_26h1 / YI)),
        "cap_int_25": str(q4(cap_int_25 / YI)),
        "cap_rate_25_pct": str(cap_rate_25_pct),
        "cap_int_26h1": str(q4(cap_int_26h1 / YI)),
        "cap_rate_26h1_pct": str(cap_rate_26h1_pct),
        "dep_ppe_25h1": str(q4(dep_ppe_25h1 / YI)),
        "dep_ppe_26h1": str(q4(dep_ppe_26h1 / YI)),
        "dep_ppe_yoy_pct": str(dep_ppe_yoy_pct),
        "da_25h1": str(q4(da_25h1 / YI)),
        "da_26h1": str(q4(da_26h1 / YI)),
        "pwr_da_26h1": str(q4(pwr_da_26h1 / YI)),
        "pwr_da_25fy": str(q4(pwr_da_25fy / YI)),
    },
    "valuation_and_dividends": {
        "implied_roe_pb_model": implied_roe,
        "roe_target_12_14_implied_np_yi": [str(roe_target_implied_np_low), str(roe_target_implied_np_high)],
        "div_23_yi": str(q4(div_23_total / YI)),
        "div_24_yi": str(q4(div_24_total / YI)),
        "div_25_spec_yi": str(q4(div_25_spec / YI)),
        "div_25_final_yi": str(q4(div_25_final / YI)),
        "div_25_total_yi": str(q4(div_25_total / YI)),
        "div_26q3_yi": str(q4(div_26q3 / YI)),
        "payout_25_pct": str(payout_25_pct),
        "three_yr_cum_ratio_pct": str(three_yr_cum_ratio),
        "yield_fy25_pct": str(yield_fy25_pct),
        "yield_ttm_declared_pct": str(yield_ttm_declared_pct),
        "div_27e_cond_dps": str(div_27e_cond_dps),
        "yield_27e_cond_pct": str(yield_27e_cond_pct),
        "matrix_a_implied_np_pe_roe": matrix_a,
        "matrix_b_2027e_fcfe_delev": matrix_b,
        "note": ev_true_ebitda_proxy_note,
    },
    "assertions": assertions,
}

out_path = Path(__file__).parent / "新集能源_立项复算_20261220.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"VERIFICATION COMPLETE: {passed_count}/{len(assertions)} passed, failed={failed_count}")
print(f"Wrote {out_path}")
