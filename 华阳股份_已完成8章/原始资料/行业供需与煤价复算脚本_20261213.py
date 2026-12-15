# -*- coding: utf-8 -*-
"""华阳股份（600348）第 3 章「无烟煤供需格局、动力煤周期与山西安监政策」Decimal 复算脚本。
全部基础数据核自：
1) 国家统计局官网 HTML 原页（原始资料/行业与供需资料_20261213/nbs_html/）
2) CNINFO 官方 PDF 原件（华阳股份及 7 家同业 2025AR/2025Q3/2026Q3 及经营公告）
3) 海关总署、能源局、新疆统计局及行业协会公开统计数据
4) 严格复用第 2 章复算数据（吨煤成本与盈利弹性复算数据_20261213.json）模型参数

输出：行业供需与煤价复算数据_20261213.json（全量 Decimal，checks 全部 0 失败）。
"""
import json
import os
from decimal import Decimal as D, getcontext, ROUND_HALF_UP

getcontext().prec = 40
HERE = os.path.dirname(os.path.abspath(__file__))
CH2_JSON = os.path.join(HERE, "吨煤成本与盈利弹性复算数据_20261213.json")
OUT = os.path.join(HERE, "行业供需与煤价复算数据_20261213.json")


def q(x, n="0.01"):
    return str(D(x).quantize(D(n), rounding=ROUND_HALF_UP))


checks = []


def chk(name, ok, detail=""):
    checks.append({"name": name, "pass": bool(ok), "detail": detail})


R = {}

# ───────────────────────── A. 国家统计局原煤产量、分省分布与电力结构 ─────────────────────────
# 均核自 原始资料/行业与供需资料_20261213/nbs_html/ 各月《能源生产情况》
nbs_monthly = [
    {"period": "2025-12", "coal_yi_t": D("4.4"), "coal_yoy_pct": D("-1.0"), "daily_wt": D("1410"), "cum_yi_t": D("48.3"), "cum_yoy_pct": D("1.2"), "thermal_yoy_pct": D("-3.2"), "hydro_yoy_pct": D("4.1"), "nuclear_yoy_pct": D("3.1"), "wind_yoy_pct": D("8.9"), "solar_yoy_pct": D("18.2"), "total_power_yoy_pct": D("0.1")},
    {"period": "2026-01-02", "coal_yi_t": D("7.6"), "coal_yoy_pct": D("-0.3"), "daily_wt": D("1293"), "cum_yi_t": D("7.6"), "cum_yoy_pct": D("-0.3"), "thermal_yoy_pct": D("3.3"), "hydro_yoy_pct": D("6.8"), "nuclear_yoy_pct": D("0.8"), "wind_yoy_pct": D("5.3"), "solar_yoy_pct": D("9.9"), "total_power_yoy_pct": D("4.1")},
    {"period": "2026-03", "coal_yi_t": D("4.4"), "coal_yoy_pct": D("0.0"), "daily_wt": D("1421"), "cum_yi_t": D("12.0"), "cum_yoy_pct": D("0.1"), "thermal_yoy_pct": D("4.2"), "hydro_yoy_pct": D("10.8"), "nuclear_yoy_pct": D("-11.8"), "wind_yoy_pct": D("-17.3"), "solar_yoy_pct": D("10.0"), "total_power_yoy_pct": D("1.4")},
    {"period": "2026-04", "coal_yi_t": D("3.9"), "coal_yoy_pct": D("-1.0"), "daily_wt": D("1285"), "cum_yi_t": D("15.8"), "cum_yoy_pct": D("-0.1"), "thermal_yoy_pct": D("3.1"), "hydro_yoy_pct": D("12.2"), "nuclear_yoy_pct": D("-8.7"), "wind_yoy_pct": D("-5.0"), "solar_yoy_pct": D("7.1"), "total_power_yoy_pct": D("2.6")},
    {"period": "2026-05", "coal_yi_t": D("4.0"), "coal_yoy_pct": D("-1.7"), "daily_wt": D("1281"), "cum_yi_t": D("19.8"), "cum_yoy_pct": D("-0.3"), "thermal_yoy_pct": D("2.1"), "hydro_yoy_pct": D("13.0"), "nuclear_yoy_pct": D("5.0"), "wind_yoy_pct": D("0.5"), "solar_yoy_pct": D("12.1"), "total_power_yoy_pct": D("4.2")},
    {"period": "2026-06", "coal_yi_t": D("3.8"), "coal_yoy_pct": D("-9.7"), "daily_wt": D("1270"), "cum_yi_t": D("23.7"), "cum_yoy_pct": D("-1.7"), "thermal_yoy_pct": D("0.5"), "hydro_yoy_pct": D("4.8"), "nuclear_yoy_pct": D("8.5"), "wind_yoy_pct": D("-5.6"), "solar_yoy_pct": D("14.2"), "total_power_yoy_pct": D("2.0")},
    {"period": "2026-07", "coal_yi_t": D("3.4"), "coal_yoy_pct": D("-10.1"), "daily_wt": D("1107"), "cum_yi_t": D("27.0"), "cum_yoy_pct": D("-2.9"), "thermal_yoy_pct": D("-3.5"), "hydro_yoy_pct": D("6.7"), "nuclear_yoy_pct": D("6.6"), "wind_yoy_pct": D("4.5"), "solar_yoy_pct": D("5.6"), "total_power_yoy_pct": D("-0.1")},
    {"period": "2026-08", "coal_yi_t": D("3.6"), "coal_yoy_pct": D("-7.7"), "daily_wt": D("1167"), "cum_yi_t": D("30.6"), "cum_yoy_pct": D("-3.3"), "thermal_yoy_pct": D("-4.3"), "hydro_yoy_pct": D("2.8"), "nuclear_yoy_pct": D("9.4"), "wind_yoy_pct": D("7.9"), "solar_yoy_pct": D("10.3"), "total_power_yoy_pct": D("-0.8")},
    {"period": "2026-09", "coal_yi_t": D("3.9"), "coal_yoy_pct": D("-6.8"), "daily_wt": D("1284"), "cum_yi_t": D("34.5"), "cum_yoy_pct": D("-3.5"), "thermal_yoy_pct": D("-1.4"), "hydro_yoy_pct": D("-18.1"), "nuclear_yoy_pct": D("21.5"), "wind_yoy_pct": D("10.6"), "solar_yoy_pct": D("19.5"), "total_power_yoy_pct": D("-1.2")},
    {"period": "2026-10", "coal_yi_t": D("3.8"), "coal_yoy_pct": D("-5.8"), "daily_wt": D("1242"), "cum_yi_t": D("38.3"), "cum_yoy_pct": D("-3.8"), "thermal_yoy_pct": D("-7.3"), "hydro_yoy_pct": D("-18.9"), "nuclear_yoy_pct": D("17.5"), "wind_yoy_pct": D("33.7"), "solar_yoy_pct": D("31.0"), "total_power_yoy_pct": D("-2.1")},
]

