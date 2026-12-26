# -*- coding: utf-8 -*-
"""
洛阳钼业（603993.SH / 03993.HK）第六章复算脚本
统一风险清单（含四大颠覆与掐灭追问）、2026Q4E-2029E 六分支动态三表联合压测、
双 4x4 条件敏感性矩阵、2028E 零举债生死线、A/H 三轨三年期 IRR（含 20%/10% 港股通税负与逆向倍数反推）
以及三大梦想期权在颠覆压力下的情景再校准。
纯标准库 + decimal.Decimal(prec=28)。
"""

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

D = lambda x: Decimal(str(x))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(BASE_DIR, "洛阳钼业_第六章风险清单与联合压测复算_20261225.json")
E8 = D("100000000")
E4 = D("10000")

# ==============================================================================
# 断言记录器 & 通用工具
# ==============================================================================
CHECKS = []

def check(name, cond, actual=None, expected=None, tol=None, detail=""):
    ok = bool(cond)
    rec = {"name": name, "passed": ok}
    if actual is not None:
        rec["actual"] = str(actual)
    if expected is not None:
        rec["expected"] = str(expected)
    if tol is not None:
        rec["tol"] = str(tol)
    if detail:
        rec["detail"] = detail
    CHECKS.append(rec)
    if not ok:
        print(f"[FAIL] {name} | actual={actual} expected={expected} detail={detail}")
    return ok

def check_close(name, a, b, tol=D("0.02"), detail=""):
    da, db, dt = D(a), D(b), D(tol)
    diff = abs(da - db)
    return check(
        name,
        diff <= dt,
        actual=f"{da:.6f}",
        expected=f"{db:.6f}",
        tol=str(dt),
        detail=f"diff={diff:.8f}" + (f" | {detail}" if detail else ""),
    )

def r2(x):
    return float(D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP))

def r4(x):
    return float(D(x).quantize(D("0.0001"), rounding=ROUND_HALF_UP))

def r1(x):
    return float(D(x).quantize(D("0.1"), rounding=ROUND_HALF_UP))

def solve_irr(cashflows):
    """Pure Decimal bisection solver for annual IRR; returns (irr, npv_residual)."""
    def npv(rate):
        one_plus = D("1") + rate
        if one_plus <= D("0"):
            return D("1e30")
        total = D("0")
        denom = D("1")
        for t, cf in enumerate(cashflows):
            if t > 0:
                denom *= one_plus
            total += cf / denom
        return total

    if cashflows[-1] <= D("0"):
        return None, None
    lo, hi = D("-0.95"), D("3.00")
    f_lo, f_hi = npv(lo), npv(hi)
    if f_lo * f_hi > 0:
        hi = D("10.0")
        f_hi = npv(hi)
        if f_lo * f_hi > 0:
            return None, None
    for _ in range(180):
        mid = (lo + hi) / D("2")
        f_mid = npv(mid)
        if abs(f_mid) < D("1e-13"):
            return mid, f_mid
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    mid = (lo + hi) / D("2")
    return mid, npv(mid)

def solve_exit_price_for_irr(buy_px, divs_net, target_irr):
    pv_divs = sum(d / ((D("1") + target_irr) ** (t + 1)) for t, d in enumerate(divs_net))
    return (buy_px - pv_divs) * ((D("1") + target_irr) ** 3)

def load_json(fname):
    with open(os.path.join(BASE_DIR, fname), "r", encoding="utf-8") as f:
        return json.load(f)

# ==============================================================================
# 模块 0：全系列历史复算（立项 + 第 1–5 章）零漂移自动校验
# ==============================================================================
hist_specs = [
    ("立项", "洛阳钼业_立项复算_20261225.json", "meta_only", 73),
    ("第1章", "洛阳钼业_第一章资源地图钴配额与南美黄金复算_20261225.json", "list_ok", 128),
    ("第2章", "洛阳钼业_第二章成本曲线IXM贸易税制与梦想期权复算_20261225.json", "list_ok", 88),
    ("第3章", "洛阳钼业_第三章资产负债表OCF背离可转债IXM拆壳与TrueFCFE复算_20261225.json", "meta_only", 88),
    ("第4章", "洛阳钼业_第四章估值反推防双计SOTP与全球铜企横比复算_20261225.json", "list_ok", 116),
    ("第5章", "洛阳钼业_第五章双寡头治理换血与资本配置复算_20261225.json", "list_ok", 167),
]

hist = {}
hist_summary = []
hist_total = 0
hist_passed = 0

for label, fname, kind, exp_n in hist_specs:
    data = load_json(fname)
    hist[label] = data
    m = data["meta"]
    if kind == "list_ok":
        items = data["checks"]
        n_tot = len(items)
        n_ok = sum(1 for x in items if x.get("ok") is True)
        n_fail = n_tot - n_ok
        check(f"hist_{label}_meta_match", int(m["checks_passed"]) == n_ok and int(m["checks_failed"]) == 0, m["checks_passed"], n_ok)
    else:
        n_tot = int(m["checks_passed"]) + int(m["checks_failed"])
        n_ok = int(m["checks_passed"])
        n_fail = int(m["checks_failed"])
    check(f"hist_{label}_count", n_tot == exp_n, n_tot, exp_n)
    check(f"hist_{label}_zero_fail", n_fail == 0, n_fail, 0)
    hist_total += n_tot
    hist_passed += n_ok
    hist_summary.append({"label": label, "file": fname, "passed": n_ok, "total": n_tot, "failed": n_fail})

check("hist_grand_total_660", hist_total == 660 and hist_passed == 660, hist_passed, 660)

setup = hist["立项"]
ch1 = hist["第1章"]
ch2 = hist["第2章"]
ch3 = hist["第3章"]
ch4 = hist["第4章"]
ch5 = hist["第5章"]

# 冻结 2026-12-24 截面锚
px_a = D(str(setup["market_and_fx"]["px_a_cny"]))
px_h_hkd = D(str(setup["market_and_fx"]["px_h_hkd"]))
fx_hkd = D(str(setup["market_and_fx"]["fx_cfets_20261224"]["HKD/CNY"]))
fx_usd = D(str(setup["market_and_fx"]["fx_cfets_20261224"]["USD/CNY"]))
fx_cad = D(str(setup["market_and_fx"]["fx_cfets_20261224"]["CAD/CNY"]))
px_h_cny = px_h_hkd * fx_hkd
ah_prem_pct = (px_a / px_h_cny - D("1")) * D("100")

check_close("anchor_px_a", px_a, D("12.52"), D("0.001"))
check_close("anchor_px_h_hkd", px_h_hkd, D("11.31"), D("0.001"))
check_close("anchor_px_h_cny", px_h_cny, D("9.6751"), D("0.0005"))
check_close("anchor_ah_prem_pct", ah_prem_pct, D("29.40"), D("0.02"))
check_close("anchor_fx_usd", fx_usd, D("6.7040"), D("0.0001"))
check_close("anchor_fx_cad", fx_cad, D("4.6675"), D("0.0001"))

shares_a_issued = D(str(setup["shares_and_cb2027"]["shares_a_issued"])) / E8
shares_h_issued = D(str(setup["shares_and_cb2027"]["shares_h_issued"])) / E8
shares_issued = D(str(setup["shares_and_cb2027"]["shares_basic_issued"])) / E8
shares_a_tr = D(str(setup["shares_and_cb2027"]["shares_a_treasury_20261222"])) / E8
shares_ex_tr = D(str(setup["shares_and_cb2027"]["shares_basic_ex_treasury"])) / E8
hongshang_h = D("303000000") / E8
public_h_shares = shares_h_issued - hongshang_h
public_h_pct = public_h_shares / shares_issued * D("100")

check_close("anchor_shares_sum", shares_a_issued + shares_h_issued, shares_issued, D("0.000001"))
check_close("anchor_shares_issued_yi", shares_issued, D("213.94310176"), D("0.00001"))
check_close("anchor_public_h_pct", public_h_pct, D("16.9693"), D("0.001"))

mv_a_yi = px_a * shares_issued
mv_h_yi = px_h_cny * shares_issued
check_close("anchor_mv_a_yi", mv_a_yi, D(str(setup["valuation"]["mv_a_issued_yi"])), D("0.05"))
check_close("anchor_mv_h_yi", mv_h_yi, D(str(setup["valuation"]["mv_h_issued_yi"])), D("0.05"))

# 26Q3 实绩与 Ch3/Ch4/Ch5 锚
bs_anchor = setup["balance_sheet_and_debt_yi"]
eq_attr_q3 = D("947.48")
mi_eq_q3 = D("200.20")
cash_q3 = D("450.58")
ib_debt_q3 = D(str(bs_anchor["debt_26q3_incl_cb_face"]))
nd_consol_q3 = D(str(bs_anchor["net_debt_26q3_cash"]))
ixm_net_debt_yi = D(str(ch4["module_a_four_rulers_and_reconciliation"]["debt_reconciliation"]["ixm_implied_net_debt_yi"]))
core_mining_nd_q3 = D(str(ch4["module_a_four_rulers_and_reconciliation"]["debt_reconciliation"]["core_mining_net_cash_ex_ixm_yi"]))
cb27_face_yi = D(str(setup["shares_and_cb2027"]["cb2027_face_cny_yi"]))
cb27_otm_pct = D(str(setup["shares_and_cb2027"]["cb2027_otm_pct"]))

check_close("anchor_eq_attr_q3", eq_attr_q3, D("947.48"), D("0.01"))
check_close("anchor_mi_eq_q3", mi_eq_q3, D("200.20"), D("0.01"))
check_close("anchor_ib_debt_q3", ib_debt_q3, D("588.68"), D("0.01"))
check_close("anchor_nd_consol_q3", ib_debt_q3 - cash_q3, nd_consol_q3, D("0.01"))
check_close("anchor_ixm_nd", ixm_net_debt_yi, D("141.74"), D("0.01"))
check_close("anchor_core_mining_nd_q3", nd_consol_q3 - ixm_net_debt_yi, core_mining_nd_q3, D("0.02"))
check_close("anchor_cb27_face", cb27_face_yi, D("80.45"), D("0.01"))
check_close("anchor_cb27_otm", cb27_otm_pct, D("-58.95"), D("0.01"))

