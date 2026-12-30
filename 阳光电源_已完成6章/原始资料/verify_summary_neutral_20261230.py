import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

BASE_DIR = Path(__file__).resolve().parent


def D(val) -> Decimal:
    return Decimal(str(val))


def q2(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def q4(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def dcf10(f0: Decimal, g: Decimal, wacc: Decimal, gt: Decimal = D("0.02")) -> Decimal:
    pv = D("0")
    f = f0
    for t in range(1, 11):
        f = f * (D("1") + g)
        pv += f / ((D("1") + wacc) ** t)
    tv = f * (D("1") + gt) / (wacc - gt)
    pv += tv / ((D("1") + wacc) ** 10)
    return pv


def calc_irr(cf0: Decimal, cfs: list[Decimal]) -> Decimal:
    lo, hi = D("-0.95"), D("2.50")
    for _ in range(140):
        mid = (lo + hi) / D("2")
        npv = -cf0
        for i, c in enumerate(cfs):
            npv += c / ((D("1") + mid) ** (i + 1))
        if npv > D("0"):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")


def main() -> None:
    ch4 = json.loads((BASE_DIR / "阳光电源_第四章估值体系现价反推SOTP与全球横比复算_20261230.json").read_text(encoding="utf-8"))
    ch6 = json.loads((BASE_DIR / "阳光电源_第六章风险清单四大颠覆与联合压测复算_20261230.json").read_text(encoding="utf-8"))
    setup = json.loads((BASE_DIR / "阳光电源_立项复算_20261230.json").read_text(encoding="utf-8"))

    checks: list[dict] = []

    def check(name: str, cond: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(cond), "detail": detail})
        if not cond:
            raise AssertionError(f"Check failed: {name} | {detail}")

    # 1. Zero-drift anchor checks
    spot = D("62.37")
    tot_sh = D("20.73211424")
    eff_sh_q3 = D("20.57827410")
    eff_sh_1130 = D("20.55159581")
    mv_tot = q2(spot * tot_sh)
    mv_eff_1130 = q2(spot * eff_sh_1130)

    check("anchor_close_ch4_ch6", D(ch6["anchors"]["close_1229"]) == spot)
    check("anchor_mv_tot", D(ch6["anchors"]["mv_total_100m"]) == mv_tot, f"{mv_tot}")
    check("anchor_mv_eff_1130", D(ch6["anchors"]["mv_eff_1130_100m"]) == mv_eff_1130, f"{mv_eff_1130}")
    check("anchor_pure_base_sotp", D(ch4["sotp_three_tiers"]["neutral_base"]["total_eq_val_ex_opt"]) == D("1254.01"))
    check("anchor_pure_base_ps", D(ch4["sotp_three_tiers"]["neutral_base"]["per_share_tot"]) == D("60.49"))
    check("anchor_tier2_pure", D(ch6["anchors"]["nc_t2_pure_26q3"]) == D("209.11"))
    check("anchor_tier3_pure", D(ch6["anchors"]["nc_t3_pure_26q3"]) == D("143.39"))
    check("anchor_fx_usd", D(setup["market_and_fx"]["fx_usd_cny"]) == D("6.7002"))
    check("anchor_fx_eur", D(setup["market_and_fx"]["fx_eur_cny"]) == D("7.1413"))
    check("anchor_fx_hkd", D(setup["market_and_fx"]["fx_hkd_cny"]) == D("0.85475"))

    # 2. Neutral price buildup
    pure_base_100m = D("1254.01")
    pure_base_ps_tot = q2(pure_base_100m / tot_sh)
    pure_base_ps_eff = q2(pure_base_100m / eff_sh_1130)
    check("pure_base_ps_tot_match", pure_base_ps_tot == D("60.49"))
    check("pure_base_ps_eff_match", pure_base_ps_eff == D("61.02"), f"{pure_base_ps_eff}")

    opt_aidc_sst = D("26.00")
    opt_ltsa_grid = D("12.00")
    opt_hydrogen_hy24 = D("0.00")
    opt_overseas_loc = D("7.00")
    gross_dream_total = opt_aidc_sst + opt_ltsa_grid + opt_hydrogen_hy24 + opt_overseas_loc
    gov_fx_inv_friction = D("-25.00")
    net_calibrated_options = gross_dream_total + gov_fx_inv_friction

    check("gross_dream_total", gross_dream_total == D("45.00"))
    check("net_calibrated_options", net_calibrated_options == D("20.00"))
    check("net_options_within_ch6_band", D("-36.00") <= net_calibrated_options <= D("78.00"))

    abs_neutral_total_100m = pure_base_100m + net_calibrated_options
    abs_neutral_ps_tot = q2(abs_neutral_total_100m / tot_sh)
    abs_neutral_ps_eff = q2(abs_neutral_total_100m / eff_sh_1130)
    check("abs_neutral_total", abs_neutral_total_100m == D("1274.01"))
    check("abs_neutral_ps_tot", abs_neutral_ps_tot == D("61.45"), f"{abs_neutral_ps_tot}")
    check("abs_neutral_ps_eff", abs_neutral_ps_eff == D("61.99"), f"{abs_neutral_ps_eff}")

    dev_spot_vs_neutral_pct = q2((spot / abs_neutral_ps_tot - D("1")) * D("100"))
    dev_spot_vs_pure_base_pct = q2((spot / pure_base_ps_tot - D("1")) * D("100"))
    check("dev_spot_vs_neutral", dev_spot_vs_neutral_pct == D("1.50"), f"{dev_spot_vs_neutral_pct}")
    check("dev_spot_vs_pure_base", dev_spot_vs_pure_base_pct == D("3.11"), f"{dev_spot_vs_pure_base_pct}")

    # 3. Five convergence tracks
    track1_sotp_zero_opt = pure_base_ps_tot

    consol_core_ebitda = D("97.47")
    non_core_pad_neutral = D("319.68")
    mi_26q3 = D("30.12")
    track2_95 = q2((D("9.5") * consol_core_ebitda + non_core_pad_neutral - mi_26q3) / tot_sh)
    track2_100 = q2((D("10.0") * consol_core_ebitda + non_core_pad_neutral - mi_26q3) / tot_sh)
    track2_105 = q2((D("10.5") * consol_core_ebitda + non_core_pad_neutral - mi_26q3) / tot_sh)
    check("track2_ev_ebitda_values", (track2_95, track2_100, track2_105) == (D("58.63"), D("60.98"), D("63.33")))

    rd = D("0.095")
    track3_vals = {}
    for b_key, b_label in [("S2-A", "s2a"), ("S2-B", "s2b")]:
        rows = ch6["branches_2027_2029"][b_key]["rows"]
        dps = [D(r["dps_paid"]) for r in rows]
        ex = ch6["branches_2027_2029"][b_key]["exit_2029"]
        for metric_key, metric_label in [("px_pe15", "pe15"), ("px_ev8_t2p", "ev8_t2p"), ("px_sotp", "sotp")]:
            px_end = D(ex[metric_key])
            pv = q2(dps[0] / (D("1") + rd) + dps[1] / ((D("1") + rd) ** 2) + (dps[2] + px_end) / ((D("1") + rd) ** 3))
            track3_vals[f"track3_{b_label}_{metric_label}_pv9_5"] = str(pv)
    check("track3_s2a_ev8", D(track3_vals["track3_s2a_ev8_t2p_pv9_5"]) == D("61.19"))
    check("track3_s2a_sotp", D(track3_vals["track3_s2a_sotp_pv9_5"]) == D("64.69"))
    check("track3_s2b_ev8", D(track3_vals["track3_s2b_ev8_t2p_pv9_5"]) == D("61.89"))
    check("track3_s2b_sotp", D(track3_vals["track3_s2b_sotp_pv9_5"]) == D("65.55"))

    wacc9 = D("0.09")
    track4_a_4 = q2(dcf10(D("72.92"), D("0.04"), wacc9) / tot_sh)
    track4_a_5 = q2(dcf10(D("72.92"), D("0.05"), wacc9) / tot_sh)
    track4_c_2 = q2(dcf10(D("82.92"), D("0.02"), wacc9) / tot_sh)
    track4_c_3 = q2(dcf10(D("82.92"), D("0.03"), wacc9) / tot_sh)
    track4_real_3 = q2((dcf10(D("64.07"), D("0.03"), wacc9) + D("255.94")) / tot_sh)
    track4_real_4 = q2((dcf10(D("64.07"), D("0.04"), wacc9) + D("255.94")) / tot_sh)
    check("track4_dcf_range", (track4_a_4, track4_a_5, track4_c_2, track4_c_3, track4_real_3, track4_real_4) == (D("59.46"), D("64.06"), D("58.28"), D("62.77"), D("60.84"), D("64.59")))

    # Track 5: direct PB-ROE vs cash-stripped operating PB-ROE
    bv_26q3 = D("494.45")
    bvps_26q3 = bv_26q3 / tot_sh
    bvps_26ye = D("509.90") / tot_sh
    pb_direct_160 = (D("0.160") - D("0.030")) / (D("0.090") - D("0.030"))
    track5_direct_low = q2(pb_direct_160 * bvps_26q3)
    track5_direct_high = q2(pb_direct_160 * bvps_26ye)

    # Cash-stripped operating PB-ROE:
    # Strip non-core cash & financial equity pad (209.11 Tier II-Pure + 46.83 fin inv = 255.94) at 1.0x BV
    # Remaining industrial operating equity = 494.45 - 255.94 = 238.51; consol core NP = 71.91 -> op ROE = 30.15%
    # Anchor conservative sustainable operating ROE 27%-30% at Ke=9.0%, g=3.0% (or 30% at Ke=9.5%, g=3.0%)
    op_eq_ex_pad = bv_26q3 - D("255.94")
    op_roe_ex_pad = q2((D("71.91") / op_eq_ex_pad) * D("100"))
    pb_op_low = (D("0.270") - D("0.030")) / (D("0.090") - D("0.030"))
    pb_op_high = (D("0.300") - D("0.030")) / (D("0.090") - D("0.030"))
    track5_stripped_low = q2((op_eq_ex_pad * pb_op_low + D("255.94")) / tot_sh)
    track5_stripped_high = q2((op_eq_ex_pad * pb_op_high + D("255.94")) / tot_sh)
    check("track5_direct_values", (track5_direct_low, track5_direct_high) == (D("51.67"), D("53.29")), f"{track5_direct_low}, {track5_direct_high}")
    check("track5_op_roe_actual", op_roe_ex_pad == D("30.15"), f"{op_roe_ex_pad}")
    check("track5_stripped_converges", D("58.0") <= track5_stripped_low <= D("65.0") and D("58.0") <= track5_stripped_high <= D("65.0"), f"{track5_stripped_low}, {track5_stripped_high}")

    # 4. Reference scales
    kill_floor_eq = pure_base_100m - D("36.00")
    kill_floor_ps = q2(kill_floor_eq / tot_sh)
    defense_floor_eq = D(ch4["sotp_three_tiers"]["bear_defense"]["total_eq_val_ex_opt"])
    defense_floor_ps = D(ch4["sotp_three_tiers"]["bear_defense"]["per_share_tot"])
    ch2_base_eq = pure_base_100m + D("115.52")
    ch2_base_ps = q2(ch2_base_eq / tot_sh)
    bull_zero_eq = D(ch4["sotp_three_tiers"]["bull_restored"]["total_eq_val_ex_opt"])
    bull_zero_ps = D(ch4["sotp_three_tiers"]["bull_restored"]["per_share_tot"])

    check("ref_kill_floor", (kill_floor_eq, kill_floor_ps) == (D("1218.01"), D("58.75")))
    check("ref_defense_floor", (defense_floor_eq, defense_floor_ps) == (D("750.50"), D("36.20")))
    check("ref_ch2_base", (ch2_base_eq, ch2_base_ps) == (D("1369.53"), D("66.06")))
    check("ref_bull_zero", (bull_zero_eq, bull_zero_ps) == (D("1541.23"), D("74.34")))

    # 5. Left-side entry IRR grid
    ttm_dps = D("1.33")  # 0.69 + 0.64
    entry_prices = ["62.37", "56.00", "52.00", "48.00", "45.00"]
    entry_grid = []
    for px_s in entry_prices:
        entry = D(px_s)
        disc_spot = q2((entry / spot - D("1")) * D("100"))
        disc_neutral = q2((entry / abs_neutral_ps_tot - D("1")) * D("100"))
        dy_tax0 = q2(ttm_dps / entry * D("100"))
        dy_tax10 = q2(ttm_dps * D("0.9") / entry * D("100"))

        row_data = {
            "entry_cny": px_s,
            "discount_vs_spot_pct": str(disc_spot),
            "discount_vs_neutral_pct": str(disc_neutral),
            "ttm_dy_tax0_pct": str(dy_tax0),
            "ttm_dy_tax10_pct": str(dy_tax10),
            "irr_tax0_pct": {},
            "irr_tax10_pct": {},
        }
        for b_key, b_label in [("S2-A", "s2a"), ("S2-B", "s2b"), ("S3", "s3")]:
            rows = ch6["branches_2027_2029"][b_key]["rows"]
            dps = [D(r["dps_paid"]) for r in rows]
            ex = ch6["branches_2027_2029"][b_key]["exit_2029"]
            row_data["irr_tax0_pct"][b_label] = {}
            row_data["irr_tax10_pct"][b_label] = {}
            for m_key, m_label in [("px_pe12", "pe12"), ("px_ev8_t2p", "ev8_t2p"), ("px_sotp", "sotp")]:
                px_end = D(ex[m_key])
                irr0 = q2(calc_irr(entry, [dps[0], dps[1], dps[2] + px_end]) * D("100"))
                irr10 = q2(calc_irr(entry, [dps[0] * D("0.9"), dps[1] * D("0.9"), dps[2] * D("0.9") + px_end]) * D("100"))
                row_data["irr_tax0_pct"][b_label][m_label] = str(irr0)
                row_data["irr_tax10_pct"][b_label][m_label] = str(irr10)

                if px_s == "62.37":
                    ch6_key = m_label
                    ch6_irr0 = D(ch6["branches_2027_2029"][b_key]["exit_2029"]["irr_tax0"][ch6_key])
                    ch6_irr10 = D(ch6["branches_2027_2029"][b_key]["exit_2029"]["irr_tax10"][ch6_key])
                    check(f"spot_irr0_match_{b_label}_{m_label}", abs(irr0 - ch6_irr0) <= D("0.01"), f"{irr0} vs {ch6_irr0}")
                    check(f"spot_irr10_match_{b_label}_{m_label}", abs(irr10 - ch6_irr10) <= D("0.01"), f"{irr10} vs {ch6_irr10}")

        entry_grid.append(row_data)

    out = {
        "meta": {
            "company": "阳光电源（300274.SZ）",
            "calc_date": "2026-12-30",
            "benchmark_close_date": "2026-12-29",
            "precision": "Decimal(28)",
            "total_checks": len(checks),
            "passed": sum(1 for c in checks if c["passed"]),
            "failed": sum(1 for c in checks if not c["passed"]),
            "disclaimer": "多轨条件绝对中性估值中枢，严防重复计算与一刀切零期权，不设单一目标价、不分配主观概率，不构成投资建议。",
        },
        "market_anchors": {
            "close_cny": str(spot),
            "high_52w_cny": "191.71",
            "drawdown_from_high_pct": "-67.47",
            "total_shares_100m": str(tot_sh),
            "eff_shares_q3_100m": str(eff_sh_q3),
            "eff_shares_1130_100m": str(eff_sh_1130),
            "mv_total_100m": str(mv_tot),
            "mv_eff_1130_100m": str(mv_eff_1130),
            "ttm_dps_cny": str(ttm_dps),
            "ttm_dy_tax0_pct": str(q2(ttm_dps / spot * D("100"))),
            "ttm_dy_tax10_pct": str(q2(ttm_dps * D("0.9") / spot * D("100"))),
            "fx_usd_cny": "6.7002",
            "fx_eur_cny": "7.1413",
            "fx_hkd_cny": "0.85475",
        },
        "neutral_price_buildup": {
            "layer1_core_mfg_12x_100m": "934.33",
            "layer2_sne_07x_pb_100m": "63.74",
            "layer3_tier2_pure_net_cash_100m": "209.11",
            "layer4_fin_inv_pool_100m": "46.83",
            "pure_base_zero_opt_100m": str(pure_base_100m),
            "pure_base_per_sh_tot_cny": str(pure_base_ps_tot),
            "pure_base_per_sh_eff_cny": str(pure_base_ps_eff),
            "dream_options_breakdown_100m": {
                "aidc_sst": str(opt_aidc_sst),
                "grid_forming_ltsa": str(opt_ltsa_grid),
                "hydrogen_hy24": str(opt_hydrogen_hy24),
                "overseas_localization": str(opt_overseas_loc),
                "gross_dream_total": str(gross_dream_total),
                "gov_fx_inv_transition_friction": str(gov_fx_inv_friction),
                "net_calibrated_options": str(net_calibrated_options),
                "net_calibrated_per_sh_cny": str(q2(net_calibrated_options / tot_sh)),
            },
            "abs_neutral_total_100m": str(abs_neutral_total_100m),
            "abs_neutral_per_sh_tot_cny": str(abs_neutral_ps_tot),
            "abs_neutral_per_sh_eff_cny": str(abs_neutral_ps_eff),
            "reasonable_range_cny": ["58.0", "65.0"],
            "dev_spot_vs_neutral_pct": str(dev_spot_vs_neutral_pct),
            "dev_spot_vs_pure_base_pct": str(dev_spot_vs_pure_base_pct),
            "implied_option_in_spot_100m": ch4["sotp_asset_layers_and_core_ev"]["implied_option_in_price"],
        },
        "convergence_tracks_cny": {
            "track1_sotp_zero_option": str(track1_sotp_zero_opt),
            "track2_core_ev_ebitda_9_5x": str(track2_95),
            "track2_core_ev_ebitda_10_0x": str(track2_100),
            "track2_core_ev_ebitda_10_5x": str(track2_105),
            **track3_vals,
            "track4_dcf10_a_w9_g4": str(track4_a_4),
            "track4_dcf10_a_w9_g5": str(track4_a_5),
            "track4_dcf10_c_w9_g2": str(track4_c_2),
            "track4_dcf10_c_w9_g3": str(track4_c_3),
            "track4_dcf10_pure_real_w9_g3": str(track4_real_3),
            "track4_dcf10_pure_real_w9_g4": str(track4_real_4),
            "track5_direct_pb_roe_low": str(track5_direct_low),
            "track5_direct_pb_roe_high": str(track5_direct_high),
            "track5_cash_stripped_pb_roe_low": str(track5_stripped_low),
            "track5_cash_stripped_pb_roe_high": str(track5_stripped_high),
        },
        "reference_scales": {
            "kill_floor_opt_neg36": {"eq_100m": str(kill_floor_eq), "cny": str(kill_floor_ps)},
            "accounting_defense_floor": {"eq_100m": str(defense_floor_eq), "cny": str(defense_floor_ps)},
            "ch2_base_opt_115_52": {"eq_100m": str(ch2_base_eq), "cny": str(ch2_base_ps)},
            "bull_restored_zero_opt": {"eq_100m": str(bull_zero_eq), "cny": str(bull_zero_ps)},
        },
        "left_side_entry_irr_grid": entry_grid,
        "checks": checks,
    }

    out_path = BASE_DIR / "阳光电源_绝对中性价复算_20261230.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Summary neutral verification passed: {out['meta']['passed']}/{out['meta']['total_checks']} checks, failed={out['meta']['failed']}")
    print(f"Abs neutral price: {abs_neutral_ps_tot} CNY/sh (eff: {abs_neutral_ps_eff}), range 58.0-65.0 CNY")
    print(f"Track5 stripped PB-ROE: {track5_stripped_low} - {track5_stripped_high} CNY")
    for row in entry_grid:
        print(row["entry_cny"], row["discount_vs_neutral_pct"], row["ttm_dy_tax0_pct"], row["irr_tax0_pct"])


if __name__ == "__main__":
    main()
