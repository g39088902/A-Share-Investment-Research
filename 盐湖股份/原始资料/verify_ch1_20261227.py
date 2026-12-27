# -*- coding: utf-8 -*-
"""
盐湖股份（000792.SZ）第 1 章：察尔汗/一里坪资源家底、钾锂双主业供需格局与成本曲线穿透（含 Kill Q1）
28 位 Decimal 精度自动化复算与口径校验脚本
编制日期：2026-12-27
冻结估值截面：2026-12-25 收盘价 23.570 元；总股本 5,291,572,541 股；总市值 1,247.22 亿；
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
# 0. 承接立项冻结截面（与盐湖股份_立项复算_20261227.json严格锁定）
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
# 1. 双湖矿权面积、储量LCE换算、有效可采折算与权益穿透
# ==============================================================================
# 1.1 矿权面积（km²）
area_blt = D("2259.90")      # 别勒滩矿区 C1000002008086110000467 (至2037-10-08，申请70->440万t/年并增列LiCl)
area_chaerhan_li = D("1445.011") # 察尔汗盐湖锂镁盐矿 C6300002009066120022093 (至2035-09-30，60万t/年)
area_chaerhan_sum = area_blt + area_chaerhan_li # 约3700 km²
area_yiliping = D("422.7284")    # 一里坪盐湖 C6300002013095220131493 (至2028-09-04，原核准1.00万t/年；公告记422.73 km²)
area_total = area_chaerhan_sum + area_yiliping

check_eq("察尔汗两核心采矿证面积之和(km2)", Q2(area_chaerhan_sum), "3704.91", "0.01")
check_eq("双湖总采矿权面积(km2)", Q2(area_total), "4127.64", "0.01")
check_true("察尔汗两证面积合计匹配年报约3700平方公里口径", abs(area_chaerhan_sum - D("3700")) < D("10"))

# 一里坪采矿证有效期至 2028-09-04，距 2026-12-27 剩余天数/年数
# 2026-12-27 -> 2027-12-27 (365d) + 2027-12-27 -> 2028-09-04 (2028闰年: 4+31+29+31+30+31+30+31+31+4 = 252d) = 617d
yiliping_rem_years = D("617") / D("365.25")
check_eq("一里坪采矿证距2026-12-27剩余年限(年)", Q2(yiliping_rem_years), "1.69", "0.02")

# 1.2 一里坪保有资源量 -> LCE 化学计量换算与收率折算
# Li2CO3 = 73.891 g/mol (2*6.941 + 12.011 + 3*15.999 = 73.890), 2*LiCl = 2*(6.941 + 35.453) = 84.788 g/mol
mw_li2co3 = D("73.891")
mw_2licl = D("84.788")
licl_to_lce_factor = mw_li2co3 / mw_2licl # 0.8714794546...

ylp_licl_wt = D("164.59") # 万吨 LiCl (2024储量年度报告)
ylp_lce_geol_wt = ylp_licl_wt * licl_to_lce_factor
ylp_kcl_geol_wt = D("1463.11") # 万吨 KCl

check_eq("LiCl转LCE化学计量系数", Q4(licl_to_lce_factor), "0.8715", "0.0002")
check_eq("一里坪地质Li资源量折LCE(万吨)", Q2(ylp_lce_geol_wt), "143.44", "0.05")

# 按不同综合收率 (50% / 70% / 80%) 测算有效可采LCE及对应1.8万t/年产能静态服务年限
ylp_li_cap_wt = D("1.80")
ylp_kcl_cap_wt = D("30.0")
ylp_lce_rec50 = ylp_lce_geol_wt * D("0.50")
ylp_lce_rec70 = ylp_lce_geol_wt * D("0.70")
ylp_lce_rec80 = ylp_lce_geol_wt * D("0.80")
ylp_li_life_geol = ylp_lce_geol_wt / ylp_li_cap_wt
ylp_li_life_50 = ylp_lce_rec50 / ylp_li_cap_wt
ylp_li_life_70 = ylp_lce_rec70 / ylp_li_cap_wt
ylp_li_life_80 = ylp_lce_rec80 / ylp_li_cap_wt

check_eq("一里坪50%收率有效可采LCE(万吨)", Q2(ylp_lce_rec50), "71.72", "0.03")
check_eq("一里坪70%收率有效可采LCE(万吨)", Q2(ylp_lce_rec70), "100.41", "0.04")
check_eq("一里坪80%收率有效可采LCE(万吨)", Q2(ylp_lce_rec80), "114.75", "0.04")
check_eq("一里坪LCE地质静态储采比(年)", Q2(ylp_li_life_geol), "79.69", "0.05")
check_eq("一里坪70%收率LCE静态保障年限(年)", Q2(ylp_li_life_70), "55.78", "0.05")
check_eq("一里坪50%收率KCl保障年限(年)", Q2(ylp_kcl_geol_wt * D("0.50") / ylp_kcl_cap_wt), "24.39", "0.02")
check_eq("一里坪70%收率KCl保障年限(年)", Q2(ylp_kcl_geol_wt * D("0.70") / ylp_kcl_cap_wt), "34.14", "0.02")

# 1.3 察尔汗公开常见资源口径 vs 采矿权账面值与分期价款
# 注意：年报未直接披露察尔汗精确保有储量数字，公开行业引用KCl约5.4-5.6亿t、LiCl约1200万t（折LCE约1046万t），脚本单独注明公开口径边界
chaerhan_licl_pub_wt = D("1200")
chaerhan_lce_pub_wt = chaerhan_licl_pub_wt * licl_to_lce_factor
check_eq("察尔汗公开口径1200万t LiCl折LCE(万吨)", Q2(chaerhan_lce_pub_wt), "1045.78", "0.10")

# 1.4 钾/锂权益产能穿透
kcl_cap_hq = D("500.0")
kcl_cap_wk = D("30.0")
kcl_cap_tot = kcl_cap_hq + kcl_cap_wk
kcl_eq_cap = kcl_cap_hq * D("1.00") + kcl_cap_wk * D("0.51")
kcl_eq_ratio = kcl_eq_cap / kcl_cap_tot * D("100")

li_cap_40k = D("4.0")
li_cap_lk = D("4.0")
li_cap_wk = D("1.8")
li_cap_tot = li_cap_40k + li_cap_lk + li_cap_wk
li_eq_cap = li_cap_40k * D("1.00") + li_cap_lk * D("0.5142") + li_cap_wk * D("0.51")
li_eq_ratio = li_eq_cap / li_cap_tot * D("100")

check_eq("钾肥合并产能(万吨)", kcl_cap_tot, "530.0", "0")
check_eq("钾肥权益产能(万吨)", Q2(kcl_eq_cap), "515.30", "0.01")
check_eq("钾肥权益产能占比(%)", Q2(kcl_eq_ratio), "97.23", "0.01")
check_eq("锂盐合并产能(万吨)", li_cap_tot, "9.8", "0")
check_eq("锂盐权益产能(万吨)", Q4(li_eq_cap), "6.9748", "0.0001")
check_eq("锂盐权益产能占比(%)", Q2(li_eq_ratio), "71.17", "0.01")

# 1.5 采矿权账面值与长期应付款分期价款核算（2025AR & 2026H1 & 2026Q3）
mr_orig_25ye = D("1225017584.06") / D("1e8")
mr_nbv_25ye = D("480063350.19") / D("1e8")
mr_orig_26beg_restated = D("1598829254.06") / D("1e8") # 纳入五矿盐湖重述期初
mr_nbv_26beg_restated = D("676737171.81") / D("1e8")
mr_wk_add_orig = mr_orig_26beg_restated - mr_orig_25ye
mr_wk_add_nbv = mr_nbv_26beg_restated - mr_nbv_25ye
mr_amort_26h1 = D("34379157.42") / D("1e8")
mr_nbv_26h1 = D("642358014.39") / D("1e8")

check_eq("五矿盐湖并表新增采矿权原值(亿元)", Q2(mr_wk_add_orig), "3.74", "0.01")
check_eq("五矿盐湖并表新增采矿权净值(亿元)", Q2(mr_wk_add_nbv), "1.97", "0.01")
check_eq("26H1采矿权期末净值核对(亿元)", Q2(mr_nbv_26beg_restated - mr_amort_26h1), Q2(mr_nbv_26h1), "0.01")

# 两笔采矿权分期负债（25YE原 & 26H1）
pay_mr_1_init = D("645371008.00") / D("1e8")  # 2019.04-2028.10 10期
pay_mr_1_ann = D("57366312.00") / D("1e8")    # 年付0.5737亿
pay_mr_1_rem_25ye = D("172098928.00") / D("1e8")
pay_mr_2_init = D("1896832800.00") / D("1e8") # 2023-2037 15期（别勒滩增扩出让收益）
pay_mr_2_ann = D("121939200.00") / D("1e8")   # 年付1.2194亿
pay_mr_2_rem_25ye = D("1463270400.00") / D("1e8")
pay_mr_tot_25ye = pay_mr_1_rem_25ye + pay_mr_2_rem_25ye
pay_mr_1y = pay_mr_1_ann + pay_mr_2_ann
check_eq("采矿权出让收益1Y到期(亿元)", Q4(pay_mr_1y), "1.7931", "0.0001")
check_eq("25YE未付采矿权总额(亿元)", Q2(pay_mr_tot_25ye), "16.35", "0.01")
check_eq("26Q3扣9月当期还款后余额(亿元)", Q2(pay_mr_tot_25ye - pay_mr_2_ann), "15.13", "0.01") # 与26Q3长期应付款13.34+1.79=15.13吻合！

# 五矿盐湖评估隐含资源/产能代价
wk_ev100_yi = D("90.2973") # 资产基础法100%评估值 90.2973 亿元
wk_price51_yi = D("46.051623")
wk_implied_ev_per_t_lce_geol = (wk_ev100_yi * D("1e8")) / (ylp_lce_geol_wt * D("1e4")) # 元/t LCE (未扣钾与现金)
wk_implied_ev_per_t_licap = wk_ev100_yi / ylp_li_cap_wt # 万元/吨锂年产能 (亿元/万吨 = 万元/吨)
check_eq("五矿盐湖100%股权对价校验(亿元)", Q2(wk_ev100_yi * D("0.51")), "46.05", "0.01")
check_eq("五矿盐湖评估值折合地质LCE(元/t)", Q0(wk_implied_ev_per_t_lce_geol), "6295", "5")
check_eq("五矿盐湖评估值折合单吨锂产能(万元/t)", Q2(wk_implied_ev_per_t_licap), "50.17", "0.01")

# 中国氯化钾进口依存度校验（25FY & 26H1 百川口径）
cn_kcl_prod_25 = D("581.86")
cn_kcl_imp_25 = D("1261.40")
cn_kcl_app_25 = cn_kcl_prod_25 + cn_kcl_imp_25
cn_kcl_dep_25 = cn_kcl_imp_25 / cn_kcl_app_25 * D("100")
yh_share_cn_prod_25 = D("490.02") / cn_kcl_prod_25 * D("100")

cn_kcl_prod_26h1 = D("241.44")
cn_kcl_imp_26h1 = D("880.34")
cn_kcl_app_26h1 = cn_kcl_prod_26h1 + cn_kcl_imp_26h1
cn_kcl_dep_26h1 = cn_kcl_imp_26h1 / cn_kcl_app_26h1 * D("100")
yh_share_cn_prod_26h1 = D("168.17") / cn_kcl_prod_26h1 * D("100")

check_eq("2025中国氯化钾产+进口总供给(万吨)", Q2(cn_kcl_app_25), "1843.26", "0.01")
check_eq("2025中国氯化钾表观进口依存度(%)", Q2(cn_kcl_dep_25), "68.43", "0.20")
check_eq("2025盐湖产量占全国氯化钾产量比(%)", Q2(yh_share_cn_prod_25), "84.22", "0.02")
check_eq("2026H1中国氯化钾表观进口依存度(%)", Q2(cn_kcl_dep_26h1), "78.48", "0.10")
check_eq("2026H1盐湖产量占全国氯化钾产量比(%)", Q2(yh_share_cn_prod_26h1), "69.65", "0.02")

# ==============================================================================
# 2. 钾肥全周期量价成本库存复盘（FY23 - 9M26）
# ==============================================================================
# 2.1 氯化钾产量、销量、库存与产销率（万吨）
kcl_prod = {"FY23": D("492.60"), "FY24": D("496.00"), "FY25": D("490.02"), "26Q1": D("87.73"), "26H1": D("168.17"), "9M26": D("308.53")}
kcl_sales = {"FY23": D("560.00"), "FY24": D("467.28"), "FY25": D("381.47"), "26Q1": D("132.97"), "26H1": D("224.74")}
kcl_inv = {"FY22": D("156.80"), "FY23": D("67.24"), "FY24": D("51.89"), "FY25": D("117.16")}

kcl_q2_prod = kcl_prod["26H1"] - kcl_prod["26Q1"]
kcl_q3_prod = kcl_prod["9M26"] - kcl_prod["26H1"]
kcl_q2_sales = kcl_sales["26H1"] - kcl_sales["26Q1"]
kcl_fy25_str_ratio = kcl_sales["FY25"] / kcl_prod["FY25"] * D("100")
kcl_26h1_str_ratio = kcl_sales["26H1"] / kcl_prod["26H1"] * D("100")
kcl_26h1_destock = kcl_sales["26H1"] - kcl_prod["26H1"]
kcl_fy25_inv_yoy = (kcl_inv["FY25"] / kcl_inv["FY24"] - D("1")) * D("100")

check_eq("26Q2单季氯化钾产量(万吨)", Q2(kcl_q2_prod), "80.44", "0.01")
check_eq("26Q3单季氯化钾产量(万吨)", Q2(kcl_q3_prod), "140.36", "0.01")
check_eq("26Q2单季氯化钾销量(万吨)", Q2(kcl_q2_sales), "91.77", "0.01")
check_eq("FY25氯化钾产销率(%)", Q2(kcl_fy25_str_ratio), "77.85", "0.01")
check_eq("26H1氯化钾产销率(%)", Q2(kcl_26h1_str_ratio), "133.64", "0.01")
check_eq("26H1氯化钾隐含净去库(万吨)", Q2(kcl_26h1_destock), "56.57", "0.01")
check_eq("FY25年末库存同比增幅(%)", Q2(kcl_fy25_inv_yoy), "125.79", "0.02")

# 2.2 钾产品与纯氯化钾收入、成本、均价（亿元 / 元/t）
k_seg_rev = {"FY23": D("146.1771"), "FY24": D("117.1271"), "FY25": D("120.2997"), "25H1_r": D("54.3086"), "26H1": D("71.3733")}
k_seg_cost = {"FY23": D("71.1542"), "FY24": D("54.6515"), "FY25": D("47.2605"), "25H1_r": D("21.7774"), "26H1": D("26.6992")}
pure_kcl_rev = {"FY23": D("140.1976"), "FY24": D("100.8889"), "FY25": D("102.5784")}

# 两钾（氢氧化钾+碳酸钾）收入剥离
# 24AR p.26注：2024两钾收入约16.24亿元，毛利率21.03%；2026-04-01 IR：2025氢氧化钾8.9%+碳酸钾2.5%=11.4%*155.0124亿
k_2k_rev_24 = D("16.24")
k_2k_gm_24 = D("0.2103")
k_2k_cost_24 = k_2k_rev_24 * (D("1") - k_2k_gm_24)
pure_kcl_cost_24_est = k_seg_cost["FY24"] - k_2k_cost_24 # 扣除两钾后纯氯化钾营业成本
pure_kcl_unit_cost_24_est = (pure_kcl_cost_24_est * D("1e8")) / (kcl_sales["FY24"] * D("1e4"))

k_2k_rev_25_ir = D("155.0124") * D("0.114")
k_2k_diff_25 = k_seg_rev["FY25"] - pure_kcl_rev["FY25"]
k_2k_cost_25_est = k_2k_diff_25 * (D("1") - k_2k_gm_24) # 沿用24年21.03%毛利率条件估算
pure_kcl_cost_25_est = k_seg_cost["FY25"] - k_2k_cost_25_est
pure_kcl_unit_cost_25_est = (pure_kcl_cost_25_est * D("1e8")) / (kcl_sales["FY25"] * D("1e4"))

pure_kcl_asp_23 = (pure_kcl_rev["FY23"] * D("1e8")) / (kcl_sales["FY23"] * D("1e4"))
pure_kcl_asp_24 = (pure_kcl_rev["FY24"] * D("1e8")) / (kcl_sales["FY24"] * D("1e4"))
pure_kcl_asp_25 = (pure_kcl_rev["FY25"] * D("1e8")) / (kcl_sales["FY25"] * D("1e4"))
pure_kcl_asp_25_yoy = (pure_kcl_asp_25 / pure_kcl_asp_24 - D("1")) * D("100")

# 26H1 单位钾产品营业成本（含两钾与运费）及扣除300元/t运费+两钾后的生产成本锚
k_seg_unit_cost_26h1 = (k_seg_cost["26H1"] * D("1e8")) / (kcl_sales["26H1"] * D("1e4"))
k_seg_gm_25 = (k_seg_rev["FY25"] - k_seg_cost["FY25"]) / k_seg_rev["FY25"] * D("100")
k_seg_gm_26h1 = (k_seg_rev["26H1"] - k_seg_cost["26H1"]) / k_seg_rev["26H1"] * D("100")
k_9m26_pbt_margin = D("49.93") / D("84.09") * D("100")

check_eq("FY23纯氯化钾不含税均价(元/t)", Q2(pure_kcl_asp_23), "2503.53", "0.02")
check_eq("FY24纯氯化钾不含税均价(元/t)", Q2(pure_kcl_asp_24), "2159.07", "0.02")
check_eq("FY25纯氯化钾不含税均价(元/t)", Q2(pure_kcl_asp_25), "2689.03", "0.02")
check_eq("FY25纯氯化钾均价同比(%)", Q2(pure_kcl_asp_25_yoy), "24.55", "0.02")
check_eq("FY24纯氯化钾含运费估算单位营业成本(元/t)", Q2(pure_kcl_unit_cost_24_est), "895.21", "0.50")
check_eq("FY25两钾IR占比折算与收入差值一致(亿)", Q2(k_2k_rev_25_ir), Q2(k_2k_diff_25), "0.10")
check_eq("FY25纯氯化钾含运费估算单位营业成本(元/t)", Q2(pure_kcl_unit_cost_25_est), "872.43", "1.00")
check_eq("26H1钾产品表观单位营业成本(元/t)", Q2(k_seg_unit_cost_26h1), "1188.00", "0.05")
check_eq("FY25钾产品毛利率(%)", Q2(k_seg_gm_25), "60.71", "0.01")
check_eq("26H1钾产品毛利率(%)", Q2(k_seg_gm_26h1), "62.59", "0.01")
check_eq("9M26狭义钾肥税前利润率(%)", Q2(k_9m26_pbt_margin), "59.38", "0.01")

# 2.3 中国海运大合同与国内9%农用增值税拉齐（CFETS USD/CNY = 6.7040）
cfr_contracts = {
    "2024": D("273"),
    "2025": D("346"),
    "2026": D("348"),
    "2027": D("355"),
}
cfr_rmb_exvat = {k: Q2(v * fx_usd) for k, v in cfr_contracts.items()}
# 含 9% 农用增值税 + 约 100 元/t 港杂清关费（不含税港杂折含税约100）
cfr_port_incvat = {k: Q2(v * fx_usd * D("1.09") + D("100")) for k, v in cfr_contracts.items()}
check_eq("2025大合同346美元折人民币不含税(元/t)", cfr_rmb_exvat["2025"], "2319.58", "0.01")
check_eq("2026大合同348美元折人民币不含税(元/t)", cfr_rmb_exvat["2026"], "2332.99", "0.01")
check_eq("2027大合同355美元折人民币不含税(元/t)", cfr_rmb_exvat["2027"], "2379.92", "0.01")
check_eq("2026大合同含9%VAT及100元港杂(元/t)", cfr_port_incvat["2026"], "2642.96", "0.05")
check_eq("2027大合同含9%VAT及100元港杂(元/t)", cfr_port_incvat["2027"], "2694.11", "0.05")

# ==============================================================================
# 3. 全球钾肥到中国主销区/港口完全成本桥（不含税 RMB/t & USD/t）
# ==============================================================================
# 统一至不含税口径（营业成本含D&A + 资源税/矿权税/关税 + 物流运输至目标交货区）
potash_cost_bridge = {
    "盐湖股份_内地主销区": {
        "prod_cogs": D("950"),       # 剥离约300元/t发运运费及两钾后的矿口纯生产营业成本(含D&A)
        "tax_royalty": D("200"),     # 8%资源税（按2500元/t不含税出厂锚计）
        "logistics": D("300"),       # 2026-06 IR披露现阶段钾肥单位运输成本约300元/t
    },
    "盐湖股份_华南沿海港口": {
        "prod_cogs": D("950"),
        "tax_royalty": D("200"),
        "logistics": D("450"),       # 青藏铁路长距至沿海（+150元/t）
    },
    "藏格矿业_内地主销区": {
        "prod_cogs": D("976"),       # 藏格26H1实证975.75元/t（含D&A）
        "tax_royalty": D("200"),     # 8%资源税
        "logistics": D("300"),
    },
    "亚钾国际_老挝_优惠关税_华南港": {
        "prod_cogs": D("1140"),      # 亚钾26H1实证单吨营业成本1140元/t（Q2为1102元/t）
        "tax_royalty": D("156"),     # 老挝资源税5% + 2024-2028优惠出口关税1.5% = 6.5% × 2400
        "logistics": D("200"),       # 老挝甘蒙至越南永安港短倒 + 短途海运/港杂至华南港 (~$30/t)
    },
    "亚钾国际_老挝_7%关税复原_华南港": {
        "prod_cogs": D("1140"),
        "tax_royalty": D("288"),     # 2028年后若优惠结束：资源税5% + 出口关税7% = 12% × 2400
        "logistics": D("200"),
    },
    "亚钾国际_老挝_优惠期_华中内地": {
        "prod_cogs": D("1140"),
        "tax_royalty": D("156"),
        "logistics": D("400"),       # 华南港+200元/t江海/铁路内运，或中老铁路直发内地
    },
    "加拿大Nutrien_中国港口CFR": {
        "prod_cogs": D("744"),       # FY25 AR实证 COGS $111/t × 6.7040（含现金$58+D&A $46）
        "tax_royalty": D("168"),     # 萨省矿权税与钾肥生产税增量中枢估算 ~$25/t
        "logistics": D("436"),       # 萨省至温哥华铁路 + 太平洋海运至中国港口 ~$65/t
    },
}

potash_totals = {}
for k, v in potash_cost_bridge.items():
    tot_rmb = v["prod_cogs"] + v["tax_royalty"] + v["logistics"]
    tot_usd = Q2(tot_rmb / fx_usd)
    potash_totals[k] = {"rmb": str(tot_rmb), "usd": str(tot_usd)}

check_eq("盐湖_内地到站完全成本(元/t)", potash_totals["盐湖股份_内地主销区"]["rmb"], "1450", "0")
check_eq("盐湖_沿海港口完全成本(元/t)", potash_totals["盐湖股份_华南沿海港口"]["rmb"], "1600", "0")
check_eq("藏格_内地到站完全成本(元/t)", potash_totals["藏格矿业_内地主销区"]["rmb"], "1476", "0")
check_eq("亚钾_优惠期华南到港成本(元/t)", potash_totals["亚钾国际_老挝_优惠关税_华南港"]["rmb"], "1496", "0")
check_eq("亚钾_7%关税复原华南到港成本(元/t)", potash_totals["亚钾国际_老挝_7%关税复原_华南港"]["rmb"], "1628", "0")
check_eq("亚钾_优惠期华中内地成本(元/t)", potash_totals["亚钾国际_老挝_优惠期_华中内地"]["rmb"], "1696", "0")
check_eq("Nutrien_中国CFR到岸估算成本(元/t)", potash_totals["加拿大Nutrien_中国港口CFR"]["rmb"], "1348", "0")
check_eq("盐湖内地较亚钾华中成本护城河(元/t)", D(potash_totals["亚钾国际_老挝_优惠期_华中内地"]["rmb"]) - D(potash_totals["盐湖股份_内地主销区"]["rmb"]), "246", "0")

# ==============================================================================
# 4. 碳酸锂量价成本、三大载体盈利解剖与全球 $10k-$20k/t 成本曲线对齐
# ==============================================================================
li_prod = {"FY23": D("3.6062"), "FY24": D("4.0002"), "FY25": D("4.6543"), "26Q1": D("1.95"), "26H1": D("4.94"), "9M26": D("7.96")}
li_sales = {"FY23": D("3.7599"), "FY24": D("4.1552"), "FY25": D("4.5564"), "26Q1": D("1.68"), "26H1": D("3.91")}
li_rev = {"FY23": D("63.6063"), "FY24": D("30.7467"), "FY25": D("29.1236"), "25H1_r": D("15.7554"), "26H1": D("56.0149"), "9M26": D("88.81")}
li_cost = {"FY23": D("17.5235"), "FY24": D("15.1646"), "FY25": D("13.9696"), "25H1_r": D("7.2185"), "26H1": D("9.2643")}

li_q2_prod = li_prod["26H1"] - li_prod["26Q1"]
li_q3_prod = li_prod["9M26"] - li_prod["26H1"]
li_q2_sales = li_sales["26H1"] - li_sales["26Q1"]
li_q3_rev = li_rev["9M26"] - li_rev["26H1"]

li_asp_23 = li_rev["FY23"] * D("1e4") / (li_sales["FY23"] * D("1e4")) # 万元/t
li_asp_24 = li_rev["FY24"] * D("1e4") / (li_sales["FY24"] * D("1e4"))
li_asp_25 = li_rev["FY25"] * D("1e4") / (li_sales["FY25"] * D("1e4"))
li_asp_26h1 = li_rev["26H1"] * D("1e4") / (li_sales["26H1"] * D("1e4"))

li_uc_23 = li_cost["FY23"] * D("1e4") / (li_sales["FY23"] * D("1e4"))
li_uc_24 = li_cost["FY24"] * D("1e4") / (li_sales["FY24"] * D("1e4"))
li_uc_25 = li_cost["FY25"] * D("1e4") / (li_sales["FY25"] * D("1e4"))
li_uc_26h1 = li_cost["26H1"] * D("1e4") / (li_sales["26H1"] * D("1e4"))

li_gm_25 = (li_rev["FY25"] - li_cost["FY25"]) / li_rev["FY25"] * D("100")
li_gm_26h1 = (li_rev["26H1"] - li_cost["26H1"]) / li_rev["26H1"] * D("100")

# 9M26 锂盐利润总额反超钾肥验证
pbt_k_9m26 = D("49.93")
pbt_li_9m26 = D("70.43")
pbt_kl_tot_9m26 = pbt_k_9m26 + pbt_li_9m26
li_share_kl_pbt_9m26 = pbt_li_9m26 / pbt_kl_tot_9m26 * D("100")

check_eq("26Q2单季碳酸锂产量(万吨)", Q2(li_q2_prod), "2.99", "0.01")
check_eq("26Q3单季碳酸锂产量(万吨)", Q2(li_q3_prod), "3.02", "0.01")
check_eq("26Q2单季碳酸锂销量(万吨)", Q2(li_q2_sales), "2.23", "0.01")
check_eq("26Q3单季锂盐营收(亿元)", Q2(li_q3_rev), "32.80", "0.01")
check_eq("FY25碳酸锂不含税均价(万元/t)", Q2(li_asp_25), "6.39", "0.01")
check_eq("26H1碳酸锂不含税均价(万元/t)", Q2(li_asp_26h1), "14.33", "0.01")
check_eq("FY25碳酸锂单位营业成本(万元/t)", Q2(li_uc_25), "3.07", "0.01")
check_eq("26H1碳酸锂单位营业成本(万元/t)", Q2(li_uc_26h1), "2.37", "0.01")
check_eq("FY25锂产品毛利率(%)", Q2(li_gm_25), "52.03", "0.01")
check_eq("26H1锂产品毛利率(%)", Q2(li_gm_26h1), "83.46", "0.01")
check_eq("9M26锂利润占钾锂合计(%)", Q2(li_share_kl_pbt_9m26), "58.52", "0.01")
check_eq("9M26锂利润反超钾利润(亿元)", Q2(pbt_li_9m26 - pbt_k_9m26), "20.50", "0.01")

# 4.2 三大锂盐载体 26H1 拆解（26H1 p.25, 27, 122）
# 蓝科锂业（51.42%）：26H1营收25.43亿，净利14.11亿（少数股东6.85亿），反推净利率55.47%
# 五矿盐湖（51%）：26H1营收13.06亿（含30万t钾+1.8万t锂），净利6.89亿（少数股东3.37亿）
# 本部4万吨（100%）：26H1公告累计实现收益18.36亿（183,569.79万元）
lk_rev_26h1 = D("25.4272")
lk_ni_26h1 = D("14.1055")
lk_mi_26h1 = D("6.8525")
lk_attr_26h1 = lk_ni_26h1 - lk_mi_26h1
wk_rev_26h1 = D("13.0556")
wk_ni_26h1 = D("6.8852")
wk_mi_26h1 = D("3.3738")
wk_attr_26h1 = wk_ni_26h1 - wk_mi_26h1
p40_ni_26h1 = D("18.3570")

carriers_sum_attr = p40_ni_26h1 + lk_attr_26h1 + wk_attr_26h1
check_eq("蓝科26H1归母净利(亿元)", Q2(lk_attr_26h1), "7.25", "0.01")
check_eq("五矿盐湖26H1归母净利(亿元)", Q2(wk_attr_26h1), "3.51", "0.01")
check_eq("五矿盐湖26H1净利占2026全年业绩承诺6.68亿比例(%)", Q2(wk_ni_26h1 / D("6.6842") * D("100")), "103.01", "0.02")
check_eq("三大载体(含五矿钾)26H1归母利润贡献合计(亿元)", Q2(carriers_sum_attr), "29.12", "0.02")

# 4.3 全球碳酸锂 $10,000-$20,000/t 区间成本曲线与 SQM CORFO 累进 Royalty 阶梯换算
# SQM CORFO 阶梯净特许权费率按公告：<$4k 6.8%; $4k-$10k ~8-10%; $10k-$15k 25%; $15k-$20k 40%
# 若市场锂价 $10k vs $15k vs $20k/t，估算 SQM 阿塔卡马综合有效 Royalty 占比及总现金成本（含基础成本$4,500/t）
def sqm_corfo_royalty(p):
    # 边际累进分段简化模型：$0-4k @6.8%, $4k-5k @8%, $5k-6k @10%, $6k-7k @17%, $7k-8k @25%, $8k-10k @25%, $10k-15k @35%, >$15k @40%
    # 注：按公开报道 $20,000/t 时碳酸锂综合平均CORFO费率约26.9%（即~$5,380/t），据此校准分段阶梯：
    tiers = [
        (D("4000"), D("0.068")),
        (D("5000"), D("0.080")),
        (D("6000"), D("0.100")),
        (D("7000"), D("0.170")),
        (D("10000"), D("0.250")),
        (D("20000"), D("0.400")),
    ]
    prev = D("0")
    fee = D("0")
    for cap, rate in tiers:
        if p <= prev:
            break
        slice_amt = min(p, cap) - prev
        fee += slice_amt * rate
        prev = cap
    if p > D("20000"):
        fee += (p - D("20000")) * D("0.400")
    return fee

sqm_roy_10k = sqm_corfo_royalty(D("10000"))
sqm_roy_15k = sqm_corfo_royalty(D("15000"))
sqm_roy_20k = sqm_corfo_royalty(D("20000"))
check_eq("SQM在$10,000/t下CORFO综合有效费率(%)", Q2(sqm_roy_10k / D("10000") * D("100")), "13.72", "0.05")
check_eq("SQM在$15,000/t下CORFO综合有效费率(%)", Q2(sqm_roy_15k / D("15000") * D("100")), "22.48", "0.05")
check_eq("SQM在$20,000/t下CORFO综合有效费率(%)", Q2(sqm_roy_20k / D("20000") * D("100")), "26.86", "1.00") # 接近公开口径26.9%

# 全球锂资源梯队成本对比（统一换算为 不含税 RMB 万元/t 及 USD/t）
li_cost_curve = {
    "盐湖股份_26H1实证(全资4万t拉低)": {"usd_t": D("3535"), "rmb_wt": D("2.37")},
    "盐湖股份_稳态保守含折旧摊销": {"usd_t": D("4177"), "rmb_wt": D("2.80")},
    "藏格矿业_26H1实证": {"usd_t": D("6295"), "rmb_wt": D("4.22")},
    "SQM_Atacama_含$10k下Royalty": {"usd_t": D("4500") + sqm_roy_10k, "rmb_wt": Q2((D("4500") + sqm_roy_10k) * fx_usd / D("1e4"))},
    "SQM_Atacama_含$15k下Royalty": {"usd_t": D("4500") + sqm_roy_15k, "rmb_wt": Q2((D("4500") + sqm_roy_15k) * fx_usd / D("1e4"))},
    "SQM_Atacama_含$20k下Royalty": {"usd_t": D("4500") + sqm_roy_20k, "rmb_wt": Q2((D("4500") + sqm_roy_20k) * fx_usd / D("1e4"))},
    "澳洲格林布什_一体化折LCE现金": {"usd_t": D("5200"), "rmb_wt": Q2(D("5200") * fx_usd / D("1e4"))},
    "澳洲Pilbara_FOB矿基线折算($440*7.5+2000)": {"usd_t": D("440") * D("7.5") + D("2000"), "rmb_wt": Q2((D("440") * D("7.5") + D("2000")) * fx_usd / D("1e4"))},
    "外购SC6($900/t)_国内冶炼LCE完全现金成本": {"usd_t": D("900") * D("7.5") + D("2200"), "rmb_wt": Q2((D("900") * D("7.5") + D("2200")) * fx_usd / D("1e4"))},
    "江西头部一体化锂云母(永兴25FY实证4.3万/t)": {"usd_t": Q0(D("43000") / fx_usd), "rmb_wt": D("4.30")},
    "行业高成本边际(P75-P85 非一体化云母/高剥离矿)": {"usd_t": D("10500"), "rmb_wt": Q2(D("10500") * fx_usd / D("1e4"))},
}
check_eq("SQM在$10k锂价含Royalty现金成本(万元/t)", li_cost_curve["SQM_Atacama_含$10k下Royalty"]["rmb_wt"], "3.94", "0.05")
check_eq("SQM在$15k锂价含Royalty现金成本(万元/t)", li_cost_curve["SQM_Atacama_含$15k下Royalty"]["rmb_wt"], "5.28", "0.05")
check_eq("SQM在$20k锂价含Royalty现金成本(万元/t)", li_cost_curve["SQM_Atacama_含$20k下Royalty"]["rmb_wt"], "6.62", "0.05")
check_eq("澳洲格林布什一体化折LCE现金成本(万元/t)", li_cost_curve["澳洲格林布什_一体化折LCE现金"]["rmb_wt"], "3.49", "0.02")
check_eq("外购$900/t SC6冶炼碳酸锂现金成本(万元/t)", li_cost_curve["外购SC6($900/t)_国内冶炼LCE完全现金成本"]["rmb_wt"], "6.00", "0.05")
check_eq("行业P75-P85边际出清线$10,500/t折人民币不含税(万元/t)", li_cost_curve["行业高成本边际(P75-P85 非一体化云母/高剥离矿)"]["rmb_wt"], "7.04", "0.01")
check_eq("行业P75-P85含13%VAT折人民币(万元/t)", Q2(li_cost_curve["行业高成本边际(P75-P85 非一体化云母/高剥离矿)"]["rmb_wt"] * D("1.13")), "7.95", "0.02")

# 26H1 vs 25H1(重述) 钾锂YoY校验 & 盐湖vs藏格成本对比
k_26h1_yoy_rev = (k_seg_rev["26H1"] / k_seg_rev["25H1_r"] - D("1")) * D("100")
li_26h1_yoy_rev = (li_rev["26H1"] / li_rev["25H1_r"] - D("1")) * D("100")
check_eq("26H1钾产品收入同比(%)", Q2(k_26h1_yoy_rev), "31.42", "0.05")
check_eq("26H1锂产品收入同比(%)", Q2(li_26h1_yoy_rev), "255.53", "0.05")
check_eq("盐湖26H1锂单位成本较藏格4.22万低(%)", Q2((D("1") - li_uc_26h1 / D("4.22")) * D("100")), "43.88", "0.10")
check_eq("盐湖26H1锂单位成本较永兴4.30万低(%)", Q2((D("1") - li_uc_26h1 / D("4.30")) * D("100")), "44.92", "0.10")

# ==============================================================================
# 5. Kill Q1 三大定量压力测试矩阵（全部 Decimal 精度校验）
# ==============================================================================
# 5.1 矩阵 1A：钾肥“固液转化”成本抬升 × 不含税出厂均价压测
# 稳态权益销量 515.30 万t（本部500×100% + 五矿盐湖30×51%），基础出厂生产营业成本 950 元/t（含D&A），资源税 8%
kcl_base_cogs = D("950")
kcl_tax_rate = D("0.08")
kcl_cost_deltas = [D("0"), D("150"), D("300"), D("500")]
kcl_prices = [D("1800"), D("2200"), D("2600"), D("3000")]

matrix_1a = []
for dc in kcl_cost_deltas:
    row = {"cost_delta_yuan_t": str(dc), "unit_cogs": str(kcl_base_cogs + dc), "cells": []}
    for px in kcl_prices:
        unit_cogs = kcl_base_cogs + dc
        unit_tax = px * kcl_tax_rate
        unit_gp_ex_tax = px - unit_cogs
        unit_pbt = px - unit_cogs - unit_tax
        gm_pct = unit_gp_ex_tax / px * D("100")
        eq_pbt_yi = (unit_pbt * kcl_eq_cap * D("1e4")) / D("1e8")
        # 较老挝华中内地完全成本(1696元/t)安全垫 = 1696 - (unit_cogs + unit_tax + 300铁运)
        moat_inland = D("1696") - (unit_cogs + unit_tax + D("300"))
        row["cells"].append({
            "kcl_price": str(px),
            "gm_pct": str(Q2(gm_pct)),
            "eq_pbt_yi": str(Q2(eq_pbt_yi)),
            "moat_vs_laos_inland": str(Q0(moat_inland)),
        })
    matrix_1a.append(row)

# 抽检矩阵1A关键格子
check_eq("矩阵1A(增本0,均价2600)钾肥权益PBT(亿元)", matrix_1a[0]["cells"][2]["eq_pbt_yi"], "74.31", "0.02")
check_eq("矩阵1A(增本300,均价2200)钾肥权益PBT(亿元)", matrix_1a[2]["cells"][1]["eq_pbt_yi"], "39.88", "0.02")
check_eq("矩阵1A(增本500,均价1800)钾肥权益PBT(亿元)", matrix_1a[3]["cells"][0]["eq_pbt_yi"], "10.62", "0.02")

# 5.2 矩阵 1B：碳酸锂单位成本抬升 × 不含税均价压测
# 稳态权益销量 6.9748 万t（合并9.8万t），综合锂资源及附加税率5.0%
li_tax_rate = D("0.05")
li_unit_costs_wt = [D("2.40"), D("2.80"), D("3.50"), D("4.20")]
li_prices_wt = [D("5.50"), D("7.50"), D("10.00"), D("13.00")]

matrix_1b = []
for uc in li_unit_costs_wt:
    row = {"unit_cost_wan_t": str(uc), "cells": []}
    for px in li_prices_wt:
        unit_tax = px * li_tax_rate
        unit_pbt = px - uc - unit_tax
        gm_pct = (px - uc) / px * D("100")
        eq_pbt_yi = unit_pbt * li_eq_cap
        # 相对行业P75完全出清线(7.04万元/t不含税)安全垫
        moat_vs_p75 = D("7.04") - (uc + unit_tax)
        row["cells"].append({
            "li_price_wt": str(px),
            "gm_pct": str(Q2(gm_pct)),
            "eq_pbt_yi": str(Q2(eq_pbt_yi)),
            "moat_vs_p75_wt": str(Q2(moat_vs_p75)),
        })
    matrix_1b.append(row)

check_eq("矩阵1B(成本2.40,均价13.00)锂权益PBT(亿元)", matrix_1b[0]["cells"][3]["eq_pbt_yi"], "69.40", "0.02")
check_eq("矩阵1B(成本2.80,均价7.50)锂权益PBT(亿元)", matrix_1b[1]["cells"][1]["eq_pbt_yi"], "30.17", "0.02")
check_eq("矩阵1B(成本4.20,均价5.50)锂权益PBT(亿元)", matrix_1b[3]["cells"][0]["eq_pbt_yi"], "7.15", "0.02")

# 5.3 矩阵 1C：Kill Q1 钾锂双刃联合极限压测（条件情景 -> 归母净利与隐含Ex-Cash倍数）
# 总部净管理/财务费用（参考立项矩阵A）：净费用-4.50亿 + 现金净利息+5.20亿 = +0.70亿；有效所得税率 15%
hq_net_other_yi = D("0.70")
etr = D("0.15")

scenarios_1c = [
    {"name": "S1_26景气延续(钾2600/锂13.0万, 稳态成本950/2.40万)", "k_px": "2600", "k_uc": "950", "l_px": "13.00", "l_uc": "2.40"},
    {"name": "S2_中周期回归(钾2400/锂9.0万, 稳态成本1000/2.80万)", "k_px": "2400", "k_uc": "1000", "l_px": "9.00", "l_uc": "2.80"},
    {"name": "S3_老挝放量+固液涨本压钾(钾2000/锂9.0万, 成本1250/3.00万)", "k_px": "2000", "k_uc": "1250", "l_px": "9.00", "l_uc": "3.00"},
    {"name": "S4_锂回P75出清线+钾中枢(钾2200/锂7.04万, 成本1100/3.20万)", "k_px": "2200", "k_uc": "1100", "l_px": "7.04", "l_uc": "3.20"},
    {"name": "S5_2028-30KillQ1极限双杀(钾1800/锂6.0万, 成本1400/3.80万)", "k_px": "1800", "k_uc": "1400", "l_px": "6.00", "l_uc": "3.80"},
]

eq_26q3_yi = D("506.05")
matrix_1c = []
for sc in scenarios_1c:
    kp = D(sc["k_px"])
    kc = D(sc["k_uc"])
    lp = D(sc["l_px"])
    lc = D(sc["l_uc"])
    k_pbt = (kp - kc - kp * kcl_tax_rate) * kcl_eq_cap * D("1e4") / D("1e8")
    l_pbt = (lp - lc - lp * li_tax_rate) * li_eq_cap
    tot_eq_pbt = k_pbt + l_pbt + hq_net_other_yi
    attr_ni = tot_eq_pbt * (D("1") - etr)
    pe_full = mv_1225_yi / attr_ni
    pe_excash = ex_cash_mv_yi / attr_ni
    roe_pct = attr_ni / eq_26q3_yi * D("100")
    matrix_1c.append({
        "name": sc["name"],
        "k_eq_pbt_yi": str(Q2(k_pbt)),
        "l_eq_pbt_yi": str(Q2(l_pbt)),
        "tot_eq_pbt_yi": str(Q2(tot_eq_pbt)),
        "attr_ni_yi": str(Q2(attr_ni)),
        "pe_full": str(Q2(pe_full)),
        "pe_excash": str(Q2(pe_excash)),
        "roe_pct": str(Q2(roe_pct)),
    })

check_eq("S1景气延续归母净利(亿元)", matrix_1c[0]["attr_ni_yi"], "122.75", "0.05")
check_eq("S1景气延续Ex-Cash PE(x)", matrix_1c[0]["pe_excash"], "7.02", "0.02")
check_eq("S2中周期回归归母净利(亿元)", matrix_1c[1]["attr_ni_yi"], "87.60", "0.05")
check_eq("S2中周期回归Ex-Cash PE(x)", matrix_1c[1]["pe_excash"], "9.84", "0.02")
check_eq("S3老挝+固液涨本归母净利(亿元)", matrix_1c[2]["attr_ni_yi"], "59.34", "0.05")
check_eq("S3老挝+固液涨本Ex-Cash PE(x)", matrix_1c[2]["pe_excash"], "14.52", "0.02")
check_eq("S4锂回P75出清线归母净利(亿元)", matrix_1c[3]["attr_ni_yi"], "61.75", "0.05")
check_eq("S4锂回P75出清线Ex-Cash PE(x)", matrix_1c[3]["pe_excash"], "13.95", "0.02")
check_eq("S5_KillQ1极限双杀归母净利(亿元)", matrix_1c[4]["attr_ni_yi"], "23.07", "0.05")
check_eq("S5_KillQ1极限双杀全市值PE(x)", matrix_1c[4]["pe_full"], "54.06", "0.05")
check_eq("S5_KillQ1极限双杀Ex-Cash PE(x)", matrix_1c[4]["pe_excash"], "37.35", "0.05")
check_eq("S5_KillQ1极限双杀ROE(%)", matrix_1c[4]["roe_pct"], "4.56", "0.02")
check_eq("矩阵1A(增本0,均价3000)钾肥权益PBT(亿元)", matrix_1a[0]["cells"][3]["eq_pbt_yi"], "93.27", "0.02")
check_eq("矩阵1A(增本500,均价2200)钾肥权益PBT(亿元)", matrix_1a[3]["cells"][1]["eq_pbt_yi"], "29.58", "0.02")
check_eq("矩阵1B(成本2.80,均价10.00)锂权益PBT(亿元)", matrix_1b[1]["cells"][2]["eq_pbt_yi"], "46.73", "0.02")
check_eq("矩阵1B(成本3.50,均价13.00)锂权益PBT(亿元)", matrix_1b[2]["cells"][3]["eq_pbt_yi"], "61.73", "0.02")
check_eq("矩阵1B(成本4.20,均价7.50)锂权益PBT(亿元)", matrix_1b[3]["cells"][1]["eq_pbt_yi"], "20.40", "0.02")

# ==============================================================================
# 汇总输出 JSON
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = [c for c in checks if not c["ok"]]

out_data = {
    "meta": {
        "company": "盐湖股份 (000792.SZ)",
        "chapter": "第1章：察尔汗/一里坪资源家底、钾锂双主业供需格局与成本曲线穿透（含 Kill Q1）",
        "freeze_date_a": "2026-12-25",
        "report_date": "2026-12-27",
        "total_checks": len(checks),
        "passed": passed,
        "failed_count": len(failed),
    },
    "frozen_anchors": {
        "p_1225": str(p_1225),
        "mv_1225_yi": str(mv_1225_yi),
        "nc_tier2_yi": str(nc_tier2_yi),
        "ex_cash_mv_yi": str(ex_cash_mv_yi),
        "ev_t2_yi": str(ev_t2_yi),
        "fx_usd_cny": str(fx_usd),
        "fx_hkd_cny": str(fx_hkd),
    },
    "resource_and_mining_rights": {
        "area_blt_km2": str(area_blt),
        "area_chaerhan_li_km2": str(area_chaerhan_li),
        "area_chaerhan_sum_km2": str(Q2(area_chaerhan_sum)),
        "area_yiliping_km2": str(area_yiliping),
        "area_total_km2": str(Q2(area_total)),
        "yiliping_rem_years": str(Q2(yiliping_rem_years)),
        "licl_to_lce_factor": str(Q4(licl_to_lce_factor)),
        "ylp_licl_wt": str(ylp_licl_wt),
        "ylp_lce_geol_wt": str(Q2(ylp_lce_geol_wt)),
        "ylp_lce_rec50_wt": str(Q2(ylp_lce_rec50)),
        "ylp_lce_rec70_wt": str(Q2(ylp_lce_rec70)),
        "ylp_lce_rec80_wt": str(Q2(ylp_lce_rec80)),
        "ylp_li_life_geol_yr": str(Q2(ylp_li_life_geol)),
        "ylp_li_life_70_yr": str(Q2(ylp_li_life_70)),
        "kcl_cap_tot_wt": str(kcl_cap_tot),
        "kcl_eq_cap_wt": str(Q2(kcl_eq_cap)),
        "kcl_eq_ratio_pct": str(Q2(kcl_eq_ratio)),
        "li_cap_tot_wt": str(li_cap_tot),
        "li_eq_cap_wt": str(Q4(li_eq_cap)),
        "li_eq_ratio_pct": str(Q2(li_eq_ratio)),
        "wk_ev100_yi": str(Q2(wk_ev100_yi)),
        "wk_price51_yi": str(Q2(wk_price51_yi)),
        "wk_implied_ev_per_t_lce_geol": str(Q0(wk_implied_ev_per_t_lce_geol)),
        "wk_implied_ev_per_t_licap_wan": str(Q2(wk_implied_ev_per_t_licap)),
    },
    "potash_cycle": {
        "q2_prod_wt": str(Q2(kcl_q2_prod)),
        "q3_prod_wt": str(Q2(kcl_q3_prod)),
        "q2_sales_wt": str(Q2(kcl_q2_sales)),
        "fy25_str_pct": str(Q2(kcl_fy25_str_ratio)),
        "26h1_str_pct": str(Q2(kcl_26h1_str_ratio)),
        "26h1_destock_wt": str(Q2(kcl_26h1_destock)),
        "pure_kcl_asp_23": str(Q2(pure_kcl_asp_23)),
        "pure_kcl_asp_24": str(Q2(pure_kcl_asp_24)),
        "pure_kcl_asp_25": str(Q2(pure_kcl_asp_25)),
        "pure_kcl_unit_cost_24_est": str(Q2(pure_kcl_unit_cost_24_est)),
        "pure_kcl_unit_cost_25_est": str(Q2(pure_kcl_unit_cost_25_est)),
        "k_seg_unit_cost_26h1": str(Q2(k_seg_unit_cost_26h1)),
        "cfr_rmb_exvat": {k: str(v) for k, v in cfr_rmb_exvat.items()},
        "cfr_port_incvat": {k: str(v) for k, v in cfr_port_incvat.items()},
        "potash_cost_bridge": potash_totals,
    },
    "lithium_cycle": {
        "q2_prod_wt": str(Q2(li_q2_prod)),
        "q3_prod_wt": str(Q2(li_q3_prod)),
        "q2_sales_wt": str(Q2(li_q2_sales)),
        "q3_rev_yi": str(Q2(li_q3_rev)),
        "asp_23_wt": str(Q2(li_asp_23)),
        "asp_24_wt": str(Q2(li_asp_24)),
        "asp_25_wt": str(Q2(li_asp_25)),
        "asp_26h1_wt": str(Q2(li_asp_26h1)),
        "uc_23_wt": str(Q2(li_uc_23)),
        "uc_24_wt": str(Q2(li_uc_24)),
        "uc_25_wt": str(Q2(li_uc_25)),
        "uc_26h1_wt": str(Q2(li_uc_26h1)),
        "lk_attr_26h1_yi": str(Q2(lk_attr_26h1)),
        "wk_attr_26h1_yi": str(Q2(wk_attr_26h1)),
        "p40_ni_26h1_yi": str(Q2(p40_ni_26h1)),
        "li_cost_curve": {k: {"usd_t": str(Q0(v["usd_t"])), "rmb_wt": str(v["rmb_wt"])} for k, v in li_cost_curve.items()},
    },
    "kill_q1_matrices": {
        "matrix_1a_potash": matrix_1a,
        "matrix_1b_lithium": matrix_1b,
        "matrix_1c_joint": matrix_1c,
    },
    "checks": checks,
}

out_path = os.path.join(os.path.dirname(__file__), "盐湖股份_第一章资源钾锂供需与成本曲线复算_20261227.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out_data, f, ensure_ascii=False, indent=2)

print(f"Total checks: {len(checks)}, Passed: {passed}, Failed: {len(failed)}")
if failed:
    for c in failed:
        print("FAIL:", c)
    raise SystemExit(1)
