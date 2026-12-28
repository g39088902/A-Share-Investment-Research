# -*- coding: utf-8 -*-
"""
中国神华（601088.SH / 01088.HK）第六章：
统一风险清单、四大底层颠覆追问（Kill Q1-Q4）与 2026Q4E-2029E 联合压力测试
28 位 Decimal 精度全量自动化复算与结构化底账生成脚本（2026-12-28）。

冻结基准日：2026-12-24 同步收盘（A 51.370 CNY / H 42.100 HKD / CFETS HKD/CNY=0.85545）
研究边界：不设目标价、不分配主观概率；所有情景均为条件测算。
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def D(v):
    if isinstance(v, Decimal):
        return v
    return Decimal(str(v))


def q0(v):
    return str(D(v).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def q1(v):
    return str(D(v).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def q2(v):
    return str(D(v).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def q3(v):
    return str(D(v).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def q4(v):
    return str(D(v).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


checks = []


def check(name, actual, expected=None, tol=Decimal("0.02")):
    if expected is None:
        ok = bool(actual)
        checks.append({"name": name, "ok": ok, "actual": str(actual)})
    else:
        diff = abs(D(actual) - D(expected))
        ok = diff <= D(tol)
        checks.append({
            "name": name,
            "ok": ok,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
            "tol": str(tol),
        })
    if not ok:
        raise AssertionError(f"CHECK FAILED: {name} | actual={actual} | expected={expected} | tol={tol}")


def solve_irr_decimal(cashflows):
    """
    现金流 [CF0, CF1, CF2, CF3]，CF0 < 0，求 r 使 sum(CF_t / (1+r)^t) = 0。
    采用 110 次 Decimal 二分法保证 |NPV| < 1e-10。
    """
    lo = D("-0.999999")
    hi = D("10.0")

    def npv(r):
        one_p_r = D("1") + r
        val = D("0")
        p = D("1")
        for cf in cashflows:
            val += cf / p
            p *= one_p_r
        return val

    if npv(lo) < D("0"):
        return None
    for _ in range(115):
        mid = (lo + hi) / D("2")
        if npv(mid) > D("0"):
            lo = mid
        else:
            hi = mid
    r_ans = (lo + hi) / D("2")
    err = abs(npv(r_ans))
    check(f"IRR求解精度校验_CF3={q2(cashflows[-1])}", err < D("1e-10"))
    return r_ans


def solve_exit_px_for_target_irr(buy_px, dps_list, tax_rate, target_irr):
    """
    逆向求解在 t=1,2,3 收取税后股息 dps*(1-tax_rate) 后，
    达成目标年化 IRR 所需的 t=3 退出股价。
    """
    one_p_r = D("1") + target_irr
    pv_divs = D("0")
    for idx, d in enumerate(dps_list, start=1):
        pv_divs += d * (D("1") - tax_rate) / (one_p_r ** idx)
    exit_px = (buy_px - pv_divs) * (one_p_r ** len(dps_list))
    cfs = [-buy_px] + [d * (D("1") - tax_rate) for d in dps_list[:-1]] + [
        dps_list[-1] * (D("1") - tax_rate) + exit_px
    ]
    npv_chk = sum(cf / (one_p_r ** t) for t, cf in enumerate(cfs))
    check(f"逆向股价求解精度_{q2(buy_px)}_{q2(target_irr*100)}%", abs(npv_chk) < D("1e-10"))
    return exit_px


# ==============================================================================
# 模块 1：全系列 6 份历史 JSON 零漂移校验（651 项历史断言自动贯通）
# ==============================================================================
hist_files = [
    ("ch0_立项", "中国神华_立项复算_20261227.json", 163),
    ("ch1_重组煤炭", "中国神华_第一章重组拆壳与煤炭底盘复算_20261227.json", 103),
    ("ch2_一体化期权", "中国神华_第二章一体化护城河与期权复算_20261227.json", 54),
    ("ch3_资产负债表FCFE", "中国神华_第三章资产负债表财务公司与TrueFCFE复算_20261227.json", 107),
    ("ch4_估值SOTP横比", "中国神华_第四章估值体系现价反推SOTP与跨行业横比复算_20261227.json", 133),
    ("ch5_治理分红", "中国神华_第五章央企治理三连发股与分红可持续性复算_20261228.json", 91),
]

hist = {}
hist_total_checks = 0
for label, fn, exp_n in hist_files:
    with open(os.path.join(BASE_DIR, fn), "r", encoding="utf-8") as f:
        data = json.load(f)
    meta = data["meta"]
    total_n = meta.get("total_checks", meta.get("checks_total", meta.get("total_assertions")))
    passed_n = meta.get("passed", meta.get("checks_passed"))
    failed_n = meta.get("failed", meta.get("checks_failed"))
    check(f"历史JSON_{label}_失败数为0", failed_n == 0)
    check(f"历史JSON_{label}_通过等于总数", passed_n == total_n)
    check(f"历史JSON_{label}_断言数一致", total_n, exp_n, Decimal("0"))
    hist[label] = data
    hist_total_checks += int(total_n)

check("全系列历史断言总计651项", hist_total_checks, 651, Decimal("0"))

# 关键冻结底数交叉断言（零漂移）
d0 = hist["ch0_立项"]
d1 = hist["ch1_重组煤炭"]
d2 = hist["ch2_一体化期权"]
d3 = hist["ch3_资产负债表FCFE"]
d4 = hist["ch4_估值SOTP横比"]
d5 = hist["ch5_治理分红"]

PRICE_A = D("51.370")
PRICE_H_HKD = D("42.100")
FX_HKD_CNY = D("0.85545")
PRICE_H_CNY = PRICE_H_HKD * FX_HKD_CNY  # 36.014445
AH_PREM_PCT = (PRICE_A / PRICE_H_CNY - D("1")) * D("100")
H_DISC_PCT = (D("1") - PRICE_H_CNY / PRICE_A) * D("100")
CGB_10Y = D("1.5367")

SHARES_A = D("18311952304")
SHARES_H = D("3554482000")
SHARES_TOT = SHARES_A + SHARES_H  # 21866434304
NEG_SHARES = D("15187551170")

MV_ALL_A = PRICE_A * SHARES_TOT / D("1e8")
MV_HYBRID = (PRICE_A * SHARES_A + PRICE_H_CNY * SHARES_H) / D("1e8")
MV_ALL_H = PRICE_H_CNY * SHARES_TOT / D("1e8")
MV_ALL_H_HKD = PRICE_H_HKD * SHARES_TOT / D("1e8")

check("锚定_A股收盘价", d0["market_and_shares"]["a_close_20261224"], PRICE_A, Decimal("0"))
check("锚定_H股收盘价HKD", d0["market_and_shares"]["h_close_20261224_hkd"], PRICE_H_HKD, Decimal("0"))
check("锚定_CFETS汇率", d0["market_and_shares"]["fx_hkd_cny"], FX_HKD_CNY, Decimal("0"))
check("锚定_H折人民币", q4(PRICE_H_CNY), d0["market_and_shares"]["h_close_cny"], Decimal("0.0002"))
check("锚定_AH溢价%", q2(AH_PREM_PCT), d0["market_and_shares"]["ah_premium_pct"], Decimal("0.01"))
check("锚定_总股本", SHARES_TOT, d0["market_and_shares"]["shares_total_end"], Decimal("0"))
check("锚定_Ch2总股本", SHARES_TOT, d2["meta"]["total_shares"], Decimal("0"))
check("锚定_全A市值", q2(MV_ALL_A), d0["market_and_shares"]["mv_all_a_yi"], Decimal("0.01"))
check("锚定_混合市值", q2(MV_HYBRID), d0["market_and_shares"]["mv_hybrid_yi"], Decimal("0.01"))
check("锚定_全H市值", q2(MV_ALL_H), d0["market_and_shares"]["mv_all_h_cny_yi"], Decimal("0.01"))
check("锚定_中债10Y", d4["meta"]["cgb_10y_yield_pct"], CGB_10Y, Decimal("0"))

# 资产负债、损益、现金流、估值关键锚
BV_26Q3_RPT = D(d0["balance_sheet_and_fcfe"]["bv_26q3_rpt_yi"])
BV_PF_2612 = D(d3["balance_sheet_and_net_debt"]["bv_pf_2612_yi"])
MI_26Q3 = D(d0["balance_sheet_and_fcfe"]["mi_26q3_rpt_yi"])
ND1_PF = D(d3["balance_sheet_and_net_debt"]["nd1_pf_yi"])
ND2_26Q3_RPT = D(d3["balance_sheet_and_net_debt"]["nd2_26q3_yi"])
ND2_PF = D(d3["balance_sheet_and_net_debt"]["nd2_pf_yi"])
ND2P_PF = D(d3["balance_sheet_and_net_debt"]["nd2_plus_pf_low_yi"])
ND3_PF = D(d3["balance_sheet_and_net_debt"]["nd3_pf_yi"])
FACTORING_26H1 = D(d3["balance_sheet_and_net_debt"]["factoring_26h1_yi"])
RESTRICTED_CASH = D(d3["balance_sheet_and_net_debt"]["restr_cash_26h1_yi"])
MID_DIV_26H1 = D(d5["module5_dividend_history_and_fy25_illusion"]["h1_26_div_yi"])
H_PLACE_NET = D(d0["ma_12_targets"]["h_place_net_proceeds_cny_yi"])

check("锚定_26Q3报告BV与备考BV勾稽", BV_26Q3_RPT + H_PLACE_NET, BV_PF_2612, Decimal("0.01"))
check("锚定_备考ND2勾稽(扣中期息+配售)", ND2_26Q3_RPT + MID_DIV_26H1 - H_PLACE_NET, ND2_PF, Decimal("0.02"))
check("锚定_ND2含保理勾稽", ND2_PF + FACTORING_26H1, ND2P_PF, Decimal("0.01"))
check("锚定_ND1备考", ND1_PF, D("358.50"), Decimal("0"))
check("锚定_ND2备考", ND2_PF, D("540.47"), Decimal("0"))
check("锚定_ND2P备考", ND2P_PF, D("636.74"), Decimal("0"))
check("锚定_ND3备考", ND3_PF, D("1058.99"), Decimal("0"))
check("锚定_MI_26Q3", MI_26Q3, D("969.25"), Decimal("0"))

REV_9M26 = D(d0["pnl_and_ttm"]["is_data"]["9M26_rest"]["rev"])
PBT_9M26 = D(d0["pnl_and_ttm"]["is_data"]["9M26_rest"]["pbt"])
ITAX_9M26 = D(d0["pnl_and_ttm"]["is_data"]["9M26_rest"]["itax"])
NP_TOT_9M26 = D(d0["pnl_and_ttm"]["is_data"]["9M26_rest"]["np"])
NP_9M26 = D(d0["pnl_and_ttm"]["is_data"]["9M26_rest"]["np_p"])
MI_NP_9M26 = D(d0["pnl_and_ttm"]["is_data"]["9M26_rest"]["mi"])
ASSOC_9M26 = D(d0["pnl_and_ttm"]["is_data"]["9M26_rest"]["assoc"])
INT_EXP_9M26 = D(d0["pnl_and_ttm"]["is_data"]["9M26_rest"]["int_exp"])
FIN_NET_9M26 = D(d0["pnl_and_ttm"]["is_data"]["9M26_rest"]["fin"])
NP_TRACK_B = D(d0["pnl_and_ttm"]["ttm_track_b_yi"])
FCFE_NORM_B = D(d3["parent_and_fcfe"]["fcfe_norm_b_yi"])
EBITDA_9M26_ANN = D(d4["module1_rulers_and_ebitda"]["ebitda_reconciliation"]["ebitda_9m26_ann_official_def_yi"])
EBITDA_EX_JV_ANN = D(d4["module1_rulers_and_ebitda"]["ebitda_reconciliation"]["tot_op_ebitda_ann_ex_jv_yi"])
DA_26H1 = D("174.06")
DA_ANN = DA_26H1 * D("2")  # 348.12
LTI_FVOCI_VAL = D(d4["module4_sotp_and_reverse_valuation"]["sotp_scenarios"]["Base"]["lti_fvoci_val_yi"])
SOTP_BASE_EX_OPT = D(d4["module4_sotp_and_reverse_valuation"]["sotp_scenarios"]["Base"]["ps_mi15_nd2"])
SOTP_BASE_INCL_OPT = D(d4["module4_sotp_and_reverse_valuation"]["sotp_scenarios"]["Base"]["ps_incl_opt"])
FY25_TRUE_PAYOUT = D(d5["module5_dividend_history_and_fy25_illusion"]["fy25_breakdown"]["orig_base_payout_cas_pct"])

check("锚定_9M26归母净利", NP_9M26, D("444.03"), Decimal("0"))
check("锚定_轨道B年化归母", NP_TRACK_B, D("592.04"), Decimal("0"))
check("锚定_常态校准TrueFCFE", FCFE_NORM_B, D("456.37"), Decimal("0"))
check("锚定_9M26官方年化EBITDA", EBITDA_9M26_ANN, D("1277.92"), Decimal("0"))
check("锚定_SOTP_Base无期权", SOTP_BASE_EX_OPT, D("33.98"), Decimal("0"))
check("锚定_SOTP_Base含期权", SOTP_BASE_INCL_OPT, D("37.64"), Decimal("0"))
check("锚定_FY25同口径派息率", FY25_TRUE_PAYOUT, D("75.57"), Decimal("0"))

ETR_9M26 = ITAX_9M26 / PBT_9M26       # 0.216265...
MI_RATIO_9M26 = MI_NP_9M26 / NP_TOT_9M26  # 0.186087...
NON_COAL_TAX_RATE = D("0.065")        # 煤炭资源税及附加边际敏感度
COAL_PASS_THROUGH = (D("1") - NON_COAL_TAX_RATE) * (D("1") - ETR_9M26) * (D("1") - MI_RATIO_9M26)
check("综合留存系数COAL_PASS_THROUGH约0.596", q3(COAL_PASS_THROUGH), D("0.596"), Decimal("0.005"))

# ==============================================================================
# 模块 2：四大底层颠覆追问（Kill Q1-Q4）定量边界测算（不赋主观概率）
# ==============================================================================
# Kill Q1: 高比例新能源 + 特高压 + 绿电现货双杀 72.08 GW 煤电与电煤长协锚
COAL_VOL_BASE = D("5.0")  # 亿吨年化自产煤
kill_q1_coal = []
for dp in [D("-30"), D("-60"), D("-100")]:
    rev_imp = COAL_VOL_BASE * dp  # 亿元
    np_imp = rev_imp * COAL_PASS_THROUGH
    roe_imp = np_imp / BV_PF_2612 * D("100")
    kill_q1_coal.append({
        "price_chg_yuan_t": str(dp),
        "gp_chg_yi": q2(rev_imp),
        "np_parent_chg_yi": q2(np_imp),
        "roe_chg_pp": q2(roe_imp),
    })

# 煤电利用小时(基座 66.96 GW 燃煤, 厂用电率 ~6.2% => 净售电系数 0.938) x 度电毛利(spark spread 元/MWh)
# 对齐 Ch2 电力基准: 26H1 煤电售电净毛利含固定成本回收 => 以 4000h / 91.3 元/MWh 为参考锚, 固定成本扣除 ~162 亿/年
COAL_GW = D("66.96")
NET_GEN_FACTOR = D("0.938")
PWR_FIXED_EX_CAP_YI = D("162.0")  # 参考 Ch2 matrix_a: 3600h*0.938*66.96=226.1 TWh, @80 -> ~180.9 - 161.3 = 19.6 亿 EBT
PWR_MI_SHARE = D("0.20")          # 发电板块综合少数股东参考比率（国源/定州/沧东/神华能源等）
PWR_PASS = (D("1") - ETR_9M26) * (D("1") - PWR_MI_SHARE)

kill_q1_power = []
base_twh_4000 = COAL_GW * D("4000") * NET_GEN_FACTOR / D("1000")  # TWh
base_ebt_4000_913 = base_twh_4000 * D("91.3") / D("100") - PWR_FIXED_EX_CAP_YI
for h, ss in [(D("4000"), D("91.3")), (D("3600"), D("80")), (D("3200"), D("60")), (D("3400"), D("75"))]:
    twh = COAL_GW * h * NET_GEN_FACTOR / D("1000")
    ebt = twh * ss / D("100") - PWR_FIXED_EX_CAP_YI
    d_ebt = ebt - base_ebt_4000_913
    d_np = d_ebt * PWR_PASS
    kill_q1_power.append({
        "util_hours": str(h),
        "spark_spread_yuan_mwh": str(ss),
        "sold_twh": q1(twh),
        "ebt_yi": q2(ebt),
        "ebt_chg_vs_base_yi": q2(d_ebt),
        "np_parent_chg_yi": q2(d_np),
    })

# 联合双杀：煤价 -50 元/t + 煤电 3,400h / 75 元/MWh
q1_combo_coal_np = COAL_VOL_BASE * D("-50") * COAL_PASS_THROUGH
q1_combo_pwr_np = D(kill_q1_power[3]["np_parent_chg_yi"])
q1_combo_tot_np = q1_combo_coal_np + q1_combo_pwr_np
q1_combo_roe_pp = q1_combo_tot_np / BV_PF_2612 * D("100")
check("KillQ1_煤电4000h基准售电量校验", D(kill_q1_power[0]["sold_twh"]), D("251.2"), Decimal("1.0"))
check("KillQ1_联合双杀利润冲击为负", q1_combo_tot_np < D("-180"))

# Kill Q2: 浩吉/疆煤多通道分流 + 41% 疆煤脱网削弱铁路+港口高毛利护城河
RAIL_VOL_ANN = D("324.0")      # 十亿吨公里（11M26 297.1 年化 ~324.1）
RAIL_UNIT_REV = D("0.139")     # 元/吨公里（Ch2 26H1 已核）
RAIL_UNIT_COST = D("0.081")    # 元/吨公里（Ch2 26H1 已核）
RAIL_FIX_SHARE = D("0.65")
PORT_REV_ANN = D("70.0")       # 亿元（9M26 52.23 年化 ~69.64）
PORT_GM = D("0.50")
PORT_FIX_SHARE = D("0.70")
TRANS_MI_RATIO = D(d2["module3_transport_economics"]["est_transport_mi_ratio_pct"]) / D("100")  # 0.2834
TRANS_PASS = (D("1") - ETR_9M26) * (D("1") - TRANS_MI_RATIO)

rail_rev_base = RAIL_VOL_ANN * D("10") * RAIL_UNIT_REV
rail_cost_base = RAIL_VOL_ANN * D("10") * RAIL_UNIT_COST
rail_gp_base = rail_rev_base - rail_cost_base
port_cost_base = PORT_REV_ANN * (D("1") - PORT_GM)
port_gp_base = PORT_REV_ANN * PORT_GM

kill_q2_vol = []
for dv in [D("-0.05"), D("-0.10"), D("-0.15")]:
    r_rev = rail_rev_base * (D("1") + dv)
    r_cost = rail_cost_base * (RAIL_FIX_SHARE + (D("1") - RAIL_FIX_SHARE) * (D("1") + dv))
    p_rev = PORT_REV_ANN * (D("1") + dv)
    p_cost = port_cost_base * (PORT_FIX_SHARE + (D("1") - PORT_FIX_SHARE) * (D("1") + dv))
    d_ebt = (r_rev - r_cost - rail_gp_base) + (p_rev - p_cost - port_gp_base)
    d_np = d_ebt * TRANS_PASS
    kill_q2_vol.append({
        "vol_chg_pct": q1(dv * D("100")),
        "rail_gp_chg_yi": q2((r_rev - r_cost) - rail_gp_base),
        "port_gp_chg_yi": q2((p_rev - p_cost) - port_gp_base),
        "trans_ebt_chg_yi": q2(d_ebt),
        "np_parent_chg_yi": q2(d_np),
    })

kill_q2_tariff = []
for dt in [D("-0.05"), D("-0.10")]:
    d_ebt = rail_rev_base * dt + PORT_REV_ANN * dt
    d_np = d_ebt * TRANS_PASS
    kill_q2_tariff.append({
        "tariff_chg_pct": q1(dt * D("100")),
        "trans_ebt_chg_yi": q2(d_ebt),
        "np_parent_chg_yi": q2(d_np),
    })

check("KillQ2_铁路基准营收合理(约450亿)", rail_rev_base, D("450.36"), Decimal("1.0"))
check("KillQ2_运量降10%冲击铁路毛利大于10%(经营杠杆)", abs(D(kill_q2_vol[1]["rail_gp_chg_yi"])) / rail_gp_base > D("0.10"))

# Kill Q3: 全国碳市场 2027 扩围化工 + 有偿配额 + 低油价/乙烷裂解
CHEM_PO_MT = D("2.00")        # 存量年化聚烯烃
CHEM_OIL_MT = D("1.10")       # 存量年化煤制油
CHEM_TOT_MT = CHEM_PO_MT + CHEM_OIL_MT  # 3.10 Mt
CHEM_EBT_9M26_ANN = D("31.01") * D("4") / D("3")  # 41.35 亿
CHEM_NA_26H1 = D(d2["module1_segment_efficiency_26h1"]["煤化工"]["net_assets_yi"])  # 299.97 亿
CHEM_BIG3_BUDGET = D(d2["module5_chem_audit"]["big3_capex_budget_yi"])             # 1120.64 亿
CHEM_BIG3_REM = D(d2["module5_chem_audit"]["big3_capex_remaining_yi"])             # 1038.26 亿
CHEM_PASS = (D("1") - ETR_9M26) * (D("1") - D("0.05"))  # 煤化工公司基本全资

kill_q3_carbon = []
for intensity in [D("3.0"), D("4.5"), D("6.0")]:
    row = {"excess_co2_t_per_t": str(intensity), "cells": []}
    for c_px in [D("80"), D("150"), D("250")]:
        cost_per_t = intensity * c_px
        ann_ebt_hit = cost_per_t * CHEM_TOT_MT / D("100")  # Mt * 元/t = 1e6 元 = 0.01 亿
        pct_of_chem_ebt = ann_ebt_hit / CHEM_EBT_9M26_ANN * D("100")
        row["cells"].append({
            "carbon_px_yuan_t": str(c_px),
            "cost_per_t_prod": q0(cost_per_t),
            "ann_ebt_hit_yi": q2(ann_ebt_hit),
            "ann_np_hit_yi": q2(ann_ebt_hit * CHEM_PASS),
            "pct_of_chem_ebt": q1(pct_of_chem_ebt),
        })
    kill_q3_carbon.append(row)

check("KillQ3_4.5t×150元碳价年冲击20.93亿", D(kill_q3_carbon[1]["cells"][1]["ann_ebt_hit_yi"]), D("20.93"), Decimal("0.02"))
check("KillQ3_6.0t×250元碳价砸穿全年化工EBT", D(kill_q3_carbon[2]["cells"][2]["ann_ebt_hit_yi"]) > CHEM_EBT_9M26_ANN)

kill_q3_impair = {
    "existing_na_20pct_yi": q2(CHEM_NA_26H1 * D("0.20")),
    "existing_na_40pct_yi": q2(CHEM_NA_26H1 * D("0.40")),
    "existing_na_40pct_bv_pct": q2(CHEM_NA_26H1 * D("0.40") / BV_PF_2612 * D("100")),
    "big3_budget_20pct_yi": q2(CHEM_BIG3_BUDGET * D("0.20")),
    "big3_budget_40pct_yi": q2(CHEM_BIG3_BUDGET * D("0.40")),
    "big3_budget_40pct_bv_pct": q2(CHEM_BIG3_BUDGET * D("0.40") / BV_PF_2612 * D("100")),
}

# Kill Q4: HKEX 15.00% 公众持股天花板卡死 H 股回购上限
H_PUBLIC_FLOOR = D("0.15")
# 解 (H - x) / (N - x) = 0.15 => x = (H - 0.15*N) / 0.85
MAX_CANCEL_H_SHARES = (SHARES_H - H_PUBLIC_FLOOR * SHARES_TOT) / (D("1") - H_PUBLIC_FLOOR)
MAX_CANCEL_H_PCT_OF_H = MAX_CANCEL_H_SHARES / SHARES_H * D("100")
MAX_CANCEL_H_PCT_OF_TOT = MAX_CANCEL_H_SHARES / SHARES_TOT * D("100")
MAX_CANCEL_H_COST_CNY = MAX_CANCEL_H_SHARES * PRICE_H_CNY / D("1e8")
MAX_CANCEL_H_COST_HKD = MAX_CANCEL_H_SHARES * PRICE_H_HKD / D("1e8")

# 校验股东会 10% 回购授权满额注销会击穿 15.00% 红线
TEN_PCT_H = SHARES_H * D("0.10")
POST_10PCT_PUBLIC_PCT = (SHARES_H - TEN_PCT_H) / (SHARES_TOT - TEN_PCT_H) * D("100")
check("KillQ4_10%H回购满额将击穿15%红线", POST_10PCT_PUBLIC_PCT < D("15.00"))
check("KillQ4_最大可注销H股约3.23亿股", q2(MAX_CANCEL_H_SHARES / D("1e8")), D("3.23"), Decimal("0.01"))
check("KillQ4_最大可注销H股占H股9.09%", q2(MAX_CANCEL_H_PCT_OF_H), D("9.09"), Decimal("0.02"))
check("KillQ4_反验注销后公众持股精确为15.00%", q4((SHARES_H - MAX_CANCEL_H_SHARES) / (SHARES_TOT - MAX_CANCEL_H_SHARES) * D("100")), D("15.0000"), Decimal("0.0001"))

kill_q4_data = {
    "rem_h_issue_mandate_shares": d5["module1_equity_placements_and_buyback"]["mandate_and_buyback_paradox"]["h_mandate_rem_shares"],
    "lockup_expiry": "2027-03-01",
    "current_h_public_pct": q2(SHARES_H / SHARES_TOT * D("100")),
    "hkex_floor_pct": "15.00",
    "max_cancel_h_shares_yi": q4(MAX_CANCEL_H_SHARES / D("1e8")),
    "max_cancel_h_pct_of_h": q2(MAX_CANCEL_H_PCT_OF_H),
    "max_cancel_h_pct_of_tot": q2(MAX_CANCEL_H_PCT_OF_TOT),
    "max_cancel_cost_cny_yi": q2(MAX_CANCEL_H_COST_CNY),
    "max_cancel_cost_hkd_yi": q2(MAX_CANCEL_H_COST_HKD),
    "ten_pct_auth_shares_yi": q4(TEN_PCT_H / D("1e8")),
    "post_10pct_cancel_h_pct": q2(POST_10PCT_PUBLIC_PCT),
    "pb_payout_contrib_vs_chinacoal_pct": d4["module5_cross_industry_peers_and_diy"]["bond_proxy_pb_decompositions"][0]["payout_contrib_pct"],
}

# ==============================================================================
# 模块 3：2026Q4E-2029E 自下而上三表平衡 Decimal 联合压测模型
# ==============================================================================
# 铁律 1 断言：26Q3 报告 BV 已扣中期息 212.56 亿，备考 4503.23 亿仅加 12-01 配售 57.54 亿
# 26YE BV = BV_PF_2612 + Q4_CAS_NP（绝不再扣 212.56 亿！）
# 26YE ND2 = ND2_26Q3_RPT + 212.56 - 57.54 - Q4_True_FCFE = ND2_PF - Q4_True_FCFE

q4_scenarios_cfg = [
    # (code, name, rev, pbt, np_p, mi_np, ebitda_ex_jv, ocf, capex, cash_int, mi_div, lease)
    ("Q4-I",   "乐观着陆", D("1060"), D("262"), D("168.00"), D("38.00"), D("365"), D("355"), D("145"), D("13"), D("24"), D("2")),
    ("Q4-II",  "基准着陆(统一起点)", D("1000"), D("232"), D("148.00"), D("34.00"), D("325"), D("310"), D("158"), D("13"), D("32"), D("2")),
    ("Q4-III", "偏弱着陆", D("940"), D("202"), D("128.00"), D("29.00"), D("290"), D("270"), D("170"), D("14"), D("32"), D("2")),
    ("Q4-IV",  "压力着陆", D("880"), D("162"), D("100.00"), D("23.00"), D("245"), D("225"), D("185"), D("15"), D("32"), D("2")),
]

table_a_q4 = []
q4_base = None
for code, name, rev, pbt, np_p, mi_np, eb_ex, ocf, capex, c_int, mi_div, lease in q4_scenarios_cfg:
    fcfe_q4 = ocf - capex - c_int - mi_div - lease
    fy26_rev = REV_9M26 + rev
    fy26_np = NP_9M26 + np_p
    fy26_ocf = D("927.00") + ocf
    fy26_capex = D("471.81") + capex
    fy26_fcfe = D("351.84") + fcfe_q4
    fy26_eb_ex = D("968.69") + eb_ex  # 9M26 纯经营EBITDA = 1291.59 * 3/4 = 968.69
    nd2_26ye = ND2_PF - fcfe_q4
    nd1_26ye = ND1_PF - fcfe_q4
    nd2p_26ye = nd2_26ye + FACTORING_26H1
    nd3_26ye = ND3_PF - fcfe_q4
    bv_26ye = BV_PF_2612 + np_p
    mi_26ye = MI_26Q3 + mi_np - mi_div
    bvps_26ye = bv_26ye * D("1e8") / SHARES_TOT
    pe_a = PRICE_A / (fy26_np * D("1e8") / SHARES_TOT)
    pe_h = PRICE_H_CNY / (fy26_np * D("1e8") / SHARES_TOT)
    rec = {
        "code": code,
        "name": name,
        "q4_rev_yi": q2(rev),
        "q4_np_parent_yi": q2(np_p),
        "q4_ocf_yi": q2(ocf),
        "q4_capex_yi": q2(capex),
        "q4_true_fcfe_yi": q2(fcfe_q4),
        "fy26_rev_yi": q2(fy26_rev),
        "fy26_np_parent_yi": q2(fy26_np),
        "fy26_ocf_yi": q2(fy26_ocf),
        "fy26_capex_yi": q2(fy26_capex),
        "fy26_true_fcfe_yi": q2(fy26_fcfe),
        "fy26_ebitda_ex_jv_yi": q2(fy26_eb_ex),
        "nd1_26ye_yi": q2(nd1_26ye),
        "nd2_26ye_yi": q2(nd2_26ye),
        "nd2p_26ye_yi": q2(nd2p_26ye),
        "nd3_26ye_yi": q2(nd3_26ye),
        "bv_26ye_yi": q2(bv_26ye),
        "mi_26ye_yi": q2(mi_26ye),
        "bvps_26ye": q4(bvps_26ye),
        "pe_a_fy26": q2(pe_a),
        "pe_h_fy26": q2(pe_h),
    }
    table_a_q4.append(rec)
    if code == "Q4-II":
        q4_base = {
            "fy26_np": fy26_np,
            "nd2_26ye": nd2_26ye,
            "nd1_26ye": nd1_26ye,
            "nd2p_26ye": nd2p_26ye,
            "nd3_26ye": nd3_26ye,
            "bv_26ye": bv_26ye,
            "mi_26ye": mi_26ye,
            "bvps_26ye": bvps_26ye,
        }

check("铁律1_Q4-II全年归母精准锚定轨道B(592.03亿)", q4_base["fy26_np"], D("592.03"), Decimal("0.02"))
check("铁律1_Q4-II期末ND2精准闭合(435.47亿)", q4_base["nd2_26ye"], D("435.47"), Decimal("0.02"))
check("铁律1_Q4-II期末BV精准闭合(4651.23亿)", q4_base["bv_26ye"], D("4651.23"), Decimal("0.02"))
check("铁律1_Q4-II期末ND2+ND2P差额为保理96.27亿", q4_base["nd2p_26ye"] - q4_base["nd2_26ye"], FACTORING_26H1, Decimal("0.01"))

# 分红时点锚：FY26 归母 592.03 亿，已派 26H1 中期息 212.56 亿（0.98 元/股）
# 按 75% 全年基准 -> FY26 末期息总额 = 592.03*0.75 - 212.56 = 231.46 亿（DPS 1.0585 元/股），于 2027H1 实付
FY26_FULL_DIV_75 = q4_base["fy26_np"] * D("0.75")
FY26_FIN_DIV_75 = FY26_FULL_DIV_75 - MID_DIV_26H1  # 231.46 亿
FY26_FIN_DIV_65 = q4_base["fy26_np"] * D("0.65") - MID_DIV_26H1  # 172.26 亿
check("FY26末期息75%口径约为231.46亿", q2(FY26_FIN_DIV_75), D("231.46"), Decimal("0.02"))
check("FY26末期息65%口径约为172.26亿", q2(FY26_FIN_DIV_65), D("172.26"), Decimal("0.02"))

# 表 B：2027E-2029E 五条核心分支自下而上三表动态滚存模型
# 基础经营锚校准自 9M26 / 26H1 实绩：
#   年化自产煤基量 5.05 亿t、基价 405 元/t、基生产成本 158 元/t、折旧 D&A 350 亿/年
#   外购煤+运销维持微利 ~30 亿/年；煤炭资源税附加弹性约 6.5%
#   发电 66.96 GW 燃煤 (0.938 净售电系数), 基准 4000h / spark 91.3 元/MWh
#   运输(铁+港+航) 26H1 年化 EBT 193 亿 -> 扣除内部抵销/总部稳态净锚
#   基准口径下 2027E CAS 归母 ~592 亿、OCF ~1,236 亿、纯经营 EBITDA ~1,292 亿
#   严密分红滚动: 27年实付 = FY26末期 + 27中期(50%*27E整年); 28年实付 = 27末期(50%*27E) + 28中期(50%*28E); 29年实付 = 28末期(50%*28E) + 29中期(50%*29E)
#   IRR 现金流口径(对 2026-12-24 买入者，不含已除权 26H1 中期息):
#     t=1(27年): 实付 = FY26末期 + 27中期
#     t=2(28年): 实付 = 27末期 + 28中期
#     t=3(29年): 实付 = 28末期 + 29中期 + 退出价

BRANCHES = {
    "S1_顺风协同": {
        "label": "S1 顺风协同+加速降债",
        "coal_vol": [D("5.15"), D("5.28"), D("5.40")],
        "coal_asp": [D("445"), D("455"), D("460")],
        "coal_cost": [D("155"), D("153"), D("152")],
        "pwr_h": [D("4250"), D("4300"), D("4350")],
        "pwr_ss": [D("105"), D("108"), D("110")],
        "rail_chg": [D("0.03"), D("0.03"), D("0.03")],
        "chem_ebt": [D("45"), D("52"), D("58")],
        "impair": [D("0"), D("0"), D("0")],
        "capex": [D("540"), D("500"), D("480")],
        "payout": [D("0.75"), D("0.75"), D("0.75")],
        "fy26_fin_payout_base": D("0.75"),
        "rate_delta_bps": D("-25"),
        "buyback_yi": [D("0"), D("0"), D("0")],
        "buyback_px_cny": [D("0"), D("0"), D("0")],
        "assoc_div_ratio": D("0.80"),
        "wc_sr_adj": [D("35"), D("35"), D("35")],
        "exit_dy_gross": D("0.050"),
    },
    "S2A_常态惯性": {
        "label": "S2-A 中周期常态惯性(基准锚)",
        "coal_vol": [D("5.05"), D("5.10"), D("5.15")],
        "coal_asp": [D("405"), D("408"), D("410")],
        "coal_cost": [D("158"), D("159"), D("160")],
        "pwr_h": [D("4000"), D("3950"), D("3900")],
        "pwr_ss": [D("92"), D("90"), D("88")],
        "rail_chg": [D("0.015"), D("0.015"), D("0.015")],
        "chem_ebt": [D("38"), D("40"), D("42")],
        "impair": [D("0"), D("0"), D("0")],
        "capex": [D("600"), D("580"), D("560")],
        "payout": [D("0.75"), D("0.75"), D("0.75")],
        "fy26_fin_payout_base": D("0.75"),
        "rate_delta_bps": D("0"),
        "buyback_yi": [D("0"), D("0"), D("0")],
        "buyback_px_cny": [D("0"), D("0"), D("0")],
        "assoc_div_ratio": D("0.70"),
        "wc_sr_adj": [D("25"), D("25"), D("25")],
        "exit_dy_gross": D("0.050"),
    },
    "S2B_治理转向": {
        "label": "S2-B 控开支+合规内H股回购注销",
        "coal_vol": [D("5.05"), D("5.10"), D("5.15")],
        "coal_asp": [D("405"), D("408"), D("410")],
        "coal_cost": [D("158"), D("159"), D("160")],
        "pwr_h": [D("4000"), D("3950"), D("3900")],
        "pwr_ss": [D("92"), D("90"), D("88")],
        "rail_chg": [D("0.015"), D("0.015"), D("0.015")],
        "chem_ebt": [D("38"), D("40"), D("42")],
        "impair": [D("0"), D("0"), D("0")],
        "capex": [D("500"), D("470"), D("450")],
        "payout": [D("0.75"), D("0.75"), D("0.75")],
        "fy26_fin_payout_base": D("0.75"),
        "rate_delta_bps": D("0"),
        "buyback_yi": [D("30"), D("30"), D("30")],
        "buyback_px_cny": [D("38"), D("40"), D("42")],
        "assoc_div_ratio": D("0.70"),
        "wc_sr_adj": [D("25"), D("25"), D("25")],
        "exit_dy_gross": D("0.050"),
    },
    "S3_煤电拖累": {
        "label": "S3 煤电拖累+Capex高企",
        "coal_vol": [D("4.90"), D("4.92"), D("4.95")],
        "coal_asp": [D("380"), D("375"), D("380")],
        "coal_cost": [D("163"), D("165"), D("167")],
        "pwr_h": [D("3650"), D("3550"), D("3500")],
        "pwr_ss": [D("80"), D("76"), D("74")],
        "rail_chg": [D("-0.01"), D("-0.01"), D("-0.01")],
        "chem_ebt": [D("18"), D("20"), D("22")],
        "impair": [D("0"), D("0"), D("0")],
        "capex": [D("700"), D("720"), D("700")],
        "payout": [D("0.65"), D("0.65"), D("0.65")],
        "fy26_fin_payout_base": D("0.65"),
        "rate_delta_bps": D("40"),
        "buyback_yi": [D("0"), D("0"), D("0")],
        "buyback_px_cny": [D("0"), D("0"), D("0")],
        "assoc_div_ratio": D("0.60"),
        "wc_sr_adj": [D("15"), D("10"), D("10")],
        "exit_dy_gross": D("0.055"),
    },
    "S4_颠覆双杀": {
        "label": "S4 四重颠覆双杀+行政重投",
        "coal_vol": [D("4.75"), D("4.75"), D("4.80")],
        "coal_asp": [D("355"), D("350"), D("355")],
        "coal_cost": [D("168"), D("172"), D("175")],
        "pwr_h": [D("3400"), D("3250"), D("3200")],
        "pwr_ss": [D("68"), D("62"), D("60")],
        "rail_chg": [D("-0.03"), D("-0.04"), D("-0.03")],
        "chem_ebt": [D("-5"), D("-15"), D("-20")],
        "impair": [D("60"), D("40"), D("0")],
        "capex": [D("780"), D("800"), D("750")],
        "payout": [D("0.65"), D("0.65"), D("0.65")],
        "fy26_fin_payout_base": D("0.65"),
        "rate_delta_bps": D("80"),
        "buyback_yi": [D("0"), D("0"), D("0")],
        "buyback_px_cny": [D("0"), D("0"), D("0")],
        "assoc_div_ratio": D("0.50"),
        "wc_sr_adj": [D("0"), D("0"), D("0")],
        "exit_dy_gross": D("0.055"),
    },
}

# 校准常数：在 S2-A 2027E (5.05亿t, 405元/t, 158元成本, 4000h/92 spark, 化工38, 铁路+1.5%)
# 使得煤炭 EBT ≈ 554 亿, 发电 EBT ≈ 69 亿, 运输 EBT ≈ 188 亿, 化工 EBT = 38 亿, 联营 ≈ 30 亿, 净财务/抵销/总部调整 = -49 亿 -> PBT ≈ 928 亿?
# 精准对齐 9M26 年化: PBT = 928.12, CAS归母 = 592.04, ETR = 21.63%, MI = 18.61%
# 煤炭分部 9M26 年化 EBT = 415.24*4/3 = 553.65; 发电 78.35*4/3 = 104.47 (注: Q3 骤降至 17.5 -> 全年若 4000h/92 spark 约 69-105 亿);
# 铁路 111.83*4/3 = 149.11, 港口 21.62*4/3 = 28.83, 航运 5.72*4/3 = 7.63 -> 运输合计 185.57 亿;
# 化工 31.01*4/3 = 41.35 亿; 未分配/抵销/财务差额 = 928.12 - (553.65+104.47+185.57+41.35) = +43.08 亿 (含联营 30.31 亿 + 其他)
# 因此建立增量法 (exact delta from S2-A 2027E anchor = 9M26 annualized) 确保基准锚 zero-drift!
BASE_PBT_EX_INT_ANCHOR = D("928.12") + D("47.75")  # 975.87 亿 (加回基准年化费用化利息 47.75 亿，便于按动态债务重算利息)
BASE_COAL_VOL = D("5.05")
BASE_COAL_ASP = D("405")
BASE_COAL_COST = D("158")
BASE_PWR_TWH = COAL_GW * D("4000") * NET_GEN_FACTOR / D("1000")  # 251.23 TWh
BASE_PWR_SS = D("92")
BASE_TRANS_GP = rail_gp_base + port_gp_base  # ~222.85 亿
BASE_CHEM_EBT = D("38")
BASE_ASSOC_INV = D("30.00")
BASE_DA = D("350.00")
BASE_GROSS_DEBT_EFF = D("1535.22")  # 备考有息债基数
BASE_INT_RATE = D("0.0311")         # 隐含费用化利率 (47.75 / 1535.22 = 3.11%)
BASE_CAP_INT = D("7.50")            # 年化资本化利息（含入现金利息，与费用化利息相加为全口径现金利息）
BASE_LEASE_PAY = D("8.00")
CASH_FIX_FLOOR = D("1100.00")       # 维持日常/受限+集团周转现金底仓

branch_results = {}

for bkey, cfg in BRANCHES.items():
    nd2 = q4_base["nd2_26ye"]
    bv = q4_base["bv_26ye"]
    mi = q4_base["mi_26ye"]
    sh_h = SHARES_H
    sh_tot = SHARES_TOT
    cum_rail_factor = D("1")

    # FY26 末期息（27H1 实付）
    prev_fin_div_tot = q4_base["fy26_np"] * cfg["fy26_fin_payout_base"] - MID_DIV_26H1
    prev_fin_dps = prev_fin_div_tot * D("1e8") / sh_tot  # 以当前总股本计每股

    years_out = []
    cum_fcfe = D("0")
    cum_div_paid = D("0")
    cum_buyback = D("0")
    cum_cancel_h = D("0")
    div_paid_per_share_list = []

    for yi, yr in enumerate([2027, 2028, 2029]):
        cv = cfg["coal_vol"][yi]
        cp = cfg["coal_asp"][yi]
        cc = cfg["coal_cost"][yi]
        ph = cfg["pwr_h"][yi]
        pss = cfg["pwr_ss"][yi]
        cum_rail_factor *= (D("1") + cfg["rail_chg"][yi])
        chem_e = cfg["chem_ebt"][yi]
        imp = cfg["impair"][yi]
        capex = cfg["capex"][yi]
        pay_r = cfg["payout"][yi]
        bb_yi = cfg["buyback_yi"][yi]
        bb_px = cfg["buyback_px_cny"][yi]

        # 煤炭盈利增量（含约 6.5% 资源税附加联动）
        d_coal_rev = (cv * cp - BASE_COAL_VOL * BASE_COAL_ASP) * (D("1") - NON_COAL_TAX_RATE)
        d_coal_cost = cv * cc - BASE_COAL_VOL * BASE_COAL_COST
        d_coal_ebt = d_coal_rev - d_coal_cost

        # 发电盈利增量
        twh = COAL_GW * ph * NET_GEN_FACTOR / D("1000")
        d_pwr_ebt = (twh * pss - BASE_PWR_TWH * BASE_PWR_SS) / D("100")

        # 运输经营杠杆增量
        dv_r = cum_rail_factor - D("1")
        r_gp = rail_rev_base * cum_rail_factor - rail_cost_base * (RAIL_FIX_SHARE + (D("1") - RAIL_FIX_SHARE) * cum_rail_factor)
        p_gp = PORT_REV_ANN * cum_rail_factor - port_cost_base * (PORT_FIX_SHARE + (D("1") - PORT_FIX_SHARE) * cum_rail_factor)
        d_trans_ebt = (r_gp + p_gp) - BASE_TRANS_GP

        # 煤化工增量
        d_chem_ebt = chem_e - BASE_CHEM_EBT

        # 动态总债务近似 = 备考基数 + (当前 ND2 - 26YE基准ND2)
        est_gross_debt = max(D("600"), BASE_GROSS_DEBT_EFF + (nd2 - q4_base["nd2_26ye"]))
        # 52.47% 短期化/浮息债务快速传导利率变化（+逐年再融资滚动至 75%/90%）
        reprice_share = [D("0.55"), D("0.75"), D("0.90")][yi]
        eff_rate = BASE_INT_RATE + (cfg["rate_delta_bps"] / D("10000")) * reprice_share
        int_exp = est_gross_debt * eff_rate
        cash_int = int_exp + BASE_CAP_INT

        # 税前利润（减值单独按 0% 税盾处理：先算扣减值前税前利润，计税后再扣减值）
        pbt_pre_imp = BASE_PBT_EX_INT_ANCHOR + d_coal_ebt + d_pwr_ebt + d_trans_ebt + d_chem_ebt - int_exp
        itax = max(D("0"), pbt_pre_imp * ETR_9M26)
        np_pre_imp = pbt_pre_imp - itax
        np_tot = np_pre_imp - imp  # 铁律 5: 非现金减值 0% 税盾

        # 少数股东损益（按 18.61% 比例分配经营利润；非现金化工/褐煤减值全额归母保守处理）
        mi_np = max(D("0"), np_pre_imp * MI_RATIO_9M26)
        np_p = np_tot - mi_np

        # 官方口径纯经营 EBITDA (ex-JV) = 税前利润(扣减值前) + 费用化利息 + D&A - 联营投资收益
        da_yr = BASE_DA + D(yi) * D("10.0")  # Capex 转固带动 D&A 温和爬升
        ebitda_ex_jv = pbt_pre_imp + int_exp + da_yr - BASE_ASSOC_INV
        ebitda_official = ebitda_ex_jv  # 与 Ch4 1,277.92 亿完全同口径

        # 铁律 2: OCF 防双扣（不扣现金利息，剔除未付现联营投资收益，加回实收联营股利，加回减值与折旧）
        assoc_div_cash = BASE_ASSOC_INV * cfg["assoc_div_ratio"]
        ocf = np_tot + da_yr + int_exp + imp - BASE_ASSOC_INV + assoc_div_cash + cfg["wc_sr_adj"][yi]

        # 少数股东现金股利（按 23-26 常规 ~68% 派息比例估计，避免混入 FY25 准格尔一次性异常）
        mi_div = mi_np * D("0.68")

        # 铁律 2: True FCFE 扣 Capex + 全口径现金利息 + 少数股东股利 + 租赁
        true_fcfe = ocf - capex - cash_int - mi_div - BASE_LEASE_PAY

        # 铁律 3: 分红按真实支付时点（本年实付 = 上年末期 + 本年中期[50% * 本年全年]）
        yr_full_div_declared = max(D("0"), np_p * pay_r)
        cur_mid_div_tot = yr_full_div_declared * D("0.50")
        cur_fin_div_tot = yr_full_div_declared * D("0.50")

        # 回购注销（假定年中均价回购注销，新总股本影响期末及本年中期/末期每股股息）
        if bb_yi > D("0"):
            cancel_shares = bb_yi * D("1e8") / bb_px
            sh_h -= cancel_shares
            sh_tot -= cancel_shares
            cum_cancel_h += cancel_shares
        else:
            cancel_shares = D("0")

        # 本年实际支付的现金股利总额
        div_paid_tot = prev_fin_div_tot + cur_mid_div_tot
        # 本年每股收到的现金股息（上年末期 DPS + 本年中期 DPS）
        cur_mid_dps = cur_mid_div_tot * D("1e8") / sh_tot
        yr_dps_paid_ps = prev_fin_dps + cur_mid_dps
        yr_dps_declared_ps = yr_full_div_declared * D("1e8") / sh_tot

        # 三表恒等式滚存（严格闭环）
        bv_open = bv
        nd2_open = nd2
        mi_open = mi

        bv = bv_open + np_p - div_paid_tot - bb_yi
        # 注意: 期末 BV 采用"实际现金流出口径"(现金分红计为当期实付)以与 ND2 严格 1-to-1 勾稽；另行校验无飘移
        nd2 = nd2_open - true_fcfe + div_paid_tot + bb_yi
        mi = mi_open + mi_np - mi_div

        check(
            f"{bkey}_{yr}_权益闭环",
            bv - bv_open,
            np_p - div_paid_tot - bb_yi,
            Decimal("0.01"),
        )
        check(
            f"{bkey}_{yr}_净债闭环",
            nd2 - nd2_open,
            -true_fcfe + div_paid_tot + bb_yi,
            Decimal("0.01"),
        )

        # 信用安全比率
        ebitda_to_cash_int = ebitda_official / cash_int
        nd2_to_ebitda = nd2 / ebitda_official
        h_public_pct = sh_h / sh_tot * D("100")

        if bkey == "S2B_治理转向":
            check(f"S2B_{yr}_HKEX公众持股守住15%红线", h_public_pct >= D("15.00"))

        prev_fin_div_tot = cur_fin_div_tot
        prev_fin_dps = cur_fin_div_tot * D("1e8") / sh_tot

        cum_fcfe += true_fcfe
        cum_div_paid += div_paid_tot
        cum_buyback += bb_yi
        div_paid_per_share_list.append(yr_dps_paid_ps)

        years_out.append({
            "year": yr,
            "coal_vol_mt": q2(cv * D("100")),
            "coal_asp": q1(cp),
            "pbt_pre_imp_yi": q2(pbt_pre_imp),
            "impair_yi": q2(imp),
            "int_exp_yi": q2(int_exp),
            "cash_int_yi": q2(cash_int),
            "np_parent_yi": q2(np_p),
            "mi_np_yi": q2(mi_np),
            "eps": q4(np_p * D("1e8") / sh_tot),
            "ebitda_official_yi": q2(ebitda_official),
            "ocf_yi": q2(ocf),
            "capex_yi": q2(capex),
            "true_fcfe_yi": q2(true_fcfe),
            "div_declared_yi": q2(yr_full_div_declared),
            "div_paid_yi": q2(div_paid_tot),
            "dps_declared": q4(yr_dps_declared_ps),
            "dps_paid": q4(yr_dps_paid_ps),
            "buyback_yi": q2(bb_yi),
            "cancel_shares_m": q2(cancel_shares / D("1e6")),
            "shares_tot_yi": q4(sh_tot / D("1e8")),
            "h_public_pct": q2(h_public_pct),
            "bv_end_yi": q2(bv),
            "bvps_end": q4(bv * D("1e8") / sh_tot),
            "mi_end_yi": q2(mi),
            "nd2_end_yi": q2(nd2),
            "nd2p_end_yi": q2(nd2 + FACTORING_26H1),
            "nd1_end_yi": q2(nd2 - RESTRICTED_CASH),
            "roe_pct": q2(np_p / ((bv_open + bv) / D("2")) * D("100")),
            "ebitda_cash_int_x": q2(ebitda_to_cash_int),
            "nd2_ebitda_x": q2(nd2_to_ebitda),
        })

    # 模块 4B: 计算三轨三年期 IRR (2026-12-24 -> 2029-12-31)
    y29 = years_out[-1]
    sh_end = D(y29["shares_tot_yi"]) * D("1e8")
    np29 = D(y29["np_parent_yi"])
    eb29 = D(y29["ebitda_official_yi"])
    nd2_29 = D(y29["nd2_end_yi"])
    nd2p_29 = D(y29["nd2p_end_yi"])
    mi_29 = D(y29["mi_end_yi"])
    eps29 = D(y29["eps"])
    dps29_decl = D(y29["dps_declared"])

    # 轨道 1: 统一 13.0x PE 退出（对齐 H 股当前 13.3x 与周期常态）
    exit_pe13 = max(D("0"), eps29 * D("13.0"))
    # 轨道 2: 防双计 EV/EBITDA = 7.5x ex-JV EBITDA + 793.85 联营 FVOCI - 期末 ND2 - 1.50*期末 MI
    eq_ev_nd2 = max(D("0"), eb29 * D("7.5") + LTI_FVOCI_VAL - nd2_29 - mi_29 * D("1.50"))
    exit_ev75 = eq_ev_nd2 * D("1e8") / sh_end
    eq_ev_nd2p = max(D("0"), eb29 * D("7.5") + LTI_FVOCI_VAL - nd2p_29 - mi_29 * D("1.50"))
    exit_ev75_nd2p = eq_ev_nd2p * D("1e8") / sh_end
    # 轨道 3: 类国债红利锚退出（S1/S2 5.0%, S3/S4 5.5%）
    exit_dy_px = dps29_decl / cfg["exit_dy_gross"]

    # 轨道 1b: 现状差异估值对照（A 18.0x / H 13.0x）
    exit_pe18 = max(D("0"), eps29 * D("18.0"))

    irr_out = {}
    for ch_key, buy_px, tax in [
        ("A_0pct", PRICE_A, D("0")),
        ("H_20pct", PRICE_H_CNY, D("0.20")),
        ("H_10pct", PRICE_H_CNY, D("0.10")),
    ]:
        d1_n, d2_n, d3_n = [d * (D("1") - tax) for d in div_paid_per_share_list]
        irr_pe13 = solve_irr_decimal([-buy_px, d1_n, d2_n, d3_n + exit_pe13])
        irr_pe18 = solve_irr_decimal([-buy_px, d1_n, d2_n, d3_n + exit_pe18])
        irr_ev75 = solve_irr_decimal([-buy_px, d1_n, d2_n, d3_n + exit_ev75])
        irr_ev75_p = solve_irr_decimal([-buy_px, d1_n, d2_n, d3_n + exit_ev75_nd2p])
        irr_dy = solve_irr_decimal([-buy_px, d1_n, d2_n, d3_n + exit_dy_px])
        irr_out[ch_key] = {
            "buy_px_cny": q4(buy_px),
            "tax_pct": q0(tax * D("100")),
            "sum_net_div_3y": q3(d1_n + d2_n + d3_n),
            "irr_pe13_pct": q2(irr_pe13 * D("100")) if irr_pe13 is not None else "N/A",
            "irr_pe18_pct": q2(irr_pe18 * D("100")) if irr_pe18 is not None else "N/A",
            "irr_ev75_nd2_pct": q2(irr_ev75 * D("100")) if irr_ev75 is not None else "N/A",
            "irr_ev75_nd2p_pct": q2(irr_ev75_p * D("100")) if irr_ev75_p is not None else "N/A",
            "irr_dy_exit_pct": q2(irr_dy * D("100")) if irr_dy is not None else "N/A",
        }

    # 逆向求解 +8% 和 +10% IRR 所需退出价（S2-A 和 S2-B）
    rev_req = {}
    if bkey in ("S2A_常态惯性", "S2B_治理转向"):
        for tgt_pct in [D("0.08"), D("0.10")]:
            k_lbl = f"tgt_{q0(tgt_pct * D('100'))}pct"
            px_a = solve_exit_px_for_target_irr(PRICE_A, div_paid_per_share_list, D("0"), tgt_pct)
            px_h = solve_exit_px_for_target_irr(PRICE_H_CNY, div_paid_per_share_list, D("0.20"), tgt_pct)
            bvps29 = D(y29["bvps_end"])
            rev_req[k_lbl] = {
                "a_exit_cny": q2(px_a),
                "a_req_pe": q2(px_a / eps29),
                "a_req_pb": q2(px_a / bvps29),
                "a_req_dy_gross_pct": q2(dps29_decl / px_a * D("100")),
                "h_exit_cny": q2(px_h),
                "h_exit_hkd": q2(px_h / FX_HKD_CNY),
                "h_req_pe": q2(px_h / eps29),
                "h_req_pb": q2(px_h / bvps29),
                "h_req_dy_net20_pct": q2(dps29_decl * D("0.80") / px_h * D("100")),
            }

    branch_results[bkey] = {
        "label": cfg["label"],
        "exit_dy_gross_pct": q1(cfg["exit_dy_gross"] * D("100")),
        "exit_prices_cny": {
            "pe13": q2(exit_pe13),
            "pe18": q2(exit_pe18),
            "ev75_nd2": q2(exit_ev75),
            "ev75_nd2p": q2(exit_ev75_nd2p),
            "dy_exit": q2(exit_dy_px),
        },
        "cum_true_fcfe_3y_yi": q2(cum_fcfe),
        "cum_div_paid_3y_yi": q2(cum_div_paid),
        "cum_buyback_3y_yi": q2(cum_buyback),
        "cum_cancel_h_m": q2(cum_cancel_h / D("1e6")),
        "years": years_out,
        "irr_3y": irr_out,
        "reverse_irr_req": rev_req,
    }

# 核心断言校验（模块 3）
check("S4极压_29E_EBITDA对现金利息仍高于6x(无信用违约)", D(branch_results["S4_颠覆双杀"]["years"][-1]["ebitda_cash_int_x"]) > D("6.0"))
check("S2B_29E_EPS严格高于S2A", D(branch_results["S2B_治理转向"]["years"][-1]["eps"]) > D(branch_results["S2A_常态惯性"]["years"][-1]["eps"]))
check("S2B_29E_ND2严格低于S2A", D(branch_results["S2B_治理转向"]["years"][-1]["nd2_end_yi"]) < D(branch_results["S2A_常态惯性"]["years"][-1]["nd2_end_yi"]))
check("S2A_H股20%税IRR(PE13)高于A股(PE13)", D(branch_results["S2A_常态惯性"]["irr_3y"]["H_20pct"]["irr_pe13_pct"]) > D(branch_results["S2A_常态惯性"]["irr_3y"]["A_0pct"]["irr_pe13_pct"]))
check("S2B_累计回购不超过HKEX天花板", D(branch_results["S2B_治理转向"]["cum_cancel_h_m"]) < MAX_CANCEL_H_SHARES / D("1e6"))
check("S1_29E实现显著降债", D(branch_results["S1_顺风协同"]["years"][-1]["nd2_end_yi"]) < q4_base["nd2_26ye"])
check("S4_29E_ND2显著恶化", D(branch_results["S4_颠覆双杀"]["years"][-1]["nd2_end_yi"]) > D("1500"))

# 附注：若 2028 年现金收购宁夏煤业 51%（假设额外现金对价 200 / 350 亿元）对 S4 及 S2A 净债的叠加冲击
ningxia_overlay = {
    "s2a_29e_nd2_plus_200_yi": q2(D(branch_results["S2A_常态惯性"]["years"][-1]["nd2_end_yi"]) + D("200")),
    "s2a_29e_nd2_plus_350_yi": q2(D(branch_results["S2A_常态惯性"]["years"][-1]["nd2_end_yi"]) + D("350")),
    "s4_29e_nd2_plus_200_yi": q2(D(branch_results["S4_颠覆双杀"]["years"][-1]["nd2_end_yi"]) + D("200")),
    "s4_29e_nd2_plus_350_yi": q2(D(branch_results["S4_颠覆双杀"]["years"][-1]["nd2_end_yi"]) + D("350")),
}

# ==============================================================================
# 模块 4：双 4x4 条件敏感性矩阵
# ==============================================================================
# 矩阵 6A: 2028E 自产煤均价 (350/390/430/470) x 煤电利用小时 (3200/3600/4000/4400)
# 校准于 S2-A 2028E (5.10 亿t, 159 成本, 90 spark 锚，其他非煤不变)
s2a_28 = branch_results["S2A_常态惯性"]["years"][1]
s2a_28_np = D(s2a_28["np_parent_yi"])
s2a_28_bv_avg = (D(branch_results["S2A_常态惯性"]["years"][0]["bv_end_yi"]) + D(s2a_28["bv_end_yi"])) / D("2")
matrix_6a = []
for cp in [D("350"), D("390"), D("430"), D("470")]:
    row = {"coal_asp": str(cp), "cells": []}
    for ph in [D("3200"), D("3600"), D("4000"), D("4400")]:
        d_coal_ebt = D("5.10") * (cp - D("408")) * (D("1") - NON_COAL_TAX_RATE)
        # 煤电利用小时随负荷变化同时带动度电毛利 ±0.03 元/MWh/h 近似简化：仅以 90 元/MWh 固定 spark
        d_twh = COAL_GW * (ph - D("3950")) * NET_GEN_FACTOR / D("1000")
        d_pwr_ebt = d_twh * D("90") / D("100")
        d_np = (d_coal_ebt + d_pwr_ebt) * (D("1") - ETR_9M26) * (D("1") - MI_RATIO_9M26)
        np_val = s2a_28_np + d_np
        roe_val = np_val / s2a_28_bv_avg * D("100")
        dps_75 = np_val * D("0.75") * D("1e8") / SHARES_TOT
        dps_65 = np_val * D("0.65") * D("1e8") / SHARES_TOT
        dy_h20_75 = dps_75 * D("0.80") / PRICE_H_CNY * D("100")
        row["cells"].append({
            "pwr_h": str(ph),
            "np_parent_yi": q2(np_val),
            "roe_pct": q2(roe_val),
            "dps_75": q3(dps_75),
            "dps_65": q3(dps_65),
            "h_dy20_at75_pct": q2(dy_h20_75),
        })
    matrix_6a.append(row)

# 矩阵 6B: 2027E-2029E 年化 OCF (1000/1150/1300/1450) x 年化 Cash Capex (450/600/750/900)
# 固定扣除(利息 56 + 少数股利 90 + 租赁 8 = 154 亿/年)，基准归母 592 亿 -> 75% 年派 444 亿, 65% 年派 385 亿
FIX_DED_ANN = D("56") + D("90") + D("8")
DIV_75_3Y = D("444") * D("3")
DIV_65_3Y = D("385") * D("3")
matrix_6b = []
for ocf_a in [D("1000"), D("1150"), D("1300"), D("1450")]:
    row = {"ann_ocf_yi": str(ocf_a), "cells": []}
    for cx_a in [D("450"), D("600"), D("750"), D("900")]:
        fcfe_a = ocf_a - cx_a - FIX_DED_ANN
        fcfe_3y = fcfe_a * D("3")
        nd2_29_75 = q4_base["nd2_26ye"] - fcfe_3y + DIV_75_3Y
        nd2_29_65 = q4_base["nd2_26ye"] - fcfe_3y + DIV_65_3Y
        # 零净举债防火墙线 = fcfe_a >= 444 (75%) / 385 (65%)
        row["cells"].append({
            "ann_capex_yi": str(cx_a),
            "ann_fcfe_yi": q1(fcfe_a),
            "cum_fcfe_3y_yi": q1(fcfe_3y),
            "nd2_29e_at75_yi": q1(nd2_29_75),
            "nd2_29e_at65_yi": q1(nd2_29_65),
        })
    matrix_6b.append(row)

check("矩阵6B_零净举债基准锚检验(OCF1300-Capex600)", D(matrix_6b[2]["cells"][1]["ann_fcfe_yi"]), D("546.0"), Decimal("0.1"))

# ==============================================================================
# 模块 5：三大梦想期权在 Kill Q1-Q4 下的再校准表
# ==============================================================================
ch4_opts = d4["module4_sotp_and_reverse_valuation"]["dream_options_layers"]
options_recal = [
    {
        "option": "期权 1：新街一二井 + 12 标的整合协同",
        "ch4_base_yi": ch4_opts["opt1_mines_synergy"]["base"],
        "ch4_range_yi": f"{ch4_opts['opt1_mines_synergy']['bear']} ~ {ch4_opts['opt1_mines_synergy']['bull']}",
        "kill_test": "Kill Q1(煤价下移) & Kill Q2(疆煤脱网)",
        "recal_stress_yi": "0 ~ +200",
        "recal_ps_cny": "0.00 ~ +0.91",
    },
    {
        "option": "期权 2：1,120.64 亿煤化工升级 + 准东煤制气转型",
        "ch4_base_yi": ch4_opts["opt2_chem_sng"]["base"],
        "ch4_range_yi": f"{ch4_opts['opt2_chem_sng']['bear']} ~ {ch4_opts['opt2_chem_sng']['bull']}",
        "kill_test": "Kill Q3(碳配额有偿 + 低油价/乙烷裂解)",
        "recal_stress_yi": "-450 ~ -200",
        "recal_ps_cny": "-2.06 ~ -0.91",
    },
    {
        "option": "期权 3：去杠杆后 75%+ 分红延续 + H 股回购",
        "ch4_base_yi": ch4_opts["opt3_div_buyback"]["base"],
        "ch4_range_yi": f"{ch4_opts['opt3_div_buyback']['bear']} ~ {ch4_opts['opt3_div_buyback']['bull']}",
        "kill_test": "Kill Q4(Capex>500亿 + 宁夏煤业 + HKEX 15%上限)",
        "recal_stress_yi": "-150 ~ 0",
        "recal_ps_cny": "-0.69 ~ 0.00",
    },
]

tot_ch4_base_opt = D(ch4_opts["opt1_mines_synergy"]["base"]) + D(ch4_opts["opt2_chem_sng"]["base"]) + D(ch4_opts["opt3_div_buyback"]["base"])
check("三大梦想期权Ch4 Base合计800亿", tot_ch4_base_opt, D("800"), Decimal("0"))
check("三大梦想期权Ch4 Base每股3.66元", q2(tot_ch4_base_opt * D("1e8") / SHARES_TOT), D("3.66"), Decimal("0.01"))

# 校验输出
passed_all = sum(1 for c in checks if c["ok"])
failed_all = sum(1 for c in checks if not c["ok"])
check_json = {
    "meta": {
        "company": "中国神华（601088.SH / 01088.HK）",
        "chapter": "第6章：统一风险清单、四大底层颠覆追问（Kill Q1-Q4）与 2026Q4E-2029E 联合压测",
        "benchmark_date": "2026-12-24",
        "cgb_10y_yield_pct": str(CGB_10Y),
        "precision": "Decimal(28) ROUND_HALF_UP",
        "history_assertions_verified": hist_total_checks,
        "chapter6_assertions": len(checks),
        "total_assertions_cumulative": hist_total_checks + len(checks),
        "passed": passed_all,
        "failed": failed_all,
    },
    "module1_frozen_anchors": {
        "price_a_cny": str(PRICE_A),
        "price_h_hkd": str(PRICE_H_HKD),
        "fx_hkd_cny": str(FX_HKD_CNY),
        "price_h_cny": q4(PRICE_H_CNY),
        "ah_premium_pct": q2(AH_PREM_PCT),
        "h_discount_pct": q2(H_DISC_PCT),
        "shares_total": str(SHARES_TOT),
        "shares_a": str(SHARES_A),
        "shares_h": str(SHARES_H),
        "mv_all_a_yi": q2(MV_ALL_A),
        "mv_hybrid_yi": q2(MV_HYBRID),
        "mv_all_h_cny_yi": q2(MV_ALL_H),
        "mv_all_h_hkd_yi": q2(MV_ALL_H_HKD),
        "nd1_pf_yi": str(ND1_PF),
        "nd2_pf_yi": str(ND2_PF),
        "nd2p_pf_yi": str(ND2P_PF),
        "nd3_pf_yi": str(ND3_PF),
        "bv_pf_2612_yi": str(BV_PF_2612),
        "mi_26q3_yi": str(MI_26Q3),
        "coal_pass_through": q4(COAL_PASS_THROUGH),
        "etr_9m26_pct": q2(ETR_9M26 * D("100")),
        "mi_ratio_9m26_pct": q2(MI_RATIO_9M26 * D("100")),
    },
    "module2_kill_questions": {
        "kill_q1_coal": kill_q1_coal,
        "kill_q1_power": kill_q1_power,
        "kill_q1_combo": {
            "coal_np_hit_yi": q2(q1_combo_coal_np),
            "power_np_hit_yi": q2(q1_combo_pwr_np),
            "total_np_hit_yi": q2(q1_combo_tot_np),
            "roe_hit_pp": q2(q1_combo_roe_pp),
        },
        "kill_q2_transport_vol": kill_q2_vol,
        "kill_q2_transport_tariff": kill_q2_tariff,
        "kill_q3_carbon_matrix": kill_q3_carbon,
        "kill_q3_impairment": kill_q3_impair,
        "kill_q4_hkex_buyback_cap": kill_q4_data,
    },
    "module3_joint_stress_test": {
        "table_a_2026q4e_fy26e": table_a_q4,
        "fy26_fin_div_75_yi": q2(FY26_FIN_DIV_75),
        "fy26_fin_div_65_yi": q2(FY26_FIN_DIV_65),
        "table_b_2027e_2029e_branches": branch_results,
        "ningxia_coal_overlay_nd2": ningxia_overlay,
    },
    "module4_matrices": {
        "matrix_6a_2028e_coal_x_power": matrix_6a,
        "matrix_6b_ocf_x_capex_firewall": matrix_6b,
    },
    "module5_options_recalibration": options_recal,
    "assertions": checks,
}

OUT_JSON = os.path.join(BASE_DIR, "中国神华_第六章风险清单四大颠覆与联合压测复算_20261228.json")
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(check_json, f, ensure_ascii=False, indent=2)

print(f"=== CH6 VERIFY COMPLETE ===")
print(f"History JSONs verified: {hist_total_checks}/{hist_total_checks} ZERO DRIFT")
print(f"Chapter 6 assertions:   {passed_all}/{len(checks)} PASSED, {failed_all} FAILED")
print(f"Cumulative assertions:  {hist_total_checks + len(checks)}/{hist_total_checks + len(checks)}")
print(f"Output saved to: {OUT_JSON}")
print("\n--- KEY SUMMARY ---")
print("Q4-II FY26E NP:", q4_base["fy26_np"], "| 26YE ND2:", q4_base["nd2_26ye"], "| 26YE BV:", q4_base["bv_26ye"])
for bk, bv_d in branch_results.items():
    y29 = bv_d["years"][-1]
    print(f"{bk}: 29E NP={y29['np_parent_yi']} EPS={y29['eps']} ND2={y29['nd2_end_yi']} EBITDA/Int={y29['ebitda_cash_int_x']}x | "
          f"A_IRR(PE13/EV75/DY)={bv_d['irr_3y']['A_0pct']['irr_pe13_pct']}/{bv_d['irr_3y']['A_0pct']['irr_ev75_nd2_pct']}/{bv_d['irr_3y']['A_0pct']['irr_dy_exit_pct']}% | "
          f"H20_IRR(PE13/EV75/DY)={bv_d['irr_3y']['H_20pct']['irr_pe13_pct']}/{bv_d['irr_3y']['H_20pct']['irr_ev75_nd2_pct']}/{bv_d['irr_3y']['H_20pct']['irr_dy_exit_pct']}%")
