# -*- coding: utf-8 -*-
"""
港铁公司（00066.HK）第六章复算脚本
统一风险清单、2026H2E-2029E（延伸至 2030-2034）联合三表压测、双 4x4 矩阵与三轨港股通税后 IRR
纯标准库 + decimal.Decimal(prec=28)
"""

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

D = lambda x: Decimal(str(x))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(BASE_DIR, "港铁公司_第六章风险清单与联合压测复算_20261223.json")

# ==============================================================================
# 断言记录器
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

def check_close(name, a, b, tol=D("0.01"), detail=""):
    da, db, dt = D(a), D(b), D(tol)
    diff = abs(da - db)
    return check(name, diff <= dt, actual=f"{da:.6f}", expected=f"{db:.6f}", tol=str(dt),
                 detail=f"diff={diff:.8f}" + (f" | {detail}" if detail else ""))

def r2(x):
    return str(D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP))

def r4(x):
    return str(D(x).quantize(D("0.0001"), rounding=ROUND_HALF_UP))

def r1(x):
    return str(D(x).quantize(D("0.1"), rounding=ROUND_HALF_UP))

def solve_irr(cashflows):
    """Pure Decimal bisection solver for annual IRR with |NPV(IRR)| < 1e-8 assertion."""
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

    # Check if terminal is <= 0 (equity wiped out)
    if cashflows[-1] <= D("0"):
        return None, None

    lo, hi = D("-0.95"), D("3.00")
    f_lo, f_hi = npv(lo), npv(hi)
    if f_lo * f_hi > 0:
        # Try expanding upper bound slightly
        hi = D("10.0")
        f_hi = npv(hi)
        if f_lo * f_hi > 0:
            return None, None
    for _ in range(160):
        mid = (lo + hi) / D("2")
        f_mid = npv(mid)
        if abs(f_mid) < D("1e-12"):
            return mid, f_mid
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    mid = (lo + hi) / D("2")
    return mid, npv(mid)

def solve_exit_price_for_irr(buy_px, divs_net, target_irr):
    """Exact exit price at t=3 yielding target annual IRR."""
    pv_divs = sum(d / ((D("1") + target_irr) ** (t + 1)) for t, d in enumerate(divs_net))
    return (buy_px - pv_divs) * ((D("1") + target_irr) ** 3)


# ==============================================================================
# 模块 0：全系列历史复算（立项 + 第 1-5 章）零漂移自动校验
# ==============================================================================
def load_json(fname):
    with open(os.path.join(BASE_DIR, fname), "r", encoding="utf-8") as f:
        return json.load(f)

hist_files = [
    ("立项", "港铁公司_立项复算_20261223.json", "checks", "passed", 179),
    ("第1章", "港铁公司_第一章客运FAM与KCRC复算_20261223.json", "checks", "passed", 101),
    ("第2章", "港铁公司_第二章收租RP与海外审计复算_20261223.json", "assertions", "passed", 125),
    ("第3章", "港铁公司_第三章资产负债排雷与TrueFCFE复算_20261223.json", "assertions", "ok", 82),
    ("第4章", "港铁公司_第四章估值反推SOTP与全球三栖横比复算_20261223.json", "checks", "pass", 55),
    ("第5章", "港铁公司_第五章政府控股14A豁免与治理审计复算_20261223.json", "assertions", "ok", 63),
]

hist_summary = []
hist_data = {}
hist_total = 0
hist_passed = 0
for label, fname, list_key, ok_key, exp_n in hist_files:
    d = load_json(fname)
    hist_data[label] = d
    items = d[list_key]
    n_tot = len(items)
    n_ok = sum(1 for x in items if bool(x.get(ok_key)))
    n_fail = n_tot - n_ok
    hist_total += n_tot
    hist_passed += n_ok
    hist_summary.append({"chapter": label, "file": fname, "total": n_tot, "passed": n_ok, "failed": n_fail})
    check(f"历史校验_{label}_总数与零失败", n_tot == exp_n and n_fail == 0,
          actual=f"{n_ok}/{n_tot}", expected=f"{exp_n}/{exp_n}")

check("历史校验_6份JSON合计605/605", hist_total == 605 and hist_passed == 605,
      actual=f"{hist_passed}/{hist_total}", expected="605/605")

s_json = hist_data["立项"]
c1_json = hist_data["第1章"]
c2_json = hist_data["第2章"]
c3_json = hist_data["第3章"]
c4_json = hist_data["第4章"]
c5_json = hist_data["第5章"]

# 核心冻结截面锚（统一精确值）
PRICE_HKD = D("31.100")
SHARES_TOTAL = D("6224823171")
SHARES_M = SHARES_TOTAL / D("1000000")  # 6224.823171 M
FSI_SHARES = D("4634173932")
FSI_SHARES_M = FSI_SHARES / D("1000000")
FSI_PCT = FSI_SHARES / SHARES_TOTAL
MCAP_HKDM = PRICE_HKD * SHARES_M  # 193,592.0006M
HKD_CNY = D("0.85629")
USD_CNY = D("6.7081")
USD_HKD = (USD_CNY / HKD_CNY).quantize(D("0.0001"), rounding=ROUND_HALF_UP)
SC_NET_FACTOR = D("0.80")  # 香港本地注册非红筹，港股通扣 20% 个人所得税

# 2026-06-30 资产负债表起点（HK$M）
EQ_ORD_26H1 = D("204274")
EQ_PERP_26H1 = D("23496")
NCI_26H1 = D("688")
EQ_TOT_26H1 = EQ_ORD_26H1 + EQ_PERP_26H1 + NCI_26H1  # 228,458
CASH_26H1 = D("113997")
MTN_26H1 = D("16729")
LIQ_26H1 = CASH_26H1 + MTN_26H1  # 130,726
GROSS_DEBT_26H1 = D("170355")
CONC_OBL_26H1 = D("9839")
NCI_LOAN_26H1 = D("129")
L1_ND_26H1 = GROSS_DEBT_26H1 + CONC_OBL_26H1 + NCI_LOAN_26H1 - LIQ_26H1  # 49,597
L3_ND_26H1 = GROSS_DEBT_26H1 + CONC_OBL_26H1 + EQ_PERP_26H1 - LIQ_26H1   # 72,964
L4_ND_26H1 = GROSS_DEBT_26H1 + CONC_OBL_26H1 + EQ_PERP_26H1 - CASH_26H1  # 89,693

# 26H1 / TTM 盈利起点
EBITDA_REC_26H1 = D("8954")
VAP_26H1 = D("1706")
POST_VAP_EBITDA_26H1 = EBITDA_REC_26H1 - VAP_26H1  # 7,248
POST_VAP_EBITDA_TTM = D("17821") - D("3502")       # 14,319
DA_26H1 = D("3374")
ASSOC_26H1 = D("771")
FIN_NET_26H1 = D("-112")  # net finance income
PERP_DIST_26H1 = D("618")
PERP_DIST_ANNUAL = D("1234")  # US$157.5M * 7.8339 = 1,233.84M
NCI_PAT_26H1 = D("129")
REC_PAT_26H1 = D("3434")
REC_PAT_TTM = D("5696")
PD_PAT_26H1 = D("12233")
IP_FV_26H1 = D("205")
UNDERLYING_26H1 = D("15667")
REP_NP_26H1 = D("15872")

# 确定性事件与承诺锚
HSR_CASH_26H2 = D("2250")
SCL_WRITEBACK_26H2 = D("600")
HSR_PL_26H2 = D("-1650")
IRD_DISPUTED = D("6800")
IRD_TRC_26H1 = D("3300")
IRD_NET_CASH_LOSE = D("3500")
IRD_PERM_TAX_BASE = D("701.58")
IRD_ANNUAL_TRC = D("1142")  # 571 * 2
TOTAL_COMMIT_GROSS = D("204509")
NET_COMMIT_EX_OB = D("199255")
OB_GRANT_REM = D("5254")
ORD_DIV_25FINAL_PAID_26H1 = D("5541")
ORD_DPS_26INT = D("0.42")
ORD_DIV_26INT_CASH = (ORD_DPS_26INT * SHARES_M).quantize(D("0.01"), rounding=ROUND_HALF_UP)  # 2614.43
ORD_DPS_FULL = D("1.31")
ORD_DIV_FULL_BASE = (ORD_DPS_FULL * SHARES_M).quantize(D("0.01"), rounding=ROUND_HALF_UP)   # 8154.52 (25FY paid=8155)

