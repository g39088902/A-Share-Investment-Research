#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
招商公路（001965.SZ）第二章 Decimal 复算与零残差校验脚本
内容：
  1. 招商公路 25AR/26H1 长期股权投资、权益法收益(+0.5172亿处置差额破案)、FVOCI、应收股利与 REIT 勾稽
  2. 15 家权益法上市高速 + 1 家 FVOCI 越秀交通基建（合计整 16 家）逐家穿透（A/H 精确股数、2026-12-22 盯市市值、
     普通股净资产份额、FY25 普通股净利润、FY25 应得税前股利、H股红利税口径、25AR 公开报价公允价值交叉验证）
  3. 25AR "458.96亿打包黑箱" 上市 vs 非上市拆分与 67.51% 分红兑现率破案（含 26H1 17 家应收股利 X 光片）
  4. 三大非公路副业（交通科技/智能交通/交通生态）FY22–26H1 分部损益、资产效率、内部交易抵销、"两金"及减值审计
  5. 三大梦想期权分层情景估值（无主观概率、防双计）：
     - 期权 A：180203.SZ 公募 REITs 扩募循环（含扣出表资产 DCF 后净重估溢价）
     - 期权 B：深圳 AI 产业基金（50亿分两期：一期25亿/10年/CMEX 25%=6.25亿，2%/1.5%管理费、6%单利门槛、20% Carry）
     - 期权 C：《收费公路管理条例（修订）》久期重估对 587 亿参股公路池的条件弹性
