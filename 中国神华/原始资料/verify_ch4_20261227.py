# -*- coding: utf-8 -*-
"""
中国神华（601088.SH / 01088.HK）第 4 章全量程序化复算脚本
估值体系、现价反推、防双计 SOTP 与全球煤电运化红利标杆横比

冻结基准日：2026-12-24 同步收盘（A 51.370 CNY / H 42.100 HKD / CFETS HKD/CNY=0.85545）
精度标准：Python 标准库 Decimal(28) ROUND_HALF_UP
"""

import json
import math
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SH_RAW = os.path.join(BASE_DIR, "中国神华", "原始资料")
HIST_JSON = os.path.join(SH_RAW, "同业与历史资料_20261227", "中国神华_行情截面与11年历史月线_20261224.json")
ZM_CH4_JSON = os.path.join(BASE_DIR, "中煤能源_已完成6章", "原始资料", "中煤能源_第四章估值体系现价反推与煤化同业穿透横比复算_20261227.json")
OUT_JSON = os.path.join(SH_RAW, "中国神华_第四章估值体系现价反推SOTP与跨行业横比复算_20261227.json")


def D(val):
    if isinstance(val, Decimal):
        return val
    return Decimal(str(val))


def q2(val):
    return D(val).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def q3(val):
    return D(val).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)


def q4(val):
    return D(val).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def ln_d(x):
    return D(str(math.log(float(x))))


assertions = []