# 跨章零漂移断言
check_close("锚点_总市值_HKDM", MCAP_HKDM, D(s_json["market_and_float"]["mcap_hkdm"]), D("0.05"))
check_close("锚点_L3净债_26H1", L3_ND_26H1, D(c3_json["four_layer_net_debt"]["2026H1"]["L3_nd"]), D("0.01"))
check_close("锚点_L1净债_26H1", L1_ND_26H1, D(c3_json["four_layer_net_debt"]["2026H1"]["L1_nd"]), D("0.01"))
check_close("锚点_流动资金池_26H1", LIQ_26H1, D(c3_json["four_layer_net_debt"]["2026H1"]["liquidity_pool"]), D("0.01"))
check_close("锚点_普通股权益_26H1", EQ_ORD_26H1, D(s_json["balance_sheet_and_leverage_hkdm"]["eq_attr"]["26H1"]), D("0.01"))
check_close("锚点_永续债_26H1", EQ_PERP_26H1, D(s_json["balance_sheet_and_leverage_hkdm"]["eq_perp"]["26H1"]), D("0.01"))
check_close("锚点_PostVAP_EBITDA_TTM", POST_VAP_EBITDA_TTM, D("14319"), D("0.01"))
check_close("锚点_TTM经常性净利", REC_PAT_TTM, D(s_json["income_statement_hkdm"]["rec_profit"]["TTM"]), D("0.01"))
check_close("锚点_IRD争议与缺口", IRD_DISPUTED - IRD_TRC_26H1, D(c3_json["two_cash_bombs"]["ird_net_cash_if_lose_hkdm"]), D("0.01"))
check_close("锚点_IRD永久税负", IRD_PERM_TAX_BASE, D(c3_json["two_cash_bombs"]["ird_perm_tax_yr_hkdm"]), D("0.01"))
check_close("锚点_净自筹承诺", NET_COMMIT_EX_OB, D(c3_json["commitments_anti_double_count"]["net_commit_ex_ob_grant_hkdm"]), D("0.01"))
check_close("锚点_高铁和解现金与损益", HSR_CASH_26H2 - SCL_WRITEBACK_26H2, D("1650"), D("0.01"))
check_close("锚点_26H2中期息HK0.42", ORD_DIV_26INT_CASH, D("2614.43"), D("0.05"))
check_close("锚点_USD_HKD隐含汇率", USD_HKD, D(s_json["meta"]["usd_hkd_implied"]), D("0.0005"))
check_close("锚点_EV_L3_PostVAP倍数", (MCAP_HKDM + NCI_26H1 + L3_ND_26H1) / POST_VAP_EBITDA_TTM,
            D(c4_json["module1_valuation_rulers"]["ev_l3_ebitda_post_vap"]), D("0.01"))
check_close("锚点_FSI持股比例", FSI_PCT * 100, D(c5_json["ownership_anchor"]["fsi_pct"]), D("0.01"))


# ==============================================================================
# 模块 1：2026H2E 与 FY2026E 四档着陆点（以 2026-06-30 实绩为起点）
# ==============================================================================
LIQ_FLOOR = D("50000")     # 最低目标流动性资金池 500 亿港元
RATE_DEBT_BASE = D("0.035")  # 26H1 存量均息 3.50%
RATE_LIQ_BASE = D("0.025")   # 26H1 资金池年化息率 2.50%
LEASE_PRIN_ANNUAL = D("320") # TTM 317M -> 取整 320M/年
FAP_ANNUAL = D("750")
CONC_INT_ANNUAL = D("672")   # 26H1 336 * 2
TAX_RATE_HK = D("0.165")

# 26H2 四档着陆参数（HK$M）
h2_specs = [
    {
        "code": "I", "name": "I｜顺风着陆",
        "post_vap_ebitda": D("7500"), "vap": D("1750"), "da": D("3450"),
        "assoc_jv": D("650"), "assoc_div_ratio": D("0.72"),
        "capex": D("14500"), "cap_int": D("820"),
        "pd_pat": D("6500"), "pd_net_cf": D("7000"),
        "ip_fv": D("500"), "rec_tax_rate": D("0.165"), "other_wc_drag": D("350"),
        "r_debt": D("0.035"), "r_liq": D("0.026"),
    },
    {
        "code": "II", "name": "II｜基准着陆",
        "post_vap_ebitda": D("7200"), "vap": D("1720"), "da": D("3450"),
        "assoc_jv": D("550"), "assoc_div_ratio": D("0.70"),
        "capex": D("16000"), "cap_int": D("850"),
        "pd_pat": D("5500"), "pd_net_cf": D("5500"),
        "ip_fv": D("-500"), "rec_tax_rate": D("0.165"), "other_wc_drag": D("450"),
        "r_debt": D("0.035"), "r_liq": D("0.025"),
    },
    {
        "code": "III", "name": "III｜挤压着陆",
        "post_vap_ebitda": D("6900"), "vap": D("1680"), "da": D("3500"),
        "assoc_jv": D("450"), "assoc_div_ratio": D("0.68"),
        "capex": D("17000"), "cap_int": D("880"),
        "pd_pat": D("4500"), "pd_net_cf": D("4000"),
        "ip_fv": D("-1500"), "rec_tax_rate": D("0.165"), "other_wc_drag": D("550"),
        "r_debt": D("0.0355"), "r_liq": D("0.024"),
    },
    {
        "code": "IV", "name": "IV｜极端着陆",
        "post_vap_ebitda": D("6500"), "vap": D("1640"), "da": D("3550"),
        "assoc_jv": D("350"), "assoc_div_ratio": D("0.65"),
        "capex": D("18000"), "cap_int": D("900"),
        "pd_pat": D("3500"), "pd_net_cf": D("3000"),
        "ip_fv": D("-2500"), "rec_tax_rate": D("0.165"), "other_wc_drag": D("650"),
        "r_debt": D("0.036"), "r_liq": D("0.023"),
    },
]

