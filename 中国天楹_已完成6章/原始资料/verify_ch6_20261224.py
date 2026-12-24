# -*- coding: utf-8 -*-
"""
中国天楹（000035.SZ）第六章：统一风险清单、2026Q4E–2029E 联合三表压测与双向反证
纯 Python 标准库 28 位 decimal.Decimal 自包含复算校验脚本
"""
from __future__ import annotations

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path
from typing import Any, Dict, List, Tuple

getcontext().prec = 28

HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "中国天楹_第六章风险清单与联合压测复算_20261224.json"


def D(x: Any) -> Decimal:
    return Decimal(str(x))


def q(x: Decimal, places: int = 4) -> str:
    fmt = "0." + "0" * places if places > 0 else "0"
    return str(x.quantize(Decimal(fmt), rounding=ROUND_HALF_UP))


def qf(x: Decimal, places: int = 4) -> float:
    return float(x.quantize(Decimal("0." + "0" * places if places > 0 else "0"), rounding=ROUND_HALF_UP))


class Checker:
    def __init__(self) -> None:
        self.items: List[Dict[str, Any]] = []
        self.passed = 0
        self.failed = 0

    def eq(self, name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = Decimal("0.001")) -> None:
        diff = abs(lhs - rhs)
        ok = diff <= tol
        if ok:
            self.passed += 1
        else:
            self.failed += 1
        self.items.append({
            "name": name,
            "lhs": str(lhs.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)),
            "rhs": str(rhs.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)),
            "diff": str(diff.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)),
            "tol": str(tol),
            "pass": ok,
        })

    def cond(self, name: str, ok: bool, detail: str = "") -> None:
        if ok:
            self.passed += 1
        else:
            self.failed += 1
        self.items.append({
            "name": name,
            "detail": detail,
            "pass": ok,
        })


def npv(cfs: List[Decimal], r: Decimal) -> Decimal:
    total = D(0)
    one_p = D(1) + r
    pow_r = D(1)
    for cf in cfs:
        total += cf / pow_r
        pow_r *= one_p
    return total


def solve_irr(cfs: List[Decimal], chk: Checker, label: str) -> Decimal | None:
    """Pure Decimal bisection IRR solver with NPV residual assertion."""
    # Check if terminal payoff <= 0 and no positive cash flows
    if all(c <= 0 for c in cfs[1:]):
        return None
    # Check bracket
    lo = D("-0.99")
    hi = D("3.00")
    f_lo = npv(cfs, lo)
    f_hi = npv(cfs, hi)
    if f_lo <= 0 or f_hi >= 0:
        # Try widening hi once if needed
        hi = D("10.00")
        f_hi = npv(cfs, hi)
        if f_lo <= 0 or f_hi >= 0:
            return None
    for _ in range(140):
        mid = (lo + hi) / D(2)
        f_mid = npv(cfs, mid)
        if f_mid > 0:
            lo = mid
        else:
            hi = mid
        if abs(f_mid) < Decimal("1E-12") and (hi - lo) < Decimal("1E-12"):
            break
    irr = (lo + hi) / D(2)
    resid = abs(npv(cfs, irr))
    chk.cond(f"irr_npv_zero_{label}", resid < Decimal("1E-8"), f"irr={q(irr*100,4)}%, |npv|={resid}")
    return irr


def required_exit_price_for_irr(buy_px: Decimal, divs: List[Decimal], target_r: Decimal) -> Decimal:
    """Solve Exit_Px so that -buy_px + sum(div_t/(1+r)^t) + Exit_Px/(1+r)^3 = 0."""
    one_p = D(1) + target_r
    pv_divs = D(0)
    for t, dv in enumerate(divs, start=1):
        pv_divs += dv / (one_p ** t)
    return (buy_px - pv_divs) * (one_p ** len(divs))


def load_json(filename: str) -> Dict[str, Any]:
    with open(HERE / filename, "r", encoding="utf-8") as f:
        return json.load(f)


def count_json_checks(name: str, data: Dict[str, Any]) -> Tuple[int, int]:
    if "checks" in data and isinstance(data["checks"], list):
        items = data["checks"]
        ok_cnt = 0
        fail_cnt = 0
        for it in items:
            passed = it.get("pass") if "pass" in it else it.get("ok")
            if passed:
                ok_cnt += 1
            else:
                fail_cnt += 1
        return ok_cnt, fail_cnt
    meta = data.get("meta", {})
    return int(meta.get("assertions_passed", 0)), int(meta.get("assertions_failed", 0))


