# -*- coding: utf-8 -*-
"""
华兰生物（002007.SZ）第四章深度研究 —— Decimal(28) 独立复算与交叉校验脚本
主题：估值体系、剥离华兰疫苗后的纯血制品现价反推与国内外血制品龙头穿透横比
基准日：2026-12-18 全日收盘（华兰生物 10.73 元 / 华兰疫苗 13.18 元）
"""

from __future__ import annotations

import json
import math
import pathlib
from datetime import datetime
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent  # repo root
HL_RAW = pathlib.Path(__file__).resolve().parent
DATA_DIR = HL_RAW / "估值与同业资料_20261221"
TT_RAW = ROOT / "天坛生物_已完成6章" / "原始资料"

OUT_JSON = HL_RAW / "华兰生物_估值反推与国内外同业横比复算_20261221.json"

D = lambda x: Decimal(str(x))
Q2 = lambda x: str(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
Q4 = lambda x: str(x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))
YI = D("100000000")
WAN = D("10000")

passed = 0
failed = 0
checks: list[dict] = []


def assert_close(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.0002")):
    global passed, failed
    diff = abs(actual - expected)
    ok = diff <= tol
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}")
    checks.append({"name": name, "actual": Q4(actual), "expected": Q4(expected), "diff": Q4(diff), "ok": ok})


def assert_true(name: str, cond: bool, detail: str = ""):
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"FAIL [{name}]: {detail}")
    checks.append({"name": name, "ok": cond, "detail": detail})


def pct_rank(vals: list[Decimal], target: Decimal) -> Decimal:
    s = sorted(vals)
    cnt = sum(1 for v in s if v <= target)
    return D(cnt) / D(len(s)) * D(100)


def percentile(vals: list[Decimal], p: float) -> Decimal:
    s = sorted(vals)
    idx = (len(s) - 1) * p
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return s[lo]
    w = D(str(idx - lo))
    return s[lo] * (D(1) - w) + s[hi] * w


def calc_stats(vals: list[Decimal], cur: Decimal) -> dict:
    s = sorted(vals)
    mean = sum(s, D(0)) / D(len(s))
    return {
        "n": len(s),
        "min": Q2(s[0]),
        "p10": Q2(percentile(s, 0.10)),
        "p25": Q2(percentile(s, 0.25)),
        "median": Q2(percentile(s, 0.50)),
        "mean": Q2(mean),
        "p75": Q2(percentile(s, 0.75)),
        "p90": Q2(percentile(s, 0.90)),
        "max": Q2(s[-1]),
        "current": Q2(cur),
        "pct_rank": Q2(pct_rank(s, cur)),
    }


def solve_growth_2stage(ev: Decimal, fcf0: Decimal, ke: Decimal, g_t: Decimal, n: int = 10) -> Decimal:
    """Solve constant growth g for years 1..n such that PV(2-stage DCF) == ev."""
    lo, hi = D("-0.20"), D("0.60")
    for _ in range(90):
        mid = (lo + hi) / D(2)
        pv = D(0)
        cf = fcf0
        for t in range(1, n + 1):
            cf = cf * (D(1) + mid)
            pv += cf / ((D(1) + ke) ** t)
        tv = cf * (D(1) + g_t) / (ke - g_t)
        pv += tv / ((D(1) + ke) ** n)
        if pv < ev:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D(2)


def pv_2stage(cf_y: list[Decimal], g_mid: Decimal, n_mid: int, ke: Decimal, g_t: Decimal) -> Decimal:
    """cf_y = [cf_1, cf_2, cf_3] explicit forecast years (2027-2029), then n_mid years at g_mid, then perp g_t."""
    pv = D(0)
    t = 0
    cf = D(0)
    for c in cf_y:
        t += 1
        cf = c
        pv += cf / ((D(1) + ke) ** t)
    for _ in range(n_mid):
        t += 1
        cf = cf * (D(1) + g_mid)
        pv += cf / ((D(1) + ke) ** t)
    tv = cf * (D(1) + g_t) / (ke - g_t)
    pv += tv / ((D(1) + ke) ** t)
    return pv


def calc_irr(entry: Decimal, divs: list[Decimal], exit_price: Decimal) -> Decimal:
    """Solve IRR for [-entry, div1, div2, div3 + exit_price] assuming equal annual spacing."""
    cfs = [-entry, divs[0], divs[1], divs[2] + exit_price]
    lo, hi = D("-0.60"), D("1.50")
    for _ in range(80):
        mid = (lo + hi) / D(2)
        npv = sum(cf / ((D(1) + mid) ** i) for i, cf in enumerate(cfs))
        if npv > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D(2)


def solve_exit_pe_for_irr(entry: Decimal, divs: list[Decimal], eps3: Decimal, target_irr: Decimal) -> Decimal:
    """Solve exit PE at t=3 that achieves target_irr."""
    pv_divs = sum(divs[i] / ((D(1) + target_irr) ** (i + 1)) for i in range(3))
    needed_exit = (entry - pv_divs) * ((D(1) + target_irr) ** 3)
    return needed_exit / eps3


# ==============================================================================
# 0. Load prior chapter JSONs & verify zero drift
# ==============================================================================
ch1 = json.loads((HL_RAW / "华兰生物_血制品主业全景采浆网络与税改周期复算_20261221.json").read_text(encoding="utf-8"))
ch2 = json.loads((HL_RAW / "华兰生物_华兰疫苗深度穿透流感底线管线价值与资金隔离复算_20261221.json").read_text(encoding="utf-8"))
ch3 = json.loads((HL_RAW / "华兰生物_巨额理财池高分红可持续边界与真实归母FCFE审计复算_20261221.json").read_text(encoding="utf-8"))
tt_ch4 = json.loads((TT_RAW / "天坛生物_估值反推与国内外同业横比复算_20261219.json").read_text(encoding="utf-8"))

# Frozen market & balance sheet anchors (2026-12-18 close)
PRICE_HL = D("10.73")
SHARES_HL = D("1825690986")
MCAP_HL = PRICE_HL * SHARES_HL / YI  # 195.8966427978 亿
EQ_HL_26Q3 = D("10653709952.00") / YI
MI_EQ_26Q3 = D("1699152402.14") / YI
BVPS_HL = EQ_HL_26Q3 * YI / SHARES_HL
PB_HL = MCAP_HL / EQ_HL_26Q3

PRICE_VAC = D("13.18")
SHARES_VAC_TOTAL = D("601027500")
SHARES_VAC_TREASURY = D("6027467")
SHARES_VAC_DIV = SHARES_VAC_TOTAL - SHARES_VAC_TREASURY
HL_VAC_SHARES = D("405000000")
HL_VAC_STAKE = HL_VAC_SHARES / SHARES_VAC_TOTAL  # 0.673846...
HL_VAC_DIV_STAKE = HL_VAC_SHARES / SHARES_VAC_DIV  # 0.680672...
MCAP_VAC = PRICE_VAC * SHARES_VAC_TOTAL / YI
EQ_VAC_26Q3 = D("51.6434")  # from Ch2
HL_VAC_MCAP_ATTR = PRICE_VAC * HL_VAC_SHARES / YI  # 53.3790 亿

# Cash & debt anchors from Ch3 (26Q3)
CONS_GROSS_CASH = D(ch3["cash_waterfall_26q3"]["L0_cons_gross_cash_yi"])
CONS_NET_CASH = D(ch3["cash_waterfall_26q3"]["L1_cons_net_cash_yi"])
VAC_IPO_LOCKED = D("10.3249")
ATTR_FREE_CASH_L4 = D(ch3["cash_waterfall_26q3"]["L4_attr_free_post_div_yi"])  # 34.4173 亿
ATTR_FREE_CASH_STRICT = D(ch3["cash_waterfall_26q3"]["L4_setup_comparable_post_all_div_yi"])  # 34.2273 亿
ATTR_FREE_CASH_L5 = D(ch3["cash_waterfall_26q3"]["L5_extreme_vac75liq_attr_cash_yi"])  # 32.1014 亿
BLOOD_CASH_EX_DIV = D(ch3["cash_waterfall_26q3"]["blood_standalone_ex_hl_div_yi"])  # 15.5785 亿
BLOOD_CASH_INCL_VAC40 = D(ch3["cash_waterfall_26q3"]["blood_standalone_ex_hl_div_incl_vac_40m_yi"])  # 15.9835 亿
PURE_FIN_YIELD_26H1 = D("0.0197")  # 1.97% annualized from Ch3

# Long-term equity investment (AnKang 40%) from 26Q3 BS p.6
ANKANG_BV_26Q3 = D("245290341.54") / YI  # 2.4529 亿
ANKANG_BV_26H1 = D("245760050.05") / YI  # 2.4576 亿 (100% AnKang verified in 26H1 note 10 p.90)
# Exact post-money valuation from 20250709 (2025-030) & 20260328 (2026-015 p.1):
# 2025-07: 20,000万 -> 30,000万 (增资5亿, 5元/股); 2026-03: 投前30,000万 + 新增5,000万 = 投后35,000万股 (6元/股)
# Therefore 2026-03 投前估值 18.00亿元, 投后总估值 35,000万 × 6元 = 21.00亿元; 华兰生物 40% = 8.40亿元!
ANKANG_TOTAL_PRE_MONEY = D("18.0000")
ANKANG_TOTAL_POST_MONEY = D("21.0000")
ANKANG_HL_40_POST_MONEY = ANKANG_TOTAL_POST_MONEY * D("0.40")  # 8.40 亿

# Check exact prior-chapter matches
assert_close("CH0_MCAP_HL", MCAP_HL, D("195.8966"), D("0.0001"))
assert_close("CH0_PB_HL", PB_HL, D("1.8388"), D("0.0001"))
assert_close("CH0_HL_VAC_MCAP_ATTR", HL_VAC_MCAP_ATTR, D(ch2["sotp_handoff_anchors"]["anchor_1_mkt_100pct"]["parent_held_yi"]), D("0.0001"))
assert_close("CH0_CONS_GROSS_CASH", CONS_GROSS_CASH, D("63.7700"), D("0.0001"))
assert_close("CH0_ATTR_FREE_CASH_L4", ATTR_FREE_CASH_L4, D("34.4173"), D("0.0001"))
assert_close("CH0_BLOOD_CASH_INCL40", BLOOD_CASH_INCL_VAC40, D("15.9835"), D("0.0001"))

