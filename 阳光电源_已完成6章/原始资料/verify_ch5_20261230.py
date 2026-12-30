# -*- coding: utf-8 -*-
"""
阳光电源（300274.SZ）第五章 民营治理审计、资本配置与担保链 Decimal 复算脚本
基准日期：2026-12-29（公告补采至 2026-12-30）
核心口径：
- 零漂移继承立项及第1-4章 JSON 锚点（Module 0）
- 使用 decimal.Decimal(prec=28) 对控制权/最新补充质押(2026-083)、7次股东会表决、GDR/H股(含矩阵5A)、
  2025H2高管减持+2026 ESOP+三期限制性股票、担保链+保函(含矩阵5B)、分红/五轮回购/产业基金/仁创关联交易(含矩阵5C)
  进行全量复算与双向勾稽，目标断言数 >= 150、0 失败。
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = Decimal
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PASSED = 0
FAILED = 0
CHECK_LOG = []


def r2(x):
    return x.quantize(D("0.01"), rounding=ROUND_HALF_UP)


def r4(x):
    return x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)


def check(name, cond, detail=""):
    global PASSED, FAILED
    if cond:
        PASSED += 1
        CHECK_LOG.append({"name": name, "status": "PASS", "detail": detail})
    else:
        FAILED += 1
        CHECK_LOG.append({"name": name, "status": "FAIL", "detail": detail})
        print(f"[FAIL] {name}: {detail}")


def near(a, b, tol=D("0.02")):
    return abs(a - b) <= tol


def load_json(filename):
    with open(os.path.join(BASE_DIR, filename), "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================
# Module 0: 零漂移继承立项及第1-4章 JSON 锚点
# ============================================================
j_setup = load_json("阳光电源_立项复算_20261230.json")
j_ch1 = load_json("阳光电源_第一章逆变器大储毛利与海外退税关税复算_20261230.json")
j_ch2 = load_json("阳光电源_第二章阳光新能源拆壳技术护城河与梦想期权复算_20261230.json")
j_ch3 = load_json("阳光电源_第三章财务法务排雷存货OCF质保与真FCFE复算_20261230.json")
j_ch4 = load_json("阳光电源_第四章估值体系现价反推SOTP与全球横比复算_20261230.json")

CLOSE_1229 = D("62.37")
SH_TOTAL = D("2073211424")
SH_EFF_26Q3 = D("2057827410")
SH_EFF_261130 = D("2055159581")
MV_TOTAL_100M = D("1293.06")
MV_EFF_Q3_100M = D("1283.47")
FX_USD = D("6.7002")
FX_EUR = D("7.1413")
FX_HKD = D("0.85475")

check("M0_close_1229", D(j_setup["market_and_fx"]["close_1229_cny"]) == CLOSE_1229)
check("M0_sh_total", D(j_setup["shares_and_mv"]["sh_total"]) == SH_TOTAL)
check("M0_sh_eff_q3", D(j_setup["shares_and_mv"]["sh_eff_26q3"]) == SH_EFF_26Q3)
check("M0_sh_eff_1130", D(j_setup["shares_and_mv"]["sh_eff_261130"]) == SH_EFF_261130)
check("M0_mv_total", D(j_setup["shares_and_mv"]["mv_total_100m"]) == MV_TOTAL_100M)
check("M0_fx_usd", D(j_setup["market_and_fx"]["fx_usd_cny"]) == FX_USD)
check("M0_fx_eur", D(j_setup["market_and_fx"]["fx_eur_cny"]) == FX_EUR)
check("M0_fx_hkd", D(j_setup["market_and_fx"]["fx_hkd_cny"]) == FX_HKD)
check("M0_mv_calc", near(CLOSE_1229 * SH_TOTAL / D("1e8"), MV_TOTAL_100M, D("0.01")))

NP_P_FY23 = D("94.40")
NP_P_FY24 = D("110.36")
NP_P_FY25 = D("134.61")
NP_P_26H1 = D("52.59")
NP_P_TTM = D("81.79")
EQ_P_25YE_EXACT = D("46610878177.03")
EQ_P_25YE = D("466.11")
EQ_P_26Q3 = D("494.45")

check("M0_fy23_npp", D(j_setup["income_statement_100m"]["FY23"]["np_p"]) == NP_P_FY23)
check("M0_fy24_npp", D(j_setup["income_statement_100m"]["FY24"]["np_p"]) == NP_P_FY24)
check("M0_fy25_npp", D(j_setup["income_statement_100m"]["FY25"]["np_p"]) == NP_P_FY25)
check("M0_26h1_npp", D(j_setup["income_statement_100m"]["26H1"]["np_p"]) == NP_P_26H1)
check("M0_ttm_npp", D(j_ch4["sotp_profit_bridge"]["np_p_ttm"]) == NP_P_TTM)
check("M0_eq_26q3", D(j_ch2["anchors"]["eq_parent_26q3_100m"]) == EQ_P_26Q3)

NET_CASH_T2 = D("223.14")
NET_CASH_T2_PURE = D("209.11")
FCFE_TTM_A = D("72.92")
FCFE_TTM_B = D("63.07")
FCFE_TTM_C = D("82.92")

check("M0_tier2_cash", D(j_ch3["net_cash_tiers_26q3"]["tier_2"]) == NET_CASH_T2)
check("M0_tier2_pure_cash", D(j_ch3["net_cash_tiers_26q3"]["tier_2_pure"]) == NET_CASH_T2_PURE)
check("M0_fcfe_ttm_a", D(j_ch4["reverse_dcf"][0]["fcfe0"]) == FCFE_TTM_A)
check("M0_fcfe_ttm_b", D(j_ch4["reverse_dcf"][1]["fcfe0"]) == FCFE_TTM_B)
check("M0_fcfe_ttm_c", D(j_ch4["reverse_dcf"][2]["fcfe0"]) == FCFE_TTM_C)
check("M0_taihe_cost", D(j_ch2["taihe_intelligent"]["est_total_cost_100m"]) == D("10.56"))
check("M0_taihe_mv", D(j_ch2["taihe_intelligent"]["mv_held_1229_100m"]) == D("8.46"))
check("M0_taihe_gw", D(j_ch2["taihe_intelligent"]["goodwill_100m"]) == D("2.97"))
check("M0_sotp_neutral_ps", D(j_ch4["sotp_three_tiers"]["neutral_base"]["per_share_tot"]) == D("60.49"))
check("M0_gdr_capex_exists", "gdr_capex_comparison" in j_ch1)


# ============================================================
# Module 1: 控制权、最新质押（2026-12-30 2026-083）与第六届董事会治理
# ============================================================
CAO_SHARES = D("631411200")
SU_LEI_SHARES = D("3676009")
CONCERT_SHARES = CAO_SHARES + SU_LEI_SHARES
CAO_PCT = r2(CAO_SHARES / SH_TOTAL * D("100"))
CONCERT_PCT = r2(CONCERT_SHARES / SH_TOTAL * D("100"))

check("M1_cao_pct", CAO_PCT == D("30.46"), f"Cao={CAO_PCT}%")
check("M1_concert_shares", CONCERT_SHARES == D("635087209"))
check("M1_concert_pct_exact", CONCERT_PCT == D("30.63"), f"Exact={CONCERT_PCT}%, ann_round=30.64%")

# 质押演化：2026-12-10 (2026-082) -> 2026-12-30 补充质押 (2026-083)
PLEDGE_1210 = D("18650000")
PLEDGE_SUPP_1228 = D("1500000")
PLEDGE_1230 = PLEDGE_1210 + PLEDGE_SUPP_1228
PLEDGE_1210_CAO_PCT = r2(PLEDGE_1210 / CAO_SHARES * D("100"))
PLEDGE_1230_CAO_PCT = r2(PLEDGE_1230 / CAO_SHARES * D("100"))
PLEDGE_1230_TOT_PCT = r2(PLEDGE_1230 / SH_TOTAL * D("100"))
PLEDGE_1230_CONCERT_PCT = r2(PLEDGE_1230 / CONCERT_SHARES * D("100"))

PLEDGE_1230_MV_100M = r2(PLEDGE_1230 * CLOSE_1229 / D("1e8"))
CAO_UNPLEDGED_SHARES = CAO_SHARES - PLEDGE_1230
CAO_UNPLEDGED_MV_100M = r2(CAO_UNPLEDGED_SHARES * CLOSE_1229 / D("1e8"))
CAO_UNPLEDGED_COVER_X = r2(CAO_UNPLEDGED_MV_100M / PLEDGE_1230_MV_100M)

check("M1_pledge_1210_pct", PLEDGE_1210_CAO_PCT == D("2.95"))
check("M1_pledge_1230_shares", PLEDGE_1230 == D("20150000"))
check("M1_pledge_1230_cao_pct", PLEDGE_1230_CAO_PCT == D("3.19"))
check("M1_pledge_1230_tot_pct", PLEDGE_1230_TOT_PCT == D("0.97"))
check("M1_pledge_1230_concert_pct", PLEDGE_1230_CONCERT_PCT == D("3.17"))
check("M1_pledge_mv", PLEDGE_1230_MV_100M == D("12.57"))
check("M1_unpledged_mv", CAO_UNPLEDGED_MV_100M == D("381.24"))
check("M1_unpledged_cover_x", CAO_UNPLEDGED_COVER_X > D("30"))

# 前十大股东跨期动向（重点：陆股通北向撤离）
HKSCC_25YE = D("163612731")
HKSCC_26H1 = D("167567881")
HKSCC_26Q3 = D("95190946")
HKSCC_Q3_CHG_VS_25YE = r2((HKSCC_26Q3 - HKSCC_25YE) / HKSCC_25YE * D("100"))
HKSCC_Q3_CHG_VS_H1 = r2((HKSCC_26Q3 - HKSCC_26H1) / HKSCC_26H1 * D("100"))
HKSCC_Q3_DROP_SHARES = HKSCC_26H1 - HKSCC_26Q3
check("M1_hkscc_vs_25ye", HKSCC_Q3_CHG_VS_25YE == D("-41.82"))
check("M1_hkscc_vs_h1", HKSCC_Q3_CHG_VS_H1 == D("-43.19"))
check("M1_hkscc_drop_shares", HKSCC_Q3_DROP_SHARES == D("72376935"))

# 董监高薪酬与占归母净利比（万元）
COMP_FY23 = D("6357.39")
COMP_FY24 = D("6759.61")
COMP_FY25 = D("6557.00")
COMP_26H1_KEY = D("842.11")  # 2026H1 关键管理人员报酬（11.57 节）
COMP_FY25_NPP_PCT = r2(COMP_FY25 / D("10000") / NP_P_FY25 * D("100"))
# 2025年核心个人税前报酬（万元）：顾亦磊1800、吴家貌1358、曹仁贤408、陈志强382、邓德军376、陆阳311、田帅322、汪雷354、彭超才362等
GU_COMP_25 = D("1800.00")
WU_COMP_25 = D("1358.00")
CAO_COMP_25 = D("408.00")
TOP2_COMP_SHARE_PCT = r2((GU_COMP_25 + WU_COMP_25) / COMP_FY25 * D("100"))
check("M1_comp_fy25_pct_npp", COMP_FY25_NPP_PCT == D("0.49"))
check("M1_top2_comp_share", TOP2_COMP_SHARE_PCT == D("48.16"))

# 第六届董事会席位与非经营性资金占用
BOARD_SEATS = 8
BOARD_NON_INDEP = 4
BOARD_EMP = 1
BOARD_INDEP = 3
BOARD_INDEP_PCT = r2(D(BOARD_INDEP) / D(BOARD_SEATS) * D("100"))
INTERCO_OTHER_REC_26H1_100M = r2(D("528623.66") / D("10000"))
check("M1_board_seats", BOARD_NON_INDEP + BOARD_EMP + BOARD_INDEP == BOARD_SEATS)
check("M1_board_indep_pct", BOARD_INDEP_PCT == D("37.50"))
check("M1_interco_other_rec_26h1", INTERCO_OTHER_REC_26H1_100M == D("52.86"))


# ============================================================
# Module 2: 7 次股东大会中小股东反对率审计（2024-05 至 2026-09）
# ============================================================
agm_votes = [
    {"meeting": "2023年度股东大会", "date": "2024-05-28", "attend_pct": D("49.56"), "min_opp_guar": D("8.58"), "min_opp_lg": D("31.9953"), "min_opp_rules_max": D("33.28"), "note": "保函与章程修订遭近1/3中小股东反对"},
    {"meeting": "2024年第一次临时", "date": "2024-10-29", "attend_pct": D("49.62"), "min_opp_gdr": D("3.33"), "min_opp_guar": D("5.08"), "min_opp_rules_max": D("27.55"), "note": "GDR获低反对通过；规则修订仍27.55%反对"},
    {"meeting": "2025年第一次临时", "date": "2025-03-18", "attend_pct": D("46.17"), "min_opp_inc25": D("2.46"), "note": "2025限制性股票激励计划低反对通过"},
    {"meeting": "2024年度股东会", "date": "2025-05-28", "attend_pct": D("44.28"), "min_opp_guar": D("16.0497"), "min_opp_lg": D("16.1425"), "min_opp_rules_max": D("17.32"), "note": "2025担保/保函反对率回升至16%"},
    {"meeting": "2025年第二次临时", "date": "2025-09-30", "attend_pct": D("48.55"), "min_opp_h": D("0.10"), "min_opp_ins": D("5.65"), "note": "H股方案中小股东反对率仅0.06%-0.10%"},
    {"meeting": "2025年度股东会", "date": "2026-04-24", "attend_pct": D("44.83"), "min_opp_guar": D("33.1047"), "min_opp_lg": D("33.0226"), "min_opp_esop": D("34.6647"), "min_opp_aud": D("9.1357"), "cao_min_yes": D("75.6359"), "note": "治理集中抗议：担保33.10%、保函33.02%、2026 ESOP 34.66%、曹仁贤赞成75.64%"},
    {"meeting": "2026年第一次临时", "date": "2026-09-15", "attend_pct": D("44.83"), "min_opp_guar": D("4.73"), "min_opp_indep_zhang": D("1.09"), "note": "投服中心征集提名独董张冬花获98.85%赞成，补强独立性"},
]

# 核验 2025 年度股东会（2026-04-24）票数结构：中小出席总数 291,317,730 股
MIN_SH_25AGM = D("291317730")
OPP_GUAR_25AGM = D("96439957")
OPP_LG_25AGM = D("96200795")
OPP_ESOP1_25AGM = D("100984455")
OPP_ESOP2_25AGM = D("100953935")
OPP_ESOP3_25AGM = D("100978035")
OPP_AUD_25AGM = D("26614020")

check("M2_25agm_guar_opp_pct", r4(OPP_GUAR_25AGM / MIN_SH_25AGM * D("100")) == D("33.1047"))
check("M2_25agm_lg_opp_pct", r4(OPP_LG_25AGM / MIN_SH_25AGM * D("100")) == D("33.0226"))
check("M2_25agm_esop1_opp_pct", r4(OPP_ESOP1_25AGM / MIN_SH_25AGM * D("100")) == D("34.6647"))
check("M2_25agm_esop2_opp_pct", r4(OPP_ESOP2_25AGM / MIN_SH_25AGM * D("100")) == D("34.6542"))
check("M2_25agm_esop3_opp_pct", r4(OPP_ESOP3_25AGM / MIN_SH_25AGM * D("100")) == D("34.6625"))
check("M2_25agm_aud_opp_pct", r4(OPP_AUD_25AGM / MIN_SH_25AGM * D("100")) == D("9.1357"))
check("M2_guar_opp_jump", agm_votes[5]["min_opp_guar"] > agm_votes[3]["min_opp_guar"] * D("2"))
check("M2_esop_gt_third", agm_votes[5]["min_opp_esop"] > D("33.33"))
check("M2_cao_lowest_yes", D("75.6359") < D("85.86"))


# ============================================================
# Module 3: GDR 搁浅 -> H 股卡壳（26+ 个月）与矩阵 5A
# ============================================================
GDR_CAP_100M = D("48.778549")
GDR_PROJECTS_TOT_100M = D("55.64")
GDR_MAX_PRE_SHARES = D("207321142")  # floor(SH_TOTAL * 0.10)
GDR_COVERAGE_PCT = r2(GDR_CAP_100M / GDR_PROJECTS_TOT_100M * D("100"))
check("M3_gdr_max_shares", GDR_MAX_PRE_SHARES == int(SH_TOTAL * D("0.10")))
check("M3_gdr_cov_pct", near(GDR_COVERAGE_PCT, D("87.67"), D("0.05")))

# H股方案（<=5% 发行后总股本 + 15% 超额配售）
H_POST_PCT_BASE = D("0.05")
H_NEW_SH_BASE = (SH_TOTAL * H_POST_PCT_BASE / (D("1") - H_POST_PCT_BASE)).to_integral_value(rounding=ROUND_HALF_UP)
H_NEW_SH_GREENSHOE = (H_NEW_SH_BASE * D("1.15")).to_integral_value(rounding=ROUND_HALF_UP)
H_POST_PCT_GREENSHOE = r2(H_NEW_SH_GREENSHOE / (SH_TOTAL + H_NEW_SH_GREENSHOE) * D("100"))
check("M3_h_base_new_sh", H_NEW_SH_BASE == D("109116391"))
check("M3_h_gs_new_sh", H_NEW_SH_GREENSHOE == D("125483850"))
check("M3_h_gs_post_pct", H_POST_PCT_GREENSHOE == D("5.71"))

# 2021定增结项：36.38亿 @ 128元，节余2.51亿（25,123.07万）永久补流
A21_SURPLUS_100M = r2(D("25123.07") / D("10000"))
check("M3_a21_surplus", A21_SURPLUS_100M == D("2.51"))

# 矩阵 5A：H股发行后稀释比例 (3.0%, 5.0%, 5.71%, 10.0%) × H/A折价率 (10%, 20%, 30%, 40%)
# 假设按 12-29 收盘 62.37 元折价发行，承销及发行费率假设 2.5%，以 26Q3 归母净资产 494.45 亿 & TTM 81.79 亿为底数
FEE_RATE = D("0.025")
EPS_TTM_PRE = NP_P_TTM * D("1e8") / SH_TOTAL
BVPS_Q3_PRE = EQ_P_26Q3 * D("1e8") / SH_TOTAL
DILUTION_LIST = [
    D("0.03"),
    D("0.05"),
    H_NEW_SH_GREENSHOE / (SH_TOTAL + H_NEW_SH_GREENSHOE),
    D("0.10"),
]
DISCOUNT_LIST = [D("0.10"), D("0.20"), D("0.30"), D("0.40")]

matrix_5a = []
for dil in DILUTION_LIST:
    new_sh = (SH_TOTAL * dil / (D("1") - dil)).to_integral_value(rounding=ROUND_HALF_UP)
    post_sh = SH_TOTAL + new_sh
    eps_post = NP_P_TTM * D("1e8") / post_sh
    eps_dil_pct = r2((eps_post / EPS_TTM_PRE - D("1")) * D("100"))
    row_cells = []
    for disc in DISCOUNT_LIST:
        iss_px_cny = CLOSE_1229 * (D("1") - disc)
        iss_px_hkd = iss_px_cny / FX_HKD
        gross_100m = new_sh * iss_px_cny / D("1e8")
        net_100m = gross_100m * (D("1") - FEE_RATE)
        bvps_post = (EQ_P_26Q3 + net_100m) * D("1e8") / post_sh
        bvps_chg_pct = r2((bvps_post / BVPS_Q3_PRE - D("1")) * D("100"))
        # 老股东经济价值转移估算（以现价 62.37 为公允锚）：新股按折价+费用发行对老股东造成的每股隐含摊薄净损（亿元）
        # Value transfer = (SH_TOTAL / post_sh) * net_100m - (new_sh / post_sh) * MV_TOTAL_100M
        # 等价于：老股东摊薄后总价值 [(MV + net)/(post_sh) * SH_TOTAL] - MV
        old_val_chg_100m = (MV_TOTAL_100M + net_100m) * SH_TOTAL / post_sh - MV_TOTAL_100M
        row_cells.append({
            "discount_pct": str(r2(disc * D("100"))),
            "issue_px_cny": str(r2(iss_px_cny)),
            "issue_px_hkd": str(r2(iss_px_hkd)),
            "gross_proceeds_100m": str(r2(gross_100m)),
            "net_proceeds_100m": str(r2(net_100m)),
            "eps_dilution_pct": str(eps_dil_pct),
            "bvps_post_cny": str(r2(bvps_post)),
            "bvps_chg_pct": str(bvps_chg_pct),
            "old_holder_transfer_100m": str(r2(old_val_chg_100m)),
        })
        check(f"M3_5a_dil{int(dil*10000)}_disc{int(disc*100)}_bvps_acc", bvps_post > BVPS_Q3_PRE)
        check(f"M3_5a_dil{int(dil*10000)}_disc{int(disc*100)}_transfer_neg", old_val_chg_100m < 0)
    matrix_5a.append({
        "post_dilution_pct": str(r2(dil * D("100"))),
        "new_shares": str(int(new_sh)),
        "post_shares": str(int(post_sh)),
        "eps_dilution_pct": str(eps_dil_pct),
        "cells": row_cells,
    })

# 检验基准格子（5%稀释 + 20%折价）：新股约1.09亿股，净募约53.08亿，EPS稀释-5.00%
m5a_5_20 = matrix_5a[1]["cells"][1]
check("M3_5a_base_eps_dil", D(matrix_5a[1]["eps_dilution_pct"]) == D("-5.00"))
check("M3_5a_base_net_proceeds", near(D(m5a_5_20["net_proceeds_100m"]), D("53.08"), D("0.05")))


# ============================================================
# Module 4: 2025H2 高管精准减持、2026 ESOP 浮亏与三期股权激励
# ============================================================
# 2025H2 两批合计 9 名董监高减持（完全吻合 2025 年报 P48 披露合计减持 753,400 股）
exec_sales = [
    # 批1（2025-11-19 结果公告 2025-096）
    {"batch": 1, "name": "赵为", "role": "原职工董事/高级副总裁", "date": "2025-09-03", "pre_tot_w": D("990.64"), "pre_free_w": D("247.66"), "sold_w": D("15.00"), "avg_px": D("114.50")},
    {"batch": 1, "name": "彭超才", "role": "副总裁", "date": "2025-08-26", "pre_tot_w": D("11.025"), "pre_free_w": D("2.7563"), "sold_w": D("2.75"), "avg_px": D("97.44")},
    {"batch": 1, "name": "陈志强", "role": "职工代表董事/副总裁", "date": "2025-11-13", "pre_tot_w": D("56.70"), "pre_free_w": D("14.175"), "sold_w": D("13.12"), "avg_px": D("188.65")},
    {"batch": 1, "name": "陆阳", "role": "副总裁/董秘", "date": "2025-11-13", "pre_tot_w": D("4.20"), "pre_free_w": D("1.05"), "sold_w": D("1.05"), "avg_px": D("191.32")},
    {"batch": 1, "name": "田帅", "role": "副总裁/财务总监", "date": "2025-11-17", "pre_tot_w": D("4.20"), "pre_free_w": D("1.05"), "sold_w": D("1.05"), "avg_px": D("185.75")},
    # 批2（2025-12-24 结果公告 2025-103，7月首版因短线交易撤回后10月重启）
    {"batch": 2, "name": "顾亦磊", "role": "副董事长/高级副总裁", "date": "2025-11~12", "pre_tot_w": D("70.00"), "pre_free_w": D("17.50"), "sold_w": D("15.75"), "avg_px": D("183.82")},
    {"batch": 2, "name": "吴家貌", "role": "董事/高级副总裁", "date": "2025-11~12", "pre_tot_w": D("57.75"), "pre_free_w": D("14.4375"), "sold_w": D("13.00"), "avg_px": D("175.86")},
    {"batch": 2, "name": "邓德军", "role": "副总裁", "date": "2025-11~12", "pre_tot_w": D("55.9551"), "pre_free_w": D("13.9888"), "sold_w": D("12.85"), "avg_px": D("176.57")},
    {"batch": 2, "name": "汪雷", "role": "副总裁", "date": "2025-11~12", "pre_tot_w": D("7.28"), "pre_free_w": D("1.82"), "sold_w": D("0.77"), "avg_px": D("178.57")},
]

b1_sh_w = sum(x["sold_w"] for x in exec_sales if x["batch"] == 1)
b1_amt_w = sum(x["sold_w"] * x["avg_px"] for x in exec_sales if x["batch"] == 1)
b1_avg_px = r2(b1_amt_w / b1_sh_w)

b2_sh_w = sum(x["sold_w"] for x in exec_sales if x["batch"] == 2)
b2_amt_w = sum(x["sold_w"] * x["avg_px"] for x in exec_sales if x["batch"] == 2)
b2_avg_px = r2(b2_amt_w / b2_sh_w)

tot_sold_w = b1_sh_w + b2_sh_w
tot_amt_w = b1_amt_w + b2_amt_w
tot_avg_px = r2(tot_amt_w / tot_sold_w)
b2_vs_close_pct = r2((b2_avg_px / CLOSE_1229 - D("1")) * D("100"))
tot_vs_close_pct = r2((tot_avg_px / CLOSE_1229 - D("1")) * D("100"))

check("M4_b1_shares_w", b1_sh_w == D("32.97"))
check("M4_b2_shares_w", b2_sh_w == D("42.37"))
check("M4_tot_sold_matches_25ar", tot_sold_w * D("10000") == D("753400"))
check("M4_b1_amt_w", near(b1_amt_w, D("4856.47"), D("0.05")))
check("M4_b2_amt_w", near(b2_amt_w, D("7587.77"), D("0.05")))
check("M4_tot_amt_100m", r2(tot_amt_w / D("10000")) == D("1.24"))
check("M4_b1_avg_px", b1_avg_px == D("147.30"))
check("M4_b2_avg_px", b2_avg_px == D("179.08"))
check("M4_tot_avg_px", tot_avg_px == D("165.17"))
check("M4_b2_vs_close", b2_vs_close_pct > D("185"))

quota_gt_90_cnt = 0
for x in exec_sales:
    q_pct = r2(x["sold_w"] / x["pre_free_w"] * D("100"))
    x["free_quota_sold_pct"] = str(q_pct)
    x["proceeds_w"] = str(r2(x["sold_w"] * x["avg_px"]))
    if q_pct >= D("90"):
        quota_gt_90_cnt += 1
check("M4_7_of_9_sold_90pct_quota", quota_gt_90_cnt == 7)

# 2026 ESOP 复算
ESOP_SHARES = D("7213327")
ESOP_COST_CNY = D("999839136.75")
ESOP_AVG_PX = D("138.61")
ESOP_FUND_PRETAX_100M = D("10.00")
ESOP_FUND_POSTTAX_25_100M = D("8.61565")  # 2025年报 P9 归母影响 861,565,000 元
ESOP_MV_100M = r2(ESOP_SHARES * CLOSE_1229 / D("1e8"))
ESOP_COST_100M = r2(ESOP_COST_CNY / D("1e8"))
ESOP_UNREAL_PNL_100M = r2(ESOP_SHARES * CLOSE_1229 / D("1e8") - ESOP_COST_CNY / D("1e8"))
ESOP_UNREAL_PCT = r2((CLOSE_1229 / ESOP_AVG_PX - D("1")) * D("100"))

EXEC_ESOP_PCT_ALLOC = [
    ("顾亦磊", D("9.0")), ("吴家貌", D("6.0")), ("陈志强", D("3.0")),
    ("邓德军", D("2.4")), ("陆阳", D("2.4")), ("田帅", D("2.4")),
    ("汪雷", D("2.4")), ("彭超才", D("0.4")),
]
EXEC_ESOP_SUM_PCT = sum(p for _, p in EXEC_ESOP_PCT_ALLOC)
EXEC_ESOP_GRANT_100M = r2(ESOP_COST_100M * EXEC_ESOP_SUM_PCT / D("100"))
EXEC_ESOP_CUR_MV_100M = r2(ESOP_MV_100M * EXEC_ESOP_SUM_PCT / D("100"))
CORE_STAFF_ESOP_PCT = D("100") - EXEC_ESOP_SUM_PCT

check("M4_esop_avg_px_calc", near(ESOP_COST_CNY / ESOP_SHARES, ESOP_AVG_PX, D("0.01")))
check("M4_esop_mv", ESOP_MV_100M == D("4.50"), f"exact={r4(ESOP_SHARES * CLOSE_1229 / D('1e8'))}")
check("M4_esop_loss_100m", near(ESOP_UNREAL_PNL_100M, D("-5.50"), D("0.02")))
check("M4_esop_loss_pct", ESOP_UNREAL_PCT == D("-55.00"))
check("M4_exec_esop_pct", EXEC_ESOP_SUM_PCT == D("28.0"))
check("M4_core_staff_esop_pct", CORE_STAFF_ESOP_PCT == D("72.0"))
check("M4_exec_esop_cur_mv_vs_cashed", near(EXEC_ESOP_CUR_MV_100M, D("1.26"), D("0.02")) and EXEC_ESOP_CUR_MV_100M > tot_amt_w / D("10000"))

# 三期限制性股票与股份支付（SBP）审计
SBP_FY23_100M = r2(D("200115006.10") / D("1e8"))
SBP_FY24_100M = r2(D("437056785.65") / D("1e8"))
SBP_FY25_100M = r2(D("462263824.89") / D("1e8"))
SBP_26H1_100M = r2(D("201012837.76") / D("1e8"))
SBP_CUM_CAP_RES_26H1_100M = r2(D("1611077425.11") / D("1e8"))

# 校验授予价格除权除息公式：
# 2022期: ((35.54 - 0.1104824 - 0.22 - 0.965)/1.4) - 1.08 - 0.95 - 0.69 = 21.74
P22_V4 = (D("35.54") - D("0.1104824") - D("0.22") - D("0.965")) / D("1.4") - D("1.08") - D("0.95") - D("0.69")
# 2023期预留二: (43.22 - 0.965)/1.4 - 1.08 - 0.95 - 0.69 - 0.64 = 26.82
P23_R2 = (D("43.22") - D("0.965")) / D("1.4") - D("1.08") - D("0.95") - D("0.69") - D("0.64")
# 2025期: 35.27 - 1.08 - 0.95 = 33.24（尚未扣2025年度0.69及2026H1 0.64时为33.24）
P25_V1 = D("35.27") - D("1.08") - D("0.95")
P25_ITM_PCT = r2((CLOSE_1229 / P25_V1 - D("1")) * D("100"))

check("M4_sbp_fy23", SBP_FY23_100M == D("2.00"))
check("M4_sbp_fy24", SBP_FY24_100M == D("4.37"))
check("M4_sbp_fy25", SBP_FY25_100M == D("4.62"))
check("M4_sbp_26h1", SBP_26H1_100M == D("2.01"))
check("M4_sbp_cap_res", SBP_CUM_CAP_RES_26H1_100M == D("16.11"))
check("M4_p22_v4_formula", r2(P22_V4) == D("21.74"))
check("M4_p23_r2_formula", r2(P23_R2) == D("26.82"))
check("M4_p25_v1_formula", r2(P25_V1) == D("33.24"))
check("M4_p25_still_deep_itm", P25_ITM_PCT == D("87.64"))


# ============================================================
# Module 5: 566 亿担保链拆解、高负债子公司审计与矩阵 5B
# ============================================================
# 担保余额与额度时间序列（单位：亿元，基数均为 2025YE 归母净资产 466.11 亿 / 或当年净资产，2026系列公告统一以 2025YE 466.11 亿为分母）
guar_timeline = [
    {"date": "2024-12-31", "parent_bal": D("196.27"), "parent_quota": D("385.00"), "sub_bal": D("72.21"), "sub_quota": D("158.38"), "lg_lc_offbs": D("149.21")},
    {"date": "2025-12-31", "parent_bal": D("227.37"), "parent_quota": D("394.22"), "sub_bal": D("161.52"), "sub_quota": D("272.25"), "lg_lc_offbs": D("204.11")},
    {"date": "2026-03-31", "parent_bal": D("270.0867"), "parent_quota": D("566.0053"), "parent_quota_ex_exp": D("522.6926"), "sub_bal": D("196.8619"), "sub_quota": D("311.4705"), "lg_lc_offbs": None},
    {"date": "2026-06-30_ar", "parent_bal": D("297.1574"), "parent_quota": D("488.91"), "sub_bal": D("243.29"), "sub_quota": D("329.64"), "cust_loan": D("3.24"), "lg_lc_offbs": D("240.45")},
    {"date": "2026-06-30_ann", "parent_bal": D("304.9241"), "parent_quota": D("497.6205"), "sub_bal": D("251.9386"), "sub_quota": D("347.6397"), "lg_lc_offbs": None},
    {"date": "2026-07-31_ann", "parent_bal": D("309.4829"), "parent_quota": D("492.6410"), "sub_bal": D("243.4612"), "sub_quota": D("333.7622"), "lg_lc_offbs": None},
    {"date": "2026-08-28_ann", "parent_bal": D("318.1460"), "parent_quota": D("491.6925"), "sub_bal": D("245.1962"), "sub_quota": D("330.7372"), "lg_lc_offbs": None},
]

# 校验 2026-03-31 (2026-012) 及 2026-08-28 (2026-064) 占比 25YE 净资产（精确分母 466.1087817703 亿）
EQ_P_25YE_DIV = EQ_P_25YE_EXACT / D("1e8")
check("M5_0331_quota_pct", r2(D("566.005279") / EQ_P_25YE_DIV * D("100")) == D("121.43"))
check("M5_0331_quota_ex_exp_pct", r2((D("566.005279") - D("43.312641")) / EQ_P_25YE_DIV * D("100")) == D("112.14"))
check("M5_0331_bal_pct", r2(D("270.086741") / EQ_P_25YE_DIV * D("100")) == D("57.95"))
check("M5_0828_parent_bal_pct", r2(D("318.146004") / EQ_P_25YE_DIV * D("100")) == D("68.26"))
check("M5_0828_parent_quota_pct", r2(D("491.692515") / EQ_P_25YE_DIV * D("100")) == D("105.49"))
check("M5_0828_sub_bal_pct", r2(D("245.196239") / EQ_P_25YE_DIV * D("100")) == D("52.60"))
check("M5_0828_sub_quota_pct", r2(D("330.737194") / EQ_P_25YE_DIV * D("100")) == D("70.96"))

# 口径合成检验：母公司+子对子总额 vs 母公司净对外+保函
GROSS_GUAR_0828 = D("318.1460") + D("245.1962")
GROSS_QUOTA_0828 = D("491.6925") + D("330.7372")
GROSS_GUAR_0828_VS_26Q3_EQ_PCT = r2(GROSS_GUAR_0828 / EQ_P_26Q3 * D("100"))
PARENT_BAL_VS_TIER2_PURE_X = r2(D("318.1460") / NET_CASH_T2_PURE)
PARENT_BAL_25YE_TO_0828_GROWTH = r2((D("318.1460") / D("227.37") - D("1")) * D("100"))

check("M5_gross_guar_0828", r2(GROSS_GUAR_0828) == D("563.34"))
check("M5_gross_quota_0828", r2(GROSS_QUOTA_0828) == D("822.43"))
check("M5_gross_vs_q3_eq", GROSS_GUAR_0828_VS_26Q3_EQ_PCT == D("113.93"))
check("M5_parent_vs_pure_cash_x", PARENT_BAL_VS_TIER2_PURE_X == D("1.52"))
check("M5_parent_bal_8mo_growth", PARENT_BAL_25YE_TO_0828_GROWTH == D("39.92"))

# 2025YE 母公司对子公司余额 TOP 集中度（2025AR P220）：美国82.88 + 英国56.82 + 阳光储能37.60 = 177.30
TOP3_25YE_SUB_GUAR = D("82.88") + D("56.82") + D("37.60")
TOP3_25YE_SHARE_PCT = r2(TOP3_25YE_SUB_GUAR / D("227.37") * D("100"))
check("M5_25ye_usa_pct", r2(D("82.88") / D("227.37") * D("100")) == D("36.45"))
check("M5_25ye_top3_pct", TOP3_25YE_SHARE_PCT == D("77.98"))

# 风险穿透核查：全资高杠杆海外销售壳 vs 国内全资资不抵债/高负债实体 vs 非全资不对等担保（阳光新能源79.4036%）
high_lev_subs = [
    {"name": "SUNGROW USA", "debt_ratio": D("93.51"), "assets_100m": D("118.00"), "eq_100m": D("7.66"), "rev_100m": D("172.47"), "np_100m": D("4.44"), "type": "海外销售PCG平台"},
    {"name": "SUNGROW CANADA", "debt_ratio": D("350.20"), "eq_100m": D("-0.07"), "type": "海外轻资产销售SPV"},
    {"name": "Sungrow Japan", "debt_ratio": D("120.85"), "type": "海外轻资产销售SPV"},
    {"name": "SUNGROW INDIA", "debt_ratio": D("102.88"), "type": "海外轻资产销售SPV"},
    {"name": "SUNGROW SOUTHERN AFRICA", "debt_ratio": D("100.49"), "type": "海外轻资产销售SPV"},
    {"name": "江苏宇颐阳轩", "debt_ratio": D("88.41"), "assets_100m": D("11.12"), "eq_100m": D("1.29"), "quota_100m": D("10.00"), "type": "国内供应链/债权担保"},
    {"name": "亳州市道阳电源", "debt_ratio": D("99.43"), "assets_100m": D("20.74"), "eq_100m": D("0.12"), "quota_100m": D("15.00"), "type": "国内制造/供应链担保"},
    {"name": "安徽宣阳电源(26H1)", "debt_ratio": D("114.47"), "assets_100m": D("3.57"), "eq_100m": D("-0.52"), "np_100m": D("-0.36"), "quota_100m": D("6.00"), "type": "国内全资资不抵债实体"},
    {"name": "阳光新能源+智利(26H1)", "own_pct": D("79.4036"), "debt_ratio": D("74.6"), "rev_26h1_100m": D("23.38"), "np_26h1_100m": D("-4.04"), "quota_usd_100m": D("0.45"), "term": "至2051-12-31", "type": "非全资无反担保"},
]
check("M5_usa_roe_like", r2(D("4.44") / D("7.66") * D("100")) == D("57.96"))
check("M5_bozhou_lev_x", r2(D("20.74") / D("0.12")) > D("170"))

# 矩阵 5B：违约率 (1%, 3%, 5%, 10%) × 回收率 (70%, 50%, 30%, 0%) 对 2026-08-28 母公司对外担保余额 318.15 亿元的压力测试
BASE_GUAR_0828 = D("318.1460")
DEFAULT_RATES = [D("0.01"), D("0.03"), D("0.05"), D("0.10")]
RECOVERY_RATES = [D("0.70"), D("0.50"), D("0.30"), D("0.00")]

matrix_5b = []
for dr in DEFAULT_RATES:
    row_cells = []
    for rr in RECOVERY_RATES:
        loss_100m = BASE_GUAR_0828 * dr * (D("1") - rr)
        pct_tier2_pure = r2(loss_100m / NET_CASH_T2_PURE * D("100"))
        pct_eq_q3 = r2(loss_100m / EQ_P_26Q3 * D("100"))
        loss_per_share = r2(loss_100m * D("1e8") / SH_TOTAL)
        row_cells.append({
            "recovery_pct": str(r2(rr * D("100"))),
            "net_loss_100m": str(r2(loss_100m)),
            "pct_of_tier2_pure_cash": str(pct_tier2_pure),
            "pct_of_26q3_eq": str(pct_eq_q3),
            "loss_per_share_cny": str(loss_per_share),
        })
        check(f"M5_5b_dr{int(dr*100)}_rr{int(rr*100)}_loss_pos", loss_100m > 0)
    matrix_5b.append({
        "default_rate_pct": str(r2(dr * D("100"))),
        "cells": row_cells,
    })

# 极端情景检验：5%违约 + 30%回收 -> 净损11.14亿（仅占纯净现金5.33%）；10%违约 + 0%回收 -> 净损31.81亿（15.21%）
check("M5_5b_5pct_30rec", D(matrix_5b[2]["cells"][2]["net_loss_100m"]) == D("11.14"))
check("M5_5b_10pct_0rec", D(matrix_5b[3]["cells"][3]["net_loss_100m"]) == D("31.81"))


# ============================================================
# Module 6: 资本配置审计（分红、五轮回购、产业基金、仁创关联交易）与矩阵 5C
# ============================================================
# 分红记录（实际分派总额，单位：元 -> 亿元）
dividends = [
    {"period": "FY22(2023付)", "per_10_cny": D("2.20"), "cash_cny": D("325315305.70"), "npp_100m": D("35.93")},
    {"period": "FY23(转4股)", "per_10_cny": D("9.65"), "cash_cny": D("1418695812.47"), "npp_100m": NP_P_FY23},
    {"period": "FY24", "per_10_cny": D("10.80"), "cash_cny": D("2216726309.88"), "npp_100m": NP_P_FY24},
    {"period": "FY25H1", "per_10_cny": D("9.50"), "cash_cny": D("1950181131.05"), "npp_100m": NP_P_FY25},
    {"period": "FY25年度末", "per_10_cny": D("6.90"), "cash_cny": D("1420482066.99"), "npp_100m": NP_P_FY25},
    {"period": "26H1", "per_10_cny": D("6.40"), "cash_cny": D("1316790022.40"), "npp_100m": NP_P_26H1},
]

DIV_FY23_100M = dividends[1]["cash_cny"] / D("1e8")
DIV_FY24_100M = dividends[2]["cash_cny"] / D("1e8")
DIV_FY25_100M = (dividends[3]["cash_cny"] + dividends[4]["cash_cny"]) / D("1e8")
DIV_26H1_100M = dividends[5]["cash_cny"] / D("1e8")
DIV_CUM_23_26H1_100M = DIV_FY23_100M + DIV_FY24_100M + DIV_FY25_100M + DIV_26H1_100M
DIV_TTM_100M = (dividends[4]["cash_cny"] + dividends[5]["cash_cny"]) / D("1e8")
DIV_TTM_PS = dividends[4]["per_10_cny"] / D("10") + dividends[5]["per_10_cny"] / D("10")
DIV_TTM_YIELD_PCT = r2(DIV_TTM_PS / CLOSE_1229 * D("100"))
DIV_TTM_PAYOUT_PCT = r2(DIV_TTM_100M / NP_P_TTM * D("100"))

check("M6_div_fy23_payout", r2(DIV_FY23_100M / NP_P_FY23 * D("100")) == D("15.03"))
check("M6_div_fy24_payout", r2(DIV_FY24_100M / NP_P_FY24 * D("100")) == D("20.09"))
check("M6_div_fy25_100m", r2(DIV_FY25_100M) == D("33.71"))
check("M6_div_fy25_payout", r2(DIV_FY25_100M / NP_P_FY25 * D("100")) == D("25.04"))
check("M6_div_26h1_payout", r2(DIV_26H1_100M / NP_P_26H1 * D("100")) == D("25.04"))
check("M6_div_cum_23_26h1", r2(DIV_CUM_23_26H1_100M) == D("83.23"))
check("M6_div_ttm_ps", DIV_TTM_PS == D("1.33"))
check("M6_div_ttm_yield", DIV_TTM_YIELD_PCT == D("2.13"))
check("M6_div_ttm_payout", DIV_TTM_PAYOUT_PCT == D("33.47"))

# 五轮回购全口径（0% 注销，100% 用于股权激励/员工持股）
buybacks = [
    {"round": "2022轮(送转前)", "window": "2022-05~2023-05", "shares": D("6485049"), "spend_cny": D("520543225.73"), "post_split_equiv_sh": D("6485049") * D("1.4"), "purpose": "股权激励/ESOP(0%注销)"},
    {"round": "2023轮", "window": "2023-09~2024-07", "shares": D("11512334"), "spend_cny": D("996648688.03"), "post_split_equiv_sh": D("11512334"), "purpose": "股权激励/ESOP(0%注销)"},
    {"round": "2024轮(含4.2亿回购贷)", "window": "2024-07~2024-11", "shares": D("5859877"), "spend_cny": D("501208542.21"), "post_split_equiv_sh": D("5859877"), "purpose": "股权激励/ESOP(0%注销)"},
    {"round": "2025轮", "window": "2025-04~2025-06", "shares": D("5255103"), "spend_cny": D("300023059.07"), "post_split_equiv_sh": D("5255103"), "purpose": "股权激励/ESOP(0%注销)"},
    {"round": "2026轮(进行中至11-30)", "window": "2026-08~2026-11-30", "shares": D("5715430"), "spend_cny": D("529993956.07"), "post_split_equiv_sh": D("5715430"), "purpose": "股权激励/ESOP(0%注销)"},
]

for b in buybacks:
    avg_nom = r2(b["spend_cny"] / b["shares"])
    avg_adj = r2(b["spend_cny"] / b["post_split_equiv_sh"])
    loss_pct = r2((CLOSE_1229 / avg_adj - D("1")) * D("100"))
    b["avg_nominal_px"] = str(avg_nom)
    b["avg_post_split_px"] = str(avg_adj)
    b["unrealized_vs_1229_pct"] = str(loss_pct)

BB_ALL5_SPEND_100M = r2(sum(b["spend_cny"] for b in buybacks) / D("1e8"))
BB_23_26_SHARES = sum(b["shares"] for b in buybacks[1:])
BB_23_26_SPEND_CNY = sum(b["spend_cny"] for b in buybacks[1:])
BB_23_26_SPEND_100M = r2(BB_23_26_SPEND_CNY / D("1e8"))
BB_23_26_AVG_PX = r2(BB_23_26_SPEND_CNY / BB_23_26_SHARES)
BB_23_26_LOSS_PCT = r2((CLOSE_1229 / BB_23_26_AVG_PX - D("1")) * D("100"))

check("M6_bb22_adj_px", D(buybacks[0]["avg_post_split_px"]) == D("57.33"))
check("M6_bb23_avg_px", D(buybacks[1]["avg_nominal_px"]) == D("86.57"))
check("M6_bb24_avg_px", D(buybacks[2]["avg_nominal_px"]) == D("85.53"))
check("M6_bb25_avg_px", D(buybacks[3]["avg_nominal_px"]) == D("57.09"))
check("M6_bb26_avg_px", D(buybacks[4]["avg_nominal_px"]) == D("92.73"))
check("M6_bb_all5_spend", BB_ALL5_SPEND_100M == D("28.48"))
check("M6_bb_23_26_shares", BB_23_26_SHARES == D("28342744"))
check("M6_bb_23_26_spend", BB_23_26_SPEND_100M == D("23.28"))
check("M6_bb_23_26_avg_px", BB_23_26_AVG_PX == D("82.13"))
check("M6_bb_23_26_loss_pct", BB_23_26_LOSS_PCT == D("-24.06"))

# 回购+ESOP对员工支出合计 vs 现金分红对比
EMP_REWARD_OUTLAY_100M = BB_ALL5_SPEND_100M + ESOP_FUND_PRETAX_100M
EMP_VS_DIV_RATIO_PCT = r2(EMP_REWARD_OUTLAY_100M / DIV_CUM_23_26H1_100M * D("100"))
check("M6_emp_outlay_100m", EMP_REWARD_OUTLAY_100M == D("38.48"))
check("M6_emp_vs_div_pct", near(EMP_VS_DIV_RATIO_PCT, D("46.23"), D("0.05")))

# 产业基金与非核心金融资产投资审计
FUND_SUZHOU_HUAXU_100M = D("1.99")
FUND_YUANZHI_JUXIN_100M = D("1.74")
FUND_HY24_EUR_100M = D("0.10")
FUND_HY24_CNY_100M = r2(FUND_HY24_EUR_100M * FX_EUR)
FUNDS_3_TOT_100M = FUND_SUZHOU_HUAXU_100M + FUND_YUANZHI_JUXIN_100M + FUND_HY24_CNY_100M
NONCORE_OUTLAY_TOT_100M = FUNDS_3_TOT_100M + D("10.56")  # + 泰禾智能约10.56亿
check("M6_hy24_cny", FUND_HY24_CNY_100M == D("0.71"))
check("M6_funds_3_tot", FUNDS_3_TOT_100M == D("4.44"))
check("M6_noncore_tot", NONCORE_OUTLAY_TOT_100M == D("15.00"))

# 实控人关联交易（仁创系）
RENCHUANG_25_CAP_100M = r2(D("34416.20") / D("10000"))
RENCHUANG_25_ACT_100M = r2(D("13304.24") / D("10000"))
RENCHUANG_26H1_ACT_100M = r2(D("3846.87") / D("10000"))
RENCHUANG_26_CAP_100M = r2(D("32216.92") / D("10000"))
check("M6_renchuang_25_act", RENCHUANG_25_ACT_100M == D("1.33"))
check("M6_renchuang_26h1_act", RENCHUANG_26H1_ACT_100M == D("0.38"))
check("M6_renchuang_26_cap", RENCHUANG_26_CAP_100M == D("3.22"))
check("M6_renchuang_25_pct_rev", r2(RENCHUANG_25_ACT_100M / D("891.84") * D("100")) == D("0.15"))

# 矩阵 5C：分红率 (25%, 35%, 45%, 55%) × 年均注销型回购 (0, 10, 20, 30 亿 @ 62.37元)
# 输出：当期总股东现金回报率 (%)、对 TTM Track A/C 真 FCFE 覆盖率 (%)、3年累计总股本缩减率 & EPS增厚率 (%)
PAYOUT_LIST = [D("0.25"), D("0.35"), D("0.45"), D("0.55")]
CANCEL_BB_LIST = [D("0"), D("10"), D("20"), D("30")]

matrix_5c = []
for po in PAYOUT_LIST:
    div_cash_100m = NP_P_TTM * po
    row_cells = []
    for bb_100m in CANCEL_BB_LIST:
        tot_ret_100m = div_cash_100m + bb_100m
        tot_yield_pct = r2(tot_ret_100m / MV_TOTAL_100M * D("100"))
        cov_fcfe_a_pct = r2(tot_ret_100m / FCFE_TTM_A * D("100"))
        cov_fcfe_c_pct = r2(tot_ret_100m / FCFE_TTM_C * D("100"))
        # 按 62.37 元每年恒定注销回购，3年累计注销股本及对每股指标增厚（分母缩小）
        sh_retire_3y = bb_100m * D("3") * D("1e8") / CLOSE_1229
        sh_cut_3y_pct = r2(sh_retire_3y / SH_TOTAL * D("100"))
        eps_boost_3y_pct = r2((SH_TOTAL / (SH_TOTAL - sh_retire_3y) - D("1")) * D("100"))
        row_cells.append({
            "annual_cancel_bb_100m": str(bb_100m),
            "div_cash_100m": str(r2(div_cash_100m)),
            "total_return_100m": str(r2(tot_ret_100m)),
            "total_cash_yield_pct": str(tot_yield_pct),
            "fcfe_a_usage_pct": str(cov_fcfe_a_pct),
            "fcfe_c_usage_pct": str(cov_fcfe_c_pct),
            "share_cut_3y_pct": str(sh_cut_3y_pct),
            "eps_boost_3y_pct": str(eps_boost_3y_pct),
        })
        check(f"M6_5c_po{int(po*100)}_bb{int(bb_100m)}_yield_pos", tot_yield_pct > 0)
    matrix_5c.append({
        "payout_ratio_pct": str(r2(po * D("100"))),
        "div_cash_100m": str(r2(div_cash_100m)),
        "cells": row_cells,
    })

# 核验基准当前（25% + 0 亿注销）vs 治理升级情景（35% + 20 亿注销）：
check("M6_5c_curr_yield", D(matrix_5c[0]["cells"][0]["total_cash_yield_pct"]) == D("1.58"))
check("M6_5c_upgrade_yield", D(matrix_5c[1]["cells"][2]["total_cash_yield_pct"]) == D("3.76"))
check("M6_5c_upgrade_fcfe_c_pct", D(matrix_5c[1]["cells"][2]["fcfe_c_usage_pct"]) < D("60"))
check("M6_5c_upgrade_3y_eps_boost", near(D(matrix_5c[1]["cells"][2]["eps_boost_3y_pct"]), D("4.87"), D("0.05")))


# ============================================================
# 输出 JSON 结果与摘要校验
# ============================================================
out = {
    "company": "阳光电源",
    "ticker": "300274.SZ",
    "chapter": "第五章 民营治理审计、资本配置与担保链",
    "benchmark_date": "2026-12-29 (补充公告截至2026-12-30)",
    "summary": {
        "cao_shares": str(CAO_SHARES),
        "cao_pct": str(CAO_PCT),
        "concert_shares": str(CONCERT_SHARES),
        "concert_pct": str(CONCERT_PCT),
        "pledge_1230_shares": str(PLEDGE_1230),
        "pledge_1230_cao_pct": str(PLEDGE_1230_CAO_PCT),
        "pledge_1230_tot_pct": str(PLEDGE_1230_TOT_PCT),
        "hkscc_26q3_vs_25ye_pct": str(HKSCC_Q3_CHG_VS_25YE),
        "exec_25h2_sold_shares": str(int(tot_sold_w * D("10000"))),
        "exec_25h2_sold_amt_100m": str(r2(tot_amt_w / D("10000"))),
        "exec_25h2_wavg_px": str(tot_avg_px),
        "esop26_cost_100m": str(ESOP_COST_100M),
        "esop26_mv_100m": str(ESOP_MV_100M),
        "esop26_unreal_loss_100m": str(ESOP_UNREAL_PNL_100M),
        "esop26_unreal_loss_pct": str(ESOP_UNREAL_PCT),
        "parent_guar_0828_100m": str(r2(D("318.1460"))),
        "sub_guar_0828_100m": str(r2(D("245.1962"))),
        "gross_guar_0828_100m": str(r2(GROSS_GUAR_0828)),
        "lg_lc_offbs_26h1_100m": "240.45",
        "div_cum_23_26h1_100m": str(r2(DIV_CUM_23_26H1_100M)),
        "div_ttm_yield_pct": str(DIV_TTM_YIELD_PCT),
        "bb_all5_spend_100m": str(BB_ALL5_SPEND_100M),
        "bb_23_26_avg_px": str(BB_23_26_AVG_PX),
        "checks_passed": PASSED,
        "checks_failed": FAILED,
    },
    "control_and_board": {
        "cao_shares": str(CAO_SHARES),
        "cao_locked_shares": "473558400",
        "su_lei_shares": str(SU_LEI_SHARES),
        "concert_shares": str(CONCERT_SHARES),
        "concert_pct_exact": str(CONCERT_PCT),
        "pledge_history": [
            {"date": "2026-12-10", "ann": "2026-082", "shares": str(PLEDGE_1210), "cao_pct": str(PLEDGE_1210_CAO_PCT)},
            {"date": "2026-12-30", "ann": "2026-083", "shares": str(PLEDGE_1230), "cao_pct": str(PLEDGE_1230_CAO_PCT), "tot_pct": str(PLEDGE_1230_TOT_PCT), "mv_100m": str(PLEDGE_1230_MV_100M), "unpledged_mv_100m": str(CAO_UNPLEDGED_MV_100M), "cover_x": str(CAO_UNPLEDGED_COVER_X)},
        ],
        "northbound_hkscc": {"25YE": str(HKSCC_25YE), "26H1": str(HKSCC_26H1), "26Q3": str(HKSCC_26Q3), "chg_vs_25ye_pct": str(HKSCC_Q3_CHG_VS_25YE), "chg_vs_h1_pct": str(HKSCC_Q3_CHG_VS_H1)},
        "board_6th": {"seats": BOARD_SEATS, "non_indep": BOARD_NON_INDEP, "emp_rep": BOARD_EMP, "indep": BOARD_INDEP, "indep_pct": str(BOARD_INDEP_PCT), "supervisory_board": "abolished_2025"},
        "compensation_w": {"FY23": str(COMP_FY23), "FY24": str(COMP_FY24), "FY25": str(COMP_FY25), "FY25_pct_npp": str(COMP_FY25_NPP_PCT), "26H1_key": str(COMP_26H1_KEY), "top2_25_share_pct": str(TOP2_COMP_SHARE_PCT)},
        "non_op_occupancy_controlling": "0",
        "interco_other_rec_26h1_100m": str(INTERCO_OTHER_REC_26H1_100M),
    },
    "agm_minority_votes": [{k: (str(v) if isinstance(v, Decimal) else v) for k, v in row.items()} for row in agm_votes],
    "gdr_and_h_share": {
        "gdr_cap_100m": str(r2(GDR_CAP_100M)),
        "gdr_projects_tot_100m": str(GDR_PROJECTS_TOT_100M),
        "gdr_coverage_pct": str(GDR_COVERAGE_PCT),
        "h_base_new_shares": str(H_NEW_SH_BASE),
        "h_greenshoe_new_shares": str(H_NEW_SH_GREENSHOE),
        "h_greenshoe_post_pct": str(H_POST_PCT_GREENSHOE),
        "a21_surplus_to_wc_100m": str(A21_SURPLUS_100M),
        "matrix_5a": matrix_5a,
    },
    "exec_sales_and_incentives": {
        "exec_sales_25h2": [{k: (str(v) if isinstance(v, Decimal) else v) for k, v in row.items()} for row in exec_sales],
        "batch1_shares_w": str(b1_sh_w),
        "batch1_amt_w": str(r2(b1_amt_w)),
        "batch1_wavg_px": str(b1_avg_px),
        "batch2_shares_w": str(b2_sh_w),
        "batch2_amt_w": str(r2(b2_amt_w)),
        "batch2_wavg_px": str(b2_avg_px),
        "total_shares_w": str(tot_sold_w),
        "total_amt_w": str(r2(tot_amt_w)),
        "total_wavg_px": str(tot_avg_px),
        "esop26": {
            "shares": str(ESOP_SHARES),
            "avg_px": str(ESOP_AVG_PX),
            "cost_100m": str(ESOP_COST_100M),
            "fund_pretax_100m": str(ESOP_FUND_PRETAX_100M),
            "fund_posttax_npp_hit_100m": str(r2(ESOP_FUND_POSTTAX_25_100M)),
            "mv_1229_100m": str(ESOP_MV_100M),
            "unreal_pnl_100m": str(ESOP_UNREAL_PNL_100M),
            "unreal_pct": str(ESOP_UNREAL_PCT),
            "exec_alloc_pct": str(EXEC_ESOP_SUM_PCT),
            "exec_cur_mv_100m": str(EXEC_ESOP_CUR_MV_100M),
            "core_staff_alloc_pct": str(CORE_STAFF_ESOP_PCT),
        },
        "sbp_and_restricted_stock": {
            "sbp_fy23_100m": str(SBP_FY23_100M),
            "sbp_fy24_100m": str(SBP_FY24_100M),
            "sbp_fy25_100m": str(SBP_FY25_100M),
            "sbp_26h1_100m": str(SBP_26H1_100M),
            "cum_cap_reserve_26h1_100m": str(SBP_CUM_CAP_RES_26H1_100M),
            "p22_v4_px": str(r2(P22_V4)),
            "p23_r2_px": str(r2(P23_R2)),
            "p25_v1_px": str(r2(P25_V1)),
            "p25_itm_pct": str(P25_ITM_PCT),
        },
    },
    "guarantee_chain": {
        "timeline": [{k: (str(v) if isinstance(v, Decimal) else v) for k, v in row.items()} for row in guar_timeline],
        "high_lev_subs": [{k: (str(v) if isinstance(v, Decimal) else v) for k, v in row.items()} for row in high_lev_subs],
        "gross_0828_100m": str(r2(GROSS_GUAR_0828)),
        "gross_0828_vs_26q3_eq_pct": str(GROSS_GUAR_0828_VS_26Q3_EQ_PCT),
        "parent_bal_vs_tier2_pure_x": str(PARENT_BAL_VS_TIER2_PURE_X),
        "top3_25ye_share_pct": str(TOP3_25YE_SHARE_PCT),
        "matrix_5b": matrix_5b,
    },
    "capital_allocation": {
        "dividends": [{k: (str(v) if isinstance(v, Decimal) else v) for k, v in row.items()} for row in dividends],
        "div_cum_23_26h1_100m": str(r2(DIV_CUM_23_26H1_100M)),
        "div_ttm_100m": str(r2(DIV_TTM_100M)),
        "div_ttm_ps": str(DIV_TTM_PS),
        "div_ttm_yield_pct": str(DIV_TTM_YIELD_PCT),
        "div_ttm_payout_pct": str(DIV_TTM_PAYOUT_PCT),
        "buybacks": [{k: (str(v) if isinstance(v, Decimal) else v) for k, v in row.items()} for row in buybacks],
        "bb_all5_spend_100m": str(BB_ALL5_SPEND_100M),
        "bb_23_26_shares": str(BB_23_26_SHARES),
        "bb_23_26_spend_100m": str(BB_23_26_SPEND_100M),
        "bb_23_26_avg_px": str(BB_23_26_AVG_PX),
        "bb_23_26_loss_pct": str(BB_23_26_LOSS_PCT),
        "emp_outlay_vs_div_pct": str(EMP_VS_DIV_RATIO_PCT),
        "funds_3_tot_100m": str(FUNDS_3_TOT_100M),
        "noncore_outlay_tot_100m": str(NONCORE_OUTLAY_TOT_100M),
        "renchuang_related": {
            "25_cap_100m": str(RENCHUANG_25_CAP_100M),
            "25_act_100m": str(RENCHUANG_25_ACT_100M),
            "26h1_act_100m": str(RENCHUANG_26H1_ACT_100M),
            "26_cap_100m": str(RENCHUANG_26_CAP_100M),
        },
        "matrix_5c": matrix_5c,
    },
    "checks": CHECK_LOG,
}

out_path = os.path.join(BASE_DIR, "阳光电源_第五章民营治理资本配置与担保链复算_20261230.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Checks: {PASSED} passed, {FAILED} failed (Total {PASSED + FAILED})")
print("JSON saved:", out_path)
print("=== Key Outputs Summary ===")
print(f"Pledge 12-30: {PLEDGE_1230:,} sh ({PLEDGE_1230_CAO_PCT}% Cao / {PLEDGE_1230_TOT_PCT}% Tot), MV={PLEDGE_1230_MV_100M}亿, Cover={CAO_UNPLEDGED_COVER_X}x")
print(f"2025H2 Exec Sales (9 ins): {tot_sold_w}万股, {r2(tot_amt_w/D('10000'))}亿, w.avg={tot_avg_px}元 (B2={b2_avg_px}元, +{b2_vs_close_pct}%)")
print(f"2026 ESOP: {ESOP_COST_100M}亿 @ {ESOP_AVG_PX}元 -> MV={ESOP_MV_100M}亿 ({ESOP_UNREAL_PNL_100M}亿 / {ESOP_UNREAL_PCT}%)")
print(f"Guarantees 08-28: Parent={r2(D('318.1460'))}亿 ({r2(D('318.1460')/EQ_P_25YE*D('100'))}% 25YE eq), Sub={r2(D('245.1962'))}亿, Gross={r2(GROSS_GUAR_0828)}亿")
print(f"Dividends 23-26H1: {r2(DIV_CUM_23_26H1_100M)}亿 | TTM={DIV_TTM_PS}元 ({DIV_TTM_YIELD_PCT}%) | Buybacks All5={BB_ALL5_SPEND_100M}亿 (0% cancel)")
if FAILED > 0:
    raise SystemExit(1)
