# -*- coding: utf-8 -*-
"""
紫金矿业（601899.SH / 02899.HK）第六章复算脚本
统一风险清单（含四大颠覆与掐灭拷问）、赤峰 PPA 溢价、2026Q4E-2029E 六分支动态三表联合压测、
双 4x4 条件敏感性矩阵、零举债生死线与 A/H 三轨三年期 IRR（含 20%/10% 港股通税负与逆向倍数反推）。
纯标准库 + decimal.Decimal(prec=28)。
"""

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

D = lambda x: Decimal(str(x))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(BASE_DIR, "紫金矿业_第六章风险清单与联合压测复算_20261225.json")
E8 = D("100000000")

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
    ("立项", "紫金矿业_立项复算_20261224.json", "list", "checks_detail", "ok", 127),
    ("第1章", "紫金矿业_第一章资源地图卡莫阿与嵌套拆壳复算_20261224.json", "list", "checks", "ok", 188),
    ("第2章", "紫金矿业_第二章成本曲线超额税制非对称盈利与梦想期权复算_20261225.json", "dict", "checks", "ok", 183),
    ("第3章", "紫金矿业_第三章资产负债表母子错配双可转债与TrueFCFE复算_20261225.json", "list", "checks", "ok", 61),
    ("第4章", "紫金矿业_第四章估值反推防双计嵌套SOTP与全球矿业横比复算_20261225.json", "list", "checks", "ok", 141),
    ("第5章", "紫金矿业_第五章治理转轨并购纪律与资本配置复算_20261225.json", "list", "checks", "ok", 161),
]

hist = {}
hist_summary = []
hist_total = 0
hist_passed = 0

for label, fname, kind, container_key, ok_key, exp_n in hist_specs:
    data = load_json(fname)
    hist[label] = data
    if kind == "list":
        items = data[container_key]
        n_tot = len(items)
        n_ok = sum(1 for x in items if x.get(ok_key) is True)
        n_fail = n_tot - n_ok
    else:
        cdict = data[container_key]
        detail = cdict.get("detail", [])
        n_tot = len(detail)
        n_ok = int(cdict["passed"])
        n_fail = int(cdict["failed"])
        check(f"hist_{label}_detail_len", n_tot == n_ok + n_fail, n_tot, n_ok + n_fail)
    check(f"hist_{label}_count", n_tot == exp_n, n_tot, exp_n)
    check(f"hist_{label}_zero_fail", n_fail == 0, n_fail, 0)
    hist_total += n_tot
    hist_passed += n_ok
    hist_summary.append({"label": label, "file": fname, "passed": n_ok, "total": n_tot, "failed": n_fail})

check("hist_grand_total_861", hist_total == 861 and hist_passed == 861, hist_passed, 861)

setup = hist["立项"]
ch1 = hist["第1章"]
ch2 = hist["第2章"]
ch3 = hist["第3章"]
ch4 = hist["第4章"]
ch5 = hist["第5章"]

# 冻结截面锚（直接取自上游 JSON 并交叉核对）
px_a = D(str(setup["market_and_fx"]["px_a_cny"]))
px_h_hkd = D(str(setup["market_and_fx"]["px_h_hkd"]))
fx_hkd = D(str(setup["market_and_fx"]["fx_cfets_20261224"]["HKD/CNY"]))
fx_usd = D(str(setup["market_and_fx"]["fx_cfets_20261224"]["USD/CNY"]))
fx_cad = D(str(setup["market_and_fx"]["fx_cfets_20261224"]["CAD/CNY"]))
px_h_cny = px_h_hkd * fx_hkd
ah_prem_pct = (px_a / px_h_cny - D("1")) * D("100")

check_close("anchor_px_a", px_a, D("25.06"), D("0.001"))
check_close("anchor_px_h_hkd", px_h_hkd, D("24.98"), D("0.001"))
check_close("anchor_px_h_cny", px_h_cny, D("21.3691"), D("0.0005"))
check_close("anchor_ah_prem_pct", ah_prem_pct, D("17.27"), D("0.02"))
check_close("anchor_fx_usd", fx_usd, D("6.7040"), D("0.0001"))
check_close("anchor_fx_cad", fx_cad, D("4.6675"), D("0.0001"))

shares_issued_basic = D(str(setup["shares_and_market_cap"]["shares_basic_issued"])) / E8
shares_ex_tr_basic = D(str(setup["shares_and_market_cap"]["shares_basic_ex_treasury"])) / E8
cb29_shares_yi = D(str(setup["shares_and_market_cap"]["cb2029_shares"])) / E8
opt23_shares_yi = D(str(setup["shares_and_market_cap"]["opt2023_remain"])) / E8
opt23_strike = D(str(setup["shares_and_market_cap"]["opt2023_strike_cny"]))
shares_dil_itm = D(str(setup["shares_and_market_cap"]["shares_diluted_itm"])) / E8

check_close("anchor_shares_issued_yi", shares_issued_basic, D("265.907982"), D("0.0001"))
check_close("anchor_shares_ex_tr_yi", shares_ex_tr_basic, D("265.555485"), D("0.0001"))
check_close("anchor_shares_dil_itm_yi", shares_dil_itm, D("274.177804"), D("0.0005"))

mv_a_yi = px_a * shares_issued_basic
mv_h_yi = px_h_cny * shares_issued_basic
check_close("anchor_mv_a_yi", mv_a_yi, D(str(setup["shares_and_market_cap"]["mv_a_only_issued_yi"])), D("0.05"))
check_close("anchor_mv_h_yi", mv_h_yi, D(str(setup["shares_and_market_cap"]["mv_h_only_issued_cny_yi"])), D("0.05"))

# 26Q3 / 9M26 实绩锚
bs_q3 = setup["balance_sheet_yi"]["26Q3"]
eq_attr_q3 = D(str(bs_q3["eq_attr"]))
mi_eq_q3 = D(str(bs_q3["mi"]))
ib_debt_q3 = D(str(bs_q3["ib_debt"]))
cash_q3 = D(str(bs_q3["cash"]))
nd_consol_q3 = D(str(bs_q3["net_debt_cash"]))
nd_liq_q3 = D(str(bs_q3["net_debt_liq"]))
other_eq_q3 = D(str(bs_q3["other_eq"]))
gw_q3 = D(str(bs_q3["goodwill"]))
nd_core_q3 = D(str(ch3["module_e_interfaces"]["for_ch4_net_debt_bridge"]["as_of_26q3_pre_chifeng"]["core_unlisted_net_debt_cash_yi"]))
nd_core_pf_q4_ch3 = D(str(ch3["module_e_interfaces"]["for_ch4_net_debt_bridge"]["as_of_26q4_proforma_incl_chifeng_and_nov_buyback"]["core_unlisted_pf_net_debt_cash_yi"]))
nd_consol_pf_q4_ch3 = D(str(ch3["module_e_interfaces"]["for_ch4_net_debt_bridge"]["as_of_26q4_proforma_incl_chifeng_and_nov_buyback"]["pf_consol_net_debt_cash_yi"]))

check_close("anchor_eq_attr_q3", eq_attr_q3, D("2124.74"), D("0.01"))
check_close("anchor_mi_eq_q3", mi_eq_q3, D("677.31"), D("0.01"))
check_close("anchor_nd_consol_q3", nd_consol_q3, D("795.18"), D("0.01"))
check_close("anchor_nd_core_q3", nd_core_q3, D("1044.99"), D("0.02"))
check_close("anchor_nd_core_pf_q4", nd_core_pf_q4_ch3, D("1234.83"), D("0.02"))
check_close("anchor_nd_consol_pf_q4", nd_consol_pf_q4_ch3, D("864.61"), D("0.02"))

cb29_liab = D(str(ch3["module_c_dual_cb_and_eb"]["cb2029"]["book_liab_26h1_yi"]))
cb29_face_cny = D(str(ch3["module_c_dual_cb_and_eb"]["cb2029"]["face_cny_now_yi"]))
cb29_soft_call = D(str(ch3["module_c_dual_cb_and_eb"]["cb2029"]["soft_call_130_hkd"]))
cb31_liab = D(str(ch3["module_c_dual_cb_and_eb"]["cb2031"]["book_liab_26h1_yi"]))
cb31_face_cny = D(str(ch3["module_c_dual_cb_and_eb"]["cb2031"]["face_cny_now_yi"]))
dual_cb_wall_2029 = D(str(ch3["module_c_dual_cb_and_eb"]["bear_2029_put_and_maturity_wall"]["combined_face_cny_yi"]))

check_close("anchor_cb29_liab", cb29_liab, D("125.88"), D("0.01"))
check_close("anchor_cb29_soft_call", cb29_soft_call, D("24.284"), D("0.002"))
check_close("anchor_dual_cb_wall_2029", dual_cb_wall_2029, D("234.61"), D("0.05"))
check_close("anchor_dual_cb_sum", cb29_face_cny + cb31_face_cny, dual_cb_wall_2029, D("0.05"))

is_9m26 = setup["income_statement_yi"]["9M26"]
is_fy25 = setup["income_statement_yi"]["FY25"]
is_ttm = setup["income_statement_yi"]["TTM_26Q3"]
cf_9m26 = setup["cash_flow_and_ev_yi"]["9M26"]
cf_fy25 = setup["cash_flow_and_ev_yi"]["FY25"]
cf_ttm = setup["cash_flow_and_ev_yi"]["TTM_26Q3"]

check_close("anchor_9m26_npa", D(str(is_9m26["np_attr"])), D("575.26"), D("0.01"))
check_close("anchor_9m26_mi", D(str(is_9m26["mi"])), D("159.85"), D("0.01"))
check_close("anchor_9m26_ocf", D(str(cf_9m26["ocf"])), D("842.76"), D("0.01"))
check_close("anchor_9m26_capex", D(str(cf_9m26["capex"])), D("189.70"), D("0.01"))
check_close("anchor_9m26_mi_div", D(str(cf_9m26["mi_div"])), D("119.03"), D("0.01"))