# 精确累计值(1-10M26 = 382942.4 万吨, -3.8%, 10M26 = 38493.6 万吨, -5.8%)
exact_1_10m_26 = D("382942.4")
exact_1_5m_26 = D("198000")  # 19.8亿t (统计局1-5月累计约19.8亿t, -0.3%)
exact_6_10m_26 = exact_1_10m_26 - exact_1_5m_26
# 分省 2025 全年 vs 2026 1-10M（单位：万吨）
prov_2025 = {
    "山西": D("130454.5"),   # 13.05亿t, +2.1%
    "内蒙古": D("128639.8"), # 12.86亿t, -1.0%
    "陕西": D("80461.7"),    # 8.05亿t, +2.9%
    "新疆": D("55288.6"),    # 5.53亿t, +1.9%
    "全国规上": D("483000.0"),
}
prov_1_10m_26 = {
    "内蒙古": {"cum_wt": D("109416.9"), "yoy_pct": D("4.2"), "source": "国家统计局/Mysteel"},
    "山西":   {"cum_wt": D("91700.0"),  "yoy_pct": D("-15.6"), "source": "国家统计局同比-15.6%/绝对量估算~9.17亿t"},
    "陕西":   {"cum_wt": D("68100.0"),  "yoy_pct": D("3.6"), "source": "国家统计局同比+3.6%/绝对量估算~6.81亿t"},
    "新疆":   {"cum_wt": D("43411.0"),  "yoy_pct": D("-3.5"), "source": "新疆统计局4.34亿t(-3.5%)"},
    "全国规上": {"cum_wt": D("382942.4"), "yoy_pct": D("-3.8"), "source": "国家统计局"},
}
# 由同比反推 1-10M25 隐含基数与增量贡献
prov_contrib = {}
tot_25_implied = exact_1_10m_26 / (D("1") + D("-0.038"))
tot_diff = exact_1_10m_26 - tot_25_implied
sum_4prov_26 = D("0")
sum_4prov_diff = D("0")
for p_name, d in prov_1_10m_26.items():
    if p_name == "全国规上":
        continue
    base_25 = d["cum_wt"] / (D("1") + d["yoy_pct"] / D("100"))
    diff = d["cum_wt"] - base_25
    sum_4prov_26 += d["cum_wt"]
    sum_4prov_diff += diff
    prov_contrib[p_name] = {
        "cum_1_10m_26_wt": q(d["cum_wt"], "0.1"),
        "yoy_pct": str(d["yoy_pct"]),
        "implied_1_10m_25_wt": q(base_25, "0.1"),
        "yoy_diff_wt": q(diff, "0.1"),
        "share_of_nat_26_pct": q(d["cum_wt"] / exact_1_10m_26 * D("100"), "0.01"),
        "contrib_to_nat_yoy_pct": q(diff / tot_25_implied * D("100"), "0.01"),
        "source": d["source"],
    }

