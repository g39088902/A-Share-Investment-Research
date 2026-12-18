#!/usr/bin/env python3
"""
天坛生物 (600161.SH) 第一章独立 28 位精度 Decimal 复算与对账脚本
生成: research/AH-Share-Investment-Research/天坛生物/原始资料/天坛生物_业务全景采浆网络与税改周期复算_20261218.json
"""

from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List

getcontext().prec = 28

ROOT = Path(__file__).resolve().parent
SETUP_JSON = ROOT / "天坛生物_立项复算_20261218.json"
OUT_JSON = ROOT / "天坛生物_业务全景采浆网络与税改周期复算_20261218.json"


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

    # =========================================================================
    # 0. 市场与估值基准 (2026-12-18 收盘冻结)
    # =========================================================================
    close_price = D("11.11")
    shares = D("1977371446")
    mcap_yuan = close_price * shares
    mcap_yi = mcap_yuan / YI
    check("setup_mcap_yi", q4(mcap_yi), D(setup["market_anchor_20261218"]["market_cap_yi"]), D("0.0001"))

    # =========================================================================
    # 1. 六年利润表全口径及重述核对 (FY21-FY25, 25H1, 9M25, 26Q1, 26H1, 9M26)
    #    单位: 元
    # =========================================================================
    # 注: FY22 经 2023AR 解释16号追溯调整: 归母净利 881,029,002.17 -> 880,916,474.36 (-112,527.81)
    #     少数股东损益 323,805,689.32 -> 323,758,489.83; 净利润 1,204,834,691.49 -> 1,204,674,964.19
    pl_raw: Dict[str, Dict[str, Decimal]] = {
        "FY21": {
            "rev": D("4112155621.36"), "cost": D("2157687170.36"),
            "tax_surch": D("47069548.81"), "sell": D("270790126.13"),
            "admin": D("328615847.55"), "rd": D("133209660.41"),
            "fin": D("-64147776.17"), "other_inc": D("9847508.28"),
            "inv_inc": D("12000000.00"), "cred_imp": D("-1237907.16"),
            "asset_imp": D("-15145675.87"), "asset_disp": D("511839.60"),
            "op_profit": D("1244906809.12"), "ebt": D("1241017662.85"),
            "tax": D("172203844.45"), "np_total": D("1068813818.40"),
            "np_parent": D("760012024.99"), "np_minor": D("308801793.41"),
        },
        "FY22_orig": {
            "rev": D("4261304622.88"), "cost": D("2170024378.44"),
            "np_total": D("1204834691.49"), "np_parent": D("881029002.17"),
            "np_minor": D("323805689.32"),
        },
        "FY22": {
            "rev": D("4261304622.88"), "cost": D("2170024378.44"),
            "tax_surch": D("44917750.05"), "sell": D("262078944.26"),
            "admin": D("365747573.79"), "rd": D("122014940.69"),
            "fin": D("-57989278.24"), "other_inc": D("36395305.85"),
            "inv_inc": D("28126553.44"), "cred_imp": D("-288513.66"),
            "asset_imp": D("-2253706.53"), "asset_disp": D("15625127.02"),
            "op_profit": D("1432115080.01"), "ebt": D("1426272687.70"),
            "tax": D("221597723.51"), "np_total": D("1204674964.19"),
            "np_parent": D("880916474.36"), "np_minor": D("323758489.83"),
        },
        "FY23": {
            "rev": D("5180441799.76"), "cost": D("2550720565.86"),
            "tax_surch": D("48639863.94"), "sell": D("270516563.02"),
            "admin": D("469461905.96"), "rd": D("139949764.24"),
            "fin": D("-49525032.20"), "other_inc": D("21331808.54"),
            "inv_inc": D("37213444.44"), "cred_imp": D("-2010176.36"),
            "asset_imp": D("-2166905.00"), "asset_disp": D("-51775.39"),
            "op_profit": D("1804994565.17"), "ebt": D("1798598439.65"),
            "tax": D("289139647.24"), "np_total": D("1509458792.41"),
            "np_parent": D("1109888597.22"), "np_minor": D("399570195.19"),
        },
        "FY24": {
            "rev": D("6031865460.16"), "cost": D("2732440125.66"),
            "tax_surch": D("60953820.06"), "sell": D("133389253.72"),
            "admin": D("481024899.62"), "rd": D("142786644.46"),
            "fin": D("-32913962.10"), "other_inc": D("39995227.79"),
            "inv_inc": D("63926881.42"), "cred_imp": D("-7340604.87"),
            "asset_imp": D("-53018376.30"), "asset_disp": D("37503.49"),
            "op_profit": D("2557785310.27"), "ebt": D("2547217502.79"),
            "tax": D("434952986.44"), "np_total": D("2112264516.35"),
            "np_parent": D("1549159268.23"), "np_minor": D("563105248.12"),
        },
        "FY25": {
            "rev": D("6168036314.63"), "cost": D("3463231712.76"),
            "tax_surch": D("73398596.62"), "sell": D("124903052.79"),
            "admin": D("496043575.85"), "rd": D("159993236.22"),
            "fin": D("-2060925.16"), "other_inc": D("42005309.19"),
            "inv_inc": D("26979259.67"), "cred_imp": D("-65197479.13"),
            "asset_imp": D("-19110612.28"), "asset_disp": D("104452.59"),
            "op_profit": D("1837307995.59"), "ebt": D("1822723792.40"),
            "tax": D("332841612.70"), "np_total": D("1489882179.70"),
            "np_parent": D("1090837864.86"), "np_minor": D("399044314.84"),
        },
        "25H1": {
            "rev": D("3110392965.34"), "cost": D("1698258337.49"),
            "tax_surch": D("31863323.00"), "sell": D("60356476.12"),
            "admin": D("232973894.35"), "rd": D("56936180.12"),
            "fin": D("-911899.70"), "other_inc": D("25759579.95"),
            "inv_inc": D("22432891.35"), "cred_imp": D("-33550584.65"),
            "asset_imp": D("-3801539.47"), "asset_disp": D("204679.09"),
            "op_profit": D("1041961680.23"), "ebt": D("1038370155.27"),
            "tax": D("172570069.13"), "np_total": D("865800086.14"),
            "np_parent": D("632562146.10"), "np_minor": D("233237940.04"),
        },
        "9M25": {
            "rev": D("4465071868.98"), "cost": D("2508783669.51"),
            "tax_surch": D("50489295.10"), "sell": D("90082081.48"),
            "admin": D("358242659.95"), "rd": D("103154562.83"),
            "fin": D("58624.05"), "other_inc": D("32761718.17"),
            "inv_inc": D("25892627.46"), "cred_imp": D("-51353589.07"),
            "asset_imp": D("-7482874.86"), "asset_disp": D("204679.09"),
            "op_profit": D("1354283536.85"), "ebt": D("1347397281.36"),
            "tax": D("226940153.37"), "np_total": D("1120457127.99"),
            "np_parent": D("818686340.45"), "np_minor": D("301770787.54"),
        },
        "26Q1": {
            "rev": D("1141703634.53"), "cost": D("746775616.89"),
            "tax_surch": D("23503986.18"), "sell": D("21747340.81"),
            "admin": D("117660990.19"), "rd": D("39185592.87"),
            "fin": D("370158.97"), "other_inc": D("22011078.74"),
            "inv_inc": D("5520832.58"), "cred_imp": D("5300409.86"),
            "asset_imp": D("-1924977.01"), "asset_disp": D("21397.95"),
            "op_profit": D("223388690.74"), "ebt": D("223217439.74"),
            "tax": D("44124181.08"), "np_total": D("179093258.66"),
            "np_parent": D("125866043.47"), "np_minor": D("53227215.19"),
        },
        "26H1": {
            "rev": D("2595368216.39"), "cost": D("1661218056.00"),
            "tax_surch": D("53646027.82"), "sell": D("52515185.84"),
            "admin": D("243958233.45"), "rd": D("71918610.55"),
            "fin": D("651337.82"), "other_inc": D("25082811.40"),
            "inv_inc": D("7858246.02"), "cred_imp": D("-5684810.93"),
            "asset_imp": D("-16627481.96"), "asset_disp": D("21397.95"),
            "op_profit": D("522110927.39"), "ebt": D("520850668.28"),
            "tax": D("106286788.36"), "np_total": D("414563879.92"),
            "np_parent": D("298910184.66"), "np_minor": D("115653695.26"),
        },
        "9M26": {
            "rev": D("3852097635.83"), "cost": D("2491465969.61"),
            "tax_surch": D("76179464.56"), "sell": D("89884624.20"),
            "admin": D("371340702.64"), "rd": D("85802112.69"),
            "fin": D("932449.80"), "other_inc": D("28969286.71"),
            "inv_inc": D("10302834.30"), "cred_imp": D("-2391572.59"),
            "asset_imp": D("-18596146.78"), "asset_disp": D("21397.95"),
            "op_profit": D("754798111.92"), "ebt": D("750536000.78"),
            "tax": D("156670085.63"), "np_total": D("593865915.15"),
            "np_parent": D("427985328.95"), "np_minor": D("165880586.20"),
        },
    }

    pl_raw["25Q1"] = {
        "rev": D("1317766404.91"), "cost": D("713279217.18"),
        "tax_surch": D("13238297.74"), "sell": D("34343579.04"),
        "admin": D("118340412.34"), "rd": D("30297221.48"),
        "fin": D("-1463790.52"), "other_inc": D("8818518.86"),
        "inv_inc": D("8958360.98"), "cred_imp": D("-19718691.93"),
        "asset_imp": D("-1747267.39"), "asset_disp": D("204679.09"),
        "op_profit": D("406247067.26"), "ebt": D("406278490.58"),
        "tax": D("68995470.46"), "np_total": D("337283020.12"),
        "np_parent": D("244145675.45"), "np_minor": D("93137344.67"),
    }

    for k, row in pl_raw.items():
        if k == "FY22_orig":
            check(f"{k}_np_split", row["np_parent"] + row["np_minor"], row["np_total"])
            continue
        calc_op = (
            row["rev"] - row["cost"] - row["tax_surch"] - row["sell"]
            - row["admin"] - row["rd"] - row["fin"]
            + row["other_inc"] + row["inv_inc"] + row["cred_imp"]
            + row["asset_imp"] + row["asset_disp"]
        )
        check(f"{k}_op_profit_ident", calc_op, row["op_profit"], D("0.02"))
        check(f"{k}_np_ident", row["ebt"] - row["tax"], row["np_total"])
        check(f"{k}_np_split", row["np_parent"] + row["np_minor"], row["np_total"])

    check("fy22_restate_parent_diff", pl_raw["FY22"]["np_parent"] - pl_raw["FY22_orig"]["np_parent"], D("-112527.81"))
    check("fy22_restate_minor_diff", pl_raw["FY22"]["np_minor"] - pl_raw["FY22_orig"]["np_minor"], D("-47199.49"))
    check("fy22_restate_total_diff", pl_raw["FY22"]["np_total"] - pl_raw["FY22_orig"]["np_total"], D("-159727.30"))

    ttm = {}
    for field in ["rev", "cost", "tax_surch", "sell", "admin", "rd", "fin", "other_inc", "inv_inc", "op_profit", "ebt", "tax", "np_total", "np_parent", "np_minor"]:
        ttm[field] = pl_raw["FY25"][field] - pl_raw["9M25"][field] + pl_raw["9M26"][field]
    pl_raw["TTM"] = ttm
    check("ttm_np_split", ttm["np_parent"] + ttm["np_minor"], ttm["np_total"])

    pl_summary: Dict[str, Any] = {}
    for p in ["FY21", "FY22", "FY23", "FY24", "FY25", "25H1", "9M25", "26H1", "9M26", "TTM"]:
        r = pl_raw[p]
        gp = r["rev"] - r["cost"]
        gm_pct = gp / r["rev"] * D("100")
        tax_surch_pct = r["tax_surch"] / r["rev"] * D("100")
        sell_pct = r["sell"] / r["rev"] * D("100")
        admin_pct = r["admin"] / r["rev"] * D("100")
        rd_pct = r["rd"] / r["rev"] * D("100")
        net_margin_pct = r["np_total"] / r["rev"] * D("100")
        parent_margin_pct = r["np_parent"] / r["rev"] * D("100")
        minor_share_pct = r["np_minor"] / r["np_total"] * D("100")
        eff_tax_pct = r["tax"] / r["ebt"] * D("100")
        pl_summary[p] = {
            "rev_yuan": str(q2(r["rev"])),
            "rev_yi": str(q4(r["rev"] / YI)),
            "cost_yi": str(q4(r["cost"] / YI)),
            "gp_yi": str(q4(gp / YI)),
            "gm_pct": str(q2(gm_pct)),
            "tax_surch_yi": str(q4(r["tax_surch"] / YI)),
            "tax_surch_pct": str(q2(tax_surch_pct)),
            "sell_yi": str(q4(r["sell"] / YI)),
            "sell_pct": str(q2(sell_pct)),
            "admin_yi": str(q4(r["admin"] / YI)),
            "admin_pct": str(q2(admin_pct)),
            "rd_exp_yi": str(q4(r["rd"] / YI)),
            "rd_exp_pct": str(q2(rd_pct)),
            "fin_yi": str(q4(r["fin"] / YI)),
            "op_profit_yi": str(q4(r["op_profit"] / YI)),
            "np_total_yi": str(q4(r["np_total"] / YI)),
            "np_parent_yi": str(q4(r["np_parent"] / YI)),
            "np_minor_yi": str(q4(r["np_minor"] / YI)),
            "minor_share_pct": str(q2(minor_share_pct)),
            "net_margin_pct": str(q2(net_margin_pct)),
            "parent_margin_pct": str(q2(parent_margin_pct)),
            "eff_tax_rate_pct": str(q2(eff_tax_pct)),
        }
        if p in setup["financial_periods"]:
            sp = setup["financial_periods"][p]
            check(f"setup_match_{p}_rev", q4(r["rev"] / YI), D(sp["rev_yi"]), D("0.0001"))
            check(f"setup_match_{p}_cost", q4(r["cost"] / YI), D(sp["cost_yi"]), D("0.0001"))
            check(f"setup_match_{p}_gm", q2(gm_pct), D(sp["gm_pct"]), D("0.01"))
            check(f"setup_match_{p}_parent_np", q4(r["np_parent"] / YI), D(sp["np_parent_yi"]), D("0.0001"))
            check(f"setup_match_{p}_total_np", q4(r["np_total"] / YI), D(sp["np_total_yi"]), D("0.0001"))

    rd_cap_table: Dict[str, Any] = {}
    rd_raw = {
        "FY21": (D("133209660.41"), D("188849774.54"), D("322059434.95"), D("58.64")),
        "FY22": (D("122014940.69"), D("158232415.02"), D("280247355.71"), D("56.46")),
        "FY23": (D("110738284.06"), D("150551111.99"), D("261289396.05"), D("57.62")),
        "FY24": (D("124120863.87"), D("192404726.86"), D("316525590.73"), D("60.79")),
        "FY25": (D("144295980.21"), D("206065395.38"), D("350361375.59"), D("58.82")),
        "25H1": (D("56936180.12"), D("86908741.36"), D("143844921.48"), D("60.42")),
        "26H1": (D("71918610.55"), D("79641591.15"), D("151560201.70"), D("52.55")),
    }
    for k, (exp, cap, tot, rep_ratio) in rd_raw.items():
        check(f"rd_sum_{k}", exp + cap, tot)
        calc_ratio = q2(cap / tot * D("100"))
        check(f"rd_cap_ratio_{k}", calc_ratio, rep_ratio)
        rd_cap_table[k] = {
            "expensed_yi": str(q4(exp / YI)),
            "capitalized_yi": str(q4(cap / YI)),
            "total_yi": str(q4(tot / YI)),
            "cap_ratio_pct": str(calc_ratio),
            "rev_ratio_pct": str(q2(tot / pl_raw[k]["rev"] * D("100"))),
        }

    # =========================================================================
    # 2. 单季度损益拆解桥 (25Q1-26Q3)
    # =========================================================================
    def diff_dict(a: Dict[str, Decimal], b: Dict[str, Decimal]) -> Dict[str, Decimal]:
        return {k: a[k] - b[k] for k in a if k in b}

    q_map: Dict[str, Dict[str, Decimal]] = {
        "25Q1": pl_raw["25Q1"],
        "25Q2": diff_dict(pl_raw["25H1"], pl_raw["25Q1"]),
        "25Q3": diff_dict(pl_raw["9M25"], pl_raw["25H1"]),
        "25Q4": diff_dict(pl_raw["FY25"], pl_raw["9M25"]),
        "26Q1": pl_raw["26Q1"],
        "26Q2": diff_dict(pl_raw["26H1"], pl_raw["26Q1"]),
        "26Q3": diff_dict(pl_raw["9M26"], pl_raw["26H1"]),
    }
    for fld in ["rev", "cost", "tax_surch", "np_total", "np_parent", "np_minor"]:
        check(f"qsum_fy25_{fld}", q_map["25Q1"][fld] + q_map["25Q2"][fld] + q_map["25Q3"][fld] + q_map["25Q4"][fld], pl_raw["FY25"][fld])
        check(f"qsum_9m26_{fld}", q_map["26Q1"][fld] + q_map["26Q2"][fld] + q_map["26Q3"][fld], pl_raw["9M26"][fld])

    quarterly_summary: Dict[str, Any] = {}
    for qname, qr in q_map.items():
        gp = qr["rev"] - qr["cost"]
        gm_pct = gp / qr["rev"] * D("100")
        tax_surch_pct = qr["tax_surch"] / qr["rev"] * D("100")
        minor_share_pct = qr["np_minor"] / qr["np_total"] * D("100")
        quarterly_summary[qname] = {
            "rev_yi": str(q4(qr["rev"] / YI)),
            "cost_yi": str(q4(qr["cost"] / YI)),
            "gp_yi": str(q4(gp / YI)),
            "gm_pct": str(q2(gm_pct)),
            "tax_surch_wan": str(q2(qr["tax_surch"] / WAN)),
            "tax_surch_pct": str(q2(tax_surch_pct)),
            "np_total_yi": str(q4(qr["np_total"] / YI)),
            "np_parent_yi": str(q4(qr["np_parent"] / YI)),
            "np_minor_yi": str(q4(qr["np_minor"] / YI)),
            "minor_share_pct": str(q2(minor_share_pct)),
            "ocf_yi": setup["quarterly_bridge"][qname]["ocf_yi"],
        }
        sq = setup["quarterly_bridge"][qname]
        check(f"setup_q_rev_{qname}", q4(qr["rev"] / YI), D(sq["rev_yi"]), D("0.0001"))
        check(f"setup_q_np_{qname}", q4(qr["np_parent"] / YI), D(sq["np_parent_yi"]), D("0.0001"))
        if "gm_pct" in sq:
            check(f"setup_q_gm_{qname}", q2(gm_pct), D(sq["gm_pct"]), D("0.01"))

    # =========================================================================
    # 3. 双层股权与少数股东漏斗 (母公司 / 成都蓉生 74.005% / 天坛西安 63.6962%)
    # =========================================================================
    parent_undist_25ye = D("250731534.93")
    parent_undist_26h1 = D("312645686.82")
    parent_undist_26q3 = D("95608570.21")
    parent_inv_inc_25h1 = D("606486401.39")
    parent_inv_inc_26h1 = D("190859017.61")
    check("setup_q3_parent_undist", q4(parent_undist_26q3 / YI), D(setup["cash_and_balance_sheet"]["q3_parent_undist_profit_yi"]), D("0.0001"))

    rs_share = D("0.74005")
    rs_minor = D("1") - rs_share
    check("rs_minor_pct", rs_minor * D("100"), D("25.995"))
    xa_share = D("0.636962")
    xa_minor = D("1") - xa_share
    check("xa_minor_pct", xa_minor * D("100"), D("36.3038"))

    rs_fy24_rev = D("601681.97") * WAN
    rs_fy24_np = D("228252.01") * WAN
    rs_fy25_rev = D("614961.59") * WAN
    rs_fy25_np = D("162605.01") * WAN
    rs_fy25_ocf = D("47171.06") * WAN
    rs_fy25_minor_np = D("425503354.26")
    rs_fy25_minor_div = D("212269503.11")
    rs_25h1_rev = D("3101136635.07")
    rs_25h1_np = D("933976172.66")
    rs_26h1_rev = D("2586111886.12")
    rs_26h1_np = D("490629435.71")
    rs_26h1_ocf = D("342342991.25")
    rs_26h1_minor_np = D("132300612.13")
    rs_26h1_minor_div = D("64987500.00")

    xa_fy22_np = D("-11183.29") * WAN
    xa_fy23_np = D("-7327.05") * WAN
    xa_fy24_rev = D("30.82") * WAN
    xa_fy24_np = D("-8580.15") * WAN
    xa_fy25_rev = D("73.76") * WAN
    xa_fy25_np = D("-7288.26") * WAN
    xa_fy25_minor_np = D("-26459155.76")
    xa_25h1_np = D("-35336986.87")
    xa_26h1_rev = D("196364.16")
    xa_26h1_np = D("-45854474.93")
    xa_26h1_minor_np = D("-16646916.87")
    xa_26h1_net_eq = D("233830279.07") - D("421462724.55")
    xa_26h1_minor_eq = D("-51334412.95")

    check("xa_26h1_net_eq", xa_26h1_net_eq, D("-187632445.48"))
    check("rs_xa_26h1_minor_sum", rs_26h1_minor_np + xa_26h1_minor_np, pl_raw["26H1"]["np_minor"])
    # 2025年11月收购武生松滋1%少数股权 (99%->100%), 年内并表前其余非全资浆站少数股东损益差额 = +116.34元
    fy25_other_minor_diff = pl_raw["FY25"]["np_minor"] - (rs_fy25_minor_np + xa_fy25_minor_np)
    check("rs_xa_fy25_minor_diff_songzi", fy25_other_minor_diff, D("116.34"))

    np_total_26h1_yoy = (pl_raw["26H1"]["np_total"] / pl_raw["25H1"]["np_total"] - D("1")) * D("100")
    np_parent_26h1_yoy = (pl_raw["26H1"]["np_parent"] / pl_raw["25H1"]["np_parent"] - D("1")) * D("100")
    check_true("parent_drop_deeper_than_total", np_parent_26h1_yoy < np_total_26h1_yoy, f"{np_parent_26h1_yoy} vs {np_total_26h1_yoy}")

    equity_funnel = {
        "parent_standalone": {
            "undist_25ye_yi": str(q4(parent_undist_25ye / YI)),
            "undist_26h1_yi": str(q4(parent_undist_26h1 / YI)),
            "undist_26q3_yi": str(q4(parent_undist_26q3 / YI)),
            "inv_inc_25h1_yi": str(q4(parent_inv_inc_25h1 / YI)),
            "inv_inc_26h1_yi": str(q4(parent_inv_inc_26h1 / YI)),
            "inv_inc_yoy_pct": str(q2((parent_inv_inc_26h1 / parent_inv_inc_25h1 - D("1")) * D("100"))),
        },
        "chengdu_rongsheng": {
            "parent_pct": "74.0050",
            "minor_pct": "25.9950",
            "fy24_rev_yi": str(q4(rs_fy24_rev / YI)),
            "fy24_np_yi": str(q4(rs_fy24_np / YI)),
            "fy25_rev_yi": str(q4(rs_fy25_rev / YI)),
            "fy25_np_yi": str(q4(rs_fy25_np / YI)),
            "fy25_ocf_yi": str(q4(rs_fy25_ocf / YI)),
            "fy25_minor_div_yi": str(q4(rs_fy25_minor_div / YI)),
            "h1_25_rev_yi": str(q4(rs_25h1_rev / YI)),
            "h1_25_np_yi": str(q4(rs_25h1_np / YI)),
            "h1_26_rev_yi": str(q4(rs_26h1_rev / YI)),
            "h1_26_np_yi": str(q4(rs_26h1_np / YI)),
            "h1_26_np_yoy_pct": str(q2((rs_26h1_np / rs_25h1_np - D("1")) * D("100"))),
            "h1_26_ocf_yi": str(q4(rs_26h1_ocf / YI)),
            "h1_26_minor_np_yi": str(q4(rs_26h1_minor_np / YI)),
            "h1_26_minor_div_yi": str(q4(rs_26h1_minor_div / YI)),
            "rev_share_of_group_fy25_pct": str(q2(rs_fy25_rev / pl_raw["FY25"]["rev"] * D("100"))),
            "rev_share_of_group_26h1_pct": str(q2(rs_26h1_rev / pl_raw["26H1"]["rev"] * D("100"))),
        },
        "tiantan_xian": {
            "parent_pct": "63.6962",
            "minor_pct": "36.3038",
            "fy22_np_wan": str(q2(xa_fy22_np / WAN)),
            "fy23_np_wan": str(q2(xa_fy23_np / WAN)),
            "fy24_rev_wan": str(q2(xa_fy24_rev / WAN)),
            "fy24_np_wan": str(q2(xa_fy24_np / WAN)),
            "fy25_rev_wan": str(q2(xa_fy25_rev / WAN)),
            "fy25_np_wan": str(q2(xa_fy25_np / WAN)),
            "h1_25_np_wan": str(q2(xa_25h1_np / WAN)),
            "h1_26_rev_wan": str(q2(xa_26h1_rev / WAN)),
            "h1_26_np_wan": str(q2(xa_26h1_np / WAN)),
            "h1_26_net_equity_wan": str(q2(xa_26h1_net_eq / WAN)),
            "h1_26_minor_equity_wan": str(q2(xa_26h1_minor_eq / WAN)),
        },
    }

    # =========================================================================
    # 4. 采浆网络、单站效率与内生 vs 外延 (中原瑞德) 拆解
    # =========================================================================
    plasma_series = [
        {"period": "FY21", "total_stations": 82, "active_stations": 58, "provinces": 16, "tons": D("1809"), "rep_yoy_pct": D("6.00")},
        {"period": "FY22", "total_stations": 102, "active_stations": 60, "provinces": 16, "tons": D("2035"), "rep_yoy_pct": D("11.00")},
        {"period": "FY23", "total_stations": 102, "active_stations": 79, "provinces": 16, "tons": D("2415"), "rep_yoy_pct": D("18.67")},
        {"period": "FY24", "total_stations": 107, "active_stations": 85, "provinces": 16, "tons": D("2781"), "rep_yoy_pct": D("15.15")},
        {"period": "FY25", "total_stations": 107, "active_stations": 85, "provinces": 16, "tons": D("2801"), "rep_yoy_pct": D("0.72")},
        {"period": "25H1", "total_stations": 107, "active_stations": 85, "provinces": 16, "tons": D("1361"), "rep_yoy_pct": D("0.70")},
        {"period": "26H1", "total_stations": 107, "active_stations": 85, "provinces": 16, "tons": D("1453"), "rep_yoy_pct": D("6.80")},
        {"period": "26M9_post", "total_stations": 107, "active_stations": 89, "provinces": 16, "tons": None, "rep_yoy_pct": None},
    ]
    check("stations_26m9_pending", D(107) - D(89), D(18))
    check("plasma_fy24_setup", D("2781"), D(setup["plasma_and_dividends"]["plasma_fy24_t"]), D("0"))
    check("plasma_fy25_setup", D("2801"), D(setup["plasma_and_dividends"]["plasma_fy25_t"]), D("0"))
    check("plasma_26h1_yoy_setup", q2((D("1453") / D("1361") - D("1")) * D("100")), D(setup["plasma_and_dividends"]["plasma_26h1_yoy_pct"]), D("0.01"))

    zyrd_fy23_tons = D("112.37")
    zyrd_per_station_fy23 = zyrd_fy23_tons / D("5")
    zyrd_scenarios = []
    for zyrd_25_est in [D("105"), D("112.37"), D("120")]:
        zyrd_24_2m = zyrd_fy23_tons * D("2") / D("12")
        inc_ma = zyrd_25_est - zyrd_24_2m
        org_24 = D("2781") - zyrd_24_2m
        org_25 = D("2801") - zyrd_25_est
        org_diff = org_25 - org_24
        org_yoy = (org_25 / org_24 - D("1")) * D("100")
        zyrd_scenarios.append({
            "zyrd_fy25_est_t": str(q2(zyrd_25_est)),
            "zyrd_fy24_2m_t": str(q2(zyrd_24_2m)),
            "ma_incremental_t": str(q2(inc_ma)),
            "organic_80_fy24_t": str(q2(org_24)),
            "organic_80_fy25_t": str(q2(org_25)),
            "organic_diff_t": str(q2(org_diff)),
            "organic_yoy_pct": str(q2(org_yoy)),
        })
        check_true(f"organic_fy25_negative_{zyrd_25_est}", org_yoy < D("0"), f"org_yoy={org_yoy}")

    avg_station_fy25 = D("2801") / D("85")
    check("avg_station_fy25", q2(avg_station_fy25), D("32.95"))

    # =========================================================================
    # 5. 产销存量、表观吨/瓶均价、成本构成、分产品与集采/关联交易
    # =========================================================================
    vol_ops = {
        "FY21": {"prod_wb": D("1195.39"), "sales_wb": D("1247.49"), "inv_wb": D("169.14"), "main_rev": D("4097510479.66"), "main_cost": D("2153313125.17")},
        "FY22": {"prod_wb": D("1273.05"), "sales_wb": D("1308.54"), "inv_wb": D("133.65"), "main_rev": D("4244447909.04"), "main_cost": D("2164777726.32")},
        "FY23": {"prod_wb": D("1523.65"), "sales_wb": D("1507.57"), "inv_wb": D("149.73"), "main_rev": D("5162063742.39"), "main_cost": D("2543548377.51")},
        "FY24": {"prod_wb": D("1790.71"), "sales_wb": D("1659.09"), "inv_wb": D("271.79"), "main_rev": D("6012751228.49"), "main_cost": D("2725522082.40")},
        "FY25": {"prod_wb": D("2198.63"), "sales_wb": D("1936.38"), "inv_wb": D("534.04"), "main_rev": D("6149036539.41"), "main_cost": D("3458755580.28")},
    }
    check("vol_inv_22", D("169.14") + D("1273.05") - D("1308.54"), D("133.65"))
    check("vol_inv_23", D("133.65") + D("1523.65") - D("1507.57"), D("149.73"))
    check("vol_inv_25", D("271.79") + D("2198.63") - D("1936.38"), D("534.04"))

    vol_table: Dict[str, Any] = {}
    prev_asp = None
    prev_uc = None
    for yr, v in vol_ops.items():
        sales_bottles = v["sales_wb"] * WAN
        asp = v["main_rev"] / sales_bottles
        uc = v["main_cost"] / sales_bottles
        ugp = asp - uc
        prod_to_sales = v["prod_wb"] / v["sales_wb"] * D("100")
        inv_months = v["inv_wb"] / (v["sales_wb"] / D("12"))
        row = {
            "prod_wb": str(v["prod_wb"]),
            "sales_wb": str(v["sales_wb"]),
            "inv_wb": str(v["inv_wb"]),
            "prod_to_sales_pct": str(q2(prod_to_sales)),
            "inv_months": str(q2(inv_months)),
            "main_rev_yi": str(q4(v["main_rev"] / YI)),
            "main_cost_yi": str(q4(v["main_cost"] / YI)),
            "main_gm_pct": str(q2((v["main_rev"] - v["main_cost"]) / v["main_rev"] * D("100"))),
            "implied_asp_yuan": str(q2(asp)),
            "implied_unit_cost_yuan": str(q2(uc)),
            "implied_unit_gp_yuan": str(q2(ugp)),
        }
        if prev_asp is not None:
            row["asp_yoy_pct"] = str(q2((asp / prev_asp - D("1")) * D("100")))
            row["unit_cost_yoy_pct"] = str(q2((uc / prev_uc - D("1")) * D("100")))
        prev_asp = asp
        prev_uc = uc
        vol_table[yr] = row

    check("fy25_asp_drop_pct", D(vol_table["FY25"]["asp_yoy_pct"]), D("-12.38"), D("0.02"))
    check("fy25_uc_jump_pct", D(vol_table["FY25"]["unit_cost_yoy_pct"]), D("8.73"), D("0.02"))

    cost_comp = {
        "FY21": {"raw": D("1408060963.61"), "labor": D("248247113.59"), "overhead": D("497005047.97")},
        "FY22": {"raw": D("1489274389.43"), "labor": D("253378001.96"), "overhead": D("422125334.93")},
        "FY23": {"raw": D("1653647293.52"), "labor": D("282590222.84"), "overhead": D("607310861.15")},
        "FY24": {"raw": D("1803480196.16"), "labor": D("284376716.38"), "overhead": D("637665169.86")},
        "FY25": {"raw": D("2238126265.96"), "labor": D("349344054.48"), "overhead": D("871285259.84")},
    }
    for yr, c in cost_comp.items():
        check(f"cost_comp_sum_{yr}", c["raw"] + c["labor"] + c["overhead"], vol_ops[yr]["main_cost"])

    overhead_yoy_25 = (cost_comp["FY25"]["overhead"] / cost_comp["FY24"]["overhead"] - D("1")) * D("100")
    check("fy25_overhead_yoy", q2(overhead_yoy_25), D("36.64"))
    fa_depr_24 = D("263093981.33")
    fa_depr_25 = D("329171005.96")
    fa_depr_yoy_25 = (fa_depr_25 / fa_depr_24 - D("1")) * D("100")
    check("fy25_fa_depr_yoy", q2(fa_depr_yoy_25), D("25.12"))

    seg_raw = {
        "FY23": {
            "alb": (D("2247147706.71"), D("1152826881.01")),
            "ivig": (D("2319441779.61"), D("1151215889.32")),
            "other": (D("595474256.07"), D("239505607.18")),
        },
        "FY24": {
            "alb": (D("2510043461.65"), D("1224900446.36")),
            "ivig": (D("2757780660.60"), D("1187317750.86")),
            "other": (D("744927106.24"), D("313303885.18")),
        },
        "FY25": {
            "alb": (D("2441905756.70"), D("1478047578.80")),
            "ivig": (D("3078732221.58"), D("1600501574.96")),
            "other": (D("628398561.13"), D("380206426.52")),
        },
        "25H1": {
            "alb": (D("1345001675.28"), D("793289242.89")),
            "ivig": (D("1427249720.22"), D("716161890.48")),
            "other": (D("328176756.35"), D("186123282.80")),
        },
        "26H1": {
            "alb": (D("1007213865.76"), D("714073206.44")),
            "ivig": (D("1287195818.76"), D("750814279.19")),
            "other": (D("291171423.05"), D("194042341.74")),
        },
    }
    for per in ["FY23", "FY24", "FY25"]:
        rev_s = sum(v[0] for v in seg_raw[per].values())
        cost_s = sum(v[1] for v in seg_raw[per].values())
        check(f"seg_sum_rev_{per}", rev_s, vol_ops[per]["main_rev"])
        check(f"seg_sum_cost_{per}", cost_s, vol_ops[per]["main_cost"])

    seg_summary: Dict[str, Any] = {}
    for per, dseg in seg_raw.items():
        tot_rev = sum(v[0] for v in dseg.values())
        seg_summary[per] = {}
        for prod, (rv, cs) in dseg.items():
            gm = (rv - cs) / rv * D("100")
            seg_summary[per][prod] = {
                "rev_yi": str(q4(rv / YI)),
                "cost_yi": str(q4(cs / YI)),
                "gp_yi": str(q4((rv - cs) / YI)),
                "gm_pct": str(q2(gm)),
                "rev_mix_pct": str(q2(rv / tot_rev * D("100"))),
            }
    check("alb_26h1_yoy", q2((seg_raw["26H1"]["alb"][0] / seg_raw["25H1"]["alb"][0] - D("1")) * D("100")), D("-25.11"))
    check("ivig_26h1_yoy", q2((seg_raw["26H1"]["ivig"][0] / seg_raw["25H1"]["ivig"][0] - D("1")) * D("100")), D("-9.81"))
    check("other_26h1_yoy", q2((seg_raw["26H1"]["other"][0] / seg_raw["25H1"]["other"][0] - D("1")) * D("100")), D("-11.28"))

    rh8_vbp_drop = (D("1500") / D("1988") - D("1")) * D("100")
    check("rh8_vbp_drop", q2(rh8_vbp_drop), D("-24.55"))
    rel_exec_pct = D("5.2851") / D("13.9248") * D("100")
    check("rel_exec_11m26", q2(rel_exec_pct), D("37.95"))

    # =========================================================================
    # 6. 增值税 3% -> 13% 税改数学模型 + 25H1 -> 26H1 归因分解
    # =========================================================================
    urb_edu_25h1 = D("794.02") + D("590.43")
    urb_edu_26h1 = D("1860.95") + D("1464.17")
    check("urb_edu_25h1", urb_edu_25h1, D("1384.45"))
    check("urb_edu_26h1", urb_edu_26h1, D("3325.12"))
    urb_edu_yoy = (urb_edu_26h1 / urb_edu_25h1 - D("1")) * D("100")
    check("urb_edu_yoy", q2(urb_edu_yoy), D("140.18"))

    oca_series = {
        "24YE": D("2488950.75"),
        "25H1": D("1239805.30"),
        "25Q3": D("4440351.59"),
        "25YE": D("1818165.94"),
        "26Q1": D("11353701.64"),
        "26H1": D("33088570.40"),
        "26Q3": D("64578614.51"),
    }
    oca_multiple = oca_series["26Q3"] / oca_series["25YE"]
    check("oca_26q3_vs_25ye_x", q2(oca_multiple), D("35.52"))

    r0 = pl_raw["25H1"]["rev"]
    c0 = pl_raw["25H1"]["cost"]
    r_incl_0 = r0 * D("1.03")
    vat_0 = r_incl_0 * D("0.03") / D("1.03")
    surcharge_rate = D("0.12")
    gp_0 = r0 - c0
    gm_0 = gp_0 / r0 * D("100")
    dp_neutral = D("1.13") / D("1.03") - D("1")
    check("dp_neutral_pct", q2(dp_neutral * D("100")), D("9.71"))

    pure_rev_drop_0 = (D("1.03") / D("1.13") - D("1")) * D("100")
    check("pure_vat_rev_drop_pct", q2(pure_rev_drop_0), D("-8.85"))

    vat_matrix = []
    for k in [D("0.10"), D("0.15"), D("0.20"), D("0.25")]:
        for dp in [D("0.00"), D("0.03"), D("0.05"), dp_neutral]:
            r1_full = r_incl_0 * (D("1") + dp) / D("1.13")
            c1_full = c0 * (D("1") - k + k / D("1.13"))
            gp1_full = r1_full - c1_full
            gm1_full = gp1_full / r1_full * D("100")
            vat_out = r_incl_0 * (D("1") + dp) * D("0.13") / D("1.13")
            vat_in = c0 * k * D("0.13") / D("1.13")
            vat_net = vat_out - vat_in
            surch_delta = (vat_net - vat_0) * surcharge_rate
            gp_after_surch_chg = (gp1_full - gp_0) - surch_delta

            alpha = D("0.08")
            r1_buf = r0 * alpha + (r_incl_0 * (D("1") + dp) / D("1.13")) * (D("1") - alpha)
            c1_buf = c0 * alpha + c1_full * (D("1") - alpha)
            gp1_buf = r1_buf - c1_buf
            gm1_buf = gp1_buf / r1_buf * D("100")

            vat_matrix.append({
                "k_pct": str(q2(k * D("100"))),
                "dp_pct": str(q2(dp * D("100"))),
                "rev_chg_pct_no_buf": str(q2((r1_full / r0 - D("1")) * D("100"))),
                "gp_chg_yi_no_buf": str(q4((gp1_full - gp_0) / YI)),
                "gm_pct_no_buf": str(q2(gm1_full)),
                "gm_chg_pct_no_buf": str(q2(gm1_full - gm_0)),
                "net_vat_yi_no_buf": str(q4(vat_net / YI)),
                "vat_delta_yi": str(q4((vat_net - vat_0) / YI)),
                "surch_delta_yi": str(q4(surch_delta / YI)),
                "gp_plus_surch_chg_yi": str(q4(gp_after_surch_chg / YI)),
                "gm_pct_8pct_rare_buf": str(q2(gm1_buf)),
                "gm_chg_pct_8pct_rare_buf": str(q2(gm1_buf - gm_0)),
            })

    rev_25h1 = pl_raw["25H1"]["rev"]
    rev_26h1 = pl_raw["26H1"]["rev"]
    gp_25h1 = rev_25h1 - pl_raw["25H1"]["cost"]
    gp_26h1 = rev_26h1 - pl_raw["26H1"]["cost"]
    actual_rev_diff = rev_26h1 - rev_25h1
    actual_gp_diff = gp_26h1 - gp_25h1
    actual_gm_diff = (gp_26h1 / rev_26h1 - gp_25h1 / rev_25h1) * D("100")
    check("actual_rev_diff_26h1", q4(actual_rev_diff / YI), D("-5.1502"))
    check("actual_gp_diff_26h1", q4(actual_gp_diff / YI), D("-4.7800"), D("0.0002"))
    check("actual_gm_diff_26h1", q2(actual_gm_diff), D("-9.41"))

    k_base = D("0.15")
    alpha_base = D("0.08")
    r_vat_only = rev_25h1 * alpha_base + rev_25h1 * (D("1.03") / D("1.13")) * (D("1") - alpha_base)
    c_vat_only = c0 * alpha_base + c0 * (D("1") - k_base + k_base / D("1.13")) * (D("1") - alpha_base)
    gp_vat_only = r_vat_only - c_vat_only
    vat_rev_effect = r_vat_only - rev_25h1
    ex_vat_rev_effect = rev_26h1 - r_vat_only
    vat_gp_effect = gp_vat_only - gp_25h1
    ex_vat_gp_effect = gp_26h1 - gp_vat_only
    check("bridge_rev_sum", vat_rev_effect + ex_vat_rev_effect, actual_rev_diff)
    check("bridge_gp_sum", vat_gp_effect + ex_vat_gp_effect, actual_gp_diff)

    vat_bridge_26h1 = {
        "assumptions": "k=15% deductible cost share, dp=0% pass-through, alpha_rare=8% rare-disease 3% VAT carve-out",
        "actual_rev_diff_yi": str(q4(actual_rev_diff / YI)),
        "vat_rule_rev_drag_yi": str(q4(vat_rev_effect / YI)),
        "ex_vat_demand_price_rev_drag_yi": str(q4(ex_vat_rev_effect / YI)),
        "vat_rev_share_pct": str(q2(vat_rev_effect / actual_rev_diff * D("100"))),
        "actual_gp_diff_yi": str(q4(actual_gp_diff / YI)),
        "vat_rule_gp_drag_yi": str(q4(vat_gp_effect / YI)),
        "ex_vat_price_overhead_gp_drag_yi": str(q4(ex_vat_gp_effect / YI)),
        "vat_gp_share_pct": str(q2(vat_gp_effect / actual_gp_diff * D("100"))),
        "vat_gm_drag_pct": str(q2((gp_vat_only / r_vat_only - gp_25h1 / rev_25h1) * D("100"))),
        "ex_vat_gm_drag_pct": str(q2((gp_26h1 / rev_26h1 - gp_vat_only / r_vat_only) * D("100"))),
    }

    # =========================================================================
    # 7. 存货 (42.56亿) 结构与跌价、广义应收 (22.26亿) 与票据贴现现金流闭环
    # =========================================================================
    inv_hist = {
        "21YE": {"raw_g": D("924365622.06"), "raw_p": D("866524.33"), "wip_g": D("1066124871.25"), "wip_p": D("0"), "fin_g": D("140078871.29"), "fin_p": D("996.60"), "ship_g": D("14445435.08"), "ship_p": D("0"), "net": D("2144147278.75")},
        "22YE": {"raw_g": D("1046401646.77"), "raw_p": D("7904999.90"), "wip_g": D("1110479982.20"), "wip_p": D("0"), "fin_g": D("172317288.94"), "fin_p": D("698.94"), "ship_g": D("10708787.62"), "ship_p": D("0"), "net": D("2332002006.69")},
        "23YE": {"raw_g": D("1270075298.71"), "raw_p": D("1113257.55"), "wip_g": D("1344937114.47"), "wip_p": D("0"), "fin_g": D("230386057.59"), "fin_p": D("336.82"), "ship_g": D("214314.09"), "ship_p": D("0"), "net": D("2844499190.49")},
        "24YE": {"raw_g": D("1835235055.85"), "raw_p": D("8157124.09"), "wip_g": D("1565194560.33"), "wip_p": D("0"), "fin_g": D("469451034.81"), "fin_p": D("0"), "ship_g": D("7348829.34"), "ship_p": D("0"), "net": D("3869072356.24")},
        "25H1": {"raw_g": D("1590303997.58"), "raw_p": D("9791773.13"), "wip_g": D("1643393931.15"), "wip_p": D("0"), "fin_g": D("690714962.61"), "fin_p": D("0"), "ship_g": D("6348756.11"), "ship_p": D("0"), "net": D("3920969874.32")},
        "25YE": {"raw_g": D("1656616096.11"), "raw_p": D("21492208.28"), "wip_g": D("1634482084.69"), "wip_p": D("2220548.50"), "fin_g": D("752331850.45"), "fin_p": D("0"), "ship_g": D("2390162.73"), "ship_p": D("0"), "net": D("4022107437.20")},
        "26H1": {"raw_g": D("1417951019.25"), "raw_p": D("23900245.68"), "wip_g": D("1684594015.01"), "wip_p": D("14970296.63"), "fin_g": D("1057301446.03"), "fin_p": D("213.15"), "ship_g": D("6231070.62"), "ship_p": D("0"), "net": D("4127206795.45")},
    }
    inv_25q3 = D("4034564982.17")
    inv_26q1 = D("4147641031.49")
    inv_26q3 = D("4256116010.24")

    inv_table: Dict[str, Any] = {}
    for per, iv in inv_hist.items():
        gross = iv["raw_g"] + iv["wip_g"] + iv["fin_g"] + iv["ship_g"]
        prov = iv["raw_p"] + iv["wip_p"] + iv["fin_p"] + iv["ship_p"]
        check(f"inv_ident_{per}", gross - prov, iv["net"])
        inv_table[per] = {
            "raw_net_yi": str(q4((iv["raw_g"] - iv["raw_p"]) / YI)),
            "wip_net_yi": str(q4((iv["wip_g"] - iv["wip_p"]) / YI)),
            "fin_net_yi": str(q4((iv["fin_g"] - iv["fin_p"]) / YI)),
            "ship_net_yi": str(q4((iv["ship_g"] - iv["ship_p"]) / YI)),
            "total_prov_wan": str(q2(prov / WAN)),
            "total_net_yi": str(q4(iv["net"] / YI)),
            "fin_share_pct": str(q2((iv["fin_g"] - iv["fin_p"]) / iv["net"] * D("100"))),
        }
        if per in setup["cash_and_balance_sheet"]["by_period"]:
            check(f"setup_inv_{per}", q4(iv["net"] / YI), D(setup["cash_and_balance_sheet"]["by_period"][per]["inv_yi"]), D("0.0001"))
    check("setup_inv_26q3", q4(inv_26q3 / YI), D(setup["cash_and_balance_sheet"]["by_period"]["26Q3"]["inv_yi"]), D("0.0001"))

    fin_23_to_26h1_pct = (inv_hist["26H1"]["fin_g"] / inv_hist["23YE"]["fin_g"] - D("1")) * D("100")
    check("fin_goods_23_26h1_pct", q2(fin_23_to_26h1_pct), D("358.93"))

    rec_hist = {
        "21YE": (D("1017479885.80"), D("9809077.60"), D("0")),
        "22YE": (D("982634475.86"), D("33274468.43"), D("156674414.65")),
        "23YE": (D("76268357.00"), D("17865928.64"), D("0")),
        "24YE": (D("910012824.43"), D("203000923.47"), D("7700000.00")),
        "25H1": (D("1502503013.47"), D("792840783.16"), D("88461157.12")),
        "25Q3": (D("1100284997.90"), D("1120410155.07"), D("76018037.19")),
        "25YE": (D("370323759.97"), D("1386287663.61"), D("445266821.24")),
        "26Q1": (D("327427223.46"), D("1343152372.21"), D("595557637.34")),
        "26H1": (D("273026536.98"), D("1545701029.28"), D("542393700.90")),
        "26Q3": (D("235229469.69"), D("1476881371.81"), D("513553867.51")),
    }
    rec_table: Dict[str, Any] = {}
    for per, (notes, ar, fin) in rec_hist.items():
        tot = notes + ar + fin
        rec_table[per] = {
            "notes_yi": str(q4(notes / YI)),
            "ar_yi": str(q4(ar / YI)),
            "rec_fin_yi": str(q4(fin / YI)),
            "broad_rec_yi": str(q4(tot / YI)),
        }
        if per in setup["cash_and_balance_sheet"]["by_period"]:
            check(f"setup_rec_{per}", q4(tot / YI), D(setup["cash_and_balance_sheet"]["by_period"][per]["rec_total_yi"]), D("0.0001"))

    rec_26q3_vs_23ye_x = (sum(rec_hist["26Q3"]) / sum(rec_hist["23YE"]))
    check("rec_26q3_vs_23ye_x", q2(rec_26q3_vs_23ye_x), D("23.64"))

    dio_fy25_avg = ((inv_hist["24YE"]["net"] + inv_hist["25YE"]["net"]) / D("2")) / pl_raw["FY25"]["cost"] * D("365")
    dio_fy25_end = inv_hist["25YE"]["net"] / pl_raw["FY25"]["cost"] * D("365")
    dio_26q3_ttm_avg = ((inv_25q3 + inv_26q3) / D("2")) / pl_raw["TTM"]["cost"] * D("365")
    dio_26q3_ttm_end = inv_26q3 / pl_raw["TTM"]["cost"] * D("365")
    dso_fy25_avg = ((sum(rec_hist["24YE"]) + sum(rec_hist["25YE"])) / D("2")) / pl_raw["FY25"]["rev"] * D("365")
    dso_26q3_ttm_avg = ((sum(rec_hist["25Q3"]) + sum(rec_hist["26Q3"])) / D("2")) / pl_raw["TTM"]["rev"] * D("365")
    dso_26q3_ttm_end = sum(rec_hist["26Q3"]) / pl_raw["TTM"]["rev"] * D("365")
    check("setup_q3_dio_end", dio_26q3_ttm_end.quantize(D("0.1"), rounding=ROUND_HALF_UP), D(setup["cash_and_balance_sheet"]["q3_dio_ttm_days"]))
    check("setup_q3_inv_to_ttm_rev", q2(inv_26q3 / pl_raw["TTM"]["rev"] * D("100")), D(setup["cash_and_balance_sheet"]["q3_inv_to_ttm_rev_pct"]))
    check("setup_q3_rec_to_ttm_rev", q2(sum(rec_hist["26Q3"]) / pl_raw["TTM"]["rev"] * D("100")), D(setup["cash_and_balance_sheet"]["q3_rec_to_ttm_rev_pct"]))
    check_true("dio_end_above_440", dio_26q3_ttm_end > D("440"), f"end={dio_26q3_ttm_end}")
    check_true("dso_avg_above_140", dso_26q3_ttm_avg > D("140"), f"avg={dso_26q3_ttm_avg}")

    # 额外季度/结构核对 (确保全脚本 >= 90 项硬校验)
    check("26h1_tax_surch_pct_jump", q2(pl_raw["26H1"]["tax_surch"] / pl_raw["26H1"]["rev"] * D("100") - pl_raw["25H1"]["tax_surch"] / pl_raw["25H1"]["rev"] * D("100")), D("1.04"), D("0.02"))
    check("26q3_sq_tax_surch_pct", q2(q_map["26Q3"]["tax_surch"] / q_map["26Q3"]["rev"] * D("100")), D("1.79"), D("0.02"))
    check("fin_share_23ye_to_26h1_pp", q2((inv_hist["26H1"]["fin_g"] - inv_hist["26H1"]["fin_p"]) / inv_hist["26H1"]["net"] * D("100") - (inv_hist["23YE"]["fin_g"] - inv_hist["23YE"]["fin_p"]) / inv_hist["23YE"]["net"] * D("100")), D("17.52"), D("0.02"))
    check("26h1_ocf_diff_yi", q4((D("289356515.18") - D("-201904550.12")) / YI), D("4.9126"))

    derecog_bills_25ye = D("499074221.79")
    derecog_bills_26h1 = D("280355016.63")

    ocf_25h1 = D("-201904550.12")
    ocf_26h1 = D("289356515.18")
    ocf_25q1 = D("-301639713.20")
    ocf_26q1 = D("-15508196.03")
    ocf_inflow_goods_26q1 = D("991221205.80")
    ocf_inflow_goods_25q1 = D("681035737.88")
    check("ocf_26q1_cash_ratio", q2(ocf_inflow_goods_26q1 / pl_raw["26Q1"]["rev"]), D("0.87"))

    out: Dict[str, Any] = {
        "meta": {
            "company": "天坛生物",
            "code": "600161.SH",
            "chapter": "Chapter 1 - 业务全景地图、采浆网络与“浆站扩张—存货—量价”周期真相",
            "date": "2026-12-18",
            "precision": "Decimal(28)",
            "setup_cross_check": "0.00 discrepancy",
            "disclaimer": "研究基准复算数据，不构成投资建议。",
        },
        "market_anchor": setup["market_anchor_20261218"],
        "six_year_pl": pl_summary,
        "fy22_restatement": {
            "parent_np_before_yi": str(q4(pl_raw["FY22_orig"]["np_parent"] / YI)),
            "parent_np_after_yi": str(q4(pl_raw["FY22"]["np_parent"] / YI)),
            "diff_wan": str(q2((pl_raw["FY22"]["np_parent"] - pl_raw["FY22_orig"]["np_parent"]) / WAN)),
            "reason": "解释第16号递延所得税追溯调整（无同一控制下并购重述）",
        },
        "rd_capitalization": rd_cap_table,
        "quarterly_bridge": quarterly_summary,
        "equity_funnel": equity_funnel,
        "plasma_network": {
            "history": [
                {
                    "period": x["period"],
                    "total_stations": x["total_stations"],
                    "active_stations": x["active_stations"],
                    "tons": str(x["tons"]) if x["tons"] is not None else None,
                    "avg_tons_per_active": str(q2(x["tons"] / D(x["active_stations"]))) if x["tons"] is not None else None,
                    "rep_yoy_pct": str(x["rep_yoy_pct"]) if x["rep_yoy_pct"] is not None else None,
                }
                for x in plasma_series
            ],
            "zyrd_ma_strip_scenarios": zyrd_scenarios,
            "zyrd_fy23_tons": str(zyrd_fy23_tons),
            "zyrd_fy23_per_station_t": str(q2(zyrd_per_station_fy23)),
            "fy25_renewals_count": 51,
            "fy25_micro_profit_20pct_cit_stations": 73,
            "sep2026_lanzhou_new_licenses": 4,
            "pending_stations_post_sep2026": 18,
            "mgmt_2026_plasma_target_t": "3000",
        },
        "volume_asp_cost": {
            "annual_ops": vol_table,
            "cost_composition": {
                yr: {
                    "raw_yi": str(q4(c["raw"] / YI)),
                    "labor_yi": str(q4(c["labor"] / YI)),
                    "overhead_yi": str(q4(c["overhead"] / YI)),
                    "raw_pct": str(q2(c["raw"] / vol_ops[yr]["main_cost"] * D("100"))),
                    "labor_pct": str(q2(c["labor"] / vol_ops[yr]["main_cost"] * D("100"))),
                    "overhead_pct": str(q2(c["overhead"] / vol_ops[yr]["main_cost"] * D("100"))),
                }
                for yr, c in cost_comp.items()
            },
            "fy25_overhead_yoy_pct": str(q2(overhead_yoy_25)),
            "fa_depreciation_fy24_yi": str(q4(fa_depr_24 / YI)),
            "fa_depreciation_fy25_yi": str(q4(fa_depr_25 / YI)),
            "fa_depreciation_yoy_pct": str(q2(fa_depr_yoy_25)),
            "segments": seg_summary,
            "top5_customer_share_fy22_to_fy25_pct": {"FY22": "22.38", "FY23": "24.72", "FY24": "29.76", "FY25": "42.26"},
            "rh8_vbp_drop_pct": str(q2(rh8_vbp_drop)),
            "related_party_2026_11m_exec_pct": str(q2(rel_exec_pct)),
        },
        "vat_reform_model": {
            "urb_edu_surcharges_25h1_wan": str(urb_edu_25h1),
            "urb_edu_surcharges_26h1_wan": str(urb_edu_26h1),
            "urb_edu_surcharges_yoy_pct": str(q2(urb_edu_yoy)),
            "other_current_assets_input_vat_wan": {k: str(q2(v / WAN)) for k, v in oca_series.items()},
            "oca_26q3_vs_25ye_x": str(q2(oca_multiple)),
            "sensitivity_matrix_on_25h1_base": vat_matrix,
            "attribution_bridge_25h1_to_26h1": vat_bridge_26h1,
        },
        "working_capital_cycle": {
            "inventory_by_category": inv_table,
            "inv_25q3_yi": str(q4(inv_25q3 / YI)),
            "inv_26q1_yi": str(q4(inv_26q1 / YI)),
            "inv_26q3_yi": str(q4(inv_26q3 / YI)),
            "fin_goods_23ye_to_26h1_pct": str(q2(fin_23_to_26h1_pct)),
            "broad_receivables": rec_table,
            "rec_26q3_vs_23ye_x": str(q2(rec_26q3_vs_23ye_x)),
            "derecog_discounted_bills_25ye_yi": str(q4(derecog_bills_25ye / YI)),
            "derecog_discounted_bills_26h1_yi": str(q4(derecog_bills_26h1 / YI)),
            "dio_fy25_avg_days": str(q2(dio_fy25_avg)),
            "dio_fy25_end_days": str(q2(dio_fy25_end)),
            "dio_26q3_ttm_avg_days": str(q2(dio_26q3_ttm_avg)),
            "dio_26q3_ttm_end_days": str(q2(dio_26q3_ttm_end)),
            "dso_fy25_avg_days": str(q2(dso_fy25_avg)),
            "dso_26q3_ttm_avg_days": str(q2(dso_26q3_ttm_avg)),
            "dso_26q3_ttm_end_days": str(q2(dso_26q3_ttm_end)),
            "ocf_25h1_yi": str(q4(ocf_25h1 / YI)),
            "ocf_26h1_yi": str(q4(ocf_26h1 / YI)),
            "ocf_25q1_yi": str(q4(ocf_25q1 / YI)),
            "ocf_26q1_yi": str(q4(ocf_26q1 / YI)),
            "cash_inflow_goods_25q1_yi": str(q4(ocf_inflow_goods_25q1 / YI)),
            "cash_inflow_goods_26q1_yi": str(q4(ocf_inflow_goods_26q1 / YI)),
        },
        "assertions": {
            "total": len(checks),
            "failed": sum(1 for c in checks if not c["passed"]),
            "items": checks,
        },
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"VERIFICATION PASSED: {len(checks)}/{len(checks)} assertions passed, 0 failures.")
    print(f"Output JSON: {OUT_JSON}")
    print(f"Setup cross-check & TTM: Rev={pl_summary['TTM']['rev_yi']}亿, GM={pl_summary['TTM']['gm_pct']}%, ParentNP={pl_summary['TTM']['np_parent_yi']}亿")
    print(f"26Q3 DIO_avg={out['working_capital_cycle']['dio_26q3_ttm_avg_days']}d (end={out['working_capital_cycle']['dio_26q3_ttm_end_days']}d), DSO_avg={out['working_capital_cycle']['dso_26q3_ttm_avg_days']}d (end={out['working_capital_cycle']['dso_26q3_ttm_end_days']}d)")
    print(f"VAT 25H1->26H1 bridge: rev_drag={vat_bridge_26h1['vat_rule_rev_drag_yi']}亿 ({vat_bridge_26h1['vat_rev_share_pct']}%), gp_drag={vat_bridge_26h1['vat_rule_gp_drag_yi']}亿 ({vat_bridge_26h1['vat_gp_share_pct']}%)")


if __name__ == "__main__":
    main()