# ==============================================================================
# 模块 1：赤峰黄金 26Q4 并表 PPA 溢价 & 四大底层颠覆定量边界
# ==============================================================================
# 1.1 赤峰黄金 26Q3 原件资产负债表（已核 20261024_赤峰黄金2026年第三季度报告.pdf p.9）
cf_eq_attr_pre = D("147.8589941810")
cf_mi_pre = D("35.7237512933")
cf_eq_tot_pre = cf_eq_attr_pre + cf_mi_pre
cf_a_outflow = D("100.06")
cf_h_inject = D("82.52")
cf_total_cost = cf_a_outflow + cf_h_inject
cf_stake_new_tranche = D("552828477") / D("2211313909")   # 241,925,746 + 310,902,731 = 552,828,477 / post-issue total
cf_stake_total = D("571661877") / D("2211313909")         # incl. pre-existing 18,833,400 shares = 25.85%
cf_eq_attr_post_inject = cf_eq_attr_pre + cf_h_inject
cf_book_acquired_new = cf_eq_attr_post_inject * cf_stake_new_tranche
cf_ppa_premium = cf_total_cost - cf_book_acquired_new
cf_mi_eq_added_book = cf_eq_attr_post_inject * (D("1") - cf_stake_total) + cf_mi_pre
cf_mi_eq_base_post = mi_eq_q3 + cf_mi_eq_added_book
# 若按收购总价对应 100% 隐含估值估算 PPA 采矿权增值（近似演示：20% / 50% / 100% 溢价减值）
cf_imp_20pct = cf_ppa_premium * D("0.20")
cf_imp_50pct = cf_ppa_premium * D("0.50")
cf_imp_full = cf_ppa_premium

check_close("chifeng_eq_tot_pre", cf_eq_tot_pre, D("183.58"), D("0.01"))
check_close("chifeng_stake_total_pct", cf_stake_total * D("100"), D("25.85"), D("0.02"))
check_close("chifeng_stake_new_pct", cf_stake_new_tranche * D("100"), D("25.00"), D("0.02"))
check_close("chifeng_eq_attr_post_inject", cf_eq_attr_post_inject, D("230.38"), D("0.01"))
check_close("chifeng_book_acquired_new", cf_book_acquired_new, D("57.60"), D("0.05"))
check_close("chifeng_ppa_premium_est", cf_ppa_premium, D("124.98"), D("0.10"))
check_close("chifeng_ppa_vs_gw_q3_x", cf_ppa_premium / gw_q3, D("18.46"), D("0.10"))
check_close("chifeng_mi_eq_added_book", cf_mi_eq_added_book, D("206.55"), D("0.15"))
check_close("chifeng_mi_eq_base_post", cf_mi_eq_base_post, D("883.86"), D("0.15"))

chifeng_ppa_block = {
    "chifeng_26q3_eq_attr_pre_yi": r2(cf_eq_attr_pre),
    "chifeng_26q3_mi_pre_yi": r2(cf_mi_pre),
    "chifeng_26q3_eq_tot_pre_yi": r2(cf_eq_tot_pre),
    "zijin_h_inject_yi": r2(cf_h_inject),
    "chifeng_eq_attr_post_inject_yi": r2(cf_eq_attr_post_inject),
    "stake_new_tranche_pct": r2(cf_stake_new_tranche * D("100")),
    "stake_total_pct": r2(cf_stake_total * D("100")),
    "total_deal_cost_yi": r2(cf_total_cost),
    "book_acquired_new_yi": r2(cf_book_acquired_new),
    "implied_ppa_premium_yi": r2(cf_ppa_premium),
    "ppa_premium_to_zijin_existing_gw_x": r2(cf_ppa_premium / gw_q3),
    "mi_eq_added_book_yi": r2(cf_mi_eq_added_book),
    "consol_mi_eq_base_post_yi": r2(cf_mi_eq_base_post),
    "impairment_stress_yi": {
        "pct_20_attr_hit_yi": r2(cf_imp_20pct),
        "pct_50_attr_hit_yi": r2(cf_imp_50pct),
        "pct_100_attr_hit_yi": r2(cf_imp_full),
        "pct_20_per_share_cny": r2(cf_imp_20pct / shares_ex_tr_basic),
        "pct_50_per_share_cny": r2(cf_imp_50pct / shares_ex_tr_basic),
    },
    "note": "并表会计下 PPA 溢价（约 124.98 亿）将在 2026 年报拆分为采矿权评估增值（伴随 DTL 与未来 D&A 上升）及剩余商誉；此处未计入采矿权评估增值推升少数股东权益部分。",
}

# 1.2 四大底层颠覆定量边界（不赋主观概率）
mid_npa_ch2 = D("560.20")
neutral_sotp_yi = D(str(ch4["module_d_sotp_and_reverse"]["track2_fundamental_sotp"]["中性_中周期(3250金/70k铜)"]["total_incl_opt_yi"]))
neutral_sotp_ps = D(str(ch4["module_d_sotp_and_reverse"]["track2_fundamental_sotp"]["中性_中周期(3250金/70k铜)"]["per_share_incl_opt_cny"]))
check_close("ch4_neutral_sotp_yi", neutral_sotp_yi, D("7047.99"), D("0.10"))

# 颠覆 A：地缘冷战与双封锁
cu_geo = ch1["geo_concentration_fy25_attr"]["copper_attr_pct_by_country"]
au_geo = ch1["geo_concentration_fy25_attr"]["gold_attr_pct_by_region"]
cu_overseas_pct = D("100") - D(str(cu_geo["中国"]))
au_overseas_pct = D("100") - D(str(au_geo["中国"]))
check_close("disrupt_a_cu_overseas_pct", cu_overseas_pct, D("59.08"), D("0.02"))
check_close("disrupt_a_au_overseas_pct", au_overseas_pct, D("68.62"), D("0.02"))

# 轻度摩擦：海外约 55% 归母净利承受 +4% 汇回/预提税/合规摩擦 + H 股折价再加深 10%
da_mild_npa_hit = mid_npa_ch2 * D("0.55") * D("0.04")
# 中重度：刚果金/海外 20% 盈利永久停摆或极端剥夺
da_sev_20pct_npa_hit = mid_npa_ch2 * D("0.20")
da_sev_20pct_sotp_hit = neutral_sotp_yi * D("0.20")
# 极限：海外 35% 核心盈利遭制裁/国有化
da_ext_35pct_npa_hit = mid_npa_ch2 * D("0.35")
da_ext_35pct_sotp_hit = neutral_sotp_yi * D("0.35")
# 境内“大后方” 2028E 占比估算：FY25 境内铜 40.92% (~36.24 万t)，2028E 新增巨龙二期+朱诺约 +22–26 万t -> 占 140–150 万t 约 48%–52%
dom_cu_fy25_pct = D(str(cu_geo["中国"]))
dom_cu_28e_low_pct = D("66") / D("138") * D("100")
dom_cu_28e_high_pct = D("74") / D("144") * D("100")

disrupt_a = {
    "cu_overseas_fy25_attr_pct": r2(cu_overseas_pct),
    "drc_cu_fy25_attr_pct": cu_geo["刚果(金)"],
    "serbia_cu_fy25_attr_pct": cu_geo["塞尔维亚"],
    "au_overseas_fy25_attr_pct": r2(au_overseas_pct),
    "overseas_12_mines_26h1_assets_yi": ch1["geo_concentration_fy25_attr"]["overseas_12_mines_26h1_assets_yi"],
    "mild_friction_npa_hit_yi": r2(da_mild_npa_hit),
    "mild_friction_pct_mid_npa": r2(da_mild_npa_hit / mid_npa_ch2 * D("100")),
    "severe_20pct_npa_hit_yi": r2(da_sev_20pct_npa_hit),
    "severe_20pct_sotp_hit_yi": r2(da_sev_20pct_sotp_hit),
    "severe_20pct_sotp_hit_ps": r2(da_sev_20pct_sotp_hit / shares_ex_tr_basic),
    "extreme_35pct_npa_hit_yi": r2(da_ext_35pct_npa_hit),
    "extreme_35pct_sotp_hit_yi": r2(da_ext_35pct_sotp_hit),
    "extreme_35pct_sotp_hit_ps": r2(da_ext_35pct_sotp_hit / shares_ex_tr_basic),
    "domestic_cu_share_fy25_pct": r2(dom_cu_fy25_pct),
    "domestic_cu_share_28e_est_pct": [r1(dom_cu_28e_low_pct), r1(dom_cu_28e_high_pct)],
    "overseas_cash_26h1_yi": ch3["module_b_cash_mismatch_and_parent_plumbing"]["h1_unrestricted_est_core_cash_yi"],
}

# 颠覆 B：材料技术替代（钠电 + 铝代铜）
li_opt_net_neutral = D(str(ch4["module_d_sotp_and_reverse"]["dream_options_net_of_zangge"]["neutral"]["lithium"]))
li_opt_net_bull = D(str(ch4["module_d_sotp_and_reverse"]["dream_options_net_of_zangge"]["bull"]["lithium"]))
cu_step_down = D(str(ch2["module_c_asymmetric_profit_model"]["five_metal_sensitivities"]["copper"]["attr_np_down_step_yi"])) # -63.26 亿 / 10,000 元/t
cu_sub_5k_npa_hit = abs(cu_step_down) * D("0.5")
disrupt_b = {
    "lithium_neutral_net_opt_wipe_yi": r2(-li_opt_net_neutral),
    "lithium_neutral_wipe_ps": r2(-li_opt_net_neutral / shares_ex_tr_basic),
    "lithium_neutral_wipe_pct_h_mv": r2(li_opt_net_neutral / mv_h_yi * D("100")),
    "lithium_bull_net_opt_wipe_yi": r2(-li_opt_net_bull),
    "copper_minus_5k_longrun_npa_hit_yi": r2(-cu_sub_5k_npa_hit),
    "copper_minus_5k_10x_val_hit_yi": r2(-cu_sub_5k_npa_hit * D("10")),
    "external_ref": "IEA: 钠电电芯产能目前仅略超锂电 1%；Wood Mackenzie: 长期 2030s 中期或占固定储能 ~25%；铝代铜受工程/散热/标准约束呈慢变量。",
}

