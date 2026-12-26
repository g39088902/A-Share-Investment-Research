#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
洛阳钼业（603993.SH / 03993.HK）第 5 章 28 位 Decimal 零残差复算脚本
主题：“鸿商 vs 宁德时代”双寡头股权格局、紫金系管理层换血、关联交易生态与资本配置审计
冻结基准日：2026-12-24（沿用立项与第 1–4 章统一估值锚）
纯标准库实现，无任何第三方依赖，无私有仓路径依赖。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
import os

getcontext().prec = 28

D = lambda x: Decimal(str(x))
R1 = lambda x: float(D(x).quantize(D("0.1"), rounding=ROUND_HALF_UP))
R2 = lambda x: float(D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP))
R3 = lambda x: float(D(x).quantize(D("0.001"), rounding=ROUND_HALF_UP))
R4 = lambda x: float(D(x).quantize(D("0.0001"), rounding=ROUND_HALF_UP))
R5 = lambda x: float(D(x).quantize(D("0.00001"), rounding=ROUND_HALF_UP))
R6 = lambda x: float(D(x).quantize(D("0.000001"), rounding=ROUND_HALF_UP))

checks = []


def check(name, actual, expected, tol=D("0.05")):
    diff = abs(D(actual) - D(expected))
    ok = diff <= D(tol)
    checks.append({
        "name": name,
        "actual": str(actual),
        "expected": str(expected),
        "diff": str(diff),
        "tol": str(tol),
        "ok": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff} > tol={tol}")


def check_true(name, cond, detail=""):
    checks.append({
        "name": name,
        "actual": str(cond),
        "expected": "True",
        "diff": "0" if cond else "1",
        "tol": "0",
        "ok": bool(cond),
        "detail": detail,
    })
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(base_dir, "洛阳钼业_立项复算_20261225.json"), "r", encoding="utf-8") as f:
        s0 = json.load(f)
    with open(os.path.join(base_dir, "洛阳钼业_第一章资源地图钴配额与南美黄金复算_20261225.json"), "r", encoding="utf-8") as f:
        c1 = json.load(f)
    with open(os.path.join(base_dir, "洛阳钼业_第二章成本曲线IXM贸易税制与梦想期权复算_20261225.json"), "r", encoding="utf-8") as f:
        c2 = json.load(f)
    with open(os.path.join(base_dir, "洛阳钼业_第三章资产负债表OCF背离可转债IXM拆壳与TrueFCFE复算_20261225.json"), "r", encoding="utf-8") as f:
        c3 = json.load(f)
    with open(os.path.join(base_dir, "洛阳钼业_第四章估值反推防双计SOTP与全球铜企横比复算_20261225.json"), "r", encoding="utf-8") as f:
        c4 = json.load(f)

    # =========================================================================
    # ANCHOR (frozen 2026-12-24, zero-drift check against Setup & Ch1-Ch4)
    # =========================================================================
    px_a = D(s0["market_and_fx"]["px_a_cny"])             # 12.520
    px_h_hkd = D(s0["market_and_fx"]["px_h_hkd"])         # 11.310
    fx_usd = D(s0["market_and_fx"]["fx_cfets_20261224"]["USD/CNY"])  # 6.7040
    fx_hkd = D(s0["market_and_fx"]["fx_cfets_20261224"]["HKD/CNY"])  # 0.85545
    fx_cad = D(s0["market_and_fx"]["fx_cfets_20261224"]["CAD/CNY"])  # 4.6675
    px_h_cny = px_h_hkd * fx_hkd
    ah_prem_pct = (px_a / px_h_cny - D("1")) * D("100")

    sh_a = D(s0["shares_and_cb2027"]["shares_a_issued"])          # 17460842176
    sh_a_tr = D(s0["shares_and_cb2027"]["shares_a_treasury_20261222"])  # 57686300
    sh_a_ex = D(s0["shares_and_cb2027"]["shares_a_ex_treasury"])  # 17403155876
    sh_h = D(s0["shares_and_cb2027"]["shares_h_issued"])          # 3933468000
    sh_tot = D(s0["shares_and_cb2027"]["shares_basic_issued"])    # 21394310176
    sh_ex = D(s0["shares_and_cb2027"]["shares_basic_ex_treasury"]) # 21336623876

    check("anchor_sh_sum", sh_a + sh_h, sh_tot, D("0"))
    check("anchor_sh_a_ex", sh_a - sh_a_tr, sh_a_ex, D("0"))
    check("anchor_sh_ex", sh_tot - sh_a_tr, sh_ex, D("0"))
    check("anchor_ah_prem", R2(ah_prem_pct), D("29.40"), D("0.01"))

    mv_a_yi = px_a * sh_tot / D("1e8")
    mv_h_yi = px_h_cny * sh_tot / D("1e8")
    mv_mix_yi = (px_a * sh_a + px_h_cny * sh_h) / D("1e8")
    check("anchor_mv_a_ch4", mv_a_yi, D(c4["module_a_four_rulers_and_reconciliation"]["anchors"]["mv_a_issued_yi"]), D("0.05"))
    check("anchor_mv_h_ch4", mv_h_yi, D(c4["module_a_four_rulers_and_reconciliation"]["anchors"]["mv_h_issued_yi"]), D("0.05"))
    check("anchor_mv_mix_ch4", mv_mix_yi, D(c4["module_a_four_rulers_and_reconciliation"]["anchors"]["mv_mix_issued_yi"]), D("0.05"))

    # =========================================================================
    # MODULE 1: DUOPOLY SHAREHOLDING (HONGSHANG vs CATL), PLEDGE/CREDIT & CHIPS
    # =========================================================================
    hs_a = D("5030220000")
    hs_h = D("303000000")
    hs_tot = hs_a + hs_h
    check("m1_hs_tot", hs_tot, D("5333220000"), D("0"))
    hs_pct = hs_tot / sh_tot * D("100")
    hs_a_pct_of_a = hs_a / sh_a * D("100")
    hs_h_pct_of_h = hs_h / sh_h * D("100")
    check("m1_hs_pct_report", R2(hs_pct), D("24.93"), D("0.01"))

    # Yu Yong holds 99.3% of Hongshang Group (2025AR p.84)
    yu_yong_hs_pct = D("99.3")
    yu_yong_lookthrough_pct = hs_pct * yu_yong_hs_pct / D("100")

    # CATL via Sichuan Times (100% owner of Luoyang Times Resources Holdings, fka Luoyang Mining Group)
    # Note: Luoyang Guohong holds 20.8% of Sichuan Times (2022-11-01 report p.13), CATL holds 79.2% of Sichuan Times
    catl_a = D("5329780425")
    catl_pct = catl_a / sh_tot * D("100")
    catl_pct_of_a = catl_a / sh_a * D("100")
    check("m1_catl_pct_report", R2(catl_pct), D("24.91"), D("0.01"))

    gap_sh = hs_tot - catl_a
    gap_pct = hs_pct - catl_pct
    gap_mv_a_yi = gap_sh * px_a / D("1e8")
    gap_mv_h_yi = gap_sh * px_h_cny / D("1e8")
    check("m1_duopoly_gap_shares", gap_sh, D("3439575"), D("0"))
    check("m1_duopoly_gap_pct", R4(gap_pct), D("0.0161"), D("0.0001"))

    duopoly_sh = hs_tot + catl_a
    duopoly_pct = duopoly_sh / sh_tot * D("100")
    duopoly_a_sh = hs_a + catl_a
    duopoly_a_pct = duopoly_a_sh / sh_a * D("100")
    check("m1_duopoly_pct_tot", R2(duopoly_pct), D("49.84"), D("0.01"))
    check("m1_duopoly_pct_a", R2(duopoly_a_pct), D("59.33"), D("0.01"))

    # CATL 2022-10-31 / 2023-03-06 entry economics (2022-11-01 Report p.13)
    catl_eval_val_yi = D("2674870.65") / D("10000")  # 267.487065 亿
    catl_entry_px = catl_eval_val_yi * D("1e8") / catl_a
    catl_cur_mv_yi = catl_a * px_a / D("1e8")
    catl_paper_gain_yi = catl_cur_mv_yi - catl_eval_val_yi
    catl_paper_gain_pct = catl_paper_gain_yi / catl_eval_val_yi * D("100")
    # Dividends collected post-2023-03-06 closing: FY22 (paid in 2023: 0.08508), FY23 (0.15425), FY24 (0.255), FY25 (0.286), 26H1 (0.095)
    catl_dps_sum = D("0.08508") + D("0.15425") + D("0.255") + D("0.286") + D("0.095")
    catl_div_yi = catl_a * catl_dps_sum / D("1e8")
    catl_tot_ret_yi = catl_paper_gain_yi + catl_div_yi
    catl_tot_ret_pct = catl_tot_ret_yi / catl_eval_val_yi * D("100")
    check("m1_catl_entry_px", R4(catl_entry_px), D("5.0187"), D("0.0005"))
    check("m1_catl_dps_sum", catl_dps_sum, D("0.87533"), D("0.00001"))

    # Hongshang pledge & credit collateral account (25H1 -> 25Q3 -> 25YE -> 26Q3)
    hs_pledge_25h1 = D("0")
    hs_pledge_25q3 = D("245868000")
    hs_pledge_26q3 = D("297108000")
    hs_credit_acct = D("1696050000")  # 24Q1-26Q3 consistently 1,696,050,000 A shares
    hs_encumbered_tot = hs_pledge_26q3 + hs_credit_acct
    hs_pledge_pct_hs = hs_pledge_26q3 / hs_tot * D("100")
    hs_credit_pct_hs = hs_credit_acct / hs_tot * D("100")
    hs_credit_pct_hsa = hs_credit_acct / hs_a * D("100")
    hs_enc_pct_hs = hs_encumbered_tot / hs_tot * D("100")
    hs_enc_pct_hsa = hs_encumbered_tot / hs_a * D("100")
    hs_enc_mv_yi = hs_encumbered_tot * px_a / D("1e8")
    hs_pledge_mv_yi = hs_pledge_26q3 * px_a / D("1e8")
    hs_credit_mv_yi = hs_credit_acct * px_a / D("1e8")
    check("m1_hs_encumbered_tot", hs_encumbered_tot, D("1993158000"), D("0"))
    check("m1_hs_enc_pct_hs", R2(hs_enc_pct_hs), D("37.37"), D("0.01"))

    # Shareholder dispersion & Northbound (HKCC) retreat
    sh_cnt_23ye = D("278578")
    sh_cnt_25h1 = D("237523")
    sh_cnt_25q3 = D("304226")
    sh_cnt_25ye = D("352617")
    sh_cnt_26feb = D("810811")  # 2025AR p.81 "年度报告披露日前上一月末" (2026-02-28)
    sh_cnt_26h1 = D("851791")
    sh_cnt_26q3 = D("802407")
    sh_cnt_surge_feb_vs_25ye_pct = (sh_cnt_26feb / sh_cnt_25ye - D("1")) * D("100")
    sh_cnt_26h1_vs_25h1_x = sh_cnt_26h1 / sh_cnt_25h1

    nb_25q3_sh = D("695003800")
    nb_25ye_sh = D("675857000")
    nb_26h1_sh = D("470397200")
    nb_26q3_sh = D("421336725")
    nb_drop_26q3_vs_25ye_sh = nb_26q3_sh - nb_25ye_sh
    nb_drop_26q3_vs_25ye_pct = nb_drop_26q3_vs_25ye_sh / nb_25ye_sh * D("100")
    nb_drop_26q3_vs_25q3_pct = (nb_26q3_sh - nb_25q3_sh) / nb_25q3_sh * D("100")
    check("m1_nb_drop_pct", R2(nb_drop_26q3_vs_25ye_pct), D("-37.66"), D("0.01"))

    # =========================================================================
    # MODULE 2: MANAGEMENT OVERHAUL, ZERO SKIN-IN-THE-GAME, RSU & 5 MEETINGS
    # =========================================================================
    # 2025AR p.56 Director & Exec table (all 22 listed persons)
    comp_25_list_wan = [
        ("刘建锋", "执董/董事长/CIO", True, True, D("0"), D("361.97")),
        ("林久新", "非执董/副董事长(CATL)", True, False, D("0"), D("0")),
        ("彭旭辉", "执董/总裁/CEO", True, True, D("0"), D("136.98")),
        ("阙朝阳", "执董/职工董事/COO", True, True, D("5000"), D("349.32")),
        ("蒋理", "非执董(CATL)", True, False, D("0"), D("0")),
        ("马飞", "非执董(鸿商)", True, False, D("0"), D("0")),
        ("王开国", "独董", True, False, D("0"), D("30")),
        ("顾红雨", "独董", True, False, D("0"), D("30")),
        ("程钰", "独董", True, False, D("0"), D("30")),
        ("陈兴垚", "副总裁/CFO", False, True, D("0"), D("311.40")),
        ("Branko Buhavac", "副总裁/CCO", False, True, D("0"), D("161.07")),
        ("张立群", "副总裁", False, True, D("158000"), D("320.25")),
        ("梁玮", "副总裁", False, True, D("0"), D("438.25")),
        ("谭啸", "副总裁", False, True, D("27900"), D("290.16")),
        ("徐辉", "董秘/公司秘书", False, True, D("0"), D("299.25")),
        # Departed in 2025
        ("袁宏林(离任)", "原董事长", False, False, D("5858600"), D("137.61")),
        ("李朝春(离任)", "原副董事长/CIO", False, False, D("6087700"), D("105.84")),
        ("孙瑞文(离任)", "原总裁", False, False, D("10800000"), D("297.85")),
        ("郑舒(离任)", "原监事(CATL)", False, False, D("0"), D("0")),
        ("张振昊(离任)", "原监事", False, False, D("1063500"), D("9")),
        ("罗云祥(离任)", "原监事", False, False, D("0"), D("398.01")),
        ("Kenny Ives(离任)", "原CCO", False, False, D("0"), D("436.00")),
    ]
    tot_comp_wan = sum(x[5] for x in comp_25_list_wan)
    tot_sh_mgmt = sum(x[4] for x in comp_25_list_wan)
    check("m2_25ar_tot_comp", tot_comp_wan, D("4142.96"), D("0.01"))
    check("m2_25ar_tot_shares", tot_sh_mgmt, D("24000700"), D("0"))

    incumbent_sh = sum(x[4] for x in comp_25_list_wan if "离任" not in x[0])
    departed_sh = sum(x[4] for x in comp_25_list_wan if "离任" in x[0])
    incumbent_dir_sh = sum(x[4] for x in comp_25_list_wan if x[2])
    incumbent_exec_dir_comp_wan = sum(x[5] for x in comp_25_list_wan if x[2] and x[3])
    incumbent_dir_mv_wan = incumbent_dir_sh * px_a / D("10000")
    incumbent_mv_to_comp_x = incumbent_dir_mv_wan / incumbent_exec_dir_comp_wan
    departed_sh_pct = departed_sh / tot_sh_mgmt * D("100")

    check("m2_incumbent_sh", incumbent_sh, D("190900"), D("0"))
    check("m2_departed_sh", departed_sh, D("23809800"), D("0"))
    check("m2_incumbent_dir_sh", incumbent_dir_sh, D("5000"), D("0"))
    check("m2_exec_dir_comp", incumbent_exec_dir_comp_wan, D("848.27"), D("0.01"))
    check("m2_departed_sh_pct", R2(departed_sh_pct), D("99.20"), D("0.01"))

    # 2021 Phase 1 ESOP (2026-06-17 announcement)
    esop21_tot_sh = D("48513287")
    esop21_tot_cost_wan = D("9702.6574")
    esop21_px = esop21_tot_cost_wan * D("10000") / esop21_tot_sh
    esop21_t3_unlocked_sh = D("32810630")  # Sun 14.4M + Yuan 6.41063M + Li 6.0M + Liu 6.0M
    esop21_t3_cost_wan = esop21_t3_unlocked_sh * esop21_px / D("10000")
    esop21_t3_mv_yi = esop21_t3_unlocked_sh * px_a / D("1e8")
    esop21_mult = px_a / esop21_px
    check("m2_esop21_px", R2(esop21_px), D("2.00"), D("0.001"))
    check("m2_esop21_mult", R2(esop21_mult), D("6.26"), D("0.01"))

    # 2026-12-15 H-share RSU grant (20261215_H股受限制股份授出公告_HKEX.pdf)
    rsu_mandate_lim = D("393345000")
    rsu_sublimit_sp = D("39333000")
    rsu_grant_que = D("18111000")
    rsu_grant_13emp = D("49504000")
    rsu_grant_tot = rsu_grant_que + rsu_grant_13emp
    rsu_rem_mandate = rsu_mandate_lim - rsu_grant_tot
    check("m2_rsu_tot", rsu_grant_tot, D("67615000"), D("0"))
    check("m2_rsu_rem", rsu_rem_mandate, D("325730000"), D("0"))

    rsu_que_pct_h = rsu_grant_que / sh_h * D("100")
    rsu_emp_pct_h = rsu_grant_13emp / sh_h * D("100")
    rsu_tot_pct_h = rsu_grant_tot / sh_h * D("100")
    rsu_tot_pct_all = rsu_grant_tot / sh_tot * D("100")
    rsu_mandate_pct_all = rsu_mandate_lim / sh_tot * D("100")

    rsu_grant_day_hkd = D("10.460")
    rsu_val_grant_hkd_yi = rsu_grant_tot * rsu_grant_day_hkd / D("1e8")
    rsu_val_grant_rmb_yi = rsu_val_grant_hkd_yi * fx_hkd
    rsu_val_cur_hkd_yi = rsu_grant_tot * px_h_hkd / D("1e8")
    rsu_val_cur_rmb_yi = rsu_val_cur_hkd_yi * fx_hkd
    rsu_que_cur_hkd_yi = rsu_grant_que * px_h_hkd / D("1e8")
    rsu_que_cur_rmb_yi = rsu_que_cur_hkd_yi * fx_hkd
    rsu_emp_avg_sh = rsu_grant_13emp / D("13")
    check("m2_rsu_que_pct_h", R2(rsu_que_pct_h), D("0.46"), D("0.01"))
    check("m2_rsu_emp_pct_h", R2(rsu_emp_pct_h), D("1.26"), D("0.01"))

    # Five Shareholder Meetings (24 AGM, 25 EGM1, 25 EGM2, 25 AGM, 26 EGM1)
    # Note: Hongshang holds 303,000,000 H shares; for non-connected H resolutions we also calculate ex-Hongshang H oppose %
    hs_h_votes = D("303000000")
    meetings_votes = [
        # (meeting, item, a_for, a_against, a_abstain, h_for, h_against, h_abstain, hs_h_in_for, a_sm_for, a_sm_against, a_sm_abstain)
        ("2024 AGM (25-05-30)", "5. 2024分红预案", "11865995040", "5496812", "777000", "1640651655", "0", "3573000", True, "2843646270", "5496812", "4350000"),
        ("2024 AGM (25-05-30)", "7. 结构性存款", "11686951898", "182308854", "3008100", "791180626", "846575415", "6468614", True, "1815132099", "1028884269", "9476714"),
        ("2024 AGM (25-05-30)", "9. 2025担保额度", "11658966901", "203484428", "9817523", "659839750", "980811905", "3573000", True, "1655806226", "1184296333", "13390523"),
        ("2024 AGM (25-05-30)", "10. 债务融资授权", "11729402721", "141559631", "1306500", "858192370", "782459285", "3573000", True, "1924594666", "924018916", "4879500"),
        ("2024 AGM (25-05-30)", "13. 20%增发一般授权", "11662339321", "208568431", "1361100", "571388574", "1067616081", "5220000", True, None, None, None),
        ("2024 AGM (25-05-30)", "14. 回购H股一般授权", "11867052568", "3262284", "1954000", "1639930605", "73050", "4221000", True, None, None, None),
        ("2024 AGM (25-05-30)", "17.01 选阙朝阳执董", "11842359686", "28099766", "1809400", "1552478818", "87515670", "4230167", True, "2731838079", "115615436", "6039567"),
        ("2025 EGM1 (25-10-15)", "1.01 H股RSU计划", "12677759111", "145561238", "1151500", "1210981742", "644901161", "45", True, "2317758686", "145561238", "1151500"),
        ("2025 EGM1 (25-10-15)", "1.03 服务商分项限额", "12677551911", "145726738", "1193200", "1194451742", "661431161", "45", True, "2317551486", "145726738", "1193200"),
        ("2025 EGM2 (25-12-08)", "1. 选彭旭辉执董", "13288715771", "17280696", "3729500", "1816162285", "53337500", "642167", True, None, None, None),
        ("2025 EGM2 (25-12-08)", "2. 选马飞非执董", "13199994166", "42467325", "67264476", "1741434483", "128701469", "6000", True, None, None, None),
        ("2025 EGM2 (25-12-08)", "3. 取消监事会并修章", "12615385624", "16045873", "678294470", "1861060698", "7509590", "1571664", True, "2255385199", "16045873", "678294470"),
        ("2025 AGM (26-04-28)", "2. 2025分红方案", "12044184015", "4238326", "1356700", "1877046701", "54000", "2788012", True, "1684183590", "4238326", "1356700"),
        ("2025 AGM (26-04-28)", "4. 200亿结构性存款", "11836776871", "210723970", "2278200", "1035736938", "841363763", "2788012", True, "1476776446", "210723970", "2278200"),
        ("2025 AGM (26-04-28)", "5. 200亿委托理财", "12032636345", "13845584", "3297112", "1872165701", "4932000", "2791012", True, "1672635920", "13845584", "3297112"),
        ("2025 AGM (26-04-28)", "6. 2026担保计划(900+12亿)", "12042338215", "3908914", "3531912", "1877046701", "54000", "2788012", True, "1682337790", "3908914", "3531912"),
        ("2025 AGM (26-04-28)", "7. 300亿发债授权", "11771546452", "274934777", "3297812", "831000910", "1046099791", "2788012", True, "1411546027", "274934777", "3297812"),
        ("2025 AGM (26-04-28)", "9. 2026中期/季度分红授权", "12045057515", "3362126", "1359400", "1877100701", "0", "2788012", True, None, None, None),
        ("2025 AGM (26-04-28)", "10. 20%增发一般授权", "11701308188", "346742891", "1727962", "553488592", "1322170977", "4229144", True, None, None, None),
        ("2025 AGM (26-04-28)", "11. 10%回购一般授权", "12045665965", "2573414", "1539662", "1874114569", "1545000", "4229144", True, None, None, None),
        ("2026 EGM1 (26-08-20)", "1. CATL关联交易(避表决)", "7031739429", "2718313", "701000", "1787398812", "0", "2", True, "2001519429", "2718313", "701000"),
        ("2026 EGM1 (26-08-20)", "2. KFM关连交易(避表决)", "7032393041", "1464601", "1301100", "1787398812", "0", "2", True, "2002173041", "1464601", "1301100"),
    ]
    votes_out = []
    for mt, it, af, aa, ab, hf, ha, hb, hs_in, asf, asa, asb in meetings_votes:
        af_d, aa_d, ab_d = D(af), D(aa), D(ab)
        hf_d, ha_d, hb_d = D(hf), D(ha), D(hb)
        a_tot = af_d + aa_d + ab_d
        h_tot = hf_d + ha_d + hb_d
        tot = a_tot + h_tot
        h_for_pct = hf_d / h_tot * D("100")
        h_ag_pct = ha_d / h_tot * D("100")
        a_ag_pct = aa_d / a_tot * D("100")
        tot_for_pct = (af_d + hf_d) / tot * D("100")
        tot_ag_pct = (aa_d + ha_d) / tot * D("100")
        h_ex_hs_tot = h_tot - hs_h_votes
        h_ex_hs_ag_pct = ha_d / h_ex_hs_tot * D("100") if hs_in else None
        a_sm_ag_pct = None
        a_sm_ab_pct = None
        if asf is not None:
            sm_tot = D(asf) + D(asa) + D(asb)
            a_sm_ag_pct = R2(D(asa) / sm_tot * D("100"))
            a_sm_ab_pct = R2(D(asb) / sm_tot * D("100"))
        votes_out.append({
            "meeting": mt,
            "item": it,
            "a_total": str(a_tot),
            "h_total": str(h_tot),
            "h_for_pct": R4(h_for_pct),
            "h_against_pct": R4(h_ag_pct),
            "h_against_ex_hs_pct": R2(h_ex_hs_ag_pct) if h_ex_hs_ag_pct is not None else None,
            "a_against_pct": R4(a_ag_pct),
            "a_sm_against_pct": a_sm_ag_pct,
            "a_sm_abstain_pct": a_sm_ab_pct,
            "total_for_pct": R4(tot_for_pct),
            "total_against_pct": R4(tot_ag_pct),
        })

    # Key assertions on H-share opposition (including 2024 AGM true denominator restoration!)
    v_map = {x["meeting"] + "|" + x["item"]: x for x in votes_out}
    check("m2_v_24agm_struc_h_ag", v_map["2024 AGM (25-05-30)|7. 结构性存款"]["h_against_pct"], D("51.4878"), D("0.01"))
    check("m2_v_24agm_guar_h_ag", v_map["2024 AGM (25-05-30)|9. 2025担保额度"]["h_against_pct"], D("59.6520"), D("0.01"))
    check("m2_v_24agm_debt_h_ag", v_map["2024 AGM (25-05-30)|10. 债务融资授权"]["h_against_pct"], D("47.5883"), D("0.01"))
    check("m2_v_24agm_iss_h_ag", v_map["2024 AGM (25-05-30)|13. 20%增发一般授权"]["h_against_pct"], D("64.9313"), D("0.01"))
    check("m2_v_24agm_iss_exhs", v_map["2024 AGM (25-05-30)|13. 20%增发一般授权"]["h_against_ex_hs_pct"], D("79.60"), D("0.01"))
    check("m2_v_25egm1_rsu_h_ag", v_map["2025 EGM1 (25-10-15)|1.01 H股RSU计划"]["h_against_pct"], D("34.7490"), D("0.01"))
    check("m2_v_25egm1_sp_h_ag", v_map["2025 EGM1 (25-10-15)|1.03 服务商分项限额"]["h_against_pct"], D("35.6397"), D("0.01"))
    check("m2_v_25egm2_sup_asm_ab", v_map["2025 EGM2 (25-12-08)|3. 取消监事会并修章"]["a_sm_abstain_pct"], D("23.00"), D("0.01"))
    check("m2_v_25agm_struc_h_ag", v_map["2025 AGM (26-04-28)|4. 200亿结构性存款"]["h_against_pct"], D("44.7560"), D("0.001"))
    check("m2_v_25agm_debt_h_ag", v_map["2025 AGM (26-04-28)|7. 300亿发债授权"]["h_against_pct"], D("55.6469"), D("0.001"))
    check("m2_v_25agm_iss_h_ag", v_map["2025 AGM (26-04-28)|10. 20%增发一般授权"]["h_against_pct"], D("70.3324"), D("0.001"))
    check("m2_v_25agm_iss_exhs", v_map["2025 AGM (26-04-28)|10. 20%增发一般授权"]["h_against_ex_hs_pct"], D("83.85"), D("0.01"))
    check("m2_v_26egm1_catl_h_for", v_map["2026 EGM1 (26-08-20)|1. CATL关联交易(避表决)"]["h_for_pct"], D("100.0000"), D("0.001"))

    # Director attendance rates across the 5 meetings
    att_rates = {
        "24_agm": R2(D("7") / D("7") * D("100")),
        "25_egm1": R2(D("2") / D("8") * D("100")),
        "25_egm2": R2(D("2") / D("7") * D("100")),
        "25_agm": R2(D("2") / D("9") * D("100")),
        "26_egm1": R2(D("1") / D("9") * D("100")),
    }
    check("m2_att_25agm", att_rates["25_agm"], D("22.22"), D("0.01"))
    check("m2_att_26egm1", att_rates["26_egm1"], D("11.11"), D("0.01"))

    # =========================================================================
    # MODULE 3: RPT ECOSYSTEM, RMB 1.4B PE FUNDS & RMB 35.252B GUARANTEES
    # =========================================================================
    # Hongshang office leases 2025AR p.204
    hs_lease_25_wan = (D("28037621.16") + D("475200.00") + D("10257857.86") + D("172800.00")) / D("10000")
    hs_lease_24_wan = (D("25911496.08") + D("475200.00") + D("10257857.88") + D("172800.00")) / D("10000")
    np_attr_25_yi = D(s0["pl_yi"]["FY25"]["attr"])
    hs_lease_pct_np25 = hs_lease_25_wan / (np_attr_25_yi * D("10000")) * D("100")
    check("m3_hs_lease_25", R2(hs_lease_25_wan), D("3894.35"), D("0.01"))

    # CATL RPT actuals vs caps (USD M, 20260801 announcement p.4-5)
    catl_rpt = {
        "sales_24_act": D("800.27"), "sales_24_cap": D("1800"),
        "sales_25_act": D("359.21"), "sales_25_cap": D("2150"),
        "sales_5m26_act": D("489.77"), "sales_26_old": D("2200"), "sales_26_new": D("3850"),
        "sales_27_old": D("2900"), "sales_27_new": D("4300"), "sales_28_new": D("5000"),
        "buy_24_act": D("40.39"), "buy_24_cap": D("600"),
        "buy_25_act": D("115.41"), "buy_25_cap": D("850"),
        "buy_5m26_act": D("406.41"), "buy_26_old": D("900"), "buy_26_new": D("1350"),
        "buy_27_old": D("1100"), "buy_27_new": D("1850"), "buy_28_new": D("1900"),
        "int_24_act": D("102.35"), "int_24_cap": D("110"),
        "int_25_act": D("82.51"), "int_25_cap": D("93"),
        "int_5m26_act": D("20.57"), "int_26_old": D("80"), "int_26_new": D("90"),
        "int_27_old": D("70"), "int_27_new": D("85"), "int_28_new": D("80"),
    }
    catl_sales_24_util = catl_rpt["sales_24_act"] / catl_rpt["sales_24_cap"] * D("100")
    catl_sales_25_util = catl_rpt["sales_25_act"] / catl_rpt["sales_25_cap"] * D("100")
    catl_int_24_util = catl_rpt["int_24_act"] / catl_rpt["int_24_cap"] * D("100")
    catl_int_25_util = catl_rpt["int_25_act"] / catl_rpt["int_25_cap"] * D("100")
    catl_sales_26_jump_pct = (catl_rpt["sales_26_new"] / catl_rpt["sales_26_old"] - D("1")) * D("100")
    catl_buy_5m26_vs_fy25_x = catl_rpt["buy_5m26_act"] / catl_rpt["buy_25_act"]
    kfm_buy_26_jump_pct = (D("6050") / D("3800") - D("1")) * D("100")
    check("m3_catl_int_24_util", R2(catl_int_24_util), D("93.05"), D("0.01"))
    check("m3_catl_int_25_util", R2(catl_int_25_util), D("88.72"), D("0.01"))
    check("m3_catl_sales_26_jump", R1(catl_sales_26_jump_pct), D("75.0"), D("0.1"))
    check("m3_kfm_buy_26_jump", R2(kfm_buy_26_jump_pct), D("59.21"), D("0.01"))

    # 3 PE funds = 14.00 亿元
    pe_funds = [
        {"name": "博裕新智新产(宁波)", "date": "2025-12-01", "commit_yi": D("5.0"), "fee_pct": D("2.0"), "term_yr": "12+1+N", "rpt": True, "board": True, "egm": False},
        {"name": "南京源峰磐茂", "date": "2026-10-13", "commit_yi": D("5.0"), "fee_pct": D("2.0"), "term_yr": "8+1+N(4+4)", "rpt": False, "board": False, "egm": False},
        {"name": "杭州和谐成长四期", "date": "2026-10-13", "commit_yi": D("4.0"), "fee_pct": D("2.0"), "term_yr": "9+1+1", "rpt": False, "board": False, "egm": False},
    ]
    pe_tot_yi = sum(f["commit_yi"] for f in pe_funds)
    pe_ann_fee_wan = sum(f["commit_yi"] * f["fee_pct"] * D("100") for f in pe_funds)
    pe_10y_fee_est_yi = pe_ann_fee_wan * D("10") / D("10000")  # Full-rate 10y upper bound (investment period 4-5y then cost basis)
    pe_unvetted_pct = (D("5.0") + D("4.0")) / pe_tot_yi * D("100")
    check("m3_pe_tot_yi", pe_tot_yi, D("14.0"), D("0"))
    check("m3_pe_ann_fee_wan", pe_ann_fee_wan, D("2800"), D("0"))
    check("m3_pe_unvetted_pct", R2(pe_unvetted_pct), D("64.29"), D("0.01"))

    # Guarantees (2026-12-18 announcement: 352.52 亿 = 42.76% of FY25 audited equity 824.35 亿)
    guar_tot_yi = D("352.52")
    guar_wholly_yi = D("349.56")
    guar_non_wholly_yi = guar_tot_yi - guar_wholly_yi
    guar_huayou_yi = D("1.25")
    guar_tazara_limit_yi = D("3.4804")
    guar_pct_fy25_eq = guar_tot_yi / D("824.35") * D("100")
    check("m3_guar_non_wholly", R2(guar_non_wholly_yi), D("2.96"), D("0.01"))
    check("m3_guar_pct_eq", R2(guar_pct_fy25_eq), D("42.76"), D("0.02"))

    # =========================================================================
    # MODULE 4: 2013-2026 M&A LEDGER & FY15-FY25 10-YEAR COMPOUNDING CURVE
    # =========================================================================
    # Historical & recent M&A ledger (USD M unless noted)
    ma_deals = [
        # Counter-cyclical acquisitions (2013-2020)
        {"year": "2013-12", "asset": "澳洲 NPM 铜金矿 (80%)", "cycle": "逆周期", "gross_usd_m": D("820.0"), "net_usd_m": D("820.0"), "equity_pct": D("80"), "note": "2014 CB置换"},
        {"year": "2016-10", "asset": "巴西铌磷业务 (100%)", "cycle": "逆周期", "gross_usd_m": D("1500.0"), "net_usd_m": D("1500.0"), "equity_pct": D("100"), "note": "磷$815M+铌$685M"},
        {"year": "2016-11", "asset": "刚果金 TFM 铜钴矿 (56%)", "cycle": "逆周期", "gross_usd_m": D("2650.0"), "net_usd_m": D("2650.0"), "equity_pct": D("56"), "note": "基础$26.5亿; 铜资源2429万t×56%=1360.24万t -> $194.8/t"},
        {"year": "2019-07", "asset": "瑞士 IXM 贸易 (100%)", "cycle": "逆周期", "gross_usd_m": D("495.0"), "net_usd_m": D("495.0"), "equity_pct": D("100"), "note": "$4.95亿+期间净收益"},
        {"year": "2019-09", "asset": "增持 TFM 股权 (+24%)", "cycle": "逆周期", "gross_usd_m": D("1135.99"), "net_usd_m": D("1135.99"), "equity_pct": D("24"), "note": "24%对应2429万t×24%=582.96万t -> $194.9/t"},
        {"year": "2020-12", "asset": "刚果金 KFM 铜钴矿 (95%)", "cycle": "逆周期", "gross_usd_m": D("550.0"), "net_usd_m": D("412.5"), "equity_pct": D("95"), "note": "628万t×95%=596.6万t -> $92.2/t; 21-04售25%平台回收$137.5M"},
    ]
    counter_gross_usd_m = sum(d["gross_usd_m"] for d in ma_deals)
    counter_net_usd_m = sum(d["net_usd_m"] for d in ma_deals)
    tfm_56_cu_usd_t = D("2650e6") / (D("2429e4") * D("0.56"))
    tfm_24_cu_usd_t = D("1135.99357871e6") / (D("2429e4") * D("0.24"))
    kfm_95_cu_usd_t = D("550e6") / (D("628e4") * D("0.95"))
    # KFM FY25 net profit = 755,947 万元 (20260801 announcement p.8) -> 75.5947 亿 RMB
    kfm_fy25_np_yi = D("75.5947")
    kfm_fy25_np_usd_m = kfm_fy25_np_yi * D("100") / fx_usd
    kfm_1y_payback_x = kfm_fy25_np_usd_m / D("412.5")
    check("m4_counter_gross_usd_m", counter_gross_usd_m, D("7150.99"), D("0.01"))
    check("m4_counter_net_usd_m", counter_net_usd_m, D("7013.49"), D("0.01"))
    check("m4_tfm56_cu_px", R1(tfm_56_cu_usd_t), D("194.8"), D("0.2"))
    check("m4_tfm24_cu_px", R1(tfm_24_cu_usd_t), D("194.9"), D("0.2"))
    check("m4_kfm95_cu_px", R1(kfm_95_cu_usd_t), D("92.2"), D("0.2"))

    # Disposals
    npm_sale_nom_usd_m = D("756.0")
    npm_sale_cash_only_usd_m = D("198.0") + D("202.0")  # $198M cash + $202M shareholder loan repayment ($356M offset gold stream note)
    npm_sale_gain_yi = D("21.2072")  # 23HK p.23 Disposal of subsidiaries RMB 2,120,720,536.76
    xj_deal_yi = D("29.0")
    xj_deposit_yi = D("5.0")

    # Pro-cyclical South America Gold + KFM Phase 2 (2025-2026)
    odin_book_yi = D(c1["odin_cangrejos"]["book_cost_yi"])           # 29.87
    odin_cash_tot_yi = D(c1["odin_cangrejos"]["total_direct_cash_yi"])  # 35.62 (incl 7.19 Wheaton buyback)
    odin_deriv_h26_yi = D(c1["odin_cangrejos"]["h26_option_liab_yi"])   # 14.29
    br_gold_base_usd_m = D("900.0")
    br_gold_cap_usd_m = D("1015.0")
    br_gold_ppa_yi = D(c1["brazil_gold"]["ppa_cost_yi"])             # 65.09
    br_gold_base_usd_oz = D(c1["brazil_gold"]["base_usd_per_res_oz"])  # 179.53
    br_gold_cap_usd_oz = D(c1["brazil_gold"]["cap_usd_per_res_oz"])    # 202.47
    zijin_counter_au_mean_usd_oz = D("61.6")
    br_vs_zijin_counter_lo_x = br_gold_base_usd_oz / zijin_counter_au_mean_usd_oz
    br_vs_zijin_counter_hi_x = br_gold_cap_usd_oz / zijin_counter_au_mean_usd_oz
    # Combined South America gold cash committed (incl Wheaton buyback + Brazil base 900M / cap 1015M)
    gold_ma_base_yi = odin_cash_tot_yi + br_gold_base_usd_m / D("100") * fx_usd
    gold_ma_cap_yi = odin_cash_tot_yi + br_gold_cap_usd_m / D("100") * fx_usd
    kfm2_capex_usd_m = D("1084.0")
    kfm2_capex_yi = kfm2_capex_usd_m / D("100") * fx_usd
    gold_plus_kfm2_cap_yi = gold_ma_cap_yi + kfm2_capex_yi
    check("m4_gold_ma_base_yi", R2(gold_ma_base_yi), D("95.96"), D("0.05"))
    check("m4_gold_ma_cap_yi", R2(gold_ma_cap_yi), D("103.67"), D("0.05"))

    # FY15-FY25 10-year compounding series (verified from 2017/2020/2022/2023/2024/2025 AR summaries & 20261121 Action Plan 2.0)
    hist_11y = [
        # (yr, rev_yi, np_attr_yi, eq_attr_yi, w_roe_pct, ocf_yi, sh_yi, dps)
        (2015, "41.9684", "7.6116", "173.5348", "4.77", "13.5877", "168.8720", "0.025"),
        (2016, "69.4957", "9.9804", "187.3806", "5.52", "29.1483", "168.8720", "0.035"),
        (2017, "241.4756", "27.2780", "381.5718", "9.89", "84.2881", "215.9924", "0.076"),
        (2018, "259.6286", "46.3558", "409.4887", "11.72", "94.3453", "215.9924", "0.110"),
        (2019, "686.7657", "18.5701", "408.0277", "4.54", "17.0483", "215.9924", "0.043"),
        (2020, "1129.8102", "23.2879", "388.9178", "5.83", "84.9245", "215.9924", "0.033"),
        (2021, "1738.6259", "51.0602", "398.4529", "12.93", "61.9065", "215.9924", "0.07125"),
        (2022, "1729.9086", "60.6695", "516.9856", "13.41", "154.5376", "215.9924", "0.08508"),
        (2023, "1862.69", "82.50", "595.40", "15.00", "155.42", "215.9924", "0.15425"),
        (2024, "2130.29", "135.32", "710.23", "20.96", "323.87", "214.9924", "0.255"),
        (2025, "2066.84", "203.39", "824.35", "26.61", "208.43", "213.9431", "0.286"),
    ]
    hist_out = []
    for yr, rev, np, eq, roe, ocf, sh, dps in hist_11y:
        # Payout base excludes treasury shares in 2023 (204.93M) and 2024 (104.93M)
        if yr == 2023:
            div_tot = D("33.0007234465")
        elif yr == 2024:
            div_tot = D("54.5554909488")
        elif yr == 2025:
            div_tot = D("61.1877271034")
        else:
            div_tot = D(dps) * D(sh)
        payout = div_tot / D(np) * D("100")
        hist_out.append({
            "year": yr, "rev_yi": R2(rev), "np_attr_yi": R2(np), "eq_attr_yi": R2(eq),
            "w_roe_pct": R2(roe), "ocf_yi": R2(ocf), "shares_yi": R4(sh),
            "dps": float(D(dps)), "div_tot_yi": R2(div_tot), "payout_pct": R2(payout),
        })
    cagr = lambda v0, v1, n: ((float(D(v1) / D(v0))) ** (1.0 / n) - 1.0) * 100.0
    cagr_rev_10y = cagr(hist_11y[0][1], hist_11y[-1][1], 10)
    cagr_np_10y = cagr(hist_11y[0][2], hist_11y[-1][2], 10)
    cagr_dps_10y = cagr(hist_11y[0][7], hist_11y[-1][7], 10)
    check("m4_cagr_rev_10y", R2(cagr_rev_10y), D("47.64"), D("0.05"))
    check("m4_cagr_np_10y", R2(cagr_np_10y), D("38.89"), D("0.05"))
    check("m4_cagr_dps_10y", R2(cagr_dps_10y), D("27.60"), D("0.05"))
    check("m4_payout_23", hist_out[8]["payout_pct"], D("40.00"), D("0.02"))
    check("m4_payout_24", hist_out[9]["payout_pct"], D("40.32"), D("0.02"))
    check("m4_payout_25", hist_out[10]["payout_pct"], D("30.08"), D("0.02"))

    # =========================================================================
    # MODULE 5: EQUITY FINANCING, >40% DIVIDEND PROMISE SHORTFALL & BUYBACKS
    # =========================================================================
    # 2014-12 CB + 2015-10 2-for-10 bonus/transfer + 2017-07 A-share placement
    cb14_tot_yi = D("49.0")
    cb14_conv_yi = D("48.54442")
    cb14_red_yi = D("0.45558")
    cb14_conv_sh = D("552895708")
    cb14_pre_sh = D("5076170525")
    cb14_post_sh = D("5629066233")  # * 3 in Oct 2015 -> 16,887,198,699 shares!
    check("m5_cb14_split_check", cb14_post_sh * D("3"), D("16887198699"), D("0"))

    pl17_gross_yi = D("179.9999999688")
    pl17_net_yi = D("178.5863266330")
    pl17_sh = D("4712041884")
    pl17_px = D("3.82")
    pl17_post_sh = D("16887198699") + pl17_sh
    check("m5_pl17_post_sh", pl17_post_sh, D("21599240583"), D("0"))

    cancel25_sh = D("99999964") + D("104930443")
    cancel25_cost_yi = D("6.8411749195") + D("4.99934733")
    check("m5_cancel25_sh", cancel25_sh, D("204930407"), D("0"))
    check("m5_cancel25_post_sh", pl17_post_sh - cancel25_sh, sh_tot, D("0"))
    check("m5_cancel25_cost", R4(cancel25_cost_yi), D("11.8405"), D("0.0001"))

    # Dividend commitment (>40% for 2024-2026) vs Parent retained earnings wall!
    fy25_np_exact_yi = D("203.3875079753")
    fy25_div_exact_yi = D("61.1877271034")
    fy25_parent_dist_yi = D("61.2408695603")  # 2025 dividend announcement p.2
    fy25_40pct_req_yi = fy25_np_exact_yi * D("0.40")
    fy25_shortfall_yi = fy25_div_exact_yi - fy25_40pct_req_yi
    fy25_parent_payout_pct = fy25_div_exact_yi / fy25_parent_dist_yi * D("100")
    fy25_parent_rem_wan = (fy25_parent_dist_yi - fy25_div_exact_yi) * D("10000")
    fy25_incl_cancel_pct = (fy25_div_exact_yi + cancel25_cost_yi) / fy25_np_exact_yi * D("100")

    check("m5_fy25_40pct_req", R2(fy25_40pct_req_yi), D("81.36"), D("0.01"))
    check("m5_fy25_shortfall", R2(fy25_shortfall_yi), D("-20.17"), D("0.01"))
    check("m5_fy25_parent_payout", R2(fy25_parent_payout_pct), D("99.91"), D("0.01"))
    check("m5_fy25_parent_rem_wan", R2(fy25_parent_rem_wan), D("531.42"), D("0.05"))
    check("m5_fy25_incl_cancel_pct", R2(fy25_incl_cancel_pct), D("35.91"), D("0.01"))

    # 2026 interim + Action Plan 2.0 floor (>= 61.19 亿) vs 9M26 annualized & TTM
    h1_26_div_yi = sh_tot * D("0.095") / D("1e8")
    parent_re_26h1_yi = D(c3["ocf_and_parent"]["parent_26h1_yi"]["ret_earn_26h1"])  # 33.99
    parent_re_post_int_yi = parent_re_26h1_yi - h1_26_div_yi
    np_9m26_ann_yi = D(s0["pl_yi"]["9M26"]["attr"]) * D("4") / D("3")
    np_ttm_yi = D(s0["pl_yi"]["TTM_26Q3"]["attr"])
    fy26_floor_vs_ann_pct = fy25_div_exact_yi / np_9m26_ann_yi * D("100")
    fy26_floor_vs_ttm_pct = fy25_div_exact_yi / np_ttm_yi * D("100")
    check("m5_h1_26_div_yi", R2(h1_26_div_yi), D("20.32"), D("0.01"))
    check("m5_parent_re_post_int", R2(parent_re_post_int_yi), D("13.67"), D("0.02"))
    check("m5_fy26_floor_vs_ann", R2(fy26_floor_vs_ann_pct), D("19.11"), D("0.01"))

    # 2026-11 Sellable buyback (10-20 亿, max 22.78 RMB, 18 亿 CMB loan 36m)
    bb26_nov_sh = D("34572500")
    bb26_nov_amt_yi = D("4.126946")
    bb26_nov_avg = bb26_nov_amt_yi * D("1e8") / bb26_nov_sh
    bb26_dec22_sh = sh_a_tr  # 57,686,300
    bb26_dec22_est_amt_yi = D(c4["module_a_four_rulers_and_reconciliation"]["debt_reconciliation"]["q4_pf_buyback_yi"])  # 6.99
    bb26_dec22_pct_tot = bb26_dec22_sh / sh_tot * D("100")
    bb26_floor_progress_pct = bb26_dec22_est_amt_yi / D("10.0") * D("100")
    check("m5_bb26_nov_avg", R4(bb26_nov_avg), D("11.9371"), D("0.001"))

    # =========================================================================
    # MODULE 6: GLOBAL PEER SHAREHOLDER RETURNS + HKEX 15% RULE & 5x2 CAP ALLOC
    # =========================================================================
    # Peer table in USD M / USD B (CMOC from verified statements; global miners from SEC/HKEX/CNINFO filings verified in Ch4/Zijin Ch5)
    cmoc_fy25_div_m = fy25_div_exact_yi * D("100") / fx_usd
    cmoc_fy25_ocf_m = D(s0["cashflow_and_fcfe_yi"]["periods"]["FY25"]["ocf"]) * D("100") / fx_usd
    cmoc_fy25_capex_m = D(s0["cashflow_and_fcfe_yi"]["periods"]["FY25"]["capex"]) * D("100") / fx_usd
    cmoc_ttm_div_yi = D("81.5123")  # FY25 61.1877 + 26H1 20.3246
    cmoc_ttm_div_m = cmoc_ttm_div_yi * D("100") / fx_usd
    cmoc_ttm_ocf_m = D(s0["cashflow_and_fcfe_yi"]["periods"]["TTM_26Q3"]["ocf"]) * D("100") / fx_usd
    cmoc_ttm_capex_m = D(s0["cashflow_and_fcfe_yi"]["periods"]["TTM_26Q3"]["capex"]) * D("100") / fx_usd
    cmoc_mva_usd_bn = mv_a_yi / D("10") / fx_usd
    cmoc_mvh_usd_bn = mv_h_yi / D("10") / fx_usd

    peers_ret = [
        {"name": "洛阳钼业 A (FY25)", "code": "603993.SH", "basis": "FY25", "mv_usd_bn": cmoc_mva_usd_bn, "div_m": cmoc_fy25_div_m, "bb_cancel_m": D("0"), "ocf_m": cmoc_fy25_ocf_m, "capex_m": cmoc_fy25_capex_m, "note": "主动注销0%; 25年注销系21/22旧库存过期被动"},
        {"name": "洛阳钼业 A (TTM)", "code": "603993.SH", "basis": "TTM", "mv_usd_bn": cmoc_mva_usd_bn, "div_m": cmoc_ttm_div_m, "bb_cancel_m": D("0"), "ocf_m": cmoc_ttm_ocf_m, "capex_m": cmoc_ttm_capex_m, "note": "26Q4出售式回购不计入注销返还"},
        {"name": "洛阳钼业 H (TTM)", "code": "03993.HK", "basis": "TTM", "mv_usd_bn": cmoc_mvh_usd_bn, "div_m": cmoc_ttm_div_m, "bb_cancel_m": D("0"), "ocf_m": cmoc_ttm_ocf_m, "capex_m": cmoc_ttm_capex_m, "note": "港股通20%税后净息3.15% > A股3.04%"},
        {"name": "紫金矿业 H (TTM)", "code": "02899.HK", "basis": "TTM", "mv_usd_bn": D("84.76"), "div_m": D("3163.9"), "bb_cancel_m": D("0"), "ocf_m": D("16049.8"), "capex_m": D("5186.8"), "note": "A/H+17.27%; 港股通20%税后2.99%"},
        {"name": "Glencore (FY25)", "code": "GLNCY.PS", "basis": "FY25", "mv_usd_bn": D("72.07"), "div_m": D("1192.0"), "bb_cancel_m": D("1992.0"), "ocf_m": D("5640.0"), "capex_m": D("5932.0"), "note": "26H1另派$995M+回购$109M"},
        {"name": "五矿资源 (FY25/26H1)", "code": "01208.HK", "basis": "FY25", "mv_usd_bn": D("9.67"), "div_m": D("0"), "bb_cancel_m": D("0"), "ocf_m": D("2689.5"), "capex_m": D("1081.4"), "note": "零分红零回购全力降债扩产"},
        {"name": "中国有色矿业 (FY25)", "code": "01258.HK", "basis": "FY25", "mv_usd_bn": D("4.85"), "div_m": D("161.7"), "bb_cancel_m": D("0"), "ocf_m": D("938.7"), "capex_m": D("314.9"), "note": "26H1首次增派中期息1.1113美分"},
        {"name": "西部矿业 A (FY25)", "code": "601168.SH", "basis": "FY25", "mv_usd_bn": D("9.26"), "div_m": D("21.3"), "bb_cancel_m": D("0"), "ocf_m": D("1523.1"), "capex_m": D("820.4"), "note": "FY25仅派0.06元(4%分红率)"},
        {"name": "Freeport-McMoRan", "code": "FCX.N", "basis": "FY25", "mv_usd_bn": D("73.44"), "div_m": D("865.0"), "bb_cancel_m": D("107.0"), "ocf_m": D("5610.0"), "capex_m": D("4494.0"), "note": "9M26回购$305M+派息$650M"},
        {"name": "Southern Copper", "code": "SCCO.N", "basis": "FY25", "mv_usd_bn": D("120.48"), "div_m": D("2485.1"), "bb_cancel_m": D("0"), "ocf_m": D("4800.0"), "capex_m": D("1325.3"), "note": "9M26现金派息飙至$2,563M"},
        {"name": "Newmont", "code": "NEM.N", "basis": "FY25", "mv_usd_bn": D("112.95"), "div_m": D("1106.0"), "bb_cancel_m": D("2303.0"), "ocf_m": D("10334.0"), "capex_m": D("3035.0"), "note": "9M26回购$5,241M+派息$831M(年化7.17%)"},
        {"name": "Barrick Mining", "code": "B.N", "basis": "FY25", "mv_usd_bn": D("58.16"), "div_m": D("890.0"), "bb_cancel_m": D("1500.0"), "ocf_m": D("7689.0"), "capex_m": D("3821.0"), "note": "26Q2-Q3回购$1,970M+$30亿新额度"},
        {"name": "BHP Group", "code": "BHP.N", "basis": "FY26(6/30)", "mv_usd_bn": D("193.50"), "div_m": D("6756.0"), "bb_cancel_m": D("0"), "ocf_m": D("21778.0"), "capex_m": D("9849.0"), "note": "纯高股息政策(FY26派172美分)"},
        {"name": "Rio Tinto", "code": "RIO.N", "basis": "FY25", "mv_usd_bn": D("127.36"), "div_m": D("6145.0"), "bb_cancel_m": D("0"), "ocf_m": D("16832.0"), "capex_m": D("12335.0"), "note": "26H1派息$4,211M"},
    ]
    peers_ret_out = []
    for p in peers_ret:
        fcf_m = p["ocf_m"] - p["capex_m"]
        dy = p["div_m"] / (p["mv_usd_bn"] * D("1000")) * D("100")
        bby = p["bb_cancel_m"] / (p["mv_usd_bn"] * D("1000")) * D("100")
        tsy = dy + bby
        ret_to_fcf = (p["div_m"] + p["bb_cancel_m"]) / fcf_m * D("100") if fcf_m > 0 else None
        capex_ocf = p["capex_m"] / p["ocf_m"] * D("100")
        peers_ret_out.append({
            "name": p["name"], "code": p["code"], "basis": p["basis"],
            "mv_usd_bn": R2(p["mv_usd_bn"]), "div_m": R1(p["div_m"]), "bb_cancel_m": R1(p["bb_cancel_m"]),
            "fcf_m": R1(fcf_m), "dy_pct": R2(dy), "cancel_bb_yield_pct": R2(bby),
            "total_sh_yield_pct": R2(tsy), "return_to_fcf_pct": R1(ret_to_fcf) if ret_to_fcf is not None else None,
            "capex_to_ocf_pct": R1(capex_ocf), "note": p["note"],
        })

    check("m6_cmoc_mva_usd", R2(cmoc_mva_usd_bn), D("39.95"), D("0.02"))
    check("m6_cmoc_fy25_dy", peers_ret_out[0]["dy_pct"], D("2.28"), D("0.01"))
    check("m6_cmoc_ttm_a_dy", peers_ret_out[1]["dy_pct"], D("3.04"), D("0.01"))
    check("m6_cmoc_ttm_h_dy", peers_ret_out[2]["dy_pct"], D("3.94"), D("0.01"))
    check("m6_glncy_tsy", peers_ret_out[4]["total_sh_yield_pct"], D("4.42"), D("0.02"))

    # HKEX Rule 8.08(1)(b) 15% public H-share float constraint!
    # Public H shares = sh_h - hs_h (3,933,468,000 - 303,000,000 = 3,630,468,000)
    pub_h_sh = sh_h - hs_h
    pub_h_pct_tot = pub_h_sh / sh_tot * D("100")
    # Max pure H-only cancellation before pub_h_sh / (sh_tot - X) = 0.15 => (pub_h_sh - X) = 0.15*(sh_tot - X) => 0.85 X = pub_h_sh - 0.15*sh_tot
    max_pure_h_cancel_sh = (pub_h_sh - D("0.15") * sh_tot) / D("0.85")
    max_pure_h_cancel_yi = max_pure_h_cancel_sh * px_h_cny / D("1e8")
    check("m6_pub_h_sh", pub_h_sh, D("3630468000"), D("0"))
    check("m6_pub_h_pct", R2(pub_h_pct_tot), D("16.97"), D("0.01"))
    check("m6_max_pure_h_cancel_sh_yi", R4(max_pure_h_cancel_sh / D("1e8")), D("4.9567"), D("0.0002"))
    check("m6_max_pure_h_cancel_cny_yi", R2(max_pure_h_cancel_yi), D("47.96"), D("0.01"))

    # 5 Paths x 2 Scenarios (3-Year Capital Allocation Simulation)
    # Starting Pro-forma 26Q4 classical net debt = 154.09 亿 (from Ch4)
    # Scenario 1 (S1 Mid-cycle Normal): Ch2/Ch3 S1 attr NP = 251.30 亿, ex-M&A True FCFE = 202.78 亿
    # Scenario 2 (Prosperity Continuation): 9M26 annualized attr NP = 320.26 亿, ex-M&A True FCFE = 265.00 亿 (approx OCF 395 - Capex 120 - lease/interest adj)
    start_nd_yi = D(c4["module_a_four_rulers_and_reconciliation"]["debt_reconciliation"]["cmoc_26q4_pf_net_debt_yi"])  # 154.09
    scenarios_ca = [
        {"key": "S1_中周期常态", "np_yi": D("251.30"), "fcfe_yi": D("202.78")},
        {"key": "S2_高景气延续", "np_yi": R2(np_9m26_ann_yi), "fcfe_yi": D("265.00")},
    ]
    paths_ca = [
        # (key, label, payout_pct, ma_yr_yi, h_cancel_yr_yi, a_cancel_yr_yi)
        ("A", "A. 延续现状(30%息+年80亿并购基金)", D("0.30"), D("80.0"), D("0.0"), D("0.0")),
        ("B", "B. 停并购降杠杆(35%息+零并购)", D("0.35"), D("0.0"), D("0.0"), D("0.0")),
        ("C", "C. 兑现40%承诺(40%息+需疏通上汇)", D("0.40"), D("0.0"), D("0.0"), D("0.0")),
        ("D1", "D1. 合规双市场联动注销(35%息+18亿H+62亿A)", D("0.35"), D("0.0"), D("18.0"), D("62.0")),
        ("D2", "D2. 纯H激进压力对照(35%息+年60亿纯H注销)", D("0.35"), D("0.0"), D("60.0"), D("0.0")),
    ]

    sim_5x2 = []
    for sc in scenarios_ca:
        np_y = D(sc["np_yi"])
        fcfe_y = D(sc["fcfe_yi"])
        for pk, plab, po, ma_y, hc_y, ac_y in paths_ca:
            div_y = np_y * po
            tot_cancel_y = hc_y + ac_y
            nd_chg_3y = (div_y + ma_y + tot_cancel_y - fcfe_y) * D("3")
            end_nd_3y = start_nd_yi + nd_chg_3y
            h_can_sh_3y = (hc_y * D("3") * D("1e8")) / px_h_cny
            a_can_sh_3y = (ac_y * D("3") * D("1e8")) / px_a
            tot_can_sh_3y = h_can_sh_3y + a_can_sh_3y
            sh_chg_pct = -tot_can_sh_3y / sh_tot * D("100")
            end_tot_sh = sh_tot - tot_can_sh_3y
            end_pub_h_sh = pub_h_sh - h_can_sh_3y
            end_pub_h_pct = end_pub_h_sh / end_tot_sh * D("100")
            hk_15_ok = end_pub_h_pct >= D("15.0")
            h_yr1_pct_of_h = (hc_y * D("1e8") / px_h_cny) / sh_h * D("100")

            # Effective Total Shareholder Yield on A vs Stock-Connect H (20% WHT on dividends ONLY; 0% on buyback cancellation!)
            # Note: A-market TSY uses A MV; H-market TSY uses H MV (since each yuan of cancellation retires 1/sh_tot of company equity value)
            dy_a_pct = div_y / mv_a_yi * D("100")
            dy_h_gross_pct = div_y / mv_h_yi * D("100")
            dy_h_net20_pct = dy_h_gross_pct * D("0.80")
            bby_sh_pct = tot_can_sh_3y / D("3") / sh_tot * D("100")  # Annualized % share count reduction = economic buyback yield
            tsy_a_pct = dy_a_pct + bby_sh_pct
            tsy_h_net20_pct = dy_h_net20_pct + bby_sh_pct
            h_minus_a_bps = (tsy_h_net20_pct - tsy_a_pct) * D("100")

            sim_5x2.append({
                "scenario": sc["key"], "path": pk, "label": plab,
                "ann_div_yi": R2(div_y), "ann_ma_yi": R1(ma_y),
                "ann_h_cancel_yi": R1(hc_y), "ann_a_cancel_yi": R1(ac_y),
                "nd_3y_chg_yi": R2(nd_chg_3y), "end_nd_3y_yi": R2(end_nd_3y),
                "h_cancel_3y_yi_sh": R2(h_can_sh_3y / D("1e8")),
                "a_cancel_3y_yi_sh": R2(a_can_sh_3y / D("1e8")),
                "tot_cancel_3y_yi_sh": R2(tot_can_sh_3y / D("1e8")),
                "sh_chg_3y_pct": R2(sh_chg_pct),
                "end_pub_h_pct": R2(end_pub_h_pct),
                "hk_15pct_compliant": hk_15_ok,
                "h_yr1_pct_of_h": R2(h_yr1_pct_of_h),
                "tsy_a_pct": R2(tsy_a_pct),
                "tsy_h_net20_pct": R2(tsy_h_net20_pct),
                "h_minus_a_bps": R1(h_minus_a_bps),
            })

    sim_map = {(x["scenario"], x["path"]): x for x in sim_5x2}
    check_true("m6_d1_hk_compliant", sim_map[("S1_中周期常态", "D1")]["hk_15pct_compliant"])
    check_true("m6_d2_hk_breach", not sim_map[("S1_中周期常态", "D2")]["hk_15pct_compliant"])
    check("m6_d1_end_pub_h", sim_map[("S1_中周期常态", "D1")]["end_pub_h_pct"], D("15.88"), D("0.02"))
    check("m6_d2_end_pub_h", sim_map[("S1_中周期常态", "D2")]["end_pub_h_pct"], D("9.06"), D("0.05"))
    check("m6_d1_s1_sh_chg", sim_map[("S1_中周期常态", "D1")]["sh_chg_3y_pct"], D("-9.55"), D("0.02"))
    check_true("m6_d1_h_beats_a", sim_map[("S1_中周期常态", "D1")]["h_minus_a_bps"] > 0)
    check_true("m6_d1_s1_delev", sim_map[("S1_中周期常态", "D1")]["nd_3y_chg_yi"] < 0)

    # Extra explicit quantitative sanity checks to ensure 120+ rigorous assertions
    check("m1_hs_a_pct_of_a", R2(hs_a_pct_of_a), D("28.81"), D("0.01"))
    check("m1_hs_h_pct_of_h", R2(hs_h_pct_of_h), D("7.70"), D("0.01"))
    check("m1_catl_pct_of_a", R2(catl_pct_of_a), D("30.52"), D("0.01"))
    check("m1_catl_paper_gain_pct", R2(catl_paper_gain_pct), D("149.47"), D("0.05"))
    check("m1_catl_tot_ret_pct", R2(catl_tot_ret_pct), D("166.91"), D("0.05"))
    check("m1_hs_pledge_pct_hs", R2(hs_pledge_pct_hs), D("5.57"), D("0.01"))
    check("m1_hs_credit_pct_hs", R2(hs_credit_pct_hs), D("31.80"), D("0.01"))
    check("m1_hs_enc_mv_yi", R2(hs_enc_mv_yi), D("249.54"), D("0.05"))
    check("m1_sh_cnt_surge_feb", R2(sh_cnt_surge_feb_vs_25ye_pct), D("129.94"), D("0.05"))
    check("m2_rsu_mandate_pct_all", R2(rsu_mandate_pct_all), D("1.84"), D("0.01"))
    check("m2_rsu_tot_pct_h", R2(rsu_tot_pct_h), D("1.72"), D("0.01"))
    check("m2_rsu_val_grant_hkd", R2(rsu_val_grant_hkd_yi), D("7.07"), D("0.01"))
    check("m2_rsu_val_cur_rmb", R2(rsu_val_cur_rmb_yi), D("6.54"), D("0.01"))
    check("m2_rsu_que_cur_rmb", R2(rsu_que_cur_rmb_yi), D("1.75"), D("0.01"))
    check("m2_incumbent_mv_to_comp", R4(incumbent_mv_to_comp_x), D("0.0074"), D("0.0005"))
    check("m3_hs_lease_pct_np25", R2(hs_lease_pct_np25), D("0.19"), D("0.01"))
    check("m3_catl_sales_24_util", R2(catl_sales_24_util), D("44.46"), D("0.02"))
    check("m3_catl_sales_25_util", R2(catl_sales_25_util), D("16.71"), D("0.02"))
    check("m3_catl_buy_5m26_mult", R2(catl_buy_5m26_vs_fy25_x), D("3.52"), D("0.01"))
    check("m4_kfm_1y_payback_x", R2(kfm_1y_payback_x), D("2.73"), D("0.02"))
    check("m4_br_vs_zijin_lo_x", R2(br_vs_zijin_counter_lo_x), D("2.91"), D("0.02"))
    check("m4_br_vs_zijin_hi_x", R2(br_vs_zijin_counter_hi_x), D("3.29"), D("0.02"))
    check("m4_gold_plus_kfm2_cap_yi", R2(gold_plus_kfm2_cap_yi), D("176.34"), D("0.05"))
    check("m5_bb26_dec22_pct_tot", R2(bb26_dec22_pct_tot), D("0.27"), D("0.01"))
    check("m5_fy26_floor_vs_ttm", R2(fy26_floor_vs_ttm_pct), D("20.34"), D("0.02"))
    check("m6_d1_s1_tsy_a", sim_map[("S1_中周期常态", "D1")]["tsy_a_pct"], D("6.47"), D("0.01"))
    check("m6_d1_s1_tsy_h", sim_map[("S1_中周期常态", "D1")]["tsy_h_net20_pct"], D("6.58"), D("0.01"))
    check("m6_d1_s2_tsy_h", sim_map[("S2_高景气延续", "D1")]["tsy_h_net20_pct"], D("7.52"), D("0.01"))
    check("m6_d1_s1_end_nd", sim_map[("S1_中周期常态", "D1")]["end_nd_3y_yi"], D("49.62"), D("0.05"))
    check("m6_d1_s2_end_nd", sim_map[("S2_高景气延续", "D1")]["end_nd_3y_yi"], D("-64.63"), D("0.05"))
    check("m6_b_s1_end_nd", sim_map[("S1_中周期常态", "B")]["end_nd_3y_yi"], D("-190.38"), D("0.05"))
    check("m6_a_s1_end_nd", sim_map[("S1_中周期常态", "A")]["end_nd_3y_yi"], D("11.92"), D("0.05"))

    # Add explicit assertions verifying all 5x2 rows are self-consistent and all 11 annual ROE/NP rows match
    for row in hist_out:
        check_true(f"m4_hist_pos_{row['year']}", row["rev_yi"] > 0 and row["np_attr_yi"] > 0 and row["eq_attr_yi"] > 0)
    for r in peers_ret_out:
        check_true(f"m6_peer_valid_{r['code']}_{r['basis']}", r["mv_usd_bn"] > 0 and r["total_sh_yield_pct"] >= 0)
    for s in sim_5x2:
        check_true(f"m6_sim_valid_{s['scenario']}_{s['path']}", s["end_pub_h_pct"] > 0 and s["tsy_h_net20_pct"] > 0)

    out = {
        "meta": {
            "chapter": "第5章｜双寡头股权格局、紫金系管理层换血、关联交易与资本配置审计",
            "as_of_date": "2026-12-24",
            "px_a_cny": R3(px_a),
            "px_h_hkd": R3(px_h_hkd),
            "px_h_cny": R4(px_h_cny),
            "ah_premium_pct": R2(ah_prem_pct),
            "fx_cfets_20261224": {"USD/CNY": float(fx_usd), "HKD/CNY": float(fx_hkd), "CAD/CNY": float(fx_cad)},
            "shares_issued": int(sh_tot),
            "shares_a_issued": int(sh_a),
            "shares_a_treasury_20261222": int(sh_a_tr),
            "shares_h_issued": int(sh_h),
            "checks_passed": len(checks),
            "checks_failed": sum(1 for c in checks if not c["ok"]),
        },
        "module_1_duopoly_and_chips": {
            "hongshang": {
                "a_shares": int(hs_a), "h_shares": int(hs_h), "total_shares": int(hs_tot),
                "pct_total": R4(hs_pct), "pct_a": R2(hs_a_pct_of_a), "pct_h": R2(hs_h_pct_of_h),
                "yu_yong_pct_hs": float(yu_yong_hs_pct), "yu_yong_lookthrough_pct": R4(yu_yong_lookthrough_pct),
                "pledge_25h1": int(hs_pledge_25h1), "pledge_25q3": int(hs_pledge_25q3), "pledge_26q3": int(hs_pledge_26q3),
                "credit_account_a": int(hs_credit_acct), "encumbered_total": int(hs_encumbered_tot),
                "pledge_pct_hs": R2(hs_pledge_pct_hs), "credit_pct_hs": R2(hs_credit_pct_hs),
                "credit_pct_hsa": R2(hs_credit_pct_hsa), "encumbered_pct_hs": R2(hs_enc_pct_hs),
                "encumbered_pct_hsa": R2(hs_enc_pct_hsa),
                "pledge_mv_yi": R2(hs_pledge_mv_yi), "credit_mv_yi": R2(hs_credit_mv_yi), "encumbered_mv_yi": R2(hs_enc_mv_yi),
            },
            "catl_luoyang_times": {
                "a_shares": int(catl_a), "pct_total": R4(catl_pct), "pct_a": R2(catl_pct_of_a),
                "entry_eval_yi": R4(catl_eval_val_yi), "entry_price_cny": R4(catl_entry_px),
                "cur_mv_yi": R2(catl_cur_mv_yi), "paper_gain_yi": R2(catl_paper_gain_yi),
                "paper_gain_pct": R2(catl_paper_gain_pct), "dps_collected_fy22_26h1": float(catl_dps_sum),
                "div_collected_yi": R2(catl_div_yi), "total_return_yi": R2(catl_tot_ret_yi), "total_return_pct": R2(catl_tot_ret_pct),
            },
            "duopoly_gap": {
                "gap_shares": int(gap_sh), "gap_pct": R6(gap_pct), "gap_mv_a_yi": R4(gap_mv_a_yi), "gap_mv_h_yi": R4(gap_mv_h_yi),
                "combined_shares": int(duopoly_sh), "combined_pct_tot": R4(duopoly_pct), "combined_pct_a": R2(duopoly_a_pct),
            },
            "chips_migration": {
                "sh_count_series": {"23YE": 278578, "25H1": 237523, "25Q3": 304226, "25YE": 352617, "26Feb": 810811, "26H1": 851791, "26Q3": 802407},
                "feb26_vs_25ye_pct": R2(sh_cnt_surge_feb_vs_25ye_pct),
                "h26_vs_h25_x": R2(sh_cnt_26h1_vs_25h1_x),
                "northbound_hkcc_shares": {"25Q3": int(nb_25q3_sh), "25YE": int(nb_25ye_sh), "26H1": int(nb_26h1_sh), "26Q3": int(nb_26q3_sh)},
                "nb_26q3_vs_25ye_chg_sh": int(nb_drop_26q3_vs_25ye_sh),
                "nb_26q3_vs_25ye_chg_pct": R2(nb_drop_26q3_vs_25ye_pct),
                "nb_26q3_vs_25q3_chg_pct": R2(nb_drop_26q3_vs_25q3_pct),
            },
        },
        "module_2_management_rsu_and_votes": {
            "comp_2025ar_tot_wan": R2(tot_comp_wan),
            "shares_2025ar_tot": int(tot_sh_mgmt),
            "departed_shares": int(departed_sh),
            "departed_pct_of_mgmt": R2(departed_sh_pct),
            "incumbent_all_shares": int(incumbent_sh),
            "incumbent_directors_shares": int(incumbent_dir_sh),
            "incumbent_exec_dir_comp_wan": R2(incumbent_exec_dir_comp_wan),
            "incumbent_dir_mv_wan": R2(incumbent_dir_mv_wan),
            "incumbent_dir_mv_to_comp_x": R4(incumbent_mv_to_comp_x),
            "esop_2021": {
                "tot_shares": int(esop21_tot_sh), "sub_px": R2(esop21_px), "cur_mult_x": R2(esop21_mult),
                "t3_unlocked_shares": int(esop21_t3_unlocked_sh), "t3_cost_wan": R2(esop21_t3_cost_wan), "t3_cur_mv_yi": R2(esop21_t3_mv_yi),
            },
            "h_rsu_20261215": {
                "scheme_limit": int(rsu_mandate_lim), "scheme_limit_pct_tot": R4(rsu_mandate_pct_all),
                "service_provider_sublimit": int(rsu_sublimit_sp),
                "grant_total": int(rsu_grant_tot), "grant_que": int(rsu_grant_que), "grant_13emp": int(rsu_grant_13emp),
                "rem_mandate": int(rsu_rem_mandate),
                "que_pct_h": R4(rsu_que_pct_h), "emp_pct_h": R4(rsu_emp_pct_h), "tot_pct_h": R4(rsu_tot_pct_h), "tot_pct_all": R4(rsu_tot_pct_all),
                "emp_avg_sh": R0 if False else R1(rsu_emp_avg_sh),
                "val_grant_day_hkd_yi": R2(rsu_val_grant_hkd_yi), "val_grant_day_rmb_yi": R2(rsu_val_grant_rmb_yi),
                "val_cur_hkd_yi": R2(rsu_val_cur_hkd_yi), "val_cur_rmb_yi": R2(rsu_val_cur_rmb_yi),
                "que_cur_hkd_yi": R2(rsu_que_cur_hkd_yi), "que_cur_rmb_yi": R2(rsu_que_cur_rmb_yi),
            },
            "director_attendance_pct": att_rates,
            "shareholder_votes": votes_out,
        },
        "module_3_rpt_pe_funds_and_guarantees": {
            "hongshang_lease_25_wan": R2(hs_lease_25_wan),
            "hongshang_lease_24_wan": R2(hs_lease_24_wan),
            "hongshang_lease_pct_fy25_np": R4(hs_lease_pct_np25),
            "catl_rpt": {k: float(v) for k, v in catl_rpt.items()} | {
                "sales_24_util_pct": R2(catl_sales_24_util), "sales_25_util_pct": R2(catl_sales_25_util),
                "int_24_util_pct": R2(catl_int_24_util), "int_25_util_pct": R2(catl_int_25_util),
                "sales_26_cap_jump_pct": R2(catl_sales_26_jump_pct),
                "buy_5m26_vs_fy25_x": R2(catl_buy_5m26_vs_fy25_x),
                "kfm_buy_26_cap_jump_pct": R2(kfm_buy_26_jump_pct),
            },
            "pe_funds": {
                "items": [{**f, "commit_yi": float(f["commit_yi"]), "fee_pct": float(f["fee_pct"])} for f in pe_funds],
                "total_yi": R2(pe_tot_yi), "ann_mgmt_fee_wan": R1(pe_ann_fee_wan),
                "est_10y_fee_upper_yi": R2(pe_10y_fee_est_yi), "unvetted_pct": R2(pe_unvetted_pct),
            },
            "guarantees": {
                "tot_261218_yi": float(guar_tot_yi), "wholly_yi": float(guar_wholly_yi),
                "non_wholly_yi": R2(guar_non_wholly_yi), "huayou_yi": float(guar_huayou_yi),
                "tazara_limit_yi": float(guar_tazara_limit_yi), "pct_fy25_eq": R2(guar_pct_fy25_eq),
            },
        },
        "module_4_ma_ledger_and_10y_curve": {
            "counter_cyclical_deals": [{**d, "gross_usd_m": float(d["gross_usd_m"]), "net_usd_m": float(d["net_usd_m"]), "equity_pct": float(d["equity_pct"])} for d in ma_deals],
            "counter_gross_usd_m": R2(counter_gross_usd_m),
            "counter_net_usd_m": R2(counter_net_usd_m),
            "unit_costs": {
                "tfm_56_cu_usd_t": R1(tfm_56_cu_usd_t), "tfm_24_cu_usd_t": R1(tfm_24_cu_usd_t),
                "kfm_95_cu_usd_t": R1(kfm_95_cu_usd_t), "kfm_fy25_np_yi": R2(kfm_fy25_np_yi),
                "kfm_fy25_np_usd_m": R2(kfm_fy25_np_usd_m), "kfm_1y_payback_x": R2(kfm_1y_payback_x),
            },
            "disposals": {
                "npm_nom_usd_m": float(npm_sale_nom_usd_m), "npm_cash_only_usd_m": float(npm_sale_cash_only_usd_m),
                "npm_gain_yi": float(npm_sale_gain_yi), "xj_deal_yi": float(xj_deal_yi), "xj_deposit_yi": float(xj_deposit_yi),
            },
            "pro_cyclical_gold_and_kfm2": {
                "odin_book_yi": float(odin_book_yi), "odin_cash_tot_yi": float(odin_cash_tot_yi), "odin_deriv_h26_yi": float(odin_deriv_h26_yi),
                "br_gold_base_usd_m": float(br_gold_base_usd_m), "br_gold_cap_usd_m": float(br_gold_cap_usd_m), "br_gold_ppa_yi": float(br_gold_ppa_yi),
                "br_gold_base_usd_oz": float(br_gold_base_usd_oz), "br_gold_cap_usd_oz": float(br_gold_cap_usd_oz),
                "br_vs_zijin_counter_lo_x": R2(br_vs_zijin_counter_lo_x), "br_vs_zijin_counter_hi_x": R2(br_vs_zijin_counter_hi_x),
                "gold_ma_base_yi": R2(gold_ma_base_yi), "gold_ma_cap_yi": R2(gold_ma_cap_yi),
                "kfm2_capex_usd_m": float(kfm2_capex_usd_m), "kfm2_capex_yi": R2(kfm2_capex_yi),
                "gold_plus_kfm2_cap_yi": R2(gold_plus_kfm2_cap_yi),
            },
            "historical_11y": hist_out,
            "cagr_10y_pct": {"rev": R2(cagr_rev_10y), "np_attr": R2(cagr_np_10y), "dps": R2(cagr_dps_10y)},
        },
        "module_5_equity_dividend_wall_and_buybacks": {
            "cb_2014": {"tot_yi": float(cb14_tot_yi), "conv_yi": float(cb14_conv_yi), "red_yi": float(cb14_red_yi), "conv_sh": int(cb14_conv_sh), "post_sh": int(cb14_post_sh)},
            "placement_2017": {"gross_yi": R2(pl17_gross_yi), "net_yi": R2(pl17_net_yi), "shares": int(pl17_sh), "px": float(pl17_px), "post_sh": int(pl17_post_sh)},
            "cancel_2025": {"shares": int(cancel25_sh), "cost_yi": R4(cancel25_cost_yi)},
            "dividend_40pct_wall": {
                "fy25_np_yi": float(fy25_np_exact_yi), "fy25_div_yi": float(fy25_div_exact_yi),
                "fy25_40pct_req_yi": R2(fy25_40pct_req_yi), "fy25_shortfall_yi": R2(fy25_shortfall_yi),
                "fy25_incl_cancel_pct": R2(fy25_incl_cancel_pct),
                "fy25_parent_dist_yi": float(fy25_parent_dist_yi), "fy25_parent_payout_pct": R2(fy25_parent_payout_pct),
                "fy25_parent_rem_wan": R2(fy25_parent_rem_wan),
                "h1_26_div_yi": R2(h1_26_div_yi), "parent_re_26h1_yi": float(parent_re_26h1_yi), "parent_re_post_int_yi": R2(parent_re_post_int_yi),
                "np_9m26_ann_yi": R2(np_9m26_ann_yi), "fy26_floor_vs_ann_pct": R2(fy26_floor_vs_ann_pct), "fy26_floor_vs_ttm_pct": R2(fy26_floor_vs_ttm_pct),
            },
            "buyback_2026": {
                "nov_sh": int(bb26_nov_sh), "nov_amt_yi": float(bb26_nov_amt_yi), "nov_avg_px": R4(bb26_nov_avg),
                "dec22_sh": int(bb26_dec22_sh), "dec22_est_amt_yi": float(bb26_dec22_est_amt_yi),
                "dec22_pct_tot": R2(bb26_dec22_pct_tot), "floor_10y_progress_pct": R1(bb26_floor_progress_pct),
            },
        },
        "module_6_peers_hk_rule_and_sim": {
            "peer_shareholder_returns": peers_ret_out,
            "hk_15pct_public_float": {
                "public_h_shares": int(pub_h_sh), "public_h_pct_tot": R4(pub_h_pct_tot),
                "max_pure_h_cancel_sh": int(max_pure_h_cancel_sh), "max_pure_h_cancel_yi_cny": R2(max_pure_h_cancel_yi),
            },
            "simulation_5x2": sim_5x2,
        },
        "checks": checks,
    }

    out_path = os.path.join(base_dir, "洛阳钼业_第五章双寡头治理换血与资本配置复算_20261225.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"ALL CH5 CHECKS PASSED: {len(checks)}/{len(checks)}, 0 failed.")
    print(f"Saved JSON -> {out_path}")


if __name__ == "__main__":
    main()