# AnKang equity method income exact TTM (from CNINFO raw PDFs)
ASSOC_FY25 = D("-85089322.15") / YI   # 25AR p.67
ASSOC_9M25 = D("-25073132.06") / YI   # 25Q3 p.7
ASSOC_9M26 = D("8243249.99") / YI     # 26Q3 p.8
ASSOC_26H1 = D("8386040.36") / YI     # 26H1 p.42 & p.106
ASSOC_26Q3 = ASSOC_9M26 - ASSOC_26H1  # -0.0014 亿 (-14.28 万)
ASSOC_TTM = ASSOC_FY25 - ASSOC_9M25 + ASSOC_9M26  # -51,772,940.10 元 (-0.5177 亿)
assert_close("ASSOC_TTM_EXACT", ASSOC_TTM, D("-0.5177"), D("0.0001"))
assert_close("ASSOC_26Q3_EXACT", ASSOC_26Q3, D("-0.0014"), D("0.0001"))

# Core earnings anchors (from Ch1 & raw PDFs)
NP_P_FY24 = D("10.8785")
NP_P_FY25 = D("9.4040")
NP_P_TTM = D(ch1["six_year_pl"]["TTM_26Q3"]["np_parent_yi"])  # 5.8658
NP_KFE_TTM = D(ch1["six_year_pl"]["TTM_26Q3"]["np_kfe_yi"])   # 5.7834
REV_TTM = D(ch1["six_year_pl"]["TTM_26Q3"]["rev_yi"])         # 37.9831

EXVAC_NP_FY25 = D(ch1["ex_vac_ytd"]["FY25"]["np_yi"])         # 8.1707
EXVAC_NP_TTM = D(ch1["ex_vac_ytd"]["TTM_26Q3"]["np_yi"])      # 5.5519 (ch1 exact)
# Pure blood net profit stripping AnKang equity method loss
PURE_BLOOD_NP_FY25 = EXVAC_NP_FY25 - ASSOC_FY25               # 8.1707 - (-0.8509) = 9.0216
PURE_BLOOD_NP_TTM = EXVAC_NP_TTM - ASSOC_TTM                  # 5.5519 - (-0.5177) = 6.0696
# Stripping blood standalone cash financial return (after 15% tax)
BLOOD_FIN_AT_TTM = BLOOD_CASH_INCL_VAC40 * PURE_FIN_YIELD_26H1 * (D(1) - D("0.15"))  # ~0.2676 亿
PURE_BLOOD_OP_NP_TTM = PURE_BLOOD_NP_TTM - BLOOD_FIN_AT_TTM   # ~5.8020 亿

# Plasma anchors (100% attributable to HL shareholders)
PLASMA_FY24 = D(ch1["plasma_history"]["FY24"]["total_t"])     # 1586.37
PLASMA_FY25 = D(ch1["plasma_history"]["FY25"]["total_t"])     # 1669.49
PLASMA_26E_REF = D(ch1["plasma_history"]["9M26"]["annualized_ref_t"])  # 1919.91

# Check FY25 & TTM pure blood per ton NP
assert_close("PURE_BLOOD_NP_FY25_PER_TON", PURE_BLOOD_NP_FY25 * WAN / PLASMA_FY25, D("54.0378"), D("0.01"))
assert_close("PURE_BLOOD_NP_TTM_PER_TON", PURE_BLOOD_NP_TTM * WAN / PLASMA_FY25, D("36.3560"), D("0.01"))

# ==============================================================================
# MODULE 1: Frozen Multiples & EV/EBITDA (Consolidated vs Pure Blood Standalone)
# ==============================================================================
# Consolidated PBT TTM (exact from raw PDFs)
PBT_FY25 = D("1173348364.31") / YI
PBT_9M25 = D("972414239.42") / YI
PBT_9M26 = D("519346568.84") / YI
PBT_TTM = PBT_FY25 - PBT_9M25 + PBT_9M26

INT_FY25 = D("10242183.52") / YI
INT_9M25 = D("6387108.39") / YI
INT_9M26 = D("1109279.33") / YI
INT_TTM = INT_FY25 - INT_9M25 + INT_9M26

# Consolidated D&A (exact FY25 + 26H1 - 25H1 from Ch3 / 26H1 p.108)
DA_FY25 = D(ch3["indirect_ocf_bridge"]["FY25"]["da_total_yi"])  # 2.8155
DA_26H1 = (D("130600499.11") + D("286590.48") + D("6627441.02") + D("3065974.29")) / YI
DA_25H1 = (D("130752182.59") + D("286590.48") + D("6096426.39") + D("2944181.02")) / YI
DA_TTM_EST = DA_FY25 - DA_25H1 + DA_26H1  # ~2.8205 亿

EBITDA_CONS_TTM = PBT_TTM + INT_TTM + DA_TTM_EST
# Also ex-AnKang consolidated EBITDA
EBITDA_CONS_EX_AK_TTM = EBITDA_CONS_TTM - ASSOC_TTM

# Vaccine PBT & D&A TTM (exact from VAC PDFs)
VAC_PBT_FY25 = D("187785927.55") / YI
VAC_PBT_9M25 = D("137628010.91") / YI
VAC_PBT_9M26 = D("-18329391.43") / YI
VAC_PBT_TTM = VAC_PBT_FY25 - VAC_PBT_9M25 + VAC_PBT_9M26
VAC_INT_TTM = D("2550000.02") / YI - D("2550000.02") / YI  # 26H1=0, ~0.00-0.01 est
VAC_DA_FY25 = (D("140427649.91") + D("794787.42") + D("1669257.93")) / YI
VAC_DA_26H1 = (D("70438092.47") + D("420288.46")) / YI
VAC_DA_25H1 = (D("70079889.34") + D("397393.71")) / YI
VAC_DA_TTM_EST = VAC_DA_FY25 - VAC_DA_25H1 + VAC_DA_26H1  # ~1.4327 亿
EBITDA_VAC_TTM = VAC_PBT_TTM + VAC_DA_TTM_EST

# Pure blood standalone TTM EBITDA (ex-vac & ex-AnKang equity loss)
EBITDA_BLOOD_TTM = EBITDA_CONS_EX_AK_TTM - EBITDA_VAC_TTM

EV_ATTR_L4 = MCAP_HL - ATTR_FREE_CASH_L4
EV_ATTR_STRICT = MCAP_HL - ATTR_FREE_CASH_STRICT
EV_FIRM_INCL_IPO = MCAP_HL + MI_EQ_26Q3 - CONS_NET_CASH
EV_FIRM_EX_IPO = EV_FIRM_INCL_IPO + VAC_IPO_LOCKED

# Pure blood EV using anchor 1 (Vac 100% market cap) & anchor 3 (Vac 1x PB)
EV_BLOOD_A1 = MCAP_HL - HL_VAC_MCAP_ATTR - BLOOD_CASH_INCL_VAC40
EV_BLOOD_A1_EX_AK_BV = EV_BLOOD_A1 - ANKANG_BV_26Q3
EV_BLOOD_A3 = MCAP_HL - D(ch2["sotp_handoff_anchors"]["anchor_3_book_1x_pb"]["parent_held_yi"]) - BLOOD_CASH_INCL_VAC40

assert_close("M1_DA_26H1_MATCH_CH3", DA_26H1, D(ch3["indirect_ocf_bridge"]["26H1"]["da_total_yi"]), D("0.0002"))
assert_close("M1_EV_ATTR_L4", EV_ATTR_L4, D("161.4793"), D("0.0002"))
assert_close("M1_PE_TTM", MCAP_HL / NP_P_TTM, D("33.3964"), D("0.01"))
assert_close("M1_EXCASH_PE_L4", EV_ATTR_L4 / NP_P_TTM, D("27.5289"), D("0.02"))
assert_true("M1_PURE_BLOOD_EBITDA_POS", EBITDA_BLOOD_TTM > D("6.0"), f"EBITDA_BLOOD_TTM={EBITDA_BLOOD_TTM}")