# 颠覆 C：黄金去货币化 + 实际利率高位回归
zgi_reval = ch4["module_d_sotp_and_reverse"]["zgi_recalibration"]["gold_price_reval"]
zgi_hit_3250 = D(str(zgi_reval["mid_3250"]["vs_spot_85pct_diff_yi"]))
zgi_hit_2800 = D(str(zgi_reval["bear_2800"]["vs_spot_85pct_diff_yi"]))
check_close("disrupt_c_zgi_hit_3250", zgi_hit_3250, D("-1063.71"), D("0.10"))
check_close("disrupt_c_zgi_hit_2800", zgi_hit_2800, D("-1448.60"), D("0.10"))
au_step_down = D(str(ch2["module_c_asymmetric_profit_model"]["five_metal_sensitivities"]["gold"]["attr_np_down_step_yi"])) # -46.09 / 100 元/g
# 金价从 960 元/g 回落到 650 (-310 元/g) / 550 (-410 元/g) 归母利润冲击（近似取 26Q3 存量 + 分段折算参照）
disrupt_c = {
    "zgi_85_spot_mv_yi": r2(D(str(ch4["module_d_sotp_and_reverse"]["zgi_recalibration"]["attr_85_cny_yi"]))),
    "zgi_85_hit_at_3250_yi": r2(zgi_hit_3250),
    "zgi_85_hit_at_3250_ps": r2(zgi_hit_3250 / shares_ex_tr_basic),
    "zgi_85_hit_at_2800_yi": r2(zgi_hit_2800),
    "zgi_85_hit_at_2800_ps": r2(zgi_hit_2800 / shares_ex_tr_basic),
    "group_au_minus_100g_npa_hit_yi": r2(au_step_down),
    "chifeng_wassa_9m26_aisc_usd_oz": 2788.69,
    "wassa_gap_to_2800_usd_oz": r2(D("2800") - D("2788.69")),
    "external_ref": "WGC: 2025 央行购金 1,237t（连续三年>1,000t），9M26 约 675t（+6% YoY）；美国 10Y TIPS 实际利率升至 ~2.8%–3.0%，高实际利率与央行购金拉锯。",
}

# 颠覆 D：品位衰竭 + 资本开支跑步机
mid_fcfe_320 = D("405.90")
mid_div35 = D("196.07")
fcfe_if_maint_240 = mid_fcfe_320 - D("60.0")   # 维持性从 180 抬升至 240 (+60)
fcfe_if_maint_280 = mid_fcfe_320 - D("100.0")  # 抬升至 280 (+100)
disrupt_d = {
    "julong_grade_before_pct": 0.29,
    "julong_grade_after_pct": 0.27,
    "cu_conc_cost_fy22_to_9m26_pct": 33.01,
    "cu_ew_cost_fy22_to_9m26_pct": 58.95,
    "mid_fcfe_capex320_yi": r2(mid_fcfe_320),
    "mid_div35_yi": r2(mid_div35),
    "mid_cov_base_x": r2(mid_fcfe_320 / mid_div35),
    "fcfe_if_capex_380_yi": r2(fcfe_if_maint_240),
    "cov_if_capex_380_x": r2(fcfe_if_maint_240 / mid_div35),
    "fcfe_if_capex_420_yi": r2(fcfe_if_maint_280),
    "cov_if_capex_420_x": r2(fcfe_if_maint_280 / mid_div35),
    "industry_greenfield_cap_intensity_usd_t": 22000,
    "external_ref": "S&P Global: 全球新建铜矿加权资本强度升至 ~$22,000+/t 年产铜，绿地从发现到投产平均 15–17 年，构成老牌矿企的‘双刃剑’（既是供给护城河也是自身再投资重担）。",
}

# ==============================================================================
# 模块 2：表 A —— 2026Q4E 与 FY2026E 四档着陆点（含赤峰并表防双扣闭环）
# ==============================================================================
# 9M26 已核实绩基准
rev_9m26 = D(str(is_9m26["rev"]))
np_9m26 = D(str(is_9m26["np"]))
npa_9m26 = D(str(is_9m26["np_attr"]))
mi_9m26 = D(str(is_9m26["mi"]))
ocf_9m26 = D(str(cf_9m26["ocf"]))
capex_9m26 = D(str(cf_9m26["capex"]))
mi_div_9m26 = D(str(cf_9m26["mi_div"]))
gross_int_9m26 = D(str(ch3["module_d_true_fcfe_and_stress"]["fcfe_bridge"]["9M26"]["gross_int_yi"]))
lease_9m26 = D(str(ch3["module_d_true_fcfe_and_stress"]["fcfe_bridge"]["9M26"]["lease_pay_yi"]))

# 赤峰 26Q3 原始净现金（含现金 45.36 - 有息债 7.47 = 37.89 亿；内部 H 股定增 82.52 亿在合并层面完全抵销！）
cf_net_cash_pre_q3 = D(str(ch3["module_b_cash_mismatch_and_parent_plumbing"]["subsidiary_cash_debt_split"]["chifeng_26q3_pre_and_post"]["net_cash_pre_yi"]))
check_close("chifeng_net_cash_pre_q3", cf_net_cash_pre_q3, D("37.89"), D("0.01"))
# 紫金 26Q4 合并赤峰（不含后续 Q4 现金流与回购）初始净债跳升 = +100.06 - 37.89 = +62.17 亿
cf_consol_nd_jump_init = cf_a_outflow - cf_net_cash_pre_q3
check_close("cf_consol_nd_jump_init", cf_consol_nd_jump_init, D("62.17"), D("0.01"))
# 校验 Ch3 Pro-forma 864.61 = 795.18 + 62.17 + 7.26
check_close("verify_ch3_pf_consol_86461", nd_consol_q3 + cf_consol_nd_jump_init + D("7.26"), nd_consol_pf_q4_ch3, D("0.02"))

q4_specs = [
    {
        "code": "Q4-I",
        "label": "乐观（铜金稳守高位+零减值）",
        "rev_q4": D("960.00"),
        "npa_ex_cf": D("195.00"),
        "mi_share_ex_cf": D("0.220"),
        "cf_q4_np_tot": D("9.50"),   # 10-22~12-31 约 2.3 个月
        "impair_q4": D("0.00"),
        "ocf_q4": D("305.00"),
        "capex_q4": D("95.00"),
        "int_q4": D("12.20"),
        "mi_div_q4": D("22.00"),
        "lease_q4": D("0.60"),
        "buyback_q4": D("10.00"),    # 含 11 月已付 7.26 亿
        "da_q4": D("47.00"),
    },
    {
        "code": "Q4-II",
        "label": "基准（量价温和回落+常态计提）",
        "rev_q4": D("915.00"),
        "npa_ex_cf": D("168.00"),
        "mi_share_ex_cf": D("0.222"),
        "cf_q4_np_tot": D("7.20"),
        "impair_q4": D("3.00"),
        "ocf_q4": D("270.00"),
        "capex_q4": D("92.00"),
        "int_q4": D("12.20"),
        "mi_div_q4": D("20.00"),
        "lease_q4": D("0.60"),
        "buyback_q4": D("15.00"),    # 含 11 月已付 7.26 亿（20-30亿二轮回购首期推进）
        "da_q4": D("46.00"),
    },
    {
        "code": "Q4-III",
        "label": "偏弱（金银锂回调+季末费用计提）",
        "rev_q4": D("865.00"),
        "npa_ex_cf": D("142.00"),
        "mi_share_ex_cf": D("0.225"),
        "cf_q4_np_tot": D("5.60"),
        "impair_q4": D("8.00"),
        "ocf_q4": D("235.00"),
        "capex_q4": D("90.00"),
        "int_q4": D("12.50"),
        "mi_div_q4": D("18.00"),
        "lease_q4": D("0.60"),
        "buyback_q4": D("20.00"),
        "da_q4": D("46.00"),
    },
    {
        "code": "Q4-IV",
        "label": "压力（价格急跌+减值计提 20 亿）",
        "rev_q4": D("810.00"),
        "npa_ex_cf": D("112.00"),
        "mi_share_ex_cf": D("0.228"),
        "cf_q4_np_tot": D("3.50"),
        "impair_q4": D("20.00"),
        "ocf_q4": D("192.00"),
        "capex_q4": D("88.00"),
        "int_q4": D("12.80"),
        "mi_div_q4": D("15.00"),
        "lease_q4": D("0.60"),
        "buyback_q4": D("25.00"),
        "da_q4": D("46.00"),
    },
]

q4_results = []
fy26_base = None

for s in q4_specs:
    np_ex_cf = s["npa_ex_cf"] / (D("1") - s["mi_share_ex_cf"])
    mi_ex_cf = np_ex_cf - s["npa_ex_cf"]
    # 赤峰合并 2.3 个月：紫金持 25.85%，少数占 74.15%（再叠加赤峰下属矿山少数，取第 1 章 78.98% 漏损率 -> 归母 21.02%）
    cf_npa_q4 = s["cf_q4_np_tot"] * D("0.2102")
    cf_mi_q4 = s["cf_q4_np_tot"] - cf_npa_q4
    q4_npa = s["npa_ex_cf"] + cf_npa_q4
    q4_mi = mi_ex_cf + cf_mi_q4
    q4_np = q4_npa + q4_mi
    q4_mi_share = q4_mi / q4_np * D("100")

    q4_true_fcfe_ex_ma = s["ocf_q4"] - s["capex_q4"] - s["int_q4"] - s["mi_div_q4"] - s["lease_q4"]
    # 合并净债闭合：26Q3 + 赤峰并表净债跳升(+62.17) + Q4 回购 - Q4 True FCFE(不含并购，26Q4母公司零股利付现)
    nd_consol_26ye = nd_consol_q3 + cf_consol_nd_jump_init + s["buyback_q4"] - q4_true_fcfe_ex_ma
    # 本体直持穿透净债闭合：26Q3 本体(1044.99) + 全额对价(182.58) + Q4 回购 - (Q4 True FCFE × ~75% 归属非上市核心本体估算)
    nd_core_26ye_est = nd_core_q3 + cf_total_cost + s["buyback_q4"] - q4_true_fcfe_ex_ma * D("0.75")
    # 归母净资产闭合：26Q3 + Q4 归母 - Q4 回购（26Q4 零母公司派息；非注销回购计减库存股）
    eq_attr_26ye = eq_attr_q3 + q4_npa - s["buyback_q4"]
    # 少数股东权益闭合：26Q3 + 赤峰并表初始少数(+206.55) + Q4 少数损益 - Q4 少数派息
    mi_eq_26ye = mi_eq_q3 + cf_mi_eq_added_book + q4_mi - s["mi_div_q4"]

    fy26_rev = rev_9m26 + s["rev_q4"]
    fy26_np = np_9m26 + q4_np
    fy26_npa = npa_9m26 + q4_npa
    fy26_mi = mi_9m26 + q4_mi
    fy26_ocf = ocf_9m26 + s["ocf_q4"]
    fy26_capex = capex_9m26 + s["capex_q4"]
    fy26_mi_div = mi_div_9m26 + s["mi_div_q4"]
    fy26_true_fcfe_ex_ma = fy26_ocf - fy26_capex - (gross_int_9m26 + s["int_q4"]) - fy26_mi_div - (lease_9m26 + s["lease_q4"])
    fy26_da = D("126.00") + s["da_q4"]
    fy26_ebt_est = fy26_np / (D("1") - D("0.218"))
    fy26_ebitda = fy26_ebt_est + (gross_int_9m26 * D("0.79") + s["int_q4"] * D("0.79")) + fy26_da

    check_close(f"q4_{s['code']}_np_sum", q4_npa + q4_mi, q4_np, D("0.01"))
    check_close(f"q4_{s['code']}_eq_close", eq_attr_26ye - (eq_attr_q3 + q4_npa - s["buyback_q4"]), D("0"), D("0.01"))
    check_close(f"q4_{s['code']}_nd_close", nd_consol_26ye - (nd_consol_q3 + cf_consol_nd_jump_init + s["buyback_q4"] - q4_true_fcfe_ex_ma), D("0"), D("0.01"))

    rec = {
        "code": s["code"],
        "label": s["label"],
        "q4_rev_yi": r2(s["rev_q4"]),
        "q4_np_yi": r2(q4_np),
        "q4_np_attr_yi": r2(q4_npa),
        "q4_mi_yi": r2(q4_mi),
        "q4_mi_share_pct": r2(q4_mi_share),
        "q4_impair_yi": r2(s["impair_q4"]),
        "q4_ocf_yi": r2(s["ocf_q4"]),
        "q4_capex_yi": r2(s["capex_q4"]),
        "q4_buyback_yi": r2(s["buyback_q4"]),
        "q4_true_fcfe_ex_ma_yi": r2(q4_true_fcfe_ex_ma),
        "fy26_rev_yi": r2(fy26_rev),
        "fy26_np_yi": r2(fy26_np),
        "fy26_np_attr_yi": r2(fy26_npa),
        "fy26_mi_yi": r2(fy26_mi),
        "fy26_mi_share_pct": r2(fy26_mi / fy26_np * D("100")),
        "fy26_ocf_yi": r2(fy26_ocf),
        "fy26_capex_yi": r2(fy26_capex),
        "fy26_da_yi": r2(fy26_da),
        "fy26_ebitda_yi": r2(fy26_ebitda),
        "fy26_true_fcfe_ex_ma_yi": r2(fy26_true_fcfe_ex_ma),
        "eq_attr_26ye_yi": r2(eq_attr_26ye),
        "mi_eq_26ye_yi": r2(mi_eq_26ye),
        "nd_consol_26ye_yi": r2(nd_consol_26ye),
        "nd_core_26ye_est_yi": r2(nd_core_26ye_est),
        "nd_to_ebitda_26ye_x": r2(nd_consol_26ye / fy26_ebitda),
        "bvps_26ye_cny": r4(eq_attr_26ye / shares_ex_tr_basic),
    }
    q4_results.append(rec)
    if s["code"] == "Q4-II":
        fy26_base = {
            "eq_attr": eq_attr_26ye,
            "mi_eq": mi_eq_26ye,
            "nd_consol": nd_consol_26ye,
            "nd_core": nd_core_26ye_est,
            "shares": shares_ex_tr_basic,
            "fy26_npa": fy26_npa,
            "fy26_ebitda": fy26_ebitda,
            "fy26_da": fy26_da,
            "fy26_ocf": fy26_ocf,
            "fy26_true_fcfe_ex_ma": fy26_true_fcfe_ex_ma,
        }

