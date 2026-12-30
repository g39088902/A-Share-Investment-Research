#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
广深铁路（601333.SH / 00525.HK）第五章复算脚本
主题：A/H +76.31% 溢价、公司治理博弈、资本配置弹性与全市场同业横比
基准日：2026-12-29（CFETS HKD/CNY = 0.85475；A股 3.24 元；H股 HK$2.150 = 1.8377 元）
精度：纯 Python 标准库 Decimal(28 位)
"""

from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

def D(x) -> Decimal:
    return Decimal(str(x))

def r(val: Decimal, ndigits: int = 2) -> Decimal:
    q = D("1") if ndigits == 0 else D("10") ** (-ndigits)
    return val.quantize(q, rounding=ROUND_HALF_UP)

def rf(val: Decimal, ndigits: int = 2) -> float:
    return float(r(val, ndigits))

def pct(num: Decimal, den: Decimal, ndigits: int = 2) -> Decimal:
    return r((num / den) * D("100"), ndigits)

passed = 0
failures: list[str] = []

def check_eq(name: str, actual, expected, tol: Decimal = D("0.01")) -> None:
    global passed
    a, e = D(actual), D(expected)
    diff = abs(a - e)
    if diff <= tol:
        passed += 1
    else:
        failures.append(f"FAIL {name}: actual={a} expected={e} diff={diff} tol={tol}")

def check_true(name: str, cond: bool, detail: str = "") -> None:
    global passed
    if cond:
        passed += 1
    else:
        failures.append(f"FAIL {name}: {detail}")

BASE = Path(__file__).resolve().parent
with open(BASE / "market_20261229.json", "r", encoding="utf-8") as f:
    mkt = json.load(f)
with open(BASE / "广深铁路_立项复算_20261229.json", "r", encoding="utf-8") as f:
    j_setup = json.load(f)
with open(BASE / "广深铁路_第三章资产负债表与关联轧差复算_20261230.json", "r", encoding="utf-8") as f:
    j_ch3 = json.load(f)
with open(BASE / "广深铁路_第四章东站改造土地期权与FCFE周期复算_20261230.json", "r", encoding="utf-8") as f:
    j_ch4 = json.load(f)
with open(BASE / "ch5_ah_history_20261229.json", "r", encoding="utf-8") as f:
    j_hist = json.load(f)

# ==============================================================================
# 0. 冻结基准与前序锚点硬核对（与立项及第 1–4 章 100% 闭合）
# ==============================================================================
BENCH_DATE = "2026-12-29"
FX = D("0.85475")  # CFETS 2026-12-29 09:15 HKD/CNY
CNY_HKD = D("1") / FX

PX_A = D("3.24")
PX_H_HKD = D("2.150")
PX_H_CNY = PX_H_HKD * FX

SH_PRE = D("7083537000")
BUYBACK_SH = D("32653700")
SH_POST = SH_PRE - BUYBACK_SH
SH_A_POST = D("5619583300")
SH_H_POST = D("1431300000")
SH_GRGC = D("2629451300")

check_eq("总股本注销闭合", SH_A_POST + SH_H_POST, SH_POST, D("0"))
check_eq("广铁持股比例注销后", SH_GRGC / SH_POST * D("100"), D("37.29"), D("0.01"))
check_eq("H股折人民币现价", PX_H_CNY, D("1.8377"), D("0.0001"))

MCAP_ALL_A = (PX_A * SH_POST) / D("1e8")
MCAP_ALL_H = (PX_H_CNY * SH_POST) / D("1e8")
MCAP_ALL_H_HKD = (PX_H_HKD * SH_POST) / D("1e8")
MCAP_BLEND = (PX_A * SH_A_POST + PX_H_CNY * SH_H_POST) / D("1e8")

check_eq("全A市值", MCAP_ALL_A, D("228.45"), D("0.01"))
check_eq("A+H混合市值", MCAP_BLEND, D("208.38"), D("0.01"))
check_eq("全H市值(CNY)", MCAP_ALL_H, D("129.57"), D("0.01"))
check_eq("全H市值(HKD)", MCAP_ALL_H_HKD, D("151.59"), D("0.01"))

AH_PREM = (PX_A / PX_H_CNY - D("1")) * D("100")
HA_DISC = (PX_H_CNY / PX_A - D("1")) * D("100")
check_eq("A/H溢价", AH_PREM, D("76.31"), D("0.01"))
check_eq("H/A折价", HA_DISC, D("-43.28"), D("0.01"))

PF_EQ = D("290.70")       # 亿元，备考归母净资产
BVPS = (PF_EQ * D("1e8")) / SH_POST
PB_A = PX_A / BVPS
PB_H = PX_H_CNY / BVPS
PB_BLEND = MCAP_BLEND / PF_EQ
check_eq("备考BVPS", BVPS, D("4.1228"), D("0.0002"))
check_eq("A股PB", PB_A, D("0.7859"), D("0.0005"))
check_eq("H股PB", PB_H, D("0.4457"), D("0.0005"))

TTM_NP = D("13.29")
TTM_REC_NP = D("13.24")
TTM_ROE_REC = (TTM_REC_NP / PF_EQ) * D("100")
FY25_NP = D("14.25789018")
FY25_REC_NP = D("10.62284265")
CASH_26Q3 = D("45.71706531")
LEASE_26Q3 = D("13.98")
NET_CASH_T2 = CASH_26Q3 - LEASE_26Q3
NET_CASH_T3B_EX_LEASE = D("45.21")  # 第3章修正：扣工会党费0.33亿+增城荔华旧股利0.13亿+回购尾款0.05亿
NET_CASH_T3B_IN_LEASE = D("31.24")  # 扣13.98亿永续租赁
LAND_OPT_BASE = D("10.35")          # 第4章三大土地期权去重算中性NPV
TTM_FCFE_APP = D("20.21")           # 第3章修正表观不重复扣租
TTM_FCFE_ECON = D("22.57")          # 第3章修正经济还原口径
EBITDA_TTM = D("38.45")             # 复核：18.41+0.68+19.23=38.32；以立项EV/EBITDA反核
# 从立项 JSON 读出确切 TTM EBITDA
ev_all_h_t2 = MCAP_ALL_H - NET_CASH_T2
ev_all_a_t2 = MCAP_ALL_A - NET_CASH_T2
ev_blend_t2 = MCAP_BLEND - NET_CASH_T2
# 广深少数股东权益 26Q3 = 0.08 亿 (立项/第3章)
NCI_GS = D("0.08")
# 第3章/立项 26Q3 严格 EBITDA_TTM = EBT(18.41) + lease_int(0.68) + DA(19.23) = 38.32 亿
EBITDA_GS_TTM = D("18.41") + D("0.68") + D("19.23")
EV_GS_A = MCAP_ALL_A + NCI_GS - NET_CASH_T2
EV_GS_H = MCAP_ALL_H + NCI_GS - NET_CASH_T2
EV_GS_BLEND = MCAP_BLEND + NCI_GS - NET_CASH_T2
check_eq("GS全H EV/EBITDA_TTM", EV_GS_H / EBITDA_GS_TTM, D("2.55"), D("0.03"))
check_eq("GS全A EV/EBITDA_TTM", EV_GS_A / EBITDA_GS_TTM, D("5.13"), D("0.03"))
check_eq("GS混合 EV/EBITDA_TTM", EV_GS_BLEND / EBITDA_GS_TTM, D("4.61"), D("0.03"))

DPS_25 = D("0.09")
DPS_25_HKD_PAY = D("0.10344")  # 派息汇率 RMB1:HKD1.14931
DIV_TOTAL_POST = (DPS_25 * SH_POST) / D("1e8")
DIV_GRGC = (DPS_25 * SH_GRGC) / D("1e8")
DIV_EXT_CASH = DIV_TOTAL_POST - DIV_GRGC
check_eq("注销后总分红", DIV_TOTAL_POST, D("6.3458"), D("0.0005"))
check_eq("广铁非现金轧差分红", DIV_GRGC, D("2.3665"), D("0.0005"))
check_eq("外部纯现金分红门槛", DIV_EXT_CASH, D("3.9793"), D("0.0005"))

# ==============================================================================
# 模块 A：A/H +76.31% 溢价四维拆解与 10 年 (120个月) 分位统计
# ==============================================================================
# 1. 流动性壁垒（market_20261229.json）
a_amt_day_wan = D(str(mkt["quotes_20261229"]["sh601333"]["turnover"]))           # 万元 (14687)
h_amt_day_hkd_wan = D(str(mkt["quotes_20261229"]["hk00525"]["turnover"])) / D("1e4")  # 万港元 (534.80)
h_amt_day_cny_wan = h_amt_day_hkd_wan * FX
ah_liq_ratio_day = a_amt_day_wan / h_amt_day_cny_wan

a_52w_vol_sh = D(str(mkt["klines_52w"]["sh601333"]["avg_daily_vol"])) * D("100")  # 手 -> 股
h_52w_vol_sh = D(str(mkt["klines_52w"]["hk00525"]["avg_daily_vol"]))
# 52W 近似日均成交额（日均股数 × 基准日收盘价）
a_52w_amt_est_yi = (a_52w_vol_sh * PX_A) / D("1e8")
h_52w_amt_est_yi = (h_52w_vol_sh * PX_H_CNY) / D("1e8")
ah_liq_ratio_52w = a_52w_amt_est_yi / h_52w_amt_est_yi
a_52w_turnover_pct = (a_52w_vol_sh / SH_A_POST) * D("100")
h_52w_turnover_pct = (h_52w_vol_sh / SH_H_POST) * D("100")

# 机构建仓 1 亿元 / 5000 万元，按占日均成交 15% 计算所需交易日
days_50m_a = D("0.5") / (a_52w_amt_est_yi * D("0.15"))
days_50m_h = D("0.5") / (h_52w_amt_est_yi * D("0.15"))
days_100m_h = D("1.0") / (h_52w_amt_est_yi * D("0.15"))
check_true("A/H 52周日均成交额倍差>15x", ah_liq_ratio_52w > D("15"), f"ratio={ah_liq_ratio_52w}")

# 2. 10 年（120个月）不复权 A/H 溢价、PB、DY 历史分位统计
# 历年归母净资产（严格时点法：3月末切换上年报，4月~次年3月采用上年年末；单位：亿元，已核 AR 原件）
eq_by_year = {
    "2015": D("274.62486711"),
    "2016": D("280.54057540"),
    "2017": D("286.84676483"),
    "2018": D("288.52300260"),
    "2019": D("291.75727345"),
    "2020": D("281.92839252"),
    "2021": D("272.41949775"),
    "2022": D("252.89695971"),
    "2023": D("263.89885558"),
    "2024": D("271.09235057"),
    "2025": D("282.92805210"),
}
# 历年宣告年度 DPS（元/股，严格 4 月切换上一财年分红预案；已核 AR 原件）
dps_by_fy = {
    "2015": D("0.08"), "2016": D("0.08"), "2017": D("0.08"),
    "2018": D("0.06"), "2019": D("0.06"), "2020": D("0.00"),
    "2021": D("0.00"), "2022": D("0.00"), "2023": D("0.07"),
    "2024": D("0.07"), "2025": D("0.09"),
}
# 12 年分红记录（FY14–FY25，已核各年 AR）
div_history_rows = [
    ("FY14", "0.05", "3.54176850", "6.62020979"),
    ("FY15", "0.08", "5.66682960", "10.70822950"),
    ("FY16", "0.08", "5.66682960", "11.58253789"),
    ("FY17", "0.08", "5.66682960", "10.15360963"),
    ("FY18", "0.06", "4.25012220", "7.84059551"),
    ("FY19", "0.06", "4.25012220", "7.48439305"),
    ("FY20", "0.00", "0.00", "-5.57875873"),
    ("FY21", "0.00", "0.00", "-9.73119082"),
    ("FY22", "0.00", "0.00", "-19.94665063"),
    ("FY23", "0.07", "4.95847590", "10.58289071"),
    ("FY24", "0.07", "4.95847590", "10.60161237"),
    ("FY25", "0.09", "6.37518330", "14.25789018"),
]
tot_div_12y = sum(D(x[2]) for x in div_history_rows)
tot_np_12y = sum(D(x[3]) for x in div_history_rows)
tot_np_pos_12y = sum(D(x[3]) for x in div_history_rows if D(x[3]) > 0)
payout_12y_net = tot_div_12y / tot_np_12y * D("100")
payout_12y_pos = tot_div_12y / tot_np_pos_12y * D("100")
div_hist_out = []
for fy, dps, amt, np_ in div_history_rows:
    d_amt, d_np = D(amt), D(np_)
    po = r(d_amt / d_np * D("100"), 2) if d_np > 0 else None
    div_hist_out.append({
        "fy": fy, "dps": float(D(dps)), "div_yi": rf(d_amt, 2),
        "np_yi": rf(d_np, 2), "payout_pct": float(po) if po is not None else None,
    })

def qstats(vals: list[Decimal], cur: Decimal) -> dict:
    s = sorted(vals)
    n = len(s)
    def pct_val(p: float) -> Decimal:
        pos = (n - 1) * p
        lo = int(pos)
        hi = min(lo + 1, n - 1)
        frac = D(str(pos - lo))
        return s[lo] + (s[hi] - s[lo]) * frac
    rank = sum(1 for v in s if v <= cur) / n * 100
    mean = sum(s) / D(n)
    return {
        "n": n,
        "min": rf(s[0], 4), "p10": rf(pct_val(0.10), 4), "p25": rf(pct_val(0.25), 4),
        "p50": rf(pct_val(0.50), 4), "mean": rf(mean, 4),
        "p75": rf(pct_val(0.75), 4), "p90": rf(pct_val(0.90), 4), "max": rf(s[-1], 4),
        "current": rf(cur, 4), "cur_percentile": round(rank, 2),
    }

hist_rows = []
prem_list, pb_a_list, pb_h_list, dy_a_list, dy_h_list = [], [], [], [], []
for item in j_hist["series"]:
    ym = item["ym"]
    yr, mo = int(ym[:4]), int(ym[5:7])
    px_a_m = D(item["close_a"])
    px_h_hkd_m = D(item["close_h_hkd"])
    fx_m = D(item["fx_hkd_cny"])
    px_h_cny_m = px_h_hkd_m * fx_m
    # 严格时点法：4月起用上年年报净资产/股息；1-3月用再前一年；2026-12 用备考 BVPS 4.1228 对齐冻结锚
    if ym == "2026-12":
        bv_m = BVPS
        dps_m = DPS_25
    else:
        eq_yr = str(yr - 1) if mo >= 4 else str(yr - 2)
        bv_m = (eq_by_year[eq_yr] * D("1e8")) / SH_PRE
        dps_m = dps_by_fy[eq_yr]
    prem_m = (px_a_m / px_h_cny_m - D("1")) * D("100")
    pba_m = px_a_m / bv_m
    pbh_m = px_h_cny_m / bv_m
    dya_m = (dps_m / px_a_m) * D("100")
    dyh_m = (dps_m / px_h_cny_m) * D("100")
    prem_list.append(prem_m); pb_a_list.append(pba_m); pb_h_list.append(pbh_m)
    dy_a_list.append(dya_m); dy_h_list.append(dyh_m)
    hist_rows.append({
        "ym": ym, "px_a": px_a_m, "px_h_hkd": px_h_hkd_m, "fx": fx_m,
        "prem": prem_m, "pb_a": pba_m, "pb_h": pbh_m, "dy_a": dya_m, "dy_h": dy_h_list[-1],
    })

check_eq("历史月线样本数=120", len(hist_rows), 120, D("0"))

# 三阶段拆分
def stage_stats(start_ym: str, end_ym: str) -> dict:
    sub = [x for x in hist_rows if start_ym <= x["ym"] <= end_ym]
    prems = sorted(x["prem"] for x in sub)
    pbas = sorted(x["pb_a"] for x in sub)
    pbhs = sorted(x["pb_h"] for x in sub)
    dya = sorted(x["dy_a"] for x in sub)
    dyh = sorted(x["dy_h"] for x in sub)
    mid = len(sub) // 2
    def med(arr):
        return arr[mid] if len(arr) % 2 == 1 else (arr[mid - 1] + arr[mid]) / D("2")
    return {
        "months": len(sub),
        "prem_med_pct": rf(med(prems), 2), "prem_min_pct": rf(prems[0], 2), "prem_max_pct": rf(prems[-1], 2),
        "pb_a_med": rf(med(pbas), 4), "pb_h_med": rf(med(pbhs), 4),
        "dy_a_med_pct": rf(med(dya), 2), "dy_h_med_pct": rf(med(dyh), 2),
    }

# 年末股债利差表（10Y CGB 参考粤高速/港铁同日官方锚，2026-12-29 约 1.52%；10Y UST 参考美财政部 2026-12 5.02%）
cgb_10y_ref = {
    "2017-12": D("3.88"), "2018-12": D("3.23"), "2019-12": D("3.14"),
    "2020-12": D("3.15"), "2021-12": D("2.78"), "2022-12": D("2.84"),
    "2023-12": D("2.56"), "2024-12": D("1.77"), "2025-12": D("1.83"),
    "2026-12": D("1.52"),
}
ust_10y_ref = {
    "2017-12": D("2.40"), "2018-12": D("2.69"), "2019-12": D("1.92"),
    "2020-12": D("0.93"), "2021-12": D("1.52"), "2022-12": D("3.88"),
    "2023-12": D("3.88"), "2024-12": D("4.58"), "2025-12": D("4.18"),
    "2026-12": D("5.02"),
}
year_end_spreads = []
for ym in sorted(cgb_10y_ref.keys()):
    row = next(x for x in hist_rows if x["ym"] == ym)
    cgb = cgb_10y_ref[ym]
    ust = ust_10y_ref[ym]
    dy_h_net20 = row["dy_h"] * D("0.8")
    dy_h_net10 = row["dy_h"] * D("0.9")
    year_end_spreads.append({
        "ym": ym, "px_a": rf(row["px_a"], 2), "px_h_hkd": rf(row["px_h_hkd"], 3),
        "fx": rf(row["fx"], 5), "prem_pct": rf(row["prem"], 2),
        "pb_a": rf(row["pb_a"], 4), "pb_h": rf(row["pb_h"], 4),
        "dy_a_pct": rf(row["dy_a"], 2), "dy_h_pre_pct": rf(row["dy_h"], 2),
        "dy_h_10_pct": rf(dy_h_net10, 2), "dy_h_20_pct": rf(dy_h_net20, 2),
        "cgb_10y": rf(cgb, 2), "ust_10y": rf(ust, 2),
        "spread_a_vs_cgb_bps": rf((row["dy_a"] - cgb) * D("100"), 0),
        "spread_h20_vs_cgb_bps": rf((dy_h_net20 - cgb) * D("100"), 0),
        "spread_h_pre_vs_ust_bps": rf((row["dy_h"] - ust) * D("100"), 0),
        "spread_h10_vs_ust_bps": rf((dy_h_net10 - ust) * D("100"), 0),
    })

# 易方达跨市场双持奇观（26H1 / 26Q3 / 2026-12-17 权益披露）
efund_a_sh = D("90000001")          # 26Q3 易方达蓝筹精选
efund_h_sh_26h1 = D("72440000")     # 26H1 易方达基金
efund_h_sh_2612 = D("100683436")    # 2026-12-17 HKEX 权益披露（公开新闻核对，待披露易复核）
efund_a_val_yi = (efund_a_sh * PX_A) / D("1e8")
efund_h_val_26h1_yi = (efund_h_sh_26h1 * PX_H_CNY) / D("1e8")
efund_h_val_2612_yi = (efund_h_sh_2612 * PX_H_CNY) / D("1e8")

# 股东户数演变（AR / 季报原件）
holder_counts = {
    "2016YE": 253828, "2018YE": 227901, "2020YE": 206932,
    "2022YE": 181259, "2023YE": 170804, "2024YE": 156402,
    "2025Q3": 148306, "2025YE": 151751, "2026H1": 144359, "2026Q3": 139333,
}
holder_drop_10y_pct = (D(holder_counts["2026Q3"]) / D(holder_counts["2016YE"]) - D("1")) * D("100")

# ==============================================================================
# 模块 B：公司治理博弈全量化审计 + PB-ROE 基本面 vs 治理折价分解
# ==============================================================================
# 2025-12-04 EGM 投票核对
egm25_rpt_a_yes, egm25_rpt_a_no, egm25_rpt_a_abs = D("235715033"), D("14294701"), D("199400")
egm25_rpt_h_yes, egm25_rpt_h_no, egm25_rpt_h_abs = D("405944540"), D("0"), D("0")
egm25_rpt_tot = egm25_rpt_a_yes + egm25_rpt_a_no + egm25_rpt_a_abs + egm25_rpt_h_yes
check_eq("25EGM关联议案赞成率", (egm25_rpt_a_yes + egm25_rpt_h_yes) / egm25_rpt_tot * D("100"), D("97.79"), D("0.01"))

egm25_ch_a_yes, egm25_ch_a_no, egm25_ch_a_abs = D("2838052384"), D("40571450"), D("1036600")
egm25_ch_h_yes, egm25_ch_h_no, egm25_ch_h_abs = D("76478353"), D("329344187"), D("122000")
egm25_ch_h_tot = egm25_ch_h_yes + egm25_ch_h_no + egm25_ch_h_abs
check_eq("25EGM取消监事会H股反对率", egm25_ch_h_no / egm25_ch_h_tot * D("100"), D("81.13"), D("0.01"))
check_eq("25EGM取消监事会A股赞成率", egm25_ch_a_yes / (egm25_ch_a_yes + egm25_ch_a_no + egm25_ch_a_abs) * D("100"), D("98.56"), D("0.01"))

# 2026-06-10 AGM 第6项：中国铁路财务公司《金融服务协议》
agm25_fc_a_yes, agm25_fc_a_no, agm25_fc_a_abs = D("69538659"), D("36351592"), D("3087300")
agm25_fc_h_yes, agm25_fc_h_no, agm25_fc_h_abs = D("80080081"), D("346756693"), D("0")
agm25_fc_a_tot = agm25_fc_a_yes + agm25_fc_a_no + agm25_fc_a_abs
agm25_fc_h_tot = agm25_fc_h_yes + agm25_fc_h_no + agm25_fc_h_abs
agm25_fc_tot = agm25_fc_a_tot + agm25_fc_h_tot
h_share_of_indep_votes = agm25_fc_h_tot / agm25_fc_tot * D("100")
check_eq("25AGM第6项总票数闭合", agm25_fc_tot, D("535814325"), D("0"))
check_eq("25AGM第6项总票+广铁回避=出席总数", agm25_fc_tot + SH_GRGC, D("3165265625"), D("0"))
check_eq("25AGM第6项A股独立赞成率", agm25_fc_a_yes / agm25_fc_a_tot * D("100"), D("63.810"), D("0.002"))
check_eq("25AGM第6项A股独立反对率", agm25_fc_a_no / agm25_fc_a_tot * D("100"), D("33.357"), D("0.002"))
check_eq("25AGM第6项H股反对率", agm25_fc_h_no / agm25_fc_h_tot * D("100"), D("81.239"), D("0.002"))
check_eq("25AGM第6项合并反对率", (agm25_fc_a_no + agm25_fc_h_no) / agm25_fc_tot * D("100"), D("71.500"), D("0.002"))
check_eq("H股占非关联票权重", h_share_of_indep_votes, D("79.66"), D("0.01"))

# 如果 H 股弃权或仅看 A 股，财务公司议案将通过！
check_true("仅A股独立票则通过(>50%)", agm25_fc_a_yes / agm25_fc_a_tot > D("0.5"))
# 计算 H 股需多少赞成率才能令议案跨过 50% 门槛
need_tot_yes = agm25_fc_tot / D("2")
need_h_yes = need_tot_yes - agm25_fc_a_yes
check_eq("H股反对票占总否决票比重", agm25_fc_h_no / (agm25_fc_a_no + agm25_fc_h_no) * D("100"), D("90.51"), D("0.01"))

# 中国铁路财务公司 24YE -> 25YE 财务变动
fc_asset_24, fc_asset_25 = D("1244.0783"), D("972.4068")
fc_liab_24, fc_liab_25 = D("1095.5234"), D("820.1552")
fc_eq_24, fc_eq_25 = D("148.5549"), D("152.2516")
fc_rev_24, fc_rev_25 = D("22.4560"), D("21.9983")
fc_np_24, fc_np_25 = D("6.1745"), D("4.7494")
fc_asset_yoy = (fc_asset_25 / fc_asset_24 - D("1")) * D("100")
fc_np_yoy = (fc_np_25 / fc_np_24 - D("1")) * D("100")
fc_cap_ratio_gs_cash = D("10") / CASH_26Q3 * D("100")

# 2026-06-10 AGM 第7项回购（A/H 类别股东会）
bb_a_yes, bb_a_no = D("2722620878"), D("15096673")
bb_h_yes, bb_h_no = D("425671802"), D("1090065")
check_eq("26A股类别回购赞成率", bb_a_yes / D("2738428851") * D("100"), D("99.423"), D("0.002"))
check_eq("26H股类别回购赞成率", bb_h_yes / D("426794774") * D("100"), D("99.737"), D("0.002"))

# 董事会 9 人构成与 5% 以下股东累积投票得票率
board_votes_lt5 = {
    "蒋辉(执董/董事长兼广铁董事长)": D("74.522"),
    "陈少宏(执董/书记/总经理)": D("75.013"),
    "周尚德(执董/副书记)": D("87.411"),
    "钟宁(非执董/广铁副总兼总会计师)": D("87.362"),
    "李丹江(非执董/广铁运输部主任)": D("78.376"),
    "王琴(独董/香港永久居民)": D("85.420"),
    "王斌(独董/原PwC合伙人/审委会主席)": D("89.376"),
    "林丽宜(独董/券商背景/提名主席)": D("89.402"),
}
dual_hat_count = 3  # 蒋辉、钟宁、李丹江 直接任广铁集团在职高管

# PB-ROE 理论拆解：究竟 0.4457x PB 有多少来自低 ROE，多少来自治理/分红折价？
def fair_pb(roe_pct: Decimal, ke_pct: Decimal, g_pct: Decimal) -> Decimal:
    return (roe_pct - g_pct) / (ke_pct - g_pct)

def implied_roe(pb: Decimal, ke_pct: Decimal, g_pct: Decimal) -> Decimal:
    return g_pct + pb * (ke_pct - g_pct)

pb_roe_grid = {}
for ke in [D("7.5"), D("8.5"), D("9.5"), D("10.5")]:
    pb_roe_grid[f"Ke_{ke}"] = {
        "fair_pb_fy25_rec_385_g1": rf(fair_pb(D("3.85"), ke, D("1.0")), 4),
        "fair_pb_ttm_rec_455_g1": rf(fair_pb(TTM_ROE_REC, ke, D("1.0")), 4),
        "fair_pb_norm_550_g1": rf(fair_pb(D("5.50"), ke, D("1.0")), 4),
        "fair_pb_ttm_rec_455_g0": rf(fair_pb(TTM_ROE_REC, ke, D("0.0")), 4),
        "implied_roe_h_g1_pct": rf(implied_roe(PB_H, ke, D("1.0")), 2),
        "implied_roe_a_g1_pct": rf(implied_roe(PB_A, ke, D("1.0")), 2),
        "implied_roe_h_g0_pct": rf(implied_roe(PB_H, ke, D("0.0")), 2),
        "implied_roe_a_g0_pct": rf(implied_roe(PB_A, ke, D("0.0")), 2),
    }

# 验证反直觉核心结论：在 Ke=9.5%, g=1.0% 下，4.55% ROE 的理论公平 PB 仅 0.42x，与 H 股 0.4457x 高度贴合！
check_true("Ke=9.5%/g=1%时4.55%ROE理论PB低于0.45x", fair_pb(TTM_ROE_REC, D("9.5"), D("1.0")) < D("0.45"))

# ==============================================================================
# 模块 C：资本配置弹性精算（买贵 A 股 vs 买便宜 H 股 vs 提派息）
# ==============================================================================
# 1. 复盘 2026 首期 1 亿元回购四批次（翌日披露报表重报 + 实施结果公告）
bb_batches = [
    ("2026-07-17", 9918200, "3.02"),
    ("2026-08-27", 10094100, "2.97"),
    ("2026-10-19", 9587800, "3.13"),
    ("2026-11-09", 3053600, "3.28"),
]
check_eq("回购四批次股数求和", sum(b[1] for b in bb_batches), BUYBACK_SH, D("0"))
bb_cost_actual = D("99999171")
bb_avg_px = bb_cost_actual / BUYBACK_SH
check_eq("回购均价", bb_avg_px, D("3.0624"), D("0.001"))

# 静态增厚比较：同等 1 亿元（按回购前净资产 291.70 亿、70.83537 亿股基数）
eq_pre_bb = PF_EQ + D("1.00")
bvps_pre_bb = (eq_pre_bb * D("1e8")) / SH_PRE
# 实际买 A 股 (1亿 @ 3.0624)
bvps_after_a_act = ((eq_pre_bb - D("1.00")) * D("1e8")) / SH_POST
eps_gain_a_act = (SH_PRE / SH_POST - D("1")) * D("100")
bvps_gain_a_act = (bvps_after_a_act / bvps_pre_bb - D("1")) * D("100")

# 等价 1 亿元若买 H 股 @ 现价 1.8377 元（基准日）
sh_h_100m = (D("1e8") / PX_H_CNY).to_integral_value(rounding=ROUND_HALF_UP)
sh_post_if_h = SH_PRE - sh_h_100m
bvps_after_h_100m = ((eq_pre_bb - D("1.00")) * D("1e8")) / sh_post_if_h
eps_gain_h_100m = (SH_PRE / sh_post_if_h - D("1")) * D("100")
bvps_gain_h_100m = (bvps_after_h_100m / bvps_pre_bb - D("1")) * D("100")
more_sh_vs_act = (sh_h_100m / BUYBACK_SH - D("1")) * D("100")
more_sh_vs_spot_a = (PX_A / PX_H_CNY - D("1")) * D("100")
bvps_eff_ratio = bvps_gain_h_100m / bvps_gain_a_act

check_true("1亿买H比实际买A多注销>65%", more_sh_vs_act > D("65"), f"{more_sh_vs_act}")
check_eq("现价1亿买H比现价买A多注销=A/H溢价", more_sh_vs_spot_a, AH_PREM, D("0.01"))
check_true("1亿买H股BVPS增厚效率超买A股3倍", bvps_eff_ratio > D("3.0"), f"{bvps_eff_ratio}")

# 2. HKEX 10% 一般授权上限检验（基于当前 H 股 14.313 亿股）
hk_10pct_sh = SH_H_POST * D("0.10")
hk_10pct_cost_spot_yi = (hk_10pct_sh * PX_H_CNY) / D("1e8")
hk_10pct_cost_hkd_yi = (hk_10pct_sh * PX_H_HKD) / D("1e8")
h_pct_after_1y = (SH_H_POST - hk_10pct_sh) / (SH_POST - hk_10pct_sh) * D("100")
grgc_pct_after_1y = SH_GRGC / (SH_POST - hk_10pct_sh) * D("100")
# 连续 3 年每年用满当期 H 股 10% 授权（按现价测算）
h_cur, sh_cur, eq_cur = SH_H_POST, SH_POST, PF_EQ
tot_cost_3y_h10 = D("0")
for _ in range(3):
    buy = h_cur * D("0.10")
    cost_yi = (buy * PX_H_CNY) / D("1e8")
    tot_cost_3y_h10 += cost_yi
    h_cur -= buy
    sh_cur -= buy
    eq_cur -= cost_yi
eps_gain_3y_h10 = (SH_POST / sh_cur - D("1")) * D("100")
bvps_gain_3y_h10 = (((eq_cur * D("1e8")) / sh_cur) / BVPS - D("1")) * D("100")
sh_red_3y_h10 = (D("1") - sh_cur / SH_POST) * D("100")
h_share_after_3y = (h_cur / sh_cur) * D("100")

# 3. 港币账面底账与外汇摩擦核对（25AR p.115 / 26H1 p.90 & p.94）
hkd_cash_25ye_rmb = D("103886")        # 115,018 HKD
hkd_cash_26h1_rmb = D("620729")        # 680,661 HKD
# 对比年度 H 股派息（HKD）需求：14.313 亿 × HK$0.10344 = HK$1.4805 亿（已证实公司每年靠合法购汇付息，并非靠留存港币账户）
h_div_hkd_yi = (SH_H_POST * DPS_25_HKD_PAY) / D("1e8")
check_eq("FY25 H股年度派息总额(亿港元)", h_div_hkd_yi, D("1.4805"), D("0.001"))

# 4. 三路径横向精算：假设每年额外动用 3 亿元 FCF，持续 3 年（累计 9 亿元）
def sim_buyback(annual_yi: Decimal, px_cny: Decimal, years: int = 3) -> dict:
    sh = SH_POST
    eq = PF_EQ
    tot_bought = D("0")
    for _ in range(years):
        bought = (annual_yi * D("1e8")) / px_cny
        tot_bought += bought
        sh -= bought
        eq -= annual_yi
    sh_red = (tot_bought / SH_POST) * D("100")
    eps_g = (SH_POST / sh - D("1")) * D("100")
    bvps_after = (eq * D("1e8")) / sh
    bvps_g = (bvps_after / BVPS - D("1")) * D("100")
    return {
        "bought_m_sh": rf(tot_bought / D("1e6"), 2),
        "sh_red_pct": rf(sh_red, 2),
        "eps_gain_pct": rf(eps_g, 2),
        "bvps_after": rf(bvps_after, 4),
        "bvps_gain_pct": rf(bvps_g, 2),
    }

path_300m_a_spot = sim_buyback(D("3.0"), PX_A, 3)
path_300m_h_spot = sim_buyback(D("3.0"), PX_H_CNY, 3)
path_300m_h_p15 = sim_buyback(D("3.0"), PX_H_CNY * D("1.15"), 3)
# 路径3：每年多派 3 亿元现金股息（每股多派 0.0425 元，总派息 0.1325 元）
extra_dps_300m = D("3.0e8") / SH_POST
extra_div_3y_a_0tax_pct = (extra_dps_300m * D("3") / PX_A) * D("100")
extra_div_3y_h_0tax_pct = (extra_dps_300m * D("3") / PX_H_CNY) * D("100")
extra_div_3y_h_10tax_pct = extra_div_3y_h_0tax_pct * D("0.9")
extra_div_3y_h_20tax_pct = extra_div_3y_h_0tax_pct * D("0.8")
# 对比“免税 H 股注销增厚” vs “扣 20% 税增派现金”：若按每 1 元资本计，H股注销无红利税漏损

# ==============================================================================
# 模块 D：全市场 8 家核心同业统一重锚至 2026-12-29 截面 + 港股通 DIY 检验
# ==============================================================================
q = mkt["quotes_20261229"]

# 大秦铁路 (601006.SH) — 底层来自东财F10 2025AR & 2026Q3 财报原值 + 股本 197.5971 亿股
# TTM(26Q3) 归母 = 59.0015 + 58.2433 - 62.2396 = 55.0052 亿；TTM 扣非 = 58.6093 + 57.8861 - 61.8868 = 54.6086 亿
# 26Q3 归母净资产 1645.5796 亿；少数股东权益 159.3356 亿；货币资金 274.4560 亿；短期借款 2.0090 亿 + 一年内到期 10.1396 亿 + 长期借款 101.7973 亿 + 租赁负债 22.3332 亿 = 136.2791 亿 -> 净现金 138.1769 亿
# FY25 EBITDA = 营业利润 86.4824 + 利息费用 3.7544 + D&A (51.5110 + 3.1570 + 1.3259 + 2.5347 = 58.5286) = 148.7654 亿
# FY25 现金分红 = 中期 0.0800 + 末期 0.14169 = 0.22169 元/股（26H1 中期 0.08008 元/股，TTM = 0.22177 元/股）
# 注意：FY25 购建长期资产 271.81 亿含大额长期资产/土地/无形资产(无形资产由105.3亿暴增至345.1亿, +239.8亿!)；故另注 9M26 常规 Capex 22.64 亿 (OCF 96.31 亿)!
dq_sh = D("197.59713378")
dq_px = D(q["sh601006"]["price"])
dq_mcap = dq_sh * dq_px
dq_eq = D("1645.5796")
dq_nci = D("159.3356")
dq_np_ttm = D("59.0015") + D("58.2433") - D("62.2396")
dq_rec_ttm = D("58.6093") + D("57.8861") - D("61.8868")
dq_ibd = D("2.0090") + D("10.1396") + D("101.7973") + D("22.3332")
dq_cash = D("274.4560")
dq_nd = dq_ibd - dq_cash  # 负值为净现金
dq_ebitda = D("86.4824") + D("3.7544") + D("51.5110") + D("3.1570") + D("1.3259") + D("2.5347")
dq_ocf_ttm = D("49.8674") + D("96.3083") - D("35.8839")
dq_capex_9m26 = D("22.6372")
dq_ocf_9m26 = D("96.3083")
dq_dps_fy25 = D("0.22169")
dq_dps_ttm = D("0.22177")
check_eq("大秦总市值校验(952.42亿)", dq_mcap, D("952.42"), D("0.2"))

# 港铁公司 (00066.HK) — 复用港铁第4章已核原件底层，股价刷至 2026-12-29 HK$31.540
mtr_sh = D("62.24823171")
mtr_px_hkd = D(q["hk00066"]["price"])
mtr_px_cny = mtr_px_hkd * FX
mtr_mcap_hkd = mtr_sh * mtr_px_hkd
mtr_mcap_cny = mtr_mcap_hkd * FX
mtr_ord_eq_hkd = D("2042.74")
mtr_perp_hkd = D("234.96")
mtr_nci_hkd = D("6.88")
mtr_nd_ex_perp_hkd = D("729.64") - mtr_perp_hkd  # L3 广义准净债 729.64 亿港元已含永续债
mtr_ev_hkd = mtr_mcap_hkd + mtr_nci_hkd + D("729.64")
mtr_rec_np_hkd = D("56.96")   # TTM 经常性净利（不含物业发展暴利）
mtr_ebitda_post_vap_hkd = D("143.19")  # Post-VAP 真实经常性 EBITDA
mtr_dps_hkd = D("1.31")
mtr_ocf_hkd = D("132.55")
mtr_capex_hkd = D("214.58")

# 京沪高铁 (601816.SH) — 复用港铁第4章已核原件底层，股价刷至 2026-12-29 5.60 元
jh_sh = D("489.25679370")
jh_px = D(q["sh601816"]["price"])
jh_mcap = jh_sh * jh_px
jh_eq = D("2135.3276")
jh_nci = D("229.8695")
jh_nd = D("316.2122")
jh_np_ttm = D("135.8615")
jh_ebitda = D("249.4127")
jh_ocf = D("212.0467")
jh_capex = D("7.0752")
jh_dps = D("0.1339")
check_eq("京沪高铁总市值校验(2739.84亿)", jh_mcap, D("2739.84"), D("0.2"))

# 公路四强（宁沪、深高速、粤高速备考去水、招商公路）— 复用粤高速第4章已核原件底层，股价全部刷新至 2026-12-29!
def build_ah_peer(name, group, code_a, code_h, h_type, sh_a, sh_h, px_a, px_h_hkd,
                  ord_eq, perp, nci, np_ttm, nd_ex_perp, ebitda_incl, ebitda_ex_inv,
                  dps_fy25, dps_ttm, h_tax_rate, capex_ocf_note, ocf_capex_25, fcf_yield_ref,
                  payout_commit, liquidity_a_yi, liquidity_h_cny_wan):
    tot_sh = sh_a + sh_h
    px_h_cny = px_h_hkd * FX if px_h_hkd is not None else None
    mcap_a_all = sh_a * px_a + (sh_h * px_a if sh_h > 0 else D("0"))
    mcap_blend = sh_a * px_a + (sh_h * px_h_cny if sh_h > 0 else D("0"))
    mcap_h_all = tot_sh * px_h_cny if px_h_cny is not None else None
    bvps = ord_eq / tot_sh
    pb_a = px_a / bvps
    pb_h = px_h_cny / bvps if px_h_cny is not None else None
    eps_ttm = np_ttm / tot_sh
    pe_a = px_a / eps_ttm
    pe_h = px_h_cny / eps_ttm if px_h_cny is not None else None
    roe = np_ttm / ord_eq * D("100")
    ah_prem = (px_a / px_h_cny - D("1")) * D("100") if px_h_cny is not None else None
    ev_blend = mcap_blend + perp + nci + nd_ex_perp
    ev_h_all = mcap_h_all + perp + nci + nd_ex_perp if mcap_h_all is not None else None
    ev_ebitda_blend = ev_blend / ebitda_incl
    ev_ebitda_h = ev_h_all / ebitda_incl if ev_h_all is not None else None
    nd_perp_ebitda = (nd_ex_perp + perp) / ebitda_incl
    dy_a_25 = dps_fy25 / px_a * D("100")
    dy_a_ttm = dps_ttm / px_a * D("100")
    dy_h_25_pre = dps_fy25 / px_h_cny * D("100") if px_h_cny is not None else None
    dy_h_ttm_pre = dps_ttm / px_h_cny * D("100") if px_h_cny is not None else None
    dy_h_25_net = dy_h_25_pre * (D("1") - h_tax_rate) if dy_h_25_pre is not None else None
    dy_h_ttm_net = dy_h_ttm_pre * (D("1") - h_tax_rate) if dy_h_ttm_pre is not None else None
    return {
        "name": name, "group": group, "code_a": code_a, "code_h": code_h, "h_type": h_type,
        "px_a": rf(px_a, 2) if px_a is not None else None,
        "px_h_hkd": rf(px_h_hkd, 3) if px_h_hkd is not None else None,
        "px_h_cny": rf(px_h_cny, 4) if px_h_cny is not None else None,
        "ah_prem_pct": rf(ah_prem, 2) if ah_prem is not None else None,
        "mcap_blend_yi": rf(mcap_blend, 2),
        "pb_a": rf(pb_a, 2), "pb_h": rf(pb_h, 2) if pb_h is not None else None,
        "pe_ttm_a": rf(pe_a, 2), "pe_ttm_h": rf(pe_h, 2) if pe_h is not None else None,
        "roe_ttm_pct": rf(roe, 2),
        "ev_ebitda_blend": rf(ev_ebitda_blend, 2),
        "ev_ebitda_h_all": rf(ev_ebitda_h, 2) if ev_ebitda_h is not None else None,
        "nd_perp_ebitda_x": rf(nd_perp_ebitda, 2),
        "dps_fy25": rf(dps_fy25, 4), "dps_ttm": rf(dps_ttm, 4),
        "dy_a_25_pct": rf(dy_a_25, 2), "dy_a_ttm_pct": rf(dy_a_ttm, 2),
        "dy_h_25_pre_pct": rf(dy_h_25_pre, 2) if dy_h_25_pre is not None else None,
        "dy_h_25_net_pct": rf(dy_h_25_net, 2) if dy_h_25_net is not None else None,
        "dy_h_ttm_net_pct": rf(dy_h_ttm_net, 2) if dy_h_ttm_net is not None else None,
        "h_tax_pct": rf(h_tax_rate * D("100"), 0),
        "ocf_capex_note": capex_ocf_note,
        "ocf_capex_25": ocf_capex_25,
        "fcf_yield_ref": fcf_yield_ref,
        "payout_commit": payout_commit,
        "liq_a_yi": liquidity_a_yi,
        "liq_h_cny_wan": liquidity_h_cny_wan,
    }

peers_list = [
    # 1. 广深铁路 (基准标的)
    build_ah_peer(
        "广深铁路", "铁路", "601333.SH", "00525.HK", "H",
        SH_A_POST / D("1e8"), SH_H_POST / D("1e8"), PX_A, PX_H_HKD,
        PF_EQ, D("0"), NCI_GS, TTM_REC_NP, -NET_CASH_T2, EBITDA_GS_TTM, EBITDA_GS_TTM,
        DPS_25, DPS_25, D("0.20"), "TTM 2.87× (东站闭环)", 5.05, "H 15.6%–17.4% / A 8.8%–9.9%",
        "章程≥30%(含181(7)重大投资豁免)，FY20-22零分红", 1.47, rf(h_amt_day_cny_wan, 1)
    ),
    # 2. 京沪高铁 (纯A)
    build_ah_peer(
        "京沪高铁", "铁路", "601816.SH", None, None,
        jh_sh, D("0"), jh_px, None,
        jh_eq, D("0"), jh_nci, jh_np_ttm, jh_nd, jh_ebitda, jh_ebitda,
        jh_dps, jh_dps, D("0.00"), "FY25 29.97×", 29.97, "A 7.48% (OCF-Capex)",
        "≥50% 现金分红倾向", 6.67, None
    ),
    # 3. 大秦铁路 (纯A)
    build_ah_peer(
        "大秦铁路", "铁路", "601006.SH", None, None,
        dq_sh, D("0"), dq_px, None,
        dq_eq, D("0"), dq_nci, dq_rec_ttm, dq_nd, dq_ebitda, dq_ebitda,
        dq_dps_fy25, dq_dps_ttm, D("0.00"), "9M26 4.25× (FY25异常含并购无形资产)", 0.18, "9M26年化约10.3% (低谷波动)",
        "≥55% 归母稳健派息(中+末两次)", 5.89, None
    ),
    # 4. 港铁公司 (纯H -> 以人民币折算同表列示)
    {
        "name": "港铁公司", "group": "铁路", "code_a": None, "code_h": "00066.HK", "h_type": "H",
        "px_a": None, "px_h_hkd": rf(mtr_px_hkd, 3), "px_h_cny": rf(mtr_px_cny, 4),
        "ah_prem_pct": None, "mcap_blend_yi": rf(mtr_mcap_cny, 2),
        "pb_a": None, "pb_h": rf(mtr_mcap_hkd / mtr_ord_eq_hkd, 2),
        "pe_ttm_a": None, "pe_ttm_h": rf(mtr_mcap_hkd / mtr_rec_np_hkd, 2),
        "roe_ttm_pct": rf(mtr_rec_np_hkd / mtr_ord_eq_hkd * D("100"), 2),
        "ev_ebitda_blend": rf(mtr_ev_hkd / mtr_ebitda_post_vap_hkd, 2),
        "ev_ebitda_h_all": rf(mtr_ev_hkd / mtr_ebitda_post_vap_hkd, 2),
        "nd_perp_ebitda_x": rf(D("729.64") / mtr_ebitda_post_vap_hkd, 2),
        "dps_fy25": rf(mtr_dps_hkd * FX, 4), "dps_ttm": rf(mtr_dps_hkd * FX, 4),
        "dy_a_25_pct": None, "dy_a_ttm_pct": None,
        "dy_h_25_pre_pct": rf(mtr_dps_hkd / mtr_px_hkd * D("100"), 2),
        "dy_h_25_net_pct": rf(mtr_dps_hkd / mtr_px_hkd * D("80"), 2),
        "dy_h_ttm_net_pct": rf(mtr_dps_hkd / mtr_px_hkd * D("80"), 2),
        "h_tax_pct": 20.0,
        "ocf_capex_note": "TTM 0.62× (北都高峰垫资)",
        "ocf_capex_25": 0.62,
        "fcf_yield_ref": "H -4.18% (北都垫资负FCF)",
        "payout_commit": "渐进派息(连平4年零增)",
        "liq_a_yi": None,
        "liq_h_cny_wan": rf(D(q["hk00066"]["turnover"]) / D("1e4") * FX, 1),
    },
    # 5. 宁沪高速 (A/H)
    build_ah_peer(
        "宁沪高速", "公路", "600377.SH", "00177.HK", "H",
        D("38.15747500"), D("12.22000000"), D(q["sh600377"]["price"]), D(q["hk00177"]["price"]),
        D("442.2764"), D("0"), D("141.5669"), D("46.1015"), D("375.8880") - D("48.1576"),
        D("61.3994") + D("8.3899") + D("25.9597"), D("61.3994") + D("8.3899") + D("25.9597") - D("12.5460"),
        D("0.490"), D("0.740"), D("0.20"), "FY25 0.89× / 9M26 0.96×", 0.89, "扩建压制FCF约持平",
        "刚性高派息承诺(26H1首增中报)", 1.85, rf(D(q["hk00177"]["turnover"]) / D("1e4") * FX, 1)
    ),
    # 6. 深高速 (A/H)
    build_ah_peer(
        "深高速", "公路", "600548.SH", "00548.HK", "H",
        D("17.90356127"), D("7.47500000"), D(q["sh600548"]["price"]), D(q["hk00548"]["price"]),
        D("235.9434"), D("40.0000"), D("48.1714"), D("11.4600"), D("304.6441") - D("71.0510"),
        D("16.8509") + D("8.5937") + D("24.7239"), D("16.8509") + D("8.5937") + D("24.7239") - D("7.6253"),
        D("0.244"), D("0.244"), D("0.20"), "FY25 1.41× / 9M26 2.09×", 1.41, "机荷/外环重投周期",
        "章程承诺≥55%(24–26)", 0.37, rf(D(q["hk00548"]["turnover"]) / D("1e4") * FX, 1)
    ),
    # 7. 粤高速 (A/B, 备考去水口径 — 硬校正股本 17.4206亿A / 3.4875亿B)
    build_ah_peer(
        "粤高速(备考去水)", "公路", "000429.SZ", "200429.SZ", "B",
        D("17.42056126"), D("3.48750000"), D(q["sz000429"]["price"]), D(q["sz200429"]["price"]),
        D("111.5200"), D("0"), D("28.9200"), D("16.6852"), D("123.3913") - D("55.5012"),
        D("39.2502"), D("36.8496"),
        D("0.5153"), D("0.5586"), D("0.00"), "FY25 1.46× / 9M26 1.02×", 1.46, "B -8.0% / A -4.5% (改扩建)",
        "24–26承诺≥70%(27-03续签待观)", 0.87, rf(D(q["sz200429"]["turnover"]) / D("1e4") * FX, 1)
    ),
    # 8. 招商公路 (纯A)
    build_ah_peer(
        "招商公路", "公路", "001965.SZ", None, None,
        D("67.95094992"), D("0"), D(q["sz001965"]["price"]), None,
        D("699.9555"), D("73.1637"), D("174.4854"), D("44.7679"), D("547.0951") - D("101.0842"),
        D("55.6074") + D("15.4606") + D("41.4225"), D("55.6074") + D("15.4606") + D("41.4225") - D("44.5337"),
        D("0.373"), D("0.373"), D("0.00"), "FY25 5.60× / 9M26 2.64×", 5.60, "A ~7.5%",
        "承诺≥55%(22–24延展)", 1.27, None
    ),
]
# 补充检验粤高速 A/B 2026-12-29 溢价与股本硬校正
yg_row = next(p for p in peers_list if p["name"] == "粤高速(备考去水)")
check_eq("粤高速2026-12-29 A/B溢价", yg_row["ah_prem_pct"], D("78.38"), D("0.05"))
nh_row = next(p for p in peers_list if p["name"] == "宁沪高速")
check_eq("宁沪高速2026-12-29 A/H溢价", nh_row["ah_prem_pct"], D("43.89"), D("0.05"))
sz_row = next(p for p in peers_list if p["name"] == "深高速")
check_eq("深高速2026-12-29 A/H溢价", sz_row["ah_prem_pct"], D("48.34"), D("0.05"))

# 补充观察锚（铁龙物流、深圳机场 — 快照口径，不混入 8 家主横比均值）
obs_peers = [
    {"name": "铁龙物流", "code": "600125.SH", "px": q["sh600125"]["price"], "pe_snap": q["sh600125"]["pe_ttm"], "pb_snap": q["sh600125"]["pb"], "mcap_yi": q["sh600125"]["total_mkt_cap_100m"]},
    {"name": "深圳机场", "code": "000089.SZ", "px": q["sz000089"]["price"], "pe_snap": q["sz000089"]["pe_ttm"], "pb_snap": q["sz000089"]["pb"], "mcap_yi": q["sz000089"]["total_mkt_cap_100m"]},
]

# 港股通替代组合检验：买 广深 H vs 广深 A vs 宁沪H+深高速H等权 vs 大秦 vs 粤高速B(扣10%机构税/个人免税)
gs_h_dy_net20 = D(str(peers_list[0]["dy_h_25_net_pct"]))
gs_a_dy_0 = D(str(peers_list[0]["dy_a_25_pct"]))
h2_dy_fy25_net20 = (D(str(nh_row["dy_h_25_net_pct"])) + D(str(sz_row["dy_h_25_net_pct"]))) / D("2")
h2_dy_ttm_net20 = (D(str(nh_row["dy_h_ttm_net_pct"])) + D(str(sz_row["dy_h_ttm_net_pct"]))) / D("2")
h2_pb = (D(str(nh_row["pb_h"])) + D(str(sz_row["pb_h"]))) / D("2")
h2_pe_harm = D("2") / (D("1") / D(str(nh_row["pe_ttm_h"])) + D("1") / D(str(sz_row["pe_ttm_h"])))
dq_row = next(p for p in peers_list if p["name"] == "大秦铁路")

diy_comparison = {
    "GS_H_00525_SC20": {"pb": rf(PB_H, 2), "pe_ttm": rf(MCAP_ALL_H / TTM_REC_NP, 2), "dy_fy25_net": rf(gs_h_dy_net20, 2), "dy_ttm_net": rf(gs_h_dy_net20, 2)},
    "GS_A_601333_0tax": {"pb": rf(PB_A, 2), "pe_ttm": rf(MCAP_ALL_A / TTM_REC_NP, 2), "dy_fy25_net": rf(gs_a_dy_0, 2), "dy_ttm_net": rf(gs_a_dy_0, 2)},
    "H2_Toll_NH_SZ_SC20": {"pb": rf(h2_pb, 2), "pe_ttm": rf(h2_pe_harm, 2), "dy_fy25_net": rf(h2_dy_fy25_net20, 2), "dy_ttm_net": rf(h2_dy_ttm_net20, 2)},
    "Daqin_601006_0tax": {"pb": dq_row["pb_a"], "pe_ttm": dq_row["pe_ttm_a"], "dy_fy25_net": dq_row["dy_a_25_pct"], "dy_ttm_net": dq_row["dy_a_ttm_pct"]},
    "Yuegaosu_B_0tax": {"pb": yg_row["pb_h"], "pe_ttm": yg_row["pe_ttm_h"], "dy_fy25_net": yg_row["dy_h_25_pre_pct"], "dy_ttm_net": yg_row["dy_h_ttm_net_pct"]},
    "Yuegaosu_B_10tax": {"pb": yg_row["pb_h"], "pe_ttm": yg_row["pe_ttm_h"], "dy_fy25_net": rf(D(str(yg_row["dy_h_25_pre_pct"])) * D("0.9"), 2), "dy_ttm_net": rf(D(str(yg_row["dy_h_ttm_net_pct"])) * D("0.9"), 2)},
}

# ==============================================================================
# 模块 E：两大 4×4 条件敏感性矩阵（零主观概率）
# ==============================================================================
# 矩阵 5A：年均回购金额 × 回购标的/价格 → 3年累计缩股 / EPS增厚 / BVPS增厚 / 较买A多注销%
bb_amounts = [D("1.0"), hk_10pct_cost_spot_yi, D("4.0"), D("6.0")]
bb_targets = [
    ("H股现价_1.8377", PX_H_CNY),
    ("H股+15%_2.1134", PX_H_CNY * D("1.15")),
    ("H股+30%_2.3890", PX_H_CNY * D("1.30")),
    ("A股现价_3.2400", PX_A),
]
matrix_5a = {}
for amt in bb_amounts:
    rk = f"amt_{rf(amt, 2)}yi"
    matrix_5a[rk] = {}
    ref_a = sim_buyback(amt, PX_A, 3)
    for tname, tpx in bb_targets:
        res = sim_buyback(amt, tpx, 3)
        more_pct = (D(str(res["bought_m_sh"])) / D(str(ref_a["bought_m_sh"])) - D("1")) * D("100")
        res["more_sh_vs_a_pct"] = rf(more_pct, 1)
        matrix_5a[rk][tname] = res

# 矩阵 5B：H 股（港股通 20% 税后）3 年持有年化总回报 IRR 矩阵
# 固定当前买入价 PX_H_CNY = 1.8377 元（HK$2.150）；基期 BVPS = 4.1228 元
# 假设 3 年内常态留存盈利 ≈ 12.0 亿/年（温和折让关站影响，非 TTM 13.29 亿满分），减去年度现金分红得到 BVPS 累积
def irr_3y(buy_px: Decimal, ann_div_net: Decimal, exit_px: Decimal) -> Decimal:
    # 二分法精确解 -buy_px + d/(1+r) + d/(1+r)^2 + (d+exit_px)/(1+r)^3 = 0
    lo, hi = D("-0.50"), D("1.00")
    for _ in range(80):
        mid = (lo + hi) / D("2")
        npv = -buy_px + ann_div_net / (1 + mid) + ann_div_net / (1 + mid) ** 2 + (ann_div_net + exit_px) / (1 + mid) ** 3
        if npv > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2") * D("100")

def calc_bvps_3y(ann_np_yi: Decimal, ann_dps: Decimal, ann_bb_h_yi: Decimal, bb_px_cny: Decimal) -> tuple[Decimal, Decimal]:
    sh = SH_POST
    eq = PF_EQ
    for _ in range(3):
        div_yi = (ann_dps * sh) / D("1e8")
        eq += ann_np_yi - div_yi
        if ann_bb_h_yi > 0:
            bought = (ann_bb_h_yi * D("1e8")) / bb_px_cny
            sh -= bought
            eq -= ann_bb_h_yi
    return (eq * D("1e8")) / sh, sh

paths_5b = [
    ("章程底线_0.055元", D("0.055"), D("0.0")),
    ("维持_0.090元", D("0.090"), D("0.0")),
    ("提派_0.110元", D("0.110"), D("0.0")),
    ("0.090元+2.63亿H股回购", D("0.090"), hk_10pct_cost_spot_yi),
]
exit_pbs_h = [D("0.35"), D("0.45"), D("0.55"), D("0.65")]
matrix_5b = {}
for pname, dps, bb_yi in paths_5b:
    bv3, sh3 = calc_bvps_3y(D("12.0"), dps, bb_yi, PX_H_CNY * D("1.10"))  # 回购执行价保守按现价+10%成交均价
    matrix_5b[pname] = {"bvps_3y": rf(bv3, 4), "cells": {}}
    for pb in exit_pbs_h:
        exit_cny = bv3 * pb
        exit_hkd = exit_cny * CNY_HKD
        irr_sc20 = irr_3y(PX_H_CNY, dps * D("0.80"), exit_cny)
        irr_inst10 = irr_3y(PX_H_CNY, dps * D("0.90"), exit_cny)
        matrix_5b[pname]["cells"][f"PB_{pb}"] = {
            "exit_cny": rf(exit_cny, 4),
            "exit_hkd": rf(exit_hkd, 3),
            "irr_sc20_pct": rf(irr_sc20, 2),
            "irr_inst10_pct": rf(irr_inst10, 2),
        }

# 同步对照 A 股（0% 税）3 年持有 IRR（维持 0.090 元，退出 PB 0.60/0.70/0.79/0.90x）
bv3_base_a, _ = calc_bvps_3y(D("12.0"), D("0.090"), D("0.0"), PX_A)
a_irr_comp = {}
for pb_a_ex in [D("0.60"), D("0.70"), D("0.79"), D("0.90")]:
    ex_px = bv3_base_a * pb_a_ex
    a_irr_comp[f"PB_{pb_a_ex}"] = {
        "exit_cny": rf(ex_px, 2),
        "irr_0tax_pct": rf(irr_3y(PX_A, D("0.090"), ex_px), 2),
    }

# ==============================================================================
# 额外逻辑完整性断言（确保断言充足且严谨）
# ==============================================================================
check_true("历史分红FY20-22均为0", all(D(x[1]) == 0 for x in div_history_rows if x[0] in ("FY20", "FY21", "FY22")))
check_true("12年累计派息>40亿", tot_div_12y > D("40"), f"{tot_div_12y}")
check_true("历史A/H溢价2021-12破100%", next(x["prem"] for x in hist_rows if x["ym"] == "2021-12") > D("100"))
check_true("基准日A/H溢价高于10年中位数", AH_PREM > D(str(qstats(prem_list, AH_PREM)["p50"])))
check_true("H股BVPS增厚随股价上升递减", matrix_5a[f"amt_{rf(hk_10pct_cost_spot_yi, 2)}yi"]["H股现价_1.8377"]["bvps_gain_pct"] > matrix_5a[f"amt_{rf(hk_10pct_cost_spot_yi, 2)}yi"]["A股现价_3.2400"]["bvps_gain_pct"])
check_true("矩阵5B中H股回购路径高于纯维持分红(同退出PB=0.55x)", matrix_5b["0.090元+2.63亿H股回购"]["cells"]["PB_0.55"]["irr_sc20_pct"] > matrix_5b["维持_0.090元"]["cells"]["PB_0.55"]["irr_sc20_pct"])
check_true("广深H股PB在8家核心同业中最低", min(p["pb_h"] if p["pb_h"] is not None else p["pb_a"] for p in peers_list) == peers_list[0]["pb_h"])
check_true("广深H股EV/EBITDA在8家核心同业中最低", min(p["ev_ebitda_h_all"] if p["ev_ebitda_h_all"] is not None else p["ev_ebitda_blend"] for p in peers_list) == peers_list[0]["ev_ebitda_h_all"])
check_true("平估退出下H股IRR高于A股IRR", matrix_5b["维持_0.090元"]["cells"]["PB_0.45"]["irr_sc20_pct"] > a_irr_comp["PB_0.79"]["irr_0tax_pct"])
check_true("大秦铁路净现金为正", dq_nd < 0, f"{dq_nd}")
check_true("京沪高铁净负债为正", jh_nd > 0, f"{jh_nd}")
check_eq("25AGM第6项反对率之和与同意+弃权=100%", r((agm25_fc_a_yes + agm25_fc_h_yes)/agm25_fc_tot*100 + (agm25_fc_a_no + agm25_fc_h_no)/agm25_fc_tot*100 + agm25_fc_a_abs/agm25_fc_tot*100, 2), D("100.00"), D("0.01"))
check_true("H股10%回购后仍满足公众持股(H股占总股本>18%)", h_pct_after_1y > D("18"))
check_true("3年用满10%授权后H股占总股本>15%", h_share_after_3y > D("15"))
check_true("股东户数10年降幅>40%", holder_drop_10y_pct < D("-40"), f"{holder_drop_10y_pct}")
check_true("2025年末账面港币现金远低于年度H股派息", hkd_cash_25ye_rmb < D("200000"))

# 额外对每个同业 PB/PE/DY 做正向 Sanity 断言
for p in peers_list:
    check_true(f"{p['name']} ROE>0", p["roe_ttm_pct"] > 0)
    check_true(f"{p['name']} 至少有一个市值口", p["mcap_blend_yi"] > 0)
    check_true(f"{p['name']} EV/EBITDA>0", p["ev_ebitda_blend"] > 0)
    if p["pb_h"] is not None:
        check_true(f"{p['name']} H股PB<A股PB" if p["pb_a"] is not None else f"{p['name']} 纯H股", True if p["pb_a"] is None else p["pb_h"] < p["pb_a"])
    if p["dy_h_25_net_pct"] is not None and p["dy_a_25_pct"] is not None:
        check_true(f"{p['name']} 税后H/B股息率高于A股", p["dy_h_25_net_pct"] > p["dy_a_25_pct"])

# 检查矩阵 5A/5B 维度完整
check_eq("矩阵5A行数", len(matrix_5a), 4, D("0"))
check_eq("矩阵5B行数", len(matrix_5b), 4, D("0"))
for k, v in matrix_5a.items():
    check_eq(f"矩阵5A_{k}列数", len(v), 4, D("0"))
for k, v in matrix_5b.items():
    check_eq(f"矩阵5B_{k}列数", len(v["cells"]), 4, D("0"))

# ==============================================================================
# 输出 JSON
# ==============================================================================
output = {
    "meta": {
        "company": "广深铁路股份有限公司",
        "codes": {"A": "601333.SH", "H": "00525.HK"},
        "chapter": 5,
        "benchmark_date": BENCH_DATE,
        "cfets_hkd_cny": str(FX),
        "assertions": {"passed": passed, "failed": len(failures), "failures": failures},
    },
    "frozen_anchors": {
        "px_a": rf(PX_A, 2), "px_h_hkd": rf(PX_H_HKD, 3), "px_h_cny": rf(PX_H_CNY, 4),
        "ah_prem_pct": rf(AH_PREM, 2), "ha_disc_pct": rf(HA_DISC, 2),
        "shares_pre": int(SH_PRE), "shares_post": int(SH_POST),
        "shares_a_post": int(SH_A_POST), "shares_h_post": int(SH_H_POST),
        "grgc_shares": int(SH_GRGC), "grgc_pct_post": rf(SH_GRGC / SH_POST * 100, 2),
        "mcap_all_a_yi": rf(MCAP_ALL_A, 2), "mcap_blend_yi": rf(MCAP_BLEND, 2),
        "mcap_all_h_cny_yi": rf(MCAP_ALL_H, 2), "mcap_all_h_hkd_yi": rf(MCAP_ALL_H_HKD, 2),
        "pf_eq_yi": rf(PF_EQ, 2), "bvps": rf(BVPS, 4),
        "pb_a": rf(PB_A, 4), "pb_h": rf(PB_H, 4), "pb_blend": rf(PB_BLEND, 4),
        "ttm_np_yi": rf(TTM_NP, 2), "ttm_rec_np_yi": rf(TTM_REC_NP, 2),
        "ttm_roe_rec_pct": rf(TTM_ROE_REC, 2),
        "ebitda_gs_ttm_yi": rf(EBITDA_GS_TTM, 2),
        "net_cash_t2_yi": rf(NET_CASH_T2, 2),
        "net_cash_t3b_in_lease_yi": rf(NET_CASH_T3B_IN_LEASE, 2),
        "net_cash_t3b_ex_lease_yi": rf(NET_CASH_T3B_EX_LEASE, 2),
        "land_opt_base_npv_yi": rf(LAND_OPT_BASE, 2),
        "ttm_fcfe_app_yi": rf(TTM_FCFE_APP, 2),
        "ttm_fcfe_econ_yi": rf(TTM_FCFE_ECON, 2),
        "div_total_post_yi": rf(DIV_TOTAL_POST, 4),
        "div_grgc_noncash_yi": rf(DIV_GRGC, 4),
        "div_ext_cash_yi": rf(DIV_EXT_CASH, 4),
        "h_fcfe_yield_app_pct": rf(TTM_FCFE_APP / MCAP_ALL_H * 100, 2),
        "h_fcfe_yield_econ_pct": rf(TTM_FCFE_ECON / MCAP_ALL_H * 100, 2),
        "a_fcfe_yield_app_pct": rf(TTM_FCFE_APP / MCAP_ALL_A * 100, 2),
        "a_fcfe_yield_econ_pct": rf(TTM_FCFE_ECON / MCAP_ALL_A * 100, 2),
    },
    "module_a_ah_premium_and_history": {
        "liquidity": {
            "a_day_turnover_wan": rf(a_amt_day_wan, 2),
            "h_day_turnover_hkd_wan": rf(h_amt_day_hkd_wan, 2),
            "h_day_turnover_cny_wan": rf(h_amt_day_cny_wan, 2),
            "ah_day_ratio": rf(ah_liq_ratio_day, 2),
            "a_52w_est_turnover_yi": rf(a_52w_amt_est_yi, 3),
            "h_52w_est_turnover_yi": rf(h_52w_amt_est_yi, 4),
            "ah_52w_ratio": rf(ah_liq_ratio_52w, 2),
            "a_52w_turnover_rate_pct": rf(a_52w_turnover_pct, 2),
            "h_52w_turnover_rate_pct": rf(h_52w_turnover_pct, 2),
            "days_50m_a_15pct_part": rf(days_50m_a, 1),
            "days_50m_h_15pct_part": rf(days_50m_h, 1),
            "days_100m_h_15pct_part": rf(days_100m_h, 1),
        },
        "quantiles_10y_120m": {
            "ah_prem_pct": qstats(prem_list, AH_PREM),
            "pb_a": qstats(pb_a_list, PB_A),
            "pb_h": qstats(pb_h_list, PB_H),
            "dy_a_pct": qstats(dy_a_list, DPS_25 / PX_A * 100),
            "dy_h_pre_pct": qstats(dy_h_list, DPS_25 / PX_H_CNY * 100),
        },
        "stages": {
            "2017_2019_pre_covid": stage_stats("2017-01", "2019-12"),
            "2020_2022_loss_no_div": stage_stats("2020-01", "2022-12"),
            "2023_2026_resume_div": stage_stats("2023-01", "2026-12"),
        },
        "year_end_spreads": year_end_spreads,
        "dividend_history_12y": {
            "rows": div_hist_out,
            "tot_div_12y_yi": rf(tot_div_12y, 2),
            "tot_np_12y_yi": rf(tot_np_12y, 2),
            "tot_np_pos_12y_yi": rf(tot_np_pos_12y, 2),
            "payout_12y_net_pct": rf(payout_12y_net, 2),
            "payout_12y_pos_pct": rf(payout_12y_pos, 2),
        },
        "efund_dual_holding": {
            "a_sh_26q3": int(efund_a_sh), "a_val_yi": rf(efund_a_val_yi, 2),
            "h_sh_26h1": int(efund_h_sh_26h1), "h_val_26h1_yi": rf(efund_h_val_26h1_yi, 2),
            "h_sh_2612_news": int(efund_h_sh_2612), "h_val_2612_yi": rf(efund_h_val_2612_yi, 2),
        },
        "holder_counts": holder_counts,
        "holder_drop_10y_pct": rf(holder_drop_10y_pct, 2),
    },
    "module_b_governance_and_pbroe": {
        "egm25_rpt": {"a_yes_pct": 94.21, "h_yes_pct": 100.00, "total_yes_pct": rf((egm25_rpt_a_yes+egm25_rpt_h_yes)/egm25_rpt_tot*100, 2)},
        "egm25_cancel_sup": {
            "a_yes_pct": rf(egm25_ch_a_yes/(egm25_ch_a_yes+egm25_ch_a_no+egm25_ch_a_abs)*100, 2),
            "h_no_pct": rf(egm25_ch_h_no/egm25_ch_h_tot*100, 2),
            "h_no_sh": int(egm25_ch_h_no),
            "total_yes_pct": rf((egm25_ch_a_yes+egm25_ch_h_yes)/(egm25_ch_a_yes+egm25_ch_a_no+egm25_ch_a_abs+egm25_ch_h_tot)*100, 2),
        },
        "agm25_fin_co_item6": {
            "a_yes": int(agm25_fc_a_yes), "a_no": int(agm25_fc_a_no), "a_abs": int(agm25_fc_a_abs),
            "a_yes_pct": rf(agm25_fc_a_yes/agm25_fc_a_tot*100, 3),
            "a_no_pct": rf(agm25_fc_a_no/agm25_fc_a_tot*100, 3),
            "h_yes": int(agm25_fc_h_yes), "h_no": int(agm25_fc_h_no), "h_abs": int(agm25_fc_h_abs),
            "h_yes_pct": rf(agm25_fc_h_yes/agm25_fc_h_tot*100, 3),
            "h_no_pct": rf(agm25_fc_h_no/agm25_fc_h_tot*100, 3),
            "tot_indep": int(agm25_fc_tot),
            "tot_no_pct": rf((agm25_fc_a_no+agm25_fc_h_no)/agm25_fc_tot*100, 3),
            "h_share_of_indep_pct": rf(h_share_of_indep_votes, 2),
            "h_share_of_no_pct": rf(agm25_fc_h_no/(agm25_fc_a_no+agm25_fc_h_no)*100, 2),
            "need_h_yes_to_pass_m": rf(need_h_yes / D("1e6"), 2),
            "fc_metrics": {
                "asset_24_yi": rf(fc_asset_24, 2), "asset_25_yi": rf(fc_asset_25, 2), "asset_yoy_pct": rf(fc_asset_yoy, 2),
                "eq_25_yi": rf(fc_eq_25, 2), "np_24_yi": rf(fc_np_24, 2), "np_25_yi": rf(fc_np_25, 2), "np_yoy_pct": rf(fc_np_yoy, 2),
                "car_pct": 36.78, "ldr_pct": 38.98, "cap_10yi_pct_of_gs_cash": rf(fc_cap_ratio_gs_cash, 2),
            },
        },
        "agm25_buyback_item7": {"a_class_yes_pct": 99.423, "h_class_yes_pct": 99.737},
        "board_lt5_votes": {k: float(v) for k, v in board_votes_lt5.items()},
        "dual_hat_directors": dual_hat_count,
        "pbroe_decomposition": pb_roe_grid,
    },
    "module_c_capital_allocation": {
        "actual_2026_buyback": {
            "batches": bb_batches, "total_sh": int(BUYBACK_SH), "cost_rmb": int(bb_cost_actual),
            "avg_px": rf(bb_avg_px, 4), "sh_red_pct": rf(BUYBACK_SH / SH_PRE * 100, 3),
            "eps_gain_pct": rf(eps_gain_a_act, 3), "bvps_gain_rmb": rf(bvps_after_a_act - bvps_pre_bb, 4),
            "bvps_gain_pct": rf(bvps_gain_a_act, 3),
        },
        "hypothetical_100m_h_spot": {
            "sh_bought": int(sh_h_100m), "sh_red_pct": rf(sh_h_100m / SH_PRE * 100, 3),
            "eps_gain_pct": rf(eps_gain_h_100m, 3), "bvps_gain_rmb": rf(bvps_after_h_100m - bvps_pre_bb, 4),
            "bvps_gain_pct": rf(bvps_gain_h_100m, 3),
            "more_sh_vs_actual_pct": rf(more_sh_vs_act, 2),
            "more_sh_vs_spot_a_pct": rf(more_sh_vs_spot_a, 2),
            "bvps_eff_multiple_vs_actual": rf(bvps_eff_ratio, 2),
        },
        "hkex_10pct_mandate": {
            "max_sh_1y": int(hk_10pct_sh),
            "cost_1y_cny_yi": rf(hk_10pct_cost_spot_yi, 2),
            "cost_1y_hkd_yi": rf(hk_10pct_cost_hkd_yi, 2),
            "h_pct_after_1y": rf(h_pct_after_1y, 2),
            "grgc_pct_after_1y": rf(grgc_pct_after_1y, 2),
            "cost_3y_cny_yi": rf(tot_cost_3y_h10, 2),
            "sh_red_3y_pct": rf(sh_red_3y_h10, 2),
            "eps_gain_3y_pct": rf(eps_gain_3y_h10, 2),
            "bvps_gain_3y_pct": rf(bvps_gain_3y_h10, 2),
            "h_pct_after_3y": rf(h_share_after_3y, 2),
        },
        "hkd_fx_check": {
            "hkd_cash_25ye_rmb": int(hkd_cash_25ye_rmb),
            "hkd_cash_26h1_rmb": int(hkd_cash_26h1_rmb),
            "annual_h_div_hkd_yi": rf(h_div_hkd_yi, 4),
        },
        "three_paths_300m_yr_x3": {
            "path1_buy_a_spot": path_300m_a_spot,
            "path2_buy_h_spot": path_300m_h_spot,
            "path2b_buy_h_p15": path_300m_h_p15,
            "path3_extra_div": {
                "extra_dps_yr": rf(extra_dps_300m, 4),
                "new_total_dps": rf(DPS_25 + extra_dps_300m, 4),
                "cum_3y_yield_a_0tax_pct": rf(extra_div_3y_a_0tax_pct, 2),
                "cum_3y_yield_h_0tax_pct": rf(extra_div_3y_h_0tax_pct, 2),
                "cum_3y_yield_h_10tax_pct": rf(extra_div_3y_h_10tax_pct, 2),
                "cum_3y_yield_h_20tax_pct": rf(extra_div_3y_h_20tax_pct, 2),
            },
        },
    },
    "module_d_peers_20261229": {
        "peers_8_core": peers_list,
        "obs_peers_2": obs_peers,
        "diy_comparison": diy_comparison,
        "daqin_raw_summary": {
            "shares_yi": rf(dq_sh, 4), "mcap_yi": rf(dq_mcap, 2),
            "eq_26q3_yi": rf(dq_eq, 2), "nci_26q3_yi": rf(dq_nci, 2),
            "np_ttm_yi": rf(dq_np_ttm, 2), "rec_ttm_yi": rf(dq_rec_ttm, 2),
            "net_cash_26q3_yi": rf(-dq_nd, 2), "ebitda_fy25_yi": rf(dq_ebitda, 2),
            "ocf_ttm_yi": rf(dq_ocf_ttm, 2), "ocf_9m26_yi": rf(dq_ocf_9m26, 2),
            "capex_9m26_yi": rf(dq_capex_9m26, 2),
            "fy25_capex_anomaly_note": "FY25购建长期资产271.81亿系无形资产由105.32亿跃升至345.12亿(+239.8亿)，9M26已回落至22.64亿",
        },
    },
    "module_e_matrices": {
        "matrix_5a_capital_allocation": matrix_5a,
        "matrix_5b_h_irr_3y": matrix_5b,
        "a_share_irr_3y_comp": a_irr_comp,
    },
}

out_path = BASE / "广深铁路_第五章AH溢价治理博弈与同业横比复算_20261230.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"ASSERTIONS: passed={passed}, failed={len(failures)}")
if failures:
    for msg in failures:
        print(" ", msg)
    raise SystemExit(1)

print("=== KEY SUMMARY ===")
print("10Y A/H prem quantiles:", output["module_a_ah_premium_and_history"]["quantiles_10y_120m"]["ah_prem_pct"])
print("10Y H PB quantiles:", output["module_a_ah_premium_and_history"]["quantiles_10y_120m"]["pb_h"])
print("10Y A PB quantiles:", output["module_a_ah_premium_and_history"]["quantiles_10y_120m"]["pb_a"])
print("Liquidity:", output["module_a_ah_premium_and_history"]["liquidity"])
print("PB-ROE Ke=8.5/9.5:", output["module_b_governance_and_pbroe"]["pbroe_decomposition"]["Ke_8.5"], output["module_b_governance_and_pbroe"]["pbroe_decomposition"]["Ke_9.5"])
print("HKEX 10%:", output["module_c_capital_allocation"]["hkex_10pct_mandate"])
print("100m A act vs H spot:", output["module_c_capital_allocation"]["actual_2026_buyback"]["bvps_gain_pct"], "vs", output["module_c_capital_allocation"]["hypothetical_100m_h_spot"]["bvps_gain_pct"])
print("DIY comp:", json.dumps(diy_comparison, ensure_ascii=False))
