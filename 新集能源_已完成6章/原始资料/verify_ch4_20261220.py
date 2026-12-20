# -*- coding: utf-8 -*-
"""新集能源（601918.SH）第四章：估值体系、现价反推与三栖同业穿透横比 Decimal(28) 复算校验脚本（全量审计修订版）"""
from __future__ import annotations
import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

ROOT = Path(__file__).resolve().parent
SETUP_JSON = ROOT / "新集能源_立项复算_20261220.json"
CH1_JSON = ROOT / "新集能源_第一章业务全景与五矿成本基因复算_20261220.json"
CH2_JSON = ROOT / "新集能源_第二章煤电一体化真实ROIC与外购煤复算_20261220.json"
CH3_JSON = ROOT / "新集能源_第三章资产负债表排雷与真实FCFE复算_20261220.json"
KLINE_CACHE = ROOT / "601918_日线2016_20261218.json"
OUT_JSON = ROOT / "新集能源_第四章估值体系现价反推与三栖同业横比复算_20261220.json"

def D(x) -> Decimal:
    return Decimal(str(x))

def r2(x: Decimal) -> str:
    return str(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def r4(x: Decimal) -> str:
    return str(x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))

assertions = []
def check(name: str, cond: bool, detail: str = ""):
    assertions.append({"name": name, "passed": bool(cond), "detail": detail})
    if not cond:
        print(f"[FAIL] {name}: {detail}")

def percentile_le(vals: list[Decimal], target: Decimal) -> Decimal:
    cnt = sum(1 for v in vals if v <= target)
    return (D(cnt) / D(len(vals))) * D("100")

def quantile_sorted(svals: list[Decimal], q: Decimal) -> Decimal:
    pos = q * D(len(svals) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(svals) - 1)
    frac = pos - D(lo)
    return svals[lo] + (svals[hi] - svals[lo]) * frac

def median_dec(vals: list[Decimal]) -> Decimal:
    s = sorted(vals)
    return quantile_sorted(s, D("0.5"))

def run_ols(points: list[tuple[str, Decimal, Decimal]]) -> dict:
    xs = [p[1] for p in points]
    ys = [p[2] for p in points]
    n = D(len(xs))
    xm = sum(xs) / n
    ym = sum(ys) / n
    cov = sum((x - xm) * (y - ym) for x, y in zip(xs, ys))
    varx = sum((x - xm) ** 2 for x in xs)
    slope = cov / varx
    intercept = ym - slope * xm
    sst = sum((y - ym) ** 2 for y in ys)
    ssr = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys))
    r2_val = D("1") - (ssr / sst)
    return {
        "n": len(points),
        "sample": [p[0] for p in points],
        "intercept": intercept,
        "slope": slope,
        "r2": r2_val,
    }

# Load baselines
setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
ch1 = json.loads(CH1_JSON.read_text(encoding="utf-8"))
ch2 = json.loads(CH2_JSON.read_text(encoding="utf-8"))
ch3 = json.loads(CH3_JSON.read_text(encoding="utf-8"))
kline_data = json.loads(KLINE_CACHE.read_text(encoding="utf-8"))

# ==============================================================================
# 1. Xinji Energy frozen anchors (2026-12-18) — FIX EBITDA double-count & ROE consistency
# ==============================================================================
price = D("10.56")
shares = D("2590541800")
mc = (price * shares) / D("1e8")
bv_26q3 = D("184.0765")
minority_26q3 = D("27.3113")
bvps_26q3 = (bv_26q3 * D("1e8")) / shares
pb_26q3 = mc / bv_26q3

np_ttm_book = D(setup["financials_yi"]["TTM_26Q3"]["np_parent"])      # 24.0678
np_ttm_kfe = D(setup["financials_yi"]["TTM_26Q3"]["np_kfe"])          # 24.1895
np_ttm_true = D("18.3306")  # Ch3: 24.0678 - 5.7372 (FY25 subsidence+water net diff @25% tax)

pe_ttm_book = mc / np_ttm_book
pe_ttm_kfe = mc / np_ttm_kfe
pe_ttm_true = mc / np_ttm_true

roe_ttm_book = (np_ttm_book / bv_26q3) * D("100")  # 13.07% (unified!)
roe_ttm_true = (np_ttm_true / bv_26q3) * D("100")  # 9.96%

# Enterprise value layers
cash_book_26q3 = D("35.2585")
free_cash_26q3 = D("19.6971")
total_debt_26q3 = D("256.7023")
net_debt_book = total_debt_26q3 - cash_book_26q3
net_debt_true = total_debt_26q3 - free_cash_26q3
ev_book = mc + minority_26q3 + net_debt_book
ev_true = mc + minority_26q3 + net_debt_true

excess_eng_payables_26q3 = D("36.4700")
ev_full_eng = ev_true + excess_eng_payables_26q3

# TTM EBITDA — FIX: da_26h1 (10.7800) ALREADY INCLUDES 26H1 LT deferred amort (0.6266)!
ebt_ttm = D(setup["financials_yi"]["TTM_26Q3"]["ebt"])               # 34.5332
int_exp_ttm = D(setup["financials_yi"]["TTM_26Q3"]["int_exp"])       # 5.3162
da_26h1 = D(setup["balance_sheet_penetration_yi"]["da_26h1"])        # 10.7800
da_25h1 = D(setup["balance_sheet_penetration_yi"]["da_25h1"])        # 8.9522
da_fy25 = D("15.3136") + D("0.5071") + D("0.4922") + D("1.2696")     # 17.5825 (25AR p.144)

# Primary proxy: 26H1 D&A * 2 (reflects post-transfer run-rate without double-counting LT def amort)
da_ttm_26h1x2 = da_26h1 * D("2")                                     # 21.5600
ebitda_ttm_primary = ebt_ttm + int_exp_ttm + da_ttm_26h1x2           # 61.4094

# Cross-check proxy: 25H2 + 26H1 actual D&A (before 26Q3 transfer step-up)
da_ttm_25h2_26h1 = da_fy25 + da_26h1 - da_25h1                       # 19.4103
ebitda_ttm_25h2_26h1 = ebt_ttm + int_exp_ttm + da_ttm_25h2_26h1      # 59.2597

# TTM simple FCF (OCF - Capex)
ocf_ttm = D(setup["financials_yi"]["TTM_26Q3"]["ocf"])               # 44.8655
capex_ttm = D(setup["financials_yi"]["TTM_26Q3"]["capex"])           # 55.6572
fcf_simple_ttm = ocf_ttm - capex_ttm                                 # -10.7917
fcf_yield_ttm = (fcf_simple_ttm / mc) * D("100")                     # -3.94%

# Xinji dividend yields (3 clear bases)
div_fy25_dps = D("0.17")        # 0.05 special (2026-02-05 ex) + 0.12 final (2026-08-07 ex)
div_reg_dps = D("0.22")         # 0.12 final + 0.10 26Q3 interim (recurring baseline)
div_ltm12m_dps = D("0.27")      # all declared/passed in 12M to 2026-12-18 (0.05 + 0.12 + 0.10)
div_fy25_yield = (div_fy25_dps / price) * D("100")
div_reg_yield = (div_reg_dps / price) * D("100")
div_ltm12m_yield = (div_ltm12m_dps / price) * D("100")

