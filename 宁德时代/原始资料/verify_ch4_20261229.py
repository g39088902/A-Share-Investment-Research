"""
宁德时代（300750.SZ / 03750.HK）第4章《估值体系、A/H -18.03% 倒挂解构、防双计 SOTP 与全球动储龙头横比》
全量高精度（Decimal 28位）独立复算与核验脚本
基准日：2026-12-28 收盘
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28


def D(val):
    return Decimal(str(val))


def Q2(val):
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def Q3(val):
    return val.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)


def Q4(val):
    return val.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def pct_rank_le(series, val):
    return D(sum(1 for x in series if x <= val)) / D(len(series)) * D("100")


def median_dec(vals):
    s = sorted(vals)
    n = len(s)
    if n % 2 == 1:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / D("2")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    with open(os.path.join(base_dir, "宁德时代_立项复算_20261229.json"), "r", encoding="utf-8") as f:
        setup = json.load(f)
    with open(os.path.join(base_dir, "宁德时代_第一章动储格局产能与毛利剪刀差复算_20261229.json"), "r", encoding="utf-8") as f:
        ch1 = json.load(f)
    with open(os.path.join(base_dir, "宁德时代_第二章技术路线极限制造与四大梦想期权复算_20261229.json"), "r", encoding="utf-8") as f:
        ch2 = json.load(f)
    with open(os.path.join(base_dir, "宁德时代_第三章财务法务现金流塌方与真FCFE复算_20261229.json"), "r", encoding="utf-8") as f:
        ch3 = json.load(f)
    with open(os.path.join(base_dir, "peers_and_history_20261228.json"), "r", encoding="utf-8") as f:
        ph = json.load(f)

    checks = []

    def check_eq(name, actual, expected, tol="0.01"):
        diff = abs(D(actual) - D(expected))
        ok = diff <= D(tol)
        checks.append({
            "name": name,
            "ok": ok,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
            "tol": str(tol),
        })
        if not ok:
            print(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff} > tol={tol}")

    def check_true(name, cond, detail=""):
        checks.append({"name": name, "ok": bool(cond), "detail": detail})
        if not cond:
            print(f"[FAIL] {name}: {detail}")

    # =========================================================================
    # 0. 继承统一基准锚点（与立项、第1-3章 100% 一致）
    # =========================================================================
    a_close = D(setup["market_and_fx"]["a_close_cny"])
    h_close_hkd = D(setup["market_and_fx"]["h_close_hkd"])
    fx_hkd = D(setup["market_and_fx"]["fx_hkd_cny"])
    fx_usd = D(setup["market_and_fx"]["fx_usd_cny"])
    fx_eur = D(setup["market_and_fx"]["fx_eur_cny"])
    fx_100jpy = D(ph["meta"]["fx_to_cny_1228"]["100JPY"])
    fx_krw_per_cny = D(ph["meta"]["fx_to_cny_1228"]["KRW_per_CNY"])
    h_close_cny = Q4(h_close_hkd * fx_hkd)

    sh_a = D(setup["shares_and_mv"]["sh_a_end"])
    sh_h = D(setup["shares_and_mv"]["sh_h_end"])
    sh_tot = D(setup["shares_and_mv"]["sh_total_end"])
    sh_eff = D(setup["shares_and_mv"]["sh_eff_end"])
    treasury = D(setup["shares_and_mv"]["treasury_261223"])

    mv_all_a = D(setup["shares_and_mv"]["mv_all_a_100m"])
    mv_hybrid = D(setup["shares_and_mv"]["mv_hybrid_100m"])
    mv_all_h = D(setup["shares_and_mv"]["mv_all_h_cny_100m"])
    mv_all_a_eff = D(setup["shares_and_mv"]["mv_all_a_eff_100m"])

    check_eq("继承A股收盘价", a_close, "208.880", "0")
    check_eq("继承H股折算人民币价", h_close_cny, setup["market_and_fx"]["h_close_cny"], "0.0001")
    check_eq("继承全A总市值(亿元)", Q2(sh_tot * a_close / D("1e8")), mv_all_a, "0.01")
    check_eq("继承全H总市值(亿元)", Q2(sh_tot * h_close_cny / D("1e8")), mv_all_h, "0.01")
    check_eq("继承A/H总股本校验", sh_a + sh_h, sh_tot, "0")
    check_eq("继承有效股本校验", sh_tot - treasury, sh_eff, "0")

    ttm_is = setup["income_statement_100m"]["TTM"]
    bs = setup["balance_sheet_tiers_100m"]
    eq_p_26q3 = D("3868.80990")
    mi_eq_26q3 = D("363.35776")
    tot_eq_26q3 = D("4232.16766")
    check_eq("26Q3归母+少数=总权益", eq_p_26q3 + mi_eq_26q3, tot_eq_26q3, "0.0001")

    net_cash_t1 = D(bs["net_cash_t1"])
    net_cash_t2 = D(bs["net_cash_t2"])
    net_cash_t3a = D(bs["net_cash_t3a"])
    net_cash_t3b = D(bs["net_cash_t3b"])

    fcfe_ttm = ch3["module_e_true_fcfe"]["ttm"]
    fcfe_total_true = D(fcfe_ttm["total_true_fcfe"])   # 530.07
    fcfe_pure_ind = D(fcfe_ttm["ind_true_fcfe"])         # 366.52
    fcfe_maint_owner = D(fcfe_ttm["maint_owner_fcfe"])   # 593.98
    check_eq("继承Ch3广义真FCFE", fcfe_total_true, "530.07", "0")
    check_eq("继承Ch3纯实业FCFE", fcfe_pure_ind, "366.52", "0")
    check_eq("继承Ch3维持性业主FCFE", fcfe_maint_owner, "593.98", "0")

    # =========================================================================
    # Module A: 8.5年历史估值分位 & A/H -18.03% 倒挂四维微观结构解构
    # =========================================================================
    mh = ph["catl_monthly_history"]["series"]
    pes_hist = [D(r["pe_ttm"]) for r in mh]
    pbs_hist = [D(r["pb"]) for r in mh]
    mvs_hist = [D(r["mv_100m"]) for r in mh]

    pe_cur = D(mh[-1]["pe_ttm"])
    pb_cur = D(mh[-1]["pb"])
    pe_pct = Q2(pct_rank_le(pes_hist, pe_cur))
    pb_pct = Q2(pct_rank_le(pbs_hist, pb_cur))
    pe_med = Q2(median_dec(pes_hist))
    pb_med = Q2(median_dec(pbs_hist))
    pe_min_row = min(mh, key=lambda r: D(r["pe_ttm"]))
    pe_max_row = max(mh, key=lambda r: D(r["pe_ttm"]))
    pb_min_row = min(mh, key=lambda r: D(r["pb"]))
    pb_max_row = max(mh, key=lambda r: D(r["pb"]))
    mv_max_row = max(mh, key=lambda r: D(r["mv_100m"]))

    check_eq("历史月度样本数", D(len(mh)), D("103"), "0")
    check_eq("当前A股PE-TTM分位数(%)", pe_pct, "1.94", "0.05")
    check_eq("当前A股PB分位数(%)", pb_pct, "1.94", "0.05")
    check_eq("8.5年PE-TTM中位数", pe_med, "35.31", "0.01")
    check_eq("8.5年PB中位数", pb_med, "5.42", "0.01")

    dah = ph["catl_daily_ah"]["series"]
    ah_vals = [D(r["ah_pct"]) for r in dah]
    disc_days = sum(1 for x in ah_vals if x < 0)
    ah_mean = Q2(sum(ah_vals) / D(len(ah_vals)))
    ah_med = Q2(median_dec(ah_vals))
    ah_min_row = min(dah, key=lambda r: D(r["ah_pct"]))
    ah_max_row = max(dah, key=lambda r: D(r["ah_pct"]))
    h_peak_row = max(dah, key=lambda r: D(r["h_hkd"]))

    check_eq("H股上市以来交易日重叠天数", D(len(dah)), D("384"), "0")
    check_eq("A对H倒挂(折价)天数", D(disc_days), D("384"), "0")
    check_eq("A/H溢价率均值(%)", ah_mean, "-23.42", "0.02")
    check_eq("A/H溢价率中位数(%)", ah_med, "-23.24", "0.02")

    # 2025-05-20 H股配发结果与 2026-04-30 配售微观流动性
    ipo = ph["catl_h_microstructure_and_non_op"]["ipo_20250520"]
    placing = ph["catl_h_microstructure_and_non_op"]["placing_20260430"]
    ipo_free_float_post_gs = D(ipo["post_greenshoe_shares"]) - D(ipo["cornerstone_shares"])
    ipo_free_float_pct_tot = Q2(ipo_free_float_post_gs / D("4560000000") * D("100"))
    h_over_a_pct = Q2((h_close_cny / a_close - D("1")) * D("100"))
    a_disc_pct = Q2((a_close / h_close_cny - D("1")) * D("100"))
    check_eq("A对H折价率(%)", a_disc_pct, "-18.03", "0.01")
    check_eq("H对A溢价率(%)", h_over_a_pct, "21.99", "0.01")
    check_eq("H股IPO绿鞋后非基石流通股数", ipo_free_float_post_gs, D("78459900"), "0")
    check_eq("H股配售后占总股本比例(%)", Q2(D(placing["h_shares_post"]) / sh_tot * D("100")), D("4.72"), "0.01")

    # 四类投资者税后股息率 & 等效资金成本对比（基于 TTM DPS = 8.368 CNY）
    dps_ttm = D(setup["valuation"]["dps_ttm"])
    channels = []
    chan_defs = [
        ("A股个人/公募(持股>1年,0%税)", a_close, D("0.00")),
        ("A股个人(持股1个月~1年,10%税)", a_close, D("0.10")),
        ("A股个人(持股<=1个月,20%税)", a_close, D("0.20")),
        ("A股境内机构/居民企业(0%税)", a_close, D("0.00")),
        ("外资机构持H股(10%企业预提税)", h_close_cny, D("0.10")),
        ("港股通个人/内资非豁免持H股(20%红利税)", h_close_cny, D("0.20")),
    ]
    for label, cost_cny, tax_r in chan_defs:
        after_tax_dps = Q4(dps_ttm * (D("1") - tax_r))
        dy_pct = Q2(after_tax_dps / cost_cny * D("100"))
        cost_premium_vs_a_pct = Q2((cost_cny / a_close - D("1")) * D("100"))
        # 为取得与A股免税投资者相同的1元税后分红，需投入的边际资金倍比
        capital_ratio_vs_a0 = Q3((cost_cny / a_close) / (D("1") - tax_r))
        channels.append({
            "channel": label,
            "cost_cny": str(Q2(cost_cny)),
            "div_tax_pct": str(Q2(tax_r * D("100"))),
            "after_tax_dps_cny": str(after_tax_dps),
            "after_tax_dy_pct": str(dy_pct),
            "price_premium_vs_a_pct": str(cost_premium_vs_a_pct),
            "capital_multiple_for_same_after_tax_div": str(capital_ratio_vs_a0),
        })
    check_eq("A股免税TTM股息率(%)", channels[0]["after_tax_dy_pct"], "4.01", "0.01")
    check_eq("港股通20%税后H股TTM股息率(%)", channels[5]["after_tax_dy_pct"], "2.63", "0.01")
    check_eq("A股免税与港股通H股税后息差(pp)", D(channels[0]["after_tax_dy_pct"]) - D(channels[5]["after_tax_dy_pct"]), "1.38", "0.01")
    check_eq("港股通买H股获取等额税后分红的等效资金门槛(倍于A股)", channels[5]["capital_multiple_for_same_after_tax_div"], "1.525", "0.005")

    module_a = {
        "history_103m": {
            "count": len(mh),
            "pe_cur": str(pe_cur),
            "pe_pct_rank": str(pe_pct),
            "pe_min": pe_min_row,
            "pe_median": str(pe_med),
            "pe_max": pe_max_row,
            "pb_cur": str(pb_cur),
            "pb_pct_rank": str(pb_pct),
            "pb_min": pb_min_row,
            "pb_median": str(pb_med),
            "pb_max": pb_max_row,
            "mv_max_month": mv_max_row,
        },
        "daily_ah_384d": {
            "count": len(dah),
            "discount_days": disc_days,
            "mean_ah_pct": str(ah_mean),
            "median_ah_pct": str(ah_med),
            "deepest_discount": ah_min_row,
            "narrowest_discount": ah_max_row,
            "h_closing_peak": h_peak_row,
            "milestones": ph["catl_daily_ah"]["milestones"],
            "cur_ah_pct": str(a_disc_pct),
            "cur_h_over_a_pct": str(h_over_a_pct),
        },
        "h_float_and_channels": {
            "ipo_free_float_post_greenshoe_shares": str(ipo_free_float_post_gs),
            "ipo_free_float_pct_of_total": str(ipo_free_float_pct_tot),
            "channels_4tier": channels,
        },
    }

    # =========================================================================
    # Module B: 防双计利润剥离 & 母公司 vs 合并口径分离的 3 层基准 SOTP + 独立期权层
    # =========================================================================
    pbt_ttm = D(ttm_is["pbt"])
    itax_ttm = D(ttm_is["itax"])
    np_ttm = D(ttm_is["np"])
    np_p_ttm = D(ttm_is["np_p"])
    np_k_ttm = D(ttm_is["np_k"])
    mi_np_ttm = D(ttm_is["mi"])

    assoc_inc = D(ttm_is["assoc_inc"])         # 108.45 (权益法税后口径)
    tot_inv_inc = D(ttm_is["inv_inc"])         # 117.99
    other_inv_inc = tot_inv_inc - assoc_inc    # 9.54
    fv_chg = D(ttm_is["fv"])                   # 25.85
    int_inc = D(ttm_is["int_inc"])             # 99.46
    int_exp = D(ttm_is["int_exp"])             # 30.79
    net_int_inc = int_inc - int_exp            # 68.67
    other_inc = D(ttm_is["other_inc"])         # 92.95

    etr = itax_ttm / pbt_ttm                   # 14.433459%
    after_tax_mult = D("1") - etr

    # 剥离净收益（税后）
    strip_assoc = assoc_inc                    # 108.45
    strip_other_inv_fv_pt = other_inv_inc + fv_chg  # 35.39
    strip_other_inv_fv_at = Q2(strip_other_inv_fv_pt * after_tax_mult)
    strip_net_int_at = Q2(net_int_inc * after_tax_mult)
    strip_other_inc_at = Q2(other_inc * after_tax_mult)

    # 核心制造营业净利润（中性：保留正常经营属性中的退税等其他收益，完全剔除联营+理财/公允+净利息）
    core_np_neutral = Q2(np_p_ttm - strip_assoc - strip_other_inv_fv_at - strip_net_int_at)
    # 严苛口径：再将92.95亿税前其他收益(政府补助/即征即退等)全额剥离
    core_np_strict = Q2(core_np_neutral - strip_other_inc_at)
    # 极保守：以扣非归母787.64亿起点，仅剥离非经营利息净收入58.76 + 联营投资108.45 (因扣非已剔除大部分公允/非经常理财与非经常补助，做辅助对照)
    # 注意按CAS 扣非口径不剔除正常联营收益与货币资金利息收入，故用归母876.97亿精确全剥离为主线，并单列10年折旧还原口径
    dep_adj_ni = D(ch2["module_b_depreciation_and_yield"]["norm_10y_hidden_ni_26h1_ann_100m"])  # 67.32
    core_np_dep10y = Q2(core_np_neutral + dep_adj_ni)

    check_eq("TTM有效税率(%)", Q2(etr * D("100")), "14.43", "0.01")
    check_eq("剔除其他投资+公允变动(税前)", strip_other_inv_fv_pt, "35.39", "0.01")
    check_eq("剔除其他投资+公允变动(税后)", strip_other_inv_fv_at, "30.28", "0.02")
    check_eq("剔除自由现金净利息收入(税后)", strip_net_int_at, "58.76", "0.02")
    check_eq("核心制造经营净利润(中性)", core_np_neutral, "679.48", "0.05")
    check_eq("核心制造经营净利润(极严苛再剔全部其他收益)", core_np_strict, "599.95", "0.05")
    check_eq("核心制造经营净利润(还原10年同行折旧)", core_np_dep10y, "746.80", "0.05")

    # 合并口径 EBITDA 剥离（解决 EV vs EBITDA 口径匹配）
    da_26h1_ann = D(fcfe_ttm["da_26h1_ann"])   # 316.79
    ebitda_26h1_ann = D(setup["cashflow_100m"]["ebitda_26h1_ann"])  # 1459.97
    ebitda_fy25 = D(setup["cashflow_100m"]["ebitda_fy25"])          # 1191.97
    ebitda_ttm_tot = Q2(pbt_ttm + int_exp + da_26h1_ann)            # 1446.00
    # 合并 EBITDA 中含 投资收益117.99 + 公允变动25.85 + 利息收入99.46 = 243.30 亿非核心金融/股权收益
    non_op_ebitda = tot_inv_inc + fv_chg + int_inc
    core_ebitda_ttm = Q2(ebitda_ttm_tot - non_op_ebitda)
    core_ebitda_strict = Q2(core_ebitda_ttm - other_inc)

    check_eq("TTM全口径EBITDA代理(PBT+IntExp+DA)", ebitda_ttm_tot, "1446.00", "0.01")
    check_eq("TTM剥离金融与股权后核心EBITDA", core_ebitda_ttm, "1202.70", "0.01")
    check_eq("TTM极严苛核心EBITDA(再剔其他收益)", core_ebitda_strict, "1109.75", "0.01")

    # 非经营长期股权及金融资产价值（26Q3账面 978.14 亿元）
    non_op = ph["catl_h_microstructure_and_non_op"]["non_op_investments_26q3_yuan_k"]
    lte_26q3 = Q2(D(non_op["long_term_equity_inv"]) / D("100000"))          # 728.41
    oei_26q3 = Q2(D(non_op["other_equity_instruments"]) / D("100000"))      # 131.49
    onfa_26q3 = Q2(D(non_op["other_noncurrent_fin_assets"]) / D("100000"))  # 118.25
    non_op_book_tot = Q2((D(non_op["long_term_equity_inv"]) + D(non_op["other_equity_instruments"]) + D(non_op["other_noncurrent_fin_assets"])) / D("100000"))
    check_eq("26Q3非经营性长期股权及金融资产账面总额(亿元)", non_op_book_tot, "978.14", "0.01")

    # 洛阳钼业重估 Anchor 测算
    cmoc = non_op["cmoc_anchor_26q3"]
    cmoc_sh = D(cmoc["shares_held"])
    cmoc_a_mtm = Q2(cmoc_sh * D(cmoc["a_close_1228_cny"]) / D("1e8"))
    cmoc_h_mtm = Q2(cmoc_sh * D(cmoc["h_close_1228_hkd"]) * fx_hkd / D("1e8"))
    listed_assoc_book_26h1 = Q2(D(non_op["notes_26h1_yuan_k"]["lte_listed_assoc_26h1"]) / D("100000"))  # 509.61
    # 若26H1全部上市联营账面509.61亿全数作为洛钼账面成本上界，则隐含未计入账面的浮盈下界=501.31-509.61(H)或647.57-509.61(A)；实际509.61亿还含先导/永福等
    cmoc_a_vs_listed_upper = Q2(cmoc_a_mtm - listed_assoc_book_26h1)
    cmoc_h_vs_listed_upper = Q2(cmoc_h_mtm - listed_assoc_book_26h1)

    check_eq("洛钼26Q3持股市值(A股口径,亿元)", cmoc_a_mtm, "647.57", "0.01")
    check_eq("洛钼26Q3持股市值(H股口径,亿元)", cmoc_h_mtm, "501.31", "0.01")

    # 母公司 vs 合并口径现价隐含 Core EV & 倍数反推
    # 母公司归属视角（以全A总市值 9,665.40 亿为分母，扣减归属净现金与归属长期投资）：
    # 严密提醒：货币资金与有息负债为合并口径，少数股东占全部权益 363.36/4232.17 = 8.59% 或直接采用合并视角加回 MI_Eq 363.36亿
    parent_core_ev_t3b = Q2(mv_all_a - net_cash_t3b - non_op_book_tot)
    parent_core_ev_t2 = Q2(mv_all_a - net_cash_t2 - non_op_book_tot)
    consol_core_ev_t3b = Q2(mv_all_a + mi_eq_26q3 - net_cash_t3b - non_op_book_tot)
    consol_core_ev_t2 = Q2(mv_all_a + mi_eq_26q3 - net_cash_t2 - non_op_book_tot)

    # H股价格体系对应隐含 Core EV
    h_parent_core_ev_t2 = Q2(mv_all_h - net_cash_t2 - non_op_book_tot)
    h_consol_core_ev_t2 = Q2(mv_all_h + mi_eq_26q3 - net_cash_t2 - non_op_book_tot)

    check_eq("全A母公司口径Core_EV(扣TierII+非经营投资)", parent_core_ev_t2, "6353.66", "0.02")
    check_eq("全A合并口径Core_EV(加回MI后扣TierII+非经营投资)", consol_core_ev_t2, "6717.02", "0.02")
    check_eq("全A合并Core_EV/核心EBITDA(中性TierII)", Q2(consol_core_ev_t2 / core_ebitda_ttm), "5.58", "0.01")
    check_eq("全A母公司Core_EV/核心经营净利润(中性TierII)", Q2(parent_core_ev_t2 / core_np_neutral), "9.35", "0.01")
    check_eq("全A母公司Core_EV/核心经营净利润(TierIIIb)", Q2(parent_core_ev_t3b / core_np_neutral), "10.88", "0.01")
    check_eq("全H母公司Core_EV/核心经营净利润(中性TierII)", Q2(h_parent_core_ev_t2 / core_np_neutral), "12.48", "0.01")

    # 3层基准 SOTP（底线防守 / 中性基准 / 乐观重估）+ 第4层独立梦想期权带
    sotp_scenarios = {}
    sotp_defs = [
        ("floor_defensive", "底线防守SOTP", core_np_strict, D("8.5"), net_cash_t3b, Q2(non_op_book_tot * D("0.70"))),
        ("neutral_base", "中性基准SOTP", core_np_neutral, D("11.0"), net_cash_t3a, non_op_book_tot),
        ("bull_norm_10y", "乐观还原SOTP(10年折旧+TierII+洛钼重估)", core_np_dep10y, D("13.0"), net_cash_t2, Q2(non_op_book_tot + D("150.00"))),
    ]
    for key, label, c_np, pe_mult, nc_val, inv_val in sotp_defs:
        l1_mfg = Q2(c_np * pe_mult)
        tot_eq = Q2(l1_mfg + nc_val + inv_val)
        p_tot = Q2(tot_eq * D("1e8") / sh_tot)
        p_eff = Q2(tot_eq * D("1e8") / sh_eff)
        vs_a_pct = Q2((p_tot / a_close - D("1")) * D("100"))
        vs_h_pct = Q2((p_tot / h_close_cny - D("1")) * D("100"))
        sotp_scenarios[key] = {
            "label": label,
            "core_np_100m": str(c_np),
            "core_pe": str(pe_mult),
            "layer1_core_mfg_100m": str(l1_mfg),
            "layer2_net_cash_100m": str(nc_val),
            "layer3_non_op_inv_100m": str(inv_val),
            "total_base_eq_100m": str(tot_eq),
            "implied_price_tot_shares_cny": str(p_tot),
            "implied_price_eff_shares_cny": str(p_eff),
            "vs_a_close_pct": str(vs_a_pct),
            "vs_h_close_cny_pct": str(vs_h_pct),
        }

    # 第4层 梦想与故事期权价值带（绝不分配主观概率，仅列示看涨期权增量对应股价弹性）
    dream_option_bands = []
    neutral_base_eq = D(sotp_scenarios["neutral_base"]["total_base_eq_100m"])
    for opt_val_str, desc in [
        ("0", "零期权(仅存量+净现金+投资)"),
        ("500", "轻度期权(换电/钠电边际贡献)"),
        ("1500", "中度期权(换电规模化+固态卡位+具身/网格)"),
        ("3000", "重度期权(技术代际再拉大+储能生态垄断溢价)"),
    ]:
        ov = D(opt_val_str)
        tot_eq = neutral_base_eq + ov
        p_tot = Q2(tot_eq * D("1e8") / sh_tot)
        dream_option_bands.append({
            "dream_option_100m": opt_val_str,
            "desc": desc,
            "total_eq_with_neutral_base_100m": str(tot_eq),
            "implied_price_cny": str(p_tot),
            "vs_a_close_pct": str(Q2((p_tot / a_close - D("1")) * D("100"))),
            "vs_h_close_pct": str(Q2((p_tot / h_close_cny - D("1")) * D("100"))),
        })

    # 现价倒推：在中性SOTP不含期权基准下，A股和H股隐含的「负期权折价/正期权溢价」
    a_implied_dream_vs_neutral = Q2(mv_all_a - neutral_base_eq)
    h_implied_dream_vs_neutral = Q2(mv_all_h - neutral_base_eq)
    check_eq("A股现价隐含梦想期权(相对中性SOTP基座,亿元)", a_implied_dream_vs_neutral, "-705.39", "0.02")

    module_b = {
        "core_profit_bridge": {
            "ttm_np_p": str(np_p_ttm),
            "effective_tax_rate_pct": str(Q2(etr * D("100"))),
            "strip_assoc_inc": str(strip_assoc),
            "strip_other_inv_fv_at": str(strip_other_inv_fv_at),
            "strip_net_interest_at": str(strip_net_int_at),
            "strip_other_inc_at": str(strip_other_inc_at),
            "core_np_neutral": str(core_np_neutral),
            "core_np_strict": str(core_np_strict),
            "dep_10y_hidden_ni": str(dep_adj_ni),
            "core_np_dep10y": str(core_np_dep10y),
            "ebitda_ttm_tot": str(ebitda_ttm_tot),
            "core_ebitda_ttm": str(core_ebitda_ttm),
            "core_ebitda_strict": str(core_ebitda_strict),
        },
        "non_op_assets_26q3": {
            "lte_book": str(lte_26q3),
            "other_eq_inst_book": str(oei_26q3),
            "other_nc_fin_book": str(onfa_26q3),
            "non_op_book_total": str(non_op_book_tot),
            "listed_assoc_book_26h1": str(listed_assoc_book_26h1),
            "cmoc_shares": str(int(cmoc_sh)),
            "cmoc_a_mtm_100m": str(cmoc_a_mtm),
            "cmoc_h_mtm_100m": str(cmoc_h_mtm),
            "cmoc_a_vs_listed_upper_100m": str(cmoc_a_vs_listed_upper),
            "cmoc_h_vs_listed_upper_100m": str(cmoc_h_vs_listed_upper),
        },
        "scope_separation_parent_vs_consol": {
            "mi_eq_26q3": str(mi_eq_26q3),
            "parent_core_ev_a_t2": str(parent_core_ev_t2),
            "parent_core_ev_a_t3b": str(parent_core_ev_t3b),
            "consol_core_ev_a_t2": str(consol_core_ev_t2),
            "consol_core_ev_a_t3b": str(consol_core_ev_t3b),
            "parent_core_ev_h_t2": str(h_parent_core_ev_t2),
            "consol_core_ev_h_t2": str(h_consol_core_ev_t2),
            "a_parent_core_pe_t2": str(Q2(parent_core_ev_t2 / core_np_neutral)),
            "a_parent_core_pe_t3b": str(Q2(parent_core_ev_t3b / core_np_neutral)),
            "h_parent_core_pe_t2": str(Q2(h_parent_core_ev_t2 / core_np_neutral)),
            "a_consol_core_ev_ebitda_t2": str(Q2(consol_core_ev_t2 / core_ebitda_ttm)),
            "a_consol_core_ev_ebitda_t3b": str(Q2(consol_core_ev_t3b / core_ebitda_ttm)),
        },
        "sotp_scenarios": sotp_scenarios,
        "dream_option_bands": dream_option_bands,
        "implied_dream_option_at_spot": {
            "a_vs_neutral_base_100m": str(a_implied_dream_vs_neutral),
            "h_vs_neutral_base_100m": str(h_implied_dream_vs_neutral),
        },
    }

    # =========================================================================
    # Module C: 逆向 DCF (Reverse DCF) 与现价隐含单位利润 / 期权定价
    # =========================================================================
    def dcf_value(fcfe0, cagr, wacc, g_term=D("0.02"), years=10):
        pv = D("0")
        cf = fcfe0
        for t in range(1, years + 1):
            cf = cf * (D("1") + cagr)
            pv += cf / ((D("1") + wacc) ** t)
        tv = cf * (D("1") + g_term) / (wacc - g_term)
        pv += tv / ((D("1") + wacc) ** years)
        return pv

    def solve_implied_cagr(target_eq, fcfe0, wacc, g_term=D("0.02"), years=10):
        lo, hi = D("-0.40"), D("0.40")
        for _ in range(80):
            mid = (lo + hi) / D("2")
            if dcf_value(fcfe0, mid, wacc, g_term, years) < target_eq:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / D("2")

    # 注意：FCFE 为归母股权自由现金流；若加回归母净现金+非经营投资 vs 直接按总市值折现两种口径都透明给出
    # 口径1：直接全股本估值反推（即假设当前自由现金与分红能力已包含全部股权价值）
    # 口径2：存量纯工业FCFE (366.52亿) 为经营制造端FCFE，再单独加回 Tier IIIa净现金1918.37亿 + 投资978.14亿 (=2896.51亿)
    non_op_cushion_neutral = net_cash_t3a + non_op_book_tot  # 2896.51
    a_mfg_target_dcf = mv_all_a - non_op_cushion_neutral     # 6768.89
    h_mfg_target_dcf = mv_all_h - non_op_cushion_neutral     # 8894.22

    reverse_dcf_results = []
    for label, target_val, fcfe0, wacc_list in [
        ("A股全市值直接反推(广义真FCFE 530.07亿)", mv_all_a, fcfe_total_true, ["0.08", "0.09", "0.10", "0.11"]),
        ("A股全市值直接反推(维持性业主FCFE 593.98亿)", mv_all_a, fcfe_maint_owner, ["0.08", "0.09", "0.10", "0.11"]),
        ("A股扣非经营安全垫(6768.89亿)反推纯实业FCFE(366.52亿)", a_mfg_target_dcf, fcfe_pure_ind, ["0.08", "0.09", "0.10", "0.11"]),
        ("H股全市值直接反推(广义真FCFE 530.07亿)", mv_all_h, fcfe_total_true, ["0.08", "0.09", "0.10", "0.11"]),
        ("H股扣非经营安全垫(8894.22亿)反推纯实业FCFE(366.52亿)", h_mfg_target_dcf, fcfe_pure_ind, ["0.08", "0.09", "0.10", "0.11"]),
    ]:
        row = {"case": label, "target_100m": str(Q2(target_val)), "fcfe0_100m": str(fcfe0), "by_wacc": {}}
        for w_str in wacc_list:
            cagr = solve_implied_cagr(target_val, fcfe0, D(w_str))
            row["by_wacc"][w_str] = str(Q2(cagr * D("100")))
        reverse_dcf_results.append(row)

    # 验证 WACC=10%, g=2%, 0%永续零增长下的全A广义真FCFE公允价值
    zero_g_w10 = Q2(dcf_value(fcfe_total_true, D("0"), D("0.10"), D("0.02"), 10))
    # Zero-growth WACC=10% with g_term=2% vs Gordon perpetuity: 530.07/0.10 = 5300.70 (at 0% forever)
    check_true("A股广义真FCFE(530.07)在WACC=9%下隐含10年CAGR约5.01%", abs(D(reverse_dcf_results[0]["by_wacc"]["0.09"]) - D("5.01")) <= D("0.02"), reverse_dcf_results[0]["by_wacc"]["0.09"])

    # 单位利润反推：在A股中性Core EV = 6,768.89亿（按TierIIIa净现金+978.14投资扣除）及 TierII 6,353.66亿下，
    # 市场仅给 10x / 12x Core PE 时隐含的稳态净利与单Wh利润
    implied_unit_profit = []
    for gwh in [D("700"), D("900"), D("1100"), D("1300")]:
        # 若按 10x PE 隐含稳态核心净利 = Core EV / 10
        req_np_10x = Q2(parent_core_ev_t2 / D("10"))
        req_wh_10x = Q4(req_np_10x / gwh)
        req_np_12x = Q2(parent_core_ev_t2 / D("12"))
        req_wh_12x = Q4(req_np_12x / gwh)
        implied_unit_profit.append({
            "shipments_gwh": str(gwh),
            "implied_np_at_10x_100m": str(req_np_10x),
            "implied_np_per_wh_10x_yuan": str(req_wh_10x),
            "implied_np_at_12x_100m": str(req_np_12x),
            "implied_np_per_wh_12x_yuan": str(req_wh_12x),
        })

    module_c = {
        "non_op_cushion_neutral_100m": str(non_op_cushion_neutral),
        "a_mfg_target_dcf_100m": str(a_mfg_target_dcf),
        "h_mfg_target_dcf_100m": str(h_mfg_target_dcf),
        "zero_cagr_w10_g2_total_fcfe_100m": str(zero_g_w10),
        "reverse_dcf_implied_10y_cagr_pct": reverse_dcf_results,
        "implied_unit_profit_at_parent_core_ev_t2": implied_unit_profit,
    }

    # =========================================================================
    # Module D: 全球11家可比公司（CATL A / CATL H + 10家全球同业）统一口径复算与双还原
    # =========================================================================
    peers_raw = {p["id"]: p for p in ph["global_peers"]}
    peer_rows = []

    # 1. CATL-A & CATL-H（统一口径对照）
    catl_ttm_fcf = D(setup["cashflow_100m"]["ttm_fcf"])  # 597.61
    catl_net_debt_t2 = -net_cash_t2                       # -2333.60 (净现金)
    catl_ev_a_std = mv_all_a + mi_eq_26q3 - net_cash_t2   # 7695.16 (与立项一致性：MV+MI-NetCashT2)
    catl_ev_h_std = mv_all_h + mi_eq_26q3 - net_cash_t2   # 9820.49 -> 9820.50
    check_eq("CATL-A标准化EV校验", catl_ev_a_std, D(bs["ev_a_t2"]), "0.02")

    for pid, name, mkt_tag, mv_cny, pb_val, pe_val, ev_val in [
        ("CATL_A", "宁德时代(A)", "A", mv_all_a, Q2(mv_all_a / eq_p_26q3), Q2(mv_all_a / np_p_ttm), catl_ev_a_std),
        ("CATL_H", "宁德时代(H)", "H", mv_all_h, Q2(mv_all_h / eq_p_26q3), Q2(mv_all_h / np_p_ttm), catl_ev_h_std),
    ]:
        peer_rows.append({
            "id": pid,
            "name": name,
            "market": mkt_tag,
            "mv_100m_cny": str(mv_cny),
            "ev_100m_cny": str(Q2(ev_val)),
            "ttm_rev_100m_cny": str(D(ttm_is["rev"])),
            "ttm_np_p_100m_cny": str(np_p_ttm),
            "ttm_ebitda_100m_cny": str(ebitda_ttm_tot),
            "pe_ttm": str(pe_val),
            "pb": str(pb_val),
            "roe_ttm_pct": str(Q2(np_p_ttm / eq_p_26q3 * D("100"))),
            "ev_ebitda": str(Q2(ev_val / ebitda_ttm_tot)),
            "ev_rev": str(Q2(ev_val / D(ttm_is["rev"]))),
            "fcf_100m_cny": str(catl_ttm_fcf),
            "fcf_yield_pct": str(Q2(catl_ttm_fcf / mv_cny * D("100"))),
            "net_debt_to_ebitda": str(Q2(catl_net_debt_t2 / ebitda_ttm_tot)),
            "machine_dep_life": "3-10年 (26H1隐含6.88年)",
            "ampc_note": "无美国AMPC补贴依赖",
        })

    # Helper for A-share / H-share peers
    def build_byd():
        p = peers_raw["BYD"]
        pr = p["pricing"]
        mv_hybrid_b = (D(pr["a_shares"]) * D(pr["a_close_cny"]) + D(pr["h_shares"]) * D(pr["h_close_hkd"]) * fx_hkd) / D("1e8")
        mv_all_a_b = D(pr["total_shares"]) * D(pr["a_close_cny"]) / D("1e8")
        b_bs = p["bs_26q3"]
        cash = D(b_bs["cash"]) + D(b_bs["trading_fa"])
        debt = D(b_bs["st_debt"]) + D(b_bs["curr_ncl"]) + D(b_bs["lt_debt"]) + D(b_bs["bonds"]) + D(b_bs["lease"])
        net_debt = debt - cash
        perp = D(b_bs["perp_bond_in_eq"])
        eq_common = D(b_bs["eq_p"]) - perp
        mi_eq = D(b_bs["mi_eq"])
        # 标准EV含净债务+少数股东权益+永续债(因永续债计入权益而非负债，穿透估值需视为类债)
        ev_hybrid = mv_hybrid_b + net_debt + mi_eq + perp
        f25, q9_26, q9_25 = p["is_cf_components"]["FY25"], p["is_cf_components"]["9M26"], p["is_cf_components"]["9M25"]
        rev = D(f25["rev"]) + D(q9_26["rev"]) - D(q9_25["rev"])
        pbt = D(f25["pbt"]) + D(q9_26["pbt"]) - D(q9_25["pbt"])
        int_e = D(f25["int_exp"]) + D(q9_26["int_exp"]) - D(q9_25["int_exp"])
        np_p = D(f25["np_p"]) + D(q9_26["np_p"]) - D(q9_25["np_p"])
        ocf = D(f25["ocf"]) + D(q9_26["ocf"]) - D(q9_25["ocf"])
        capex = D(f25["capex"]) + D(q9_26["capex"]) - D(q9_25["capex"])
        fcf = ocf - capex
        ebitda = pbt + int_e + D(f25["da"])
        return {
            "id": "BYD", "name": "比亚迪", "market": "A+H",
            "mv_100m_cny": str(Q2(mv_hybrid_b)),
            "mv_all_a_100m_cny": str(Q2(mv_all_a_b)),
            "ev_100m_cny": str(Q2(ev_hybrid)),
            "ttm_rev_100m_cny": str(Q2(rev)),
            "ttm_np_p_100m_cny": str(Q2(np_p)),
            "ttm_ebitda_100m_cny": str(Q2(ebitda)),
            "pe_ttm": str(Q2(mv_hybrid_b / np_p)),
            "pb": str(Q2(mv_hybrid_b / eq_common)),
            "roe_ttm_pct": str(Q2(np_p / eq_common * D("100"))),
            "ev_ebitda": str(Q2(ev_hybrid / ebitda)),
            "ev_rev": str(Q2(ev_hybrid / rev)),
            "fcf_100m_cny": str(Q2(fcf)),
            "fcf_yield_pct": str(Q2(fcf / mv_hybrid_b * D("100"))),
            "net_debt_to_ebitda": str(Q2((net_debt + perp) / ebitda)),
            "machine_dep_life": p["machine_dep_life"],
            "ampc_note": f"扣除永续债{Q2(perp)}亿后普通股权益{Q2(eq_common)}亿；含整车业务(2025电池装机285.63GWh)",
        }

    def build_cn_a(pid):
        p = peers_raw[pid]
        pr = p["pricing"]
        sh_key = "shares" if "shares" in pr else "shares_total"
        mv = D(pr[sh_key]) * D(pr["close_cny"]) / D("1e8")
        p_bs = p["bs_26q3"]
        cash = D(p_bs["cash"]) + D(p_bs["trading_fa"])
        debt = D(p_bs["st_debt"]) + D(p_bs["curr_ncl"]) + D(p_bs["lt_debt"]) + D(p_bs["bonds"]) + D(p_bs["lease"])
        net_debt = debt - cash
        eq_p = D(p_bs["eq_p"])
        mi_eq = D(p_bs["mi_eq"])
        ev = mv + net_debt + mi_eq
        f25, q9_26, q9_25 = p["is_cf_components"]["FY25"], p["is_cf_components"]["9M26"], p["is_cf_components"]["9M25"]
        rev = D(f25["rev"]) + D(q9_26["rev"]) - D(q9_25["rev"])
        pbt = D(f25["pbt"]) + D(q9_26["pbt"]) - D(q9_25["pbt"])
        int_e_25 = D(f25.get("int_exp") or f25.get("int_exp_est"))
        int_e = int_e_25 + D(q9_26["int_exp"]) - D(q9_25["int_exp"])
        da = D(f25.get("da") or f25.get("da_fa_rou"))
        ebitda = pbt + int_e + da
        np_p = D(f25["np_p"]) + D(q9_26["np_p"]) - D(q9_25["np_p"])
        ocf = D(f25["ocf"]) + D(q9_26["ocf"]) - D(q9_25["ocf"])
        capex = D(f25["capex"]) + D(q9_26["capex"]) - D(q9_25["capex"])
        fcf = ocf - capex
        return {
            "id": pid, "name": p["name"], "market": "A",
            "mv_100m_cny": str(Q2(mv)),
            "ev_100m_cny": str(Q2(ev)),
            "ttm_rev_100m_cny": str(Q2(rev)),
            "ttm_np_p_100m_cny": str(Q2(np_p)),
            "ttm_ebitda_100m_cny": str(Q2(ebitda)),
            "pe_ttm": str(Q2(mv / np_p)),
            "pb": str(Q2(mv / eq_p)),
            "roe_ttm_pct": str(Q2(np_p / eq_p * D("100"))),
            "ev_ebitda": str(Q2(ev / ebitda)),
            "ev_rev": str(Q2(ev / rev)),
            "fcf_100m_cny": str(Q2(fcf)),
            "fcf_yield_pct": str(Q2(fcf / mv * D("100"))),
            "net_debt_to_ebitda": str(Q2(net_debt / ebitda)),
            "machine_dep_life": p["machine_dep_life"],
            "ampc_note": p["gwh_scale"],
        }

    def build_calb():
        p = peers_raw["CALB"]
        mv = D(p["pricing"]["shares"]) * D(p["pricing"]["close_hkd"]) * fx_hkd / D("1e8")
        c_bs = p["bs_26h1"]
        cash = D(c_bs["cash"]) + D(c_bs["other_fa_curr"])
        debt = D(c_bs["st_debt"]) + D(c_bs["lt_debt"]) + D(c_bs["bonds"]) + D(c_bs["lease"])
        net_debt = debt - cash
        eq_p = D(c_bs["eq_p"])
        mi_eq = D(c_bs["mi_eq"])
        ev = mv + net_debt + mi_eq
        f25, h1_26, h1_25 = p["is_cf_components"]["FY25"], p["is_cf_components"]["26H1"], p["is_cf_components"]["25H1"]
        rev = D(f25["rev"]) + D(h1_26["rev"]) - D(h1_25["rev"])
        op = D(f25["op_profit"]) + D(h1_26["op_profit"]) - D(h1_25["op_profit"])
        da = D(f25["da"]) + D(h1_26["da"]) - D(h1_25["da"])
        ebitda = op + da
        np_p = D(f25["np_p"]) + D(h1_26["np_p"]) - D(h1_25["np_p"])
        ocf = D(f25["ocf"]) + D(h1_26["ocf"]) - D(h1_25["ocf"])
        capex = D(f25["capex_all"]) + D(h1_26["capex_all"]) - D(h1_25["capex_all"])
        fcf = ocf - capex
        return {
            "id": "CALB", "name": "中创新航", "market": "H",
            "mv_100m_cny": str(Q2(mv)),
            "ev_100m_cny": str(Q2(ev)),
            "ttm_rev_100m_cny": str(Q2(rev)),
            "ttm_np_p_100m_cny": str(Q2(np_p)),
            "ttm_ebitda_100m_cny": str(Q2(ebitda)),
            "pe_ttm": str(Q2(mv / np_p)),
            "pb": str(Q2(mv / eq_p)),
            "roe_ttm_pct": str(Q2(np_p / eq_p * D("100"))),
            "ev_ebitda": str(Q2(ev / ebitda)),
            "ev_rev": str(Q2(ev / rev)),
            "fcf_100m_cny": str(Q2(fcf)),
            "fcf_yield_pct": str(Q2(fcf / mv * D("100"))),
            "net_debt_to_ebitda": str(Q2(net_debt / ebitda)),
            "machine_dep_life": p["machine_dep_life"],
            "ampc_note": f"少数股东权益205.20亿(占总权益35.3%); {p['gwh_scale']}",
        }

    def build_tsla():
        p = peers_raw["TSLA"]
        mv_m_usd = D(p["pricing"]["shares"]) * D(p["pricing"]["close_usd"]) / D("1e6")
        t_bs = p["bs_26q3"]
        cash = D(t_bs["cash"]) + D(t_bs["sti"])
        debt = D(t_bs["st_debt"]) + D(t_bs["lt_debt"])
        net_debt = debt - cash
        eq_p = D(t_bs["eq_p"])
        mi_eq = D(t_bs["mi_eq"])
        ev_m_usd = mv_m_usd + net_debt + mi_eq
        f25, q9_26, q9_25 = p["is_cf_components"]["FY25"], p["is_cf_components"]["9M26"], p["is_cf_components"]["9M25"]
        rev = D(f25["rev"]) + D(q9_26["rev"]) - D(q9_25["rev"])
        op = D(f25["op_inc"]) + D(q9_26["op_inc"]) - D(q9_25["op_inc"])
        da = D(f25["da"]) + D(q9_26["da"]) - D(q9_25["da"])
        ebitda = op + da
        np_p = D(f25["np_p"]) + D(q9_26["np_p"]) - D(q9_25["np_p"])
        ocf = D(f25["ocf"]) + D(q9_26["ocf"]) - D(q9_25["ocf"])
        capex = D(f25["capex"]) + D(q9_26["capex"]) - D(q9_25["capex"])
        fcf = ocf - capex
        en_rev = D(f25["energy_rev"]) + D(q9_26["energy_rev"]) - D(q9_25["energy_rev"])
        en_gp = D(f25["energy_gp"]) + D(q9_26["energy_gp"]) - D(q9_25["energy_gp"])
        en_gwh = D(f25["energy_gwh"]) + D(q9_26["energy_gwh"]) - D(q9_25["energy_gwh"])
        to_100m = fx_usd / D("100")
        return {
            "id": "TSLA", "name": "特斯拉", "market": "US",
            "mv_100m_cny": str(Q2(mv_m_usd * to_100m)),
            "ev_100m_cny": str(Q2(ev_m_usd * to_100m)),
            "ttm_rev_100m_cny": str(Q2(rev * to_100m)),
            "ttm_np_p_100m_cny": str(Q2(np_p * to_100m)),
            "ttm_ebitda_100m_cny": str(Q2(ebitda * to_100m)),
            "pe_ttm": str(Q2(mv_m_usd / np_p)),
            "pb": str(Q2(mv_m_usd / eq_p)),
            "roe_ttm_pct": str(Q2(np_p / eq_p * D("100"))),
            "ev_ebitda": str(Q2(ev_m_usd / ebitda)),
            "ev_rev": str(Q2(ev_m_usd / rev)),
            "fcf_100m_cny": str(Q2(fcf * to_100m)),
            "fcf_yield_pct": str(Q2(fcf / mv_m_usd * D("100"))),
            "net_debt_to_ebitda": str(Q2(net_debt / ebitda)),
            "machine_dep_life": p["machine_dep_life"],
            "ampc_note": f"能源分部TTM营收${Q2(en_rev/D('1000'))}B/毛利率{Q2(en_gp/en_rev*D('100'))}%/部署{en_gwh}GWh(含AI/汽车/Robotaxi溢价)",
        }

    def build_flnc():
        p = peers_raw["FLNC"]
        mv_k_usd = D(p["pricing"]["total_economic_shares"]) * D(p["pricing"]["close_usd"]) / D("1000")
        f_bs = p["bs_fy26_260930"]
        cash = D(f_bs["cash"])  # 保守不计入受限现金25.7M
        debt = D(f_bs["debt_conv_notes"])
        net_debt = debt - cash
        eq_p = D(f_bs["eq_p"])
        mi_eq = D(f_bs["mi_eq"])
        ev_k_usd = mv_k_usd + net_debt + mi_eq
        f_is = p["is_cf_fy26"]
        rev = D(f_is["rev"])
        np_p = D(f_is["np_p"])
        adj_ebitda = D("-202840")  # FY26 10-K MD&A 披露 Adjusted EBITDA -$202.84M
        ocf = D(f_is["ocf"])
        capex = D(f_is["capex_ppe"]) + D(f_is["capex_sw"])
        fcf = ocf - capex
        to_100m = fx_usd / D("100000")
        return {
            "id": "FLNC", "name": "Fluence Energy", "market": "US",
            "mv_100m_cny": str(Q2(mv_k_usd * to_100m)),
            "ev_100m_cny": str(Q2(ev_k_usd * to_100m)),
            "ttm_rev_100m_cny": str(Q2(rev * to_100m)),
            "ttm_np_p_100m_cny": str(Q2(np_p * to_100m)),
            "ttm_ebitda_100m_cny": str(Q2(adj_ebitda * to_100m)),
            "pe_ttm": "N/M (亏损)",
            "pb": str(Q2(mv_k_usd / eq_p)),
            "roe_ttm_pct": str(Q2(np_p / eq_p * D("100"))),
            "ev_ebitda": "N/M (负EBITDA)",
            "ev_rev": str(Q2(ev_k_usd / rev)),
            "fcf_100m_cny": str(Q2(fcf * to_100m)),
            "fcf_yield_pct": str(Q2(fcf / mv_k_usd * D("100"))),
            "net_debt_to_ebitda": "N/M (负EBITDA)",
            "machine_dep_life": p["machine_dep_life"],
            "ampc_note": "FY26毛利率仅2.81%, Class A+B-1全股本市值$1.169B (外部财经站点仅计A股严重低估总股本)",
        }

    def build_lges():
        p = peers_raw["LGES"]
        mv_b_krw = D(p["pricing"]["shares"]) * D(p["pricing"]["close_krw"]) / D("1e9")
        l_bs = p["bs_3q26"]
        net_debt = D(l_bs["debt"]) - D(l_bs["cash"])
        ev_b_krw = mv_b_krw + net_debt + D(l_bs["mi_eq"])
        l_is = p["is_cf_ttm_4q25_3q26"]
        rev = D(l_is["rev_ttm"])
        op = D(l_is["op_ttm"])
        ampc = D(l_is["ampc_ttm"])
        op_ex_ampc = D(l_is["op_ex_ampc_ttm"])
        ebitda = D(l_is["ebitda_ttm"])
        ebitda_ex_ampc = ebitda - ampc
        np_p = D(l_is["np_p_ttm"])
        fcf = D(l_is["ocf_ttm"]) - D(l_is["capex_ttm"])
        to_100m = D("10") / fx_krw_per_cny  # 1 B KRW = 1e9 KRW / (199.67 * 1e8) = 10 / 199.67 亿元
        return {
            "id": "LGES", "name": "LG Energy Solution", "market": "KR",
            "mv_100m_cny": str(Q2(mv_b_krw * to_100m)),
            "ev_100m_cny": str(Q2(ev_b_krw * to_100m)),
            "ttm_rev_100m_cny": str(Q2(rev * to_100m)),
            "ttm_np_p_100m_cny": str(Q2(np_p * to_100m)),
            "ttm_ebitda_100m_cny": str(Q2(ebitda * to_100m)),
            "pe_ttm": "N/M (亏损)",
            "pb": str(Q2(mv_b_krw / D(l_bs["eq_p"]))),
            "roe_ttm_pct": str(Q2(np_p / D(l_bs["eq_p"]) * D("100"))),
            "ev_ebitda": str(Q2(ev_b_krw / ebitda)),
            "ev_ebitda_ex_ampc": str(Q2(ev_b_krw / ebitda_ex_ampc)),
            "ev_rev": str(Q2(ev_b_krw / rev)),
            "fcf_100m_cny": str(Q2(fcf * to_100m)),
            "fcf_yield_pct": str(Q2(fcf / mv_b_krw * D("100"))),
            "net_debt_to_ebitda": str(Q2(net_debt / ebitda)),
            "machine_dep_life": p["machine_dep_life"],
            "ampc_note": f"TTM AMPC {ampc}B韩元; 剔除AMPC后营业利润{op_ex_ampc}B韩元(亏损), 剔除AMPC后EV/EBITDA高达{Q2(ev_b_krw / ebitda_ex_ampc)}x",
        }

    def build_sdi():
        p = peers_raw["SDI"]
        # 普通股注销后77,254,139股计算普通股市值，另注明含优先股78,693,635股口径
        mv_b_krw_common = D(p["pricing"]["common_shares_post_cancel"]) * D(p["pricing"]["close_krw"]) / D("1e9")
        mv_b_krw_tot = D(p["pricing"]["total_shares_incl_pref"]) * D(p["pricing"]["close_krw"]) / D("1e9")
        s_bs = p["bs_3q26"]
        net_debt = D(s_bs["debt"]) - D(s_bs["cash"])
        ev_b_krw = mv_b_krw_tot + net_debt + D(s_bs["mi_eq"])
        s_is = p["is_cf_ttm_4q25_3q26"]
        rev = D(s_is["rev_ttm"])
        op = D(s_is["op_ttm"])
        ampc = D(s_is["ampc_ttm"])
        op_ex_ampc = D(s_is["op_ex_ampc_ttm"])
        ebitda = D(s_is["ebitda_ttm"])
        ebitda_ex_ampc = ebitda - ampc
        np_p = D(s_is["np_p_ttm"])
        fcf = D(s_is["ocf_ttm"]) - D(s_is["capex_ttm"])
        to_100m = D("10") / fx_krw_per_cny
        return {
            "id": "SDI", "name": "Samsung SDI", "market": "KR",
            "mv_100m_cny": str(Q2(mv_b_krw_tot * to_100m)),
            "mv_common_only_100m_cny": str(Q2(mv_b_krw_common * to_100m)),
            "ev_100m_cny": str(Q2(ev_b_krw * to_100m)),
            "ttm_rev_100m_cny": str(Q2(rev * to_100m)),
            "ttm_np_p_100m_cny": str(Q2(np_p * to_100m)),
            "ttm_ebitda_100m_cny": str(Q2(ebitda * to_100m)),
            "pe_ttm": str(Q2(mv_b_krw_tot / np_p)),
            "pb": str(Q2(mv_b_krw_tot / D(s_bs["eq_p"]))),
            "roe_ttm_pct": str(Q2(np_p / D(s_bs["eq_p"]) * D("100"))),
            "ev_ebitda": str(Q2(ev_b_krw / ebitda)),
            "ev_ebitda_ex_ampc": str(Q2(ev_b_krw / ebitda_ex_ampc)),
            "ev_rev": str(Q2(ev_b_krw / rev)),
            "fcf_100m_cny": str(Q2(fcf * to_100m)),
            "fcf_yield_pct": str(Q2(fcf / mv_b_krw_tot * D("100"))),
            "net_debt_to_ebitda": str(Q2(net_debt / ebitda)),
            "machine_dep_life": p["machine_dep_life"],
            "ampc_note": f"TTM AMPC约{ampc}B韩元; 剔除AMPC后营业利润{op_ex_ampc}B韩元(亏损); 归母净利920B含Samsung Display权益法/非经常贡献",
        }

    def build_panasonic():
        p = peers_raw["PANASONIC"]
        mv_b_jpy = D(p["pricing"]["shares"]) * D(p["pricing"]["close_jpy"]) / D("1e9")
        j_bs = p["bs_q2fy27_260930"]
        net_debt = D(j_bs["debt"]) - D(j_bs["gross_cash"])
        ev_b_jpy = mv_b_jpy + net_debt + D(j_bs["mi_eq"])
        j_is = p["is_cf_ttm_3q26_2q27"]
        rev = D(j_is["rev_ttm"])
        ebitda = D(j_is["ebitda_norm_ttm"])
        np_p = D(j_is["np_p_ttm"])
        fcf = D(j_is["ocf_ttm"]) - D(j_is["capex_ppe_ttm"])
        to_100m = fx_100jpy / D("10")  # 1 B JPY = 1000 M JPY = 10 * (4.1350 / 100) 亿元 = 4.1350 / 10 亿元
        ira_share_pct = Q2(D(j_is["energy_2qfy27_ira45x_op"]) / D(j_is["energy_2qfy27_adj_op"]) * D("100"))
        return {
            "id": "PANASONIC", "name": "松下控股", "market": "JP",
            "mv_100m_cny": str(Q2(mv_b_jpy * to_100m)),
            "ev_100m_cny": str(Q2(ev_b_jpy * to_100m)),
            "ttm_rev_100m_cny": str(Q2(rev * to_100m)),
            "ttm_np_p_100m_cny": str(Q2(np_p * to_100m)),
            "ttm_ebitda_100m_cny": str(Q2(ebitda * to_100m)),
            "pe_ttm": str(Q2(mv_b_jpy / np_p)),
            "pb": str(Q2(mv_b_jpy / D(j_bs["eq_p"]))),
            "roe_ttm_pct": str(Q2(np_p / D(j_bs["eq_p"]) * D("100"))),
            "ev_ebitda": str(Q2(ev_b_jpy / ebitda)),
            "ev_rev": str(Q2(ev_b_jpy / rev)),
            "fcf_100m_cny": str(Q2(fcf * to_100m)),
            "fcf_yield_pct": str(Q2(fcf / mv_b_jpy * D("100"))),
            "net_debt_to_ebitda": str(Q2(net_debt / ebitda)),
            "machine_dep_life": p["machine_dep_life"],
            "ampc_note": f"2Q FY27能源分部仅占营收16.0%, 但IRA 45X占能源调整后营业利润{ira_share_pct}% (33.2B/56.7B)",
        }

    peer_rows.extend([
        build_byd(),
        build_cn_a("EVE"),
        build_cn_a("SUNGROW"),
        build_calb(),
        build_cn_a("GOTION"),
        build_tsla(),
        build_flnc(),
        build_lges(),
        build_sdi(),
        build_panasonic(),
    ])

    # 关键横比复算断言
    by_id = {r["id"]: r for r in peer_rows}
    check_eq("比亚迪混合市值(亿元)", by_id["BYD"]["mv_100m_cny"], "5717.95", "0.10")
    check_eq("亿纬锂能总市值(亿元)", by_id["EVE"]["mv_100m_cny"], "889.10", "0.05")
    check_eq("阳光电源总市值(亿元)", by_id["SUNGROW"]["mv_100m_cny"], "1331.00", "0.05")
    check_eq("中创新航总市值(亿元)", by_id["CALB"]["mv_100m_cny"], "161.84", "0.05")
    check_eq("国轩高科总市值(亿元)", by_id["GOTION"]["mv_100m_cny"], "393.98", "0.05")
    check_eq("特斯拉总市值(亿元)", by_id["TSLA"]["mv_100m_cny"], "102207.13", "1.00")
    check_eq("Fluence全股本市值(亿元)", by_id["FLNC"]["mv_100m_cny"], "78.37", "0.05")
    check_eq("LGES总市值(亿元)", by_id["LGES"]["mv_100m_cny"], "4008.01", "0.50")
    check_eq("松下控股总市值(亿元)", by_id["PANASONIC"]["mv_100m_cny"], "2821.38", "0.50")

    # 双重还原：宁德时代统一10年折旧后PE vs 表观PE；日韩剔AMPC营业利润亏损验证
    catl_norm10y_pe_a = Q2(mv_all_a / (np_p_ttm + dep_adj_ni))
    catl_norm10y_pe_h = Q2(mv_all_h / (np_p_ttm + dep_adj_ni))
    check_eq("宁德时代按10年同行折旧口径A股PE", catl_norm10y_pe_a, "10.24", "0.02")
    check_eq("宁德时代按10年同行折旧口径H股PE", catl_norm10y_pe_h, "12.49", "0.02")
    check_true("LGES剔除AMPC后TTM营业利润为负", D(peers_raw["LGES"]["is_cf_ttm_4q25_3q26"]["op_ex_ampc_ttm"]) < 0, peers_raw["LGES"]["is_cf_ttm_4q25_3q26"]["op_ex_ampc_ttm"])
    check_true("Samsung SDI剔除AMPC后TTM营业利润为负", D(peers_raw["SDI"]["is_cf_ttm_4q25_3q26"]["op_ex_ampc_ttm"]) < 0, peers_raw["SDI"]["is_cf_ttm_4q25_3q26"]["op_ex_ampc_ttm"])

    # 中信建投/行业横向对照：净现金/EBITDA 与 FCF 质量检验
    check_true("宁德时代A股FCF Yield显著高于同业(EVE/CALB/Gotion/LGES均为负FCF)", D(by_id["CATL_A"]["fcf_yield_pct"]) > D("6.0") and D(by_id["EVE"]["fcf_100m_cny"]) < 0 and D(by_id["CALB"]["fcf_100m_cny"]) < 0 and D(by_id["GOTION"]["fcf_100m_cny"]) < 0 and D(by_id["LGES"]["fcf_100m_cny"]) < 0)

    module_d = {
        "peers_12_rows": peer_rows,
        "accounting_and_subsidy_adjustments": {
            "catl_norm10y_np_p_100m": str(np_p_ttm + dep_adj_ni),
            "catl_norm10y_pe_a": str(catl_norm10y_pe_a),
            "catl_norm10y_pe_h": str(catl_norm10y_pe_h),
            "eve_dep_life": peers_raw["EVE"]["machine_dep_life"],
            "calb_dep_life": peers_raw["CALB"]["machine_dep_life"],
            "lges_ttm_op_reported_b_krw": peers_raw["LGES"]["is_cf_ttm_4q25_3q26"]["op_ttm"],
            "lges_ttm_ampc_b_krw": peers_raw["LGES"]["is_cf_ttm_4q25_3q26"]["ampc_ttm"],
            "lges_ttm_op_ex_ampc_b_krw": peers_raw["LGES"]["is_cf_ttm_4q25_3q26"]["op_ex_ampc_ttm"],
            "sdi_ttm_op_reported_b_krw": peers_raw["SDI"]["is_cf_ttm_4q25_3q26"]["op_ttm"],
            "sdi_ttm_ampc_b_krw": peers_raw["SDI"]["is_cf_ttm_4q25_3q26"]["ampc_ttm"],
            "sdi_ttm_op_ex_ampc_b_krw": peers_raw["SDI"]["is_cf_ttm_4q25_3q26"]["op_ex_ampc_ttm"],
            "panasonic_2q27_ira_share_of_energy_op_pct": str(Q2(D("33.2") / D("56.7") * D("100"))),
        },
    }

    # =========================================================================
    # Module E: 矩阵 4A (核心PE x 净利润/净现金分层), 4B (Reverse DCF), 4C (单Wh稳态利润)
    # =========================================================================
    # Matrix 4A: Core PE (8x, 10x, 12x, 15x) x 4 Profit/NetCash/Inv Tiers -> A股每股价值
    m4a_rows = []
    tier_defs = [
        ("极严苛(核心599.95亿+TierIIIb+0.7x投资)", core_np_strict, net_cash_t3b, Q2(non_op_book_tot * D("0.70"))),
        ("保守(核心679.48亿+TierIIIb+0.7x投资)", core_np_neutral, net_cash_t3b, Q2(non_op_book_tot * D("0.70"))),
        ("中性(核心679.48亿+TierIIIa+1.0x投资)", core_np_neutral, net_cash_t3a, non_op_book_tot),
        ("还原(10年折旧746.80亿+TierII+洛钼重估+150)", core_np_dep10y, net_cash_t2, Q2(non_op_book_tot + D("150.00"))),
    ]
    pe_cols = ["8", "10", "12", "15"]
    for t_name, c_np, nc, inv in tier_defs:
        cells = {}
        for pe_s in pe_cols:
            eq_val = c_np * D(pe_s) + nc + inv
            px = Q2(eq_val * D("1e8") / sh_tot)
            diff_a = Q2((px / a_close - D("1")) * D("100"))
            cells[f"{pe_s}x"] = {"eq_100m": str(Q2(eq_val)), "price_cny": str(px), "vs_a_pct": str(diff_a)}
        m4a_rows.append({"tier": t_name, "core_np_100m": str(c_np), "net_cash_100m": str(nc), "inv_100m": str(inv), "cells": cells})

    # Matrix 4B: WACC (8%, 9%, 10%, 11%) x 10Y FCFE CAGR (-3%, 0%, +3%, +6%) (基于广义真FCFE 530.07亿, g_term=2%)
    m4b_rows = []
    for w_str in ["0.08", "0.09", "0.10", "0.11"]:
        cells = {}
        for g_str in ["-0.03", "0.00", "0.03", "0.06"]:
            val_tot = Q2(dcf_value(fcfe_total_true, D(g_str), D(w_str), D("0.02"), 10))
            px = Q2(val_tot * D("1e8") / sh_tot)
            cells[f"cagr_{int(D(g_str)*100)}%"] = {
                "eq_100m": str(val_tot),
                "price_cny": str(px),
                "vs_a_pct": str(Q2((val_tot / mv_all_a - D("1")) * D("100"))),
                "vs_h_pct": str(Q2((val_tot / mv_all_h - D("1")) * D("100"))),
            }
        m4b_rows.append({"wacc_pct": str(int(D(w_str) * 100)), "cells": cells})

    # Matrix 4C: Shipments (700, 900, 1100, 1300 GWh) x Net Profit/Wh (0.05, 0.07, 0.09, 0.11 CNY/Wh) -> Core EV implied PE (at Parent Core EV Tier II = 6353.66亿)
    m4c_rows = []
    for gwh_s in ["700", "900", "1100", "1300"]:
        gwh = D(gwh_s)
        cells = {}
        for u_s in ["0.05", "0.07", "0.09", "0.11"]:
            np_est = Q2(gwh * D(u_s) * D("10"))  # 1 GWh * 1 CNY/Wh = 10 亿元
            imp_core_pe = Q2(parent_core_ev_t2 / np_est)
            imp_ev_12x_px = Q2((np_est * D("12") + net_cash_t3a + non_op_book_tot) * D("1e8") / sh_tot)
            cells[f"{u_s}yuan"] = {
                "est_np_100m": str(np_est),
                "implied_core_pe_at_a_t2": str(imp_core_pe),
                "implied_price_at_12x_neutral_nc_cny": str(imp_ev_12x_px),
            }
        m4c_rows.append({"shipments_gwh": gwh_s, "cells": cells})

    check_eq("矩阵4A中性10x对应A股股价", m4a_rows[2]["cells"]["10x"]["price_cny"], "209.44", "0.10")
    check_eq("矩阵4B WACC10%零增长全A估值(亿元)", m4b_rows[2]["cells"]["cagr_0%"]["eq_100m"], str(zero_g_w10), "0.01")
    check_eq("矩阵4C 900GWh*0.09元/Wh对应隐含核心PE", m4c_rows[1]["cells"]["0.09yuan"]["implied_core_pe_at_a_t2"], "7.84", "0.02")

    module_e = {
        "matrix_4a_sotp_grid": m4a_rows,
        "matrix_4b_reverse_dcf_grid": m4b_rows,
        "matrix_4c_unit_profit_grid": m4c_rows,
    }

    passed = sum(1 for c in checks if c["ok"])
    failed = len(checks) - passed

    result = {
        "meta": {
            "company": "宁德时代（300750.SZ / 03750.HK）",
            "chapter": "第4章：估值体系、A/H -18.03% 倒挂解构、防双计 SOTP 与全球动储龙头横比",
            "benchmark_date": "2026-12-28",
            "precision": "Decimal(28)",
            "summary": {"total_checks": len(checks), "passed": passed, "failed": failed},
        },
        "module_a_history_and_ah_premium": module_a,
        "module_b_zero_double_count_sotp": module_b,
        "module_c_reverse_dcf": module_c,
        "module_d_global_peers": module_d,
        "module_e_matrices": module_e,
        "checks": checks,
    }

    out_path = os.path.join(base_dir, "宁德时代_第四章估值体系AH倒挂SOTP与全球横比复算_20261229.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Chapter 4 verification completed: {passed}/{len(checks)} checks passed, {failed} failed.")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
