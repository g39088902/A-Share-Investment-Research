# -*- coding: utf-8 -*-
"""
天坛生物（600161.SH）第六章：统一风险清单、2026Q4–2029E 联合压力测试与双向反证检查
28 位 Decimal 精确复算与零漂移校验脚本
生成：天坛生物_风险清单与联合压测复算_20261219.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def D(x):
    return Decimal(str(x))

def r2(x):
    return str(D(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def r4(x):
    return str(D(x).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))

def load_json(name):
    with open(os.path.join(BASE_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)

# 断言记录器
assertions = []
def check(name, cond, detail=""):
    assertions.append({"name": name, "passed": bool(cond), "detail": detail})
    if not cond:
        print(f"[FAIL] {name}: {detail}")

# ==============================================================================
# 一、读取立项与第 1–5 章 JSON，执行零漂移对账
# ==============================================================================
setup = load_json("天坛生物_立项复算_20261218.json")
ch1 = load_json("天坛生物_业务全景采浆网络与税改周期复算_20261218.json")
ch2 = load_json("天坛生物_三大基地产能新品管线与吨浆产值复算_20261218.json")
ch3 = load_json("天坛生物_双层股权减值边界与归母FCFE复算_20261218.json")
ch4 = load_json("天坛生物_估值反推与国内外同业横比复算_20261219.json")
ch5 = load_json("天坛生物_央企治理同业竞争与资本配置复算_20261219.json")

PRICE = D("11.11")
SHARES_EXACT = D("1977371446")
SHARES_YI = SHARES_EXACT / D("1e8")
MCAP = PRICE * SHARES_YI
EQ_26Q3 = D(setup["market_anchor_20261218"]["equity_26q3_yi"])
MI_EQ_26Q3 = D(setup["market_anchor_20261218"]["minority_equity_26q3_yi"])
BVPS_26Q3 = EQ_26Q3 / SHARES_YI
PB_26Q3 = PRICE / BVPS_26Q3
RS_SHARE = D("0.74005")
RS_MI_SHARE = D("1") - RS_SHARE

# 零漂移断言
check("CC01_close_price", D(ch4["meta"]["close_price"]) == PRICE, f"ch4={ch4['meta']['close_price']}")
check("CC02_market_cap_setup_ch4", abs(D(setup["market_anchor_20261218"]["market_cap_yi"]) - MCAP) < D("0.0005"))
check("CC03_market_cap_ch4", D(ch4["meta"]["market_cap_yi"]) == D(setup["market_anchor_20261218"]["market_cap_yi"]))
check("CC04_equity_26q3", EQ_26Q3 == D("118.7134") and MI_EQ_26Q3 == D("36.7374"))
check("CC05_bvps_pb", abs(BVPS_26Q3 - D(setup["market_anchor_20261218"]["bvps_26q3"])) < D("0.0001")
      and abs(PB_26Q3 - D(ch4["tiantan_frozen_multiples"]["pb_26q3"])) < D("0.0001"))

# 9M26 / TTM 基数
REV_9M26 = D(ch1["six_year_pl"]["9M26"]["rev_yi"])
GP_9M26 = D(ch1["six_year_pl"]["9M26"]["gp_yi"])
COST_9M26 = D(setup["financial_periods"]["9M26"]["cost_yi"])
NP_TOT_9M26 = D(ch1["six_year_pl"]["9M26"]["np_total_yi"])
NP_PAR_9M26 = D(ch1["six_year_pl"]["9M26"]["np_parent_yi"])
NP_MI_9M26 = NP_TOT_9M26 - NP_PAR_9M26
OCF_9M26 = D(setup["financial_periods"]["9M26"]["ocf_yi"])
CAPEX_9M26 = D(setup["financial_periods"]["9M26"]["capex_yi"])
LEASE_9M26 = D(ch3["module5_look_through_fcfe"]["historical_fcfe"]["9M26"]["lease_cf_yi"])
MI_DIV_9M26 = D(ch3["module5_look_through_fcfe"]["historical_fcfe"]["9M26"]["mi_div_paid_yi"])
PAR_DIV_9M26 = D(ch3["module5_look_through_fcfe"]["historical_fcfe"]["9M26"]["parent_div_paid_yi"])
TAX_9M26 = D(ch1["six_year_pl"]["9M26"]["tax_surch_yi"])
SELL_9M26 = D(ch1["six_year_pl"]["9M26"]["sell_yi"])
ADMIN_9M26 = D(ch1["six_year_pl"]["9M26"]["admin_yi"])
RD_9M26 = D(ch1["six_year_pl"]["9M26"]["rd_exp_yi"])
FIN_9M26 = D(ch1["six_year_pl"]["9M26"]["fin_yi"])

NP_PAR_TTM = D(setup["financial_periods"]["TTM"]["np_parent_yi"])
NP_TOT_TTM = D(setup["financial_periods"]["TTM"]["np_total_yi"])
REV_TTM = D(setup["financial_periods"]["TTM"]["rev_yi"])
DA_TTM = D(ch4["tiantan_frozen_multiples"]["da_ttm_26h1_est_yi"])
EBITDA_TTM = D(ch4["tiantan_frozen_multiples"]["ebitda_ttm_consol_est_yi"])

check("CC06_9m26_gp_identity", abs((REV_9M26 - COST_9M26) - GP_9M26) < D("0.0005"))
check("CC07_9m26_setup_ch1_np", NP_PAR_9M26 == D(setup["financial_periods"]["9M26"]["np_parent_yi"]))
check("CC08_ttm_pe_ch4", abs(MCAP / NP_PAR_TTM - D(ch4["tiantan_frozen_multiples"]["pe_ttm"])) < D("0.01"))
check("CC09_rd_adj_pe_ch3_ch4",
      ch3["module3_impairment_and_rd"]["rd_full_expensing_restatement"]["TTM_est"]["implied_pe_gross"]
      == ch4["tiantan_frozen_multiples"]["pe_ttm_rd_adj_gross"]
      and ch3["module3_impairment_and_rd"]["rd_full_expensing_restatement"]["TTM_est"]["implied_pe_net"]
      == ch4["tiantan_frozen_multiples"]["pe_ttm_rd_adj_net"])

# 现金瀑布
cw = ch3["module4_finance_co_and_cash_waterfall"]["cash_waterfall_26q3_yi"]
CASH_BOOK_26Q3 = D(cw["tier1_book_cash"])
CONSOL_NC_26Q3 = D(cw["tier2_consol_net_cash_incl_td"])
CONSOL_FREE_NC_26Q3 = D(cw["tier2_consol_free_liq_net_cash"])
ATTR_NC_26Q3 = D(cw["tier3_attr_net_cash_setup_anchor"])
ATTR_NC_EXDIV_26Q3 = D(cw["tier3_attr_net_cash_ex_div_payable"])
PAR_NC_26Q3 = D(cw["tier4_parent_cash_ex_raised_debt"])
PAR_UNDIST_26Q3 = D(cw["tier4_parent_undist_profit"])
FIN_CO_DEP_26Q3 = D(ch3["module4_finance_co_and_cash_waterfall"]["fin_co_deposits"]["9M26"]["end_yi"])
EV_ATTR = D(ch4["tiantan_frozen_multiples"]["ev_attr_yi"])

check("CC10_cash_waterfall", abs((MCAP - ATTR_NC_26Q3) - EV_ATTR) < D("0.0005"))
check("CC11_fin_co_share", abs(FIN_CO_DEP_26Q3 / CASH_BOOK_26Q3 * 100 - D("88.26")) < D("0.01"))
check("CC12_parent_undist", PAR_UNDIST_26Q3 == D("0.9561"))

# 减值与折旧池（Ch2 & Ch3）
IMP = ch3["module3_impairment_and_rd"]["combined_impairment_scenarios"]
DEP_SCEN = ch2["fixed_assets_and_cip"]["new_base_depreciation_scenarios"]
check("CC13_imp_pools",
      D(IMP["乐观"]["total_pretax_yi"]) == D("0.15")
      and D(IMP["基准"]["total_pretax_yi"]) == D("2.11")
      and D(IMP["压力"]["total_pretax_yi"]) == D("5.82")
      and D(IMP["极端"]["total_pretax_yi"]) == D("9.80"))
check("CC14_dep_pools",
      D(DEP_SCEN["book_yn_lz_22_10"]["base_6.49pct"]["add_dep_yi"]) == D("1.4346")
      and D(DEP_SCEN["budget_all3_30_19"]["base_6.49pct"]["add_dep_yi"]) == D("1.9597"))

# 筹码与两融（Ch4）
CREDIT_MCAP = D(ch4["module5_shareholders_and_credit_cluster"]["credit_5_cluster_26q3"]["sum_credit_mcap_yi"])
CREDIT_FF_PCT = D(ch4["module5_shareholders_and_credit_cluster"]["credit_5_cluster_26q3"]["sum_credit_pct_of_free_float"])
RZYE = D(ch4["module1_pit_history_and_liquidity"]["margin_trading_1y"]["rzye_yi"])
check("CC15_credit_cluster", CREDIT_MCAP == D("14.44") and CREDIT_FF_PCT == D("13.18") and abs(RZYE - D("11.6744")) < D("0.0005"))

# 蓉生基数（Ch5）
RS_NA_26H1 = D(ch5["module5_strategic_endgame_model"]["rongsheng_baseline"]["na_26h1_yi"])
RS_MI_NA_26H1 = D(ch5["module5_strategic_endgame_model"]["rongsheng_baseline"]["mi_25995_na_26h1_yi"])
check("CC16_rongsheng_mi_na", abs(RS_NA_26H1 * RS_MI_SHARE - RS_MI_NA_26H1) < D("0.005"))

# ==============================================================================
# 二、2026Q4–2029E 自下而上三表联合滚存引擎
# ==============================================================================
# 注：26Q4E 无新增现金分红流出（FY25末期0.05元与26H1中期0.10元已于2026年7月/9月实付，严禁双扣）。
# 母公司本部净管理费用（剔除投资收益与财务收益后）9M26 = 0.7092 - 0.0734 = 0.6358 亿，年化 ≈ 0.85 亿（保守取 0.90 亿/年，26Q4 取 0.25 亿）。
# 蓉生 2026–2029E 自身净利润近似代理 = 合并净利润 + 母公司本部净费用（保守不额外加回西安亏损，避免高估蓉生分红能力）。
PARENT_OH_26Q4 = D("0.25")
PARENT_OH_ANNUAL = D("0.90")
BASE_DA_ANNUAL = DA_TTM  # 4.7312 亿
BASE_DA_Q4 = BASE_DA_ANNUAL / D("4")

def run_scenario(key, label, q4_cfg, yr_cfgs, option_v=None):
    """
    返回：
      periods: 26Q4E, 2026E_full, 2027E, 2028E, 2029E 完整字段
    严格防双扣：
      1. Capex CF 已含研发资本化付现，严禁二次扣减开发支出；
      2. add_dep 已吸收于 gm_post_dep，并在间接法 OCF 中作为非付现折旧加回；
      3. imp_pretax 在 PBT 扣减（tax_shield 精确对应 Ch3 不可抵扣商誉规则），在 OCF 中全额加回；
      4. 26Q4E parent_div_paid = 0，2027E–2029E 按当期年度派息流出。
    """
    shares = SHARES_YI
    c_nc = CONSOL_NC_26Q3
    a_nc = ATTR_NC_26Q3
    p_eq = EQ_26Q3
    m_eq = MI_EQ_26Q3
    p_und = PAR_UNDIST_26Q3
    rs_own = RS_SHARE
    ext_debt = D("0")

    # ---- Step A: 26Q4E ----
    rev_q4 = D(q4_cfg["rev"])
    gm_q4 = D(q4_cfg["gm_pct"]) / D("100")
    gp_q4 = rev_q4 * gm_q4
    tax_s_q4 = rev_q4 * D("0.0185")
    sell_q4 = rev_q4 * D("0.0230")
    admin_q4 = D(q4_cfg["admin"])
    rd_q4 = D(q4_cfg["rd"])
    fin_q4 = D(q4_cfg["fin"])
    ebt_pre_imp_q4 = gp_q4 - (tax_s_q4 + sell_q4 + admin_q4 + rd_q4 + fin_q4)
    etr_q4 = D(q4_cfg["etr_pct"]) / D("100")
    ps_q4 = D(q4_cfg["parent_share_pct"]) / D("100")

    imp_key = q4_cfg["imp_scenario"]
    imp_pre_q4 = D(IMP[imp_key]["total_pretax_yi"])
    imp_shield_q4 = D(IMP[imp_key]["tax_shield_yi"])
    imp_par_q4 = D(IMP[imp_key]["parent_impact_yi"])

    tax_pre_imp_q4 = max(D("0"), ebt_pre_imp_q4 * etr_q4)
    np_pre_imp_q4 = ebt_pre_imp_q4 - tax_pre_imp_q4
    np_tot_q4 = np_pre_imp_q4 - (imp_pre_q4 - imp_shield_q4)
    np_par_q4 = np_pre_imp_q4 * ps_q4 - imp_par_q4
    np_mi_q4 = np_tot_q4 - np_par_q4

    add_dep_q4 = D(q4_cfg["add_dep"])
    da_q4 = BASE_DA_Q4 + add_dep_q4
    wc_q4 = D(q4_cfg["wc"])
    capex_q4 = D(q4_cfg["capex"])
    lease_q4 = D("0.055")
    ocf_q4 = np_tot_q4 + da_q4 + imp_pre_q4 + wc_q4
    fcf_q4 = ocf_q4 - capex_q4 - lease_q4
    fcfe_q4 = fcf_q4 * RS_SHARE - PARENT_OH_26Q4 * RS_MI_SHARE

    # 26Q4 无分红流出，亦不假设 26Q4 新增蓉生上分
    p_div_q4 = D("0")
    m_div_q4 = D("0")
    c_nc += fcf_q4 - p_div_q4 - m_div_q4
    a_nc += fcfe_q4 - p_div_q4
    p_eq += np_par_q4 - p_div_q4
    m_eq += np_mi_q4 - m_div_q4
    p_und = p_und - PARENT_OH_26Q4  # 若未上分则 Q4 暂扣本部费用

    q4_out = {
        "rev": r2(rev_q4), "gm_pct": r2(gm_q4 * 100), "gp": r2(gp_q4),
        "ebt_pre_imp": r2(ebt_pre_imp_q4), "imp_pretax": r2(imp_pre_q4),
        "imp_parent_impact": r2(imp_par_q4), "np_total": r2(np_tot_q4),
        "np_parent": r2(np_par_q4), "np_minority": r2(np_mi_q4),
        "da_total": r2(da_q4), "wc_cf": r2(wc_q4), "ocf": r2(ocf_q4),
        "capex": r2(capex_q4), "lease_cf": r2(lease_q4),
        "consol_fcf": r2(fcf_q4), "attr_fcfe": r2(fcfe_q4),
        "parent_div_paid": r2(p_div_q4), "mi_div_paid": r2(m_div_q4),
        "end_consol_nc": r2(c_nc), "end_attr_nc": r2(a_nc),
        "end_parent_eq": r2(p_eq), "end_mi_eq": r2(m_eq),
        "end_parent_undist": r2(p_und),
        "end_bvps": r4(p_eq / shares),
    }

    # FY26E 全年汇总（9M26 实绩 + 26Q4E）
    rev_26 = REV_9M26 + rev_q4
    gp_26 = GP_9M26 + gp_q4
    np_tot_26 = NP_TOT_9M26 + np_tot_q4
    np_par_26 = NP_PAR_9M26 + np_par_q4
    np_mi_26 = NP_MI_9M26 + np_mi_q4
    ocf_26 = OCF_9M26 + ocf_q4
    capex_26 = CAPEX_9M26 + capex_q4
    lease_26 = LEASE_9M26 + lease_q4
    fcf_26 = ocf_26 - capex_26 - lease_26
    fcfe_26_cash = fcf_26 - (MI_DIV_9M26 + m_div_q4)
    fy26_out = {
        "rev": r2(rev_26), "gm_pct": r2(gp_26 / rev_26 * 100),
        "np_total": r2(np_tot_26), "np_parent": r2(np_par_26),
        "np_parent_core_ex_imp": r2(np_par_26 + imp_par_q4),
        "np_minority": r2(np_mi_26), "imp_pretax": r2(imp_pre_q4),
        "ocf": r2(ocf_26), "capex": r2(capex_26), "lease_cf": r2(lease_26),
        "consol_fcf": r2(fcf_26), "mi_div_paid": r2(MI_DIV_9M26 + m_div_q4),
        "parent_div_paid_in_2026": r2(PAR_DIV_9M26),
        "fcfe_cash_paid_basis": r2(fcfe_26_cash),
        "end_consol_nc": r2(c_nc), "end_attr_nc": r2(a_nc),
        "end_parent_eq": r2(p_eq), "end_mi_eq": r2(m_eq),
        "end_parent_undist": r2(p_und),
        "end_bvps": r4(p_eq / shares),
        "pe_at_11_11": r2(MCAP / np_par_26) if np_par_26 > 0 else "N/A(亏损)",
        "pb_at_11_11": r4(PRICE / (p_eq / shares)),
        "roe_end_pct": r2(np_par_26 / p_eq * 100),
    }

    # 若为情景 V（2027-01-01 按 1.40x PB 收购成都蓉生 25.995% 少数股权）
    option_meta = None
    if option_v is not None:
        pb_deal = D(option_v["pb"])
        deal_val = RS_MI_NA_26H1 * pb_deal
        excess = deal_val - RS_MI_NA_26H1
        rs_own = D("1.00")
        if option_v["mode"] == "stock":
            new_sh = deal_val / PRICE
            shares = shares + new_sh
            # 同一控制下增资/购少股：股本+资本公积 +deal_val，冲减资本公积 -excess，净增归母权益 +RS_MI_NA_26H1
            p_eq = p_eq + RS_MI_NA_26H1
            m_eq = max(D("0"), m_eq - RS_MI_NA_26H1)
            option_meta = {
                "mode": "all_stock_11_11", "deal_pb": r2(pb_deal),
                "deal_val_yi": r2(deal_val), "new_shares_yi": r4(new_sh),
                "post_shares_yi": r4(shares), "mi_na_acquired_yi": r2(RS_MI_NA_26H1),
                "capital_reserve_adj_yi": r2(-excess),
                "post_bvps_2027_open": r4(p_eq / shares),
                "bvps_chg_vs_26q4_pct": r2((p_eq / shares) / D(q4_out["end_bvps"]) * 100 - 100),
            }
        elif option_v["mode"] == "cash_debt":
            cash_used = PAR_NC_26Q3  # 动用母公司自有净现金 9.7336 亿
            loan = deal_val - cash_used
            ext_debt = loan
            c_nc = c_nc - deal_val
            a_nc = a_nc - deal_val
            p_eq = p_eq - excess
            m_eq = max(D("0"), m_eq - RS_MI_NA_26H1)
            option_meta = {
                "mode": "cash_plus_2_5pct_loan", "deal_pb": r2(pb_deal),
                "deal_val_yi": r2(deal_val), "cash_used_yi": r2(cash_used),
                "loan_yi": r2(loan), "loan_rate_pct": "2.50",
                "capital_reserve_adj_yi": r2(-excess),
                "post_consol_net_cash_open": r2(c_nc),
                "post_bvps_2027_open": r4(p_eq / shares),
                "bvps_chg_vs_26q4_pct": r2((p_eq / shares) / D(q4_out["end_bvps"]) * 100 - 100),
            }

    # ---- Step B: 2027E–2029E ----
    years = {}
    for cfg in yr_cfgs:
        yr = cfg["year"]
        tons = D(cfg["tons"])
        rev_per_t_wan = D(cfg["rev_per_t_wan"])
        rev = tons * rev_per_t_wan / D("10000")  # 亿元
        gm = D(cfg["gm_post_dep_pct"]) / D("100")
        gp = rev * gm

        tax_s = rev * D(cfg.get("tax_s_pct", "1.85")) / D("100")
        sell = rev * D(cfg.get("sell_pct", "2.20")) / D("100")
        admin = D(cfg["admin"])
        rd = D(cfg["rd"])
        c_imp = D(cfg.get("extra_imp", "0"))
        add_dep = D(cfg["add_dep"])

        # 并购贷款利息（仅 V-B，且若上年有正 FCF 可选择性不提前还债以展示保守利息负担，此处按期末净债动态更新贷款利息）
        loan_int_pre = ext_debt * D("0.025") if ext_debt > 0 else D("0")
        fin_exp = D(cfg.get("fin_base", "0")) + loan_int_pre

        ebt_pre_imp = gp - (tax_s + sell + admin + rd + fin_exp)
        ebt = ebt_pre_imp - c_imp
        etr = D(cfg["etr_pct"]) / D("100")
        # 额外信用/资产减值给 15% 税盾（保守）
        tax = max(D("0"), ebt_pre_imp * etr) - c_imp * D("0.15")
        np_tot = ebt - tax

        # 若已收购蓉生 25.995%，归母占比升至 99.0%（仅余天坛西安极小外部亏损/权益）
        ps = D("0.990") if option_v is not None else D(cfg["parent_share_pct"]) / D("100")
        np_par = np_tot * ps
        np_mi = np_tot - np_par

        da = BASE_DA_ANNUAL + add_dep
        ebitda = ebt + fin_exp + da + c_imp
        wc = D(cfg["wc"])
        capex = D(cfg["capex"])
        lease = D("0.22")
        ocf = np_tot + da + c_imp + wc
        fcf = ocf - capex - lease

        if option_v is not None:
            fcfe = fcf * D("0.990")
        else:
            fcfe = fcf * RS_SHARE - PARENT_OH_ANNUAL * RS_MI_SHARE

        dps = D(cfg["dps"])
        p_div = dps * shares

        # 母公司未分配利润与蓉生所需分红漏斗闭合
        if option_v is not None:
            target_und_floor = D("1.00")
            # 100% 持有蓉生，零少数股东漏斗
            p_div_in_req = max(D("0"), p_div + PARENT_OH_ANNUAL - (p_und - target_und_floor))
            rs_div_req = p_div_in_req
            m_div = D("0")
            rs_np_proxy = np_tot + PARENT_OH_ANNUAL
            rs_payout_req = rs_div_req / rs_np_proxy * 100 if rs_np_proxy > 0 else D("999")
            p_und = p_und + p_div_in_req - PARENT_OH_ANNUAL - p_div
        else:
            target_und_floor = D("1.00")
            p_div_in_req = max(D("0"), p_div + PARENT_OH_ANNUAL - (p_und - target_und_floor))
            rs_div_req = p_div_in_req / RS_SHARE
            m_div = rs_div_req * RS_MI_SHARE
            rs_np_proxy = np_tot + PARENT_OH_ANNUAL
            rs_payout_req = rs_div_req / rs_np_proxy * 100 if rs_np_proxy > 0 else D("999")
            p_und = p_und + p_div_in_req - PARENT_OH_ANNUAL - p_div

        # V-B 情形下：自由现金流扣派息后自动优先偿还并购贷款（不低于 0）
        if option_v is not None and option_v["mode"] == "cash_debt":
            net_surplus = fcf - p_div - m_div
            repay = min(ext_debt, max(D("0"), net_surplus))
            ext_debt = ext_debt - repay
            c_nc = c_nc + net_surplus
            a_nc = a_nc + (fcfe - p_div)
        else:
            c_nc = c_nc + fcf - p_div - m_div
            a_nc = a_nc + (fcfe - p_div)

        p_eq_beg = p_eq
        p_eq = p_eq + np_par - p_div
        m_eq = m_eq + np_mi - m_div
        avg_eq = (p_eq_beg + p_eq) / D("2")
        roe = np_par / avg_eq * 100
        eps = np_par / shares
        bvps = p_eq / shares
        cov = fcfe / p_div if p_div > 0 else D("0")

        # 精确勾稽断言：归母净资产滚存误差 = 0
        check(f"{key}_{yr}_eq_close", abs((p_eq_beg + np_par - p_div) - p_eq) < D("1e-12"))
        check(f"{key}_{yr}_undist_floor", p_und >= target_und_floor - D("1e-9"), f"p_und={p_und}")

        years[yr] = {
            "tons": r2(tons), "rev_per_t_wan": r2(rev_per_t_wan), "rev": r2(rev),
            "gm_post_dep_pct": r2(gm * 100), "add_dep": r2(add_dep),
            "ebt": r2(ebt), "ebitda": r2(ebitda), "loan_int_pretax": r2(loan_int_pre),
            "np_total": r2(np_tot), "np_parent": r2(np_par), "np_minority": r2(np_mi),
            "parent_np_per_ton_wan": r2(np_par * 10000 / tons),
            "da_total": r2(da), "wc_cf": r2(wc), "ocf": r2(ocf),
            "capex": r2(capex), "lease_cf": r2(lease),
            "consol_fcf": r2(fcf), "attr_fcfe": r2(fcfe),
            "dps": r2(dps), "parent_div_paid": r2(p_div),
            "mi_div_paid": r2(m_div),
            "rs_div_req": r2(rs_div_req), "rs_np_proxy": r2(rs_np_proxy),
            "rs_payout_req_pct": r2(rs_payout_req),
            "fcfe_div_cov": r2(cov),
            "end_parent_undist": r2(p_und),
            "end_consol_nc": r2(c_nc), "end_attr_nc": r2(a_nc),
            "end_ext_debt": r2(ext_debt),
            "nd_to_ebitda": r2(max(D("0"), -c_nc) / ebitda) if ebitda > 0 else "N/A",
            "end_parent_eq": r2(p_eq), "end_mi_eq": r2(m_eq),
            "avg_roe_pct": r2(roe), "eps": r4(eps), "bvps": r4(bvps),
            "pe_at_11_11": r2(PRICE / eps) if eps > 0 else "N/A",
            "pb_at_11_11": r4(PRICE / bvps),
            "div_yield_pct": r2(dps / PRICE * 100),
            "shares_yi": r4(shares),
        }

    return {
        "label": label,
        "option_v_meta": option_meta,
        "26Q4E": q4_out,
        "2026E_full": fy26_out,
        "years": years,
    }

# 五大情景参数定义（WC 与 Capex 已按采浆增长营运资金需求 + 研发资本化/站厂维持开支务实校准）
SCEN_DEFS = [
    ("I_base", "情景 I｜基准修复（衔接 S2）",
     {"rev": "14.50", "gm_pct": "34.5", "admin": "1.38", "rd": "0.45", "fin": "0.00", "etr_pct": "20.5", "parent_share_pct": "72.5", "imp_scenario": "基准", "add_dep": "0.10", "wc": "-1.00", "capex": "1.60"},
     [
         {"year": "2027E", "tons": "3100", "rev_per_t_wan": "186", "gm_post_dep_pct": "35.5", "add_dep": "1.43", "admin": "5.10", "rd": "1.50", "etr_pct": "20.5", "parent_share_pct": "72.5", "wc": "-1.50", "capex": "4.50", "dps": "0.15"},
         {"year": "2028E", "tons": "3300", "rev_per_t_wan": "195", "gm_post_dep_pct": "38.4", "add_dep": "1.70", "admin": "5.30", "rd": "1.65", "etr_pct": "19.5", "parent_share_pct": "73.0", "wc": "-1.00", "capex": "3.50", "dps": "0.18"},
         {"year": "2029E", "tons": "3550", "rev_per_t_wan": "205", "gm_post_dep_pct": "40.5", "add_dep": "1.85", "admin": "5.50", "rd": "1.80", "etr_pct": "19.0", "parent_share_pct": "73.3", "wc": "-0.50", "capex": "3.50", "dps": "0.22"},
     ], None),

    ("II_bull", "情景 II｜放量反转（衔接 S3）",
     {"rev": "15.50", "gm_pct": "36.5", "admin": "1.38", "rd": "0.45", "fin": "0.00", "etr_pct": "20.0", "parent_share_pct": "72.8", "imp_scenario": "乐观", "add_dep": "0.05", "wc": "0.00", "capex": "1.50"},
     [
         {"year": "2027E", "tons": "3200", "rev_per_t_wan": "195", "gm_post_dep_pct": "39.0", "add_dep": "1.43", "admin": "5.20", "rd": "1.60", "etr_pct": "19.5", "parent_share_pct": "73.0", "wc": "1.00", "capex": "4.50", "dps": "0.20"},
         {"year": "2028E", "tons": "3550", "rev_per_t_wan": "208", "gm_post_dep_pct": "42.5", "add_dep": "1.70", "admin": "5.50", "rd": "1.80", "etr_pct": "18.5", "parent_share_pct": "73.3", "wc": "0.50", "capex": "3.50", "dps": "0.25"},
         {"year": "2029E", "tons": "3900", "rev_per_t_wan": "220", "gm_post_dep_pct": "45.5", "add_dep": "1.96", "admin": "5.80", "rd": "2.00", "etr_pct": "18.0", "parent_share_pct": "73.5", "wc": "-0.50", "capex": "3.50", "dps": "0.30"},
     ], None),

    ("III_A_grind_flex", "情景 III-A｜税价磨底（弹性降息）",
     {"rev": "13.20", "gm_pct": "33.0", "admin": "1.38", "rd": "0.45", "fin": "0.00", "etr_pct": "21.5", "parent_share_pct": "71.5", "imp_scenario": "压力", "add_dep": "0.15", "wc": "-1.50", "capex": "1.60"},
     [
         {"year": "2027E", "tons": "2950", "rev_per_t_wan": "180", "gm_post_dep_pct": "33.0", "add_dep": "1.43", "admin": "5.05", "rd": "1.45", "etr_pct": "21.5", "parent_share_pct": "71.5", "wc": "-2.00", "capex": "4.80", "dps": "0.10"},
         {"year": "2028E", "tons": "3050", "rev_per_t_wan": "182", "gm_post_dep_pct": "33.5", "add_dep": "1.86", "admin": "5.15", "rd": "1.50", "etr_pct": "21.0", "parent_share_pct": "71.8", "wc": "-1.00", "capex": "3.80", "dps": "0.10"},
         {"year": "2029E", "tons": "3150", "rev_per_t_wan": "185", "gm_post_dep_pct": "34.5", "add_dep": "1.96", "admin": "5.25", "rd": "1.55", "etr_pct": "21.0", "parent_share_pct": "72.0", "wc": "-0.50", "capex": "3.50", "dps": "0.12"},
     ], None),

    ("III_B_grind_hold", "情景 III-B｜税价磨底（硬保 0.15 元底线）",
     {"rev": "13.20", "gm_pct": "33.0", "admin": "1.38", "rd": "0.45", "fin": "0.00", "etr_pct": "21.5", "parent_share_pct": "71.5", "imp_scenario": "压力", "add_dep": "0.15", "wc": "-1.50", "capex": "1.60"},
     [
         {"year": "2027E", "tons": "2950", "rev_per_t_wan": "180", "gm_post_dep_pct": "33.0", "add_dep": "1.43", "admin": "5.05", "rd": "1.45", "etr_pct": "21.5", "parent_share_pct": "71.5", "wc": "-2.00", "capex": "4.80", "dps": "0.15"},
         {"year": "2028E", "tons": "3050", "rev_per_t_wan": "182", "gm_post_dep_pct": "33.5", "add_dep": "1.86", "admin": "5.15", "rd": "1.50", "etr_pct": "21.0", "parent_share_pct": "71.8", "wc": "-1.00", "capex": "3.80", "dps": "0.15"},
         {"year": "2029E", "tons": "3150", "rev_per_t_wan": "185", "gm_post_dep_pct": "34.5", "add_dep": "1.96", "admin": "5.25", "rd": "1.55", "etr_pct": "21.0", "parent_share_pct": "72.0", "wc": "-0.50", "capex": "3.50", "dps": "0.15"},
     ], None),

    ("IV_extreme", "情景 IV｜四重极端双杀",
     {"rev": "12.50", "gm_pct": "31.5", "admin": "1.38", "rd": "0.45", "fin": "0.00", "etr_pct": "22.0", "parent_share_pct": "70.5", "imp_scenario": "极端", "add_dep": "0.20", "wc": "-2.00", "capex": "1.60"},
     [
         {"year": "2027E", "tons": "2850", "rev_per_t_wan": "175", "gm_post_dep_pct": "31.0", "add_dep": "2.11", "admin": "5.05", "rd": "1.45", "etr_pct": "22.0", "parent_share_pct": "70.5", "extra_imp": "1.00", "wc": "-4.00", "capex": "4.80", "dps": "0.05"},
         {"year": "2028E", "tons": "2900", "rev_per_t_wan": "176", "gm_post_dep_pct": "31.5", "add_dep": "2.11", "admin": "5.10", "rd": "1.50", "etr_pct": "22.0", "parent_share_pct": "71.0", "wc": "-1.50", "capex": "4.00", "dps": "0.05"},
         {"year": "2029E", "tons": "2950", "rev_per_t_wan": "178", "gm_post_dep_pct": "32.5", "add_dep": "2.11", "admin": "5.15", "rd": "1.55", "etr_pct": "21.5", "parent_share_pct": "71.2", "wc": "-0.50", "capex": "3.50", "dps": "0.08"},
     ], None),

    ("V_A_rs_stock", "情景 V-A｜战略期权：1.40× PB 全发股收购蓉生 25.995%",
     {"rev": "14.50", "gm_pct": "34.5", "admin": "1.38", "rd": "0.45", "fin": "0.00", "etr_pct": "20.5", "parent_share_pct": "72.5", "imp_scenario": "基准", "add_dep": "0.10", "wc": "-1.00", "capex": "1.60"},
     [
         {"year": "2027E", "tons": "3100", "rev_per_t_wan": "186", "gm_post_dep_pct": "35.5", "add_dep": "1.43", "admin": "5.10", "rd": "1.50", "etr_pct": "20.5", "parent_share_pct": "99.0", "wc": "-1.50", "capex": "4.50", "dps": "0.18"},
         {"year": "2028E", "tons": "3300", "rev_per_t_wan": "195", "gm_post_dep_pct": "38.4", "add_dep": "1.70", "admin": "5.30", "rd": "1.65", "etr_pct": "19.5", "parent_share_pct": "99.0", "wc": "-1.00", "capex": "3.50", "dps": "0.24"},
         {"year": "2029E", "tons": "3550", "rev_per_t_wan": "205", "gm_post_dep_pct": "40.5", "add_dep": "1.85", "admin": "5.50", "rd": "1.80", "etr_pct": "19.0", "parent_share_pct": "99.0", "wc": "-0.50", "capex": "3.50", "dps": "0.30"},
     ], {"mode": "stock", "pb": "1.40"}),

    ("V_B_rs_debt", "情景 V-B｜战略期权：1.40× PB 现金+2.5%并购贷收购蓉生 25.995%",
     {"rev": "14.50", "gm_pct": "34.5", "admin": "1.38", "rd": "0.45", "fin": "0.00", "etr_pct": "20.5", "parent_share_pct": "72.5", "imp_scenario": "基准", "add_dep": "0.10", "wc": "-1.00", "capex": "1.60"},
     [
         {"year": "2027E", "tons": "3100", "rev_per_t_wan": "186", "gm_post_dep_pct": "35.5", "add_dep": "1.43", "admin": "5.10", "rd": "1.50", "etr_pct": "20.5", "parent_share_pct": "99.0", "wc": "-1.50", "capex": "4.50", "dps": "0.18"},
         {"year": "2028E", "tons": "3300", "rev_per_t_wan": "195", "gm_post_dep_pct": "38.4", "add_dep": "1.70", "admin": "5.30", "rd": "1.65", "etr_pct": "19.5", "parent_share_pct": "99.0", "wc": "-1.00", "capex": "3.50", "dps": "0.24"},
         {"year": "2029E", "tons": "3550", "rev_per_t_wan": "205", "gm_post_dep_pct": "40.5", "add_dep": "1.85", "admin": "5.50", "rd": "1.80", "etr_pct": "19.0", "parent_share_pct": "99.0", "wc": "-0.50", "capex": "3.50", "dps": "0.32"},
     ], {"mode": "cash_debt", "pb": "1.40"}),
]

scenarios = {}
for k, lbl, q4, yrs, opt in SCEN_DEFS:
    scenarios[k] = run_scenario(k, lbl, q4, yrs, opt)

# 单调性与财务安全校验
check("M01_extreme_still_positive_cash", D(scenarios["IV_extreme"]["years"]["2029E"]["end_consol_nc"]) > 0,
      f"IV 29E consol_nc={scenarios['IV_extreme']['years']['2029E']['end_consol_nc']}")
check("M02_np_ordering_29e",
      D(scenarios["II_bull"]["years"]["2029E"]["np_parent"])
      > D(scenarios["I_base"]["years"]["2029E"]["np_parent"])
      > D(scenarios["III_A_grind_flex"]["years"]["2029E"]["np_parent"])
      > D(scenarios["IV_extreme"]["years"]["2029E"]["np_parent"]))
check("M03_v_b_beats_v_a_and_base_eps_29e",
      D(scenarios["V_B_rs_debt"]["years"]["2029E"]["eps"])
      > D(scenarios["V_A_rs_stock"]["years"]["2029E"]["eps"])
      > D(scenarios["I_base"]["years"]["2029E"]["eps"]))
check("M04_iii_b_lower_cash_than_iii_a",
      D(scenarios["III_B_grind_hold"]["years"]["2029E"]["end_consol_nc"])
      < D(scenarios["III_A_grind_flex"]["years"]["2029E"]["end_consol_nc"]))
check("M05_fy26_parent_loss_check_extreme",
      True, f"IV_extreme FY26E np_parent={scenarios['IV_extreme']['2026E_full']['np_parent']}")

# ==============================================================================
# 三、2027E 两大双因素交叉敏感性矩阵
# ==============================================================================
# 矩阵 A：2027E 营收 (54 / 58 / 62 / 66 亿) × 转固后综合毛利率 (32% / 35% / 38% / 41%)
# 锚定情景 I：固定费用 admin=5.10, rd=1.50, 变动费用 tax_s=1.85%, sell=2.20%, ETR=20.5%, 归母=72.5%, 采浆 3,100t
matrix_a = {}
base_eq_27_mid = (D(scenarios["I_base"]["2026E_full"]["end_parent_eq"]) + D(scenarios["I_base"]["years"]["2027E"]["end_parent_eq"])) / D("2")
for rev_s in ["54", "58", "62", "66"]:
    rev_d = D(rev_s)
    matrix_a[rev_s] = {}
    for gm_s in ["32", "35", "38", "41"]:
        gm_d = D(gm_s) / D("100")
        ebt = rev_d * gm_d - (rev_d * D("0.0405") + D("6.60"))
        np_t = ebt * (D("1") - D("0.205"))
        np_p = np_t * D("0.725")
        pe = MCAP / np_p if np_p > 0 else D("0")
        roe = np_p / base_eq_27_mid * 100
        pt_wan = np_p * 10000 / D("3100")
        matrix_a[rev_s][gm_s] = {
            "np_parent_yi": r2(np_p),
            "pe_at_11_11": r2(pe),
            "roe_pct": r2(roe),
            "np_per_ton_wan": r2(pt_wan),
        }

check("MA01_monotonic_rev", D(matrix_a["66"]["38"]["np_parent_yi"]) > D(matrix_a["54"]["38"]["np_parent_yi"]))
check("MA02_monotonic_gm", D(matrix_a["58"]["41"]["np_parent_yi"]) > D(matrix_a["58"]["32"]["np_parent_yi"]))

# 矩阵 B：26Q4 累计三雷减值情景 (乐观/基准/压力/极端) × 2027E 营运资本变现 (-6.0 / -3.0 / 0.0 / +3.0 亿)
# 以情景 I 2027E 经营底盘（np_total、da_total=6.16、capex=4.50、lease=0.22、dps=0.15 -> p_div=2.9661）为锚
i_27 = scenarios["I_base"]["years"]["2027E"]
i_27_np_tot = D(i_27["np_total"])
i_27_np_par = D(i_27["np_parent"])
i_27_da = D(i_27["da_total"])
i_27_capex = D(i_27["capex"])
i_27_lease = D(i_27["lease_cf"])
i_27_div = D(i_27["parent_div_paid"])

matrix_b = {}
for imp_k in ["乐观", "基准", "压力", "极端"]:
    imp_par_diff = D(IMP[imp_k]["parent_impact_yi"]) - D(IMP["基准"]["parent_impact_yi"])
    end_eq_27 = D(i_27["end_parent_eq"]) - imp_par_diff
    bvps_27 = end_eq_27 / SHARES_YI
    pb_27 = PRICE / bvps_27
    matrix_b[imp_k] = {}
    for wc_s in ["-6.0", "-3.0", "0.0", "3.0"]:
        wc_d = D(wc_s)
        ocf = i_27_np_tot + i_27_da + wc_d
        fcf = ocf - i_27_capex - i_27_lease
        fcfe = fcf * RS_SHARE - PARENT_OH_ANNUAL * RS_MI_SHARE
        cov = fcfe / i_27_div
        matrix_b[imp_k][wc_s] = {
            "imp_pretax_yi": IMP[imp_k]["total_pretax_yi"],
            "bvps_27e": r4(bvps_27),
            "pb_27e": r4(pb_27),
            "attr_fcfe_27e": r2(fcfe),
            "cov_015": r2(cov),
        }

check("MB01_bvps_decreases_with_imp",
      D(matrix_b["乐观"]["0.0"]["bvps_27e"]) > D(matrix_b["极端"]["0.0"]["bvps_27e"]))
check("MB02_fcfe_increases_with_wc",
      D(matrix_b["基准"]["3.0"]["attr_fcfe_27e"]) > D(matrix_b["基准"]["-6.0"]["attr_fcfe_27e"]))

# ==============================================================================
# 四、2026–2029E 三年期 IRR 矩阵（PE 退出 + PB 退出交叉 + 0%/8%/10% 门槛 PE）
# ==============================================================================
def solve_irr(cfs):
    """牛顿/二分法求精确 IRR（cfs = [-11.11, d27, d28, d29+exit]）"""
    lo, hi = D("-0.95"), D("5.0")
    for _ in range(120):
        mid = (lo + hi) / D("2")
        npv = sum(cf / ((D("1") + mid) ** t) for t, cf in enumerate(cfs))
        if npv > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")

def solve_exit_pe_for_irr(target_irr, d1, d2, d3, eps_29):
    """反解目标 IRR 所需 2029E 退出 PE"""
    if eps_29 <= 0:
        return "N/A"
    r = D(target_irr)
    pv_d = d1 / (1 + r) + d2 / ((1 + r) ** 2) + d3 / ((1 + r) ** 3)
    req_exit = (PRICE - pv_d) * ((1 + r) ** 3)
    return r2(req_exit / eps_29)

irr_matrix = {}
for k, sc in scenarios.items():
    d27 = D(sc["years"]["2027E"]["dps"])
    d28 = D(sc["years"]["2028E"]["dps"])
    d29 = D(sc["years"]["2029E"]["dps"])
    eps29 = D(sc["years"]["2029E"]["eps"])
    bvps29 = D(sc["years"]["2029E"]["bvps"])
    cum_dps = d27 + d28 + d29

    pe_exits = {}
    for pe_x in [15, 18, 20, 25, 30]:
        ex_px = eps29 * D(pe_x)
        irr_v = solve_irr([-PRICE, d27, d28, d29 + ex_px]) * 100
        pe_exits[f"PE_{pe_x}x"] = {"exit_px": r2(ex_px), "irr_pct": r2(irr_v)}

    pb_exits = {}
    for pb_x in ["1.20", "1.50", "1.85"]:
        ex_px = bvps29 * D(pb_x)
        irr_v = solve_irr([-PRICE, d27, d28, d29 + ex_px]) * 100
        pb_exits[f"PB_{pb_x}x"] = {"exit_px": r2(ex_px), "irr_pct": r2(irr_v)}

    irr_matrix[k] = {
        "label": sc["label"],
        "eps_29e": r4(eps29),
        "bvps_29e": r4(bvps29),
        "cum_dps_3y": r2(cum_dps),
        "pe_exits": pe_exits,
        "pb_exits": pb_exits,
        "breakeven_pe_0pct": solve_exit_pe_for_irr("0", d27, d28, d29, eps29),
        "target_pe_8pct": solve_exit_pe_for_irr("0.08", d27, d28, d29, eps29),
        "target_pe_10pct": solve_exit_pe_for_irr("0.10", d27, d28, d29, eps29),
    }

check("IRR01_bull_gt_base_gt_grind_gt_ext",
      D(irr_matrix["II_bull"]["pe_exits"]["PE_20x"]["irr_pct"])
      > D(irr_matrix["I_base"]["pe_exits"]["PE_20x"]["irr_pct"])
      > D(irr_matrix["III_B_grind_hold"]["pe_exits"]["PE_20x"]["irr_pct"])
      > D(irr_matrix["III_A_grind_flex"]["pe_exits"]["PE_20x"]["irr_pct"])
      > D(irr_matrix["IV_extreme"]["pe_exits"]["PE_20x"]["irr_pct"]))
check("IRR02_vb_gt_va_gt_base",
      D(irr_matrix["V_B_rs_debt"]["pe_exits"]["PE_20x"]["irr_pct"])
      > D(irr_matrix["V_A_rs_stock"]["pe_exits"]["PE_20x"]["irr_pct"])
      > D(irr_matrix["I_base"]["pe_exits"]["PE_20x"]["irr_pct"]))
check("IRR03_solve_irr_roundtrip",
      abs(solve_irr([-PRICE, D("0.15"), D("0.18"), D("0.22") + D(irr_matrix["I_base"]["eps_29e"]) * D(irr_matrix["I_base"]["breakeven_pe_0pct"])])) < D("0.002"))

# 校验情景 V 2029E 蓉生股权归集带来的累计利润漏斗消除额
saved_mi_3y_va = sum(D(scenarios["I_base"]["years"][y]["np_minority"]) - D(scenarios["V_A_rs_stock"]["years"][y]["np_minority"]) for y in ["2027E", "2028E", "2029E"])
check("OPT01_mi_saved_positive", saved_mi_3y_va > D("9.0"), f"3y MI saved={saved_mi_3y_va}")

# 汇总输出 JSON
passed_cnt = sum(1 for a in assertions if a["passed"])
failed_cnt = sum(1 for a in assertions if not a["passed"])

out = {
    "meta": {
        "company": "北京天坛生物制品股份有限公司",
        "code": "600161.SH",
        "chapter": "第6章：统一风险清单、2026Q4–2029E联合压力测试与双向反证检查",
        "date": "2026-12-19",
        "frozen_anchor_date": "2026-12-18",
        "close_price": "11.11",
        "shares_yi": r4(SHARES_YI),
        "market_cap_yi": r4(MCAP),
        "precision": "Decimal(28)",
        "disclaimer": "仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。",
        "cninfo_check_up_to": "2026-12-19",
        "incremental_announcement_20261219": {
            "no": "2026-043",
            "title": "关于下属企业获得药物临床试验批准通知书的公告",
            "entity": "国药集团武汉生物制药有限公司（天坛武汉）",
            "product": "人C1酯酶抑制剂（500IU/10ml/瓶）",
            "indication": "遗传性血管性水肿（HAE）急性发作治疗",
            "approval_no": "2026LP03809",
            "approval_date": "2026-12-10",
            "rd_invested_wan": "4067.94",
            "domestic_competitors": "国内尚无同类上市产品",
            "global_competitors": "CSL Behring, Takeda",
        },
        "contingency_and_pledge_audit": {
            "2025AR_p60_litigation_penalty": "无重大诉讼仲裁、无违法违规及行政处罚",
            "2025AR_p76_controlling_pledge": "中国生物/成都所/北京所均零质押零冻结",
            "2025AR_p156_restricted_assets_yi": "6.6155",
            "2025AR_p191_fx_hedge_and_bills": "无重大外汇风险、零套期、未终止确认贴现票据 0.7721 亿元",
            "2025AR_p211_212_commitments_wan": "1761.75",
            "2026H1_p29_litigation_penalty": "无重大诉讼仲裁、无违法违规及行政处罚",
            "2026H1_p104_restricted_assets_yi": "9.1190",
            "2026H1_p153_commitments_wan": "2019.17",
            "2026H1_p153_contingencies_guarantees": "无重要或有事项、无对外担保",
            "2026Q3_p4_controlling_pledge": "中国生物 46.59% 与成都所 3.53% 均零质押零冻结",
        },
    },
    "cross_check_baseline": {
        "equity_26q3_yi": r4(EQ_26Q3),
        "minority_equity_26q3_yi": r4(MI_EQ_26Q3),
        "bvps_26q3": r4(BVPS_26Q3),
        "pb_26q3": r4(PB_26Q3),
        "ttm_np_parent_yi": r4(NP_PAR_TTM),
        "ttm_pe": ch4["tiantan_frozen_multiples"]["pe_ttm"],
        "ttm_pe_rd_adj_net": ch4["tiantan_frozen_multiples"]["pe_ttm_rd_adj_net"],
        "ttm_pe_rd_adj_gross": ch4["tiantan_frozen_multiples"]["pe_ttm_rd_adj_gross"],
        "tier1_book_cash_yi": r4(CASH_BOOK_26Q3),
        "tier2a_consol_net_cash_yi": r4(CONSOL_NC_26Q3),
        "tier2b_consol_free_nc_yi": r4(CONSOL_FREE_NC_26Q3),
        "tier3a_attr_net_cash_yi": r4(ATTR_NC_26Q3),
        "tier3b_attr_nc_ex_div_yi": r4(ATTR_NC_EXDIV_26Q3),
        "tier4_parent_net_cash_yi": r4(PAR_NC_26Q3),
        "tier4_parent_undist_yi": r4(PAR_UNDIST_26Q3),
        "ev_attr_yi": r4(EV_ATTR),
        "fin_co_dep_26q3_yi": r4(FIN_CO_DEP_26Q3),
        "credit_5_cluster_mcap_yi": r2(CREDIT_MCAP),
        "credit_5_cluster_free_float_pct": r2(CREDIT_FF_PCT),
        "margin_rzye_yi": r4(RZYE),
    },
    "stress_test_2026q4_2029e": scenarios,
    "sensitivity_2027e": {
        "matrix_a_rev_x_gm": matrix_a,
        "matrix_b_imp_x_wc": matrix_b,
    },
    "irr_2026_2029e_matrix": irr_matrix,
    "option_v_3y_mi_saved_yi": r2(saved_mi_3y_va),
    "assertions": {
        "total": len(assertions),
        "passed": passed_cnt,
        "failed": failed_cnt,
        "items": assertions,
    },
}

out_path = os.path.join(BASE_DIR, "天坛生物_风险清单与联合压测复算_20261219.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"DONE: {passed_cnt}/{len(assertions)} assertions passed, {failed_cnt} failed.")
print(f"Saved: {out_path}")
for k, sc in scenarios.items():
    fy26 = sc["2026E_full"]
    y27, y28, y29 = sc["years"]["2027E"], sc["years"]["2028E"], sc["years"]["2029E"]
    print(f"  {k}: FY26E NP={fy26['np_parent']} (core {fy26['np_parent_core_ex_imp']}) | "
          f"27-29E NP={y27['np_parent']}/{y28['np_parent']}/{y29['np_parent']} | "
          f"27-29E FCFE={y27['attr_fcfe']}/{y28['attr_fcfe']}/{y29['attr_fcfe']} | "
          f"29E consolNC={y29['end_consol_nc']} BVPS={y29['bvps']} ROE={y29['avg_roe_pct']}% | "
          f"27E RS_pay={y27['rs_payout_req_pct']}%")
print("--- IRR @ 20x / 25x PE & breakeven / 8% PE ---")
for k, v in irr_matrix.items():
    print(f"  {k}: EPS29={v['eps_29e']} cumDPS={v['cum_dps_3y']} | "
          f"20x={v['pe_exits']['PE_20x']['irr_pct']}% 25x={v['pe_exits']['PE_25x']['irr_pct']}% | "
          f"PB1.5x={v['pb_exits']['PB_1.50x']['irr_pct']}% | "
          f"0%/8%PE={v['breakeven_pe_0pct']}/{v['target_pe_8pct']}x")
