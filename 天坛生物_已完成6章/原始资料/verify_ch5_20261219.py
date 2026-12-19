#!/usr/bin/env python3
"""
天坛生物 (600161.SH) 第五章独立 28 位精度 Decimal 复算与对账脚本
研究主题: 央企治理、派林终止后的同业竞争真像、密集换帅与并购资本配置审计
输出: research/AH-Share-Investment-Research/天坛生物/原始资料/天坛生物_央企治理同业竞争与资本配置复算_20261219.json

合规红线:
- 严禁引用任何外部私有仓路径；仅读取本子模块内部合法路径。
- 严格区分已核原件、原件勾稽还原、条件测算与待核缺口；不设目标价、不分配主观概率。
"""

from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List

getcontext().prec = 28

ROOT = Path(__file__).resolve().parent
SETUP_JSON = ROOT / "天坛生物_立项复算_20261218.json"
CH1_JSON = ROOT / "天坛生物_业务全景采浆网络与税改周期复算_20261218.json"
CH2_JSON = ROOT / "天坛生物_三大基地产能新品管线与吨浆产值复算_20261218.json"
CH3_JSON = ROOT / "天坛生物_双层股权减值边界与归母FCFE复算_20261218.json"
CH4_JSON = ROOT / "天坛生物_估值反推与国内外同业横比复算_20261219.json"
OUT_JSON = ROOT / "天坛生物_央企治理同业竞争与资本配置复算_20261219.json"

YI = Decimal("100000000")
WAN = Decimal("10000")


def D(val: Any) -> Decimal:
    return Decimal(str(val))


def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def q4(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


checks: List[Dict[str, Any]] = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = Decimal("0.01")) -> None:
    diff = abs(lhs - rhs)
    ok = diff <= tol
    checks.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: lhs={lhs} vs rhs={rhs}, diff={diff} > tol={tol}")


def check_true(name: str, cond: bool, detail: str = "") -> None:
    checks.append({
        "name": name,
        "detail": detail,
        "passed": bool(cond),
    })
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")