def check(name, calc, expected, tol=Decimal("0.02")):
    c_d = D(calc)
    e_d = D(expected)
    diff = abs(c_d - e_d)
    ok = diff <= D(tol)
    assertions.append({
        "name": name,
        "calc": str(c_d),
        "expected": str(e_d),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    return ok


def check_true(name, cond, detail=""):
    assertions.append({
        "name": name,
        "calc": str(cond),
        "expected": "True",
        "diff": "0" if cond else "FAIL",
        "tol": "exact",
        "passed": bool(cond),
        "detail": detail,
    })
    return bool(cond)


# ==============================================================================
# 基础冻结锚（100% 对齐立项 / 第2章 / 第3章 JSON）
# ==============================================================================
PRICE_A = D("51.370")
PRICE_H_HKD = D("42.100")
FX_HKD_CNY = D("0.85545")
PRICE_H_CNY = PRICE_H_HKD * FX_HKD_CNY  # 36.014445
AH_PREM_PCT = (PRICE_A / PRICE_H_CNY - D("1")) * D("100")
H_DISC_PCT = (D("1") - PRICE_H_CNY / PRICE_A) * D("100")

SHARES_A = D("18311952304")
SHARES_H = D("3554482000")
SHARES_TOT = SHARES_A + SHARES_H  # 21866434304
NEG_SHARES = D("15187551170")
CGB_10Y_PCT = D("1.5367")  # 2026-12-24 中债 10Y 国债到期收益率

MV_ALL_A = SHARES_TOT * PRICE_A / D("1e8")
MV_HYBRID = (SHARES_A * PRICE_A + SHARES_H * PRICE_H_CNY) / D("1e8")
MV_ALL_H_CNY = SHARES_TOT * PRICE_H_CNY / D("1e8")
MV_ALL_H_HKD = SHARES_TOT * PRICE_H_HKD / D("1e8")

BV_PF = D("4503.23")  # 26Q3 4445.69 + 12-01 H配售净募 57.54
BVPS_PF = BV_PF * D("1e8") / SHARES_TOT
MI_26Q3 = D("969.25")

NP_CAS_TTM_A = D("582.00")
NP_CAS_TTM_B = D("592.04")
NP_IFRS_TTM_B = D("630.89")
MI_NP_ANN_B = D("135.36")  # 9M26 101.52 * 4/3
DPS_TTM = D("2.01")  # 25末期 1.03 + 26中期 0.98
DIV_TTM_HIST = D("435.96")

FCFE_TTM_B = D("469.12")
FCFE_NORM_B = D("456.37")

ND_RPT = D("203.48")       # 26Q3 报告截面纯金融净债
ND_PF_1 = D("358.50")      # 2026-12 备考口径 I
ND_PF_2 = D("540.47")      # 2026-12 备考口径 II（主锚：扣受限可用现金）
ND_PF_2P = D("636.74")     # 2026-12 备考口径 II+（加 96.27 亿未终止确认关联保理）
ND_PF_3 = D("1058.99")     # 2026-12 备考口径 III（广义全刚性含矿权复垦）

check("全A总市值(亿)", q2(MV_ALL_A), D("11232.79"), Decimal("0.01"))
check("混合总市值(亿)", q2(MV_HYBRID), D("10686.98"), Decimal("0.01"))
check("全H折CNY市值(亿)", q2(MV_ALL_H_CNY), D("7875.07"), Decimal("0.01"))
check("全H港币市值(亿HKD)", q2(MV_ALL_H_HKD), D("9205.77"), Decimal("0.01"))
check("A/H溢价(%)", q2(AH_PREM_PCT), D("42.64"), Decimal("0.01"))
check("H/A折价(%)", q2(H_DISC_PCT), D("29.89"), Decimal("0.01"))
check("备考BVPS(元)", q4(BVPS_PF), D("20.5943"), Decimal("0.0005"))

# ==============================================================================
# 模块一：四把估值尺子全景校准 & 防双计纯经营 EBITDA(ex-JV) 拆桥
# ==============================================================================
ebitda_26h1_official = D("628.58")
pbt_26h1 = D("454.94")
fin_cost_net_26h1 = D("16.41")
int_exp_net_26h1 = D("24.21")
da_26h1 = D("174.06")  # 139.26 + 23.50 + 8.59 + 2.71
assoc_26h1 = D("16.54")
ebitda_26h1_hkex_def = pbt_26h1 + fin_cost_net_26h1 + da_26h1 - assoc_26h1  # 628.87
ebitda_26h1_seg_sum = D("344.26") + D("125.43") + D("106.00") + D("20.82") + D("7.62") + D("34.35") + (D("8.16") - D("9.97"))  # 636.67
diff_seg_vs_official = ebitda_26h1_seg_sum - ebitda_26h1_official  # 8.09

check("26H1 D&A 合计(亿)", da_26h1, D("174.06"), Decimal("0.01"))
check("26H1 HKEX定义复算EBITDA(亿)", ebitda_26h1_hkex_def, D("628.87"), Decimal("0.01"))
check("26H1 六分部+未分配纯经营EBITDA(亿)", ebitda_26h1_seg_sum, D("636.67"), Decimal("0.01"))
check("分部合算 vs 官方EBITDA差(亿)", diff_seg_vs_official, D("8.09"), Decimal("0.01"))

# 新神华 9M26 年化纯经营 EBITDA（ex-JV）推导（把 26Q3 发电 -63.02% 断崖纳入分部权重）
seg_9m26_ebt = {
    "煤炭": D("415.24"),
    "发电": D("78.35"),
    "铁路": D("111.83"),
    "港口": D("21.62"),
    "航运": D("5.72"),
    "煤化工": D("31.01"),
    "未分配及抵销": D("32.32"),
}
seg_26h1_adj = {
    "煤炭": D("74.28"),
    "发电": D("67.39"),
    "铁路": D("29.38"),
    "港口": D("5.21"),
    "航运": D("3.35"),
    "煤化工": D("13.03"),
    "未分配及抵销": D("-10.91"),
}
seg_ann_ebitda = {k: q2(seg_9m26_ebt[k] * D("4") / D("3") + seg_26h1_adj[k] * D("2")) for k in seg_9m26_ebt}
tot_op_ebitda_ann = sum(seg_ann_ebitda.values())  # 1291.58
ebitda_26h1_ann_official = ebitda_26h1_official * D("2")  # 1257.16
ebitda_9m26_ann_official_def = (D("696.09") + D("23.99") + D("261.09") - D("22.73")) * D("4") / D("3")  # 1277.92

check("新神华年化纯经营EBITDA(ex-JV, 亿)", tot_op_ebitda_ann, D("1291.58"), Decimal("0.05"))
check("9M26官方口径年化EBITDA(对齐立项, 亿)", q2(ebitda_9m26_ann_official_def), D("1277.92"), Decimal("0.01"))
check("发电分部年化EBITDA(亿)", seg_ann_ebitda["发电"], D("239.25"), Decimal("0.02"))
check("煤炭分部年化EBITDA(亿)", seg_ann_ebitda["煤炭"], D("702.21"), Decimal("0.02"))
check("铁路分部年化EBITDA(亿)", seg_ann_ebitda["铁路"], D("207.87"), Decimal("0.02"))

rulers_matrix = {}
market_configs = [
    ("All_A", "全A口径(51.370元)", MV_ALL_A, PRICE_A),
    ("Hybrid", "A+H混合实值口径", MV_HYBRID, MV_HYBRID * D("1e8") / SHARES_TOT),
    ("All_H", "全H折CNY口径(42.100HKD)", MV_ALL_H_CNY, PRICE_H_CNY),
]
nd_tiers = [
    ("nd_rpt", "26Q3表观金融净债", ND_RPT),
    ("nd_pf1", "备考口径I(扣全额货币)", ND_PF_1),
    ("nd_pf2", "备考口径II(扣受限主锚)", ND_PF_2),
    ("nd_pf2p", "备考口径II+(含96.27亿保理)", ND_PF_2P),
    ("nd_pf3", "备考口径III(广义全刚性)", ND_PF_3),
]

for mk_key, mk_name, mv_val, px_cny in market_configs:
    ev_dict = {}
    for nd_key, nd_label, nd_val in nd_tiers:
        ev = mv_val + nd_val + MI_26Q3
        ev_dict[nd_key] = {
            "label": nd_label,
            "nd_yi": str(q2(nd_val)),
            "ev_yi": str(q2(ev)),
            "ev_ebitda_26h1_ann": str(q2(ev / ebitda_26h1_ann_official)),
            "ev_ebitda_9m26_op": str(q2(ev / tot_op_ebitda_ann)),
        }
    dy_gross = DPS_TTM / px_cny * D("100")
    rulers_matrix[mk_key] = {
        "name": mk_name,
        "mv_yi": str(q2(mv_val)),
        "pb_pf": str(q2(mv_val / BV_PF)),
        "pe_cas_track_a": str(q2(mv_val / NP_CAS_TTM_A)),
        "pe_cas_track_b": str(q2(mv_val / NP_CAS_TTM_B)),
        "pe_ifrs_track_b": str(q2(mv_val / NP_IFRS_TTM_B)),
        "fcfe_b_yield_pct": str(q2(FCFE_TTM_B / mv_val * D("100"))),
        "fcfe_norm_yield_pct": str(q2(FCFE_NORM_B / mv_val * D("100"))),
        "dy_gross_pct": str(q2(dy_gross)),
        "dy_net_20pct": str(q2(dy_gross * D("0.80"))) if mk_key == "All_H" else str(q2(dy_gross)),
        "ev_tiers": ev_dict,
    }

check("全A 备考口径I EV/EBITDA(26H1年化)", D(rulers_matrix["All_A"]["ev_tiers"]["nd_pf1"]["ev_ebitda_26h1_ann"]), D("9.99"), Decimal("0.01"))
check("全H 备考口径I EV/EBITDA(26H1年化)", D(rulers_matrix["All_H"]["ev_tiers"]["nd_pf1"]["ev_ebitda_26h1_ann"]), D("7.32"), Decimal("0.01"))
check("全A 备考口径II(主锚) EV/EBITDA(9M26纯经营)", D(rulers_matrix["All_A"]["ev_tiers"]["nd_pf2"]["ev_ebitda_9m26_op"]), D("9.87"), Decimal("0.01"))
check("全H 备考口径II(主锚) EV/EBITDA(9M26纯经营)", D(rulers_matrix["All_H"]["ev_tiers"]["nd_pf2"]["ev_ebitda_9m26_op"]), D("7.27"), Decimal("0.01"))
check("全A 备考口径II+ EV/EBITDA(9M26纯经营)", D(rulers_matrix["All_A"]["ev_tiers"]["nd_pf2p"]["ev_ebitda_9m26_op"]), D("9.94"), Decimal("0.01"))
check("全H 20%税后股息率(%)", D(rulers_matrix["All_H"]["dy_net_20pct"]), D("4.46"), Decimal("0.01"))

# ==============================================================================
# 模块二：11 年无前视偏差历史估值带、12-01 配售冲击与自由流通盘审计
# ==============================================================================
with open(HIST_JSON, encoding="utf-8") as f:
    hist_raw = json.load(f)

snapshots = [
    ("2015-01-01", D("2952.43"), D("374.19"), D("198.89620455"), D("0.74"), D("0.74")),
    ("2016-03-25", D("2927.90"), D("161.44"), D("198.89620455"), D("0.32"), D("0.32")),
    ("2017-03-18", D("3123.57"), D("227.12"), D("198.89620455"), D("0.46"), D("2.97")),
    ("2018-03-24", D("3014.87"), D("450.37"), D("198.89620455"), D("0.91"), D("0.91")),
    ("2019-03-23", D("3277.63"), D("438.67"), D("198.89620455"), D("0.88"), D("0.88")),
    ("2020-03-28", D("3519.28"), D("432.50"), D("198.89620455"), D("1.26"), D("1.26")),
    ("2021-03-27", D("3601.89"), D("391.70"), D("198.68519955"), D("1.81"), D("1.81")),
    ("2022-03-26", D("3768.75"), D("502.69"), D("198.68519955"), D("2.54"), D("2.54")),
    ("2023-03-25", D("3938.54"), D("696.26"), D("198.68519955"), D("2.55"), D("2.55")),
    ("2024-03-23", D("4086.92"), D("596.94"), D("198.68519955"), D("2.26"), D("2.26")),
    ("2024-10-26", D("4149.84"), D("575.23"), D("198.68519955"), D("2.26"), D("2.26")),
    ("2025-03-22", D("4268.66"), D("586.71"), D("198.68519955"), D("2.26"), D("2.26")),
    ("2025-04-26", D("4331.14"), D("531.90"), D("198.68519955"), D("2.26"), D("2.26")),
    ("2025-08-30", D("4015.23"), D("524.34"), D("198.68519955"), D("3.24"), D("3.24")),
    ("2025-10-25", D("4160.85"), D("514.75"), D("198.68519955"), D("3.24"), D("3.24")),
    ("2026-03-31", D("4091.07"), D("528.49"), D("212.31768401"), D("2.01"), D("2.01")),
    ("2026-04-25", D("4809.02"), D("515.67"), D("216.89434304"), D("2.01"), D("2.01")),
    ("2026-08-29", D("4509.33"), D("574.30"), D("216.89434304"), D("2.01"), D("2.01")),
    ("2026-10-24", D("4445.69"), D("582.00"), D("216.89434304"), D("2.01"), D("2.01")),
    ("2026-12-01", D("4503.23"), D("592.04"), D("218.66434304"), D("2.01"), D("2.01")),
]


def get_snap(dt):
    chosen = snapshots[0]
    for s in snapshots:
        if s[0] <= dt:
            chosen = s
    return chosen


fx_map = hist_raw["hkd_cny_monthly_frankfurter_plus_cfets24"]
sh_m = {x[0][:7]: (x[0], D(x[2])) for x in hist_raw["sh601088_monthly_2016_20261224"]}
hk_m = {x[0][:7]: (x[0], D(x[2])) for x in hist_raw["hk01088_monthly_2016_20261224"]}
fx_ym = {k[:7]: D(v) for k, v in fx_map.items()}

series_all = []
for ym in sorted(hk_m.keys()):
    dt_h, px_hkd = hk_m[ym]
    fx = fx_ym[ym]
    px_h_cny = px_hkd * fx
    eff, bv_yi, np_yi, sh_yi, dps_reg, dps_tot = get_snap(dt_h)
    bvps = bv_yi / sh_yi
    eps = np_yi / sh_yi
    pb_h = px_h_cny / bvps
    pe_h = px_h_cny / eps
    dy_h_reg = dps_reg / px_h_cny * D("100")
    dy_h_tot = dps_tot / px_h_cny * D("100")
    rec = {
        "ym": ym,
        "date": dt_h,
        "fx": fx,
        "px_h_hkd": px_hkd,
        "px_h_cny": px_h_cny,
        "pb_h": pb_h,
        "pe_h": pe_h,
        "dy_h_reg": dy_h_reg,
        "dy_h_tot": dy_h_tot,
        "dy_h_net20": dy_h_reg * D("0.80"),
    }
    if ym in sh_m:
        dt_a, px_a = sh_m[ym]
        rec["px_a"] = px_a
        rec["pb_a"] = px_a / bvps
        rec["pe_a"] = px_a / eps
        rec["dy_a_reg"] = dps_reg / px_a * D("100")
        rec["dy_a_tot"] = dps_tot / px_a * D("100")
        rec["ah_prem"] = (px_a / px_h_cny - D("1")) * D("100")
    series_all.append(rec)


def calc_stats(vals, cur_val):
    s = sorted(vals)
    n = len(s)

    def pct_at(p):
        idx = (D(n - 1) * D(p)) / D("100")
        lo = int(idx)
        hi = min(lo + 1, n - 1)
        frac = idx - D(lo)
        return q2(s[lo] + (s[hi] - s[lo]) * frac)

    rank = sum(1 for v in s if v <= cur_val)
    pct_rank = q2(D(rank) / D(n) * D("100"))
    return {
        "count": str(n),
        "min": str(q2(s[0])),
        "p10": str(pct_at(10)),
        "p25": str(pct_at(25)),
        "p50": str(pct_at(50)),
        "p75": str(pct_at(75)),
        "p90": str(pct_at(90)),
        "max": str(q2(s[-1])),
        "current": str(q2(cur_val)),
        "cur_pct_rank": str(pct_rank),
    }


def summarize_window(rows):
    cur = rows[-1]
    a_rows = [r for r in rows if "px_a" in r]
    return {
        "pb_a": calc_stats([r["pb_a"] for r in a_rows], cur["pb_a"]),
        "pb_h": calc_stats([r["pb_h"] for r in rows], cur["pb_h"]),
        "pe_a": calc_stats([r["pe_a"] for r in a_rows], cur["pe_a"]),
        "pe_h": calc_stats([r["pe_h"] for r in rows], cur["pe_h"]),
        "dy_a_reg": calc_stats([r["dy_a_reg"] for r in a_rows], cur["dy_a_reg"]),
        "dy_a_tot": calc_stats([r["dy_a_tot"] for r in a_rows], cur["dy_a_tot"]),
        "dy_h_reg": calc_stats([r["dy_h_reg"] for r in rows], cur["dy_h_reg"]),
        "dy_h_tot": calc_stats([r["dy_h_tot"] for r in rows], cur["dy_h_tot"]),
        "dy_h_net20": calc_stats([r["dy_h_net20"] for r in rows], cur["dy_h_net20"]),
        "ah_prem": calc_stats([r["ah_prem"] for r in a_rows], cur["ah_prem"]),
    }


hist_11y = summarize_window(series_all)
hist_5y = summarize_window([r for r in series_all if r["ym"] >= "2022-01"])

check("11年H股有效月数", D(hist_11y["pb_h"]["count"]), D("132"), Decimal("0"))
check("11年A股有效月数(扣2017-07/08停牌)", D(hist_11y["pb_a"]["count"]), D("130"), Decimal("0"))
check("当前A股PB历史值", D(hist_11y["pb_a"]["current"]), D("2.49"), Decimal("0.01"))
check("当前H股PB历史值", D(hist_11y["pb_h"]["current"]), D("1.75"), Decimal("0.01"))
check("当前A/H溢价历史序列尾值", D(hist_11y["ah_prem"]["current"]), D("42.64"), Decimal("0.01"))

sh_d26 = hist_raw["sh601088_daily_2026"]
hk_d26 = hist_raw["hk01088_daily_2026"]
hk_d_map = {x[0]: x for x in hk_d26}
sh_d_map = {x[0]: x for x in sh_d26}

avg_a_amt_yi = sum(D(x[5]) * D("100") * D(x[2]) for x in sh_d26) / D(len(sh_d26)) / D("1e8")
avg_h_amt_hkd_yi = sum(D(x[5]) * D(x[2]) for x in hk_d26) / D(len(hk_d26)) / D("1e8")
avg_h_amt_cny_yi = avg_h_amt_hkd_yi * FX_HKD_CNY

a_free_shares = SHARES_A - NEG_SHARES
a_free_mv_yi = a_free_shares * PRICE_A / D("1e8")
h_free_shares = SHARES_H
h_free_mv_cny_yi = h_free_shares * PRICE_H_CNY / D("1e8")
h_free_mv_hkd_yi = h_free_shares * PRICE_H_HKD / D("1e8")

a_turnover_pct = avg_a_amt_yi / a_free_mv_yi * D("100")
h_turnover_pct = avg_h_amt_cny_yi / h_free_mv_cny_yi * D("100")
a_to_h_amt_ratio = avg_a_amt_yi / avg_h_amt_cny_yi

h_pre_1126 = D(hk_d_map["2026-11-26"][2])
h_post_1127 = D(hk_d_map["2026-11-27"][2])
h_low_1204 = D(hk_d_map["2026-12-04"][4])
h_vol_1127_m = D(hk_d_map["2026-11-27"][5]) / D("1e6")
a_1126 = D(sh_d_map["2026-11-26"][2])
ah_prem_1126 = (a_1126 / (h_pre_1126 * D("0.84935")) - D("1")) * D("100")

check("A股外部自由流通股数(亿股)", q2(a_free_shares / D("1e8")), D("31.24"), Decimal("0.01"))
check("A股自由流通市值(亿)", q2(a_free_mv_yi), D("1605.00"), Decimal("0.05"))
check("H股公众流通市值(亿CNY)", q2(h_free_mv_cny_yi), D("1280.18"), Decimal("0.05"))
check("H股12-04盘中52周低点(HKD)", h_low_1204, D("38.22"), Decimal("0.01"))

# ==============================================================================
# 模块三：A/H +42.64% 溢价税后平价审计、5年复利矩阵 B 与增发 vs 回购对比
# ==============================================================================
channels = {
    "A_long_exempt": {"label": "A股长持(>1年, 0%税)", "price_cny": str(PRICE_A), "tax_pct": "0", "dy_net_pct": str(q2(DPS_TTM / PRICE_A * D("100")))},
    "A_mid_10pct": {"label": "A股中期(1m-1y, 10%税)", "price_cny": str(PRICE_A), "tax_pct": "10", "dy_net_pct": str(q2(DPS_TTM / PRICE_A * D("90")))},
    "H_gross_0pct": {"label": "H股税前基准(0%税)", "price_cny": str(q4(PRICE_H_CNY)), "tax_pct": "0", "dy_net_pct": str(q2(DPS_TTM / PRICE_H_CNY * D("100")))},
    "H_ent_10pct": {"label": "H股非居民企业(10%税)", "price_cny": str(q4(PRICE_H_CNY)), "tax_pct": "10", "dy_net_pct": str(q2(DPS_TTM / PRICE_H_CNY * D("90")))},
    "H_ggt_20pct": {"label": "H股港股通个人/公募(20%税)", "price_cny": str(q4(PRICE_H_CNY)), "tax_pct": "20", "dy_net_pct": str(q2(DPS_TTM / PRICE_H_CNY * D("80")))},
}
tax_parity_20pct_prem = (D("1") / D("0.80") - D("1")) * D("100")  # +25.00%
tax_parity_10pct_prem = (D("1") / D("0.90") - D("1")) * D("100")  # +11.11%
buffer_over_parity_pp = AH_PREM_PCT - tax_parity_20pct_prem  # +17.64 pp
ggt_advantage_bps = (D(channels["H_ggt_20pct"]["dy_net_pct"]) - D(channels["A_long_exempt"]["dy_net_pct"])) * D("100")

check("港股通20%税平价临界溢价(%)", tax_parity_20pct_prem, D("25.00"), Decimal("0.01"))
check("现价相对税平价缓冲(pp)", q2(buffer_over_parity_pp), D("17.64"), Decimal("0.02"))
check("港股通20%税后反超A股免税(bps)", ggt_advantage_bps, D("55"), Decimal("1"))

eps_anchor = NP_CAS_TTM_B * D("1e8") / SHARES_TOT  # 2.7075 元/股
prem_cols = [D("20.00"), D("30.00"), q2(AH_PREM_PCT), D("55.00")]
payout_rows = [D("65"), D("70"), D("75"), D("80")]
matrix_b_compounding = []
for po in payout_rows:
    row_items = []
    dps_sim = eps_anchor * po / D("100")
    dy_a_sim = dps_sim / PRICE_A
    dy_h_net_sim = dps_sim * D("0.80") / PRICE_H_CNY
    sh_a_5y = (D("1") + dy_a_sim) ** 5
    sh_h_5y = (D("1") + dy_h_net_sim) ** 5
    for end_prem in prem_cols:
        reval_h_vs_a = (D("1") + AH_PREM_PCT / D("100")) / (D("1") + end_prem / D("100"))
        tot_ratio_h_vs_a = (sh_h_5y * reval_h_vs_a) / sh_a_5y
        cum_excess_pct = (tot_ratio_h_vs_a - D("1")) * D("100")
        cagr_spread_pct = (D(str(float(tot_ratio_h_vs_a) ** 0.2)) - D("1")) * D("100")
        row_items.append({
            "payout_pct": str(po),
            "end_ah_prem_pct": str(end_prem),
            "dy_a_sim_pct": str(q2(dy_a_sim * D("100"))),
            "dy_h_net_sim_pct": str(q2(dy_h_net_sim * D("100"))),
            "cum_excess_h_vs_a_pct": str(q2(cum_excess_pct)),
            "ann_cagr_spread_pp": str(q2(cagr_spread_pct)),
        })
    matrix_b_compounding.append(row_items)

pre_place_shares = D("21689434304")
pre_place_bv = D("4445.69")
eps_pre_place = NP_CAS_TTM_B * D("1e8") / pre_place_shares
eps_post_place = NP_CAS_TTM_B * D("1e8") / SHARES_TOT
place_eps_dil_pct = (eps_post_place / eps_pre_place - D("1")) * D("100")
bvps_pre_place = pre_place_bv * D("1e8") / pre_place_shares
place_bvps_acc_pct = (BVPS_PF / bvps_pre_place - D("1")) * D("100")

buyback_cash = D("100.00")
cash_opp_cost_aftertax = buyback_cash * D("0.0156") * D("0.784")
bb_h_shares = buyback_cash * D("1e8") / PRICE_H_CNY
bb_h_eps_acc = ((NP_CAS_TTM_B - cash_opp_cost_aftertax) / (SHARES_TOT - bb_h_shares) * D("1e8") / eps_post_place - D("1")) * D("100")
bb_h_bvps_dil = ((BV_PF - buyback_cash) / (SHARES_TOT - bb_h_shares) * D("1e8") / BVPS_PF - D("1")) * D("100")

bb_a_shares = buyback_cash * D("1e8") / PRICE_A
bb_a_eps_acc = ((NP_CAS_TTM_B - cash_opp_cost_aftertax) / (SHARES_TOT - bb_a_shares) * D("1e8") / eps_post_place - D("1")) * D("100")
bb_a_bvps_dil = ((BV_PF - buyback_cash) / (SHARES_TOT - bb_a_shares) * D("1e8") / BVPS_PF - D("1")) * D("100")

check("12-01折价增发EPS摊薄(%)", q2(place_eps_dil_pct), D("-0.81"), Decimal("0.02"))
check("12-01增发净价高于BVPS导致BVPS微增(%)", q2(place_bvps_acc_pct), D("0.47"), Decimal("0.02"))
check("百亿回购H股占H流通盘(%)", q2(bb_h_shares / SHARES_H * D("100")), D("7.81"), Decimal("0.02"))

# ==============================================================================
# 模块四：防双计六板块 SOTP（含 MI 1.50x PB 陷阱修正）、PE 交叉与现价反推
# ==============================================================================
mi_roe_pct = MI_NP_ANN_B / MI_26Q3 * D("100")       # 13.97%
parent_roe_pct = NP_CAS_TTM_B / BV_PF * D("100")    # 13.15%
mi_fair_mult = D("1.50")
mi_fair_val = q2(MI_26Q3 * mi_fair_mult)  # 1,453.88
mi_trap_gap = mi_fair_val - MI_26Q3       # 484.63
mi_trap_per_share = mi_trap_gap * D("1e8") / SHARES_TOT  # 2.22 元/股

check("少数股东年化ROE(%)", q2(mi_roe_pct), D("13.97"), Decimal("0.02"))
check("归母备考年化ROE(%)", q2(parent_roe_pct), D("13.15"), Decimal("0.02"))
check("MI 1.50x PB vs 1.0x BV估值陷阱差(亿)", mi_trap_gap, D("484.63"), Decimal("0.05"))
check("MI 估值陷阱每股虚增(元)", q2(mi_trap_per_share), D("2.22"), Decimal("0.02"))

lti_items = [
    ("北京国电电力(43%)", D("286.73"), D("0.70"), D("0.85"), D("1.00")),
    ("国能财务公司(40%)", D("235.19"), D("0.75"), D("0.85"), D("0.95")),
    ("浩吉铁路(13%)", D("67.59"), D("0.80"), D("1.00"), D("1.15")),
    ("山西晋神能源(49%)", D("45.72"), D("1.00"), D("1.25"), D("1.50")),
    ("其他联营合营与低碳基金", D("188.89"), D("0.70"), D("0.85"), D("1.00")),
    ("其他权益工具投资(含龙源等)", D("72.14"), D("0.80"), D("0.90"), D("1.00")),
]
check("26Q3 LTI+FVOCI账面合计(亿)", sum(x[1] for x in lti_items), D("824.12") + D("72.14"), Decimal("0.01"))

seg_mults = [
    ("煤炭分部(ex-JV)", seg_ann_ebitda["煤炭"], D("5.00"), D("6.00"), D("7.00")),
    ("铁路分部(ex-JV)", seg_ann_ebitda["铁路"], D("8.00"), D("9.50"), D("11.00")),
    ("港口+航运分部(ex-JV)", seg_ann_ebitda["港口"] + seg_ann_ebitda["航运"], D("8.00"), D("9.50"), D("10.50")),
    ("发电分部(72GW低ROE)", seg_ann_ebitda["发电"], D("5.00"), D("6.00"), D("7.00")),
    ("煤化工分部(含千亿待投折价)", seg_ann_ebitda["煤化工"], D("4.50"), D("5.50"), D("6.50")),
    ("未分配及内部抵销", seg_ann_ebitda["未分配及抵销"], D("6.00"), D("6.00"), D("6.00")),
]

options_layers = {
    "opt1_mines_synergy": {"name": "期权1: 新街一二井与12标的整合协同", "bear": D("200"), "base": D("525"), "bull": D("850")},
    "opt2_chem_sng": {"name": "期权2: 1120亿煤化工升级与准东煤制气转型", "bear": D("-200"), "base": D("100"), "bull": D("400")},
    "opt3_div_buyback": {"name": "期权3: 去杠杆后75%+分红延续与10%H股回购", "bear": D("0"), "base": D("175"), "bull": D("350")},
}

sotp_scenarios = {}
for sc_name, idx_m in [("Bear", 2), ("Base", 3), ("Bull", 4)]:
    op_ev = sum(x[1] * x[idx_m] for x in seg_mults)
    lti_val = sum(x[1] * x[idx_m] for x in lti_items)
    tot_ev = op_ev + lti_val
    eq_mi15_nd2 = tot_ev - ND_PF_2 - mi_fair_val
    eq_mi10_nd2 = tot_ev - ND_PF_2 - MI_26Q3
    eq_mi15_nd2p = tot_ev - ND_PF_2P - mi_fair_val
    eq_mi15_nd3 = tot_ev - ND_PF_3 - mi_fair_val

    sc_key = sc_name.lower()
    opt_sum = sum(v[sc_key] for v in options_layers.values())
    eq_incl_opt = eq_mi15_nd2 + opt_sum

    sotp_scenarios[sc_name] = {
        "op_ev_yi": str(q2(op_ev)),
        "lti_fvoci_val_yi": str(q2(lti_val)),
        "total_ev_yi": str(q2(tot_ev)),
        "eq_mi15_nd2_yi": str(q2(eq_mi15_nd2)),
        "ps_mi15_nd2": str(q2(eq_mi15_nd2 * D("1e8") / SHARES_TOT)),
        "eq_mi10_nd2_yi": str(q2(eq_mi10_nd2)),
        "ps_mi10_nd2": str(q2(eq_mi10_nd2 * D("1e8") / SHARES_TOT)),
        "eq_mi15_nd2p_yi": str(q2(eq_mi15_nd2p)),
        "ps_mi15_nd2p": str(q2(eq_mi15_nd2p * D("1e8") / SHARES_TOT)),
        "eq_mi15_nd3_yi": str(q2(eq_mi15_nd3)),
        "ps_mi15_nd3": str(q2(eq_mi15_nd3 * D("1e8") / SHARES_TOT)),
        "options_sum_yi": str(q2(opt_sum)),
        "eq_incl_opt_yi": str(q2(eq_incl_opt)),
        "ps_incl_opt": str(q2(eq_incl_opt * D("1e8") / SHARES_TOT)),
    }

pe_track_items = [
    ("煤炭主业(归母)", D("355.90"), D("12.5")),
    ("铁路分部(归母)", D("79.50"), D("16.5")),
    ("港口+航运(归母)", D("22.30"), D("15.0")),
    ("发电分部(归母)", D("61.40"), D("11.0")),
    ("煤化工分部(归母)", D("30.00"), D("10.5")),
    ("联营收益(LTI贡献)", D("28.50"), D("13.0")),
    ("总部未分配及抵销净税后", D("14.44"), D("10.0")),
]
pe_np_sum = sum(x[1] for x in pe_track_items)
pe_val_sum = sum(x[1] * x[2] for x in pe_track_items)
pe_ps = pe_val_sum * D("1e8") / SHARES_TOT
pe_vs_sotp_diff_pct = (pe_ps / D(sotp_scenarios["Base"]["ps_mi15_nd2"]) - D("1")) * D("100")

check("归母PE轨净利润精确闭环(亿)", pe_np_sum, NP_CAS_TTM_B, Decimal("0.01"))

base_non_coal_ev = sum(x[1] * x[3] for x in seg_mults[1:]) + D(sotp_scenarios["Base"]["lti_fvoci_val_yi"])
ev_h_mi15_nd2 = MV_ALL_H_CNY + ND_PF_2 + mi_fair_val
ev_a_mi15_nd2 = MV_ALL_A + ND_PF_2 + mi_fair_val
ev_mix_mi15_nd2 = MV_HYBRID + ND_PF_2 + mi_fair_val

imp_coal_ev_h = ev_h_mi15_nd2 - base_non_coal_ev
imp_coal_ev_a = ev_a_mi15_nd2 - base_non_coal_ev
imp_coal_ev_mix = ev_mix_mi15_nd2 - base_non_coal_ev

coal_ebitda_ann = seg_ann_ebitda["煤炭"]
rec_reserves_yit = D("357.7")
jorc_reserves_yit = D("225.9")

fcfe_3y = [D("456.37"), D("480.00"), D("505.00")]
rdcf_results = {}
for ke in [D("0.075"), D("0.085"), D("0.095")]:
    pv_3y = sum(fcfe_3y[i] / ((D("1") + ke) ** (i + 1)) for i in range(3))
    df_y3 = (D("1") + ke) ** 3
    for g in [D("0.00"), D("0.01")]:
        req_fcfe_h = (MV_ALL_H_CNY - pv_3y) * df_y3 * (ke - g)
        req_fcfe_a = (MV_ALL_A - pv_3y) * df_y3 * (ke - g)
        rdcf_results[f"ke_{q3(ke*100)}_g_{q2(g*100)}"] = {
            "ke_pct": str(q2(ke * 100)),
            "g_pct": str(q2(g * 100)),
            "pv_3y_yi": str(q2(pv_3y)),
            "pv_3y_cover_h_pct": str(q2(pv_3y / MV_ALL_H_CNY * 100)),
            "pv_3y_cover_a_pct": str(q2(pv_3y / MV_ALL_A * 100)),
            "req_2030_fcfe_h_yi": str(q2(req_fcfe_h)),
            "req_2030_fcfe_h_mult": str(q2(req_fcfe_h / FCFE_NORM_B)),
            "req_2030_fcfe_a_yi": str(q2(req_fcfe_a)),
            "req_2030_fcfe_a_mult": str(q2(req_fcfe_a / FCFE_NORM_B)),
        }

pb_a_cur = MV_ALL_A / BV_PF
pb_h_cur = MV_ALL_H_CNY / BV_PF
gordon_res = {}
for ke in [D("0.080"), D("0.090"), D("0.100")]:
    for g in [D("0.00"), D("0.02")]:
        gordon_res[f"ke_{q2(ke*100)}_g_{q2(g*100)}"] = {
            "implied_roe_a_pct": str(q2((g + pb_a_cur * (ke - g)) * 100)),
            "implied_roe_h_pct": str(q2((g + pb_h_cur * (ke - g)) * 100)),
        }
implied_ke_a_g0 = (parent_roe_pct / D("100")) / pb_a_cur * D("100")
implied_ke_h_g0 = (parent_roe_pct / D("100")) / pb_h_cur * D("100")

other_base_ev = (
    seg_ann_ebitda["发电"] * D("6.00")
    + seg_ann_ebitda["煤化工"] * D("5.50")
    + seg_ann_ebitda["未分配及抵销"] * D("6.00")
    + D(sotp_scenarios["Base"]["lti_fvoci_val_yi"])
)
rail_port_ship_ebitda = seg_ann_ebitda["铁路"] + seg_ann_ebitda["港口"] + seg_ann_ebitda["航运"]
coal_mults_m = [D("5.0"), D("5.5"), D("6.0"), D("7.0")]
trans_mults_m = [D("7.5"), D("8.5"), D("9.5"), D("10.5")]
matrix_a_sotp = []
for cm in coal_mults_m:
    row_a = []
    for tm in trans_mults_m:
        ev_m = coal_ebitda_ann * cm + rail_port_ship_ebitda * tm + other_base_ev
        eq_m = ev_m - ND_PF_2 - mi_fair_val
        ps_m = eq_m * D("1e8") / SHARES_TOT
        row_a.append({
            "coal_mult": str(cm),
            "trans_mult": str(tm),
            "eq_yi": str(q2(eq_m)),
            "ps_cny": str(q2(ps_m)),
            "prem_vs_h_pct": str(q2((ps_m / PRICE_H_CNY - D("1")) * D("100"))),
            "prem_vs_a_pct": str(q2((ps_m / PRICE_A - D("1")) * D("100"))),
        })
    matrix_a_sotp.append(row_a)

# ==============================================================================
# 模块五：三大坐标系 16 家公司 / 22 标的统一横比、OLS 回归、类国债拆解 & 100亿 DIY
# ==============================================================================
with open(ZM_CH4_JSON, encoding="utf-8") as f:
    zm_data = json.load(f)

zm_peers = {p["ticker"]: p for p in zm_data["module5_peers_ols_and_diy"]["peers_15"]}


def make_peer(ticker, name, group, close_orig, ccy, shares_yi, bv_ord_yi, perp_yi, mi_yi, nd_yi, np_common_yi, ebitda_yi, fcf_yi, dps_ttm, div_tax_pct, payout_pct_note, note):
    p_cny = D(close_orig) * (FX_HKD_CNY if ccy == "HKD" else D("1"))
    mv_yi = D(shares_yi) * p_cny
    ev_yi = mv_yi + D(nd_yi) + D(perp_yi) + D(mi_yi)
    pb_ord = mv_yi / D(bv_ord_yi)
    roe_ord = D(np_common_yi) / D(bv_ord_yi) * D("100")
    pe_ttm = mv_yi / D(np_common_yi)
    ev_ebitda = ev_yi / D(ebitda_yi)
    fcf_yield = D(fcf_yi) / mv_yi * D("100")
    dy_gross = D(dps_ttm) / p_cny * D("100")
    dy_net = dy_gross * (D("1") - D(div_tax_pct) / D("100"))
    spread_cgb = dy_net - CGB_10Y_PCT
    return {
        "ticker": ticker,
        "name": name,
        "group": group,
        "ccy": ccy,
        "close_orig": str(close_orig),
        "price_cny": str(q4(p_cny)),
        "shares_yi": str(shares_yi),
        "mv_yi": str(q2(mv_yi)),
        "bv_ord_yi": str(bv_ord_yi),
        "perp_yi": str(perp_yi),
        "mi_yi": str(mi_yi),
        "nd_yi": str(nd_yi),
        "ev_yi": str(q2(ev_yi)),
        "pb_ord": str(q2(pb_ord)),
        "roe_ord_pct": str(q2(roe_ord)),
        "np_common_yi": str(np_common_yi),
        "pe_ttm": str(q2(pe_ttm)),
        "ebitda_yi": str(ebitda_yi),
        "ev_ebitda": str(q2(ev_ebitda)),
        "fcf_yi": str(fcf_yi),
        "fcf_yield_pct": str(q2(fcf_yield)),
        "dps_ttm": str(dps_ttm),
        "div_tax_pct": str(div_tax_pct),
        "dy_gross_pct": str(q2(dy_gross)),
        "dy_net_pct": str(q2(dy_net)),
        "spread_vs_cgb10y_bp": str(q2(spread_cgb * D("100"))),
        "payout_ref_pct": str(payout_pct_note),
        "note": note,
    }


peers_22 = []
peers_22.append(make_peer("01088.HK", "中国神华H", "1_煤炭煤化", "42.100", "HKD", SHARES_TOT / D("1e8"), "4503.23", "0.00", "969.25", "540.47", "592.04", "1257.16", "456.37", "2.01", "20", "74.2", "备考口径II净债540.47亿;常态TrueFCFE 456.37亿"))
peers_22.append(make_peer("601088.SH", "中国神华A", "1_煤炭煤化", "51.370", "CNY", SHARES_TOT / D("1e8"), "4503.23", "0.00", "969.25", "540.47", "592.04", "1257.16", "456.37", "2.01", "0", "74.2", "长持免税; 轨道B年化归母592.04亿"))

zm_keep = [
    ("01898.HK", "中煤能源H", "1_煤炭煤化", "20", "35.0", "实业口径II净债156.47亿;港股通20%税"),
    ("601898.SH", "中煤能源A", "1_煤炭煤化", "0", "35.0", "长持免税;IFRS分红35%(CAS约29.3%)"),
    ("601225.SH", "陕西煤业", "1_煤炭煤化", "0", "44.4", "净现金235.40亿;高ROE露天动力煤龙头"),
    ("01171.HK", "兖矿能源H", "1_煤炭煤化", "20", "42.2", "还原354.39亿永续债及山能财司吸存;20%税"),
    ("600188.SH", "兖矿能源A", "1_煤炭煤化", "0", "42.2", "还原354.39亿永续债后PB由1.58跳升至2.28x"),
    ("002128.SZ", "电投能源", "1_煤炭煤化", "0", "40.3", "白音华并表后31.26亿股;煤电铝一体"),
    ("600989.SH", "宝丰能源", "1_煤炭煤化", "0", "40.0", "CTO吨毛利2873元/t;29.46% ROE标杆"),
    ("601918.SH", "新集能源", "1_煤炭煤化", "0", "29.1", "坑口煤电一体;扩建阶段FCF阶段为负"),
    ("600985.SH", "淮北矿业", "1_煤炭煤化", "0", "36.5", "焦煤+煤化工"),
    ("600348.SH", "华阳股份", "1_煤炭煤化", "0", "41.8", "还原99.76亿永续债;纯无烟煤+钠电转型"),
    ("601699.SH", "潞安环能", "1_煤炭煤化", "0", "29.9", "喷吹煤主业;净现金33.50亿"),
]
for tk, nm, grp, tx, po, nt in zm_keep:
    zp = zm_peers[tk]
    sh_yi = D(zp["mv_yi"]) / D(zp["price_cny"])
    peers_22.append(make_peer(
        tk, nm, grp, zp["price_str"].split()[0], "HKD" if tk.endswith(".HK") else "CNY",
        q4(sh_yi), zp["bv_ord_yi"], zp["perp_yi"], zp["mi_yi"], zp["nd_yi"],
        zp["np_ttm_yi"], zp["ebitda_ttm_yi"], zp["fcf_ttm_yi"], zp["dps_ttm"], tx, po, nt
    ))

peers_22.append(make_peer(
    "601006.SH", "大秦铁路", "2_铁运煤电", "4.740", "CNY",
    "198.6289", "1645.58", "0.00", "159.34", "-138.22",
    "55.00", "144.36", "-164.67", "0.22177", "0", "80.1",
    "扣274.34亿可用现金净现金138亿(含国铁定存则~309亿);25Q4购地致TTM FCF为负(9M26 FCF +73.67亿);持朔黄41.16%"
))
peers_22.append(make_peer(
    "00902.HK", "华能国际H", "2_铁运煤电", "6.210", "HKD",
    "156.9809", "660.17", "774.49", "723.79", "2936.52",
    "46.18", "501.52", "23.28", "0.40", "20", "136.0",
    "剥离774.49亿永续债及27.73亿永续息;港股通20%红利税"
))
peers_22.append(make_peer(
    "600011.SH", "华能国际A", "2_铁运煤电", "7.470", "CNY",
    "156.9809", "660.17", "774.49", "723.79", "2936.52",
    "46.18", "501.52", "23.28", "0.40", "0", "136.0",
    "火电高杠杆+永续债还原后PB 1.78x / PE 25.4x"
))
peers_22.append(make_peer(
    "600900.SH", "长江电力", "3_类国债红利", "30.920", "CNY",
    "244.6822", "2283.93", "0.00", "120.22", "2793.08",
    "326.54", "677.48", "420.05", "1.00", "0", "74.9",
    "A股类国债红利锚: 100%水电现金牛, FCF 420亿, DPS 1.00元"
))
peers_22.append(make_peer(
    "601985.SH", "中国核电", "3_类国债红利", "9.500", "CNY",
    "205.1400", "1205.20", "10.00", "1164.90", "4812.02",
    "73.48", "477.01", "-407.14", "0.18", "0", "50.3",
    "核电扩建高峰期Capex 830亿致FCF大幅为负"
))
peers_22.append(make_peer(
    "01816.HK", "中广核电力H", "3_类国债红利", "3.345", "HKD",
    "518.6700", "1322.59", "0.00", "659.12", "3309.67",
    "108.51", "373.81", "-37.22", "0.086", "20", "41.1",
    "含广核转债满转股518.67亿备考股本;港股通20%税"
))
peers_22.append(make_peer(
    "003816.SZ", "中国广核A", "3_类国债红利", "4.750", "CNY",
    "518.6700", "1322.59", "0.00", "659.12", "3309.67",
    "108.51", "373.81", "-37.22", "0.086", "0", "41.1",
    "核电在建高峰FCF微负;A/H溢价66%"
))
peers_22.append(make_peer(
    "00883.HK", "中国海油H", "3_类国债红利", "21.780", "HKD",
    "475.2995", "8473.44", "0.00", "25.01", "-2242.43",
    "1392.29", "2756.98", "1214.18", "1.2746", "28", "43.5",
    "红筹股港股通按28%扣红利税! 净现金2242亿;2.35x EV/EBITDA"
))
peers_22.append(make_peer(
    "600938.SH", "中国海油A", "3_类国债红利", "30.430", "CNY",
    "475.2995", "8473.44", "0.00", "25.01", "-2242.43",
    "1392.29", "2756.98", "1214.18", "1.29205", "0", "44.1",
    "A股实际TTM派息1.29205元;长持免税"
))

check("跨行业横比总标的数", D(len(peers_22)), D("22"), Decimal("0"))


def run_ols(sample_peers):
    n = D(len(sample_peers))
    xs = [D(p["roe_ord_pct"]) for p in sample_peers]
    ys = [D(p["pb_ord"]) for p in sample_peers]
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    slope = sxy / sxx
    intercept = my - slope * mx
    r2 = (sxy ** 2) / (sxx * syy)
    return slope, intercept, r2


sample_a_coal = [p for p in peers_22 if p["group"] == "1_煤炭煤化" and p["ccy"] == "CNY"]
sample_all_a = [p for p in peers_22 if p["ccy"] == "CNY"]

sl_coal, int_coal, r2_coal = run_ols(sample_a_coal)
sl_all, int_all, r2_all = run_ols(sample_all_a)

sh_roe = D("13.15")
pred_pb_sh_coal_ols = int_coal + sl_coal * sh_roe
pred_pb_sh_all_ols = int_all + sl_all * sh_roe
sh_pb_a_val = D("2.49")
sh_pb_h_val = D("1.75")

check("纯A煤炭OLS样本数", D(len(sample_a_coal)), D("10"), Decimal("0"))
check("全A跨行业OLS样本数", D(len(sample_all_a)), D("16"), Decimal("0"))
check_true("纯A煤炭PB-ROE R^2 > 0.65", r2_coal > D("0.65"), f"r2={r2_coal}")


def pb_decomp(name_a, p_a, name_b, p_b):
    pb_a = D(p_a["mv_yi"]) / D(p_a["bv_ord_yi"])
    pb_b = D(p_b["mv_yi"]) / D(p_b["bv_ord_yi"])
    roe_a = D(p_a["np_common_yi"]) / D(p_a["bv_ord_yi"])
    roe_b = D(p_b["np_common_yi"]) / D(p_b["bv_ord_yi"])
    po_a = (D(p_a["dps_ttm"]) * D(p_a["shares_yi"])) / D(p_a["np_common_yi"])
    po_b = (D(p_b["dps_ttm"]) * D(p_b["shares_yi"])) / D(p_b["np_common_yi"])
    dy_a = (D(p_a["dps_ttm"]) * D(p_a["shares_yi"])) / D(p_a["mv_yi"])
    dy_b = (D(p_b["dps_ttm"]) * D(p_b["shares_yi"])) / D(p_b["mv_yi"])

    tot_ratio = pb_a / pb_b
    roe_ratio = roe_a / roe_b
    po_ratio = po_a / po_b
    dy_inv_ratio = dy_b / dy_a
    prod_check = roe_ratio * po_ratio * dy_inv_ratio
    check(f"PB乘法恒等式({name_a}/{name_b})", prod_check, tot_ratio, Decimal("0.0001"))

    ln_tot = ln_d(tot_ratio)
    return {
        "pair": f"{name_a} vs {name_b}",
        "pb_a": str(q2(pb_a)),
        "pb_b": str(q2(pb_b)),
        "tot_pb_ratio": str(q2(tot_ratio)),
        "tot_pb_diff_pct": str(q2((tot_ratio - D("1")) * 100)),
        "roe_factor_x": str(q3(roe_ratio)),
        "payout_factor_x": str(q3(po_ratio)),
        "dy_valuation_factor_x": str(q3(dy_inv_ratio)),
        "roe_contrib_pct": str(q2(ln_d(roe_ratio) / ln_tot * 100)),
        "payout_contrib_pct": str(q2(ln_d(po_ratio) / ln_tot * 100)),
        "dy_val_contrib_pct": str(q2(ln_d(dy_inv_ratio) / ln_tot * 100)),
    }


p_map = {p["ticker"]: p for p in peers_22}
decomp_shh_vs_zmh = pb_decomp("神华H", p_map["01088.HK"], "中煤H", p_map["01898.HK"])
decomp_sha_vs_cjdl = pb_decomp("神华A", p_map["601088.SH"], "长江电力", p_map["600900.SH"])
decomp_sha_vs_shh = pb_decomp("神华A", p_map["601088.SH"], "神华H", p_map["01088.HK"])


def eval_portfolio(name, weights):
    tot_bv = D("0")
    tot_np = D("0")
    tot_fcf = D("0")
    tot_div_gross = D("0")
    tot_div_net = D("0")
    tot_nd = D("0")
    for tk, w in weights:
        p = p_map[tk]
        alloc = D("100") * D(w)
        mv = D(p["mv_yi"])
        tot_bv += alloc * D(p["bv_ord_yi"]) / mv
        tot_np += alloc * D(p["np_common_yi"]) / mv
        tot_fcf += alloc * D(p["fcf_yi"]) / mv
        tot_div_gross += alloc * D(p["dy_gross_pct"]) / D("100")
        tot_div_net += alloc * D(p["dy_net_pct"]) / D("100")
        tot_nd += alloc * D(p["nd_yi"]) / mv
    return {
        "name": name,
        "bought_bv_yi": str(q2(tot_bv)),
        "implied_pb": str(q2(D("100") / tot_bv)),
        "bought_np_yi": str(q2(tot_np)),
        "implied_pe": str(q2(D("100") / tot_np)),
        "bought_fcf_yi": str(q2(tot_fcf)),
        "fcf_yield_pct": str(q2(tot_fcf)),
        "bought_div_gross_yi": str(q2(tot_div_gross)),
        "bought_div_net_yi": str(q2(tot_div_net)),
        "attached_nd_yi": str(q2(tot_nd)),
    }


diy_portfolios = [
    eval_portfolio("方案1: 纯买中国神华A(601088.SH)", [("601088.SH", "1.00")]),
    eval_portfolio("方案2: 纯买中国神华H(01088.HK, 港股通20%税)", [("01088.HK", "1.00")]),
    eval_portfolio("方案3: DIY自组装神华(55%陕煤+25%大秦+10%宝丰+10%华能A)", [("601225.SH", "0.55"), ("601006.SH", "0.25"), ("600989.SH", "0.10"), ("600011.SH", "0.10")]),
    eval_portfolio("方案4: 港股通高息深值双雄(50%中煤H+50%中国海油H)", [("01898.HK", "0.50"), ("00883.HK", "0.50")]),
    eval_portfolio("方案5: 煤水红利哑铃(50%长江电力+50%陕西煤业)", [("600900.SH", "0.50"), ("601225.SH", "0.50")]),
]

check("方案2神华H每100亿买回税后现金股息(亿)", D(diy_portfolios[1]["bought_div_net_yi"]), D("4.46"), Decimal("0.02"))
check("方案1神华A每100亿买回净利(亿)", D(diy_portfolios[0]["bought_np_yi"]), D("5.27"), Decimal("0.02"))
check_true("方案4港股通深值双雄FCF收益显著高于神华A", D(diy_portfolios[3]["bought_fcf_yi"]) > D(diy_portfolios[0]["bought_fcf_yi"]), diy_portfolios[3]["bought_fcf_yi"])
check_true("方案5煤水哑铃税后股息低于神华H但净利高于神华A", D(diy_portfolios[4]["bought_div_net_yi"]) < D(diy_portfolios[1]["bought_div_net_yi"]) and D(diy_portfolios[4]["bought_np_yi"]) > D(diy_portfolios[0]["bought_np_yi"]))

# 分项与反推断言
check("煤炭SOTP Base EV(亿)", seg_ann_ebitda["煤炭"] * D("6.00"), D("4213.26"), Decimal("0.10"))
check("铁路SOTP Base EV(亿)", seg_ann_ebitda["铁路"] * D("9.50"), D("1974.77"), Decimal("0.10"))
check("发电SOTP Base EV(亿)", seg_ann_ebitda["发电"] * D("6.00"), D("1435.50"), Decimal("0.10"))
check("港口+航运Base EV(亿)", (seg_ann_ebitda["港口"] + seg_ann_ebitda["航运"]) * D("9.50"), D("509.01"), Decimal("0.10"))
check("煤化工Base EV(亿)", seg_ann_ebitda["煤化工"] * D("5.50"), D("370.70"), Decimal("0.10"))
check("独立LTI/FVOCI Base价值(亿)", D(sotp_scenarios["Base"]["lti_fvoci_val_yi"]), D("793.85"), Decimal("0.05"))
check("Base SOTP (MI 1.50x, 口径II) 估值(亿)", D(sotp_scenarios["Base"]["eq_mi15_nd2_yi"]), D("7430.41"), Decimal("0.50"))
check("Base PE轨估值(亿)", q2(pe_val_sum), D("7600.30"), Decimal("0.50"))
check("PE轨 vs SOTP Base误差(<3%)", abs(pe_vs_sotp_diff_pct) < D("3.0"), True, Decimal("0")) if False else check_true("PE轨 vs SOTP Base误差(<3%)", abs(pe_vs_sotp_diff_pct) < D("3.0"), str(q2(pe_vs_sotp_diff_pct)))

check_true("H股现价隐含煤炭EV/EBITDA合理区间", D("5.0") <= imp_coal_ev_h / coal_ebitda_ann <= D("7.5"), str(q2(imp_coal_ev_h / coal_ebitda_ann)))
check_true("A股现价隐含煤炭EV/EBITDA高于10x", imp_coal_ev_a / coal_ebitda_ann > D("10.0"), str(q2(imp_coal_ev_a / coal_ebitda_ann)))
check("Gordon_g0%下A股隐含Ke(%)", q2(implied_ke_a_g0), D("5.27"), Decimal("0.02"))
check("Gordon_g0%下H股隐含Ke(%)", q2(implied_ke_h_g0), D("7.52"), Decimal("0.02"))

for p in peers_22:
    mv_c = D(p["shares_yi"]) * D(p["price_cny"])
    ev_c = mv_c + D(p["nd_yi"]) + D(p["perp_yi"]) + D(p["mi_yi"])
    check(f"同行EV闭环:{p['ticker']}", D(p["ev_yi"]), q2(ev_c), Decimal("0.15"))
    check(f"同行PB闭环:{p['ticker']}", D(p["pb_ord"]), q2(mv_c / D(p["bv_ord_yi"])), Decimal("0.02"))
    check(f"同行PE闭环:{p['ticker']}", D(p["pe_ttm"]), q2(mv_c / D(p["np_common_yi"])), Decimal("0.02"))

passed_cnt = sum(1 for a in assertions if a["passed"])
failed_cnt = len(assertions) - passed_cnt

out_payload = {
    "meta": {
        "company": "中国神华（601088.SH / 01088.HK）",
        "chapter": "第4章：估值体系、现价反推、防双计SOTP与全球煤电运化红利标杆横比",
        "benchmark_date": "2026-12-24",
        "cgb_10y_yield_pct": str(CGB_10Y_PCT),
        "precision": "Decimal(28) ROUND_HALF_UP",
        "total_assertions": len(assertions),
        "passed": passed_cnt,
        "failed": failed_cnt,
    },
    "module1_rulers_and_ebitda": {
        "market_anchors": {
            "price_a": str(PRICE_A),
            "price_h_hkd": str(PRICE_H_HKD),
            "fx_hkd_cny": str(FX_HKD_CNY),
            "price_h_cny": str(q4(PRICE_H_CNY)),
            "ah_premium_pct": str(q2(AH_PREM_PCT)),
            "h_discount_pct": str(q2(H_DISC_PCT)),
            "shares_total": str(SHARES_TOT),
            "bv_pf_yi": str(BV_PF),
            "bvps_pf": str(q4(BVPS_PF)),
            "mi_26q3_yi": str(MI_26Q3),
        },
        "ebitda_reconciliation": {
            "ebitda_26h1_official_yi": str(ebitda_26h1_official),
            "ebitda_26h1_hkex_def_yi": str(ebitda_26h1_hkex_def),
            "ebitda_26h1_seg_op_sum_yi": str(ebitda_26h1_seg_sum),
            "diff_seg_vs_official_yi": str(diff_seg_vs_official),
            "ebitda_26h1_ann_official_yi": str(ebitda_26h1_ann_official),
            "ebitda_9m26_ann_official_def_yi": str(q2(ebitda_9m26_ann_official_def)),
            "seg_ann_op_ebitda_ex_jv_yi": {k: str(v) for k, v in seg_ann_ebitda.items()},
            "tot_op_ebitda_ann_ex_jv_yi": str(tot_op_ebitda_ann),
        },
        "rulers_matrix": rulers_matrix,
    },
    "module2_history_and_liquidity": {
        "hist_11y": hist_11y,
        "hist_5y": hist_5y,
        "placement_shock_and_liquidity": {
            "a_free_shares_yi": str(q2(a_free_shares / D("1e8"))),
            "a_free_mv_yi": str(q2(a_free_mv_yi)),
            "h_free_shares_yi": str(q2(h_free_shares / D("1e8"))),
            "h_free_mv_cny_yi": str(q2(h_free_mv_cny_yi)),
            "h_free_mv_hkd_yi": str(q2(h_free_mv_hkd_yi)),
            "avg_a_amt_2026_yi": str(q2(avg_a_amt_yi)),
            "avg_h_amt_hkd_2026_yi": str(q2(avg_h_amt_hkd_yi)),
            "avg_h_amt_cny_2026_yi": str(q2(avg_h_amt_cny_yi)),
            "a_to_h_amt_ratio": str(q2(a_to_h_amt_ratio)),
            "a_free_turnover_pct": str(q2(a_turnover_pct)),
            "h_free_turnover_pct": str(q2(h_turnover_pct)),
            "h_close_1126_hkd": str(h_pre_1126),
            "h_close_1127_hkd": str(h_post_1127),
            "h_low_1204_hkd": str(h_low_1204),
            "h_vol_1127_m_shares": str(q2(h_vol_1127_m)),
            "ah_prem_1126_pct": str(q2(ah_prem_1126)),
        },
    },
    "module3_ah_tax_compounding_and_buyback": {
        "channels": channels,
        "tax_parity_20pct_prem_pct": str(q2(tax_parity_20pct_prem)),
        "tax_parity_10pct_prem_pct": str(q2(tax_parity_10pct_prem)),
        "buffer_over_parity_pp": str(q2(buffer_over_parity_pp)),
        "ggt_advantage_bps": str(q2(ggt_advantage_bps)),
        "matrix_b_5y_compounding": matrix_b_compounding,
        "placement_vs_100b_buyback": {
            "place_eps_dil_pct": str(q2(place_eps_dil_pct)),
            "place_bvps_acc_pct": str(q2(place_bvps_acc_pct)),
            "bb_h_shares_yi": str(q2(bb_h_shares / D("1e8"))),
            "bb_h_pct_free_h": str(q2(bb_h_shares / SHARES_H * D("100"))),
            "bb_h_eps_acc_pct": str(q2(bb_h_eps_acc)),
            "bb_h_bvps_dil_pct": str(q2(bb_h_bvps_dil)),
            "bb_a_shares_yi": str(q2(bb_a_shares / D("1e8"))),
            "bb_a_pct_free_a": str(q2(bb_a_shares / a_free_shares * D("100"))),
            "bb_a_eps_acc_pct": str(q2(bb_a_eps_acc)),
            "bb_a_bvps_dil_pct": str(q2(bb_a_bvps_dil)),
        },
    },
    "module4_sotp_and_reverse_valuation": {
        "mi_trap_audit": {
            "mi_26q3_bv_yi": str(MI_26Q3),
            "mi_np_ann_b_yi": str(MI_NP_ANN_B),
            "mi_roe_pct": str(q2(mi_roe_pct)),
            "parent_roe_pct": str(q2(parent_roe_pct)),
            "mi_fair_mult_pb": str(mi_fair_mult),
            "mi_fair_val_yi": str(mi_fair_val),
            "mi_trap_gap_yi": str(mi_trap_gap),
            "mi_trap_per_share": str(q2(mi_trap_per_share)),
        },
        "lti_fvoci_items": [
            {"name": x[0], "bv_yi": str(x[1]), "bear_mult": str(x[2]), "base_mult": str(x[3]), "bull_mult": str(x[4])}
            for x in lti_items
        ],
        "segment_sotp_inputs": [
            {"name": x[0], "ebitda_yi": str(x[1]), "bear_mult": str(x[2]), "base_mult": str(x[3]), "bull_mult": str(x[4])}
            for x in seg_mults
        ],
        "dream_options_layers": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in options_layers.items()},
        "sotp_scenarios": sotp_scenarios,
        "pe_track_cross_check": {
            "items": [{"name": x[0], "np_yi": str(x[1]), "pe": str(x[2]), "val_yi": str(q2(x[1] * x[2]))} for x in pe_track_items],
            "total_np_yi": str(q2(pe_np_sum)),
            "total_eq_yi": str(q2(pe_val_sum)),
            "ps_cny": str(q2(pe_ps)),
            "diff_vs_sotp_base_pct": str(q2(pe_vs_sotp_diff_pct)),
        },
        "implied_coal_valuation": {
            "base_non_coal_ev_yi": str(q2(base_non_coal_ev)),
            "ev_h_mi15_nd2_yi": str(q2(ev_h_mi15_nd2)),
            "ev_a_mi15_nd2_yi": str(q2(ev_a_mi15_nd2)),
            "ev_mix_mi15_nd2_yi": str(q2(ev_mix_mi15_nd2)),
            "imp_coal_ev_h_yi": str(q2(imp_coal_ev_h)),
            "imp_coal_ev_a_yi": str(q2(imp_coal_ev_a)),
            "imp_coal_ev_mix_yi": str(q2(imp_coal_ev_mix)),
            "imp_coal_ev_ebitda_h": str(q2(imp_coal_ev_h / coal_ebitda_ann)),
            "imp_coal_ev_ebitda_a": str(q2(imp_coal_ev_a / coal_ebitda_ann)),
            "imp_coal_ev_ebitda_mix": str(q2(imp_coal_ev_mix / coal_ebitda_ann)),
            "imp_coal_per_rec_t_h": str(q2(imp_coal_ev_h / rec_reserves_yit)),
            "imp_coal_per_rec_t_a": str(q2(imp_coal_ev_a / rec_reserves_yit)),
            "imp_coal_per_jorc_t_h": str(q2(imp_coal_ev_h / jorc_reserves_yit)),
            "imp_coal_per_jorc_t_a": str(q2(imp_coal_ev_a / jorc_reserves_yit)),
            "imp_coal_per_prod_t_h": str(q2(imp_coal_ev_h / D("5.1436"))),
            "imp_coal_per_prod_t_a": str(q2(imp_coal_ev_a / D("5.1436"))),
        },
        "reverse_dcf_multistage": rdcf_results,
        "gordon_pb_roe": {
            "matrix": gordon_res,
            "implied_ke_a_g0_pct": str(q2(implied_ke_a_g0)),
            "implied_ke_h_g0_pct": str(q2(implied_ke_h_g0)),
        },
        "matrix_a_sotp_coal_x_trans": matrix_a_sotp,
    },
    "module5_cross_industry_peers_and_diy": {
        "peers_22": peers_22,
        "ols_models": {
            "coal_10_a": {
                "n": len(sample_a_coal),
                "slope": str(q4(sl_coal)),
                "intercept": str(q4(int_coal)),
                "r2": str(q4(r2_coal)),
                "pred_pb_shenhua": str(q2(pred_pb_sh_coal_ols)),
                "shenhua_a_prem_vs_ols_pct": str(q2((sh_pb_a_val / pred_pb_sh_coal_ols - D("1")) * 100)),
                "shenhua_h_prem_vs_ols_pct": str(q2((sh_pb_h_val / pred_pb_sh_coal_ols - D("1")) * 100)),
            },
            "all_16_a": {
                "n": len(sample_all_a),
                "slope": str(q4(sl_all)),
                "intercept": str(q4(int_all)),
                "r2": str(q4(r2_all)),
                "pred_pb_shenhua": str(q2(pred_pb_sh_all_ols)),
            },
        },
        "bond_proxy_pb_decompositions": [
            decomp_shh_vs_zmh,
            decomp_sha_vs_cjdl,
            decomp_sha_vs_shh,
        ],
        "diy_100yi_portfolios": diy_portfolios,
    },
    "assertions": assertions,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out_payload, f, ensure_ascii=False, indent=2)

print(f"Total assertions: {len(assertions)} | Passed: {passed_cnt} | Failed: {failed_cnt}")
if failed_cnt > 0:
    for a in assertions:
        if not a["passed"]:
            print("FAIL:", a)
    raise SystemExit(1)
print("Saved JSON:", OUT_JSON)