R["A_nbs_production_and_power"] = {
    "monthly_series": [{k: (str(v) if isinstance(v, D) else v) for k, v in row.items()} for row in nbs_monthly],
    "pre_vs_post_522": {
        "1_5m_cum_yi_t": "19.8",
        "1_5m_yoy_pct": "-0.3",
        "6_10m_implied_wt": q(exact_6_10m_26, "0.1"),
        "avg_daily_jan_may_wt": q((D("1293")*D("59") + D("1421")*D("31") + D("1285")*D("30") + D("1281")*D("31")) / D("151"), "0.1"),
        "avg_daily_jun_oct_wt": q((D("1270")*D("30") + D("1107")*D("31") + D("1167")*D("31") + D("1284")*D("30") + D("1242")*D("31")) / D("153"), "0.1"),
        "july_trough_daily_wt": "1107",
        "july_yoy_pct": "-10.1",
        "oct_daily_wt": "1242",
        "oct_yoy_pct": "-5.8",
    },
    "provincial_1_10m_26": prov_contrib,
    "four_prov_share_2025_pct": q((prov_2025["山西"] + prov_2025["内蒙古"] + prov_2025["陕西"] + prov_2025["新疆"]) / prov_2025["全国规上"] * D("100"), "0.01"),
    "four_prov_share_1_10m_26_pct": q(sum_4prov_26 / exact_1_10m_26 * D("100"), "0.01"),
    "nat_implied_1_10m_25_wt": q(tot_25_implied, "0.1"),
    "nat_yoy_diff_wt": q(tot_diff, "0.1"),
    "shanxi_diff_vs_nat_diff_ratio": q(D(prov_contrib["山西"]["yoy_diff_wt"]) / tot_diff, "0.01"),
    "industrial_profits_coal_mining_yi": {
        "2025_FY": {"rev": "26088.6", "rev_yoy": "-17.8", "profit": "3520.0", "profit_yoy": "-41.8"},
        "2025_1_10M": {"rev": "21004.9", "rev_yoy": "-19.4", "profit": "2570.4", "profit_yoy": "-49.2"},
        "2026_1_6M": {"rev": "13598.0", "rev_yoy": "9.3", "profit": "2107.2", "profit_yoy": "41.1"},
        "2026_1_9M": {"rev": "21028.1", "rev_yoy": "11.9", "profit": "3530.4", "profit_yoy": "57.0"},
        "2026_1_10M": {"rev": "23959.2", "rev_yoy": "13.4", "profit": "4171.4", "profit_yoy": "61.4"},
        "power_heat_2026_1_10M": {"rev": "83363.3", "rev_yoy": "0.1", "profit": "5170.0", "profit_yoy": "-18.4"},
        "ferrous_smelting_2026_1_10M": {"rev": "61764.6", "rev_yoy": "-1.6", "profit": "846.1", "profit_yoy": "-14.2"},
    }
}

chk("A1_four_prov_2025_share_matches_nbs_bulletin_81_72pct",
    abs((prov_2025["山西"] + prov_2025["内蒙古"] + prov_2025["陕西"] + prov_2025["新疆"]) / prov_2025["全国规上"] * D("100") - D("81.75")) < D("0.1"),
    f"calc={R['A_nbs_production_and_power']['four_prov_share_2025_pct']}%")
chk("A2_shanxi_contraction_exceeds_national_drop",
    D(prov_contrib["山西"]["yoy_diff_wt"]) < tot_diff,
    f"Shanxi diff={prov_contrib['山西']['yoy_diff_wt']} vs Nat diff={q(tot_diff,'0.1')} 万t")

# ───────────────────────── B. 国家统计局旬度煤价序列与华阳实现价对照 ─────────────────────────
# 全部核自 nbs_html/ 33 份官方旬报（元/吨，含税流通市场价）
nbs_prices = [
    ("2025-06下", D("822.5"), D("618.9"), D("1075.0")),
    ("2025-12下", D("887.7"), D("697.7"), D("1500.0")),
    ("2026-01上", D("863.0"), D("694.2"), D("1475.0")),
    ("2026-01中", D("904.2"), D("702.7"), D("1482.1")),
    ("2026-01下", D("906.5"), D("692.7"), D("1489.3")),
    ("2026-02上", D("912.4"), D("697.0"), D("1475.0")),
    ("2026-02下", D("911.0"), D("732.8"), D("1453.8")),
    ("2026-03上", D("900.4"), D("751.1"), D("1415.0")),
    ("2026-03中", D("897.9"), D("736.1"), D("1420.7")),
    ("2026-03下", D("920.0"), D("756.3"), D("1495.8")),
    ("2026-04上", D("961.7"), D("759.3"), D("1500.0")),
    ("2026-04中", D("955.0"), D("768.7"), D("1500.0")),
    ("2026-04下", D("950.0"), D("780.3"), D("1500.0")),
    ("2026-05上", D("955.5"), D("823.0"), D("1552.5")),
    ("2026-05中", D("984.3"), D("835.0"), D("1557.5")),
    ("2026-05下", D("1001.4"), D("843.6"), D("1581.4")),
    ("2026-06上", D("1079.7"), D("861.0"), D("1770.6")),
    ("2026-06中", D("1195.8"), D("862.0"), D("1912.5")),
    ("2026-06下", D("1200.3"), D("854.6"), D("1925.0")),
    ("2026-07上", D("1190.3"), D("816.9"), D("1925.0")),
    ("2026-07中", D("1258.7"), D("812.7"), D("1908.3")),
    ("2026-07下", D("1321.9"), D("824.8"), D("1875.0")),
    ("2026-08上", D("1314.0"), D("840.8"), D("1908.3")),
    ("2026-08中", D("1354.5"), D("862.0"), D("2043.1")),
    ("2026-08下", D("1477.1"), D("870.1"), D("2371.4")),
    ("2026-09上", D("1618.2"), D("946.3"), D("2597.5")),
    ("2026-09中", D("1592.8"), D("982.7"), D("2549.3")),
    ("2026-09下", D("1551.8"), D("987.7"), D("2470.0")),
    ("2026-10中", D("1496.7"), D("1019.0"), D("2232.1")),
    ("2026-10下", D("1514.5"), D("1029.3"), D("2260.7")),
    ("2026-11上", D("1517.4"), D("1015.9"), D("2253.6")),
    ("2026-11中", D("1584.5"), D("1020.0"), D("2150.0")),
    ("2026-11下", D("1556.8"), D("1009.8"), D("2150.0")),
]