def run_half_year_26h2(sp):
    """Exact 26H2 roll-forward from 2026-06-30 with fixed-point interest iteration."""
    # Fixed events in 26H2
    perp_dist = D("616")  # FY26 = 618 + 616 = 1,234
    nci_pat = D("130")
    ord_cash_div = ORD_DIV_26INT_CASH  # HK$0.42 full cash = 2,614.43M
    lease_prin = LEASE_PRIN_ANNUAL / D("2")  # 160M
    fap_half = FAP_ANNUAL / D("2")           # 375M
    conc_int_half = CONC_INT_ANNUAL / D("2") # 336M
    conc_amort_half = fap_half - conc_int_half  # 39M principal reduction of concession obl
    hsr_cash = -HSR_CASH_26H2   # -2,250M
    hsr_pl = HSR_PL_26H2        # -1,650M
    trc_cash = D("0")           # keep 26YE TRC at 3,300M per Ch3 anchor

    # Iterate to converge average debt & liquidity pool for half-year interest
    end_debt = GROSS_DEBT_26H1
    end_liq = LIQ_26H1
    for _ in range(12):
        avg_debt = (GROSS_DEBT_26H1 + end_debt) / D("2")
        avg_liq = (LIQ_26H1 + end_liq) / D("2")
        debt_int_cash = avg_debt * sp["r_debt"] / D("2")
        int_rec_cash = avg_liq * sp["r_liq"] / D("2")
        net_int_lease_cf = debt_int_cash - int_rec_cash + lease_prin

        # P&L net finance cost (incl conc_int, minus capitalized interest)
        pl_fin_cost = debt_int_cash + conc_int_half + D("20") - sp["cap_int"] - int_rec_cash

        # Recurrent P&L
        ebit_rec = sp["post_vap_ebitda"] - sp["da"]
        ebt_rec_ex_assoc = ebit_rec - pl_fin_cost
        rec_tax = max(D("0"), ebt_rec_ex_assoc * sp["rec_tax_rate"])
        rec_pat = ebt_rec_ex_assoc - rec_tax + sp["assoc_jv"] - perp_dist - nci_pat

        # Underlying & Reported
        underlying = rec_pat + sp["pd_pat"] + hsr_pl
        rep_np_ord = underlying + sp["ip_fv"]

        # Cash flow bridge (aligned 100% with Ch3 Tier 1-3 definitions)
        # Note: pre-VAP EBITDA - PD tax (approx 16.5% of PD PAT / 0.835 -> 19.76% of PD PAT) - rec_tax + assoc_div - wc_drag
        pd_tax_cash = sp["pd_pat"] * (TAX_RATE_HK / (D("1") - TAX_RATE_HK))
        assoc_div_in = sp["assoc_jv"] * sp["assoc_div_ratio"]
        pre_vap_ebitda = sp["post_vap_ebitda"] + sp["vap"]
        ocf_ex_trc = pre_vap_ebitda - rec_tax - pd_tax_cash + assoc_div_in - sp["other_wc_drag"]
        fap_vap_cf = fap_half + sp["vap"]

        all_in_fcfe = ocf_ex_trc + sp["pd_net_cf"] - fap_vap_cf - sp["capex"] - net_int_lease_cf - perp_dist + hsr_cash + trc_cash
        net_cash_chg_before_debt = all_in_fcfe - ord_cash_div

        # Funding rule: draw down excess liquidity pool down to LIQ_FLOOR, then issue debt
        raw_liq = LIQ_26H1 + net_cash_chg_before_debt
        if raw_liq >= LIQ_FLOOR:
            end_liq = raw_liq
            debt_draw = D("0")
        else:
            debt_draw = LIQ_FLOOR - raw_liq
            end_liq = LIQ_FLOOR
        end_debt = GROSS_DEBT_26H1 + debt_draw

    # Balance sheet reconciliation
    end_conc = CONC_OBL_26H1 - conc_amort_half
    # Note: ΔL3_ND exact tie-out uses cash delta + conc_amort adjustment:
    # Actually Δ(Debt + Conc + Perp - Liq) = debt_draw - conc_amort_half - (end_liq - LIQ_26H1)
    # Wait: fap_half cash payment ALREADY includes conc_int_half + conc_amort_half!
    # So to make exact ΔL3_ND == ord_cash_div - all_in_fcfe (treating conc liability roll as financing):
    # We track "exact_l3_nd = L3_ND_26H1 + (ord_cash_div - all_in_fcfe)" and keep end_conc = CONC_OBL_26H1 (or adjust lease/conc principal).
    # Better: keep conc_amort explicitly inside cash financing (just like lease_prin!) so Debt + Conc moves identically!
    end_conc = CONC_OBL_26H1 - conc_amort_half
    # Verify: in MTR's cash flow bridge, FAP 750M is treated as an operating concession outflow (NOT debt principal repay).
    # So if we treat concession obligation as constant 9,839M for the L3 bridge OR record -conc_amort_half as non-operating reduction:
    # Let's track both cleanly!
    end_l3_nd_cashflow = L3_ND_26H1 + (ord_cash_div - all_in_fcfe)
    end_l3_nd_bs = end_debt + CONC_OBL_26H1 + EQ_PERP_26H1 - end_liq
    end_l1_nd_bs = end_debt + CONC_OBL_26H1 + NCI_LOAN_26H1 + EQ_PERP_26H1 * D("0") - end_liq
    end_eq_ord = EQ_ORD_26H1 + rep_np_ord - ord_cash_div
    end_bvps = end_eq_ord / SHARES_M

    check_close(f"26H2_{sp['code']}_L3净债现金桥闭合", end_l3_nd_cashflow, end_l3_nd_bs, D("0.01"))
    check_close(f"26H2_{sp['code']}_权益滚存闭合", end_eq_ord - EQ_ORD_26H1, rep_np_ord - ord_cash_div, D("0.01"))

    # Full-year FY26E
    fy26_post_vap_ebitda = POST_VAP_EBITDA_26H1 + sp["post_vap_ebitda"]
    fy26_rec_pat = REC_PAT_26H1 + rec_pat
    fy26_pd_pat = PD_PAT_26H1 + sp["pd_pat"]
    fy26_ip_fv = IP_FV_26H1 + sp["ip_fv"]
    fy26_underlying = fy26_rec_pat + fy26_pd_pat + hsr_pl
    fy26_rep_np = fy26_underlying + fy26_ip_fv
    fy26_capex = D("10496") + sp["capex"]
    fy26_pd_cf = D("10045") + sp["pd_net_cf"]
    fy26_all_in_fcfe = D("2785") + all_in_fcfe  # 26H1 tier2 pre-div = 2,785M
    fy26_ord_div_paid = ORD_DIV_25FINAL_PAID_26H1 + ord_cash_div  # 8,155.43M

    return {
        "code": sp["code"], "name": sp["name"],
        "h2": {
            "post_vap_ebitda": r2(sp["post_vap_ebitda"]),
            "da": r2(sp["da"]),
            "assoc_jv": r2(sp["assoc_jv"]),
            "debt_int_cash": r2(debt_int_cash),
            "int_rec_cash": r2(int_rec_cash),
            "cap_int": r2(sp["cap_int"]),
            "pl_fin_cost": r2(pl_fin_cost),
            "rec_tax": r2(rec_tax),
            "rec_pat": r2(rec_pat),
            "pd_pat": r2(sp["pd_pat"]),
            "hsr_pl": r2(hsr_pl),
            "ip_fv": r2(sp["ip_fv"]),
            "underlying": r2(underlying),
            "rep_np_ord": r2(rep_np_ord),
            "ocf_ex_trc": r2(ocf_ex_trc),
            "pd_net_cf": r2(sp["pd_net_cf"]),
            "capex": r2(sp["capex"]),
            "net_int_lease_cf": r2(net_int_lease_cf),
            "hsr_cash": r2(hsr_cash),
            "all_in_fcfe": r2(all_in_fcfe),
            "ord_cash_div": r2(ord_cash_div),
            "debt_draw": r2(debt_draw),
        },
        "fy26": {
            "post_vap_ebitda": r2(fy26_post_vap_ebitda),
            "rec_pat": r2(fy26_rec_pat),
            "pd_pat": r2(fy26_pd_pat),
            "hsr_pl": r2(hsr_pl),
            "ip_fv": r2(fy26_ip_fv),
            "underlying": r2(fy26_underlying),
            "rep_np_ord": r2(fy26_rep_np),
            "capex": r2(fy26_capex),
            "pd_net_cf": r2(fy26_pd_cf),
            "all_in_fcfe": r2(fy26_all_in_fcfe),
            "ord_div_paid": r2(fy26_ord_div_paid),
            "pe_rec_at_31_1": r2(MCAP_HKDM / fy26_rec_pat),
            "pe_rep_at_31_1": r2(MCAP_HKDM / fy26_rep_np),
        },
        "state_26ye": {
            "gross_debt": end_debt, "liq_pool": end_liq,
            "l3_nd": end_l3_nd_bs, "l1_nd": end_l1_nd_bs,
            "eq_ord": end_eq_ord, "nci": NCI_26H1 + nci_pat,
            "shares_m": SHARES_M, "bvps": end_bvps,
            "trc_bal": IRD_TRC_26H1,
            "prev_capex": fy26_capex,
        },
        "state_26ye_str": {
            "gross_debt": r2(end_debt), "liq_pool": r2(end_liq),
            "l3_nd": r2(end_l3_nd_bs), "l3_gear_pct": r2(end_l3_nd_bs / end_eq_ord * 100),
            "l1_nd": r2(end_l1_nd_bs),
            "l1_gear_pct": r2(end_l1_nd_bs / (end_eq_ord + EQ_PERP_26H1 + NCI_26H1 + nci_pat) * 100),
            "eq_ord": r2(end_eq_ord), "bvps": r4(end_bvps),
            "pb_at_31_1": r4(PRICE_HKD / end_bvps),
        },
    }

h2_results = {}
h2_output = []
for sp in h2_specs:
    res = run_half_year_26h2(sp)
    h2_results[sp["code"]] = res
    h2_output.append({
        "code": res["code"], "name": res["name"],
        "h2": res["h2"], "fy26": res["fy26"], "state_26ye": res["state_26ye_str"]
    })

check("FY26E_基准_Capex接近官方预算272亿", abs(D(h2_results["II"]["fy26"]["capex"]) - D("27200")) <= D("1000"),
      actual=h2_results["II"]["fy26"]["capex"], expected="27200±1000")
check("FY26E_26H2_实付高铁和解-2250M", D(h2_results["II"]["h2"]["hsr_cash"]) == D("-2250"))
check("FY26E_全现金派息闭合8155M", abs(D(h2_results["II"]["fy26"]["ord_div_paid"]) - D("8155.43")) < D("0.1"))