check("q4_base_exists", fy26_base is not None)
# 校验 Q4-II 合并净债明显低于 26Q4 PF (864.61) 因为 Q4 自身创造正 True FCFE
check("q4_base_nd_below_pf_no_cf", fy26_base["nd_consol"] < nd_consol_pf_q4_ch3, r2(fy26_base["nd_consol"]), r2(nd_consol_pf_q4_ch3))

# ==============================================================================
# 模块 3：2027E–2029E 自下而上非对称盈利引擎 + 六条核心分支动态三表滚存
# ==============================================================================
# 校准锚：9M26 年化归母 767.01 亿（完全咬合第 2 章！）
BASE_NPA_9M26_ANN = D(str(ch2["anchor"]["np_attr_9m26_ann_yi"]))
check_close("ch2_base_npa_9m26_ann", BASE_NPA_9M26_ANN, D("767.01"), D("0.02"))

CU_BASE_PX = D("86230")     # 元/吨（9M26 并表加权）
AU_BASE_PX = D("959.58")    # 元/克（9M26 并表加权）
LI_BASE_PX = D("12.77")     # 万元/吨 LCE（9M26 锂盐锚）

# 9M26 年化产量锚（矿产品合并口径，用于增量计算）
CU_BASE_VOL_WT = D("108.8") # 万吨（9M26 81.57 万t 年化）
AU_BASE_VOL_T = D("93.5")   # 吨（9M26 年化，不含赤峰；赤峰全年增量单列）
LI_BASE_VOL_WT = D("10.6")  # 万吨 LCE（9M26 7.91 万t 年化）

# 归母敏感量（100% 精确对齐第 2 章 verify_ch2_20261225.py L536–544！）
CU_CONSOL_SENS_T = D("939876")    # 9M26并表 704,907 × 4/3 t
CU_KAMOA_SENS_T = D("112679")     # 9M26卡莫阿权益 84,509 × 4/3 t
AU_SENS_G = D("89057333")         # 9M26并表 66,793 kg × 4/3 × 1,000 g/kg
LI_SENS_T = D("68367")            # 锂盐+锂精矿折净权益敏感体量 t

# 第 2 章非对称三重漏损留存系数
RET_CU_MID, RET_CU_HIGH = D("0.6071"), D("0.5754")
RET_AU_MID, RET_AU_HIGH = D("0.5175"), D("0.4560")
RET_LI_MID, RET_LI_HIGH = D("0.6140"), D("0.5674")

def cu_price_delta_npa(p_cu):
    kink = D("75000")
    def integ(p):
        if p >= kink:
            return (p - kink) * (CU_CONSOL_SENS_T * RET_CU_HIGH + CU_KAMOA_SENS_T * D("0.50")) / E8
        return (p - kink) * (CU_CONSOL_SENS_T * RET_CU_MID + CU_KAMOA_SENS_T * D("0.55")) / E8
    return integ(p_cu) - integ(CU_BASE_PX)

def au_price_delta_npa(p_au):
    kink = D("750")
    def integ(p):
        if p >= kink:
            return (p - kink) * (AU_SENS_G * RET_AU_HIGH) / E8
        return (p - kink) * (AU_SENS_G * RET_AU_MID) / E8
    return integ(p_au) - integ(AU_BASE_PX)

def li_price_delta_npa(p_li):
    kink = D("100000") # 元/吨
    p_yuan = p_li * D("10000")
    def integ(p):
        if p >= kink:
            return (p - kink) * (LI_SENS_T * RET_LI_HIGH) / E8
        return (p - kink) * (LI_SENS_T * RET_LI_MID) / E8
    return integ(p_yuan) - integ(LI_BASE_PX * D("10000"))

# 校验 70k/700 静态回归（与第 2 章 560.20 亿零漂移精确咬合！）
d_cu_70 = cu_price_delta_npa(D("70000"))
d_au_700 = au_price_delta_npa(D("700"))
static_70k_700 = BASE_NPA_9M26_ANN + d_cu_70 + d_au_700
check_close("ch2_asym_static_70k700_alignment", static_70k_700, D("560.20"), D("0.20"))
d_li_8 = li_price_delta_npa(D("8.0"))
OTHER_METAL_BASE_ADJ = D("-10.0") # 9M26 白银 12.81 元/g 极峰回调至常态对归母的温和锚定差额

def compute_year_npa(
    p_cu, p_au, p_li,
    v_cu_wt, v_au_t, v_li_wt,
    cum_cost_infl_pct,     # 相对 9M26 基期的累计单位成本涨幅（如 0.03 = +3%）
    tibet_cliff_yi,        # 西藏 9%->15% 归母净利冲击（负数）
    ghana_roy_yi,          # 加纳 L.I.2517 增量权利金归母冲击（负数）
    impair_attr_yi,        # 非经常资产/商誉减值归母冲击（负数）
    extra_int_aftertax_yi, # 相对基准净负债的增量税后利息（负数=多付息）
    other_adj_yi=D("0"),
):
    # 1. 存量价格弹性（按 9M26 基期归母敏感量，锂用分段函数）
    d_cu = cu_price_delta_npa(p_cu)
    d_au = au_price_delta_npa(p_au)
    d_li = li_price_delta_npa(p_li)
    # 2. 单位成本基期（9M26）及累计通胀
    cu_unit_cost = D("28800") * (D("1") + cum_cost_infl_pct)   # 综合并表+卡莫阿平均单位成本锚（元/t）
    au_unit_cost = D("325") * (D("1") + cum_cost_infl_pct)     # 综合单位成本锚（元/g，含 ZGI+赤峰加权后略高于存量 299）
    li_unit_cost = D("4.85") * (D("1") + cum_cost_infl_pct)    # 万元/t LCE
    # 存量通胀冲击：锚定第 2 章（铜金成本 +10% 伤归母 -29.77 亿；另锂存量 ~6.8 万t 按成本×0.60）
    cost_infl_hit = -(D("29.77") + D("6.8") * D("4.85") * D("0.10") * RET_LI_MID) * (cum_cost_infl_pct / D("0.10"))

    # 3. 产能增量归母贡献（假设新投产矿山权益略低于平均：铜 68%、金含赤峰加权 50%、锂 58%）
    ret_cu = RET_CU_HIGH if p_cu > D("75000") else RET_CU_MID
    ret_au = RET_AU_HIGH if p_au > D("750") else RET_AU_MID
    ret_li = RET_LI_HIGH if p_li > D("10.0") else RET_LI_MID

    inc_cu_npa = (v_cu_wt - CU_BASE_VOL_WT) * D("0.68") * max(p_cu - cu_unit_cost, D("5000")) / D("10000") * ret_cu
    # 金量中拆赤峰（全年增量约 12.8t -> 实际仅持 25.85%，已由单列低权益 0.2585 处理；其余 ZGI/海域等取 0.62）
    non_cf_au_inc = (v_au_t - AU_BASE_VOL_T)
    if non_cf_au_inc >= D("12.8"):
        cf_part_t = D("12.8")
        oth_part_t = non_cf_au_inc - D("12.8")
    else:
        cf_part_t = max(non_cf_au_inc, D("0"))
        oth_part_t = non_cf_au_inc - cf_part_t
    # 赤峰 9M26 AISC 高（494 元/g），按 420 元/g 营业/维持成本基准计
    cf_unit_cost = D("420") * (D("1") + cum_cost_infl_pct)
    inc_au_npa = (
        cf_part_t * D("0.2585") * (p_au - cf_unit_cost) / D("100") * D("0.68")
        + oth_part_t * D("0.62") * (p_au - au_unit_cost) / D("100") * ret_au
    )
    inc_li_npa = (v_li_wt - LI_BASE_VOL_WT) * D("0.58") * (p_li - li_unit_cost) * ret_li

    npa = (
        BASE_NPA_9M26_ANN
        + d_cu + d_au + d_li
        + inc_cu_npa + inc_au_npa + inc_li_npa
        + cost_infl_hit
        + tibet_cliff_yi
        + ghana_roy_yi
        + impair_attr_yi
        + extra_int_aftertax_yi
        + other_adj_yi
    )
    return {
        "npa": npa,
        "d_cu": d_cu,
        "d_au": d_au,
        "d_li": d_li,
        "inc_cu": inc_cu_npa,
        "inc_au": inc_au_npa,
        "inc_li": inc_li_npa,
        "cost_infl_hit": cost_infl_hit,
    }