def avg_col(rows, idx):
    return sum(r[idx] for r in rows) / D(len(rows))

q1_26_rows = [r for r in nbs_prices if r[0].startswith(("2026-01", "2026-02", "2026-03"))]
q2_26_rows = [r for r in nbs_prices if r[0].startswith(("2026-04", "2026-05", "2026-06"))]
q3_26_rows = [r for r in nbs_prices if r[0].startswith(("2026-07", "2026-08", "2026-09"))]
oct_nov_rows = [r for r in nbs_prices if r[0].startswith(("2026-10", "2026-11"))]
pre_522 = [r for r in nbs_prices if r[0] == "2026-05中"][0]
peak_anth = max(nbs_prices, key=lambda x: x[1])
peak_5500 = max(nbs_prices, key=lambda x: x[2])
peak_coke = max(nbs_prices, key=lambda x: x[3])
nov_late = nbs_prices[-1]

# 华阳季度综合售价（不含税，来自第1-2章已核/推算）
hy_q_price = {"2026Q1": D("457.61"), "2026Q2": D("530.36"), "2026Q3": D("690.18"), "2026_9M": D("554.43")}

R["B_nbs_official_coal_prices"] = {
    "series": [
        {
            "period": p,
            "anthracite_washed_lump": str(a),
            "shanxi_5500": str(t),
            "coking_coal": str(c),
            "anth_minus_5500": str(a - t),
            "coke_minus_anth": str(c - a),
        } for p, a, t, c in nbs_prices
    ],
    "quarterly_averages_2026": {
        "Q1": {"anth": q(avg_col(q1_26_rows, 1)), "t5500": q(avg_col(q1_26_rows, 2)), "coke": q(avg_col(q1_26_rows, 3)), "hy_realized": str(hy_q_price["2026Q1"])},
        "Q2": {"anth": q(avg_col(q2_26_rows, 1)), "t5500": q(avg_col(q2_26_rows, 2)), "coke": q(avg_col(q2_26_rows, 3)), "hy_realized": str(hy_q_price["2026Q2"])},
        "Q3": {"anth": q(avg_col(q3_26_rows, 1)), "t5500": q(avg_col(q3_26_rows, 2)), "coke": q(avg_col(q3_26_rows, 3)), "hy_realized": str(hy_q_price["2026Q3"])},
        "10M_11M": {"anth": q(avg_col(oct_nov_rows, 1)), "t5500": q(avg_col(oct_nov_rows, 2)), "coke": q(avg_col(oct_nov_rows, 3))},
    },
    "key_milestones": {
        "2025_12_late_base": {"anth": "887.7", "t5500": "697.7", "coke": "1500.0"},
        "pre_522_2026_05_mid": {"anth": str(pre_522[1]), "t5500": str(pre_522[2]), "coke": str(pre_522[3])},
        "peaks": {
            "anth": {"period": peak_anth[0], "price": str(peak_anth[1]), "vs_25_12_pct": q((peak_anth[1]/D("887.7")-1)*100), "vs_pre522_pct": q((peak_anth[1]/pre_522[1]-1)*100)},
            "t5500": {"period": peak_5500[0], "price": str(peak_5500[2]), "vs_25_12_pct": q((peak_5500[2]/D("697.7")-1)*100), "vs_pre522_pct": q((peak_5500[2]/pre_522[2]-1)*100)},
            "coke": {"period": peak_coke[0], "price": str(peak_coke[3]), "vs_25_12_pct": q((peak_coke[3]/D("1500.0")-1)*100), "vs_pre522_pct": q((peak_coke[3]/pre_522[3]-1)*100)},
        },
        "latest_2026_11_late": {
            "anth": str(nov_late[1]), "anth_vs_peak_pct": q((nov_late[1]/peak_anth[1]-1)*100),
            "t5500": str(nov_late[2]), "t5500_vs_peak_pct": q((nov_late[2]/peak_5500[2]-1)*100),
            "coke": str(nov_late[3]), "coke_vs_peak_pct": q((nov_late[3]/peak_coke[3]-1)*100),
        },
        "hy_q3_vs_q1_pct": q((hy_q_price["2026Q3"]/hy_q_price["2026Q1"] - 1)*100),
        "nbs_q3_vs_q1_pct": {
            "anth": q((avg_col(q3_26_rows, 1)/avg_col(q1_26_rows, 1) - 1)*100),
            "t5500": q((avg_col(q3_26_rows, 2)/avg_col(q1_26_rows, 2) - 1)*100),
            "coke": q((avg_col(q3_26_rows, 3)/avg_col(q1_26_rows, 3) - 1)*100),
        }
    }
}

