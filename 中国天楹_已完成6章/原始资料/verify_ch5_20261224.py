#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中国天楹（000035.SZ）第五章：民营家族治理、3.65 元补充质押警报、
Urbaser 历史股东减持潮与资本配置审计 —— 28 位 Decimal 零残差复算脚本。

完全自包含，仅依赖 Python 标准库（decimal / json / pathlib）。
"""
from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = Decimal
BASE_DIR = Path(__file__).resolve().parent
OUT_JSON = BASE_DIR / "中国天楹_第五章家族治理质押警报与资本配置复算_20261224.json"


def q(val: Decimal, ndigits: int = 4) -> float:
    fmt = "0." + "0" * ndigits if ndigits > 0 else "0"
    return float(val.quantize(D(fmt), rounding=ROUND_HALF_UP))


def main() -> None:
    checks: list[dict] = []

    def assert_close(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.01")) -> None:
        diff = abs(actual - expected)
        ok = diff <= tol
        checks.append({
            "name": name,
            "actual": str(actual.quantize(D("0.000001"), rounding=ROUND_HALF_UP)),
            "expected": str(expected.quantize(D("0.000001"), rounding=ROUND_HALF_UP)),
            "diff": str(diff.quantize(D("0.000001"), rounding=ROUND_HALF_UP)),
            "tol": str(tol),
            "pass": ok,
        })
        if not ok:
            raise AssertionError(f"CHECK FAILED: {name} | actual={actual} expected={expected} diff={diff} tol={tol}")

    def assert_true(name: str, cond: bool, detail: str = "") -> None:
        checks.append({"name": name, "actual": str(cond), "expected": "True", "diff": "0", "tol": "0", "pass": bool(cond), "detail": detail})
        if not cond:
            raise AssertionError(f"CHECK FAILED: {name} | {detail}")

    # ------------------------------------------------------------------
    # 0. 加载立项与第 3、4 章 JSON，执行跨章硬对齐
    # ------------------------------------------------------------------
    setup_json = json.loads((BASE_DIR / "中国天楹_立项复算_20261224.json").read_text(encoding="utf-8"))
    ch3_json = json.loads((BASE_DIR / "中国天楹_第三章债务墙转固悬崖与TrueFCFE复算_20261224.json").read_text(encoding="utf-8"))
    ch4_json = json.loads((BASE_DIR / "中国天楹_第四章估值反推SOTP与双栖同业横比复算_20261224.json").read_text(encoding="utf-8"))

    px_1223 = D("4.05")
    px_52w_low = D("3.65")
    px_52w_high = D("8.60")
    total_shares = D("2388032769")
    total_shares_wan = total_shares / D("10000")
    mkt_cap_yi = px_1223 * total_shares / D("100000000")
    eq_parent_26q3_yi = D("108.7074")  # 26Q3 归母净资产（亿元）
    bvps_26q3 = eq_parent_26q3_yi * D("100000000") / total_shares
    pb_26q3 = px_1223 / bvps_26q3

    assert_close("cross_setup_px_1223", px_1223, D(str(setup_json["market_anchor"]["close_1223"])), D("0.0001"))
    assert_close("cross_setup_shares", total_shares, D(str(setup_json["market_anchor"]["shares_legal_total"])), D("1"))
    assert_close("cross_setup_mkt_cap_yi", mkt_cap_yi, D(str(setup_json["market_anchor"]["mv_yi"])), D("0.001"))
    assert_close("cross_ch4_pb_26q3", pb_26q3, D(str(ch4_json["ty_anchor_1223"]["pb_26q3"])), D("0.001"))
    assert_close("cross_setup_eq_parent_26q3", eq_parent_26q3_yi, D(str(setup_json["balance_sheet_yi"]["26Q3"]["eq_attr"])), D("0.001"))

    # ------------------------------------------------------------------
    # 1. 控股股东一致行动人持股、质押与体外平台财务穿透
    # ------------------------------------------------------------------
    sh_qc = D("442906007")   # 南通乾创
    sh_ysj = D("93901228")   # 严圣军（其中高管锁定股 70,425,921）
    sh_ysj_locked = D("70425921")
    sh_kd = D("75345534")    # 南通坤德
    ctrl_shares = sh_qc + sh_ysj + sh_kd
    ctrl_pct = ctrl_shares / total_shares * D("100")

    pl_qc_1128 = D("276970000")   # 11-26 补充质押 3,000 万股至中原信托后
    pl_ysj_1128 = D("58100000")   # 11-17 新增 3,810 万股至浙商证券后
    pl_kd_1128 = D("74000000")    # 2024-11-27 质押浦发南通分行
    pl_total_1128 = pl_qc_1128 + pl_ysj_1128 + pl_kd_1128
    pl_of_held_pct = pl_total_1128 / ctrl_shares * D("100")
    pl_of_total_pct = pl_total_1128 / total_shares * D("100")

    unpl_qc = sh_qc - pl_qc_1128
    unpl_ysj = sh_ysj - pl_ysj_1128
    unpl_kd = sh_kd - pl_kd_1128
    unpl_total = ctrl_shares - pl_total_1128

    # 严圣军直接持股中高管锁定 70,425,921 股 vs 质押 58,100,000 股（公告表披露已质押/未质押均标记无限售条件=0，
    # 说明质押券登记与高管锁定口径存在提示性差异，审慎计作可用自由流通补充弹药时须剔除严圣军锁定约束）
    assert_close("ctrl_shares_exact", ctrl_shares, D("612152769"), D("0"))
    assert_close("cross_setup_ctrl_shares", ctrl_shares, D(str(setup_json["governance_and_chips"]["ctrl_shares"])), D("0"))
    assert_close("ctrl_pct", ctrl_pct, D("25.63"), D("0.01"))
    assert_close("pl_total_1128", pl_total_1128, D("409070000"), D("0"))
    assert_close("cross_setup_pledged_shares", pl_total_1128, D(str(setup_json["governance_and_chips"]["pledged_shares"])), D("0"))
    assert_close("pl_of_held_pct", pl_of_held_pct, D("66.82"), D("0.01"))
    assert_close("pl_of_total_pct", pl_of_total_pct, D("17.13"), D("0.01"))
    assert_close("kd_pl_pct", pl_kd_1128 / sh_kd * D("100"), D("98.21"), D("0.01"))
    assert_close("qc_pl_pct", pl_qc_1128 / sh_qc * D("100"), D("62.53"), D("0.01"))
    assert_close("ysj_pl_pct", pl_ysj_1128 / sh_ysj * D("100"), D("61.87"), D("0.01"))
    assert_close("unpl_total", unpl_total, D("203082769"), D("0"))

    # 校验 2024-03-06 至 2026-11-28 质押连续变动闭环（关键节点检查）
    # 2025-11-19 (TY2025-45): 51,832.00万 -> 2025-11-21 解押 13,124.1935万 = 38,707.8065万
    assert_close("pl_chain_20251121", D("51832.00") - D("13124.1935"), D("38707.8065"), D("0.0001"))
    # 2026-06-26 (+7,600万 华西证券) = 46,307.8065万 -> 2026-07-01 (-9,776万 山东国信) = 36,531.8065万
    assert_close("pl_chain_20260626", D("38707.8065") + D("7600.00"), D("46307.8065"), D("0.0001"))
    assert_close("pl_chain_20260701", D("46307.8065") - D("9776.00"), D("36531.8065"), D("0.0001"))
    # 2026-09-28 (+364万 平安银行) = 36,895.8065万 -> 2026-11-14 (+427万 平安银行) = 37,322.8065万
    assert_close("pl_chain_20260928", D("36531.8065") + D("364.00"), D("36895.8065"), D("0.0001"))
    assert_close("pl_chain_20261114", D("36895.8065") + D("427.00"), D("37322.8065"), D("0.0001"))
    # 2026-11-19 严圣军 (+3,810万 浙商证券) = 41,132.8065万 -> 2026-11-25 乾创 (-3,225.8065万 厦门农商行) = 37,907.0000万
    assert_close("pl_chain_20261119", D("37322.8065") + D("3810.00"), D("41132.8065"), D("0.0001"))
    assert_close("pl_chain_20261125", D("41132.8065") - D("3225.8065"), D("37907.0000"), D("0.0001"))
    # 2026-11-28 乾创 (+3,000万 中原信托补充质押) = 40,907.0000万（零残差！）
    assert_close("pl_chain_20261128", D("37907.0000") + D("3000.00"), D("40907.0000"), D("0.0001"))

    # 校验 2026-11-19 vs 2026-11-28 到期质押债与股数精确增量 = +3,000 万股！
    assert_close("pl_6m_delta_zhongyuan", D("14006") - D("11006"), D("3000"), D("0"))
    assert_close("pl_12m_delta_zhongyuan", D("25416") - D("22416"), D("3000"), D("0"))
    # 2025-11-14 南通乾创初始质押给中原信托的正好是 11,006 万股（当日收盘 5.99 元）
    zy_debt_yi = D("2.80")
    zy_init_sh = D("110060000")
    zy_after_sh = D("140060000")
    zy_init_px = D("5.99")
    zy_init_mv_yi = zy_init_sh * zy_init_px / D("100000000")
    zy_init_cov = zy_init_mv_yi / zy_debt_yi * D("100")
    # 2026-11-26 盘中最低 3.65 元 / 收盘 3.72 元（补质押前 11,006 万股履约保障比例）
    zy_cov_pre_365 = zy_init_sh * D("3.65") / D("100000000") / zy_debt_yi * D("100")
    zy_cov_pre_372 = zy_init_sh * D("3.72") / D("100000000") / zy_debt_yi * D("100")
    # 补质押 3,000 万股后（共 14,006 万股）保障比例
    zy_cov_post_365 = zy_after_sh * D("3.65") / D("100000000") / zy_debt_yi * D("100")
    zy_cov_post_405 = zy_after_sh * D("4.05") / D("100000000") / zy_debt_yi * D("100")

    # 校验 1 年内总质押债 5.50 亿（25,416 万股，含半年内 2.80 亿/14,006 万股）
    # 以及若推算 6–12 个月到期段 = 2.70 亿 / 11,410 万股
    d_6_12_yi = D("5.50") - D("2.80")
    sh_6_12_wan = D("25416") - D("14006")
    assert_close("debt_6_12m_yi", d_6_12_yi, D("2.70"), D("0.001"))
    assert_close("sh_6_12m_wan", sh_6_12_wan, D("11410"), D("0"))

    # 2025-11-19 TY2025-45 披露南通乾创及其一致行动人总有息债 5.50 亿元；
    # 2026-11-28 披露一年内到期 5.50 亿元（另含 2026-09/11 平安银行专项增持贷 <= 9,000 万元，期限 3 年，
    # 与 2026-06 华西证券 7,600 万股、2026-11 浙商证券 3,810 万股、浦发南通 7,400 万股，全口径质押融资估计明显高于 5.50 亿）
    px_grid = [D("4.05"), D("3.65"), D("3.30"), D("3.00"), D("2.60"), D("2.20")]
    pledge_stress_1y = []
    for p in px_grid:
        mv_zy_yi = zy_after_sh * p / D("100000000")
        mv_1y_yi = D("254160000") * p / D("100000000")
        mv_all_yi = pl_total_1128 * p / D("100000000")
        cov_zy = mv_zy_yi / zy_debt_yi * D("100")
        cov_1y = mv_1y_yi / D("5.50") * D("100")
        # 假设若要维持中原信托 160% 警戒保障率所需的总股数及缺口（相对于补质押后 14,006 万股）
        req_sh_160_wan = (zy_debt_yi * D("1.60") * D("10000")) / p
        gap_160_wan = max(D("0"), req_sh_160_wan - D("14006"))
        # 假设全部 1 年期 5.50 亿维持 150% 预警线 / 130% 平仓线
        req_1y_150_wan = (D("5.50") * D("1.50") * D("10000")) / p
        gap_1y_150_wan = max(D("0"), req_1y_150_wan - D("25416"))
        pledge_stress_1y.append({
            "price": q(p, 2),
            "zy_280m_mv_yi": q(mv_zy_yi, 3),
            "zy_280m_cov_pct": q(cov_zy, 2),
            "zy_gap_at_160pct_wan": q(gap_160_wan, 2),
            "debt_1y_550m_mv_yi": q(mv_1y_yi, 3),
            "debt_1y_550m_cov_pct": q(cov_1y, 2),
            "debt_1y_gap_at_150pct_wan": q(gap_1y_150_wan, 2),
            "all_pledged_mv_yi": q(mv_all_yi, 3),
        })

    # 反推中原信托触发补质押的隐含预警线：若 3.65 元盘中触发，11,006万*3.65/2.80 = 143.47%（收盘 3.72 元 = 146.22%）
    # 若以 140%–150% 预警区间对应 3.56–3.82 元（补质押 3,000 万股后，14,006 万股对应 140%/150% 预警价降至 2.80/3.00 元！）
    zy_pre_140_px = zy_debt_yi * D("1.40") * D("10000") / D("11006")
    zy_pre_150_px = zy_debt_yi * D("1.50") * D("10000") / D("11006")
    zy_post_140_px = zy_debt_yi * D("1.40") * D("10000") / D("14006")
    zy_post_150_px = zy_debt_yi * D("1.50") * D("10000") / D("14006")
    zy_post_130_px = zy_debt_yi * D("1.30") * D("10000") / D("14006")

    # 1 年期 5.50 亿（25,416 万股）对应 150%/140%/130% 保障线股价
    y1_150_px = D("5.50") * D("1.50") * D("10000") / D("25416")
    y1_140_px = D("5.50") * D("1.40") * D("10000") / D("25416")
    y1_130_px = D("5.50") * D("1.30") * D("10000") / D("25416")

    # 两轮增持专项贷款浮亏核验（跨章硬对齐 setup_json）
    inc_2025_sh = D("55333440")
    inc_2025_amt = D("286000000")
    # 精确公告值校验：55,333,440 股 / 2.86 亿元 -> 均价 5.1686 元（立项已存 5.1686）
    inc_2025_avg = D("5.1686")
    inc_2025_loss_pct = (px_1223 / inc_2025_avg - D("1")) * D("100")
    inc_2026_sh = D("21383824")
    inc_2026_amt = D("99970400")
    inc_2026_avg = D("4.6750")
    inc_2026_loss_pct = (px_1223 / inc_2026_avg - D("1")) * D("100")
    assert_close("cross_setup_inc2025_loss", inc_2025_loss_pct, D(str(setup_json["governance_and_chips"]["inc_2025_loss_pct"])), D("0.02"))
    assert_close("cross_setup_inc2026_loss", inc_2026_loss_pct, D(str(setup_json["governance_and_chips"]["inc_2026_loss_pct"])), D("0.02"))
    # 两轮合计浮亏金额（估算按公告总额 vs 现值）
    inc_2025_mv_yi = inc_2025_amt / inc_2025_avg * px_1223 / D("100000000")
    inc_2026_mv_yi = inc_2026_amt / inc_2026_avg * px_1223 / D("100000000")
    inc_2025_pnl_yi = inc_2025_mv_yi - inc_2025_amt / D("100000000")
    inc_2026_pnl_yi = inc_2026_mv_yi - inc_2026_amt / D("100000000")

    # 体外母公司财务快照（20260903 详式权益变动报告书 p.20-21，未经审计，单位万元）
    qc_fin = {
        "2023": {"assets_wan": 214674.01, "liab_wan": 202981.13, "equity_wan": 11692.88, "rev_wan": 0.0, "ni_wan": -5242.84, "debt_ratio_pct": 94.55},
        "2024": {"assets_wan": 239471.45, "liab_wan": 95763.27, "equity_wan": 143708.18, "rev_wan": 0.0, "ni_wan": -5383.55, "debt_ratio_pct": 39.99},
        "2025": {"assets_wan": 237313.65, "liab_wan": 94697.47, "equity_wan": 142616.18, "rev_wan": 0.0, "ni_wan": -1092.00, "debt_ratio_pct": 39.90},
    }
    kd_fin = {
        "2023": {"assets_wan": 27588.12, "liab_wan": 27430.51, "equity_wan": 157.61, "rev_wan": 0.0, "ni_wan": -507.47, "debt_ratio_pct": 99.43},
        "2024": {"assets_wan": 20186.92, "liab_wan": 20298.78, "equity_wan": -111.86, "rev_wan": 0.0, "ni_wan": -269.22, "debt_ratio_pct": 100.55},
        "2025": {"assets_wan": 20446.06, "liab_wan": 20154.48, "equity_wan": 291.58, "rev_wan": 0.0, "ni_wan": 403.43, "debt_ratio_pct": 98.57},
    }
    for y, row in qc_fin.items():
        assert_close(f"qc_bs_{y}", D(str(row["assets_wan"])) - D(str(row["liab_wan"])), D(str(row["equity_wan"])), D("0.02"))
    for y, row in kd_fin.items():
        assert_close(f"kd_bs_{y}", D(str(row["assets_wan"])) - D(str(row["liab_wan"])), D(str(row["equity_wan"])), D("0.02"))

    # 检验南通乾创 2024 权益跃升 +13.20 亿元（同时注意 2025 负债 9.47 亿 vs 净资产 14.26 亿，营收三年为 0、亏损合计 -1.17 亿！）
    qc_eq_jump_24_yi = (D("143708.18") - D("11692.88")) / D("10000")
    qc_liab_drop_24_yi = (D("202981.13") - D("95763.27")) / D("10000")
    assert_close("qc_3y_cum_loss_wan", D("-5242.84") + D("-5383.55") + D("-1092.00"), D("-11718.39"), D("0.01"))
    # 南通乾创持有的中国天楹股份按 4.05 元估值 = 17.94 亿元，仅其单独持有股票市值为 25YE 总负债 9.47 亿的 1.89x；
    # 南通坤德持有的中国天楹股份按 4.05 元估值 = 3.05 亿元（98.21% 已质押），总负债 2.02 亿元，已几近零净值。
    qc_stock_mv_yi = sh_qc * px_1223 / D("100000000")
    kd_stock_mv_yi = sh_kd * px_1223 / D("100000000")
    assert_close("qc_stock_mv_vs_liab", qc_stock_mv_yi / (D("94697.47") / D("10000")), D("1.89"), D("0.02"))

    # 跨章硬对齐：实控人关联方资金拆借（期末归零式过桥）
    assert_close("cross_ch3_bridge_fy25_borrow", D("14.7380"), D(str(ch3_json["related_party_bridge_loans"]["annual"]["FY25"]["borrowed_yi"])), D("0.001"))
    assert_close("cross_ch3_bridge_26h1_borrow", D("7.4400"), D(str(ch3_json["related_party_bridge_loans"]["annual"]["26H1"]["borrowed_yi"])), D("0.001"))
    # 对比 2025-12-31 南通乾创账面总负债仅 9.47 亿元，FY25 全年拆借累计 14.74 亿元（26H1 7.44 亿元），证明高度依赖高频倒腾！

    # ------------------------------------------------------------------
    # 2. Urbaser 并购历史股东减持全账本 & 个人两融筹码
    # ------------------------------------------------------------------
    urb_issue_px = D("5.89")  # 2019-01-31 发行股份购买资产定价（108,721.4942 万股，股份对价 64.0370 亿 + 现金 24.7829 亿 = 88.8198 亿）
    # 扣除 2021-2025 历年累计每股现金分红（FY19/20=0, FY21=0.10, FY22=0, FY23=0.021, FY24=0.0352, FY25=0.036）
    cum_dps_19_25 = D("0.10") + D("0.021") + D("0.0352") + D("0.036")
    eff_cost_2019 = urb_issue_px - cum_dps_19_25
    urb_loss_vs_405_pct = (px_1223 / eff_cost_2019 - D("1")) * D("100")
    assert_close("cum_dps_19_25", cum_dps_19_25, D("0.1922"), D("0.0001"))
    assert_close("eff_cost_2019", eff_cost_2019, D("5.6978"), D("0.0001"))

    # 各历史产业股东 2019 初始获股 -> 最新披露剩余持股
    # 1) 中节能华禹并购基金
    cecep_init = D("211247623")
    cecep_25ye = D("202940723")  # 25AR: -8,306,900
    cecep_26q1 = D("193348423")  # 26Q1: -9,592,300
    cecep_260416 = D("191042523")  # TY2026-10: 2025-10-14~2026-04-16 累计 -20,205,100 降至 8.00%
    cecep_26h1 = D("187142523")  # 26H1 & 26Q3 稳定
    assert_close("cecep_ty2026_10_check", cecep_init - cecep_260416, D("20205100"), D("0"))
    cecep_sold_total = cecep_init - cecep_26h1
    # 2) 平安系一致行动人（平安人寿 + 平安置业 + 中平国瑀）
    pa_life_init = D("96460102")
    pa_prop_init = D("28938031")
    zpgy_init = D("91637097")
    pa_init_all = pa_life_init + pa_prop_init + zpgy_init  # 217,035,230 股（当时占总股本）
    # 2023-07-31 ~ 2023-08-01 平安置业先减持 3,600,000 股（均价 5.47 元，套现 1,969.20 万）-> 213,435,230？Wait check TY2024-01:
    # TY2024-01 p.2: 本次减持前平安置业 23,938,031 -> 减持后 20,338,031! (意味着 2023-06 前置业已减持 5,000,000 股)
    pa_pre_2025 = D("96460102") + D("20338031") + D("91637097")  # 208,435,230 股 (8.73%)
    assert_close("pa_pre_2025_check", pa_pre_2025, D("208435230"), D("0"))
    pa_w1 = D("17392700")   # 2025-12-12 ~ 12-18 (avg_close 5.8260)
    pa_w2 = D("29604600")   # 2025-12-22 ~ 2026-03-18 (avg_close 6.3676)
    pa_w3 = D("20000000")   # 2026-03-19 ~ 04-08 (avg_close 6.9971)
    pa_w4 = D("22036300")   # 2026-04-09 ~ 04-16 (avg_close 6.7017)
    pa_4w_sum = pa_w1 + pa_w2 + pa_w3 + pa_w4
    pa_remain_260416 = pa_pre_2025 - pa_4w_sum
    assert_close("pa_4w_sum", pa_4w_sum, D("89033600"), D("0"))
    assert_close("cross_setup_pa_sold", pa_4w_sum, D(str(setup_json["governance_and_chips"]["pingan_sold_total_shares"])), D("0"))
    assert_close("pa_remain_260416", pa_remain_260416, D("119401630"), D("0"))
    assert_close("cross_setup_pa_remain", pa_remain_260416, D(str(setup_json["governance_and_chips"]["pingan_remain_shares"])), D("0"))
    assert_close("pa_remain_pct", pa_remain_260416 / total_shares * D("100"), D("5.0000"), D("0.0001"))
    # 分波按腾讯日线均收盘估算套现金额（明确标注为“区间均收估算”，非成交回报实值）
    pa_est_cash_yi = (
        pa_w1 * D("5.8260") + pa_w2 * D("6.3676") + pa_w3 * D("6.9971") + pa_w4 * D("6.7017")
    ) / D("100000000")
    pa_est_vwap_proxy = pa_est_cash_yi * D("100000000") / pa_4w_sum

    # 3) 宁波梅山保税港区昊宇龙翔
    hy_init = D("99958973")
    hy_21ye = D("97058973")
    hy_22ye = D("73294675")
    hy_23ye = D("64032575")
    hy_24ye = D("44032575")
    hy_25ye = D("41374575")
    hy_26q3 = D("32420475")
    hy_sold_total = hy_init - hy_26q3

    # 三大 Urbaser 遗留产业资本合计剩余已知抛压筹码（中节能华禹 + 平安系 26-04 截止 + 昊宇龙翔）
    # 注意：平安人寿/置业已跌出前十且一致行动人触及 4.9999996% 线，此后减持免 5% 预披露/1% 整数倍提示！
    legacy_remain_sh = cecep_26h1 + pa_remain_260416 + hy_26q3
    legacy_remain_pct = legacy_remain_sh / total_shares * D("100")
    legacy_remain_mv_yi = legacy_remain_sh * px_1223 / D("100000000")

    # 2019 定增其余股东（如国同光楹、嘉兴合晟、尚融投资、齐家中和等）对比 21YE vs 26Q3 早已基本退出前十
    # 前十大个人融资融券账户（26Q3）
    gjs_credit = D("51794770")
    lhy_credit = D("26842000")
    sn_credit = D("18454700")
    sn_total = D("25953400")
    top10_credit_sum = gjs_credit + lhy_credit + sn_credit
    top10_credit_pct_total = top10_credit_sum / total_shares * D("100")
    assert_close("top10_credit_sum", top10_credit_sum, D("97091470"), D("0"))
    assert_close("cross_setup_credit", top10_credit_sum, D(str(setup_json["governance_and_chips"]["top10_credit_shares"])), D("0"))
    assert_close("top10_credit_pct", top10_credit_pct_total, D("4.07"), D("0.01"))
    top10_credit_mv_yi = top10_credit_sum * px_1223 / D("100000000")

    # 股东户数脉冲
    holders = {
        "21YE": 38019,
        "22YE": 43787,
        "23YE": 37048,
        "24YE": 44253,
        "25YE": 42185,
        "26Q1": 76462,
        "26H1": 56388,
        "26Q3": 57333,
    }
    holders_q1_spike_pct = (D(str(holders["26Q1"])) / D(str(holders["25YE"])) - D("1")) * D("100")
    assert_close("holders_q1_spike_pct", holders_q1_spike_pct, D("81.25"), D("0.05"))

    # ------------------------------------------------------------------
    # 3. 治理结构、董监高薪酬与股东会中小反对图谱
    # ------------------------------------------------------------------
    # 2021-2025 董监高税前报酬总额（万元）与归母净利（亿元）对比
    comp_history = [
        {"year": "FY21", "total_wan": D("537"), "chairman_wan": D("20"), "ceo_wan": D("36"), "cfo_wan": D("25"), "mao_wan": D("25"), "ind_dir_wan": D("12"), "np_parent_yi": D("7.2898")},
        {"year": "FY22", "total_wan": D("563"), "chairman_wan": D("20"), "ceo_wan": D("36"), "cfo_wan": D("25"), "mao_wan": D("25"), "ind_dir_wan": D("12"), "np_parent_yi": D("1.2349")},
        {"year": "FY23", "total_wan": D("543"), "chairman_wan": D("20"), "ceo_wan": D("36"), "cfo_wan": D("25"), "mao_wan": D("25"), "ind_dir_wan": D("12"), "np_parent_yi": D("3.3730")},
        {"year": "FY24", "total_wan": D("676"), "chairman_wan": D("20"), "ceo_wan": D("66"), "cfo_wan": D("50"), "mao_wan": D("50"), "ind_dir_wan": D("15"), "np_parent_yi": D("2.7998")},
        {"year": "FY25", "total_wan": D("867"), "chairman_wan": D("20"), "ceo_wan": D("90"), "cfo_wan": D("118"), "mao_wan": D("66"), "ind_dir_wan": D("15"), "np_parent_yi": D("2.8395")},
    ]
    comp_growth_21_25 = (D("867") / D("537") - D("1")) * D("100")
    cfo_growth_21_25 = (D("118") / D("25") - D("1")) * D("100")
    np_change_23_25 = (D("2.8395") / D("3.3730") - D("1")) * D("100")
    comp_growth_23_25 = (D("867") / D("543") - D("1")) * D("100")
    assert_close("comp_21_25_pct", comp_growth_21_25, D("61.45"), D("0.05"))
    assert_close("cfo_21_25_pct", cfo_growth_21_25, D("372.00"), D("0.05"))
    assert_close("comp_23_25_pct", comp_growth_23_25, D("59.67"), D("0.05"))
    assert_close("comp_25_to_np_pct", D("867") / (D("2.8395") * D("10000")) * D("100"), D("3.05"), D("0.02"))

    # 毕马威华振审计+内控费用（万元）
    audit_fees = [
        {"year": "FY21", "audit_wan": 360, "ic_wan": 90, "total_wan": 450},
        {"year": "FY22", "audit_wan": 373, "ic_wan": 95, "total_wan": 468},
        {"year": "FY23", "audit_wan": 396, "ic_wan": 100, "total_wan": 496},
        {"year": "FY24", "audit_wan": 420, "ic_wan": 100, "total_wan": 520},
        {"year": "FY25", "audit_wan": 436, "ic_wan": 100, "total_wan": 536},
    ]

    # 2025 AGM 关键表决检验
    agm_total_present = D("804180120")
    agm_small_present = D("23544152")
    assert_close("agm_guar_small_opp", D("16183952") / agm_small_present * D("100"), D("68.7387"), D("0.001"))
    assert_close("agm_credit_small_opp", D("4305200") / agm_small_present * D("100"), D("18.2856"), D("0.001"))
    assert_close("agm_comp_small_opp", D("3366200") / agm_small_present * D("100"), D("14.2974"), D("0.001"))
    assert_close("agm_div_small_opp", D("2757500") / agm_small_present * D("100"), D("11.7120"), D("0.001"))
    assert_close("cross_setup_guar_opp", D("68.74"), D(str(setup_json["governance_and_chips"]["agm2025_guar_small_opp_pct"])), D("0.01"))
    # 2026 EGM2 独董刘睿智中小同意率 79.1392%（反向反对/弃权 20.8608%）
    egm2_small_present = D("16121168")
    assert_close("egm2_lrz_small_agree", D("12758164") / egm2_small_present * D("100"), D("79.1392"), D("0.001"))
    assert_close("egm2_lrz_small_non_agree", (egm2_small_present - D("12758164")) / egm2_small_present * D("100"), D("20.8608"), D("0.001"))

    # ------------------------------------------------------------------
    # 4. 资本配置十年审计（Urbaser 买卖 / 回购 / 激励 / 分红 / ROIC）
    # ------------------------------------------------------------------
    # A. Urbaser 买与卖闭合
    urb_buy_total_yi = D("88.819835")
    urb_buy_cash_yi = D("24.782875")
    urb_buy_share_yi = D("64.036960")
    assert_close("urb_buy_split", urb_buy_cash_yi + urb_buy_share_yi, urb_buy_total_yi, D("0.0001"))
    urb_buy_shares = D("1087214942")
    assert_close("urb_buy_shares_px", urb_buy_shares * urb_issue_px / D("100000000"), urb_buy_share_yi, D("0.001"))
    # 2019-10 配套募资（财通基金+华融）总额 4.4476 亿，发行费竟高达 1.3672 亿（净额 3.0804 亿，费率 30.74%！）
    match_gross_yi = D("4.4476407436")
    match_net_yi = D("3.0804372334")
    match_fee_yi = match_gross_yi - match_net_yi
    match_fee_pct = match_fee_yi / match_gross_yi * D("100")
    assert_close("match_fee_pct", match_fee_pct, D("30.74"), D("0.02"))

    # 2021-10 出售 Urbaser 100% 股权
    urb_sell_gross_yi = D("109.3676712348")   # 21AR p.262/p.268 收到的股权转让现金
    urb_sell_sub_cash_yi = D("35.2645865965") # 丧失控制权日 Urbaser 持有现金
    urb_sell_net_cash_yi = urb_sell_gross_yi - urb_sell_sub_cash_yi
    assert_close("urb_sell_net_cash", urb_sell_net_cash_yi, D("74.1030846383"), D("0.0001"))
    urb_sell_gain_yi = D("3.2926328207")  # 投资收益 3.3467 亿 - OCI 转入 0.0541 亿
    assert_close("urb_sell_gain_check", D("3.3467213553") - D("0.0540885346"), urb_sell_gain_yi, D("0.0001"))

    # B. 两次股份回购 & 注销 vs 现价 4.05 元浮亏
    bb1_sh = D("22994115")
    bb1_amt_yi = D("0.9769961684")
    bb1_avg = bb1_amt_yi * D("100000000") / bb1_sh
    bb2_sh = D("112750413")
    bb2_amt_yi = D("6.5620394610")
    bb2_avg = bb2_amt_yi * D("100000000") / bb2_sh
    bb_tot_sh = bb1_sh + bb2_sh
    bb_tot_amt_yi = bb1_amt_yi + bb2_amt_yi
    bb_tot_avg = bb_tot_amt_yi * D("100000000") / bb_tot_sh
    bb_mv_at_405_yi = bb_tot_sh * px_1223 / D("100000000")
    bb_loss_at_405_yi = bb_mv_at_405_yi - bb_tot_amt_yi
    bb_loss_pct = (px_1223 / bb_tot_avg - D("1")) * D("100")
    assert_close("bb_tot_sh", bb_tot_sh, D("135744528"), D("0"))
    assert_close("bb_tot_amt_yi", bb_tot_amt_yi, D("7.5390"), D("0.0001"))
    assert_close("bb_tot_avg", bb_tot_avg, D("5.5538"), D("0.0005"))
    # 注：2023-08 因第二次回购承诺 8–15 亿实际仅完成 6.56 亿（达成下限 82.03%），遭江苏证监局出具警示函！
    bb2_shortfall_yi = D("8.00") - bb2_amt_yi
    bb2_done_pct = bb2_amt_yi / D("8.00") * D("100")
    assert_close("bb2_done_pct", bb2_done_pct, D("82.03"), D("0.02"))

    # C. 2023 股票期权激励全周期（行权价 3.94 元，授予 5,052.5 万份，364 人）
    opt_grant = D("5052.5")  # 万份
    opt_p1_cancel = D("1010.5") + D("107.2")    # 1,117.70
    opt_p2_cancel = D("1475.55") + D("102.0")   # 1,577.55
    opt_p3_cancel = D("1157.0") + D("40.25")    # 1,197.25
    opt_p4_remain = opt_grant - opt_p1_cancel - opt_p2_cancel - opt_p3_cancel
    assert_close("opt_p4_remain", opt_p4_remain, D("1160.00"), D("0.01"))
    # 对比高管获授占比（12 位董高合计 991 万份 / 5,052.5 万份 = 19.61%）
    opt_exec_wan = D(240 + 100 + 88 + 88 + 54 + 50 + 70 + 50 + 63 + 65 + 65 + 58)
    assert_close("opt_exec_wan", opt_exec_wan, D("991"), D("0"))
    opt_exec_pct = opt_exec_wan / opt_grant * D("100")
    opt_targets = [
        {"period": "P1(2023)", "rev_trig_yi": 73.70, "rev_act_yi": 53.24, "np_ded_trig_yi": 5.46, "np_ded_act_yi": 3.16, "np_target_yi": 7.98, "cancelled_wan": float(opt_p1_cancel)},
        {"period": "P2(2024)", "rev_trig_yi": 96.48, "rev_act_yi": 56.67, "np_ded_trig_yi": 8.38, "np_ded_act_yi": 2.52, "np_target_yi": 11.97, "cancelled_wan": float(opt_p2_cancel)},
        {"period": "P3(2025)", "rev_trig_yi": 115.91, "rev_act_yi": 52.83, "np_ded_trig_yi": 12.57, "np_ded_act_yi": 3.13, "np_target_yi": 17.96, "cancelled_wan": float(opt_p3_cancel)},
        {"period": "P4(2026)", "rev_trig_yi": 139.36, "rev_act_yi": 39.68, "np_ded_trig_yi": 18.85, "np_ded_act_yi": 2.98, "np_target_yi": 26.93, "cancelled_wan": 0.0, "note": "9M26实际"},
    ]

    # D. FY21–FY25 现金分红、回购与累计股东回报 vs 2019 股权融资
    div_hist = [
        {"year": "FY21", "dps": D("0.100"), "cash_div_yi": D("2.3880327690"), "buyback_yi": D("7.2025344350"), "np_parent_yi": D("7.2898477044")},
        {"year": "FY22", "dps": D("0.000"), "cash_div_yi": D("0.0000000000"), "buyback_yi": D("0.3365011944"), "np_parent_yi": D("1.2348513253")},
        {"year": "FY23", "dps": D("0.021"), "cash_div_yi": D("0.5014868518"), "buyback_yi": D("0.0000000000"), "np_parent_yi": D("3.3729527342")},
        {"year": "FY24", "dps": D("0.0352"), "cash_div_yi": D("0.8405874907"), "buyback_yi": D("0.0000000000"), "np_parent_yi": D("2.7997930866")},
        {"year": "FY25", "dps": D("0.036"), "cash_div_yi": D("0.8596917968"), "buyback_yi": D("0.0000000000"), "np_parent_yi": D("2.8394993262")},
    ]
    # 注：FY21-FY22 回购实施现金合计 = 7.5390356294 亿元（21AR 披露 2021 回购 7.2025 亿 + 2022 尾段 0.3365 亿）
    assert_close("bb_21_22_reconcile", D("7.2025344350") + D("0.3365011944"), bb_tot_amt_yi, D("0.0001"))
    cum_div_21_25_yi = sum(x["cash_div_yi"] for x in div_hist)
    cum_div_23_25_yi = sum(x["cash_div_yi"] for x in div_hist[2:])
    assert_close("cum_div_23_25_check", cum_div_23_25_yi, D("2.2017661393"), D("0.0001"))
    cum_shareholder_return_21_25_yi = cum_div_21_25_yi + bb_tot_amt_yi
    cum_np_21_25_yi = sum(x["np_parent_yi"] for x in div_hist)
    # 对比 2019 股权发行总对价（股份 64.04 亿 + 配套募资总额 4.45 亿 = 68.48 亿）
    eq_raised_2019_yi = urb_buy_share_yi + match_gross_yi

    # E. FY22–FY25（后 Urbaser 完整年度）标准 ROIC 核算（不含 2021 混合口径；2021 仅附注参考）
    # ROIC = NOPAT / 期初期末平均投入资本；NOPAT = (利润总额 + 利润表费用化利息支出) × (1 - 有效税率)
    # 投入资本 IC = 归母净资产 + 少数股东权益 + 第一档有息债租 - 非受限现金（即总权益 + 全口径净债）
    ic_end = {
        "21YE": D("109.3508") + D("2.1685") + D("74.1990") - D("31.4591"),
        "22YE": D("102.9118") + D("1.4691") + D("86.2460") - D("6.9010"),
        "23YE": D("106.5095") + D("1.8561") + D("102.0806") - D("3.3075"),
        "24YE": D("107.5382") + D("1.7873") + D("116.0587") - D("2.6508"),
        "25YE": D("108.9297") + D("1.9512") + D("137.4114") - D("7.8226"),
    }
    roic_raw = [
        {"year": "FY22", "ebt": D("2.5047"), "int_exp": D("2.5100"), "tax": D("1.2886"), "ic0": ic_end["21YE"], "ic1": ic_end["22YE"], "roe_pct": D("1.15")},
        {"year": "FY23", "ebt": D("4.2034"), "int_exp": D("3.5972"), "tax": D("0.3599"), "ic0": ic_end["22YE"], "ic1": ic_end["23YE"], "roe_pct": D("3.22")},
        {"year": "FY24", "ebt": D("4.6027"), "int_exp": D("4.9175"), "tax": D("1.4986"), "ic0": ic_end["23YE"], "ic1": ic_end["24YE"], "roe_pct": D("2.60")},
        {"year": "FY25", "ebt": D("4.0646"), "int_exp": D("4.6517"), "tax": D("1.1101"), "ic0": ic_end["24YE"], "ic1": ic_end["25YE"], "roe_pct": D("2.61")},
    ]
    roic_table = []
    for r in roic_raw:
        ebit = r["ebt"] + r["int_exp"]
        etr = r["tax"] / r["ebt"]
        nopat = ebit * (D("1") - etr)
        # 同时计算扣除 25% 标准法定税率口径，消除单年递延税波动（如 FY23 ETR 8.56%）
        nopat_std25 = ebit * D("0.75")
        avg_ic = (r["ic0"] + r["ic1"]) / D("2")
        roic_etr = nopat / avg_ic * D("100")
        roic_std25 = nopat_std25 / avg_ic * D("100")
        # 对比同期加权债务融资成本（ch3_json 披露 4.53%/4.63%/5.31%/4.65%）
        roic_table.append({
            "year": r["year"],
            "ebit_yi": q(ebit, 4),
            "etr_pct": q(etr * D("100"), 2),
            "nopat_etr_yi": q(nopat, 4),
            "nopat_std25_yi": q(nopat_std25, 4),
            "avg_ic_yi": q(avg_ic, 4),
            "roic_etr_pct": q(roic_etr, 2),
            "roic_std25_pct": q(roic_std25, 2),
            "roe_reported_pct": q(r["roe_pct"], 2),
        })
    # 校验 FY22–FY25 四年平均 ROIC（标准 25% 税率口径）远低于融资成本 4.6%–5.3%！
    avg_roic_std25 = sum(D(str(x["roic_std25_pct"])) for x in roic_table) / D("4")
    avg_roic_etr = sum(D(str(x["roic_etr_pct"])) for x in roic_table) / D("4")
    assert_true("roic_below_cost_of_debt", avg_roic_std25 < D("4.0"), f"avg_roic_std25={avg_roic_std25}%")

    # F. 股权再融资稀释模拟（若 2027 年被迫定增 20 亿元，按 4.05 元 / 8 折 3.24 元发行，注意主板破净定增存在国资/监管审慎及折价摊薄）
    refin_amt_yi = D("20.00")
    refin_scenarios = []
    for label, iss_px in [("按现价 4.05 元", D("4.05")), ("按 9 折 3.65 元", D("3.65")), ("按 8 折 3.24 元", D("3.24"))]:
        new_sh = refin_amt_yi * D("100000000") / iss_px
        dil_pct = new_sh / (total_shares + new_sh) * D("100")
        post_bvps = (eq_parent_26q3_yi + refin_amt_yi) * D("100000000") / (total_shares + new_sh)
        bvps_chg_pct = (post_bvps / bvps_26q3 - D("1")) * D("100")
        ctrl_post_pct = ctrl_shares / (total_shares + new_sh) * D("100")
        refin_scenarios.append({
            "scenario": label,
            "issue_px": q(iss_px, 2),
            "new_shares_yi": q(new_sh / D("100000000"), 4),
            "dilution_pct": q(dil_pct, 2),
            "post_bvps": q(post_bvps, 4),
            "bvps_chg_pct": q(bvps_chg_pct, 2),
            "ctrl_post_pct": q(ctrl_post_pct, 2),
        })

    # 校验再融资破净增发摊薄 BVPS：iss_px < 4.5522 元时 BVPS 必然下降！
    assert_true("refin_dilutes_bvps_405", D(str(refin_scenarios[0]["post_bvps"])) < bvps_26q3)
    assert_true("refin_dilutes_bvps_324", D(str(refin_scenarios[2]["post_bvps"])) < bvps_26q3)

    # 输出 JSON
    out = {
        "meta": {
            "company": "中国天楹（000035.SZ）",
            "chapter": "第5章｜民营家族治理、3.65元补充质押警报、Urbaser历史股东减持潮与资本配置审计",
            "updated": "2026-12-24",
            "price_anchor_date": "2026-12-23",
            "close_px": q(px_1223, 2),
            "total_shares": int(total_shares),
            "mkt_cap_yi": q(mkt_cap_yi, 4),
            "eq_parent_26q3_yi": q(eq_parent_26q3_yi, 4),
            "bvps_26q3": q(bvps_26q3, 4),
            "pb_26q3": q(pb_26q3, 4),
            "checks_passed": sum(1 for c in checks if c["pass"]),
            "checks_total": len(checks),
            "checks_failed": sum(1 for c in checks if not c["pass"]),
        },
        "controlling_group_and_pledge": {
            "holders_1128": {
                "nantong_qianchuang": {"shares": int(sh_qc), "pct_total": q(sh_qc / total_shares * D("100"), 2), "pledged": int(pl_qc_1128), "pledge_pct": q(pl_qc_1128 / sh_qc * D("100"), 2), "unpledged": int(unpl_qc), "mv_405_yi": q(qc_stock_mv_yi, 4)},
                "yan_shengjun": {"shares": int(sh_ysj), "pct_total": q(sh_ysj / total_shares * D("100"), 2), "locked_shares": int(sh_ysj_locked), "pledged": int(pl_ysj_1128), "pledge_pct": q(pl_ysj_1128 / sh_ysj * D("100"), 2), "unpledged": int(unpl_ysj)},
                "nantong_kunde": {"shares": int(sh_kd), "pct_total": q(sh_kd / total_shares * D("100"), 2), "pledged": int(pl_kd_1128), "pledge_pct": q(pl_kd_1128 / sh_kd * D("100"), 2), "unpledged": int(unpl_kd), "mv_405_yi": q(kd_stock_mv_yi, 4)},
                "total": {"shares": int(ctrl_shares), "pct_total": q(ctrl_pct, 2), "pledged": int(pl_total_1128), "pledge_of_held_pct": q(pl_of_held_pct, 2), "pledge_of_total_pct": q(pl_of_total_pct, 2), "unpledged": int(unpl_total)},
            },
            "maturity_and_debt_1128": {
                "within_6m_debt_yi": 2.80,
                "within_6m_shares_wan": 14006.0,
                "within_6m_of_held_pct": 22.88,
                "within_6m_of_total_pct": 5.87,
                "within_6_12m_debt_yi": q(d_6_12_yi, 2),
                "within_6_12m_shares_wan": q(sh_6_12_wan, 0),
                "within_1y_debt_yi": 5.50,
                "within_1y_shares_wan": 25416.0,
                "within_1y_of_held_pct": 41.52,
                "within_1y_of_total_pct": 10.64,
            },
            "zhongyuan_trust_trigger_forensics": {
                "init_date": "2025-11-14",
                "init_shares_wan": 11006.0,
                "init_close_px": q(zy_init_px, 2),
                "init_mv_yi": q(zy_init_mv_yi, 4),
                "est_debt_yi": 2.80,
                "init_cov_pct": q(zy_init_cov, 2),
                "topup_date": "2026-11-26",
                "topup_shares_wan": 3000.0,
                "low_52w_px": 3.65,
                "close_1126_px": 3.72,
                "cov_pre_topup_at_365_pct": q(zy_cov_pre_365, 2),
                "cov_pre_topup_at_372_pct": q(zy_cov_pre_372, 2),
                "cov_post_topup_at_365_pct": q(zy_cov_post_365, 2),
                "cov_post_topup_at_405_pct": q(zy_cov_post_405, 2),
                "pre_140_px": q(zy_pre_140_px, 2),
                "pre_150_px": q(zy_pre_150_px, 2),
                "post_150_px": q(zy_post_150_px, 2),
                "post_140_px": q(zy_post_140_px, 2),
                "post_130_px": q(zy_post_130_px, 2),
                "y1_550m_150_px": q(y1_150_px, 2),
                "y1_550m_140_px": q(y1_140_px, 2),
                "y1_550m_130_px": q(y1_130_px, 2),
            },
            "pledge_stress_matrix": pledge_stress_1y,
            "loan_backed_increases": {
                "round_1_202411_202505": {"bank": "浦发银行南京分行(承诺≤2亿/1年)", "shares": int(inc_2025_sh), "amt_yi": 2.86, "avg_px": q(inc_2025_avg, 4), "loss_pct": q(inc_2025_loss_pct, 2), "est_pnl_yi": q(inc_2025_pnl_yi, 4)},
                "round_2_202608_202611": {"bank": "平安银行深圳分行(承诺≤9,000万/3年)", "shares": int(inc_2026_sh), "amt_yi": 0.9997, "avg_px": q(inc_2026_avg, 4), "loss_pct": q(inc_2026_loss_pct, 2), "est_pnl_yi": q(inc_2026_pnl_yi, 4)},
            },
            "holding_cos_financials_unaudited": {
                "nantong_qianchuang": qc_fin,
                "nantong_kunde": kd_fin,
                "qc_eq_jump_2024_yi": q(qc_eq_jump_24_yi, 4),
                "qc_liab_drop_2024_yi": q(qc_liab_drop_24_yi, 4),
                "qc_3y_cum_loss_wan": -11718.39,
            },
        },
        "urbaser_legacy_and_chips": {
            "issue_px_2019": q(urb_issue_px, 2),
            "cum_dps_19_25": q(cum_dps_19_25, 4),
            "eff_cost_2019": q(eff_cost_2019, 4),
            "eff_loss_at_405_pct": q(urb_loss_vs_405_pct, 2),
            "cecep_huayu": {"init_2019": int(cecep_init), "end_25ye": int(cecep_25ye), "end_26q1": int(cecep_26q1), "end_260416": int(cecep_260416), "end_26q3": int(cecep_26h1), "sold_total": int(cecep_sold_total), "sold_pct_of_init": q(cecep_sold_total / cecep_init * D("100"), 2)},
            "pingan_group": {
                "init_2019": int(pa_init_all),
                "pre_202512": int(pa_pre_2025),
                "sold_4w": int(pa_4w_sum),
                "remain_260416": int(pa_remain_260416),
                "remain_pct": q(pa_remain_260416 / total_shares * D("100"), 4),
                "est_cash_yi_avg_close": q(pa_est_cash_yi, 4),
                "est_avg_px_proxy": q(pa_est_vwap_proxy, 4),
                "waves": [
                    {"window": "2025-12-12~2025-12-18", "shares": int(pa_w1), "avg_close": 5.8260, "est_yi": q(pa_w1 * D("5.8260") / D("100000000"), 4)},
                    {"window": "2025-12-22~2026-03-18", "shares": int(pa_w2), "avg_close": 6.3676, "est_yi": q(pa_w2 * D("6.3676") / D("100000000"), 4)},
                    {"window": "2026-03-19~2026-04-08", "shares": int(pa_w3), "avg_close": 6.9971, "est_yi": q(pa_w3 * D("6.9971") / D("100000000"), 4)},
                    {"window": "2026-04-09~2026-04-16", "shares": int(pa_w4), "avg_close": 6.7017, "est_yi": q(pa_w4 * D("6.7017") / D("100000000"), 4)},
                ],
            },
            "haoyu_longxiang": {"init_2019": int(hy_init), "end_21ye": int(hy_21ye), "end_22ye": int(hy_22ye), "end_23ye": int(hy_23ye), "end_24ye": int(hy_24ye), "end_25ye": int(hy_25ye), "end_26q3": int(hy_26q3), "sold_total": int(hy_sold_total), "sold_pct_of_init": q(hy_sold_total / hy_init * D("100"), 2)},
            "legacy_known_remain": {"shares": int(legacy_remain_sh), "pct_total": q(legacy_remain_pct, 2), "mv_405_yi": q(legacy_remain_mv_yi, 4)},
            "top10_credit_accounts_26q3": {"guo_jinsong": int(gjs_credit), "li_hongying": int(lhy_credit), "shen_ning_credit": int(sn_credit), "shen_ning_total": int(sn_total), "credit_sum": int(top10_credit_sum), "pct_total": q(top10_credit_pct_total, 2), "mv_405_yi": q(top10_credit_mv_yi, 4)},
            "holders_history": holders,
            "holders_26q1_spike_pct": q(holders_q1_spike_pct, 2),
        },
        "governance_and_voting": {
            "comp_history": [{k: (float(v) if isinstance(v, Decimal) else v) for k, v in row.items()} for row in comp_history],
            "comp_growth_21_25_pct": q(comp_growth_21_25, 2),
            "cfo_growth_21_25_pct": q(cfo_growth_21_25, 2),
            "comp_growth_23_25_pct": q(comp_growth_23_25, 2),
            "np_change_23_25_pct": q(np_change_23_25, 2),
            "audit_fees_kpmg": audit_fees,
            "agm_2025_small_opp_pct": {
                "guarantees_154yi": 68.74,
                "credit_154yi": 18.29,
                "comp_2026_plan": 14.30,
                "comp_policy": 12.95,
                "dividend_2025": 11.71,
                "board_report": 11.64,
                "annual_report": 11.63,
                "kpmg_reappoint": 11.57,
                "financial_final": 11.38,
            },
            "egm1_2026_bond_10yi_small_opp_pct": 4.58,
            "egm2_2026_board_small_agree_pct": {
                "严圣军": 88.40,
                "茅洪菊": 88.11,
                "杨东升_独董": 87.40,
                "李树华_独董": 87.38,
                "曹德标": 86.92,
                "涂海洪": 86.14,
                "刘睿智_独董": 79.14,
            },
        },
        "capital_allocation_audit": {
            "urbaser_roundtrip": {
                "buy_2019_total_yi": q(urb_buy_total_yi, 4),
                "buy_2019_cash_yi": q(urb_buy_cash_yi, 4),
                "buy_2019_share_yi": q(urb_buy_share_yi, 4),
                "matching_fundraise_gross_yi": q(match_gross_yi, 4),
                "matching_fundraise_net_yi": q(match_net_yi, 4),
                "matching_fee_yi": q(match_fee_yi, 4),
                "matching_fee_pct": q(match_fee_pct, 2),
                "sell_2021_cash_yi": q(urb_sell_gross_yi, 4),
                "sell_2021_sub_cash_yi": q(urb_sell_sub_cash_yi, 4),
                "sell_2021_net_cash_yi": q(urb_sell_net_cash_yi, 4),
                "sell_2021_accounting_gain_yi": q(urb_sell_gain_yi, 4),
            },
            "buybacks": {
                "round_1_2021": {"shares": int(bb1_sh), "amt_yi": q(bb1_amt_yi, 4), "avg_px": q(bb1_avg, 4), "cancel_date": "2024-10-25"},
                "round_2_2021_2022": {"shares": int(bb2_sh), "amt_yi": q(bb2_amt_yi, 4), "avg_px": q(bb2_avg, 4), "cancel_date": "2025-10-28", "target_floor_yi": 8.00, "done_pct_of_floor": q(bb2_done_pct, 2), "shortfall_yi": q(bb2_shortfall_yi, 4)},
                "total": {"shares": int(bb_tot_sh), "amt_yi": q(bb_tot_amt_yi, 4), "avg_px": q(bb_tot_avg, 4), "mv_at_405_yi": q(bb_mv_at_405_yi, 4), "pnl_at_405_yi": q(bb_loss_at_405_yi, 4), "loss_pct": q(bb_loss_pct, 2)},
            },
            "stock_option_2023": {
                "grant_date": "2023-10-30",
                "exercise_px": 3.94,
                "grant_wan": float(opt_grant),
                "grant_people": 364,
                "exec_12_wan": float(opt_exec_wan),
                "exec_share_pct": q(opt_exec_pct, 2),
                "p4_remain_wan": float(opt_p4_remain),
                "targets_vs_actual": opt_targets,
            },
            "dividends_and_returns": {
                "history": [{k: (float(v) if isinstance(v, Decimal) else v) for k, v in row.items()} for row in div_hist],
                "cum_cash_div_21_25_yi": q(cum_div_21_25_yi, 4),
                "cum_cash_div_23_25_yi": q(cum_div_23_25_yi, 4),
                "cum_buyback_yi": q(bb_tot_amt_yi, 4),
                "cum_total_return_21_25_yi": q(cum_shareholder_return_21_25_yi, 4),
                "cum_np_parent_21_25_yi": q(cum_np_21_25_yi, 4),
                "eq_raised_2019_yi": q(eq_raised_2019_yi, 4),
                "total_return_to_2019_eq_pct": q(cum_shareholder_return_21_25_yi / eq_raised_2019_yi * D("100"), 2),
            },
            "roic_2022_2025": roic_table,
            "avg_roic_std25_pct": q(avg_roic_std25, 2),
            "avg_roic_etr_pct": q(avg_roic_etr, 2),
            "refinancing_dilution_20yi": refin_scenarios,
        },
        "checks": checks,
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"PASSED {out['meta']['checks_passed']}/{out['meta']['checks_total']} checks (failed={out['meta']['checks_failed']})")
    print(f"Wrote: {OUT_JSON}")


if __name__ == "__main__":
    main()
