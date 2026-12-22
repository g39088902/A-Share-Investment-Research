#!/usr/bin/env python3
"""
深圳机场（000089.SZ）第 4 章 28 位 Decimal 零残差复算脚本（纯标准库）。
章节主题：估值体系、6.59 元现价反推、梦想期权分层与国内外 10 家机场穿透横比。
基准截面：2026-12-21 全日收盘（冻结锚），CFETS 2026-12-21 官方人民币汇率中间价：
  HKD/CNY = 0.85630 | USD/CNY = 6.7083 | EUR/CNY = 7.1627 | NZD/CNY = 3.5946
严守 AGENTS.md 纪律：不设目标价、不分配主观概率、梦想期权分层列示且严防与存量双计。
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28
D = Decimal
YI = D("100000000")
WAN = D("10000")
BAIW = D("1000000")

assertions = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0.01")):
    diff = abs(lhs - rhs)
    ok = diff <= tol
    assertions.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    assert ok, f"ASSERTION FAILED [{name}]: lhs={lhs} rhs={rhs} diff={diff} > tol={tol}"


def check_true(name: str, cond: bool, detail: str = ""):
    assertions.append({
        "name": name,
        "detail": detail,
        "passed": bool(cond),
    })
    assert cond, f"ASSERTION FAILED [{name}]: {detail}"


def q2(x: Decimal) -> str:
    return str(x.quantize(D("0.01")))


def q4(x: Decimal) -> str:
    return str(x.quantize(D("0.0001")))


def percentile_linear(sorted_vals, p: Decimal) -> Decimal:
    n = len(sorted_vals)
    idx = (n - 1) * p
    lo = int(idx)
    hi = min(lo + 1, n - 1)
    frac = idx - lo
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * frac


def two_stage_dcf_pv(fcfe0: Decimal, g_10: Decimal, ke: Decimal, g_term: Decimal, years: int = 10) -> Decimal:
    """Two-stage FCFE DCF: years 1..10 grow at g_10, terminal grows at g_term."""
    pv = D("0")
    cf = fcfe0
    for t in range(1, years + 1):
        cf = cf * (D("1") + g_10)
        pv += cf / ((D("1") + ke) ** t)
    tv = cf * (D("1") + g_term) / (ke - g_term)
    pv += tv / ((D("1") + ke) ** years)
    return pv


def solve_implied_cagr(target_mv: Decimal, fcfe0: Decimal, ke: Decimal, g_term: Decimal, years: int = 10) -> Decimal:
    """Bisection solver for 10-year True FCFE CAGR matching target_mv."""
    lo, hi = D("-0.40"), D("0.60")
    for _ in range(90):
        mid = (lo + hi) / D("2")
        pv = two_stage_dcf_pv(fcfe0, mid, ke, g_term, years)
        if pv < target_mv:
            lo = mid
        else:
            hi = mid
    sol = (lo + hi) / D("2")
    check(f"rdcf_sol_check_f{q2(fcfe0)}_ke{q4(ke)}_g{q4(g_term)}", two_stage_dcf_pv(fcfe0, sol, ke, g_term, years), target_mv, D("0.001"))
    return sol


# =====================================================================
# 0. Frozen anchors (2026-12-21 close & CFETS FX)
# =====================================================================
FX = {
    "CNY": D("1"),
    "HKD": D("0.85630"),
    "USD": D("6.7083"),
    "EUR": D("7.1627"),
    "NZD": D("3.5946"),
}

sz_price = D("6.59")
sz_shares = D("2050769509")
sz_mv = sz_price * sz_shares / YI
check("sz_mv_yi", sz_mv, D("135.1457106431"), D("0.0001"))

sz_eq_26q3 = D("12198813529.28") / YI
sz_bvps_26q3 = sz_eq_26q3 * YI / sz_shares
sz_pb_26q3 = sz_price / sz_bvps_26q3
sz_min_eq_26q3 = D("0.9883")
check("sz_bvps_26q3", sz_bvps_26q3, D("5.9484"), D("0.0001"))
check("sz_pb_26q3", sz_pb_26q3, D("1.1079"), D("0.0001"))

sz_broad_cash = D("59.2030")
sz_debt_fin = D("34.1505")
sz_lease_tot = D("68.5240")
sz_total_debt = sz_debt_fin + sz_lease_tot
sz_net_cash_fin = sz_broad_cash - sz_debt_fin
sz_net_debt_full = sz_total_debt - sz_broad_cash
sz_ev_pure = sz_mv + sz_min_eq_26q3 - sz_net_cash_fin
sz_ev_full = sz_mv + sz_min_eq_26q3 + sz_net_debt_full
check("sz_total_debt_yi", sz_total_debt, D("102.6745"), D("0.0001"))
check("sz_net_cash_fin_yi", sz_net_cash_fin, D("25.0525"), D("0.0001"))
check("sz_net_debt_full_yi", sz_net_debt_full, D("43.4715"), D("0.0001"))
check("sz_ev_full_yi", sz_ev_full, D("179.6055"), D("0.0005"))
check("sz_ev_pure_yi", sz_ev_pure, D("111.0815"), D("0.0005"))
check("sz_ev_bridge_diff_is_lease", sz_ev_full - sz_ev_pure, sz_lease_tot, D("0.0001"))

# =====================================================================
# 1. Valuation Four-Ruler Divergence Bridge (FY25 EBITDA -> Deducted NP & FCF)
# =====================================================================
ebitda_fy25 = D("20.9475")
ebt_fy25 = D("6.6786")
int_fy25 = D("3.5307")
da_fy25 = D("10.7382")
check("fy25_ebitda_identity", ebt_fy25 + int_fy25 + da_fy25, ebitda_fy25, D("0.001"))

tax_fy25 = D("1.4322")
min_np_fy25 = D("-0.0056")
np_parent_fy25 = D("5.2521")
nonrec_fy25 = D("1.0145")
kfe_fy25 = D("4.2375")
check("fy25_ebt_to_np_parent", ebt_fy25 - tax_fy25 - min_np_fy25, np_parent_fy25, D("0.001"))
check("fy25_np_to_kfe", np_parent_fy25 - nonrec_fy25, kfe_fy25, D("0.001"))

kfe_ttm = D("4.2469")
np_ttm = D("9.5494")
capex_fy25 = D("4.8154")
ocf_fy25 = D("18.3604")
lease_cf_fy25 = D("3.8125")
true_fcf_fy25 = ocf_fy25 - capex_fy25 - lease_cf_fy25
check("fy25_true_fcf", true_fcf_fy25, D("9.7325"), D("0.001"))

da_26h1 = D("5.4682")
capex_26h1 = D("1.0120")
ttm_true_fcf = D("12.4130")
ttm_true_fcfe_norm = D("10.8681")
div_fy25 = D("3.2812")
ev_ebitda_fy25 = sz_ev_full / ebitda_fy25
ev_ebitda_26h1_ann = sz_ev_full / D("22.8800")
pe_ttm_headline = sz_mv / np_ttm
pe_ttm_kfe = sz_mv / kfe_ttm
roe_ttm_kfe = kfe_ttm / sz_eq_26q3 * D("100")
true_fcfe_yield = ttm_true_fcfe_norm / sz_mv * D("100")
div_yield = div_fy25 / sz_mv * D("100")

check("sz_ev_ebitda_fy25", ev_ebitda_fy25, D("8.57"), D("0.01"))
check("sz_ev_ebitda_26h1_ann", ev_ebitda_26h1_ann, D("7.85"), D("0.01"))
check("sz_pe_headline", pe_ttm_headline, D("14.15"), D("0.01"))
check("sz_pe_kfe", pe_ttm_kfe, D("31.82"), D("0.01"))
check("sz_roe_kfe", roe_ttm_kfe, D("3.48"), D("0.01"))
check("sz_true_fcfe_yield", true_fcfe_yield, D("8.04"), D("0.01"))
check("sz_div_yield", div_yield, D("2.43"), D("0.01"))

four_ruler_bridge = {
    "ebitda_fy25_yi": q4(ebitda_fy25),
    "da_fy25_yi": q4(da_fy25),
    "da_pct_of_ebitda": q2(da_fy25 / ebitda_fy25 * D("100")),
    "int_fy25_yi": q4(int_fy25),
    "int_pct_of_ebitda": q2(int_fy25 / ebitda_fy25 * D("100")),
    "ebt_fy25_yi": q4(ebt_fy25),
    "ebt_pct_of_ebitda": q2(ebt_fy25 / ebitda_fy25 * D("100")),
    "tax_fy25_yi": q4(tax_fy25),
    "tax_pct_of_ebitda": q2(tax_fy25 / ebitda_fy25 * D("100")),
    "nonrec_fy25_yi": q4(nonrec_fy25),
    "nonrec_pct_of_ebitda": q2(nonrec_fy25 / ebitda_fy25 * D("100")),
    "kfe_fy25_yi": q4(kfe_fy25),
    "kfe_pct_of_ebitda": q2(kfe_fy25 / ebitda_fy25 * D("100")),
    "da_over_capex_fy25_x": q2(da_fy25 / capex_fy25),
    "da_over_capex_26h1_x": q2(da_26h1 / capex_26h1),
    "true_fcf_fy25_yi": q4(true_fcf_fy25),
    "true_fcf_over_kfe_fy25_x": q2(true_fcf_fy25 / kfe_fy25),
    "ttm_true_fcf_yi": q4(ttm_true_fcf),
    "ttm_true_fcfe_norm_yi": q4(ttm_true_fcfe_norm),
    "ttm_true_fcfe_over_kfe_x": q2(ttm_true_fcfe_norm / kfe_ttm),
    "discount_drivers_ch3": {
        "neg_spread_bps": "-220.31",
        "neg_spread_pretax_loss_yi": "0.7524",
        "tax_cliff_2027_ocf_drag_yi": "1.0125",
        "a116_irr_pct": "2.62",
        "a116_npv_loss_range_yi": ["-0.3860", "-0.5305"],
        "split_title_assets_yi": "71.8784",
    },
}

# =====================================================================
# 2. 10-Year Unadjusted PB Band (2016-01 to 2026-12-21) & Shareholder Migration
# =====================================================================
month_rows_path = Path("/tmp/sz_airport_ch4_peers/sz000089_month_unadj_frozen.json")
check_true("month_kline_exists", month_rows_path.exists(), str(month_rows_path))
month_rows = json.loads(month_rows_path.read_text())
check("month_rows_count", D(len(month_rows)), D("132"), D("0"))

# Statutory year-end equity (Yuan), confirmed unchanged share count 2,050,769,509 across 2016-2026
hist_eq_yuan = {
    2015: D("10224631289.64"),  # 2016AR p.6
    2016: D("10680132097.17"),  # 2016AR p.6 / 2018AR p.8
    2017: D("11169370999.11"),  # 2018AR p.8
    2018: D("11637723492.30"),  # 2018AR p.8
    2019: D("12062597294.72"),  # 2021AR p.7
    2020: D("11925087567.09"),  # 2021AR p.7
    2021: D("11889127858.38"),  # 2021AR p.7
    2022: D("10719941227.31"),  # 2024AR p.7 restated
    2023: D("11115112901.01"),  # 2024AR p.7
    2024: D("11351554963.89"),  # 2025AR p.7
    2025: D("11629147384.98"),  # 2025AR p.7
}
eq_26q3_yuan = D("12198813529.28")

pb_series = []
for r in month_rows:
    dt, _, cl = r[0], r[1], D(r[2])
    yr, mo = int(dt[:4]), int(dt[5:7])
    if yr <= 2025:
        bv = hist_eq_yuan[yr - 1] / sz_shares
    elif mo <= 9:
        bv = hist_eq_yuan[2025] / sz_shares
    else:
        bv = eq_26q3_yuan / sz_shares
    pb = cl / bv
    pb_series.append({"date": dt, "close": q2(cl), "bvps": q4(bv), "pb": pb})

check("pb_last_date_frozen", D(pb_series[-1]["close"]), D("6.59"), D("0"))
check("pb_last_val", pb_series[-1]["pb"], sz_pb_26q3, D("0.0001"))

pb_sorted = sorted([x["pb"] for x in pb_series])
n_pb = len(pb_sorted)
pb_cur = pb_series[-1]["pb"]
pb_pct_rank = D(sum(1 for v in pb_sorted if v <= pb_cur)) / D(n_pb) * D("100")
pb_min_row = min(pb_series, key=lambda x: x["pb"])
pb_max_row = max(pb_series, key=lambda x: x["pb"])

def regime_stats(y1, y2, kfe_roe_range_note):
    sub = sorted([x["pb"] for x in pb_series if y1 <= int(x["date"][:4]) <= y2])
    return {
        "period": f"{y1}-{y2}",
        "months": len(sub),
        "min": q4(sub[0]),
        "p25": q4(percentile_linear(sub, D("0.25"))),
        "median": q4(percentile_linear(sub, D("0.50"))),
        "mean": q4(sum(sub) / D(len(sub))),
        "p75": q4(percentile_linear(sub, D("0.75"))),
        "max": q4(sub[-1]),
        "kfe_roe_context": kfe_roe_range_note,
    }

# Exact historical KFE ROE (avg equity) for FY16-FY19 & FY23-FY25
hist_kfe_roe = {}
hist_kfe_yuan = {
    2016: D("548989266.14"),  # 2018AR p.7
    2017: D("638429398.62"),  # 2018AR p.7
    2018: D("624705034.64"),  # 2018AR p.7
    2019: D("619560072.18"),  # 2021AR p.7
    2020: D("11346888.73"),
    2021: D("-75487488.06"),
    2022: D("-1260189387.57"),
    2023: D("-156472428.71"),
    2024: D("354116078.15"),
    2025: D("423752378.62"),
}
for yr in range(2016, 2026):
    avg_eq = (hist_eq_yuan[yr - 1] + hist_eq_yuan[yr]) / D("2")
    hist_kfe_roe[str(yr)] = {
        "kfe_yi": q4(hist_kfe_yuan[yr] / YI),
        "avg_eq_yi": q4(avg_eq / YI),
        "kfe_roe_pct": q2(hist_kfe_yuan[yr] / avg_eq * D("100")),
    }
check("fy19_kfe_roe", D(hist_kfe_roe["2019"]["kfe_roe_pct"]), D("5.23"), D("0.02"))
check("fy17_kfe_roe", D(hist_kfe_roe["2017"]["kfe_roe_pct"]), D("5.84"), D("0.02"))

pb_band = {
    "sample": "2016-01 to 2026-12-21 (unadjusted month-end close / point-in-time statutory BVPS)",
    "n_months": n_pb,
    "min": q4(pb_sorted[0]),
    "min_date": pb_min_row["date"],
    "p10": q4(percentile_linear(pb_sorted, D("0.10"))),
    "p25": q4(percentile_linear(pb_sorted, D("0.25"))),
    "median": q4(percentile_linear(pb_sorted, D("0.50"))),
    "mean": q4(sum(pb_sorted) / D(n_pb)),
    "p75": q4(percentile_linear(pb_sorted, D("0.75"))),
    "p90": q4(percentile_linear(pb_sorted, D("0.90"))),
    "max": q4(pb_sorted[-1]),
    "max_date": pb_max_row["date"],
    "current_pb": q4(pb_cur),
    "current_pct_rank": q2(pb_pct_rank),
    "regimes": [
        regime_stats(2016, 2019, "疫前高ROE平台：5.23%–5.84%（轻租赁旧准则）"),
        regime_stats(2020, 2022, "疫情亏损与新租赁准则切入期：-11.17%–+0.10%"),
        regime_stats(2023, 2026, "疫后重租赁低ROE期：-1.44%–+3.69%（TTM 3.48%）"),
    ],
    "annual_kfe_roe": hist_kfe_roe,
    "share_count_constant_check": True,
}

# Shareholder migration (25AR p.67, 26H1 p.40, 26Q3 p.4)
group_shares = D("1168295532")
free_float_shares = sz_shares - group_shares
individuals_26q3 = {
    "柴长茂": D("58241084"),
    "张林兵": D("21302100"),
    "李泽": D("18371200"),
    "应洁": D("11606700"),
    "陈慧民": D("7791824"),
}
ind_sum = sum(individuals_26q3.values())
ind_pct_total = ind_sum / sz_shares * D("100")
ind_pct_float = ind_sum / free_float_shares * D("100")
check("ind_5_sum_shares", ind_sum, D("117312908"), D("0"))
check("ind_5_pct_total", ind_pct_total, D("5.72"), D("0.02"))
check("ind_5_pct_float", ind_pct_float, D("13.29"), D("0.05"))

northbound_25ye = D("45300592")
northbound_26h1 = D("23079418")
northbound_26q3 = D("27203068")
shareholder_migration = {
    "holder_count": {"25YE": 56795, "26H1": 54180, "26Q3": 54960},
    "group_pct": q2(group_shares / sz_shares * D("100")),
    "free_float_pct": q2(free_float_shares / sz_shares * D("100")),
    "northbound_pct": {
        "25YE": q2(northbound_25ye / sz_shares * D("100")),
        "26H1": q2(northbound_26h1 / sz_shares * D("100")),
        "26Q3": q2(northbound_26q3 / sz_shares * D("100")),
        "delta_25ye_to_26q3_pct": q2((northbound_26q3 - northbound_25ye) / northbound_25ye * D("100")),
    },
    "exited_top10_in_26q3": [
        "基本养老保险基金一零零三组合（26H1: 1.14% / 2,345.76万股 → 26Q3 退出前十）",
        "阿布达比投资局-自有资金（26H1: 0.88% / 1,814.83万股 → 26Q3 退出前十）",
        "汇金资管计划（25YE: 0.63% → 26H1 退出前十）",
    ],
    "new_inst_in_26q3": "华夏基金-新华人寿分红高股息策略单一资管计划（0.40% / 829.79万股）",
    "top10_individuals_26q3": {k: str(v) for k, v in individuals_26q3.items()},
    "top10_individuals_sum_shares": str(ind_sum),
    "top10_individuals_pct_total": q2(ind_pct_total),
    "top10_individuals_pct_free_float": q2(ind_pct_float),
    "chai_25ye_to_26q3_add_pct": q2((D("58241084") - D("26000000")) / D("26000000") * D("100")),
}

# =====================================================================
# 3. 10-Airport Global Cross-Comparison (Frozen 2026-12-21 close & CFETS FX)
# =====================================================================
# All monetary fields standardized to CNY 亿元 (100M RMB)

def calc_a_hk_peer(cfg):
    fx = FX[cfg["ccy"]]
    mv_yi = cfg["price"] * cfg["shares"] * fx / YI
    eq_yi = cfg["eq_parent_yi"]
    min_yi = cfg["minority_yi"]
    broad_cash = cfg["broad_cash_yi"]
    fin_debt = cfg["fin_debt_yi"]
    lease_debt = cfg["lease_debt_yi"]
    tot_debt = fin_debt + lease_debt
    net_debt_full = tot_debt - broad_cash
    net_debt_fin = fin_debt - broad_cash
    ev_full = mv_yi + min_yi + net_debt_full
    ev_fin = mv_yi + min_yi + net_debt_fin
    pb = mv_yi / eq_yi
    pe_ttm_head = (mv_yi / cfg["np_ttm_yi"]) if cfg["np_ttm_yi"] > 0 else None
    pe_ttm_kfe = (mv_yi / cfg["kfe_ttm_yi"]) if (cfg.get("kfe_ttm_yi") is not None and cfg["kfe_ttm_yi"] > 0) else None
    roe_ttm = (cfg["kfe_ttm_yi"] if cfg.get("kfe_ttm_yi") is not None else cfg["np_ttm_yi"]) / eq_yi * D("100")
    ebitda = cfg["ebitda_fy25_yi"]
    ev_ebitda = ev_full / ebitda if ebitda > 0 else None
    net_debt_ebitda = net_debt_full / ebitda if ebitda > 0 else None
    true_fcf_yi = cfg["ocf_fy25_yi"] - cfg["capex_fy25_yi"] - cfg["lease_cf_fy25_yi"]
    true_fcf_yield = true_fcf_yi / mv_yi * D("100")
    div_yield = cfg["div_fy25_yi"] / mv_yi * D("100")
    ev_per_pax = ev_full * YI / (cfg["pax_wan"] * WAN)
    ev_per_cargo_wan_t = ev_full * WAN / (cfg["cargo_wan_t"] * WAN)  # 万元/吨 = 亿元/万吨 * 10000
    return {
        "code": cfg["code"],
        "name": cfg["name"],
        "market": cfg["market"],
        "ccy": cfg["ccy"],
        "close_20261221": str(cfg["price"]),
        "shares": str(cfg["shares"]),
        "mv_cny_yi": q2(mv_yi),
        "eq_parent_cny_yi": q2(eq_yi),
        "minority_cny_yi": q2(min_yi),
        "broad_cash_cny_yi": q2(broad_cash),
        "fin_debt_cny_yi": q2(fin_debt),
        "lease_debt_cny_yi": q2(lease_debt),
        "net_debt_full_cny_yi": q2(net_debt_full),
        "net_cash_fin_cny_yi": q2(-net_debt_fin),
        "ev_full_cny_yi": q2(ev_full),
        "ev_fin_cny_yi": q2(ev_fin),
        "pb": q2(pb),
        "np_ttm_cny_yi": q2(cfg["np_ttm_yi"]),
        "kfe_ttm_cny_yi": q2(cfg["kfe_ttm_yi"]) if cfg.get("kfe_ttm_yi") is not None else None,
        "pe_ttm_head": q2(pe_ttm_head) if pe_ttm_head is not None else "亏损",
        "pe_ttm_kfe": q2(pe_ttm_kfe) if pe_ttm_kfe is not None else ("亏损" if cfg.get("kfe_ttm_yi") is not None else "不适用"),
        "roe_ttm_pct": q2(roe_ttm),
        "ebitda_fy25_cny_yi": q2(ebitda),
        "ev_full_ebitda_x": q2(ev_ebitda) if ev_ebitda is not None else "N/A",
        "net_debt_ebitda_x": q2(net_debt_ebitda) if net_debt_ebitda is not None else "N/A",
        "true_fcf_fy25_cny_yi": q2(true_fcf_yi),
        "true_fcf_yield_pct": q2(true_fcf_yield),
        "div_fy25_cny_yi": q2(cfg["div_fy25_yi"]),
        "div_yield_pct": q2(div_yield),
        "pax_wan": q2(cfg["pax_wan"]),
        "intl_pax_pct": cfg["intl_pax_pct"],
        "cargo_wan_t": q2(cfg["cargo_wan_t"]),
        "ev_per_pax_cny": q2(ev_per_pax),
        "ev_per_cargo_wan_t_cny": q2(ev_per_cargo_wan_t),
        "period_tag": cfg["period_tag"],
        "note": cfg["note"],
    }

# --- 1) 深圳机场 000089.SZ ---
p_sz = calc_a_hk_peer({
    "code": "000089.SZ", "name": "深圳机场", "market": "A", "ccy": "CNY",
    "price": D("6.59"), "shares": sz_shares,
    "eq_parent_yi": sz_eq_26q3, "minority_yi": sz_min_eq_26q3,
    "broad_cash_yi": sz_broad_cash, "fin_debt_yi": sz_debt_fin, "lease_debt_yi": sz_lease_tot,
    "np_ttm_yi": np_ttm, "kfe_ttm_yi": kfe_ttm,
    "ebitda_fy25_yi": ebitda_fy25,
    "ocf_fy25_yi": ocf_fy25, "capex_fy25_yi": capex_fy25, "lease_cf_fy25_yi": lease_cf_fy25,
    "div_fy25_yi": div_fy25,
    "pax_wan": D("6648.52"), "intl_pax_pct": "9.54%", "cargo_wan_t": D("205.08"),
    "period_tag": "BS/TTM: 26Q3; EBITDA/FCF: FY25",
    "note": "含 T1 土地整备+快件并表非经 5.30 亿；68.52 亿关联租赁债 + 34.15 亿转贷债",
})

# --- 2) 上海机场 600009.SH ---
# 26Q3 BS: cash 156.3875 + trading 6.5341 = 162.9216; short debt 0.0704; lt debt/bonds/other curr bonds = 0; curr NCL 10.1486 (lease only per 26H1 note 43) + lease NC 179.0094 = 189.1580
# TTM: rev = 133.4619 + 100.6241 - 97.1393; np = 21.1678 + 18.6382 - 16.3401; kfe = 20.5430 + 17.4206 - 16.0906
# FY25 EBITDA = ebt 30.1999 + int 6.7204 + da (15.5351 + 11.5388 + 1.2118 + 0.6938 = 28.9795) = 65.8998 (disposal+FV = 0.2293 tiny)
sh_da = (D("1553513937.26") + D("1153875997.40") + D("121178153.43") + D("69377244.47")) / YI
sh_ebitda = (D("3019986074.44") + D("672039123.81")) / YI + sh_da
sh_np_ttm = (D("2116775136.25") + D("1863824714.41") - D("1634013984.49")) / YI
sh_kfe_ttm = (D("2054295543.14") + D("1742063221.85") - D("1609064473.54")) / YI
check("sh_da_yi", sh_da, D("28.9795"), D("0.001"))
check("sh_np_ttm_yi", sh_np_ttm, D("23.4659"), D("0.001"))
check("sh_kfe_ttm_yi", sh_kfe_ttm, D("21.8729"), D("0.001"))

p_sh = calc_a_hk_peer({
    "code": "600009.SH", "name": "上海机场", "market": "A", "ccy": "CNY",
    "price": D("24.45"), "shares": D("2488313040"),
    "eq_parent_yi": D("43109298894.64") / YI, "minority_yi": D("1909321998.41") / YI,
    "broad_cash_yi": (D("15638751897.13") + D("653409826.99")) / YI,
    "fin_debt_yi": D("7042256.41") / YI,
    "lease_debt_yi": (D("1014855730.35") + D("17900938496.19")) / YI,
    "np_ttm_yi": sh_np_ttm, "kfe_ttm_yi": sh_kfe_ttm,
    "ebitda_fy25_yi": sh_ebitda,
    "ocf_fy25_yi": D("5981731896.44") / YI,
    "capex_fy25_yi": D("1306646770.05") / YI,
    "lease_cf_fy25_yi": D("1902339578.44") / YI,
    "div_fy25_yi": D("1169474626.83") / YI,
    "pax_wan": D("13514.55"), "intl_pax_pct": "30.63%", "cargo_wan_t": D("453.72"),
    "period_tag": "BS/TTM: 26Q3; EBITDA/FCF: FY25",
    "note": "含 189.16 亿租赁负债；未扣 1.52 亿库存股；25AR 短期应付债券 20.12 亿已于 26Q3 偿还",
})

# --- 3) 白云机场 600004.SH ---
# 26Q3 BS: cash 73.6904 (ex restricted 0.1848 per 25AR p.110? Use 73.6904-0.1848=73.5056 or report gross 73.6904 + note 0.1848 restricted)
# Strictly deduct 25AR restricted 0.1848 = 73.5056 + trading 11.0009 = 84.5065
# fin debt = 0; lease debt = 3.3078 (all lease per 26H1 note 43) + 12.2108 = 15.5186
# FY25 EBITDA adjusted: ebt 19.7623 + int 0.9577 + da (12.7392+2.7751+0.6217+0.0371=16.1731) - asset_disp 3.7858 = 33.1072!
by_da = (D("1273924340.59") + D("277510053.75") + D("62168424.05") + D("3706879.16")) / YI
by_ebitda_adj = (D("1976230388.23") + D("95765240.19") - D("378584335.83")) / YI + by_da
by_np_ttm = (D("1468348737.38") + D("690747668.92") - D("1095810320.33")) / YI
by_kfe_ttm = (D("958700637.88") + D("667365174.12") - D("855337481.64")) / YI
check("by_da_yi", by_da, D("16.1731"), D("0.001"))
check("by_np_ttm_yi", by_np_ttm, D("10.6329"), D("0.001"))
check("by_kfe_ttm_yi", by_kfe_ttm, D("7.7073"), D("0.001"))
check("by_ebitda_adj_yi", by_ebitda_adj, D("33.1072"), D("0.001"))

p_by = calc_a_hk_peer({
    "code": "600004.SH", "name": "白云机场", "market": "A", "ccy": "CNY",
    "price": D("8.14"), "shares": D("2577244598"),
    "eq_parent_yi": D("20966144942.60") / YI, "minority_yi": D("318189248.29") / YI,
    "broad_cash_yi": (D("7369039847.89") - D("18476941.50") + D("1100087718.00")) / YI,
    "fin_debt_yi": D("0"),
    "lease_debt_yi": (D("330783620.98") + D("1221079874.17")) / YI,
    "np_ttm_yi": by_np_ttm, "kfe_ttm_yi": by_kfe_ttm,
    "ebitda_fy25_yi": by_ebitda_adj,
    "ocf_fy25_yi": D("3074788371.68") / YI,
    "capex_fy25_yi": D("737422743.94") / YI,
    "lease_cf_fy25_yi": D("476733959.23") / YI,
    "div_fy25_yi": D("734514710.43") / YI,
    "pax_wan": D("8358.30"), "intl_pax_pct": "20.87%", "cargo_wan_t": D("243.92"),
    "period_tag": "BS/TTM: 26Q3; EBITDA/FCF: FY25",
    "note": "全口径净现金 68.99 亿！EBITDA 已剔 FY25 资产处置收益 3.79 亿（未调为 36.89 亿）；注：未入表三期T3折旧/租金待后续观察",
})

# --- 4) 厦门空港 600897.SH ---
# CRITICAL FIX (avoid double subtraction of 兆翔科技 under common control restatement!):
# 25AR is pre-restatement; 26Q3 discloses BOTH restated 9M25 and pre-restatement 9M25 (rev 15.2293 / np 3.8427 / kfe 3.3355)!
# TTM_bridge = (25AR_orig - 9M25_orig) + 9M26_merged
xm_np_ttm = (D("518338168.15") - D("384273983.94") + D("400488134.33")) / YI
xm_kfe_ttm = (D("469706487.51") - D("333548864.65") + D("354630914.07")) / YI
xm_da = (D("168879566.96") + D("60120828.93") + D("9788195.97") + D("11358436.08")) / YI
xm_ebitda = (D("752622583.01") + D("3738337.53")) / YI + xm_da
check("xm_da_yi", xm_da, D("2.5015"), D("0.001"))
check("xm_ebitda_yi", xm_ebitda, D("10.0651"), D("0.001"))
check("xm_np_ttm_yi", xm_np_ttm, D("5.3455"), D("0.001"))
check("xm_kfe_ttm_yi", xm_kfe_ttm, D("4.9079"), D("0.001"))

p_xm = calc_a_hk_peer({
    "code": "600897.SH", "name": "厦门空港", "market": "A", "ccy": "CNY",
    "price": D("14.14"), "shares": D("416934000"),
    "eq_parent_yi": D("4309524051.66") / YI, "minority_yi": D("383900595.90") / YI,
    "broad_cash_yi": (D("647136399.55") + D("2225359972.79")) / YI,
    "fin_debt_yi": (D("207300000.00") + D("1050000.00")) / YI,
    "lease_debt_yi": (D("21465644.83") + D("4992809.65")) / YI,
    "np_ttm_yi": xm_np_ttm, "kfe_ttm_yi": xm_kfe_ttm,
    "ebitda_fy25_yi": xm_ebitda,
    "ocf_fy25_yi": D("800327354.52") / YI,
    "capex_fy25_yi": D("74783278.12") / YI,
    "lease_cf_fy25_yi": D("54047942.50") / YI,
    "div_fy25_yi": D("158434920.00") / YI,
    "pax_wan": D("2919.37"), "intl_pax_pct": "14.38%", "cargo_wan_t": D("37.72"),
    "period_tag": "BS/TTM: 26Q3(同控过渡); EBITDA/FCF: FY25(原)",
    "note": "⚠️ 高崎机场计划 2026 年底翔安投用后同步关闭！拟按“专业化经营+买+租”参与翔安；TTM 用 25Q4(原)+9M26(并表兆翔)",
})

# --- 5) 海南机场 600515.SH ---
# 26Q3 BS: cash 27.8133 + trading 11.2703 = 39.0835; fin debt = ST 16.1903 + curr NCL 26.3664 (approx LT debt current) + LT 176.8017 + bonds 20.0225 = 239.3809; lease NC 7.2011 (note: 26H1 jumped due to lease of Meilan)
hn_da = (D("519113095.45") + D("122667786.78") + D("39865576.08") + D("4217560.26")) / YI
hn_ebitda = (D("203216000.67") + D("584618880.94")) / YI + hn_da
hn_np_ttm = (D("218564398.53") - D("13840160.51") - D("64350995.42")) / YI
hn_kfe_ttm = (D("-302978217.79") - D("113057521.11") - D("-49206042.11")) / YI
check("hn_da_yi", hn_da, D("6.8586"), D("0.001"))
check("hn_np_ttm_yi", hn_np_ttm, D("1.4037"), D("0.001"))
check("hn_kfe_ttm_yi", hn_kfe_ttm, D("-3.6683"), D("0.001"))

p_hn = calc_a_hk_peer({
    "code": "600515.SH", "name": "海南机场", "market": "A", "ccy": "CNY",
    "price": D("2.35"), "shares": D("11425309602"),
    "eq_parent_yi": D("24299261155.11") / YI, "minority_yi": D("2895259370.67") / YI,
    "broad_cash_yi": (D("2781325180.99") + D("1127026739.93")) / YI,
    "fin_debt_yi": (D("1619032780.52") + D("2636636118.50") + D("17680173219.04") + D("2002251866.52")) / YI,
    "lease_debt_yi": D("720109289.84") / YI,
    "np_ttm_yi": hn_np_ttm, "kfe_ttm_yi": hn_kfe_ttm,
    "ebitda_fy25_yi": hn_ebitda,
    "ocf_fy25_yi": D("110732369.68") / YI,
    "capex_fy25_yi": D("521482584.11") / YI,
    "lease_cf_fy25_yi": D("186718325.92") / YI,
    "div_fy25_yi": D("57126548.01") / YI,
    "pax_wan": D("5000.00"), "intl_pax_pct": "4.93%", "cargo_wan_t": D("33.60"),
    "period_tag": "BS/TTM: 26Q3; EBITDA/FCF: FY25",
    "note": "⚠️ 混合地产股（存货+投房 271 亿占总资产 44.7%），扣非持续亏损，25AR 岛内三场旅客“首破 5,000 万”（取锚）",
})

# --- 6) 北京首都机场股份 00694.HK ---
# 26H1 BS (RMB thousand -> 亿): equity 128.8010, cash 19.1756, ST borrowings 53.1964 + ST CP 20.0171 + curr LT 0.1172 + curr bonds 15.3725 + LT 11.8322 = 100.5354, lease curr 2.0198 + NC 4.5994 = 6.6192
bj_np_ttm = (D("-630037000") + D("16772000") - D("-163861000")) / YI
bj_ebitda = (D("-509099000") + D("282420000") + D("1554199000")) / YI
check("bj_np_ttm_yi", bj_np_ttm, D("-4.4940"), D("0.001"))
check("bj_ebitda_yi", bj_ebitda, D("13.2752"), D("0.001"))

p_bj = calc_a_hk_peer({
    "code": "00694.HK", "name": "首都机场股份", "market": "HK", "ccy": "HKD",
    "price": D("1.265"), "shares": D("4579178977"),
    "eq_parent_yi": D("12880103000") / YI, "minority_yi": D("0"),
    "broad_cash_yi": D("1917562000") / YI,
    "fin_debt_yi": (D("5319639000") + D("2001712000") + D("11720000") + D("1537252000") + D("1183218000")) / YI,
    "lease_debt_yi": (D("201981000") + D("459940000")) / YI,
    "np_ttm_yi": bj_np_ttm, "kfe_ttm_yi": None,
    "ebitda_fy25_yi": bj_ebitda,
    "ocf_fy25_yi": D("1606950000") / YI,
    "capex_fy25_yi": D("554251000") / YI,
    "lease_cf_fy25_yi": D("172827000") / YI,
    "div_fy25_yi": D("0"),
    "pax_wan": D("7074.27"), "intl_pax_pct": "未单拆", "cargo_wan_t": D("155.09"),
    "period_tag": "BS/TTM: 26H1; EBITDA/FCF: FY25",
    "note": "港股半年报制；市值按总股本 45.79 亿股（内资+H股）计；100.54 亿金融债压顶，连续亏损破净至 0.39× PB",
})

# --- 7) 美兰空港 00357.HK ---
# 26H1 BS (RMB Yuan -> 亿): eq_parent 37.5777, minority 0.0354, cash 5.4402, ST 6.5043 + LT 25.7219 + curr LT 2.06 + curr sale-leaseback 0.78 + LT payables (sale-leaseback) 5.7725 = 40.8387 (matches MD&A total borrowings 40.91亿!)
# Lease liabilities = curr 5.05 + NC 7.0639 = 12.1139
# FY25 EBITDA reported in 5Y summary = 7.1320 (check: ebt -2.6200 + int 1.0824 + da (0.5005+2.6971+5.2490+0.2112+0.0119=8.6696) = 7.1320 EXACT!!)
ml_da = (D("50051911") + D("269711102") + D("524895525") + D("21118525") + D("1188407")) / YI
ml_ebitda = (D("-261999158") + D("108235589")) / YI + ml_da
ml_np_ttm = (D("-278997189") + D("-66878622") - D("-70202444")) / YI
check("ml_ebitda_matches_5y_summary", ml_ebitda, D("7.1320"), D("0.002"))
check("ml_np_ttm_yi", ml_np_ttm, D("-2.7567"), D("0.001"))

p_ml = calc_a_hk_peer({
    "code": "00357.HK", "name": "美兰空港", "market": "HK", "ccy": "HKD",
    "price": D("3.320"), "shares": D("473213000"),
    "eq_parent_yi": D("3757768900") / YI, "minority_yi": D("3541226") / YI,
    "broad_cash_yi": D("544022043") / YI,
    "fin_debt_yi": D("4090891990") / YI,  # 26H1 MD&A exact total borrowings incl sale-leaseback
    "lease_debt_yi": (D("505000000") + D("706388004")) / YI,
    "np_ttm_yi": ml_np_ttm, "kfe_ttm_yi": None,
    "ebitda_fy25_yi": ml_ebitda,
    "ocf_fy25_yi": D("438017072") / YI,
    "capex_fy25_yi": D("99933987") / YI,
    "lease_cf_fy25_yi": D("823529659") / YI,
    "div_fy25_yi": D("0"),
    "pax_wan": D("2685.11"), "intl_pax_pct": "5.70%", "cargo_wan_t": D("21.58"),
    "period_tag": "BS/TTM: 26H1; EBITDA/FCF: FY25",
    "note": "港股半年报制；市值按总股本 4.73 亿股计；25年租赁总流出 8.24 亿致 True FCF 为 -4.85 亿，26H1 新租约再推升租赁负债至 12.11 亿",
})

# --- 8-10) Overseas Mature Hub Anchors (FY25 / FY26 official disclosures + 2026-12-21 price & CFETS FX) ---
def calc_overseas(cfg):
    fx = FX[cfg["ccy"]]
    mv_local_m = cfg["price"] * cfg["shares_m"]
    mv_cny_yi = mv_local_m * BAIW * fx / YI
    eq_cny_yi = cfg["eq_local_m"] * BAIW * fx / YI
    nd_cny_yi = cfg["net_debt_local_m"] * BAIW * fx / YI
    min_cny_yi = cfg.get("min_local_m", D("0")) * BAIW * fx / YI
    ev_cny_yi = mv_cny_yi + min_cny_yi + nd_cny_yi
    ebitda_cny_yi = cfg["ebitda_local_m"] * BAIW * fx / YI
    np_cny_yi = cfg["np_local_m"] * BAIW * fx / YI
    fcf_cny_yi = cfg["fcf_local_m"] * BAIW * fx / YI
    div_cny_yi = cfg["div_local_m"] * BAIW * fx / YI
    return {
        "code": cfg["code"],
        "name": cfg["name"],
        "market": cfg["market"],
        "ccy": cfg["ccy"],
        "close_20261221": str(cfg["price"]),
        "shares": str(int(cfg["shares_m"] * BAIW)),
        "mv_local_m": q2(mv_local_m),
        "mv_cny_yi": q2(mv_cny_yi),
        "eq_parent_cny_yi": q2(eq_cny_yi),
        "minority_cny_yi": q2(min_cny_yi),
        "broad_cash_cny_yi": "N/D",
        "fin_debt_cny_yi": "N/D",
        "lease_debt_cny_yi": "N/D",
        "net_debt_full_cny_yi": q2(nd_cny_yi),
        "net_cash_fin_cny_yi": "N/D",
        "ev_full_cny_yi": q2(ev_cny_yi),
        "ev_fin_cny_yi": "N/D",
        "pb": q2(mv_cny_yi / eq_cny_yi),
        "np_ttm_cny_yi": q2(np_cny_yi),
        "kfe_ttm_cny_yi": None,
        "pe_ttm_head": q2(mv_cny_yi / np_cny_yi),
        "pe_ttm_kfe": "不适用",
        "roe_ttm_pct": q2(np_cny_yi / eq_cny_yi * D("100")),
        "ebitda_fy25_cny_yi": q2(ebitda_cny_yi),
        "ev_full_ebitda_x": q2(ev_cny_yi / ebitda_cny_yi),
        "net_debt_ebitda_x": q2(nd_cny_yi / ebitda_cny_yi),
        "true_fcf_fy25_cny_yi": q2(fcf_cny_yi),
        "true_fcf_yield_pct": q2(fcf_cny_yi / mv_cny_yi * D("100")),
        "div_fy25_cny_yi": q2(div_cny_yi),
        "div_yield_pct": q2(div_cny_yi / mv_cny_yi * D("100")),
        "pax_wan": q2(cfg["pax_wan"]),
        "intl_pax_pct": cfg["intl_pax_pct"],
        "cargo_wan_t": q2(cfg["cargo_wan_t"]),
        "ev_per_pax_cny": q2(ev_cny_yi * YI / (cfg["pax_wan"] * WAN)),
        "ev_per_cargo_wan_t_cny": q2(ev_cny_yi * WAN / (cfg["cargo_wan_t"] * WAN)),
        "period_tag": cfg["period_tag"],
        "note": cfg["note"],
    }

p_aena = calc_overseas({
    "code": "AENA.MC", "name": "Aena（西班牙）", "market": "ES", "ccy": "EUR",
    "price": D("28.22"), "shares_m": D("1500.0"),
    "eq_local_m": D("9210.0"), "net_debt_local_m": D("5509.0"),
    "ebitda_local_m": D("3785.0"), "np_local_m": D("2136.7"),
    "fcf_local_m": D("2067.2"),  # OCF 2787.5 - Capex 720.3
    "div_local_m": D("1635.0"),  # 1.09 EUR/share * 1,500M
    "pax_wan": D("38480.0"), "intl_pax_pct": "全球网络", "cargo_wan_t": D("153.39"),
    "period_tag": "FY25（截至 2025-12-31）",
    "note": "全球最大上市机场集团（2025 拆股 1 拆 10 后 15 亿股），EBITDA 率 59.3%、ROE 23.2%、派息率 80%",
})

p_fra = calc_overseas({
    "code": "FRA.DE", "name": "Fraport（法兰克福）", "market": "DE", "ccy": "EUR",
    "price": D("63.20"), "shares_m": D("92.468704"),
    "eq_local_m": D("5183.2"), "min_local_m": D("336.8"), "net_debt_local_m": D("8190.5"),
    "ebitda_local_m": D("1436.9"), "np_local_m": D("468.1"),
    "fcf_local_m": D("24.4"),
    "div_local_m": D("92.4687"),  # 1.00 EUR/share
    "pax_wan": D("18370.0"), "intl_pax_pct": "全球组合", "cargo_wan_t": D("210.0"),
    "period_tag": "FY25（截至 2025-12-31）",
    "note": "欧洲货运枢纽+重基建周期锚，Net Debt/EBITDA 达 5.70×，FY25 FCF 首次转正（€24.4M）",
})

p_aia = calc_overseas({
    "code": "AIA.NZ", "name": "奥克兰机场", "market": "NZ", "ccy": "NZD",
    "price": D("9.24"), "shares_m": D("1704.603694"),
    "eq_local_m": D("10840.4"), "net_debt_local_m": D("2714.0"),  # Drawn debt 2,769M - Cash 55M
    "ebitda_local_m": D("724.2"), "np_local_m": D("309.0"),  # Underlying profit after tax
    "fcf_local_m": D("-564.1"),  # OCF 503.4 - Capex 1067.5 (mega transformation cycle)
    "div_local_m": D("224.9"),
    "pax_wan": D("1904.0"), "intl_pax_pct": "54.99%", "cargo_wan_t": D("17.39"),
    "period_tag": "FY26（截至 2026-06-30）",
    "note": "监管公用事业+大型扩建 Capex 周期锚（FY26 Capex NZ$1.07B）；净利取 Underlying NZ$309.0M（表观含重估 NZ$334.7M）",
})

peers_10 = [p_sz, p_sh, p_by, p_xm, p_hn, p_bj, p_ml, p_aena, p_fra, p_aia]
check("peers_count_is_10", D(len(peers_10)), D("10"), D("0"))

# Relative checks for narrative highlights
check_true("by_cheaper_than_sz_on_ev_ebitda", D(p_by["ev_full_ebitda_x"]) < D(p_sz["ev_full_ebitda_x"]), f"{p_by['ev_full_ebitda_x']} vs {p_sz['ev_full_ebitda_x']}")
check_true("sz_cheaper_than_sh_on_ev_ebitda", D(p_sz["ev_full_ebitda_x"]) < D(p_sh["ev_full_ebitda_x"]), f"{p_sz['ev_full_ebitda_x']} vs {p_sh['ev_full_ebitda_x']}")
check_true("sz_ev_pax_higher_than_by", D(p_sz["ev_per_pax_cny"]) > D(p_by["ev_per_pax_cny"]), f"{p_sz['ev_per_pax_cny']} vs {p_by['ev_per_pax_cny']}")

# =====================================================================
# 4. Reverse Valuation: PB-ROE, Two-Stage Reverse DCF, Anti-Double-Count SOTP, Dream Options
# =====================================================================
# 4.1 PB-ROE Matrix (PB = 1.1079x)
pb_roe_matrix = {}
for ke in [D("0.075"), D("0.085"), D("0.095"), D("0.105")]:
    row = {}
    for g in [D("0.00"), D("0.01"), D("0.02"), D("0.03")]:
        imp_roe = g + sz_pb_26q3 * (ke - g)
        row[f"g_{int(g*100)}pct"] = q2(imp_roe * D("100"))
    pb_roe_matrix[f"ke_{q2(ke*100)}pct"] = row

# Check PB-ROE sanity: Ke=8.5%, g=0% -> 1.1079 * 8.5% = 9.42%
check("pb_roe_ke8_5_g0", D(pb_roe_matrix["ke_8.50pct"]["g_0pct"]), D("9.42"), D("0.02"))

# Adjusted PB after Ch3 impairment & idle-cash inefficiency haircut
adj_pb_rows = [
    ("账面静态（26Q3）", D("0"), D("0")),
    ("中度减值（快件/双流/远致）", D("2.0994"), D("0")),
    ("重度减值（+轨道预留50%）", D("3.4846"), D("0")),
    ("负利差现金池折价（59.20亿×20%）", D("0"), D("59.2030") * D("0.20")),
    ("中度减值 + 现金池20%治理折价", D("2.0994"), D("59.2030") * D("0.20")),
    ("重度减值 + 现金池30%治理折价", D("3.4846"), D("59.2030") * D("0.30")),
]
adj_pb_table = []
for label, imp, c_disc in adj_pb_rows:
    adj_eq = sz_eq_26q3 - imp - c_disc
    adj_pb_table.append({
        "scenario": label,
        "impairment_yi": q4(imp),
        "cash_discount_yi": q4(c_disc),
        "adj_equity_yi": q2(adj_eq),
        "adj_bvps": q4(adj_eq * YI / sz_shares),
        "adj_pb": q4(sz_mv / adj_eq),
    })

# 4.2 Two-Stage Reverse DCF (10y explicit + terminal g) matching MV = 135.1457 亿
fcfe_bases = {
    "A_TTM_pre_tax_cliff": D("10.8681"),          # Ch3 TTM steady-state True FCFE (pre-debt-repay, pre-tax-cliff)
    "B_post_tax_cliff_capex5": D("10.8681") - D("1.0125") - (D("5.0000") - D("4.1520")),  # 9.0076 亿
    "B2_post_tax_cliff_capex5_5": D("10.8681") - D("1.0125") - (D("5.5000") - D("4.1520")), # 8.5076 亿
    "C_stress_rwy_or_cargo_drag": D("6.5076"),    # B2 minus 2.0 亿 post-tax drag
}
check("rdcf_base_b", fcfe_bases["B_post_tax_cliff_capex5"], D("9.0076"), D("0.001"))
check("rdcf_base_b2", fcfe_bases["B2_post_tax_cliff_capex5_5"], D("8.5076"), D("0.001"))

rdcf_results = {}
for bk, f0 in fcfe_bases.items():
    res = {}
    for ke in [D("0.075"), D("0.085"), D("0.095"), D("0.105")]:
        row = {}
        for g_t in [D("0.00"), D("0.01"), D("0.02")]:
            cagr = solve_implied_cagr(sz_mv, f0, ke, g_t, 10)
            row[f"g_{int(g_t*100)}pct"] = q2(cagr * D("100"))
        res[f"ke_{q2(ke*100)}pct"] = row
    rdcf_results[bk] = {"fcfe0_yi": q4(f0), "implied_10y_cagr_pct": res}

# Single-stage perpetual check: Implied steady-state True FCFE = MV * (Ke - g) / (1 + g)
single_stage_implied = {}
for ke in [D("0.075"), D("0.085"), D("0.095"), D("0.105")]:
    row = {}
    for g_t in [D("0.00"), D("0.01"), D("0.02")]:
        imp_f = sz_mv * (ke - g_t) / (D("1") + g_t)
        row[f"g_{int(g_t*100)}pct"] = q2(imp_f)
    single_stage_implied[f"ke_{q2(ke*100)}pct"] = row

# 4.3 Anti-Double-Count Dual-Method SOTP (Core Existing Assets ONLY, NO dream options!)
# Method 1 (Primary): POST-LEASE earnings/cash basis -> bridge ONLY with pure financial net cash (+25.0525 亿), NEVER deduct lease debt 68.5240 again!
#   Non-aero post-tax profits (FY25 anchors):
#     - Commercial leasing & duty-free: OP 3.2259 * 75% = 2.4194 亿
#     - Advertising (JCDecaux post-downgrade floor): 3.6100 * 99.25% * 75% = 2.6872 亿
#     - Aviation logistics (total attr NP incl 50% ICCS, Ch2): FY25 2.5956 亿 (bear stressed 1.85 / base 2.30 / bull 2.60)
#   Aviation core (post-lease! FY25 OP = -2.2368 亿, tax-adj = -1.6776 亿):
#     Wait: Aviation segment carries ~8.5 亿 D&A (core fixed/ROU). Its post-lease cash earnings ~ positive,
#     or strictly under accounting OP it's a drag (-1.68 亿/yr post-tax) while covering group unallocated overhead.
#     To keep SOTP crystal clear and strictly non-double-counted:
#     Method 1 values the 4 existing segments on post-lease steady-state Net Cash Earnings (NOPAT + excess D&A - maint Capex)
#     OR strictly Earnings-multiple basis with aviation core drag:
#     Check: FY25 post-tax OP sum = (-2.2368 + 3.2259 + 3.6938 + 1.8714) * 0.75 = 6.5543 * 0.75 = 4.9157 亿.
#     Adding ICCS (0.8078 亿) - unallocated fin net debt interest (1.35*0.75 = 1.01) ≈ 4.71 亿 (near FY25 KFE 4.24 亿!).
#     And in cash-flow terms, post-lease maintenance True FCFE of existing assets = ~8.51-9.73 亿 (before growth Capex & tax cliff).
#     Let's present:
#       (a) SOTP Main (Post-lease earnings + cash-flow floor of Aviation core, NO lease debt deduction!)
#       (b) SOTP Cross-check (Pre-lease EV/EBITDA full-entity multiple minus full net debt 43.4715 & minority 0.9883)

comm_np_fy25 = D("3.2259") * D("0.75")  # 2.4194
ads_np_floor = D("3.6100") * D("0.9925") * D("0.75")  # 2.6872
log_np_fy25 = D("2.5956")  # Ch2 exact (incl 50% ICCS)
av_op_fy25 = D("-2.2368")
av_da_minus_capex_est = D("5.00")  # Note: strictly check against FY25 True FCF!
# Let's reconcile FY25 aviation core cash contribution conservatively using transparent multiples:
# Bear / Base / Bull scenarios (NO probabilities, NO target price!)
sotp_scenarios = [
    {
        "label": "保守（货运承压+广告萎缩+现金折价）",
        "comm_base": D("2.20"), "comm_mult": D("11"),
        "ads_base": D("2.50"), "ads_mult": D("7"),
        "log_base": D("1.85"), "log_mult": D("10"),
        "av_core_val": D("10.00"),   # Post-lease runway/T3 asset net PV after covering op loss (~2.2亿 OP drag vs ~7-8亿 D&A shield)
        "shuangliu_val": D("0.00"),  # 3.29 亿 book @ 0.0x
        "yuanzhi_val": D("0.61"),    # 0.7679 亿 @ 0.8x
        "cash_gov_disc": D("-11.84"), # -20% on 59.20 亿 idle cash pool
    },
    {
        "label": "中性（维持存量底盘+合理折价）",
        "comm_base": comm_np_fy25, "comm_mult": D("13"),
        "ads_base": ads_np_floor, "ads_mult": D("9"),
        "log_base": D("2.30"), "log_mult": D("12"),
        "av_core_val": D("18.00"),   # Modest post-lease franchise value
        "shuangliu_val": D("1.00"),  # ~0.30x PB on 3.29 亿
        "yuanzhi_val": D("0.69"),    # 0.9x on 0.7679 亿
        "cash_gov_disc": D("-5.92"), # -10% on 59.20 亿 idle cash
    },
    {
        "label": "乐观（修复至 FY25 峰+零现金折价）",
        "comm_base": comm_np_fy25, "comm_mult": D("16"),
        "ads_base": ads_np_floor, "ads_mult": D("11"),
        "log_base": log_np_fy25, "log_mult": D("14"),
        "av_core_val": D("26.00"),   # Strong T3/satellite hub franchise
        "shuangliu_val": D("1.65"),  # 0.50x PB on 3.29 亿
        "yuanzhi_val": D("0.77"),    # 1.0x on 0.7679 亿
        "cash_gov_disc": D("0.00"),
    },
]
sotp_out = []
for s in sotp_scenarios:
    v_comm = s["comm_base"] * s["comm_mult"]
    v_ads = s["ads_base"] * s["ads_mult"]
    v_log = s["log_base"] * s["log_mult"]
    v_ops = v_comm + v_ads + v_log + s["av_core_val"] + s["shuangliu_val"] + s["yuanzhi_val"]
    # Anti-double-count: ONLY bridge with pure financial net cash (+25.0525), NOT full net debt!
    v_eq = v_ops + sz_net_cash_fin + s["cash_gov_disc"]
    per_share = v_eq * YI / sz_shares
    sotp_out.append({
        "label": s["label"],
        "comm_val_yi": q2(v_comm),
        "ads_val_yi": q2(v_ads),
        "log_val_yi": q2(v_log),
        "av_core_val_yi": q2(s["av_core_val"]),
        "shuangliu_val_yi": q2(s["shuangliu_val"]),
        "yuanzhi_val_yi": q2(s["yuanzhi_val"]),
        "ops_and_assoc_yi": q2(v_ops),
        "pure_fin_net_cash_yi": q2(sz_net_cash_fin),
        "cash_gov_disc_yi": q2(s["cash_gov_disc"]),
        "equity_val_yi": q2(v_eq),
        "implied_per_share": q2(per_share),
        "gap_vs_mv_yi": q2(sz_mv - v_eq),
    })

# Cross-check Method 2: Pre-lease EV_full / EBITDA multiples (FY25 EBITDA = 20.9475 亿)
ev_mult_crosscheck = []
for m in [D("7.0"), D("8.0"), D("8.57"), D("9.5"), D("10.5"), D("11.5")]:
    ev_t = ebitda_fy25 * m
    eq_t = ev_t - sz_net_debt_full - sz_min_eq_26q3
    ps_t = eq_t * YI / sz_shares
    ev_mult_crosscheck.append({
        "ev_ebitda_x": q2(m),
        "ev_full_yi": q2(ev_t),
        "equity_val_yi": q2(eq_t),
        "implied_per_share": q2(ps_t),
        "implied_pb": q2(eq_t / sz_eq_26q3),
    })
# Assert current 8.57x reproduces 6.59 元 / 135.15 亿
check("ev_crosscheck_current", ebitda_fy25 * ev_ebitda_fy25 - sz_net_debt_full - sz_min_eq_26q3, sz_mv, D("0.001"))

# 4.4 Dream Options Layered Valuation (Strictly separated from core SOTP!)
options_a = [
    {"name": "低空经济适航检测中心（2025-01 三方协议）", "np_bear": D("0.00"), "np_base": D("0.08"), "np_bull": D("0.25")},
    {"name": "瑞鹏科技（49%）空港装备出海", "np_bear": D("0.00"), "np_base": D("0.05"), "np_bull": D("0.18")},
    {"name": "市内免税提货点 + T3 重奢扩容（剔已入表）", "np_bear": D("0.05"), "np_base": D("0.22"), "np_bull": D("0.50")},
]
opt_np_bear = sum(x["np_bear"] for x in options_a)
opt_np_base = sum(x["np_base"] for x in options_a)
opt_np_bull = sum(x["np_bull"] for x in options_a)
check("opt_a_np_sums", opt_np_bear, D("0.05"), D("0"))
check("opt_a_np_base", opt_np_base, D("0.35"), D("0"))
check("opt_a_np_bull", opt_np_bull, D("0.93"), D("0"))

options_a_val = {
    "bear": {"np_yi": q2(opt_np_bear), "mult": "10×", "eq_yi": q2(opt_np_bear * D("10")), "per_share": q2(opt_np_bear * D("10") * YI / sz_shares), "pct_of_mv": q2(opt_np_bear * D("10") / sz_mv * D("100"))},
    "base": {"np_yi": q2(opt_np_base), "mult": "12×", "eq_yi": q2(opt_np_base * D("12")), "per_share": q2(opt_np_base * D("12") * YI / sz_shares), "pct_of_mv": q2(opt_np_base * D("12") / sz_mv * D("100"))},
    "bull": {"np_yi": q2(opt_np_bull), "mult": "15×", "eq_yi": q2(opt_np_bull * D("15")), "per_share": q2(opt_np_bull * D("15") * YI / sz_shares), "pct_of_mv": q2(opt_np_bull * D("15") / sz_mv * D("100"))},
}

# Category B (Bidirectional Hub Capacity Options, citing Ch1 slot x rent matrix: +0.3421 亿 EBT/slot)
ebt_per_slot = D("0.3421")
rwy3_net_np_75_rent1_5 = ((D("75") - D("65")) * ebt_per_slot - D("1.5")) * D("0.75")
rwy3_net_np_70_rent3_0 = ((D("70") - D("65")) * ebt_per_slot - D("3.0")) * D("0.75")
rwy3_net_np_80_rent1_5 = ((D("80") - D("65")) * ebt_per_slot - D("1.5")) * D("0.75")
check("rwy3_75_rent1_5", rwy3_net_np_75_rent1_5, D("1.44"), D("0.01"))
check("rwy3_70_rent3_0", rwy3_net_np_70_rent3_0, D("-0.97"), D("0.01"))
check("rwy3_80_rent1_5", rwy3_net_np_80_rent1_5, D("2.72"), D("0.01"))

# Implied option/governance gap embedded in current 135.15 亿 market cap vs Base SOTP
base_sotp_eq = D(sotp_out[1]["equity_val_yi"])
bear_sotp_eq = D(sotp_out[0]["equity_val_yi"])
bull_sotp_eq = D(sotp_out[2]["equity_val_yi"])

output = {
    "meta": {
        "ticker": "000089.SZ",
        "name": "深圳机场",
        "chapter": "第 4 章｜估值体系、6.59 元现价反推、梦想期权分层与国内外机场穿透横比",
        "as_of_date": "2026-12-21",
        "close_cny": str(sz_price),
        "total_shares": str(sz_shares),
        "market_cap_yi": q4(sz_mv),
        "bvps_26q3": q4(sz_bvps_26q3),
        "pb_26q3": q4(sz_pb_26q3),
        "cfets_fx_20261221": {k: str(v) for k, v in FX.items()},
        "thb_ref_note": "100 CNY = 510.44 THB (THB/CNY ≈ 0.19591，未选用 AOT)",
        "disclaimer": "仅供研究参考，不构成投资建议；不设目标价、不分配主观概率。",
    },
    "four_ruler_bridge": four_ruler_bridge,
    "pb_band_10y": pb_band,
    "shareholder_migration": shareholder_migration,
    "global_peers_10": peers_10,
    "pb_roe_matrix": pb_roe_matrix,
    "adjusted_pb_table": adj_pb_table,
    "reverse_dcf_two_stage": rdcf_results,
    "reverse_dcf_single_stage_implied_fcfe_yi": single_stage_implied,
    "sotp_post_lease_no_double_count": sotp_out,
    "ev_ebitda_crosscheck": ev_mult_crosscheck,
    "dream_options": {
        "category_a_new_biz": options_a_val,
        "category_b_hub_bidirectional": {
            "rwy3_70slots_rent3_0_yi": q2(rwy3_net_np_70_rent3_0),
            "rwy3_75slots_rent1_5_yi": q2(rwy3_net_np_75_rent1_5),
            "rwy3_80slots_rent1_5_yi": q2(rwy3_net_np_80_rent1_5),
            "t1_east_hub_note": "长期空铁联运商业增量 vs 潜在重资产 Capex/高租金转租负期权，远期净值未定，严防盲目计正",
        },
        "implied_market_pricing_vs_sotp": {
            "current_mv_yi": q2(sz_mv),
            "vs_bear_sotp_gap_yi": q2(sz_mv - bear_sotp_eq),
            "vs_base_sotp_gap_yi": q2(sz_mv - base_sotp_eq),
            "vs_bull_sotp_gap_yi": q2(sz_mv - bull_sotp_eq),
        },
    },
    "assertions_summary": {
        "total": len(assertions),
        "passed": sum(1 for a in assertions if a["passed"]),
        "failed": sum(1 for a in assertions if not a["passed"]),
    },
    "assertions_sample": assertions[:15] + assertions[-10:],
}

out_path = Path("深圳机场/原始资料/深圳机场_第四章估值反推与国内外机场横比复算_20261222.json")
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"ALL ASSERTIONS: {output['assertions_summary']['passed']}/{output['assertions_summary']['total']} PASSED, {output['assertions_summary']['failed']} FAILED")
print("PB 10y:", pb_band["min"], pb_band["p10"], pb_band["p25"], pb_band["median"], pb_band["p75"], pb_band["p90"], pb_band["max"], "cur_pct=", pb_band["current_pct_rank"] + "%")
print("SOTP:", [(x["label"][:2], x["equity_val_yi"], x["implied_per_share"]) for x in sotp_out])
print("Implied gap vs base SOTP:", output["dream_options"]["implied_market_pricing_vs_sotp"])
print("Peers EV/EBITDA:", [(p["name"], p["ev_full_ebitda_x"], p["pb"], p["pe_ttm_kfe"], p["true_fcf_yield_pct"]) for p in peers_10])
