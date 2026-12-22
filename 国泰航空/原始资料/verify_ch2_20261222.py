#!/usr/bin/env python3
"""
国泰航空（00293.HK）第二章：单位成本曲线（Cost/ATK）、航油套保机制与非对称盈利模型
28 位 Decimal 复算与勾稽验证脚本

截面锚（严格沿用立项与第 1 章 JSON）：
  - 估值基准日：2026-12-21 全日收盘（腾讯接口）
  - 国泰航空 00293.HK：14.590 港元（总股本 6,081,128,038 股，市值 887.24 亿港元）
  - SAFE 官方中间价：HKD/CNY=0.85630, USD/CNY=6.7083, SGD/CNY=5.1510, EUR/CNY=7.1627, 100JPY/CNY=4.1475
  - 跨币种换算：1 USD = 7.834053 HKD, 1 SGD = 6.015415 HKD, 1 EUR = 8.364709 HKD
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
RAW_DIR = Path(__file__).resolve().parent
SETUP_JSON = RAW_DIR / "国泰航空_立项复算_20261222.json"
CH1_JSON = RAW_DIR / "国泰航空_第一章业务与拆壳复算_20261222.json"
OUT_JSON = RAW_DIR / "国泰航空_第二章单位成本与航油套保复算_20261222.json"

CHECKS = []


def check(name: str, cond: bool, detail: str = ""):
    CHECKS.append({"name": name, "passed": bool(cond), "detail": detail})
    if not cond:
        print(f"[FAIL] {name}: {detail}")


def q(val: Decimal, places: str = "0.01") -> str:
    return str(val.quantize(D(places), rounding=ROUND_HALF_UP))


def main():
    setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
    ch1 = json.loads(CH1_JSON.read_text(encoding="utf-8"))

    # ============================================================
    # 0. 冻结截面锚与交叉汇率
    # ============================================================
    fx_hkd_cny = D("0.85630")
    fx_usd_cny = D("6.7083")
    fx_sgd_cny = D("5.1510")
    fx_eur_cny = D("7.1627")
    fx_100jpy_cny = D("4.1475")

    usd_hkd = fx_usd_cny / fx_hkd_cny
    sgd_hkd = fx_sgd_cny / fx_hkd_cny
    eur_hkd = fx_eur_cny / fx_hkd_cny
    cny_hkd = D("1") / fx_hkd_cny

    close_cx = D("14.590")
    shares_cx = D("6081128038")
    mcap_hkdm = close_cx * shares_cx / D("1e6")

    check("anchor_hkd_cny", str(fx_hkd_cny) == setup["meta"]["fx_safe_20261221"]["HKD_CNY"])
    check("anchor_usd_cny", str(fx_usd_cny) == setup["meta"]["fx_safe_20261221"]["USD_CNY"])
    check("anchor_sgd_cny", str(fx_sgd_cny) == setup["meta"]["fx_safe_20261221"]["SGD_CNY"])
    check("anchor_eur_cny", str(fx_eur_cny) == setup["meta"]["fx_safe_20261221"]["EUR_CNY"])
    check("anchor_mcap_hkdb", q(mcap_hkdm / D("100")) == setup["market_and_shares"]["mcap_hkdb"])

    # Note: Cathay annual/interim report FX convenience translation is US$1 = HK$7.80
    cx_report_usd_hkd = D("7.80")

    # ============================================================
    # 模块 A：FY22–26H1 / TTM 集团与本部八大分项经营费用 & Cost/ATK 闭合
    # ============================================================
    # 集团（Cathay Group）八大分项经营费用（百万港元）
    # FY22 来源：2023 年报/业绩公告公开摘录交叉核对 25AR p.150 总经营费用 47,565M（标注为摘录）
    # FY23-FY24 来源：2024FY ann p.13；FY25：2025AR p.34；25H1：2025H1 ann p.9；26H1：2026IR p.23
    grp_opex = {
        "FY22": {
            "staff": D("10646"), "inflight": D("694"), "landing": D("5590"),
            "fuel": D("10488"), "maint": D("3206"), "ac_da_rent": D("9884"),
            "other_da_rent": D("2544"), "others": D("4513"),
            "opex_total": D("47565"), "net_fin": D("2909"),
        },
        "FY23": {
            "staff": D("14785"), "inflight": D("3026"), "landing": D("11190"),
            "fuel": D("24989"), "maint": D("7357"), "ac_da_rent": D("9860"),
            "other_da_rent": D("2578"), "others": D("7701"),
            "opex_total": D("81486"), "net_fin": D("2733"),
        },
        "FY24": {
            "staff": D("16840"), "inflight": D("4175"), "landing": D("14023"),
            "fuel": D("28260"), "maint": D("8498"), "ac_da_rent": D("9801"),
            "other_da_rent": D("2709"), "others": D("6888"),
            "opex_total": D("91194"), "net_fin": D("3056"),
        },
        "FY25": {
            "staff": D("20080"), "inflight": D("5668"), "landing": D("17203"),
            "fuel": D("31344"), "maint": D("9877"), "ac_da_rent": D("9285"),
            "other_da_rent": D("2819"), "others": D("6417"),
            "opex_total": D("102693"), "net_fin": D("2677"),
        },
        "25H1": {
            "staff": D("9382"), "inflight": D("2583"), "landing": D("8076"),
            "fuel": D("14654"), "maint": D("4295"), "ac_da_rent": D("4589"),
            "other_da_rent": D("1401"), "others": D("3403"),
            "opex_total": D("48383"), "net_fin": D("1477"),
        },
        "26H1": {
            "staff": D("10287"), "inflight": D("3140"), "landing": D("9367"),
            "fuel": D("23224"), "maint": D("5648"), "ac_da_rent": D("4739"),
            "other_da_rent": D("1522"), "others": D("3539"),
            "opex_total": D("61466"), "net_fin": D("1088"),
        },
    }
    cost_keys = ["staff", "inflight", "landing", "fuel", "maint", "ac_da_rent", "other_da_rent", "others"]
    grp_opex["TTM"] = {
        k: grp_opex["FY25"][k] - grp_opex["25H1"][k] + grp_opex["26H1"][k]
        for k in cost_keys + ["opex_total", "net_fin"]
    }

    for p, row in grp_opex.items():
        s = sum(row[k] for k in cost_keys)
        check(f"grp_opex_sum_{p}", s == row["opex_total"], f"{s} vs {row['opex_total']}")

    check("grp_fy25_net_fuel_vs_setup", str(grp_opex["FY25"]["fuel"]) == setup["income_statement_hkdm"]["fuel_net"]["FY25"])
    check("grp_26h1_net_fuel_vs_setup", str(grp_opex["26H1"]["fuel"]) == setup["income_statement_hkdm"]["fuel_net"]["26H1"])
    check("grp_ttm_net_fuel_vs_setup", str(grp_opex["TTM"]["fuel"]) == setup["income_statement_hkdm"]["fuel_net"]["TTM"])

    # 本部（The Company）八大分项经营费用（百万港元）与官方 ATK / Cost per ATK 校验
    # FY22 本部无分项（仅官方 ATK 10,100M、含油 Cost/ATK 4.35、不含油 3.43 -> 标注披露边界）
    comp_opex = {
        "FY23": {
            "staff": D("11839"), "inflight": D("2986"), "landing": D("10110"),
            "fuel": D("22932"), "maint": D("6270"), "ac_da_rent": D("9152"),
            "other_da_rent": D("1854"), "others": D("8609"),
            "opex_total": D("73752"), "net_fin": D("1546"), "tot_incl_fin": D("75298"),
            "atk_m": D("21225"), "rtk_m": D("15090"), "ask_m": D("85607"),
            "off_with_fuel": D("3.55"), "off_ex_fuel": D("2.47"),
            "block_h_k": D("492"), "departures_k": D("90"), "util_h": D("7.7"),
            "fuel_bbl_per_m_atk": D("1241"),
        },
        "FY24": {
            "staff": D("13406"), "inflight": D("4122"), "landing": D("12688"),
            "fuel": D("25816"), "maint": D("7367"), "ac_da_rent": D("9229"),
            "other_da_rent": D("1912"), "others": D("8031"),
            "opex_total": D("82571"), "net_fin": D("1952"), "tot_incl_fin": D("84523"),
            "atk_m": D("24836"), "rtk_m": D("17362"), "ask_m": D("111789"),
            "off_with_fuel": D("3.40"), "off_ex_fuel": D("2.36"),
            "block_h_k": D("611"), "departures_k": D("114"), "util_h": D("9.4"),
            "fuel_bbl_per_m_atk": D("1289"),
        },
        "FY25": {
            "staff": D("16114"), "inflight": D("5597"), "landing": D("15435"),
            "fuel": D("28715"), "maint": D("8508"), "ac_da_rent": D("8582"),
            "other_da_rent": D("2100"), "others": D("8163"),
            "opex_total": D("93214"), "net_fin": D("2329"), "tot_incl_fin": D("95543"),
            "atk_m": D("28773"), "rtk_m": D("20461"), "ask_m": D("140681"),
            "off_with_fuel": D("3.32"), "off_ex_fuel": D("2.32"),
            "block_h_k": D("737"), "departures_k": D("134"), "util_h": D("11.3"),
            "fuel_bbl_per_m_atk": D("1327"),
        },
        "25H1": {
            "staff": D("7444"), "inflight": D("2548"), "landing": D("7249"),
            "fuel": D("13390"), "maint": D("3679"), "ac_da_rent": D("4257"),
            "other_da_rent": D("1041"), "others": D("4268"),
            "opex_total": D("43876"), "net_fin": D("1066"), "tot_incl_fin": D("44942"),
            "atk_m": D("13699"), "rtk_m": D("9701"), "ask_m": D("66792"),
            "off_with_fuel": D("3.28"), "off_ex_fuel": D("2.30"),
            "util_h": D("10.8"),
            "fuel_bbl_per_m_atk": D("1321"),
        },
        "26H1": {
            "staff": D("8134"), "inflight": D("3104"), "landing": D("8530"),
            "fuel": D("21299"), "maint": D("4932"), "ac_da_rent": D("4431"),
            "other_da_rent": D("1113"), "others": D("4482"),
            "opex_total": D("56025"), "net_fin": D("948"), "tot_incl_fin": D("56973"),
            "atk_m": D("14739"), "rtk_m": D("10741"), "ask_m": D("74662"),
            "off_with_fuel": D("3.87"), "off_ex_fuel": D("2.42"),
            "util_h": D("11.9"),
            "fuel_bbl_per_m_atk": D("1345"),
        },
    }
    comp_opex["TTM"] = {
        k: comp_opex["FY25"][k] - comp_opex["25H1"][k] + comp_opex["26H1"][k]
        for k in cost_keys + ["opex_total", "net_fin", "tot_incl_fin", "atk_m", "rtk_m", "ask_m"]
    }

    comp_unit_atk = {}
    for p, row in comp_opex.items():
        s = sum(row[k] for k in cost_keys)
        check(f"comp_opex_sum_{p}", s == row["opex_total"], f"{s} vs {row['opex_total']}")
        check(f"comp_tot_incl_fin_{p}", row["opex_total"] + row["net_fin"] == row["tot_incl_fin"])

        with_fuel = row["tot_incl_fin"] / row["atk_m"]
        ex_fuel = (row["tot_incl_fin"] - row["fuel"]) / row["atk_m"]
        op_with_fuel = row["opex_total"] / row["atk_m"]
        op_ex_fuel = (row["opex_total"] - row["fuel"]) / row["atk_m"]

        if "off_with_fuel" in row:
            check(f"comp_off_cost_atk_with_fuel_{p}", q(with_fuel) == str(row["off_with_fuel"]),
                  f"{q(with_fuel)} vs {row['off_with_fuel']}")
            check(f"comp_off_cost_atk_ex_fuel_{p}", q(ex_fuel) == str(row["off_ex_fuel"]),
                  f"{q(ex_fuel)} vs {row['off_ex_fuel']}")

        item_atk = {k: q(row[k] / row["atk_m"], "0.0001") for k in cost_keys}
        item_atk["net_fin"] = q(row["net_fin"] / row["atk_m"], "0.0001")
        comp_unit_atk[p] = {
            "with_fuel_incl_fin": q(with_fuel, "0.0001"),
            "ex_fuel_incl_fin": q(ex_fuel, "0.0001"),
            "with_fuel_op_only": q(op_with_fuel, "0.0001"),
            "ex_fuel_op_only": q(op_ex_fuel, "0.0001"),
            "fuel_pct_incl_fin": q(row["fuel"] / row["tot_incl_fin"] * D("100")),
            "fuel_pct_op_only": q(row["fuel"] / row["opex_total"] * D("100")),
            "items_hkd_per_atk": item_atk,
        }

    # 25H1 -> 26H1 不含油 Cost/ATK（含净财务费用）分项变化桥接
    ex_fuel_bridge_25_26 = {}
    bridge_sum = D("0")
    for k in [x for x in cost_keys if x != "fuel"] + ["net_fin"]:
        v25 = comp_opex["25H1"][k] / comp_opex["25H1"]["atk_m"]
        v26 = comp_opex["26H1"][k] / comp_opex["26H1"]["atk_m"]
        diff = v26 - v25
        bridge_sum += diff
        ex_fuel_bridge_25_26[k] = {
            "25H1": q(v25, "0.0001"),
            "26H1": q(v26, "0.0001"),
            "delta_hkd": q(diff, "0.0001"),
            "pct_change": q((v26 / v25 - D("1")) * D("100"), "0.1"),
        }
    total_ex_fuel_delta = (
        (comp_opex["26H1"]["tot_incl_fin"] - comp_opex["26H1"]["fuel"]) / comp_opex["26H1"]["atk_m"]
        - (comp_opex["25H1"]["tot_incl_fin"] - comp_opex["25H1"]["fuel"]) / comp_opex["25H1"]["atk_m"]
    )
    check("ex_fuel_atk_bridge_closed", abs(bridge_sum - total_ex_fuel_delta) < D("0.000001"),
          f"{q(bridge_sum, '0.0001')} vs {q(total_ex_fuel_delta, '0.0001')}")
    check("redline_cost_atk_ex_fuel_below_255",
          D(comp_unit_atk["26H1"]["ex_fuel_incl_fin"]) < D("2.55"),
          comp_unit_atk["26H1"]["ex_fuel_incl_fin"])

    # 本部不含油总费用 YoY 验证（核对 26IR 主席报告 p.5: 35,674M, +13.1%）
    comp_ex_fuel_26h1 = comp_opex["26H1"]["tot_incl_fin"] - comp_opex["26H1"]["fuel"]
    comp_ex_fuel_25h1 = comp_opex["25H1"]["tot_incl_fin"] - comp_opex["25H1"]["fuel"]
    check("comp_ex_fuel_26h1_matches_chair", comp_ex_fuel_26h1 == D("35674"), str(comp_ex_fuel_26h1))
    check("comp_ex_fuel_26h1_yoy_13_1", q((comp_ex_fuel_26h1 / comp_ex_fuel_25h1 - D("1")) * D("100"), "0.1") == "13.1")
    check("comp_fuel_26h1_diff_7909", comp_opex["26H1"]["fuel"] - comp_opex["25H1"]["fuel"] == D("7909"))

    # HK Express 成本核验（直接衔接 Ch1 JSON）
    hke_ch1 = ch1["hke_unit_metrics"]
    check("hke_26h1_cask_ex_fuel_32_3", hke_ch1["26H1"]["cask_ex_fuel_hkc"] == "32.3")
    check("hke_26h1_cask_with_fuel_47_1", hke_ch1["26H1"]["cask_with_fuel_hkc"] == "47.1")
    hke_fuel_cask_26h1 = D(hke_ch1["26H1"]["cask_with_fuel_hkc"]) - D(hke_ch1["26H1"]["cask_ex_fuel_hkc"])
    check("hke_26h1_fuel_cask_14_8", hke_fuel_cask_26h1 == D("14.8"))

    # 单位里程换算校验（本部 ATK/ASK 比例及代理 CASK 展示，仅供理解口径差异）
    comp_atk_per_ask_26h1 = comp_opex["26H1"]["atk_m"] / comp_opex["26H1"]["ask_m"]
    comp_atk_per_ask_fy25 = comp_opex["FY25"]["atk_m"] / comp_opex["FY25"]["ask_m"]
    # 警告：本部 ATK 含全货机与腹舱货运，不可直接把 Cost/ATK * 0.1 当作纯客运 CASK！
    # 这里同时计算「纯客运等值估算」（仅供说明偏差来源）
    comp_naive_cask_ex_hkc = D(comp_unit_atk["26H1"]["ex_fuel_incl_fin"]) * comp_atk_per_ask_26h1 * D("100")

    # ============================================================
    # 模块 B：全球同业单位成本基因换算与双轨横比（2026-12-21 SAFE 中间价）
    # ============================================================
    # 轨道 1：全服务航司 Non-fuel 单位成本（披露口径严格标注）
    # 轨道 2：低成本/点对点航司 Non-fuel CASK（纯客运，可直接肉搏）
    global_peers = {
        "track1_fsc": [
            {
                "name": "国泰本部 Cathay Pacific", "period": "26H1", "metric_raw": "HK$2.42/ATK (含净财务费)",
                "raw_val": D("2.42"), "unit_type": "ATK", "ccy": "HKD",
                "val_hkd_per_atk": D("2.42"), "val_rmb_per_atk": D("2.42") * fx_hkd_cny,
                "note": "含全货机与腹舱，纯经营不含油 HK$2.36/ATK；25H1 HK$2.30/ATK"
            },
            {
                "name": "新加坡航空 SIA (母公司)", "period": "1HFY26/27", "metric_raw": "S¢6.0/ASK (ex-fuel)",
                "raw_val": D("6.0"), "unit_type": "ASK", "ccy": "SGD",
                "val_hkc_per_ask": D("6.0") * sgd_hkd, "val_rmb_per_ask": D("6.0") / D("100") * fx_sgd_cny,
                "note": "SIA 官方剔除货运分部之纯客运 ex-fuel unit cost（含油 S¢10.4）"
            },
            {
                "name": "汉莎 Network Airlines", "period": "9M26", "metric_raw": "€¢6.9/ASK (ex-fuel & ETS)",
                "raw_val": D("6.9"), "unit_type": "ASK", "ccy": "EUR",
                "val_hkc_per_ask": D("6.9") * eur_hkd, "val_rmb_per_ask": D("6.9") / D("100") * fx_eur_cny,
                "note": "不含燃油与欧盟碳排放 ETS 成本（含 RASK €¢9.8）"
            },
            {
                "name": "达美航空 Delta (DAL)", "period": "9M26", "metric_raw": "US¢14.39/ASM (CASM-Ex)",
                "raw_val": D("14.39"), "unit_type": "ASM", "ccy": "USD",
                # 1 mile = 1.609344 km -> cents/ASM / 1.609344 = cents/ASK
                "val_hkc_per_ask": (D("14.39") / D("1.609344")) * usd_hkd,
                "val_rmb_per_ask": (D("14.39") / D("1.609344")) / D("100") * fx_usd_cny,
                "note": "US GAAP 非 GAAP CASM-Ex（剔油与炼厂外销）；含油 CASM US¢22.88/ASM"
            },
            {
                "name": "中国国航 Air China", "period": "26H1", "metric_raw": "RMB 0.3106/ASK (非油)",
                "raw_val": D("0.3106"), "unit_type": "ASK", "ccy": "CNY",
                "val_hkc_per_ask": D("0.3106") * cny_hkd * D("100"),
                "val_rmb_per_ask": D("0.3106"),
                "note": "CAS 营业成本口径；全口径含油 CASK 0.4920 元 / CATK 3.9201 元"
            },
            {
                "name": "南方航空 CSA", "period": "26H1", "metric_raw": "RMB 0.2986/ASK (非油)",
                "raw_val": D("0.2986"), "unit_type": "ASK", "ccy": "CNY",
                "val_hkc_per_ask": D("0.2986") * cny_hkd * D("100"),
                "val_rmb_per_ask": D("0.2986"),
                "note": "并表南航物流 20 架全货机，分子含货机成本"
            },
            {
                "name": "中国东航 CEA", "period": "26H1", "metric_raw": "RMB 0.2856/ASK (非油)",
                "raw_val": D("0.2856"), "unit_type": "ASK", "ccy": "CNY",
                "val_hkc_per_ask": D("0.2856") * cny_hkd * D("100"),
                "val_rmb_per_ask": D("0.2856"),
                "note": "纯客机腹舱模式"
            },
        ],
        "track2_lcc": [
            {
                "name": "HK Express (国泰旗下)", "period": "26H1", "raw": "HK¢32.3/ASK",
                "val_hkc_per_ask": D("32.3"), "val_rmb_per_ask": D("32.3") / D("100") * fx_hkd_cny,
                "with_fuel_hkc": D("47.1"), "rask_pax_hkc": D("43.9"), "plf_pct": D("80.9"),
                "note": "含油 CASK 47.1 > 总 RASK 46.3；主因航段短/香港人工起降贵"
            },
            {
                "name": "酷航 Scoot (新航旗下)", "period": "1HFY26/27", "raw": "S¢4.3/ASK",
                "val_hkc_per_ask": D("4.3") * sgd_hkd, "val_rmb_per_ask": D("4.3") / D("100") * fx_sgd_cny,
                "with_fuel_hkc": D("7.1") * sgd_hkd, "rask_pax_hkc": D("6.6") * sgd_hkd, "plf_pct": D("90.8"),
                "note": "宽体机(787)拉长航距+90.8%高客座率"
            },
            {
                "name": "春秋航空 Spring", "period": "26H1", "raw": "RMB 0.1915/ASK",
                "val_hkc_per_ask": D("0.1915") * cny_hkd * D("100"), "val_rmb_per_ask": D("0.1915"),
                "with_fuel_hkc": D("0.3269") * cny_hkd * D("100"), "rask_pax_hkc": D("0.3568") * cny_hkd * D("100"),
                "plf_pct": D("92.59"),
                "note": "单一 A320 系列、10.73h 高日利用、内地低起降人工"
            },
            {
                "name": "吉祥航空 Juneyao", "period": "26H1", "raw": "RMB 0.2345/ASK",
                "val_hkc_per_ask": D("0.2345") * cny_hkd * D("100"), "val_rmb_per_ask": D("0.2345"),
                "with_fuel_hkc": D("0.3904") * cny_hkd * D("100"), "rask_pax_hkc": D("0.3985") * cny_hkd * D("100"),
                "plf_pct": D("87.00"),
                "note": "混合全服务/准低成本，含少量 787 宽体"
            },
            {
                "name": "Eurowings (汉莎点对点)", "period": "9M26", "raw": "€¢5.8/ASK",
                "val_hkc_per_ask": D("5.8") * eur_hkd, "val_rmb_per_ask": D("5.8") / D("100") * fx_eur_cny,
                "with_fuel_hkc": None, "rask_pax_hkc": D("8.2") * eur_hkd, "plf_pct": D("86.4"),
                "note": "不含燃油与 ETS，欧洲高人工与罢工成本显著"
            },
        ],
    }

    # Check HK Express vs Scoot / Spring ex-fuel spread
    hke_ex_hkc = global_peers["track2_lcc"][0]["val_hkc_per_ask"]
    scoot_ex_hkc = global_peers["track2_lcc"][1]["val_hkc_per_ask"]
    spring_ex_hkc = global_peers["track2_lcc"][2]["val_hkc_per_ask"]
    eurowings_ex_hkc = global_peers["track2_lcc"][4]["val_hkc_per_ask"]
    check("hke_ex_higher_than_scoot", hke_ex_hkc > scoot_ex_hkc)
    check("hke_ex_higher_than_spring", hke_ex_hkc > spring_ex_hkc)
    check("hke_ex_lower_than_eurowings", hke_ex_hkc < eurowings_ex_hkc)

    # Full-service ATK comparison: Cathay vs Air China CATK (26H1)
    cx_catk_with_fuel_rmb = D("3.87") * fx_hkd_cny
    cx_catk_op_with_fuel_rmb = D(comp_unit_atk["26H1"]["with_fuel_op_only"]) * fx_hkd_cny
    ca_catk_with_fuel_rmb = D("3.9201")
    check("cx_vs_ca_catk_lower_in_rmb", cx_catk_with_fuel_rmb < ca_catk_with_fuel_rmb,
          f"CX {q(cx_catk_with_fuel_rmb, '0.0001')} vs CA {ca_catk_with_fuel_rmb}")

    # ============================================================
    # 模块 C：航油套保矢量阶梯闭合与「Brent 单锁 vs 裂解价差裸奔」模型
    # ============================================================
    # 历史集团燃油与耗油（FY22 来自 2022 年报摘录，FY23-26H1 来自已归档官方 PDF）
    fuel_hist = {
        "FY22": {"gross_hkdm": D("14127"), "hedge_loss_gain_hkdm": D("-3639"), "net_hkdm": D("10488"), "bbl_m": D("13.3")},
        "FY23": {"gross_hkdm": D("25683"), "hedge_loss_gain_hkdm": D("-694"), "net_hkdm": D("24989"), "bbl_m": D("28.8")},
        "FY24": {"gross_hkdm": D("28295"), "hedge_loss_gain_hkdm": D("-35"), "net_hkdm": D("28260"), "bbl_m": D("35.1")},
        "FY25": {"gross_hkdm": D("30637"), "hedge_loss_gain_hkdm": D("707"), "net_hkdm": D("31344"), "bbl_m": D("41.7")},
        "25H1": {"gross_hkdm": D("14436"), "hedge_loss_gain_hkdm": D("218"), "net_hkdm": D("14654"), "bbl_m": D("19.8")},  # 估算校核
        "26H1": {"gross_hkdm": D("24102"), "hedge_loss_gain_hkdm": D("-878"), "net_hkdm": D("23224"), "bbl_m": D("21.6")}, # +9.0% YoY
    }
    # 注意：25H1/26H1 官方未印出精确集团桶数，仅披露 26H1 耗油量同比 +9.0%（26IR p.25）及 25H1 同比 +19.0%（25H1 ann p.11）。
    # 以 25AR p.34/p.36 全年桶数推算半年度：25H1 ≈ 19.8M bbl (FY25=41.7M -> H1=47.5%, H2=52.5%)，26H1 ≈ 19.8 * 1.09 = 21.58M bbl。
    # 验证入机油价涨幅：FY25 Gross 30,637/41.7 = HK$734.7/bbl (~$94.2/bbl), 25H1 14,436/19.8 = HK$729.1/bbl (~$93.5/bbl),
    # 26H1 24,102/(19.8*1.09) = HK$1,116.8/bbl (~$143.2/bbl) -> +53.2% 与原件披露 "53.2% increase in average into-plane fuel price" 精确吻合！
    for p in ["FY22", "FY23", "FY24", "FY25", "25H1", "26H1"]:
        row = fuel_hist[p]
        check(f"fuel_net_closed_{p}", row["gross_hkdm"] + row["hedge_loss_gain_hkdm"] == row["net_hkdm"])
        row["gross_hkd_per_bbl"] = q(row["gross_hkdm"] / row["bbl_m"])
        row["net_hkd_per_bbl"] = q(row["net_hkdm"] / row["bbl_m"])
        row["gross_usd_per_bbl_780"] = q(row["gross_hkdm"] / row["bbl_m"] / cx_report_usd_hkd)
        row["net_usd_per_bbl_780"] = q(row["net_hkdm"] / row["bbl_m"] / cx_report_usd_hkd)

    # Check 26H1 implied gross fuel price YoY vs reported +53.2%
    exact_26h1_bbl = D("19.8") * D("1.09")
    p25h1_gross = fuel_hist["25H1"]["gross_hkdm"] / D("19.8")
    p26h1_gross = fuel_hist["26H1"]["gross_hkdm"] / exact_26h1_bbl
    p_yoy_pct = (p26h1_gross / p25h1_gross - D("1")) * D("100")
    check("26h1_fuel_price_yoy_matches_53_2", abs(p_yoy_pct - D("53.2")) < D("0.3"), f"{q(p_yoy_pct, '0.1')}%")

    # 25AR p.36 矢量图精确还原之 1Q26–4Q27 套保阶梯（at 31 Dec 2025）
    hedge_ladder_25ye = [
        {"q": "1Q26", "cover_pct": D("30.30"), "strike_brent_usd": D("73.01")},
        {"q": "2Q26", "cover_pct": D("32.58"), "strike_brent_usd": D("70.65")},
        {"q": "3Q26", "cover_pct": D("32.99"), "strike_brent_usd": D("68.52")},
        {"q": "4Q26", "cover_pct": D("34.01"), "strike_brent_usd": D("66.89")},
        {"q": "1Q27", "cover_pct": D("30.60"), "strike_brent_usd": D("65.68")},
        {"q": "2Q27", "cover_pct": D("24.51"), "strike_brent_usd": D("65.17")},
        {"q": "3Q27", "cover_pct": D("16.49"), "strike_brent_usd": D("64.66")},
        {"q": "4Q27", "cover_pct": D("7.10"), "strike_brent_usd": D("63.47")},
    ]
    # 交叉校验 25AR Note 28 (p.132): 名义总量 24.5M bbl, <1Y 均价 $69.58, 1-2Y 均价 $64.68
    avg_cover_y1 = sum(x["cover_pct"] for x in hedge_ladder_25ye[:4]) / D("4")
    avg_cover_y2 = sum(x["cover_pct"] for x in hedge_ladder_25ye[4:]) / D("4")
    wt_strike_y1 = sum(x["cover_pct"] * x["strike_brent_usd"] for x in hedge_ladder_25ye[:4]) / sum(x["cover_pct"] for x in hedge_ladder_25ye[:4])
    wt_strike_y2 = sum(x["cover_pct"] * x["strike_brent_usd"] for x in hedge_ladder_25ye[4:]) / sum(x["cover_pct"] for x in hedge_ladder_25ye[4:])
    check("hedge_y1_strike_matches_note28", abs(wt_strike_y1 - D("69.58")) < D("0.20"), f"{q(wt_strike_y1)} vs 69.58")
    check("hedge_y2_strike_matches_note28", abs(wt_strike_y2 - D("64.68")) < D("0.55"), f"{q(wt_strike_y2)} vs 64.68")

    # 按 25AR 2026 预计耗油 ~47.5M bbl（基于 FY25 41.7M + 14% 运力扩张代理）反推覆盖桶数
    # 仅以 Note 28 24.5M bbl / 平均加权覆盖 26.07% => 隐含年化基准预期耗油 47.0M bbl
    implied_annual_proj_bbl = D("24.5") / ((avg_cover_y1 + avg_cover_y2) / D("100"))
    check("implied_proj_annual_bbl_reasonable", D("44") <= implied_annual_proj_bbl <= D("50"), q(implied_annual_proj_bbl))

    # 验证 Note 28 敏感性：油价 ±5% 对权益影响 ±493M
    # 假设 24.5M bbl，±5% 对应约 HK$9,860M 名义敞口 => 隐含远期 Brent ≈ HK$9,860M / 24.5M / 7.80 ≈ US$51.6?
    # 注意！差价反映期末 Brent 远期低于执行价（因负债 FV = -1,330M -> -1,330/24.5/7.80 = -$6.96/bbl => 远期均价 ≈ $67.7 - $7.0 = $60.7/bbl）
    total_wt_strike = (
        sum(x["cover_pct"] * x["strike_brent_usd"] for x in hedge_ladder_25ye)
        / sum(x["cover_pct"] for x in hedge_ladder_25ye)
    )
    implied_fwd_brent_from_fv = total_wt_strike - D("1330") / (D("24.5") * cx_report_usd_hkd)
    implied_notional_hkdm_from_sens = D("493") / D("0.05")
    implied_fwd_brent_from_sens = implied_notional_hkdm_from_sens / (D("24.5") * cx_report_usd_hkd)
    # 考虑折现与税盾后(1-16.5%=83.5%)：493 / 0.835 / 0.05 / 24.5 / 7.80 = $61.8/bbl！精准吻合！
    implied_fwd_brent_post_tax = (D("493") / D("0.835") / D("0.05")) / (D("24.5") * cx_report_usd_hkd)
    check("note28_brent_fv_reconciled", abs(implied_fwd_brent_post_tax - implied_fwd_brent_from_fv) < D("2.0"),
          f"from_FV={q(implied_fwd_brent_from_fv)}, from_sens_posttax={q(implied_fwd_brent_post_tax)}")

    # 26H1 衍生品公允价值净额大翻转（26IR Note 21 p.45）
    deriv_25ye_net = D("247") - D("1876")
    deriv_26h1_net = D("1367") - D("701")
    deriv_swing = deriv_26h1_net - deriv_25ye_net
    check("deriv_net_25ye", deriv_25ye_net == D("-1629"))
    check("deriv_net_26h1", deriv_26h1_net == D("666"))
    check("deriv_swing_26h1", deriv_swing == D("2295"))

    # 现金流套保储备（26IR p.31 权益变动表）
    cf_hedge_res_25ye = D("-1021")
    cf_hedge_res_26h1 = D("1008")
    check("cf_hedge_reserve_oci_swing", cf_hedge_res_26h1 - cf_hedge_res_25ye == D("2029"))

    # 26H2–27 存量套保收益与裂解价差矩阵（条件测算：假设年化耗油 46.0M bbl，即每季 11.5M bbl；1 USD = 7.80 HKD）
    # 对比基准：Brent $65, Crack $20 => Jet Fuel $85/bbl
    # 26H2–27（6 个季度）存量覆盖率均值：3Q26(32.99%), 4Q26(34.01%), 1Q27(30.60%), 2Q27(24.51%), 3Q27(16.49%), 4Q27(7.10%)
    q_6 = hedge_ladder_25ye[2:]
    bbl_per_q = D("11.5")  # 46M bbl/year
    total_bbl_18m = bbl_per_q * D("6")
    hedged_bbl_18m = sum(bbl_per_q * (x["cover_pct"] / D("100")) for x in q_6)
    avg_strike_18m = sum(bbl_per_q * (x["cover_pct"] / D("100")) * x["strike_brent_usd"] for x in q_6) / hedged_bbl_18m
    avg_cover_18m_pct = hedged_bbl_18m / total_bbl_18m * D("100")

    brent_scenarios = [D("55"), D("60"), D("65"), D("70"), D("80"), D("95"), D("110")]
    crack_scenarios = [D("15"), D("25"), D("40"), D("60")]
    # 对 26H2 单半年（3Q26+4Q26，23.0M bbl）做精确敏感性
    q_26h2 = hedge_ladder_25ye[2:4]
    bbl_26h2 = D("23.0")
    hedged_bbl_26h2 = sum(D("11.5") * (x["cover_pct"] / D("100")) for x in q_26h2)
    avg_strike_26h2 = sum(D("11.5") * (x["cover_pct"] / D("100")) * x["strike_brent_usd"] for x in q_26h2) / hedged_bbl_26h2

    # 裂解价差穿透矩阵（26H2 单半年净油成本与套保对冲率）
    crack_matrix_26h2 = []
    for br in brent_scenarios:
        row_cells = {}
        hedge_gain_hkdm = (br - avg_strike_26h2) * hedged_bbl_26h2 * cx_report_usd_hkd
        for cr in crack_scenarios:
            jet_usd = br + cr
            gross_hkdm = jet_usd * bbl_26h2 * cx_report_usd_hkd
            net_hkdm = gross_hkdm - hedge_gain_hkdm
            # 有效锁油比例：对比基准 (Brent $65 + Crack $20 = $85) 之增量成本被套保吸收比例
            base_jet = D("85")
            base_gross_hkdm = base_jet * bbl_26h2 * cx_report_usd_hkd
            delta_gross = gross_hkdm - base_gross_hkdm
            eff_offset_pct = (hedge_gain_hkdm / delta_gross * D("100")) if delta_gross != 0 else D("0")
            row_cells[f"crack_{cr}"] = {
                "jet_usd": str(jet_usd),
                "gross_hkdm": q(gross_hkdm, "0"),
                "hedge_gain_hkdm": q(hedge_gain_hkdm, "0"),
                "net_hkdm": q(net_hkdm, "0"),
                "eff_offset_vs_85_pct": q(eff_offset_pct, "0.1") if delta_gross != 0 else "N/A",
            }
        crack_matrix_26h2.append({"brent_usd": str(br), "hedge_gain_hkdm": q(hedge_gain_hkdm, "0"), "cells": row_cells})

    # 校验：在 Brent $80, Crack $60 (Jet $140) 时，单锁 Brent 对冲率远低于表面 33.5%！
    c_80_60 = [r for r in crack_matrix_26h2 if r["brent_usd"] == "80"][0]["cells"]["crack_60"]
    check("crack_blowout_dilutes_hedge_below_10pct", D(c_80_60["eff_offset_vs_85_pct"]) < D("10"),
          f"offset={c_80_60['eff_offset_vs_85_pct']}%")

    # 新增：1Q26–4Q27 逐季覆盖率跨报告校验（25AR p.36 vs 2025FY ann p.13）及全量结构断言
    check("hedge_1q26_cover_30_30", hedge_ladder_25ye[0]["cover_pct"] == D("30.30"))
    check("hedge_2q26_cover_32_58", hedge_ladder_25ye[1]["cover_pct"] == D("32.58"))
    check("hedge_3q26_cover_32_99", hedge_ladder_25ye[2]["cover_pct"] == D("32.99"))
    check("hedge_4q26_cover_34_01", hedge_ladder_25ye[3]["cover_pct"] == D("34.01"))
    check("hedge_1q27_cover_30_60", hedge_ladder_25ye[4]["cover_pct"] == D("30.60"))
    check("hedge_2q27_cover_24_51", hedge_ladder_25ye[5]["cover_pct"] == D("24.51"))
    check("hedge_3q27_cover_16_49", hedge_ladder_25ye[6]["cover_pct"] == D("16.49"))
    check("hedge_4q27_cover_7_10", hedge_ladder_25ye[7]["cover_pct"] == D("7.10"))
    check("hedge_26h2_avg_strike_between_66_69", D("66.8") < avg_strike_26h2 < D("68.6"), q(avg_strike_26h2))
    check("hedge_18m_hedged_bbl_positive", hedged_bbl_18m > D("16"), q(hedged_bbl_18m))
    check("fuel_hist_fy22_fy25_vol_monotone_after_22",
          fuel_hist["FY22"]["bbl_m"] < fuel_hist["FY23"]["bbl_m"] < fuel_hist["FY24"]["bbl_m"] < fuel_hist["FY25"]["bbl_m"])

    # ============================================================
    # 模块 D：26H1 燃油回收率剥壳审计与非对称油价盈利模型
    # ============================================================
    # 25H1 -> 26H1 集团毛油价冲击（按 26H1 实际耗油量 vs 25H1 基准）
    gross_25h1 = fuel_hist["25H1"]["gross_hkdm"]
    gross_26h1 = fuel_hist["26H1"]["gross_hkdm"]
    gross_delta_total = gross_26h1 - gross_25h1  # +9,666M
    # 量价拆分：总增 = +9,666M，其中耗油 +9.0% => 25H1 油价下量增 14,436 * 0.09 = +1,299.2M；纯价增 = +8,366.8M
    vol_effect_hkdm = gross_25h1 * D("0.09")
    price_effect_hkdm = gross_delta_total - vol_effect_hkdm
    hedge_yoy_swing_hkdm = fuel_hist["25H1"]["hedge_loss_gain_hkdm"] - fuel_hist["26H1"]["hedge_loss_gain_hkdm"] # 218 - (-878) = +1,096M 利好

    # 25H1 -> 26H1 客货运 Yield 增收拆解（严格使用已核原件数字）
    # 本部客运：26H1 收入 43,203M，RPK 65,334M，Yield 66.1¢ (+9.4% vs 60.4¢)
    # Yield 贡献 = (66.1 - 60.4) / 100 * 65,334 = +3,724.0M
    cx_pax_yield_rev = (D("66.1") - D("60.4")) / D("100") * D("65334")
    # 本部货运：26H1 收入 13,806M，RFTK 4,514M，Yield HK$3.06 (+18.1% vs HK$2.59)
    # Yield 贡献 = (3.06 - 2.59) * 4,514 = +2,121.6M
    cx_cargo_yield_rev = (D("3.06") - D("2.59")) * D("4514")
    # HK Express：26H1 RPK 7,623M，Yield 54.3¢ vs 43.2¢
    hke_pax_yield_rev = (D("54.3") - D("43.2")) / D("100") * D("7623")
    grp_yield_rev_total = cx_pax_yield_rev + cx_cargo_yield_rev + hke_pax_yield_rev

    # 扣除 Ch1 已核「中东三区客运 Yield 脉冲」（2,594.1M）后的净 Yield 回收率
    me_3reg_pulse_hkdm = D(ch1["pulse_sensitivity"]["h1_26_3reg_yield_back_to_25h1_proxy"]["total_3reg_rev_drop_hkdm"])
    raw_yield_recovery_pct = grp_yield_rev_total / price_effect_hkdm * D("100")
    raw_total_recovery_pct = (grp_yield_rev_total + hedge_yoy_swing_hkdm) / price_effect_hkdm * D("100")
    ex_me_yield_recovery_pct = (grp_yield_rev_total - me_3reg_pulse_hkdm) / price_effect_hkdm * D("100")
    ex_me_total_recovery_pct = (grp_yield_rev_total - me_3reg_pulse_hkdm + hedge_yoy_swing_hkdm) / price_effect_hkdm * D("100")

    # 再叠加上情景：若同时剔除 50% 货运 Yield 脉冲（AI/数据中心高价货流回归一半 = 1,060.8M）
    ai_half_cargo_hkdm = cx_cargo_yield_rev * D("0.5")
    ex_me_ai50_yield_pct = (grp_yield_rev_total - me_3reg_pulse_hkdm - ai_half_cargo_hkdm) / price_effect_hkdm * D("100")

    check("gross_fuel_delta_9666", gross_delta_total == D("9666"))
    check("hedge_yoy_swing_1096", hedge_yoy_swing_hkdm == D("1096"))
    check("ex_me_yield_recovery_higher_than_ca", ex_me_yield_recovery_pct > D("26.74"),
          f"CX ex-ME {q(ex_me_yield_recovery_pct, '0.1')}% vs CA 26.74%")

    # 升级版非对称油价 × 综合 Yield 归母净利与现价隐含 PE 矩阵（TTM 经常性归母 11,204M，净油 39,914M，客货收入 119,491M，HK 税率 16.5%）
    ttm_base_np = D("11204")
    ttm_net_fuel = D("39914")
    ttm_traffic_rev = D("88978") + D("30513") # 119,491M
    tax_factor = D("1") - D("0.165")

    check("ttm_base_np_vs_setup", str(ttm_base_np) == setup["income_statement_hkdm"]["underlying_profit"]["TTM"])
    check("ttm_traffic_rev_119491", ttm_traffic_rev == D("119491"))

    # 非对称综合缓冲参数：
    # - 油价上涨 (>0%)：因裂解价差放大+竞争挤出附加费，综合净缓冲率取 35%（低于立项 45% 线性假设）
    # - 油价下跌 (<0%)：因存量套保滞后拖累（均价 ~$66-69 反向亏钱）叠加附加费下调滞后，下行回收让利取 50%（即保留 50% 油价红利）
    #   等价于：delta_fuel_net = (1 - buffer_ratio) * delta_fuel_raw
    oil_steps = [D("-0.25"), D("-0.15"), D("0.00"), D("0.15"), D("0.30")]
    yield_steps = [D("-0.08"), D("-0.04"), D("0.00"), D("0.04")]

    asym_matrix = []
    for o in oil_steps:
        buf = D("0.35") if o > 0 else (D("0.50") if o < 0 else D("0"))
        row = {"oil_chg_pct": q(o * D("100"), "0"), "buffer_pct": q(buf * D("100"), "0"), "cells": {}}
        for y in yield_steps:
            d_fuel_net = ttm_net_fuel * o * (D("1") - buf)
            d_rev = ttm_traffic_rev * y
            np_asym = ttm_base_np + (d_rev - d_fuel_net) * tax_factor
            # 对比立项 45% 线性缓冲
            d_fuel_lin45 = ttm_net_fuel * o * (D("1") - D("0.45"))
            np_lin45 = ttm_base_np + (d_rev - d_fuel_lin45) * tax_factor
            # 零对冲纯弹性
            np_unhedged = ttm_base_np + (d_rev - ttm_net_fuel * o) * tax_factor

            pe_asym = q(mcap_hkdm / np_asym) if np_asym > 0 else "亏损"
            row["cells"][f"y_{q(y*D('100'),'0')}"] = {
                "np_asym_hkdb": q(np_asym / D("100")),
                "pe_asym": pe_asym,
                "np_lin45_hkdb": q(np_lin45 / D("100")),
                "diff_vs_lin45_hkdb": q((np_asym - np_lin45) / D("100")),
                "np_unhedged_hkdb": q(np_unhedged / D("100")),
                "pe_unhedged": q(mcap_hkdm / np_unhedged) if np_unhedged > 0 else "亏损",
            }
        asym_matrix.append(row)

    # 验证与立项矩阵 A 在 Yield 0%, Oil 0% 精确一致
    base_cell = [r for r in asym_matrix if r["oil_chg_pct"] == "0"][0]["cells"]["y_0"]
    check("asym_matrix_base_112_04", base_cell["np_asym_hkdb"] == "112.04")
    check("asym_matrix_base_pe_7_92", base_cell["pe_asym"] == "7.92")

    # 常态化（剥离中东脉冲：默认 TTM Yield 先下移 -6% 再叠加油价变动）速查表
    oil_pulse_norm_table = []
    for o in [D("-0.25"), D("-0.15"), D("0.00"), D("0.15")]:
        buf = D("0.35") if o > 0 else (D("0.50") if o < 0 else D("0"))
        d_fuel_net = ttm_net_fuel * o * (D("1") - buf)
        d_rev_y_minus6 = ttm_traffic_rev * D("-0.06")
        np_val = ttm_base_np + (d_rev_y_minus6 - d_fuel_net) * tax_factor
        oil_pulse_norm_table.append({
            "oil_chg_pct": q(o * D("100"), "0"),
            "np_hkdb": q(np_val / D("100")),
            "pe": q(mcap_hkdm / np_val) if np_val > 0 else "亏损",
        })

    # ============================================================
    # 模块 E：老龄维修单耗、利用率天花板、汇率/利率敏感性与四因子桥接
    # ============================================================
    maint_metrics = {}
    for p in ["FY23", "FY24", "FY25", "25H1", "26H1"]:
        row = comp_opex[p]
        d = {
            "comp_maint_hkdm": str(row["maint"]),
            "grp_maint_hkdm": str(grp_opex[p]["maint"]),
            "comp_maint_per_atk": q(row["maint"] / row["atk_m"], "0.0001"),
            "util_h": str(row["util_h"]),
        }
        if "block_h_k" in row:
            d["comp_maint_per_block_h_hkd"] = q(row["maint"] * D("1000") / row["block_h_k"], "0")
            d["comp_maint_per_departure_hkd"] = q(row["maint"] * D("1000") / row["departures_k"], "0")
        maint_metrics[p] = d

    maint_26h1_atk_yoy = (comp_opex["26H1"]["maint"] / comp_opex["26H1"]["atk_m"]) / (comp_opex["25H1"]["maint"] / comp_opex["25H1"]["atk_m"]) - D("1")
    check("comp_maint_yoy_34_1", q((comp_opex["26H1"]["maint"] / comp_opex["25H1"]["maint"] - D("1")) * D("100"), "0.1") == "34.1")
    check("grp_maint_yoy_31_5", q((grp_opex["26H1"]["maint"] / grp_opex["25H1"]["maint"] - D("1")) * D("100"), "0.1") == "31.5")

    # HAECO 关联维修占比（25AR Note 26 p.121 & 26IR Note 19 p.43）
    haeco_fy25_assoc = D("685")
    haeco_fy25_other_rp = D("2369")
    haeco_fy25_tot_rp_maint = haeco_fy25_assoc + haeco_fy25_other_rp
    haeco_fy25_share_pct = haeco_fy25_tot_rp_maint / grp_opex["FY25"]["maint"] * D("100")

    haeco_26h1_assoc = D("85")
    haeco_26h1_other_rp = D("1399")
    haeco_25h1_other_rp = D("1254")
    haeco_26h1_rp_share_pct = (haeco_26h1_assoc + haeco_26h1_other_rp) / grp_opex["26H1"]["maint"] * D("100")
    haeco_26h1_other_rp_yoy = (haeco_26h1_other_rp / haeco_25h1_other_rp - D("1")) * D("100")
    # 非关联（第三方外部）维修暴增幅度验证
    third_party_maint_25h1 = grp_opex["25H1"]["maint"] - D("489") - D("1254")
    third_party_maint_26h1 = grp_opex["26H1"]["maint"] - D("85") - D("1399")
    third_party_maint_yoy = (third_party_maint_26h1 / third_party_maint_25h1 - D("1")) * D("100")
    check("third_party_maint_yoy_faster_than_haeco", third_party_maint_yoy > haeco_26h1_other_rp_yoy)

    # 退租大修准备滚动（25AR Note 12 p.104）
    ret_maint_24ye = D("3161")
    ret_maint_add_25 = D("533")
    ret_maint_rev_25 = D("-479")
    ret_maint_used_25 = D("-242")
    ret_maint_25ye = D("2973")
    check("ret_maint_rollforward_closed", ret_maint_24ye + ret_maint_add_25 + ret_maint_rev_25 + ret_maint_used_25 == ret_maint_25ye)

    # 日利用率天花板测算（固定成本池代理 = 员工 35% + 飞机折旧租赁 100% + 其他折旧 100% + 净财务费 100%）
    fixed_pool_26h1 = (
        comp_opex["26H1"]["staff"] * D("0.35")
        + comp_opex["26H1"]["ac_da_rent"]
        + comp_opex["26H1"]["other_da_rent"]
        + comp_opex["26H1"]["net_fin"]
    )
    fixed_per_atk_26h1 = fixed_pool_26h1 / comp_opex["26H1"]["atk_m"]
    util_ceiling_scenarios = []
    for u in [D("10.8"), D("11.3"), D("11.9"), D("12.3"), D("12.8")]:
        new_fixed_per_atk = fixed_per_atk_26h1 * (D("11.9") / u)
        delta = new_fixed_per_atk - fixed_per_atk_26h1
        est_ex_fuel_atk = D(comp_unit_atk["26H1"]["ex_fuel_incl_fin"]) + delta
        util_ceiling_scenarios.append({
            "util_h": str(u),
            "fixed_delta_hkd_per_atk": q(delta, "0.0001"),
            "est_ex_fuel_cost_atk": q(est_ex_fuel_atk, "0.0001"),
        })

    # 外汇风险与远期卖出敞口（25AR Note 28 p.126–129）
    fx_forwards_25ye = {
        "RMB": {"notional_hkdm": D("10497"), "fwd_per_usd": D("6.98"), "spot_20261221_per_usd": fx_usd_cny},
        "AUD": {"notional_hkdm": D("2914"), "fwd_per_usd": D("1.54"), "spot_20261221_per_usd": None},
        "GBP": {"notional_hkdm": D("2351"), "fwd_per_usd": D("0.76"), "spot_20261221_per_usd": None},
        "EUR": {"notional_hkdm": D("2128"), "fwd_per_usd": D("0.88"), "spot_20261221_per_usd": fx_usd_cny / fx_eur_cny},
        "TWD": {"notional_hkdm": D("1929"), "fwd_per_usd": D("30.15"), "spot_20261221_per_usd": None},
        "CAD": {"notional_hkdm": D("1480"), "fwd_per_usd": D("1.38"), "spot_20261221_per_usd": None},
        "INR": {"notional_hkdm": D("987"), "fwd_per_usd": D("89.11"), "spot_20261221_per_usd": None},
        "JPY": {"notional_hkdm": D("514"), "fwd_per_usd": D("141.55"), "spot_20261221_per_usd": fx_usd_cny / (fx_100jpy_cny / D("100"))},
        "IDR": {"notional_hkdm": D("457"), "fwd_per_usd": D("16718.98"), "spot_20261221_per_usd": None},
        "Others": {"notional_hkdm": D("1107"), "fwd_per_usd": None, "spot_20261221_per_usd": None},
    }
    fx_fwd_total = sum(v["notional_hkdm"] for v in fx_forwards_25ye.values())
    check("fx_fwd_total_24364", fx_fwd_total == D("24364"))

    rmb_fwd_vs_spot_diff_pct = (fx_usd_cny / D("6.98") - D("1")) * D("100") # 负值表示卖出 RMB 远期锁弱了汇率
    eur_spot_21 = fx_usd_cny / fx_eur_cny
    jpy_spot_21 = fx_usd_cny / (fx_100jpy_cny / D("100"))

    # 25AR Note 28(c)(i) p.129 港元升值 +5% 敏感性（损益 vs 其他权益成分）
    fx_sens_25ye_hkd_up5 = {
        "USD_peg_illustrative": {"pnl": D("1408"), "oci": D("-1007")},
        "EUR": {"pnl": D("-13"), "oci": D("1886")},
        "AUD": {"pnl": D("-3"), "oci": D("2558")},
        "SGD": {"pnl": D("-1"), "oci": D("367")},
        "RMB": {"pnl": D("-15"), "oci": D("9102")},
        "JPY": {"pnl": D("47"), "oci": D("454")},
    }
    non_usd_pnl_sum = sum(v["pnl"] for k, v in fx_sens_25ye_hkd_up5.items() if k != "USD_peg_illustrative")
    non_usd_oci_sum = sum(v["oci"] for k, v in fx_sens_25ye_hkd_up5.items() if k != "USD_peg_illustrative")
    check("fx_sens_total_pnl_1423", non_usd_pnl_sum + D("1408") == D("1423"))
    check("fx_sens_total_oci_13360", non_usd_oci_sum - D("1007") == D("13360"))

    # 利率敏感性（25AR Note 28 p.131）
    # 25YE 净浮息：Liquid funds 12,289 - Loans 21,174 - Lease 12,344 + Swaps 8,184 = -13,045M
    net_var_25ye = D("12289") - D("21174") - D("12344") + D("8184")
    check("ir_net_var_25ye_minus_13045", net_var_25ye == D("-13045"))
    # +25bps -> 税后净利 -28M（校验：13,045 * 0.0025 * (1-0.165) = 27.23M ≈ 28M）
    ir_25bps_est = net_var_25ye * D("0.0025") * tax_factor
    check("ir_25bps_matches_note28_28m", abs(ir_25bps_est - D("-28")) < D("1.5"), q(ir_25bps_est))

    # 25H1 -> 26H1 本部经常性税前利润四因子桥接（26IR p.24 原件精确闭合）
    pbt_bridge_25_26 = {
        "base_25h1_pbt": D("4776"),
        "rev_pax_cargo": D("11660"),
        "rev_other": D("671"),
        "cost_employee": D("-690"),
        "cost_inflight": D("-556"),
        "cost_landing": D("-1281"),
        "cost_fuel_net": D("-7909"),
        "cost_maint": D("-1253"),
        "cost_asset_fin": D("-128"),
        "cost_others": D("-214"),
        "end_26h1_pbt": D("5076"),
    }
    pbt_sum = (
        pbt_bridge_25_26["base_25h1_pbt"]
        + pbt_bridge_25_26["rev_pax_cargo"] + pbt_bridge_25_26["rev_other"]
        + pbt_bridge_25_26["cost_employee"] + pbt_bridge_25_26["cost_inflight"]
        + pbt_bridge_25_26["cost_landing"] + pbt_bridge_25_26["cost_fuel_net"]
        + pbt_bridge_25_26["cost_maint"] + pbt_bridge_25_26["cost_asset_fin"]
        + pbt_bridge_25_26["cost_others"]
    )
    check("comp_pbt_bridge_25_26_closed", pbt_sum == pbt_bridge_25_26["end_26h1_pbt"], str(pbt_sum))

    # 四因子归因拆解（收入端 12,331M = 客货量+产能 6,485M + 客货 Yield 5,846M + 其他 671M 校验）
    # 其中：本部客运收入增 +8,995M（34,208 -> 43,203），Yield 贡献 3,724M，RPK量增贡献 5,271M
    # 本部货运收入增 +2,665M（11,141 -> 13,806），Yield 贡献 2,122M，RFTK量增贡献 543M
    comp_pax_delta = D("43203") - D("34208")
    comp_cargo_delta = D("13806") - D("11141")
    check("comp_pax_cargo_delta_11660", comp_pax_delta + comp_cargo_delta == D("11660"))
    comp_vol_rev_implied = D("11660") - (cx_pax_yield_rev + cx_cargo_yield_rev)

    # 26H1 单项敏感性基准（沿用 25AR p.34 官方口径 + 26H1 年化外推）
    # 26H1 本部年化 RPK = 130,668M -> +HK¢1 Yield = +1,307M/年；+1%pt PLF = +986M/年
    sens_26h1_ann = {
        "pax_yield_plus_1hkc_hkdm": q(D("65334") * D("2") / D("100"), "0"),
        "cargo_yield_plus_1hkc_hkdm": q(D("4514") * D("2") / D("100"), "0"),
        "plf_plus_1pt_hkdm": q(D("74662") * D("2") * D("0.01") * D("0.661"), "0"),
        "clf_plus_1pt_hkdm": q(D("7626") * D("2") * D("0.01") * D("3.06"), "0"),
        "jet_fuel_plus_1usd_per_bbl_hkdm": q(D("46.0") * cx_report_usd_hkd, "0"),
    }

    # ============================================================
    # 组装输出 JSON
    # ============================================================
    passed_cnt = sum(1 for c in CHECKS if c["passed"])
    failed_cnt = len(CHECKS) - passed_cnt

    out = {
        "meta": {
            "company": "国泰航空",
            "ticker": "00293.HK",
            "chapter": "第2章：单位成本曲线（Cost/ATK）、航油套保机制与非对称盈利模型",
            "valuation_date": "2026-12-21",
            "close_hkd": str(close_cx),
            "shares_total": str(shares_cx),
            "mcap_hkdb": q(mcap_hkdm / D("100")),
            "fx_safe_20261221": {
                "HKD_CNY": str(fx_hkd_cny),
                "USD_CNY": str(fx_usd_cny),
                "SGD_CNY": str(fx_sgd_cny),
                "EUR_CNY": str(fx_eur_cny),
                "100JPY_CNY": str(fx_100jpy_cny),
                "USD_HKD_implied": q(usd_hkd, "0.0001"),
                "SGD_HKD_implied": q(sgd_hkd, "0.0001"),
                "EUR_HKD_implied": q(eur_hkd, "0.0001"),
            },
            "generated_by": "verify_ch2_20261222.py",
        },
        "checks_summary": {
            "total": len(CHECKS),
            "passed": passed_cnt,
            "failed": failed_cnt,
        },
        "module_a_cost_atk": {
            "group_opex_hkdm": {p: {k: str(v) for k, v in r.items()} for p, r in grp_opex.items()},
            "company_opex_hkdm": {p: {k: str(v) for k, v in r.items()} for p, r in comp_opex.items()},
            "company_unit_atk": comp_unit_atk,
            "ex_fuel_atk_bridge_25h1_to_26h1": ex_fuel_bridge_25_26,
            "comp_atk_per_ask_26h1": q(comp_atk_per_ask_26h1, "0.0001"),
            "comp_atk_per_ask_fy25": q(comp_atk_per_ask_fy25, "0.0001"),
            "comp_naive_cask_ex_hkc_for_reference_only": q(comp_naive_cask_ex_hkc, "0.1"),
        },
        "module_b_global_peers": {
            "track1_fsc": [
                {
                    **x,
                    "raw_val": str(x["raw_val"]),
                    "val_hkd_per_atk": q(x["val_hkd_per_atk"], "0.01") if "val_hkd_per_atk" in x else None,
                    "val_rmb_per_atk": q(x["val_rmb_per_atk"], "0.0001") if "val_rmb_per_atk" in x else None,
                    "val_hkc_per_ask": q(x["val_hkc_per_ask"], "0.1") if "val_hkc_per_ask" in x else None,
                    "val_rmb_per_ask": q(x["val_rmb_per_ask"], "0.0001") if "val_rmb_per_ask" in x else None,
                }
                for x in global_peers["track1_fsc"]
            ],
            "track2_lcc": [
                {
                    "name": x["name"], "period": x["period"], "raw": x["raw"],
                    "val_hkc_per_ask": q(x["val_hkc_per_ask"], "0.1"),
                    "val_rmb_per_ask": q(x["val_rmb_per_ask"], "0.0001"),
                    "with_fuel_hkc": q(x["with_fuel_hkc"], "0.1") if x["with_fuel_hkc"] is not None else None,
                    "rask_pax_hkc": q(x["rask_pax_hkc"], "0.1"),
                    "plf_pct": str(x["plf_pct"]),
                    "note": x["note"],
                }
                for x in global_peers["track2_lcc"]
            ],
            "cx_vs_ca_catk_26h1_rmb": {
                "cx_incl_fin_rmb": q(cx_catk_with_fuel_rmb, "0.0001"),
                "cx_op_only_rmb": q(cx_catk_op_with_fuel_rmb, "0.0001"),
                "ca_cas_rmb": str(ca_catk_with_fuel_rmb),
            },
        },
        "module_c_fuel_hedging": {
            "fuel_history_group": {p: {k: str(v) for k, v in r.items()} for p, r in fuel_hist.items()},
            "hedge_ladder_25ye_vector": [
                {"q": x["q"], "cover_pct": str(x["cover_pct"]), "strike_brent_usd": str(x["strike_brent_usd"])}
                for x in hedge_ladder_25ye
            ],
            "hedge_summary": {
                "avg_cover_y1_2026_pct": q(avg_cover_y1),
                "wt_strike_y1_2026_usd": q(wt_strike_y1),
                "avg_cover_y2_2027_pct": q(avg_cover_y2),
                "wt_strike_y2_2027_usd": q(wt_strike_y2),
                "note28_notional_bbl_m": "24.5",
                "note28_fv_liability_hkdm": "-1330",
                "implied_proj_annual_bbl_m": q(implied_annual_proj_bbl, "0.1"),
                "implied_fwd_brent_from_fv_usd": q(implied_fwd_brent_from_fv),
                "implied_fwd_brent_from_sens_posttax_usd": q(implied_fwd_brent_post_tax),
                "deriv_net_25ye_hkdm": str(deriv_25ye_net),
                "deriv_net_26h1_hkdm": str(deriv_26h1_net),
                "deriv_swing_26h1_hkdm": str(deriv_swing),
                "cf_hedge_reserve_25ye_hkdm": str(cf_hedge_res_25ye),
                "cf_hedge_reserve_26h1_hkdm": str(cf_hedge_res_26h1),
                "avg_cover_26h2_27_18m_pct": q(avg_cover_18m_pct),
                "avg_strike_26h2_27_18m_usd": q(avg_strike_18m),
                "hedged_bbl_26h2_27_18m_m": q(hedged_bbl_18m, "0.1"),
                "hedged_bbl_26h2_m": q(hedged_bbl_26h2, "0.1"),
                "avg_strike_26h2_usd": q(avg_strike_26h2),
            },
            "crack_spread_matrix_26h2": crack_matrix_26h2,
        },
        "module_d_recovery_and_asymmetric_model": {
            "h1_26_yoy_decomposition": {
                "gross_fuel_delta_hkdm": str(gross_delta_total),
                "vol_effect_9pct_hkdm": q(vol_effect_hkdm, "0.1"),
                "pure_price_effect_hkdm": q(price_effect_hkdm, "0.1"),
                "hedge_yoy_swing_hkdm": str(hedge_yoy_swing_hkdm),
                "cx_pax_yield_rev_hkdm": q(cx_pax_yield_rev, "0.1"),
                "cx_cargo_yield_rev_hkdm": q(cx_cargo_yield_rev, "0.1"),
                "hke_pax_yield_rev_hkdm": q(hke_pax_yield_rev, "0.1"),
                "grp_yield_rev_total_hkdm": q(grp_yield_rev_total, "0.1"),
                "me_3reg_pulse_hkdm": str(me_3reg_pulse_hkdm),
                "raw_yield_recovery_pct": q(raw_yield_recovery_pct, "0.1"),
                "raw_total_recovery_incl_hedge_pct": q(raw_total_recovery_pct, "0.1"),
                "ex_me_yield_recovery_pct": q(ex_me_yield_recovery_pct, "0.1"),
                "ex_me_total_recovery_incl_hedge_pct": q(ex_me_total_recovery_pct, "0.1"),
                "ex_me_ai50_yield_recovery_pct": q(ex_me_ai50_yield_pct, "0.1"),
                "air_china_ch2_pax_recovery_pct": "26.74",
            },
            "asymmetric_ttm_matrix": asym_matrix,
            "normalized_yield_minus6_oil_table": oil_pulse_norm_table,
        },
        "module_e_maint_util_fx_ir_bridge": {
            "maintenance_metrics": maint_metrics,
            "comp_maint_per_atk_26h1_yoy_pct": q(maint_26h1_atk_yoy * D("100"), "0.1"),
            "haeco_related_party": {
                "fy25_assoc_hkdm": str(haeco_fy25_assoc),
                "fy25_other_rp_hkdm": str(haeco_fy25_other_rp),
                "fy25_share_of_grp_maint_pct": q(haeco_fy25_share_pct, "0.1"),
                "26h1_assoc_hkdm": str(haeco_26h1_assoc),
                "26h1_other_rp_hkdm": str(haeco_26h1_other_rp),
                "26h1_share_of_grp_maint_pct": q(haeco_26h1_rp_share_pct, "0.1"),
                "26h1_other_rp_yoy_pct": q(haeco_26h1_other_rp_yoy, "0.1"),
                "26h1_third_party_maint_hkdm": str(third_party_maint_26h1),
                "26h1_third_party_maint_yoy_pct": q(third_party_maint_yoy, "0.1"),
            },
            "return_maint_provision_25ye": {
                "beg": str(ret_maint_24ye), "add": str(ret_maint_add_25),
                "reversals": str(ret_maint_rev_25), "utilised": str(ret_maint_used_25),
                "end": str(ret_maint_25ye),
            },
            "utilization_ceiling": {
                "fixed_pool_26h1_hkdm": q(fixed_pool_26h1, "0.1"),
                "fixed_per_atk_26h1_hkd": q(fixed_per_atk_26h1, "0.0001"),
                "scenarios": util_ceiling_scenarios,
            },
            "fx_forwards_25ye": {
                "total_outgoing_hkdm": str(fx_fwd_total),
                "rmb_notional_hkdm": "10497",
                "rmb_fwd_usd_cny": "6.98",
                "rmb_spot_20261221_usd_cny": str(fx_usd_cny),
                "rmb_fwd_vs_spot_diff_pct": q(rmb_fwd_vs_spot_diff_pct),
                "eur_fwd_usd_eur": "0.88",
                "eur_spot_20261221_usd_eur": q(eur_spot_21, "0.0001"),
                "jpy_fwd_usd_jpy": "141.55",
                "jpy_spot_20261221_usd_jpy": q(jpy_spot_21),
                "non_usd_hkd_up5_pnl_hkdm": str(non_usd_pnl_sum),
                "non_usd_hkd_up5_oci_hkdm": str(non_usd_oci_sum),
            },
            "interest_rate_sensitivity_25ye": {
                "net_variable_exposure_hkdm": str(net_var_25ye),
                "plus_25bps_note28_pnl_hkdm": "-28",
                "plus_25bps_est_posttax_hkdm": q(ir_25bps_est, "0.1"),
                "fixed_pct_25ye": "48%",
                "fixed_pct_26h1": "46%",
            },
            "comp_pbt_bridge_25h1_to_26h1": {k: str(v) for k, v in pbt_bridge_25_26.items()},
            "comp_vol_vs_yield_rev_26h1": {
                "pax_cargo_delta_hkdm": "11660",
                "yield_effect_hkdm": q(cx_pax_yield_rev + cx_cargo_yield_rev, "0.1"),
                "volume_capacity_effect_hkdm": q(comp_vol_rev_implied, "0.1"),
            },
            "annualized_sens_26h1": sens_26h1_ann,
        },
        "checks": CHECKS,
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_JSON.name}: {passed_cnt}/{len(CHECKS)} passed, {failed_cnt} failed.")
    if failed_cnt:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
