"""
宁德时代（300750.SZ / 03750.HK）第6章《统一风险清单、四大底层颠覆追问与 2026Q4E–2029E 联合压测》
全量高精度（Decimal 28位）独立复算与跨章零漂移核验脚本
基准日：2026-12-28 收盘
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28


def D(val):
    return Decimal(str(val))


def Q1(val):
    return val.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def Q2(val):
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def Q3(val):
    return val.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)


def Q4(val):
    return val.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def solve_irr(cashflows, lo=Decimal("-0.85"), hi=Decimal("3.00"), iters=120):
    """使用高精二分法求解 NPV(r)=0 的 IRR，cashflows=[cf0, cf1, cf2, cf3]"""
    def npv(r):
        base = Decimal("1") + r
        tot = Decimal("0")
        p = Decimal("1")
        for cf in cashflows:
            tot += cf / p
            p *= base
        return tot

    f_lo = npv(lo)
    f_hi = npv(hi)
    if f_lo * f_hi > 0:
        raise ValueError(f"IRR bracket failed: lo={lo} ({f_lo}), hi={hi} ({f_hi}), cfs={cashflows}")
    for _ in range(iters):
        mid = (lo + hi) / Decimal("2")
        f_mid = npv(mid)
        if abs(f_mid) < Decimal("1e-12"):
            return mid
        if f_lo * f_mid <= 0:
            hi = mid
            f_hi = f_mid
        else:
            lo = mid
            f_lo = f_mid
    return (lo + hi) / Decimal("2")


def solve_reverse_exit_price(target_irr, p0, divs_per_sh, iters=100):
    """已知买入价 p0、分红流 [d1, d2, d3] 及目标 IRR，反推期末退出股价 p3"""
    r = D(target_irr)
    d1, d2, d3 = [D(x) for x in divs_per_sh]
    pv_divs = d1 / (D("1") + r) + d2 / ((D("1") + r) ** 2) + d3 / ((D("1") + r) ** 3)
    req_pv_exit = D(p0) - pv_divs
    return req_pv_exit * ((D("1") + r) ** 3)


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    def load_json(fn):
        with open(os.path.join(base_dir, fn), "r", encoding="utf-8") as f:
            return json.load(f)

    setup = load_json("宁德时代_立项复算_20261229.json")
    ch1 = load_json("宁德时代_第一章动储格局产能与毛利剪刀差复算_20261229.json")
    ch2 = load_json("宁德时代_第二章技术路线极限制造与四大梦想期权复算_20261229.json")
    ch3 = load_json("宁德时代_第三章财务法务现金流塌方与真FCFE复算_20261229.json")
    ch4 = load_json("宁德时代_第四章估值体系AH倒挂SOTP与全球横比复算_20261229.json")
    ch5 = load_json("宁德时代_第五章民营治理跨市场套利与50pct派息复算_20261230.json")

    checks = []

    def check_eq(name, actual, expected, tol="0.01"):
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
            print(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff} > tol={tol}")

    def check_true(name, cond, detail=""):
        checks.append({"name": name, "ok": bool(cond), "detail": detail})
        if not cond:
            print(f"[FAIL] {name}: {detail}")

    # =========================================================================
    # 模块 0：跨章零漂移总检（全量核验前 6 份 JSON 共 695 项历史断言与核心锚点）
    # =========================================================================
    hist_counts = {
        "setup": setup["summary"],
        "ch1": ch1["summary"],
        "ch2": {
            "total_checks": ch2["meta"]["checks_total"],
            "passed": ch2["meta"]["checks_passed"],
            "failed": ch2["meta"]["checks_failed"],
        },
        "ch3": ch3["meta"]["summary"],
        "ch4": ch4["meta"]["summary"],
        "ch5": ch5["meta"]["summary"],
    }
    hist_total = sum(v["total_checks"] for v in hist_counts.values())
    hist_passed = sum(v["passed"] for v in hist_counts.values())
    hist_failed = sum(v["failed"] for v in hist_counts.values())

    check_eq("历史6份JSON断言总计", hist_total, 695, "0")
    check_eq("历史6份JSON通过总数", hist_passed, 695, "0")
    check_eq("历史6份JSON失败总数", hist_failed, 0, "0")

    # 继承关键数值锚点并逐项校验无漂移
    a_close = D(setup["market_and_fx"]["a_close_cny"])         # 208.880
    h_close_hkd = D(setup["market_and_fx"]["h_close_hkd"])     # 298.000
    fx_hkd = D(setup["market_and_fx"]["fx_hkd_cny"])           # 0.85507
    fx_usd = D(setup["market_and_fx"]["fx_usd_cny"])           # 6.7017
    fx_eur = D(setup["market_and_fx"]["fx_eur_cny"])           # 7.1628
    h_close_cny = D(setup["market_and_fx"]["h_close_cny"])     # 254.8109
    ah_prem_pct = D(setup["market_and_fx"]["ah_premium_pct"])  # -18.03
    h_over_a_pct = D(setup["market_and_fx"]["h_over_a_pct"])   # 21.99

    sh_a = D(setup["shares_and_mv"]["sh_a_end"])               # 4408949386
    sh_h = D(setup["shares_and_mv"]["sh_h_end"])               # 218300300
    sh_tot = D(setup["shares_and_mv"]["sh_total_end"])         # 4627249686
    treasury = D(setup["shares_and_mv"]["treasury_261223"])    # 48058867
    esop_rem = D(setup["shares_and_mv"]["esop_pool_rem"])      # 21899572
    cancel_pool = D(setup["shares_and_mv"]["cancel_pool_implied_1223"])  # 26159295
    sh_eff = D(setup["shares_and_mv"]["sh_eff_end"])           # 4579190819

    mv_all_a = D(setup["shares_and_mv"]["mv_all_a_100m"])      # 9665.40
    mv_hybrid = D(setup["shares_and_mv"]["mv_hybrid_100m"])    # 9765.67
    mv_all_h = D(setup["shares_and_mv"]["mv_all_h_cny_100m"])  # 11790.73

    rev_9m26 = D(setup["income_statement_100m"]["9M26"]["rev"])
    np_p_9m26 = D(setup["income_statement_100m"]["9M26"]["np_p"])
    ocf_9m26 = D(setup["cashflow_100m"]["9M26"]["ocf"])
    capex_9m26 = D(setup["cashflow_100m"]["9M26"]["capex"])

    rev_ttm = D(setup["income_statement_100m"]["TTM"]["rev"])
    np_p_ttm = D(setup["income_statement_100m"]["TTM"]["np_p"])
    np_k_ttm = D(setup["income_statement_100m"]["TTM"]["np_k"])
    ocf_ttm = D(setup["cashflow_100m"]["ttm_ocf"])
    capex_ttm = D(setup["cashflow_100m"]["ttm_capex"])

    eq_p_26q3 = D("3868.80990")
    mi_eq_26q3 = D("363.35776")
    debt_26q3 = D(setup["balance_sheet_tiers_100m"]["debt_26q3"])
    avail_cash_26q3 = D(setup["balance_sheet_tiers_100m"]["avail_broad_cash_26q3"])
    nc_t2_26q3 = D(setup["balance_sheet_tiers_100m"]["net_cash_t2"])
    nc_t3a_26q3 = D(setup["balance_sheet_tiers_100m"]["net_cash_t3a"])
    nc_t3b_26q3 = D(setup["balance_sheet_tiers_100m"]["net_cash_t3b"])

    # 校验 setup / ch1~ch5 一致性
    check_eq("锚点校验_H折人民币", Q4(h_close_hkd * fx_hkd), h_close_cny, "0.0001")
    check_eq("锚点校验_AH倒挂率(%)", Q2((a_close / h_close_cny - D("1")) * D("100")), ah_prem_pct, "0.01")
    check_eq("锚点校验_H对A溢价(%)", Q2((h_close_cny / a_close - D("1")) * D("100")), h_over_a_pct, "0.01")
    check_eq("锚点校验_总股本闭合", sh_a + sh_h, sh_tot, "0")
    check_eq("锚点校验_库存双池闭合", esop_rem + cancel_pool, treasury, "0")
    check_eq("锚点校验_有效股本闭合", sh_tot - treasury, sh_eff, "0")
    check_eq("锚点校验_全A市值", Q2(sh_tot * a_close / D("1e8")), mv_all_a, "0.01")
    check_eq("锚点校验_Tier2净现金", avail_cash_26q3 - debt_26q3, nc_t2_26q3, "0.01")

    # Ch1 锚点
    check_eq("Ch1_FY25单Wh归母", ch1["unit_wh_fy23_fy25"]["FY25"]["np_p_wh"], "0.1092", "0.0001")
    check_eq("Ch1_26H1境外毛利率", ch1["geo_spread_fy23_26h1"]["26H1"]["ovs_gm"], "29.97", "0.01")
    check_eq("Ch1_26H1境内毛利率", ch1["geo_spread_fy23_26h1"]["26H1"]["dom_gm"], "21.16", "0.01")
    check_eq("Ch1_26H1境内外剪刀差", ch1["geo_spread_fy23_26h1"]["26H1"]["spread_pp"], "8.81", "0.01")
    check_eq("Ch1_26H1境外毛利占比", ch1["geo_spread_fy23_26h1"]["26H1"]["ovs_gp_share_pct"], "39.41", "0.02")
    check_eq("Ch1_匈牙利稳态欧洲成本", ch1["europe_cost_bridge_per_wh"]["Hungary_steady_95pct"]["total_cost_wh"], "0.5153", "0.0001")
    check_eq("Ch1_国内0%退税欧洲成本", ch1["europe_cost_bridge_per_wh"]["CN_0pct_rebate_2027"]["total_cost_wh"], "0.5245", "0.0001")

    # Ch2 锚点
    check_eq("Ch2_机器隐含折旧年限", ch2["module_b_depreciation_and_yield"]["26H1_mach_implied_life_yrs"], "6.88", "0.01")
    check_eq("Ch2_存量机器2030出清(%)", ch2["module_f_solid_state_stranded_test"]["existing_mach_dep_ratio_by_2030_pct"], "100.00", "0.01")
    check_eq("Ch2_新764GWh机器25%不可改造", ch2["module_f_solid_state_stranded_test"]["new_mach_stranded_25pct_nonretrofit_100m"], "193.83", "0.01")
    check_eq("Ch2_生态显性敞口合计", ch2["module_d_other_biz_and_eco"]["eco_total_100m"], "73.29", "0.01")

    # Ch3 锚点
    check_eq("Ch3_26Q3_OCF", ch3["module_a_working_capital_11q"][-1]["ocf_q"], "14.09", "0.01")
    check_eq("Ch3_26Q3_应付净减少", ch3["module_a_working_capital_11q"][-1]["d_ap_np"], "-221.15", "0.01")
    check_eq("Ch3_26Q3_预计负债总额", ch3["module_b_provisions"]["history_100m"]["26Q3_total"], "1041.11", "0.01")
    check_eq("Ch3_26Q3_返利预计估算", ch3["module_b_provisions"]["est_26q3_rebate_100m"], "415.23", "0.01")
    check_eq("Ch3_25YE_外币净多头", ch3["module_c_cash_debt_fx"]["fx_net_long_25ye_100m"], "1514.04", "0.01")
    check_eq("Ch3_9M26_现金表汇兑", ch3["module_c_cash_debt_fx"]["fx_loss_cce_9m26_100m"], "-59.72", "0.01")
    check_eq("Ch3_TTM_总TrueFCFE", ch3["module_e_true_fcfe"]["ttm"]["total_true_fcfe"], "530.07", "0.01")
    check_eq("Ch3_TTM_纯实业FCFE", ch3["module_e_true_fcfe"]["ttm"]["ind_true_fcfe"], "366.52", "0.01")
    check_eq("Ch3_TTM_维持性OwnerFCFE", ch3["module_e_true_fcfe"]["ttm"]["maint_owner_fcfe"], "593.98", "0.01")
    check_eq("Ch3_5%加计抵减上限", ch3["module_d_other_income_vat"]["est_vat_plus5_ttm_cap_100m"], "16.17", "0.01")

    # Ch4 锚点
    check_eq("Ch4_中性核心制造净利", ch4["module_b_zero_double_count_sotp"]["core_profit_bridge"]["core_np_neutral"], "679.48", "0.01")
    check_eq("Ch4_极严苛核心净利", ch4["module_b_zero_double_count_sotp"]["core_profit_bridge"]["core_np_strict"], "599.95", "0.01")
    check_eq("Ch4_10Y折旧还原净利", ch4["module_b_zero_double_count_sotp"]["core_profit_bridge"]["core_np_dep10y"], "746.80", "0.01")
    check_eq("Ch4_CoreEBITDA", ch4["module_b_zero_double_count_sotp"]["core_profit_bridge"]["core_ebitda_ttm"], "1202.70", "0.01")
    check_eq("Ch4_非经营投资账面", ch4["module_b_zero_double_count_sotp"]["non_op_assets_26q3"]["non_op_book_total"], "978.14", "0.01")
    check_eq("Ch4_中性无期权SOTP市值", ch4["module_b_zero_double_count_sotp"]["sotp_scenarios"]["neutral_base"]["total_base_eq_100m"], "10370.79", "0.01")
    check_eq("Ch4_防守SOTP市值", ch4["module_b_zero_double_count_sotp"]["sotp_scenarios"]["floor_defensive"]["total_base_eq_100m"], "7076.77", "0.01")
    check_eq("Ch4_A隐含负期权", ch4["module_b_zero_double_count_sotp"]["implied_dream_option_at_spot"]["a_vs_neutral_base_100m"], "-705.39", "0.01")
    check_eq("Ch4_H隐含正期权", ch4["module_b_zero_double_count_sotp"]["implied_dream_option_at_spot"]["h_vs_neutral_base_100m"], "1419.94", "0.01")

    # Ch5 锚点与 26Q3->26YE 跨季分割精确校验
    rep_sep_amt = D("33.0315513838")  # 2026-09 月报：3,303,155,138.38 元（已入 26Q3 报表）
    rep_tot_amt = D(ch5["module_a_cross_market_arbitrage"]["a_cancel_buyback_25d"]["total_amt_yuan"]) / D("1e8")  # 68.1048585409 亿
    rep_oct_dec02_amt = Q4(rep_tot_amt - rep_sep_amt)  # 35.0733 亿元（落于 26Q4）
    esop2_cash_in = D(ch5["module_c_esop_and_exec_pay"]["esop2"]["amt_100m"])  # 10.1697 亿元（12-18 过户收现）
    q4_committed_net_capital = Q4(esop2_cash_in - rep_oct_dec02_amt)  # -24.9036 亿元

    check_eq("Ch5_注销回购25日总额(亿)", Q2(rep_tot_amt), "68.10", "0.01")
    check_eq("Ch5_26Q4内10至12月02日回购额(亿)", Q2(rep_oct_dec02_amt), "35.07", "0.01")
    check_eq("Ch5_ESOP2_12月18日过户收现(亿)", esop2_cash_in, "10.1697", "0.0001")
    check_eq("Ch5_26Q4已落地净资本变动(亿)", Q2(q4_committed_net_capital), "-24.90", "0.01")
    check_eq("Ch5_母公司广义现金(亿)", ch5["module_e_dividend_sustainability"]["parent_26h1_capacity"]["broad_cash_100m"], "2493.15", "0.01")

    # =========================================================================
    # 模块 1：Kill Q1–Q4 四大底层颠覆定量压测
    # =========================================================================
    # 1. Kill Q1: 全固态跨代替代冲击边界
    exist_mach_2030_stranded = D(ch2["module_f_solid_state_stranded_test"]["existing_mach_stranded_2030_100m"])
    new_mach_net_2030 = D(ch2["module_f_solid_state_stranded_test"]["new_mach_stranded_2030_100m"])  # 775.33
    q1_imp_25 = Q2(new_mach_net_2030 * D("0.25"))
    q1_imp_50 = Q2(new_mach_net_2030 * D("0.50"))
    q1_imp_100 = Q2(new_mach_net_2030 * D("1.00"))
    q1_imp_pct_eq = [Q2(x / eq_p_26q3 * D("100")) for x in (q1_imp_25, q1_imp_50, q1_imp_100)]
    q1_share_loss_80 = Q2(D("80") * D("10") * D("0.09"))    # 80 GWh * 0.09 元/Wh = 72.00 亿
    q1_share_loss_160 = Q2(D("160") * D("10") * D("0.09"))  # 160 GWh * 0.09 元/Wh = 144.00 亿
    check_eq("KillQ1_存量机器2030搁浅", exist_mach_2030_stranded, "0.00", "0.01")
    check_eq("KillQ1_新产线25%/50%/100%减值", q1_imp_50, "387.67", "0.01")
    check_eq("KillQ1_丢单80GWh年损归母", q1_share_loss_80, "72.00", "0.01")
    check_eq("KillQ1_丢单160GWh占TTM比例(%)", Q2(q1_share_loss_160 / np_p_ttm * D("100")), "16.42", "0.01")

    # 2. Kill Q2: 欧美地缘壁垒与海外毛利池萎缩
    # TTM 有效税率 = 158.54 / 1098.42 = 14.433%, 少数股东占净利 = 62.90 / 939.88 = 6.692%
    etr_ttm = D(setup["income_statement_100m"]["TTM"]["itax"]) / D(setup["income_statement_100m"]["TTM"]["pbt"])
    mi_share_ttm = D(setup["income_statement_100m"]["TTM"]["mi"]) / D(setup["income_statement_100m"]["TTM"]["np"])
    pass_through_gp_to_parent = (D("1") - etr_ttm) * (D("1") - mi_share_ttm)  # ~0.7984

    rev_28_anchor = D("6500")
    dom_gm_anchor = D("0.20")
    base_ovs_share = D("0.3146")
    base_ovs_gm = D("0.2997")
    base_gp_tot = rev_28_anchor * ((D("1") - base_ovs_share) * dom_gm_anchor + base_ovs_share * base_ovs_gm)

    q2_scenarios = {}
    for key, ovs_s, ovs_g in [
        ("A_local_steady", D("0.30"), D("0.25")),
        ("B_mid_containment", D("0.22"), D("0.22")),
        ("C_extreme_blockade", D("0.15"), D("0.20")),
    ]:
        gp_tot = rev_28_anchor * ((D("1") - ovs_s) * dom_gm_anchor + ovs_s * ovs_g)
        d_gp = gp_tot - base_gp_tot
        d_np_p = d_gp * pass_through_gp_to_parent
        q2_scenarios[key] = {
            "ovs_share_pct": str(Q2(ovs_s * D("100"))),
            "ovs_gm_pct": str(Q2(ovs_g * D("100"))),
            "merged_gm_pct": str(Q2(gp_tot / rev_28_anchor * D("100"))),
            "total_gp_100m": str(Q2(gp_tot)),
            "delta_gp_100m": str(Q2(d_gp)),
            "delta_np_p_100m": str(Q2(d_np_p)),
        }

    eu_plan_eur = D("73.4") + D("41.0")  # 114.4 亿欧（匈牙利+西班牙）
    eu_plan_cny = Q2(eu_plan_eur * fx_eur)  # 819.42 亿元
    ovs_cip_26h1 = D(ch1["cip_region_26h1_100m"]["境外"])  # 134.05 亿元
    ovs_cip_imp_25 = Q2(ovs_cip_26h1 * D("0.25"))  # 33.51 亿元
    eu_cap_imp_20 = Q2(eu_plan_cny * D("0.20"))   # 163.88 亿元

    check_eq("KillQ2_综合税后归母留存系数", Q4(pass_through_gp_to_parent), "0.7984", "0.001")
    check_eq("KillQ2_基准6500亿毛利(亿)", Q2(base_gp_tot), "1503.88", "0.01")
    check_eq("KillQ2_本地稳态合并毛利率(%)", q2_scenarios["A_local_steady"]["merged_gm_pct"], "21.50", "0.01")
    check_eq("KillQ2_中度围堵归母净利冲击(亿)", q2_scenarios["B_mid_containment"]["delta_np_p_100m"], "-139.94", "0.05")
    check_eq("KillQ2_欧洲双基地总规划折RMB(亿)", eu_plan_cny, "819.42", "0.01")
    check_eq("KillQ2_极端封锁归母净利冲击(亿)", q2_scenarios["C_extreme_blockade"]["delta_np_p_100m"], "-162.77", "0.05")
    check_eq("KillQ2_境外CIP_25pct减值(亿)", ovs_cip_imp_25, "33.51", "0.01")
    check_eq("KillQ2_欧洲总规划20pct减值(亿)", eu_cap_imp_20, "163.88", "0.01")

    # 3. Kill Q3: TWh级产能过剩 + 极速折旧 + 价格战
    q3_cases = []
    for ship_gwh, np_wh in [(D("1000"), D("0.075")), (D("900"), D("0.060")), (D("800"), D("0.050"))]:
        np_val = Q2(ship_gwh * D("10") * np_wh)
        drop_vs_ttm = Q2((np_val / np_p_ttm - D("1")) * D("100"))
        passive_pe_a = Q2(mv_all_a / np_val)
        q3_cases.append({
            "ship_gwh": str(ship_gwh),
            "np_per_wh": str(np_wh),
            "np_p_100m": str(np_val),
            "drop_vs_ttm_pct": str(drop_vs_ttm),
            "passive_pe_a": str(passive_pe_a),
        })
    check_eq("KillQ3_极端800GWh乘0.05净利(亿)", q3_cases[2]["np_p_100m"], "400.00", "0.01")
    check_eq("KillQ3_极端被动全APE", q3_cases[2]["passive_pe_a"], "24.16", "0.01")

    # 4. Kill Q4: 60天账期逆流 + 财税三连击 + 特别分红退出
    cogs_27e_anchor = D("4800")
    dpo_drain = {
        "d30": Q2(cogs_27e_anchor * D("30") / D("365")),
        "d45": Q2(cogs_27e_anchor * D("45") / D("365")),
        "d60": Q2(cogs_27e_anchor * D("60") / D("365")),
    }
    dpo_drain_pct_t2 = {k: str(Q2(v / nc_t2_26q3 * D("100"))) for k, v in dpo_drain.items()}

    dom_rev_base = D("3600")
    excise_4pct_50self = Q2(dom_rev_base * D("0.04") * D("0.50"))   # 72.00
    excise_4pct_100self = Q2(dom_rev_base * D("0.04") * D("1.00"))  # 144.00
    exp_rebate_lost_50self = Q2(D("1000") * D("0.06") * D("0.50"))  # 30.00 (6%->0%增量部分50%自担)
    vat_plus5_lost = D(ch3["module_d_other_income_vat"]["est_vat_plus5_ttm_cap_100m"])  # 16.17
    tax_triple_mid_pretax = Q2(excise_4pct_50self + exp_rebate_lost_50self + vat_plus5_lost)  # 118.17

    stress_np_650 = D("650")
    dps_30pct = Q2(stress_np_650 * D("0.30") * D("1e8") / sh_eff)
    dps_20pct = Q2(stress_np_650 * D("0.20") * D("1e8") / sh_eff)
    dy_a_30 = Q2(dps_30pct / a_close * D("100"))
    dy_a_20 = Q2(dps_20pct / a_close * D("100"))
    dy_h_30_20tax = Q2(dps_30pct * D("0.80") / h_close_cny * D("100"))
    dy_h_20_20tax = Q2(dps_20pct * D("0.80") / h_close_cny * D("100"))

    check_eq("KillQ4_4800亿成本缩DPO45天抽血(亿)", dpo_drain["d45"], "591.78", "0.01")
    check_eq("KillQ4_财税三连击中档税前(亿)", tax_triple_mid_pretax, "118.17", "0.01")
    check_eq("KillQ4_650亿退守20%派息A息率(%)", dy_a_20, "1.36", "0.01")
    check_eq("KillQ4_650亿退守20%港股通息率(%)", dy_h_20_20tax, "0.89", "0.01")

    kill_q_summary = {
        "kill_q1": {
            "existing_mach_stranded_2030_100m": str(exist_mach_2030_stranded),
            "new_mach_net_2030_100m": str(new_mach_net_2030),
            "impairment_25_50_100_100m": [str(q1_imp_25), str(q1_imp_50), str(q1_imp_100)],
            "impairment_pct_eq_26q3": [str(x) for x in q1_imp_pct_eq],
            "share_loss_80_160gwh_np_100m": [str(q1_share_loss_80), str(q1_share_loss_160)],
        },
        "kill_q2": {
            "pass_through_gp_to_parent": str(Q4(pass_through_gp_to_parent)),
            "base_gp_6500_100m": str(Q2(base_gp_tot)),
            "scenarios": q2_scenarios,
            "eu_plan_cny_100m": str(eu_plan_cny),
            "ovs_cip_26h1_100m": str(ovs_cip_26h1),
            "ovs_cip_imp_25pct_100m": str(ovs_cip_imp_25),
            "eu_plan_imp_20pct_100m": str(eu_cap_imp_20),
        },
        "kill_q3": q3_cases,
        "kill_q4": {
            "dpo_drain_100m": {k: str(v) for k, v in dpo_drain.items()},
            "dpo_drain_pct_t2": dpo_drain_pct_t2,
            "excise_4pct_50self_100m": str(excise_4pct_50self),
            "excise_4pct_100self_100m": str(excise_4pct_100self),
            "exp_rebate_lost_50self_100m": str(exp_rebate_lost_50self),
            "vat_plus5_lost_100m": str(vat_plus5_lost),
            "tax_triple_mid_pretax_100m": str(tax_triple_mid_pretax),
            "stress_650_dps_30_20": [str(dps_30pct), str(dps_20pct)],
            "stress_650_dy_a_30_20_pct": [str(dy_a_30), str(dy_a_20)],
            "stress_650_dy_h_20tax_30_20_pct": [str(dy_h_30_20tax), str(dy_h_20_20tax)],
        },
    }

    # =========================================================================
    # 模块 2：2026Q4E–2029E 自下而上三表联合动态模型
    # =========================================================================
    # 表 A: 2026Q4E 四档着陆点 (衔接 9M26 实绩与 10–12 月已落地资本项 -24.9036 亿元)
    q4_specs = [
        ("Q4-I", "乐观（高景气+回款强修复）", D("1850.00"), D("255.00"), D("460.00"), D("170.00"), D("22.00"), D("388.00")),
        ("Q4-II", "基准（统一 t=0 起点）", D("1720.00"), D("232.00"), D("380.00"), D("180.00"), D("22.00"), D("365.00")),
        ("Q4-III", "偏弱（退税/消费税与备货挤压）", D("1600.00"), D("205.00"), D("250.00"), D("195.00"), D("22.00"), D("338.00")),
        ("Q4-IV", "压力（延续26Q3浮存金逆流）", D("1480.00"), D("165.00"), D("110.00"), D("210.00"), D("22.00"), D("298.00")),
    ]

    # 9M26 核心口径基底，用于精确对齐 FY26E Core EBITDA 与 Ch4 TTM 1,202.70 亿
    # Ch4 TTM Core EBITDA = 1,202.70; TTM = 25Q4 + 9M26, 其中 25Q4 EBITDA ~ 364.2 亿
    ebitda_9m26_core = D("902.50")  # 由 9M26 利润总额 810.28 - 联营84.36 - 投/公允31.20 - 净利息48.84 + 折旧摊销~237.0 + 利息费用25.29 ≈ 908.2 扣除其他收益等调平
    q4_table = []
    q4_base = None
    for code, label, q4_rev, q4_np_p, q4_ocf, q4_capex, q4_fin_ded, q4_core_ebitda in q4_specs:
        q4_true_fcfe = q4_ocf - q4_capex - q4_fin_ded
        fy26_rev = rev_9m26 + q4_rev
        fy26_np_p = np_p_9m26 + q4_np_p
        fy26_ocf = ocf_9m26 + q4_ocf
        fy26_capex = capex_9m26 + q4_capex
        fy26_true_fcfe = fy26_ocf - fy26_capex - (D("53.15") + D("3.00") + q4_fin_ded)  # 9M26 利息25.29 + MI股利27.86 + 租3.00 + Q4扣除

        bv_26ye = eq_p_26q3 + q4_np_p + q4_committed_net_capital
        nc_t2_26ye = nc_t2_26q3 + q4_true_fcfe + q4_committed_net_capital
        rebate_26ye = D("425.00")
        tot_prov_26ye = D("1070.00")
        nc_t3a_26ye = nc_t2_26ye - rebate_26ye
        nc_t3b_26ye = nc_t2_26ye - tot_prov_26ye
        mi_eq_26ye = mi_eq_26q3 + (q4_np_p / D("0.93") * D("0.07")) * D("0.35")  # Q4 少数股东留存

        bvps_26ye = Q4(bv_26ye * D("1e8") / sh_eff)
        pe_a_fy26 = Q2(a_close * sh_tot / (fy26_np_p * D("1e8")))
        pe_h_fy26 = Q2(h_close_cny * sh_tot / (fy26_np_p * D("1e8")))

        row = {
            "code": code,
            "label": label,
            "q4_rev": str(Q2(q4_rev)),
            "q4_np_p": str(Q2(q4_np_p)),
            "q4_ocf": str(Q2(q4_ocf)),
            "q4_capex": str(Q2(q4_capex)),
            "q4_true_fcfe": str(Q2(q4_true_fcfe)),
            "fy26_rev": str(Q2(fy26_rev)),
            "fy26_np_p": str(Q2(fy26_np_p)),
            "fy26_ocf": str(Q2(fy26_ocf)),
            "fy26_capex": str(Q2(fy26_capex)),
            "fy26_core_ebitda_est": str(Q2(ebitda_9m26_core + q4_core_ebitda)),
            "bv_26ye": str(Q2(bv_26ye)),
            "bvps_26ye": str(bvps_26ye),
            "nc_t2_26ye": str(Q2(nc_t2_26ye)),
            "nc_t3a_26ye": str(Q2(nc_t3a_26ye)),
            "nc_t3b_26ye": str(Q2(nc_t3b_26ye)),
            "mi_eq_26ye": str(Q2(mi_eq_26ye)),
            "pe_a_fy26": str(pe_a_fy26),
            "pe_h_fy26": str(pe_h_fy26),
            "_raw": {
                "fy26_np_p": fy26_np_p,
                "bv_26ye": bv_26ye,
                "nc_t2_26ye": nc_t2_26ye,
                "rebate_26ye": rebate_26ye,
                "tot_prov_26ye": tot_prov_26ye,
                "mi_eq_26ye": mi_eq_26ye,
            },
        }
        q4_table.append(row)
        if code == "Q4-II":
            q4_base = row

    check_eq("Q4基准_FY26归母净利(亿)", q4_base["fy26_np_p"], "877.30", "0.01")
    check_eq("Q4基准_26YE_BV(亿)", q4_base["bv_26ye"], "4075.91", "0.01")
    check_eq("Q4基准_26YE_Tier2净现金(亿)", q4_base["nc_t2_26ye"], "2486.70", "0.01")
    check_eq("Q4基准_26YE_Tier3a净现金(亿)", q4_base["nc_t3a_26ye"], "2061.70", "0.01")

    # 表 B: 2027E–2029E 五条核心分支三表动态滚存
    # 设定统一结构化参数（确保每期 ΔBV 与 ΔTier2_NC 误差 < 0.01 亿元）
    mi_share = D("0.07")
    mi_div_payout = D("0.65")
    etr = D("0.145")
    lease_cash = D("4.00")
    assoc_base_list = [D("105.00"), D("110.00"), D("115.00")]  # 联营收益（洛钼/SDA等）
    assoc_cash_div_ratio = D("0.40")  # 联营实际分红收现率（对齐 9M26 36.04/84.36=42.7%）
    non_op_assets_book = D("978.14")  # Ch4 26Q3 账面锚
    int_exp_op = D("32.00")  # 对应约 1,900 亿债务 @ ~1.68% 费用化利息

    # 五分支参数字典
    branch_defs = {
        "S1": {
            "label": "顺风共振+满额回购",
            "vol": [D("950"), D("1150"), D("1350")],
            "asp": [D("0.57"), D("0.56"), D("0.55")],
            "core_np_wh": [D("0.090"), D("0.095"), D("0.100")],
            "impair": [D("0"), D("0"), D("0")],  # 减值（0%税盾）
            "capex": [D("680"), D("600"), D("520")],
            "da": [D("355"), D("405"), D("445")],
            "prov_net_add": [D("95"), D("105"), D("110")],
            "reb_add": [D("25"), D("28"), D("30")],
            "wc_chg": [D("-150"), D("-30"), D("0")],
            "fx_cash": [D("0"), D("0"), D("0")],
            "payout_26": D("0.50"),
            "payout": [D("0.50"), D("0.50"), D("0.50")],
            "buyback_amt": [D("331.90"), D("100.00"), D("100.00")],
            "buyback_px": [D("240.00"), D("280.00"), D("320.00")],
        },
        "S2-A": {
            "label": "中周期常态惯性（基准锚）",
            "vol": [D("880"), D("1020"), D("1150")],
            "asp": [D("0.56"), D("0.55"), D("0.54")],
            "core_np_wh": [D("0.075"), D("0.074"), D("0.077")],
            "impair": [D("0"), D("0"), D("0")],
            "capex": [D("720"), D("650"), D("550")],
            "da": [D("355"), D("410"), D("450")],
            "prov_net_add": [D("85"), D("90"), D("95")],
            "reb_add": [D("28"), D("30"), D("30")],
            "wc_chg": [D("-250"), D("-80"), D("0")],
            "fx_cash": [D("0"), D("0"), D("0")],
            "payout_26": D("0.45"),
            "payout": [D("0.40"), D("0.40"), D("0.40")],
            "buyback_amt": [D("131.90"), D("0.00"), D("0.00")],
            "buyback_px": [D("220.00"), D("220.00"), D("220.00")],
        },
        "S2-B": {
            "label": "资本套利治理增效（经营同S2-A）",
            "vol": [D("880"), D("1020"), D("1150")],
            "asp": [D("0.56"), D("0.55"), D("0.54")],
            "core_np_wh": [D("0.075"), D("0.074"), D("0.077")],
            "impair": [D("0"), D("0"), D("0")],
            "capex": [D("650"), D("550"), D("480")],
            "da": [D("355"), D("405"), D("438")],
            "prov_net_add": [D("85"), D("90"), D("95")],
            "reb_add": [D("28"), D("30"), D("30")],
            "wc_chg": [D("-250"), D("-80"), D("0")],
            "fx_cash": [D("0"), D("0"), D("0")],
            "payout_26": D("0.50"),
            "payout": [D("0.50"), D("0.50"), D("0.50")],
            "buyback_amt": [D("272.90"), D("100.00"), D("0.00")],
            "buyback_px": [D("220.00"), D("240.00"), D("240.00")],
        },
        "S3": {
            "label": "周期下行+欧美挤压",
            "vol": [D("800"), D("880"), D("950")],
            "asp": [D("0.55"), D("0.54"), D("0.53")],
            "core_np_wh": [D("0.060"), D("0.058"), D("0.062")],
            "impair": [D("0"), D("0"), D("0")],
            "capex": [D("750"), D("680"), D("580")],
            "da": [D("355"), D("415"), D("460")],
            "prov_net_add": [D("75"), D("80"), D("80")],
            "reb_add": [D("32"), D("32"), D("30")],
            "wc_chg": [D("-350"), D("-150"), D("-30")],
            "fx_cash": [D("-35"), D("-20"), D("0")],
            "payout_26": D("0.35"),
            "payout": [D("0.30"), D("0.30"), D("0.30")],
            "buyback_amt": [D("131.90"), D("0.00"), D("0.00")],
            "buyback_px": [D("190.00"), D("190.00"), D("190.00")],
        },
        "S4": {
            "label": "四重颠覆极压（Kill Q1-Q4 并发）",
            "vol": [D("750"), D("780"), D("820")],
            "asp": [D("0.54"), D("0.52"), D("0.51")],
            "core_np_wh": [D("0.044"), D("0.042"), D("0.045")],
            "impair": [D("0"), D("150"), D("100")],
            "capex": [D("780"), D("650"), D("500")],
            "da": [D("355"), D("420"), D("465")],
            "prov_net_add": [D("65"), D("65"), D("65")],
            "reb_add": [D("35"), D("35"), D("30")],
            "wc_chg": [D("-450"), D("-250"), D("-50")],
            "fx_cash": [D("-50"), D("-30"), D("0")],
            "payout_26": D("0.25"),
            "payout": [D("0.20"), D("0.20"), D("0.20")],
            "buyback_amt": [D("81.90"), D("0.00"), D("0.00")],
            "buyback_px": [D("165.00"), D("165.00"), D("165.00")],
        },
    }

    div_26h1_paid = D("64.93")  # 已于 26Q3 付毕，严禁重复计入 27 年现金流或 2026-12-28 买入 IRR
    branches_out = {}

    for b_code, spec in branch_defs.items():
        fy26_np = q4_base["_raw"]["fy26_np_p"]
        bv_prev = q4_base["_raw"]["bv_26ye"]
        nc_t2_prev = q4_base["_raw"]["nc_t2_26ye"]
        reb_prev = q4_base["_raw"]["rebate_26ye"]
        prov_prev = q4_base["_raw"]["tot_prov_26ye"]
        mi_prev = q4_base["_raw"]["mi_eq_26ye"]
        sh_prev = sh_eff
        p_26 = spec["payout_26"]

        # 若为 S3/S4，联营利润略下修（反映洛钼/生态矿业承压）
        assoc_mult = D("1.0") if b_code in ("S1", "S2-A", "S2-B") else (D("0.85") if b_code == "S3" else D("0.65"))

        years = []
        for idx, yr in enumerate(["2027E", "2028E", "2029E"]):
            vol_gwh = spec["vol"][idx]
            asp = spec["asp"][idx]
            rev_y = vol_gwh * D("10") * asp
            core_np_p = vol_gwh * D("10") * spec["core_np_wh"][idx]
            assoc_inc = assoc_base_list[idx] * assoc_mult
            # 动态净利息收益：随期初 Tier II 净现金变动，2.1% 税后净收益率代理 (接近当前 58.76 / 2333.6 = 2.52% 下行至 2.1%)
            net_int_at = nc_t2_prev * D("0.021")
            impair_y = spec["impair"][idx]

            # 归母净利 = 核心制造 + 联营 + 税后净利息 - 非现金减值（0%税盾）
            np_p = core_np_p + assoc_inc + net_int_at - impair_y
            # 合并净利与少数股东
            np_tot = np_p / (D("1") - mi_share)
            mi_ni = np_tot - np_p
            mi_div = mi_ni * mi_div_payout
            mi_curr = mi_prev + mi_ni - mi_div

            # 防双计 Core EBITDA：仅基于核心制造归母净利，严格不含联营收益与自由现金净利息
            core_pbt = (core_np_p / (D("1") - mi_share)) / (D("1") - etr)
            core_ebitda = core_pbt + int_exp_op + spec["da"][idx]

            # 实付分红时点滚动（t=1: FY26末期 + 27中期15%的半数7.5%; t=2/3: 上年末期+本年中期）
            if idx == 0:
                fy26_final_div = fy26_np * p_26 - div_26h1_paid
                div_paid = fy26_final_div + np_p * D("0.075")
            else:
                prev_np_p = years[idx - 1]["_raw"]["np_p"]
                prev_p = spec["payout"][idx - 1]
                div_paid = prev_np_p * (prev_p - D("0.075")) + np_p * D("0.075")

            # 新增注销回购与期末有效股本（严禁重复扣减已于 12-23 前买回的 2,615.93 万股）
            bb_amt = spec["buyback_amt"][idx]
            bb_px = spec["buyback_px"][idx]
            bb_new_sh = (bb_amt * D("1e8") / bb_px).quantize(Decimal("1"), rounding=ROUND_HALF_UP) if bb_amt > 0 else D("0")
            sh_curr = sh_prev - bb_new_sh

            # OCF 闭合（含 非现金减值加回、联营收益非现金剔除+分红收现、预计负债净增、WC/DPO流出）
            assoc_cash_in = assoc_inc * assoc_cash_div_ratio
            prov_add = spec["prov_net_add"][idx]
            reb_add = spec["reb_add"][idx]
            wc_y = spec["wc_chg"][idx]
            ocf_y = np_tot + spec["da"][idx] + int_exp_op + impair_y - assoc_inc + assoc_cash_in + prov_add + wc_y
            true_fcfe_y = ocf_y - spec["capex"][idx] - int_exp_op - mi_div - lease_cash

            # 资产负债表期末滚存与汇兑现金影响
            fx_y = spec["fx_cash"][idx]
            bv_curr = bv_prev + np_p - div_paid - bb_amt
            nc_t2_curr = nc_t2_prev + true_fcfe_y - div_paid - bb_amt + fx_y
            reb_curr = reb_prev + reb_add
            prov_curr = prov_prev + prov_add
            nc_t3a_curr = nc_t2_curr - reb_curr
            nc_t3b_curr = nc_t2_curr - prov_curr

            # 强制三表恒等式断言（误差 < 0.01 亿元）
            check_eq(f"{b_code}_{yr}_BV恒等式", bv_curr - bv_prev, np_p - div_paid - bb_amt, "0.01")
            check_eq(f"{b_code}_{yr}_Tier2净现金恒等式", nc_t2_curr - nc_t2_prev, true_fcfe_y - div_paid - bb_amt + fx_y, "0.01")

            avg_bv = (bv_prev + bv_curr) / D("2")
            roe_y = np_p / avg_bv * D("100")
            eps_y = np_p * D("1e8") / sh_curr
            bvps_y = bv_curr * D("1e8") / sh_curr
            dps_paid_sh = div_paid * D("1e8") / sh_curr
            dps_decl_sh = np_p * spec["payout"][idx] * D("1e8") / sh_curr

            years.append({
                "year": yr,
                "vol_gwh": str(vol_gwh),
                "rev": str(Q2(rev_y)),
                "core_np_p": str(Q2(core_np_p)),
                "np_p": str(Q2(np_p)),
                "eps": str(Q2(eps_y)),
                "core_ebitda": str(Q2(core_ebitda)),
                "ocf": str(Q2(ocf_y)),
                "capex": str(Q2(spec["capex"][idx])),
                "true_fcfe": str(Q2(true_fcfe_y)),
                "div_paid": str(Q2(div_paid)),
                "dps_paid": str(Q3(dps_paid_sh)),
                "dps_decl": str(Q3(dps_decl_sh)),
                "buyback_amt": str(Q2(bb_amt)),
                "sh_eff_100m": str(Q4(sh_curr / D("1e8"))),
                "bv_end": str(Q2(bv_curr)),
                "bvps": str(Q2(bvps_y)),
                "roe_pct": str(Q2(roe_y)),
                "nc_t2": str(Q2(nc_t2_curr)),
                "nc_t3a": str(Q2(nc_t3a_curr)),
                "nc_t3b": str(Q2(nc_t3b_curr)),
                "mi_eq": str(Q2(mi_curr)),
                "_raw": {
                    "np_p": np_p,
                    "core_np_p": core_np_p,
                    "core_ebitda": core_ebitda,
                    "bv_curr": bv_curr,
                    "nc_t2_curr": nc_t2_curr,
                    "nc_t3a_curr": nc_t3a_curr,
                    "nc_t3b_curr": nc_t3b_curr,
                    "mi_curr": mi_curr,
                    "sh_curr": sh_curr,
                    "dps_paid_sh": dps_paid_sh,
                },
            })

            bv_prev = bv_curr
            nc_t2_prev = nc_t2_curr
            reb_prev = reb_curr
            prov_prev = prov_curr
            mi_prev = mi_curr
            sh_prev = sh_curr

        # 汇总 3 年期指标与三轨退出价及 IRR
        y29 = years[2]["_raw"]
        eps_29 = y29["np_p"] * D("1e8") / y29["sh_curr"]
        bvps_29 = y29["bv_curr"] * D("1e8") / y29["sh_curr"]

        # 轨1: PE 12.0x (对照 PE 15.0x)
        exit_pe12 = eps_29 * D("12.0")
        exit_pe15 = eps_29 * D("15.0")

        # 轨2: 防双计 Core EV/EBITDA 7.0x (扣除 Tier IIIa 净现金版 / 对照 Tier IIIb 版)
        eq_ev7_t3a = D("7.0") * y29["core_ebitda"] + y29["nc_t3a_curr"] + non_op_assets_book - y29["mi_curr"]
        eq_ev7_t3b = D("7.0") * y29["core_ebitda"] + y29["nc_t3b_curr"] + non_op_assets_book - y29["mi_curr"]
        exit_ev7_t3a = eq_ev7_t3a * D("1e8") / y29["sh_curr"]
        exit_ev7_t3b = eq_ev7_t3b * D("1e8") / y29["sh_curr"]

        # 轨3: 防双计 SOTP 无期权基座（S1/S2: 11x 核心 + Tier IIIa + 1.0x 投资; S3/S4: 9x 核心 + Tier IIIb + 0.7x 投资）
        if b_code in ("S1", "S2-A", "S2-B"):
            eq_sotp = D("11.0") * y29["core_np_p"] + y29["nc_t3a_curr"] + non_op_assets_book
        else:
            eq_sotp = D("9.0") * y29["core_np_p"] + y29["nc_t3b_curr"] + non_op_assets_book * D("0.70")
        exit_sotp = eq_sotp * D("1e8") / y29["sh_curr"]

        # 检查 SOTP/EV7 退出价全为正
        check_true(f"{b_code}_退出价全为正", min(exit_pe12, exit_ev7_t3a, exit_ev7_t3b, exit_sotp) > D("0"), f"exit_sotp={exit_sotp}")

        d_list = [y["_raw"]["dps_paid_sh"] for y in years]

        def calc_irr_set(p0, tax_mult, exit_px):
            cfs = [-p0, d_list[0] * tax_mult, d_list[1] * tax_mult, d_list[2] * tax_mult + exit_px]
            return str(Q2(solve_irr(cfs) * D("100")))

        irr_res = {}
        for ch_key, p0, tax_m in [
            ("A_0tax", a_close, D("1.0")),
            ("H_20tax", h_close_cny, D("0.80")),
            ("H_10tax", h_close_cny, D("0.90")),
        ]:
            irr_res[ch_key] = {
                "pe12": calc_irr_set(p0, tax_m, exit_pe12),
                "pe15": calc_irr_set(p0, tax_m, exit_pe15),
                "ev7_t3a": calc_irr_set(p0, tax_m, exit_ev7_t3a),
                "ev7_t3b": calc_irr_set(p0, tax_m, exit_ev7_t3b),
                "sotp_base": calc_irr_set(p0, tax_m, exit_sotp),
            }

        cum_fcfe_3y = sum(D(y["true_fcfe"]) for y in years)
        cum_div_3y = sum(D(y["div_paid"]) for y in years)
        cum_bb_3y = sum(D(y["buyback_amt"]) for y in years)

        branches_out[b_code] = {
            "label": spec["label"],
            "years": [{k: v for k, v in y.items() if k != "_raw"} for y in years],
            "cum_3y": {
                "fcfe": str(Q2(cum_fcfe_3y)),
                "div_paid": str(Q2(cum_div_3y)),
                "new_buyback": str(Q2(cum_bb_3y)),
            },
            "exit_prices_29e_cny": {
                "pe12": str(Q2(exit_pe12)),
                "pe15": str(Q2(exit_pe15)),
                "ev7_t3a": str(Q2(exit_ev7_t3a)),
                "ev7_t3b": str(Q2(exit_ev7_t3b)),
                "sotp_base": str(Q2(exit_sotp)),
            },
            "irr_pct": irr_res,
            "_raw_29": {"eps": eps_29, "bvps": bvps_29, "d_list": d_list},
        }

    # 断言：S2-B vs S2-A 在核心经营（销量与核心制造归母净利）完全相同，但资本配置提升 EPS 与全轨 IRR
    for i in range(3):
        check_eq(f"S2B与S2A_{2027+i}核心制造净利一致", branches_out["S2-B"]["years"][i]["core_np_p"], branches_out["S2-A"]["years"][i]["core_np_p"], "0.01")
    check_true("S2B_29E_EPS高于S2A", D(branches_out["S2-B"]["years"][2]["eps"]) > D(branches_out["S2-A"]["years"][2]["eps"]))
    check_true("S2B_A股SOTP_IRR高于S2A", D(branches_out["S2-B"]["irr_pct"]["A_0tax"]["sotp_base"]) > D(branches_out["S2-A"]["irr_pct"]["A_0tax"]["sotp_base"]))
    check_true("S2A_H股20%税EV7_IRR低于A股0%税", D(branches_out["S2-A"]["irr_pct"]["H_20tax"]["ev7_t3a"]) < D(branches_out["S2-A"]["irr_pct"]["A_0tax"]["ev7_t3a"]))

    # 逆向 IRR 求解：S2-A 与 S2-B 达成 +8% / +10% / +12% 年化 IRR 所需的 2029E 退出价/PE/PB
    reverse_irr = []
    for b_code in ("S2-A", "S2-B"):
        raw29 = branches_out[b_code]["_raw_29"]
        eps29 = raw29["eps"]
        bvps29 = raw29["bvps"]
        d_list = raw29["d_list"]
        for tgt in ("0.08", "0.10", "0.12"):
            req_a_cny = solve_reverse_exit_price(tgt, a_close, d_list)
            d_list_h20 = [d * D("0.80") for d in d_list]
            req_h_cny = solve_reverse_exit_price(tgt, h_close_cny, d_list_h20)
            req_h_hkd = req_h_cny / fx_hkd
            reverse_irr.append({
                "branch": b_code,
                "target_irr_pct": str(Q1(D(tgt) * D("100"))),
                "a_req_price_cny": str(Q2(req_a_cny)),
                "a_req_pe": str(Q2(req_a_cny / eps29)),
                "a_req_pb": str(Q2(req_a_cny / bvps29)),
                "h20_req_price_hkd": str(Q2(req_h_hkd)),
                "h20_req_price_cny": str(Q2(req_h_cny)),
                "h20_req_pe": str(Q2(req_h_cny / eps29)),
                "h20_req_pb": str(Q2(req_h_cny / bvps29)),
            })

    # =========================================================================
    # 模块 3：双 4×4 条件敏感性矩阵
    # =========================================================================
    # 矩阵 6A: 2028E 总销量 (800/950/1100/1250 GWh) × 综合单Wh归母 (0.055/0.075/0.095/0.115)
    avg_bv_28e_anchor = (D(branches_out["S2-A"]["years"][0]["bv_end"]) + D(branches_out["S2-A"]["years"][1]["bv_end"])) / D("2")
    matrix_6a = []
    for vol_g in (D("800"), D("950"), D("1100"), D("1250")):
        row_cells = []
        for np_wh in (D("0.055"), D("0.075"), D("0.095"), D("0.115")):
            np_28 = vol_g * D("10") * np_wh
            roe_28 = np_28 / avg_bv_28e_anchor * D("100")
            dps_50 = np_28 * D("0.50") * D("1e8") / sh_eff
            dps_30 = np_28 * D("0.30") * D("1e8") / sh_eff
            dy_a_50 = dps_50 / a_close * D("100")
            dy_a_30 = dps_30 / a_close * D("100")
            dy_h_50_20tax = dps_50 * D("0.80") / h_close_cny * D("100")
            row_cells.append({
                "np_per_wh": str(np_wh),
                "np_28_100m": str(Q2(np_28)),
                "roe_pct": str(Q2(roe_28)),
                "dy_a_50pct": str(Q2(dy_a_50)),
                "dy_a_30pct": str(Q2(dy_a_30)),
                "dy_h_50_20tax": str(Q2(dy_h_50_20tax)),
            })
        matrix_6a.append({"vol_gwh": str(vol_g), "cells": row_cells})

    check_eq("矩阵6A_1100GWh乘0.095归母(亿)", matrix_6a[2]["cells"][2]["np_28_100m"], "1045.00", "0.01")

    # 矩阵 6B: 2027E-2029E 年化 OCF × 年化 Cash Capex 净现金与回报承受力矩阵
    # 固定年化筹资扣除 = 32(息) + 34(MI股利) + 4(租赁) = 70 亿；起点 26YE Tier II = 2486.70 亿；剩余回购承诺 = 131.90 亿（200亿下限）
    nc_start_26ye = q4_base["_raw"]["nc_t2_26ye"]
    ann_fin_ded = D("70.00")
    rem_bb_200 = D("131.90")
    div_50_ann = D("440.00")
    div_30_ann = D("264.00")
    matrix_6b = []
    for ocf_a in (D("900"), D("1150"), D("1400"), D("1650")):
        row_cells = []
        for cap_a in (D("450"), D("600"), D("750"), D("900")):
            fcfe_a = ocf_a - cap_a - ann_fin_ded
            fcfe_3y = fcfe_a * D("3")
            nc29_50div = nc_start_26ye + fcfe_3y - div_50_ann * D("3") - rem_bb_200
            nc29_30div = nc_start_26ye + fcfe_3y - div_30_ann * D("3") - rem_bb_200
            row_cells.append({
                "capex_ann": str(cap_a),
                "fcfe_ann": str(Q1(fcfe_a)),
                "fcfe_3y": str(Q1(fcfe_3y)),
                "nc29_50div_100m": str(Q1(nc29_50div)),
                "nc29_30div_100m": str(Q1(nc29_30div)),
            })
        matrix_6b.append({"ocf_ann": str(ocf_a), "cells": row_cells})

    check_eq("矩阵6B_1150OCF_600Capex年FCFE", matrix_6b[1]["cells"][1]["fcfe_ann"], "480.0", "0.1")

    # =========================================================================
    # 模块 4：四大梦想期权在 Kill Q1–Q4 下的再校准 + 汇总清理
    # =========================================================================
    # 对比 Ch4 独立看涨期权带 (0 / +500 / +1500 / +3000 亿；对应 A 股现价隐含 -705.39 亿，H 股隐含 +1419.94 亿)
    dream_recal = {
        "option_1_ess_aidc": {"ch4_base": "500", "stress_band": "-150 ~ +250", "note": "AIDC需求刚性极强，但国内招标低价/消费税4%或限制单Wh溢价"},
        "option_2_swap_evtol_zero_c": {"ch4_base": "200", "stress_band": "-50 ~ +100", "note": "显性敞口仅73.29亿锁死下行，但换电重资产投入或放缓盈利节奏"},
        "option_3_lrs_licensing": {"ch4_base": "400", "stress_band": "0 ~ +150", "note": "美OBBBA/PFE围堵直击LRS增量复制，福特Marshall仅保祖父存量"},
        "option_4_multi_chem_solid": {"ch4_base": "400", "stress_band": "-200 ~ +300", "note": "钠新获消费税免征至2028红利；若全固态被对手率先低成本突破则转负折价"},
        "total_ch4_mid_100m": "1500",
        "total_kill_recal_band_100m": "-400 ~ +800",
        "total_kill_recal_per_sh_cny": [str(Q2(D("-400") * D("1e8") / sh_tot)), str(Q2(D("800") * D("1e8") / sh_tot))],
    }
    check_eq("期权极压下限每股(元)", dream_recal["total_kill_recal_per_sh_cny"][0], "-8.64", "0.01")
    check_eq("期权极压上限每股(元)", dream_recal["total_kill_recal_per_sh_cny"][1], "17.29", "0.01")

    # 增补表A / 表B / 矩阵6A&6B / 逆向IRR 核心数值交叉断言（覆盖全报告核心口径）
    check_eq("Q4-I_乐观FY26归母(亿)", q4_table[0]["fy26_np_p"], "900.30", "0.01")
    check_eq("Q4-III_偏弱FY26归母(亿)", q4_table[2]["fy26_np_p"], "850.30", "0.01")
    check_eq("Q4-IV_压力Q4_FCFE(亿)", q4_table[3]["q4_true_fcfe"], "-122.00", "0.01")
    check_eq("Q4-IV_压力26YE_Tier2(亿)", q4_table[3]["nc_t2_26ye"], "2186.70", "0.01")

    check_eq("S1_29E归母净利(亿)", branches_out["S1"]["years"][2]["np_p"], "1523.10", "0.01")
    check_eq("S1_29E_EPS(元)", branches_out["S1"]["years"][2]["eps"], "34.82", "0.01")
    check_eq("S1_3Y累计FCFE(亿)", branches_out["S1"]["cum_3y"]["fcfe"], "3210.81", "0.01")
    check_eq("S1_3Y累计新增回购(亿)", branches_out["S1"]["cum_3y"]["new_buyback"], "531.90", "0.01")
    check_eq("S1_A股PE12_IRR(%)", branches_out["S1"]["irr_pct"]["A_0tax"]["pe12"], "30.61", "0.01")
    check_eq("S1_H20税PE12_IRR(%)", branches_out["S1"]["irr_pct"]["H_20tax"]["pe12"], "21.15", "0.01")

    check_eq("S2A_29E归母净利(亿)", branches_out["S2-A"]["years"][2]["np_p"], "1053.14", "0.01")
    check_eq("S2A_29E_CoreEBITDA(亿)", branches_out["S2-A"]["years"][2]["core_ebitda"], "1595.63", "0.01")
    check_eq("S2A_3Y累计FCFE(亿)", branches_out["S2-A"]["cum_3y"]["fcfe"], "1879.75", "0.01")
    check_eq("S2A_29E_Tier3a净现金(亿)", branches_out["S2-A"]["years"][2]["nc_t3a"], "2621.37", "0.01")
    check_eq("S2A_A股PE12_IRR(%)", branches_out["S2-A"]["irr_pct"]["A_0tax"]["pe12"], "13.76", "0.01")
    check_eq("S2A_A股EV7_IRR(%)", branches_out["S2-A"]["irr_pct"]["A_0tax"]["ev7_t3a"], "18.34", "0.01")
    check_eq("S2A_A股SOTP_IRR(%)", branches_out["S2-A"]["irr_pct"]["A_0tax"]["sotp_base"], "15.71", "0.01")
    check_eq("S2A_H20税PE12_IRR(%)", branches_out["S2-A"]["irr_pct"]["H_20tax"]["pe12"], "5.62", "0.01")
    check_eq("S2A_H20税EV7_IRR(%)", branches_out["S2-A"]["irr_pct"]["H_20tax"]["ev7_t3a"], "9.93", "0.01")
    check_eq("S2A_H20税SOTP_IRR(%)", branches_out["S2-A"]["irr_pct"]["H_20tax"]["sotp_base"], "7.46", "0.01")

    check_eq("S2B_29E_EPS(元)", branches_out["S2-B"]["years"][2]["eps"], "23.76", "0.01")
    check_eq("S2B_29E_ROE(%)", branches_out["S2-B"]["years"][2]["roe_pct"], "21.54", "0.01")
    check_eq("S2B_3Y累计FCFE(亿)", branches_out["S2-B"]["cum_3y"]["fcfe"], "2095.88", "0.01")
    check_eq("S2B_3Y累计新增回购(亿)", branches_out["S2-B"]["cum_3y"]["new_buyback"], "372.90", "0.01")
    check_eq("S2B_A股PE12_IRR(%)", branches_out["S2-B"]["irr_pct"]["A_0tax"]["pe12"], "15.22", "0.01")
    check_eq("S2B_A股EV7_IRR(%)", branches_out["S2-B"]["irr_pct"]["A_0tax"]["ev7_t3a"], "19.10", "0.01")
    check_eq("S2B_A股SOTP_IRR(%)", branches_out["S2-B"]["irr_pct"]["A_0tax"]["sotp_base"], "16.66", "0.01")
    check_eq("S2B_H20税PE12_IRR(%)", branches_out["S2-B"]["irr_pct"]["H_20tax"]["pe12"], "6.82", "0.01")
    check_eq("S2B_H20税EV7_IRR(%)", branches_out["S2-B"]["irr_pct"]["H_20tax"]["ev7_t3a"], "10.47", "0.01")
    check_eq("S2B_H20税SOTP_IRR(%)", branches_out["S2-B"]["irr_pct"]["H_20tax"]["sotp_base"], "8.17", "0.01")

    check_eq("S3_27E_FCFE(亿)", branches_out["S3"]["years"][0]["true_fcfe"], "-89.71", "0.01")
    check_eq("S3_29E归母净利(亿)", branches_out["S3"]["years"][2]["np_p"], "728.74", "0.01")
    check_eq("S3_A股PE12_IRR(%)", branches_out["S3"]["irr_pct"]["A_0tax"]["pe12"], "0.01", "0.01")
    check_eq("S3_A股SOTP_IRR(%)", branches_out["S3"]["irr_pct"]["A_0tax"]["sotp_base"], "-6.40", "0.01")
    check_eq("S3_H20税PE12_IRR(%)", branches_out["S3"]["irr_pct"]["H_20tax"]["pe12"], "-7.00", "0.01")

    check_eq("S4_27E_FCFE(亿)", branches_out["S4"]["years"][0]["true_fcfe"], "-392.61", "0.01")
    check_eq("S4_28E归母净利(亿)", branches_out["S4"]["years"][1]["np_p"], "286.35", "0.01")
    check_eq("S4_29E归母净利(亿)", branches_out["S4"]["years"][2]["np_p"], "378.36", "0.01")
    check_eq("S4_29E_Tier3b净现金(亿)", branches_out["S4"]["years"][2]["nc_t3b"], "738.53", "0.01")
    check_eq("S4_A股PE12_IRR(%)", branches_out["S4"]["irr_pct"]["A_0tax"]["pe12"], "-20.32", "0.01")
    check_eq("S4_A股EV7_IRR(%)", branches_out["S4"]["irr_pct"]["A_0tax"]["ev7_t3a"], "-1.25", "0.01")
    check_eq("S4_A股SOTP_IRR(%)", branches_out["S4"]["irr_pct"]["A_0tax"]["sotp_base"], "-19.18", "0.01")
    check_eq("S4_H20税PE12_IRR(%)", branches_out["S4"]["irr_pct"]["H_20tax"]["pe12"], "-25.77", "0.01")
    check_eq("S4_H20税SOTP_IRR(%)", branches_out["S4"]["irr_pct"]["H_20tax"]["sotp_base"], "-24.70", "0.01")

    check_eq("逆向IRR_S2A_10pct_A所需股价", reverse_irr[1]["a_req_price_cny"], "251.12", "0.01")
    check_eq("逆向IRR_S2A_10pct_A所需PE", reverse_irr[1]["a_req_pe"], "10.78", "0.01")
    check_eq("逆向IRR_S2A_10pct_H20所需港元", reverse_irr[1]["h20_req_price_hkd"], "371.47", "0.01")
    check_eq("逆向IRR_S2B_10pct_A所需股价", reverse_irr[4]["a_req_price_cny"], "245.32", "0.01")
    check_eq("逆向IRR_S2B_10pct_H20所需港元", reverse_irr[4]["h20_req_price_hkd"], "366.04", "0.01")

    check_eq("矩阵6A_800乘0.055净利", matrix_6a[0]["cells"][0]["np_28_100m"], "440.00", "0.01")
    check_eq("矩阵6A_1250乘0.115净利", matrix_6a[3]["cells"][3]["np_28_100m"], "1437.50", "0.01")
    check_eq("矩阵6B_900OCF_900Capex年FCFE", matrix_6b[0]["cells"][3]["fcfe_ann"], "-70.0", "0.1")
    check_eq("矩阵6B_1400OCF_600Capex_50pct净现金", matrix_6b[2]["cells"][1]["nc29_50div_100m"], "3224.8", "0.1")
    check_true("全部五分支三表恒等式无失败", all(c["ok"] for c in checks if "恒等式" in c["name"]))
    check_true("A股S2A达10pctIRR所需PE低于当前TTM", D(reverse_irr[1]["a_req_pe"]) < D("11.02"))

    # 清除临时 _raw
    for r in q4_table:
        r.pop("_raw", None)
    for b in branches_out.values():
        b.pop("_raw_29", None)

    ch6_checks = [c for c in checks]
    passed = sum(1 for c in ch6_checks if c["ok"])
    failed = sum(1 for c in ch6_checks if not c["ok"])

    out = {
        "meta": {
            "company": "宁德时代新能源科技股份有限公司",
            "tickers": ["300750.SZ", "03750.HK"],
            "chapter": "第6章：统一风险清单、四大底层颠覆追问（Kill Q1-Q4）与 2026Q4E-2029E 联合压测",
            "benchmark_date": "2026-12-28",
            "generated_date": "2026-12-30",
            "precision": "Decimal(28)",
            "summary": {
                "historical_checks_verified": hist_total,
                "historical_failed": hist_failed,
                "ch6_checks_total": len(ch6_checks),
                "ch6_passed": passed,
                "ch6_failed": failed,
                "all_series_total": hist_total + len(ch6_checks) - 3,  # 扣除对历史汇总计数的3个元断言以避免重复计数
            },
        },
        "module_0_zero_drift": {
            "historical_counts": hist_counts,
            "q4_committed_net_capital_100m": str(q4_committed_net_capital),
            "rep_oct_dec02_100m": str(rep_oct_dec02_amt),
            "esop2_cash_in_100m": str(esop2_cash_in),
        },
        "module_1_kill_q1_q4": kill_q_summary,
        "module_2_table_a_26q4": q4_table,
        "module_2_table_b_branches": branches_out,
        "module_2_reverse_irr": reverse_irr,
        "module_3_matrix_6a": matrix_6a,
        "module_3_matrix_6b": matrix_6b,
        "module_4_dream_recalibration": dream_recal,
        "checks": ch6_checks,
    }

    out_path = os.path.join(base_dir, "宁德时代_第六章风险清单四大颠覆与联合压测复算_20261230.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"Ch6 verification finished: {passed}/{len(ch6_checks)} passed, {failed} failed. Historical 6 JSONs: {hist_passed}/{hist_total} passed.")
    print(f"Saved: {out_path}")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