# Core Xinji assertions
check("xj_mc_yi", abs(mc - D("273.5612")) < D("0.001"), f"mc={r4(mc)}")
check("xj_pb_26q3", abs(pb_26q3 - D("1.4861")) < D("0.001"), f"pb={r4(pb_26q3)}")
check("xj_pe_ttm_book", abs(pe_ttm_book - D("11.37")) < D("0.01"), f"pe_book={r2(pe_ttm_book)}")
check("xj_pe_ttm_true", abs(pe_ttm_true - D("14.92")) < D("0.01"), f"pe_true={r2(pe_ttm_true)}")
check("xj_roe_ttm_book_1307", r2(roe_ttm_book) == "13.07", f"roe_book={r2(roe_ttm_book)}")
check("xj_roe_ttm_true_996", r2(roe_ttm_true) == "9.96", f"roe_true={r2(roe_ttm_true)}")
check("xj_ev_book", abs(ev_book - D("522.3163")) < D("0.01"), f"ev_book={r4(ev_book)}")
check("xj_ev_true", abs(ev_true - D("537.8777")) < D("0.01"), f"ev_true={r4(ev_true)}")
check("xj_ev_full_eng", abs(ev_full_eng - D("574.3477")) < D("0.01"), f"ev_full={r4(ev_full_eng)}")
check("xj_ebitda_no_double_count", abs(ebitda_ttm_primary - D("61.41")) < D("0.02"), f"ebitda={r2(ebitda_ttm_primary)}")
check("xj_ev_true_ebitda_876", abs(ev_true / ebitda_ttm_primary - D("8.76")) < D("0.02"), f"x={r2(ev_true/ebitda_ttm_primary)}")
check("xj_ev_full_ebitda_935", abs(ev_full_eng / ebitda_ttm_primary - D("9.35")) < D("0.02"), f"x={r2(ev_full_eng/ebitda_ttm_primary)}")
check("xj_div_12m_256", r2(div_ltm12m_yield) == "2.56", f"div12m={r2(div_ltm12m_yield)}%")
check("xj_fcf_yield_neg", r2(fcf_yield_ttm) == "-3.94", f"fcf_y={r2(fcf_yield_ttm)}%")

# ==============================================================================
# 2. Three-habitat 11 peers matrix (2026-12-18 closing prices & CFETS HKD/CNY=0.85591)
# ==============================================================================
fx_hkd_cny = D("0.85591")

# A+H mixed market caps at 2026-12-18
# China Shenhua (601088 / 01088.HK): total 21,866,434,304 (A 18,311,952,304 + H 3,554,482,000 incl. 177M new H in 2026)
sh_mc_a_same = (D("21866434304") * D("50.99")) / D("1e8")
sh_mc_ah = (D("18311952304") * D("50.99") + D("3554482000") * D("41.04") * fx_hkd_cny) / D("1e8")
# China Coal Energy (601898 / 01898.HK): total 13,258,663,400 (A 9,152,000,400 + H 4,106,663,000)
zm_mc_a_same = (D("13258663400") * D("14.08")) / D("1e8")
zm_mc_ah = (D("9152000400") * D("14.08") + D("4106663000") * D("10.51") * fx_hkd_cny) / D("1e8")
# Huaneng Power (600011 / 00902.HK): total 15,698,093,359 (A 10,997,709,919 + H 4,700,383,440)
hn_mc_a_same = (D("15698093359") * D("7.51")) / D("1e8")
hn_mc_ah = (D("10997709919") * D("7.51") + D("4700383440") * D("6.155") * fx_hkd_cny) / D("1e8")

check("sh_mc_a_matches_api", abs(sh_mc_a_same - D("11149.69")) < D("0.1"), f"sh_a={r2(sh_mc_a_same)}")
check("zm_mc_a_matches_api", abs(zm_mc_a_same - D("1866.82")) < D("0.1"), f"zm_a={r2(zm_mc_a_same)}")
check("hn_mc_a_matches_api", abs(hn_mc_a_same - D("1178.93")) < D("0.1"), f"hn_a={r2(hn_mc_a_same)}")

# Zhongmei finance-co deposit penetration (26Q3 BS + 26H1 restricted cash note)
zm_cash_book = D("973.38")
zm_restricted_26h1 = D("119.91")  # 26H1 note: incl. 47.83 PBOC reserve + 72.08 mine fund/margins
zm_free_cash = zm_cash_book - zm_restricted_26h1   # 853.47
zm_debt5 = D("745.16")            # st 3.63 + curr_ncl 141.21 + lt 495.48 + bonds 97.91 + lease 6.93
zm_other_cl_deposits = D("405.99") # 26Q3 other_current_liab (mostly finance-co member deposits + minor VAT/tax)
zm_net_debt_book = zm_debt5 - zm_cash_book                              # -228.22 (apparent)
zm_net_debt_pen = (zm_debt5 + zm_other_cl_deposits) - zm_free_cash      # +297.68 (penetrated!)
zm_minority = D("407.09")

# Diantou Energy (002128) 26Q3 EV calculation (no longer N/A!)
dt_cash = D("77.32")
dt_debt5 = D("6.65") + D("28.37") + D("100.02") + D("1.07")  # 136.11
dt_minority = D("68.71")
dt_net_debt = dt_debt5 - dt_cash                             # 58.79
dt_ev = D("819.45") + dt_minority + dt_net_debt              # 946.95

# Huaneng perpetual coupon fixed to FY25 actual (27.73 yi, 2025AR)
hn_np_book = D("73.91")
hn_perp_coupon_fy25 = D("27.73")
hn_np_common = hn_np_book - hn_perp_coupon_fy25              # 46.18
hn_debt_ratio_book = (D("4065.76") / D("6224.20")) * D("100")          # 65.32%
hn_debt_ratio_adj = ((D("4065.76") + D("774.49")) / D("6224.20")) * D("100")  # 77.76%
# Zheneng 26Q3 debt ratio
zn_debt_ratio = (D("712.72") / D("1569.20")) * D("100")                # 45.42%
# Shenhua 26Q3 debt ratio (fixed from pre-merger 25.8%)
sh_debt_ratio_26q3 = (D("3736.46") / D("9151.40")) * D("100")          # 40.83%