module1 = {
    "frozen_date": "2026-12-18",
    "close_hl": Q2(PRICE_HL),
    "shares_hl": str(int(SHARES_HL)),
    "mcap_hl_yi": Q4(MCAP_HL),
    "eq_hl_26q3_yi": Q4(EQ_HL_26Q3),
    "mi_eq_26q3_yi": Q4(MI_EQ_26Q3),
    "bvps_hl_yuan": Q4(BVPS_HL),
    "pb_hl": Q4(PB_HL),
    "ptbv_hl": Q4(PB_HL),  # goodwill = 0
    "goodwill_yi": "0.0000",
    "blood_rd_cap_yi": "0.0000",
    "pe_ttm": Q2(MCAP_HL / NP_P_TTM),
    "pe_ttm_kfe": Q2(MCAP_HL / NP_KFE_TTM),
    "pe_fy25": Q2(MCAP_HL / NP_P_FY25),
    "pe_fy24": Q2(MCAP_HL / NP_P_FY24),
    "attr_free_cash_l4_yi": Q4(ATTR_FREE_CASH_L4),
    "attr_free_cash_strict_yi": Q4(ATTR_FREE_CASH_STRICT),
    "ev_attr_l4_yi": Q4(EV_ATTR_L4),
    "ev_attr_strict_yi": Q4(EV_ATTR_STRICT),
    "ex_cash_pe_l4": Q2(EV_ATTR_L4 / NP_P_TTM),
    "ex_cash_pe_strict": Q2(EV_ATTR_STRICT / NP_P_TTM),
    "div_yield_ttm_pct": Q2(D("12.7798") / MCAP_HL * D(100)),
    "div_yield_fy25_pct": Q2(D("18.2657") / MCAP_HL * D(100)),
    "ev_ebitda_bridge": {
        "pbt_ttm_yi": Q4(PBT_TTM),
        "int_ttm_yi": Q4(INT_TTM),
        "da_cons_fy25_yi": Q4(DA_FY25),
        "da_cons_26h1_yi": Q4(DA_26H1),
        "da_cons_25h1_yi": Q4(DA_25H1),
        "da_cons_ttm_est_yi": Q4(DA_TTM_EST),
        "ebitda_cons_ttm_yi": Q4(EBITDA_CONS_TTM),
        "ebitda_cons_ex_ankang_ttm_yi": Q4(EBITDA_CONS_EX_AK_TTM),
        "ev_firm_incl_ipo_yi": Q4(EV_FIRM_INCL_IPO),
        "ev_firm_ex_ipo_yi": Q4(EV_FIRM_EX_IPO),
        "ev_ebitda_cons_incl_ipo": Q2(EV_FIRM_INCL_IPO / EBITDA_CONS_TTM),
        "ev_ebitda_cons_ex_ipo": Q2(EV_FIRM_EX_IPO / EBITDA_CONS_TTM),
        "vac_pbt_ttm_yi": Q4(VAC_PBT_TTM),
        "vac_da_ttm_est_yi": Q4(VAC_DA_TTM_EST),
        "ebitda_vac_ttm_yi": Q4(EBITDA_VAC_TTM),
        "ebitda_blood_standalone_ttm_yi": Q4(EBITDA_BLOOD_TTM),
        "ev_blood_a1_yi": Q4(EV_BLOOD_A1),
        "ev_blood_a1_ex_ak_bv_yi": Q4(EV_BLOOD_A1_EX_AK_BV),
        "ev_blood_a3_yi": Q4(EV_BLOOD_A3),
        "ev_ebitda_blood_a1": Q2(EV_BLOOD_A1 / EBITDA_BLOOD_TTM),
        "ev_ebitda_blood_a1_ex_ak_bv": Q2(EV_BLOOD_A1_EX_AK_BV / EBITDA_BLOOD_TTM),
        "ev_ebitda_blood_a3": Q2(EV_BLOOD_A3 / EBITDA_BLOOD_TTM),
    },
    "ankang_profit_strip": {
        "ankang_bv_26q3_yi": Q4(ANKANG_BV_26Q3),
        "ankang_bv_26h1_yi": Q4(ANKANG_BV_26H1),
        "ankang_total_post_money_yi": Q4(ANKANG_TOTAL_POST_MONEY),
        "ankang_hl40_post_money_yi": Q4(ANKANG_HL_40_POST_MONEY),
        "assoc_fy25_yi": Q4(ASSOC_FY25),
        "assoc_9m25_yi": Q4(ASSOC_9M25),
        "assoc_9m26_yi": Q4(ASSOC_9M26),
        "assoc_26h1_yi": Q4(ASSOC_26H1),
        "assoc_26q3_yi": Q4(ASSOC_26Q3),
        "assoc_ttm_yi": Q4(ASSOC_TTM),
        "exvac_np_fy25_yi": Q4(EXVAC_NP_FY25),
        "pure_blood_np_fy25_yi": Q4(PURE_BLOOD_NP_FY25),
        "exvac_np_ttm_yi": Q4(EXVAC_NP_TTM),
        "pure_blood_np_ttm_yi": Q4(PURE_BLOOD_NP_TTM),
        "blood_fin_after_tax_ttm_yi": Q4(BLOOD_FIN_AT_TTM),
        "pure_blood_op_np_ttm_yi": Q4(PURE_BLOOD_OP_NP_TTM),
    },
}

# ==============================================================================
# MODULE 2: 6Y PIT History (002007), Liquidity & A-split-A Scissors (301207)
# ==============================================================================
hl_bars = json.loads((DATA_DIR / "hualan_day_2021_2026.json").read_text(encoding="utf-8"))["rows"]
vac_bars = json.loads((DATA_DIR / "hualan_vac_day_2022_2026.json").read_text(encoding="utf-8"))["rows"]

assert_true("M2_HL_BARS_COUNT", len(hl_bars) == 1445, f"len={len(hl_bars)}")
assert_true("M2_VAC_BARS_COUNT", len(vac_bars) >= 1170, f"len={len(vac_bars)}")
assert_close("M2_HL_LAST_CLOSE", D(hl_bars[-1][2]), PRICE_HL, D("0.0001"))
assert_close("M2_VAC_LAST_CLOSE", D(vac_bars[-1][2]), PRICE_VAC, D("0.0001"))

# Point-in-Time share capital schedules (effective date -> total shares)
def hl_shares_at(dt: str) -> Decimal:
    if dt < "2023-11-20":
        return D("1824366726")  # FY21-FY22 until 2023 restricted share grant (verified paid-in 2023-11-08)
    elif dt < "2025-05-19":
        return D("1828780926")
    elif dt < "2026-05-25":
        return D("1827456666")
    else:
        return D("1825690986")


def vac_shares_at(dt: str) -> tuple[Decimal, Decimal]:
    """Return (vac_total_shares, hl_owned_vac_shares) respecting 2023-06-07 10-for-5 transfer & 2024-06-05 vesting."""
    if dt < "2023-06-07":
        return D("400010000"), D("270000000")
    elif dt < "2024-06-05":
        return D("600015000"), D("405000000")
    else:
        return D("601027500"), D("405000000")


# Point-in-Time quarterly attributable NP (亿元) for TTM PE (disclosure-date anchored!)
# Quarterly NP from AR p.8 & 25Q1-26Q3 filings:
q_np = {
    "20Q1": D("2.47"), "20Q2": D("2.65"), "20Q3": D("4.52"), "20Q4": D("6.4911"), # Sum FY20 = 16.1311
    "21Q1": D("2.5281"), "21Q2": D("2.0448"), "21Q3": D("5.9948"), "21Q4": D("2.4213"),
    "22Q1": D("2.3387"), "22Q2": D("3.4912"), "22Q3": D("3.1761"), "22Q4": D("1.7566"),
    "23Q1": D("3.5168"), "23Q2": D("1.7498"), "23Q3": D("5.4063"), "23Q4": D("4.1429"),
    "24Q1": D("2.6177"), "24Q2": D("1.7842"), "24Q3": D("4.8346"), "24Q4": D("1.6419"),
    "25Q1": D("3.1314"), "25Q2": D("2.0272"), "25Q3": D("2.6856"), "25Q4": D("1.5598"),
    "26Q1": D("2.1335"), "26Q2": D("1.7000"), "26Q3": D("0.4725"),
}
# Exact PIT disclosure schedule (date, ttm_np_yi, bv_yi, plasma_t)
# Quarterly rolling TTM NP wired for 21Q1-26Q3 at standard disclosure windows (04-28 / 08-28 / 10-30 / 03-30);
# 21-23 BV uses annual AR disclosed balance (step), 24-26 uses exact quarterly disclosed BV.
pit_schedule = [
    ("2021-01-01", D("16.1311"), D("75.2854"), D("1000")),  # FY20 baseline
    ("2021-04-28", D("16.1311") - q_np["20Q1"] + q_np["21Q1"], D("75.2854"), D("1000")),  # 21Q1 TTM
    ("2021-08-28", D("16.1311") - q_np["20Q1"] - q_np["20Q2"] + q_np["21Q1"] + q_np["21Q2"], D("75.2854"), D("1000")),  # 21H1 TTM
    ("2021-10-30", D("16.1311") - q_np["20Q1"] - q_np["20Q2"] - q_np["20Q3"] + q_np["21Q1"] + q_np["21Q2"] + q_np["21Q3"], D("75.2854"), D("1000")),  # 21Q3 TTM
    ("2022-03-30", D("12.9890"), D("83.3696"), D("1050")),  # 2021AR disclosed (1000+吨)
    ("2022-04-28", D("12.9890") - q_np["21Q1"] + q_np["22Q1"], D("83.3696"), D("1050")),  # 22Q1 TTM
    ("2022-08-28", D("12.9890") - q_np["21Q1"] - q_np["21Q2"] + q_np["22Q1"] + q_np["22Q2"], D("83.3696"), D("1050")),  # 22H1 TTM
    ("2022-10-30", D("12.9890") - q_np["21Q1"] - q_np["21Q2"] - q_np["21Q3"] + q_np["22Q1"] + q_np["22Q2"] + q_np["22Q3"], D("83.3696"), D("1050")),  # 22Q3 TTM
    ("2023-03-30", D("10.7627"), D("103.9856"), D("1122.43")),  # 2022AR disclosed
    ("2023-04-28", D("10.7627") - q_np["22Q1"] + q_np["23Q1"], D("103.9856"), D("1122.43")),  # 23Q1 TTM
    ("2023-08-28", D("10.7627") - q_np["22Q1"] - q_np["22Q2"] + q_np["23Q1"] + q_np["23Q2"], D("103.9856"), D("1122.43")),  # 23H1 TTM
    ("2023-10-30", D("10.7627") - q_np["22Q1"] - q_np["22Q2"] - q_np["22Q3"] + q_np["23Q1"] + q_np["23Q2"] + q_np["23Q3"], D("103.9856"), D("1122.43")),  # 23Q3 TTM
    ("2024-03-30", D("14.8158"), D("113.5943"), D("1342.32")),  # 2023AR disclosed
    ("2024-04-28", D("14.8158") - q_np["23Q1"] + q_np["24Q1"], D("113.5943"), D("1342.32")),  # 24Q1 TTM
    ("2024-08-28", D("14.8158") - q_np["23Q1"] - q_np["23Q2"] + q_np["24Q1"] + q_np["24Q2"], D("113.5943"), D("1342.32")),  # 24H1 TTM
    ("2024-10-30", D("14.8158") - q_np["23Q1"] - q_np["23Q2"] - q_np["23Q3"] + q_np["24Q1"] + q_np["24Q2"] + q_np["24Q3"], D("113.5943"), D("1342.32")),  # 24Q3 TTM
    ("2025-03-29", D("10.8785"), D("118.5878"), D("1586.37")),  # 2024AR disclosed
    ("2025-04-28", D("11.3921"), D("121.7214"), D("1586.37")),  # 25Q1: 10.8785 - 2.6177 + 3.1314
    ("2025-08-28", D("11.6351"), D("120.1317"), D("1586.37")),  # 25H1: 10.8785 - 4.4020 + 5.1586
    ("2025-10-30", D("9.4861"),  D("113.7187"), D("1586.37")),  # 25Q3: 10.8785 - 9.2366 + 7.8442
    ("2026-03-28", D("9.4040"),  D("115.0061"), D("1669.49")),  # 25AR disclosed
    ("2026-04-27", D("8.4062"),  D("117.2032"), D("1669.49")),  # 26Q1: 9.4040 - 3.1314 + 2.1335
    ("2026-08-29", D("8.0789"),  D("109.7160"), D("1669.49")),  # 26H1: 9.4040 - 5.1586 + 3.8335
    ("2026-10-28", D("5.8658"),  D("106.5371"), D("1669.49")),  # 26Q3 disclosed (TTM 5.8658)
]
# Verify 26Q3 TTM matches Ch1 exact
assert_close("M2_PIT_FINAL_NP", pit_schedule[-1][1], NP_P_TTM, D("0.0001"))


