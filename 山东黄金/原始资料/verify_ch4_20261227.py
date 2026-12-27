#!/usr/bin/env python3
"""
山东黄金（600547.SH / 01787.HK）第四章：股权治理穿透——少数股东漏损、山金金控与资本配置复盘
28 位精度 Decimal 复算与零漂移校验脚本

严格基于：
1. `山东黄金/原始资料/` 已归档官方 PDF 原件（24AR、25AR、26H1、26Q3、山金国际25AR摘要/26H1摘要/26Q3、
   20260603东海换股东吴公告、20250902/0910/0913 H股配售与A股撤回、20260205/0409 权益变动与增持、
   20260616/1113/1225 三大股东会决议公告、20261017/1030/1106/1203 回购公告、
   20260925/1029 日常关联交易与避同业竞争公告、20260829/1205 金洲矿业竞拍公告等）；
2. 立项及第 1–3 章已核 JSON 台账（零漂移交叉断言）。
"""

from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")
BASE_DIR = Path(__file__).resolve().parent
OUT_JSON = BASE_DIR / "山东黄金_第四章股权治理少数股东漏损山金金控与资本配置复算_20261227.json"

passed = 0
failed = 0
checks_log: list[dict[str, str]] = []


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.01")) -> None:
    global passed, failed
    diff = abs(actual - expected)
    ok = diff <= tol
    if ok:
        passed += 1
    else:
        failed += 1
    checks_log.append(
        {
            "name": name,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
            "status": "PASS" if ok else "FAIL",
        }
    )
    if not ok:
        print(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff}")


def q(val: Decimal, places: int = 2) -> float:
    fmt = "1" if places == 0 else "0." + "0" * places
    return float(val.quantize(D(fmt), rounding=ROUND_HALF_UP))