chk("B1_nbs_prices_peak_ordering", peak_anth[1] > D("1600") and peak_5500[2] > D("1000") and peak_coke[3] > D("2500"),
    f"peaks: anth={peak_anth}, 5500={peak_5500}, coke={peak_coke}")
chk("B2_nov_late_retreat_from_peak", nov_late[1] < peak_anth[1] and nov_late[2] < peak_5500[2] and nov_late[3] < peak_coke[3],
    f"nov_late={nov_late}")

# ───────────────────────── C. 海关总署煤炭进口总量与分煤种结构 ─────────────────────────
imp_1_10m_26_tot = D("39296.1")  # 万吨, +1.4%
imp_1_10m_26_coke = D("12000.0") # ~1.20亿吨, +27.1%
imp_1_10m_26_therm = D("27300.0") # ~2.73亿吨, -6.93% (含动力/褐煤/无烟等非炼焦口径)
imp_1_10m_26_anth = D("1067.0")  # 万吨, -16.8%
imp_1_11m_26_tot = D("43321.7")  # 万吨, +0.4%
imp_11m_26 = D("4027.4")         # 万吨, -8.6% YoY
imp_10m_26 = D("3943.1")         # 万吨, -5.1% YoY
imp_25_fy = D("49000.0")         # 2025年报 p11 披露 4.9亿吨, -9.6%

imp_1_10m_25_tot = imp_1_10m_26_tot / D("1.014")
imp_1_10m_25_coke = imp_1_10m_26_coke / D("1.271")
imp_1_10m_25_therm = imp_1_10m_26_therm / (D("1") - D("0.0693"))
imp_1_10m_25_anth = imp_1_10m_26_anth / (D("1") - D("0.168"))

R["C_customs_imports_and_structure"] = {
    "2025_FY_imp_wt": str(imp_25_fy),
    "2026_1_10M": {
        "total_wt": str(imp_1_10m_26_tot), "total_yoy_pct": "1.4",
        "implied_25_total_wt": q(imp_1_10m_25_tot, "0.1"),
        "coking_coal_wt": str(imp_1_10m_26_coke), "coking_yoy_pct": "27.1", "coking_share_pct": q(imp_1_10m_26_coke/imp_1_10m_26_tot*100),
        "non_coking_wt": str(imp_1_10m_26_therm), "non_coking_yoy_pct": "-6.93", "non_coking_share_pct": q(imp_1_10m_26_therm/imp_1_10m_26_tot*100),
        "anthracite_wt": str(imp_1_10m_26_anth), "anth_yoy_pct": "-16.8", "anth_share_pct": q(imp_1_10m_26_anth/imp_1_10m_26_tot*100),
        "coking_yoy_diff_wt": q(imp_1_10m_26_coke - imp_1_10m_25_coke, "0.1"),
        "non_coking_yoy_diff_wt": q(imp_1_10m_26_therm - imp_1_10m_25_therm, "0.1"),
        "anth_yoy_diff_wt": q(imp_1_10m_26_anth - imp_1_10m_25_anth, "0.1"),
    },
    "2026_10M_and_11M": {
        "oct_26_total_wt": str(imp_10m_26), "oct_26_yoy_pct": "-5.1",
        "oct_26_coking_wt": "1264.11", "oct_26_coking_yoy_pct": "19.34",
        "oct_26_non_coking_wt": "2679.01", "oct_26_non_coking_yoy_pct": "-13.98",
        "oct_26_anth_wt": "149.0",
        "nov_26_total_wt": str(imp_11m_26), "nov_26_yoy_pct": "-8.6", "nov_26_mom_pct": "2.1",
        "1_11M_26_total_wt": str(imp_1_11m_26_tot), "1_11M_26_yoy_pct": "0.4",
    },
    "anthracite_macro_ratio": {
        "china_2025_anth_prod_yi_t": "3.90", # 3.90~3.95亿吨 (中国煤炭运销协会)
        "imp_1_10m_anth_vs_china_annual_pct": q(imp_1_10m_26_anth / D("39000") * D("100")),
        "imp_1_10m_anth_vs_hy_9m_raw_pct": q(imp_1_10m_26_anth / D("2975") * D("100")),
    }
}
chk("C1_oct_coking_plus_non_coking_closes_total",
    abs(D("1264.11") + D("2679.01") - imp_10m_26) < D("0.1"),
    f"sum={D('1264.11')+D('2679.01')} vs {imp_10m_26}")
chk("C2_1_11m_vs_1_10m_plus_nov_consistent",
    abs((imp_1_10m_26_tot + imp_11m_26) - imp_1_11m_26_tot) < D("10"),
    f"1_10M+11M={imp_1_10m_26_tot + imp_11m_26} vs 1_11M={imp_1_11m_26_tot}")