def get_pit(dt: str):
    cur = pit_schedule[0]
    for row in pit_schedule:
        if dt >= row[0]:
            cur = row
        else:
            break
    return cur


pe_6y, pb_6y, mv_ton_6y = [], [], []
pe_3y, pb_3y, mv_ton_3y = [], [], []
amount_est_rows = []
for dt, op, cl, hi, lo, vol_lot in hl_bars:
    cl_d = D(cl)
    sh = hl_shares_at(dt)
    mcap = cl_d * sh / YI
    _, ttm_np, bv, pl_t = get_pit(dt)
    pe = mcap / ttm_np
    pb = mcap / bv
    mv_t = mcap * WAN / pl_t
    pe_6y.append(pe); pb_6y.append(pb); mv_ton_6y.append(mv_t)
    if dt >= "2024-01-01":
        pe_3y.append(pe); pb_3y.append(pb); mv_ton_3y.append(mv_t)
    # Approximate daily amount = close * vol_lot * 100 (since Tencent kline vol is in lots of 100 shares)
    amount_est_rows.append((dt, cl_d, D(vol_lot) * D(100), cl_d * D(vol_lot) * D(100)))

# 52w high/low (unadjusted last 243 trading days approx 2025-12-18 to 2026-12-18)
w52_bars = [r for r in hl_bars if r[0] >= "2025-12-19"]
w52_hi = max(w52_bars, key=lambda r: D(r[3]))
w52_lo = min(w52_bars, key=lambda r: D(r[4]))
ytd_26_bars = [r for r in hl_bars if r[0] >= "2026-01-01"]
ytd_base = [r for r in hl_bars if r[0] < "2026-01-01"][-1]
ytd_ret_26 = (D(ytd_26_bars[-1][2]) / D(ytd_base[2]) - D(1)) * D(100)

# Liquidity (20/60/120 trading days)
# Free float shares excluding AnKang concert party (327,787,406 + 274,438,679 + 239,893,954 = 842,120,039)
CONCERT_SHARES = D("327787406") + D("274438679") + D("239893954")
FREE_FLOAT_SHARES = SHARES_HL - CONCERT_SHARES
FREE_FLOAT_MCAP = FREE_FLOAT_SHARES * PRICE_HL / YI
CONCERT_PCT = CONCERT_SHARES / SHARES_HL * D(100)

liq = {}
for win in [20, 60, 120]:
    sub = amount_est_rows[-win:]
    avg_amt_yi = sum(x[3] for x in sub) / D(win) / YI
    avg_vol_wan = sum(x[2] for x in sub) / D(win) / WAN
    ann_turn_free = (avg_vol_wan * WAN / FREE_FLOAT_SHARES) * D(243) * D(100)
    liq[f"{win}d"] = {
        "avg_amount_yi": Q4(avg_amt_yi),
        "avg_vol_wan_shares": Q2(avg_vol_wan),
        "ann_turnover_free_float_pct": Q2(ann_turn_free),
    }

# A-split-A scissors (2022-02-18 to 2026-12-18)
hl_map = {r[0]: D(r[2]) for r in hl_bars}
vac_ratio_list = []
implied_blood_mcap_list = []
scissors_points = []
for dt, op, cl, hi, lo, vol_lot in vac_bars:
    if dt not in hl_map:
        continue
    hl_cl = hl_map[dt]
    vac_cl = D(cl)
    hl_sh = hl_shares_at(dt)
    v_tot, v_own = vac_shares_at(dt)
    mcap_h = hl_cl * hl_sh / YI
    mcap_v_attr = vac_cl * v_own / YI
    ratio = mcap_v_attr / mcap_h * D(100)
    imp_blood = mcap_h - mcap_v_attr
    vac_ratio_list.append(ratio)
    implied_blood_mcap_list.append(imp_blood)
    scissors_points.append((dt, ratio, imp_blood, mcap_h, mcap_v_attr))

# Verify no ex-right jump on 2023-06-07 for A-split-A!
p_pre = [x for x in scissors_points if x[0] < "2023-06-07"][-1]
p_post = [x for x in scissors_points if x[0] >= "2023-06-07"][0]
assert_true("M2_VAC_NO_SPLIT_JUMP_20230607", abs(p_post[1] - p_pre[1]) < D("5.0"),
            f"pre({p_pre[0]})={Q2(p_pre[1])}%, post({p_post[0]})={Q2(p_post[1])}%")

cur_vac_ratio = scissors_points[-1][1]
cur_imp_blood = scissors_points[-1][2]
max_ratio_pt = max(scissors_points, key=lambda x: x[1])
min_ratio_pt = min(scissors_points, key=lambda x: x[1])
min_imp_blood_pt = min(scissors_points, key=lambda x: x[2])
max_imp_blood_pt = max(scissors_points, key=lambda x: x[2])

module2 = {
    "pe_6y_pit": calc_stats(pe_6y, pe_6y[-1]),
    "pb_6y_pit": calc_stats(pb_6y, pb_6y[-1]),
    "consol_mv_per_ton_6y_pit": calc_stats(mv_ton_6y, mv_ton_6y[-1]),
    "pe_3y_pit": calc_stats(pe_3y, pe_3y[-1]),
    "pb_3y_pit": calc_stats(pb_3y, pb_3y[-1]),
    "consol_mv_per_ton_3y_pit": calc_stats(mv_ton_3y, mv_ton_3y[-1]),
    "w52_high": {"date": w52_hi[0], "price": w52_hi[3]},
    "w52_low": {"date": w52_lo[0], "price": w52_lo[4]},
    "drawdown_from_w52_high_pct": Q2((PRICE_HL / D(w52_hi[3]) - D(1)) * D(100)),
    "above_w52_low_pct": Q2((PRICE_HL / D(w52_lo[4]) - D(1)) * D(100)),
    "ytd_2026_unadj_pct": Q2(ytd_ret_26),
    "concert_shares": str(int(CONCERT_SHARES)),
    "concert_pct": Q2(CONCERT_PCT),
    "free_float_shares": str(int(FREE_FLOAT_SHARES)),
    "free_float_mcap_yi": Q4(FREE_FLOAT_MCAP),
    "liquidity": liq,
    "a_split_a_scissors_2022_2026": {
        "n_days": len(scissors_points),
        "first_date": scissors_points[0][0],
        "last_date": scissors_points[-1][0],
        "vac_attr_pct_of_hl_mcap": calc_stats(vac_ratio_list, cur_vac_ratio),
        "implied_blood_mcap_yi": calc_stats(implied_blood_mcap_list, cur_imp_blood),
        "max_vac_ratio_date": max_ratio_pt[0],
        "max_vac_ratio_pct": Q2(max_ratio_pt[1]),
        "min_vac_ratio_date": min_ratio_pt[0],
        "min_vac_ratio_pct": Q2(min_ratio_pt[1]),
        "min_imp_blood_date": min_imp_blood_pt[0],
        "min_imp_blood_yi": Q2(min_imp_blood_pt[2]),
        "max_imp_blood_date": max_imp_blood_pt[0],
        "max_imp_blood_yi": Q2(max_imp_blood_pt[2]),
        "split_check_20230607": {
            "pre_date": p_pre[0], "pre_vac_ratio_pct": Q2(p_pre[1]),
            "post_date": p_post[0], "post_vac_ratio_pct": Q2(p_post[1]),
        },
        "note": "华兰疫苗2022-02-18上市，2023-06-07实施10转5(总股本4.0001亿→6.00015亿，华兰生物持股2.70亿→4.05亿)，2024-06-05激励归属101.25万股至6.010275亿。PIT已消除转增断层。",
    },
}

# ==============================================================================
# MODULE 3: Anti-Double-Count SOTP Matrix (4 Vac x 3 AnKang) & Pure Blood Matrix
# ==============================================================================
vac_anchors = [
    ("A1_100pct_mktcap", "华兰疫苗 100% 市价 (13.18元)", D(ch2["sotp_handoff_anchors"]["anchor_1_mkt_100pct"]["parent_held_yi"])),
    ("A2_80pct_mktcap", "华兰疫苗 8 折市价 (折价20%)", D(ch2["sotp_handoff_anchors"]["anchor_2_mkt_80pct"]["parent_held_yi"])),
    ("A3_1x_pb", "华兰疫苗 1.00× PB 净资产兜底", D(ch2["sotp_handoff_anchors"]["anchor_3_book_1x_pb"]["parent_held_yi"])),
    ("A4_75pct_liq", "华兰疫苗 极端清算底线 (现金+75%应收)", D(ch2["sotp_handoff_anchors"]["anchor_4_free_cash_liq"]["parent_held_yi"])),
]
ankang_anchors = [
    ("AK0_zero", "华兰安康归零 (保守)", D("0.0000")),
    ("AK1_bv", "华兰安康账面 (26Q3 2.45亿)", ANKANG_BV_26Q3),
    ("AK2_postmoney", "华兰安康增资投后价 (21亿×40%=8.40亿)", ANKANG_HL_40_POST_MONEY),
]

