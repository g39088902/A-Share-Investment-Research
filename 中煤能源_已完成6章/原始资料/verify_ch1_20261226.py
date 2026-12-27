"""
中煤能源（601898.SH / 01898.HK）第一章深度研究：
煤炭资源底盘、多基地权益穿透与2026减产破案 — 28位 Decimal 自动化复算脚本

依据：
  1. 立项复算底账：《中煤能源_立项复算_20261226.json》（冻结 2026-12-24 行情与基准指标）
  2. 中煤能源：2023/2024/2025 年报（CNINFO）、2025 年度及 2026 中期业绩公告（HKEXnews）、
     2025Q3/2026Q1/2026H1/2026Q3 季报及半年报、2026年1–11月主要生产经营数据公告
  3. 官方投关汇编：《2026_投资者关系活动记录单汇编.md》（上交所上证e互动/CNINFO官方原件）
  4. 上海能源（600508.SH）：20240321 苇子沟概算调整公告、2025 年报、2026 半年报、2026 三季报

输出：
  中煤能源/原始资料/中煤能源_第一章煤炭底盘权益穿透与减产破案复算_20261226.json
"""

import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28
D = Decimal

OUT_PATH = Path(__file__).with_name("中煤能源_第一章煤炭底盘权益穿透与减产破案复算_20261226.json")
SETUP_JSON = Path(__file__).with_name("中煤能源_立项复算_20261226.json")


def q(val, places=2):
    fmt = "1" if places == 0 else "0." + "0" * places
    return val.quantize(D(fmt), rounding=ROUND_HALF_UP)


def pct_chg(new, old):
    return (new - old) / old * D("100")


CHECKS = []


def check(name, actual, expected, tol=D("0.01")):
    diff = abs(actual - expected)
    ok = diff <= tol
    CHECKS.append({
        "name": name,
        "actual": str(actual),
        "expected": str(expected),
        "diff": str(diff),
        "tol": str(tol),
        "pass": ok,
    })
    return ok


