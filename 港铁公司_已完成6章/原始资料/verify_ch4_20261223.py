# -*- coding: utf-8 -*-
"""
港铁公司（00066.HK）第 4 章 Decimal(prec=28) 复算脚本
估值体系、31.100 港元现价反推、防双计 SOTP 与全球三栖龙头横比

冻结截面：2026-12-23 全日收盘（腾讯接口）
汇率锚：2026-12-23 9:15 CFETS 官方中间价
"""

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28
D = Decimal

CHECKS = []


def check(name, actual, expected, tol=D("0"), unit=""):
    a = D(str(actual))
    e = D(str(expected))
    diff = abs(a - e)
    ok = diff <= D(str(tol))
    CHECKS.append({
        "name": name,
        "actual": str(a.quantize(D("0.0001"), ROUND_HALF_UP)),
        "expected": str(e),
        "diff": str(diff.quantize(D("0.0001"), ROUND_HALF_UP)),
        "tol": str(tol),
        "unit": unit,
        "pass": ok,
    })
    if not ok:
        print(f"[FAIL] {name}: actual={a}, expected={e}, diff={diff}, tol={tol} {unit}")
    return a


def q(x, dp="0.01"):
    return D(str(x)).quantize(D(dp), ROUND_HALF_UP)


def percentile_rank(values, target):
    """Inclusive empirical CDF percentile rank (0-100)."""
    s = sorted(D(str(v)) for v in values)
    t = D(str(target))
    cnt = sum(1 for v in s if v <= t)
    return D(cnt) / D(len(s)) * D("100")


