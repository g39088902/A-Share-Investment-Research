# -*- coding: utf-8 -*-
"""
中国神华（601088.SH / 01088.HK）第 1 章自动化复算与口径校验脚本
主题：1,336 亿重组拆壳、煤炭资源底盘与电煤长协成本穿透
基准日：2026-12-24（同步收盘，A 股 51.370 元 / H 股 42.100 港元）
精度：decimal.Decimal(prec=28)
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q1 = lambda x: x.quantize(D("0.1"), rounding=ROUND_HALF_UP)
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
# 1. 基准日估值锚与 12 标的重组全景账（万元 -> 亿元）
# 来源：2025-12-20 草案摘要、2026-02-13 重组报告书定稿、2026-03-18 新增股份上市公告书、2026H1 附注
# ==============================================================================
a_close = D("51.370")
h_close_hkd = D("42.100")
fx_hkd_cny = D("0.85545")
h_close_cny = h_close_hkd * fx_hkd_cny
sh_total_end = D("21866434304")
sh_a_end = D("18311952304")
sh_h_end = D("3554482000")
mv_all_a = sh_total_end * a_close / D("1e8")
mv_hybrid = (sh_a_end * a_close + sh_h_end * h_close_cny) / D("1e8")
mv_all_h_cny = sh_total_end * h_close_cny / D("1e8")

# 12家标的公司全量明细（单位：万元；账面值/评估值基准日 2025-07-31）
# 字段：equity_pct, consolidated, book_eq_2507, eval_100pct, base_price, post_inj, final_price,
#       share_pay, cash_pay, shares_issued(股), assets_2507, debt_2507,
#       rev_24, np_p_24, kf_24, rev_7m25, np_p_7m25, kf_7m25,
#       rev_26q1(p.177,百万元), np_26q1(百万元), rev_25h1(百万元), np_25h1(百万元)
targets_raw = [
    {
        "name": "国源电力", "pct": "100", "consol": True,
        "book_eq": "2756828.35", "eval_100": "4458199.29", "base_price": "4458199.29",
        "post_inj": "0", "final_price": "4458199.29",
        "share_pay": "1419570.95", "cash_pay": "3038628.34", "shares": "482847261",
        "assets_2507": "6066836.04", "debt_2507": "2801736.96",
        "rev_24": "2584383.07", "np_p_24": "241289.55", "kf_24": "268308.59",
        "rev_7m25": "1246798.57", "np_p_7m25": "204790.39", "kf_7m25": "186553.43",
        "rev_26q1_m": "5243", "np_26q1_m": "713", "rev_25h1_m": "10676", "np_25h1_m": "1770",
        "coal_cap_mt": "40.00", "method": "资产基础法",
    },
    {
        "name": "新疆能源", "pct": "100", "consol": True,
        "book_eq": "949129.48", "eval_100": "1212142.76", "base_price": "1212142.76",
        "post_inj": "0", "final_price": "1212142.76",
        "share_pay": "385968.09", "cash_pay": "826174.67", "shares": "131281663",
        "assets_2507": "3024578.10", "debt_2507": "1926016.53",
        "rev_24": "1823190.10", "np_p_24": "103371.30", "kf_24": "97943.76",
        "rev_7m25": "698977.59", "np_p_7m25": "-11208.18", "kf_7m25": "-13905.39",
        "rev_26q1_m": "2577", "np_26q1_m": "409", "rev_25h1_m": "6093", "np_25h1_m": "33",
        "coal_cap_mt": "89.70", "method": "资产基础法",
    },
    {
        "name": "化工公司", "pct": "100", "consol": True,
        "book_eq": "1711467.75", "eval_100": "2495053.41", "base_price": "2495053.41",
        "post_inj": "492720.00", "final_price": "2987773.41",
        "share_pay": "951360.87", "cash_pay": "2036412.54", "shares": "323592132",
        "assets_2507": "4072274.31", "debt_2507": "2347445.02",
        "rev_24": "2642897.55", "np_p_24": "135840.61", "kf_24": "133191.52",
        "rev_7m25": "1196229.43", "np_p_7m25": "-55043.94", "kf_7m25": "-56238.18",
        "rev_26q1_m": "5778", "np_26q1_m": "65", "rev_25h1_m": "10357", "np_25h1_m": "-480",
        "coal_cap_mt": "0.00", "method": "资产基础法",
    },
    {
        "name": "乌海能源", "pct": "100", "consol": True,
        "book_eq": "1162132.14", "eval_100": "1421429.33", "base_price": "1421429.33",
        "post_inj": "0", "final_price": "1421429.33",
        "share_pay": "452608.70", "cash_pay": "968820.63", "shares": "153948537",
        "assets_2507": "2255595.64", "debt_2507": "1042335.59",
        "rev_24": "976984.69", "np_p_24": "121568.72", "kf_24": "117611.15",
        "rev_7m25": "404002.19", "np_p_7m25": "-4593.00", "kf_7m25": "-7782.93",
        "rev_26q1_m": "1985", "np_26q1_m": "211", "rev_25h1_m": "3415", "np_25h1_m": "-88",
        "coal_cap_mt": "14.70", "method": "资产基础法",
    },
    {
        "name": "平庄煤业", "pct": "100", "consol": True,
        "book_eq": "228496.39", "eval_100": "558380.93", "base_price": "558380.93",
        "post_inj": "0", "final_price": "558380.93",
        "share_pay": "177798.55", "cash_pay": "380582.38", "shares": "60475697",
        "assets_2507": "3456709.16", "debt_2507": "3104141.34",
        "rev_24": "1004501.21", "np_p_24": "-164326.51", "kf_24": "62315.32",
        "rev_7m25": "590499.58", "np_p_7m25": "72986.87", "kf_7m25": "92788.21",
        "rev_26q1_m": "2338", "np_26q1_m": "184", "rev_25h1_m": "4822", "np_25h1_m": "873",
        "coal_cap_mt": "39.00", "method": "资产基础法",
    },
    {
        "name": "内蒙建投", "pct": "100", "consol": True,
        "book_eq": "-116236.34", "eval_100": "772762.78", "base_price": "772762.78",
        "post_inj": "0", "final_price": "772762.78",
        "share_pay": "0.00", "cash_pay": "772762.78", "shares": "0",
        "assets_2507": "1503944.37", "debt_2507": "1620180.71",
        "rev_24": "306577.78", "np_p_24": "-718559.54", "kf_24": "-77803.09",
        "rev_7m25": "287242.85", "np_p_7m25": "86078.40", "kf_7m25": "85565.42",
        "rev_26q1_m": "935", "np_26q1_m": "155", "rev_25h1_m": "2477", "np_25h1_m": "723",
        "coal_cap_mt": "8.00", "method": "资产基础法",
    },
    {
        "name": "神延煤炭", "pct": "41", "consol": True,
        "book_eq": "1074992.41", "eval_100": "1876026.01", "base_price": "769170.66",
        "post_inj": "0", "final_price": "769170.66",
        "share_pay": "244917.79", "cash_pay": "524252.87", "shares": "83305370",
        "assets_2507": "1254752.19", "debt_2507": "179759.78",
        "rev_24": "705933.94", "np_p_24": "286943.04", "kf_24": "290277.63",
        "rev_7m25": "358510.33", "np_p_7m25": "140161.08", "kf_7m25": "140020.78",
        "rev_26q1_m": "1578", "np_26q1_m": "675", "rev_25h1_m": "3106", "np_25h1_m": "1169",
        "coal_cap_mt": "13.00", "method": "资产基础法",
    },
    {
        "name": "晋神能源", "pct": "49", "consol": False,
        "book_eq": "523392.50", "eval_100": "771575.97", "base_price": "378072.23",
        "post_inj": "0", "final_price": "378072.23",
        "share_pay": "120385.01", "cash_pay": "257687.22", "shares": "40947282",
        "assets_2507": "770407.37", "debt_2507": "118981.53",
        "rev_24": "306003.67", "np_p_24": "40410.51", "kf_24": "41998.31",
        "rev_7m25": "177068.47", "np_p_7m25": "3691.49", "kf_7m25": "7588.27",
        "rev_26q1_m": "0", "np_26q1_m": "0", "rev_25h1_m": "0", "np_25h1_m": "0",
        "coal_cap_mt": "13.00", "method": "资产基础法",
    },
    {
        "name": "包头矿业", "pct": "100", "consol": True,
        "book_eq": "440480.04", "eval_100": "454261.28", "base_price": "454261.28",
        "post_inj": "0", "final_price": "454261.28",
        "share_pay": "144644.97", "cash_pay": "309616.31", "shares": "49198969",
        "assets_2507": "457519.03", "debt_2507": "17038.99",
        "rev_24": "13249.64", "np_p_24": "302181.78", "kf_24": "114.66",
        "rev_7m25": "9252.12", "np_p_7m25": "-1066.85", "kf_7m25": "5746.65",
        "rev_26q1_m": "37", "np_26q1_m": "88", "rev_25h1_m": "79", "np_25h1_m": "-10",
        "coal_cap_mt": "0.00", "method": "收益法",
    },
    {
        "name": "航运公司", "pct": "100", "consol": True,
        "book_eq": "181882.58", "eval_100": "214179.65", "base_price": "214179.65",
        "post_inj": "0", "final_price": "214179.65",
        "share_pay": "68198.66", "cash_pay": "145980.99", "shares": "23196823",
        "assets_2507": "533926.10", "debt_2507": "306166.48",
        "rev_24": "416012.65", "np_p_24": "19989.22", "kf_24": "20452.57",
        "rev_7m25": "285754.77", "np_p_7m25": "18219.92", "kf_7m25": "18222.52",
        "rev_26q1_m": "1046", "np_26q1_m": "66", "rev_25h1_m": "2323", "np_25h1_m": "114",
        "coal_cap_mt": "0.00", "method": "资产基础法",
    },
    {
        "name": "煤炭运销", "pct": "100", "consol": True,
        "book_eq": "75056.08", "eval_100": "86102.61", "base_price": "86102.61",
        "post_inj": "0", "final_price": "86102.61",
        "share_pay": "27416.62", "cash_pay": "58685.99", "shares": "9325380",
        "assets_2507": "434254.58", "debt_2507": "359198.50",
        "rev_24": "912449.45", "np_p_24": "5838.07", "kf_24": "5544.76",
        "rev_7m25": "243229.80", "np_p_7m25": "2833.89", "kf_7m25": "2740.89",
        "rev_26q1_m": "2316", "np_26q1_m": "273", "rev_25h1_m": "1190", "np_25h1_m": "16",
        "coal_cap_mt": "0.00", "method": "资产基础法",
    },
    {
        "name": "港口公司", "pct": "100", "consol": True,
        "book_eq": "19169.90", "eval_100": "47359.85", "base_price": "47359.85",
        "post_inj": "0", "final_price": "47359.85",
        "share_pay": "15080.23", "cash_pay": "32279.62", "shares": "5129329",
        "assets_2507": "25422.65", "debt_2507": "4751.61",
        "rev_24": "11236.47", "np_p_24": "4173.35", "kf_24": "4248.35",
        "rev_7m25": "6460.65", "np_p_7m25": "1919.48", "kf_7m25": "1919.48",
        "rev_26q1_m": "34", "np_26q1_m": "17", "rev_25h1_m": "56", "np_25h1_m": "17",
        "coal_cap_mt": "0.00", "method": "收益法",
    },
]

sum_book_eq = sum(D(t["book_eq"]) for t in targets_raw)
sum_eval_100 = sum(D(t["eval_100"]) for t in targets_raw)
sum_base = sum(D(t["base_price"]) for t in targets_raw)
sum_post_inj = sum(D(t["post_inj"]) for t in targets_raw)
sum_final = sum(D(t["final_price"]) for t in targets_raw)
sum_share = sum(D(t["share_pay"]) for t in targets_raw)
sum_cash = sum(D(t["cash_pay"]) for t in targets_raw)
sum_shares_cnt = sum(D(t["shares"]) for t in targets_raw)
sum_coal_cap = sum(D(t["coal_cap_mt"]) for t in targets_raw)

check_eq("12标的账面净资产合计(亿元)", Q2(sum_book_eq / D("10000")), "900.68", "0.01")
check_eq("12标的100%评估值合计(亿元)", Q2(sum_eval_100 / D("10000")), "1436.75", "0.01")
check_eq("12标的基准日作价合计(亿元)", Q2(sum_base / D("10000")), "1286.71", "0.01")
check_eq("12标的最终总对价(含期后增资49.27亿,亿元)", Q2(sum_final / D("10000")), "1335.98", "0.01")
check_eq("12标的股份支付合计(亿元)", Q2(sum_share / D("10000")), "400.80", "0.01")
check_eq("12标的现金支付合计(亿元)", Q2(sum_cash / D("10000")), "935.19", "0.01")
check_eq("12标的按单家万元对价向下取整股数加总", sum_shares_cnt, "1363248443", "0")
check_eq("12标的合计发行A股总股数(对总表4007950.43万元/29.40元)", D("4007950.43") * D("10000") / D("29.40"), "1363248446", "1")
check_eq("12标的并入/参股核定煤炭产能合计(Mt/y)", sum_coal_cap, "217.40", "0.01")
# 剔除晋神能源13.00 Mt后11家并表标的产能=204.40 Mt/y
consol_coal_cap = sum(D(t["coal_cap_mt"]) for t in targets_raw if t["consol"])
check_eq("11家并表标的煤炭核定产能(Mt/y)", consol_coal_cap, "204.40", "0.01")

# 桥接 2026H1 p.178 同一控制合并成本 922.64 亿 vs 交易总对价 1,335.98 亿
consol_final = sum(D(t["final_price"]) for t in targets_raw if t["consol"]) / D("10000")
consol_cash = sum(D(t["cash_pay"]) for t in targets_raw if t["consol"]) / D("10000")
consol_share_pay = sum(D(t["share_pay"]) for t in targets_raw if t["consol"]) / D("10000")
consol_shares = sum(D(t["shares"]) for t in targets_raw if t["consol"])
consol_par_yi = consol_shares / D("1e8")
consol_premium_yi = consol_share_pay - consol_par_yi
acct_cost_11 = consol_par_yi + consol_cash  # 13.22 + 909.42 = 922.64 亿
jinshen_final = D("378072.23") / D("10000")
check_eq("11并表标的最终总对价(亿元)", Q2(consol_final), "1298.18", "0.02")
check_eq("11并表标的现金对价(亿元)=26H1附注909.42", Q2(consol_cash), "909.42", "0.01")
check_eq("11并表标的发股面值(亿元)=26H1附注13.22", Q2(consol_par_yi), "13.22", "0.01")
check_eq("11并表标的同一控制合并成本(亿元)=26H1附注922.64", Q2(acct_cost_11), "922.64", "0.01")
check_eq("11并表股份发行溢价(亿元)", Q2(consol_premium_yi), "375.53", "0.02")
check_eq("桥接校验: 合并成本922.64+股本溢价375.53+晋神37.81=1335.98", Q2(acct_cost_11 + consol_premium_yi + jinshen_final), "1335.98", "0.02")

# 11并表标的 26Q1 期初至合并日(p.177) 与 25H1 汇总校验
sum_rev_26q1 = sum(D(t["rev_26q1_m"]) for t in targets_raw if t["consol"]) / D("100")
sum_np_26q1 = sum(D(t["np_26q1_m"]) for t in targets_raw if t["consol"]) / D("100")
sum_rev_25h1 = sum(D(t["rev_25h1_m"]) for t in targets_raw if t["consol"]) / D("100")
sum_np_25h1 = sum(D(t["np_25h1_m"]) for t in targets_raw if t["consol"]) / D("100")
check_eq("11并表26Q1期初至合并日合计营收(未抵销,亿元)", Q2(sum_rev_26q1), "238.68", "0.02")
check_eq("11并表26Q1期初至合并日合计净利(亿元,精确等于26Q3非经28.56亿)", Q2(sum_np_26q1), "28.56", "0.01")
check_eq("11并表25H1合计营收(亿元)", Q2(sum_rev_25h1), "445.94", "0.02")
check_eq("11并表25H1合计净利(亿元)", Q2(sum_np_25h1), "41.37", "0.02")

# 各标的PB与资产负债率
target_metrics = []
for t in targets_raw:
    be = D(t["book_eq"])
    ep = D(t["eval_100"])
    fp = D(t["final_price"])
    pct = D(t["pct"]) / D("100")
    assets = D(t["assets_2507"])
    debt = D(t["debt_2507"])
    apprec_pct = (ep - be) / abs(be) * D("100")
    pb_eval = (ep / be) if be > 0 else None
    pb_final = (fp / (be * pct)) if be > 0 else None
    dar = debt / assets * D("100")
    target_metrics.append({
        "name": t["name"],
        "pct": t["pct"],
        "final_yi": str(Q2(fp / D("10000"))),
        "book_eq_yi": str(Q2(be / D("10000"))),
        "apprec_pct": str(Q2(apprec_pct)),
        "pb_final": str(Q2(pb_final)) if pb_final is not None else "N/A(负净资产)",
        "dar_2507_pct": str(Q2(dar)),
        "np_p_24_yi": str(Q2(D(t["np_p_24"]) / D("10000"))),
        "kf_24_yi": str(Q2(D(t["kf_24"]) / D("10000"))),
        "kf_7m25_yi": str(Q2(D(t["kf_7m25"]) / D("10000"))),
    })
check_eq("内蒙建投2507资产负债率(%)", D(target_metrics[5]["dar_2507_pct"]), "107.73", "0.02")
check_eq("平庄煤业2507资产负债率(%)", D(target_metrics[4]["dar_2507_pct"]), "89.80", "0.02")
check_eq("平庄煤业最终PB(x)", D(target_metrics[4]["pb_final"]), "2.44", "0.02")
# 补充校验：内蒙建投两次评估与捐赠影响 + 平庄捐赠影响 + 包头矿业类现金壳
nmjt_prev_eval = D("1347810.84")
nmjt_prev_book = D("470404.26")
nmjt_book_drop = D("-116236.34") - nmjt_prev_book
nmjt_eval_drop = D("772762.78") - nmjt_prev_eval
check_eq("内蒙建投2507净资产较2401前次评估减少(亿元)", Q2(nmjt_book_drop / D("10000")), "-58.66", "0.02")
check_eq("内蒙建投2507评估值较2401前次评估减少(亿元)", Q2(nmjt_eval_drop / D("10000")), "-57.50", "0.02")
check_eq("内蒙建投净资产降幅与评估值降幅净增额(亿元)", Q2((nmjt_eval_drop - nmjt_book_drop) / D("10000")), "1.16", "0.02")
# 平庄煤业母公司单体净资产-9.54亿 vs 评估55.84亿，增值率685.44%
pz_parent_book = D("-95378.04")
pz_eval = D("558380.93")
pz_parent_apprec = (pz_eval - pz_parent_book) / abs(pz_parent_book) * D("100")
check_eq("平庄煤业母公司单体评估增值率(%)", Q2(pz_parent_apprec), "685.44", "0.02")
# 包头矿业现金及1年以上定期存款合计(15.75亿货币+24.90亿一年以上定存=40.64亿，占作价45.43亿的89.48%)
bt_cash_tot = (D("157497.25") + D("248950.63")) / D("10000")
check_eq("包头矿业2507现金及一年以上定存合计(亿元)", Q2(bt_cash_tot), "40.64", "0.02")
check_eq("包头矿业现金及定存占作价45.43亿比例(%)", Q2(bt_cash_tot / D("45.426128") * D("100")), "89.48", "0.02")

# ==============================================================================
# 2. 业绩承诺汇总与覆盖率校验（来源：2026-03-18 实施上市公告书 p.24-27）
# ==============================================================================
# 采矿权资产组（单位：万元）
perf_3y_mining = [
    ("国源电力采矿权组", "1350191.67", "150724.35", "162370.08", "153901.65", "466996.08"),
    ("化工-朝阳35%采矿权", "50390.73",  "5827.48",   "6570.19",   "7334.36",   "19732.03"),
    ("平庄煤业采矿权组", "665352.70",  "86764.98",  "90991.10",  "144715.54", "322471.62"),
    ("内蒙建投-察哈素",  "940592.93",  "67921.60",  "81444.81",  "94958.41",  "244324.82"),
    ("神延煤炭-西湾41%", "394125.37",  "55327.31",  "57645.63",  "55912.21",  "168885.15"),
]
perf_6y_mining = [
    ("新疆能源采矿权组", "466526.69", "-72754.32", "17679.04", "81287.76", "113152.16", "146056.07", "240468.32", "525889.02"),
    ("乌海能源采矿权组", "467348.88", "-16989.77", "2050.07",  "62876.59", "59605.75",  "86236.15",  "68678.39",  "262457.18"),
    ("晋神能源采矿权组", "118655.54", "-14068.10", "-729.87",  "23054.06", "35772.66",  "35772.66",  "35772.66",  "115574.06"),
]
perf_3y_equity_int = [
    ("化工-凉水井30%", "382444.10", "25327.02", "29433.68", "33576.56"),
    ("神延-红旗神延30%", "555.53",  "157.52",   "158.89",   "160.09"),
    ("包头矿业100%",   "454261.28", "4054.89",  "3564.97",  "3299.25"),
    ("港口公司100%",   "47359.85",  "3467.01",  "3344.18",  "3215.19"),
    ("化工-专利权资产组", "16841.05", "2129.46", "3879.47", "1341.87"),
]

# 验证6年期三家加总等于披露累计值
for row in perf_6y_mining:
    s6 = sum(D(x) for x in row[2:8])
    check_eq(f"{row[0]}6年累计净利和", s6, row[8], "0.02")

sum_cov_price = (sum(D(r[1]) for r in perf_3y_mining)
                 + sum(D(r[1]) for r in perf_6y_mining)
                 + sum(D(r[1]) for r in perf_3y_equity_int))
cov_ratio = sum_cov_price / sum_final * D("100")
non_cov_price = sum_final - sum_cov_price

check_eq("纳入业绩承诺资产总对价(亿元)", Q2(sum_cov_price / D("10000")), "535.46", "0.02")
check_eq("未纳入业绩承诺对价(电厂/化工/航运/运销主体,亿元)", Q2(non_cov_price / D("10000")), "800.52", "0.02")
check_eq("业绩承诺覆盖总对价比例(%)", Q2(cov_ratio), "40.08", "0.02")
check_eq("业绩承诺覆盖基准日作价1286.71亿比例(%)", Q2(sum_cov_price / sum_base * D("100")), "41.61", "0.02")

# 承诺利润总额与年均承诺
sum_3y_m_profit = sum(D(r[5]) for r in perf_3y_mining)
sum_6y_m_profit = sum(D(r[8]) for r in perf_6y_mining)
sum_3y_ei_profit = sum(sum(D(x) for x in r[2:5]) for r in perf_3y_equity_int)
tot_committed_profit = sum_3y_m_profit + sum_6y_m_profit + sum_3y_ei_profit
ann_committed_profit = (sum_3y_m_profit + sum_3y_ei_profit) / D("3") + sum_6y_m_profit / D("6")
check_eq("5家3年矿权承诺累计净利(亿元)", Q2(sum_3y_m_profit / D("10000")), "122.24", "0.01")
check_eq("3家6年矿权承诺累计净利(亿元)", Q2(sum_6y_m_profit / D("10000")), "90.39", "0.01")
check_eq("股权及无形资产3年承诺累计净利(亿元)", Q2(sum_3y_ei_profit / D("10000")), "11.71", "0.01")
check_eq("承诺资产年均贡献净利(亿元)", Q2(ann_committed_profit / D("10000")), "59.72", "0.02")
# 2026年承诺合计（注意新疆/乌海/晋神2026合计预亏-10.38亿！）
y26_mining_3y = sum(D(r[2]) for r in perf_3y_mining)
y26_mining_6y = sum(D(r[2]) for r in perf_6y_mining)
y26_ei = sum(D(r[2]) for r in perf_3y_equity_int)
y26_tot = y26_mining_3y + y26_mining_6y + y26_ei
check_eq("2026年新疆/乌海/晋神采矿权组合计预测亏损(亿元)", Q2(y26_mining_6y / D("10000")), "-10.38", "0.01")
check_eq("2026年全部承诺资产合计扣非净利(亿元)", Q2(y26_tot / D("10000")), "29.79", "0.01")

# ==============================================================================
# 3. 新神华 18 大矿区储量与煤质结构校验（来源：2026H1 p.23-24, 2025AR p.31）
# ==============================================================================
mining_areas_26h1 = [
    # (序号, 矿区, 资源量, 可采, 证实, 可信, JORC可售, 区域组, 煤质分层)
    (1,  "神东矿区",     "172.9", "98.6", "20.5", "38.3", "69.9", "晋陕蒙核心", "中高卡动力煤"),
    (2,  "准格尔矿区",   "50.8",  "30.9", "9.9",  "9.8",  "25.2", "晋陕蒙核心", "中低卡动力煤"),
    (3,  "胜利矿区",     "29.0",  "15.3", "5.6",  "6.1",  "4.9",  "蒙东/东北",  "褐煤"),
    (4,  "雁宝矿区",     "75.4",  "17.2", "4.7",  "9.4",  "7.7",  "蒙东/东北",  "褐煤"),
    (5,  "新街矿区",     "145.0", "14.0", "6.2",  "4.5",  "9.4",  "晋陕蒙核心", "待建接续动力煤"),
    (6,  "塔然高勒矿区", "20.5",  "14.2", "5.0",  "3.0",  "6.5",  "晋陕蒙核心", "在建接续动力煤"),
    (7,  "榆神矿区",     "36.4",  "9.9",  "3.3",  "5.1",  "4.4",  "晋陕蒙核心", "高卡动力煤"),
    (8,  "河保偏矿区",   "35.4",  "11.3", "6.6",  "3.4",  "6.0",  "晋陕蒙核心", "中低卡动力煤"),
    (9,  "乌达矿区",     "1.6",   "1.1",  "0.5",  "0.2",  "0.4",  "乌海焦煤",   "炼焦煤"),
    (10, "海勃湾矿区",   "8.6",   "3.3",  "0.9",  "1.4",  "1.2",  "乌海焦煤",   "炼焦煤"),
    (11, "平庄矿区",     "2.8",   "1.4",  "1.1",  "0.1",  "1.3",  "蒙东/东北",  "褐煤"),
    (12, "贺斯格乌拉矿区","9.7",  "5.1",  "3.5",  "0.0",  "5.1",  "蒙东/东北",  "褐煤"),
    (13, "宝清矿区",     "8.3",   "7.4",  "1.5",  "1.9",  "4.6",  "蒙东/东北",  "极低卡褐煤"),
    (14, "吐哈矿区",     "87.0",  "23.4", "7.5",  "5.4",  "19.0", "新疆五区",   "褐煤"),
    (15, "伊犁尼勒克矿区","21.8", "0.0",  "0.0",  "0.0",  "0.0",  "新疆五区",   "待开发探矿权"),
    (16, "准东矿区",     "283.4", "95.0", "18.6", "33.6", "57.5", "新疆五区",   "准东动力煤(含低阶)"),
    (17, "准南矿区",     "10.2",  "2.0",  "1.3",  "0.5",  "0.9",  "新疆五区",   "高卡动力煤"),
    (18, "乌东矿区",     "12.0",  "7.6",  "3.2",  "2.9",  "1.9",  "新疆五区",   "高卡动力煤"),
]

tot_res = sum(D(m[2]) for m in mining_areas_26h1)
tot_rec = sum(D(m[3]) for m in mining_areas_26h1)
tot_prv = sum(D(m[4]) for m in mining_areas_26h1)
tot_prb = sum(D(m[5]) for m in mining_areas_26h1)
tot_jorc = sum(D(m[6]) for m in mining_areas_26h1)

check_eq("18矿区保有资源量总计(亿吨)", tot_res, "1010.8", "0.1")
check_eq("18矿区保有可采储量总计(亿吨)", tot_rec, "357.7", "0.1")
check_eq("18矿区证实储量总计(亿吨)", tot_prv, "99.9", "0.1")
check_eq("18矿区可信储量总计(亿吨)", tot_prb, "125.6", "0.1")
check_eq("18矿区JORC可售储量总计(亿吨)", tot_jorc, "225.9", "0.1")

xj_res = sum(D(m[2]) for m in mining_areas_26h1 if m[7] == "新疆五区")
xj_rec = sum(D(m[3]) for m in mining_areas_26h1 if m[7] == "新疆五区")
xj_jorc = sum(D(m[6]) for m in mining_areas_26h1 if m[7] == "新疆五区")
check_eq("新疆五区保有资源量(亿吨)", xj_res, "414.4", "0.1")
check_eq("新疆五区占总资源量比例(%)", Q2(xj_res / tot_res * D("100")), "41.00", "0.02")
check_eq("新疆五区占可采储量比例(%)", Q2(xj_rec / tot_rec * D("100")), "35.78", "0.02")
check_eq("新疆五区占JORC储量比例(%)", Q2(xj_jorc / tot_jorc * D("100")), "35.10", "0.02")

lignite_res = sum(D(m[2]) for m in mining_areas_26h1 if "褐煤" in m[8])
lignite_rec = sum(D(m[3]) for m in mining_areas_26h1 if "褐煤" in m[8])
lignite_jorc = sum(D(m[6]) for m in mining_areas_26h1 if "褐煤" in m[8])
check_eq("纯褐煤矿区(含吐哈)保有资源量(亿吨)", lignite_res, "212.2", "0.1")
check_eq("纯褐煤矿区占总资源量比例(%)", Q2(lignite_res / tot_res * D("100")), "20.99", "0.02")
check_eq("纯褐煤矿区占可采储量比例(%)", Q2(lignite_rec / tot_rec * D("100")), "19.51", "0.02")
check_eq("乌海两焦煤区资源量/可采储量(亿吨)", sum(D(m[2]) for m in mining_areas_26h1 if m[7] == "乌海焦煤"), "10.2", "0.1")

# 储量静态可采年限（按2026调整后全年产量目标5.134亿吨）
target_prod_26 = D("5.134")
check_eq("中国标准可采静态寿命(年)", Q2(tot_rec / target_prod_26), "69.67", "0.02")
check_eq("JORC可售静态寿命(年)", Q2(tot_jorc / target_prod_26), "44.00", "0.02")

# ==============================================================================
# 4. 煤炭产销月度轨迹、煤源与定价拆分、Q3单季反推
# ==============================================================================
# 2026月度产量（百万吨，4月起并入11家标的且1-3月累计已被隐含重述为 165.5 - 40.6 = 124.9）
q1_orig_prod = D("27.4") + D("25.1") + D("28.0")
check_eq("26Q1原口径月度公告产量加总(Mt)", q1_orig_prod, "80.5", "0.01")
q1_rest_prod = D("165.5") - D("40.6")
check_eq("26Q1重述11标的后隐含产量(Mt)", q1_rest_prod, "124.9", "0.01")
check_eq("26Q1 11家并表标的贡献产量(Mt)", q1_rest_prod - q1_orig_prod, "44.4", "0.01")

# 4-11月单月产量加总校验 11M26 471.5 Mt
m4_11_prod = [D("40.6"), D("41.7"), D("42.7"), D("43.4"), D("44.1"), D("44.5"), D("45.3"), D("44.3")]
check_eq("1-11月商品煤累计产量(Mt)", q1_rest_prod + sum(m4_11_prod), "471.5", "0.01")
check_eq("26Q3单季商品煤产量(Mt)=三季报132.0", D("43.4") + D("44.1") + D("44.5"), "132.0", "0.01")
dec_needed = D("513.4") - D("471.5")
check_eq("完成2026调整目标5.134亿吨所需12月产量(Mt)", dec_needed, "41.9", "0.01")

# 26H1 & 9M26 分煤源销售量、不含税均价、毛利表校验（来源：26H1 p.22,25; 26Q3 p.9-10）
# 26H1 销量与均价
h1_sales = {
    "dyn_ltc": {"v": D("206.9"), "p": D("366")},
    "dyn_oth": {"v": D("32.3"),  "p": D("595")},
    "coke_cln": {"v": D("2.1"),  "p": D("1104")},
    "coke_raw": {"v": D("3.0"),  "p": D("478")},
    "ext":      {"v": D("55.9"), "p": D("600")},
}
m9_sales = {
    "dyn_ltc": {"v": D("311.4"), "p": D("361")},
    "dyn_oth": {"v": D("57.1"),  "p": D("614")},
    "coke_cln": {"v": D("3.0"),  "p": D("1201")},
    "coke_raw": {"v": D("4.6"),  "p": D("531")},
    "ext":      {"v": D("84.5"), "p": D("621")},
}

check_eq("26H1总销量加总(Mt)", sum(x["v"] for x in h1_sales.values()), "300.2", "0.01")
check_eq("9M26总销量加总(Mt)", sum(x["v"] for x in m9_sales.values()), "460.6", "0.01")

# 反推 26Q3 单季销量与单季不含税均价
q3_sales_vol = {}
q3_sales_asp = {}
for k in h1_sales:
    v_q3 = m9_sales[k]["v"] - h1_sales[k]["v"]
    rev_9m = m9_sales[k]["v"] * m9_sales[k]["p"]
    rev_h1 = h1_sales[k]["v"] * h1_sales[k]["p"]
    p_q3 = (rev_9m - rev_h1) / v_q3
    q3_sales_vol[k] = str(Q1(v_q3))
    q3_sales_asp[k] = str(Q1(p_q3))

check_eq("26Q3电煤长协销量(Mt)", q3_sales_vol["dyn_ltc"], "104.5", "0.1")
check_eq("26Q3其他动力煤销量(Mt)", q3_sales_vol["dyn_oth"], "24.8", "0.1")
check_eq("26Q3外购煤销量(Mt)", q3_sales_vol["ext"], "28.6", "0.1")
check_eq("26Q3电煤长协隐含均价(元/t)", q3_sales_asp["dyn_ltc"], "351.1", "0.5")
check_eq("26Q3其他动力煤隐含均价(元/t)", q3_sales_asp["dyn_oth"], "638.7", "0.5")
check_eq("26Q3焦精煤隐含均价(元/t)", q3_sales_asp["coke_cln"], "1427.3", "0.5")
check_eq("26Q3外购煤隐含均价(元/t)", q3_sales_asp["ext"], "662.0", "0.5")

# 9M26 煤炭分部产品收入/成本/毛利（合并抵销前，来源 26H1 p.25, 26Q3 p.10）
# 26H1: 自产 rev 98776, cost 57562, gp 41214 (41.7%); 外购 rev 33535, cost 31826, gp 1709 (5.1%)
# 9M26: 自产 rev 153676, cost 88486, gp 65190 (42.4%); 外购 rev 52521, cost 50237, gp 2284 (4.3%)
q3_self_rev = D("153676") - D("98776")
q3_self_cost = D("88486") - D("57562")
q3_self_gp = q3_self_rev - q3_self_cost
q3_self_gm = q3_self_gp / q3_self_rev * D("100")

q3_ext_rev = D("52521") - D("33535")
q3_ext_cost = D("50237") - D("31826")
q3_ext_gp = q3_ext_rev - q3_ext_cost
q3_ext_gm = q3_ext_gp / q3_ext_rev * D("100")

check_eq("9M26自产煤毛利占煤炭产品毛利比例(%)", Q2(D("65190") / D("67474") * D("100")), "96.61", "0.02")
check_eq("9M26外购煤收入占煤炭产品收入比例(%)", Q2(D("52521") / D("206197") * D("100")), "25.47", "0.02")
check_eq("9M26外购煤毛利占煤炭产品毛利比例(%)", Q2(D("2284") / D("67474") * D("100")), "3.39", "0.02")
check_eq("26Q3自产煤毛利率(%)", Q2(q3_self_gm), "43.65", "0.02")
check_eq("26Q3外购煤毛利率(%)", Q2(q3_ext_gm), "3.03", "0.02")

# ==============================================================================
# 5. 自产煤单位生产成本五项勾稽、26Q3反推、CAS vs IFRS 与单位销售成本对账
# ==============================================================================
unit_costs = {
    "FY23_orig": {"tot": "179.0", "mat": "30.1", "lab": "37.4", "rep": "9.1", "da": "23.7", "oth": "78.7"},
    "FY24_rest": {"tot": "180.2", "mat": "27.1", "lab": "49.2", "rep": "9.2", "da": "20.9", "oth": "73.8"},
    "FY25_orig": {"tot": "171.6", "mat": "27.7", "lab": "51.9", "rep": "8.3", "da": "22.2", "oth": "61.5"},
    "25H1_rest_cas": {"tot": "161.7", "mat": "21.5", "lab": "46.2", "rep": "6.4", "da": "19.4", "oth": "68.2"},
    "26H1_rest_cas": {"tot": "155.0", "mat": "18.5", "lab": "43.2", "rep": "5.8", "da": "20.5", "oth": "67.0"},
    "25H1_rest_ifrs": {"tot": "151.4", "mat": "21.5", "lab": "46.2", "rep": "6.4", "da": "20.3", "oth": "57.0"},
    "26H1_rest_ifrs": {"tot": "147.4", "mat": "18.5", "lab": "43.2", "rep": "5.8", "da": "21.4", "oth": "58.5"},
    "9M25_rest_cas": {"tot": "163.9", "mat": "22.2", "lab": "44.3", "rep": "6.6", "da": "19.0", "oth": "71.8"},
    "9M26_rest_cas": {"tot": "157.5", "mat": "19.3", "lab": "42.4", "rep": "6.4", "da": "21.0", "oth": "68.4"},
}

for k, v in unit_costs.items():
    s = D(v["mat"]) + D(v["lab"]) + D(v["rep"]) + D(v["da"]) + D(v["oth"])
    check_eq(f"{k}_单位生产成本五项加总", s, v["tot"], "0.1")

# 反推 26Q3 单季 CAS 单位生产成本（产量：26H1 249.9 Mt, 9M26 381.9 Mt, Q3 132.0 Mt）
p_h1, p_9m, p_q3 = D("249.9"), D("381.9"), D("132.0")
q3_unit_prod = {}
for item in ["tot", "mat", "lab", "rep", "da", "oth"]:
    val = (p_9m * D(unit_costs["9M26_rest_cas"][item]) - p_h1 * D(unit_costs["26H1_rest_cas"][item])) / p_q3
    q3_unit_prod[item] = str(Q2(val))

check_eq("26Q3反推自产煤单位生产成本(元/t)", q3_unit_prod["tot"], "162.23", "0.05")
check_eq("26Q3反推单位折旧及摊销(元/t)", q3_unit_prod["da"], "21.95", "0.05")
check_eq("26Q3反推单位其他成本(元/t)", q3_unit_prod["oth"], "71.05", "0.05")

# 自产煤单位销售成本 vs 单位生产成本（含运杂/洗选差）
# 26H1 CAS: 57562 / 244.3 = 235.62 元/t; 26H1 IFRS: 55637 / 244.3 = 227.74 元/t
# 9M26 CAS: 88486 / 376.1 = 235.27 元/t; 26Q3 CAS: 30924 / 131.8 = 234.63 元/t
u_sell_26h1_cas = D("57562") / D("244.3")
u_sell_26h1_ifrs = D("55637") / D("244.3")
u_sell_9m26_cas = D("88486") / D("376.1")
u_sell_q3_cas = q3_self_cost / D("131.8")

check_eq("26H1自产煤CAS单位销售成本(元/t)", Q2(u_sell_26h1_cas), "235.62", "0.02")
check_eq("26H1自产煤IFRS单位销售成本(元/t)", Q2(u_sell_26h1_ifrs), "227.74", "0.02")
check_eq("9M26自产煤CAS单位销售成本(元/t)", Q2(u_sell_9m26_cas), "235.27", "0.02")
check_eq("26Q3自产煤CAS单位销售成本(元/t)", Q2(u_sell_q3_cas), "234.63", "0.02")
check_eq("9M26自产煤销售成本与生产成本之差(洗选外运港杂等,元/t)", Q2(u_sell_9m26_cas - D("157.5")), "77.77", "0.02")
check_eq("26H1单位生产成本CAS-IFRS差(元/t)", D("155.0") - D("147.4"), "7.6", "0.1")
check_eq("26H1单位销售成本CAS-IFRS差(元/t)", Q2(u_sell_26h1_cas - u_sell_26h1_ifrs), "7.88", "0.02")
# 专项储备 26H1 净增 19.75 亿（45.81 - 26.06）折合 249.9 Mt 为 7.90 元/t！与 7.6~7.88 元/t 严丝合缝！
spec_res_net_h1 = D("45.81") - D("26.06")
check_eq("26H1专项储备净增额(亿元)", spec_res_net_h1, "19.75", "0.01")
check_eq("26H1专项储备净增折吨煤差(亿元/249.9Mt)", Q2(spec_res_net_h1 * D("100") / D("249.9")), "7.90", "0.02")

# ==============================================================================
# 6. 2027E 煤炭分部条件敏感性矩阵（2 × 4×4，不赋主观概率）
# ==============================================================================
# 校准基准：9M26 自产煤年化销量 = 376.1 * 4/3 = 501.47 Mt -> 取基准 5.00 亿吨
# 9M26 自产煤综合不含税售价 = 153676 / 376.1 = 408.60 元/t
# 9M26 自产煤单位销售成本 = 235.27 元/t -> 取基准 235 元/t
# 9M26 自产煤年化毛利 = 651.90 * 4/3 = 869.20 亿
base_asp_9m26 = D("153676") / D("376.1")
base_gp_ann = D("651.90") * D("4") / D("3")
check_eq("9M26自产煤不含税综合均价(元/t)", Q2(base_asp_9m26), "408.60", "0.02")
check_eq("9M26自产煤年化毛利基准(亿元)", Q2(base_gp_ann), "869.20", "0.02")

# 矩阵A：自产销量 [4.80, 5.00, 5.20, 5.40 亿t] × 综合均价 [360, 400, 440, 480 元/t]（固定单位销售成本 235 元/t）
# 附归母弹性折算：煤炭税后及扣少数股东经验留存系数（所得税约21.6%，少数股东比例按9M26 18.6%或煤炭子公司约15% -> 税后归母留存率取 0.65，仅作条件弹性参照）
ret_coef = D("0.65")
vols_a = [D("4.80"), D("5.00"), D("5.20"), D("5.40")]
prices_a = [D("360"), D("400"), D("440"), D("480")]
matrix_a = []
for v in vols_a:
    row = []
    for p in prices_a:
        gp = v * (p - D("235"))
        d_gp = gp - base_gp_ann
        d_np_p = d_gp * ret_coef
        row.append({
            "vol": str(v), "price": str(p),
            "gp_yi": str(Q2(gp)),
            "delta_gp_yi": str(Q2(d_gp)),
            "delta_npp_est_yi": str(Q2(d_np_p)),
        })
    matrix_a.append(row)

# 矩阵B：单位销售成本 [220, 235, 250, 265 元/t] × 综合均价 [360, 400, 440, 480 元/t]（固定 5.00 亿吨）
costs_b = [D("220"), D("235"), D("250"), D("265")]
matrix_b = []
for c in costs_b:
    row = []
    for p in prices_a:
        gp = D("5.00") * (p - c)
        gm_pct = (p - c) / p * D("100")
        d_gp = gp - base_gp_ann
        row.append({
            "cost": str(c), "price": str(p),
            "gp_yi": str(Q2(gp)),
            "gm_pct": str(Q2(gm_pct)),
            "delta_gp_yi": str(Q2(d_gp)),
        })
    matrix_b.append(row)

check_eq("矩阵A基准格(5.00亿t,400元/t)自产毛利(亿元)", matrix_a[1][1]["gp_yi"], "825.00", "0.01")
check_eq("矩阵A高景气格(5.40亿t,480元/t)自产毛利(亿元)", matrix_a[3][3]["gp_yi"], "1323.00", "0.01")
check_eq("矩阵B高压成本格(265元/t,360元/t)毛利率(%)", matrix_b[3][0]["gm_pct"], "26.39", "0.02")

# ==============================================================================
# 输出与汇总检验
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = len(checks) - passed

result = {
    "meta": {
        "company": "中国神华 (601088.SH / 01088.HK)",
        "chapter": "第1章：1,336亿重组拆壳、煤炭资源底盘与电煤长协成本穿透",
        "benchmark_date": "2026-12-24",
        "total_checks": len(checks),
        "passed": passed,
        "failed": failed,
    },
    "deal_summary": {
        "book_eq_yi": str(Q2(sum_book_eq / D("10000"))),
        "eval_100pct_yi": str(Q2(sum_eval_100 / D("10000"))),
        "base_price_yi": str(Q2(sum_base / D("10000"))),
        "post_inj_yi": str(Q2(sum_post_inj / D("10000"))),
        "final_price_yi": str(Q2(sum_final / D("10000"))),
        "share_pay_yi": str(Q2(sum_share / D("10000"))),
        "cash_pay_yi": str(Q2(sum_cash / D("10000"))),
        "consol_11_acct_cost_yi": str(Q2(acct_cost_11)),
        "consol_11_premium_yi": str(Q2(consol_premium_yi)),
        "jinshen_49_yi": str(Q2(jinshen_final)),
        "consol_coal_cap_mt": str(consol_coal_cap),
        "total_coal_cap_mt": str(sum_coal_cap),
        "targets_metrics": target_metrics,
    },
    "performance_commitments": {
        "committed_price_yi": str(Q2(sum_cov_price / D("10000"))),
        "non_committed_price_yi": str(Q2(non_cov_price / D("10000"))),
        "coverage_ratio_pct": str(Q2(cov_ratio)),
        "mining_3y_profit_yi": str(Q2(sum_3y_m_profit / D("10000"))),
        "mining_6y_profit_yi": str(Q2(sum_6y_m_profit / D("10000"))),
        "equity_intangible_3y_yi": str(Q2(sum_3y_ei_profit / D("10000"))),
        "total_committed_profit_yi": str(Q2(tot_committed_profit / D("10000"))),
        "annualized_committed_profit_yi": str(Q2(ann_committed_profit / D("10000"))),
        "y2026_mining_6y_loss_yi": str(Q2(y26_mining_6y / D("10000"))),
        "y2026_all_committed_profit_yi": str(Q2(y26_tot / D("10000"))),
    },
    "reserves_26h1": {
        "total_resource_100mt": str(tot_res),
        "total_recoverable_100mt": str(tot_rec),
        "total_proved_100mt": str(tot_prv),
        "total_probable_100mt": str(tot_prb),
        "total_jorc_100mt": str(tot_jorc),
        "xinjiang_resource_100mt": str(xj_res),
        "xinjiang_resource_pct": str(Q2(xj_res / tot_res * D("100"))),
        "xinjiang_recoverable_100mt": str(xj_rec),
        "xinjiang_recoverable_pct": str(Q2(xj_rec / tot_rec * D("100"))),
        "xinjiang_jorc_100mt": str(xj_jorc),
        "xinjiang_jorc_pct": str(Q2(xj_jorc / tot_jorc * D("100"))),
        "lignite_resource_100mt": str(lignite_res),
        "lignite_resource_pct": str(Q2(lignite_res / tot_res * D("100"))),
        "lignite_recoverable_100mt": str(lignite_rec),
        "lignite_recoverable_pct": str(Q2(lignite_rec / tot_rec * D("100"))),
        "static_life_gb_yrs": str(Q2(tot_rec / target_prod_26)),
        "static_life_jorc_yrs": str(Q2(tot_jorc / target_prod_26)),
    },
    "sales_and_cost": {
        "q1_orig_prod_mt": str(q1_orig_prod),
        "q1_rest_prod_mt": str(q1_rest_prod),
        "q1_11targets_prod_mt": str(q1_rest_prod - q1_orig_prod),
        "m11_26_prod_mt": "471.5",
        "dec_26_needed_mt": str(dec_needed),
        "q3_sales_vol_mt": q3_sales_vol,
        "q3_sales_asp": q3_sales_asp,
        "q3_self_rev_m": str(q3_self_rev),
        "q3_self_cost_m": str(q3_self_cost),
        "q3_self_gp_m": str(q3_self_gp),
        "q3_self_gm_pct": str(Q2(q3_self_gm)),
        "q3_ext_rev_m": str(q3_ext_rev),
        "q3_ext_cost_m": str(q3_ext_cost),
        "q3_ext_gp_m": str(q3_ext_gp),
        "q3_ext_gm_pct": str(Q2(q3_ext_gm)),
        "q3_unit_prod_cost": q3_unit_prod,
        "unit_sell_cost_26h1_cas": str(Q2(u_sell_26h1_cas)),
        "unit_sell_cost_26h1_ifrs": str(Q2(u_sell_26h1_ifrs)),
        "unit_sell_cost_9m26_cas": str(Q2(u_sell_9m26_cas)),
        "unit_sell_cost_26q3_cas": str(Q2(u_sell_q3_cas)),
        "base_asp_9m26_self": str(Q2(base_asp_9m26)),
        "base_gp_ann_yi": str(Q2(base_gp_ann)),
    },
    "sensitivity_matrices": {
        "matrix_a_vol_x_price": matrix_a,
        "matrix_b_cost_x_price": matrix_b,
    },
    "checks": checks,
}

out_dir = os.path.dirname(os.path.abspath(__file__))
out_path = os.path.join(out_dir, "中国神华_第一章重组拆壳与煤炭底盘复算_20261227.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"Checks: {passed}/{len(checks)} passed, {failed} failed")
if failed:
    for c in checks:
        if not c["ok"]:
            print("FAIL:", c)
    raise SystemExit(1)
print(f"Saved: {out_path}")