def main():
    setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
    results = {
        "meta": {
            "company": "中国中煤能源股份有限公司 (601898.SH / 01898.HK)",
            "chapter": "Chapter 1: 煤炭资源底盘、多基地权益穿透与2026减产破案",
            "valuation_date": "2026-12-24",
            "precision": "Decimal 28 digits",
        }
    }

    # =========================================================================
    # 模块 1：立项基准锚定 + 上海能源（600508.SH）送转后市值穿透
    # =========================================================================
    ms = setup["market_and_shares"]
    a_price = D(ms["a_close_20261224"])
    h_price_hkd = D(ms["h_close_20261224_hkd"])
    fx_hkd_cny = D(ms["fx_hkd_cny_cfets_20261224"])
    h_price_cny = h_price_hkd * fx_hkd_cny
    ah_premium_pct = (a_price / h_price_cny - D("1")) * D("100")

    mv_all_a_yi = D(ms["mv_all_a_yi"])
    mv_hybrid_yi = D(ms["mv_hybrid_yi"])
    mv_all_h_yi = D(ms["mv_all_h_cny_yi"])

    check("M1_立项冻结A股收盘价", a_price, D("14.020"), D("0.001"))
    check("M1_立项冻结H股折人民币", q(h_price_cny, 4), D("9.0336"), D("0.0001"))
    check("M1_立项冻结AH溢价率(%)", q(ah_premium_pct, 2), D("55.20"), D("0.01"))
    check("M1_立项全A口径市值(亿元)", mv_all_a_yi, D("1858.86"), D("0.01"))
    check("M1_立项全H口径市值(亿元)", mv_all_h_yi, D("1197.73"), D("0.01"))

    # 上海能源（600508.SH）2026年6月实施每10股送红股3股转增1股（合计1.4x）
    se_old_shares = D("722718000")
    se_new_shares = D("1011805200")
    check("M1_上海能源送转股本倍数_1.4x", se_old_shares * D("1.4"), se_new_shares, D("0"))

    se_price_1224 = D("7.850")  # 2026-12-24 官方收盘价；12-25参考7.770
    se_price_1225 = D("7.770")
    se_mv_yi = se_new_shares * se_price_1224 / D("100000000")
    se_cc_shares = D("635190266")  # 上海能源26Q3前十大股东
    se_cc_ratio_exact = se_cc_shares / se_new_shares * D("100")
    se_cc_ratio_rpt = D("62.78")
    se_cc_mv_exact_yi = se_cc_shares * se_price_1224 / D("100000000")
    se_cc_mv_rpt_yi = se_mv_yi * se_cc_ratio_rpt / D("100")
    se_equity_26q3_yi = D("12838441381.89") / D("100000000")  # SE 26Q3 p.2
    se_pb_26q3 = se_mv_yi / se_equity_26q3_yi

    check("M1_上海能源2026-12-24总市值(亿元)", q(se_mv_yi, 4), D("79.4267"), D("0.0001"))
    check("M1_上海能源中煤持股精准比例(%)", q(se_cc_ratio_exact, 4), D("62.7779"), D("0.0001"))
    check("M1_上海能源中煤精准持股对齐披露62.78%", q(se_cc_ratio_exact, 2), se_cc_ratio_rpt, D("0.01"))
    check("M1_中煤所持上海能源市值(亿元_精准股数)", q(se_cc_mv_exact_yi, 4), D("49.8624"), D("0.0001"))
    check("M1_中煤所持上海能源市值占全A市值(%)", q(se_cc_mv_exact_yi / mv_all_a_yi * D("100"), 2), D("2.68"), D("0.01"))
    check("M1_中煤所持上海能源市值占全H市值(%)", q(se_cc_mv_exact_yi / mv_all_h_yi * D("100"), 2), D("4.16"), D("0.01"))
    check("M1_上海能源PB(vs26Q3归母净资产)", q(se_pb_26q3, 4), D("0.6187"), D("0.0001"))

    results["module1_market_anchors"] = {
        "cc_a_price_cny": str(a_price),
        "cc_h_price_cny": str(q(h_price_cny, 4)),
        "cc_ah_premium_pct": str(q(ah_premium_pct, 2)),
        "se_old_shares": str(se_old_shares),
        "se_post_bonus_shares": str(se_new_shares),
        "se_price_20261224_cny": str(se_price_1224),
        "se_price_20261225_ref_cny": str(se_price_1225),
        "se_total_mv_yi": str(q(se_mv_yi, 4)),
        "se_cc_shares": str(se_cc_shares),
        "se_cc_pct_exact": str(q(se_cc_ratio_exact, 4)),
        "se_cc_mv_yi": str(q(se_cc_mv_exact_yi, 4)),
        "se_equity_26q3_yi": str(q(se_equity_26q3_yi, 4)),
        "se_pb_26q3": str(q(se_pb_26q3, 4)),
        "se_stake_pct_of_cc_all_a": str(q(se_cc_mv_exact_yi / mv_all_a_yi * D("100"), 2)),
        "se_stake_pct_of_cc_all_h": str(q(se_cc_mv_exact_yi / mv_all_h_yi * D("100"), 2)),
    }

    # =========================================================================
    # 模块 2：煤炭分部业务剥离与煤种盈利杠杆（FY23–9M26）
    # =========================================================================
    # 25AR p.19-20（未经抵销分部间交易）& 26H1 p.18-20 & 26Q3 p.5-6
    fy24_group_gp = D("470.84")
    fy24_coal_seg_rev, fy24_coal_seg_cost, fy24_coal_seg_gp = D("1607.12"), D("1210.84"), D("396.28")
    fy24_self_rev, fy24_self_cost, fy24_self_gp = D("773.03"), D("387.74"), D("385.29")
    fy24_buy_rev, fy24_buy_cost, fy24_buy_gp = D("827.04"), D("819.11"), D("7.93")  # 537.10+289.94=827.04

    fy25_group_gp = D("407.00")
    fy25_coal_seg_rev, fy25_coal_seg_cost, fy25_coal_seg_gp = D("1203.97"), D("878.24"), D("325.73")
    fy25_self_rev, fy25_self_cost, fy25_self_gp = D("660.82"), D("342.97"), D("317.85")
    fy25_buy_rev, fy25_buy_cost, fy25_buy_gp = D("537.10"), D("531.44"), D("5.66")

    h1_25_group_gp = D("183.23")
    h1_25_coal_seg_rev, h1_25_coal_seg_cost, h1_25_coal_seg_gp = D("605.68"), D("462.21"), D("143.47")
    h1_25_self_rev, h1_25_self_cost, h1_25_self_gp = D("315.41"), D("176.49"), D("138.92")
    h1_25_buy_rev, h1_25_buy_cost, h1_25_buy_gp = D("287.62"), D("283.87"), D("3.75")

    h1_26_group_gp = D("196.88")
    h1_26_coal_seg_rev, h1_26_coal_seg_cost, h1_26_coal_seg_gp = D("579.46"), D("429.46"), D("150.00")
    h1_26_self_rev, h1_26_self_cost, h1_26_self_gp = D("321.90"), D("175.47"), D("146.43")
    h1_26_buy_rev, h1_26_buy_cost, h1_26_buy_gp = D("254.23"), D("251.92"), D("2.31")

    m9_25_coal_rev, m9_25_coal_cost, m9_25_coal_gp = D("893.33"), D("668.13"), D("225.20")
    m9_25_self_rev, m9_25_buy_rev = D("481.27"), D("411.82")
    m9_26_coal_rev, m9_26_coal_cost, m9_26_coal_gp = D("930.50"), D("684.34"), D("246.16")
    m9_26_self_rev, m9_26_buy_rev = D("521.07"), D("407.52")

    check("M2_FY24煤炭分部毛利勾稽", fy24_coal_seg_rev - fy24_coal_seg_cost, fy24_coal_seg_gp)
    check("M2_FY24买断贸易煤反推收入勾稽", fy24_buy_rev - fy24_buy_cost, fy24_buy_gp)
    check("M2_FY25煤炭分部毛利勾稽", fy25_coal_seg_rev - fy25_coal_seg_cost, fy25_coal_seg_gp)
    check("M2_FY25自产煤毛利勾稽", fy25_self_rev - fy25_self_cost, fy25_self_gp)
    check("M2_FY25买断贸易煤毛利勾稽", fy25_buy_rev - fy25_buy_cost, fy25_buy_gp)
    check("M2_FY25自产煤占煤炭分部毛利(%)", q(fy25_self_gp / fy25_coal_seg_gp * D("100"), 2), D("97.58"))
    check("M2_FY25自产煤占集团毛利(%)", q(fy25_self_gp / fy25_group_gp * D("100"), 2), D("78.10"))
    check("M2_FY25买断煤占煤炭分部收入(%)", q(fy25_buy_rev / fy25_coal_seg_rev * D("100"), 2), D("44.61"))
    check("M2_FY25买断煤占煤炭分部毛利(%)", q(fy25_buy_gp / fy25_coal_seg_gp * D("100"), 2), D("1.74"))
    check("M2_FY25买断煤毛利率(%)", q(fy25_buy_gp / fy25_buy_rev * D("100"), 2), D("1.05"))
    check("M2_26H1煤炭分部毛利勾稽", h1_26_coal_seg_rev - h1_26_coal_seg_cost, h1_26_coal_seg_gp)
    check("M2_26H1自产煤占煤炭分部毛利(%)", q(h1_26_self_gp / h1_26_coal_seg_gp * D("100"), 2), D("97.62"))
    check("M2_26H1自产煤占集团毛利(%)", q(h1_26_self_gp / h1_26_group_gp * D("100"), 2), D("74.38"))
    check("M2_26H1买断煤毛利率(%)", q(h1_26_buy_gp / h1_26_buy_rev * D("100"), 2), D("0.91"))
    check("M2_26H1代理煤量同比增幅(%)", q(pct_chg(D("1197"), D("66")), 1), D("1713.6"), D("0.1"))
    check("M2_9M26代理煤量同比增幅(%)", q(pct_chg(D("1906"), D("106")), 1), D("1698.1"), D("0.1"))
    check("M2_9M26煤炭分部毛利勾稽", m9_26_coal_rev - m9_26_coal_cost, m9_26_coal_gp)

    # 动力煤 vs 炼焦煤盈利拆解（FY23 / FY24 / FY25 / 26H1 / 9M26）
    coal_mix = {
        "FY23": {
            "th_prod": D("12330"), "th_sales": D("12298"), "th_rev": D("654.59"), "th_cost": D("378.05"), "th_gp": D("276.54"),
            "ck_prod": D("1092"),  "ck_sales": D("1093"),  "ck_rev": D("151.60"), "ck_cost": D("33.08"),  "ck_gp": D("118.52"),
        },
        "FY24": {
            "th_prod": D("12617"), "th_sales": D("12626"), "th_rev": D("630.47"), "th_cost": D("349.06"), "th_gp": D("281.41"),
            "ck_prod": D("1140"),  "ck_sales": D("1137"),  "ck_rev": D("142.56"), "ck_cost": D("38.68"),  "ck_gp": D("103.88"),
        },
        "FY25": {
            "th_prod": D("12486"), "th_sales": D("12628"), "th_rev": D("565.20"), "th_cost": D("310.84"), "th_gp": D("254.36"),
            "ck_prod": D("1024"),  "ck_sales": D("1008"),  "ck_rev": D("95.62"),  "ck_cost": D("32.13"),  "ck_gp": D("63.49"),
        },
    }
    mix_metrics = {}
    for yr, d in coal_mix.items():
        tot_sales = d["th_sales"] + d["ck_sales"]
        tot_gp = d["th_gp"] + d["ck_gp"]
        th_gp_t = d["th_gp"] * D("10000") / d["th_sales"]
        ck_gp_t = d["ck_gp"] * D("10000") / d["ck_sales"]
        ck_vol_share = d["ck_sales"] / tot_sales * D("100")
        ck_gp_share = d["ck_gp"] / tot_gp * D("100")
        ck_vs_th_ratio = ck_gp_t / th_gp_t
        mix_metrics[yr] = {
            "th_gp_per_t": str(q(th_gp_t, 2)),
            "ck_gp_per_t": str(q(ck_gp_t, 2)),
            "ck_vol_share_pct": str(q(ck_vol_share, 2)),
            "ck_gp_share_pct": str(q(ck_gp_share, 2)),
            "ck_vs_th_gp_multiple": str(q(ck_vs_th_ratio, 2)),
        }

    check("M2_FY23焦煤销量占比(%)", D(mix_metrics["FY23"]["ck_vol_share_pct"]), D("8.16"))
    check("M2_FY23焦煤毛利占比(%)", D(mix_metrics["FY23"]["ck_gp_share_pct"]), D("30.00"))
    check("M2_FY23焦煤与动力煤吨毛利倍数", D(mix_metrics["FY23"]["ck_vs_th_gp_multiple"]), D("4.82"))
    check("M2_FY24焦煤毛利占比(%)", D(mix_metrics["FY24"]["ck_gp_share_pct"]), D("26.96"))
    check("M2_FY25焦煤销量占比(%)", D(mix_metrics["FY25"]["ck_vol_share_pct"]), D("7.39"))
    check("M2_FY25焦煤毛利占比(%)", D(mix_metrics["FY25"]["ck_gp_share_pct"]), D("19.97"))
    check("M2_FY25焦煤吨毛利(元/t)", D(mix_metrics["FY25"]["ck_gp_per_t"]), D("629.86"))
    check("M2_FY25动力煤吨毛利(元/t)", D(mix_metrics["FY25"]["th_gp_per_t"]), D("201.43"))
    check("M2_FY25焦煤与动力煤吨毛利倍数", D(mix_metrics["FY25"]["ck_vs_th_gp_multiple"]), D("3.13"))

    # 26H1 & 9M26 炼焦煤单季反推（26Q3单季）
    ck_sales_26h1, ck_asp_26h1 = D("357"), D("1017")
    ck_sales_9m26, ck_asp_9m26 = D("589"), D("1192")
    ck_sales_26q3 = ck_sales_9m26 - ck_sales_26h1
    ck_sales_25h1, ck_sales_9m25 = D("505"), D("756")
    ck_sales_25q3 = ck_sales_9m25 - ck_sales_25h1
    ck_asp_26q3_implied = (ck_sales_9m26 * ck_asp_9m26 - ck_sales_26h1 * ck_asp_26h1) / ck_sales_26q3

    check("M2_26Q3单季炼焦煤销量(万吨)", ck_sales_26q3, D("232"), D("0"))
    check("M2_26Q3单季炼焦煤销量同比(%)", q(pct_chg(ck_sales_26q3, ck_sales_25q3), 2), D("-7.57"))
    check("M2_26Q3单季炼焦煤隐含均价(元/t)", q(ck_asp_26q3_implied, 2), D("1461.29"), D("0.01"))
    # 分部资产占比核验（25AR p.247，万元 -> 亿元）
    coal_seg_assets_25 = D("176794124")
    total_assets_25 = D("370254237")
    check("M2_FY25煤炭分部资产占集团总资产(%)", q(coal_seg_assets_25 / total_assets_25 * D("100"), 2), D("47.75"))
    check("M2_FY25煤炭分部ROE/ROA代理(分部净利/分部资产%)", q(D("17577990") / coal_seg_assets_25 * D("100"), 2), D("9.94"))
    check("M2_FY25自产煤单位毛利(元/t)", q(fy25_self_gp * D("10000") / D("13636"), 2), D("233.10"))
    check("M2_26H1自产煤单位毛利(元/t)", q(h1_26_self_gp * D("10000") / D("6142"), 2), D("238.41"))
    check("M2_25H1自产煤单位毛利(元/t)", q(h1_25_self_gp * D("10000") / D("6711"), 2), D("207.00"))
    check("M2_FY24自产煤单位毛利(元/t)", q(fy24_self_gp * D("10000") / D("13763"), 2), D("279.95"))
    check("M2_FY23自产煤单位毛利(元/t)", q(D("395.06") * D("10000") / D("13391"), 2), D("295.02"))

    results["module2_segment_and_coal_mix"] = {
        "fy25_self_gp_share_of_coal_seg_pct": str(q(fy25_self_gp / fy25_coal_seg_gp * D("100"), 2)),
        "fy25_self_gp_share_of_group_pct": str(q(fy25_self_gp / fy25_group_gp * D("100"), 2)),
        "fy25_buyout_gm_pct": str(q(fy25_buy_gp / fy25_buy_rev * D("100"), 2)),
        "h1_26_self_gp_share_of_coal_seg_pct": str(q(h1_26_self_gp / h1_26_coal_seg_gp * D("100"), 2)),
        "h1_26_buyout_gm_pct": str(q(h1_26_buy_gp / h1_26_buy_rev * D("100"), 2)),
        "coal_mix_fy23_to_fy25": mix_metrics,
        "coking_26q3_standalone_sales_wt": str(ck_sales_26q3),
        "coking_26q3_implied_asp_cny_t": str(q(ck_asp_26q3_implied, 2)),
    }

    # =========================================================================
    # 模块 3：煤炭储量、资源寿命、区域异常重估与减值审计
    # =========================================================================
    res_data = {
        "2023": {"res": D("266.48"), "rec": D("138.71"), "prv": D("49.60"), "dep": D("2.10"), "im_rec": D("52.95"), "xj_prv": D("2.18"), "sx_ant_rec": D("3.32")},
        "2024": {"res": D("265.20"), "rec": D("138.21"), "prv": D("49.15"), "dep": D("1.94"), "im_rec": D("50.33"), "xj_prv": D("0.54"), "sx_ant_rec": D("1.54")},
        "2025": {"res": D("263.42"), "rec": D("129.05"), "prv": D("48.94"), "dep": D("1.87"), "im_rec": D("42.37"), "xj_prv": D("0.53"), "sx_ant_rec": D("1.54")},
    }
    im_drop_25 = res_data["2025"]["im_rec"] - res_data["2024"]["im_rec"]
    im_drop_2yr = res_data["2025"]["im_rec"] - res_data["2023"]["im_rec"]
    grp_rec_drop_25 = res_data["2025"]["rec"] - res_data["2024"]["rec"]
    life_rec_25 = res_data["2025"]["rec"] / res_data["2025"]["dep"]
    life_prv_25 = res_data["2025"]["prv"] / res_data["2025"]["dep"]

    check("M3_FY25集团可采储量变动(亿t)", grp_rec_drop_25, D("-9.16"))
    check("M3_FY25集团可采储量降幅(%)", q(pct_chg(res_data["2025"]["rec"], res_data["2024"]["rec"]), 2), D("-6.63"))
    check("M3_FY25内蒙可采储量变动(亿t)", im_drop_25, D("-7.96"))
    check("M3_FY25内蒙可采储量同比降幅(%)", q(pct_chg(res_data["2025"]["im_rec"], res_data["2024"]["im_rec"]), 2), D("-15.82"))
    check("M3_2023-2025内蒙可采两年降幅(%)", q(pct_chg(res_data["2025"]["im_rec"], res_data["2023"]["im_rec"]), 2), D("-19.98"))
    check("M3_FY25内蒙可采降幅占全集团比例(%)", q(im_drop_25 / grp_rec_drop_25 * D("100"), 2), D("86.90"))
    check("M3_新疆证实储量2023至2025降幅(%)", q(pct_chg(res_data["2025"]["xj_prv"], res_data["2023"]["xj_prv"]), 2), D("-75.69"))
    check("M3_按FY25动用资源量算可采年限(年)", q(life_rec_25, 2), D("69.01"))
    check("M3_按FY25动用资源量算证实年限(年)", q(life_prv_25, 2), D("26.17"))
    # 分省可采储量加总勾稽（23AR/24AR/25AR 矿区表）
    check("M3_FY23分省可采储量加总(亿t)", D("43.76") + D("52.95") + D("1.41") + D("2.12") + D("34.95") + D("3.52"), D("138.71"), D("0"))
    check("M3_FY24分省可采储量加总(亿t)", D("47.52") + D("50.33") + D("1.39") + D("2.07") + D("33.11") + D("3.79"), D("138.21"), D("0"))
    check("M3_FY25分省可采储量加总(亿t)", D("46.72") + D("42.37") + D("1.39") + D("2.02") + D("32.87") + D("3.68"), D("129.05"), D("0"))
    check("M3_FY25分省资源量加总(亿t)", D("110.02") + D("87.26") + D("3.06") + D("6.12") + D("50.68") + D("6.28"), D("263.42"), D("0"))
    check("M3_FY25分省证实储量加总(亿t)", D("16.55") + D("18.44") + D("0.73") + D("1.41") + D("11.28") + D("0.53"), D("48.94"), D("0"))
    check("M3_山西无烟煤可采储量23至25降幅(%)", q(pct_chg(D("1.54"), D("3.32")), 2), D("-53.61"))

    # 上海能源（25AR p.17）单口径新疆证实储量 292,278,750 t = 2.9228 亿t vs 合并口径新疆证实仅 0.53 亿t
    se_xj_prv_yi = D("292278750") / D("100000000")
    check("M3_上海能源新疆证实储量(亿t)反超母公司合并口径", q(se_xj_prv_yi, 4), D("2.9228"), D("0.0001"))

    # 无形资产（采矿权/探矿权）与母公司长期股权投资减值（千元 -> 亿元）
    mining_25_orig, mining_25_net = D("49385176") / D("100000"), D("38403901") / D("100000")
    mining_26h1_orig, mining_26h1_net = D("46498116") / D("100000"), D("34789020") / D("100000")
    mining_refund_adj = D("2889145") / D("100000")
    expl_25_orig, expl_impair, expl_25_net = D("11901482") / D("100000"), D("6285452") / D("100000"), D("5616030") / D("100000")
    expl_26h1_orig, expl_26h1_add, expl_26h1_net = D("13681037") / D("100000"), D("1779555") / D("100000"), D("7395585") / D("100000")

    check("M3_FY25采矿权期末净值(亿元)", q(mining_25_net, 2), D("384.04"))
    check("M3_26H1采矿权期末净值(亿元)", q(mining_26h1_net, 2), D("347.89"))
    check("M3_FY25采矿权摊销占期初净值(%)", q(D("1466314") / D("40176524") * D("100"), 2), D("3.65"))

    check("M3_探矿权减值计提比例_25YE(%)", q(expl_impair / expl_25_orig * D("100"), 2), D("52.81"))
    check("M3_探矿权26H1新增勾稽(亿元)", expl_25_orig + expl_26h1_add, expl_26h1_orig, D("0.0001"))
    check("M3_探矿权减值计提比例_26H1(%)", q(expl_impair / expl_26h1_orig * D("100"), 2), D("45.94"))
    check("M3_采矿权26H1原值因退回矿权差价调减(亿元)", q(mining_refund_adj, 2), D("28.89"))

    parent_sub_impair_k = {
        "银河鸿泰": D("3716588"),
        "黑龙江煤化工": D("1107152"),
        "焦化控股": D("911478"),
        "哈密煤业": D("614766"),
        "晋昶矿业": D("25500"),
        "禹硕矿业": D("23532"),
    }
    parent_impair_tot_k = sum(parent_sub_impair_k.values())
    check("M3_母公司子公司长投减值6项加总(千元)", parent_impair_tot_k, D("6399016"), D("0"))
    check("M3_银河鸿泰2026年4月债转股增资本公积(亿元)", D("752779") / D("100000"), D("7.53"), D("0.01"))

    results["module3_reserves_and_impairments"] = {
        "fy25_im_recoverable_drop_yi_t": str(im_drop_25),
        "fy25_im_drop_share_of_group_pct": str(q(im_drop_25 / grp_rec_drop_25 * D("100"), 2)),
        "fy25_reserve_life_recoverable_yr": str(q(life_rec_25, 2)),
        "fy25_reserve_life_proved_yr": str(q(life_prv_25, 2)),
        "se_xinjiang_proved_yi_t": str(q(se_xj_prv_yi, 4)),
        "exploration_impair_ratio_25ye_pct": str(q(expl_impair / expl_25_orig * D("100"), 2)),
        "parent_sub_impairment_yi": str(q(parent_impair_tot_k / D("100000"), 2)),
    }

    # =========================================================================
    # 模块 4：多基地权益穿透、蒙大分红异动与上海能源拆壳
    # =========================================================================
    # 明确披露单矿核定产能矿井的权益穿透（万吨/年）
    dahaize_reg, dahaize_res = D("2000"), D("400")
    dahaize_eq_pct = D("0.80")  # 陕西公司100% -> 陕西榆林80%（23AR p.212 & 24AR p.203）
    wangjialing_cap = D("750")
    huajin_pct = D("0.51")

    se_xz_cap = D("729")
    se_xj106_cap = D("180")
    se_pct = D("0.6278")
    se_tianshan_pct = D("0.51")

    libi_cap = D("400")
    wzg_reg, wzg_res = D("240"), D("60")
    wzg_eq_pct = se_pct * D("0.80")

    dahaize_eq_reg = dahaize_reg * dahaize_eq_pct
    dahaize_eq_res = dahaize_res * dahaize_eq_pct
    wangjialing_eq = wangjialing_cap * huajin_pct
    se_xz_eq = se_xz_cap * se_pct
    se_xj106_eq = se_xj106_cap * (se_pct * se_tianshan_pct)
    se_op_eq = se_xz_eq + se_xj106_eq
    libi_eq = libi_cap * huajin_pct
    wzg_eq_reg = wzg_reg * wzg_eq_pct
    wzg_eq_res = wzg_res * wzg_eq_pct

    check("M4_大海则归母权益产能_常规(万吨)", dahaize_eq_reg, D("1600"), D("0"))
    check("M4_大海则少数股东漏出_常规(万吨)", dahaize_reg - dahaize_eq_reg, D("400"), D("0"))
    check("M4_王家岭归母权益产能(万吨)", wangjialing_eq, D("382.50"), D("0.01"))
    check("M4_新疆106矿穿透持股比例(%)", q(se_pct * se_tianshan_pct * D("100"), 2), D("32.02"))
    check("M4_上海能源在产4矿归母权益产能(万吨)", q(se_op_eq, 2), D("515.30"))
    check("M4_苇子沟穿透持股比例(%)", q(wzg_eq_pct * D("100"), 3), D("50.224"), D("0.001"))
    check("M4_里必归母权益产能(万吨)", libi_eq, D("204.00"), D("0.01"))
    check("M4_苇子沟归母权益常规产能(万吨)", q(wzg_eq_reg, 2), D("120.54"))
    check("M4_苇子沟归母权益储备产能(万吨)", q(wzg_eq_res, 2), D("30.13"))

    # 重要非全资子公司与蒙大矿业 26H1 分红异动（25AR p.218-219, 26H1 p.176-177, 千元）
    hj_np_24, hj_np_25 = D("5932652"), D("3425627")
    hj_np_25h1, hj_np_26h1 = D("1481584"), D("878842")
    hj_mi_div_25 = D("1080441")
    hj_tot_div_25 = hj_mi_div_25 / D("0.49")

    md_np_25, md_np_25h1, md_np_26h1 = D("1339445"), D("463935"), D("690312")
    md_mi_div_26h1 = D("2152730")  # 34% 少数股东分红
    md_tot_div_26h1 = md_mi_div_26h1 / D("0.34")
    md_cc_div_26h1 = md_tot_div_26h1 * D("0.66")
    md_ncl_25ye, md_ncl_26h1 = D("4813288"), D("8419807")
    md_eq_25ye, md_eq_26h1 = D("21410119") - D("6667750"), D("19442456") - D("10360857")

    yh_np_25, yh_np_25h1, yh_np_26h1 = D("853997"), D("338884"), D("607343")

    check("M4_中煤华晋FY25净利同比降幅(%)", q(pct_chg(hj_np_25, hj_np_24), 2), D("-42.26"))
    check("M4_中煤华晋26H1净利同比降幅(%)", q(pct_chg(hj_np_26h1, hj_np_25h1), 2), D("-40.68"))
    check("M4_中煤华晋FY25全额推算分红率(%)", q(hj_tot_div_25 / hj_np_25 * D("100"), 2), D("64.37"))
    check("M4_蒙大矿业26H1净利同比增幅(%)", q(pct_chg(md_np_26h1, md_np_25h1), 2), D("48.80"))
    check("M4_蒙大矿业26H1推算总分红(亿元)", q(md_tot_div_26h1 / D("100000"), 4), D("63.3156"), D("0.0001"))
    check("M4_蒙大矿业26H1中煤66%分红回流(亿元)", q(md_cc_div_26h1 / D("100000"), 4), D("41.7883"), D("0.0001"))
    check("M4_蒙大矿业非流动负债半年跳增(亿元)", q((md_ncl_26h1 - md_ncl_25ye) / D("100000"), 2), D("36.07"))
    check("M4_蒙大矿业净资产半年缩水(亿元)", q((md_eq_26h1 - md_eq_25ye) / D("100000"), 2), D("-56.61"))
    check("M4_伊化矿业26H1净利同比增幅(%)", q(pct_chg(yh_np_26h1, yh_np_25h1), 2), D("79.22"))
    check("M4_蒙大矿业26H1资产负债率跃升至(%)", q(D("10360857") / D("19442456") * D("100"), 2), D("53.29"))
    check("M4_蒙大矿业25YE资产负债率(%)", q(D("6667750") / D("21410119") * D("100"), 2), D("31.14"))
    check("M4_中煤华晋26H1净利率(%)", q(hj_np_26h1 / D("3613253") * D("100"), 2), D("24.32"))
    check("M4_蒙大矿业26H1净利率(%)", q(md_np_26h1 / D("2435269") * D("100"), 2), D("28.35"))
    check("M4_伊化矿业26H1净利率(%)", q(yh_np_26h1 / D("1863592") * D("100"), 2), D("32.59"))
    check("M4_四大基地26H1净利合计_总口径(亿元)", D("31.04") + D("8.79") + D("12.95") + D("18.38"), D("71.16"), D("0"))
    check("M4_三家重要联营26H1期末账面(亿元_中天+华晋+禾草沟估)", q((D("12036052") + D("5773455")) / D("100000"), 2), D("178.10"))

    # 上海能源内部拆壳与亏损拖累（元 -> 亿元）
    se_ts_np_25 = D("-127160300") / D("100000000")
    se_ts_np_26h1 = D("-59207556.83") / D("100000000")
    se_ts_eq_26h1 = D("-514268985.20") / D("100000000")  # 1,498,815,128.62 - 2,013,084,113.82
    se_ts_loan_26h1 = D("1251307647.31") / D("100000000")
    se_hx_loan_26h1 = (D("1222166412.28") + D("982000000.00")) / D("100000000")

    se_26h1_seg_np = (
        D("224511242.17") + D("60731731.13") + D("9251872.00") + D("8308221.26") + D("-49092989.47")
    ) / D("100000000")
    se_26h1_parent_np = D("283492856.45") / D("100000000")
    se_9m26_rev = D("7064114594.79") / D("100000000")
    se_9m26_parent_np = D("336570263.92") / D("100000000")
    se_26q3_parent_np = D("53077407.47") / D("100000000")

    check("M4_天山煤电26H1净资产资不抵债(亿元)", q(se_ts_eq_26h1, 4), D("-5.1427"), D("0.0001"))
    check("M4_天山煤电占用母公司其他应收款(亿元)", q(se_ts_loan_26h1, 4), D("12.5131"), D("0.0001"))
    check("M4_鸿新煤业占用母公司往来与长期借款(亿元)", q(se_hx_loan_26h1, 4), D("22.0417"), D("0.0001"))
    check("M4_上海能源26H1分部净利润加总(亿元)", q(se_26h1_seg_np, 4), D("2.5371"), D("0.0001"))
    check("M4_上海能源9M26减去26H1等于26Q3归母净利(亿元)", q(se_9m26_parent_np - se_26h1_parent_np, 4), q(se_26q3_parent_np, 4), D("0.0001"))
    check("M4_上海能源光伏装机半年跃升倍数(473.9->1006.9MW)", q(D("1006.9") / D("473.9"), 2), D("2.12"))

    results["module4_multi_base_and_se"] = {
        "dahaize_lookthrough_reg_wt": str(dahaize_eq_reg),
        "wangjialing_lookthrough_wt": str(q(wangjialing_eq, 2)),
        "se_operating_lookthrough_wt": str(q(se_op_eq, 2)),
        "mengda_26h1_total_div_yi": str(q(md_tot_div_26h1 / D("100000"), 4)),
        "mengda_26h1_cc_div_yi": str(q(md_cc_div_26h1 / D("100000"), 4)),
        "se_tianshan_26h1_net_assets_yi": str(q(se_ts_eq_26h1, 4)),
        "se_tianshan_parent_loan_yi": str(q(se_ts_loan_26h1, 4)),
        "se_hongxin_parent_loan_yi": str(q(se_hx_loan_26h1, 4)),
        "se_9m26_rev_yi": str(q(se_9m26_rev, 4)),
        "se_9m26_parent_np_yi": str(q(se_9m26_parent_np, 4)),
    }

    # =========================================================================
    # 模块 5：2026年1–11月连续11个月减产破案与 75% 长协非对称挤压
    # =========================================================================
    # 来自 2026年1–11月主要生产经营数据公告（单位：万吨）
    monthly_2026 = [
        # (month, prod_26, prod_25, sales_tot_26, self_sales_26, self_sales_25)
        (1,  D("1029"), D("1148"), D("2005"), D("1057"), D("1039")),
        (2,  D("891"),  D("1024"), D("1651"), D("865"),  D("962")),
        (3,  D("1097"), D("1163"), D("1946"), D("1048"), D("1239")),
        (4,  D("1002"), D("1105"), D("2042"), D("1029"), D("1114")),
        (5,  D("1081"), D("1190"), D("2187"), D("1051"), D("1176")),
        (6,  D("1095"), D("1104"), D("2147"), D("1092"), D("1153")),
        (7,  D("1081"), D("1105"), D("2063"), D("1114"), D("1178")),
        (8,  D("1008"), D("1160"), D("2139"), D("1043"), D("1151")),
        (9,  D("1054"), D("1159"), D("2100"), D("1060"), D("1105")),
        (10, D("1089"), D("1144"), D("2191"), D("1078"), D("1230")),
        (11, D("852"),  D("1117"), D("2031"), D("823"),  D("1167")),
    ]
    sum_prod_26 = sum(x[1] for x in monthly_2026)
    sum_prod_25 = sum(x[2] for x in monthly_2026)
    sum_self_sales_26 = sum(x[4] for x in monthly_2026)
    sum_self_sales_25_raw = sum(x[5] for x in monthly_2026)
    sum_self_sales_25_cum_rpt = D("12542")  # 2026年2月累计起上年同期累计基数调增+28万吨（1,039+962=2,001 vs 披露累计2,029）

    check("M5_11M26自产煤累计产量(万吨)", sum_prod_26, D("11279"), D("0"))
    check("M5_11M25自产煤累计产量(万吨)", sum_prod_25, D("12419"), D("0"))
    check("M5_11M26自产煤产量同比减少(万吨)", sum_prod_26 - sum_prod_25, D("-1140"), D("0"))
    check("M5_11M26自产煤产量同比降幅(%)", q(pct_chg(sum_prod_26, sum_prod_25), 2), D("-9.18"))
    check("M5_11M26自产煤累计销量(万吨)", sum_self_sales_26, D("11260"), D("0"))
    check("M5_11M25单月自产煤销量加总(万吨_未含2月+28调整)", sum_self_sales_25_raw, D("12514"), D("0"))
    check("M5_11M25公告累计基数重述差额(万吨)", sum_self_sales_25_cum_rpt - sum_self_sales_25_raw, D("28"), D("0"))
    check("M5_11M26自产煤销量同比降幅(%_按11M25披露累计12542)", q(pct_chg(sum_self_sales_26, sum_self_sales_25_cum_rpt), 2), D("-10.22"))
    check("M5_11M26自产煤销量同比降幅(%_按单月加总12514)", q(pct_chg(sum_self_sales_26, sum_self_sales_25_raw), 2), D("-10.02"))
    check("M5_2026年11月产量同比降幅(%)", q(pct_chg(D("852"), D("1117")), 1), D("-23.7"))
    check("M5_2026年11月产量环比降幅(%)", q(pct_chg(D("852"), D("1089")), 2), D("-21.76"))
    check("M5_2026年11月自产销量同比降幅(%)", q(pct_chg(D("823"), D("1167")), 1), D("-29.5"))
    check("M5_单月同比全负个月数(11个月)", D(sum(1 for x in monthly_2026 if x[1] < x[2])), D("11"), D("0"))
    for mo, p26, p25, stot, ss26, ss25 in monthly_2026:
        check(f"M5_2026年{mo:02d}月自产产量同比负增长", D("1") if p26 < p25 else D("0"), D("1"), D("0"))
    fy26_implied_low = sum_prod_26 + D("850")
    fy26_implied_high = sum_prod_26 + D("1050")
    check("M5_若12月产850-1050万吨则2026全年产量同比低端(%)", q(pct_chg(fy26_implied_low, D("13510")), 2), D("-10.22"))
    check("M5_若12月产850-1050万吨则2026全年产量同比高端(%)", q(pct_chg(fy26_implied_high, D("13510")), 2), D("-8.74"))

    # 2026年13,100万吨年度预算目标数学不可达检验（26H1/08/09投关实证）
    target_26 = D("13100")
    dec_req_for_target = target_26 - sum_prod_26
    check("M5_2026前11月完成1.31亿目标比例(%)", q(sum_prod_26 / target_26 * D("100"), 2), D("86.10"))
    check("M5_12月需完成才能达标产量(万吨)", dec_req_for_target, D("1821"), D("0"))
    check("M5_12月所需产量相对年内月峰值1097万吨倍数", q(dec_req_for_target / D("1097"), 2), D("1.66"))

    # 75% 长协刚性签约 × 90% 最低履约下的现货份额非对称挤压（条件模型）
    # 以FY25自产动力煤12,486万吨作期初预期锚，2026动力煤预计~11,300万吨（-1,186万吨）
    th_plan_26 = D("12486")
    term_contract_signed = th_plan_26 * D("0.75")  # 9,364.5
    term_floor_90 = term_contract_signed * D("0.90")  # 8,428.05
    th_actual_est_26 = D("11300")
    spot_share_at_plan = (th_plan_26 - term_floor_90) / th_plan_26 * D("100")
    spot_share_at_drop = (th_actual_est_26 - term_floor_90) / th_actual_est_26 * D("100")
    spot_contract_spread = D("300")  # 2026-11 IR Q13 官方答复价差 ~300元/吨
    lost_spot_gp_est_yi = (th_plan_26 - th_actual_est_26) * spot_contract_spread / D("10000")

    check("M5_长协90%最低刚性履约量(万吨)", q(term_floor_90, 2), D("8428.05"))
    check("M5_满产下动力煤现货占比(%)", q(spot_share_at_plan, 2), D("32.50"))
    check("M5_减产至1.13亿t后动力煤现货占比骤降至(%)", q(spot_share_at_drop, 2), D("25.42"))
    check("M5_若少产全部挤出现货按300元价差少赚毛利(亿元)", q(lost_spot_gp_est_yi, 2), D("35.58"))

    results["module5_2026_output_drop"] = {
        "m11_26_prod_wt": str(sum_prod_26),
        "m11_25_prod_wt": str(sum_prod_25),
        "m11_prod_yoy_pct": str(q(pct_chg(sum_prod_26, sum_prod_25), 2)),
        "m11_26_self_sales_wt": str(sum_self_sales_26),
        "m11_25_self_sales_cum_rpt_wt": str(sum_self_sales_25_cum_rpt),
        "m11_self_sales_yoy_pct": str(q(pct_chg(sum_self_sales_26, sum_self_sales_25_cum_rpt), 2)),
        "nov_26_prod_wt": "852",
        "nov_26_prod_yoy_pct": str(q(pct_chg(D("852"), D("1117")), 1)),
        "target_131mt_completion_pct": str(q(sum_prod_26 / target_26 * D("100"), 2)),
        "dec_required_wt_for_target": str(dec_req_for_target),
        "spot_share_compression_pp": str(q(spot_share_at_drop - spot_share_at_plan, 2)),
    }

    # =========================================================================
    # 模块 6：CAS/IFRS 吨煤成本双轨、专项储备幻觉与 26Q3 单季异动拆解
    # =========================================================================
    cas_costs = {
        # (material, labor, da, repair, transport, other_incl_outsourcing, total, sales_wt)
        "FY22": (D("65.27"), D("55.49"), D("51.95"), D("12.89"), D("66.22"), D("33.33") + D("37.69"), D("322.84"), None),
        "FY23": (D("55.23"), D("55.07"), D("52.32"), D("13.10"), D("61.77"), D("38.96") + D("30.56"), D("307.01"), D("13391")),
        "FY24": (D("58.09"), D("57.32"), D("45.34"), D("10.87"), D("57.44"), D("36.87") + D("15.80"), D("281.73"), D("13763")),
        "FY25": (D("52.64"), D("56.50"), D("47.10"), D("9.61"),  D("55.62"), D("30.04"),              D("251.51"), D("13636")),
        "25Q1": (D("48.52"), D("47.37"), D("46.96"), D("8.17"),  D("61.47"), D("57.33"),              D("269.82"), D("3268")),
        "25H1": (D("48.39"), D("47.86"), D("48.20"), D("7.45"),  D("58.01"), D("53.06"),              D("262.97"), D("6711")),
        "9M25": (D("51.56"), D("51.79"), D("47.88"), D("9.44"),  D("57.15"), D("29.69") + D("10.16"), D("257.67"), D("10145")),
        "26Q1": (D("51.80"), D("60.60"), D("51.23"), D("8.28"),  D("60.84"), D("46.01"),              D("278.76"), D("2970")),
        "26H1": (D("54.43"), D("56.09"), D("54.08"), D("8.86"),  D("62.79"), D("49.44"),              D("285.69"), D("6142")),
        "9M26": (D("55.33"), D("65.47"), D("51.15"), D("10.81"), D("63.58"), D("52.32"),              D("298.66"), D("9359")),
    }
    for pd_name, vals in cas_costs.items():
        check(f"M6_CAS吨煤成本六项加总_{pd_name}", sum(vals[:6]), vals[6], D("0.01"))

    # 专项储备余额与冲减对 CAS 成本的影响（25AR p.199, 26H1 p.156, 千元）
    sr_24_beg, sr_24_add, sr_24_sub, sr_24_end = D("6823147"), D("2814624"), D("4011769"), D("5626002")
    sr_25_beg, sr_25_add, sr_25_sub, sr_25_end = D("5626002"), D("3587002"), D("7233594"), D("1979410")
    sr_26h1_beg, sr_26h1_add, sr_26h1_sub, sr_26h1_end = D("1979410"), D("1779845"), D("1912675"), D("1846580")

    check("M6_专项储备24年余额勾稽(千元)", sr_24_beg + sr_24_add - sr_24_sub, sr_24_end, D("0"))
    check("M6_专项储备25年余额勾稽(千元)", sr_25_beg + sr_25_add - sr_25_sub, sr_25_end, D("0"))
    check("M6_专项储备26H1余额勾稽(千元)", sr_26h1_beg + sr_26h1_add - sr_26h1_sub, sr_26h1_end, D("0"))

    sr_net_draw_25_yi = (sr_25_beg - sr_25_end) / D("100000")
    sr_net_draw_26h1_yi = (sr_26h1_beg - sr_26h1_end) / D("100000")
    sr_per_t_25 = (sr_25_beg - sr_25_end) * D("1000") / (D("13636") * D("10000"))
    sr_per_t_26h1 = (sr_26h1_beg - sr_26h1_end) * D("1000") / (D("6142") * D("10000"))

    check("M6_FY25专项储备净消耗(亿元)", q(sr_net_draw_25_yi, 2), D("36.47"))
    check("M6_26H1专项储备净消耗(亿元)", q(sr_net_draw_26h1_yi, 2), D("1.33"))
    check("M6_FY25吨煤净消耗专项储备(元/t)", q(sr_per_t_25, 2), D("26.74"))
    check("M6_26H1吨煤净消耗专项储备(元/t)", q(sr_per_t_26h1, 2), D("2.16"))

    # IFRS vs CAS 剔税吨煤成本桥（HKEX 25AR p.43, HKEX 26H1 p.30）
    ifrs_24_tot, ifrs_24_tax = D("344.84"), D("51.41")
    ifrs_25_tot, ifrs_25_tax = D("328.80"), D("45.58")
    ifrs_25h1_tot, ifrs_25h1_tax = D("316.88"), D("44.18")
    ifrs_26h1_tot, ifrs_26h1_tax = D("343.22"), D("53.44")

    ifrs_24_extax = ifrs_24_tot - ifrs_24_tax
    ifrs_25_extax = ifrs_25_tot - ifrs_25_tax
    ifrs_25h1_extax = ifrs_25h1_tot - ifrs_25h1_tax
    ifrs_26h1_extax = ifrs_26h1_tot - ifrs_26h1_tax

    gap_24 = ifrs_24_extax - D("281.73")
    gap_25 = ifrs_25_extax - D("251.51")
    gap_26h1 = ifrs_26h1_extax - D("285.69")

    cas_drop_25 = D("281.73") - D("251.51")
    ifrs_extax_drop_25 = ifrs_24_extax - ifrs_25_extax
    reserve_gap_chg_25 = cas_drop_25 - ifrs_extax_drop_25
    reserve_share_of_cas_cut = reserve_gap_chg_25 / cas_drop_25 * D("100")

    check("M6_FY24_IFRS剔税吨成本(元/t)", ifrs_24_extax, D("293.43"))
    check("M6_FY25_IFRS剔税吨成本(元/t)", ifrs_25_extax, D("283.22"))
    check("M6_FY25_IFRS剔税与CAS差额(元/t)", gap_25, D("31.71"))
    check("M6_FY25_CAS降本30.22元中会计口径贡献(元/t)", reserve_gap_chg_25, D("20.01"))
    check("M6_FY25_CAS表观降本虚胖占比(%)", q(reserve_share_of_cas_cut, 2), D("66.21"))
    check("M6_26H1_IFRS剔税吨成本(元/t)", ifrs_26h1_extax, D("289.78"))
    check("M6_26H1_IFRS剔税与CAS差额收窄至(元/t)", gap_26h1, D("4.09"))

    # 26Q3 与 25Q3 单季自产煤分项反推（9M - H1）
    s_26h1, s_9m26 = D("6142"), D("9359")
    s_26q3 = s_9m26 - s_26h1  # 3,217 万t
    s_25h1, s_9m25 = D("6711"), D("10145")
    s_25q3 = s_9m25 - s_25h1  # 3,434 万t

    def standalone_q3_cost(idx):
        c9_26 = cas_costs["9M26"][idx] * s_9m26
        ch_26 = cas_costs["26H1"][idx] * s_26h1
        q3_26 = (c9_26 - ch_26) / s_26q3
        c9_25 = cas_costs["9M25"][idx] * s_9m25
        ch_25 = cas_costs["25H1"][idx] * s_25h1
        q3_25 = (c9_25 - ch_25) / s_25q3
        return q3_26, q3_25

    q3_26_tot_c, q3_25_tot_c = standalone_q3_cost(6)
    q3_26_lab_c, q3_25_lab_c = standalone_q3_cost(1)
    q3_26_oth_c, q3_25_oth_c = standalone_q3_cost(5)
    q3_26_rev = m9_26_self_rev - h1_26_self_rev
    q3_25_rev = m9_25_self_rev - h1_25_self_rev
    q3_26_asp = q3_26_rev * D("10000") / s_26q3
    q3_25_asp = q3_25_rev * D("10000") / s_25q3

    check("M6_26Q3单季自产煤销量(万吨)", s_26q3, D("3217"), D("0"))
    check("M6_26Q3单季自产煤综合均价(元/t)", q(q3_26_asp, 2), D("619.12"), D("0.05"))
    check("M6_25Q3单季自产煤综合均价(元/t)", q(q3_25_asp, 2), D("482.99"), D("0.05"))
    check("M6_26Q3单季CAS单位成本(元/t)", q(q3_26_tot_c, 2), D("323.42"), D("0.05"))
    check("M6_25Q3单季CAS单位成本(元/t)", q(q3_25_tot_c, 2), D("247.31"), D("0.05"))
    check("M6_26Q3单季吨煤人工成本(元/t)", q(q3_26_lab_c, 2), D("83.38"), D("0.05"))
    check("M6_26Q3单季吨煤其他成本(元/t)", q(q3_26_oth_c, 2), D("57.82"), D("0.05"))

    # 验证26H1分项推26Q2单季成本
    s_26q1 = D("2970")
    s_26q2 = s_26h1 - s_26q1
    q2_26_tot_c = (cas_costs["26H1"][6] * s_26h1 - cas_costs["26Q1"][6] * s_26q1) / s_26q2
    check("M6_26Q2单季CAS单位成本(元/t)", q(q2_26_tot_c, 2), D("292.18"), D("0.05"))
    check("M6_9M26吨煤成本同比上涨(%)", q(pct_chg(D("298.66"), D("257.67")), 2), D("15.91"))
    check("M6_9M26吨煤人工同比涨额(元/t)", D("65.47") - D("51.79"), D("13.68"), D("0"))
    check("M6_9M26吨煤其他成本同比涨额(元/t)", D("52.32") - D("39.85"), D("12.47"), D("0"))
    check("M6_9M26人工+其他贡献总涨幅比例(%)", q((D("13.68") + D("12.47")) / D("40.99") * D("100"), 2), D("63.80"))
    check("M6_26Q3单季吨煤成本相对25Q3同比涨额(元/t)", q(q3_26_tot_c - q3_25_tot_c, 2), D("76.11"), D("0.05"))
    check("M6_26Q3单季自产煤毛利(亿元)", q(q3_26_rev - (cas_costs["9M26"][6] * s_9m26 - cas_costs["26H1"][6] * s_26h1) / D("10000"), 2), D("95.12"), D("0.05"))
    check("M6_25Q3单季自产煤毛利(亿元)", q(q3_25_rev - (cas_costs["9M25"][6] * s_9m25 - cas_costs["25H1"][6] * s_25h1) / D("10000"), 2), D("80.93"), D("0.05"))

    results["module6_unit_costs_and_reserves"] = {
        "fy25_sr_drawdown_yi": str(q(sr_net_draw_25_yi, 2)),
        "h1_26_sr_drawdown_yi": str(q(sr_net_draw_26h1_yi, 2)),
        "fy25_ifrs_extax_vs_cas_gap": str(gap_25),
        "fy25_cas_illusion_share_pct": str(q(reserve_share_of_cas_cut, 2)),
        "h1_26_ifrs_extax_vs_cas_gap": str(gap_26h1),
        "q2_26_standalone_unit_cost": str(q(q2_26_tot_c, 2)),
        "q3_26_standalone_unit_cost": str(q(q3_26_tot_c, 2)),
        "q3_25_standalone_unit_cost": str(q(q3_25_tot_c, 2)),
        "q3_26_standalone_labor_cost": str(q(q3_26_lab_c, 2)),
        "q3_26_standalone_other_cost": str(q(q3_26_oth_c, 2)),
        "q3_26_standalone_asp": str(q(q3_26_asp, 2)),
        "q3_25_standalone_asp": str(q(q3_25_asp, 2)),
    }

    # =========================================================================
    # 模块 7：里必/苇子沟双双延期与边际产能杯水车薪
    # =========================================================================
    libi_budget_yi = D("94.947")
    libi_cip_net_26h1_yi = D("57.49004")
    libi_cip_pct_26h1 = libi_cip_net_26h1_yi / libi_budget_yi * D("100")
    libi_unit_capex = libi_budget_yi * D("10000") / libi_cap

    wzg_b1, wzg_b2, wzg_b3 = D("15.17"), D("19.773846"), D("39.846874")
    wzg_overrun_pct = pct_chg(wzg_b3, wzg_b1)
    wzg_unit_capex_reg = wzg_b3 * D("10000") / wzg_reg
    wzg_cum_se_26h1_yi = D("31.60")
    wzg_rem_capex_yi = (libi_budget_yi - D("65.40") - D("1.61816")) + (wzg_b3 - wzg_cum_se_26h1_yi)
    # 注：按累计投入口径：里必25年末65.40+26H1增1.62=67.02亿，剩27.93亿；苇子沟39.85-31.60=8.25亿；
    # 若按CIP账面余额剩(94.95-57.49)=37.46亿 + 苇子沟8.25亿 = 45.71亿（在文中清晰标注两者差异）
    inc_eq_reg = libi_eq + wzg_eq_reg
    fy25_prod_tot = D("13510")
    inc_eq_pct_of_fy25 = inc_eq_reg / fy25_prod_tot * D("100")
    reserve_gross = dahaize_res + wzg_res
    reserve_eq = dahaize_eq_res + wzg_eq_res

    check("M7_里必26H1工程进度比例(%)", q(libi_cip_pct_26h1, 2), D("60.55"))
    check("M7_里必吨煤初始投资(元/t)", q(libi_unit_capex, 0), D("2374"))
    check("M7_苇子沟概算相对初版涨幅(%)", q(wzg_overrun_pct, 2), D("162.67"))
    check("M7_苇子沟吨煤投资(按240万吨算_元/t)", q(wzg_unit_capex_reg, 0), D("1660"))
    check("M7_两矿合计归母权益常规增量(万吨)", q(inc_eq_reg, 2), D("324.54"))
    check("M7_两矿权益增量仅占FY25总产量(%)", q(inc_eq_pct_of_fy25, 2), D("2.40"))
    check("M7_已获批储备产能权益合计(万吨)", q(reserve_eq, 2), D("350.13"))

    results["module7_delayed_mines"] = {
        "libi_unit_capex_cny_t": str(q(libi_unit_capex, 0)),
        "libi_progress_26h1_pct": str(q(libi_cip_pct_26h1, 2)),
        "wzg_overrun_pct": str(q(wzg_overrun_pct, 2)),
        "wzg_unit_capex_cny_t": str(q(wzg_unit_capex_reg, 0)),
        "combined_eq_regular_increment_wt": str(q(inc_eq_reg, 2)),
        "combined_eq_pct_of_fy25_prod": str(q(inc_eq_pct_of_fy25, 2)),
        "approved_reserve_gross_wt": str(reserve_gross),
        "approved_reserve_eq_wt": str(q(reserve_eq, 2)),
    }

    # =========================================================================
    # 模块 8：2027E 煤炭底盘条件敏感性矩阵（不配主观概率）
    # =========================================================================
    vols_wt = [D("11500"), D("12200"), D("13000"), D("13500")]
    asps_cny = [D("475"), D("525"), D("565"), D("605")]
    base_cost_27 = D("295")
    costs_cny = [D("275"), D("295"), D("315")]

    matrix_vol_asp = {}
    for v in vols_wt:
        row = {}
        for p in asps_cny:
            gp_yi = v * (p - base_cost_27) / D("10000")
            delta_vs_fy25 = gp_yi - fy25_self_gp
            row[f"asp_{p}"] = {
                "self_coal_gp_yi": str(q(gp_yi, 2)),
                "delta_vs_fy25_yi": str(q(delta_vs_fy25, 2)),
            }
        matrix_vol_asp[f"vol_{v}"] = row

    base_vol_27 = D("12200")
    matrix_cost_asp = {}
    for c in costs_cny:
        row = {}
        for p in asps_cny:
            gp_yi = base_vol_27 * (p - c) / D("10000")
            row[f"asp_{p}"] = str(q(gp_yi, 2))
        matrix_cost_asp[f"cost_{c}"] = row

    check("M8_矩阵A基准情景_12200x525毛利(亿元)", D(matrix_vol_asp["vol_12200"]["asp_525"]["self_coal_gp_yi"]), D("280.60"), D("0.01"))
    check("M8_矩阵A悲观情景_11500x475毛利(亿元)", D(matrix_vol_asp["vol_11500"]["asp_475"]["self_coal_gp_yi"]), D("207.00"), D("0.01"))
    check("M8_矩阵A高景气情景_13000x565毛利(亿元)", D(matrix_vol_asp["vol_13000"]["asp_565"]["self_coal_gp_yi"]), D("351.00"), D("0.01"))
    check("M8_矩阵B成本上冲情景_315x525毛利(亿元)", D(matrix_cost_asp["cost_315"]["asp_525"]), D("256.20"), D("0.01"))
    # 条件测算：按归母穿透约80%系数估算煤炭毛利变动对税前归母增量（边际税率19%）
    base_27_gp = D(matrix_vol_asp["vol_12200"]["asp_525"]["self_coal_gp_yi"])
    delta_gp_base_vs_25 = base_27_gp - fy25_self_gp
    attr_delta_np_base_yi = delta_gp_base_vs_25 * D("0.80") * (D("1") - D("0.19"))
    check("M8_基准情景12200x525较FY25煤炭毛利差(亿元)", q(delta_gp_base_vs_25, 2), D("-37.25"), D("0.01"))
    check("M8_基准情景按80%权益与19%税率折算归母净利弹性(亿元)", q(attr_delta_np_base_yi, 2), D("-24.14"), D("0.01"))
    high_27_gp = D(matrix_vol_asp["vol_13000"]["asp_565"]["self_coal_gp_yi"])
    check("M8_高景气13000x565较FY25归母净利正向弹性(亿元)", q((high_27_gp - fy25_self_gp) * D("0.80") * (D("1") - D("0.19")), 2), D("21.48"), D("0.01"))

    results["module8_2027_sensitivity"] = {
        "matrix_a_vol_x_asp_at_cost295": matrix_vol_asp,
        "matrix_b_cost_x_asp_at_vol12200": matrix_cost_asp,
    }

    # 汇总检查
    total_checks = len(CHECKS)
    failed = [c for c in CHECKS if not c["pass"]]
    results["checks"] = {
        "total": total_checks,
        "passed": total_checks - len(failed),
        "failed": len(failed),
        "failures": failed,
    }

    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Total checks: {total_checks} | Passed: {total_checks - len(failed)} | Failed: {len(failed)}")
    if failed:
        for f in failed:
            print("FAIL:", f)
        raise SystemExit(1)
    print(f"JSON written to: {OUT_PATH}")


if __name__ == "__main__":
    main()