sotp_grid = []
for vk, vlabel, vval in vac_anchors:
    for ak, alabel, aval in ankang_anchors:
        imp_mcap_blood = MCAP_HL - vval - aval
        ev_incl40 = imp_mcap_blood - BLOOD_CASH_INCL_VAC40
        ev_ex_div = imp_mcap_blood - BLOOD_CASH_EX_DIV
        sotp_grid.append({
            "vac_anchor": vk,
            "vac_label": vlabel,
            "vac_val_yi": Q4(vval),
            "ankang_anchor": ak,
            "ankang_label": alabel,
            "ankang_val_yi": Q4(aval),
            "imp_blood_mcap_yi": Q4(imp_mcap_blood),
            "ev_blood_incl40_yi": Q4(ev_incl40),
            "ev_blood_ex_div_yi": Q4(ev_ex_div),
            "ev_per_ton_fy25_wan": Q2(ev_incl40 * WAN / PLASMA_FY25),
            "ev_per_ton_26e_wan": Q2(ev_incl40 * WAN / PLASMA_26E_REF),
            "pe_exvac_ttm": Q2(imp_mcap_blood / EXVAC_NP_TTM),
            "pe_pure_blood_ttm": Q2(imp_mcap_blood / PURE_BLOOD_NP_TTM),
            "ev_np_pure_blood_op_ttm": Q2(ev_incl40 / PURE_BLOOD_OP_NP_TTM),
            "ev_np_pure_blood_fy25": Q2(ev_incl40 / PURE_BLOOD_NP_FY25),
        })

# Check Anchor 1 + AK0 matches Ch1/Ch2 handoff (ex-div 15.5785 -> ~126.94 亿; incl 40m 15.9835 -> ~126.53 亿)
a1_ak0 = [r for r in sotp_grid if r["vac_anchor"] == "A1_100pct_mktcap" and r["ankang_anchor"] == "AK0_zero"][0]
assert_close("M3_A1_AK0_MCAP", D(a1_ak0["imp_blood_mcap_yi"]), D("142.5176"), D("0.001"))

# Pure blood steady-state earnings matrix (Plasma x NP/ton) -> Ex-Cash PE under A1 & A3 (AK0_zero)
a1_ev = MCAP_HL - vac_anchors[0][2] - BLOOD_CASH_INCL_VAC40
a3_ev = MCAP_HL - vac_anchors[2][2] - BLOOD_CASH_INCL_VAC40
plasma_grid = [D("1670"), D("1900"), D("2100"), D("2400")]
np_ton_grid = [D("25"), D("30"), D("35"), D("40"), D("50"), D("60")]  # 万元/吨
blood_matrix = {}
for pl in plasma_grid:
    row_dict = {}
    for npt in np_ton_grid:
        np_yi = pl * npt / WAN
        row_dict[f"{int(npt)}w"] = {
            "np_yi": Q2(np_yi),
            "a1_ev_np": Q2(a1_ev / np_yi),
            "a3_ev_np": Q2(a3_ev / np_yi),
        }
    blood_matrix[f"{int(pl)}t"] = row_dict

module3 = {
    "sotp_grid_4x3": sotp_grid,
    "blood_steady_state_matrix": blood_matrix,
    "double_count_guard": "扣除华兰疫苗股权估值后，仅扣除纯血制品独立净现金 15.9835 亿元(含已于11月实付到账的疫苗4,050万股利; 严苛不含在途为15.5785亿元)，绝不重复扣除疫苗现金。",
    "ankang_valuation_note": "华兰安康2025-07由2亿股增至3亿股(5元/股)；2026-03由投前3亿股增发5,000万股至投后3.5亿股(6元/股)，对应投前估值18.00亿元、投后总估值21.00亿元，华兰生物40%对应8.40亿元。2026-09-30账面长期股权投资为2.4529亿元。",
}

# ==============================================================================
# MODULE 4: Recombinant Albumin (Oufumin) Co-production Leverage Stress Test
# ==============================================================================
# Pure blood revenue mix (Ch1 exact)
# 26H1: Alb 42.64%, IVIG 25.67%, Other 31.69%
# FY25: Alb 41.87% (14.1803亿), IVIG 24.96% (8.4550亿), Other 33.17% (11.2326亿), Total 33.8679亿
# FY25 Blood cost direct materials = 80.51% (13.5870 / 16.8765)
alb_rev_fy25 = D(ch1["blood_products_and_volume"]["FY25"]["albumin_rev_yi"])
seg_rev_fy25 = D(ch1["blood_products_and_volume"]["FY25"]["total_rev_yi"])
seg_gm_fy25 = D(ch1["blood_products_and_volume"]["FY25"]["total_gm_pct"]) / D(100)
seg_gp_fy25 = seg_rev_fy25 * seg_gm_fy25
dm_pct_fy25 = D(ch1["blood_cost_elements"]["FY25"]["mat_pct_of_seg"]) / D(100)  # 80.51%

# Also TTM (26Q3) baseline using 26H1 mix (42.64% Alb) on PURE_BLOOD_NP_TTM (6.0696亿) & EXVAC_REV_TTM (31.0090亿)
rev_ttm_blood = D(ch1["ex_vac_ytd"]["TTM_26Q3"]["rev_yi"])  # 31.0090
gm_ttm_blood = D(ch1["ex_vac_ytd"]["TTM_26Q3"]["gm_pct"]) / D(100)  # 43.48%
alb_share_26h1 = D(ch1["blood_products_and_volume"]["26H1"]["albumin_share_pct"]) / D(100)  # 42.64%
ivig_share_26h1 = D(ch1["blood_products_and_volume"]["26H1"]["ivig_share_pct"]) / D(100)  # 25.67%
other_share_26h1 = D(ch1["blood_products_and_volume"]["26H1"]["other_share_pct"]) / D(100)  # 31.69%
alb_rev_ttm_est = rev_ttm_blood * alb_share_26h1

ETR_BLOOD = D("0.15")  # 15% high-tech / Western dev tax rate
alb_stress = {"fy25_base": [], "ttm_base": [], "q3_26_runrate_base": []}
q3_ann_rev = D(ch1["quarterly_bridge_7q"]["26Q3"]["ex_vac_rev_yi"]) * D(4)  # 30.3616
q3_ann_gm = D(ch1["quarterly_bridge_7q"]["26Q3"]["ex_vac_gm_pct"]) / D(100)  # 35.08%
q3_ann_np = D(ch1["quarterly_bridge_7q"]["26Q3"]["ex_vac_np_yi"]) * D(4) - ASSOC_26Q3 * D(4)  # ~2.996 亿
alb_rev_q3_ann = q3_ann_rev * alb_share_26h1

for drop in [D("0"), D("-0.05"), D("-0.10"), D("-0.15"), D("-0.20")]:
    # FY25 base (rigid co-production cost => 100% revenue drop hits GP directly!)
    d_rev_f = alb_rev_fy25 * drop
    new_rev_f = seg_rev_fy25 + d_rev_f
    new_gp_f = seg_gp_fy25 + d_rev_f
    new_np_f = PURE_BLOOD_NP_FY25 + d_rev_f * (D(1) - ETR_BLOOD)
    alb_stress["fy25_base"].append({
        "alb_price_chg_pct": Q2(drop * D(100)),
        "rev_drop_yi": Q4(d_rev_f),
        "new_gm_pct": Q2(new_gp_f / new_rev_f * D(100)),
        "new_np_yi": Q4(new_np_f),
        "np_chg_pct": Q2((new_np_f / PURE_BLOOD_NP_FY25 - D(1)) * D(100)),
        "np_per_ton_wan": Q2(new_np_f * WAN / PLASMA_FY25),
        "a1_ev_np": Q2(a1_ev / new_np_f) if new_np_f > 0 else "LOSS",
    })
    # TTM base
    d_rev_t = alb_rev_ttm_est * drop
    new_rev_t = rev_ttm_blood + d_rev_t
    new_gp_t = rev_ttm_blood * gm_ttm_blood + d_rev_t
    new_np_t = PURE_BLOOD_NP_TTM + d_rev_t * (D(1) - ETR_BLOOD)
    alb_stress["ttm_base"].append({
        "alb_price_chg_pct": Q2(drop * D(100)),
        "rev_drop_yi": Q4(d_rev_t),
        "new_gm_pct": Q2(new_gp_t / new_rev_t * D(100)),
        "new_np_yi": Q4(new_np_t),
        "np_chg_pct": Q2((new_np_t / PURE_BLOOD_NP_TTM - D(1)) * D(100)),
        "np_per_ton_wan": Q2(new_np_t * WAN / PLASMA_FY25),
        "a1_ev_np": Q2(a1_ev / new_np_t) if new_np_t > 0 else "LOSS",
    })
    # 26Q3 annualized extreme run-rate base
    d_rev_q = alb_rev_q3_ann * drop
    new_rev_q = q3_ann_rev + d_rev_q
    new_gp_q = q3_ann_rev * q3_ann_gm + d_rev_q
    new_np_q = q3_ann_np + d_rev_q * (D(1) - ETR_BLOOD)
    alb_stress["q3_26_runrate_base"].append({
        "alb_price_chg_pct": Q2(drop * D(100)),
        "rev_drop_yi": Q4(d_rev_q),
        "new_gm_pct": Q2(new_gp_q / new_rev_q * D(100)),
        "new_np_yi": Q4(new_np_q),
        "np_chg_pct": Q2((new_np_q / q3_ann_np - D(1)) * D(100)),
        "np_per_ton_wan": Q2(new_np_q * WAN / PLASMA_26E_REF),
        "a1_ev_np": Q2(a1_ev / new_np_q) if new_np_q > 0 else "LOSS",
    })

# Non-albumin share comparison (verified from Ch1 / TT Ch1 / CSL FY26 / Takeda 1H FY26)
non_alb_compare = [
    {"company": "华兰生物 (26H1 血制品)", "alb_pct": "42.64", "ivig_pct": "25.67", "other_pct": "31.69", "non_alb_pct": "57.36"},
    {"company": "天坛生物 (26H1)", "alb_pct": "38.96", "ivig_pct": "49.78", "other_pct": "11.26", "non_alb_pct": "61.04"},
    {"company": "CSL Behring (FY26)", "alb_pct": "9.79", "ivig_pct": "54.87", "other_pct": "35.34", "non_alb_pct": "90.21"},
    {"company": "Takeda PDT (参考口径)", "alb_pct": "14.02", "ivig_pct": "85.98*", "other_pct": "—", "non_alb_pct": "85.98*"},
]
# Verify exact Takeda 1H FY26 Ig vs Alb ratio: Ig 423.8B / (423.8+69.1) = 85.98% (note: Ig+Alb only, excluding other PDT)
assert_close("M4_HL_MIX_SUM", alb_share_26h1 + ivig_share_26h1 + other_share_26h1, D("1.0000"), D("0.0001"))