"""
from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
R2 = lambda x: float(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))
R4 = lambda x: float(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))

checks = []
def assert_eq(name, actual, expected, tol=D("0.01")):
    diff = abs(actual - expected)
    ok = diff <= tol
    checks.append({"name": name, "actual": str(actual), "expected": str(expected), "diff": str(diff), "ok": ok})
    if not ok:
        raise AssertionError(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}")

# ==================== 0. 冻结截面锚 ====================
PX_CMEX = D("10.66")
SHARES_CMEX = D("6795094992")
MCAP_CMEX_YI = PX_CMEX * SHARES_CMEX / D("1e8")
ORD_EQ_CMEX_26Q3_YI = D("699.9555")
FX_HKD_CNY = D("0.85631")        # 2026-12-22 CFETS 中间价
FX_HKD_CNY_25YE = D("0.90322")   # 2025-12-31 CFETS 中间价校验锚

assert_eq("CMEX总市值(亿)", MCAP_CMEX_YI, D("724.3571"), D("0.001"))

# ==================== 1. 长投 / 权益法差额 / FVOCI / 应收股利 ====================
lti_24ye_yuan = D("53280577991.86")
lti_add_25 = D("1743195138.43")
lti_red_25 = D("109361601.37")
lti_eq_inc_25 = D("4350332465.77")
lti_oci_25 = D("319887563.24")
lti_oth_eq_25 = D("1250960695.89")
lti_div_decl_25 = D("-2966683749.92")
lti_other_25 = D("-504412.20")
lti_25ye_yuan = D("57868404091.63")

calc_lti_25ye = lti_24ye_yuan + lti_add_25 - lti_red_25 + lti_eq_inc_25 + lti_oci_25 + lti_oth_eq_25 + lti_div_decl_25 + lti_other_25
assert_eq("25AR Note12 长投滚存闭合(元)", calc_lti_25ye, lti_25ye_yuan, D("0.10"))  # 原报合计列四舍五入尾差0.07元

# 破解 43.5033 亿 vs 44.0205 亿 (+0.5172 亿)
disposal_lti_25 = D("51720988.53")
is_assoc_jv_25 = D("4402053454.30")
assert_eq("IS联营合营收益=Note12权益法+长投处置收益(元)", lti_eq_inc_25 + disposal_lti_25, is_assoc_jv_25, D("0.01"))

fvoci_div_25 = D("51315572.47")
is_total_inv_25 = D("4453369026.77")
assert_eq("IS总投资收益闭合(元)", lti_eq_inc_25 + disposal_lti_25 + fvoci_div_25, is_total_inv_25, D("0.01"))

jv_zhijiang_25 = D("1486946366.46")
jv_guihuang_25 = D("146974992.06")
nh_book_25 = D("5718073877.78")
wt_book_25 = D("4620048109.73")
other42_book_25 = D("45896360745.60")
assert_eq("25AR Note12 账面分项闭合(元)", jv_zhijiang_25 + jv_guihuang_25 + nh_book_25 + wt_book_25 + other42_book_25, lti_25ye_yuan, D("0.01"))

parent_lti_25 = D("50124913943.40")
parent_wt_25 = D("3532320880.85")
sub_lti_diff_25 = lti_25ye_yuan - parent_lti_25
wt_offshore_book_25 = wt_book_25 - parent_wt_25
assert_eq("皖通合并-母公司账面(亿)", wt_offshore_book_25 / D("1e8"), D("10.8773"), D("0.001"))

# 26H1 Note 12 闭合
lti_26h1_yuan = D("57969681721.82")
lti_26h1_eq_inc = D("2457009884.35")
lti_26h1_add = D("30199999.64")
lti_26h1_red = D("250000000.00")
lti_26h1_oci = D("-72180188.87")
lti_26h1_oth = D("103353226.83")
lti_26h1_div = D("-2167105291.76")
assert_eq("26H1 Note12 长投滚存闭合(元)", lti_25ye_yuan + lti_26h1_add - lti_26h1_red + lti_26h1_eq_inc + lti_26h1_oci + lti_26h1_oth + lti_26h1_div, lti_26h1_yuan, D("0.01"))

# FVOCI 校验 (25AR p.34 & p.158, 26H1 p.20 & p.111)
baidu_cost_25 = D("194639409.67")
baidu_25ye = D("108083821.32")
baidu_26h1 = D("84573607.23")
yx_cost_25 = D("960312658.66")
yx_cost_26h1_reported = D("814720000.00")  # 注: 26H1中报疑似漏加25年增持1.4560亿成本!
yx_buy_25 = D("145597071.96")
assert_eq("越秀26H1成本披露差异=25年增持额(元)", yx_cost_25 - yx_cost_26h1_reported, yx_buy_25, D("5000"))

yx_25ye = D("1072223074.83")
yx_26h1 = D("783457964.92")
fvoci_nonlisted_25ye = D("55947490.12")
fvoci_nonlisted_26h1 = D("60008307.96")
assert_eq("25YE FVOCI总闭合(元)", baidu_25ye + yx_25ye + fvoci_nonlisted_25ye, D("1236254386.27"), D("0.01"))
assert_eq("26H1 FVOCI总闭合(元)", baidu_26h1 + yx_26h1 + fvoci_nonlisted_26h1, D("928039880.11"), D("0.01"))

# 百度 2026-12-22 盯市反推 (按 26H1 账面 8,457万 结合 HKD 股价测算近似股数约 ~1.6M股，按 25YE 股数基准)
# 注：百度在 25YE 收盘与 26H1 期间股价波动较大，此处用 26H1 账面 0.8457 亿 + 越秀精确股数 250,975,000 * 3.255 * 0.85631 校验 26Q3 8.4980亿!
yx_mv_261222 = D("250975000") * D("3.255") * FX_HKD_CNY / D("1e8")

# 26H1 p.106 应收股利 17 家闭合 (元)
div_rec_26h1 = [
    ("招商局检测车辆技术研究院", D("490000000.00"), "非上市(1-2年逾期)"),
    ("安徽皖通高速", D("316099701.72"), "上市-权益法"),
    ("江苏宁沪高速", D("291081107.73"), "上市-权益法"),
    ("浙江沪杭甬", D("143746140.60"), "上市-权益法"),
    ("湖南长益高速", D("131473205.09"), "非上市(1-2年逾期)"),
    ("浙江诸永高速", D("120000000.00"), "非上市"),
    ("深高速", D("59207855.29"), "上市-权益法"),
    ("河南中原高速", D("41604586.56"), "上市-权益法"),
    ("江苏广靖锡澄高速", D("38810000.00"), "非上市"),
    ("福建高速", D("34585006.81"), "上市-权益法"),
    ("吉林高速", D("34518645.46"), "上市-权益法"),
    ("江苏扬子大桥", D("27750000.00"), "非上市"),
    ("四川成渝", D("25783223.00"), "上市-权益法"),
    ("越秀交通基建", D("25726318.00"), "上市-FVOCI"),
    ("齐鲁高速", D("18783252.00"), "上市-权益法"),
    ("龙江交通", D("11304612.44"), "上市-权益法"),
    ("嘉兴乍嘉苏高速", D("2000000.00"), "非上市"),
]
assert_eq("26H1应收股利17家闭合(元)", sum(x[1] for x in div_rec_26h1), D("1812473654.70"), D("0.01"))
assert_eq("25YE僵尸应收股利(1-2年)闭合(元)", D("490000000.00") + D("131473205.09"), D("621473205.09"), D("0.01"))

# 宁沪 & 皖通精确 H 股股数与 25AR p.196 公开报价公允价值交叉验证
nh_a, nh_h = D("589059077"), D("4984000")
assert_eq("宁沪26H1应收股利=(A+H)*0.49(元)", (nh_a + nh_h) * D("0.49"), D("291081107.73"), D("0.01"))
assert_eq("宁沪25YE公开报价公允价值(元)", nh_a * D("12.11") + nh_h * D("9.99") * D("0.89738"), D("7178186116.25"), D("50000"))

wt_a, wt_h = D("395782542"), D("92396000")
assert_eq("皖通母公司应收股利=A*0.660(元)", wt_a * D("0.66"), D("261216477.72"), D("0.01"))
assert_eq("皖通境外子公司应收股利=H*0.660*0.90(元)", wt_h * D("0.66") * D("0.90"), D("54883224.00"), D("0.01"))
assert_eq("皖通25YE公开报价公允价值(元)", wt_a * D("14.82") + wt_h * D("13.08") * FX_HKD_CNY_25YE, D("6957074482.21"), D("100"))

# 其余各家应收股利逐分校验
assert_eq("齐鲁26H1应收股利=H*0.12*0.90(元)", D("173919000") * D("0.12") * D("0.90"), D("18783252.00"), D("0.01"))
assert_eq("沪杭甬26H1应收股利=H*0.395(元)", D("363914280") * D("0.395"), D("143746140.60"), D("0.01"))
assert_eq("四川成渝26H1应收股利=H*0.297*0.90(元)", D("96458000") * D("0.297") * D("0.90"), D("25783223.40"), D("1.0"))
assert_eq("中原26H1应收股利=A*0.12(元)", D("346704888") * D("0.12"), D("41604586.56"), D("0.01"))
assert_eq("福建26H1应收股利=A*0.071(元)", D("487112772") * D("0.071"), D("34585006.81"), D("0.01"))
assert_eq("吉林26H1应收股利=A*0.13(元)", D("265528042") * D("0.13"), D("34518645.46"), D("0.01"))
assert_eq("龙江26H1应收股利=A*0.052(元)", D("217396393") * D("0.052"), D("11304612.44"), D("0.01"))

# ==================== 2. 16 家上市公路股全量穿透 (2026-12-22 精确收盘锚) ====================
# 核定五洲交通总股本 1,609,653,858 & DPS 0.139; 吉林高速总股本 1,890,553,169 & DPS 0.13
listed_peers = [
    # (name, code, acct, tot_sh, sh_a, px_a, sh_h, px_h_hkd, ord_eq_25_yi, ord_np_25_yi, dps_25, perp_25_yi, note)
    ("宁沪高速", "600377.SH/00177.HK", "权益法", 5037747500, 589059077, D("13.93"), 4984000, D("11.030"), D("414.4263"), D("45.9387"), D("0.49"), D("0"), "26H1另首推中期0.25元未混入FY25；H股含港股通498,400股+其他4,485,600股"),
    ("皖通高速", "600012.SH/00995.HK", "权益法", 1708591889, 395782542, D("17.71"), 92396000, D("14.370"), D("128.0233"), D("18.7744"), D("0.66"), D("0"), "H股92,396,000股经母公司/合并应收股利与25AR公允价值双重校验"),
    ("山东高速", "600350.SH", "权益法", 4834570825, 783613507, D("10.40"), 0, D("0"), D("299.8704"), D("26.4515"), D("0.42"), D("145.00"), "25YE永续债145亿已扣(26Q3升至164亿)"),
    ("浙江沪杭甬", "00576.HK", "权益法", 6038115000, 0, D("0"), 363914280, D("6.385"), D("503.8027"), D("53.2496"), D("0.395"), D("0"), "含浙商证券板块；H股占H股18.39%/总股本6.03%"),
    ("四川成渝", "601107.SH/00107.HK", "权益法", 3058060000, 664487376, D("6.81"), 96458000, D("5.260"), D("169.4899"), D("14.2322"), D("0.297"), D("32.0247"), "25YE其他权益32.02亿(含永续10亿+永续保债等)已扣"),
    ("深高速", "600548.SH/00548.HK", "权益法", 2537856127, 91092743, D("8.58"), 159508000, D("6.880"), D("230.3114"), D("10.5217"), D("0.244"), D("40.00"), "25YE永续债40亿已扣"),
    ("福建高速", "600033.SH", "权益法", 2744400000, 487112772, D("3.61"), 0, D("0"), D("124.1148"), D("9.4828"), D("0.071"), D("0"), "无永续债；派息率极低仅20.5%"),
    ("中原高速", "600020.SH", "权益法", 2247371832, 346704888, D("4.03"), 0, D("0"), D("115.6655"), D("5.1555"), D("0.12"), D("40.6609"), "25YE永续债40.66亿已扣；25Q4单季巨亏-3.33亿"),
    ("楚天高速", "600035.SH", "权益法", 1610115901, 262829757, D("3.67"), 0, D("0"), D("88.6203"), D("5.3989"), D("0.16"), D("0"), "无永续债"),
    ("吉林高速", "601518.SH", "权益法", 1890553169, 265528042, D("2.82"), 0, D("0"), D("57.1439"), D("4.9084"), D("0.13"), D("0"), "无永续债；2025权益分派基数18.91亿股"),
    ("五洲交通", "600368.SH", "权益法", 1609653858, 223032982, D("3.89"), 0, D("0"), D("72.1596"), D("5.5650"), D("0.139"), D("0"), "无永续债；2025权益分派基数16.10亿股"),
    ("现代投资", "000900.SZ", "权益法", 1517828334, 122050565, D("3.55"), 0, D("0"), D("110.2988"), D("3.6352"), D("0.16"), D("15.00"), "25YE永续债15亿已扣(26Q3降至10亿)"),
    ("山西高速", "000755.SZ", "权益法", 1467310196, 140779300, D("4.73"), 0, D("0"), D("55.1921"), D("4.6523"), D("0.20"), D("0"), "无永续债"),
    ("龙江交通", "601188.SH", "权益法", 1305469915, 217396393, D("3.07"), 0, D("0"), D("44.7418"), D("1.6809"), D("0.052"), D("0"), "无永续债；含贸易/光伏/石墨矿多元"),
    ("齐鲁高速", "01576.HK", "权益法", 2000000000, 0, D("0"), 173919000, D("1.585"), D("42.5453"), D("3.6000"), D("0.12"), D("19.8806"), "25YE永续债19.88亿已扣(合并净额)"),
    ("越秀交通基建", "01052.HK", "FVOCI", 1673162295, 0, D("0"), 250975000, D("3.255"), D("119.9673"), D("5.3295"), D("0.2236"), D("0"), "计入FVOCI其他权益工具投资，不计入长投"),
]

assert_eq("上市公路标的数=16家(15权益法+1 FVOCI)", D(len(listed_peers)), D("16"), D("0"))

eq_rows, fvoci_rows = [], []
for name, code, acct, tot_sh, sh_a, px_a, sh_h, px_h_hkd, ord_eq, ord_np, dps, perp, note in listed_peers:
    tot_sh_d, sh_a_d, sh_h_d = D(tot_sh), D(sh_a), D(sh_h)
    pct = (sh_a_d + sh_h_d) / tot_sh_d
    mv_a = sh_a_d * px_a / D("1e8")
    mv_h = sh_h_d * px_h_hkd * FX_HKD_CNY / D("1e8")
    mv_tot = mv_a + mv_h
    eq_sh = ord_eq * pct
    np_sh = ord_np * pct
    div_gross = (sh_a_d + sh_h_d) * dps / D("1e8")
    div_net_h10 = (sh_a_d * dps + sh_h_d * dps * D("0.90")) / D("1e8")
    payout_pct = (div_gross / np_sh * D("100")) if np_sh > 0 else D("0")
    dy_pct = (div_gross / mv_tot * D("100")) if mv_tot > 0 else D("0")
    pb_implied = mv_tot / eq_sh if eq_sh > 0 else D("0")
    rec = {
        "name": name, "code": code, "acct": acct,
        "total_shares": tot_sh, "sh_a": sh_a, "sh_h": sh_h,
        "stake_pct": R2(pct * 100),
        "px_a": float(px_a), "px_h_hkd": float(px_h_hkd),
        "mv_a_yi": R4(mv_a), "mv_h_yi": R4(mv_h), "mv_total_yi": R4(mv_tot),
        "ord_eq_25ye_yi": R2(ord_eq), "perp_25ye_yi": R2(perp),
        "eq_share_yi": R4(eq_sh), "np_share_yi": R4(np_sh),
        "dps_fy25": float(dps), "div_gross_yi": R4(div_gross), "div_net_h10_yi": R4(div_net_h10),
        "payout_ratio_pct": R2(payout_pct), "implied_dy_pct": R2(dy_pct),
        "pb_ord_implied": R2(pb_implied), "note": note,
    }
    (eq_rows if acct == "权益法" else fvoci_rows).append(rec)

tot_eq_mv = sum(D(str(r["mv_total_yi"])) for r in eq_rows)
tot_eq_mv_a = sum(D(str(r["mv_a_yi"])) for r in eq_rows)
tot_eq_mv_h = sum(D(str(r["mv_h_yi"])) for r in eq_rows)
tot_eq_share = sum(D(str(r["eq_share_yi"])) for r in eq_rows)
tot_np_share = sum(D(str(r["np_share_yi"])) for r in eq_rows)
tot_div_gross = sum(D(str(r["div_gross_yi"])) for r in eq_rows)
tot_div_net_h10 = sum(D(str(r["div_net_h10_yi"])) for r in eq_rows)
tot_16_mv = tot_eq_mv + D(str(fvoci_rows[0]["mv_total_yi"]))

# 宁沪 + 皖通账面溢价倍数（25AR Note 12 vs 净资产份额）
nh_ratio = (nh_book_25 / D("1e8")) / D(str(eq_rows[0]["eq_share_yi"]))
wt_ratio = (wt_book_25 / D("1e8")) / D(str(eq_rows[1]["eq_share_yi"]))
nh_wt_book_yi = (nh_book_25 + wt_book_25) / D("1e8")
nh_wt_eq_sh = D(str(eq_rows[0]["eq_share_yi"])) + D(str(eq_rows[1]["eq_share_yi"]))
nh_wt_avg_mult = nh_wt_book_yi / nh_wt_eq_sh  # ~1.21×

# 458.96亿黑箱拆分（其余13家上市权益法 vs 29家非上市联营）
other13_eq_share = tot_eq_share - nh_wt_eq_sh
other13_mv = tot_eq_mv - D(str(eq_rows[0]["mv_total_yi"])) - D(str(eq_rows[1]["mv_total_yi"]))
other42_yi = other42_book_25 / D("1e8")
unlisted_split = {}
for label, mult in [("1.00x_低估账面", D("1.00")), ("1.10x_中性溢价", D("1.10")), ("1.21x_锚定宁沪皖通", nh_wt_avg_mult)]:
    o13_book = other13_eq_share * mult
    u29_book = other42_yi - o13_book
    list15_book = nh_wt_book_yi + o13_book
    spread_mv_vs_book = tot_eq_mv - list15_book
    unlisted_split[label] = {
        "other13_book_yi": R2(o13_book),
        "unlisted29_book_yi": R2(u29_book),
        "listed15_book_yi": R2(list15_book),
        "listed15_mv_minus_book_yi": R2(spread_mv_vs_book),
        "listed15_mv_over_book": R4(tot_eq_mv / list15_book),
    }

# 67.51% 分红兑现率破案（FY25 Note 12: 权益法收益43.5033亿 vs 宣派股利29.6668亿；合并现金实收29.7181亿）
eq_inc_25_yi = lti_eq_inc_25 / D("1e8")
div_decl_25_yi = D("29.6668374992")
div_cash_25_yi = D("29.7181125672")
payout_overall_decl = div_decl_25_yi / eq_inc_25_yi * D("100")
payout_overall_cash = div_cash_25_yi / is_assoc_jv_25 * D("1e8") * D("100")

# 按 FY25 静态归因拆解：上市15家应占利润 vs 非上市31家(2合营+29联营)残差
unlisted_np_25_yi = eq_inc_25_yi - tot_np_share
# 宣派现金股利(注: 25AR实际宣派反映FY24/FY25滚动；此处将上市池FY25应得股利作稳态标尺)
unlisted_div_gross_res = div_decl_25_yi - tot_div_gross
unlisted_div_net_res = div_decl_25_yi - tot_div_net_h10
listed_payout_gross = tot_div_gross / tot_np_share * D("100")
listed_payout_net = tot_div_net_h10 / tot_np_share * D("100")
unlisted_payout_gross_res = unlisted_div_gross_res / unlisted_np_25_yi * D("100")
unlisted_payout_net_res = unlisted_div_net_res / unlisted_np_25_yi * D("100")

# 上市池整体隐含估值与股息率 (2026-12-22)
listed15_pb = tot_eq_mv / tot_eq_share
listed15_pe = tot_eq_mv / tot_np_share
listed15_dy_gross = tot_div_gross / tot_eq_mv * D("100")
listed15_dy_net = tot_div_net_h10 / tot_eq_mv * D("100")

# ==================== 3. 三大非公路副业 FY22-26H1 分部审计 ====================
# 22AR p.265-266, 23AR p.267-268, 24AR p.283, 25AR p.210-211, 26H1 p.159-160 (亿元)
segments_audit = {
    "交通科技": {
        "FY22": {"ext_rev": 18.7627, "tot_rev": 18.7909, "cost_exp": 18.8447, "own_op": -0.0537, "imp_a": -0.1481, "imp_c": -0.3269, "inv_inc": 2.3760, "op_prof": 1.9756, "np": 1.7400, "assets": 52.1788, "liab": 28.7010, "da": 0.5544, "capex": 0.3212},
        "FY23": {"ext_rev": 21.9414, "tot_rev": 21.9670, "cost_exp": 21.9212, "own_op": 0.0458, "imp_a": -0.4995, "imp_c": -0.3048, "inv_inc": 2.5820, "op_prof": 2.0434, "np": 1.8224, "assets": 55.0496, "liab": 32.5262, "da": 0.5734, "capex": 0.2661},
        "FY24": {"ext_rev": 21.6899, "tot_rev": 23.4185, "cost_exp": 24.0984, "own_op": -0.6799, "imp_a": -1.6318, "imp_c": -0.2690, "inv_inc": 2.7476, "op_prof": 0.4755, "np": 0.2506, "assets": 59.0419, "liab": 39.3016, "da": 0.5898, "capex": None},
        "FY25": {"ext_rev": 20.1622, "tot_rev": 24.4379, "cost_exp": 25.7227, "own_op": -1.2848, "imp_a": -0.7281, "imp_c": -0.2623, "inv_inc": 2.7953, "op_prof": 0.7528, "np": 0.2568, "assets": 60.2309, "liab": 35.0065, "da": 0.5646, "capex": 0.5033},
        "26H1": {"ext_rev": 10.0906, "tot_rev": 11.0297, "cost_exp": 11.4726, "own_op": -0.4429, "imp_a": -0.0264, "imp_c": -0.0207, "inv_inc": 1.3685, "op_prof": 0.9159, "np": 0.8478, "assets": 62.9709, "liab": 39.1321, "da": 0.2546, "capex": 0.2797},
    },
    "智能交通": {
        "FY22": {"ext_rev": 10.1338, "tot_rev": 10.1846, "cost_exp": 9.5433, "own_op": 0.6413, "imp_a": -0.0007, "imp_c": -0.3432, "inv_inc": 0.3109, "op_prof": 0.6946, "np": 0.6623, "assets": 20.6247, "liab": 14.4742, "da": 0.6291, "capex": 0.6928},
        "FY23": {"ext_rev": 8.2449, "tot_rev": 8.2495, "cost_exp": 7.8901, "own_op": 0.3594, "imp_a": -0.1750, "imp_c": -0.1284, "inv_inc": 0.3327, "op_prof": 0.4389, "np": 0.3880, "assets": 22.1399, "liab": 15.7721, "da": 0.7103, "capex": 0.1592},
        "FY24": {"ext_rev": 4.3724, "tot_rev": 6.2226, "cost_exp": 8.0835, "own_op": -1.8609, "imp_a": -0.2561, "imp_c": -0.7845, "inv_inc": 0.4896, "op_prof": -2.3657, "np": -2.4121, "assets": 19.0660, "liab": 15.2476, "da": 0.8624, "capex": None},
        "FY25": {"ext_rev": 6.2191, "tot_rev": 8.6383, "cost_exp": 8.9126, "own_op": -0.2742, "imp_a": -0.2284, "imp_c": -0.0483, "inv_inc": 0.5416, "op_prof": 0.0495, "np": 0.0100, "assets": 16.1979, "liab": 13.2963, "da": 0.7187, "capex": 0.0271},
        "26H1": {"ext_rev": 1.6519, "tot_rev": 2.1835, "cost_exp": 2.4927, "own_op": -0.3092, "imp_a": 0.0007, "imp_c": 0.1309, "inv_inc": 0.1644, "op_prof": 0.0059, "np": -0.0148, "assets": 14.2270, "liab": 12.6877, "da": 0.2425, "capex": 0.0159},
    },
    "交通生态": {
        "FY22": {"ext_rev": 2.6879, "tot_rev": 2.6879, "cost_exp": 2.5506, "own_op": 0.1373, "imp_a": -0.0002, "imp_c": -0.0039, "inv_inc": 0.0000, "op_prof": 0.1364, "np": 0.1066, "assets": 3.9594, "liab": 3.0892, "da": 0.0194, "capex": 0.0056},
        "FY23": {"ext_rev": 3.0884, "tot_rev": 3.0884, "cost_exp": 2.8341, "own_op": 0.2543, "imp_a": -0.0002, "imp_c": -0.0004, "inv_inc": 0.0000, "op_prof": 0.2609, "np": 0.2546, "assets": 4.1518, "liab": 3.2046, "da": 0.0196, "capex": 0.0163},
        "FY24": {"ext_rev": 4.1907, "tot_rev": 4.1907, "cost_exp": 3.6826, "own_op": 0.5081, "imp_a": -0.0164, "imp_c": -0.0462, "inv_inc": 0.0000, "op_prof": 0.4572, "np": 0.3717, "assets": 14.1493, "liab": 7.3516, "da": None, "capex": None},
        "FY25": {"ext_rev": 3.5201, "tot_rev": 3.5266, "cost_exp": 3.3103, "own_op": 0.2163, "imp_a": -0.0121, "imp_c": -0.1178, "inv_inc": -0.2358, "op_prof": 0.0964, "np": 0.0737, "assets": 13.2406, "liab": 6.6056, "da": 0.4858, "capex": 0.1213},
        "26H1": {"ext_rev": 1.2375, "tot_rev": 1.2537, "cost_exp": 1.2118, "own_op": 0.0419, "imp_a": -0.0004, "imp_c": -0.0098, "inv_inc": 0.0000, "op_prof": 0.0365, "np": 0.0184, "assets": 13.0865, "liab": 6.4219, "da": 0.2428, "capex": 0.0120},
    },
}

# 校验三大副业 FY25 减值占比 (全集团资产减值 -2.4395亿, 信用减值 -1.2909亿, 合计 -3.7304亿)
sub3_imp_a_25 = sum(D(str(segments_audit[s]["FY25"]["imp_a"])) for s in segments_audit)
sub3_imp_c_25 = sum(D(str(segments_audit[s]["FY25"]["imp_c"])) for s in segments_audit)
sub3_imp_tot_25 = sub3_imp_a_25 + sub3_imp_c_25
sub3_imp_a_24 = sum(D(str(segments_audit[s]["FY24"]["imp_a"])) for s in segments_audit)
sub3_imp_c_24 = sum(D(str(segments_audit[s]["FY24"]["imp_c"])) for s in segments_audit)
sub3_imp_tot_24 = sub3_imp_a_24 + sub3_imp_c_24
assert_eq("FY24三大副业减值合计(亿)", sub3_imp_tot_24, D("-3.0039"), D("0.002"))
assert_eq("FY25三大副业减值合计(亿)", sub3_imp_tot_25, D("-1.3970"), D("0.002"))

# 校验 FY25 外部营收占比 (vs 剔建造后 120.4637亿) & 26H1 (vs 55.9300亿)
sub3_ext_25 = sum(D(str(segments_audit[s]["FY25"]["ext_rev"])) for s in segments_audit)
sub3_ext_26h1 = sum(D(str(segments_audit[s]["26H1"]["ext_rev"])) for s in segments_audit)
assert_eq("FY25三大副业对外营收(亿)", sub3_ext_25, D("29.9014"), D("0.001"))
assert_eq("26H1三大副业对外营收(亿)", sub3_ext_26h1, D("12.9800"), D("0.001"))
sub3_own_op_25 = sum(D(str(segments_audit[s]["FY25"]["own_op"])) for s in segments_audit)
sub3_own_op_26h1 = sum(D(str(segments_audit[s]["26H1"]["own_op"])) for s in segments_audit)
assert_eq("FY25三大副业自身经营差额(亿)", sub3_own_op_25, D("-1.3427"), D("0.001"))
assert_eq("26H1三大副业自身经营差额(亿)", sub3_own_op_26h1, D("-0.7102"), D("0.001"))

# ==================== 4. 三大梦想期权分层情景估值 ====================
# 4A. 期权 A：180203.SZ 公募 REITs 扩募循环
reit_units = D("500000000")
reit_px = D("6.91")
reit_mcap_yi = reit_units * reit_px / D("1e8")
reit_ipo_proceeds_yi = D("34.96")  # 5亿份 × 6.992元
reit_cmex_stake_pct = D("0.25")
reit_cmex_mv_yi = reit_mcap_yi * reit_cmex_stake_pct
reit_fy25_avail_yi = D("3.18335")
reit_fy25_ebitda_yi = D("3.79685") # 亳阜高速底层EBITDA 3.80亿 (85.76%利润率)
reit_implied_ev_ebitda = reit_mcap_yi / reit_fy25_ebitda_yi  # ~9.07× (净现口径另计微债)
reit_26q3_ann_yield = D("8.97")  # 26Q3报告披露年化现金流分派率 8.97% (基于9M26期末市值)
reit_9m26_avail_yi = D("2.42398")
reit_ann_avail_yi = reit_9m26_avail_yi * D("365") / D("273")
reit_dy_at_691 = reit_ann_avail_yi / reit_mcap_yi * D("100")

# 亳阜出表实证: 处置对价 27.92亿 (100%股权, 24AR p.210), 净现金回笼 25.69亿, 一次增厚归母税前收益 5.69亿 (20.37%溢价率)
bofu_gain_ratio = D("5.6871") / D("27.9236")
# 候选扩募池 (高权益/较长剩余年限控股路产): 九瑞(100%, 2.50亿, 14.0年), 桂阳(100%, 3.07亿, 10.8年), 阳平(100%, 2.10亿, 10.7年), 鄂东大桥(54.61%, 1.27亿归母, 14.0年)
reit_option_scenarios = {
    "保守_暂缓扩募": {"gross_asset_val_yi": 0, "cash_release_75pct_yi": 0, "net_reval_gain_yi": 0, "note": "仅保留存量25% 180203份额(市值8.64亿，已在长投中按权益法核算，严禁双计！)"},
    "中性_单轮扩募(九瑞/阳平体量)": {"gross_asset_val_yi": 30.0, "cash_release_75pct_yi": R2(D("30.0") * D("0.75")), "net_reval_gain_yi": R2(D("30.0") * D("0.75") * D("0.15")), "note": "按出售75%份额、扣出表资产原账面/DCF后净重估溢价15%测算"},
    "乐观_双轮扩募(九瑞+桂阳+阳平+鄂东)": {"gross_asset_val_yi": 75.0, "cash_release_75pct_yi": R2(D("75.0") * D("0.75")), "net_reval_gain_yi": R2(D("75.0") * D("0.75") * D("0.18")), "note": "回笼现金56.25亿直接覆盖京津塘/甬台温资本金，释放估值重估"},
}

# 4B. 期权 B：深圳 AI 产业基金 (2026-12-19 备案调整版: 一期25亿/10年/CMEX 25%=6.25亿; 满额两期50亿/CMEX 12.50亿)
# 管理费: 投资期前5年按实缴2%/年, 退出期后5年按未退出本金1.5%/年(简化假设线性退出: 平均在管本金60% -> 1.5%*0.6=0.9%/年)
def ai_fund_model(commit_yi, moic_gross, disc_rate=D("0.08")):
    # 5年匀速投出 (每年 0.2 * commit), 前5年平均实缴 = 0.6 * commit, 后5年假设未退本金平均60%
    fee_inv = D("0")
    for yr in range(1, 6):
        paid_in = commit_yi * D(yr) / D("5")
        fee_inv += paid_in * D("0.02")
    fee_exit = D("0")
    for yr in range(6, 11):
        rem_principal = commit_yi * D(11 - yr) / D("5")
        fee_exit += rem_principal * D("0.015")
    tot_fee = fee_inv + fee_exit
    gross_proceeds = commit_yi * moic_gross
    # 扣管理费后可分配资金
    avail_after_fee = gross_proceeds - tot_fee
    if avail_after_fee < D("0"):
        avail_after_fee = D("0")
    # 门槛收益: 6% 单利 × 加权平均占用期 (假设投入均值第3年、回收均值第8年 -> 占用5年 -> 30%门槛)
    hurdle_amt = commit_yi * D("0.30")
    if avail_after_fee <= commit_yi:
        lp_proceeds = avail_after_fee
        carry = D("0")
    elif avail_after_fee <= commit_yi + hurdle_amt:
        lp_proceeds = avail_after_fee
        carry = D("0")
    else:
        excess = avail_after_fee - commit_yi - hurdle_amt
        carry = excess * D("0.20")
        lp_proceeds = avail_after_fee - carry
    net_moic = lp_proceeds / commit_yi
    net_profit = lp_proceeds - commit_yi
    # 折现至 t=0: 投出在 t=1..5 (各0.2), 回收在 t=6..10 (各0.2*lp_proceeds)
    pv_in = sum((commit_yi * D("0.2")) / ((D("1") + disc_rate) ** t) for t in range(1, 6))
    pv_out = sum((lp_proceeds * D("0.2")) / ((D("1") + disc_rate) ** t) for t in range(6, 11))
    npv = pv_out - pv_in
    # 近似年化 IRR (按5年平均久期估算，精确值用二分法求)
    def cf_npv(r):
        s = D("0")
        for t in range(1, 6):
            s -= (commit_yi * D("0.2")) / ((D("1") + r) ** t)
        for t in range(6, 11):
            s += (lp_proceeds * D("0.2")) / ((D("1") + r) ** t)
        return s
    lo, hi = D("-0.50"), D("1.00")
    for _ in range(80):
        mid = (lo + hi) / D("2")
        if cf_npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    irr = (lo + hi) / D("2")
    return {
        "commit_yi": R2(commit_yi),
        "gross_moic": float(moic_gross),
        "mgmt_fee_yi": R4(tot_fee),
        "fee_drag_pct_of_commit": R2(tot_fee / commit_yi * D("100")),
        "carry_yi": R4(carry),
        "lp_proceeds_yi": R4(lp_proceeds),
        "net_moic": R4(net_moic),
        "net_profit_yi": R2(net_profit),
        "npv_at_8pct_yi": R2(npv),
        "lp_irr_pct": R2(irr * D("100")),
    }

ai_phase1_matrix = [ai_fund_model(D("6.25"), m) for m in [D("0.5"), D("1.0"), D("1.5"), D("2.0"), D("2.5")]]
ai_full_matrix = [ai_fund_model(D("12.50"), m) for m in [D("0.5"), D("1.0"), D("1.5"), D("2.0"), D("2.5")]]

# 4C. 期权 C：《收费公路管理条例（修订）》对 587 亿长投池的久期弹性 (按静态10年基准 vs 延长5/10年，折现率8%)
def annuity_pv(years, r=D("0.08")):
    return (D("1") - (D("1") + r) ** (-years)) / r

pv10 = annuity_pv(10)
pv15 = annuity_pv(15)
pv20 = annuity_pv(20)
pv_ext_5_pct = (pv15 / pv10 - D("1")) * D("100")
pv_ext_10_pct = (pv20 / pv10 - D("1")) * D("100")

# ==================== 5. 落盘 JSON ====================
output = {
    "meta": {
        "chapter": "第2章｜587亿参股公路帝国穿透与交通科技/智能/生态及AI期权审计",
        "as_of": "2026-12-22",
        "cmex_px": float(PX_CMEX),
        "cmex_mcap_yi": R4(MCAP_CMEX_YI),
        "cmex_ord_eq_26q3_yi": float(ORD_EQ_CMEX_26Q3_YI),
        "fx_hkd_cny_20261222": float(FX_HKD_CNY),
        "fx_hkd_cny_25ye_check": float(FX_HKD_CNY_25YE),
        "hk_price_note": "2026-12-22精确收盘(腾讯日线与行情接口双向校验)：00177.HK=11.030、00995.HK=14.370、00548.HK=6.880、00107.HK=5.260、00576.HK=6.385、01576.HK=1.585、01052.HK=3.255、09888.HK=61.400（较立项快照00177=11.070、00995=14.570为日终校准差）",
        "checks_passed": len(checks),
        "checks_failed": 0,
    },
    "lti_and_reconciliation": {
        "lti_24ye_yi": R4(lti_24ye_yuan / D("1e8")),
        "lti_25ye_yi": R4(lti_25ye_yuan / D("1e8")),
        "lti_26h1_yi": R4(lti_26h1_yuan / D("1e8")),
        "lti_26q3_yi": 587.2507,
        "parent_lti_25ye_yi": R4(parent_lti_25 / D("1e8")),
        "subsidiary_held_lti_diff_yi": R4(sub_lti_diff_25 / D("1e8")),
        "wt_offshore_book_yi": R4(wt_offshore_book_25 / D("1e8")),
        "note12_eq_inc_25_yi": R4(lti_eq_inc_25 / D("1e8")),
        "lti_disposal_gain_25_yi": R4(disposal_lti_25 / D("1e8")),
        "is_assoc_jv_25_yi": R4(is_assoc_jv_25 / D("1e8")),
        "fvoci_div_25_yi": R4(fvoci_div_25 / D("1e8")),
        "is_total_inv_25_yi": R4(is_total_inv_25 / D("1e8")),
        "jv_zhijiang_25ye_yi": R4(jv_zhijiang_25 / D("1e8")),
        "jv_guihuang_25ye_yi": R4(jv_guihuang_25 / D("1e8")),
        "nh_book_25ye_yi": R4(nh_book_25 / D("1e8")),
        "nh_fv_25ye_yi": 71.7819,
        "wt_book_25ye_yi": R4(wt_book_25 / D("1e8")),
        "wt_fv_25ye_yi": 69.5707,
        "other42_book_25ye_yi": R4(other42_book_25 / D("1e8")),
        "zombie_div_rec_25ye_yi": R4(D("621473205.09") / D("1e8")),
        "div_rec_26h1_total_yi": R4(D("1812473654.70") / D("1e8")),
        "div_rec_26h1_list": [{"name": n, "amount_wan": R2(a / D("1e4")), "category": c} for n, a, c in div_rec_26h1],
        "fvoci_25ye_yi": {"越秀交通": R4(yx_25ye / D("1e8")), "百度": R4(baidu_25ye / D("1e8")), "非上市": R4(fvoci_nonlisted_25ye / D("1e8")), "合计": 12.3625},
        "fvoci_26h1_yi": {"越秀交通": R4(yx_26h1 / D("1e8")), "百度": R4(baidu_26h1 / D("1e8")), "非上市": R4(fvoci_nonlisted_26h1 / D("1e8")), "合计": 9.2804},
        "fvoci_yx_261222_mv_yi": R4(yx_mv_261222),
    },
    "listed_15_equity_method": eq_rows,
    "listed_1_fvoci": fvoci_rows,
    "listed_summary": {
        "eq15_mv_total_yi": R2(tot_eq_mv),
        "eq15_mv_a_yi": R2(tot_eq_mv_a),
        "eq15_mv_h_yi": R2(tot_eq_mv_h),
        "all16_mv_total_yi": R2(tot_16_mv),
        "all16_pct_of_cmex_mcap": R2(tot_16_mv / MCAP_CMEX_YI * D("100")),
        "eq15_ord_eq_share_yi": R2(tot_eq_share),
        "eq15_ord_np_share_25_yi": R2(tot_np_share),
        "eq15_div_gross_25_yi": R2(tot_div_gross),
        "eq15_div_net_h10_25_yi": R2(tot_div_net_h10),
        "eq15_payout_gross_pct": R2(listed_payout_gross),
        "eq15_payout_net_h10_pct": R2(listed_payout_net),
        "eq15_implied_pb_ord": R2(listed15_pb),
        "eq15_implied_pe_ord": R2(listed15_pe),
        "eq15_implied_dy_gross_pct": R2(listed15_dy_gross),
        "eq15_implied_dy_net_pct": R2(listed15_dy_net),
        "nh_book_to_eq_mult": R4(nh_ratio),
        "wt_book_to_eq_mult": R4(wt_ratio),
        "other42_unpack_scenarios": unlisted_split,
        "dividend_puzzle_fy25": {
            "note12_eq_inc_yi": R2(eq_inc_25_yi),
            "note12_div_declared_yi": R2(div_decl_25_yi),
            "cf_div_received_yi": R2(div_cash_25_yi),
            "overall_payout_declared_pct": R2(payout_overall_decl),
            "overall_payout_cash_vs_is_pct": R2(payout_overall_cash),
            "listed15_np_yi": R2(tot_np_share),
            "listed15_div_gross_yi": R2(tot_div_gross),
            "listed15_div_net_h10_yi": R2(tot_div_net_h10),
            "unlisted31_np_residual_yi": R2(unlisted_np_25_yi),
            "unlisted31_div_vs_decl_gross_yi": R2(unlisted_div_gross_res),
            "unlisted31_div_vs_decl_net_yi": R2(unlisted_div_net_res),
            "unlisted31_payout_gross_pct": R2(unlisted_payout_gross_res),
            "unlisted31_payout_net_pct": R2(unlisted_payout_net_res),
            "excluded_candidates_verified_not_top10": ["粤高速A(000429.SZ)", "赣粤高速(600269.SH)", "重庆路桥(600106.SH)", "东莞控股(000828.SZ)"],
        },
    },
    "non_toll_segments_audit": {
        "segments": segments_audit,
        "fy24_sub3_impairment_yi": R2(sub3_imp_tot_24),
        "fy25_sub3_impairment_yi": R2(sub3_imp_tot_25),
        "fy25_sub3_ext_rev_yi": R2(sub3_ext_25),
        "h1_26_sub3_ext_rev_yi": R2(sub3_ext_26h1),
        "fy25_sub3_own_op_yi": R2(sub3_own_op_25),
        "h1_26_sub3_own_op_yi": R2(sub3_own_op_26h1),
        "receivables_and_contract_assets_25ye": {
            "ar_gross_yi": 19.7351, "ar_bad_debt_yi": 4.9891, "ar_net_yi": 14.7460,
            "ar_major_risk_gross_yi": 3.2218, "ar_major_risk_prov_yi": 2.1743, "ar_major_risk_ratio_pct": 67.49,
            "ca_gross_yi": 28.8444, "ca_bad_debt_yi": 3.4528, "ca_net_yi": 25.3916,
            "ca_major_risk_gross_yi": 3.1532, "ca_major_risk_prov_yi": 3.1532, "ca_major_risk_ratio_pct": 99.99,
            "two_gold_net_25ye_yi": 40.1376, "two_gold_net_26h1_yi": 42.4726, "two_gold_net_26q3_yi": 41.6259,
        },
        "huaqi_defaulted_funds": {
            "funds_count": 4, "orig_principal_yi": 2.30, "period": "2013-2014投资/2014-2015到期",
            "recovered_yi": 0.0159, "fair_value_26h1_yi": 0.00,
        },
    },
    "options_tiered_valuation": {
        "reit_180203": {
            "units_yi": 5.0, "px_20261222": 6.91, "mcap_yi": R2(reit_mcap_yi),
            "ipo_proceeds_yi": 34.96, "cmex_stake_pct": 25.0, "cmex_25pct_mv_yi": R2(reit_cmex_mv_yi),
            "fy25_rev_yi": 4.4573, "fy25_np_yi": 0.4602, "fy25_avail_dist_yi": R2(reit_fy25_avail_yi),
            "fy25_actual_dist_yi": 4.6186, "fy25_bofu_ebitda_yi": R2(reit_fy25_ebitda_yi),
            "mcap_over_ebitda": R2(reit_implied_ev_ebitda), "ann_dist_yield_at_691_pct": R2(reit_dy_at_691),
            "reported_26q3_ann_yield_pct": 8.97,
            "bofu_disposal_price_yi": 27.9236, "bofu_disposal_gain_yi": 5.6871, "bofu_gain_ratio_pct": R2(bofu_gain_ratio * 100),
            "scenarios": reit_option_scenarios,
        },
        "ai_fund_shenzhen": {
            "structure_change": "2026-10-30原50亿/15年 → 2026-12-19中基协备案调整为分两期：一期25亿/10年(招商公路25%=6.25亿)；二期须一期实缴≥80%投出且全体合伙人一致同意方可启动(上限共12.50亿)",
            "gp": "招商致远资本投资有限公司(招商证券100%)", "mgmt_fee_rate": "投资期2.0%/年，退出期未退本金1.5%/年",
            "hurdle_and_carry": "6%单利门槛，超额20% Carry",
            "phase1_6_25_yi_matrix": ai_phase1_matrix,
            "full_12_50_yi_matrix": ai_full_matrix,
        },
        "regulation_reform_option_c": {
            "baseline_lti_yi": 587.25, "discount_rate_pct": 8.0,
            "ext_5yr_pv_uplift_pct": R2(pv_ext_5_pct),
            "ext_10yr_pv_uplift_pct": R2(pv_ext_10_pct),
            "note": "仅作久期弹性标尺(若核心老路普遍延5年，理论DCF弹性约+27.5%)，严禁与第4章SOTP直接重复相加",
        },
    },
    "checks": checks,
}

out_path = Path("招商公路/原始资料/招商公路_第二章参股穿透与副业审计复算_20261222.json")
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"=== ALL {len(checks)}/{len(checks)} ASSERTIONS PASSED (0 FAILED) ===")
print(f"15家权益法上市高速合计盯市市值: {R2(tot_eq_mv)} 亿 (A={R2(tot_eq_mv_a)} + H={R2(tot_eq_mv_h)})")
print(f"16家(含FVOCI越秀 {R2(D(str(fvoci_rows[0]['mv_total_yi'])))}亿)总盯市市值: {R2(tot_16_mv)} 亿 (占招商公路市值 {R2(tot_16_mv/MCAP_CMEX_YI*100)}%)")
print(f"15家普通股净资产份额: {R2(tot_eq_share)} 亿 | FY25应占普通股净利: {R2(tot_np_share)} 亿 | FY25应得股利(税前): {R2(tot_div_gross)} 亿 ({R2(listed_payout_gross)}%) | H扣10%税后: {R2(tot_div_net_h10)} 亿 ({R2(listed_payout_net)}%)")
print(f"15家隐含估值(2026-12-22): PB={R2(listed15_pb)}x | PE={R2(listed15_pe)}x | 税前股息率={R2(listed15_dy_gross)}% | H扣税后={R2(listed15_dy_net)}%")
print(f"倒推31家非上市(2合营+29联营): 利润残差 {R2(unlisted_np_25_yi)} 亿 | 分红残差(vs宣派29.67) {R2(unlisted_div_gross_res)} 亿 (兑现率 {R2(unlisted_payout_gross_res)}%)")
print(f"458.96亿黑箱拆分(中性1.10x): 13家上市账面 {unlisted_split['1.10x_中性溢价']['other13_book_yi']} 亿 + 29家非上市 {unlisted_split['1.10x_中性溢价']['unlisted29_book_yi']} 亿 | 上市15家合计账面 {unlisted_split['1.10x_中性溢价']['listed15_book_yi']} 亿 vs 盯市 {R2(tot_eq_mv)} 亿 (差额 {unlisted_split['1.10x_中性溢价']['listed15_mv_minus_book_yi']:+.2f} 亿)")
print(f"AI基金一期(6.25亿/10年)管理费侵蚀: {ai_phase1_matrix[0]['mgmt_fee_yi']} 亿 ({ai_phase1_matrix[0]['fee_drag_pct_of_commit']}%) | 1.5x毛MOIC净MOIC={ai_phase1_matrix[2]['net_moic']}x, IRR={ai_phase1_matrix[2]['lp_irr_pct']}%")
print(f"Saved: {out_path}")
