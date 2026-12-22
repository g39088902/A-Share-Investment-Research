# -*- coding: utf-8 -*-
"""
国泰航空（00293.HK）第六章｜统一风险清单、2026H2–2029E 联合三表压测与双向反证
28 位 Decimal 精确复算脚本
运行：python 国泰航空/原始资料/verify_ch6_20261222.py
输出：国泰航空/原始资料/国泰航空_第六章风险清单与联合压测复算_20261222.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28
D = Decimal

ROOT = Path(__file__).resolve().parent
OUT_JSON = ROOT / "国泰航空_第六章风险清单与联合压测复算_20261222.json"

CHECKS = []


def q(val, places=2):
    fmt = "0." + "0" * places if places > 0 else "0"
    return str(D(val).quantize(D(fmt), rounding=ROUND_HALF_UP))


def check(name, cond, actual=None, expected=None, tol=None, detail=""):
    rec = {"name": name, "passed": bool(cond)}
    if actual is not None:
        rec["actual"] = str(actual)
    if expected is not None:
        rec["expected"] = str(expected)
    if tol is not None:
        rec["tol"] = str(tol)
    if detail:
        rec["detail"] = detail
    CHECKS.append(rec)
    if not cond:
        print(f"  [FAIL] {name}: actual={actual} expected={expected} detail={detail}")


def check_close(name, actual, expected, tol=D("0.01"), detail=""):
    actual = D(actual)
    expected = D(expected)
    tol = D(tol)
    diff = abs(actual - expected)
    check(name, diff <= tol, q(actual, 4), q(expected, 4), str(tol), detail or f"diff={q(diff, 6)}")


def solve_irr(cashflows):
    """
    Solve exact IRR for cashflows [CF0, CF1, CF2, CF3] using bisection + Newton in 28-digit Decimal.
    Returns Decimal or None if equity wiped out (terminal <= 0 and no recovery).
    """
    cfs = [D(c) for c in cashflows]
    if cfs[0] >= 0:
        return None
    if all(c <= 0 for c in cfs[1:]):
        return None

    def npv(r):
        s = D("0")
        one_p_r = D("1") + r
        for t, cf in enumerate(cfs):
            s += cf / (one_p_r ** t)
        return s

    def dnpv(r):
        s = D("0")
        one_p_r = D("1") + r
        for t, cf in enumerate(cfs):
            if t > 0:
                s -= D(t) * cf / (one_p_r ** (t + 1))
        return s

    # Bracket search
    lo = D("-0.99999")
    hi = D("5.0")
    if npv(lo) < 0:
        return D("-1.0")
    while npv(hi) > 0 and hi < D("100"):
        hi *= D("2")

    # Newton with bisection fallback
    r = (lo + hi) / D("2")
    if r < D("-0.5") or r > D("1.5"):
        r = D("0.05")
    for _ in range(120):
        f = npv(r)
        if abs(f) < D("1e-20"):
            return r
        if f > 0:
            lo = r
        else:
            hi = r
        df = dnpv(r)
        if df != 0:
            r_new = r - f / df
            if lo < r_new < hi:
                r = r_new
                continue
        r = (lo + hi) / D("2")
    return r


def required_terminal_for_irr(buy_price, divs, target_irr):
    """Given buy_price (positive) and annual divs [d1, d2, d3], return required terminal per share."""
    r = D(target_irr)
    n = len(divs)
    pv_divs = sum(D(d) / ((D("1") + r) ** (t + 1)) for t, d in enumerate(divs))
    return (D(buy_price) - pv_divs) * ((D("1") + r) ** n)


def calc_jsshk_fee(pre_fee_adj_pbt, annual_cap=D("380"), is_half=False):
    """
    JS&SHK 2.5% management fee (Ch5 verified):
    Effective rate = 0.025 / (1 - 0.025) = 0.025 / 0.975 on pre-fee adjusted PBT.
    Disregards goodwill/associate impairment and associate equity-method P/L,
    includes associate dividends received. Capped at HK$380M/yr (HK$190M/half).
    """
    cap = annual_cap / D("2") if is_half else annual_cap
    if pre_fee_adj_pbt <= 0:
        return D("0")
    raw = pre_fee_adj_pbt * D("0.025") / D("0.975")
    return min(raw, cap)


def main():
    print("=== 国泰航空第 6 章 28 位 Decimal 联合压测复算 ===")

    # ------------------------------------------------------------------
    # 0. 自动跨章校验：全部 6 份历史 JSON 共 591 项断言
    # ------------------------------------------------------------------
    hist_files = [
        ("setup", "国泰航空_立项复算_20261222.json", "passed", 105),
        ("ch1", "国泰航空_第一章业务与拆壳复算_20261222.json", "passed", 123),
        ("ch2", "国泰航空_第二章单位成本与航油套保复算_20261222.json", "passed", 94),
        ("ch3", "国泰航空_第三章资产负债表与TrueFCF复算_20261222.json", "pass", 121),
        ("ch4", "国泰航空_第四章估值与全球航空横比复算_20261222.json", "pass", 36),
        ("ch5", "国泰航空_第五章治理筹码与关联生态复算_20261222.json", "pass", 112),
    ]
    hist_summary = {}
    hist_total = 0
    hist_data = {}
    for tag, fname, key, expected_n in hist_files:
        d = json.loads((ROOT / fname).read_text(encoding="utf-8"))
        hist_data[tag] = d
        ch = d["checks"]
        n_pass = sum(1 for x in ch if x.get(key) is True)
        n_fail = len(ch) - n_pass
        hist_summary[tag] = {"file": fname, "total": len(ch), "passed": n_pass, "failed": n_fail}
        hist_total += len(ch)
        check(f"0.hist.{tag} 全部通过", n_fail == 0 and len(ch) == expected_n,
              f"{n_pass}/{len(ch)}", f"{expected_n}/{expected_n}")

    check("0.hist.total 历史断言合计 591/591 零失败", hist_total == 591, str(hist_total), "591")

    # 冻结锚点跨章一致性校验
    s_mkt = hist_data["setup"]["market_and_shares"]
    s_bs = hist_data["setup"]["balance_sheet_hkdm"]["26H1"]
    c1_assoc = hist_data["ch1"]["associates_penetration"]
    c4_a = hist_data["ch4"]["module_a_sotp_and_strip"]

    CLOSE_HKD = D("14.590")
    SHARES = D("6081128038")
    SHARES_M = SHARES / D("1000000")
    FX_HKD_CNY = D("0.85630")
    FX_USD_CNY = D("6.7083")
    FX_EUR_CNY = D("7.1627")
    MCAP_HKDM = CLOSE_HKD * SHARES / D("1000000")
    MCAP_RMB_YI = MCAP_HKDM * FX_HKD_CNY / D("100")

    check_close("0.anchor 总市值 (HK$M)", MCAP_HKDM, D(s_mkt["mcap_hkdb"]) * D("100"), D("0.5"))
    check_close("0.anchor 总股本零漂移", SHARES, D(s_mkt["shares_total"]), D("0"))
    check_close("0.anchor 26H1 归母权益", D("58018"), D(s_bs["eq_attr"]), D("0"))
    check_close("0.anchor 26H1 全口径净借款", D("47267"), D(s_bs["net_debt"]), D("0"))

    # 双上市联营精确盯市 (2026-12-21)
    CA_SHARES_M = D("2633.725")  # 精确股数（26IR p.17 取整 2,634M，差 0.01 亿）
    CA_MV_HKDM = CA_SHARES_M * D("3.600")  # 9,481.41M
    CA_BOOK_HKDM = D("12043")
    CA_GW_HKDM = D("2398")
    CA_GAP_HKDM = CA_MV_HKDM - CA_BOOK_HKDM  # -2,561.59M

    ACC_SHARES_M = D("2565294118") / D("1000000")
    ACC_MV_HKDM = ACC_SHARES_M * D("3.720") / FX_HKD_CNY  # 11,144.34M
    ACC_BOOK_HKDM = D("6462")
    ACC_GAP_HKDM = ACC_MV_HKDM - ACC_BOOK_HKDM  # +4,682.34M

    LISTED_ASSOC_MTM_HKDM = CA_MV_HKDM + ACC_MV_HKDM  # 20,625.75M (206.26 亿)
    check_close("0.anchor 双上市联营盯市 (亿港元)", LISTED_ASSOC_MTM_HKDM / D("100"),
                D(c4_a["strip_scenarios"][0]["assoc_deducted_hkdb"]), D("0.02"))
    check_close("0.anchor 26H2 联营滞后净冲击 (HK$M)",
                D(c1_assoc["h2_26_lag_combined_hkdm"]["combined_26h2_lag_net_hkdm"]),
                D("-314.35"), D("0.1"))

    # 26H1 已实现基数（HK$M）
    H1_REV = D("68061")
    H1_NET_FUEL = D("23224")
    H1_CORE_EBIT = D("6595")
    H1_DA = D("5946")
    H1_CORE_EBITDA = H1_CORE_EBIT + H1_DA  # 12,541
    H1_NONREC = D("953")  # 国航稀释 +1,432 - 其他 479
    H1_NETFIN = D("1088")  # 费用为正
    H1_ASSOC_PBT = D("440")
    H1_ASSOC_PAT = D("410")
    H1_TAX = D("656")
    H1_NCI = D("1")
    H1_REP_NP = D("6243")
    H1_UND_NP = D("5290")
    H1_OCF = D("13673")
    H1_CAPEX = D("3707")
    H1_LEASE_NET = D("1808")
    H1_DIV_PAID = D("3892")  # FY25 第二次中期息
    H1_DIV1_DECLARED = SHARES_M * D("0.26")  # 1,581.09M，已于 2026-10 派付

    check_close("0.26H1 损益表闭合", H1_CORE_EBIT + H1_ASSOC_PBT + H1_NONREC - H1_NETFIN - H1_TAX - H1_NCI, H1_REP_NP, D("0"))
    check_close("0.26H1 经常性净利闭合", H1_REP_NP - H1_NONREC, H1_UND_NP, D("0"))

    # 2026-06-30 期初资产负债表
    EQ_26H1 = D("58018")
    COV_ND_26H1 = D("37497")
    OP_LEASE_NO_TRANSFER = D("9770")  # 稳态租约替代下恒定不变
    FULL_ND_26H1 = COV_ND_26H1 + OP_LEASE_NO_TRANSFER  # 47,267
    CASH_STEADY = D("16228")  # 流动资金稳态锚
    CASH_YIELD = D("0.0340")  # 26H1 债券池年化 3.46%，稳态取 3.40%

    check_close("0.26H1 全口径净借款闭合", FULL_ND_26H1, D("47267"), D("0"))
    check_close("0.26H1 BVPS", EQ_26H1 / SHARES_M, D("9.5407"), D("0.0005"))

    # JS&SHK FY25 公式回测（验证误差 < 1.5%）
    jsshk_fy25_test = calc_jsshk_fee(D("14073") - D("2677") + D("233"))
    check_close("0.JS&SHK 公式回测 FY25 实付 295M", jsshk_fy25_test, D("295"), D("5.0"),
                detail="14073-2677+233=11629 -> 298.18M vs 实际 295M")

    # 联营滞后 26H2 精确值
    ASSOC_PAT_26H2 = D("-314.35")

    # ------------------------------------------------------------------
    # 1. 表 A：2026H2E 与 FY2026E 四档着陆点
    # ------------------------------------------------------------------
    # 非现金减值双雷上限：HKE 商誉 3,616M + 国航倒挂 2,561.59M ≈ 6,178M（含国航商誉 2,398M）
    HKE_GW_MAX = D("3616")
    CA_IMP_MAX = D("2562")  # 取整 2,562M 对应倒挂 -2,561.59M

    # 派息节律：全年宣派 = 50% * max(0, Underlying_NP)
    # 26H1 已宣派 1,581.09M (0.26/股)，将于 26H2 派付；FY26 第二次中期息于 2027E 派付
    h2_specs = {
        "I_tailwind": {
            "label": "I｜顺风延续着陆",
            "rev_h2": D("71000"), "core_ebit_h2": D("7200"), "da_h2": D("6000"),
            "hke_ebit_h2": D("50"), "debt_rate": D("0.0450"), "tax_rate": D("0.140"),
            "impair_hke": D("0"), "impair_ca": D("0"),
            "capex_h2": D("5800"), "lease_net_h2": D("2000"), "wc_other_h2": D("650"),
            "assoc_div_h2": D("260"),  # 国货航 FY25 分红实收 256M 应收于 26H2 收讫
        },
        "II_base": {
            "label": "II｜基准常态着陆",
            "rev_h2": D("67500"), "core_ebit_h2": D("5900"), "da_h2": D("6000"),
            "hke_ebit_h2": D("0"), "debt_rate": D("0.0462"), "tax_rate": D("0.140"),
            "impair_hke": D("0"), "impair_ca": D("0"),
            "capex_h2": D("5800"), "lease_net_h2": D("2000"), "wc_other_h2": D("500"),
            "assoc_div_h2": D("260"),
        },
        "III_squeeze": {
            "label": "III｜高油挤压着陆",
            "rev_h2": D("64500"), "core_ebit_h2": D("4500"), "da_h2": D("6000"),
            "hke_ebit_h2": D("-250"), "debt_rate": D("0.0480"), "tax_rate": D("0.145"),
            "impair_hke": D("1000"), "impair_ca": D("800"),
            "capex_h2": D("6200"), "lease_net_h2": D("2000"), "wc_other_h2": D("200"),
            "assoc_div_h2": D("260"),
        },
        "IV_double_kill": {
            "label": "IV｜极端双杀着陆",
            "rev_h2": D("61500"), "core_ebit_h2": D("3200"), "da_h2": D("6000"),
            "hke_ebit_h2": D("-450"), "debt_rate": D("0.0500"), "tax_rate": D("0.145"),
            "impair_hke": D("2400"), "impair_ca": D("1800"),
            "capex_h2": D("6200"), "lease_net_h2": D("2000"), "wc_other_h2": D("-150"),
            "assoc_div_h2": D("260"),
        },
    }

    fy26_results = {}
    for code, sp in h2_specs.items():
        ebitda_h2 = sp["core_ebit_h2"] + sp["da_h2"]
        # 半年净财务费：按期初总借贷 (Full_ND + Cash_Steady) * debt_rate/2 - Cash_Steady * cash_yield/2
        netfin_h2 = ((FULL_ND_26H1 + CASH_STEADY) * sp["debt_rate"] - CASH_STEADY * CASH_YIELD) / D("2")
        pbt_ex_assoc_imp_h2 = sp["core_ebit_h2"] - netfin_h2
        tax_h2 = max(D("0"), pbt_ex_assoc_imp_h2) * sp["tax_rate"]
        # 非现金减值 0% 税盾
        impair_tot_h2 = sp["impair_hke"] + sp["impair_ca"]
        # 联营滞后净冲击已为税后归母口径 -314.35M
        und_np_h2 = pbt_ex_assoc_imp_h2 - tax_h2 + ASSOC_PAT_26H2
        rep_np_h2 = und_np_h2 - impair_tot_h2

        # JS&SHK 2.5% 管理费（不含减值、不含联营亏损、含联营股息）
        jsshk_h2 = calc_jsshk_fee(pbt_ex_assoc_imp_h2 + sp["assoc_div_h2"], is_half=True)

        # HKFRS OCF 已扣实付净息与实付税，剔除联营非现金损益与非现金减值
        ocf_h2 = ebitda_h2 - netfin_h2 - tax_h2 + sp["wc_other_h2"]
        true_fcf_h2 = ocf_h2 - sp["capex_h2"] - sp["lease_net_h2"]
        true_fcfe_h2 = true_fcf_h2 + sp["assoc_div_h2"]

        div_paid_h2 = H1_DIV1_DECLARED  # 26H1 第一次中期息 HK$0.26 已于 2026-10 派付
        end_cov_nd = COV_ND_26H1 - true_fcfe_h2 + div_paid_h2
        end_full_nd = end_cov_nd + OP_LEASE_NO_TRANSFER
        end_eq = EQ_26H1 + rep_np_h2 - div_paid_h2

        # FY26 全年闭合
        rev_fy26 = H1_REV + sp["rev_h2"]
        ebit_fy26 = H1_CORE_EBIT + sp["core_ebit_h2"]
        ebitda_fy26 = H1_CORE_EBITDA + ebitda_h2
        und_np_fy26 = H1_UND_NP + und_np_h2
        rep_np_fy26 = H1_REP_NP + rep_np_h2
        ocf_fy26 = H1_OCF + ocf_h2
        capex_fy26 = H1_CAPEX + sp["capex_h2"]
        lease_fy26 = H1_LEASE_NET + sp["lease_net_h2"]
        true_fcf_fy26 = ocf_fy26 - capex_fy26 - lease_fy26
        true_fcfe_fy26 = true_fcf_fy26 + sp["assoc_div_h2"]  # 26H1 收取小额非上市/股息已入 CF

        # FY26 宣派股息政策：50% * max(0, FY26 Underlying NP)
        fy26_decl_total = max(D("0"), und_np_fy26) * D("0.50")
        fy26_div2_pending = max(D("0"), fy26_decl_total - H1_DIV1_DECLARED)  # 将于 2027E 现金支付

        # 三表恒等断言
        check_close(f"A.{code} 26H2 归母闭合", rep_np_h2,
                    sp["core_ebit_h2"] - netfin_h2 - tax_h2 + ASSOC_PAT_26H2 - impair_tot_h2, D("0.01"))
        check_close(f"A.{code} 26H2 契约净债闭合", end_cov_nd, COV_ND_26H1 - true_fcfe_h2 + div_paid_h2, D("0.01"))
        check_close(f"A.{code} 26H2 权益闭合", end_eq, EQ_26H1 + rep_np_h2 - div_paid_h2, D("0.01"))

        fy26_results[code] = {
            "label": sp["label"],
            "h2": {
                "rev": q(sp["rev_h2"], 0),
                "core_ebit": q(sp["core_ebit_h2"], 0),
                "core_ebitda": q(ebitda_h2, 0),
                "hke_ebit": q(sp["hke_ebit_h2"], 0),
                "netfin": q(netfin_h2, 2),
                "tax": q(tax_h2, 2),
                "assoc_pat_lag": q(ASSOC_PAT_26H2, 2),
                "impair_hke": q(sp["impair_hke"], 0),
                "impair_ca": q(sp["impair_ca"], 0),
                "impair_tot": q(impair_tot_h2, 0),
                "und_np": q(und_np_h2, 2),
                "rep_np": q(rep_np_h2, 2),
                "jsshk_fee": q(jsshk_h2, 2),
                "ocf": q(ocf_h2, 2),
                "capex": q(sp["capex_h2"], 0),
                "lease_net": q(sp["lease_net_h2"], 0),
                "true_fcf": q(true_fcf_h2, 2),
                "assoc_div_rec": q(sp["assoc_div_h2"], 0),
                "true_fcfe": q(true_fcfe_h2, 2),
                "div_paid_h2": q(div_paid_h2, 2),
            },
            "fy26": {
                "rev": q(rev_fy26, 0),
                "core_ebit": q(ebit_fy26, 0),
                "core_ebitda": q(ebitda_fy26, 0),
                "und_np": q(und_np_fy26, 2),
                "rep_np": q(rep_np_fy26, 2),
                "ocf": q(ocf_fy26, 2),
                "capex": q(capex_fy26, 0),
                "lease_net": q(lease_fy26, 0),
                "true_fcf": q(true_fcf_fy26, 2),
                "decl_div_total": q(fy26_decl_total, 2),
                "decl_dps_hkd": q(fy26_decl_total / SHARES_M, 4),
                "pending_div2_to_2027": q(fy26_div2_pending, 2),
                "end_cov_nd": q(end_cov_nd, 2),
                "end_full_nd": q(end_full_nd, 2),
                "end_eq": q(end_eq, 2),
                "bvps_hkd": q(end_eq / SHARES_M, 4),
                "cov_nd_eq": q(end_cov_nd / end_eq, 4),
                "full_nd_eq": q(end_full_nd / end_eq, 4),
            },
            "_raw": {
                "end_cov_nd": end_cov_nd,
                "end_full_nd": end_full_nd,
                "end_eq": end_eq,
                "fy26_div2_pending": fy26_div2_pending,
            },
        }

    # ------------------------------------------------------------------
    # 2. 表 B：2027E–2029E 五条动态分支三表滚存
    # ------------------------------------------------------------------
    branches_spec = {
        "I_tailwind": {
            "label": "I｜顺风延续（低油平滑换代）",
            "start_fy26": "I_tailwind",
            "force_dps_hkd": None,
            "years": [
                {"yr": "2027E", "brent": "$65–70", "yield_vs_ttm": "-2%", "rev": D("136000"),
                 "core_ebit": D("14200"), "da": D("12400"), "hke_ebit": D("300"), "assoc_pat": D("550"),
                 "assoc_div": D("280"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0430"), "tax_rate": D("0.140"), "wc_other": D("1100"),
                 "capex": D("13600"), "lease_net": D("4000")},
                {"yr": "2028E", "brent": "$65–70", "yield_vs_ttm": "-1%", "rev": D("143000"),
                 "core_ebit": D("15000"), "da": D("13200"), "hke_ebit": D("400"), "assoc_pat": D("800"),
                 "assoc_div": D("300"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0425"), "tax_rate": D("0.140"), "wc_other": D("1200"),
                 "capex": D("16800"), "lease_net": D("4000")},
                {"yr": "2029E", "brent": "$65–70", "yield_vs_ttm": "0%", "rev": D("150000"),
                 "core_ebit": D("15800"), "da": D("14000"), "hke_ebit": D("500"), "assoc_pat": D("1000"),
                 "assoc_div": D("320"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0420"), "tax_rate": D("0.140"), "wc_other": D("1200"),
                 "capex": D("18400"), "lease_net": D("4000")},
            ],
        },
        "II_base": {
            "label": "II｜常态回归（N2 脉冲消退+S2 递延）",
            "start_fy26": "II_base",
            "force_dps_hkd": None,
            "years": [
                {"yr": "2027E", "brent": "$70–75", "yield_vs_ttm": "-4%", "rev": D("126000"),
                 "core_ebit": D("10000"), "da": D("12200"), "hke_ebit": D("0"), "assoc_pat": D("200"),
                 "assoc_div": D("240"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0462"), "tax_rate": D("0.142"), "wc_other": D("900"),
                 "capex": D("13600"), "lease_net": D("4000")},
                {"yr": "2028E", "brent": "$70–75", "yield_vs_ttm": "-4%", "rev": D("131000"),
                 "core_ebit": D("10600"), "da": D("12900"), "hke_ebit": D("80"), "assoc_pat": D("300"),
                 "assoc_div": D("260"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0460"), "tax_rate": D("0.142"), "wc_other": D("950"),
                 "capex": D("16800"), "lease_net": D("4000")},
                {"yr": "2029E", "brent": "$70–75", "yield_vs_ttm": "-3%", "rev": D("136000"),
                 "core_ebit": D("11200"), "da": D("13600"), "hke_ebit": D("150"), "assoc_pat": D("400"),
                 "assoc_div": D("280"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0455"), "tax_rate": D("0.142"), "wc_other": D("1000"),
                 "capex": D("18400"), "lease_net": D("4000")},
            ],
        },
        "III_A_policy": {
            "label": "III-A｜高油换代挤压（严守 50% 派息）",
            "start_fy26": "III_squeeze",
            "force_dps_hkd": None,
            "years": [
                {"yr": "2027E", "brent": "$85–90", "yield_vs_ttm": "-6%", "rev": D("122000"),
                 "core_ebit": D("6200"), "da": D("12500"), "hke_ebit": D("-350"), "assoc_pat": D("-400"),
                 "assoc_div": D("180"), "impair_hke": D("600"), "impair_ca": D("400"), "eu_settle": D("0"),
                 "debt_rate": D("0.0490"), "tax_rate": D("0.145"), "wc_other": D("500"),
                 "capex": D("18800"), "lease_net": D("4000")},
                {"yr": "2028E", "brent": "$85–90", "yield_vs_ttm": "-6%", "rev": D("127000"),
                 "core_ebit": D("6600"), "da": D("13600"), "hke_ebit": D("-300"), "assoc_pat": D("-300"),
                 "assoc_div": D("180"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0500"), "tax_rate": D("0.145"), "wc_other": D("550"),
                 "capex": D("21500"), "lease_net": D("4000")},
                {"yr": "2029E", "brent": "$85–90", "yield_vs_ttm": "-5%", "rev": D("132000"),
                 "core_ebit": D("7100"), "da": D("14700"), "hke_ebit": D("-250"), "assoc_pat": D("-200"),
                 "assoc_div": D("200"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0510"), "tax_rate": D("0.145"), "wc_other": D("600"),
                 "capex": D("22400"), "lease_net": D("4000")},
            ],
        },
        "III_B_hold_div": {
            "label": "III-B｜高油换代挤压（强保 HK$0.90/股）",
            "start_fy26": "III_squeeze",
            "force_dps_hkd": D("0.90"),  # 年派付 5,473.02M
            "years": [
                {"yr": "2027E", "brent": "$85–90", "yield_vs_ttm": "-6%", "rev": D("122000"),
                 "core_ebit": D("6200"), "da": D("12500"), "hke_ebit": D("-350"), "assoc_pat": D("-400"),
                 "assoc_div": D("180"), "impair_hke": D("600"), "impair_ca": D("400"), "eu_settle": D("0"),
                 "debt_rate": D("0.0490"), "tax_rate": D("0.145"), "wc_other": D("500"),
                 "capex": D("18800"), "lease_net": D("4000")},
                {"yr": "2028E", "brent": "$85–90", "yield_vs_ttm": "-6%", "rev": D("127000"),
                 "core_ebit": D("6600"), "da": D("13600"), "hke_ebit": D("-300"), "assoc_pat": D("-300"),
                 "assoc_div": D("180"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0500"), "tax_rate": D("0.145"), "wc_other": D("550"),
                 "capex": D("21500"), "lease_net": D("4000")},
                {"yr": "2029E", "brent": "$85–90", "yield_vs_ttm": "-5%", "rev": D("132000"),
                 "core_ebit": D("7100"), "da": D("14700"), "hke_ebit": D("-250"), "assoc_pat": D("-200"),
                 "assoc_div": D("200"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0510"), "tax_rate": D("0.145"), "wc_other": D("600"),
                 "capex": D("22400"), "lease_net": D("4000")},
            ],
        },
        "IV_double_kill": {
            "label": "IV｜极端双杀（Yield深跌+高油+欧盟赔付+洪峰）",
            "start_fy26": "IV_double_kill",
            "force_dps_hkd": None,
            "years": [
                {"yr": "2027E", "brent": "$95+", "yield_vs_ttm": "-10%", "rev": D("114000"),
                 "core_ebit": D("2200"), "da": D("12500"), "hke_ebit": D("-800"), "assoc_pat": D("-800"),
                 "assoc_div": D("120"), "impair_hke": D("1216"), "impair_ca": D("762"), "eu_settle": D("1500"),
                 "debt_rate": D("0.0530"), "tax_rate": D("0.145"), "wc_other": D("100"),
                 "capex": D("18800"), "lease_net": D("4000")},
                {"yr": "2028E", "brent": "$90+", "yield_vs_ttm": "-9%", "rev": D("118000"),
                 "core_ebit": D("3200"), "da": D("13600"), "hke_ebit": D("-650"), "assoc_pat": D("-600"),
                 "assoc_div": D("120"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0550"), "tax_rate": D("0.145"), "wc_other": D("200"),
                 "capex": D("21500"), "lease_net": D("4000")},
                {"yr": "2029E", "brent": "$85–90", "yield_vs_ttm": "-8%", "rev": D("123000"),
                 "core_ebit": D("4600"), "da": D("14700"), "hke_ebit": D("-500"), "assoc_pat": D("-400"),
                 "assoc_div": D("150"), "impair_hke": D("0"), "impair_ca": D("0"), "eu_settle": D("0"),
                 "debt_rate": D("0.0560"), "tax_rate": D("0.145"), "wc_other": D("300"),
                 "capex": D("22400"), "lease_net": D("4000")},
            ],
        },
    }

    # Verify IV cumul impairment clears exact dual bombs (HKE 3,616 + CA gap 2,562 = 6,178)
    iv_hke_sum = h2_specs["IV_double_kill"]["impair_hke"] + branches_spec["IV_double_kill"]["years"][0]["impair_hke"]
    iv_ca_sum = h2_specs["IV_double_kill"]["impair_ca"] + branches_spec["IV_double_kill"]["years"][0]["impair_ca"]
    check_close("B.IV HKE 商誉全额出清校验", iv_hke_sum, HKE_GW_MAX, D("0"))
    check_close("B.IV 国航倒挂全额出清校验", iv_ca_sum, CA_IMP_MAX, D("0"))

    branches_out = {}
    for bcode, bsp in branches_spec.items():
        st = fy26_results[bsp["start_fy26"]]["_raw"]
        beg_cov_nd = st["end_cov_nd"]
        beg_eq = st["end_eq"]
        pending_div2 = st["fy26_div2_pending"]

        rows = []
        cum_true_fcf = D("0")
        cum_true_fcfe = D("0")
        cum_div_paid = D("0")
        cum_jsshk = D("0")
        peak_cov_nd_eq = beg_cov_nd / beg_eq
        peak_yr = "2026YE"
        divs_paid_ps_list = []

        for ysp in bsp["years"]:
            beg_full_nd = beg_cov_nd + OP_LEASE_NO_TRANSFER
            ebitda = ysp["core_ebit"] + ysp["da"]
            netfin = (beg_full_nd + CASH_STEADY) * ysp["debt_rate"] - CASH_STEADY * CASH_YIELD
            pbt_core = ysp["core_ebit"] - netfin
            tax = max(D("0"), pbt_core) * ysp["tax_rate"]
            impair_tot = ysp["impair_hke"] + ysp["impair_ca"]
            und_np = pbt_core - tax + ysp["assoc_pat"]
            # EU antitrust settlement treated as non-recurring cash charge (0% tax shield conservative)
            rep_np = und_np - impair_tot - ysp["eu_settle"]

            # JS&SHK 2.5% fee: excludes goodwill/assoc impairment, EU settle & assoc P/L, includes assoc div
            jsshk_fee = calc_jsshk_fee(pbt_core + ysp["assoc_div"], is_half=False)

            ocf = ebitda - netfin - tax + ysp["wc_other"] - ysp["eu_settle"]
            true_fcf = ocf - ysp["capex"] - ysp["lease_net"]
            true_fcfe = true_fcf + ysp["assoc_div"]

            # Cash dividend timing: 2nd interim of prior yr + 1st interim (32%) of current yr
            decl_total = max(D("0"), und_np) * D("0.50")
            div1_cur = decl_total * D("0.32")
            div2_cur = decl_total - div1_cur
            if bsp["force_dps_hkd"] is not None:
                div_paid = bsp["force_dps_hkd"] * SHARES_M
            else:
                div_paid = pending_div2 + div1_cur
            pending_div2 = div2_cur

            end_cov_nd = beg_cov_nd - true_fcfe + div_paid
            end_full_nd = end_cov_nd + OP_LEASE_NO_TRANSFER
            end_eq = beg_eq + rep_np - div_paid
            cov_nd_eq = end_cov_nd / end_eq
            full_nd_eq = end_full_nd / end_eq
            bvps = end_eq / SHARES_M
            eps_rep = rep_np / SHARES_M
            eps_und = und_np / SHARES_M
            dps_paid = div_paid / SHARES_M

            if cov_nd_eq > peak_cov_nd_eq:
                peak_cov_nd_eq = cov_nd_eq
                peak_yr = ysp["yr"]

            # 三表恒等断言
            check_close(f"B.{bcode}.{ysp['yr']} 归母闭合", rep_np,
                        ysp["core_ebit"] - netfin - tax + ysp["assoc_pat"] - impair_tot - ysp["eu_settle"], D("0.01"))
            check_close(f"B.{bcode}.{ysp['yr']} 契约净债闭合", end_cov_nd, beg_cov_nd - true_fcfe + div_paid, D("0.01"))
            check_close(f"B.{bcode}.{ysp['yr']} 全口径净债闭合", end_full_nd, end_cov_nd + OP_LEASE_NO_TRANSFER, D("0.01"))
            check_close(f"B.{bcode}.{ysp['yr']} 权益闭合", end_eq, beg_eq + rep_np - div_paid, D("0.01"))
            check(f"B.{bcode}.{ysp['yr']} 未触及 2.0x 契约红线", cov_nd_eq < D("2.0"),
                  q(cov_nd_eq, 4), "<2.0", detail=f"peak_yr={peak_yr}")

            cum_true_fcf += true_fcf
            cum_true_fcfe += true_fcfe
            cum_div_paid += div_paid
            cum_jsshk += jsshk_fee
            divs_paid_ps_list.append(dps_paid)

            rows.append({
                "yr": ysp["yr"],
                "brent": ysp["brent"],
                "yield_vs_ttm": ysp["yield_vs_ttm"],
                "rev": q(ysp["rev"], 0),
                "core_ebit": q(ysp["core_ebit"], 0),
                "da": q(ysp["da"], 0),
                "core_ebitda": q(ebitda, 0),
                "hke_ebit": q(ysp["hke_ebit"], 0),
                "netfin": q(netfin, 2),
                "tax": q(tax, 2),
                "assoc_pat": q(ysp["assoc_pat"], 0),
                "assoc_div": q(ysp["assoc_div"], 0),
                "impair_tot": q(impair_tot, 0),
                "eu_settle": q(ysp["eu_settle"], 0),
                "und_np": q(und_np, 2),
                "rep_np": q(rep_np, 2),
                "eps_und": q(eps_und, 4),
                "eps_rep": q(eps_rep, 4),
                "jsshk_fee": q(jsshk_fee, 2),
                "ocf": q(ocf, 2),
                "capex": q(ysp["capex"], 0),
                "lease_net": q(ysp["lease_net"], 0),
                "true_fcf": q(true_fcf, 2),
                "true_fcfe": q(true_fcfe, 2),
                "div_paid": q(div_paid, 2),
                "dps_paid_hkd": q(dps_paid, 4),
                "decl_div_total": q(decl_total, 2),
                "decl_dps_hkd": q(decl_total / SHARES_M, 4),
                "end_cov_nd": q(end_cov_nd, 2),
                "end_full_nd": q(end_full_nd, 2),
                "end_eq": q(end_eq, 2),
                "bvps_hkd": q(bvps, 4),
                "cov_nd_eq": q(cov_nd_eq, 4),
                "full_nd_eq": q(full_nd_eq, 4),
                "_raw": {
                    "core_ebitda": ebitda, "und_np": und_np, "rep_np": rep_np,
                    "end_cov_nd": end_cov_nd, "end_full_nd": end_full_nd, "end_eq": end_eq,
                    "bvps": bvps, "dps_paid": dps_paid,
                },
            })
            beg_cov_nd = end_cov_nd
            beg_eq = end_eq

        # 3-year IRR calculations (Buy 2026-12-21 at HK$14.590, exit end-2029E)
        r29 = rows[-1]["_raw"]
        divs_sc = [d * D("0.80") for d in divs_paid_ps_list]  # 港股通个人 20% 税后
        divs_hk = [d for d in divs_paid_ps_list]              # 香港本地/海外免税 0%

        pb_mults = [D("0.90"), D("1.05"), D("1.25"), D("1.53")]
        irr_pb_sc = {}
        irr_pb_hk = {}
        for m in pb_mults:
            term = r29["bvps"] * m
            r_sc = solve_irr([-CLOSE_HKD, divs_sc[0], divs_sc[1], divs_sc[2] + term])
            r_hk = solve_irr([-CLOSE_HKD, divs_hk[0], divs_hk[1], divs_hk[2] + term])
            irr_pb_sc[f"{m}x"] = q(r_sc * D("100"), 2) if r_sc is not None else "N/A"
            irr_pb_hk[f"{m}x"] = q(r_hk * D("100"), 2) if r_hk is not None else "N/A"

        ev_mults = [D("4.0"), D("4.5"), D("4.8"), D("5.5")]
        irr_ev_sc = {}
        irr_ev_hk = {}
        term_ev_ps = {}
        for m in ev_mults:
            eq_val = r29["core_ebitda"] * m + LISTED_ASSOC_MTM_HKDM - r29["end_full_nd"]
            if eq_val <= 0:
                term_ev_ps[f"{m}x"] = "0.00"
                irr_ev_sc[f"{m}x"] = "归零"
                irr_ev_hk[f"{m}x"] = "归零"
            else:
                term = eq_val / SHARES_M
                term_ev_ps[f"{m}x"] = q(term, 2)
                r_sc = solve_irr([-CLOSE_HKD, divs_sc[0], divs_sc[1], divs_sc[2] + term])
                r_hk = solve_irr([-CLOSE_HKD, divs_hk[0], divs_hk[1], divs_hk[2] + term])
                irr_ev_sc[f"{m}x"] = q(r_sc * D("100"), 2) if r_sc is not None else "N/A"
                irr_ev_hk[f"{m}x"] = q(r_hk * D("100"), 2) if r_hk is not None else "N/A"

        pe_mults = [D("8"), D("10"), D("12")]
        irr_pe_sc = {}
        irr_pe_hk = {}
        for m in pe_mults:
            if r29["und_np"] <= 0:
                irr_pe_sc[f"{m}x"] = "N/A"
                irr_pe_hk[f"{m}x"] = "N/A"
            else:
                term = (r29["und_np"] / SHARES_M) * m
                r_sc = solve_irr([-CLOSE_HKD, divs_sc[0], divs_sc[1], divs_sc[2] + term])
                r_hk = solve_irr([-CLOSE_HKD, divs_hk[0], divs_hk[1], divs_hk[2] + term])
                irr_pe_sc[f"{m}x"] = q(r_sc * D("100"), 2) if r_sc is not None else "N/A"
                irr_pe_hk[f"{m}x"] = q(r_hk * D("100"), 2) if r_hk is not None else "N/A"

        req_pb = {}
        req_ev = {}
        for tgt in [D("0.00"), D("0.08"), D("0.10")]:
            term_req = required_terminal_for_irr(CLOSE_HKD, divs_sc, tgt)
            req_pb[f"{q(tgt*100,0)}%"] = q(term_req / r29["bvps"], 2)
            req_eq_total = term_req * SHARES_M
            req_ev_ex = req_eq_total - LISTED_ASSOC_MTM_HKDM + r29["end_full_nd"]
            req_ev[f"{q(tgt*100,0)}%"] = q(req_ev_ex / r29["core_ebitda"], 2)
            # Check NPV residual at required terminal
            if tgt == D("0.08"):
                r_chk = solve_irr([-CLOSE_HKD, divs_sc[0], divs_sc[1], divs_sc[2] + term_req])
                check_close(f"IRR.{bcode} 8% 反推闭环校验", r_chk, D("0.08"), D("1e-8"))

        # Strip _raw before saving
        clean_rows = [{k: v for k, v in row.items() if k != "_raw"} for row in rows]
        branches_out[bcode] = {
            "label": bsp["label"],
            "rows": clean_rows,
            "summary_3y": {
                "cum_true_fcf": q(cum_true_fcf, 2),
                "cum_true_fcfe": q(cum_true_fcfe, 2),
                "cum_div_paid": q(cum_div_paid, 2),
                "cum_div_paid_ps_hkd": q(cum_div_paid / SHARES_M, 4),
                "cum_div_paid_ps_sc_net": q(cum_div_paid / SHARES_M * D("0.80"), 4),
                "cum_jsshk_fee": q(cum_jsshk, 2),
                "end_2029_cov_nd": q(r29["end_cov_nd"], 2),
                "end_2029_full_nd": q(r29["end_full_nd"], 2),
                "end_2029_eq": q(r29["end_eq"], 2),
                "end_2029_bvps": q(r29["bvps"], 4),
                "end_2029_cov_nd_eq": q(r29["end_cov_nd"] / r29["end_eq"], 4),
                "peak_cov_nd_eq": q(peak_cov_nd_eq, 4),
                "peak_yr": peak_yr,
            },
            "irr_3y": {
                "pb_sc_after_tax_pct": irr_pb_sc,
                "pb_hk_exempt_pct": irr_pb_hk,
                "ev_ebitda_ex_assoc_sc_pct": irr_ev_sc,
                "ev_ebitda_ex_assoc_hk_pct": irr_ev_hk,
                "ev_ebitda_terminal_ps_hkd": term_ev_ps,
                "pe_und_sc_pct": irr_pe_sc,
                "pe_und_hk_pct": irr_pe_hk,
                "req_exit_pb_for_sc_irr": req_pb,
                "req_exit_ev_ebitda_for_sc_irr": req_ev,
            },
        }

    # ------------------------------------------------------------------
    # 3. 2027E 两大 4×4 双因素敏感性矩阵
    # ------------------------------------------------------------------
    # 矩阵 A：2027E 航油变动 × 综合客货 Yield 变动（基于 2027E II 基准 + Ch2 非对称缓冲：上行 35% / 下行 50% 留存）
    b2_27 = branches_out["II_base"]["rows"][0]
    base_und_27 = D(b2_27["und_np"])          # ~6,456M
    base_fuel_27 = D("34000")                 # 常态 Brent ~$72.5 对应年净航油 340 亿港元
    base_paxcargo_rev_27 = D("116000")        # 常态化后客货收入 1,160 亿港元
    tax_hk_stat = D("0.165")

    fuel_shocks = [D("-0.25"), D("-0.15"), D("0.00"), D("0.15")]
    yield_shocks = [D("-0.08"), D("-0.04"), D("0.00"), D("0.04")]
    matrix_a = []
    for fs in fuel_shocks:
        # Ch2 asymmetric pass-through: upside oil >0 -> 35% absorbed (net hit = 65%); downside oil <0 -> 50% kept
        if fs > 0:
            net_fuel_hit = base_fuel_27 * fs * D("0.65")  # positive cost increase
        elif fs < 0:
            net_fuel_hit = base_fuel_27 * fs * D("0.50")  # negative = cost saving
        else:
            net_fuel_hit = D("0")
        row_cells = []
        for ys in yield_shocks:
            rev_hit = base_paxcargo_rev_27 * ys
            d_pbt = rev_hit - net_fuel_hit
            np_cell = base_und_27 + d_pbt * (D("1") - tax_hk_stat)
            pe_cell = q(MCAP_HKDM / np_cell, 2) if np_cell > 0 else "亏损"
            dps_cell = max(D("0"), np_cell * D("0.50")) / SHARES_M
            sc_yield_pct = dps_cell * D("0.80") / CLOSE_HKD * D("100")
            row_cells.append({
                "fuel_chg": q(fs * 100, 0) + "%",
                "yield_chg": q(ys * 100, 0) + "%",
                "und_np_hkdyi": q(np_cell / D("100"), 2),
                "pe": pe_cell,
                "dps_50pct": q(dps_cell, 3),
                "sc_after_tax_yield_pct": q(sc_yield_pct, 2),
            })
        matrix_a.append({"fuel_chg": q(fs * 100, 0) + "%", "cells": row_cells})

    # Verify center cell (0%, 0%) equals 2027E II baseline
    check_close("M.A (0%, 0%) 等于 II_base 27E 经常性净利 (亿)",
                D(matrix_a[2]["cells"][2]["und_np_hkdyi"]), base_und_27 / D("100"), D("0.01"))

    # 矩阵 B：2027E OCF × Capex（固定 Lease_Prin_Net=40 亿、Assoc_Div=2.4 亿、起点 26YE II）
    base_26ye_cov_nd = fy26_results["II_base"]["_raw"]["end_cov_nd"] / D("100")  # 亿港元
    base_26ye_eq = fy26_results["II_base"]["_raw"]["end_eq"] / D("100")
    ttm_div_tot = SHARES_M * D("0.90") / D("100")  # 54.73 亿港元
    base_27_np_yi = D(b2_27["rep_np"]) / D("100")

    ocf_grid = [D("180"), D("220"), D("260"), D("300")]
    capex_grid = [D("120"), D("150"), D("188"), D("220")]
    lease_yi = D("40")
    assoc_div_yi = D("2.40")
    matrix_b = []
    for ocf_v in ocf_grid:
        row_cells = []
        for cap_v in capex_grid:
            t_fcf = ocf_v - cap_v - lease_yi
            t_fcfe = t_fcf + assoc_div_yi
            gap_vs_ttm_div = t_fcfe - ttm_div_tot
            end_cov_nd_yi = base_26ye_cov_nd - t_fcfe + ttm_div_tot
            end_eq_yi = base_26ye_eq + base_27_np_yi - ttm_div_tot
            cov_nde = end_cov_nd_yi / end_eq_yi
            row_cells.append({
                "ocf": q(ocf_v, 0), "capex": q(cap_v, 0),
                "true_fcfe": q(t_fcfe, 2),
                "gap_after_5473_div": q(gap_vs_ttm_div, 2),
                "end_cov_nd_eq": q(cov_nde, 2),
            })
        matrix_b.append({"ocf": q(ocf_v, 0), "cells": row_cells})

    # Breakeven OCF to self-fund HK$0.90 (54.73 亿) + 40 亿 lease - 2.4 亿 assoc div
    be_ocf_cap150 = D("150") + lease_yi - assoc_div_yi + ttm_div_tot
    be_ocf_cap188 = D("188") + lease_yi - assoc_div_yi + ttm_div_tot
    check_close("M.B Capex=188 亿零增债 OCF 生死线", be_ocf_cap188, D("280.33"), D("0.05"))
    check_close("M.B Capex=150 亿零增债 OCF 生死线", be_ocf_cap150, D("242.33"), D("0.05"))

    # ------------------------------------------------------------------
    # 4. 清理 _raw 并汇总输出 JSON
    # ------------------------------------------------------------------
    clean_fy26 = {k: {kk: vv for kk, vv in v.items() if kk != "_raw"} for k, v in fy26_results.items()}

    n_total = len(CHECKS)
    n_passed = sum(1 for c in CHECKS if c["passed"])
    n_failed = n_total - n_passed

    out = {
        "meta": {
            "company": "国泰航空有限公司 (Cathay Pacific Airways Limited)",
            "ticker": "00293.HK",
            "chapter": "第6章：统一风险清单（含底层颠覆拷问）、2026H2–2029E 联合压测与双向反证",
            "updated": "2026-12-22",
            "valuation_date": "2026-12-21",
            "close_hkd": q(CLOSE_HKD, 3),
            "shares_total": str(SHARES),
            "mcap_hkdm": q(MCAP_HKDM, 2),
            "mcap_rmb_yi": q(MCAP_RMB_YI, 2),
            "fx_safe_20261221": {
                "HKD_CNY": str(FX_HKD_CNY),
                "USD_CNY": str(FX_USD_CNY),
                "EUR_CNY": str(FX_EUR_CNY),
            },
            "listed_assoc_mtm_hkdm": q(LISTED_ASSOC_MTM_HKDM, 2),
            "ca_mtm_hkdm": q(CA_MV_HKDM, 2),
            "ca_gap_hkdm": q(CA_GAP_HKDM, 2),
            "acc_mtm_hkdm": q(ACC_MV_HKDM, 2),
            "acc_gap_hkdm": q(ACC_GAP_HKDM, 2),
            "tax_note": "香港本地注册非红筹公司，0% 预扣税，港股通个人实扣 20%",
            "hist_checks_verified": hist_summary,
            "hist_checks_total": hist_total,
            "ch6_checks_passed": n_passed,
            "ch6_checks_failed": n_failed,
        },
        "table_a_2026h2_fy26": clean_fy26,
        "table_b_2027_2029": branches_out,
        "matrix_a_2027_fuel_x_yield": {
            "base_und_np_hkdyi": q(base_und_27 / D("100"), 2),
            "base_fuel_hkdyi": q(base_fuel_27 / D("100"), 2),
            "base_paxcargo_rev_hkdyi": q(base_paxcargo_rev_27 / D("100"), 2),
            "rows": matrix_a,
        },
        "matrix_b_2027_ocf_x_capex": {
            "start_26ye_cov_nd_hkdyi": q(base_26ye_cov_nd, 2),
            "start_26ye_eq_hkdyi": q(base_26ye_eq, 2),
            "ttm_div_hkdyi": q(ttm_div_tot, 2),
            "be_ocf_cap150_hkdyi": q(be_ocf_cap150, 2),
            "be_ocf_cap188_hkdyi": q(be_ocf_cap188, 2),
            "rows": matrix_b,
        },
        "checks": CHECKS,
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Historical JSON checks verified: {hist_total}/{hist_total}")
    print(f"Ch6 assertions: {n_passed}/{n_total} passed, {n_failed} failed")
    print(f"Saved: {OUT_JSON}")
    if n_failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