peers_spec = [
    {
        "code": "601918", "name": "新集能源", "group": "煤电一体化",
        "source": "已核原件(第1-3章)",
        "close_1218": "10.56", "mc_a_yi": mc, "mc_ah_yi": mc,
        "bv_book_yi": bv_26q3, "perp_debt_yi": D("0"), "bv_true_yi": bv_26q3,
        "np_ttm_common_yi": np_ttm_book, "np_ttm_true_adj_yi": np_ttm_true,
        "ev_a_yi": ev_true, "ev_ah_yi": ev_true,
        "debt_ratio_pct": "63.18", "debt_ratio_note": "零永续债",
        "dps_fy25": D("0.17"), "dps_ltm": D("0.27"),
        "fcf_simple_ttm_yi": fcf_simple_ttm,
        "reserves_yit": D("14.4688"), "reserves_note": "在产五矿可采(含杨村18.31亿t)",
        "cap_want": D("2350"), "cap_note": "核定产能(FY25商品煤1975.82万t)",
        "pe_api": "11.37", "pb_api": "1.49",
    },
    {
        "code": "601088", "name": "中国神华", "group": "煤电运龙头",
        "source": "复用华阳仓+26Q3报表校准",
        "close_1218": "50.99", "mc_a_yi": sh_mc_a_same, "mc_ah_yi": sh_mc_ah,
        "bv_book_yi": D("4445.69"), "perp_debt_yi": D("0"), "bv_true_yi": D("4445.69"),
        "np_ttm_common_yi": D("592.04"), "np_ttm_true_adj_yi": None,
        "ev_a_yi": sh_mc_a_same + D("1442.41"), "ev_ah_yi": sh_mc_ah + D("1442.41"),
        "debt_ratio_pct": r2(sh_debt_ratio_26q3), "debt_ratio_note": "26Q3并表后(原稿25.8%为重组前)",
        "dps_fy25": D("2.01"), "dps_ltm": D("2.01"),
        "fcf_simple_ttm_yi": D("924.44") - D("555.32"),
        "reserves_yit": D("173.1"), "reserves_note": "中国标准可采(25AR)",
        "cap_want": D("33210"), "cap_note": "FY25商品煤产量",
        "pe_api": "20.47", "pb_api": "2.51",
    },
    {
        "code": "601225", "name": "陕西煤业", "group": "动力煤龙头",
        "source": "复用华阳仓已核+12/18市值",
        "close_1218": "29.44", "mc_a_yi": D("2854.21"), "mc_ah_yi": D("2854.21"),
        "bv_book_yi": D("1074.54"), "perp_debt_yi": D("0"), "bv_true_yi": D("1074.54"),
        "np_ttm_common_yi": D("211.17"), "np_ttm_true_adj_yi": None,
        "ev_a_yi": D("3137.47"), "ev_ah_yi": D("3137.47"),
        "debt_ratio_pct": "37.00", "debt_ratio_note": "零永续债",
        "dps_fy25": D("0.948"), "dps_ltm": D("0.967"),
        "fcf_simple_ttm_yi": (D("352.6927") + D("409.2335") - D("277.2420")) - (D("170.5964") + D("112.2886") - D("98.9399")),
        "reserves_yit": D("115.11"), "reserves_note": "可采储量(25AR)",
        "cap_want": D("16400"), "cap_note": "核定产能(FY25原煤17489万t)",
        "pe_api": "13.52", "pb_api": "2.67",
    },
    {
        "code": "601898", "name": "中煤能源", "group": "煤电一体化",
        "source": "26Q3报表+26H1附注穿透",
        "close_1218": "14.08", "mc_a_yi": zm_mc_a_same, "mc_ah_yi": zm_mc_ah,
        "bv_book_yi": D("1684.33"), "perp_debt_yi": D("0"), "bv_true_yi": D("1684.33"),
        "np_ttm_common_yi": D("181.48"), "np_ttm_true_adj_yi": None,
        "ev_a_yi": zm_mc_a_same + zm_minority + zm_net_debt_pen,
        "ev_ah_yi": zm_mc_ah + zm_minority + zm_net_debt_pen,
        "debt_ratio_pct": "46.52", "debt_ratio_note": "含财务公司吸存405.99亿(其他流动负债)",
        "dps_fy25": D("0.383"), "dps_ltm": D("0.401"),  # 25末0.217 + 26H1中期0.184 (2026-10-20除权)
        "fcf_simple_ttm_yi": D("312.49") - D("170.27"),
        "reserves_yit": D("129.05"), "reserves_note": "可采储量(25AR)",
        "cap_want": D("13510"), "cap_note": "FY25自产商品煤产量",
        "pe_api": "10.29", "pb_api": "1.11",
    },
    {
        "code": "002128", "name": "电投能源", "group": "煤电铝一体化",
        "source": "26Q3报表+重组公告快照",
        "close_1218": "26.21", "mc_a_yi": D("819.45"), "mc_ah_yi": D("819.45"),
        "bv_book_yi": D("552.02"), "perp_debt_yi": D("0"), "bv_true_yi": D("552.02"),
        "np_ttm_common_yi": D("77.52"), "np_ttm_true_adj_yi": None,
        "ev_a_yi": dt_ev, "ev_ah_yi": dt_ev,
        "debt_ratio_pct": "27.94", "debt_ratio_note": "重组白音华后现金大增(不含受限拆解)",
        "dps_fy25": D("1.00"), "dps_ltm": D("1.00"),
        "fcf_simple_ttm_yi": D("125.34") - D("42.88"),
        "reserves_yit": D("24.17"), "reserves_note": "保有储量(25YE，另含电解铝)",
        "cap_want": D("6300"), "cap_note": "重组后核定产能(含白音华1500万t)",
        "pe_api": "10.57", "pb_api": "1.48",
    },
    {
        "code": "600985", "name": "淮北矿业", "group": "两淮同区煤企",
        "source": "复用华阳仓已核+12/18市值",
        "close_1218": "14.40", "mc_a_yi": D("387.83"), "mc_ah_yi": D("387.83"),
        "bv_book_yi": D("432.45"), "perp_debt_yi": D("0"), "bv_true_yi": D("432.45"),
        "np_ttm_common_yi": D("25.82"), "np_ttm_true_adj_yi": None,
        "ev_a_yi": D("527.29"), "ev_ah_yi": D("527.29"),
        "debt_ratio_pct": "47.00", "debt_ratio_note": "零永续债",
        "dps_fy25": D("0.25"), "dps_ltm": D("0.35"),  # FY25=0.25! LTM incl. 26Q1-3 interim 0.10
        "fcf_simple_ttm_yi": (D("54.2770") + D("57.7859") - D("38.5642")) - (D("73.4570") + D("45.8900") - D("46.7847")),
        "reserves_yit": D("20.072"), "reserves_note": "保有/可采口径(25AR)",
        "cap_want": D("1738.38"), "cap_note": "FY25洗精煤/商品煤(含化工)",
        "pe_api": "15.02", "pb_api": "0.90",
    },
    {
        "code": "600348", "name": "华阳股份", "group": "高瓦斯煤炭",
        "source": "复用华阳仓已核+12/18市值",
        "close_1218": "8.38", "mc_a_yi": D("302.31"), "mc_ah_yi": D("302.31"),
        "bv_book_yi": D("381.44"), "perp_debt_yi": D("95.00"), "bv_true_yi": D("281.66"), # 26Q3 book=381.44 (incl 99.76 perp); PF after 5 yi call -> 281.66 common
        "np_ttm_common_yi": D("20.45"), "np_ttm_true_adj_yi": None,
        "ev_a_yi": D("636.25"), "ev_ah_yi": D("636.25"),
        "debt_ratio_pct": "56.00", "debt_ratio_note": "表观未含备考95亿永续债",
        "dps_fy25": D("0.237"), "dps_ltm": D("0.237"),
        "fcf_simple_ttm_yi": (D("31.7919") + D("27.8476") - D("7.1475")) - (D("61.3483") + D("35.2116") - D("31.8807")),
        "reserves_yit": D("29.33"), "reserves_note": "保有/评估可采口径",
        "cap_want": D("4590"), "cap_note": "核定产能(FY25原煤4161万t)",
        "pe_api": "13.37", "pb_api": "1.07",
    },
    {
        "code": "600546", "name": "山煤国际", "group": "山西动力煤",
        "source": "复用华阳仓已核+12/18市值",
        "close_1218": "11.37", "mc_a_yi": D("225.41"), "mc_ah_yi": D("225.41"),
        "bv_book_yi": D("171.43"), "perp_debt_yi": D("0"), "bv_true_yi": D("171.43"),
        "np_ttm_common_yi": D("16.46"), "np_ttm_true_adj_yi": None,
        "ev_a_yi": D("278.86"), "ev_ah_yi": D("278.86"),
        "debt_ratio_pct": "49.00", "debt_ratio_note": "零永续债",
        "dps_fy25": D("0.355"), "dps_ltm": D("0.355"),
        "fcf_simple_ttm_yi": (D("33.5577") + D("35.0323") - D("22.1944")) - (D("12.1849") + D("8.0705") - D("8.1132")),
        "reserves_yit": D("6.919"), "reserves_note": "保有/可采口径(25AR，偏低)",
        "cap_want": D("3509"), "cap_note": "FY25原煤产量",
        "pe_api": "13.70", "pb_api": "1.31",
    },
    {
        "code": "000543", "name": "皖能电力", "group": "安徽区域火电",
        "source": "26Q3报表+公开25AR",
        "close_1218": "7.56", "mc_a_yi": D("171.37"), "mc_ah_yi": D("171.37"),
        "bv_book_yi": D("175.46"), "perp_debt_yi": D("0"), "bv_true_yi": D("175.46"),
        "np_ttm_common_yi": D("12.50"), "np_ttm_true_adj_yi": None,
        "ev_a_yi": D("731.67"), "ev_ah_yi": D("731.67"),
        "debt_ratio_pct": "64.00", "debt_ratio_note": "零永续债",
        "dps_fy25": D("0.379"), "dps_ltm": D("0.379"),
        "fcf_simple_ttm_yi": D("38.32") - D("27.32"),
        "reserves_yit": None, "reserves_note": "纯火电", "cap_want": None, "cap_note": "纯火电",
        "pe_api": "13.70", "pb_api": "0.98",
    },
    {
        "code": "600011", "name": "华能国际", "group": "全国火电龙头",
        "source": "26Q3报表+25AR永续息实绩",
        "close_1218": "7.51", "mc_a_yi": hn_mc_a_same, "mc_ah_yi": hn_mc_ah,
        "bv_book_yi": D("1434.66"), "perp_debt_yi": D("774.49"), "bv_true_yi": D("1434.66") - D("774.49"),
        "np_ttm_common_yi": hn_np_common, "np_ttm_true_adj_yi": None,
        "ev_a_yi": hn_mc_a_same + D("723.79") + D("2936.52") + D("774.49"),
        "ev_ah_yi": hn_mc_ah + D("723.79") + D("2936.52") + D("774.49"),
        "debt_ratio_pct": r2(hn_debt_ratio_book), "debt_ratio_note": f"还原永续债后{r2(hn_debt_ratio_adj)}%",
        "dps_fy25": D("0.40"), "dps_ltm": D("0.40"),
        "fcf_simple_ttm_yi": D("556.46") - D("533.18"),
        "reserves_yit": None, "reserves_note": "纯火电", "cap_want": None, "cap_note": "纯火电",
        "pe_api": "15.95", "pb_api": "1.79",
    },
    {
        "code": "600023", "name": "浙能电力", "group": "华东区域火电",
        "source": "26Q3报表+公开25AR",
        "close_1218": "5.45", "mc_a_yi": D("730.78"), "mc_ah_yi": D("730.78"),
        "bv_book_yi": D("739.00"), "perp_debt_yi": D("0"), "bv_true_yi": D("739.00"),
        "np_ttm_common_yi": D("27.44"), "np_ttm_true_adj_yi": None,
        "ev_a_yi": D("1202.98"), "ev_ah_yi": D("1202.98"),
        "debt_ratio_pct": r2(zn_debt_ratio), "debt_ratio_note": "零永续债",
        "dps_fy25": D("0.33"), "dps_ltm": D("0.33"),
        "fcf_simple_ttm_yi": D("61.76") - D("56.60"),
        "reserves_yit": None, "reserves_note": "纯火电", "cap_want": None, "cap_note": "纯火电",
        "pe_api": "26.63", "pb_api": "0.99",
    },
]

