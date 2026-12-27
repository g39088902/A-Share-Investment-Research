#!/usr/bin/env python3
"""
山东黄金（600547.SH / 01787.HK）第三章：资产负债表穿透与现金流闭环 28 位精度 Decimal 复算脚本

严格基于：
1. `山东黄金/原始资料/` 已归档官方 PDF 原件（24AR、25AR、26H1、26Q3、山金国际26Q3、财务公司风险持续评估报告、西岭交易公告、回报规划、H股业绩公告等）；
2. 2026年11-12月上交所可续期债券公开披露（26鲁金Y1/Y2/Y3/Y4、鲁金KY01/KY02）；
3. 立项、第一章与第二章已核 JSON 台账（零漂移交叉断言）。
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
OUT_JSON = BASE_DIR / "山东黄金_第三章资产负债表穿透与现金流闭环复算_20261227.json"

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
    checks_log.append(
        {
            "name": name,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
            "status": "PASS" if ok else "FAIL",
        }
    )
    if not ok:
        print(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff}")


def q(val: Decimal, places: int = 2) -> float:
    fmt = "1" if places == 0 else "0." + "0" * places
    return float(val.quantize(D(fmt), rounding=ROUND_HALF_UP))


def q_str(val: Decimal, places: int = 2) -> str:
    fmt = "1" if places == 0 else "0." + "0" * places
    return str(val.quantize(D(fmt), rounding=ROUND_HALF_UP))


def main() -> None:
    # 读取前置 JSON 台账做零漂移交叉校验
    setup_json = json.loads((BASE_DIR / "山东黄金_立项复算_20261227.json").read_text(encoding="utf-8"))
    ch1_json = json.loads((BASE_DIR / "山东黄金_第一章产能底座西岭整合与26Q3坍塌复算_20261227.json").read_text(encoding="utf-8"))
    ch2_json = json.loads((BASE_DIR / "山东黄金_第二章成本曲线金价传导与同业横比复算_20261227.json").read_text(encoding="utf-8"))

    # =========================================================================
    # 模块 1：四期双轨杠杆率、永续债台账、Q4重定价墙与普通公司债
    # =========================================================================
    bs_raw = {
        "24YE": {
            "assets": D("160659954188.36") / YI,
            "liab": D("102089931926.77") / YI,
            "cash": D("11077274906.35") / YI,
            "cce": D("9931630518.82") / YI,
            "st_debt": D("26269496757.73") / YI,
            "due_1y": D("6898133097.49") / YI,
            "lt_debt": D("26609694266.16") / YI,
            "bonds": D("4000000000.00") / YI,
            "lease": D("124369283.43") / YI,
            "np_notes": D("2867623523.83") / YI,
            "eq_attr": D("37797504973.11") / YI,
            "perp": D("12941337821.92") / YI,
            "mi_eq": D("20772517288.48") / YI,
            "goodwill": D("13033245227.92") / YI,
        },
        "25YE": {
            "assets": D("170374158329.33") / YI,
            "liab": D("105994525016.95") / YI,
            "cash": D("17491068240.14") / YI,
            "cce": D("15993931178.20") / YI,
            "st_debt": D("28855131220.78") / YI,
            "due_1y": D("11034124071.95") / YI,
            "lt_debt": D("21555573934.00") / YI,
            "bonds": D("4000000000.00") / YI,
            "lease": D("118143515.55") / YI,
            "np_notes": D("6096277395.81") / YI,
            "eq_attr": D("44899269631.44") / YI,
            "perp": D("13943166984.76") / YI,
            "mi_eq": D("19480363680.94") / YI,
            "goodwill": D("12670694343.37") / YI,
        },
        "26H1": {
            "assets": D("177553651820.08") / YI,
            "liab": D("109898406928.67") / YI,
            "cash": D("17326046476.04") / YI,
            "cce": D("14638864853.53") / YI,
            "st_debt": D("30141415972.99") / YI,
            "due_1y": D("9732298444.87") / YI,
            "lt_debt": D("23245624042.20") / YI,
            "bonds": D("4000000000.00") / YI,
            "lease": D("148472718.56") / YI,
            "np_notes": D("6439358394.45") / YI,
            "eq_attr": D("47137192506.79") / YI,
            "perp": D("14005459623.27") / YI,
            "mi_eq": D("20518052384.62") / YI,
            "goodwill": D("12637147330.97") / YI,
        },
        "26Q3": {
            "assets": D("179493170859.18") / YI,
            "liab": D("112318592757.39") / YI,
            "cash": D("14363891773.21") / YI,
            "cce": D("11919493823.43") / YI,
            "st_debt": D("31452303662.11") / YI,
            "due_1y": D("7237037829.06") / YI,
            "lt_debt": D("26632359980.41") / YI,
            "bonds": D("4000000000.00") / YI,
            "lease": D("138459372.49") / YI,
            "np_notes": D("5289903647.50") / YI,  # 26Q3 p.7 应付票据 5,289,903,647.50
            "eq_attr": D("46090612229.75") / YI,
            "perp": D("14037773047.93") / YI,
            "mi_eq": D("21083965872.04") / YI,
            "goodwill": D("12625477466.17") / YI,
        },
    }

    lev_out = {}
    for pd_name, b in bs_raw.items():
        ib_ex_perp = b["st_debt"] + b["due_1y"] + b["lt_debt"] + b["bonds"] + b["lease"]
        ib_inc_perp = ib_ex_perp + b["perp"]
        ib_broad = ib_inc_perp + b["np_notes"]
        net_ex_perp = ib_ex_perp - b["cash"]
        net_inc_perp = ib_inc_perp - b["cash"]
        lev_rep = b["liab"] / b["assets"] * D("100")
        lev_true = (b["liab"] + b["perp"]) / b["assets"] * D("100")
        lev_diff = lev_true - lev_rep
        eq_ord = b["eq_attr"] - b["perp"]
        st_tot = b["st_debt"] + b["due_1y"]
        st_share_ib_ex = st_tot / ib_ex_perp * D("100")
        lev_out[pd_name] = {
            "assets_yi": q(b["assets"]),
            "liab_yi": q(b["liab"]),
            "perp_yi": q(b["perp"]),
            "lev_reported_pct": q(lev_rep),
            "lev_true_pct": q(lev_true),
            "perp_mask_pct": q(lev_diff),
            "ib_ex_perp_yi": q(ib_ex_perp),
            "ib_inc_perp_yi": q(ib_inc_perp),
            "ib_broad_incl_notes_yi": q(ib_broad),
            "net_debt_ex_perp_yi": q(net_ex_perp),
            "net_debt_inc_perp_yi": q(net_inc_perp),
            "eq_ord_yi": q(eq_ord),
            "st_tot_yi": q(st_tot),
            "st_share_ib_ex_pct": q(st_share_ib_ex),
            "cash_st_cce_x": q(b["cce"] / st_tot),
            "cash_st_cash_x": q(b["cash"] / st_tot),
        }

    check("26Q3表观资产负债率(%)", D(str(lev_out["26Q3"]["lev_reported_pct"])), D("62.58"), D("0.01"))
    check("26Q3穿透永续债真资产负债率(%)", D(str(lev_out["26Q3"]["lev_true_pct"])), D("70.40"), D("0.01"))
    check("26Q3永续债压降表观负债率(pct)", D(str(lev_out["26Q3"]["perp_mask_pct"])), D("7.82"), D("0.01"))
    check("26Q3短债占不含永续金融有息债(%)", D(str(lev_out["26Q3"]["st_share_ib_ex_pct"])), D("55.70"), D("0.01"))
    check("26Q3广义含应付票据及永续有息负债(亿)", D(str(lev_out["26Q3"]["ib_broad_incl_notes_yi"])), D("887.88"), D("0.02"))

    # 26H1 存续7笔永续工具逐笔核验 (26H1 p.164-165)
    perp_tranches = [
        {"name": "平安-山东黄金基础设施债权投资计划-第一期", "face_yi": D("22.50"), "rate_pct": D("4.75"), "start": "2021-12-23", "term": "5+N", "reprice": "2026-12-23", "book_26h1_yi": None},
        {"name": "平安-山东黄金基础设施债权投资计划-第二期", "face_yi": D("6.70"), "rate_pct": D("4.35"), "start": "2022-11-08", "term": "5+N", "reprice": "2027-11-08", "book_26h1_yi": None},
        {"name": "鲁金KY01 (240265.SH)", "face_yi": D("20.00"), "rate_pct": D("3.19"), "start": "2023-11-17", "term": "3+N", "reprice": "2026-11-17", "book_26h1_yi": D("20.3850356170")},
        {"name": "鲁金KY02 (240334.SH)", "face_yi": D("20.00"), "rate_pct": D("3.22"), "start": "2023-11-27", "term": "3+N", "reprice": "2026-11-27", "book_26h1_yi": D("20.3711068489")},
        {"name": "中信信托·国丰88号永续投资集合资金信托计划", "face_yi": D("30.00"), "rate_pct": D("3.23"), "start": "2024-12-12", "term": "3+N", "reprice": "2027-12-12", "book_26h1_yi": D("30.0257736302")},
        {"name": "重庆信托·山东黄金永续集合资金信托计划(1期)", "face_yi": D("25.00"), "rate_pct": D("3.28"), "start": "2025-06-25", "term": "7+N", "reprice": "2032-06-25", "book_26h1_yi": D("25.0218105022")},
        {"name": "重庆信托·山东黄金永续集合资金信托计划(2期)", "face_yi": D("15.00"), "rate_pct": D("3.28"), "start": "2025-08-08", "term": "7+N", "reprice": "2032-08-08", "book_26h1_yi": D("15.0130863015")},
    ]
    perp_face_sum = sum(t["face_yi"] for t in perp_tranches)
    perp_ann_coupon = sum(t["face_yi"] * t["rate_pct"] / D("100") for t in perp_tranches)
    perp_wavg_rate = perp_ann_coupon / perp_face_sum * D("100")
    check("26H1永续工具面值合计(亿)", perp_face_sum, D("139.20"), D("0"))
    check("26H1永续工具年化票息(亿)", perp_ann_coupon, D("4.92"), D("0.01"))
    check("26H1永续工具面值加权平均利率(%)", perp_wavg_rate, D("3.54"), D("0.01"))
    check("26H1账面价值含应计未付息(亿)", bs_raw["26H1"]["perp"] - perp_face_sum, D("0.85"), D("0.01"))

    # 2026Q4 36天集中重定价墙 (鲁金KY01 + 鲁金KY02 + 平安一期)
    q4_reprice_face = D("20.00") + D("20.00") + D("22.50")
    q4_reprice_share = q4_reprice_face / perp_face_sum * D("100")
    q4_old_coupon = D("20.00") * D("0.0319") + D("20.00") * D("0.0322") + D("22.50") * D("0.0475")
    q4_old_wavg_rate = q4_old_coupon / q4_reprice_face * D("100")
    check("2026Q4重定价永续债规模(亿)", q4_reprice_face, D("62.50"), D("0"))
    check("2026Q4重定价永续占面值比(%)", q4_reprice_share, D("44.90"), D("0.01"))
    check("2026Q4重定价旧永续加权票面(%)", q4_old_wavg_rate, D("3.76"), D("0.01"))
    check("2026Q4重定价旧永续年化票息(亿)", q4_old_coupon, D("2.35"), D("0.01"))

    # 置换测算：若 62.50亿旧永续以 1.90% 均价新可续期债置换 (参照 26鲁金Y1 1.85% / Y2 2.05% / Y3 1.80% / Y4 1.90%)
    # 已明确规模的新发：26鲁金Y1(10亿@1.85%? 或第一期总<=20亿)+26鲁金Y3(15亿@1.80%)+26鲁金Y4(5亿@1.90%)
    refi_new_rate = D("1.90")
    q4_new_coupon = q4_reprice_face * refi_new_rate / D("100")
    q4_coupon_save = q4_old_coupon - q4_new_coupon
    post_refi_coupon = perp_ann_coupon - q4_coupon_save
    post_refi_wavg_rate = post_refi_coupon / perp_face_sum * D("100")
    check("Q4集中置换为1.90%年节省票息(亿)", q4_coupon_save, D("1.16"), D("0.01"))
    check("Q4集中置换后整体永续加权利率(%)", post_refi_wavg_rate, D("2.70"), D("0.01"))

    # 普通公司债台账 (26H1 p.160)
    ord_bonds = [
        {"name": "24鲁金K1 (240785.SH)", "face_yi": D("20.00"), "rate_pct": D("2.80"), "maturity": "2029-03-27"},
        {"name": "24鲁金K3 (241624.SH)", "face_yi": D("10.00"), "rate_pct": D("2.12"), "maturity": "2027-09-12"},
        {"name": "24鲁金K4 (241625.SH)", "face_yi": D("10.00"), "rate_pct": D("2.50"), "maturity": "2034-09-12"},
    ]
    ord_bonds_sum = sum(b["face_yi"] for b in ord_bonds)
    ord_bonds_coupon = sum(b["face_yi"] * b["rate_pct"] / D("100") for b in ord_bonds)
    ord_bonds_wavg = ord_bonds_coupon / ord_bonds_sum * D("100")
    check("普通公司债合计(亿)", ord_bonds_sum, D("40.00"), D("0"))
    check("普通公司债加权票面(%)", ord_bonds_wavg, D("2.56"), D("0.01"))

    # =========================================================================
    # 模块 2：现金分层、剔除山金国际真净债、母公司单体错配与财务公司净输出
    # =========================================================================
    # 26H1 货币资金精细拆解 (26H1 p.112, 151, 180)
    cash_26h1_vault = D("488096.09") / YI
    cash_26h1_bank = D("6961073891.62") / YI
    cash_26h1_finco = D("3789746691.49") / YI
    cash_26h1_other_tot = D("6574737796.84") / YI
    cash_26h1_other_free = D("3887560874.33") / YI
    cash_26h1_restricted = D("2687181622.51") / YI
    check("26H1货币资金四项加总闭合(亿)", cash_26h1_vault + cash_26h1_bank + cash_26h1_finco + cash_26h1_other_tot, bs_raw["26H1"]["cash"], D("0.0001"))
    check("26H1银行存款+财务公司存款=可随时支付银行存款(亿)", cash_26h1_bank + cash_26h1_finco, D("10750815883.11") / YI, D("0.0001"))
    check("26H1其他货币资金=自由+受限(亿)", cash_26h1_other_free + cash_26h1_restricted, cash_26h1_other_tot, D("0.0001"))
    check("26H1境外存放资金(亿)", D("3179207848.85") / YI, D("31.79"), D("0.01"))

    # 26Q3 剔除山金国际 (000975.SZ 26Q3 p.8-9) 穿透核心盘偿债
    sj_26q3_cash = D("4666885194.16") / YI
    sj_26q3_oca = D("3754115151.28") / YI
    sj_26q3_cce = D("2873108925.09") / YI
    sj_26q3_st_debt = D("0") / YI
    sj_26q3_due1y = D("199863163.37") / YI
    sj_26q3_lt_debt = D("2072721194.44") / YI
    sj_26q3_lease = D("10294272.81") / YI
    sj_26q3_ib_debt = sj_26q3_st_debt + sj_26q3_due1y + sj_26q3_lt_debt + sj_26q3_lease
    sj_26q3_net_cash = sj_26q3_cash - sj_26q3_ib_debt
    check("山金国际26Q3有息负债(亿)", sj_26q3_ib_debt, D("22.83"), D("0.01"))
    check("山金国际26Q3净现金(亿)", sj_26q3_net_cash, D("23.84"), D("0.01"))

    core_26q3_cash = bs_raw["26Q3"]["cash"] - sj_26q3_cash
    core_26q3_cce = bs_raw["26Q3"]["cce"] - sj_26q3_cce
    # 合并 26Q3 受限资金 = cash - cce = 24.4440亿；山金 26Q3 受限 = 46.6689 - 28.7311 = 17.9378亿
    cons_26q3_restricted = bs_raw["26Q3"]["cash"] - bs_raw["26Q3"]["cce"]
    sj_26q3_restricted = sj_26q3_cash - sj_26q3_cce
    core_26q3_restricted = cons_26q3_restricted - sj_26q3_restricted
    core_26q3_st_tot = (bs_raw["26Q3"]["st_debt"] + bs_raw["26Q3"]["due_1y"]) - (sj_26q3_st_debt + sj_26q3_due1y)
    core_26q3_ib_inc_perp = (D(str(lev_out["26Q3"]["ib_inc_perp_yi"])) if False else (bs_raw["26Q3"]["st_debt"] + bs_raw["26Q3"]["due_1y"] + bs_raw["26Q3"]["lt_debt"] + bs_raw["26Q3"]["bonds"] + bs_raw["26Q3"]["lease"] + bs_raw["26Q3"]["perp"])) - sj_26q3_ib_debt
    core_26q3_net_debt_inc_perp = core_26q3_ib_inc_perp - core_26q3_cash

    check("山金国际货币资金占合并26Q3(%)", sj_26q3_cash / bs_raw["26Q3"]["cash"] * D("100"), D("32.49"), D("0.01"))
    check("山金国际其他流动资产占合并26Q3(%)", sj_26q3_oca / D("5219061771.82") * YI * D("100"), D("71.93"), D("0.01"))
    check("核心盘(剔除山金)26Q3货币资金(亿)", core_26q3_cash, D("96.97"), D("0.01"))
    check("核心盘(剔除山金)26Q3可用CCE(亿)", core_26q3_cce, D("90.46"), D("0.01"))
    check("核心盘(剔除山金)26Q3受限资金(亿)", core_26q3_restricted, D("6.51"), D("0.01"))
    check("核心盘(剔除山金)26Q3短债(亿)", core_26q3_st_tot, D("384.89"), D("0.01"))
    check("核心盘短债占合并短债(%)", core_26q3_st_tot / (bs_raw["26Q3"]["st_debt"] + bs_raw["26Q3"]["due_1y"]) * D("100"), D("99.48"), D("0.01"))
    check("核心盘26Q3现金/短债比(x)", core_26q3_cash / core_26q3_st_tot, D("0.252"), D("0.001"))
    check("核心盘26Q3可用CCE/短债比(x)", core_26q3_cce / core_26q3_st_tot, D("0.235"), D("0.001"))
    check("核心盘26Q3穿透含永续净负债(亿)", core_26q3_net_debt_inc_perp, D("715.18"), D("0.02"))

    # 母公司单体错配 (26H1 p.65, 70-72, 78-79 & 25AR p.124-125, 130-131)
    p_cash_25 = D("790966997.66") / YI
    p_cash_26h1 = D("1199972527.01") / YI
    p_cce_26h1 = D("1130067287.37") / YI
    p_or_26h1 = D("34586572435.50") / YI
    p_st_26h1 = D("18560382666.33") / YI
    p_due1y_26h1 = D("13519684404.22") / YI
    p_lt_26h1 = D("15124440000.00") / YI
    p_bonds_26h1 = D("4000000000.00") / YI
    p_lease_26h1 = D("7180520.41") / YI
    p_st_tot_26h1 = p_st_26h1 + p_due1y_26h1
    p_ib_ex_perp_26h1 = p_st_tot_26h1 + p_lt_26h1 + p_bonds_26h1 + p_lease_26h1
    p_ib_inc_perp_26h1 = p_ib_ex_perp_26h1 + bs_raw["26H1"]["perp"]
    p_ocf_26h1 = D("851074329.13") / YI
    p_div_in_26h1 = D("399847758.66") / YI
    p_div_int_out_26h1 = D("695926319.67") / YI

    check("26H1母公司短债(含应付一年内到期,亿)", p_st_tot_26h1, D("320.80"), D("0.01"))
    check("26H1母公司表内有息债不含永续(亿)", p_ib_ex_perp_26h1, D("512.12"), D("0.01"))  # 注: 26H1 p.65口头汇总510.85亿未含部分应计利息/租赁
    check("26H1母公司含永续全部有息负担(亿)", p_ib_inc_perp_26h1, D("652.17"), D("0.01"))
    check("26H1母公司现金占合并现金(%)", p_cash_26h1 / bs_raw["26H1"]["cash"] * D("100"), D("6.93"), D("0.01"))
    check("26H1母公司现金/短债比(x)", p_cash_26h1 / p_st_tot_26h1, D("0.037"), D("0.001"))
    check("26H1母公司一年内到期非流动负债超合并差额(亿)", p_due1y_26h1 - bs_raw["26H1"]["due_1y"], D("37.87"), D("0.01"))
    check("26H1母公司前五大内部借款占其他应收款(%)", D("31672068133.19") / D("34479217895.99") * D("100"), D("91.86"), D("0.01"))

    # 财务公司净输出 (20260829 风险评估报告 p.9-11 & 26H1 p.43-44)
    fc_tot_assets = D("136.01")
    fc_tot_dep = D("98.52")
    fc_tot_loan = D("65.22")
    sd_dep_in_fc = D("37.8974669149")
    sd_loan_from_fc = D("16.6160")  # 26H1 p.44 166,160.00万元 (评估报告p.11四舍五入16.62亿)
    fc_net_outflow = sd_dep_in_fc - sd_loan_from_fc
    check("财务公司存款占公司货币资金(%)", sd_dep_in_fc / bs_raw["26H1"]["cash"] * D("100"), D("21.87"), D("0.01"))
    check("公司存款占财务公司全部吸收存款(%)", sd_dep_in_fc / fc_tot_dep * D("100"), D("38.47"), D("0.01"))
    check("公司贷款占财务公司全部放款(%)", sd_loan_from_fc / fc_tot_loan * D("100"), D("25.48"), D("0.01"))
    check("非上市集团成员占财务公司放款(亿)", fc_tot_loan - sd_loan_from_fc, D("48.60"), D("0.01"))
    check("上市公司对集团财务公司净资金输出(亿)", fc_net_outflow, D("21.28"), D("0.01"))

    # =========================================================================
    # 模块 3：黄金租赁滚续、综合融资成本与表外/准债务、受限资产审计
    # =========================================================================
    gl_st_26h1 = D("13647677645.96") / YI
    gl_lt_26h1 = D("2691912160.07") / YI
    gl_tot_26h1 = gl_st_26h1 + gl_lt_26h1
    ib_ex_perp_26h1_raw = bs_raw["26H1"]["st_debt"] + bs_raw["26H1"]["due_1y"] + bs_raw["26H1"]["lt_debt"] + bs_raw["26H1"]["bonds"] + bs_raw["26H1"]["lease"]
    check("26H1短期黄金租赁占短期借款(%)", gl_st_26h1 / bs_raw["26H1"]["st_debt"] * D("100"), D("45.28"), D("0.01"))
    check("26H1黄金租赁占合并表内有息债(%)", gl_tot_26h1 / ib_ex_perp_26h1_raw * D("100"), D("24.29"), D("0.01"))  # 若用666.91(p.65不含利息/租赁)为24.50%
    check("26H1黄金租赁筹资净流入(亿)", (D("6903368000.00") - D("3817199075.69")) / YI, D("30.86"), D("0.01"))

    # 综合债务付现成本估算 (FY25 / 26H1年化)
    ib_avg_fy25 = ((bs_raw["24YE"]["st_debt"] + bs_raw["24YE"]["due_1y"] + bs_raw["24YE"]["lt_debt"] + bs_raw["24YE"]["bonds"] + bs_raw["24YE"]["lease"]) +
                   (bs_raw["25YE"]["st_debt"] + bs_raw["25YE"]["due_1y"] + bs_raw["25YE"]["lt_debt"] + bs_raw["25YE"]["bonds"] + bs_raw["25YE"]["lease"])) / D("2")
    ib_avg_26h1 = ((bs_raw["25YE"]["st_debt"] + bs_raw["25YE"]["due_1y"] + bs_raw["25YE"]["lt_debt"] + bs_raw["25YE"]["bonds"] + bs_raw["25YE"]["lease"]) +
                   ib_ex_perp_26h1_raw) / D("2")
    int_cost_fy25 = D("1930825091.04") / YI / ib_avg_fy25 * D("100")
    int_cost_26h1_ann = (D("869725285.21") / YI * D("2")) / ib_avg_26h1 * D("100")
    check("FY25估算表内债务平均利率(%)", int_cost_fy25, D("2.98"), D("0.01"))
    check("26H1年化估算表内债务平均利率(%)", int_cost_26h1_ann, D("2.62"), D("0.01"))

    # 26H1 担保、票据、受限资产与承诺
    guar_hk = D("45.29")
    guar_sj = D("13.34")
    guar_tot = guar_hk + guar_sj
    check("26H1对外担保余额(全部为体系内子公司担保,亿)", guar_tot, D("58.63"), D("0"))
    check("26H1已签约未确认承诺(亿)", (D("88455.64") + D("47526.63")) / WAN, D("13.60"), D("0.01"))
    check("26H1受限资产合计(亿)", D("2858692694.30") / YI, D("28.59"), D("0.01"))

    # =========================================================================
    # 模块 4：西岭 2026-12-31 尾款增值税钩稽 & 126.25亿商誉双轨减值压测
    # =========================================================================
    xl_total_incl_vat = D("1033424.87") / WAN  # 103.342487 亿
    xl_yr1_cash = D("670794.18") / WAN
    xl_rem_incl_vat = D("362630.69") / WAN
    check("西岭协议对价拆分闭合(亿)", xl_yr1_cash + xl_rem_incl_vat, xl_total_incl_vat, D("0.0001"))

    xl_rem_ex_vat = xl_rem_incl_vat / D("1.06")
    ap_xiling_25ye = D("3421044245.23") / YI
    ap_xiling_26h1 = D("3321044245.23") / YI
    ap_xiling_diff = ap_xiling_25ye - ap_xiling_26h1
    xl_26h1_cash_incl_vat = ap_xiling_26h1 * D("1.06")

    check("西岭原尾款剔除6%增值税=25YE挂账(亿)", xl_rem_ex_vat, ap_xiling_25ye, D("0.0001"))
    check("26H1西岭应付尾款较25YE减少整1.00亿", ap_xiling_diff, D("1.00"), D("0.0001"))
    check("26H1西岭挂账还原含6%增值税现金压力(亿)", xl_26h1_cash_incl_vat, D("35.2031"), D("0.001"))

    # 若2026-12-31现金支付35.20亿后对核心盘26Q3流动性的即时冲击
    core_cash_post_xl = core_26q3_cash - xl_26h1_cash_incl_vat
    core_cash_st_post_xl = core_cash_post_xl / core_26q3_st_tot
    cons_net_debt_post_xl = (bs_raw["26Q3"]["st_debt"] + bs_raw["26Q3"]["due_1y"] + bs_raw["26Q3"]["lt_debt"] + bs_raw["26Q3"]["bonds"] + bs_raw["26Q3"]["lease"] + bs_raw["26Q3"]["perp"] - bs_raw["26Q3"]["cash"]) + xl_26h1_cash_incl_vat
    check("支付西岭含税尾款后核心盘剩余现金(亿)", core_cash_post_xl, D("61.77"), D("0.01"))
    check("支付西岭含税尾款后核心盘现金/短债比(x)", core_cash_st_post_xl, D("0.160"), D("0.001"))
    check("支付西岭含税尾款后穿透含永续净负债(亿)", cons_net_debt_post_xl, D("726.54"), D("0.02"))

    # 126.25亿商誉减值压测 (25AR p.195-198 & 26H1 p.145-146 & 26Q3 p.7)
    gw_26q3_net = bs_raw["26Q3"]["goodwill"]
    gw_ord_eq_pct = gw_26q3_net / (bs_raw["26Q3"]["eq_attr"] - bs_raw["26Q3"]["perp"]) * D("100")
    check("26Q3商誉占普通股净资产(%)", gw_ord_eq_pct, D("39.39"), D("0.01"))

    # 山金国际商誉压测 (账面价值 595.358814 亿, 持股 28.9358%, 26Q3总股本 27.72527436亿)
    sj_gw_book = D("9784149553.84") / YI
    sj_cg_book = D("5953588.14") / WAN  # 595.358814亿
    sj_shares_25 = D("277672.23") / WAN
    sj_px_25 = D("22.9680")
    sj_ctrl_prem = D("0.1390")
    sj_syn_prem = D("0.2477")
    sj_disp_cost = D("0.0025")
    sj_recov_25 = sj_shares_25 * sj_px_25 * (D("1") + sj_ctrl_prem + sj_syn_prem) * (D("1") - sj_disp_cost)
    check("25YE山金国际商誉占比(占26Q3净商誉%)", sj_gw_book / gw_26q3_net * D("100"), D("77.50"), D("0.01"))
    check("25YE山金国际可收回金额官方公式核验(亿)", sj_recov_25, D("882.19"), D("0.05"))
    check("25YE山金国际官方安全垫(%)", (sj_recov_25 / sj_cg_book - D("1")) * D("100"), D("48.18"), D("0.02"))

    # 2026-12-24 现价(25.560元, 股本27.72527436亿股) 剥除双溢价 vs 保留双溢价临界股价
    sj_shares_26 = D("2772527436") / YI
    sj_px_26 = D("25.560")
    sj_bare_mv_26 = sj_shares_26 * sj_px_26
    sj_bare_recov_26 = sj_bare_mv_26 * (D("1") - sj_disp_cost)
    sj_crit_px_bare = sj_cg_book / (sj_shares_26 * (D("1") - sj_disp_cost))
    sj_crit_px_with_prem = sj_cg_book / (sj_shares_26 * (D("1") + sj_ctrl_prem + sj_syn_prem) * (D("1") - sj_disp_cost))
    check("山金国际26-12-24裸市值扣除处置费(亿)", sj_bare_recov_26, D("706.89"), D("0.02"))
    check("山金国际剥除主观双溢价临界触发股价(元)", sj_crit_px_bare, D("21.53"), D("0.01"))
    check("山金国际剥除双溢价距现价缓冲(%)", (sj_crit_px_bare / sj_px_26 - D("1")) * D("100"), D("-15.78"), D("0.05"))
    check("山金国际保留38.67%溢价临界触发股价(元)", sj_crit_px_with_prem, D("15.52"), D("0.01"))

    # 其余 8 家 DCF 资产组安全垫 (25AR p.197-198)
    dcf_units = [
        {"name": "西和中宝", "gw_yi": D("1.78"), "book_yi": D("22.816832"), "recov_yi": D("22.878698"), "life": "14.4/12.1年", "wacc": "9.52%"},
        {"name": "山金期货", "gw_yi": D("0.54"), "book_yi": D("3.111223"), "recov_yi": D("3.180000"), "life": "5年+永续", "wacc": "15.20%"},
        {"name": "赤峰柴胡栏子", "gw_yi": D("1.18"), "book_yi": D("22.300204"), "recov_yi": D("25.857346"), "life": "2.76年(储量1.71年)", "wacc": "10.88%"},
        {"name": "恒兴黄金", "gw_yi": D("0.87"), "book_yi": D("14.676615"), "recov_yi": D("17.580831"), "life": "11.41年", "wacc": "12.05%"},
        {"name": "新城金矿", "gw_yi": D("12.09"), "book_yi": D("145.699169"), "recov_yi": D("208.414000"), "life": "18年", "wacc": "12.01%"},
        {"name": "贝拉德罗(26H1)", "gw_yi": D("10.49"), "book_yi": D("78.792848"), "recov_yi": D("124.761200"), "life": "8年", "wacc": "9.50%(税后)"},
        {"name": "归来庄", "gw_yi": D("0.57"), "book_yi": D("8.540984"), "recov_yi": D("16.938592"), "life": "13.30年", "wacc": "10.68%"},
        {"name": "内蒙昶泰", "gw_yi": D("1.02"), "book_yi": D("10.099044"), "recov_yi": D("25.856272"), "life": "17.90年", "wacc": "14.38%"},
    ]
    for u in dcf_units:
        u["headroom_yi"] = u["recov_yi"] - u["book_yi"]
        u["headroom_pct"] = (u["recov_yi"] / u["book_yi"] - D("1")) * D("100")

    check("西和中宝商誉安全垫仅(亿元)", dcf_units[0]["headroom_yi"], D("0.0619"), D("0.001"))
    check("西和中宝商誉安全垫(%)", dcf_units[0]["headroom_pct"], D("0.27"), D("0.01"))
    check("山金期货商誉安全垫(%)", dcf_units[1]["headroom_pct"], D("2.21"), D("0.01"))
    check("赤峰柴胡栏子商誉安全垫(%)", dcf_units[2]["headroom_pct"], D("15.95"), D("0.01"))
    check("恒兴黄金商誉安全垫(%)", dcf_units[3]["headroom_pct"], D("19.79"), D("0.01"))

    # =========================================================================
    # 模块 5：现金流全闭环、Sustaining vs All-in True FCFE & 2027E 3×4 情景矩阵
    # =========================================================================
    # 从立项台账继承精确现金流，并按第2章40%维持性Capex口径计算 Sustaining-Only True FCFE
    cf_fy25_ocf = D("214.9275484356")
    cf_fy25_capex = D("129.2850200910")
    cf_fy25_deduct = D("19.3082509104") + D("5.0728162099") + D("11.0951812400") + D("0.8912484713")
    cf_fy25_true_fcfe = cf_fy25_ocf - cf_fy25_capex - cf_fy25_deduct
    cf_fy25_sust_capex = cf_fy25_capex * D("0.40")
    cf_fy25_sust_fcfe = cf_fy25_ocf - cf_fy25_sust_capex - cf_fy25_deduct

    cf_ttm_ocf = D("214.9275484356") - D("151.9601544751") + D("93.2582686544")
    cf_ttm_capex = D("129.2850200910") - D("85.8503954953") + D("90.9633424589")
    cf_ttm_deduct = (
        (D("19.3082509104") - D("14.7565974034") + D("13.1395354093"))  # 利息费用 TTM
        + (D("5.0728162099") - D("3.8056452737") + D("3.7174184095"))  # 永续息 TTM
        + (D("11.0951812400") - D("8.9085861497") + D("11.5441441237"))  # 少数股利 TTM
        + D("0.99")
    )
    cf_ttm_true_fcfe = cf_ttm_ocf - cf_ttm_capex - cf_ttm_deduct
    cf_ttm_sust_capex = cf_ttm_capex * D("0.40")
    cf_ttm_sust_fcfe = cf_ttm_ocf - cf_ttm_sust_capex - cf_ttm_deduct

    mv_all_a = D(setup_json["market_and_shares"]["mv_all_a_yi"])
    mv_all_h = D(setup_json["market_and_shares"]["mv_all_h_cny_yi"])

    check("FY25 Sustaining Capex(40%, 亿)", cf_fy25_sust_capex, D("51.71"), D("0.01"))
    check("FY25 Sustaining-Only True FCFE(亿)", cf_fy25_sust_fcfe, D("126.85"), D("0.02"))
    check("TTM Sustaining Capex(40%, 亿)", cf_ttm_sust_capex, D("53.76"), D("0.01"))
    check("TTM All-in True FCFE(亿)", cf_ttm_true_fcfe, D("-15.56"), D("0.02"))
    check("TTM Sustaining-Only True FCFE(亿)", cf_ttm_sust_fcfe, D("65.07"), D("0.02"))
    check("TTM Sustaining FCFE Yield_全H(%)", cf_ttm_sust_fcfe / mv_all_h * D("100"), D("9.93"), D("0.02"))
    check("TTM Sustaining FCFE Yield_全A(%)", cf_ttm_sust_fcfe / mv_all_a * D("100"), D("5.77"), D("0.02"))

    # 普通股现金股利流出 & 融资缺口闭合 (FY25 / TTM)
    ord_div_fy25 = D("4609929525") * D("0.35467") / YI
    ord_div_ttm = D("4609929525") * D("0.2800") / YI
    check("FY25普通股现金股利(亿)", ord_div_fy25, D("16.35"), D("0.01"))
    check("TTM普通股现金股利(亿)", ord_div_ttm, D("12.91"), D("0.01"))
    check("TTM分红后普通股净现金流缺口(含分红,亿)", cf_ttm_true_fcfe - ord_div_ttm, D("-28.47"), D("0.02"))

    # 2027E 流动性与 70% 杠杆红线 3×4 条件矩阵
    # 设定起点：26Q3 总资产 1,794.93亿，表观负债 1,123.19亿，永续 140.38亿（合计广义负债 1,263.56亿，穿透负债率 70.40%）。
    # 固定非股权索取（债务息 18.0 + 永续息 4.0[置换降息后] + 少股分红 12.0 + 租赁 1.0 = 35.0 亿/年）；基准普通股分红 13.0 亿/年。
    # 在应付黄金地勘已挂账于应付账款(116亿->含于1123亿负债)的前提下：
    # - 现金支付 35.20 亿西岭尾款：若用现金支付33.21亿账面应付款(并扣减对应待抵扣进项税影响或等额流出现金)，则减少负债33.21亿、减少现金35.20亿；若靠新增借债35.20亿清偿应付账款33.21亿，则金融净负债直接增加 +35.20亿，表观负债与含永续总资产变动基本中性或微增+2亿！
    # 更清晰严谨的资产负债率演进计算：
    # 设 2027 年表观权益(含永续及少股)随盈利自然累积约 ΔE = (OCF - 折旧约75亿 - 税息少股非正常损耗调整)简化为保留盈余净增；为避免引入主观利润假设，矩阵直接聚焦：
    # ① True FCFE = OCF - Capex - 35.0；
    # ② 广义自由现金余额（含西岭现金冲击 XL_out ∈ {0, 35.20} 及 基准分红 13.0）：ΔNetDebt = -(True FCFE - XL_out - 13.0)；
    # ③ 2027E 期末穿透净负债 = 691.34 + ΔNetDebt；
    # ④ 若表观与永续权益底座随情景大致净增 +45 ~ +75 亿（对应净留存），标示穿透负债率相对 70.40% 的改善或恶化方向（纯增量测算，严守不编造利润前提）。
    # 为绝对精准可验证，我们采用静态资产增量法：假设 2027 净留存权益（扣除折旧及全部付息分红后归属合并股东留存）ΔEq ≈ (OCF - 105.0) * 0.65，且净债变动 ΔD = -(OCF - Capex - 35.0 - XL_out - 13.0)；则总资产大致为 A_27 ≈ A_26Q3 + ΔEq + ΔD（注：西岭付现减少应付款33.21亿同时减少现金或用债置换，净负债增加35.20亿但总应付减少33.21亿，资产近似减现金不减净资产）。
    # 用更简明、无黑箱的透明公式：
    # End_Net_Debt = 691.34 - (OCF - Capex - 35.0 - XL_out - 13.0)
    # 另给 2027E 年末含永续净负债较 26Q3(691.34亿) 的净增减 ΔNetDebt，以及在“需去债压降真负债率至 <68%（约需缩债 ~45 亿）”门槛下的达标判定！
    ocf_grid = [D("130"), D("180"), D("230"), D("280")]
    scenarios = [
        {"id": "S1", "name": "S1 缩支+西岭延期", "capex": D("100"), "xl_cash": D("0.00")},
        {"id": "S2", "name": "S2 基准Capex+西岭付现", "capex": D("135"), "xl_cash": D("35.20")},
        {"id": "S3", "name": "S3 深井/海外重投+西岭付现", "capex": D("175"), "xl_cash": D("35.20")},
    ]
    fixed_claims_27 = D("35.0")  # 债务息18 + 置换后永续息4 + 少股息12 + 租赁1
    base_div_27 = D("13.0")
    base_net_debt_26q3 = bs_raw["26Q3"]["st_debt"] + bs_raw["26Q3"]["due_1y"] + bs_raw["26Q3"]["lt_debt"] + bs_raw["26Q3"]["bonds"] + bs_raw["26Q3"]["lease"] + bs_raw["26Q3"]["perp"] - bs_raw["26Q3"]["cash"]

    matrix_2027 = []
    for sc in scenarios:
        row = {"scenario": sc["name"], "capex_yi": float(sc["capex"]), "xl_cash_yi": float(sc["xl_cash"]), "cells": []}
        for ocf_v in ocf_grid:
            fcfe_v = ocf_v - sc["capex"] - fixed_claims_27
            post_xl_div = fcfe_v - sc["xl_cash"] - base_div_27
            end_nd = base_net_debt_26q3 - post_xl_div
            delta_nd = -post_xl_div
            row["cells"].append(
                {
                    "ocf_yi": float(ocf_v),
                    "true_fcfe_yi": q(fcfe_v),
                    "post_xl_and_div_yi": q(post_xl_div),
                    "delta_net_debt_yi": q(delta_nd),
                    "end_net_debt_yi": q(end_nd),
                    "can_self_fund_div_and_xl": bool(post_xl_div >= D("0")),
                }
            )
        matrix_2027.append(row)

    # 校验矩阵关键格点
    # S2 (Capex 135, XL 35.2) @ OCF 180: FCFE = 180 - 135 - 35 = +10.0; post_xl_div = 10 - 35.2 - 13 = -38.2; end_nd = 691.34 + 38.2 = 729.54
    check("2027矩阵 S2@180 True FCFE(亿)", D(str(matrix_2027[1]["cells"][1]["true_fcfe_yi"])), D("10.00"), D("0.01"))
    check("2027矩阵 S2@180 净负债变动(亿)", D(str(matrix_2027[1]["cells"][1]["delta_net_debt_yi"])), D("38.20"), D("0.01"))
    check("2027矩阵 S2@180 期末穿透净负债(亿)", D(str(matrix_2027[1]["cells"][1]["end_net_debt_yi"])), D("729.54"), D("0.02"))
    # S2 @ OCF 230: FCFE = +60.0; post_xl_div = 60 - 35.2 - 13 = +11.8; end_nd = 679.54
    check("2027矩阵 S2@230 期末穿透净负债(亿)", D(str(matrix_2027[1]["cells"][2]["end_net_debt_yi"])), D("679.54"), D("0.02"))
    # S1 @ OCF 230: FCFE = 230 - 100 - 35 = +95.0; post_xl_div = +82.0; end_nd = 609.34
    check("2027矩阵 S1@230 期末穿透净负债(亿)", D(str(matrix_2027[0]["cells"][2]["end_net_debt_yi"])), D("609.34"), D("0.02"))
    # S3 @ OCF 180: FCFE = -30.0; post_xl_div = -78.2; end_nd = 769.54
    check("2027矩阵 S3@180 期末穿透净负债(亿)", D(str(matrix_2027[2]["cells"][1]["end_net_debt_yi"])), D("769.54"), D("0.02"))

    # =========================================================================
    # 模块 6：跨脚本零漂移校验（立项 / Ch1 / Ch2 JSON）
    # =========================================================================
    check("跨表校验=立项 26Q3穿透净负债(亿)", D(str(lev_out["26Q3"]["net_debt_inc_perp_yi"])), D(setup_json["balance_sheet_yi"]["26Q3"]["net_debt_inc_perp"]), D("0.01"))
    check("跨表校验=立项 26Q3永续债(亿)", D(str(lev_out["26Q3"]["perp_yi"])), D(setup_json["balance_sheet_yi"]["26Q3"]["perp"]), D("0.01"))
    check("跨表校验=立项 TTM True FCFE(亿)", cf_ttm_true_fcfe, D(setup_json["cash_flow_yi"]["true_fcfe_ttm_yi"]), D("0.02"))
    check("跨表校验=Ch1 七大CIP总待投余投(亿)", D(ch1_json["projects_and_options"]["tot_rem_capex_yi"]), D("211.01"), D("0.01"))
    check("跨表校验=Ch2 26H1黄金租赁合计(亿)", gl_tot_26h1, D(str(ch2_json["module_4_hedging_and_leasing"]["gold_leasing_debt_migration_yi"]["26H1"]["total_yi"])), D("0.01"))
    check("跨表校验=Ch2 维持性Capex比例40%对齐", cf_fy25_sust_capex * D("100") / D("48.38599"), D(str(ch2_json["module_2_dual_track_and_aisc"]["periods"]["FY25"]["track_b_wgc_aisc_proxy"]["sust_capex_40pct_cny_g"])), D("0.05"))

    out_data = {
        "meta": {
            "chapter": "Chapter 3",
            "title": "资产负债表穿透与现金流闭环",
            "freeze_date": "2026-12-24",
            "precision": "28-digit Decimal",
            "assertions_passed": passed,
            "assertions_failed": failed,
        },
        "module_1_leverage_and_perpetuals": {
            "four_period_bs_leverage": lev_out,
            "perpetuals_26h1": [
                {
                    "name": t["name"],
                    "face_yi": float(t["face_yi"]),
                    "rate_pct": float(t["rate_pct"]),
                    "start": t["start"],
                    "term": t["term"],
                    "reprice": t["reprice"],
                }
                for t in perp_tranches
            ],
            "perp_face_sum_yi": q(perp_face_sum),
            "perp_ann_coupon_yi": q(perp_ann_coupon),
            "perp_wavg_rate_pct": q(perp_wavg_rate),
            "q4_2026_reprice_wall": {
                "face_yi": q(q4_reprice_face),
                "share_of_total_pct": q(q4_reprice_share),
                "old_wavg_rate_pct": q(q4_old_wavg_rate),
                "old_ann_coupon_yi": q(q4_old_coupon),
                "new_refi_demo_rate_pct": float(refi_new_rate),
                "annual_coupon_saving_yi": q(q4_coupon_save),
                "post_refi_wavg_rate_pct": q(post_refi_wavg_rate),
                "new_issues_2026_nov_dec": [
                    {"code": "246512.SH", "name": "26鲁金Y1", "rate_pct": 1.85, "term": "3+N", "note": "第一期品种一（第一期总发行规模<=20亿）"},
                    {"code": "246513.SH", "name": "26鲁金Y2", "rate_pct": 2.05, "term": "[待确认]", "note": "第一期品种二（与Y1合计<=20亿）"},
                    {"code": "246583.SH", "name": "26鲁金Y3", "rate_pct": 1.80, "size_yi": 15.0, "term": "3+N", "note": "第二期品种一"},
                    {"code": "246584.SH", "name": "26鲁金Y4", "rate_pct": 1.90, "size_yi": 5.0, "term": "5+N", "note": "第二期品种二"},
                ],
            },
            "ordinary_bonds_26h1": {
                "items": [{"name": b["name"], "face_yi": float(b["face_yi"]), "rate_pct": float(b["rate_pct"]), "maturity": b["maturity"]} for b in ord_bonds],
                "total_yi": q(ord_bonds_sum),
                "wavg_rate_pct": q(ord_bonds_wavg),
            },
        },
        "module_2_cash_core_parent_finco": {
            "cash_26h1_breakdown_yi": {
                "vault": q(cash_26h1_vault, 4),
                "bank_deposits": q(cash_26h1_bank),
                "finco_deposits": q(cash_26h1_finco),
                "other_cash_free": q(cash_26h1_other_free),
                "other_cash_restricted": q(cash_26h1_restricted),
                "total_cash": q(bs_raw["26H1"]["cash"]),
                "total_cce": q(bs_raw["26H1"]["cce"]),
                "overseas_cash": 31.79,
            },
            "core_ex_shanjin_26q3": {
                "shanjin_cash_yi": q(sj_26q3_cash),
                "shanjin_oca_yi": q(sj_26q3_oca),
                "shanjin_ib_debt_yi": q(sj_26q3_ib_debt),
                "shanjin_net_cash_yi": q(sj_26q3_net_cash),
                "core_cash_yi": q(core_26q3_cash),
                "core_cce_yi": q(core_26q3_cce),
                "core_restricted_yi": q(core_26q3_restricted),
                "core_st_tot_yi": q(core_26q3_st_tot),
                "core_cash_st_x": q(core_26q3_cash / core_26q3_st_tot, 3),
                "core_cce_st_x": q(core_26q3_cce / core_26q3_st_tot, 3),
                "core_net_debt_inc_perp_yi": q(core_26q3_net_debt_inc_perp),
            },
            "parent_mismatch_26h1": {
                "cash_yi": q(p_cash_26h1),
                "cash_share_of_cons_pct": q(p_cash_26h1 / bs_raw["26H1"]["cash"] * D("100")),
                "other_receivables_yi": q(p_or_26h1),
                "st_tot_yi": q(p_st_tot_26h1),
                "ib_ex_perp_yi": q(p_ib_ex_perp_26h1),
                "ib_inc_perp_yi": q(p_ib_inc_perp_26h1),
                "cash_st_ratio_x": q(p_cash_26h1 / p_st_tot_26h1, 3),
                "parent_ocf_26h1_yi": q(p_ocf_26h1),
                "sub_div_received_26h1_yi": q(p_div_in_26h1),
                "div_and_int_paid_26h1_yi": q(p_div_int_out_26h1),
            },
            "finco_26h1": {
                "assets_yi": 136.01,
                "total_deposits_yi": 98.52,
                "total_loans_yi": 65.22,
                "car_pct": 39.77,
                "liquidity_ratio_pct": 97.01,
                "npl_pct": 0.0,
                "listed_deposits_yi": q(sd_dep_in_fc),
                "listed_loans_yi": q(sd_loan_from_fc),
                "net_funds_exported_yi": q(fc_net_outflow),
                "unlisted_group_loans_yi": q(fc_tot_loan - sd_loan_from_fc),
            },
        },
        "module_3_debt_wall_leasing_offbs": {
            "gold_leasing_26h1_st_yi": q(gl_st_26h1),
            "gold_leasing_26h1_lt_yi": q(gl_lt_26h1),
            "gold_leasing_26h1_tot_yi": q(gl_tot_26h1),
            "gold_leasing_st_share_of_st_borrow_pct": q(gl_st_26h1 / bs_raw["26H1"]["st_debt"] * D("100")),
            "gold_leasing_net_inflow_26h1_yi": 30.86,
            "avg_debt_interest_rate_fy25_pct": q(int_cost_fy25),
            "avg_debt_interest_rate_26h1_ann_pct": q(int_cost_26h1_ann),
            "guarantees_26h1_yi": q(guar_tot),
            "commitments_26h1_yi": 13.60,
            "restricted_assets_26h1_yi": 28.59,
        },
        "module_4_xiling_and_goodwill": {
            "xiling_ap": {
                "contract_total_incl_vat_yi": q(xl_total_incl_vat, 4),
                "contract_rem_incl_vat_yi": q(xl_rem_incl_vat, 4),
                "ap_25ye_ex_vat_yi": q(ap_xiling_25ye, 4),
                "ap_26h1_ex_vat_yi": q(ap_xiling_26h1, 4),
                "cash_outflow_if_paid_incl_6pct_vat_yi": q(xl_26h1_cash_incl_vat, 4),
                "core_cash_post_xl_yi": q(core_cash_post_xl),
                "core_cash_st_post_xl_x": q(core_cash_st_post_xl, 3),
                "cons_net_debt_post_xl_yi": q(cons_net_debt_post_xl),
            },
            "goodwill_26q3_net_yi": q(gw_26q3_net),
            "goodwill_pct_of_ord_eq": q(gw_ord_eq_pct),
            "shanjin_goodwill_stress": {
                "goodwill_yi": q(sj_gw_book),
                "cgu_book_yi": q(sj_cg_book),
                "recov_25ye_official_yi": q(sj_recov_25),
                "bare_recov_26_12_24_yi": q(sj_bare_recov_26),
                "crit_px_bare_cny": q(sj_crit_px_bare),
                "buffer_bare_pct": q((sj_crit_px_bare / sj_px_26 - D("1")) * D("100")),
                "crit_px_with_prem_cny": q(sj_crit_px_with_prem),
            },
            "dcf_cgus_25ye": [
                {
                    "name": u["name"],
                    "gw_yi": float(u["gw_yi"]),
                    "book_yi": q(u["book_yi"]),
                    "recov_yi": q(u["recov_yi"]),
                    "headroom_yi": q(u["headroom_yi"], 3),
                    "headroom_pct": q(u["headroom_pct"]),
                    "life": u["life"],
                    "wacc": u["wacc"],
                }
                for u in dcf_units
            ],
        },
        "module_5_cash_flow_and_2027_matrix": {
            "fy25_sust_capex_yi": q(cf_fy25_sust_capex),
            "fy25_sust_only_true_fcfe_yi": q(cf_fy25_sust_fcfe),
            "ttm_sust_capex_yi": q(cf_ttm_sust_capex),
            "ttm_all_in_true_fcfe_yi": q(cf_ttm_true_fcfe),
            "ttm_sust_only_true_fcfe_yi": q(cf_ttm_sust_fcfe),
            "ttm_sust_fcfe_yield_h_pct": q(cf_ttm_sust_fcfe / mv_all_h * D("100")),
            "ttm_sust_fcfe_yield_a_pct": q(cf_ttm_sust_fcfe / mv_all_a * D("100")),
            "ord_div_fy25_yi": q(ord_div_fy25),
            "ord_div_ttm_yi": q(ord_div_ttm),
            "matrix_2027_3x4": matrix_2027,
        },
        "checks": checks_log,
    }

    OUT_JSON.write_text(json.dumps(out_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"VERIFICATION SUMMARY: PASSED = {passed}, FAILED = {failed}")
    print(f"WROTE: {OUT_JSON}")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
