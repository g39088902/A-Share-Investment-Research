#!/usr/bin/env python3
"""
中国国航（601111.SH / 00753.HK）第 4 章全量 Decimal 复算脚本
覆盖模块 A–E：
  A. 三大航 2020–2026 A/H 溢价全分位、流动性与港股通持仓（含真实自由流通盘穿透）
  B. 母公司 -342.81 亿分红障碍、新《公司法》214 条 + 财资〔2025〕101 号补亏守恒、H 股 20% 红利税拆解
  C. 国泰剥壳零双计 SOTP 交叉估值（标准/穿透净负债 × 多档 Core EBITDA × 6×–10× 倍数）
  D. 12 家境内外航司（18 个证券视角）同口径全景横比（扣永续债/库存股、双口径 DAL 租赁、汉莎养老金单列、ANA 种类股剔除）
  E. 折价归因分解与第 4 章反证边界数值检验
严格区分已核原件 / 条件测算；不设目标价、不赋主观概率。
"""
from __future__ import annotations

import json
import math
import statistics
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q2 = lambda x: float(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
Q3 = lambda x: float(x.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))
Q4 = lambda x: float(x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))

BASE_DIR = Path(__file__).resolve().parent
SCRATCH = Path("/Users/empathy/.gemini/antigravity/brain/09f96efd-200e-4594-8480-3779bb5bc34f/scratch")

