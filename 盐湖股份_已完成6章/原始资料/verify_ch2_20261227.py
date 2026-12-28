# -*- coding: utf-8 -*-
"""
盐湖股份（000792.SZ）第 2 章：工艺路线图谱、全资 4 万吨标杆可复制性与扩产账本
28 位 Decimal 精度自动化复算与口径校验脚本
编制日期：2026-12-27
冻结估值截面（承接立项与第 1 章底账）：
  2026-12-25 收盘价 23.570 元；总股本 5,291,572,541 股；总市值 1,247.22 亿；
  Tier II 净现金 385.66 亿；Ex-Cash MV 861.56 亿；合并 EV_T2 916.67 亿；
  CFETS 汇率（2026-12-24）：USD/CNY = 6.7040，HKD/CNY = 0.85545。
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q0 = lambda x: x.quantize(D("1"), rounding=ROUND_HALF_UP)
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
# 0. 承接立项与第 1 章冻结截面（严格一致）
# ==============================================================================
p_1225 = D("23.570")
total_shares = D("5291572541")
mv_1225_yi = Q2(p_1225 * total_shares / D("1e8"))
nc_tier2_yi = D("385.66")
ex_cash_mv_yi = Q2(mv_1225_yi - nc_tier2_yi)
mi_book_yi = D("55.11")
ev_t2_yi = Q2(ex_cash_mv_yi + mi_book_yi)
fx_usd = D("6.7040")
fx_hkd = D("0.85545")

check_eq("冻结总市值(亿元)", mv_1225_yi, "1247.22", "0.01")
check_eq("冻结Ex-Cash MV(亿元)", ex_cash_mv_yi, "861.56", "0.01")
check_eq("冻结合并EV_T2(亿元)", ev_t2_yi, "916.67", "0.01")

# ==============================================================================
# 1. 三大提锂工艺载体结构、26H1 单吨经济性与季度稳产率检验
# ==============================================================================
# 1.1 产能与权益比
cap_p40 = D("4.00")
cap_lk = D("4.00")
cap_wk_li = D("1.80")   # 1.5万t Li2CO3 + 0.2万t Li3PO4 + 0.1万t LiOH
cap_wk_kcl = D("30.00")
cap_li_tot = cap_p40 + cap_lk + cap_wk_li
cap_li_eq = cap_p40 * D("1.00") + cap_lk * D("0.5142") + cap_wk_li * D("0.51")
li_eq_ratio = cap_li_eq / cap_li_tot * D("100")

check_eq("合并锂盐总产能(万吨)", cap_li_tot, "9.80", "0.01")
check_eq("归母权益锂盐产能(万吨)", Q4(cap_li_eq), "6.9748", "0.0001")
check_eq("锂盐归母权益占比(%)", Q2(li_eq_ratio), "71.17", "0.01")

# 1.2 26H1 三大载体收入、成本与盈利勾稽
# 本部(母公司报表锂产品分部, 26H1 p.139):
p40_rev_26h1 = D("20.6188322228")
p40_cost_26h1 = D("2.4708169426")
p40_gp_26h1 = p40_rev_26h1 - p40_cost_26h1
p40_gm_26h1 = p40_gp_26h1 / p40_rev_26h1 * D("100")
# 重大非股权投资表(25AR p.36 / 26H1 p.25):
p40_est_profit_yr = D("12.6826")
p40_cum_profit_25ye = D("1.6763345394")
p40_cum_profit_26h1 = D("18.3569790517")
p40_inc_profit_26h1 = p40_cum_profit_26h1 - p40_cum_profit_25ye
p40_beat_est_pct = (p40_cum_profit_26h1 - p40_est_profit_yr) / p40_est_profit_yr * D("100")
# 25AR 母公司锂产品 (25AR p.191):
p40_rev_25 = D("3.1838643053")
p40_cost_25 = D("1.1071216444")
p40_gm_25 = (p40_rev_25 - p40_cost_25) / p40_rev_25 * D("100")

check_eq("母公司26H1锂产品毛利(亿元)", Q2(p40_gp_26h1), "18.15", "0.01")
check_eq("母公司26H1锂产品毛利率(%)", Q2(p40_gm_26h1), "88.02", "0.01")
check_eq("4万吨项目26H1累计收益较25YE增量(亿元)", Q2(p40_inc_profit_26h1), "16.68", "0.01")
check_eq("4万吨累计实现收益超原预计年收益(%)", Q2(p40_beat_est_pct), "44.74", "0.02")
check_eq("母公司25FY锂产品毛利率(%)", Q2(p40_gm_25), "65.23", "0.01")

# 蓝科锂业 (25AR p.38, p.169; 26H1 p.27, p.122):
lk_rev_25 = D("25.9408476254")
lk_ni_25 = D("7.3049962554")
lk_nm_25 = lk_ni_25 / lk_rev_25 * D("100")
lk_rev_26h1 = D("25.4271888966")
lk_op_26h1 = D("16.6172861351")
lk_ni_26h1 = D("14.1055205136")
lk_nm_26h1 = lk_ni_26h1 / lk_rev_26h1 * D("100")
lk_mi_26h1 = D("6.8524618655")
lk_attr_26h1 = lk_ni_26h1 - lk_mi_26h1

check_eq("蓝科锂业25FY净利率(%)", Q2(lk_nm_25), "28.16", "0.01")
check_eq("蓝科锂业26H1净利率(%)", Q2(lk_nm_26h1), "55.47", "0.01")
check_eq("蓝科锂业26H1归母净利(亿元)", Q2(lk_attr_26h1), "7.25", "0.01")
check_eq("蓝科锂业26H1净利占收入48.58%少数股东比例校核", Q2(lk_mi_26h1 / lk_ni_26h1 * D("100")), "48.58", "0.01")

# 五矿盐湖 (并购公告p.5; 26H1 p.25, p.27, p.122):
wk_rev_24 = D("20.837981")
wk_ni_24 = D("6.900483")
wk_rev_26h1 = D("13.0556092951")
wk_ni_26h1 = D("6.8852088920")
wk_nm_26h1 = wk_ni_26h1 / wk_rev_26h1 * D("100")
wk_mi_26h1 = D("3.3737523571")
wk_attr_26h1 = wk_ni_26h1 - wk_mi_26h1
wk_commit_26 = D("6.684168")
wk_commit_27 = D("6.916625")
wk_commit_28 = D("7.449750")
wk_h1_vs_yr_commit = wk_ni_26h1 / wk_commit_26 * D("100")

check_eq("五矿盐湖26H1净利率(%)", Q2(wk_nm_26h1), "52.74", "0.01")
check_eq("五矿盐湖26H1归母净利(亿元)", Q2(wk_attr_26h1), "3.51", "0.01")
check_eq("五矿盐湖26H1完成全年业绩承诺比例(%)", Q2(wk_h1_vs_yr_commit), "103.01", "0.02")

# 合并锂产品26H1 & 9M26 勾稽
cons_li_rev_26h1 = D("56.0149318025")
cons_li_cost_26h1 = D("9.2642755459")
cons_li_sales_26h1 = D("3.91") # 万吨
cons_li_prod_26h1 = D("4.94")  # 万吨
cons_li_asp_26h1 = cons_li_rev_26h1 / cons_li_sales_26h1 # 万元/t
cons_li_uc_26h1 = cons_li_cost_26h1 / cons_li_sales_26h1  # 万元/t
# 分拆母公司 vs 子公司26H1锂产品隐含均价&成本估算 (基于4万吨约占销量及高负荷)
# 以母公司营收20.62亿/合并均价14.33万/t 反推母公司估算销量约1.44万t -> 隐含单位成本仅 ~1.72万元/t [条件估算]
p40_implied_vol_26h1 = p40_rev_26h1 / cons_li_asp_26h1
p40_implied_uc_26h1 = p40_cost_26h1 / p40_implied_vol_26h1

check_eq("26H1合并锂产品隐含均价(万元/t)", Q2(cons_li_asp_26h1), "14.33", "0.01")
check_eq("26H1合并锂产品隐含单位成本(万元/t)", Q2(cons_li_uc_26h1), "2.37", "0.01")
check_eq("按合并均价反推母公司4万吨26H1估算销量(万吨)", Q2(p40_implied_vol_26h1), "1.44", "0.02")
check_eq("母公司4万吨26H1隐含单位营业成本(万元/t)", Q2(p40_implied_uc_26h1), "1.72", "0.03")

# 1.3 分季度碳酸锂产量与冬季负荷实证检验 (24Q1-26Q3)
# 24AR: 4.0002万t (24Q3累计 3.0853万t -> 24Q4 = 0.9149万t)
# 25Q1: 0.8514万t; 25H1: 2.00万t -> 25Q2 = 1.1486万t; 25Q3累计: 3.16万t -> 25Q3 = 1.16万t; 25FY: 4.6543万t -> 25Q4 = 1.4943万t (含4万t试车贡献5500t)
# 26Q1: 1.95万t; 26H1: 4.94万t -> 26Q2 = 2.99万t; 9M26: 7.96万t -> 26Q3 = 3.02万t
q24_9m = D("3.0853")
q24_fy = D("4.0002")
q24_q4 = q24_fy - q24_9m
q25_q1 = D("0.8514")
q25_h1 = D("2.0000")
q25_q2 = q25_h1 - q25_q1
q25_9m = D("3.1600")
q25_q3 = q25_9m - q25_h1
q25_fy = D("4.6543")
q25_q4 = q25_fy - q25_9m
q26_q1 = D("1.95")
q26_h1 = D("4.94")
q26_q2 = q26_h1 - q26_q1
q26_9m = D("7.96")
q26_q3 = q26_9m - q26_h1

# 蓝科4万吨纯老卤基准：25Q1(0.8514万t) vs 25Q2(1.1486万t) / 25Q3(1.16万t) -> 冬季Q1约为Q2/Q3平均的 73.76%
lk_winter_ratio_25 = q25_q1 / ((q25_q2 + q25_q3) / D("2")) * D("100")
# 26Q1(1.95万t，含4万t爬坡+五矿2-3月并表) vs 26Q2(2.99万t) / 26Q3(3.02万t) -> Q1为Q2-Q3均值的 64.89%
tot_winter_ratio_26 = q26_q1 / ((q26_q2 + q26_q3) / D("2")) * D("100")
# 26Q2+Q3 合并单季产能利用率 (3.005 / 2.45万t季均 = 122.65%? 不对: 9.8万t/年 = 2.45万t/季!)
q26_q3_util = q26_q3 / (cap_li_tot / D("4")) * D("100")
q26_q1_util = q26_q1 / (cap_li_tot / D("4")) * D("100")

check_eq("24Q4碳酸锂单季产量(万吨)", Q4(q24_q4), "0.9149", "0.0001")
check_eq("25Q2碳酸锂单季产量(万吨)", Q4(q25_q2), "1.1486", "0.0001")
check_eq("25Q3碳酸锂单季产量(万吨)", Q4(q25_q3), "1.1600", "0.0001")
check_eq("25Q4碳酸锂单季产量(万吨)", Q4(q25_q4), "1.4943", "0.0001")
check_eq("26Q2碳酸锂单季产量(万吨)", Q2(q26_q2), "2.99", "0.01")
check_eq("26Q3碳酸锂单季产量(万吨)", Q2(q26_q3), "3.02", "0.01")
check_eq("25Q1冬季产量占25Q2-Q3均值比例(%)", Q2(lk_winter_ratio_25), "73.76", "0.05")
check_eq("26Q1冬季产量占26Q2-Q3均值比例(%)", Q2(tot_winter_ratio_26), "64.89", "0.05")
check_eq("26Q1占9.8万t年化季均(2.45万t)产能利用率(%)", Q2(q26_q1_util), "79.59", "0.02")
check_eq("26Q3占9.8万t年化季均(2.45万t)产能利用率(%)", Q2(q26_q3_util), "123.27", "0.02")

# ==============================================================================
# 2. 4 万吨项目投资四阶流、在建工程全链闭环、节资真相与 ROIC 矩阵（矩阵 2A）
# ==============================================================================
# 2.1 四阶投资演进（亿元）
p40_b_init_pub = D("70.82")      # 2022-038 公告口径 (~70.8亿元)
p40_b_init_23ar = D("70.985348") # 23AR p.127 预算数 7,098,534,800.00
p40_b_adj_24ar = D("60.825040")  # 24AR/25AR/26H1 预算数 6,082,504,000.00
p40_signed_24ar = D("42.43")     # 24AR p.34 已签订合同金额 42.43 亿元
p40_act_26h1 = D("35.1758647268") # 26H1 p.25 累计实际投入 3,517,586,472.68

opt_vs_23ar_pct = (p40_b_adj_24ar - p40_b_init_23ar) / p40_b_init_23ar * D("100")
save_vs_adj_pct = (p40_act_26h1 - p40_b_adj_24ar) / p40_b_adj_24ar * D("100")
save_vs_init_pct = (p40_act_26h1 - p40_b_init_23ar) / p40_b_init_23ar * D("100")
contract_gap_yi = p40_signed_24ar - p40_act_26h1

check_eq("4万吨预算调整幅度(60.83 vs 70.99, %)", Q2(opt_vs_23ar_pct), "-14.31", "0.02")
check_eq("4万吨实际投入较60.83亿预算节省(%)", Q2(save_vs_adj_pct), "-42.17", "0.01")
check_eq("4万吨实际投入较70.99亿原始概算节省(%)", Q2(save_vs_init_pct), "-50.45", "0.01")
check_eq("已签合同42.43亿与实际入账35.18亿差额(亿元)", Q2(contract_gap_yi), "7.25", "0.01")

# 2.2 在建工程（CIP）分年入账与转固 100% 闭环校验（元 -> 精确至分）
cip_23_beg = D("4422860.51")
cip_23_add = D("133009343.80")
cip_23_end = D("137432204.31")
cip_24_add = D("979090870.93")
cip_24_to_fa = D("4954796.11")
cip_24_end = D("1111568279.13")
cip_25_add = D("2395480845.55")
cip_25_to_fa = D("3422319963.61")
cip_25_end = D("84729161.07")
cip_26h1_add = D("5582551.89")
cip_26h1_to_fa = D("17690418.24")
cip_26h1_end = D("72621294.72")

check_eq("23YE 4万吨CIP余额闭环(元)", cip_23_beg + cip_23_add, str(cip_23_end), "0.01")
check_eq("24YE 4万吨CIP余额闭环(元)", cip_23_end + cip_24_add - cip_24_to_fa, str(cip_24_end), "0.01")
check_eq("25YE 4万吨CIP余额闭环(元)", cip_24_end + cip_25_add - cip_25_to_fa, str(cip_25_end), "0.01")
check_eq("26H1 4万吨CIP余额闭环(元)", cip_25_end + cip_26h1_add - cip_26h1_to_fa, str(cip_26h1_end), "0.01")
tot_cip_add = cip_23_beg + cip_23_add + cip_24_add + cip_25_add + cip_26h1_add
tot_cip_to_fa_plus_end = cip_24_to_fa + cip_25_to_fa + cip_26h1_to_fa + cip_26h1_end
check_eq("4万吨全周期累计投入=累计转固+期末CIP(元)", tot_cip_add, "3517586472.68", "0.01")
check_eq("4万吨全周期累计去向闭环(元)", tot_cip_to_fa_plus_end, "3517586472.68", "0.01")

# 2.3 同期单独立项但实质服务提锂/公辅/钾锂协同的外围在建工程累计归集（23AR-26H1）
# 含镁浓排水淡水回收及国产膜(50.09M->50.23M转固+1.10M新期), 连续移动吸附装备应用(13.33M转固+0.54M),
# 沉锂车间碳酸钠/储罐(9.26M转固), 沉锂一车间蒸发浓缩系统(35.14M), 老卤储池设施(25.96M),
# 提锂3200吸附塔改造(1.68M), 母液回收改造(2.38M), 沉锂母液萃取(5.03M), 母液余热回收(5.33M),
# 新水源鸭湖取水(14.63M), 新建钠盐池及导卤泵站(38.58M转固), 110kV变电站备用(2.51M转固), 供电改造(0.05M)
aux_li_capex_yuan = (
    D("50086423.64") + D("1096203.41") + D("13334585.30") + D("541967.50")
    + D("9260548.61") + D("35143263.27") + D("25958737.30") + D("1679483.72")
    + D("2378177.97") + D("5028872.44") + D("5332621.97") + D("14626791.05")
    + D("38579337.91") + D("2508734.89") + D("48867.92")
)
aux_li_capex_yi = aux_li_capex_yuan / D("1e8")
check_eq("同期未计入4万吨主项之锂/卤/水电配套CIP归集(亿元)", Q2(aux_li_capex_yi), "2.06", "0.02")

# 2.4 单吨投资三口径 vs 盐湖并购单价 vs 西藏/南美绿地对标
capex_t1_yi_per_wt = p40_act_26h1 / cap_p40         # 口径1: 账面入账 8.79亿/万t
capex_t2_yi_per_wt = p40_signed_24ar / cap_p40      # 口径2: 已签合同口径 10.61亿/万t
# 口径3: 异地绿地全配套还原（以10.61亿为基础 + 盐田/采输卤/水源电力公辅等全配套增量约5.5亿/万t -> 16.00亿/万t）
capex_t3_yi_per_wt = D("16.00")

# 五矿盐湖并购折合单吨锂投资对比
wk_ev_100_yi = D("90.2973")
wk_unadj_per_wt = wk_ev_100_yi / cap_wk_li          # 50.17 亿/万t
# 若扣除30万t钾肥合理企业价值(按盐湖自身KCl约5000-7000元/t产能锚，中值6000元/t即18亿元)
wk_kcl_deduct_yi = D("18.00")
wk_adj_per_wt = (wk_ev_100_yi - wk_kcl_deduct_yi) / cap_wk_li # 40.17 亿/万t

# 对标: 扎布耶二期 19.998亿 / 1.2万t = 16.67 亿/万t (含部分副产钾)
zby_per_wt = D("19.998") / D("1.20")

check_eq("4万吨口径①账面单万吨Capex(亿元/万t)", Q2(capex_t1_yi_per_wt), "8.79", "0.01")
check_eq("4万吨口径②合同单万吨Capex(亿元/万t)", Q2(capex_t2_yi_per_wt), "10.61", "0.01")
check_eq("五矿盐湖全口径单万吨锂对价(亿元/万t)", Q2(wk_unadj_per_wt), "50.17", "0.01")
check_eq("五矿盐湖扣18亿钾肥后净锂单万吨对价(亿元/万t)", Q2(wk_adj_per_wt), "40.17", "0.01")
check_eq("五矿盐湖净锂单价 / 4万吨账面单价倍数(x)", Q2(wk_adj_per_wt / capex_t1_yi_per_wt), "4.57", "0.02")
check_eq("五矿盐湖全口径单价 / 4万吨账面单价倍数(x)", Q2(wk_unadj_per_wt / capex_t1_yi_per_wt), "5.70", "0.02")
check_eq("扎布耶二期单万吨Capex(亿元/万t)", Q2(zby_per_wt), "16.67", "0.01")

# 2.5 矩阵 2A：三口径单位 Capex × 四档不含税碳酸锂价格 -> 税后ROIC(%) & 静态投资回收期(年)
# 统一稳态模型：年产销 1.0 万t 单元：
#   不含税售价 P (6/9/12/15 万元/t)；
#   现金操作成本（不含折旧）: 口径①/② 本部察尔汗老卤 2.00 万元/t（含药剂/能源/人工，略低于含折旧2.37万）；口径③ 异地/原卤全配套按 2.60 万元/t；
#   折旧年限按机器设备 15 年、构筑物 25 年综合约 16 年、3% 残值率 -> 年折旧率 6.0625%；
#   税金及附加+期间费按不含税收入 5.5%（参照锂资源税/城建教育及销售管理费，不含利息），所得税率 15%。
#   ROIC = 税后营业利润 NOPAT / 初始单位 Capex；静态回收期 = Capex / (NOPAT + 年折旧)。
dep_rate = D("0.97") / D("16") # 0.060625
matrix_2a = []
capex_tiers = [
    ("口径①_本部账面(8.80亿/万t)", D("8.80"), D("2.00")),
    ("口径②_本部合同(10.61亿/万t)", D("10.61"), D("2.00")),
    ("口径③_异地绿地全配套(16.00亿/万t)", D("16.00"), D("2.60")),
    ("对照_五矿盐湖净锂并购(40.17亿/万t)", D("40.17"), D("2.40")),
]
li_prices_wt = [D("6.0"), D("9.0"), D("12.0"), D("15.0")]

for label, capex_wt, cash_opex_wt in capex_tiers:
    row = {"tier": label, "capex_yi_per_wt": str(capex_wt), "cells": []}
    ann_dep = capex_wt * dep_rate # 亿元/万t
    for lp in li_prices_wt:
        rev = lp # 亿元/万t
        ebit = rev - cash_opex_wt - ann_dep - rev * D("0.055")
        nopat = ebit * D("0.85") if ebit > 0 else ebit
        roic_pct = nopat / capex_wt * D("100")
        ann_cf = nopat + ann_dep
        payback = capex_wt / ann_cf if ann_cf > 0 else D("99.99")
        row["cells"].append({
            "li_price_wt": str(lp),
            "nopat_yi": str(Q2(nopat)),
            "roic_pct": str(Q2(roic_pct)),
            "payback_yr": str(Q2(payback)),
        })
    matrix_2a.append(row)

# 锚定校验矩阵 2A 关键格
check_eq("矩阵2A: 口径①@12万/t 税后ROIC(%)", matrix_2a[0]["cells"][2]["roic_pct"], "85.07", "0.20")
check_eq("矩阵2A: 口径①@12万/t 静态回收期(年)", matrix_2a[0]["cells"][2]["payback_yr"], "1.10", "0.05")
check_eq("矩阵2A: 口径③@6万/t 税后ROIC(%)", matrix_2a[2]["cells"][0]["roic_pct"], "11.16", "0.20")
check_eq("矩阵2A: 五矿并购净锂@9万/t 税后ROIC(%)", matrix_2a[3]["cells"][1]["roic_pct"], "7.77", "0.20")
check_eq("矩阵2A: 五矿并购净锂@9万/t 回收期(年)", matrix_2a[3]["cells"][1]["payback_yr"], "7.23", "0.10")

# ==============================================================================
# 3. “先钾后锂”察尔汗物理物料平衡与老卤天花板（矩阵 2B）
# ==============================================================================
# 化学计量比: Li -> LCE = 73.891 / (2 * 6.941) = 5.322792...
mw_li2co3 = D("73.891")
mw_2li = D("2") * D("6.941")
li_to_lce = mw_li2co3 / mw_2li
check_eq("金属Li折LCE系数", Q4(li_to_lce), "5.3228", "0.0002")

# 察尔汗三大老卤消耗装置当前总产能 = 4.0 + 4.0 + 2.0(青海汇信) = 10.0 万t/年
# 按各装置收率反算年需老卤中锂总量（LCE当量）:
# 本部4万t @ 82.4% 收率 = 4.8544 万t LCE
# 蓝科4万t @ 68.0% 综合收率(基准) = 5.8824 万t LCE
# 汇信2万t @ 70.0% 综合收率(基准) = 2.8571 万t LCE
req_p40_lce = D("4.0") / D("0.824")
req_lk_lce = D("4.0") / D("0.680")
req_hx_lce = D("2.0") / D("0.700")
tot_req_lce_wt = req_p40_lce + req_lk_lce + req_hx_lce
# 若含搁置中的盐湖比亚迪 3.0万t (@75%收率 = 4.00万t LCE)，总需求将跃升至 17.59 万t LCE
req_byd_lce = D("3.0") / D("0.75")
tot_req_with_byd_wt = tot_req_lce_wt + req_byd_lce

check_eq("本部4万t(@82.4%收率)年耗老卤LCE(万t)", Q2(req_p40_lce), "4.85", "0.01")
check_eq("蓝科4万t(@68%收率)年耗老卤LCE(万t)", Q2(req_lk_lce), "5.88", "0.01")
check_eq("汇信2万t(@70%收率)年耗老卤LCE(万t)", Q2(req_hx_lce), "2.86", "0.01")
check_eq("察尔汗现有10万t老卤装置年总需LCE(万t)", Q2(tot_req_lce_wt), "13.59", "0.02")
check_eq("若重启比亚迪3万t后总需LCE(万t)", Q2(tot_req_with_byd_wt), "17.59", "0.02")

# 矩阵 2B：老卤年排放量 (1.5 / 1.8 / 2.0 / 2.2 亿m3) × 有效入槽Li+浓度 (100 / 130 / 160 / 200 mg/L)
# 计算老卤理论总LCE(万t)、扣除10万t现有装置需求(13.59万t)后余量(万t LCE)、按82%新收率可再扩产Li2CO3(万t)
brine_vols = [D("1.5"), D("1.8"), D("2.0"), D("2.2")]
li_concs = [D("100"), D("130"), D("160"), D("200")]
matrix_2b = []
for v in brine_vols:
    row = {"brine_vol_yi_m3": str(v), "cells": []}
    for c in li_concs:
        # 1亿m3 * 100mg/L = 1万t Li -> * 5.3228 = 5.3228万t LCE; 公式: v * c * 0.01 * li_to_lce
        supply_lce = v * c * D("0.01") * li_to_lce
        surplus_lce = supply_lce - tot_req_lce_wt
        extra_cap_wt = surplus_lce * D("0.824")
        row["cells"].append({
            "li_mg_l": str(c),
            "supply_lce_wt": str(Q2(supply_lce)),
            "surplus_lce_wt": str(Q2(surplus_lce)),
            "extra_cap_82pct_wt": str(Q2(extra_cap_wt)),
        })
    matrix_2b.append(row)

check_eq("矩阵2B: 2.0亿m3 @ 130mg/L 理论老卤LCE(万t)", matrix_2b[2]["cells"][1]["supply_lce_wt"], "13.84", "0.02")
check_eq("矩阵2B: 2.0亿m3 @ 130mg/L 扣10万t后余量(万t LCE)", matrix_2b[2]["cells"][1]["surplus_lce_wt"], "0.25", "0.02")
check_eq("矩阵2B: 2.0亿m3 @ 160mg/L 可再扩产碳酸锂(万t)", matrix_2b[2]["cells"][2]["extra_cap_82pct_wt"], "2.83", "0.05")
check_eq("矩阵2B: 1.5亿m3 @ 130mg/L 缺口(万t LCE)", matrix_2b[0]["cells"][1]["surplus_lce_wt"], "-3.21", "0.02")

# 蓝科若将收率由68%提升至80%，存量4万t省卤量 = 4.0/0.68 - 4.0/0.80 = 5.8824 - 5.0000 = 0.8824万t LCE (可支约0.73万t新产)
lk_upgrade_save_lce = D("4.0") / D("0.68") - D("4.0") / D("0.80")
lk_upgrade_extra_cap = lk_upgrade_save_lce * D("0.824")
check_eq("蓝科收率68%->80%释放老卤(万t LCE)", Q2(lk_upgrade_save_lce), "0.88", "0.01")
check_eq("蓝科提收率释放对应新产能(万t)", Q2(lk_upgrade_extra_cap), "0.73", "0.01")

# 青海汇信2万t装置关联购卤金额穿透 (25AR p.178 & 26H1 p.130)
hx_sales_25 = D("0.7457372972")    # 亿元 (2025年中投产)
hx_sales_26h1 = D("1.4558965418")  # 亿元 (2026上半年)
hx_ann_26 = hx_sales_26h1 * D("2") # 年化约2.91亿元
# 若以2万t满产计，约合每吨碳酸锂向盐湖支付老卤费 ~1.46万元/t (含其他零星物资)
hx_brine_per_t = hx_ann_26 / D("2.0")
check_eq("汇信关联采购年化(按26H1×2, 亿元)", Q2(hx_ann_26), "2.91", "0.01")
check_eq("折合汇信每吨碳酸锂关联购卤及物资(万元/t)", Q2(hx_brine_per_t), "1.46", "0.01")

# ==============================================================================
# 4. 《十五五纲要》扩产账本、金属镁中试出资与 2027-2030 Capex 吞现矩阵（矩阵 2C）
# ==============================================================================
# 4.1 2030 中国盐湖"三步走"目标 vs 盐湖股份现有基数
csl_2030_kcl = D("1000.0")
csl_2030_li = D("20.0")
csl_2030_mg = D("3.0")
gap_kcl = csl_2030_kcl - D("530.0")
gap_li = csl_2030_li - cap_li_tot
gap_mg = csl_2030_mg - D("0.0")

check_eq("2030中国盐湖钾肥目标缺口(万吨)", gap_kcl, "470.0", "0.1")
check_eq("2030中国盐湖锂盐目标缺口(万吨)", gap_li, "10.2", "0.1")
check_eq("2030中国盐湖金属镁目标缺口(万吨)", gap_mg, "3.0", "0.1")

# 4.2 电解金属镁中试项目出资账本 (2026-08-26 公告 2026-031)
mg_tot_cap = D("49807")      # 万元
mg_cash_pool = D("40250")    # 万元 (建设34991 + 试验运行5259)
mg_build = D("34991")
mg_run = D("5259")
mg_labor_pool = D("9557")    # 万元
mg_yhgf_cash = D("29037")    # 万元
mg_csl_cash = D("5824")      # 万元
mg_hx_cash = D("5389")       # 万元
mg_yhgf_labor = D("977")     # 万元
mg_yhgf_tot = mg_yhgf_cash + mg_yhgf_labor # 30014万元

check_eq("镁中试硬件建设+运行费用校验(万元)", mg_build + mg_run, str(mg_cash_pool), "0")
check_eq("镁中试三方现金池校验(万元)", mg_yhgf_cash + mg_csl_cash + mg_hx_cash, str(mg_cash_pool), "0")
check_eq("镁中试总投入校验(万元)", mg_cash_pool + mg_labor_pool, str(mg_tot_cap), "0")
check_eq("盐湖股份承担总投入校验(万元)", mg_yhgf_tot, "30014", "0")
check_eq("盐湖现金占现金池比例(%)", Q2(mg_yhgf_cash / mg_cash_pool * D("100")), "72.14", "0.01")
check_eq("盐湖总投入占项目总投入比例(%)", Q2(mg_yhgf_tot / mg_tot_cap * D("100")), "60.26", "0.01")

# 4.3 刚果(布)海外钾盐绿地基准对比 (Kore Potash Kola vs DX)
kola_capex_usd_yi = D("20.7")   # $2.07B
kola_cap_wt = D("220")          # 220万t/年
kola_per_wt_rmb = kola_capex_usd_yi * fx_usd / (kola_cap_wt / D("100")) # 亿元/百万t
dx_capex_usd_yi = D("3.06")     # 中值 ($285-327M)
dx_cap_wt = D("40")             # 40万t/年
dx_per_wt_rmb = dx_capex_usd_yi * fx_usd / (dx_cap_wt / D("100"))
check_eq("Kola 百万吨绿地钾矿单位Capex(亿元/百万t)", Q2(kola_per_wt_rmb), "63.08", "0.05")
check_eq("DX 溶采钾矿单位Capex(亿元/百万t)", Q2(dx_per_wt_rmb), "51.29", "0.05")

# 4.4 矩阵 2C：2027-2030 四年累计扩产 Capex 路径 × 两档稳态 OCF -> 现金吞噬与分红余量压测
# 对齐立项 Matrix B 刚性现金漏损 = 14.09 亿元/年 (四年累计 56.36 亿元):
# 路径 P1 (克制内生稳态): 维持固液转化(10亿/yr*4=40亿) + 蓝科/原卤技改1-2万t(18亿) + 镁中试&铷铯小试(6亿) + 科创基金(2亿) = 66 亿元 (年均16.5亿)
# 路径 P2 (温和扩张): 维持40亿 + 刚果(布)一期100万t钾(60亿) + 原卤/一里坪扩2.5万t锂(35亿) + 中试/数字化(15亿) = 150 亿元 (年均37.5亿)
# 路径 P3 (激进重资产达标): 维持40亿 + 海外及国内并购补齐200万t钾(125亿) + 高PB收购/扩产5万t锂(110亿) + 3万t金属镁产业化重资产重启(65亿) = 340 亿元 (年均85.0亿)
routine_leak_4y = D("14.09") * D("4") # 56.36 亿元
paths_2c = [
    ("P1_克制内生稳态(维持+技改)", D("66.0"), D("0.8")),   # 新增年净利贡献(中周期): ~0.8万t权益锂 + 成本维稳
    ("P2_温和扩张(刚果一期+原卤2.5万t)", D("150.0"), D("2.5")),
    ("P3_激进达标(海外大钾+高价并购+镁重启)", D("340.0"), D("4.0")),
]
ocf_scenarios = [
    ("低迷周期(OCF 85亿/yr)", D("85.0")),
    ("中周期基准(OCF 115亿/yr)", D("115.0")),
    ("景气高位(OCF 145亿/yr)", D("145.0")),
]

matrix_2c = []
for p_name, capex_4y, _ in paths_2c:
    row = {"path": p_name, "capex_4y_yi": str(capex_4y), "capex_ann_yi": str(Q2(capex_4y / D("4"))), "cells": []}
    for o_name, ocf_yr in ocf_scenarios:
        ocf_4y = ocf_yr * D("4")
        fcfe_4y = ocf_4y - capex_4y - routine_leak_4y
        fcfe_yr = fcfe_4y / D("4")
        # 若按 40% 现金回报率派息/回购，期末净现金(含起始385.66亿) = 385.66 + fcfe_4y * 0.60 (若fcfe<=0则无派息)
        if fcfe_4y > 0:
            payout_4y = fcfe_4y * D("0.40")
            end_nc = nc_tier2_yi + fcfe_4y - payout_4y
        else:
            payout_4y = D("0.0")
            end_nc = nc_tier2_yi + fcfe_4y
        yield_on_mv = (payout_4y / D("4")) / mv_1225_yi * D("100")
        row["cells"].append({
            "ocf_case": o_name,
            "fcfe_4y_yi": str(Q2(fcfe_4y)),
            "fcfe_ann_yi": str(Q2(fcfe_yr)),
            "end_nc_2030_yi": str(Q2(end_nc)),
            "ann_payout_40pct_yield": str(Q2(yield_on_mv)),
        })
    matrix_2c.append(row)

check_eq("矩阵2C: P1 × 中周期OCF115亿 四年True FCFE(亿元)", matrix_2c[0]["cells"][1]["fcfe_4y_yi"], "337.64", "0.05")
check_eq("矩阵2C: P2 × 中周期OCF115亿 四年True FCFE(亿元)", matrix_2c[1]["cells"][1]["fcfe_4y_yi"], "253.64", "0.05")
check_eq("矩阵2C: P3 × 低迷OCF85亿 四年True FCFE(亿元)", matrix_2c[2]["cells"][0]["fcfe_4y_yi"], "-56.36", "0.05")
check_eq("矩阵2C: P3 × 低迷OCF85亿 2030末净现金(亿元)", matrix_2c[2]["cells"][0]["end_nc_2030_yi"], "329.30", "0.05")
check_eq("矩阵2C: P1 × 中周期40%派息对应现价年化股息率(%)", matrix_2c[0]["cells"][1]["ann_payout_40pct_yield"], "2.71", "0.02")

# ==============================================================================
# 5. 全局一致与逻辑边界检查
# ==============================================================================
check_true("自建4万吨账面单万吨Capex显著低于10亿(8.79亿)", capex_t1_yi_per_wt < D("10"))
check_true("并购五矿盐湖净锂单万吨对价 > 4万吨账面口径的4倍", wk_adj_per_wt > capex_t1_yi_per_wt * D("4"))
check_true("现有10万吨老卤装置在1.8亿m3/130mg/L情景下已出现缺口", D(matrix_2b[1]["cells"][1]["surplus_lce_wt"]) < D("0"))
check_true("母公司26H1锂毛利率88.02%高于合并83.46%", p40_gm_26h1 > D("83.46"))
check_true("五矿盐湖26H1净利已超过2026全年业绩承诺", wk_ni_26h1 > wk_commit_26)

passed = sum(1 for c in checks if c["ok"])
failed = [c for c in checks if not c["ok"]]

out = {
    "meta": {
        "company": "青海盐湖工业股份有限公司 (000792.SZ)",
        "chapter": "第2章：工艺路线图谱、全资4万吨标杆可复制性与扩产账本",
        "freeze_date_a": "2026-12-25",
        "report_date": "2026-12-27",
        "total_checks": len(checks),
        "passed": passed,
        "failed_count": len(failed),
    },
    "three_carriers_and_seasonality": {
        "cap_li_tot_wt": str(cap_li_tot),
        "cap_li_eq_wt": str(Q4(cap_li_eq)),
        "li_eq_ratio_pct": str(Q2(li_eq_ratio)),
        "p40_rev_26h1_yi": str(Q2(p40_rev_26h1)),
        "p40_cost_26h1_yi": str(Q2(p40_cost_26h1)),
        "p40_gp_26h1_yi": str(Q2(p40_gp_26h1)),
        "p40_gm_26h1_pct": str(Q2(p40_gm_26h1)),
        "p40_cum_profit_26h1_yi": str(Q2(p40_cum_profit_26h1)),
        "p40_cum_profit_25ye_yi": str(Q2(p40_cum_profit_25ye)),
        "p40_inc_profit_26h1_yi": str(Q2(p40_inc_profit_26h1)),
        "lk_rev_26h1_yi": str(Q2(lk_rev_26h1)),
        "lk_ni_26h1_yi": str(Q2(lk_ni_26h1)),
        "lk_nm_26h1_pct": str(Q2(lk_nm_26h1)),
        "wk_rev_26h1_yi": str(Q2(wk_rev_26h1)),
        "wk_ni_26h1_yi": str(Q2(wk_ni_26h1)),
        "wk_nm_26h1_pct": str(Q2(wk_nm_26h1)),
        "wk_h1_vs_yr_commit_pct": str(Q2(wk_h1_vs_yr_commit)),
        "quarterly_prod_wt": {
            "24Q1_Q3": str(q24_9m), "24Q4": str(q24_q4), "24FY": str(q24_fy),
            "25Q1": str(q25_q1), "25Q2": str(q25_q2), "25Q3": str(q25_q3), "25Q4": str(q25_q4), "25FY": str(q25_fy),
            "26Q1": str(q26_q1), "26Q2": str(q26_q2), "26Q3": str(q26_q3), "9M26": str(q26_9m),
        },
        "lk_winter_ratio_25_pct": str(Q2(lk_winter_ratio_25)),
        "tot_winter_ratio_26_pct": str(Q2(tot_winter_ratio_26)),
    },
    "p40_capex_and_roic": {
        "budget_init_23ar_yi": str(Q2(p40_b_init_23ar)),
        "budget_adj_24ar_yi": str(Q2(p40_b_adj_24ar)),
        "signed_contracts_24ar_yi": str(p40_signed_24ar),
        "actual_invest_26h1_yi": str(Q2(p40_act_26h1)),
        "contract_minus_actual_yi": str(Q2(contract_gap_yi)),
        "aux_li_cip_yi": str(Q2(aux_li_capex_yi)),
        "unit_capex_t1_yi_per_wt": str(Q2(capex_t1_yi_per_wt)),
        "unit_capex_t2_yi_per_wt": str(Q2(capex_t2_yi_per_wt)),
        "wk_unadj_per_wt": str(Q2(wk_unadj_per_wt)),
        "wk_adj_per_wt": str(Q2(wk_adj_per_wt)),
        "matrix_2a_roic": matrix_2a,
    },
    "brine_mass_balance": {
        "li_to_lce": str(Q4(li_to_lce)),
        "req_p40_lce_wt": str(Q2(req_p40_lce)),
        "req_lk_lce_wt": str(Q2(req_lk_lce)),
        "req_hx_lce_wt": str(Q2(req_hx_lce)),
        "tot_req_10wt_lce_wt": str(Q2(tot_req_lce_wt)),
        "tot_req_with_byd_lce_wt": str(Q2(tot_req_with_byd_wt)),
        "lk_upgrade_save_lce_wt": str(Q2(lk_upgrade_save_lce)),
        "lk_upgrade_extra_cap_wt": str(Q2(lk_upgrade_extra_cap)),
        "hx_ann_rpt_26_yi": str(Q2(hx_ann_26)),
        "hx_brine_per_t_wt": str(Q2(hx_brine_per_t)),
        "matrix_2b_brine": matrix_2b,
    },
    "fifteenth_fyp_and_mg": {
        "gap_kcl_wt": str(gap_kcl),
        "gap_li_wt": str(gap_li),
        "gap_mg_wt": str(gap_mg),
        "mg_tot_cap_wy": str(mg_tot_cap),
        "mg_cash_pool_wy": str(mg_cash_pool),
        "mg_yhgf_cash_wy": str(mg_yhgf_cash),
        "mg_yhgf_tot_wy": str(mg_yhgf_tot),
        "mg_yhgf_cash_share_pct": str(Q2(mg_yhgf_cash / mg_cash_pool * D("100"))),
        "kola_per_wt_rmb_yi": str(Q2(kola_per_wt_rmb)),
        "dx_per_wt_rmb_yi": str(Q2(dx_per_wt_rmb)),
        "matrix_2c_capex_stress": matrix_2c,
    },
    "checks": checks,
}

out_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "盐湖股份_第二章工艺路线4万吨可复制性与扩产账本复算_20261227.json",
)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Total checks: {len(checks)} | Passed: {passed} | Failed: {len(failed)}")
if failed:
    for c in failed:
        print("FAIL:", c)
    raise SystemExit(1)
print("JSON saved to:", out_path)
