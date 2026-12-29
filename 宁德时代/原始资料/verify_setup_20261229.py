# -*- coding: utf-8 -*-
"""
宁德时代（300750.SZ / 03750.HK）立项投研计划自动化复算与口径校验脚本
基准日：2026-12-28（最新完整 A+H 同步收盘日）
精度：decimal.Decimal(prec=28)
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
Q3 = lambda x: x.quantize(D("0.001"), rounding=ROUND_HALF_UP)
Q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)

checks = []

def check_eq(name, actual, expected, tol="0.02"):
    a = D(actual)
    e = D(expected)
    diff = abs(a - e)
    ok = diff <= D(tol)
    checks.append({
        "name": name,
        "ok": ok,
        "actual": str(a),
        "expected": str(e),
        "diff": str(diff),
        "tol": str(tol),
    })
    return ok

def check_true(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    return bool(cond)

# ==============================================================================
# 1. 行情基准日（2026-12-28）、CFETS 汇率锚与 52 周极值
# ==============================================================================
with open(os.path.join(os.path.dirname(__file__), "market_20261228.json"), "r", encoding="utf-8") as f:
    mkt = json.load(f)

a_close = D("208.880")
h_close_hkd = D("298.000")
fx_hkd_cny = D(mkt["fx_20261228"]["HKD/CNY"])   # 0.85507
fx_usd_cny = D(mkt["fx_20261228"]["USD/CNY"])   # 6.7017
fx_eur_cny = D(mkt["fx_20261228"]["EUR/CNY"])   # 7.1628
fx_100jpy_cny = D(mkt["fx_20261228"]["100JPY/CNY"])  # 4.1350
fx_cny_krw = D(mkt["fx_20261228"]["CNY/KRW"])   # 199.67
fx_cny_huf = D(mkt["fx_20261228"]["CNY/HUF"])   # 51.0036

check_eq("CFETS HKD/CNY", fx_hkd_cny, "0.85507", "0")
check_eq("CFETS USD/CNY", fx_usd_cny, "6.7017", "0")

h_close_cny = h_close_hkd * fx_hkd_cny  # 254.81086
ah_premium_pct = (a_close / h_close_cny - D("1")) * D("100")  # -18.03% (A 折价!)
h_over_a_pct = (h_close_cny / a_close - D("1")) * D("100")    # +21.99% (H 溢价!)

check_eq("H股折人民币(元)", Q4(h_close_cny), "254.8109", "0.0001")
check_eq("A相对H溢价率(%, 负为倒挂)", Q2(ah_premium_pct), "-18.03", "0.01")
check_eq("H相对A溢价率(%)", Q2(h_over_a_pct), "21.99", "0.01")

# 52 周不复权极值（2025-12-29 至 2026-12-28）
a_52w_low, a_52w_high = D("197.66"), D("468.75")
h_52w_low, h_52w_high = D("280.00"), D("794.50")
a_dd = (a_close / a_52w_high - D("1")) * D("100")
a_rb = (a_close / a_52w_low - D("1")) * D("100")
h_dd = (h_close_hkd / h_52w_high - D("1")) * D("100")
h_rb = (h_close_hkd / h_52w_low - D("1")) * D("100")

check_eq("A股距52周高点回撤(%)", Q2(a_dd), "-55.44", "0.01")
check_eq("A股自52周低点反弹(%)", Q2(a_rb), "5.68", "0.01")
check_eq("H股距52周高点回撤(%)", Q2(h_dd), "-62.49", "0.01")
check_eq("H股自52周低点反弹(%)", Q2(h_rb), "6.43", "0.01")

# ==============================================================================
# 2. 股本演进、库存股双池精确勾稽与三口径市值（2026-12-23 最新官方公告锚）
# ==============================================================================
sh_pre_hk_ipo = D("4403394911")     # 2025-05-19 H股IPO前
sh_hk_base = D("135578600")         # 2025-05-20 全球发售基础股数 (@HK$263)
sh_hk_greenshoe = D("20336700")     # 2025-05-20 悉数行使超额配售权 (@HK$263)
sh_hk_ipo_total = sh_hk_base + sh_hk_greenshoe
check_eq("H股IPO含超配总股数", sh_hk_ipo_total, "155915300", "0")

sh_hk_placing_2604 = D("62385000")  # 2026-04-30 一般性授权配售 (@HK$628.20)
sh_h_end = sh_hk_ipo_total + sh_hk_placing_2604
check_eq("期末H股总股本", sh_h_end, "218300300", "0")
check_eq("2026-04配售占配售后H股(%)", Q2(sh_hk_placing_2604 / sh_h_end * D("100")), "28.58", "0.01")

sh_a_end = D("4408949386")          # 2026-11-30月报 & 2026-12-24捐赠进展公告
sh_total_end = sh_a_end + sh_h_end
check_eq("期末总股本(含库存)", sh_total_end, "4627249686", "0")
check_eq("H股占总股本(%)", Q2(sh_h_end / sh_total_end * D("100")), "4.72", "0.01")
check_eq("A股占总股本(%)", Q2(sh_a_end / sh_total_end * D("100")), "95.28", "0.01")

# 库存股双池勾稽（ESOP池 vs 200-400亿注销池）
bb_2023 = D("15991524")             # 2024-10-30 完结，成交 27.11亿 (146.31-194.10)
bb_2025 = D("15990782")             # 2026-04-07 完结，成交 43.86亿 (231.50-317.63)
esop_pool_start = bb_2023 + bb_2025
check_eq("FY25/26初ESOP回购池合计", esop_pool_start, "31982306", "0")

esop1_transfer = D("3663262")       # 2026-06-03 非交易过户 @ 176.68 元 (6.47亿)
esop2_transfer = D("6419472")       # 2026-12-18 非交易过户 @ 158.42 元 (10.17亿)
esop_pool_after_1 = esop_pool_start - esop1_transfer
esop_pool_end = esop_pool_after_1 - esop2_transfer
check_eq("2026-06至11月ESOP池余额(与月报一致)", esop_pool_after_1, "28319044", "0")
check_eq("2026-12-18后ESOP池余额", esop_pool_end, "21899572", "0")

treasury_261223 = D("48058867")     # 2026-12-24 捐赠进展公告披露截至 2026-12-23 专户实有
cancel_pool_implied_1223 = treasury_261223 - esop_pool_end
cancel_pool_1130 = D("22861516")    # 2026-12-02 进展公告截至 2026-11-30（成交 61.11亿）
dec_buyback_implied = cancel_pool_implied_1223 - cancel_pool_1130
check_eq("反推12-23注销池累计回购", cancel_pool_implied_1223, "26159295", "0")
check_eq("反推12-01至12-23新增注销回购", dec_buyback_implied, "3297779", "0")

sh_eff_end = sh_total_end - treasury_261223
check_eq("剔除全部库存股有效股本", sh_eff_end, "4579190819", "0")

# 期权余额极微（2021注销121,445份后归零；2022期权剩398,293份，占0.0086%）
opt_2022_rem = D("398293")
check_true("期权稀释占比<0.01%", opt_2022_rem / sh_total_end * D("100") < D("0.01"))

# 股东结构（厦门瑞庭 2026-12-24 捐赠 150 万股过户后）
xr_pre = D("1019704949")
xr_post = xr_pre - D("1500000")
check_eq("厦门瑞庭捐赠后持股数", xr_post, "1018204949", "0")
check_eq("厦门瑞庭占总股本(%)", Q4(xr_post / sh_total_end * D("100")), "22.0045", "0.0001")
check_eq("厦门瑞庭占剔库存有效股本(%)", Q4(xr_post / sh_eff_end * D("100")), "22.2355", "0.0001")

# 三口径市值（亿元人民币；主表列示总股本口径，同时给剔库存口径）
mv_all_a = sh_total_end * a_close / D("1e8")
mv_hybrid = (sh_a_end * a_close + sh_h_end * h_close_cny) / D("1e8")
mv_all_h_cny = sh_total_end * h_close_cny / D("1e8")
mv_all_h_hkd = sh_total_end * h_close_hkd / D("1e8")

mv_all_a_eff = sh_eff_end * a_close / D("1e8")
mv_hybrid_eff = ((sh_a_end - treasury_261223) * a_close + sh_h_end * h_close_cny) / D("1e8")
mv_all_h_cny_eff = sh_eff_end * h_close_cny / D("1e8")

check_eq("全A总市值(亿, 总股本)", Q2(mv_all_a), "9665.40", "0.02")
check_eq("A+H混合实值市值(亿, 总股本)", Q2(mv_hybrid), "9765.67", "0.02")
check_eq("全H折人民币总市值(亿, 总股本)", Q2(mv_all_h_cny), "11790.73", "0.02")
check_eq("全H港币市值(亿港元, 总股本)", Q2(mv_all_h_hkd), "13789.20", "0.02")
check_eq("全A剔库存市值(亿)", Q2(mv_all_a_eff), "9565.01", "0.02")
check_eq("A+H混合剔库存市值(亿)", Q2(mv_hybrid_eff), "9665.28", "0.02")

# H股 2025-05 IPO & 2026-04 配售募资净额校验
hk_ipo_net_hkd = D("40627.103")  # 百万港元 (2026-04-28公告载悉数行使超额配售后净额)
hk_placing_gross_hkd = sh_hk_placing_2604 * D("628.20") / D("1e6")  # 39,190.257M HKD
hk_placing_net_hkd = D("39123.27")  # 百万港元 (完成公告)
hk_placing_net_cny = hk_placing_net_hkd / D("100") * fx_hkd_cny  # 亿元 (按12-28汇率示意)
check_eq("H股配售总额(百万港元)", Q2(hk_placing_gross_hkd), "39190.26", "0.01")
check_eq("H股配售发行费率(%)", Q2((hk_placing_gross_hkd - hk_placing_net_hkd) / hk_placing_gross_hkd * D("100")), "0.17", "0.01")
check_eq("H股配售净额折人民币(亿元,12-28锚)", Q2(hk_placing_net_cny), "334.53", "0.02")
check_eq("H股IPO含超配净额折人民币(亿元,12-28锚)", Q2(hk_ipo_net_hkd / D("100") * fx_hkd_cny), "347.39", "0.02")

# ==============================================================================
# 3. 跨期损益表与单季闭合（FY23–FY25, 9M25, 25Q3, 25Q4, 26Q1, 26Q2, 26H1, 26Q3, 9M26, TTM）
# 单位：千元 -> 转换为亿元（除以 1e5）
# ==============================================================================
K2B = lambda x: D(x) / D("100000")

# 来自 2024AR, 2025AR, 2025H1, 2025Q3, 2026Q1, 2026H1, 2026Q3 法定财报原件
is_k = {
    "FY23": {
        "rev": 400917045, "cost": 323982130, "tax": 2057466, # placeholder check below
    }
}
# 精确使用原始报表千元数（2023 来自 2024AR p.119-120; 2024-2025 来自 2025AR p.116-117; 2025H1/25Q3/26Q1/26H1/26Q3 来自对应原件）
is_b = {
    "FY23": {
        "rev": K2B(400917045), "cost": K2B(323982130),
        "pbt": K2B(53914053), "itax": K2B(7153019), "np": K2B(46761034),
        "np_p": K2B(44121248), "np_k": K2B(40091674), "mi": K2B(2639786),
        "rd": K2B(18356108), "other_inc": K2B(6267388), "inv_inc": K2B(3745762),
        "fin_exp": K2B(-4927697), "int_exp": K2B(3446516),
    },
    "FY24": {
        "rev": K2B(362012554), "cost": K2B(273518959), "tax": K2B(2057466),
        "sell": K2B(3562797), "admin": K2B(9689839), "rd": K2B(18606756),
        "fin_exp": K2B(-4131918), "int_exp": K2B(3879076), "int_inc": K2B(9502997),
        "fx_loss": K2B(1287050),
        "other_inc": K2B(9967630), "inv_inc": K2B(3987823), "assoc_inc": K2B(3743040),
        "fv": K2B(664223), "cred_imp": K2B(-872526), "asset_imp": K2B(-8423325),
        "pbt": K2B(63182039), "itax": K2B(9175245), "np": K2B(54006794),
        "np_p": K2B(50744682), "np_k": K2B(44992919), "mi": K2B(3262113),
    },
    "FY25": {
        "rev": K2B(423701834), "cost": K2B(312383297), "tax": K2B(2832322),
        "sell": K2B(3735118), "admin": K2B(11666741), "rd": K2B(22146581),
        "fin_exp": K2B(-7939863), "int_exp": K2B(2734017), "int_inc": K2B(10594657),
        "fx_loss": K2B(-282298),
        "other_inc": K2B(10600477), "inv_inc": K2B(7970552), "assoc_inc": K2B(7353106),
        "fv": K2B(974079), "cred_imp": K2B(-418585), "asset_imp": K2B(-8660164),
        "pbt": K2B(89526545), "itax": K2B(12740236), "np": K2B(76786309),
        "np_p": K2B(72201282), "np_k": K2B(64507864), "mi": K2B(4585027),
    },
    "25H1": {
        "rev": K2B(178886253), "cost": K2B(134123603), "tax": K2B(1245850),
        "sell": K2B(1621425), "admin": K2B(5127530), "rd": K2B(10094566),
        "fin_exp": K2B(-5821810), "int_exp": K2B(1557999), "int_inc": K2B(5125146),
        "fx_loss": K2B(-2332087),
        "other_inc": K2B(6059485), "inv_inc": K2B(2875693), "assoc_inc": K2B(2981557),
        "fv": K2B(178363), "cred_imp": K2B(-351323), "asset_imp": K2B(-2498964),
        "pbt": K2B(38812500), "itax": K2B(6447053), "np": K2B(32365447),
        "np_p": K2B(30485139), "np_k": K2B(27197468), "mi": K2B(1880308),
    },
    "9M25": {
        "rev": K2B(283071987), "cost": K2B(211427147), "tax": K2B(1843066),
        "sell": K2B(2408522), "admin": K2B(8231715), "rd": K2B(15067826),
        "fin_exp": K2B(-7015786), "int_exp": K2B(2183477), "int_inc": K2B(8060682),
        "other_inc": K2B(7693237), "inv_inc": K2B(5236818), "assoc_inc": K2B(4943750),
        "fv": K2B(878537), "cred_imp": K2B(-377141), "asset_imp": K2B(-4077847),
        "pbt": K2B(60712402), "itax": K2B(8415535), "np": K2B(52296866),
        "np_p": K2B(49034109), "np_k": K2B(43619225), "mi": K2B(3262757),
    },
    "26Q1": {
        "rev": K2B(129131041), "cost": K2B(97086370), "tax": K2B(637999),
        "sell": K2B(924086), "admin": K2B(3079943), "rd": K2B(5313772),
        "fin_exp": K2B(62268), "int_exp": K2B(693884), "int_inc": K2B(2441641),
        "other_inc": K2B(3282476), "inv_inc": K2B(2688328), "assoc_inc": K2B(2809553),
        "fv": K2B(260272), "cred_imp": K2B(-250651), "asset_imp": K2B(-1358948),
        "pbt": K2B(26681603), "itax": K2B(3944350), "np": K2B(22737254),
        "np_p": K2B(20737710), "np_k": K2B(18092637), "mi": K2B(1999544),
    },
    "26H1": {
        "rev": K2B(276916580), "cost": K2B(210654890), "tax": K2B(1324939),
        "sell": K2B(2163577), "admin": K2B(6019599), "rd": K2B(11376545),
        "fin_exp": K2B(-630793), "int_exp": K2B(1392225), "int_inc": K2B(4887257),
        "fx_loss": K2B(2810093),
        "other_inc": K2B(4589631), "inv_inc": K2B(6152679), "assoc_inc": K2B(5722218),
        "fv": K2B(1240685), "cred_imp": K2B(-464365), "asset_imp": K2B(-1883748),
        "pbt": K2B(55766857), "itax": K2B(8736218), "np": K2B(47030638),
        "np_p": K2B(43284002), "np_k": K2B(39013300), "mi": K2B(3746636),
    },
    "9M26": {
        "rev": K2B(442137424), "cost": K2B(341695013), "tax": K2B(3539029),
        "sell": K2B(3371025), "admin": K2B(9315309), "rd": K2B(18516986),
        "fin_exp": K2B(-1446905), "int_exp": K2B(2528779), "int_inc": K2B(7412521),
        "other_inc": K2B(6388126), "inv_inc": K2B(9065705), "assoc_inc": K2B(8435673),
        "fv": K2B(2489533), "cred_imp": K2B(-642154), "asset_imp": K2B(-3595279),
        "pbt": K2B(81028004), "itax": K2B(11529551), "np": K2B(69498453),
        "np_p": K2B(64530063), "np_k": K2B(57875782), "mi": K2B(4968389),
    },
}

# 修正 26H1 扣非归母精确值（9M26 57,875,782 - 26Q3 18,862,482 = 39,013,300；另 26H1 报告原件 43,284,002 - 4,270,703 = 39,013,299）
check_eq("26H1扣非归母勾稽(亿元)", Q4(is_b["26H1"]["np_p"] - K2B(4270703)), Q4(is_b["26H1"]["np_k"]), "0.0002")

# 校验 2025 分季度闭合
fy25_q_rev = K2B(84704589 + 94181664 + 104185734 + 140629847)
fy25_q_npp = K2B(13962558 + 16522581 + 18548970 + 23167173)
fy25_q_npk = K2B(11829172 + 15368296 + 16421757 + 20888640)
fy25_q_ocf = K2B(32868257 + 25818809 + 21973364 + 52559552)
check_eq("FY25四季度营收闭合", fy25_q_rev, is_b["FY25"]["rev"], "0.0001")
check_eq("FY25四季度归母净利闭合", fy25_q_npp, is_b["FY25"]["np_p"], "0.0001")
check_eq("FY25四季度扣非闭合", fy25_q_npk, is_b["FY25"]["np_k"], "0.0001")
check_eq("FY25四季度OCF闭合", fy25_q_ocf, K2B(133219982), "0.0001")

# 单季拆桥（25Q3, 25Q4, 26Q2, 26Q3）
def sub_dict(a, b):
    return {k: a[k] - b[k] for k in a if k in b}

q25_3 = sub_dict(is_b["9M25"], is_b["25H1"])
q25_4 = sub_dict(is_b["FY25"], is_b["9M25"])
q26_2 = sub_dict(is_b["26H1"], is_b["26Q1"])
q26_3 = sub_dict(is_b["9M26"], is_b["26H1"])

# 与三季报直接披露的 26Q3 单季核对
check_eq("26Q3单季营收核对(亿元)", Q2(q26_3["rev"]), "1652.21", "0.01")
check_eq("26Q3单季归母净利核对(亿元)", Q2(q26_3["np_p"]), "212.46", "0.01")
check_eq("26Q3单季扣非核对(亿元)", Q2(q26_3["np_k"]), "188.62", "0.01")
check_eq("25Q3单季营收核对(亿元)", Q2(q25_3["rev"]), "1041.86", "0.01")
check_eq("25Q3单季归母净利核对(亿元)", Q2(q25_3["np_p"]), "185.49", "0.01")
check_eq("25Q4单季营收核对(亿元)", Q2(q25_4["rev"]), "1406.30", "0.01")
check_eq("25Q4单季归母净利核对(亿元)", Q2(q25_4["np_p"]), "231.67", "0.01")

# TTM（25Q4 + 9M26）及 9M26 年化
ttm = {k: q25_4[k] + is_b["9M26"][k] for k in q25_4}
ann_9m26 = {k: is_b["9M26"][k] * D("4") / D("3") for k in ["rev", "cost", "pbt", "np", "np_p", "np_k", "mi", "int_exp", "int_inc", "rd"]}

# 校验毛利率、净利率、ETR、非主业收益
gm = lambda d: (D("1") - d["cost"] / d["rev"]) * D("100")
check_eq("FY23综合毛利率(%)", Q2(gm(is_b["FY23"])), "19.19", "0.01")
check_eq("FY24综合毛利率(%)", Q2(gm(is_b["FY24"])), "24.44", "0.01")
check_eq("FY25综合毛利率(%)", Q2(gm(is_b["FY25"])), "26.27", "0.01")
check_eq("26Q1综合毛利率(%)", Q2(gm(is_b["26Q1"])), "24.82", "0.01")
check_eq("26Q2综合毛利率(%)", Q2(gm(q26_2)), "23.16", "0.01")
check_eq("26H1综合毛利率(%)", Q2(gm(is_b["26H1"])), "23.93", "0.01")
check_eq("26Q3单季毛利率(%)", Q2(gm(q26_3)), "20.69", "0.01")
check_eq("25Q3单季毛利率(%)", Q2(gm(q25_3)), "25.81", "0.01")
check_eq("9M26综合毛利率(%)", Q2(gm(is_b["9M26"])), "22.72", "0.01")
check_eq("TTM综合毛利率(%)", Q2(gm(ttm)), "24.04", "0.01")
check_eq("26Q3较25Q3毛利率变动(pp)", Q2(gm(q26_3) - gm(q25_3)), "-5.12", "0.02")

check_eq("TTM营收(亿元)", Q2(ttm["rev"]), "5827.67", "0.02")
check_eq("TTM归母净利润(亿元)", Q2(ttm["np_p"]), "876.97", "0.02")
check_eq("TTM扣非归母净利润(亿元)", Q2(ttm["np_k"]), "787.64", "0.02")
check_eq("9M26年化归母净利润(亿元)", Q2(ann_9m26["np_p"]), "860.40", "0.02")
check_eq("9M26年化扣非归母净利润(亿元)", Q2(ann_9m26["np_k"]), "771.68", "0.02")

# 9M26 非主业合计（其他收益 + 投资收益 + 公允价值）占利润总额比
non_core_9m26 = is_b["9M26"]["other_inc"] + is_b["9M26"]["inv_inc"] + is_b["9M26"]["fv"]
non_core_ratio_9m26 = non_core_9m26 / is_b["9M26"]["pbt"] * D("100")
check_eq("9M26三大非主业收益合计(亿)", Q2(non_core_9m26), "179.43", "0.02")
check_eq("9M26非主业占利润总额(%)", Q2(non_core_ratio_9m26), "22.14", "0.02")

# FY25 ETR 与 9M26 ETR
check_eq("FY25有效税率(%)", Q2(is_b["FY25"]["itax"] / is_b["FY25"]["pbt"] * D("100")), "14.23", "0.01")
check_eq("9M26有效税率(%)", Q2(is_b["9M26"]["itax"] / is_b["9M26"]["pbt"] * D("100")), "14.23", "0.01")

# 9M26 营收与归母同比增速核验
check_eq("9M26营收YoY(%)", Q2((is_b["9M26"]["rev"] / is_b["9M25"]["rev"] - D("1")) * D("100")), "56.19", "0.01")
check_eq("9M26归母YoY(%)", Q2((is_b["9M26"]["np_p"] / is_b["9M25"]["np_p"] - D("1")) * D("100")), "31.60", "0.01")
check_eq("9M26扣非YoY(%)", Q2((is_b["9M26"]["np_k"] / is_b["9M25"]["np_k"] - D("1")) * D("100")), "32.68", "0.01")
check_eq("26Q3归母YoY(%)", Q2((q26_3["np_p"] / q25_3["np_p"] - D("1")) * D("100")), "14.54", "0.01")

# 少数股东损益占比
check_eq("FY25少数股东损益占比(%)", Q2(is_b["FY25"]["mi"] / is_b["FY25"]["np"] * D("100")), "5.97", "0.01")
check_eq("9M26少数股东损益占比(%)", Q2(is_b["9M26"]["mi"] / is_b["9M26"]["np"] * D("100")), "7.15", "0.01")

# ==============================================================================
# 4. 分产品、分地区、毛利剪刀差与产能/GWh 指标
# ==============================================================================
# 2026H1（2026H1AR p.16）
seg_26h1 = {
    "power": {"rev": K2B(192124890), "cost": K2B(152492111)},
    "ess":   {"rev": K2B(53260967),  "cost": K2B(40500853)},
    "mat":   {"rev": K2B(18811078),  "cost": K2B(13723882)},
    "dom":   {"rev": K2B(189787392), "cost": K2B(149636530)},
    "ovs":   {"rev": K2B(87129188),  "cost": K2B(61018360)},
}
for k, v in seg_26h1.items():
    v["gp"] = v["rev"] - v["cost"]
    v["gm"] = v["gp"] / v["rev"] * D("100")

tot_gp_26h1 = is_b["26H1"]["rev"] - is_b["26H1"]["cost"]
check_eq("26H1境内+境外=总营收", seg_26h1["dom"]["rev"] + seg_26h1["ovs"]["rev"], is_b["26H1"]["rev"], "0.01")
check_eq("26H1境外营收占比(%)", Q2(seg_26h1["ovs"]["rev"] / is_b["26H1"]["rev"] * D("100")), "31.46", "0.01")
check_eq("26H1境外毛利率(%)", Q2(seg_26h1["ovs"]["gm"]), "29.97", "0.01")
check_eq("26H1境内毛利率(%)", Q2(seg_26h1["dom"]["gm"]), "21.16", "0.01")
check_eq("26H1境内外毛利率差(pp)", Q2(seg_26h1["ovs"]["gm"] - seg_26h1["dom"]["gm"]), "8.81", "0.01")
check_eq("26H1境外毛利占比(%)", Q2(seg_26h1["ovs"]["gp"] / tot_gp_26h1 * D("100")), "39.40", "0.02")
check_eq("26H1动力电池毛利率(%)", Q2(seg_26h1["power"]["gm"]), "20.63", "0.01")
check_eq("26H1储能电池毛利率(%)", Q2(seg_26h1["ess"]["gm"]), "23.96", "0.01")
check_eq("26H1储能毛利占比(%)", Q2(seg_26h1["ess"]["gp"] / tot_gp_26h1 * D("100")), "19.26", "0.02")

# FY25 分产品与地区（2025AR p.25）
seg_fy25 = {
    "power": {"rev": K2B(316506369), "cost": K2B(241064397)},
    "ess":   {"rev": K2B(62439820),  "cost": K2B(45763689)},
    "mat":   {"rev": K2B(21860936),  "cost": K2B(15899813)},
    "min":   {"rev": K2B(5978096),   "cost": K2B(5305599)},
    "dom":   {"rev": K2B(294060576), "cost": K2B(223497885)},
    "ovs":   {"rev": K2B(129641258), "cost": K2B(88885412)},
}
for k, v in seg_fy25.items():
    v["gp"] = v["rev"] - v["cost"]
    v["gm"] = v["gp"] / v["rev"] * D("100")
tot_gp_fy25 = is_b["FY25"]["rev"] - is_b["FY25"]["cost"]
check_eq("FY25动力电池毛利率(%)", Q2(seg_fy25["power"]["gm"]), "23.84", "0.01")
check_eq("FY25储能电池毛利率(%)", Q2(seg_fy25["ess"]["gm"]), "26.71", "0.01")
check_eq("FY25境外毛利率(%)", Q2(seg_fy25["ovs"]["gm"]), "31.44", "0.01")
check_eq("FY25境内毛利率(%)", Q2(seg_fy25["dom"]["gm"]), "24.00", "0.01")
check_eq("FY25境外毛利占比(%)", Q2(seg_fy25["ovs"]["gp"] / tot_gp_fy25 * D("100")), "36.61", "0.02")

# 产能与单 Wh 粗算（2023AR / 2024AR / 2025AR / 2026H1）
cap_26h1, cip_cap_26h1, prod_26h1 = D("525"), D("764"), D("498")
check_eq("26H1产能利用率(%)", Q2(prod_26h1 / cap_26h1 * D("100")), "94.86", "0.01")
check_eq("26H1在建/现有半年产能倍数(×)", Q2(cip_cap_26h1 / cap_26h1), "1.46", "0.01")
check_eq("26H1在建/年化现有产能(%)", Q2(cip_cap_26h1 / (cap_26h1 * D("2")) * D("100")), "72.76", "0.02")

vol_fy23, vol_fy24, vol_fy25 = D("390"), D("475"), D("661")  # GWh
bat_rev_fy23 = D("2852.53") + D("599.01")
bat_rev_fy24 = D("2530.41") + D("572.90")
bat_rev_fy25 = seg_fy25["power"]["rev"] + seg_fy25["ess"]["rev"]
asp_fy23 = bat_rev_fy23 / vol_fy23 / D("10")   # 亿元/GWh = 10元/Wh -> 除以10得元/Wh
asp_fy24 = bat_rev_fy24 / vol_fy24 / D("10")
asp_fy25 = bat_rev_fy25 / vol_fy25 / D("10")
check_eq("FY23动储均价(元/Wh)", Q2(asp_fy23), "0.89", "0.01")
check_eq("FY24动储均价(元/Wh)", Q2(asp_fy24), "0.65", "0.01")
check_eq("FY25动储均价(元/Wh)", Q2(asp_fy25), "0.57", "0.01")

np_per_wh_fy23 = is_b["FY23"]["np_p"] / vol_fy23 / D("10")
np_per_wh_fy24 = is_b["FY24"]["np_p"] / vol_fy24 / D("10")
np_per_wh_fy25 = is_b["FY25"]["np_p"] / vol_fy25 / D("10")
check_eq("FY23综合单Wh归母净利(元/Wh)", Q3(np_per_wh_fy23), "0.113", "0.001")
check_eq("FY24综合单Wh归母净利(元/Wh)", Q3(np_per_wh_fy24), "0.107", "0.001")
check_eq("FY25综合单Wh归母净利(元/Wh)", Q3(np_per_wh_fy25), "0.109", "0.001")

# ==============================================================================
# 5. 四层净现金拆壳、千亿预计负债与应付浮存金（2026Q3 锚，亿元）
# ==============================================================================
bs_26q3 = {
    "cash": K2B(369813786),
    "cce": K2B(333397571),
    "trading_fa": K2B(62779978),
    "notes_rec": K2B(464250),
    "ar": K2B(112911650),
    "ar_fin": K2B(25783555),
    "prepay": K2B(26460002),
    "inv": K2B(144769537),
    "total_assets": K2B(1183173567),
    "st_debt": K2B(39897579),
    "notes_pay": K2B(152929878),
    "ap": K2B(180441683),
    "contract_liab": K2B(40668908),
    "one_yr_nc": K2B(16871100),
    "lt_debt": K2B(76354823),
    "bonds": K2B(52737747),
    "lease_liab": K2B(4064886),
    "provisions": K2B(104110971),
    "def_inc": K2B(27173538),
    "total_liab": K2B(759956800),
    "eq_parent": K2B(386880990),
    "mi_eq": K2B(36335776),
    "eq_total": K2B(423216766),
    "ltei": K2B(72840531),
    "fa": K2B(169381820), # 26H1 placeholder check: use 26Q3 exact? we didn't print 26Q3 p.6 bottom; mark separate
}
bs_25ye = {
    "cash": K2B(333512927),
    "cce": K2B(299929741),
    "trading_fa": K2B(58993528),
    "restricted_cash": K2B(18428631 + 461587),  # 188.90亿
    "ar": K2B(76403264),
    "ar_fin": K2B(43205292),
    "prepay": K2B(14282335),
    "inv": K2B(94526239),
    "st_debt": K2B(12935498),
    "one_yr_nc": K2B(22237540),
    "one_yr_lt_pay": K2B(55291),
    "lt_debt": K2B(78234935),
    "bonds": K2B(3443434),
    "lease_liab": K2B(2805081),
    "provisions": K2B(85324358),
    "notes_pay": K2B(103276999),
    "ap": K2B(160328962),
    "eq_parent": K2B(337107747),
    "mi_eq": K2B(33918577),
}
bs_26h1 = {
    "cash": K2B(372053275),
    "cce": K2B(340586216),
    "restricted_cash": K2B(8581399 + 753851),  # 93.35亿
    "overseas_cash": K2B(114222016),           # 1,142.22亿 (30.7%)
    "trading_fa": K2B(68158325),
    "one_yr_nc": K2B(22010724),
    "one_yr_lt_pay": K2B(27152),
    "st_debt": K2B(20885906),
    "lt_debt": K2B(74262746),
    "bonds": K2B(28512039),
    "lease_liab": K2B(3357630),
    "provisions": K2B(98607243),
    "prov_warranty": K2B(59131359),
    "prov_rebate": K2B(39327759),
    "prov_mine": K2B(148125),
    "parent_cash": K2B(215376839),
    "parent_trading_fa": K2B(33938367),
}

check_eq("26H1预计负债三项闭合", bs_26h1["prov_warranty"] + bs_26h1["prov_rebate"] + bs_26h1["prov_mine"], bs_26h1["provisions"], "0.0001")
check_eq("26H1质保占预计负债(%)", Q2(bs_26h1["prov_warranty"] / bs_26h1["provisions"] * D("100")), "59.97", "0.01")
check_eq("26H1返利占预计负债(%)", Q2(bs_26h1["prov_rebate"] / bs_26h1["provisions"] * D("100")), "39.88", "0.01")
check_eq("26H1境外存款占货币资金(%)", Q2(bs_26h1["overseas_cash"] / bs_26h1["cash"] * D("100")), "30.70", "0.01")
check_eq("26H1母公司货币资金占合并(%)", Q2(bs_26h1["parent_cash"] / bs_26h1["cash"] * D("100")), "57.89", "0.01")

# 纯金融有息债务（剥离 26H1 一年内到期非金融长期应付款 0.27 亿占比 0.12%，26Q3 沿用 26H1 近似剥离 0.27 亿）
debt_25ye = bs_25ye["st_debt"] + (bs_25ye["one_yr_nc"] - bs_25ye["one_yr_lt_pay"]) + bs_25ye["lt_debt"] + bs_25ye["bonds"] + bs_25ye["lease_liab"]
debt_26h1 = bs_26h1["st_debt"] + (bs_26h1["one_yr_nc"] - bs_26h1["one_yr_lt_pay"]) + bs_26h1["lt_debt"] + bs_26h1["bonds"] + bs_26h1["lease_liab"]
debt_26q3 = bs_26q3["st_debt"] + (bs_26q3["one_yr_nc"] - bs_26h1["one_yr_lt_pay"]) + bs_26q3["lt_debt"] + bs_26q3["bonds"] + bs_26q3["lease_liab"]

check_eq("25YE纯金融有息债(亿元)", Q2(debt_25ye), "1196.01", "0.02")
check_eq("26H1纯金融有息债(亿元)", Q2(debt_26h1), "1490.02", "0.02")
check_eq("26Q3纯金融有息债(亿元)", Q2(debt_26q3), "1898.99", "0.02")
check_eq("9M26纯金融有息债增量(亿元)", Q2(debt_26q3 - debt_25ye), "702.98", "0.02")
check_eq("26Q3负债率(%)", Q2(bs_26q3["total_liab"] / bs_26q3["total_assets"] * D("100")), "64.23", "0.01")

# 四层净现金拆壳（26Q3 锚，受限资金沿用 26H1 的 93.35 亿；返利占比沿用 26H1 的 39.88%）
broad_cash_26q3 = bs_26q3["cash"] + bs_26q3["trading_fa"]
avail_broad_cash_26q3 = broad_cash_26q3 - bs_26h1["restricted_cash"]
est_rebate_26q3 = bs_26q3["provisions"] * (bs_26h1["prov_rebate"] / bs_26h1["provisions"])

net_cash_t1 = bs_26q3["cash"] - debt_26q3                                   # Tier I 狭义货币资金 - 纯债
net_cash_t2 = avail_broad_cash_26q3 - debt_26q3                             # Tier II 可用广义现金 - 纯债
net_cash_t3a = net_cash_t2 - est_rebate_26q3                                # Tier IIIa 再扣估计返利刚性义务
net_cash_t3b = net_cash_t2 - bs_26q3["provisions"]                          # Tier IIIb 再扣全额预计负债

check_eq("26Q3广义现金(货币+理财, 亿元)", Q2(broad_cash_26q3), "4325.94", "0.02")
check_eq("26Q3可用广义现金(扣26H1受限, 亿元)", Q2(avail_broad_cash_26q3), "4232.59", "0.02")
check_eq("Tier I 狭义净现金(亿元)", Q2(net_cash_t1), "1799.15", "0.02")
check_eq("Tier II 可用广义净现金(亿元)", Q2(net_cash_t2), "2333.60", "0.02")
check_eq("Tier IIIa 扣返利后净现金(亿元)", Q2(net_cash_t3a), "1918.37", "0.05")
check_eq("Tier IIIb 扣全额预计负债净现金(亿元)", Q2(net_cash_t3b), "1292.49", "0.02")

# 应付票据+应付账款浮存金
ap_notes_25ye = bs_25ye["notes_pay"] + bs_25ye["ap"]
ap_notes_26q3 = bs_26q3["notes_pay"] + bs_26q3["ap"]
check_eq("26Q3应付票据+应付账款(亿元)", Q2(ap_notes_26q3), "3333.72", "0.02")
check_eq("9M26存货增量(亿元)", Q2(bs_26q3["inv"] - bs_25ye["inv"]), "502.43", "0.02")
check_eq("9M26应收账款增量(亿元)", Q2(bs_26q3["ar"] - bs_25ye["ar"]), "365.08", "0.02")
check_eq("9M26预付款项增量(亿元)", Q2(bs_26q3["prepay"] - bs_25ye["prepay"]), "121.78", "0.02")
check_eq("9M26应付票据+账款增量(亿元)", Q2(ap_notes_26q3 - ap_notes_25ye), "697.66", "0.02")

# 扣除 Tier II 净现金后的 A 股 Ex-Cash MV & 合并 EV（含账面少数股东权益 363.36 亿）
ex_cash_mv_a_t2 = mv_all_a - net_cash_t2
ev_a_t2 = ex_cash_mv_a_t2 + bs_26q3["mi_eq"]
ev_hybrid_t2 = mv_hybrid - net_cash_t2 + bs_26q3["mi_eq"]
ev_h_t2 = mv_all_h_cny - net_cash_t2 + bs_26q3["mi_eq"]
check_eq("全A扣Tier II净现金 Ex-Cash MV(亿)", Q2(ex_cash_mv_a_t2), "7331.80", "0.05")
check_eq("全A合并EV_T2(含MI, 亿)", Q2(ev_a_t2), "7695.16", "0.05")
check_eq("混合合并EV_T2(含MI, 亿)", Q2(ev_hybrid_t2), "7795.43", "0.05")
check_eq("全H合并EV_T2(含MI, 亿)", Q2(ev_h_t2), "9820.49", "0.05")
check_eq("Tier II净现金占全A市值(%)", Q2(net_cash_t2 / mv_all_a * D("100")), "24.14", "0.02")

# ==============================================================================
# 6. 现金流、26Q3 单季 OCF 塌方与 True FCFE 闭环（亿元）
# ==============================================================================
cf = {
    "FY23": {"ocf": K2B(92826124), "capex": K2B(33624897), "int_exp": K2B(3446516), "mi_div": K2B(469828), "fx_cce": K2B(2181447)},
    "FY24": {"ocf": K2B(96990345), "capex": K2B(31179943), "int_exp": K2B(3879076), "mi_div": K2B(496051), "fx_cce": K2B(-1596552)},
    "FY25": {"ocf": K2B(133219982), "capex": K2B(42344558), "int_exp": K2B(2734017), "mi_div": K2B(2302326), "fx_cce": K2B(-2664640)},
    "25H1": {"ocf": K2B(58687066), "capex": K2B(20212919), "int_exp": K2B(1557999), "mi_div": K2B(606327), "fx_cce": K2B(600381)},
    "9M25": {"ocf": K2B(80660430), "capex": K2B(30087780), "int_exp": K2B(2183477), "mi_div": K2B(1714326), "fx_cce": K2B(-621254)},
    "26Q1": {"ocf": K2B(33680852), "capex": K2B(12416302), "int_exp": K2B(693884), "mi_div": K2B(0), "fx_cce": K2B(0)},
    "26H1": {"ocf": K2B(60216851), "capex": K2B(25072772), "int_exp": K2B(1392225), "mi_div": K2B(2650683), "fx_cce": K2B(-6941546)},
    "9M26": {"ocf": K2B(61625487), "capex": K2B(42167472), "int_exp": K2B(2528779), "mi_div": K2B(2785920), "fx_cce": K2B(-5971785)},
}
# 简化 FCF & 代理 True FCFE（暂不含融资租赁本金偿付，26H1 披露融资租赁支付 2.03 亿）
for p, d in cf.items():
    d["fcf"] = d["ocf"] - d["capex"]
    d["true_fcfe_proxy"] = d["fcf"] - d["int_exp"] - d["mi_div"]

q25_3_ocf = cf["9M25"]["ocf"] - cf["25H1"]["ocf"]
q26_3_ocf = cf["9M26"]["ocf"] - cf["26H1"]["ocf"]
q25_3_capex = cf["9M25"]["capex"] - cf["25H1"]["capex"]
q26_3_capex = cf["9M26"]["capex"] - cf["26H1"]["capex"]

check_eq("25Q3单季OCF(亿元)", Q2(q25_3_ocf), "219.73", "0.01")
check_eq("26Q3单季OCF(亿元)", Q2(q26_3_ocf), "14.09", "0.01")
check_eq("26Q3单季OCF同比(%)", Q2((q26_3_ocf / q25_3_ocf - D("1")) * D("100")), "-93.59", "0.02")
check_eq("26Q3单季Capex(亿元)", Q2(q26_3_capex), "170.95", "0.01")
check_eq("26Q3单季简化FCF(亿元)", Q2(q26_3_ocf - q26_3_capex), "-156.86", "0.01")
check_eq("9M26 OCF同比(%)", Q2((cf["9M26"]["ocf"] / cf["9M25"]["ocf"] - D("1")) * D("100")), "-23.60", "0.01")
check_eq("9M26 Capex同比(%)", Q2((cf["9M26"]["capex"] / cf["9M25"]["capex"] - D("1")) * D("100")), "40.15", "0.02")

ttm_ocf = cf["FY25"]["ocf"] - cf["9M25"]["ocf"] + cf["9M26"]["ocf"]
ttm_capex = cf["FY25"]["capex"] - cf["9M25"]["capex"] + cf["9M26"]["capex"]
ttm_fcf = ttm_ocf - ttm_capex
ttm_true_fcfe = ttm_fcf - ttm["int_exp"] - (cf["FY25"]["mi_div"] - cf["9M25"]["mi_div"] + cf["9M26"]["mi_div"])
check_eq("TTM OCF(亿元)", Q2(ttm_ocf), "1141.85", "0.02")
check_eq("TTM Capex(亿元)", Q2(ttm_capex), "544.24", "0.02")
check_eq("TTM 简化FCF(亿元)", Q2(ttm_fcf), "597.61", "0.02")
check_eq("FY25 True FCFE代理(亿元)", Q2(cf["FY25"]["true_fcfe_proxy"]), "858.39", "0.02")
check_eq("TTM True FCFE代理(亿元)", Q2(ttm_true_fcfe), "533.07", "0.05")
check_eq("9M26 简化FCF(亿元)", Q2(cf["9M26"]["fcf"]), "194.58", "0.02")
check_eq("9M26 发行债券收到现金(亿元)", Q2(K2B(49984680)), "499.85", "0.01")
check_eq("9M26 吸收投资收到现金(亿元)", Q2(K2B(37103246)), "371.03", "0.01")
check_eq("9M26 汇兑对CCE影响(亿元)", Q2(cf["9M26"]["fx_cce"]), "-59.72", "0.01")

# 法定 D&A 与 EBITDA（FY24, FY25, 26H1 年化）
da_fy24 = K2B(22437872 + 239273 + 470401 + 1790382)
da_fy25 = K2B(24322780 + 337367 + 512000 + 1764508)
da_26h1 = K2B(14282273 + 276258 + 258901 + 1021822)
ebitda_fy24 = is_b["FY24"]["pbt"] + is_b["FY24"]["int_exp"] + da_fy24
ebitda_fy25 = is_b["FY25"]["pbt"] + is_b["FY25"]["int_exp"] + da_fy25
ebitda_26h1_ann = (is_b["26H1"]["pbt"] + is_b["26H1"]["int_exp"] + da_26h1) * D("2")
check_eq("FY25 D&A合计(亿元)", Q2(da_fy25), "269.37", "0.02")
check_eq("26H1 D&A合计(亿元)", Q2(da_26h1), "158.39", "0.02")
check_eq("FY25 EBITDA(亿元)", Q2(ebitda_fy25), "1191.97", "0.05")
check_eq("26H1年化EBITDA(亿元)", Q2(ebitda_26h1_ann), "1459.96", "0.05")

# ==============================================================================
# 7. 估值倍数与港股通 20% 红利税剪刀差（A 倒挂折价 -18.03%）
# ==============================================================================
bvps = bs_26q3["eq_parent"] * D("1e8") / sh_eff_end  # 按剔库存有效股本口径
bvps_tot = bs_26q3["eq_parent"] * D("1e8") / sh_total_end
check_eq("26Q3 BVPS(剔库存, 元/股)", Q2(bvps), "84.49", "0.02")
check_eq("26Q3 BVPS(总股本, 元/股)", Q2(bvps_tot), "83.61", "0.02")

pe_a_ttm = mv_all_a / ttm["np_p"]
pe_h_ttm = mv_all_h_cny / ttm["np_p"]
pe_a_k_ttm = mv_all_a / ttm["np_k"]
pe_h_k_ttm = mv_all_h_cny / ttm["np_k"]
pe_a_fy25 = mv_all_a / is_b["FY25"]["np_p"]
pe_h_fy25 = mv_all_h_cny / is_b["FY25"]["np_p"]
pe_a_ann = mv_all_a / ann_9m26["np_p"]
pe_h_ann = mv_all_h_cny / ann_9m26["np_p"]
pb_a = mv_all_a / bs_26q3["eq_parent"]
pb_h = mv_all_h_cny / bs_26q3["eq_parent"]

ex_cash_pe_a = ex_cash_mv_a_t2 / ttm["np_p"]
ev_ebitda_a_fy25 = ev_a_t2 / ebitda_fy25
ev_ebitda_a_26h1ann = ev_a_t2 / ebitda_26h1_ann
ev_ebitda_h_26h1ann = ev_h_t2 / ebitda_26h1_ann

check_eq("A股TTM PE(×)", Q2(pe_a_ttm), "11.02", "0.02")
check_eq("H股TTM PE(×)", Q2(pe_h_ttm), "13.44", "0.02")
check_eq("A股TTM扣非PE(×)", Q2(pe_a_k_ttm), "12.27", "0.02")
check_eq("H股TTM扣非PE(×)", Q2(pe_h_k_ttm), "14.97", "0.02")
check_eq("A股26Q3 PB(×, 总股本)", Q2(pb_a), "2.50", "0.01")
check_eq("H股26Q3 PB(×, 总股本)", Q2(pb_h), "3.05", "0.01")
check_eq("A股Ex-Cash TTM PE(×, Tier II)", Q2(ex_cash_pe_a), "8.36", "0.02")
check_eq("A股EV_T2 / 26H1年化EBITDA(×)", Q2(ev_ebitda_a_26h1ann), "5.27", "0.02")
check_eq("H股EV_T2 / 26H1年化EBITDA(×)", Q2(ev_ebitda_h_26h1ann), "6.73", "0.02")
check_eq("A股FY25 True FCFE Yield(%)", Q2(cf["FY25"]["true_fcfe_proxy"] / mv_all_a * D("100")), "8.88", "0.02")
check_eq("A股TTM True FCFE Yield(%)", Q2(ttm_true_fcfe / mv_all_a * D("100")), "5.52", "0.02")
check_eq("H股TTM True FCFE Yield(%)", Q2(ttm_true_fcfe / mv_all_h_cny * D("100")), "4.52", "0.02")

# 股息率（TTM DPS = 2025末期+特别 6.957 + 2026中期 1.411 = 8.368 元；FY25 归属全年 = 1.007 + 6.957 = 7.964 元）
dps_fy25 = D("1.007") + D("6.957")
dps_ttm = D("6.957") + D("1.411")
check_eq("FY25归属DPS(元/股)", Q3(dps_fy25), "7.964", "0")
check_eq("TTM实派DPS(元/股)", Q3(dps_ttm), "8.368", "0")

dy_a_ttm = dps_ttm / a_close * D("100")
dy_h_ttm_gross = dps_ttm / h_close_cny * D("100")
dy_h_ttm_10 = dy_h_ttm_gross * D("0.9")
dy_h_ttm_20 = dy_h_ttm_gross * D("0.8")
check_eq("A股TTM股息率(免税, %)", Q2(dy_a_ttm), "4.01", "0.01")
check_eq("H股TTM股息率(税前, %)", Q2(dy_h_ttm_gross), "3.28", "0.01")
check_eq("H股TTM股息率(10%税, %)", Q2(dy_h_ttm_10), "2.96", "0.01")
check_eq("H股TTM股息率(港股通20%税, %)", Q2(dy_h_ttm_20), "2.63", "0.01")
check_eq("A相对港股通H税后息差(bps)", Q2((dy_a_ttm - dy_h_ttm_20) * D("100")), "137.90", "0.5")

# ==============================================================================
# 8. 跨市场同业 2026-12-28 折人民币市值初筛表
# ==============================================================================
peer_table = []
for p in mkt["peers"]:
    mv_orig = D(p["qt_mv_100m"]) if p["qt_mv_100m"] else None
    if p["currency"] == "CNY" and mv_orig:
        mv_cny = mv_orig
    elif p["currency"] == "HKD" and mv_orig:
        mv_cny = mv_orig * fx_hkd_cny
    elif p["currency"] == "USD" and mv_orig:
        mv_cny = mv_orig * fx_usd_cny
    else:
        mv_cny = None
    peer_table.append({
        "symbol": p["symbol"],
        "name": p["name"],
        "market": p["market"],
        "currency": p["currency"],
        "close_1228": p["close_1228"],
        "qt_mv_orig_100m": str(Q2(mv_orig)) if mv_orig else None,
        "mv_cny_100m_ref": str(Q2(mv_cny)) if mv_cny else None,
        "qt_pe_ttm": p["qt_pe_ttm"],
        "qt_pb": p["qt_pb"],
        "role": p["role"],
    })

check_true("同业表数量=17", len(peer_table) == 17, len(peer_table))

# ==============================================================================
# 9. 两大 4×4 条件敏感性矩阵（不设目标价、不赋主观概率）
# ==============================================================================
# 矩阵 A：2027E 电池总销量 (GWh) × 综合单 Wh 归母净利 (元/Wh)
# 注：1 GWh * 1 元/Wh = 10 亿元！
vols_gwh = [D("700"), D("900"), D("1100"), D("1300")]
np_whs = [D("0.06"), D("0.08"), D("0.10"), D("0.12")]
matrix_a = []
for v in vols_gwh:
    row = {"volume_gwh": str(v), "cells": []}
    for u in np_whs:
        np_p = v * u * D("10")  # 亿元
        pe_a = mv_all_a / np_p
        pe_h = mv_all_h_cny / np_p
        roe = np_p / bs_26q3["eq_parent"] * D("100")
        row["cells"].append({
            "np_per_wh": str(u),
            "np_p_100m": str(Q2(np_p)),
            "pe_a": str(Q2(pe_a)),
            "pe_h": str(Q2(pe_h)),
            "roe_pct": str(Q2(roe)),
        })
    matrix_a.append(row)

# 锚点校验：900 GWh × 0.10 元/Wh = 900 亿元 -> A股 PE = 10.74×
check_eq("矩阵A基准格(900GWh×0.10)=900亿", matrix_a[1]["cells"][2]["np_p_100m"], "900.00", "0.01")

# 矩阵 B：稳态合并 OCF × 年度现金 Capex（扣除费用化利息 35 亿 + 少数股东股利 30 亿 + 租赁 5 亿 = 70 亿）
# 对照基准 50% 分红（按 877 亿 TTM 归母 -> 438.5 亿）与剩余可覆盖 200-400 亿注销回购弹性
ocfs = [D("800"), D("1100"), D("1400"), D("1700")]
capexs = [D("400"), D("600"), D("800"), D("1000")]
fixed_leak = D("70")
div_50_ref = D("438.5")
matrix_b = []
for o in ocfs:
    row = {"ocf_100m": str(o), "cells": []}
    for c in capexs:
        true_fcfe = o - c - fixed_leak
        fcfe_yield_a = true_fcfe / mv_all_a * D("100")
        surplus_after_div = true_fcfe - div_50_ref
        row["cells"].append({
            "capex_100m": str(c),
            "true_fcfe_100m": str(Q2(true_fcfe)),
            "fcfe_yield_a_pct": str(Q2(fcfe_yield_a)),
            "surplus_after_50pct_div_100m": str(Q2(surplus_after_div)),
        })
    matrix_b.append(row)

check_eq("矩阵B(1400,600)True FCFE=730亿", matrix_b[2]["cells"][1]["true_fcfe_100m"], "730.00", "0.01")
check_eq("矩阵B(1100,800)True FCFE=230亿", matrix_b[1]["cells"][2]["true_fcfe_100m"], "230.00", "0.01")

# 汇总检查
passed = sum(1 for c in checks if c["ok"])
failed = sum(1 for c in checks if not c["ok"])

result = {
    "company": "宁德时代新能源科技股份有限公司",
    "tickers": ["300750.SZ", "03750.HK"],
    "benchmark_date": "2026-12-28",
    "summary": {"total_checks": len(checks), "passed": passed, "failed": failed},
    "market_and_fx": {
        "a_close_cny": str(a_close),
        "h_close_hkd": str(h_close_hkd),
        "fx_hkd_cny": str(fx_hkd_cny),
        "fx_usd_cny": str(fx_usd_cny),
        "fx_eur_cny": str(fx_eur_cny),
        "h_close_cny": str(Q4(h_close_cny)),
        "ah_premium_pct": str(Q2(ah_premium_pct)),
        "h_over_a_pct": str(Q2(h_over_a_pct)),
        "a_52w_low": str(a_52w_low),
        "a_52w_high": str(a_52w_high),
        "a_dd_pct": str(Q2(a_dd)),
        "a_rb_pct": str(Q2(a_rb)),
        "h_52w_low": str(h_52w_low),
        "h_52w_high": str(h_52w_high),
        "h_dd_pct": str(Q2(h_dd)),
        "h_rb_pct": str(Q2(h_rb)),
    },
    "shares_and_mv": {
        "sh_a_end": str(sh_a_end),
        "sh_h_end": str(sh_h_end),
        "sh_total_end": str(sh_total_end),
        "treasury_261223": str(treasury_261223),
        "esop_pool_rem": str(esop_pool_end),
        "cancel_pool_implied_1223": str(cancel_pool_implied_1223),
        "sh_eff_end": str(sh_eff_end),
        "xr_post_donation": str(xr_post),
        "mv_all_a_100m": str(Q2(mv_all_a)),
        "mv_hybrid_100m": str(Q2(mv_hybrid)),
        "mv_all_h_cny_100m": str(Q2(mv_all_h_cny)),
        "mv_all_h_hkd_100m": str(Q2(mv_all_h_hkd)),
        "mv_all_a_eff_100m": str(Q2(mv_all_a_eff)),
        "mv_hybrid_eff_100m": str(Q2(mv_hybrid_eff)),
        "hk_ipo_net_hkd_m": str(hk_ipo_net_hkd),
        "hk_placing_net_hkd_m": str(hk_placing_net_hkd),
    },
    "income_statement_100m": {
        k: {sk: str(Q2(sv)) for sk, sv in v.items()}
        for k, v in {
            "FY23": is_b["FY23"], "FY24": is_b["FY24"], "FY25": is_b["FY25"],
            "25H1": is_b["25H1"], "9M25": is_b["9M25"],
            "25Q3": q25_3, "25Q4": q25_4,
            "26Q1": is_b["26Q1"], "26Q2": q26_2, "26H1": is_b["26H1"],
            "26Q3": q26_3, "9M26": is_b["9M26"], "TTM": ttm,
        }.items()
    },
    "balance_sheet_tiers_100m": {
        "debt_25ye": str(Q2(debt_25ye)),
        "debt_26h1": str(Q2(debt_26h1)),
        "debt_26q3": str(Q2(debt_26q3)),
        "broad_cash_26q3": str(Q2(broad_cash_26q3)),
        "avail_broad_cash_26q3": str(Q2(avail_broad_cash_26q3)),
        "net_cash_t1": str(Q2(net_cash_t1)),
        "net_cash_t2": str(Q2(net_cash_t2)),
        "net_cash_t3a": str(Q2(net_cash_t3a)),
        "net_cash_t3b": str(Q2(net_cash_t3b)),
        "ex_cash_mv_a_t2": str(Q2(ex_cash_mv_a_t2)),
        "ev_a_t2": str(Q2(ev_a_t2)),
        "ev_hybrid_t2": str(Q2(ev_hybrid_t2)),
        "ev_h_t2": str(Q2(ev_h_t2)),
    },
    "cashflow_100m": {
        "FY23": {k: str(Q2(v)) for k, v in cf["FY23"].items()},
        "FY24": {k: str(Q2(v)) for k, v in cf["FY24"].items()},
        "FY25": {k: str(Q2(v)) for k, v in cf["FY25"].items()},
        "26H1": {k: str(Q2(v)) for k, v in cf["26H1"].items()},
        "9M26": {k: str(Q2(v)) for k, v in cf["9M26"].items()},
        "25Q3_ocf": str(Q2(q25_3_ocf)),
        "26Q3_ocf": str(Q2(q26_3_ocf)),
        "26Q3_capex": str(Q2(q26_3_capex)),
        "ttm_ocf": str(Q2(ttm_ocf)),
        "ttm_capex": str(Q2(ttm_capex)),
        "ttm_fcf": str(Q2(ttm_fcf)),
        "ttm_true_fcfe_proxy": str(Q2(ttm_true_fcfe)),
        "ebitda_fy25": str(Q2(ebitda_fy25)),
        "ebitda_26h1_ann": str(Q2(ebitda_26h1_ann)),
    },
    "valuation": {
        "bvps_eff": str(Q2(bvps)),
        "bvps_tot": str(Q2(bvps_tot)),
        "pe_a_ttm": str(Q2(pe_a_ttm)),
        "pe_h_ttm": str(Q2(pe_h_ttm)),
        "pe_a_k_ttm": str(Q2(pe_a_k_ttm)),
        "pe_h_k_ttm": str(Q2(pe_h_k_ttm)),
        "pe_a_fy25": str(Q2(pe_a_fy25)),
        "pe_h_fy25": str(Q2(pe_h_fy25)),
        "pe_a_ann_9m26": str(Q2(pe_a_ann)),
        "pe_h_ann_9m26": str(Q2(pe_h_ann)),
        "pb_a": str(Q2(pb_a)),
        "pb_h": str(Q2(pb_h)),
        "ex_cash_pe_a_t2": str(Q2(ex_cash_pe_a)),
        "ev_ebitda_a_fy25": str(Q2(ev_ebitda_a_fy25)),
        "ev_ebitda_a_26h1ann": str(Q2(ev_ebitda_a_26h1ann)),
        "ev_ebitda_h_26h1ann": str(Q2(ev_ebitda_h_26h1ann)),
        "dps_fy25": str(Q3(dps_fy25)),
        "dps_ttm": str(Q3(dps_ttm)),
        "dy_a_ttm_pct": str(Q2(dy_a_ttm)),
        "dy_h_ttm_gross_pct": str(Q2(dy_h_ttm_gross)),
        "dy_h_ttm_10_pct": str(Q2(dy_h_ttm_10)),
        "dy_h_ttm_20_pct": str(Q2(dy_h_ttm_20)),
        "a_minus_h20_bps": str(Q2((dy_a_ttm - dy_h_ttm_20) * D("100"))),
    },
    "peers": peer_table,
    "matrix_a_vol_x_npwh": matrix_a,
    "matrix_b_ocf_x_capex": matrix_b,
    "checks": checks,
}

out_path = os.path.join(os.path.dirname(__file__), "宁德时代_立项复算_20261229.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"Summary: {passed}/{len(checks)} checks passed, {failed} failed.")
if failed > 0:
    for c in checks:
        if not c["ok"]:
            print("FAIL:", c)
    raise SystemExit(1)
print("Saved:", out_path)