computed_peers = []
for p in peers_spec:
    mc_a = p["mc_a_yi"]
    mc_ah = p["mc_ah_yi"]
    bv_b = p["bv_book_yi"]
    bv_t = p["bv_true_yi"]
    np_c = p["np_ttm_common_yi"]
    ev_a = p["ev_a_yi"]
    ev_ah = p["ev_ah_yi"]
    pb_book_a = mc_a / bv_b
    pb_true_a = mc_a / bv_t
    pb_true_ah = mc_ah / bv_t
    pe_true_a = mc_a / np_c
    roe_true = (np_c / bv_t) * D("100")
    div_fy25_y = (p["dps_fy25"] / D(p["close_1218"])) * D("100")
    div_ltm_y = (p["dps_ltm"] / D(p["close_1218"])) * D("100")
    fcf_y_a = (p["fcf_simple_ttm_yi"] / mc_a) * D("100")
    fcf_y_ah = (p["fcf_simple_ttm_yi"] / mc_ah) * D("100")

    ev_per_res = (ev_ah / p["reserves_yit"]) if p["reserves_yit"] is not None else None
    ev_per_cap = (ev_ah * D("10000") / p["cap_want"]) if p["cap_want"] is not None else None

    computed_peers.append({
        "code": p["code"], "name": p["name"], "group": p["group"], "source": p["source"],
        "close_1218": p["close_1218"],
        "mc_a_yi": r2(mc_a), "mc_ah_yi": r2(mc_ah),
        "bv_book_yi": r2(bv_b), "perp_debt_yi": r2(p["perp_debt_yi"]), "bv_true_yi": r2(bv_t),
        "pb_book_a": r2(pb_book_a), "pb_true_a": r2(pb_true_a), "pb_true_ah": r2(pb_true_ah),
        "np_ttm_common_yi": r2(np_c), "pe_true_a": r2(pe_true_a),
        "roe_ttm_true_pct": r2(roe_true),
        "ev_a_yi": r2(ev_a), "ev_ah_yi": r2(ev_ah),
        "ev_over_mv_a": r2(ev_a / mc_a), "ev_over_mv_ah": r2(ev_ah / mc_ah),
        "debt_ratio_pct": p["debt_ratio_pct"], "debt_ratio_note": p["debt_ratio_note"],
        "dps_fy25": str(p["dps_fy25"]), "div_fy25_yield_pct": r2(div_fy25_y),
        "dps_ltm": str(p["dps_ltm"]), "div_ltm_yield_pct": r2(div_ltm_y),
        "fcf_simple_ttm_yi": r2(p["fcf_simple_ttm_yi"]),
        "fcf_yield_a_pct": r2(fcf_y_a), "fcf_yield_ah_pct": r2(fcf_y_ah),
        "ev_ah_per_res_yuan_t": r2(ev_per_res) if ev_per_res is not None else "N/A",
        "ev_ah_per_cap_yuan_t": r2(ev_per_cap) if ev_per_cap is not None else "N/A",
        "reserves_yit": str(p["reserves_yit"]) if p["reserves_yit"] is not None else "N/A",
        "cap_want": str(p["cap_want"]) if p["cap_want"] is not None else "N/A",
        "reserves_note": p["reserves_note"], "cap_note": p["cap_note"],
        "pe_api": p["pe_api"], "pb_api": p["pb_api"],
    })

