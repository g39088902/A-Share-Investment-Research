#!/usr/bin/env python3
"""
国泰航空（00293.HK）第五章复算脚本
太古治理架构、“回购卡航 → 三连抛套现百亿”筹码重塑与 2.5% 管理费 / HAECO / 国航系关联生态审计。
全部计算采用 Decimal(prec=28)，输出 JSON 底稿。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
from datetime import date
import json
from pathlib import Path

getcontext().prec = 28
D = Decimal

OUT_PATH = Path(__file__).with_name("国泰航空_第五章治理筹码与关联生态复算_20261222.json")
checks = []


def q2(x: Decimal) -> str:
    return str(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def q4(x: Decimal) -> str:
    return str(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def assert_close(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.05")):
    diff = abs(actual - expected)
    ok = diff <= tol
    checks.append({
        "name": name,
        "actual": q4(actual),
        "expected": q4(expected),
        "diff": q4(diff),
        "tol": str(tol),
        "pass": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}")


def assert_true(name: str, cond: bool, detail: str = ""):
    checks.append({"name": name, "pass": bool(cond), "detail": detail})
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")


def main():
    # =========================================================================
    # 0. 冻结截面锚（严格沿用立项及第 1-4 章：2026-12-21 收盘 + SAFE 中间价）
    # =========================================================================
    fx_hkd_cny = D("0.85630")
    cx_sh = D("6081128038")
    cx_px = D("14.590")
    cx_mcap_hkdm = (cx_sh * cx_px) / D("1e6")
    cx_mcap_hkdyi = cx_mcap_hkdm / D("100")
    cx_bvps_25ye = D("8.94")        # 2025 AR p.150 (60,110 / 6,722.86 = 8.9411)
    cx_bvps_26h1 = D("9.5407")      # 2026 IR (58,018 / 6,081.13)
    cx_eq_26h1 = D("58018")         # HK$M
    cx_opex_fy25 = D("102693")      # HK$M
    cx_pbt_fy25 = D("12310")        # HK$M
    cx_pat_fy25 = D("10828")        # HK$M
    cx_underlying_fy25 = D("9565")  # HK$M
    cx_ord_div_paid_fy25 = D("4491")  # HK$M
    cx_assoc_pbt_fy25 = D("529")    # HK$M
    cx_assoc_div_fy25 = D("233")    # HK$M (Note 26)
    cx_pbt_ttm = D("14998")         # FY25(12310) - 25H1(4212) + 26H1(6900) — check below

    assert_close("总市值(亿港元)", cx_mcap_hkdyi, D("887.24"), D("0.01"))
    assert_close("总市值(亿RMB)", cx_mcap_hkdyi * fx_hkd_cny, D("759.74"), D("0.02"))

    # =========================================================================
    # 1. 2026 年股权与筹码演进全闭合（股）
    # =========================================================================
    sh_25ye = D("6722856511")           # 25AR p.46
    swire_25ye = D("2896753089")
    ca_25ye = D("1930516334")
    qatar_sh = D("643076181")
    pub_25ye = sh_25ye - swire_25ye - ca_25ye  # 含 Qatar
    assert_close("25YE 太古占比(%)", swire_25ye / sh_25ye * 100, D("43.09"), D("0.01"))
    assert_close("25YE 国航占比(%)", ca_25ye / sh_25ye * 100, D("28.72"), D("0.01"))
    assert_close("25YE 公众含卡航占比(%)", pub_25ye / sh_25ye * 100, D("28.19"), D("0.01"))

    # 2026-01-05/08 国航减持（Easerich @ HK$12.22）
    ca_sold = D("108080000")
    ca_sold_px = D("12.22")
    ca_gross_hkdm = ca_sold * ca_sold_px / D("1e6")
    ca_after = ca_25ye - ca_sold
    assert_close("国航减持股数占比(25YE %)", ca_sold / sh_25ye * 100, D("1.61"), D("0.01"))
    assert_close("国航减持毛额(HK$M)", ca_gross_hkdm, D("1320.74"), D("0.05"))
    assert_close("国航减持后持股", ca_after, D("1822436334"), D("0"))
    assert_close("国航减持后占比(25YE %)", ca_after / sh_25ye * 100, D("27.11"), D("0.01"))

    # 2026-02-05 可转债结清前总股本（见 2026-02-12 EGM 公告 Note 2: 6,081,108,038 + 643,096,181 = 6,724,204,219）
    sh_egm_eligible = D("6081108038")
    qatar_concert_egm = D("643096181")   # Qatar 643,076,181 + HSBC Life INHK 19,000 + 1,000? Check diff
    sh_pre_buyback = sh_egm_eligible + qatar_concert_egm
    cb_net_added = sh_pre_buyback - sh_25ye
    assert_close("可转债结清至EGM净增股数", cb_net_added, D("1347708"), D("0"))
    assert_close("HSBC Life INHK等额外一致行动人", qatar_concert_egm - qatar_sh, D("20000"), D("0"))

    # 2026-02-24 卡航回购注销（@ HK$10.8374）
    qatar_px = D("10.8374")
    qatar_cost_exact = qatar_sh * qatar_px
    assert_close("卡航回购总对价(HK$)", qatar_cost_exact, D("6969273804"), D("1"))
    sh_post_bb = sh_pre_buyback - qatar_sh
    assert_close("回购后至11月总股本校验", sh_post_bb, cx_sh, D("1000"))

    # 使用统一 6,081,128,038 校验回购后即时占比（注：2月24日总股本比11月差0）
    assert_close("回购后太古占比(%)", swire_25ye / cx_sh * 100, D("47.64"), D("0.01"))
    assert_close("回购后国航占比(%)", ca_after / cx_sh * 100, D("29.97"), D("0.01"))
    pub_post_bb = cx_sh - swire_25ye - ca_after
    assert_close("回购后公众占比(%)", pub_post_bb / cx_sh * 100, D("22.39"), D("0.01"))

    # 太古三连抛
    t1_sh, t1_px, t1_net, t1_gain_ann, t1_gain_swire_ir = D("153059000"), D("11.74"), D("1789"), D("365"), D("318")
    t1_gross = t1_sh * t1_px / D("1e6")
    t1_fee = t1_gross - t1_net
    t1_book_cost_ps = (t1_net - t1_gain_ann) / (t1_sh / D("1e6"))
    t1_book_cost_ps_ir = (t1_net - t1_gain_swire_ir) / (t1_sh / D("1e6"))
    swire_after_t1 = swire_25ye - t1_sh
    assert_close("T1 配售毛额(HK$M)", t1_gross, D("1796.91"), D("0.05"))
    assert_close("T1 配售费用(HK$M)", t1_fee, D("7.91"), D("0.05"))
    assert_close("T1 后太古持股", swire_after_t1, D("2743694089"), D("0"))
    assert_close("T1 后太古占比(%)", swire_after_t1 / cx_sh * 100, D("45.12"), D("0.01"))

    # T2: 2026-06-09 发行 HK$4,700M 零息 EB（净收 HK$4,652M）+ 2026-09-02/09 加速换股配售 362,645,011 股 @ 13.20
    eb_principal = D("4700")
    eb_net_proceeds = D("4652")
    eb_issue_cost = eb_principal - eb_net_proceeds
    eb_repurchased_main = D("4689")
    eb_repurchased_extra = D("6")
    eb_repurchased_total = eb_repurchased_main + eb_repurchased_extra
    eb_remaining = eb_principal - eb_repurchased_total
    eb_buyback_price_pct = D("1.0908")
    eb_buyback_cost_main = eb_repurchased_main * eb_buyback_price_pct
    eb_buyback_cost_extra = eb_repurchased_extra * eb_buyback_price_pct
    eb_buyback_cost_total = eb_repurchased_total * eb_buyback_price_pct
    eb_premium_paid = eb_buyback_cost_total - eb_repurchased_total
    t2_sh, t2_px = D("362645011"), D("13.20")
    t2_gross = t2_sh * t2_px / D("1e6")
    t2_gain_place = D("1118")
    t2_gain_net = D("704")
    t2_eb_fv_loss = t2_gain_place - t2_gain_net
    # 真实净落袋现金（EB 净募 + 售股毛额 - 回购全部 4,695M 本金耗资；另注 9 月售股佣金未单列披露）
    t2_true_net_cash = eb_net_proceeds + t2_gross - eb_buyback_cost_total
    t2_true_net_px = t2_true_net_cash / (t2_sh / D("1e6"))
    swire_after_t2 = swire_after_t1 - t2_sh
    assert_close("EB 发行费用(HK$M)", eb_issue_cost, D("48"), D("0.1"))
    assert_close("EB 主批回购耗资(HK$M)", eb_buyback_cost_main, D("5114.76"), D("0.5"))
    assert_close("EB 全部回购耗资(HK$M)", eb_buyback_cost_total, D("5121.31"), D("0.1"))
    assert_close("EB 剩余本金(HK$M)", eb_remaining, D("5"), D("0"))
    assert_close("EB 剩余比例(%)", eb_remaining / eb_principal * 100, D("0.11"), D("0.01"))
    assert_close("T2 售股毛额(HK$M)", t2_gross, D("4786.91"), D("0.05"))
    assert_close("T2 真实净落袋现金(HK$M, 未扣未披露售股佣金)", t2_true_net_cash, D("4317.61"), D("0.1"))
    assert_close("T2 实际净实现均价(HK$)", t2_true_net_px, D("11.91"), D("0.01"))
    assert_close("T2 后太古持股", swire_after_t2, D("2381049078"), D("0"))
    assert_close("T2 后太古占比(%)", swire_after_t2 / cx_sh * 100, D("39.15"), D("0.01"))

    # T3: 2026-11-23/26 配售 252,655,000 股 @ HK$14.23（净收 HK$3,575M，佣金 HK$14.38M）
    t3_sh, t3_px, t3_net, t3_gain = D("252655000"), D("14.23"), D("3575"), D("880")
    t3_gross = t3_sh * t3_px / D("1e6")
    t3_fee = t3_gross - t3_net
    t3_book_cost_ps = (t3_net - t3_gain) / (t3_sh / D("1e6"))
    t3_comm = D("14.3811226")
    t3_other_fees = t3_fee - t3_comm
    swire_final = swire_after_t2 - t3_sh
    pub_final = cx_sh - swire_final - ca_after
    assert_close("T3 配售毛额(HK$M)", t3_gross, D("3595.28"), D("0.05"))
    assert_close("T3 综合交易费用(HK$M)", t3_fee, D("20.28"), D("0.05"))
    assert_close("T3 隐含账面成本(HK$/股)", t3_book_cost_ps, D("10.67"), D("0.01"))
    assert_close("T3 后太古持股", swire_final, D("2128394078"), D("0"))
    assert_close("终局太古占比(%)", swire_final / cx_sh * 100, D("35.00"), D("0.01"))
    assert_close("终局国航占比(%)", ca_after / cx_sh * 100, D("29.97"), D("0.01"))
    assert_close("终局公众占比(%)", pub_final / cx_sh * 100, D("35.03"), D("0.01"))
    assert_close("终局三方股数闭合", swire_final + ca_after + pub_final, cx_sh, D("0"))

    # 三轮合计对比卡航回购价
    tot_sh = t1_sh + t2_sh + t3_sh
    tot_gross = t1_gross + t2_gross + t3_gross
    tot_true_net = t1_net + t2_true_net_cash + t3_net
    tot_gain_ann = t1_gain_ann + t2_gain_net + t3_gain       # 公告口径（T1 365 + T2 net 704 + T3 880 = 1,949M）
    tot_gain_ir = t1_gain_swire_ir + t2_gain_net + t3_gain  # 按太古中报修订 T1 318 = 1,902M
    wavg_gross_px = tot_gross / (tot_sh / D("1e6"))
    wavg_net_px = tot_true_net / (tot_sh / D("1e6"))
    assert_close("太古三连抛合计股数", tot_sh, D("768359011"), D("0"))
    assert_close("太古三连抛占终局总股本(%)", tot_sh / cx_sh * 100, D("12.64"), D("0.01"))
    assert_close("三轮名义毛额合计(HK$M)", tot_gross, D("10179.11"), D("0.05"))
    assert_close("三轮真实净现合计(HK$M)", tot_true_net, D("9681.61"), D("0.1"))
    assert_close("三轮名义加权均价(HK$)", wavg_gross_px, D("13.2479"), D("0.001"))
    assert_close("三轮真实净均价(HK$)", wavg_net_px, D("12.6004"), D("0.001"))
    assert_close("名义均价较卡航回购价溢价(%)", (wavg_gross_px / qatar_px - 1) * 100, D("22.24"), D("0.01"))
    assert_close("真实净均价较卡航回购价溢价(%)", (wavg_net_px / qatar_px - 1) * 100, D("16.27"), D("0.01"))
    assert_close("太古三轮累计净收益(公告口径 HK$M)", tot_gain_ann, D("1949"), D("0"))
    assert_close("太古三轮累计净收益(中报修正T1 HK$M)", tot_gain_ir, D("1902"), D("0"))
    # 与太古中报 T1 核对差额（365 - 318 = 47M；可能系计入回购卡航产生的 474M 名义商誉/账面成本重算）
    assert_close("太古中报vs公告T1收益差额(HK$M)", t1_gain_ann - t1_gain_swire_ir, D("47"), D("0"))

    # 三轮对应 PB（对照 25YE 8.94 & 26H1 9.5407）
    t1_pb_25ye = t1_px / cx_bvps_25ye
    t1_pb_26h1 = t1_px / cx_bvps_26h1
    t2_pb_26h1 = t2_px / cx_bvps_26h1
    t3_pb_26h1 = t3_px / cx_bvps_26h1
    assert_close("T1 对应25YE PB", t1_pb_25ye, D("1.31"), D("0.01"))
    assert_close("T1 对应26H1 PB", t1_pb_26h1, D("1.23"), D("0.01"))
    assert_close("T2 对应26H1 PB", t2_pb_26h1, D("1.38"), D("0.01"))
    assert_close("T3 对应26H1 PB", t3_pb_26h1, D("1.49"), D("0.01"))

    # 锁定期实际存续天数校验
    d_t1_sign = date(2026, 3, 12)
    d_eb_sign = date(2026, 6, 9)
    d_eb_close = date(2026, 6, 16)
    d_t2_sign = date(2026, 9, 2)
    d_t2_close = date(2026, 9, 9)
    d_t3_sign = date(2026, 11, 23)
    d_t3_close = date(2026, 11, 26)
    days_t1_to_eb = (d_eb_sign - d_t1_sign).days
    days_eb_to_t2 = (d_t2_sign - d_eb_sign).days
    days_t2_to_t3 = (d_t3_sign - d_t2_sign).days
    assert_true("T1->EB 间隔89天 (<180天)", days_t1_to_eb == 89, f"{days_t1_to_eb}")
    assert_true("EB->T2 间隔85天 (<180天)", days_eb_to_t2 == 85, f"{days_eb_to_t2}")
    assert_true("T2->T3 间隔82天 (<90天)", days_t2_to_t3 == 82, f"{days_t2_to_t3}")

    # =========================================================================
    # 2. EGM / AGM 投票与 2026-12-16 最新 17 人董事会量化
    # =========================================================================
    # 2026-02-12 EGM（卡航回购）
    egm_for = D("5606390874")
    egm_against = D("177000")
    egm_total_cast = egm_for + egm_against
    egm_eligible = D("6081108038")
    iu_swire = D("2751915439")     # 2,896,753,089 - 144,837,650 (借股)
    iu_airchina = D("1822436334")
    iu_total = iu_swire + iu_airchina
    other_eligible = egm_eligible - iu_total
    other_cast_est = egm_total_cast - iu_total  # 假设 IU 全额投赞成
    assert_close("EGM 总赞成率(%)", egm_for / egm_total_cast * 100, D("99.9968"), D("0.0005"))
    assert_close("EGM 总投票率(%)", egm_total_cast / egm_eligible * 100, D("92.1966"), D("0.001"))
    assert_close("IU 承诺股数占合格股本(%)", iu_total / egm_eligible * 100, D("75.22"), D("0.01"))
    assert_close("剔IU后公众/借出股数", other_eligible, D("1506756265"), D("0"))
    assert_close("剔IU后参与投票估算(%)", other_cast_est / other_eligible * 100, D("68.51"), D("0.05"))
    assert_close("剔IU后赞成率估算(%)", (other_cast_est - egm_against) / other_cast_est * 100, D("99.98"), D("0.01"))

    # 2026-05-13 AGM（重点董事重选与发行授权）
    agm_rows = {
        "Ronald Lam (CEO)": (D("4847388127"), D("22437360")),
        "Lavinia Lau (ED)": (D("4713221885"), D("156603602")),
        "Gordon McCallum (Swire NED)": (D("4663048172"), D("206777315")),
        "Alexander McGowan (ED)": (D("4713221885"), D("156603602")),
        "Christoph Mueller (INED)": (D("4866028933"), D("3777554")),
        "Merlin Swire (Swire NED)": (D("4680693612"), D("189131875")),
        "Xiao Feng (Air China NED)": (D("4631327796"), D("238497691")),
        "Liu Tiexiang (Air China Deputy Chair)": (D("4683725572"), D("186098915")),
        "Buyback Mandate": (D("4869629477"), D("177010")),
        "Issue Mandate": (D("4657977123"), D("211848364")),
        "Capital Reduction": (D("4869825478"), D("9")),
    }
    agm_summary = {}
    for k, (f, a) in agm_rows.items():
        tot = f + a
        agm_summary[k] = {
            "for": str(f),
            "against": str(a),
            "total": str(tot),
            "for_pct": q4(f / tot * 100),
            "against_pct": q4(a / tot * 100),
            "turnout_pct": q2(tot / cx_sh * 100),
        }
    # 剔除两大股东（当时 T1 后太古 2,743,694,089 + 国航 1,822,436,334 = 4,566,130,423）估算公众票对反对最重决议的反对率
    agm_big2 = swire_after_t1 + ca_after
    agm_tot_cap = D("4869825487")
    agm_public_cast = agm_tot_cap - agm_big2  # 303.70M 股公众投票
    xiao_pub_against_pct = D("238497691") / agm_public_cast * 100
    mccallum_pub_against_pct = D("206777315") / agm_public_cast * 100
    issue_pub_against_pct = D("211848364") / agm_public_cast * 100
    assert_close("AGM 两大股东合计(T1后)", agm_big2, D("4566130423"), D("0"))
    assert_close("AGM 公众投票估算(股)", agm_public_cast, D("303695064"), D("0"))
    assert_close("AGM 公众票占公众流通盘(T1后 %)", agm_public_cast / (cx_sh - agm_big2) * 100, D("20.05"), D("0.05"))
    assert_close("肖烽 公众票反对率(%)", xiao_pub_against_pct, D("78.53"), D("0.1"))
    assert_close("麦哥伦 公众票反对率(%)", mccallum_pub_against_pct, D("68.09"), D("0.1"))
    assert_close("增发授权 公众票反对率(%)", issue_pub_against_pct, D("69.76"), D("0.1"))
    assert_close("回购授权 公众票反对率(%)", D("177010") / agm_public_cast * 100, D("0.06"), D("0.01"))

    # 2026-12-16 最新 17 人董事会
    b_ed_swire, b_ned_swire, b_ned_ca, b_ined = D("5"), D("4"), D("4"), D("4")
    b_total = b_ed_swire + b_ned_swire + b_ned_ca + b_ined
    assert_close("最新董事会总席位", b_total, D("17"), D("0"))
    assert_close("太古+管理层阵营占比(%)", (b_ed_swire + b_ned_swire) / b_total * 100, D("52.94"), D("0.01"))
    assert_close("国航系占比(%)", b_ned_ca / b_total * 100, D("23.53"), D("0.01"))
    assert_close("独董占比(%)", b_ined / b_total * 100, D("23.53"), D("0.01"))
    assert_close("Rule 3.10A 独董比例缺口(pct)", (D("1") / D("3") - b_ined / b_total) * 100, D("9.80"), D("0.01"))

    # FY25 董事会出勤率（25AR p.59；排除年末新任 Liu Tiexiang N/A）
    # 5 ED (Healy, Lam, Lau, McGowan, Sharpe) + 4 Swire NED (Bradley, McCallum, Swire, Tang) = 9*5 = 45
    att_swire_mgmt = D("45")
    att_swire_mgmt_held = D("45")
    att_ined = D("4") + D("5") + D("5") + D("5")  # Chan 4, Cheng 5, Mueller 5, Wang 5
    att_ined_held = D("20")
    att_ca = D("0") + D("2") + D("0") + D("3")    # Ma 0, Sun 2, Wang 0, Xiao 3
    att_ca_held = D("20")
    assert_close("FY25 董事会整体出勤率(%)", (att_swire_mgmt + att_ined + att_ca) / (att_swire_mgmt_held + att_ined_held + att_ca_held) * 100, D("81.18"), D("0.5"))
    assert_close("FY25 太古+管理层出勤率(%)", att_swire_mgmt / att_swire_mgmt_held * 100, D("100.00"), D("0"))
    assert_close("FY25 独董出勤率(%)", att_ined / att_ined_held * 100, D("95.00"), D("0"))
    assert_close("FY25 国航系出勤率(%)", att_ca / att_ca_held * 100, D("25.00"), D("0"))

    # 董事薪酬（25AR Note 24 p.118；2026 袍金调升见 2026-11-11 & 12-09 公告）
    rem_fy25 = D("65516")     # HK$'000
    rem_fy24 = D("61565")     # HK$'000
    rem_ed_fy25 = D("12956") + D("16030") + D("8446") + D("9129") + D("12603")
    rem_ned_fy25 = D("13") + D("562") + D("575") + D("575") + D("947")
    rem_ined_fy25 = D("718") + D("904") + D("1029") + D("1029")
    assert_close("FY25 董事薪酬分项闭合(HK$k)", rem_ed_fy25 + rem_ned_fy25 + rem_ined_fy25, rem_fy25, D("0"))
    assert_close("FY25 董事薪酬同比(%)", (rem_fy25 / rem_fy24 - 1) * 100, D("6.42"), D("0.01"))
    fee_25, fee_26 = D("575000"), D("690000")
    assert_close("2026 董事基本袍金涨幅(%)", (fee_26 / fee_25 - 1) * 100, D("20.00"), D("0"))
    assert_close("2026 AC成员袍金涨幅(%)", (D("225000") / D("186000") - 1) * 100, D("20.97"), D("0.01"))
    assert_close("2026 BRC主席袍金涨幅(%)", (D("320000") / D("268000") - 1) * 100, D("19.40"), D("0.01"))

    # =========================================================================
    # 3. JS&SHK 2.5% 管理费、HAECO 与关联交易生态量化
    # =========================================================================
    jsshk_hist = {
        2013: D("69"), 2014: D("81"), 2015: D("143"), 2016: D("0"), 2017: D("0"),
        2018: D("51"), 2019: D("25"), 2020: D("0"), 2021: D("0"), 2022: D("23"),
        2023: D("258"), 2024: D("258"), 2025: D("295"),
    }
    jsshk_13y = sum(jsshk_hist.values(), D("0"))
    jsshk_3y = jsshk_hist[2023] + jsshk_hist[2024] + jsshk_hist[2025]
    jsshk_fy25 = jsshk_hist[2025]
    jsshk_cap = D("380")
    assert_close("JS&SHK 13年累计(HK$M)", jsshk_13y, D("1203"), D("0"))
    assert_close("JS&SHK FY23-25三年累计(HK$M)", jsshk_3y, D("811"), D("0"))
    assert_close("JS&SHK FY25占上限(%)", jsshk_fy25 / jsshk_cap * 100, D("77.63"), D("0.01"))
    assert_close("JS&SHK FY25占归母净利(%)", jsshk_fy25 / cx_pat_fy25 * 100, D("2.72"), D("0.01"))
    assert_close("JS&SHK FY25占经常净利(%)", jsshk_fy25 / cx_underlying_fy25 * 100, D("3.08"), D("0.01"))
    assert_close("JS&SHK FY25占实付普通息(%)", jsshk_fy25 / cx_ord_div_paid_fy25 * 100, D("6.57"), D("0.01"))
    # 加回自身后的等效税前抽成率
    eff_rate = D("0.025") / D("0.975") * 100
    assert_close("加回自身等效抽成率(%)", eff_rate, D("2.5641"), D("0.001"))

    # FY25 调整后费基反推（295 / 0.025 = 11,800M）
    jsshk_base_fy25 = jsshk_fy25 / D("0.025")
    assert_close("FY25 反推调整后费基(HK$M)", jsshk_base_fy25, D("11800"), D("0"))
    # 与报表 PBT 勾稽对照（12,310 + 295 - 529 + 233 = 12,309，余差 -509M 主要系 HAECO ITM 收益/重估/其他项目排除）
    jsshk_base_bridge = cx_pbt_fy25 + jsshk_fy25 - cx_assoc_pbt_fy25 + cx_assoc_div_fy25
    jsshk_base_residual = jsshk_base_fy25 - jsshk_base_bridge
    assert_close("FY25 费基勾稽差额(HK$M)", jsshk_base_residual, D("-509"), D("1"))
    # 触发 380M 年度上限所需调整后 PBT
    cap_trigger_pbt = jsshk_cap / D("0.025")
    assert_close("触发380M上限所需调整后PBT(HK$M)", cap_trigger_pbt, D("15200"), D("0"))

    # 2025-2026 太古股权降幅 vs 私人母公司抽成比例不变
    swire_stake_drop_pct = (D("0.3500") / D("0.4764") - 1) * 100
    non_swire_share = D("0.6500")
    assert_close("太古权益占比降幅(%)", swire_stake_drop_pct, D("-26.53"), D("0.05"))
    assert_close("非太古股东(国航+公众)承担FY25管理费(HK$M)", jsshk_fy25 * non_swire_share, D("191.75"), D("0.01"))
    assert_close("非太古股东承担上限管理费(HK$M)", jsshk_cap * non_swire_share, D("247.00"), D("0.01"))

    # JS&SHK 永续抽成资本化估值拖累情景（HK$亿 & 占 887.24 亿市值 %）
    # 按税前永续现金流 ÷ 折现率（亦即若视为税后可扣税 16.5%，括注税后）
    cap_drag = {}
    for fee in [D("250"), D("295"), D("350"), D("380")]:
        cap_drag[f"fee_{fee}M"] = {}
        for dr in [D("0.08"), D("0.10"), D("0.12")]:
            pre_tax_pv_yi = (fee / dr) / D("100")
            after_tax_pv_yi = (fee * (D("1") - D("0.165")) / dr) / D("100")
            cap_drag[f"fee_{fee}M"][f"dr_{int(dr*100)}pct"] = {
                "pre_tax_pv_hkdyi": q2(pre_tax_pv_yi),
                "pre_tax_pct_mcap": q2(pre_tax_pv_yi / cx_mcap_hkdyi * 100),
                "after_tax_pv_hkdyi": q2(after_tax_pv_yi),
                "after_tax_pct_mcap": q2(after_tax_pv_yi / cx_mcap_hkdyi * 100),
            }

    # 其他关联方「其他经营费用」差额（含 Rule 14A.98 借调高管及共享服务报销）
    rp_other_opex_fy25 = D("658")
    rp_other_opex_fy24 = D("575")
    rp_other_opex_26h1 = D("311")
    rp_other_opex_25h1 = D("321")
    reimb_proxy_fy25 = rp_other_opex_fy25 - jsshk_fy25
    reimb_proxy_fy24 = rp_other_opex_fy24 - jsshk_hist[2024]
    assert_close("FY25 其他经营费用扣管理费差额(HK$M)", reimb_proxy_fy25, D("363"), D("0"))
    assert_close("FY24 其他经营费用扣管理费差额(HK$M)", reimb_proxy_fy24, D("317"), D("0"))

    # HAECO 2022 框架协议 10 年上限 & FY24-FY25 实际执行率
    haeco_caps = {
        2023: D("3815"), 2024: D("4691"), 2025: D("4992"), 2026: D("5218"), 2027: D("5451"),
        2028: D("5697"), 2029: D("5954"), 2030: D("6221"), 2031: D("6502"), 2032: D("6794"),
    }
    haeco_fy24_pay, haeco_fy25_pay, haeco_fy25_recv = D("3500"), D("3283"), D("910")
    assert_close("HAECO FY24 上限使用率(%)", haeco_fy24_pay / haeco_caps[2024] * 100, D("74.61"), D("0.01"))
    assert_close("HAECO FY25 上限使用率(%)", haeco_fy25_pay / haeco_caps[2025] * 100, D("65.77"), D("0.01"))
    assert_close("HAECO FY25 同比变动(%)", (haeco_fy25_pay / haeco_fy24_pay - 1) * 100, D("-6.20"), D("0.01"))
    assert_close("HAECO FY25 占集团Opex(%)", haeco_fy25_pay / cx_opex_fy25 * 100, D("3.20"), D("0.02"))
    # HAECO 十年上限 CAGR (2023 -> 2032)
    haeco_cap_cagr = ((haeco_caps[2032] / haeco_caps[2023]) ** (D("1") / D("9")) - 1) * 100
    assert_close("HAECO 2023-2032 上限CAGR(%)", haeco_cap_cagr, D("6.62"), D("0.02"))
    assert_close("HAECO 十年上限总额(HK$M)", sum(haeco_caps.values(), D("0")), D("55335"), D("0"))

    # 5 大 CCT 汇总（FY25 实付/实收 vs 最新年度上限）
    cct_fy25_out = D("295") + D("3283") + D("382") + D("203") + D("46")  # 4,209M
    cct_fy25_in = D("910") + D("135") + D("8")                           # 1,053M (HAECO 910 含 ITM 878M)
    assert_close("五大CCT FY25 合计支出(HK$M)", cct_fy25_out, D("4209"), D("0"))
    assert_close("五大CCT FY25 合计收入(HK$M)", cct_fy25_in, D("1053"), D("0"))
    assert_close("五大CCT支出占FY25 Opex(%)", cct_fy25_out / cx_opex_fy25 * 100, D("4.10"), D("0.01"))

    # 公众持股安全垫（SEHK 豁免最低 16.7%）
    float_headroom_pct = (pub_final / cx_sh * 100) - D("16.70")
    assert_close("公众持股距SEHK豁免线缓冲(pct)", float_headroom_pct, D("18.33"), D("0.01"))

    # =========================================================================
    # 4. 太古股份双层投票权与资金面核验（2026-12-13 通函 p.11 + 2026 中报）
    # =========================================================================
    # 太古 A/B 股总股数（自持股占比反推检验与通函一致）
    swire_a_held, swire_b_held = D("429361557"), D("2081004301")
    swire_voting_total = (swire_a_held + swire_b_held) / D("0.6920")
    swire_cap_a_pct = swire_a_held / D("0.5512")
    swire_cap_b_pct = swire_b_held / D("0.7305")
    assert_close("JS&SHK 投票权合计验证(A+B股/估算总股)", (swire_a_held + swire_b_held) / (swire_cap_a_pct + swire_cap_b_pct) * 100, D("69.20"), D("0.1"))
    swire_net_debt = D("62511")
    swire_total_eq = D("323090")
    assert_close("太古26H1净负债率(不含租约 %)", swire_net_debt / swire_total_eq * 100, D("19.35"), D("0.1"))

    # 2026 三轮套现占太古 26H1 净负债比例
    assert_close("三轮真实净现占太古净负债(%)", tot_true_net / swire_net_debt * 100, D("15.49"), D("0.05"))
    # 太古三轮毛套现占自身 2026-12-21 市值（粗估 A+B 不重复引用未核股本，仅用净负债对比）

    # 26H1/TTM JS&SHK 管理费估算（基于已知税前利润减去联营税前，仅供参考）
    # 26H1 PBT = 6,900, 联营 440, 视同处置 1,432 (投资收益/非固定资产重估), HKE 0 减值 -> 若视同稀释纳入则高，剔除视同处置 1,432 则约 5,028 + 277 股息 + 管理费 ≈ 5,440 * 2.5% ≈ 136M
    jsshk_26h1_est_ex_dil = (D("6900") - D("440") - D("1432") + D("277")) / D("0.975") * D("0.025")
    jsshk_26h1_est_inc_dil = (D("6900") - D("440") + D("277")) / D("0.975") * D("0.025")
    assert_true("26H1 管理费剔视同处置估算合理", D("120") <= jsshk_26h1_est_ex_dil <= D("150"), q2(jsshk_26h1_est_ex_dil))

    # =========================================================================
    # 5. 汇总输出 JSON
    # =========================================================================
    failed = [c for c in checks if not c["pass"]]
    result = {
        "meta": {
            "chapter": "第5章｜太古治理架构、三连抛筹码重塑与关联生态审计",
            "date": "2026-12-22",
            "price_anchor_date": "2026-12-21",
            "cx_price_hkd": q4(cx_px),
            "cx_shares": str(cx_sh),
            "cx_mcap_hkdyi": q2(cx_mcap_hkdyi),
            "cx_mcap_rmbyi": q2(cx_mcap_hkdyi * fx_hkd_cny),
            "hkd_cny": str(fx_hkd_cny),
            "total_checks": len(checks),
            "passed_checks": len(checks) - len(failed),
            "failed_checks": len(failed),
        },
        "shareholding_evolution_2026": {
            "2025_12_31": {"total": str(sh_25ye), "swire_pct": q2(swire_25ye / sh_25ye * 100), "air_china_pct": q2(ca_25ye / sh_25ye * 100), "public_incl_qatar_pct": q2(pub_25ye / sh_25ye * 100)},
            "air_china_jan26_sale": {"shares": str(ca_sold), "price": str(ca_sold_px), "gross_hkdm": q2(ca_gross_hkdm), "post_shares": str(ca_after), "post_pct_of_25ye": q2(ca_after / sh_25ye * 100)},
            "qatar_feb26_buyback": {"shares": str(qatar_sh), "price": str(qatar_px), "total_hkd": q2(qatar_cost_exact), "cb_net_added": str(cb_net_added), "post_swire_pct": q2(swire_25ye / cx_sh * 100), "post_ca_pct": q2(ca_after / cx_sh * 100), "post_public_pct": q2(pub_post_bb / cx_sh * 100)},
            "final_2026_12_21": {"total": str(cx_sh), "swire": str(swire_final), "swire_pct": q2(swire_final / cx_sh * 100), "air_china": str(ca_after), "air_china_pct": q2(ca_after / cx_sh * 100), "public": str(pub_final), "public_pct": q2(pub_final / cx_sh * 100), "float_headroom_vs_16_7_pct": q2(float_headroom_pct)},
        },
        "swire_three_tranches": {
            "t1_mar26": {"shares": str(t1_sh), "price": str(t1_px), "gross_hkdm": q2(t1_gross), "net_hkdm": q2(t1_net), "fee_hkdm": q2(t1_fee), "gain_ann_hkdm": str(t1_gain_ann), "gain_ir_hkdm": str(t1_gain_swire_ir), "implied_book_cost_ps": q2(t1_book_cost_ps), "implied_book_cost_ps_ir": q2(t1_book_cost_ps_ir), "pb_25ye": q2(t1_pb_25ye), "pb_26h1": q2(t1_pb_26h1)},
            "t2_eb_sep26": {"eb_principal_hkdm": str(eb_principal), "eb_net_proceeds_hkdm": str(eb_net_proceeds), "eb_issue_cost_hkdm": q2(eb_issue_cost), "eb_repurchased_total_hkdm": str(eb_repurchased_total), "eb_remaining_hkdm": str(eb_remaining), "eb_buyback_cost_total_hkdm": q2(eb_buyback_cost_total), "eb_premium_paid_hkdm": q2(eb_premium_paid), "shares_sold": str(t2_sh), "place_price": str(t2_px), "gross_proceeds_hkdm": q2(t2_gross), "true_net_cash_hkdm": q2(t2_true_net_cash), "true_net_price_hkd": q2(t2_true_net_px), "place_gain_hkdm": str(t2_gain_place), "net_gain_hkdm": str(t2_gain_net), "eb_fv_loss_hkdm": str(t2_eb_fv_loss), "pb_26h1": q2(t2_pb_26h1)},
            "t3_nov26": {"shares": str(t3_sh), "price": str(t3_px), "gross_hkdm": q2(t3_gross), "net_hkdm": q2(t3_net), "fee_hkdm": q2(t3_fee), "commission_hkdm": q2(t3_comm), "other_fees_hkdm": q2(t3_other_fees), "gain_hkdm": str(t3_gain), "implied_book_cost_ps": q2(t3_book_cost_ps), "pb_26h1": q2(t3_pb_26h1)},
            "summary": {"total_shares": str(tot_sh), "pct_of_cx": q2(tot_sh / cx_sh * 100), "gross_hkdm": q2(tot_gross), "true_net_hkdm": q2(tot_true_net), "wavg_gross_px": q4(wavg_gross_px), "wavg_net_px": q4(wavg_net_px), "gross_prem_vs_qatar_pct": q2((wavg_gross_px / qatar_px - 1) * 100), "net_prem_vs_qatar_pct": q2((wavg_net_px / qatar_px - 1) * 100), "cum_gain_ann_hkdm": str(tot_gain_ann), "cum_gain_ir_hkdm": str(tot_gain_ir), "lockup_days_lived": {"t1_to_eb": days_t1_to_eb, "eb_to_t2": days_eb_to_t2, "t2_to_t3": days_t2_to_t3}, "pct_of_swire_net_debt": q2(tot_true_net / swire_net_debt * 100)},
        },
        "governance_voting_board": {
            "egm_20260212": {"eligible": str(egm_eligible), "for": str(egm_for), "against": str(egm_against), "turnout_pct": q4(egm_total_cast / egm_eligible * 100), "for_pct": q4(egm_for / egm_total_cast * 100), "iu_total": str(iu_total), "iu_pct_eligible": q2(iu_total / egm_eligible * 100), "other_cast_est_pct": q2(other_cast_est / other_eligible * 100)},
            "agm_20260513": agm_summary,
            "agm_public_against_est": {"public_cast_shares": str(agm_public_cast), "xiao_feng_against_pct": q2(xiao_pub_against_pct), "mccallum_against_pct": q2(mccallum_pub_against_pct), "issue_mandate_against_pct": q2(issue_pub_against_pct)},
            "board_20261216": {"total": 17, "swire_mgmt": 9, "air_china": 4, "ined": 4, "swire_mgmt_pct": q2(D("9") / D("17") * 100), "air_china_pct": q2(D("4") / D("17") * 100), "ined_pct": q2(D("4") / D("17") * 100), "gap_vs_one_third_pct": q2((D("1") / D("3") - D("4") / D("17")) * 100)},
            "attendance_fy25": {"swire_mgmt_pct": "100.00", "ined_pct": "95.00", "air_china_pct": "25.00"},
            "remuneration_fy25_hkdk": {"total": str(rem_fy25), "ed": str(rem_ed_fy25), "ned": str(rem_ned_fy25), "ined": str(rem_ined_fy25), "yoy_pct": q2((rem_fy25 / rem_fy24 - 1) * 100)},
        },
        "jsshk_and_cct": {
            "jsshk_13y_sum_hkdm": str(jsshk_13y),
            "jsshk_fy23_25_sum_hkdm": str(jsshk_3y),
            "jsshk_fy25_hkdm": str(jsshk_fy25),
            "jsshk_cap_2025_2028_hkdm": str(jsshk_cap),
            "jsshk_fy25_pct_cap": q2(jsshk_fy25 / jsshk_cap * 100),
            "jsshk_fy25_pct_pat": q2(jsshk_fy25 / cx_pat_fy25 * 100),
            "jsshk_fy25_pct_underlying": q2(jsshk_fy25 / cx_underlying_fy25 * 100),
            "jsshk_fy25_pct_ord_div_paid": q2(jsshk_fy25 / cx_ord_div_paid_fy25 * 100),
            "effective_rate_addback_pct": q4(eff_rate),
            "fy25_implied_base_pbt_hkdm": q2(jsshk_base_fy25),
            "fy25_base_bridge_residual_hkdm": q2(jsshk_base_residual),
            "cap_trigger_adj_pbt_hkdm": q2(cap_trigger_pbt),
            "non_swire_burden_fy25_hkdm": q2(jsshk_fy25 * non_swire_share),
            "non_swire_burden_cap_hkdm": q2(jsshk_cap * non_swire_share),
            "jsshk_26h1_est_ex_dil_hkdm": q2(jsshk_26h1_est_ex_dil),
            "jsshk_26h1_est_inc_dil_hkdm": q2(jsshk_26h1_est_inc_dil),
            "capitalized_drag_matrix": cap_drag,
            "rp_other_opex_residual_fy25_hkdm": str(reimb_proxy_fy25),
            "rp_other_opex_residual_fy24_hkdm": str(reimb_proxy_fy24),
            "haeco_fy25_hkdm": str(haeco_fy25_pay),
            "haeco_fy25_cap_util_pct": q2(haeco_fy25_pay / haeco_caps[2025] * 100),
            "haeco_10y_cap_sum_hkdm": str(sum(haeco_caps.values(), D("0"))),
            "haeco_cap_cagr_pct": q2(haeco_cap_cagr),
            "five_ccts_fy25_out_hkdm": str(cct_fy25_out),
            "five_ccts_fy25_in_hkdm": str(cct_fy25_in),
            "five_ccts_out_pct_opex": q2(cct_fy25_out / cx_opex_fy25 * 100),
        },
        "checks": checks,
    }

    OUT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE: {len(checks) - len(failed)}/{len(checks)} passed, {len(failed)} failed -> {OUT_PATH.name}")
    print(f"  三轮名义毛额: HK${q2(tot_gross)}M (均价 HK${q4(wavg_gross_px)}) | 真实净现: HK${q2(tot_true_net)}M (净均价 HK${q4(wavg_net_px)})")
    print(f"  AGM 公众反对率: 肖烽 {q2(xiao_pub_against_pct)}% | 麦哥伦 {q2(mccallum_pub_against_pct)}% | 增发授权 {q2(issue_pub_against_pct)}%")
    print(f"  JS&SHK FY25: HK${jsshk_fy25}M (占归母净利 {q2(jsshk_fy25/cx_pat_fy25*100)}% / 实付息 {q2(jsshk_fy25/cx_ord_div_paid_fy25*100)}%) | 非太古承担 HK${q2(jsshk_fy25*non_swire_share)}M")
    print(f"  26H1 JS&SHK估算: 剔视同 {q2(jsshk_26h1_est_ex_dil)}M | 含视同 {q2(jsshk_26h1_est_inc_dil)}M")


if __name__ == "__main__":
    main()