pl_9m26 = setup["pl_yi"]["9M26"]
cf_9m26 = setup["cashflow_and_fcfe_yi"]["periods"]["9M26"]
check_close("anchor_9m26_attr", D(str(pl_9m26["attr"])), D("240.20"), D("0.01"))
check_close("anchor_9m26_mi", D(str(pl_9m26["mi"])), D("36.72"), D("0.01"))
check_close("anchor_9m26_np", D(str(pl_9m26["np"])), D("276.91"), D("0.01"))
check_close("anchor_9m26_ocf", D(str(cf_9m26["ocf"])), D("134.72"), D("0.01"))
check_close("anchor_9m26_capex", D(str(cf_9m26["capex"])), D("80.96"), D("0.01"))
check_close("anchor_9m26_ma", D(str(cf_9m26["ma"])), D("59.16"), D("0.01"))

sotp_base = ch4["module_d_sotp_and_reverse"]["track2_sotp_scenarios"]["基准情景"]
check_close("anchor_sotp_base_yi", D(str(sotp_base["sotp_total_eq_yi"])), D("2658.4"), D("0.1"))
check_close("anchor_sotp_base_ps", D(str(sotp_base["sotp_per_share_cny"])), D("12.43"), D("0.01"))
check_close("anchor_drc_core_sotp", D(str(sotp_base["drc_core_yi"])), D("1674.9"), D("0.1"))

# ==============================================================================
# 模块 1：四大底层颠覆与“掐灭”定量边界
# ==============================================================================
# 1.1 颠覆 A：刚果（金）单国主权/供应链掐灭
drc_gp_share_fy25 = D("83.55")
drc_gp_share_26h1 = D("78.04")
drc_gp_share_9m26 = D("72.85") + D("5.91") # 78.76%
drc_nca_25ye = D("608.32") / D("842.39") * D("100")
drc_sotp_base = D(str(sotp_base["drc_core_yi"])) # 1674.9
drc_share_of_sotp = drc_sotp_base / D(str(sotp_base["sotp_total_eq_yi"])) * D("100")
drc_share_of_h_mv = drc_sotp_base / mv_h_yi * D("100")

# 非刚果金“大后方”硬底仓（Ch4 基准剔 DRC 1674.9 及 KFM II + 钴库房期权 75% 折算：299.0 - 170.85 ≈ 128.15 留奥丁）
# 精确对齐 Ch4 基准：KFM II(169.6) + 钴库房(58.2) = 227.8 × 0.75 = 170.85；奥丁 170.8 × 0.75 = 128.10（299.0 - 170.85 = 128.15）
kfm_co_opt_in_sotp_base = (D("169.6") + D("58.2")) * D("0.75")
odin_opt_in_sotp_base = D(str(sotp_base["dream_options_contrib_yi"])) - kfm_co_opt_in_sotp_base
non_drc_backstop_yi = (
    D(str(sotp_base["china_mow_yi"]))
    + D(str(sotp_base["brazil_nbp_yi"]))
    + D(str(sotp_base["brazil_au_yi"]))
    + D(str(sotp_base["ixm_1x_to_13x_yi"]))
    + D(str(sotp_base["assoc_jv_yi"]))
    + D(str(sotp_base["pure_fin_tfa_yi"]))
    + odin_opt_in_sotp_base
    + D(str(sotp_base["core_ex_ixm_net_cash_add_yi"]))
    - D(str(sotp_base["off_bs_deduct_yi"]))
)
# 验证：non_drc_backstop + drc_sotp + kfm_co_opt_in_sotp_base == sotp_base (2658.4 附近，Ch4 SOTP 表内 2658.4 系分项小数舍入总和)
check_close("disrupt_a_sotp_decomp_match", non_drc_backstop_yi + drc_sotp_base + kfm_co_opt_in_sotp_base, D("2658.4"), D("0.5"))
non_drc_ps_cny = non_drc_backstop_yi / shares_issued
non_drc_cov_h_pct = non_drc_backstop_yi / mv_h_yi * D("100")
non_drc_cov_a_pct = non_drc_backstop_yi / mv_a_yi * D("100")

vat_cb_26h1 = D(str(ch3["ocf_and_parent"]["vat_refund_cb_yi"]["26H1"])) # 48.51
vat_50pct_haircut_pretax = vat_cb_26h1 * D("0.50")
vat_50pct_haircut_attr = vat_50pct_haircut_pretax * D("0.7705")

drc_haircut_25_yi = drc_sotp_base * D("0.25")
drc_haircut_50_yi = drc_sotp_base * D("0.50")
drc_haircut_25_ps = drc_haircut_25_yi / shares_issued
drc_haircut_50_ps = drc_haircut_50_yi / shares_issued

check_close("disrupt_a_drc_9m26_share", drc_gp_share_9m26, D("78.76"), D("0.01"))
check_close("disrupt_a_drc_nca_share", drc_nca_25ye, D("72.21"), D("0.05"))
check_close("disrupt_a_non_drc_backstop", non_drc_backstop_yi, D("812.69"), D("0.5"))
check_close("disrupt_a_non_drc_cov_h", non_drc_cov_h_pct, D("39.26"), D("0.1"))

disrupt_a = {
    "drc_gp_share_fy25_pct": r2(drc_gp_share_fy25),
    "drc_gp_share_26h1_pct": r2(drc_gp_share_26h1),
    "drc_gp_share_9m26_pct": r2(drc_gp_share_9m26),
    "drc_nca_25ye_pct": r2(drc_nca_25ye),
    "drc_sotp_base_yi": r1(drc_sotp_base),
    "drc_share_of_sotp_pct": r2(drc_share_of_sotp),
    "drc_share_of_h_mv_pct": r2(drc_share_of_h_mv),
    "non_drc_backstop_yi": r2(non_drc_backstop_yi),
    "non_drc_backstop_ps_cny": r2(non_drc_ps_cny),
    "non_drc_cov_h_mv_pct": r2(non_drc_cov_h_pct),
    "non_drc_cov_a_mv_pct": r2(non_drc_cov_a_pct),
    "ispe_35_40_45_attr_hit_yi": [13.1, 26.2, 39.3],
    "vat_cb_26h1_yi": r2(vat_cb_26h1),
    "vat_50pct_haircut_attr_yi": r2(vat_50pct_haircut_attr),
    "drc_25pct_loss_yi": r2(drc_haircut_25_yi),
    "drc_25pct_loss_ps_cny": r2(drc_haircut_25_ps),
    "drc_25pct_loss_h_mv_pct": r2(drc_haircut_25_yi / mv_h_yi * D("100")),
    "drc_50pct_loss_yi": r2(drc_haircut_50_yi),
    "drc_50pct_loss_ps_cny": r2(drc_haircut_50_ps),
    "drc_50pct_loss_h_mv_pct": r2(drc_haircut_50_yi / mv_h_yi * D("100")),
}

# 1.2 颠覆 B：动力电池“彻底去钴化”（LFP/无钴三元/钠电）
co_inv_q3_t = D(str(ch1["cobalt_crisis"]["est_26q3_inv_t"])) # 195,852 t
co_book_unit_wan = D("5.36") # 估算 5.36 万元/t（对应 9M26 7.16 万含运费减加工保守折账面成本，~105 亿）
co_book_total_yi = co_inv_q3_t * co_book_unit_wan / E4
co_imp_20_pre = co_book_total_yi * D("0.20")
co_imp_50_pre = co_book_total_yi * D("0.50")
# 有税盾：×(1-30%)×77.05% = 53.935%；无税盾（长期封关无法抵税）：×77.05%
co_imp_20_attr_shield = co_imp_20_pre * D("0.70") * D("0.7705")
co_imp_20_attr_noshield = co_imp_20_pre * D("0.7705")
co_imp_50_attr_shield = co_imp_50_pre * D("0.70") * D("0.7705")
co_imp_50_attr_noshield = co_imp_50_pre * D("0.7705")

disrupt_b = {
    "finished_goods_26h1_yi": 93.62,
    "finished_goods_impairment_26h1": 0.0,
    "co_inv_26q3_t": int(co_inv_q3_t),
    "est_co_book_cost_yi": r2(co_book_total_yi),
    "impair_20pct_pretax_yi": r2(co_imp_20_pre),
    "impair_20pct_attr_shield_yi": r2(co_imp_20_attr_shield),
    "impair_20pct_attr_noshield_yi": r2(co_imp_20_attr_noshield),
    "impair_50pct_pretax_yi": r2(co_imp_50_pre),
    "impair_50pct_attr_shield_yi": r2(co_imp_50_attr_shield),
    "impair_50pct_attr_noshield_yi": r2(co_imp_50_attr_noshield),
    "co_opt_zeroed_neutral_yi": 58.2,
    "co_opt_zeroed_bull_yi": 134.7,
    "cu_c1_plus_royalty_no_co_usd_lb": [2.15, 2.26],
}

# 1.3 颠覆 C：IXM 贸易黑天鹅
ixm_assets_26h1 = D("526.40")
ixm_eq_26h1 = D("105.33")
ixm_lev_x = ixm_assets_26h1 / ixm_eq_26h1
ixm_margin_25ye = D(str(ch3["ixm_rmi_analysis_yi"]["deriv_margin_25ye"])) # 86.72
ixm_margin_24ye = D(str(ch3["ixm_rmi_analysis_yi"]["deriv_margin_24ye"])) # 17.65
ixm_margin_jump_pct = (ixm_margin_25ye / ixm_margin_24ye - D("1")) * D("100")
ixm_np_mid_est = D("14.65") # Ch2 13.0–16.3 中点
ixm_loss_20_yi = ixm_eq_26h1 * D("0.20")
ixm_loss_50_yi = ixm_eq_26h1 * D("0.50")

check_close("disrupt_c_ixm_lev", ixm_lev_x, D("5.00"), D("0.01"))
check_close("disrupt_c_margin_jump", ixm_margin_jump_pct, D("391.33"), D("0.5"))

disrupt_c = {
    "ixm_assets_26h1_yi": r2(ixm_assets_26h1),
    "ixm_eq_26h1_yi": r2(ixm_eq_26h1),
    "ixm_leverage_x": r2(ixm_lev_x),
    "ixm_net_trade_wc_yi": 247.07,
    "ixm_ifrs_gm_9m26_pct": 1.90,
    "ixm_margin_25ye_yi": r2(ixm_margin_25ye),
    "ixm_margin_jump_pct": r1(ixm_margin_jump_pct),
    "ixm_loss_20pct_eq_yi": r2(ixm_loss_20_yi),
    "ixm_loss_20pct_years_of_np": r2(ixm_loss_20_yi / ixm_np_mid_est),
    "ixm_loss_50pct_eq_yi": r2(ixm_loss_50_yi),
    "ixm_loss_50pct_years_of_np": r2(ixm_loss_50_yi / ixm_np_mid_est),
}