pmap = {x["name"]: x for x in computed_peers}
check("hb_fy25_yield_174", pmap["淮北矿业"]["div_fy25_yield_pct"] == "1.74", pmap["淮北矿业"]["div_fy25_yield_pct"])
check("hb_ltm_yield_243", pmap["淮北矿业"]["div_ltm_yield_pct"] == "2.43", pmap["淮北矿业"]["div_ltm_yield_pct"])
check("sm_fy25_yield_322", pmap["陕西煤业"]["div_fy25_yield_pct"] == "3.22", pmap["陕西煤业"]["div_fy25_yield_pct"])
check("zm_ltm_yield_285", pmap["中煤能源"]["div_ltm_yield_pct"] == "2.85", pmap["中煤能源"]["div_ltm_yield_pct"])
check("zm_pen_net_debt_pos", zm_net_debt_pen > D("290"), f"zm_nd_pen={r2(zm_net_debt_pen)}")
check("hn_true_pe_2553", pmap["华能国际"]["pe_true_a"] == "25.53", pmap["华能国际"]["pe_true_a"])
check("hn_true_roe_700", pmap["华能国际"]["roe_ttm_true_pct"] == "7.00", pmap["华能国际"]["roe_ttm_true_pct"])
check("hy_book_pb_079", pmap["华阳股份"]["pb_book_a"] == "0.79", pmap["华阳股份"]["pb_book_a"])
check("dt_ev_94695", pmap["电投能源"]["ev_a_yi"] == "946.95", pmap["电投能源"]["ev_a_yi"])
check("sh_debt_ratio_4083", pmap["中国神华"]["debt_ratio_pct"] == "40.83", pmap["中国神华"]["debt_ratio_pct"])
check("zn_debt_ratio_4542", pmap["浙能电力"]["debt_ratio_pct"] == "45.42", pmap["浙能电力"]["debt_ratio_pct"])
check("hn_debt_ratio_6532", pmap["华能国际"]["debt_ratio_pct"] == "65.32", pmap["华能国际"]["debt_ratio_pct"])

# Peer dividend yield summary (10 peers excluding Xinji)
fy25_yields_10 = sorted(D(x["div_fy25_yield_pct"]) for x in computed_peers if x["name"] != "新集能源")
ltm_yields_10 = sorted(D(x["div_ltm_yield_pct"]) for x in computed_peers if x["name"] != "新集能源")
fcf_yields_10 = sorted(D(x["fcf_yield_ah_pct"]) for x in computed_peers if x["name"] != "新集能源")

# ==============================================================================
# 3. Multi-group OLS: True PB vs True ROE (%)
# ==============================================================================
def eval_ols(names: list[str], use_ah_pb: bool = True) -> dict:
    pts = []
    for nm in names:
        rec = pmap[nm]
        pb_val = D(rec["pb_true_ah"] if use_ah_pb else rec["pb_true_a"])
        pts.append((nm, D(rec["roe_ttm_true_pct"]), pb_val))
    res = run_ols(pts)
    fit_book = res["intercept"] + res["slope"] * roe_ttm_book
    fit_true = res["intercept"] + res["slope"] * roe_ttm_true
    return {
        "n": res["n"], "sample": res["sample"], "use_ah_pb": use_ah_pb,
        "intercept": r4(res["intercept"]), "slope": r4(res["slope"]), "r2": r4(res["r2"]),
        "xinji_fit_pb_at_book_roe": r2(fit_book),
        "premium_at_book_roe_pct": r2((pb_26q3 / fit_book - D("1")) * D("100")),
        "xinji_fit_pb_at_true_roe": r2(fit_true),
        "premium_at_true_roe_pct": r2((pb_26q3 / fit_true - D("1")) * D("100")),
    }

ols_group_a = eval_ols(["中国神华", "陕西煤业", "中煤能源", "淮北矿业", "华阳股份", "山煤国际", "皖能电力", "浙能电力"], use_ah_pb=True)
ols_group_b = eval_ols(["中国神华", "陕西煤业", "中煤能源", "淮北矿业", "华阳股份", "山煤国际"], use_ah_pb=True)
ols_group_c_orig = eval_ols(["中国神华", "陕西煤业", "中煤能源", "电投能源", "淮北矿业", "华阳股份", "山煤国际", "皖能电力", "浙能电力"], use_ah_pb=False)

check("ols_a_r2_gt_078", D(ols_group_a["r2"]) > D("0.78"), f"R2_A={ols_group_a['r2']}")
check("ols_b_r2_gt_075", D(ols_group_b["r2"]) > D("0.75"), f"R2_B={ols_group_b['r2']}")

# ==============================================================================
# 4. Dual-track SOTP Valuation (full non-coal list + explicit debt split + no double-count!)
# ==============================================================================
# Exact non-coal / power equity items from 26H1 p.119-122 & Ch2 JSON:
ctrl_pwr_eq = D("15.90") + D("13.93") + D("10.59") + D("6.35")   # 46.77 yi (Lixin+Chuzhou+Shangrao+Liuan)
xuancheng_book = D("6.89")                                         # 26H1 carrying value (68,884.78 wan; equity share 6.10 yi; 0 div 5.5Y -> G2-5 haircut!)
other_non_coal_book = D("2.02") + D("0.53") + D("0.40") + D("1.50") + D("2.50")  # 6.95 yi: Wantianranqi 2.02 + ZMTech 0.53 + MG PV 0.40 + SalesCo ~1.50 + Wind ctrl equity ~2.50
check("sotp_ctrl_pwr_eq_4677", ctrl_pwr_eq == D("46.77"), f"ctrl_pwr_eq={ctrl_pwr_eq}")
check("sotp_other_non_coal_695", other_non_coal_book == D("6.95"), f"other={other_non_coal_book}")

# Coal-side net debt split:
# Total consolidated true net debt = 237.01 yi (256.70 debt - 19.70 free cash).
# 4 ctrl power plants 26H1 NCL = 117.75 yi + est. ST project debt / working cap ~17.25 yi => ~135.0 yi net debt at power level
# (consistent with SOTP valuing power at equity PB net of debt). Remaining Coal+HQ net debt = 102.0 yi.
coal_side_net_debt = D("102.00")

# Track 1 (PRIMARY): Coal EV/EBITDA minus Coal net debt + Power equity PB + Xuancheng haircut + Other non-coal - Silent impairment
# Consolidated TTM EBITDA = 61.41 yi; subtract 26H1 power annualized EBIT+D&A proxy ~11-12 yi => Coal standalone book EBITDA ~49-50 yi.
# After Ch3 FY25 subsidence+water net diff (7.65 yi), economic true coal EBITDA ~41.5-42.5 yi.
sotp_ev_ebitda = []
ev_cases = [
    ("保守（低煤价/弱电厂/全额减值）", "38.0", "5.0", "0.55", "0.40", "0.80", "9.20"),
    ("基准（稳态煤/低ROIC电/半额勘探）", "44.0", "5.8", "0.75", "0.60", "1.00", "5.75"),
    ("乐观（高煤价/电厂修复/仅杨村）", "50.0", "6.5", "1.00", "0.80", "1.10", "2.30"),
]
for label, c_ebitda, c_mult, p_pb, xc_pb, oth_pb, imp in ev_cases:
    coal_ev = D(c_ebitda) * D(c_mult)
    coal_eq = coal_ev - coal_side_net_debt
    pwr_val = ctrl_pwr_eq * D(p_pb)
    xc_val = xuancheng_book * D(xc_pb)
    oth_val = other_non_coal_book * D(oth_pb)
    tot_eq = coal_eq + pwr_val + xc_val + oth_val - D(imp)
    vps = (tot_eq * D("1e8")) / shares
    diff_pct = (vps / price - D("1")) * D("100")
    sotp_ev_ebitda.append({
        "scenario": label,
        "coal_ebitda_yi": c_ebitda, "coal_ev_mult": c_mult, "coal_ev_yi": r2(coal_ev),
        "coal_net_debt_yi": r2(coal_side_net_debt), "coal_eq_yi": r2(coal_eq),
        "ctrl_pwr_val_yi": r2(pwr_val), "ctrl_pwr_pb": p_pb,
        "xuancheng_val_yi": r2(xc_val), "xuancheng_mult": xc_pb,
        "other_non_coal_val_yi": r2(oth_val), "other_mult": oth_pb,
        "imp_haircut_yi": imp, "total_eq_yi": r2(tot_eq),
        "vps_cny": r2(vps), "diff_vs_1056_pct": r2(diff_pct),
    })