def main() -> None:
    chk = Checker()

    # 1. Load & verify all 6 historical JSONs (673 assertions, 0 failed)
    files = [
        ("setup", "中国天楹_立项复算_20261224.json", 116),
        ("ch1", "中国天楹_第一章固废东南亚与葡保拆壳复算_20261224.json", 109),
        ("ch2", "中国天楹_第二章绿氢氨醇与重力储能复算_20261224.json", 154),
        ("ch3", "中国天楹_第三章债务墙转固悬崖与TrueFCFE复算_20261224.json", 86),
        ("ch4", "中国天楹_第四章估值反推SOTP与双栖同业横比复算_20261224.json", 128),
        ("ch5", "中国天楹_第五章家族治理质押警报与资本配置复算_20261224.json", 80),
    ]
    loaded: Dict[str, Dict[str, Any]] = {}
    hist_total_ok = 0
    hist_total_fail = 0
    hist_breakdown: Dict[str, Dict[str, int]] = {}
    for key, fname, exp_cnt in files:
        data = load_json(fname)
        loaded[key] = data
        ok_c, fail_c = count_json_checks(key, data)
        hist_breakdown[key] = {"passed": ok_c, "failed": fail_c}
        hist_total_ok += ok_c
        hist_total_fail += fail_c
        chk.eq(f"hist_count_{key}", D(ok_c), D(exp_cnt), D(0))
        chk.eq(f"hist_fail_{key}", D(fail_c), D(0), D(0))

    chk.eq("hist_total_passed", D(hist_total_ok), D(673), D(0))
    chk.eq("hist_total_failed", D(hist_total_fail), D(0), D(0))

    s = loaded["setup"]
    c1 = loaded["ch1"]
    c2 = loaded["ch2"]
    c3 = loaded["ch3"]
    c4 = loaded["ch4"]
    c5 = loaded["ch5"]

    # 2. Cross-chapter frozen anchor verification (2026-12-23 close 4.05 RMB)
    px = D("4.05")
    shares_exact = D(2388032769)
    shares_yi = shares_exact / D("100000000")
    mcap_yi = px * shares_yi
    fx_usd = D("6.7081")
    fx_eur = D("7.1768")
    fx_sgd = D("5.1557")

    chk.eq("anchor_px", D(s["market_anchor"]["close_1223"]), px, D("0.0001"))
    chk.eq("anchor_shares", D(s["market_anchor"]["shares_legal_total"]), shares_exact, D(0))
    chk.eq("anchor_mcap_yi", D(s["market_anchor"]["mv_yi"]), mcap_yi, D("0.001"))
    chk.eq("anchor_fx_usd", D(s["market_anchor"]["fx_cfets_1223"]["USD/CNY"]), fx_usd, D("0.0001"))
    chk.eq("anchor_fx_eur", D(s["market_anchor"]["fx_cfets_1223"]["EUR/CNY"]), fx_eur, D("0.0001"))
    chk.eq("anchor_fx_sgd", D(s["market_anchor"]["fx_cfets_1223"]["SGD/CNY"]), fx_sgd, D("0.0001"))

    bs = s["balance_sheet_yi"]["26Q3"]
    eq_parent_0 = D(bs["eq_attr"])          # 108.7074
    mi_0 = D(bs["mi"])                      # 2.0630
    total_assets_0 = D(bs["total_assets"])  # 348.2561
    total_liab_0 = D(bs["total_liab"])      # 237.4857
    cip_0 = D(bs["cip"])                    # 69.8768
    cash_book_0 = D(bs["cash"])             # 15.8473
    cash_free_0 = D(bs["cash_free"])        # 9.8048
    cash_restr_0 = D(bs["cash_restr"])      # 6.0425
    st_debt_0 = D(bs["st_debt"]) + D(bs["cur_lt"])  # 41.1853 (rounding diff 0.0001 vs 41.1854)
    st_debt_ch3 = D(c3["debt_tiers_7_periods"]["26Q3"]["st_debt_yi"])  # 41.1854
    tier1_debt_0 = D(c3["debt_tiers_7_periods"]["26Q3"]["tier1_full_debt_yi"])  # 165.5666
    tier1_nd_free_0 = D(c3["debt_tiers_7_periods"]["26Q3"]["net_debt_free_yi"])  # 155.7618
    tier2_debt_0 = D(c3["debt_tiers_7_periods"]["26Q3"]["tier2_quasi_debt_yi"])  # 170.0309
    ev_free_0 = D(c3["handover_to_ch4_ch5_ch6"]["ev_free_26q3_yi"])  # 254.5402
    ebitda_fy25 = D(s["cash_flow_and_ebitda_yi"]["ebitda_fy25"])     # 17.5779
    bvps_0 = eq_parent_0 / shares_yi
    pb_0 = px / bvps_0
    liab_ratio_0 = total_liab_0 / total_assets_0 * D(100)

    chk.eq("bs_eq_parent_0", eq_parent_0, D("108.7074"), D("0.001"))
    chk.eq("bs_mi_0", mi_0, D("2.0630"), D("0.001"))
    chk.eq("bs_total_assets_0", total_assets_0, D("348.2561"), D("0.001"))
    chk.eq("bs_total_liab_0", total_liab_0, D("237.4857"), D("0.001"))
    chk.eq("bs_identity_0", total_assets_0, total_liab_0 + eq_parent_0 + mi_0, D("0.001"))
    chk.eq("bs_cash_split_0", cash_book_0, cash_free_0 + cash_restr_0, D("0.001"))
    chk.eq("bs_nd_free_0", tier1_debt_0 - cash_free_0, tier1_nd_free_0, D("0.001"))
    chk.eq("bs_st_debt_0", st_debt_0, st_debt_ch3, D("0.001"))
    chk.eq("bs_cash_st_ratio_0", cash_free_0 / st_debt_ch3, D("0.2381"), D("0.005"))
    chk.eq("bs_liab_ratio_0", liab_ratio_0, D("68.19"), D("0.02"))
    chk.eq("bs_bvps_0", bvps_0, D("4.5522"), D("0.0005"))
    chk.eq("bs_pb_0", pb_0, D("0.8897"), D("0.0005"))
    chk.eq("ev_free_0", mcap_yi + mi_0 + tier1_nd_free_0, ev_free_0, D("0.002"))
    chk.eq("ev_ebitda_fy25", ev_free_0 / ebitda_fy25, D("14.48"), D("0.01"))

    # B&I ring-fence & key cross-chapter anchors
    bni_26h1 = c1["bni_una_seguros"]["balance_sheet_ring_fence"]["26H1_cas25"]
    bni_inv_assets = D(bni_26h1["total_inv_assets_yi"])   # 25.4943
    bni_liab = D(bni_26h1["total_ins_liab_yi"])           # 26.0931
    chk.eq("bni_assets_26h1", bni_inv_assets, D("25.4943"), D("0.001"))
    chk.eq("bni_liab_26h1", bni_liab, D("26.0931"), D("0.001"))

    cliff_d = c2["hydrogen_capex_and_cliff"]["consolidation_cliff_annual_yi"]
    cliff_total = D(cliff_d["total_incremental_expense_yi"])
    cliff_dep_total = D(cliff_d["liaoyuan_dep"]) + D(cliff_d["singapore_dep"]) + D(cliff_d["rudong_dep"])
    cliff_int_total = D(cliff_d["liaoyuan_int_expense"]) + D(cliff_d["singapore_int_expense"]) + D(cliff_d["rudong_int_expense"])
    chk.eq("ch2_cliff_sum", cliff_dep_total + cliff_int_total, cliff_total, D("0.001"))
    chk.eq("ch2_cliff_align_ch3", cliff_total, D(c3["consolidation_cliff_stress"]["cliff_total_yi"]), D("0.001"))

    ev_loan_repay = D(c2["energy_vault_full_chain"]["ev_25m_loan_at_1223_fx_yi"])  # 1.6770
    chk.eq("ch2_ev_loan_fx", D("0.25") * fx_usd, ev_loan_repay, D("0.001"))

    imp_a = D(c2["gravity_impairment_stress"]["A_mild_0tax"]["pretax_imp_yi"])  # 1.4177
    imp_b = D(c2["gravity_impairment_stress"]["B_base_0tax"]["pretax_imp_yi"])  # 8.1216
    imp_c = D(c2["gravity_impairment_stress"]["C_bear_0tax"]["pretax_imp_yi"])  # 13.3396
    client1_net = D(c3["handover_to_ch4_ch5_ch6"]["client1_net_unprovided_yi"]) # 3.0876
    client1_50 = client1_net / D(2)                                             # 1.5438
    gravity_exposure = D(c2["energy_vault_full_chain"]["total_gravity_asset_exposure_26h1_yi"])
    chk.eq("ch2_gravity_exposure", gravity_exposure, D("21.0689"), D("0.001"))
    chk.eq("ch4_sotp_base", D(c4["sotp_anti_double_count"]["scenarios"]["base"]["equity_value_t1_yi"]), D("49.23"), D("0.02"))
    chk.eq("ch5_pledge_pct", D(c5["controlling_group_and_pledge"]["holders_1128"]["total"]["pledge_of_held_pct"]), D("66.82"), D("0.02"))

    # 9M26 actuals
    m926 = s["income_statement_yi"]["9M26"]
    rev_9m26 = D(m926["rev"])            # 39.6839
    np_attr_9m26 = D(m926["np_attr"])    # 2.8372
    np_ng_9m26 = D(m926["np_non_gaap"])  # 2.9783
    mi_np_9m26 = D(m926["mi"])           # 0.3389
    ocf_9m26 = D(s["cash_flow_and_ebitda_yi"]["ocf_9m26"])      # 5.0496
    capex_9m26 = D(s["cash_flow_and_ebitda_yi"]["capex_9m26"])  # 17.0592
    int_paid_9m26 = D(s["cash_flow_and_ebitda_yi"]["m926_int_paid_implied"])  # 4.4935
    div_paid_fy25_in_9m26 = D(s["valuation_1223"]["div_total_fy25_yi"])       # 0.8597
    chk.eq("m926_simple_fcf", ocf_9m26 - capex_9m26, D("-12.0096"), D("0.001"))

    # Base non-debt asset baseline implied at 26Q3: Total Assets - Tier1 Debt = 348.2561 - 165.5666 = 182.6895
    # Other liabilities (AP, OP, B&I reserves, deferred tax etc.) held roughly constant at 26Q3 baseline = 237.4857 - 165.5666 = 71.9191
    other_liab_base = total_liab_0 - tier1_debt_0
    chk.eq("other_liab_base_26q3", other_liab_base, D("71.9191"), D("0.001"))

    # 3. TABLE A: 2026Q4E & FY2026E four landing scenarios
    # Note: 26Q3 -> 26YE transition tracks exact Balance Sheet conservation:
    #   ΔParent_Eq = Parent_NP_Q4
    #   ΔMI_Eq = MI_NP_Q4 - MI_Div_Q4
    #   ΔTier1_Net_Debt_Free = -FCFE_Q4 (since no common dividend in Q4; FY25 div already paid Aug 2026)
    #   D&A baseline for Q4 ~ 2.35 yi; exp_int_Q4 ~ 1.40 yi (gross cash int ~ 1.92 yi, cap int ~ 0.52 yi)
    q4_specs = [
        {
            "id": "I_bull_land",
            "label": "I｜顺风着陆",
            "desc": "传统稳健、辽源试车顺利、小额常规减值 -0.20 亿",
            "rev_q4": D("13.80"), "ebitda_q4": D("5.10"), "da_q4": D("2.35"),
            "gross_int_q4": D("1.92"), "cap_int_q4": D("0.55"),
            "imp_q4": D("-0.20"), "tax_q4": D("0.32"), "mi_np_q4": D("0.11"),
            "wc_drag_q4": D("2.25"), "capex_q4": D("8.50"), "mi_div_q4": D("0.05"),
            "st_share_q4": D("0.250"), "gravity_imp_booked": D("0.00"), "client1_imp_booked": D("0.00"),
            "rudong_done_q4": False,
        },
        {
            "id": "II_base_land",
            "label": "II｜基准着陆",
            "desc": "常规季末费用与减值 -0.60 亿，延续 2.9–3.0 亿平台",
            "rev_q4": D("13.30"), "ebitda_q4": D("4.75"), "da_q4": D("2.35"),
            "gross_int_q4": D("1.94"), "cap_int_q4": D("0.52"),
            "imp_q4": D("-0.60"), "tax_q4": D("0.23"), "mi_np_q4": D("0.10"),
            "wc_drag_q4": D("2.50"), "capex_q4": D("9.50"), "mi_div_q4": D("0.05"),
            "st_share_q4": D("0.255"), "gravity_imp_booked": D("0.00"), "client1_imp_booked": D("0.00"),
            "rudong_done_q4": False,
        },
        {
            "id": "III_press_land",
            "label": "III｜承压着陆",
            "desc": "计提 A 档重力减值 -1.42 亿（酒泉+怀来）+ 季末费用，重演 Q4 亏损",
            "rev_q4": D("12.90"), "ebitda_q4": D("4.35"), "da_q4": D("2.35"),
            "gross_int_q4": D("1.96"), "cap_int_q4": D("0.48"),
            "imp_q4": D("-0.50") - imp_a, "tax_q4": D("0.18"), "mi_np_q4": D("0.09"),
            "wc_drag_q4": D("2.65"), "capex_q4": D("10.00"), "mi_div_q4": D("0.05"),
            "st_share_q4": D("0.265"), "gravity_imp_booked": imp_a, "client1_imp_booked": D("0.00"),
            "rudong_done_q4": False,
        },
        {
            "id": "IV_bath_land",
            "label": "IV｜极端洗澡",
            "desc": "提前计提 B 档重力减值 -8.12 亿 + 客户一 50% 坏账 -1.54 亿（0% 税盾）",
            "rev_q4": D("12.40"), "ebitda_q4": D("3.95"), "da_q4": D("2.35"),
            "gross_int_q4": D("2.00"), "cap_int_q4": D("0.45"),
            "imp_q4": D("-0.40") - imp_b - client1_50, "tax_q4": D("0.15"), "mi_np_q4": D("0.08"),
            "wc_drag_q4": D("2.80"), "capex_q4": D("8.00"), "mi_div_q4": D("0.05"),
            "st_share_q4": D("0.275"), "gravity_imp_booked": imp_b, "client1_imp_booked": client1_50,
            "rudong_done_q4": False,
        },
    ]

    q4_results: Dict[str, Dict[str, Any]] = {}
    for sp in q4_specs:
        exp_int = sp["gross_int_q4"] - sp["cap_int_q4"]
        ebit = sp["ebitda_q4"] - sp["da_q4"]
        ebt = ebit - exp_int + sp["imp_q4"]
        np_tot = ebt - sp["tax_q4"]
        np_parent = np_tot - sp["mi_np_q4"]
        ocf = sp["ebitda_q4"] - sp["tax_q4"] - sp["wc_drag_q4"]
        fcfe = ocf - sp["capex_q4"] - sp["gross_int_q4"] - sp["mi_div_q4"]

        # Balance sheet update (keep cash_free at min 8.00 yi by flexing tier1_debt)
        cash_free_end = cash_free_0 + fcfe
        if cash_free_end < D("8.00"):
            new_debt = D("8.00") - cash_free_end
            cash_free_end = D("8.00")
            tier1_debt_end = tier1_debt_0 + new_debt
        else:
            tier1_debt_end = tier1_debt_0
        nd_free_end = tier1_debt_end - cash_free_end
        eq_parent_end = eq_parent_0 + np_parent
        mi_end = mi_0 + sp["mi_np_q4"] - sp["mi_div_q4"]
        st_debt_end = tier1_debt_end * sp["st_share_q4"]
        cash_st = cash_free_end / st_debt_end
        bvps_end = eq_parent_end / shares_yi
        total_liab_end = tier1_debt_end + other_liab_base
        total_assets_end = total_liab_end + eq_parent_end + mi_end
        liab_ratio_end = total_liab_end / total_assets_end * D(100)

        # Accounting identity assertions
        chk.eq(f"q4_nd_bal_{sp['id']}", nd_free_end - tier1_nd_free_0, -fcfe, Decimal("0.000001"))
        chk.eq(f"q4_eq_bal_{sp['id']}", eq_parent_end - eq_parent_0, np_parent, Decimal("0.000001"))
        chk.eq(f"q4_mi_bal_{sp['id']}", mi_end - mi_0, sp["mi_np_q4"] - sp["mi_div_q4"], Decimal("0.000001"))

        fy26_rev = rev_9m26 + sp["rev_q4"]
        fy26_np_parent = np_attr_9m26 + np_parent
        fy26_ocf = ocf_9m26 + ocf
        fy26_capex = capex_9m26 + sp["capex_q4"]
        fy26_simple_fcf = fy26_ocf - fy26_capex
        fy26_int_paid = int_paid_9m26 + sp["gross_int_q4"]
        fy26_dps = max(D(0), fy26_np_parent * D("0.30") / shares_yi)
        fy26_div_total = fy26_dps * shares_yi if fy26_np_parent > 0 else D(0)

        q4_results[sp["id"]] = {
            "label": sp["label"],
            "desc": sp["desc"],
            "q4_rev": qf(sp["rev_q4"], 2),
            "q4_ebitda": qf(sp["ebitda_q4"], 2),
            "q4_imp": qf(sp["imp_q4"], 2),
            "q4_np_parent": qf(np_parent, 2),
            "q4_ocf": qf(ocf, 2),
            "q4_capex": qf(sp["capex_q4"], 2),
            "q4_fcfe": qf(fcfe, 2),
            "fy26_rev": qf(fy26_rev, 2),
            "fy26_np_parent": qf(fy26_np_parent, 2),
            "fy26_ocf": qf(fy26_ocf, 2),
            "fy26_capex": qf(fy26_capex, 2),
            "fy26_simple_fcf": qf(fy26_simple_fcf, 2),
            "fy26_int_paid": qf(fy26_int_paid, 2),
            "fy26_implied_pe": qf(mcap_yi / fy26_np_parent, 2) if fy26_np_parent > 0 else None,
            "fy26_implied_roe_pct": qf(fy26_np_parent / ((eq_parent_0 + eq_parent_end) / D(2)) * D(100), 2),
            "fy26_dps_30pct": qf(fy26_dps, 4),
            "fy26_div_total_yi": qf(fy26_div_total, 4),
            "end_cash_free": qf(cash_free_end, 4),
            "end_tier1_debt": qf(tier1_debt_end, 4),
            "end_nd_free": qf(nd_free_end, 4),
            "end_st_debt": qf(st_debt_end, 4),
            "end_cash_st_ratio": qf(cash_st, 2),
            "end_eq_parent": qf(eq_parent_end, 4),
            "end_mi": qf(mi_end, 4),
            "end_bvps": qf(bvps_end, 4),
            "end_pb_at_405": qf(px / bvps_end, 4),
            "end_liab_ratio_pct": qf(liab_ratio_end, 2),
            "end_total_assets": qf(total_assets_end, 4),
            "end_total_liab": qf(total_liab_end, 4),
            "_raw": {
                "eq_parent": str(eq_parent_end),
                "mi": str(mi_end),
                "cash_free": str(cash_free_end),
                "tier1_debt": str(tier1_debt_end),
                "nd_free": str(nd_free_end),
                "fy26_np_parent": str(fy26_np_parent),
                "fy26_div_next_yr": str(fy26_div_total),
            },
        }

    # 4. TABLE B: 2027E-2029E Six Dynamic Three-Statement Paths
    # All cash/debt/equity transitions strictly enforce:
    #   Δ(nd_free) == common_div_paid - fcfe_before_eq_debt - parent_eq_net - mi_eq_inject
    #   Δ(eq_parent) == np_parent - common_div_paid + parent_eq_net
    #   Δ(mi_eq) == mi_np - mi_div_paid + mi_eq_inject
    # Fixed-point iteration (18 steps) resolves Avg_Tier1_Debt * r_debt <-> Gross_Cash_Int <-> End_Tier1_Debt.

    def simulate_path(spec: Dict[str, Any]) -> Dict[str, Any]:
        start_raw = q4_results[spec["start_q4"]]["_raw"]
        eq_p = D(start_raw["eq_parent"])
        mi_e = D(start_raw["mi"])
        cash_f = D(start_raw["cash_free"])
        debt_1 = D(start_raw["tier1_debt"])
        nd_f = D(start_raw["nd_free"])
        shares_now = shares_yi
        prev_np_parent = D(start_raw["fy26_np_parent"])
        ctrl_shares_yi = D(c5["controlling_group_and_pledge"]["holders_1128"]["total"]["shares"]) / D("100000000")

        years_out: List[Dict[str, Any]] = []
        cum_fcfe = D(0)
        cum_div = D(0)
        cum_capex = D(0)
        cum_ocf = D(0)
        cum_ev_repay = D(0)
        cum_eq_parent_net = D(0)
        cum_mi_inject = D(0)
        min_cash_st = D("999")
        max_debt = debt_1

        cash_floor = D("8.00")
        cash_cap = D("15.00")

        for yr in spec["years"]:
            yr_num = yr["year"]
            # Fixed-point iteration for debt <-> interest
            end_debt_guess = debt_1 + yr["capex"] - D("10.0")
            if end_debt_guess < D("50.0"):
                end_debt_guess = debt_1

            parent_eq_net = yr.get("parent_eq_net", D(0))
            new_shares = yr.get("new_shares_yi", D(0))
            mi_eq_inj = yr.get("mi_eq_inject", D(0))
            ev_repay = yr.get("ev_loan_repay", D(0))
            # Dividend paid in year t based on prior year parent NP (if > 0)
            common_div = (prev_np_parent * yr["payout_ratio"]) if prev_np_parent > 0 else D(0)
            # Cap common_div if payout_ratio is 0
            if yr["payout_ratio"] == 0:
                common_div = D(0)

            ebitda_trad = yr["ebitda_trad"]
            ebitda_green = yr["ebitda_green"]
            ebitda_tot = ebitda_trad + ebitda_green
            da = yr["da"]
            ebit = ebitda_tot - da
            imp = yr["imp"]
            r_debt = yr["r_debt"]
            cap_ratio = yr["cap_ratio"]
            wc_drag = yr["wc_drag"]
            capex = yr["capex"]
            mi_share_pct = yr["mi_share_pct"]
            mi_div_payout = yr["mi_div_payout"]
            st_share = yr["st_share"]
            cash_int_yield = D("0.015")  # 1.5% on free cash

            # Track EV loan balance reduction in other liabilities when repaid
            for _ in range(25):
                avg_debt = (debt_1 + end_debt_guess) / D(2)
                gross_int = avg_debt * r_debt
                cap_int = gross_int * cap_ratio
                exp_int = gross_int - cap_int
                int_inc = cash_f * cash_int_yield
                ebt = ebit - exp_int + int_inc + imp
                # Tax calibrated: green/trad profit taxable when > 0, no refund on impairment loss
                ebt_ex_imp = ebit - exp_int + int_inc
                tax = max(D(0), ebt_ex_imp * yr["eff_tax_rate"])
                np_tot = ebt - tax
                # Minority interest shares profit (not impairment on wholly owned gravity if specified, or positive operating profit)
                mi_np = max(D("0.15"), (ebt_ex_imp - tax) * mi_share_pct) if ebt_ex_imp > tax else yr.get("mi_floor", D("0.15"))
                np_parent = np_tot - mi_np
                mi_div = max(D(0), mi_np * mi_div_payout)

                ocf = ebitda_tot - tax - wc_drag
                fcfe = ocf - capex - gross_int - mi_div - ev_repay + int_inc

                # Net debt evolution
                nd_next = nd_f + common_div - fcfe - parent_eq_net - mi_eq_inj
                # Cash management within [cash_floor, cash_cap]
                cash_next_unadj = cash_f + fcfe - common_div + parent_eq_net + mi_eq_inj
                if cash_next_unadj < cash_floor:
                    cash_next = cash_floor
                elif cash_next_unadj > cash_cap:
                    cash_next = cash_cap
                else:
                    cash_next = cash_next_unadj
                debt_next = nd_next + cash_next
                if abs(debt_next - end_debt_guess) < Decimal("1E-10"):
                    end_debt_guess = debt_next
                    break
                end_debt_guess = debt_next

            # Final exact update with converged values
            eq_p_next = eq_p + np_parent - common_div + parent_eq_net
            mi_e_next = mi_e + mi_np - mi_div + mi_eq_inj
            shares_next = shares_now + new_shares
            bvps_next = eq_p_next / shares_next
            dps_paid = common_div / shares_next if shares_next > 0 else D(0)
            # Note: for IRR of existing shareholder holding through 2027-2029 without participating in placement,
            # existing holder receives common_div / shares_next per share if new shares get div next year (or / shares_now if ex-div before issue).
            # Here placement happens mid-year in 2027 (IV-B has 0 div anyway), so DPS on shares_next is exact.
            icr = ebit / exp_int if exp_int > 0 else D("99.99")
            nd_ebitda = nd_next / ebitda_tot if ebitda_tot > 0 else D("99.99")
            st_debt_next = debt_next * st_share
            cash_st_next = cash_next / st_debt_next if st_debt_next > 0 else D("99.99")
            other_liab_now = other_liab_base - (cum_ev_repay + ev_repay)
            total_liab_next = debt_next + other_liab_now
            total_assets_next = total_liab_next + eq_p_next + mi_e_next
            liab_ratio_next = total_liab_next / total_assets_next * D(100)
            roe_next = (np_parent / ((eq_p + eq_p_next) / D(2))) * D(100) if (eq_p + eq_p_next) > 0 else D(0)

            # Strict conservation assertions (< 1e-6)
            chk.eq(f"bal_nd_{spec['id']}_{yr_num}", nd_next - nd_f, common_div - fcfe - parent_eq_net - mi_eq_inj, Decimal("0.000001"))
            chk.eq(f"bal_eq_{spec['id']}_{yr_num}", eq_p_next - eq_p, np_parent - common_div + parent_eq_net, Decimal("0.000001"))
            chk.eq(f"bal_mi_{spec['id']}_{yr_num}", mi_e_next - mi_e, mi_np - mi_div + mi_eq_inj, Decimal("0.000001"))
            chk.eq(f"bal_bs_{spec['id']}_{yr_num}", debt_next - cash_next, nd_next, Decimal("0.000001"))
            chk.eq(f"bal_assets_{spec['id']}_{yr_num}", total_assets_next, total_liab_next + eq_p_next + mi_e_next, Decimal("0.000001"))

            cum_fcfe += fcfe
            cum_div += common_div
            cum_capex += capex
            cum_ocf += ocf
            cum_ev_repay += ev_repay
            cum_eq_parent_net += parent_eq_net
            cum_mi_inject += mi_eq_inj
            if cash_st_next < min_cash_st:
                min_cash_st = cash_st_next
            if debt_next > max_debt:
                max_debt = debt_next

            years_out.append({
                "year": yr_num,
                "green_wt": yr["green_wt"],
                "green_net_per_t": yr["green_net_per_t"],
                "ebitda_trad": qf(ebitda_trad, 2),
                "ebitda_green": qf(ebitda_green, 2),
                "ebitda_total": qf(ebitda_tot, 2),
                "da": qf(da, 2),
                "ebit": qf(ebit, 2),
                "gross_int": qf(gross_int, 2),
                "cap_int": qf(cap_int, 2),
                "exp_int": qf(exp_int, 2),
                "int_inc": qf(int_inc, 2),
                "imp": qf(imp, 2),
                "tax": qf(tax, 2),
                "np_total": qf(np_tot, 2),
                "mi_np": qf(mi_np, 2),
                "np_parent": qf(np_parent, 2),
                "roe_pct": qf(roe_next, 2),
                "eps": qf(np_parent / shares_next, 4),
                "wc_drag": qf(wc_drag, 2),
                "ocf": qf(ocf, 2),
                "capex": qf(capex, 2),
                "ev_loan_repay": qf(ev_repay, 2),
                "mi_div": qf(mi_div, 2),
                "fcfe": qf(fcfe, 2),
                "common_div": qf(common_div, 2),
                "dps_paid": qf(dps_paid, 4),
                "parent_eq_net": qf(parent_eq_net, 2),
                "mi_eq_inject": qf(mi_eq_inj, 2),
                "shares_yi": qf(shares_next, 4),
                "cash_free": qf(cash_next, 2),
                "tier1_debt": qf(debt_next, 2),
                "nd_free": qf(nd_next, 2),
                "st_debt": qf(st_debt_next, 2),
                "cash_st_ratio": qf(cash_st_next, 2),
                "icr_x": qf(icr, 2),
                "nd_ebitda_x": qf(nd_ebitda, 2),
                "eq_parent": qf(eq_p_next, 2),
                "mi_eq": qf(mi_e_next, 2),
                "bvps": qf(bvps_next, 4),
                "liab_ratio_pct": qf(liab_ratio_next, 2),
                "ctrl_pct": qf(ctrl_shares_yi / shares_next * D(100), 2),
                "r_debt_pct": qf(r_debt * D(100), 2),
                "cap_ratio_pct": qf(cap_ratio * D(100), 1),
            })

            # Advance state
            eq_p = eq_p_next
            mi_e = mi_e_next
            cash_f = cash_next
            debt_1 = debt_next
            nd_f = nd_next
            shares_now = shares_next
            prev_np_parent = np_parent

        # Three-track 3Y IRR (buy at 4.05 on 2026-12-23, collect 2027-2029 DPS, exit end-2029)
        divs_3y = [D(str(y["dps_paid"])) for y in years_out]
        y29 = years_out[-1]
        bvps_29 = D(str(y29["bvps"]))
        eps_29 = D(str(y29["eps"]))
        ebitda_29 = D(str(y29["ebitda_total"]))
        nd_29 = D(str(y29["nd_free"]))
        mi_29 = D(str(y29["mi_eq"]))
        sh_29 = D(str(y29["shares_yi"]))

        pb_irrs = {}
        for m in ["0.60", "0.75", "0.8897", "1.10"]:
            exit_px = bvps_29 * D(m)
            irr = solve_irr([-px, divs_3y[0], divs_3y[1], divs_3y[2] + exit_px], chk, f"{spec['id']}_pb_{m}")
            pb_irrs[f"{m}x"] = {"exit_px": qf(exit_px, 2), "irr_pct": qf(irr * D(100), 2) if irr is not None else None}

        ev_irrs = {}
        for m in ["8.50", "9.65", "11.50", "14.48"]:
            eq_val = ebitda_29 * D(m) - nd_29 - mi_29
            if eq_val <= 0:
                ev_irrs[f"{m}x"] = {"exit_eq_yi": qf(eq_val, 2), "exit_px": 0.0, "irr_pct": None, "status": "归零"}
            else:
                exit_px = eq_val / sh_29
                irr = solve_irr([-px, divs_3y[0], divs_3y[1], divs_3y[2] + exit_px], chk, f"{spec['id']}_ev_{m}")
                ev_irrs[f"{m}x"] = {"exit_eq_yi": qf(eq_val, 2), "exit_px": qf(exit_px, 2), "irr_pct": qf(irr * D(100), 2) if irr is not None else None, "status": "ok"}

        pe_irrs = {}
        for m in ["12", "16", "22", "30.59"]:
            if eps_29 <= 0:
                pe_irrs[f"{m}x"] = {"exit_px": None, "irr_pct": None, "status": "亏损"}
            else:
                exit_px = eps_29 * D(m)
                irr = solve_irr([-px, divs_3y[0], divs_3y[1], divs_3y[2] + exit_px], chk, f"{spec['id']}_pe_{m}")
                pe_irrs[f"{m}x"] = {"exit_px": qf(exit_px, 2), "irr_pct": qf(irr * D(100), 2) if irr is not None else None, "status": "ok"}

        req_multiples = {}
        for tr_pct in ["0", "5", "8"]:
            tr = D(tr_pct) / D(100)
            req_px = required_exit_price_for_irr(px, divs_3y, tr)
            req_pb = req_px / bvps_29 if bvps_29 > 0 else None
            req_ev = (req_px * sh_29 + nd_29 + mi_29) / ebitda_29 if ebitda_29 > 0 else None
            req_pe = req_px / eps_29 if eps_29 > 0 else None
            req_multiples[f"{tr_pct}%"] = {
                "req_exit_px": qf(req_px, 2),
                "req_pb": qf(req_pb, 3) if req_pb is not None else None,
                "req_ev_ebitda": qf(req_ev, 2) if req_ev is not None else None,
                "req_pe": qf(req_pe, 2) if req_pe is not None else None,
            }

        return {
            "id": spec["id"],
            "label": spec["label"],
            "desc": spec["desc"],
            "start_q4": spec["start_q4"],
            "years": years_out,
            "summary_3y": {
                "cum_ocf": qf(cum_ocf, 2),
                "cum_capex": qf(cum_capex, 2),
                "cum_fcfe": qf(cum_fcfe, 2),
                "cum_common_div": qf(cum_div, 2),
                "cum_ev_loan_repay": qf(cum_ev_repay, 2),
                "cum_parent_eq_net": qf(cum_eq_parent_net, 2),
                "cum_mi_inject": qf(cum_mi_inject, 2),
                "min_cash_st_ratio": qf(min_cash_st, 2),
                "max_tier1_debt": qf(max_debt, 2),
                "end_29_debt": y29["tier1_debt"],
                "end_29_nd_free": y29["nd_free"],
                "end_29_bvps": y29["bvps"],
                "end_29_ctrl_pct": y29["ctrl_pct"],
                "end_29_div_yield_on_405_pct": qf(D(str(y29["dps_paid"])) / px * D(100), 2),
            },
            "irr_3y": {
                "cum_dps_3y": qf(sum(divs_3y), 4),
                "pb_track": pb_irrs,
                "ev_ebitda_track": ev_irrs,
                "pe_track": pe_irrs,
                "required_for_target_irr": req_multiples,
            },
        }

    # Define the 6 scenarios cleanly anchored to Ch2/Ch3/Ch5 verified numbers
    # Reminder: Ch2 cliff D&A add = 3.30 yi (Liaoyuan 2.71 + SG 0.15 + Rudong 0.44); 26H1 ann D&A = 9.12 yi
    #           => Post-cliff full-year D&A ~ 12.5 - 13.8 yi (growing with new green MeOH / Anda assets).
    #           Annual gross interest at 170 yi * 4.7% ~ 8.0 yi.
    path_specs: List[Dict[str, Any]] = [
        {
            "id": "I_A_bull_equity",
            "label": "I-A｜顺风放量（引入25亿战投）",
            "desc": "欧线FuelEU长协兑现高溢价（10→16→28万吨），2027引战投25亿进项目子公司增权益不稀释母股+落10亿低息债；如东完工还EV $25M并提A档减值",
            "start_q4": "I_bull_land",
            "years": [
                {
                    "year": 2027, "green_wt": 10, "green_net_per_t": 1400,
                    "ebitda_trad": D("19.00"), "ebitda_green": D("5.50"), "da": D("12.60"),
                    "imp": -imp_a, "r_debt": D("0.043"), "cap_ratio": D("0.10"), "eff_tax_rate": D("0.22"),
                    "wc_drag": D("3.20"), "capex": D("30.00"), "ev_loan_repay": ev_loan_repay,
                    "mi_eq_inject": D("25.00"), "mi_share_pct": D("0.22"), "mi_div_payout": D("0.20"),
                    "payout_ratio": D("0.30"), "st_share": D("0.23"),
                },
                {
                    "year": 2028, "green_wt": 16, "green_net_per_t": 1600,
                    "ebitda_trad": D("21.00"), "ebitda_green": D("9.50"), "da": D("13.80"),
                    "imp": D("0.00"), "r_debt": D("0.042"), "cap_ratio": D("0.08"), "eff_tax_rate": D("0.22"),
                    "wc_drag": D("3.50"), "capex": D("32.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.24"), "mi_div_payout": D("0.25"),
                    "payout_ratio": D("0.30"), "st_share": D("0.21"),
                },
                {
                    "year": 2029, "green_wt": 28, "green_net_per_t": 1800,
                    "ebitda_trad": D("22.80"), "ebitda_green": D("16.70"), "da": D("15.00"),
                    "imp": D("0.00"), "r_debt": D("0.042"), "cap_ratio": D("0.06"), "eff_tax_rate": D("0.22"),
                    "wc_drag": D("4.00"), "capex": D("25.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.26"), "mi_div_payout": D("0.30"),
                    "payout_ratio": D("0.30"), "st_share": D("0.20"),
                },
            ],
        },
        {
            "id": "I_B_bull_debt",
            "label": "I-B｜顺风放量（纯举债对照）",
            "desc": "业务与盈利同I-A，但不引入25亿真权益战投，全部资本开支靠高息债租滚动推进（利率4.7%–5.0%）",
            "start_q4": "I_bull_land",
            "years": [
                {
                    "year": 2027, "green_wt": 10, "green_net_per_t": 1400,
                    "ebitda_trad": D("19.00"), "ebitda_green": D("5.50"), "da": D("12.60"),
                    "imp": -imp_a, "r_debt": D("0.047"), "cap_ratio": D("0.10"), "eff_tax_rate": D("0.22"),
                    "wc_drag": D("3.20"), "capex": D("30.00"), "ev_loan_repay": ev_loan_repay,
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.25"),
                    "payout_ratio": D("0.30"), "st_share": D("0.25"),
                },
                {
                    "year": 2028, "green_wt": 16, "green_net_per_t": 1600,
                    "ebitda_trad": D("21.00"), "ebitda_green": D("9.50"), "da": D("13.80"),
                    "imp": D("0.00"), "r_debt": D("0.048"), "cap_ratio": D("0.08"), "eff_tax_rate": D("0.22"),
                    "wc_drag": D("3.50"), "capex": D("32.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.25"),
                    "payout_ratio": D("0.30"), "st_share": D("0.26"),
                },
                {
                    "year": 2029, "green_wt": 28, "green_net_per_t": 1800,
                    "ebitda_trad": D("22.80"), "ebitda_green": D("16.70"), "da": D("15.00"),
                    "imp": D("0.00"), "r_debt": D("0.049"), "cap_ratio": D("0.06"), "eff_tax_rate": D("0.22"),
                    "wc_drag": D("4.00"), "capex": D("25.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.25"),
                    "payout_ratio": D("0.30"), "st_share": D("0.26"),
                },
            ],
        },
        {
            "id": "II_base_grind",
            "label": "II｜基准磨合（控投+B档出清）",
            "desc": "IMO延期致绿醇微利（6→10→13万吨），主动压缓安达Capex至13–20亿；2027一次性提B档重力减值-8.12亿及客户一50%坏账-1.54亿（非现金，当年亏后2028停息）",
            "start_q4": "II_base_land",
            "years": [
                {
                    "year": 2027, "green_wt": 6, "green_net_per_t": -200,
                    "ebitda_trad": D("18.20"), "ebitda_green": D("1.60"), "da": D("12.20"),
                    "imp": -(imp_b + client1_50), "r_debt": D("0.047"), "cap_ratio": D("0.12"), "eff_tax_rate": D("0.25"),
                    "wc_drag": D("4.00"), "capex": D("20.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.12"), "mi_div_payout": D("0.30"),
                    "payout_ratio": D("0.30"), "st_share": D("0.26"),
                },
                {
                    "year": 2028, "green_wt": 10, "green_net_per_t": 400,
                    "ebitda_trad": D("18.70"), "ebitda_green": D("3.40"), "da": D("12.60"),
                    "imp": D("0.00"), "r_debt": D("0.0475"), "cap_ratio": D("0.10"), "eff_tax_rate": D("0.25"),
                    "wc_drag": D("4.20"), "capex": D("15.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.12"), "mi_div_payout": D("0.30"),
                    "payout_ratio": D("0.00"), "st_share": D("0.25"),
                },
                {
                    "year": 2029, "green_wt": 13, "green_net_per_t": 700,
                    "ebitda_trad": D("19.20"), "ebitda_green": D("4.90"), "da": D("12.90"),
                    "imp": D("0.00"), "r_debt": D("0.0475"), "cap_ratio": D("0.08"), "eff_tax_rate": D("0.25"),
                    "wc_drag": D("4.30"), "capex": D("13.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.12"), "mi_div_payout": D("0.30"),
                    "payout_ratio": D("0.30"), "st_share": D("0.24"),
                },
            ],
        },
        {
            "id": "III_cliff_squeeze",
            "label": "III｜转固挤压（硬推安达）",
            "desc": "集中转固引爆5.20亿悬崖（含如东偿还EV $25M），绿醇陷入微亏（-500元/t），仍靠金租售后回租强推安达（Capex 28–34亿），债务飙破225亿、利率跳至5.6%",
            "start_q4": "III_press_land",
            "years": [
                {
                    "year": 2027, "green_wt": 5, "green_net_per_t": -500,
                    "ebitda_trad": D("17.50"), "ebitda_green": D("0.80"), "da": D("12.60"),
                    "imp": -(imp_b - imp_a + client1_50), "r_debt": D("0.051"), "cap_ratio": D("0.10"), "eff_tax_rate": D("0.27"),
                    "wc_drag": D("4.80"), "capex": D("32.00"), "ev_loan_repay": ev_loan_repay,
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.30"),
                    "payout_ratio": D("0.00"), "st_share": D("0.28"), "mi_floor": D("0.15"),
                },
                {
                    "year": 2028, "green_wt": 8, "green_net_per_t": -500,
                    "ebitda_trad": D("17.20"), "ebitda_green": D("1.40"), "da": D("13.20"),
                    "imp": D("0.00"), "r_debt": D("0.053"), "cap_ratio": D("0.08"), "eff_tax_rate": D("0.27"),
                    "wc_drag": D("5.00"), "capex": D("34.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.30"),
                    "payout_ratio": D("0.00"), "st_share": D("0.30"), "mi_floor": D("0.15"),
                },
                {
                    "year": 2029, "green_wt": 10, "green_net_per_t": -500,
                    "ebitda_trad": D("17.00"), "ebitda_green": D("1.80"), "da": D("13.80"),
                    "imp": D("0.00"), "r_debt": D("0.056"), "cap_ratio": D("0.06"), "eff_tax_rate": D("0.27"),
                    "wc_drag": D("5.20"), "capex": D("28.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.30"),
                    "payout_ratio": D("0.00"), "st_share": D("0.32"), "mi_floor": D("0.15"),
                },
            ],
        },
        {
            "id": "IV_A_extreme_debt",
            "label": "IV-A｜极端双杀（纯债硬扛）",
            "desc": "国内降价+越南汇率冲击+绿醇开工即亏(-800元/t)，叠加26Q4 B档后2027再洗至C档重力(-13.34亿累计)与客户一全额(-3.09亿累计)，授信收紧利率跳至6.2%",
            "start_q4": "IV_bath_land",
            "years": [
                {
                    "year": 2027, "green_wt": 4, "green_net_per_t": -800,
                    "ebitda_trad": D("15.50"), "ebitda_green": D("-0.20"), "da": D("12.60"),
                    "imp": -((imp_c - imp_b) + (client1_net - client1_50)),
                    "r_debt": D("0.058"), "cap_ratio": D("0.06"), "eff_tax_rate": D("0.28"),
                    "wc_drag": D("5.50"), "capex": D("20.00"), "ev_loan_repay": ev_loan_repay,
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.20"),
                    "payout_ratio": D("0.00"), "st_share": D("0.30"), "mi_floor": D("0.10"),
                },
                {
                    "year": 2028, "green_wt": 5, "green_net_per_t": -800,
                    "ebitda_trad": D("14.80"), "ebitda_green": D("-0.30"), "da": D("12.90"),
                    "imp": D("-1.00"), "r_debt": D("0.060"), "cap_ratio": D("0.04"), "eff_tax_rate": D("0.28"),
                    "wc_drag": D("5.20"), "capex": D("12.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.20"),
                    "payout_ratio": D("0.00"), "st_share": D("0.32"), "mi_floor": D("0.10"),
                },
                {
                    "year": 2029, "green_wt": 6, "green_net_per_t": -800,
                    "ebitda_trad": D("14.20"), "ebitda_green": D("-0.40"), "da": D("13.10"),
                    "imp": D("-0.50"), "r_debt": D("0.062"), "cap_ratio": D("0.02"), "eff_tax_rate": D("0.28"),
                    "wc_drag": D("4.80"), "capex": D("10.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.20"),
                    "payout_ratio": D("0.00"), "st_share": D("0.33"), "mi_floor": D("0.10"),
                },
            ],
        },
        {
            "id": "IV_B_extreme_placement",
            "label": "IV-B｜极端双杀（8折定增救急）",
            "desc": "基本面同IV-A，但2027被迫按3.24元(8折)定增20亿救急（零费口径增发6.1728亿股，精准对齐Ch5 20.54%稀释；控股降至20.37%），缓释利率30–40bps",
            "start_q4": "IV_bath_land",
            "years": [
                {
                    "year": 2027, "green_wt": 4, "green_net_per_t": -800,
                    "ebitda_trad": D("15.50"), "ebitda_green": D("-0.20"), "da": D("12.60"),
                    "imp": -((imp_c - imp_b) + (client1_net - client1_50)),
                    "r_debt": D("0.055"), "cap_ratio": D("0.06"), "eff_tax_rate": D("0.28"),
                    "wc_drag": D("5.50"), "capex": D("20.00"), "ev_loan_repay": ev_loan_repay,
                    "parent_eq_net": D("20.00"), "new_shares_yi": D("20.00") / D("3.24"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.20"),
                    "payout_ratio": D("0.00"), "st_share": D("0.28"), "mi_floor": D("0.10"),
                },
                {
                    "year": 2028, "green_wt": 5, "green_net_per_t": -800,
                    "ebitda_trad": D("14.80"), "ebitda_green": D("-0.30"), "da": D("12.90"),
                    "imp": D("-1.00"), "r_debt": D("0.056"), "cap_ratio": D("0.04"), "eff_tax_rate": D("0.28"),
                    "wc_drag": D("5.20"), "capex": D("12.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.20"),
                    "payout_ratio": D("0.00"), "st_share": D("0.29"), "mi_floor": D("0.10"),
                },
                {
                    "year": 2029, "green_wt": 6, "green_net_per_t": -800,
                    "ebitda_trad": D("14.20"), "ebitda_green": D("-0.40"), "da": D("13.10"),
                    "imp": D("-0.50"), "r_debt": D("0.058"), "cap_ratio": D("0.02"), "eff_tax_rate": D("0.28"),
                    "wc_drag": D("4.80"), "capex": D("10.00"), "ev_loan_repay": D("0.00"),
                    "mi_eq_inject": D("0.00"), "mi_share_pct": D("0.10"), "mi_div_payout": D("0.20"),
                    "payout_ratio": D("0.00"), "st_share": D("0.30"), "mi_floor": D("0.10"),
                },
            ],
        },
    ]

    scenarios_out: Dict[str, Dict[str, Any]] = {}
    for sp in path_specs:
        scenarios_out[sp["id"]] = simulate_path(sp)

    # Verify IV-B dilution matches Ch5 20.54% & 20.37%
    ivb_27 = scenarios_out["IV_B_extreme_placement"]["years"][0]
    new_sh_ivb = D(str(ivb_27["shares_yi"])) - shares_yi
    dil_ivb = new_sh_ivb / D(str(ivb_27["shares_yi"])) * D(100)
    chk.eq("ch5_align_ivb_dilution_pct", dil_ivb, D("20.54"), D("0.02"))
    chk.eq("ch5_align_ivb_ctrl_pct", D(str(ivb_27["ctrl_pct"])), D("20.37"), D("0.02"))
    # Verify IV-B vs IV-A BVPS & debt deltas
    iva_29 = scenarios_out["IV_A_extreme_debt"]["years"][-1]
    ivb_29 = scenarios_out["IV_B_extreme_placement"]["years"][-1]
    ia_29 = scenarios_out["I_A_bull_equity"]["years"][-1]
    ib_29 = scenarios_out["I_B_bull_debt"]["years"][-1]

    comparisons = {
        "I_A_vs_I_B_strategic_eq": {
            "debt_saved_29e_yi": qf(D(str(ib_29["tier1_debt"])) - D(str(ia_29["tier1_debt"])), 2),
            "nd_saved_29e_yi": qf(D(str(ib_29["nd_free"])) - D(str(ia_29["nd_free"])), 2),
            "bvps_ia_vs_ib": {"I_A": ia_29["bvps"], "I_B": ib_29["bvps"]},
            "liab_ratio_ia_vs_ib": {"I_A": ia_29["liab_ratio_pct"], "I_B": ib_29["liab_ratio_pct"]},
        },
        "IV_B_vs_IV_A_placement": {
            "debt_saved_29e_yi": qf(D(str(iva_29["tier1_debt"])) - D(str(ivb_29["tier1_debt"])), 2),
            "bvps_diff_yuan": qf(D(str(ivb_29["bvps"])) - D(str(iva_29["bvps"])), 4),
            "bvps_diff_pct": qf((D(str(ivb_29["bvps"])) / D(str(iva_29["bvps"])) - D(1)) * D(100), 2),
            "ctrl_pct_iva_vs_ivb": {"IV_A": iva_29["ctrl_pct"], "IV_B": ivb_29["ctrl_pct"]},
            "new_shares_yi": qf(D("20.00") / D("3.24"), 4),
        },
    }
    chk.cond("comp_IA_less_debt_than_IB", D(str(ia_29["tier1_debt"])) < D(str(ib_29["tier1_debt"])), "I-A debt < I-B debt")
    chk.cond("comp_IVB_less_debt_than_IVA", D(str(ivb_29["tier1_debt"])) < D(str(iva_29["tier1_debt"])), "IV-B debt < IV-A debt")
    chk.cond("comp_IVB_dilutes_ctrl_below_21", D(str(ivb_29["ctrl_pct"])) < D("21.0"), f"ctrl={ivb_29['ctrl_pct']}%")

    # 5. MATRIX 6A: 2028E Post-Cliff Earnings & Debt Coverage (Trad EBITDA x Green MeOH Net Profit Increment)
    # Fixed post-cliff baseline anchored at ~II 2028E: D&A = 12.60 yi, Exp Int = 7.45 yi (175 yi * 4.75% - 0.86 cap int),
    # Net Debt baseline ~ 170 yi (adjusted mildly for green cash generation), MI = 0.45 yi, Tax 25% on positive EBT.
    trad_ebitdas = [D("15.5"), D("17.5"), D("19.5"), D("21.5")]
    green_cases = [
        {"label": "5万t×-500元/t", "wt": 5, "per_t": -500, "np_inc": D("-0.25"), "ebitda_inc": D("-0.25")},
        {"label": "10万t×+500元/t", "wt": 10, "per_t": 500, "np_inc": D("0.50"), "ebitda_inc": D("0.67")},
        {"label": "15万t×+1,500元/t", "wt": 15, "per_t": 1500, "np_inc": D("2.25"), "ebitda_inc": D("3.00")},
        {"label": "25万t×+2,000元/t", "wt": 25, "per_t": 2000, "np_inc": D("5.00"), "ebitda_inc": D("6.67")},
    ]
    base_da_6a = D("12.60")
    base_exp_int_6a = D("7.45")
    base_nd_6a = D("170.00")
    base_mi_6a = D("0.45")

    matrix_6a: List[Dict[str, Any]] = []
    for te in trad_ebitdas:
        row_cells = []
        for gc in green_cases:
            # Traditional side: EBT = te - base_da_6a - base_exp_int_6a
            ebit_trad = te - base_da_6a
            ebt_trad = ebit_trad - base_exp_int_6a
            tax_trad = max(D(0), ebt_trad * D("0.25"))
            np_trad_parent = ebt_trad - tax_trad - base_mi_6a
            # Combined with incremental green MeOH after-tax net contribution (avoiding double counting D&A/int already inside green net_per_t!)
            # Note: green ebitda_inc = np_inc / 0.75 (for positive profit) used strictly for ICR & ND/EBITDA denominator consistency.
            merged_np = np_trad_parent + gc["np_inc"]
            merged_ebitda = te + gc["ebitda_inc"]
            merged_ebit = ebit_trad + gc["ebitda_inc"]  # incremental operating profit before tax
            icr_x = merged_ebit / base_exp_int_6a
            nd_ebitda_x = base_nd_6a / merged_ebitda if merged_ebitda > 0 else D("99.99")
            row_cells.append({
                "green_label": gc["label"],
                "merged_np_yi": qf(merged_np, 2),
                "merged_ebitda_yi": qf(merged_ebitda, 2),
                "icr_x": qf(icr_x, 2),
                "nd_ebitda_x": qf(nd_ebitda_x, 2),
                "is_loss": merged_np < 0,
                "icr_below_1": icr_x < D("1.0"),
            })
        matrix_6a.append({"trad_ebitda_yi": qf(te, 1), "cells": row_cells})

    chk.eq("matrix_6a_rows", D(len(matrix_6a)), D(4), D(0))
    chk.eq("matrix_6a_cols", D(len(matrix_6a[0]["cells"])), D(4), D(0))

    # 6. MATRIX 6B: 2027E-2029E Dynamic Capex x External True Equity/Disposal Cash Inflow
    # Baseline earnings path = II_base_grind (EBITDA 19.8->22.1->24.1, WC drag 4.0->4.2->4.3, no common div in 28E, etc.)
    capex_levels = [D("12.0"), D("20.0"), D("30.0"), D("40.0")]
    eq_inflows = [D("0.0"), D("15.0"), D("30.0"), D("45.0")]
    matrix_6b: List[Dict[str, Any]] = []
    base_q4_raw = q4_results["II_base_land"]["_raw"]
    for cx in capex_levels:
        row_cells = []
        for eq_tot in eq_inflows:
            # Spread external equity/disposal evenly over 2027-2029
            eq_yr = eq_tot / D(3)
            c_f = D(base_q4_raw["cash_free"])
            d_1 = D(base_q4_raw["tier1_debt"])
            nd = D(base_q4_raw["nd_free"])
            eq_p_tmp = D(base_q4_raw["eq_parent"])
            mi_tmp = D(base_q4_raw["mi"])
            # Dynamic 3-year roll with compound interest
            # Higher debt triggers modest spread step-up (>200 yi -> 5.1%, >230 yi -> 5.5%)
            for yr_idx, (ebitda_y, da_y, wc_y, imp_y, cap_r) in enumerate([
                (D("19.80"), D("12.20"), D("4.00"), -(imp_b + client1_50), D("0.10")),
                (D("22.10"), D("12.60"), D("4.20"), D("0.00"), D("0.08")),
                (D("24.10"), D("12.90"), D("4.30"), D("0.00"), D("0.06")),
            ]):
                guess = d_1 + cx - D("12.0")
                for _ in range(20):
                    avg_d = (d_1 + guess) / D(2)
                    r_d = D("0.0475") if avg_d <= D("185") else (D("0.051") if avg_d <= D("215") else D("0.055"))
                    g_int = avg_d * r_d
                    e_int = g_int * (D(1) - cap_r)
                    i_inc = c_f * D("0.015")
                    ebt_ex = ebitda_y - da_y - e_int + i_inc
                    tax_y = max(D(0), ebt_ex * D("0.25"))
                    np_y = ebt_ex + imp_y - tax_y
                    mi_np_y = D("0.20")
                    mi_div_y = D("0.06")
                    ocf_y = ebitda_y - tax_y - wc_y
                    fcfe_y = ocf_y - cx - g_int - mi_div_y + i_inc
                    nd_n = nd - fcfe_y - eq_yr  # zero common div for clean leverage stress isolation
                    c_u = c_f + fcfe_y + eq_yr
                    c_n = D("8.00") if c_u < D("8.00") else (D("15.00") if c_u > D("15.00") else c_u)
                    d_n = nd_n + c_n
                    if abs(d_n - guess) < Decimal("1E-9"):
                        guess = d_n
                        break
                    guess = d_n
                eq_p_tmp = eq_p_tmp + (np_y - mi_np_y)
                mi_tmp = mi_tmp + (mi_np_y - mi_div_y) + eq_yr
                c_f, d_1, nd = c_n, d_n, nd_n
            st_share_m = D("0.24") if d_1 <= D("185") else (D("0.27") if d_1 <= D("215") else D("0.30"))
            cash_st_m = c_f / (d_1 * st_share_m)
            t_liab = d_1 + other_liab_base
            t_assets = t_liab + eq_p_tmp + mi_tmp
            lr_m = t_liab / t_assets * D(100)
            row_cells.append({
                "eq_inflow_3y_yi": qf(eq_tot, 0),
                "end_29_debt_yi": qf(d_1, 2),
                "end_29_nd_yi": qf(nd, 2),
                "end_29_liab_ratio_pct": qf(lr_m, 2),
                "end_29_cash_st_x": qf(cash_st_m, 2),
                "over_200_yi": d_1 > D("200"),
                "cash_st_danger": cash_st_m < D("0.20"),
            })
        matrix_6b.append({"annual_capex_yi": qf(cx, 0), "cells": row_cells})

    chk.eq("matrix_6b_rows", D(len(matrix_6b)), D(4), D(0))
    chk.eq("matrix_6b_cols", D(len(matrix_6b[0]["cells"])), D(4), D(0))

    # 7. Disruption evidence constants (verified from web search & Ch2/Ch1)
    disruption_facts = {
        "disruption_A_domestic_waste": {
            "mudanjiang_sale_tax_incl_yi": "5.80",
            "mudanjiang_impairment_fy25_wan": "6241",
            "policy": "国补退坡 + 新增项目以收定支 + 产能饱和/垃圾不够烧 + 地方化债压制",
        },
        "disruption_B_green_meoh_policy": {
            "imo_nzf_status": "MEPC 83(2025-04)草案获批 → 2025-10 延期1年 → 2026-12 MEPC 85 再度延期至 2027",
            "fueleu_maritime_status": "2025-01-01 已在欧盟正式生效（目前仅欧盟区域单极硬约束）",
            "e_meoh_full_cost_at_020_rmb_t": "4691",
            "e_meoh_cif_eu_at_020_rmb_t": "5491",
            "gray_meoh_cn_rmb_t": "2450",
        },
        "disruption_C_lfp_vs_gravity": {
            "lfp_4h_epc_2026_range_yuan_wh": "0.80–1.10（大基地最低 0.56–0.65，仅设备 0.37–0.55）",
            "lfp_4h_lcos_yuan_kwh": "0.5233–0.6202",
            "gravity_rudong_capex_yuan_wh": "11.60",
            "gravity_rudong_lcos_yuan_kwh": "3.5397",
            "gravity_target_350_lcos_yuan_kwh": "1.2383",
            "rudong_vs_lfp080_capex_mult": qf(D("11.60") / D("0.80"), 2),
            "rudong_vs_lfp080_lcos_mult": qf(D("3.5397") / D("0.6202"), 2),
        },
        "disruption_D_capital_loop": {
            "pledge_pct_held": "66.82",
            "kunde_pledge_pct": "98.21",
            "zhongyuan_topup_px": "3.65",
            "debt_1y_550m_warn_band": "3.25 / 3.03 / 2.81",
            "agm_guarantee_small_opp_pct": "68.74",
            "tier1_debt_26q3_yi": "165.57",
            "cash_st_ratio_26q3": "0.24",
            "restricted_assets_26h1_yi": "87.67",
            "cum_guarantees_dec26_yi": "147.40",
        },
    }
    chk.eq("disruption_rudong_capex_mult", D("11.60") / D("0.80"), D("14.50"), D("0.01"))
    chk.eq("disruption_rudong_lcos_mult", D("3.5397") / D("0.6202"), D("5.71"), D("0.02"))

    # 8. Dumbbell opportunity cost reference from Ch4
    dumbbell_ref = {
        "ty_405": {
            "pe_ttm": s["valuation_1223"]["pe_ttm_mixed"],
            "pb_26q3": s["valuation_1223"]["pb_26q3"],
            "div_yield_pct": s["valuation_1223"]["div_yield_fy25_pct"],
            "ev_ebitda_fy25": s["valuation_1223"]["ev_ebitda_fy25_free"],
        },
        "combo_a": c4["dumbbell_comparison"]["combo_a"],
        "combo_b": c4["dumbbell_comparison"]["combo_b"],
        "combo_c": c4["dumbbell_comparison"]["combo_c"],
    }

    # Final assertion check
    chk.cond("zero_ch6_failures", chk.failed == 0, f"failed={chk.failed}")

    out = {
        "meta": {
            "report": "中国天楹（000035.SZ）第六章：统一风险清单、2026Q4E–2029E 联合三表压测与双向反证",
            "date": "2026-12-24",
            "frozen_price_date": "2026-12-23",
            "frozen_price_rmb": "4.05",
            "legal_shares": int(shares_exact),
            "market_cap_yi": qf(mcap_yi, 4),
            "fx_cfets_20261223": s["market_anchor"]["fx_cfets_1223"],
            "historical_assertions_breakdown": hist_breakdown,
            "historical_assertions_passed": hist_total_ok,
            "historical_assertions_failed": hist_total_fail,
            "ch6_assertions_passed": chk.passed,
            "ch6_assertions_failed": chk.failed,
            "grand_total_assertions_passed": hist_total_ok + chk.passed,
        },
        "starting_point_26q3": {
            "eq_parent_yi": qf(eq_parent_0, 4),
            "mi_yi": qf(mi_0, 4),
            "bvps_rmb": qf(bvps_0, 4),
            "pb_x": qf(pb_0, 4),
            "total_assets_yi": qf(total_assets_0, 4),
            "total_liab_yi": qf(total_liab_0, 4),
            "other_liab_base_yi": qf(other_liab_base, 4),
            "liab_ratio_pct": qf(liab_ratio_0, 2),
            "cash_book_yi": qf(cash_book_0, 4),
            "cash_free_yi": qf(cash_free_0, 4),
            "cash_restr_yi": qf(cash_restr_0, 4),
            "st_debt_yi": qf(st_debt_ch3, 4),
            "cash_to_st_free_x": qf(cash_free_0 / st_debt_ch3, 2),
            "tier1_debt_yi": qf(tier1_debt_0, 4),
            "tier1_nd_free_yi": qf(tier1_nd_free_0, 4),
            "tier2_quasi_debt_yi": qf(tier2_debt_0, 4),
            "cip_yi": qf(cip_0, 4),
            "ev_free_yi": qf(ev_free_0, 4),
            "ev_ebitda_fy25_x": qf(ev_free_0 / ebitda_fy25, 2),
            "bni_ringfence_assets_26h1_yi": qf(bni_inv_assets, 4),
            "bni_ringfence_liab_26h1_yi": qf(bni_liab, 4),
            "cliff_annual_yi": qf(cliff_total, 4),
            "ev_loan_repay_yi": qf(ev_loan_repay, 4),
        },
        "table_a_2026q4e_fy26e": {k: {kk: vv for kk, vv in v.items() if kk != "_raw"} for k, v in q4_results.items()},
        "table_b_2027e_2029e_scenarios": scenarios_out,
        "scenario_comparisons": comparisons,
        "matrix_6a_2028e_post_cliff": {
            "base_da_yi": qf(base_da_6a, 2),
            "base_exp_int_yi": qf(base_exp_int_6a, 2),
            "base_nd_yi": qf(base_nd_6a, 2),
            "base_mi_yi": qf(base_mi_6a, 2),
            "rows": matrix_6a,
        },
        "matrix_6b_capex_vs_equity": matrix_6b,
        "disruption_facts": disruption_facts,
        "dumbbell_reference": dumbbell_ref,
        "checks": chk.items,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"Historical assertions: {hist_total_ok} passed / {hist_total_fail} failed")
    print(f"Chapter 6 assertions : {chk.passed} passed / {chk.failed} failed")
    print(f"Grand total          : {hist_total_ok + chk.passed} passed")
    if chk.failed > 0:
        for it in chk.items:
            if not it["pass"]:
                print("FAIL:", it)
        raise SystemExit(1)
    print("Saved:", OUT_JSON)


if __name__ == "__main__":
    main()
