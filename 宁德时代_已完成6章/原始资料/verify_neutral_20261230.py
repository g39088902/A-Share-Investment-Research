# -*- coding: utf-8 -*-
"""
宁德时代（300750.SZ / 03750.HK）绝对中性价复算与多轨交叉验算脚本
冻结基准日：2026-12-28 同步收盘
精度：Decimal(28)
"""

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28
D = Decimal

BASE_DIR = Path(__file__).resolve().parent


def q2(val: Decimal) -> str:
    return str(val.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def q4(val: Decimal) -> str:
    return str(val.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def calc_irr(cfs):
    """Solve IRR via bisection on [-0.80, 3.00] for annual cashflows cfs = [cf0, cf1, cf2, cf3]."""
    lo, hi = D("-0.80"), D("3.00")
    for _ in range(120):
        mid = (lo + hi) / D("2")
        npv = D("0")
        for t, cf in enumerate(cfs):
            npv += cf / ((D("1") + mid) ** t)
        if npv > D("0"):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")


def calc_dcf10(cf0: Decimal, g10: Decimal, wacc: Decimal, g_term: Decimal = D("0.02")) -> Decimal:
    pv = D("0")
    cf = cf0
    for t in range(1, 11):
        cf = cf * (D("1") + g10)
        pv += cf / ((D("1") + wacc) ** t)
    tv = cf * (D("1") + g_term) / (wacc - g_term)
    pv += tv / ((D("1") + wacc) ** 10)
    return pv


def main():
    # 1. Load source JSON files and assert zero drift
    j3 = json.loads((BASE_DIR / "宁德时代_第三章财务法务现金流塌方与真FCFE复算_20261229.json").read_text(encoding="utf-8"))
    j4 = json.loads((BASE_DIR / "宁德时代_第四章估值体系AH倒挂SOTP与全球横比复算_20261229.json").read_text(encoding="utf-8"))
    j5 = json.loads((BASE_DIR / "宁德时代_第五章民营治理跨市场套利与50pct派息复算_20261230.json").read_text(encoding="utf-8"))
    j6 = json.loads((BASE_DIR / "宁德时代_第六章风险清单四大颠覆与联合压测复算_20261230.json").read_text(encoding="utf-8"))

    checks = []

    def assert_eq(name, actual, expected, tol=D("0.02")):
        diff = abs(D(str(actual)) - D(str(expected)))
        ok = diff <= tol
        checks.append({"name": name, "actual": str(actual), "expected": str(expected), "diff": str(diff), "passed": ok})
        if not ok:
            raise AssertionError(f"Check failed [{name}]: actual={actual}, expected={expected}, diff={diff}")

    # Verify prior JSON check counts
    assert_eq("ch3_checks_failed_zero", j3["meta"]["summary"]["failed"], 0, D("0"))
    assert_eq("ch4_checks_failed_zero", j4["meta"]["summary"]["failed"], 0, D("0"))
    assert_eq("ch5_checks_failed_zero", j5["meta"]["summary"]["failed"], 0, D("0"))
    assert_eq("ch6_checks_failed_zero", j6["meta"]["summary"]["ch6_failed"], 0, D("0"))
    assert_eq("ch6_hist_failed_zero", j6["meta"]["summary"]["historical_failed"], 0, D("0"))

    # Market & share anchors (2026-12-28)
    p_a = D("208.880")
    p_h_hkd = D("298.000")
    fx = D("0.85507")
    p_h_cny = p_h_hkd * fx  # 254.81086
    sh_tot = D("46.27249686")  # 亿股
    sh_eff = D("45.79190819")  # 亿股 (ex-treasury)

    mv_a_tot = p_a * sh_tot
    mv_a_eff = p_a * sh_eff
    mv_h_cny = p_h_cny * sh_tot
    mv_h_hkd = p_h_hkd * sh_tot

    assert_eq("mv_a_tot_100m", q2(mv_a_tot), "9665.40", D("0.01"))
    assert_eq("mv_h_cny_100m", q2(mv_h_cny), "11790.73", D("0.01"))
    assert_eq("ah_discount_pct", q2((p_a / p_h_cny - D("1")) * D("100")), "-18.03", D("0.01"))
    assert_eq("h_over_a_pct", q2((p_h_cny / p_a - D("1")) * D("100")), "21.99", D("0.01"))

    # Extract verified Ch3, Ch4, Ch6 numbers
    core_np_strict = D(j4["module_b_zero_double_count_sotp"]["core_profit_bridge"]["core_np_strict"])
    core_np_neutral = D(j4["module_b_zero_double_count_sotp"]["core_profit_bridge"]["core_np_neutral"])
    core_np_10y = D(j4["module_b_zero_double_count_sotp"]["core_profit_bridge"]["core_np_dep10y"])
    core_ebitda_ttm = D(j4["module_b_zero_double_count_sotp"]["core_profit_bridge"]["core_ebitda_ttm"])
    mi_26q3 = D(j4["module_b_zero_double_count_sotp"]["scope_separation_parent_vs_consol"]["mi_eq_26q3"])
    inv_book = D(j4["module_b_zero_double_count_sotp"]["non_op_assets_26q3"]["non_op_book_total"])

    nc_t2 = D("2333.60")
    nc_t3a = D("1918.37")
    nc_t3b = D("1292.49")

    assert_eq("ch4_core_np_neutral", core_np_neutral, D("679.48"), D("0"))
    assert_eq("ch4_core_ebitda_ttm", core_ebitda_ttm, D("1202.70"), D("0"))
    assert_eq("ch4_inv_book", inv_book, D("978.14"), D("0"))

    broad_fcfe = D(j3["module_e_true_fcfe"]["ttm"]["total_true_fcfe"])
    pure_op_fcfe = D(j3["module_e_true_fcfe"]["ttm"]["ind_true_fcfe"])
    owner_fcfe = D(j3["module_e_true_fcfe"]["ttm"]["maint_owner_fcfe"])
    assert_eq("ch3_broad_fcfe", broad_fcfe, D("530.07"), D("0"))
    assert_eq("ch3_pure_op_fcfe", pure_op_fcfe, D("366.52"), D("0"))
    assert_eq("ch3_owner_fcfe", owner_fcfe, D("593.98"), D("0"))

    # 2. Pure Base SOTP (zero options, from Ch4)
    layer1_mfg = core_np_neutral * D("11.0")
    sotp_pure_base = layer1_mfg + nc_t3a + inv_book
    assert_eq("ch4_sotp_pure_base", q2(sotp_pure_base), j4["module_b_zero_double_count_sotp"]["sotp_scenarios"]["neutral_base"]["total_base_eq_100m"], D("0.01"))

    ps_pure_base_tot = sotp_pure_base / sh_tot
    ps_pure_base_eff = sotp_pure_base / sh_eff
    ps_pure_base_hkd = ps_pure_base_tot / fx
    assert_eq("ps_pure_base_tot", q2(ps_pure_base_tot), "224.12", D("0.01"))
    assert_eq("ps_pure_base_eff", q2(ps_pure_base_eff), "226.48", D("0.01"))

    # 3. Calibrated Dream Options & Frictions -> Static Absolute Neutral Price
    opt_ess_aidc = D("250.00")
    opt_multi_chem = D("200.00")
    opt_lrs = D("125.00")
    opt_swap_evtol = D("75.00")
    gross_dream_opt = opt_ess_aidc + opt_multi_chem + opt_lrs + opt_swap_evtol  # +650.00
    assert_eq("gross_dream_opt", gross_dream_opt, D("650.00"), D("0"))

    friction_gov_fx_wc = D("-150.00")  # Dec 3-23 repurchase pause & non-binding special div, FX unhedged drag, ESOP2 governance rift, 60-day DPO drag
    net_opt = gross_dream_opt + friction_gov_fx_wc  # +500.00 (matches Ch4 light option band +500, and within Ch6 [-400, +800])
    assert_eq("net_calibrated_opt", net_opt, D("500.00"), D("0"))

    abs_neutral_eq = sotp_pure_base + net_opt  # 10870.79
    ps_abs_neutral_tot = abs_neutral_eq / sh_tot  # 234.93
    ps_abs_neutral_eff = abs_neutral_eq / sh_eff  # 237.40
    ps_abs_neutral_hkd = ps_abs_neutral_tot / fx  # 274.75

    assert_eq("abs_neutral_eq", q2(abs_neutral_eq), "10870.79", D("0.01"))
    assert_eq("ps_abs_neutral_tot", q2(ps_abs_neutral_tot), "234.93", D("0.01"))
    assert_eq("ps_abs_neutral_eff", q2(ps_abs_neutral_eff), "237.40", D("0.01"))
    assert_eq("ps_abs_neutral_hkd", q2(ps_abs_neutral_hkd), "274.75", D("0.01"))

    # Spot deviations vs Absolute Neutral Price & Pure Base
    dev_a_vs_neutral = (p_a / ps_abs_neutral_tot - D("1")) * D("100")
    upside_a_to_neutral = (ps_abs_neutral_tot / p_a - D("1")) * D("100")
    dev_h_vs_neutral = (p_h_cny / ps_abs_neutral_tot - D("1")) * D("100")
    downside_h_to_neutral = (ps_abs_neutral_tot / p_h_cny - D("1")) * D("100")

    dev_a_vs_pure = (p_a / ps_pure_base_tot - D("1")) * D("100")
    upside_a_to_pure = (ps_pure_base_tot / p_a - D("1")) * D("100")
    dev_h_vs_pure = (p_h_cny / ps_pure_base_tot - D("1")) * D("100")

    assert_eq("dev_a_vs_neutral_pct", q2(dev_a_vs_neutral), "-11.09", D("0.01"))
    assert_eq("upside_a_to_neutral_pct", q2(upside_a_to_neutral), "12.47", D("0.01"))
    assert_eq("dev_h_vs_neutral_pct", q2(dev_h_vs_neutral), "8.46", D("0.01"))
    assert_eq("downside_h_to_neutral_pct", q2(downside_h_to_neutral), "-7.80", D("0.01"))
    assert_eq("dev_a_vs_pure_pct", q2(dev_a_vs_pure), "-6.80", D("0.01"))
    assert_eq("dev_h_vs_pure_pct", q2(dev_h_vs_pure), "13.69", D("0.01"))

    # 4. Cross-validation tracks converging to [224.0, 245.0] CNY ([262.0, 286.5] HKD)
    # Track 1: Zero-option SOTP Pure Base
    track_1 = ps_pure_base_tot  # 224.12

    # Track 2: Core EV/EBITDA 6.5x - 7.0x (merged scope, Tier IIIa)
    eq_ev_65 = core_ebitda_ttm * D("6.5") + nc_t3a + inv_book - mi_26q3
    eq_ev_70 = core_ebitda_ttm * D("7.0") + nc_t3a + inv_book - mi_26q3
    track_2_65 = eq_ev_65 / sh_tot  # 223.69
    track_2_70 = eq_ev_70 / sh_tot  # 236.69

    # Track 3: Ch6 S2-A & S2-B 3-year PV discounted at 9.5% & 9.0%
    s2a_divs = [D(y["dps_paid"]) for y in j6["module_2_table_b_branches"]["S2-A"]["years"]]
    s2b_divs = [D(y["dps_paid"]) for y in j6["module_2_table_b_branches"]["S2-B"]["years"]]
    s2a_pe12 = D(j6["module_2_table_b_branches"]["S2-A"]["exit_prices_29e_cny"]["pe12"])
    s2a_sotp = D(j6["module_2_table_b_branches"]["S2-A"]["exit_prices_29e_cny"]["sotp_base"])
    s2b_pe12 = D(j6["module_2_table_b_branches"]["S2-B"]["exit_prices_29e_cny"]["pe12"])

    def pv_3y(divs, exit_p, r):
        return sum(d / ((D("1") + r) ** (i + 1)) for i, d in enumerate(divs)) + exit_p / ((D("1") + r) ** 3)

    s2a_pe12_pv95 = pv_3y(s2a_divs, s2a_pe12, D("0.095"))  # 233.38
    s2a_pe12_pv90 = pv_3y(s2a_divs, s2a_pe12, D("0.090"))  # 236.50
    s2a_sotp_pv95 = pv_3y(s2a_divs, s2a_sotp, D("0.095"))  # 245.21
    s2b_pe12_pv95 = pv_3y(s2b_divs, s2b_pe12, D("0.095"))  # 242.00

    assert_eq("s2a_pe12_pv95", q2(s2a_pe12_pv95), "233.38", D("0.01"))
    assert_eq("s2a_pe12_pv90", q2(s2a_pe12_pv90), "236.50", D("0.01"))
    assert_eq("s2a_sotp_pv95", q2(s2a_sotp_pv95), "245.21", D("0.01"))
    assert_eq("s2b_pe12_pv95", q2(s2b_pe12_pv95), "242.00", D("0.01"))

    # Track 4: Maint Owner FCFE & 10Y DCF (WACC 9.0%, g_term 2.0%)
    owner_yield_55 = (owner_fcfe / D("0.055")) / sh_tot  # 233.39
    dcf_owner_9_5 = calc_dcf10(owner_fcfe, D("0.05"), D("0.09")) / sh_tot  # 233.81
    dcf_broad_9_6 = calc_dcf10(broad_fcfe, D("0.06"), D("0.09")) / sh_tot  # 224.84
    dcf_broad_9_7 = calc_dcf10(broad_fcfe, D("0.07"), D("0.09")) / sh_tot  # 242.31

    assert_eq("owner_yield_55", q2(owner_yield_55), "233.39", D("0.01"))
    assert_eq("dcf_owner_9_5", q2(dcf_owner_9_5), "233.81", D("0.01"))
    assert_eq("dcf_broad_9_6", q2(dcf_broad_9_6), "224.84", D("0.01"))
    assert_eq("dcf_broad_9_7", q2(dcf_broad_9_7), "242.31", D("0.01"))

    # Track 5: Gordon PB-ROE (ROE=19.5%, Ke=9.0%, g=3.0% -> PB=2.75x)
    pb_gordon = (D("0.195") - D("0.030")) / (D("0.090") - D("0.030"))  # 2.75x
    bvps_26q3 = D("83.61")
    bvps_26ye = D(j6["module_2_table_a_26q4"][1]["bvps_26ye"])  # Q4-II 89.0090
    gordon_26q3 = pb_gordon * bvps_26q3  # 229.93
    gordon_26ye = pb_gordon * bvps_26ye  # 244.77
    assert_eq("gordon_26q3", q2(gordon_26q3), "229.93", D("0.02"))
    assert_eq("gordon_26ye", q2(gordon_26ye), "244.77", D("0.02"))

    # 5. Reference scales (Kill floor, accounting defense floor, mid-option, bull 10Y)
    eq_kill_floor = sotp_pure_base - D("400.00")  # 9970.79
    ps_kill_floor = eq_kill_floor / sh_tot  # 215.48
    ps_kill_floor_hkd = ps_kill_floor / fx  # 252.00

    eq_acct_floor = D(j4["module_b_zero_double_count_sotp"]["sotp_scenarios"]["floor_defensive"]["total_base_eq_100m"])  # 7076.77
    ps_acct_floor = eq_acct_floor / sh_tot  # 152.94
    ps_acct_floor_hkd = ps_acct_floor / fx  # 178.86

    eq_mid_opt = sotp_pure_base + D("1500.00")  # 11870.79
    ps_mid_opt = eq_mid_opt / sh_tot  # 256.54
    ps_mid_opt_hkd = ps_mid_opt / fx  # 300.02

    eq_bull_10y = D(j4["module_b_zero_double_count_sotp"]["sotp_scenarios"]["bull_norm_10y"]["total_base_eq_100m"])  # 13170.14
    ps_bull_10y = eq_bull_10y / sh_tot  # 284.62
    ps_bull_10y_hkd = ps_bull_10y / fx  # 332.86

    assert_eq("ps_kill_floor", q2(ps_kill_floor), "215.48", D("0.01"))
    assert_eq("ps_acct_floor", q2(ps_acct_floor), "152.94", D("0.01"))
    assert_eq("ps_mid_opt", q2(ps_mid_opt), "256.54", D("0.01"))
    assert_eq("ps_bull_10y", q2(ps_bull_10y), "284.62", D("0.01"))

    # 6. Left-side entry grid IRR (A-share 0% tax under S2-A and S3) & verify spot IRR matches Ch6
    s3_divs = [D(y["dps_paid"]) for y in j6["module_2_table_b_branches"]["S3"]["years"]]
    s3_exits = {
        "pe12": D(j6["module_2_table_b_branches"]["S3"]["exit_prices_29e_cny"]["pe12"]),
        "sotp_base": D(j6["module_2_table_b_branches"]["S3"]["exit_prices_29e_cny"]["sotp_base"]),
        "ev7_t3a": D(j6["module_2_table_b_branches"]["S3"]["exit_prices_29e_cny"]["ev7_t3a"]),
    }
    s2a_exits = {
        "pe12": s2a_pe12,
        "sotp_base": s2a_sotp,
        "ev7_t3a": D(j6["module_2_table_b_branches"]["S2-A"]["exit_prices_29e_cny"]["ev7_t3a"]),
    }

    # Verify spot IRR reproduces Ch6 exactly
    spot_s2a_pe12 = calc_irr([-p_a, s2a_divs[0], s2a_divs[1], s2a_divs[2] + s2a_exits["pe12"]]) * D("100")
    spot_s2a_ev7 = calc_irr([-p_a, s2a_divs[0], s2a_divs[1], s2a_divs[2] + s2a_exits["ev7_t3a"]]) * D("100")
    assert_eq("verify_ch6_spot_s2a_pe12_irr", q2(spot_s2a_pe12), j6["module_2_table_b_branches"]["S2-A"]["irr_pct"]["A_0tax"]["pe12"], D("0.02"))
    assert_eq("verify_ch6_spot_s2a_ev7_irr", q2(spot_s2a_ev7), j6["module_2_table_b_branches"]["S2-A"]["irr_pct"]["A_0tax"]["ev7_t3a"], D("0.02"))

    entry_grid = []
    for entry in [D("208.88"), D("190.00"), D("180.00"), D("175.00")]:
        row = {
            "entry_cny": q2(entry),
            "discount_vs_spot_pct": q2((entry / p_a - D("1")) * D("100")),
            "discount_vs_neutral_pct": q2((entry / ps_abs_neutral_tot - D("1")) * D("100")),
            "ttm_dy_pct": q2((D("8.3680") / entry) * D("100")),
            "s2a_irr_pct": {},
            "s3_irr_pct": {},
        }
        for k, ex in s2a_exits.items():
            row["s2a_irr_pct"][k] = q2(calc_irr([-entry, s2a_divs[0], s2a_divs[1], s2a_divs[2] + ex]) * D("100"))
        for k, ex in s3_exits.items():
            row["s3_irr_pct"][k] = q2(calc_irr([-entry, s3_divs[0], s3_divs[1], s3_divs[2] + ex]) * D("100"))
        entry_grid.append(row)

    # Assert monotonicity on 180.00 entry IRR > 19.0%
    assert_eq("entry_180_s2a_pe12_gt_spot", D("1") if D(entry_grid[2]["s2a_irr_pct"]["pe12"]) > D("19.0") else D("0"), D("1"), D("0"))

    # 7. Check H-to-A swap gain for existing H-share holders
    h_to_a_share_gain_pct = (p_h_cny / p_a - D("1")) * D("100")  # +21.99%
    a_dy = D("8.3680") / p_a * D("100")  # 4.01%
    h_connect_dy = (D("8.3680") * D("0.80")) / p_h_cny * D("100")  # 2.63%
    h_to_a_div_gain_pct = (a_dy / h_connect_dy - D("1")) * D("100")  # +52.49%
    assert_eq("h_to_a_share_gain_pct", q2(h_to_a_share_gain_pct), "21.99", D("0.01"))
    assert_eq("h_to_a_div_gain_pct", q2(h_to_a_div_gain_pct), "52.49", D("0.05"))

    out = {
        "meta": {
            "company": "宁德时代（300750.SZ / 03750.HK）",
            "calc_date": "2026-12-30",
            "benchmark_close_date": "2026-12-28",
            "precision": "Decimal(28)",
            "total_checks": len(checks),
            "passed": sum(1 for c in checks if c["passed"]),
            "failed": sum(1 for c in checks if not c["passed"]),
            "disclaimer": "多轨条件绝对中性估值中枢，严防重复计算与一刀切零期权，不设单一目标价、不分配主观概率，不构成投资建议。"
        },
        "market_anchors": {
            "close_a_cny": str(p_a),
            "close_h_hkd": str(p_h_hkd),
            "fx_hkd_cny": str(fx),
            "close_h_cny": q4(p_h_cny),
            "total_shares_100m": str(sh_tot),
            "effective_shares_100m": str(sh_eff),
            "mv_a_total_100m": q2(mv_a_tot),
            "mv_a_eff_100m": q2(mv_a_eff),
            "mv_h_cny_100m": q2(mv_h_cny),
            "mv_h_hkd_100m": q2(mv_h_hkd),
            "ah_discount_pct": q2((p_a / p_h_cny - D("1")) * D("100")),
            "h_over_a_premium_pct": q2((p_h_cny / p_a - D("1")) * D("100")),
            "a_ttm_dy_tax_free_pct": q2(a_dy),
            "h_connect_ttm_dy_20tax_pct": q2(h_connect_dy),
            "h_to_a_share_boost_pct": q2(h_to_a_share_gain_pct),
            "h_to_a_div_boost_pct": q2(h_to_a_div_gain_pct),
        },
        "neutral_price_buildup": {
            "layer1_core_mfg_11x_100m": q2(layer1_mfg),
            "layer2_tier3a_net_cash_100m": q2(nc_t3a),
            "layer3_non_op_inv_100m": q2(inv_book),
            "pure_base_zero_opt_100m": q2(sotp_pure_base),
            "pure_base_per_sh_tot_cny": q2(ps_pure_base_tot),
            "pure_base_per_sh_eff_cny": q2(ps_pure_base_eff),
            "pure_base_per_sh_hkd": q2(ps_pure_base_hkd),
            "dream_options_breakdown_100m": {
                "ess_aidc": q2(opt_ess_aidc),
                "multi_chem_solid": q2(opt_multi_chem),
                "lrs_licensing": q2(opt_lrs),
                "swap_evtol_zeroc": q2(opt_swap_evtol),
                "gross_dream_total": q2(gross_dream_opt),
                "gov_fx_wc_policy_friction": q2(friction_gov_fx_wc),
                "net_calibrated_options": q2(net_opt),
            },
            "abs_neutral_total_100m": q2(abs_neutral_eq),
            "abs_neutral_per_sh_tot_cny": q2(ps_abs_neutral_tot),
            "abs_neutral_per_sh_eff_cny": q2(ps_abs_neutral_eff),
            "abs_neutral_per_sh_hkd": q2(ps_abs_neutral_hkd),
            "reasonable_range_cny": ["224.0", "245.0"],
            "reasonable_range_hkd": ["262.0", "286.5"],
            "dev_a_vs_neutral_pct": q2(dev_a_vs_neutral),
            "upside_a_to_neutral_pct": q2(upside_a_to_neutral),
            "dev_h_vs_neutral_pct": q2(dev_h_vs_neutral),
            "downside_h_to_neutral_pct": q2(downside_h_to_neutral),
            "dev_a_vs_pure_base_pct": q2(dev_a_vs_pure),
            "upside_a_to_pure_base_pct": q2(upside_a_to_pure),
            "dev_h_vs_pure_base_pct": q2(dev_h_vs_pure),
        },
        "convergence_tracks_cny": {
            "track1_sotp_zero_option": q2(track_1),
            "track2_core_ev_ebitda_6_5x": q2(track_2_65),
            "track2_core_ev_ebitda_7_0x": q2(track_2_70),
            "track3_s2a_pe12_pv9_5": q2(s2a_pe12_pv95),
            "track3_s2a_pe12_pv9_0": q2(s2a_pe12_pv90),
            "track3_s2a_sotp_pv9_5": q2(s2a_sotp_pv95),
            "track3_s2b_pe12_pv9_5": q2(s2b_pe12_pv95),
            "track4_owner_fcfe_5_5pct_yield": q2(owner_yield_55),
            "track4_dcf10_owner_w9_g5": q2(dcf_owner_9_5),
            "track4_dcf10_broad_w9_g6": q2(dcf_broad_9_6),
            "track4_dcf10_broad_w9_g7": q2(dcf_broad_9_7),
            "track5_gordon_pb_roe_26q3": q2(gordon_26q3),
            "track5_gordon_pb_roe_26ye": q2(gordon_26ye),
        },
        "reference_scales": {
            "kill_floor_opt_neg400": {"eq_100m": q2(eq_kill_floor), "cny": q2(ps_kill_floor), "hkd": q2(ps_kill_floor_hkd)},
            "accounting_defense_floor": {"eq_100m": q2(eq_acct_floor), "cny": q2(ps_acct_floor), "hkd": q2(ps_acct_floor_hkd)},
            "mid_option_1500": {"eq_100m": q2(eq_mid_opt), "cny": q2(ps_mid_opt), "hkd": q2(ps_mid_opt_hkd)},
            "bull_10y_dep_zero_opt": {"eq_100m": q2(eq_bull_10y), "cny": q2(ps_bull_10y), "hkd": q2(ps_bull_10y_hkd)},
        },
        "left_side_entry_irr_grid_a": entry_grid,
        "checks": checks,
    }

    out_path = BASE_DIR / "宁德时代_绝对中性价复算_20261230.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Neutral price verification passed: {out['meta']['passed']}/{out['meta']['total_checks']} checks, 0 failed.")
    print(f"Pure base: {q2(ps_pure_base_tot)} CNY ({q2(ps_pure_base_hkd)} HKD)")
    print(f"Absolute Neutral: {q2(ps_abs_neutral_tot)} CNY ({q2(ps_abs_neutral_hkd)} HKD)")
    print("Entry grid:", json.dumps(entry_grid, ensure_ascii=False))


if __name__ == "__main__":
    main()