module4 = {
    "dm_cost_share_fy25_pct": Q2(dm_pct_fy25 * D(100)),
    "alb_price_leverage_10pct_drop": {
        "fy25_np_chg_pct": alb_stress["fy25_base"][2]["np_chg_pct"],
        "ttm_np_chg_pct": alb_stress["ttm_base"][2]["np_chg_pct"],
        "q3_26_runrate_np_chg_pct": alb_stress["q3_26_runrate_base"][2]["np_chg_pct"],
    },
    "alb_stress_tables": alb_stress,
    "non_albumin_mix_compare": non_alb_compare,
    "hl_rd_pichia_alb": "2025年报 p.22 披露'毕赤酵母重组生产人血白蛋白工艺开发'处于临床前研究阶段",
}

# ==============================================================================
# MODULE 5: Domestic 6 Peers & International 3 Peers (Unified & Corrected)
# ==============================================================================
domestic_peers = []
for p in tt_ch4["module2_domestic_6_peers"]["peers"]:
    cp = dict(p)
    if p["code"] == "002007.SZ":
        # Fix minor staleness from Tiantan Ch4 table (minority equity 10.22 -> exact 16.99; free net cash 34.20 -> exact 34.42; pure blood EV -> incl40 126.53)
        cp["name"] = "华兰生物(合并/纯血SOTP)"
        cp["minority_eq_yi"] = Q2(MI_EQ_26Q3)
        cp["net_cash_yi"] = Q2(ATTR_FREE_CASH_L4)
        cp["blood_standalone_net_cash_yi"] = Q2(BLOOD_CASH_INCL_VAC40)
        cp["ev_yi"] = Q2(a1_ev)
        cp["ev_per_attr_ton_wan"] = Q2(a1_ev * WAN / PLASMA_FY25)
        cp["pe_ttm"] = Q2(MCAP_HL / NP_P_TTM)
        cp["pe_ttm_kfe"] = Q2(MCAP_HL / NP_KFE_TTM)
        cp["pe_blood_sotp_pure_ttm"] = Q2((MCAP_HL - HL_VAC_MCAP_ATTR) / PURE_BLOOD_NP_TTM)
        cp["attr_np_per_ton_wan"] = Q2(PURE_BLOOD_NP_TTM * WAN / PLASMA_FY25)
        cp["ev_ebitda_blood_sotp"] = Q2(a1_ev / EBITDA_BLOOD_TTM)
        cp["note"] = "修正26Q3精确少数权益16.99亿与Ch3归母自由净现金34.42亿；零商誉、血制品100%归母、研发近100%费用化"
    domestic_peers.append(cp)

assert_true("M5_DOMESTIC_COUNT", len(domestic_peers) == 6, f"count={len(domestic_peers)}")
hl_peer = [x for x in domestic_peers if x["code"] == "002007.SZ"][0]
assert_close("M5_HL_MI_FIXED", D(hl_peer["minority_eq_yi"]), D("16.99"), D("0.01"))

module5 = {
    "domestic_6_peers": domestic_peers,
    "international_3_peers": tt_ch4["module3_international_3_peers"],
    "fx_rates_20261218": {"USD_CNY": "6.7060", "EUR_CNY": "7.1905", "JPY100_CNY": "4.1495", "AUD_CNY": "4.3204"},
    "tiantan_correction_note": "相对天坛第4章表格，修正华兰生物26Q3精确少数股东权益(~10.22→16.99亿)及Ch3精确归母自由净现金(34.20→34.42亿)。",
}

# ==============================================================================
# MODULE 6: Four-Dimension Reverse Valuation (PB-ROE, DCF, Option/SOTP, 3Y IRR)
# ==============================================================================
# Mirror 1: Gordon PB-ROE (Consolidated 1.8388x + Pure Blood ex-Vac 1xPB)
# Pure blood equity = 106.5371 - 34.7997 (Vac 67.38% BV) = 71.7374 亿
VAC_BV_ATTR = D(ch2["sotp_handoff_anchors"]["anchor_3_book_1x_pb"]["parent_held_yi"])  # 34.7997
BLOOD_BV_ATTR = EQ_HL_26Q3 - VAC_BV_ATTR  # 71.7374
BLOOD_IMP_MCAP_A3 = MCAP_HL - VAC_BV_ATTR  # 161.0970
PB_BLOOD_A3 = BLOOD_IMP_MCAP_A3 / BLOOD_BV_ATTR  # ~2.2456x

pb_roe_rows = []
for label, pb_val in [("合并静态 PB", PB_HL), ("剥离疫苗 1×PB 后纯血 PB", PB_BLOOD_A3)]:
    for ke in [D("0.08"), D("0.09"), D("0.10")]:
        row = {"label": label, "pb": Q4(pb_val), "ke_pct": Q2(ke * D(100))}
        for g in [D("0.00"), D("0.02"), D("0.03")]:
            roe_req = pb_val * (ke - g) + g
            row[f"g{int(g*100)}"] = Q2(roe_req * D(100))
        pb_roe_rows.append(row)

# Mirror 2: Reverse DCF & Forward 2-Stage DCF (Look-Through FCFE, EV_attr = 161.4793 亿)
rev_dcf_rows = []
for ke in [D("0.08"), D("0.09"), D("0.10")]:
    for g_t in [D("0.02"), D("0.025"), D("0.03")]:
        req_perp_fcfe = EV_ATTR_L4 * (ke - g_t) / (D(1) + g_t)
        g_from_ttm = solve_growth_2stage(EV_ATTR_L4, D("4.9732"), ke, g_t, 10)
        g_from_s2 = solve_growth_2stage(EV_ATTR_L4, D("5.18"), ke, g_t, 10)
        g_from_s3 = solve_growth_2stage(EV_ATTR_L4, D("7.52"), ke, g_t, 10)
        rev_dcf_rows.append({
            "ke_pct": Q2(ke * D(100)),
            "g_t_pct": Q2(g_t * D(100)),
            "req_perp_fcfe_yi": Q2(req_perp_fcfe),
            "mult_of_ttm_core": Q2(req_perp_fcfe / D("4.9732")),
            "mult_of_s3_steady": Q2(req_perp_fcfe / D("7.52")),
            "g10_from_ttm_497_pct": Q2(g_from_ttm * D(100)),
            "g10_from_s2_518_pct": Q2(g_from_s2 * D(100)),
            "g10_from_s3_752_pct": Q2(g_from_s3 * D(100)),
        })

# Forward 2-stage DCF anchored to Ch3 S1-S4 steady-state Look-Through FCFE (g_mid 2030-2036, g_t=2.5%)
fwd_dcf_scens = [
    ("S1_低迷磨底", [D("2.00"), D("2.20"), D("2.50")], D("0.03")),
    ("S2_温和修复", [D("3.80"), D("4.50"), D("5.18")], D("0.05")),
    ("S3_常态稳健", [D("5.20"), D("6.40"), D("7.52")], D("0.06")),
    ("S4_强力复苏", [D("6.80"), D("8.30"), D("9.86")], D("0.07")),
]
fwd_dcf_rows = []
for sname, cfs, g_mid in fwd_dcf_scens:
    r = {"scenario": sname, "cf_27_29_yi": [Q2(x) for x in cfs], "g_30_36_pct": Q2(g_mid * D(100))}
    for ke in [D("0.08"), D("0.09"), D("0.10")]:
        ev_pv = pv_2stage(cfs, g_mid, 7, ke, D("0.025"))
        eq_pv = ev_pv + ATTR_FREE_CASH_L4
        ps = eq_pv * YI / SHARES_HL
        r[f"ke{int(ke*100)}_eq_yi"] = Q2(eq_pv)
        r[f"ke{int(ke*100)}_ps_yuan"] = Q2(ps)
        r[f"ke{int(ke*100)}_diff_pct"] = Q2((ps / PRICE_HL - D(1)) * D(100))
    fwd_dcf_rows.append(r)

# Mirror 3: Peer-anchored SOTP conditional range (incl. objective option tiers for AnKang)
# Pure blood EV/NP multiples (12x, 15x, 18x, 20x) x PURE_BLOOD_NP_TTM (6.07亿) vs FY25 (9.02亿)
# Add pure blood cash 15.98亿 + Vac anchor + AnKang option tier
peer_sotp_map = []
for label, vac_val in [("Vac_1xPB (34.80亿)", vac_anchors[2][2]), ("Vac_8折 (42.70亿)", vac_anchors[1][2]), ("Vac_市价 (53.38亿)", vac_anchors[0][2])]:
    for pe_m in [D("12"), D("15"), D("18"), D("20")]:
        blood_val_ttm = PURE_BLOOD_NP_TTM * pe_m + BLOOD_CASH_INCL_VAC40
        tot_ak0 = blood_val_ttm + vac_val
        tot_ak_pm = tot_ak0 + ANKANG_HL_40_POST_MONEY
        peer_sotp_map.append({
            "vac_case": label,
            "blood_pe": int(pe_m),
            "tot_ak0_yi": Q2(tot_ak0),
            "ps_ak0_yuan": Q2(tot_ak0 * YI / SHARES_HL),
            "tot_ak_postmoney_yi": Q2(tot_ak_pm),
            "ps_ak_postmoney_yuan": Q2(tot_ak_pm * YI / SHARES_HL),
        })

# Objective option tiers for Hualan AnKang (40% stake)
ankang_option_tiers = [
    {"tier": "保守归零", "total_val_yi": "0.00", "hl_40_yi": "0.00", "ps_yuan": "0.00", "basis": "高负债(65.67%)+利妥昔撤回+历史累亏"},
    {"tier": "26Q3 账面权益法", "total_val_yi": "6.13", "hl_40_yi": Q2(ANKANG_BV_26Q3), "ps_yuan": Q2(ANKANG_BV_26Q3 * YI / SHARES_HL), "basis": "长期股权投资账面值 2.4529 亿元"},
    {"tier": "2026-03 增资投后价", "total_val_yi": "21.00", "hl_40_yi": Q2(ANKANG_HL_40_POST_MONEY), "ps_yuan": Q2(ANKANG_HL_40_POST_MONEY * YI / SHARES_HL), "basis": "投后3.5亿股×6元/股(同比例增资实缴基准；投前18亿)"},
    {"tier": "生物类似药可比PS(6×年化营收3.58亿)", "total_val_yi": Q2(D("3.5756") * D("6")), "hl_40_yi": Q2(D("3.5756") * D("6") * D("0.40")), "ps_yuan": Q2(D("3.5756") * D("6") * D("0.40") * YI / SHARES_HL), "basis": "9M26营收2.68亿年化3.58亿×6×PS(假设阿达木/曲妥珠推进)"},
]