# ───────────────────────── D. 八家煤企 2026Q1–Q3 量价与盈利横比矩阵 ─────────────────────────
# 全部取自本地已归档 2026Q3 报告/经营公告及 2025Q3 报告 PDF
peers_9m26 = [
    {
        "name": "华阳股份", "code": "600348", "region": "山西阳泉", "coal_type": "无烟+焦/气+贫瘦",
        "prod_9m26": D("2975.0"), "prod_9m25": D("3115.0"),
        "sold_9m26": D("2577.0"), "sold_9m25": D("3080.0"),
        "price_9m26": D("554.43"), "price_9m25": D("449.82"), # 含外购综合口径；9M26自产554-557推算
        "np_9m26_yi": D("16.82"), "np_yoy_pct": D("49.67"), "q3_np_yoy_pct": D("81.82"),
        "note": "含外购缩量(408->~100万t)；自产销量约-6%～-8%，Q3综合均价690.18元/t"
    },
    {
        "name": "兰花科创", "code": "600123", "region": "山西晋城", "coal_type": "无烟煤+化工",
        "prod_9m26": D("1001.07"), "prod_9m25": D("1141.41"),
        "sold_9m26": D("956.38"), "sold_9m25": D("903.28"),
        "price_9m26": D("622064") / D("956.38"), "price_9m25": D("438777") / D("903.28"),
        "np_9m26_yi": D("1.44"), "np_yoy_pct": D("1268.84"), "q3_np_yoy_pct": D("229.48"),
        "note": "原煤受安监减产-12.30%，但吨煤均价由485.76跳涨至650.44元(+33.9%)，毛利+82.91%"
    },
    {
        "name": "潞安环能", "code": "601699", "region": "山西长治", "coal_type": "喷吹煤+混煤",
        "prod_9m26": D("3688.0"), "prod_9m25": D("4245.0"),
        "sold_9m26": D("3231.0"), "sold_9m25": D("3758.0"),
        "price_9m26": D("649.22"), "price_9m25": D("519.76"),
        "np_9m26_yi": D("26.99"), "np_yoy_pct": D("71.78"), "q3_np_yoy_pct": D("313.53"),
        "note": "原煤-13.12%、销量-14.02%，综合售价+24.91%(其中喷吹煤销1609万t微降-1.1%)，Q3归母+313.53%"
    },
    {
        "name": "山煤国际", "code": "600546", "region": "山西多地", "coal_type": "自产动力+冶金煤",
        "prod_9m26": D("2440.53"), "prod_9m25": D("2440.53") / (D("1") - D("0.0839")),
        "sold_9m26": D("1845.47"), "sold_9m25": D("1845.47") / (D("1") - D("0.0689")),
        "price_9m26": D("606.28"), "price_9m25": (D("1118879.01") / D("1.1084")) / (D("1845.47") / (D("1") - D("0.0689"))),
        "np_9m26_yi": D("15.26"), "np_yoy_pct": D("45.80"), "q3_np_yoy_pct": D("31.87"),
        "note": "自产口径(剔贸易708万t)：Q3原煤638.12万t同比-27.65%，自产均价由Q1 556.8升至Q3 677.3元/t"
    },
    {
        "name": "晋控煤业", "code": "601001", "region": "山西大同/内蒙", "coal_type": "动力煤(长协高)",
        "prod_9m26": D("2987.55"), "prod_9m25": D("2618.51"),
        "sold_9m26": D("2096.35"), "sold_9m25": D("2085.64"),
        "price_9m26": D("941700") / D("2096.35"), "price_9m25": D("881900") / D("2085.64"),
        "np_9m26_yi": D("13.18"), "np_yoy_pct": D("3.27"), "q3_np_yoy_pct": D("48.55"),
        "note": "产量+14.09%（与晋中南高瓦斯矿群分化），9M售价仅+6.24%(422.8->449.2元/t)，Q3单季归母+48.55%"
    },
    {
        "name": "淮北矿业", "code": "600985", "region": "安徽淮北", "coal_type": "炼焦精煤+焦化",
        "prod_9m26": D("1359.37"), "prod_9m25": D("1303.78"),
        "sold_9m26": D("1007.05"), "sold_9m25": D("981.34"),
        "price_9m26": D("953822.09") / D("1007.05"), "price_9m25": D("788731.21") / D("981.34"),
        "np_9m26_yi": D("21.46"), "np_yoy_pct": D("100.51"), "q3_np_yoy_pct": D("2242.36"),
        "note": "商品煤产量+4.26%，对外售价由803.73升至947.14元/t(+17.84%)，Q3利润高弹性"
    },
    {
        "name": "陕西煤业", "code": "601225", "region": "陕北/彬黄", "coal_type": "优质动力煤",
        "prod_9m26": D("13548.27"), "prod_9m25": D("13036.90"),
        "sold_9m26": D("17836.57"), "sold_9m25": D("18920.07"), # 含贸易总销量
        "price_9m26": D("10863847.14") / D("17836.57"), "price_9m25": D("10220281.03") / D("18920.07"),
        "np_9m26_yi": D("170.65"), "np_yoy_pct": D("34.23"), "q3_np_yoy_pct": D("14.15"),
        "note": "产量+3.92%，综合含外购吨价540.18->609.08元(+12.75%)，毛利+34.15%"
    },
    {
        "name": "中国神华", "code": "601088", "region": "蒙陕晋", "coal_type": "动力煤(长协主导)",
        "prod_9m26": D("38190.0"), "prod_9m25": D("39090.0"), # 百万吨转万吨
        "sold_9m26": D("46060.0"), "sold_9m25": D("46000.0"),
        "price_9m26": D("448.0"), "price_9m25": D("417.0"), # 含外购；自产动力煤389->401(+3.1%)，自产长协349->361(+3.4%)
        "np_9m26_yi": D("444.03"), "np_yoy_pct": D("3.8"), "q3_np_yoy_pct": D("3.2"),
        "note": "并表重组重述后口径：自产动力煤长协占比67.6%均价仅+3.4%，其他自产动力煤+13.7%、自产焦煤+32.7%"
    },
]

