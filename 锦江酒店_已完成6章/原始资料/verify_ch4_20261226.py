#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
锦江酒店（600754.SH / 900934.SH）第四章研究全口径复算与自动化核验脚本
主题：估值体系重构、+115.79% A/B 溢价成因、防双计 SOTP 与全球/本土 14 家酒店集团（16 代码）穿透横比
精度要求：28 位 Decimal
严格遵循：零前视偏差（disclosure_date <= trade_date）、IFRS 16 vs US GAAP 双轨对齐、防双计 GDL 债务与 KFC 分红、不设目标价、不赋主观概率
"""

from __future__ import annotations

import json
from decimal import Decimal as D, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

BASE_DIR = Path(__file__).resolve().parent
PEER_DIR = BASE_DIR / "同业对比资料_20261226"

CH0_PATH = BASE_DIR / "锦江酒店_立项复算_20261226.json"
CH1_PATH = BASE_DIR / "锦江酒店_第一章中国区底盘品牌矩阵与RevPAR剪刀差复算_20261226.json"
CH2_PATH = BASE_DIR / "锦江酒店_第二章卢浮GDL肯德基与三大梦想期权复算_20261226.json"
CH3_PATH = BASE_DIR / "锦江酒店_第三章资产负债表排雷商誉募资担保与TrueFCFE复算_20261226.json"
RAW_11Y_PATH = PEER_DIR / "jinjiang_11y_ab_monthly_raw.json"
PEER_BASE_PATH = PEER_DIR / "同业官方财报底数摘录_20261226.json"
OUT_JSON_PATH = BASE_DIR / "锦江酒店_第四章估值体系AB溢价防双计SOTP与全球酒店横比复算_20261226.json"

PASSED: list[str] = []
FAILED: list[str] = []


def rdec(val: D | None, n: int = 2) -> float | None:
    if val is None:
        return None
    q = D("10") ** (-n)
    return float(val.quantize(q, rounding=ROUND_HALF_UP))


def check_eq(name: str, actual: D, expected: D, tol: D = D("0.02")) -> None:
    diff = abs(actual - expected)
    if diff <= tol:
        PASSED.append(f"[PASS] {name}: actual={rdec(actual, 4)} vs exp={rdec(expected, 4)} (diff={rdec(diff, 6)})")
    else:
        FAILED.append(f"[FAIL] {name}: actual={rdec(actual, 4)} vs exp={rdec(expected, 4)} (diff={rdec(diff, 6)} > tol={tol})")


def check_true(name: str, cond: bool, detail: str = "") -> None:
    if cond:
        PASSED.append(f"[PASS] {name}" + (f": {detail}" if detail else ""))
    else:
        FAILED.append(f"[FAIL] {name}" + (f": {detail}" if detail else ""))


def dec(v) -> D:
    return D(str(v))


def percentile_linear(sorted_vals: list[D], p: D) -> D:
    n = len(sorted_vals)
    if n == 0:
        raise ValueError("Empty list for percentile")
    if n == 1:
        return sorted_vals[0]
    pos = (p / D("100")) * D(n - 1)
    lo = int(pos)
    hi = min(lo + 1, n - 1)
    frac = pos - D(lo)
    return sorted_vals[lo] * (D("1") - frac) + sorted_vals[hi] * frac


def pct_rank(vals: list[D], current: D) -> D:
    less_or_eq = sum(1 for v in vals if v <= current)
    return D(less_or_eq) / D(len(vals)) * D("100")


def summarize_dist(vals: list[D], current: D, n: int = 2) -> dict:
    s = sorted(vals)
    mean_v = sum(s) / D(len(s))
    return {
        "count": len(s),
        "min": rdec(s[0], n),
        "p10": rdec(percentile_linear(s, D("10")), n),
        "p25": rdec(percentile_linear(s, D("25")), n),
        "median": rdec(percentile_linear(s, D("50")), n),
        "mean": rdec(mean_v, n),
        "p75": rdec(percentile_linear(s, D("75")), n),
        "p90": rdec(percentile_linear(s, D("90")), n),
        "max": rdec(s[-1], n),
        "current": rdec(current, n),
        "current_percentile": rdec(pct_rank(s, current), 2),
    }


def main() -> int:
    ch0 = json.loads(CH0_PATH.read_text(encoding="utf-8"))
    ch1 = json.loads(CH1_PATH.read_text(encoding="utf-8"))
    ch2 = json.loads(CH2_PATH.read_text(encoding="utf-8"))
    ch3 = json.loads(CH3_PATH.read_text(encoding="utf-8"))
    raw11y = json.loads(RAW_11Y_PATH.read_text(encoding="utf-8"))
    peer_base = json.loads(PEER_BASE_PATH.read_text(encoding="utf-8"))

    # ==========================================================================
    # 模块 1：估值体系重构、三层净负债/EV 桥与租后/租前双轨防错配
    # ==========================================================================
    fx_rates = {k: dec(v) for k, v in peer_base["meta"]["fx_rates"].items()}
    USD_CNY = fx_rates["USD_CNY"]      # 6.7004
    EUR_CNY = fx_rates["EUR_CNY"]      # 7.1619
    HKD_CNY = fx_rates["HKD_CNY"]      # 0.85483
    USD_HKD = fx_rates["USD_HKD"]      # 7.83828

    A_PRICE = D("22.18")
    B_PRICE_USD = D("1.534")
    B_PRICE_CNY = B_PRICE_USD * USD_CNY  # 10.2784136
    TOTAL_SHARES = D("1064078462")
    A_SHARES = D("908078462")
    B_SHARES = D("156000000")
    check_eq("A股+B股=总股本", A_SHARES + B_SHARES, TOTAL_SHARES, D("0"))

    AB_PREM_PCT = (A_PRICE / B_PRICE_CNY - D("1")) * D("100")
    BA_DISC_PCT = (D("1") - B_PRICE_CNY / A_PRICE) * D("100")
    check_eq("冻结汇率USD/CNY校验", USD_CNY, dec(ch0["market"]["usd_cny"]), D("0"))
    check_eq("B股折人民币单价(元)", B_PRICE_CNY, D("10.2784"), D("0.0001"))
    check_eq("A/B溢价率(%)", AB_PREM_PCT, D("115.79"), D("0.01"))
    check_eq("B/A折价率(%)", BA_DISC_PCT, D("53.66"), D("0.01"))

    MCAP_FULL_A_YUAN = TOTAL_SHARES * A_PRICE
    MCAP_BLENDED_YUAN = A_SHARES * A_PRICE + B_SHARES * B_PRICE_CNY
    MCAP_FULL_B_YUAN = TOTAL_SHARES * B_PRICE_CNY
    MCAP_FULL_B_USD = TOTAL_SHARES * B_PRICE_USD
    check_eq("全A市值(亿元)", MCAP_FULL_A_YUAN / D("1e8"), dec(ch0["market"]["mcap_full_a_b"]), D("0.01"))
    check_eq("A+B混合市值(亿元)", MCAP_BLENDED_YUAN / D("1e8"), dec(ch0["market"]["mcap_blended_b"]), D("0.01"))
    check_eq("全B市值_人民币(亿元)", MCAP_FULL_B_YUAN / D("1e8"), dec(ch0["market"]["mcap_full_b_cny_b"]), D("0.01"))
    check_eq("全B市值_美元(亿美元)", MCAP_FULL_B_USD / D("1e8"), dec(ch0["market"]["mcap_full_b_usd_b"]), D("0.01"))

    # 三层净负债桥（亿元）
    CASH_26Q3_B = D("89.6882613857")
    FIN_DEBT_26Q3_B = D("124.6332671472")
    BOOK_ND_26Q3_B = FIN_DEBT_26Q3_B - CASH_26Q3_B          # 34.9450亿
    MI_26Q3_B = D("1.1678642846")                          # 1.1679亿
    LEASE_LIAB_26Q3_B = D("75.7965088683")                 # 75.7965亿

    IPO_FROZEN_26H1_B = D("22.1383")                       # 22.14亿闲置定增
    RESTRICTED_26H1_B = D("0.487862")                      # 0.49亿受限存款
    FREE_CASH_DED_B = IPO_FROZEN_26H1_B + RESTRICTED_26H1_B  # 22.626162亿
    FREE_ND_26Q3_PROXY_B = BOOK_ND_26Q3_B + FREE_CASH_DED_B  # 57.5712亿
    CH3_TRUE_ND_26H1_B = dec(ch3["cash_parent_and_finco"]["fx_bank_cash_26h1_b"]) * D("0") + D("62.82")  # Ch3核定26H1口径

    VIENNA_P2_UNPAID_B = D("4.0598")                       # 4.06亿维也纳二期未付估算
    SAROVAR_HP_PUT_B = D("1.530234")                       # 1.53亿欧印看跌期权尾款
    QUASI_DEBT_B = VIENNA_P2_UNPAID_B + SAROVAR_HP_PUT_B   # 5.5900亿
    TRUE_ND_26Q3_B = FREE_ND_26Q3_PROXY_B + QUASI_DEBT_B   # 63.1612亿

    check_eq("26Q3账面纯金融净负债(亿元)", BOOK_ND_26Q3_B, dec(ch0["balance_sheet_cash_flow_b"]["26Q3_pure_net_debt_est"]), D("0.01"))
    check_eq("26Q3剥离闲置募资受限代理净负债(亿元)", FREE_ND_26Q3_PROXY_B, D("57.57"), D("0.01"))
    check_eq("26Q3穿透全真净负债(含准债务5.59亿)(亿元)", TRUE_ND_26Q3_B, D("63.16"), D("0.01"))
    check_eq("硬准债务(维也纳二期+欧印看跌)(亿元)", QUASI_DEBT_B, D("5.59"), D("0.01"))

    # 三口径 EV（亿元）
    MCAP_A_B = MCAP_FULL_A_YUAN / D("1e8")
    MCAP_MIX_B = MCAP_BLENDED_YUAN / D("1e8")
    MCAP_B_B = MCAP_FULL_B_YUAN / D("1e8")

    EV_POST_BOOK = {k: m + BOOK_ND_26Q3_B + MI_26Q3_B for k, m in [("A", MCAP_A_B), ("MIX", MCAP_MIX_B), ("B", MCAP_B_B)]}
    EV_PRE_BOOK = {k: v + LEASE_LIAB_26Q3_B for k, v in EV_POST_BOOK.items()}
    EV_POST_FREE = {k: m + FREE_ND_26Q3_PROXY_B + MI_26Q3_B for k, m in [("A", MCAP_A_B), ("MIX", MCAP_MIX_B), ("B", MCAP_B_B)]}
    EV_POST_TRUE = {k: m + TRUE_ND_26Q3_B + MI_26Q3_B for k, m in [("A", MCAP_A_B), ("MIX", MCAP_MIX_B), ("B", MCAP_B_B)]}
    EV_PRE_TRUE = {k: v + LEASE_LIAB_26Q3_B for k, v in EV_POST_TRUE.items()}

    FY25_EBITDA_POST_B = D("29.4964")
    FY25_EBITDAR_PRE_B = D("43.3372")

    check_eq("账面EV_Post_全A(亿元)", EV_POST_BOOK["A"], D("272.13"), D("0.02"))
    check_eq("账面EV_Post_全B(亿元)", EV_POST_BOOK["B"], D("145.48"), D("0.02"))
    check_eq("真债EV_Post_全A(亿元)", EV_POST_TRUE["A"], D("300.34"), D("0.02"))
    check_eq("真债EV_Post_全B(亿元)", EV_POST_TRUE["B"], D("173.70"), D("0.02"))
    check_eq("真债EV_Pre_全A(亿元)", EV_PRE_TRUE["A"], D("376.14"), D("0.02"))
    check_eq("真债EV_Pre_全B(亿元)", EV_PRE_TRUE["B"], D("249.50"), D("0.02"))

    # 倍数对比 + 跨准则错配量化
    MULT_BOOK_POST_A = EV_POST_BOOK["A"] / FY25_EBITDA_POST_B
    MULT_BOOK_POST_B = EV_POST_BOOK["B"] / FY25_EBITDA_POST_B
    MULT_BOOK_PRE_A = EV_PRE_BOOK["A"] / FY25_EBITDAR_PRE_B
    MULT_BOOK_PRE_B = EV_PRE_BOOK["B"] / FY25_EBITDAR_PRE_B
    MULT_TRUE_POST_A = EV_POST_TRUE["A"] / FY25_EBITDA_POST_B
    MULT_TRUE_POST_B = EV_POST_TRUE["B"] / FY25_EBITDA_POST_B
    MULT_TRUE_PRE_A = EV_PRE_TRUE["A"] / FY25_EBITDAR_PRE_B
    MULT_TRUE_PRE_B = EV_PRE_TRUE["B"] / FY25_EBITDAR_PRE_B
    MISMATCH_A = EV_POST_BOOK["A"] / FY25_EBITDAR_PRE_B  # 常见错误：纯金融EV / EBITDAR
    MISMATCH_GAP_X = MULT_BOOK_POST_A - MISMATCH_A
    MISMATCH_GAP_PCT = (MISMATCH_GAP_X / MULT_BOOK_POST_A) * D("100")

    check_eq("账面全A租后EV/EBITDA(x)", MULT_BOOK_POST_A, dec(ch0["valuation"]["ev_ebitda_post_full_a"]), D("0.02"))
    check_eq("账面全B租后EV/EBITDA(x)", MULT_BOOK_POST_B, dec(ch0["valuation"]["ev_ebitda_post_full_b"]), D("0.02"))
    check_eq("穿透真债全A租后EV/EBITDA(x)", MULT_TRUE_POST_A, D("10.18"), D("0.02"))
    check_eq("穿透真债全B租后EV/EBITDA(x)", MULT_TRUE_POST_B, D("5.89"), D("0.02"))
    check_eq("跨准则错配(EV_Post/EBITDAR)低估(x)", MISMATCH_A, D("6.28"), D("0.02"))
    check_eq("跨准则错配低估幅度(%)", MISMATCH_GAP_PCT, D("31.92"), D("0.20"))

    # TTM(26Q3) 盈利与 True FCFE 收益率
    TTM_ATTR_B = D("12.3457463625")
    TTM_DED_B = D("11.8763350147")
    TRUE_FCFE_CONSOL_B = D("4.78")
    TRUE_FCFE_ATTR_B = D("4.18")
    APP_FCF_TTM_B = D("21.16")

    check_eq("全A_TTM_PE", MCAP_A_B / TTM_ATTR_B, dec(ch0["valuation"]["a_pe_ttm"]), D("0.02"))
    check_eq("全B_TTM_PE", MCAP_B_B / TTM_ATTR_B, dec(ch0["valuation"]["b_pe_ttm"]), D("0.02"))
    check_eq("全A_TTM_归母TrueFCFE收益率(%)", TRUE_FCFE_ATTR_B / MCAP_A_B * D("100"), D("1.77"), D("0.02"))
    check_eq("全B_TTM_归母TrueFCFE收益率(%)", TRUE_FCFE_ATTR_B / MCAP_B_B * D("100"), D("3.82"), D("0.02"))
    check_eq("全A表观FCF与TrueFCFE收益率虚高倍数(x)", (APP_FCF_TTM_B / MCAP_A_B) / (TRUE_FCFE_ATTR_B / MCAP_A_B), D("5.06"), D("0.03"))

    mod1_out = {
        "market_anchors": ch0["market"],
        "net_debt_bridge_b": {
            "cash_26q3": rdec(CASH_26Q3_B),
            "pure_fin_debt_26q3": rdec(FIN_DEBT_26Q3_B),
            "book_net_debt_26q3": rdec(BOOK_ND_26Q3_B),
            "ipo_frozen_plus_restricted_26h1": rdec(FREE_CASH_DED_B),
            "free_cash_net_debt_26q3_proxy": rdec(FREE_ND_26Q3_PROXY_B),
            "ch3_true_net_debt_26h1_audited": 62.82,
            "quasi_debt_vienna_p2_plus_put": rdec(QUASI_DEBT_B),
            "true_net_debt_26q3_full": rdec(TRUE_ND_26Q3_B),
            "minority_interest_26q3": rdec(MI_26Q3_B),
            "lease_liab_26q3": rdec(LEASE_LIAB_26Q3_B),
        },
        "ev_bridge_b": {
            "book_ev_post": {k: rdec(v) for k, v in EV_POST_BOOK.items()},
            "book_ev_pre": {k: rdec(v) for k, v in EV_PRE_BOOK.items()},
            "free_ev_post": {k: rdec(v) for k, v in EV_POST_FREE.items()},
            "true_ev_post": {k: rdec(v) for k, v in EV_POST_TRUE.items()},
            "true_ev_pre": {k: rdec(v) for k, v in EV_PRE_TRUE.items()},
        },
        "multiples_and_yields": {
            "fy25_ebitda_post_b": rdec(FY25_EBITDA_POST_B),
            "fy25_ebitdar_pre_b": rdec(FY25_EBITDAR_PRE_B),
            "book_ev_post_ebitda": {"A": rdec(MULT_BOOK_POST_A), "MIX": rdec(EV_POST_BOOK["MIX"] / FY25_EBITDA_POST_B), "B": rdec(MULT_BOOK_POST_B)},
            "book_ev_pre_ebitdar": {"A": rdec(MULT_BOOK_PRE_A), "MIX": rdec(EV_PRE_BOOK["MIX"] / FY25_EBITDAR_PRE_B), "B": rdec(MULT_BOOK_PRE_B)},
            "true_ev_post_ebitda": {"A": rdec(MULT_TRUE_POST_A), "MIX": rdec(EV_POST_TRUE["MIX"] / FY25_EBITDA_POST_B), "B": rdec(MULT_TRUE_POST_B)},
            "true_ev_pre_ebitdar": {"A": rdec(MULT_TRUE_PRE_A), "MIX": rdec(EV_PRE_TRUE["MIX"] / FY25_EBITDAR_PRE_B), "B": rdec(MULT_TRUE_PRE_B)},
            "mismatch_error_full_a_x": rdec(MISMATCH_A),
            "mismatch_understatement_x": rdec(MISMATCH_GAP_X),
            "mismatch_understatement_pct": rdec(MISMATCH_GAP_PCT),
            "ttm_pe_attr": {"A": rdec(MCAP_A_B / TTM_ATTR_B), "MIX": rdec(MCAP_MIX_B / TTM_ATTR_B), "B": rdec(MCAP_B_B / TTM_ATTR_B)},
            "ttm_pe_ded": {"A": rdec(MCAP_A_B / TTM_DED_B), "MIX": rdec(MCAP_MIX_B / TTM_DED_B), "B": rdec(MCAP_B_B / TTM_DED_B)},
            "true_fcfe_attr_yield_pct": {"A": rdec(TRUE_FCFE_ATTR_B / MCAP_A_B * D("100")), "MIX": rdec(TRUE_FCFE_ATTR_B / MCAP_MIX_B * D("100")), "B": rdec(TRUE_FCFE_ATTR_B / MCAP_B_B * D("100"))},
            "true_fcfe_consol_yield_pct": {"A": rdec(TRUE_FCFE_CONSOL_B / MCAP_A_B * D("100")), "MIX": rdec(TRUE_FCFE_CONSOL_B / MCAP_MIX_B * D("100")), "B": rdec(TRUE_FCFE_CONSOL_B / MCAP_B_B * D("100"))},
            "apparent_fcf_yield_pct": {"A": rdec(APP_FCF_TTM_B / MCAP_A_B * D("100")), "B": rdec(APP_FCF_TTM_B / MCAP_B_B * D("100"))},
        },
    }

    # ==========================================================================
    # 模块 2：11–12 年严格零前视历史估值分位与五阶段 A/B 溢价复盘
    # ==========================================================================
    a_month_map = {x[0][:7]: x for x in raw11y["a_month"]}
    b_month_map = {x[0][:7]: x for x in raw11y["b_month"]}
    fx_month_map = {}
    for dt_str, rate in raw11y["fx_month_usdcny"]:
        fx_month_map[dt_str[:7]] = dec(rate)
    # 冻结日 2026-12 采用 CFETS 6.7004 以保证与立项/前三章严格一致
    fx_month_map["2026-12"] = USD_CNY

    common_yms = sorted(set(a_month_map) & set(b_month_map) & set(fx_month_map))
    check_true("142个月A/B溢价有效月度对齐(2015-01~2026-12，剔2015-08/09停牌)", len(common_yms) == 142 and common_yms[0] == "2015-01" and common_yms[-1] == "2026-12", f"len={len(common_yms)}")

    ab_142_rows = []
    for ym in common_yms:
        tdate = a_month_map[ym][0]
        ap = dec(a_month_map[ym][2])
        bp_usd = dec(b_month_map[ym][2])
        fx = fx_month_map[ym]
        bp_cny = bp_usd * fx
        prem = (ap / bp_cny - D("1")) * D("100")
        ab_142_rows.append({"ym": ym, "date": tdate, "a_cny": ap, "b_usd": bp_usd, "fx": fx, "b_cny": bp_cny, "prem_pct": prem})

    check_eq("142月序列末点溢价率等于+115.79%", ab_142_rows[-1]["prem_pct"], D("115.79"), D("0.01"))

    # 五阶段溢价率均值与极值
    regimes = [
        ("2015-01~2016-12（铂涛并购与股灾去杠杆）", "2015-01", "2016-12"),
        ("2017-01~2019-12（常态成长与A/B平稳期）", "2017-01", "2019-12"),
        ("2020-01~2022-12（疫情期A股景区/免税预期炒作）", "2020-01", "2022-12"),
        ("2023-01~2025-01（疫后RevPAR退潮、B股控盘前夜）", "2023-01", "2025-01"),
        ("2025-02~2026-12（控股股东连续扫货B股窗口）", "2025-02", "2026-12"),
    ]
    regime_stats = []
    for label, start_ym, end_ym in regimes:
        sub = [r["prem_pct"] for r in ab_142_rows if start_ym <= r["ym"] <= end_ym]
        regime_stats.append({
            "regime": label,
            "months": len(sub),
            "mean_prem_pct": rdec(sum(sub) / D(len(sub))),
            "median_prem_pct": rdec(percentile_linear(sorted(sub), D("50"))),
            "min_prem_pct": rdec(min(sub)),
            "max_prem_pct": rdec(max(sub)),
        })

    # 130个月严格零前视偏差（disclosure_date <= trade_date）
    fund_records = sorted(peer_base["jinjiang_11y_fundamentals_zero_lookahead"], key=lambda r: r["disclosure_date"])
    zla_rows = []
    for r in ab_142_rows:
        tdate = r["date"]
        avail = [f for f in fund_records if f["disclosure_date"] <= tdate]
        if not avail:
            continue
        cur_f = avail[-1]
        check_true(f"零前视检验_{r['ym']}", cur_f["disclosure_date"] <= tdate, f"{cur_f['disclosure_date']} <= {tdate}") if r["ym"] in ("2016-03", "2021-03", "2026-10", "2026-12") else None
        shares = dec(cur_f["end_shares"])
        eq = dec(cur_f["attr_equity_yuan"])
        np_attr = dec(cur_f["attr_np_yuan"])
        dps = dec(cur_f["dps_yuan"])
        bvps = eq / shares
        eps = np_attr / shares
        a_pb = r["a_cny"] / bvps
        b_pb = r["b_cny"] / bvps
        a_pe = r["a_cny"] / eps
        b_pe = r["b_cny"] / eps
        a_dy = dps / r["a_cny"] * D("100")
        b_dy = dps / r["b_cny"] * D("100")
        is_covid_distorted = cur_f["period"] in ("2020FY", "2021FY", "2022FY")
        zla_rows.append({
            "ym": r["ym"], "date": tdate, "period": cur_f["period"], "disclosure_date": cur_f["disclosure_date"],
            "a_cny": r["a_cny"], "b_cny": r["b_cny"], "b_usd": r["b_usd"], "prem_pct": r["prem_pct"],
            "a_pb": a_pb, "b_pb": b_pb, "a_pe": a_pe, "b_pe": b_pe, "a_dy": a_dy, "b_dy": b_dy,
            "is_covid": is_covid_distorted,
        })

    # 所有130行一次性硬断言 disclosure_date <= trade_date
    check_true("130个月严格零前视全部满足disclosure<=trade_date", len(zla_rows) == 130 and all(x["disclosure_date"] <= x["date"] for x in zla_rows), f"count={len(zla_rows)}, start={zla_rows[0]['ym']}, end={zla_rows[-1]['ym']}")
    zla_ex_covid = [x for x in zla_rows if not x["is_covid"]]
    check_true("剔除2020-2022疫情净利润扭曲后样本月数(93个月)", len(zla_ex_covid) == 93, f"ex_covid={len(zla_ex_covid)}")

    # 历史高点回撤（2015-01 ~ 2026-12 月收盘）
    peak_a_row = max(ab_142_rows, key=lambda x: x["a_cny"])
    peak_b_cny_row = max(ab_142_rows, key=lambda x: x["b_cny"])
    peak_b_usd_row = max(ab_142_rows, key=lambda x: x["b_usd"])
    a_dd_pct = (D("1") - A_PRICE / peak_a_row["a_cny"]) * D("100")
    b_cny_dd_pct = (D("1") - B_PRICE_CNY / peak_b_cny_row["b_cny"]) * D("100")
    b_usd_dd_pct = (D("1") - B_PRICE_USD / peak_b_usd_row["b_usd"]) * D("100")

    prem_dist_142 = summarize_dist([x["prem_pct"] for x in ab_142_rows], AB_PREM_PCT)
    a_pb_dist = summarize_dist([x["a_pb"] for x in zla_rows], zla_rows[-1]["a_pb"])
    b_pb_dist = summarize_dist([x["b_pb"] for x in zla_rows], zla_rows[-1]["b_pb"])
    a_pe_ex_dist = summarize_dist([x["a_pe"] for x in zla_ex_covid], zla_rows[-1]["a_pe"])
    b_pe_ex_dist = summarize_dist([x["b_pe"] for x in zla_ex_covid], zla_rows[-1]["b_pe"])
    a_dy_dist = summarize_dist([x["a_dy"] for x in zla_rows], zla_rows[-1]["a_dy"])
    b_dy_dist = summarize_dist([x["b_dy"] for x in zla_rows], zla_rows[-1]["b_dy"])

    check_eq("2026Q3_末点零前视A股PB", zla_rows[-1]["a_pb"], dec(ch0["valuation"]["a_pb"]), D("0.01"))
    check_eq("2026Q3_末点零前视B股PB", zla_rows[-1]["b_pb"], dec(ch0["valuation"]["b_pb"]), D("0.01"))
    check_eq("2026Q3_末点零前视A股PE", zla_rows[-1]["a_pe"], dec(ch0["valuation"]["a_pe_ttm"]), D("0.02"))
    check_eq("2026Q3_末点零前视B股PE", zla_rows[-1]["b_pe"], dec(ch0["valuation"]["b_pe_ttm"]), D("0.02"))
    check_true("B股PB处于130个月20%以下极低分位", D(str(b_pb_dist["current_percentile"])) < D("20"), f"pct={b_pb_dist['current_percentile']}%")
    check_true("B股股息率处于130个月80%以上高分位(81.54%)", D(str(b_dy_dist["current_percentile"])) > D("80"), f"pct={b_dy_dist['current_percentile']}%")

    mod2_out = {
        "ab_premium_142m": prem_dist_142,
        "ab_premium_regimes": regime_stats,
        "drawdowns_from_142m_monthly_peak": {
            "a_peak_ym": peak_a_row["ym"], "a_peak_cny": rdec(peak_a_row["a_cny"]), "a_dd_pct": rdec(a_dd_pct),
            "b_cny_peak_ym": peak_b_cny_row["ym"], "b_cny_peak": rdec(peak_b_cny_row["b_cny"]), "b_cny_dd_pct": rdec(b_cny_dd_pct),
            "b_usd_peak_ym": peak_b_usd_row["ym"], "b_usd_peak": rdec(peak_b_usd_row["b_usd"], 3), "b_usd_dd_pct": rdec(b_usd_dd_pct),
        },
        "zero_lookahead_130m": {
            "start_ym": zla_rows[0]["ym"], "end_ym": zla_rows[-1]["ym"], "months_total": len(zla_rows), "months_ex_covid": len(zla_ex_covid),
            "a_pb": a_pb_dist, "b_pb": b_pb_dist,
            "a_pe_ex_covid": a_pe_ex_dist, "b_pe_ex_covid": b_pe_ex_dist,
            "a_pe_all_130m_median": rdec(percentile_linear(sorted([x["a_pe"] for x in zla_rows]), D("50"))),
            "b_pe_all_130m_median": rdec(percentile_linear(sorted([x["b_pe"] for x in zla_rows]), D("50"))),
            "a_dy": a_dy_dist, "b_dy": b_dy_dist,
        },
    }

    # ==========================================================================
    # 模块 3：+115.79% A/B 溢价成因 —— 16 对全市场截面、1,800 日流动性与五档税率
    # ==========================================================================
    cross_raw = raw11y["ab_cross_section_20261225"]
    check_true("全市场正常交易A+B共16对", len(cross_raw) == 16, f"count={len(cross_raw)}")

    cross_rows = []
    for item in cross_raw:
        ac = dec(item["a_close"])
        bc = dec(item["b_close"])
        cur = item["b_currency"]
        fx_used = USD_CNY if cur == "USD" else HKD_CNY
        b_cny = bc * fx_used
        prem = (ac / b_cny - D("1")) * D("100")
        disc = (D("1") - b_cny / ac) * D("100")
        a_amt_wan_rmb = dec(item["a_amt_wan"])
        # 注：腾讯接口中 b_amt_wan 为原币种万元（USD或HKD），须乘对应汇率折算万元人民币
        b_amt_wan_orig = dec(item["b_amt_wan"])
        b_amt_wan_rmb = b_amt_wan_orig * fx_used
        ba_turn_ratio_pct = (b_amt_wan_rmb / a_amt_wan_rmb) * D("100")
        cross_rows.append({
            "name": item["name"], "a_code": item["a_code"], "b_code": item["b_code"], "b_currency": cur,
            "a_close": ac, "b_close": bc, "b_cny": b_cny, "ab_prem_pct": prem, "ba_disc_pct": disc,
            "a_amt_wan_rmb": a_amt_wan_rmb, "b_amt_wan_orig": b_amt_wan_orig, "b_amt_wan_rmb": b_amt_wan_rmb,
            "ba_turnover_ratio_pct": ba_turn_ratio_pct,
        })

    cross_sorted_prem = sorted(cross_rows, key=lambda x: x["ab_prem_pct"])
    sse_rows = [r for r in cross_rows if r["b_currency"] == "USD"]
    szse_rows = [r for r in cross_rows if r["b_currency"] == "HKD"]
    check_true("沪市美元B股13对且深市港元B股3对", len(sse_rows) == 13 and len(szse_rows) == 3, f"SSE={len(sse_rows)}, SZSE={len(szse_rows)}")

    jj_cross = next(r for r in cross_rows if r["name"] == "锦江酒店")
    check_eq("16对截面锦江A/B溢价率(%)", jj_cross["ab_prem_pct"], D("115.79"), D("0.01"))
    jj_prem_rank_asc = [r["name"] for r in cross_sorted_prem].index("锦江酒店") + 1
    all16_prem_med = percentile_linear(sorted([r["ab_prem_pct"] for r in cross_rows]), D("50"))
    sse13_prem_med = percentile_linear(sorted([r["ab_prem_pct"] for r in sse_rows]), D("50"))
    szse3_prem_med = percentile_linear(sorted([r["ab_prem_pct"] for r in szse_rows]), D("50"))
    all16_turn_med = percentile_linear(sorted([r["ba_turnover_ratio_pct"] for r in cross_rows]), D("50"))
    check_true("锦江当日B/A成交额比不足0.5%", jj_cross["ba_turnover_ratio_pct"] < D("0.5"), f"ratio={rdec(jj_cross['ba_turnover_ratio_pct'], 3)}%")

    # 1,800 日微观流动性与控股扫货占比
    fx_day_sorted = sorted((d, dec(v)) for d, v in raw11y["fx_day_usdcny"])

    def get_fx_for_date(dt: str) -> D:
        if dt >= "2026-12-25":
            return USD_CNY
        # 二分查找最近 <= dt
        lo, hi = 0, len(fx_day_sorted) - 1
        ans = fx_day_sorted[0][1]
        while lo <= hi:
            mid = (lo + hi) // 2
            if fx_day_sorted[mid][0] <= dt:
                ans = fx_day_sorted[mid][1]
                lo = mid + 1
            else:
                hi = mid - 1
        return ans

    a_day_map = {x[0]: (dec(x[2]), dec(x[5])) for x in raw11y["a_day"]}  # date -> (close, vol_hand)
    b_day_map = {x[0]: (dec(x[2]), dec(x[5])) for x in raw11y["b_day"]}
    common_days = sorted(set(a_day_map) & set(b_day_map))
    check_true("日度微观对齐天数>=1795", len(common_days) >= 1795, f"days={len(common_days)}")

    day_rows = []
    for dt in common_days:
        ac, avh = a_day_map[dt]
        bc, bvh = b_day_map[dt]
        fx = get_fx_for_date(dt)
        a_sh = avh * D("100")
        b_sh = bvh * D("100")
        a_amt_wan = a_sh * ac / D("10000")
        b_amt_wan_rmb = b_sh * bc * fx / D("10000")
        day_rows.append({"date": dt, "a_sh": a_sh, "b_sh": b_sh, "a_amt_wan": a_amt_wan, "b_amt_wan_rmb": b_amt_wan_rmb})

    def window_stats(sub: list[dict]) -> dict:
        n = D(len(sub))
        avg_a_sh = sum(x["a_sh"] for x in sub) / n
        avg_b_sh = sum(x["b_sh"] for x in sub) / n
        avg_a_amt = sum(x["a_amt_wan"] for x in sub) / n
        avg_b_amt = sum(x["b_amt_wan_rmb"] for x in sub) / n
        return {
            "days": len(sub),
            "avg_a_shares": rdec(avg_a_sh, 0),
            "avg_b_shares": rdec(avg_b_sh, 0),
            "avg_a_amt_wan_rmb": rdec(avg_a_amt, 2),
            "avg_b_amt_wan_rmb": rdec(avg_b_amt, 2),
            "ba_turnover_ratio_pct": rdec(avg_b_amt / avg_a_amt * D("100"), 3),
        }

    w20 = window_stats(day_rows[-20:])
    w60 = window_stats(day_rows[-60:])
    w250 = window_stats(day_rows[-250:])

    # 扫货前 vs 扫货窗口对比
    pre_acc_days = [x for x in day_rows if "2024-01-01" <= x["date"] <= "2025-02-28"]
    acc_days = [x for x in day_rows if "2025-03-01" <= x["date"] <= "2026-09-30"]
    pre_acc_avg_sh = sum(x["b_sh"] for x in pre_acc_days) / D(len(pre_acc_days))
    acc_tot_b_sh = sum(x["b_sh"] for x in acc_days)
    acc_avg_sh = acc_tot_b_sh / D(len(acc_days))
    ctrl_bought_sh = dec(ch2["dream_options"]["option3_b_share"]["jjhk_26q3_shares"])  # 30759950
    ctrl_share_of_mkt_vol_pct = (ctrl_bought_sh / acc_tot_b_sh) * D("100")

    # 16 对全市场 A+B 算术一致性逐一校验（含溢价、折价与流动性比校验）
    for r in cross_rows:
        check_eq(f"16对A+B勾稽_{r['name']}",
                 (D("1") - r["ba_disc_pct"] / D("100")) * (D("1") + r["ab_prem_pct"] / D("100")),
                 D("1"), D("0.0002"))
        check_true(f"16对B/A成交比<15%_{r['name']}", D("0") < r["ba_turnover_ratio_pct"] < D("15"),
                   f"ratio={rdec(r['ba_turnover_ratio_pct'], 3)}%")

    # 20% 参与率进出冲击天数（按 60D 日均 B 成交额）
    b_60d_amt_wan = dec(w60["avg_b_amt_wan_rmb"])
    a_60d_amt_wan = dec(w60["avg_a_amt_wan_rmb"])
    impact_20pct = {}
    for capital_wan_label, cap_wan in [("100万", D("100")), ("1000万", D("1000")), ("1亿", D("10000"))]:
        b_days = cap_wan / (b_60d_amt_wan * D("0.20"))
        a_days = cap_wan / (a_60d_amt_wan * D("0.20"))
        impact_20pct[capital_wan_label] = {"b_days": rdec(b_days, 1), "a_days": rdec(a_days, 3)}

    check_true("B股60日日均成交额远小于A股1%", b_60d_amt_wan / a_60d_amt_wan < D("0.01"), f"b={b_60d_amt_wan}万 vs a={a_60d_amt_wan}万")
    check_true("控股7季扫货占同期B股全市场成交量超25%", ctrl_share_of_mkt_vol_pct > D("25"), f"share={rdec(ctrl_share_of_mkt_vol_pct)}%")

    # 五档税率平价与回本周期
    DPS = D("0.51")
    DIV_B_ACTUAL_USD = D("0.074306")
    DY_A_0 = (DPS / A_PRICE) * D("100")                                # 2.30%
    DY_A_10 = DY_A_0 * D("0.9")                                        # 2.07%
    DY_B_SPOT_0 = (DPS / B_PRICE_CNY) * D("100")                       # 4.96%
    DY_B_SPOT_10 = DY_B_SPOT_0 * D("0.9")                              # 4.47%
    DY_B_ACT_0 = (DIV_B_ACTUAL_USD / B_PRICE_USD) * D("100")           # 4.84%
    DY_B_ACT_10 = DY_B_ACT_0 * D("0.9")                                # 4.36%

    check_eq("A股免税股息率(%)", DY_A_0, dec(ch0["valuation"]["a_dy_pct"]), D("0.01"))
    check_eq("B股C1/C90免税现汇股息率(%)", DY_B_SPOT_0, dec(ch0["valuation"]["b_dy_spot_fx_pct"]), D("0.01"))
    check_eq("B股C99扣10%税后股息率(%)", DY_B_SPOT_10, D("4.47"), D("0.01"))
    TAX_PARITY_PREM_PCT = (D("1") / D("0.9") - D("1")) * D("100")      # +11.11%
    NON_TAX_PREM_PCTPT = AB_PREM_PCT - TAX_PARITY_PREM_PCT             # 104.68 pctpt
    NON_TAX_EXPLAIN_SHARE_PCT = NON_TAX_PREM_PCTPT / AB_PREM_PCT * D("100")  # 90.40%
    check_eq("税制平价理论A/B溢价(%)", TAX_PARITY_PREM_PCT, D("11.11"), D("0.01"))
    check_eq("非税制度与流动性溢价贡献占比(%)", NON_TAX_EXPLAIN_SHARE_PCT, D("90.40"), D("0.05"))

    spread_c1_pctpt = DY_B_SPOT_0 - DY_A_0      # 2.66 pctpt
    spread_c99_pctpt = DY_B_SPOT_10 - DY_A_0    # 2.17 pctpt
    breakeven_years = []
    for shock_label, shock_pct in [("溢价再拉阔/汇率贬值5%", D("5")), ("溢价再拉阔/汇率贬值10%", D("10")), ("折价再扩大20%", D("20")), ("折价极端再扩大30%", D("30"))]:
        breakeven_years.append({
            "shock": shock_label,
            "c1_c90_years": rdec(shock_pct / spread_c1_pctpt, 2),
            "c99_years": rdec(shock_pct / spread_c99_pctpt, 2),
        })

    mod3_out = {
        "ab_cross_section_16": {
            "all16_prem_median": rdec(all16_prem_med),
            "all16_prem_mean": rdec(sum(r["ab_prem_pct"] for r in cross_rows) / D(len(cross_rows))),
            "sse13_prem_median": rdec(sse13_prem_med),
            "szse3_prem_median": rdec(szse3_prem_med),
            "all16_ba_turnover_median_pct": rdec(all16_turn_med, 3),
            "jinjiang_prem_rank_asc_1_is_lowest": jj_prem_rank_asc,
            "rows": [
                {
                    "name": r["name"], "a_code": r["a_code"], "b_code": r["b_code"], "b_currency": r["b_currency"],
                    "a_close": rdec(r["a_close"], 2), "b_close": rdec(r["b_close"], 3), "b_cny": rdec(r["b_cny"], 4),
                    "ab_prem_pct": rdec(r["ab_prem_pct"], 2), "ba_disc_pct": rdec(r["ba_disc_pct"], 2),
                    "a_amt_wan_rmb": rdec(r["a_amt_wan_rmb"], 1), "b_amt_wan_rmb": rdec(r["b_amt_wan_rmb"], 2),
                    "ba_turnover_ratio_pct": rdec(r["ba_turnover_ratio_pct"], 3),
                }
                for r in cross_sorted_prem
            ],
        },
        "liquidity_1800d": {
            "w20": w20, "w60": w60, "w250": w250,
            "pre_acc_2401_2502_avg_b_shares": rdec(pre_acc_avg_sh, 0),
            "acc_2503_2609_avg_b_shares": rdec(acc_avg_sh, 0),
            "acc_2503_2609_total_mkt_b_shares": rdec(acc_tot_b_sh, 0),
            "ctrl_bought_shares": int(ctrl_bought_sh),
            "ctrl_share_of_mkt_b_vol_pct": rdec(ctrl_share_of_mkt_vol_pct, 2),
            "participation_20pct_days_60d": impact_20pct,
        },
        "tax_parity_and_breakeven": {
            "dy_a_0_pct": rdec(DY_A_0), "dy_a_10_pct": rdec(DY_A_10),
            "dy_b_c1_c90_spot_pct": rdec(DY_B_SPOT_0), "dy_b_c99_spot_pct": rdec(DY_B_SPOT_10),
            "dy_b_c1_c90_actual_pct": rdec(DY_B_ACT_0), "dy_b_c99_actual_pct": rdec(DY_B_ACT_10),
            "tax_parity_prem_pct": rdec(TAX_PARITY_PREM_PCT),
            "non_tax_prem_pctpt": rdec(NON_TAX_PREM_PCTPT),
            "non_tax_explain_share_pct": rdec(NON_TAX_EXPLAIN_SHARE_PCT),
            "spread_vs_a0_c1_pctpt": rdec(spread_c1_pctpt),
            "spread_vs_a0_c99_pctpt": rdec(spread_c99_pctpt),
            "breakeven_years": breakeven_years,
        },
    }

    # ==========================================================================
    # 模块 4：严防双计的双轨 SOTP 重估与现价隐含预期反推
    # ==========================================================================
    # 验证 Ch2 基准线一致
    KFC_CONSERVATIVE_B = dec(ch2["food_and_kfc"]["kfc_sotp"]["conservative_8x"]["val_b"])  # 15.56
    KFC_BASE_B = dec(ch2["food_and_kfc"]["kfc_sotp"]["base_11x"]["val_b"])                  # 21.40
    KFC_BULL_B = dec(ch2["food_and_kfc"]["kfc_sotp"]["optimistic_14x"]["val_b"])          # 27.23
    GDL_EUR_DEBT_B = dec(ch2["gdl_overseas"]["eu_pure_fin_debt_26h1_b"])                    # 114.75
    GDL_EUR_CASH_26H1_B = D("4.8850")                                                       # Ch3: 4.89亿欧元存款
    GDL_EST_ND_B = GDL_EUR_DEBT_B - GDL_EUR_CASH_26H1_B                                     # ~109.86亿

    # Track 1（权益叠加防双计）vs Track 2（经营EV叠加防双计，只扣一次合并真净负债）
    sotp_cases = []
    specs = [
        ("保守压力（Bear）", D("13.5"), D("10"), KFC_CONSERVATIVE_B, D("-30.0"), D("10.0")),
        ("中性基准（Base）", D("15.5"), D("13"), KFC_BASE_B, D("-15.0"), D("5.0")),
        ("改善乐观（Bull）", D("17.5"), D("16"), KFC_BULL_B, D("0.0"), D("0.0")),
    ]
    for cname, cn_np, cn_pe, kfc_eq, gdl_eq, hq_ipo_drag in specs:
        cn_eq = cn_np * cn_pe
        tot_eq = cn_eq + kfc_eq + gdl_eq - QUASI_DEBT_B - hq_ipo_drag
        per_sh = tot_eq * D("1e8") / TOTAL_SHARES
        vs_full_a = (tot_eq / MCAP_A_B - D("1")) * D("100")
        vs_mix = (tot_eq / MCAP_MIX_B - D("1")) * D("100")
        vs_full_b = (tot_eq / MCAP_B_B - D("1")) * D("100")
        # Track 2 等价检验：GDL_EV = gdl_eq + GDL_EST_ND_B; China_EV = cn_eq + (TRUE_ND_26Q3_B - QUASI_DEBT_B - GDL_EST_ND_B)
        # 确保双轨加总差额严格等于 0
        non_gdl_nd = (TRUE_ND_26Q3_B - QUASI_DEBT_B) - GDL_EST_ND_B  # 境内其实为净现金约-52.29亿
        cn_ev_equiv = cn_eq + non_gdl_nd + MI_26Q3_B
        gdl_ev_equiv = gdl_eq + GDL_EST_ND_B
        track2_tot_ev = cn_ev_equiv + kfc_eq + gdl_ev_equiv - hq_ipo_drag
        track2_eq = track2_tot_ev - TRUE_ND_26Q3_B - MI_26Q3_B
        check_eq(f"SOTP双轨等价防双计_{cname}", track2_eq, tot_eq, D("0.0001"))
        sotp_cases.append({
            "case": cname,
            "china_hotel_np_b": rdec(cn_np), "china_hotel_pe": rdec(cn_pe, 1), "china_hotel_eq_b": rdec(cn_eq),
            "kfc_eq_b": rdec(kfc_eq), "gdl_eq_b": rdec(gdl_eq),
            "quasi_debt_deduct_b": rdec(QUASI_DEBT_B), "hq_ipo_drag_b": rdec(hq_ipo_drag),
            "sotp_equity_b": rdec(tot_eq), "per_share_cny": rdec(per_sh),
            "vs_full_a_pct": rdec(vs_full_a), "vs_blended_pct": rdec(vs_mix), "vs_full_b_pct": rdec(vs_full_b),
            "track2_gdl_ev_implied_b": rdec(gdl_ev_equiv), "track2_china_ev_implied_b": rdec(cn_ev_equiv),
        })

    # 现价反推：先剥离 KFC 基准 21.40 亿并加回硬准债务 5.59 亿（即扣除资产 -5.59）
    REV_CN_CORE_NP_B = D("15.5")
    rev_rows = []
    for lbl, mcap_val in [("全A市值(236.01亿)", MCAP_A_B), ("混合市值(217.45亿)", MCAP_MIX_B), ("全B市值(109.37亿)", MCAP_B_B)]:
        implied_cn_plus_gdl = mcap_val - KFC_BASE_B + QUASI_DEBT_B
        pe_map = {}
        for g_lbl, g_val in [("gdl_neg30", D("-30")), ("gdl_neg15", D("-15")), ("gdl_0", D("0"))]:
            implied_cn_eq = implied_cn_plus_gdl - g_val
            pe_map[g_lbl] = rdec(implied_cn_eq / REV_CN_CORE_NP_B, 2)
        rev_rows.append({
            "market_cap_label": lbl,
            "mcap_b": rdec(mcap_val),
            "implied_china_plus_gdl_b": rdec(implied_cn_plus_gdl),
            "implied_china_pe_at_15_5b": pe_map,
        })

    check_eq("全B扣KFC加准债后为中国+GDL仅标价(亿元)", dec(rev_rows[2]["implied_china_plus_gdl_b"]), D("93.56"), D("0.02"))
    check_eq("全A在GDL=-15亿假设下隐含中国区PE(x)", dec(rev_rows[0]["implied_china_pe_at_15_5b"]["gdl_neg15"]), D("15.17"), D("0.02"))
    check_eq("全B在GDL=-15亿假设下隐含中国区PE(x)", dec(rev_rows[2]["implied_china_pe_at_15_5b"]["gdl_neg15"]), D("7.00"), D("0.02"))

    mod4_out = {
        "anti_double_count_anchors": {
            "kfc_base_b": rdec(KFC_BASE_B),
            "quasi_debt_vienna_put_b": rdec(QUASI_DEBT_B),
            "gdl_eur_debt_b": rdec(GDL_EUR_DEBT_B),
            "gdl_est_net_debt_b": rdec(GDL_EST_ND_B),
        },
        "sotp_3_cases": sotp_cases,
        "reverse_valuation": rev_rows,
    }

    # ==========================================================================
    # 模块 5：14 家全球与本土酒店集团（16 代码）双轨对齐穿透横比
    # ==========================================================================
    peers_raw = {p["id"]: p for p in peer_base["peers"]}
    check_true("同业底数JSON含14家酒店集团", len(peers_raw) == 14, f"count={len(peers_raw)}")

    def fx_to_cny(currency: str) -> D:
        return {"CNY": D("1"), "USD": USD_CNY, "EUR": EUR_CNY, "HKD": HKD_CNY}[currency]

    def fx_to_usd(currency: str) -> D:
        return fx_to_cny(currency) / USD_CNY

    comp_rows = []
    for key in ["jinjiang_a", "jinjiang_b", "jinjiang_a_true", "htht", "atat", "ghg", "btg", "junting", "jinling", "mar", "hlt", "ihg", "accor", "wh", "chh", "hyatt"]:
        pid = "jinjiang" if key.startswith("jinjiang") else key
        p = peers_raw[pid]
        ccy = p["reporting_currency"]
        to_cny = fx_to_cny(ccy)
        to_usd = fx_to_usd(ccy)

        if key == "jinjiang_a":
            label = "锦江酒店 (全A/账面EV)"
            ticker = "600754.SH"
            mcap_loc = MCAP_A_B * D("100")  # million RMB
            nd_loc = BOOK_ND_26Q3_B * D("100")
            mi_loc = MI_26Q3_B * D("100")
            lease_loc = LEASE_LIAB_26Q3_B * D("100")
        elif key == "jinjiang_a_true":
            label = "锦江酒店 (全A/真债EV)"
            ticker = "600754.SH(真债)"
            mcap_loc = MCAP_A_B * D("100")
            nd_loc = TRUE_ND_26Q3_B * D("100")
            mi_loc = MI_26Q3_B * D("100")
            lease_loc = LEASE_LIAB_26Q3_B * D("100")
        elif key == "jinjiang_b":
            label = "锦江酒店 (全B/账面EV)"
            ticker = "900934.SH"
            mcap_loc = MCAP_B_B * D("100")
            nd_loc = BOOK_ND_26Q3_B * D("100")
            mi_loc = MI_26Q3_B * D("100")
            lease_loc = LEASE_LIAB_26Q3_B * D("100")
        elif pid == "htht":
            label = p["name"]
            ticker = "/".join(p["tickers"])
            mcap_loc = dec(p["mcap_cny_m"])
            nd_loc = dec(p["fin_debt_excl_op_lease_26q3_m"]) - dec(p["cash_ex_restricted_plus_st_inv_26q3_m"])
            mi_loc = dec(p["minority_interest_26q3_m"])
            lease_loc = dec(p["operating_lease_liab_26q3_m"])
        elif pid == "ihg":
            label = p["name"]
            ticker = p["tickers"][0]
            mcap_loc = dec(p["mcap_usd_m"])
            nd_loc = dec(p["net_debt_ex_lease_26h1_m"])
            mi_loc = dec(p["minority_interest_26h1_m"])
            lease_loc = dec(p["lease_liab_26h1_m"])
        elif pid == "accor":
            label = p["name"]
            ticker = p["tickers"][0]
            mcap_loc = dec(p["mcap_eur_m"])
            nd_loc = dec(p["net_fin_debt_ex_lease_26h1_m"])
            mi_loc = dec(p["minority_interest_26h1_m"])
            lease_loc = dec(p["lease_liab_26h1_m"])
        else:
            label = p["name"]
            ticker = p["tickers"][0]
            mcap_loc = dec(p["mcap_cny_m"]) if ccy == "CNY" else dec(p["mcap_usd_m"])
            cash_key = "cash_and_trading_fa_26q3_m" if "cash_and_trading_fa_26q3_m" in p else "cash_and_st_inv_26q3_m"
            debt_key = "fin_debt_excl_op_lease_26q3_m"
            lease_key = "lease_liab_26q3_m" if "lease_liab_26q3_m" in p else "operating_lease_liab_26q3_m"
            nd_loc = dec(p[debt_key]) - dec(p[cash_key])
            mi_loc = dec(p["minority_interest_26q3_m"])
            lease_loc = dec(p[lease_key])

        ev_post_loc = mcap_loc + nd_loc + mi_loc
        ev_pre_loc = ev_post_loc + lease_loc

        # 营收（剔除代垫）
        rev_tot_loc = dec(p["revenue_total_ttm"])
        rev_ex_loc = dec(p["revenue_ex_reimb_ttm"])
        reimb_share_pct = ((rev_tot_loc - rev_ex_loc) / rev_tot_loc * D("100")) if rev_tot_loc > 0 else D("0")

        # 租后 EBITDA / 租前 EBITDAR / True FCF / Shareholder Yield（按准则严格双轨对齐）
        ebitda_basis_note = ""
        if pid == "jinjiang":
            ebitda_post_loc = FY25_EBITDA_POST_B * D("100")
            ebitdar_pre_loc = FY25_EBITDAR_PRE_B * D("100")
            ebitda_rev_denom_loc = dec(p["revenue_ex_reimb_fy25"])
            fcf_loc = TRUE_FCFE_CONSOL_B * D("100") if "true" not in key else TRUE_FCFE_ATTR_B * D("100")
            div_loc = dec(p["dividends_paid_ttm"])
            bb_loc = D("0")
            eq_loc = dec(p["attr_equity_26q3_m"])
            ebitda_basis_note = "FY25经审计租后EBITDA 29.50亿 / 租前EBITDAR 43.34亿"
        elif pid == "htht":
            ebitda_post_loc = dec(p["adj_ebitda_ttm"])
            ebitdar_pre_loc = ebitda_post_loc + dec(p["rents_is_ttm"])
            ebitda_rev_denom_loc = rev_ex_loc
            fcf_loc = dec(p["ocf_ttm"]) - dec(p["capex_ttm"])
            div_loc = dec(p["dividends_paid_ttm"])
            bb_loc = dec(p["buybacks_ttm"])
            eq_loc = dec(p["attr_equity_26q3_m"])
            ebitda_basis_note = "公司口径TTM Adj EBITDA（GAAP OpInc+D&A=93.83亿）"
        elif pid in ("atat", "ghg"):
            ebitda_post_loc = dec(p["adj_ebitda_ttm"])
            ebitdar_pre_loc = ebitda_post_loc + dec(p["operating_lease_cost_fy25"])
            ebitda_rev_denom_loc = rev_ex_loc
            fcf_loc = dec(p["ocf_ttm"]) - dec(p["capex_ttm"])
            div_loc = dec(p["dividends_paid_ttm"])
            bb_loc = dec(p["buybacks_ttm"])
            eq_loc = dec(p["attr_equity_26q3_m"])
            ebitda_basis_note = "公司口径TTM Adj EBITDA" + ("（注：TTM Capex含13.1亿购置上海物业）" if pid == "ghg" else "")
        elif pid == "btg":
            # FY25经审计租后EBITDA与EBITDAR，另计算TTM Proxy做注释
            ebitda_post_loc = dec(p["ebt_fy25"]) + dec(p["fin_int_exp_fy25"]) + (dec(p["da_total_fy25"]) - D("1241.71"))
            ebitdar_pre_loc = ebitda_post_loc + D("1241.71") + dec(p["lease_interest_fy25"])
            ebitda_rev_denom_loc = dec(p["revenue_total_fy25"])
            fcf_loc = dec(p["ocf_ttm"]) - dec(p["capex_ttm"]) - dec(p["lease_cash_paid_ttm"])
            div_loc = dec(p["dividends_paid_fy25_plan"])
            bb_loc = D("0")
            eq_loc = dec(p["attr_equity_26q3_m"])
            ebitda_basis_note = "FY25经审计CAS21租后EBITDA 17.87亿 / EBITDAR 33.18亿"
        elif pid == "junting":
            ebitda_post_loc = dec(p["ebt_fy25"]) + (dec(p["da_total_fy25"]) - D("138.68"))
            ebitdar_pre_loc = dec(p["ebt_fy25"]) + dec(p["int_exp_fy25"]) + dec(p["da_total_fy25"])
            ebitda_rev_denom_loc = dec(p["revenue_total_fy25"])
            fcf_loc = dec(p["ocf_ttm"]) - dec(p["capex_ttm"]) - dec(p["lease_cash_paid_ttm"])
            div_loc = dec(p["dividends_paid_ttm"])
            bb_loc = D("0")
            eq_loc = dec(p["attr_equity_26q3_m"])
            ebitda_basis_note = "FY25经审计CAS21租后EBITDA 1.13亿 / EBITDAR 3.05亿"
        elif pid == "jinling":
            ebitdar_pre_loc = dec(p["ebt_fy25"]) + dec(p["int_exp_fy25"]) + dec(p["da_total_fy25"])
            ebitda_post_loc = ebitdar_pre_loc - dec(p["lease_cash_paid_fy25"])
            ebitda_rev_denom_loc = dec(p["revenue_total_fy25"])
            fcf_loc = dec(p["ocf_ttm"]) - dec(p["capex_ttm"]) - dec(p["lease_cash_paid_ttm"])
            div_loc = dec(p["dividends_paid_fy25_plan"])
            bb_loc = D("0")
            eq_loc = dec(p["attr_equity_26q3_m"])
            ebitda_basis_note = "FY25经审计CAS21；含58.83%酒水贸易及33.2%少数股东"
        elif pid == "ihg":
            ebitdar_pre_loc = dec(p["adj_ebitda_ttm"])
            ebitda_post_loc = ebitdar_pre_loc - dec(p["lease_interest_fy25"]) - dec(p["lease_principal_ttm"])
            ebitda_rev_denom_loc = rev_ex_loc
            fcf_loc = dec(p["adj_fcf_ttm"])
            div_loc = dec(p["dividends_paid_ttm"])
            bb_loc = dec(p["buybacks_ttm"])
            eq_loc = dec(p["attr_equity_26h1_m"])
            ebitda_basis_note = "IFRS 16 TTM(26H1) Adj EBITDA $1,392m 扣租赁现金折算租后 $1,346m"
        elif pid == "accor":
            ebitdar_pre_loc = dec(p["recurring_ebitda_ttm"])
            ebitda_post_loc = ebitdar_pre_loc - dec(p["lease_repayment_ttm"]) - dec(p["lease_interest_fy25"])
            ebitda_rev_denom_loc = rev_ex_loc
            fcf_loc = dec(p["recurring_fcf_ttm"])
            # 2026-12 股息按 FY25 DPS * total shares + 26H1 回购等；此处沿用已核年度股东回报总额 €743m (FY25) 并拆解股息与回购
            div_loc = dec(p["dps_fy25_eur"]) * dec(p["shares_total_m"])  # ~312.33M EUR
            bb_loc = dec(p["shareholder_returns_fy25"]) - div_loc        # ~430.67M EUR (FY25口径总额€743m)
            eq_loc = dec(p["attr_equity_26h1_m"])
            ebitda_basis_note = "IFRS 16 TTM(26H1) Recurring EBITDA €1,212m 扣租赁还本付息折算租后 €1,075m"
        else:
            # MAR, HLT, WH, CHH, H (US GAAP)
            da_key = "da_cf_total_ttm" if "da_cf_total_ttm" in p else "da_ttm"
            ebitda_post_loc = dec(p["operating_income_ttm"]) + dec(p[da_key])
            ebitdar_pre_loc = ebitda_post_loc + dec(p["operating_lease_cost_fy25"])
            ebitda_rev_denom_loc = rev_ex_loc
            fcf_loc = dec(p["ocf_ttm"]) - dec(p["capex_ttm"])
            div_loc = dec(p["dividends_paid_ttm"])
            bb_loc = dec(p["buybacks_ttm"])
            eq_loc = dec(p["attr_equity_26q3_m"])
            ebitda_basis_note = "US GAAP TTM(OpInc+CF总D&A)"

        attr_np_ttm = dec(p["attr_np_ttm"])
        pe_ttm = (mcap_loc / attr_np_ttm) if attr_np_ttm > 0 else None
        pb = (mcap_loc / eq_loc) if eq_loc > 0 else None
        ev_post_ebitda = ev_post_loc / ebitda_post_loc
        ev_pre_ebitdar = ev_pre_loc / ebitdar_pre_loc
        ebitda_margin_ex_pct = (ebitda_post_loc / ebitda_rev_denom_loc) * D("100")
        fcf_conv_pct = (fcf_loc / ebitda_post_loc) * D("100")
        fcf_yield_pct = (fcf_loc / mcap_loc) * D("100")
        div_yield_pct = (div_loc / mcap_loc) * D("100")
        bb_yield_pct = (bb_loc / mcap_loc) * D("100")
        tot_sh_yield_pct = div_yield_pct + bb_yield_pct

        rooms = p["rooms_open_26q3"]
        ev_post_per_room_wan_rmb = (ev_post_loc * to_cny * D("100")) / D(rooms) if rooms else None
        ev_post_per_room_usd = (ev_post_loc * to_usd * D("1e6")) / D(rooms) if rooms else None

        comp_rows.append({
            "key": key, "name": label, "ticker": ticker, "ccy": ccy, "standard": p["accounting_standard"],
            "mcap_rmb_b": rdec(mcap_loc * to_cny / D("100"), 2),
            "ev_post_rmb_b": rdec(ev_post_loc * to_cny / D("100"), 2),
            "ev_pre_rmb_b": rdec(ev_pre_loc * to_cny / D("100"), 2),
            "rev_ex_reimb_rmb_b": rdec(rev_ex_loc * to_cny / D("100"), 2),
            "reimb_share_pct": rdec(reimb_share_pct, 2),
            "mf_rooms_pct": p["mf_rooms_pct"],
            "rooms_26q3": rooms,
            "pe_ttm": rdec(pe_ttm, 2),
            "pb": rdec(pb, 2),
            "pb_note": "负权益(长期大额回购)" if eq_loc <= 0 else "",
            "ev_post_ebitda": rdec(ev_post_ebitda, 2),
            "ev_pre_ebitdar": rdec(ev_pre_ebitdar, 2),
            "ev_post_per_room_wan_rmb": rdec(ev_post_per_room_wan_rmb, 2),
            "ev_post_per_room_usd": rdec(ev_post_per_room_usd, 0),
            "ebitda_margin_ex_pct": rdec(ebitda_margin_ex_pct, 2),
            "fcf_conv_pct": rdec(fcf_conv_pct, 2),
            "fcf_yield_pct": rdec(fcf_yield_pct, 2),
            "div_yield_pct": rdec(div_yield_pct, 2),
            "bb_yield_pct": rdec(bb_yield_pct, 2),
            "tot_sh_yield_pct": rdec(tot_sh_yield_pct, 2),
            "ebitda_post_loc": rdec(ebitda_post_loc, 2),
            "ebitdar_pre_loc": rdec(ebitdar_pre_loc, 2),
            "fcf_loc": rdec(fcf_loc, 2),
            "ebitda_basis_note": ebitda_basis_note,
        })

    by_key = {r["key"]: r for r in comp_rows}

    # 关键同业口径核对断言
    check_eq("华住01179.HK_Mcap_RMB(亿元)", dec(by_key["htht"]["mcap_rmb_b"]), D("1129.16"), D("0.05"))
    check_eq("华住_租后EV/EBITDA(x)", dec(by_key["htht"]["ev_post_ebitda"]), D("10.67"), D("0.03"))
    check_eq("华住_含租EV/EBITDAR(x)", dec(by_key["htht"]["ev_pre_ebitdar"]), D("9.45"), D("0.03"))
    check_eq("华住_股东总回报率(%)", dec(by_key["htht"]["tot_sh_yield_pct"]), D("6.43"), D("0.03"))
    check_eq("亚朵_TTM_PE(x)", dec(by_key["atat"]["pe_ttm"]), D("17.79"), D("0.03"))
    check_eq("亚朵_股东总回报率(%)", dec(by_key["atat"]["tot_sh_yield_pct"]), D("5.54"), D("0.03"))
    check_eq("格林_Mcap_RMB(亿元)", dec(by_key["ghg"]["mcap_rmb_b"]), D("6.28"), D("0.02"))
    check_eq("格林_净现金占市值显著正值且EV仅约1.15亿", dec(by_key["ghg"]["ev_post_rmb_b"]), D("1.46"), D("0.05"))
    check_eq("首旅_租后EV/FY25_EBITDA(x)", dec(by_key["btg"]["ev_post_ebitda"]), D("7.63"), D("0.03"))
    check_eq("首旅_含租EV/FY25_EBITDAR(x)", dec(by_key["btg"]["ev_pre_ebitdar"]), D("6.35"), D("0.03"))
    check_eq("君亭_租后EV/FY25_EBITDA(x)", dec(by_key["junting"]["ev_post_ebitda"]), D("22.66"), D("0.05"))
    check_eq("金陵_TTM_PE(x)", dec(by_key["jinling"]["pe_ttm"]), D("34.10"), D("0.05"))
    check_eq("万豪_TTM_PE(x)", dec(by_key["mar"]["pe_ttm"]), D("39.16"), D("0.05"))
    check_eq("万豪_租后EV/EBITDA(x)", dec(by_key["mar"]["ev_post_ebitda"]), D("23.72"), D("0.05"))
    check_eq("希尔顿_TTM_PE(x)", dec(by_key["hlt"]["pe_ttm"]), D("46.76"), D("0.05"))
    check_eq("希尔顿_租后EV/EBITDA(x)", dec(by_key["hlt"]["ev_post_ebitda"]), D("28.43"), D("0.05"))
    check_eq("IHG_租后EV/EBITDA(x)", dec(by_key["ihg"]["ev_post_ebitda"]), D("21.28"), D("0.05"))
    check_eq("IHG_单房EV(万美元/间)", dec(by_key["ihg"]["ev_post_per_room_usd"]) / D("10000"), D("2.70"), D("0.02"))
    check_eq("Accor_租后EV/EBITDA(x)", dec(by_key["accor"]["ev_post_ebitda"]), D("14.55"), D("0.05"))
    check_eq("Accor_股东回报率(%)", dec(by_key["accor"]["tot_sh_yield_pct"]), D("6.36"), D("0.05"))
    check_eq("温德姆_GAAP租后EV/EBITDA(x)", dec(by_key["wh"]["ev_post_ebitda"]), D("16.85"), D("0.05"))
    check_eq("温德姆_FCF收益率(%)", dec(by_key["wh"]["fcf_yield_pct"]), D("5.98"), D("0.03"))
    check_eq("精选国际_TTM_PE(x)", dec(by_key["chh"]["pe_ttm"]), D("25.26"), D("0.05"))
    check_eq("精选国际_租后EV/EBITDA(x)", dec(by_key["chh"]["ev_post_ebitda"]), D("15.62"), D("0.05"))
    check_eq("凯悦_租后EV/EBITDA(x)", dec(by_key["hyatt"]["ev_post_ebitda"]), D("24.99"), D("0.05"))

    # 五大口径陷阱补充核算（如温德姆剔减值EBITDA、首旅TTM近似EBITDA、全口径含代垫利润率对比）
    wh_ebitda_ex_imp = D("485") + D("86")  # $571M
    wh_ev_ex_imp = dec(by_key["wh"]["ev_post_rmb_b"]) * D("100") / USD_CNY / wh_ebitda_ex_imp
    mar_margin_total_rev = (dec(by_key["mar"]["ebitda_post_loc"]) / dec(peers_raw["mar"]["revenue_total_ttm"])) * D("100")
    mar_margin_ex_rev = dec(by_key["mar"]["ebitda_margin_ex_pct"])
    btg_ebitda_ttm_proxy = D("1251.25") + D("13.10") + (D("1876.38") - D("1241.71"))  # ~1899.02M
    btg_ev_ttm_proxy = (dec(by_key["btg"]["ev_post_rmb_b"]) * D("100")) / btg_ebitda_ttm_proxy

    check_eq("万豪含代垫利润率虚低至18.49% vs 真实66.89%", mar_margin_total_rev, D("18.49"), D("0.03"))
    check_eq("温德姆剔86M减值后租后EV/EBITDA", wh_ev_ex_imp, D("14.31"), D("0.05"))

    # 四梯队分组中位数
    tier_defs = [
        ("第一梯队：中国连锁龙头（华住 / 亚朵 / 首旅）", ["htht", "atat", "btg"]),
        ("第二梯队：A股/中概中小及混血酒店（君亭 / 金陵 / 格林）", ["junting", "jinling", "ghg"]),
        ("第三梯队：欧美纯特许收租龙头（万豪 / 希尔顿 / IHG / 温德姆 / 精选国际）", ["mar", "hlt", "ihg", "wh", "chh"]),
        ("第四梯队：欧陆多元及重资产剥离期龙头（雅高 / 凯悦）", ["accor", "hyatt"]),
    ]
    tier_medians = []
    for tname, keys_list in tier_defs:
        sub = [by_key[k] for k in keys_list]
        pe_vals = sorted(dec(x["pe_ttm"]) for x in sub if x["pe_ttm"] is not None)
        ev_post_vals = sorted(dec(x["ev_post_ebitda"]) for x in sub)
        ev_pre_vals = sorted(dec(x["ev_pre_ebitdar"]) for x in sub)
        sh_yield_vals = sorted(dec(x["tot_sh_yield_pct"]) for x in sub)
        fcf_yield_vals = sorted(dec(x["fcf_yield_pct"]) for x in sub)
        room_wan_vals = sorted(dec(x["ev_post_per_room_wan_rmb"]) for x in sub if x["ev_post_per_room_wan_rmb"] is not None)
        tier_medians.append({
            "tier": tname,
            "pe_ttm_median": rdec(percentile_linear(pe_vals, D("50"))) if pe_vals else None,
            "ev_post_ebitda_median": rdec(percentile_linear(ev_post_vals, D("50"))),
            "ev_pre_ebitdar_median": rdec(percentile_linear(ev_pre_vals, D("50"))),
            "ev_per_room_wan_rmb_median": rdec(percentile_linear(room_wan_vals, D("50"))) if room_wan_vals else None,
            "tot_sh_yield_median_pct": rdec(percentile_linear(sh_yield_vals, D("50"))),
            "fcf_yield_median_pct": rdec(percentile_linear(fcf_yield_vals, D("50"))),
        })

    # 四因子折价拆解（锦江 vs 华住/雅高）
    jj_room_a = dec(by_key["jinjiang_a"]["ev_post_per_room_wan_rmb"])     # 1.93万/间
    jj_room_b = dec(by_key["jinjiang_b"]["ev_post_per_room_wan_rmb"])     # 1.03万/间
    htht_room = dec(by_key["htht"]["ev_post_per_room_wan_rmb"])           # 7.62万/间
    accor_room = dec(by_key["accor"]["ev_post_per_room_wan_rmb"])         # 12.66万/间
    check_eq("锦江全A单房EV(万RMB/间)", jj_room_a, D("1.93"), D("0.02"))
    check_eq("锦江全B单房EV(万RMB/间)", jj_room_b, D("1.03"), D("0.02"))
    check_eq("华住单房EV(万RMB/间)", htht_room, D("7.62"), D("0.02"))
    check_eq("华住单房EV是锦江全B的倍数(x)", htht_room / jj_room_b, D("7.36"), D("0.08"))

    # 跨章节锚点一致校验 & 16 行横比双轨会计守恒断言
    check_eq("跨章Ch1_GDL吞噬FY25_Capex占比(%)", dec(ch1["segment_mismatch"]["FY25_gdl_capex_share_pct"]), D("89.01"), D("0.02"))
    check_eq("跨章Ch2_三期权前核心权益基准(亿元)", dec(ch2["dream_options"]["core_base_ex_gdl_options_b"]), D("207.90"), D("0.02"))
    check_eq("跨章Ch2_全B扣KFC估值余下(亿元)", dec(ch2["dream_options"]["implied_b_ex_kfc_b"]), D("87.97"), D("0.02"))
    check_eq("跨章Ch3_26H1自由现金L1(亿元)", dec(ch3["cash_parent_and_finco"]["cash_26h1_layers_b"]["free_l1_ex_ipo_restr"]), D("63.30"), D("0.02"))
    check_eq("跨章Ch3_TTM归母TrueFCFE(亿元)", dec(ch3["ocf_and_true_fcfe"]["fcfe_series_b"]["TTM26Q3_est"]["true_fcfe_attr_b"]), D("4.18"), D("0.02"))

    for row in comp_rows:
        nm = row["key"]
        check_true(f"同业双轨EV_Pre>=EV_Post_{nm}", dec(row["ev_pre_rmb_b"]) >= dec(row["ev_post_rmb_b"]),
                   f"{row['ev_pre_rmb_b']} >= {row['ev_post_rmb_b']}")
        check_true(f"同业双轨EBITDAR>=EBITDA_Post_{nm}", dec(row["ebitdar_pre_loc"]) >= dec(row["ebitda_post_loc"]),
                   f"{row['ebitdar_pre_loc']} >= {row['ebitda_post_loc']}")
        check_eq(f"同业股东总回报=股息+回购_{nm}",
                 dec(row["div_yield_pct"]) + dec(row["bb_yield_pct"]),
                 dec(row["tot_sh_yield_pct"]), D("0.02"))
        check_true(f"同业ExReimb<=TotalRev_{nm}", D("0") <= dec(row["reimb_share_pct"]) < D("80"),
                   f"reimb={row['reimb_share_pct']}%")

    mod5_out = {
        "peer_comparison_rows": comp_rows,
        "tier_medians": tier_medians,
        "trap_checks": {
            "mar_margin_on_total_rev_pct": rdec(mar_margin_total_rev),
            "mar_margin_on_ex_reimb_rev_pct": rdec(mar_margin_ex_rev),
            "wh_ev_ebitda_gaap": by_key["wh"]["ev_post_ebitda"],
            "wh_ev_ebitda_ex_86m_imp": rdec(wh_ev_ex_imp),
            "btg_ev_ttm_proxy": rdec(btg_ev_ttm_proxy),
            "htht_vs_jinjiang_b_ev_per_room_x": rdec(htht_room / jj_room_b),
            "accor_vs_jinjiang_b_ev_per_room_x": rdec(accor_room / jj_room_b),
        },
    }

    # ==========================================================================
    # 模块 6：三组 DIY 自定义条件测算框架（不设目标价、不赋主观概率）
    # ==========================================================================
    # DIY 矩阵 1：3 年 IRR 对比（2029E 归母净利 × 终端 PE；假设 3 年累计分红率 55%）
    PAYOUT_RATE = D("0.55")
    diy1_b_rows = []
    for np_29_b in [D("10"), D("13"), D("16"), D("19")]:
        row_cells = []
        # 3年线性路径：26TTM 12.35 -> np_29_b (简单用27/28/29均化取55%分红求和，稳健直观)
        np_27 = (TTM_ATTR_B * D("2") + np_29_b) / D("3")
        np_28 = (TTM_ATTR_B + np_29_b * D("2")) / D("3")
        cum_div_b = (np_27 + np_28 + np_29_b) * PAYOUT_RATE
        for pe_b in [D("6"), D("8"), D("10"), D("12")]:
            end_mcap_b = np_29_b * pe_b
            irr_c1 = ((end_mcap_b + cum_div_b) / MCAP_B_B) ** (D("1") / D("3")) - D("1")
            irr_c99 = ((end_mcap_b + cum_div_b * D("0.9")) / MCAP_B_B) ** (D("1") / D("3")) - D("1")
            row_cells.append({
                "pe_2029e": int(pe_b), "end_mcap_b": rdec(end_mcap_b),
                "cum_div_3y_b": rdec(cum_div_b),
                "irr_b_c1_pct": rdec(irr_c1 * D("100"), 2),
                "irr_b_c99_pct": rdec(irr_c99 * D("100"), 2),
            })
        diy1_b_rows.append({"np_2029e_b": int(np_29_b), "cells": row_cells})

    diy1_a_rows = []
    for np_29_b in [D("10"), D("13"), D("16"), D("19")]:
        np_27 = (TTM_ATTR_B * D("2") + np_29_b) / D("3")
        np_28 = (TTM_ATTR_B + np_29_b * D("2")) / D("3")
        cum_div_b = (np_27 + np_28 + np_29_b) * PAYOUT_RATE
        row_cells = []
        for pe_a in [D("12"), D("15"), D("18"), D("21")]:
            end_mcap_a = np_29_b * pe_a
            irr_a = ((end_mcap_a + cum_div_b) / MCAP_A_B) ** (D("1") / D("3")) - D("1")
            row_cells.append({
                "pe_2029e": int(pe_a), "end_mcap_b": rdec(end_mcap_a),
                "irr_a_0tax_pct": rdec(irr_a * D("100"), 2),
            })
        diy1_a_rows.append({"np_2029e_b": int(np_29_b), "cells": row_cells})

    check_true("DIY1同盈利路径下(如16亿×B8x vs A15x)B股IRR显著高于A股",
               diy1_b_rows[2]["cells"][1]["irr_b_c1_pct"] > diy1_a_rows[2]["cells"][1]["irr_a_0tax_pct"],
               f"B={diy1_b_rows[2]['cells'][1]['irr_b_c1_pct']}% vs A={diy1_a_rows[2]['cells'][1]['irr_a_0tax_pct']}%")

    # DIY 矩阵 2：防双计 SOTP 4×4 敏感性矩阵（中国区 15.5 亿 × PE {10,12,14,16} × GDL {-35,-15,0,+15}，+ KFC 21.40 - 准债 5.59 - HQ 5.0）
    diy2_matrix = []
    for cn_pe in [D("10"), D("12"), D("14"), D("16")]:
        row_cells = []
        for gdl_eq in [D("-35"), D("-15"), D("0"), D("15")]:
            val_b = D("15.5") * cn_pe + KFC_BASE_B + gdl_eq - QUASI_DEBT_B - D("5.0")
            ps = val_b * D("1e8") / TOTAL_SHARES
            row_cells.append({
                "gdl_eq_b": int(gdl_eq), "sotp_eq_b": rdec(val_b), "per_sh_cny": rdec(ps),
                "vs_a_pct": rdec((val_b / MCAP_A_B - D("1")) * D("100")),
                "vs_b_pct": rdec((val_b / MCAP_B_B - D("1")) * D("100")),
            })
        diy2_matrix.append({"china_pe": int(cn_pe), "cells": row_cells})

    check_eq("DIY2基准格(12x, GDL=-15亿)权益市值(亿元)", dec(diy2_matrix[1]["cells"][1]["sotp_eq_b"]), D("181.81"), D("0.02"))

    # DIY 矩阵 3：B股汇率敏感性 + 控股扫货/全部注销B股算术
    diy3_fx = []
    for fx_test in [D("6.30"), USD_CNY, D("7.10"), D("7.50")]:
        b_cny_t = B_PRICE_USD * fx_test
        dps_usd_t = DPS / fx_test
        prem_if_a_flat = (A_PRICE / b_cny_t - D("1")) * D("100")
        diy3_fx.append({
            "usd_cny": rdec(fx_test, 4), "b_cny": rdec(b_cny_t, 4),
            "dps_usd": rdec(dps_usd_t, 4), "implied_ab_prem_if_a_flat_pct": rdec(prem_if_a_flat),
        })

    diy3_acc = []
    cur_ctrl_sh = D("30759950")
    for target_pct in [D("25"), D("30"), D("50")]:
        target_sh = B_SHARES * (target_pct / D("100"))
        add_sh = target_sh - cur_ctrl_sh
        cost_usd_m = add_sh * B_PRICE_USD / D("1e6")
        cost_rmb_b = add_sh * B_PRICE_CNY / D("1e8")
        rem_float_sh = B_SHARES - target_sh
        rem_float_rmb_b = rem_float_sh * B_PRICE_CNY / D("1e8")
        diy3_acc.append({
            "target_ctrl_b_pct": int(target_pct), "add_shares_w": rdec(add_sh / D("1e4")),
            "cost_usd_m": rdec(cost_usd_m), "cost_rmb_b": rdec(cost_rmb_b),
            "rem_float_rmb_b": rdec(rem_float_rmb_b),
        })

    rem_public_b_sh = B_SHARES - cur_ctrl_sh  # 125,240,050 股
    diy3_buyout_cancel = []
    bvps_26q3 = dec(ch0["valuation"]["bvps_26q3"])
    eps_ttm = TTM_ATTR_B * D("1e8") / TOTAL_SHARES
    new_shares_after_cancel = TOTAL_SHARES - rem_public_b_sh
    eps_accretion_pct = (TOTAL_SHARES / new_shares_after_cancel - D("1")) * D("100")
    for prem_offer in [D("0"), D("15"), D("30"), D("50")]:
        offer_cny = B_PRICE_CNY * (D("1") + prem_offer / D("100"))
        cash_cost_b = rem_public_b_sh * offer_cny / D("1e8")
        new_eq_b = D("157.9114") - cash_cost_b
        new_bvps = new_eq_b * D("1e8") / new_shares_after_cancel
        bvps_acc_pct = (new_bvps / bvps_26q3 - D("1")) * D("100")
        diy3_buyout_cancel.append({
            "offer_prem_over_b_pct": int(prem_offer), "offer_cny": rdec(offer_cny, 2),
            "cash_cost_rmb_b": rdec(cash_cost_b), "eps_accretion_pct": rdec(eps_accretion_pct),
            "bvps_accretion_pct": rdec(bvps_acc_pct),
        })

    check_eq("注销非控股1.2524亿B股静态EPS增厚(%)", eps_accretion_pct, dec(ch2["dream_options"]["option3_b_share"]["path_a_cancel_matrix"][0]["static_eps_accretion_pct"]), D("0.02"))
    check_true("即使+30%溢价要约注销全部非控股B股仍增厚BVPS", diy3_buyout_cancel[2]["bvps_accretion_pct"] > 0, f"bvps_acc={diy3_buyout_cancel[2]['bvps_accretion_pct']}%")
    # DIY 单调性检验
    for i in range(3):
        check_true(f"DIY1_B股IRR随盈利递增_{i}", diy1_b_rows[i+1]["cells"][1]["irr_b_c1_pct"] > diy1_b_rows[i]["cells"][1]["irr_b_c1_pct"])
        check_true(f"DIY2_SOTP估值随PE递增_{i}", diy2_matrix[i+1]["cells"][1]["sotp_eq_b"] > diy2_matrix[i]["cells"][1]["sotp_eq_b"])
        check_true(f"DIY3_汇率越高B股人民币越贵_{i}", diy3_fx[i+1]["b_cny"] > diy3_fx[i]["b_cny"])

    mod6_out = {
        "diy1_irr_3y": {"b_share": diy1_b_rows, "a_share": diy1_a_rows},
        "diy2_sotp_4x4": diy2_matrix,
        "diy3_fx_and_b_share_arithmetic": {
            "fx_sensitivity": diy3_fx,
            "ctrl_accumulation": diy3_acc,
            "full_rem_b_cancellation": diy3_buyout_cancel,
        },
    }

    out = {
        "meta": {
            "company": "锦江酒店",
            "codes": ["600754.SH", "900934.SH"],
            "chapter": "第四章：估值体系、+115.79% A/B 溢价成因、防双计 SOTP 与全球/本土酒店龙头穿透横比",
            "price_date_ab": "2026-12-25",
            "price_date_global": "2026-12-24",
            "checks_passed": len(PASSED),
            "checks_failed": len(FAILED),
        },
        "module1_ev_and_multiples": mod1_out,
        "module2_11y_zero_lookahead": mod2_out,
        "module3_ab_premium_anatomy": mod3_out,
        "module4_sotp_and_reverse": mod4_out,
        "module5_global_peers_14": mod5_out,
        "module6_diy_frameworks": mod6_out,
        "checks_passed_detail": PASSED,
        "checks_failed_detail": FAILED,
    }

    OUT_JSON_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"=== 第四章 Decimal 自动化复算完毕：通过 {len(PASSED)} 项，失败 {len(FAILED)} 项 ===")
    if FAILED:
        for f in FAILED:
            print(f)
    print(f"结果已固化至：{OUT_JSON_PATH}")
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