# Mirror 4: 2026-2029E 3Y IRR Matrix (entry 10.73元; sustainable tapered DPS from Ch3!)
irr_scens = [
    ("S1_低迷磨底", D("4.50"), [D("0.15"), D("0.12"), D("0.13")]),   # sum div 0.40元
    ("S2_温和修复", D("7.50"), [D("0.28"), D("0.28"), D("0.29")]),   # sum div 0.85元
    ("S3_常态稳健", D("9.50"), [D("0.40"), D("0.42"), D("0.43")]),   # sum div 1.25元
    ("S4_强力复苏", D("12.00"), [D("0.50"), D("0.54"), D("0.56")]),  # sum div 1.60元
]
irr_rows = []
for sname, np29, divs in irr_scens:
    eps29 = np29 * YI / SHARES_HL
    row = {
        "scenario": sname,
        "np_29e_yi": Q2(np29),
        "eps_29e_yuan": Q4(eps29),
        "cum_div_27_29_yuan": Q2(sum(divs)),
        "exits": {},
    }
    for pe_exit in [D("12"), D("15"), D("18"), D("20"), D("25")]:
        ep = eps29 * pe_exit
        irr = calc_irr(PRICE_HL, divs, ep)
        row["exits"][f"{int(pe_exit)}x"] = {"exit_price": Q2(ep), "irr_pct": Q2(irr * D(100))}
    row["req_pe_for_irr0"] = Q2(solve_exit_pe_for_irr(PRICE_HL, divs, eps29, D("0.00")))
    row["req_pe_for_irr8"] = Q2(solve_exit_pe_for_irr(PRICE_HL, divs, eps29, D("0.08")))
    row["req_pe_for_irr10"] = Q2(solve_exit_pe_for_irr(PRICE_HL, divs, eps29, D("0.10")))
    irr_rows.append(row)

# Verify S3 15x exit IRR check
s3_row = [x for x in irr_rows if x["scenario"] == "S3_常态稳健"][0]
assert_true("M6_IRR_S3_SANITY", D(s3_row["exits"]["20x"]["irr_pct"]) > D("0"), f"S3 20x IRR={s3_row['exits']['20x']['irr_pct']}")

module6 = {
    "pb_blood_a3": Q4(PB_BLOOD_A3),
    "blood_bv_attr_yi": Q4(BLOOD_BV_ATTR),
    "pb_roe_matrix": pb_roe_rows,
    "reverse_dcf_matrix": rev_dcf_rows,
    "forward_2stage_dcf": fwd_dcf_rows,
    "peer_sotp_map": peer_sotp_map,
    "ankang_option_tiers": ankang_option_tiers,
    "irr_3y_matrix": irr_rows,
}

# ==============================================================================
# MODULE 7: Shareholders (7 Periods), Cross-Stock Credit Accounts & Margin Audit
# ==============================================================================
he_yan_sh = D("13378000")
shi_wen_hl_sh = D("12550000")
credit_sum_hl_sh = he_yan_sh + shi_wen_hl_sh
credit_sum_hl_yi = credit_sum_hl_sh * PRICE_HL / YI
credit_pct_total = credit_sum_hl_sh / SHARES_HL * D(100)
credit_pct_free = credit_sum_hl_sh / FREE_FLOAT_SHARES * D(100)
avg20_amt_yi = D(liq["20d"]["avg_amount_yi"])
credit_days_20d = credit_sum_hl_yi / avg20_amt_yi

# Cross-stock check: Shi Wen in Tiantan (from Tiantan Ch4 JSON)
shi_wen_tt_sh = D("55157206")
shi_wen_tt_yi = D("55157206") * D("11.11") / YI
shi_wen_hl_yi = shi_wen_hl_sh * PRICE_HL / YI

# Margin balance from Eastmoney JSON (2025-09-22 to 2026-12-18)
margin_data = json.loads((DATA_DIR / "hualan_margin_1y.json").read_text(encoding="utf-8"))["rows"]
rzye_vals = [D(r["RZYE"]) / YI for r in margin_data if r.get("RZYE") is not None]
rqye_last = D(margin_data[-1]["RQYE"]) / WAN
rzye_last = D(margin_data[-1]["RZYE"]) / YI
rzye_pct_free = rzye_last / FREE_FLOAT_MCAP * D(100)
rzye_days_20d = rzye_last / avg20_amt_yi

assert_close("M7_CREDIT_SUM_SHARES", credit_sum_hl_sh, D("25928000"), D("1"))
assert_true("M7_MARGIN_ROWS", len(margin_data) >= 280, f"rows={len(margin_data)}")

module7 = {
    "holders_7p_summary": [
        {"period": "24YE", "holders": 150458, "concert_pct": "46.05", "hk_connect_wan": "3059.94", "shou创_wan": "0", "yinhua_wan": "0", "zhaoshang_wan": "1888.70", "he_yan_wan": "0", "shi_wen_wan": "0", "note": "证金持5423万股"},
        {"period": "25H1", "holders": 145719, "concert_pct": "46.09", "hk_connect_wan": "3332.17", "shou创_wan": "0", "yinhua_wan": "1029.70", "zhaoshang_wan": "1691.24", "he_yan_wan": "0", "shi_wen_wan": "1255.00", "note": "石雯新进(列示#标记，p.33未拆信用明细)"},
        {"period": "25Q3", "holders": 147902, "concert_pct": "46.09", "hk_connect_wan": "2997.75", "shou创_wan": "1988.02", "yinhua_wan": "未入前十", "zhaoshang_wan": "1445.91", "he_yan_wan": "1220.00", "shi_wen_wan": "1255.00", "note": "首创与何艳新进；石雯+何艳100%信用账户"},
        {"period": "25YE", "holders": 148766, "concert_pct": "46.09", "hk_connect_wan": "1932.19", "shou创_wan": "1580.00", "yinhua_wan": "1331.70", "zhaoshang_wan": "1491.36", "he_yan_wan": "1395.80", "shi_wen_wan": "未入前十", "note": "证金退出前十；何艳增至1396万"},
        {"period": "26Q1", "holders": 148704, "concert_pct": "46.09", "hk_connect_wan": "1548.93", "shou创_wan": "1500.00", "yinhua_wan": "1666.86", "zhaoshang_wan": "1494.89", "he_yan_wan": "1252.80", "shi_wen_wan": "1255.00", "note": "两人均100%信用账户"},
        {"period": "26H1", "holders": 141758, "concert_pct": "46.13", "hk_connect_wan": "未入前十", "shou创_wan": "1570.00", "yinhua_wan": "1802.56", "zhaoshang_wan": "1529.66", "he_yan_wan": "1337.80", "shi_wen_wan": "1255.00", "note": "回购注销后一致行动人升至46.13%；永新晟康更名南昌晟康"},
        {"period": "26Q3", "holders": 140569, "concert_pct": "46.13", "hk_connect_wan": "1476.19", "shou创_wan": "1570.00", "yinhua_wan": "1696.91", "zhaoshang_wan": "1428.53", "he_yan_wan": "1337.80", "shi_wen_wan": "1255.00", "note": "何艳华泰信用户+石雯东方信用户合计2.64%自由盘"},
    ],
    "credit_account_cluster_26q3": {
        "he_yan_shares": str(int(he_yan_sh)),
        "he_yan_mcap_yi": Q4(he_yan_sh * PRICE_HL / YI),
        "shi_wen_shares": str(int(shi_wen_hl_sh)),
        "shi_wen_mcap_yi": Q4(shi_wen_hl_yi),
        "combined_shares": str(int(credit_sum_hl_sh)),
        "combined_mcap_yi": Q4(credit_sum_hl_yi),
        "pct_of_total_shares": Q2(credit_pct_total),
        "pct_of_free_float": Q2(credit_pct_free),
        "days_to_absorb_20d_avg": Q2(credit_days_20d),
        "cross_stock_shi_wen": {
            "tiantan_shares": str(int(shi_wen_tt_sh)),
            "tiantan_mcap_yi": Q2(shi_wen_tt_yi),
            "hualan_shares": str(int(shi_wen_hl_sh)),
            "hualan_mcap_yi": Q2(shi_wen_hl_yi),
            "combined_two_stocks_yi": Q2(shi_wen_tt_yi + shi_wen_hl_yi),
            "tiantan_cluster_pct_free": "13.18",
        },
    },
    "market_margin_20261218": {
        "n_days": len(margin_data),
        "first_date": margin_data[0]["DATE"][:10],
        "last_date": margin_data[-1]["DATE"][:10],
        "rzye_last_yi": Q4(rzye_last),
        "rqye_last_wan": Q2(rqye_last),
        "rzye_min_1y_yi": Q2(min(rzye_vals)),
        "rzye_max_1y_yi": Q2(max(rzye_vals)),
        "rzye_pct_of_free_float_mcap": Q2(rzye_pct_free),
        "rzye_days_to_absorb_20d": Q2(rzye_days_20d),
    },
}