# Track 2 (SECONDARY): Economic True Coal P/E (STRICTLY post-subsidence! FY25 ~12.2 yi, TTM ~15.0 yi)
sotp_pe = []
pe_cases = [
    ("保守（FY25锚真煤利）", "12.5", "10.0", "0.55", "0.40", "0.80", "9.20"),
    ("基准（TTM锚真煤利）", "14.5", "12.0", "0.75", "0.60", "1.00", "5.75"),
    ("乐观（高景气真煤利）", "17.0", "14.0", "1.00", "0.80", "1.10", "2.30"),
]
for label, c_np, c_pe, p_pb, xc_pb, oth_pb, imp in pe_cases:
    coal_eq = D(c_np) * D(c_pe)
    pwr_val = ctrl_pwr_eq * D(p_pb)
    xc_val = xuancheng_book * D(xc_pb)
    oth_val = other_non_coal_book * D(oth_pb)
    tot_eq = coal_eq + pwr_val + xc_val + oth_val - D(imp)
    vps = (tot_eq * D("1e8")) / shares
    diff_pct = (vps / price - D("1")) * D("100")
    sotp_pe.append({
        "scenario": label,
        "coal_true_np_yi": c_np, "coal_pe": c_pe, "coal_eq_yi": r2(coal_eq),
        "ctrl_pwr_val_yi": r2(pwr_val), "xuancheng_val_yi": r2(xc_val),
        "other_non_coal_val_yi": r2(oth_val), "imp_haircut_yi": imp,
        "total_eq_yi": r2(tot_eq), "vps_cny": r2(vps), "diff_vs_1056_pct": r2(diff_pct),
    })

# Implied Coal EV for Xinji (at SOTP base power+non-coal equity valuation + power net debt 135 + power minority 26.36)
pwr_all_base_ev_implied = D(sotp_ev_ebitda[1]["ctrl_pwr_val_yi"]) + D(sotp_ev_ebitda[1]["xuancheng_val_yi"]) + D(sotp_ev_ebitda[1]["other_non_coal_val_yi"]) + D("135.00") + D("26.36")
xj_implied_coal_ev = ev_true - pwr_all_base_ev_implied
xj_coal_ev_per_res = xj_implied_coal_ev / D("14.4688")
xj_coal_ev_per_cap = (xj_implied_coal_ev * D("10000")) / D("2350")

check("sotp_ev_base_below_price", D(sotp_ev_ebitda[1]["total_eq_yi"]) < mc, f"ev_base={sotp_ev_ebitda[1]['total_eq_yi']}")
check("sotp_pe_base_near_ev_base", abs(D(sotp_pe[1]["vps_cny"]) - D(sotp_ev_ebitda[1]["vps_cny"])) < D("1.5"), f"pe={sotp_pe[1]['vps_cny']} vs ev={sotp_ev_ebitda[1]['vps_cny']}")

# ==============================================================================
# 5. Multi-stage Reverse DCF (2027E-2029E Ch3 FCFE -> solve 2030E+ perpetual FCFE)
# ==============================================================================
ch3_fcfe = ch3["fcfe_scenarios_2027_2029"]
explicit_paths = {
    "乐观": [D(y["true_fcfe_yi"]) for y in ch3_fcfe["乐观_高景气+Capex骤降"]["years"]],
    "基准": [D(y["true_fcfe_yi"]) for y in ch3_fcfe["基准_减煤+尾款阶梯清偿"]["years"]],
    "下行": [D(y["true_fcfe_yi"]) for y in ch3_fcfe["下行_煤电双弱+专户高锁"]["years"]],
}
reverse_dcf = {}
for sc_name, fcfe_list in explicit_paths.items():
    reverse_dcf[sc_name] = {}
    for ke in [D("0.08"), D("0.09"), D("0.10")]:
        pv_exp = sum(cf / ((D("1") + ke) ** (i + 1)) for i, cf in enumerate(fcfe_list))
        rem_tv_pv = mc - pv_exp
        row = {"pv_explicit_yi": r2(pv_exp), "required_tv_pv_yi": r2(rem_tv_pv), "tv_pct_of_mc": r2((rem_tv_pv / mc) * D("100")), "req_fcfe_2030_by_g": {}}
        for g in [D("0.00"), D("0.01"), D("0.02")]:
            # rem_tv_pv = [FCFE_2030 / (ke - g)] / (1 + ke)^3
            fcfe_2030 = rem_tv_pv * ((D("1") + ke) ** 3) * (ke - g)
            row["req_fcfe_2030_by_g"][f"g_{int(g*100)}pct"] = r2(fcfe_2030)
        reverse_dcf[sc_name][f"Ke_{int(ke*100)}pct"] = row

# Gordon PB summary table (exact full precision pb_26q3!)
gordon = {}
for g in [D("0.00"), D("0.01"), D("0.02")]:
    gk = f"g_{int(g*100)}pct"
    gordon[gk] = {}
    for ke in [D("0.08"), D("0.09"), D("0.10")]:
        req_roe = g + pb_26q3 * (ke - g)
        gordon[gk][f"Ke_{int(ke*100)}pct"] = {"req_roe_pct": r2(req_roe * D("100")), "req_np_yi": r2(req_roe * bv_26q3)}

check("gordon_ke9_g0_1338", gordon["g_0pct"]["Ke_9pct"]["req_roe_pct"] == "13.38", gordon["g_0pct"]["Ke_9pct"]["req_roe_pct"])
check("rdcf_base_ke9_g0_gt_25", D(reverse_dcf["基准"]["Ke_9pct"]["req_fcfe_2030_by_g"]["g_0pct"]) > D("25"), str(reverse_dcf["基准"]["Ke_9pct"]))

# Dividend yield ladder (same anchor)
div_ladder = []
for payout in [D("0.20"), D("0.30"), D("0.40"), D("0.50")]:
    row = {"payout_pct": r2(payout * D("100"))}
    for lbl, np_v in [("true_ttm_18.33", np_ttm_true), ("base_27e_21.50", D("21.50")), ("book_ttm_24.07", np_ttm_book)]:
        dv = np_v * payout
        row[lbl] = {"div_yi": r2(dv), "yield_pct": r2((dv / mc) * D("100"))}
    div_ladder.append(row)

# ==============================================================================
# 6. 10-year daily PB band (2016-01-04 to 2026-12-18, 2,649 trading days) & year-end PE
# ==============================================================================
# Annual report equity timeline (effective ~report release; using calendar April 30 / actual AR date)
eq_timeline = [
    ("2016-01-01", "2015YE", D("43.0817")),
    ("2017-04-30", "2016AR", D("45.1308")),
    ("2018-04-30", "2017AR", D("47.9257")),
    ("2019-04-30", "2018AR", D("53.0529")),
    ("2020-04-30", "2019AR", D("60.9693")),
    ("2021-04-30", "2020AR", D("69.4796")),
    ("2022-04-23", "2021AR", D("96.0975")),
    ("2023-04-29", "2022AR", D("114.9700")),
    ("2024-03-21", "2023AR", D("135.1900")),
    ("2025-03-22", "2024AR", D("155.5600")),
    ("2026-03-28", "2025AR", D("169.6058")),
    ("2026-10-24", "2026Q3", D("184.0765")),
]
# Also build annual year-end snapshot (using that year's end equity & NP)
ye_eq_np = {
    2016: (D("45.1308"), D("2.4174")),
    2017: (D("47.9257"), D("0.2213")),
    2018: (D("53.0529"), D("2.6133")),
    2019: (D("60.9693"), D("5.7607")),
    2020: (D("69.4796"), D("8.4710")),
    2021: (D("96.0975"), D("26.6164")),
    2022: (D("114.9700"), D("20.7675")),
    2023: (D("135.1900"), D("21.0936")),
    2024: (D("155.5600"), D("23.9294")),
    2025: (D("169.6058"), D("21.3609")),
}