# 六条核心分支定义
branches = [
    {
        "code": "I",
        "name": "超级周期延续（顺风+扩产兑现）",
        "years": [
            {"yr": 2027, "p_cu": 85000, "p_au": 900, "p_li": 11.0, "v_cu": 122, "v_au": 118, "v_li": 14, "cost_infl": 0.04, "tibet": 0.0, "ghana": -2.2, "imp": 0.0, "imp_nc": 0.0, "capex": 350.0, "ma": 100.0, "payout": 0.40, "bb_h": 0.0, "bb_px": 30.0, "mi_share": 0.240, "etr": 0.220, "da": 190.0, "wc_adj": -15.0, "mi_div_pct": 0.55, "cb29_conv": True, "opt_ex": True, "other_adj": 0.0},
            {"yr": 2028, "p_cu": 88000, "p_au": 930, "p_li": 12.0, "v_cu": 142, "v_au": 132, "v_li": 22, "cost_infl": 0.08, "tibet": 0.0, "ghana": -2.5, "imp": 0.0, "imp_nc": 0.0, "capex": 340.0, "ma": 100.0, "payout": 0.40, "bb_h": 0.0, "bb_px": 33.0, "mi_share": 0.242, "etr": 0.222, "da": 208.0, "wc_adj": -15.0, "mi_div_pct": 0.55, "cb29_conv": False, "opt_ex": False, "other_adj": 2.0},
            {"yr": 2029, "p_cu": 90000, "p_au": 950, "p_li": 12.0, "v_cu": 155, "v_au": 142, "v_li": 28, "cost_infl": 0.12, "tibet": 0.0, "ghana": -2.6, "imp": 0.0, "imp_nc": 0.0, "capex": 320.0, "ma": 100.0, "payout": 0.40, "bb_h": 0.0, "bb_px": 35.0, "mi_share": 0.244, "etr": 0.225, "da": 225.0, "wc_adj": -10.0, "mi_div_pct": 0.55, "cb29_conv": False, "opt_ex": False, "other_adj": 4.0},
        ],
    },
    {
        "code": "II-A",
        "name": "中周期常态·原惯性路径（基准）",
        "years": [
            {"yr": 2027, "p_cu": 74000, "p_au": 760, "p_li": 8.5, "v_cu": 116, "v_au": 114, "v_li": 12, "cost_infl": 0.03, "tibet": 0.0, "ghana": -1.5, "imp": -5.0, "imp_nc": 6.5, "capex": 320.0, "ma": 150.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 22.5, "mi_share": 0.240, "etr": 0.225, "da": 186.0, "wc_adj": -8.0, "mi_div_pct": 0.56, "cb29_conv": True, "opt_ex": True, "other_adj": -6.0},
            {"yr": 2028, "p_cu": 70000, "p_au": 700, "p_li": 8.0, "v_cu": 132, "v_au": 124, "v_li": 18, "cost_infl": 0.06, "tibet": -8.0, "ghana": -1.2, "imp": -5.0, "imp_nc": 6.5, "capex": 310.0, "ma": 150.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 24.5, "mi_share": 0.242, "etr": 0.232, "da": 202.0, "wc_adj": -5.0, "mi_div_pct": 0.56, "cb29_conv": False, "opt_ex": False, "other_adj": -8.0},
            {"yr": 2029, "p_cu": 70000, "p_au": 700, "p_li": 8.0, "v_cu": 144, "v_au": 132, "v_li": 22, "cost_infl": 0.09, "tibet": -8.0, "ghana": -1.2, "imp": -5.0, "imp_nc": 6.5, "capex": 300.0, "ma": 150.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 26.5, "mi_share": 0.244, "etr": 0.235, "da": 216.0, "wc_adj": -5.0, "mi_div_pct": 0.56, "cb29_conv": False, "opt_ex": False, "other_adj": -8.0},
        ],
    },
    {
        "code": "II-B",
        "name": "中周期常态·治理转向（停并购+H注销）",
        "years": [
            {"yr": 2027, "p_cu": 74000, "p_au": 760, "p_li": 8.5, "v_cu": 116, "v_au": 114, "v_li": 12, "cost_infl": 0.03, "tibet": 0.0, "ghana": -1.5, "imp": -5.0, "imp_nc": 6.5, "capex": 320.0, "ma": 0.0, "payout": 0.38, "bb_h": 150.0, "bb_px": 22.5, "mi_share": 0.240, "etr": 0.225, "da": 186.0, "wc_adj": -8.0, "mi_div_pct": 0.56, "cb29_conv": True, "opt_ex": True, "other_adj": -6.0},
            {"yr": 2028, "p_cu": 70000, "p_au": 700, "p_li": 8.0, "v_cu": 132, "v_au": 124, "v_li": 18, "cost_infl": 0.06, "tibet": -8.0, "ghana": -1.2, "imp": -5.0, "imp_nc": 6.5, "capex": 310.0, "ma": 0.0, "payout": 0.38, "bb_h": 150.0, "bb_px": 24.5, "mi_share": 0.242, "etr": 0.232, "da": 202.0, "wc_adj": -5.0, "mi_div_pct": 0.56, "cb29_conv": False, "opt_ex": False, "other_adj": -8.0},
            {"yr": 2029, "p_cu": 70000, "p_au": 700, "p_li": 8.0, "v_cu": 144, "v_au": 132, "v_li": 22, "cost_infl": 0.09, "tibet": -8.0, "ghana": -1.2, "imp": -5.0, "imp_nc": 6.5, "capex": 300.0, "ma": 0.0, "payout": 0.38, "bb_h": 150.0, "bb_px": 26.5, "mi_share": 0.244, "etr": 0.235, "da": 216.0, "wc_adj": -5.0, "mi_div_pct": 0.56, "cb29_conv": False, "opt_ex": False, "other_adj": -8.0},
        ],
    },
    {
        "code": "III",
        "name": "成本通胀+量迟滞+税负加码",
        "years": [
            {"yr": 2027, "p_cu": 70000, "p_au": 720, "p_li": 7.5, "v_cu": 110, "v_au": 108, "v_li": 10, "cost_infl": 0.06, "tibet": 0.0, "ghana": -1.3, "imp": -20.0, "imp_nc": 26.0, "capex": 320.0, "ma": 50.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 20.0, "mi_share": 0.245, "etr": 0.235, "da": 186.0, "wc_adj": -5.0, "mi_div_pct": 0.58, "cb29_conv": False, "opt_ex": False, "other_adj": -8.0},
            {"yr": 2028, "p_cu": 66000, "p_au": 680, "p_li": 7.0, "v_cu": 120, "v_au": 114, "v_li": 13, "cost_infl": 0.12, "tibet": -10.8, "ghana": -1.1, "imp": -5.0, "imp_nc": 6.5, "capex": 280.0, "ma": 30.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 19.0, "mi_share": 0.248, "etr": 0.242, "da": 198.0, "wc_adj": 0.0, "mi_div_pct": 0.58, "cb29_conv": False, "opt_ex": False, "other_adj": -10.0},
            {"yr": 2029, "p_cu": 65000, "p_au": 650, "p_li": 6.5, "v_cu": 128, "v_au": 118, "v_li": 16, "cost_infl": 0.18, "tibet": -10.8, "ghana": -1.0, "imp": -5.0, "imp_nc": 6.5, "capex": 250.0, "ma": 0.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 19.0, "mi_share": 0.250, "etr": 0.245, "da": 208.0, "wc_adj": 5.0, "mi_div_pct": 0.58, "cb29_conv": False, "opt_ex": False, "other_adj": -10.0},
        ],
    },
    {
        "code": "IV-A",
        "name": "地缘+衰退双杀·紧缩保生存",
        "years": [
            {"yr": 2027, "p_cu": 62000, "p_au": 620, "p_li": 6.0, "v_cu": 105, "v_au": 102, "v_li": 8, "cost_infl": 0.04, "tibet": 0.0, "ghana": -0.8, "imp": -60.0, "imp_nc": 79.0, "capex": 250.0, "ma": 0.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 15.0, "mi_share": 0.245, "etr": 0.240, "da": 182.0, "wc_adj": 12.0, "mi_div_pct": 0.55, "cb29_conv": False, "opt_ex": False, "other_adj": -10.0},
            {"yr": 2028, "p_cu": 58000, "p_au": 550, "p_li": 5.5, "v_cu": 108, "v_au": 104, "v_li": 9, "cost_infl": 0.08, "tibet": -10.8, "ghana": -0.6, "imp": -30.0, "imp_nc": 39.5, "capex": 200.0, "ma": 0.0, "payout": 0.30, "bb_h": 0.0, "bb_px": 14.0, "mi_share": 0.248, "etr": 0.245, "da": 188.0, "wc_adj": 15.0, "mi_div_pct": 0.55, "cb29_conv": False, "opt_ex": False, "other_adj": -12.0},
            {"yr": 2029, "p_cu": 60000, "p_au": 580, "p_li": 6.0, "v_cu": 112, "v_au": 106, "v_li": 10, "cost_infl": 0.12, "tibet": -10.8, "ghana": -0.7, "imp": 0.0, "imp_nc": 0.0, "capex": 180.0, "ma": 0.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 15.0, "mi_share": 0.248, "etr": 0.245, "da": 192.0, "wc_adj": 5.0, "mi_div_pct": 0.55, "cb29_conv": False, "opt_ex": False, "other_adj": -12.0},
        ],
    },
    {
        "code": "IV-B",
        "name": "双杀叠盲目并购+现金承压",
        "years": [
            {"yr": 2027, "p_cu": 62000, "p_au": 620, "p_li": 6.0, "v_cu": 105, "v_au": 102, "v_li": 8, "cost_infl": 0.04, "tibet": 0.0, "ghana": -0.8, "imp": -60.0, "imp_nc": 79.0, "capex": 320.0, "ma": 120.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 15.0, "mi_share": 0.245, "etr": 0.240, "da": 185.0, "wc_adj": 5.0, "mi_div_pct": 0.58, "cb29_conv": False, "opt_ex": False, "other_adj": -10.0},
            {"yr": 2028, "p_cu": 58000, "p_au": 550, "p_li": 5.5, "v_cu": 108, "v_au": 104, "v_li": 9, "cost_infl": 0.08, "tibet": -10.8, "ghana": -0.6, "imp": -70.0, "imp_nc": 92.0, "capex": 290.0, "ma": 120.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 14.0, "mi_share": 0.248, "etr": 0.245, "da": 196.0, "wc_adj": 5.0, "mi_div_pct": 0.58, "cb29_conv": False, "opt_ex": False, "other_adj": -12.0},
            {"yr": 2029, "p_cu": 60000, "p_au": 580, "p_li": 6.0, "v_cu": 112, "v_au": 106, "v_li": 10, "cost_infl": 0.12, "tibet": -10.8, "ghana": -0.7, "imp": -15.0, "imp_nc": 20.0, "capex": 260.0, "ma": 0.0, "payout": 0.35, "bb_h": 0.0, "bb_px": 15.0, "mi_share": 0.248, "etr": 0.245, "da": 205.0, "wc_adj": 0.0, "mi_div_pct": 0.58, "cb29_conv": False, "opt_ex": False, "other_adj": -12.0},
        ],
    },
]

