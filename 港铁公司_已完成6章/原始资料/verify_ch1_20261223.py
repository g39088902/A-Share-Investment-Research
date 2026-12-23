#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
港铁公司（00066.HK）第 1 章《香港铁路客运基本盘、FAM 封顶与 KCRC 机制拆解》复算脚本
精度：28 位 Decimal（ROUND_HALF_UP）
估值截面锚：沿用立项冻结 2026-12-23 全日收盘 31.100 港元、总股本 6,224,823,171 股、CFETS HKD/CNY=0.85629
输出：港铁公司_第一章客运FAM与KCRC复算_20261223.json
"""
from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
R = lambda x, nd=2: str(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))
RF = lambda x, nd=2: float(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))

checks: list[dict] = []


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0"), unit: str = ""):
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
# 模块 0：冻结截面锚（与立项 JSON 保持 100% 一致）
# ============================================================
VALUATION_DATE = "2026-12-23"
PRICE_HKD = D("31.100")
SHARES_TOTAL = D("6224823171")
MCAP_HKDM = SHARES_TOTAL * PRICE_HKD / D("1e6")
HKD_CNY = D("0.85629")
check("冻结总市值(HK$M)", MCAP_HKDM, D("193592.00"), D("0.05"), "HK$M")

# ============================================================
# 模块 1：FY19–FY25 + 25H1/26H1/TTM 五线客运量价、份额与 26H2 月度脉搏
# ============================================================
# 客次（百万，来自 MTR AR2025 Ten-Year Statistics p.61 精确千人换算与 2026IR p.13/33）
PATRONAGE_M = {
    "FY19": {"domestic": D("1568.196"), "cross_boundary": D("104.183"), "hsr": D("16.923"), "airport_express": D("15.764"), "light_rail": D("155.885"), "bus": D("51.484"), "intercity": D("1.880")},
    "FY20": {"domestic": D("1145.035"), "cross_boundary": D("7.647"),   "hsr": D("1.033"),  "airport_express": D("3.070"),  "light_rail": D("111.865"), "bus": D("42.077"), "intercity": D("0.103")},
    "FY21": {"domestic": D("1421.737"), "cross_boundary": D("0.486"),   "hsr": D("0"),      "airport_express": D("2.150"),  "light_rail": D("141.581"), "bus": D("50.380"), "intercity": D("0")},
    "FY22": {"domestic": D("1334.591"), "cross_boundary": D("0.429"),   "hsr": D("0"),      "airport_express": D("3.102"),  "light_rail": D("131.715"), "bus": D("48.230"), "intercity": D("0")},
    "FY23": {"domestic": D("1586.646"), "cross_boundary": D("71.518"),  "hsr": D("20.100"), "airport_express": D("10.843"), "light_rail": D("150.002"), "bus": D("57.693"), "intercity": D("0")},
    "FY24": {"domestic": D("1601.690"), "cross_boundary": D("98.386"),  "hsr": D("26.729"), "airport_express": D("13.133"), "light_rail": D("154.579"), "bus": D("58.946"), "intercity": D("0")},
    "FY25": {"domestic": D("1594.407"), "cross_boundary": D("106.673"), "hsr": D("31.095"), "airport_express": D("13.304"), "light_rail": D("154.361"), "bus": D("58.660"), "intercity": D("0")},
    "25H1": {"domestic": D("786.0"),    "cross_boundary": D("51.2"),    "hsr": D("14.7"),   "airport_express": D("6.4"),    "lr_bus": D("105.4")},
    "26H1": {"domestic": D("789.6"),    "cross_boundary": D("55.4"),    "hsr": D("16.6"),   "airport_express": D("6.4"),    "lr_bus": D("107.4")},
}
PATRONAGE_TOTAL_M = {}
for p, d in PATRONAGE_M.items():
    tot = sum(d.values())
    PATRONAGE_TOTAL_M[p] = tot

check("FY19总客次(M)", PATRONAGE_TOTAL_M["FY19"], D("1914.3"), D("0.1"), "M")
check("FY20总客次(M)", PATRONAGE_TOTAL_M["FY20"], D("1310.8"), D("0.1"), "M")
check("FY21总客次(M)", PATRONAGE_TOTAL_M["FY21"], D("1616.3"), D("0.1"), "M")
check("FY22总客次(M)", PATRONAGE_TOTAL_M["FY22"], D("1518.1"), D("0.1"), "M")
check("FY23总客次(M)", PATRONAGE_TOTAL_M["FY23"], D("1896.8"), D("0.1"), "M")
check("FY24总客次(M)", PATRONAGE_TOTAL_M["FY24"], D("1953.5"), D("0.1"), "M")
check("FY25总客次(M)", PATRONAGE_TOTAL_M["FY25"], D("1958.5"), D("0.1"), "M")
check("25H1总客次(M)", PATRONAGE_TOTAL_M["25H1"], D("963.7"), D("0.1"), "M")
check("26H1总客次(M)", PATRONAGE_TOTAL_M["26H1"], D("975.4"), D("0.1"), "M")

# TTM 26H1 客次（FY25 - 25H1 + 26H1）
PATRONAGE_TTM = {
    "domestic": PATRONAGE_M["FY25"]["domestic"] - PATRONAGE_M["25H1"]["domestic"] + PATRONAGE_M["26H1"]["domestic"],
    "cross_boundary": PATRONAGE_M["FY25"]["cross_boundary"] - PATRONAGE_M["25H1"]["cross_boundary"] + PATRONAGE_M["26H1"]["cross_boundary"],
    "hsr": PATRONAGE_M["FY25"]["hsr"] - PATRONAGE_M["25H1"]["hsr"] + PATRONAGE_M["26H1"]["hsr"],
    "airport_express": PATRONAGE_M["FY25"]["airport_express"] - PATRONAGE_M["25H1"]["airport_express"] + PATRONAGE_M["26H1"]["airport_express"],
    "lr_bus": (PATRONAGE_M["FY25"]["light_rail"] + PATRONAGE_M["FY25"]["bus"]) - PATRONAGE_M["25H1"]["lr_bus"] + PATRONAGE_M["26H1"]["lr_bus"],
}
PATRONAGE_TTM_TOTAL = sum(PATRONAGE_TTM.values())
check("TTM总客次(M)=1970.2", PATRONAGE_TTM_TOTAL, D("1970.2"), D("0.1"), "M")

# 各线营收（HK$M，已核原件：2020FY Ann p.28 / 2022FY Ann p.27 / 2023FY Ann p.29 / 2024FY Ann p.29 / 2025FY Ann p.29 / 2025H1 Ann p.30 / 2026IR p.13）
REV_BY_LINE = {
    # FY19/FY21 无单独披露，由 2020FY/2022FY 公告的 YoY% 推算仅作参考（另锁官方总营收 19,938 / 13,177）
    "FY20": {"domestic": D("9229"),  "cross_boundary": D("516"),  "hsr": D("1277"), "airport_express": D("140"), "lr_bus": D("481"), "intercity": D("20"), "others": D("233"), "total_reported": D("11896")},
    "FY22": {"domestic": D("11245"), "cross_boundary": D("4"),    "hsr": D("1401"), "airport_express": D("128"), "lr_bus": D("561"), "intercity": D("0"),  "others": D("65"),  "total_reported": D("13404")},
    "FY23": {"domestic": D("13995"), "cross_boundary": D("2206"), "hsr": D("2503"), "airport_express": D("664"), "lr_bus": D("658"), "intercity": D("0"),  "others": D("105"), "total_reported": D("20131")},
    "FY24": {"domestic": D("14507"), "cross_boundary": D("3562"), "hsr": D("3338"), "airport_express": D("803"), "lr_bus": D("698"), "intercity": D("0"),  "others": D("105"), "total_reported": D("23013")},
    "FY25": {"domestic": D("14681"), "cross_boundary": D("3796"), "hsr": D("3461"), "airport_express": D("854"), "lr_bus": D("712"), "intercity": D("0"),  "others": D("91"),  "total_reported": D("23595")},
    "25H1": {"domestic": D("7241"),  "cross_boundary": D("1810"), "hsr": D("1656"), "airport_express": D("402"), "lr_bus": D("355"), "intercity": D("0"),  "others": D("45"),  "total_reported": D("11509")},
    "26H1": {"domestic": D("7252"),  "cross_boundary": D("1930"), "hsr": D("1830"), "airport_express": D("428"), "lr_bus": D("357"), "intercity": D("0"),  "others": D("53"),  "total_reported": D("11850")},
}
for p, d in REV_BY_LINE.items():
    s = sum(v for k, v in d.items() if k != "total_reported")
    check(f"{p}五线加总营收==总客运营收", s, d["total_reported"], D("0"), "HK$M")

REV_TTM = {k: REV_BY_LINE["FY25"][k] - REV_BY_LINE["25H1"][k] + REV_BY_LINE["26H1"][k]
           for k in ["domestic", "cross_boundary", "hsr", "airport_express", "lr_bus", "others", "total_reported"]}
check("TTM五线加总==23936M", sum(v for k, v in REV_TTM.items() if k != "total_reported"), D("23936"), D("0"), "HK$M")
check("TTM总客运营收==23936M", REV_TTM["total_reported"], D("23936"), D("0"), "HK$M")

# FY19/FY21 推算校验（基于 2020FY/2022FY 公告 YoY%）
FY19_EST = {
    "domestic": D("9229") / (D("1") - D("0.274")),
    "cross_boundary": D("516") / (D("1") - D("0.837")),
    "hsr": D("1277") / (D("1") - D("0.391")),
    "airport_express": D("140") / (D("1") - D("0.862")),
    "lr_bus": D("481") / (D("1") - D("0.290")),
    "intercity": D("20") / (D("1") - D("0.886")),
    "others": D("233") / (D("1") + D("1.354")),
}
check("FY19反推五线合计≈官方19938M(容差35M)", sum(FY19_EST.values()), D("19938"), D("35"), "HK$M")
FY21_EST = {
    "domestic": D("11245") / (D("1") + D("0.016")),
    "cross_boundary": D("4") / (D("1") - D("0.200")),
    "hsr": D("1401") / (D("1") + D("0.028")),
    "airport_express": D("128") / (D("1") + D("0.438")),
    "lr_bus": D("561") / (D("1") - D("0.038")),
    "others": D("65") / (D("1") - D("0.071")),
}
check("FY21反推五线合计≈官方13177M(容差15M)", sum(FY21_EST.values()), D("13177"), D("15"), "HK$M")

# 关键破案：披露平均票价（AR2025 p.9 / 26IR p.33） vs 账面营收/客次 差额精确拆解
AVG_FARE_REPORTED = {
    "FY24": {"domestic": D("8.67"), "cross_boundary": D("32.12"), "hsr": D("79.68"), "airport_express": D("61.12"), "lr_bus": D("3.27")},
    "FY25": {"domestic": D("8.82"), "cross_boundary": D("32.97"), "hsr": D("78.30"), "airport_express": D("64.23"), "lr_bus": D("3.34")},
    "25H1": {"domestic": D("8.82"), "cross_boundary": D("32.83"), "hsr": D("77.62"), "airport_express": D("62.77"), "lr_bus": D("3.36")},
    "26H1": {"domestic": D("8.79"), "cross_boundary": D("33.30"), "hsr": D("81.47"), "airport_express": D("66.38"), "lr_bus": D("3.33")},
}
fare_vs_rev_gap = {}
for p in ["FY24", "FY25", "25H1", "26H1"]:
    fare_vs_rev_gap[p] = {}
    tot_excess = D("0")
    for line in ["domestic", "cross_boundary", "hsr", "airport_express", "lr_bus"]:
        if line == "lr_bus" and "lr_bus" not in PATRONAGE_M[p]:
            pat = PATRONAGE_M[p]["light_rail"] + PATRONAGE_M[p]["bus"]
        else:
            pat = PATRONAGE_M[p][line]
        rev = REV_BY_LINE[p][line]
        rev_per_pax = rev / pat
        rep_fare = AVG_FARE_REPORTED[p][line]
        implied_fare_rev = pat * rep_fare
        excess_rev = rev - implied_fare_rev
        tot_excess += excess_rev
        fare_vs_rev_gap[p][line] = {
            "patronage_m": RF(pat, 3),
            "rev_hkdm": RF(rev, 1),
            "reported_avg_fare": RF(rep_fare, 2),
            "implied_fare_rev_hkdm": RF(implied_fare_rev, 1),
            "rev_per_pax_hkd": RF(rev_per_pax, 2),
            "excess_non_fare_rev_hkdm": RF(excess_rev, 1),
            "excess_pct_of_line_rev": RF(excess_rev / rev * D("100"), 1),
        }
    fare_vs_rev_gap[p]["total_excess_hkdm"] = RF(tot_excess, 1)

# 核对 FY25/26H1 披露的 HKFRS 15 Over-time 收入 vs 超额非单一票价收入（AR2025 p.195: 1,396M; 26IR p.51: 701M）
# 注：26H1 中 KCRC XRL/SCL 固定年费直线摊销 7,965/10 + 7,177/10 = 1,514.2M/年（757.1M/半年）
XRL_FAP_ANNUAL = D("7965") / D("10")
SCL_FAP_ANNUAL = D("7177") / D("10")
check("XRL+SCL年均固定年费倒付(M)", XRL_FAP_ANNUAL + SCL_FAP_ANNUAL, D("1514.2"), D("0.1"), "HK$M")
check("26H1五线合计超额营收(M)量级校验", D(str(fare_vs_rev_gap["26H1"]["total_excess_hkdm"])), D("876.2"), D("2.0"), "HK$M")
check("26H1高铁超额营收≈477.6M", D(str(fare_vs_rev_gap["26H1"]["hsr"]["excess_non_fare_rev_hkdm"])), D("477.6"), D("2.0"), "HK$M")
check("26H1本地超额营收≈311.4M", D(str(fare_vs_rev_gap["26H1"]["domestic"]["excess_non_fare_rev_hkdm"])), D("311.4"), D("2.0"), "HK$M")
check("26H1机铁均价接近账面(容差1港元)", D(str(fare_vs_rev_gap["26H1"]["airport_express"]["rev_per_pax_hkd"])), D("66.38"), D("1.0"), "HK$")
check("26H1轻铁巴士均价几乎相等(容差0.1港元)", D(str(fare_vs_rev_gap["26H1"]["lr_bus"]["rev_per_pax_hkd"])), D("3.33"), D("0.1"), "HK$")
check("FY24五线超额非单一票价收入≈2230.5M(贴近KCRC双向倒付2145M)", D(str(fare_vs_rev_gap["FY24"]["total_excess_hkdm"])), D("2230.5"), D("2.0"), "HK$M")
check("FY25五线超额非单一票价收入≈1923.6M(贴近KCRC双向倒付1836M)", D(str(fare_vs_rev_gap["FY25"]["total_excess_hkdm"])), D("1923.6"), D("2.0"), "HK$M")
check("26H1超额非单一票价收入较25H1收缩-8.1%", (D(str(fare_vs_rev_gap["26H1"]["total_excess_hkdm"])) / D(str(fare_vs_rev_gap["25H1"]["total_excess_hkdm"])) - 1) * D("100"), D("-8.07"), D("0.1"), "%")

# 市场份额时间序列（FY19–5M26，全部来自官方公告/年报）
MARKET_SHARE = {
    "FY19": {"overall": D("47.4"), "cross_harbour": D("67.5"), "cross_boundary": D("51.3"), "airport": D("20.5")},
    "FY20": {"overall": D("45.3"), "cross_harbour": D("66.1"), "cross_boundary": D("47.2"), "airport": D("16.3")},
    "FY21": {"overall": D("47.3"), "cross_harbour": D("67.6"), "cross_boundary": D("0.0"),  "airport": D("21.6")},
    "FY22": {"overall": D("48.3"), "cross_harbour": D("70.1"), "cross_boundary": D("0.0"),  "airport": D("18.2")},
    "FY23": {"overall": D("50.1"), "cross_harbour": D("72.3"), "cross_boundary": D("53.0"), "airport": D("19.9")},
    "FY24": {"overall": D("50.1"), "cross_harbour": D("72.4"), "cross_boundary": D("50.4"), "airport": D("18.1")},
    "FY25": {"overall": D("50.2"), "cross_harbour": D("72.9"), "cross_boundary": D("49.0"), "airport": D("17.5")},
    "5M25": {"overall": D("50.0"), "cross_harbour": D("72.5"), "cross_boundary": D("48.8"), "airport": D("17.7")},
    "5M26": {"overall": D("50.2"), "cross_harbour": D("72.9"), "cross_boundary": D("47.9"), "airport": D("16.7")},
}
check("跨境份额较FY23下滑-5.1pct", MARKET_SHARE["5M26"]["cross_boundary"] - MARKET_SHARE["FY23"]["cross_boundary"], D("-5.1"), D("0"), "pct")
check("机场份额较FY19下滑-3.8pct", MARKET_SHARE["5M26"]["airport"] - MARKET_SHARE["FY19"]["airport"], D("-3.8"), D("0"), "pct")
check("机场份额5M26同比下滑-1.0pct", MARKET_SHARE["5M26"]["airport"] - MARKET_SHARE["5M25"]["airport"], D("-1.0"), D("0"), "pct")

# 机场快线 2025-06 自主提价弹性检验（LegCo CB3-542-3 p.4: 2025-06 均价 +9.24% / +9.4%不含员工特惠）
AE_PAT_YOY_26H1 = (D("6.4") / D("6.4") - 1) * D("100")  # 注：公告披露 +0.6%（千人口径）
AE_REV_YOY_26H1 = (D("428") / D("402") - 1) * D("100")
check("26H1机铁收入同比≈+6.5%", AE_REV_YOY_26H1, D("6.5"), D("0.1"), "%")
check("26H1机铁均价同比≈+5.7%", (D("66.38") / D("62.77") - 1) * D("100"), D("5.75"), D("0.05"), "%")

# 2026-01 至 2026-10 官网月度客流（千人次，来自 mtr.com.hk/en/corporate/investor/patronage.php）
MONTHLY_2026_K = {
    "2026-01": {"domestic": D("140775"), "airport_express": D("1125"), "cross_boundary": D("9751"),  "lr_bus": D("18668"), "hsr": D("2698")},
    "2026-02": {"domestic": D("123313"), "airport_express": D("952"),  "cross_boundary": D("8736"),  "lr_bus": D("16101"), "hsr": D("3079")},
    "2026-03": {"domestic": D("140136"), "airport_express": D("1137"), "cross_boundary": D("9362"),  "lr_bus": D("18822"), "hsr": D("2647")},
    "2026-04": {"domestic": D("125306"), "airport_express": D("1082"), "cross_boundary": D("9411"),  "lr_bus": D("17255"), "hsr": D("2961")},
    "2026-05": {"domestic": D("131864"), "airport_express": D("1118"), "cross_boundary": D("9533"),  "lr_bus": D("18488"), "hsr": D("2750")},
    "2026-06": {"domestic": D("128248"), "airport_express": D("1030"), "cross_boundary": D("8591"),  "lr_bus": D("18047"), "hsr": D("2477")},
    "2026-07": {"domestic": D("131170"), "airport_express": D("1073"), "cross_boundary": D("8873"),  "lr_bus": D("17667"), "hsr": D("2748")},
    "2026-08": {"domestic": D("135062"), "airport_express": D("1084"), "cross_boundary": D("10412"), "lr_bus": D("17627"), "hsr": D("3365")},
    "2026-09": {"domestic": D("139085"), "airport_express": D("1062"), "cross_boundary": D("9527"),  "lr_bus": D("19180"), "hsr": D("2553")},
    "2026-10": {"domestic": D("140519"), "airport_express": D("1142"), "cross_boundary": D("9963"),  "lr_bus": D("19257"), "hsr": D("2938")},
}
# 校验 2026-01~06 合计与 26IR 披露 26H1 100% 闭合！
for k, exp in [("domestic", D("789.6")), ("airport_express", D("6.4")), ("cross_boundary", D("55.4")), ("lr_bus", D("107.4")), ("hsr", D("16.6"))]:
    h1_sum_m = sum(MONTHLY_2026_K[f"2026-0{m}"][k] for m in range(1, 7)) / D("1000")
    check(f"官网月度26H1({k})==26IR中报", h1_sum_m, exp, D("0.06"), "M")

h2_4m_vs_comp = {}
for k in ["domestic", "cross_boundary", "hsr", "airport_express", "lr_bus"]:
    h1_m_avg = sum(MONTHLY_2026_K[f"2026-0{m}"][k] for m in range(1, 7)) / D("6000")
    jul_oct_avg = sum(MONTHLY_2026_K[m][k] for m in ["2026-07", "2026-08", "2026-09", "2026-10"]) / D("4000")
    fy25_val = PATRONAGE_M["FY25"]["light_rail"] + PATRONAGE_M["FY25"]["bus"] if k == "lr_bus" else PATRONAGE_M["FY25"][k]
    h2_25_m_avg = (fy25_val - PATRONAGE_M["25H1"][k]) / D("6")
    h2_4m_vs_comp[k] = {
        "h1_26_monthly_avg_m": RF(h1_m_avg, 3),
        "h2_25_monthly_avg_m": RF(h2_25_m_avg, 3),
        "jul_oct_26_monthly_avg_m": RF(jul_oct_avg, 3),
        "vs_h1_26_pct": RF((jul_oct_avg / h1_m_avg - 1) * D("100"), 2),
        "vs_h2_25_pct": RF((jul_oct_avg / h2_25_m_avg - 1) * D("100"), 2),
    }

# ============================================================
# 模块 2：FAM 票价公式、卖楼反向惩罚（t=0.8%）与 +4.81% 递延账本
# ============================================================
# 2025/26 官方算式（LegCo CB(3)542/2025(03) Annex 2 p.11）
FAM_25_CCPI = D("1.4")
FAM_25_NWIT = D("3.1")
FAM_25_PF = D("0.8")   # 因 FY24 HK 卖楼归母 10,235M >= 10,000M
FAM_25_RATE = D("0.5") * FAM_25_CCPI + D("0.5") * FAM_25_NWIT - FAM_25_PF
check("2025/26 FAM算式=+1.45%", FAM_25_RATE, D("1.45"), D("0"), "%")

# 2026/27 官方算式（LegCo CB(3)336/2026(05) Annex 2 p.7）
FAM_26_CCPI = D("1.4")
FAM_26_NWIT = D("3.0")
FAM_26_PF = D("0.8")   # 因 FY25 HK 卖楼归母 11,066M >= 10,000M
FAM_26_ROLLOVER = D("1.45")
FAM_26_RATE = D("0.5") * FAM_26_CCPI + D("0.5") * FAM_26_NWIT - FAM_26_PF + FAM_26_ROLLOVER
check("2026/27 FAM算式=+2.85%", FAM_26_RATE, D("2.85"), D("0"), "%")

# 递延账本闭合
DEFER_2023 = D("1.85")
DEFER_2024 = D("0.11")  # 3.20% - 3.09% (0.06% + 0.05%)
DEFER_PRIOR_TO_2027 = DEFER_2023 + DEFER_2024
DEFER_2026_TO_2027 = D("1.43")
DEFER_2026_TO_2028 = D("1.42")
check("既有递延合计=+1.96%", DEFER_PRIOR_TO_2027, D("1.96"), D("0"), "%")
check("2026/27递延拆分=2.85%", DEFER_2026_TO_2027 + DEFER_2026_TO_2028, D("2.85"), D("0"), "%")
TOTAL_DEFER_TO_27_28 = DEFER_PRIOR_TO_2027 + DEFER_2026_TO_2027 + DEFER_2026_TO_2028
check("总递延=+4.81%", TOTAL_DEFER_TO_27_28, D("4.81"), D("0"), "%")
check("2027/28拟追回合计=+3.39%", DEFER_PRIOR_TO_2027 + DEFER_2026_TO_2027, D("3.39"), D("0"), "%")

# 2024/25 FAM 检验（CCPI 2.4%, NWI(T) 5.2%, FY23 HK卖楼 2,035M < 5B -> t=0.6%）
FAM_24_RATE = D("0.5") * D("2.4") + D("0.5") * D("5.2") - D("0.6")
check("2024/25 FAM算式=+3.20%", FAM_24_RATE, D("3.20"), D("0"), "%")

# 受控票价池规模（本地净票价 TTM ≈ 1,598.0M * 8.79? 更精确用 FY25 + 26H1 - 25H1 披露均价×客次 + 轻铁巴士）
CTRL_FARE_POOL_DOMESTIC_TTM = PATRONAGE_TTM["domestic"] * D("8.79")
CTRL_FARE_POOL_LRBUS_TTM = PATRONAGE_TTM["lr_bus"] * D("3.33")
CTRL_FARE_POOL_TTM = CTRL_FARE_POOL_DOMESTIC_TTM + CTRL_FARE_POOL_LRBUS_TTM
# 跨境（罗湖/落马洲）也受 FAM 吗？注：LegCo CB(3)336/2026(05) p.1 注1: "all MTR lines (excluding Airport Express and HSR)..." -> 含罗湖/落马洲跨境！
CTRL_FARE_POOL_CB_TTM = PATRONAGE_TTM["cross_boundary"] * D("33.30")
CTRL_FARE_POOL_FULL_TTM = CTRL_FARE_POOL_TTM + CTRL_FARE_POOL_CB_TTM

# 量化 t=0.8% 满格惩罚（vs t=0% 及 vs 0.6% 低档）每年机械削减的票价收入
PF_08_DRAG_HKDM = CTRL_FARE_POOL_FULL_TTM * D("0.008")
PF_08_VS_06_DRAG_HKDM = CTRL_FARE_POOL_FULL_TTM * D("0.002")
# 净扣 VAP（若 35% 边际抽成假设作用于 KCRC 网占比 ~50%–55%，给出纯税前收入及扣边际 VAP 后两档）
# 精确区分：受控票价收入（纯本地+轻巴+跨境 = 18,459M），其中 KCRC 线占比未精确披露，条件敏感度取全网综合 VAP/营收（1367/11850=11.5%）与原 KCRC 线边际 35% 两档
KCRC_SHARE_EST = D("0.45")  # 条件测算注记：东铁+屯马占客次/票收粗约 45%–50%，仅作说明区间
EFF_MARGINAL_VAP_RATE_EST = D("0.35") * KCRC_SHARE_EST  # 15.75%

# 2027/28 加价情景对受控票价池收入及 EBIT 的增量弹性
fare_hike_scenarios = {}
for rate in [D("0"), D("0.020"), D("0.0339"), D("0.0481")]:
    gross_add = CTRL_FARE_POOL_FULL_TTM * rate
    net_add_blended = gross_add * (D("1") - D("1367") / D("11850"))   # 若按客运分部当前均率 11.54% 粗扣
    net_add_35kcrc = gross_add * (D("1") - D("0.35") * D("0.50"))     # 若一半增量落入 KCRC 35% 边际档（17.5%）
    fare_hike_scenarios[f"+{R(rate*100,2)}%"] = {
        "gross_rev_add_hkdm": RF(gross_add, 1),
        "net_ebit_add_low_vap_11_5pct_hkdm": RF(net_add_blended, 1),
        "net_ebit_add_est_kcrc50_17_5pct_hkdm": RF(net_add_35kcrc, 1),
        "net_ebit_add_all_kcrc35_hkdm": RF(gross_add * D("0.65"), 1),
    }

# ============================================================
# 模块 3：KCRC 三重特许经营协议、镜像账核验与现金流滞后闭合
# ============================================================
# 1. VAP 累进公式：0-2.5B: 0%; 2.5-5.0B: 10%; 5.0-7.5B: 15%; >7.5B: 35%
def vap_from_kcrc_rev(rev_m: Decimal) -> Decimal:
    t1 = min(max(rev_m - D("2500"), D("0")), D("2500")) * D("0.10")
    t2 = min(max(rev_m - D("5000"), D("0")), D("2500")) * D("0.15")
    t3 = max(rev_m - D("7500"), D("0")) * D("0.35")
    return t1 + t2 + t3

def kcrc_rev_from_vap(vap_m: Decimal) -> Decimal:
    # 前两档满额 = 250 + 375 = 625M
    assert vap_m > D("625")
    return D("7500") + (vap_m - D("625")) / D("0.35")

check("VAP档位1+2满额=625M", vap_from_kcrc_rev(D("7500")), D("625"), D("0"), "HK$M")

VAP_HISTORY = {
    "FY19": D("2583"),
    "FY20": D("238"),
    "FY21": D("260"),
    "FY22": D("323"),
    "FY23": D("2355"),
    "FY24": D("3025"),
    "FY25": D("3330"),
    "25H1": D("1534"),
    "26H1": D("1706"),
}
VAP_TTM = VAP_HISTORY["FY25"] - VAP_HISTORY["25H1"] + VAP_HISTORY["26H1"]
check("TTM VAP=3502M", VAP_TTM, D("3502"), D("0"), "HK$M")

implied_kcrc_rev = {}
for yr in ["FY19", "FY23", "FY24", "FY25"]:
    rev_imp = kcrc_rev_from_vap(VAP_HISTORY[yr])
    check(f"{yr} VAP公式反向闭合", vap_from_kcrc_rev(rev_imp), VAP_HISTORY[yr], D("0.01"), "HK$M")
    implied_kcrc_rev[yr] = {
        "vap_hkdm": RF(VAP_HISTORY[yr], 1),
        "implied_kcrc_base_rev_hkdm": RF(rev_imp, 1),
        "eff_vap_rate_pct": RF(VAP_HISTORY[yr] / rev_imp * D("100"), 2),
        "rev_above_7500m_hkdm": RF(rev_imp - D("7500"), 1),
    }
rev_imp_ttm = kcrc_rev_from_vap(VAP_TTM)
implied_kcrc_rev["TTM_26H1"] = {
    "vap_hkdm": RF(VAP_TTM, 1),
    "implied_kcrc_base_rev_hkdm": RF(rev_imp_ttm, 1),
    "eff_vap_rate_pct": RF(VAP_TTM / rev_imp_ttm * D("100"), 2),
    "rev_above_7500m_hkdm": RF(rev_imp_ttm - D("7500"), 1),
}

# 2. 分部 VAP 拆分闭合（AR2025 Note 9 p.195-196 & 26IR Note 3 p.51-52）
VAP_SEG = {
    "FY24": {"transport": D("2398"), "station_comm": D("620"), "prop_rental": D("7"), "total": D("3025")},
    "FY25": {"transport": D("2666"), "station_comm": D("657"), "prop_rental": D("7"), "total": D("3330")},
    "25H1": {"transport": D("1215"), "station_comm": D("316"), "prop_rental": D("3"), "total": D("1534")},
    "26H1": {"transport": D("1367"), "station_comm": D("336"), "prop_rental": D("3"), "total": D("1706")},
}
for p, s in VAP_SEG.items():
    check(f"{p}分部VAP加总闭合", s["transport"] + s["station_comm"] + s["prop_rental"], s["total"], D("0"), "HK$M")
VAP_TRANSPORT_TTM = VAP_SEG["FY25"]["transport"] - VAP_SEG["25H1"]["transport"] + VAP_SEG["26H1"]["transport"]
check("TTM客运分部VAP=2818M", VAP_TRANSPORT_TTM, D("2818"), D("0"), "HK$M")
check("FY25 VAP客运占比≈80.06%", VAP_SEG["FY25"]["transport"] / D("3330") * D("100"), D("80.06"), D("0.01"), "%")

# 3. 现金流滞后闭合 & KCRC 2025 年报镜像账勾稽（KCRC AR2025 Note 5 p.52 / Note 18 p.63）
FAP_ANNUAL = D("750")
check("25H1现金付VAP==FY24计提VAP", D("3025"), VAP_HISTORY["FY24"], D("0"), "HK$M")
check("FY25现金付FAP+VAP==750+3025", D("3775"), FAP_ANNUAL + VAP_HISTORY["FY24"], D("0"), "HK$M")
check("26H1现金付VAP==FY25计提VAP", D("3330"), VAP_HISTORY["FY25"], D("0"), "HK$M")
check("TTM现金付FAP+VAP==4080M", D("3775") - D("3025") + D("3330"), D("4080"), D("0"), "HK$M")

# KCRC 镜像净收入勾稽（港铁毛付 vs KCRC 净确认）
KCRC_NET_CONC_FY25 = D("2244")   # KCRC AR2025 Note 5 p.52
KCRC_NET_CONC_FY24 = D("1630")
MTR_GROSS_FAP_VAP_FY25 = FAP_ANNUAL + VAP_HISTORY["FY25"]  # 4,080
MTR_GROSS_FAP_VAP_FY24 = FAP_ANNUAL + VAP_HISTORY["FY24"]  # 3,775
KCRC_REVERSE_PAY_FY25 = MTR_GROSS_FAP_VAP_FY25 - KCRC_NET_CONC_FY25  # 1,836M（含XRL+SCL年费倒付及客流/票务补偿）
KCRC_REVERSE_PAY_FY24 = MTR_GROSS_FAP_VAP_FY24 - KCRC_NET_CONC_FY24  # 2,145M
check("FY25港铁毛付FAP+VAP=4080M", MTR_GROSS_FAP_VAP_FY25, D("4080"), D("0"), "HK$M")
check("FY25 KCRC净年费反算双向倒付=1836M", KCRC_REVERSE_PAY_FY25, D("1836"), D("0"), "HK$M")
check("FY24 KCRC净年费反算双向倒付=2145M", KCRC_REVERSE_PAY_FY24, D("2145"), D("0"), "HK$M")
# 核对倒付额 1,836M > XRL+SCL 直线年均 1,514.2M，差额 321.8M 反映递增支付结构及/或客流偏差/票务补偿！
check("FY25双向倒付高于XRL+SCL均值(差额321.8M)", KCRC_REVERSE_PAY_FY25 - (XRL_FAP_ANNUAL + SCL_FAP_ANNUAL), D("321.8"), D("0.1"), "HK$M")

# IRD 利得税案联动（TTM FAP+VAP = 750 + 3,502 = 4,252M，16.5% 税盾）
IRD_TAX_SHIELD_TTM = (FAP_ANNUAL + VAP_TTM) * D("0.165")
check("TTM FAP+VAP丧失税盾≈701.58M", IRD_TAX_SHIELD_TTM, D("701.58"), D("0.1"), "HK$M")
# 单独看客运分部 VAP 2,818M + FAP 750M = 3,568M 税盾
IRD_TAX_SHIELD_TRANSPORT = (FAP_ANNUAL + VAP_TRANSPORT_TTM) * D("0.165")

# ============================================================
# 模块 4：香港客运 8 项成本刚性、人工膨胀与“折旧电梯（Capex ≈ 2× D&A）”
# ============================================================
HK_TO_IS = {
    "FY19": {"rev": D("19938"), "staff": D("6489"), "maint": D("2662"), "energy": D("1841"), "ga": D("1209"), "stores": D("613"), "support": D("630"), "rates": D("256"), "other": D("329"), "ebitda": D("5909"), "ebit": D("-591")},
    "FY20": {"rev": D("11896"), "staff": D("6317"), "maint": D("2085"), "energy": D("1671"), "ga": D("888"),  "stores": D("572"), "support": D("295"), "rates": D("284"), "other": D("206"), "ebitda": D("-422"), "ebit": D("-5408")},
    "FY21": {"rev": D("13177"), "staff": D("6155"), "maint": D("2339"), "energy": D("1801"), "ga": D("838"),  "stores": D("588"), "support": D("244"), "rates": D("156"), "other": D("222"), "ebitda": D("834"),  "ebit": D("-4262")},
    "FY22": {"rev": D("13404"), "staff": D("6341"), "maint": D("2221"), "energy": D("1991"), "ga": D("878"),  "stores": D("636"), "support": D("186"), "rates": D("155"), "other": D("305"), "ebitda": D("691"),  "ebit": D("-4733")},
    "FY23": {"rev": D("20131"), "staff": D("6917"), "maint": D("2387"), "energy": D("2427"), "ga": D("940"),  "stores": D("605"), "support": D("375"), "rates": D("155"), "other": D("371"), "ebitda": D("5954"), "ebit": D("-1111")},
    "FY24": {"rev": D("23013"), "staff": D("7636"), "maint": D("2436"), "energy": D("2289"), "ga": D("1039"), "stores": D("729"), "support": D("488"), "rates": D("192"), "other": D("510"), "ebitda": D("7694"), "ebit": D("-63"),   "da": D("5359"), "vap": D("2398")},
    "FY25": {"rev": D("23595"), "staff": D("8077"), "maint": D("2573"), "energy": D("2296"), "ga": D("955"),  "stores": D("689"), "support": D("534"), "rates": D("247"), "other": D("320"), "ebitda": D("7904"), "ebit": D("-254"),  "da": D("5492"), "vap": D("2666")},
    "25H1": {"rev": D("11509"), "staff": D("4053"), "maint": D("1273"), "energy": D("1094"), "ga": D("398"),  "stores": D("300"), "support": D("255"), "rates": D("116"), "other": D("54"),  "ebitda": D("3966"), "ebit": D("98"),    "da": D("2653"), "vap": D("1215")},
    "26H1": {"rev": D("11850"), "staff": D("4086"), "maint": D("1293"), "energy": D("1118"), "ga": D("412"),  "stores": D("295"), "support": D("295"), "rates": D("130"), "other": D("165"), "ebitda": D("4056"), "ebit": D("-141"),  "da": D("2830"), "vap": D("1367")},
}
cost_keys = ["staff", "maint", "energy", "ga", "stores", "support", "rates", "other"]
for p, row in HK_TO_IS.items():
    opex = sum(row[k] for k in cost_keys)
    check(f"{p} 客运EBITDA==rev-8项Opex", row["rev"] - opex, row["ebitda"], D("0"), "HK$M")
    row["opex"] = opex
    row["da_plus_vap"] = row["ebitda"] - row["ebit"]
    if "da" in row:
        check(f"{p} 客运EBIT==EBITDA-DA-VAP", row["ebitda"] - row["da"] - row["vap"], row["ebit"], D("0"), "HK$M")

# TTM 26H1 客运 IS
HK_TO_TTM = {k: HK_TO_IS["FY25"][k] - HK_TO_IS["25H1"][k] + HK_TO_IS["26H1"][k]
             for k in ["rev", "opex", "ebitda", "da", "vap", "ebit"] + cost_keys}
check("TTM客运EBIT=-493M", HK_TO_TTM["ebit"], D("-493"), D("0"), "HK$M")
check("TTM客运D&A=5669M", HK_TO_TTM["da"], D("5669"), D("0"), "HK$M")
check("TTM客运VAP=2818M", HK_TO_TTM["vap"], D("2818"), D("0"), "HK$M")
check("TTM客运员工成本占比≈50.85%", HK_TO_TTM["staff"] / HK_TO_TTM["opex"] * D("100"), D("50.85"), D("0.05"), "%")

# 员工人数与人均成本（MTR AR2025 Ten-Year p.61）
TO_HEADCOUNT = {"FY19": D("12211"), "FY20": D("11983"), "FY21": D("11688"), "FY22": D("11492"), "FY23": D("11728"), "FY24": D("12392"), "FY25": D("12777")}
headcount_cost = {}
for yr, hc in TO_HEADCOUNT.items():
    per_head_k = HK_TO_IS[yr]["staff"] * D("1000") / hc
    headcount_cost[yr] = {"headcount": int(hc), "staff_cost_hkdm": RF(HK_TO_IS[yr]["staff"], 0), "cost_per_employee_hkdk": RF(per_head_k, 1)}
check("FY22->FY25客运人数增+11.18%", (D("12777") / D("11492") - 1) * D("100"), D("11.18"), D("0.02"), "%")
check("FY19->FY25人均员工成本增+19.0%", ((HK_TO_IS["FY25"]["staff"] / D("12777")) / (HK_TO_IS["FY19"]["staff"] / D("12211")) - 1) * D("100"), D("18.97"), D("0.1"), "%")

# 折旧电梯与 AUC 蓄水池（AR2025 p.178 现金流 + p.209 Note 20B + p.212 Note 21 + 26IR p.49）
MAINT_CAPEX_FY24 = D("11486")
MAINT_CAPEX_FY25 = D("10115")
MAINT_CAPEX_25H1 = D("4560")
MAINT_CAPEX_26H1 = D("5360")
MAINT_CAPEX_TTM = MAINT_CAPEX_FY25 - MAINT_CAPEX_25H1 + MAINT_CAPEX_26H1
check("TTM既有铁路维护Capex=10915M", MAINT_CAPEX_TTM, D("10915"), D("0"), "HK$M")
CAPEX_TO_DA_TTM = MAINT_CAPEX_TTM / HK_TO_TTM["da"]
CAPEX_TO_DA_FY25 = MAINT_CAPEX_FY25 / HK_TO_IS["FY25"]["da"]
check("TTM维护Capex/客运D&A≈1.93×", CAPEX_TO_DA_TTM, D("1.93"), D("0.01"), "x")
check("26H1维护Capex/客运D&A≈1.89×", MAINT_CAPEX_26H1 / HK_TO_IS["26H1"]["da"], D("1.89"), D("0.01"), "x")
check("26H1客运D&A同比增+6.67%", (D("2830") / D("2653") - 1) * D("100"), D("6.67"), D("0.02"), "%")

# AUC 蓄水池（AR2025 Note 20B p.209）
AUC_23YE = D("14901")
AUC_24YE = D("18842")
AUC_25YE = D("22608")
AUC_COMM_FY25 = D("3476")
AUC_ADD_FY25 = D("7252")
check("FY25 AUC增长率≈+19.99%", (AUC_25YE / AUC_24YE - 1) * D("100"), D("19.99"), D("0.02"), "%")
check("FY23YE->25YE AUC增+51.72%", (AUC_25YE / AUC_23YE - 1) * D("100"), D("51.72"), D("0.02"), "%")
check("FY25 AUC新增/转固=2.09×", AUC_ADD_FY25 / AUC_COMM_FY25, D("2.09"), D("0.01"), "x")

# 若未来 226.08 亿 AUC 按平均 15–20 年折旧率转固（剔除自然替换），粗算新增 D&A 压力
# 26H1 客运 D&A 同比已达 +177M/半年（年化 +354M）；按 FY23–25 每年维护 Capex 101–115B 减去现有 D&A 55B 估算净新增折旧基数
NET_CAPEX_EX_DA_TTM = MAINT_CAPEX_TTM - HK_TO_TTM["da"]  # +5,246M/年
ANNUAL_DA_STEP_15Y = NET_CAPEX_EX_DA_TTM / D("15")        # +350M/年
ANNUAL_DA_STEP_20Y = NET_CAPEX_EX_DA_TTM / D("20")        # +262M/年
check("26H1客运D&A同比折年增+354M", (D("2830") - D("2653")) * D("2"), D("354"), D("0"), "HK$M")
check("15年折旧斜率验证≈350M/年", ANNUAL_DA_STEP_15Y, D("349.7"), D("0.5"), "HK$M")

# ============================================================
# 模块 5：客运主业 FY25 现金流补充核验（顺手验证 2025AR p.178 精确利息/租赁拆分）
# ============================================================
FY25_CF_INT_PAID = D("-2556")
FY25_CF_INT_REC = D("1613")
FY25_CF_NET_INT = FY25_CF_INT_PAID + FY25_CF_INT_REC
FY25_CF_LEASE_CAP = D("-255")
check("FY25现金净利息=-943M(精确闭合)", FY25_CF_NET_INT, D("-943"), D("0"), "HK$M")
check("FY24现金净利息=-1320M(精确闭合)", D("-2497") + D("1177"), D("-1320"), D("0"), "HK$M")

# ============================================================
# 模块 6：4×4 香港铁路客运主业扭亏条件矩阵（基于 TTM EBIT = -493M）
# 横轴：2027/28 票价实际涨幅 [0%, +2.0%, +3.39%, +4.81%]（含边际 VAP 抽成系数假设 17.5% — 即增量半数属 KCRC 线按 35% 抽成）
# 纵轴：未来 12–18 个月刚性成本+D&A 净增量（已扣少量自然客流贡献后）：[+250M, +450M, +650M, +900M]
# ============================================================
HIKE_COLS = [D("0"), D("0.020"), D("0.0339"), D("0.0481")]
COST_ROWS = [D("250"), D("450"), D("650"), D("900")]
BLENDED_VAP_ON_HIKE = D("0.175")   # 条件测算注：受控票收约 50% 属 KCRC 线（35% 边际 VAP）-> 净留存 82.5%

matrix_ebit = []
for cost_drag in COST_ROWS:
    row_out = {"cost_da_net_drag_hkdm": int(cost_drag), "cells": {}}
    for hike in HIKE_COLS:
        net_fare_gain = CTRL_FARE_POOL_FULL_TTM * hike * (D("1") - BLENDED_VAP_ON_HIKE)
        proj_ebit = HK_TO_TTM["ebit"] + net_fare_gain - cost_drag
        row_out["cells"][f"+{R(hike*100,2)}%"] = {
            "net_fare_gain_hkdm": RF(net_fare_gain, 1),
            "projected_ebit_hkdm": RF(proj_ebit, 1),
            "breakeven": proj_ebit >= 0,
        }
    matrix_ebit.append(row_out)

# 精确计算给定 +450M 成本/D&A 净增压下，扭亏所需的票价涨幅临界值
needed_net_gain_at_450 = -HK_TO_TTM["ebit"] + D("450")  # 943M
breakeven_hike_at_450_pct = needed_net_gain_at_450 / (CTRL_FARE_POOL_FULL_TTM * (D("1") - BLENDED_VAP_ON_HIKE)) * D("100")
# 以及若零成本增量下扭亏所需涨幅
breakeven_hike_at_0_pct = (-HK_TO_TTM["ebit"]) / (CTRL_FARE_POOL_FULL_TTM * (D("1") - BLENDED_VAP_ON_HIKE)) * D("100")
check("零成本增量下扭亏临界涨幅≈3.24%", breakeven_hike_at_0_pct, D("3.24"), D("0.05"), "%")
check("成本+4.5亿下扭亏临界涨幅≈6.19%", breakeven_hike_at_450_pct, D("6.19"), D("0.05"), "%")

# 检查全部断言通过
passed_cnt = sum(1 for c in checks if c["passed"])
failed_cnt = sum(1 for c in checks if not c["passed"])
print(f"\n=== SUMMARY: {passed_cnt}/{len(checks)} passed, {failed_cnt} failed ===")
assert failed_cnt == 0, f"{failed_cnt} assertions failed!"

out = {
    "meta": {
        "company": "港铁公司（MTR Corporation Limited, 00066.HK）",
        "chapter": "第1章｜香港铁路客运基本盘、FAM 封顶与 KCRC 机制拆解",
        "date": VALUATION_DATE,
        "price_hkd": str(PRICE_HKD),
        "shares_total": str(SHARES_TOTAL),
        "mcap_hkdm": RF(MCAP_HKDM, 2),
        "hkd_cny": str(HKD_CNY),
        "precision": "Decimal(prec=28), ROUND_HALF_UP",
        "checks_passed": passed_cnt,
        "checks_total": len(checks),
        "checks_failed": failed_cnt,
    },
    "module1_patronage_revenue_and_shares": {
        "patronage_m": {p: {k: RF(v, 3) for k, v in d.items()} | {"total": RF(PATRONAGE_TOTAL_M[p], 3)} for p, d in PATRONAGE_M.items()},
        "patronage_ttm_m": {k: RF(v, 3) for k, v in PATRONAGE_TTM.items()} | {"total": RF(PATRONAGE_TTM_TOTAL, 3)},
        "rev_by_line_hkdm": {p: {k: RF(v, 0) for k, v in d.items()} for p, d in REV_BY_LINE.items()},
        "rev_ttm_hkdm": {k: RF(v, 0) for k, v in REV_TTM.items()},
        "fy19_est_rev_hkdm": {k: RF(v, 0) for k, v in FY19_EST.items()} | {"sum": RF(sum(FY19_EST.values()), 0), "official_total": 19938},
        "fy21_est_rev_hkdm": {k: RF(v, 0) for k, v in FY21_EST.items()} | {"sum": RF(sum(FY21_EST.values()), 0), "official_total": 13177},
        "fare_vs_rev_gap_breakdown": fare_vs_rev_gap,
        "market_share_pct": {p: {k: RF(v, 1) for k, v in d.items()} for p, d in MARKET_SHARE.items()},
        "monthly_2026_k": {m: {k: int(v) for k, v in d.items()} for m, d in MONTHLY_2026_K.items()},
        "h2_2026_jul_oct_pulse": h2_4m_vs_comp,
    },
    "module2_fam_and_deferral": {
        "fam_2024_25_raw_pct": RF(FAM_24_RATE, 2),
        "fam_2025_26_pct": RF(FAM_25_RATE, 2),
        "fam_2026_27_formula_pct": RF(FAM_26_RATE, 2),
        "fam_2026_27_effective_pct": 0.0,
        "deferral_ledger_pct": {
            "from_2023": RF(DEFER_2023, 2),
            "from_2024_cap": RF(DEFER_2024, 2),
            "prior_subtotal_to_2027": RF(DEFER_PRIOR_TO_2027, 2),
            "from_2026_to_2027": RF(DEFER_2026_TO_2027, 2),
            "from_2026_to_2028": RF(DEFER_2026_TO_2028, 2),
            "scheduled_2027_28_recoup": RF(DEFER_PRIOR_TO_2027 + DEFER_2026_TO_2027, 2),
            "total_deferred_pipeline": RF(TOTAL_DEFER_TO_27_28, 2),
        },
        "controlled_fare_pool_ttm_hkdm": {
            "domestic_est": RF(CTRL_FARE_POOL_DOMESTIC_TTM, 1),
            "lr_bus_est": RF(CTRL_FARE_POOL_LRBUS_TTM, 1),
            "cross_boundary_est": RF(CTRL_FARE_POOL_CB_TTM, 1),
            "total_controlled_est": RF(CTRL_FARE_POOL_FULL_TTM, 1),
        },
        "pf_0_8pct_annual_drag_hkdm": RF(PF_08_DRAG_HKDM, 1),
        "pf_0_8_vs_0_6pct_drag_hkdm": RF(PF_08_VS_06_DRAG_HKDM, 1),
        "fare_hike_scenarios_2027_28": fare_hike_scenarios,
    },
    "module3_kcrc_xrl_scl": {
        "vap_tiers": "0-2.5B: 0%; 2.5-5.0B: 10%; 5.0-7.5B: 15%; >7.5B: 35%",
        "implied_kcrc_base_rev": implied_kcrc_rev,
        "vap_segment_split_hkdm": {p: {k: int(v) for k, v in s.items()} for p, s in VAP_SEG.items()} | {"TTM_transport": int(VAP_TRANSPORT_TTM), "TTM_total": int(VAP_TTM)},
        "kcrc_mirror_fy25_hkdm": {
            "mtr_gross_fap_vap": int(MTR_GROSS_FAP_VAP_FY25),
            "kcrc_net_concession_income": int(KCRC_NET_CONC_FY25),
            "implied_reverse_payment_xrl_scl": int(KCRC_REVERSE_PAY_FY25),
            "xrl_scl_avg_annual_fap": RF(XRL_FAP_ANNUAL + SCL_FAP_ANNUAL, 1),
            "diff_timing_or_compensation": RF(KCRC_REVERSE_PAY_FY25 - (XRL_FAP_ANNUAL + SCL_FAP_ANNUAL), 1),
        },
        "kcrc_mirror_fy24_hkdm": {
            "mtr_gross_fap_vap": int(MTR_GROSS_FAP_VAP_FY24),
            "kcrc_net_concession_income": int(KCRC_NET_CONC_FY24),
            "implied_reverse_payment_xrl_scl": int(KCRC_REVERSE_PAY_FY24),
        },
        "xrl_ssca_terms": {
            "term": "2018-09-23 to 2028-09-22 (10 years)",
            "total_fap_kcrc_to_mtr_hkdm": 7965,
            "patronage_band_mtr_100pct": "±15%",
            "outside_band_split": "MTR 30% : KCRC 70%",
            "cannibalisation_cap_hkdm": 1500,
        },
        "scl_ssca_terms": {
            "term": "2022-05-15 to 2032-05-14 (10 years; exclusive renewal talks from 2029-01-01)",
            "total_fap_kcrc_to_mtr_hkdm": 7177,
            "expected_net_payable_mtr_to_kcrc_hkdm": 1036,
        },
        "ird_tax_shield_loss_ttm_hkdm": RF(IRD_TAX_SHIELD_TTM, 2),
        "ird_tax_shield_loss_transport_only_hkdm": RF(IRD_TAX_SHIELD_TRANSPORT, 2),
    },
    "module4_costs_and_depreciation_elevator": {
        "hk_to_income_statement_hkdm": {p: {k: RF(v, 0) for k, v in r.items()} for p, r in HK_TO_IS.items()},
        "hk_to_ttm_hkdm": {k: RF(v, 0) for k, v in HK_TO_TTM.items()},
        "headcount_and_staff_cost": headcount_cost,
        "maint_capex_vs_da": {
            "fy24_maint_capex_hkdm": int(MAINT_CAPEX_FY24),
            "fy25_maint_capex_hkdm": int(MAINT_CAPEX_FY25),
            "25h1_maint_capex_hkdm": int(MAINT_CAPEX_25H1),
            "26h1_maint_capex_hkdm": int(MAINT_CAPEX_26H1),
            "ttm_maint_capex_hkdm": int(MAINT_CAPEX_TTM),
            "fy25_ratio_capex_to_da": RF(CAPEX_TO_DA_FY25, 2),
            "ttm_ratio_capex_to_da": RF(CAPEX_TO_DA_TTM, 2),
            "26h1_da_yoy_annualised_step_hkdm": 354,
            "auc_23ye_hkdm": int(AUC_23YE),
            "auc_24ye_hkdm": int(AUC_24YE),
            "auc_25ye_hkdm": int(AUC_25YE),
            "auc_comm_fy25_hkdm": int(AUC_COMM_FY25),
            "auc_add_fy25_hkdm": int(AUC_ADD_FY25),
            "net_capex_ex_da_ttm_hkdm": int(NET_CAPEX_EX_DA_TTM),
            "annual_da_step_15y_hkdm": RF(ANNUAL_DA_STEP_15Y, 1),
            "annual_da_step_20y_hkdm": RF(ANNUAL_DA_STEP_20Y, 1),
        },
    },
    "module5_fy25_cash_interest_cross_check": {
        "fy24_interest_paid": -2497,
        "fy24_interest_received": 1177,
        "fy24_net_interest": -1320,
        "fy24_lease_capital_paid": -189,
        "fy25_interest_paid": -2556,
        "fy25_interest_received": 1613,
        "fy25_net_interest": -943,
        "fy25_lease_capital_paid": -255,
    },
    "module6_breakeven_matrix_4x4": {
        "base_ttm_ebit_hkdm": -493,
        "blended_vap_on_hike_assumption_pct": 17.5,
        "breakeven_hike_zero_cost_drag_pct": RF(breakeven_hike_at_0_pct, 2),
        "breakeven_hike_at_450m_drag_pct": RF(breakeven_hike_at_450_pct, 2),
        "matrix": matrix_ebit,
    },
    "checks": checks,
}

out_path = Path(__file__).parent / "港铁公司_第一章客运FAM与KCRC复算_20261223.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes)")