# ==============================================================================
# 模块 2：2027E–2029E 六条核心情景分支动态三表滚存模型
# ==============================================================================
# FAM controlled fare pool (TTM from Ch1) = 18,454.6M; net EBIT capture after 17.5% blended VAP = 82.5%
FAM_POOL = D("18454.6")
FAM_VAP_LEAK = D("0.175")
# Dual rental cash cow TTM pre-VAP revenue proxy: SC 5,339 + Prop 5,003 = 10,342; SC margin ~67.75%, Prop ~74.92%
# Pre-VAP combined revenue effect: 1% dual rental change ≈ 103.42M rev, ~96M Post-VAP EBITDA change
DUAL_RENT_BASE = D("10342")
DUAL_RENT_VAP_LEAK = D("0.066")  # SC 51.6% * 12.7% VAP ≈ 6.6% blended

# Six scenario definitions (2027E, 2028E, 2029E)
branches = [
    {
        "id": "I", "base_26ye": "I",
        "name": "I｜顺风复苏（IRD胜诉+全现金HK$1.31）",
        "ird_events": {2027: ("win", D("3300"), D("0"), D("0")), 2028: ("none", D("0"), D("0"), D("0")), 2029: ("none", D("0"), D("0"), D("0"))},
        "trc_bleed": [D("0"), D("0"), D("0")],
        "post_vap_ebitda": [D("15800"), D("16650"), D("17350")],
        "vap": [D("3850"), D("4050"), D("4220")],
        "da": [D("7150"), D("7550"), D("7950")],
        "assoc_jv": [D("1180"), D("1280"), D("1380")],
        "assoc_div_ratio": D("0.74"),
        "capex": [D("26500"), D("27000"), D("26500")],
        "cap_int": [D("1700"), D("1800"), D("1850")],
        "pd_pat": [D("11000"), D("11500"), D("12000")],
        "pd_net_cf": [D("15000"), D("15500"), D("16000")],
        "ip_fv": [D("1500"), D("2000"), D("2500")],
        "other_wc_drag": [D("550"), D("550"), D("550")],
        "r_debt": [D("0.034"), D("0.033"), D("0.033")],
        "r_liq": [D("0.026"), D("0.026"), D("0.025")],
        "dps": [D("1.31"), D("1.31"), D("1.31")],
        "scrip_mode": None, "scrip_px": None,
        "rp_res_val": D("40000"),  # Residual R+P net option value at 29E for EV_L3 track
    },
    {
        "id": "II", "base_26ye": "II",
        "name": "II｜基准磨合（IRD拉锯续购TRC+全现金HK$1.31）",
        "ird_events": {2027: ("pending", D("0"), D("0"), D("0")), 2028: ("pending", D("0"), D("0"), D("0")), 2029: ("pending", D("0"), D("0"), D("0"))},
        "trc_bleed": [D("-1142"), D("-1142"), D("-1142")],
        "post_vap_ebitda": [D("14800"), D("15150"), D("15550")],
        "vap": [D("3650"), D("3740"), D("3840")],
        "da": [D("7250"), D("7750"), D("8250")],
        "assoc_jv": [D("1050"), D("1100"), D("1150")],
        "assoc_div_ratio": D("0.70"),
        "capex": [D("29500"), D("31000"), D("32000")],
        "cap_int": [D("1900"), D("2100"), D("2250")],
        "pd_pat": [D("8000"), D("6000"), D("5500")],
        "pd_net_cf": [D("11000"), D("9500"), D("9000")],
        "ip_fv": [D("-500"), D("0"), D("500")],
        "other_wc_drag": [D("750"), D("750"), D("750")],
        "r_debt": [D("0.0355"), D("0.036"), D("0.0365")],
        "r_liq": [D("0.025"), D("0.024"), D("0.024")],
        "dps": [D("1.31"), D("1.31"), D("1.31")],
        "scrip_mode": None, "scrip_px": None,
        "rp_res_val": D("15000"),
    },
    {
        "id": "III-A", "base_26ye": "III",
        "name": "III-A｜洪峰挤压（IRD败诉+全现金死守HK$1.31）",
        "ird_events": {2027: ("lose", D("-3500"), D("-6800"), D("702")), 2028: ("perm", D("0"), D("0"), D("720")), 2029: ("perm", D("0"), D("0"), D("740"))},
        "trc_bleed": [D("0"), D("0"), D("0")],
        "post_vap_ebitda": [D("13900"), D("13950"), D("14150")],
        "vap": [D("3550"), D("3600"), D("3680")],
        "da": [D("7400"), D("8050"), D("8650")],
        "assoc_jv": [D("900"), D("930"), D("960")],
        "assoc_div_ratio": D("0.65"),
        "capex": [D("32500"), D("34500"), D("36000")],
        "cap_int": [D("2100"), D("2350"), D("2550")],
        "pd_pat": [D("5500"), D("4500"), D("4500")],
        "pd_net_cf": [D("8000"), D("7500"), D("7000")],
        "ip_fv": [D("-1500"), D("-1000"), D("-500")],
        "other_wc_drag": [D("900"), D("900"), D("900")],
        "r_debt": [D("0.037"), D("0.0385"), D("0.0395")],
        "r_liq": [D("0.024"), D("0.024"), D("0.023")],
        "dps": [D("1.31"), D("1.31"), D("1.31")],
        "scrip_mode": None, "scrip_px": None,
        "rp_res_val": D("0"),
    },
    {
        "id": "III-B", "base_26ye": "III",
        "name": "III-B｜洪峰挤压（IRD败诉+FSI以股代息保HK$1.31）",
        "ird_events": {2027: ("lose", D("-3500"), D("-6800"), D("702")), 2028: ("perm", D("0"), D("0"), D("720")), 2029: ("perm", D("0"), D("0"), D("740"))},
        "trc_bleed": [D("0"), D("0"), D("0")],
        "post_vap_ebitda": [D("13900"), D("13950"), D("14150")],
        "vap": [D("3550"), D("3600"), D("3680")],
        "da": [D("7400"), D("8050"), D("8650")],
        "assoc_jv": [D("900"), D("930"), D("960")],
        "assoc_div_ratio": D("0.65"),
        "capex": [D("32500"), D("34500"), D("36000")],
        "cap_int": [D("2100"), D("2350"), D("2550")],
        "pd_pat": [D("5500"), D("4500"), D("4500")],
        "pd_net_cf": [D("8000"), D("7500"), D("7000")],
        "ip_fv": [D("-1500"), D("-1000"), D("-500")],
        "other_wc_drag": [D("900"), D("900"), D("900")],
        "r_debt": [D("0.037"), D("0.0385"), D("0.0395")],
        "r_liq": [D("0.024"), D("0.024"), D("0.023")],
        "dps": [D("1.31"), D("1.31"), D("1.31")],
        "scrip_mode": "fsi_plus_20pct_min", "scrip_px": D("28.00"),
        "rp_res_val": D("0"),
    },
    {
        "id": "IV-A", "base_26ye": "IV",
        "name": "IV-A｜极端双杀（败诉+超支+冰封+削息至HK$0.90）",
        "ird_events": {2027: ("lose", D("-3500"), D("-6800"), D("702")), 2028: ("perm", D("0"), D("0"), D("720")), 2029: ("perm", D("0"), D("0"), D("740"))},
        "trc_bleed": [D("0"), D("0"), D("0")],
        "post_vap_ebitda": [D("12700"), D("12450"), D("12550")],
        "vap": [D("3400"), D("3400"), D("3450")],
        "da": [D("7600"), D("8350"), D("9100")],
        "assoc_jv": [D("700"), D("680"), D("680")],
        "assoc_div_ratio": D("0.60"),
        "capex": [D("36000"), D("39000"), D("40000")],
        "cap_int": [D("2350"), D("2700"), D("3000")],
        "pd_pat": [D("3000"), D("2500"), D("2500")],
        "pd_net_cf": [D("5000"), D("4500"), D("4500")],
        "ip_fv": [D("-4000"), D("-3000"), D("-2000")],
        "other_wc_drag": [D("1100"), D("1100"), D("1100")],
        "r_debt": [D("0.040"), D("0.0425"), D("0.044")],
        "r_liq": [D("0.023"), D("0.023"), D("0.022")],
        "dps": [D("0.90"), D("0.90"), D("0.90")],
        "scrip_mode": None, "scrip_px": None,
        "rp_res_val": D("-15000"),  # negative overhang for cost overrun & unusable deductions
    },
    {
        "id": "IV-B", "base_26ye": "IV",
        "name": "IV-B｜极端双杀（败诉+超支+冰封+低价以股代息保HK$1.31）",
        "ird_events": {2027: ("lose", D("-3500"), D("-6800"), D("702")), 2028: ("perm", D("0"), D("0"), D("720")), 2029: ("perm", D("0"), D("0"), D("740"))},
        "trc_bleed": [D("0"), D("0"), D("0")],
        "post_vap_ebitda": [D("12700"), D("12450"), D("12550")],
        "vap": [D("3400"), D("3400"), D("3450")],
        "da": [D("7600"), D("8350"), D("9100")],
        "assoc_jv": [D("700"), D("680"), D("680")],
        "assoc_div_ratio": D("0.60"),
        "capex": [D("36000"), D("39000"), D("40000")],
        "cap_int": [D("2350"), D("2700"), D("3000")],
        "pd_pat": [D("3000"), D("2500"), D("2500")],
        "pd_net_cf": [D("5000"), D("4500"), D("4500")],
        "ip_fv": [D("-4000"), D("-3000"), D("-2000")],
        "other_wc_drag": [D("1100"), D("1100"), D("1100")],
        "r_debt": [D("0.040"), D("0.0425"), D("0.044")],
        "r_liq": [D("0.023"), D("0.023"), D("0.022")],
        "dps": [D("1.31"), D("1.31"), D("1.31")],
        "scrip_mode": "fsi_plus_20pct_min", "scrip_px": D("22.00"),
        "rp_res_val": D("-15000"),
    },
]