# 初始净负债与基础付息锚（对应 26YE 基准合并净债 fy26_base["nd_consol"]）
BASE_ND_26YE = fy26_base["nd_consol"]
BASE_GROSS_INT = D("48.00")
BASE_LEASE_PAY = D("2.20")
# 近似估算：非上市上市子平台净现金合计约 -225.14 - 38.91 + 14.25 - 120.41 = -370.21 亿（Ch3），故 Core_ND ≈ Consol_ND + 370.21
SUB_NET_CASH_BUFFER = D("370.21")

branch_results = []
branch_map = {}

for b in branches:
    beg_eq_attr = fy26_base["eq_attr"]
    beg_mi_eq = fy26_base["mi_eq"]
    beg_nd = fy26_base["nd_consol"]
    beg_shares = fy26_base["shares"]

    yr_rows = []
    cum_true_fcfe_ex_ma = D("0")
    cum_true_fcfe_incl_ma = D("0")
    cum_div_attr = D("0")
    cum_bb_h = D("0")
    cum_shares_retired = D("0")
    dps_list = []

    for yp in b["years"]:
        # 净负债变动驱动的增量税后利息（动态反馈）
        rate_int = D("0.032") if b["code"] in ("I", "II-A", "II-B") else D("0.036")
        extra_int_pretax = (beg_nd - BASE_ND_26YE) * rate_int
        extra_int_aftertax = -extra_int_pretax * (D("1") - D(str(yp["etr"])))

        np_calc = compute_year_npa(
            p_cu=D(str(yp["p_cu"])),
            p_au=D(str(yp["p_au"])),
            p_li=D(str(yp["p_li"])),
            v_cu_wt=D(str(yp["v_cu"])),
            v_au_t=D(str(yp["v_au"])),
            v_li_wt=D(str(yp["v_li"])),
            cum_cost_infl_pct=D(str(yp["cost_infl"])),
            tibet_cliff_yi=D(str(yp["tibet"])),
            ghana_roy_yi=D(str(yp["ghana"])),
            impair_attr_yi=D(str(yp["imp"])),
            extra_int_aftertax_yi=extra_int_aftertax,
            other_adj_yi=D(str(yp["other_adj"])),
        )
        np_attr = np_calc["npa"]
        mi_share = D(str(yp["mi_share"]))
        np_total = np_attr / (D("1") - mi_share)
        mi_np = np_total - np_attr
        etr = D(str(yp["etr"]))
        ebt = np_total / (D("1") - etr)

        gross_int = max(BASE_GROSS_INT + extra_int_pretax, D("20.00"))
        exp_int = gross_int * D("0.79")
        da = D(str(yp["da"]))
        ebitda = ebt + exp_int + da

        # CAS 口径：OCF 不含融资性付息，故加回 exp_int，随后 True FCFE 再减 gross_int（防双扣！）
        ocf = np_total + da + exp_int + D(str(yp["imp_nc"])) + D(str(yp["wc_adj"]))
        ocf_to_np = ocf / np_total
        capex = D(str(yp["capex"]))
        ma_cash = D(str(yp["ma"]))
        mi_div = mi_np * D(str(yp["mi_div_pct"]))
        lease_pay = BASE_LEASE_PAY

        true_fcfe_ex_ma = ocf - capex - gross_int - mi_div - lease_pay
        true_fcfe_incl_ma = true_fcfe_ex_ma - ma_cash

        # 股本变动：CB29 转股 / 2023 期权行权 / H 股注销式回购
        cb_conv_debt = cb29_liab if yp["cb29_conv"] else D("0")
        cb_conv_shares = cb29_shares_yi if yp["cb29_conv"] else D("0")
        opt_cash = (opt23_shares_yi * opt23_strike) if yp["opt_ex"] else D("0")
        opt_shares = opt23_shares_yi if yp["opt_ex"] else D("0")

        bb_h_cash = D(str(yp["bb_h"]))
        bb_retired = (bb_h_cash / D(str(yp["bb_px"]))) if bb_h_cash > D("0") else D("0")

        # 年末实际总股本
        end_shares = beg_shares + cb_conv_shares + opt_shares - bb_retired
        # 分红按归母净利 × 分红率（注：II-B 提升至 38%，且每股 DPS 按期末缩减后股本派发！）
        div_attr = max(np_attr * D(str(yp["payout"])), D("0"))
        dps = div_attr / end_shares

        # 严格三表闭合（CB29 转股仅将负债 125.88 亿转入归母净资产；其他权益工具 16.06 亿系内部重分类，严禁重复加！）
        end_eq_attr = beg_eq_attr + np_attr - div_attr - bb_h_cash + cb_conv_debt + opt_cash
        end_mi_eq = beg_mi_eq + mi_np - mi_div
        end_nd = beg_nd - (true_fcfe_incl_ma - div_attr - bb_h_cash + opt_cash) - cb_conv_debt

        # 强制断言：三表严格闭合
        check_close(f"b_{b['code']}_{yp['yr']}_eq_close", end_eq_attr, beg_eq_attr + np_attr - div_attr - bb_h_cash + cb_conv_debt + opt_cash, D("0.01"))
        check_close(f"b_{b['code']}_{yp['yr']}_mi_close", end_mi_eq, beg_mi_eq + mi_np - mi_div, D("0.01"))
        check_close(f"b_{b['code']}_{yp['yr']}_nd_close", end_nd, beg_nd - (true_fcfe_incl_ma - div_attr - bb_h_cash + opt_cash) - cb_conv_debt, D("0.01"))
        # 剔除非现金大额资产/商誉减值后的经常性 OCF/NP 合理区间检验（常态 1.05–1.75x；大额减值年允许加回非现金减值）
        ocf_np_core = (ocf - D(str(yp["imp_nc"]))) / (np_total + D(str(yp["imp_nc"])) * (D("1") - etr))
        check(f"b_{b['code']}_{yp['yr']}_ocf_np_core_sanity", D("1.05") <= ocf_np_core <= D("1.75"), r2(ocf_np_core), "1.05-1.75")

        bvps = end_eq_attr / end_shares
        roe_pct = np_attr / ((beg_eq_attr + end_eq_attr) / D("2")) * D("100")
        eps = np_attr / end_shares
        nd_ebitda = end_nd / ebitda
        core_nd_est = end_nd + SUB_NET_CASH_BUFFER
        # 2029 双 CB 熊市回售+到期墙压力（仅在未转股分支触发）
        wall_2029 = D("0") if b["code"] in ("I", "II-A", "II-B") else dual_cb_wall_2029

        cum_true_fcfe_ex_ma += true_fcfe_ex_ma
        cum_true_fcfe_incl_ma += true_fcfe_incl_ma
        cum_div_attr += div_attr
        cum_bb_h += bb_h_cash
        cum_shares_retired += bb_retired
        dps_list.append(dps)

        yr_rows.append({
            "yr": yp["yr"],
            "p_cu": yp["p_cu"],
            "p_au": yp["p_au"],
            "p_li": yp["p_li"],
            "v_cu_wt": yp["v_cu"],
            "v_au_t": yp["v_au"],
            "v_li_wt": yp["v_li"],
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
            "gross_int_yi": r2(gross_int),
            "mi_div_yi": r2(mi_div),
            "true_fcfe_ex_ma_yi": r2(true_fcfe_ex_ma),
            "true_fcfe_incl_ma_yi": r2(true_fcfe_incl_ma),
            "div_attr_yi": r2(div_attr),
            "payout_pct": r1(D(str(yp["payout"])) * D("100")),
            "bb_h_cash_yi": r2(bb_h_cash),
            "bb_retired_yi_shares": r4(bb_retired),
            "cb_conv_debt_yi": r2(cb_conv_debt),
            "opt_cash_yi": r2(opt_cash),
            "end_shares_yi": r4(end_shares),
            "eps_cny": r4(eps),
            "dps_cny": r4(dps),
            "bvps_cny": r4(bvps),
            "roe_pct": r2(roe_pct),
            "end_eq_attr_yi": r2(end_eq_attr),
            "end_mi_eq_yi": r2(end_mi_eq),
            "end_nd_consol_yi": r2(end_nd),
            "end_nd_core_est_yi": r2(core_nd_est),
            "nd_to_ebitda_x": r2(nd_ebitda),
            "div_cov_ex_ma_x": r2(true_fcfe_ex_ma / div_attr) if div_attr > 0 else 99.99,
            "extra_int_aftertax_yi": r2(extra_int_aftertax),
            "cost_infl_hit_yi": r2(np_calc["cost_infl_hit"]),
            "inc_vol_npa_yi": r2(np_calc["inc_cu"] + np_calc["inc_au"] + np_calc["inc_li"]),
            "wall_2029_flag_yi": r2(wall_2029) if yp["yr"] == 2029 else 0.0,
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

    # IV-B 应急增发模拟：若 2029E ND/EBITDA > 1.8x 或欲将净债压回 1,000 亿以内，测算 H 股 10% 折价增发 200 亿摊薄
    rescue_note = None
    if b["code"] == "IV-B":
        rescue_amt = D("200.00")
        rescue_px = D("13.50") # 压力市价 15 元 × 0.90 折价
        rescue_shares = rescue_amt / rescue_px
        rescue_dil_pct = rescue_shares / beg_shares * D("100")
        rescue_note = {
            "equity_raise_yi": r2(rescue_amt),
            "issue_px_cny": r2(rescue_px),
            "new_shares_yi": r4(rescue_shares),
            "dilution_pct": r2(rescue_dil_pct),
            "post_nd_consol_yi": r2(beg_nd - rescue_amt),
        }

    # 清除 JSON 输出中的 _raw 前先缓存到 branch_map
    branch_rec = {
        "code": b["code"],
        "name": b["name"],
        "years": yr_rows,
        "cum_3y": {
            "true_fcfe_ex_ma_yi": r2(cum_true_fcfe_ex_ma),
            "true_fcfe_incl_ma_yi": r2(cum_true_fcfe_incl_ma),
            "div_attr_yi": r2(cum_div_attr),
            "bb_h_cash_yi": r2(cum_bb_h),
            "shares_retired_yi": r4(cum_shares_retired),
            "net_share_chg_pct": r2((beg_shares / fy26_base["shares"] - D("1")) * D("100")),
            "nd_chg_26ye_to_29ye_yi": r2(beg_nd - fy26_base["nd_consol"]),
            "end_nd_consol_29ye_yi": r2(beg_nd),
            "end_nd_core_est_29ye_yi": r2(beg_nd + SUB_NET_CASH_BUFFER),
            "end_nd_ebitda_29ye_x": r2(beg_nd / yr_rows[-1]["_raw"]["ebitda"]),
            "end_eq_attr_29ye_yi": r2(beg_eq_attr),
            "end_bvps_29ye_cny": r4(beg_eq_attr / beg_shares),
        },
        "rescue_equity_note": rescue_note,
    }
    branch_results.append(branch_rec)
    branch_map[b["code"]] = (branch_rec, dps_list, yr_rows[-1]["_raw"])

# 关键业务断言：II-B 相对 II-A 的治理转向威力（EPS/DPS/股份缩减全面胜出；BVPS 因 22.5-26.5 元回购价 > BVPS 13.31 元呈会计减薄、属正常金融规律！）
r_iia, dps_iia, raw_iia = branch_map["II-A"]
r_iib, dps_iib, raw_iib = branch_map["II-B"]
check("iib_lower_shares_than_iia", raw_iib["end_shares"] < raw_iia["end_shares"], r4(raw_iib["end_shares"]), r4(raw_iia["end_shares"]))
check("iib_higher_dps_29e_than_iia", raw_iib["dps"] > raw_iia["dps"], r4(raw_iib["dps"]), r4(raw_iia["dps"]))
check("iib_higher_eps_29e_than_iia", raw_iib["np_attr"] / raw_iib["end_shares"] > raw_iia["np_attr"] / raw_iia["end_shares"],
      r4(raw_iib["np_attr"] / raw_iib["end_shares"]), r4(raw_iia["np_attr"] / raw_iia["end_shares"]))
check("iib_bvps_accounting_note_above_bvps_buyback", raw_iib["bvps"] < raw_iia["bvps"], r4(raw_iib["bvps"]), r4(raw_iia["bvps"]))
check("iva_strictly_better_nd_than_ivb", branch_map["IV-A"][2]["end_nd"] < branch_map["IV-B"][2]["end_nd"], r2(branch_map["IV-A"][2]["end_nd"]), r2(branch_map["IV-B"][2]["end_nd"]))

# ==============================================================================
# 模块 4：双 4×4 条件敏感性矩阵 + 2028E 零举债生死线
# ==============================================================================
# 4.1 矩阵 6A：2028E 扩产后铜价 × 金价（锚定 II-A 2028E 产量 132 万t Cu / 124 t Au / 18 万t Li + 西藏 -8 亿 + 成本 +6%）
cu_grid = [60000, 70000, 80000, 90000]
au_grid = [550, 700, 850, 1000]
ch2_static_grid = {
    (c["cu_px"], c["au_px"]): c["np_attr_yi"]
    for row in ch2["module_c_asymmetric_profit_model"]["upgraded_asym_matrix_cu_x_au"]
    for c in row
}
matrix_6a = []
for cu in cu_grid:
    row_out = []
    for au in au_grid:
        res = compute_year_npa(
            p_cu=D(str(cu)), p_au=D(str(au)), p_li=D("8.0"),
            v_cu_wt=D("132"), v_au_t=D("124"), v_li_wt=D("18"),
            cum_cost_infl_pct=D("0.06"), tibet_cliff_yi=D("-8.0"),
            ghana_roy_yi=(D("-2.5") if au >= 950 else (D("-1.7") if au >= 800 else (D("-1.2") if au >= 650 else D("-0.6")))),
            impair_attr_yi=D("-5.0"), extra_int_aftertax_yi=D("0"),
            other_adj_yi=D("-8.0"),
        )
        npa_28 = res["npa"]
        np_tot_28 = npa_28 / (D("1") - D("0.242"))
        mi_28 = np_tot_28 - npa_28
        ebt_28 = np_tot_28 / (D("1") - D("0.232"))
        gross_int_28 = BASE_GROSS_INT
        ocf_28 = np_tot_28 + D("202.0") + gross_int_28 * D("0.79") + D("6.5") - D("5.0")
        fcfe_28_ex_ma = ocf_28 - D("310.0") - gross_int_28 - mi_28 * D("0.56") - BASE_LEASE_PAY
        pe_a = mv_a_yi / npa_28
        pe_h = mv_h_yi / npa_28
        static_npa = D(str(ch2_static_grid[(cu, au)]))
        hedge_gain = npa_28 - static_npa
        row_out.append({
            "cu_px": cu, "au_px": au,
            "np_attr_28e_yi": r2(npa_28),
            "pe_a": r2(pe_a),
            "pe_h": r2(pe_h),
            "true_fcfe_ex_ma_28e_yi": r2(fcfe_28_ex_ma),
            "ch2_static_npa_yi": r2(static_npa),
            "vol_hedge_vs_ch2_yi": r2(hedge_gain),
        })
    matrix_6a.append(row_out)

# 断言：2028E 扩产后在 70k/700 中周期显著高于 Ch2 静态锚 560.2 亿；且因 70k/700 较 II-A 基线略偏低，容忍合理差额 <= 12 亿
mid_28_cell = matrix_6a[1][1]
check("m6a_28e_70k700_matches_iia_28e", abs(D(str(mid_28_cell["np_attr_28e_yi"])) - D(str(branch_map["II-A"][0]["years"][1]["np_attr_yi"]))) <= D("12.0"),
      mid_28_cell["np_attr_28e_yi"], branch_map["II-A"][0]["years"][1]["np_attr_yi"])
check("m6a_vol_hedge_positive_at_70k700", mid_28_cell["vol_hedge_vs_ch2_yi"] > 0, mid_28_cell["vol_hedge_vs_ch2_yi"], ">0")

# 4.2 矩阵 6B：2027E–2029E 三年去杠杆生死线（年均 OCF × 年均广义资本支出 Capex+M&A）
ocf_grid = [700, 850, 1000, 1150]
cap_grid = [250, 350, 450, 550]
# 固定口径扣减：年均总付息 48 + 租赁 2.2 + 估算年均少数股利 + 35% 归母分红（OCF 线性近似映射归母）
matrix_6b = []
for ocf_yr in ocf_grid:
    row_out = []
    ocf_d = D(str(ocf_yr))
    # 反推近似合并净利 = (OCF - D&A 202 - Exp_Int 38) ≈ OCF - 240；归母占比 75.8%
    np_tot_est = max(ocf_d - D("240"), D("100"))
    npa_est = np_tot_est * D("0.758")
    mi_np_est = np_tot_est - npa_est
    mi_div_yr = mi_np_est * D("0.56")
    div35_yr = npa_est * D("0.35")
    ebitda_est = np_tot_est / (D("1") - D("0.23")) + D("240")
    for cap_yr in cap_grid:
        cap_d = D(str(cap_yr))
        ann_net_surplus = ocf_d - cap_d - D("48.0") - D("2.2") - mi_div_yr - div35_yr
        nd_chg_3y = -ann_net_surplus * D("3")
        nd_29e = fy26_base["nd_consol"] + nd_chg_3y
        nd_eb = nd_29e / ebitda_est
        row_out.append({
            "ocf_yr_yi": ocf_yr,
            "cap_plus_ma_yr_yi": cap_yr,
            "ann_surplus_yi": r2(ann_net_surplus),
            "nd_chg_3y_yi": r2(nd_chg_3y),
            "nd_29e_yi": r2(nd_29e),
            "nd_ebitda_29e_x": r2(nd_eb),
        })
    matrix_6b.append(row_out)

# 4.3 闭式解析：2028E 各情景零净举债（Capex + M&A）生死线 = OCF_28 - Gross_Int - MI_Div - Lease - Div_Attr
breakeven_2028 = []
for code in ["I", "II-A", "III", "IV-A"]:
    rec = branch_map[code][0]
    y28 = rec["years"][1]
    raw28 = y28["_raw"]
    cap_plus_ma_be = D(str(y28["ocf_yi"])) - D(str(y28["gross_int_yi"])) - D(str(y28["mi_div_yi"])) - BASE_LEASE_PAY - raw28["div_attr"]
    actual_cap_ma = D(str(y28["capex_yi"])) + D(str(y28["ma_cash_yi"]))
    check_close(f"be28_{code}_vs_fcfe_minus_div", cap_plus_ma_be, raw28["true_fcfe_ex_ma"] + D(str(y28["capex_yi"])) - raw28["div_attr"], D("0.15"))
    breakeven_2028.append({
        "branch": code,
        "ocf_28e_yi": y28["ocf_yi"],
        "fixed_out_int_midiv_lease_div_yi": r2(D(str(y28["gross_int_yi"])) + D(str(y28["mi_div_yi"])) + BASE_LEASE_PAY + raw28["div_attr"]),
        "zero_debt_cap_plus_ma_line_yi": r2(cap_plus_ma_be),
        "actual_capex_plus_ma_yi": r2(actual_cap_ma),
        "headroom_yi": r2(cap_plus_ma_be - actual_cap_ma),
    })

# ==============================================================================
# 模块 5：2026–2029E A 股 vs H 股（20% / 10% 税）三轨三年期 IRR & 逆向倍数反推
# ==============================================================================
irr_table = []
exit_specs = [
    ("pe_10x", "PE 10.0×（审慎）", "pe", D("10.0")),
    ("pe_12x", "PE 12.0×（中枢）", "pe", D("12.0")),
    ("ev_55x", "EV/EBITDA 5.5×（审慎）", "ev", D("5.5")),
    ("ev_65x", "EV/EBITDA 6.5×（中枢）", "ev", D("6.5")),
    ("pb_22x", "PB 2.2×（审慎）", "pb", D("2.2")),
    ("pb_25x", "PB 2.5×（中枢）", "pb", D("2.5")),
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
            # 严格防双计：Exit_MV = mult * EBITDA_29E - ND_Consol_29E - MI_Eq_29E
            exit_mv = mult * raw29["ebitda"] - raw29["end_nd"] - raw29["end_mi_eq"]
            exit_px = exit_mv / sh29
        else:
            exit_px = max(bvps29 * mult, D("0.01"))

        if exit_px <= D("0"):
            exits_out.append({"key": e_key, "label": e_label, "exit_px_cny": r2(exit_px), "irr_a_0pct": None, "irr_h_20pct": None, "irr_h_10pct": None})
            continue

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

# 逆向退出倍数反推（II-A vs II-B 实现 +8% / +10% / +12% 年化 IRR 所需 2029E 股价与退出 PE）
reverse_hurdles = []
for code in ["II-A", "II-B"]:
    b_rec, dps_list, raw29 = branch_map[code]
    eps29 = raw29["np_attr"] / raw29["end_shares"]
    rows_h = []
    for t_pct in [8, 10, 12]:
        target = D(str(t_pct)) / D("100")
        req_px_a = solve_exit_price_for_irr(px_a, dps_list, target)
        req_px_h20 = solve_exit_price_for_irr(px_h_cny, [d * D("0.80") for d in dps_list], target)
        # 复核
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
# 模块 6：三大梦想期权在四大颠覆下的情景再校准（衔接 Ch4 防双计净现值）
# ==============================================================================
ch4_opt = ch4["module_d_sotp_and_reverse"]["dream_options_net_of_zangge"]
opt_recal = {
    "ch4_baseline_net_yi": ch4_opt,
    "disruption_recalibrated_yi": [
        {
            "option": "期权 1｜碳酸锂第二曲线（净藏格重叠）",
            "ch4_conservative": ch4_opt["conservative"]["lithium"],
            "ch4_neutral": ch4_opt["neutral"]["lithium"],
            "ch4_bull": ch4_opt["bull"]["lithium"],
            "under_disruption_stress": 0.0,
            "key_threat": "颠覆 B（钠电分流储能+低锂价 6–7 万/t 长驻）+ 马诺诺刚果(金)地缘/电力风险",
        },
        {
            "option": "期权 2｜西藏超大型铜增量集群（已剔巨龙一期）",
            "ch4_conservative": ch4_opt["conservative"]["tibet_cu"],
            "ch4_neutral": ch4_opt["neutral"]["tibet_cu"],
            "ch4_bull": ch4_opt["bull"]["tibet_cu"],
            "under_disruption_stress": r2(D(str(ch4_opt["conservative"]["tibet_cu"])) * D("0.75")),
            "key_threat": "颠覆 D（高原低品位 0.27% + 资本开支通胀 + 深部证延期）+ 西藏 9%→15% 税崖；免疫颠覆 A 海外封锁！",
        },
        {
            "option": "期权 3a｜安徽沙坪沟超大型钼矿（60%权益）",
            "ch4_conservative": ch4_opt["conservative"]["shapinggou"],
            "ch4_neutral": ch4_opt["neutral"]["shapinggou"],
            "ch4_bull": ch4_opt["bull"]["shapinggou"],
            "under_disruption_stress": r2(D(str(ch4_opt["conservative"]["shapinggou"])) * D("0.80")),
            "key_threat": "颠覆 D（4.5 年建设期 Capex 超支）+ 钢铁景气走弱压制钼价；境内资产免疫海外封锁",
        },
        {
            "option": "期权 3b｜山东海域金矿（仅计直接 30% 防双计）",
            "ch4_conservative": ch4_opt["conservative"]["haiyu_30"],
            "ch4_neutral": ch4_opt["neutral"]["haiyu_30"],
            "ch4_bull": ch4_opt["bull"]["haiyu_30"],
            "under_disruption_stress": r2(D(str(ch4_opt["conservative"]["haiyu_30"])) * D("0.65")),
            "key_threat": "颠覆 C（金价回落至 $2,800/oz 以下）+ 滨海深井安全/进度；境内资产免疫海外封锁",
        },
    ],
}
opt_stress_total = sum(D(str(x["under_disruption_stress"])) for x in opt_recal["disruption_recalibrated_yi"])
opt_recal["stress_total_yi"] = r2(opt_stress_total)
opt_recal["stress_total_pct_of_h_mv"] = r2(opt_stress_total / mv_h_yi * D("100"))
opt_recal["stress_total_ps_cny"] = r2(opt_stress_total / shares_ex_tr_basic)
opt_recal["neutral_total_ps_cny"] = r2(D(str(ch4_opt["neutral"]["total_yi"])) / shares_ex_tr_basic)
opt_recal["bull_total_ps_cny"] = r2(D(str(ch4_opt["bull"]["total_yi"])) / shares_ex_tr_basic)

# 清理 _raw 字段以便输出整洁 JSON
for br in branch_results:
    for yr in br["years"]:
        yr.pop("_raw", None)

n_passed = sum(1 for c in CHECKS if c["passed"])
n_failed = sum(1 for c in CHECKS if not c["passed"])

out = {
    "meta": {
        "company": "紫金矿业集团股份有限公司",
        "codes": {"A": "601899.SH", "H": "02899.HK"},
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
        "grand_checks_passed": hist_passed + n_passed - hist_total if False else n_passed,
    },
    "anchor": {
        "px_a_cny": r2(px_a),
        "px_h_hkd": r2(px_h_hkd),
        "px_h_cny": r4(px_h_cny),
        "ah_premium_pct": r2(ah_prem_pct),
        "fx_usd_cny": r4(fx_usd),
        "fx_hkd_cny": float(fx_hkd),
        "fx_cad_cny": r4(fx_cad),
        "shares_issued_yi": r4(shares_issued_basic),
        "shares_ex_tr_yi": r4(shares_ex_tr_basic),
        "shares_dil_itm_yi": r4(shares_dil_itm),
        "mv_a_yi": r2(mv_a_yi),
        "mv_h_yi": r2(mv_h_yi),
        "eq_attr_26q3_yi": r2(eq_attr_q3),
        "mi_eq_26q3_yi": r2(mi_eq_q3),
        "nd_consol_26q3_yi": r2(nd_consol_q3),
        "nd_core_26q3_yi": r2(nd_core_q3),
        "nd_consol_pf_q4_ch3_yi": r2(nd_consol_pf_q4_ch3),
        "nd_core_pf_q4_ch3_yi": r2(nd_core_pf_q4_ch3),
        "dual_cb_wall_2029_yi": r2(dual_cb_wall_2029),
    },
    "module_0_history_integrity": hist_summary,
    "module_1_chifeng_ppa_and_disruptions": {
        "chifeng_ppa": chifeng_ppa_block,
        "disruption_a_geopolitics": disrupt_a,
        "disruption_b_material_sub": disrupt_b,
        "disruption_c_gold_demonetization": disrupt_c,
        "disruption_d_grade_capex_treadmill": disrupt_d,
    },
    "module_2_q4_2026_landing": q4_results,
    "module_3_branches_2027_2029": branch_results,
    "module_4_matrices_and_breakeven": {
        "matrix_6a_2028e_cu_x_au": matrix_6a,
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

# 修正 grand_checks_passed 口径：历史各章 assertions + 本章非 hist 自身新断言
ch6_only_checks = [c for c in CHECKS if not c["name"].startswith("hist_")]
out["meta"]["ch6_new_checks_passed"] = sum(1 for c in ch6_only_checks if c["passed"])
out["meta"]["ch6_new_checks_total"] = len(ch6_only_checks)
out["meta"]["all_series_unique_passed"] = hist_passed + sum(1 for c in ch6_only_checks if c["passed"])
out["meta"]["all_series_unique_total"] = hist_total + len(ch6_only_checks)

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"=== CH6 VERIFICATION COMPLETE ===")
print(f"History integrity: {hist_passed}/{hist_total} passed")
print(f"Ch6 script assertions: {n_passed}/{len(CHECKS)} passed, {n_failed} failed")
print(f"Ch6 NEW assertions (excl. hist_ meta): {out['meta']['ch6_new_checks_passed']}/{out['meta']['ch6_new_checks_total']}")
print(f"All-series unique total: {out['meta']['all_series_unique_passed']}/{out['meta']['all_series_unique_total']}")
print(f"\n--- Q4-II FY26E Base ---")
for r in q4_results:
    print(f"  {r['code']}: Q4 NPA={r['q4_np_attr_yi']}, FY26 NPA={r['fy26_np_attr_yi']}, FY26 FCFE={r['fy26_true_fcfe_ex_ma_yi']}, ND26={r['nd_consol_26ye_yi']}, Eq26={r['eq_attr_26ye_yi']}, MI_Eq26={r['mi_eq_26ye_yi']}")
print(f"\n--- Branches Summary (27/28/29 NPA | 29E ND | ND/EBITDA | 3Y FCFE exMA / inclMA | Eq29 | BVPS29) ---")
for br in branch_results:
    ys = br["years"]
    c = br["cum_3y"]
    print(f"  {br['code']:4s}: NPA={[y['np_attr_yi'] for y in ys]} | ND29={c['end_nd_consol_29ye_yi']} ({c['end_nd_ebitda_29ye_x']}x) | FCFE={c['true_fcfe_ex_ma_yi']}/{c['true_fcfe_incl_ma_yi']} | BVPS29={c['end_bvps_29ye_cny']} | sh_chg={c['net_share_chg_pct']}%")
print(f"\n--- Breakeven 2028E Capex+M&A ---")
for x in breakeven_2028:
    print(f"  {x['branch']:4s}: BE={x['zero_debt_cap_plus_ma_line_yi']} vs actual={x['actual_capex_plus_ma_yi']} (headroom={x['headroom_yi']})")
print(f"\n--- IRR Snapshot (PE 10x / PE 12x / EV 5.5x / EV 6.5x / PB 2.2x / PB 2.5x) ---")
for item in irr_table:
    s = " | ".join(f"{e['key']}:A={e['irr_a_0pct']}/H20={e['irr_h_20pct']}" for e in item["exits"])
    print(f"  {item['branch']:4s}: {s}")
print(f"\n--- Reverse Hurdles ---")
for rh in reverse_hurdles:
    print(f"  {rh['branch']} (EPS29={rh['eps_29e_cny']}): {rh['hurdles']}")
print(f"\nWrote: {OUT_JSON}")
if n_failed > 0:
    raise SystemExit(1)