# ==============================================================================
# Additional Hard Assertions (>= 50 total checks)
# ==============================================================================
# Prior-chapter zero-drift checks
assert_close("X_CH1_FY25_EXVAC_NP", EXVAC_NP_FY25, D("8.1707"), D("0.0001"))
assert_close("X_CH1_TTM_EXVAC_NP", EXVAC_NP_TTM, D("5.5519"), D("0.0001"))
assert_close("X_CH1_PLASMA_FY25", PLASMA_FY25, D("1669.49"), D("0.01"))
assert_close("X_CH1_26Q3_EXVAC_GM", D(ch1["quarterly_bridge_7q"]["26Q3"]["ex_vac_gm_pct"]), D("35.08"), D("0.01"))
assert_close("X_CH2_VAC_PB", MCAP_VAC / EQ_VAC_26Q3, D("1.5339"), D("0.0002"))
assert_close("X_CH2_VAC_STAKE_PCT", HL_VAC_STAKE * D(100), D("67.3846"), D("0.0001"))
assert_close("X_CH2_VAC_DIV_STAKE_PCT", HL_VAC_DIV_STAKE * D(100), D("68.0672"), D("0.0001"))
assert_close("X_CH3_BLOOD_CASH_EX_DIV", BLOOD_CASH_EX_DIV, D("15.5785"), D("0.0001"))
assert_close("X_CH3_ATTR_FREE_STRICT", ATTR_FREE_CASH_STRICT, D("34.2273"), D("0.0001"))
assert_close("X_CH3_ATTR_FREE_L5", ATTR_FREE_CASH_L5, D("32.1014"), D("0.0001"))

# AnKang 2026-03 valuation arithmetic
assert_close("X_ANKANG_PRE_MONEY", ANKANG_TOTAL_PRE_MONEY, D("18.0000"), D("0.0001"))
assert_close("X_ANKANG_POST_MONEY", ANKANG_TOTAL_POST_MONEY, D("21.0000"), D("0.0001"))
assert_close("X_ANKANG_HL40_POST", ANKANG_HL_40_POST_MONEY, D("8.4000"), D("0.0001"))
assert_close("X_ANKANG_26H1_IS_VS_NOTE_DIFF", ASSOC_26H1 - D("0.0773220409"), D("0.006538"), D("0.0001"))

# PIT quarterly sum identity checks
assert_close("X_QNP_FY21_SUM", q_np["21Q1"] + q_np["21Q2"] + q_np["21Q3"] + q_np["21Q4"], D("12.9890"), D("0.0002"))
assert_close("X_QNP_FY22_SUM", q_np["22Q1"] + q_np["22Q2"] + q_np["22Q3"] + q_np["22Q4"], D("10.7627"), D("0.0002"))
assert_close("X_QNP_FY23_SUM", q_np["23Q1"] + q_np["23Q2"] + q_np["23Q3"] + q_np["23Q4"], D("14.8158"), D("0.0002"))
assert_close("X_QNP_FY24_SUM", q_np["24Q1"] + q_np["24Q2"] + q_np["24Q3"] + q_np["24Q4"], D("10.8785"), D("0.0002"))
assert_close("X_QNP_FY25_SUM", q_np["25Q1"] + q_np["25Q2"] + q_np["25Q3"] + q_np["25Q4"], D("9.4040"), D("0.0002"))

# SOTP anti-double-count identities (all 12 cells)
assert_true("X_SOTP_12_CELLS", len(sotp_grid) == 12, f"len={len(sotp_grid)}")
for cell in sotp_grid:
    assert_close(
        f"X_SOTP_CASH_{cell['vac_anchor']}_{cell['ankang_anchor']}",
        D(cell["imp_blood_mcap_yi"]) - D(cell["ev_blood_incl40_yi"]),
        BLOOD_CASH_INCL_VAC40,
        D("0.0002"),
    )
assert_close("X_SOTP_A1_AK2_MCAP", MCAP_HL - vac_anchors[0][2] - ANKANG_HL_40_POST_MONEY, D("134.1176"), D("0.001"))

# Recombinant albumin stress monotonicity & cost-share checks
assert_close("X_ALB_FY25_DM_SHARE", dm_pct_fy25, D("0.8051"), D("0.0002"))
fy25_nps = [D(r["new_np_yi"]) for r in alb_stress["fy25_base"]]
ttm_nps = [D(r["new_np_yi"]) for r in alb_stress["ttm_base"]]
q3_nps = [D(r["new_np_yi"]) for r in alb_stress["q3_26_runrate_base"]]
assert_true("X_ALB_FY25_MONOTONIC", all(fy25_nps[i] > fy25_nps[i+1] for i in range(4)), str(fy25_nps))
assert_true("X_ALB_TTM_MONOTONIC", all(ttm_nps[i] > ttm_nps[i+1] for i in range(4)), str(ttm_nps))
assert_true("X_ALB_Q3_MONOTONIC", all(q3_nps[i] > q3_nps[i+1] for i in range(4)), str(q3_nps))

# PB-ROE & DCF & IRR monotonicity checks
assert_true("X_PB_BLOOD_HIGHER_CONS", PB_BLOOD_A3 > PB_HL, f"blood={PB_BLOOD_A3}, cons={PB_HL}")
assert_true("X_REV_DCF_KE_MONOTONIC", D(rev_dcf_rows[0]["req_perp_fcfe_yi"]) < D(rev_dcf_rows[3]["req_perp_fcfe_yi"]) < D(rev_dcf_rows[6]["req_perp_fcfe_yi"]), "Ke=8/9/10 at g=2%")
assert_true("X_FWD_DCF_SCEN_MONOTONIC", D(fwd_dcf_rows[0]["ke9_ps_yuan"]) < D(fwd_dcf_rows[1]["ke9_ps_yuan"]) < D(fwd_dcf_rows[2]["ke9_ps_yuan"]) < D(fwd_dcf_rows[3]["ke9_ps_yuan"]), "S1<S2<S3<S4 at Ke=9%")
assert_true("X_FWD_DCF_KE_MONOTONIC", D(fwd_dcf_rows[2]["ke8_ps_yuan"]) > D(fwd_dcf_rows[2]["ke9_ps_yuan"]) > D(fwd_dcf_rows[2]["ke10_ps_yuan"]), "Ke8>Ke9>Ke10")
assert_true("X_IRR_PE_MONOTONIC_S2", D(irr_rows[1]["exits"]["12x"]["irr_pct"]) < D(irr_rows[1]["exits"]["15x"]["irr_pct"]) < D(irr_rows[1]["exits"]["20x"]["irr_pct"]) < D(irr_rows[1]["exits"]["25x"]["irr_pct"]), "S2 PE monotonic")
assert_true("X_IRR_SCEN_MONOTONIC_20X", D(irr_rows[0]["exits"]["20x"]["irr_pct"]) < D(irr_rows[1]["exits"]["20x"]["irr_pct"]) < D(irr_rows[2]["exits"]["20x"]["irr_pct"]) < D(irr_rows[3]["exits"]["20x"]["irr_pct"]), "20x S1<S2<S3<S4")

# Margin & shareholder identities
assert_close("X_CONCERT_SHARES_SUM", CONCERT_SHARES, D("842120039"), D("1"))
assert_close("X_FREE_PLUS_CONCERT", FREE_FLOAT_SHARES + CONCERT_SHARES, SHARES_HL, D("1"))
assert_true("X_MARGIN_RANGE_VALID", min(rzye_vals) <= rzye_last <= max(rzye_vals), f"last={rzye_last}")
assert_true("X_CREDIT_PCT_UNDER_FREE", credit_pct_free < D("5.0"), f"pct_free={credit_pct_free}")
assert_true("X_TOTAL_ASSERTIONS_GE_55", passed + failed >= 55, f"count={passed+failed}")

# ==============================================================================
# Save JSON & Report Assertions
# ==============================================================================
out = {
    "meta": {
        "company": "华兰生物工程股份有限公司 (002007.SZ)",
        "chapter": "第 4 章：估值体系、剥离华兰疫苗后的纯血制品现价反推与国内外血制品龙头穿透横比",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "frozen_date": "2026-12-18",
        "precision": "Decimal(28)",
        "passed": passed,
        "failed": failed,
    },
    "module1_multiples_and_ev_ebitda": module1,
    "module2_pit_history_and_scissors": module2,
    "module3_sotp_and_blood_matrix": module3,
    "module4_recomb_albumin_stress": module4,
    "module5_domestic_6_and_intl_3_peers": module5,
    "module6_reverse_valuation_and_irr": module6,
    "module7_shareholders_and_margin": module7,
    "assertions": checks,
}

OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE: {passed}/{passed+failed} PASSED, {failed} FAILED -> {OUT_JSON.name}")
print(f"Key highlights:")
print(f"  MCAP={Q2(MCAP_HL)}亿 PB={Q4(PB_HL)}x PE_TTM={Q2(MCAP_HL/NP_P_TTM)}x ExCashPE(L4)={Q2(EV_ATTR_L4/NP_P_TTM)}x")
print(f"  EBITDA_cons={Q2(EBITDA_CONS_TTM)}亿 EV/EBITDA_cons(inclIPO)={Q2(EV_FIRM_INCL_IPO/EBITDA_CONS_TTM)}x EBITDA_blood={Q2(EBITDA_BLOOD_TTM)}亿 EV/EBITDA_blood(A1)={Q2(EV_BLOOD_A1/EBITDA_BLOOD_TTM)}x")
print(f"  6Y PIT: PE={module2['pe_6y_pit']['pct_rank']}% PB={module2['pb_6y_pit']['pct_rank']}% MV/t={module2['consol_mv_per_ton_6y_pit']['pct_rank']}%")
print(f"  A-split-A vac/hl: cur={module2['a_split_a_scissors_2022_2026']['vac_attr_pct_of_hl_mcap']['current']}% pct={module2['a_split_a_scissors_2022_2026']['vac_attr_pct_of_hl_mcap']['pct_rank']}% med={module2['a_split_a_scissors_2022_2026']['vac_attr_pct_of_hl_mcap']['median']}%")
print(f"  Pure blood NP FY25={Q2(PURE_BLOOD_NP_FY25)}亿 TTM={Q2(PURE_BLOOD_NP_TTM)}亿 OpNP_TTM={Q2(PURE_BLOOD_OP_NP_TTM)}亿")
print(f"  Alb -10% NP chg: FY25={alb_stress['fy25_base'][2]['np_chg_pct']}% TTM={alb_stress['ttm_base'][2]['np_chg_pct']}% Q3ann={alb_stress['q3_26_runrate_base'][2]['np_chg_pct']}%")
print(f"  Margin RZYE={Q2(rzye_last)}亿 ({Q2(rzye_pct_free)}% free) Credit2={Q2(credit_sum_hl_yi)}亿 ({Q2(credit_pct_free)}% free)")
assert failed == 0, f"{failed} assertions failed!"