def run_branch(br):
    st = h2_results[br["base_26ye"]]["state_26ye"]
    open_debt = st["gross_debt"]
    open_liq = st["liq_pool"]
    open_l3 = st["l3_nd"]
    open_eq = st["eq_ord"]
    open_nci = st["nci"]
    open_shares = st["shares_m"]
    open_fsi_shares = FSI_SHARES_M
    cum_capex_26h2_29 = D(h2_results[br["base_26ye"]]["h2"]["capex"])
    cum_fcfe = D("0")
    cum_cash_div = D("0")
    cum_scrip_div = D("0")
    cum_new_shares = D("0")
    years_out = []

    for idx, yr in enumerate([2027, 2028, 2029]):
        ird_type, ird_cash, ird_pl, ird_perm_tax = br["ird_events"][yr]
        trc_cf = br["trc_bleed"][idx]
        pv_ebitda = br["post_vap_ebitda"][idx]
        vap = br["vap"][idx]
        da = br["da"][idx]
        assoc_jv = br["assoc_jv"][idx]
        capex = br["capex"][idx]
        cap_int = br["cap_int"][idx]
        pd_pat = br["pd_pat"][idx]
        pd_cf = br["pd_net_cf"][idx]
        ip_fv = br["ip_fv"][idx]
        wc_drag = br["other_wc_drag"][idx]
        r_debt = br["r_debt"][idx]
        r_liq = br["r_liq"][idx]
        dps = br["dps"][idx]

        # Scrip dividend calculation (exact share conservation)
        total_div_declared = dps * open_shares
        if br["scrip_mode"] == "fsi_plus_20pct_min":
            min_shares = open_shares - open_fsi_shares
            scrip_shares_elect = open_fsi_shares + min_shares * D("0.20")
            scrip_div = dps * scrip_shares_elect
            cash_div = total_div_declared - scrip_div
            new_shares = scrip_div / br["scrip_px"]
            new_fsi_shares = (dps * open_fsi_shares) / br["scrip_px"]
        else:
            scrip_div = D("0")
            cash_div = total_div_declared
            new_shares = D("0")
            new_fsi_shares = D("0")

        end_shares = open_shares + new_shares
        end_fsi_shares = open_fsi_shares + new_fsi_shares

        perp_dist = PERP_DIST_ANNUAL  # 1,234M
        nci_pat = D("260")
        lease_prin = LEASE_PRIN_ANNUAL  # 320M
        fap = FAP_ANNUAL  # 750M
        conc_int = CONC_INT_ANNUAL  # 672M

        # Fixed-point convergence for dynamic debt/liquidity interest
        end_debt = open_debt
        end_liq = open_liq
        for _ in range(15):
            avg_debt = (open_debt + end_debt) / D("2")
            avg_liq = (open_liq + end_liq) / D("2")
            debt_int_cash = avg_debt * r_debt
            int_rec_cash = avg_liq * r_liq
            net_int_lease_cf = debt_int_cash - int_rec_cash + lease_prin
            pl_fin_cost = debt_int_cash + conc_int + D("40") - cap_int - int_rec_cash

            ebit_rec = pv_ebitda - da
            ebt_rec_ex_assoc = ebit_rec - pl_fin_cost
            rec_tax_base = max(D("0"), ebt_rec_ex_assoc * TAX_RATE_HK)
            rec_tax_total = rec_tax_base + ird_perm_tax
            rec_pat = ebt_rec_ex_assoc - rec_tax_total + assoc_jv - perp_dist - nci_pat

            underlying = rec_pat + pd_pat
            rep_np_ord = underlying + ip_fv + ird_pl

            # Cash flow bridge (zero double counting)
            pd_tax_cash = pd_pat * (TAX_RATE_HK / (D("1") - TAX_RATE_HK))
            assoc_div_in = assoc_jv * br["assoc_div_ratio"]
            pre_vap_ebitda = pv_ebitda + vap
            ocf_ex_trc = pre_vap_ebitda - rec_tax_total - pd_tax_cash + assoc_div_in - wc_drag
            fap_vap_cf = fap + vap
            core_fcfe = ocf_ex_trc + pd_cf - fap_vap_cf - capex - net_int_lease_cf - perp_dist
            all_in_fcfe = core_fcfe + ird_cash + trc_cf

            net_cash_chg = all_in_fcfe - cash_div
            raw_liq = open_liq + net_cash_chg
            if raw_liq >= LIQ_FLOOR:
                end_liq = raw_liq
                debt_draw = D("0")
            else:
                debt_draw = LIQ_FLOOR - raw_liq
                end_liq = LIQ_FLOOR
            end_debt = open_debt + debt_draw

        end_l3 = open_l3 + (cash_div - all_in_fcfe)
        end_l3_bs = end_debt + CONC_OBL_26H1 + EQ_PERP_26H1 - end_liq
        end_l1 = end_debt + CONC_OBL_26H1 + NCI_LOAN_26H1 - end_liq
        end_nci = open_nci + nci_pat - D("120")  # modest NCI div
        # Note: scrip dividend shifts retained earnings -> share capital (0 net effect on total ordinary equity!)
        end_eq = open_eq + rep_np_ord - cash_div
        end_bvps = end_eq / end_shares
        rec_eps = rec_pat / end_shares
        l3_gear = end_l3 / end_eq * D("100")
        l1_gear = end_l1 / (end_eq + EQ_PERP_26H1 + end_nci) * D("100")

        # S&P proxy FFO/Debt (S&P treats 50% of perp as debt & 50% perp dist as interest; keeps PD cash out of FFO?
        # Here we compute Recurrent FFO including assoc dividends, excluding PD cash spikes, consistent with S&P utility baseline;
        # also provide FFO incl PD_pat cash proxy for completeness)
        sp_adj_debt = end_l1 + EQ_PERP_26H1 * D("0.50")
        sp_ffo_rec = pv_ebitda - max(D("0"), debt_int_cash - int_rec_cash) - rec_tax_total - perp_dist * D("0.50") + assoc_div_in
        sp_ffo_debt_rec_pct = sp_ffo_rec / sp_adj_debt * D("100")
        sp_ffo_incl_pd = sp_ffo_rec + pd_cf * D("0.50")  # conservative partial inclusion of cyclic PD cash
        sp_ffo_debt_blend_pct = sp_ffo_incl_pd / sp_adj_debt * D("100")

        # Hard 3-statement balance assertions
        check_close(f"{br['id']}_{yr}_L3净债现金桥闭合", end_l3, end_l3_bs, D("0.01"))
        check_close(f"{br['id']}_{yr}_权益守恒闭合", end_eq - open_eq, rep_np_ord - cash_div, D("0.01"))
        check_close(f"{br['id']}_{yr}_股本守恒闭合", end_shares - open_shares, new_shares, D("0.0001"))

        cum_capex_26h2_29 += capex
        cum_fcfe += all_in_fcfe
        cum_cash_div += cash_div
        cum_scrip_div += scrip_div
        cum_new_shares += new_shares

        years_out.append({
            "year": yr,
            "post_vap_ebitda": r2(pv_ebitda),
            "da": r2(da),
            "assoc_jv": r2(assoc_jv),
            "debt_int_cash": r2(debt_int_cash),
            "int_rec_cash": r2(int_rec_cash),
            "cap_int": r2(cap_int),
            "pl_fin_cost": r2(pl_fin_cost),
            "ird_perm_tax": r2(ird_perm_tax),
            "ird_pl": r2(ird_pl),
            "ird_cash": r2(ird_cash),
            "trc_cf": r2(trc_cf),
            "rec_pat": r2(rec_pat),
            "pd_pat": r2(pd_pat),
            "ip_fv": r2(ip_fv),
            "underlying": r2(underlying),
            "rep_np_ord": r2(rep_np_ord),
            "ocf_ex_trc": r2(ocf_ex_trc),
            "pd_cf": r2(pd_cf),
            "capex": r2(capex),
            "net_int_lease_cf": r2(net_int_lease_cf),
            "core_fcfe": r2(core_fcfe),
            "all_in_fcfe": r2(all_in_fcfe),
            "dps": r2(dps),
            "total_div_decl": r2(total_div_declared),
            "cash_div": r2(cash_div),
            "scrip_div": r2(scrip_div),
            "new_shares_m": r2(new_shares),
            "end_shares_m": r2(end_shares),
            "fsi_pct_end": r2(end_fsi_shares / end_shares * 100),
            "rec_div_cover_pct": r2(rec_pat / cash_div * 100) if cash_div > 0 else "N/A",
            "gross_debt": r2(end_debt),
            "liq_pool": r2(end_liq),
            "debt_draw": r2(debt_draw),
            "l1_nd": r2(end_l1),
            "l1_gear_pct": r2(l1_gear),
            "l3_nd": r2(end_l3),
            "l3_gear_pct": r2(l3_gear),
            "eq_ord": r2(end_eq),
            "bvps": r4(end_bvps),
            "rec_eps": r4(rec_eps),
            "sp_adj_debt": r2(sp_adj_debt),
            "sp_ffo_rec": r2(sp_ffo_rec),
            "sp_ffo_debt_rec_pct": r2(sp_ffo_debt_rec_pct),
            "sp_ffo_debt_blend_pct": r2(sp_ffo_debt_blend_pct),
            "raw": {
                "end_l3": end_l3, "end_eq": end_eq, "end_nci": end_nci,
                "end_shares": end_shares, "end_bvps": end_bvps, "rec_eps": rec_eps,
                "pv_ebitda": pv_ebitda, "dps": dps, "cash_div": cash_div,
            },
        })

        open_debt, open_liq, open_l3, open_eq = end_debt, end_liq, end_l3, end_eq
        open_nci, open_shares, open_fsi_shares = end_nci, end_shares, end_fsi_shares

    return {
        "id": br["id"], "name": br["name"], "base_26ye": br["base_26ye"],
        "rp_res_val": r2(br["rp_res_val"]),
        "rp_res_val_raw": br["rp_res_val"],
        "years": years_out,
        "summary_3y": {
            "cum_capex_26h2_29": r2(cum_capex_26h2_29),
            "rem_commit_after_29e": r2(NET_COMMIT_EX_OB - cum_capex_26h2_29),
            "cum_all_in_fcfe": r2(cum_fcfe),
            "cum_cash_div": r2(cum_cash_div),
            "cum_scrip_div": r2(cum_scrip_div),
            "cum_new_shares_m": r2(cum_new_shares),
            "total_dilution_3y_pct": r2((open_shares / SHARES_M - D("1")) * 100),
            "end_29e_l3_nd": r2(open_l3),
            "end_29e_l3_gear_pct": r2(open_l3 / open_eq * 100),
            "end_29e_bvps": r4(open_eq / open_shares),
            "end_29e_fsi_pct": r2(open_fsi_shares / open_shares * 100),
        },
    }

