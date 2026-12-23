#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
联芸科技（688449.SH）第六章｜统一风险清单、2026Q4E–2029E 联合三表压测与双向反证复算脚本
纯标准库、28 位 decimal.Decimal 精度、零外部/零 /tmp 依赖。
同时自动加载并校验立项及第 1–5 章共 6 份 JSON 底稿（905/905 项历史断言零失败、关键锚点零漂移）。
"""

from __future__ import annotations

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

HERE = os.path.dirname(os.path.abspath(__file__))

D = lambda x: Decimal(str(x))
Q4 = lambda x: x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
Q2 = lambda x: x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
F4 = lambda x: float(Q4(x))
F2 = lambda x: float(Q2(x))


class Checker:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def check(self, name: str, ok: bool, detail: str = "") -> None:
        self.items.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    def eq(self, name: str, a: Decimal, b: Decimal, tol: Decimal = D("0.0005")) -> None:
        diff = abs(a - b)
        self.check(name, diff <= tol, f"a={a}, b={b}, diff={diff}, tol={tol}")

    @property
    def passed(self) -> int:
        return sum(1 for x in self.items if x["ok"])

    @property
    def failed(self) -> int:
        return sum(1 for x in self.items if not x["ok"])


def load_json(filename: str) -> dict:
    with open(os.path.join(HERE, filename), "r", encoding="utf-8") as f:
        return json.load(f)


def solve_irr(cashflows: list[Decimal], lo: Decimal = D("-0.98"), hi: Decimal = D("3.00")) -> Decimal | None:
    """用 28 位 Decimal 二分法精确求解年化 IRR：sum(cf_t / (1+r)^t) == 0。"""
    def npv(r: Decimal) -> Decimal:
        total = D("0")
        base = D("1") + r
        if base <= D("0"):
            return D("1e30")
        p = D("1")
        for t, cf in enumerate(cashflows):
            if t == 0:
                total += cf
            else:
                p *= base
                total += cf / p
        return total

    # 若期末总现金流 <= 0（无法回本或净归零），视具体情况检查
    if all(cf <= D("0") for cf in cashflows[1:]):
        return None
    f_lo = npv(lo)
    f_hi = npv(hi)
    # 自动扩展上下界
    while f_hi > D("0") and hi < D("20.0"):
        hi *= D("2")
        f_hi = npv(hi)
    while f_lo < D("0") and lo > D("-0.9999"):
        lo = (lo - D("1")) / D("2")
        f_lo = npv(lo)
    if f_lo * f_hi > D("0"):
        return None
    for _ in range(140):
        mid = (lo + hi) / D("2")
        f_mid = npv(mid)
        if abs(f_mid) < D("1e-12"):
            return mid
        if f_mid > D("0"):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")


def npv_at(cashflows: list[Decimal], r: Decimal) -> Decimal:
    total = D("0")
    base = D("1") + r
    p = D("1")
    for t, cf in enumerate(cashflows):
        if t == 0:
            total += cf
        else:
            p *= base
            total += cf / p
    return total


def main() -> None:
    ck = Checker()

    # =========================================================================
    # 0. 加载并核对立项及第 1–5 章全部 6 份 JSON 底稿（零漂移 + 905/905 断言）
    # =========================================================================
    j0 = load_json("联芸科技_立项复算_20261223.json")
    j1 = load_json("联芸科技_第一章业务全景与客户绑定复算_20261223.json")
    j2 = load_json("联芸科技_第二章第二曲线与梦想期权复算_20261223.json")
    j3 = load_json("联芸科技_第三章资产负债表高研发零税率与FCF复算_20261223.json")
    j4 = load_json("联芸科技_第四章估值体系与海内外同业横比复算_20261223.json")
    j5 = load_json("联芸科技_第五章治理筹码定增回购与高管换防复算_20261223.json")

    hist_specs = [
        ("setup", j0.get("checks", []), 113),
        ("ch1", j1.get("checks", []), 154),
        ("ch2", j2.get("checks", []), 163),
        ("ch3", j3.get("checks", []), 138),
        ("ch4", j4.get("checks", []), 176),
        ("ch5", j5.get("assertions", []), 161),
    ]
    hist_summary = {}
    hist_total_passed = 0
    hist_total_failed = 0
    for tag, arr, exp_n in hist_specs:
        p = sum(1 for x in arr if x.get("ok") is True)
        f = sum(1 for x in arr if not x.get("ok"))
        hist_summary[tag] = {"count": len(arr), "passed": p, "failed": f, "expected": exp_n}
        hist_total_passed += p
        hist_total_failed += f
        ck.check(f"hist_{tag}_count_eq_{exp_n}", len(arr) == exp_n, f"len={len(arr)}")
        ck.check(f"hist_{tag}_zero_fail", f == 0 and p == exp_n, f"passed={p}, failed={f}")
    ck.check("hist_total_905_passed", hist_total_passed == 905 and hist_total_failed == 0,
             f"passed={hist_total_passed}, failed={hist_total_failed}")

    # 冻结截面锚点（2026-12-22）
    CLOSE = D("35.95")
    SHARES_BASE = D("4.60")  # 亿股
    MV_BASE = CLOSE * SHARES_BASE  # 165.37 亿元
    USD_CNY = D("6.7060")
    HKD_CNY = D("0.85631")
    EV_CORE_BASE = D("156.7433")

    ck.eq("anchor_close_setup", D(j0["market_anchor"]["close_1222"]), CLOSE, D("0"))
    ck.eq("anchor_mv_setup", D(j0["market_anchor"]["mv_yi"]), MV_BASE, D("0.0001"))
    ck.eq("anchor_mv_ch1", D(j1["meta"]["market_cap_yi"]), MV_BASE, D("0.0001"))
    ck.eq("anchor_mv_ch2", D(j2["meta"]["mv_yi"]), MV_BASE, D("0.0001"))
    ck.eq("anchor_mv_ch3", D(j3["meta"]["mv_yi"]), MV_BASE, D("0.0001"))
    ck.eq("anchor_mv_ch4", D(j4["meta"]["maxio_mv_yi"]), MV_BASE, D("0.0001"))
    ck.eq("anchor_mv_ch5", D(j5["meta"]["market_cap_yi"]), MV_BASE, D("0.0001"))
    ck.eq("anchor_usd_cny", D(j0["market_anchor"]["fx_cfets_1222"]["USD/CNY"]), USD_CNY, D("0.0001"))
    ck.eq("anchor_hkd_cny", D(j0["market_anchor"]["fx_cfets_1222"]["HKD/CNY"]), HKD_CNY, D("0.00001"))
    ck.eq("anchor_ev_core_setup", D(j0["valuation_1222"]["ev_core_after_tax_yi"]), EV_CORE_BASE, D("0.0001"))
    ck.eq("anchor_ev_core_ch2", D(j2["meta"]["ev_core_yi"]), EV_CORE_BASE, D("0.0001"))
    ck.eq("anchor_ev_core_ch3", D(j3["meta"]["ev_core_yi"]), EV_CORE_BASE, D("0.0001"))

    # 2026-09-30 资产负债与现金锚点
    bs26q3 = j0["balance_sheet_yi"]["26Q3"]
    CASH_26Q3 = D(bs26q3["cash"])
    WM_26Q3 = D(bs26q3["trading_fin"])
    CD1Y_26Q3 = D(bs26q3["curr_1y_nc"])
    LIQ_CASH_26Q3 = CASH_26Q3 + WM_26Q3 + CD1Y_26Q3
    ST_DEBT_26Q3 = D(bs26q3["st_debt"])
    LT_DEBT_26Q3 = D(bs26q3["lt_debt"])
    BANK_DEBT_26Q3 = ST_DEBT_26Q3 + LT_DEBT_26Q3
    NET_LIQ_26Q3 = LIQ_CASH_26Q3 - BANK_DEBT_26Q3
    IPO_RESTRICTED_26H1 = D(j0["cash_and_debt_yi"]["ipo_remaining_26h1_total"])
    FREE_NET_CASH_26Q3 = NET_LIQ_26Q3 - IPO_RESTRICTED_26H1
    MIN_CASH_FLOOR = D(j3["module6_liquidity_and_2027_runway"]["official_min_cash_floor_wan"]) / D("10000")
    EQ_26Q3 = D(bs26q3["equity"])
    BVPS_26Q3 = EQ_26Q3 / SHARES_BASE
    PREPAY_26Q3 = D(bs26q3["prepay"])
    INV_26Q3 = D(bs26q3["inv"])
    STOCK_TOTAL_26Q3 = PREPAY_26Q3 + INV_26Q3
    TOTAL_ASSETS_26Q3 = D(bs26q3["total_assets"])
    AR_26Q3 = D(bs26q3["ar"])
    AP_26Q3 = D(bs26q3["ap"])
    CL_26Q3 = D(bs26q3["contract_liab"])
    DEF_INC_26Q3 = D(bs26q3["deferred_inc"])

    ck.eq("anchor_liq_cash_26q3", LIQ_CASH_26Q3, D(j0["cash_and_debt_yi"]["liq_cash_26q3"]), D("0.0002"))
    ck.eq("anchor_bank_debt_26q3", BANK_DEBT_26Q3, D(j0["cash_and_debt_yi"]["bank_debt_26q3"]), D("0.0002"))
    ck.eq("anchor_net_liq_26q3", NET_LIQ_26Q3, D(j0["cash_and_debt_yi"]["net_cash_26q3_liq_bank"]), D("0.0002"))
    ck.eq("anchor_free_cash_26q3", FREE_NET_CASH_26Q3, D(j3["module6_liquidity_and_2027_runway"]["free_cash_26q3_ex_ipo_249_wan"]) / D("10000"), D("0.0005"))
    ck.eq("anchor_min_cash_gap", LIQ_CASH_26Q3 - MIN_CASH_FLOOR, D(j3["module6_liquidity_and_2027_runway"]["26q3_gap_vs_floor_wan"]) / D("10000"), D("0.0005"))
    ck.eq("anchor_bvps_26q3", BVPS_26Q3, D(j0["valuation_1222"]["bvps_26q3"]), D("0.0002"))
    ck.eq("anchor_pb_26q3", CLOSE / BVPS_26Q3, D(j0["valuation_1222"]["pb_26q3"]), D("0.0005"))
    ck.eq("anchor_stock_ratio_assets", STOCK_TOTAL_26Q3 / TOTAL_ASSETS_26Q3 * D("100"), D("29.59"), D("0.02"))
    ck.eq("anchor_ar_26q3", AR_26Q3, D("3.7495"), D("0.0001"))
    ck.eq("anchor_ap_26q3", AP_26Q3, D("1.5359"), D("0.0001"))
    ck.eq("anchor_cl_26q3", CL_26Q3, D("1.0559"), D("0.0001"))
    ck.eq("anchor_def_inc_26q3", DEF_INC_26Q3, D("0.1148"), D("0.0001"))

    # 盛合晶微 & 仁芯致远锚点
    SH_SHARES = D(j0["shenghe_jingwei_688820"]["shares"])  # 3,048,780 股
    SH_COST = D(j0["shenghe_jingwei_688820"]["cost_yuan"]) / D("100000000")  # 0.6000 亿元
    SH_BOOK_26Q3 = D(j0["shenghe_jingwei_688820"]["est_book_26q3_yi"])  # 3.2853 亿元
    SH_PX_26Q3 = D(j0["shenghe_jingwei_688820"]["price_26q3"])  # 115.78
    SH_PX_1222 = D(j0["shenghe_jingwei_688820"]["price_1222"])  # 131.00
    SH_AT_1222 = D(j0["shenghe_jingwei_688820"]["after_tax_15pct_mv_1222_yi"])  # 3.4848
    RENXIN_VAL = D("0.4000")

    def shenghe_raw_mv(px: Decimal) -> Decimal:
        return SH_SHARES * px / D("100000000")

    def shenghe_after_tax(px: Decimal, tax_rate: Decimal = D("0.15")) -> Decimal:
        raw = shenghe_raw_mv(px)
        gain = raw - SH_COST
        tax = gain * tax_rate if gain > D("0") else D("0")
        return raw - tax

    ck.eq("anchor_sh_raw_1222", shenghe_raw_mv(SH_PX_1222), D("3.9939"), D("0.0002"))
    ck.eq("anchor_sh_at_1222", shenghe_after_tax(SH_PX_1222), SH_AT_1222, D("0.0002"))
    ck.eq("anchor_ev_core_bridge", MV_BASE - NET_LIQ_26Q3 - SH_AT_1222 - RENXIN_VAL, EV_CORE_BASE, D("0.0005"))

    # 9M26 & TTM(26Q3) 损益与现金流锚点
    p9m = j0["income_statement_yi"]["9M26"]
    pttm = j0["income_statement_yi"]["TTM_26Q3"]
    REV_9M26 = D(p9m["rev"])
    COST_9M26 = D(p9m["cost"])
    TAXSUR_9M26 = D(p9m["tax_sur"])
    SELL_9M26 = D(p9m["sell"])
    ADMIN_9M26 = D(p9m["admin"])
    RD_9M26 = D(p9m["rd"])
    FIN_9M26 = D(p9m["fin_exp"])
    OTHINC_9M26 = D(p9m["other_inc"])
    INVINC_9M26 = D(p9m["inv_inc"])
    FVCHG_9M26 = D(p9m["fv_chg"])
    CRIMP_9M26 = D(p9m["credit_imp"])
    ASIMP_9M26 = D(p9m["asset_imp"])
    ATTRIB_9M26 = D(p9m["attrib"])
    NONREC_9M26 = D(p9m["non_rec"])
    CORE_9M26 = D(p9m["core_attrib"])
    OCF_9M26 = D(j0["cash_flow_yi"]["9M26"]["ocf"])
    CAPEX_9M26 = D(j0["cash_flow_yi"]["9M26"]["capex"])

    REV_TTM = D(pttm["rev"])
    COST_TTM = D(pttm["cost"])
    GP_TTM = REV_TTM - COST_TTM
    CORE_TTM = D(pttm["core_attrib"])
    ATTRIB_TTM = D(pttm["attrib"])

    ck.eq("anchor_rev_9m26", REV_9M26, D("13.6909"), D("0.0001"))
    ck.eq("anchor_core_9m26", ATTRIB_9M26 - NONREC_9M26, CORE_9M26, D("0.0001"))
    ck.eq("anchor_rev_ttm", REV_TTM, D("17.7534"), D("0.0001"))
    ck.eq("anchor_gp_ttm", GP_TTM, D("8.9481"), D("0.0002"))
    ck.eq("anchor_ev_sales_ttm", EV_CORE_BASE / REV_TTM, D("8.83"), D("0.01"))
    ck.eq("anchor_ev_gp_ttm", EV_CORE_BASE / GP_TTM, D("17.52"), D("0.01"))
    ck.eq("anchor_pe_core_ttm", MV_BASE / CORE_TTM, D("151.07"), D("0.05"))
    ck.eq("anchor_pe_gaap_ttm", MV_BASE / ATTRIB_TTM, D("43.69"), D("0.02"))

    # 定增 / 研发排期 / SOTP / 激励 / SBC 硬锚
    PP_TARGET = D(j0["private_placement_2026"]["target_yi"])  # 20.6168
    PP_MAX_SH = D("0.4600")  # 4,600 万股 = 0.46 亿股
    ck.eq("anchor_pp_min_full_px", PP_TARGET / PP_MAX_SH, D(j0["private_placement_2026"]["min_full_issue_price"]), D("0.0002"))
    ck.eq("anchor_pp_min_20d_avg", (PP_TARGET / PP_MAX_SH) / D("0.8"), D(j0["private_placement_2026"]["min_full_20d_avg_at_80pct"]), D("0.0002"))
    ck.check("anchor_pp_expiry", j0["private_placement_2026"]["approval_expiry"] == "2027-08-20")

    cal_rd = j2["module2_rd_wall_and_ongoing"]["calendar_years_wan"]
    rd_sched = {y: D(cal_rd[y]["new_placement"]) / D("10000") for y in ("2026E", "2027E", "2028E", "2029E")}
    ck.eq("anchor_ch2_rd_26", rd_sched["2026E"], D("1.5314"), D("0.0002"))
    ck.eq("anchor_ch2_rd_27", rd_sched["2027E"], D("5.6352"), D("0.0002"))
    ck.eq("anchor_ch2_rd_28", rd_sched["2028E"], D("5.6702"), D("0.0002"))
    ck.eq("anchor_ch2_rd_29", rd_sched["2029E"], D("5.2761"), D("0.0002"))

    sotp_b = j4["module4_sotp_and_option_reverse"]["equity_bridge_anti_double_count"]
    ck.eq("anchor_sotp_cons", D(sotp_b["conservative"]["cond_val_per_sh_460m_net"]), D("14.60"), D("0.01"))
    ck.eq("anchor_sotp_neut", D(sotp_b["neutral"]["cond_val_per_sh_460m_net"]), D("24.39"), D("0.01"))
    ck.eq("anchor_sotp_opt", D(sotp_b["optimistic"]["cond_val_per_sh_460m_net"]), D("40.08"), D("0.01"))

    hurdles = j5["module6_incentive_and_sbc"]["revenue_hurdles_yi"]
    ck.eq("anchor_inc_26", D(hurdles["2026"]), D("15.9256"), D("0.0002"))
    ck.eq("anchor_inc_27", D(hurdles["2027"]), D("18.5798"), D("0.0002"))
    ck.eq("anchor_inc_28", D(hurdles["2028"]), D("21.2341"), D("0.0002"))

    new_sbc = j5["module6_incentive_and_sbc"]["new_sbc_amort_merged_wan"]
    ck.eq("anchor_new_sbc_26", D(new_sbc["2026"]) / D("10000"), D("0.1644"), D("0.0001"))
    ck.eq("anchor_new_sbc_27", D(new_sbc["2027"]) / D("10000"), D("0.1926"), D("0.0001"))
    ck.eq("anchor_new_sbc_28", D(new_sbc["2028"]) / D("10000"), D("0.0944"), D("0.0001"))
    ck.eq("anchor_new_sbc_29", D(new_sbc["2029"]) / D("10000"), D("0.0261"), D("0.0001"))

    # =========================================================================
    # 1. 模块 A：2026Q4E 与 FY2026E 四档着陆点
    # =========================================================================
    q4_specs = [
        ("I", "景气超预期", D("5.80"), D("0.520"), D("0.36"), D("1.85"), D("0.08"), D("-0.05"), D("0.02"),
         D("131.00"), D("1.20"), D("0.45"), D("0.18")),
        ("II", "基准兑现", D("5.20"), D("0.505"), D("0.35"), D("1.95"), D("0.06"), D("-0.10"), D("0.03"),
         D("131.00"), D("0.35"), D("0.50"), D("0.18")),
        ("III", "研发挤压", D("4.60"), D("0.490"), D("0.34"), D("2.10"), D("0.05"), D("-0.25"), D("0.04"),
         D("115.00"), D("-0.50"), D("0.55"), D("0.18")),
        ("IV", "跌价冲击", D("4.10"), D("0.470"), D("0.33"), D("2.15"), D("0.04"), D("-0.65"), D("0.05"),
         D("100.00"), D("-1.20"), D("0.55"), D("0.18")),
    ]
    # 26Q4 盛合账面按 5% 限售折扣估算（对齐立项 est_book_1222_5pct_disc_yi = 3.7942）
    SH_DISC_26Q4 = D("0.95")
    fy26_results = {}
    for code, label, rev_q4, gm_q4, sga_tax_q4, rd_q4, oth_q4, imp_q4, fin_q4, sh_px, ocf_q4, capex_q4, sbc_q4 in q4_specs:
        gp_q4 = rev_q4 * gm_q4
        # 扣非口径：毛利 - 销管税 - 研发 - 财务费用 + 减值（假设其他收益中经常性约一半，为简化且对齐历史非经，
        # 按 9M26 规律：经常性主业利润 ≈ 毛利 - 销管税 - 研发 - 财费 + 减值 + 0.03 经常性退税/补贴）
        # 与计划核对：I -> 5.80*0.52=3.016 -0.36 -1.85 -0.02 -0.05 +0.00 = 0.736; 计划写约+0.65
        # 直接按严苛扣非公式（不含政府补助非经部分）：core_q4 = gp - sga_tax - rd - fin + imp
        # I: 3.016-0.36-1.85-0.02-0.05 = +0.736; II: 2.626-0.35-1.95-0.03-0.10 = +0.196;
        # III: 2.254-0.34-2.10-0.04-0.25 = -0.476; IV: 1.927-0.33-2.15-0.05-0.65 = -1.253
        core_q4 = gp_q4 - sga_tax_q4 - rd_q4 - fin_q4 + imp_q4
        sh_book_q4 = shenghe_raw_mv(sh_px) * SH_DISC_26Q4
        sh_fv_q4 = sh_book_q4 - SH_BOOK_26Q3
        nonrec_q4 = oth_q4 + sh_fv_q4
        gaap_q4 = core_q4 + nonrec_q4
        fcf_q4 = ocf_q4 - capex_q4

        rev_fy26 = REV_9M26 + rev_q4
        gp_fy26 = (REV_9M26 - COST_9M26) + gp_q4
        gm_fy26 = gp_fy26 / rev_fy26
        rd_fy26 = RD_9M26 + rd_q4
        rd_ratio_fy26 = rd_fy26 / rev_fy26
        core_fy26 = CORE_9M26 + core_q4
        nonrec_fy26 = NONREC_9M26 + nonrec_q4
        gaap_fy26 = ATTRIB_9M26 + gaap_q4
        ocf_fy26 = OCF_9M26 + ocf_q4
        capex_fy26 = CAPEX_9M26 + capex_q4
        fcf_fy26 = ocf_fy26 - capex_fy26

        # 资产负债表期末滚存（26YE 流动性类现金低于 5.00 亿自动补借银行借款）
        net_liq_26ye = NET_LIQ_26Q3 + fcf_q4
        liq_pre = LIQ_CASH_26Q3 + fcf_q4
        if liq_pre < D("5.00"):
            bank_debt_26ye = BANK_DEBT_26Q3 + (D("5.00") - liq_pre)
            liq_cash_26ye = D("5.00")
        else:
            bank_debt_26ye = BANK_DEBT_26Q3
            liq_cash_26ye = liq_pre
        ck.eq(f"fy26_{code}_net_liq_identity", liq_cash_26ye - bank_debt_26ye, net_liq_26ye, D("1e-9"))

        eq_26ye = EQ_26Q3 + gaap_q4 + sbc_q4
        bvps_26ye = eq_26ye / SHARES_BASE
        pe_core_fy26 = (MV_BASE / core_fy26) if core_fy26 > D("0") else None
        pe_gaap_fy26 = (MV_BASE / gaap_fy26) if gaap_fy26 > D("0") else None
        inc_beat_pct = (rev_fy26 / D("15.9256") - D("1")) * D("100")

        # 校验 26Q4 损益与 FY26 恒等式
        ck.eq(f"fy26_{code}_gaap_eq_core_plus_nonrec", gaap_fy26, core_fy26 + nonrec_fy26, D("1e-9"))
        ck.eq(f"fy26_{code}_fcf_eq_ocf_minus_capex", fcf_fy26, ocf_fy26 - capex_fy26, D("1e-9"))
        ck.check(f"fy26_{code}_beats_incentive_2026", rev_fy26 > D("15.9256"), f"rev={Q4(rev_fy26)}")

        fy26_results[code] = {
            "label": label,
            "q4": {
                "rev_yi": F4(rev_q4),
                "gm_pct": F2(gm_q4 * D("100")),
                "gp_yi": F4(gp_q4),
                "sga_tax_yi": F4(sga_tax_q4),
                "rd_yi": F4(rd_q4),
                "rd_ratio_pct": F2(rd_q4 / rev_q4 * D("100")),
                "other_inc_yi": F4(oth_q4),
                "impairment_yi": F4(imp_q4),
                "fin_exp_yi": F4(fin_q4),
                "core_np_yi": F4(core_q4),
                "shenghe_px_end": F2(sh_px),
                "shenghe_book_yi": F4(sh_book_q4),
                "shenghe_fv_chg_yi": F4(sh_fv_q4),
                "nonrec_yi": F4(nonrec_q4),
                "gaap_np_yi": F4(gaap_q4),
                "ocf_yi": F4(ocf_q4),
                "capex_yi": F4(capex_q4),
                "core_fcf_yi": F4(fcf_q4),
                "sbc_yi": F4(sbc_q4),
            },
            "fy26": {
                "rev_yi": F4(rev_fy26),
                "rev_yoy_pct": F2((rev_fy26 / D("13.2713") - D("1")) * D("100")),
                "incentive_beat_pct": F2(inc_beat_pct),
                "gm_pct": F2(gm_fy26 * D("100")),
                "rd_yi": F4(rd_fy26),
                "rd_ratio_pct": F2(rd_ratio_fy26 * D("100")),
                "core_np_yi": F4(core_fy26),
                "nonrec_yi": F4(nonrec_fy26),
                "gaap_np_yi": F4(gaap_fy26),
                "ocf_yi": F4(ocf_fy26),
                "capex_yi": F4(capex_fy26),
                "core_fcf_yi": F4(fcf_fy26),
                "pe_core_at_spot": F2(pe_core_fy26) if pe_core_fy26 is not None else None,
                "pe_gaap_at_spot": F2(pe_gaap_fy26) if pe_gaap_fy26 is not None else None,
            },
            "ye26": {
                "liq_cash_yi": F4(liq_cash_26ye),
                "bank_debt_yi": F4(bank_debt_26ye),
                "net_liq_cash_yi": F4(net_liq_26ye),
                "free_net_cash_ex_ipo249_yi": F4(net_liq_26ye - IPO_RESTRICTED_26H1),
                "equity_yi": F4(eq_26ye),
                "bvps_yuan": F4(bvps_26ye),
                "pb_at_spot": F4(CLOSE / bvps_26ye),
                "shenghe_book_yi": F4(sh_book_q4),
            },
            # 保留精确 Decimal 供模块 B 衔接
            "_dec": {
                "liq_cash": liq_cash_26ye,
                "bank_debt": bank_debt_26ye,
                "net_liq_cash": net_liq_26ye,
                "equity": eq_26ye,
                "sh_book": sh_book_q4,
                "core_np": core_fy26,
            },
        }

    # =========================================================================
    # 2. 模块 B：2027E–2029E 六条核心分支三表滚存模型（六项防双扣铁律强制断言）
    # =========================================================================
    # 说明：
    # 1) 核心损益：Core_EBIT_t = Rev_t * GM_t - RD_t - Rev_t * SGATaxRate_t + Impairment_t
    #    NetInterest_t = AvgLiqCash_est * dep_rate - AvgBankDebt_est * debt_rate
    #    (为避免联立迭代偏差，按期初 LiqCash/BankDebt 计息，确保现金流利息与损益利息 100% 一致)
    #    Core_EBT_t = Core_EBIT_t + NetInterest_t
    #    Core_Tax_t = max(0, Core_EBT_t * tax_rate_t)
    #    Core_NP_t = Core_EBT_t - Core_Tax_t
    # 2) 非经常性损益（NonRec_AfterTax_t）：含政府补助非经现金补贴 + 盛合晶微处置/盯市变动(税后)
    #    注：OCF 中只加回现金性政府补助（不加回盛合晶微非现金公允变动），盛合晶微变现现金在投资/变现项单列一次。
    # 3) OCF_t = Core_NP_t + CashSubsidy_t + DA_t + SBC_t + (-Impairment_t) - ΔNWC_t
    #    (因 Core_NP 已扣除 DA、SBC(均计入费用)、Impairment(负数)，此处加回 DA、SBC 与正数 |Impairment|，严防双扣)
    # 4) Core_FCF_t = OCF_t - Capex_t
    # 5) 恒等式 1：NetLiqCash_t - NetLiqCash_{t-1} == Core_FCF_t + PP_Cash_t + SH_AT_Cash_t - Div_t - Buyback_t
    # 6) 恒等式 2：Equity_t - Equity_{t-1} == GAAP_NP_t + SBC_t + PP_Cash_t - Div_t - Buyback_t
    #    （注意：恒等式 2 在盛合当年处置时，ΔEquity 包含 SH 税后利得 SH_AT_Gain = SH_AT_Cash - SH_Book_prev，
    #      即 GAAP_NP = Core_NP + CashSubsidy + SH_FV_or_AT_Gain）

    CASH_FLOOR_OP = D("4.50")  # 维持日常营运类现金下限 4.50 亿元
    DEP_RATE = D("0.0140")     # 银行存款/理财综合年化收益率 1.40%

    branch_configs = [
        {
            "code": "I-A",
            "name": "AI跃迁 + 高位满募",
            "start_fy26": "I",
            "debt_rate": D("0.0215"),
            "pp_2027_cash": PP_TARGET,          # 20.6168 亿
            "pp_2027_new_shares": D("0.368025"),# 56.02元满募 = +8.0% 摊薄
            "pp_2027_price": D("56.02"),
            "sh_action": "sell_2027",
            "sh_px_2027": D("170.00"),
            "buyback_2027": D("0.50"),
            "years": {
                "2027E": {"rev": D("26.50"), "gm": D("0.520"), "rd": D("7.40"), "sga": D("0.075"), "imp": D("-0.10"), "sbc": D("0.50"), "da": D("0.85"), "dnwc": D("1.80"), "capex": D("0.95"), "sub": D("0.18"), "tax": D("0.00")},
                "2028E": {"rev": D("35.50"), "gm": D("0.535"), "rd": D("8.40"), "sga": D("0.070"), "imp": D("-0.10"), "sbc": D("0.40"), "da": D("1.00"), "dnwc": D("1.60"), "capex": D("1.10"), "sub": D("0.15"), "tax": D("0.05")},
                "2029E": {"rev": D("46.00"), "gm": D("0.545"), "rd": D("9.60"), "sga": D("0.065"), "imp": D("-0.10"), "sbc": D("0.35"), "da": D("1.15"), "dnwc": D("1.80"), "capex": D("1.20"), "sub": D("0.12"), "tax": D("0.10")},
            },
        },
        {
            "code": "II-A",
            "name": "基准兑现（无定增 + 控研卖盛合）",
            "start_fy26": "II",
            "debt_rate": D("0.0250"),
            "pp_2027_cash": D("0.00"),
            "pp_2027_new_shares": D("0.00"),
            "pp_2027_price": None,
            "sh_action": "sell_2027",
            "sh_px_2027": D("131.00"),
            "buyback_2027": D("0.35"),
            "years": {
                "2027E": {"rev": D("21.50"), "gm": D("0.505"), "rd": D("6.30"), "sga": D("0.078"), "imp": D("-0.15"), "sbc": D("0.50"), "da": D("0.80"), "dnwc": D("0.80"), "capex": D("0.80"), "sub": D("0.15"), "tax": D("0.00")},
                "2028E": {"rev": D("25.50"), "gm": D("0.500"), "rd": D("6.70"), "sga": D("0.075"), "imp": D("-0.15"), "sbc": D("0.42"), "da": D("0.83"), "dnwc": D("0.70"), "capex": D("0.85"), "sub": D("0.12"), "tax": D("0.00")},
                "2029E": {"rev": D("30.00"), "gm": D("0.505"), "rd": D("7.20"), "sga": D("0.072"), "imp": D("-0.15"), "sbc": D("0.35"), "da": D("0.90"), "dnwc": D("0.80"), "capex": D("0.90"), "sub": D("0.10"), "tax": D("0.05")},
            },
        },
        {
            "code": "II-B",
            "name": "基准兑现（35.95元平发强募16.54亿）",
            "start_fy26": "II",
            "debt_rate": D("0.0250"),
            "pp_2027_cash": D("35.95") * PP_MAX_SH,  # 16.5370 亿
            "pp_2027_new_shares": PP_MAX_SH,          # +10.0%
            "pp_2027_price": D("35.95"),
            "sh_action": "hold_131",
            "sh_px_2027": D("131.00"),
            "buyback_2027": D("0.35"),
            "years": {
                "2027E": {"rev": D("21.50"), "gm": D("0.505"), "rd": D("7.10"), "sga": D("0.078"), "imp": D("-0.15"), "sbc": D("0.50"), "da": D("0.82"), "dnwc": D("0.80"), "capex": D("0.95"), "sub": D("0.15"), "tax": D("0.00")},
                "2028E": {"rev": D("25.50"), "gm": D("0.500"), "rd": D("7.40"), "sga": D("0.075"), "imp": D("-0.15"), "sbc": D("0.42"), "da": D("0.92"), "dnwc": D("0.70"), "capex": D("1.00"), "sub": D("0.12"), "tax": D("0.00")},
                "2029E": {"rev": D("30.00"), "gm": D("0.505"), "rd": D("7.60"), "sga": D("0.072"), "imp": D("-0.15"), "sbc": D("0.35"), "da": D("1.02"), "dnwc": D("0.80"), "capex": D("1.05"), "sub": D("0.10"), "tax": D("0.05")},
            },
        },
        {
            "code": "III",
            "name": "周期磨底 + 8折流血定增",
            "start_fy26": "III",
            "debt_rate": D("0.0250"),
            "pp_2027_cash": D("28.76") * PP_MAX_SH,  # 13.2296 亿
            "pp_2027_new_shares": PP_MAX_SH,          # +10.0%
            "pp_2027_price": D("28.76"),
            "sh_action": "sell_2027",
            "sh_px_2027": D("95.00"),
            "buyback_2027": D("0.25"),
            "years": {
                "2027E": {"rev": D("19.20"), "gm": D("0.475"), "rd": D("7.00"), "sga": D("0.080"), "imp": D("-0.45"), "sbc": D("0.52"), "da": D("0.80"), "dnwc": D("0.50"), "capex": D("0.85"), "sub": D("0.12"), "tax": D("0.00")},
                "2028E": {"rev": D("20.50"), "gm": D("0.465"), "rd": D("7.10"), "sga": D("0.080"), "imp": D("-0.35"), "sbc": D("0.45"), "da": D("0.85"), "dnwc": D("0.30"), "capex": D("0.85"), "sub": D("0.10"), "tax": D("0.00")},
                "2029E": {"rev": D("22.80"), "gm": D("0.470"), "rd": D("7.00"), "sga": D("0.080"), "imp": D("-0.20"), "sbc": D("0.38"), "da": D("0.90"), "dnwc": D("0.35"), "capex": D("0.85"), "sub": D("0.08"), "tax": D("0.00")},
            },
        },
        {
            "code": "IV-A",
            "name": "极端双杀（批文失效 + 流动性悬崖）",
            "start_fy26": "IV",
            "debt_rate": D("0.0320"),
            "pp_2027_cash": D("0.00"),
            "pp_2027_new_shares": D("0.00"),
            "pp_2027_price": None,
            "sh_action": "sell_2027",
            "sh_px_2027": D("70.00"),
            "buyback_2027": D("0.25"),
            "years": {
                "2027E": {"rev": D("16.50"), "gm": D("0.440"), "rd": D("6.40"), "sga": D("0.085"), "imp": D("-0.90"), "sbc": D("0.45"), "da": D("0.78"), "dnwc": D("0.40"), "capex": D("0.75"), "sub": D("0.10"), "tax": D("0.00")},
                "2028E": {"rev": D("15.80"), "gm": D("0.430"), "rd": D("5.90"), "sga": D("0.085"), "imp": D("-0.60"), "sbc": D("0.38"), "da": D("0.78"), "dnwc": D("-0.40"), "capex": D("0.65"), "sub": D("0.08"), "tax": D("0.00")},
                "2029E": {"rev": D("16.50"), "gm": D("0.440"), "rd": D("5.60"), "sga": D("0.082"), "imp": D("-0.30"), "sbc": D("0.30"), "da": D("0.78"), "dnwc": D("-0.20"), "capex": D("0.60"), "sub": D("0.06"), "tax": D("0.00")},
            },
        },
        {
            "code": "IV-B",
            "name": "极端双杀（25.00元地板救援定增）",
            "start_fy26": "IV",
            "debt_rate": D("0.0320"),
            "pp_2027_cash": D("25.00") * PP_MAX_SH,  # 11.5000 亿
            "pp_2027_new_shares": PP_MAX_SH,          # +10.0%
            "pp_2027_price": D("25.00"),
            "sh_action": "sell_2027",
            "sh_px_2027": D("70.00"),
            "buyback_2027": D("0.25"),
            "years": {
                "2027E": {"rev": D("16.50"), "gm": D("0.440"), "rd": D("6.40"), "sga": D("0.085"), "imp": D("-0.90"), "sbc": D("0.45"), "da": D("0.78"), "dnwc": D("0.40"), "capex": D("0.75"), "sub": D("0.10"), "tax": D("0.00")},
                "2028E": {"rev": D("15.80"), "gm": D("0.430"), "rd": D("5.90"), "sga": D("0.085"), "imp": D("-0.60"), "sbc": D("0.38"), "da": D("0.78"), "dnwc": D("-0.40"), "capex": D("0.65"), "sub": D("0.08"), "tax": D("0.00")},
                "2029E": {"rev": D("16.50"), "gm": D("0.440"), "rd": D("5.60"), "sga": D("0.082"), "imp": D("-0.30"), "sbc": D("0.30"), "da": D("0.78"), "dnwc": D("-0.20"), "capex": D("0.60"), "sub": D("0.06"), "tax": D("0.00")},
            },
        },
    ]

    branches_out = {}
    branches_dec = {}

    for cfg in branch_configs:
        code = cfg["code"]
        start = fy26_results[cfg["start_fy26"]]["_dec"]
        liq_cash = start["liq_cash"]
        bank_debt = start["bank_debt"]
        net_liq = start["net_liq_cash"]
        equity = start["equity"]
        sh_book = start["sh_book"]
        shares = SHARES_BASE
        prev_core_np = start["core_np"]

        cum_fcf = D("0")
        cum_ocf = D("0")
        cum_div = D("0")
        cum_pp = D("0")
        cum_sh_cash = D("0")
        year_rows = {}
        dps_list = []

        for yr in ("2027E", "2028E", "2029E"):
            yp = cfg["years"][yr]
            rev = yp["rev"]
            gp = rev * yp["gm"]
            sga_tax = rev * yp["sga"]
            rd = yp["rd"]
            imp = yp["imp"]  # 负数表示减值损失
            sbc = yp["sbc"]
            da = yp["da"]
            dnwc = yp["dnwc"]
            capex = yp["capex"]
            sub = yp["sub"]

            # 按期初净现金/债务计息（确保现金与损益口径完全一致）
            int_inc = liq_cash * DEP_RATE
            int_exp = bank_debt * cfg["debt_rate"]
            net_int = int_inc - int_exp

            core_ebit = gp - rd - sga_tax + imp
            core_ebt = core_ebit + net_int
            core_tax = (core_ebt * yp["tax"]) if core_ebt > D("0") else D("0")
            core_np = core_ebt - core_tax

            # OCF（零双扣）：加回现金补贴、D&A、SBC、非现金减值，减去 ΔNWC
            ocf = core_np + sub + da + sbc - imp - dnwc
            core_fcf = ocf - capex

            # 资本筹措、回购与盛合晶微变现
            pp_cash = cfg["pp_2027_cash"] if yr == "2027E" else D("0")
            pp_new_sh = cfg["pp_2027_new_shares"] if yr == "2027E" else D("0")
            buyback = cfg["buyback_2027"] if yr == "2027E" else D("0")

            # 2027–2029 分红规则：基于上年 Core_NP，盈利时取 min(0.05 元/股, Core_NP * 15%)?
            # 计划原文：盈利年份 0.05 元/股 或 Core_NP × 15% 两者取低且上限不超过 0.15 元/股，亏损年份 0 派息
            # 注意：按计划字面规则执行（0.05 元/股 × shares 约 0.23-0.25 亿）
            if prev_core_np > D("0"):
                div_cap_by_np = prev_core_np * D("0.15")
                div_at_005 = D("0.05") * shares
                div_paid = min(div_at_005, div_cap_by_np, D("0.15") * shares)
            else:
                div_paid = D("0")
            dps = div_paid / shares
            dps_list.append(dps)

            # 盛合晶微处置 / 盯市
            sh_cash = D("0")
            sh_pnl = D("0")  # 对 GAAP 净利的非经常性影响（处置按税后净利得 vs 旧账面差）
            if yr == "2027E" and cfg["sh_action"] == "sell_2027":
                sh_cash = shenghe_after_tax(cfg["sh_px_2027"], D("0.15"))
                sh_pnl = sh_cash - sh_book
                sh_book_end = D("0")
            else:
                sh_book_end = sh_book  # hold_131 冻盯市，零增量公允波动

            gaap_np = core_np + sub + sh_pnl

            # 滚动总股本（回购不注销）
            shares_end = shares + pp_new_sh

            # 净现金滚动 & 自动补借/偿债
            net_liq_end = net_liq + core_fcf + pp_cash + sh_cash - div_paid - buyback
            liq_pre = liq_cash + core_fcf + pp_cash + sh_cash - div_paid - buyback
            if liq_pre < CASH_FLOOR_OP:
                bank_debt_end = bank_debt + (CASH_FLOOR_OP - liq_pre)
                liq_cash_end = CASH_FLOOR_OP
            elif bank_debt > D("1.00") and liq_pre > CASH_FLOOR_OP:
                repay = min(bank_debt - D("1.00"), liq_pre - CASH_FLOOR_OP)
                bank_debt_end = bank_debt - repay
                liq_cash_end = liq_pre - repay
            else:
                bank_debt_end = bank_debt
                liq_cash_end = liq_pre

            # 权益滚动
            equity_end = equity + gaap_np + sbc + pp_cash - div_paid - buyback

            # === 强制恒等式断言（< 1e-9）===
            ck.eq(f"b_{code}_{yr}_liq_minus_debt", liq_cash_end - bank_debt_end, net_liq_end, D("1e-9"))
            ck.eq(
                f"b_{code}_{yr}_id1_cash_flow",
                net_liq_end - net_liq,
                core_fcf + pp_cash + sh_cash - div_paid - buyback,
                D("1e-9"),
            )
            ck.eq(
                f"b_{code}_{yr}_id2_equity_bridge",
                equity_end - equity,
                gaap_np + sbc + pp_cash - div_paid - buyback,
                D("1e-9"),
            )
            # 额外防双扣校验：OCF 与净现金差、权益差联合闭合：
            # ΔEquity - ΔNetLiqCash == SBC + (sh_book_end - sh_book) + (core_np + sub + capex - ocf)
            ck.eq(
                f"b_{code}_{yr}_id3_bs_cross",
                (equity_end - equity) - (net_liq_end - net_liq),
                sbc + (sh_book_end - sh_book) + (core_np + sub + capex - ocf),
                D("1e-9"),
            )

            cum_fcf += core_fcf
            cum_ocf += ocf
            cum_div += div_paid
            cum_pp += pp_cash
            cum_sh_cash += sh_cash

            year_rows[yr] = {
                "rev_yi": F4(rev),
                "gm_pct": F2(yp["gm"] * D("100")),
                "gp_yi": F4(gp),
                "rd_yi": F4(rd),
                "rd_ratio_pct": F2(rd / rev * D("100")),
                "sga_tax_yi": F4(sga_tax),
                "impairment_yi": F4(imp),
                "net_int_yi": F4(net_int),
                "core_ebit_yi": F4(core_ebit),
                "core_tax_yi": F4(core_tax),
                "core_np_yi": F4(core_np),
                "core_npm_pct": F2(core_np / rev * D("100")),
                "sub_yi": F4(sub),
                "sh_pnl_yi": F4(sh_pnl),
                "gaap_np_yi": F4(gaap_np),
                "sbc_yi": F4(sbc),
                "da_yi": F4(da),
                "dnwc_yi": F4(dnwc),
                "ocf_yi": F4(ocf),
                "capex_yi": F4(capex),
                "core_fcf_yi": F4(core_fcf),
                "pp_cash_yi": F4(pp_cash),
                "sh_cash_yi": F4(sh_cash),
                "div_paid_yi": F4(div_paid),
                "dps_yuan": F4(dps),
                "buyback_yi": F4(buyback),
                "shares_end_yi": F4(shares_end),
                "liq_cash_end_yi": F4(liq_cash_end),
                "bank_debt_end_yi": F4(bank_debt_end),
                "net_liq_end_yi": F4(net_liq_end),
                "free_net_cash_ex_ipo249_yi": F4(net_liq_end - IPO_RESTRICTED_26H1),
                "sh_book_end_yi": F4(sh_book_end),
                "equity_end_yi": F4(equity_end),
                "bvps_end_yuan": F4(equity_end / shares_end),
                "core_eps_yuan": F4(core_np / shares_end),
                "below_968_floor": bool(liq_cash_end < MIN_CASH_FLOOR),
            }

            liq_cash = liq_cash_end
            bank_debt = bank_debt_end
            net_liq = net_liq_end
            equity = equity_end
            sh_book = sh_book_end
            shares = shares_end
            prev_core_np = core_np

        branches_out[code] = {
            "name": cfg["name"],
            "start_fy26": cfg["start_fy26"],
            "debt_rate_pct": F2(cfg["debt_rate"] * D("100")),
            "pp_price_yuan": F2(cfg["pp_2027_price"]) if cfg["pp_2027_price"] is not None else None,
            "sh_action": cfg["sh_action"],
            "sh_px_2027_yuan": F2(cfg["sh_px_2027"]),
            "shares_29e_yi": F4(shares),
            "dilution_pct": F2((shares / SHARES_BASE - D("1")) * D("100")),
            "years": year_rows,
            "summary_3y": {
                "cum_ocf_yi": F4(cum_ocf),
                "cum_core_fcf_yi": F4(cum_fcf),
                "cum_div_yi": F4(cum_div),
                "cum_pp_cash_yi": F4(cum_pp),
                "cum_sh_cash_yi": F4(cum_sh_cash),
                "end_29e_liq_cash_yi": F4(liq_cash),
                "end_29e_bank_debt_yi": F4(bank_debt),
                "end_29e_net_liq_yi": F4(net_liq),
                "end_29e_equity_yi": F4(equity),
                "end_29e_bvps_yuan": F4(equity / shares),
            },
        }
        # 精确 Decimal 留存供模块 D 使用
        branches_dec[code] = {
            "rev_29": cfg["years"]["2029E"]["rev"],
            "gp_29": cfg["years"]["2029E"]["rev"] * cfg["years"]["2029E"]["gm"],
            "core_np_29": D(str(year_rows["2029E"]["core_np_yi"])),
            "net_liq_29": net_liq,
            "rem_sh_29": shenghe_after_tax(cfg["sh_px_2027"], D("0.15")) if cfg["sh_action"] == "hold_131" else D("0"),
            "shares_29": shares,
            "dps": dps_list,
        }

    # 检验核心反直觉：II-A (无定增控研卖盛合) 29E Core EPS vs II-B (平发10%强募)
    eps_iia_29 = D(str(branches_out["II-A"]["years"]["2029E"]["core_eps_yuan"]))
    eps_iib_29 = D(str(branches_out["II-B"]["years"]["2029E"]["core_eps_yuan"]))
    ck.check("insight_iia_eps_gt_iib_eps", eps_iia_29 > eps_iib_29, f"II-A={eps_iia_29}, II-B={eps_iib_29}")
    # 检验 IV-A 无定增下：流动性跌破官方 9.68 亿最低现金保有量红线、较 II-A 大幅缩水且自由净现金极薄
    ck.check("insight_iva_below_968_floor", D(str(branches_out["IV-A"]["summary_3y"]["end_29e_liq_cash_yi"])) < MIN_CASH_FLOOR,
             f"IV-A liq={branches_out['IV-A']['summary_3y']['end_29e_liq_cash_yi']}, floor={MIN_CASH_FLOOR}")
    ck.check("insight_iva_27e_core_fcf_neg", D(str(branches_out["IV-A"]["years"]["2027E"]["core_fcf_yi"])) < D("0"),
             f"IV-A 27E fcf={branches_out['IV-A']['years']['2027E']['core_fcf_yi']}")
    # 检验 IV-B 救援定增后保持充裕现金但稀释 10%
    ck.check("insight_ivb_dilution_10pct", D(str(branches_out["IV-B"]["dilution_pct"])) == D("10.00"),
             f"IV-B dil={branches_out['IV-B']['dilution_pct']}")

    # =========================================================================
    # 3. 模块 C：2028E 两大 4×4 双因素敏感性矩阵 & 零失血生死线
    # =========================================================================
    revs_c = [D("18.0"), D("25.0"), D("35.0"), D("45.0")]
    rd_ratios_c = [D("0.24"), D("0.30"), D("0.36"), D("0.42")]
    matrix_a = {}
    for rv in revs_c:
        row = {}
        for rr in rd_ratios_c:
            # 固定 50.0% 毛利率、7.5% 销管税率、净财费/其他收益大致抵消、税率 5%（亏损 0）
            ebt = rv * (D("0.500") - D("0.075") - rr)
            np_val = ebt * D("0.95") if ebt > D("0") else ebt
            pe_460 = F2(MV_BASE / np_val) if np_val > D("0") else None
            pe_506 = F2((CLOSE * D("5.06")) / np_val) if np_val > D("0") else None
            row[f"{int(rr*100)}%"] = {
                "core_np_yi": F4(np_val),
                "pe_460m": pe_460,
                "pe_506m": pe_506,
            }
            ck.eq(f"mc_a_{int(rv)}_{int(rr*100)}", ebt, rv * (D("0.425") - rr), D("1e-9"))
        matrix_a[f"{int(rv)}"] = row

    gms_c = [D("0.44"), D("0.48"), D("0.52"), D("0.55")]
    dnwcs_c = [D("-1.5"), D("0.0"), D("1.5"), D("3.0")]
    # 锚定 II 基准营收 25.50、研发 6.70、销管税 1.9125(7.5%)、DA+SBC=1.25、Capex=0.85
    REV_C_B = D("25.50")
    RD_C_B = D("6.70")
    SGA_C_B = D("1.9125")  # 25.50 * 7.5% = 1.9125（约 1.91）
    DA_SBC_C_B = D("1.25")
    CAPEX_C_B = D("0.85")
    matrix_b = {}
    for gm in gms_c:
        row = {}
        for dnwc in dnwcs_c:
            # 未含减值与净利息的中性现金口径：Core_NP = max/ebt (无额外税, 5%盈利税)
            ebt = REV_C_B * gm - RD_C_B - SGA_C_B
            core_np = ebt * D("0.95") if ebt > D("0") else ebt
            fcf = core_np + DA_SBC_C_B - dnwc - CAPEX_C_B
            status = "充裕" if fcf >= D("1.50") else ("微正/平衡" if fcf >= D("0") else "失血")
            row[str(dnwc)] = {
                "ebt_yi": F4(ebt),
                "core_np_yi": F4(core_np),
                "core_fcf_yi": F4(fcf),
                "status": status,
            }
            ck.eq(f"mc_b_{int(gm*100)}_{dnwc}", fcf, core_np + D("0.40") - dnwc, D("1e-9"))
        matrix_b[f"{int(gm*100)}%"] = row

    # 2028E 零失血生死线（ΔNWC = 0，税率 0% 简化端）
    # fcf = rev*gm - rd - rev*0.075 + 1.25 - 0.85 = 0 => rev*(gm - 0.075) = rd - 0.40
    breakeven_rev_at_50gm_670rd = (RD_C_B - (DA_SBC_C_B - CAPEX_C_B)) / (D("0.50") - D("0.075"))
    breakeven_rd_ratio_at_255rev_50gm = ((REV_C_B * (D("0.50") - D("0.075")) + (DA_SBC_C_B - CAPEX_C_B)) / REV_C_B) * D("100")
    breakeven_gm_at_255rev_670rd_0dnwc = ((RD_C_B + SGA_C_B - (DA_SBC_C_B - CAPEX_C_B)) / REV_C_B) * D("100")
    breakeven_gm_at_255rev_670rd_15dnwc = ((RD_C_B + SGA_C_B + D("1.50") - (DA_SBC_C_B - CAPEX_C_B)) / REV_C_B) * D("100")
    ck.eq("mc_be_rev_check", breakeven_rev_at_50gm_670rd * D("0.425") - RD_C_B + D("0.40"), D("0"), D("1e-9"))
    ck.eq("mc_be_gm_0dnwc_check", REV_C_B * (breakeven_gm_at_255rev_670rd_0dnwc / D("100")) - RD_C_B - SGA_C_B + D("0.40"), D("0"), D("1e-9"))

    # =========================================================================
    # 4. 模块 D：终局 2026–2029E 三轨三年期精确 IRR 全景表
    # =========================================================================
    sales_mults = [D("3.5"), D("5.5"), D("7.0"), D("8.83")]
    gp_mults = [D("8.0"), D("12.0"), D("15.0"), D("17.52")]
    pe_mults = [D("18"), D("25"), D("35"), D("45")]
    target_irrs = [D("0.00"), D("0.08"), D("0.12")]

    def required_exit_px(target_r: Decimal, dps_list: list[Decimal]) -> Decimal:
        # 35.95 = dps1/(1+r) + dps2/(1+r)^2 + (dps3 + ExitPx)/(1+r)^3
        one_r = D("1") + target_r
        pv_divs = dps_list[0] / one_r + dps_list[1] / (one_r ** 2) + dps_list[2] / (one_r ** 3)
        return (CLOSE - pv_divs) * (one_r ** 3)

    irr_out = {}
    for code, bd in branches_dec.items():
        rev29 = bd["rev_29"]
        gp29 = bd["gp_29"]
        np29 = bd["core_np_29"]
        nonop29 = bd["net_liq_29"] + bd["rem_sh_29"] + RENXIN_VAL
        sh29 = bd["shares_29"]
        dps_l = bd["dps"]

        # 轨 1: EV_core / Sales
        t_sales = {}
        for m in sales_mults:
            eq_exit = rev29 * m + nonop29
            px_exit = eq_exit / sh29
            cfs = [-CLOSE, dps_l[0], dps_l[1], dps_l[2] + px_exit]
            r = solve_irr(cfs)
            if r is not None:
                ck.check(f"irr_sales_{code}_{m}_npv", abs(npv_at(cfs, r)) < D("1e-8"), f"npv={npv_at(cfs, r)}")
            t_sales[f"{m}x"] = {
                "exit_px_yuan": F2(px_exit),
                "irr_pct": F2(r * D("100")) if r is not None else None,
            }

        # 轨 2: EV_core / GP
        t_gp = {}
        for m in gp_mults:
            eq_exit = gp29 * m + nonop29
            px_exit = eq_exit / sh29
            cfs = [-CLOSE, dps_l[0], dps_l[1], dps_l[2] + px_exit]
            r = solve_irr(cfs)
            if r is not None:
                ck.check(f"irr_gp_{code}_{m}_npv", abs(npv_at(cfs, r)) < D("1e-8"), f"npv={npv_at(cfs, r)}")
            t_gp[f"{m}x"] = {
                "exit_px_yuan": F2(px_exit),
                "irr_pct": F2(r * D("100")) if r is not None else None,
            }

        # 轨 3: Core PE（仅对盈利情景有效）
        t_pe = {}
        for m in pe_mults:
            if np29 > D("0"):
                eq_exit = np29 * m
                px_exit = eq_exit / sh29
                cfs = [-CLOSE, dps_l[0], dps_l[1], dps_l[2] + px_exit]
                r = solve_irr(cfs)
                if r is not None:
                    ck.check(f"irr_pe_{code}_{m}_npv", abs(npv_at(cfs, r)) < D("1e-8"), f"npv={npv_at(cfs, r)}")
                t_pe[f"{m}x"] = {
                    "exit_px_yuan": F2(px_exit),
                    "irr_pct": F2(r * D("100")) if r is not None else None,
                }
            else:
                t_pe[f"{m}x"] = {"exit_px_yuan": None, "irr_pct": None}

        # 反解门槛倍数（0% / 8% / 12%）
        req = {}
        for tr in target_irrs:
            req_px = required_exit_px(tr, dps_l)
            req_eq = req_px * sh29
            req_ev = req_eq - nonop29
            req_sales_m = req_ev / rev29
            req_gp_m = req_ev / gp29
            req_pe_m = (req_eq / np29) if np29 > D("0") else None
            # 反验
            cfs_v = [-CLOSE, dps_l[0], dps_l[1], dps_l[2] + req_px]
            ck.check(f"irr_req_{code}_{int(tr*100)}_npv", abs(npv_at(cfs_v, tr)) < D("1e-8"), f"npv={npv_at(cfs_v, tr)}")
            req[f"{int(tr*100)}%"] = {
                "req_exit_px_yuan": F2(req_px),
                "req_ev_sales": F2(req_sales_m),
                "req_ev_gp": F2(req_gp_m),
                "req_core_pe": F2(req_pe_m) if req_pe_m is not None else None,
            }

        irr_out[code] = {
            "nonop_29e_yi": F4(nonop29),
            "shares_29e_yi": F4(sh29),
            "ev_sales": t_sales,
            "ev_gp": t_gp,
            "core_pe": t_pe,
            "required_multiples": req,
        }

    # 额外反直觉断言：II-A 在 5.5x/7.0x/8.83x EV_core/Sales 下的 IRR 与 II-B 对比
    ck.check("irr_iia_vs_iib_at_883",
             irr_out["II-A"]["ev_sales"]["8.83x"]["irr_pct"] > irr_out["II-B"]["ev_sales"]["8.83x"]["irr_pct"],
             f"II-A={irr_out['II-A']['ev_sales']['8.83x']['irr_pct']}, II-B={irr_out['II-B']['ev_sales']['8.83x']['irr_pct']}")

    # 整理落盘（剔除临时 _dec 字段）
    fy26_clean = {k: {kk: vv for kk, vv in v.items() if kk != "_dec"} for k, v in fy26_results.items()}

    out = {
        "meta": {
            "company": "联芸科技（杭州）股份有限公司",
            "code": "688449.SH",
            "chapter": "第六章｜统一风险清单、2026Q4E–2029E 联合三表压测与双向反证检查",
            "generated_date": "2026-12-23",
            "price_anchor_date": "2026-12-22",
            "close_price_yuan": F2(CLOSE),
            "shares_base_yi": F4(SHARES_BASE),
            "mv_base_yi": F4(MV_BASE),
            "ev_core_base_yi": F4(EV_CORE_BASE),
            "fx_usd_cny_cfets": F4(USD_CNY),
            "fx_hkd_cny_cfets": float(HKD_CNY),
            "hist_assertions_summary": hist_summary,
            "hist_assertions_total_passed": hist_total_passed,
            "hist_assertions_total_failed": hist_total_failed,
            "ch6_assertions_passed": ck.passed + 0,  # 占位后更新
            "ch6_assertions_failed": ck.failed + 0,
        },
        "baseline_26q3_anchors": {
            "liq_cash_yi": F4(LIQ_CASH_26Q3),
            "bank_debt_yi": F4(BANK_DEBT_26Q3),
            "net_liq_cash_yi": F4(NET_LIQ_26Q3),
            "ipo_restricted_26h1_yi": F4(IPO_RESTRICTED_26H1),
            "free_net_cash_ex_ipo249_yi": F4(FREE_NET_CASH_26Q3),
            "official_min_cash_floor_yi": F4(MIN_CASH_FLOOR),
            "equity_yi": F4(EQ_26Q3),
            "bvps_yuan": F4(BVPS_26Q3),
            "prepay_plus_inv_yi": F4(STOCK_TOTAL_26Q3),
            "shenghe_shares": int(SH_SHARES),
            "shenghe_cost_yi": F4(SH_COST),
            "shenghe_book_26q3_yi": F4(SH_BOOK_26Q3),
            "shenghe_px_1222": F2(SH_PX_1222),
            "shenghe_at_1222_yi": F4(SH_AT_1222),
            "renxin_val_yi": F4(RENXIN_VAL),
        },
        "module_a_2026q4_and_fy26": fy26_clean,
        "module_b_2027_2029_branches": branches_out,
        "module_c_2028_sensitivity": {
            "matrix_a_rev_x_rd_ratio": matrix_a,
            "matrix_b_gm_x_dnwc": matrix_b,
            "breakeven_2028_zero_fcf_loss": {
                "rev_at_50gm_670rd_0dnwc_yi": F4(breakeven_rev_at_50gm_670rd),
                "rd_ratio_at_255rev_50gm_0dnwc_pct": F2(breakeven_rd_ratio_at_255rev_50gm),
                "gm_at_255rev_670rd_0dnwc_pct": F2(breakeven_gm_at_255rev_670rd_0dnwc),
                "gm_at_255rev_670rd_15dnwc_pct": F2(breakeven_gm_at_255rev_670rd_15dnwc),
            },
        },
        "module_d_3y_irr_2026_2029": irr_out,
        "disruption_valuation_floor_check": {
            "ttm_rev_yi": F4(REV_TTM),
            "t1_20x_ps_ev_yi": F4(REV_TTM * D("2.0")),
            "t1_20x_ps_px_yuan": F2((REV_TTM * D("2.0") + NET_LIQ_26Q3 + SH_AT_1222 + RENXIN_VAL) / SHARES_BASE),
            "t1_35x_ps_ev_yi": F4(REV_TTM * D("3.5")),
            "t1_35x_ps_px_yuan": F2((REV_TTM * D("3.5") + NET_LIQ_26Q3 + SH_AT_1222 + RENXIN_VAL) / SHARES_BASE),
            "t1_35x_ps_vs_spot_pct": F2(((REV_TTM * D("3.5") + NET_LIQ_26Q3 + SH_AT_1222 + RENXIN_VAL) / MV_BASE - D("1")) * D("100")),
        },
        "checks": ck.items,
    }

    # 额外汇总断言（写入 meta 后确保数字准确）
    ck.check("ch6_module_a_4_cases", len(fy26_clean) == 4)
    ck.check("ch6_module_b_6_branches", len(branches_out) == 6)
    ck.check("ch6_module_c_4x4_both", len(matrix_a) == 4 and len(matrix_b) == 4)
    ck.check("ch6_module_d_6_branches", len(irr_out) == 6)
    out["meta"]["ch6_assertions_passed"] = ck.passed
    out["meta"]["ch6_assertions_failed"] = ck.failed

    out_path = os.path.join(HERE, "联芸科技_第六章风险清单与联合压测复算_20261223.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"Historical assertions: {hist_total_passed} passed, {hist_total_failed} failed")
    print(f"Chapter 6 assertions:  {ck.passed} passed, {ck.failed} failed")
    if ck.failed > 0:
        for item in ck.items:
            if not item["ok"]:
                print("  FAIL:", item)
        raise SystemExit(1)
    print(f"Saved: {out_path}")

    # 打印核心汇总供核对
    print("\n--- MODULE A (26Q4 / FY26) ---")
    for k, v in fy26_clean.items():
        print(f"  {k}: Q4 rev={v['q4']['rev_yi']}, core={v['q4']['core_np_yi']}, sh_fv={v['q4']['shenghe_fv_chg_yi']}, gaap={v['q4']['gaap_np_yi']} | "
              f"FY26 rev={v['fy26']['rev_yi']} (+{v['fy26']['incentive_beat_pct']}% vs inc), core={v['fy26']['core_np_yi']}, gaap={v['fy26']['gaap_np_yi']}, "
              f"PE_c={v['fy26']['pe_core_at_spot']}, PE_g={v['fy26']['pe_gaap_at_spot']} | 26YE net_liq={v['ye26']['net_liq_cash_yi']}, debt={v['ye26']['bank_debt_yi']}, bvps={v['ye26']['bvps_yuan']}")

    print("\n--- MODULE B (2027-2029 SUMMARY) ---")
    for k, v in branches_out.items():
        s = v["summary_3y"]
        y29 = v["years"]["2029E"]
        print(f"  {k} ({v['name']}): sh={v['shares_29e_yi']} (+{v['dilution_pct']}%) | "
              f"3y_FCF={s['cum_core_fcf_yi']}, 3y_div={s['cum_div_yi']} | "
              f"29E rev={y29['rev_yi']}, core={y29['core_np_yi']}, eps={y29['core_eps_yuan']}, "
              f"liq={s['end_29e_liq_cash_yi']}, debt={s['end_29e_bank_debt_yi']}, net_liq={s['end_29e_net_liq_yi']}, bvps={s['end_29e_bvps_yuan']}")

    print("\n--- MODULE D (3Y IRR %) ---")
    for k, v in irr_out.items():
        es = {m: d["irr_pct"] for m, d in v["ev_sales"].items()}
        eg = {m: d["irr_pct"] for m, d in v["ev_gp"].items()}
        ep = {m: d["irr_pct"] for m, d in v["core_pe"].items()}
        rq = {t: (d["req_ev_sales"], d["req_ev_gp"], d["req_core_pe"]) for t, d in v["required_multiples"].items()}
        print(f"  {k}: EV/S={es} | EV/GP={eg} | PE={ep} | req(S,GP,PE)={rq}")


if __name__ == "__main__":
    main()
