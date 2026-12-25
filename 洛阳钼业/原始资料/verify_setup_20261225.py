#!/usr/bin/env python3
"""
洛阳钼业（603993.SH / 03993.HK）立项 28 位 Decimal 零残差复算与校验脚本
基准日：2026-12-24（A 股 15:00 全日收盘；港股圣诞前夕 12:00 半日收盘；美股 12-24 半日收盘）
输出：洛阳钼业_立项复算_20261225.json
说明：本脚本纯标准库、无外部临时目录依赖，仅作研究核验，不构成投资建议、不设目标价、不赋主观概率。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")
E4 = D("10000")


def r(val, ndigits=4):
    q = D("1") if ndigits == 0 else D("1." + "0" * ndigits)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, ndigits=4):
    return float(r(val, ndigits))


def pct(num, den, ndigits=2):
    return r((num / den) * D("100"), ndigits)


passed = 0
failed = 0
checks = []


def check_eq(name, a, b, tol=D("0.02")):
    global passed, failed
    diff = abs(a - b)
    ok = diff <= tol
    checks.append({"name": name, "ok": ok, "diff": str(diff)})
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: a={a} b={b} diff={diff} tol={tol}")


def check_true(name, cond, detail=""):
    global passed, failed
    checks.append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: {detail}")


# ============================================================
# 1. 行情、52周区间、CFETS 官方汇率、股本（0.20元面值）与 2027 零息 CB
# ============================================================
trade_date = "2026-12-24"
px_a = D("12.520")          # 603993.SH 2026-12-24 15:00 全日收盘（CNY）
px_h_hkd = D("11.310")      # 03993.HK 2026-12-24 12:00 半日收盘（HKD）

# 52周不复权日线（A: 2025-12-24~2026-12-24 243交易日; H: 247交易日）
hi_a_intra, lo_a_intra = D("28.780"), D("11.260")  # 2026-01-29 / 2026-11-20
hi_a_close, lo_a_close = D("27.030"), D("11.600")  # 2026-01-29 / 2026-11-25
hi_h_intra, lo_h_intra = D("25.240"), D("9.855")   # 2026-01-29 / 2026-11-25
hi_h_close, lo_h_close = D("24.780"), D("9.945")   # 2026-03-02 / 2026-11-25

# CFETS 2026-12-24 09:15 官方人民币汇率中间价
fx = {
    "USD/CNY": D("6.7040"),
    "HKD/CNY": D("0.85545"),
    "EUR/CNY": D("7.1581"),
    "GBP/CNY": D("8.5509"),
    "AUD/CNY": D("4.3603"),
    "CAD/CNY": D("4.6675"),
}

px_h_cny = px_h_hkd * fx["HKD/CNY"]
ah_premium_pct = (px_a / px_h_cny - D("1")) * D("100")
check_eq("H股折人民币价格", px_h_cny, D("9.6751"), D("0.0001"))
check_eq("A/H溢价率(%)", ah_premium_pct, D("29.4038"), D("0.001"))
check_true("A/H溢价超过25%税务无差异线", ah_premium_pct > D("25"), f"{r(ah_premium_pct, 2)}%")

dd_a_intra = (px_a / hi_a_intra - D("1")) * D("100")
rb_a_intra = (px_a / lo_a_intra - D("1")) * D("100")
dd_a_close = (px_a / hi_a_close - D("1")) * D("100")
rb_a_close = (px_a / lo_a_close - D("1")) * D("100")
dd_h_intra = (px_h_hkd / hi_h_intra - D("1")) * D("100")
rb_h_intra = (px_h_hkd / lo_h_intra - D("1")) * D("100")
dd_h_close = (px_h_hkd / hi_h_close - D("1")) * D("100")
rb_h_close = (px_h_hkd / lo_h_close - D("1")) * D("100")

# 股本结构（核自 2026-12-22 翌日披露报表，注意每股面值 RMB 0.20！）
par_value = D("0.20")
shares_a_issued = D("17460842176")
shares_a_treasury = D("57686300")        # 2026-11 回购 34,572,500 + 2026-12 至 12-22 回购增至 57,686,300（非注销出售式）
shares_a_ex_treasury = shares_a_issued - shares_a_treasury
shares_h_issued = D("3933468000")        # 零库存
shares_basic_issued = shares_a_issued + shares_h_issued
shares_basic_ex_treasury = shares_a_ex_treasury + shares_h_issued

check_eq("A股剔库存勾稽", shares_a_ex_treasury, D("17403155876"), D("0"))
check_eq("总已发行股本(2026-12-22)", shares_basic_issued, D("21394310176"), D("0"))
check_eq("实收资本×5=总股本(0.20元面值)", D("4278862035.20") / par_value, shares_basic_issued, D("0"))
check_eq("2025两次注销后股本变化校验", D("21599240583") - D("99999964") - D("104930443"), shares_basic_issued, D("0"))

# 2027 到期 $1.2B 零息有担保可换股债券（2026-01-26 发行，2027-01-24 到期，100% 本金到期赎回）
cb2027_usd = D("1200000000")
cb2027_net_usd = D("1187500000")
cb2027_face_cny = cb2027_usd * fx["USD/CNY"]
cb2027_init_conv_hkd = D("28.03")
cb2027_conv_hkd = D("27.55")             # 2026-05-27 生效（派息调价）
cb2027_init_shares = D("333739565")
cb2027_adj_shares = D("339554265")
cb2027_carrying_debt_26h1 = D("7959231885.35")
cb2027_equity_comp = D("292087876.54")
cb2027_otm_pct = (px_h_hkd / cb2027_conv_hkd - D("1")) * D("100")

check_true("2027CB深度价外(<-50%)", cb2027_otm_pct < D("-50"), f"{r(cb2027_otm_pct, 2)}%")
check_eq("2027CB占已发行H股比例(%)", pct(cb2027_adj_shares, shares_h_issued, 2), D("8.63"), D("0.01"))
check_eq("2027CB占已发行总股本比例(%)", pct(cb2027_adj_shares, shares_basic_issued, 2), D("1.59"), D("0.01"))
check_eq("2027CB账面负债+权益≈募集净额估", (cb2027_carrying_debt_26h1 + cb2027_equity_comp) / E8, D("82.51"), D("0.02"))

# 前两大股东（2026Q3）
sh_cathay = D("5333220000")      # 鸿商产业控股（A 5,030,220,000 + H 303,000,000）
sh_catl = D("5329780425")        # 洛阳时代资源控股（宁德时代，原洛阳矿业）
check_eq("鸿商A+H合计", D("5030220000") + D("303000000"), sh_cathay, D("0"))
check_eq("前两大股东持股差(股)", sh_cathay - sh_catl, D("3439575"), D("0"))
check_eq("前两大股东持股差(pp)", pct(sh_cathay - sh_catl, shares_basic_issued, 4), D("0.0161"), D("0.001"))
check_eq("前两大股东合计占比(%)", pct(sh_cathay + sh_catl, shares_basic_issued, 2), D("49.84"), D("0.02"))

# ============================================================
# 2. FY22–TTM(26Q3) 损益表与单季零残差闭合（单位：元）
# ============================================================
pl = {
    "FY22": {
        "rev": D("172990857221.36"), "cost": D("156926248131.67"),
        "tax_levy": D("1235110800.28"), "sell": D("97171422.69"), "admin": D("1790812081.35"),
        "rd": D("388609726.55"), "fin": D("1808465367.08"), "int_exp": D("2795047621.88"), "int_inc": D("1189038307.66"),
        "inv": D("725919489.77"), "assoc": D("645307049.56"), "fv": D("-1610830289.45"),
        "cred_imp": D("-19677971.29"), "asset_imp": D("-65273094.66"),
        "ebt": D("9804466705.79"), "itax": D("2612765878.42"),
        "np": D("7191700827.37"), "attr": D("6066946564.19"), "mi": D("1124754263.18"),
        "ded": None,
    },
    "FY23": {
        "rev": D("186268971920.54"), "cost": D("168158197786.94"),
        "tax_levy": D("3084375433.21"), "sell": D("155415623.44"), "admin": D("2386530147.14"),
        "rd": D("327085170.70"), "fin": D("3003843245.97"), "int_exp": D("4138052209.88"), "int_inc": D("1643253592.10"),
        "inv": D("2483302857.88"), "assoc": D("374876198.04"), "fv": D("1680503555.45"),
        "cred_imp": D("-3664369.40"), "asset_imp": D("-140665034.28"),
        "ebt": D("13207963293.26"), "itax": D("4677340664.42"),
        "np": D("8530622628.84"), "attr": D("8249711872.51"), "mi": D("280910756.33"),
        "ded": D("6232811345.95"),
    },
    "FY24": {
        "rev": D("213028664834.79"), "cost": D("177773986291.91"),
        "tax_levy": D("4135200944.74"), "sell": D("92832652.76"), "admin": D("2127537139.53"),
        "rd": D("353973998.59"), "fin": D("2878860565.08"), "int_exp": D("4043301643.47"), "int_inc": D("1649638853.86"),
        "inv": D("958805198.08"), "assoc": D("788496777.95"), "fv": D("-1375599138.49"),
        "cred_imp": D("-5862679.45"), "asset_imp": D("-195059147.51"),
        "ebt": D("25124037230.75"), "itax": D("9664594740.80"),
        "np": D("15459442489.95"), "attr": D("13532035002.94"), "mi": D("1927407487.01"),
        "ded": D("13118825942.69"),
    },
    "FY25": {
        "rev": D("206683649050.43"), "cost": D("157229379805.35"),
        "tax_levy": D("3365784277.31"), "sell": D("104846109.61"), "admin": D("2806497917.05"),
        "rd": D("431679424.54"), "fin": D("512826157.74"), "int_exp": D("2630714020.64"), "int_inc": D("1644470637.14"),
        "inv": D("751789644.54"), "assoc": D("715743202.15"), "fv": D("-7688124922.01"),
        "cred_imp": D("1285181.85"), "asset_imp": D("-41960591.89"),
        "ebt": D("35161390554.31"), "itax": D("11133983246.72"),
        "np": D("24027407307.59"), "attr": D("20338750797.53"), "mi": D("3688656510.06"),
        "ded": D("20407254770.72"),
    },
    "9M25": {
        "rev": D("145485212034.86"), "cost": D("113530810246.03"),
        "tax_levy": D("2607109356.16"), "sell": D("80876166.64"), "admin": D("1825974340.31"),
        "rd": D("331622654.44"), "fin": D("1029673445.98"), "int_exp": D("1965274846.70"), "int_inc": D("1194461024.47"),
        "inv": D("461248592.09"), "assoc": D("508479734.37"), "fv": D("-2392433854.95"),
        "cred_imp": D("-14668174.17"), "asset_imp": D("23760854.53"),
        "ebt": D("24068188776.47"), "itax": D("7579736175.25"),
        "np": D("16488452601.22"), "attr": D("14279657200.87"), "mi": D("2208795400.35"),
        "ded": D("14536938974.28"),
    },
    "26Q1": {
        "rev": D("66403195123.35"), "cost": D("51206864207.84"),
        "tax_levy": D("1270928889.68"), "sell": D("20722690.67"), "admin": D("755013277.03"),
        "rd": D("118779500.67"), "fin": D("850873978.19"), "int_exp": D("784684587.24"), "int_inc": D("443649009.09"),
        "inv": D("481795064.63"), "assoc": D("483587187.90"), "fv": D("-481401408.99"),
        "cred_imp": D("939886.96"), "asset_imp": D("4769906.83"),
        "ebt": D("12168530796.84"), "itax": D("3344954065.63"),
        "np": D("8823576731.21"), "attr": D("7760054120.30"), "mi": D("1063522610.91"),
        "ded": D("7485958752.45"),
    },
    "26H1": {
        "rev": D("135319885598.22"), "cost": D("104184032395.96"),
        "tax_levy": D("2456517825.29"), "sell": D("42502443.24"), "admin": D("1567605876.69"),
        "rd": D("379683239.73"), "fin": D("1699390625.72"), "int_exp": D("1472382390.38"), "int_inc": D("901627692.78"),
        "inv": D("785815741.49"), "assoc": D("687163087.35"), "fv": D("-37687891.97"),
        "cred_imp": D("-38299235.59"), "asset_imp": D("-8484295.93"),
        "ebt": D("25704798844.40"), "itax": D("7254592356.21"),
        "np": D("18450206488.19"), "attr": D("16152187485.37"), "mi": D("2298019002.82"),
        "ded": D("15605833000.00"),
    },
    "9M26": {
        "rev": D("207290422442.21"), "cost": D("160851707082.38"),
        "tax_levy": D("3853783354.15"), "sell": D("73278602.89"), "admin": D("2578791698.83"),
        "rd": D("541270899.13"), "fin": D("1873286227.52"), "int_exp": D("2155882780.27"), "int_inc": D("1345197852.20"),
        "inv": D("1015110955.02"), "assoc": D("782688887.21"), "fv": D("214278455.12"),
        "cred_imp": D("-33486567.44"), "asset_imp": D("-9451662.69"),
        "ebt": D("38709822231.33"), "itax": D("11018424907.34"),
        "np": D("27691397323.99"), "attr": D("24019512869.56"), "mi": D("3671884454.43"),
        "ded": D("23335364000.00"),
    },
}

# Verify EBT - tax = NP and Attr + MI = NP across all periods
for per, v in pl.items():
    check_eq(f"PL[{per}] EBT-Tax=NP", v["ebt"] - v["itax"], v["np"], D("1.0"))
    check_eq(f"PL[{per}] Attr+MI=NP", v["attr"] + v["mi"], v["np"], D("1.0"))

# Quarterly bridge (25Q1, 25Q2, 25Q3, 25Q4, 26Q1, 26Q2, 26Q3)
q25_1_rev, q25_1_attr = D("46005929071.08"), D("3946025081.10")
h25_rev, h25_attr = D("94772503770.20"), D("8671260077.51")
q25_2_rev, q25_2_attr = h25_rev - q25_1_rev, h25_attr - q25_1_attr
q25_3_rev, q25_3_attr = pl["9M25"]["rev"] - h25_rev, pl["9M25"]["attr"] - h25_attr
q25_4_rev, q25_4_attr = pl["FY25"]["rev"] - pl["9M25"]["rev"], pl["FY25"]["attr"] - pl["9M25"]["attr"]

# Verify against 2025Q3 reported standalone Q3
check_eq("25Q3营收核对", q25_3_rev, D("50712708264.66"), D("1.0"))
check_eq("25Q3归母核对", q25_3_attr, D("5608397123.36"), D("1.0"))
check_eq("FY25四季归母闭合", q25_1_attr + q25_2_attr + q25_3_attr + q25_4_attr, pl["FY25"]["attr"], D("0.01"))

q26_2_rev, q26_2_attr = pl["26H1"]["rev"] - pl["26Q1"]["rev"], pl["26H1"]["attr"] - pl["26Q1"]["attr"]
q26_3_rev, q26_3_attr = pl["9M26"]["rev"] - pl["26H1"]["rev"], pl["9M26"]["attr"] - pl["26H1"]["attr"]
q26_3_np = pl["9M26"]["np"] - pl["26H1"]["np"]
q26_3_mi = pl["9M26"]["mi"] - pl["26H1"]["mi"]
q26_3_ebt = pl["9M26"]["ebt"] - pl["26H1"]["ebt"]
check_eq("26Q3营收与三季报一致", q26_3_rev / D("1000"), D("71970536"), D("1"))
check_eq("26Q3归母与三季报一致", q26_3_attr / D("1000"), D("7867326"), D("1"))
check_eq("26Q3利润总额与三季报一致", q26_3_ebt / D("1000"), D("13005023"), D("1"))

# TTM (26Q3) = FY25 + 9M26 - 9M25
ttm = {}
for k in ("rev", "cost", "tax_levy", "sell", "admin", "rd", "fin", "int_exp", "int_inc", "inv", "assoc", "fv", "ebt", "itax", "np", "attr", "mi", "ded"):
    ttm[k] = pl["FY25"][k] + pl["9M26"][k] - pl["9M25"][k]
check_eq("TTM利润总额-税=净利", ttm["ebt"] - ttm["itax"], ttm["np"], D("1.0"))
check_eq("TTM归母+少数=净利", ttm["attr"] + ttm["mi"], ttm["np"], D("1.0"))

# YoY checks
rev_9m_yoy = (pl["9M26"]["rev"] / pl["9M25"]["rev"] - D("1")) * D("100")
attr_9m_yoy = (pl["9M26"]["attr"] / pl["9M25"]["attr"] - D("1")) * D("100")
ded_9m_yoy = (pl["9M26"]["ded"] / pl["9M25"]["ded"] - D("1")) * D("100")
mi_9m_yoy = (pl["9M26"]["mi"] / pl["9M25"]["mi"] - D("1")) * D("100")
check_eq("9M26营收YoY(%)", r(rev_9m_yoy, 2), D("42.48"), D("0.01"))
check_eq("9M26归母YoY(%)", r(attr_9m_yoy, 2), D("68.21"), D("0.01"))
check_eq("9M26扣非YoY(%)", r(ded_9m_yoy, 2), D("60.52"), D("0.01"))
check_eq("9M26少数YoY(%)", r(mi_9m_yoy, 2), D("66.24"), D("0.02"))

# Effective tax rates & minority share
etr = {per: pct(pl[per]["itax"], pl[per]["ebt"], 2) for per in ("FY23", "FY24", "FY25", "9M25", "9M26")}
etr["TTM"] = pct(ttm["itax"], ttm["ebt"], 2)
mi_share = {per: pct(pl[per]["mi"], pl[per]["np"], 2) for per in ("FY23", "FY24", "FY25", "9M25", "9M26")}
mi_share["TTM"] = pct(ttm["mi"], ttm["np"], 2)

# ============================================================
# 3. 分部剥壳（矿山 vs IXM 贸易）与 9M26 分产品产销率/毛利率（钴垒库！）
# ============================================================
seg_fy25 = {
    "mining_rev": D("77712960889.02"), "mining_cost": D("36638071441.18"),
    "trade_rev": D("180079235246.16"), "trade_cost": D("168483690581.59"),
    "other_rev": D("760832.05"), "other_cost": D("732218.71"),
    "elim_rev": D("-51349947808.60"), "elim_cost": D("-48049182151.23"),
    "ixm_ifrs_gm_pct": D("2.11"),
}
check_eq("FY25分部收入抵销闭合", seg_fy25["mining_rev"] + seg_fy25["trade_rev"] + seg_fy25["other_rev"] + seg_fy25["elim_rev"], D("206443009158.63"), D("1.0"))
seg_fy25_mining_gp = seg_fy25["mining_rev"] - seg_fy25["mining_cost"]
seg_fy25_trade_gp_cas = seg_fy25["trade_rev"] - seg_fy25["trade_cost"]
seg_fy25_mining_gm = pct(seg_fy25_mining_gp, seg_fy25["mining_rev"], 2)
check_eq("FY25矿山毛利率(%)", seg_fy25_mining_gm, D("52.85"), D("0.01"))

seg_26h1 = {
    "mining_rev": D("49566801000"), "mining_cost": D("20003602000"),
    "trade_rev": D("119862827000"), "trade_cost": D("116875655000"),
    "elim_rev": D("-34445532000"), "elim_cost": D("-32878266000"),
    "ixm_ifrs_gm_pct": D("2.06"),
}
seg_26h1_mining_gm = pct(seg_26h1["mining_rev"] - seg_26h1["mining_cost"], seg_26h1["mining_rev"], 2)
check_eq("26H1矿山毛利率(%)", seg_26h1_mining_gm, D("59.64"), D("0.01"))

# 9M26 分产品（26Q3 p.8-9，单位：元/吨或盎司）
products_9m26 = {
    "铜": {"unit": "吨", "prod": D("596691"), "sales": D("567233"), "rev": D("52416906000"), "cost": D("20728654000"), "gm": D("60.45"), "prod_yoy": D("9.81"), "sales_yoy": D("9.02")},
    "钴": {"unit": "吨", "prod": D("99694"), "sales": D("12661"), "rev": D("3478232000"), "cost": D("906076000"), "gm": D("73.95"), "prod_yoy": D("13.32"), "sales_yoy": D("-75.19")},
    "金": {"unit": "盎司", "prod": D("160913"), "sales": D("158064"), "rev": D("4707290000"), "cost": D("2922392000"), "gm": D("37.92"), "prod_yoy": None, "sales_yoy": None},
    "钼": {"unit": "吨", "prod": D("9692"), "sales": D("9748"), "rev": D("6109973000"), "cost": D("3309937000"), "gm": D("45.83"), "prod_yoy": D("-8.66"), "sales_yoy": D("-9.62")},
    "钨": {"unit": "吨", "prod": D("5034"), "sales": D("3830"), "rev": D("3909217000"), "cost": D("766429000"), "gm": D("80.39"), "prod_yoy": D("-16.10"), "sales_yoy": D("-32.12")},
    "铌": {"unit": "吨", "prod": D("7999"), "sales": D("8351"), "rev": D("2427970000"), "cost": D("1391416000"), "gm": D("42.69"), "prod_yoy": D("2.02"), "sales_yoy": D("2.83")},
    "磷肥": {"unit": "吨", "prod": D("831020"), "sales": D("842690"), "rev": D("3378966000"), "cost": D("2904462000"), "gm": D("14.04"), "prod_yoy": D("-8.96"), "sales_yoy": D("2.06")},
}

for p_name, pd in products_9m26.items():
    calc_gm = pct(pd["rev"] - pd["cost"], pd["rev"], 2)
    check_eq(f"9M26[{p_name}]毛利率(%)", calc_gm, pd["gm"], D("0.02"))

co_ratio_9m26 = pct(products_9m26["钴"]["sales"], products_9m26["钴"]["prod"], 2)
co_build_9m26 = products_9m26["钴"]["prod"] - products_9m26["钴"]["sales"]
co_inv_26h1 = D("168397")       # 26H1 p.27 官方披露期末库存
co_prod_26h1, co_sales_26h1 = D("65305"), D("5727")
co_inv_est_26q3 = co_inv_26h1 + (products_9m26["钴"]["prod"] - co_prod_26h1) - (products_9m26["钴"]["sales"] - co_sales_26h1)
drc_national_quota = D("96600") # 25AR p.27 刚果（金）2026/2027 全国年配额

check_eq("9M26钴产销率(%)", co_ratio_9m26, D("12.70"), D("0.01"))
check_eq("9M26钴净垒库(t)", co_build_9m26, D("87033"), D("0"))
check_true("26Q3估算钴库存>刚果金全国2年配额", co_inv_est_26q3 > drc_national_quota * D("2"), f"{co_inv_est_26q3} vs {drc_national_quota*2}")

# 9M26 矿山板块合计收入/毛利与铜/金占比
mining_rev_9m26 = sum(pd["rev"] for pd in products_9m26.values())
mining_cost_9m26 = sum(pd["cost"] for pd in products_9m26.values())
mining_gp_9m26 = mining_rev_9m26 - mining_cost_9m26
mining_gm_9m26 = pct(mining_gp_9m26, mining_rev_9m26, 2)
cu_gp_share_9m26 = pct(products_9m26["铜"]["rev"] - products_9m26["铜"]["cost"], mining_gp_9m26, 2)
w_gp_share_9m26 = pct(products_9m26["钨"]["rev"] - products_9m26["钨"]["cost"], mining_gp_9m26, 2)
co_gp_share_9m26 = pct(products_9m26["钴"]["rev"] - products_9m26["钴"]["cost"], mining_gp_9m26, 2)
au_gp_share_9m26 = pct(products_9m26["金"]["rev"] - products_9m26["金"]["cost"], mining_gp_9m26, 2)

# 单位实现价与成本（铜/钴/金/钼/钨）
cu_asp_9m26 = products_9m26["铜"]["rev"] / products_9m26["铜"]["sales"]
cu_cost_9m26 = products_9m26["铜"]["cost"] / products_9m26["铜"]["sales"]
co_asp_9m26 = products_9m26["钴"]["rev"] / products_9m26["钴"]["sales"]
au_asp_cny_oz_9m26 = products_9m26["金"]["rev"] / products_9m26["金"]["sales"]
au_asp_cny_g_9m26 = au_asp_cny_oz_9m26 / D("31.1034768")

# 2026 指引年化完成度（中值）
guid_2026 = {
    "铜": (D("760000"), D("820000"), products_9m26["铜"]["prod"] * D("4") / D("3")),
    "钴": (D("100000"), D("120000"), products_9m26["钴"]["prod"] * D("4") / D("3")),
    "金_吨": (D("6"), D("8"), (products_9m26["金"]["prod"] * D("31.1034768") / D("1000000")) * D("365") / D("250")),  # 交割 01-23 至 09-30 约 250 天
    "钼": (D("11500"), D("14500"), products_9m26["钼"]["prod"] * D("4") / D("3")),
    "钨": (D("6500"), D("7500"), products_9m26["钨"]["prod"] * D("4") / D("3")),
    "铌": (D("10000"), D("11000"), products_9m26["铌"]["prod"] * D("4") / D("3")),
}

# ============================================================
# 4. 四期资产负债表、债务极端短期化、母公司错配、OCF 背离与 True FCFE
# ============================================================
bs = {
    "24YE": {
        "cash": D("30427258389.26"), "cash_eq": D("27280717697.81"),
        "hft_fa": D("6509905551.61"), "deriv_a": D("1393127738.63"),
        "prep": D("1114395541.39"), "inv": D("29878326307.04"), "lt_inv": D("7224831357.59"),
        "fa": D("44422262703.20"), "cip": D("4054550381.26"), "intang": D("21651283345.49"), "gw": D("436560432.61"),
        "tot_assets": D("170236431691.82"),
        "st_debt": D("13960237085.28"), "hft_fl": D("2835872062.19"), "deriv_l": D("1454738253.36"),
        "due1y": D("6210958935.89"), "other_cl": D("830355325.34"),
        "lt_debt": D("9333840115.73"), "bond": D("0"), "lease": D("136870676.80"),
        "other_ncl": D("19374952854.42"), "tot_liab": D("84294195547.05"),
        "perp": D("1000000000.00"), "cb_eq": D("0"),
        "eq_attr": D("71022993716.51"), "mi_eq": D("14919242428.26"), "tot_eq": D("85942236144.77"),
    },
    "25YE": {
        "cash": D("33563955852.45"), "cash_eq": D("30682025424.15"),
        "hft_fa": D("13642641515.48"), "deriv_a": D("1845993109.55"),
        "prep": D("1839159056.77"), "inv": D("40600637422.42"), "lt_inv": D("7053870748.59"),
        "fa": D("42039667205.37"), "cip": D("4053651119.56"), "intang": D("24044081167.37"), "gw": D("426867726.99"),
        "tot_assets": D("200932364610.99"),
        "st_debt": D("27128885828.23"), "hft_fl": D("8184442794.65"), "deriv_l": D("10425800911.43"),
        "due1y": D("3488014284.30"), "other_cl": D("969249337.52"),
        "lt_debt": D("1166200000.00"), "bond": D("0"), "lease": D("91437311.92"),
        "other_ncl": D("18911536415.76"), "tot_liab": D("101145637570.27"),
        "perp": D("0"), "cb_eq": D("0"),
        "eq_attr": D("82435342286.07"), "mi_eq": D("17351384754.65"), "tot_eq": D("99786727040.72"),
    },
    "26H1": {
        "cash": D("42522841070.39"), "cash_eq": D("39485449798.55"),
        "hft_fa": D("16087665708.02"), "deriv_a": D("2940310572.93"),
        "prep": D("2952930031.54"), "inv": D("45109226337.46"), "lt_inv": D("6838211809.73"),
        "fa": D("44164182832.78"), "cip": D("8412937555.02"), "intang": D("24004658993.75"), "gw": D("413634390.19"),
        "tot_assets": D("227735726807.97"),
        "st_debt": D("35860970221.23"), "hft_fl": D("9161412127.65"), "deriv_l": D("6194704488.28"),
        "due1y": D("2515189966.83"), "other_cl": D("9377541928.36"),  # 含可转债负债 79.59 亿
        "lt_debt": D("598000000.00"), "bond": D("0"), "lease": D("104906825.29"),
        "other_ncl": D("17778209237.93"), "tot_liab": D("118782407889.70"),
        "perp": D("0"), "cb_eq": D("292087876.54"),
        "eq_attr": D("89963053000"), "mi_eq": D("18700000000"), "tot_eq": D("108953318918.27"),
    },
    "26Q3": {
        "cash": D("45058144716.75"), "cash_eq": D("42186334731.50"),
        "hft_fa": D("22611981245.24"), "deriv_a": D("4356512618.27"),
        "prep": D("2722055495.71"), "inv": D("53996444436.44"), "lt_inv": D("6760806585.85"),
        "fa": D("43022014385.82"), "cip": D("10492713232.27"), "intang": D("23128969309.26"), "gw": D("409030962.33"),
        "tot_assets": D("246010188276.35"),
        "st_debt": D("46642578315.11"), "hft_fl": D("9775035159.88"), "deriv_l": D("8181356505.76"),
        "due1y": D("2231197486.94"), "other_cl": D("9849473681.82"),  # 含 2027 零息 CB（按面值折 CNY 80.45 亿估算）
        "lt_debt": D("296000000.00"), "bond": D("1500000000.00"), "lease": D("153811057.29"),
        "other_ncl": D("17323165749.77"), "tot_liab": D("131242053140.33"),
        "perp": D("0"), "cb_eq": D("292087876.54"),
        "eq_attr": D("94747813361.63"), "mi_eq": D("20020321774.39"), "tot_eq": D("114768135136.02"),
    },
}

# Verify A = L + E
for per in ("24YE", "25YE", "26Q3"):
    check_eq(f"BS[{per}] A=L+E", bs[per]["tot_liab"] + bs[per]["tot_eq"], bs[per]["tot_assets"], D("1.0"))
    check_eq(f"BS[{per}] Attr+MI=TotEq", bs[per]["eq_attr"] + bs[per]["mi_eq"], bs[per]["tot_eq"], D("1.0"))

# 经典金融有息债务（不含交易性金融负债/IXM应付精矿，不含金属流/合同负债）
debt_24ye = bs["24YE"]["st_debt"] + bs["24YE"]["due1y"] + bs["24YE"]["lt_debt"] + bs["24YE"]["bond"] + bs["24YE"]["lease"]
debt_25ye = bs["25YE"]["st_debt"] + bs["25YE"]["due1y"] + bs["25YE"]["lt_debt"] + bs["25YE"]["bond"] + bs["25YE"]["lease"]
debt_26h1 = bs["26H1"]["st_debt"] + bs["26H1"]["due1y"] + bs["26H1"]["lt_debt"] + bs["26H1"]["bond"] + bs["26H1"]["lease"] + cb2027_carrying_debt_26h1
debt_26q3_face_cb = bs["26Q3"]["st_debt"] + bs["26Q3"]["due1y"] + bs["26Q3"]["lt_debt"] + bs["26Q3"]["bond"] + bs["26Q3"]["lease"] + cb2027_face_cny

# 极端短期化比例
st_debt_26q3 = bs["26Q3"]["st_debt"] + bs["26Q3"]["due1y"] + cb2027_face_cny
st_debt_ratio_26q3 = pct(st_debt_26q3, debt_26q3_face_cb, 2)
check_true("26Q3短债占比>95%（极端短期化）", st_debt_ratio_26q3 > D("95"), f"{st_debt_ratio_26q3}%")

# 净负债（经典金融债口径）
net_debt_26q3_cash = debt_26q3_face_cb - bs["26Q3"]["cash"]
net_debt_26q3_eq = debt_26q3_face_cb - bs["26Q3"]["cash_eq"]
net_debt_26q3_broad = debt_26q3_face_cb - (bs["26Q3"]["cash"] + bs["26Q3"]["hft_fa"])
net_debt_25ye_cash = debt_25ye - bs["25YE"]["cash"]
net_debt_25ye_eq = debt_25ye - bs["25YE"]["cash_eq"]

# 资产负债率
lev_25ye = pct(bs["25YE"]["tot_liab"], bs["25YE"]["tot_assets"], 2)
lev_26h1 = pct(bs["26H1"]["tot_liab"], bs["26H1"]["tot_assets"], 2)
lev_26q3 = pct(bs["26Q3"]["tot_liab"], bs["26Q3"]["tot_assets"], 2)
check_eq("25YE资产负债率(%)", lev_25ye, D("50.34"), D("0.01"))
check_eq("26H1资产负债率(%)", lev_26h1, D("52.16"), D("0.01"))

# 现金短债比（含 2027 CB）
cash_st_26q3_cash = r(bs["26Q3"]["cash"] / st_debt_26q3, 2)
cash_st_26q3_eq = r(bs["26Q3"]["cash_eq"] / st_debt_26q3, 2)
cash_st_26q3_broad = r((bs["26Q3"]["cash"] + bs["26Q3"]["hft_fa"]) / st_debt_26q3, 2)

# 母公司单体快照（26H1 p.76-77 & 25YE）
parent = {
    "25YE": {"cash": D("5745041429.97"), "tot_assets": D("56458769651.28"), "tot_liab": D("16879929352.89"),
             "other_pay": D("10894859742.71"), "div_rec": D("4480327529.42"), "ret_earn": D("6124086956.03")},
    "26H1": {"cash": D("6029034204.66"), "tot_assets": D("64185424669.33"), "tot_liab": D("27256059597.93"),
             "other_pay": D("22695204790.30"), "div_rec": D("1802341533.41"), "ret_earn": D("3398610647.17")},
}
parent_cash_share_26h1 = pct(parent["26H1"]["cash"], bs["26H1"]["cash"], 2)
parent_lev_26h1 = pct(parent["26H1"]["tot_liab"], parent["26H1"]["tot_assets"], 2)

# BVPS（剔除永续债与可转债权益成分）
bvps_26q3_incl = bs["26Q3"]["eq_attr"] / shares_basic_ex_treasury
bvps_26q3_ex_cb = (bs["26Q3"]["eq_attr"] - bs["26Q3"]["cb_eq"]) / shares_basic_ex_treasury

# 现金流闭环（FY23–TTM 26Q3）
cf = {
    "FY23": {
        "ocf": D("15542003495.74"), "capex": D("12924398131.61"), "ma": D("0"),
        "inv_paid": D("5645523061.67"), "div_int_paid": D("6762255256.09"), "mi_div": D("491655500.00"),
    },
    "FY24": {
        "ocf": D("32386655541.72"), "capex": D("4901319114.82"), "ma": D("4985788.54"),
        "inv_paid": D("12935217955.37"), "div_int_paid": D("7527012034.65"), "mi_div": D("633055010.00"),
    },
    "FY25": {
        "ocf": D("20843060708.78"), "capex": D("7583479880.58"), "ma": D("0"),  # 注：Lumina Gold 28.43 亿计入 capex!
        "inv_paid": D("9267638284.80"), "div_int_paid": D("8730528932.39"), "mi_div": D("902146480.00"),
    },
    "9M25": {
        "ocf": D("15864160180.24"), "capex": D("5018145349.79"), "ma": D("0"),
        "inv_paid": D("4363243500.67"), "div_int_paid": D("8266185078.78"), "mi_div": D("838694582.50"),
    },
    "26H1": {
        "ocf": D("16333690735.41"), "capex": D("4859446489.49"), "ma": D("5916083983.51"),
        "inv_paid": D("11060556631.98"), "div_int_paid": D("7025567421.84"), "mi_div": D("102163500.00"),
    },
    "9M26": {
        "ocf": D("13472050055.93"), "capex": D("8096116834.65"), "ma": D("5916083983.51"),
        "inv_paid": D("23435200569.51"), "div_int_paid": D("9852972360.49"), "mi_div": D("223942075.00"),
    },
}

# OCF 背离检查：26Q3 单季 OCF = 9M26 - 26H1（竟为负！）
ocf_26q3_single = cf["9M26"]["ocf"] - cf["26H1"]["ocf"]
ocf_9m26_yoy = (cf["9M26"]["ocf"] / cf["9M25"]["ocf"] - D("1")) * D("100")
ocf_fy25_yoy = (cf["FY25"]["ocf"] / cf["FY24"]["ocf"] - D("1")) * D("100")
check_eq("9M26_OCF_YoY(%)", r(ocf_9m26_yoy, 2), D("-15.08"), D("0.01"))
check_eq("FY25_OCF_YoY(%)", r(ocf_fy25_yoy, 2), D("-35.64"), D("0.01"))
check_true("26Q3单季OCF转负", ocf_26q3_single < D("0"), f"{r(ocf_26q3_single/E8, 2)}亿")

# TTM 现金流
cf_ttm = {k: cf["FY25"][k] + cf["9M26"][k] - cf["9M25"][k] for k in cf["FY25"]}

# FY25 D&A & EBITDA（核自 25AR p.185 附注）
da_fy25 = D("4942503576.63") + D("138570337.85") + D("2171961256.01") + D("43882699.18")
da_fy24 = D("4265654727.24") + D("152198653.30") + D("1683248103.13") + D("53847517.69")
da_26h1 = D("2805360349.83") + D("73706700.14") + D("1009702563.00") + D("21501258.89")
ebitda_fy25 = pl["FY25"]["ebt"] + pl["FY25"]["int_exp"] + da_fy25
ebitda_fy24 = pl["FY24"]["ebt"] + pl["FY24"]["int_exp"] + da_fy24
# Note: TTM D&A 估算 = 26H1*2（待年报精确补齐）
da_ttm_est = da_26h1 * D("2")
ebitda_ttm_est = ttm["ebt"] + ttm["int_exp"] + da_ttm_est

# 近似 True FCFE（不含并购 vs 含并购；注：FY25 Capex 内已含 Lumina Gold 28.43 亿，故另列剔 Lumina 后口径！）
fcfe_fy25_reported_capex = cf["FY25"]["ocf"] - cf["FY25"]["capex"] - pl["FY25"]["int_exp"] - cf["FY25"]["mi_div"]
fcfe_fy25_ex_lumina = fcfe_fy25_reported_capex + D("2842673760.53")
fcfe_ttm_ex_ma = cf_ttm["ocf"] - cf_ttm["capex"] - ttm["int_exp"] - cf_ttm["mi_div"]
fcfe_ttm_incl_ma = fcfe_ttm_ex_ma - cf_ttm["ma"]

# ============================================================
# 5. 估值表、A/H 溢价与港股通 20% 税务剪刀差（冻结 2026-12-24）
# ============================================================
mv_a_issued = px_a * shares_basic_issued
mv_a_ex_tr = px_a * shares_basic_ex_treasury
mv_h_issued = px_h_cny * shares_basic_issued
mv_h_ex_tr = px_h_cny * shares_basic_ex_treasury

# EV（使用 26Q3 经典金融净负债含 2027 CB 面值 + 少数股东权益 + 0 永续债）
ev_a = mv_a_issued + net_debt_26q3_cash + bs["26Q3"]["mi_eq"]
ev_h = mv_h_issued + net_debt_26q3_cash + bs["26Q3"]["mi_eq"]

# 分红与息率（FY24: 0.255; FY25: 0.286; 26H1 中期: 0.095 -> TTM = 0.381 元/股）
dps_fy24 = D("0.255")
dps_fy25 = D("0.286")
dps_26h1 = D("0.095")
dps_ttm = dps_fy25 + dps_26h1
payout_fy25 = pct(dps_fy25 * shares_basic_issued, pl["FY25"]["attr"], 2)
check_eq("FY25派息率(%)", payout_fy25, D("30.08"), D("0.02"))

dy_a_fy25 = pct(dps_fy25, px_a, 2)
dy_a_ttm = pct(dps_ttm, px_a, 2)
dy_h_fy25_gross = pct(dps_fy25, px_h_cny, 2)
dy_h_ttm_gross = pct(dps_ttm, px_h_cny, 2)
dy_h_ttm_10 = pct(dps_ttm * D("0.90"), px_h_cny, 2)
dy_h_ttm_20 = pct(dps_ttm * D("0.80"), px_h_cny, 2)
dy_h_fy25_20 = pct(dps_fy25 * D("0.80"), px_h_cny, 2)

# 在 +29.40% A/H 溢价下，港股通 20% 税后 H 股息率 > A 股长持免税息率！
check_true("港股通税后TTM息率>A股免税息率", dy_h_ttm_20 > dy_a_ttm, f"H20={dy_h_ttm_20}% vs A={dy_a_ttm}%")

val = {
    "mv_a_issued_yi": rf(mv_a_issued / E8, 2),
    "mv_a_ex_tr_yi": rf(mv_a_ex_tr / E8, 2),
    "mv_h_issued_yi": rf(mv_h_issued / E8, 2),
    "mv_h_ex_tr_yi": rf(mv_h_ex_tr / E8, 2),
    "pe_a_fy25": rf(mv_a_issued / pl["FY25"]["attr"], 2),
    "pe_h_fy25": rf(mv_h_issued / pl["FY25"]["attr"], 2),
    "pe_a_ttm": rf(mv_a_issued / ttm["attr"], 2),
    "pe_h_ttm": rf(mv_h_issued / ttm["attr"], 2),
    "pe_a_ttm_ded": rf(mv_a_issued / ttm["ded"], 2),
    "pe_h_ttm_ded": rf(mv_h_issued / ttm["ded"], 2),
    "pb_a_26q3_incl": rf(px_a / bvps_26q3_incl, 2),
    "pb_a_26q3_ex_cb": rf(px_a / bvps_26q3_ex_cb, 2),
    "pb_h_26q3_incl": rf(px_h_cny / bvps_26q3_incl, 2),
    "pb_h_26q3_ex_cb": rf(px_h_cny / bvps_26q3_ex_cb, 2),
    "ev_a_yi": rf(ev_a / E8, 2),
    "ev_h_yi": rf(ev_h / E8, 2),
    "ev_ebitda_a_fy25": rf(ev_a / ebitda_fy25, 2),
    "ev_ebitda_h_fy25": rf(ev_h / ebitda_fy25, 2),
    "ev_ebitda_a_ttm_est": rf(ev_a / ebitda_ttm_est, 2),
    "ev_ebitda_h_ttm_est": rf(ev_h / ebitda_ttm_est, 2),
    "dy_a_fy25_pct": rf(dy_a_fy25, 2),
    "dy_a_ttm_pct": rf(dy_a_ttm, 2),
    "dy_h_fy25_gross_pct": rf(dy_h_fy25_gross, 2),
    "dy_h_ttm_gross_pct": rf(dy_h_ttm_gross, 2),
    "dy_h_ttm_10_pct": rf(dy_h_ttm_10, 2),
    "dy_h_fy25_20_pct": rf(dy_h_fy25_20, 2),
    "dy_h_ttm_20_pct": rf(dy_h_ttm_20, 2),
}

# ============================================================
# 6. 两大 4×4 条件矩阵（透明校准，不设目标价、不赋主观概率）
# ============================================================
# 矩阵 A：铜实现价（元/吨）× 钴年有效外销规模（万吨，假定钴实现均价 ~27.47 万元/吨 [9M26实际] / 税费少数股东后单吨净利系数）
# 基准锚：9M26 年化归母 = 240.20 * 4/3 = 320.26 亿元
# 基准铜：9M26 年化销量 = 56.7233 * 4/3 = 75.63 万吨，加权实现价 = 92,408 元/吨
# 基准钴：9M26 年化销量 = 1.2661 * 4/3 = 1.69 万吨，单吨实现毛利 = (34.78 - 9.06) / 1.2661 = 20.32 万元/吨
# 铜价变动归母留存系数 = 0.56（刚果金 30%所得税 + 权利金/关税 + TFM/KFM 20%-28.75% 少数股东综合折算）
# 钴增销归母留存系数 = 0.56（同理；单吨净利 = 20.32 * 0.56 ≈ 11.38 万元/吨，保守按 10 万元/吨税后归母净利计）
base_attr_ann = pl["9M26"]["attr"] * D("4") / D("3")
base_cu_sales_ann_t = products_9m26["铜"]["sales"] * D("4") / D("3")
base_cu_asp = cu_asp_9m26
base_co_sales_ann_wt = (products_9m26["钴"]["sales"] * D("4") / D("3")) / E4
retention_drc = D("0.56")
co_unit_attr_net = D("1.0") # 10 万元/吨 * 1 万吨 = 10 亿元归母（较当前高钴价折价约一半余地）

cu_prices = [D("60000"), D("70000"), D("80000"), D("90000")]
co_vols_wt = [D("1.7"), D("4.0"), D("6.5"), D("9.0")]  # 1.7=维持9M26受限节奏；4.0=配额主线；6.5=配额提升；9.0=放开+去库

matrix_a = []
for cp in cu_prices:
    row = {"cu_price": int(cp), "cells": {}}
    delta_cu_attr = (cp - base_cu_asp) * base_cu_sales_ann_t * retention_drc
    for cv in co_vols_wt:
        delta_co_attr = (cv - base_co_sales_ann_wt) * D("10") * E8  # 每多卖 1 万吨按 10 亿归母计
        cond_attr = base_attr_ann + delta_cu_attr + delta_co_attr
        pe_a_c = mv_a_issued / cond_attr
        pe_h_c = mv_h_issued / cond_attr
        roe_c = pct(cond_attr, bs["26Q3"]["eq_attr"], 2)
        row["cells"][f"co_{cv}wt"] = {
            "attr_yi": rf(cond_attr / E8, 1),
            "pe_a": rf(pe_a_c, 2),
            "pe_h": rf(pe_h_c, 2),
            "roe_pct": rf(roe_c, 2),
        }
    matrix_a.append(row)

# 矩阵 B：铜金双极扩产与梦想期权弹性矩阵
# X 轴：KFM 二期/TFM 技改新增权益铜销量（万吨）：0 / 7 / 14 / 22
# Y 轴：巴西四矿+厄瓜多尔奥丁（2029E）合计黄金年产量增量（吨）：6 / 12 / 18 / 25
# 校准单价利润假设：新增铜单吨税后归母净利 2.0 万元/吨（~68k 铜价中周期常态）；黄金单克税后归母净利 220 元/克（~$3,200/oz 常态中性）
cu_inc_wt = [D("0"), D("7"), D("14"), D("22")]
au_inc_t = [D("6"), D("12"), D("18"), D("25")]
cu_unit_net_yi_per_wt = D("2.0")    # 2.0 亿元 / 万吨
au_unit_net_yi_per_t = D("2.2")     # 220 元/克 = 2.2 亿元 / 吨

matrix_b = []
for cv in cu_inc_wt:
    row = {"cu_inc_wt": float(cv), "cells": {}}
    for av in au_inc_t:
        inc_attr_yi = cv * cu_unit_net_yi_per_wt + av * au_unit_net_yi_per_t
        roe_inc = pct(inc_attr_yi * E8, bs["26Q3"]["eq_attr"], 2)
        opt_val_12x = inc_attr_yi * D("12")
        opt_share_h = pct(opt_val_12x * E8, mv_h_issued, 1)
        row["cells"][f"au_{av}t"] = {
            "inc_attr_yi": rf(inc_attr_yi, 1),
            "roe_inc_pp": rf(roe_inc, 2),
            "opt_12x_yi": rf(opt_val_12x, 0),
            "opt_share_h_pct": rf(opt_share_h, 1),
        }
    matrix_b.append(row)

# 额外断言：矩阵 A/B 结构完整性
check_eq("矩阵A维度", D(len(matrix_a) * len(co_vols_wt)), D("16"), D("0"))
check_eq("矩阵B维度", D(len(matrix_b) * len(au_inc_t)), D("16"), D("0"))
check_true("矩阵A基准铜价70k/钴4.0wt归母>150亿", D(str(matrix_a[1]["cells"]["co_4.0wt"]["attr_yi"])) > D("150"))

# ============================================================
# 7. A/H 与全球 14 家可比矿业公司 2026-12-24 同步收盘初筛快照
#    （注：qt.gtimg.cn 静态 PE/PB/MV 仅供初筛参考，待第 4 章以一手财报重算校准）
# ============================================================
peers_snapshot_20261224 = [
    {"name": "洛阳钼业 A", "code": "603993.SH", "px": 12.520, "ccy": "CNY", "mv_yi_native": 2678.57, "pe_qt": 8.91, "pb_qt": 2.83},
    {"name": "洛阳钼业 H", "code": "03993.HK", "px": 11.310, "ccy": "HKD", "mv_yi_native": 2419.70, "pe_qt": 10.75, "pb_qt": None},
    {"name": "紫金矿业 A", "code": "601899.SH", "px": 25.060, "ccy": "CNY", "mv_yi_native": 6663.65, "pe_qt": 9.33, "pb_qt": 3.19},
    {"name": "紫金矿业 H", "code": "02899.HK", "px": 24.980, "ccy": "HKD", "mv_yi_native": 6643.59, "pe_qt": 11.59, "pb_qt": None},
    {"name": "江西铜业 A", "code": "600362.SH", "px": 28.900, "ccy": "CNY", "mv_yi_native": 1000.73, "pe_qt": 7.82, "pb_qt": 1.10},
    {"name": "江西铜业 H", "code": "00358.HK", "px": 19.650, "ccy": "HKD", "mv_yi_native": 680.43, "pe_qt": 8.34, "pb_qt": None},
    {"name": "铜陵有色", "code": "000630.SZ", "px": 4.360, "ccy": "CNY", "mv_yi_native": 584.65, "pe_qt": 10.28, "pb_qt": 1.49},
    {"name": "西部矿业", "code": "601168.SH", "px": 26.050, "ccy": "CNY", "mv_yi_native": 620.77, "pe_qt": 8.29, "pb_qt": 2.48},
    {"name": "金钼股份", "code": "601958.SH", "px": 17.450, "ccy": "CNY", "mv_yi_native": 563.04, "pe_qt": 14.58, "pb_qt": 2.72},
    {"name": "五矿资源 H", "code": "01208.HK", "px": 5.890, "ccy": "HKD", "mv_yi_native": 756.65, "pe_qt": 19.09, "pb_qt": None},
    {"name": "中国有色矿业 H", "code": "01258.HK", "px": 9.755, "ccy": "HKD", "mv_yi_native": 380.64, "pe_qt": 12.10, "pb_qt": None},
    {"name": "Freeport-McMoRan", "code": "FCX.N", "px": 51.18, "ccy": "USD", "mv_yi_native": 734.40, "pe_qt": 21.50, "pb_qt": None},
    {"name": "Southern Copper", "code": "SCCO.N", "px": 142.69, "ccy": "USD", "mv_yi_native": 1217.56, "pe_qt": 18.99, "pb_qt": None},
    {"name": "BHP Group", "code": "BHP.N", "px": 76.24, "ccy": "USD", "mv_yi_native": 1937.62, "pe_qt": 19.73, "pb_qt": None},
    {"name": "Rio Tinto", "code": "RIO.N", "px": 78.29, "ccy": "USD", "mv_yi_native": 1273.39, "pe_qt": 10.61, "pb_qt": None},
    {"name": "Glencore ADR", "code": "GLNCY.PS", "px": 12.33, "ccy": "USD", "mv_yi_native": 719.43, "pe_qt": 13.70, "pb_qt": None},
    {"name": "Teck Resources", "code": "TECK.N", "px": 48.56, "ccy": "USD", "mv_yi_native": 238.38, "pe_qt": 8.89, "pb_qt": None},
    {"name": "Vale S.A.", "code": "VALE.N", "px": 9.71, "ccy": "USD", "mv_yi_native": 413.23, "pe_qt": 60.69, "pb_qt": None},
]

# ============================================================
# 汇总输出 JSON
# ============================================================
out = {
    "meta": {
        "company": "洛阳栾川钼业集团股份有限公司",
        "codes": ["603993.SH", "03993.HK"],
        "trade_date_frozen": trade_date,
        "report_date": "2026-12-25",
        "checks_passed": passed,
        "checks_failed": failed,
        "disclaimer": "仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "market_and_fx": {
        "px_a_cny": rf(px_a, 3),
        "px_h_hkd": rf(px_h_hkd, 3),
        "px_h_cny": rf(px_h_cny, 4),
        "ah_premium_pct": rf(ah_premium_pct, 2),
        "fx_cfets_20261224": {k: rf(v, 5) for k, v in fx.items()},
        "range_52w": {
            "a_intraday": [rf(lo_a_intra, 3), rf(hi_a_intra, 3), rf(dd_a_intra, 2), rf(rb_a_intra, 2)],
            "a_close": [rf(lo_a_close, 3), rf(hi_a_close, 3), rf(dd_a_close, 2), rf(rb_a_close, 2)],
            "h_intraday": [rf(lo_h_intra, 3), rf(hi_h_intra, 3), rf(dd_h_intra, 2), rf(rb_h_intra, 2)],
            "h_close": [rf(lo_h_close, 3), rf(hi_h_close, 3), rf(dd_h_close, 2), rf(rb_h_close, 2)],
        },
    },
    "shares_and_cb2027": {
        "par_value_cny": rf(par_value, 2),
        "shares_a_issued": int(shares_a_issued),
        "shares_a_treasury_20261222": int(shares_a_treasury),
        "shares_a_ex_treasury": int(shares_a_ex_treasury),
        "shares_h_issued": int(shares_h_issued),
        "shares_basic_issued": int(shares_basic_issued),
        "shares_basic_ex_treasury": int(shares_basic_ex_treasury),
        "cb2027_maturity": "2027-01-24",
        "cb2027_principal_usd": int(cb2027_usd),
        "cb2027_face_cny_yi": rf(cb2027_face_cny / E8, 2),
        "cb2027_carrying_debt_26h1_yi": rf(cb2027_carrying_debt_26h1 / E8, 2),
        "cb2027_equity_comp_yi": rf(cb2027_equity_comp / E8, 2),
        "cb2027_conv_price_init_hkd": rf(cb2027_init_conv_hkd, 2),
        "cb2027_conv_price_adj_hkd": rf(cb2027_conv_hkd, 2),
        "cb2027_adj_shares": int(cb2027_adj_shares),
        "cb2027_otm_pct": rf(cb2027_otm_pct, 2),
        "top2_shareholders": {
            "cathay_fortune": int(sh_cathay),
            "catl_luoyang_times": int(sh_catl),
            "gap_shares": int(sh_cathay - sh_catl),
            "gap_pp": rf(pct(sh_cathay - sh_catl, shares_basic_issued, 4), 4),
            "combined_pct": rf(pct(sh_cathay + sh_catl, shares_basic_issued, 2), 2),
        },
    },
    "pl_yi": {
        per: {k: rf(v / E8, 2) if v is not None else None for k, v in vals.items()}
        for per, vals in {**pl, "TTM_26Q3": ttm}.items()
    },
    "quarterly_bridge_yi": {
        "25Q1": {"rev": rf(q25_1_rev / E8, 2), "attr": rf(q25_1_attr / E8, 2)},
        "25Q2": {"rev": rf(q25_2_rev / E8, 2), "attr": rf(q25_2_attr / E8, 2)},
        "25Q3": {"rev": rf(q25_3_rev / E8, 2), "attr": rf(q25_3_attr / E8, 2)},
        "25Q4": {"rev": rf(q25_4_rev / E8, 2), "attr": rf(q25_4_attr / E8, 2)},
        "26Q1": {"rev": rf(pl["26Q1"]["rev"] / E8, 2), "attr": rf(pl["26Q1"]["attr"] / E8, 2)},
        "26Q2": {"rev": rf(q26_2_rev / E8, 2), "attr": rf(q26_2_attr / E8, 2)},
        "26Q3": {"rev": rf(q26_3_rev / E8, 2), "attr": rf(q26_3_attr / E8, 2)},
    },
    "ratios_etr_mi": {"etr_pct": {k: rf(v, 2) for k, v in etr.items()}, "mi_share_pct": {k: rf(v, 2) for k, v in mi_share.items()}},
    "segments_and_cobalt": {
        "fy25_mining_gm_pct": rf(seg_fy25_mining_gm, 2),
        "26h1_mining_gm_pct": rf(seg_26h1_mining_gm, 2),
        "9m26_mining_rev_yi": rf(mining_rev_9m26 / E8, 2),
        "9m26_mining_gp_yi": rf(mining_gp_9m26 / E8, 2),
        "9m26_mining_gm_pct": rf(mining_gm_9m26, 2),
        "9m26_gp_shares_pct": {"铜": rf(cu_gp_share_9m26, 2), "钨": rf(w_gp_share_9m26, 2), "钴": rf(co_gp_share_9m26, 2), "金": rf(au_gp_share_9m26, 2)},
        "9m26_cu_asp_cny_t": rf(cu_asp_9m26, 0),
        "9m26_cu_cost_cny_t": rf(cu_cost_9m26, 0),
        "9m26_co_asp_cny_t": rf(co_asp_9m26, 0),
        "9m26_au_asp_cny_g": rf(au_asp_cny_g_9m26, 2),
        "cobalt_crisis": {
            "9m26_prod_t": int(products_9m26["钴"]["prod"]),
            "9m26_sales_t": int(products_9m26["钴"]["sales"]),
            "9m26_sales_to_prod_pct": rf(co_ratio_9m26, 2),
            "9m26_net_build_t": int(co_build_9m26),
            "26h1_inventory_t": int(co_inv_26h1),
            "26q3_est_inventory_t": int(co_inv_est_26q3),
            "drc_national_quota_t": int(drc_national_quota),
        },
        "2026_guidance_annualized": {
            k: {"low": rf(v[0], 1), "high": rf(v[1], 1), "ann_9m26": rf(v[2], 1)} for k, v in guid_2026.items()
        },
    },
    "balance_sheet_and_debt_yi": {
        "debt_24ye": rf(debt_24ye / E8, 2),
        "debt_25ye": rf(debt_25ye / E8, 2),
        "debt_26h1_incl_cb_book": rf(debt_26h1 / E8, 2),
        "debt_26q3_incl_cb_face": rf(debt_26q3_face_cb / E8, 2),
        "st_debt_26q3_incl_cb_face": rf(st_debt_26q3 / E8, 2),
        "st_debt_ratio_26q3_pct": rf(st_debt_ratio_26q3, 2),
        "net_debt_25ye_cash": rf(net_debt_25ye_cash / E8, 2),
        "net_debt_25ye_eq": rf(net_debt_25ye_eq / E8, 2),
        "net_debt_26q3_cash": rf(net_debt_26q3_cash / E8, 2),
        "net_debt_26q3_eq": rf(net_debt_26q3_eq / E8, 2),
        "net_debt_26q3_broad": rf(net_debt_26q3_broad / E8, 2),
        "lev_pct": {"25YE": rf(lev_25ye, 2), "26H1": rf(lev_26h1, 2), "26Q3": rf(lev_26q3, 2)},
        "cash_to_st_debt_26q3": {"cash": rf(cash_st_26q3_cash, 2), "cash_eq": rf(cash_st_26q3_eq, 2), "broad": rf(cash_st_26q3_broad, 2)},
        "parent_26h1": {
            "cash_yi": rf(parent["26H1"]["cash"] / E8, 2),
            "cash_share_pct": rf(parent_cash_share_26h1, 2),
            "lev_pct": rf(parent_lev_26h1, 2),
            "other_payables_yi": rf(parent["26H1"]["other_pay"] / E8, 2),
            "ret_earn_yi": rf(parent["26H1"]["ret_earn"] / E8, 2),
        },
        "bvps_26q3_incl_cb_eq": rf(bvps_26q3_incl, 4),
        "bvps_26q3_ex_cb_eq": rf(bvps_26q3_ex_cb, 4),
    },
    "cashflow_and_fcfe_yi": {
        "ocf_26q3_single": rf(ocf_26q3_single / E8, 2),
        "ocf_9m26_yoy_pct": rf(ocf_9m26_yoy, 2),
        "ocf_fy25_yoy_pct": rf(ocf_fy25_yoy, 2),
        "da_fy24": rf(da_fy24 / E8, 2),
        "da_fy25": rf(da_fy25 / E8, 2),
        "da_26h1": rf(da_26h1 / E8, 2),
        "ebitda_fy24": rf(ebitda_fy24 / E8, 2),
        "ebitda_fy25": rf(ebitda_fy25 / E8, 2),
        "ebitda_ttm_est": rf(ebitda_ttm_est / E8, 2),
        "fcfe_fy25_reported_capex": rf(fcfe_fy25_reported_capex / E8, 2),
        "fcfe_fy25_ex_lumina": rf(fcfe_fy25_ex_lumina / E8, 2),
        "fcfe_ttm_ex_ma": rf(fcfe_ttm_ex_ma / E8, 2),
        "fcfe_ttm_incl_ma": rf(fcfe_ttm_incl_ma / E8, 2),
        "periods": {per: {k: rf(v / E8, 2) for k, v in vals.items()} for per, vals in {**cf, "TTM_26Q3": cf_ttm}.items()},
    },
    "valuation": val,
    "matrix_a_cu_price_x_co_sales": matrix_a,
    "matrix_b_cu_au_growth_options": matrix_b,
    "peers_snapshot_20261224": peers_snapshot_20261224,
}

out_path = Path(__file__).resolve().parent / "洛阳钼业_立项复算_20261225.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"CHECKS: {passed} passed, {failed} failed (total {passed + failed})")
print(f"WROTE: {out_path} ({out_path.stat().st_size} bytes)")
print("KEY SNAPSHOT:")
print(f"  A={px_a} CNY | H={px_h_hkd} HKD ({r(px_h_cny,4)} CNY) | A/H prem=+{r(ah_premium_pct,2)}%")
print(f"  MV A={val['mv_a_issued_yi']}亿 | MV H={val['mv_h_issued_yi']}亿")
print(f"  PE TTM: A={val['pe_a_ttm']}x / H={val['pe_h_ttm']}x | FY25: A={val['pe_a_fy25']}x / H={val['pe_h_fy25']}x")
print(f"  PB(ex CB eq): A={val['pb_a_26q3_ex_cb']}x / H={val['pb_h_26q3_ex_cb']}x")
print(f"  EV/FY25 EBITDA: A={val['ev_ebitda_a_fy25']}x / H={val['ev_ebitda_h_fy25']}x (TTM est: {val['ev_ebitda_a_ttm_est']}x / {val['ev_ebitda_h_ttm_est']}x)")
print(f"  TTM DY: A(0%)={val['dy_a_ttm_pct']}% | H(gross)={val['dy_h_ttm_gross_pct']}% | H(10%)={val['dy_h_ttm_10_pct']}% | H(20%)={val['dy_h_ttm_20_pct']}%")
print(f"  Debt 26Q3(incl CB face)={r(debt_26q3_face_cb/E8,2)}亿 | ST ratio={st_debt_ratio_26q3}% | Cash/ST={cash_st_26q3_cash}x (broad {cash_st_26q3_broad}x)")
print(f"  OCF 26Q3 single={r(ocf_26q3_single/E8,2)}亿 | 9M26 Co build={co_build_9m26}t | 26Q3 est Co inv={co_inv_est_26q3}t")
if failed > 0:
    raise SystemExit(1)
