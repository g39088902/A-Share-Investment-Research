#!/usr/bin/env python3
"""
山东黄金（600547.SH / 01787.HK）第一章深度研究全口径 28 位 Decimal 复算校验脚本

所有一手数据均严格取自 `山东黄金/原始资料/` 已归档 CNINFO / HKEXnews 官方 PDF 原件，
并与立项复算 JSON (`山东黄金_立项复算_20261227.json`) 做零漂移对齐校验。
"""

from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")
BASE_DIR = Path(__file__).resolve().parent
SETUP_JSON = BASE_DIR / "山东黄金_立项复算_20261227.json"
OUT_JSON = BASE_DIR / "山东黄金_第一章产能底座西岭整合与26Q3坍塌复算_20261227.json"

passed = 0
failed = 0
checks_log: list[dict[str, str]] = []


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.01")) -> None:
    global passed, failed
    diff = abs(actual - expected)
    ok = diff <= tol
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff}")
    checks_log.append(
        {
            "name": name,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
            "status": "PASS" if ok else "FAIL",
        }
    )


def q(val: Decimal, places: int = 2) -> str:
    fmt = "1" if places == 0 else "0." + "0" * places
    return str(val.quantize(D(fmt), rounding=ROUND_HALF_UP))


def main() -> None:
    setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))

    # =========================================================================
    # 0. 立项台账零漂移核对
    # =========================================================================
    check("立项_全A市值(亿)", D(setup["market_and_shares"]["mv_all_a_yi"]), D("1128.05"), D("0.01"))
    check("立项_全H市值(亿)", D(setup["market_and_shares"]["mv_all_h_cny_yi"]), D("655.42"), D("0.01"))
    check("立项_混合市值(亿)", D(setup["market_and_shares"]["mv_hybrid_yi"]), D("1025.99"), D("0.01"))
    check("立项_所持山金国际市值(亿)", D(setup["market_and_shares"]["shanjin_intl_000975"]["held_mv_yi"]), D("205.06"), D("0.01"))
    q3_s = setup["pnl_yi"]["26Q3_derived"]
    check("立项_26Q3归母(亿)", D(q3_s["np_attr"]), D("-3.63"), D("0.01"))
    check("立项_26Q3普通股归母(亿)", D(q3_s["np_attr"]) - D(q3_s["perp_int"]), D("-4.88"), D("0.01"))
    check("立项_26Q3单季ETR(%)", D(q3_s["tax"]) / D(q3_s["pbt"]) * D("100"), D("69.37"), D("0.05"))
    check("立项_26Q3少股占合并净利(%)", D(q3_s["mi_pnl"]) / D(q3_s["np_tot"]) * D("100"), D("172.89"), D("0.15"))
    check("立项_26Q3穿透含永续净债(亿)", D(setup["balance_sheet_yi"]["26Q3"]["net_debt_inc_perp"]), D("691.34"), D("0.01"))

    # =========================================================================
    # 1. 分产品与分部剥壳（FY24 / FY25 / 25H1 / 26H1，24AR p.18, 25AR p.267, 26H1 p.170/219）
    # =========================================================================
    products = {
        "FY24": {
            "self_gold": (D("25025859629.66"), D("13251305685.41")),
            "silver": (D("1223848041.08"), D("540289297.16")),
            "copper": (D("121243354.13"), D("38576580.82")),
            "iron": (D("29618148.95"), D("12937193.26")),
            "lead": (D("167500979.46"), D("86076163.11")),
            "zinc": (D("290095133.72"), D("151992701.22")),
            "ext_gold": (D("36764876679.69"), D("36381713723.39")),
            "gold_bar": (D("10341859199.72"), D("10153732903.59")),
            "other": (D("8278158128.28"), D("8092835562.08")),
            "official_tot": (D("82243059294.69"), D("68709459810.04")),
        },
        "FY25": {
            "self_gold": (D("38395834507.41"), D("18978317766.15")),
            "silver": (D("1358480377.49"), D("541675088.16")),
            "copper": (D("120419542.82"), D("53099135.79")),
            "iron": (D("33717317.71"), D("21900122.55")),
            "lead": (D("180051461.59"), D("82866732.49")),
            "zinc": (D("279011808.88"), D("159082380.58")),
            "ext_gold": (D("43193097874.88"), D("42846200728.25")),
            "gold_bar": (D("10376179655.23"), D("10139685996.35")),
            "other": (D("10187527335.17"), D("10017358649.01")),
            "official_tot": (D("104124319881.18"), D("82840186599.33")),
        },
        "25H1": {
            "self_gold": (D("17006208188.51"), D("8137269698.01")),
            "silver": (D("627654628.20"), D("230174402.73")),
            "copper": (D("49817290.57"), D("14868080.81")),
            "iron": (D("17084411.69"), D("7977053.31")),
            "lead": (D("80570762.60"), D("30842673.38")),
            "zinc": (D("143743672.49"), D("73394750.29")),
            "ext_gold": (D("28462651994.72"), D("28239950003.70")),
            "gold_bar": (D("4342804369.82"), D("4238911457.94")),
            "other": (D("5897072159.73"), D("5803250363.77")),
            "official_tot": (D("56627607478.33"), D("46776638483.94")),
        },
        "26H1": {
            "self_gold": (D("20558335077.59"), D("8979099580.69")),
            "silver": (D("1546744401.71"), D("496747088.74")),
            "copper": (D("38239200.99"), D("16030737.22")),
            "iron": (D("9974893.18"), D("3555033.56")),
            "lead": (D("87428125.79"), D("28080318.30")),
            "zinc": (D("178000111.55"), D("58027579.68")),
            "ext_gold": (D("17498262974.89"), D("17414191376.87")),
            "gold_bar": (D("8743175156.36"), D("8631361821.29")),
            "other": (D("4859101254.56"), D("4848011931.36")),
            "official_tot": (D("53519261196.62"), D("40475105467.71")),
        },
    }

    seg_summary = {}
    for pd_name, items in products.items():
        keys = ["self_gold", "silver", "copper", "iron", "lead", "zinc", "ext_gold", "gold_bar", "other"]
        sum_rev = sum(items[k][0] for k in keys)
        sum_cost = sum(items[k][1] for k in keys)
        check(f"{pd_name}主营分部收入加总闭合", sum_rev, items["official_tot"][0], D("0.01"))
        check(f"{pd_name}主营分部成本加总闭合", sum_cost, items["official_tot"][1], D("0.01"))

        mine_keys = ["self_gold", "silver", "copper", "iron", "lead", "zinc"]
        non_mine_keys = ["ext_gold", "gold_bar", "other"]
        mine_rev = sum(items[k][0] for k in mine_keys)
        mine_cost = sum(items[k][1] for k in mine_keys)
        mine_gp = mine_rev - mine_cost
        non_mine_rev = sum(items[k][0] for k in non_mine_keys)
        non_mine_cost = sum(items[k][1] for k in non_mine_keys)
        non_mine_gp = non_mine_rev - non_mine_cost
        tot_gp = sum_rev - sum_cost
        self_gp = items["self_gold"][0] - items["self_gold"][1]
        byprod_rev = mine_rev - items["self_gold"][0]
        byprod_cost = mine_cost - items["self_gold"][1]

        seg_summary[pd_name] = {
            "tot_rev_yi": q(sum_rev / YI, 2),
            "tot_cost_yi": q(sum_cost / YI, 2),
            "tot_gp_yi": q(tot_gp / YI, 2),
            "tot_gm_pct": q(tot_gp / sum_rev * D("100"), 2),
            "self_gold_rev_yi": q(items["self_gold"][0] / YI, 2),
            "self_gold_cost_yi": q(items["self_gold"][1] / YI, 2),
            "self_gold_gp_yi": q(self_gp / YI, 2),
            "self_gold_gm_pct": q(self_gp / items["self_gold"][0] * D("100"), 2),
            "self_gold_gp_share_pct": q(self_gp / tot_gp * D("100"), 2),
            "byprod_rev_yi": q(byprod_rev / YI, 2),
            "byprod_gp_yi": q((byprod_rev - byprod_cost) / YI, 2),
            "byprod_gm_pct": q((byprod_rev - byprod_cost) / byprod_rev * D("100"), 2),
            "mine_rev_yi": q(mine_rev / YI, 2),
            "mine_gp_yi": q(mine_gp / YI, 2),
            "mine_gm_pct": q(mine_gp / mine_rev * D("100"), 2),
            "mine_rev_share_pct": q(mine_rev / sum_rev * D("100"), 2),
            "mine_gp_share_pct": q(mine_gp / tot_gp * D("100"), 2),
            "non_mine_rev_yi": q(non_mine_rev / YI, 2),
            "non_mine_gp_yi": q(non_mine_gp / YI, 2),
            "non_mine_gm_pct": q(non_mine_gp / non_mine_rev * D("100"), 2),
            "non_mine_rev_share_pct": q(non_mine_rev / sum_rev * D("100"), 2),
            "non_mine_gp_share_pct": q(non_mine_gp / tot_gp * D("100"), 2),
        }

    check("FY24矿产品主营收入占比(%)", D(seg_summary["FY24"]["mine_rev_share_pct"]), D("32.66"), D("0.01"))
    check("FY24矿产品主营毛利占比(%)", D(seg_summary["FY24"]["mine_gp_share_pct"]), D("94.41"), D("0.01"))
    check("FY24自产金毛利率(%)", D(seg_summary["FY24"]["self_gold_gm_pct"]), D("47.05"), D("0.01"))
    check("FY25矿产品主营收入占比(%)", D(seg_summary["FY25"]["mine_rev_share_pct"]), D("38.77"), D("0.01"))
    check("FY25矿产品主营毛利占比(%)", D(seg_summary["FY25"]["mine_gp_share_pct"]), D("96.46"), D("0.01"))
    check("FY25非矿流水收入占比(%)", D(seg_summary["FY25"]["non_mine_rev_share_pct"]), D("61.23"), D("0.01"))
    check("FY25非矿流水毛利占比(%)", D(seg_summary["FY25"]["non_mine_gp_share_pct"]), D("3.54"), D("0.01"))
    check("25H1矿产品主营收入占比(%)", D(seg_summary["25H1"]["mine_rev_share_pct"]), D("31.65"), D("0.01"))
    check("25H1矿产品主营毛利占比(%)", D(seg_summary["25H1"]["mine_gp_share_pct"]), D("95.74"), D("0.01"))
    check("26H1矿产品主营收入占比(%)", D(seg_summary["26H1"]["mine_rev_share_pct"]), D("41.89"), D("0.01"))
    check("26H1矿产品主营毛利占比(%)", D(seg_summary["26H1"]["mine_gp_share_pct"]), D("98.41"), D("0.01"))
    check("26H1非矿流水收入占比(%)", D(seg_summary["26H1"]["non_mine_rev_share_pct"]), D("58.11"), D("0.01"))
    check("26H1非矿流水毛利占比(%)", D(seg_summary["26H1"]["non_mine_gp_share_pct"]), D("1.59"), D("0.01"))

    # 自产金单位售价与单位成本跨期校验 (FY24 45240.75kg, FY25 48385.99kg, 26H1 19960kg)
    fy24_px_g = products["FY24"]["self_gold"][0] / D("45240750")
    fy24_cost_g = products["FY24"]["self_gold"][1] / D("45240750")
    fy25_px_g = products["FY25"]["self_gold"][0] / D("48385990")
    fy25_cost_g = products["FY25"]["self_gold"][1] / D("48385990")
    h1_26_px_g = products["26H1"]["self_gold"][0] / D("19960000")
    h1_26_cost_g = products["26H1"]["self_gold"][1] / D("19960000")
    check("FY24自产金克售价(元/克)", fy24_px_g, D("553.17"), D("0.02"))
    check("FY24自产金克成本(元/克)", fy24_cost_g, D("292.91"), D("0.02"))
    check("FY25自产金克售价(元/克)", fy25_px_g, D("793.53"), D("0.02"))
    check("FY25自产金克成本(元/克)", fy25_cost_g, D("392.23"), D("0.02"))
    check("26H1自产金克售价(元/克)", h1_26_px_g, D("1029.98"), D("0.02"))
    check("26H1自产金克成本(元/克)", h1_26_cost_g, D("449.85"), D("0.02"))
    check("FY24->26H1克成本累计涨幅(%)", (h1_26_cost_g / fy24_cost_g - D("1")) * D("100"), D("53.58"), D("0.02"))

    # 26H1 合同分解贸易亏损验证 (26H1 p.170)
    trade_26h1_rev = D("4523822617.98")
    trade_26h1_cost = D("4551379770.24")
    trade_26h1_gp = trade_26h1_rev - trade_26h1_cost
    check("26H1贸易业务毛利润(亿)", trade_26h1_gp / YI, D("-0.28"), D("0.01"))
    check("26H1贸易业务毛利率(%)", trade_26h1_gp / trade_26h1_rev * D("100"), D("-0.61"), D("0.01"))

    # 26H1 矿产银单品暴涨贡献
    ag_26h1_rev, ag_26h1_cost = products["26H1"]["silver"]
    ag_25h1_rev, _ = products["25H1"]["silver"]
    check("26H1矿产银毛利率(%)", (ag_26h1_rev - ag_26h1_cost) / ag_26h1_rev * D("100"), D("67.88"), D("0.01"))
    check("26H1矿产银收入同比(%)", (ag_26h1_rev / ag_25h1_rev - D("1")) * D("100"), D("146.43"), D("0.02"))

    # =========================================================================
    # 2. 核心子公司与“空壳流水/失血平台”ROA & 剥壳纯矿山 ROIC 重算
    # =========================================================================
    subs_25_26h1 = {
        "莱州公司": {"a25": D("4749843.33"), "e25": D("619475.75"), "r25": D("905512.15"), "op25": D("214602.22"), "np25": D("138313.39"),
                    "a26": D("4775095.62"), "e26": D("658348.61"), "r26": D("351155.82"), "op26": D("52994.22"), "np26": D("38872.86")},
        "玲珑公司": {"a25": D("689618.49"), "e25": D("251546.37"), "r25": D("158380.20"), "op25": D("18328.77"), "np25": D("18449.78"),
                    "a26": D("700646.58"), "e26": D("249671.96"), "r26": D("51769.53"), "op26": D("-1489.99"), "np26": D("-1939.01")},
        "金洲矿业": {"a25": D("201835.07"), "e25": D("184634.17"), "r25": D("107391.61"), "op25": D("51726.50"), "np25": D("39558.31"),
                    "a26": D("237504.51"), "e26": D("216293.83"), "r26": D("73213.37"), "op26": D("43150.11"), "np26": D("31685.88")},
        "鑫汇公司": {"a25": D("366185.83"), "e25": D("191792.77"), "r25": D("52815.27"), "op25": D("6983.33"), "np25": D("6140.00"),
                    "a26": D("355386.19"), "e26": D("194016.24"), "r26": D("28253.23"), "op26": D("2583.55"), "np26": D("2218.51")},
        "蓬莱矿业": {"a25": D("301419.22"), "e25": D("38460.67"), "r25": D("22582.70"), "op25": D("-16803.63"), "np25": D("-12525.31"),
                    "a26": D("308249.13"), "e26": D("32521.53"), "r26": D("5712.68"), "op26": D("-5940.07"), "np26": D("-5939.14")},
        "西和中宝": {"a25": D("238883.95"), "e25": D("152211.82"), "r25": D("80267.43"), "op25": D("28101.60"), "np25": D("26985.92"),
                    "a26": D("244860.30"), "e26": D("168194.67"), "r26": D("45318.21"), "op26": D("18774.14"), "np26": D("15899.28")},
        "恒兴黄金": {"a25": D("399549.20"), "e25": D("301284.45"), "r25": D("170116.69"), "op25": D("42812.17"), "np25": D("36408.22"),
                    "a26": D("426237.16"), "e26": D("343729.47"), "r26": D("102307.50"), "op26": D("49018.78"), "np26": D("41054.75")},
        "香港公司": {"a25": D("2216697.87"), "e25": D("788740.85"), "r25": D("989477.05"), "op25": D("419642.57"), "np25": D("232176.19"),
                    "a26": D("2142806.02"), "e26": D("975131.43"), "r26": D("750896.74"), "op26": D("339055.29"), "np26": D("214867.62")},
        "山金国际": {"a25": D("2486841.94"), "e25": D("1920863.60"), "r25": D("1709860.50"), "op25": D("243852.78"), "np25": D("186695.39"),
                    "a26": D("2867551.96"), "e26": D("2019841.89"), "r26": D("965902.94"), "op26": D("329391.83"), "np26": D("251208.24")},
        "冶炼公司": {"a25": D("553389.55"), "e25": D("84055.21"), "r25": D("6003481.68"), "op25": D("3176.12"), "np25": D("2813.84"),
                    "a26": D("587027.02"), "e26": D("85579.15"), "r26": D("2629567.04"), "op26": D("1720.54"), "np26": D("1279.75")},
        "山金金控": {"a25": D("1533737.09"), "e25": D("89621.34"), "r25": D("1587874.99"), "op25": D("-141013.93"), "np25": D("-109459.82"),
                    "a26": D("1663077.20"), "e26": D("18819.63"), "r26": D("932194.67"), "op26": D("-87997.39"), "np26": D("-70801.71")},
    }

    subs_metrics = {}
    for name, s in subs_25_26h1.items():
        roa_25 = s["np25"] / s["a25"] * D("100")
        roa_26h1_ann = (s["np26"] * D("2")) / s["a26"] * D("100")
        npm_25 = s["np25"] / s["r25"] * D("100")
        npm_26 = s["np26"] / s["r26"] * D("100")
        lev_26 = (s["a26"] - s["e26"]) / s["a26"] * D("100")
        subs_metrics[name] = {
            "a25_yi": q(s["a25"] / WAN, 2), "e25_yi": q(s["e25"] / WAN, 2), "np25_yi": q(s["np25"] / WAN, 2), "roa_25_pct": q(roa_25, 2),
            "a26_yi": q(s["a26"] / WAN, 2), "e26_yi": q(s["e26"] / WAN, 2), "np26_yi": q(s["np26"] / WAN, 2), "roa_26_ann_pct": q(roa_26h1_ann, 2),
            "r25_yi": q(s["r25"] / WAN, 2), "r26_yi": q(s["r26"] / WAN, 2),
            "npm_25_pct": q(npm_25, 3), "npm_26_pct": q(npm_26, 3), "lev_26_pct": q(lev_26, 2),
        }

    check("冶炼公司FY25营收(亿)", D(subs_metrics["冶炼公司"]["r25_yi"]), D("600.35"), D("0.01"))
    check("冶炼公司FY25营收占合并(%)", D(subs_metrics["冶炼公司"]["r25_yi"]) / D("1042.87") * D("100"), D("57.57"), D("0.02"))
    check("冶炼公司FY25净利率(%)", D(subs_metrics["冶炼公司"]["npm_25_pct"]), D("0.047"), D("0.001"))
    check("冶炼公司26H1净利率(%)", D(subs_metrics["冶炼公司"]["npm_26_pct"]), D("0.049"), D("0.001"))
    check("山金金控26H1净资产(亿)", subs_25_26h1["山金金控"]["e26"] / WAN, D("1.88"), D("0.01"))
    check("山金金控26H1资产负债率(%)", D(subs_metrics["山金金控"]["lev_26_pct"]), D("98.87"), D("0.01"))
    check("莱州公司FY25_ROA(%)", D(subs_metrics["莱州公司"]["roa_25_pct"]), D("2.91"), D("0.01"))
    check("莱州公司26H1年化ROA(%)", D(subs_metrics["莱州公司"]["roa_26_ann_pct"]), D("1.63"), D("0.01"))
    check("莱州公司26H1年化净利较FY25降幅(%)", (D(subs_metrics["莱州公司"]["np26_yi"]) * D("2") / D(subs_metrics["莱州公司"]["np25_yi"]) - D("1")) * D("100"), D("-43.79"), D("0.05"))
    check("香港公司26H1年化ROA(%)", D(subs_metrics["香港公司"]["roa_26_ann_pct"]), D("20.05"), D("0.01"))
    check("山金国际26H1年化ROA(%)", D(subs_metrics["山金国际"]["roa_26_ann_pct"]), D("17.52"), D("0.01"))
    check("金洲矿业26H1年化ROA(%)", D(subs_metrics["金洲矿业"]["roa_26_ann_pct"]), D("26.68"), D("0.01"))
    check("恒兴黄金26H1年化ROA(%)", D(subs_metrics["恒兴黄金"]["roa_26_ann_pct"]), D("19.26"), D("0.01"))
    check("西和中宝26H1年化ROA(%)", D(subs_metrics["西和中宝"]["roa_26_ann_pct"]), D("12.99"), D("0.01"))

    # ROIC 重算 (FY24 / FY25 / 26H1年化)
    bs_raw = {
        "24YE": {"eq_tot": D("58570022261.59") / YI, "ib_debt": D(setup["balance_sheet_yi"]["24YE"]["ib_debt_ex_perp"]),
                 "cash": D("11077274906.35") / YI, "tfa": D("3749373193.21") / YI, "onfa": D("4481600576.61") / YI,
                 "lti_finco": D("1085216501.95") / YI, "lti_shaling": D("1437748626.05") / YI,
                 "cip": D("10604445075.41") / YI, "tfl": D("864631222.45") / YI},
        "25YE": {"eq_tot": D("64379633312.38") / YI, "ib_debt": D(setup["balance_sheet_yi"]["25YE"]["ib_debt_ex_perp"]),
                 "cash": D("17491068240.14") / YI, "tfa": D("2593509746.86") / YI, "onfa": D("3281775250.31") / YI,
                 "lti_finco": D("1091189411.48") / YI, "lti_shaling": D("1509263769.30") / YI,
                 "cip": D("6642718850.94") / YI, "tfl": D("31034491.69") / YI},
        "26H1": {"eq_tot": D("67655244891.41") / YI, "ib_debt": D(setup["balance_sheet_yi"]["26H1"]["ib_debt_ex_perp"]),
                 "cash": D("17326046476.04") / YI, "tfa": D("2681433494.51") / YI, "onfa": D("2451928318.63") / YI,
                 "lti_finco": D("1106802902.18") / YI, "lti_shaling": D("1507231633.11") / YI,
                 "cip": D("10069087274.66") / YI, "tfl": D("26737930.89") / YI},
    }
    for k, v in bs_raw.items():
        v["ic_total"] = v["eq_tot"] + v["ib_debt"] - v["cash"]
        v["fin_cap"] = v["tfa"] + v["onfa"] + v["lti_finco"] - v["tfl"]
        v["non_prod_cap"] = v["fin_cap"] + v["cip"] + v["lti_shaling"]
        v["ic_ex_fin"] = v["ic_total"] - v["fin_cap"]
        v["ic_prod_only"] = v["ic_total"] - v["non_prod_cap"]

    check("24YE合并总投资资本IC(亿)", bs_raw["24YE"]["ic_total"], D("1113.95"), D("0.02"))
    check("25YE合并总投资资本IC(亿)", bs_raw["25YE"]["ic_total"], D("1124.52"), D("0.02"))
    check("26H1合并总投资资本IC(亿)", bs_raw["26H1"]["ic_total"], D("1175.97"), D("0.02"))

    # FY24 ROIC (使用24YE期末IC，加回公允价值变动-2.53亿及衍生/投资拖累-1.75亿近似非矿金融影响)
    ebit_rep_24 = D("56.8219577973") + D("20.7445263094")
    etr_24 = D("12.4306169745") / D("56.8219577973")
    nopat_rep_24 = ebit_rep_24 * (D("1") - etr_24)
    roic_rep_24 = nopat_rep_24 / bs_raw["24YE"]["ic_total"] * D("100")
    ebit_ex_fin_24 = ebit_rep_24 + D("2.5289234740") + D("1.7498741011") - D("0.3557567843")
    nopat_ex_fin_24 = ebit_ex_fin_24 * (D("1") - etr_24)
    roic_ex_fin_24 = nopat_ex_fin_24 / bs_raw["24YE"]["ic_ex_fin"] * D("100")
    roic_prod_24 = nopat_ex_fin_24 / bs_raw["24YE"]["ic_prod_only"] * D("100")

    check("FY24合并表观ROIC_期末IC(%)", roic_rep_24, D("5.44"), D("0.02"))
    check("FY24剥离金融纯矿业ROIC_期末IC(%)", roic_ex_fin_24, D("6.19"), D("0.02"))
    check("FY24纯在产矿山ROIC_期末IC(%)", roic_prod_24, D("7.00"), D("0.02"))

    roic_periods = {
        "FY25": {"ebit_rep": D("90.8870797047") + D("19.3082509104"), "etr": D("24.6181431739") / D("90.8870797047"),
                 "ic_avg": (bs_raw["24YE"]["ic_total"] + bs_raw["25YE"]["ic_total"]) / D("2"),
                 "ic_ex_fin_avg": (bs_raw["24YE"]["ic_ex_fin"] + bs_raw["25YE"]["ic_ex_fin"]) / D("2"),
                 "ic_prod_avg": (bs_raw["24YE"]["ic_prod_only"] + bs_raw["25YE"]["ic_prod_only"]) / D("2"),
                 "jk_op_loss": D("14.101393"), "smelt_op": D("0.317612"), "finco_inc": D("0.317848")},
        "26H1_ann": {"ebit_rep": D("81.5609671796") + D("8.6972528521"), "etr": D("24.2408320278") / D("81.5609671796"),
                     "ic_avg": (bs_raw["25YE"]["ic_total"] + bs_raw["26H1"]["ic_total"]) / D("2"),
                     "ic_ex_fin_avg": (bs_raw["25YE"]["ic_ex_fin"] + bs_raw["26H1"]["ic_ex_fin"]) / D("2"),
                     "ic_prod_avg": (bs_raw["25YE"]["ic_prod_only"] + bs_raw["26H1"]["ic_prod_only"]) / D("2"),
                     "jk_op_loss": D("8.799739"), "smelt_op": D("0.172054"), "finco_inc": D("0.156135")},
    }
    nopat_rep_25 = roic_periods["FY25"]["ebit_rep"] * (D("1") - roic_periods["FY25"]["etr"])
    roic_rep_25 = nopat_rep_25 / roic_periods["FY25"]["ic_avg"] * D("100")
    ebit_mine_25 = roic_periods["FY25"]["ebit_rep"] + roic_periods["FY25"]["jk_op_loss"] - roic_periods["FY25"]["smelt_op"] - roic_periods["FY25"]["finco_inc"]
    nopat_mine_25 = ebit_mine_25 * (D("1") - roic_periods["FY25"]["etr"])
    roic_mine_25 = nopat_mine_25 / roic_periods["FY25"]["ic_ex_fin_avg"] * D("100")
    roic_prod_25 = nopat_mine_25 / roic_periods["FY25"]["ic_prod_avg"] * D("100")

    nopat_rep_26h1_ann = roic_periods["26H1_ann"]["ebit_rep"] * (D("1") - roic_periods["26H1_ann"]["etr"]) * D("2")
    roic_rep_26h1_ann = nopat_rep_26h1_ann / roic_periods["26H1_ann"]["ic_avg"] * D("100")
    ebit_mine_26h1 = roic_periods["26H1_ann"]["ebit_rep"] + roic_periods["26H1_ann"]["jk_op_loss"] - roic_periods["26H1_ann"]["smelt_op"] - roic_periods["26H1_ann"]["finco_inc"]
    nopat_mine_26h1_ann = ebit_mine_26h1 * (D("1") - roic_periods["26H1_ann"]["etr"]) * D("2")
    roic_mine_26h1_ann = nopat_mine_26h1_ann / roic_periods["26H1_ann"]["ic_ex_fin_avg"] * D("100")
    roic_prod_26h1_ann = nopat_mine_26h1_ann / roic_periods["26H1_ann"]["ic_prod_avg"] * D("100")

    check("FY25合并表观ROIC(%)", roic_rep_25, D("7.18"), D("0.02"))
    check("FY25剥离金融纯矿业ROIC(%)", roic_mine_25, D("8.64"), D("0.02"))
    check("FY25纯在产矿山ROIC_再扣CIP与纱岭(%)", roic_prod_25, D("9.58"), D("0.02"))
    check("26H1年化合并表观ROIC(%)", roic_rep_26h1_ann, D("11.03"), D("0.02"))
    check("26H1年化剥离金融纯矿业ROIC(%)", roic_mine_26h1_ann, D("12.80"), D("0.02"))
    check("26H1年化纯在产矿山ROIC_再扣CIP与纱岭(%)", roic_prod_26h1_ann, D("14.07"), D("0.02"))

    # =========================================================================
    # 3. 20 座在产矿山 + 储备矿权全景台账闭环 (24AR p.16-17, 25AR p.15-16, 25-32)
    # =========================================================================
    mines_25 = [
        ("三山岛金矿", "胶东本部", D("1.00"), D("6917"), D("7171"), D("7171"), D("180.04"), D("3.81"), D("686.62"), D("686.62"), D("340.29"), D("340.29"), D("6.19"), D("18.16")),
        ("焦家金矿", "胶东本部", D("1.00"), D("6001"), D("5550"), D("5550"), D("94.72"), D("3.34"), D("316.78"), D("316.78"), D("72.74"), D("72.74"), D("4.00"), D("4.00")),
        ("新城金矿", "胶东本部", D("1.00"), D("5651"), D("4700"), D("4700"), D("58.00"), D("3.37"), D("195.72"), D("195.72"), D("56.37"), D("56.37"), D("18.61"), D("6.46")),
        ("玲珑金矿", "胶东本部", D("1.00"), D("2071"), D("2219"), D("2219"), D("54.16"), D("2.86"), D("154.65"), D("154.65"), D("12.39"), D("12.39"), D("6.35"), D("5.16")),
        ("金洲公司", "胶东本部", D("1.00"), D("1400"), D("1469"), D("1469"), D("2.82"), D("4.88"), D("13.76"), D("13.76"), D("3.60"), D("3.60"), D("21.62"), D("5.05")),
        ("鑫汇公司", "胶东本部", D("1.00"), D("917"), D("701"), D("701"), D("9.29"), D("3.60"), D("33.47"), D("33.47"), D("19.90"), D("19.90"), D("17.90"), D("17.80")),
        ("沂南金矿", "山东本部", D("1.00"), D("410"), D("390"), D("390"), D("5.80"), D("1.54"), D("8.90"), D("8.90"), D("2.20"), D("2.20"), D("8.76"), D("2.79")),
        ("莱西公司", "胶东本部", D("1.00"), D("420"), D("318"), D("318"), D("2.47"), D("2.00"), D("4.96"), D("4.96"), D("1.69"), D("1.69"), D("3.71"), D("2.96")),
        ("蓬莱矿业", "胶东本部", D("1.00"), D("346"), D("300"), D("300"), D("4.56"), D("6.02"), D("27.44"), D("27.44"), D("7.15"), D("7.15"), D("5.93"), D("2.99")),
        ("归来庄矿业", "山东本部", D("0.7065"), D("645"), D("810"), D("572"), D("2.25"), D("3.46"), D("7.79"), D("5.50"), D("1.06"), D("0.75"), D("1.69"), D("0.66")),
        ("新疆金川", "省外本部", D("1.00"), D("2304"), D("2355"), D("2355"), D("36.51"), D("0.93"), D("33.78"), D("33.78"), D("12.27"), D("12.27"), D("3.58"), D("3.32")),
        ("赤峰柴矿", "省外本部", D("0.7352"), D("1545"), D("1161"), D("853"), D("1.70"), D("3.02"), D("5.14"), D("3.78"), D("2.84"), D("2.08"), D("4.04"), D("1.71")),
        ("西和中宝", "省外本部", D("0.70"), D("1211"), D("1057"), D("740"), D("13.14"), D("2.25"), D("29.55"), D("20.69"), D("11.82"), D("8.27"), D("29.38"), D("20.22")),
        ("内蒙昶泰", "省外本部", D("0.70"), D("219"), D("300"), D("210"), D("4.91"), D("4.46"), D("21.92"), D("15.34"), D("3.56"), D("2.49"), D("18.61"), D("5.82")),
        ("福建源鑫", "省外本部", D("0.9031"), D("224"), D("173"), D("156"), D("0.38"), D("6.42"), D("2.44"), D("2.20"), D("0.84"), D("0.76"), D("0.78"), D("1.00")),
        ("贝拉德罗(50%并表)", "境外本部", D("0.50"), D("7853"), D("7157"), D("7157"), D("228.69"), D("0.64"), D("129.08"), D("64.54"), D("86.16"), D("43.08"), D("0"), D("0")),
        ("卡蒂诺纳穆蒂尼", "境外本部", D("0.85"), D("0"), D("5424"), D("4610"), D("258.69"), D("0.93"), D("240.05"), D("204.04"), D("170.85"), D("145.22"), D("0"), D("0")),
    ]
    reserves_only_core = [
        ("甘肃金舜(在建/待产)", "省外本部", D("0.60"), D("0"), D("0"), D("0"), D("17.33"), D("3.17"), D("54.85"), D("42.05"), D("10.29"), D("6.17")),
        ("莱州汇金纱岭(参股)", "胶东参股", D("0.39"), D("0"), D("0"), D("0"), D("0"), D("2.77"), D("372.06"), D("145.10"), D("0"), D("0")),
    ]
    sj_mines = [
        ("青海大柴旦", D("0.2600"), D("3505"), D("3126"), D("813"), D("19.48"), D("4.33"), D("84.36"), D("75.92"), D("42.09"), D("10.94")),
        ("黑河洛克", D("0.2889"), D("2209"), D("2261"), D("653"), D("3.03"), D("4.55"), D("13.79"), D("13.79"), D("6.17"), D("1.78")),
        ("吉林板庙子", D("0.2745"), D("2324"), D("2251"), D("618"), D("6.54"), D("3.26"), D("21.32"), D("20.26"), D("9.66"), D("2.65")),
        ("华盛金矿(待复产)", D("0.1733"), D("0"), D("0"), D("0"), D("16.71"), D("1.71"), D("28.49"), D("17.09"), D("24.36"), D("4.22")),
        ("玉龙矿业(伴生金)", D("0.2215"), D("0"), D("0"), D("0"), D("0.90"), D("0"), D("1.75"), D("1.34"), D("0"), D("0")),
        ("Osino双子山(在建)", D("0.2889"), D("0"), D("0"), D("0"), D("122.57"), D("1.07"), D("131.22"), D("131.22"), D("67.20"), D("19.41")),
    ]

    dom_24_tot = sum(m[3] for m in mines_25 if "境外" not in m[1]) + sum(m[2] for m in sj_mines)
    dom_25_tot = sum(m[4] for m in mines_25 if "境外" not in m[1]) + sum(m[3] for m in sj_mines)
    for_24_tot = sum(m[3] for m in mines_25 if "境外" in m[1])
    for_25_tot = sum(m[4] for m in mines_25 if "境外" in m[1])
    sj_24_tot = sum(m[2] for m in sj_mines)
    sj_25_tot = sum(m[3] for m in sj_mines)
    sj_25_eq_tot = sum(m[4] for m in sj_mines)
    sd_mines_25 = sum(m[4] for m in mines_25 if "胶东" in m[1] or "山东" in m[1])
    sd_mines_24 = sum(m[3] for m in mines_25 if "胶东" in m[1] or "山东" in m[1])
    short_life_mines = [m for m in mines_25 if D("0") < m[13] < D("3.5")]

    check("FY24国内产量汇总(kg)", dom_24_tot, D("38319"), D("1"))
    check("FY24境外产量汇总(kg)", for_24_tot, D("7853"), D("1"))
    check("FY24总矿产金汇总(kg)", dom_24_tot + for_24_tot, D("46172"), D("1"))
    check("FY25国内产量汇总(kg)", dom_25_tot, D("36312"), D("1"))
    check("FY25境外产量汇总(kg)", for_25_tot, D("12581"), D("1"))
    check("FY25国内矿产金同比下滑(%)", (D("36311") / D("38319") - D("1")) * D("100"), D("-5.24"), D("0.01"))
    check("FY25山金国际产金(kg)", sj_25_tot, D("7638"), D("0"))
    check("FY25山金国际权益产金(kg)", sj_25_eq_tot, D("2084"), D("0"))
    check("FY25国内本部(剔除山金国际)产金(kg)", dom_25_tot - sj_25_tot, D("28674"), D("1"))
    check("FY25山东十矿产金合计(kg)", sd_mines_25, D("23628"), D("0"))
    check("FY25山东十矿同比降幅(%)", (sd_mines_25 / sd_mines_24 - D("1")) * D("100"), D("-4.64"), D("0.02"))
    check("FY25新城金矿产金同比降幅(%)", (D("4700") / D("5651") - D("1")) * D("100"), D("-16.83"), D("0.02"))
    check("FY25焦家金矿产金同比降幅(%)", (D("5550") / D("6001") - D("1")) * D("100"), D("-7.52"), D("0.02"))
    check("FY25贝拉德罗产金同比变动(%)", (D("7157") / D("7853") - D("1")) * D("100"), D("-8.86"), D("0.01"))
    check("FY25剩余可采年限<3.5年境内在产矿山数(座)", D(len(short_life_mines)), D("7"), D("0"))
    check("7座衰老矿山FY25合计产金(kg)", sum(m[4] for m in short_life_mines), D("5507"), D("0"))

    # 资源量 & 储量表核对
    core_res_100 = sum(m[8] for m in mines_25) + sum(r[8] for r in reserves_only_core)
    core_res_eq = sum(m[9] for m in mines_25) + sum(r[9] for r in reserves_only_core)
    core_rsv_100 = sum(m[10] for m in mines_25) + sum(r[10] for r in reserves_only_core)
    core_rsv_eq = sum(m[11] for m in mines_25) + sum(r[11] for r in reserves_only_core)

    sj_res_100 = sum(m[7] for m in sj_mines)
    sj_res_sub_eq = sum(m[8] for m in sj_mines)
    sj_rsv_100 = sum(m[9] for m in sj_mines)
    sj_rsv_sdg_eq = sum(m[10] for m in sj_mines)

    check("25YE本部及参股资源量100%小计(吨)", core_res_100, D("2338.96"), D("0.05"))
    check("25YE本部及参股资源量权益小计(吨)", core_res_eq, D("1979.33"), D("0.05"))
    check("25YE本部及参股储量100%小计(吨)", core_rsv_100, D("816.02"), D("0.05"))
    check("25YE本部及参股储量权益小计(吨)", core_rsv_eq, D("737.43"), D("0.05"))
    check("25YE山金国际资源量100%小计(吨)", sj_res_100, D("280.93"), D("0.02"))
    check("25YE山金国际资源量表列小计_子集团口径(吨)", sj_res_sub_eq, D("259.62"), D("0.02"))
    check("25YE山金国际储量100%小计(吨)", sj_rsv_100, D("149.48"), D("0.02"))
    check("25YE山金国际储量权益小计_山东黄金穿透(吨)", sj_rsv_sdg_eq, D("39.01"), D("0.02"))

    sdg_pen_res_eq = D("1979.33") + D("259.62") * D("0.2889")
    check("25YE全集团穿透权益资源量(吨)", sdg_pen_res_eq, D("2054.33"), D("0.02"))
    check("25YE三山岛(含西岭)占全集团权益资源量(%)", D("686.62") / D("2054.33") * D("100"), D("33.42"), D("0.01"))
    check("25YE三山岛(含西岭)占全集团权益储量(%)", D("340.29") / D("776.44") * D("100"), D("43.83"), D("0.01"))
    jiaodong_4_res = D("686.62") + D("316.78") + D("195.72") + D("154.65")
    check("25YE胶东四大主力(三山岛+焦家+新城+玲珑)权益资源占比(%)", jiaodong_4_res / D("2054.33") * D("100"), D("65.90"), D("0.02"))

    # =========================================================================
    # 4. 季度产销、去库与 26Q3 坍塌拆桥（25Q1-26Q3 + 26Q4 指引倒算）
    # =========================================================================
    q_prod = {
        "25Q1_est": D("9.53816") / D("0.8035"),
        "25H1": D("24.71"),
        "9M25": D("37.79226"),
        "FY25": D("48.89181"),
        "26Q1": D("9.53816"),
        "26H1": D("19.10"),
        "9M26": D("26.21473"),
    }
    q_prod["25Q2_est"] = q_prod["25H1"] - q_prod["25Q1_est"]
    q_prod["25Q3"] = q_prod["9M25"] - q_prod["25H1"]
    q_prod["25Q4"] = q_prod["FY25"] - q_prod["9M25"]
    q_prod["26Q2"] = q_prod["26H1"] - q_prod["26Q1"]
    q_prod["26Q3"] = q_prod["9M26"] - q_prod["26H1"]

    q_sales = {
        "26Q1": D("9.70667"),
        "26H1": D("19.96"),
        "9M26": D("28.60965"),
    }
    q_sales["26Q2"] = q_sales["26H1"] - q_sales["26Q1"]
    q_sales["26Q3"] = q_sales["9M26"] - q_sales["26H1"]
    inv_25ye = D("4.89148")
    destock_26h1 = q_sales["26H1"] - q_prod["26H1"]
    destock_26q3 = q_sales["26Q3"] - q_prod["26Q3"]
    destock_9m26 = q_sales["9M26"] - q_prod["9M26"]

    check("25Q1反推产量(吨)", q_prod["25Q1_est"], D("11.87"), D("0.01"))
    check("25Q3单季产量(吨)", q_prod["25Q3"], D("13.08"), D("0.01"))
    check("25Q4单季自产金产量(吨)", q_prod["25Q4"], D("11.10"), D("0.01"))
    check("26Q2单季自产金产量(吨)", q_prod["26Q2"], D("9.56"), D("0.01"))
    check("26Q3单季自产金产量(吨)", q_prod["26Q3"], D("7.11"), D("0.01"))
    check("26Q3自产金环比变动(%)", (q_prod["26Q3"] / q_prod["26Q2"] - D("1")) * D("100"), D("-25.59"), D("0.05"))
    check("26Q3自产金同比变动(%)", (q_prod["26Q3"] / q_prod["25Q3"] - D("1")) * D("100"), D("-45.62"), D("0.05"))
    check("26H1自产金净去库(吨)", destock_26h1, D("0.86"), D("0.01"))
    check("26Q3单季自产金净去库(吨)", destock_26q3, D("1.53"), D("0.02"))
    check("9M26自产金去库合计(吨)", destock_9m26, D("2.39"), D("0.01"))
    check("9M26去库耗用25YE期末库存比例(%)", destock_9m26 / inv_25ye * D("100"), D("48.96"), D("0.10"))

    sj_9m26 = D("4.82")
    sj_26q2 = D("1.61")
    sj_26q3 = D("1.56")
    sj_26q1 = sj_9m26 - sj_26q2 - sj_26q3
    check("山金国际26Q1倒算矿产金(吨)", sj_26q1, D("1.65"), D("0.01"))
    check("9M26山金国际占合并矿产金比例(%)", sj_9m26 / q_prod["9M26"] * D("100"), D("18.39"), D("0.02"))
    check("26Q3单季山金国际占合并矿产金比例(%)", sj_26q3 / q_prod["26Q3"] * D("100"), D("21.93"), D("0.05"))

    ex_sj_26q1 = q_prod["26Q1"] - sj_26q1
    ex_sj_26q2 = q_prod["26Q2"] - sj_26q2
    ex_sj_26q3 = q_prod["26Q3"] - sj_26q3
    check("剔除山金国际后26Q3本部+海外(吨)", ex_sj_26q3, D("5.55"), D("0.01"))
    check("剔除山金国际后26Q3环比变动(%)", (ex_sj_26q3 / ex_sj_26q2 - D("1")) * D("100"), D("-30.15"), D("0.10"))

    overseas_25h1, overseas_26h1 = D("5.67"), D("6.69")
    dom_25h1, dom_26h1 = q_prod["25H1"] - overseas_25h1, q_prod["26H1"] - overseas_26h1
    check("26H1海外矿产金同比增长(%)", (overseas_26h1 / overseas_25h1 - D("1")) * D("100"), D("17.99"), D("0.05"))
    check("26H1国内全部矿产金(含山金国际)(吨)", dom_26h1, D("12.41"), D("0.01"))
    check("26H1国内矿产金同比跌幅(%)", (dom_26h1 / dom_25h1 - D("1")) * D("100"), D("-34.82"), D("0.02"))
    overseas_26q3_mid = overseas_26h1 / D("2")
    dom_core_26q3_est = ex_sj_26q3 - overseas_26q3_mid
    dom_core_25_qavg = (dom_25_tot - sj_25_tot) / D("4000")
    check("26Q3国内直属本部估算产量(吨)", dom_core_26q3_est, D("2.21"), D("0.02"))
    check("26Q3国内直属较FY25季均降幅(%)", (dom_core_26q3_est / dom_core_25_qavg - D("1")) * D("100"), D("-69.18"), D("0.20"))

    q4_need_low = D("36") - q_prod["9M26"]
    q4_need_high = D("38") - q_prod["9M26"]
    check("26Q4隐含最低产量(吨)", q4_need_low, D("9.79"), D("0.01"))
    check("26Q4隐含最高产量(吨)", q4_need_high, D("11.79"), D("0.01"))
    check("26Q4隐含环比最小跳升(%)", (q4_need_low / q_prod["26Q3"] - D("1")) * D("100"), D("37.54"), D("0.10"))
    check("26Q4隐含环比最大跳升(%)", (q4_need_high / q_prod["26Q3"] - D("1")) * D("100"), D("65.65"), D("0.10"))

    bmz_backtax = D("28722.06") / WAN
    outsource_23, outsource_24, outsource_25 = D("158859.30") / WAN, D("272314.63") / WAN, D("525705.58") / WAN
    check("FY23-FY25外包生产费两年增幅(%)", (outsource_25 / outsource_23 - D("1")) * D("100"), D("230.93"), D("0.05"))
    check("FY25外包费占黄金成本比例(%)", outsource_25 / D("728.228280") * D("100"), D("7.22"), D("0.01"))
    check("板庙子补税占26Q3单季所得税比例(%)", bmz_backtax / D("11.28") * D("100"), D("25.46"), D("0.10"))

    # =========================================================================
    # 5. 七大在建工程(26H1 p.139)、西岭整合、纱岭39%、Twin Hills穿透与产能阶梯
    # =========================================================================
    cips_26h1 = [
        ("三山岛技术改造工程", D("2016614500.00"), D("475332943.47"), D("58.64")),
        ("三山岛扩界扩能(西岭整合)", D("12052120000.00"), D("301358056.60"), D("18.51")),
        ("焦家金矿带资源整合开发", D("8273131000.00"), D("963889263.77"), D("42.60")),
        ("东风矿区扩能扩界工程", D("1227327900.00"), D("296704034.53"), D("65.36")),
        ("新城资源整合开发工程", D("5634000000.00"), D("721321703.14"), D("49.58")),
        ("纳穆蒂尼在建(注25AR已98.84%)", D("4357152000.00"), D("205024477.25"), D("98.84")),
        ("OSINO-双子山金矿", D("3552338800.00"), D("531698403.20"), D("33.00")),
    ]
    tot_cip_budget = sum(c[1] for c in cips_26h1) / YI
    tot_rem_capex = sum(c[1] * (D("1") - c[3] / D("100")) for c in cips_26h1) / YI
    ss_tech_rem = D("2016614500.00") * (D("1") - D("0.5864")) / YI
    ss_rem = D("12052120000.00") * (D("1") - D("0.1851")) / YI
    jj_rem = D("8273131000.00") * (D("1") - D("0.4260")) / YI
    df_rem = D("1227327900.00") * (D("1") - D("0.6536")) / YI
    xc_rem = D("5634000000.00") * (D("1") - D("0.4958")) / YI
    nam_rem = D("4357152000.00") * (D("1") - D("0.9884")) / YI
    th_rem = D("3552338800.00") * (D("1") - D("0.3300")) / YI

    check("七大CIP总预算(亿)", tot_cip_budget, D("371.13"), D("0.01"))
    check("三山岛技改剩余待投(亿)", ss_tech_rem, D("8.34"), D("0.02"))
    check("三山岛扩界扩能剩余待投(亿)", ss_rem, D("98.21"), D("0.02"))
    check("焦家整合剩余待投(亿)", jj_rem, D("47.49"), D("0.02"))
    check("东风矿区剩余待投(亿)", df_rem, D("4.25"), D("0.02"))
    check("新城整合剩余待投(亿)", xc_rem, D("28.41"), D("0.02"))
    check("纳穆蒂尼剩余待投(亿)", nam_rem, D("0.51"), D("0.02"))
    check("TwinHills剩余待投(亿)", th_rem, D("23.80"), D("0.02"))
    check("七大CIP修正后剩余待投合计(亿)", tot_rem_capex, D("211.01"), D("0.05"))
    check("七大CIP剩余待投占26H1年化Capex倍数(x)", tot_rem_capex / (D("58.70") * D("2")), D("1.80"), D("0.02"))

    xl_price = D("1033424.87") * WAN / YI
    xl_tail_orig = D("362630.69") * WAN / YI
    xl_tail_ap_26h1 = D("3321044245.23") / YI
    xl_res_t = D("592.186")
    xl_rsv_t = D("443.9788")
    check("西岭收购折合资源单价(元/克)", xl_price * YI / (xl_res_t * D("1000000")), D("17.45"), D("0.01"))
    check("西岭收购折合可采储量单价(元/克)", xl_price * YI / (xl_rsv_t * D("1000000")), D("23.28"), D("0.01"))
    xl_eval_capex = (D("146889.01") + D("338723.00") + D("53710.00") + D("106492.00")) / WAN
    check("西岭原矿权评估总投资规模(亿)", xl_eval_capex, D("64.58"), D("0.01"))
    check("西岭26H1账面挂账余款(亿)", xl_tail_ap_26h1, D("33.21"), D("0.01"))

    sj_stake_26q3 = D("802251840") / D("2772527436")
    th_eff_stake = sj_stake_26q3 * D("0.95")
    th_ann_prod = D("5.04")
    th_eff_prod = th_ann_prod * th_eff_stake
    check("TwinHills山东黄金有效权益比例(%)", th_eff_stake * D("100"), D("27.49"), D("0.02"))
    check("TwinHills满产年权益归属产金(吨)", th_eff_prod, D("1.39"), D("0.01"))

    sl_assets_26h1 = D("5428562977.92") / YI
    sl_liab_26h1 = D("3998455950.81") / YI
    sl_lev_26h1 = sl_liab_26h1 / sl_assets_26h1 * D("100")
    check("莱州汇金纱岭26H1资产负债率(%)", sl_lev_26h1, D("73.66"), D("0.01"))
    check("莱州汇金纱岭39%权益资源量(吨)", D("372.06") * D("0.39"), D("145.10"), D("0.02"))

    jq_cost, sjz_cost = D("7075"), D("3356")
    check("2026金洲两宗探矿权总对价(万元)", jq_cost + sjz_cost, D("10431"), D("0"))

    # 四档条件产能阶梯校验 (2026E -> 2027E -> 2028-2029E -> 2031+)
    # T1: 2026E = 36-38t (中值37t), 权益比约83%(扣山金国际高稳态占比上升) -> 权益~30.7t
    # T2: 2027E = 44-48t (中值46t): 胶东复产回升+卡蒂诺稳产8t+TwinHills试产贡献1-2t
    # T3: 2028-2029E = 52-58t (中值55t): 焦家/新城整合部分释能+TwinHills满产5.04t(但山东黄金有效权益仅1.39t)
    # T4: 2031+ = 60-65t+ (中值62.5t): 叠加三山岛/西岭完全体达产(焦家18.85t+新城7.77t vs 老井替换净增量)
    tiers = {
        "T1_2026E": {"cons_mid": D("37.0"), "base_delta": D("0.0")},
        "T2_2027E": {"cons_mid": D("46.0"), "base_delta": D("9.0")},
        "T3_2028_2029E": {"cons_mid": D("55.0"), "base_delta": D("18.0")},
        "T4_2031_plus": {"cons_mid": D("62.5"), "base_delta": D("25.5")},
    }
    check("阶梯T2较2026E中值增量(吨)", tiers["T2_2027E"]["cons_mid"] - tiers["T1_2026E"]["cons_mid"], D("9.0"), D("0.01"))
    check("阶梯T3较2026E中值增量(吨)", tiers["T3_2028_2029E"]["cons_mid"] - tiers["T1_2026E"]["cons_mid"], D("18.0"), D("0.01"))
    check("阶梯T4较FY25实绩48.89t增量(吨)", tiers["T4_2031_plus"]["cons_mid"] - D("48.89"), D("13.61"), D("0.01"))
    # 焦家(18.85t)+新城(7.77t)整合设计总产能 vs FY25实绩(5.55+4.70=10.25t) 净增空间 16.37t
    jj_xc_design = D("18.854") + D("7.771")
    jj_xc_25 = D("5.550") + D("4.700")
    check("焦家+新城整合设计含金产能(吨)", jj_xc_design, D("26.63"), D("0.01"))
    check("焦家+新城较FY25净替换增量上限(吨)", jj_xc_design - jj_xc_25, D("16.38"), D("0.01"))

    out = {
        "meta": {
            "chapter": "Chapter 1",
            "title": "商业模式剥壳、产能底座、西岭整合与26Q3坍塌复盘",
            "freeze_date": "2026-12-24",
            "assertions_passed": passed,
            "assertions_failed": failed,
        },
        "segment_stripping_yi": seg_summary,
        "unit_gold_cny_g": {
            "FY24": {"price": q(fy24_px_g, 2), "cost": q(fy24_cost_g, 2)},
            "FY25": {"price": q(fy25_px_g, 2), "cost": q(fy25_cost_g, 2)},
            "26H1": {"price": q(h1_26_px_g, 2), "cost": q(h1_26_cost_g, 2)},
        },
        "trade_26h1": {"rev_yi": q(trade_26h1_rev / YI, 2), "gp_yi": q(trade_26h1_gp / YI, 2), "gm_pct": q(trade_26h1_gp / trade_26h1_rev * D("100"), 2)},
        "subsidiary_roa_and_shell": subs_metrics,
        "roic_comparison_pct": {
            "FY24_end_ic": {"reported": q(roic_rep_24, 2), "ex_finance": q(roic_ex_fin_24, 2), "prod_only": q(roic_prod_24, 2),
                            "ic_total_end_yi": q(bs_raw["24YE"]["ic_total"], 2)},
            "FY25": {"reported": q(roic_rep_25, 2), "ex_finance": q(roic_mine_25, 2), "prod_only": q(roic_prod_25, 2),
                     "ic_total_avg_yi": q(roic_periods["FY25"]["ic_avg"], 2), "ic_ex_fin_avg_yi": q(roic_periods["FY25"]["ic_ex_fin_avg"], 2)},
            "26H1_ann": {"reported": q(roic_rep_26h1_ann, 2), "ex_finance": q(roic_mine_26h1_ann, 2), "prod_only": q(roic_prod_26h1_ann, 2),
                         "ic_total_avg_yi": q(roic_periods["26H1_ann"]["ic_avg"], 2), "ic_ex_fin_avg_yi": q(roic_periods["26H1_ann"]["ic_ex_fin_avg"], 2)},
        },
        "mines_reserves_25ye": {
            "dom_24_kg": int(dom_24_tot), "for_24_kg": int(for_24_tot), "dom_25_kg": int(dom_25_tot), "for_25_kg": int(for_25_tot),
            "sj_25_kg": int(sj_25_tot), "dom_core_25_kg": int(dom_25_tot - sj_25_tot), "sd_mines_25_kg": int(sd_mines_25),
            "short_life_count": len(short_life_mines), "short_life_prod_25_kg": int(sum(m[4] for m in short_life_mines)),
            "core_res_100_t": q(core_res_100, 2), "core_res_eq_t": q(core_res_eq, 2),
            "sj_res_100_t": q(sj_res_100, 2), "sj_res_sub_eq_t": q(sj_res_sub_eq, 2),
            "pen_group_res_eq_t": q(sdg_pen_res_eq, 2), "sanshandao_share_res_pct": q(D("686.62") / D("2054.33") * D("100"), 2),
            "sanshandao_share_rsv_pct": q(D("340.29") / D("776.44") * D("100"), 2),
        },
        "quarterly_bridge_t": {
            "25Q1_est": q(q_prod["25Q1_est"], 2), "25Q2_est": q(q_prod["25Q2_est"], 2),
            "25Q3": q(q_prod["25Q3"], 2), "25Q4": q(q_prod["25Q4"], 2),
            "26Q1": q(q_prod["26Q1"], 2), "26Q2": q(q_prod["26Q2"], 2), "26Q3": q(q_prod["26Q3"], 2),
            "26Q4_needed_range": [q(q4_need_low, 2), q(q4_need_high, 2)],
            "destock_9m26_t": q(destock_9m26, 2), "inv_25ye_t": q(inv_25ye, 2),
            "sj_26q1_q2_q3_t": [q(sj_26q1, 2), q(sj_26q2, 2), q(sj_26q3, 2)],
            "ex_sj_26q1_q2_q3_t": [q(ex_sj_26q1, 2), q(ex_sj_26q2, 2), q(ex_sj_26q3, 2)],
            "dom_core_26q3_est_t": q(dom_core_26q3_est, 2),
        },
        "projects_and_options": {
            "tot_cip_budget_yi": q(tot_cip_budget, 2),
            "tot_rem_capex_yi": q(tot_rem_capex, 2),
            "sanshandao_tech_rem_yi": q(ss_tech_rem, 2),
            "sanshandao_rem_yi": q(ss_rem, 2), "jiaojia_rem_yi": q(jj_rem, 2),
            "dongfeng_rem_yi": q(df_rem, 2), "xincheng_rem_yi": q(xc_rem, 2),
            "namdini_rem_yi": q(nam_rem, 2), "twinhills_rem_yi": q(th_rem, 2),
            "xiling_unit_res_cny_g": q(xl_price * YI / (xl_res_t * D("1000000")), 2),
            "xiling_unit_rsv_cny_g": q(xl_price * YI / (xl_rsv_t * D("1000000")), 2),
            "twinhills_eff_stake_pct": q(th_eff_stake * D("100"), 2),
            "twinhills_eff_gold_t": q(th_eff_prod, 2),
            "shaling_lev_26h1_pct": q(sl_lev_26h1, 2),
            "jj_xc_net_gain_cap_t": q(jj_xc_design - jj_xc_25, 2),
        },
        "checks": checks_log,
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"PASSED = {passed}, FAILED = {failed}, TOTAL = {passed + failed}")
    print(f"JSON written to: {OUT_JSON}")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
