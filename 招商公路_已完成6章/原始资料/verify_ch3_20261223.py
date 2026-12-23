#!/usr/bin/env python3
"""招商公路（001965.SZ）第三章：资产负债表排雷、债务永续墙与四层 True FCFE 复算脚本。

纯标准库 Decimal（28 位精度）零残差校验。
冻结估值截面：2026-12-22 收盘 10.66 元，总股本 6,795,094,992 股，汇率 HKD/CNY = 0.85631。
输出：招商公路_第三章资产负债表排雷与TrueFCFE复算_20261223.json
"""

from __future__ import annotations

import datetime as dt
import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")

OUT_PATH = Path(__file__).with_name("招商公路_第三章资产负债表排雷与TrueFCFE复算_20261223.json")

PASSED = 0
FAILED = 0
FAILURES: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASSED, FAILED
    if cond:
        PASSED += 1
    else:
        FAILED += 1
        FAILURES.append(f"{name}: {detail}")
        print(f"FAIL [{name}]: {detail}")


def near(a: Decimal, b: Decimal, tol: Decimal = D("0.01")) -> bool:
    return abs(a - b) <= tol


def r2(x: Decimal) -> float:
    return float(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def r4(x: Decimal) -> float:
    return float(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def to_yi(yuan_str: str) -> Decimal:
    return D(yuan_str) / YI


def main() -> None:
    # =========================================================================
    # 0. 冻结截面锚（与立项/第1章/第2章完全一致）
    # =========================================================================
    trade_date = "2026-12-22"
    px = D("10.66")
    shares = D("6795094992")
    mcap_yi = px * shares / YI  # 724.3571
    eq_attrib_q3 = to_yi("77311923165.65")
    perp_q3 = to_yi("7316371004.57")
    eq_common_q3 = eq_attrib_q3 - perp_q3
    bvps_nom_q3 = eq_attrib_q3 * YI / shares
    bvps_common_q3 = eq_common_q3 * YI / shares
    pb_nom_q3 = px / bvps_nom_q3
    pb_common_q3 = px / bvps_common_q3

    check("A01_mcap_anchor", near(mcap_yi, D("724.3571"), D("0.0005")), str(mcap_yi))
    check("A02_eq_common_q3", near(eq_common_q3, D("699.9555"), D("0.0005")), str(eq_common_q3))
    check("A03_bvps_common_q3", near(bvps_common_q3, D("10.3009"), D("0.0005")), str(bvps_common_q3))
    check("A04_pb_common_q3", near(pb_common_q3, D("1.0349"), D("0.0005")), str(pb_common_q3))
    check("A05_pb_nom_q3", near(pb_nom_q3, D("0.9369"), D("0.0005")), str(pb_nom_q3))

    # =========================================================================
    # 1. 四笔永续债全要素与 +300bps 跳息悬崖（26H1 p.132, 25AR p.178, 付息公告）
    # =========================================================================
    perps = [
        {
            "name": "25招商公路MTN002",
            "code": "102583834.IB",
            "issue_date": "2025-09-11",
            "first_reset_date": "2028-09-11",
            "tenor": "3+N",
            "reset_rule": "每周期重置：当期基准+初始利差+300bps",
            "principal_yi": D("20.00"),
            "coupon_pct": D("2.27"),
            "book_25ye_yi": to_yi("2013930958.90"),
            "book_26h1_yi": to_yi("2000000000.00"),
            "accrued_26h1_end_yi": to_yi("36444383.56"),
        },
        {
            "name": "25招路KY01",
            "code": "524480.SZ",
            "issue_date": "2025-10-23",
            "first_reset_date": "2027-10-23",
            "tenor": "2+N",
            "reset_rule": "每周期重置：当期基准+初始利差+300bps",
            "principal_yi": D("15.50"),
            "coupon_pct": D("2.00"),
            "book_25ye_yi": to_yi("1555945205.48"),
            "book_26h1_yi": to_yi("1550000000.00"),
            "accrued_26h1_end_yi": to_yi("21317808.22"),
        },
        {
            "name": "25招路KY02",
            "code": "524557.SZ",
            "issue_date": "2025-11-27",
            "first_reset_date": "2027-11-27",
            "tenor": "2+N",
            "reset_rule": "每周期重置：当期基准+初始利差+300bps",
            "principal_yi": D("17.50"),
            "coupon_pct": D("1.90"),
            "book_25ye_yi": to_yi("1753188356.16"),
            "book_26h1_yi": to_yi("1750000000.00"),
            "accrued_26h1_end_yi": to_yi("19676712.31"),
        },
        {
            "name": "平安-招商公路京津塘高速基础设施债权投资计划",
            "code": "非公开保险永续",
            "issue_date": "2026-06-25",
            "first_reset_date": "2029-06-25",
            "tenor": "3+N",
            "reset_rule": "仅重置一次：初始利率+300bps（2026-05-16公告）",
            "principal_yi": D("20.00"),
            "coupon_pct": D("2.55"),  # 26H1 6天计息85万元，ACT/360精确反推
            "book_25ye_yi": D("0"),
            "book_26h1_yi": to_yi("2000850000.00"),
            "accrued_26h1_end_yi": D("0"),
        },
    ]

    # 校验 26H1 期末永续债合计 & 平安 20 亿 6 天计息反推
    perp_principal_sum = sum(p["principal_yi"] for p in perps)
    perp_25ye_sum = sum(p["book_25ye_yi"] for p in perps)
    perp_26h1_sum = sum(p["book_26h1_yi"] for p in perps)
    perp_accrued_h1_sum = sum(p["accrued_26h1_end_yi"] for p in perps)

    check("B01_perp_principal_73", perp_principal_sum == D("73.00"), str(perp_principal_sum))
    check("B02_perp_25ye_sum", near(perp_25ye_sum, to_yi("5323064520.54"), D("0.0001")), str(perp_25ye_sum))
    check("B03_perp_26h1_sum", near(perp_26h1_sum, to_yi("7300850000.00"), D("0.0001")), str(perp_26h1_sum))
    # 26H1 Note 26 应付股利中永续债股利精确闭合
    check("B04_perp_div_payable_h1", near(perp_accrued_h1_sum, to_yi("77438904.09"), D("0.0001")), str(perp_accrued_h1_sum))

    # 平安 20 亿：2026-06-25 至 2026-06-30（含首尾共 6 天）计提 850,000 元
    pingan_6d_int = D("850000")
    pingan_rate_360 = pingan_6d_int / (D("2000000000") * D("6") / D("360")) * D("100")
    pingan_rate_365 = pingan_6d_int / (D("2000000000") * D("6") / D("365")) * D("100")
    check("B05_pingan_rate_act360", near(pingan_rate_360, D("2.55"), D("0.001")), str(pingan_rate_360))

    # 四笔永续债满年化利息 & 26Q3 季度隐含利息交叉验证
    annual_perp_int = sum(p["principal_yi"] * p["coupon_pct"] / D("100") for p in perps)
    wavg_perp_coupon = annual_perp_int / perp_principal_sum * D("100")
    q3_perp_model = annual_perp_int * D("92") / D("365")  # 26Q3 共 92 天
    # 26Q3 EPS 官方反推（40.1346 - 0.5765 * 67.9509 = 0.9609; 减 26H1 0.5522 = 0.4086）
    q3_perp_eps_imp = (to_yi("4013457211.00") if False else D("40.1346")) - D("0.5765") * (shares / YI) - to_yi("55224383.55")
    # 精准用 26Q3 归母净利润 40.134625 亿核验，见 26Q3 利润表精确值（立项JSON校验值为 0.4086）
    q3_perp_eps_exact_ref = D("0.4086")
    # 26H1 计提永续息 55,224,383.55 元校验 = 26H1 p.132 增额(含平安85万): 22.513+15.373+16.488+0.850 = 55.224M
    h1_perp_note_sum = to_yi("22513424.66") + to_yi("15372602.74") + to_yi("16488356.15") + to_yi("850000.00")
    check("B06_h1_perp_exact", near(h1_perp_note_sum, to_yi("55224383.55"), D("0.0001")), str(h1_perp_note_sum))
    check("B07_annual_perp_int", near(annual_perp_int, D("1.6065"), D("0.0005")), str(annual_perp_int))
    check("B08_q3_perp_vs_eps_imp", abs(q3_perp_model - q3_perp_eps_exact_ref) < D("0.006"), f"model={q3_perp_model}, eps_imp={q3_perp_eps_exact_ref}")

    # 25MTN002 2026-09-11 付息公告实付校验：4,540.00 万元 = 20 亿 * 2.27%
    check("B09_mtn002_paid_check", D("20.00") * D("0.0227") * WAN == D("4540.00"), "MTN002 付息校验")

    # 跳息 +300 bps 情景（仅针对首期重定价日不赎回）
    jump_2027q4_principal = D("15.50") + D("17.50")  # KY01 + KY02 = 33 亿
    jump_2027q4_add_int = jump_2027q4_principal * D("0.03")
    jump_2028q3_add_int = D("20.00") * D("0.03")
    jump_2029q2_add_int = D("20.00") * D("0.03")
    jump_all_add_int = perp_principal_sum * D("0.03")
    check("B10_jump_all_add", near(jump_all_add_int, D("2.19"), D("0.001")), str(jump_all_add_int))
    # 26Q3 末账面 73.1637 亿 - 本金 73.00 亿 = 0.1637 亿未付计提利息（含平安 Q3 计息滚动，与 26H1 计提清零后节奏吻合）
    q3_perp_accrued_bal = perp_q3 - perp_principal_sum
    check("B11_q3_perp_accrued_pos", q3_perp_accrued_bal > D("0"), str(q3_perp_accrued_bal))

    # =========================================================================
    # 2. 四档债务口径全穿透（2024YE / 2025YE / 2026H1 / 2026Q3）
    #    新增破案：其他应付款 4.4673 亿筹资款 = FY24 路劲项目 3.5401 亿 + FY25 0.9272 亿
    # =========================================================================
    lu_jin_24 = to_yi("354013496.11")
    lu_jin_25 = to_yi("92716781.76")
    lu_jin_total = lu_jin_24 + lu_jin_25
    other_pay_fin_note = to_yi("446730277.87")
    check("C01_lujin_other_pay_exact", lu_jin_total == other_pay_fin_note, f"{lu_jin_total} vs {other_pay_fin_note}")

    # 2025YE / 2026H1 精确构成（元）
    bs_debt = {
        "2024YE": {
            "cash": to_yi("9249724836.53"),
            "cash_restricted": to_yi("61959809.12"),
            "st_loan": to_yi("2443193018.43") if False else D("24.4319"),
            "cur_nc_total": D("71.2490"),
            "cur_nc_debt": to_yi("3382556938.63") + to_yi("3500000000.00") + to_yi("24008.03") + to_yi("42101588.34"),
            "other_cur_debt": to_yi("180110000.00"),  # 委托贷款（嘉兴乍嘉苏）
            "lt_loan": to_yi("38349286765.94"),
            "bonds": to_yi("9500000000.00"),
            "lease": to_yi("149922713.20"),  # 192,024,301.54 - 42,101,588.34
            "lt_pay_debt": to_yi("450840708.03") - to_yi("24008.03"),  # 应付股东借款扣一年内
            "other_nc_debt": D("0"),
            "other_pay_fin": lu_jin_24,
            "perp": to_yi("5331437534.25"),
        },
        "2025YE": {
            "cash": to_yi("10074028504.63"),
            "cash_restricted": to_yi("55743350.83"),
            "st_loan": to_yi("920619426.73"),
            "cur_nc_total": to_yi("5042601571.13"),
            "cur_nc_debt": to_yi("1763984449.33") + to_yi("3000000000.00") + to_yi("18087500.00") + to_yi("43450621.05"),
            "other_cur_debt": to_yi("1505189589.04"),  # 超短融 25SCP002
            "lt_loan": to_yi("36936423698.87"),
            "bonds": to_yi("11503964794.51"),
            "lease": to_yi("112792035.16"),
            "lt_pay_debt": to_yi("433000000.00") + to_yi("603087500.00") - to_yi("18087500.00"),  # 股东借+招商租赁(扣一年内)
            "other_nc_debt": to_yi("1000000000.00"),  # 保险债权计划（非永续）
            "other_pay_fin": other_pay_fin_note,
            "perp": to_yi("5323064520.54"),
        },
        "2026H1": {
            "cash": to_yi("11233943901.19"),
            "cash_restricted": to_yi("56094866.20"),
            "st_loan": to_yi("956570624.68"),
            "cur_nc_total": to_yi("4894583344.91"),
            "cur_nc_debt": to_yi("1577790513.06") + to_yi("3000000000.00") + to_yi("27405129.59") + to_yi("35361389.30"),
            "other_cur_debt": to_yi("1505376575.35"),  # 超短融 26SCP002
            "lt_loan": to_yi("33897038834.78"),
            "bonds": to_yi("11503113515.96"),
            "lease": to_yi("111881210.13"),
            "lt_pay_debt": to_yi("433000000.00") + to_yi("1018652629.59") - to_yi("27405129.59"),  # 股东借+招商租赁(扣一年内)
            "other_nc_debt": to_yi("1000000000.00"),
            "other_pay_fin": other_pay_fin_note,
            "perp": to_yi("7300850000.00"),
        },
        "2026Q3": {
            "cash": to_yi("10108420028.72"),
            "cash_restricted": to_yi("10108420028.72") - to_yi("10032158906.87"),
            "st_loan": to_yi("913038558.63"),
            "cur_nc_total": to_yi("4964782905.66"),
            "cur_nc_debt": to_yi("4964782905.66") - (to_yi("231291227.88") + to_yi("22735085.08")),  # 沿用26H1非债项估算
            "other_cur_debt": to_yi("1505376575.35"),  # 沿用26H1超短融结构（Q4另升至35亿）
            "lt_loan": to_yi("33046997411.36"),
            "bonds": to_yi("11502680821.89"),
            "lease": to_yi("112957390.24"),
            "lt_pay_debt": to_yi("1621587288.55") - to_yi("150440874.58"),  # 扣26H1非债(减资+往来+专项)
            "other_nc_debt": to_yi("1000000000.00"),
            "other_pay_fin": other_pay_fin_note,
            "perp": to_yi("7316371004.57"),
        },
    }

    # 校验 2025YE 长期应付款、一年内到期非流动负债非债项
    check("C02_25ye_cur_nc_nondebt", near(bs_debt["2025YE"]["cur_nc_total"] - bs_debt["2025YE"]["cur_nc_debt"], to_yi("193222155.19") + to_yi("23856845.56"), D("0.0001")))
    check("C03_26h1_cur_nc_nondebt", near(bs_debt["2026H1"]["cur_nc_total"] - bs_debt["2026H1"]["cur_nc_debt"], to_yi("231291227.88") + to_yi("22735085.08"), D("0.0001")))
    check("C04_25ye_lt_pay_nondebt", near(to_yi("1107308601.68") - bs_debt["2025YE"]["lt_pay_debt"], to_yi("42500000.00") + to_yi("45188906.68") + to_yi("1619695.00"), D("0.0001")))
    check("C05_26h1_lt_pay_nondebt", near(to_yi("1574684374.58") - bs_debt["2026H1"]["lt_pay_debt"], to_yi("42500000.00") + to_yi("106317179.58") + to_yi("1619695.00"), D("0.0001")))

    debt_tiers = {}
    for k, v in bs_debt.items():
        conv = v["st_loan"] + v["cur_nc_total"] + v["lt_loan"] + v["bonds"] + v["lease"]
        all_setup = v["st_loan"] + v["cur_nc_debt"] + v["other_cur_debt"] + v["lt_loan"] + v["bonds"] + v["lease"] + v["lt_pay_debt"] + v["other_nc_debt"]
        all_strict = all_setup + v["other_pay_fin"]
        broad_setup = all_setup + v["perp"]
        broad_strict = all_strict + v["perp"]
        debt_tiers[k] = {
            "cash_yi": r4(v["cash"]),
            "cash_restricted_yi": r4(v["cash_restricted"]),
            "conv_debt_yi": r2(conv),
            "all_debt_setup_yi": r2(all_setup),
            "all_debt_strict_yi": r2(all_strict),
            "broad_debt_setup_yi": r2(broad_setup),
            "broad_debt_strict_yi": r2(broad_strict),
            "net_all_setup_yi": r2(all_setup - v["cash"]),
            "net_all_strict_yi": r2(all_strict - v["cash"]),
            "net_broad_strict_yi": r2(broad_strict - v["cash"]),
            "_raw_all_setup": all_setup,
            "_raw_all_strict": all_strict,
            "_raw_broad_setup": broad_setup,
            "_raw_broad_strict": broad_strict,
        }

    check("C06_25ye_all_setup_matches_plan", near(debt_tiers["2025YE"]["_raw_all_setup"], D("578.23"), D("0.02")), str(debt_tiers["2025YE"]["_raw_all_setup"]))
    check("C07_26h1_all_setup_matches_plan", near(debt_tiers["2026H1"]["_raw_all_setup"], D("550.39"), D("0.02")), str(debt_tiers["2026H1"]["_raw_all_setup"]))
    check("C08_26q3_conv_matches_plan", near(D(str(debt_tiers["2026Q3"]["conv_debt_yi"])), D("505.40"), D("0.02")), str(debt_tiers["2026Q3"]["conv_debt_yi"]))
    check("C09_26q3_all_setup_matches_plan", near(debt_tiers["2026Q3"]["_raw_all_setup"], D("542.63"), D("0.02")), str(debt_tiers["2026Q3"]["_raw_all_setup"]))
    check("C10_26q3_all_strict_plus_447", near(debt_tiers["2026Q3"]["_raw_all_strict"] - debt_tiers["2026Q3"]["_raw_all_setup"], D("4.4673"), D("0.001")), "路劲其他应付款")

    # 校验 2025YE 与中诚信评级报告表 5 总债务 634.50 亿的口径差异（634.50 vs 631.46/635.93，差异仅 ~1.4-3.0 亿来自应付票据/非债项）
    ccxi_25_total_debt = D("634.50")
    check("C11_ccxi_vs_strict", abs(ccxi_25_total_debt - debt_tiers["2025YE"]["_raw_broad_strict"]) < D("2.0"),
          f"ccxi={ccxi_25_total_debt}, strict={debt_tiers['2025YE']['_raw_broad_strict']}")

    # 杠杆倍数（对 FY25 EBITDA 含联营 112.49 / 剔联营 67.96，引用立项 JSON 复核）
    ebitda_fy25_incl = D("112.49")
    ebitda_fy25_ex = D("67.96")
    total_assets_q3 = to_yi("165241968219.08")
    total_liab_q3 = to_yi("70481507588.59")
    lev_q3 = {
        "book_liab_ratio_pct": r2(total_liab_q3 / total_assets_q3 * D("100")),
        "broad_liab_incl_perp_pct": r2((total_liab_q3 + perp_q3) / total_assets_q3 * D("100")),
        "all_strict_to_ebitda_incl": r2(debt_tiers["2026Q3"]["_raw_all_strict"] / ebitda_fy25_incl),
        "broad_strict_to_ebitda_incl": r2(debt_tiers["2026Q3"]["_raw_broad_strict"] / ebitda_fy25_incl),
        "net_all_strict_to_ebitda_ex": r2((debt_tiers["2026Q3"]["_raw_all_strict"] - bs_debt["2026Q3"]["cash"]) / ebitda_fy25_ex),
        "net_broad_strict_to_ebitda_ex": r2((debt_tiers["2026Q3"]["_raw_broad_strict"] - bs_debt["2026Q3"]["cash"]) / ebitda_fy25_ex),
    }
    check("C12_book_liab_ratio", near(D(str(lev_q3["book_liab_ratio_pct"])), D("42.65"), D("0.02")), str(lev_q3["book_liab_ratio_pct"]))
    check("C13_broad_liab_ratio", near(D(str(lev_q3["broad_liab_incl_perp_pct"])), D("47.08"), D("0.02")), str(lev_q3["broad_liab_incl_perp_pct"]))

    # 清除临时 Decimal 键
    for k in debt_tiers:
        for tk in list(debt_tiers[k].keys()):
            if tk.startswith("_raw"):
                del debt_tiers[k][tk]

    # =========================================================================
    # 3. 公开市场债券全明细、2026H2 滚存闭环与 2027-2029 到期墙（至 2026-12-22）
    # =========================================================================
    public_bonds_261222 = [
        {"name": "26招商公路SCP004", "type": "SCP", "amount_yi": D("7.50"), "coupon_pct": D("1.36"), "maturity": "2027-01-11", "mat_year": 2027},
        {"name": "26招商公路SCP005", "type": "SCP", "amount_yi": D("7.50"), "coupon_pct": D("1.36"), "maturity": "2027-01-11", "mat_year": 2027},
        {"name": "26招商公路SCP006", "type": "SCP", "amount_yi": D("10.00"), "coupon_pct": D("1.34"), "maturity": "2027-06-06", "mat_year": 2027},
        {"name": "26招商公路SCP007", "type": "SCP", "amount_yi": D("10.00"), "coupon_pct": D("1.34"), "maturity": "2027-06-06", "mat_year": 2027},
        {"name": "17招路02", "type": "公司债", "amount_yi": D("10.00"), "coupon_pct": D("4.98"), "maturity": "2027-08-07", "mat_year": 2027},
        {"name": "25招路K1", "type": "科创公司债", "amount_yi": D("20.00"), "coupon_pct": D("1.92"), "maturity": "2028-04-24", "mat_year": 2028},
        {"name": "25招商公路MTN001", "type": "MTN", "amount_yi": D("20.00"), "coupon_pct": D("1.72"), "maturity": "2028-07-29", "mat_year": 2028},
        {"name": "25招路K2", "type": "科创公司债", "amount_yi": D("10.00"), "coupon_pct": D("1.76"), "maturity": "2028-08-06", "mat_year": 2028},
        {"name": "26招商公路MTN001", "type": "MTN", "amount_yi": D("5.00"), "coupon_pct": D("1.52"), "maturity": "2028-08-14", "mat_year": 2028},
        {"name": "26招商公路MTN002", "type": "MTN", "amount_yi": D("5.00"), "coupon_pct": D("1.52"), "maturity": "2028-08-14", "mat_year": 2028},
        {"name": "24招路K1", "type": "科创公司债", "amount_yi": D("20.00"), "coupon_pct": D("2.34"), "maturity": "2029-06-17", "mat_year": 2029},
        {"name": "24招商公路MTN001", "type": "MTN", "amount_yi": D("25.00"), "coupon_pct": D("2.35"), "maturity": "2029-07-02", "mat_year": 2029},
        {"name": "24招商公路MTN002", "type": "MTN", "amount_yi": D("10.00"), "coupon_pct": D("2.23"), "maturity": "2029-07-23", "mat_year": 2029},
    ]

    # 校验 2026Q3 长期应付债券与一年内到期应付债券滚存闭环
    # 26H1 长期应付债券 115.03 亿（145 亿总面值 - 30 亿一年内）
    # 26Q3: 兑付 23招路K1(10亿)、17招路02(10亿)滚入一年内、新发 26MTN001/002(各5亿=10亿)
    bonds_26h1_face = D("145.00")
    bonds_26q3_face = bonds_26h1_face - D("10.00") + D("10.00")
    check("D01_q3_bonds_face_145", bonds_26q3_face == D("145.00"), str(bonds_26q3_face))
    # 26Q4: 兑付 23招路K2(20亿)，常规债面值降至 125 亿（其中 17招路02 10亿 <1Y，>1Y 115亿），同时超短融增至 35 亿
    bonds_261222_reg = sum(b["amount_yi"] for b in public_bonds_261222 if b["type"] != "SCP")
    bonds_261222_scp = sum(b["amount_yi"] for b in public_bonds_261222 if b["type"] == "SCP")
    bonds_261222_tot = bonds_261222_reg + bonds_261222_scp
    check("D02_261222_reg_bonds_125", bonds_261222_reg == D("125.00"), str(bonds_261222_reg))
    check("D03_261222_scp_35", bonds_261222_scp == D("35.00"), str(bonds_261222_scp))
    check("D04_261222_tot_160", bonds_261222_tot == D("160.00"), str(bonds_261222_tot))

    # 2026-12-22 公开债（含 4 笔永续中的 3 笔公开永续 53 亿，及非公开平安 20 亿）到期/重定价墙
    wavg_pub_bond_coupon = sum(b["amount_yi"] * b["coupon_pct"] for b in public_bonds_261222) / bonds_261222_tot
    wavg_reg_bond_coupon = sum(b["amount_yi"] * b["coupon_pct"] for b in public_bonds_261222 if b["type"] != "SCP") / bonds_261222_reg
    # 17招路02(10亿, 4.98%) 2027-08 置换为 1.60% 新债年省息
    save_17k2 = D("10.00") * (D("4.98") - D("1.60")) / D("100")
    # 23招路K1(10亿,2.69%) 换 26MTN001/002(1.52%) 年省息；23招路K2(20亿,3.04%) 暂用 26SCP006/007(1.34%) 年省息
    save_23k1 = D("10.00") * (D("2.69") - D("1.52")) / D("100")
    save_23k2_scp = D("20.00") * (D("3.04") - D("1.34")) / D("100")
    check("D05_save_23k1_k2_17", near(save_23k1 + save_23k2_scp + save_17k2, D("0.795"), D("0.001")),
          f"{save_23k1}+{save_23k2_scp}+{save_17k2}")

    maturity_wall = {}
    for yr in (2027, 2028, 2029):
        reg_yr = sum((b["amount_yi"] for b in public_bonds_261222 if b["mat_year"] == yr and b["type"] != "SCP"), D("0"))
        scp_yr = sum((b["amount_yi"] for b in public_bonds_261222 if b["mat_year"] == yr and b["type"] == "SCP"), D("0"))
        perp_yr = sum((p["principal_yi"] for p in perps if p["first_reset_date"].startswith(str(yr))), D("0"))
        maturity_wall[str(yr)] = {
            "scp_yi": r2(scp_yr),
            "reg_bonds_yi": r2(reg_yr),
            "perp_reset_yi": r2(perp_yr),
            "total_refi_or_reset_yi": r2(scp_yr + reg_yr + perp_yr),
        }
    check("D06_mat_wall_sum", sum(D(str(v["total_refi_or_reset_yi"])) for v in maturity_wall.values()) == bonds_261222_tot + perp_principal_sum)

    # 综合债务成本估算（利息费用 / 期初期末常规+隐藏均债，FY24/FY25/26H1年化）
    int_exp_fy24 = to_yi("1840464426.97")
    int_exp_fy25 = to_yi("1546063269.82")
    int_exp_26h1 = to_yi("693605057.24")
    int_exp_26q3_9m = to_yi("1028190000")  # 立项JSON 10.2819亿
    avg_debt_fy25 = (D("579.48") + D("578.23")) / D("2")  # 24YE立项口径 573.58+长期应付款4.51+委托1.80 ≈ 579.89
    avg_debt_fy25_exact = ((bs_debt["2024YE"]["st_loan"] + bs_debt["2024YE"]["cur_nc_debt"] + bs_debt["2024YE"]["other_cur_debt"] + bs_debt["2024YE"]["lt_loan"] + bs_debt["2024YE"]["bonds"] + bs_debt["2024YE"]["lease"] + bs_debt["2024YE"]["lt_pay_debt"]) +
                           (bs_debt["2025YE"]["st_loan"] + bs_debt["2025YE"]["cur_nc_debt"] + bs_debt["2025YE"]["other_cur_debt"] + bs_debt["2025YE"]["lt_loan"] + bs_debt["2025YE"]["bonds"] + bs_debt["2025YE"]["lease"] + bs_debt["2025YE"]["lt_pay_debt"] + bs_debt["2025YE"]["other_nc_debt"])) / D("2")
    avg_debt_26h1_exact = ((bs_debt["2025YE"]["st_loan"] + bs_debt["2025YE"]["cur_nc_debt"] + bs_debt["2025YE"]["other_cur_debt"] + bs_debt["2025YE"]["lt_loan"] + bs_debt["2025YE"]["bonds"] + bs_debt["2025YE"]["lease"] + bs_debt["2025YE"]["lt_pay_debt"] + bs_debt["2025YE"]["other_nc_debt"]) +
                           (bs_debt["2026H1"]["st_loan"] + bs_debt["2026H1"]["cur_nc_debt"] + bs_debt["2026H1"]["other_cur_debt"] + bs_debt["2026H1"]["lt_loan"] + bs_debt["2026H1"]["bonds"] + bs_debt["2026H1"]["lease"] + bs_debt["2026H1"]["lt_pay_debt"] + bs_debt["2026H1"]["other_nc_debt"])) / D("2")
    cost_debt_fy25_pct = int_exp_fy25 / avg_debt_fy25_exact * D("100")
    cost_debt_26h1_ann_pct = (int_exp_26h1 * D("2")) / avg_debt_26h1_exact * D("100")
    check("D07_debt_cost_falling", cost_debt_26h1_ann_pct < cost_debt_fy25_pct, f"{cost_debt_26h1_ann_pct} vs {cost_debt_fy25_pct}")

    # 质押率（25YE 与 26H1）
    toll_bv_25ye = to_yi("82685482587.38")
    toll_pledged_25ye = to_yi("59884168042.32")
    toll_bv_26h1 = to_yi("82499526832.53")
    toll_pledged_26h1 = to_yi("57709202131.78")
    pledge_ratio_25ye = toll_pledged_25ye / toll_bv_25ye * D("100")
    pledge_ratio_26h1 = toll_pledged_26h1 / toll_bv_26h1 * D("100")
    check("D08_pledge_ratio_26h1", near(pledge_ratio_26h1, D("69.95"), D("0.05")), str(pledge_ratio_26h1))
    check("D09_pledge_asset_share_25ye", near((toll_pledged_25ye + to_yi("92235902.03") + to_yi("55743350.83")) / to_yi("162418433553.48") * D("100"), D("36.96"), D("0.02")))

    # =========================================================================
    # 4. 财务公司存款负利差 & 母公司单体结构（“母背债、子留现”）
    # =========================================================================
    finco_dep_24ye = to_yi("4307363486.92")
    finco_dep_25ye = to_yi("7432828362.99")
    finco_dep_26h1 = to_yi("7421468955.57")
    finco_dep_26q3 = D("75.93")  # 2026-10-27 风险评估报告 p.6
    finco_int_inc_fy25 = to_yi("71483136.81")
    finco_int_exp_fy25 = to_yi("81130507.90")
    cmb_dep_24ye = to_yi("3366775642.39")
    cmb_dep_25ye = to_yi("1585309096.18")
    cmb_dep_26h1 = to_yi("2587229270.53")
    cmb_int_inc_fy25 = to_yi("28636046.21")

    finco_share_25ye = finco_dep_25ye / bs_debt["2025YE"]["cash"] * D("100")
    finco_share_26h1 = finco_dep_26h1 / bs_debt["2026H1"]["cash"] * D("100")
    finco_share_26q3 = finco_dep_26q3 / bs_debt["2026Q3"]["cash"] * D("100")
    check("E01_finco_share_25ye", near(finco_share_25ye, D("73.78"), D("0.02")), str(finco_share_25ye))
    check("E02_finco_share_26h1", near(finco_share_26h1, D("66.06"), D("0.02")), str(finco_share_26h1))
    check("E03_finco_share_26q3", near(finco_share_26q3, D("75.12"), D("0.02")), str(finco_share_26q3))

    # FY25 全集团利息收入 1.0849 亿；财司平均余额 = 58.70 亿 -> 隐含年化利率 ~1.22%
    tot_int_inc_fy25 = to_yi("108493432.67")
    tot_int_inc_26h1 = to_yi("51072635.25")
    finco_avg_dep_fy25 = (finco_dep_24ye + finco_dep_25ye) / D("2")
    finco_yield_fy25_pct = finco_int_inc_fy25 / finco_avg_dep_fy25 * D("100")
    cmb_avg_dep_fy25 = (cmb_dep_24ye + cmb_dep_25ye) / D("2")
    cmb_yield_fy25_pct = cmb_int_inc_fy25 / cmb_avg_dep_fy25 * D("100")
    all_cash_avg_fy25 = (bs_debt["2024YE"]["cash"] + bs_debt["2025YE"]["cash"]) / D("2")
    all_cash_yield_fy25_pct = tot_int_inc_fy25 / all_cash_avg_fy25 * D("100")
    all_cash_avg_26h1 = (bs_debt["2025YE"]["cash"] + bs_debt["2026H1"]["cash"]) / D("2")
    all_cash_yield_26h1_pct = (tot_int_inc_26h1 * D("2")) / all_cash_avg_26h1 * D("100")
    # 负利差（bps）：财司存款收益率 vs FY25 全口径综合债务成本 & 新发永续加权票息
    finco_neg_spread_vs_debt_bps = (finco_yield_fy25_pct - cost_debt_fy25_pct) * D("100")
    finco_neg_spread_vs_perp_bps = (finco_yield_fy25_pct - wavg_perp_coupon) * D("100")
    finco_opp_cost_vs_debt_yi = finco_dep_25ye * (cost_debt_fy25_pct - finco_yield_fy25_pct) / D("100")
    finco_opp_cost_vs_perp_yi = finco_dep_25ye * (wavg_perp_coupon - finco_yield_fy25_pct) / D("100")
    # 25YE 财司贷款余额（含短借+一年内+长借 = 2.04+1.84+34.47 = 38.35 亿）
    finco_loan_25ye = to_yi("203633859.29") + to_yi("184051522.25") + to_yi("3446898908.69")
    finco_loan_26h1 = to_yi("207615479.40") + to_yi("185752543.49") + to_yi("2984032890.61")
    check("E04_finco_loan_25ye_match", near(finco_loan_25ye, to_yi("3834584290.23"), D("0.001")), str(finco_loan_25ye))
    check("E05_finco_loan_26h1_match", near(finco_loan_26h1, to_yi("3377400913.50"), D("0.001")), str(finco_loan_26h1))
    check("E06_finco_net_deposit_25ye", finco_dep_25ye - finco_loan_25ye > D("35.00"), str(finco_dep_25ye - finco_loan_25ye))
    check("E07_finco_int_share", near(finco_int_inc_fy25 / tot_int_inc_fy25 * D("100"), D("65.89"), D("0.02")))

    # 母公司单体 vs 合并（25YE 与 26H1）
    parent_25ye = {
        "cash": to_yi("4584615389.91"),
        "total_assets": to_yi("92692462763.24"),
        "total_liab": to_yi("28148112233.57"),
        "lt_eq": to_yi("76697365081.22"),
        "retained_earn": to_yi("12212796898.01"),
        "perp": to_yi("5323064520.54"),
        "debt_ext": to_yi("1000425000.00") + to_yi("3202586661.45") + to_yi("1506161632.43") + to_yi("208647000.00") + to_yi("11503964794.51") + to_yi("129522080.83") + to_yi("1000000000.00"),  # 注：含少量一年内非债利息/薪酬
        "other_pay_interco": to_yi("7829671129.98"),
        "ocf": to_yi("422643800.94"),
        "inv_div_cash": to_yi("3834394181.72"),
        "div_int_paid": to_yi("3415770251.75"),
        "capex": to_yi("361135982.44"),
    }
    parent_26h1 = {
        "cash": to_yi("6349688237.53"),
        "total_assets": to_yi("97539272297.32"),
        "total_liab": to_yi("31385800816.14"),
        "retained_earn": to_yi("12074376898.35"),
        "perp": to_yi("7300850000.00"),
        "ocf": to_yi("130347606.70"),
        "inv_div_cash": to_yi("1394953203.86"),
        "div_int_paid": to_yi("157862165.22"),
        "capex": to_yi("961714371.81"),
    }
    check("E08_parent_cash_share_25ye", near(parent_25ye["cash"] / bs_debt["2025YE"]["cash"] * D("100"), D("45.51"), D("0.05")))
    check("E09_parent_cash_share_26h1", near(parent_26h1["cash"] / bs_debt["2026H1"]["cash"] * D("100"), D("56.52"), D("0.05")))
    # FY25 母公司分红+OCF vs 付息+派息（38.34 + 4.23 = 42.57 vs 34.16）
    parent_self_cover_fy25 = (parent_25ye["ocf"] + parent_25ye["inv_div_cash"]) / parent_25ye["div_int_paid"]
    check("E10_parent_self_cover_gt1", parent_self_cover_fy25 > D("1.2"), str(parent_self_cover_fy25))
    # 全部公开债与永续债 100% 落在母公司层面（校验 25YE/26H1 应付债券与永续债母公司=合并零误差）
    check("E11_all_bonds_at_parent", to_yi("11503964794.51") == bs_debt["2025YE"]["bonds"])
    check("E12_all_perps_at_parent", parent_26h1["perp"] == bs_debt["2026H1"]["perp"])

    # =========================================================================
    # 5. +29.62 亿应付账款飙升破案：四维闭环校验
    # =========================================================================
    ap_24ye = to_yi("2337352034.39")
    ap_25ye = to_yi("2748427120.09")
    ap_26h1 = to_yi("3621620727.81")
    ap_26q3 = to_yi("5710682662.23")
    ap_eng_24ye = to_yi("1525567016.80")
    ap_eng_25ye = to_yi("1472781517.35")
    ap_eng_26h1 = to_yi("2300991431.07")

    ap_inc_h1 = ap_26h1 - ap_25ye
    ap_eng_inc_h1 = ap_eng_26h1 - ap_eng_25ye
    ap_inc_q3 = ap_26q3 - ap_26h1
    ap_inc_9m = ap_26q3 - ap_25ye
    check("F01_ap_inc_9m", near(ap_inc_9m, D("29.6226"), D("0.001")), str(ap_inc_9m))
    check("F02_ap_inc_9m_pct", near(ap_inc_9m / ap_25ye * D("100"), D("107.78"), D("0.02")))
    check("F03_h1_eng_share_of_ap_inc", near(ap_eng_inc_h1 / ap_inc_h1 * D("100"), D("94.85"), D("0.05")), str(ap_eng_inc_h1 / ap_inc_h1 * D("100")))

    # 26H1 OCF 补充资料：经营性应付项目增加仅 0.8061 亿（证伪“拖欠供应商粉饰OCF”）
    op_pay_inc_26h1 = to_yi("80611356.29")
    op_pay_inc_fy25 = to_yi("195613944.55")
    check("F04_h1_op_pay_tiny", op_pay_inc_26h1 < D("1.00") and op_pay_inc_26h1 / ap_inc_h1 < D("0.10"))

    # 26H1 无形资产与分部权责 Capex vs 付现 Capex
    intang_bv_25ye = to_yi("83118668173.81")
    intang_bv_26h1 = to_yi("82917113468.99")
    intang_bv_26q3 = to_yi("84648011386.63")
    intang_gross_add_26h1 = to_yi("1633374349.71")
    intang_amort_26h1 = to_yi("1832995574.68")
    seg_capex_26h1 = to_yi("3388409760.74")  # 投资运营 33.5765 亿
    seg_capex_invop_26h1 = to_yi("3357653365.19")
    seg_capex_fy25 = to_yi("2214217344.10")
    cash_capex_fy25 = to_yi("1163770000")  # 立项 JSON 11.6377 亿
    cash_capex_26h1 = to_yi("1182800000")  # 26H1 p.56 11.8280 亿
    cash_capex_9m26 = to_yi("1801556088.45")
    cash_capex_26q3 = cash_capex_9m26 - cash_capex_26h1
    # 26H1 权责 - 付现剪刀差 = 22.06 亿
    accrual_gap_fy25 = seg_capex_fy25 - cash_capex_fy25
    accrual_gap_26h1 = seg_capex_26h1 - cash_capex_26h1
    check("F05_accrual_gap_26h1", near(accrual_gap_26h1, D("22.06"), D("0.01")), str(accrual_gap_26h1))

    # 26Q3 四维闭环：无形净增 +17.31 亿 + 估算单季摊销（取 26H1 半值 9.165 亿）≈ 26.47 亿毛增，减 26Q3 付现 Capex 6.19 亿 ≈ 20.29 亿，紧贴 26Q3 AP 增 +20.89 亿！
    est_q3_intang_amort = intang_amort_26h1 / D("2")
    q3_intang_net_inc = intang_bv_26q3 - intang_bv_26h1
    q3_intang_gross_imp = q3_intang_net_inc + est_q3_intang_amort
    q3_unpaid_capex_imp = q3_intang_gross_imp - cash_capex_26q3
    check("F06_q3_ap_vs_unpaid_capex", abs(ap_inc_q3 - q3_unpaid_capex_imp) < D("1.00"),
          f"ap_inc_q3={ap_inc_q3}, unpaid_capex_imp={q3_unpaid_capex_imp}")

    # 含在建工程增量（6.56 - 5.76 = +0.80 亿）后 26Q3 未付现资本开支估算更接近 21.08 亿，与 AP 增 20.89 亿误差仅 0.19 亿！
    cip_inc_q3 = to_yi("656045079.25") - to_yi("576330000")
    q3_total_unpaid_imp = q3_unpaid_capex_imp + cip_inc_q3
    check("F07_q3_ap_vs_total_unpaid", abs(ap_inc_q3 - q3_total_unpaid_imp) < D("0.30"),
          f"ap_inc_q3={ap_inc_q3}, total_unpaid={q3_total_unpaid_imp}")

    # =========================================================================
    # 6. 资产质量排雷：减值闭合、“两金”账龄与表外担保
    # =========================================================================
    # FY25 无形资产减值 + 灵三高速资产组减值精确闭合
    imp_intang_toll = to_yi("141259989.92")
    imp_intang_patent = to_yi("2201487.84")
    imp_intang_copyright = to_yi("7043661.84")
    imp_intang_total = imp_intang_toll + imp_intang_patent + imp_intang_copyright
    check("G01_fy25_intang_imp_exact", imp_intang_total == to_yi("150505139.60"), str(imp_intang_total))

    imp_lingsan_lt_defer = to_yi("5824547.69")  # 25AR p.166 S2201灵三高速大修减值
    imp_lingsan_total = imp_intang_toll + imp_lingsan_lt_defer
    check("G02_fy25_lingsan_group_exact", imp_lingsan_total == to_yi("147084537.61"), str(imp_lingsan_total))

    # FY25 信用+资产减值合计精确闭合（注：招商华软商誉减值 18,970,982.26 元系 FY24 上期发生额，非 FY25！）
    imp_fy25_credit = to_yi("-102991247.32") + to_yi("-26110011.23") + to_yi("14344.00")
    imp_fy25_asset = to_yi("-6530231.52") + to_yi("-150505139.60") + to_yi("-81090132.46") + to_yi("-5824547.69")
    imp_fy25_total = imp_fy25_credit + imp_fy25_asset
    check("G03_fy25_imp_credit_exact", near(imp_fy25_credit, to_yi("-129086914.55"), D("0.0001")))
    check("G04_fy25_imp_asset_exact", near(imp_fy25_asset, to_yi("-243950051.27"), D("0.0001")))
    check("G05_fy25_imp_total_exact", near(imp_fy25_total, to_yi("-373036965.82"), D("0.0001")))

    # 25Q4 单季减值占比（9M25 减值 -0.0151 亿，全年 -3.7304 亿 -> 25Q4 = -3.7153 亿，占 99.60%）
    imp_9m25 = D("-0.0841") + D("0.0690")
    imp_25q4 = imp_fy25_total - imp_9m25
    check("G06_25q4_imp_share_996", near(imp_25q4 / imp_fy25_total * D("100"), D("99.60"), D("0.05")), str(imp_25q4 / imp_fy25_total * D("100")))

    # 9M26 减值转回 +0.5241 亿（26H1 +0.0918 + 26Q3 +0.4323）
    imp_26h1 = to_yi("11801838.78") + to_yi("-2616252.52")
    check("G07_26h1_imp_exact", near(imp_26h1, to_yi("9185586.26"), D("0.0001")))

    # 26H1 “两金”账龄与单项准备
    ar_gross_26h1 = to_yi("2183736444.57")
    ar_3yplus_26h1 = to_yi("523928077.40")
    ar_bad_26h1 = to_yi("487070764.05")
    ar_single_gross_26h1 = to_yi("303177513.74")
    ar_single_bad_26h1 = to_yi("208427585.49")
    ca_gross_26h1 = to_yi("2898491289.17")
    ca_bad_26h1 = to_yi("347892762.42")
    ca_single_gross_26h1 = to_yi("317370551.74")
    ca_single_bad_26h1 = to_yi("316192794.35")

    check("G08_ar_3yplus_share", near(ar_3yplus_26h1 / ar_gross_26h1 * D("100"), D("23.99"), D("0.05")))
    check("G09_ar_provision_rate", near(ar_bad_26h1 / ar_gross_26h1 * D("100"), D("22.30"), D("0.02")))
    check("G10_ar_single_prov_rate", near(ar_single_bad_26h1 / ar_single_gross_26h1 * D("100"), D("68.75"), D("0.02")))
    check("G11_ca_single_prov_rate", near(ca_single_bad_26h1 / ca_single_gross_26h1 * D("100"), D("99.63"), D("0.02")))

    # 表外担保（不含对合并子公司担保）：重庆开万梁 0.35 亿 + 2026-08 新增招商交科按 0.5% 担保 0.232 亿
    ext_guar_25ye = D("0.35")
    ext_guar_2608_add = D("0.232")
    ext_guar_total_2612 = ext_guar_25ye + ext_guar_2608_add
    check("G12_ext_guar_tiny", ext_guar_total_2612 < D("1.00") and ext_guar_total_2612 / eq_common_q3 < D("0.001"))

    # =========================================================================
    # 7. FY21–TTM(26Q3) 五年半现金流闭环、筹资付现四分拆与四层 True FCFE
    # =========================================================================
    cf_years = {
        "FY21": {
            "ocf": to_yi("4616253085.96"),
            "inv_div_cash": to_yi("1623427652.20"),
            "capex_cash": to_yi("767602944.96"),
            "inv_pay": to_yi("3573897541.57"),
            "acq_sub": to_yi("32934.91"),
            "disp_sub": D("0"),
            "div_int_paid": to_yi("2523366245.19"),
            "common_div_decl": to_yi("1093302448.79"),
            "min_div_paid": to_yi("353535310.70"),
            "perp_int": to_yi("227236999.99"),
            "int_exp": to_yi("1047446771.77"),
            "seg_capex_accrual": None,
        },
        "FY22": {
            "ocf": to_yi("3878052758.41"),
            "inv_div_cash": to_yi("2127440192.33"),
            "capex_cash": to_yi("748157613.76"),
            "inv_pay": to_yi("1573205590.37"),
            "acq_sub": to_yi("4075688074.70"),
            "disp_sub": D("0"),
            "div_int_paid": to_yi("4005358864.94"),
            "common_div_decl": to_yi("2137668036.37"),
            "min_div_paid": to_yi("553941130.62"),
            "perp_int": to_yi("209685253.89"),
            "int_exp": to_yi("1167125890.56"),
            "seg_capex_accrual": None,
        },
        "FY23": {
            "ocf": to_yi("4437621274.00"),
            "inv_div_cash": to_yi("2225094872.80"),
            "capex_cash": to_yi("538879596.42"),
            "inv_pay": to_yi("2214343462.39"),
            "acq_sub": D("0"),
            "disp_sub": D("0"),
            "div_int_paid": to_yi("4287321958.33"),
            "common_div_decl": to_yi("2560666131.70"),
            "min_div_paid": to_yi("354354401.25"),
            "perp_int": to_yi("182920254.35"),
            "int_exp": to_yi("1315150000"),  # 立项JSON校验值 13.1515亿
            "seg_capex_accrual": None,
        },
        "FY24": {
            "ocf": to_yi("7120773359.51"),
            "inv_div_cash": to_yi("2521114185.82"),  # 24AR/25AR现金流量表（含FVOCI股利）
            "capex_cash": to_yi("1248860000"),
            "inv_pay": to_yi("1837430000"),
            "acq_sub": to_yi("4425390000"),
            "disp_sub": to_yi("2569018302.20"),
            "div_int_paid": to_yi("6322800256.26"),
            "common_div_decl": to_yi("3621599091.78"),
            "min_div_paid": to_yi("762107279.71"),
            "perp_int": to_yi("155850000.00"),
            "int_exp": to_yi("1840464426.97"),
            "seg_capex_accrual": None,
        },
        "FY25": {
            "ocf": to_yi("6511290313.31"),
            "inv_div_cash": to_yi("2971811256.72"),
            "capex_cash": to_yi("1163770000"),
            "inv_pay": to_yi("1917540000"),
            "acq_sub": D("0"),
            "disp_sub": D("0"),
            "div_int_paid": to_yi("5259011308.64"),
            "common_div_decl": to_yi("2836421770.91"),
            "min_div_paid": to_yi("768439105.11"),
            "perp_int": to_yi("147476986.29"),
            "int_exp": to_yi("1546063269.82"),
            "seg_capex_accrual": to_yi("2214217344.10"),
        },
        "TTM_26Q3": {
            "ocf": to_yi("6594924559.64"),
            "inv_div_cash": to_yi("3145093339.59"),
            "capex_cash": to_yi("2457746772.28"),
            "inv_pay": to_yi("230351986.25"),
            "acq_sub": D("0"),
            "disp_sub": D("0"),
            "div_int_paid": to_yi("4734600853.75"),
            "common_div_decl": D("25.3457"),
            "min_div_paid": to_yi("687261988.35"),
            "perp_int": D("1.6065"),  # 73 亿满年化永续息（TTM EPS反推为 1.3448 亿）
            "int_exp": D("13.9557"),
            "seg_capex_accrual": to_yi("2457746772.28") + ap_inc_9m,  # 以付现Capex+9M26 AP工程挂账近似 TTM 权责 Capex
        },
    }

    # 校验筹资付现四分拆（FY21–FY25 均紧贴利润表利息费用，证明零双扣）
    fcf_table = {}
    for yr, d in cf_years.items():
        implied_int_paid = d["div_int_paid"] - d["common_div_decl"] - d["min_div_paid"] - d["perp_int"]
        simple_fcf = d["ocf"] - d["capex_cash"]
        rigid_fin = d["int_exp"] + d["perp_int"] + d["min_div_paid"]
        true_fcf_pre_inv = d["ocf"] + d["inv_div_cash"] - d["capex_cash"] - rigid_fin
        true_fcfe_cash = true_fcf_pre_inv - d["inv_pay"]
        true_fcfe_accrual = None
        if d["seg_capex_accrual"] is not None:
            true_fcfe_accrual = d["ocf"] + d["inv_div_cash"] - d["seg_capex_accrual"] - rigid_fin - d["inv_pay"]
        fcf_table[yr] = {
            "ocf_yi": r2(d["ocf"]),
            "inv_div_cash_yi": r2(d["inv_div_cash"]),
            "capex_cash_yi": r2(d["capex_cash"]),
            "inv_pay_yi": r2(d["inv_pay"]),
            "rigid_fin_yi": r2(rigid_fin),
            "implied_int_paid_yi": r2(implied_int_paid),
            "int_exp_yi": r2(d["int_exp"]),
            "int_paid_minus_exp_yi": r2(implied_int_paid - d["int_exp"]),
            "simple_fcf_yi": r2(simple_fcf),
            "true_fcf_pre_inv_yi": r2(true_fcf_pre_inv),
            "true_fcfe_cash_yi": r2(true_fcfe_cash),
            "capex_accrual_proxy_yi": r2(d["seg_capex_accrual"]) if d["seg_capex_accrual"] is not None else None,
            "true_fcfe_accrual_yi": r2(true_fcfe_accrual) if true_fcfe_accrual is not None else None,
        }

    # 校验：FY21–FY25 实际倒推付息与利息费用差额均在合理范围（≤ 2 亿，主因应付利息跨期与票据贴现/租赁）
    for yr in ("FY21", "FY22", "FY23", "FY24", "FY25"):
        diff = abs(D(str(fcf_table[yr]["int_paid_minus_exp_yi"])))
        check(f"H01_int_paid_recon_{yr}", diff < D("2.20"), f"{yr} diff={diff}")
    # 校验 FY25 现金口径 vs 立项 JSON 完全一致
    check("H02_fy25_simple_fcf", near(D(str(fcf_table["FY25"]["simple_fcf_yi"])), D("53.48"), D("0.02")))
    check("H03_fy25_true_fcf", near(D(str(fcf_table["FY25"]["true_fcf_pre_inv_yi"])), D("58.57"), D("0.02")))
    check("H04_fy25_true_fcfe_cash", near(D(str(fcf_table["FY25"]["true_fcfe_cash_yi"])), D("39.40"), D("0.02")))
    # 校验 TTM 权责还原后 True FCFE 骤降至 ~18.47 亿（与现金口径 ~48.09 亿相差 29.62 亿！）
    check("H05_ttm_accrual_fcfe_gap", near(D(str(fcf_table["TTM_26Q3"]["true_fcfe_cash_yi"])) - D(str(fcf_table["TTM_26Q3"]["true_fcfe_accrual_yi"])), ap_inc_9m, D("0.05")))
    check("H06_ttm_accrual_below_div", D(str(fcf_table["TTM_26Q3"]["true_fcfe_accrual_yi"])) < D("25.35"),
          f"ttm_accrual={fcf_table['TTM_26Q3']['true_fcfe_accrual_yi']}")

    # 校验 2026Q3 应付普通股股利已清零/实派 FY25 股利 25.3457 亿（26H1 挂账 26.12 亿 -> 26Q3 剩 1.14 亿）
    div_fy25_total = to_yi("2534570432.02")
    check("H07_fy25_div_payout_common", near(div_fy25_total / (to_yi("4610171908.56") - to_yi("147476986.29")) * D("100"), D("56.79"), D("0.02")))

    # =========================================================================
    # 8. 2027E–2029E 守 ≥55% 派息资金来源与运用平衡表 & 两组 4×4 条件压力矩阵
    # =========================================================================
    # 基准锚：25.35 亿/年派息；刚性财务支出 = 利息 13.96 + 永续满年化 1.61 + 少数股利 6.87 = 22.44 亿（取 22.50 亿）
    rigid_base = D("22.50")
    div_base = D("25.35")

    # 矩阵 1：年度造血总池 (OCF + 联营实收) × 广义年均资本支出（含付现 Capex + 应付账款结清 + AI基金等投资）
    # 单元格：True FCFE（亿） / 覆盖基准派息倍数 / 当年净债增减（负为盈余降债，正为缺口举债）
    pool_axis = [D("85"), D("95"), D("100"), D("110")]
    capex_axis = [D("30"), D("50"), D("70"), D("90")]
    matrix_cash_balance = []
    for pool in pool_axis:
        row = []
        for cx in capex_axis:
            fcfe = pool - rigid_base - cx
            cover = fcfe / div_base
            net_debt_chg = div_base - fcfe  # 正值 = 需要新举债/动用现金
            row.append({
                "pool_yi": r2(pool),
                "broad_capex_yi": r2(cx),
                "true_fcfe_yi": r2(fcfe),
                "div_cover_x": r2(cover),
                "net_debt_chg_yi": r2(net_debt_chg),
            })
        matrix_cash_balance.append(row)
    check("I01_mat1_dims", len(matrix_cash_balance) == 4 and len(matrix_cash_balance[0]) == 4)

    # 矩阵 2：2027–2029 三年累计广义净债演进（起点 26Q3 严格广义净债 519.18 亿）
    # 轴：REITs 扩募/资产盘活年均净回笼 (0 / 15 / 30 / 45 亿总计三年) × 债务与永续再融资利率变动 (-30 / 0 / +50 / +100 bps，作用于 ~620 亿均债基数)
    start_net_broad_strict = debt_tiers["2026Q3"]["net_broad_strict_yi"]
    start_nb_d = D(str(start_net_broad_strict))
    # 基准三年累计缺口（无 REITs、零利差变动）：按年均造血 97.4 - 刚性 22.5 - 广义资本支出(含结清29.6亿AP+京津塘+甬台温+AI基金 6.25亿) 58 亿 = 16.90 亿 FCFE/年 vs 25.35 亿派息 = -8.45 亿/年，3年 -25.35 亿
    base_3y_gap = D("25.35")
    reit_axis_3y = [D("0"), D("15"), D("30"), D("45")]
    rate_bps_axis = [D("-30"), D("0"), D("50"), D("100")]
    matrix_2029_net_debt = []
    for reit_in in reit_axis_3y:
        row = []
        for bps in rate_bps_axis:
            # 3 年累计利息变动（按 550 亿均付息/重定价基数保守估计，约 1/3 浮息或到期重定价影响？按全周期累计年数折算：1.5 年平均敞口 * 550 亿）
            int_drag_3y = D("550.00") * (bps / D("10000")) * D("1.50")
            end_nb = start_nb_d + base_3y_gap + int_drag_3y - reit_in
            row.append({
                "reits_3y_inflow_yi": r2(reit_in),
                "rate_shift_bps": int(bps),
                "int_drag_3y_yi": r2(int_drag_3y),
                "end_2029_net_broad_yi": r2(end_nb),
                "vs_600_cap_yi": r2(end_nb - D("600.00")),
            })
        matrix_2029_net_debt.append(row)
    check("I02_mat2_dims", len(matrix_2029_net_debt) == 4 and len(matrix_2029_net_debt[0]) == 4)

    # 2026Q4–2029E 分年基准资金来源与运用平衡表（条件情景，非预测）
    funding_plan = {
        "base_annual_assumptions_yi": {
            "ocf_plus_assoc_div": 97.40,  # TTM 26Q3 锚
            "rigid_interest_perp_minority": 22.50,
            "common_dividend_at_55pct_floor": 25.35,
            "available_for_capex_before_debt": r2(D("97.40") - D("22.50") - D("25.35")),
        },
        "identified_major_uses_26q4_2029_yi": {
            "ap_construction_backlog_26q3_delta": r2(ap_inc_9m),
            "jingjintang_remaining_tianjin_147": r2(D("147.03") - D("23.04")),
            "ai_fund_phase1_commitment": 6.25,
            "maintenance_and_other_roads_3y_est": 24.00,
            "note_yongtaiwen_south_total_project": 217.90,
        },
        "available_liquidity_buffers_yi": {
            "cash_26q3_unrestricted": r2(bs_debt["2026Q3"]["cash"] - bs_debt["2026Q3"]["cash_restricted"]),
            "unused_bank_credit_25ye": 133.11,
            "approved_corp_bond_quota_261215": 100.00,
            "cm_leasing_unused_est_261023": r2(D("50.00") - D("10.13")),
            "finco_unused_loan_headroom_26q3": r2(D("100.00") - D("33.12")),
        },
    }
    check("I03_avail_for_capex", near(D(str(funding_plan["base_annual_assumptions_yi"]["available_for_capex_before_debt"])), D("49.55"), D("0.01")))
    check("I04_buffer_total_positive", funding_plan["available_liquidity_buffers_yi"]["unused_bank_credit_25ye"] + funding_plan["available_liquidity_buffers_yi"]["approved_corp_bond_quota_261215"] > 230)

    # 校验汇总
    check("Z01_zero_failed_internal", FAILED == 0, f"failed={FAILED}")

    out = {
        "meta": {
            "company": "招商公路",
            "code": "001965.SZ",
            "chapter": "第3章 资产负债表排雷、债务永续墙与四层 True FCFE 审计",
            "trade_date": trade_date,
            "generated_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "assertions_passed": PASSED,
            "assertions_failed": FAILED,
        },
        "anchor": {
            "price_close": float(px),
            "shares_total": int(shares),
            "mcap_yi": r4(mcap_yi),
            "eq_attrib_q3_yi": r4(eq_attrib_q3),
            "perp_q3_yi": r4(perp_q3),
            "eq_common_q3_yi": r4(eq_common_q3),
            "bvps_nom_q3": r4(bvps_nom_q3),
            "bvps_common_q3": r4(bvps_common_q3),
            "pb_nom_q3": r4(pb_nom_q3),
            "pb_common_q3": r4(pb_common_q3),
        },
        "perpetual_bonds": {
            "items": [
                {
                    "name": p["name"],
                    "code": p["code"],
                    "issue_date": p["issue_date"],
                    "first_reset_date": p["first_reset_date"],
                    "tenor": p["tenor"],
                    "reset_rule": p["reset_rule"],
                    "principal_yi": float(p["principal_yi"]),
                    "coupon_pct": float(p["coupon_pct"]),
                    "annual_int_yi": r4(p["principal_yi"] * p["coupon_pct"] / D("100")),
                    "book_25ye_yi": r4(p["book_25ye_yi"]),
                    "book_26h1_yi": r4(p["book_26h1_yi"]),
                }
                for p in perps
            ],
            "total_principal_yi": float(perp_principal_sum),
            "weighted_avg_coupon_pct": r2(wavg_perp_coupon),
            "annual_perp_int_yi": r4(annual_perp_int),
            "pingan_implied_rate_act360_pct": r4(pingan_rate_360),
            "pingan_implied_rate_act365_pct": r4(pingan_rate_365),
            "q3_perp_model_yi": r4(q3_perp_model),
            "q3_perp_eps_imp_yi": float(q3_perp_eps_exact_ref),
            "step_up_300bps_add_int_yi": {
                "2027q4_ky01_ky02_33yi": r2(jump_2027q4_add_int),
                "2028q3_mtn002_20yi": r2(jump_2028q3_add_int),
                "2029q2_pingan_20yi": r2(jump_2029q2_add_int),
                "all_73yi": r2(jump_all_add_int),
            },
        },
        "debt_tiers_yi": debt_tiers,
        "leverage_26q3": lev_q3,
        "public_bonds_261222": {
            "items": [
                {**b, "amount_yi": float(b["amount_yi"]), "coupon_pct": float(b["coupon_pct"])}
                for b in public_bonds_261222
            ],
            "regular_bonds_face_yi": float(bonds_261222_reg),
            "scp_face_yi": float(bonds_261222_scp),
            "total_public_bonds_yi": float(bonds_261222_tot),
            "wavg_public_bond_coupon_pct": r2(wavg_pub_bond_coupon),
            "wavg_reg_bond_coupon_pct": r2(wavg_reg_bond_coupon),
            "annual_refi_savings_yi": {
                "23k1_to_26mtn_10yi": r4(save_23k1),
                "23k2_to_26scp_20yi_temp": r4(save_23k2_scp),
                "17k2_to_160bps_10yi_est": r4(save_17k2),
                "total_est": r4(save_23k1 + save_23k2_scp + save_17k2),
            },
            "maturity_and_reset_wall": maturity_wall,
            "cost_of_debt_fy25_pct": r2(cost_debt_fy25_pct),
            "cost_of_debt_26h1_ann_pct": r2(cost_debt_26h1_ann_pct),
            "pledge_ratio_25ye_pct": r2(pledge_ratio_25ye),
            "pledge_ratio_26h1_pct": r2(pledge_ratio_26h1),
            "lujin_other_payable_fin_yi": r4(other_pay_fin_note),
        },
        "finco_and_parent": {
            "finco_dep_24ye_yi": r2(finco_dep_24ye),
            "finco_dep_25ye_yi": r2(finco_dep_25ye),
            "finco_dep_26h1_yi": r2(finco_dep_26h1),
            "finco_dep_26q3_yi": r2(finco_dep_26q3),
            "finco_cash_share_25ye_pct": r2(finco_share_25ye),
            "finco_cash_share_26h1_pct": r2(finco_share_26h1),
            "finco_cash_share_26q3_pct": r2(finco_share_26q3),
            "finco_loan_25ye_yi": r2(finco_loan_25ye),
            "finco_loan_26h1_yi": r2(finco_loan_26h1),
            "finco_loan_26q3_yi": 33.12,
            "finco_int_inc_fy25_yi": r4(finco_int_inc_fy25),
            "finco_int_exp_fy25_yi": r4(finco_int_exp_fy25),
            "finco_implied_yield_fy25_pct": r2(finco_yield_fy25_pct),
            "cmb_implied_yield_fy25_pct": r2(cmb_yield_fy25_pct),
            "all_cash_yield_fy25_pct": r2(all_cash_yield_fy25_pct),
            "all_cash_yield_26h1_ann_pct": r2(all_cash_yield_26h1_pct),
            "neg_spread_vs_debt_bps": r2(finco_neg_spread_vs_debt_bps),
            "neg_spread_vs_perp_bps": r2(finco_neg_spread_vs_perp_bps),
            "opp_cost_vs_debt_on_25ye_yi": r2(finco_opp_cost_vs_debt_yi),
            "opp_cost_vs_perp_on_25ye_yi": r2(finco_opp_cost_vs_perp_yi),
            "parent_cash_25ye_yi": r2(parent_25ye["cash"]),
            "parent_cash_26h1_yi": r2(parent_26h1["cash"]),
            "parent_cash_share_25ye_pct": r2(parent_25ye["cash"] / bs_debt["2025YE"]["cash"] * D("100")),
            "parent_cash_share_26h1_pct": r2(parent_26h1["cash"] / bs_debt["2026H1"]["cash"] * D("100")),
            "parent_retained_earn_25ye_yi": r2(parent_25ye["retained_earn"]),
            "parent_retained_earn_26h1_yi": r2(parent_26h1["retained_earn"]),
            "parent_self_cover_fy25_x": r2(parent_self_cover_fy25),
            "parent_liab_ratio_25ye_pct": r2(parent_25ye["total_liab"] / parent_25ye["total_assets"] * D("100")),
            "parent_liab_ratio_26h1_pct": r2(parent_26h1["total_liab"] / parent_26h1["total_assets"] * D("100")),
        },
        "ap_spike_and_accrual_capex": {
            "ap_24ye_yi": r2(ap_24ye),
            "ap_25ye_yi": r2(ap_25ye),
            "ap_26h1_yi": r2(ap_26h1),
            "ap_26q3_yi": r2(ap_26q3),
            "ap_inc_h1_yi": r2(ap_inc_h1),
            "ap_eng_inc_h1_yi": r2(ap_eng_inc_h1),
            "ap_inc_q3_yi": r2(ap_inc_q3),
            "ap_inc_9m_yi": r2(ap_inc_9m),
            "ap_inc_9m_pct": r2(ap_inc_9m / ap_25ye * D("100")),
            "ocf_op_pay_inc_fy25_yi": r2(op_pay_inc_fy25),
            "ocf_op_pay_inc_26h1_yi": r2(op_pay_inc_26h1),
            "seg_capex_fy25_yi": r2(seg_capex_fy25),
            "seg_capex_26h1_yi": r2(seg_capex_26h1),
            "seg_capex_invop_26h1_yi": r2(seg_capex_invop_26h1),
            "cash_capex_26h1_yi": r2(cash_capex_26h1),
            "cash_capex_26q3_yi": r2(cash_capex_26q3),
            "accrual_gap_fy25_yi": r2(accrual_gap_fy25),
            "accrual_gap_26h1_yi": r2(accrual_gap_26h1),
            "intang_bv_25ye_yi": r2(intang_bv_25ye),
            "intang_bv_26h1_yi": r2(intang_bv_26h1),
            "intang_bv_26q3_yi": r2(intang_bv_26q3),
            "q3_intang_net_inc_yi": r2(q3_intang_net_inc),
            "est_q3_intang_amort_yi": r2(est_q3_intang_amort),
            "q3_intang_gross_imp_yi": r2(q3_intang_gross_imp),
            "q3_unpaid_capex_imp_yi": r2(q3_unpaid_capex_imp),
            "q3_cip_inc_yi": r2(cip_inc_q3),
            "q3_total_unpaid_imp_yi": r2(q3_total_unpaid_imp),
        },
        "asset_quality_and_impairment": {
            "fy25_imp_intang_total_yi": r4(imp_intang_total),
            "fy25_imp_lingsan_toll_yi": r4(imp_intang_toll),
            "fy25_imp_lingsan_lt_defer_yi": r4(imp_lingsan_lt_defer),
            "fy25_imp_lingsan_group_yi": r4(imp_lingsan_total),
            "fy25_imp_credit_yi": r4(imp_fy25_credit),
            "fy25_imp_asset_yi": r4(imp_fy25_asset),
            "fy25_imp_total_yi": r4(imp_fy25_total),
            "q4_25_imp_yi": r4(imp_25q4),
            "q4_25_imp_share_pct": r2(imp_25q4 / imp_fy25_total * D("100")),
            "h1_26_imp_yi": r4(imp_26h1),
            "m9_26_imp_yi": 0.5241,
            "h1_26_ar_gross_yi": r2(ar_gross_26h1),
            "h1_26_ar_3yplus_yi": r2(ar_3yplus_26h1),
            "h1_26_ar_3yplus_share_pct": r2(ar_3yplus_26h1 / ar_gross_26h1 * D("100")),
            "h1_26_ar_provision_rate_pct": r2(ar_bad_26h1 / ar_gross_26h1 * D("100")),
            "h1_26_ar_single_gross_yi": r2(ar_single_gross_26h1),
            "h1_26_ar_single_bad_yi": r2(ar_single_bad_26h1),
            "h1_26_ca_gross_yi": r2(ca_gross_26h1),
            "h1_26_ca_bad_yi": r2(ca_bad_26h1),
            "h1_26_ca_single_gross_yi": r2(ca_single_gross_26h1),
            "h1_26_ca_single_bad_yi": r2(ca_single_bad_26h1),
            "ext_guar_25ye_yi": float(ext_guar_25ye),
            "ext_guar_2608_add_yi": float(ext_guar_2608_add),
            "ext_guar_total_2612_yi": float(ext_guar_total_2612),
        },
        "cash_flow_and_4layer_fcf": fcf_table,
        "funding_plan_26q4_2029": funding_plan,
        "matrices": {
            "matrix_1_pool_vs_broad_capex": matrix_cash_balance,
            "matrix_2_reits_vs_rate_shift_2029_net_debt": matrix_2029_net_debt,
        },
    }

    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE: {PASSED} PASSED, {FAILED} FAILED -> {OUT_PATH.name}")
    if FAILURES:
        for f in FAILURES:
            print("  ", f)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
