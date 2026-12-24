#!/usr/bin/env python3
"""
中国天楹（000035.SZ）第一章 28 位 Decimal 零残差复算与校验脚本
主题：固废环卫基本盘穿透、东南亚 70.7% 现金牛与葡萄牙保险 Una Seguros 拆壳审计
冻结截面：2026-12-23 收盘价 4.05 元，法定总股本 2,388,032,769 股
输出：中国天楹_第一章固废东南亚与葡保拆壳复算_20261224.json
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
# 0. 冻结基准锚（与立项复算 JSON 对齐）
# ============================================================
base_date = "2026-12-23"
price_close = D("4.05")
shares_total = D("2388032769")
mv_yi = (price_close * shares_total) / E8
fx = {
    "USD/CNY": D("6.7081"),
    "HKD/CNY": D("0.85629"),
    "EUR/CNY": D("7.1768"),
    "SGD/CNY": D("5.1557"),
}
check_eq("总市值勾稽(亿元)", mv_yi, D("96.7153"), D("0.0001"))

# ============================================================
# 1. FY21–26H1 营业收入、成本、毛利（分行业 & 分地区，单位：元）
#    注：FY21 含西班牙 Urbaser（2021 年内出售交割）
# ============================================================
industry_data = {
    "FY21": {
        "total_rev": D("20592672101.63"),
        "items": {
            "城市环境服务": (D("9084059611.37"), D("7980615706.39")),
            "垃圾处理": (D("5713931813.13"), D("4688258473.19")),
            "水处理业务": (D("340798342.52"), D("273001915.56")),
            "工业废弃物处理": (D("1238500152.01"), D("974476350.87")),
            "环保设备及其他": (D("4215382182.60"), D("3766946384.98")),
        },
        "source": "20220331_2021年年度报告.pdf p.19-20",
    },
    "FY22": {
        "total_rev": D("6706701979.82"),
        "items": {
            "城市环卫服务": (D("897891077.76"), D("697632514.03")),
            "供电及垃圾处理服务": (D("1559235124.94"), D("958878871.25")),
            "提供建造服务": (D("2784624610.06"), D("2225645351.64")),
            "其他": (D("1464951167.06"), D("1509929409.70")),
        },
        "source": "20240430_2023年年度报告.pdf p.21-22 (2022比较口径)",
    },
    "FY23": {
        "total_rev": D("5323630811.01"),
        "items": {
            "城市环卫服务": (D("1061720866.86"), D("801382915.66")),
            "供电及垃圾处理服务": (D("2077434165.92"), D("1175396926.81")),
            "提供建造服务": (D("1091847440.66"), D("924472553.56")),
            "其他": (D("1092628337.57"), D("952807368.36")),
        },
        "source": "20240430_2023年年度报告.pdf p.21",
    },
    "FY24": {
        "total_rev": D("5667336235.45"),
        "items": {
            "供电及垃圾处理服务": (D("2447151041.47"), D("1278316364.21")),
            "提供建造服务": (D("1010600473.46"), D("835961229.46")),
            "城市环卫服务": (D("1045927076.26"), D("798227641.60")),
            "其他": (D("1163657644.26"), D("1092218411.29")),
        },
        "source": "20250429_2024年年度报告.pdf p.18-19",
    },
    "FY25": {
        "total_rev": D("5283464987.58"),
        "items": {
            "供电及垃圾处理服务": (D("2536202105.98"), D("1326377456.71")),
            "提供建造服务": (D("443033798.16"), D("448823034.99")),
            "城市环卫服务": (D("1017676487.63"), D("764307015.71")),
            "其他": (D("1286552595.81"), D("1202872166.18")),
        },
        "source": "20260429_2025年年度报告.pdf p.20-21",
    },
    "25H1_orig": {
        "total_rev": D("2576771813.52"),
        "items": {
            "供电及垃圾处理服务": (D("1313511929.98"), D("679457583.09")),
            "城市环卫服务": (D("511491201.89"), D("385727299.48")),
            "提供建造服务": (D("194905455.41"), D("172898885.34")),
            "保险及其他": (D("556863226.24"), D("542915170.70")),
        },
        "source": "20250822_2025年半年度报告.pdf p.15",
    },
    "25H1_restated": {
        "total_rev": D("2596514618.24"),
        "items": {
            "供电及垃圾处理服务": (D("1313511929.98"), D("679457583.09")),
            "城市环卫服务": (D("511491201.89"), D("385727299.48")),
            "提供建造服务": (D("194905455.41"), D("172898885.34")),
            "保险及其他": (D("576606030.96"), D("561766072.80")),
        },
        "source": "20260829_2026年半年度报告.pdf p.16 (CAS25重述; 保险及其他成本=总成本-前三项)",
    },
    "26H1": {
        "total_rev": D("2687304535.57"),
        "items": {
            "供电及垃圾处理服务": (D("1339331843.64"), D("650960595.96")),
            "城市环卫服务": (D("488255233.16"), D("358932546.85")),
            "提供建造服务": (D("277237392.70"), D("254822384.50")),
            "保险及其他": (D("582480066.07"), D("566067885.06")),
        },
        "source": "20260829_2026年半年度报告.pdf p.16",
    },
}

industry_summary = {}
for p, info in industry_data.items():
    sr = sum(v[0] for v in info["items"].values())
    sc = sum(v[1] for v in info["items"].values())
    sgp = sr - sc
    check_eq(f"分行业收入加总_{p}", sr, info["total_rev"], D("0.01"))
    industry_summary[p] = {
        "total_rev_yi": rf(sr / E8),
        "total_cost_yi": rf(sc / E8),
        "total_gp_yi": rf(sgp / E8),
        "total_gm_pct": rf(pct(sgp, sr), 2),
        "items": {},
    }
    for k, (rv, cv) in info["items"].items():
        gp = rv - cv
        industry_summary[p]["items"][k] = {
            "rev_yi": rf(rv / E8),
            "cost_yi": rf(cv / E8),
            "gp_yi": rf(gp / E8),
            "gm_pct": rf(pct(gp, rv), 2),
            "rev_share_pct": rf(pct(rv, sr), 2),
            "gp_share_pct": rf(pct(gp, sgp), 2) if sgp != 0 else 0.0,
        }

# 核对 25H1 CAS 25 重述对营业收入与营业成本的变动：仅落在“保险及其他”！
rev_diff_25h1 = D("2596514618.24") - D("2576771813.52")
cost_diff_25h1 = D("1799849840.71") - D("1780998938.61")
check_eq("25H1重述收入差额=保险及其他差额", rev_diff_25h1, D("576606030.96") - D("556863226.24"), D("0.01"))
check_eq("25H1重述成本差额=保险及其他差额", cost_diff_25h1, D("561766072.80") - D("542915170.70"), D("0.01"))
# 25H1 总成本交叉校验
check_eq("25H1重述成本合计校验", sum(v[1] for v in industry_data["25H1_restated"]["items"].values()), D("1799849840.71"), D("0.01"))
check_eq("26H1成本合计校验", sum(v[1] for v in industry_data["26H1"]["items"].values()), D("1830783412.37"), D("0.01"))

region_data = {
    "FY22": {
        "中国": (D("5036029136.55"), D("3597978310.50")),
        "亚洲及其他地区": (D("582501987.76"), D("582501987.76")),  # 22年河内未COD，按建造确认零毛利
        "欧洲": (D("1088170855.51"), D("1211605848.36")),
    },
    "FY23": {
        "中国": (D("3983725717.02"), D("2865576578.80")),
        "亚洲及其他地区": (D("587994417.93"), D("305122354.84")),
        "欧洲": (D("751910676.06"), D("683360830.75")),
    },
    "FY24": {
        "中国": (D("3980923685.28"), D("2725278016.28")),
        "亚洲及其他地区": (D("756815893.34"), D("350412221.22")),
        "欧洲": (D("929596656.83"), D("929033409.06")),
    },
    "FY25": {
        "中国": (D("3428699099.83"), D("2369381105.55")),
        "亚洲及其他地区": (D("776290622.05"), D("292757960.34")),
        "欧洲": (D("1078475265.70"), D("1080240607.70")),
    },
    "25H1_orig": {
        "中国": (D("1785200433.29"), D("1201208290.76")),
        "亚洲及其他地区": (D("275423427.82"), D("70483073.01")),
        "欧洲": (D("516147952.41"), D("509307574.84")),
    },
    "26H1": {
        "中国": (D("1791165480.78"), D("1205143075.40")),
        "亚洲及其他地区": (D("379113702.91"), D("111011303.06")),
        "欧洲": (D("517025351.88"), D("514629033.91")),
    },
}

region_summary = {}
for p, items in region_data.items():
    sr = sum(v[0] for v in items.values())
    sc = sum(v[1] for v in items.values())
    sgp = sr - sc
    check_eq(f"分地区收入=分行业收入_{p}", sr, industry_data[p]["total_rev"], D("0.01"))
    check_eq(f"分地区成本=分行业成本_{p}", sc, sum(v[1] for v in industry_data[p]["items"].values()), D("0.01"))
    region_summary[p] = {
        "total_rev_yi": rf(sr / E8),
        "total_gp_yi": rf(sgp / E8),
        "items": {},
    }
    for k, (rv, cv) in items.items():
        gp = rv - cv
        region_summary[p]["items"][k] = {
            "rev_yi": rf(rv / E8),
            "cost_yi": rf(cv / E8),
            "gp_yi": rf(gp / E8),
            "gm_pct": rf(pct(gp, rv), 2),
            "rev_share_pct": rf(pct(rv, sr), 2),
            "gp_share_pct": rf(pct(gp, sgp), 2),
        }

# 修正 26H1 p.17 错位同比列（亚洲及其他地区实际同比：营收+37.65%，成本+57.50%，毛利率-3.69pct）
asia_26h1_rev_yoy = (region_data["26H1"]["亚洲及其他地区"][0] / region_data["25H1_orig"]["亚洲及其他地区"][0] - D("1")) * D("100")
asia_26h1_cost_yoy = (region_data["26H1"]["亚洲及其他地区"][1] / region_data["25H1_orig"]["亚洲及其他地区"][1] - D("1")) * D("100")
asia_26h1_gm_chg = pct(region_data["26H1"]["亚洲及其他地区"][0] - region_data["26H1"]["亚洲及其他地区"][1], region_data["26H1"]["亚洲及其他地区"][0], 2) - \
                   pct(region_data["25H1_orig"]["亚洲及其他地区"][0] - region_data["25H1_orig"]["亚洲及其他地区"][1], region_data["25H1_orig"]["亚洲及其他地区"][0], 2)
check_eq("亚洲26H1营收同比(修正26H1 p.17错位)", asia_26h1_rev_yoy, D("37.65"), D("0.01"))
check_eq("亚洲26H1成本同比", asia_26h1_cost_yoy, D("57.50"), D("0.01"))
check_eq("亚洲26H1毛利率变动pct", asia_26h1_gm_chg, D("-3.69"), D("0.01"))

cn_26h1_rev_yoy = (region_data["26H1"]["中国"][0] / region_data["25H1_orig"]["中国"][0] - D("1")) * D("100")
cn_26h1_cost_yoy = (region_data["26H1"]["中国"][1] / region_data["25H1_orig"]["中国"][1] - D("1")) * D("100")
eu_26h1_rev_yoy = (region_data["26H1"]["欧洲"][0] / region_data["25H1_orig"]["欧洲"][0] - D("1")) * D("100")
eu_26h1_cost_yoy = (region_data["26H1"]["欧洲"][1] / region_data["25H1_orig"]["欧洲"][1] - D("1")) * D("100")
check_eq("中国26H1营收同比(修正错位)", cn_26h1_rev_yoy, D("0.33"), D("0.01"))
check_eq("中国26H1成本同比(修正错位)", cn_26h1_cost_yoy, D("0.33"), D("0.01"))
check_eq("欧洲26H1营收同比(对比25H1原口径)", eu_26h1_rev_yoy, D("0.17"), D("0.01"))
check_eq("欧洲26H1成本同比(对比25H1原口径)", eu_26h1_cost_yoy, D("1.04"), D("0.01"))
# 核验 26H1 p.16 显示欧洲上年同期营收 535,890,757.13 (重述后!)
eu_26h1_rev_yoy_restated = (D("517025351.88") / D("535890757.13") - D("1")) * D("100")
check_eq("欧洲26H1营收同比(对比25H1重述口径)", eu_26h1_rev_yoy_restated, D("-3.52"), D("0.01"))
# 核对 25H1 重述收入差额 +19,742,804.72 全部落在欧洲!
check_eq("25H1重述收入增量100%归属欧洲", D("535890757.13") - D("516147952.41"), rev_diff_25h1, D("0.01"))

# 校验：26H1 欧洲毛利率 & 亚洲占总毛利比重
eu_26h1_gp = region_data["26H1"]["欧洲"][0] - region_data["26H1"]["欧洲"][1]
asia_26h1_gp = region_data["26H1"]["亚洲及其他地区"][0] - region_data["26H1"]["亚洲及其他地区"][1]
tot_26h1_gp = D("2687304535.57") - D("1830783412.37")
check_eq("26H1欧洲毛利(亿元)", eu_26h1_gp / E8, D("0.0240"), D("0.0001"))
check_eq("26H1亚洲毛利占总毛利(%)", pct(asia_26h1_gp, tot_26h1_gp, 2), D("31.30"), D("0.02"))
check_eq("26H1供电及垃圾处理毛利占总毛利(%)", pct(D("1339331843.64") - D("650960595.96"), tot_26h1_gp, 2), D("80.37"), D("0.02"))

# ============================================================
# 2. FY21–26H1 垃圾焚烧运营指标与单吨综合收入/毛利测算
# ============================================================
ops = {
    "FY21": {"waste_wt": D("409"), "on_grid_yi_kwh": D("10.70"), "steam_wt": None, "rev": D("1559235124.94") if False else None},
    "FY22": {"waste_wt": D("491"), "on_grid_yi_kwh": D("13.60"), "steam_wt": None, "rev": D("1559235124.94"), "cost": D("958878871.25")},
    "FY23": {"waste_wt": D("705"), "on_grid_yi_kwh": D("19.07"), "steam_wt": D("61.30"), "rev": D("2077434165.92"), "cost": D("1175396926.81")},  # 24AR: 170万t +177.35% => 23约61.3万t
    "FY24": {"waste_wt": D("849"), "on_grid_yi_kwh": D("21.97"), "steam_wt": D("170.00"), "rev": D("2447151041.47"), "cost": D("1278316364.21")},
    "FY25": {"waste_wt": D("848.92"), "on_grid_yi_kwh": D("21.50"), "steam_wt": D("243.00"), "rev": D("2536202105.98"), "cost": D("1326377456.71")},
    "25H1": {"waste_wt": D("417"), "on_grid_yi_kwh": D("10.65"), "steam_wt": D("116.00"), "rev": D("1313511929.98"), "cost": D("679457583.09")},
    "26H1": {"waste_wt": D("426.41"), "on_grid_yi_kwh": D("11.23"), "steam_wt": D("108.00"), "rev": D("1339331843.64"), "cost": D("650960595.96")},
}
# 校验 2024 蒸汽同比 +177.35% 倒推 2023 蒸汽量
check_eq("2024蒸汽同比反推2023(万吨)", D("170") / D("2.7735"), D("61.29"), D("0.05"))
check_eq("2025蒸汽同比+43.5%校验", (D("243") / D("170") - D("1")) * D("100"), D("42.94"), D("0.60"))  # 官方取整 243 万吨称 +43.5%

ops_summary = {}
for p, d in ops.items():
    kwh_per_ton = (d["on_grid_yi_kwh"] * E8) / (d["waste_wt"] * E4)  # 度/吨
    row = {
        "waste_wt": rf(d["waste_wt"], 2),
        "on_grid_yi_kwh": rf(d["on_grid_yi_kwh"], 2),
        "steam_wt": rf(d["steam_wt"], 2) if d["steam_wt"] is not None else None,
        "on_grid_kwh_per_ton": rf(kwh_per_ton, 2),
    }
    if d.get("rev") is not None:
        rev_per_ton = d["rev"] / (d["waste_wt"] * E4)
        gp_per_ton = (d["rev"] - d["cost"]) / (d["waste_wt"] * E4)
        cost_per_ton = d["cost"] / (d["waste_wt"] * E4)
        row["rev_per_ton_yuan"] = rf(rev_per_ton, 2)
        row["cost_per_ton_yuan"] = rf(cost_per_ton, 2)
        row["gp_per_ton_yuan"] = rf(gp_per_ton, 2)
        row["rev_per_kwh_yuan"] = rf(d["rev"] / (d["on_grid_yi_kwh"] * E8), 4)
    ops_summary[p] = row

# 26H1 单吨成本下降验证（煤炭/折旧/维保优化 + 河内满产摊薄）
check_true("26H1单吨收入略降但单吨毛利创新高", ops_summary["26H1"]["gp_per_ton_yuan"] > ops_summary["25H1"]["gp_per_ton_yuan"],
           f"26H1={ops_summary['26H1']['gp_per_ton_yuan']} vs 25H1={ops_summary['25H1']['gp_per_ton_yuan']}")

# ============================================================
# 3. 报告分部（23-26H1：境内环保 / 境外环保 / 其他分部，单位：元）
# ============================================================
seg_reports = {
    "FY23": {
        "境内环保": {"rev": D("3995174947.04"), "ebt": D("474957462.63"), "assets": D("24989478776.13"), "liab": D("21207242647.38")},
        "境外环保": {"rev": D("615349335.73"), "ebt": D("162372645.27"), "assets": D("8567620322.60"), "liab": D("4572562934.26")},
        "其他分部": {"rev": D("713106528.24"), "ebt": D("271655842.95"), "assets": D("8147474423.00"), "liab": D("6825896427.97")},
        "抵销_ebt": D("-488649005.11"),
        "total_rev": D("5323630811.01"), "total_ebt": D("420336945.74"),
    },
    "FY24": {
        "境内环保": {"rev": D("3958539639.03"), "ebt": D("277726008.65"), "assets": D("27245117386.47"), "liab": D("22871410523.91")},
        "境外环保": {"rev": D("994203465.07"), "ebt": D("140708311.28"), "assets": D("8667972656.47"), "liab": D("4860664435.16")},
        "其他分部": {"rev": D("714593131.35"), "ebt": D("77291862.59"), "assets": D("5259070914.86"), "liab": D("2555948385.79")},
        "抵销_ebt": D("-35453930.44"),
        "total_rev": D("5667336235.45"), "total_ebt": D("460272252.08"),
    },
    "FY25": {
        "境内环保": {"rev": D("3394107709.75"), "ebt": D("640296777.98"), "assets": D("29751694512.14"), "liab": D("24327184540.97")},
        "境外环保": {"rev": D("1006467387.19"), "ebt": D("-75874171.60"), "assets": D("9862299292.05"), "liab": D("5911693691.55")},
        "其他分部": {"rev": D("882889890.64"), "ebt": D("245219811.57"), "assets": D("8840157740.76"), "liab": D("6944686419.49")},
        "抵销_ebt": D("-403178310.18"),
        "total_rev": D("5283464987.58"), "total_ebt": D("406464107.77"),
    },
    "26H1": {
        "境内环保": {"rev": D("1791510851.06"), "ebt": D("176079377.70"), "assets": D("31166054334.99"), "liab": D("25564307267.65")},
        "境外环保": {"rev": D("378768332.63"), "ebt": D("159485234.23"), "assets": D("9724457878.91"), "liab": D("5807500213.80")},
        "其他分部": {"rev": D("517025351.88"), "ebt": D("526710070.56"), "assets": D("7236777426.49"), "liab": D("5514277409.14")},
        "抵销_ebt": D("-563121128.67"),
        "total_rev": D("2687304535.57"), "total_ebt": D("299153553.82"),
    },
}

seg_summary = {}
for p, s in seg_reports.items():
    check_eq(f"报告分部收入闭环_{p}", s["境内环保"]["rev"] + s["境外环保"]["rev"] + s["其他分部"]["rev"], s["total_rev"], D("0.01"))
    check_eq(f"报告分部EBT闭环_{p}", s["境内环保"]["ebt"] + s["境外环保"]["ebt"] + s["其他分部"]["ebt"] + s["抵销_ebt"], s["total_ebt"], D("0.01"))
    seg_summary[p] = {
        k: {
            "rev_yi": rf(s[k]["rev"] / E8),
            "ebt_yi": rf(s[k]["ebt"] / E8),
            "ebt_margin_pct": rf(pct(s[k]["ebt"], s[k]["rev"]), 2),
            "assets_yi": rf(s[k]["assets"] / E8),
            "liab_yi": rf(s[k]["liab"] / E8),
            "debt_ratio_pct": rf(pct(s[k]["liab"], s[k]["assets"]), 2),
        } for k in ["境内环保", "境外环保", "其他分部"]
    }
    seg_summary[p]["抵销_ebt_yi"] = rf(s["抵销_ebt"] / E8)
    seg_summary[p]["total_ebt_yi"] = rf(s["total_ebt"] / E8)

# 26H1 其他分部扣除内部抵销后隐含外部净亏（含母公司费用与欧洲葡保/装备）
other_ex_elim_26h1 = seg_reports["26H1"]["其他分部"]["ebt"] + seg_reports["26H1"]["抵销_ebt"]
check_eq("26H1境外环保税前利润占比(%)", pct(seg_reports["26H1"]["境外环保"]["ebt"], seg_reports["26H1"]["total_ebt"], 2), D("53.31"), D("0.01"))
check_eq("26H1其他分部扣抵销后EBT(亿元)", other_ex_elim_26h1 / E8, D("-0.3641"), D("0.0001"))

# ============================================================
# 4. 核心子公司财务快照（单位：万元，源自 2024/2025/2026 担保公告及年报/半年报）
# ============================================================
subs = {
    "江苏天楹(100%)": {
        "FY23": {"assets": D("1823583.13"), "liab": D("1578376.66"), "equity": D("245206.47"), "rev": D("256886.08"), "np": D("33968.11")},
        "FY24": {"assets": D("1890341.65"), "liab": D("1609758.05"), "equity": D("280583.60"), "rev": D("262465.83"), "np": D("14792.97")},
        "25H1": {"assets": D("2004114.59"), "liab": D("1705391.41"), "equity": D("298723.18"), "rev": D("102941.91"), "np": D("11212.32")},
        "FY25": {"assets": D("1855151.29"), "liab": D("1524822.35"), "equity": D("330328.94"), "rev": D("246252.57"), "np": D("42915.53")},
        "26H1": {"assets": D("1667613.99"), "liab": D("1456137.52"), "equity": D("211476.47"), "rev": D("105560.35"), "np": D("11122.96")},
    },
    "江苏楹环(100%)": {
        "FY23": {"assets": D("88356.26"), "liab": D("36018.25"), "equity": D("52338.01"), "rev": D("104845.59"), "np": D("9800.23")},
        "FY24": {"assets": D("121676.20"), "liab": D("58631.80"), "equity": D("63044.40"), "rev": D("105812.54"), "np": D("11913.17")},
        "25H1": {"assets": D("137806.99"), "liab": D("69996.73"), "equity": D("67810.26"), "rev": D("52699.99"), "np": D("5119.03")},
        "FY25": {"assets": D("139037.12"), "liab": D("65693.52"), "equity": D("73343.60"), "rev": D("104844.05"), "np": D("10855.24")},
        "26H1": {"assets": D("139501.84"), "liab": D("61915.26"), "equity": D("77586.58"), "rev": D("48128.06"), "np": D("5652.37")},
    },
    "河内天禹(93.90%)": {
        "FY25": {"assets": D("342632.02"), "liab": D("303412.90"), "equity": D("39219.12"), "rev": D("61231.64"), "np": D("1721.29"), "ebitda": D("25547.56")},
    },
    "清化天禹(80.00%)": {
        "FY23": {"assets": D("42823.06"), "liab": D("42824.18"), "equity": D("-1.12"), "rev": D("0"), "np": D("0.46")},
        "FY24": {"assets": D("53953.50"), "liab": D("53955.05"), "equity": D("-1.55"), "rev": D("0"), "np": D("-0.48")},
        "FY25": {"assets": D("56658.43"), "liab": D("48184.17"), "equity": D("8474.26"), "rev": D("0"), "np": D("0")},
    },
    "富寿天禹(100%)": {
        "FY23": {"assets": D("36780.94"), "liab": D("32966.26"), "equity": D("3814.68"), "rev": D("0"), "np": D("0.31")},
    },
    "香港楹展(100%)": {
        "FY23": {"assets": D("749430.71"), "liab": D("388757.83"), "equity": D("360672.88"), "rev": D("68815.98"), "np": D("13824.08")},
        "FY24": {"assets": D("676614.30"), "liab": D("336068.92"), "equity": D("340545.37"), "rev": D("71554.34"), "np": D("-4695.52")},
        "FY25": {"assets": D("698075.02"), "liab": D("366875.88"), "equity": D("331199.14"), "rev": D("89485.76"), "np": D("10200.04")},
    },
    "宁夏天楹(95.00%)": {
        "FY23": {"assets": D("134283.29"), "liab": D("105379.14"), "equity": D("28904.15"), "rev": D("4019.18"), "np": D("-823.97")},
    },
}

subs_summary = {}
for name, pdict in subs.items():
    subs_summary[name] = {}
    for p, d in pdict.items():
        check_eq(f"{name}_{p}_资产=负债+权益", d["assets"], d["liab"] + d["equity"], D("0.02"))
        row = {
            "assets_yi": rf(d["assets"] / E4),
            "liab_yi": rf(d["liab"] / E4),
            "equity_yi": rf(d["equity"] / E4),
            "debt_ratio_pct": rf(pct(d["liab"], d["assets"]), 2),
            "rev_yi": rf(d["rev"] / E4),
            "np_yi": rf(d["np"] / E4),
            "np_margin_pct": rf(pct(d["np"], d["rev"]), 2) if d["rev"] > 0 else None,
        }
        if "ebitda" in d:
            row["ebitda_yi"] = rf(d["ebitda"] / E4)
            row["ebitda_margin_pct"] = rf(pct(d["ebitda"], d["rev"]), 2)
            row["da_plus_int_implied_yi"] = rf((d["ebitda"] - d["np"]) / E4)
        subs_summary[name][p] = row

# 校验江苏天楹 25YE -> 26H1 净资产下降 & 26H1 同比净利变动
js_eq_chg = (subs["江苏天楹(100%)"]["26H1"]["equity"] - subs["江苏天楹(100%)"]["FY25"]["equity"]) / E4
js_np_26h1_yoy = (subs["江苏天楹(100%)"]["26H1"]["np"] / subs["江苏天楹(100%)"]["25H1"]["np"] - D("1")) * D("100")
parent_inv_inc_26h1 = D("585016944.33") / E8
parent_ar_js_drop = (D("2088040178.86") - D("1265653530.88")) / E8
check_eq("江苏天楹25YE->26H1净资产变动(亿元)", js_eq_chg, D("-11.8852"), D("0.001"))
check_eq("江苏天楹26H1净利同比(%)", js_np_26h1_yoy, D("-0.80"), D("0.01"))
check_eq("母公司对江苏天楹其他应收款半年降幅(亿元)", parent_ar_js_drop, D("8.2239"), D("0.001"))
check_eq("河内天禹25YE资产负债率(%)", pct(subs["河内天禹(93.90%)"]["FY25"]["liab"], subs["河内天禹(93.90%)"]["FY25"]["assets"], 2), D("88.55"), D("0.01"))
check_eq("河内天禹FY25 EBITDA利润率(%)", pct(D("25547.56"), D("61231.64"), 2), D("41.72"), D("0.01"))
# 河内二期投资额折算（公告披露 2.20 亿美元，资本金 4,400 万美元）
hanoi2_total_usd_yi = D("2.20")
hanoi2_eq_usd_yi = D("0.44")
hanoi2_total_cny_yi = hanoi2_total_usd_yi * fx["USD/CNY"]
hanoi2_eq_cny_yi = hanoi2_eq_usd_yi * fx["USD/CNY"]
check_eq("河内二期总投折人民币(亿元,CFETS1223)", hanoi2_total_cny_yi, D("14.7578"), D("0.001"))
check_eq("河内二期资本金折人民币(亿元)", hanoi2_eq_cny_yi, D("2.9516"), D("0.001"))

# 少数股东损益变动校验（立项 JSON 锚：9M25 重述 0.1325 亿 -> 9M26 0.3389 亿；25H1 重述 0.0349 亿 -> 26H1 0.2156 亿）
nci_25h1 = D("3489955.89") / E8
nci_26h1 = D("21563304.66") / E8
nci_26h1_yoy = (nci_26h1 / nci_25h1 - D("1")) * D("100")
check_eq("26H1少数股东损益同比(%)", nci_26h1_yoy, D("517.87"), D("0.05"))
# 测算河内天禹 6.10% 少数股东份额占 FY25 仅 105 万，若 26H1 河内净利大增或华楹/国内非全资扭亏贡献
hanoi_nci_fy25 = (D("1721.29") * D("0.061")) / E4
check_eq("河内FY25少数股东净利(亿元)", hanoi_nci_fy25, D("0.0105"), D("0.0005"))

# ============================================================
# 5. 牡丹江项目提前终止回购案勾稽（单位：万元）
# ============================================================
mdj_items = {
    "机器设备": (D("33680.32"), D("2679.54"), D("31000.78")),
    "房屋建筑物": (D("28494.95"), D("1929.06"), D("26565.89")),
    "土地使用权": (D("2693.71"), D("296.31"), D("2397.40")),
    "存货": (D("12.50"), D("0"), D("12.50")),
    "其他经营性资产": (D("134.20"), D("71.90"), D("62.30")),
}
mdj_nbv_1130 = sum(v[2] for v in mdj_items.values())
mdj_orig = sum(v[0] for v in mdj_items.values())
for k, (o, dep, nbv) in mdj_items.items():
    check_eq(f"牡丹江_{k}_净值", o - dep, nbv, D("0.01"))
check_eq("牡丹江11-30账面净值合计(万元)", mdj_nbv_1130, D("60038.87"), D("0.01"))
mdj_price_tax_inc = D("58000.00")
mdj_hfs_gross_25ye = D("60026.375592")
mdj_impairment_25ye = D("6241.282199")
mdj_fv_25ye = D("53805.451055")
mdj_cost_sell = D("20.357662")
mdj_hfs_net_25ye = D("53785.093393")
check_eq("牡丹江持有待售净值勾稽(万元)", mdj_hfs_gross_25ye - mdj_impairment_25ye, mdj_hfs_net_25ye, D("0.01"))
check_eq("牡丹江公允值-处置费=净值(万元)", mdj_fv_25ye - mdj_cost_sell, mdj_hfs_net_25ye, D("0.01"))
implied_vat_rate = (mdj_price_tax_inc / mdj_fv_25ye - D("1")) * D("100")
check_true("牡丹江不含税公允价对应综合税率合理(~7.8%)", D("7.0") <= implied_vat_rate <= D("9.0"), f"rate={r(implied_vat_rate,2)}%")

# ============================================================
# 6. 葡萄牙保险 Una Seguros (B&I) 5 年环封资产负债与 CAS 25 拆解（单位：元）
# ============================================================
bni_bs = {
    "21YE": {
        "bond_inv": D("2848736634.84"), "fvtpl_mmf": D("226185672.97"), "sep_asset": D("10250474.47"),
        "c_reins": D("19236009.85"), "c_claims_pay": D("10119992.76"), "c_unearned": D("79184500.01"), "c_os_claims": D("198249333.44"),
        "nc_deposit": D("2100036657.40"), "nc_reserve": D("164526612.02"), "nc_sep_liab": D("10250474.47"),
    },
    "22YE": {
        "bond_inv": D("2766007053.76"), "fvtpl_mmf": D("307470901.18"), "sep_asset": D("6367864.67"),
        "c_reins": D("25463047.85"), "c_claims_pay": D("8208691.01"), "c_unearned": D("100318443.44"), "c_os_claims": D("257904759.19"),
        "nc_deposit": D("2680599085.45"), "nc_reserve": D("197119807.75"), "nc_sep_liab": D("6367864.67"),
    },
    "23YE": {
        "bond_inv": D("2728749010.65"), "fvtpl_mmf": D("389434372.31"), "sep_asset": D("7337524.77"),
        "c_reins": D("19131699.76"), "c_claims_pay": D("12607168.83"), "c_unearned": D("113235840.43"), "c_os_claims": D("321506168.02"),
        "nc_deposit": D("2350744230.93"), "nc_reserve": D("135986395.01"), "nc_sep_liab": D("7337524.77"),
    },
    "24YE": {
        "bond_inv": D("2207399729.19"), "fvtpl_mmf": D("337951452.01"), "sep_asset": D("7512914.36"),
        "c_reins": D("30832938.00"), "c_claims_pay": D("8120156.62"), "c_unearned": D("131676253.36"), "c_os_claims": D("352716902.32"),
        "nc_deposit": D("1685596323.17"), "nc_reserve": D("134311414.59"), "nc_sep_liab": D("7512914.36"),
    },
    "25YE_orig": {
        "bond_inv": D("2431994140.26"), "fvtpl_mmf": D("347590725.17"), "sep_asset": D("7432273.65"),
        "c_reins": D("28175027.50"), "c_claims_pay": D("5222730.84"), "c_unearned": D("195017136.85"), "c_os_claims": D("425788422.35"),
        "nc_deposit": D("1745380927.53"), "nc_reserve": D("152666751.22"), "nc_sep_liab": D("7432273.65"),
    },
    "26H1_cas25": {
        "bond_inv": D("2313687831.76"), "fvtpl_mmf": D("235741359.31"), "sep_asset": D("0"),
        "c_reins": D("17586235.20"), "c_claims_pay": D("4925684.25"), "c_unearned": D("241005846.43"), "c_os_claims": D("421870004.77"),
        "nc_deposit": D("0"), "nc_reserve": D("1923921903.79"), "nc_sep_liab": D("0"),
    },
}

bni_summary = {}
for p, d in bni_bs.items():
    inv_assets = d["bond_inv"] + d["fvtpl_mmf"] + d["sep_asset"]
    ins_liab = d["c_reins"] + d["c_claims_pay"] + d["c_unearned"] + d["c_os_claims"] + d["nc_deposit"] + d["nc_reserve"] + d["nc_sep_liab"]
    gap = inv_assets - ins_liab
    bni_summary[p] = {
        "bond_inv_yi": rf(d["bond_inv"] / E8),
        "fvtpl_mmf_yi": rf(d["fvtpl_mmf"] / E8),
        "sep_asset_yi": rf(d["sep_asset"] / E8),
        "total_inv_assets_yi": rf(inv_assets / E8),
        "cur_ins_liab_yi": rf((d["c_reins"] + d["c_claims_pay"] + d["c_unearned"] + d["c_os_claims"]) / E8),
        "nc_ins_liab_yi": rf((d["nc_deposit"] + d["nc_reserve"] + d["nc_sep_liab"]) / E8),
        "total_ins_liab_yi": rf(ins_liab / E8),
        "inv_minus_liab_yi": rf(gap / E8),
    }

# CAS 25 首次执行追溯调整闭合校验（2025-12-31 -> 2026-01-01，见 26H1 p.120-121）
cas25_asset_chg = D("32067826798.82") - D("32084341383.18")
cas25_liab_chg = D("21114168247.40") - D("20996249839.64")
cas25_eq_chg = D("10758535847.11") - D("10892968839.23")
cas25_oci_chg = D("-457646229.32") - D("-813827298.33")
cas25_re_chg = D("3095381967.32") - D("3585996028.45")
check_eq("CAS25资产负债变动勾稽净资产", cas25_asset_chg - cas25_liab_chg, cas25_eq_chg, D("0.01"))
check_eq("CAS25权益变动=OCI+未分配利润", cas25_oci_chg + cas25_re_chg, cas25_eq_chg, D("0.01"))
check_eq("CAS25资产变动=-933万流动-738万非流+19万现金", D("193908.31") - D("9326673.97") - D("7381818.70"), cas25_asset_chg, D("0.01"))
check_eq("CAS25负债变动=-1560万流负+1.3352亿非流负", D("-15601503.74") + D("133519911.50"), cas25_liab_chg, D("0.01"))

# 校验 2025-01-01 追溯未分配利润变动 vs 2026-01-01
re_adj_250101 = D("-458699442.64")
re_adj_260101 = D("-490614061.13")
check_eq("CAS25在FY25期间新增未分配利润影响(亿元)", (re_adj_260101 - re_adj_250101) / E8, D("-0.3191"), D("0.0001"))

# ============================================================
# 7. “两金”（应收账款 + 合同资产）账龄、组合与坏账转回破案
# ============================================================
ar_aging = {
    "24YE": {"1y": D("1512175921.91"), "1_2y": D("231217356.14"), "2_3y": D("860426377.14"), "3y+ ": D("46372695.89"), "total": D("2650192351.08")},
    "25YE": {"1y": D("1562232692.18"), "1_2y": D("119673581.03"), "2_3y": D("68755884.15"), "3y+ ": D("423170483.13"), "total": D("2173832640.49")},
    "26H1": {"1y": D("1621120579.21"), "1_2y": D("147050589.03"), "2_3y": D("67741658.76"), "3y+ ": D("435843288.90"), "total": D("2271756115.90")},
}
for p, d in ar_aging.items():
    check_eq(f"应收账龄加总_{p}", d["1y"] + d["1_2y"] + d["2_3y"] + d["3y+ "], d["total"], D("0.01"))

ar_combos = {
    "23YE": {"境外市政国企": (D("242591939.32"), D("12129596.97")), "境外私企": (D("900820417.43"), D("85240936.87")),
             "境内市政国企": (D("1186959635.23"), D("47517906.17")), "境内私企": (D("363401517.82"), D("44921222.16"))},
    "24YE": {"境外市政国企": (D("109721014.95"), D("5486050.75")), "境外私企": (D("873570580.00"), D("167756890.00")),
             "境内市政国企": (D("1476449970.67"), D("73822498.53")), "境内私企": (D("190450785.46"), D("50537703.45"))},
    "25YE": {"境外市政国企": (D("109215988.87"), D("5460799.44")), "境外私企": (D("406076283.00"), D("75494912.15")),
             "境内市政国企": (D("1463069303.38"), D("73153465.17")), "境内私企": (D("195471065.24"), D("38858384.89"))},
    "26H1": {"境外市政国企": (D("130806987.72"), D("6540349.39")), "境外私企": (D("400014796.56"), D("75114204.74")),
             "境内市政国企": (D("1483418553.42"), D("74170927.67")), "境内私企": (D("257515778.20"), D("54319914.36"))},
}
for p, cs in ar_combos.items():
    sr = sum(v[0] for v in cs.values())
    sb = sum(v[1] for v in cs.values())
    if p in ar_aging:
        check_eq(f"应收组合余额=账龄总额_{p}", sr, ar_aging[p]["total"], D("0.01"))
# 核心破案校验：24YE -> 25YE 境外私企应收锐减 4.6749 亿，坏账锐减 9,226.20 万!
overseas_priv_ar_drop = ar_combos["24YE"]["境外私企"][0] - ar_combos["25YE"]["境外私企"][0]
overseas_priv_bd_drop = ar_combos["24YE"]["境外私企"][1] - ar_combos["25YE"]["境外私企"][1]
fy25_ar_bd_net_reversal = D("128623381.57") - D("27380309.32")  # 转回 - 计提 = +1.0124 亿
check_eq("FY25应收坏账净转回(亿元)", fy25_ar_bd_net_reversal / E8, D("1.0124"), D("0.0001"))
check_eq("境外私企坏账锐减额(万元)", overseas_priv_bd_drop / E4, D("9226.20"), D("0.01"))
check_eq("境外私企坏账减少占FY25应收净转回比例(%)", pct(overseas_priv_bd_drop, fy25_ar_bd_net_reversal, 2), D("91.13"), D("0.05"))
# 客户一三年冻账校验
check_eq("客户一26H1计提率(%)", pct(D("74264664.00"), D("383023981.78"), 2), D("19.39"), D("0.01"))
check_eq("客户一占26H1三年以上应收比重(%)", pct(D("383023981.78"), ar_aging["26H1"]["3y+ "], 2), D("87.88"), D("0.02"))
# 26H1 “两金”合计（应收账款净额 + 合同资产净额）
two_gold_26h1 = (D("2061610719.74") + D("524691687.39")) / E8
check_eq("26H1两金净值合计(亿元)", two_gold_26h1, D("25.8630"), D("0.0001"))
# 26H1 合同资产余额与减值率
ca_gross_26h1 = D("552307039.36")
ca_bd_26h1 = D("27615351.97")
check_eq("26H1合同资产减值率(%)", pct(ca_bd_26h1, ca_gross_26h1, 2), D("5.00"), D("0.01"))

# ============================================================
# 8. 东南亚（河内天禹基盘）4×4 汇价×电价/处理费条件压力测试矩阵
#    基准：河内天禹 FY25 营收 6.1232 亿、EBITDA 2.5548 亿（41.72%）、
#          刚性折旧+财务费用 2.3826 亿、净利 0.1721 亿（假设约 60% 运营成本为 VND 本地固定，
#          电费/处理费 100% 随综合单价/汇率联动，仅作条件弹性演示，不设目标价、不赋主观概率）
# ============================================================
hanoi_rev0 = D("6.1232")
hanoi_ebitda0 = D("2.5548")
hanoi_opex0 = hanoi_rev0 - hanoi_ebitda0  # 3.5684 亿（假设 VND 本地运营成本）
hanoi_fixed_da_int = hanoi_ebitda0 - D("0.1721")  # 2.3827 亿（含美元/欧债利息）
usd_debt_share = D("0.70")  # 假设 70% 为硬通货/美元挂钩债务（参考 25AR 外币长借占比）

fx_shocks = [D("-0.15"), D("-0.05"), D("0.00"), D("0.05")]     # VND 相对 RMB/USD 贬升值
tariff_shocks = [D("-0.20"), D("-0.10"), D("0.00"), D("0.10")] # 综合电价/处理费/负荷变动

hanoi_matrix = []
for t_s in tariff_shocks:
    row = []
    for f_s in fx_shocks:
        # 简化假设：营收按 (1+t_s)*(1+f_s) 变动，本地opex随汇率(1+f_s)，硬通货利息约折旧+利息中的40%受反向汇率放大
        rev = hanoi_rev0 * (D("1") + t_s) * (D("1") + f_s)
        opex = hanoi_opex0 * (D("1") + f_s)
        ebitda = rev - opex
        # 刚性费用化部分: 近似原值 2.3827 亿；若 VND 贬值，本地收入换 RMB 缩小而 USD 利息不变
        int_fx_adj = hanoi_fixed_da_int * D("0.50") * (D("1") + usd_debt_share * (D("0") - f_s)) + hanoi_fixed_da_int * D("0.50")
        ebt = ebitda - int_fx_adj
        row.append({
            "tariff_shock_pct": rf(t_s * D("100"), 0),
            "fx_shock_pct": rf(f_s * D("100"), 0),
            "rev_yi": rf(rev, 2),
            "ebitda_yi": rf(ebitda, 2),
            "ebt_yi": rf(ebt, 2),
        })
    hanoi_matrix.append(row)

# 基准格（t=0, f=0）须精确等于 FY25 河内天禹现状
check_eq("河内矩阵基准格EBT=FY25净利(亿元)", D(str(hanoi_matrix[2][2]["ebt_yi"])), D("0.17"), D("0.01"))
check_eq("河内矩阵基准格EBITDA(亿元)", D(str(hanoi_matrix[2][2]["ebitda_yi"])), D("2.55"), D("0.01"))

# ============================================================
# 9. 汇总存量基盘边界（交接第 3/4 章，严格防双计）
# ============================================================
# 26H1 剔除“保险及其他”后纯实业收入 / 毛利轮廓
ex_ins_rev_26h1 = D("2687304535.57") - D("582480066.07")
ex_ins_gp_26h1 = tot_26h1_gp - (D("582480066.07") - D("566067885.06"))
check_eq("26H1剔保险及其他后实业毛利率(%)", pct(ex_ins_gp_26h1, ex_ins_rev_26h1, 2), D("39.91"), D("0.02"))
check_eq("26H1纯环保运营(供电垃圾+环卫)毛利占总毛利(%)",
         pct((D("1339331843.64") - D("650960595.96")) + (D("488255233.16") - D("358932546.85")), tot_26h1_gp, 2),
         D("95.46"), D("0.02"))

out = {
    "meta": {
        "company": "中国天楹（000035.SZ）",
        "chapter": "第1章：固废环卫基本盘穿透、东南亚70.7%现金牛与葡萄牙保险Una Seguros拆壳审计",
        "base_date": base_date,
        "price_close_yuan": rf(price_close, 2),
        "shares_total": int(shares_total),
        "mv_yi": rf(mv_yi, 4),
        "fx_cfets_20261223": {k: float(v) for k, v in fx.items()},
        "checks_passed": passed,
        "checks_failed": failed,
        "checks_total": passed + failed,
    },
    "industry_summary": industry_summary,
    "region_summary": region_summary,
    "ops_summary": ops_summary,
    "seg_summary": seg_summary,
    "subs_summary": subs_summary,
    "hanoi_phase2": {
        "cap_tpd": 1600, "mw": 45,
        "total_usd_yi": rf(hanoi2_total_usd_yi, 2), "eq_usd_yi": rf(hanoi2_eq_usd_yi, 2),
        "total_cny_yi": rf(hanoi2_total_cny_yi, 4), "eq_cny_yi": rf(hanoi2_eq_cny_yi, 4),
    },
    "mudanjiang_sale": {
        "nbv_20251130_wan": rf(mdj_nbv_1130, 2),
        "orig_20251130_wan": rf(mdj_orig, 2),
        "price_tax_inc_wan": rf(mdj_price_tax_inc, 2),
        "hfs_gross_25ye_wan": rf(mdj_hfs_gross_25ye, 2),
        "impairment_25ye_wan": rf(mdj_impairment_25ye, 2),
        "fv_ex_tax_25ye_wan": rf(mdj_fv_25ye, 2),
        "implied_vat_pct": rf(implied_vat_rate, 2),
    },
    "bni_una_seguros": {
        "balance_sheet_ring_fence": bni_summary,
        "cas25_transition_20260101_yi": {
            "asset_chg": rf(cas25_asset_chg / E8, 4),
            "liab_chg": rf(cas25_liab_chg / E8, 4),
            "eq_parent_chg": rf(cas25_eq_chg / E8, 4),
            "oci_chg": rf(cas25_oci_chg / E8, 4),
            "retained_earnings_chg": rf(cas25_re_chg / E8, 4),
            "re_adj_20250101": rf(re_adj_250101 / E8, 4),
            "fy25_incremental_re_chg": rf((re_adj_260101 - re_adj_250101) / E8, 4),
        },
    },
    "ar_and_contract_assets": {
        "aging_yi": {p: {k.strip(): rf(v / E8, 4) for k, v in d.items()} for p, d in ar_aging.items()},
        "combos_yi": {p: {k: {"gross": rf(v[0] / E8, 4), "bad_debt": rf(v[1] / E8, 4), "rate_pct": rf(pct(v[1], v[0]), 2)} for k, v in cs.items()} for p, cs in ar_combos.items()},
        "fy25_ar_bd_net_reversal_yi": rf(fy25_ar_bd_net_reversal / E8, 4),
        "overseas_priv_ar_drop_yi": rf(overseas_priv_ar_drop / E8, 4),
        "overseas_priv_bd_drop_wan": rf(overseas_priv_bd_drop / E4, 2),
        "cust1_26h1_gross_yi": rf(D("383023981.78") / E8, 4),
        "cust1_26h1_bd_wan": rf(D("74264664.00") / E4, 2),
        "cust1_share_of_3yplus_pct": rf(pct(D("383023981.78"), ar_aging["26H1"]["3y+ "], 2), 2),
    },
    "hanoi_sensitivity_4x4": hanoi_matrix,
    "handover_to_ch3_ch4": {
        "ex_ins_rev_26h1_yi": rf(ex_ins_rev_26h1 / E8, 4),
        "ex_ins_gp_26h1_yi": rf(ex_ins_gp_26h1 / E8, 4),
        "ex_ins_gm_26h1_pct": rf(pct(ex_ins_gp_26h1, ex_ins_rev_26h1, 2), 2),
        "core_env_gp_share_26h1_pct": rf(pct((D("1339331843.64") - D("650960595.96")) + (D("488255233.16") - D("358932546.85")), tot_26h1_gp, 2), 2),
        "asia_gp_share_26h1_pct": rf(pct(asia_26h1_gp, tot_26h1_gp, 2), 2),
        "eu_gp_26h1_yi": rf(eu_26h1_gp / E8, 4),
    },
    "checks": checks,
}

out_path = Path(__file__).with_name("中国天楹_第一章固废东南亚与葡保拆壳复算_20261224.json")
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"VERIFICATION COMPLETE: {passed}/{passed + failed} passed, {failed} failed")
print(f"Saved: {out_path}")
if failed > 0:
    raise SystemExit(1)