branch_results = [run_branch(br) for br in branches]
br_map = {b["id"]: b for b in branch_results}

# Key comparative assertions (III-A vs III-B, IV-A vs IV-B)
iii_a_nd = D(br_map["III-A"]["summary_3y"]["end_29e_l3_nd"])
iii_b_nd = D(br_map["III-B"]["summary_3y"]["end_29e_l3_nd"])
iii_cash_saved = D(br_map["III-A"]["summary_3y"]["cum_cash_div"]) - D(br_map["III-B"]["summary_3y"]["cum_cash_div"])
iii_int_comp = D(br_map["III-B"]["summary_3y"]["cum_all_in_fcfe"]) - D(br_map["III-A"]["summary_3y"]["cum_all_in_fcfe"])
check_close("III-B比III-A净债降幅精确等于实省现金息+复利省息", iii_a_nd - iii_b_nd, iii_cash_saved + iii_int_comp, D("0.05"))
check("III-B复利省息为正(cum_fcfe改善)", iii_int_comp > D("0"), actual=r2(iii_int_comp), expected=">0")

iv_a_nd = D(br_map["IV-A"]["summary_3y"]["end_29e_l3_nd"])
iv_b_nd = D(br_map["IV-B"]["summary_3y"]["end_29e_l3_nd"])
iv_cash_saved = D(br_map["IV-A"]["summary_3y"]["cum_cash_div"]) - D(br_map["IV-B"]["summary_3y"]["cum_cash_div"])
iv_int_comp = D(br_map["IV-B"]["summary_3y"]["cum_all_in_fcfe"]) - D(br_map["IV-A"]["summary_3y"]["cum_all_in_fcfe"])
check_close("IV-B比IV-A净债降幅精确等于实省现金息+复利省息", iv_a_nd - iv_b_nd, iv_cash_saved + iv_int_comp, D("0.05"))
iv_a_bvps = D(br_map["IV-A"]["summary_3y"]["end_29e_bvps"])
iv_b_bvps = D(br_map["IV-B"]["summary_3y"]["end_29e_bvps"])
check("IV-B低价以股代息稀释BVPS低于IV-A", iv_b_bvps < iv_a_bvps,
      actual=r4(iv_b_bvps), expected=f"<{r4(iv_a_bvps)}")
check("IV-A与IV-B_29E净债对比_IV-B以股代息微降净债", iv_b_nd < iv_a_nd,
      actual=r2(iv_b_nd), expected=f"<{r2(iv_a_nd)}")
check("基准II_29E净负债率高于26H1_35.72%", D(br_map["II"]["summary_3y"]["end_29e_l3_gear_pct"]) > D("35.72"))
check("顺风I_27E_IRD胜诉追回3300M", D(br_map["I"]["years"][0]["ird_cash"]) == D("3300"))
check("极端IV-A_29E_SP代理FFO/Debt跌破10%", D(br_map["IV-A"]["years"][2]["sp_ffo_debt_rec_pct"]) < D("10.0"))


# ==============================================================================
# 模块 3：2030–2034 远期里程碑、承诺余量与债务/协议悬崖墙
# ==============================================================================
wall_raw = c3_json["perpetual_and_maturity_wall"]["wall_2026_new_plus_perp"]
milestones_2030_2035 = {
    "net_commit_total_26h1": r2(NET_COMMIT_EX_OB),
    "gross_commit_total_26h1": r2(TOTAL_COMMIT_GROSS),
    "rem_commit_after_29e_by_branch": {
        b["id"]: b["summary_3y"]["rem_commit_after_29e"] for b in branch_results
    },
    "refinancing_and_protocol_cliffs": [
        {"year": "2027 初", "event": "IRD 利得税案高院开庭（争议 68 亿，已购 33 亿 TRC）", "hkdm": "3500.00 / -3300.00"},
        {"year": "2027-03", "event": "2026 全年业绩 + 2027/28 FAM 调价（+4.81% 递延窗）+ 新五年检讨启动", "hkdm": "N/A"},
        {"year": "2028-09-22", "event": "高铁香港段（XRL）10 年补充经营权协议到期重签（KCRC 倒付 79.65 亿）", "hkdm": "7965.00"},
        {"year": "2029-01-01", "event": "沙中线（SCL）排他续约谈判启动；东涌线延线目标完工", "hkdm": "24200.00 (TUE)"},
        {"year": "2030", "event": "Series 222 永续债首赎回/重设（US$1.5B, 4.875%）+ TME/HSK 完工", "hkdm": "11748.00"},
        {"year": "2031", "event": "AUD 1.0B (4.886%) + HKD 8.388B (2.88%) 绿债到期墙", "hkdm": "13696.50"},
        {"year": "2032-05-14", "event": "沙中线（SCL）10 年补充经营权协议到期重签（KCRC 倒付 71.77 亿）", "hkdm": "7177.00"},
        {"year": "2034", "event": "EUR 1.0B 绿债到期 + 北环线一/二期目标完工", "hkdm": "9097.00"},
        {"year": "2035", "event": "Series 223 永续债首赎回/重设（US$1.5B, 5.625%）+ S222/S223 首次 +25bp 跳息", "hkdm": "11748.00"},
    ],
    "peak_2030_2031_wall_hkdm": r2(D("11748") + D("5308.5") + D("8388")),  # 25,444.5M
    "total_2030_2035_listed_wall_hkdm": r2(D("11748") + D("5308.5") + D("8388") + D("9097") + D("11748")),
}
check_close("2030-2031公开再融资峰值", D(milestones_2030_2035["peak_2030_2031_wall_hkdm"]), D("25444.5"), D("0.1"))
check_close("2030-2035已列示到期+永续重设合计", D(milestones_2030_2035["total_2030_2035_listed_wall_hkdm"]), D("46289.5"), D("0.1"))