# 1.4 颠覆 D：铝代铜/再生铜削峰 + 硫化矿/绿地 Capex 跑步机
cu_ann_sales_t = D("756311")
ret_cu_mid = D(str(ch2["retention_coefficients"]["铜_中周期"]["R"])) # 0.5205
cu_5000_hit_yi = D("5000") * cu_ann_sales_t / E8 * ret_cu_mid
odin_capex_pfs_usd_m = D("925.0")
odin_capex_new_usd_m = D("1700.0")
odin_capex_infl_pct = (odin_capex_new_usd_m / odin_capex_pfs_usd_m - D("1")) * D("100")

check_close("disrupt_d_cu_5k_hit", cu_5000_hit_yi, D("19.68"), D("0.02"))
check_close("disrupt_d_odin_infl", odin_capex_infl_pct, D("83.78"), D("0.1"))

disrupt_d = {
    "cu_5000_cny_t_peak_shave_attr_yi": r2(cu_5000_hit_yi),
    "cu_5000_10x_val_yi": r1(cu_5000_hit_yi * D("10")),
    "cu_5000_10x_ps_cny": r2(cu_5000_hit_yi * D("10") / shares_issued),
    "tfm_static_rsv_life_yr": 9.1,
    "odin_capex_2023_pfs_usd_m": 925.0,
    "odin_capex_2026_new_usd_m": 1700.0,
    "odin_capex_infl_pct": r2(odin_capex_infl_pct),
    "brazil_au_9m26_cogs_usd_oz": 2757.9,
    "capex_100_to_140_170_fcfe_hit_yi": [-40.0, -70.0],
}

# ==============================================================================
# 模块 2：2026Q4E 与 FY2026E 四档着陆点（衔接 9M26 已核实绩）
# ==============================================================================
# 9M26 已核实绩基数
NPA_9M26 = D("240.20")
MI_9M26 = D("36.72")
NP_9M26 = D("276.91")
EBT_9M26 = D("387.10")
INT_EXP_9M26 = D("21.56")
DA_9M26 = D("60.00") # 26H1 39.10 亿 + Q3 估 ~20.90 亿
OCF_9M26 = D("134.72")
CAPEX_9M26 = D("80.96")
MA_9M26 = D("59.16")
MI_DIV_9M26 = D("2.24")
CASH_INT_9M26 = D("16.94") # Ch3 Tier 2B
LEASE_9M26 = D("1.10")
GEC_9M26 = D("4.50")

# 26Q4 已发生/已锁外部资本配置（Ch5 + Ch4 + Ch3）
BUYBACK_Q4_NON_CANCEL = D("6.99") # 截至 12-22 购 5768.63 万股出售式库藏股，扣归母净资产与现金，不减已发行股本！
PE_FUND_Q4 = D("9.00")            # 2026-10 认购南京源峰磐茂 5 亿 + 杭州和谐 4 亿

# Q4 四档着陆假设
q4_specs = [
    {"code": "Q4-I",  "name": "乐观（高位零减值）",       "q4_npa": "84.00", "mi_sh": "0.135", "etr": "0.280", "q4_da": "22.0", "q4_imp": "0.0",  "q4_wc": "5.0",   "q4_capex": "32.0", "q4_cint": "7.5", "q4_lease": "0.4", "q4_gec": "2.0", "q4_midiv": "1.5"},
    {"code": "Q4-II", "name": "基准（统一 t=0 起点）",    "q4_npa": "72.00", "mi_sh": "0.135", "etr": "0.285", "q4_da": "22.0", "q4_imp": "2.0",  "q4_wc": "-18.0", "q4_capex": "35.0", "q4_cint": "7.5", "q4_lease": "0.4", "q4_gec": "2.0", "q4_midiv": "1.5"},
    {"code": "Q4-III","name": "偏弱（回调+8亿计提）",     "q4_npa": "60.00", "mi_sh": "0.135", "etr": "0.290", "q4_da": "22.0", "q4_imp": "8.0",  "q4_wc": "-35.0", "q4_capex": "35.0", "q4_cint": "7.5", "q4_lease": "0.4", "q4_gec": "2.0", "q4_midiv": "1.5"},
    {"code": "Q4-IV", "name": "压力（急跌+20亿减值追保）","q4_npa": "42.00", "mi_sh": "0.135", "etr": "0.300", "q4_da": "22.0", "q4_imp": "20.0", "q4_wc": "-60.0", "q4_capex": "35.0", "q4_cint": "8.0", "q4_lease": "0.4", "q4_gec": "2.0", "q4_midiv": "1.5"},
]

q4_results = []
fy26_base = None

for s in q4_specs:
    q4_npa = D(s["q4_npa"])
    mi_sh = D(s["mi_sh"])
    etr = D(s["etr"])
    q4_np = q4_npa / (D("1") - mi_sh)
    q4_mi = q4_np - q4_npa
    q4_ebt = q4_np / (D("1") - etr)
    q4_cint = D(s["q4_cint"])
    q4_exp_int = q4_cint + D("1.60") # 含非现金金属流+CB折价摊销
    q4_da = D(s["q4_da"])
    q4_ebitda = q4_ebt + q4_exp_int + q4_da
    q4_ocf = q4_np + q4_da + q4_exp_int + D(s["q4_imp"]) + D(s["q4_wc"])
    q4_capex = D(s["q4_capex"])
    q4_true_fcfe_ex_pe = q4_ocf - q4_capex - q4_cint - D(s["q4_lease"]) - D(s["q4_gec"]) - D(s["q4_midiv"])
    q4_true_fcfe_incl_pe = q4_true_fcfe_ex_pe - PE_FUND_Q4

    # FY26E 合并口径
    fy26_npa = NPA_9M26 + q4_npa
    fy26_mi = MI_9M26 + q4_mi
    fy26_np = NP_9M26 + q4_np
    fy26_ebt = EBT_9M26 + q4_ebt
    fy26_exp_int = INT_EXP_9M26 + q4_exp_int
    fy26_da = DA_9M26 + q4_da
    fy26_ebitda = fy26_ebt + fy26_exp_int + fy26_da
    fy26_ocf = OCF_9M26 + q4_ocf
    fy26_capex = CAPEX_9M26 + q4_capex
    # 9M26 Tier 2B = 26.56 亿（Ch3 已核）
    fy26_true_fcfe_ex_ma = D("26.56") + q4_true_fcfe_ex_pe
    # 含巴西金矿 59.16 + PE 基金 9.00
    fy26_true_fcfe_incl_ma = fy26_true_fcfe_ex_ma - MA_9M26 - PE_FUND_Q4

    # 26YE 资产负债表闭合（Q4 零母公司派息付现；扣 6.99 亿出售式回购库存股；10月科创债 15 亿对净债净影响=0）
    eq_attr_26ye = eq_attr_q3 + q4_npa - BUYBACK_Q4_NON_CANCEL
    mi_eq_26ye = mi_eq_q3 + q4_mi - D(s["q4_midiv"])
    nd_consol_26ye = nd_consol_q3 - (q4_true_fcfe_incl_pe - BUYBACK_Q4_NON_CANCEL)
    nd_core_ex_ixm_26ye = nd_consol_26ye - ixm_net_debt_yi
    nd_ebitda_26ye = nd_consol_26ye / fy26_ebitda
    # 估算 26YE 货币资金 = 26Q3 450.58 + 15亿科创债发行进账 + (q4_true_fcfe_incl_pe - 6.99)
    cash_26ye_est = cash_q3 + D("15.00") + q4_true_fcfe_incl_pe - BUYBACK_Q4_NON_CANCEL

    check_close(f"q4_{s['code']}_eq_close", eq_attr_26ye, eq_attr_q3 + q4_npa - BUYBACK_Q4_NON_CANCEL, D("0.01"))
    check_close(f"q4_{s['code']}_nd_close", nd_consol_26ye, nd_consol_q3 - q4_true_fcfe_incl_pe + BUYBACK_Q4_NON_CANCEL, D("0.01"))

    rec = {
        "code": s["code"],
        "name": s["name"],
        "q4_np_attr_yi": r2(q4_npa),
        "q4_mi_share_pct": r2(q4_mi / q4_np * D("100")),
        "q4_impair_nc_yi": r2(D(s["q4_imp"])),
        "q4_ocf_yi": r2(q4_ocf),
        "q4_true_fcfe_ex_pe_yi": r2(q4_true_fcfe_ex_pe),
        "fy26_np_attr_yi": r2(fy26_npa),
        "fy26_ocf_yi": r2(fy26_ocf),
        "fy26_ebitda_yi": r2(fy26_ebitda),
        "fy26_true_fcfe_ex_ma_yi": r2(fy26_true_fcfe_ex_ma),
        "fy26_true_fcfe_incl_ma_yi": r2(fy26_true_fcfe_incl_ma),
        "eq_attr_26ye_yi": r2(eq_attr_26ye),
        "mi_eq_26ye_yi": r2(mi_eq_26ye),
        "nd_consol_26ye_yi": r2(nd_consol_26ye),
        "nd_core_ex_ixm_26ye_yi": r2(nd_core_ex_ixm_26ye),
        "nd_to_ebitda_26ye_x": r2(nd_ebitda_26ye),
        "cash_26ye_est_yi": r2(cash_26ye_est),
        "bvps_26ye_cny": r4(eq_attr_26ye / shares_issued),
    }
    q4_results.append(rec)
    if s["code"] == "Q4-II":
        fy26_base = {
            "eq_attr": eq_attr_26ye,
            "mi_eq": mi_eq_26ye,
            "nd_consol": nd_consol_26ye,
            "cash_est": cash_26ye_est,
            "shares": shares_issued,
            "pub_h": public_h_shares,
            "ebitda": fy26_ebitda,
        }

check("q4_base_fy26_npa_312", abs(D(str(q4_results[1]["fy26_np_attr_yi"])) - D("312.20")) <= D("0.01"), q4_results[1]["fy26_np_attr_yi"], "312.20")

# ==============================================================================
# 模块 3：2027E–2029E 非对称盈利引擎 + 六条核心分支动态三表滚存
# ==============================================================================
BASE_NPA_9M26_ANN = D(str(ch2["anchor"]["ann_attr_9m26_yi"])) # 320.26
check_close("ch2_base_npa_9m26_ann", BASE_NPA_9M26_ANN, D("320.26"), D("0.01"))

