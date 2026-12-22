#!/usr/bin/env python3
"""
国泰航空（00293.HK）第三章复算脚本
资产负债表排雷（HK$1,500亿+ 换代 Capex 洪峰 + 商誉/或有税诉）、True FCF 与派息边界审计
全部核心计算采用 28 位 Decimal，禁止浮点误差；所有输出落盘 JSON。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
OUT_PATH = Path(__file__).with_name("国泰航空_第三章资产负债表与TrueFCF复算_20261222.json")

checks = []


def q2(x: Decimal) -> str:
    return str(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def q4(x: Decimal) -> str:
    return str(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def assert_close(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("1")):
    diff = abs(actual - expected)
    ok = diff <= tol
    checks.append({
        "name": name,
        "actual": str(actual.quantize(D("0.0001"), rounding=ROUND_HALF_UP)),
        "expected": str(expected.quantize(D("0.0001"), rounding=ROUND_HALF_UP)),
        "diff": str(diff.quantize(D("0.0001"), rounding=ROUND_HALF_UP)),
        "tol": str(tol),
        "pass": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}")


def assert_true(name: str, cond: bool, detail: str = ""):
    checks.append({"name": name, "pass": bool(cond), "detail": detail})
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")


def main():
    # =========================================================================
    # 0. 统一冻结截面锚（2026-12-21 收盘 + SAFE 官方中间价）
    # =========================================================================
    fx_hkd_cny = D("0.85630")
    fx_usd_cny = D("6.7083")
    fx_eur_cny = D("7.1627")
    fx_usd_hkd_safe = fx_usd_cny / fx_hkd_cny   # 7.834053...
    fx_eur_hkd_safe = fx_eur_cny / fx_hkd_cny   # 8.364708...
    fx_usd_hkd_report = D("7.80")               # 财报附注便利折算固定锚

    shares_total = D("6081128038")
    price_cx = D("14.590")
    mcap_cx_hkdm = (shares_total * price_cx) / D("1000000")
    assert_close("0.1 市值闭合 (HK$M)", mcap_cx_hkdm, D("88723.66"), D("0.1"))

    price_ac_h = D("3.600")
    price_ac_a_cny = D("6.290")
    shares_ac_exact = D("2633725455")   # 立项精确口径（26IR 披露取整 2,634M）
    shares_ac_rounded = D("2634000000")

    price_acc_a_cny = D("3.720")
    shares_acc_total = D("12208881225")
    shares_acc_2101 = D("2565294118")

    equity_26h1_hkdm = D("58018")
    equity_25ye_hkdm = D("60110")
    equity_24ye_hkdm = D("52500")
    equity_23ye_hkdm = D("60026")
    liquid_26h1_hkdm = D("16228")
    liquid_25ye_hkdm = D("12289")
    liquid_24ye_hkdm = D("10534")
    liquid_23ye_hkdm = D("15530")
    annual_div_cur_hkdm = (shares_total * D("0.90")) / D("1000000")  # TTM HK$0.90
    assert_close("0.2 TTM DPS HK$0.90 年化派息总额 (HK$M)", annual_div_cur_hkdm, D("5473.02"), D("0.1"))

    # =========================================================================
    # 模块 A｜FY22–26H1 / TTM 现金流闭环与精确租赁本金拆解
    # =========================================================================
    cf = {
        "FY22": {
            "ocf": D("17836"),        # 23AR (核验摘录)
            "capex_cf": D("3729"),    # 23AR (核验摘录)
            "new_fin_total": None,
            "repay_combined": None,
            "lease_principal_net_cf": D("5818"),   # 23AR Note 23 within financing CF
            "lease_principal_gross": None,
            "lease_new_fin_cf": None,
            "lease_op_cf": D("585"),
            "lease_inv_cf": D("9"),
            "lease_total_cf": D("6412"),
            "ord_div_paid": D("0"),
            "pref_div_paid": D("0"),
            "ord_div_declared": D("0"),
        },
        "FY23": {
            "ocf": D("26408"),        # 24AR_ANN p.21
            "capex_cf": D("6801"),
            "new_fin_total": D("4654"),
            "repay_combined": D("16386"),
            "lease_principal_net_cf": D("5387"),   # 23AR Note 23 within financing CF
            "lease_principal_gross": None,
            "lease_new_fin_cf": None,
            "lease_op_cf": D("525"),
            "lease_inv_cf": D("658"),
            "lease_total_cf": D("6570"),
            "ord_div_paid": D("0"),
            "pref_div_paid": D("1969"),
            "ord_div_declared": D("2768"),
        },
        "FY24": {
            "ocf": D("23541"),        # 25AR p.86
            "capex_cf": D("9207"),
            "new_fin_total": D("13112"),
            "new_fin_loans": D("12280"),
            "new_fin_leases": D("832"),
            "repay_combined": D("11812"),
            "repay_loans": D("6880"),
            "repay_leases_gross": D("4932"),
            "lease_principal_net_cf": D("4100"),   # 25AR Note 23 = 4932 - 832
            "lease_op_cf": D("459"),
            "lease_inv_cf": D("385"),
            "lease_total_cf": D("4944"),
            "noncash_new_leases": D("1196"),
            "noncash_lease_mods": D("2070"),
            "noncash_lease_terms": D("-4"),
            "ord_div_paid": D("4056"),
            "pref_div_paid": D("471"),
            "ord_div_declared": D("4443"),
        },
        "FY25": {
            "ocf": D("25381"),        # 25AR p.86
            "capex_cf": D("9830"),
            "new_fin_total": D("8722"),
            "new_fin_loans": D("8555"),
            "new_fin_leases": D("167"),
            "repay_combined": D("19683"),
            "repay_loans": D("15563"),
            "repay_leases_gross": D("4120"),
            "lease_principal_net_cf": D("3953"),   # 25AR Note 23 = 4120 - 167
            "lease_op_cf": D("473"),
            "lease_inv_cf": D("0"),
            "lease_total_cf": D("4426"),
            "noncash_new_leases": D("1434"),
            "noncash_lease_mods": D("1801"),
            "noncash_lease_terms": D("-668"),
            "ord_div_paid": D("4491"),
            "pref_div_paid": D("0"),
            "ord_div_declared": D("5228"),
        },
        "25H1": {
            "ocf": D("11153"),        # 26IR p.30
            "capex_cf": D("4094"),
            "new_fin_total": D("6572"),
            "repay_combined": D("12547"),
            "ord_div_paid": D("3155"),
        },
        "26H1": {
            "ocf": D("13673"),        # 26IR p.30
            "capex_cf": D("3707"),
            "new_fin_total": D("11305"),
            "repay_combined": D("7809"),
            "ord_div_paid": D("3892"),
            "buyback_cf": D("6987"),
            "ord_div_declared": D("1581"),
        },
    }

    # 校验 23AR Note 23 总和
    assert_close("A.1 FY22 Note 23 租赁现金流出总和", D("585")+D("9")+D("5818"), D("6412"), D("0"))
    assert_close("A.2 FY23 Note 23 租赁现金流出总和", D("525")+D("658")+D("5387"), D("6570"), D("0"))
    # 校验 25AR Note 11(c) 与 Note 23 精确闭合
    assert_close("A.3 FY24 Note 11(c) 新增融资拆解", D("12280")+D("832"), D("13112"), D("0"))
    assert_close("A.4 FY24 Note 11(c) 偿还拆解", D("6880")+D("4932"), D("11812"), D("0"))
    assert_close("A.5 FY24 Note 23 净租赁融资 = 毛偿还 - 新增", D("4932")-D("832"), D("4100"), D("0"))
    assert_close("A.6 FY24 Note 23 总租赁现金流出", D("459")+D("385")+D("4100"), D("4944"), D("0"))
    assert_close("A.7 FY25 Note 11(c) 新增融资拆解", D("8555")+D("167"), D("8722"), D("0"))
    assert_close("A.8 FY25 Note 11(c) 偿还拆解", D("15563")+D("4120"), D("19683"), D("0"))
    assert_close("A.9 FY25 Note 23 净租赁融资 = 毛偿还 - 新增", D("4120")-D("167"), D("3953"), D("0"))
    assert_close("A.10 FY25 Note 23 总租赁现金流出", D("473")+D("0")+D("3953"), D("4426"), D("0"))

    # Note 11(c) 期末租赁负债余额滚算闭合
    lease_24ye_roll = D("28999") + D("832") - D("4932") - D("395") + D("1196") + D("2070") - D("4") + D("112")
    assert_close("A.11 FY24 Note 11(c) 租赁负债滚算", lease_24ye_roll, D("27878"), D("0"))
    lease_25ye_roll = D("27878") + D("167") - D("4120") + D("61") + D("1434") + D("1801") - D("668") + D("123")
    assert_close("A.12 FY25 Note 11(c) 租赁负债滚算", lease_25ye_roll, D("26676"), D("0"))
    # Note 11(c) 贷款滚算（不含透支 478M）
    loan_25ye_roll = D("40597") + D("8555") - D("15563") + D("66") - D("2115") + D("407")
    assert_close("A.13 FY25 Note 11(c) 贷款滚算（不含透支）", loan_25ye_roll, D("31947"), D("0"))
    assert_close("A.14 FY25 贷款余额 + 透支 = BS 借款", D("31947")+D("478"), D("32425"), D("0"))

    # 26H1 租赁负债滚算反推净租赁本金偿还
    lease_25ye = D("26676")
    lease_26h1 = D("20890") + D("4314")   # 26IR Note 12
    assert_close("A.15 26H1 租赁负债总额", lease_26h1, D("25204"), D("0"))
    lease_26h1_drop = lease_25ye - lease_26h1  # 1472
    # 26IR Note 9 ROU 变动：新增 2+0+33=35；其他调整 181+0+266=447；处置净值 (480-350)+(1-1)+(40-24)=146
    rou_add_26h1 = D("2") + D("0") + D("33")
    rou_adj_26h1 = D("181") + D("0") + D("266")
    rou_disp_nbv_26h1 = (D("480") - D("350")) + (D("1") - D("1")) + (D("40") - D("24"))
    assert_close("A.16 26H1 ROU 新增", rou_add_26h1, D("35"), D("0"))
    assert_close("A.17 26H1 ROU 调整", rou_adj_26h1, D("447"), D("0"))
    assert_close("A.18 26H1 ROU 处置净值", rou_disp_nbv_26h1, D("146"), D("0"))
    implied_26h1_net_lease_repay = lease_26h1_drop + rou_add_26h1 + rou_adj_26h1 - rou_disp_nbv_26h1
    assert_close("A.19 26H1 倒算净租约本金偿还", implied_26h1_net_lease_repay, D("1808"), D("0"))

    # TTM (26H1)
    ttm_ocf = cf["FY25"]["ocf"] - cf["25H1"]["ocf"] + cf["26H1"]["ocf"]
    ttm_capex = cf["FY25"]["capex_cf"] - cf["25H1"]["capex_cf"] + cf["26H1"]["capex_cf"]
    ttm_simp_fcf = ttm_ocf - ttm_capex
    ttm_ord_div_paid = cf["FY25"]["ord_div_paid"] - cf["25H1"]["ord_div_paid"] + cf["26H1"]["ord_div_paid"]
    assert_close("A.20 TTM OCF", ttm_ocf, D("27901"), D("0"))
    assert_close("A.21 TTM Capex CF", ttm_capex, D("9443"), D("0"))
    assert_close("A.22 TTM 简化 FCF", ttm_simp_fcf, D("18458"), D("0"))
    assert_close("A.23 TTM 实付普通股息", ttm_ord_div_paid, D("5228"), D("0"))

    # 精确 True FCF（双口径：净租赁融资口径 vs 毛租赁偿还口径 vs 代理口径）
    ttm_lease_est_net_mid = (cf["FY25"]["lease_principal_net_cf"] / D("2")) + implied_26h1_net_lease_repay  # 1976.5 + 1808 = 3784.5
    ttm_lease_proxy_setup = D("4300")
    fy24_noncash_cap = cf["FY24"]["noncash_new_leases"] + cf["FY24"]["noncash_lease_mods"]
    fy25_noncash_cap = cf["FY25"]["noncash_new_leases"] + cf["FY25"]["noncash_lease_mods"]
    assert_close("A.24 FY24 全口径机队投入 (含新增租约+展期)", cf["FY24"]["capex_cf"] + fy24_noncash_cap, D("12473"), D("0"))
    assert_close("A.25 FY25 全口径机队投入 (含新增租约+展期)", cf["FY25"]["capex_cf"] + fy25_noncash_cap, D("13065"), D("0"))

    true_fcf_summary = {
        "FY22_net_lease": q2(cf["FY22"]["ocf"] - cf["FY22"]["capex_cf"] - cf["FY22"]["lease_principal_net_cf"]),
        "FY23_net_lease": q2(cf["FY23"]["ocf"] - cf["FY23"]["capex_cf"] - cf["FY23"]["lease_principal_net_cf"]),
        "FY24_net_lease": q2(cf["FY24"]["ocf"] - cf["FY24"]["capex_cf"] - cf["FY24"]["lease_principal_net_cf"]),
        "FY24_gross_lease": q2(cf["FY24"]["ocf"] - cf["FY24"]["capex_cf"] - cf["FY24"]["repay_leases_gross"]),
        "FY25_net_lease": q2(cf["FY25"]["ocf"] - cf["FY25"]["capex_cf"] - cf["FY25"]["lease_principal_net_cf"]),
        "FY25_gross_lease": q2(cf["FY25"]["ocf"] - cf["FY25"]["capex_cf"] - cf["FY25"]["repay_leases_gross"]),
        "TTM_est_net_lease_3785": q2(ttm_simp_fcf - ttm_lease_est_net_mid),
        "TTM_proxy_4300_setup": q2(ttm_simp_fcf - ttm_lease_proxy_setup),
    }
    assert_close("A.26 FY24 True FCF (净租赁)", D(true_fcf_summary["FY24_net_lease"]), D("10234"), D("0"))
    assert_close("A.27 FY25 True FCF (净租赁)", D(true_fcf_summary["FY25_net_lease"]), D("11598"), D("0"))
    assert_close("A.28 TTM True FCF (立项 43 亿代理)", D(true_fcf_summary["TTM_proxy_4300_setup"]), D("14158"), D("0"))

    # 股息覆盖倍数（True FCF / 股息）
    div_cover = {
        "FY24_vs_paid_total": q2(D("10234") / (cf["FY24"]["ord_div_paid"] + cf["FY24"]["pref_div_paid"])),
        "FY24_vs_declared_ord": q2(D("10234") / cf["FY24"]["ord_div_declared"]),
        "FY25_vs_paid_ord": q2(D("11598") / cf["FY25"]["ord_div_paid"]),
        "FY25_vs_declared_ord": q2(D("11598") / cf["FY25"]["ord_div_declared"]),
        "TTM_est_vs_paid": q2((ttm_simp_fcf - ttm_lease_est_net_mid) / ttm_ord_div_paid),
        "TTM_est_vs_cur_annual_5473": q2((ttm_simp_fcf - ttm_lease_est_net_mid) / annual_div_cur_hkdm),
        "TTM_setup4300_vs_cur_annual_5473": q2((ttm_simp_fcf - ttm_lease_proxy_setup) / annual_div_cur_hkdm),
    }
    assert_close("A.29 FY25 True FCF / 宣派息倍数", D(div_cover["FY25_vs_declared_ord"]), D("2.22"), D("0.01"))
    assert_close("A.30 TTM True FCF (37.85 亿净租约) 收益率 (%)", (ttm_simp_fcf - ttm_lease_est_net_mid) / mcap_cx_hkdm * D("100"), D("16.54"), D("0.05"))
    assert_close("A.31 TTM True FCF (43.00 亿代理) 收益率 (%)", (ttm_simp_fcf - ttm_lease_proxy_setup) / mcap_cx_hkdm * D("100"), D("15.96"), D("0.05"))

    # =========================================================================
    # 模块 B｜HK$143.4B → 150B+ 资本承诺折价还原与 2026H2–2032E Capex 洪峰模型
    # =========================================================================
    # 26IR p.3 确定订单（105 架） + 2026-11-11 新行权 11 架 A330-900 = 116 架
    orders_26h1 = {
        "Co_A321neo": {"2026H2": 3, "2027": 2, "2028+": 3, "total": 8},
        "Co_A330_900": {"2026H2": 0, "2027": 0, "2028+": 30, "total": 30},
        "Co_B777_9": {"2026H2": 0, "2027": 6, "2028+": 29, "total": 35},
        "Co_A350F": {"2026H2": 0, "2027": 0, "2028+": 8, "total": 8},
        "HKE_A320neo": {"2026H2": 2, "2027": 2, "2028+": 4, "total": 8},
        "HKE_A321neo": {"2026H2": 3, "2027": 11, "2028+": 2, "total": 16},
    }
    assert_close("B.1 26H1 确定订单总数", D(sum(v["total"] for v in orders_26h1.values())), D("105"), D("0"))
    assert_close("B.2 26H2 计划交付", D(sum(v["2026H2"] for v in orders_26h1.values())), D("8"), D("0"))
    assert_close("B.3 2027 计划交付", D(sum(v["2027"] for v in orders_26h1.values())), D("21"), D("0"))
    assert_close("B.4 2028+ 计划交付", D(sum(v["2028+"] for v in orders_26h1.values())), D("76"), D("0"))
    assert_close("B.5 叠加 26-11 新购 11 A330-900 后确定订单", D("105") + D("11"), D("116"), D("0"))
    assert_close("B.6 购买权递减闭合 (89→87→76)", D("89") - D("2") - D("11"), D("76"), D("0"))
    # B777-9 半年滑坡校验
    assert_close("B.7 B777-9 2027 计划交付 6 个月内推迟架数", D("9") - D("6"), D("3"), D("0"))

    # OEM 隐含折扣率反推（明确标为条件测算）
    list_unit_b777_9 = D("63200") / D("14")          # 2025-08-06 公告：14 架 HK$63.2B (US$8.1B)
    list_unit_a330_900 = D("39889") / D("11")        # 2026-11-11 公告：11 架 HK$39.889B (US$5.114B)
    list_unit_a350f_est = D("350") * fx_usd_hkd_report      # 行业目录价参考 US$350M
    list_unit_a321neo_est = D("130") * fx_usd_hkd_report    # 行业目录价参考 US$130M
    list_unit_a320neo_est = D("111") * fx_usd_hkd_report    # 行业目录价参考 US$111M

    est_list_105_hkdm = (
        D("35") * list_unit_b777_9
        + D("30") * list_unit_a330_900
        + D("8") * list_unit_a350f_est
        + D("24") * list_unit_a321neo_est
        + D("8") * list_unit_a320neo_est
    )
    commit_contracted_ac_26h1 = D("129601")   # 26IR Note 20(a)
    commit_uncontracted_ac_26h1 = D("12147")
    commit_others_26h1 = D("717") + D("916")
    commit_total_26h1 = commit_contracted_ac_26h1 + commit_uncontracted_ac_26h1 + commit_others_26h1
    assert_close("B.8 26H1 表外资本承诺总额闭合", commit_total_26h1, D("143381"), D("0"))

    pdp_paid_25ye = D("6266")   # 25AR Note 7(b)
    gross_contract_floor_105 = commit_contracted_ac_26h1 + pdp_paid_25ye
    implied_discount_pct = (D("1") - gross_contract_floor_105 / est_list_105_hkdm) * D("100")
    assert_true("B.9 反推 OEM 综合折扣率落在 55%–60% 区间", D("55") <= implied_discount_pct <= D("60"),
                f"implied_discount_pct={q2(implied_discount_pct)}%")

    # 新增 11 架 A330-900 实际净增量资本承诺（按 40%–45% 成交价比例）
    a330_11_list = D("39889")
    a330_11_net_low = a330_11_list * D("0.40")
    a330_11_net_mid = a330_11_list * D("0.425")
    a330_11_net_high = a330_11_list * D("0.45")
    total_forward_programme_mid = commit_total_26h1 + a330_11_net_mid
    assert_close("B.10 叠加 11 A330neo 净额后前瞻总承诺 (中值 HK$M)", total_forward_programme_mid, D("160333.83"), D("5"))

    # 2026H2–2032E 分年度现金 Capex 三情景（亿港元，均显式含非飞机开支 22–25 亿/年）
    # 校准校验：2026H2–2035 累计飞机净现金支出 ≈ 129.6B (contracted) + 12.1B (auth uncontracted) + 17.0B (11 A330neo) = ~158.7B
    years = ["2026H2", "2027E", "2028E", "2029E", "2030E", "2031E", "2032E"]
    capex_s1_ontime = {   # 按期洪峰（B777-9 2027首交6架，0% SLB）
        "2026H2": D("62"), "2027E": D("188"), "2028E": D("215"),
        "2029E": D("224"), "2030E": D("210"), "2031E": D("192"), "2032E": D("175"),
    }
    capex_s2_base = {     # 基准温和递延（B777-9 2028首交，交付拉平至2034-35，0% SLB）
        "2026H2": D("58"), "2027E": D("136"), "2028E": D("168"),
        "2029E": D("184"), "2030E": D("178"), "2031E": D("172"), "2032E": D("162"),
    }
    capex_s3_slb = {      # 深度递延 + 25% 飞机售后回租（SLB）缓释现金流
        "2026H2": D("52"), "2027E": D("118"), "2028E": D("134"),
        "2029E": D("148"), "2030E": D("145"), "2031E": D("138"), "2032E": D("132"),
    }
    # 同步量化 S3 中因 SLB 转移到表内租赁负债的新增非现金租约额（按 2027–2032E 飞机 Capex 约占总 Capex 85% 折算：S2 - S3 ≈ 新增 SLB 负担）
    s3_cumulative_slb_debt_added = sum(capex_s2_base[y] - capex_s3_slb[y] for y in years)  # 粗略转移额度（含部分递延差额）
    slb_25pct_equiv = (sum(capex_s2_base[y] for y in years[1:]) - D("6") * D("23")) * D("0.25")  # 扣每年非飞机约23亿后25% SLB
    assert_true("B.11 S1 6.5年累计 Capex 不超过前瞻总承诺(含新非机)", sum(capex_s1_ontime.values()) < D("1350"),
                f"S1_sum={sum(capex_s1_ontime.values())}")
    assert_true("B.12 S2 6.5年累计 Capex 低于 S1 且高于 S3", sum(capex_s3_slb.values()) < sum(capex_s2_base.values()) < sum(capex_s1_ontime.values()))
    assert_close("B.13 2027-2032E S2 若用 25% SLB 对应新增租约负债 (亿港元)", slb_25pct_equiv, D("215.50"), D("1.0"))

    # =========================================================================
    # 模块 C｜债务到期墙、流动性安全垫、利率/币种结构与资产质押穿透
    # =========================================================================
    mat_25ye = {
        "loans_undisc": {"lt1y": D("11416"), "1to2y": D("7600"), "2to5y": D("15264"), "gt5y": D("5063"), "total": D("39343")},
        "leases_undisc": {"lt1y": D("4698"), "1to2y": D("5375"), "2to5y": D("11046"), "gt5y": D("10261"), "total": D("31380")},
        "other_lt_pay": {"lt1y": D("0"), "1to2y": D("0"), "2to5y": D("1648"), "gt5y": D("1654"), "total": D("3302")},
        "trade_pay": {"lt1y": D("20801"), "1to2y": D("0"), "2to5y": D("0"), "gt5y": D("0"), "total": D("20801")},
        "deriv_net": {"lt1y": D("1320"), "1to2y": D("329"), "2to5y": D("0"), "gt5y": D("0"), "total": D("1649")},
    }
    for k, v in mat_25ye.items():
        assert_close(f"C.mat.{k} 横向闭合", v["lt1y"] + v["1to2y"] + v["2to5y"] + v["gt5y"], v["total"], D("0"))
    mat_total_all = sum(v["total"] for v in mat_25ye.values())
    assert_close("C.1 25YE 未贴现金融负债总额闭合", mat_total_all, D("96475"), D("0"))
    mat_debt_lease_total = mat_25ye["loans_undisc"]["total"] + mat_25ye["leases_undisc"]["total"]
    assert_close("C.2 25YE 未贴现借款+租赁总额", mat_debt_lease_total, D("70723"), D("0"))
    mat_debt_lease_lt1y = mat_25ye["loans_undisc"]["lt1y"] + mat_25ye["leases_undisc"]["lt1y"]
    assert_close("C.3 25YE 1年内借款+租赁未贴现本息", mat_debt_lease_lt1y, D("16114"), D("0"))

    # 25YE 本金到期墙（Note 11(a)/(b) PV）
    prin_25ye_bank = D("4118") + D("4822") + D("9273") + D("2486")
    prin_25ye_other = D("5580") + D("1825") + D("2003") + D("1840")
    assert_close("C.4 25YE 银行借款本金合计", prin_25ye_bank, D("20699"), D("0"))
    assert_close("C.5 25YE 其他借款本金合计", prin_25ye_other, D("11248"), D("0"))
    assert_close("C.6 25YE 借款+透支 = Note 11 总额", prin_25ye_bank + prin_25ye_other + D("478"), D("32425"), D("0"))

    # 26H1 借款结构与流动性恶化指标
    borrow_26h1_loans = D("38291")
    borrow_26h1_leases = D("25204")
    borrow_26h1_leases_wo_transfer = D("9770")
    borrow_26h1_leases_w_transfer = D("15434")
    borrow_26h1_slb_in_other = D("3434")
    assert_close("C.7 26H1 总借款", borrow_26h1_loans + borrow_26h1_leases, D("63495"), D("0"))
    assert_close("C.8 26H1 租赁拆分闭合", borrow_26h1_leases_wo_transfer + borrow_26h1_leases_w_transfer, D("25204"), D("0"))
    adj_borrow_26h1 = D("63495") - borrow_26h1_leases_wo_transfer
    assert_close("C.9 26H1 契约口径总借款", adj_borrow_26h1, D("53725"), D("0"))
    net_borrow_26h1 = D("63495") - liquid_26h1_hkdm
    adj_net_borrow_26h1 = adj_borrow_26h1 - liquid_26h1_hkdm
    assert_close("C.10 26H1 全口径净借款", net_borrow_26h1, D("47267"), D("0"))
    assert_close("C.11 26H1 契约口径净借款", adj_net_borrow_26h1, D("37497"), D("0"))
    assert_close("C.12 26H1 全口径 Net Debt/Equity", net_borrow_26h1 / equity_26h1_hkdm, D("0.8147"), D("0.001"))
    assert_close("C.13 26H1 契约口径 Net Debt/Equity", adj_net_borrow_26h1 / equity_26h1_hkdm, D("0.6463"), D("0.001"))

    # 短期化与流动性覆盖率
    cur_debt_25ye = D("13908")
    cur_debt_26h1 = D("17535")
    undrawn_25ye = D("13149")
    undrawn_26h1 = D("7989")
    avail_liq_25ye_restated = D("12289") - D("3") - D("478") + D("13149")
    avail_liq_26h1 = D("16228") - D("3") - D("639") + D("7989")
    assert_close("C.14 25YE 可用无限制流动资金 (重述口径)", avail_liq_25ye_restated, D("24957"), D("0"))
    assert_close("C.15 26H1 可用无限制流动资金", avail_liq_26h1, D("23575"), D("0"))
    assert_close("C.16 未动用授信半年降幅 (%)", (undrawn_26h1 - undrawn_25ye) / undrawn_25ye * D("100"), D("-39.24"), D("0.05"))
    assert_close("C.17 一年内到期借款+租赁半年增幅 (%)", (cur_debt_26h1 - cur_debt_25ye) / cur_debt_25ye * D("100"), D("26.08"), D("0.05"))
    cov_25ye = avail_liq_25ye_restated / cur_debt_25ye
    cov_26h1 = avail_liq_26h1 / cur_debt_26h1
    assert_close("C.18 可用流动资金 / 1年内到期债务 (25YE)", cov_25ye, D("1.79"), D("0.01"))
    assert_close("C.19 可用流动资金 / 1年内到期债务 (26H1)", cov_26h1, D("1.34"), D("0.01"))

    # 资产质押率与无抵押自有飞机弹药库
    owned_ac_nbv_25ye = D("82083")   # 26IR Note 9 comp
    owned_ac_nbv_26h1 = D("81335")
    pledged_ac_25ye = D("39205")     # 25AR Note 11(a) p.102
    pledged_lb_25ye = D("1973")
    owned_lb_nbv_25ye = D("5461")
    unencumbered_ac_25ye = owned_ac_nbv_25ye - pledged_ac_25ye
    assert_close("C.20 25YE 自有飞机质押率 (%)", pledged_ac_25ye / owned_ac_nbv_25ye * D("100"), D("47.76"), D("0.05"))
    assert_close("C.21 25YE 无抵押自有飞机净值 (HK$M)", unencumbered_ac_25ye, D("42878"), D("0"))
    assert_close("C.22 25YE 土地及楼宇质押率 (%)", pledged_lb_25ye / owned_lb_nbv_25ye * D("100"), D("36.13"), D("0.05"))

    # 综合融资成本 & 投资管理人债券池收益率
    avg_debt_fy25 = (D("59101") + D("68475")) / D("2")
    avg_debt_26h1 = (D("63495") + D("59101")) / D("2")
    gross_int_fy25 = D("3169")       # 25AR Note 4
    gross_int_fy24 = D("3897")
    gross_int_26h1 = D("1416")       # 26IR Note 6
    cost_of_debt_fy25 = gross_int_fy25 / avg_debt_fy25 * D("100")
    cost_of_debt_26h1_ann = (gross_int_26h1 * D("2")) / avg_debt_26h1 * D("100")
    assert_close("C.23 FY25 综合毛借款成本 (%)", cost_of_debt_fy25, D("4.97"), D("0.01"))
    assert_close("C.24 26H1 年化综合毛借款成本 (%)", cost_of_debt_26h1_ann, D("4.62"), D("0.01"))
    bond_2604_coupon = D("3.78")     # 2026-04 HK$2.88B 3-yr HKD Bond (40189)
    assert_close("C.25 港元债票息较 26H1 综合成本利差 (bps)", (cost_of_debt_26h1_ann - bond_2604_coupon) * D("100"), D("84"), D("2"))

    # 贷款 vs 租赁分项利率
    avg_loans_fy25 = (D("32425") + D("40597")) / D("2")
    avg_leases_fy25 = (D("26676") + D("27878")) / D("2")
    loans_cost_fy25 = (D("858") + D("317") + D("406") + D("283")) / avg_loans_fy25 * D("100")
    leases_cost_fy25 = D("1305") / avg_leases_fy25 * D("100")
    assert_close("C.26 FY25 银行及其他借款隐含利率 (%)", loans_cost_fy25, D("5.11"), D("0.02"))
    assert_close("C.27 FY25 租赁负债隐含利率 (%)", leases_cost_fy25, D("4.78"), D("0.02"))

    # 外部投资管理人债券池收益率
    inv_mgr_24ye = D("3257") + D("384") + D("3")
    inv_mgr_25ye = D("3803") + D("15") + D("3")
    inv_mgr_26h1 = D("3912") + D("3")
    inv_mgr_yield_fy25 = D("176") / ((inv_mgr_24ye + inv_mgr_25ye) / D("2")) * D("100")
    inv_mgr_yield_26h1_ann = (D("67") * D("2")) / ((inv_mgr_25ye + inv_mgr_26h1) / D("2")) * D("100")
    assert_close("C.28 外部债池 FY25 收益率 (%)", inv_mgr_yield_fy25, D("4.72"), D("0.02"))
    assert_close("C.29 外部债池 26H1 年化收益率 (%)", inv_mgr_yield_26h1_ann, D("3.46"), D("0.02"))
    assert_close("C.30 26H1 外部债池占流动资金比例 (%)", D("3912") / liquid_26h1_hkdm * D("100"), D("24.11"), D("0.05"))

    # 25AR p.37 矢量图解码（币种 & 固浮息 5 年序列）
    scale_curr = D("40000") / (D("255.32") - D("127.78"))
    curr_hkd = D("51.8") * scale_curr
    curr_jpy = D("6.9") * scale_curr
    curr_usd = D("94.7") * scale_curr
    curr_sum = curr_hkd + curr_jpy + curr_usd
    assert_close("C.31 矢量图 25YE USD 债占比 (%)", curr_usd / curr_sum * D("100"), D("61.73"), D("0.1"))
    assert_close("C.32 矢量图 25YE HKD 债占比 (%)", curr_hkd / curr_sum * D("100"), D("33.77"), D("0.1"))
    assert_close("C.33 矢量图 25YE JPY 债占比 (%)", curr_jpy / curr_sum * D("100"), D("4.50"), D("0.1"))

    # 未来高杠杆情境下浮息压力测算（按 54% 浮息、香港利得税 16.5%）
    floating_share_26h1 = D("0.54")
    rate_stress = {}
    for nd_b in [D("47.27"), D("65"), D("75"), D("85")]:
        gross_approx = nd_b + D("16.23")  # 维持 ~162 亿现金垫
        flt_debt = gross_approx * floating_share_26h1
        hit_100bps_pt = flt_debt * D("0.01") * (D("1") - D("0.165"))
        hit_200bps_pt = flt_debt * D("0.02") * (D("1") - D("0.165"))
        rate_stress[str(nd_b)] = {
            "gross_debt_hkdb": q2(gross_approx),
            "floating_debt_hkdb": q2(flt_debt),
            "hit_100bps_after_tax_hkdb": q2(hit_100bps_pt),
            "hit_200bps_after_tax_hkdb": q2(hit_200bps_pt),
        }

    # =========================================================================
    # 模块 D｜五大资产负债表隐雷量化排雷
    # =========================================================================
    # 雷 1：HK Express 商誉 3,616M（对比 25AR Note 8：10Y DCF，10.8% 税前折现率，3.0% 永续增速）
    hke_goodwill = D("3616")
    co_goodwill = D("7884")
    hke_matrix = {}
    for r in [D("0.108"), D("0.117"), D("0.125")]:
        row = {}
        for g in [D("0.020"), D("0.030")]:
            # Gordon growth 简化稳态税前 EBIT 门槛（仅支撑商誉 3,616M 本身 / 支撑假设 CGU 账面 5,500M）
            ebit_for_gw_only = hke_goodwill * (r - g)
            ebit_for_cgu_5500 = D("5500") * (r - g)
            row[f"g_{q2(g*100)}pct"] = {
                "ebit_gw_only_hkdm": q2(ebit_for_gw_only),
                "ebit_cgu_5500_hkdm": q2(ebit_for_cgu_5500),
            }
        hke_matrix[f"r_{q2(r*100)}pct"] = row
    assert_close("D.1 HKE 10.8%/3.0% 仅撑商誉所需税前 EBIT (HK$M)", D(hke_matrix["r_10.80pct"]["g_3.00pct"]["ebit_gw_only_hkdm"]), D("282.05"), D("0.1"))
    assert_close("D.2 本部 8.2%/3.0% 仅撑商誉所需税前 EBIT (HK$M)", co_goodwill * (D("0.082") - D("0.030")), D("409.97"), D("0.1"))
    assert_close("D.3 HKE 商誉占 26H1 归母净资产比例 (%)", hke_goodwill / equity_26h1_hkdm * D("100"), D("6.23"), D("0.02"))
    assert_close("D.4 全部商誉 11,615M 占归母净资产比例 (%)", D("11615") / equity_26h1_hkdm * D("100"), D("20.02"), D("0.02"))

    # 雷 2：中国国航 & 国货航联营账面 vs 盯市
    ac_book_25ye = D("10290")
    ac_mv_25ye = D("18620")
    ac_book_26h1 = D("12043")
    ac_gw_26h1 = D("2398")          # 26IR Note 11
    ac_mv_26h1_30jun = D("11167")   # 26IR p.17
    ac_mv_261221_exact = (shares_ac_exact * price_ac_h) / D("1000000")
    ac_mv_261221_round = (shares_ac_rounded * price_ac_h) / D("1000000")
    ac_mv_a_equiv_hkdm = (shares_ac_exact * price_ac_a_cny / fx_hkd_cny) / D("1000000")

    acc_book_26h1 = D("6462")
    acc_mv_261221_hkdm = (shares_acc_2101 * price_acc_a_cny / fx_hkd_cny) / D("1000000")

    assert_close("D.5 国航 25YE 账面 vs 市值正缓冲 (HK$M)", ac_mv_25ye - ac_book_25ye, D("8330"), D("0"))
    assert_close("D.6 国航 26H1 (06-30) 已倒挂 (HK$M)", ac_mv_26h1_30jun - ac_book_26h1, D("-876"), D("0"))
    assert_close("D.7 国航 2026-12-21 H 股市值 (精确股数 HK$M)", ac_mv_261221_exact, D("9481.41"), D("0.1"))
    assert_close("D.8 国航 2026-12-21 H 股倒挂 (HK$M)", ac_mv_261221_exact - ac_book_26h1, D("-2561.59"), D("0.1"))
    assert_close("D.9 国航 2026-12-21 H 股倒挂幅度 (%)", (ac_mv_261221_exact - ac_book_26h1) / ac_book_26h1 * D("100"), D("-21.27"), D("0.05"))
    assert_close("D.10 国货航 26H1 账面 vs 2026-12-21 盯市正缓冲 (HK$M)", acc_mv_261221_hkdm - acc_book_26h1, D("4682.34"), D("0.5"))

    # 雷 3：OECD Pillar Two 全球最低税
    p2_fy25 = D("353")     # 25AR Note 5 p.92-93
    pbt_fy25 = D("12310")
    tax_fy25 = D("1482")
    p2_26h1 = D("127")     # 26IR Note 7 p.36
    pbt_26h1 = D("6900")
    pbt_26h1_adj = D("6900") - D("1432") + D("479")   # 剔除视同处置收益与其他非经常净损
    tax_26h1 = D("656")
    assert_close("D.11 FY25 有效税率 (%)", tax_fy25 / pbt_fy25 * D("100"), D("12.04"), D("0.02"))
    assert_close("D.12 FY25 Pillar Two 占 PBT (%)", p2_fy25 / pbt_fy25 * D("100"), D("2.87"), D("0.02"))
    assert_close("D.13 26H1 表观有效税率 (%)", tax_26h1 / pbt_26h1 * D("100"), D("9.51"), D("0.02"))
    assert_close("D.14 26H1 调整后 PBT 有效税率 (%)", tax_26h1 / pbt_26h1_adj * D("100"), D("11.03"), D("0.02"))
    assert_close("D.15 26H1 Pillar Two 占调整后 PBT (%)", p2_26h1 / pbt_26h1_adj * D("100"), D("2.14"), D("0.02"))

    # 雷 4：EU 货运反垄断已付净罚款折港币
    eu_fine_net_eur = D("57.12") - D("10.00")
    eu_fine_net_hkdm = eu_fine_net_eur * fx_eur_hkd_safe
    assert_close("D.16 EU 已付净罚款 €47.12M 折 HK$M", eu_fine_net_hkdm, D("394.15"), D("0.5"))

    # 雷 5：退租飞机大修准备 & 26H1 Other long-term payables 异常跳升反推
    maint_prov_24ye_roll = D("3239") + D("511") - D("188") - D("401")
    maint_prov_25ye_roll = D("3161") + D("533") - D("479") - D("242")
    assert_close("D.17 FY24 退租大修准备滚算闭合", maint_prov_24ye_roll, D("3161"), D("0"))
    assert_close("D.18 FY25 退租大修准备滚算闭合", maint_prov_25ye_roll, D("2973"), D("0"))
    assert_close("D.19 FY25 准备金冲回较 FY24 增幅 (%)", (D("479") - D("188")) / D("188") * D("100"), D("154.79"), D("0.05"))
    # 26H1 Other long-term payables 变动穿透
    deriv_liab_lt_25ye = D("1876") - D("1402")   # 474 (verified vs 25AR Note 12!)
    assert_close("D.20 25YE 长期衍生品负债核验", deriv_liab_lt_25ye, D("474"), D("0"))
    deriv_liab_lt_26h1 = D("701") - D("404")     # 26IR Note 21(b) - Note 16 = 297
    oltp_ex_deriv_25ye = D("3882") - deriv_liab_lt_25ye
    oltp_ex_deriv_26h1 = D("4154") - deriv_liab_lt_26h1
    assert_close("D.21 26H1 长期衍生品负债减少 (HK$M)", deriv_liab_lt_26h1 - deriv_liab_lt_25ye, D("-177"), D("0"))
    assert_close("D.22 26H1 剔衍生品后其他长期应付款净增 (HK$M)", oltp_ex_deriv_26h1 - oltp_ex_deriv_25ye, D("449"), D("0"))

    # =========================================================================
    # 模块 E｜母公司可分派储备、股本削减与 2026H2–2031E 派息及契约红线六情景推演
    # =========================================================================
    dist_res_25ye = D("38098")     # 25AR Note 21 p.116
    cap_red = D("6969")            # 2026-06-22 effective (s.214 Cap.622)
    div_25_2nd_paid = D("3892")    # 26IR Note 18
    co_pat_26h1_proxy = D("4530")  # 26IR p.24 Company PAT before non-recurring
    dist_res_26h1_est = dist_res_25ye - cap_red + cap_red - div_25_2nd_paid + co_pat_26h1_proxy
    assert_close("E.1 估算 26H1 母公司可分派储备 (HK$M)", dist_res_26h1_est, D("38736"), D("0"))
    assert_close("E.2 可分派储备对年化股息覆盖倍数", dist_res_26h1_est / annual_div_cur_hkdm, D("7.08"), D("0.01"))

    # 派息政策履约率审计
    payout_fy24_vs_und = D("4443") / D("9137") * D("100")
    payout_fy25_vs_ex_nonrec = D("5228") / D("10443") * D("100")   # 对应"excluding non-cash exceptional items"
    payout_fy25_vs_und_ex_haeco = D("5228") / D("9565") * D("100")
    assert_close("E.3 FY24 宣派息 / 经常性净利 (%)", payout_fy24_vs_und, D("48.63"), D("0.05"))
    assert_close("E.4 FY25 宣派息 / 非经常前净利 (%)", payout_fy25_vs_ex_nonrec, D("50.06"), D("0.05"))
    assert_close("E.5 FY25 宣派息 / 剔HAECO经常净利 (%)", payout_fy25_vs_und_ex_haeco, D("54.66"), D("0.05"))

    # 六情景 2026H2–2031E 滚算模型（单位：亿港元；契约口径 Net Debt 起点 374.97，Equity 起点 580.18）
    # OCF_low = 220 亿/年 (对应税后经常净利 ~75 亿, 50%派息 37.5 亿/年)
    # OCF_mid = 265 亿/年 (对应税后经常净利 ~110 亿, 50%派息 55.0 亿/年)
    # 注：另设 S1 固定保当前 TTM 54.73 亿派息敏感性
    lease_prin_yr = D("40")   # 净租赁本金 ~40 亿/年 (对照 FY25 39.53 / FY24 41.00)

    def simulate(capex_dict, ocf_yr: Decimal, pat_yr: Decimal, div_yr: Decimal, label: str):
        nd = D("374.97")     # 契约口径起始净借款
        eq = D("580.18")     # 归母净资产起始值
        cum_tfcf = D("0")
        cum_gap = D("0")
        peak_ratio = nd / eq
        peak_year = "26H1"
        rows = []
        for y in ["2026H2", "2027E", "2028E", "2029E", "2030E", "2031E"]:
            frac = D("0.5") if y == "2026H2" else D("1")
            ocf = ocf_yr * frac
            lp = lease_prin_yr * frac
            cx = capex_dict[y]
            pat = pat_yr * frac
            div = div_yr * frac
            tfcf = ocf - cx - lp
            gap = tfcf - div
            nd = nd - gap         # gap<0 表示需净增借款
            eq = eq + pat - div
            ratio = nd / eq
            cum_tfcf += tfcf
            cum_gap += gap
            if ratio > peak_ratio:
                peak_ratio = ratio
                peak_year = y
            rows.append({
                "period": y,
                "ocf": q2(ocf),
                "capex": q2(cx),
                "lease_prin": q2(lp),
                "true_fcf": q2(tfcf),
                "div": q2(div),
                "gap": q2(gap),
                "contract_nd_end": q2(nd),
                "equity_end": q2(eq),
                "contract_nd_eq": q2(ratio),
            })
        return {
            "label": label,
            "cum_true_fcf_5y5": q2(cum_tfcf),
            "cum_gap_after_div_5y5": q2(cum_gap),
            "end_2031_contract_nd": q2(nd),
            "end_2031_equity": q2(eq),
            "end_2031_contract_nd_eq": q2(nd / eq),
            "peak_contract_nd_eq": q2(peak_ratio),
            "peak_year": peak_year,
            "rows": rows,
        }

    sims = {
        "S1_ontime_OCF220_50pctDiv": simulate(capex_s1_ontime, D("220"), D("75"), D("37.5"), "按期洪峰 × 周期回归(OCF 220/派息 37.5)"),
        "S1_ontime_OCF220_KeepTTMDiv": simulate(capex_s1_ontime, D("220"), D("75"), D("54.73"), "按期洪峰 × 周期回归(强保 TTM 54.73)"),
        "S1_ontime_OCF265_50pctDiv": simulate(capex_s1_ontime, D("265"), D("110"), D("55.0"), "按期洪峰 × 稳健中枢(OCF 265/派息 55.0)"),
        "S2_base_OCF220_50pctDiv": simulate(capex_s2_base, D("220"), D("75"), D("37.5"), "基准递延 × 周期回归(OCF 220/派息 37.5)"),
        "S2_base_OCF265_50pctDiv": simulate(capex_s2_base, D("265"), D("110"), D("55.0"), "基准递延 × 稳健中枢(OCF 265/派息 55.0)"),
        "S3_slb_OCF220_50pctDiv": simulate(capex_s3_slb, D("220"), D("75"), D("37.5"), "深度递延+SLB × 周期回归(OCF 220/派息 37.5)"),
        "S3_slb_OCF265_50pctDiv": simulate(capex_s3_slb, D("265"), D("110"), D("55.0"), "深度递延+SLB × 稳健中枢(OCF 265/派息 55.0)"),
    }
    # 断言：所有 50% 派息情景均未击穿 2.0x 契约红线，但 S1_KeepTTMDiv 显著逼近警戒区
    for k, s in sims.items():
        assert_true(f"E.sim.{k} < 2.0x 契约红线", D(s["peak_contract_nd_eq"]) < D("2.0"),
                    f"peak={s['peak_contract_nd_eq']} in {s['peak_year']}")

    # 验证 2026H2-2031E 累计：S1+OCF220+强保TTM 派息缺口超 400 亿，契约净债翻倍至 777 亿
    assert_true("E.6 极端强保 TTM 息情景契约净债突破 750 亿 (逾起点 2×)", D(sims["S1_ontime_OCF220_KeepTTMDiv"]["end_2031_contract_nd"]) > D("750"),
                sims["S1_ontime_OCF220_KeepTTMDiv"]["end_2031_contract_nd"])
    # 自给临界点：若要求维持 54.73 亿年派息 + 40 亿租约本金 + 185 亿高峰 Capex，OCF 门槛 = 279.73 亿
    breakeven_ocf_peak = D("185") + D("40") + D("54.73")
    breakeven_ocf_smooth = D("145") + D("40") + D("54.73")
    assert_close("E.7 高峰期自给派息 OCF 盈亏平衡线 (亿)", breakeven_ocf_peak, D("279.73"), D("0.01"))
    assert_close("E.8 平滑期自给派息 OCF 盈亏平衡线 (亿)", breakeven_ocf_smooth, D("239.73"), D("0.01"))

    # =========================================================================
    # 汇总输出 JSON
    # =========================================================================
    passed = sum(1 for c in checks if c["pass"])
    failed = sum(1 for c in checks if not c["pass"])

    output = {
        "meta": {
            "report": "国泰航空（00293.HK）第三章：资产负债表排雷、换代 Capex 洪峰与 True FCF 审计",
            "date": "2026-12-22",
            "price_anchor_date": "2026-12-21",
            "close_hkd": str(price_cx),
            "shares_total": str(shares_total),
            "mcap_hkdm": q2(mcap_cx_hkdm),
            "fx_safe": {"HKD_CNY": str(fx_hkd_cny), "USD_CNY": str(fx_usd_cny), "EUR_CNY": str(fx_eur_cny), "USD_HKD": q4(fx_usd_hkd_safe), "EUR_HKD": q4(fx_eur_hkd_safe)},
            "checks_passed": passed,
            "checks_failed": failed,
        },
        "module_a_cashflow_and_lease_split": {
            "true_fcf_hkdm": true_fcf_summary,
            "div_cover_multiples": div_cover,
            "fy24_total_cap_incl_noncash_leases_hkdm": "12473",
            "fy25_total_cap_incl_noncash_leases_hkdm": "13065",
            "h1_26_implied_net_lease_repay_hkdm": str(implied_26h1_net_lease_repay),
            "ttm_est_net_lease_repay_hkdm": str(ttm_lease_est_net_mid),
            "ttm_true_fcf_yield_3785_pct": q2((ttm_simp_fcf - ttm_lease_est_net_mid) / mcap_cx_hkdm * D("100")),
            "ttm_true_fcf_yield_4300_pct": q2((ttm_simp_fcf - ttm_lease_proxy_setup) / mcap_cx_hkdm * D("100")),
        },
        "module_b_capex_wave": {
            "firm_orders_26h1": 105,
            "firm_orders_post_2611": 116,
            "purchase_rights_remaining": 76,
            "b777_9_2027_slip_count": 3,
            "est_list_105_hkdm": q2(est_list_105_hkdm),
            "commit_total_26h1_hkdm": str(commit_total_26h1),
            "pdp_paid_25ye_hkdm": str(pdp_paid_25ye),
            "implied_oem_discount_pct": q2(implied_discount_pct),
            "a330_11_net_est_low_hkdm": q2(a330_11_net_low),
            "a330_11_net_est_mid_hkdm": q2(a330_11_net_mid),
            "a330_11_net_est_high_hkdm": q2(a330_11_net_high),
            "total_forward_programme_mid_hkdm": q2(total_forward_programme_mid),
            "capex_s1_ontime_hkdb": {k: str(v) for k, v in capex_s1_ontime.items()},
            "capex_s2_base_hkdb": {k: str(v) for k, v in capex_s2_base.items()},
            "capex_s3_slb_hkdb": {k: str(v) for k, v in capex_s3_slb.items()},
            "s3_25pct_slb_equiv_new_lease_debt_hkdb": q2(slb_25pct_equiv),
        },
        "module_c_debt_and_liquidity": {
            "maturity_wall_25ye_undisc_hkdm": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in mat_25ye.items()},
            "avail_liq_25ye_restated_hkdm": str(avail_liq_25ye_restated),
            "avail_liq_26h1_hkdm": str(avail_liq_26h1),
            "liq_cover_lt1y_debt_25ye": q2(cov_25ye),
            "liq_cover_lt1y_debt_26h1": q2(cov_26h1),
            "pledged_ac_25ye_pct": q2(pledged_ac_25ye / owned_ac_nbv_25ye * D("100")),
            "unencumbered_ac_25ye_hkdm": str(unencumbered_ac_25ye),
            "cost_of_debt_fy25_pct": q2(cost_of_debt_fy25),
            "cost_of_debt_26h1_ann_pct": q2(cost_of_debt_26h1_ann),
            "loans_cost_fy25_pct": q2(loans_cost_fy25),
            "leases_cost_fy25_pct": q2(leases_cost_fy25),
            "bond_2604_spread_bps": q2((cost_of_debt_26h1_ann - bond_2604_coupon) * D("100")),
            "inv_mgr_yield_fy25_pct": q2(inv_mgr_yield_fy25),
            "inv_mgr_yield_26h1_ann_pct": q2(inv_mgr_yield_26h1_ann),
            "vector_curr_25ye_pct": {"USD": q2(curr_usd / curr_sum * D("100")), "HKD": q2(curr_hkd / curr_sum * D("100")), "JPY": q2(curr_jpy / curr_sum * D("100"))},
            "vector_curr_25ye_hkdm": {"USD": q2(curr_usd), "HKD": q2(curr_hkd), "JPY": q2(curr_jpy), "sum": q2(curr_sum)},
            "rate_stress_after_tax": rate_stress,
        },
        "module_d_balance_sheet_risks": {
            "hke_goodwill_hkdm": "3616",
            "hke_ebit_hurdle_matrix": hke_matrix,
            "co_goodwill_ebit_hurdle_hkdm": q2(co_goodwill * (D("0.082") - D("0.030"))),
            "air_china": {
                "book_25ye_hkdm": "10290",
                "mv_25ye_hkdm": "18620",
                "book_26h1_hkdm": "12043",
                "goodwill_26h1_hkdm": "2398",
                "mv_260630_hkdm": "11167",
                "gap_260630_hkdm": "-876",
                "mv_261221_exact_hkdm": q2(ac_mv_261221_exact),
                "mv_261221_rounded2634_hkdm": q2(ac_mv_261221_round),
                "gap_261221_exact_hkdm": q2(ac_mv_261221_exact - ac_book_26h1),
                "gap_261221_pct": q2((ac_mv_261221_exact - ac_book_26h1) / ac_book_26h1 * D("100")),
                "a_share_equiv_261221_hkdm": q2(ac_mv_a_equiv_hkdm),
            },
            "air_china_cargo": {
                "book_26h1_hkdm": "6462",
                "mv_261221_hkdm": q2(acc_mv_261221_hkdm),
                "cushion_hkdm": q2(acc_mv_261221_hkdm - acc_book_26h1),
            },
            "pillar_two": {
                "fy25_hkdm": "353",
                "fy25_etr_pct": q2(tax_fy25 / pbt_fy25 * D("100")),
                "fy25_p2_pct_of_pbt": q2(p2_fy25 / pbt_fy25 * D("100")),
                "h1_26_hkdm": "127",
                "h1_26_etr_reported_pct": q2(tax_26h1 / pbt_26h1 * D("100")),
                "h1_26_etr_adj_pct": q2(tax_26h1 / pbt_26h1_adj * D("100")),
                "h1_26_p2_pct_of_adj_pbt": q2(p2_26h1 / pbt_26h1_adj * D("100")),
            },
            "eu_antitrust_net_paid_hkdm": q2(eu_fine_net_hkdm),
            "maint_provision": {
                "fy24_end_hkdm": "3161",
                "fy25_end_hkdm": "2973",
                "fy25_reversal_hkdm": "479",
                "h1_26_lt_deriv_change_hkdm": str(deriv_liab_lt_26h1 - deriv_liab_lt_25ye),
                "h1_26_oltp_ex_deriv_change_hkdm": str(oltp_ex_deriv_26h1 - oltp_ex_deriv_25ye),
            },
        },
        "module_e_reserves_and_simulations": {
            "dist_res_25ye_hkdm": "38098",
            "dist_res_26h1_est_hkdm": str(dist_res_26h1_est),
            "dist_res_cover_annual_div": q2(dist_res_26h1_est / annual_div_cur_hkdm),
            "payout_fy24_vs_und_pct": q2(payout_fy24_vs_und),
            "payout_fy25_vs_ex_nonrec_pct": q2(payout_fy25_vs_ex_nonrec),
            "payout_fy25_vs_und_ex_haeco_pct": q2(payout_fy25_vs_und_ex_haeco),
            "breakeven_ocf_peak_hkdb": q2(breakeven_ocf_peak),
            "breakeven_ocf_smooth_hkdb": q2(breakeven_ocf_smooth),
            "simulations_2026h2_2031e": sims,
        },
        "checks": checks,
    }

    OUT_PATH.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ALL CHECKS PASSED: {passed}/{len(checks)} (failed={failed})")
    print(f"Saved JSON to: {OUT_PATH}")
    # Print concise key outputs for report drafting
    print("\n--- KEY OUTPUTS ---")
    print("True FCF:", true_fcf_summary)
    print("Div cover:", div_cover)
    print("Implied OEM discount:", q2(implied_discount_pct) + "%", "| 11 A330neo net est:", q2(a330_11_net_low), "-", q2(a330_11_net_high), "mid:", q2(a330_11_net_mid))
    print("Forward programme mid (HK$M):", q2(total_forward_programme_mid))
    print("HKE EBIT hurdle matrix:", json.dumps(hke_matrix, ensure_ascii=False))
    for k, s in sims.items():
        print(f"SIM {k}: cum_tfcf={s['cum_true_fcf_5y5']}, cum_gap={s['cum_gap_after_div_5y5']}, end_nd={s['end_2031_contract_nd']}, peak_nd_eq={s['peak_contract_nd_eq']}x ({s['peak_year']})")


if __name__ == "__main__":
    main()