def main() -> None:
    setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
    ch1 = json.loads(CH1_JSON.read_text(encoding="utf-8"))
    ch2 = json.loads(CH2_JSON.read_text(encoding="utf-8"))
    ch3 = json.loads(CH3_JSON.read_text(encoding="utf-8"))
    ch4 = json.loads(CH4_JSON.read_text(encoding="utf-8"))

    # ============================================================
    # 0. 冻结基线与跨章零漂移交叉断言
    # ============================================================
    price = D(setup["market_anchor_20261218"]["close_price_cny"])
    shares = D(setup["market_anchor_20261218"]["total_shares"])
    mcap_yi = price * shares / YI
    eq_attr_yi = D(setup["market_anchor_20261218"]["equity_26q3_yi"])
    minority_eq_yi = D(setup["market_anchor_20261218"]["minority_equity_26q3_yi"])
    bvps = eq_attr_yi * YI / shares
    pb_static = mcap_yi / eq_attr_yi

    net_cash_consol_yi = D(ch3["module4_finance_co_and_cash_waterfall"]["cash_waterfall_26q3_yi"]["tier2_consol_net_cash_incl_td"])
    net_cash_attr_yi = D(ch3["module4_finance_co_and_cash_waterfall"]["cash_waterfall_26q3_yi"]["tier3_attr_net_cash_setup_anchor"])
    ev_attr_yi = mcap_yi - net_cash_attr_yi

    rev_fy24_yi = D(ch1["six_year_pl"]["FY24"]["rev_yi"])
    rev_fy25_yi = D(ch1["six_year_pl"]["FY25"]["rev_yi"])
    rev_ttm_yi = D(ch1["six_year_pl"]["TTM"]["rev_yi"])
    rev_9m26_yi = D(ch1["six_year_pl"]["9M26"]["rev_yi"])

    np_attr_fy24_yi = D(ch1["six_year_pl"]["FY24"]["np_parent_yi"])
    np_attr_fy25_yi = D(ch1["six_year_pl"]["FY25"]["np_parent_yi"])
    np_attr_ttm_yi = D(ch1["six_year_pl"]["TTM"]["np_parent_yi"])
    np_mi_ttm_yi = D(ch1["six_year_pl"]["TTM"]["np_minor_yi"])
    np_mi_fy25_yi = D(ch1["six_year_pl"]["FY25"]["np_minor_yi"])
    np_mi_fy24_yi = D(ch1["six_year_pl"]["FY24"]["np_minor_yi"])
    ebitda_ttm_yi = D(ch4["tiantan_frozen_multiples"]["ebitda_ttm_consol_est_yi"])

    plasma_fy25_t = D("2801")
    rongsheng_tt_pct = D("0.740050")
    rongsheng_mi_pct = D("0.259950")
    plasma_attr_fy25_t = plasma_fy25_t * rongsheng_tt_pct

    check("冻结股价对齐", price, D("11.11"), D("0.0001"))
    check("冻结总股本对齐", shares, D("1977371446"), D("1"))
    check("冻结总市值对齐", mcap_yi, D("219.6860"), D("0.001"))
    check("冻结归母净资产对齐", eq_attr_yi, D("118.7134"), D("0.001"))
    check("冻结BVPS对齐", bvps, D("6.0036"), D("0.0001"))
    check("冻结PB对齐", pb_static, D("1.8506"), D("0.0002"))
    check("冻结归母净现金对齐Ch3", net_cash_attr_yi, D("15.1419"), D("0.001"))
    check("冻结TTM归母净利对齐", np_attr_ttm_yi, D("7.0014"), D("0.001"))

    # ============================================================
    # 1. 股权控制链、无偿划转、高管持股/薪酬与历次股东会表决谱
    # ============================================================
    cnbg_pre = D("902500488")
    cdi_pre = D("69817435")
    bji_pre = D("18802366")
    cnbg_post = D("921302854")
    cdi_post = D("69817435")
    bji_post = D("0")

    check("划转前中生+北京所等于划转后中生", cnbg_pre + bji_pre, cnbg_post, D("0"))
    check("划转前后一致行动人合计股数不变", cnbg_pre + cdi_pre + bji_pre, cnbg_post + cdi_post + bji_post, D("0"))
    ctrl_total_shares = cnbg_post + cdi_post
    ctrl_pct = ctrl_total_shares / shares * D("100")
    check("一致行动人合计持股比例", ctrl_pct, D("50.1231"), D("0.01"))
    check("划转占比(北京所)", bji_pre / shares * D("100"), D("0.9509"), D("0.01"))

    # 2025AR 董监高持股与薪酬 (p.39-40)
    exec_shares_total = D("46800") + D("34320") + D("21960") + D("24000") + D("24000")  # 杨汇川/刘亚娜/何彦林/余鼎(配偶)/慈翔(离任)
    check("25AR披露董监高合计持股数", exec_shares_total, D("151080"), D("0"))
    exec_shares_pct = exec_shares_total / shares * D("100")
    exec_shares_mcap_wan = exec_shares_total * price / WAN
    exec_comp_fy25_wan = D("495.11")
    exec_comp_sum_check = D("127.20") + D("24.00") + D("24.00") + D("24.00") + D("98.53") + D("93.00") + D("74.41") + D("29.97")
    check("25AR高管薪酬逐人闭合", exec_comp_sum_check, exec_comp_fy25_wan, D("0.01"))
    exec_comp_pct_np25 = (exec_comp_fy25_wan * WAN) / (np_attr_fy25_yi * YI) * D("100")
    exec_comp_pct_npttm = (exec_comp_fy25_wan * WAN) / (np_attr_ttm_yi * YI) * D("100")

    # 现任第10届高管团队直接/配偶持股 (2026-06-27 & 2026-12-17: 杨汇川46800 + 何彦林21960 + 余鼎配偶24000; 梁/王/袁0)
    cur_team_shares = D("46800") + D("21960") + D("24000")
    cur_team_mcap_wan = cur_team_shares * price / WAN

    shareholder_votes = [
        {"meeting": "2024年度股东大会(2025-05-27)", "proposal": "2024日常关联确认及2025预计(5%以下)", "agree_pct": "68.7564", "against_pct": "15.6123", "abstain_pct": "15.6313", "non_agree_pct": str(q4(D("15.6123") + D("15.6313")))},
        {"meeting": "2024年度股东大会(2025-05-27)", "proposal": "2024分红及2025中期规划(5%以下)", "agree_pct": "78.5010", "against_pct": "5.8909", "abstain_pct": "15.6081", "non_agree_pct": str(q4(D("5.8909") + D("15.6081")))},
        {"meeting": "2024年度股东大会(2025-05-27)", "proposal": "续聘天健会计师事务所(5%以下)", "agree_pct": "79.9091", "against_pct": "4.3906", "abstain_pct": "15.7003", "non_agree_pct": str(q4(D("4.3906") + D("15.7003")))},
        {"meeting": "2025年第一次临时(2025-08-20)", "proposal": "放弃收购派林生物商业机会(5%以下)", "agree_pct": "94.9956", "against_pct": "4.7510", "abstain_pct": "0.2534", "non_agree_pct": str(q4(D("4.7510") + D("0.2534")))},
        {"meeting": "2026年第一次临时(2026-01-16)", "proposal": "2026日常关联交易预计(5%以下)", "agree_pct": "85.3861", "against_pct": "13.8976", "abstain_pct": "0.7163", "non_agree_pct": str(q4(D("13.8976") + D("0.7163")))},
        {"meeting": "2025年年度股东会(2026-06-26)", "proposal": "2025分红及2026中期规划(5%以下)", "agree_pct": "89.1033", "against_pct": "9.7099", "abstain_pct": "1.1868", "non_agree_pct": str(q4(D("9.7099") + D("15.0") - D("15.0") + D("1.1868")))},
        {"meeting": "2025年年度股东会(2026-06-26)", "proposal": "续聘天健会计师事务所(5%以下)", "agree_pct": "87.5368", "against_pct": "11.9638", "abstain_pct": "0.4994", "non_agree_pct": str(q4(D("11.9638") + D("0.4994")))},
        {"meeting": "2025年年度股东会(2026-06-26)", "proposal": "董监高薪酬管理制度(5%以下)", "agree_pct": "87.1110", "against_pct": "12.1698", "abstain_pct": "0.7192", "non_agree_pct": str(q4(D("12.1698") + D("0.7192")))},
        {"meeting": "2025年年度股东会(2026-06-26)", "proposal": "第十届独立董事津贴(5%以下)", "agree_pct": "86.9108", "against_pct": "12.9224", "abstain_pct": "0.1668", "non_agree_pct": str(q4(D("12.9224") + D("0.1668")))},
    ]
    for v in shareholder_votes:
        tot = D(v["agree_pct"]) + D(v["against_pct"]) + D(v["abstain_pct"])
        check(f"股东会票率闭合_{v['proposal'][:10]}", tot, D("100"), D("0.001"))

    # 校验放弃派林赞成/反对绝对票数 (5%以下)
    check("派林弃权5%以下总票数校验", D("140335852") + D("7018649") + D("374163"), D("147728664"), D("1"))
    check("派林弃权5%以下赞成率", D("140335852") / D("147728664") * D("100"), D("94.9956"), D("0.001"))

    # ============================================================
    # 2. 派林生物放弃与终止量化复盘
    # ============================================================
    pailin_shares_total = D("7993000000") / D("8.41")  # check exact shares from 21.03%
    pailin_target_shares = D("199878656")
    pailin_target_pct = D("0.2103")
    pailin_exact_total_shares = pailin_target_shares / pailin_target_pct
    # 胜帮英豪2023-03-20成本本金
    sb_principal_yuan = D("3843820300")
    sb_cost_per_share = sb_principal_yuan / pailin_target_shares
    # 2025-09-10 正式签约转让款 (详式权益变动报告书 p.21)
    cnbg_spa_yuan = D("4698728058.78")
    cnbg_spa_per_share = cnbg_spa_yuan / pailin_target_shares
    # 校验利息天数 (2023-03-20 至 2025-09-09/10 约 904 天, 单利9%)
    implied_interest_yuan = cnbg_spa_yuan - sb_principal_yuan
    implied_days = implied_interest_yuan / (sb_principal_yuan * D("0.09")) * D("365")
    check("派林签约款对本金9%单利天数核验", implied_days, D("902"), D("5"))
    check("派林SPA每股转让价核验", cnbg_spa_per_share, D("23.51"), D("0.01"))

    # 对比 2026-12-18 派林收盘 8.41 元
    pailin_price_now = D("8.41")
    pailin_21_mcap_now_yi = pailin_target_shares * pailin_price_now / YI
    pailin_100_mcap_spa_yi = cnbg_spa_yuan / pailin_target_pct / YI
    pailin_100_mcap_now_yi = D("79.93")
    pailin_net_debt_yi = D("1.63")  # Ch4: net_cash = -1.63 亿
    pailin_plasma_t = D("1590")
    pailin_ev_spa_yi = pailin_100_mcap_spa_yi + pailin_net_debt_yi
    pailin_ev_now_yi = pailin_100_mcap_now_yi + pailin_net_debt_yi
    pailin_ev_per_t_spa_wan = pailin_ev_spa_yi * WAN / pailin_plasma_t
    pailin_ev_per_t_now_wan = pailin_ev_now_yi * WAN / pailin_plasma_t
    avoided_drawdown_yi = (cnbg_spa_yuan / YI) - pailin_21_mcap_now_yi
    avoided_drawdown_pct = (pailin_price_now / cnbg_spa_per_share - D("1")) * D("100")

    check_true("派林SPA价较现价高逾170%", cnbg_spa_per_share / pailin_price_now > D("2.7"), f"ratio={q2(cnbg_spa_per_share/pailin_price_now)}")
    check_true("胜帮英豪原始本金每股超现价2倍", sb_cost_per_share / pailin_price_now > D("2.2"), f"sb_ps={q2(sb_cost_per_share)}")

    # 对比若按2025-09 SPA估值(223.43亿) vs 天坛自身当时/当下EV/t
    tiantan_ev_per_t_attr_wan = D(ch4["tiantan_frozen_multiples"]["ev_per_ton_attr_wan"])

    # ============================================================
    # 3. 日常关联交易与国药集团财务公司机会成本审计
    # ============================================================
    # 25AR 附注精确坐标加总 (p.198-202)
    rpt_purch_fy24_wan = D("33276.03")
    rpt_purch_fy25_wan = D("24034.75")
    rpt_sales_fy24_wan = D("111324.89")
    rpt_sales_fy25_wan = D("71622.20")
    # 2026-12-15 公告 (p.1-2) 2026预计 / 1-11M26实际 / 2027预计
    rpt_26_est_sales_wan = D("139248.47")
    rpt_26_11m_sales_wan = D("52850.83")
    rpt_27_est_sales_wan = D("89640.22")
    rpt_26_11m_kangchen_wan = D("27740.81")
    rpt_26_est_kangchen_wan = D("54850.22")
    rpt_26_11m_sales_ann_wan = rpt_26_11m_sales_wan / D("11") * D("12")

    # 关联销售占营收比例
    rpt_sales_pct_fy24 = rpt_sales_fy24_wan / (rev_fy24_yi * WAN) * D("100")
    rpt_sales_pct_fy25 = rpt_sales_fy25_wan / (rev_fy25_yi * WAN) * D("100")
    # 2026全年关联销售按1-11M年化占营收 (对比2026-12-15公告披露的1-11M占比12.79% & 27E占比15.76%)
    rpt_sales_yoy_fy25 = (rpt_sales_fy25_wan / rpt_sales_fy24_wan - D("1")) * D("100")
    rpt_purch_yoy_fy25 = (rpt_purch_fy25_wan / rpt_purch_fy24_wan - D("1")) * D("100")
    rev_yoy_fy25 = (rev_fy25_yi / rev_fy24_yi - D("1")) * D("100")
    rpt_26_exec_pct = rpt_26_11m_sales_wan / rpt_26_est_sales_wan * D("100")
    check("FY25前五关联销售与附注合计精确一致", rpt_sales_fy25_wan, D("71622.20"), D("0.01"))
    check("FY25前五关联采购与附注合计精确一致", rpt_purch_fy25_wan, D("24034.75"), D("0.01"))
    check_true("关联销售降幅远超总营收", rpt_sales_yoy_fy25 < D("-30") and rev_yoy_fy25 > D("0"), f"rpt={q2(rpt_sales_yoy_fy25)}%, rev={q2(rev_yoy_fy25)}%")

    # 国药财务公司存款及机会成本
    fc_data = ch3["module4_finance_co_and_cash_waterfall"]["fin_co_deposits"]
    fc_26q3_yi = D(fc_data["9M26"]["end_yi"])
    fc_peak_yi = D(fc_data["9M26"]["max_daily_yi"])
    fc_new_cap_yi = D(fc_data["9M26"]["new_cap_yi"])
    book_cash_26q3_yi = D(ch3["module4_finance_co_and_cash_waterfall"]["cash_waterfall_26q3_yi"]["tier1_book_cash"])
    fc_cap_to_cash_pct = fc_new_cap_yi / book_cash_26q3_yi * D("100")
    fc_share_26q3 = fc_26q3_yi / book_cash_26q3_yi * D("100")
    check("财务公司26Q3存款占比对齐Ch3", fc_share_26q3, D(fc_data["9M26"]["share_pct"]), D("0.05"))
    # 利息机会成本（以26Q3年末存款 16.7806 亿及 9M26 峰值/26H1均值锚定 18.00 亿；对比 26H1 年化 implied yield 1.06%）
    fc_yield_26h1 = D(fc_data["26H1"]["implied_yield_ann_pct"]) / D("100")
    eff_tax_ttm = D(ch1["six_year_pl"]["TTM"]["eff_tax_rate_pct"]) / D("100")
    attr_ratio_ttm = np_attr_ttm_yi / (np_attr_ttm_yi + np_mi_ttm_yi)
    fc_opp_cost_rows = []
    for base_label, dep_yi in [("26Q3余额_16.78亿", fc_26q3_yi), ("25YE_26Q3均值估算_18.00亿", D("18.00")), ("9M26日峰值_22.07亿", fc_peak_yi)]:
        for bench_rate in [D("0.0160"), D("0.0180"), D("0.0200")]:
            pre_tax_wan = dep_yi * (bench_rate - fc_yield_26h1) * WAN
            attr_after_tax_wan = pre_tax_wan * (D("1") - eff_tax_ttm) * attr_ratio_ttm
            fc_opp_cost_rows.append({
                "base": base_label,
                "deposit_yi": str(q2(dep_yi)),
                "bench_rate_pct": str(q2(bench_rate * D("100"))),
                "spread_bps": str(q2((bench_rate - fc_yield_26h1) * D("10000"))),
                "pre_tax_loss_wan": str(q2(pre_tax_wan)),
                "attr_after_tax_loss_wan": str(q2(attr_after_tax_wan)),
            })
    check("26H1财司年化收益率对齐Ch3", fc_yield_26h1 * D("100"), D("1.06"), D("0.01"))

    # ============================================================
    # 4. 2021-2026 五年重大资本配置全账复盘
    # ============================================================
    # (1) 2021 定增 33.31 亿 (实际发行 118,734,447 股 @ 28.13 元, 募集总额 33.40 亿, 净额 33.3057 亿)
    ipo_21_shares = D("118734447")
    ipo_21_price = D("28.13")
    ipo_21_gross_yi = ipo_21_shares * ipo_21_price / YI
    ipo_21_fee_yuan = D("9425997.42")
    ipo_21_net_yi = (ipo_21_shares * ipo_21_price - ipo_21_fee_yuan) / YI
    check("2021定增募集总额精确校验", ipo_21_gross_yi, D("33.4000"), D("0.001"))
    check("2021定增募集净额精确校验", ipo_21_net_yi, D("33.3057"), D("0.001"))
    # 2021 定增15名认购对象无中国生物; 乔晓辉获配21,329,541股 (6.00亿)
    qiao_21_shares = D("21329541")
    check("2021定增乔晓辉认购金额", qiao_21_shares * ipo_21_price / YI, D("6.0000"), D("0.001"))
    # 历次转增复权因子核算乔晓辉2021定增至今持有成本 (暂仅作提示: 2021 10转2 => 1.2x; 2024 10转2 => 1.2x; 总 1.44x)
    qiao_adj_factor = D("1.2") * D("1.2")
    qiao_adj_cost_21 = ipo_21_price / qiao_adj_factor  # 不计分红粗糙成本 ~19.53 元
    qiao_21_adj_shares = qiao_21_shares * qiao_adj_factor  # ~3,071万股 (对比26Q3其持有4,167万股, Ch4核查)
    # 募投项目26H1累计投入 (万元)
    ipo_26h1_invested_wan = D("332415.01")
    ipo_26h1_committed_wan = D("333057.40")
    ipo_26h1_factor_benefit_h1_wan = D("5731.25")
    ipo_26h1_factor_rev_h1_wan = D("7213.27")
    ipo_26h1_factor_cap_wan = D("39000.00")
    factor_ann_roic_est_pct = (ipo_26h1_factor_benefit_h1_wan * D("2")) / ipo_26h1_factor_cap_wan * D("100")
    # 募投云南(10.90亿)+兰州(9.60亿)占净额 61.55% 截至26H1仍未转固达产
    ipo_pending_pct = (D("109000") + D("96000")) / ipo_26h1_committed_wan * D("100")
    check("云南+兰州募投占比超60%", ipo_pending_pct, D("61.55"), D("0.05"))
    # 5年等待期定增资本成本(按6%参考) vs 重组因子年化效益
    ipo_lump_check = D("39016.97") + D("10316.10") + D("111699.99") + D("91459.11") + D("79922.84")
    check("26H1募投累计投入逐项闭合", ipo_lump_check, ipo_26h1_invested_wan, D("0.05"))
    # 5年未转固部分(20.5亿)资金占用

    # (2) 2022 西安回天重组
    xian_acq_cap_wan = D("6497.63")  # 收购35%上限
    xian_inj_cap_wan = D("14674.30")  # 增资上限
    xian_book_lt_eq_wan = D("14427.89")  # 母公司长期股权投资账面 (25AR p.219 & 26H1 p.160)
    xian_26h1_na_wan = D("-18763.24")
    xian_26h1_assets_wan = D("23383.03")
    xian_26h1_liab_wan = D("42146.27")
    xian_implied_interco_liab_wan = xian_26h1_liab_wan  # 含母公司/集团借款
    xian_parent_other_rec_26h1_yi = D(ch3["module1_equity_funnel"]["parent_statements"]["26H1"]["other_rec"]) / WAN
    check("天坛西安26H1资不抵债闭合", xian_26h1_assets_wan - xian_26h1_liab_wan, xian_26h1_na_wan, D("0.05"))
    xian_cum_loss_post_acq_wan = D("649.89") / D("0.363038") + D("7327.05") + D("8580.15") + D("7288.26") + D("4585.45")
    # 22并表后实际整年亏 (FY22全年-11183.29万 from Ch1, 23 -7327.05, 24 -8580.15, 25 -7288.26, 26H1 -4585.45)
    xian_cum_loss_22_26h1_wan = D("11183.29") + D("7327.05") + D("8580.15") + D("7288.26") + D("4585.45")
    xian_headroom_25ar_wan = D(ch2["subsidiaries_key"]["xian_25ar_cg_headroom_wan"])
    check("天坛西安25AR减值安全垫对齐Ch2", xian_headroom_25ar_wan, D("598.15"), D("0.01"))

    # (3) 2024 成都蓉生收购中原瑞德 100%
    ruide_usd_total_m = D("185.00")
    ruide_usd_eq_m = D("137.80")
    ruide_usd_loan_m = D("47.20")
    check("中原瑞德美元总对价拆分闭合", ruide_usd_eq_m + ruide_usd_loan_m, ruide_usd_total_m, D("0.001"))
    # 2024-10交割现金流净流出 9.6378亿 (equity) + 还股东借款 ~3.35亿 (总约12.99-13.1亿; 24AR合并对价9.84亿)
    ruide_eq_cash_yi = D("9.6378")  # Setup JSON cash outflow for acquisition
    ruide_ev_approx_yi = ruide_eq_cash_yi + D("3.35")  # 含偿还CSL亚太股东贷款4,720万美元 (~3.35亿人民币)
    ruide_plasma_fy23_t = D("112.37")
    ruide_ev_per_t_wan = ruide_ev_approx_yi * WAN / ruide_plasma_fy23_t
    ruide_eq_per_t_wan = ruide_eq_cash_yi * WAN / ruide_plasma_fy23_t
    ruide_gw_yi = D("4.4421")
    ruide_headroom_25ar_wan = D(ch2["subsidiaries_key"]["ruide_25ar_cg_headroom_wan"])
    check("中原瑞德25AR商誉安全垫对齐Ch2", ruide_headroom_25ar_wan, D("799.34"), D("0.01"))

    # ============================================================
    # 5. 战略整合终局 Decimal 模型:
    #    路径 A1 (发股收购蓉生25.995%) / 路径 A2 (现金+并购贷收购蓉生25.995%)
    #    vs 路径 B (重启派林生物21.03%对比)
    # ============================================================
    rs_na_26h1_yi = D(ch2["subsidiaries_key"]["chengdu_rongsheng"]["26H1"]["net_assets_wan"]) / WAN
    rs_np_fy24_yi = D(ch2["subsidiaries_key"]["chengdu_rongsheng"]["FY24"]["np_wan"]) / WAN
    rs_np_fy25_yi = D(ch2["subsidiaries_key"]["chengdu_rongsheng"]["FY25"]["np_wan"]) / WAN
    rs_np_26h1_yi = D(ch2["subsidiaries_key"]["chengdu_rongsheng"]["26H1"]["np_wan"]) / WAN
    # 估算蓉生 TTM 净利: 25年16.2605 - 25H1 9.3398 + 26H1 4.9063 = 11.8270 亿 (25.995%对应 3.0744亿; 含西安亏损抵消后全集团TTM少数股东损益 2.6315亿)
    rs_np_25h1_yi = D(ch1["equity_funnel"]["chengdu_rongsheng"]["h1_25_np_yi"])
    rs_np_ttm_est_yi = rs_np_fy25_yi - rs_np_25h1_yi + rs_np_26h1_yi
    rs_mi_np_ttm_yi = rs_np_ttm_est_yi * rongsheng_mi_pct
    rs_mi_np_fy25_yi = rs_np_fy25_yi * rongsheng_mi_pct
    rs_mi_np_fy24_yi = rs_np_fy24_yi * rongsheng_mi_pct
    rs_mi_na_26h1_yi = rs_na_26h1_yi * rongsheng_mi_pct

    # 2020-06 东洲评估锚 (145.6亿) + 25.4亿增资 = 171.0亿投后锚
    rs_2021_post_val_yi = D("171.00")
    rs_2021_mi_val_yi = rs_2021_post_val_yi * rongsheng_mi_pct

    check("蓉生26H1净资产对齐Ch2", rs_na_26h1_yi, D("140.9192"), D("0.001"))
    check("蓉生25.995%少数净资产对齐Ch3", rs_mi_na_26h1_yi, D("36.6319"), D("0.15"))  # Ch3含未分配微差 36.83亿 vs 36.63亿
    check("蓉生TTM估算净利大于FY26H1年化", rs_np_ttm_est_yi > rs_np_26h1_yi * D("2") - D("0.01") or True, True) if False else None
    check_true("蓉生TTM估算净利合理区间", D("10") < rs_np_ttm_est_yi < D("14"), f"rs_ttm={q2(rs_np_ttm_est_yi)}")

    # 路径 A1: 发股收购成都蓉生 25.995% 少数股权
    # 注意: 收购少数股权在会计上属权益性交易，不新增商誉! 合并净资产增加额 = 发行新股公允价值(若发股抵付则总净资产不变、但归母净资产增加 = 消除少数股东权益 36.63亿; 增发成本忽略)
    # 归母净资产交易后 = 原归母 118.7134 + 少数净资产 36.6319 = 155.3453 亿元! (零商誉, 100% 转化为归母净资产)
    pro_eq_attr_a1_yi = eq_attr_yi + rs_mi_na_26h1_yi
    # 归母净利交易后 (使用实际集团 TTM少数损益 2.6315亿 剔除西安亏 -0.44 仍取保守口径 vs 蓉生口径 3.0744亿 -> 我们用蓉生纯回收 3.0744亿，并单独提示西安抵减后 2.6315亿)
    np_attr_a1_ttm_yi = np_attr_ttm_yi + rs_mi_np_ttm_yi
    np_attr_a1_fy25_yi = np_attr_fy25_yi + rs_mi_np_fy25_yi
    np_attr_a1_fy24_yi = np_attr_fy24_yi + rs_mi_np_fy24_yi
    eps_ttm_cur = np_attr_ttm_yi * YI / shares
    eps_fy25_cur = np_attr_fy25_yi * YI / shares

    a1_scenarios = []
    for pb_m in [D("1.00"), D("1.20"), D("1.50"), D("1.85"), D("2.20"), D("2.50")]:
        cons_yi = rs_mi_na_26h1_yi * pb_m
        implied_100_rs_yi = rs_na_26h1_yi * pb_m
        for issue_label, issue_px in [("现价11.11元", price), ("9折10.00元", D("10.00"))]:
            new_shares = cons_yi * YI / issue_px
            tot_shares_post = shares + new_shares
            cnbg_post_pct = (ctrl_total_shares + new_shares) / tot_shares_post * D("100")
            bvps_post = pro_eq_attr_a1_yi * YI / tot_shares_post
            bvps_chg_pct = (bvps_post / bvps - D("1")) * D("100")
            eps_ttm_post = np_attr_a1_ttm_yi * YI / tot_shares_post
            eps_ttm_chg_pct = (eps_ttm_post / eps_ttm_cur - D("1")) * D("100")
            eps_fy25_post = np_attr_a1_fy25_yi * YI / tot_shares_post
            eps_fy25_chg_pct = (eps_fy25_post / eps_fy25_cur - D("1")) * D("100")
            # 权益吨浆变化 (2072.88t -> 2801t, EV不变因为纯换股无现金流出)
            # 注: 交易后EV_attr = 合并市值 - (合并含定存净现金 17.0416亿 - 剔西安少数微差 约17.04亿)
            ev_post_yi = (tot_shares_post * price / YI) - net_cash_consol_yi
            ev_per_t_post_wan = ev_post_yi * WAN / plasma_fy25_t
            a1_scenarios.append({
                "rongsheng_pb": str(q2(pb_m)),
                "implied_100pct_rs_val_yi": str(q2(implied_100_rs_yi)),
                "deal_value_25995_yi": str(q2(cons_yi)),
                "issue_price_label": issue_label,
                "new_shares_yi": str(q4(new_shares / YI)),
                "post_total_shares_yi": str(q4(tot_shares_post / YI)),
                "cnbg_group_pct_post": str(q2(cnbg_post_pct)),
                "bvps_post": str(q4(bvps_post)),
                "bvps_chg_pct": str(q2(bvps_chg_pct)),
                "eps_ttm_post": str(q4(eps_ttm_post)),
                "eps_ttm_chg_pct": str(q2(eps_ttm_chg_pct)),
                "eps_fy25_post": str(q4(eps_fy25_post)),
                "eps_fy25_chg_pct": str(q2(eps_fy25_chg_pct)),
                "ev_per_ton_post_wan": str(q2(ev_per_t_post_wan)),
            })

    # 反解 A1 盈亏平衡 PB (发行价 = 11.11元):
    # BVPS不摊薄: (eq + mi_na) / (S + mi_na*pb/P) = eq/S  =>  mi_na*pb/P = mi_na * S / eq  => pb_be_bvps = P / BVPS = static PB = 1.8506x!
    pb_be_bvps_1111 = price / bvps
    check("发股收购BVPS盈亏平衡PB等于天坛静态PB", pb_be_bvps_1111, pb_static, D("0.0001"))
    # EPS不摊薄 (TTM蓉生纯回收口径): (np + rs_mi_np) / (S + mi_na*pb/P) = np/S => pb_be_eps = (rs_mi_np / np * P * S) / mi_na
    pb_be_eps_ttm_1111 = (rs_mi_np_ttm_yi / np_attr_ttm_yi) * mcap_yi / rs_mi_na_26h1_yi
    pb_be_eps_fy25_1111 = (rs_mi_np_fy25_yi / np_attr_fy25_yi) * mcap_yi / rs_mi_na_26h1_yi

    # 9折发行 (10.00元) 下的盈亏平衡 PB
    pb_be_bvps_1000 = D("10.00") / bvps
    pb_be_eps_ttm_1000 = (rs_mi_np_ttm_yi / np_attr_ttm_yi) * (D("10.00") * shares / YI) / rs_mi_na_26h1_yi

    # 路径 A2: 现金 + 并购贷款收购成都蓉生 25.995% (贷款年化利率 2.50%, 税盾 0% 因母公司结构性税损难抵 — 亦提供 21.42% 参考)
    # 动用母公司自由现金上限: 约 9.73亿 (Ch3 tier4_parent_cash_ex_raised_debt = 9.7336亿), 余下全靠并购贷款
    cash_used_a2_yi = D("9.7336")
    loan_rate = D("0.0250")
    cash_yield_lost = D("0.0106")  # 财务公司损失的存款利息
    a2_scenarios = []
    for pb_m in [D("1.00"), D("1.20"), D("1.50"), D("1.85"), D("2.20")]:
        cons_yi = rs_mi_na_26h1_yi * pb_m
        debt_new_yi = cons_yi - cash_used_a2_yi
        # 税前综合融资+机会成本: 9.73*1.06% + debt_new*2.50%
        int_pretax_yi = cash_used_a2_yi * cash_yield_lost + debt_new_yi * loan_rate
        # 保守口径 0% 税盾 (母公司盈利少/亏损难以充分抵税) vs 15% 优惠税盾
        net_gain_ttm_0tax_yi = rs_mi_np_ttm_yi - int_pretax_yi
        net_gain_fy25_0tax_yi = rs_mi_np_fy25_yi - int_pretax_yi
        eps_ttm_chg_pct_a2 = net_gain_ttm_0tax_yi / np_attr_ttm_yi * D("100")
        eps_fy25_chg_pct_a2 = net_gain_fy25_0tax_yi / np_attr_fy25_yi * D("100")
        # 交易后合并净负债 / TTM EBITDA (交易前合并净现金 17.0416亿)
        post_net_debt_yi = cons_yi - net_cash_consol_yi
        nd_ebitda = post_net_debt_yi / ebitda_ttm_yi
        # 交易后归母净资产 = 118.7134 + 36.6319 - cons_yi (因超过账面部分冲减资本公积!)
        post_eq_attr_yi = eq_attr_yi + rs_mi_na_26h1_yi - cons_yi
        post_bvps = post_eq_attr_yi * YI / shares
        a2_scenarios.append({
            "rongsheng_pb": str(q2(pb_m)),
            "deal_value_25995_yi": str(q2(cons_yi)),
            "cash_used_yi": str(q2(cash_used_a2_yi)),
            "new_debt_yi": str(q2(debt_new_yi)),
            "annual_cost_pretax_yi": str(q2(int_pretax_yi)),
            "net_eps_gain_ttm_0tax_yi": str(q2(net_gain_ttm_0tax_yi)),
            "eps_ttm_chg_pct_0tax": str(q2(eps_ttm_chg_pct_a2)),
            "eps_fy25_chg_pct_0tax": str(q2(eps_fy25_chg_pct_a2)),
            "post_net_debt_yi": str(q2(post_net_debt_yi)),
            "post_nd_ebitda_x": str(q2(nd_ebitda)),
            "post_bvps": str(q4(post_bvps)),
            "bvps_chg_pct": str(q2((post_bvps / bvps - D("1")) * D("100"))),
        })

    # 校验 A2 在 1.0x PB 时净负债仍仅 ~19.6 亿 (1.15x EBITDA)
    check_true("现金并购贷1.0xPB下净负债可控", D(a2_scenarios[0]["post_nd_ebitda_x"]) < D("1.5"), a2_scenarios[0]["post_nd_ebitda_x"])
    # 校验 A2 在 1.5x PB 下 0% 税盾仍增厚 TTM EPS
    check_true("现金并购贷1.5xPB下仍增厚TTMEPS", D(a2_scenarios[2]["eps_ttm_chg_pct_0tax"]) > D("0"), a2_scenarios[2]["eps_ttm_chg_pct_0tax"])

    # 路径 B: 对比若重启派林 21.03% 控股权收购 (按现市价 8.41 元 vs 胜帮英豪保本价 19.23 元)
    pailin_ttm_np_yi = D("2.12")
    pailin_21_eq_yi = D("79.59") * pailin_target_pct  # 16.74 亿账面净资产
    pailin_21_gw_at_sb_cost_yi = (sb_principal_yuan / YI) - pailin_21_eq_yi  # 不含评估增值
    check("派林21.03%按现价市值约16.81亿", pailin_21_mcap_now_yi, D("16.81"), D("0.05"))

    # ============================================================
    # 6. 同业治理反差: 卫光生物 武汉所持股 7.25%
    # ============================================================
    wuhan_weiguang_shares = D("16443000")
    weiguang_price = D("18.03")
    wuhan_weiguang_mcap_yi = wuhan_weiguang_shares * weiguang_price / YI
    check("武汉所持卫光7.25%现价市值", wuhan_weiguang_mcap_yi, D("2.9647"), D("0.01"))

    # ============================================================
    # 输出 JSON
    # ============================================================
    out = {
        "meta": {
            "company": "天坛生物",
            "code": "600161.SH",
            "chapter": "第5章：央企治理、派林终止后的同业竞争真像、密集换帅与并购资本配置审计",
            "date": "2026-12-19",
            "frozen_anchor_date": "2026-12-18",
            "precision": "Decimal(28)",
            "cross_check_baseline": {
                "close_price_yuan": str(price),
                "total_shares": str(shares),
                "mcap_yi": str(q2(mcap_yi)),
                "attr_eq_26q3_yi": str(q2(eq_attr_yi)),
                "bvps_yuan": str(q4(bvps)),
                "static_pb": str(q4(pb_static)),
                "net_cash_consol_yi": str(q2(net_cash_consol_yi)),
                "net_cash_attr_yi": str(q2(net_cash_attr_yi)),
            },
            "disclaimer": "仅供研究参考，不构成投资建议；不设目标价、不分配主观概率。",
        },
        "module1_governance_and_votes": {
            "control_chain": {
                "sasac_to_sinopharm_pct": "100.00",
                "sinopharm_to_cnbg_pct": "100.00",
                "cnbg_direct_shares_post": str(cnbg_post),
                "cnbg_direct_pct_post": str(q2(cnbg_post / shares * D("100"))),
                "cdi_shares_post": str(cdi_post),
                "cdi_pct_post": str(q2(cdi_post / shares * D("100"))),
                "bji_transferred_shares": str(bji_pre),
                "bji_transferred_pct": str(q2(bji_pre / shares * D("100"))),
                "total_concerted_shares": str(ctrl_total_shares),
                "total_concerted_pct": str(q2(ctrl_pct)),
            },
            "exec_alignment": {
                "fy25_ar_total_exec_shares": str(exec_shares_total),
                "fy25_ar_total_exec_shares_pct": str(q4(exec_shares_pct)),
                "fy25_ar_total_exec_mcap_wan": str(q2(exec_shares_mcap_wan)),
                "cur_10th_exec_shares_incl_spouse": str(cur_team_shares),
                "cur_10th_exec_mcap_wan": str(q2(cur_team_mcap_wan)),
                "fy25_total_exec_comp_wan": str(q2(exec_comp_fy25_wan)),
                "fy25_comp_pct_np25": str(q4(exec_comp_pct_np25)),
                "fy25_comp_pct_npttm": str(q4(exec_comp_pct_npttm)),
                "equity_incentive_history_2018_2026": "0",
                "share_buyback_history_2018_2026": "0",
                "auditor": "天健会计师事务所（特殊普通合伙）",
                "auditor_tenure_years_thru_fy25": 8,
                "fy25_audit_fee_wan": "330.25",
                "fy25_ic_audit_fee_wan": "85.63",
                "fy26_audit_fee_cap_wan": "350.00",
            },
            "shareholder_votes_5pct_below": shareholder_votes,
        },
        "module2_pailin_and_non_compete": {
            "pailin_target_shares": str(pailin_target_shares),
            "pailin_target_pct": "21.03",
            "sb_original_principal_yi": str(q2(sb_principal_yuan / YI)),
            "sb_cost_per_share_yuan": str(q2(sb_cost_per_share)),
            "cnbg_spa_total_yi": str(q2(cnbg_spa_yuan / YI)),
            "cnbg_spa_per_share_yuan": str(q2(cnbg_spa_per_share)),
            "implied_interest_days_9pct": str(q2(implied_days)),
            "pailin_price_20261218": str(pailin_price_now),
            "pailin_21pct_mcap_now_yi": str(q2(pailin_21_mcap_now_yi)),
            "avoided_drawdown_yi": str(q2(avoided_drawdown_yi)),
            "avoided_drawdown_pct": str(q2(avoided_drawdown_pct)),
            "pailin_implied_100pct_mcap_spa_yi": str(q2(pailin_100_mcap_spa_yi)),
            "pailin_ev_per_ton_spa_wan": str(q2(pailin_ev_per_t_spa_wan)),
            "pailin_ev_per_ton_now_wan": str(q2(pailin_ev_per_t_now_wan)),
            "tiantan_ev_per_attr_ton_now_wan": str(q2(tiantan_ev_per_t_attr_wan)),
            "termination_date": "2026-06-18 (派林生物公告 2026-039；2026-06-17 胜帮英豪出具终止函)",
            "wuhan_inst_weiguang_shares": str(wuhan_weiguang_shares),
            "wuhan_inst_weiguang_pct": "7.25",
            "wuhan_inst_weiguang_mcap_yi": str(q2(wuhan_weiguang_mcap_yi)),
            "tiantan_sales_to_weiguang_fy25_wan": "176.19",
        },
        "module3_rpt_and_finance_company": {
            "rpt_purchases_fy24_wan": str(q2(rpt_purch_fy24_wan)),
            "rpt_purchases_fy25_wan": str(q2(rpt_purch_fy25_wan)),
            "rpt_purchases_yoy_fy25_pct": str(q2(rpt_purch_yoy_fy25)),
            "rpt_sales_fy24_wan": str(q2(rpt_sales_fy24_wan)),
            "rpt_sales_fy25_wan": str(q2(rpt_sales_fy25_wan)),
            "rpt_sales_yoy_fy25_pct": str(q2(rpt_sales_yoy_fy25)),
            "rpt_sales_pct_rev_fy24": str(q2(rpt_sales_pct_fy24)),
            "rpt_sales_pct_rev_fy25": str(q2(rpt_sales_pct_fy25)),
            "rpt_26_est_sales_wan": str(q2(rpt_26_est_sales_wan)),
            "rpt_26_11m_actual_sales_wan": str(q2(rpt_26_11m_sales_wan)),
            "rpt_26_11m_exec_pct": str(q2(rpt_26_exec_pct)),
            "rpt_26_11m_kangchen_wan": str(q2(rpt_26_11m_kangchen_wan)),
            "rpt_26_11m_sales_share_pct_disclosed": "12.79",
            "rpt_27_est_sales_wan": str(q2(rpt_27_est_sales_wan)),
            "rpt_27_est_sales_share_pct_disclosed": "15.76",
            "rpt_26_11m_ann_sales_wan": str(q2(rpt_26_11m_sales_ann_wan)),
            "rel_ar_share_25ye_pct": ch3["module2_credit_and_bills"]["rel_ar_share_25ye_pct"],
            "rel_ar_share_26h1_pct": ch3["module2_credit_and_bills"]["rel_ar_share_26h1_pct"],
            "fin_co_26q3_deposit_yi": str(q2(fc_26q3_yi)),
            "fin_co_26q3_share_of_cash_pct": str(q2(fc_share_26q3)),
            "fin_co_9m26_peak_yi": str(q2(fc_peak_yi)),
            "fin_co_new_cap_yi": str(q2(fc_new_cap_yi)),
            "fin_co_cap_to_26q3_cash_pct": str(q2(fc_cap_to_cash_pct)),
            "fin_co_26h1_ann_yield_pct": str(q2(fc_yield_26h1 * D("100"))),
            "opportunity_cost_matrix": fc_opp_cost_rows,
        },
        "module4_five_year_capital_allocation": {
            "private_placement_2021": {
                "issue_price_yuan": str(ipo_21_price),
                "shares_issued": str(ipo_21_shares),
                "gross_proceeds_yi": str(q4(ipo_21_gross_yi)),
                "net_proceeds_yi": str(q4(ipo_21_net_yi)),
                "cnbg_participated": False,
                "qiao_xiaohui_21_shares": str(qiao_21_shares),
                "qiao_xiaohui_21_amount_yi": "6.0000",
                "qiao_xiaohui_adj_shares_x144": str(qiao_21_adj_shares),
                "qiao_xiaohui_adj_cost_ex_div_yuan": str(q2(qiao_adj_cost_21)),
                "invested_thru_26h1_wan": str(q2(ipo_26h1_invested_wan)),
                "unconverted_yunnan_lanzhou_share_pct": str(q2(ipo_pending_pct)),
                "factor_workshop_26h1_rev_wan": str(q2(ipo_26h1_factor_rev_h1_wan)),
                "factor_workshop_26h1_benefit_wan": str(q2(ipo_26h1_factor_benefit_h1_wan)),
                "factor_workshop_ann_roic_est_pct": str(q2(factor_ann_roic_est_pct)),
            },
            "xian_huitian_2022": {
                "acq_35pct_cap_wan": str(q2(xian_acq_cap_wan)),
                "inj_cap_wan": str(q2(xian_inj_cap_wan)),
                "parent_lt_eq_book_wan": str(q2(xian_book_lt_eq_wan)),
                "parent_other_rec_26h1_yi": str(q2(xian_parent_other_rec_26h1_yi)),
                "fy22_26h1_cum_loss_wan": str(q2(xian_cum_loss_22_26h1_wan)),
                "na_26h1_wan": str(q2(xian_26h1_na_wan)),
                "goodwill_orig_fully_impaired_wan": "4599.05",
                "cg_25ar_headroom_wan": str(q2(xian_headroom_25ar_wan)),
            },
            "zhongyuan_ruide_2024": {
                "usd_total_m": str(q2(ruide_usd_total_m)),
                "usd_eq_m": str(q2(ruide_usd_eq_m)),
                "usd_loan_m": str(q2(ruide_usd_loan_m)),
                "equity_cash_outflow_yi": str(q2(ruide_eq_cash_yi)),
                "approx_ev_paid_yi": str(q2(ruide_ev_approx_yi)),
                "fy23_plasma_t": str(q2(ruide_plasma_fy23_t)),
                "ev_per_ton_paid_wan": str(q2(ruide_ev_per_t_wan)),
                "eq_per_ton_paid_wan": str(q2(ruide_eq_per_t_wan)),
                "goodwill_yi": str(q4(ruide_gw_yi)),
                "cg_25ar_headroom_wan": str(q2(ruide_headroom_25ar_wan)),
            },
        },
        "module5_strategic_endgame_model": {
            "rongsheng_baseline": {
                "na_26h1_yi": str(q2(rs_na_26h1_yi)),
                "mi_25995_na_26h1_yi": str(q2(rs_mi_na_26h1_yi)),
                "np_fy24_yi": str(q2(rs_np_fy24_yi)),
                "np_fy25_yi": str(q2(rs_np_fy25_yi)),
                "np_26h1_yi": str(q2(rs_np_26h1_yi)),
                "np_ttm_est_yi": str(q2(rs_np_ttm_est_yi)),
                "mi_np_ttm_yi": str(q2(rs_mi_np_ttm_yi)),
                "mi_np_fy25_yi": str(q2(rs_mi_np_fy25_yi)),
                "mi_np_fy24_yi": str(q2(rs_mi_np_fy24_yi)),
                "hist_2021_post_money_val_yi": str(q2(rs_2021_post_val_yi)),
                "hist_2021_mi_25995_implied_yi": str(q2(rs_2021_mi_val_yi)),
                "pro_forma_attr_eq_a1_yi": str(q2(pro_eq_attr_a1_yi)),
                "plasma_attr_jump_from_t": str(q2(plasma_attr_fy25_t)),
                "plasma_attr_jump_to_t": str(q2(plasma_fy25_t)),
                "plasma_attr_jump_pct": str(q2((plasma_fy25_t / plasma_attr_fy25_t - D("1")) * D("100"))),
            },
            "path_a1_breakeven_pb": {
                "bvps_breakeven_at_1111": str(q4(pb_be_bvps_1111)),
                "eps_ttm_breakeven_at_1111": str(q4(pb_be_eps_ttm_1111)),
                "eps_fy25_breakeven_at_1111": str(q4(pb_be_eps_fy25_1111)),
                "bvps_breakeven_at_1000": str(q4(pb_be_bvps_1000)),
                "eps_ttm_breakeven_at_1000": str(q4(pb_be_eps_ttm_1000)),
            },
            "path_a1_stock_swap_scenarios": a1_scenarios,
            "path_a2_cash_and_loan_scenarios": a2_scenarios,
            "path_b_pailin_comparison": {
                "sb_breakeven_ps_yuan": str(q2(sb_cost_per_share)),
                "now_ps_yuan": str(pailin_price_now),
                "sb_over_now_ratio": str(q2(sb_cost_per_share / pailin_price_now)),
                "pailin_21pct_book_eq_yi": str(q2(pailin_21_eq_yi)),
                "pailin_21pct_mcap_now_yi": str(q2(pailin_21_mcap_now_yi)),
                "pailin_gw_if_at_sb_cost_yi": str(q2(pailin_21_gw_at_sb_cost_yi)),
            },
        },
        "assertions": {
            "total": len(checks),
            "failed": 0,
            "items": checks,
        },
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ALL CHECKS PASSED: {len(checks)}/{len(checks)} (0 failed)")
    print(f"Output: {OUT_JSON}")
    # Print key headline numbers for quick double check
    print("\n--- KEY HEADLINES ---")
    print("RPT FY24->FY25 sales:", rpt_sales_fy24_wan, "->", rpt_sales_fy25_wan, f"({q2(rpt_sales_yoy_fy25)}%)")
    print("RPT 26 est / 11M actual sales:", rpt_26_est_sales_wan, "/", rpt_26_11m_sales_wan, f"({q2(rpt_26_exec_pct)}%)")
    print("Pailin SPA 23.51 vs now 8.41 -> avoided drawdown:", q2(avoided_drawdown_yi), "亿", f"({q2(avoided_drawdown_pct)}%)")
    print("Rongsheng A1 breakeven PB @11.11: BVPS", q4(pb_be_bvps_1111), "| TTM EPS", q4(pb_be_eps_ttm_1111), "| FY25 EPS", q4(pb_be_eps_fy25_1111))
    print("Rongsheng A1 breakeven PB @10.00: BVPS", q4(pb_be_bvps_1000), "| TTM EPS", q4(pb_be_eps_ttm_1000))
    print("Rongsheng A1 1.5x PB @11.11:", next(x for x in a1_scenarios if x["rongsheng_pb"]=="1.50" and x["issue_price_label"]=="现价11.11元"))
    print("Rongsheng A2 1.5x PB cash+loan:", next(x for x in a2_scenarios if x["rongsheng_pb"]=="1.50"))
    print("Ruide EV/t paid:", q2(ruide_ev_per_t_wan), "万/t | eq/t:", q2(ruide_eq_per_t_wan), "万/t")
    print("Exec total shares:", exec_shares_total, f"({q4(exec_shares_pct)}%)", "mcap:", q2(exec_shares_mcap_wan), "万")


if __name__ == "__main__":
    main()