shares_yi = D("25.905418")
daily_10y = []
daily_5y = []
ye_last = {}
for dt_str, _, c_str, _, _, _ in kline_data["rows"]:
    c = D(c_str)
    eq = eq_timeline[0][2]
    for eff_dt, _, eq_v in eq_timeline:
        if eff_dt <= dt_str:
            eq = eq_v
        else:
            break
    pb_d = c / (eq / shares_yi)
    daily_10y.append(pb_d)
    if dt_str >= "2021-01-01":
        daily_5y.append(pb_d)
    yr = int(dt_str[:4])
    ye_last[yr] = (dt_str, c)

def band_stats(vals: list[Decimal], cur: Decimal) -> dict:
    s = sorted(vals)
    return {
        "n_days": len(vals),
        "min": r2(s[0]), "p25": r2(quantile_sorted(s, D("0.25"))),
        "median": r2(quantile_sorted(s, D("0.50"))),
        "p75": r2(quantile_sorted(s, D("0.75"))),
        "max": r2(s[-1]),
        "current_pb": r2(cur),
        "current_pct_rank": r2(percentile_le(vals, cur)),
    }

pb_band_10y = band_stats(daily_10y, pb_26q3)
pb_band_5y = band_stats(daily_5y, pb_26q3)

year_end_history = []
ye_pe_20_25 = []
ye_pe_21_25 = []
for yr in range(2016, 2026):
    dt_y, c_y = ye_last[yr]
    eq_y, np_y = ye_eq_np[yr]
    pb_y = c_y / (eq_y / shares_yi)
    pe_y = (c_y * shares_yi) / np_y
    if yr >= 2020:
        ye_pe_20_25.append(pe_y)
    if yr >= 2021:
        ye_pe_21_25.append(pe_y)
    year_end_history.append({
        "year": yr, "date": dt_y, "close": r2(c_y),
        "bvps": r2(eq_y / shares_yi), "pb_ye": r2(pb_y),
        "np_parent_yi": r2(np_y), "pe_ye": r2(pe_y),
    })

pe_pct_20_25 = percentile_le(ye_pe_20_25, pe_ttm_book)  # 6/6 = 100.00% (2020YE PE=9.57x, NOT 34.3x!)
pe_pct_21_25 = percentile_le(ye_pe_21_25, pe_ttm_book)  # 5/5 = 100.00%

check("kline_2649_days", len(daily_10y) == 2649, f"n={len(daily_10y)}")
check("ye_pe_20_25_is_100", r2(pe_pct_20_25) == "100.00", f"pct={r2(pe_pct_20_25)}%")
check("ye_pe_21_25_is_100", r2(pe_pct_21_25) == "100.00", f"pct={r2(pe_pct_21_25)}%")

# ==============================================================================
# 7. Full Top 10 shareholders 26H1 -> 26Q3 verified from local PDFs
# ==============================================================================
top10_26q3 = [
    {"rank": 1, "name": "中国中煤能源集团有限公司", "shares_26q3": 826840926, "pct_26q3": "31.92", "shares_26h1": 826840926, "pct_26h1": "31.92", "chg_wan": "0.00", "status": "不变（拟划转安徽公司）"},
    {"rank": 2, "name": "国华能源有限公司", "shares_26q3": 196707787, "pct_26q3": "7.59", "shares_26h1": 196707787, "pct_26h1": "7.59", "chg_wan": "0.00", "status": "冻结1144.16万股"},
    {"rank": 3, "name": "安徽新集煤电（集团）有限公司", "shares_26q3": 185902860, "pct_26q3": "7.18", "shares_26h1": 185902860, "pct_26h1": "7.18", "chg_wan": "0.00", "status": "26Q3末质押1945万股；11/24扩至9295万股(50%)"},
    {"rank": 4, "name": "国泰中证煤炭ETF", "shares_26q3": 39729537, "pct_26q3": "1.53", "shares_26h1": 53153907, "pct_26h1": "2.05", "chg_wan": "-1342.44", "status": "减仓-25.26%"},
    {"rank": 5, "name": "平安人寿－分红－个险分红专户", "shares_26q3": 32549520, "pct_26q3": "1.26", "shares_26h1": 0, "pct_26h1": "0.00", "chg_wan": "+3254.95", "status": "26Q3新进"},
    {"rank": 6, "name": "鹏华中国50开放式证券投资基金", "shares_26q3": 21213800, "pct_26q3": "0.82", "shares_26h1": 22736800, "pct_26h1": "0.88", "chg_wan": "-152.30", "status": "小幅减持-6.70%"},
    {"rank": 7, "name": "前海开源沪港深优势精选", "shares_26q3": 20214700, "pct_26q3": "0.78", "shares_26h1": 19887300, "pct_26h1": "0.77", "chg_wan": "+32.74", "status": "微增+1.65%"},
    {"rank": 8, "name": "中国诚通控股集团有限公司", "shares_26q3": 19852899, "pct_26q3": "0.77", "shares_26h1": 19852899, "pct_26h1": "0.77", "chg_wan": "0.00", "status": "不变"},
    {"rank": 9, "name": "香港中央结算有限公司（北向）", "shares_26q3": 16884917, "pct_26q3": "0.65", "shares_26h1": 35173841, "pct_26h1": "1.36", "chg_wan": "-1828.89", "status": "大幅减持-51.99%"},
    {"rank": 10, "name": "前海开源中国稀缺资产", "shares_26q3": 16592900, "pct_26q3": "0.64", "shares_26h1": 0, "pct_26h1": "0.00", "chg_wan": "+1659.29", "status": "26Q3新进"},
]
exited_26q3 = [
    {"name": "中国人寿保险－传统－普通保险产品", "shares_26h1": 28194998, "pct_26h1": "1.09"},
    {"name": "基本养老保险基金一二零四组合", "shares_26h1": 19870270, "pct_26h1": "0.77"},
]
top4_10_q3_pct = sum(D(x["pct_26q3"]) for x in top10_26q3[3:])
top4_10_h1_pct = D("2.05") + D("1.36") + D("1.09") + D("0.88") + D("0.77") + D("0.77") + D("0.77")
check("top10_len_10", len(top10_26q3) == 10, f"len={len(top10_26q3)}")
check("top4_10_chg_neg", r2(top4_10_q3_pct - top4_10_h1_pct) == "-1.24", f"q3={top4_10_q3_pct}, h1={top4_10_h1_pct}")