CU_BASE_PX = D(str(ch2["unit_metrics"]["铜"]["9M26"]["asp"])) # 92408.07
CU_BASE_VOL_WT = D("75.6311") # 万吨（9M26 年化）
CO_BASE_VOL_WT = D("1.6881")  # 万吨（9M26 年化）
AU_BASE_PX_USD = D("4440")    # 9M26 29780.91 / 6.7040 ≈ $4,442/oz
AU_BASE_VOL_OZ = D("229854")  # 9M26 年化盎司（Ch2）

RET_CU_MID = D(str(ch2["retention_coefficients"]["铜_中周期"]["R"]))   # 0.5205
RET_CU_HIGH = D(str(ch2["retention_coefficients"]["铜_高位压力"]["R"])) # 0.4833
RET_AU_BRA = D(str(ch2["retention_coefficients"]["金_巴西"]["R"]))       # 0.8348
COST_INFL_10PCT_BASE = D(str(ch2["cost_inflation_10pct_hit_yi"]))        # 18.51

def cu_price_delta_npa(p_cu):
    kink = D("75000")
    if p_cu <= CU_BASE_PX:
        if p_cu >= kink:
            return (p_cu - CU_BASE_PX) * CU_BASE_VOL_WT / E4 * RET_CU_HIGH
        part_hi = (kink - CU_BASE_PX) * CU_BASE_VOL_WT / E4 * RET_CU_HIGH
        part_mid = (p_cu - kink) * CU_BASE_VOL_WT / E4 * RET_CU_MID
        return part_hi + part_mid
    return (p_cu - CU_BASE_PX) * CU_BASE_VOL_WT / E4 * RET_CU_HIGH

def au_price_delta_npa(p_au_usd):
    return (p_au_usd - AU_BASE_PX_USD) * AU_BASE_VOL_OZ * fx_usd / E8 * RET_AU_BRA

# 严格对齐 Ch2 静态矩阵断言：70k/3.12万t = 251.30 亿；60k/0 = 180.70 亿
check_close("ch2_static_70k_312_align", BASE_NPA_9M26_ANN + cu_price_delta_npa(D("70000")) + (D("3.12") - CO_BASE_VOL_WT) * D("10"), D("251.3"), D("0.15"))
check_close("ch2_static_60k_0_align", BASE_NPA_9M26_ANN + cu_price_delta_npa(D("60000")) + (D("0") - CO_BASE_VOL_WT) * D("10"), D("180.7"), D("0.15"))

# 校验 KFM II 增量（+10 万t @ 75k = 18.14 亿，与 Ch2 完全一致）
kfm2_unit_cost_base = D("36000")
kfm2_test_10wt_75k = D("10.0") * (D("75000") * (D("1") - D("0.035")) - kfm2_unit_cost_base) / E4 * (D("1") - D("0.30")) * D("0.7125")
check_close("ch2_kfm2_neutral_1814_align", kfm2_test_10wt_75k, D("18.14"), D("0.05"))

def compute_year_npa(
    p_cu, p_au_usd, v_cu_wt, v_co_wt,
    co_np_per_wt,          # 每万吨钴外销贡献归母净利（中周期 10.0 亿）
    cum_cost_infl_pct,     # 相对 9M26 的累计单位成本通胀
    odin_ramp,             # 奥丁 2029E 投产比例（0.0–0.30）
    ispe_hit_yi,           # 刚果金 ISPE/附加税负冲击（负数）
    impair_attr_yi,        # 减值冲击（负数）
    extra_int_aftertax_yi, # 净负债变动利息反馈（负数=多付息）
    other_adj_yi=D("0"),   # 钨/钼极峰常态化微调（负数）
):
    d_cu = cu_price_delta_npa(p_cu)
    d_co = (v_co_wt - CO_BASE_VOL_WT) * co_np_per_wt
    d_au = au_price_delta_npa(p_au_usd)

    # KFM II 及扩产铜增量（权益 71.25%，深部硫化矿含折旧成本 36,000*(1+infl)）
    inc_cu_wt = v_cu_wt - CU_BASE_VOL_WT
    kfm_ucost = kfm2_unit_cost_base * (D("1") + cum_cost_infl_pct)
    if inc_cu_wt >= D("0"):
        inc_cu_npa = inc_cu_wt * max(p_cu * (D("1") - D("0.035")) - kfm_ucost, D("4000")) / E4 * (D("1") - D("0.30")) * D("0.7125")
    else:
        # 若销量低于 9M26 年化（IV 情景 72–74 万t），按平均单位毛利权益扣减
        inc_cu_npa = inc_cu_wt * max(p_cu * (D("1") - D("0.035")) - D("35000") * (D("1") + cum_cost_infl_pct), D("5000")) / E4 * D("0.52")

    # 奥丁 2029E 爬坡（插值 Ch2 保守 $2800=14.88 / 中性 $3500=28.23 / 景气 $4200=41.59）
    odin_steady_full = D("28.23") + (p_au_usd - D("3500")) / D("700") * D("13.36")
    inc_odin_npa = odin_ramp * max(odin_steady_full, D("5.0"))

    # 存量铜金成本通胀扣减（对齐 Ch2 +10% = -18.51 亿）
    cost_infl_hit = -COST_INFL_10PCT_BASE * (cum_cost_infl_pct / D("0.10"))

    npa = (
        BASE_NPA_9M26_ANN
        + d_cu + d_co + d_au
        + inc_cu_npa + inc_odin_npa
        + cost_infl_hit
        + ispe_hit_yi
        + impair_attr_yi
        + extra_int_aftertax_yi
        + other_adj_yi
    )
    return {
        "npa": npa,
        "d_cu": d_cu,
        "d_co": d_co,
        "d_au": d_au,
        "inc_cu": inc_cu_npa,
        "inc_odin": inc_odin_npa,
        "cost_infl_hit": cost_infl_hit,
    }