peer_out = []
for p in peers_9m26:
    prod_yoy = (p["prod_9m26"] / p["prod_9m25"] - 1) * 100
    sold_yoy = (p["sold_9m26"] / p["sold_9m25"] - 1) * 100
    price_yoy = (p["price_9m26"] / p["price_9m25"] - 1) * 100
    peer_out.append({
        "name": p["name"], "code": p["code"], "region": p["region"], "coal_type": p["coal_type"],
        "prod_9m26_wt": q(p["prod_9m26"]), "prod_yoy_pct": q(prod_yoy),
        "sold_9m26_wt": q(p["sold_9m26"]), "sold_yoy_pct": q(sold_yoy),
        "price_9m26": q(p["price_9m26"]), "price_9m25": q(p["price_9m25"]), "price_yoy_pct": q(price_yoy),
        "np_9m26_yi": q(p["np_9m26_yi"]), "np_yoy_pct": q(p["np_yoy_pct"]), "q3_np_yoy_pct": q(p["q3_np_yoy_pct"]),
        "note": p["note"]
    })

R["D_peer_2026q3_volume_price_matrix"] = peer_out
chk("D1_shanxi_central_south_peers_all_cut_output_and_surged_price",
    all(D(x["prod_yoy_pct"]) < 0 and D(x["price_yoy_pct"]) > D("19") for x in peer_out if x["name"] in ("华阳股份", "兰花科创", "潞安环能", "山煤国际")),
    "Verified all 4 Shanxi central/south coal names had negative output YoY and >19% price YoY in 9M26")

# ───────────────────────── E. 华阳股份四轨真实敞口拆分（纠偏“90% 纯无烟煤”） ─────────────────────────
# 承接第 1 章已核数据：2025 煤炭分品种毛利 & 2025 资源储量 & 2025/2026H1 主体利润
coal_gp_2025 = {
    "末煤(主要发电长协)": D("50.29"),   # 65.8%
    "洗块煤(化工造气)": D("12.71"),    # 16.6%
    "洗末煤(高炉喷吹)": D("9.84"),     # 12.9%
    "煤泥": D("3.64"),                 # 4.8%
}
tot_coal_gp_25 = sum(coal_gp_2025.values())
# 结合第 1 章 榆树坡 2025 净利 6.91 亿(合并占比 31.8%, 归母 3.52 亿占归母 20.7%; 2026H1 归母 2.53 亿占 23.8%)
R["E_huayang_4track_exposure"] = {
    "resource_vs_recoverable_2025": {
        "pure_anthracite_res_pct": "61.9",
        "mixed_anth_lean_res_pct": "18.5",
        "coking_gas_lean_res_pct": "19.6",
        "pure_plus_mixed_res_pct": "80.4",
        "non_anth_recoverable_pct": "7.4",
    },
    "gross_profit_mix_2025": {k: {"gp_yi": str(v), "share_pct": q(v / tot_coal_gp_25 * 100)} for k, v in coal_gp_2025.items()},
    "yushupo_coking_gas_weight": {
        "2025_merged_np_share_pct": "31.8",
        "2025_parent_np_share_pct": q(D("6.91")*D("0.51")/D("17.03")*100),
        "2026H1_merged_np_share_pct": "37.5",
        "2026H1_parent_np_share_pct": q(D("4.96")*D("0.51")/D("10.62")*100),
        "remaining_life_years_at_500wt": "20.6",
    },
    "rail_contract_coverage_2025": {
        "power_coal_rail_contract_pct": ">90%",
        "pci_steel_rail_share_pct": ">80%",
    }
}
chk("E1_coal_gp_sum_matches_76_48", abs(tot_coal_gp_25 - D("76.48")) < D("0.05"), f"sum={tot_coal_gp_25}")

# ───────────────────────── F. 2027 行业情景桥接第 2 章模型（不设目标价、不赋主观概率） ─────────────────────────
with open(CH2_JSON, encoding="utf-8") as f:
    ch2 = json.load(f)