out = {
    "meta": {
        "company": "中煤新集能源股份有限公司（新集能源）",
        "code": "601918.SH",
        "chapter": "第4章：估值体系、现价反推与三栖同业穿透横比（全量审计修订版）",
        "benchmark_date": "2026-12-18",
        "fx_hkd_cny_cfets_1218": str(fx_hkd_cny),
        "created": "2026-12-20",
        "precision": "Decimal(28)",
        "assertions_total": len(assertions),
        "assertions_passed": sum(1 for a in assertions if a["passed"]),
        "assertions_failed": sum(1 for a in assertions if not a["passed"]),
    },
    "xinji_anchor": {
        "close_cny": r2(price), "market_cap_yi": r4(mc),
        "bv_26q3_yi": r4(bv_26q3), "bvps_26q3": r4(bvps_26q3), "pb_26q3": r4(pb_26q3),
        "np_ttm_book_yi": r4(np_ttm_book), "np_ttm_kfe_yi": r4(np_ttm_kfe), "np_ttm_true_yi": r4(np_ttm_true),
        "pe_ttm_book": r2(pe_ttm_book), "pe_ttm_kfe": r2(pe_ttm_kfe), "pe_ttm_true": r2(pe_ttm_true),
        "roe_ttm_book_pct": r2(roe_ttm_book), "roe_ttm_true_pct": r2(roe_ttm_true),
        "ev_book_yi": r4(ev_book), "ev_true_yi": r4(ev_true), "ev_full_eng_yi": r4(ev_full_eng),
        "ev_true_over_mv": r2(ev_true / mc),
        "da_ttm_26h1x2_yi": r4(da_ttm_26h1x2),
        "ebitda_ttm_primary_yi": r2(ebitda_ttm_primary),
        "ev_book_over_ebitda": r2(ev_book / ebitda_ttm_primary),
        "ev_true_over_ebitda": r2(ev_true / ebitda_ttm_primary),
        "ev_full_eng_over_ebitda": r2(ev_full_eng / ebitda_ttm_primary),
        "da_ttm_25h2_26h1_yi": r4(da_ttm_25h2_26h1),
        "ebitda_ttm_25h2_26h1_yi": r2(ebitda_ttm_25h2_26h1),
        "ev_true_over_ebitda_25h2_26h1": r2(ev_true / ebitda_ttm_25h2_26h1),
        "fcf_simple_ttm_yi": r2(fcf_simple_ttm), "fcf_yield_ttm_pct": r2(fcf_yield_ttm),
        "div_fy25_yield_pct": r2(div_fy25_yield),
        "div_reg_022_yield_pct": r2(div_reg_yield),
        "div_ltm12m_027_yield_pct": r2(div_ltm12m_yield),
        "implied_coal_ev_base_yi": r2(xj_implied_coal_ev),
        "implied_coal_ev_per_res_yuan_t": r2(xj_coal_ev_per_res),
        "implied_coal_ev_per_cap_yuan_t": r2(xj_coal_ev_per_cap),
    },
    "zhongmei_penetration": {
        "cash_book_26q3_yi": r2(zm_cash_book),
        "restricted_26h1_yi": r2(zm_restricted_26h1),
        "free_cash_est_yi": r2(zm_free_cash),
        "debt5_26q3_yi": r2(zm_debt5),
        "other_cl_deposits_26q3_yi": r2(zm_other_cl_deposits),
        "net_debt_apparent_yi": r2(zm_net_debt_book),
        "net_debt_penetrated_yi": r2(zm_net_debt_pen),
        "note": "其他流动负债含极少量预收增值税/待转销项税，扣除后真实净负债仍约~290亿元，非表观净现金228亿元",
    },
    "peers_11_matrix": computed_peers,
    "peer_10_medians_ex_xinji": {
        "fy25_div_yield_min_max_med": [r2(fy25_yields_10[0]), r2(fy25_yields_10[-1]), r2(median_dec(fy25_yields_10))],
        "ltm_div_yield_min_max_med": [r2(ltm_yields_10[0]), r2(ltm_yields_10[-1]), r2(median_dec(ltm_yields_10))],
        "fcf_yield_ah_min_max_med": [r2(fcf_yields_10[0]), r2(fcf_yields_10[-1]), r2(median_dec(fcf_yields_10))],
    },
    "ols_models": {
        "group_a_primary_n8_ah": ols_group_a,
        "group_b_coal_int_n6_ah": ols_group_b,
        "group_c_orig_n9_a_same": ols_group_c_orig,
    },
    "sotp_dual_track": {
        "ctrl_pwr_eq_yi": r2(ctrl_pwr_eq),
        "xuancheng_book_yi": r2(xuancheng_book),
        "other_non_coal_book_yi": r2(other_non_coal_book),
        "coal_side_net_debt_yi": r2(coal_side_net_debt),
        "track1_ev_ebitda": sotp_ev_ebitda,
        "track2_true_pe": sotp_pe,
    },
    "reverse_dcf_multistage": reverse_dcf,
    "gordon_implied_roe": gordon,
    "dividend_yield_ladder": div_ladder,
    "historical_bands": {
        "pb_daily_10y_2016_2026": pb_band_10y,
        "pb_daily_5y_2021_2026": pb_band_5y,
        "pe_ye_2020_2025_pct_rank": r2(pe_pct_20_25),
        "pe_ye_2021_2025_pct_rank": r2(pe_pct_21_25),
        "year_end_2016_2025": year_end_history,
    },
    "shareholders_26h1_to_26q3": {
        "top10_26q3": top10_26q3,
        "exited_from_26h1": exited_26q3,
        "top4_10_h1_pct": r2(top4_10_h1_pct),
        "top4_10_q3_pct": r2(top4_10_q3_pct),
        "top4_10_chg_pct": r2(top4_10_q3_pct - top4_10_h1_pct),
    },
    "assertions": assertions,
}

OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE: {out['meta']['assertions_passed']}/{out['meta']['assertions_total']} passed, {out['meta']['assertions_failed']} failed -> {OUT_JSON.name}")
print(f"Xinji: EBITDA={r2(ebitda_ttm_primary)} (EV_true/EBITDA={r2(ev_true/ebitda_ttm_primary)}x, EV_full={r2(ev_full_eng/ebitda_ttm_primary)}x), 25H2+26H1={r2(ebitda_ttm_25h2_26h1)} ({r2(ev_true/ebitda_ttm_25h2_26h1)}x)")
print(f"OLS A (n=8 A+H): PB={ols_group_a['intercept']}+{ols_group_a['slope']}*ROE, R2={ols_group_a['r2']} | @9.96%={ols_group_a['xinji_fit_pb_at_true_roe']} ({ols_group_a['premium_at_true_roe_pct']}%) | @13.07%={ols_group_a['xinji_fit_pb_at_book_roe']} ({ols_group_a['premium_at_book_roe_pct']}%)")
print(f"OLS B (n=6 A+H): PB={ols_group_b['intercept']}+{ols_group_b['slope']}*ROE, R2={ols_group_b['r2']} | @9.96%={ols_group_b['xinji_fit_pb_at_true_roe']} ({ols_group_b['premium_at_true_roe_pct']}%)")
print("SOTP EV/EBITDA:", [(s["scenario"][:2], s["vps_cny"], s["diff_vs_1056_pct"]) for s in sotp_ev_ebitda])
print("SOTP True PE:", [(s["scenario"][:2], s["vps_cny"], s["diff_vs_1056_pct"]) for s in sotp_pe])
print("Reverse DCF Base Ke=9%:", reverse_dcf["基准"]["Ke_9pct"])
print("PB Band 10Y:", pb_band_10y, "| 5Y:", pb_band_5y)
print("FY25 div 10-peer:", out["peer_10_medians_ex_xinji"])
print("Xinji implied coal EV:", r2(xj_implied_coal_ev), "per res:", r2(xj_coal_ev_per_res), "per cap:", r2(xj_coal_ev_per_cap))