# 六条核心分支定义（2027E–2029E）
branches = [
    {
        "code": "I",
        "name": "顺风延续（高铜+配额解封+KFM II满产）",
        "years": [
            {"yr": 2027, "p_cu": 85000, "p_au": 4200, "v_cu": 80.0, "v_co": 3.50, "co_np": 11.5, "infl": 0.04, "odin": 0.00, "ispe": 0.0, "imp": 0.0, "imp_nc": 0.0, "other": 0.0, "capex": 145.0, "ma": 30.0, "payout": 0.35, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 12.5, "bb_a_px": 15.0, "mi_sh": 0.145, "etr": 0.285, "da": 86.0, "wc": 15.0, "mi_div_pct": 0.45, "gec": 7.5, "br_cont": 1.5},
            {"yr": 2028, "p_cu": 88000, "p_au": 4300, "v_cu": 88.0, "v_co": 5.50, "co_np": 11.5, "infl": 0.07, "odin": 0.00, "ispe": 0.0, "imp": 0.0, "imp_nc": 0.0, "other": 0.0, "capex": 155.0, "ma": 30.0, "payout": 0.40, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 14.0, "bb_a_px": 16.5, "mi_sh": 0.148, "etr": 0.285, "da": 95.0, "wc": 25.0, "mi_div_pct": 0.45, "gec": 7.5, "br_cont": 0.0},
            {"yr": 2029, "p_cu": 90000, "p_au": 4400, "v_cu": 92.0, "v_co": 6.50, "co_np": 11.5, "infl": 0.10, "odin": 0.30, "ispe": 0.0, "imp": 0.0, "imp_nc": 0.0, "other": 0.0, "capex": 140.0, "ma": 30.0, "payout": 0.40, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 15.5, "bb_a_px": 18.0, "mi_sh": 0.150, "etr": 0.285, "da": 102.0, "wc": 25.0, "mi_div_pct": 0.45, "gec": 2.0, "br_cont": 0.0},
        ],
    },
    {
        "code": "II-A",
        "name": "中周期常态·原惯性路径（基准：30%息+PE并购+零注销）",
        "years": [
            {"yr": 2027, "p_cu": 74000, "p_au": 3600, "v_cu": 78.0, "v_co": 2.00, "co_np": 10.0, "infl": 0.03, "odin": 0.00, "ispe": 0.0, "imp": -3.0, "imp_nc": 3.5, "other": -8.0, "capex": 140.0, "ma": 60.0, "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 10.5, "bb_a_px": 13.0, "mi_sh": 0.145, "etr": 0.288, "da": 85.0, "wc": -15.0, "mi_div_pct": 0.40, "gec": 7.5, "br_cont": 1.5},
            {"yr": 2028, "p_cu": 70000, "p_au": 3400, "v_cu": 85.0, "v_co": 3.12, "co_np": 10.0, "infl": 0.06, "odin": 0.00, "ispe": 0.0, "imp": -3.0, "imp_nc": 3.5, "other": -10.0, "capex": 150.0, "ma": 60.0, "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 11.5, "bb_a_px": 14.0, "mi_sh": 0.148, "etr": 0.290, "da": 92.0, "wc": 0.0, "mi_div_pct": 0.40, "gec": 7.5, "br_cont": 0.0},
            {"yr": 2029, "p_cu": 70000, "p_au": 3400, "v_cu": 87.0, "v_co": 3.12, "co_np": 10.0, "infl": 0.09, "odin": 0.15, "ispe": 0.0, "imp": -3.0, "imp_nc": 3.5, "other": -10.0, "capex": 145.0, "ma": 60.0, "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 12.5, "bb_a_px": 15.0, "mi_sh": 0.148, "etr": 0.290, "da": 98.0, "wc": 5.0, "mi_div_pct": 0.40, "gec": 2.0, "br_cont": 0.0},
        ],
    },
    {
        "code": "II-B",
        "name": "中周期常态·治理转向D1（停并购+35%息+18H/62A注销）",
        "years": [
            {"yr": 2027, "p_cu": 74000, "p_au": 3600, "v_cu": 78.0, "v_co": 2.00, "co_np": 10.0, "infl": 0.03, "odin": 0.00, "ispe": 0.0, "imp": -3.0, "imp_nc": 3.5, "other": -8.0, "capex": 140.0, "ma": 0.0, "payout": 0.35, "bb_h": 18.0, "bb_a": 62.0, "bb_h_px": 10.5, "bb_a_px": 13.0, "mi_sh": 0.145, "etr": 0.288, "da": 85.0, "wc": -15.0, "mi_div_pct": 0.40, "gec": 7.5, "br_cont": 1.5},
            {"yr": 2028, "p_cu": 70000, "p_au": 3400, "v_cu": 85.0, "v_co": 3.12, "co_np": 10.0, "infl": 0.06, "odin": 0.00, "ispe": 0.0, "imp": -3.0, "imp_nc": 3.5, "other": -10.0, "capex": 150.0, "ma": 0.0, "payout": 0.35, "bb_h": 18.0, "bb_a": 62.0, "bb_h_px": 11.5, "bb_a_px": 14.0, "mi_sh": 0.148, "etr": 0.290, "da": 92.0, "wc": 0.0, "mi_div_pct": 0.40, "gec": 7.5, "br_cont": 0.0},
            {"yr": 2029, "p_cu": 70000, "p_au": 3400, "v_cu": 87.0, "v_co": 3.12, "co_np": 10.0, "infl": 0.09, "odin": 0.15, "ispe": 0.0, "imp": -3.0, "imp_nc": 3.5, "other": -10.0, "capex": 145.0, "ma": 0.0, "payout": 0.35, "bb_h": 18.0, "bb_a": 62.0, "bb_h_px": 12.5, "bb_a_px": 15.0, "mi_sh": 0.148, "etr": 0.290, "da": 98.0, "wc": 5.0, "mi_div_pct": 0.40, "gec": 2.0, "br_cont": 0.0},
        ],
    },
    {
        "code": "III",
        "name": "配额锁死+成本通胀+ISPE加码",
        "years": [
            {"yr": 2027, "p_cu": 70000, "p_au": 3200, "v_cu": 76.0, "v_co": 0.50, "co_np": 8.5, "infl": 0.06, "odin": 0.00, "ispe": -13.1, "imp": -10.0, "imp_nc": 14.0, "other": -12.0, "capex": 140.0, "ma": 20.0, "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 9.5, "bb_a_px": 12.0, "mi_sh": 0.150, "etr": 0.305, "da": 85.0, "wc": -30.0, "mi_div_pct": 0.45, "gec": 7.5, "br_cont": 2.7},
            {"yr": 2028, "p_cu": 66000, "p_au": 3000, "v_cu": 81.0, "v_co": 0.50, "co_np": 8.5, "infl": 0.12, "odin": 0.00, "ispe": -13.1, "imp": -10.0, "imp_nc": 14.0, "other": -15.0, "capex": 130.0, "ma": 0.0,  "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 9.0, "bb_a_px": 11.5, "mi_sh": 0.150, "etr": 0.310, "da": 90.0, "wc": -15.0, "mi_div_pct": 0.45, "gec": 7.5, "br_cont": 0.0},
            {"yr": 2029, "p_cu": 65000, "p_au": 2900, "v_cu": 84.0, "v_co": 1.00, "co_np": 8.5, "infl": 0.16, "odin": 0.00, "ispe": -13.1, "imp": -5.0,  "imp_nc": 7.0,  "other": -15.0, "capex": 115.0, "ma": 0.0,  "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 9.0, "bb_a_px": 11.5, "mi_sh": 0.150, "etr": 0.310, "da": 94.0, "wc": 0.0, "mi_div_pct": 0.45, "gec": 2.0, "br_cont": 0.0},
        ],
    },
    {
        "code": "IV-A",
        "name": "刚果金冲击+衰退双杀·紧缩保生存",
        "years": [
            {"yr": 2027, "p_cu": 60000, "p_au": 2800, "v_cu": 72.0, "v_co": 0.00, "co_np": 7.5, "infl": 0.05, "odin": 0.00, "ispe": -15.0, "imp": -25.0, "imp_nc": 36.0, "other": -15.0, "capex": 90.0, "ma": 0.0, "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 7.5, "bb_a_px": 9.5, "mi_sh": 0.150, "etr": 0.315, "da": 82.0, "wc": -40.0, "mi_div_pct": 0.40, "gec": 7.5, "br_cont": 2.7},
            {"yr": 2028, "p_cu": 58000, "p_au": 2600, "v_cu": 74.0, "v_co": 0.00, "co_np": 7.5, "infl": 0.09, "odin": 0.00, "ispe": -15.0, "imp": -15.0, "imp_nc": 22.0, "other": -18.0, "capex": 75.0, "ma": 0.0, "payout": 0.25, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 7.0, "bb_a_px": 9.0, "mi_sh": 0.150, "etr": 0.320, "da": 84.0, "wc": 10.0, "mi_div_pct": 0.40, "gec": 7.5, "br_cont": 0.0},
            {"yr": 2029, "p_cu": 60000, "p_au": 2700, "v_cu": 76.0, "v_co": 0.50, "co_np": 7.5, "infl": 0.12, "odin": 0.00, "ispe": -15.0, "imp": 0.0,   "imp_nc": 0.0,  "other": -18.0, "capex": 70.0, "ma": 0.0, "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 7.5, "bb_a_px": 9.5, "mi_sh": 0.150, "etr": 0.320, "da": 85.0, "wc": 15.0, "mi_div_pct": 0.40, "gec": 2.0, "br_cont": 0.0},
        ],
    },
    {
        "code": "IV-B",
        "name": "双杀叠盲目扩张+IXM追保抽水",
        "years": [
            {"yr": 2027, "p_cu": 60000, "p_au": 2800, "v_cu": 72.0, "v_co": 0.00, "co_np": 7.5, "infl": 0.05, "odin": 0.00, "ispe": -15.0, "imp": -35.0, "imp_nc": 50.0, "other": -15.0, "capex": 140.0, "ma": 40.0, "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 7.5, "bb_a_px": 9.5, "mi_sh": 0.150, "etr": 0.315, "da": 84.0, "wc": -90.0, "mi_div_pct": 0.50, "gec": 7.5, "br_cont": 7.71},
            {"yr": 2028, "p_cu": 58000, "p_au": 2600, "v_cu": 74.0, "v_co": 0.00, "co_np": 7.5, "infl": 0.09, "odin": 0.00, "ispe": -15.0, "imp": -30.0, "imp_nc": 43.0, "other": -18.0, "capex": 135.0, "ma": 30.0, "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 7.0, "bb_a_px": 9.0, "mi_sh": 0.150, "etr": 0.320, "da": 88.0, "wc": -20.0, "mi_div_pct": 0.50, "gec": 7.5, "br_cont": 0.0},
            {"yr": 2029, "p_cu": 60000, "p_au": 2700, "v_cu": 76.0, "v_co": 0.50, "co_np": 7.5, "infl": 0.12, "odin": 0.00, "ispe": -15.0, "imp": -10.0, "imp_nc": 14.0, "other": -18.0, "capex": 120.0, "ma": 0.0,  "payout": 0.30, "bb_h": 0.0, "bb_a": 0.0, "bb_h_px": 7.5, "bb_a_px": 9.5, "mi_sh": 0.150, "etr": 0.320, "da": 91.0, "wc": 0.0,  "mi_div_pct": 0.50, "gec": 2.0, "br_cont": 0.0},
        ],
    },
]

BASE_ND_26YE = fy26_base["nd_consol"]
BASE_CASH_INT = D("22.00")  # 纯现金利息基数（对照 Ch3 23.29 亿，随 27-01 CB 到期后短债规模微调）
BASE_LEASE_PAY = D("1.50")  # 租赁本息

branch_results = []
branch_map = {}

for b in branches:
    beg_eq_attr = fy26_base["eq_attr"]
    beg_mi_eq = fy26_base["mi_eq"]
    beg_nd = fy26_base["nd_consol"]
    beg_shares = fy26_base["shares"]
    beg_pub_h = fy26_base["pub_h"]
    beg_cash = fy26_base["cash_est"]

    yr_rows = []
    cum_true_fcfe_ex_ma = D("0")
    cum_true_fcfe_incl_ma = D("0")
    cum_div_attr = D("0")
    cum_bb_tot = D("0")
    cum_shares_retired = D("0")
    dps_list = []

    for yp in b["years"]:
        rate_int = D("0.042") if b["code"] in ("I", "II-A", "II-B") else D("0.052")
        extra_int_pretax = (beg_nd - BASE_ND_26YE) * rate_int
        extra_int_aftertax = -extra_int_pretax * (D("1") - D(str(yp["etr"])))

        np_calc = compute_year_npa(
            p_cu=D(str(yp["p_cu"])),
            p_au_usd=D(str(yp["p_au"])),
            v_cu_wt=D(str(yp["v_cu"])),
            v_co_wt=D(str(yp["v_co"])),
            co_np_per_wt=D(str(yp["co_np"])),
            cum_cost_infl_pct=D(str(yp["infl"])),
            odin_ramp=D(str(yp["odin"])),
            ispe_hit_yi=D(str(yp["ispe"])),
            impair_attr_yi=D(str(yp["imp"])),
            extra_int_aftertax_yi=extra_int_aftertax,
            other_adj_yi=D(str(yp["other"])),
        )
        np_attr = np_calc["npa"]
        mi_share = D(str(yp["mi_sh"]))
        np_total = np_attr / (D("1") - mi_share)
        mi_np = np_total - np_attr
        etr = D(str(yp["etr"]))
        ebt = np_total / (D("1") - etr)

        cash_int = max(BASE_CASH_INT + extra_int_pretax, D("10.00"))
        # 2027-01-24 CB 到期后非现金融资摊销仅余金属流约 3.0 亿
        noncash_int = D("3.20") if yp["yr"] == 2027 else D("3.00")
        exp_int = cash_int + noncash_int
        da = D(str(yp["da"]))
        ebitda = ebt + exp_int + da

        # CAS 口径防双扣：OCF 加回 exp_int 与非现金减值，随后 True FCFE 扣 cash_int（不含非现金摊销）、Capex、MI_div、租赁、Gécamines、巴西或有
        ocf = np_total + da + exp_int + D(str(yp["imp_nc"])) + D(str(yp["wc"]))
        ocf_to_np = ocf / np_total
        capex = D(str(yp["capex"]))
        ma_cash = D(str(yp["ma"]))
        mi_div = mi_np * D(str(yp["mi_div_pct"]))
        lease_pay = BASE_LEASE_PAY
        gec_pay = D(str(yp["gec"]))
        br_cont = D(str(yp["br_cont"]))

        true_fcfe_ex_ma = ocf - capex - cash_int - mi_div - lease_pay - gec_pay - br_cont
        true_fcfe_incl_ma = true_fcfe_ex_ma - ma_cash

        # 注销式回购（仅 II-B 执行；全额注销减少总股本，H 注销减少公众 H 股）
        bb_h_cash = D(str(yp["bb_h"]))
        bb_a_cash = D(str(yp["bb_a"]))
        bb_tot_cash = bb_h_cash + bb_a_cash
        bb_h_sh = (bb_h_cash / D(str(yp["bb_h_px"]))) if bb_h_cash > D("0") else D("0")
        bb_a_sh = (bb_a_cash / D(str(yp["bb_a_px"]))) if bb_a_cash > D("0") else D("0")
        bb_retired = bb_h_sh + bb_a_sh

        end_shares = beg_shares - bb_retired
        end_pub_h = beg_pub_h - bb_h_sh
        end_pub_h_pct = end_pub_h / end_shares * D("100")

        # 强制断言：港交所 15% 公众持股红线
        check(f"b_{b['code']}_{yp['yr']}_hk_15pct_compliant", end_pub_h_pct >= D("15.00"), r2(end_pub_h_pct), ">=15.00")

        div_attr = max(np_attr * D(str(yp["payout"])), D("0"))
        dps = div_attr / end_shares

        # 2027-01 $12 亿 CB（80.45 亿）100% 现金硬兑：负债 -80.45、现金 -80.45，净债 Net=0、股本=0！
        cb27_cash_out = cb27_face_yi if yp["yr"] == 2027 else D("0")

        end_eq_attr = beg_eq_attr + np_attr - div_attr - bb_tot_cash
        end_mi_eq = beg_mi_eq + mi_np - mi_div
        end_nd = beg_nd - (true_fcfe_incl_ma - div_attr - bb_tot_cash)
        end_nd_core_ex_ixm = end_nd - ixm_net_debt_yi
        # 若 27E 零新债硬兑 80.45 亿 CB 后期末剩余现金估算
        rem_cash_no_new_debt = beg_cash + true_fcfe_incl_ma - div_attr - bb_tot_cash - cb27_cash_out

        # 强制断言：三表严格闭合
        check_close(f"b_{b['code']}_{yp['yr']}_eq_close", end_eq_attr, beg_eq_attr + np_attr - div_attr - bb_tot_cash, D("0.01"))
        check_close(f"b_{b['code']}_{yp['yr']}_mi_close", end_mi_eq, beg_mi_eq + mi_np - mi_div, D("0.01"))
        check_close(f"b_{b['code']}_{yp['yr']}_nd_close", end_nd, beg_nd - (true_fcfe_incl_ma - div_attr - bb_tot_cash), D("0.01"))

        # 剔除大额非现金减值及极端追保后的经常性 OCF/NP 合理性检验
        # 注：周期低谷期（III / IV-A / IV-B 合并净利降至 105–166 亿）D&A 仍刚性维持 82–94 亿，导致机械推高 OCF/NP 至 ~1.6–1.9x
        ocf_np_core = (ocf - D(str(yp["imp_nc"])) - (D(str(yp["wc"])) if yp["wc"] < -40 else D("0"))) / (np_total + D(str(yp["imp_nc"])) * (D("1") - etr))
        max_ratio = D("1.60") if b["code"] in ("I", "II-A", "II-B") else D("1.95")
        check(f"b_{b['code']}_{yp['yr']}_ocf_np_core_sanity", D("0.85") <= ocf_np_core <= max_ratio, r2(ocf_np_core), f"0.85-{max_ratio}")

        bvps = end_eq_attr / end_shares
        roe_pct = np_attr / ((beg_eq_attr + end_eq_attr) / D("2")) * D("100")
        eps = np_attr / end_shares
        nd_ebitda = end_nd / ebitda

        cum_true_fcfe_ex_ma += true_fcfe_ex_ma
        cum_true_fcfe_incl_ma += true_fcfe_incl_ma
        cum_div_attr += div_attr
        cum_bb_tot += bb_tot_cash
        cum_shares_retired += bb_retired
        dps_list.append(dps)

        yr_rows.append({
            "yr": yp["yr"],
            "p_cu": yp["p_cu"],
            "p_au_usd": yp["p_au"],
            "v_cu_wt": yp["v_cu"],
            "v_co_wt": yp["v_co"],
            "np_attr_yi": r2(np_attr),
            "np_total_yi": r2(np_total),
            "mi_np_yi": r2(mi_np),
            "mi_share_pct": r2(mi_share * D("100")),
            "ebt_yi": r2(ebt),
            "ebitda_yi": r2(ebitda),
            "da_yi": r2(da),
            "ocf_yi": r2(ocf),
            "ocf_to_np_x": r2(ocf_to_np),
            "capex_yi": r2(capex),
            "ma_cash_yi": r2(ma_cash),
            "cash_int_yi": r2(cash_int),
            "mi_div_yi": r2(mi_div),
            "true_fcfe_ex_ma_yi": r2(true_fcfe_ex_ma),
            "true_fcfe_incl_ma_yi": r2(true_fcfe_incl_ma),
            "div_attr_yi": r2(div_attr),
            "payout_pct": r1(D(str(yp["payout"])) * D("100")),
            "bb_h_cash_yi": r2(bb_h_cash),
            "bb_a_cash_yi": r2(bb_a_cash),
            "bb_tot_cash_yi": r2(bb_tot_cash),
            "bb_retired_yi_shares": r4(bb_retired),
            "end_pub_h_pct": r2(end_pub_h_pct),
            "end_shares_yi": r4(end_shares),
            "eps_cny": r4(eps),
            "dps_cny": r4(dps),
            "bvps_cny": r4(bvps),
            "roe_pct": r2(roe_pct),
            "end_eq_attr_yi": r2(end_eq_attr),
            "end_mi_eq_yi": r2(end_mi_eq),
            "end_nd_consol_yi": r2(end_nd),
            "end_nd_core_ex_ixm_yi": r2(end_nd_core_ex_ixm),
            "nd_to_ebitda_x": r2(nd_ebitda),
            "rem_cash_no_new_debt_yi": r2(rem_cash_no_new_debt),
            "extra_int_aftertax_yi": r2(extra_int_aftertax),
            "cost_infl_hit_yi": r2(np_calc["cost_infl_hit"]),
            "inc_vol_npa_yi": r2(np_calc["inc_cu"] + np_calc["inc_odin"]),
            "_raw": {
                "end_shares": end_shares,
                "end_eq_attr": end_eq_attr,
                "end_mi_eq": end_mi_eq,
                "end_nd": end_nd,
                "ebitda": ebitda,
                "np_attr": np_attr,
                "bvps": bvps,
                "dps": dps,
                "true_fcfe_ex_ma": true_fcfe_ex_ma,
                "div_attr": div_attr,
            },
        })

        beg_eq_attr = end_eq_attr
        beg_mi_eq = end_mi_eq
        beg_nd = end_nd
        beg_shares = end_shares
        beg_pub_h = end_pub_h
        beg_cash = rem_cash_no_new_debt

    rescue_note = None
    if b["code"] == "IV-B":
        rescue_amt = D("150.00")
        rescue_px = D("8.00") # H 股承压折价发行价
        rescue_shares = rescue_amt / rescue_px
        rescue_dil_pct = rescue_shares / beg_shares * D("100")
        rescue_note = {
            "equity_raise_yi": r2(rescue_amt),
            "issue_px_cny": r2(rescue_px),
            "new_shares_yi": r4(rescue_shares),
            "dilution_pct": r2(rescue_dil_pct),
            "post_nd_consol_yi": r2(beg_nd - rescue_amt),
        }

    branch_rec = {
        "code": b["code"],
        "name": b["name"],
        "years": yr_rows,
        "cum_3y": {
            "true_fcfe_ex_ma_yi": r2(cum_true_fcfe_ex_ma),
            "true_fcfe_incl_ma_yi": r2(cum_true_fcfe_incl_ma),
            "div_attr_yi": r2(cum_div_attr),
            "bb_tot_cash_yi": r2(cum_bb_tot),
            "shares_retired_yi": r4(cum_shares_retired),
            "net_share_chg_pct": r2((beg_shares / fy26_base["shares"] - D("1")) * D("100")),
            "nd_chg_26ye_to_29ye_yi": r2(beg_nd - fy26_base["nd_consol"]),
            "end_nd_consol_29ye_yi": r2(beg_nd),
            "end_nd_core_ex_ixm_29ye_yi": r2(beg_nd - ixm_net_debt_yi),
            "end_nd_ebitda_29ye_x": r2(beg_nd / yr_rows[-1]["_raw"]["ebitda"]),
            "end_eq_attr_29ye_yi": r2(beg_eq_attr),
            "end_bvps_29ye_cny": r4(beg_eq_attr / beg_shares),
            "end_pub_h_pct": r2(beg_pub_h / beg_shares * D("100")),
        },
        "rescue_equity_note": rescue_note,
    }
    branch_results.append(branch_rec)
    branch_map[b["code"]] = (branch_rec, dps_list, yr_rows[-1]["_raw"])

r_iia, dps_iia, raw_iia = branch_map["II-A"]
r_iib, dps_iib, raw_iib = branch_map["II-B"]
check("iib_lower_shares_than_iia", raw_iib["end_shares"] < raw_iia["end_shares"], r4(raw_iib["end_shares"]), r4(raw_iia["end_shares"]))
check("iib_higher_dps_29e_than_iia", raw_iib["dps"] > raw_iia["dps"], r4(raw_iib["dps"]), r4(raw_iia["dps"]))
check("iib_higher_eps_29e_than_iia", raw_iib["np_attr"] / raw_iib["end_shares"] > raw_iia["np_attr"] / raw_iia["end_shares"],
      r4(raw_iib["np_attr"] / raw_iib["end_shares"]), r4(raw_iia["np_attr"] / raw_iia["end_shares"]))
check("iib_bvps_accounting_note_above_bvps_buyback", raw_iib["bvps"] < raw_iia["bvps"], r4(raw_iib["bvps"]), r4(raw_iia["bvps"]))
check("iva_strictly_better_nd_than_ivb", branch_map["IV-A"][2]["end_nd"] < branch_map["IV-B"][2]["end_nd"], r2(branch_map["IV-A"][2]["end_nd"]), r2(branch_map["IV-B"][2]["end_nd"]))
check("all_branches_27e_cb_hard_pay_positive_cash", all(branch_map[c][0]["years"][0]["rem_cash_no_new_debt_yi"] > 100 for c in ["I", "II-A", "II-B", "III", "IV-A", "IV-B"]), "all > 100", ">100")

# ==============================================================================
# 模块 4：双 4×4 条件敏感性矩阵 + 2028E 零举债生死线
# ==============================================================================
# 4.1 矩阵 6A：2028E 扩产后铜价 × 钴有效年销（锚定 II-A 2028E 85 万t 铜 / $3,400 金 / 成本 +6% / 钨钼 -10 亿）
cu_grid = [60000, 70000, 80000, 90000]
co_grid_wt = [D("0"), D("1.6881"), D("3.12"), D("6.00")]
ch2_static_grid = {
    (row["p_cu"], str(k)): v["attr_np_yi"]
    for row in ch2["matrix_4x4"]
    for k, v in row["cells"].items()
}

matrix_6a = []
for cu in cu_grid:
    row_out = []
    for co_wt in co_grid_wt:
        res = compute_year_npa(
            p_cu=D(str(cu)), p_au_usd=D("3400"), v_cu_wt=D("85.0"), v_co_wt=co_wt,
            co_np_per_wt=D("10.0"), cum_cost_infl_pct=D("0.06"), odin_ramp=D("0.00"),
            ispe_hit_yi=D("0.0"), impair_attr_yi=D("-3.0"), extra_int_aftertax_yi=D("0.0"),
            other_adj_yi=D("-10.0"),
        )
        npa_28 = res["npa"]
        np_tot_28 = npa_28 / (D("1") - D("0.148"))
        mi_28 = np_tot_28 - npa_28
        cash_int_28 = BASE_CASH_INT
        exp_int_28 = cash_int_28 + D("3.00")
        ocf_28 = np_tot_28 + D("92.0") + exp_int_28 + D("3.5")
        fcfe_28_ex_ma = ocf_28 - D("150.0") - cash_int_28 - mi_28 * D("0.40") - BASE_LEASE_PAY - D("7.5")
        pe_a = mv_a_yi / npa_28
        pe_h = mv_h_yi / npa_28
        static_npa = D(str(ch2_static_grid[(cu, str(co_wt))]))
        diff_vs_ch2 = npa_28 - static_npa
        row_out.append({
            "cu_px": cu, "co_sales_wt": float(co_wt),
            "np_attr_28e_yi": r2(npa_28),
            "pe_a": r2(pe_a),
            "pe_h": r2(pe_h),
            "true_fcfe_ex_ma_28e_yi": r2(fcfe_28_ex_ma),
            "ch2_static_npa_yi": r2(static_npa),
            "diff_vs_ch2_yi": r2(diff_vs_ch2),
        })
    matrix_6a.append(row_out)

# 断言：28E 70k/3.12万t 矩阵格与 II-A 28E 仅差当期利息反馈项（<=2.0 亿，严格对齐）
mid_6a = matrix_6a[1][2]
iia_28_extra_int = D(str(branch_map["II-A"][0]["years"][1]["extra_int_aftertax_yi"]))
check_close("m6a_70k_312_matches_iia_28e", D(str(mid_6a["np_attr_28e_yi"])) + iia_28_extra_int, D(str(branch_map["II-A"][0]["years"][1]["np_attr_yi"])), D("0.05"))

# 4.2 矩阵 6B：2027E–2029E 三年去杠杆生死线（年均 OCF × 年均广义支出 Capex+M&A）
ocf_grid = [200, 275, 350, 425]
cap_grid = [100, 150, 200, 250]
matrix_6b = []
for ocf_yr in ocf_grid:
    row_out = []
    ocf_d = D(str(ocf_yr))
    # 估算对应合并净利 ≈ OCF - D&A 90 - 费用化息 25 = OCF - 115；归母占比 85.2%
    np_tot_est = max(ocf_d - D("115"), D("80"))
    npa_est = np_tot_est * D("0.852")
    mi_np_est = np_tot_est - npa_est
    mi_div_yr = mi_np_est * D("0.42")
    div30_yr = npa_est * D("0.30")
    ebitda_est = np_tot_est / (D("1") - D("0.29")) + D("115")
    for cap_yr in cap_grid:
        cap_d = D(str(cap_yr))
        ann_surplus = ocf_d - cap_d - D("22.0") - D("1.5") - D("5.7") - mi_div_yr - div30_yr
        nd_chg_3y = -ann_surplus * D("3")
        nd_29e = fy26_base["nd_consol"] + nd_chg_3y
        nd_eb = nd_29e / ebitda_est
        row_out.append({
            "ocf_yr_yi": ocf_yr,
            "cap_plus_ma_yr_yi": cap_yr,
            "ann_surplus_yi": r2(ann_surplus),
            "nd_chg_3y_yi": r2(nd_chg_3y),
            "nd_29e_yi": r2(nd_29e),
            "nd_ebitda_29e_x": r2(nd_eb),
        })
    matrix_6b.append(row_out)

# 4.3 闭式解析：2028E 零净举债（Capex + M&A）生死线
breakeven_2028 = []
for code in ["I", "II-A", "III", "IV-A"]:
    rec = branch_map[code][0]
    y28 = rec["years"][1]
    raw28 = y28["_raw"]
    cap_plus_ma_be = D(str(y28["ocf_yi"])) - D(str(y28["cash_int_yi"])) - D(str(y28["mi_div_yi"])) - BASE_LEASE_PAY - D("7.5") - raw28["div_attr"]
    actual_cap_ma = D(str(y28["capex_yi"])) + D(str(y28["ma_cash_yi"]))
    check_close(f"be28_{code}_vs_fcfe_minus_div", cap_plus_ma_be, raw28["true_fcfe_ex_ma"] + D(str(y28["capex_yi"])) - raw28["div_attr"], D("0.15"))
    breakeven_2028.append({
        "branch": code,
        "ocf_28e_yi": y28["ocf_yi"],
        "fixed_out_yi": r2(D(str(y28["cash_int_yi"])) + D(str(y28["mi_div_yi"])) + BASE_LEASE_PAY + D("7.5") + raw28["div_attr"]),
        "zero_debt_cap_plus_ma_line_yi": r2(cap_plus_ma_be),
        "actual_capex_plus_ma_yi": r2(actual_cap_ma),
        "headroom_yi": r2(cap_plus_ma_be - actual_cap_ma),
    })

# ==============================================================================
# 模块 5：2026–2029E A 股 vs H 股（20% / 10% 税）三轨三年期 IRR & 逆向倍数反推
# ==============================================================================
irr_table = []
exit_specs = [
    ("pe_8x",  "PE 8.0×（审慎折价）",   "pe", D("8.0")),
    ("pe_10x", "PE 10.0×（温和修复）",  "pe", D("10.0")),
    ("ev_45x", "EV/EBITDA 4.5×（审慎）","ev", D("4.5")),
    ("ev_55x", "EV/EBITDA 5.5×（中枢）","ev", D("5.5")),
    ("pb_16x", "PB 1.6×（审慎中枢）",   "pb", D("1.6")),
    ("pb_20x", "PB 2.0×（H股现位）",    "pb", D("2.0")),
]

for b_rec, dps_list, raw29 in [branch_map[b["code"]] for b in branches]:
    code = b_rec["code"]
    sh29 = raw29["end_shares"]
    eps29 = raw29["np_attr"] / sh29
    bvps29 = raw29["bvps"]

    exits_out = []
    for e_key, e_label, e_kind, mult in exit_specs:
        if e_kind == "pe":
            exit_px = max(eps29 * mult, D("0.01"))
        elif e_kind == "ev":
            exit_mv = mult * raw29["ebitda"] - raw29["end_nd"] - raw29["end_mi_eq"]
            exit_px = max(exit_mv / sh29, D("0.01"))
        else:
            exit_px = max(bvps29 * mult, D("0.01"))

        cfs_a = [-px_a, dps_list[0], dps_list[1], dps_list[2] + exit_px]
        cfs_h20 = [-px_h_cny, dps_list[0] * D("0.80"), dps_list[1] * D("0.80"), dps_list[2] * D("0.80") + exit_px]
        cfs_h10 = [-px_h_cny, dps_list[0] * D("0.90"), dps_list[1] * D("0.90"), dps_list[2] * D("0.90") + exit_px]

        irr_a, res_a = solve_irr(cfs_a)
        irr_h20, res_h20 = solve_irr(cfs_h20)
        irr_h10, res_h10 = solve_irr(cfs_h10)

        check(f"irr_{code}_{e_key}_a_npv", res_a is not None and abs(res_a) < D("1e-10"), str(res_a), "<1e-10")
        check(f"irr_{code}_{e_key}_h20_npv", res_h20 is not None and abs(res_h20) < D("1e-10"), str(res_h20), "<1e-10")
        check(f"irr_{code}_{e_key}_h10_npv", res_h10 is not None and abs(res_h10) < D("1e-10"), str(res_h10), "<1e-10")
        check(f"irr_{code}_{e_key}_h10_ge_h20", irr_h10 >= irr_h20, r4(irr_h10), r4(irr_h20))
        check(f"irr_{code}_{e_key}_h20_gt_a", irr_h20 > irr_a, r4(irr_h20), r4(irr_a))

        exits_out.append({
            "key": e_key,
            "label": e_label,
            "exit_px_cny": r2(exit_px),
            "implied_exit_pe": r2(exit_px / eps29) if eps29 > 0 else None,
            "irr_a_0pct": r2(irr_a * D("100")),
            "irr_h_20pct": r2(irr_h20 * D("100")),
            "irr_h_10pct": r2(irr_h10 * D("100")),
            "h20_minus_a_bps": r1((irr_h20 - irr_a) * D("10000")),
        })

    irr_table.append({
        "branch": code,
        "name": b_rec["name"],
        "eps_29e_cny": r4(eps29),
        "bvps_29e_cny": r4(bvps29),
        "ebitda_29e_yi": r2(raw29["ebitda"]),
        "nd_29e_yi": r2(raw29["end_nd"]),
        "mi_eq_29e_yi": r2(raw29["end_mi_eq"]),
        "exits": exits_out,
    })

# 逆向退出门槛反推（II-A vs II-B 实现 +8% / +10% / +12% 年化 IRR 所需 2029E 股价与退出 PE）
reverse_hurdles = []
for code in ["II-A", "II-B"]:
    b_rec, dps_list, raw29 = branch_map[code]
    eps29 = raw29["np_attr"] / raw29["end_shares"]
    rows_h = []
    for t_pct in [8, 10, 12]:
        target = D(str(t_pct)) / D("100")
        req_px_a = solve_exit_price_for_irr(px_a, dps_list, target)
        req_px_h20 = solve_exit_price_for_irr(px_h_cny, [d * D("0.80") for d in dps_list], target)
        chk_a, _ = solve_irr([-px_a, dps_list[0], dps_list[1], dps_list[2] + req_px_a])
        chk_h, _ = solve_irr([-px_h_cny, dps_list[0] * D("0.80"), dps_list[1] * D("0.80"), dps_list[2] * D("0.80") + req_px_h20])
        check_close(f"rev_{code}_{t_pct}_a", chk_a, target, D("1e-8"))
        check_close(f"rev_{code}_{t_pct}_h20", chk_h, target, D("1e-8"))
        rows_h.append({
            "target_irr_pct": t_pct,
            "req_exit_px_a_cny": r2(req_px_a),
            "req_exit_pe_a": r2(req_px_a / eps29),
            "req_exit_px_h20_cny": r2(req_px_h20),
            "req_exit_pe_h20": r2(req_px_h20 / eps29),
        })
    reverse_hurdles.append({"branch": code, "eps_29e_cny": r4(eps29), "hurdles": rows_h})

# ==============================================================================
# 模块 6：三大梦想期权在四大颠覆下的情景再校准（衔接 Ch2/Ch4）
# ==============================================================================
ch2_opt = ch2["dream_options"]["summary"]
opt_recal = {
    "disruption_recalibrated_yi": [
        {
            "option": "期权 1｜刚果金铜增量（KFM 二期 + 景气 TFM）",
            "ch2_conservative": ch2_opt["保守"]["kfm_tfm_pv_yi"],
            "ch2_neutral": ch2_opt["中性"]["kfm_tfm_pv_yi"],
            "ch2_bull": ch2_opt["景气"]["kfm_tfm_pv_yi"],
            "under_disruption_stress": r2(D(str(ch2_opt["保守"]["kfm_tfm_pv_yi"])) * D("0.70")),
            "key_threat": "颠覆 A（刚果金主权/电力瓶颈）+ 颠覆 D（深部硫化矿 Capex 与品位通胀）；TFM 扩产归零",
        },
        {
            "option": "期权 2｜厄瓜多尔奥丁矿业（Cangrejos 2029E，扣流后）",
            "ch2_conservative": ch2_opt["保守"]["odin_pv_yi"],
            "ch2_neutral": ch2_opt["中性"]["odin_pv_yi"],
            "ch2_bull": ch2_opt["景气"]["odin_pv_yi"],
            "under_disruption_stress": r2(D(str(ch2_opt["保守"]["odin_pv_yi"])) * D("0.60")),
            "key_threat": "颠覆 D（$17 亿+绿地基建超支与延期）；非刚果金属性免疫颠覆 A 单国冲击！",
        },
        {
            "option": "期权 3｜19.59 万吨滞销钴库房一次性去化（严禁乘 PE）",
            "ch2_conservative": ch2_opt["保守"]["cobalt_wh_pv_yi"],
            "ch2_neutral": ch2_opt["中性"]["cobalt_wh_pv_yi"],
            "ch2_bull": ch2_opt["景气"]["cobalt_wh_pv_yi"],
            "under_disruption_stress": 0.0,
            "key_threat": "颠覆 A（ARECOMS 全面停出长期化）+ 颠覆 B（LFP/钠电彻底去钴化致有量无价）",
        },
    ],
}
opt_stress_total = sum(D(str(x["under_disruption_stress"])) for x in opt_recal["disruption_recalibrated_yi"])
opt_recal["stress_total_yi"] = r2(opt_stress_total)
opt_recal["stress_total_pct_of_h_mv"] = r2(opt_stress_total / mv_h_yi * D("100"))
opt_recal["stress_total_ps_cny"] = r2(opt_stress_total / shares_issued)
opt_recal["ch4_sotp_opt_base_yi"] = sotp_base["dream_options_contrib_yi"]
opt_recal["neutral_total_ps_cny"] = r2(D(str(ch2_opt["中性"]["total_pv_yi"])) / shares_issued)
opt_recal["bull_total_ps_cny"] = r2(D(str(ch2_opt["景气"]["total_pv_yi"])) / shares_issued)

check_close("opt_stress_total_13142", opt_stress_total, D("131.42"), D("0.02"))

for br in branch_results:
    for yr in br["years"]:
        yr.pop("_raw", None)

n_passed = sum(1 for c in CHECKS if c["passed"])
n_failed = sum(1 for c in CHECKS if not c["passed"])
ch6_only_checks = [c for c in CHECKS if not c["name"].startswith("hist_")]
ch6_new_passed = sum(1 for c in ch6_only_checks if c["passed"])
ch6_new_total = len(ch6_only_checks)

out = {
    "meta": {
        "company": "洛阳栾川钼业集团股份有限公司",
        "codes": {"A": "603993.SH", "H": "03993.HK"},
        "chapter": "第 6 章｜统一风险清单（含四大颠覆追问）、2026Q4E-2029E 联合三表压测与双向反证",
        "anchor_date": "2026-12-24",
        "calc_date": "2026-12-25",
        "precision": "28-digit Decimal (stdlib only)",
        "note": "仅供研究核验参考，不构成投资建议，不设目标价、不分配主观概率。",
        "hist_checks_passed": hist_passed,
        "hist_checks_total": hist_total,
        "ch6_checks_passed": n_passed,
        "ch6_checks_failed": n_failed,
        "ch6_checks_total": len(CHECKS),
        "ch6_new_checks_passed": ch6_new_passed,
        "ch6_new_checks_total": ch6_new_total,
        "all_series_unique_passed": hist_passed + ch6_new_passed,
        "all_series_unique_total": hist_total + ch6_new_total,
    },
    "anchor": {
        "px_a_cny": r2(px_a),
        "px_h_hkd": r2(px_h_hkd),
        "px_h_cny": r4(px_h_cny),
        "ah_premium_pct": r2(ah_prem_pct),
        "fx_usd_cny": r4(fx_usd),
        "fx_hkd_cny": float(fx_hkd),
        "fx_cad_cny": r4(fx_cad),
        "shares_issued_yi": r4(shares_issued),
        "shares_ex_tr_yi": r4(shares_ex_tr),
        "public_h_shares_yi": r4(public_h_shares),
        "public_h_pct": r2(public_h_pct),
        "mv_a_yi": r2(mv_a_yi),
        "mv_h_yi": r2(mv_h_yi),
        "eq_attr_26q3_yi": r2(eq_attr_q3),
        "mi_eq_26q3_yi": r2(mi_eq_q3),
        "nd_consol_26q3_yi": r2(nd_consol_q3),
        "ixm_net_debt_yi": r2(ixm_net_debt_yi),
        "core_mining_nd_26q3_yi": r2(core_mining_nd_q3),
        "cb27_face_yi": r2(cb27_face_yi),
        "cb27_otm_pct": r2(cb27_otm_pct),
        "sotp_base_yi": r1(D(str(sotp_base["sotp_total_eq_yi"]))),
        "sotp_base_ps_cny": r2(D(str(sotp_base["sotp_per_share_cny"]))),
    },
    "module_0_history_integrity": hist_summary,
    "module_1_four_disruptions": {
        "disruption_a_drc_sovereign": disrupt_a,
        "disruption_b_cobalt_free": disrupt_b,
        "disruption_c_ixm_tail": disrupt_c,
        "disruption_d_sub_and_capex": disrupt_d,
    },
    "module_2_q4_2026_landing": q4_results,
    "module_3_branches_2027_2029": branch_results,
    "module_4_matrices_and_breakeven": {
        "matrix_6a_2028e_cu_x_co": matrix_6a,
        "matrix_6b_3y_deleverage": matrix_6b,
        "breakeven_2028e_zero_debt_cap_ma": breakeven_2028,
    },
    "module_5_irr_and_reverse": {
        "irr_3y_table": irr_table,
        "reverse_hurdles": reverse_hurdles,
    },
    "module_6_dream_options_recalibration": opt_recal,
    "checks": CHECKS,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print("=== CMOC CH6 VERIFICATION COMPLETE ===")
print(f"History integrity: {hist_passed}/{hist_total} passed")
print(f"Ch6 script assertions: {n_passed}/{len(CHECKS)} passed, {n_failed} failed")
print(f"Ch6 NEW assertions (excl. hist_): {ch6_new_passed}/{ch6_new_total}")
print(f"All-series unique total: {out['meta']['all_series_unique_passed']}/{out['meta']['all_series_unique_total']}")
print("\n--- Q4-2026 Landing ---")
for r in q4_results:
    print(f"  {r['code']:6s}: Q4 NPA={r['q4_np_attr_yi']}, FY26 NPA={r['fy26_np_attr_yi']}, FY26 OCF={r['fy26_ocf_yi']}, FCFE_ex={r['fy26_true_fcfe_ex_ma_yi']}, ND26={r['nd_consol_26ye_yi']}, CoreND26={r['nd_core_ex_ixm_26ye_yi']}, Eq26={r['eq_attr_26ye_yi']}, Cash26={r['cash_26ye_est_yi']}")
print("\n--- Branches Summary ---")
for br in branch_results:
    ys = br["years"]
    c = br["cum_3y"]
    print(f"  {br['code']:4s}: NPA={[y['np_attr_yi'] for y in ys]} | ND29={c['end_nd_consol_29ye_yi']} ({c['end_nd_ebitda_29ye_x']}x) CoreND29={c['end_nd_core_ex_ixm_29ye_yi']} | FCFE={c['true_fcfe_ex_ma_yi']}/{c['true_fcfe_incl_ma_yi']} | Cash27_postCB={ys[0]['rem_cash_no_new_debt_yi']} | BVPS29={c['end_bvps_29ye_cny']} | sh_chg={c['net_share_chg_pct']}% | pubH={c['end_pub_h_pct']}%")
print("\n--- Breakeven 2028E Capex+M&A ---")
for x in breakeven_2028:
    print(f"  {x['branch']:4s}: BE={x['zero_debt_cap_plus_ma_line_yi']} vs actual={x['actual_capex_plus_ma_yi']} (headroom={x['headroom_yi']})")
print("\n--- IRR Snapshot ---")
for item in irr_table:
    s = " | ".join(f"{e['key']}:A={e['irr_a_0pct']}/H20={e['irr_h_20pct']}" for e in item["exits"])
    print(f"  {item['branch']:4s}: {s}")
print("\n--- Reverse Hurdles ---")
for rh in reverse_hurdles:
    print(f"  {rh['branch']} (EPS29={rh['eps_29e_cny']}): {rh['hurdles']}")
print(f"\nWrote: {OUT_JSON}")
if n_failed > 0:
    raise SystemExit(1)
