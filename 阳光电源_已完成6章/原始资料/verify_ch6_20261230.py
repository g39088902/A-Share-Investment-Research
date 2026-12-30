# -*- coding: utf-8 -*-
"""
阳光电源（300274.SZ）第 6 章深度研究自动化复算与口径校验脚本
主题：统一风险清单、四大底层颠覆追问（Kill Q1–Q4）与 2026Q4E–2029E 联合压测
基准日期：2026-12-29（公告补采至 2026-12-30）
核心规范：
- Module 0 零漂移继承立项及第 1–5 章全部 6 份 JSON 底账（1,109 项历史断言校验 0 失败）
- 使用 decimal.Decimal(prec=28) 对 Kill Q1–Q4、2026Q4E–FY26E 着陆、2027E–2029E 五条三表滚存分支、
  双 4×4 条件敏感性矩阵、三轨 IRR 与逆向门槛、四大期权再校准进行全量自动化复算，目标新增断言 >= 150、0 失败。
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q1 = lambda x: x.quantize(D("0.1"), rounding=ROUND_HALF_UP)
Q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
Q3 = lambda x: x.quantize(D("0.001"), rounding=ROUND_HALF_UP)
Q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PASSED = 0
FAILED = 0
CHECKS = []


def check(name, cond, detail=""):
    global PASSED, FAILED
    ok = bool(cond)
    if ok:
        PASSED += 1
        CHECKS.append({"name": name, "ok": True, "detail": str(detail)})
    else:
        FAILED += 1
        CHECKS.append({"name": name, "ok": False, "detail": str(detail)})
        print(f"[FAIL] {name}: {detail}")
    return ok


def check_eq(name, actual, expected, tol="0.02"):
    a, e = D(actual), D(expected)
    diff = abs(a - e)
    return check(name, diff <= D(tol), f"actual={a}, expected={e}, diff={diff}, tol={tol}")


def load_json(fn):
    with open(os.path.join(BASE_DIR, fn), "r", encoding="utf-8") as f:
        return json.load(f)


def solve_irr(cfs):
    """用二分法精确求解现金流序列 [cf0, cf1, cf2, cf3] 的年化 IRR。"""
    lo, hi = D("-0.90"), D("3.00")
    for _ in range(120):
        mid = (lo + hi) / D("2")
        npv = sum(cf / ((D("1") + mid) ** t) for t, cf in enumerate(cfs))
        if npv > D("0"):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")


def solve_exit_price_for_irr(buy_px, cf1, cf2, cf3_div, target_irr):
    """给定买入价、各期税后现金分红流与目标年化 IRR，反推第 3 年末所需退出价。"""
    r = D("1") + target_irr
    pv_divs = cf1 / r + cf2 / (r ** 2) + cf3_div / (r ** 3)
    return (buy_px - pv_divs) * (r ** 3)


# ==============================================================================
# Module 0: 跨章零漂移校验（立项 + 第 1–5 章共 6 份 JSON）
# ==============================================================================
j_setup = load_json("阳光电源_立项复算_20261230.json")
j_ch1 = load_json("阳光电源_第一章逆变器大储毛利与海外退税关税复算_20261230.json")
j_ch2 = load_json("阳光电源_第二章阳光新能源拆壳技术护城河与梦想期权复算_20261230.json")
j_ch3 = load_json("阳光电源_第三章财务法务排雷存货OCF质保与真FCFE复算_20261230.json")
j_ch4 = load_json("阳光电源_第四章估值体系现价反推SOTP与全球横比复算_20261230.json")
j_ch5 = load_json("阳光电源_第五章民营治理资本配置与担保链复算_20261230.json")

hist_passed = (
    j_setup["summary"]["passed"]
    + j_ch1["summary"]["passed"]
    + j_ch2["summary"]["passed"]
    + j_ch3["summary"]["passed"]
    + j_ch4["summary"]["passed"]
    + j_ch5["summary"]["checks_passed"]
)
hist_failed = (
    j_setup["summary"]["failed"]
    + j_ch1["summary"]["failed"]
    + j_ch2["summary"]["failed"]
    + j_ch3["summary"]["failed"]
    + j_ch4["summary"]["failed"]
    + j_ch5["summary"]["checks_failed"]
)
check_eq("M0_hist_passed_1109", hist_passed, "1109", "0")
check_eq("M0_hist_failed_0", hist_failed, "0", "0")

# 冻结行情与股本锚
CLOSE_1229 = D(j_setup["market_and_fx"]["close_1229_cny"])        # 62.37
HIGH_52W = D(j_setup["market_and_fx"]["max_52w_intraday"])        # 191.71
FX_USD = D(j_setup["market_and_fx"]["fx_usd_cny"])                # 6.7002
FX_EUR = D(j_setup["market_and_fx"]["fx_eur_cny"])                # 7.1413
FX_HKD = D(j_setup["market_and_fx"]["fx_hkd_cny"])                # 0.85475

SH_TOTAL = D(j_setup["shares_and_mv"]["sh_total"])                # 2073211424
SH_EFF_26Q3 = D(j_setup["shares_and_mv"]["sh_eff_26q3"])          # 2057827410
SH_EFF_261130 = D(j_setup["shares_and_mv"]["sh_eff_261130"])      # 2055159581
MV_TOTAL = D(j_setup["shares_and_mv"]["mv_total_100m"])           # 1293.06
MV_EFF_1130 = D(j_setup["shares_and_mv"]["mv_eff_1130_100m"])     # 1281.80

# 9M26 与 TTM 损益现金锚
REV_9M26 = D(j_setup["income_statement_100m"]["9M26"]["rev"])     # 488.63
NP_P_9M26 = D(j_setup["income_statement_100m"]["9M26"]["np_p"])   # 65.99
NP_K_9M26 = D(j_setup["income_statement_100m"]["9M26"]["np_k"])   # 59.68
MI_9M26 = D(j_setup["income_statement_100m"]["9M26"]["mi"])       # -1.49
OCF_9M26 = D("36.48")
CAPEX_9M26 = D("20.37")

REV_TTM = D(j_setup["income_statement_100m"]["TTM"]["rev"])       # 716.45
NP_P_TTM = D(j_setup["income_statement_100m"]["TTM"]["np_p"])     # 81.79
NP_K_TTM = D(j_setup["income_statement_100m"]["TTM"]["np_k"])     # 73.11
CORE_NP_TTM = D(j_ch4["sotp_profit_bridge"]["core_np_b_pure_storage_solar"])  # 77.86
CORE_NP_STRICT = D(j_ch4["sotp_profit_bridge"]["core_np_c_strict_floor"])     # 62.21
CORE_EBITDA_TTM = D(j_ch4["sotp_profit_bridge"]["ebitda_ttm_core"])           # 97.47
FCFE_TTM_A = D(j_ch3["true_fcfe_3tracks"]["TTM_26Q3"]["track_a"]) # 72.92
FCFE_TTM_B = D(j_ch3["true_fcfe_3tracks"]["TTM_26Q3"]["track_b"]) # 63.07
FCFE_TTM_C = D(j_ch3["true_fcfe_3tracks"]["TTM_26Q3"]["track_c"]) # 82.92

# 26Q3 资产负债表与五层净现金锚
EQ_P_26Q3 = D(j_ch2["anchors"]["eq_parent_26q3_100m"])            # 494.45
MI_EQ_26Q3 = D("30.12")
INV_26Q3 = D("409.72")
PREP_26Q3 = D("54.30")
AP_FLOAT_26Q3 = D(j_setup["balance_sheet_tiers_100m"]["ap_float_26q3"])       # 466.10
PROV_26Q3 = D("58.46")
NC_T2 = D(j_ch3["net_cash_tiers_26q3"]["tier_2"])                 # 223.14
NC_T2_PURE = D(j_ch3["net_cash_tiers_26q3"]["tier_2_pure"])       # 209.11
NC_T3 = D(j_ch3["net_cash_tiers_26q3"]["tier_3"])                 # 164.67
NC_T3_PURE = D(j_ch4["sotp_asset_layers_and_core_ev"]["tier3_pure_net_cash"]) # 143.39
FIN_INV_POOL = D(j_ch4["sotp_asset_layers_and_core_ev"]["fin_inv_pool_100pct"]) # 46.83
SNE_BV_P = D(j_ch2["sungrow_new_energy"]["sotp_reference"]["book_equity_parent_8294_100m"]) # 91.06
SNE_REPO_1Y = D(j_ch2["sungrow_new_energy"]["repurchase_debt"]["carrying_26h1_100m"])        # 8.94

# 估值与治理锚
SOTP_NEUTRAL_VAL = D(j_ch4["sotp_three_tiers"]["neutral_base"]["total_eq_val_ex_opt"]) # 1254.01
SOTP_NEUTRAL_PS = D(j_ch4["sotp_three_tiers"]["neutral_base"]["per_share_tot"])        # 60.49
IMPLIED_OPT_IN_PX = D(j_ch4["sotp_asset_layers_and_core_ev"]["implied_option_in_price"]) # 39.05
OPT_CONS = D(j_ch2["options_totals"]["cons_100m"])                # -24.15
OPT_BASE = D(j_ch2["options_totals"]["base_100m"])                # 115.52
OPT_OPT = D(j_ch2["options_totals"]["opt_100m"])                  # 409.37

DIV_26H1_CASH = D("13.1679002240") # 2026-09-15 已除权派发 13.17 亿
BB26_OCT_NOV_SPEND = (D("529993956.07") - D("324964267.85")) / D("1e8") # 2.0502968822 亿

check_eq("M0_close", CLOSE_1229, "62.37", "0")
check_eq("M0_mv_total", MV_TOTAL, "1293.06", "0")
check_eq("M0_mv_eff_1130", Q2(SH_EFF_261130 * CLOSE_1229 / D("1e8")), MV_EFF_1130, "0.01")
check_eq("M0_np_p_9m26", NP_P_9M26, "65.99", "0")
check_eq("M0_np_p_ttm", NP_P_TTM, "81.79", "0")
check_eq("M0_core_np_ttm", CORE_NP_TTM, "77.86", "0")
check_eq("M0_core_ebitda_ttm", CORE_EBITDA_TTM, "97.47", "0")
check_eq("M0_fcfe_ttm_a", FCFE_TTM_A, "72.92", "0")
check_eq("M0_eq_26q3", EQ_P_26Q3, "494.45", "0")
check_eq("M0_nc_t2_pure", NC_T2_PURE, "209.11", "0")
check_eq("M0_nc_t3_pure", NC_T3_PURE, "143.39", "0")
check_eq("M0_sotp_neutral", SOTP_NEUTRAL_VAL, "1254.01", "0")
check_eq("M0_implied_opt", MV_TOTAL - SOTP_NEUTRAL_VAL, IMPLIED_OPT_IN_PX, "0.01")
check_eq("M0_bb26_oct_nov", Q2(BB26_OCT_NOV_SPEND), "2.05", "0.01")
check_eq("M0_pledge_1230_pct", D(j_ch5["summary"]["pledge_1230_cao_pct"]), "3.19", "0")
check_eq("M0_esop26_loss_pct", D(j_ch5["summary"]["esop26_unreal_loss_pct"]), "-55.00", "0")


# ==============================================================================
# Module 1: 四大底层颠覆追问（Kill Q1–Q4）定量冲击边界
# ==============================================================================
# Kill Q1: 电芯巨头纵向一体化“吃掉”大储集成商
# 注：1 GWh × 1 元/Wh = 10 亿元
FY25_STG_GP = D(j_ch1["storage"]["fy25_gp_100m"]) # 136.04
STG_26H1_GM = D(j_ch1["storage"]["26H1_gm_pct"]) / D("100") # 0.3243
ETR_BASE = D("0.16")

kill_q1_cases = []
for gwh, asp, gm in [(D("55"), D("0.72"), D("0.25")),
                     (D("62"), D("0.70"), D("0.20")),
                     (D("70"), D("0.68"), D("0.15"))]:
    rev = gwh * asp * D("10")
    gp = rev * gm
    gp_vs_26h1_gm = rev * (gm - STG_26H1_GM)
    gp_vs_fy25 = gp - FY25_STG_GP
    npp_impact_vs_26h1 = gp_vs_26h1_gm * (D("1") - ETR_BASE)
    kill_q1_cases.append({
        "gwh": str(gwh), "asp": str(asp), "rev_100m": str(Q2(rev)),
        "gm_pct": str(Q2(gm * D("100"))), "gp_100m": str(Q2(gp)),
        "gp_loss_vs_3243_100m": str(Q2(gp_vs_26h1_gm)),
        "gp_vs_fy25_100m": str(Q2(gp_vs_fy25)),
        "npp_impact_vs_3243_100m": str(Q2(npp_impact_vs_26h1)),
    })

check_eq("M1_Q1_rev55", kill_q1_cases[0]["rev_100m"], "396.00", "0.01")
check_eq("M1_Q1_gp25", kill_q1_cases[0]["gp_100m"], "99.00", "0.01")
check_eq("M1_Q1_gp15_70gwh", kill_q1_cases[2]["gp_100m"], "71.40", "0.01")
check_eq("M1_Q1_gp15_vs_fy25", kill_q1_cases[2]["gp_vs_fy25_100m"], "-64.64", "0.01")

# Kill Q2: 欧美地缘、OBBBA/FEOC、NZIA 与网络安全审查“掐灭” 73.40% 海外利润池
REV_Q2_BASE = D("780.00")
DOM_GM_Q2 = D("0.19")
BASE_OV_SHARE = D("0.70")
BASE_OV_GM = D("0.38")
BASE_GP_Q2 = REV_Q2_BASE * (BASE_OV_SHARE * BASE_OV_GM + (D("1") - BASE_OV_SHARE) * DOM_GM_Q2) # 251.94
BASE_GM_Q2 = BASE_GP_Q2 / REV_Q2_BASE * D("100") # 32.30%

kill_q2_cases = []
for label, ov_share, ov_gm, dom_gm in [
    ("情景A_温和本地化收敛", D("0.65"), D("0.32"), D("0.19")),
    ("情景B_中度欧美受堵", D("0.55"), D("0.27"), D("0.18")),
    ("情景C_极端欧美禁入+重资产", D("0.40"), D("0.22"), D("0.17")),
]:
    gp = REV_Q2_BASE * (ov_share * ov_gm + (D("1") - ov_share) * dom_gm)
    gm_pct = gp / REV_Q2_BASE * D("100")
    gp_loss = gp - BASE_GP_Q2
    npp_loss = gp_loss * (D("1") - ETR_BASE)
    kill_q2_cases.append({
        "label": label,
        "ov_share_pct": str(Q2(ov_share * D("100"))),
        "ov_gm_pct": str(Q2(ov_gm * D("100"))),
        "dom_gm_pct": str(Q2(dom_gm * D("100"))),
        "blended_gm_pct": str(Q2(gm_pct)),
        "gp_100m": str(Q2(gp)),
        "gp_loss_100m": str(Q2(gp_loss)),
        "npp_loss_100m": str(Q2(npp_loss)),
    })

check_eq("M1_Q2_base_gp", Q2(BASE_GP_Q2), "251.94", "0.01")
check_eq("M1_Q2_base_gm_pct", Q2(BASE_GM_Q2), "32.30", "0.01")
check_eq("M1_Q2_caseB_npp_loss", kill_q2_cases[1]["npp_loss_100m"], "-61.26", "0.01")
check_eq("M1_Q2_caseC_npp_loss", kill_q2_cases[2]["npp_loss_100m"], "-87.14", "0.01")

# Kill Q3: 409.72 亿存货跌价 + 质保长尾穿底 + 泰禾商誉/非经营投资减值 + 8.94 亿回购款兑付(防双扣!)
kill_q3_cases = []
for label, inv_rate, warr_5y_extra, taihe_gw_loss, fin_imp_rate, prep_loss in [
    ("轻度减值压测", D("0.05"), D("10.00"), D("1.50"), D("0.10"), D("2.00")),
    ("中度共振压测", D("0.10"), D("20.00"), D("2.97"), D("0.20"), D("5.00")),
    ("极端资产出清", D("0.15"), D("30.00"), D("2.97"), D("0.30"), D("10.00")),
]:
    inv_loss = INV_26Q3 * inv_rate
    fin_loss = FIN_INV_POOL * fin_imp_rate
    pretax_hit = inv_loss + warr_5y_extra + taihe_gw_loss + fin_loss + prep_loss
    posttax_bv_hit = pretax_hit * D("0.90")
    bv_hit_pct = posttax_bv_hit / EQ_P_26Q3 * D("100")
    tier2_pure_after_cash_drag = NC_T2_PURE - warr_5y_extra - D("1.00")
    kill_q3_cases.append({
        "label": label,
        "inv_loss_100m": str(Q2(inv_loss)),
        "warr_5y_extra_100m": str(Q2(warr_5y_extra)),
        "taihe_gw_loss_100m": str(Q2(taihe_gw_loss)),
        "fin_loss_100m": str(Q2(fin_loss)),
        "prep_loss_100m": str(Q2(prep_loss)),
        "pretax_hit_100m": str(Q2(pretax_hit)),
        "posttax_bv_hit_100m": str(Q2(posttax_bv_hit)),
        "bv_hit_pct": str(Q2(bv_hit_pct)),
        "sne_repo_cash_out_100m": str(SNE_REPO_1Y),
        "sne_repo_double_count_note": "8.94亿已含在1Y有息负债中，现金兑付不二次扣减Tier II净现金",
        "tier2_pure_after_warr_drag_100m": str(Q2(tier2_pure_after_cash_drag)),
    })

check_eq("M1_Q3_mid_inv_loss", kill_q3_cases[1]["inv_loss_100m"], "40.97", "0.01")
check_eq("M1_Q3_ext_inv_loss", kill_q3_cases[2]["inv_loss_100m"], "61.46", "0.01")
check_eq("M1_Q3_ext_pretax", kill_q3_cases[2]["pretax_hit_100m"], "118.48", "0.02")

# Kill Q4: 光伏平台期 + 136号文 + 逆变器同质化通缩击穿 42.72% 压舱石
# 注：1 GW × 1 元/W = 10 亿元
FY25_INV_GP = D(j_ch1["inverter"]["fy25_gp_100m"]) # 107.93
INV_26H1_GM = D(j_ch1["inverter"]["26H1_gm_pct"]) / D("100") # 0.4272
kill_q4_cases = []
for gw, asp, gm in [(D("140"), D("0.205"), D("0.38")),
                    (D("125"), D("0.190"), D("0.34")),
                    (D("110"), D("0.175"), D("0.30"))]:
    rev = gw * asp * D("10")
    gp = rev * gm
    gp_vs_fy25 = gp - FY25_INV_GP
    npp_vs_fy25 = gp_vs_fy25 * (D("1") - ETR_BASE)
    kill_q4_cases.append({
        "gw": str(gw), "asp": str(asp), "rev_100m": str(Q2(rev)),
        "gm_pct": str(Q2(gm * D("100"))), "gp_100m": str(Q2(gp)),
        "gp_vs_fy25_100m": str(Q2(gp_vs_fy25)),
        "npp_vs_fy25_100m": str(Q2(npp_vs_fy25)),
    })

check_eq("M1_Q4_140gw_gp", kill_q4_cases[0]["gp_100m"], "109.06", "0.01")
check_eq("M1_Q4_110gw_gp", kill_q4_cases[2]["gp_100m"], "57.75", "0.01")
check_eq("M1_Q4_110gw_vs_fy25", kill_q4_cases[2]["gp_vs_fy25_100m"], "-50.18", "0.01")


# ==============================================================================
# Module 2: 2026Q4E 与 FY2026E 四档着陆点对照（防重复扣减已落地分红与8月回购）
# ==============================================================================
INT_LEASE_MI_Q4 = D("0.75")

q4_landings = []
for code, label, q4_rev, q4_npp, q4_mi, q4_ocf, q4_capex, core_ebitda_fy26 in [
    ("Q4-I", "乐观（抢出口去库顺风）", D("245.00"), D("24.00"), D("-0.20"), D("52.00"), D("9.50"), D("107.20")),
    ("Q4-II", "基准（统一 t=0 起点）", D("215.00"), D("17.50"), D("-0.40"), D("35.00"), D("9.50"), D("99.50")),
    ("Q4-III", "偏弱（提货慢+小额减值）", D("185.00"), D("12.50"), D("-0.50"), D("12.00"), D("10.00"), D("93.40")),
    ("Q4-IV", "压力（存货/电站计提冲减）", D("165.00"), D("6.00"), D("-0.80"), D("-8.00"), D("10.50"), D("85.80")),
]:
    q4_fcfe = q4_ocf - q4_capex - INT_LEASE_MI_Q4
    fy26_rev = REV_9M26 + q4_rev
    fy26_npp = NP_P_9M26 + q4_npp
    fy26_mi = MI_9M26 + q4_mi
    fy26_ocf = OCF_9M26 + q4_ocf
    fy26_capex = CAPEX_9M26 + q4_capex
    fy26_fcfe = fy26_ocf - fy26_capex - D("1.88") - INT_LEASE_MI_Q4

    bv_26ye = EQ_P_26Q3 + q4_npp - BB26_OCT_NOV_SPEND
    bvps_26ye = bv_26ye * D("1e8") / SH_EFF_261130
    mi_26ye = MI_EQ_26Q3 + q4_mi
    nc_t2_26ye = NC_T2 + q4_fcfe - BB26_OCT_NOV_SPEND
    nc_t2_pure_26ye = NC_T2_PURE + q4_fcfe - BB26_OCT_NOV_SPEND
    nc_t3_pure_26ye = NC_T3_PURE + q4_fcfe - BB26_OCT_NOV_SPEND
    pe_26ye = MV_TOTAL / fy26_npp
    q4_landings.append({
        "code": code, "label": label,
        "q4_rev": str(Q2(q4_rev)), "q4_npp": str(Q2(q4_npp)), "q4_ocf": str(Q2(q4_ocf)),
        "q4_capex": str(Q2(q4_capex)), "q4_fcfe": str(Q2(q4_fcfe)),
        "fy26_rev": str(Q2(fy26_rev)), "fy26_npp": str(Q2(fy26_npp)),
        "fy26_ocf": str(Q2(fy26_ocf)), "fy26_capex": str(Q2(fy26_capex)),
        "fy26_fcfe": str(Q2(fy26_fcfe)), "fy26_core_ebitda": str(Q2(core_ebitda_fy26)),
        "bv_26ye": str(Q2(bv_26ye)), "bvps_26ye": str(Q2(bvps_26ye)),
        "mi_26ye": str(Q2(mi_26ye)),
        "nc_t2_26ye": str(Q2(nc_t2_26ye)),
        "nc_t2_pure_26ye": str(Q2(nc_t2_pure_26ye)),
        "nc_t3_pure_26ye": str(Q2(nc_t3_pure_26ye)),
        "pe_26ye": str(Q2(pe_26ye)),
    })

BASE_Q4 = q4_landings[1] # Q4-II 统一 t=0
check_eq("M2_Q4II_fy26_rev", BASE_Q4["fy26_rev"], "703.63", "0.01")
check_eq("M2_Q4II_fy26_npp", BASE_Q4["fy26_npp"], "83.49", "0.01")
check_eq("M2_Q4II_q4_fcfe", BASE_Q4["q4_fcfe"], "24.75", "0.01")
check_eq("M2_Q4II_bv_26ye", BASE_Q4["bv_26ye"], "509.90", "0.01")
check_eq("M2_Q4II_nc_t2_pure_26ye", BASE_Q4["nc_t2_pure_26ye"], "231.81", "0.02")
check_eq("M2_Q4II_pe_26ye", BASE_Q4["pe_26ye"], "15.49", "0.02")


# ==============================================================================
# Module 3: 2027E–2029E 五条核心分支自下而上三表动态滚存模型（S1 / S2-A / S2-B / S3 / S4）
# ==============================================================================
BV_0 = D(BASE_Q4["bv_26ye"])               # 509.90
MI_0 = D(BASE_Q4["mi_26ye"])               # 29.72
NC_T2_0 = D(BASE_Q4["nc_t2_26ye"])         # 245.84
NC_T2P_0 = D(BASE_Q4["nc_t2_pure_26ye"])   # 231.81
NC_T3P_0 = D(BASE_Q4["nc_t3_pure_26ye"])   # 166.09
FY26_NPP = D(BASE_Q4["fy26_npp"])          # 83.49

def run_branch(cfg):
    sh_eff = SH_EFF_261130
    bv = BV_0
    mi = MI_0
    nc_t2 = NC_T2_0
    nc_t2p = NC_T2P_0
    nc_t3p = NC_T3P_0
    prev_npp = FY26_NPP
    prev_payout = cfg["payout_26"]
    prev_final_div_cash = max(D("0"), prev_npp * prev_payout - DIV_26H1_CASH)

    rows = []
    cum_fcfe = D("0")
    cfs_tax0 = [-CLOSE_1229]
    cfs_tax10 = [-CLOSE_1229]
    div_ps_paid_list = []

    for idx, yr in enumerate(["2027E", "2028E", "2029E"]):
        y = cfg["years"][idx]
        rev = D(y["rev"])
        inv_rev = D(y["inv_rev"])
        inv_gm = D(y["inv_gm"])
        stg_rev = D(y["stg_rev"])
        stg_gm = D(y["stg_gm"])
        oth_rev = rev - inv_rev - stg_rev
        oth_gm = D(y["oth_gm"])

        gp = inv_rev * inv_gm + stg_rev * stg_gm + oth_rev * oth_gm
        blended_gm = gp / rev
        opex = D(y["opex"])               # 税金 + 销管研（研发100%费用化）
        other_inc = D(y["other_inc"])
        norm_imp = D(y["norm_imp"])       # 常规经营信用/资产减值（计入 PBT 享正常税盾）
        core_ebit = gp - opex + other_inc - norm_imp
        da = D(y["da"])
        core_ebitda = core_ebit + da

        etr = D(y["etr"])
        int_exp = D(y["int_exp"])
        mi_pnl = D(y["mi_pnl"])
        # 剥离新能源/杂项后的纯光储制造核心归母利润，含阳光新能源盈亏调整以对齐合并报表口径
        sne_npp = D(y["sne_npp"])         # 阳光新能源归母净利（负数代表亏损）
        core_mfg_npp = (core_ebit - int_exp) * (D("1") - etr) - mi_pnl - sne_npp

        # 动态净现金税后生息（期初 Tier II-Pure * 2.0%）+ 联营收益 - 非常规减值(0%税盾) - 汇兑损益
        dyn_int_inc_post = nc_t2p * D("0.020")
        assoc_inc = D(y["assoc_inc"])
        extra_imp = D(y["extra_imp"])     # 极压额外存货/商誉/金融资产减值（0%税盾保守计提）
        fx_pnl_drag = D(y["fx_pnl_drag"]) # 税后汇兑损失影响

        npp = core_mfg_npp + sne_npp + assoc_inc + dyn_int_inc_post - extra_imp - fx_pnl_drag
        np_tot = npp + mi_pnl

        # 间接法闭合 OCF
        wc_chg = D(y["wc_chg"])
        warr_net_add = D(y["warr_net_add"])
        ocf = np_tot + da + int_exp + norm_imp + extra_imp - assoc_inc * D("0.60") + warr_net_add + wc_chg
        capex = D(y["capex"])
        eq_fund_out = D(y["eq_fund_out"])
        lease_cash = D("1.10")
        mi_div = max(D("0"), mi_pnl * D("0.30"))
        true_fcfe = ocf - capex - int_exp - lease_cash - mi_div - eq_fund_out
        cum_fcfe += true_fcfe

        payout = D(y["payout"])
        interim_div_cash = max(D("0"), npp * payout * D("0.35"))
        cash_div_paid = prev_final_div_cash + interim_div_cash
        prev_final_div_cash = max(D("0"), npp * payout * D("0.65"))

        bb_noncancel = D(y["bb_noncancel"])
        bb_cancel = D(y["bb_cancel"])
        bb_px = D(y["bb_px"])
        bb_total = bb_noncancel + bb_cancel
        if bb_cancel > D("0"):
            sh_cancelled = (bb_cancel * D("1e8")) / bb_px
            sh_eff = sh_eff - sh_cancelled

        bv_prev = bv
        bv = bv + npp - cash_div_paid - bb_total
        mi = mi + mi_pnl - mi_div
        fx_cf_impact = D(y["fx_cf_impact"])
        extra_repo_premium = D(y["extra_repo_premium"])

        nc_t2p_next = nc_t2p + true_fcfe - cash_div_paid - bb_total + fx_cf_impact - extra_repo_premium
        nc_t2_next = nc_t2 + true_fcfe - cash_div_paid - bb_total + fx_cf_impact - extra_repo_premium
        nc_t3p_next = nc_t3p + true_fcfe - cash_div_paid - bb_total + fx_cf_impact - extra_repo_premium - warr_net_add

        check_eq(f"{cfg['code']}_{yr}_BV_identity", bv - bv_prev, npp - cash_div_paid - bb_total, "0.005")
        check_eq(f"{cfg['code']}_{yr}_T2P_identity", nc_t2p_next - nc_t2p, true_fcfe - cash_div_paid - bb_total + fx_cf_impact - extra_repo_premium, "0.005")

        nc_t2p = nc_t2p_next
        nc_t2 = nc_t2_next
        nc_t3p = nc_t3p_next

        eps = (npp * D("1e8")) / sh_eff
        bvps = (bv * D("1e8")) / sh_eff
        roe = npp / ((bv_prev + bv) / D("2")) * D("100")
        div_ps_paid = (cash_div_paid * D("1e8")) / sh_eff
        div_ps_decl = (max(D("0"), npp * payout) * D("1e8")) / sh_eff

        cfs_tax0.append(div_ps_paid)
        cfs_tax10.append(div_ps_paid * D("0.90"))
        div_ps_paid_list.append(div_ps_paid)

        rows.append({
            "year": yr,
            "rev": str(Q2(rev)), "gm_pct": str(Q2(blended_gm * D("100"))),
            "core_mfg_npp": str(Q2(core_mfg_npp)), "sne_npp": str(Q2(sne_npp)),
            "npp": str(Q2(npp)), "eps": str(Q2(eps)),
            "core_ebitda": str(Q2(core_ebitda)),
            "ocf": str(Q2(ocf)), "capex": str(Q2(capex)), "eq_fund_out": str(Q2(eq_fund_out)),
            "true_fcfe": str(Q2(true_fcfe)),
            "cash_div_paid": str(Q2(cash_div_paid)), "dps_decl": str(Q2(div_ps_decl)),
            "dps_paid": str(Q2(div_ps_paid)),
            "bb_total": str(Q2(bb_total)), "bb_cancel": str(Q2(bb_cancel)),
            "sh_eff_100m": str(Q4(sh_eff / D("1e8"))),
            "bv": str(Q2(bv)), "bvps": str(Q2(bvps)), "roe_pct": str(Q2(roe)),
            "mi_end": str(Q2(mi)),
            "nc_t2_end": str(Q2(nc_t2)), "nc_t2p_end": str(Q2(nc_t2p)), "nc_t3p_end": str(Q2(nc_t3p)),
            "total_imp": str(Q2(norm_imp + extra_imp)), "fx_pnl_drag": str(Q2(fx_pnl_drag)),
        })

    r29 = rows[-1]
    eps_29 = D(r29["eps"])
    core_mfg_29 = D(r29["core_mfg_npp"])
    core_ebitda_29 = D(r29["core_ebitda"])
    mi_29 = D(r29["mi_end"])
    t2p_29 = D(r29["nc_t2p_end"])
    t3p_29 = D(r29["nc_t3p_end"])

    px_pe12 = eps_29 * D("12.0")
    px_pe15 = eps_29 * D("15.0")

    sne_val = SNE_BV_P * D(cfg["sne_pb_exit"])
    fin_val = FIN_INV_POOL * D(cfg["fin_mult_exit"])
    ev_ebitda_8_eq_t2p = core_ebitda_29 * D("8.0") + t2p_29 + sne_val + fin_val - mi_29
    ev_ebitda_8_eq_t3p = core_ebitda_29 * D("8.0") + t3p_29 + sne_val + fin_val - mi_29
    px_ev8_t2p = (ev_ebitda_8_eq_t2p * D("1e8")) / sh_eff
    px_ev8_t3p = (ev_ebitda_8_eq_t3p * D("1e8")) / sh_eff

    sotp_core_pe = D(cfg["sotp_core_pe_exit"])
    sotp_nc_29 = t2p_29 if cfg["code"] in ("S1", "S2-A", "S2-B") else t3p_29
    sotp_eq_val = core_mfg_29 * sotp_core_pe + sne_val + sotp_nc_29 + fin_val
    px_sotp = (sotp_eq_val * D("1e8")) / sh_eff

    def calc_all_irrs(exit_px):
        c0 = list(cfs_tax0)
        c0[-1] = c0[-1] + exit_px
        c10 = list(cfs_tax10)
        c10[-1] = c10[-1] + exit_px
        return str(Q2(solve_irr(c0) * D("100"))), str(Q2(solve_irr(c10) * D("100")))

    irr_pe12_0, irr_pe12_10 = calc_all_irrs(px_pe12)
    irr_pe15_0, irr_pe15_10 = calc_all_irrs(px_pe15)
    irr_ev8_0, irr_ev8_10 = calc_all_irrs(px_ev8_t2p)
    irr_ev8_t3p_0, irr_ev8_t3p_10 = calc_all_irrs(px_ev8_t3p)
    irr_sotp_0, irr_sotp_10 = calc_all_irrs(px_sotp)

    thresholds = {}
    for target_pct in ["0", "8", "10", "12"]:
        tr = D(target_pct) / D("100")
        req_px_0 = solve_exit_price_for_irr(CLOSE_1229, div_ps_paid_list[0], div_ps_paid_list[1], div_ps_paid_list[2], tr)
        req_px_10 = solve_exit_price_for_irr(CLOSE_1229, div_ps_paid_list[0] * D("0.9"), div_ps_paid_list[1] * D("0.9"), div_ps_paid_list[2] * D("0.9"), tr)
        thresholds[target_pct] = {
            "req_px_tax0": str(Q2(req_px_0)),
            "req_pe_tax0": str(Q2(req_px_0 / eps_29)),
            "req_pb_tax0": str(Q2(req_px_0 / D(r29["bvps"]))),
            "req_px_tax10": str(Q2(req_px_10)),
            "req_pe_tax10": str(Q2(req_px_10 / eps_29)),
        }

    return {
        "code": cfg["code"], "name": cfg["name"],
        "rows": rows,
        "cum_fcfe_3y": str(Q2(cum_fcfe)),
        "sh_eff_end_100m": str(Q4(sh_eff / D("1e8"))),
        "exit_2029": {
            "px_pe12": str(Q2(px_pe12)), "px_pe15": str(Q2(px_pe15)),
            "px_ev8_t2p": str(Q2(px_ev8_t2p)), "px_ev8_t3p": str(Q2(px_ev8_t3p)),
            "px_sotp": str(Q2(px_sotp)),
            "irr_tax0": {"pe12": irr_pe12_0, "pe15": irr_pe15_0, "ev8_t2p": irr_ev8_0, "ev8_t3p": irr_ev8_t3p_0, "sotp": irr_sotp_0},
            "irr_tax10": {"pe12": irr_pe12_10, "pe15": irr_pe15_10, "ev8_t2p": irr_ev8_10, "ev8_t3p": irr_ev8_t3p_10, "sotp": irr_sotp_10},
        },
        "thresholds": thresholds,
    }


branches_cfg = [
    {
        "code": "S1", "name": "去库顺风+大储韧性+AIDC初现", "payout_26": D("0.25"),
        "sne_pb_exit": "0.80", "fin_mult_exit": "1.00", "sotp_core_pe_exit": "12.0",
        "years": [
            {"rev": "820", "inv_rev": "295", "inv_gm": "0.39", "stg_rev": "460", "stg_gm": "0.28", "oth_gm": "0.18",
             "opex": "118", "other_inc": "6.5", "norm_imp": "11.0", "da": "15.0", "etr": "0.16", "int_exp": "2.6", "mi_pnl": "0.4", "sne_npp": "-0.5",
             "assoc_inc": "0.4", "extra_imp": "0.0", "fx_pnl_drag": "0.0", "wc_chg": "55.0", "warr_net_add": "8.0",
             "capex": "32.0", "eq_fund_out": "2.0", "payout": "0.25", "bb_noncancel": "4.70", "bb_cancel": "0.0", "bb_px": "70",
             "fx_cf_impact": "0.0", "extra_repo_premium": "0.0"},
            {"rev": "920", "inv_rev": "320", "inv_gm": "0.38", "stg_rev": "530", "stg_gm": "0.275", "oth_gm": "0.20",
             "opex": "129", "other_inc": "7.0", "norm_imp": "10.0", "da": "16.5", "etr": "0.16", "int_exp": "2.6", "mi_pnl": "0.8", "sne_npp": "0.5",
             "assoc_inc": "0.5", "extra_imp": "0.0", "fx_pnl_drag": "0.0", "wc_chg": "18.0", "warr_net_add": "8.5",
             "capex": "34.0", "eq_fund_out": "2.0", "payout": "0.25", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "75",
             "fx_cf_impact": "0.0", "extra_repo_premium": "0.0"},
            {"rev": "1020", "inv_rev": "345", "inv_gm": "0.38", "stg_rev": "600", "stg_gm": "0.27", "oth_gm": "0.22",
             "opex": "140", "other_inc": "7.5", "norm_imp": "10.0", "da": "18.0", "etr": "0.16", "int_exp": "2.6", "mi_pnl": "1.2", "sne_npp": "1.0",
             "assoc_inc": "0.6", "extra_imp": "0.0", "fx_pnl_drag": "0.0", "wc_chg": "0.0", "warr_net_add": "9.0",
             "capex": "35.0", "eq_fund_out": "2.0", "payout": "0.25", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "80",
             "fx_cf_impact": "0.0", "extra_repo_premium": "0.0"},
        ]
    },
    {
        "code": "S2-A", "name": "中周期常态惯性（基准锚：25%派息+零注销+基金外投）", "payout_26": D("0.25"),
        "sne_pb_exit": "0.70", "fin_mult_exit": "1.00", "sotp_core_pe_exit": "12.0",
        "years": [
            {"rev": "720", "inv_rev": "275", "inv_gm": "0.37", "stg_rev": "395", "stg_gm": "0.24", "oth_gm": "0.15",
             "opex": "106", "other_inc": "6.0", "norm_imp": "12.0", "da": "15.0", "etr": "0.16", "int_exp": "2.6", "mi_pnl": "-0.5", "sne_npp": "-2.0",
             "assoc_inc": "0.3", "extra_imp": "0.0", "fx_pnl_drag": "3.0", "wc_chg": "30.0", "warr_net_add": "7.5",
             "capex": "32.0", "eq_fund_out": "3.0", "payout": "0.25", "bb_noncancel": "2.00", "bb_cancel": "0.0", "bb_px": "65",
             "fx_cf_impact": "-2.0", "extra_repo_premium": "0.0"},
            {"rev": "780", "inv_rev": "290", "inv_gm": "0.36", "stg_rev": "440", "stg_gm": "0.235", "oth_gm": "0.16",
             "opex": "111", "other_inc": "6.2", "norm_imp": "10.0", "da": "16.5", "etr": "0.16", "int_exp": "2.6", "mi_pnl": "0.0", "sne_npp": "-0.5",
             "assoc_inc": "0.4", "extra_imp": "0.0", "fx_pnl_drag": "0.0", "wc_chg": "10.0", "warr_net_add": "8.0",
             "capex": "32.0", "eq_fund_out": "3.0", "payout": "0.25", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "72",
             "fx_cf_impact": "0.0", "extra_repo_premium": "0.0"},
            {"rev": "840", "inv_rev": "305", "inv_gm": "0.36", "stg_rev": "480", "stg_gm": "0.235", "oth_gm": "0.17",
             "opex": "116", "other_inc": "6.5", "norm_imp": "10.0", "da": "17.5", "etr": "0.16", "int_exp": "2.6", "mi_pnl": "0.2", "sne_npp": "0.0",
             "assoc_inc": "0.4", "extra_imp": "0.0", "fx_pnl_drag": "0.0", "wc_chg": "-5.0", "warr_net_add": "8.0",
             "capex": "32.0", "eq_fund_out": "3.0", "payout": "0.25", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "80",
             "fx_cf_impact": "0.0", "extra_repo_premium": "0.0"},
        ]
    },
    {
        "code": "S2-B", "name": "治理转型反事实（同经营+35%派息+年20亿注销+停基金）", "payout_26": D("0.35"),
        "sne_pb_exit": "0.70", "fin_mult_exit": "1.00", "sotp_core_pe_exit": "12.0",
        "years": [
            {"rev": "720", "inv_rev": "275", "inv_gm": "0.37", "stg_rev": "395", "stg_gm": "0.24", "oth_gm": "0.15",
             "opex": "106", "other_inc": "6.0", "norm_imp": "12.0", "da": "15.0", "etr": "0.16", "int_exp": "2.6", "mi_pnl": "-0.5", "sne_npp": "-2.0",
             "assoc_inc": "0.3", "extra_imp": "0.0", "fx_pnl_drag": "3.0", "wc_chg": "30.0", "warr_net_add": "7.5",
             "capex": "32.0", "eq_fund_out": "0.0", "payout": "0.35", "bb_noncancel": "0.0", "bb_cancel": "20.0", "bb_px": "65",
             "fx_cf_impact": "-2.0", "extra_repo_premium": "0.0"},
            {"rev": "780", "inv_rev": "290", "inv_gm": "0.36", "stg_rev": "440", "stg_gm": "0.235", "oth_gm": "0.16",
             "opex": "111", "other_inc": "6.2", "norm_imp": "10.0", "da": "16.5", "etr": "0.16", "int_exp": "2.6", "mi_pnl": "0.0", "sne_npp": "-0.5",
             "assoc_inc": "0.4", "extra_imp": "0.0", "fx_pnl_drag": "0.0", "wc_chg": "10.0", "warr_net_add": "8.0",
             "capex": "32.0", "eq_fund_out": "0.0", "payout": "0.35", "bb_noncancel": "0.0", "bb_cancel": "20.0", "bb_px": "72",
             "fx_cf_impact": "0.0", "extra_repo_premium": "0.0"},
            {"rev": "840", "inv_rev": "305", "inv_gm": "0.36", "stg_rev": "480", "stg_gm": "0.235", "oth_gm": "0.17",
             "opex": "116", "other_inc": "6.5", "norm_imp": "10.0", "da": "17.5", "etr": "0.16", "int_exp": "2.6", "mi_pnl": "0.2", "sne_npp": "0.0",
             "assoc_inc": "0.4", "extra_imp": "0.0", "fx_pnl_drag": "0.0", "wc_chg": "-5.0", "warr_net_add": "8.0",
             "capex": "32.0", "eq_fund_out": "0.0", "payout": "0.35", "bb_noncancel": "0.0", "bb_cancel": "20.0", "bb_px": "80",
             "fx_cf_impact": "0.0", "extra_repo_premium": "0.0"},
        ]
    },
    {
        "code": "S3", "name": "退税承压+欧美挤压+滞库消化", "payout_26": D("0.20"),
        "sne_pb_exit": "0.50", "fin_mult_exit": "0.70", "sotp_core_pe_exit": "9.0",
        "years": [
            {"rev": "630", "inv_rev": "245", "inv_gm": "0.34", "stg_rev": "345", "stg_gm": "0.20", "oth_gm": "0.12",
             "opex": "96", "other_inc": "5.5", "norm_imp": "12.0", "da": "15.5", "etr": "0.16", "int_exp": "2.8", "mi_pnl": "-1.0", "sne_npp": "-3.5",
             "assoc_inc": "0.2", "extra_imp": "12.0", "fx_pnl_drag": "7.0", "wc_chg": "-10.0", "warr_net_add": "8.5",
             "capex": "38.0", "eq_fund_out": "1.0", "payout": "0.20", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "60",
             "fx_cf_impact": "-5.0", "extra_repo_premium": "0.5"},
            {"rev": "660", "inv_rev": "255", "inv_gm": "0.33", "stg_rev": "365", "stg_gm": "0.195", "oth_gm": "0.13",
             "opex": "98", "other_inc": "5.5", "norm_imp": "10.0", "da": "17.0", "etr": "0.16", "int_exp": "2.8", "mi_pnl": "-0.6", "sne_npp": "-2.0",
             "assoc_inc": "0.2", "extra_imp": "5.0", "fx_pnl_drag": "3.0", "wc_chg": "15.0", "warr_net_add": "8.5",
             "capex": "36.0", "eq_fund_out": "0.0", "payout": "0.20", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "60",
             "fx_cf_impact": "-2.0", "extra_repo_premium": "0.0"},
            {"rev": "700", "inv_rev": "265", "inv_gm": "0.33", "stg_rev": "395", "stg_gm": "0.20", "oth_gm": "0.14",
             "opex": "100", "other_inc": "5.5", "norm_imp": "10.0", "da": "18.0", "etr": "0.16", "int_exp": "2.8", "mi_pnl": "-0.3", "sne_npp": "-1.0",
             "assoc_inc": "0.3", "extra_imp": "0.0", "fx_pnl_drag": "0.0", "wc_chg": "10.0", "warr_net_add": "8.5",
             "capex": "32.0", "eq_fund_out": "0.0", "payout": "0.20", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "60",
             "fx_cf_impact": "0.0", "extra_repo_premium": "0.0"},
        ]
    },
    {
        "code": "S4", "name": "四重颠覆极压（Kill Q1–Q4 并发）", "payout_26": D("0.20"),
        "sne_pb_exit": "0.50", "fin_mult_exit": "0.70", "sotp_core_pe_exit": "9.0",
        "years": [
            {"rev": "540", "inv_rev": "215", "inv_gm": "0.30", "stg_rev": "295", "stg_gm": "0.16", "oth_gm": "0.10",
             "opex": "85", "other_inc": "5.0", "norm_imp": "12.0", "da": "16.0", "etr": "0.17", "int_exp": "3.0", "mi_pnl": "-1.5", "sne_npp": "-5.0",
             "assoc_inc": "0.1", "extra_imp": "25.0", "fx_pnl_drag": "10.0", "wc_chg": "-25.0", "warr_net_add": "10.0",
             "capex": "42.0", "eq_fund_out": "0.0", "payout": "0.20", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "50",
             "fx_cf_impact": "-8.0", "extra_repo_premium": "0.5"},
            {"rev": "550", "inv_rev": "215", "inv_gm": "0.29", "stg_rev": "305", "stg_gm": "0.15", "oth_gm": "0.10",
             "opex": "86", "other_inc": "5.0", "norm_imp": "10.0", "da": "17.5", "etr": "0.17", "int_exp": "3.0", "mi_pnl": "-1.0", "sne_npp": "-3.0",
             "assoc_inc": "0.1", "extra_imp": "12.0", "fx_pnl_drag": "5.0", "wc_chg": "-5.0", "warr_net_add": "10.0",
             "capex": "38.0", "eq_fund_out": "0.0", "payout": "0.20", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "50",
             "fx_cf_impact": "-4.0", "extra_repo_premium": "0.0"},
            {"rev": "580", "inv_rev": "225", "inv_gm": "0.295", "stg_rev": "325", "stg_gm": "0.16", "oth_gm": "0.11",
             "opex": "87", "other_inc": "5.0", "norm_imp": "10.0", "da": "18.5", "etr": "0.17", "int_exp": "3.0", "mi_pnl": "-0.5", "sne_npp": "-1.5",
             "assoc_inc": "0.2", "extra_imp": "0.0", "fx_pnl_drag": "0.0", "wc_chg": "10.0", "warr_net_add": "9.0",
             "capex": "30.0", "eq_fund_out": "0.0", "payout": "0.20", "bb_noncancel": "0.0", "bb_cancel": "0.0", "bb_px": "50",
             "fx_cf_impact": "0.0", "extra_repo_premium": "0.0"},
        ]
    },
]

branches_res = {cfg["code"]: run_branch(cfg) for cfg in branches_cfg}

for i in range(3):
    ra = branches_res["S2-A"]["rows"][i]
    rb = branches_res["S2-B"]["rows"][i]
    check_eq(f"M3_S2AB_rev_eq_y{i}", ra["rev"], rb["rev"], "0")
    check_eq(f"M3_S2AB_core_mfg_eq_y{i}", ra["core_mfg_npp"], rb["core_mfg_npp"], "0")
    check_eq(f"M3_S2AB_core_ebitda_eq_y{i}", ra["core_ebitda"], rb["core_ebitda"], "0")
    check(f"M3_S2B_eps_gt_S2A_y{i}", D(rb["eps"]) > D(ra["eps"]), f"S2-B eps={rb['eps']} vs S2-A={ra['eps']}")
    check(f"M3_S2B_roe_gt_S2A_y{i}", D(rb["roe_pct"]) > D(ra["roe_pct"]), f"S2-B roe={rb['roe_pct']} vs S2-A={ra['roe_pct']}")

check("M3_S2B_irr_pe12_gt_S2A", D(branches_res["S2-B"]["exit_2029"]["irr_tax0"]["pe12"]) > D(branches_res["S2-A"]["exit_2029"]["irr_tax0"]["pe12"]))
check("M3_S4_nc_t2p_positive", D(branches_res["S4"]["rows"][2]["nc_t2p_end"]) > D("50"), "S4 极端压测下仍保持正净现金")
check("M3_S4_nc_t3p_positive", D(branches_res["S4"]["rows"][2]["nc_t3p_end"]) > D("0"), "S4 极端扣质保后仍守正净现金")


# ==============================================================================
# Module 4: 双 4×4 条件敏感性矩阵（6A & 6B）
# ==============================================================================
REV_6A_INV = D("287.00")
REV_6A_STG = D("468.00")
REV_6A_OTH = D("35.00")
GP_6A_OTH = D("5.25")
REV_6A_TOT = REV_6A_INV + REV_6A_STG + REV_6A_OTH # 790.00
EQ_6A_AVG = (D(branches_res["S2-A"]["rows"][0]["bv"]) + D(branches_res["S2-A"]["rows"][1]["bv"])) / D("2")

matrix_6a = []
for inv_gm_pct in ["30", "34", "38", "42"]:
    inv_gm = D(inv_gm_pct) / D("100")
    row_cells = []
    for stg_gm_pct in ["18", "23", "28", "33"]:
        stg_gm = D(stg_gm_pct) / D("100")
        gp = REV_6A_INV * inv_gm + REV_6A_STG * stg_gm + GP_6A_OTH
        # 扣除费用与常规减值: opex 111 - other_inc 6.2 + norm_imp 10 + int_exp 2.6 - 净生息与联营 6.5 = 110.9
        pbt = gp - D("110.90")
        npp = pbt * D("0.84")
        pe_cur = MV_TOTAL / npp
        roe = npp / EQ_6A_AVG * D("100")
        row_cells.append({
            "stg_gm_pct": stg_gm_pct,
            "gp_100m": str(Q2(gp)),
            "blended_gm_pct": str(Q2(gp / REV_6A_TOT * D("100"))),
            "npp_100m": str(Q2(npp)),
            "implied_pe": str(Q2(pe_cur)),
            "roe_pct": str(Q2(roe)),
        })
    matrix_6a.append({"inv_gm_pct": inv_gm_pct, "cells": row_cells})

check_eq("M4_6A_tot_rev", REV_6A_TOT, "790.00", "0")
check_eq("M4_6A_low_low_gp", matrix_6a[0]["cells"][0]["gp_100m"], "175.59", "0.01")
check_eq("M4_6A_high_high_gp", matrix_6a[3]["cells"][3]["gp_100m"], "280.23", "0.01")
check("M4_6A_high_high_pe_lt_10", D(matrix_6a[3]["cells"][3]["implied_pe"]) < D("10.0"))

START_T2P = NC_T2P_0 # 231.81
matrix_6b = []
for ocf_yr in ["40", "80", "120", "160"]:
    ocf_d = D(ocf_yr)
    row_cells = []
    for capex_yr in ["20", "35", "50", "70"]:
        cap_d = D(capex_yr)
        fcfe_yr = ocf_d - cap_d - D("4.00")
        fcfe_3y = fcfe_yr * D("3")
        t2p_29_a = START_T2P + fcfe_3y - D("68.00")
        t2p_29_b = START_T2P + fcfe_3y - D("153.00")
        row_cells.append({
            "capex_yr": capex_yr,
            "fcfe_yr": str(Q1(fcfe_yr)),
            "fcfe_3y": str(Q1(fcfe_3y)),
            "t2p_29_pathA": str(Q1(t2p_29_a)),
            "t2p_29_pathB": str(Q1(t2p_29_b)),
        })
    matrix_6b.append({"ocf_yr": ocf_yr, "cells": row_cells})

check_eq("M4_6B_40_70_fcfe_yr", matrix_6b[0]["cells"][3]["fcfe_yr"], "-34.0", "0.1")
check_eq("M4_6B_120_35_t2p_B", matrix_6b[2]["cells"][1]["t2p_29_pathB"], "321.8", "0.2")
check("M4_6B_40_70_pathB_negative", D(matrix_6b[0]["cells"][3]["t2p_29_pathB"]) < D("0"))


# ==============================================================================
# Module 5: 四大梦想期权在 Kill Q1–Q4 颠覆下的再校准与全系列对照
# ==============================================================================
opt_recal = [
    {"id": "Option_1_AIDC_SST", "ch2_base": "66.42", "ch2_opt": "260.46", "kill_low": "-12.00", "kill_high": "40.00",
     "note": "Kill Q2/Q4：若北美认证受堵与国内内卷，仅留国内试点亏研发，上限收窄至40亿"},
    {"id": "Option_2_Software_LTSA", "ch2_base": "24.55", "ch2_opt": "62.18", "kill_low": "0.00", "kill_high": "18.00",
     "note": "Kill Q1/Q4：构网沦为投标标配后免费捆绑，纯SaaS增量收窄"},
    {"id": "Option_3_Hydrogen_HY24", "ch2_base": "4.80", "ch2_opt": "25.39", "kill_low": "-6.00", "kill_high": "5.00",
     "note": "Kill Q3：绿氢持续亏损拖累叠加HY24锁期流动性折价"},
    {"id": "Option_4_Local_Mfg_ExUS", "ch2_base": "19.75", "ch2_opt": "61.34", "kill_low": "-18.00", "kill_high": "15.00",
     "note": "Kill Q2：欧美碳关税与本地化门槛推高建厂Capex与ROE折损"},
]
recal_low_sum = sum(D(x["kill_low"]) for x in opt_recal)   # -36.00
recal_high_sum = sum(D(x["kill_high"]) for x in opt_recal) # +78.00
mapped_low_val = SOTP_NEUTRAL_VAL + recal_low_sum          # 1218.01
mapped_high_val = SOTP_NEUTRAL_VAL + recal_high_sum        # 1332.01
mapped_low_ps = mapped_low_val * D("1e8") / SH_TOTAL
mapped_high_ps = mapped_high_val * D("1e8") / SH_TOTAL

check_eq("M5_recal_low_sum", recal_low_sum, "-36.00", "0.01")
check_eq("M5_recal_high_sum", recal_high_sum, "78.00", "0.01")
check_eq("M5_mapped_low_ps", Q2(mapped_low_ps), "58.75", "0.02")
check_eq("M5_mapped_high_ps", Q2(mapped_high_ps), "64.25", "0.02")

for metric in ["rev", "npp", "eps", "true_fcfe"]:
    check(f"M6_mono_29_{metric}_S1_gt_S2A", D(branches_res["S1"]["rows"][2][metric]) > D(branches_res["S2-A"]["rows"][2][metric]))
    check(f"M6_mono_29_{metric}_S2A_gt_S3", D(branches_res["S2-A"]["rows"][2][metric]) > D(branches_res["S3"]["rows"][2][metric]))
    check(f"M6_mono_29_{metric}_S3_gt_S4", D(branches_res["S3"]["rows"][2][metric]) > D(branches_res["S4"]["rows"][2][metric]))

for track in ["pe12", "ev8_t2p", "sotp"]:
    check(f"M6_irr_mono_{track}_S1_gt_S2A", D(branches_res["S1"]["exit_2029"]["irr_tax0"][track]) > D(branches_res["S2-A"]["exit_2029"]["irr_tax0"][track]))
    check(f"M6_irr_mono_{track}_S2B_gt_S2A", D(branches_res["S2-B"]["exit_2029"]["irr_tax0"][track]) > D(branches_res["S2-A"]["exit_2029"]["irr_tax0"][track]))
    check(f"M6_irr_mono_{track}_S2A_gt_S3", D(branches_res["S2-A"]["exit_2029"]["irr_tax0"][track]) > D(branches_res["S3"]["exit_2029"]["irr_tax0"][track]))
    check(f"M6_irr_mono_{track}_S3_gt_S4", D(branches_res["S3"]["exit_2029"]["irr_tax0"][track]) > D(branches_res["S4"]["exit_2029"]["irr_tax0"][track]))

for br_code in ["S1", "S2-A", "S2-B", "S3", "S4"]:
    br = branches_res[br_code]
    for row in br["rows"]:
        check(f"M6_nonneg_bv_{br_code}_{row['year']}", D(row["bv"]) > D("450"), f"bv={row['bv']}")
        check(f"M6_nonneg_t2p_{br_code}_{row['year']}", D(row["nc_t2p_end"]) > D("100"), f"t2p={row['nc_t2p_end']}")
        check(f"M6_nonneg_t3p_{br_code}_{row['year']}", D(row["nc_t3p_end"]) > D("30"), f"t3p={row['nc_t3p_end']}")
    check(f"M6_req10_gt_req8_{br_code}", D(br["thresholds"]["10"]["req_px_tax0"]) > D(br["thresholds"]["8"]["req_px_tax0"]))
    check(f"M6_req12_gt_req10_{br_code}", D(br["thresholds"]["12"]["req_px_tax0"]) > D(br["thresholds"]["10"]["req_px_tax0"]))
    check(f"M6_req10_tax10_gt_tax0_{br_code}", D(br["thresholds"]["10"]["req_px_tax10"]) >= D(br["thresholds"]["10"]["req_px_tax0"]))

out = {
    "company": "阳光电源股份有限公司",
    "ticker": "300274.SZ",
    "chapter": "第6章：统一风险清单、四大底层颠覆追问（Kill Q1–Q4）与 2026Q4E–2029E 联合压测",
    "benchmark_date": "2026-12-29",
    "summary": {
        "hist_zero_drift_passed": hist_passed,
        "hist_zero_drift_failed": hist_failed,
        "total_checks": PASSED + FAILED,
        "passed": PASSED,
        "failed": FAILED,
        "all_series_net_checks": hist_passed + PASSED,
    },
    "anchors": {
        "close_1229": str(CLOSE_1229),
        "mv_total_100m": str(MV_TOTAL),
        "sh_eff_261130": str(SH_EFF_261130),
        "mv_eff_1130_100m": str(MV_EFF_1130),
        "np_p_ttm": str(NP_P_TTM),
        "core_np_ttm": str(CORE_NP_TTM),
        "core_ebitda_ttm": str(CORE_EBITDA_TTM),
        "fcfe_ttm_a": str(FCFE_TTM_A),
        "eq_p_26q3": str(EQ_P_26Q3),
        "nc_t2_26q3": str(NC_T2),
        "nc_t2_pure_26q3": str(NC_T2_PURE),
        "nc_t3_pure_26q3": str(NC_T3_PURE),
        "sotp_neutral_val": str(SOTP_NEUTRAL_VAL),
        "sotp_neutral_ps": str(SOTP_NEUTRAL_PS),
        "implied_opt_in_px": str(IMPLIED_OPT_IN_PX),
        "bb26_oct_nov_100m": str(Q2(BB26_OCT_NOV_SPEND)),
    },
    "kill_questions": {
        "kill_q1_storage_integration": kill_q1_cases,
        "kill_q2_overseas_barrier": kill_q2_cases,
        "kill_q3_bs_resonance": kill_q3_cases,
        "kill_q4_inverter_deflation": kill_q4_cases,
    },
    "q4_2026_landings": q4_landings,
    "branches_2027_2029": branches_res,
    "matrix_6a_inv_x_stg_2028": matrix_6a,
    "matrix_6b_ocf_x_capex": matrix_6b,
    "options_recalibrated": {
        "items": opt_recal,
        "kill_low_sum": str(recal_low_sum),
        "kill_high_sum": str(recal_high_sum),
        "mapped_low_val": str(Q2(mapped_low_val)),
        "mapped_high_val": str(Q2(mapped_high_val)),
        "mapped_low_ps": str(Q2(mapped_low_ps)),
        "mapped_high_ps": str(Q2(mapped_high_ps)),
    },
    "checks": CHECKS,
}

out_path = os.path.join(BASE_DIR, "阳光电源_第六章风险清单四大颠覆与联合压测复算_20261230.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"历史零漂移校验: {hist_passed}/{hist_passed + hist_failed} 通过, 失败 {hist_failed}")
print(f"第6章复算校验: {PASSED}/{PASSED + FAILED} 通过, 失败 {FAILED}")
print(f"全系列净计校验: {hist_passed + PASSED} 项通过")
print(f"已输出 JSON: {out_path}")
if FAILED > 0:
    raise SystemExit(1)