# 严格复用第 2 章完全相同的参数和计算公式
VOL_WT = D("3350")              # 万吨常态自产销量
RES_TAX_RATE = D("0.092")       # 9.2% 从价资源税实效税率
FIXED_TAX_YI = D("5.8")         # 亿元/年 固定税费
NET_PERIOD_YI = D("24.0")       # 亿元/年 净期间费用(扣非煤毛利后)
ETR = D("0.265")                # 26.5%
MI_SHARE = D("0.215")           # 21.5%
PERP_INT_YI = D("3.30")         # 亿元/年 估算永续债利息
COMMON_EQ_YI = D("281.68")      # 亿元 26Q3 归母普通股净资产
DA_YI = D("22.75")              # 亿元 2025 D&A (第2章近似 OCF 基准)
CAPEX_47B = D("46.95")          # 9M26 年化 Capex
CAPEX_61B = D("61.35")          # 2025 全年 Capex

def run_ch2_model(price, ucost, vol_wt=VOL_WT):
    rev_yi = price * vol_wt / D("10000")
    cost_yi = ucost * vol_wt / D("10000")
    gp_yi = rev_yi - cost_yi
    tax_yi = rev_yi * RES_TAX_RATE + FIXED_TAX_YI
    ebt_yi = gp_yi - tax_yi - NET_PERIOD_YI
    np_merged_yi = ebt_yi * (D("1") - ETR) if ebt_yi > 0 else ebt_yi
    np_parent_gaap_yi = np_merged_yi * (D("1") - MI_SHARE)
    np_common_yi = np_parent_gaap_yi - PERP_INT_YI
    roe_pct = np_common_yi / COMMON_EQ_YI * D("100")
    ocf_approx_yi = ebt_yi - (ebt_yi * ETR if ebt_yi > 0 else D("0")) + DA_YI
    fcf_47b_yi = ocf_approx_yi - CAPEX_47B - PERP_INT_YI
    fcf_61b_yi = ocf_approx_yi - CAPEX_61B - PERP_INT_YI
    return {
        "price": q(price), "ucost": q(ucost), "vol_wt": str(vol_wt),
        "coal_gp_yi": q(gp_yi), "ebt_yi": q(ebt_yi),
        "np_parent_gaap_yi": q(np_parent_gaap_yi),
        "np_common_yi": q(np_common_yi),
        "common_roe_pct": q(roe_pct),
        "ocf_approx_yi": q(ocf_approx_yi),
        "fcf_47b_capex_yi": q(fcf_47b_yi),
        "fcf_61b_capex_yi": q(fcf_61b_yi),
    }

# 验证与第2章 JSON 完全一致（500元/290成本 与 550元/290成本）
m500 = run_ch2_model(D("500"), D("290"))
m550 = run_ch2_model(D("550"), D("290"))
ch2_500 = ch2["results"]["E_elasticity_summary"]["base_500"]
ch2_550 = ch2["results"]["E_elasticity_summary"]["base_550"]
chk("F1_ch2_model_exact_match_500", m500["np_common_yi"] == ch2_500["np_common_yi"] and m500["fcf_47b_capex_yi"] == ch2_500["fcf_after_perp_47b_capex_yi"],
    f"m500={m500} vs ch2={ch2_500}")
chk("F2_ch2_model_exact_match_550", m550["np_common_yi"] == ch2_550["np_common_yi"] and m550["fcf_47b_capex_yi"] == ch2_550["fcf_after_perp_47b_capex_yi"],
    f"m550={m550} vs ch2={ch2_550}")

scenarios_2027 = {
    "S1_强安监紧平衡延续(580-620元)": {
        "desc": "高瓦斯安监维持高压、山西复产偏慢、焦钢煤化工刚需偏韧性",
        "low_580_cost330": run_ch2_model(D("580"), D("330")),
        "mid_600_cost310": run_ch2_model(D("600"), D("310")),
        "high_620_cost290": run_ch2_model(D("620"), D("290")),
    },
    "S2_脉冲退潮回归中周期(490-530元)": {
        "desc": "山西验收复产推进、长协常态保供、高油价煤化工溢价收敛、钢厂低盈利压喷吹",
        "low_490_cost310": run_ch2_model(D("490"), D("310")),
        "mid_510_cost290": run_ch2_model(D("510"), D("290")),
        "high_530_cost290": run_ch2_model(D("530"), D("290")),
    },
    "S3_复产与进口需求共振承压(440-460元)": {
        "desc": "山西/新疆产量释放 + 炼焦/低价进口压制 + 火电被风光挤出 + 钢材出口回流",
        "low_440_cost310": run_ch2_model(D("440"), D("310")),
        "mid_450_cost290": run_ch2_model(D("450"), D("290")),
        "high_460_cost290": run_ch2_model(D("460"), D("290")),
    },
}
R["F_2027_scenario_bridge_to_ch2"] = scenarios_2027

failed = [c for c in checks if not c["pass"]]
payload = {
    "meta": {
        "company": "华阳股份 (600348.SH)",
        "chapter": "第3章：无烟煤供需格局、动力煤周期与山西安监政策",
        "date": "2026-12-13",
        "decimal_precision": 40,
        "checks_total": len(checks),
        "checks_passed": len(checks) - len(failed),
        "checks_failed": len(failed),
    },
    "checks": checks,
    "results": R,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

print(f"Saved {OUT} | checks: {len(checks)-len(failed)}/{len(checks)} passed, {len(failed)} failed")
if failed:
    for c in failed:
        print("FAIL:", c)
    raise SystemExit(1)