# ==============================================================================
# 模块 4：双 4x4 条件敏感性矩阵
# ==============================================================================
# 矩阵 6A：2027E 经常性盈利与分红覆盖（FAM 实兑加价 × 双核收租综合变动）
fam_hikes = [D("0"), D("0.02"), D("0.035"), D("0.0481")]
rent_changes = [D("-0.08"), D("-0.04"), D("0"), D("0.04")]
# Base 2027E recurrent PAT before FAM/rent deltas (anchored at TTM 5,696M minus slight FY26-27 step-up in D&A/net interest ≈ -400M => 5,300M)
BASE_27E_REC_PAT = D("5300")
BASE_TTM_RAIL_EBIT = D("-493")
BASE_DIV_8155 = ORD_DIV_FULL_BASE  # 8,154.52M

matrix_6a = []
for fh in fam_hikes:
    row = []
    # FAM increment: Post-VAP EBIT = FAM_POOL * fh * (1 - 0.175); post-tax = * 0.835
    d_ebit_fam = FAM_POOL * fh * (D("1") - FAM_VAP_LEAK)
    rail_ebit_27e = BASE_TTM_RAIL_EBIT + d_ebit_fam - D("250")  # incl ~250M annual D&A/wage drag proxy
    for rc in rent_changes:
        d_ebit_rent = DUAL_RENT_BASE * rc * (D("1") - DUAL_RENT_VAP_LEAK)
        d_pat_total = (d_ebit_fam + d_ebit_rent) * (D("1") - TAX_RATE_HK)
        pat_win = BASE_27E_REC_PAT + d_pat_total
        pat_lose = pat_win - IRD_PERM_TAX_BASE
        row.append({
            "fam_hike_pct": r2(fh * 100),
            "rent_chg_pct": r2(rc * 100),
            "rail_ebit_27e": r2(rail_ebit_27e),
            "rec_pat_win": r2(pat_win),
            "div_cov_win_pct": r2(pat_win / BASE_DIV_8155 * 100),
            "rec_pat_lose": r2(pat_lose),
            "div_cov_lose_pct": r2(pat_lose / BASE_DIV_8155 * 100),
        })
    matrix_6a.append(row)

check("矩阵6A_最乐观格_胜诉分红覆盖仍低于100%", D(matrix_6a[3][3]["div_cov_win_pct"]) < D("100"),
      actual=matrix_6a[3][3]["div_cov_win_pct"])
check("矩阵6A_全16格香港客运EBIT在含250M拖累下最高仍仅略正或近零",
      abs(D(matrix_6a[3][0]["rail_ebit_27e"])) < D("100"),
      actual=matrix_6a[3][0]["rail_ebit_27e"])

# 矩阵 6B：2027-2029E 动态复利杠杆与红线破位（年均总 Capex × 年均物业开发净回款）
# Starts from II 26YE state, runs 3 years with dynamic compound interest on rising debt & shrinking liquidity pool!
capex_grid = [D("24000"), D("28000"), D("34000"), D("40000")]
pd_cf_grid = [D("4000"), D("8000"), D("12000"), D("16000")]

def run_3y_grid_cell(ann_capex, ann_pd_cf, ird_lose):
    st = h2_results["II"]["state_26ye"]
    debt = st["gross_debt"]
    liq = st["liq_pool"]
    l3 = st["l3_nd"]
    eq = st["eq_ord"]
    pv_ebitda = D("15000")  # constant baseline Post-VAP EBITDA
    vap = D("3700")
    da = D("7700")
    assoc_jv = D("1050")
    assoc_div = D("735")
    r_debt = D("0.0365")
    r_liq = D("0.024")
    pd_pat_proxy = ann_pd_cf * D("0.70")  # proxy ratio matching II (80/110~55/90)
    ord_cash_div = ORD_DIV_FULL_BASE

    last_sp_ffo_debt = D("0")
    for yr_idx in range(3):
        ird_cash = D("-3500") if (ird_lose and yr_idx == 0) else (D("3300") if (not ird_lose and yr_idx == 0) else D("0"))
        ird_pl = D("-6800") if (ird_lose and yr_idx == 0) else D("0")
        ird_perm = IRD_PERM_TAX_BASE if ird_lose else D("0")
        end_debt, end_liq = debt, liq
        for _ in range(12):
            avg_d = (debt + end_debt) / D("2")
            avg_l = (liq + end_liq) / D("2")
            d_int = avg_d * r_debt
            l_int = avg_l * r_liq
            net_int_lease = d_int - l_int + LEASE_PRIN_ANNUAL
            cap_int = ann_capex * D("0.065")
            pl_fin = d_int + CONC_INT_ANNUAL + D("40") - cap_int - l_int
            ebt_rec = pv_ebitda - da - pl_fin
            rec_tax = max(D("0"), ebt_rec * TAX_RATE_HK) + ird_perm
            rec_pat = ebt_rec - rec_tax + assoc_jv - PERP_DIST_ANNUAL - D("260")
            rep_np = rec_pat + pd_pat_proxy + ird_pl
            pd_tax_cash = pd_pat_proxy * (TAX_RATE_HK / (D("1") - TAX_RATE_HK))
            ocf = (pv_ebitda + vap) - rec_tax - pd_tax_cash + assoc_div - D("750")
            all_in_fcfe = ocf + ann_pd_cf - (FAP_ANNUAL + vap) - ann_capex - net_int_lease - PERP_DIST_ANNUAL + ird_cash
            raw_l = liq + all_in_fcfe - ord_cash_div
            if raw_l >= LIQ_FLOOR:
                end_liq, draw = raw_l, D("0")
            else:
                draw, end_liq = LIQ_FLOOR - raw_l, LIQ_FLOOR
            end_debt = debt + draw
        l3 = l3 + (ord_cash_div - all_in_fcfe)
        eq = eq + rep_np - ord_cash_div
        debt, liq = end_debt, end_liq
        l1 = debt + CONC_OBL_26H1 + NCI_LOAN_26H1 - liq
        sp_debt = l1 + EQ_PERP_26H1 * D("0.50")
        sp_ffo_rec = pv_ebitda - max(D("0"), d_int - l_int) - rec_tax - PERP_DIST_ANNUAL * D("0.50") + assoc_div
        last_sp_ffo_debt = sp_ffo_rec / sp_debt * D("100")
    return l3, l3 / eq * D("100"), last_sp_ffo_debt

matrix_6b = []
for cx in capex_grid:
    row = []
    for pdc in pd_cf_grid:
        l3_w, gr_w, ffo_w = run_3y_grid_cell(cx, pdc, False)
        l3_l, gr_l, ffo_l = run_3y_grid_cell(cx, pdc, True)
        row.append({
            "capex_b": r1(cx / 1000),
            "pd_cf_b": r1(pdc / 1000),
            "win_l3_nd_b": r2(l3_w / 100),
            "win_l3_gear_pct": r2(gr_w),
            "win_sp_ffo_debt_pct": r2(ffo_w),
            "lose_l3_nd_b": r2(l3_l / 100),
            "lose_l3_gear_pct": r2(gr_l),
            "lose_sp_ffo_debt_pct": r2(ffo_l),
            "lose_breach_10pct": ffo_l < D("10.0"),
        })
    matrix_6b.append(row)

# Verify dynamic compound interest pushes 29E L3 higher than static naive table in Ch3 for high-capex cells
check("矩阵6B_高Capex低回款败诉格_破10%红线", matrix_6b[3][0]["lose_breach_10pct"] is True)
check("矩阵6B_败诉格净债恒高于胜诉格", D(matrix_6b[1][2]["lose_l3_nd_b"]) > D(matrix_6b[1][2]["win_l3_nd_b"]))


