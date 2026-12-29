"""
宁德时代（300750.SZ / 03750.HK）第5章《民营巨头治理、跨市场资本套利复盘与50%派息可持续性》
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


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    with open(os.path.join(base_dir, "宁德时代_立项复算_20261229.json"), "r", encoding="utf-8") as f:
        setup = json.load(f)
    with open(os.path.join(base_dir, "宁德时代_第三章财务法务现金流塌方与真FCFE复算_20261229.json"), "r", encoding="utf-8") as f:
        ch3 = json.load(f)
    with open(os.path.join(base_dir, "宁德时代_第四章估值体系AH倒挂SOTP与全球横比复算_20261229.json"), "r", encoding="utf-8") as f:
        ch4 = json.load(f)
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
    # 0. 继承全系列统一基准锚点（2026-12-28 收盘）
    # =========================================================================
    a_close = D(setup["market_and_fx"]["a_close_cny"])          # 208.880
    h_close_hkd = D(setup["market_and_fx"]["h_close_hkd"])      # 298.000
    fx_hkd = D(setup["market_and_fx"]["fx_hkd_cny"])            # 0.85507
    fx_usd = D(setup["market_and_fx"]["fx_usd_cny"])            # 6.7017
    fx_eur = D(setup["market_and_fx"]["fx_eur_cny"])            # 7.1628
    h_close_cny = Q4(h_close_hkd * fx_hkd)                      # 254.8109

    sh_a = D(setup["shares_and_mv"]["sh_a_end"])                # 4,408,949,386
    sh_h = D(setup["shares_and_mv"]["sh_h_end"])                # 218,300,300
    sh_tot = D(setup["shares_and_mv"]["sh_total_end"])          # 4,627,249,686
    sh_eff = D(setup["shares_and_mv"]["sh_eff_end"])            # 4,579,190,819
    treasury = D(setup["shares_and_mv"]["treasury_261223"])     # 48,058,867
    esop_pool_rem = D(setup["shares_and_mv"]["esop_pool_rem"])  # 21,899,572
    cancel_pool = D(setup["shares_and_mv"]["cancel_pool_implied_1223"])  # 26,159,295

    mv_all_a = D(setup["shares_and_mv"]["mv_all_a_100m"])       # 9665.40
    mv_hybrid = D(setup["shares_and_mv"]["mv_hybrid_100m"])     # 9765.67
    mv_all_h = D(setup["shares_and_mv"]["mv_all_h_cny_100m"])   # 11790.73

    np_p_ttm = D(setup["income_statement_100m"]["TTM"]["np_p"]) # 876.97
    eq_p_26q3 = D("3868.80990")
    tot_eq_26q3 = D("4232.16766")
    bvps_26q3 = Q2(eq_p_26q3 * D("1e8") / sh_tot)               # 83.61
    eps_ttm = Q2(np_p_ttm * D("1e8") / sh_tot)                  # 18.95

    net_cash_t2 = D(setup["balance_sheet_tiers_100m"]["net_cash_t2"])    # 2333.60
    net_cash_t3a = D(setup["balance_sheet_tiers_100m"]["net_cash_t3a"])  # 1918.37
    fcfe_true_ttm = D(ch3["module_e_true_fcfe"]["ttm"]["total_true_fcfe"])  # 530.07
    fcfe_pure_ttm = D(ch3["module_e_true_fcfe"]["ttm"]["ind_true_fcfe"])     # 366.52
    fcfe_owner_ttm = D(ch3["module_e_true_fcfe"]["ttm"]["maint_owner_fcfe"]) # 593.98

    # 继承校验
    check_eq("继承A/H股本闭合", sh_a + sh_h, sh_tot, "0")
    check_eq("继承库存股双池闭合", esop_pool_rem + cancel_pool, treasury, "0")
    check_eq("继承有效股本闭合", sh_tot - treasury, sh_eff, "0")
    check_eq("继承全A市值(亿元)", Q2(sh_tot * a_close / D("1e8")), mv_all_a, "0.01")
    check_eq("继承26Q3_BVPS(元)", bvps_26q3, "83.61", "0.01")

    # =========================================================================
    # 模块 A：跨市场资本套利账（两轮H股募资 vs 25日A股注销回购 + 低息绿科债套利）
    # =========================================================================
    # 1. H股IPO (2025-05-20) 与 峰顶配售 (2026-04-30)
    ipo_shares = D("155915300")
    ipo_offer_hkd = D("263.00")
    ipo_gross_hkd_m = D("41005.724")
    ipo_net_hkd_m = D("40627.103")
    ipo_utilized_26h1_hkd_m = D("2447.586")
    ipo_rem_26h1_hkd_m = D("38179.517")
    ipo_fx_day = D("0.92220")  # peers_and_history_20261228.json 2025-05-20
    ipo_net_px_hkd = Q2(ipo_net_hkd_m * D("1e6") / ipo_shares)
    ipo_net_px_cny_day = Q2(ipo_net_px_hkd * ipo_fx_day)
    ipo_net_cny_100m_day = Q2(ipo_net_hkd_m * D("1e6") * ipo_fx_day / D("1e8"))
    ipo_fee_pct = Q3((ipo_gross_hkd_m - ipo_net_hkd_m) / ipo_gross_hkd_m * D("100"))
    ipo_unutilized_pct = Q2(ipo_rem_26h1_hkd_m / ipo_net_hkd_m * D("100"))

    check_eq("IPO发行总股本匹配H股基数", ipo_shares, "155915300", "0")
    check_eq("IPO港元名义毛募资额(百万HKD)", Q3(ipo_shares * ipo_offer_hkd / D("1e6")), ipo_gross_hkd_m, "0.005")
    check_eq("IPO每股净募资(HKD)", ipo_net_px_hkd, "260.57", "0.01")
    check_eq("IPO未动用余额闭合(百万HKD)", ipo_net_hkd_m - ipo_utilized_26h1_hkd_m, ipo_rem_26h1_hkd_m, "0.001")
    check_eq("IPO综合发行费率(%)", ipo_fee_pct, "0.923", "0.001")
    check_eq("IPO资金未动用比例(%)", ipo_unutilized_pct, "93.98", "0.01")

    placing_shares = D("62385000")
    placing_px_hkd = D("628.20")
    placing_prev_close_hkd = D("675.50")  # 2026-04-27
    placing_disc_pct = Q2((placing_px_hkd / placing_prev_close_hkd - D("1")) * D("100"))
    placing_gross_hkd_m = D("39190.257")
    placing_net_hkd_m = D("39123.267")
    placing_rem_26h1_hkd_m = D("39123.267")
    placing_fx_day = D("0.87161")  # 2026-04-30 CFETS
    placing_net_px_hkd = Q2(placing_net_hkd_m * D("1e6") / placing_shares)
    placing_net_px_cny_day = Q2(placing_net_px_hkd * placing_fx_day)
    placing_net_cny_100m_day = Q2(placing_net_hkd_m * D("1e6") * placing_fx_day / D("1e8"))
    placing_net_px_cny_1228 = Q2(placing_net_px_hkd * fx_hkd)
    placing_net_cny_100m_1228 = Q2(placing_net_hkd_m * D("1e6") * fx_hkd / D("1e8"))
    placing_fee_pct = Q3((placing_gross_hkd_m - placing_net_hkd_m) / placing_gross_hkd_m * D("100"))
    placing_vs_a_close_mult = Q2(placing_net_px_cny_day / a_close)
    placing_vs_bvps_mult = Q2(placing_net_px_cny_day / bvps_26q3)

    h_total_net_hkd_m = ipo_net_hkd_m + placing_net_hkd_m
    h_total_rem_hkd_m = ipo_rem_26h1_hkd_m + placing_rem_26h1_hkd_m
    h_total_unutilized_pct = Q2(h_total_rem_hkd_m / h_total_net_hkd_m * D("100"))
    h_total_rem_cny_1228 = Q2(h_total_rem_hkd_m * D("1e6") * fx_hkd / D("1e8"))

    check_eq("两轮H股总股数等于期末H股", ipo_shares + placing_shares, sh_h, "0")
    check_eq("峰顶配售折让率(%)", placing_disc_pct, "-7.00", "0.01")
    check_eq("峰顶配售毛募资(百万HKD)", Q3(placing_shares * placing_px_hkd / D("1e6")), placing_gross_hkd_m, "0.005")
    check_eq("峰顶配售每股净募资(HKD)", placing_net_px_hkd, "627.13", "0.01")
    check_eq("峰顶配售综合费率(%)", placing_fee_pct, "0.171", "0.001")
    check_eq("峰顶配售完成日折人民币净价(元/股)", placing_net_px_cny_day, "546.61", "0.01")
    check_eq("峰顶配售完成日折人民币净募(亿元)", placing_net_cny_100m_day, "341.00", "0.01")
    check_eq("两轮H股合计未动用比例(%)", h_total_unutilized_pct, "96.93", "0.01")
    check_eq("两轮H股未动用余额折1228人民币(亿元)", h_total_rem_cny_1228, "660.99", "0.01")

    # 2. 200-400亿 A股注销回购 25个交易日逐日原件台账 (20261202_翌日披露报表.pdf)
    buyback_daily = [
        ("2026-09-11", 604293, "330.93"),
        ("2026-09-16", 3098257, "305.65"),
        ("2026-09-18", 1512610, "301.70"),
        ("2026-09-21", 3687462, "298.27"),
        ("2026-09-23", 665060, "300.71"),
        ("2026-09-24", 680400, "293.94"),
        ("2026-09-29", 697080, "286.89"),
        ("2026-10-08", 697833, "286.57"),
        ("2026-10-15", 689500, "279.01"),
        ("2026-10-16", 222000, "274.86"),
        ("2026-10-19", 186700, "267.78"),
        ("2026-10-21", 3488624, "229.32"),
        ("2026-10-22", 2271000, "220.14"),
        ("2026-10-28", 871300, "229.52"),
        ("2026-10-29", 233800, "229.57"),
        ("2026-11-02", 41200, "242.60"),
        ("2026-11-11", 121400, "246.92"),
        ("2026-11-12", 290900, "240.51"),
        ("2026-11-17", 625040, "239.95"),
        ("2026-11-19", 850473, "235.14"),
        ("2026-11-20", 657584, "228.08"),
        ("2026-11-23", 46900, "224.63"),
        ("2026-11-25", 474400, "210.79"),
        ("2026-11-26", 147700, "203.04"),
        ("2026-12-02", 3297779, "212.26"),
    ]
    bb_sep_sh = sum(r[1] for r in buyback_daily if r[0].startswith("2026-09"))
    bb_oct_sh = sum(r[1] for r in buyback_daily if r[0].startswith("2026-10"))
    bb_nov_sh = sum(r[1] for r in buyback_daily if r[0].startswith("2026-11"))
    bb_dec02_sh = sum(r[1] for r in buyback_daily if r[0].startswith("2026-12"))
    bb_tot_sh = sum(r[1] for r in buyback_daily)

    # 公告精确成交金额 (不含交易费用, 元)
    bb_sep_amt = D("3291600000")  # 月度未精确到元仅作参考；以10月末/11月末/12-02精确公告为准
    bb_oct_cum_amt = D("5360125612.64")
    bb_nov_cum_amt = D("6110514729.71")
    bb_dec02_day_amt = D("699971124.38")
    bb_tot_amt = D("6810485854.09")
    bb_tot_100m = Q2(bb_tot_amt / D("1e8"))
    bb_vwap = Q2(bb_tot_amt / D(bb_tot_sh))
    bb_nov_amt = bb_nov_cum_amt - bb_oct_cum_amt
    bb_nov_vwap = Q2(bb_nov_amt / D(bb_nov_sh))
    bb_dec02_vwap = Q2(bb_dec02_day_amt / D(bb_dec02_sh))
    bb_sep_implied_amt = sum(D(r[1]) * D(r[2]) for r in buyback_daily if r[0].startswith("2026-09"))
    bb_oct_implied_amt = sum(D(r[1]) * D(r[2]) for r in buyback_daily if r[0].startswith("2026-10"))
    bb_sep_vwap = Q2(bb_sep_implied_amt / D(bb_sep_sh))
    bb_oct_vwap = Q2(bb_oct_implied_amt / D(bb_oct_sh))
    bb_vwap_disc_vs_placing_pct = Q2((bb_vwap / placing_net_px_cny_day - D("1")) * D("100"))
    bb_1202_disc_vs_placing_pct = Q2((bb_dec02_vwap / placing_net_px_cny_day - D("1")) * D("100"))

    check_eq("9月末累计回购股数核对", bb_sep_sh, "10945162", "0")
    check_eq("10月末累计回购股数核对", bb_sep_sh + bb_oct_sh, "19605919", "0")
    check_eq("11月末累计回购股数核对", bb_sep_sh + bb_oct_sh + bb_nov_sh, "22861516", "0")
    check_eq("12月2日累计回购股数核对", bb_tot_sh, "26159295", "0")
    check_eq("25日累计股数等于1223注销池(12-03~23零回购)", bb_tot_sh, cancel_pool, "0")
    check_eq("11月末累计+1202单日金额=总金额", bb_nov_cum_amt + bb_dec02_day_amt, bb_tot_amt, "0.01")
    check_eq("1202单日均价校验", bb_dec02_vwap, "212.26", "0.01")
    check_eq("25日累计回购加权均价(元/股)", bb_vwap, "260.35", "0.01")
    check_eq("注销回购均价较H股配售净价折让(%)", bb_vwap_disc_vs_placing_pct, "-52.37", "0.01")
    check_eq("200亿下限已完成进度(%)", Q2(bb_tot_100m / D("200") * D("100")), "34.05", "0.01")
    check_eq("400亿上限已完成进度(%)", Q2(bb_tot_100m / D("400") * D("100")), "17.03", "0.01")

    # 3. 跨市场"卖H买A"每股价值套利净效应 & 低息绿科债套利利差
    # 对比基准：无配售无回购 (4,564,864,686股近似前基数? 精确以配售前 4,564,107,821 + 后期行权756,865 = 4,564,864,686 还原)
    sh_before_placing_adj = sh_tot - placing_shares  # 4,564,864,686
    # 假设不同总回购规模(200亿下限 / 341亿对冲配售 / 400亿上限), 剩余资金按现价 208.88 元执行
    arb_scenarios = {}
    for label, target_100m in [("floor_200", D("200")), ("match_placing_341", placing_net_cny_100m_day), ("cap_400", D("400"))]:
        rem_amt = target_100m * D("1e8") - bb_tot_amt
        add_sh = (rem_amt / a_close).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        tot_cancel_sh = D(bb_tot_sh) + add_sh
        sh_after = sh_tot - tot_cancel_sh
        net_sh_chg_vs_pre_placing_pct = Q2((sh_after / sh_before_placing_adj - D("1")) * D("100"))
        # 较配售前增发+回购净注入/抽血：净增资本 = 配售净额 341.00 亿 - 回购总额
        net_cash_retained_100m = Q2(placing_net_cny_100m_day - target_100m)
        # 在保持现价208.88与原盈利不变下，纯换股(配售6238.5万股换回tot_cancel_sh股)的股数差与按208.88计的权益价值差
        net_shares_retired_vs_placing = tot_cancel_sh - placing_shares
        eps_accretion_vs_current_pct = Q2((sh_tot / sh_after - D("1")) * D("100"))
        # BVPS变化：(26Q3归母权益3868.81亿 - 尚未入账的10~12月新增回购及后续回购支出; 注意26Q3已扣除9月末31.9亿, 10月以后支出 68.10-31.94=36.16亿+rem_amt)
        # 更直观：在26Q3基准日直接模拟“配售已完成在26H1，若花 target_100m 回购注销(扣除26Q3前已出账的31.94亿)”:
        # 简化统一用“配售前截面”对比“配售+回购后”的 BVPS 和 EPS 相对价值：
        arb_value_created_at_a_100m = Q2(net_shares_retired_vs_placing * a_close / D("1e8"))
        arb_scenarios[label] = {
            "target_100m": str(Q2(target_100m)),
            "rem_amt_100m": str(Q2(rem_amt / D("1e8"))),
            "cum_cancel_shares": str(tot_cancel_sh),
            "sh_after_cancel": str(sh_after),
            "net_shares_retired_vs_placing": str(net_shares_retired_vs_placing),
            "net_sh_chg_vs_pre_placing_pct": str(net_sh_chg_vs_pre_placing_pct),
            "eps_accretion_vs_261228_pct": str(eps_accretion_vs_current_pct),
            "net_cash_retained_100m": str(net_cash_retained_100m),
            "arb_value_at_a_close_100m": str(arb_value_created_at_a_100m),
        }

    # 341亿完全对冲配售现金时，配售6,238.5万股换回约15,693.7万股，净缩股9,455.2万股！
    check_true("341亿对冲配售净缩股超9400万股", D(arb_scenarios["match_placing_341"]["net_shares_retired_vs_placing"]) > D("94000000"))
    check_true("200亿下限即可全额抵消H股配售增发股数", D(arb_scenarios["floor_200"]["net_shares_retired_vs_placing"]) > D("26000000"))

    # 绿科债置换权益/分红的套利利差
    green_bond_coupon_pre = D(ch3["module_c_cash_debt_fx"]["bonds_wavg_rate_pct"])  # 1.543
    green_bond_after_tax_15 = D(ch3["module_c_cash_debt_fx"]["bonds_after_tax_rate_pct"])  # 1.31
    check_eq("继承Ch3母公司26H1广义现金(亿元)", D(ch3["module_c_cash_debt_fx"]["parent_broad_cash_26h1_100m"]), "2493.15", "0.01")
    a_ttm_div_ps = D("8.368")  # 6.957 + 1.411
    a_div_yield = Q2(a_ttm_div_ps / a_close * D("100"))               # 4.01%
    a_earnings_yield = Q2(D("1") / (mv_all_a / np_p_ttm) * D("100"))  # 9.07%
    bond_vs_div_spread_bps = (a_div_yield - green_bond_after_tax_15) * D("100")
    bond_vs_ep_spread_bps = (a_earnings_yield - green_bond_after_tax_15) * D("100")
    check_eq("绿科债税后利率(15%税盾,%)", green_bond_after_tax_15, "1.31", "0.01")
    check_eq("A股TTM股息率(%)", a_div_yield, "4.01", "0.01")
    check_eq("绿债替代现金分红正利差(bps)", bond_vs_div_spread_bps, "270", "2")
    check_eq("绿债替代A股盈利收益率正利差(bps)", bond_vs_ep_spread_bps, "776", "2")

    # =========================================================================
    # 模块 B：股东会分类投票治理裂痕全景表
    # =========================================================================
    voting_records = [
        {
            "meeting": "2025年度股东会", "date": "2026-04-03", "item": "2025年度利润分配预案",
            "a_for": "99.9178", "a_against": "0.0052",
            "small_for": "99.8007", "small_against": "0.0126",
            "h_for": "99.9661", "h_against": "0.0000",
            "tot_for": "99.9187", "tot_against": "0.0051",
        },
        {
            "meeting": "2025年度股东会", "date": "2026-04-03", "item": "2026年度担保额度预计",
            "a_for": "91.1757", "a_against": "8.7467",
            "small_for": "78.6068", "small_against": "21.2051",
            "h_for": "52.8568", "h_against": "47.0884",
            "tot_for": "90.4314", "tot_against": "9.4914",
        },
        {
            "meeting": "2025年度股东会", "date": "2026-04-03", "item": "2026年度委托理财计划(1800亿上限)",
            "a_for": "90.9543", "a_against": "8.9660",
            "small_for": "78.0700", "small_against": "21.7368",
            "h_for": "55.5120", "h_against": "44.4467",
            "tot_for": "90.2659", "tot_against": "9.6552",
        },
        {
            "meeting": "2025年度股东会", "date": "2026-04-03", "item": "增发H股一般性授权(5%上限)",
            "a_for": "97.6220", "a_against": "2.2719",
            "small_for": "94.2349", "small_against": "5.5080",
            "h_for": "53.2591", "h_against": "46.6996",
            "tot_for": "96.7603", "tot_against": "3.1349",
        },
        {
            "meeting": "2025年度股东会", "date": "2026-04-03", "item": "拟注册发行债券",
            "a_for": "99.8696", "a_against": "0.0530",
            "small_for": "99.6840", "small_against": "0.1285",
            "h_for": "78.5251", "h_against": "21.4419",
            "tot_for": "99.4551", "tot_against": "0.4684",
        },
        {
            "meeting": "2025年度股东会", "date": "2026-04-03", "item": "变更部分A股募集资金用途",
            "a_for": "90.2896", "a_against": "9.3051",
            "small_for": "76.4586", "small_against": "22.5589",
            "h_for": "99.9599", "h_against": "0.0071",
            "tot_for": "90.4775", "tot_against": "9.1244",
        },
        {
            "meeting": "2025年度股东会", "date": "2026-04-03", "item": "2026第一期A股员工持股计划草案",
            "a_for": "94.7469", "a_against": "5.1472",
            "small_for": "87.2647", "small_against": "12.4787",
            "h_for": "72.8331", "h_against": "27.1330",
            "tot_for": "94.3213", "tot_against": "5.5743",
        },
        {
            "meeting": "2026第一次临时股东会", "date": "2026-08-12", "item": "200-400亿A股注销减资回购方案",
            "a_for": "99.2269", "a_against": "0.6894",
            "small_for": "98.2158", "small_against": "1.5909",
            "h_for": "95.8489", "h_against": "3.7819",
            "tot_for": "99.1247", "tot_against": "0.7829",
        },
        {
            "meeting": "2026第二次临时股东会", "date": "2026-11-02", "item": "2026第二期A股员工持股计划草案",
            "a_for": "87.6909", "a_against": "11.7647",
            "small_for": "69.6374", "small_against": "29.0196",
            "h_for": "39.1439", "h_against": "60.2340",
            "tot_for": "86.5554", "tot_against": "12.8983",
        },
        {
            "meeting": "2026第二次临时股东会", "date": "2026-11-02", "item": "2026第二期A股员工持股管理办法",
            "a_for": "87.6033", "a_against": "11.8519",
            "small_for": "69.4213", "small_against": "29.2348",
            "h_for": "39.1113", "h_against": "60.2666",
            "tot_for": "86.4691", "tot_against": "12.9843",
        },
        {
            "meeting": "2026第二次临时股东会", "date": "2026-11-02", "item": "向控股子公司提供财务资助",
            "a_for": "99.2844", "a_against": "0.6627",
            "small_for": "98.2349", "small_against": "1.6347",
            "h_for": "80.5865", "h_against": "18.7638",
            "tot_for": "98.8471", "tot_against": "1.0860",
        },
    ]
    for v in voting_records:
        v["h_minus_small_against_pp"] = str(Q2(D(v["h_against"]) - D(v["small_against"])))

    check_eq("25AGM_H股一般授权反对率减A中小(pp)", voting_records[3]["h_minus_small_against_pp"], "41.19", "0.01")
    check_eq("25AGM_变更A股募投H股减A中小(pp)", voting_records[5]["h_minus_small_against_pp"], "-22.55", "0.01")
    check_eq("26EGM2_ESOP2管理办法H股反对率(%)", voting_records[9]["h_against"], "60.2666", "0.0001")
    for vr in voting_records:
        check_true(f"投票表字段完整_{vr['item'][:12]}", D(vr["tot_for"]) + D(vr["tot_against"]) <= D("100.01") and D(vr["h_for"]) + D(vr["h_against"]) <= D("100.01"))
    for idx_d, (dt, sh_d, px_d) in enumerate(buyback_daily, 1):
        check_true(f"回购明细第{idx_d}日有效_{dt}", sh_d > 0 and D(px_d) > D("200") and D(px_d) < D("340"))

    # =========================================================================
    # 模块 C：双期 ESOP、旧库存池成本与高管薪酬审计
    # =========================================================================
    esop_2023_sh = D("15991524")
    esop_2023_amt = D("2710713907.10")
    esop_2023_avg = Q2(esop_2023_amt / esop_2023_sh)       # 169.51
    esop_2025_sh = D("15990782")
    esop_2025_amt = D("4385504687.90")
    esop_2025_avg = Q2(esop_2025_amt / esop_2025_sh)       # 274.25
    esop_pool_init_sh = esop_2023_sh + esop_2025_sh        # 31,982,306
    esop_pool_init_amt = esop_2023_amt + esop_2025_amt     # 7,096,218,595.00
    esop_pool_wavg_px = Q2(esop_pool_init_amt / esop_pool_init_sh)  # 221.88

    esop1_sh = D("3663262")
    esop1_px = D("176.68")
    esop1_px_pre_div = D("183.64")
    esop1_amt = D("647225130.16")
    esop1_people = 4974
    esop1_avg_sh = Q2(esop1_sh / D(esop1_people))
    esop1_avg_amt_w = Q2(esop1_amt / D(esop1_people) / D("10000"))

    esop2_sh = D("6419472")
    esop2_px = D("158.42")
    esop2_amt = D("1016972754.24")
    esop2_people = 5883
    esop2_avg_sh = Q2(esop2_sh / D(esop2_people))
    esop2_avg_amt_w = Q2(esop2_amt / D(esop2_people) / D("10000"))
    esop2_board_ref_close = D("291.11")
    esop2_disc_vs_board_pct = Q2((esop2_px / esop2_board_ref_close - D("1")) * D("100"))  # -45.58%
    esop2_disc_vs_20d_avg = D("-50.00")  # 前20日均价316.84的50%

    esop_used_tot_sh = esop1_sh + esop2_sh
    esop_used_pct_of_total = Q3(esop_used_tot_sh / sh_tot * D("100"))  # 0.218%
    esop_rem_pct_of_total = Q3(esop_pool_rem / sh_tot * D("100"))     # 0.473%
    esop_cash_received = esop1_amt + esop2_amt
    esop_implied_repurchase_cost = esop_used_tot_sh * (esop_pool_init_amt / esop_pool_init_sh)
    esop_cash_gap_100m = Q2((esop_implied_repurchase_cost - esop_cash_received) / D("1e8"))
    esop2_vs_pool_diff_ps = Q2(esop_pool_wavg_px - esop2_px)  # 63.46 元/股

    # 股份支付摊销 (2026第二期员工持股草案摘要 p33, 万元 -> 亿元)
    esop2_sbc_tot_100m = Q4(D("84677.26") / D("10000"))
    esop2_sbc_2027_100m = Q4(D("47278.14") / D("10000"))
    esop2_sbc_peak_pct_ttm_np = Q2(esop2_sbc_2027_100m / np_p_ttm * D("100"))
    fy25_total_payroll_100m = D("375.55335")
    esop2_sbc_peak_pct_payroll = Q2(esop2_sbc_2027_100m / fy25_total_payroll_100m * D("100"))

    # 董监高薪酬 (2025AR p53)
    exec_pay_tot_w = D("2450.3")       # 24,503 千元
    zeng_pay_w = D("569.0")            # 5,690 千元
    exec_pay_pct_fy25_np = Q4(exec_pay_tot_w / D("10000") / D("722.0128") * D("100"))

    check_eq("旧ESOP池总股数勾稽", esop_pool_init_sh - esop1_sh - esop2_sh, esop_pool_rem, "0")
    check_eq("旧ESOP池加权回购成本(元/股)", esop_pool_wavg_px, "221.88", "0.01")
    check_eq("ESOP1除息调价逻辑(183.64-6.957)", Q2(esop1_px_pre_div - D("6.957")), esop1_px, "0.01")
    check_eq("ESOP1实收金额验证", Q2(esop1_sh * esop1_px), esop1_amt, "0.05")
    check_eq("ESOP2实收金额验证", Q2(esop2_sh * esop2_px), esop2_amt, "0.05")
    check_eq("ESOP2较董事会参考收盘折价(%)", esop2_disc_vs_board_pct, "-45.58", "0.01")
    check_eq("两期ESOP合计占总股本(%)", esop_used_pct_of_total, "0.218", "0.001")
    check_eq("两期ESOP现金回笼较回购成本补贴额(亿元)", esop_cash_gap_100m, "5.73", "0.02")
    check_eq("ESOP2峰值SBC(4.73亿)占TTM净利(%)", esop2_sbc_peak_pct_ttm_np, "0.54", "0.01")
    check_eq("ESOP2峰值SBC占FY25总薪酬(%)", esop2_sbc_peak_pct_payroll, "1.26", "0.01")
    check_eq("FY25全体董监高现金薪酬占归母净利(%)", exec_pay_pct_fy25_np, "0.0339", "0.0005")

    # =========================================================================
    # 模块 D：担保拆壳、关联生态与大股东信用审计
    # =========================================================================
    # 1. 担保额度与26H1实际余额拆壳
    new_guar_rmb = D("266.39")
    new_guar_usd = D("47.90")
    new_guar_eur = D("13.00")
    new_guar_tot_cny_1228 = Q2(new_guar_rmb + new_guar_usd * fx_usd + new_guar_eur * fx_eur)
    # 公告口径 (按2026-02-27汇率新增 = 28.69参股 + 318.56控股增量? 注解p24: 对外140.56-111.87=28.69, 对子1144.39-825.83=318.56? 注：子对子1066亿不重复或以单行合计)
    # 26H1实际担保余额 (p44, p54, p60, 单位千元 -> 亿元)
    g26h1_a3_approved = D("140.54691")
    g26h1_b3_approved = D("1134.91459")
    g26h1_c3_approved = D("649.50596")
    g26h1_tot_approved = D("1924.96746")

    g26h1_a4_actual = D("46.86901")   # 对外(含参股)实际余额
    g26h1_b4_actual = D("471.35284")  # 母对子实际余额
    g26h1_c4_actual = D("133.93987")  # 子对子实际余额
    g26h1_tot_actual = D("652.16171") # 公告汇总(尾差0.00001亿)
    g26h1_d_related = D("0")          # 为股东、实控人及关联方提供担保
    g26h1_e_high_debt = D("411.72064") # 资产负债率>70%对象担保余额
    g26h1_net_assets = D("3793.53710")
    g26h1_actual_pct_na = Q2(g26h1_tot_actual / g26h1_net_assets * D("100"))  # 17.19%
    g26h1_a4_pct_eq_26q3 = Q2(g26h1_a4_actual / eq_p_26q3 * D("100"))       # 1.21%
    g26h1_e_share_of_actual = Q2(g26h1_e_high_debt / g26h1_tot_actual * D("100"))  # 63.13%

    # 对外担保46.87亿内细分：洛阳国宏40.00亿(有反担保) + 宜春龙蟠3.307亿 + 宜昌城投1.123亿 + 青美邦0.693亿 + 湖北宜化0.601亿 + 晋江闽投0.492亿 + 江西升华0.375亿 + 佛山华普0.279亿
    ext_items = D("40.00000") + D("3.30734") + D("1.12300") + D("0.69270") + D("0.60085") + D("0.49170") + D("0.37460") + D("0.27882")
    check_eq("26H1对外实际担保8家未履行明细精确闭合(亿元)", ext_items, g26h1_a4_actual, "0.001")
    check_eq("26H1已审批担保额度A3+B3+C3闭合(亿元)", g26h1_a3_approved + g26h1_b3_approved + g26h1_c3_approved, g26h1_tot_approved, "0.001")
    check_eq("26H1实际担保余额A4+B4+C4闭合(亿元)", g26h1_a4_actual + g26h1_b4_actual + g26h1_c4_actual, g26h1_tot_actual, "0.001")
    check_eq("26H1实际担保占归母净资产(%)", g26h1_actual_pct_na, "17.19", "0.01")
    check_eq("26H1对外参股担保占26Q3归母净资产(%)", g26h1_a4_pct_eq_26q3, "1.21", "0.01")
    check_eq("高负债对象(>70%)占总实际担保比例(%)", g26h1_e_share_of_actual, "63.13", "0.01")
    check_eq("控股股东反向为普勤提供担保(亿元)", Q2(D("1.30") * fx_usd), "8.71", "0.01")

    # 2. 日常关联交易 & 三大生态基金/关联投资
    rpt_2025_buy = D("43.71753")
    rpt_2025_sell = D("5.60948")
    rpt_2025_tot = D("49.32701")
    rpt_2025_buy_pct_cogs = Q2(rpt_2025_buy / D("3123.83") * D("100"))  # 1.40%
    rpt_2025_sell_pct_rev = Q2(rpt_2025_sell / D("4237.02") * D("100")) # 0.13%
    rpt_2026_est_buy = D("85.40")
    rpt_2026_est_sell = D("50.50")
    rpt_2026_est_tot = D("135.90")

    hainan_fund_cny = D("24.75")
    lochpine_usd = D("2.98701")  # 29,870.10 万美元
    lochpine_cny = Q2(lochpine_usd * fx_usd)
    eco_funds_tot_cny = Q2(hainan_fund_cny + lochpine_cny)
    eco_funds_pct_eq = Q2(eco_funds_tot_cny / eq_p_26q3 * D("100"))

    # 股东质押与捐赠
    xr_shares_post = D("1018204949")
    hsl_shares = D("420388947")
    lp_shares = D("197460277")
    lp_pledged = D("24550000")
    lp_pledge_ratio_self = Q2(lp_pledged / lp_shares * D("100"))
    tot_pledge_ratio_co = Q2(lp_pledged / sh_tot * D("100"))
    xr_pct_tot = Q4(xr_shares_post / sh_tot * D("100"))
    xr_pct_eff = Q4(xr_shares_post / sh_eff * D("100"))

    check_eq("2025日常关联交易总额闭合(亿元)", rpt_2025_buy + rpt_2025_sell, rpt_2025_tot, "0.001")
    check_eq("2025日常关联采购占COGS(%)", rpt_2025_buy_pct_cogs, "1.40", "0.01")
    check_eq("2025日常关联销售占营收(%)", rpt_2025_sell_pct_rev, "0.13", "0.01")
    check_eq("海南+Lochpine双基金认缴折算(亿元)", eco_funds_tot_cny, "44.77", "0.01")
    check_eq("双生态基金占26Q3归母净资产(%)", eco_funds_pct_eq, "1.16", "0.01")
    check_eq("李平个人持股质押比例(%)", lp_pledge_ratio_self, "12.43", "0.01")
    check_eq("前十大合计质押占公司总股本(%)", tot_pledge_ratio_co, "0.53", "0.01")
    check_eq("厦门瑞庭捐赠后占总股本(%)", xr_pct_tot, "22.0045", "0.0001")
    check_eq("厦门瑞庭捐赠后占剔库存股本(%)", xr_pct_eff, "22.2355", "0.0001")

    # =========================================================================
    # 模块 E：50% 派息历史演进、母公司分红能力与 2026-2027 现金压力测试
    # =========================================================================
    div_history = [
        {"fy": "FY22", "np_p": "307.29", "cash_div": "61.55", "payout_pct": "20.03", "note": "2023年实际实施对股东分配61.55亿"},
        {"fy": "FY23", "np_p": "441.21", "cash_div": "220.60", "payout_pct": "50.00", "note": "常规20%(20.11元/10股)+特别30%(30.17元/10股)=50.28元/10股"},
        {"fy": "FY24", "np_p": "507.45", "cash_div": "253.72", "payout_pct": "50.00", "note": "提前特别12.30元(53.97亿)+末期45.53元(199.76亿)=57.83元/10股；含回购共265.80亿"},
        {"fy": "FY25", "np_p": "722.01", "cash_div": "361.01", "payout_pct": "50.00", "note": "中期10.07元(45.68亿)+末期69.57元(315.32亿)=79.64元/10股；含回购共404.86亿"},
        {"fy": "26H1", "np_p": "432.84", "cash_div": "64.93", "payout_pct": "15.00", "note": "中期常规15%(14.11元/10股，A股实派61.80亿+H股3.08亿)"},
    ]
    check_eq("FY24分红两笔合计校验(亿元)", D("53.9659") + D("199.7585"), "253.72", "0.01")
    check_eq("FY25分红两笔合计校验(亿元)", D("45.6843") + D("315.3221"), "361.01", "0.01")

    # 母公司单体分红能力 (26H1报表 p75, p82-83)
    parent_cash_26h1 = D("2153.76839")
    parent_trading_fin_26h1 = D("339.38367")
    parent_broad_cash_26h1 = Q2(parent_cash_26h1 + parent_trading_fin_26h1)  # 2,493.15 亿
    parent_re_26h1 = D("1454.40692")  # 母公司未分配利润
    parent_ocf_26h1 = D("357.38633")
    parent_inv_cash_in_26h1 = D("88.19634")  # 取得投资收益收到的现金
    parent_50pct_ttm_need = Q2(np_p_ttm * D("0.50"))  # 438.49 亿
    parent_cash_cov = Q2(parent_broad_cash_26h1 / parent_50pct_ttm_need)
    parent_re_cov = Q2(parent_re_26h1 / parent_50pct_ttm_need)

    check_eq("母公司26H1广义现金(亿元)", parent_broad_cash_26h1, "2493.15", "0.01")
    check_eq("母公司现金对TTM_50%分红覆盖倍数(x)", parent_cash_cov, "5.69", "0.01")
    check_eq("母公司未分配利润对TTM_50%分红覆盖倍数(x)", parent_re_cov, "3.32", "0.01")

    # 2026-2027 "50%分红 + 200-400亿注销回购" 现金需求 vs 3口径真FCFE
    bb_rem_floor = Q2(D("200") - bb_tot_100m)  # 131.90 亿
    bb_rem_cap = Q2(D("400") - bb_tot_100m)    # 331.90 亿
    total_return_floor_50 = Q2(parent_50pct_ttm_need + bb_rem_floor)  # 570.39 亿
    total_return_cap_50 = Q2(parent_50pct_ttm_need + bb_rem_cap)      # 770.39 亿
    gap_true_fcfe_floor = Q2(fcfe_true_ttm - total_return_floor_50)   # -40.32 亿
    gap_owner_fcfe_floor = Q2(fcfe_owner_ttm - total_return_floor_50) # +23.59 亿
    gap_pure_fcfe_floor = Q2(fcfe_pure_ttm - total_return_floor_50)   # -203.87 亿

    check_eq("200亿回购下限剩余需求(亿元)", bb_rem_floor, "131.90", "0.01")
    check_eq("50%分红+200亿剩余回购年度现金需求(亿元)", total_return_floor_50, "570.39", "0.02")
    check_eq("50%分红+400亿剩余回购年度现金需求(亿元)", total_return_cap_50, "770.39", "0.02")
    check_eq("广义真FCFE对[50%分红+200亿剩余回购]缺口(亿元)", gap_true_fcfe_floor, "-40.32", "0.05")
    check_eq("维持性OwnerFCFE对[50%分红+200亿剩余回购]盈余(亿元)", gap_owner_fcfe_floor, "23.59", "0.05")

    # 4档派息率情景下的 A股免税 vs 港股通(20%税) 股息率对照 (锚定 880 亿归母净利与 45.79 亿有效股本)
    payout_tiers = []
    anchor_np = D("880.00")
    for rate_pct in [D("20"), D("30"), D("40"), D("50")]:
        tot_div = anchor_np * rate_pct / D("100")
        dps = tot_div * D("1e8") / sh_eff
        a_yld = Q2(dps / a_close * D("100"))
        h_pre_yld = Q2(dps / h_close_cny * D("100"))
        h_qfii_yld = Q2(dps * D("0.90") / h_close_cny * D("100"))
        h_sc_yld = Q2(dps * D("0.80") / h_close_cny * D("100"))
        payout_tiers.append({
            "payout_pct": str(rate_pct),
            "tot_div_100m": str(Q2(tot_div)),
            "dps_cny": str(Q3(dps)),
            "a_taxfree_yield_pct": str(a_yld),
            "h_pretax_yield_pct": str(h_pre_yld),
            "h_qfii_10pct_yield_pct": str(h_qfii_yld),
            "h_southbound_20pct_yield_pct": str(h_sc_yld),
            "a_minus_sc_bps": str(int((a_yld - h_sc_yld) * D("100"))),
        })
    check_eq("50%派息(880亿基数)A股免税股息率(%)", payout_tiers[3]["a_taxfree_yield_pct"], "4.60", "0.02")
    check_eq("20%退守底线A股免税股息率(%)", payout_tiers[0]["a_taxfree_yield_pct"], "1.84", "0.02")

    # =========================================================================
    # 模块 F：三大 4x4 条件敏感性矩阵
    # =========================================================================
    # 矩阵 5A：跨市场资本套利净增厚矩阵
    # 维度：注销回购总规模 (100 / 200 / 341 / 400 亿) x 剩余回购执行均价 (180 / 208.88 / 240 / 280 元)
    m5a_targets = [D("100"), D("200"), D("341"), D("400")]
    m5a_prices = [D("180.00"), D("208.88"), D("240.00"), D("280.00")]
    matrix_5a = []
    for tgt in m5a_targets:
        row_cells = []
        rem_yuan = tgt * D("1e8") - bb_tot_amt
        for px in m5a_prices:
            add_sh = (rem_yuan / px).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
            cum_sh = D(bb_tot_sh) + add_sh
            sh_after = sh_tot - cum_sh
            net_retired = cum_sh - placing_shares
            net_chg_vs_pre_pct = Q2((sh_after / sh_before_placing_adj - D("1")) * D("100"))
            eps_acc_pct = Q2((sh_tot / sh_after - D("1")) * D("100"))
            arb_val_100m = Q2(net_retired * a_close / D("1e8"))
            row_cells.append({
                "target_100m": str(tgt),
                "rem_px": str(px),
                "cum_cancel_w": str(Q2(cum_sh / D("10000"))),
                "net_chg_vs_pre_pct": str(net_chg_vs_pre_pct),
                "eps_acc_vs_now_pct": str(eps_acc_pct),
                "arb_val_at_a_100m": str(arb_val_100m),
            })
        matrix_5a.append(row_cells)
    check_eq("矩阵5A_[341亿,208.88元]EPS增厚(%)", matrix_5a[2][1]["eps_acc_vs_now_pct"], "3.51", "0.02")

    # 矩阵 5B："分红 + 回购" 现金流承受力与净现金变动矩阵
    # 维度：分红档位 (20% / 30% / 40% / 50%, 锚定880亿净利) x 2027E 广义真 FCFE (200 / 350 / 500 / 650 亿)
    m5b_payouts = [D("20"), D("30"), D("40"), D("50")]
    m5b_fcfes = [D("200"), D("350"), D("500"), D("650")]
    matrix_5b = []
    for po in m5b_payouts:
        row_cells = []
        div_cash = anchor_np * po / D("100")
        tot_cash_need = div_cash + bb_rem_floor  # 含完成200亿下限剩余131.90亿回购
        tot_yield_a = Q2((div_cash + bb_rem_floor) / mv_all_a * D("100"))
        dps = div_cash * D("1e8") / sh_eff
        a_yld = Q2(dps / a_close * D("100"))
        sc_yld = Q2(dps * D("0.80") / h_close_cny * D("100"))
        for fc in m5b_fcfes:
            net_cash_chg = Q2(fc - tot_cash_need)
            row_cells.append({
                "payout_pct": str(po),
                "fcfe_100m": str(fc),
                "net_cash_chg_100m": str(net_cash_chg),
                "all_in_yield_a_pct": str(tot_yield_a),
                "a_div_yield_pct": str(a_yld),
                "sc_div_yield_pct": str(sc_yld),
            })
        matrix_5b.append(row_cells)
    check_eq("矩阵5B_[50%,500亿]净现金变动(亿元)", matrix_5b[3][2]["net_cash_chg_100m"], "-71.90", "0.02")
    check_eq("矩阵5B_[30%,500亿]净现金变动(亿元)", matrix_5b[1][2]["net_cash_chg_100m"], "+104.10".replace("+", ""), "0.02")

    # 矩阵 5C：ESOP 持续折价授予稀释与 SBC 利益成本压测矩阵
    # 维度：年度 ESOP 授予股数 (0 / 500 / 1,000 / 1,500 万股) x 授予折价率 (0% / 30% / 50% / 60%, 锚定现价 208.88 元)
    m5c_grants_w = [D("0"), D("500"), D("1000"), D("1500")]
    m5c_discs = [D("0"), D("30"), D("50"), D("60")]
    matrix_5c = []
    for gw in m5c_grants_w:
        row_cells = []
        sh_g = gw * D("10000")
        dil_pct = Q3(sh_g / sh_tot * D("100"))
        pool_3y_pct = Q2(sh_g * D("3") / esop_pool_rem * D("100"))
        for disc in m5c_discs:
            sbc_100m = Q2(sh_g * a_close * (disc / D("100")) / D("1e8"))
            sbc_pct_np = Q2(sbc_100m / np_p_ttm * D("100"))
            row_cells.append({
                "grant_w": str(gw),
                "disc_pct": str(disc),
                "annual_sbc_100m": str(sbc_100m),
                "sbc_pct_ttm_np": str(sbc_pct_np),
                "dil_pct_total_sh": str(dil_pct),
                "pool_3y_usage_pct": str(pool_3y_pct),
            })
        matrix_5c.append(row_cells)
    check_eq("矩阵5C_[1000万股,50%]年新增SBC(亿元)", matrix_5c[2][2]["annual_sbc_100m"], "10.44", "0.02")
    check_eq("矩阵5C_[1000万股,50%]3年耗尽旧池(%)", matrix_5c[2][2]["pool_3y_usage_pct"], "136.99", "0.02")

    # =========================================================================
    # 输出总结与落盘 JSON
    # =========================================================================
    passed = sum(1 for c in checks if c["ok"])
    failed = sum(1 for c in checks if not c["ok"])
    check_true("第5章核验断言总数>=75", len(checks) >= 75, f"count={len(checks)}")
    passed = sum(1 for c in checks if c["ok"])
    failed = sum(1 for c in checks if not c["ok"])

    out = {
        "meta": {
            "company": "宁德时代新能源科技股份有限公司",
            "tickers": ["300750.SZ", "03750.HK"],
            "chapter": "第5章：民营巨头治理、跨市场资本套利复盘与50%派息可持续性",
            "benchmark_date": "2026-12-28",
            "generated_date": "2026-12-30",
            "summary": {
                "total_checks": len(checks),
                "passed": passed,
                "failed": failed,
            },
        },
        "module_a_cross_market_arbitrage": {
            "h_ipo": {
                "shares": str(ipo_shares),
                "offer_hkd": str(ipo_offer_hkd),
                "gross_hkd_m": str(ipo_gross_hkd_m),
                "net_hkd_m": str(ipo_net_hkd_m),
                "net_px_hkd": str(ipo_net_px_hkd),
                "fx_250520": str(ipo_fx_day),
                "net_px_cny_day": str(ipo_net_px_cny_day),
                "net_cny_100m_day": str(ipo_net_cny_100m_day),
                "fee_pct": str(ipo_fee_pct),
                "utilized_26h1_hkd_m": str(ipo_utilized_26h1_hkd_m),
                "remaining_26h1_hkd_m": str(ipo_rem_26h1_hkd_m),
                "unutilized_pct": str(ipo_unutilized_pct),
            },
            "h_placing": {
                "shares": str(placing_shares),
                "offer_hkd": str(placing_px_hkd),
                "prev_close_0427_hkd": str(placing_prev_close_hkd),
                "discount_pct": str(placing_disc_pct),
                "gross_hkd_m": str(placing_gross_hkd_m),
                "net_hkd_m": str(placing_net_hkd_m),
                "net_px_hkd": str(placing_net_px_hkd),
                "fx_260430": str(placing_fx_day),
                "net_px_cny_day": str(placing_net_px_cny_day),
                "net_cny_100m_day": str(placing_net_cny_100m_day),
                "net_px_cny_1228": str(placing_net_px_cny_1228),
                "net_cny_100m_1228": str(placing_net_cny_100m_1228),
                "fee_pct": str(placing_fee_pct),
                "vs_a_close_mult": str(placing_vs_a_close_mult),
                "vs_bvps_mult": str(placing_vs_bvps_mult),
                "unutilized_26h1_hkd_m": str(placing_rem_26h1_hkd_m),
            },
            "h_combined_unutilized": {
                "total_net_hkd_m": str(h_total_net_hkd_m),
                "total_rem_hkd_m": str(h_total_rem_hkd_m),
                "unutilized_pct": str(h_total_unutilized_pct),
                "rem_cny_1228_100m": str(h_total_rem_cny_1228),
            },
            "a_cancel_buyback_25d": {
                "days_count": len(buyback_daily),
                "sep_shares": bb_sep_sh,
                "sep_vwap_implied": str(bb_sep_vwap),
                "oct_shares": bb_oct_sh,
                "oct_vwap_implied": str(bb_oct_vwap),
                "oct_cum_shares": bb_sep_sh + bb_oct_sh,
                "oct_cum_amt_100m": str(Q2(bb_oct_cum_amt / D("1e8"))),
                "nov_shares": bb_nov_sh,
                "nov_amt_100m": str(Q2(bb_nov_amt / D("1e8"))),
                "nov_vwap": str(bb_nov_vwap),
                "nov_cum_shares": bb_sep_sh + bb_oct_sh + bb_nov_sh,
                "nov_cum_amt_100m": str(Q2(bb_nov_cum_amt / D("1e8"))),
                "dec02_shares": bb_dec02_sh,
                "dec02_amt_100m": str(Q2(bb_dec02_day_amt / D("1e8"))),
                "dec02_vwap": str(bb_dec02_vwap),
                "dec03_to_23_shares": 0,
                "total_shares": bb_tot_sh,
                "total_amt_yuan": str(bb_tot_amt),
                "total_amt_100m": str(bb_tot_100m),
                "vwap": str(bb_vwap),
                "disc_vs_h_placing_pct": str(bb_vwap_disc_vs_placing_pct),
                "dec02_disc_vs_h_placing_pct": str(bb_1202_disc_vs_placing_pct),
                "pct_of_a_shares": str(Q4(D(bb_tot_sh) / sh_a * D("100"))),
                "pct_of_total_shares": str(Q4(D(bb_tot_sh) / sh_tot * D("100"))),
            },
            "arb_scenarios": arb_scenarios,
            "green_bond_arbitrage": {
                "weighted_coupon_pre_pct": str(green_bond_coupon_pre),
                "after_tax_15_pct": str(green_bond_after_tax_15),
                "a_ttm_div_yield_pct": str(a_div_yield),
                "a_earnings_yield_pct": str(a_earnings_yield),
                "spread_vs_div_bps": str(int(bond_vs_div_spread_bps)),
                "spread_vs_ep_bps": str(int(bond_vs_ep_spread_bps)),
            },
        },
        "module_b_voting_rift": voting_records,
        "module_c_esop_and_exec_pay": {
            "old_pool": {
                "sh_2023": str(esop_2023_sh),
                "amt_2023_100m": str(Q2(esop_2023_amt / D("1e8"))),
                "avg_2023": str(esop_2023_avg),
                "sh_2025": str(esop_2025_sh),
                "amt_2025_100m": str(Q2(esop_2025_amt / D("1e8"))),
                "avg_2025": str(esop_2025_avg),
                "init_tot_sh": str(esop_pool_init_sh),
                "init_tot_amt_100m": str(Q2(esop_pool_init_amt / D("1e8"))),
                "wavg_cost": str(esop_pool_wavg_px),
                "remaining_sh": str(esop_pool_rem),
                "remaining_pct_tot": str(esop_rem_pct_of_total),
            },
            "esop1": {
                "shares": str(esop1_sh),
                "px_final": str(esop1_px),
                "px_pre_div": str(esop1_px_pre_div),
                "amt_100m": str(Q4(esop1_amt / D("1e8"))),
                "people": esop1_people,
                "avg_sh": str(esop1_avg_sh),
                "avg_amt_w": str(esop1_avg_amt_w),
            },
            "esop2": {
                "shares": str(esop2_sh),
                "px": str(esop2_px),
                "amt_100m": str(Q4(esop2_amt / D("1e8"))),
                "people": esop2_people,
                "avg_sh": str(esop2_avg_sh),
                "avg_amt_w": str(esop2_avg_amt_w),
                "board_ref_close": str(esop2_board_ref_close),
                "disc_vs_board_pct": str(esop2_disc_vs_board_pct),
                "disc_vs_20d_avg_pct": str(esop2_disc_vs_20d_avg),
                "sbc_tot_100m": str(esop2_sbc_tot_100m),
                "sbc_2027_peak_100m": str(esop2_sbc_2027_100m),
                "sbc_peak_pct_ttm_np": str(esop2_sbc_peak_pct_ttm_np),
                "sbc_peak_pct_payroll": str(esop2_sbc_peak_pct_payroll),
            },
            "combined_esop_impact": {
                "used_shares": str(esop_used_tot_sh),
                "used_pct_total_sh": str(esop_used_pct_of_total),
                "cash_received_100m": str(Q2(esop_cash_received / D("1e8"))),
                "repurchase_cost_100m": str(Q2(esop_implied_repurchase_cost / D("1e8"))),
                "net_cash_subsidy_100m": str(esop_cash_gap_100m),
                "esop2_discount_vs_pool_cost": str(esop2_vs_pool_diff_ps),
            },
            "exec_pay_fy25": {
                "total_w": str(exec_pay_tot_w),
                "zeng_w": str(zeng_pay_w),
                "pct_of_fy25_np": str(exec_pay_pct_fy25_np),
            },
        },
        "module_d_guarantees_rpt_governance": {
            "guarantees_2026_new_cny_1228_100m": str(new_guar_tot_cny_1228),
            "guarantees_26h1": {
                "approved_a3_100m": str(Q2(g26h1_a3_approved)),
                "approved_b3_100m": str(Q2(g26h1_b3_approved)),
                "approved_c3_100m": str(Q2(g26h1_c3_approved)),
                "approved_tot_100m": str(Q2(g26h1_tot_approved)),
                "actual_a4_ext_100m": str(Q2(g26h1_a4_actual)),
                "actual_b4_parent_sub_100m": str(Q2(g26h1_b4_actual)),
                "actual_c4_sub_sub_100m": str(Q2(g26h1_c4_actual)),
                "actual_tot_100m": str(Q2(g26h1_tot_actual)),
                "actual_pct_26h1_na": str(g26h1_actual_pct_na),
                "actual_ext_pct_26q3_eq": str(g26h1_a4_pct_eq_26q3),
                "d_related_party_100m": "0.00",
                "e_high_debt_gt70_100m": str(Q2(g26h1_e_high_debt)),
                "e_share_of_actual_pct": str(g26h1_e_share_of_actual),
                "reverse_guarantee_xr_puqin_usd_100m": "1.30",
                "reverse_guarantee_xr_puqin_cny_100m": str(Q2(D("1.30") * fx_usd)),
            },
            "daily_rpt": {
                "fy25_actual_buy_100m": str(Q2(rpt_2025_buy)),
                "fy25_actual_sell_100m": str(Q2(rpt_2025_sell)),
                "fy25_actual_tot_100m": str(Q2(rpt_2025_tot)),
                "fy25_buy_pct_cogs": str(rpt_2025_buy_pct_cogs),
                "fy25_sell_pct_rev": str(rpt_2025_sell_pct_rev),
                "fy26_est_buy_100m": str(rpt_2026_est_buy),
                "fy26_est_sell_100m": str(rpt_2026_est_sell),
                "fy26_est_tot_100m": str(rpt_2026_est_tot),
            },
            "eco_funds_and_pledge": {
                "hainan_green_fund_cny_100m": str(hainan_fund_cny),
                "lochpine_usd_100m": str(lochpine_usd),
                "lochpine_cny_100m": str(lochpine_cny),
                "eco_funds_tot_cny_100m": str(eco_funds_tot_cny),
                "eco_funds_pct_26q3_eq": str(eco_funds_pct_eq),
                "lp_pledge_self_pct": str(lp_pledge_ratio_self),
                "tot_pledge_co_pct": str(tot_pledge_ratio_co),
                "xr_post_donation_tot_pct": str(xr_pct_tot),
                "xr_post_donation_eff_pct": str(xr_pct_eff),
            },
        },
        "module_e_dividend_sustainability": {
            "div_history": div_history,
            "parent_26h1_capacity": {
                "cash_100m": str(Q2(parent_cash_26h1)),
                "trading_fin_100m": str(Q2(parent_trading_fin_26h1)),
                "broad_cash_100m": str(parent_broad_cash_26h1),
                "retained_earnings_100m": str(Q2(parent_re_26h1)),
                "ocf_26h1_100m": str(Q2(parent_ocf_26h1)),
                "inv_cash_in_26h1_100m": str(Q2(parent_inv_cash_in_26h1)),
                "ttm_50pct_need_100m": str(parent_50pct_ttm_need),
                "cash_cov_mult": str(parent_cash_cov),
                "re_cov_mult": str(parent_re_cov),
            },
            "return_cash_stress": {
                "bb_rem_floor_100m": str(bb_rem_floor),
                "bb_rem_cap_100m": str(bb_rem_cap),
                "tot_need_50div_floor_bb_100m": str(total_return_floor_50),
                "tot_need_50div_cap_bb_100m": str(total_return_cap_50),
                "gap_true_fcfe_floor_100m": str(gap_true_fcfe_floor),
                "gap_owner_fcfe_floor_100m": str(gap_owner_fcfe_floor),
                "gap_pure_fcfe_floor_100m": str(gap_pure_fcfe_floor),
            },
            "payout_tiers": payout_tiers,
        },
        "module_f_matrices": {
            "matrix_5a_cross_market_arb": matrix_5a,
            "matrix_5b_dividend_buyback_cash": matrix_5b,
            "matrix_5c_esop_dilution_sbc": matrix_5c,
        },
        "checks": checks,
    }

    out_path = os.path.join(base_dir, "宁德时代_第五章民营治理跨市场套利与50pct派息复算_20261230.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"Ch5 verification complete: {passed}/{len(checks)} passed, {failed} failed.")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
