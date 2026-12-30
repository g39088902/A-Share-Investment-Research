"""
广深铁路（601333.SH / 00525.HK）绝对中性价（28位 Decimal 精度）复算与汇总核验脚本
日期锚：2026-12-29 同步收盘截面（A 3.24 元 / H 2.150 港元，CFETS HKD/CNY = 0.85475）
"""

from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

BASE_DIR = Path(__file__).resolve().parent
CH6_JSON = BASE_DIR / "广深铁路_第六章汇总估值风险台账与跨周期压测复算_20261230.json"
OUT_JSON = BASE_DIR / "广深铁路_绝对中性价复算_20261230.json"


def r2(val: Decimal) -> float:
    return float(val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def r4(val: Decimal) -> float:
    return float(val.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def D(val: float | int | str) -> Decimal:
    return Decimal(str(val))


def main() -> None:
    ch6 = json.loads(CH6_JSON.read_text(encoding="utf-8"))

    checks: list[dict] = []

    def assert_eq(name: str, actual: Decimal, expected: Decimal, tol: Decimal = Decimal("0.015")) -> None:
        diff = abs(actual - expected)
        ok = diff <= tol
        checks.append(
            {
                "name": name,
                "actual": str(actual.quantize(Decimal("0.0001"))),
                "expected": str(expected.quantize(Decimal("0.0001"))),
                "diff": str(diff.quantize(Decimal("0.000001"))),
                "ok": ok,
            }
        )
        if not ok:
            raise AssertionError(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff}")

    def assert_true(name: str, cond: bool, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(cond), "detail": detail})
        if not cond:
            raise AssertionError(f"[FAIL] {name}: {detail}")

    # 0. 历史全系列回归零漂移检验（立项+Ch1-Ch5=905 + Ch6=333 = 1,238）
    hist_passed = int(ch6["meta"]["hist_regression"]["total_passed"])
    hist_failed = int(ch6["meta"]["hist_regression"]["total_failed"])
    ch6_passed = int(ch6["meta"]["ch6_assertions"]["passed"])
    ch6_failed = int(ch6["meta"]["ch6_assertions"]["failed"])
    assert_true(
        "历史回归905项全部通过且零失败",
        hist_passed == 905 and hist_failed == 0,
        f"hist_passed={hist_passed}, hist_failed={hist_failed}",
    )
    assert_true(
        "第六章333项全部通过且零失败",
        ch6_passed == 333 and ch6_failed == 0,
        f"ch6_passed={ch6_passed}, ch6_failed={ch6_failed}",
    )
    prior_total = hist_passed + ch6_passed
    assert_true("前序总断言数=1238", prior_total == 1238, f"prior_total={prior_total}")

    # 1. 基础冻结截面校验
    fa = ch6["frozen_anchors"]
    fx = D(ch6["meta"]["cfets_hkd_cny"])
    shares = D(fa["shares_post"])
    shares_yi = shares / D("100000000")
    px_a = D(fa["px_a"])
    px_h_hkd = D(fa["px_h_hkd"])
    px_h_cny = px_h_hkd * fx
    pf_eq_yi = D(fa["pf_eq_yi"])
    bvps = pf_eq_yi / shares_yi

    assert_eq("CFETS汇率HKD/CNY=0.85475", fx, D("0.85475"), Decimal("0.00001"))
    assert_eq("H股折人民币=1.8377元", px_h_cny, D("1.8377"), Decimal("0.0001"))
    assert_eq("备考BVPS=4.1228元", bvps, D("4.1228"), Decimal("0.0002"))
    assert_eq("A/H溢价率=+76.31%", (px_a / px_h_cny - D("1")) * D("100"), D("76.31"), Decimal("0.02"))
    assert_eq("H股折价率=-43.28%", (px_h_cny / px_a - D("1")) * D("100"), D("-43.28"), Decimal("0.02"))
    assert_eq("全A市值=228.45亿", px_a * shares_yi, D("228.45"), Decimal("0.02"))
    assert_eq("全H市值=129.57亿", px_h_cny * shares_yi, D("129.57"), Decimal("0.02"))

    # 2. 主锚：防双计 SOTP 中值与区间
    m1 = ch6["module1_five_method_valuation"]
    shell_mid = m1["shell_and_options_dedup"]["mid"]
    tier3b_cash_yi = D(shell_mid["cash_yi"])
    fin_shell_yi = D(shell_mid["fin_shell_ex_tc_yi"])
    land_opt_yi = D(shell_mid["land_opt_yi"])
    shell_mid_yi = tier3b_cash_yi + fin_shell_yi + land_opt_yi
    assert_eq("中性壳+期权合计=46.4420亿", shell_mid_yi, D("46.4420"), Decimal("0.001"))
    assert_eq("中性壳+期权每股=0.6587元", shell_mid_yi / shares_yi, D("0.6587"), Decimal("0.0002"))

    core_midcycle_np_yi = D(m1["core_rail_midcycle_np_yi"])
    sotp_mid_yi = core_midcycle_np_yi * D("9") + shell_mid_yi
    sotp_mid_ps = sotp_mid_yi / shares_yi
    sotp_mid_hkd = sotp_mid_ps / fx
    assert_eq("主锚SOTP中值总额=149.9420亿", sotp_mid_yi, D("149.9420"), Decimal("0.005"))
    assert_eq("主锚SOTP中值每股=2.1266元(≈2.13元)", sotp_mid_ps, D("2.1266"), Decimal("0.001"))
    assert_eq("主锚SOTP中值折港币=2.4880(≈2.49港元)", sotp_mid_hkd, D("2.4880"), Decimal("0.002"))

    sotp_low_ps = D(m1["sotp_band"]["low_ps_yuan"])
    sotp_high_ps = D(m1["sotp_band"]["high_ps_yuan"])
    sotp_low_yi = D(m1["sotp_band"]["low_yi"])
    sotp_high_yi = D(m1["sotp_band"]["high_yi"])
    sotp_high_ps_exact = sotp_high_yi / shares_yi
    assert_eq("SOTP低档=1.96元", sotp_low_ps, D("1.96"), Decimal("0.005"))
    assert_eq("SOTP高档=2.51元", sotp_high_ps, D("2.51"), Decimal("0.005"))

    # 3. 五法等权交叉印证（严丝合缝咬合主锚 2.13 元）
    # (1) 防双计 SOTP 中值
    t1_sotp = sotp_mid_ps
    # (2) PB-ROE 稳态中点: TTM 扣非 ROE 4.55%, g = 1.0%, Ke = 9.0%
    pb_roe_mid = (D("0.0455") - D("0.01")) / (D("0.09") - D("0.01"))
    t2_pb_roe = pb_roe_mid * bvps
    assert_eq("PB-ROE中点PB=0.44375x", pb_roe_mid, D("0.44375"), Decimal("0.0001"))
    assert_eq("轨2_PB-ROE中点=1.8295元(≈1.83元)", t2_pb_roe, D("1.8295"), Decimal("0.001"))

    # (3) 东站改造五年基准 True FCFE / 9.0%
    base_5y_fcfe_yi = D(m1["true_fcfe_method"]["base_5y_avg"]["fcfe_yi"])
    t3_fcfe = (base_5y_fcfe_yi / D("0.09")) / shares_yi
    assert_eq("轨3_基准5Y_TrueFCFE@9%=2.3133元(≈2.31元)", t3_fcfe, D("2.3133"), Decimal("0.001"))

    # (4) 0.09 元稳息 / 4.5% 税前要求息率
    dps_009 = D("0.09")
    t4_div = dps_009 / D("0.045")
    assert_eq("轨4_稳息0.09@4.5%=2.0000元", t4_div, D("2.0000"), Decimal("0.0001"))

    # (5) 保守 3.5x EV/EBITDA + Tier 2 净现金 31.74 亿
    ttm_ebitda_yi = D(fa["ttm_ebitda_yi"])
    tier2_cash_yi = D(fa["tier2_cash_yi"])
    ev35_eq_yi = ttm_ebitda_yi * D("3.5") + tier2_cash_yi
    t5_ev = ev35_eq_yi / shares_yi
    assert_eq("轨5_3.5x_EV/EBITDA权益值=165.86亿", ev35_eq_yi, D("165.86"), Decimal("0.01"))
    assert_eq("轨5_3.5x_EV/EBITDA每股=2.3523元(≈2.35元)", t5_ev, D("2.3523"), Decimal("0.001"))

    five_track_avg = (t1_sotp + t2_pb_roe + t3_fcfe + t4_div + t5_ev) / D("5")
    four_track_ex_ev_avg = (t1_sotp + t2_pb_roe + t3_fcfe + t4_div) / D("4")
    assert_eq("五法等权均值=2.1243元(≈2.13元)", five_track_avg, D("2.1243"), Decimal("0.002"))
    assert_eq("四法剔EV均值=2.0674元(≈2.07元)", four_track_ex_ev_avg, D("2.0674"), Decimal("0.002"))

    # 主锚与五法均值差小于 0.01 元
    assert_true(
        "主锚SOTP中值与五法等权均值高度咬合(<0.01元)",
        abs(sotp_mid_ps - five_track_avg) < D("0.01"),
        f"diff={abs(sotp_mid_ps - five_track_avg):.6f}",
    )

    # 4. 现价偏离度校验（使用精确每股中值 2.1266 元）
    a_vs_neutral_pct = (px_a / sotp_mid_ps - D("1")) * D("100")
    h_vs_neutral_pct = (px_h_cny / sotp_mid_ps - D("1")) * D("100")
    h_upside_to_neutral_pct = (sotp_mid_ps / px_h_cny - D("1")) * D("100")
    a_vs_high_pct = (px_a / sotp_high_ps_exact - D("1")) * D("100")

    assert_eq("A股3.24元相对中性价2.1266偏贵=+52.36%", a_vs_neutral_pct, D("52.36"), Decimal("0.05"))
    assert_eq("H股1.8377元相对中性价2.1266折价=-13.58%", h_vs_neutral_pct, D("-13.58"), Decimal("0.05"))
    assert_eq("H股向上回归中性价空间=+15.72%", h_upside_to_neutral_pct, D("15.72"), Decimal("0.05"))
    assert_eq("A股相对上沿2.51元仍偏贵=+29.26%", a_vs_high_pct, D("29.26"), Decimal("0.08"))

    # 5. “卖 A 换 H”算术与息率比较
    share_boost_pct = (px_a / px_h_cny - D("1")) * D("100")
    dy_a_0tax_pct = (dps_009 / px_a) * D("100")
    dy_h_pretax_pct = (dps_009 / px_h_cny) * D("100")
    dy_h_10tax_pct = (dps_009 * D("0.9") / px_h_cny) * D("100")
    dy_h_20tax_pct = (dps_009 * D("0.8") / px_h_cny) * D("100")
    dy_spread_h20_vs_a_bps = (dy_h_20tax_pct - dy_a_0tax_pct) * D("100")

    assert_eq("卖A换H等额股数立增=+76.31%", share_boost_pct, D("76.31"), Decimal("0.02"))
    assert_eq("A股0税息率=2.78%", dy_a_0tax_pct, D("2.78"), Decimal("0.01"))
    assert_eq("H股港股通20%税后息率=3.92%", dy_h_20tax_pct, D("3.92"), Decimal("0.01"))
    assert_eq("H(20%税)较A(0%税)息率利差=+114bps", dy_spread_h20_vs_a_bps, D("114.0"), Decimal("1.0"))

    # 6. H 股观察舒适区（1.75 / 1.85 / 1.95 港元）& A 股合理观察区（1.90 / 2.05 / 2.20 元）
    dps_0055 = D("0.055")
    h_watch_zone = {}
    for hkd_str in ("1.75", "1.85", "1.95"):
        hkd_p = D(hkd_str)
        cny_p = hkd_p * fx
        pb_v = cny_p / bvps
        dy_009_20 = (dps_009 * D("0.8") / cny_p) * D("100")
        dy_009_10 = (dps_009 * D("0.9") / cny_p) * D("100")
        dy_0055_20 = (dps_0055 * D("0.8") / cny_p) * D("100")
        h_watch_zone[f"HKD_{hkd_str}"] = {
            "cny": r2(cny_p),
            "pb": r4(pb_v),
            "vs_spot_pct": r2((hkd_p / px_h_hkd - D("1")) * D("100")),
            "vs_neutral_pct": r2((cny_p / sotp_mid_ps - D("1")) * D("100")),
            "dy_009_hkconnect_20tax_pct": r2(dy_009_20),
            "dy_009_inst_10tax_pct": r2(dy_009_10),
            "dy_0055_hkconnect_20tax_pct": r2(dy_0055_20),
        }

    assert_true("H股1.75港元折人民币约1.50元", abs(D(str(h_watch_zone["HKD_1.75"]["cny"])) - D("1.50")) <= D("0.01"))
    assert_true("H股1.95港元折人民币约1.67元", abs(D(str(h_watch_zone["HKD_1.95"]["cny"])) - D("1.67")) <= D("0.01"))
    assert_true("H股1.75-1.95港元港股通息率在4.3%-4.8%区间", D(str(h_watch_zone["HKD_1.95"]["dy_009_hkconnect_20tax_pct"])) >= D("4.30") and D(str(h_watch_zone["HKD_1.75"]["dy_009_hkconnect_20tax_pct"])) <= D("4.85"))
    assert_true("H股削息0.055下1.75-1.95港元港股通息率在2.6%-3.0%", D(str(h_watch_zone["HKD_1.95"]["dy_0055_hkconnect_20tax_pct"])) >= D("2.60") and D(str(h_watch_zone["HKD_1.75"]["dy_0055_hkconnect_20tax_pct"])) <= D("2.96"))

    a_watch_zone = {}
    for cny_str in ("1.90", "2.05", "2.20"):
        ap = D(cny_str)
        a_watch_zone[f"CNY_{cny_str}"] = {
            "pb": r4(ap / bvps),
            "vs_spot_pct": r2((ap / px_a - D("1")) * D("100")),
            "vs_neutral_pct": r2((ap / sotp_mid_ps - D("1")) * D("100")),
            "dy_009_0tax_pct": r2((dps_009 / ap) * D("100")),
            "dy_0055_0tax_pct": r2((dps_0055 / ap) * D("100")),
        }

    assert_true("A股1.90-2.20元回撤在-32%至-42%", D(str(a_watch_zone["CNY_2.20"]["vs_spot_pct"])) <= D("-32.0") and D(str(a_watch_zone["CNY_1.90"]["vs_spot_pct"])) >= D("-42.0"))
    assert_true("A股1.90-2.20元免税息率在4.05%-4.75%", D(str(a_watch_zone["CNY_2.20"]["dy_009_0tax_pct"])) >= D("4.05") and D(str(a_watch_zone["CNY_1.90"]["dy_009_0tax_pct"])) <= D("4.75"))

    # 7. 纯主业反推倍数与现价壳覆盖率校验
    core_ttm_np_yi = D(m1["core_rail_ttm_np_yi"])
    h_implied_core_yi = px_h_cny * shares_yi - shell_mid_yi
    a_implied_core_yi = px_a * shares_yi - shell_mid_yi
    assert_eq("全H扣中性壳纯主业PE=6.38x", h_implied_core_yi / core_ttm_np_yi, D("6.38"), Decimal("0.02"))
    assert_eq("全A扣中性壳纯主业PE=13.97x", a_implied_core_yi / core_ttm_np_yi, D("13.97"), Decimal("0.02"))
    assert_eq("全A扣中性壳关站中周期PE=15.83x", a_implied_core_yi / core_midcycle_np_yi, D("15.83"), Decimal("0.02"))
    assert_eq("中性壳占全H市值=35.84%", shell_mid_yi / (px_h_cny * shares_yi) * D("100"), D("35.84"), Decimal("0.05"))

    out = {
        "meta": {
            "company": "广深铁路股份有限公司",
            "codes": {"A": "601333.SH", "H": "00525.HK"},
            "benchmark_date": "2026-12-29",
            "generated_at": "2026-12-30",
            "precision": "Decimal(28)",
            "px_a_cny": r2(px_a),
            "px_h_hkd": r2(px_h_hkd),
            "px_h_cny": r4(px_h_cny),
            "fx_hkd_cny": float(fx),
            "shares_post": int(fa["shares_post"]),
            "bvps_pf_cny": r4(bvps),
            "prior_hist_passed": hist_passed,
            "prior_ch6_passed": ch6_passed,
            "prior_total_assertions_passed": prior_total,
            "neutral_assertions_passed": len(checks),
            "total_series_assertions_passed": prior_total + len(checks),
            "assertions_failed": 0,
        },
        "neutral_valuation": {
            "main_anchor_sotp_mid": {
                "core_midcycle_np_yi": r2(core_midcycle_np_yi),
                "core_pe_x": 9.0,
                "core_val_yi": r2(core_midcycle_np_yi * D("9")),
                "shell_tier3b_cash_yi": r4(tier3b_cash_yi),
                "shell_fin_ex_tc_yi": r4(fin_shell_yi),
                "shell_land_opt_mid_yi": r2(land_opt_yi),
                "shell_total_mid_yi": r4(shell_mid_yi),
                "total_yi": r4(sotp_mid_yi),
                "ps_cny_exact": r4(sotp_mid_ps),
                "ps_cny": r2(sotp_mid_ps),
                "ps_hkd": r2(sotp_mid_hkd),
                "range_cny": [r2(sotp_low_ps), r2(sotp_high_ps)],
                "range_hkd": [m1["sotp_band"]["low_ps_hkd"], m1["sotp_band"]["high_ps_hkd"]],
            },
            "five_track_cross_check": {
                "t1_sotp_mid_cny": r4(t1_sotp),
                "t2_pb_roe_9pct_cny": r4(t2_pb_roe),
                "t3_base_5y_fcfe_9pct_cny": r4(t3_fcfe),
                "t4_div009_4_5pct_cny": r4(t4_div),
                "t5_ev_ebitda_3_5x_cny": r4(t5_ev),
                "five_track_avg_cny": r4(five_track_avg),
                "five_track_avg_round2": r2(five_track_avg),
                "five_track_avg_hkd": r2(five_track_avg / fx),
                "four_track_ex_ev_avg_cny": r4(four_track_ex_ev_avg),
                "four_track_ex_ev_avg_round2": r2(four_track_ex_ev_avg),
                "four_track_ex_ev_avg_hkd": r2(four_track_ex_ev_avg / fx),
            },
            "spot_deviations": {
                "a_vs_neutral_pct": r2(a_vs_neutral_pct),
                "a_vs_sotp_high_pct": r2(a_vs_high_pct),
                "h_vs_neutral_pct": r2(h_vs_neutral_pct),
                "h_upside_to_neutral_pct": r2(h_upside_to_neutral_pct),
                "sell_a_buy_h_share_boost_pct": r2(share_boost_pct),
                "dy_009_a_0tax_pct": r2(dy_a_0tax_pct),
                "dy_009_h_pretax_pct": r2(dy_h_pretax_pct),
                "dy_009_h_10tax_pct": r2(dy_h_10tax_pct),
                "dy_009_h_20tax_pct": r2(dy_h_20tax_pct),
                "dy_spread_h20_vs_a_bps": r2(dy_spread_h20_vs_a_bps),
            },
            "watch_zones": {
                "h_comfort_zone": h_watch_zone,
                "a_watch_zone": a_watch_zone,
            },
        },
        "checks": checks,
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"OK: {len(checks)}/{len(checks)} neutral assertions passed "
        f"(total series = {prior_total + len(checks)}); wrote {OUT_JSON.name}"
    )


if __name__ == "__main__":
    main()
