#!/usr/bin/env python3
"""
天坛生物 (600161.SH) 第二章独立 28 位精度 Decimal 复算与对账脚本
研究主题: 三大基地产能爬坡、高附加值新品管线与吨浆产值天花板审计
输出: research/AH-Share-Investment-Research/天坛生物/原始资料/天坛生物_三大基地产能新品管线与吨浆产值复算_20261218.json
"""

from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List

getcontext().prec = 28

ROOT = Path(__file__).resolve().parent
SETUP_JSON = ROOT / "天坛生物_立项复算_20261218.json"
CH1_JSON = ROOT / "天坛生物_业务全景采浆网络与税改周期复算_20261218.json"
HL_JSON = ROOT.parent.parent / "华兰生物" / "原始资料" / "华兰生物_立项复算_20261218.json"
OUT_JSON = ROOT / "天坛生物_三大基地产能新品管线与吨浆产值复算_20261218.json"


def D(val: Any) -> Decimal:
    return Decimal(str(val))


def q2(x: Decimal) -> Decimal:
    return x.quantize(D("0.01"), rounding=ROUND_HALF_UP)


def q4(x: Decimal) -> Decimal:
    return x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)


YI = D("100000000")
WAN = D("10000")

checks: List[Dict[str, Any]] = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0.01")) -> None:
    diff = abs(lhs - rhs)
    ok = diff <= tol
    checks.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: lhs={lhs} vs rhs={rhs}, diff={diff} > tol={tol}")


def check_true(name: str, cond: bool, detail: str = "") -> None:
    checks.append({
        "name": name,
        "detail": detail,
        "passed": bool(cond),
    })
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")