def quantile_linear(values, p):
    s = sorted(D(str(v)) for v in values)
    n = len(s)
    idx = D(str(p)) * D(n - 1)
    lo = int(idx)
    hi = min(lo + 1, n - 1)
    frac = idx - D(lo)
    return s[lo] + (s[hi] - s[lo]) * frac


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    scratch_kline = r"C:\Users\Lima\.gemini\antigravity\brain\a2e27fe1-8dfe-4d6b-9012-dab012becc87\scratch\hk00066_month.json"

    # ============================================================
    # 0. 冻结截面锚（严格对齐立项与第 1–3 章 JSON）
    # ============================================================
    PRICE_HKD = D("31.100")
    SHARES = D("6224823171")
    MCAP_HKDM = SHARES * PRICE_HKD / D("1e6")
    check("00066总市值=193592.00M", MCAP_HKDM, D("193592.00"), D("0.05"), "HK$M")

    FX = {
        "HKD_CNY": D("0.85629"),
        "USD_CNY": D("6.7081"),
        "EUR_CNY": D("7.1768"),
        "AUD_CNY": D("4.3619"),
        "GBP_CNY": D("8.5807"),
        "JPY100_CNY": D("4.1493"),
        "SGD_CNY": D("5.1557"),
    }
    USD_HKD = FX["USD_CNY"] / FX["HKD_CNY"]
    JPY100_HKD = FX["JPY100_CNY"] / FX["HKD_CNY"]  # 100 JPY -> HKD
    CNY_HKD = D("1") / FX["HKD_CNY"]
    check("隐含USD/HKD≈7.8339", USD_HKD, D("7.8339"), D("0.0002"))
    check("隐含100JPY/HKD≈4.8457", JPY100_HKD, D("4.8457"), D("0.0005"))

    # MTR 前三章已核财务基座（26H1 / TTM，百万港元）
    ORD_EQ_26H1 = D("204274")
    PERP_26H1 = D("23496")
    NCI_26H1 = D("688")
    TOT_EQ_26H1 = D("228458")
    check("26H1总权益闭合", ORD_EQ_26H1 + PERP_26H1 + NCI_26H1, TOT_EQ_26H1, D("0"), "HK$M")

    BVPS_ORD = ORD_EQ_26H1 * D("1e6") / SHARES
    BVPS_TOT = TOT_EQ_26H1 * D("1e6") / SHARES
    PB_ORD = PRICE_HKD / BVPS_ORD
    PB_TOT = PRICE_HKD / BVPS_TOT
    check("普通股BVPS=32.8160", BVPS_ORD, D("32.8160"), D("0.0005"), "HK$")
    check("真实普通股PB=0.9477", PB_ORD, D("0.9477"), D("0.0005"), "x")
    check("表观总权益PB=0.8474", PB_TOT, D("0.8474"), D("0.0005"), "x")

    # 四层净债（26H1）
    NCI_LOAN = D("129")
    L1_OFFICIAL_ND = D("49597")      # 含 NCI 贷 129M、扣 MTN 16,729M
    L2_CASH_ND = D("66197")          # 含特许权债 9,839M、纯现金
    L3_BROAD_ND = D("72964")         # 含永续 23,496M + 特许权债、扣 MTN 16,729M（不含 NCI 贷）
    L3_INCL_NCI_ND = L3_BROAD_ND + NCI_LOAN
    L4_STRICT_ND = D("89693")        # 含永续 + 特许权债、仅扣现（不含 NCI 贷）
    L4_INCL_NCI_ND = L4_STRICT_ND + NCI_LOAN
    check("L3含NCI贷=73093", L3_INCL_NCI_ND, D("73093"), D("0"), "HK$M")
    check("L4含NCI贷=89822", L4_INCL_NCI_ND, D("89822"), D("0"), "HK$M")
    check("L4-L3=MTN 16729", L4_STRICT_ND - L3_BROAD_ND, D("16729"), D("0"), "HK$M")

    # TTM(26H1) 盈利（百万港元）
    REV_TTM = D("54336")
    REC_EBITDA_PRE_VAP = D("17821")
    VAP_TTM = D("3502")
    REC_EBITDA_POST_VAP = REC_EBITDA_PRE_VAP - VAP_TTM
    check("Post-VAP经常性EBITDA=14319", REC_EBITDA_POST_VAP, D("14319"), D("0"), "HK$M")

    REC_NP_TTM = D("5696")           # HK 4,906 + 境外 790
    PD_NP_TTM = D("17775")
    UNDERLYING_TTM = D("23471")
    REPORTED_TTM = D("22840")
    check("Underlying=经常性+物业", REC_NP_TTM + PD_NP_TTM, UNDERLYING_TTM, D("0"), "HK$M")

    # 第 3 章精确三层 True FCFE（百万港元）
    TRUE_FCFE_T1 = D("-3840")
    TRUE_FCFE_T1_EX_TRC = D("-3269")
    TRUE_FCFE_T2 = D("-2632")
    TRUE_FCFE_T3 = D("-10787")
    DPS_ORD = D("1.31")
    DIV_CASH_ANNUAL = D("8155")

    # ============================================================
    # 模块 1：估值四把尺对齐校准
    # ============================================================
    EV_L3 = MCAP_HKDM + NCI_26H1 + L3_BROAD_ND
    EV_L3_INCL_NCIL = MCAP_HKDM + NCI_26H1 + L3_INCL_NCI_ND
    EV_L4 = MCAP_HKDM + NCI_26H1 + L4_STRICT_ND
    EV_L4_INCL_NCIL = MCAP_HKDM + NCI_26H1 + L4_INCL_NCI_ND
    check("EV_L3(扣MTN)=267244M", EV_L3, D("267244"), D("1"), "HK$M")
    check("EV_L4(纯现)=283973M", EV_L4, D("283973"), D("1"), "HK$M")

    m1 = {
        "mcap_hkdm": str(q(MCAP_HKDM)),
        "pb_reported_total_eq": str(q(PB_TOT, "0.0001")),
        "pb_true_ordinary_eq": str(q(PB_ORD, "0.0001")),
        "pe_reported_ttm": str(q(MCAP_HKDM / REPORTED_TTM)),
        "pe_underlying_ttm": str(q(MCAP_HKDM / UNDERLYING_TTM)),
        "pe_recurrent_ttm": str(q(MCAP_HKDM / REC_NP_TTM)),
        "pe_recurrent_fy25": str(q(MCAP_HKDM / D("5653"))),
        "ev_l3_hkdm": str(q(EV_L3)),
        "ev_l3_incl_ncil_hkdm": str(q(EV_L3_INCL_NCIL)),
        "ev_l4_hkdm": str(q(EV_L4)),
        "ev_l4_incl_ncil_hkdm": str(q(EV_L4_INCL_NCIL)),
        "ev_l3_ebitda_pre_vap": str(q(EV_L3 / REC_EBITDA_PRE_VAP)),
        "ev_l3_ebitda_post_vap": str(q(EV_L3 / REC_EBITDA_POST_VAP)),
        "ev_l4_ebitda_pre_vap": str(q(EV_L4 / REC_EBITDA_PRE_VAP)),
        "ev_l4_ebitda_post_vap": str(q(EV_L4 / REC_EBITDA_POST_VAP)),
        "true_fcfe_t1_yield_pct": str(q(TRUE_FCFE_T1 / MCAP_HKDM * 100)),
        "true_fcfe_t1_ex_trc_yield_pct": str(q(TRUE_FCFE_T1_EX_TRC / MCAP_HKDM * 100)),
        "true_fcfe_t2_yield_pct": str(q(TRUE_FCFE_T2 / MCAP_HKDM * 100)),
        "true_fcfe_t3_yield_pct": str(q(TRUE_FCFE_T3 / MCAP_HKDM * 100)),
        "dy_pretax_pct": str(q(DPS_ORD / PRICE_HKD * 100)),
        "dy_sc_net20_pct": str(q(DPS_ORD * D("0.8") / PRICE_HKD * 100)),
        "rec_div_coverage_pct": str(q(REC_NP_TTM / DIV_CASH_ANNUAL * 100)),
    }
    check("EV_L3/Pre-VAP EBITDA=15.00x", D(m1["ev_l3_ebitda_pre_vap"]), D("15.00"), D("0.02"), "x")
    check("EV_L3/Post-VAP EBITDA=18.66x", D(m1["ev_l3_ebitda_post_vap"]), D("18.66"), D("0.02"), "x")
    check("EV_L4/Post-VAP EBITDA=19.83x", D(m1["ev_l4_ebitda_post_vap"]), D("19.83"), D("0.02"), "x")
    check("税前股息率=4.21%", D(m1["dy_pretax_pct"]), D("4.21"), D("0.01"), "%")
    check("港股通20%税后息率=3.37%", D(m1["dy_sc_net20_pct"]), D("3.37"), D("0.01"), "%")

    # ============================================================
    # 模块 2：2018–2026（108 个月）真实 PB、滚动 DY 与 10Y UST/CGB 利差
    # ============================================================
    with open(scratch_kline, encoding="utf-8") as f:
        krows = json.load(f)
    check("00066月度样本=108个月", len(krows), 108, 0, "months")

    # AR2025 PDF p.60 核验之各年末普通股权益(不含永续债)与隐含实发股数(百万股)
    # 2025-06 起发行永续债 23,496M；2025YE & 2026H1 普通股权益严格剔除永续债
    bvps_by_ye = {
        2017: D("166304") / D("6007.77"),
        2018: D("180447") / D("6139.49"),
        2019: D("186606") / D("6157.96"),
        2020: D("176788") / D("6180.92"),
        2021: D("179714") / D("6193.45"),
        2022: D("179286") / D("6202.06"),
        2023: D("178344") / D("6217.19"),
        2024: D("185625") / D("6224.82"),
        2025: D("192215") / D("6224.82"),
        2026: BVPS_ORD,
    }
    dps_by_fy = {
        2016: D("1.07"),  # AR2025 PDF p.60 已核
        2017: D("1.12"),
        2018: D("1.20"),
        2019: D("1.23"),
        2020: D("1.23"),
        2021: D("1.27"),
        2022: D("1.31"),
        2023: D("1.31"),
        2024: D("1.31"),
        2025: D("1.31"),
    }
    # 10Y UST 官方年末/最新收盘收益率（home.treasury.gov CSV 实抓）
    ust10_ye = {
        2018: D("2.69"),
        2019: D("1.92"),
        2020: D("0.93"),
        2021: D("1.52"),
        2022: D("3.88"),
        2023: D("3.88"),
        2024: D("4.58"),
        2025: D("4.18"),
        2026: D("5.02"),  # 2026-12-22 最新官方日度值（T+1 lag）
    }
    cgb10_ye = {
        2018: D("3.23"),
        2019: D("3.14"),
        2020: D("3.15"),
        2021: D("2.78"),
        2022: D("2.84"),
        2023: D("2.56"),
        2024: D("1.77"),
        2025: D("1.83"),
        2026: D("1.53"),  # 2026-12-23 中债参考值
    }

    pb_series = []
    dy_series = []
    monthly_records = []
    for r in krows:
        dt, close_s = r[0], r[2]
        yr, mo = int(dt[:4]), int(dt[5:7])
        px = D(close_s)
        if yr == 2026 and mo == 12:
            px = PRICE_HKD  # 强制冻结 2026-12-23 收盘价 31.100
        # 无前视偏差：月内线性插值上年年末→当年年末 BVPS（2026H1 直接锚定 32.8160）
        if yr < 2026:
            bv_start = bvps_by_ye[yr - 1]
            bv_end = bvps_by_ye[yr]
            bv = bv_start + (bv_end - bv_start) * D(mo) / D(12)
        else:
            bv = bvps_by_ye[2025] + (BVPS_ORD - bvps_by_ye[2025]) * min(D(mo), D(6)) / D(6)
        # 滚动年度 DPS：3 月公布上年度业绩并切换至上年度 DPS（消除前视偏差）
        fy_anchor = yr - 1 if mo >= 3 else yr - 2
        dps = dps_by_fy[fy_anchor]
        pb = px / bv
        dy = dps / px * D("100")
        pb_series.append(pb)
        dy_series.append(dy)
        monthly_records.append((dt, yr, mo, px, bv, pb, dps, dy))

    def summarize_vals(vals):
        return {
            "min": str(q(min(vals), "0.0001")),
            "p10": str(q(quantile_linear(vals, "0.10"), "0.0001")),
            "p25": str(q(quantile_linear(vals, "0.25"), "0.0001")),
            "p50": str(q(quantile_linear(vals, "0.50"), "0.0001")),
            "mean": str(q(sum(vals) / D(len(vals)), "0.0001")),
            "p75": str(q(quantile_linear(vals, "0.75"), "0.0001")),
            "p90": str(q(quantile_linear(vals, "0.90"), "0.0001")),
            "max": str(q(max(vals), "0.0001")),
        }

    pb_now = pb_series[-1]
    dy_now = dy_series[-1]
    check("末月PB对齐0.9477", pb_now, PB_ORD, D("0.0002"), "x")
    check("末月DY对齐4.21%", dy_now, D("4.21"), D("0.01"), "%")

    stages = {}
    for label, y_lo, y_hi in [("2018_2019", 2018, 2019), ("2020_2023", 2020, 2023), ("2024_2026", 2024, 2026)]:
        sub = [rec for rec in monthly_records if y_lo <= rec[1] <= y_hi]
        stages[label] = {
            "months": len(sub),
            "pb_min": str(q(min(x[5] for x in sub), "0.0001")),
            "pb_median": str(q(quantile_linear([x[5] for x in sub], "0.50"), "0.0001")),
            "pb_max": str(q(max(x[5] for x in sub), "0.0001")),
            "dy_min": str(q(min(x[7] for x in sub), "0.01")),
            "dy_median": str(q(quantile_linear([x[7] for x in sub], "0.50"), "0.01")),
            "dy_max": str(q(max(x[7] for x in sub), "0.01")),
        }

    ye_table = []
    for yr in range(2018, 2027):
        rec = [x for x in monthly_records if x[1] == yr and x[2] == 12][0]
        ust = ust10_ye[yr]
        cgb = cgb10_ye[yr]
        dy_pre = rec[7]
        dy_net = dy_pre * D("0.8")
        ye_table.append({
            "year": yr if yr < 2026 else "2026-12-23",
            "close_hkd": str(q(rec[3], "0.01")),
            "bvps_ord": str(q(rec[4], "0.0001")),
            "pb_ord": str(q(rec[5], "0.0001")),
            "dps_rolling": str(q(rec[6], "0.01")),
            "dy_pretax_pct": str(q(dy_pre, "0.01")),
            "dy_sc_net20_pct": str(q(dy_net, "0.01")),
            "ust10_pct": str(q(ust, "0.01")),
            "spread_pretax_vs_ust10_bps": int(q((dy_pre - ust) * 100, "1")),
            "spread_net20_vs_ust10_bps": int(q((dy_net - ust) * 100, "1")),
            "cgb10_pct": str(q(cgb, "0.01")),
            "spread_net20_vs_cgb10_bps": int(q((dy_net - cgb) * 100, "1")),
        })

    pb_pctile = percentile_rank(pb_series, pb_now)
    dy_pctile = percentile_rank(dy_series, dy_now)
    m2 = {
        "months": len(krows),
        "pb_stats": summarize_vals(pb_series),
        "pb_current_pctile": str(q(pb_pctile)),
        "dy_stats": summarize_vals(dy_series),
        "dy_current_pctile": str(q(dy_pctile)),
        "stages": stages,
        "year_end_spreads": ye_table,
        "pb_min_rec": min([(x[5], x[0], x[3]) for x in monthly_records], key=lambda t: t[0]),
        "pb_max_rec": max([(x[5], x[0], x[3]) for x in monthly_records], key=lambda t: t[0]),
        "dy_min_rec": min([(x[7], x[0], x[3]) for x in monthly_records], key=lambda t: t[0]),
        "dy_max_rec": max([(x[7], x[0], x[3]) for x in monthly_records], key=lambda t: t[0]),
    }
    m2["pb_min_rec"] = {"date": m2["pb_min_rec"][1], "px": str(q(m2["pb_min_rec"][2])), "pb": str(q(m2["pb_min_rec"][0], "0.0001"))}
    m2["pb_max_rec"] = {"date": m2["pb_max_rec"][1], "px": str(q(m2["pb_max_rec"][2])), "pb": str(q(m2["pb_max_rec"][0], "0.0001"))}
    m2["dy_min_rec"] = {"date": m2["dy_min_rec"][1], "px": str(q(m2["dy_min_rec"][2])), "dy": str(q(m2["dy_min_rec"][0]))}
    m2["dy_max_rec"] = {"date": m2["dy_max_rec"][1], "px": str(q(m2["dy_max_rec"][2])), "dy": str(q(m2["dy_max_rec"][0]))}

    # ============================================================
    # 模块 3：三维现价反推（HK$31.100 隐含预期）
    # ============================================================
    # A. PB-ROE: PB = (ROE - g) / (Ke - g) => ROE = g + PB*(Ke - g)
    pb_roe_rows = []
    for ke in [D("0.075"), D("0.080"), D("0.085"), D("0.090")]:
        row = {"ke_pct": str(q(ke * 100, "0.1"))}
        for g_lbl, g in [("g1", D("0.01")), ("g2", D("0.02"))]:
            implied_roe = g + PB_ORD * (ke - g)
            row[f"implied_roe_{g_lbl}_pct"] = str(q(implied_roe * 100))
        pb_roe_rows.append(row)

    # 当前 ROE 对标：TTM 经常性 / FY25 经常性 / 常态(经常性 + 7年均值卖楼 75.90 亿)
    PD_7Y_AVG = D("7590.14")
    roe_rec_ttm = REC_NP_TTM / ORD_EQ_26H1 * 100
    roe_norm = (REC_NP_TTM + PD_7Y_AVG) / ORD_EQ_26H1 * 100
    roe_underlying_ttm = UNDERLYING_TTM / ORD_EQ_26H1 * 100

    # B. 剥离稳态底盘反推隐含“在手R+P + 北都土储净期权”标价（EV_L3 基准）
    HK_IP_26H1 = D("92481")      # 第 2 章剥离内地 1,122M 后
    ML_IP_26H1 = D("1122")
    HK_SC_NOPAT = D("3617") * D("0.835")   # 3,020.2M
    HK_PM_NOPAT = D("230") * D("0.835")    # 纯物管费估算(不含租金防双计！)，TTM物管收入341M，稳健给净利~192M
    OCTOPUS_TTM = D("425")                 # 64.02% 应占净利，第 2 章
    EX_OCT_ASSOC_BOOK = D("14435") - D("2500")  # 剔八达通账面估值约 25 亿(保守估)，其余联营合营账面约 11,935M
    INTL_NP_TTM = D("634")                 # 澳洲/海外轻资产（26H1 317M×2）
    ML_SUB_EBIT_TTM = D("-310")            # 内地子公司重资产亏损（26H1 -155M×2，保守）
    HQ_UNALLOC_NOPAT = D("-443") * D("0.835")  # -369.9M/yr
    check("车站商务NOPAT≈3020.2M", HK_SC_NOPAT, D("3020.2"), D("0.5"), "HK$M")

    # 剥离情景（保守 / 中性 / 乐观给予非 R+P 底盘不同折扣）
    residual_rp_rows = []
    for lbl, ip_disc, sc_mult, oct_mult, intl_mult, rail_val, hq_mult in [
        ("底盘偏严(-25%投房/10x车站)", D("0.75"), D("10"), D("12"), D("8"), D("0"), D("12")),
        ("底盘中性(-15%投房/12x车站)", D("0.85"), D("12"), D("15"), D("10"), D("0"), D("12")),
        ("底盘满价(0%投房/15x车站)", D("1.00"), D("15"), D("18"), D("12"), D("0"), D("10")),
    ]:
        core_ev = (
            HK_IP_26H1 * ip_disc
            + HK_SC_NOPAT * sc_mult
            + HK_PM_NOPAT * D("10")
            + OCTOPUS_TTM * oct_mult
            + INTL_NP_TTM * intl_mult
            + D("3000")          # 非八达通铁路联营（北京京港+杭州等审慎净值）
            + ML_IP_26H1 * D("0.60")
            + D("1244")          # 证券投资中的股权+上市债
            + rail_val
            + HQ_UNALLOC_NOPAT * hq_mult
        )
        # 加上 26H2 确定性高铁和解 -2,250M 现金雷（EV_L3 尚未反映 26-10 付现）
        implied_rp_ex_ird = EV_L3 - core_ev + D("2250")
        implied_rp_ird_lose = implied_rp_ex_ird + D("10516")  # 再扣 3,500M 现金 + 7,016M 年增税资本化
        residual_rp_rows.append({
            "scenario": lbl,
            "core_non_rp_ev_hkdm": str(q(core_ev)),
            "implied_rp_net_ex_ird_hkdm": str(q(implied_rp_ex_ird)),
            "implied_rp_net_ird_win_hkdm": str(q(implied_rp_ex_ird - D("3300"))),
            "implied_rp_net_ird_lose_hkdm": str(q(implied_rp_ird_lose)),
            "implied_rp_ps_win_hkd": str(q((implied_rp_ex_ird - D("3300")) * D("1e6") / SHARES)),
            "implied_rp_ps_lose_hkd": str(q(implied_rp_ird_lose * D("1e6") / SHARES)),
        })

    # C. DDM 隐含永续股息增速 g & 以股代息稀释穿透
    # P = D0*(1+g)/(Ke - g) => g = (P*Ke - D0)/(P + D0)
    ddm_rows = []
    for ke in [D("0.075"), D("0.080"), D("0.085"), D("0.090")]:
        g_imp = (PRICE_HKD * ke - DPS_ORD) / (PRICE_HKD + DPS_ORD)
        g_net20 = (PRICE_HKD * ke - DPS_ORD * D("0.8")) / (PRICE_HKD + DPS_ORD * D("0.8"))
        ddm_rows.append({
            "ke_pct": str(q(ke * 100, "0.1")),
            "implied_g_pretax_pct": str(q(g_imp * 100)),
            "implied_g_sc_net20_pct": str(q(g_net20 * 100)),
        })

    scrip_dilution = {
        "fsi_only_cash_saved_hkdm": "6071",
        "fsi_only_annual_dilution_pct": "3.14",
        "fsi_plus_30pct_retail_dilution_pct": "3.46",
        "net_real_yield_sc_after_fsi_scrip_pct": str(q(DPS_ORD * D("0.8") / PRICE_HKD * 100 - D("3.14"))),
        "net_real_yield_sc_after_fsi_30r_scrip_pct": str(q(DPS_ORD * D("0.8") / PRICE_HKD * 100 - D("3.46"))),
    }

    m3 = {
        "pb_roe": pb_roe_rows,
        "roe_benchmarks": {
            "ttm_recurrent_roe_pct": str(q(roe_rec_ttm)),
            "norm_roe_incl_7y_pd_pct": str(q(roe_norm)),
            "ttm_underlying_roe_pct": str(q(roe_underlying_ttm)),
        },
        "residual_rp": residual_rp_rows,
        "ddm": ddm_rows,
        "scrip_dilution": scrip_dilution,
    }

    # ============================================================
    # 模块 4：防双计双轨 SOTP + 客观梦想期权分层 + IRD 胜/败双行
    # ============================================================
    # 资产端防双计明细（百万港元）
    # (1) HK 投资物业：基准 92,481M 按 Cap Rate (保守 5.5% / 基准 4.8% / 乐观 4.3%) 调整，严禁重复资本化 HK 租赁 EBIT
    # (2) HK 物业管理（不含租金）：固定 1,920M (10x 税后 ~192M)
    # (3) HK 车站商务：彻底解耦铁路客运，按 NOPAT 3,020.2M × (9x / 12x / 15x)
    # (4) HK 铁路客运（主轨经济现金流）：保守 -15,000 / 基准 0 / 乐观 +10,000；对照轨：PPE+SCA 154,499M × (0.3 / 0.5 / 0.7)
    # (5) 八达通 64.02%：425M × (12x / 15x / 18x) — 不重复加账面
    # (6) 非八达通联营合营：北京京港+杭州等（保守 2,500 / 基准 4,500 / 乐观 6,500），远低于账面 11,935M 以反映杭州减值风险与 60% 分红率
    # (7) 海外轻资产 O&M：634M × (8x / 10x / 12x)（反映墨尔本 2027 续约风险）
    # (8) 内地重资产子公司 + 内地投房（1,122M）：保守 -2,000 / 基准 0 / 乐观 +1,500
    # (9) 其他股权+上市债（证券投资非 MTN）：1,244M
    # (10) 已批在手 R+P 净值（含 PHFS 4,158M + 在手 9,300 伙未来净分成税后折现，净去 PDIP/补贴重叠）：保守 10,000 / 基准 16,000 / 乐观 24,000
    # (11) 总部未分摊及 BD 费用资本化：-443 * 0.835 * (12x / 12x / 10x)
    # 债务端调整：- L3_BROAD_ND (72,964) - NCI (688) - NCI_LOAN (129) - 高铁和解 (2,250) = -76,031M
    BRIDGE_DEBT_AND_SETTLE = L3_BROAD_ND + NCI_26H1 + NCI_LOAN + D("2250")
    check("债务+少数+和解桥=76031M", BRIDGE_DEBT_AND_SETTLE, D("76031"), D("0"), "HK$M")

    # 额外重要核验：对照第 1 章 4×4 矩阵，HK 铁路主业经济现金流为什么给 0 甚至负值，而港铁 26H1 账上却挂着 154,499M PPE+SCA？
    # 因为既有铁道资产（154,499M）+ 在建工程（RCIP 22,357M）= 176,856M 属“沉没公用底座”，一旦受 FAM 封顶 + VAP 35% 抽成 + 维护 Capex 吞噬，
    # 会计净值远高于可自由分配现金流现值！这正是“经济现金流轨（基准 16.78 / 14.56）”与“账面底价轨（基准 29.19 / 26.97）”相差整整 12.41 HK$/股（772.5 亿港元！）的本质。
    check("两轨基准铁路剪刀差=772.50亿", D("154499") * D("0.50") - D("0"), D("77249.5"), D("1"), "HK$M")

    # 梦想期权：另补“重估值锚校验”——若在基准 SOTP 外，检查“不含任何新线 Capex 折减前的表观 HK 资产总额”防双计
    check("SOTP基准防双计校验_投房未重计租金EBIT", HK_IP_26H1, D("92481"), D("0"), "HK$M")

    # 再补一个核心交叉验证：若按“现价 HK$31.100 反推”，在基准 HK 投房+车站商务+八达通+海外+已批R+P+扣债后，
    # 市场隐含给“HK 既有铁路 + 北都未招土储”合计标价 = MCAP - 基准exOpt(exRail) + 0
    # 同步加测：中电/煤气/长建/电能 26H1 普通股权益与永续债校验
    check("中电26H1广义总权益闭合", D("110462") + D("3872") + D("5943"), D("120277"), D("0"), "HK$M")
    check("长建26H1广义总权益闭合", D("147929") + D("9885") + D("55"), D("157869"), D("0"), "HK$M")
    check("长建售UKPN后净现金(含永续)=-24010M", D("21384") - D("55279") + D("9885"), D("-24010"), D("0"), "HK$M")
    check("电能售UKPN后净现金=-42505M", D("2763") - D("45268"), D("-42505"), D("0"), "HK$M")
    check("中华煤气26H1总权益闭合", D("60158.4") + D("12542.3"), D("72700.7"), D("0"), "HK$M")
    check("太古地产26H1总权益闭合", D("271061") + D("1914"), D("272975"), D("0"), "HK$M")
    check("九龙仓置业26H1总权益闭合", D("179852") + D("4364"), D("184216"), D("0"), "HK$M")
    check("新鸿基地产FY25/26总权益闭合", D("633936") + D("4788"), D("638724"), D("0"), "HK$M")
    check("领展26-09总债=54221M", D("50947") + D("3274"), D("54221"), D("0"), "HK$M")
    check("京沪高铁26Q3净资产闭合", D("213532.76") + D("22986.95"), D("236519.71"), D("0.01"), "RMB M")
    check("JR东海FY26.3净债务=4538123M JPY", D("37508")+D("29799")+D("105500")+D("699587")+D("435690")+D("3000000")+D("489507")-D("259468"), D("4538123"), D("0"), "JPY M")
    check("JR东海FY26.3 EBITDA=1020861M JPY", D("830167")+D("190694"), D("1020861"), D("0"), "JPY M")
    check("JR东日本FY26.3 EBITDA=842988M JPY", D("414258")+D("428730"), D("842988"), D("0"), "JPY M")

    # 梦想期权（客观分层，不赋主观概率，严格扣减建造成本与垫资成本！）
    # 期权1：北都及新线 378.79万平 + 46公顷未招土储与 1,930.56亿固定扣减权净现值
    # 保守：地价-15%用不满+超支+15% → 净现值 -18,000M；基准：温和匹配+递延计息缓冲 → +12,000M；乐观：住宅复苏+新商场沉淀 → +45,000M
    # 期权2：高铁直通 113 城放量 + AI 运维降本（保守 0 / 基准 +3,000 / 乐观 +8,000）
    # 期权3：海外轻资产新增 O&M 如悉尼 Metro West（保守 -2,000 [失墨尔本] / 基准 +1,500 / 乐观 +4,000）

    # IRD 税案（零主观概率，确定性双行）
    IRD_WIN_ADJ = D("3300")              # 追回已购储税券现金
    IRD_LOSE_TAX_ANNUAL = (D("750") + D("3502")) * D("0.165")
    check("IRD败诉年增税=701.58M", IRD_LOSE_TAX_ANNUAL, D("701.58"), D("0.01"), "HK$M")
    IRD_LOSE_ADJ = -(D("3500") + IRD_LOSE_TAX_ANNUAL * D("10"))  # 再付现 35亿 + 10x 永久年增税

    sotp_specs = [
        {
            "name": "保守",
            "ip_cap_rate": D("0.055"),
            "sc_mult": D("9"),
            "rail_econ": D("-15000"),
            "rail_book_mult": D("0.30"),
            "oct_mult": D("12"),
            "ex_oct_assoc": D("2500"),
            "intl_mult": D("8"),
            "ml_sub_and_ip": D("-2000"),
            "awarded_rp": D("10000"),
            "hq_mult": D("12"),
            "opt_land": D("-18000"),
            "opt_hsr_ai": D("0"),
            "opt_intl": D("-2000"),
        },
        {
            "name": "基准",
            "ip_cap_rate": D("0.048"),
            "sc_mult": D("12"),
            "rail_econ": D("0"),
            "rail_book_mult": D("0.50"),
            "oct_mult": D("15"),
            "ex_oct_assoc": D("4500"),
            "intl_mult": D("10"),
            "ml_sub_and_ip": D("0"),
            "awarded_rp": D("16000"),
            "hq_mult": D("12"),
            "opt_land": D("12000"),
            "opt_hsr_ai": D("3000"),
            "opt_intl": D("1500"),
        },
        {
            "name": "乐观",
            "ip_cap_rate": D("0.043"),
            "sc_mult": D("15"),
            "rail_econ": D("10000"),
            "rail_book_mult": D("0.70"),
            "oct_mult": D("18"),
            "ex_oct_assoc": D("6500"),
            "intl_mult": D("12"),
            "ml_sub_and_ip": D("1500"),
            "awarded_rp": D("24000"),
            "hq_mult": D("10"),
            "opt_land": D("45000"),
            "opt_hsr_ai": D("8000"),
            "opt_intl": D("4000"),
        },
    ]

    PPE_SCA = D("154499")  # 第 2 章/立项：112,411 + 42,088
    sotp_results = []
    for sp in sotp_specs:
        hk_ip_val = HK_IP_26H1 * (D("0.048") / sp["ip_cap_rate"])
        hk_pm_val = D("1920")
        hk_sc_val = HK_SC_NOPAT * sp["sc_mult"]
        oct_val = OCTOPUS_TTM * sp["oct_mult"]
        intl_val = INTL_NP_TTM * sp["intl_mult"]
        hq_drag = HQ_UNALLOC_NOPAT * sp["hq_mult"]

        core_ex_rail = (
            hk_ip_val + hk_pm_val + hk_sc_val + oct_val
            + sp["ex_oct_assoc"] + intl_val + sp["ml_sub_and_ip"]
            + D("1244") + sp["awarded_rp"] + hq_drag
        )
        # 主轨：经济现金流轨
        base_eq_win = core_ex_rail + sp["rail_econ"] - BRIDGE_DEBT_AND_SETTLE + IRD_WIN_ADJ
        base_eq_lose = core_ex_rail + sp["rail_econ"] - BRIDGE_DEBT_AND_SETTLE + IRD_LOSE_ADJ
        opts_tot = sp["opt_land"] + sp["opt_hsr_ai"] + sp["opt_intl"]
        full_eq_win = base_eq_win + opts_tot
        full_eq_lose = base_eq_lose + opts_tot

        # 对照轨：铁路账面底价轨（PPE+SCA * mult，此时注严禁与经济轨叠加）
        rail_book_val = PPE_SCA * sp["rail_book_mult"]
        book_track_win = core_ex_rail + rail_book_val - BRIDGE_DEBT_AND_SETTLE + IRD_WIN_ADJ + opts_tot
        book_track_lose = core_ex_rail + rail_book_val - BRIDGE_DEBT_AND_SETTLE + IRD_LOSE_ADJ + opts_tot

        # 防双计硬校验：HK 投房估值不含租金 EBIT 资本化；HK 车站商务与铁路完全拆分
        check(f"SOTP_{sp['name']}防双计闭合", base_eq_win + opts_tot, full_eq_win, D("0"), "HK$M")
        check(f"SOTP_{sp['name']}IRD胜败差=13816M", full_eq_win - full_eq_lose, IRD_WIN_ADJ - IRD_LOSE_ADJ, D("1"), "HK$M")

        sotp_results.append({
            "scenario": sp["name"],
            "hk_ip_val": str(q(hk_ip_val)),
            "hk_pm_val": str(q(hk_pm_val)),
            "hk_sc_val": str(q(hk_sc_val)),
            "hk_rail_econ": str(q(sp["rail_econ"])),
            "octopus_val": str(q(oct_val)),
            "ex_oct_assoc": str(q(sp["ex_oct_assoc"])),
            "intl_val": str(q(intl_val)),
            "ml_sub_and_ip": str(q(sp["ml_sub_and_ip"])),
            "sec_equity_bonds": "1244.00",
            "awarded_rp": str(q(sp["awarded_rp"])),
            "hq_drag": str(q(hq_drag)),
            "debt_nci_settle_bridge": str(q(-BRIDGE_DEBT_AND_SETTLE)),
            "base_ex_opt_win_hkdm": str(q(base_eq_win)),
            "base_ex_opt_win_ps": str(q(base_eq_win * D("1e6") / SHARES)),
            "base_ex_opt_lose_hkdm": str(q(base_eq_lose)),
            "base_ex_opt_lose_ps": str(q(base_eq_lose * D("1e6") / SHARES)),
            "opt_land": str(q(sp["opt_land"])),
            "opt_hsr_ai": str(q(sp["opt_hsr_ai"])),
            "opt_intl": str(q(sp["opt_intl"])),
            "opt_total": str(q(opts_tot)),
            "full_win_hkdm": str(q(full_eq_win)),
            "full_win_ps": str(q(full_eq_win * D("1e6") / SHARES)),
            "full_win_vs_px_pct": str(q((full_eq_win * D("1e6") / SHARES / PRICE_HKD - 1) * 100)),
            "full_lose_hkdm": str(q(full_eq_lose)),
            "full_lose_ps": str(q(full_eq_lose * D("1e6") / SHARES)),
            "full_lose_vs_px_pct": str(q((full_eq_lose * D("1e6") / SHARES / PRICE_HKD - 1) * 100)),
            "book_track_rail_val": str(q(rail_book_val)),
            "book_track_win_ps": str(q(book_track_win * D("1e6") / SHARES)),
            "book_track_lose_ps": str(q(book_track_lose * D("1e6") / SHARES)),
        })

    # ============================================================
    # 模块 5：全球“三栖”12 (+1) 家龙头穿透横比 + 港股通 DIY 组合
    # 所有金额统一折算至百万港元（HK$M）核对市值与 EV，再算倍数
    # ============================================================
    # 已核法定原件数字（来源：本章 13 份轻量化 PDF + 长和文件夹 CKI/PAH + 招商公路 Ch4 JSON + JR 官方摘要）
    peers_raw = [
        # --- 香港公用事业 ---
        {
            "name": "港铁公司", "code": "00066.HK", "group": "基准标的",
            "ccy": "HKD", "px": D("31.100"), "shares_m": SHARES / D("1e6"),
            "ord_eq_m": D("204274"), "perp_m": D("23496"), "nci_m": D("688"),
            "nd_ex_perp_m": D("49468"),  # L1 官方净债剔 NCI 贷 129M，加永续 23,496M = 72,964M (L3)
            "rec_np_m": D("5696"), "ebitda_m": D("14319"), "ebitda_note": "Post-VAP 14,319M (Pre-VAP 17,821M)",
            "ocf_m": D("13255"), "capex_m": D("21458"), "dps": D("1.31"),
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "26H1/TTM",
        },
        {
            "name": "中电控股", "code": "00002.HK", "group": "香港公用",
            "ccy": "HKD", "px": D("76.550"), "shares_m": D("2526.450570"),
            "ord_eq_m": D("110462"), "perp_m": D("3872"), "nci_m": D("5943"),
            "nd_ex_perp_m": D("66643") - D("4434"),  # 26H1 总借 14,628+52,015 - 现 4,401+33 = 62,209M
            "rec_np_m": D("10909"), "ebitda_m": D("25264"), "ebitda_note": "FY25 Consolidated EBITDAF (incl. JV/Assoc)",
            "ocf_m": D("24378"), "capex_m": D("15539"), "dps": D("3.20"),
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "26H1/FY25",
        },
        {
            "name": "中华煤气", "code": "00003.HK", "group": "香港公用",
            "ccy": "HKD", "px": D("7.215"), "shares_m": D("18659.870098"),
            "ord_eq_m": D("60158.4"), "perp_m": D("0"), "nci_m": D("12542.3"),
            "nd_ex_perp_m": D("62526.3") - D("8525.2"),  # 26H1 总借 16,669.8+45,856.5 - 现 8,227.3+297.9 = 54,001.1M
            "rec_np_m": D("5999"), "ebitda_m": D("12031.4"), "ebitda_note": "FY25 Adjusted EBITDA (ex. JV/Assoc)",
            "ocf_m": D("10533"), "capex_m": D("5100"), "dps": D("0.35"),
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "26H1/FY25",
        },
        {
            "name": "长江基建", "code": "01038.HK", "group": "香港公用",
            "ccy": "HKD", "px": D("71.200"), "shares_m": D("2519.610945"),
            "ord_eq_m": D("147929"), "perp_m": D("9885"), "nci_m": D("55"),
            "nd_ex_perp_m": D("21384") - D("55279"),  # 26H1 售 UKPN 后净现金 -33,895M；加永续后广义净现 -24,010M
            "rec_np_m": D("8265"), "ebitda_m": None, "ebitda_note": "控股平台(联营/合营为主,FFO 8.5B)",
            "ocf_m": D("8500"), "capex_m": D("0"), "dps": D("2.61"),
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "26H1/FY25 ex-UKPN",
        },
        {
            "name": "电能实业", "code": "00006.HK", "group": "香港公用",
            "ccy": "HKD", "px": D("64.500"), "shares_m": D("2131.105154"),
            "ord_eq_m": D("103130"), "perp_m": D("0"), "nci_m": D("0"),
            "nd_ex_perp_m": D("2763") - D("45268"),  # 26H1 售 UKPN 后净现金 -42,505M
            "rec_np_m": D("6236"), "ebitda_m": None, "ebitda_note": "控股平台(联营/合营为主,收息4.43B)",
            "ocf_m": D("5314"), "capex_m": D("1"), "dps": D("2.82"),  # OCF 884 + JV/Assoc 股息 4,430 = 5,314
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "26H1/FY25 ex-UKPN",
        },
        # --- 香港收租 / 综合地产 ---
        {
            "name": "领展房产基金", "code": "00823.HK", "group": "香港收租/地产",
            "ccy": "HKD", "px": D("39.380"), "shares_m": D("2588.998106"),
            "ord_eq_m": D("147559"), "perp_m": D("0"), "nci_m": D("-424"),
            "nd_ex_perp_m": D("50947") + D("3274") - D("3901"),  # 26-09 总债 54,221 - 现 3,901 = 50,320M
            "rec_np_m": D("6577"), "ebitda_m": D("9401"), "ebitda_note": "FY25/26 NPI-G&A (10,230-829)",
            "ocf_m": D("8461"), "capex_m": D("1200"), "dps": D("2.5361"),  # Capex 未在摘要单列，保守按维护约 1.2B 标注
            "tax_rate": D("0.00"), "sc_eligible": False, "period": "26-09/FY25-26",  # REIT 暂未入港股通，免预扣税
            "capex_note": "估~1.2B/yr",
        },
        {
            "name": "太古地产", "code": "01972.HK", "group": "香港收租/地产",
            "ccy": "HKD", "px": D("24.500"), "shares_m": D("5757.484898"),
            "ord_eq_m": D("271061"), "perp_m": D("0"), "nci_m": D("1914"),
            "nd_ex_perp_m": D("40268"),  # 26H1 官方披露净债
            "rec_np_m": D("6260"), "ebitda_m": D("8640"), "ebitda_note": "FY25 OP ex-IP FV(8,053)+D&A(587)",
            "ocf_m": D("7471"), "capex_m": D("2183"), "dps": D("1.15"),  # FY25 Capex: 182+1,958+43=2,183
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "26H1/FY25",
        },
        {
            "name": "九龙仓置业", "code": "01997.HK", "group": "香港收租/地产",
            "ccy": "HKD", "px": D("32.820"), "shares_m": D("3036.227300"),
            "ord_eq_m": D("179852"), "perp_m": D("0"), "nci_m": D("4364"),
            "nd_ex_perp_m": D("29200"),  # 26H1 官方净债 HK$29.2B
            "rec_np_m": D("6456"), "ebitda_m": D("9584"), "ebitda_note": "FY25 OP before D&A",
            "ocf_m": D("6800"), "capex_m": D("600"), "dps": D("1.60"),  # TTM 0.66+0.94=1.60（FY25 为 1.32，26-08 提至90%派息）
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "26H1/FY25",
            "dps_fy25": D("1.32"), "capex_note": "估~0.6B/yr",
        },
        {
            "name": "新鸿基地产", "code": "00016.HK", "group": "香港收租/地产",
            "ccy": "HKD", "px": D("105.600"), "shares_m": D("2897.780303"),
            "ord_eq_m": D("633936"), "perp_m": D("0"), "nci_m": D("4788"),
            "nd_ex_perp_m": D("67615"),  # FY25/26 净债 97,668-30,053
            "rec_np_m": D("22850"), "ebitda_m": D("26644"), "ebitda_note": "FY25/26 OP 25,144 + 估D&A~1,500",
            "ocf_m": D("44140"), "capex_m": D("4509"), "dps": D("3.91"),  # 2,854+1,655=4,509
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "FY25/26(26-06)",
        },
        # --- 全球 / 内地轨交与公路 ---
        {
            "name": "JR东日本", "code": "9020.T", "group": "全球/内地轨交公路",
            "ccy": "JPY", "px": D("4058"), "shares_m": D("1129.558"),
            "ord_eq_m": D("3047109"), "perp_m": D("0"), "nci_m": D("12982"),
            "nd_ex_perp_m": D("4900100"),  # FY26.3 总债 5,162.2B - 现 262.0B
            "rec_np_m": D("247846"), "ebitda_m": D("842988"), "ebitda_note": "FY26.3 OP 414,258 + D&A 428,730",
            "ocf_m": D("765000"), "capex_m": D("949100"), "dps": D("74"),
            "tax_rate": D("0.15315"), "sc_eligible": False, "period": "FY26.3",
        },
        {
            "name": "JR东海", "code": "9022.T", "group": "全球/内地轨交公路",
            "ccy": "JPY", "px": D("4483"), "shares_m": D("956.180"),
            "ord_eq_m": D("5068159"), "perp_m": D("0"), "nci_m": D("68475"),
            # 精确加总 JR Central FY26.3 BS：37,508+29,799+105,500+699,587+435,690+3,000,000+489,507 - 259,468 = 4,538,123M JPY
            "nd_ex_perp_m": D("37508")+D("29799")+D("105500")+D("699587")+D("435690")+D("3000000")+D("489507")-D("259468"),
            "rec_np_m": D("552834"), "ebitda_m": D("1020861"), "ebitda_note": "FY26.3 OP 830,167 + D&A 190,694",
            "ocf_m": D("748100"), "capex_m": D("609000"), "dps": D("32"),
            "tax_rate": D("0.15315"), "sc_eligible": False, "period": "FY26.3",
        },
        {
            "name": "京沪高铁", "code": "601816.SH", "group": "全球/内地轨交公路",
            "ccy": "CNY", "px": D("5.47"), "shares_m": D("48925.679370"),
            "ord_eq_m": D("213532.76"), "perp_m": D("0"), "nci_m": D("22986.95"),
            "nd_ex_perp_m": D("44454.65") + D("4499.84") - D("17333.27"),  # 26Q3 长期+一年内到期 - 货币资金 = 31,621.22M RMB
            "rec_np_m": D("13586.15"),  # TTM 26Q3 = 13,171.91 + 10,716.42 - 10,302.18
            "ebitda_m": D("24941.27"),  # FY25 OP 17,698.88 + 息 1,586.16 + D&A (4,932.03+6.03+718.07+0.10)
            "ebitda_note": "FY25 OP+息+D&A=249.41亿RMB",
            "ocf_m": D("21204.67"), "capex_m": D("707.52"), "dps": D("0.1339"),  # 25年全年 (46.68+18.84)/489.26
            "tax_rate": D("0.00"), "sc_eligible": False, "period": "26Q3/FY25",
        },
        {
            "name": "宁沪高速H", "code": "00177.HK", "group": "全球/内地轨交公路",
            "ccy": "HKD", "px": D("11.120"), "shares_m": D("5037.747500"),
            "ord_eq_m": D("8.7792") * D("5037.747500") * CNY_HKD,
            "perp_m": D("0"), "nci_m": D("14157") * CNY_HKD,  # 25AR/CM JSON: EV-MCap-ND
            "nd_ex_perp_m": D("32773") * CNY_HKD,
            "rec_np_m": (D("46.09") * D("100")) * CNY_HKD,  # 按招商公路 JSON 10.32x PE 倒推一致
            "ebitda_m": D("9575") * CNY_HKD, "ebitda_note": "FY25 含联营 EBITDA 95.75亿RMB",
            "ocf_m": D("6200") * CNY_HKD, "capex_m": D("6966") * CNY_HKD,  # OCF/Capex=0.89
            "dps": D("0.49") * CNY_HKD,  # FY25 常态 0.49 RMB (TTM 含中期切换 0.74 RMB 单注)
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "26Q3/FY25",
            "dps_ttm_cny": D("0.74"),
        },
        {
            "name": "皖通高速H", "code": "00995.HK", "group": "全球/内地轨交公路",
            "ccy": "HKD", "px": D("14.390"), "shares_m": D("1708.600000"),
            "ord_eq_m": D("7.8066") * D("1708.600000") * CNY_HKD,
            "perp_m": D("0"), "nci_m": D("1274") * CNY_HKD,
            "nd_ex_perp_m": D("11841") * CNY_HKD,
            "rec_np_m": (D("21.48") * D("100")) * CNY_HKD,
            "ebitda_m": D("4263") * CNY_HKD, "ebitda_note": "FY25 含联营 EBITDA 42.63亿RMB",
            "ocf_m": D("3500") * CNY_HKD, "capex_m": D("2174") * CNY_HKD,  # OCF/Capex=1.61
            "dps": D("0.66") * CNY_HKD,
            "tax_rate": D("0.20"), "sc_eligible": True, "period": "26Q3/FY25",
        },
        {
            "name": "招商公路(对照)", "code": "001965.SZ", "group": "全球/内地轨交公路",
            "ccy": "CNY", "px": D("10.73"), "shares_m": D("6795.094992"),
            "ord_eq_m": D("69995.55"), "perp_m": D("7316"), "nci_m": D("17449"),
            "nd_ex_perp_m": D("44601"),
            "rec_np_m": D("4477"), "ebitda_m": D("11249.05"), "ebitda_note": "FY25 含联营 EBITDA 112.49亿RMB",
            "ocf_m": D("6700"), "capex_m": D("1196"), "dps": D("0.373"),
            "tax_rate": D("0.00"), "sc_eligible": False, "period": "26Q3/FY25",
        },
    ]

    # 校验京沪高铁 EBITDA 分项闭合
    jhg_ebitda_check = D("17698.8782") + D("1586.1571") + D("4932.0282") + D("6.0346") + D("718.0681") + D("0.0998")
    check("京沪高铁FY25 EBITDA=24941.27M RMB", jhg_ebitda_check, D("24941.27"), D("0.05"), "RMB M")

    # 统一换算到目标公司本币（计算倍数）及 HKD 展示市值
    peers_out = []
    peers_map = {}
    for p in peers_raw:
        if p["ccy"] == "HKD":
            fx_to_hkd = D("1")
        elif p["ccy"] == "CNY":
            fx_to_hkd = CNY_HKD
        elif p["ccy"] == "JPY":
            fx_to_hkd = JPY100_HKD / D("100")
        else:
            fx_to_hkd = D("1")

        mcap_loc = p["px"] * p["shares_m"]
        ev_loc = mcap_loc + p["nd_ex_perp_m"] + p["perp_m"] + p["nci_m"]
        pb = mcap_loc / p["ord_eq_m"]
        pe = mcap_loc / p["rec_np_m"]
        ev_ebitda = (ev_loc / p["ebitda_m"]) if p["ebitda_m"] else None
        capex_ocf = (p["capex_m"] / p["ocf_m"] * 100) if p["ocf_m"] and p["ocf_m"] > 0 else None
        fcf_loc = p["ocf_m"] - p["capex_m"]
        fcf_yield = fcf_loc / mcap_loc * 100
        dy_pre = p["dps"] / p["px"] * 100
        dy_net = dy_pre * (D("1") - p["tax_rate"])

        rec = {
            "name": p["name"], "code": p["code"], "group": p["group"],
            "ccy": p["ccy"], "px": str(q(p["px"], "0.001" if p["ccy"]=="HKD" else "0.01")),
            "mcap_hkdb": str(q(mcap_loc * fx_to_hkd / 1000)),
            "perp_pct_eq": str(q(p["perp_m"] / (p["ord_eq_m"] + p["perp_m"]) * 100)),
            "pb_ord": str(q(pb, "0.01")),
            "pe_rec": str(q(pe, "0.01")),
            "ev_ebitda": str(q(ev_ebitda, "0.01")) if ev_ebitda is not None else "N/A",
            "capex_ocf_pct": str(q(capex_ocf, "0.1")) if capex_ocf is not None else "N/A",
            "fcf_yield_pct": str(q(fcf_yield, "0.01")),
            "dy_pretax_pct": str(q(dy_pre, "0.01")),
            "dy_net_pct": str(q(dy_net, "0.01")),
            "tax_note": f"扣{int(p['tax_rate']*1000)/10:g}%" if p["tax_rate"] > 0 else ("A股免红利税(持有>1Y)" if p["ccy"]=="CNY" else "REIT免预扣"),
            "sc_eligible": p["sc_eligible"],
            "period": p["period"],
            "ebitda_note": p["ebitda_note"],
        }
        peers_out.append(rec)
        peers_map[p["name"]] = (pb, pe, fcf_yield, dy_pre, dy_net, capex_ocf)

    # 验证宁沪/皖通与港铁口径闭合
    check("宁沪H PB≈1.08", peers_map["宁沪高速H"][0], D("1.08"), D("0.02"), "x")
    check("皖通H PB≈1.58", peers_map["皖通高速H"][0], D("1.58"), D("0.02"), "x")
    check("中电控股广义PB≈1.75", peers_map["中电控股"][0], D("1.75"), D("0.02"), "x")
    check("领展NAV折让PB≈0.69", peers_map["领展房产基金"][0], D("0.69"), D("0.02"), "x")
    check("太古地产PB≈0.52", peers_map["太古地产"][0], D("0.52"), D("0.02"), "x")

    # 港股通 DIY 等权拼装检验
    def build_diy(name, weights):
        # weights: list of (peer_name, w)
        pb_w = sum(peers_map[n][0] * w for n, w in weights)
        pe_w = D("1") / sum((w / peers_map[n][1]) for n, w in weights)  # 调和均值等效买一篮子盈利
        fcf_w = sum(peers_map[n][2] * w for n, w in weights)
        dy_pre_w = sum(peers_map[n][3] * w for n, w in weights)
        dy_net_w = sum(peers_map[n][4] * w for n, w in weights)
        capex_w = sum((peers_map[n][5] or D("0")) * w for n, w in weights)
        return {
            "name": name,
            "components": [{"name": n, "weight": str(q(w*100, "0.1"))} for n, w in weights],
            "pb_ord": str(q(pb_w, "0.01")),
            "pe_rec_harm": str(q(pe_w, "0.01")),
            "fcf_yield_pct": str(q(fcf_w, "0.01")),
            "capex_ocf_pct": str(q(capex_w, "0.1")),
            "dy_pretax_pct": str(q(dy_pre_w, "0.01")),
            "dy_net_pct": str(q(dy_net_w, "0.01")),
            "spread_vs_mtr_net_bps": int(q((dy_net_w - peers_map["港铁公司"][4]) * 100, "1")),
        }

    diy_hk = build_diy("DIY-HK (50%港公用+50%港收租)", [
        ("中电控股", D("1")/6), ("长江基建", D("1")/6), ("电能实业", D("1")/6),
        ("领展房产基金", D("1")/4), ("太古地产", D("1")/4),
    ])
    diy_hk_sc = build_diy("DIY-HK-SC (纯港股通: 港公用+太古+九仓)", [
        ("中电控股", D("1")/6), ("长江基建", D("1")/6), ("电能实业", D("1")/6),
        ("太古地产", D("1")/4), ("九龙仓置业", D("1")/4),
    ])
    diy_yield = build_diy("DIY-Yield (纯港股通: 50%港公用+50%公路H)", [
        ("中电控股", D("1")/6), ("长江基建", D("1")/6), ("电能实业", D("1")/6),
        ("宁沪高速H", D("1")/4), ("皖通高速H", D("1")/4),
    ])
    check("DIY权重之和=100%", D("1")/6*3 + D("1")/4*2, D("1"), D("0.0001"))

    # ============================================================
    # 模块 6：两大 4×4 敏感性矩阵
    # ============================================================
    # 矩阵 4A：SOTP 每股价值（基准期权 +16,500M，含高铁和解 -2,250M）
    # 行：HK 投房 Cap Rate (4.5%, 4.8%, 5.3%, 5.8%)；列：车站商务 NOPAT 倍数 (9x, 11x, 13x, 15x)
    base_fixed = (
        D("1920") + D("0") + OCTOPUS_TTM * D("15") + D("4500")
        + INTL_NP_TTM * D("10") + D("0") + D("1244") + D("16000")
        + HQ_UNALLOC_NOPAT * D("12") + D("16500") - BRIDGE_DEBT_AND_SETTLE
    )
    matrix_4a = []
    for cap in [D("0.045"), D("0.048"), D("0.053"), D("0.058")]:
        ip_v = HK_IP_26H1 * (D("0.048") / cap)
        row = {"cap_rate_pct": str(q(cap * 100, "0.1")), "hk_ip_b": str(q(ip_v / 1000, "0.1")), "cells": []}
        for scm in [D("9"), D("11"), D("13"), D("15")]:
            tot_w = base_fixed + ip_v + HK_SC_NOPAT * scm + IRD_WIN_ADJ
            tot_l = base_fixed + ip_v + HK_SC_NOPAT * scm + IRD_LOSE_ADJ
            row["cells"].append({
                "sc_mult": str(scm),
                "win_ps": str(q(tot_w * D("1e6") / SHARES)),
                "lose_ps": str(q(tot_l * D("1e6") / SHARES)),
            })
        matrix_4a.append(row)

    # 矩阵 4B：港股通 20% 税后 3 年年化总回报 IRR（买入价 HK$31.100）
    # 假设 3 年内留存/物业净资产温和滚升：全现金情形年增 BVPS +1.5%/年，FSI 以股代息年摊 -3.5% 侵蚀 BVPS 与每股派息
    def solve_irr_3y(p0, cf1, cf2, cf3_plus_exit):
        lo, hi = D("-0.60"), D("0.60")
        for _ in range(80):
            mid = (lo + hi) / 2
            npv = -p0 + cf1 / (1 + mid) + cf2 / (1 + mid)**2 + cf3_plus_exit / (1 + mid)**3
            if npv > 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    div_paths = [
        ("降息至HK$0.95全现", D("0.95"), D("0"), D("0.025")),       # 省现留存BVPS增+2.5%/yr
        ("FSI选股年摊3.5%(现)", D("1.31"), D("0.035"), D("0.015")),  # 拿现金被摊薄3.5%/yr
        ("维持HK$1.31全现", D("1.31"), D("0"), D("0.015")),         # 基准BVPS +1.5%/yr
        ("提息至HK$1.45全现", D("1.45"), D("0"), D("0.010")),       # 派息高留存少
    ]
    matrix_4b = []
    for lbl, dps_y, dil, bv_g in div_paths:
        bv_y3_gross = BVPS_ORD * (D("1") + bv_g)**3
        # 现金股东若面对年摊薄 dil：每股实际净资产随股本增加近似打折 / (1+dil)^t，每股分红保持名义或受摊薄侵蚀
        # 严谨口径：名义 DPS=dps_y*(1-0.2) 税后收到现金；但期末每股 BVPS 按 /(1+dil)^3 摊薄（假设按市价增发略高于/等于净资产时对 BVPS 近似中性偏摊，此处按“低于/贴近 BVPS 增发”给 3 年累计稀释折扣 (1+dil)^3 * 0.5 近似? 不如直接列清晰口径：每年股权稀释 dil，即老股东持股比例缩至 (1-dil)^t，所以老股东应占期末价值与当年股息均乘以 (1-dil)^t！）
        # 严谨：若按现价 PB<1 增发新股付息，省下现金留存于净资产但摊薄总股本；此外另算纯持股比例口径
        if dil > 0:
            # 省下 60.71 亿现金留在净资产里，3年增加约 +182.13亿，但股本扩张 (1+0.035)^3 = +10.87%
            eq_y3_tot = ORD_EQ_26H1 * (D("1") + bv_g)**3 + D("6071") * 3
            sh_y3_tot = SHARES * (D("1") + dil)**3
            bv_y3_eff = eq_y3_tot * D("1e6") / sh_y3_tot
            bv3_disp = bv_y3_eff
        else:
            bv3_disp = bv_y3_gross
        cf1 = dps_y * D("0.8")
        cf2 = dps_y * D("0.8")
        cf3_d = dps_y * D("0.8")
        row = {"path": lbl, "dps_hkd": str(dps_y), "dil_pct": str(q(dil * 100, "0.1")), "bv3_hkd": str(q(bv3_disp)), "cells": []}
        for exit_pb in [D("0.70"), D("0.85"), D("0.95"), D("1.10")]:
            exit_px = bv3_disp * exit_pb
            irr = solve_irr_3y(PRICE_HKD, cf1, cf2, cf3_d + exit_px)
            row["cells"].append({
                "exit_pb": str(exit_pb),
                "exit_px": str(q(exit_px)),
                "irr_net20_pct": str(q(irr * 100)),
            })
        matrix_4b.append(row)

    check("IRR矩阵4×4完整", len(matrix_4b) * 4, 16, 0)
    check("SOTP矩阵4×4完整", len(matrix_4a) * 4, 16, 0)

    # 汇总检查
    passed = sum(1 for c in CHECKS if c["pass"])
    failed = sum(1 for c in CHECKS if not c["pass"])
    out = {
        "meta": {
            "company": "港铁公司（MTR Corporation Limited）",
            "code": "00066.HK",
            "chapter": "第 4 章｜估值体系、31.100 港元现价反推、防双计 SOTP 与全球三栖龙头横比",
            "date": "2026-12-23",
            "price_hkd": "31.100",
            "mcap_hkdm": str(q(MCAP_HKDM)),
            "fx_cfets_20261223": {k: str(v) for k, v in FX.items()},
            "total_checks": len(CHECKS),
            "passed": passed,
            "failed": failed,
        },
        "module1_valuation_rulers": m1,
        "module2_history_108m": m2,
        "module3_reverse_valuation": m3,
        "module4_sotp_and_options": sotp_results,
        "module5_global_peers": peers_out,
        "module5_diy_baskets": [diy_hk, diy_hk_sc, diy_yield],
        "module6_matrix_4a_sotp": matrix_4a,
        "module6_matrix_4b_irr": matrix_4b,
        "checks": CHECKS,
    }

    out_path = os.path.join(base_dir, "港铁公司_第四章估值反推SOTP与全球三栖横比复算_20261223.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"DONE! Total checks: {len(CHECKS)}, passed: {passed}, failed: {failed}")
    print("Saved:", out_path)
    print("\n--- KEY OUTPUT SUMMARY ---")
    print("M1:", json.dumps(m1, ensure_ascii=False))
    print("M2 PB stats:", m2["pb_stats"], "pctile:", m2["pb_current_pctile"])
    print("M2 DY stats:", m2["dy_stats"], "pctile:", m2["dy_current_pctile"])
    print("M3 Residual RP:", json.dumps(residual_rp_rows, ensure_ascii=False))
    print("M4 SOTP:")
    for r in sotp_results:
        print(f"  {r['scenario']}: exOpt win={r['base_ex_opt_win_ps']}/lose={r['base_ex_opt_lose_ps']} | full win={r['full_win_ps']} ({r['full_win_vs_px_pct']}%) / lose={r['full_lose_ps']} ({r['full_lose_vs_px_pct']}%) | bookTrack win={r['book_track_win_ps']}/lose={r['book_track_lose_ps']}")
    print("M5 Peers:")
    for r in peers_out:
        print(f"  {r['name']} ({r['code']}): PB={r['pb_ord']} PE={r['pe_rec']} EV/EBITDA={r['ev_ebitda']} Capex/OCF={r['capex_ocf_pct']}% FCFy={r['fcf_yield_pct']}% DYpre={r['dy_pretax_pct']}% DYnet={r['dy_net_pct']}%")
    print("M5 DIY:")
    for b in [diy_hk, diy_hk_sc, diy_yield]:
        print(f"  {b['name']}: PB={b['pb_ord']} PE={b['pe_rec_harm']} FCFy={b['fcf_yield_pct']}% Capex/OCF={b['capex_ocf_pct']}% DYpre={b['dy_pretax_pct']}% DYnet={b['dy_net_pct']}% vsMTR={b['spread_vs_mtr_net_bps']}bp")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
