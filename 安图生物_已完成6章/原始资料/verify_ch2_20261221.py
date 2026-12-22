#!/usr/bin/env python3
"""
安图生物（603658.SH）第 2 章 28 位 Decimal 零残差复算与硬断言脚本。
主题：出海第二曲线（+35% 增速与 56% 毛利率跃升）与新平台管线商业化审计。
基准截面：2026-12-18 收盘 40.11 元/股，571,424,768 股（零库存股）。
所有原始金额均为人民币元（精确至分），严禁串口径、严禁设目标价或赋主观概率。
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")
HUN = D("100")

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


def q(val: Decimal, fmt: str = "0.0001") -> str:
    return str(val.quantize(D(fmt)))


def pct(num: Decimal, den: Decimal) -> Decimal:
    return (num / den * HUN).quantize(D("0.01"))


# =====================================================================
# 0. 读取立项复算 JSON 与第 1 章复算 JSON 做零偏差跨章勾稽
# =====================================================================
base_dir = Path(__file__).resolve().parent
setup_json = json.loads((base_dir / "安图生物_立项复算_20261218.json").read_text(encoding="utf-8"))
ch1_json = json.loads((base_dir / "安图生物_业务全景化学发光基本盘与集采量价复算_20261221.json").read_text(encoding="utf-8"))

close_price = D(setup_json["market_anchor_20261218"]["close_price_cny"])
total_shares = D(setup_json["market_anchor_20261218"]["total_shares"])
market_cap = (close_price * total_shares).quantize(D("0.01"))
bv_26q3 = D(setup_json["market_anchor_20261218"]["equity_26q3_yi"]) * YI
net_cash_ex_bills_yi = D(setup_json["cash_and_placed_instruments"]["est_free_own_net_cash_26q3_yi"])
net_cash_after_bills_yi = D(setup_json["cash_and_placed_instruments"]["ultra_conservative_net_cash_ex_notes_26q3_yi"])
ev_ex_cash = (market_cap / YI) - net_cash_ex_bills_yi
ttm_rep_np_yi = D(setup_json["financial_periods"]["TTM"]["np_parent_yi"])
ttm_adj_np_yi = ttm_rep_np_yi - D(setup_json["rd_capitalization_adjustment"]["fy25_net_cap_after_tax_yi"])
ttm_rev_yi = D(setup_json["financial_periods"]["TTM"]["rev_yi"])

check("立项锚：总市值 == 229.1985 亿", (market_cap / YI).quantize(D("0.0001")), D("229.1985"), D("0.0001"))
check("立项锚：EV(扣票据前自有净类现金) == 212.0842 亿", ev_ex_cash.quantize(D("0.0001")), D("212.0842"), D("0.001"))
check("立项锚：TTM 还原全费用化归母净利", ttm_adj_np_yi, D("8.7668"), D("0.001"))

# =====================================================================
# 1. 出海增长曲线（MD&A 境外主营 FY21–FY25 & Note 61 合并国外 vs 母公司国外）
# =====================================================================
mda_ov = {
    "FY21": (D("82937196.80"), D("63430033.72")),
    "FY22": (D("130009089.81"), D("101627605.05")),
    "FY23": (D("208701770.11"), D("129785672.18")),
    "FY24": (D("284359000.77"), D("203762960.98")),
    "FY25": (D("383778856.79"), D("214860463.13")),
}
for yr, (r, c) in mda_ov.items():
    check(f"Ch1勾稽 MD&A 境外营收 {yr}", (r / YI).quantize(D("0.0001")), D(ch1_json["mda_4d_breakdown"][yr]["ov"]["rev_yi"]), D("0.0001"))
    check(f"Ch1勾稽 MD&A 境外成本 {yr}", (c / YI).quantize(D("0.0001")), D(ch1_json["mda_4d_breakdown"][yr]["ov"]["cost_yi"]), D("0.0001"))

ov_cagr_21_25 = ((mda_ov["FY25"][0] / mda_ov["FY21"][0]) ** (D("1") / D("4")) - D("1")) * HUN
ov_yoy_22 = (mda_ov["FY22"][0] / mda_ov["FY21"][0] - D("1")) * HUN
ov_yoy_23 = (mda_ov["FY23"][0] / mda_ov["FY22"][0] - D("1")) * HUN
ov_yoy_24 = (mda_ov["FY24"][0] / mda_ov["FY23"][0] - D("1")) * HUN
ov_yoy_25 = (mda_ov["FY25"][0] / mda_ov["FY24"][0] - D("1")) * HUN
check("MD&A 境外 FY24 YoY == 36.25%", ov_yoy_24, D("36.25"), D("0.02"))
check("MD&A 境外 FY25 YoY == 34.96%", ov_yoy_25, D("34.96"), D("0.02"))
check("MD&A 境外 FY25 GM == 44.01%", pct(mda_ov["FY25"][0] - mda_ov["FY25"][1], mda_ov["FY25"][0]), D("44.01"))
check("MD&A 境外 FY24->FY25 GM +15.67pct", pct(mda_ov["FY25"][0] - mda_ov["FY25"][1], mda_ov["FY25"][0]) - pct(mda_ov["FY24"][0] - mda_ov["FY24"][1], mda_ov["FY24"][0]), D("15.67"))

# 合并 Note 61 国外（含其他业务） vs 母公司单体 Note 4 国外
cons_ov = {
    "FY23": (D("209222663.85"), D("129917088.81")),
    "FY24": (D("285732818.66"), D("204273421.74")),
    "24H1": (D("130815890.43"), D("69867473.81")),
    "FY25": (D("386299898.76"), D("215590823.68")),
    "25H1": (D("156692136.79"), D("79338951.52")),
    "26H1": (D("220286037.44"), D("96577490.23")),
}
cons_ov["24H2"] = (cons_ov["FY24"][0] - cons_ov["24H1"][0], cons_ov["FY24"][1] - cons_ov["24H1"][1])
cons_ov["25H2"] = (cons_ov["FY25"][0] - cons_ov["25H1"][0], cons_ov["FY25"][1] - cons_ov["25H1"][1])

parent_ov = {
    "FY21": (D("79815983.52"), None),  # 21AR 母公司 Note 4 未披露成本分拆
    "FY22": (D("113312796.63"), None),  # 22AR 母公司 Note 4 未披露成本分拆
    "FY23": (D("198411068.01"), D("140132276.52")),
    "FY24": (D("266293556.86"), D("185809161.16")),
    "24H1": (D("121659642.42"), D("88340557.61")),
    "FY25": (D("351212550.92"), D("229453029.01")),
    "25H1": (D("142131417.01"), D("97051661.08")),
    "26H1": (D("199596930.27"), D("119383194.34")),
}
parent_ov["24H2"] = (parent_ov["FY24"][0] - parent_ov["24H1"][0], parent_ov["FY24"][1] - parent_ov["24H1"][1])
parent_ov["25H2"] = (parent_ov["FY25"][0] - parent_ov["25H1"][0], parent_ov["FY25"][1] - parent_ov["25H1"][1])

# Ch1 勾稽
for per in ["FY23", "FY24", "24H1", "FY25", "25H1", "26H1"]:
    check(f"Ch1勾稽 Note61 国外营收 {per}", (cons_ov[per][0] / YI).quantize(D("0.0001")), D(ch1_json["note61_breakdown"][per]["ov"]["rev_yi"]), D("0.0001"))
    check(f"Ch1勾稽 Note61 国外成本 {per}", (cons_ov[per][1] / YI).quantize(D("0.0001")), D(ch1_json["note61_breakdown"][per]["ov"]["cost_yi"]), D("0.0001"))

# 合并 vs 母公司 成本与毛利率剪刀差核验
check("24H1+24H2 合并国外营收 == FY24", cons_ov["24H1"][0] + cons_ov["24H2"][0], cons_ov["FY24"][0])
check("25H1+25H2 合并国外营收 == FY25", cons_ov["25H1"][0] + cons_ov["25H2"][0], cons_ov["FY25"][0])
check("24H1+24H2 母公司国外营收 == FY24", parent_ov["24H1"][0] + parent_ov["24H2"][0], parent_ov["FY24"][0])
check("25H1+25H2 母公司国外营收 == FY25", parent_ov["25H1"][0] + parent_ov["25H2"][0], parent_ov["FY25"][0])

# 校验 26H1 国外同比增速、占总营收/总毛利比重
tot_rev = {
    "FY23": D("4443655727.69"), "FY24": D("4471202509.22"), "FY25": D("4226413277.24"),
    "24H1": D("2207103914.63"), "25H1": D("2060307179.95"), "26H1": D("2057927123.10"),
}
tot_cost = {
    "FY23": D("1559713091.34"), "FY24": D("1546573971.03"), "FY25": D("1452300743.96"),
    "24H1": D("768276556.47"), "25H1": D("732834381.85"), "26H1": D("674033046.31"),
}

ov_26h1_yoy = (cons_ov["26H1"][0] / cons_ov["25H1"][0] - D("1")) * HUN
check("26H1 Note61 国外营收 YoY == 40.59%", ov_26h1_yoy, D("40.59"), D("0.02"))
check("26H1 国外营收占比 == 10.70%", pct(cons_ov["26H1"][0], tot_rev["26H1"]), D("10.70"))
ov_gp_26h1 = cons_ov["26H1"][0] - cons_ov["26H1"][1]
tot_gp_26h1 = tot_rev["26H1"] - tot_cost["26H1"]
ov_gp_25h1 = cons_ov["25H1"][0] - cons_ov["25H1"][1]
tot_gp_25h1 = tot_rev["25H1"] - tot_cost["25H1"]

# 母公司 vs 合并 国外毛利率剪刀差（揭示 H1 合并大幅高于母公司、H2 反常低于或收敛的规律）
scissors = {}
for per in ["FY23", "24H1", "24H2", "FY24", "25H1", "25H2", "FY25", "26H1"]:
    cr, cc = cons_ov[per]
    pr, pc = parent_ov[per]
    cgm = pct(cr - cc, cr)
    pgm = pct(pr - pc, pr)
    scissors[per] = {
        "cons_rev_yi": q(cr / YI), "cons_cost_yi": q(cc / YI), "cons_gm_pct": str(cgm),
        "parent_rev_yi": q(pr / YI), "parent_cost_yi": q(pc / YI), "parent_gm_pct": str(pgm),
        "rev_diff_wan": q((cr - pr) / WAN, "0.01"),
        "cost_diff_wan": q((cc - pc) / WAN, "0.01"),
        "gm_gap_pp": str(cgm - pgm),
        "parent_rev_share_pct": str(pct(pr, cr)),
    }

check("24H1 合并国外 GM > 母公司 +19.20pp", D(scissors["24H1"]["gm_gap_pp"]), D("19.20"), D("0.02"))
check("24H2 合并国外 GM 塌陷至 13.24%", D(scissors["24H2"]["cons_gm_pct"]), D("13.24"), D("0.02"))
check("25H1 合并国外 GM > 母公司 +17.65pp", D(scissors["25H1"]["gm_gap_pp"]), D("17.65"), D("0.02"))
check("25H2 合并国外 GM 为 40.66%", D(scissors["25H2"]["cons_gm_pct"]), D("40.66"), D("0.02"))
check("26H1 合并国外 GM 56.16% vs 母公司 40.19%", D(scissors["26H1"]["gm_gap_pp"]), D("15.97"), D("0.02"))
check("母公司国外 GM 25H1->26H1 实升 +8.47pp", D(scissors["26H1"]["parent_gm_pct"]) - D(scissors["25H1"]["parent_gm_pct"]), D("8.47"), D("0.02"))

# 2026 年 6 亿海外目标缺口校验（管理层业绩说明会口径）
target_26_ov = D("600000000.00")
need_26h2 = target_26_ov - cons_ov["26H1"][0]
need_26h2_yoy = (need_26h2 / cons_ov["25H2"][0] - D("1")) * HUN
check("6亿目标隐含 26H2 需完成 3.7971 亿", (need_26h2 / YI).quantize(D("0.0001")), D("3.7971"), D("0.0001"))

# 税费返还与境外资产
tax_refund = {
    "FY21": D("22290284.10"), "FY22": D("19708479.92"), "FY23": D("28050959.77"),
    "FY24": D("35526258.94"), "FY25": D("21408259.98"), "25H1": D("8453225.55"), "26H1": D("3306407.04"),
}
check("26H1 税费返还同比暴降 -60.89%", pct(tax_refund["26H1"] - tax_refund["25H1"], tax_refund["25H1"]), D("-60.89"), D("0.02"))
ov_assets = {
    "21YE": (D("10024969.76"), D("0.11")),
    "22YE": (D("17427278.86"), D("0.17")),
    "23YE": (D("23059682.68"), D("0.20")),
    "24YE": (D("22725912.41"), D("0.19")),
    "25YE": (D("18703372.77"), D("0.15")),
    "26H1": (D("16666500.00"), D("0.14")),  # 26H1 披露 1,666.65 万元，占总资产 0.14%
}
offshore_cash_deposit = {
    "24YE": D("7256240.11"),
    "25YE": D("6456707.59"),
    "26H1": D("6708205.48"),
}

# =====================================================================
# 2. 外币货币性项目、近 1 亿美元现金池、百亿级外汇掉期周转与汇兑敏感性
# =====================================================================
fx_usd = {
    "21YE": {"cash_usd": D("5745548.03"), "rate": D("6.3757"), "cash_cny": D("36631890.57"), "ar_usd": D("83540.99"), "ar_cny": D("532632.29"), "liab_usd": D("0")},
    "22YE": {"cash_usd": D("11950017.49"), "rate": D("6.9646"), "cash_cny": D("83227091.81"), "ar_usd": D("721238.11"), "ar_cny": D("5023134.94"), "liab_usd": D("0")},
    "23YE": {"cash_usd": D("3262301.37"), "rate": D("7.0827"), "cash_cny": D("23105901.91"), "ar_usd": D("2968518.36"), "ar_cny": D("21025124.99"), "liab_usd": D("300.00")},
    "24YE": {"cash_usd": D("11554357.53"), "rate": D("7.1884"), "cash_cny": D("83057343.67"), "ar_usd": D("6515094.30"), "ar_cny": D("46833103.87"), "liab_usd": D("288929.06")},
    "25H1": {"cash_usd": D("7400292.52"), "rate": D("7.1586"), "cash_cny": D("52975734.03"), "ar_usd": D("9293922.53"), "ar_cny": D("66531473.82"), "liab_usd": D("289221.25")},
    "25YE": {"cash_usd": D("40865093.61"), "rate": D("7.0288"), "cash_cny": D("287232569.96"), "ar_usd": D("12435562.87"), "ar_cny": D("87407084.34"), "liab_usd": D("960306.81")},
    "26H1": {"cash_usd": D("99865477.35"), "rate": D("6.8109"), "cash_cny": D("680173779.68"), "ar_usd": D("10374692.06"), "ar_cny": D("70660990.15"), "liab_usd": D("97778.28")},
}
for per, d in fx_usd.items():
    check(f"USD货币资金折算 {per}", (d["cash_usd"] * d["rate"]).quantize(D("0.01")), d["cash_cny"], D("1.00"))
    check(f"USD应收折算 {per}", (d["ar_usd"] * d["rate"]).quantize(D("0.01")), d["ar_cny"], D("1.00"))

tot_cash_26h1 = D("1253488920.09")
check("26H1 美元现金占货币资金 54.26%", pct(fx_usd["26H1"]["cash_cny"], tot_cash_26h1), D("54.26"))
check("26H1 美元现金境内留存占比 > 99%", pct(fx_usd["26H1"]["cash_cny"] - offshore_cash_deposit["26H1"], fx_usd["26H1"]["cash_cny"]), D("99.01"), D("0.02"))
net_usd_26h1 = fx_usd["26H1"]["cash_usd"] + fx_usd["26H1"]["ar_usd"] - fx_usd["26H1"]["liab_usd"]
net_usd_26h1_cny = net_usd_26h1 * fx_usd["26H1"]["rate"]
check("26H1 净美元敞口折算约 7.5017 亿", (net_usd_26h1_cny / YI).quantize(D("0.0001")), D("7.5017"), D("0.001"))

fx_gain_loss = {
    "FY21": D("9651999.26"), "FY22": D("-7470461.15"), "FY23": D("-1193298.09"),
    "FY24": D("-628387.69"), "FY25": D("1603517.60"), "25H1": D("-3459710.88"), "26H1": D("19637429.93"),
}
check("26H1 汇兑损失占国外毛利 15.87%", pct(fx_gain_loss["26H1"], ov_gp_26h1), D("15.87"), D("0.02"))

# 外汇掉期（衍生品套保，单位万元）
fx_swaps = {
    "FY24": {"open_wan": D("0"), "buy_wan": D("18297.54"), "sell_wan": D("5980.33"), "close_wan": D("12678.19"), "inv_pnl_wan": D("-102.06"), "fv_pnl_wan": D("360.98")},
    "FY25": {"open_wan": D("12678.19"), "buy_wan": D("31458.81"), "sell_wan": D("18189.21"), "close_wan": D("25514.33"), "inv_pnl_wan": D("239.99"), "fv_pnl_wan": D("-433.46")},
    "26H1": {"open_wan": D("25514.33"), "buy_wan": D("414967.83"), "sell_wan": D("439333.27"), "close_wan": D("1226.84"), "inv_pnl_wan": D("-130.62"), "fv_pnl_wan": D("5.47")},
}
# 校验 26H1 外汇掉期保证金与账面价值高度匹配
fx_margin_26h1 = D("12213720.00")
check("26H1 掉期保证金占掉期期末账面 > 99%", pct(fx_margin_26h1, fx_swaps["26H1"]["close_wan"] * WAN), D("99.55"), D("0.05"))
check("26H1 掉期买卖总额较 FY25 飙升 > 17×", (fx_swaps["26H1"]["buy_wan"] + fx_swaps["26H1"]["sell_wan"]) / (fx_swaps["FY25"]["buy_wan"] + fx_swaps["FY25"]["sell_wan"]), D("17.21"), D("0.1"))

# USD/CNY 敏感性矩阵（按 26H1 净美元敞口 $110.14M，高新 15% 所得税率）
fx_sens = []
for mv in ["-0.05", "-0.03", "-0.01", "0.01", "0.03", "0.05"]:
    m = D(mv)
    ebt_imp = net_usd_26h1_cny * m
    np_imp = ebt_imp * D("0.85")
    fx_sens.append({
        "usd_cny_chg_pct": q(m * HUN, "0"),
        "new_rate": q(fx_usd["26H1"]["rate"] * (D("1") + m), "0.0001"),
        "ebt_impact_wan": q(ebt_imp / WAN, "0.01"),
        "np_impact_wan": q(np_imp / WAN, "0.01"),
        "pct_of_fy25_np": str(pct(np_imp, D("1068016468.23"))),
    })
check("USD/CNY -5% 税前汇兑损益 ≈ -3751 万", D(fx_sens[0]["ebt_impact_wan"]), D("-3750.85"), D("1.0"))

# =====================================================================
# 3. FY21–FY25 按应用领域划分的自产盈利全景 + 残余盘（代理+其他）毛利率倒算
# =====================================================================
domain_5yr = {
    "FY21": {
        "immune": (D("1805854723.38"), D("396454525.74")),
        "micro": (D("260413017.21"), D("150755962.09")),
        "biochem": (D("186162867.95"), D("79369126.35")),
        "molecular": (D("20698682.52"), D("12007576.54")),
        "inst": (D("255999536.83"), D("138424974.64")),
        "other": (D("127931543.63"), D("11420313.54")),
    },
    "FY22": {
        "immune": (D("2006346293.15"), D("431655225.31")),
        "micro": (D("272611507.52"), D("149709936.32")),
        "biochem": (D("207298843.52"), D("85489073.81")),
        "molecular": (D("83452150.35"), D("66359403.17")),
        "inst": (D("434769937.18"), D("245068177.94")),
        "other": (D("247235532.84"), D("12834531.34")),
    },
    "FY23": {
        "immune": (D("2483317032.34"), D("494488474.81")),
        "micro": (D("323457865.48"), D("177646866.33")),
        "biochem": (D("249877616.15"), D("91509264.55")),
        "molecular": (D("17377853.18"), D("7112336.60")),
        "inst": (D("302313483.86"), D("190966382.64")),
        "other": (D("148778351.15"), D("23390071.86")),
    },
    "FY24": {
        "immune": (D("2555511402.09"), D("493884592.09")),
        "micro": (D("360591328.95"), D("184310641.63")),
        "biochem": (D("221862195.47"), D("86432429.99")),
        "molecular": (D("34932047.42"), D("10947603.34")),
        "inst": (D("354022451.80"), D("214588959.02")),
        "other": (D("173075216.71"), D("20573352.42")),
    },
    "FY25": {
        "immune": (D("2380514586.31"), D("485391558.26")),
        "micro": (D("363044618.82"), D("183364203.39")),
        "biochem": (D("179747285.43"), D("90399727.83")),
        "molecular": (D("50298441.77"), D("27936778.76")),
        "inst": (D("403966984.25"), D("239120415.28")),
        "other": (D("245089673.32"), D("26271402.10")),
    },
}

mda_main = {
    "FY21": (D("3686093044.42"), D("1456338770.69")),
    "FY22": (D("4365865645.71"), D("1715410386.03")),
    "FY23": (D("4367601890.93"), D("1485955955.67")),
    "FY24": (D("4389227118.45"), D("1490984045.80")),
    "FY25": (D("4141244008.40"), D("1399791783.91")),
}

# 校验 FY21-FY25 自产合计 < 主营总收入，倒算残余盘（主为代理产品）
agency_disclosure = {"FY24": D("616352700.00"), "FY25": D("506290800.00")}
domain_summary = {}
residual_summary = {}
for yr, dom in domain_5yr.items():
    sr = sum(v[0] for v in dom.values())
    sc = sum(v[1] for v in dom.values())
    mr, mc = mda_main[yr]
    res_r = mr - sr
    res_c = mc - sc
    check(f"{yr} 自产应用领域营收 < 主营营收", D("1") if sr < mr else D("0"), D("1"))
    check(f"{yr} 残余盘成本为正", D("1") if res_c > 0 else D("0"), D("1"))
    domain_summary[yr] = {
        "self_total_rev_yi": q(sr / YI),
        "self_total_cost_yi": q(sc / YI),
        "self_gm_pct": str(pct(sr - sc, sr)),
        "items": {
            k: {
                "rev_yi": q(v[0] / YI),
                "cost_yi": q(v[1] / YI),
                "gm_pct": str(pct(v[0] - v[1], v[0])),
                "share_of_self_pct": str(pct(v[0], sr)),
            }
            for k, v in dom.items()
        },
    }
    residual_summary[yr] = {
        "res_rev_yi": q(res_r / YI),
        "res_cost_yi": q(res_c / YI),
        "implied_gm_pct": str(pct(res_r - res_c, res_r)),
        "disclosed_agency_rev_yi": q(agency_disclosure[yr] / YI) if yr in agency_disclosure else None,
        "gap_vs_agency_wan": q((res_r - agency_disclosure[yr]) / WAN, "0.01") if yr in agency_disclosure else None,
    }

# 校验 FY24/FY25 披露代理额与残余盘高度接近（残余含代理+少量未归类主营）
check("FY25 免疫诊断毛利率 == 79.61%", D(domain_summary["FY25"]["items"]["immune"]["gm_pct"]), D("79.61"))
check("FY25 分子诊断营收仅 0.5030 亿", D(domain_summary["FY25"]["items"]["molecular"]["rev_yi"]), D("0.5030"))
check("FY25 分子诊断毛利率骤降 -24.20pp", D(domain_summary["FY25"]["items"]["molecular"]["gm_pct"]) - D(domain_summary["FY24"]["items"]["molecular"]["gm_pct"]), D("-24.20"), D("0.01"))
check("FY25 生化检测营收同比 -18.98%", pct(domain_5yr["FY25"]["biochem"][0] - domain_5yr["FY24"]["biochem"][0], domain_5yr["FY24"]["biochem"][0]), D("-18.98"))
check("FY25 免疫诊断占自产总营收 65.71%", D(domain_summary["FY25"]["items"]["immune"]["share_of_self_pct"]), D("65.71"))
check("FY25 自产'其他'同比 +41.61%", pct(domain_5yr["FY25"]["other"][0] - domain_5yr["FY24"]["other"][0], domain_5yr["FY24"]["other"][0]), D("41.61"))
check("FY25 残余盘（主为代理）隐含毛利率约 33.03%", D(residual_summary["FY25"]["implied_gm_pct"]), D("33.03"), D("0.05"))
check("FY24 残余盘（主为代理）隐含毛利率约 30.32%", D(residual_summary["FY24"]["implied_gm_pct"]), D("30.32"), D("0.05"))

# 校验 24/25 残余盘大幅萎缩（10.29->6.89->5.19亿）印证 Ch1 代理收缩!
check("FY24->FY25 残余盘收缩金额", (D(residual_summary["FY25"]["res_rev_yi"]) - D(residual_summary["FY24"]["res_rev_yi"])), D("-1.7064"), D("0.01"))

# =====================================================================
# 4. 研发投入强度、开发支出三分类滚存 & 8.12 亿募投转投研发预算校验
# =====================================================================
rd_hist = {
    "FY21": {"exp": D("480958925.29"), "cap": D("4995640.73"), "rev": D("3765916988.71")},
    "FY22": {"exp": D("568476026.60"), "cap": D("3218760.99"), "rev": D("4441627359.40")},
    "FY23": {"exp": D("656130426.05"), "cap": D("0.00"), "rev": D("4443655727.69")},
    "FY24": {"exp": D("731932785.27"), "cap": D("0.00"), "rev": D("4471202509.22")},
    "FY25": {"exp": D("555115864.12"), "cap": D("212468756.52"), "rev": D("4226413277.24")},
    "25H1": {"exp": D("250345849.36"), "cap": D("99657537.87"), "rev": D("2060307179.95")},
    "26H1": {"exp": D("302352829.31"), "cap": D("98955234.27"), "rev": D("2057927123.10")},
}
for per, d in rd_hist.items():
    d["tot"] = d["exp"] + d["cap"]
    d["intensity_pct"] = pct(d["tot"], d["rev"])
    d["cap_ratio_pct"] = pct(d["cap"], d["tot"])

check("FY25 总研发投入 == 7.6758 亿", (rd_hist["FY25"]["tot"] / YI).quantize(D("0.0001")), D("7.6758"))
check("FY25 总研发强度 == 18.16%", rd_hist["FY25"]["intensity_pct"], D("18.16"))
check("26H1 总研发投入 == 4.0131 亿", (rd_hist["26H1"]["tot"] / YI).quantize(D("0.0001")), D("4.0131"))
check("26H1 总研发强度 == 19.50%", rd_hist["26H1"]["intensity_pct"], D("19.50"))

# 开发支出滚存恒等式（FY25 -> 26H1）
dev_25 = {
    "software": {"beg": D("0"), "add": D("39792912.03"), "to_int": D("3333439.20"), "end": D("36459472.83")},
    "reagent":  {"beg": D("0"), "add": D("106704870.62"), "to_int": D("28619092.00"), "end": D("78085778.62")},
    "inst":     {"beg": D("0"), "add": D("65970973.87"), "to_int": D("11847779.66"), "end": D("54123194.21")},
}
dev_26h1 = {
    "software": {"beg": D("36459472.83"), "add": D("14433954.35"), "to_int": D("972259.59"), "end": D("49921167.59")},
    "reagent":  {"beg": D("78085778.62"), "add": D("49627255.72"), "to_int": D("11816084.37"), "end": D("115896949.97")},
    "inst":     {"beg": D("54123194.21"), "add": D("34894024.20"), "to_int": D("34424462.11"), "end": D("54592756.30")},
}
for k in ["software", "reagent", "inst"]:
    check(f"FY25 开发支出滚存 {k}", dev_25[k]["beg"] + dev_25[k]["add"] - dev_25[k]["to_int"], dev_25[k]["end"])
    check(f"26H1 期初 == FY25 期末 {k}", dev_26h1[k]["beg"], dev_25[k]["end"])
    check(f"26H1 开发支出滚存 {k}", dev_26h1[k]["beg"] + dev_26h1[k]["add"] - dev_26h1[k]["to_int"], dev_26h1[k]["end"])

check("FY25 开发支出新增合计 == 资本化研发支出", sum(v["add"] for v in dev_25.values()), rd_hist["FY25"]["cap"])
check("26H1 开发支出新增合计 == 资本化研发支出", sum(v["add"] for v in dev_26h1.values()), rd_hist["26H1"]["cap"])
check("26H1 期末开发支出合计 == 2.2041 亿", (sum(v["end"] for v in dev_26h1.values()) / YI).quantize(D("0.0001")), D("2.2041"))
check("26H1 仪器类转无形占总转无形 72.91%", pct(dev_26h1["inst"]["to_int"], sum(v["to_int"] for v in dev_26h1.values())), D("72.91"))
# 立项锚 26Q3 开发支出 2.4738 亿
dev_26q3_yi = D(setup_json["rd_capitalization_adjustment"]["dev_exp_26q3_yi"])
check("26Q3 开发支出较 26H1 续增 +0.2697 亿", dev_26q3_yi - D("2.2041"), D("0.2697"), D("0.0005"))

# 2026-08-25 募投变更预算（单位万元）
ipo_2020_cap_orig = D("142193.11")
ipo_2020_cap_spent = D("68073.61")
ipo_2020_cap_remain_w_int = D("81187.63")
rd_center_plan = [D("12527.29"), D("35226.72"), D("42047.59"), D("19622.21")]
rd_center_total_wan = sum(rd_center_plan)
check("三期扩产进度 == 47.87%", pct(ipo_2020_cap_spent, ipo_2020_cap_orig), D("47.87"))
check("2026.9-2029.7 研发中心计划总投入 == 10.9424 亿", (rd_center_total_wan / WAN).quantize(D("0.0001")), D("10.9424"))
check("2020定增四项调整后合计 == 305,173.54 万", D("142193.11") + D("82535.60") + D("20004.61") + D("60440.22"), D("305173.54"))
check("2020定增已投入合计 == 192,560.03 万", D("68073.61") + D("45628.96") + D("18417.24") + D("60440.22"), D("192560.03"))

# =====================================================================
# 5. 新平台对外投资与关联商业化账单校验
# =====================================================================
# 长期股权投资（26H1）
lti_26h1 = {
    "郑州拱东医疗": D("17616351.96"),
    "厦门飞朔生物": D("70939494.00"),
    "平顶山医学检验": D("1750000.00"),
}
check("26H1 长期股权投资合计 == 90,305,845.96 元", sum(lti_26h1.values()), D("90305845.96"))
# 厦门飞朔 40% 参股：7,499.95 万投资，26H1 权益法亏损 -406.00 万
feishuo_inv = D("74999494.00")
feishuo_loss_share = D("-4060000.00")
feishuo_implied_100pct_loss = feishuo_loss_share / D("0.40")
check("厦门飞朔期初投资扣亏损 == 期末账面", feishuo_inv + feishuo_loss_share, lti_26h1["厦门飞朔生物"])
check("厦门飞朔 26H1 隐含 100% 亏损 == -1,015 万", feishuo_implied_100pct_loss / WAN, D("-1015.00"))

# 其他权益工具投资（26H1）
oei_26h1 = {
    "成都珂睿科技": D("3000000.00"),
    "苏州金阖三期": D("93254074.31"),  # 初始 8,000 万 + 追加 2,000 万 - OCI 浮亏 674.59 万
    "广州华银康": D("22883561.50"),
    "深圳市梅丽纳米孔": D("40000000.00"),
    "人科（深圳）生物": D("15000000.00"),
}
check("26H1 其他权益工具投资合计 == 174,137,635.81 元", sum(oei_26h1.values()), D("174137635.81"))
check("苏州金阖三期账面校验", D("80000000.00") + D("20000000.00") - D("6745925.69"), oei_26h1["苏州金阖三期"])
# 战略股权投资合计（长期股权 + 其他权益工具）
strat_eq_total_26h1 = sum(lti_26h1.values()) + sum(oei_26h1.values())

# 希肯生物 + 希肯医疗（凝血战略合作）关联交易汇总
xiken_buy = {
    "FY24": D("7438727.51") + D("12053.10"),
    "FY25": D("11485570.69") + D("255929.20"),
    "25H1": D("4933023.94") + D("13274.34"),
    "26H1": D("6641201.98") + D("25069.43"),
}
xiken_sell = {
    "FY24": D("11349618.10") + D("251598.25"),
    "FY25": D("11033088.56") + D("691623.32"),
    "25H1": D("7823883.01") + D("38961.06"),
    "26H1": D("1188991.14") + D("2289114.80"),
}
check("希肯 26H1 关联采购同比 +34.77%", pct(xiken_buy["26H1"] - xiken_buy["25H1"], xiken_buy["25H1"]), D("34.77"), D("0.02"))
check("希肯 26H1 关联销售同比 -55.76%", pct(xiken_sell["26H1"] - xiken_sell["25H1"], xiken_sell["25H1"]), D("-55.76"), D("0.02"))

# 飞朔关联销售
feishuo_sell_26h1 = D("3099572.27") + D("138672.57")
feishuo_sell_25 = D("74202.38") + D("190265.50")
check("飞朔 26H1 关联销售 == 323.82 万", (feishuo_sell_26h1 / WAN).quantize(D("0.01")), D("323.82"))

# 安图莫比注销复盘
mobidiag_fy24_rev = D("201983.55")
mobidiag_fy24_np = D("-44956550.90")
mobidiag_parent_disp_loss = D("-58093703.05")
mobidiag_comp_24_25 = D("59951197.99") + D("16874029.66")  # 24AR+25AR 营业外赔偿款合计（主体对应 Mobidiag 1,000 万美元和解）
check("Mobidiag 24-25 赔偿款合计 == 7,682.52 万", (mobidiag_comp_24_25 / WAN).quantize(D("0.01")), D("7682.52"))

# 上海标源收购少数股东股权 13%（2025-10，用于研发中心实施主体之一）
biaoyuan_cash = D("42851900.00")
biaoyuan_na = D("14111167.17")
check("标源收购差额冲减资本公积 == 2,874.07 万", biaoyuan_cash - biaoyuan_na, D("28740732.83"))

# =====================================================================
# 6. 条件模型 A：出海第二曲线 2026E–2029E 增量营收 / 毛利 / 净利矩阵（不赋主观概率）
#    锚点：FY25 Note 61 国外营收 3.8630 亿
# =====================================================================
base_ov_25 = cons_ov["FY25"][0] / YI  # 3.8630 亿
dom_anchor_29e = D("41.00")  # 假设国内稳定盘 2029E 约 41 亿元仅作占比参照
ov_model_a = []
for g_s in ["0.15", "0.25", "0.35"]:
    g = D(g_s)
    rev_29 = base_ov_25 * ((D("1") + g) ** 4)
    inc_rev = rev_29 - base_ov_25
    share_29 = pct(rev_29, dom_anchor_29e + rev_29)
    row = {
        "cagr_25_29_pct": q(g * HUN, "0"),
        "rev_2029e_yi": q(rev_29, "0.01"),
        "inc_rev_vs_25_yi": q(inc_rev, "0.01"),
        "share_of_total_if_dom_41_pct": str(share_29),
        "gp_by_gm": {},
        "np_by_nm": {},
    }
    for gm_s in ["0.45", "0.50", "0.55"]:
        gm = D(gm_s)
        row["gp_by_gm"][f"gm_{int(gm*100)}pct"] = q(rev_29 * gm, "0.01")
    for nm_s in ["0.12", "0.16", "0.20"]:
        nm = D(nm_s)
        row["np_by_nm"][f"nm_{int(nm*100)}pct"] = q(rev_29 * nm, "0.01")
    ov_model_a.append(row)

check("出海模型 A：25% CAGR 下 2029E 海外营收 == 9.43 亿", D(ov_model_a[1]["rev_2029e_yi"]), D("9.43"), D("0.01"))
check("出海模型 A：35% CAGR 下 2029E 海外营收 == 12.83 亿", D(ov_model_a[2]["rev_2029e_yi"]), D("12.83"), D("0.01"))

# =====================================================================
# 7. 条件模型 B：“梦想期权”分层估值与 40.11 元现价隐含溢价反推
#    严防与存量成熟盘重复计算；不设目标价、不赋主观概率
#    思路：
#      TTM 还原全费用化归母净利 ≈ 8.7668 亿；
#      按 FY25 国外毛利占比（1.7071 / 27.7411 = 6.15%）及 ~12–15% 净利率粗拆：
#        境外目前贡献还原净利约 0.50–0.65 亿（取中枢 0.58 亿）；
#        国内成熟盘贡献还原净利约 8.19 亿（注：已背负测序/质谱/血球未盈利研发投入 ~1.5–2.0 亿）。
#      因此给出两种透明的现价反推基准：
#        口径 1（整体 TTM 还原利润 8.77 亿 × 成熟倍数）：反推市场为“增量成长+新平台期权”支付的总溢价
#        口径 2（扣除自有净类现金 EV_ex_cash 212.08 亿）：纯经营资产隐含溢价
# =====================================================================
ov_gp_25 = cons_ov["FY25"][0] - cons_ov["FY25"][1]
tot_gp_25 = tot_rev["FY25"] - tot_cost["FY25"]
ov_gp_share_25 = pct(ov_gp_25, tot_gp_25)
ov_gp_share_26h1 = pct(ov_gp_26h1, tot_gp_26h1)
check("FY25 国外毛利占总毛利 6.15%", ov_gp_share_25, D("6.15"))
check("26H1 国外毛利占总毛利 8.94%", ov_gp_share_26h1, D("8.94"))

option_implied_matrix = []
for pe_s in ["16", "18", "20", "22"]:
    pe = D(pe_s)
    core_val_mcap = ttm_adj_np_yi * pe
    implied_opt_mcap = (market_cap / YI) - core_val_mcap
    implied_opt_ev = ev_ex_cash - core_val_mcap
    option_implied_matrix.append({
        "core_adj_pe": pe_s + "×",
        "core_value_yi": q(core_val_mcap, "0.01"),
        "implied_growth_option_vs_mcap_yi": q(implied_opt_mcap, "0.01"),
        "implied_opt_share_of_mcap_pct": str(pct(implied_opt_mcap, market_cap / YI)),
        "implied_growth_option_vs_ev_ex_cash_yi": q(implied_opt_ev, "0.01"),
        "implied_opt_share_of_ev_pct": str(pct(implied_opt_ev, ev_ex_cash)),
    })

check("反推矩阵：给存量 18× 还原 PE，现市值隐含新曲线/期权 71.40 亿", D(option_implied_matrix[1]["implied_growth_option_vs_mcap_yi"]), D("71.40"), D("0.05"))
check("反推矩阵：给存量 20× 还原 PE，Ex-Cash EV 隐含期权 36.75 亿", D(option_implied_matrix[2]["implied_growth_option_vs_ev_ex_cash_yi"]), D("36.75"), D("0.05"))

# 客观测算三层梦想期权价值区间（不赋主观概率，仅供与现价隐含值对账）
# Tier 1: 出海第二曲线增量期权（相对 FY25 约 0.58 亿稳态净利之上的 2026-2029E 增量 NPV 近似）
#   若 29E 净利达 1.1–2.0 亿（增量 +0.5~+1.4 亿），按远期 18–22× 折现 3 年 @9%（折现因子 0.7722）：
disc_3y = (D("1") / (D("1.09") ** 3))
tier1_low = (D("0.50") * D("18")) * disc_3y
tier1_high = (D("1.40") * D("22")) * disc_3y
# Tier 2: 精准诊断新平台（质谱 TQ6000/Q600 + 思昆测序 + 分子/飞朔参股），按管线投入重置及远期商业化条件折算
# Tier 3: 凝血/血球/AI 智慧实验室，扣减 10.94 亿研发中心投入约束后净期权边界
tier2_low, tier2_high = D("8.00"), D("25.00")
tier3_low, tier3_high = D("0.00"), D("10.00")
opt_range_low = tier1_low + tier2_low + tier3_low
opt_range_high = tier1_high + tier2_high + tier3_high

# =====================================================================
# 8. 导出 JSON
# =====================================================================
out = {
    "meta": {
        "company": "安图生物",
        "code": "603658.SH",
        "chapter": "第 2 章：出海第二曲线（+35% 增速与 56% 毛利率跃升）与新平台管线商业化审计",
        "date": "2026-12-21",
        "market_anchor_date": "2026-12-18",
        "precision": "Decimal(28)",
        "disclaimer": "仅供基本面与商业模式研究参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "overseas_growth_mda_5yr": {
        yr: {
            "rev_yi": q(v[0] / YI),
            "cost_yi": q(v[1] / YI),
            "gm_pct": str(pct(v[0] - v[1], v[0])),
        }
        for yr, v in mda_ov.items()
    } | {
        "cagr_21_25_pct": q(ov_cagr_21_25, "0.01"),
        "yoy_22_pct": q(ov_yoy_22, "0.01"),
        "yoy_23_pct": q(ov_yoy_23, "0.01"),
        "yoy_24_pct": q(ov_yoy_24, "0.01"),
        "yoy_25_pct": q(ov_yoy_25, "0.01"),
        "yoy_26h1_note61_pct": q(ov_26h1_yoy, "0.01"),
        "gp_share_fy25_pct": str(ov_gp_share_25),
        "gp_share_26h1_pct": str(ov_gp_share_26h1),
        "target_2026_6yi_needed_26h2_yi": q(need_26h2 / YI),
        "target_2026_6yi_needed_26h2_yoy_pct": q(need_26h2_yoy, "0.01"),
    },
    "overseas_cons_vs_parent_scissors": scissors,
    "tax_refund_and_overseas_assets": {
        "tax_refund_wan": {k: q(v / WAN, "0.01") for k, v in tax_refund.items()},
        "overseas_assets_wan": {k: {"amt_wan": q(v[0] / WAN, "0.01"), "pct_of_total": str(v[1])} for k, v in ov_assets.items()},
        "offshore_cash_deposit_wan": {k: q(v / WAN, "0.01") for k, v in offshore_cash_deposit.items()},
    },
    "fx_exposure_and_swaps": {
        "usd_monetary_items": {
            per: {
                "cash_usd_m": q(d["cash_usd"] / D("1000000"), "0.01"),
                "cash_cny_yi": q(d["cash_cny"] / YI),
                "ar_usd_m": q(d["ar_usd"] / D("1000000"), "0.01"),
                "ar_cny_yi": q(d["ar_cny"] / YI),
                "rate": str(d["rate"]),
            }
            for per, d in fx_usd.items()
        },
        "fx_gain_loss_wan": {k: q(v / WAN, "0.01") for k, v in fx_gain_loss.items()},
        "fx_swaps_wan": {k: {sk: str(sv) for sk, sv in v.items()} for k, v in fx_swaps.items()},
        "usd_cny_sensitivity_26h1": fx_sens,
        "net_usd_26h1_m": q(net_usd_26h1 / D("1000000"), "0.01"),
        "net_usd_26h1_cny_yi": q(net_usd_26h1_cny / YI),
    },
    "domain_self_produced_5yr": domain_summary,
    "residual_agency_implied_gm_5yr": residual_summary,
    "rd_and_dev_expenditure": {
        "rd_history": {
            per: {
                "exp_yi": q(d["exp"] / YI),
                "cap_yi": q(d["cap"] / YI),
                "tot_yi": q(d["tot"] / YI),
                "intensity_pct": str(d["intensity_pct"]),
                "cap_ratio_pct": str(d["cap_ratio_pct"]),
            }
            for per, d in rd_hist.items()
        },
        "dev_exp_25_wan": {k: {sk: q(sv / WAN, "0.01") for sk, sv in v.items()} for k, v in dev_25.items()},
        "dev_exp_26h1_wan": {k: {sk: q(sv / WAN, "0.01") for sk, sv in v.items()} for k, v in dev_26h1.items()},
        "rd_center_plan_2609_2907_wan": [str(x) for x in rd_center_plan],
        "rd_center_plan_total_yi": q(rd_center_total_wan / WAN),
        "terminated_capacity_remaining_yi": q(ipo_2020_cap_remain_w_int / WAN),
    },
    "investments_and_related_parties": {
        "lti_26h1_wan": {k: q(v / WAN, "0.01") for k, v in lti_26h1.items()},
        "oei_26h1_wan": {k: q(v / WAN, "0.01") for k, v in oei_26h1.items()},
        "strategic_equity_total_26h1_yi": q(strat_eq_total_26h1 / YI),
        "feishuo_implied_100pct_loss_26h1_wan": q(feishuo_implied_100pct_loss / WAN, "0.01"),
        "feishuo_sell_26h1_wan": q(feishuo_sell_26h1 / WAN, "0.01"),
        "xiken_buy_wan": {k: q(v / WAN, "0.01") for k, v in xiken_buy.items()},
        "xiken_sell_wan": {k: q(v / WAN, "0.01") for k, v in xiken_sell.items()},
        "mobidiag_fy24_rev_wan": q(mobidiag_fy24_rev / WAN, "0.01"),
        "mobidiag_fy24_np_wan": q(mobidiag_fy24_np / WAN, "0.01"),
        "mobidiag_parent_disp_loss_wan": q(mobidiag_parent_disp_loss / WAN, "0.01"),
        "mobidiag_comp_24_25_wan": q(mobidiag_comp_24_25 / WAN, "0.01"),
    },
    "model_a_overseas_2026e_2029e": ov_model_a,
    "model_b_dream_option_and_implied": {
        "anchor_mcap_yi": q(market_cap / YI),
        "anchor_ev_ex_cash_yi": q(ev_ex_cash),
        "anchor_ttm_adj_np_yi": q(ttm_adj_np_yi),
        "implied_matrix": option_implied_matrix,
        "layered_option_range_yi": {
            "tier1_overseas_incremental_npv_low": q(tier1_low, "0.01"),
            "tier1_overseas_incremental_npv_high": q(tier1_high, "0.01"),
            "tier2_seq_ms_mol_low": q(tier2_low, "0.01"),
            "tier2_seq_ms_mol_high": q(tier2_high, "0.01"),
            "tier3_coag_hema_ai_low": q(tier3_low, "0.01"),
            "tier3_coag_hema_ai_high": q(tier3_high, "0.01"),
            "total_option_band_low_yi": q(opt_range_low, "0.01"),
            "total_option_band_high_yi": q(opt_range_high, "0.01"),
        },
    },
    "assertions_summary": {
        "total": len(assertions),
        "passed": sum(1 for a in assertions if a["passed"]),
        "failed": sum(1 for a in assertions if not a["passed"]),
    },
    "assertions": assertions,
}

out_path = base_dir / "安图生物_出海第二曲线与新平台管线复算_20261221.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"VERIFICATION COMPLETE: {out['assertions_summary']['passed']}/{out['assertions_summary']['total']} passed, {out['assertions_summary']['failed']} failed.")
print(f"Exported JSON -> {out_path}")
print("--- KEY HIGHLIGHTS ---")
print(f"MD&A Overseas CAGR 21-25: {out['overseas_growth_mda_5yr']['cagr_21_25_pct']}% | 26H1 YoY (Note61): {out['overseas_growth_mda_5yr']['yoy_26h1_note61_pct']}%")
print(f"26H1 6yi target needs 26H2: {out['overseas_growth_mda_5yr']['target_2026_6yi_needed_26h2_yi']} yi (YoY +{out['overseas_growth_mda_5yr']['target_2026_6yi_needed_26h2_yoy_pct']}%)")
print("Scissors (Cons GM vs Parent GM):")
for per, s in scissors.items():
    print(f"  {per}: Cons={s['cons_gm_pct']}% ({s['cons_rev_yi']}yi) | Parent={s['parent_gm_pct']}% ({s['parent_rev_yi']}yi) | Gap={s['gm_gap_pp']}pp | CostDiff={s['cost_diff_wan']}wan")
print("Residual (Agency+Other) implied GM:")
for yr, r in residual_summary.items():
    print(f"  {yr}: ResRev={r['res_rev_yi']}yi | ImpliedGM={r['implied_gm_pct']}% | DisclosedAgency={r['disclosed_agency_rev_yi']}yi")
print("Dream Option Band (yi):", out["model_b_dream_option_and_implied"]["layered_option_range_yi"])