def main() -> None:
    setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
    ch1 = json.loads(CH1_JSON.read_text(encoding="utf-8"))
    hl = json.loads(HL_JSON.read_text(encoding="utf-8"))

    # =========================================================================
    # 0. 基线锚点与第1章交叉核对
    # =========================================================================
    close_price = D("11.11")
    shares = D("1977371446")
    mcap_yi = (close_price * shares) / YI
    equity_26q3_yi = D(ch1["market_anchor"]["equity_26q3_yi"])
    check("anchor_mcap_yi", q4(mcap_yi), D(setup["market_anchor_20261218"]["market_cap_yi"]), D("0.0001"))
    check("anchor_pb_26q3", q4(mcap_yi / equity_26q3_yi), D(ch1["market_anchor"]["pb_26q3"]), D("0.0001"))

    ttm_rev_yi = D(ch1["six_year_pl"]["TTM"]["rev_yi"])
    ttm_gp_yi = D(ch1["six_year_pl"]["TTM"]["gp_yi"])
    ttm_np_parent_yi = D(ch1["six_year_pl"]["TTM"]["np_parent_yi"])
    ttm_np_total_yi = D(ch1["six_year_pl"]["TTM"]["np_total_yi"])
    check("ttm_rev_sync", ttm_rev_yi, D("55.5506"), D("0.0001"))
    check("ttm_np_parent_sync", ttm_np_parent_yi, D("7.0014"), D("0.0001"))

    # =========================================================================
    # 1. 七大生产子公司与核心资产平台核对 (单位: 元/万元)
    # =========================================================================
    # 成都蓉生 (持股74.0050%, 少数25.9950%)
    rongsheng = {
        "ownership_pct": D("74.0050"),
        "minority_pct": D("25.9950"),
        "FY24": {"assets_wan": D("1422942.76"), "net_assets_wan": D("1302977.48"), "rev_wan": D("601681.97"), "np_wan": D("228252.01"), "ocf_wan": D("94134.93")},
        "FY25": {"assets_wan": D("1532404.27"), "net_assets_wan": D("1385129.28"), "rev_wan": D("614961.59"), "np_wan": D("162605.01"), "ocf_wan": D("47171.06")},
        "26H1": {"assets_wan": D("1540390.77"), "net_assets_wan": D("1409192.22"), "rev_wan": D("258611.19"), "np_wan": D("49062.94"), "ocf_wan": D("34234.30")},
    }
    check("rongsheng_fy25_rev_share_pct", q2(rongsheng["FY25"]["rev_wan"] * WAN / D(ch1["six_year_pl"]["FY25"]["rev_yuan"]) * 100), D("99.70"), D("0.01"))
    check("rongsheng_26h1_rev_share_pct", q2(rongsheng["26H1"]["rev_wan"] * WAN / D(ch1["six_year_pl"]["26H1"]["rev_yuan"]) * 100), D("99.64"), D("0.01"))
    check("rongsheng_26h1_np_yoy_pct", q2((rongsheng["26H1"]["np_wan"] - D("93397.62")) / D("93397.62") * 100), D("-47.47"), D("0.02"))

    # 天坛西安 (直投63.6962%, 少数36.3038%, 2022-09-30并表)
    xian = {
        "ownership_pct": D("63.6962"),
        "minority_pct": D("36.3038"),
        "FY24": {"assets_wan": D("24391.98"), "liab_wan": D("31281.52"), "net_assets_wan": D("-6889.54"), "rev_wan": D("30.82"), "np_wan": D("-8580.15"), "ocf_wan": D("-7791.80")},
        "FY25": {"assets_wan": D("23623.64"), "liab_wan": D("37801.44"), "net_assets_wan": D("-14177.80"), "rev_wan": D("73.76"), "np_wan": D("-7288.26"), "ocf_wan": D("-5834.23")},
        "26H1": {"assets_wan": D("23383.03"), "liab_wan": D("42146.27"), "net_assets_wan": D("-18763.24"), "rev_wan": D("19.64"), "np_wan": D("-4585.45"), "ocf_wan": D("-3237.57")},
        "goodwill_orig_wan": D("4599.05"),
        "goodwill_imp_wan": D("4599.05"),
        "cg_book_wan": D("22301.85"),
        "cg_rec_wan": D("22900.00"),
    }
    check("xian_fy24_na", xian["FY24"]["assets_wan"] - xian["FY24"]["liab_wan"], xian["FY24"]["net_assets_wan"])
    check("xian_fy25_na", xian["FY25"]["assets_wan"] - xian["FY25"]["liab_wan"], xian["FY25"]["net_assets_wan"])
    check("xian_26h1_na", xian["26H1"]["assets_wan"] - xian["26H1"]["liab_wan"], xian["26H1"]["net_assets_wan"])
    check("xian_fy25_minor_np_match", q2(xian["FY25"]["np_wan"] * xian["minority_pct"] / 100), D("-2645.92"), D("0.02"))
    check("xian_26h1_minor_np_match", q2(xian["26H1"]["np_wan"] * xian["minority_pct"] / 100), D("-1664.69"), D("0.02"))
    xian_headroom_wan = xian["cg_rec_wan"] - xian["cg_book_wan"]
    check("xian_25ar_cg_headroom_wan", xian_headroom_wan, D("598.15"))

    # 中原瑞德 (天坛瑞德, 2024-10-31并表, 1.85亿美元收购: 股权1.378亿USD+还贷0.472亿USD)
    ruide = {
        "usd_total_m": D("185.00"),
        "usd_eq_m": D("137.80"),
        "usd_loan_m": D("47.20"),
        "fy23_plasma_tons": D("112.37"),
        "fy23_rev_yi": D("1.5001"),
        "fy23_np_yi": D("-2.7430"),
        "24_5m_rev_yi": D("0.2615"),
        "24_5m_np_yi": D("0.6959"),  # 含债务豁免
        "goodwill_yi": D("4.4422"),  # 444,217,328.99元 (由总商誉572,146,931.49减除已知其他项校验)
        "cg_book_25ye_yuan": D("861006562.21"),
        "cg_rec_25ye_yuan": D("869000000.00"),
    }
    check("ruide_usd_sum", ruide["usd_eq_m"] + ruide["usd_loan_m"], ruide["usd_total_m"])
    ruide_headroom_wan = (ruide["cg_rec_25ye_yuan"] - ruide["cg_book_25ye_yuan"]) / WAN
    check("ruide_25ar_cg_headroom_wan", q2(ruide_headroom_wan), D("799.34"), D("0.01"))
    check("ruide_cg_headroom_pct", q2((ruide["cg_rec_25ye_yuan"] - ruide["cg_book_25ye_yuan"]) / ruide["cg_book_25ye_yuan"] * 100), D("0.93"), D("0.01"))

    # 商誉原值与净值核对 (25AR p.150-151, 26H1 p.100)
    gw_items_orig = {
        "guizhou": D("93987046.86"),
        "xian": D("45990521.12"),
        "xiji": D("12073107.89"),
        "yunyang": D("8999707.56"),
        "wuxue": D("7413279.23"),
        "yunxi": D("3922385.64"),
        "shanyin": D("1538701.85"),
        "ruide": D("444212702.46"),
    }
    gw_total_orig = sum(gw_items_orig.values())
    check("gw_total_orig_25ye", gw_total_orig, D("618137452.61"), D("0.01"))
    gw_net_25ye = gw_total_orig - D("45990521.12")
    check("gw_total_net_25ye", gw_net_25ye, D("572146931.49"), D("0.01"))
    check("ruide_gw_share_of_net_pct", q2(gw_items_orig["ruide"] / gw_net_25ye * 100), D("77.64"), D("0.01"))

    # =========================================================================
    # 2. 固定资产、在建工程双口径对账与三大基地转固新增折旧精算
    # =========================================================================
    # 2.1 固定资产历年明细 (元)
    fa = {
        "24YE": {
            "gross": D("5562136490.63"), "acc_dep": D("2196333331.96"), "imp": D("58358773.01"), "net": D("3307444385.66"),
            "bldg_gross": D("2728094416.45"), "mach_gross": D("2574793945.95"),
            "dep_total": D("263093981.33"), "dep_bldg": D("78159259.16"), "dep_mach": D("160637884.79"),
            "cip_to_fa": D("221233147.70"), "cip_to_fa_bldg": D("195673261.62"), "cip_to_fa_mach": D("18080961.77"),
            "idle_gross": D("338570860.86"), "idle_net": D("45200253.73"),
            "idle_bldg_gross": D("108817926.83"), "idle_mach_gross": D("229752937.13"),
        },
        "25YE": {
            "gross": D("6180918586.62"), "acc_dep": D("2487173841.49"), "imp": D("58474868.06"), "net": D("3635269877.07"),
            "bldg_gross": D("2979848383.80"), "mach_gross": D("2927357804.12"),
            "dep_total": D("329171005.96"), "dep_bldg": D("96526550.40"), "dep_mach": D("201353404.38"),
            "cip_to_fa": D("553778485.34"), "cip_to_fa_bldg": D("246639194.54"), "cip_to_fa_mach": D("302393514.90"),
            "idle_bldg_gross": D("119119404.19"), "idle_mach_gross": D("224781968.60"),
            "idle_bldg_net": D("48154809.29"), "idle_mach_net": D("340786.52"),
        },
        "26H1": {
            "gross": D("6206387114.82"), "acc_dep": D("2652784026.00"), "imp": D("58474868.06"), "net": D("3495128220.76"),
            "bldg_gross": D("2983134358.05"), "mach_gross": D("2944734863.14"),
            "dep_total": D("174917360.72"), "dep_bldg": D("49448691.92"), "dep_mach": D("110508738.14"),
            "cip_to_fa": D("5470607.27"),
            "idle_bldg_gross": D("116784127.01"), "idle_mach_gross": D("237422699.36"),
            "idle_office_gross": D("15000.00"), "idle_elec_gross": D("190580.00"),
            "idle_bldg_net": D("40182062.38"), "idle_mach_net": D("5035923.31"),
            "idle_office_net": D("0.00"), "idle_elec_net": D("0.00"),  # 注: 电子设备净值按原值190580-折旧181051-减值3500=6029
        },
    }
    # 修正26H1闲置电子/办公净值原文: 办公750, 电子6029
    fa["26H1"]["idle_office_net"] = D("750.00")
    fa["26H1"]["idle_elec_net"] = D("6029.00")

    for yr in ["24YE", "25YE", "26H1"]:
        check(f"fa_net_ident_{yr}", fa[yr]["gross"] - fa[yr]["acc_dep"] - fa[yr]["imp"], fa[yr]["net"])

    idle_26h1_gross = fa["26H1"]["idle_bldg_gross"] + fa["26H1"]["idle_mach_gross"] + fa["26H1"]["idle_office_gross"] + fa["26H1"]["idle_elec_gross"]
    idle_26h1_net = fa["26H1"]["idle_bldg_net"] + fa["26H1"]["idle_mach_net"] + fa["26H1"]["idle_office_net"] + fa["26H1"]["idle_elec_net"]
    check("fa_idle_26h1_gross_yi", q2(idle_26h1_gross / YI), D("3.54"))
    check("fa_idle_26h1_net_yi", q2(idle_26h1_net / YI), D("0.45"))

    # 实际折旧率测算 (基于期初期末平均原值)
    avg_gross_25 = (fa["24YE"]["gross"] + fa["25YE"]["gross"]) / 2
    avg_gross_26h1 = (fa["25YE"]["gross"] + fa["26H1"]["gross"]) / 2
    avg_bldg_26h1 = (fa["25YE"]["bldg_gross"] + fa["26H1"]["bldg_gross"]) / 2
    avg_mach_26h1 = (fa["25YE"]["mach_gross"] + fa["26H1"]["mach_gross"]) / 2

    dep_rate_fy25 = fa["25YE"]["dep_total"] / avg_gross_25 * 100
    dep_26h1_ann = fa["26H1"]["dep_total"] * 2
    dep_rate_26h1_ann = dep_26h1_ann / avg_gross_26h1 * 100
    dep_rate_bldg_26h1 = (fa["26H1"]["dep_bldg"] * 2) / avg_bldg_26h1 * 100
    dep_rate_mach_26h1 = (fa["26H1"]["dep_mach"] * 2) / avg_mach_26h1 * 100

    check("fa_dep_26h1_ann_yi", q4(dep_26h1_ann / YI), D("3.4983"))
    check("fa_dep_rate_fy25_pct", q2(dep_rate_fy25), D("5.61"), D("0.01"))
    check("fa_dep_rate_26h1_ann_pct", q2(dep_rate_26h1_ann), D("5.65"), D("0.01"))
    check("fa_dep_rate_bldg_26h1_pct", q2(dep_rate_bldg_26h1), D("3.32"), D("0.01"))
    check("fa_dep_rate_mach_26h1_pct", q2(dep_rate_mach_26h1), D("7.53"), D("0.01"))

    # FY25 在建工程转固结构占比 (永安重组车间等新建现代厂房经验结构)
    fy25_bldg_mix = fa["25YE"]["cip_to_fa_bldg"] / fa["25YE"]["cip_to_fa"] * 100
    fy25_mach_mix = fa["25YE"]["cip_to_fa_mach"] / fa["25YE"]["cip_to_fa"] * 100
    check("fy25_cip_to_fa_bldg_mix", q2(fy25_bldg_mix), D("44.54"))
    check("fy25_cip_to_fa_mach_mix", q2(fy25_mach_mix), D("54.61"))

    # 2.2 在建工程双口径对账 (26H1 p.16 重大非股权投资 vs p.96-97 在建工程附注)
    # 附注(p.96-97) 元
    cip_note_26h1 = {
        "yunnan": {"budget": D("1612017102.62"), "begin": D("1319398978.15"), "add": D("21991659.21"), "to_fa": D("0.00"), "other_dec": D("0.00"), "end": D("1341390637.36"), "cum_pct": D("83.21"), "prog_pct": D("89.83")},
        "lanzhou": {"budget": D("1298551669.28"), "begin": D("813396580.18"), "add": D("59172624.42"), "to_fa": D("4035901.89"), "other_dec": D("0.00"), "end": D("868533302.71"), "cum_pct": D("70.96"), "prog_pct": D("70.96")},
        "station": {"budget": D("504364697.25"), "begin": D("23164462.55"), "add": D("35194803.81"), "to_fa": D("1434705.38"), "other_dec": D("0.00"), "end": D("56924560.98"), "cum_pct": D("11.57"), "prog_pct": D("11.57")},
        "other": {"budget": D("120284765.00"), "begin": D("20561709.34"), "add": D("4529567.93"), "to_fa": D("0.00"), "other_dec": D("4953132.93"), "end": D("20138144.34"), "cum_pct": D("20.86"), "prog_pct": D("20.86")},
    }
    for k_cip, v_cip in cip_note_26h1.items():
        check(f"cip_26h1_roll_{k_cip}", v_cip["begin"] + v_cip["add"] - v_cip["to_fa"] - v_cip["other_dec"], v_cip["end"])
    cip_26h1_total = sum(v["end"] for v in cip_note_26h1.values())
    check("cip_26h1_total_match", cip_26h1_total, D("2286986645.39"))
    check("cip_26h1_to_fa_total", sum(v["to_fa"] for v in cip_note_26h1.values()), fa["26H1"]["cip_to_fa"])

    # 26Q3 在建工程总值
    cip_26q3_yi = D("22.9471")
    check("cip_26q3_vs_26h1_diff_wan", q2((cip_26q3_yi * YI - cip_26h1_total) / WAN), D("772.34"), D("0.10"))

    # 重大非股权投资口径 (p.16, 万元)
    major_non_eq_26h1 = {
        "yunnan": {"total_inv_wan": D("165508.41"), "period_spend_wan": D("2435.86"), "cum_spend_wan": D("143931.29")},
        "lanzhou": {"total_inv_wan": D("136675.17"), "period_spend_wan": D("16399.09"), "cum_spend_wan": D("95392.52")},
        "guizhou": {"total_inv_wan": D("14997.91"), "period_spend_wan": D("2217.88"), "cum_spend_wan": D("3493.09")},
        "rf8_pkg": {"total_inv_wan": D("3980.27"), "period_spend_wan": D("12.07"), "cum_spend_wan": D("15.47")},
    }
    # 解释p.16与p.97的口径差额 (云南累计支出14.3931亿 vs 期末在建13.4139亿 差9792.23万; 兰州累计9.5393亿 vs 期末在建8.6853亿 差8539.19万)
    yn_diff_wan = major_non_eq_26h1["yunnan"]["cum_spend_wan"] - cip_note_26h1["yunnan"]["end"] / WAN
    lz_diff_wan = major_non_eq_26h1["lanzhou"]["cum_spend_wan"] - cip_note_26h1["lanzhou"]["end"] / WAN
    check("yn_p16_vs_p97_diff_wan", q2(yn_diff_wan), D("9792.23"))
    check("lz_p16_vs_p97_diff_wan", q2(lz_diff_wan), D("8539.19"))
    # 核对兰州已知累计转固: 25年3771.85万 + 26H1 403.59万 = 4175.44万 (余4363.75万为土地等无形资产及税费)
    lz_known_trans_wan = (D("37718478.47") + D("4035901.89")) / WAN
    check("lz_known_trans_wan", q2(lz_known_trans_wan), D("4175.44"))
    # 核对云南已知办公大楼转固 2024AR p.152 未办证房屋即含云南产业化基地办公大楼 5177.71万 + 2024转固等
    check_true("yn_diff_exceeds_5178w_bldg", yn_diff_wan > D("5177.71"), f"diff={yn_diff_wan}w")

    # 募投专项报告核对 (26H1 募集资金专项报告 p.6-7)
    ipo_2021_projects = {
        "rf8_workshop": {"committed_wan": D("39000.00"), "cum_wan": D("39016.97"), "26h1_rev_wan": D("7213.27"), "26h1_ben_wan": D("5731.25"), "ready": "2025-09"},
        "clinical": {"committed_wan": D("10000.00"), "cum_wan": D("10316.10"), "ready": "2026-12"},
        "yunnan": {"committed_wan": D("109000.00"), "cum_wan": D("111699.99"), "ready": "2026-12"},
        "lanzhou": {"committed_wan": D("96000.00"), "cum_wan": D("91459.11"), "ready": "2027-10"},
        "wc": {"committed_wan": D("79057.40"), "cum_wan": D("79922.84"), "ready": "N/A"},
    }
    check("ipo_2021_total_committed", sum(v["committed_wan"] for v in ipo_2021_projects.values()), D("333057.40"))
    check("ipo_2021_total_cum", sum(v["cum_wan"] for v in ipo_2021_projects.values()), D("332415.01"))
    # 期末余额 = 净额333057.40 + 利息净11154.10 - 累计使用332415.01 = 11796.49万
    check("ipo_2021_bal_26h1", D("333057.40") + D("11154.10") - D("332415.01"), D("11796.49"))

    # 2.3 转固新增折旧精算模型 (【条件测算】)
    # 资产池 A: 当前账面云南+兰州在建工程 = 13.4139 + 8.6853 = 22.0992 亿元
    pool_book_yi = (cip_note_26h1["yunnan"]["end"] + cip_note_26h1["lanzhou"]["end"]) / YI
    check("pool_book_yn_lz_yi", q4(pool_book_yi), D("22.0992"))
    # 资产池 B1: 云南+兰州预算剩余未转固全完工口径 (16.1202 + (12.9855 - 0.4175)) = 28.6882 亿元
    # 注: 兰州累计转固0.4175亿已进入固定资产折旧基数，其余为未来新增折旧池
    pool_budget_yn_lz_yi = (cip_note_26h1["yunnan"]["budget"] + cip_note_26h1["lanzhou"]["budget"]) / YI - lz_known_trans_wan / WAN
    check("pool_budget_yn_lz_yi", q4(pool_budget_yn_lz_yi), D("28.6882"))
    # 资产池 B2: 含贵州产能提升 (1.4998 亿，26H1已投入0.3493亿) -> 30.1880 亿元
    pool_budget_all3_yi = pool_budget_yn_lz_yi + major_non_eq_26h1["guizhou"]["total_inv_wan"] / WAN
    check("pool_budget_all3_yi", q4(pool_budget_all3_yi), D("30.1880"))

    # 三档综合年折旧率:
    # 保守(存量综合): 5.65%
    # 基准(45%房屋20年5%残值->4.75% + 55%设备12年5%残值->7.9167% = 6.4917% ≈ 6.50%)
    # 严格(45%房屋20年5%残值->4.75% + 55%设备10年5%残值->9.5000% = 7.3625% ≈ 7.36%)
    r_bldg_20y = D("0.95") / D("20")
    r_mach_12y = D("0.95") / D("12")
    r_mach_10y = D("0.95") / D("10")
    rate_cons = q4(dep_rate_26h1_ann / 100)  # 0.0565
    rate_base = D("0.45") * r_bldg_20y + D("0.55") * r_mach_12y  # 0.06491667
    rate_strict = D("0.45") * r_bldg_20y + D("0.55") * r_mach_10y  # 0.073625
    check("dep_rate_base_pct", q2(rate_base * 100), D("6.49"))
    check("dep_rate_strict_pct", q2(rate_strict * 100), D("7.36"))

    dep_scenarios = {}
    for pname, pool_yi in [("book_yn_lz_22_10", pool_book_yi), ("budget_yn_lz_28_69", pool_budget_yn_lz_yi), ("budget_all3_30_19", pool_budget_all3_yi)]:
        dep_scenarios[pname] = {}
        for rname, rval in [("conservative_5.65pct", rate_cons), ("base_6.49pct", rate_base), ("strict_7.36pct", rate_strict)]:
            add_dep_yi = pool_yi * rval
            new_total_dep_yi = (dep_26h1_ann / YI) + add_dep_yi
            gm_drag_pct = add_dep_yi / ttm_rev_yi * 100
            dep_scenarios[pname][rname] = {
                "pool_yi": str(q4(pool_yi)),
                "add_dep_yi": str(q4(add_dep_yi)),
                "new_total_dep_yi": str(q4(new_total_dep_yi)),
                "gm_drag_on_ttm_rev_pct": str(q2(gm_drag_pct)),
                "add_dep_share_of_ttm_parent_np_pct": str(q2(add_dep_yi / ttm_np_parent_yi * 100)),
            }

    check("dep_book_base_add_yi", D(dep_scenarios["book_yn_lz_22_10"]["base_6.49pct"]["add_dep_yi"]), D("1.4346"), D("0.001"))
    check("dep_all3_strict_add_yi", D(dep_scenarios["budget_all3_30_19"]["strict_7.36pct"]["add_dep_yi"]), D("2.2226"), D("0.001"))

    # 2.4 5,000吨+设计产能利用率与单吨固定折旧矩阵 (【条件测算】)
    # 基准总折旧对比: FY25(3.2917亿), 26H1年化(3.4983亿), 账面转固后基准(4.9329亿), 全预算三基地基准(5.4580亿)
    design_cap_tons = D("5000")
    dep_fy25_per_ton_wan = (fa["25YE"]["dep_total"] / WAN) / D("2801")
    check("fy25_dep_per_ton_wan", q2(dep_fy25_per_ton_wan), D("11.75"))

    dep_post_book_base_yi = D(dep_scenarios["book_yn_lz_22_10"]["base_6.49pct"]["new_total_dep_yi"])
    dep_post_all3_base_yi = D(dep_scenarios["budget_all3_30_19"]["base_6.49pct"]["new_total_dep_yi"])

    cap_util_matrix = []
    for tons in [D("2800"), D("3100"), D("3500"), D("4000"), D("4500")]:
        util_pct = tons / design_cap_tons * 100
        per_ton_curr_wan = (dep_26h1_ann / WAN) / tons
        per_ton_book_wan = (dep_post_book_base_yi * WAN) / tons
        per_ton_all3_wan = (dep_post_all3_base_yi * WAN) / tons
        cap_util_matrix.append({
            "plasma_tons": str(tons),
            "util_on_5000t_pct": str(q2(util_pct)),
            "curr_dep_per_ton_wan": str(q2(per_ton_curr_wan)),
            "post_book_yn_lz_dep_per_ton_wan": str(q2(per_ton_book_wan)),
            "post_budget_all3_dep_per_ton_wan": str(q2(per_ton_all3_wan)),
            "incremental_dep_per_ton_wan_book": str(q2(per_ton_book_wan - dep_fy25_per_ton_wan)),
            "incremental_dep_per_ton_wan_all3": str(q2(per_ton_all3_wan - dep_fy25_per_ton_wan)),
        })
    check("cap_util_2800t_all3_wan", D(cap_util_matrix[0]["post_budget_all3_dep_per_ton_wan"]), D("19.49"), D("0.05"))
    check("cap_util_4000t_all3_wan", D(cap_util_matrix[3]["post_budget_all3_dep_per_ton_wan"]), D("13.65"), D("0.05"))

    # =========================================================================
    # 3. 5.87亿开发支出穿透、无形资产摊销与高附加值新品商业化审计
    # =========================================================================
    # 3.1 2024YE -> 2025YE -> 2026H1 开发支出逐项目余额恒等 (元)
    dev_projects_25 = {
        "高纯FVIII": {"b": D("26711278.27"), "add": D("12281253.09"), "to_ia": D("0"), "to_pl": D("0"), "e": D("38992531.36")},
        "纤维蛋白胶": {"b": D("8824372.01"), "add": D("1008381.57"), "to_ia": D("9832753.58"), "to_pl": D("0"), "e": D("0")},
        "重组FVIII": {"b": D("150941322.70"), "add": D("39834185.22"), "to_ia": D("0"), "to_pl": D("0"), "e": D("190775507.92")},
        "静丙工艺改造": {"b": D("9287205.47"), "add": D("1745316.40"), "to_ia": D("10682307.05"), "to_pl": D("0"), "e": D("350214.82")},
        "层析静丙CIDP": {"b": D("13048411.00"), "add": D("24467921.33"), "to_ia": D("0"), "to_pl": D("0"), "e": D("37516332.33")},
        "皮下人免": {"b": D("75632062.32"), "add": D("14228438.30"), "to_ia": D("0"), "to_pl": D("0"), "e": D("89860500.62")},
        "人凝血因子IX": {"b": D("11865156.86"), "add": D("14443071.81"), "to_ia": D("0"), "to_pl": D("769036.45"), "e": D("25539192.22")},
        "长效重组FVIII-Fc": {"b": D("0"), "add": D("23950461.68"), "to_ia": D("0"), "to_pl": D("14928219.56"), "e": D("9022242.12")},
        "rhFVIIa": {"b": D("84277078.12"), "add": D("36001070.79"), "to_ia": D("0"), "to_pl": D("0"), "e": D("120278148.91")},
        "纤原新增获纤": {"b": D("0"), "add": D("5203945.91"), "to_ia": D("0"), "to_pl": D("0"), "e": D("5203945.91")},
        "PCC研发(贵/武)": {"b": D("10161429.58"), "add": D("32901349.28"), "to_ia": D("0"), "to_pl": D("0"), "e": D("43062778.86")},
    }
    for pname, pv in dev_projects_25.items():
        check(f"dev25_roll_{pname}", pv["b"] + pv["add"] - pv["to_ia"] - pv["to_pl"], pv["e"])
    check("dev25_begin_sum", sum(v["b"] for v in dev_projects_25.values()), D("390748316.33"))
    check("dev25_add_sum", sum(v["add"] for v in dev_projects_25.values()), D("206065395.38"))
    check("dev25_to_ia_sum", sum(v["to_ia"] for v in dev_projects_25.values()), D("20515060.63"))
    check("dev25_to_pl_sum", sum(v["to_pl"] for v in dev_projects_25.values()), D("15697256.01"))
    check("dev25_end_sum", sum(v["e"] for v in dev_projects_25.values()), D("560601395.07"))

    dev_projects_26h1 = {
        "高纯FVIII": {"b": D("38992531.36"), "add": D("2489745.89"), "to_ia": D("0"), "to_pl": D("0"), "e": D("41482277.25"), "ready_old": "2026-03", "ready_new": "2026-12"},
        "重组FVIII": {"b": D("190775507.92"), "add": D("2194084.74"), "to_ia": D("0"), "to_pl": D("0"), "e": D("192969592.66"), "ready_old": "2026-12", "ready_new": "2026-12"},
        "静丙工艺改造": {"b": D("350214.82"), "add": D("0"), "to_ia": D("0"), "to_pl": D("0"), "e": D("350214.82"), "ready_old": "2026-12", "ready_new": "2026-12"},
        "层析静丙CIDP": {"b": D("37516332.33"), "add": D("10278798.51"), "to_ia": D("0"), "to_pl": D("0"), "e": D("47795130.84"), "ready_old": "2029-12", "ready_new": "2029-12"},
        "皮下人免": {"b": D("89860500.62"), "add": D("6033388.88"), "to_ia": D("94783848.03"), "to_pl": D("0"), "e": D("1110041.47"), "ready_old": "2026-12", "ready_new": "2026-06(已获批)"},
        "人凝血因子IX": {"b": D("25539192.22"), "add": D("7846842.74"), "to_ia": D("0"), "to_pl": D("33347.30"), "e": D("33352687.66"), "ready_old": "2028-12", "ready_new": "2028-12(26-10完成III期)"},
        "长效重组FVIII-Fc": {"b": D("9022242.12"), "add": D("15566226.16"), "to_ia": D("0"), "to_pl": D("0"), "e": D("24588468.28"), "ready_old": "2029-12", "ready_new": "2029-12"},
        "rhFVIIa": {"b": D("120278148.91"), "add": D("11444607.53"), "to_ia": D("0"), "to_pl": D("0"), "e": D("131722756.44"), "ready_old": "2026-12(24AR)", "ready_new": "2029-12"},
        "纤原新增获纤": {"b": D("5203945.91"), "add": D("5755060.64"), "to_ia": D("0"), "to_pl": D("0"), "e": D("10959006.55"), "ready_old": "2029-12", "ready_new": "2029-12"},
        "PCC研发(贵/武)": {"b": D("43062778.86"), "add": D("16933100.52"), "to_ia": D("0"), "to_pl": D("0"), "e": D("59995879.38"), "ready_old": "2027-12/2028-12", "ready_new": "2027-12/2028-12"},
        "人纤维蛋白原课题": {"b": D("0"), "add": D("1133082.84"), "to_ia": D("0"), "to_pl": D("0"), "e": D("1133082.84"), "ready_old": "-", "ready_new": "-"},
    }
    for pname, pv in dev_projects_26h1.items():
        check(f"dev26h1_roll_{pname}", pv["b"] + pv["add"] - pv["to_ia"] - pv["to_pl"], pv["e"])
    check("dev26h1_begin_sum", sum(v["b"] for v in dev_projects_26h1.values()), D("560601395.07"))
    check("dev26h1_add_sum", sum(v["add"] for v in dev_projects_26h1.values()), D("79674938.45"))
    check("dev26h1_to_ia_sum", sum(v["to_ia"] for v in dev_projects_26h1.values()), D("94783848.03"))
    check("dev26h1_to_pl_sum", sum(v["to_pl"] for v in dev_projects_26h1.values()), D("33347.30"))
    check("dev26h1_end_sum", sum(v["e"] for v in dev_projects_26h1.values()), D("545459138.19"))
    # 验证26H1开发支出净增加7967.49万 - 转入损益3.33万 = 7964.16万 (等于研发投入资本化金额)
    check("dev26h1_cap_reconcile", D("79674938.45") - D("33347.30"), D("79641591.15"))

    # 重组FVIII占开发支出比 & rhFVIIa占比
    dev_26h1_total = D("545459138.19")
    rf8_share_pct = dev_projects_26h1["重组FVIII"]["e"] / dev_26h1_total * 100
    rh7a_share_pct = dev_projects_26h1["rhFVIIa"]["e"] / dev_26h1_total * 100
    check("dev26h1_rf8_share_pct", q2(rf8_share_pct), D("35.38"))
    check("dev26h1_rh7a_share_pct", q2(rh7a_share_pct), D("24.15"))

    # 计划2026-12集中转无形资产项目汇总 (重组FVIII + 高纯FVIII + 静丙工艺改造)
    plan_26dec_to_ia = dev_projects_26h1["重组FVIII"]["e"] + dev_projects_26h1["高纯FVIII"]["e"] + dev_projects_26h1["静丙工艺改造"]["e"]
    check("plan_26dec_to_ia_yi", q4(plan_26dec_to_ia / YI), D("2.3480"))
    # 非专利技术按10年直线摊销 (2026H1 p.66)
    add_amort_26dec_wan = (plan_26dec_to_ia / D("10")) / WAN
    add_amort_scig_wan = (dev_projects_26h1["皮下人免"]["to_ia"] / D("10")) / WAN
    check("add_amort_26dec_wan", q2(add_amort_26dec_wan), D("2348.02"))
    check("add_amort_scig_wan", q2(add_amort_scig_wan), D("947.84"))
    check("total_new_ia_amort_wan", q2(add_amort_26dec_wan + add_amort_scig_wan), D("3295.86"))

    # 存量无形资产摊销对账 (25AR p.149 vs 26H1 p.99)
    ia_amort_fy25_yuan = D("76157023.17")  # 25AR p.149 本期计提合计
    ia_amort_fy25_nonpat_yuan = D("40056723.09")
    ia_amort_26h1_yuan = D("40183920.41")  # 26H1 p.99 本期计提合计
    ia_amort_26h1_nonpat_yuan = D("21573411.32")
    check("ia_amort_26h1_ann_wan", q2(ia_amort_26h1_yuan * 2 / WAN), D("8036.78"))
    check("ia_amort_26h1_nonpat_ann_wan", q2(ia_amort_26h1_nonpat_yuan * 2 / WAN), D("4314.68"))
    # 26H1 内部研发形成无形资产占比 36.24% (25YE 31.80%)
    ia_net_25ye = D("880468915.31")
    ia_net_26h1 = D("942614609.76")
    ia_net_26q3 = D("925414044.02")
    check("ia_net_q3_change_wan", q2((ia_net_26q3 - ia_net_26h1) / WAN), D("-1720.06"))

    # 26Q3 单季表观研发资本化率反推 (【条件测算】)
    dev_26q3_yuan = D("587289836.93")
    dev_q3_net_add_yuan = dev_26q3_yuan - dev_26h1_total  # 41,830,698.74
    rd_exp_9m26_yuan = D("85802112.69")
    rd_exp_26h1_yuan = D("71918610.55")
    rd_exp_q3_yuan = rd_exp_9m26_yuan - rd_exp_26h1_yuan  # 13,883,502.14
    rd_q3_est_total_yuan = rd_exp_q3_yuan + dev_q3_net_add_yuan  # 假设Q3无大额开发支出转无形资产(与Q3无形资产净值下降1720万一致)
    rd_q3_implied_cap_pct = dev_q3_net_add_yuan / rd_q3_est_total_yuan * 100
    check("rd_exp_q3_wan", q2(rd_exp_q3_yuan / WAN), D("1388.35"))
    check("dev_q3_net_add_wan", q2(dev_q3_net_add_yuan / WAN), D("4183.07"))
    check("rd_q3_implied_cap_pct", q2(rd_q3_implied_cap_pct), D("75.08"))

    # 3.2 重组人凝血因子VIII 13亿IU产能利用率反推 (【条件测算】)
    rf8_rev_26h1_yuan = D("72132700")
    rf8_ben_26h1_yuan = D("57312500")
    check("rf8_26h1_ben_margin_pct", q2(rf8_ben_26h1_yuan / rf8_rev_26h1_yuan * 100), D("79.45"))
    # 按2026年执行1500元/1000IU含税价(13% vs 3%罕见病过渡保留3%)估算: 不含税约1456元/1000IU; 250IU/500IU小规格或渠道让利下按1000-1456元/1000IU区间反推
    rf8_iu_low_wan = (rf8_rev_26h1_yuan / D("1456.31")) * D("1000") / WAN  # 万IU
    rf8_iu_high_wan = (rf8_rev_26h1_yuan / D("1000")) * D("1000") / WAN  # 万IU
    rf8_cap_26h1_wan_iu = D("130000") / 2  # 半年度设计产能65000万IU
    rf8_util_low_pct = rf8_iu_low_wan / rf8_cap_26h1_wan_iu * 100
    rf8_util_high_pct = rf8_iu_high_wan / rf8_cap_26h1_wan_iu * 100
    check("rf8_util_low_pct", q2(rf8_util_low_pct), D("7.62"))
    check("rf8_util_high_pct", q2(rf8_util_high_pct), D("11.10"))

    # =========================================================================
    # 4. 血浆综合利用率与“吨浆产值 / 毛利 / 净利”对标 (天坛 vs 华兰)
    # =========================================================================
    plasma_tons_tt = {
        "FY21": D("1809"),
        "FY22": D("2035"),
        "FY23": D("2415"),
        "FY24": D("2781"),
        "FY25": D("2801"),
        "25H1": D("1361"),
        "26H1": D("1453"),
    }
    tt_ton_metrics = {}
    for pd_key, tons in plasma_tons_tt.items():
        pl_row = ch1["six_year_pl"][pd_key]
        rev_wan = D(pl_row["rev_yi"]) * WAN
        gp_wan = D(pl_row["gp_yi"]) * WAN
        np_tot_wan = D(pl_row["np_total_yi"]) * WAN
        np_par_wan = D(pl_row["np_parent_yi"]) * WAN
        tt_ton_metrics[pd_key] = {
            "plasma_tons": str(tons),
            "rev_per_ton_wan": str(q2(rev_wan / tons)),
            "gp_per_ton_wan": str(q2(gp_wan / tons)),
            "np_total_per_ton_wan": str(q2(np_tot_wan / tons)),
            "np_parent_per_ton_wan": str(q2(np_par_wan / tons)),
        }
    check("tt_fy24_rev_ton_wan", D(tt_ton_metrics["FY24"]["rev_per_ton_wan"]), D("216.90"))
    check("tt_fy24_parent_np_ton_wan", D(tt_ton_metrics["FY24"]["np_parent_per_ton_wan"]), D("55.71"))
    check("tt_fy25_rev_ton_wan", D(tt_ton_metrics["FY25"]["rev_per_ton_wan"]), D("220.21"))
    check("tt_fy25_gp_ton_wan", D(tt_ton_metrics["FY25"]["gp_per_ton_wan"]), D("96.57"))
    check("tt_fy25_parent_np_ton_wan", D(tt_ton_metrics["FY25"]["np_parent_per_ton_wan"]), D("38.94"))
    check("tt_26h1_rev_ton_wan", D(tt_ton_metrics["26H1"]["rev_per_ton_wan"]), D("178.62"))
    check("tt_26h1_gp_ton_wan", D(tt_ton_metrics["26H1"]["gp_per_ton_wan"]), D("64.29"))
    check("tt_26h1_np_total_ton_wan", D(tt_ton_metrics["26H1"]["np_total_per_ton_wan"]), D("28.53"))
    check("tt_26h1_parent_np_ton_wan", D(tt_ton_metrics["26H1"]["np_parent_per_ton_wan"]), D("20.57"))

    # 滞后6个月/12个月投浆匹配验证 (因90天检疫+生产批签发周期约6-9个月)
    # FY25营收 / FY24采浆 = 616804 / 2781 = 221.79万/吨; FY25归母 / FY24采浆 = 109084 / 2781 = 39.22万/吨
    # 26H1营收 / (FY25下半年采浆 = 2801 - 1361 = 1440吨) = 259537 / 1440 = 180.23万/吨
    tt_25h2_tons = plasma_tons_tt["FY25"] - plasma_tons_tt["25H1"]
    check("tt_25h2_plasma_tons", tt_25h2_tons, D("1440"))
    lag_26h1_rev_ton = D(ch1["six_year_pl"]["26H1"]["rev_yi"]) * WAN / tt_25h2_tons
    lag_26h1_gp_ton = D(ch1["six_year_pl"]["26H1"]["gp_yi"]) * WAN / tt_25h2_tons
    lag_26h1_par_ton = D(ch1["six_year_pl"]["26H1"]["np_parent_yi"]) * WAN / tt_25h2_tons
    check("tt_lag_26h1_rev_ton", q2(lag_26h1_rev_ton), D("180.23"))
    check("tt_lag_26h1_par_ton", q2(lag_26h1_par_ton), D("20.76"))

    # 4.2 华兰生物纯血制品口径对标 (来源于华兰生物已核原件及立项JSON)
    hl_blood_seg = {
        "FY24": {"tons": D(hl["plasma_tons"]["FY24"]), "rev_yi": D("32.4574"), "gm_pct": D("54.41"), "ex_vac_np_yi": D(hl["ex_vac_summary"]["FY24"]["np_total_yi"])},
        "FY25": {"tons": D(hl["plasma_tons"]["FY25"]), "rev_yi": D("33.8679"), "gm_pct": D("50.17"), "ex_vac_np_yi": D(hl["ex_vac_summary"]["FY25"]["np_total_yi"])},
        "26H1": {"tons": D(hl["plasma_tons"]["26H1"]), "rev_yi": D("15.2296"), "gm_pct": D("45.96"), "ex_vac_np_yi": D(hl["ex_vac_summary"]["26H1"]["np_total_yi"])},
    }
    hl_ton_metrics = {}
    for pk, hv in hl_blood_seg.items():
        gp_yi = hv["rev_yi"] * hv["gm_pct"] / 100
        hl_ton_metrics[pk] = {
            "plasma_tons": str(hv["tons"]),
            "rev_per_ton_wan": str(q2(hv["rev_yi"] * WAN / hv["tons"])),
            "gp_per_ton_wan": str(q2(gp_yi * WAN / hv["tons"])),
            "ex_vac_np_per_ton_wan": str(q2(hv["ex_vac_np_yi"] * WAN / hv["tons"])),
        }
    check("hl_fy25_rev_ton_wan", D(hl_ton_metrics["FY25"]["rev_per_ton_wan"]), D("202.86"))
    check("hl_fy25_gp_ton_wan", D(hl_ton_metrics["FY25"]["gp_per_ton_wan"]), D("101.78"))
    check("hl_fy25_np_ton_wan", D(hl_ton_metrics["FY25"]["ex_vac_np_per_ton_wan"]), D("48.94"))
    check("hl_26h1_rev_ton_wan", D(hl_ton_metrics["26H1"]["rev_per_ton_wan"]), D("162.60"))
    check("hl_26h1_gp_ton_wan", D(hl_ton_metrics["26H1"]["gp_per_ton_wan"]), D("74.73"))
    check("hl_26h1_np_ton_wan", D(hl_ton_metrics["26H1"]["ex_vac_np_per_ton_wan"]), D("38.30"))

    # 华兰生物 26H1 分产品结构占比 (占血液制品合计 1,522,964,695.31 元)
    hl_26h1_alb = D("649378935.23")
    hl_26h1_ivig = D("390908636.38")
    hl_26h1_other = D("482677123.70")
    hl_26h1_tot = hl_26h1_alb + hl_26h1_ivig + hl_26h1_other
    check("hl_26h1_blood_sum", hl_26h1_tot, D("1522964695.31"))
    hl_26h1_mix = {
        "alb_mix_pct": q2(hl_26h1_alb / hl_26h1_tot * 100),
        "alb_gm_pct": D("50.10"),
        "ivig_mix_pct": q2(hl_26h1_ivig / hl_26h1_tot * 100),
        "ivig_gm_pct": D("34.15"),
        "other_mix_pct": q2(hl_26h1_other / hl_26h1_tot * 100),
        "other_gm_pct": D("49.96"),
    }
    check("hl_26h1_alb_mix", hl_26h1_mix["alb_mix_pct"], D("42.64"))
    check("hl_26h1_ivig_mix", hl_26h1_mix["ivig_mix_pct"], D("25.67"))
    check("hl_26h1_other_mix", hl_26h1_mix["other_mix_pct"], D("31.69"))

    # 天坛 vs 华兰 26H1 分产品毛利率与结构差
    tt_26h1_seg = ch1["volume_asp_cost"]["segments"]["26H1"]
    alb_gm_gap = D(tt_26h1_seg["alb"]["gm_pct"]) - hl_26h1_mix["alb_gm_pct"]
    ivig_gm_gap = D(tt_26h1_seg["ivig"]["gm_pct"]) - hl_26h1_mix["ivig_gm_pct"]
    other_gm_gap = D(tt_26h1_seg["other"]["gm_pct"]) - hl_26h1_mix["other_gm_pct"]
    other_mix_gap = D(tt_26h1_seg["other"]["rev_mix_pct"]) - hl_26h1_mix["other_mix_pct"]
    check("tt_vs_hl_alb_gm_gap", alb_gm_gap, D("-21.00"))
    check("tt_vs_hl_ivig_gm_gap", ivig_gm_gap, D("7.52"))
    check("tt_vs_hl_other_gm_gap", other_gm_gap, D("-16.60"))
    check("tt_vs_hl_other_mix_gap", other_mix_gap, D("-20.43"))

    # 天坛白蛋白+静丙双传统品种占主营比
    tt_alb_ivig_26h1 = D(tt_26h1_seg["alb"]["rev_mix_pct"]) + D(tt_26h1_seg["ivig"]["rev_mix_pct"])
    check("tt_26h1_alb_ivig_share", tt_alb_ivig_26h1, D("88.74"))

    # =========================================================================
    # 5. 归母吨浆净利跃迁路线图 (【条件测算】)
    # 设定: 在13% VAT固化、云南/兰州/贵州转固新增折旧(按账面1.43亿 vs 全预算1.96亿两档)、
    #       税前到归母转化率锚定 26H1-TTM 区间: ETR=21.0%, 归母/合并净利=72.68% -> 税前转归母系数 0.5742
    # =========================================================================
    etr_base = D("0.2100")
    parent_share = D("0.7268")
    ebt_to_parent = (D("1") - etr_base) * parent_share  # 0.574172
    check("ebt_to_parent_coef", q4(ebt_to_parent), D("0.5742"))

    # 设定情景 (不含税吨浆营收 wan/t, 综合毛利率 %, 采浆吨数, 期间费用+税金净额 亿元, 新增基地折旧 亿元)
    roadmap_scenarios = []
    # TTM基准参考: 营收55.55亿(若配2893吨=192.0万/吨), 毛利21.09亿(37.97%), 营业利润12.38亿(费用+税金等净拖累8.71亿), 归母7.00亿(24.2万/吨)
    base_opex_surch_yi = D("8.71")  # 期间费用+税金及附加-其他收益净值
    for sname, tons, rev_per_ton_wan, gm_pct, add_dep_yi, opex_adj_yi in [
        ("S0_现状磨底(TTM含税改)", D("2900"), D("182.0"), D("35.5"), D("0.00"), D("8.71")),
        ("S1_转固落地+价格磨底(未放量)", D("3100"), D("182.0"), D("35.0"), D("1.43"), D("9.10")),
        ("S2_温和爬坡+SCIG/层析拉升", D("3500"), D("200.0"), D("41.0"), D("1.70"), D("9.60")),
        ("S3_满站协同+因子/小品种占20%+", D("4000"), D("218.0"), D("46.0"), D("1.96"), D("10.20")),
        ("S4_理想高景气(近50万/吨)", D("4200"), D("235.0"), D("50.0"), D("1.96"), D("10.50")),
    ]:
        rev_yi = tons * rev_per_ton_wan / WAN
        gp_yi = rev_yi * gm_pct / 100
        # 注: 若add_dep_yi计入生产成本, 则毛利率已经扣减或单独再扣; 为避免重复扣减, 这里定义gm_pct为"含现有折旧的运营毛利率", 再净扣新增转固折旧add_dep_yi
        ebt_yi = gp_yi - add_dep_yi - opex_adj_yi
        np_total_yi = ebt_yi * (D("1") - etr_base)
        np_parent_yi = np_total_yi * parent_share
        ton_parent_wan = np_parent_yi * WAN / tons
        implied_pe = mcap_yi / np_parent_yi
        implied_roe_pct = np_parent_yi / equity_26q3_yi * 100
        roadmap_scenarios.append({
            "scenario": sname,
            "plasma_tons": str(tons),
            "rev_per_ton_wan": str(rev_per_ton_wan),
            "rev_yi": str(q2(rev_yi)),
            "op_gm_before_new_dep_pct": str(gm_pct),
            "add_dep_yi": str(add_dep_yi),
            "effective_gm_after_new_dep_pct": str(q2((gp_yi - add_dep_yi) / rev_yi * 100)),
            "ebt_yi": str(q2(ebt_yi)),
            "np_total_yi": str(q2(np_total_yi)),
            "np_parent_yi": str(q2(np_parent_yi)),
            "parent_np_per_ton_wan": str(q2(ton_parent_wan)),
            "implied_pe_at_11_11": str(q2(implied_pe)),
            "implied_roe_pct": str(q2(implied_roe_pct)),
        })
    check("roadmap_s1_ton_np_check", D(roadmap_scenarios[1]["parent_np_per_ton_wan"]), D("17.16"), D("0.10"))
    check("roadmap_s2_ton_np_check", D(roadmap_scenarios[2]["parent_np_per_ton_wan"]), D("28.54"), D("0.10"))
    check("roadmap_s3_ton_np_check", D(roadmap_scenarios[3]["parent_np_per_ton_wan"]), D("40.12"), D("0.10"))
    check("roadmap_s4_ton_np_check", D(roadmap_scenarios[4]["parent_np_per_ton_wan"]), D("50.45"), D("0.10"))

    check_true("assertions_at_least_65", len(checks) >= 65, f"count={len(checks)}")

    out = {
        "meta": {
            "company": "天坛生物",
            "code": "600161.SH",
            "chapter": "Chapter 2 - 三大基地产能爬坡、高附加值新品管线与吨浆产值天花板审计",
            "date": "2026-12-18",
            "precision": "Decimal(28)",
            "setup_and_ch1_cross_check": "0.00 discrepancy",
            "disclaimer": "研究基准复算数据，不构成投资建议，不设目标价、不赋主观概率。",
        },
        "subsidiaries_key": {
            "chengdu_rongsheng": {k: ({sk: str(sv) for sk, sv in v.items()} if isinstance(v, dict) else str(v)) for k, v in rongsheng.items()},
            "tiantan_xian": {k: ({sk: str(sv) for sk, sv in v.items()} if isinstance(v, dict) else str(v)) for k, v in xian.items()},
            "zhongyuan_ruide": {k: str(v) for k, v in ruide.items()},
            "goodwill_breakdown_yuan": {k: str(v) for k, v in gw_items_orig.items()},
            "goodwill_net_25ye_yuan": str(gw_net_25ye),
            "xian_25ar_cg_headroom_wan": str(xian_headroom_wan),
            "ruide_25ar_cg_headroom_wan": str(q2(ruide_headroom_wan)),
        },
        "fixed_assets_and_cip": {
            "fa_history": {yr: {k: str(v) for k, v in d.items()} for yr, d in fa.items()},
            "dep_rates_actual": {
                "fy25_total_pct": str(q2(dep_rate_fy25)),
                "26h1_ann_total_pct": str(q2(dep_rate_26h1_ann)),
                "26h1_ann_bldg_pct": str(q2(dep_rate_bldg_26h1)),
                "26h1_ann_mach_pct": str(q2(dep_rate_mach_26h1)),
                "26h1_ann_dep_yi": str(q4(dep_26h1_ann / YI)),
            },
            "cip_note_26h1_yuan": {k: {sk: str(sv) for sk, sv in v.items()} for k, v in cip_note_26h1.items()},
            "major_non_eq_26h1_wan": {k: {sk: str(sv) for sk, sv in v.items()} for k, v in major_non_eq_26h1.items()},
            "reconcile_p16_vs_p97_wan": {
                "yunnan_diff_wan": str(q2(yn_diff_wan)),
                "lanzhou_diff_wan": str(q2(lz_diff_wan)),
                "lanzhou_known_transferred_wan": str(q2(lz_known_trans_wan)),
            },
            "ipo_2021_projects": {k: {sk: str(sv) for sk, sv in v.items()} for k, v in ipo_2021_projects.items()},
            "new_base_depreciation_scenarios": dep_scenarios,
            "capacity_utilization_matrix_5000t": cap_util_matrix,
        },
        "rd_pipeline_and_intangible": {
            "dev_projects_25": {k: {sk: str(sv) for sk, sv in v.items()} for k, v in dev_projects_25.items()},
            "dev_projects_26h1": {k: {sk: str(sv) for sk, sv in v.items()} for k, v in dev_projects_26h1.items()},
            "dev_26q3_total_yuan": str(dev_26q3_yuan),
            "q3_implied_rd": {
                "q3_expensed_wan": str(q2(rd_exp_q3_yuan / WAN)),
                "q3_dev_net_add_wan": str(q2(dev_q3_net_add_yuan / WAN)),
                "q3_implied_cap_ratio_pct": str(q2(rd_q3_implied_cap_pct)),
                "q3_ia_net_change_wan": str(q2((ia_net_26q3 - ia_net_26h1) / WAN)),
            },
            "ia_amort_and_pending_transfer": {
                "fy25_ia_amort_wan": str(q2(ia_amort_fy25_yuan / WAN)),
                "fy25_nonpat_amort_wan": str(q2(ia_amort_fy25_nonpat_yuan / WAN)),
                "26h1_ia_amort_ann_wan": str(q2(ia_amort_26h1_yuan * 2 / WAN)),
                "26h1_nonpat_amort_ann_wan": str(q2(ia_amort_26h1_nonpat_yuan * 2 / WAN)),
                "plan_26dec_transfer_yi": str(q4(plan_26dec_to_ia / YI)),
                "add_amort_26dec_wan": str(q2(add_amort_26dec_wan)),
                "add_amort_scig_26h1_wan": str(q2(add_amort_scig_wan)),
                "total_new_amort_wan": str(q2(add_amort_26dec_wan + add_amort_scig_wan)),
            },
            "rf8_26h1_economics": {
                "rev_wan": "7213.27",
                "benefit_wan": "5731.25",
                "benefit_margin_pct": str(q2(rf8_ben_26h1_yuan / rf8_rev_26h1_yuan * 100)),
                "implied_iu_wan_range": [str(q2(rf8_iu_low_wan)), str(q2(rf8_iu_high_wan))],
                "workshop_capacity_wan_iu_half_yr": str(rf8_cap_26h1_wan_iu),
                "util_pct_range": [str(q2(rf8_util_low_pct)), str(q2(rf8_util_high_pct))],
            },
        },
        "plasma_yield_and_peer_benchmark": {
            "tiantan_per_ton_history": tt_ton_metrics,
            "tiantan_26h1_lagged_on_25h2_tons": {
                "25h2_tons": str(tt_25h2_tons),
                "rev_per_ton_wan": str(q2(lag_26h1_rev_ton)),
                "gp_per_ton_wan": str(q2(lag_26h1_gp_ton)),
                "parent_np_per_ton_wan": str(q2(lag_26h1_par_ton)),
            },
            "hualan_pure_blood_benchmark": hl_ton_metrics,
            "hualan_26h1_product_mix": {k: str(v) for k, v in hl_26h1_mix.items()},
            "tiantan_vs_hualan_26h1_gaps_pct": {
                "alb_gm_gap_pct": str(alb_gm_gap),
                "ivig_gm_gap_pct": str(ivig_gm_gap),
                "other_gm_gap_pct": str(other_gm_gap),
                "other_mix_gap_pct": str(other_mix_gap),
                "tiantan_alb_ivig_mix_pct": str(tt_alb_ivig_26h1),
            },
            "roadmap_scenarios": roadmap_scenarios,
        },
        "assertions": {
            "total": len(checks),
            "passed": sum(1 for c in checks if c["passed"]),
            "failed": sum(1 for c in checks if not c["passed"]),
            "items": checks,
        },
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: {out['assertions']['passed']}/{out['assertions']['total']} assertions passed, 0 failed.")
    print(f"Wrote: {OUT_JSON}")


if __name__ == "__main__":
    main()
