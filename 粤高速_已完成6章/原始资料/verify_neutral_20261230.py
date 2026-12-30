"""
粤高速（000429.SZ / 200429.SZ）绝对中性价（28位 Decimal 精度）复算与汇总核验脚本
日期锚：2026-12-28 同步收盘截面（A 14.41 元 / B 9.50 港元，CFETS HKD/CNY = 0.85507）
"""

from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

BASE_DIR = Path(__file__).resolve().parent
CH4_JSON = BASE_DIR / "粤高速_第四章估值AB溢价SOTP与同业横比复算_20261229.json"
CH6_JSON = BASE_DIR / "粤高速_第六章风险清单四大颠覆与联合压测复算_20261230.json"
OUT_JSON = BASE_DIR / "粤高速_绝对中性价复算_20261230.json"


def r2(val: Decimal) -> float:
    return float(val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def r4(val: Decimal) -> float:
    return float(val.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def D(val: float | int | str) -> Decimal:
    return Decimal(str(val))


def main() -> None:
    ch4 = json.loads(CH4_JSON.read_text(encoding="utf-8"))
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

    # 0. 基础锚定检验（与 Ch4 / Ch6 零漂移）
    shares_yi = D("2090806126") / D("100000000")
    fx = D("0.85507")
    a_price = D("14.41")
    b_hkd = D("9.50")
    b_cny = b_hkd * fx
    bvps_q3 = D("5.3074")

    assert_true("Ch4历史断言全部通过", all(x.get("ok") for x in ch4["checks"]), f"count={len(ch4['checks'])}")
    assert_true(
        "Ch6历史回归及新增断言全部通过",
        ch6["meta"]["hist_assertions_passed"] == 506
        and ch6["meta"]["total_assertions_passed"] == 246
        and ch6["meta"]["total_assertions_failed"] == 0,
        f"ch6={ch6['meta']['total_assertions_passed']}",
    )
    assert_eq("B股折算人民币价格=8.1232", b_cny, D("8.1232"), Decimal("0.0001"))

    # 1. 轨 A：严苛全周期有限寿命 DCF（Ch4 4.8% WACC 存量 + Ch6 再校准梦想期权中点）
    ch4_t1_neutral_yi = D(ch4["module_d_sotp_and_options"]["track1_model_b_expansion"]["中性"]["nav_yi"])
    assert_eq("Ch4轨道一中性存量NAV=93.17亿", ch4_t1_neutral_yi, D("93.17"))

    dream_recal = ch6["module6_dream_recalibration"]
    recal_high_yi = (
        D(dream_recal["opt1_ext5"]["recal_high_yi"])
        + D(dream_recal["opt2_reit_yz"]["recal_high_yi"])
        + D(dream_recal["opt3_b_buyback"]["recal_high_yi"])
    )
    assert_eq("Ch6再校准期权上限=41.00亿", recal_high_yi, D("41.00"))
    recal_mid_yi = recal_high_yi / D("2")
    track_a_yi = ch4_t1_neutral_yi + recal_mid_yi
    track_a_ps = track_a_yi / shares_yi
    assert_eq("轨A合计=113.67亿", track_a_yi, D("113.67"))
    assert_eq("轨A每股=5.44元", track_a_ps, D("5.44"))

    # 2. 轨 B：现实红利收息锚（S2-A 2027-2029E 三年实付均息 / 5.50% 要求免税股息率）
    s2a_rows = ch6["module3_q4_and_branches"]["branches_2027_2029e"]["S2-A"]["rows"]
    s2a_div_sum_yi = sum(D(r["div_paid_cash_yi"]) for r in s2a_rows)
    s2a_avg_dps = (s2a_div_sum_yi / D("3")) / shares_yi
    req_dy = D("0.055")
    track_b_ps = s2a_avg_dps / req_dy
    track_b_yi = track_b_ps * shares_yi
    assert_eq("S2-A三年实付均息=0.5400元", s2a_avg_dps, D("0.5400"), Decimal("0.0005"))
    assert_eq("轨B每股=9.82元", track_b_ps, D("9.82"))

    # 交叉印证（Ch4 十年A股PB中位 / TTM去水10年股息率中位 / S2-A 3Y PE14 PV@8%）
    pb_a_med = D(ch4["module_b_history_10y_and_ab_prem"]["stats"]["pb_a"]["p50"])
    cross_pb_med = pb_a_med * bvps_q3
    ttm_dps_70 = D(ch4["module_a_funnel_and_multiples"]["fy25_funnel_yi"]["ttm_nongaap"]) * D("0.7") / shares_yi
    dy_a_med = D("0.0508")  # 5.075% 十年中位四舍五入
    cross_dy_med = ttm_dps_70 / dy_a_med
    r8 = D("0.08")
    s2a_divs_ps = [D(r["div_paid_cash_yi"]) / shares_yi for r in s2a_rows]
    pv_pe14_at8 = sum(d / ((D("1") + r8) ** (i + 1)) for i, d in enumerate(s2a_divs_ps)) + D("9.67") / ((D("1") + r8) ** 3)
    assert_eq("交叉印证1_10Y_PB中位=9.71元", cross_pb_med, D("9.71"))
    assert_eq("交叉印证2_TTM去水按5.08%息率=10.14元", cross_dy_med, D("10.14"))
    assert_eq("交叉印证3_S2A_PE14含息8%折现=9.07元", pv_pe14_at8, D("9.07"))

    # 3. 轨 C：可比公路持续经营 EV/EBITDA-SOTP（Ch4 轨道二保守 7.5x 对标深高速/越秀）
    track_c_yi = D(ch4["module_d_sotp_and_options"]["track2_ev_ebitda_sotp"]["保守_7.5x_对标深越"]["nav_yi"])
    track_c_ps = track_c_yi / shares_yi
    assert_eq("轨C合计=220.39亿", track_c_yi, D("220.39"))
    assert_eq("轨C每股=10.54元", track_c_ps, D("10.54"))

    # 4. 三轨等权合成绝对中性价 & 四轨（含中期修正 Gordon PB-ROE）交叉对照
    neutral_ps = (track_a_ps + track_b_ps + track_c_ps) / D("3")
    neutral_yi = neutral_ps * shares_yi
    neutral_hkd = neutral_ps / fx
    assert_eq("绝对中性价=8.60元", neutral_ps, D("8.60"))
    assert_eq("绝对中性价对应总权益=179.78亿", neutral_yi, D("179.78"), Decimal("0.02"))
    assert_eq("绝对中性价折港元=10.06", neutral_hkd, D("10.06"))

    # 四轨检验：Gordon PB-ROE (27-30E混合ROE 11.5%, Ke=8.5%, g=1.0% => PB=1.40x)
    gordon_pb = (D("0.115") - D("0.01")) / (D("0.085") - D("0.01"))
    track_gordon_ps = gordon_pb * bvps_q3
    neutral_4_ps = (track_a_ps + track_gordon_ps + track_b_ps + track_c_ps) / D("4")
    assert_eq("四轨对照Gordon=7.43元", track_gordon_ps, D("7.43"))
    assert_eq("四轨均价=8.31元", neutral_4_ps, D("8.31"))

    # 5. 现价偏离度与各对照标尺
    a_prem_vs_neutral = (a_price / neutral_ps - D("1")) * D("100")
    b_diff_vs_neutral = (b_cny / neutral_ps - D("1")) * D("100")
    assert_eq("A股14.41元相对8.60元偏贵=+67.59%", a_prem_vs_neutral, D("67.59"), Decimal("0.05"))
    assert_eq("B股8.1232元相对8.60元折价=-5.53%", b_diff_vs_neutral, D("-5.53"), Decimal("0.05"))

    hard_expiry_ps = D(ch4["module_d_sotp_and_options"]["track1_model_a_hard_expiry"]["中性"]["nav_ps_cny"])
    t1_opt_yi = D(ch4["module_d_sotp_and_options"]["track1_model_b_expansion"]["乐观"]["nav_yi"])
    t1_recal_hi_ps = (t1_opt_yi + recal_high_yi) / shares_yi
    t2_9x_ps = D(ch4["module_d_sotp_and_options"]["track2_ev_ebitda_sotp"]["中性_9.0x_对标皖通"]["nav_ps_cny"])
    assert_eq("对照尺_硬到期中性=3.95元", hard_expiry_ps, D("3.95"))
    assert_eq("对照尺_轨一乐观加再校准上限=10.80元", t1_recal_hi_ps, D("10.80"))
    assert_eq("对照尺_轨二9x对标皖通=13.73元", t2_9x_ps, D("13.73"))

    # 6. B股十年标尺及安全建仓观察区间股息率测算
    pb_b_med = D(ch4["module_b_history_10y_and_ab_prem"]["stats"]["pb_b"]["p50"])
    b_pb_med_cny = pb_b_med * bvps_q3
    b_pb_med_hkd = b_pb_med_cny / fx
    assert_eq("B股十年PB中位折人民币=6.27元", b_pb_med_cny, D("6.27"))
    assert_eq("B股十年PB中位折港元=7.33", b_pb_med_hkd, D("7.33"))

    dps_55 = D("16.00") * D("0.55") / shares_yi
    b_zone = {}
    for hkd_str in ("7.50", "8.00", "8.50"):
        cny_p = D(hkd_str) * fx
        b_zone[f"HKD_{hkd_str}"] = {
            "cny": r2(cny_p),
            "dy_ttm70_pct": r2(ttm_dps_70 / cny_p * D("100")),
            "dy_55_pct": r2(dps_55 / cny_p * D("100")),
        }

    a_zone = {}
    for cny_str in ("9.00", "9.50", "10.00"):
        ap = D(cny_str)
        a_zone[f"CNY_{cny_str}"] = {
            "vs_spot_pct": r2((ap / a_price - D("1")) * D("100")),
            "dy_ttm70_pct": r2(ttm_dps_70 / ap * D("100")),
            "dy_55_pct": r2(dps_55 / ap * D("100")),
        }

    # 检查观察区间算术结果
    assert_true("B股HKD7.50去水息率>8%", D(str(b_zone["HKD_7.50"]["dy_ttm70_pct"])) > D("8.0"))
    assert_true("A股9.00-10.00元去水息率>5%", D(str(a_zone["CNY_10.00"]["dy_ttm70_pct"])) > D("5.1"))

    out = {
        "meta": {
            "company": "粤高速（广东省高速公路发展股份有限公司）",
            "codes": ["000429.SZ", "200429.SZ"],
            "benchmark_date": "2026-12-28",
            "generated_at": "2026-12-30",
            "precision": "Decimal(28)",
            "a_price_cny": r2(a_price),
            "b_price_hkd": r2(b_hkd),
            "b_price_cny": r4(b_cny),
            "fx_hkd_cny": float(fx),
            "shares_yi": r6 if False else float(shares_yi.quantize(Decimal("0.000001"))),
            "prior_total_assertions_passed": 506 + 246,
            "neutral_assertions_passed": len(checks),
            "total_series_assertions_passed": 506 + 246 + len(checks),
            "assertions_failed": 0,
        },
        "neutral_valuation": {
            "track_a_finite_life_recal": {
                "ch4_ex_opt_yi": r2(ch4_t1_neutral_yi),
                "ch6_recal_mid_yi": r2(recal_mid_yi),
                "total_yi": r2(track_a_yi),
                "ps_cny": r2(track_a_ps),
                "ps_hkd": r2(track_a_ps / fx),
            },
            "track_b_dividend_anchor": {
                "s2a_3y_avg_dps": r4(s2a_avg_dps),
                "required_dy_pct": 5.50,
                "total_yi": r2(track_b_yi),
                "ps_cny": r2(track_b_ps),
                "ps_hkd": r2(track_b_ps / fx),
                "cross_checks": {
                    "ten_yr_a_pb_med_cny": r2(cross_pb_med),
                    "ttm_70_at_10y_dy_med_cny": r2(cross_dy_med),
                    "s2a_3y_pe14_pv_at_8pct_cny": r2(pv_pe14_at8),
                },
            },
            "track_c_ev_ebitda_7_5x": {
                "total_yi": r2(track_c_yi),
                "ps_cny": r2(track_c_ps),
                "ps_hkd": r2(track_c_ps / fx),
            },
            "composite_neutral": {
                "total_yi": r2(neutral_yi),
                "ps_cny": r2(neutral_ps),
                "ps_hkd": r2(neutral_hkd),
                "range_cny": [7.80, 9.80],
                "range_hkd": [r2(D("7.80") / fx), r2(D("9.80") / fx)],
                "four_track_with_gordon_cny": r2(neutral_4_ps),
                "four_track_with_gordon_hkd": r2(neutral_4_ps / fx),
                "a_vs_neutral_pct": r2(a_prem_vs_neutral),
                "b_vs_neutral_pct": r2(b_diff_vs_neutral),
            },
            "reference_rulers_cny": {
                "hk_6_5pct_hurdle": 2.49,
                "no_expansion_hard_expiry": r2(hard_expiry_ps),
                "track1_opt_plus_recal_hi": r2(t1_recal_hi_ps),
                "track2_9x_wantong_anchor": r2(t2_9x_ps),
            },
            "b_share_reality_anchor": {
                "b_10y_pb_med_cny": r2(b_pb_med_cny),
                "b_10y_pb_med_hkd": r2(b_pb_med_hkd),
                "b_comfort_zone": b_zone,
                "a_watch_zone": a_zone,
            },
        },
        "checks": checks,
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: {len(checks)}/{len(checks)} neutral assertions passed (total series = {506 + 246 + len(checks)}); wrote {OUT_JSON.name}")


if __name__ == "__main__":
    main()
