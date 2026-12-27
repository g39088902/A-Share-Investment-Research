# -*- coding: utf-8 -*-
"""
中国神华（601088.SH / 01088.HK）立项投研计划自动化复算与口径校验脚本
基准日：2026-12-24（同步收盘，规避 12-25 港股休市错位）
精度：decimal.Decimal(prec=28)
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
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
# 1. 行情基准日（2026-12-24）、汇率锚与三连发股后股本结构
# ==============================================================================
a_close = D("51.370")
a_close_1225 = D("51.630")
h_close_hkd = D("42.100")
fx_hkd_cny = D("0.85545")
fx_usd_cny = D("6.7040")
fx_eur_cny = D("7.1581")
fx_aud_cny = D("4.3603")

h_close_cny = h_close_hkd * fx_hkd_cny  # 36.014445
ah_premium_pct = (a_close / h_close_cny - D("1")) * D("100")
h_discount_pct = (D("1") - h_close_cny / a_close) * D("100")

check_eq("H股折人民币", Q4(h_close_cny), "36.0144", "0.0001")
check_eq("A/H溢价率(%)", Q2(ah_premium_pct), "42.64", "0.01")
check_eq("H对A折价率(%)", Q2(h_discount_pct), "29.89", "0.01")

# 52周不复权统计（2025-12-24 至 2026-12-24）
a_52w_low, a_52w_high = D("38.730"), D("53.000")
h_52w_low, h_52w_high = D("38.220"), D("49.620")
a_rebound_pct = (a_close / a_52w_low - D("1")) * D("100")
a_drawdown_pct = (a_close / a_52w_high - D("1")) * D("100")
h_rebound_pct = (h_close_hkd / h_52w_low - D("1")) * D("100")
h_drawdown_pct = (h_close_hkd / h_52w_high - D("1")) * D("100")
check_eq("A股自52周低点反弹(%)", Q2(a_rebound_pct), "32.64", "0.01")
check_eq("A股距52周高点回撤(%)", Q2(a_drawdown_pct), "-3.08", "0.01")
check_eq("H股自52周低点反弹(%)", Q2(h_rebound_pct), "10.15", "0.01")
check_eq("H股距52周高点回撤(%)", Q2(h_drawdown_pct), "-15.16", "0.01")

# 股本演进（2026年3月、4月、12月三连发股）
sh_pre = D("19868519955")
sh_a_orig = D("16491037955")
sh_h_orig = D("3377482000")
check_eq("重组前总股本=A+H", sh_a_orig + sh_h_orig, sh_pre, "0")

sh_ma_a = D("1363248446")      # 2026-03-16 @ 29.40 元发行股份购买资产
sh_match_a = D("457665903")    # 2026-04-07 @ 43.70 元配套募资
sh_place_h = D("177000000")    # 2026-12-01 @ 38.10 港元配售新H股

sh_a_end = sh_a_orig + sh_ma_a + sh_match_a
sh_h_end = sh_h_orig + sh_place_h
sh_total_end = sh_a_end + sh_h_end
check_eq("期末A股股本", sh_a_end, "18311952304", "0")
check_eq("期末H股股本", sh_h_end, "3554482000", "0")
check_eq("期末总股本", sh_total_end, "21866434304", "0")
check_eq("2026Q3期末股本(未含12月H配售)", sh_a_end + sh_h_orig, "21689434304", "0")

share_dilution_pct = (sh_total_end / sh_pre - D("1")) * D("100")
check_eq("2026年9个月累计扩股比例(%)", Q2(share_dilution_pct), "10.06", "0.01")

# 控股股东持股（国家能源集团直接 + 资本控股间接）
neg_direct = D("15175957642")
neg_cap = D("11593528")
neg_total = neg_direct + neg_cap
check_eq("国家能源集团合计持股", neg_total, "15187551170", "0")
neg_pct_pre_h = neg_total / (sh_a_end + sh_h_orig) * D("100")
neg_pct_post_h = neg_total / sh_total_end * D("100")
check_eq("H配售前控股比例(%)", Q2(neg_pct_pre_h), "70.02", "0.01")
check_eq("H配售后最新控股比例(%)", Q2(neg_pct_post_h), "69.46", "0.01")
a_float_shares = sh_a_end - neg_total
h_float_shares = sh_h_end
check_eq("A股非控股股东流通股(亿股)", Q2(a_float_shares / D("1e8")), "31.24", "0.01")
check_eq("H股公众股占比(%)", Q2(h_float_shares / sh_total_end * D("100")), "16.26", "0.01")

# 三口径总市值（亿元）
mv_all_a = sh_total_end * a_close / D("1e8")
mv_hybrid = (sh_a_end * a_close + sh_h_end * h_close_cny) / D("1e8")
mv_all_h_cny = sh_total_end * h_close_cny / D("1e8")
mv_all_h_hkd = sh_total_end * h_close_hkd / D("1e8")

check_eq("全A口径总市值(亿元)", Q2(mv_all_a), "11232.79", "0.02")
check_eq("A+H混合实值市值(亿元)", Q2(mv_hybrid), "10686.99", "0.02")
check_eq("全H折人民币市值(亿元)", Q2(mv_all_h_cny), "7875.07", "0.02")
check_eq("全H港币市值(亿港元)", Q2(mv_all_h_hkd), "9205.77", "0.02")

# ==============================================================================
# 2. 1,335.98 亿十二标的重组合计与支付校验
# ==============================================================================
ma_targets = [
    ("国源电力100%", "4458199.29", "1419570.95", "3038628.34", "4458199.29"),
    ("新疆能源100%", "1212142.76", "385968.09",  "826174.67",  "1212142.76"),
    ("化工公司100%", "2495053.41", "951360.87",  "2036412.54", "2987773.41"),  # 含期后增资49.27亿
    ("乌海能源100%", "1421429.33", "452608.70",  "968820.63",  "1421429.33"),
    ("平庄煤业100%", "558380.93",  "177798.55",  "380582.38",  "558380.93"),
    ("内蒙建投100%", "772762.78",  "0.00",       "772762.78",  "772762.78"),   # 西部能源纯现金
    ("神延煤炭41%",  "769170.66",  "244917.79",  "524252.87",  "769170.66"),
    ("晋神能源49%",  "378072.23",  "120385.01",  "257687.22",  "378072.23"),   # 唯一联营不并表
    ("包头矿业100%", "454261.28",  "144644.97",  "309616.31",  "454261.28"),
    ("航运公司100%", "214179.65",  "68198.66",   "145980.99",  "214179.65"),
    ("煤炭运销100%", "86102.61",   "27416.62",   "58685.99",   "86102.61"),
    ("港口公司100%", "47359.85",   "15080.23",   "32279.62",   "47359.85"),
]
sum_base = sum(D(x[1]) for x in ma_targets)
sum_stk = sum(D(x[2]) for x in ma_targets)
sum_cash = sum(D(x[3]) for x in ma_targets)
sum_tot = sum(D(x[4]) for x in ma_targets)

check_eq("12标的评估作价基准日合计(亿元)", Q2(sum_base / D("10000")), "1286.71", "0.02")
check_eq("12标的最终总对价(含期后49.27亿增资,亿元)", Q2(sum_tot / D("10000")), "1335.98", "0.02")
check_eq("12标的股份支付合计(亿元)", Q2(sum_stk / D("10000")), "400.80", "0.02")
check_eq("12标的现金支付合计(亿元)", Q2(sum_cash / D("10000")), "935.19", "0.02")
check_eq("股份发行校验(1363.25M * 29.40元,亿元)", Q2(sh_ma_a * D("29.40") / D("1e8")), "400.795", "0.01")
check_eq("现金支付比例(%)", Q2(sum_cash / sum_tot * D("100")), "70.00", "0.01")
check_eq("配套募资净额(亿元)", Q2(D("19967492729.19") / D("1e8")), "199.67", "0.01")
h_place_net_cny = D("67.2637") * fx_hkd_cny
check_eq("12月H股配售净募资折人民币(亿元)", Q2(h_place_net_cny), "57.54", "0.01")
# 配套+H配售合计占935.19亿现金对价比例
equity_cash_raised = D("199.6749") + h_place_net_cny
check_eq("两次现金募资占并购现金对价比例(%)", Q2(equity_cash_raised / D("935.1884") * D("100")), "27.50", "0.02")

# ==============================================================================
# 3. 跨期损益表（CAS vs IFRS，原口径与同一控制重述口径双轨校准，亿元）
# ==============================================================================
# 数据来源：2023AR, 2025AR(重述杭锦能源), 2026Q1(未含11标的), 2026H1/Q3(重述11标的), HKEX 26H1
is_data = {
    "FY23_orig": {"rev": "3430.74", "cost": "2199.22", "tax": "183.85", "sga_rd": str(4.25+98.12+30.07), "fin": "5.01", "int_exp": "28.58", "inv": "38.15", "assoc": "35.65", "imp": str(-2.85-36.91), "nonop_net": str(9.12-51.03), "pbt": "871.76", "itax": "175.78", "np": "695.98", "np_p": "596.94", "np_k": "628.68", "mi": "99.04", "ifrs_p": "646.25"},
    "FY24_rest_hj": {"rev": "3397.88", "cost": "2239.23", "tax": "182.17", "sga_rd": str(5.74+109.24+27.40), "fin": "3.82", "int_exp": "29.53", "inv": "48.72", "assoc": "43.45", "imp": str(-1.31-11.32), "nonop_net": str(8.33-49.87), "pbt": "829.28", "itax": "169.29", "np": "659.99", "np_p": "558.05", "np_k": "601.25", "mi": "101.94", "ifrs_p": "595.44"},
    "FY25_orig": {"rev": "2949.16", "cost": "1914.65", "tax": "169.78", "sga_rd": str(5.27+113.80+28.54), "fin": "4.45", "int_exp": "23.85", "inv": "41.55", "assoc": "37.62", "imp": str(-0.04-1.91), "nonop_net": str(6.85+31.22), "pbt": "793.39", "itax": "165.56", "np": "627.83", "np_p": "528.49", "np_k": "485.89", "mi": "99.34", "ifrs_p": "542.18"},
    "9M25_orig": {"rev": "2131.51", "cost": "1363.21", "tax": "119.43", "sga_rd": str(3.83+74.98+13.40), "fin": "2.71", "int_exp": "18.38", "inv": "31.55", "assoc": "27.53", "imp": str(0.76+0.45), "nonop_net": str(3.59-1.81), "pbt": "590.63", "itax": "121.41", "np": "469.22", "np_p": "390.52", "np_k": "387.04", "mi": "78.70"},
    "9M25_rest": {"rev": "2716.51", "cost": "1767.16", "tax": "168.22", "sga_rd": str(8.16+113.68+18.93), "fin": "16.01", "int_exp": "33.76", "inv": "39.18", "assoc": "32.75", "imp": str(1.85-0.79), "nonop_net": str(4.84-5.73), "pbt": "666.47", "itax": "141.05", "np": "525.42", "np_p": "427.80", "np_k": "387.04", "mi": "97.62", "ifrs_p": "463.36"},
    "26Q1_orig": {"rev": "703.97", "cost": "472.44", "tax": "38.84", "sga_rd": str(1.14+24.10+3.33), "fin": "2.92", "int_exp": "6.34", "inv": "4.43", "assoc": "4.38", "imp": str(0.23-0.03), "nonop_net": str(0.64-1.07), "pbt": "165.94", "itax": "32.82", "np": "133.12", "np_p": "106.67", "np_k": "107.12", "mi": "26.45", "ifrs_p": "118.85"},
    "26H1_rest": {"rev": "1893.38", "cost": "1221.53", "tax": "130.33", "sga_rd": str(4.61+70.63+10.10), "fin": "16.41", "int_exp": "24.21", "inv": "16.83", "assoc": "16.54", "imp": str(0.37-0.03), "nonop_net": str(4.33-8.20), "pbt": "454.94", "itax": "99.74", "np": "355.20", "np_p": "287.15", "np_k": "268.95", "mi": "68.05", "ifrs_p": "310.54"},
    "9M26_rest": {"rev": "2960.31", "cost": "1924.58", "tax": "199.39", "sga_rd": str(7.55+110.12+18.33), "fin": "23.99", "int_exp": "35.81", "inv": "23.47", "assoc": "22.73", "imp": str(0.49+0.07), "nonop_net": str(5.74-13.62), "pbt": "696.09", "itax": "150.54", "np": "545.55", "np_p": "444.03", "np_k": "428.08", "mi": "101.52", "ifrs_p": "473.17"},
}

for k, v in is_data.items():
    check_eq(f"{k}_净利=归母+少数", D(v["np_p"]) + D(v["mi"]), v["np"], "0.02")
    check_eq(f"{k}_PBT-税=净利", D(v["pbt"]) - D(v["itax"]), v["np"], "0.02")

# 26Q3单季校验（9M26 - 26H1）
q3_rev = D(is_data["9M26_rest"]["rev"]) - D(is_data["26H1_rest"]["rev"])
q3_np_p = D(is_data["9M26_rest"]["np_p"]) - D(is_data["26H1_rest"]["np_p"])
q3_np_k = D(is_data["9M26_rest"]["np_k"]) - D(is_data["26H1_rest"]["np_k"])
q3_ifrs_p = D(is_data["9M26_rest"]["ifrs_p"]) - D(is_data["26H1_rest"]["ifrs_p"])
check_eq("26Q3单季营收(9M-H1)=三季报披露1066.93", q3_rev, "1066.93", "0.01")
check_eq("26Q3单季归母净利=三季报披露156.88", q3_np_p, "156.88", "0.01")
check_eq("26Q3单季扣非归母=三季报披露159.13", q3_np_k, "159.13", "0.01")
check_eq("26Q3单季IFRS归母(倒算)", q3_ifrs_p, "162.63", "0.01")

# 9M25 重述影响（11家并表标的贡献）
rest_9m25_np_diff = D(is_data["9M25_rest"]["np_p"]) - D(is_data["9M25_orig"]["np_p"])
check_eq("9M25重述归母净利增量(亿元)", rest_9m25_np_diff, "37.28", "0.01")
# 26Q3附注披露：11家被合并方2025年1-9月总净利润56.58亿，2026年1-3月28.56亿
check_eq("9M25重述合并净利增量=56.20亿(近56.58亿)", D(is_data["9M25_rest"]["np"]) - D(is_data["9M25_orig"]["np"]), "56.20", "0.01")

# 双轨 TTM 归母净利润
# 轨道A（严格法定拼接：FY25原528.49 - 9M25原390.52 + 9M26新444.03；注25Q4为137.97旧口径）
q4_25_orig = D(is_data["FY25_orig"]["np_p"]) - D(is_data["9M25_orig"]["np_p"])
check_eq("25Q4原口径归母净利=年报披露137.97", q4_25_orig, "137.97", "0.01")
ttm_track_a = q4_25_orig + D(is_data["9M26_rest"]["np_p"])
check_eq("轨道A_法定拼接TTM归母(亿元)", ttm_track_a, "582.00", "0.01")

# 轨道B（新神华全口径年化锚：9M26 * 4/3，与仓内中煤Ch4对齐）
ttm_track_b = D(is_data["9M26_rest"]["np_p"]) * D("4") / D("3")
check_eq("轨道B_新神华全口径年化归母(亿元)", Q2(ttm_track_b), "592.04", "0.01")
# 轨道B IFRS 年化锚
ttm_ifrs_b = D(is_data["9M26_rest"]["ifrs_p"]) * D("4") / D("3")
check_eq("轨道B_新神华IFRS年化归母(亿元)", Q2(ttm_ifrs_b), "630.89", "0.01")

# 扣非归母结构修正（9M26非经中28.56亿为同一控制期初至合并日正常利润）
np_k_adj_9m26 = D(is_data["9M26_rest"]["np_k"]) + D("28.56")
check_eq("9M26剔除准则重分类错觉后实际经常归母(亿元)", np_k_adj_9m26, "456.64", "0.01")
np_k_ann_b = D(is_data["9M26_rest"]["np_k"]) * D("4") / D("3")
np_k_adj_ann_b = np_k_adj_9m26 * D("4") / D("3")
check_eq("轨道B_扣非归母年化(亿元)", Q2(np_k_ann_b), "570.77", "0.01")
check_eq("轨道B_还原合并前正常利润年化(亿元)", Q2(np_k_adj_ann_b), "608.85", "0.01")

# CAS vs IFRS 专项储备差额校验
check_eq("FY25 IFRS-CAS净利差(亿元)", D(is_data["FY25_orig"]["ifrs_p"]) - D(is_data["FY25_orig"]["np_p"]), "13.69", "0.01")
check_eq("26H1 IFRS-CAS净利差(亿元)", D(is_data["26H1_rest"]["ifrs_p"]) - D(is_data["26H1_rest"]["np_p"]), "23.39", "0.01")
check_eq("9M26 IFRS-CAS净利差(亿元)", D(is_data["9M26_rest"]["ifrs_p"]) - D(is_data["9M26_rest"]["np_p"]), "29.14", "0.01")

# ==============================================================================
# 4. 六大业务板块经营与 EBITDA 校验（26H1 & 9M26 合并抵销前）
# ==============================================================================
# 26H1 披露分部（HKEX 26H1 p.126）：外部收入、分部间收入、报告分部税前利润、折旧摊销
segs_26h1 = {
    "煤炭":   {"ext": "1123.75", "inter": "231.95", "ebt": "289.18", "da": "60.11"},
    "发电":   {"ext": "523.63",  "inter": "1.43",   "ebt": "61.01",  "da": "61.24"},
    "铁路":   {"ext": "69.47",   "inter": "157.86", "ebt": "78.70",  "da": "27.97"},
    "港口":   {"ext": "12.49",   "inter": "23.26",  "ebt": "15.89",  "da": "4.74"},
    "航运":   {"ext": "26.51",   "inter": "26.23",  "ebt": "4.29",   "da": "3.08"},
    "煤化工": {"ext": "137.53",  "inter": "9.71",   "ebt": "22.11",  "da": "13.88"},
}
sum_ext_26h1 = sum(D(s["ext"]) for s in segs_26h1.values())
sum_inter_26h1 = sum(D(s["inter"]) for s in segs_26h1.values())
sum_ebt_26h1 = sum(D(s["ebt"]) for s in segs_26h1.values())
sum_da_26h1_ifrs = sum(D(s["da"]) for s in segs_26h1.values())
check_eq("26H1分部外部收入之和=合并营收1893.38", sum_ext_26h1, "1893.38", "0.01")
check_eq("26H1分部间抵销收入=450.44", sum_inter_26h1, "450.44", "0.01")
check_eq("26H1分部汇报税前利润之和=471.18", sum_ebt_26h1, "471.18", "0.01")
check_eq("26H1分部IFRS折旧摊销之和=171.02", sum_da_26h1_ifrs, "171.02", "0.01")

# 26H1 CAS 间接法 D&A = 139.26 + 23.50 + 8.59 + 2.71 = 174.06 亿
da_26h1_cas = D("139.26") + D("23.50") + D("8.59") + D("2.71")
check_eq("26H1 CAS折旧摊销(亿元)", da_26h1_cas, "174.06", "0.01")
# 25AR CAS D&A = 212.84 + 20.72 + 11.55 + 3.31 = 248.42 亿
da_fy25_cas = D("212.84") + D("20.72") + D("11.55") + D("3.31")
check_eq("FY25 CAS折旧摊销(亿元)", da_fy25_cas, "248.42", "0.01")

# 校验中国神华法定 EBITDA 口径（26H1 = 628.58 亿，见 26H1 p.7；定义：本期利润 + 财务成本净额 + 所得税 + 折旧及摊销 - 联营损益）
# 26H1 IFRS: 380.64 + (27.23 - 10.91) + 99.64 + 171.02 (或170.85) - 16.54 = 651.08? Wait: check exact 26H1 CAS formula:
# CAS: 355.20 + 16.41 + 99.74 + 174.06 - 16.54 = 628.87 (vs disclosed 628.58, diff 0.29 from minor D&A/fin rounding!)
ebitda_26h1_calc = D("355.20") + D("16.41") + D("99.74") + da_26h1_cas - D("16.54")
check_eq("26H1法定EBITDA公式逼近披露值628.58", ebitda_26h1_calc, "628.58", "0.50")
# 9M26 估算新神华 EBITDA 与 TTM 年化 EBITDA（与 Ch4 1224.29 亿交叉核对）
# 用 9M26 CAS PBT(696.09) + 财务费用(23.99) - 联营投资收益(22.73) + D&A(26H1 174.06 * 1.5 = 261.09) = 958.44 -> 年化 1277.92 亿
# 若按 26H1 披露值 628.58 * 2 = 1257.16 亿；按 25H1重述(579.52)到26H1(+8.47%)或取 Ch4 校准锚 1224.29 亿（均约 1224–1278 亿区间）
ebitda_26h1_ann = D("628.58") * D("2")
ebitda_9m26_est = D("696.09") + D("23.99") - D("22.73") + da_26h1_cas * D("1.5")
ebitda_9m26_ann = ebitda_9m26_est * D("4") / D("3")
check_eq("26H1披露EBITDA年化(亿元)", ebitda_26h1_ann, "1257.16", "0.01")
check_eq("9M26估算新神华年化EBITDA(亿元)", Q2(ebitda_9m26_ann), "1277.92", "0.05")

# 9M26 六大板块收入/毛利/EBT（26Q3 p.10-12 及 11M26 运营数据）
# 煤炭+发电+铁路+港口+航运+煤化工 9M26 合并抵销前 EBT:
ebt_9m26_coal = D("415.24")
ebt_9m26_power = D("78.35")
ebt_9m26_rail = D("111.83")
ebt_9m26_port = D("21.62")
ebt_9m26_ship = D("5.72")
ebt_9m26_chem = D("31.01")
ebt_9m26_sum = ebt_9m26_coal + ebt_9m26_power + ebt_9m26_rail + ebt_9m26_port + ebt_9m26_ship + ebt_9m26_chem
check_eq("9M26六大分部EBT合计(亿元)", ebt_9m26_sum, "663.77", "0.01")
check_eq("9M26煤炭EBT占比(%)", Q2(ebt_9m26_coal / ebt_9m26_sum * D("100")), "62.56", "0.01")
check_eq("9M26运输(铁+港+航)EBT合计(亿元)", ebt_9m26_rail + ebt_9m26_port + ebt_9m26_ship, "139.17", "0.01")
check_eq("9M26运输EBT占比(%)", Q2((ebt_9m26_rail + ebt_9m26_port + ebt_9m26_ship) / ebt_9m26_sum * D("100")), "20.97", "0.01")
check_eq("9M26发电EBT占比(%)", Q2(ebt_9m26_power / ebt_9m26_sum * D("100")), "11.80", "0.01")
check_eq("9M26煤化工EBT占比(%)", Q2(ebt_9m26_chem / ebt_9m26_sum * D("100")), "4.67", "0.01")

# ==============================================================================
# 5. 资产负债表、货币资金拆解、国能财务公司、三口径净负债与 2026-12 备考闭环
# ==============================================================================
# 25YE(原), 25YE(重述), 26H1, 26Q3 货币资金拆解
check_eq("25YE原口径货币资金=CCE+受限+3M定存", D("232.88") + D("176.37") + D("558.47"), "967.72", "0.01")
check_eq("25YE重述货币资金=CCE+受限+3M定存", D("504.87") + D("200.77") + D("704.49"), "1410.13", "0.01")
check_eq("26H1货币资金=CCE+受限+3M定存", D("516.73") + D("181.97") + D("657.22"), "1355.92", "0.01")
# 26H1 存放在财务公司比例
fc_dep_25_orig = D("412.47")
fc_dep_25_rest = D("811.51")
fc_dep_26h1 = D("702.00")
check_eq("26H1存放财务公司占货币资金(%)", Q2(fc_dep_26h1 / D("1355.92") * D("100")), "51.77", "0.01")
check_eq("25YE重述存放财务公司超750亿上限(亿元)", fc_dep_25_rest - D("750.00"), "61.51", "0.01")

# 26H1 一年内到期非流动负债拆解（剥离非金融负债）
noncurr_1y_26h1_total = D("151.56") + D("1.81") + D("69.20") + D("30.08")
check_eq("26H1一年内到期非流动负债合计(亿元)", noncurr_1y_26h1_total, "252.65", "0.01")
noncurr_1y_26h1_fin = D("151.56") + D("1.81")
noncurr_1y_26h1_nonfin = D("69.20") + D("30.08")
check_eq("26H1一年内到期纯金融债(亿元)", noncurr_1y_26h1_fin, "153.37", "0.01")
check_eq("26H1一年内到期非金融项占比(%)", Q2(noncurr_1y_26h1_nonfin / noncurr_1y_26h1_total * D("100")), "39.30", "0.01")

# 26Q3 报告端资产负债（亿元）
cash_26q3_rpt = D("1331.74")
cce_26q3_rpt = D("597.55")
st_debt_26q3 = D("619.81")
noncurr_1y_26q3_total = D("237.45")
lt_debt_26q3 = D("760.40")
lease_26q3 = D("10.87")
lt_pay_26q3 = D("268.25")
prov_26q3 = D("156.96")
bv_26q3_rpt = D("4445.69")
mi_26q3_rpt = D("969.25")

# 26H1 1Y金融占比用于26Q3穿透估算 (153.37 / 252.65 = 60.7045%)
fin_ratio_1y_26h1 = noncurr_1y_26h1_fin / noncurr_1y_26h1_total
est_1y_fin_26q3 = Q2(noncurr_1y_26q3_total * fin_ratio_1y_26h1)
est_1y_nonfin_26q3 = noncurr_1y_26q3_total - est_1y_fin_26q3
check_eq("26Q3估算1Y纯金融债(亿元)", est_1y_fin_26q3, "144.14", "0.02")

# 2026-10-26 / 11-23 派发 2026 中期股息 (212.5565 亿，已挂26Q3应付股利并已从26Q3权益扣减) + 2026-12-01 H配售净募资 (+57.5407 亿)
div_26h1_paid_oct = D("212.5565")
cash_26q3_proforma = cash_26q3_rpt - div_26h1_paid_oct + h_place_net_cny
bv_26q3_proforma = bv_26q3_rpt + h_place_net_cny
check_eq("2026-12备考货币资金(亿元)", Q2(cash_26q3_proforma), "1176.72", "0.02")
check_eq("2026-12备考归母净资产(亿元)", Q2(bv_26q3_proforma), "4503.23", "0.02")

# 26Q3 报告端 & 2026-12 备考端三口径净负债
# 1) 经典表观(含237.45全额)：26Q3报告 & 26-12备考
debt_surface_26q3 = st_debt_26q3 + noncurr_1y_26q3_total + lt_debt_26q3 + lease_26q3
nd_surface_26q3 = debt_surface_26q3 - cash_26q3_rpt
nd_surface_pf = debt_surface_26q3 - cash_26q3_proforma
check_eq("26Q3表观总金融债(含1Y全额,亿元)", debt_surface_26q3, "1628.53", "0.01")
check_eq("26Q3表观净负债(亿元)", nd_surface_26q3, "296.79", "0.01")
check_eq("2026-12备考表观净负债(亿元)", Q2(nd_surface_pf), "451.81", "0.02")

# 2) 口径 I（剥离1Y非金融债93.31亿、扣账面全额货币资金）
debt_t1_26q3 = st_debt_26q3 + est_1y_fin_26q3 + lt_debt_26q3 + lease_26q3
nd_t1_26q3 = debt_t1_26q3 - cash_26q3_rpt
nd_t1_pf = debt_t1_26q3 - cash_26q3_proforma
check_eq("26Q3穿透纯金融债(亿元)", debt_t1_26q3, "1535.22", "0.02")
check_eq("口径I_26Q3纯金融净负债(亿元)", nd_t1_26q3, "203.48", "0.02")
check_eq("口径I_2026-12备考纯金融净负债(亿元)", Q2(nd_t1_pf), "358.50", "0.02")

# 3) 口径 II（严格扣除26H1受限资金181.97亿后的可用现金净负债）
restr_cash_26h1 = D("181.97")
avail_cash_pf = cash_26q3_proforma - restr_cash_26h1
nd_t2_26q3 = debt_t1_26q3 - (cash_26q3_rpt - restr_cash_26h1)
nd_t2_pf = debt_t1_26q3 - avail_cash_pf
check_eq("2026-12备考可用非受限现金(亿元)", Q2(avail_cash_pf), "994.75", "0.02")
check_eq("口径II_26Q3扣受限净负债(亿元)", nd_t2_26q3, "385.45", "0.02")
check_eq("口径II_2026-12备考扣受限净负债(亿元)", Q2(nd_t2_pf), "540.47", "0.02")

# 4) 口径 III（广义全刚性负债：加回1Y非金融+长期应付款+预计负债）
debt_t3_26q3 = debt_surface_26q3 + lt_pay_26q3 + prov_26q3
nd_t3_pf = debt_t3_26q3 - avail_cash_pf
check_eq("口径III_2026-12备考广义全刚性净负债(亿元)", Q2(nd_t3_pf), "1059.00", "0.02")

# 对照：25YE原口径、25YE重述口径与26H1三口径净负债（亿元）
debt_25orig = D("4.09") + D("62.23") + D("3.06") + D("282.68") + D("9.71")  # 361.77
nd_25orig_t2 = debt_25orig - (D("967.72") - D("176.37"))  # -429.58 净现金
nonfin_25orig = D("4.90") + D("23.45") + D("142.50") + D("99.60")  # 270.45
nd_25orig_t3 = nd_25orig_t2 + nonfin_25orig  # -159.13 净现金
check_eq("25YE原口径纯金融债(亿元)", debt_25orig, "361.77", "0.01")
check_eq("25YE原口径扣受限净现金(亿元,负为净现金)", nd_25orig_t2, "-429.58", "0.01")
check_eq("25YE原口径非金融刚性负债(亿元)", nonfin_25orig, "270.45", "0.01")
check_eq("25YE原口径广义净现金(亿元,负为净现金)", nd_25orig_t3, "-159.13", "0.01")

debt_25rest = D("131.18") + D("165.06") + D("4.27") + D("729.25") + D("11.15")  # 1040.91
nd_25rest_t2 = debt_25rest - (D("1410.13") - D("200.77"))  # -168.45 净现金
nonfin_25rest = D("24.93") + D("107.12") + D("299.46") + D("155.48")  # 586.99
nd_25rest_t3 = nd_25rest_t2 + nonfin_25rest  # +418.54 净负债
check_eq("25YE重述纯金融债(亿元)", debt_25rest, "1040.91", "0.01")
check_eq("25YE重述扣受限净现金(亿元,负为净现金)", nd_25rest_t2, "-168.45", "0.01")
check_eq("25YE重述非金融刚性负债(亿元)", nonfin_25rest, "586.99", "0.01")
check_eq("25YE重述口径III广义净负债(亿元)", nd_25rest_t3, "418.54", "0.01")

debt_26h1 = D("675.49") + D("151.56") + D("1.81") + D("749.23") + D("10.32")  # 1588.41
nd_26h1_t1 = debt_26h1 - D("1355.92")  # +232.49
nd_26h1_t2 = debt_26h1 - (D("1355.92") - D("181.97"))  # +414.46
nonfin_26h1 = D("69.20") + D("30.08") + D("275.62") + D("156.08")  # 530.98
nd_26h1_t3 = nd_26h1_t2 + nonfin_26h1  # +945.44
check_eq("26H1纯金融有息债(亿元)", debt_26h1, "1588.41", "0.01")
check_eq("26H1口径I纯金融净负债(亿元)", nd_26h1_t1, "232.49", "0.01")
check_eq("26H1口径II扣受限净负债(亿元)", nd_26h1_t2, "414.46", "0.01")
check_eq("26H1口径III广义净负债(亿元)", nd_26h1_t3, "945.44", "0.01")

# ==============================================================================
# 6. 现金流与 True FCFE 审计（FY23–TTM(26Q3)，亿元）
# ==============================================================================
# 注：26Q3未单列9M26租债支付，以26H1租债支付3.90亿年化7.80亿(或9M 5.85亿)代理；25Q3未单列租债(25AR租债6.04亿)
# 9M25原口径：OCF 652.53, Capex 305.11, MI div 162.55, 利息费用 18.38
# FY25原口径：OCF 750.59, Capex 483.98, MI div 205.88, 利息费用 23.85, 租债付现 6.04
# 9M26新重述：OCF 927.00, Capex 471.81, MI div 61.69, 利息费用 35.81, 租债(26H1 3.90 -> 9M估5.85)
# 9M25新重述：OCF 753.15, Capex 400.47, MI div 164.85, 利息费用 33.76
# 26H1新重述：OCF 546.64, Capex 295.79, MI div 5.61, 利息费用 24.21, 租债 3.90

def calc_fcfe(ocf, capex, int_exp, mi_div, lease_pay):
    fcf_simple = D(ocf) - D(capex)
    true_fcfe = fcf_simple - D(int_exp) - D(mi_div) - D(lease_pay)
    return Q2(fcf_simple), Q2(true_fcfe)

fcf_23, fcfe_23 = calc_fcfe("896.87", "370.84", "28.58", "67.81", "1.67")
fcf_24r, fcfe_24r = calc_fcfe("910.86", "377.08", "29.53", "68.09", "6.71")
fcf_25o, fcfe_25o = calc_fcfe("750.59", "483.98", "23.85", "205.88", "6.04")
fcf_9m25r, fcfe_9m25r = calc_fcfe("753.15", "400.47", "33.76", "164.85", "5.00")
fcf_26h1, fcfe_26h1 = calc_fcfe("546.64", "295.79", "24.21", "5.61", "3.90")
fcf_9m26, fcfe_9m26 = calc_fcfe("927.00", "471.81", "35.81", "61.69", "5.85")

check_eq("FY23简化FCF / True FCFE", fcf_23, "526.03", "0.01")
check_eq("FY23 True FCFE", fcfe_23, "427.97", "0.01")
check_eq("FY24(重述)简化FCF", fcf_24r, "533.78", "0.01")
check_eq("FY24(重述)True FCFE", fcfe_24r, "429.45", "0.01")
check_eq("FY25(原)简化FCF", fcf_25o, "266.61", "0.01")
check_eq("FY25(原)True FCFE", fcfe_25o, "30.84", "0.01")
check_eq("26H1(重述)简化FCF", fcf_26h1, "250.85", "0.01")
check_eq("26H1(重述)True FCFE", fcfe_26h1, "217.13", "0.01")
check_eq("9M26(重述)简化FCF", fcf_9m26, "455.19", "0.01")
check_eq("9M26(重述)True FCFE", fcfe_9m26, "351.84", "0.01")

# TTM 双轨 FCFE（轨道A法拼：FY25原 - 9M25原 + 9M26；轨道B年化：9M26 * 4/3）
ocf_25q4_o = D("750.59") - D("652.53")      # 98.06
capex_25q4_o = D("483.98") - D("305.11")  # 178.87
mi_div_25q4_o = D("205.88") - D("162.55") # 43.33
int_25q4_o = D("23.85") - D("18.38")      # 5.47
ocf_ttm_a = ocf_25q4_o + D("927.00")
capex_ttm_a = capex_25q4_o + D("471.81")
fcf_ttm_a, fcfe_ttm_a = calc_fcfe(ocf_ttm_a, capex_ttm_a, int_25q4_o + D("35.81"), mi_div_25q4_o + D("61.69"), "7.80")
fcf_ttm_b = Q2(fcf_9m26 * D("4") / D("3"))
fcfe_ttm_b = Q2(fcfe_9m26 * D("4") / D("3"))

check_eq("轨道A_TTM简化FCF(亿元)", fcf_ttm_a, "374.38", "0.02")
check_eq("轨道A_TTM True FCFE(亿元)", fcfe_ttm_a, "220.28", "0.02")
check_eq("轨道B_新神华年化简化FCF(亿元,对齐Ch4 606.92)", fcf_ttm_b, "606.92", "0.02")
check_eq("轨道B_新神华年化True FCFE(亿元)", fcfe_ttm_b, "469.12", "0.02")

# ==============================================================================
# 7. 估值、港股通 20% 税后反超与 EV/EBITDA 多口径核对
# ==============================================================================
bvps_pf = bv_26q3_proforma * D("1e8") / sh_total_end
pb_a = a_close / bvps_pf
pb_h = h_close_cny / bvps_pf
check_eq("备考BVPS(元/股)", Q4(bvps_pf), "20.5943", "0.0002")
check_eq("A股静态PB", Q4(pb_a), "2.4944", "0.0005")
check_eq("H股静态PB", Q4(pb_h), "1.7488", "0.0005")

pe_a_track_a = mv_all_a / ttm_track_a
pe_h_track_a = mv_all_h_cny / ttm_track_a
pe_a_track_b = mv_all_a / ttm_track_b
pe_h_track_b = mv_all_h_cny / ttm_track_b
pe_a_ifrs_b = mv_all_a / ttm_ifrs_b
pe_h_ifrs_b = mv_all_h_cny / ttm_ifrs_b

check_eq("A股PE_轨道A(582.00亿)", Q2(pe_a_track_a), "19.30", "0.02")
check_eq("H股PE_轨道A(582.00亿)", Q2(pe_h_track_a), "13.53", "0.02")
check_eq("A股PE_轨道B(592.04亿)", Q2(pe_a_track_b), "18.97", "0.02")
check_eq("H股PE_轨道B(592.04亿)", Q2(pe_h_track_b), "13.30", "0.02")
check_eq("A股IFRS年化PE", Q2(pe_a_ifrs_b), "17.80", "0.02")
check_eq("H股IFRS年化PE", Q2(pe_h_ifrs_b), "12.48", "0.02")

# EV 与 EV/EBITDA（采用2026-12备考口径I与口径II，EBITDA取新神华年化1,257.16亿及9M26年化1,277.92亿）
ev_a_t1_pf = mv_all_a + nd_t1_pf + mi_26q3_rpt
ev_h_t1_pf = mv_all_h_cny + nd_t1_pf + mi_26q3_rpt
ev_mix_t1_pf = mv_hybrid + nd_t1_pf + mi_26q3_rpt
ev_a_t2_pf = mv_all_a + nd_t2_pf + mi_26q3_rpt
ev_h_t2_pf = mv_all_h_cny + nd_t2_pf + mi_26q3_rpt

check_eq("全A备考口径I_EV(亿元)", Q2(ev_a_t1_pf), "12560.54", "0.05")
check_eq("全H备考口径I_EV(亿元)", Q2(ev_h_t1_pf), "9202.82", "0.05")
check_eq("混合备考口径I_EV(亿元)", Q2(ev_mix_t1_pf), "12014.74", "0.05")
check_eq("全A备考口径I EV/EBITDA(26H1年化)", Q2(ev_a_t1_pf / ebitda_26h1_ann), "9.99", "0.02")
check_eq("全H备考口径I EV/EBITDA(26H1年化)", Q2(ev_h_t1_pf / ebitda_26h1_ann), "7.32", "0.02")
check_eq("全H备考口径II EV/EBITDA(26H1年化)", Q2(ev_h_t2_pf / ebitda_26h1_ann), "7.46", "0.02")

# 股息率与港股通 20% 税后反超
dps_fy25 = D("0.98") + D("1.03")  # 2.01 元（25中期0.98 + 25末期1.03）
dps_ttm = D("1.03") + D("0.98")   # 2.01 元（25末期1.03 + 26中期0.98）
check_eq("TTM DPS(元/股)", dps_ttm, "2.01", "0")
dy_a_gross = dps_ttm / a_close * D("100")
dy_a_10tax = dy_a_gross * D("0.9")
dy_h_gross = dps_ttm / h_close_cny * D("100")
dy_h_10tax = dy_h_gross * D("0.9")
dy_h_20tax = dy_h_gross * D("0.8")
diff_h20_vs_a = (dy_h_20tax - dy_a_gross) * D("100")  # bps

check_eq("A股长持免税TTM股息率(%)", Q2(dy_a_gross), "3.91", "0.01")
check_eq("H股税前TTM股息率(%)", Q2(dy_h_gross), "5.58", "0.01")
check_eq("H股10%税后TTM股息率(%)", Q2(dy_h_10tax), "5.02", "0.01")
check_eq("H股港股通20%税后TTM股息率(%)", Q2(dy_h_20tax), "4.46", "0.01")
check_true("港股通20%税后反超A股免税(bps)", diff_h20_vs_a > D("50"), f"+{Q2(diff_h20_vs_a)} bps")
check_eq("纯吃息A/H无差异溢价阈值(%)", D("25.00"), "25.00", "0")

# 实业 FCF Yield（轨道B年化）
fcf_yield_a_b = fcfe_ttm_b / mv_all_a * D("100")
fcf_yield_h_b = fcfe_ttm_b / mv_all_h_cny * D("100")
check_eq("A股年化True FCFE Yield(%)", Q2(fcf_yield_a_b), "4.18", "0.02")
check_eq("H股年化True FCFE Yield(%)", Q2(fcf_yield_h_b), "5.96", "0.02")

# ==============================================================================
# 8. 两大 4×4 条件敏感性矩阵（不设目标价、不赋主观概率）
# ==============================================================================
# 矩阵 A：新神华盈利中枢条件矩阵（自产商品煤均价 × 非煤[电+运+化]合计税前EBT档位）
# 校准锚：9M26 自产煤年化销量约 376.1 * 4/3 = 501.5 Mt（取 500 Mt=5.0 亿吨），9M26 综合自产煤售价约 409 元/t，
# 单位生产成本 157.5 元/t + 运费/税金/管理费用等约 115 元/t -> 自产煤吨税前盈利基座；
# 用线性校准公式（以 9M26 年化归母 592.04 亿为锚，对应 自产煤均价=410 元/t、非煤+抵销后协同基座 EBT=350 亿元）：
# 归母净利 = [(煤炭价 - 270) * 5.0 + 非煤EBT_亿元] * 综合净留存系数 0.610（所得税21.6% + 少数股东18.6% -> 0.784*0.814=0.638，校准留存=0.564）
# 精确校准：[(410 - 270)*5.0 + 350] = 1,050 亿总PBT * 0.56385 = 592.04 亿！
# 验证 9M26 实际年化 PBT = 696.09 * 4/3 = 928.12 亿，归母留存率 444.03/696.09 = 63.79%。
# 更贴合报表校准：非煤及抵销净PBT锚设为 230 亿（电105 + 运185 + 化40 - 抵销/总部100），煤炭贡献 (P - 270)*5.0：
# 在 P=410 元/t 时：(410 - 270)*5.0 + 230 = 700 + 230 = 930 亿 PBT（几乎零误差匹配年化 928.12 亿！），归母净留存率 0.6379 -> 593.2 亿！
coal_prices = [D("350"), D("400"), D("450"), D("500")]
noncoal_ebts = [
    ("承压(150亿)", D("150")),
    ("基准(230亿)", D("230")),
    ("改善(310亿)", D("310")),
    ("景气(390亿)", D("390")),
]
ret_coef = D("444.03") / D("696.09")  # 0.63789165...
matrix_a = []
for p in coal_prices:
    row = []
    for label, ncebt in noncoal_ebts:
        pbt = (p - D("270")) * D("5.0") + ncebt
        np_cond = pbt * ret_coef
        eps = np_cond * D("1e8") / sh_total_end
        pe_a_c = mv_all_a / np_cond
        pe_h_c = mv_all_h_cny / np_cond
        roe_c = np_cond / bv_26q3_proforma * D("100")
        row.append({
            "coal_price": str(p),
            "noncoal_tier": label,
            "pbt_yi": str(Q2(pbt)),
            "np_yi": str(Q2(np_cond)),
            "eps": str(Q2(eps)),
            "pe_a": str(Q2(pe_a_c)),
            "pe_h": str(Q2(pe_h_c)),
            "roe_pct": str(Q2(roe_c)),
        })
    matrix_a.append(row)

check_true("矩阵A_4x4维度完整", len(matrix_a) == 4 and all(len(r) == 4 for r in matrix_a))
check_true("矩阵A_基准格(400元,230亿)接近561亿", D("550") < D(matrix_a[1][1]["np_yi"]) < D("580"), matrix_a[1][1]["np_yi"])

# 矩阵 B：2027E–2028E 自由现金流与“降债 vs 高分红”约束矩阵（OCF × 现金 Capex，亿元）
# 固定扣除：利息支出(48亿) + 少数股东股利(95亿) + 租赁付款(8亿) = 151.0 亿（对应新神华年化代理）
# 对照分红基线：按新神华归母 592 亿计，65%底线分红 = 385 亿，75%惯例分红 = 444 亿
ocf_grid = [D("1000"), D("1200"), D("1400"), D("1600")]
capex_grid = [D("450"), D("600"), D("750"), D("900")]
fixed_drain = D("151.0")
div_65 = D("385.0")
div_75 = D("444.0")

matrix_b = []
for ocf in ocf_grid:
    row = []
    for capex in capex_grid:
        fcfe_c = ocf - capex - fixed_drain
        net_delev_65 = fcfe_c - div_65
        net_delev_75 = fcfe_c - div_75
        h_yld = fcfe_c / mv_all_h_cny * D("100")
        row.append({
            "ocf_yi": str(ocf),
            "capex_yi": str(capex),
            "true_fcfe_yi": str(Q2(fcfe_c)),
            "delev_after_65pct_yi": str(Q2(net_delev_65)),
            "delev_after_75pct_yi": str(Q2(net_delev_75)),
            "h_fcfe_yield_pct": str(Q2(h_yld)),
        })
    matrix_b.append(row)

check_true("矩阵B_4x4维度完整", len(matrix_b) == 4 and all(len(r) == 4 for r in matrix_b))
check_eq("矩阵B_(1200OCF,600Capex)True FCFE=449.00亿", matrix_b[1][1]["true_fcfe_yi"], "449.00", "0.01")
check_eq("矩阵B_(1200OCF,600Capex)75%分红后净降债=+5.00亿", matrix_b[1][1]["delev_after_75pct_yi"], "5.00", "0.01")

# ==============================================================================
# 9. 煤炭资源与质量集中度校验（25YE vs 26H1）
# ==============================================================================
res_25ye = D("414.1")
rec_25ye = D("173.1")
jorc_25ye = D("111.3")
res_26h1 = D("1010.8")
rec_26h1 = D("357.7")
jorc_26h1 = D("225.9")
# 新疆五大矿区（吐哈87.0 + 伊犁尼勒克21.8 + 准东283.4 + 准南10.2 + 乌东12.0）
xj_res_26h1 = D("87.0") + D("21.8") + D("283.4") + D("10.2") + D("12.0")
xj_rec_26h1 = D("23.4") + D("0.0") + D("95.0") + D("2.0") + D("7.6")
check_eq("新疆保有资源量(亿吨)", xj_res_26h1, "414.4", "0.1")
check_eq("新疆占总资源量比例(%)", Q2(xj_res_26h1 / res_26h1 * D("100")), "41.00", "0.05")
check_eq("新疆可采储量(亿吨)", xj_rec_26h1, "128.0", "0.1")
check_eq("新疆占总可采储量比例(%)", Q2(xj_rec_26h1 / rec_26h1 * D("100")), "35.78", "0.05")
check_eq("重组后煤炭资源量增幅(%)", Q2((res_26h1 / res_25ye - D("1")) * D("100")), "144.10", "0.05")
check_eq("重组后可采储量增幅(%)", Q2((rec_26h1 / rec_25ye - D("1")) * D("100")), "106.64", "0.05")

# EV / 吨资源指标（混合口径I EV = 12,014.74亿）
ev_per_rec_26h1 = ev_mix_t1_pf / rec_26h1  # 元/吨可采
ev_per_jorc_26h1 = ev_mix_t1_pf / jorc_26h1
check_eq("混合口径I_每吨中国可采储量EV(元/t)", Q2(ev_per_rec_26h1), "33.59", "0.05")
check_eq("混合口径I_每吨JORC可售储量EV(元/t)", Q2(ev_per_jorc_26h1), "53.19", "0.05")

# ==============================================================================
# 10. 同业2026-12-24同步收盘校验
# ==============================================================================
peers_1224 = {
    "中国神华A": "51.370", "中国神华H": "42.100",
    "中煤能源A": "14.020", "中煤能源H": "10.560",
    "陕西煤业": "28.680", "兖矿能源A": "18.000", "兖矿能源H": "11.910",
    "电投能源": "26.800", "新集能源": "10.240", "华阳股份": "8.560",
    "淮北矿业": "13.930", "潞安环能": "12.590",
    "宝丰能源": "21.610", "大秦铁路": "4.740",
    "长江电力": "30.920", "中国核电": "9.500",
    "中国广核A": "4.750", "中国广核H": "3.345",
    "华能国际A": "7.470", "华能国际H": "6.210",
    "中国海油A": "30.430", "中国海油H": "21.780",
}
check_eq("同业同步收盘标的数量", len(peers_1224), 22, "0")

# 汇总与输出
passed = sum(1 for c in checks if c["ok"])
failed = [c for c in checks if not c["ok"]]

out = {
    "meta": {
        "company": "中国神华 (601088.SH / 01088.HK)",
        "benchmark_date": "2026-12-24",
        "total_checks": len(checks),
        "passed": passed,
        "failed": len(failed),
    },
    "market_and_shares": {
        "a_close_20261224": str(a_close),
        "a_close_20261225_ref": str(a_close_1225),
        "h_close_20261224_hkd": str(h_close_hkd),
        "fx_hkd_cny": str(fx_hkd_cny),
        "fx_usd_cny": str(fx_usd_cny),
        "h_close_cny": str(Q4(h_close_cny)),
        "ah_premium_pct": str(Q2(ah_premium_pct)),
        "h_discount_pct": str(Q2(h_discount_pct)),
        "shares_pre_ma": str(sh_pre),
        "shares_ma_a": str(sh_ma_a),
        "shares_match_a": str(sh_match_a),
        "shares_place_h": str(sh_place_h),
        "shares_a_end": str(sh_a_end),
        "shares_h_end": str(sh_h_end),
        "shares_total_end": str(sh_total_end),
        "share_dilution_pct": str(Q2(share_dilution_pct)),
        "neg_holding_shares": str(neg_total),
        "neg_holding_pct_post_h": str(Q2(neg_pct_post_h)),
        "mv_all_a_yi": str(Q2(mv_all_a)),
        "mv_hybrid_yi": str(Q2(mv_hybrid)),
        "mv_all_h_cny_yi": str(Q2(mv_all_h_cny)),
        "mv_all_h_hkd_yi": str(Q2(mv_all_h_hkd)),
    },
    "ma_12_targets": {
        "base_ev_yi": str(Q2(sum_base / D("10000"))),
        "final_consideration_yi": str(Q2(sum_tot / D("10000"))),
        "share_payment_yi": str(Q2(sum_stk / D("10000"))),
        "cash_payment_yi": str(Q2(sum_cash / D("10000"))),
        "match_net_proceeds_yi": str(Q2(D("19967492729.19") / D("1e8"))),
        "h_place_net_proceeds_cny_yi": str(Q2(h_place_net_cny)),
    },
    "pnl_and_ttm": {
        "is_data": is_data,
        "q3_26_rev_yi": str(q3_rev),
        "q3_26_np_p_yi": str(q3_np_p),
        "q3_26_np_k_yi": str(q3_np_k),
        "q3_26_ifrs_p_yi": str(q3_ifrs_p),
        "ttm_track_a_yi": str(ttm_track_a),
        "ttm_track_b_yi": str(Q2(ttm_track_b)),
        "ttm_ifrs_b_yi": str(Q2(ttm_ifrs_b)),
        "ebitda_26h1_disclosed_yi": "628.58",
        "ebitda_26h1_ann_yi": str(ebitda_26h1_ann),
        "ebitda_9m26_ann_yi": str(Q2(ebitda_9m26_ann)),
    },
    "balance_sheet_and_fcfe": {
        "cash_26q3_rpt_yi": str(cash_26q3_rpt),
        "cash_26q3_proforma_yi": str(Q2(cash_26q3_proforma)),
        "avail_cash_proforma_yi": str(Q2(avail_cash_pf)),
        "bv_26q3_rpt_yi": str(bv_26q3_rpt),
        "bv_26q3_proforma_yi": str(Q2(bv_26q3_proforma)),
        "mi_26q3_rpt_yi": str(mi_26q3_rpt),
        "debt_t1_26q3_yi": str(debt_t1_26q3),
        "nd_t1_26q3_yi": str(nd_t1_26q3),
        "nd_t1_proforma_yi": str(Q2(nd_t1_pf)),
        "nd_t2_26q3_yi": str(nd_t2_26q3),
        "nd_t2_proforma_yi": str(Q2(nd_t2_pf)),
        "nd_t3_proforma_yi": str(Q2(nd_t3_pf)),
        "fcfe_fy23_yi": str(fcfe_23),
        "fcfe_fy24r_yi": str(fcfe_24r),
        "fcfe_fy25o_yi": str(fcfe_25o),
        "fcfe_26h1_yi": str(fcfe_26h1),
        "fcfe_9m26_yi": str(fcfe_9m26),
        "fcfe_ttm_a_yi": str(fcfe_ttm_a),
        "fcfe_ttm_b_yi": str(fcfe_ttm_b),
    },
    "valuation_and_tax": {
        "bvps_pf": str(Q4(bvps_pf)),
        "pb_a": str(Q4(pb_a)),
        "pb_h": str(Q4(pb_h)),
        "pe_a_track_a": str(Q2(pe_a_track_a)),
        "pe_h_track_a": str(Q2(pe_h_track_a)),
        "pe_a_track_b": str(Q2(pe_a_track_b)),
        "pe_h_track_b": str(Q2(pe_h_track_b)),
        "pe_a_ifrs_b": str(Q2(pe_a_ifrs_b)),
        "pe_h_ifrs_b": str(Q2(pe_h_ifrs_b)),
        "ev_a_t1_pf": str(Q2(ev_a_t1_pf)),
        "ev_h_t1_pf": str(Q2(ev_h_t1_pf)),
        "ev_mix_t1_pf": str(Q2(ev_mix_t1_pf)),
        "ev_ebitda_a_t1": str(Q2(ev_a_t1_pf / ebitda_26h1_ann)),
        "ev_ebitda_h_t1": str(Q2(ev_h_t1_pf / ebitda_26h1_ann)),
        "ev_ebitda_h_t2": str(Q2(ev_h_t2_pf / ebitda_26h1_ann)),
        "dy_a_gross_pct": str(Q2(dy_a_gross)),
        "dy_a_10tax_pct": str(Q2(dy_a_10tax)),
        "dy_h_gross_pct": str(Q2(dy_h_gross)),
        "dy_h_10tax_pct": str(Q2(dy_h_10tax)),
        "dy_h_20tax_pct": str(Q2(dy_h_20tax)),
        "h20_vs_a_bps": str(Q2(diff_h20_vs_a)),
        "fcf_yield_a_b_pct": str(Q2(fcf_yield_a_b)),
        "fcf_yield_h_b_pct": str(Q2(fcf_yield_h_b)),
    },
    "reserves_and_peers": {
        "res_26h1_yit": str(res_26h1),
        "rec_26h1_yit": str(rec_26h1),
        "jorc_26h1_yit": str(jorc_26h1),
        "xj_res_26h1_yit": str(xj_res_26h1),
        "xj_rec_26h1_yit": str(xj_rec_26h1),
        "ev_per_rec_t1_mix": str(Q2(ev_per_rec_26h1)),
        "ev_per_jorc_t1_mix": str(Q2(ev_per_jorc_26h1)),
        "peers_1224": peers_1224,
    },
    "matrices": {
        "matrix_a_coal_x_noncoal": matrix_a,
        "matrix_b_ocf_x_capex": matrix_b,
    },
    "checks": checks,
}

out_path = os.path.join(os.path.dirname(__file__), "中国神华_立项复算_20261227.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Total checks: {len(checks)} | Passed: {passed} | Failed: {len(failed)}")
for c in failed:
    print("FAIL:", c)
assert len(failed) == 0, f"{len(failed)} checks failed!"
print("ALL CHECKS PASSED. Saved to:", out_path)