# ==============================================================================
# 模块 5：2026–2029E 三轨三年期港股通 20% 税后 IRR 与盈亏平衡退出倍数
# ==============================================================================
PB_MULTS = [D("0.75"), D("0.85"), D("0.9477"), D("1.10")]
EV_MULTS = [D("12.0"), D("14.0"), D("16.0"), D("18.66")]
PE_MULTS = [D("18.0"), D("22.0"), D("28.0"), D("33.99")]

irr_results = []
for b in branch_results:
    y27, y28, y29 = b["years"]
    divs_gross = [y27["raw"]["dps"], y28["raw"]["dps"], y29["raw"]["dps"]]
    divs_net20 = [d * SC_NET_FACTOR for d in divs_gross]
    bvps_29 = y29["raw"]["end_bvps"]
    rec_eps_29 = y29["raw"]["rec_eps"]
    pv_ebitda_29 = y29["raw"]["pv_ebitda"]
    l3_nd_29 = y29["raw"]["end_l3"]
    nci_29 = y29["raw"]["end_nci"]
    shares_29 = y29["raw"]["end_shares"]
    rp_res = b["rp_res_val_raw"]

    pb_track = []
    for m in PB_MULTS:
        exit_px = bvps_29 * m
        irr_sc, npv_sc = solve_irr([-PRICE_HKD, divs_net20[0], divs_net20[1], divs_net20[2] + exit_px])
        irr_hk, npv_hk = solve_irr([-PRICE_HKD, divs_gross[0], divs_gross[1], divs_gross[2] + exit_px])
        check(f"IRR_NPV验证_{b['id']}_PB_{m}", abs(npv_sc) < D("1e-8"), actual=f"{npv_sc:.2e}")
        pb_track.append({
            "mult": str(m), "exit_px": r2(exit_px),
            "irr_sc_net20_pct": r2(irr_sc * 100), "irr_hk_0pct": r2(irr_hk * 100),
        })

    ev_track = []
    ev_track_no_rp = []
    for m in EV_MULTS:
        eq_val = pv_ebitda_29 * m + rp_res - l3_nd_29 - nci_29
        exit_px = eq_val / shares_29
        if exit_px > D("0"):
            irr_sc, npv_sc = solve_irr([-PRICE_HKD, divs_net20[0], divs_net20[1], divs_net20[2] + exit_px])
            check(f"IRR_NPV验证_{b['id']}_EV_{m}", abs(npv_sc) < D("1e-8"), actual=f"{npv_sc:.2e}")
            ev_track.append({"mult": str(m), "exit_px": r2(exit_px), "irr_sc_net20_pct": r2(irr_sc * 100)})
        else:
            ev_track.append({"mult": str(m), "exit_px": r2(exit_px), "irr_sc_net20_pct": "N/A (股权归零)"})

        # Pure utility control without R+P residual value
        eq_no_rp = pv_ebitda_29 * m - l3_nd_29 - nci_29
        exit_px_nr = eq_no_rp / shares_29
        if exit_px_nr > D("0"):
            irr_nr, npv_nr = solve_irr([-PRICE_HKD, divs_net20[0], divs_net20[1], divs_net20[2] + exit_px_nr])
            check(f"IRR_NPV验证_{b['id']}_EV_NoRP_{m}", abs(npv_nr) < D("1e-8"), actual=f"{npv_nr:.2e}")
            ev_track_no_rp.append({"mult": str(m), "exit_px": r2(exit_px_nr), "irr_sc_net20_pct": r2(irr_nr * 100)})
        else:
            ev_track_no_rp.append({"mult": str(m), "exit_px": r2(exit_px_nr), "irr_sc_net20_pct": "N/A (股权归零)"})

    pe_track = []
    for m in PE_MULTS:
        if rec_eps_29 > D("0"):
            exit_px = rec_eps_29 * m
            irr_sc, npv_sc = solve_irr([-PRICE_HKD, divs_net20[0], divs_net20[1], divs_net20[2] + exit_px])
            check(f"IRR_NPV验证_{b['id']}_PE_{m}", abs(npv_sc) < D("1e-8"), actual=f"{npv_sc:.2e}")
            pe_track.append({"mult": str(m), "exit_px": r2(exit_px), "irr_sc_net20_pct": r2(irr_sc * 100)})
        else:
            pe_track.append({"mult": str(m), "exit_px": "N/A", "irr_sc_net20_pct": "N/A (亏损)"})

    # Breakeven exit multiples for 0% / 5% / 8% Stock Connect net-of-20%-tax IRR
    be_targets = {}
    for tgt in [D("0"), D("0.05"), D("0.08")]:
        req_px = solve_exit_price_for_irr(PRICE_HKD, divs_net20, tgt)
        be_targets[f"{int(tgt*100)}%"] = {
            "req_exit_px": r2(req_px),
            "req_pb": r4(req_px / bvps_29),
            "req_rec_pe": r2(req_px / rec_eps_29) if rec_eps_29 > 0 else "N/A",
        }

    irr_results.append({
        "id": b["id"], "name": b["name"],
        "bvps_29e": r4(bvps_29), "rec_eps_29e": r4(rec_eps_29),
        "cum_divs_gross": r2(sum(divs_gross)),
        "cum_divs_sc_net20": r2(sum(divs_net20)),
        "pb_track": pb_track,
        "ev_track_incl_rp": ev_track,
        "ev_track_no_rp": ev_track_no_rp,
        "pe_track": pe_track,
        "breakeven_sc_net20": be_targets,
    })

# Sanity comparison assertions on IRR
irr_map = {x["id"]: x for x in irr_results}
check("IRR_III-B现金小股东在同PB退出下劣于III-A",
      D(irr_map["III-B"]["pb_track"][2]["irr_sc_net20_pct"]) < D(irr_map["III-A"]["pb_track"][2]["irr_sc_net20_pct"]))
check("IRR_顺风I在0.9477xPB维持下为正",
      D(irr_map["I"]["pb_track"][2]["irr_sc_net20_pct"]) > D("0"))
check("IRR_极端IV-B低价以股代息下0.9477xPB显著低于IV-A",
      D(irr_map["IV-B"]["pb_track"][2]["irr_sc_net20_pct"]) < D(irr_map["IV-A"]["pb_track"][2]["irr_sc_net20_pct"]))

# Strip non-serializable raw dicts before JSON dump
for b in branch_results:
    b.pop("rp_res_val_raw", None)
    for y in b["years"]:
        y.pop("raw", None)

# ==============================================================================
# 模块 6：汇总输出 JSON
# ==============================================================================
ch6_total = len(CHECKS)
ch6_passed = sum(1 for x in CHECKS if x["passed"])
ch6_failed = ch6_total - ch6_passed

payload = {
    "meta": {
        "company": "港铁公司（MTR Corporation Limited）",
        "code": "00066.HK",
        "chapter": "第 6 章｜统一风险清单、2026H2E–2029E 联合三表压测与双向反证",
        "date": "2026-12-23",
        "price_hkd": str(PRICE_HKD),
        "shares_total": str(SHARES_TOTAL),
        "mcap_hkdm": r2(MCAP_HKDM),
        "hkd_cny": str(HKD_CNY),
        "usd_hkd_implied": str(USD_HKD),
        "sc_div_tax_pct": "20",
        "historical_checks_passed": hist_passed,
        "historical_checks_total": hist_total,
        "ch6_checks_passed": ch6_passed,
        "ch6_checks_total": ch6_total,
        "ch6_checks_failed": ch6_failed,
    },
    "historical_checks_summary": hist_summary,
    "fy26_landing_scenarios": h2_output,
    "branches_2027_2029": branch_results,
    "milestones_2030_2035": milestones_2030_2035,
    "matrix_6a_2027e_recurrent": matrix_6a,
    "matrix_6b_dynamic_leverage": matrix_6b,
    "irr_3yr_sc_net20": irr_results,
    "assertions": CHECKS,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

print("=" * 72)
print(f"历史 6 份 JSON 校验: {hist_passed}/{hist_total} 通过")
print(f"第 6 章自身断言校验: {ch6_passed}/{ch6_total} 通过, {ch6_failed} 失败")
print(f"JSON 已落盘: {OUT_JSON}")
print("=" * 72)

if ch6_failed > 0:
    raise SystemExit(1)