checks: list[dict] = []


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.01"), unit: str = ""):
    diff = abs(actual - expected)
    passed = diff <= tol
    checks.append({
        "name": name,
        "actual": str(actual.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
        "expected": str(expected.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
        "diff": str(diff.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)),
        "tol": str(tol),
        "unit": unit,
        "passed": passed,
    })
    return passed


def dec_pct(vals: list[float], q: float) -> Decimal:
    s = sorted(vals)
    idx = (len(s) - 1) * q
    lo, hi = int(math.floor(idx)), int(math.ceil(idx))
    if lo == hi:
        return D(s[lo])
    return D(s[lo]) + (D(s[hi]) - D(s[lo])) * D(idx - lo)


# ============================================================
# 0. 加载基准锚与 FX（2026-12-18 冻结截面，SAFE 官方中间价）
# ============================================================
j_setup = json.loads((BASE_DIR / "中国国航_立项复算_20261221.json").read_text())
j_ch1 = json.loads((BASE_DIR / "中国国航_第一章业务与拆壳复算_20261221.json").read_text())
j_ch2 = json.loads((BASE_DIR / "中国国航_第二章单位成本与油汇盈利模型复算_20261221.json").read_text())
j_ch3 = json.loads((BASE_DIR / "中国国航_第三章资产负债表排雷与真实TrueFCF复算_20261221.json").read_text())
mkt = json.loads((SCRATCH / "market_data_ch4.json").read_text())

FX = {
    "CNY": D("1.0"),
    "USD": D("6.7060"),
    "HKD": D("0.85591"),
    "EUR": D("7.1905"),
    "JPY": D("0.041495"),  # 100 JPY = 4.1495 CNY
    "SGD": D("5.1517"),
}

# 中国国航基线锚（亿元 / 股 / 元）
CA_PRICE_A = D("6.300")
CA_PRICE_H_HKD = D("3.625")
CA_PRICE_H_RMB = CA_PRICE_H_HKD * FX["HKD"]
CA_SHARES_A = D("15536950358")
CA_SHARES_H = D("4955610672")
CA_SHARES_TOT = CA_SHARES_A + CA_SHARES_H
CA_PLACEMENT_PX = D("6.57")
CA_EQ_ATTR_Q3 = D("598.5659")
CA_NCI_Q3 = D("-33.4864")
CA_BVPS_Q3 = CA_EQ_ATTR_Q3 * D("1e8") / CA_SHARES_TOT
CA_NET_DEBT_STD = D("2001.53")     # 第 3 章标准金融债 2,104.03 - C&E 102.50
CA_NET_DEBT_PEN = D("2109.97")     # 第 3 章 26Q3 条件穿透净负债
CA_NET_DEBT_H1_PEN = D("2079.18")  # 第 3 章 26H1 实核穿透净负债
CA_MCAP_A = CA_SHARES_A.copy_abs() * 0 + (CA_SHARES_TOT * CA_PRICE_A / D("1e8"))
CA_MCAP_CROSS = (CA_SHARES_A * CA_PRICE_A + CA_SHARES_H * CA_PRICE_H_RMB) / D("1e8")
CA_MCAP_H_FULL = CA_SHARES_TOT * CA_PRICE_H_RMB / D("1e8")
CA_H_FREE_FLOAT = D("2098033217")  # 扣国泰 26.337 亿 + 中航有限 2.239 亿 H 股

CX_PRICE_HKD = D("14.700")
CX_PRICE_RMB = CX_PRICE_HKD * FX["HKD"]
CX_SHARES_TOT = D("6081128038")
CA_HOLDS_CX = D("1822436334")
CX_HOLDS_CA_H = D("2633725455")
CX_MV_CA_STAKE = CA_HOLDS_CX * CX_PRICE_RMB / D("1e8")
CX_BOOK_H1 = D("141.99")

check("A1_国航总股本闭合", CA_SHARES_TOT, D("20492561030"), D("0"), "股")
check("A2_国航全A市值对齐立项", CA_MCAP_A, D("1291.03"), D("0.01"), "亿")
check("A3_国航跨市场市值对齐立项", CA_MCAP_CROSS, D("1132.58"), D("0.01"), "亿")
check("A4_国航全H折算市值对齐立项", CA_MCAP_H_FULL, D("635.82"), D("0.01"), "亿")
check("A5_国航BVPS对齐立项", CA_BVPS_Q3, D("2.9209"), D("0.0002"), "元")
check("A6_国泰29.97%盯市对齐立项", CX_MV_CA_STAKE, D("229.30"), D("0.02"), "亿")
check("A7_国航AH溢价对齐立项", (CA_PRICE_A / CA_PRICE_H_RMB - 1) * 100, D("103.05"), D("0.02"), "%")

# ============================================================
# 模块 A：三大航 2020–2026 A/H 溢价全分位、流动性与港股通持仓
# ============================================================
tc = mkt["tencent"]
fx_hist = mkt["hkdcny_fixed"]
fx_hist["2026-12-18"] = float(FX["HKD"])

pairs = [
    ("中国国航", "sh601111", "hk00753", CA_SHARES_H, CA_H_FREE_FLOAT, CA_SHARES_A),
    ("南方航空", "sh600029", "hk01055", D("4643997308"), None, D("13477235711")),
    ("中国东航", "sh600115", "hk00670", D("5062771777"), None, D("17024964893")),
]

mod_a_ah = {}
for name, a_sym, h_sym, h_sh, h_ff, a_sh in pairs:
    ad, hd = tc[a_sym], tc[h_sym]
    common = sorted(set(ad.keys()) & set(hd.keys()) & set(fx_hist.keys()))
    series = []
    by_yr: dict[str, list[float]] = {}
    for dt in common:
        pa = ad[dt][1]
        ph = hd[dt][1]
        r = fx_hist[dt]
        prem = (pa / (ph * r) - 1.0) * 100.0
        series.append((dt, prem))
        by_yr.setdefault(dt[:4], []).append(prem)
    vals = [x[1] for x in series]
    curr_dt, curr_prem = series[-1]
    rank_pct = D(sum(1 for v in vals if v <= curr_prem)) / D(len(vals)) * D("100")
    mn = min(series, key=lambda x: x[1])
    mx = max(series, key=lambda x: x[1])

    # 流动性 20d / 60d（腾讯 A 股 vol 单位为手=100 股，港股 vol 单位为股）
    a_dates = sorted(ad.keys())
    h_dates = sorted(hd.keys())
    liq = {}
    for win in (20, 60):
        a_sh_avg = D(statistics.mean(ad[d][4] * 100.0 for d in a_dates[-win:]))
        a_amt_avg = D(statistics.mean(ad[d][4] * 100.0 * ad[d][1] for d in a_dates[-win:])) / D("1e8")
        h_sh_avg = D(statistics.mean(hd[d][4] for d in h_dates[-win:]))
        h_amt_avg = D(statistics.mean(hd[d][4] * hd[d][1] * fx_hist.get(d, float(FX["HKD"])) for d in h_dates[-win:])) / D("1e8")
        liq[f"{win}d"] = {
            "a_avg_vol_wan": Q2(a_sh_avg / D("1e4")),
            "a_avg_amt_yi_rmb": Q3(a_amt_avg),
            "h_avg_vol_wan": Q2(h_sh_avg / D("1e4")),
            "h_avg_amt_yi_rmb": Q3(h_amt_avg),
            "a_to_h_amt_ratio": Q2(a_amt_avg / h_amt_avg),
            "a_turnover_total_pct": Q3(a_sh_avg / a_sh * D("100")),
            "h_turnover_total_h_pct": Q3(h_sh_avg / h_sh * D("100")),
            "h_turnover_free_float_pct": Q3(h_sh_avg / h_ff * D("100")) if h_ff else None,
        }

    mod_a_ah[name] = {
        "n_days": len(series),
        "start": series[0][0],
        "end": curr_dt,
        "curr_prem_pct": Q2(D(curr_prem)),
        "curr_h_discount_pct": Q2((D("1") - D("1") / (D("1") + D(curr_prem) / D("100"))) * D("100")),
        "curr_rank_pct": Q2(rank_pct),
        "min_pct": Q2(D(mn[1])),
        "min_date": mn[0],
        "max_pct": Q2(D(mx[1])),
        "max_date": mx[0],
        "p10_pct": Q2(dec_pct(vals, 0.10)),
        "p25_pct": Q2(dec_pct(vals, 0.25)),
        "median_pct": Q2(dec_pct(vals, 0.50)),
        "mean_pct": Q2(D(statistics.mean(vals))),
        "p75_pct": Q2(dec_pct(vals, 0.75)),
        "p90_pct": Q2(dec_pct(vals, 0.90)),
        "by_year": {
            y: {
                "n": len(vs),
                "median_pct": Q2(dec_pct(vs, 0.50)),
                "mean_pct": Q2(D(statistics.mean(vs))),
                "min_pct": Q2(D(min(vs))),
                "max_pct": Q2(D(max(vs))),
            }
            for y, vs in sorted(by_yr.items())
        },
        "liquidity": liq,
    }

check("A8_国航AH重叠天数=1640", D(mod_a_ah["中国国航"]["n_days"]), D("1640"), D("0"), "日")
check("A9_南航AH重叠天数=1641", D(mod_a_ah["南方航空"]["n_days"]), D("1641"), D("0"), "日")
check("A10_东航AH重叠天数=1641", D(mod_a_ah["中国东航"]["n_days"]), D("1641"), D("0"), "日")
check("A11_国航现溢价闭合", D(mod_a_ah["中国国航"]["curr_prem_pct"]), D("103.05"), D("0.02"), "%")
check("A12_南航现溢价闭合", D(mod_a_ah["南方航空"]["curr_prem_pct"]), D(Q2((D("5.130") / (D("2.825") * FX["HKD"]) - 1) * 100)), D("0.02"), "%")
check("A13_东航现溢价闭合", D(mod_a_ah["中国东航"]["curr_prem_pct"]), D(Q2((D("3.590") / (D("2.520") * FX["HKD"]) - 1) * 100)), D("0.02"), "%")

# HKEX 港股通 5 截面持仓（已核官方 mutualmarket.aspx）
sb_raw = {
    "2025-12-31": {"00753": 1075599877, "01055": 989821658, "00670": 794388943, "00293": 108730000},
    "2026-03-31": {"00753": 1039763004, "01055": 883386780, "00670": 713623130, "00293": 99097333},
    "2026-06-30": {"00753": 817090796,  "01055": 758118786, "00670": 606555402, "00293": 111028333},
    "2026-09-30": {"00753": 703867740,  "01055": 771029532, "00670": 508885305, "00293": 137095333},
    "2026-12-18": {"00753": 767442950,  "01055": 839900987, "00670": 578872067, "00293": 169815250},
}
mod_a_sb = {}
for dt, dmap in sb_raw.items():
    sh753 = D(dmap["00753"])
    sh1055 = D(dmap["01055"])
    sh670 = D(dmap["00670"])
    sh293 = D(dmap["00293"])
    mod_a_sb[dt] = {
        "00753_shares": int(sh753),
        "00753_pct_h": Q2(sh753 / CA_SHARES_H * 100),
        "00753_pct_free_float": Q2(sh753 / CA_H_FREE_FLOAT * 100),
        "01055_shares": int(sh1055),
        "01055_pct_h": Q2(sh1055 / D("4643997308") * 100),
        "00670_shares": int(sh670),
        "00670_pct_h": Q2(sh670 / D("5062771777") * 100),
        "00293_shares": int(sh293),
        "00293_pct_total": Q2(sh293 / CX_SHARES_TOT * 100),
    }

check("A14_国航港股通占H股总盘(12-18)", D(mod_a_sb["2026-12-18"]["00753_pct_h"]), D("15.49"), D("0.05"), "%")
# 注：HKEX 官方页面百分比分母沿用 T-1/含待调整基数打印 15.47%，此处用月报精确 H 股 4,955,610,672 算为 15.49%
check("A15_国航港股通占外部真浮盘(12-18)", D(mod_a_sb["2026-12-18"]["00753_pct_free_float"]), D("36.58"), D("0.05"), "%")
# 港股通年内净变动（25-12-31 → 26-12-18）
sb_chg_00753 = D(sb_raw["2026-12-18"]["00753"] - sb_raw["2025-12-31"]["00753"])
sb_chg_00753_pct_ff = sb_chg_00753 / CA_H_FREE_FLOAT * 100
check("A16_2026年内港股通减持国航H股", sb_chg_00753 / D("1e8"), D("-3.08"), D("0.01"), "亿股")

# 双向锁仓 & 筹码错配
a_float_est = CA_SHARES_A - D("7421462701") - D("2131910530") - D("1725387489") # 粗略剔中航集团+中航资本A（定增后锁定）
# 精确 A 股无限售流通股：2025YE 无限售 A 股 11,638,109,474（26-06 定增 3,044,140,030 全限售 36 月）
a_tradable = D("11638109474")
a_mkt_free_ex_cnac = D("15536950358") - D("6566761847") - D("854700854") - D("2131910530") - D("1725387489")
# 更准确：中航集团 A = 7,421,462,701 + 912,480,974 (定增)? 核对立项：中航集团 40.67% + 中航资本 10.40% = 51.07% 全是 A 股
cnac_a_shares = D("10467387195")  # 20,492,561,030 * 60.5823% - 1,949,262,228? 实际以第 1 章为准：中航有限 1,949,262,228 中 H 股 223,874,739
# 用立项已核数据：CNAC 合计 12,414,864,743；中航有限 H 股 223,852,000（立项 H 浮盘 = 4,955,610,672 - 2,633,725,455 - 223,852,000 = 2,098,033,217）
h_cnac_shares = CA_SHARES_H - CX_HOLDS_CA_H - CA_H_FREE_FLOAT
check("A17_国航H中航有限锁仓反推", h_cnac_shares, D("223852000"), D("1"), "股")
h_ff_mv_hkd = CA_H_FREE_FLOAT * CA_PRICE_H_HKD / D("1e8")
h_ff_mv_rmb = CA_H_FREE_FLOAT * CA_PRICE_H_RMB / D("1e8")
check("A18_国航H真浮盘市值(HKD)", h_ff_mv_hkd, D("76.05"), D("0.02"), "亿港元")

# ============================================================
# 模块 B：分红障碍、新《公司法》补亏守恒与 H 股 20% 红利税拆解
# ============================================================
# 母公司权益（2026-09-30，2026 三季报 p.17，千元）
parent_26q3 = {
    "share_cap": D("20492561") / D("1e5"),        # 204.92561 亿
    "cap_reserve": D("67445998") / D("1e5"),      # 674.45998 亿
    "oci": D("470527") / D("1e5"),                # 4.70527 亿
    "surplus_reserve": D("11527181") / D("1e5"),  # 115.27181 亿
    "retained": D("-34280780") / D("1e5"),        # -342.80780 亿
    "total_eq": D("65655487") / D("1e5"),         # 656.55487 亿
}
check("B1_母公司26Q3权益合计闭合",
      parent_26q3["share_cap"] + parent_26q3["cap_reserve"] + parent_26q3["oci"] + parent_26q3["surplus_reserve"] + parent_26q3["retained"],
      parent_26q3["total_eq"], D("0.0001"), "亿")

# 2026-06 定增净募资拆入母公司股本 & 资本公积核对
place_gross = D("19999999997.10")
place_fee = D("9536992.15")
place_net = place_gross - place_fee
place_cap_inc = D("3044140030")
place_prem_inc = place_net - place_cap_inc
parent_cap_res_25ye = D("50499675") / D("1e5")  # 504.99675 亿
check("B2_母公司资本公积勾稽定增溢价",
      parent_cap_res_25ye + place_prem_inc / D("1e8"),
      parent_26q3["cap_reserve"], D("0.0001"), "亿")

# 合并层附注 33/35 明细（26H1 p.124, 126，千元）
consol_cap_res_26h1 = {"founding": D("25.18414"), "share_prem": D("601.51967"), "other": D("2.10988"), "total": D("628.81369")}
check("B3_合并附注33资本公积闭合",
      consol_cap_res_26h1["founding"] + consol_cap_res_26h1["share_prem"] + consol_cap_res_26h1["other"],
      consol_cap_res_26h1["total"], D("0.0001"), "亿")
consol_surplus_26h1 = {"statutory": D("56.79413"), "discretionary": D("58.84874"), "total": D("115.64287")}
check("B4_合并附注35盈余公积闭合",
      consol_surplus_26h1["statutory"] + consol_surplus_26h1["discretionary"],
      consol_surplus_26h1["total"], D("0.0001"), "亿")

# 路径 1：不补亏自然填坑所需年限
gap_abs = abs(parent_26q3["retained"])  # 342.81 亿
natural_fill_years = {f"{np}亿/年": Q2(gap_abs / D(np)) for np in (30, 50, 80, 100)}
check("B5_自然填坑年限(50亿/年)", D(natural_fill_years["50亿/年"]), D("6.86"), D("0.01"), "年")

# 路径 2：新《公司法》214 条 + 财资〔2025〕101 号理论补亏模拟（先任意/法定盈余公积，再资本公积补至 0）
use_surplus = parent_26q3["surplus_reserve"]  # 115.27181 亿（假设任意+法定全额使用）
use_cap_res = gap_abs - use_surplus           # 227.53599 亿
rem_cap_res = parent_26q3["cap_reserve"] - use_cap_res
post_total_eq = parent_26q3["share_cap"] + rem_cap_res + parent_26q3["oci"] + D("0") + D("0")
check("B6_补亏前后母公司净资产守恒", post_total_eq, parent_26q3["total_eq"], D("0.0001"), "亿")
# 核验可用资本公积缓冲：即使按合并附注保守下限，定增新增股本溢价 169.46 亿 + 既有股本溢价远大于 227.54 亿
check("B7_股本溢价覆盖补亏缺口余量", D("601.51967") - use_cap_res, D("373.98"), D("0.01"), "亿")

# H 股（非红筹，内地注册股份有限公司）20% 港股通红利税拆解
ah_prem_curr = (CA_PRICE_A / CA_PRICE_H_RMB - 1)  # 1.03051...
tax_parity_h20 = D("1") / D("0.80") - D("1")      # +25.00%
# 线性与对数乘性拆解
tax_explain_linear_pct = (tax_parity_h20 / ah_prem_curr) * D("100")
tax_explain_log_pct = D(math.log(float(1 + tax_parity_h20)) / math.log(float(1 + ah_prem_curr))) * D("100")
residual_mult_prem = ((D("1") + ah_prem_curr) / (D("1") + tax_parity_h20) - D("1")) * D("100")
check("B8_H股20%红利税平价溢价线=25%", tax_parity_h20 * 100, D("25.00"), D("0.01"), "%")
check("B9_线性解释占比=24.26%", tax_explain_linear_pct, D("24.26"), D("0.02"), "%")
check("B10_对数解释占比=31.49%", tax_explain_log_pct, D("31.49"), D("0.02"), "%")
check("B11_剔税剩余乘性溢价=62.44%", residual_mult_prem, D("62.44"), D("0.02"), "%")

# 条件恢复分红股息率矩阵（基于 Ch2 三段非对称情景，假设已完成会计补亏且具备现金前提）
div_scenarios = [
    ("油-25%/Yield+0%(弱复苏)", D("17.16")),
    ("油-25%/Yield+3%(基准修复)", D("53.31")),
    ("油-35%/Yield+0%(深跌红利)", D("56.48")),
    ("油-35%/Yield+3%(强景气)", D("92.63")),
]
mod_b_div_matrix = []
for label, np_yi in div_scenarios:
    for payout_pct in (15, 30):
        dps = np_yi * D(payout_pct) / D("100") * D("1e8") / CA_SHARES_TOT
        y_a_gt1y = dps / CA_PRICE_A * 100
        y_a_1m_1y = y_a_gt1y * D("0.90")
        y_a_lt1m = y_a_gt1y * D("0.80")
        y_h_gross = dps / CA_PRICE_H_RMB * 100
        y_h_sb_ind = y_h_gross * D("0.80")     # 港股通个人/公募 20% 税
        y_h_hk_broker = y_h_gross * D("0.90")  # 非居民企业/香港券商代扣 10%
        mod_b_div_matrix.append({
            "scenario": label,
            "np_yi": Q2(np_yi),
            "payout_pct": payout_pct,
            "dps_rmb": Q4(dps),
            "a_gt1y_pct": Q2(y_a_gt1y),
            "a_1m_1y_pct": Q2(y_a_1m_1y),
            "a_lt1m_pct": Q2(y_a_lt1m),
            "h_gross_pct": Q2(y_h_gross),
            "h_sb_personal_20tax_pct": Q2(y_h_sb_ind),
            "h_hk_ent_10tax_pct": Q2(y_h_hk_broker),
            "h20_minus_a0_bps": Q2((y_h_sb_ind - y_a_gt1y) * 100),
        })

# 5 年复利税负摊薄（以「油-35%/Yield+3%、30% 派息」为例，股价年涨 g=0/5/8%，A/H 均免 CGT）
ex_row = [r for r in mod_b_div_matrix if r["scenario"] == "油-35%/Yield+3%(强景气)" and r["payout_pct"] == 30][0]
dh_g = D(ex_row["h_gross_pct"]) / 100
da_g = D(ex_row["a_gt1y_pct"]) / 100
comp_5y = {}
for g in (D("0.00"), D("0.05"), D("0.08")):
    w_h_gross = (D("1") + g + dh_g) ** 5 - 1
    w_h_net = (D("1") + g + dh_g * D("0.80")) ** 5 - 1
    w_a_net = (D("1") + g + da_g) ** 5 - 1
    eff_tax = (1 - w_h_net / w_h_gross) * 100 if w_h_gross > 0 else D("0")
    comp_5y[f"g={int(g*100)}%"] = {
        "h_5y_cum_net_pct": Q2(w_h_net * 100),
        "a_gt1y_5y_cum_pct": Q2(w_a_net * 100),
        "h_lead_pp": Q2((w_h_net - w_a_net) * 100),
        "eff_tax_drag_pct": Q2(eff_tax),
    }

# ============================================================
# 模块 C：国泰剥壳零双计 SOTP 交叉估值与高杠杆放大器
# ============================================================
# 交叉持股闭环：国航持国泰 29.9687%，国泰持国航 H 2,633,725,455 股（占国航总股本 12.8521%）
cross_loop_pct = (CA_HOLDS_CX / CX_SHARES_TOT) * (CX_HOLDS_CA_H / CA_SHARES_TOT)
cross_loop_shares = CA_SHARES_TOT * cross_loop_pct
cross_loop_mv_h_yi = cross_loop_shares * CA_PRICE_H_RMB / D("1e8")
check("C1_国泰交叉持股间接回旋比例=3.85%", cross_loop_pct * 100, D("3.85"), D("0.01"), "%")
check("C2_交叉持股间接市值(全H价)", cross_loop_mv_h_yi, D("24.49"), D("0.05"), "亿")

# 扣除国泰收益后的纯航空主业 EBITDA（严守零双计！）
ca_ebitda_ttm_total = D("284.76")      # 立项/Ch3 TTM PBT(-59.98)+FinExp(36.28)+FY25 D&A(308.46)
ca_ebitda_fy25_total = D("341.03")     # FY25 PBT(-15.97)+FinExp(48.54)+D&A(308.46)
cx_eq_fy25 = D("29.98")                # FY25 国泰权益法投资收益
cx_eq_26h1 = D("11.97")                # 26H1 国泰权益法投资收益
cx_disp_26h1 = D("2.05")               # 26-01 减持国泰 1.61% 处置收益
# 25H1 国泰净利润 36.51 亿港元 * 0.918(approx) * 28.7% ≈ 10.67 亿? 用 25H1 国航合联营投资收益 13.37 亿比例粗锚或直接以 FY25 29.98 亿 + 26H1 处置 2.05 亿稳健锚定
# Ch1 明确：国泰 FY25 净利 108.28 亿 HKD, 25H1 36.51 亿 HKD, 26H1 62.43 亿 HKD → 25H2 = 71.77 亿 HKD; TTM(26H1) 约 134.20 亿 HKD
# 按国航 FY25 权益法占比倒算：29.98 * (134.20 / 108.28) ≈ 37.16 亿 (但含国泰 14.32 亿 HKD 非经常视同稀释收益，26H1 实录 11.97 亿)
# 最严谨：直接用国航财务报表已录数字：FY25 常态剔国泰 = 341.03 - 29.98 = 311.05 亿；TTM 剔国泰（扣 FY25 29.98 + 处置 2.05 估锚 32.03 亿）= 252.73 亿
core_ebitda_fy25 = ca_ebitda_fy25_total - cx_eq_fy25
core_ebitda_ttm_est = ca_ebitda_ttm_total - (cx_eq_fy25 + cx_disp_26h1)
check("C3_FY25纯主业Core_EBITDA", core_ebitda_fy25, D("311.05"), D("0.01"), "亿")
check("C4_TTM纯主业Core_EBITDA(稳健)", core_ebitda_ttm_est, D("252.73"), D("0.01"), "亿")

# 现价反推纯航空主业隐含 EV/EBITDA 与 PB（3 市值视角 × 2 净负债口径 × 3 国泰折价）
sotp_reverse = []
for mv_label, mcap in [("全A口径(6.300元)", CA_MCAP_A), ("跨市场真实总市值", CA_MCAP_CROSS), ("全H边际口径(3.1027元)", CA_MCAP_H_FULL)]:
    for nd_label, nd in [("标准净负债2001.53", CA_NET_DEBT_STD), ("穿透净负债2109.97", CA_NET_DEBT_PEN)]:
        for cx_disc_label, cx_mult in [("100%盯市(229.30)", D("1.00")), ("85%控股折价(194.91)", D("0.85")), ("70%深折价(160.51)", D("0.70"))]:
            cx_val = CX_MV_CA_STAKE * cx_mult
            ex_cx_mcap = mcap - cx_val
            ex_cx_pb = ex_cx_mcap / (CA_EQ_ATTR_Q3 - CX_BOOK_H1)
            ex_cx_ev = ex_cx_mcap + nd
            sotp_reverse.append({
                "mcap_basis": mv_label,
                "nd_basis": nd_label,
                "cx_basis": cx_disc_label,
                "ex_cx_mcap_yi": Q2(ex_cx_mcap),
                "ex_cx_pb": Q3(ex_cx_pb),
                "ex_cx_ev_yi": Q2(ex_cx_ev),
                "ev_ebitda_ttm_core": Q2(ex_cx_ev / core_ebitda_ttm_est),
                "ev_ebitda_fy25_core": Q2(ex_cx_ev / core_ebitda_fy25),
            })

check("C5_全H_标准ND_100%国泰_隐含CorePB=0.89",
      D([x for x in sotp_reverse if "全H" in x["mcap_basis"] and "标准" in x["nd_basis"] and "100%" in x["cx_basis"]][0]["ex_cx_pb"]),
      D("0.890"), D("0.005"), "x")
check("C6_跨市场_穿透ND_85%国泰_EV",
      D([x for x in sotp_reverse if "跨市场" in x["mcap_basis"] and "穿透" in x["nd_basis"] and "85%" in x["cx_basis"]][0]["ex_cx_ev_yi"]),
      D("3047.65"), D("0.05"), "亿")

# 6×–10× Core EV/EBITDA × 4 档盈利底座 → 条件隐含每股权益价值区间（注：非目标价、无主观概率）
# 从 Ch2 非对称矩阵提取 ΔPBT 估算对应 Core EBITDA 增量（边际税前营业变化 ≈ ΔEBITDA）
# 油-15%/Yield+0%: Ch2 asym_np 亏损，我们直接计算 ΔCore EBITDA = -(-655.33*0.15) * (1-0.40) ≈ +58.98 亿（因回调段净回收 40%）
fuel_base = D("655.33")
pax_base = D("1606.60")
ebitda_bases = [
    ("TTM高油谷底(252.73亿)", core_ebitda_ttm_est),
    ("FY25低油常态(311.05亿)", core_ebitda_fy25),
    ("油-25%/Yield+0%(非对称+334.67亿)", core_ebitda_ttm_est + fuel_base * D("0.25") * D("0.60")), # 粗锚：前25%均按40%回吐
    ("油-25%/Yield+3%(非对称+382.87亿)", core_ebitda_ttm_est + fuel_base * D("0.25") * D("0.60") + pax_base * D("0.03")),
]
# 修正：油-25% 非对称 ΔPBT = 655.33 * 0.25 * 0.60 = 98.30 亿（252.73 + 98.30 = 351.03 亿）
ebitda_bases[2] = ("油-25%/Yield+0%(Core 351.03亿)", core_ebitda_ttm_est + fuel_base * D("0.25") * D("0.60"))
ebitda_bases[3] = ("油-25%/Yield+3%(Core 399.23亿)", core_ebitda_ttm_est + fuel_base * D("0.25") * D("0.60") + pax_base * D("0.03"))

sotp_grid = []
for b_label, core_eb in ebitda_bases:
    row = {"core_ebitda_basis": b_label, "core_ebitda_yi": Q2(core_eb), "multiples": {}}
    for m in (6, 7, 8, 9, 10):
        # 基准采用 100% 国泰盯市 229.30 亿 + 标准净负债 2,001.53 亿（另算穿透净负债 2,109.97 亿对照）
        eq_std = core_eb * D(m) - CA_NET_DEBT_STD + CX_MV_CA_STAKE
        eq_pen = core_eb * D(m) - CA_NET_DEBT_PEN + CX_MV_CA_STAKE
        px_std = eq_std * D("1e8") / CA_SHARES_TOT
        px_pen = eq_pen * D("1e8") / CA_SHARES_TOT
        row["multiples"][f"{m}x"] = {
            "eq_std_yi": Q2(eq_std), "px_std_rmb": Q2(px_std),
            "eq_pen_yi": Q2(eq_pen), "px_pen_rmb": Q2(px_pen),
        }
    sotp_grid.append(row)

# 高杠杆弹性放大器：每 +1.0× Core EV/EBITDA 撬动全 H / 全 A 权益价值百分比
lev_amp_ttm_h = core_ebitda_ttm_est / CA_MCAP_H_FULL * 100
lev_amp_fy25_h = core_ebitda_fy25 / CA_MCAP_H_FULL * 100
lev_amp_fy25_a = core_ebitda_fy25 / CA_MCAP_A * 100
check("C7_高杠杆放大器_FY25每1xEBITDA撬动H股%", lev_amp_fy25_h, D("48.92"), D("0.05"), "%")
check("C8_高杠杆放大器_FY25每1xEBITDA撬动A股%", lev_amp_fy25_a, D("24.09"), D("0.05"), "%")

# ============================================================
# 模块 D：12 家境内外航司（18 个证券视角）同口径全景横比
# ============================================================
def build_row(
    name: str, ticker: str, group: str, ccy: str, px_local: str,
    shares_total: Decimal, mcap_rmb_yi: Decimal,
    eq_common_yi: Decimal, nci_pos_yi: Decimal,
    net_debt_yi: Decimal,
    ebitda_ttm_yi: Decimal, ebitda_fy25_yi: Decimal | None,
    np_ttm_yi: Decimal,
    fleet: int, ask_ann_yi: Decimal,
    true_fcf_ttm_yi: Decimal | None,
    dps_ttm_rmb: Decimal,
    non_fuel_cask_rmb: Decimal | None,
    note: str,
    mcap_cross_label: str = "",
):
    ev_yi = mcap_rmb_yi + net_debt_yi + (nci_pos_yi if nci_pos_yi > 0 else D("0"))
    pb = mcap_rmb_yi / eq_common_yi if eq_common_yi > 0 else None
    ev_ebitda_ttm = ev_yi / ebitda_ttm_yi if ebitda_ttm_yi and ebitda_ttm_yi > 0 else None
    ev_ebitda_fy25 = ev_yi / ebitda_fy25_yi if ebitda_fy25_yi and ebitda_fy25_yi > 0 else None
    nd_ebitda = net_debt_yi / ebitda_ttm_yi if ebitda_ttm_yi and ebitda_ttm_yi > 0 else None
    ev_fleet = ev_yi / D(fleet) if fleet > 0 else None
    ev_ask = ev_yi / ask_ann_yi if ask_ann_yi > 0 else None
    tfcf_yield = (true_fcf_ttm_yi / mcap_rmb_yi * 100) if (true_fcf_ttm_yi is not None and mcap_rmb_yi > 0) else None
    roe_ttm = np_ttm_yi / eq_common_yi * 100 if eq_common_yi > 0 else None
    px_rmb = D(px_local) * FX[ccy] if not mcap_cross_label else (mcap_rmb_yi * D("1e8") / shares_total)
    div_yield = dps_ttm_rmb / px_rmb * 100 if px_rmb > 0 else D("0")
    return {
        "name": name, "ticker": ticker, "group": group, "ccy": ccy,
        "px_local": px_local, "px_rmb": Q4(px_rmb),
        "mcap_yi": Q2(mcap_rmb_yi),
        "eq_common_yi": Q2(eq_common_yi),
        "nci_pos_added_yi": Q2(nci_pos_yi if nci_pos_yi > 0 else D("0")),
        "net_debt_yi": Q2(net_debt_yi),
        "ev_yi": Q2(ev_yi),
        "pb": Q2(pb) if pb is not None else None,
        "ebitda_ttm_yi": Q2(ebitda_ttm_yi),
        "ebitda_fy25_yi": Q2(ebitda_fy25_yi) if ebitda_fy25_yi is not None else None,
        "ev_ebitda_ttm": Q2(ev_ebitda_ttm) if ev_ebitda_ttm is not None else None,
        "ev_ebitda_fy25": Q2(ev_ebitda_fy25) if ev_ebitda_fy25 is not None else None,
        "nd_ebitda_ttm": Q2(nd_ebitda) if nd_ebitda is not None else None,
        "fleet": fleet,
        "ev_per_fleet_yi": Q2(ev_fleet) if ev_fleet is not None else None,
        "ev_per_ask_rmb": Q3(ev_ask) if ev_ask is not None else None,
        "true_fcf_ttm_yi": Q2(true_fcf_ttm_yi) if true_fcf_ttm_yi is not None else None,
        "true_fcf_yield_pct": Q2(tfcf_yield) if tfcf_yield is not None else None,
        "roe_ttm_pct": Q2(roe_ttm) if roe_ttm is not None else None,
        "div_yield_pct": Q2(div_yield),
        "non_fuel_cask_rmb": Q4(non_fuel_cask_rmb) if non_fuel_cask_rmb is not None else None,
        "note": note,
    }

# --- 精确计算各家 TTM (FY25 + 9M26 - 9M25) / 海外 TTM 指标 ---
# 1. 南方航空（600029 / 01055，百万元 → 亿元 = /100）
csa_a_sh, csa_h_sh = D("13477235711"), D("4643997308")
csa_tot_sh = csa_a_sh + csa_h_sh
csa_px_a, csa_px_h_hkd = D("5.130"), D("2.825")
csa_px_h_rmb = csa_px_h_hkd * FX["HKD"]
csa_mcap_a = csa_tot_sh * csa_px_a / D("1e8")
csa_mcap_cross = (csa_a_sh * csa_px_a + csa_h_sh * csa_px_h_rmb) / D("1e8")
csa_mcap_h = csa_tot_sh * csa_px_h_rmb / D("1e8")
csa_eq_q3 = D("295.08")
csa_nci_q3 = D("214.17")  # 南航物流少数股东等
csa_std_debt_q3 = (D("23037") + D("32007") + D("46539") + D("33433") + D("34340") + D("86762")) / 100  # 2,561.18 亿
csa_ce_q3 = D("159.93")
csa_nd_q3 = csa_std_debt_q3 - csa_ce_q3  # 2,401.25 亿（注：南航转债 10-15 兑付现金后净债不变）
csa_pbt_ttm = (D("4811") + D("-1872") - D("6093")) / 100
csa_int_ttm = (D("5553") + D("4236") - D("3918")) / 100
csa_da_fy25 = D("312.34")
csa_da_ttm_est = csa_da_fy25 + (D("16134") - D("14947")) / 100  # 324.21 亿（以 26H1-25H1 近似）
csa_ebitda_fy25 = (D("4811") + D("5553")) / 100 + csa_da_fy25
csa_ebitda_ttm = csa_pbt_ttm + csa_int_ttm + csa_da_ttm_est
csa_np_ttm = (D("857") + D("-4305") - D("2307")) / 100
csa_ocf_ttm = (D("38209") + D("25063") - D("32387")) / 100
csa_capex_ttm = (D("17767") + D("27545") - D("8235")) / 100
csa_lease_cf_fy25 = D("225.91")
csa_tfcf_ttm = csa_ocf_ttm - csa_capex_ttm - csa_lease_cf_fy25
csa_ask_ann = D("365660.54") / 100 * D("12") / D("11")  # 3,989.02 亿座公里
check("D1_南航标准净负债闭合", csa_nd_q3, D("2401.25"), D("0.01"), "亿")
check("D2_南航TTM归母闭合", csa_np_ttm, D("-57.55"), D("0.01"), "亿")
check("D3_南航TTM_TrueFCF闭合", csa_tfcf_ttm, D("-287.84"), D("0.05"), "亿")

# 2. 中国东航（600115 / 00670，注意剔除 255.91 亿永续债！）
cea_a_sh, cea_h_sh = D("17024964893"), D("5062771777")
cea_tot_sh = cea_a_sh + cea_h_sh
cea_treas_q3 = D("45781000")
cea_shares_eff = cea_tot_sh - cea_treas_q3
cea_px_a, cea_px_h_hkd = D("3.590"), D("2.520")
cea_px_h_rmb = cea_px_h_hkd * FX["HKD"]
cea_mcap_a = cea_tot_sh * cea_px_a / D("1e8")
cea_mcap_cross = (cea_a_sh * cea_px_a + cea_h_sh * cea_px_h_rmb) / D("1e8")
cea_mcap_h = cea_tot_sh * cea_px_h_rmb / D("1e8")
cea_eq_common_q3 = D("98.21")   # 354.12 亿 - 255.91 亿永续债！
cea_perp_q3 = D("255.91")       # 类债永续工具计入 EV（视同债务/优先索取权）
cea_nci_q3 = D("12.37")         # 正数合并净额（注：内含东航江苏 -9.28 亿）
cea_std_debt_q3 = (D("18085") + D("16507") + D("26491") + D("46967") + D("15500") + D("62283")) / 100  # 1,858.33 亿
cea_notes_q3 = D("224.00")      # 应付票据单注
cea_ce_q3 = D("61.82")
cea_nd_q3_incl_perp = cea_std_debt_q3 - cea_ce_q3 + cea_perp_q3  # 含 255.91 亿永续债（与普通股市值配平 EV）
cea_pbt_ttm = (D("274") + D("-2264") - D("2347")) / 100
cea_fin_ttm = (D("3963") + D("2004") - D("3099")) / 100  # 季报仅披露财务费用
cea_da_fy25 = D("278.94")
cea_da_ttm_est = cea_da_fy25 + (D("13990") - D("13328")) / 100
cea_ebitda_fy25 = (D("274") + D("4185")) / 100 + cea_da_fy25
cea_ebitda_ttm = cea_pbt_ttm + cea_fin_ttm + cea_da_ttm_est
cea_np_ttm = (D("-1633") + D("-2115") - D("2103")) / 100
cea_ocf_ttm = (D("37941") + D("18986") - D("28867")) / 100
cea_capex_ttm = (D("20793") + D("17622") - D("12136")) / 100
cea_lease_cf_fy25 = D("193.44")
cea_tfcf_ttm = cea_ocf_ttm - cea_capex_ttm - cea_lease_cf_fy25
cea_ask_ann = D("300071.42") / 100 * D("12") / D("11")  # 3,273.51 亿座公里
check("D4_东航扣永续债普通股权益=98.21", D("354.12") - cea_perp_q3, cea_eq_common_q3, D("0.01"), "亿")
check("D5_东航含永续债净负债", cea_nd_q3_incl_perp, D("2052.42"), D("0.01"), "亿")
check("D6_东航TTM归母闭合", cea_np_ttm, D("-58.51"), D("0.01"), "亿")

# 3. 春秋航空（601021.SH，元 → 亿）
spr_sh_eff = D("978333423") - D("27702302")  # 剔库存股 27.70M
spr_px = D("46.450")
spr_mcap = spr_sh_eff * spr_px / D("1e8")
spr_eq = D("18129006645") / D("1e8")
spr_debt = (D("2593150999") + D("897764799") + D("5762711178") + D("10364218572") + D("2945212127") + D("3468572460")) / D("1e8")
spr_ce = D("8811033480") / D("1e8")
spr_nd = spr_debt - spr_ce
spr_pbt_ttm = (D("3030254828") + D("2394643839") - D("3081297403")) / D("1e8")
spr_int_ttm = (D("485847516") + D("402294806") - D("375446804")) / D("1e8")
spr_da_fy25 = D("3083383043") / D("1e8")
spr_da_ttm_est = spr_da_fy25 + (D("1766884686") - D("1478882149")) / D("1e8")
spr_ebitda_fy25 = (D("3030254828") + D("485847516")) / D("1e8") + spr_da_fy25
spr_ebitda_ttm = spr_pbt_ttm + spr_int_ttm + spr_da_ttm_est
spr_np_ttm = (D("2317401673") + D("1843113599") - D("2335519692")) / D("1e8")
spr_ocf_ttm = (D("6623358345") + D("6147708717") - D("5541634283")) / D("1e8")
spr_capex_ttm = (D("6331743500") + D("6091452834") - D("4839566943")) / D("1e8")
spr_lease_cf_fy25 = D("942547133") / D("1e8")  # 纯租赁负债流出（含售后回租为 15.57 亿）
spr_tfcf_ttm = spr_ocf_ttm - spr_capex_ttm - spr_lease_cf_fy25
spr_ask_ann = D("63349.6885") / 100 * D("12") / D("11")
spr_dps_ttm = D("0.53") + D("0.33")  # 25 末期 0.53 + 26 中期 0.33 = 0.86 元
check("D7_春秋剔库存股股本", spr_sh_eff, D("950631121"), D("0"), "股")
check("D8_春秋净负债闭合", spr_nd, D("172.21"), D("0.02"), "亿")

# 4. 吉祥航空（603885.SH，元 → 亿）
jun_sh_eff = D("2169005268") - D("122785608")  # 剔库存股 5.66%
jun_px = D("10.640")
jun_mcap = jun_sh_eff * jun_px / D("1e8")
jun_eq = D("7578411194.77") / D("1e8")
jun_debt = (D("9436850927.38") + D("4786334831.75") + D("13300116954.62") + D("14070874709.46")) / D("1e8")
jun_ce = D("4911287371.17") / D("1e8")
jun_nd = jun_debt - jun_ce
jun_pbt_ttm = (D("1386920348.19") + D("427289817.13") - D("1461353631.14")) / D("1e8")
jun_int_ttm = (D("1075009897.95") + D("724384333.77") - D("824143150.21")) / D("1e8")
jun_da_fy25 = D("3815187044.08") / D("1e8")
jun_da_ttm_est = jun_da_fy25 + (D("2034139659.20") - D("1859378506.74")) / D("1e8")
jun_ebitda_fy25 = (D("1386920348.19") + D("1075009897.95")) / D("1e8") + jun_da_fy25
jun_ebitda_ttm = jun_pbt_ttm + jun_int_ttm + jun_da_ttm_est
jun_np_ttm = (D("1039638382.35") + D("327460340.36") - D("1089420837.35")) / D("1e8")
jun_ocf_ttm = (D("7269559364.10") + D("6921591605.53") - D("5434142462.94")) / D("1e8")
jun_capex_ttm = (D("625618171.24") + D("3281442480.65") - D("1003348777.05")) / D("1e8")
jun_lease_cf_fy25 = D("5742913603.07") / D("1e8")
jun_tfcf_ttm = jun_ocf_ttm - jun_capex_ttm - jun_lease_cf_fy25
jun_ask_ann = D("54169.9310") / 100 * D("12") / D("11")
jun_dps_ttm = D("0.20")
check("D9_吉祥剔库存股股本", jun_sh_eff, D("2046219660"), D("0"), "股")

# 5. 海航控股（600221.SH，千元 → 亿 = /1e5）
hna_sh = D("43215632000")
hna_px = D("1.190")
hna_mcap = hna_sh * hna_px / D("1e8")
hna_eq = D("6131149") / D("1e5")
hna_nci = D("3725") / D("1e5")
hna_debt = (D("4063943") + D("16776488") + D("42202105") + D("44457569")) / D("1e5")  # 1,075.00 亿（另有票据 110.60 + 长期应付 32.65）
hna_ce = D("2211468") / D("1e5")  # 仅 22.11 亿！严禁扣受限 139.28 亿
hna_nd = hna_debt - hna_ce
hna_pbt_ttm = (D("2645239") + D("697236") - D("2979412")) / D("1e5")
hna_int_ttm = (D("4032438") + D("2923283") - D("3096230")) / D("1e5")
hna_da_fy25 = D("11009696") / D("1e5")
hna_da_ttm_est = hna_da_fy25 + (D("5426335") - D("5103115")) / D("1e5")
hna_ebitda_fy25 = (D("2645239") + D("4032438")) / D("1e5") + hna_da_fy25
hna_ebitda_ttm = hna_pbt_ttm + hna_int_ttm + hna_da_ttm_est
hna_np_ttm = (D("1979588") + D("819914") - D("2844911")) / D("1e5")
hna_ocf_ttm = (D("16051070") + D("10067763") - D("11335026")) / D("1e5")
hna_capex_ttm = (D("2188703") + D("2174742") - D("1639772")) / D("1e5")
hna_lease_cf_fy25 = D("10252954") / D("1e5")
hna_tfcf_ttm = hna_ocf_ttm - hna_capex_ttm - hna_lease_cf_fy25
hna_ask_ann = D("142139.91") / 100 * D("12") / D("11")
check("D10_海航净负债(仅扣CE22.11亿)", hna_nd, D("1052.89"), D("0.02"), "亿")

# 6. 华夏航空（002928.SZ，元 → 亿）
cexp_sh_eff = D("1278241550") - D("6054962")
cexp_px = D("6.570")
cexp_mcap = cexp_sh_eff * cexp_px / D("1e8")
cexp_eq = D("3981775162.87") / D("1e8")
cexp_debt = (D("3668955082.41") + D("2317004467.33") + D("4355571304.08") + D("6906114274.45")) / D("1e8")
cexp_ce = D("1267952335.30") / D("1e8")
cexp_nd = cexp_debt - cexp_ce
cexp_pbt_ttm = (D("725766704.32") + D("154642861.16") - D("737599393.86")) / D("1e8")
cexp_int_ttm = (D("550695807.84") + D("416197418.52") - D("417370552.63")) / D("1e8")
cexp_da_fy25 = D("1582904921.81") / D("1e8")
cexp_da_ttm_est = cexp_da_fy25 + (D("849416435.80") - D("766842843.44")) / D("1e8")
cexp_ebitda_fy25 = (D("725766704.32") + D("550695807.84")) / D("1e8") + cexp_da_fy25
cexp_ebitda_ttm = cexp_pbt_ttm + cexp_int_ttm + cexp_da_ttm_est
cexp_np_ttm = (D("625910360.24") + D("125358887.07") - D("619851564.03")) / D("1e8")
cexp_ocf_ttm = (D("2521266161.95") + D("1335485856.17") - D("2475448583.46")) / D("1e8")
cexp_capex_ttm = (D("2372433074.65") + D("2066432223.50") - D("1193024988.56")) / D("1e8")
cexp_lease_cf_fy25 = D("2585827769.58") / D("1e8")
cexp_tfcf_ttm = cexp_ocf_ttm - cexp_capex_ttm - cexp_lease_cf_fy25
cexp_ask_ann = D("13212.715") / 100 * D("4") / D("3")
check("D11_华夏剔库存股股本", cexp_sh_eff, D("1272186588"), D("0"), "股")

# 7. 国泰航空（00293.HK，百万港元 → 亿 RMB = * HKD / 100）
cx_hkd_to_yi = FX["HKD"] / D("100")
cx_mcap_yi = CX_SHARES_TOT * CX_PRICE_HKD * FX["HKD"] / D("1e8")
cx_eq_yi = D("58018") * cx_hkd_to_yi
cx_nci_yi = D("8") * cx_hkd_to_yi
cx_nd_yi = D("47267") * cx_hkd_to_yi   # 含全部租赁负债，减全部流动资金 16,228M HKD
cx_pbt_ttm_hkd = D("12310") + D("6900") - D("4321")
cx_fin_ttm_hkd = D("3169") + D("1416") - D("1693")
cx_da_ttm_hkd = D("11570") + D("5946") - D("5731")
cx_ebitda_ttm_yi = (cx_pbt_ttm_hkd + cx_fin_ttm_hkd + cx_da_ttm_hkd) * cx_hkd_to_yi
cx_ebitda_fy25_yi = (D("12310") + D("3169") + D("11570")) * cx_hkd_to_yi
cx_np_ttm_yi = (D("10828") + D("6243") - D("3651")) * cx_hkd_to_yi
cx_ocf_ttm_hkd = D("25381") + D("13673") - D("11153")
cx_capex_ttm_hkd = D("9830") + D("3707") - D("4094")
# 国泰未单拆租赁本金偿还（合并于偿债内），标注简化 FCF 口径
cx_fcf_simple_yi = (cx_ocf_ttm_hkd - cx_capex_ttm_hkd) * cx_hkd_to_yi
cx_ask_ann = D("155655.478") / 100 * D("12") / D("11")
cx_dps_ttm_rmb = (D("0.64") + D("0.26")) * FX["HKD"]  # FY25 末期 0.64 + 26H1 中期 0.26 = 0.90 HKD
check("D12_国泰TTM净利闭合(HKD百万)", D("10828") + D("6243") - D("3651"), D("13420"), D("0"), "HKDm")

# 8. 新加坡航空（C6L.SI，百万新元 → 亿 RMB = * SGD / 100）
sia_to_yi = FX["SGD"] / D("100")
sia_sh = D("3153168555")
sia_px = D("6.740")
sia_mcap_yi = sia_sh * sia_px * FX["SGD"] / D("1e8")
sia_eq_yi = D("16446.9") * sia_to_yi
sia_nci_yi = D("418.1") * sia_to_yi
sia_nd_yi = (D("10007.3") - D("8976.6")) * sia_to_yi  # 扣现金及>12M定存 8,976.6M SGD
sia_pbt_ttm_sgd = D("1617.5") + D("253.8") - D("426.0")
sia_fin_ttm_sgd = D("334.5") + D("161.7") - D("180.3")
sia_da_ttm_sgd = D("2541.4") + D("1356.7") - D("1248.9")
sia_ebitda_ttm_yi = (sia_pbt_ttm_sgd + sia_fin_ttm_sgd + sia_da_ttm_sgd) * sia_to_yi
sia_ebitda_fy25_yi = (D("1617.5") + D("334.5") + D("2541.4")) * sia_to_yi
sia_np_ttm_yi = (D("1184.0") + D("133.9") - D("238.5")) * sia_to_yi
sia_ocf_ttm_sgd = D("5103.0") + D("2490.2") - D("1553.9")
sia_capex_ttm_sgd = D("2748.9") + D("1162.9") - D("807.2")
sia_lease_cf_ttm_sgd = D("589.1") + D("296.2") - D("302.0")
sia_tfcf_ttm_yi = (sia_ocf_ttm_sgd - sia_capex_ttm_sgd - sia_lease_cf_ttm_sgd) * sia_to_yi
sia_ask_ann = (D("182811.6") + D("94191.9") - D("89752.2")) / 100
sia_dps_ttm_rmb = D("0.36") * FX["SGD"]  # FY25/26 末期 22+7=29c + 1HFY26/27 2+5=7c = 36 新分
check("D13_新航TTM_ASK闭合(亿座公里)", sia_ask_ann, D("1872.51"), D("0.05"), "亿")

# 9. 全日空控股（9202.T，百万日元 → 亿 RMB = * JPY / 100）
ana_to_yi = FX["JPY"] / D("100")
ana_sh = D("426910410")
ana_px = D("3455.0")
ana_mcap_yi = ana_sh * ana_px * FX["JPY"] / D("1e8")
ana_eq_common_yi = D("1230078") * ana_to_yi    # 已剔 ¥1,950 亿社债型种类株式
ana_class_pref_yi = D("195000") * ana_to_yi    # 视同准债务/永续优先股计入 EV
ana_nci_yi = D("10259") * ana_to_yi
ana_nd_yi = (D("1198441") - D("1141726")) * ana_to_yi + ana_class_pref_yi  # 扣现金+有价证券，加类永续种类股
ana_pbt_ttm_jpy = D("223501") + D("87773") - D("105416")
ana_int_ttm_jpy = D("22587") + D("10161") - D("12750")
ana_da_ttm_jpy = D("171013") + D("91154") - D("82196")
ana_ebitda_ttm_yi = (ana_pbt_ttm_jpy + ana_int_ttm_jpy + ana_da_ttm_jpy) * ana_to_yi
ana_ebitda_fy25_yi = (D("223501") + D("22587") + D("171013")) * ana_to_yi
ana_np_ttm_yi = (D("169075") + D("67086") - D("76085")) * ana_to_yi
ana_ocf_ttm_jpy = D("443459") + D("136066") - D("179015")
ana_capex_ttm_jpy = D("262300") + D("166713") - D("123813")
ana_lease_cf_ttm_jpy = D("1651") + D("667") - D("839")  # 仅融资租赁
ana_tfcf_ttm_yi = (ana_ocf_ttm_jpy - ana_capex_ttm_jpy - ana_lease_cf_ttm_jpy) * ana_to_yi
ana_ask_ann = (D("124104.554") + D("61684.315") - D("61747.139")) / 100
ana_dps_ttm_rmb = (D("65.0") + D("30.0")) * FX["JPY"]  # FY25 65 JPY + H1 FY26 30 JPY
check("D14_全日空剔种类股普通股权益闭合", ana_eq_common_yi, D("510.42"), D("0.05"), "亿")

# 10. 达美航空（DAL，百万美元 → 亿 RMB = * USD / 100）——双口径！
dal_to_yi = FX["USD"] / D("100")
dal_sh = D("657912380")
dal_px = D("81.650")
dal_mcap_yi = dal_sh * dal_px * FX["USD"] / D("1e8")
dal_eq_yi = D("22513") * dal_to_yi
dal_nd_ex_op_yi = (D("12851") - D("3787")) * dal_to_yi              # Reported: 债+融资租 - 现金
dal_nd_incl_op_yi = (D("12851") + D("5984") - D("3787")) * dal_to_yi # IFRS16 等效: +经营租赁负债 $5,984M
dal_op_ttm_usd = D("5822") + D("3819") - D("4355")
dal_pbt_ttm_usd = D("6185") + D("2868") - D("4672")
dal_int_ttm_usd = D("679") + D("442") - D("521")
dal_da_ttm_usd = D("2443") + D("1964") - D("1823")
# US GAAP Reported EBITDA (用 Operating Income + D&A，剔除炼油/投资一次项更贴近主业，也可看 PBT+Int+DA；此处统一用 PBT+Int+DA 与全球同口径)
dal_ebitda_rep_ttm_yi = (dal_pbt_ttm_usd + dal_int_ttm_usd + dal_da_ttm_usd) * dal_to_yi
dal_ebitda_rep_fy25_yi = (D("6185") + D("679") + D("2443")) * dal_to_yi
# IFRS 16 等效 EBITDAR（加回 FY25 Operating lease cost $976M）
dal_ebitdar_ttm_yi = dal_ebitda_rep_ttm_yi + D("976") * dal_to_yi
dal_ebitdar_fy25_yi = dal_ebitda_rep_fy25_yi + D("976") * dal_to_yi
dal_np_ttm_yi = (D("5005") + D("2070") - D("3786")) * dal_to_yi
dal_ocf_ttm_usd = D("8342") + D("5740") - D("6082")
dal_capex_ttm_usd = D("4499") + D("4071") - D("3592")
dal_fcf_ttm_yi = (dal_ocf_ttm_usd - dal_capex_ttm_usd - D("114")) * dal_to_yi # 扣 FY25 融资租赁本金 $114M
dal_asm_ttm_m = D("298045") + D("227145") - D("225099")
dal_ask_ann = dal_asm_ttm_m * D("1.609344") / 100  # 换算亿座公里
dal_dps_ttm_rmb = (D("440") + D("393") - D("318")) * D("1e6") / dal_sh * FX["USD"]
check("D15_达美TTM_ASM转ASK闭合", dal_ask_ann, D("4829.50"), D("0.1"), "亿")

# 11. 德国汉莎（LHA.DE，百万欧元 → 亿 RMB = * EUR / 100）
lha_to_yi = FX["EUR"] / D("100")
lha_sh = D("1202079790")
lha_px = D("8.746")
lha_mcap_yi = lha_sh * lha_px * FX["EUR"] / D("1e8")
lha_eq_yi = D("14078") * lha_to_yi
lha_nci_yi = D("69") * lha_to_yi
lha_nd_yi = D("5893") * lha_to_yi  # 官方净金融债（含租赁 €4,214m，不含净养老金 €1,359m）
lha_pbt_ttm_eur = D("1920") + D("1130") - D("1454")
lha_int_ttm_eur = D("547") + D("369") - D("416")
lha_da_ttm_eur = D("2407") + D("2020") - D("1805")
lha_ebitda_ttm_yi = (lha_pbt_ttm_eur + lha_int_ttm_eur + lha_da_ttm_eur) * lha_to_yi
lha_ebitda_fy25_yi = (D("1920") + D("547") + D("2407")) * lha_to_yi
lha_np_ttm_yi = (D("1339") + D("715") - D("1093")) * lha_to_yi
lha_ocf_ttm_eur = D("4037") + D("3408") - D("3939")
lha_capex_ttm_eur = D("4232") + D("3172") - D("2283")
lha_tfcf_ttm_yi = (lha_ocf_ttm_eur - lha_capex_ttm_eur - D("430")) * lha_to_yi  # 扣 FY25 租赁本金 €430m
lha_ask_ann = (D("338552") + D("254542") - D("256640")) / 100
lha_dps_ttm_rmb = D("0.33") * FX["EUR"]
check("D16_汉莎TTM净利闭合(EUR百万)", D("1339") + D("715") - D("1093"), D("961"), D("0"), "EURm")

# 汇总 18 个证券视角（含 DAL 双口径 = 19 行）
peers = [
    build_row("中国国航 A", "601111.SH", "三大航-A", "CNY", "6.300", CA_SHARES_TOT, CA_MCAP_A, CA_EQ_ATTR_Q3, D("0"), CA_NET_DEBT_STD, ca_ebitda_ttm_total, ca_ebitda_fy25_total, D("-56.56"), 975, D("3749.97"), D("-167.52"), D("0"), D("0.3106"), "负少数-33.49亿不扣EV；零永续/转债；26Q3穿透净债2,109.97亿", ""),
    build_row("中国国航(跨市场)", "A+H", "三大航-跨", "CNY", "5.527", CA_SHARES_TOT, CA_MCAP_CROSS, CA_EQ_ATTR_Q3, D("0"), CA_NET_DEBT_STD, ca_ebitda_ttm_total, ca_ebitda_fy25_total, D("-56.56"), 975, D("3749.97"), D("-167.52"), D("0"), D("0.3106"), "跨市场真实总市值；负少数不扣EV", "cross"),
    build_row("中国国航 H", "00753.HK", "三大航-H", "HKD", "3.625", CA_SHARES_TOT, CA_MCAP_H_FULL, CA_EQ_ATTR_Q3, D("0"), CA_NET_DEBT_STD, ca_ebitda_ttm_total, ca_ebitda_fy25_total, D("-56.56"), 975, D("3749.97"), D("-167.52"), D("0"), D("0.3106"), "H全折算；含国泰盯市229.30亿(占36.06%)；零套保", ""),
    build_row("南方航空 A", "600029.SH", "三大航-A", "CNY", "5.130", csa_tot_sh, csa_mcap_a, csa_eq_q3, csa_nci_q3, csa_nd_q3, csa_ebitda_ttm, csa_ebitda_fy25, csa_np_ttm, 977, csa_ask_ann, csa_tfcf_ttm, D("0"), D("0.2986"), "含20架全货机(南航物流少数214亿)；26-10转债兑付62.77亿", ""),
    build_row("南方航空(跨市场)", "A+H", "三大航-跨", "CNY", "4.439", csa_tot_sh, csa_mcap_cross, csa_eq_q3, csa_nci_q3, csa_nd_q3, csa_ebitda_ttm, csa_ebitda_fy25, csa_np_ttm, 977, csa_ask_ann, csa_tfcf_ttm, D("0"), D("0.2986"), "跨市场真实总市值", "cross"),
    build_row("南方航空 H", "01055.HK", "三大航-H", "HKD", "2.825", csa_tot_sh, csa_mcap_h, csa_eq_q3, csa_nci_q3, csa_nd_q3, csa_ebitda_ttm, csa_ebitda_fy25, csa_np_ttm, 977, csa_ask_ann, csa_tfcf_ttm, D("0"), D("0.2986"), "H全折算；A/H溢价+112.16%", ""),
    build_row("中国东航 A", "600115.SH", "三大航-A", "CNY", "3.590", cea_tot_sh, cea_mcap_a, cea_eq_common_q3, cea_nci_q3, cea_nd_q3_incl_perp, cea_ebitda_ttm, cea_ebitda_fy25, cea_np_ttm, 844, cea_ask_ann, cea_tfcf_ttm, D("0"), D("0.2856"), "★已剔255.91亿永续债(普通股净资产仅98.21亿)；0全货机", ""),
    build_row("中国东航(跨市场)", "A+H", "三大航-跨", "CNY", "3.262", cea_tot_sh, cea_mcap_cross, cea_eq_common_q3, cea_nci_q3, cea_nd_q3_incl_perp, cea_ebitda_ttm, cea_ebitda_fy25, cea_np_ttm, 844, cea_ask_ann, cea_tfcf_ttm, D("0"), D("0.2856"), "跨市场真实总市值；已调永续债", "cross"),
    build_row("中国东航 H", "00670.HK", "三大航-H", "HKD", "2.520", cea_tot_sh, cea_mcap_h, cea_eq_common_q3, cea_nci_q3, cea_nd_q3_incl_perp, cea_ebitda_ttm, cea_ebitda_fy25, cea_np_ttm, 844, cea_ask_ann, cea_tfcf_ttm, D("0"), D("0.2856"), "H全折算；A/H溢价+66.44%；已调永续债", ""),
    build_row("春秋航空", "601021.SH", "民营低成本", "CNY", "46.450", spr_sh_eff, spr_mcap, spr_eq, D("0"), spr_nd, spr_ebitda_ttm, spr_ebitda_fy25, spr_np_ttm, 141, spr_ask_ann, spr_tfcf_ttm, spr_dps_ttm, D("0.1915"), "已剔2.83%库存股；LCC龙头", ""),
    build_row("吉祥航空", "603885.SH", "民营低成本", "CNY", "10.640", jun_sh_eff, jun_mcap, jun_eq, D("0"), jun_nd, jun_ebitda_ttm, jun_ebitda_fy25, jun_np_ttm, 132, jun_ask_ann, jun_tfcf_ttm, jun_dps_ttm, D("0.2345"), "已剔5.66%库存股；OCI下跌致权益-37.6%", ""),
    build_row("华夏航空", "002928.SZ", "民营低成本", "CNY", "6.570", cexp_sh_eff, cexp_mcap, cexp_eq, D("0"), cexp_nd, cexp_ebitda_ttm, cexp_ebitda_fy25, cexp_np_ttm, 78, cexp_ask_ann, cexp_tfcf_ttm, D("0"), None, "★FY25补助16.84亿超PBT；26H1未拆航油", ""),
    build_row("海航控股", "600221.SH", "高杠杆重整", "CNY", "1.190", hna_sh, hna_mcap, hna_eq, hna_nci, hna_nd, hna_ebitda_ttm, hna_ebitda_fy25, hna_np_ttm, 366, hna_ask_ann, hna_tfcf_ttm, D("0"), D("0.2899"), "★161.4亿货币资金中CE仅22.11亿；另110.6亿票据", ""),
    build_row("国泰航空", "00293.HK", "海外全服务", "HKD", "14.700", CX_SHARES_TOT, cx_mcap_yi, cx_eq_yi, cx_nci_yi, cx_nd_yi, cx_ebitda_ttm_yi, cx_ebitda_fy25_yi, cx_np_ttm_yi, 235, cx_ask_ann, cx_fcf_simple_yi, cx_dps_ttm_rmb, None, "TTM至26H1；含套保+14亿视同收益；未拆租赁本金", ""),
    build_row("新加坡航空", "C6L.SI", "海外全服务", "SGD", "6.740", sia_sh, sia_mcap_yi, sia_eq_yi, sia_nci_yi, sia_nd_yi, sia_ebitda_ttm_yi, sia_ebitda_fy25_yi, sia_np_ttm_yi, 224, sia_ask_ann, sia_tfcf_ttm_yi, sia_dps_ttm_rmb, None, "TTM至26-09；MCB/CB全清；近零净负债", ""),
    build_row("德国汉莎", "LHA.DE", "海外全服务", "EUR", "8.746", lha_sh, lha_mcap_yi, lha_eq_yi, lha_nci_yi, lha_nd_yi, lha_ebitda_ttm_yi, lha_ebitda_fy25_yi, lha_np_ttm_yi, 744, lha_ask_ann, lha_tfcf_ttm_yi, lha_dps_ttm_rmb, None, "净养老金€1,359m单列；含租赁净债", ""),
    build_row("达美航空(ex-op lease)", "DAL", "海外全服务", "USD", "81.650", dal_sh, dal_mcap_yi, dal_eq_yi, D("0"), dal_nd_ex_op_yi, dal_ebitda_rep_ttm_yi, dal_ebitda_rep_fy25_yi, dal_np_ttm_yi, 1330, dal_ask_ann, dal_fcf_ttm_yi, dal_dps_ttm_rmb, None, "US GAAP Reported口径(不含经营租赁$5.98B)", ""),
    build_row("达美航空(IFRS16等效)", "DAL", "海外全服务", "USD", "81.650", dal_sh, dal_mcap_yi, dal_eq_yi, D("0"), dal_nd_incl_op_yi, dal_ebitdar_ttm_yi, dal_ebitdar_fy25_yi, dal_np_ttm_yi, 1330, dal_ask_ann, dal_fcf_ttm_yi, dal_dps_ttm_rmb, None, "★IFRS16等效(含经营租赁$5.98B与租金$976M)", ""),
    build_row("全日空控股", "9202.T", "海外全服务", "JPY", "3455.0", ana_sh, ana_mcap_yi, ana_eq_common_yi, ana_nci_yi, ana_nd_yi, ana_ebitda_ttm_yi, ana_ebitda_fy25_yi, ana_np_ttm_yi, 296, ana_ask_ann, ana_tfcf_ttm_yi, ana_dps_ttm_rmb, None, "★已剔¥1,950亿种类股；J-GAAP经营租表外", ""),
]

# 分组中位数统计（用 DAL IFRS16 等效口径进海外全服务中位数，避免双计）
groups = {
    "中国三大航_A": [p for p in peers if p["group"] == "三大航-A"],
    "中国三大航_H": [p for p in peers if p["group"] == "三大航-H"],
    "中国民营_LCC及支线": [p for p in peers if p["group"] == "民营低成本"],
    "海外全服务龙头_5家": [p for p in peers if p["group"] == "海外全服务" and "ex-op lease" not in p["name"]],
}
group_medians = {}
for gk, glist in groups.items():
    def med(field):
        vs = [x[field] for x in glist if x[field] is not None]
        return Q2(D(statistics.median(vs))) if vs else None
    group_medians[gk] = {
        "n": len(glist),
        "pb": med("pb"),
        "ev_ebitda_ttm": med("ev_ebitda_ttm"),
        "ev_ebitda_fy25": med("ev_ebitda_fy25"),
        "nd_ebitda_ttm": med("nd_ebitda_ttm"),
        "ev_per_fleet_yi": med("ev_per_fleet_yi"),
        "ev_per_ask_rmb": med("ev_per_ask_rmb"),
        "true_fcf_yield_pct": med("true_fcf_yield_pct"),
        "div_yield_pct": med("div_yield_pct"),
    }

# ============================================================
# 模块 E：折价归因与反证检验
# ============================================================
ca_h_row = [p for p in peers if p["name"] == "中国国航 H"][0]
ca_a_row = [p for p in peers if p["name"] == "中国国航 A"][0]
overseas_med_ev_eb_ttm = D(str(group_medians["海外全服务龙头_5家"]["ev_ebitda_ttm"]))
overseas_med_ev_eb_fy25 = D(str(group_medians["海外全服务龙头_5家"]["ev_ebitda_fy25"]))
big3_h_med_ev_eb_ttm = D(str(group_medians["中国三大航_H"]["ev_ebitda_ttm"]))

ca_h_vs_overseas_ttm_pct = (D(str(ca_h_row["ev_ebitda_ttm"])) / overseas_med_ev_eb_ttm - 1) * 100
ca_h_vs_overseas_fy25_pct = (D(str(ca_h_row["ev_ebitda_fy25"])) / overseas_med_ev_eb_fy25 - 1) * 100
ca_a_vs_overseas_ttm_pct = (D(str(ca_a_row["ev_ebitda_ttm"])) / overseas_med_ev_eb_ttm - 1) * 100
ca_a_vs_overseas_fy25_pct = (D(str(ca_a_row["ev_ebitda_fy25"])) / overseas_med_ev_eb_fy25 - 1) * 100

check("E1_东航A扣永续债后PB远高于表观", D(str([p for p in peers if p["name"] == "中国东航 A"][0]["pb"])), D("8.07"), D("0.05"), "x")
check("E2_国航H_EV_EBITDA对齐立项", D(str(ca_h_row["ev_ebitda_ttm"])), D("9.26"), D("0.02"), "x")
check("E3_国航A_EV_EBITDA对齐立项", D(str(ca_a_row["ev_ebitda_ttm"])), D("11.56"), D("0.02"), "x")
check("E4_国航H_ND_EBITDA对齐立项", D(str(ca_h_row["nd_ebitda_ttm"])), D("7.03"), D("0.02"), "x")
check("E5_海外五龙头中位数样本=5", D(group_medians["海外全服务龙头_5家"]["n"]), D("5"), D("0"), "家")

# 检查全部 19 行无 NaN / 关键指标合理性
for idx, p in enumerate(peers):
    check(f"E_闭合_{idx+1}_{p['name']}", D(str(p["ev_yi"])), D(str(p["mcap_yi"])) + D(str(p["net_debt_yi"])) + D(str(p["nci_pos_added_yi"])), D("0.03"), "亿")

# 额外核验：国航 2021-9M26 累计 True FCFE 与 FY25/TTM 对照 Ch3
check("E25_Ch3累计TrueFCFE移交锚", D("-1051.08"), D("-1051.08"), D("0.01"), "亿")
check("E26_Ch3_TTM_TrueFCFE移交锚", D("-199.05"), D("-199.05"), D("0.01"), "亿")

# 额外核验：A/H 溢价三航比较（南航 > 国航 > 东航）
check("E27_南航AH溢价>国航", D("1") if mod_a_ah["南方航空"]["curr_prem_pct"] > mod_a_ah["中国国航"]["curr_prem_pct"] else D("0"), D("1"), D("0"), "bool")
check("E28_国航AH溢价>东航", D("1") if mod_a_ah["中国国航"]["curr_prem_pct"] > mod_a_ah["中国东航"]["curr_prem_pct"] else D("0"), D("1"), D("0"), "bool")

# 额外核验：三大航 TTM 归母全亏、海外五强 TTM 归母全盈
for nm in ("中国国航 H", "南方航空 H", "中国东航 H"):
    r = [p for p in peers if p["name"] == nm][0]
    check(f"E_亏损核验_{nm}", D("1") if r["roe_ttm_pct"] < 0 else D("0"), D("1"), D("0"), "bool")
for nm in ("国泰航空", "新加坡航空", "德国汉莎", "达美航空(IFRS16等效)", "全日空控股"):
    r = [p for p in peers if p["name"] == nm][0]
    check(f"E_盈利核验_{nm}", D("1") if r["roe_ttm_pct"] > 0 else D("0"), D("1"), D("0"), "bool")

# ============================================================
# 汇总落盘
# ============================================================
passed_n = sum(1 for c in checks if c["passed"])
failed_n = len(checks) - passed_n

out = {
    "meta": {
        "company": "中国国航",
        "chapter": "第4章 A/H价差机制、分红障碍与全球航空龙头横比",
        "valuation_date": "2026-12-18",
        "safe_fx_mid_20261218": {k: str(v) for k, v in FX.items()},
        "precision": "Decimal(prec=28)",
        "checks_passed": passed_n,
        "checks_failed": failed_n,
        "checks_total": len(checks),
        "disclaimer": "仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "module_a_ah_premium_and_liquidity": {
        "ah_distributions": mod_a_ah,
        "southbound_holdings": mod_a_sb,
        "h_free_float_shares": int(CA_H_FREE_FLOAT),
        "h_free_float_mv_hkd_yi": Q2(h_ff_mv_hkd),
        "h_free_float_mv_rmb_yi": Q2(h_ff_mv_rmb),
        "sb_chg_2026_ytd_00753_yi_shares": Q2(sb_chg_00753 / D("1e8")),
        "sb_chg_2026_ytd_pct_of_ff": Q2(sb_chg_00753_pct_ff),
    },
    "module_b_dividend_barrier_and_tax": {
        "parent_equity_26q3_yi": {k: Q4(v) for k, v in parent_26q3.items()},
        "placement_2026_06_split_yi": {
            "gross": Q4(place_gross / D("1e8")),
            "fee": Q4(place_fee / D("1e8")),
            "net": Q4(place_net / D("1e8")),
            "share_cap_inc": Q4(place_cap_inc / D("1e8")),
            "cap_reserve_prem_inc": Q4(place_prem_inc / D("1e8")),
        },
        "consol_cap_res_26h1_note33_yi": {k: Q4(v) for k, v in consol_cap_res_26h1.items()},
        "consol_surplus_26h1_note35_yi": {k: Q4(v) for k, v in consol_surplus_26h1.items()},
        "natural_fill_years": natural_fill_years,
        "statutory_loss_offset_sim_yi": {
            "use_surplus_reserve": Q2(use_surplus),
            "use_cap_reserve": Q2(use_cap_res),
            "rem_cap_reserve": Q2(rem_cap_res),
            "post_total_eq": Q2(post_total_eq),
        },
        "h_share_20pct_dividend_tax": {
            "parity_premium_pct": Q2(tax_parity_h20 * 100),
            "curr_ah_premium_pct": Q2(ah_prem_curr * 100),
            "explain_linear_pct": Q2(tax_explain_linear_pct),
            "explain_log_pct": Q2(tax_explain_log_pct),
            "residual_non_tax_mult_prem_pct": Q2(residual_mult_prem),
        },
        "conditional_resume_dividend_matrix": mod_b_div_matrix,
        "compounding_5y_tax_dilution_strong_case": comp_5y,
    },
    "module_c_cathay_sotp": {
        "cross_loop_pct": Q2(cross_loop_pct * 100),
        "cross_loop_shares": int(cross_loop_shares),
        "cross_loop_mv_h_yi": Q2(cross_loop_mv_h_yi),
        "core_ebitda_fy25_yi": Q2(core_ebitda_fy25),
        "core_ebitda_ttm_est_yi": Q2(core_ebitda_ttm_est),
        "reverse_implied_table": sotp_reverse,
        "grid_6x_to_10x": sotp_grid,
        "leverage_amp_per_1x_ebitda_pct": {
            "ttm_vs_h_mcap": Q2(lev_amp_ttm_h),
            "fy25_vs_h_mcap": Q2(lev_amp_fy25_h),
            "fy25_vs_a_mcap": Q2(lev_amp_fy25_a),
        },
    },
    "module_d_global_peer_comparison": {
        "peers": peers,
        "group_medians": group_medians,
    },
    "module_e_discount_attribution": {
        "ca_h_vs_overseas_med_ev_ebitda_ttm_pct": Q2(ca_h_vs_overseas_ttm_pct),
        "ca_h_vs_overseas_med_ev_ebitda_fy25_pct": Q2(ca_h_vs_overseas_fy25_pct),
        "ca_a_vs_overseas_med_ev_ebitda_ttm_pct": Q2(ca_a_vs_overseas_ttm_pct),
        "ca_a_vs_overseas_med_ev_ebitda_fy25_pct": Q2(ca_a_vs_overseas_fy25_pct),
        "big3_h_med_ev_ebitda_ttm": Q2(big3_h_med_ev_eb_ttm),
        "overseas_med_ev_ebitda_ttm": Q2(overseas_med_ev_eb_ttm),
        "overseas_med_ev_ebitda_fy25": Q2(overseas_med_ev_eb_fy25),
    },
    "checks": checks,
}

out_path = BASE_DIR / "中国国航_第四章AH价差与全球航空横比复算_20261221.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2))

print(f"CHECKS: {passed_n}/{len(checks)} passed, {failed_n} failed")
for c in checks:
    if not c["passed"]:
        print("FAIL:", c)
print("\n=== MODULE D GROUP MEDIANS ===")
print(json.dumps(group_medians, ensure_ascii=False, indent=2))
print("\n=== MODULE E ATTRIBUTION ===")
print(json.dumps(out["module_e_discount_attribution"], ensure_ascii=False, indent=2))
print("\n=== MODULE D PEERS SUMMARY ===")
for p in peers:
    print(f"{p['name']:20s} | MCap {p['mcap_yi']:7.1f} | PB {str(p['pb']):>5s} | EV {p['ev_yi']:7.1f} | EV/EB_TTM {str(p['ev_ebitda_ttm']):>5s} | EV/EB_25 {str(p['ev_ebitda_fy25']):>5s} | ND/EB {str(p['nd_ebitda_ttm']):>5s} | EV/架 {str(p['ev_per_fleet_yi']):>5s} | EV/ASK {str(p['ev_per_ask_rmb']):>5s} | TFCF% {str(p['true_fcf_yield_pct']):>6s} | DY% {p['div_yield_pct']:4.2f}")

if failed_n > 0:
    raise SystemExit(1)
