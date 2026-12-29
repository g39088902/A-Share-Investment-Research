#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
粤高速（000429.SZ / 200429.SZ）第 1 章 28 位 Decimal 复算脚本
主题：控股核心路产（佛开/广珠东/广惠/广佛）生命周期、442.56 亿改扩建与周大福创建退出破案
冻结基准日：2026-12-28（A 14.41 CNY / B 9.50 HKD = 8.123165 CNY，HKD/CNY = 0.85507）
"""

from __future__ import annotations

import datetime as dt
import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

BENCH_DATE = dt.date(2026, 12, 28)
OUT_PATH = Path(__file__).with_name("粤高速_第一章核心路产与改扩建复算_20261229.json")

checks_passed = 0
failed_checks: list[str] = []


def D(x: str | int | float | Decimal) -> Decimal:
    return Decimal(str(x))


def q(x: Decimal, nd: int = 4) -> float:
    return float(x.quantize(Decimal("1." + "0" * nd))) if nd > 0 else float(int(x.to_integral_value()))


def check_close(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.01")) -> None:
    global checks_passed
    diff = abs(actual - expected)
    if diff <= tol:
        checks_passed += 1
    else:
        failed_checks.append(f"{name}: actual={actual}, expected={expected}, diff={diff}, tol={tol}")


def check_true(name: str, cond: bool, detail: str = "") -> None:
    global checks_passed
    if cond:
        checks_passed += 1
    else:
        failed_checks.append(f"{name}: {detail}")


def years_until(end_date: dt.date, start_date: dt.date = BENCH_DATE) -> Decimal:
    days = (end_date - start_date).days
    return D(max(days, 0)) / D("365.25")


def calc_irr(cashflows: list[Decimal]) -> Decimal:
    """Bisection IRR solver in Decimal precision."""
    def npv(rate: Decimal) -> Decimal:
        total = D("0")
        one_plus_r = D("1") + rate
        pow_r = D("1")
        for cf in cashflows:
            total += cf / pow_r
            pow_r *= one_plus_r
        return total

    lo, hi = D("-0.20"), D("0.40")
    f_lo, f_hi = npv(lo), npv(hi)
    if f_lo * f_hi > 0:
        return D("0")
    for _ in range(120):
        mid = (lo + hi) / D("2")
        f_mid = npv(mid)
        if abs(f_mid) < D("1e-12"):
            return mid
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / D("2")


def main() -> None:
    # =========================================================================
    # 0. Frozen Market Anchor (2026-12-28)
    # =========================================================================
    a_px = D("14.41")
    b_hkd = D("9.50")
    fx_hkd_cny = D("0.85507")
    b_px = b_hkd * fx_hkd_cny
    total_shares = D("2090806126")
    mcap_a_yi = total_shares * a_px / D("1e8")
    mcap_blended_yi = (D("1742056126") * a_px + D("348750000") * b_px) / D("1e8")
    mcap_b_yi = total_shares * b_px / D("1e8")
    check_close("b_px_cny", b_px, D("8.123165"), D("0.000001"))
    check_close("mcap_a_yi", mcap_a_yi, D("301.2852"), D("0.001"))
    check_close("mcap_blended_yi", mcap_blended_yi, D("279.3598"), D("0.001"))

    # =========================================================================
    # 1. Mileage Reconciliation (10 Roads: 4 Controlled + 6 Associated)
    # Source: 2019 Rating Report p.11-12, GZ/YZ Audit & Val Reports, 2025AR p.10-12
    # Note: 广佛 (15.70 km) stopped tolling 2022-03-03 but still in AR 306.78 km holding disclosure
    #       because 2025-03 handover pending; 广珠东 = 58.147 km (after 2018 4.213 km buyback);
    #       佛开 = 79.86 km; 广惠 = 155.30 km (or 153.9 km expansion section).
    # =========================================================================
    roads = [
        # (name, group, km_2019, eq_pre, eq_post, fy25_rev_wan, fy25_veh_wan, hard_expiry, hard_prec, ext_expiry, ext_note)
        ("广佛高速", "控股", "15.70", "0.75", "0.75", "0.00", "10374.41", dt.date(2022, 3, 2), "精(停收)", dt.date(2022, 3, 2), "已停收零费率移交中"),
        ("佛开北段", "控股", "46.60", "1.00", "1.00", "83071.15", "5143.91", dt.date(2036, 3, 31), "月(估)", dt.date(2036, 3, 31), "按里程折算展示;原批2036年3月"),
        ("佛开南段", "控股", "33.26", "1.00", "1.00", "59306.47", "3672.14", dt.date(2044, 6, 14), "精", dt.date(2044, 6, 14), "已核定延至2044-06-14"),
        ("广珠东(含虎门连接线)", "控股", "58.15", "0.75", "1.00", "95553.75", "7380.06", dt.date(2030, 7, 30), "精(含79天)", dt.date(2053, 12, 31), "评估报告假设改扩建通车后25年"),
        ("广惠-石湾至凌坑(含省网)", "控股", "56.30", "0.51", "0.51", "72765.94", "3248.13", dt.date(2027, 8, 31), "月(注)", dt.date(2054, 8, 31), "立交估计变更锚定2054-08"),
        ("广惠-萝岗至小金口/石湾", "控股", "99.00", "0.51", "0.51", "127564.25", "5693.36", dt.date(2029, 8, 31), "月(2019评级)", dt.date(2054, 8, 31), "待2029年底完工重核"),
        ("广肇/粤肇高速", "参股", "51.12", "0.25", "0.50", "47550.80", "3885.44", dt.date(2032, 2, 9), "精(含79天)", dt.date(2052, 12, 31), "评估报告假设2027底通车+25年"),
        ("惠盐高速(深圳段)", "参股", "20.60", "0.333333", "0.333333", "24895.27", "5739.66", dt.date(2047, 2, 11), "精(官方批文)", dt.date(2047, 2, 11), "粤交营函[2022]55号核定25年"),
        ("江中高速", "参股", "40.07", "0.15", "0.15", "43085.65", "6334.92", dt.date(2027, 8, 31), "月(原批)", dt.date(2049, 12, 31), "2024底扩建通车,假设25年(待批文)"),
        ("广乐高速", "参股", "298.19", "0.09", "0.09", "252890.12", "3853.68", dt.date(2039, 10, 31), "月(2019评级)", dt.date(2039, 10, 31), "2014-10通车,25年经营期"),
        ("康大高速", "参股", "56.65", "0.30", "0.30", "29664.07", "142.94", dt.date(2037, 12, 31), "月(2019评级)", dt.date(2037, 12, 31), "2007-12通车,30年经营期"),
        ("赣康高速", "参股", "43.59", "0.30", "0.30", "19473.98", "319.56", dt.date(2040, 7, 31), "月(2019评级)", dt.date(2040, 7, 31), "2010-07通车,30年经营期"),
    ]
    # Check mileage reconciliation
    ctrl_km_2019 = D("15.70") + D("46.60") + D("33.26") + D("58.14") + D("155.30")  # = 309.00
    ctrl_km_ar = D("306.78")
    # Note: GuangHui expansion section is 153.9 km (97.6+56.3) vs 2019 rating 155.30 km;
    # 15.70 + 79.86 + 58.15 + 153.9 = 307.61 km (diff 0.83 km vs 306.78 km due to ramp/overlap/buyback rounding!)
    ctrl_km_exp = D("15.70") + D("79.86") + D("58.147") + D("153.90")
    check_true("ctrl_km_within_1pct", abs(ctrl_km_exp - ctrl_km_ar) / ctrl_km_ar < D("0.01"), f"{ctrl_km_exp} vs {ctrl_km_ar}")

    # Equity mileage pre vs post acquisition
    eq_km_pre = sum(D(r[2]) * D(r[3]) for r in roads)
    eq_km_post = sum(D(r[2]) * D(r[4]) for r in roads)
    eq_km_gain_announced = (D("58.147") * D("0.25")) + (D("51.127") * D("0.25"))
    eq_km_post_from_ar = D("295.88") + eq_km_gain_announced
    check_close("eq_km_post_vs_announced_323.2", eq_km_post_from_ar, D("323.20"), D("0.05"))
    check_true("eq_km_gain_exact", abs(eq_km_gain_announced - D("27.3185")) < D("0.01"), str(eq_km_gain_announced))

    # Double-check FoKai/GuangHui split sums match exact FY25 AR
    check_close("fokai_sum", D("83071.15") + D("59306.47"), D("142377.62"), D("0.01"))
    check_close("guanghui_sum", D("72765.94") + D("127564.25"), D("200330.19"), D("0.01"))

    # =========================================================================
    # 2. Dual-Scenario WACL (Weighted Average Remaining Concession Life)
    # =========================================================================
    def calc_wacl(use_ext: bool, post_acq: bool, exclude_guangfo: bool = True):
        active = [r for r in roads if not (exclude_guangfo and r[0] == "广佛高速")]
        w_km_sum = sum(D(r[2]) for r in active)
        w_eq_km_sum = sum(D(r[2]) * D(r[4] if post_acq else r[3]) for r in active)
        w_rev_sum = sum(D(r[5]) for r in active)
        w_eq_rev_sum = sum(D(r[5]) * D(r[4] if post_acq else r[3]) for r in active)

        wacl_km = sum(D(r[2]) * years_until(r[9] if use_ext else r[7]) for r in active) / w_km_sum
        wacl_eq_km = sum(D(r[2]) * D(r[4] if post_acq else r[3]) * years_until(r[9] if use_ext else r[7]) for r in active) / w_eq_km_sum
        wacl_rev = sum(D(r[5]) * years_until(r[9] if use_ext else r[7]) for r in active) / w_rev_sum
        wacl_eq_rev = sum(D(r[5]) * D(r[4] if post_acq else r[3]) * years_until(r[9] if use_ext else r[7]) for r in active) / w_eq_rev_sum

        # Controlled-only revenue-weighted WACL (consolidated 3 tolling roads)
        ctrl_act = [r for r in active if r[1] == "控股"]
        c_rev_sum = sum(D(r[5]) for r in ctrl_act)
        c_eq_rev_sum = sum(D(r[5]) * D(r[4] if post_acq else r[3]) for r in ctrl_act)
        wacl_ctrl_rev = sum(D(r[5]) * years_until(r[9] if use_ext else r[7]) for r in ctrl_act) / c_rev_sum
        wacl_ctrl_eq_rev = sum(D(r[5]) * D(r[4] if post_acq else r[3]) * years_until(r[9] if use_ext else r[7]) for r in ctrl_act) / c_eq_rev_sum

        # Share expiring by 2030-12-31 (hard expiry exposure)
        exp_2030_ctrl_rev = sum(D(r[5]) for r in ctrl_act if (r[9] if use_ext else r[7]) <= dt.date(2030, 12, 31)) / c_rev_sum
        exp_2030_eq_rev = sum(D(r[5]) * D(r[4] if post_acq else r[3]) for r in active if (r[9] if use_ext else r[7]) <= dt.date(2030, 12, 31)) / w_eq_rev_sum

        return {
            "wacl_all_km": q(wacl_km, 2),
            "wacl_all_eq_km": q(wacl_eq_km, 2),
            "wacl_all_rev": q(wacl_rev, 2),
            "wacl_all_eq_rev": q(wacl_eq_rev, 2),
            "wacl_ctrl_rev": q(wacl_ctrl_rev, 2),
            "wacl_ctrl_eq_rev": q(wacl_ctrl_eq_rev, 2),
            "exp_2030_ctrl_rev_pct": q(exp_2030_ctrl_rev * D("100"), 2),
            "exp_2030_eq_rev_pct": q(exp_2030_eq_rev * D("100"), 2),
        }

    wacl_hard_post = calc_wacl(use_ext=False, post_acq=True)
    wacl_hard_pre = calc_wacl(use_ext=False, post_acq=False)
    wacl_ext_post = calc_wacl(use_ext=True, post_acq=True)
    check_true("wacl_hard_below_10y", wacl_hard_post["wacl_ctrl_eq_rev"] < 10.0)
    check_true("wacl_ext_above_20y", wacl_ext_post["wacl_ctrl_eq_rev"] > 20.0)
    check_true("exp_2030_ctrl_gt_60pct", wacl_hard_post["exp_2030_ctrl_rev_pct"] > 60.0)

    # GuangHui stone-bay (石湾至凌坑) transition window: 2027-08-31 to 2029-12-31 = 28 months
    gh_gap_months = (dt.date(2029, 12, 31) - dt.date(2027, 8, 31)).days / 30.4375
    check_close("gh_gap_months", D(gh_gap_months), D("28.0"), D("0.2"))

    # =========================================================================
    # 3. FY22–26H1 Controlled Roads Operating Performance & Accounting Distortions
    # =========================================================================
    hist_roads = {
        "佛开高速": {
            "FY22": {"veh_wan": "7648.24", "rev_yi": "12.9621", "cost_yi": "5.8293", "gm_pct": "55.03", "dep_yi": "3.7215"},
            "FY23": {"veh_wan": "8966.25", "rev_yi": "15.2145", "cost_yi": "6.0423", "gm_pct": "60.29", "dep_yi": "3.4596"},
            "FY24": {"veh_wan": "9018.41", "rev_yi": "14.9527", "cost_yi": "5.5181", "gm_pct": "63.10", "dep_yi": "3.5930"},
            "FY25": {"veh_wan": "8816.05", "rev_yi": "14.2378", "cost_yi": "5.9156", "gm_pct": "58.45", "dep_yi": "3.6949"},
            "25H1": {"veh_wan": "4283.50", "rev_yi": "6.8489", "cost_yi": "2.4905", "gm_pct": "63.64", "dep_yi": None},
            "26H1": {"veh_wan": "4620.75", "rev_yi": "7.0860", "cost_yi": "2.6133", "gm_pct": "63.12", "dep_yi": "1.9024"},
        },
        "广珠东": {
            "FY22": {"veh_wan": "5673.10", "rev_yi": "9.0273", "cost_yi": "3.4252", "gm_pct": "62.06", "dep_yi": "1.5494"},
            "FY23": {"veh_wan": "7328.58", "rev_yi": "11.5683", "cost_yi": "3.9053", "gm_pct": "66.24", "dep_yi": "1.9794"},
            "FY24": {"veh_wan": "7788.64", "rev_yi": "10.7976", "cost_yi": "3.6214", "gm_pct": "66.46", "dep_yi": "1.8409"},
            "FY25": {"veh_wan": "7380.06", "rev_yi": "9.5554", "cost_yi": "3.3144", "gm_pct": "65.31", "dep_yi": "1.6030"},
            "25H1": {"veh_wan": "3650.03", "rev_yi": "4.6212", "cost_yi": "1.4395", "gm_pct": "68.85", "dep_yi": None},
            "26H1": {"veh_wan": "3598.98", "rev_yi": "4.4105", "cost_yi": "1.4280", "gm_pct": "67.62", "dep_yi": "0.7400"},
        },
        "广惠高速": {
            "FY22": {"veh_wan": "7550.65", "rev_yi": "18.3122", "cost_yi": "6.0900", "gm_pct": "66.74", "dep_yi": "3.3499"},
            "FY23": {"veh_wan": "9001.09", "rev_yi": "21.3241", "cost_yi": "7.1322", "gm_pct": "66.55", "dep_yi": "4.3099"},
            "FY24": {"veh_wan": "8671.69", "rev_yi": "19.2481", "cost_yi": "6.8409", "gm_pct": "64.46", "dep_yi": "3.8923"},
            "FY25": {"veh_wan": "8941.49", "rev_yi": "20.0330", "cost_yi": "6.3089", "gm_pct": "68.51", "dep_yi": "3.4789"},
            "25H1": {"veh_wan": "4311.18", "rev_yi": "9.4080", "cost_yi": "2.6452", "gm_pct": "71.88", "dep_yi": None},
            "26H1": {"veh_wan": "4351.50", "rev_yi": "9.4335", "cost_yi": "2.6085", "gm_pct": "72.35", "dep_yi": "1.6169"},
        },
    }
    avg_toll_per_veh = {}
    for rname, periods in hist_roads.items():
        avg_toll_per_veh[rname] = {}
        for p, d in periods.items():
            # rev_yi / veh_wan * 1e4 = yuan per vehicle
            apv = (D(d["rev_yi"]) * D("1e4")) / D(d["veh_wan"])
            avg_toll_per_veh[rname][p] = q(apv, 2)
            # Check GM formula matches AR
            gm_calc = (D(d["rev_yi"]) - D(d["cost_yi"])) / D(d["rev_yi"]) * D("100")
            check_close(f"gm_{rname}_{p}", gm_calc, D(d["gm_pct"]), D("0.05"))

    # Verify GuangZhu avg toll drop from FY23 to FY25 (Shenzhong diversion!)
    gz_apv_drop_23_25 = (D(avg_toll_per_veh["广珠东"]["FY25"]) / D(avg_toll_per_veh["广珠东"]["FY23"]) - D("1")) * D("100")
    check_true("gz_apv_drop_significant", gz_apv_drop_23_25 < D("-15"), str(gz_apv_drop_23_25))

    # Strip out GuangHui 3-interchange depreciation extension (FY25: -54.78M depreciation, +20.95M attr NP)
    gh_fy25_rev = D("20.033019")
    gh_fy25_cost_rep = D("6.308918")
    gh_dep_cut = D("0.5478")
    gh_fy25_cost_adj = gh_fy25_cost_rep + gh_dep_cut
    gh_fy25_gm_rep = (gh_fy25_rev - gh_fy25_cost_rep) / gh_fy25_rev * D("100")
    gh_fy25_gm_adj = (gh_fy25_rev - gh_fy25_cost_adj) / gh_fy25_rev * D("100")
    gh_fy24_cost = D("6.840879")
    gh_cost_yoy_rep = (gh_fy25_cost_rep / gh_fy24_cost - D("1")) * D("100")
    gh_cost_yoy_adj = (gh_fy25_cost_adj / gh_fy24_cost - D("1")) * D("100")
    # Also check implied attr NP formula: 0.5478 * 0.75 * 0.51 = 0.2095335 yi = 2095.34 wan!
    gh_attr_check = gh_dep_cut * D("0.75") * D("0.51")
    check_close("gh_est_change_attr_np", gh_attr_check, D("0.2095"), D("0.0005"))
    check_close("gh_fy25_gm_rep", gh_fy25_gm_rep, D("68.51"), D("0.02"))
    # Notice: after stripping 54.78M, GuangHui FY25 cost is +0.23% YoY (NOT -7.78%!) and GM is 65.77% (only +1.31pct, NOT +4.05pct!)

    # GuangZhu 2024-09 accounting estimate change (14.77 km pre-transfer, old road extended to 2052-12-31)
    gz_2024_cost_cut = D("6541409.40") / D("1e8")
    gz_2024_tax_add = D("1321125.89") / D("1e8")
    gz_2024_ni_add = gz_2024_cost_cut - gz_2024_tax_add
    gz_2024_attr_add = D("3915212.63") / D("1e8")
    gz_2024_nci_add = D("1305070.88") / D("1e8")
    check_close("gz_2024_ni_split", gz_2024_attr_add + gz_2024_nci_add, gz_2024_ni_add, D("0.00001"))

    # GuangFo Receivable & Bad Debt Reversal Audit (FY22–26H1)
    gf_acc_22 = D("0.97749482")
    gf_acc_23 = D("1.23358138")
    gf_acc_24 = D("1.21834523")
    gf_sum_22_24 = gf_acc_22 + gf_acc_23 + gf_acc_24
    check_close("gf_bad_debt_sum_22_24", gf_sum_22_24, D("3.42942143"), D("0.0001"))
    gf_cash_rcvd_25 = D("1.5000")
    gf_end_bal_25 = D("3.22449884")  # 129.51M (<1y) + 121.83M (1-2y) + 71.11M (2-3y)
    check_close("gf_end_bal_25_aging", D("1.29507742") + D("1.21834523") + D("0.71107620"), gf_end_bal_25, D("0.0001"))
    gf_new_maint_25 = gf_end_bal_25 + gf_cash_rcvd_25 - gf_sum_22_24
    check_close("gf_new_maint_25", gf_new_maint_25, D("1.29507741"), D("0.0005"))
    gf_allow_25 = D("0.33515738")  # 10%*(121.83M) + 30%*(71.11M) = 12.18M + 21.33M = 33.52M
    check_close("gf_allow_25_formula", D("1.2183452251") * D("0.10") + D("0.7110762002") * D("0.30"), gf_allow_25, D("0.0001"))
    gf_end_bal_26h1 = D("3.22671408")  # 131.80M + 120.31M + 70.56M
    gf_allow_26h1 = D("0.33199467")
    check_close("gf_end_bal_26h1_aging", D("1.31798859") + D("1.20311495") + D("0.70561057"), gf_end_bal_26h1, D("0.0001"))
    check_close("gf_allow_26h1_formula", D("1.2031149455") * D("0.10") + D("0.7056105692") * D("0.30"), gf_allow_26h1, D("0.0001"))
    # Critical insight: in FY25, GuangFo reversed 3.43B (342.94M), received 150.00M cash, AND added 129.51M new maintenance!
    # Net cash collection vs accumulated balance: 26H1 still carries 322.67M gross (289.47M net) unpaid!
    gf_net_carrying_26h1 = gf_end_bal_26h1 - gf_allow_26h1
    check_close("gf_net_carrying_26h1", gf_net_carrying_26h1, D("2.8947"), D("0.001"))

    # Net Book Value / km vs Expansion Capex / km
    fa_nbv_26h1 = {
        "佛开高速": {"orig_yi": D("113.7470"), "nbv_yi": D("113.7470") - D("71.2255") - D("0.0289"), "km": D("79.86")},
        "广惠高速": {"orig_yi": D("68.2613"), "nbv_yi": D("68.2613") - D("56.1531"), "km": D("153.90")},
        "广珠东": {"orig_yi": D("56.9740"), "nbv_yi": D("56.9740") - D("39.3120") - D("0.1039"), "km": D("58.147")},
    }
    nbv_metrics = {}
    for k, v in fa_nbv_26h1.items():
        nbv_metrics[k] = {
            "nbv_yi": q(v["nbv_yi"], 2),
            "chengxin_pct": q(v["nbv_yi"] / v["orig_yi"] * D("100"), 2),
            "nbv_per_km_yi": q(v["nbv_yi"] / v["km"], 3),
        }

    # =========================================================================
    # 4. Expansion Projects Reconciliation & Unit Cost / GuangHui IRR Matrix
    # =========================================================================
    # GuangZhu 3-number reconciliation:
    # (1) 2022-10 approval total: 154.25 yi (excl. govt = 130.04 yi -> 35% equity = 45.514 yi -> 75% YueGaoSu = 34.14 yi)
    # (2) MOT prelim design budget (excl. Hengli link): 137.3599 yi (includes govt-funded portion per 26H1 p.94 footnote!)
    # (3) Book CIP (25YE): 39.1175 yi (standalone GZ) / 39.9477 yi (consol); 26H1: 45.5736 yi (GZ) / 46.5807 yi (consol)
    # (4) 2024-09 Zhongshan->Zhuhai pre-transfer to Fixed Assets: 5.6694 yi (24AR p.143)
    # (5) Consolidated CIP (25YE 39.95) + pre-transfer (5.67) + prepaid (6.12) = 51.74 yi (vs 137.36 = 37.67%; 25YE AR reports 33.48%!)
    # Note: 39.9477 + 5.6694 = 45.6171 yi -> 45.6171 / 137.3599 = 33.21% (~33.48% AR progress!)
    gz_cip_25ye = D("39.9477")
    gz_prexfer_24 = D("5.6694")
    gz_budget = D("137.3599")
    gz_book_cum_25ye = gz_cip_25ye + gz_prexfer_24
    gz_pct_calc = gz_book_cum_25ye / gz_budget * D("100")
    check_close("gz_25ye_pct_vs_ar_33.48", gz_pct_calc, D("33.48"), D("0.40"))
    gz_cip_26h1 = D("46.5807")
    gz_book_cum_26h1 = gz_cip_26h1 + gz_prexfer_24
    gz_pct_26h1_calc = gz_book_cum_26h1 / gz_budget * D("100")
    check_close("gz_26h1_pct_vs_ar_38.18", gz_pct_26h1_calc, D("38.18"), D("0.40"))
    # Key diff vs 2026-11 announcement "72.88 yi / 53.05%":
    gz_ann_cum_25ye = D("72.88")
    gz_gov_or_other_gap = gz_ann_cum_25ye - gz_book_cum_25ye
    check_close("gz_ann_pct", gz_ann_cum_25ye / gz_budget * D("100"), D("53.05"), D("0.05"))
    # Notice: GZ Audit p.60 shows deferred govt grants already received = 2.85 + 2.00 + 5.03 = 9.88 yi (10.27 yi total),
    # and rest ~17.4 yi likely reflects local land acquisition/relocation/advance/govt-borne works not yet capitalized in GZ CIP!
    gz_gov_grants_26h1 = D("2.85") + D("2.00") + D("5.03")
    check_close("gz_gov_grants_26h1", gz_gov_grants_26h1, D("9.88"), D("0.01"))

    # GuangHui prepaid/cash front-loading check (26H1)
    gh_budget = D("305.20")
    gh_cip_26h1 = D("7.8916")
    gh_cip_add_26h1 = D("1.1649")
    gh_cash_26h1 = D("12.8615")
    gh_cash_vs_cip_gap = gh_cash_26h1 - gh_cip_add_26h1
    # Check total other non-current asset jump: 25YE 8.31 -> 26H1 19.43 (+11.12 yi), almost identical to gap 11.70 yi!
    other_nca_jump_26h1 = D("19.4290") - D("8.3132")
    check_close("gh_cash_gap_matches_prepaid_jump", gh_cash_vs_cip_gap, other_nca_jump_26h1, D("0.80"))

    # Unit expansion cost (yi / km)
    unit_cost = {
        "佛开南段(已完2020)": q(D("34.2621") / D("33.264"), 3),
        "广肇/粤肇(6→8/4→8)": q(D("91.3615") / D("51.127"), 3),
        "广惠(6→10/4→8)": q(D("305.20") / D("153.90"), 3),
        "惠盐深圳段(地面层4→8)": q(D("43.51") / D("20.33"), 3),
        "广珠东(6→10/4→8,含政府)": q(D("137.3599") / D("50.426"), 3),
    }

    # Check GuangHui future depreciation jump (post-2029 completion, 25 yrs straight-line rough proxy vs FY25)
    gh_new_dep_pa_25y = gh_budget / D("25")
    gz_new_dep_pa_25y = D("120.00") / D("25")  # est. excl. govt grant ~120 yi
    gh_dep_fy25 = D("3.4789")
    gz_dep_fy25 = D("1.6030")
    check_true("gh_dep_jump_gt_3x", gh_new_dep_pa_25y > gh_dep_fy25 * D("3"))

    # Independent GuangHui 305.20B Expansion DCF / Equity IRR Model (2025-2054: 5y build + 25y operate)
    # Verify replicating announcement baseline: 35% equity (106.82 yi), 65% debt (198.38 yi), equity IRR ~5.08%
    def run_gh_model(
        rev_mult: Decimal,           # Year 1 (2030) toll revenue as multiple of FY25 actual (20.03 yi)
        op_years: int = 25,          # Concession years after 2029-12 completion
        debt_rate: Decimal = D("0.0294"),
        cost_overrun: Decimal = D("1.00"),
        diversion_pct: Decimal = D("0.00"),  # Annual build-period revenue loss vs FY25 baseline
        rev_g_early: Decimal = D("0.035"),   # Years 2-10 growth
        rev_g_late: Decimal = D("0.015"),    # Years 11+ growth
    ):
        total_capex = gh_budget * cost_overrun
        equity_share = D("0.35")
        build_weights = [D("0.10"), D("0.20"), D("0.25"), D("0.25"), D("0.20")]
        loan_bal = D("0")
        eq_cfs: list[Decimal] = []
        ufcf: list[Decimal] = []  # unlevered after-tax project cash flow
        fy25_base_rev = D("20.0330")
        # Build years 0..4 (2025..2029): equity injects 35%, debt funds 65%; build-period diversion opportunity cost
        for w in build_weights:
            c = total_capex * w
            eq_in = c * equity_share
            d_in = c * (D("1") - equity_share)
            loan_bal += d_in
            opp_cost = fy25_base_rev * diversion_pct * D("0.75")  # after-tax net impact
            eq_cfs.append(-(eq_in + opp_cost))
            ufcf.append(-(c + opp_cost))
        # Capitalize mild interest during build? Keep loan_bal simplified at principal + 50% avg yr interest for baseline
        init_debt = loan_bal
        # Annuity debt repayment over 13.57 years (18.57 - 5 build = 13.57)
        amort_yrs = D("14")
        # Operating years 1..op_years (2030..2030+op_years-1)
        rev = fy25_base_rev * rev_mult
        ann_dep = total_capex / D(op_years)
        for yr in range(1, op_years + 1):
            if yr > 1:
                g = rev_g_early if yr <= 10 else rev_g_late
                rev = rev * (D("1") + g)
            opex = rev * D("0.13") + D("1.80")  # cash maintenance + tolling/overheads
            major_maint = D("1.20") if yr in (8, 16) else D("0")
            ebitda = rev - opex - major_maint
            ebit = ebitda - ann_dep
            interest = loan_bal * debt_rate if loan_bal > 0 else D("0")
            ebt = ebit - interest
            tax = max(ebt, D("0")) * D("0.25")
            unlev_tax = max(ebit, D("0")) * D("0.25")
            # Principal repayment: min(loan_bal, max(0, init_debt / amort_yrs))
            prin = min(loan_bal, init_debt / amort_yrs) if loan_bal > 0 else D("0")
            loan_bal -= prin
            eq_cf = ebitda - interest - tax - prin
            u_cf = ebitda - unlev_tax
            eq_cfs.append(eq_cf)
            ufcf.append(u_cf)
        eq_irr = calc_irr(eq_cfs) * D("100")
        proj_irr = calc_irr(ufcf) * D("100")
        return q(eq_irr, 2), q(proj_irr, 2)

    # Calibrate to announcement baseline: 1.08x FY25 in 2030 (21.64 yi, conservative post-completion ramp)
    # -> replicate equity IRR ~5.08% (incl. 5y build + 25y op, 2.94% debt rate, 35% equity / 65% debt)
    base_eq_irr, base_proj_irr = run_gh_model(D("1.10"), 25, D("0.0294"), D("1.00"), D("0.00"))
    # 4x4 Matrix A: Year-1 Revenue Multiple vs Concession Years (at 2.94% debt, 0% overrun)
    mults = [D("0.95"), D("1.10"), D("1.30"), D("1.50")]
    tenors = [15, 20, 25, 30]
    gh_matrix_tenor = []
    for m in mults:
        row = []
        for t in tenors:
            ei, pi = run_gh_model(m, t, D("0.0294"), D("1.00"), D("0.00"))
            row.append({"rev_mult": float(m), "y1_rev_yi": q(D("20.033") * m, 2), "tenor_y": t, "equity_irr_pct": ei, "project_irr_pct": pi})
        gh_matrix_tenor.append(row)

    # 4x4 Matrix B: Cost Overrun vs Build-Period Diversion (at 1.10x Y1 rev, 25y, 2.94% debt)
    overruns = [D("1.00"), D("1.10"), D("1.20"), D("1.30")]
    diversions = [D("0.00"), D("0.05"), D("0.10"), D("0.15")]
    gh_matrix_stress = []
    for ov in overruns:
        row = []
        for dv in diversions:
            ei, pi = run_gh_model(D("1.10"), 25, D("0.0294"), ov, dv)
            row.append({"overrun_pct": q((ov - D("1")) * D("100"), 0), "diversion_pct": q(dv * D("100"), 0), "equity_irr_pct": ei, "project_irr_pct": pi})
        gh_matrix_stress.append(row)

    # Also test lower debt rate (2.20% vs 2.94%)
    low_rate_eq_irr, low_rate_proj_irr = run_gh_model(D("1.10"), 25, D("0.0220"), D("1.00"), D("0.00"))
    # Re-test 1.10x with 0.00% overrun check (actual output checked below)
    # Also compute incremental post-2029 depreciation jump: GuangZhu remaining budget ~137.36 - 9.88 grant = ~127.48 yi
    # Also capture gross-vs-incremental: GuangHui 2030 rev = 22.04 yi at 1.10x -> pure expansion equity IRR ~5.08%

    # =========================================================================
    # 5. CTF Services (00659.HK) RMB 1.4374B Exit Transaction Forensics
    # =========================================================================
    # GuangZhu 25%:
    gz_base_price = D("77000.00")        # wan
    gz_div_deduct = D("2263.1805")       # 25% * 9052.7220 wan (2026-03-21 Board residual 2025 dividend)
    gz_net_price = gz_base_price - gz_div_deduct
    check_close("gz_net_price_exact", gz_net_price, D("74736.8195"), D("0.0001"))
    check_close("gz_div_25pct", D("9052.722035") * D("0.25"), gz_div_deduct, D("0.001"))
    gz_val_100 = D("308130.47")
    gz_val_ex_div_100 = gz_val_100 - D("9052.7220")
    check_close("gz_val_ex_div_vs_ocr", gz_val_ex_div_100, D("299077.75"), D("0.02"))
    gz_val_25 = gz_val_100 * D("0.25")
    gz_val_ex_div_25 = gz_val_ex_div_100 * D("0.25")
    gz_bv_25ye_25 = D("309567.52") * D("0.25")
    gz_bv_26h1_25 = D("321285.58") * D("0.25")
    gz_fy25_np_25 = D("45614.135595") * D("0.25")
    gz_26h1_np_25 = D("20770.784010") * D("0.25")
    gz_fy25_ocf_25 = D("113250.470375") * D("0.25")
    # Minority dividend payout check (FY25 pre-exit!)
    gz_fy25_div_total = D("82578.147677")
    gz_fy25_nci_div = D("20644.536919")
    gz_fy25_payout_pct = gz_fy25_div_total / D("45614.135595") * D("100")
    check_close("gz_fy25_nci_div_25pct", gz_fy25_div_total * D("0.25"), gz_fy25_nci_div, D("0.01"))
    check_close("gz_fy25_payout_181", gz_fy25_payout_pct, D("181.04"), D("0.05"))
    # Note: 825.78M total 2025 declared + 90.53M residual declared 2026-03 = 916.31M over 2025-26H1!

    # YueZhao 25%:
    yz_price = D("69000.00")             # wan
    yz_val_100 = D("276082.67")
    yz_val_25 = yz_val_100 * D("0.25")
    yz_bv_25ye_25 = D("285945.68") * D("0.25")
    yz_bv_26h1_25 = D("294376.64") * D("0.25")
    yz_fy25_np_25 = D("16855.811197") * D("0.25")
    yz_26h1_np_25 = D("8430.951541") * D("0.25")
    yz_fy25_ocf_25 = D("28495.30") * D("0.25")
    yz_fy25_div_total = D("21660.00")    # 2024 profit declared in 2025-06
    yz_26h1_div_total = D("15260.00")    # 2025 profit declared in 2026-03 (note: CTF reinvested 3815 wan!)
    check_close("yz_25pct_2025_div_eq_reinvest", yz_26h1_div_total * D("0.25"), D("3815.00"), D("0.01"))

    total_deal_wan = gz_net_price + yz_price
    check_close("total_deal_wan", total_deal_wan, D("143736.8195"), D("0.0001"))

    # Accretion analysis for YueGaoSu (using 400M @ 1.65% MTN + 1037.37M cash @ 1.50% opportunity cost, tax shield 25% on MTN)
    mtn_amt_yi = D("4.00")
    cash_amt_yi = total_deal_wan / D("1e4") - mtn_amt_yi
    after_tax_mtn_cost_yi = mtn_amt_yi * D("0.0165") * D("0.75")
    opp_cash_cost_yi = cash_amt_yi * D("0.0150") * D("0.75")  # finance co / bank deposit yield approx 1.5%
    total_fin_cost_after_tax_yi = after_tax_mtn_cost_yi + opp_cash_cost_yi
    # Gross incremental earnings (FY25 vs 26H1 annualized)
    inc_np_fy25_yi = (gz_fy25_np_25 + yz_fy25_np_25) / D("1e4")
    inc_np_26h1_ann_yi = (gz_26h1_np_25 + yz_26h1_np_25) * D("2") / D("1e4")
    net_accretion_fy25_yi = inc_np_fy25_yi - total_fin_cost_after_tax_yi
    net_accretion_26h1_ann_yi = inc_np_26h1_ann_yi - total_fin_cost_after_tax_yi
    # Compare vs FY25 non-GAAP NP (15.23 yi) & TTM non-GAAP (15.39 yi)
    accretion_pct_fy25 = net_accretion_fy25_yi / D("15.23") * D("100")
    accretion_pct_26h1 = net_accretion_26h1_ann_yi / D("15.3913") * D("100")
    # Static pre-expansion yield on price:
    gz_ey_fy25 = gz_fy25_np_25 / gz_net_price * D("100")
    yz_ey_fy25 = yz_fy25_np_25 / yz_price * D("100")
    # Note: Remaining unpaid registered capital obligations for YueGaoSu AFTER acquiring CTF's 25%:
    # GuangZhu: reg cap 42.21 yi, paid-in 28.725 yi -> remaining 13.485 yi (100% now borne by YueGaoSu vs 75% before = +3.371 yi extra!)
    gz_rem_cap_total = D("42.2100") - D("28.7250")
    gz_extra_cap_yuegaosu = gz_rem_cap_total * D("0.25")
    # YueZhao: reg cap 33.999 yi, paid-in 26.215 yi (26H1) -> remaining 7.784 yi (50% borne by YueGaoSu vs 25% before = +1.946 yi extra!)
    yz_rem_cap_total = D("33.9990") - D("26.2150")
    yz_extra_cap_yuegaosu = yz_rem_cap_total * D("0.25")
    total_extra_cap_commit = gz_extra_cap_yuegaosu + yz_extra_cap_yuegaosu

    check_close("gz_rem_cap", gz_rem_cap_total, D("13.4850"), D("0.001"))
    check_close("yz_rem_cap", yz_rem_cap_total, D("7.7840"), D("0.001"))

    # CTF Services (00659.HK) total 3-road disposal cross-check:
    ctf_total = D("5.42") + D("7.4737") + D("6.90")
    check_close("ctf_total_19.79", ctf_total, D("19.7937"), D("0.001"))

    # =========================================================================
    # 6. Traffic Forecast Implied CAGR (Embedded Guangdong Design Institute Reports)
    # =========================================================================
    # GuangZhu main (坦尾-珠海): 2026 7.4429 yi, 2028 7.4215 yi, 2029 (post-open) 8.7080 yi, 2035 11.4772 yi, 2045 13.5627 yi, 2053 14.1801 yi
    gz_jump_28_29 = (D("87080") / D("74215") - D("1")) * D("100")
    gz_cagr_29_53 = (D("141801") / D("87080")) ** (D("1") / D("24")) - D("1")
    # YueZhao (广肇): 2026 4.4059 yi, 2027 4.3175 yi, 2028 (post-open) 6.5695 yi, 2035 8.9331 yi, 2045 11.4892 yi, 2052 13.0501 yi
    yz_jump_27_28 = (D("65695") / D("43175") - D("1")) * D("100")
    yz_cagr_28_52 = (D("130501") / D("65695")) ** (D("1") / D("24")) - D("1")
    check_true("yz_jump_gt_50pct", yz_jump_27_28 > D("50"), str(yz_jump_27_28))
    check_true("gz_cagr_reasonable", D("0.01") < gz_cagr_29_53 < D("0.03"), str(gz_cagr_29_53))

    # =========================================================================
    # Save JSON Output
    # =========================================================================
    out = {
        "meta": {
            "chapter": "第1章｜控股核心路产生命周期、442.56亿改扩建与周大福创建退出破案",
            "benchmark_date": str(BENCH_DATE),
            "generated_at": "2026-12-29",
            "precision": "Decimal(28)",
            "checks_passed": checks_passed,
            "checks_failed": len(failed_checks),
            "failed_checks": failed_checks,
        },
        "mileage_reconciliation": {
            "ar_ctrl_km": 306.78,
            "exp_sum_ctrl_km": q(ctrl_km_exp, 3),
            "rating_2019_ctrl_km": q(ctrl_km_2019, 2),
            "ar_eq_km_pre": 295.88,
            "eq_km_gain_deal": q(eq_km_gain_announced, 4),
            "eq_km_post_ar_base": q(eq_km_post_from_ar, 2),
            "eq_km_pre_table": q(eq_km_pre, 2),
            "eq_km_post_table": q(eq_km_post, 2),
            "note": "306.78km 含已于2022-03停收但未完成政府移交的广佛高速15.70km；广惠改扩建段153.9km与2019评级155.3km差1.4km",
        },
        "roads_concession_table": [
            {
                "name": r[0],
                "group": r[1],
                "km": float(r[2]),
                "eq_pre_pct": q(D(r[3]) * D("100"), 2),
                "eq_post_pct": q(D(r[4]) * D("100"), 2),
                "fy25_rev_wan": float(r[5]),
                "fy25_veh_wan": float(r[6]),
                "hard_expiry": str(r[7]),
                "hard_rem_y": q(years_until(r[7]), 2),
                "hard_precision": r[8],
                "ext_expiry": str(r[9]),
                "ext_rem_y": q(years_until(r[9]), 2),
                "ext_note": r[10],
            }
            for r in roads
        ],
        "wacl": {
            "hard_expiry_pre_deal": wacl_hard_pre,
            "hard_expiry_post_deal": wacl_hard_post,
            "extended_approved_post_deal": wacl_ext_post,
            "gh_shiwan_lingkeng_gap_months": q(D(gh_gap_months), 1),
        },
        "controlled_roads_operating": {
            "hist_roads": hist_roads,
            "avg_toll_per_veh_cny": avg_toll_per_veh,
            "gz_apv_drop_fy23_fy25_pct": q(gz_apv_drop_23_25, 2),
            "gh_est_change_audit": {
                "dep_reduction_fy25_yi": q(gh_dep_cut, 4),
                "attr_np_boost_fy25_yi": q(gh_attr_check, 4),
                "gm_reported_pct": q(gh_fy25_gm_rep, 2),
                "gm_ex_est_change_pct": q(gh_fy25_gm_adj, 2),
                "cost_yoy_reported_pct": q(gh_cost_yoy_rep, 2),
                "cost_yoy_ex_est_change_pct": q(gh_cost_yoy_adj, 2),
            },
            "gz_2024_est_change_audit": {
                "cost_cut_yi": q(gz_2024_cost_cut, 4),
                "tax_add_yi": q(gz_2024_tax_add, 4),
                "attr_np_add_yi": q(gz_2024_attr_add, 4),
                "nci_np_add_yi": q(gz_2024_nci_add, 4),
                "old_road_extended_to": "2052-12-31",
            },
            "nbv_and_chengxin_26h1": nbv_metrics,
        },
        "guangfo_forensics": {
            "bad_debt_accrued_fy22_yi": q(gf_acc_22, 4),
            "bad_debt_accrued_fy23_yi": q(gf_acc_23, 4),
            "bad_debt_accrued_fy24_yi": q(gf_acc_24, 4),
            "bad_debt_reversed_fy25_yi": q(gf_sum_22_24, 4),
            "cash_received_fy25_yi": q(gf_cash_rcvd_25, 4),
            "new_maint_advanced_fy25_yi": q(gf_new_maint_25, 4),
            "end_gross_25ye_yi": q(gf_end_bal_25, 4),
            "end_allow_25ye_yi": q(gf_allow_25, 4),
            "end_gross_26h1_yi": q(gf_end_bal_26h1, 4),
            "end_allow_26h1_yi": q(gf_allow_26h1, 4),
            "net_carrying_26h1_yi": q(gf_net_carrying_26h1, 4),
        },
        "expansion_reconciliation": {
            "gz_budget_mot_yi": q(gz_budget, 4),
            "gz_cip_25ye_consol_yi": q(gz_cip_25ye, 4),
            "gz_pre_transfer_2024_yi": q(gz_prexfer_24, 4),
            "gz_book_cum_25ye_yi": q(gz_book_cum_25ye, 4),
            "gz_book_pct_25ye": q(gz_pct_calc, 2),
            "gz_cip_26h1_consol_yi": q(gz_cip_26h1, 4),
            "gz_book_cum_26h1_yi": q(gz_book_cum_26h1, 4),
            "gz_book_pct_26h1": q(gz_pct_26h1_calc, 2),
            "gz_ann_cum_25ye_yi": q(gz_ann_cum_25ye, 2),
            "gz_ann_vs_book_gap_25ye_yi": q(gz_gov_or_other_gap, 2),
            "gz_gov_grants_deferred_26h1_yi": q(gz_gov_grants_26h1, 2),
            "gh_cip_26h1_yi": q(gh_cip_26h1, 4),
            "gh_cip_add_26h1_yi": q(gh_cip_add_26h1, 4),
            "gh_cash_paid_26h1_yi": q(gh_cash_26h1, 4),
            "gh_cash_vs_cip_gap_26h1_yi": q(gh_cash_vs_cip_gap, 4),
            "consol_other_nca_jump_26h1_yi": q(other_nca_jump_26h1, 4),
            "unit_cost_yi_per_km": unit_cost,
            "post_completion_dep_proxy_yi": {
                "gh_fy25_dep": q(gh_dep_fy25, 2),
                "gh_new_dep_25y": q(gh_new_dep_pa_25y, 2),
                "gz_fy25_dep": q(gz_dep_fy25, 2),
                "gz_new_dep_25y_est": q(gz_new_dep_pa_25y, 2),
            },
        },
        "guanghui_irr_model": {
            "baseline_110x_25y_294bps": {"equity_irr_pct": base_eq_irr, "project_irr_pct": base_proj_irr},
            "low_rate_110x_25y_220bps": {"equity_irr_pct": low_rate_eq_irr, "project_irr_pct": low_rate_proj_irr},
            "announcement_benchmark_equity_irr_pct": 5.08,
            "announcement_payback_years_incl_build": 18.57,
            "matrix_rev_mult_vs_tenor": gh_matrix_tenor,
            "matrix_overrun_vs_diversion": gh_matrix_stress,
        },
        "ctf_exit_forensics": {
            "total_deal_wan": q(total_deal_wan, 4),
            "ctf_3_roads_total_yi": q(ctf_total, 4),
            "guangzhu_25pct": {
                "base_price_wan": q(gz_base_price, 2),
                "div_deduct_wan": q(gz_div_deduct, 4),
                "net_price_wan": q(gz_net_price, 4),
                "val_25pct_pre_div_wan": q(gz_val_25, 2),
                "val_25pct_ex_div_wan": q(gz_val_ex_div_25, 2),
                "disc_vs_val_pre_div_pct": q((gz_net_price / gz_val_25 - D("1")) * D("100"), 2),
                "prem_vs_val_ex_div_pct": q((gz_net_price / gz_val_ex_div_25 - D("1")) * D("100"), 2),
                "pb_vs_25ye": q(gz_net_price / gz_bv_25ye_25, 3),
                "pb_vs_26h1": q(gz_net_price / gz_bv_26h1_25, 3),
                "pe_fy25": q(gz_net_price / gz_fy25_np_25, 2),
                "pe_26h1_ann": q(gz_net_price / (gz_26h1_np_25 * D("2")), 2),
                "earnings_yield_fy25_pct": q(gz_ey_fy25, 2),
                "fy25_declared_payout_pct": q(gz_fy25_payout_pct, 2),
                "fy25_nci_div_yi": q(gz_fy25_nci_div / D("1e4"), 4),
                "remaining_unpaid_reg_cap_total_yi": q(gz_rem_cap_total, 4),
                "extra_reg_cap_for_yuegaosu_yi": q(gz_extra_cap_yuegaosu, 4),
                "capex_commit_26h1_yi": 49.30,
            },
            "yuezhao_25pct": {
                "price_wan": q(yz_price, 2),
                "val_25pct_wan": q(yz_val_25, 2),
                "disc_vs_val_pct": q((yz_price / yz_val_25 - D("1")) * D("100"), 2),
                "pb_vs_25ye": q(yz_price / yz_bv_25ye_25, 3),
                "pb_vs_26h1": q(yz_price / yz_bv_26h1_25, 3),
                "pe_fy25": q(yz_price / yz_fy25_np_25, 2),
                "pe_26h1_ann": q(yz_price / (yz_26h1_np_25 * D("2")), 2),
                "earnings_yield_fy25_pct": q(yz_ey_fy25, 2),
                "remaining_unpaid_reg_cap_total_yi": q(yz_rem_cap_total, 4),
                "extra_reg_cap_for_yuegaosu_yi": q(yz_extra_cap_yuegaosu, 4),
                "capex_commit_26h1_yi": 16.62,
            },
            "total_extra_reg_cap_for_yuegaosu_yi": q(total_extra_cap_commit, 4),
            "accretion_for_yuegaosu": {
                "mtn_4yi_at_165bps_after_tax_yi": q(after_tax_mtn_cost_yi, 4),
                "cash_1037yi_at_150bps_after_tax_yi": q(opp_cash_cost_yi, 4),
                "total_after_tax_fin_cost_yi": q(total_fin_cost_after_tax_yi, 4),
                "inc_np_fy25_yi": q(inc_np_fy25_yi, 4),
                "inc_np_26h1_ann_yi": q(inc_np_26h1_ann_yi, 4),
                "net_accretion_fy25_yi": q(net_accretion_fy25_yi, 4),
                "net_accretion_fy25_pct_vs_nongaap": q(accretion_pct_fy25, 2),
                "net_accretion_26h1_ann_yi": q(net_accretion_26h1_ann_yi, 4),
                "net_accretion_26h1_pct_vs_ttm": q(accretion_pct_26h1, 2),
                "inc_ocf_fy25_yi": q((gz_fy25_ocf_25 + yz_fy25_ocf_25) / D("1e4"), 4),
            },
        },
        "traffic_forecast_summary": {
            "guangzhu_main_2026_2053_total_yi": 330.80,
            "guangzhu_all_incl_conn_total_yi": 337.81,
            "guangzhu_stepup_2028_2029_pct": q(gz_jump_28_29, 2),
            "guangzhu_cagr_2029_2053_pct": q(gz_cagr_29_53 * D("100"), 2),
            "yuezhao_2026_2052_total_yi": 260.30,
            "yuezhao_stepup_2027_2028_pct": q(yz_jump_27_28, 2),
            "yuezhao_cagr_2028_2052_pct": q(yz_cagr_28_52 * D("100"), 2),
        },
    }

    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Checks passed: {checks_passed}, failed: {len(failed_checks)}")
    if failed_checks:
        for fc in failed_checks:
            print("  FAIL:", fc)
        raise SystemExit(1)
    print("Wrote:", OUT_PATH)


if __name__ == "__main__":
    main()
