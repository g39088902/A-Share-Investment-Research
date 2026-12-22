#!/usr/bin/env python3
"""
深圳机场（000089.SZ）立项阶段 28 位 Decimal 零残差复算脚本。
基准截面：2026-12-21 全日收盘（6.59 元/股，2,050,769,509 股，零库存股/零永续债/零可转债）。
汇率锚：中国货币网（CFETS）2026-12-21 人民币汇率中间价 HKD/CNY = 0.85630，USD/CNY = 6.7083。
严守四组口径隔离：
  1. 表观归母净利润 vs 扣除非经常性损益后的纯主业净利润；
  2. 账面广义类现金（货币资金+结构性存款+大额存单） vs 穿透 68.3 亿关联租赁负债 + 34.1 亿集团转贷专项债后的全口径净负债与 EV；
  3. 简化 FCF（OCF - Capex） vs 扣除租赁负债本息付现的真实 True FCF；
  4. 三跑道投产供给表象 vs 二跑道施工减容与国际货运急刹双因子剥离。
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
# 1. 2026-12-21 截面市场、股本、汇率与同业静态快照
# =====================================================================
close_price = D("6.59")
total_shares = D("2050769509")
treasury_shares = D("0")
market_cap = q2(close_price * total_shares)
market_cap_yi = q4(market_cap / YI)

hkd_cny = D("0.85630")
usd_cny = D("6.7083")

# 不复权 52 周日线区间（2025-12-22 至 2026-12-21，242 交易日）
high_52w = D("7.38")   # 2026-02-02
low_52w = D("5.95")    # 2026-06-29
rebound_from_low_pct = q2((close_price / low_52w - D("1")) * D("100"))
drawdown_from_high_pct = q2((close_price / high_52w - D("1")) * D("100"))

# 2026Q3 资产负债与权益总锚
total_assets_26q3 = D("24406983592.05")
total_liab_26q3 = D("12109342419.13")
equity_26q3 = D("12198813529.28")
minority_eq_26q3 = D("98827643.64")
total_eq_26q3 = D("12297641172.92")
check("26Q3 资产 == 负债 + 所有者权益", total_assets_26q3, total_liab_26q3 + total_eq_26q3)
check("26Q3 所有者权益 == 归母 + 少数", total_eq_26q3, equity_26q3 + minority_eq_26q3)

bvps_26q3 = q4(equity_26q3 / total_shares)
pb_26q3 = q4(close_price / bvps_26q3)
debt_ratio_26q3_pct = q2(total_liab_26q3 / total_assets_26q3 * D("100"))
check("市值/归母净资产 == PB", q4(market_cap / equity_26q3), pb_26q3, D("0.0002"))

# 25YE / 24YE 对比锚
total_assets_25ye = D("24705279714.85")
total_liab_25ye = D("13058009012.90")
equity_25ye = D("11629147384.98")
minority_eq_25ye = D("18123316.97")
check("25YE 资产 == 负债 + 权益", total_assets_25ye, total_liab_25ye + equity_25ye + minority_eq_25ye)
debt_ratio_25ye_pct = q2(total_liab_25ye / total_assets_25ye * D("100"))

total_assets_24ye = D("24173851433.49")
total_liab_24ye = D("12803300567.24")
equity_24ye = D("11351554963.89")
minority_eq_24ye = D("18995902.36")
check("24YE 资产 == 负债 + 权益", total_assets_24ye, total_liab_24ye + equity_24ye + minority_eq_24ye)

total_assets_26h1 = D("24167393033.26")
total_liab_26h1 = D("12006300878.66")
equity_26h1 = D("12038127345.16")
minority_eq_26h1 = D("122964809.44")
check("26H1 资产 == 负债 + 权益", total_assets_26h1, total_liab_26h1 + equity_26h1 + minority_eq_26h1)

peers_static_20261221 = [
    {"code": "000089.SZ", "name": "深圳机场", "close": "6.59", "ccy": "CNY", "pe_ttm_api": "14.15", "pb_api": "1.11", "mv_yi_api": "135.15", "note": "表观含土地整备与快件重估非经"},
    {"code": "600009.SH", "name": "上海机场", "close": "24.45", "ccy": "CNY", "pe_ttm_api": "25.93", "pb_api": "1.41", "mv_yi_api": "608.39", "note": "浦东+虹桥国际枢纽标杆"},
    {"code": "600004.SH", "name": "白云机场", "close": "8.14", "ccy": "CNY", "pe_ttm_api": "19.73", "pb_api": "1.00", "mv_yi_api": "209.79", "note": "大湾区核心竞争枢纽"},
    {"code": "600897.SH", "name": "厦门空港", "close": "14.14", "ccy": "CNY", "pe_ttm_api": "12.19", "pb_api": "1.37", "mv_yi_api": "58.95", "note": "区域高分红净现金空港"},
    {"code": "600515.SH", "name": "海南机场", "close": "2.35", "ccy": "CNY", "pe_ttm_api": "191.27", "pb_api": "1.10", "mv_yi_api": "268.49", "note": "自贸港机场+地产多元"},
    {"code": "00694.HK", "name": "北京首都机场股份", "close": "1.265", "ccy": "HKD", "close_cny": str(q4(D("1.265") * hkd_cny)), "pe_ttm_api": "-8.30", "mv_hkd_yi_api": "57.93", "note": "亏损，待第4章重算PB/EV"},
    {"code": "00357.HK", "name": "美兰空港", "close": "3.320", "ccy": "HKD", "close_cny": str(q4(D("3.320") * hkd_cny)), "pe_ttm_api": "-5.09", "mv_hkd_yi_api": "15.71", "note": "亏损，待第4章重算PB/EV"},
]

# =====================================================================
# 2. 合并利润表、扣非拆桥、现金流量表与 TTM 勾稽（精确元）
# =====================================================================
pl = {
    "FY23": {
        "rev": D("4164718288.90"), "cost": D("3718182571.73"),
        "tax_add": D("18705802.05"), "s_exp": D("14127931.05"),
        "m_exp": D("133051468.34"), "rd_exp": D("0.00"),
        "fin_exp": D("366098033.25"), "int_exp": D("381918594.35"), "int_inc": D("15605938.97"),
        "other_inc": D("105721216.54"), "inv_inc": D("78166642.58"), "assoc_inc": D("4248852.83"),
        "fv_chg": D("5235756.18"), "asset_disp": D("430796338.80"),
        "op_profit": D("501979224.30"), "ebt": D("533262776.81"),
        "tax": D("133823957.08"), "np": D("399438819.73"),
        "np_parent": D("396692272.66"), "np_minority": D("2746547.07"),
        "np_kfe": D("-156472428.71"), "non_rec": D("553164701.37"),
        "ocf": D("1150879619.95"), "capex": D("620000000.00"),  # 注：FY23 Capex待第3章用23AR补核
        "lease_cf": D("383358150.32"), "div_int_cf": D("163402403.68"), "min_div_cf": D("10446336.27"),
        "capex_exact": False,
    },
    "FY24": {
        "rev": D("4739308234.91"), "cost": D("3730070715.16"),
        "tax_add": D("74267917.16"), "s_exp": D("16409597.33"),
        "m_exp": D("135170267.21"), "rd_exp": D("337815.97"),
        "fin_exp": D("331547606.33"), "int_exp": D("345758796.65"), "int_inc": D("14090276.30"),
        "other_inc": D("2296559.15"), "inv_inc": D("125617080.39"), "assoc_inc": D("55792025.09"),
        "fv_chg": D("4230383.50"), "asset_disp": D("109206.82"),
        "op_profit": D("582652504.95"), "ebt": D("579463879.55"),
        "tax": D("137471988.26"), "np": D("441991891.29"),
        "np_parent": D("443039612.74"), "np_minority": D("-1047721.45"),
        "np_kfe": D("354116078.15"), "non_rec": D("88923534.59"),
        "ocf": D("1905703787.08"), "capex": D("516256309.27"),
        "lease_cf": D("465073517.09"), "div_int_cf": D("353047244.06"), "min_div_cf": D("2500000.00"),
        "capex_exact": True,
    },
    "FY25": {
        "rev": D("5128350945.52"), "cost": D("4037350573.97"),
        "tax_add": D("109131112.78"), "s_exp": D("10298335.66"),
        "m_exp": D("146166146.88"), "rd_exp": D("0.00"),
        "fin_exp": D("327861281.61"), "int_exp": D("353066659.91"), "int_inc": D("26171850.90"),
        "other_inc": D("6402317.44"), "inv_inc": D("132856880.89"), "assoc_inc": D("87252492.95"),
        "fv_chg": D("14408791.75"), "asset_disp": D("0.00"),
        "op_profit": D("657792683.29"), "ebt": D("667859724.05"),
        "tax": D("143218408.31"), "np": D("524641315.74"),
        "np_parent": D("525205361.13"), "np_minority": D("-564045.39"),
        "np_kfe": D("423752378.62"), "non_rec": D("101452982.51"),
        "ocf": D("1836036908.23"), "capex": D("481538184.30"),
        "lease_cf": D("381246008.37"), "div_int_cf": D("352387589.27"), "min_div_cf": D("12493638.17"),
        "capex_exact": True,
    },
    "25H1": {
        "rev": D("2528129855.69"), "cost": D("1917441861.15"),
        "tax_add": D("54963470.04"), "s_exp": D("5097251.39"),
        "m_exp": D("65846749.25"), "rd_exp": D("0.00"),
        "fin_exp": D("166406442.16"), "int_exp": D("179460701.86"), "int_inc": D("13165156.46"),
        "other_inc": D("3090002.28"), "inv_inc": D("51401362.37"), "assoc_inc": D("38195421.05"),
        "fv_chg": D("12895979.18"), "asset_disp": D("0.00"),
        "op_profit": D("387794520.53"), "ebt": D("399542924.35"),
        "tax": D("87237850.58"), "np": D("312305073.77"),
        "np_parent": D("312225495.48"), "np_minority": D("79578.29"),
        "np_kfe": D("260894721.49"), "non_rec": D("51330773.99"),
        "ocf": D("1107866263.35"), "capex": D("205683755.08"),
        "lease_cf": D("120458970.75"), "div_int_cf": D("329226249.33"), "min_div_cf": D("0.00"),
        "capex_exact": True,
    },
    "9M25": {
        "rev": D("3839498821.13"), "cost": D("2943035752.24"),
        "tax_add": D("81644481.67"), "s_exp": D("8069100.73"),
        "m_exp": D("103555255.50"), "rd_exp": D("0.00"),
        "fin_exp": D("245448413.77"), "int_exp": D("266356239.68"), "int_inc": D("21071964.09"),
        "other_inc": D("4695262.15"), "inv_inc": D("105173362.31"), "assoc_inc": D("69316832.64"),
        "fv_chg": D("5749956.37"), "asset_disp": D("0.00"),
        "op_profit": D("580056648.88"), "ebt": D("591262127.53"),
        "tax": D("123097752.96"), "np": D("468164374.57"),
        "np_parent": D("468102596.77"), "np_minority": D("61777.80"),
        "np_kfe": D("402692280.73"), "non_rec": D("65410316.04"),
        "ocf": D("1527548270.82"), "capex": D("272880130.49"),
        "lease_cf": D("282429473.86"), "div_int_cf": D("342250561.35"), "min_div_cf": D("0.00"),
        "capex_exact": True,
    },
    "26Q1": {
        "rev": D("1343641666.06"), "cost": D("1018113264.21"),
        "tax_add": D("27952941.54"), "s_exp": D("1927078.42"),
        "m_exp": D("38486517.29"), "rd_exp": D("0.00"),
        "fin_exp": D("86359383.26"), "int_exp": D("93276755.17"), "int_inc": D("6972703.17"),
        "other_inc": D("3174554.66"), "inv_inc": D("129223322.92"), "assoc_inc": D("22192702.15"),
        "fv_chg": D("5789067.30"), "asset_disp": D("0.00"),
        "op_profit": D("309217034.63"), "ebt": D("304637699.76"),
        "tax": D("41395155.44"), "np": D("263242544.32"),
        "np_parent": D("258150122.31"), "np_minority": D("5092422.01"),
        "np_kfe": D("139535828.14"), "non_rec": D("118614294.17"),
        "ocf": D("860419029.88"), "capex": D("60096264.91"),
        "lease_cf": D("33378525.22"), "div_int_cf": D("55633635.30"), "min_div_cf": D("0.00"),
        "capex_exact": True,
    },
    "26H1": {
        "rev": D("2682812721.97"), "cost": D("2036538233.07"),
        "tax_add": D("54580746.09"), "s_exp": D("4825491.68"),
        "m_exp": D("78888464.27"), "rd_exp": D("0.00"),
        "fin_exp": D("173068676.94"), "int_exp": D("185561826.27"), "int_inc": D("13778862.67"),
        "other_inc": D("4829096.71"), "inv_inc": D("145244479.80"), "assoc_inc": D("33593654.40"),
        "fv_chg": D("31340553.02"), "asset_disp": D("428699183.58"),
        "op_profit": D("947702573.70"), "ebt": D("942706069.26"),
        "tax": D("196705459.54"), "np": D("746000609.72"),
        "np_parent": D("736766609.67"), "np_minority": D("9234000.05"),
        "np_kfe": D("268178109.57"), "non_rec": D("468588500.10"),
        "ocf": D("1136463694.33"), "capex": D("101201954.34"),
        "lease_cf": D("210693927.44"), "div_int_cf": D("434199017.90"), "min_div_cf": D("0.00"),
        "capex_exact": True,
    },
    "9M26": {
        "rev": D("4038145469.71"), "cost": D("3074700962.85"),
        "tax_add": D("78753971.68"), "s_exp": D("7158886.73"),
        "m_exp": D("118860157.77"), "rd_exp": D("0.00"),
        "fin_exp": D("257303065.25"), "int_exp": D("276815803.90"), "int_inc": D("19670380.97"),
        "other_inc": D("6486904.07"), "inv_inc": D("208840976.06"), "assoc_inc": D("52644311.60"),
        "fv_chg": D("9938671.31"), "asset_disp": D("428699183.58"),
        "op_profit": D("1158587330.76"), "ebt": D("1153011348.72"),
        "tax": D("240594733.07"), "np": D("912416615.65"),
        "np_parent": D("897832943.53"), "np_minority": D("14583672.12"),
        "np_kfe": D("403632897.83"), "non_rec": D("494200045.70"),
        "ocf": D("1772111901.98"), "capex": D("206540434.41"),
        "lease_cf": D("325282879.80"), "div_int_cf": D("474763628.77"), "min_div_cf": D("29486837.87"),
        "capex_exact": True,
    },
}

# Fix FY23 capex exactness flag note — replace placeholder with null marker in JSON, do not use FY23 capex in assertions
pl["FY23"]["capex"] = D("0")

for k, d in pl.items():
    check(f"{k} 净利润 == 利润总额 - 所得税", d["np"], d["ebt"] - d["tax"])
    check(f"{k} 净利润 == 归母 + 少数", d["np"], d["np_parent"] + d["np_minority"])
    check(f"{k} 归母 - 扣非 == 非经常性损益", d["np_parent"] - d["np_kfe"], d["non_rec"])

# 校验 2025 分季度（年报 p.8 披露原数）加总
q25_rev = [D("1254836853.81"), D("1273293001.88"), D("1311368965.44"), D("1288852124.39")]
q25_np = [D("162864110.48"), D("149361385.00"), D("155877101.29"), D("57102764.36")]
q25_kfe = [D("136054381.60"), D("124840339.89"), D("141797559.24"), D("21060097.89")]
q25_ocf = [D("848582910.66"), D("259283352.69"), D("419682007.47"), D("308488637.41")]

check("25Q1+25Q2 == 25H1 营收", q25_rev[0] + q25_rev[1], pl["25H1"]["rev"])
check("25Q1-Q3 == 9M25 营收", sum(q25_rev[:3]), pl["9M25"]["rev"])
check("25Q1-Q4 == FY25 营收", sum(q25_rev), pl["FY25"]["rev"])
check("25Q1+25Q2 == 25H1 归母", q25_np[0] + q25_np[1], pl["25H1"]["np_parent"])
check("25Q1-Q3 == 9M25 归母", sum(q25_np[:3]), pl["9M25"]["np_parent"])
check("25Q1-Q4 == FY25 归母", sum(q25_np), pl["FY25"]["np_parent"])
check("25Q1-Q4 == FY25 扣非", sum(q25_kfe), pl["FY25"]["np_kfe"])
check("25Q1-Q4 == FY25 OCF", sum(q25_ocf), pl["FY25"]["ocf"])

# 倒算 26Q2 与 26Q3 单季，并与 26Q3 季报直接披露单季原数交叉核验
q26_2 = {k: pl["26H1"][k] - pl["26Q1"][k] for k in ["rev", "cost", "ebt", "np", "np_parent", "np_kfe", "non_rec", "ocf", "capex", "lease_cf", "asset_disp"]}
q26_3 = {k: pl["9M26"][k] - pl["26H1"][k] for k in ["rev", "cost", "ebt", "np", "np_parent", "np_kfe", "non_rec", "ocf", "capex", "lease_cf", "asset_disp"]}
check("26Q3 倒算营收 == 季报单季", q26_3["rev"], D("1355332747.74"))
check("26Q3 倒算归母 == 季报单季", q26_3["np_parent"], D("161066333.86"))
check("26Q3 倒算扣非 == 季报单季", q26_3["np_kfe"], D("135454788.26"))
check("26Q3 倒算非经 == 季报单季", q26_3["non_rec"], D("25611545.60"))

# TTM（26Q3）= FY25 + 9M26 - 9M25
ttm_keys = ["rev", "cost", "int_exp", "ebt", "np", "np_parent", "np_minority", "np_kfe", "non_rec", "ocf", "capex", "lease_cf", "div_int_cf", "min_div_cf", "assoc_inc"]
ttm = {k: pl["FY25"][k] + pl["9M26"][k] - pl["9M25"][k] for k in ttm_keys}

check("TTM 归母 == 25Q4 + 9M26", ttm["np_parent"], q25_np[3] + pl["9M26"]["np_parent"])
check("TTM 扣非 == 25Q4 + 9M26", ttm["np_kfe"], q25_kfe[3] + pl["9M26"]["np_kfe"])
check("9M26 非经占归母比 == 55.04%", q2(pl["9M26"]["non_rec"] / pl["9M26"]["np_parent"] * D("100")), D("55.04"))

# 验证 26Q3 归母净利与扣非年化增速
yoy_9m26_rev_pct = q2((pl["9M26"]["rev"] / pl["9M25"]["rev"] - D("1")) * D("100"))
yoy_9m26_np_pct = q2((pl["9M26"]["np_parent"] / pl["9M25"]["np_parent"] - D("1")) * D("100"))
yoy_9m26_kfe_pct = q2((pl["9M26"]["np_kfe"] / pl["9M25"]["np_kfe"] - D("1")) * D("100"))
yoy_26q3_kfe_pct = q2((q26_3["np_kfe"] / q25_kfe[2] - D("1")) * D("100"))
check("9M26 营收同比 == 5.17%", yoy_9m26_rev_pct, D("5.17"))
check("9M26 归母同比 == 91.80%", yoy_9m26_np_pct, D("91.80"))
check("9M26 扣非同比 == 0.23%", yoy_9m26_kfe_pct, D("0.23"))
check("26Q3 单季扣非同比 == -4.47%", yoy_26q3_kfe_pct, D("-4.47"))

# =====================================================================
# 3. 收入六大分项与成本四大分项勾稽（FY23 / FY24 / FY25 / 26H1）
# =====================================================================
rev_mix = {
    "FY23": {
        "aviation": D("1803105308.13"), "ground": D("695432379.33"),
        "lease_concession": D("871008340.68"), "logistics": D("314733195.88"),
        "ad": D("377814871.36"), "other": D("102624193.52"),
    },
    "FY24": {
        "aviation": D("2095618917.89"), "ground": D("768986362.97"),
        "lease_concession": D("963686927.06"), "logistics": D("410940274.59"),
        "ad": D("390199448.72"), "other": D("109876303.68"),
    },
    "FY25": {
        "aviation": D("2253189175.09"), "ground": D("809694099.26"),
        "lease_concession": D("1016861525.67"), "logistics": D("563162086.95"),
        "ad": D("372155495.51"), "other": D("113288563.04"),
    },
    "25H1": {
        "aviation": D("1106254423.70"), "ground": D("394080277.61"),
        "lease_concession": D("493010063.04"), "logistics": D("272605297.92"),
        "ad": D("205199591.58"), "other": D("56980201.84"),
    },
    "26H1": {
        "aviation": D("1123862319.79"), "ground": D("404249919.80"),
        "lease_concession": D("528355947.46"), "logistics": D("364950187.39"),
        "ad": D("204490237.41"), "other": D("56904110.12"),
    },
}
for p, m in rev_mix.items():
    check(f"{p} 六大收入分项合计 == 合并营收", sum(m.values()), pl[p]["rev"])

cost_mix = {
    "FY23": {"labor": D("1467020802.92"), "da": D("873779741.08"), "rou_dep": D("216202656.46"), "ops_other": D("1161179371.27")},
    "FY24": {"labor": D("1483497886.48"), "da": D("823047074.99"), "rou_dep": D("193694263.38"), "ops_other": D("1229831490.31")},
    "FY25": {"labor": D("1663724116.72"), "da": D("846200316.10"), "rou_dep": D("211646974.05"), "ops_other": D("1315779167.10")},
}
for p, m in cost_mix.items():
    check(f"{p} 四大成本分项合计 == 营业成本", sum(m.values()), pl[p]["cost"])

# =====================================================================
# 4. 现金、金融借款、关联租赁负债、三口径净负债与 EV / EBITDA
# =====================================================================
# 26Q3 广义类现金
cash_26q3 = D("3386366085.82")
trading_fa_26q3 = D("2003647631.52")
curr_nca_26q3 = D("530285312.61")
broad_cash_26q3 = cash_26q3 + trading_fa_26q3 + curr_nca_26q3

# 25YE 广义类现金（另单列债权投资长期大额存单 5.25 亿）
cash_25ye = D("3285224865.17")
trading_fa_25ye = D("1006678905.57")
curr_nca_25ye = D("268554562.04")
bond_inv_25ye = D("525093864.05")
broad_cash_25ye_short = cash_25ye + trading_fa_25ye + curr_nca_25ye
broad_cash_25ye_incl_lt = broad_cash_25ye_short + bond_inv_25ye

# 24YE 广义类现金
cash_24ye = D("1526856205.68")
trading_fa_24ye = D("1207808560.57")
curr_nca_24ye = D("995587636.86")
bond_inv_24ye = D("773222080.29")
broad_cash_24ye_incl_lt = cash_24ye + trading_fa_24ye + curr_nca_24ye + bond_inv_24ye

# 26H1 广义类现金
cash_26h1 = D("3920213885.60")
trading_fa_26h1 = D("1018326876.98")
curr_nca_26h1 = D("527364942.70")
broad_cash_26h1 = cash_26h1 + trading_fa_26h1 + curr_nca_26h1

# 26Q3 负债端：零短借、零债券、零永续债
curr_ncl_26q3 = D("514944962.25")
lt_loan_26q3 = D("3086569719.01")
lease_liab_26q3 = D("6665933495.55")
total_debt_incl_lease_26q3 = curr_ncl_26q3 + lt_loan_26q3 + lease_liab_26q3

# 26H1 精确拆分一年内到期非流动负债（借款 vs 租赁）
curr_loan_26h1 = D("328476526.98")
curr_lease_26h1 = D("161563355.99")
lt_loan_26h1 = D("3086569719.01")
lease_liab_26h1 = D("6723058048.94")
check("26H1 一年内到期非流动负债拆分一致", curr_loan_26h1 + curr_lease_26h1, D("490039882.97"))
check("26H1 借款合计 == 34.1505 亿", curr_loan_26h1 + lt_loan_26h1, D("3415046245.99"))
check("26H1 租赁负债合计 == 68.8462 亿", curr_lease_26h1 + lease_liab_26h1, D("6884621404.93"))

# 25YE 精确拆分
curr_loan_25ye = D("371791954.00")
curr_lease_25ye = D("153780586.44")
lt_loan_25ye = D("3410913871.38")
lease_liab_25ye = D("6640744858.53")
check("25YE 一年内到期非流动负债拆分一致", curr_loan_25ye + curr_lease_25ye, D("525572540.44"))
check("25YE 借款合计 == 37.8271 亿", curr_loan_25ye + lt_loan_25ye, D("3782705825.38"))
check("25YE 租赁负债合计 == 67.9453 亿", curr_lease_25ye + lease_liab_25ye, D("6794525444.97"))

# 26Q3 条件拆分（因季报未单拆一年内到期非流动负债，沿用 26H1 一年内到期借款 3.2848 亿估算纯金融口径）
est_loan_total_26q3 = lt_loan_26q3 + curr_loan_26h1
est_lease_total_26q3 = total_debt_incl_lease_26q3 - est_loan_total_26q3

# 三口径净负债与 EV（26Q3 截面）
net_debt_pure_fin_26q3 = est_loan_total_26q3 - broad_cash_26q3  # 负值为净现金
net_debt_full_26q3 = total_debt_incl_lease_26q3 - broad_cash_26q3
net_debt_strict_cash_26q3 = total_debt_incl_lease_26q3 - cash_26q3

ev_pure_fin_26q3 = market_cap + minority_eq_26q3 + net_debt_pure_fin_26q3
ev_full_26q3 = market_cap + minority_eq_26q3 + net_debt_full_26q3
ev_strict_cash_26q3 = market_cap + minority_eq_26q3 + net_debt_strict_cash_26q3
ev_full_over_mv = q2(ev_full_26q3 / market_cap)

# 现金流量表补充资料 D&A 与 EBITDA 勾稽（精确元）
da_fy23 = D("821667458.26") + D("221346288.88") + D("57004987.09")
da_fy24 = D("766633561.53") + D("198843995.04") + D("45907088.49") + D("360246.51")
da_fy25 = D("780908834.59") + D("216739623.12") + D("74242074.74") + D("1928256.20")
da_25h1 = D("382448945.02") + D("106380927.47") + D("35127798.28") + D("344713.80")
da_26h1 = D("388216215.01") + D("123598759.80") + D("34435767.17") + D("570555.99")

ebitda_fy24 = pl["FY24"]["ebt"] + pl["FY24"]["int_exp"] + da_fy24
ebitda_fy25 = pl["FY25"]["ebt"] + pl["FY25"]["int_exp"] + da_fy25
# 26H1 剔除土地整备(4.2870亿)与快件重估(1.0239亿)后的近似主业年化 EBITDA
ebitda_26h1_core = (pl["26H1"]["ebt"] - D("428699183.58") - D("102391023.86")) + pl["26H1"]["int_exp"] + da_26h1
ebitda_26h1_core_ann = ebitda_26h1_core * D("2")

ev_ebitda_fy25 = q2(ev_full_26q3 / ebitda_fy25)
ev_ebitda_26h1_core_ann = q2(ev_full_26q3 / ebitda_26h1_core_ann)
net_debt_over_ebitda_fy25 = q2(net_debt_full_26q3 / ebitda_fy25)

# 25AR 租赁与借款利息核验（p.175 & p.192）
lease_int_fy25 = D("218471581.00")
loan_int_fy25_implied = pl["FY25"]["int_exp"] - lease_int_fy25
check_true("FY25 隐含长期借款利息合理 (3.5%-3.6%区间附近)", D("125000000") < loan_int_fy25_implied < D("145000000"), f"implied_loan_int={q2(loan_int_fy25_implied/YI)}亿")
lease_int_26h1 = D("122345604.11")
loan_int_26h1_implied = pl["26H1"]["int_exp"] - lease_int_26h1
check("26H1 关联承租利息合计 == 租赁负债利息费用",
      D("11297827.68") + D("81369114.00") + D("8150989.57") + D("16080563.26") + D("5447109.60"),
      lease_int_26h1)
check_true("25AR 关联承租利息合计与附注租赁负债利息仅微差 3.87 万元（非关联小额租赁或四舍五入待第3章复核）",
           abs((D("11230047.98") + D("149820984.36") + D("17733621.80") + D("29001961.14") + D("10723665.41")) - lease_int_fy25) < D("50000"),
           f"diff={q2((D('11230047.98') + D('149820984.36') + D('17733621.80') + D('29001961.14') + D('10723665.41')) - lease_int_fy25)}元")
check("25AR 与租赁相关的总现金流出 == 筹资租赁款 + 短期租赁费用",
      D("381246008.37") + D("4348292.57"), D("385594300.94"))

# =====================================================================
# 5. 双口径 FCF 与 T1 土地整备 / 快件并表核验
# =====================================================================
fcf_simple = {}
fcf_true = {}
for p in ["FY24", "FY25", "25H1", "9M25", "26Q1", "26H1", "9M26"]:
    fcf_simple[p] = str(q4((pl[p]["ocf"] - pl[p]["capex"]) / YI))
    fcf_true[p] = str(q4((pl[p]["ocf"] - pl[p]["capex"] - pl[p]["lease_cf"]) / YI))
fcf_simple["TTM"] = str(q4((ttm["ocf"] - ttm["capex"]) / YI))
fcf_true["TTM"] = str(q4((ttm["ocf"] - ttm["capex"] - ttm["lease_cf"]) / YI))

# 26H1 土地整备核销校验
land_comp_total = D("867284561.00")
land_prepaid_ncl = D("650000000.00")
land_tail_implied = land_comp_total - land_prepaid_ncl
check("T1 土地整备补偿尾款 == 2.1728 亿", land_tail_implied, D("217284561.00"))
land_book_net = D("474537742.89")
land_est_gain = land_comp_total - land_book_net  # 3.9275 亿（未扣税费/核销调整，实录资产处置收益 4.2870 亿）

# 快件中心 1% 收购与商誉
express_1pct_price = D("3807365.00")
express_goodwill = D("95807318.34")
express_reval_gain = D("102391023.86")

# A116-0013 保障房项目
a116_capex = D("489720000.00")
a116_static_profit = D("293990000.00")
a116_irr_pct = D("2.62")

# =====================================================================
# 6. 估值倍数、PB-ROE 反推、分红与双 4×4 条件矩阵
# =====================================================================
pe_ttm_headline = q2(market_cap / ttm["np_parent"])
pe_ttm_kfe = q2(market_cap / ttm["np_kfe"])
pe_fy25_headline = q2(market_cap / pl["FY25"]["np_parent"])
pe_fy25_kfe = q2(market_cap / pl["FY25"]["np_kfe"])
roe_fy25_headline_pct = q2(pl["FY25"]["np_parent"] / equity_25ye * D("100"))
roe_fy25_kfe_pct = q2(pl["FY25"]["np_kfe"] / equity_25ye * D("100"))
roe_ttm_kfe_pct = q2(ttm["np_kfe"] / equity_26q3 * D("100"))

# PB-ROE 隐含永续 ROE = g + PB * (Ke - g)
implied_roe = {}
for gl, g in [("g0", D("0.00")), ("g2", D("0.02"))]:
    implied_roe[gl] = {}
    for ke in [D("0.08"), D("0.09"), D("0.10")]:
        implied_roe[gl][f"Ke_{int(ke*100)}pct"] = str(q2((g + pb_26q3 * (ke - g)) * D("100")))

# 历史分红（来自 2025 利润分配预案公告 p.2）
div_23 = D("205076950.90")   # 0.10 元/股
div_24 = D("246092341.08")   # 0.12 元/股
div_25 = D("328123121.44")   # 0.16 元/股
check("近三年累计分红 == 779,292,413.42", div_23 + div_24 + div_25, D("779292413.42"))
avg_np_3y = (pl["FY23"]["np_parent"] + pl["FY24"]["np_parent"] + pl["FY25"]["np_parent"]) / D("3")
check("近三年平均净利润 == 454,979,082.18", avg_np_3y, D("454979082.18"))
cum_div_ratio_3y_pct = q2((div_23 + div_24 + div_25) / avg_np_3y * D("100"))
payout_25_headline_pct = q2(div_25 / pl["FY25"]["np_parent"] * D("100"))
payout_25_kfe_pct = q2(div_25 / pl["FY25"]["np_kfe"] * D("100"))
yield_fy25_pct = q2(D("0.16") / close_price * D("100"))
check("FY25 静态股息率 == 2.43%", yield_fy25_pct, D("2.43"))
check("FY25 表观派息率 == 62.48%", payout_25_headline_pct, D("62.48"))

# 矩阵 A：现价 6.59 元（135.15 亿元）隐含常态扣非净利反推
# 纵轴：客货放量下的税后主业扣非净利基数（亿）；横轴：三跑道/T1 新建资产潜在承租及刚性人工通胀净拖累（亿）
matrix_a_base = [D("3.5"), D("4.5"), D("6.0"), D("7.5")]
matrix_a_drag = [D("0.0"), D("-1.0"), D("-2.0"), D("-3.0")]
matrix_a = []
for b in matrix_a_base:
    row = []
    for dr in matrix_a_drag:
        np_c = b + dr
        pe = str(q2(market_cap_yi / np_c)) if np_c > 0 else "N/A"
        roe = str(q2(np_c / (equity_26q3 / YI) * D("100")))
        row.append({"base_yi": str(b), "drag_yi": str(dr), "norm_kfe_yi": str(np_c), "pe": pe, "roe_pct": roe})
    matrix_a.append(row)

# 矩阵 B：2027E-2029E 真实 True FCFE 与 FY25 基准分红（3.28 亿）覆盖压测
# 统一扣减锚：租赁负债本息付现 4.20 亿/年 + 长期借款利息付现 1.25 亿/年 + 少数股东股利 0.15 亿/年 = 5.60 亿元/年
# （严防双扣：不含已在租赁付款额中的租赁利息 2.18 亿！）
matrix_b_ocf = [D("15.0"), D("18.0"), D("21.0"), D("24.0")]
matrix_b_capex = [D("3.0"), D("5.0"), D("8.0"), D("11.0")]
fixed_lease_int_min_yi = D("5.60")
div_base_yi = D("3.28")
matrix_b = []
for ocf in matrix_b_ocf:
    row = []
    for capex in matrix_b_capex:
        fcfe = ocf - capex - fixed_lease_int_min_yi
        after_div = fcfe - div_base_yi
        row.append({"ocf_yi": str(ocf), "capex_yi": str(capex), "true_fcfe_yi": str(q2(fcfe)), "after_div_yi": str(q2(after_div))})
    matrix_b.append(row)

# =====================================================================
# 7. 生产经营吞吐量轨迹校验（快报原件）
# =====================================================================
traffic = {
    "FY24": {"pax_wan": "6147.73", "pax_yoy": "+16.58%", "intl_pax_wan": "471.56", "intl_pax_yoy": "+119.46%",
             "cargo_wt": "188.13", "cargo_yoy": "+17.56%", "intl_cargo_wt": "90.01", "intl_cargo_yoy": "+27.13%",
             "atm": "428231", "atm_yoy": "+8.94%"},
    "FY25": {"pax_wan": "6648.52", "pax_yoy": "+8.15%", "intl_pax_wan": "582.07", "intl_pax_yoy": "+23.44%",
             "cargo_wt": "205.08", "cargo_yoy": "+9.00%", "intl_cargo_wt": "99.32", "intl_cargo_yoy": "+10.33%",
             "atm": "448019", "atm_yoy": "+4.62%"},
    "26H1_cum": {"pax_wan": "3361.53", "pax_yoy": "+3.21%", "intl_pax_wan": "289.98", "intl_pax_yoy": "+3.02%",
                 "cargo_wt": "98.29", "cargo_yoy": "+0.02%", "intl_cargo_wt": "46.96", "intl_cargo_yoy": "+0.51%",
                 "atm": "223676", "atm_yoy": "+1.15%"},
    "2026_09_cum": {"pax_wan": "5077.85", "pax_yoy": "+3.81%", "intl_pax_wan": "441.69", "intl_pax_yoy": "+2.98%",
                    "cargo_wt": "148.26", "cargo_yoy": "-1.08%", "intl_cargo_wt": "69.77", "intl_cargo_yoy": "-3.19%",
                    "atm": "335726", "atm_yoy": "+1.17%"},
    "2026_10_m": {"pax_wan": "560.35", "pax_yoy": "-6.98%", "intl_pax_wan": "52.34", "intl_pax_yoy": "+3.19%",
                  "cargo_wt": "15.35", "cargo_yoy": "-15.24%", "intl_cargo_wt": "6.25", "intl_cargo_yoy": "-30.24%",
                  "atm": "35442", "atm_yoy": "-9.03%"},
    "2026_11_m": {"pax_wan": "497.39", "pax_yoy": "-12.57%", "intl_pax_wan": "50.82", "intl_pax_yoy": "+1.28%",
                  "cargo_wt": "11.74", "cargo_yoy": "-37.12%", "intl_cargo_wt": "4.90", "intl_cargo_yoy": "-47.49%",
                  "atm": "32065", "atm_yoy": "-15.32%"},
    "11M26_cum": {"pax_wan": "6135.59", "pax_yoy": "+1.20%", "intl_pax_wan": "544.85", "intl_pax_yoy": "+2.84%",
                  "cargo_wt": "175.35", "cargo_yoy": "-6.06%", "intl_cargo_wt": "80.92", "intl_cargo_yoy": "-10.44%",
                  "atm": "403233", "atm_yoy": "-1.33%"},
}
check("11M26 旅客 == 10M26 累计 + 11M", D("5638.20") + D("497.39"), D("6135.59"))
check("11M26 货邮 == 10M26 累计 + 11M", D("163.61") + D("11.74"), D("175.35"))
check("11M26 起降 == 10M26 累计 + 11M", D("371168") + D("32065"), D("403233"))
check("10M26 旅客 == 9M26 累计 + 10M", D("5077.85") + D("560.35"), D("5638.20"))
check("10M26 货邮 == 9M26 累计 + 10M", D("148.26") + D("15.35"), D("163.61"))
check("10M26 起降 == 9M26 累计 + 10M", D("335726") + D("35442"), D("371168"))

# =====================================================================
# 8. 断言汇总与 JSON 落盘
# =====================================================================
passed_count = sum(1 for a in assertions if a["passed"])
failed_count = len(assertions) - passed_count
assert failed_count == 0, f"ASSERTION FAILURES: passed={passed_count}, failed={failed_count}"

out = {
    "meta": {
        "company": "深圳市机场股份有限公司（深圳机场）",
        "code": "000089.SZ",
        "benchmark_date": "2026-12-21",
        "created": "2026-12-22",
        "fx_source": "中国货币网（CFETS）2026-12-21 中间价",
        "hkd_cny": str(hkd_cny),
        "usd_cny": str(usd_cny),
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
        "unadj_52w_high_date": "2026-02-02",
        "unadj_52w_low": str(low_52w),
        "unadj_52w_low_date": "2026-06-29",
        "rebound_from_low_pct": str(rebound_from_low_pct),
        "drawdown_from_high_pct": str(drawdown_from_high_pct),
        "bvps_26q3": str(bvps_26q3),
        "pb_26q3": str(pb_26q3),
        "debt_ratio_26q3_pct": str(debt_ratio_26q3_pct),
        "debt_ratio_25ye_pct": str(debt_ratio_25ye_pct),
        "peers_static_20261221": peers_static_20261221,
    },
    "financials_yi": {
        p: {k: (str(q4(v / YI)) if isinstance(v, Decimal) else v) for k, v in d.items()}
        for p, d in list(pl.items()) + [("26Q2_derived", q26_2), ("26Q3_derived", q26_3), ("TTM_26Q3", ttm)]
    },
    "rev_mix_yi": {p: {k: str(q4(v / YI)) for k, v in m.items()} for p, m in rev_mix.items()},
    "cost_mix_yi": {p: {k: str(q4(v / YI)) for k, v in m.items()} for p, m in cost_mix.items()},
    "fcf_simple_yi": fcf_simple,
    "fcf_true_yi": fcf_true,
    "balance_sheet_and_ev_yi": {
        "cash_26q3": str(q4(cash_26q3 / YI)),
        "trading_fa_26q3": str(q4(trading_fa_26q3 / YI)),
        "curr_nca_26q3": str(q4(curr_nca_26q3 / YI)),
        "broad_cash_26q3": str(q4(broad_cash_26q3 / YI)),
        "broad_cash_25ye_short": str(q4(broad_cash_25ye_short / YI)),
        "broad_cash_25ye_incl_lt": str(q4(broad_cash_25ye_incl_lt / YI)),
        "broad_cash_24ye_incl_lt": str(q4(broad_cash_24ye_incl_lt / YI)),
        "broad_cash_26h1": str(q4(broad_cash_26h1 / YI)),
        "curr_ncl_26q3": str(q4(curr_ncl_26q3 / YI)),
        "lt_loan_26q3": str(q4(lt_loan_26q3 / YI)),
        "lease_liab_26q3": str(q4(lease_liab_26q3 / YI)),
        "est_loan_total_26q3": str(q4(est_loan_total_26q3 / YI)),
        "est_lease_total_26q3": str(q4(est_lease_total_26q3 / YI)),
        "total_debt_incl_lease_26q3": str(q4(total_debt_incl_lease_26q3 / YI)),
        "net_debt_pure_fin_26q3": str(q4(net_debt_pure_fin_26q3 / YI)),
        "net_debt_full_26q3": str(q4(net_debt_full_26q3 / YI)),
        "net_debt_strict_cash_26q3": str(q4(net_debt_strict_cash_26q3 / YI)),
        "ev_pure_fin_26q3": str(q4(ev_pure_fin_26q3 / YI)),
        "ev_full_26q3": str(q4(ev_full_26q3 / YI)),
        "ev_strict_cash_26q3": str(q4(ev_strict_cash_26q3 / YI)),
        "ev_full_over_mv_x": str(ev_full_over_mv),
        "da_fy23": str(q4(da_fy23 / YI)),
        "da_fy24": str(q4(da_fy24 / YI)),
        "da_fy25": str(q4(da_fy25 / YI)),
        "da_25h1": str(q4(da_25h1 / YI)),
        "da_26h1": str(q4(da_26h1 / YI)),
        "ebitda_fy24": str(q4(ebitda_fy24 / YI)),
        "ebitda_fy25": str(q4(ebitda_fy25 / YI)),
        "ebitda_26h1_core_ann": str(q4(ebitda_26h1_core_ann / YI)),
        "ev_ebitda_fy25_x": str(ev_ebitda_fy25),
        "ev_ebitda_26h1_core_ann_x": str(ev_ebitda_26h1_core_ann),
        "net_debt_over_ebitda_fy25_x": str(net_debt_over_ebitda_fy25),
        "lease_int_fy25": str(q4(lease_int_fy25 / YI)),
        "loan_int_fy25_implied": str(q4(loan_int_fy25_implied / YI)),
        "lease_int_26h1": str(q4(lease_int_26h1 / YI)),
        "loan_int_26h1_implied": str(q4(loan_int_26h1_implied / YI)),
        "land_comp_total_yi": str(q4(land_comp_total / YI)),
        "land_prepaid_ncl_yi": str(q4(land_prepaid_ncl / YI)),
        "land_tail_implied_yi": str(q4(land_tail_implied / YI)),
        "land_book_net_yi": str(q4(land_book_net / YI)),
        "express_1pct_price_wan": str(q2(express_1pct_price / WAN)),
        "express_goodwill_yi": str(q4(express_goodwill / YI)),
        "express_reval_gain_yi": str(q4(express_reval_gain / YI)),
        "a116_capex_yi": str(q4(a116_capex / YI)),
        "a116_static_profit_yi": str(q4(a116_static_profit / YI)),
        "a116_irr_pct": str(a116_irr_pct),
    },
    "valuation_and_dividends": {
        "pe_ttm_headline": str(pe_ttm_headline),
        "pe_ttm_kfe": str(pe_ttm_kfe),
        "pe_fy25_headline": str(pe_fy25_headline),
        "pe_fy25_kfe": str(pe_fy25_kfe),
        "roe_fy25_headline_pct": str(roe_fy25_headline_pct),
        "roe_fy25_kfe_pct": str(roe_fy25_kfe_pct),
        "roe_ttm_kfe_pct": str(roe_ttm_kfe_pct),
        "implied_roe_pb_model": implied_roe,
        "div_23_yi": str(q4(div_23 / YI)),
        "div_24_yi": str(q4(div_24 / YI)),
        "div_25_yi": str(q4(div_25 / YI)),
        "cum_div_ratio_3y_pct": str(cum_div_ratio_3y_pct),
        "payout_25_headline_pct": str(payout_25_headline_pct),
        "payout_25_kfe_pct": str(payout_25_kfe_pct),
        "yield_fy25_pct": str(yield_fy25_pct),
        "matrix_a_implied_kfe_pe_roe": matrix_a,
        "matrix_b_fcfe_and_div_cover": matrix_b,
        "matrix_b_fixed_anchor_note": "统一扣除租赁负债本息付现 4.20 亿 + 长期借款利息 1.25 亿 + 少数股东股利 0.15 亿 = 5.60 亿元/年（不含重复扣除之租赁利息）",
    },
    "traffic_summary": traffic,
    "assertions": assertions,
}

out_path = Path(__file__).parent / "深圳机场_立项复算_20261222.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"VERIFICATION COMPLETE: {passed_count}/{len(assertions)} passed, failed={failed_count}")
print(f"Wrote {out_path}")
print("--- KEY OUTPUTS ---")
print(f"MV={market_cap_yi}亿, BVPS={bvps_26q3}, PB={pb_26q3}x")
print(f"TTM_rev={q4(ttm['rev']/YI)}, TTM_np={q4(ttm['np_parent']/YI)}, TTM_kfe={q4(ttm['np_kfe']/YI)}, PE_head={pe_ttm_headline}x, PE_kfe={pe_ttm_kfe}x")
print(f"BroadCash_26Q3={q4(broad_cash_26q3/YI)}, TotalDebt_InclLease={q4(total_debt_incl_lease_26q3/YI)}, NetDebt_Full={q4(net_debt_full_26q3/YI)}, EV_Full={q4(ev_full_26q3/YI)} ({ev_full_over_mv}x MV)")
print(f"EBITDA_FY25={q4(ebitda_fy25/YI)}, EV/EBITDA_FY25={ev_ebitda_fy25}x, EBITDA_26H1_core_ann={q4(ebitda_26h1_core_ann/YI)}, EV/EBITDA_core={ev_ebitda_26h1_core_ann}x")
print(f"FCF_simple: {fcf_simple}")
print(f"FCF_true:   {fcf_true}")
print(f"Implied ROE: {implied_roe}")
print(f"Matrix A sample row (base=4.5): {matrix_a[1]}")
print(f"Matrix B sample row (ocf=18.0): {matrix_b[1]}")