def main() -> None:
    # 前置台账加载与零漂移基准校验
    setup_json = json.loads((BASE_DIR / "山东黄金_立项复算_20261227.json").read_text(encoding="utf-8"))
    ch1_json = json.loads((BASE_DIR / "山东黄金_第一章产能底座西岭整合与26Q3坍塌复算_20261227.json").read_text(encoding="utf-8"))
    ch2_json = json.loads((BASE_DIR / "山东黄金_第二章成本曲线金价传导与同业横比复算_20261227.json").read_text(encoding="utf-8"))
    ch3_json = json.loads((BASE_DIR / "山东黄金_第三章资产负债表穿透与现金流闭环复算_20261227.json").read_text(encoding="utf-8"))

    # 冻结基准日 2026-12-24 核心参数
    px_a = D("24.470")
    px_h_hkd = D("16.620")
    hkd_cny = D("0.85545")
    px_h_cny = px_h_hkd * hkd_cny
    ah_prem_pct = (px_a / px_h_cny - D("1")) * D("100")

    shares_tot = D("4609929525")
    shares_a = D("3614443347")
    shares_h = D("995486178")
    mv_all_a = px_a * shares_tot / YI
    mv_all_h = px_h_cny * shares_tot / YI
    eq_ord_26q3 = D(setup_json["balance_sheet_yi"]["26Q3"]["eq_ord"])

    check("交叉校验: 冻结A/H溢价(%)", ah_prem_pct, D(setup_json["market_and_shares"]["ah_premium_pct"]))
    check("交叉校验: 全A市值(亿)", mv_all_a, D(setup_json["market_and_shares"]["mv_all_a_yi"]))
    check("交叉校验: 全H市值(亿)", mv_all_h, D(setup_json["market_and_shares"]["mv_all_h_cny_yi"]))
    check("交叉校验: Ch3核心盘净债(亿)", D(str(ch3_json["module_2_cash_core_parent_finco"]["core_ex_shanjin_26q3"]["core_net_debt_inc_perp_yi"])), D("715.18"))
    check("交叉校验: Ch1 Twin Hills有效权益比(%)", D(ch1_json["projects_and_options"]["twinhills_eff_stake_pct"]), D("27.49"))
    check("交叉校验: Ch2 26H1核心盘克金成本(元/克)", D(str(ch2_json["module_1_cost_curve"]["ex_shanjin_core_decomp"]["26H1"]["ex_sj_core_unit_cost_cny_g"])), D("513.47"))

    # =========================================================================
    # 模块 1：少数股东漏损解剖、山金国际 PPA 剪刀差与 H 股分拆再稀释矩阵
    # =========================================================================
    # 1.1 多期合并少数股东损益占比
    mi_pnl_series = {
        "FY23": (D(setup_json["pnl_yi"]["FY23"]["mi_pnl"]), D(setup_json["pnl_yi"]["FY23"]["np_tot"])),
        "FY24": (D(setup_json["pnl_yi"]["FY24"]["mi_pnl"]), D(setup_json["pnl_yi"]["FY24"]["np_tot"])),
        "FY25": (D(setup_json["pnl_yi"]["FY25"]["mi_pnl"]), D(setup_json["pnl_yi"]["FY25"]["np_tot"])),
        "26H1": (D(setup_json["pnl_yi"]["26H1"]["mi_pnl"]), D(setup_json["pnl_yi"]["26H1"]["np_tot"])),
        "26Q3": (D(setup_json["pnl_yi"]["26Q3_derived"]["mi_pnl"]), D(setup_json["pnl_yi"]["26Q3_derived"]["np_tot"])),
        "9M26": (D(setup_json["pnl_yi"]["9M26"]["mi_pnl"]), D(setup_json["pnl_yi"]["9M26"]["np_tot"])),
        "TTM_26Q3": (D(setup_json["pnl_yi"]["TTM_26Q3"]["mi_pnl"]), D(setup_json["pnl_yi"]["TTM_26Q3"]["np_tot"])),
    }
    mi_share_pct = {k: v[0] / v[1] * D("100") for k, v in mi_pnl_series.items()}
    check("M1: FY23 少数股东损益占合并净利(%)", mi_share_pct["FY23"], D("19.47"), D("0.03"))
    check("M1: FY25 少数股东损益占合并净利(%)", mi_share_pct["FY25"], D("28.49"))
    check("M1: 26H1 少数股东损益占合并净利(%)", mi_share_pct["26H1"], D("38.19"))
    check("M1: 26Q3 少数股东损益占合并净利(%)", mi_share_pct["26Q3"], D("172.89"), D("0.15"))
    check("M1: 9M26 少数股东损益占合并净利(%)", mi_share_pct["9M26"], D("48.96"), D("0.02"))
    check("M1: TTM 少数股东损益占合并净利(%)", mi_share_pct["TTM_26Q3"], D("46.73"))

    # 1.2 六大重要非全资子公司拆解 (25AR p.241, 26H1 p.189)
    # 26H1 归属少数股东损益 (元 -> 亿元) & 期末少股权益
    non_wholly_26h1 = {
        "山金国际": (D("71.06"), D("1861489424.07") / YI, D("1039862867.06") / YI, D("14980151056.91") / YI),
        "西和中宝": (D("30.00"), D("47697854.30") / YI, D("0"), D("504584015.43") / YI),
        "赤峰柴胡栏子": (D("26.48"), D("19254224.21") / YI, D("0"), D("364838490.13") / YI),
        "归来庄": (D("29.35"), D("15601989.53") / YI, D("0"), D("264081269.88") / YI),
        "内蒙山金昶泰": (D("30.00"), D("2093031.89") / YI, D("0"), D("188389330.99") / YI),
        "福建源鑫": (D("9.69"), D("-366073.13") / YI, D("0"), D("42764873.20") / YI),
    }
    sum_6_mi_pnl_26h1 = sum(v[1] for v in non_wholly_26h1.values())
    sum_6_mi_eq_26h1 = sum(v[3] for v in non_wholly_26h1.values())
    unlisted_mi_pnl_26h1 = mi_pnl_series["26H1"][0] - sum_6_mi_pnl_26h1
    unlisted_mi_eq_26h1 = D(setup_json["balance_sheet_yi"]["26H1"]["mi_eq"]) - sum_6_mi_eq_26h1

    # FY25 6家重要非全资少股损益 (25AR p.241)
    sj_mi_pnl_fy25 = D("1384249372.38") / YI
    other_5_mi_pnl_fy25 = (D("31512319.23") + D("80957773.17") + D("-61600.06") + D("17658246.62") + D("-329369.24")) / YI
    sum_6_mi_pnl_fy25 = sj_mi_pnl_fy25 + other_5_mi_pnl_fy25
    unlisted_mi_pnl_fy25 = mi_pnl_series["FY25"][0] - sum_6_mi_pnl_fy25

    check("M1: 26H1 山金国际少股损益占合并少股损益(%)", non_wholly_26h1["山金国际"][1] / mi_pnl_series["26H1"][0] * D("100"), D("85.04"))
    check("M1: 26H1 山金国际少股权益占合并少股权益(%)", non_wholly_26h1["山金国际"][3] / D(setup_json["balance_sheet_yi"]["26H1"]["mi_eq"]) * D("100"), D("73.01"))
    check("M1: 26H1 其余5家少股损益合计(亿)", sum_6_mi_pnl_26h1 - non_wholly_26h1["山金国际"][1], D("0.84"))
    check("M1: 26H1 未单列少股损益差额(加纳15%等, 亿)", unlisted_mi_pnl_26h1, D("2.43"))
    check("M1: FY25 山金国际少股损益占合并少股损益(%)", sj_mi_pnl_fy25 / mi_pnl_series["FY25"][0] * D("100"), D("73.32"))
    check("M1: FY25 未单列少股损益差额(亿)", unlisted_mi_pnl_fy25, D("3.74"))

    # 1.3 山金国际单体 vs 山东黄金合并口径 PPA 摊销剪刀差 & 收购 ROI
    sj_shares_25ye = D("2776722265")
    sj_shares_26q3 = D("2772527436")  # 2026-05-20 注销回购股份 4,194,829 股
    sj_held_shares = D("802251840")
    sj_stake_25ye_pct = sj_held_shares / sj_shares_25ye * D("100")
    sj_stake_26q3_pct = sj_held_shares / sj_shares_26q3 * D("100")
    sj_px_24 = D("25.560")
    sj_held_mv = sj_held_shares * sj_px_24 / YI
    sj_cost_parent = D("15767323287.47") / YI  # 25AR p.277 / 26H1 p.229
    sj_cost_per_share = sj_cost_parent * YI / sj_held_shares
    sj_unrealized_gain = sj_held_mv - sj_cost_parent
    sj_unrealized_pct = sj_unrealized_gain / sj_cost_parent * D("100")
    sj_fy25_div_per_share = D("0.48")  # 每10股派4.8元 (20260306摘要 p.1)
    sj_div_to_parent = sj_held_shares * sj_fy25_div_per_share / YI
    sj_div_share_of_parent_in = sj_div_to_parent / D("4.00") * D("100")  # Ch3 母公司26H1收到子公司分红 4.00亿

    # 单体归母净利润 vs 合并附注口径净利 (亿元)
    sj_sa_np_fy25 = D("2971658678.29") / YI
    sj_cons_note_np_fy25 = D("1866953850.15") / YI
    sj_ppa_gap_fy25 = sj_sa_np_fy25 - sj_cons_note_np_fy25
    sj_sa_np_26h1 = D("2416474433.01") / YI
    sj_cons_note_np_26h1 = D("2512082401.13") / YI  # 注: 26H1合并附注为含山金自身少股的净利润 (对比9M26 35.67 vs 32.01)
    sj_sa_np_26q3 = D("784885454.23") / YI
    sj_sa_np_9m26 = D("3201359887.24") / YI
    sj_sa_tot_np_9m26 = D("3567276853.62") / YI
    sj_sa_mi_9m26 = D("365916966.38") / YI

    # 26Q3 核心盘亏损反差倒算 (山金国际单体 28.94% 归属 vs 合并普通股亏损 -4.88亿)
    sj_26q3_attr_to_sd = sj_sa_np_26q3 * (sj_stake_26q3_pct / D("100"))
    sd_ord_np_26q3 = D("-4.88")  # -3.63 表观 - 1.25 永续息
    core_implied_26q3_pre_ppa = sd_ord_np_26q3 - sj_26q3_attr_to_sd

    check("M1: 山金国际持股比例(25YE, %)", sj_stake_25ye_pct, D("28.89"), D("0.01"))
    check("M1: 山金国际持股比例(26Q3, %)", sj_stake_26q3_pct, D("28.94"), D("0.01"))
    check("M1: 山金国际母公司长投单股成本(元/股)", sj_cost_per_share, D("19.65"), D("0.01"))
    check("M1: 山金国际持股市值(亿)", sj_held_mv, D(setup_json["market_and_shares"]["shanjin_intl_000975"]["held_mv_yi"]))
    check("M1: 山金国际持仓浮盈(亿)", sj_unrealized_gain, D("47.38"), D("0.02"))
    check("M1: 山金国际持仓浮盈率(%)", sj_unrealized_pct, D("30.05"), D("0.05"))
    check("M1: 山金国际FY25分红贡献母公司现金(亿)", sj_div_to_parent, D("3.85"), D("0.01"))
    check("M1: 山金国际分红占母公司26H1收分子公司分红(%)", sj_div_share_of_parent_in, D("96.27"), D("0.05"))
    check("M1: FY25 山金国际单体归母与合并附注净利差(PPA口径, 亿)", sj_ppa_gap_fy25, D("11.05"))
    check("M1: 9M26 山金国际单体归母反超山东黄金合并表观归母(亿)", sj_sa_np_9m26 - D(setup_json["pnl_yi"]["9M26"]["np_attr"]), D("0.20"), D("0.02"))
    check("M1: 26Q3 剔除山金国际(PPA前)核心盘推算普通股亏损(亿)", core_implied_26q3_pre_ppa, D("-7.15"), D("0.02"))

    # 1.4 山金国际 H 股分拆再稀释敏感性矩阵 (5% / 10% / 15% / 17.25%)
    # 假设: 山金国际稳态矿产金 = 存量~7.5t + Twin Hills 5.04t (含Osino内部95%弱势群体调整后按约5.04t全矿/4.79t权益计，此处基准按12.54t满产口径及40亿稳态净利测试)
    sj_steady_gold_t = D("12.54")
    sj_steady_np_yi = D("40.00")
    dilution_scenarios = []
    for add_pct in [D("5"), D("10"), D("15"), D("17.25")]:
        factor = D("1") + add_pct / D("100")
        new_shares = sj_shares_26q3 * factor
        new_stake_pct = sj_held_shares / new_shares * D("100")
        stake_drop_pct_pts = sj_stake_26q3_pct - new_stake_pct
        gold_lost_t = sj_steady_gold_t * (stake_drop_pct_pts / D("100"))
        np_lost_yi = sj_steady_np_yi * (stake_drop_pct_pts / D("100"))
        dilution_scenarios.append(
            {
                "new_h_pct_of_pre_shares": float(add_pct),
                "post_shares_yi": q(new_shares / YI, 4),
                "sd_stake_pct": q(new_stake_pct, 2),
                "stake_drop_pct_pts": q(stake_drop_pct_pts, 2),
                "steady_gold_lost_t": q(gold_lost_t, 3),
                "steady_np_lost_yi": q(np_lost_yi, 2),
                "above_25pct_line": bool(new_stake_pct >= D("25")),
            }
        )
    check("M1: 山金国际增发10%后持股比例(%)", D(str(dilution_scenarios[1]["sd_stake_pct"])), D("26.31"))
    check("M1: 山金国际增发15%后持股比例(%)", D(str(dilution_scenarios[2]["sd_stake_pct"])), D("25.16"))
    check("M1: 山金国际增发17.25%(含绿鞋)后持股比例(%)", D(str(dilution_scenarios[3]["sd_stake_pct"])), D("24.68"))
    check("M1: 山金国际增发15%年化稳态净利流失(亿@40亿基准)", D(str(dilution_scenarios[2]["steady_np_lost_yi"])), D("1.51"))

    # =========================================================================
    # 模块 2：山金金控金融副业穿透审计——技术破产边缘、东海换股东吴与残余敞口
    # =========================================================================
    # 2.1 山金金控三期资产负债表 (24AR p.39, 25AR p.40, 26H1 p.23)
    jk_cost = D("2008224235.57") / YI
    jk_24 = {"assets": D("15479826661.85") / YI, "eq": D("1990811533.71") / YI, "np": D("-203437027.74") / YI}
    jk_25 = {"assets": D("15337370900") / YI, "eq": D("896213400") / YI, "np": D("-1094598200") / YI}
    jk_26h1 = {"assets": D("16630772000") / YI, "eq": D("188196300") / YI, "np": D("-708017100") / YI}
    jk_lev_24 = (D("1") - jk_24["eq"] / jk_24["assets"]) * D("100")
    jk_lev_25 = (D("1") - jk_25["eq"] / jk_25["assets"]) * D("100")
    jk_lev_26h1 = (D("1") - jk_26h1["eq"] / jk_26h1["assets"]) * D("100")
    jk_mult_26h1 = jk_26h1["assets"] / jk_26h1["eq"]
    jk_cum_loss_2_5y = jk_24["np"] + jk_25["np"] + jk_26h1["np"]
    jk_capital_eroded_pct = abs(jk_cum_loss_2_5y) / jk_cost * D("100")

    check("M2: 山金金控24YE负债率(%)", jk_lev_24, D("87.14"))
    check("M2: 山金金控25YE负债率(%)", jk_lev_25, D("94.16"))
    check("M2: 山金金控26H1负债率(%)", jk_lev_26h1, D("98.87"))
    check("M2: 山金金控26H1权益乘数(x)", jk_mult_26h1, D("88.37"))
    check("M2: 山金金控2.5年累计亏损(亿)", jk_cum_loss_2_5y, D("-20.06"))
    check("M2: 累计亏损吞噬母公司出资比例(%)", jk_capital_eroded_pct, D("99.89"), D("0.05"))

    # 2.2 东海证券 (18.71%) 换股东吴证券 (601555.SH) 精确闭环 (20260603 p.2 & 24AR/25AR/26H1 p.19)
    dh_sell_shares = D("262198067")
    dh_sell_pct = D("14.13")
    dh_tot_pct = D("18.71")
    dh_rem_pct = dh_tot_pct - dh_sell_pct
    dh_sell_val_yi = D("194507.79") / WAN
    dh_implied_px = dh_sell_val_yi * YI / dh_sell_shares
    dh_for_stock_shares = D("241222222")
    dh_for_cash_shares = D("20975845")
    dw_issued_shares = D("189161905")
    dh_cash_yi = D("15560.62") / WAN
    dh_stock_val_yi = dh_sell_val_yi - dh_cash_yi
    dw_implied_issue_px = dh_stock_val_yi * YI / dw_issued_shares
    dh_swap_ratio = dw_issued_shares / dh_for_stock_shares

    # 验证 26H1 股票期末 25.7542亿 是否完全对应 18.71% 东海证券
    dh_implied_full_1871_yi = dh_sell_val_yi * (dh_tot_pct / dh_sell_pct)
    h1_26_stock_book_yi = D("257542.35") / WAN
    dh_rem_458_book_yi = h1_26_stock_book_yi - dh_sell_val_yi
    dh_cash_share_of_deal_pct = dh_cash_yi / dh_sell_val_yi * D("100")
    dh_cash_share_of_total_pct = dh_cash_yi / h1_26_stock_book_yi * D("100")

    # 2.5年股票公允价值轨迹: 24初 47.5760 -> 24亏 -3.0081 -> 24末 44.5679 -> 25东海亏 -11.7343 -> 25末 32.8075 -> 26H1亏 -7.0533 -> 26H1末 25.7542
    dh_cum_fv_drop_yi = (D("-30080.59") + D("-117262.07") + D("-70532.51")) / WAN  # 合并股票类2.5年FV变动
    dh_only_18m_fv_drop_yi = (D("-1173431781.08") + D("-705325143.24")) / YI  # 25AR p.225 + 26H1 p.7 明确东海亏损
    dw_beta_10pct_yi = dh_stock_val_yi * D("0.10")
    dw_beta_20pct_yi = dh_stock_val_yi * D("0.20")

    check("M2: 东海卖出股数 = 换股股数 + 兑现股数", dh_for_stock_shares + dh_for_cash_shares, dh_sell_shares, D("1"))
    check("M2: 东海交易折合每股对价(元/股)", dh_implied_px, D("7.4184"), D("0.001"))
    check("M2: 东吴证券发行价(元/股)", dw_implied_issue_px, D("9.4600"), D("0.001"))
    check("M2: 东海换东吴股数比例", dh_swap_ratio, D("0.7842"), D("0.001"))
    check("M2: 18.71%东海估值倒算(亿) ≈ 26H1股票期末(25.75亿)", dh_implied_full_1871_yi, h1_26_stock_book_yi, D("0.01"))
    check("M2: 交易现金占比(占本次14.13%交易, %)", dh_cash_share_of_deal_pct, D("8.00"), D("0.02"))
    check("M2: 交易现金占比(占18.71%全部东海持仓, %)", dh_cash_share_of_total_pct, D("6.04"))
    check("M2: 交易后残余4.58%未上市东海账面(亿)", dh_rem_458_book_yi, D("6.30"))
    check("M2: 股票类别2.5年累计公允价值亏损(亿)", dh_cum_fv_drop_yi, D("-21.79"))
    check("M2: 25年+26H1明文披露东海公允价值亏损(亿)", dh_only_18m_fv_drop_yi, D("-18.79"))
    check("M2: 东吴证券持仓±20%对应税前利润波动(亿)", dw_beta_20pct_yi, D("3.58"))

    # 2.3 26H1 残余非主业金融敞口 & 公允价值层级 (26H1 p.19-20, 197)
    fin_stock = D("257542.35") / WAN
    fin_trust = D("57679.73") / WAN
    fin_pe = D("168473.46") / WAN
    fin_other = D("32572.60") / WAN  # 委托理财等
    fin_non_core_tot = fin_stock + fin_trust + fin_pe + fin_other  # 剔除期货、衍生工具与应收款项融资
    fin_non_core_pct_ord_eq = fin_non_core_tot / eq_ord_26q3 * D("100")
    fin_non_core_pct_all_h = fin_non_core_tot / mv_all_h * D("100")

    fv_l1 = D("879699690.77") / YI
    fv_l2 = D("3774373297.18") / YI
    fv_l3 = D("645977561.16") / YI
    fv_tot = D("5300050549.11") / YI
    check("M2: 26H1 残余非主业金融敞口(剔除套保期货/衍生品, 亿)", fin_non_core_tot, D("51.63"))
    check("M2: 非主业金融敞口占普通股净资产(%)", fin_non_core_pct_ord_eq, D("16.11"))
    check("M2: 非主业金融敞口占全H市值(%)", fin_non_core_pct_all_h, D("7.88"))
    check("M2: 公允价值三层级加总闭环(亿)", fv_l1 + fv_l2 + fv_l3, fv_tot)
    check("M2: Level 3 非流动性资产占比(%)", fv_l3 / fv_tot * D("100"), D("12.19"))

    # =========================================================================
    # 模块 3：资本配置“低发高买”复盘、股东会投票与管理层画像
    # =========================================================================
    # 3.1 2025-09 H股折价配售
    h_place_shares = D("136500000")
    h_place_px_hkd = D("28.58")
    h_place_prev_hkd = D("31.40")
    h_place_disc_pct = (h_place_px_hkd / h_place_prev_hkd - D("1")) * D("100")
    h_place_net_hkd_yi = D("38.9242")
    h_place_net_cny_yi = h_place_net_hkd_yi * D("0.9115")  # 2025-09初人民币对港元汇率约0.9115 -> 约35.48亿，此处记录港元净募及对价
    h_pre_place_shares = D("858986178")
    h_post_place_shares = D("995486178")
    check("M3: 25-09 H股配售较前日折让(%)", h_place_disc_pct, D("-8.98"))
    check("M3: H股配售股本变动闭环", h_pre_place_shares + h_place_shares, h_post_place_shares, D("1"))
    check("M3: 现价较配售价跌幅(%)", (px_h_hkd / h_place_px_hkd - D("1")) * D("100"), D("-41.85"))

    # 3.2 控股股东可交债被动减持 vs 贷款增持
    ctrl_pre_shares = D("2029095670")  # 2025-08-31 (配售前 45.36%)
    ctrl_inc_shares = D("13545065")
    ctrl_inc_amt_yi = D("509964583.39") / YI
    ctrl_inc_avg_px = ctrl_inc_amt_yi * YI / ctrl_inc_shares
    ctrl_eb_conv_shares = D("58906761")  # 2025-07-31 ~ 2026-02-10
    ctrl_post_shares = D("1981165286")  # 2026-04-08 (42.9760%)
    ctrl_post_pct = ctrl_post_shares / shares_tot * D("100")
    ctrl_inc_paper_loss_pct = (px_a / ctrl_inc_avg_px - D("1")) * D("100")

    check("M3: 控股股东增持均价(元/股)", ctrl_inc_avg_px, D("37.65"))
    check("M3: 控股股东增持至今浮亏(%)", ctrl_inc_paper_loss_pct, D("-35.01"), D("0.02"))
    check("M3: 控股股东及一致行动人最新持股比例(%)", ctrl_post_pct, D("42.9760"), D("0.001"))

    # 3.3 2026-10 A股贷款回购注销 vs 等额买H股注销效率
    bb_spent_nov30_yi = D("1386.9928") / WAN
    bb_shares_nov30 = D("610000")
    bb_avg_px_nov30 = bb_spent_nov30_yi * YI / bb_shares_nov30
    bb_pct_of_3y_floor = bb_spent_nov30_yi / D("3.0") * D("100")
    bb_shares_dec18 = D("710000")

    bb_efficiency = []
    for cap_yi in [D("3.0"), D("3.5"), D("4.0")]:
        a_retire_wan = cap_yi * YI / px_a / WAN
        h_retire_wan = cap_yi * YI / px_h_cny / WAN
        extra_wan = h_retire_wan - a_retire_wan
        bb_efficiency.append(
            {
                "budget_yi": float(cap_yi),
                "a_retire_wan": q(a_retire_wan),
                "a_retire_pct_tot": q(a_retire_wan * WAN / shares_tot * D("100"), 3),
                "h_retire_wan": q(h_retire_wan),
                "h_retire_pct_tot": q(h_retire_wan * WAN / shares_tot * D("100"), 3),
                "extra_retire_wan": q(extra_wan),
                "extra_retire_pct": q((h_retire_wan / a_retire_wan - D("1")) * D("100")),
            }
        )
    check("M3: 11-30 回购均价(元/股)", bb_avg_px_nov30, D("22.74"))
    check("M3: 11-30 回购金额完成3亿下限比例(%)", bb_pct_of_3y_floor, D("4.62"))
    check("M3: 4亿买H股比买A股多注销股数(万股)", D(str(bb_efficiency[2]["extra_retire_wan"])), D("1178.79"), D("0.05"))
    check("M3: 同等资金买H比买A多注销比例(%)", D(str(bb_efficiency[2]["extra_retire_pct"])), ah_prem_pct)

    # 3.4 股东会表决真相 (含立项勘误: 2026-06-15 AGM 议案14 实际通过!)
    agm_a_for = D("2263936247")
    agm_a_against = D("32134606")
    agm_a_abstain = D("459907")
    agm_a_tot = agm_a_for + agm_a_against + agm_a_abstain
    agm_h_for = D("80473250")
    agm_h_against = D("163022394")
    agm_h_abstain = D("0")
    agm_h_tot = agm_h_for + agm_h_against + agm_h_abstain
    agm_tot_for = agm_a_for + agm_h_for
    agm_tot_votes = agm_a_tot + agm_h_tot
    agm_h_against_pct = agm_h_against / agm_h_tot * D("100")
    agm_a_for_pct = agm_a_for / agm_a_tot * D("100")
    agm_merged_for_pct = agm_tot_for / agm_tot_votes * D("100")
    h_20pct_max_new = shares_h * D("0.20")

    check("M3: [勘误实证] 25AGM议案14 H股反对率(%)", agm_h_against_pct, D("66.9508"), D("0.001"))
    check("M3: [勘误实证] 25AGM议案14 A股赞成率(%)", agm_a_for_pct, D("98.5807"), D("0.001"))
    check("M3: [勘误实证] 25AGM议案14 合并赞成率(强行通过 >66.67%, %)", agm_merged_for_pct, D("92.2986"), D("0.001"))
    check("M3: 现存20%一般性授权可再增发H股上限(万股)", h_20pct_max_new / WAN, D("19909.72"), D("0.01"))

    # =========================================================================
    # 模块 4：控股集团“体外失血”穿透、历史并购 ROIC 计分卡与关联交易
    # =========================================================================
    # 4.1 控股母集团 vs 上市公司对比 (20261029 RPT p.4 vs 25AR / 26H1)
    grp_fy25 = {"assets": D("24472770.83") / WAN, "eq": D("8897313.97") / WAN, "rev": D("27267470.94") / WAN, "np": D("619079.96") / WAN}
    grp_26h1 = {"assets": D("25612528.82") / WAN, "eq": D("9553081.54") / WAN, "rev": D("12405428.71") / WAN, "np": D("329494.49") / WAN}
    sd_fy25_bs = {"assets": D("1703.74"), "eq": D("643.80"), "rev": D("1042.87"), "np": D("66.27")}
    sd_26h1_bs = {"assets": D("1775.54"), "eq": D("676.55"), "rev": D("535.88"), "np": D("57.32")}

    diff_fy25 = {k: grp_fy25[k] - sd_fy25_bs[k] for k in grp_fy25}
    diff_26h1 = {k: grp_26h1[k] - sd_26h1_bs[k] for k in grp_26h1}

    check("M4: FY25 集团体外资产增量(亿)", diff_fy25["assets"], D("743.54"), D("0.02"))
    check("M4: FY25 集团体外营收增量(亿)", diff_fy25["rev"], D("1683.88"), D("0.02"))
    check("M4: FY25 集团净利低于上市公司差额(隐含体外亏损+抵消, 亿)", diff_fy25["np"], D("-4.36"), D("0.02"))
    check("M4: 26H1 集团体外资产增量(亿)", diff_26h1["assets"], D("785.71"), D("0.02"))
    check("M4: 26H1 集团体外净资产增量(亿)", diff_26h1["eq"], D("278.76"), D("0.02"))
    check("M4: 26H1 集团净利大幅低于上市公司差额(亿)", diff_26h1["np"], D("-24.37"), D("0.02"))

    # 4.2 2026-2029 日常关联交易与金洲小步快跑竞拍 (20261029*2, 20260829, 20261205)
    rpt_2026_old = D("570127.00") / WAN
    rpt_2026_add = D("52800.00") / WAN
    rpt_2026_new = D("622927.00") / WAN
    rpt_9m26_act = D("331076.08") / WAN
    rpt_2027 = D("539243.00") / WAN
    rpt_2028 = D("607174.00") / WAN
    rpt_2029 = D("728341.00") / WAN
    rpt_3y_tot = rpt_2027 + rpt_2028 + rpt_2029
    rpt_buy_gold_27_29_growth = (D("302400") / D("181180") - D("1")) * D("100")
    jinzhou_26_auctions = (D("7075.00") + D("3356.00")) / WAN

    check("M4: 2026 日常关联交易上限调增闭环(亿)", rpt_2026_old + rpt_2026_add, rpt_2026_new)
    check("M4: 2026 调增幅度(%)", rpt_2026_add / rpt_2026_old * D("100"), D("9.26"))
    check("M4: 2027-2029 关联交易总上限(亿)", rpt_3y_tot, D("1874.76") / D("10"), D("0.02"))  # 187.48
    check("M4: 2027-2029 关联采购合质金上限3年增幅(%)", rpt_buy_gold_27_29_growth, D("66.91"))
    check("M4: 金洲矿业2026两次公开竞拍合计对价(亿)", jinzhou_26_auctions, D("1.04"), D("0.01"))

    # =========================================================================
    # 模块 5：输出给第 5-6 章的治理风险定量底座
    # =========================================================================
    # 若山金国际H股增发15%后，持股由28.94%降至25.16%，按现价静态重算对应的母公司权益价值稀释（纯股权比例摊薄视角）
    sj_held_mv_if_15pct_diluted = sj_held_mv * (D(str(dilution_scenarios[2]["sd_stake_pct"])) / sj_stake_26q3_pct)
    # 若极端出表(<25%如增发17.25%)，剥离山金国际现金与OCA影响由Ch3继承 (46.67亿现金 + 37.54亿OCA)
    shanjin_liq_shield_yi = D("46.67") + D("37.54")
    check("M5: 山金国际现表内现金+其他流动资产盾牌(亿)", shanjin_liq_shield_yi, D("84.21"))
    check("M5: 东海(25.75)+私募(16.85)+信托(5.77)+理财(3.26)闭环", fin_non_core_tot, D("51.63"))

    # 汇编输出 JSON
    out_data = {
        "meta": {
            "chapter": "Chapter 4",
            "title": "股权治理穿透：少数股东漏损、山金金控与资本配置复盘",
            "freeze_date": "2026-12-24",
            "precision": "28-digit Decimal",
            "assertions_passed": passed,
            "assertions_failed": failed,
        },
        "module_1_minority_leakage_and_shanjin": {
            "mi_share_of_np_pct": {k: q(v) for k, v in mi_share_pct.items()},
            "non_wholly_26h1_yi": {
                k: {
                    "mi_pct": float(v[0]),
                    "mi_pnl_26h1": q(v[1], 4),
                    "mi_div_26h1": q(v[2], 4),
                    "mi_eq_26h1": q(v[3], 4),
                }
                for k, v in non_wholly_26h1.items()
            },
            "unlisted_mi_pnl_26h1_yi": q(unlisted_mi_pnl_26h1),
            "unlisted_mi_pnl_fy25_yi": q(unlisted_mi_pnl_fy25),
            "shanjin_intl": {
                "stake_25ye_pct": q(sj_stake_25ye_pct, 4),
                "stake_26q3_pct": q(sj_stake_26q3_pct, 4),
                "parent_cost_yi": q(sj_cost_parent, 4),
                "parent_cost_per_share_cny": q(sj_cost_per_share, 4),
                "held_mv_yi": q(sj_held_mv, 2),
                "unrealized_gain_yi": q(sj_unrealized_gain, 2),
                "unrealized_gain_pct": q(sj_unrealized_pct, 2),
                "fy25_div_to_parent_yi": q(sj_div_to_parent, 4),
                "div_pct_of_parent_sub_div_in": q(sj_div_share_of_parent_in, 2),
                "ppa_gap_fy25_yi": q(sj_ppa_gap_fy25, 2),
                "sa_np_9m26_yi": q(sj_sa_np_9m26, 2),
                "sa_np_26q3_yi": q(sj_sa_np_26q3, 2),
                "core_implied_26q3_pre_ppa_yi": q(core_implied_26q3_pre_ppa, 2),
                "h_ipo_dilution_matrix": dilution_scenarios,
            },
        },
        "module_2_shanjin_jinkong": {
            "balance_sheet_trajectory_yi": {
                "parent_cost": q(jk_cost, 4),
                "24YE": {"assets": q(jk_24["assets"]), "eq": q(jk_24["eq"]), "lev_pct": q(jk_lev_24), "np": q(jk_24["np"])},
                "25YE": {"assets": q(jk_25["assets"]), "eq": q(jk_25["eq"]), "lev_pct": q(jk_lev_25), "np": q(jk_25["np"])},
                "26H1": {"assets": q(jk_26h1["assets"]), "eq": q(jk_26h1["eq"]), "lev_pct": q(jk_lev_26h1), "mult_x": q(jk_mult_26h1), "np": q(jk_26h1["np"])},
                "cum_loss_2_5y": q(jk_cum_loss_2_5y),
                "capital_eroded_pct": q(jk_capital_eroded_pct),
            },
            "donghai_to_soochow": {
                "sell_pct": float(dh_sell_pct),
                "rem_pct": float(dh_rem_pct),
                "sell_val_yi": q(dh_sell_val_yi, 4),
                "dh_implied_px_cny": q(dh_implied_px, 4),
                "dw_issued_shares": int(dw_issued_shares),
                "dw_issue_px_cny": q(dw_implied_issue_px, 4),
                "cash_received_yi": q(dh_cash_yi, 4),
                "cash_pct_of_deal": q(dh_cash_share_of_deal_pct),
                "cash_pct_of_total_dh": q(dh_cash_share_of_total_pct),
                "rem_458_book_yi": q(dh_rem_458_book_yi),
                "dw_beta_20pct_pretax_yi": q(dw_beta_20pct_yi),
                "dh_only_18m_fv_loss_yi": q(dh_only_18m_fv_drop_yi),
            },
            "residual_non_core_fin_26h1_yi": {
                "stock": q(fin_stock),
                "pe_funds": q(fin_pe),
                "trust": q(fin_trust),
                "wealth_other": q(fin_other),
                "total_non_core": q(fin_non_core_tot),
                "pct_of_ord_eq": q(fin_non_core_pct_ord_eq),
                "pct_of_all_h_mv": q(fin_non_core_pct_all_h),
                "fv_l1": q(fv_l1),
                "fv_l2": q(fv_l2),
                "fv_l3": q(fv_l3),
                "fv_l3_pct": q(fv_l3 / fv_tot * D("100")),
            },
        },
        "module_3_capital_allocation_and_voting": {
            "h_placement_2509": {
                "shares_yi": q(h_place_shares / YI, 4),
                "price_hkd": float(h_place_px_hkd),
                "disc_to_prev_pct": q(h_place_disc_pct),
                "net_proceeds_hkd_yi": float(h_place_net_hkd_yi),
            },
            "ctrl_holder_trades": {
                "inc_shares": int(ctrl_inc_shares),
                "inc_amt_yi": q(ctrl_inc_amt_yi, 4),
                "inc_avg_px_cny": q(ctrl_inc_avg_px),
                "inc_paper_loss_pct": q(ctrl_inc_paper_loss_pct),
                "eb_converted_shares": int(ctrl_eb_conv_shares),
                "post_shares": int(ctrl_post_shares),
                "post_pct": q(ctrl_post_pct, 4),
            },
            "buyback_2026": {
                "nov30_shares": int(bb_shares_nov30),
                "dec18_shares": int(bb_shares_dec18),
                "nov30_amt_wan": q(bb_spent_nov30_yi * WAN, 4),
                "nov30_avg_px_cny": q(bb_avg_px_nov30),
                "a_vs_h_efficiency": bb_efficiency,
            },
            "agm_20260615_item14_erratum": {
                "h_for": int(agm_h_for),
                "h_against": int(agm_h_against),
                "h_against_pct": q(agm_h_against_pct, 4),
                "a_for_pct": q(agm_a_for_pct, 4),
                "merged_for_pct": q(agm_merged_for_pct, 4),
                "legally_passed": True,
                "max_20pct_new_h_shares_wan": q(h_20pct_max_new / WAN),
            },
        },
        "module_4_group_and_rpt": {
            "group_vs_listed_yi": {
                "FY25_unlisted_delta": {k: q(v) for k, v in diff_fy25.items()},
                "26H1_unlisted_delta": {k: q(v) for k, v in diff_26h1.items()},
            },
            "rpt_limits_yi": {
                "2026_old": q(rpt_2026_old),
                "2026_new": q(rpt_2026_new),
                "2026_9m_actual": q(rpt_9m26_act),
                "2027_cap": q(rpt_2027),
                "2028_cap": q(rpt_2028),
                "2029_cap": q(rpt_2029),
                "2027_2029_sum": q(rpt_3y_tot),
                "buy_dore_growth_pct": q(rpt_buy_gold_27_29_growth),
            },
            "jinzhou_2026_auctions_yi": q(jinzhou_26_auctions, 4),
        },
        "checks": checks_log,
    }

    OUT_JSON.write_text(json.dumps(out_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"VERIFICATION SUMMARY: PASSED = {passed}, FAILED = {failed}")
    print(f"WROTE: {OUT_JSON}")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
