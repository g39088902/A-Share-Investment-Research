#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
广日股份（600894.SH）第 4 章：重估净资产（SOTP / NAV）、≥60% 股东回报规划续期博弈与电梯同业横比审计
Python Decimal 零残差复算与校验脚本（修正 26Q3 应付股利零双扣版）
生成：../重估NAV股东回报与同业横比复算数据_20261213.json
"""

from decimal import Decimal, ROUND_HALF_UP
import json
import os
import requests

D = Decimal
assert_count = 0
failed_assertions = 0


def check(cond: bool, msg: str):
    global assert_count, failed_assertions
    assert_count += 1
    if not cond:
        failed_assertions += 1
        raise AssertionError(f"ASSERTION FAILED: {msg}")


def q(val: Decimal, unit: str = "0.01") -> str:
    return str(val.quantize(D(unit), rounding=ROUND_HALF_UP))


def q4(val: Decimal) -> str:
    return str(val.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def wan(val: Decimal) -> str:
    return q(val / D("1e4"), "0.01")


def yi(val: Decimal) -> str:
    return q(val / D("1e8"), "0.01")


def yi4(val: Decimal) -> str:
    return q4(val / D("1e8"))


def pct(num: Decimal, den: Decimal, dp: str = "0.01") -> Decimal:
    return (num / den * D("100")).quantize(D(dp), rounding=ROUND_HALF_UP)


# ==============================================================================
# 0. 冻结估值截面与 Ch1-Ch3 交接底数（2026-12-11 收盘）
# ==============================================================================
anchor = {
    "close_date": "2026-12-11",
    "price": D("7.66"),
    "shares": D("847206229"),
    "mkt_cap": D("7.66") * D("847206229"),  # 6,489,599,714.14
    "equity_parent_26q3": D("8757491560.33"),
    "nci_26q3": D("370812977.66"),
    "total_equity_26q3": D("9128304537.99"),
    "total_assets_26q3": D("14444168193.11"),
    "total_liab_26q3": D("5315863655.12"),
    "np_parent_fy25": D("689310453.92"),
    "np_parent_9m25": D("398000746.33"),
    "np_parent_9m26": D("286536438.94"),
    "ttm_dps": D("0.50"),
}
anchor["np_parent_ttm"] = anchor["np_parent_fy25"] - anchor["np_parent_9m25"] + anchor["np_parent_9m26"]
anchor["bvps_26q3"] = anchor["equity_parent_26q3"] / anchor["shares"]
anchor["pb_26q3"] = anchor["price"] / anchor["bvps_26q3"]
anchor["pe_ttm"] = anchor["mkt_cap"] / anchor["np_parent_ttm"]
anchor["roe_ttm_pct"] = pct(anchor["np_parent_ttm"], anchor["equity_parent_26q3"])
anchor["div_yield_pct"] = pct(anchor["ttm_dps"], anchor["price"])

check(anchor["total_assets_26q3"] == anchor["total_liab_26q3"] + anchor["total_equity_26q3"], "26Q3 BS balance")
check(q(anchor["mkt_cap"] / D("1e8"), "0.0001") == "64.8960", "Mkt cap == 64.8960亿")
check(q(anchor["bvps_26q3"], "0.0001") == "10.3369", "26Q3 BVPS == 10.3369")
check(q(anchor["pb_26q3"], "0.0001") == "0.7410", "26Q3 PB == 0.7410")
check(q(anchor["np_parent_ttm"] / D("1e8"), "0.0001") == "5.7785", "TTM NP == 5.7785亿")
check(q(anchor["pe_ttm"]) == "11.23", "PE(TTM) == 11.23")
check(q(anchor["div_yield_pct"]) == "6.53", "Div yield == 6.53%")
check(str(anchor["roe_ttm_pct"]) == "6.60", "ROE(TTM) == 6.60%")

# 校验 26Q3 未分配利润已扣减 26H1 中期已宣告红利 0.8472亿（26-11-13 派现不伤净资产）
re_25ye = D("5341374587.27")
re_26q3 = D("5204823086.61")
div_fy25_final = D("340671344.80")
div_26h1_mid = D("84720622.90")
re_expected_with_mid = re_25ye + anchor["np_parent_9m26"] - div_fy25_final - div_26h1_mid
check(abs(re_26q3 - re_expected_with_mid) < D("3000000"), "26Q3 RE already deducted 26H1 interim dividend (diff < 3M from buyback cancellation)")

# 2026Q3 长期股权投资 & 国发广日基金防重算验证
lti_26h1 = D("2954626899.55")
lti_26q3 = D("3096744413.62")
lti_q3_delta = lti_26q3 - lti_26h1
assoc_inc_26h1 = D("118818939.55")
assoc_inc_9m26 = D("261726703.53")
assoc_inc_q3 = assoc_inc_9m26 - assoc_inc_26h1
check(q(lti_q3_delta / D("1e8")) == "1.42", "26Q3 LTI delta == +1.42亿")
check(q(assoc_inc_q3 / D("1e8")) == "1.43", "26Q3 assoc income == +1.43亿")
check(abs(lti_q3_delta - assoc_inc_q3) < D("1000000"), "26Q3 LTI delta matches Q3 assoc income within 1M")

hitachi_lti_26h1 = D("2778630901.33")
guofa_lti_26h1 = D("120600979.40")
gongkong_lti_26h1 = D("50519144.05")
aftermarket_lti_26h1 = D("4875874.77")
check(hitachi_lti_26h1 + guofa_lti_26h1 + gongkong_lti_26h1 + aftermarket_lti_26h1 == lti_26h1, "26H1 LTI sum exact")

guofa_net_assets_26h1 = D("603140819.50")
guofa_noncurrent_yida10 = D("100000000.00")
guofa_liquid_assets_26h1 = D("504021683.26")
guofa_liab_26h1 = D("880863.76")
check(guofa_liquid_assets_26h1 + guofa_noncurrent_yida10 - guofa_liab_26h1 == guofa_net_assets_26h1, "Guofa fund BS balance")
yida_indirect_pct_via_fund = D("0.20") * D("0.10")
yida_direct_pct = D("0.45")
yida_total_econ_pct = yida_direct_pct + yida_indirect_pct_via_fund
check(yida_total_econ_pct == D("0.47"), "Yida 47% economic interest vs 55% consolidated voting")

# 26Q3 资金与负债截面（接 Ch3）
cash_total_26q3 = D("3952455195.78")
cash_equiv_26q3 = D("3803430614.92")
non_equiv_cash_26q3 = cash_total_26q3 - cash_equiv_26q3  # 149,024,580.86
debt_st_26q3 = D("474888214.38")
debt_1y_26q3 = D("4533491.88")
debt_lt_26q3 = D("0")
debt_lease_26q3 = D("4236493.44")
debt_total_26q3 = debt_st_26q3 + debt_1y_26q3 + debt_lt_26q3 + debt_lease_26q3  # 483,658,199.70
net_cash_L0 = cash_total_26q3 - debt_total_26q3  # 3,468,796,996.08
net_cash_L1 = cash_equiv_26q3 - debt_total_26q3  # 3,319,772,415.22
div_payable_26q3 = D("112316365.24")
net_cash_ex_divpay = net_cash_L0 - div_payable_26q3  # 3,356,480,630.84 (33.5648亿，全口径扣全部应付股利)
net_cash_L2 = net_cash_L1 - div_payable_26q3         # 3,207,456,049.98 (32.0746亿，再扣1.4902亿非等价物)
wc_buffer_base = D("526640000.00")
nci_cash_holdback = D("150000000.00")
net_cash_L3_base = net_cash_L2 - wc_buffer_base      # 2,680,816,049.98
net_cash_L3_strict = net_cash_L3_base - nci_cash_holdback  # 2,530,816,049.98

check(yi4(net_cash_L0) == "34.6880", "L0 net cash == 34.6880亿")
check(yi4(net_cash_L1) == "33.1977", "L1 net cash == 33.1977亿")
check(yi4(net_cash_ex_divpay) == "33.5648", "Net cash ex-divpay == 33.5648亿")
check(yi4(net_cash_L2) == "32.0746", "L2 net cash == 32.0746亿")
check(net_cash_ex_divpay - non_equiv_cash_26q3 == net_cash_L2, "ex-divpay - non_equiv == L2 exact 0.00")
check(yi(net_cash_L3_base) == "26.81", "L3 base net cash == 26.81亿")
check(yi(net_cash_L3_strict) == "25.31", "L3 strict net cash == 25.31亿")

# 26Q3 其他非流动金融资产盯市
fvtpl_26q3_book = D("659675478.82")
xinzhu_shares = D("32268492")
xinzhu_q3_price = D("5.48")
xinzhu_1211_price = D("5.10")
xinzhu_q3_mv = xinzhu_shares * xinzhu_q3_price
xinzhu_1211_mv = xinzhu_shares * xinzhu_1211_price
xinzhu_mtm_delta = xinzhu_1211_mv - xinzhu_q3_mv
check(q(xinzhu_mtm_delta) == "-12262026.96", "Xinzhu MTM delta 9/30->12/11")

fvtpl_ex_xinzhu_26q3 = fvtpl_26q3_book - xinzhu_q3_mv
hitachi_sh_26h1 = D("108187300.00")
hitachi_tj_26h1 = D("65970500.00")
hitachi_sub_total = hitachi_sh_26h1 + hitachi_tj_26h1
shanxi_pingyang_26h1 = D("16772600.00")
funds_fvtpl_26h1 = D("202887517.06") + D("85476691.48")
check(hitachi_sub_total + shanxi_pingyang_26h1 + funds_fvtpl_26h1 == D("479294608.54"), "26H1 FVTPL ex-Xinzhu")
fvtpl_q3_non_xinzhu_adj = fvtpl_ex_xinzhu_26q3 - D("479294608.54")
check(q(fvtpl_q3_non_xinzhu_adj / D("1e4")) == "354.95", "26Q3 non-Xinzhu FVTPL delta == +354.95万")

# 投房/固资/无形资产土地底数校验（26H1）
ip_net_26h1 = D("83867693.23")
ip_gross_26h1 = D("133420163.33")
ip_depr_26h1 = D("37720808.04")
ip_imp_26h1 = D("11831662.06")
check(ip_gross_26h1 - ip_depr_26h1 - ip_imp_26h1 == ip_net_26h1, "26H1 IP net == 8,386.77万")

fa_bld_net_26h1 = D("1069958961.58")
land_net_26h1 = D("223429268.84")
check(yi(fa_bld_net_26h1 + land_net_26h1) == "12.93", "26H1 building + land book net == 12.93亿")
rent_inc_26h1 = D("3722785.03")
rent_ann_est = rent_inc_26h1 * D("2")
ip_implied_55pct = rent_ann_est / D("0.055")
check(yi(ip_implied_55pct) == "1.35", "IP implied value at 5.5% cap rate ≈ 1.35亿")

# ==============================================================================
# 模块 1：2026Q3 归母净资产 0.00 元零双扣拆壳 & Path A / Path B 双路径 SOTP / NAV 模型
# ==============================================================================
# 将法定归母净资产 8,757,491,560.33 元 精确拆分为四模块（已把 1.1232 亿应付股利从经营负债移入模块 A 扣减，彻底杜绝双扣！）：
mod_A_net_cash_ex_divpay = net_cash_ex_divpay     # 3,356,480,630.84 (33.5648亿)
mod_B_lti_26q3 = lti_26q3                         # 3,096,744,413.62 (30.9674亿)
mod_C_fvtpl_26q3 = fvtpl_26q3_book                #   659,675,478.82 ( 6.5968亿)
mod_D_ops_parent_book = anchor["equity_parent_26q3"] - (mod_A_net_cash_ex_divpay + mod_B_lti_26q3 + mod_C_fvtpl_26q3)

ops_assets_26q3 = anchor["total_assets_26q3"] - cash_total_26q3 - lti_26q3 - fvtpl_26q3_book
ops_liab_ex_divpay_26q3 = anchor["total_liab_26q3"] - debt_total_26q3 - div_payable_26q3
ops_net_assets_total_26q3 = ops_assets_26q3 - ops_liab_ex_divpay_26q3
mod_D_direct = ops_net_assets_total_26q3 - anchor["nci_26q3"]

check(mod_D_ops_parent_book == mod_D_direct, "Module D direct BS reconciliation == 0.00")
check(yi4(mod_D_ops_parent_book) == "16.4459", "Module D book == 16.4459亿")
check(mod_A_net_cash_ex_divpay + mod_B_lti_26q3 + mod_C_fvtpl_26q3 + mod_D_ops_parent_book == anchor["equity_parent_26q3"], "4-module sum == statutory 26Q3 Parent Equity")

lti_funds_26h1 = guofa_lti_26h1 + gongkong_lti_26h1 + aftermarket_lti_26h1
hitachi_book_26q3_est = lti_26q3 - lti_funds_26h1
check(hitachi_book_26q3_est + lti_funds_26h1 == lti_26q3, "26Q3 LTI split")
check(yi4(hitachi_book_26q3_est) == "29.2075", "Hitachi 26Q3 est book == 29.2075亿")
check(yi4(lti_funds_26h1) == "1.7600", "LTI funds 26H1 == 1.7600亿")

# 日立电梯（中国）30% 股权多法估值
hitachi_pe_pess = D("439000000.00") * D("6.5")   # 28.535亿
hitachi_pe_base = D("499000000.00") * D("8.0")   # 39.920亿
hitachi_pe_opt  = D("549000000.00") * D("9.5")   # 52.155亿
ddm_pess = D("373000000.00") / (D("0.105") - D("-0.015"))  # 31.08亿
ddm_base = D("424000000.00") / (D("0.100") - D("0.000"))   # 42.40亿
ddm_opt  = D("466000000.00") / (D("0.095") - D("0.010"))   # 54.82亿
check(yi(ddm_pess) == "31.08", "DDM pess == 31.08亿")
check(yi(ddm_base) == "42.40", "DDM base == 42.40亿")
check(yi(ddm_opt) == "54.82", "DDM opt == 54.82亿")

# 金融资产与联营基金重估
other_fin_funds_book = funds_fvtpl_26h1 + lti_funds_26h1 + shanxi_pingyang_26h1 + fvtpl_q3_non_xinzhu_adj
check(xinzhu_q3_mv + hitachi_sub_total + other_fin_funds_book == fvtpl_26q3_book + lti_funds_26h1, "Fin+Fund pool == 8.3567亿")

fin_val_pess = xinzhu_1211_mv * D("0.80") + hitachi_sub_total * D("0.85") + other_fin_funds_book * D("0.60")
fin_val_base = xinzhu_1211_mv + hitachi_sub_total * D("1.00") + other_fin_funds_book * D("0.75")
fin_val_opt  = xinzhu_1211_mv + hitachi_sub_total * D("1.20") + other_fin_funds_book * D("0.90")

# 自营实业重估（以 16.4459亿 为账面起算点，严防重复扣减）
impair_base = D("121560000.00")
impair_stress = D("309200000.00")
ops_val_pess = (mod_D_ops_parent_book - impair_stress) * D("0.50")
ops_val_base = (mod_D_ops_parent_book - impair_base) * D("0.70")
ops_val_opt  = mod_D_ops_parent_book

# Path A 直接从法定 26Q3 归母净资产 87.5749 亿元起算（零双扣！）
adj_hitachi_pess = hitachi_pe_pess - hitachi_book_26q3_est
adj_hitachi_base = hitachi_pe_base - hitachi_book_26q3_est
adj_hitachi_opt  = hitachi_pe_opt  - hitachi_book_26q3_est

adj_fin_pess = fin_val_pess - (mod_C_fvtpl_26q3 + lti_funds_26h1)
adj_fin_base = fin_val_base - (mod_C_fvtpl_26q3 + lti_funds_26h1)
adj_fin_opt  = fin_val_opt  - (mod_C_fvtpl_26q3 + lti_funds_26h1)

adj_ops_pess = ops_val_pess - mod_D_ops_parent_book
adj_ops_base = ops_val_base - mod_D_ops_parent_book
adj_ops_opt  = ops_val_opt  - mod_D_ops_parent_book

cash_haircut_pess = -non_equiv_cash_26q3 * D("0.50")
cash_haircut_base = D("0")
cash_haircut_opt  = D("0")

nav_pathA_pess = anchor["equity_parent_26q3"] + adj_hitachi_pess + adj_fin_pess + adj_ops_pess + cash_haircut_pess
nav_pathA_base = anchor["equity_parent_26q3"] + adj_hitachi_base + adj_fin_base + adj_ops_base + cash_haircut_base
nav_pathA_opt  = anchor["equity_parent_26q3"] + adj_hitachi_opt  + adj_fin_opt  + adj_ops_opt  + cash_haircut_opt

# Path B 以 net_cash_ex_divpay (33.5648亿) 为净现金底座
nav_pathB_pess = (net_cash_ex_divpay + cash_haircut_pess) + hitachi_pe_pess + fin_val_pess + ops_val_pess
nav_pathB_base = (net_cash_ex_divpay + cash_haircut_base) + hitachi_pe_base + fin_val_base + ops_val_base
nav_pathB_opt  = (net_cash_ex_divpay + cash_haircut_opt)  + hitachi_pe_opt  + fin_val_opt  + ops_val_opt

check(nav_pathA_pess == nav_pathB_pess, "Path A == Path B (Pess)")
check(nav_pathA_base == nav_pathB_base, "Path A == Path B (Base)")
check(nav_pathA_opt  == nav_pathB_opt,  "Path A == Path B (Opt)")

# 附：L2 可用净现金 (32.0746亿，再扣 1.4902亿 非等价物) 对照基准 NAV
nav_pathB_L2_base = net_cash_L2 + hitachi_pe_base + fin_val_base + ops_val_base
check(nav_pathB_base - nav_pathB_L2_base == non_equiv_cash_26q3, "Base - L2 Base == non_equiv_cash exact 0.00")

nav_liquidation = net_cash_L2 + hitachi_book_26q3_est + (xinzhu_1211_mv + hitachi_sub_total + other_fin_funds_book * D("0.50")) + ops_val_pess

uncalled_funds = D("332070000.00")
yida_buyout_floor = D("550000000.00")

# 现价 7.66 元四维反推（基于零双扣净现金底座 net_cash_ex_divpay = 33.5648亿）
ev_ex_cash_exdivpay = anchor["mkt_cap"] - net_cash_ex_divpay
ev_ex_cash_L2       = anchor["mkt_cap"] - net_cash_L2
ev_ex_cash_L3b      = anchor["mkt_cap"] - net_cash_L3_base
implied_hitachi_if_ops0 = ev_ex_cash_exdivpay - fin_val_base
implied_hitachi_pe_if_ops0 = implied_hitachi_if_ops0 / D("499000000.00")
implied_hitachi_div_yield_if_ops0 = pct(D("424000000.00"), implied_hitachi_if_ops0)
implied_ops_at_base_hitachi = ev_ex_cash_exdivpay - hitachi_pe_base - fin_val_base
holding_discount_base_pct = pct(nav_pathA_base - anchor["mkt_cap"], nav_pathA_base)
holding_discount_pess_pct = pct(nav_pathA_pess - anchor["mkt_cap"], nav_pathA_pess)

# ==============================================================================
# 模块 2：股东回报历史、续期博弈、证监会 10 号指引破净日历与回购套利
# ==============================================================================
div_history = [
    {"year": "2016", "np_parent_yuan": D("1068219041.32"), "dps": D("0.38"), "cash_div_yuan": D("326779820.10"), "buyback_cancel_yuan": D("0"), "note": "含土地收储/补助非经3.46亿"},
    {"year": "2017", "np_parent_yuan": D("398449421.74"),  "dps": D("0.14"), "cash_div_yuan": D("120392565.30"), "buyback_cancel_yuan": D("0"), "note": ""},
    {"year": "2018", "np_parent_yuan": D("134063510.26"),  "dps": D("0.05"), "cash_div_yuan": D("42997344.75"),  "buyback_cancel_yuan": D("0"), "note": ""},
    {"year": "2019", "np_parent_yuan": D("426593103.35"),  "dps": D("0.15"), "cash_div_yuan": D("128992034.25"), "buyback_cancel_yuan": D("0"), "note": ""},
    {"year": "2020", "np_parent_yuan": D("712514330.41"),  "dps": D("0.40"), "cash_div_yuan": D("343978758.00"), "buyback_cancel_yuan": D("0"), "note": "当年收到日立特别分红1.23亿"},
    {"year": "2021", "np_parent_yuan": D("645195602.32"),  "dps": D("0.23"), "cash_div_yuan": D("197787785.85"), "buyback_cancel_yuan": D("0"), "note": ""},
    {"year": "2022", "np_parent_yuan": D("512621001.11"),  "dps": D("0.18"), "cash_div_yuan": D("154790441.10"), "buyback_cancel_yuan": D("0"), "note": ""},
    {"year": "2023", "np_parent_yuan": D("761696447.82"),  "dps": D("0.54"), "cash_div_yuan": D("464371323.30"), "buyback_cancel_yuan": D("0"), "note": "2023-03日立特别分红4.20亿"},
    {"year": "2024", "np_parent_yuan": D("811664257.03"),  "dps": D("1.35"), "cash_div_yuan": D("1165458008.25"), "buyback_cancel_yuan": D("0"), "note": "中报0.75元(6.512亿)+年报0.60元(5.142亿)；2024-2026规划首年"},
    {"year": "2025", "np_parent_yuan": D("689310453.92"),  "dps": D("0.50"), "cash_div_yuan": D("425839181.00"), "buyback_cancel_yuan": D("199974450.68"), "note": "中报0.10元(0.852亿)+年报0.40元(3.407亿)+竞价注销回购2.00亿"},
]
check(D("651224321.25") + D("514233687.00") == D("1165458008.25"), "2024 cash div exact")
check(D("85167836.20") + D("340671344.80") == D("425839181.00"), "2025 cash div exact")
check(D("464371323.30") + D("1165458008.25") + D("425839181.00") == D("2055668512.55"), "2023-2025 3Y cash div == 2,055,668,512.55")
check(D("2055668512.55") + D("199974450.68") == D("2255642963.23"), "2023-2025 cash+buyback == 2,255,642,963.23")
for row in div_history:
    check(row["np_parent_yuan"] > 0 and row["cash_div_yuan"] > 0, f"{row['year']} positive NP and div")

cum_10y_np = sum(x["np_parent_yuan"] for x in div_history)
cum_10y_div = sum(x["cash_div_yuan"] for x in div_history)
cum_10y_buyback = sum(x["buyback_cancel_yuan"] for x in div_history)
cum_10y_payout_pct = pct(cum_10y_div, cum_10y_np)
cum_10y_total_return_pct = pct(cum_10y_div + cum_10y_buyback, cum_10y_np)
check(yi(cum_10y_np) == "61.60", "10Y cum NP == 61.60亿")
check(yi(cum_10y_div) == "33.71", "10Y cum cash div == 33.71亿")
check(str(cum_10y_payout_pct) == "54.73", "10Y cum payout == 54.73%")
check(str(cum_10y_total_return_pct) == "57.97", "10Y cum total return == 57.97%")

parent_share_cap_26q3 = D("847206229.00")
parent_surplus_26q3 = D("428578872.73")
parent_surplus_ratio = pct(parent_surplus_26q3, parent_share_cap_26q3)
check(str(parent_surplus_ratio) == "50.59", "Statutory surplus reserve ratio == 50.59% (>50% cap)")
parent_undist_26h1 = D("3971922764.12")
parent_cash_26h1 = D("1606433942.54")

fy26_scenarios = {}
for label, fy26_np in [("悲观", D("417000000")), ("基准", D("477000000")), ("修复", D("527000000"))]:
    rows = {}
    for pr_label, pr in [("60%", D("0.60")), ("50%", D("0.50")), ("40%", D("0.40"))]:
        tot_div = fy26_np * pr
        full_dps = tot_div / anchor["shares"]
        final_dps = max(D("0"), full_dps - D("0.10"))
        dy_pct = pct(full_dps, anchor["price"])
        rows[pr_label] = {
            "total_div_yi": yi(tot_div),
            "full_year_dps": q(full_dps),
            "final_dps_after_mid": q(final_dps),
            "implied_yield_pct": str(dy_pct),
        }
    fy26_scenarios[label] = {"fy26e_np_yi": yi(fy26_np), "payouts": rows}

plan27_29_scenarios = {}
for label, np27 in [("下行(3.80亿)", D("380000000")), ("基准(4.80亿)", D("480000000")), ("修复(5.60亿)", D("560000000"))]:
    rows = {}
    for pr_label, pr in [("60%", D("0.60")), ("50%", D("0.50")), ("40%", D("0.40")), ("30%", D("0.30"))]:
        tot_div = np27 * pr
        dps = tot_div / anchor["shares"]
        dy = pct(dps, anchor["price"])
        rows[pr_label] = {"total_div_yi": yi(tot_div), "dps": q(dps), "yield_pct": str(dy)}
    plan27_29_scenarios[label] = rows

r_kline = requests.get(
    "https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param=sh600894,day,2024-01-01,2026-12-13,900,",
    timeout=15,
).json()
daily_bars = r_kline["data"]["sh600894"]["day"]
bvps_24ar_incl = D("8812603629.70") / D("873858595")
bvps_24ar_excl = D("8812603629.70") / D("857056145")
bvps_25ar = D("8881112459.02") / D("851678362")

def get_bvps_threshold(dt_str: str, mode: str) -> Decimal:
    if dt_str >= "2026-03-31":
        return bvps_25ar
    elif dt_str >= "2025-04-09":
        return bvps_24ar_incl if mode == "strict_incl" else bvps_24ar_excl
    return D("10.7681")

last_above_incl = None
last_above_excl = None
for bar in daily_bars:
    dt, close_p = bar[0], D(bar[2])
    if close_p >= get_bvps_threshold(dt, "strict_incl"):
        last_above_incl = (dt, str(close_p))
    if close_p >= get_bvps_threshold(dt, "excl"):
        last_above_excl = (dt, str(close_p))

consec_days_incl = sum(1 for b in daily_bars if b[0] > last_above_incl[0])
consec_days_excl = sum(1 for b in daily_bars if b[0] > last_above_excl[0])
check(last_above_incl[0] == "2025-10-15", "Last close >= 10.0847 is 2025-10-15")
check(last_above_excl[0] == "2025-09-08", "Last close >= 10.2824 is 2025-09-08")
check(consec_days_incl >= 280 and consec_days_excl >= 300, "Over 12 months broken book confirmed")

rep_shares = D("16802450")
rep_cost = D("199974450.68")
rep_avg_px = rep_cost / rep_shares
check(q(rep_avg_px) == "11.90", "Historical buyback avg price == 11.90")
sim_2y_shares = D("200000000") / anchor["price"]
sim_5y_shares = D("500000000") / anchor["price"]
bvps_after_2y = (anchor["equity_parent_26q3"] - D("200000000")) / (anchor["shares"] - sim_2y_shares)
bvps_after_5y = (anchor["equity_parent_26q3"] - D("500000000")) / (anchor["shares"] - sim_5y_shares)
bvps_accr_2y_pct = pct(bvps_after_2y - anchor["bvps_26q3"], anchor["bvps_26q3"])
bvps_accr_5y_pct = pct(bvps_after_5y - anchor["bvps_26q3"], anchor["bvps_26q3"])
eps_accr_2y_pct = pct(anchor["shares"] / (anchor["shares"] - sim_2y_shares) - D("1"), D("1"))
eps_accr_5y_pct = pct(anchor["shares"] / (anchor["shares"] - sim_5y_shares) - D("1"), D("1"))
check(bvps_accr_2y_pct > 0 and bvps_accr_5y_pct > 0, "Buyback below BVPS is accretive")

# ==============================================================================
# 模块 3：国内外 8 家电梯同业统一截面横比（2026-12-11 截面）
# ==============================================================================
fx = {"USD": D("6.7088"), "EUR": D("7.2164"), "CHF": D("7.7473"), "CNY": D("1.0000")}

sh_shares = D("1007294745") - D("5010212")
check(sh_shares == D("1002284533"), "Shanghai Electric shares post B-share cancel == 1,002,284,533")
sh_cash_26q3 = D("13944047842.95") + D("5329166.87")
sh_debt_26q3 = D("14510000.00") + D("25195587.19") + D("35263809.04")
sh_net_cash_cons = sh_cash_26q3 - sh_debt_26q3
sh_parent_cash_26h1 = D("5444890691.95")
sh_sub_cash_est = sh_cash_26q3 - sh_parent_cash_26h1 - sh_debt_26q3
sh_net_cash_attr_est = sh_parent_cash_26h1 + sh_sub_cash_est * D("0.52")
sh_nci_np_ttm = D("397998918.68") - D("311566431.25") + D("312044969.05")
sh_nci_pretax_est = sh_nci_np_ttm / D("0.85")
sh_ebit_core_cons = (
    (D("1307407972.29") + D("4273414.71") - D("237878553.81"))
    - (D("1066028718.52") + D("2270875.11") - D("181310918.59"))
    + (D("948871626.87") + D("1671546.81") - D("128536465.88"))
)
sh_ebit_core_attr_est = sh_ebit_core_cons - sh_nci_pretax_est
sh_net_int_ttm = (
    (D("237878553.81") - D("4273414.71"))
    - (D("181310918.59") - D("2270875.11"))
    + (D("128536465.88") - D("1671546.81"))
)

kl_cash_26q3 = D("978946027.31") + D("1033497240.84") + D("330000000.00") + D("270391083.00") + D("187000000.00")
kl_debt_26q3 = D("2186480.00")
kl_net_cash = kl_cash_26q3 - kl_debt_26q3

ky_cash_26q3 = D("196026669.46") + D("574655299.81")
ky_debt_26q3 = D("82474956.32")
ky_net_cash = ky_cash_26q3 - ky_debt_26q3

ml_cash_26q3 = D("352581491.89") + D("378934699.25") + D("75201945.20") + D("102576041.36")
ml_debt_26q3 = D("11548068.89")
ml_net_cash = ml_cash_26q3 - ml_debt_26q3

gr_ebt_ttm = D("733279007.64") - D("424623405.31") + D("305652930.60")
gr_intexp_ttm = D("4342356.11") - D("1999012.27") + D("3204093.84")
gr_intinc_ttm = D("81198370.12") - D("59175512.65") + D("50493271.76")
gr_assoc_ttm = D("507964229.30") - D("232923671.30") + D("261726703.53")
gr_net_int_ttm = gr_intinc_ttm - gr_intexp_ttm
gr_core_ebit_incl_assoc = gr_ebt_ttm + gr_intexp_ttm - gr_intinc_ttm
gr_core_ebit_ex_assoc = gr_core_ebit_incl_assoc - gr_assoc_ttm
gr_hitachi_pretax_ebit_ttm = gr_assoc_ttm / D("0.85")
gr_lookthrough_ebit = gr_core_ebit_ex_assoc + gr_hitachi_pretax_ebit_ttm
gr_ev_ex_divpay = anchor["mkt_cap"] - net_cash_ex_divpay
gr_ev_L3b = anchor["mkt_cap"] - net_cash_L3_base
gr_lookthrough_ev_ebit = gr_ev_ex_divpay / gr_lookthrough_ebit
gr_lookthrough_ev_ebit_L3b = gr_ev_L3b / gr_lookthrough_ebit

gr_np_ex_interest = anchor["np_parent_ttm"] - gr_net_int_ttm * D("0.85")
gr_ex_cash_core_pe_exdivpay = gr_ev_ex_divpay / gr_np_ex_interest
gr_ex_cash_core_pe_L3b = gr_ev_L3b / gr_np_ex_interest

sh_ev_attr = D("16.26") * sh_shares - sh_net_cash_attr_est
sh_ev_ebit_attr = sh_ev_attr / sh_ebit_core_attr_est
sh_np_parent_ttm = D("792469348.62") - D("704878310.90") + D("590637811.25")
sh_np_ex_interest_est = sh_np_parent_ttm - sh_net_int_ttm * D("0.71") * D("0.85")
sh_ex_cash_core_pe = sh_ev_attr / sh_np_ex_interest_est
check(q(sh_ev_ebit_attr) == "11.98", "Shanghai Electric EV_attr/EBIT_attr == 11.98x")

peers_raw = [
    {
        "name": "广日股份", "code": "600894.SH", "ccy": "CNY", "price": D("7.66"), "shares": anchor["shares"],
        "equity_parent": anchor["equity_parent_26q3"],
        "rev_ttm": D("7245603231.30") - D("4817123712.95") + D("4856233049.49"),
        "np_ttm": anchor["np_parent_ttm"],
        "ebit_core_ttm": gr_lookthrough_ebit,
        "net_cash_cons": net_cash_L0,
        "net_cash_attr": net_cash_ex_divpay,
        "dps_ttm": D("0.50"),
        "aftermarket_pct": "未单列（整机及后市场49.2%；配件61.6%销日立）",
        "ar_25ye": D("2713967096.51"), "ar_26q3": D("2580611174.45"), "bad_debt_pct_25ye": "12.59%",
        "note": "含日立30%账面29.21亿；扣全部应付股利后净现金33.56亿，EV_attr/穿透EBIT为4.88x（按L3冗余现金26.81亿为5.93x），Ex-Cash PE 5.42x（扣息6.01x）"
    },
    {
        "name": "上海机电", "code": "600835.SH", "ccy": "CNY", "price": D("16.26"), "shares": sh_shares,
        "equity_parent": D("14298021831.00"),
        "rev_ttm": D("19294378577.10") - D("14708751237.99") + D("14799805525.80"),
        "np_ttm": sh_np_parent_ttm,
        "ebit_core_ttm": sh_ebit_core_attr_est,
        "net_cash_cons": sh_net_cash_cons,
        "net_cash_attr": sh_net_cash_attr_est,
        "dps_ttm": D("0.36"),
        "aftermarket_pct": "未单列（2025年报未拆分维保/新梯占比）",
        "ar_25ye": D("4077853898.28"), "ar_26q3": D("4227484487.79"), "bad_debt_pct_25ye": "41.46%",
        "note": "并表上海三菱(52%)：合并净现金138.74亿含79.41亿存放财务公司，归母穿透净现金约98.28亿；归母穿透EV/EBIT 11.98x（合并6.41x）；FY25派息0.36元(26H1未派中期息)"
    },
    {
        "name": "康力电梯", "code": "002367.SZ", "ccy": "CNY", "price": D("5.01"), "shares": D("797745456"),
        "equity_parent": D("3608444216.44"),
        "rev_ttm": D("4447654456.62") - D("3069232336.02") + D("2881139891.83"),
        "np_ttm": D("330179177.81") - D("320992798.60") + D("117414893.23"),
        "ebit_core_ttm": (
            (D("383990323.45") + D("3675463.67") - D("17199511.49"))
            - (D("362813367.62") + D("2999281.06") - D("13377745.03"))
            + (D("118955092.91") + D("2157266.22") - D("9574483.84"))
        ),
        "net_cash_cons": kl_net_cash,
        "net_cash_attr": kl_net_cash,
        "dps_ttm": D("0.15"),
        "aftermarket_pct": "14.27%（安装及维保 6.35亿，FY25）",
        "ar_25ye": D("1256698815.92"), "ar_26q3": D("1400350924.07"), "bad_debt_pct_25ye": "35.83%",
        "note": "净现金含10.33亿理财+6.00亿大额存单+1.87亿1Y定期存款；26Q3归母净利-84.79%，OCF转负-0.44亿"
    },
    {
        "name": "快意电梯", "code": "002774.SZ", "ccy": "CNY", "price": D("12.64"), "shares": D("336687900"),
        "equity_parent": D("1126159355.27"),
        "rev_ttm": D("1458996463.49") - D("951165656.76") + D("951701005.42"),
        "np_ttm": D("71688188.13") - D("52061590.21") + D("11445273.00"),
        "ebit_core_ttm": (
            (D("98335143.55") + D("632541.79") - D("782046.11"))
            - (D("59134090.13") + D("470248.40") - D("682738.39"))
            + (D("11326816.23") + D("625827.16") - D("211899.73"))
        ),
        "net_cash_cons": ky_net_cash,
        "net_cash_attr": ky_net_cash,
        "dps_ttm": D("0.30"),
        "aftermarket_pct": "16.19%（安装维保 2.36亿，FY25；海外14.19%）",
        "ar_25ye": D("275331211.58"), "ar_26q3": D("248404538.15"), "bad_debt_pct_25ye": "25.21%",
        "note": "净现金含5.75亿理财产品；26Q3单季转亏-615万、9M26扣非-689万"
    },
    {
        "name": "梅轮电梯", "code": "603321.SH", "ccy": "CNY", "price": D("5.69"), "shares": D("348024469"),
        "equity_parent": D("1453993227.79"),
        "rev_ttm": D("677567857.51") - D("496800351.06") + D("486688684.34"),
        "np_ttm": D("32254605.56") - D("28118637.07") + D("26056091.02"),
        "ebit_core_ttm": (
            (D("28765429.21") + D("525344.66") - D("12613144.93"))
            - (D("29096699.38") + D("209999.99") - D("11138706.50"))
            + (D("25494176.49") + D("517167.94") - D("4416710.86"))
        ),
        "net_cash_cons": ml_net_cash,
        "net_cash_attr": ml_net_cash,
        "dps_ttm": D("0.05"),
        "aftermarket_pct": "15.28%（安装及维保 1.04亿，FY25）",
        "ar_25ye": D("252735981.06"), "ar_26q3": D("254525096.96"), "bad_debt_pct_25ye": "23.24%",
        "note": "净现金含3.79亿理财+1.78亿大额定期存单（不含1.43亿非上市股权）；26Q3单季净利-49.01%"
    },
    {
        "name": "OTIS", "code": "OTIS.N", "ccy": "USD", "price": D("70.95"), "shares": D("380710513"),
        "equity_parent": D("-5430000000"),
        "rev_ttm": D("15135000000"),
        "np_ttm": D("1552000000"),
        "ebit_core_ttm": D("2320000000"),
        "net_cash_cons": D("-7409000000"),
        "net_cash_attr": D("-7409000000"),
        "dps_ttm": D("1.72"),
        "aftermarket_pct": "67.14%（9M26 Service；FY25 65.43%）",
        "ar_25ye": D("3688000000"), "ar_26q3": D("4058000000"), "bad_debt_pct_25ye": "—",
        "note": "负净资产系历史分拆与巨额杠杆回购所致，PB/ROE不适用；DSO 93.4天"
    },
    {
        "name": "KONE", "code": "KNEBV.HE", "ccy": "EUR", "price": D("61.40"), "shares": D("518287772"),
        "equity_parent": D("2798300000"),
        "rev_ttm": D("11512800000"),
        "np_ttm": D("987700000"),
        "ebit_core_ttm": D("1331400000"),
        "net_cash_cons": D("716100000"),
        "net_cash_attr": D("716100000"),
        "dps_ttm": D("1.80"),
        "aftermarket_pct": "63%（FY25 Service 42% + Modernization 21%）",
        "ar_25ye": D("2516000000"), "ar_26q3": D("2516000000"), "bad_debt_pct_25ye": "—",
        "note": "含A/B全股本剔库存；26Q3净现金7.16亿欧元；Trade Receivables期末口径DSO 79.8天"
    },
    {
        "name": "Schindler", "code": "SCHN/SCHP.SW", "ccy": "CHF", "price": D("290.50"), "shares": D("107794283"),
        "equity_parent": D("4615000000"),
        "rev_ttm": D("10954000000"),
        "np_ttm": D("1068000000"),
        "ebit_core_ttm": D("1464000000"),
        "net_cash_cons": D("3377000000"),
        "net_cash_attr": D("3377000000"),
        "dps_ttm": D("6.80"),
        "aftermarket_pct": "未单列（服务与更新改造主导架构）",
        "ar_25ye": D("1964000000"), "ar_26q3": D("1964000000"), "bad_debt_pct_25ye": "—",
        "note": "记名股67.08M+参与证40.72M合计107.79M全股本；归母净资产取26H1 46.15亿CHF、AR取25YE 19.64亿CHF"
    },
]

peers_summary = []
for p in peers_raw:
    fx_rate = fx[p["ccy"]]
    mv_local = p["price"] * p["shares"]
    mv_cny = mv_local * fx_rate
    np_cny = p["np_ttm"] * fx_rate
    rev_cny = p["rev_ttm"] * fx_rate
    nc_cons_cny = p["net_cash_cons"] * fx_rate
    nc_attr_cny = p["net_cash_attr"] * fx_rate

    pb = (mv_local / p["equity_parent"]) if p["equity_parent"] > 0 else None
    pe = mv_local / p["np_ttm"]
    roe = pct(p["np_ttm"], p["equity_parent"]) if p["equity_parent"] > 0 else None
    dy = pct(p["dps_ttm"], p["price"])
    nc_ratio_attr = pct(p["net_cash_attr"], mv_local)

    ev_attr = mv_local - p["net_cash_attr"]
    ev_ebit_attr = ev_attr / p["ebit_core_ttm"] if p["ebit_core_ttm"] > 0 else None
    ex_cash_pe_attr = ev_attr / p["np_ttm"]

    avg_ar = (p["ar_25ye"] + p["ar_26q3"]) / D("2")
    dso = (avg_ar / p["rev_ttm"]) * D("365")

    check(mv_cny > 0 and rev_cny > 0 and np_cny > 0, f"{p['name']} positive MV/Rev/NP")
    check(pe > 0 and dy > 0 and dso > 0, f"{p['name']} positive PE/DY/DSO")

    row = {
        "name": p["name"],
        "code": p["code"],
        "ccy": p["ccy"],
        "price_local": str(p["price"]),
        "mkt_cap_cny_yi": yi(mv_cny),
        "rev_ttm_cny_yi": yi(rev_cny),
        "np_ttm_cny_yi": yi(np_cny),
        "pb": q(pb) if pb is not None else "N/M",
        "roe_ttm_pct": str(roe) if roe is not None else "N/M",
        "pe_ttm": q(pe),
        "net_cash_cons_cny_yi": yi(nc_cons_cny),
        "net_cash_attr_cny_yi": yi(nc_attr_cny),
        "net_cash_attr_pct_mv": str(nc_ratio_attr),
        "ev_attr_cny_yi": yi(ev_attr * fx_rate),
        "ebit_core_cny_yi": yi(p["ebit_core_ttm"] * fx_rate),
        "ev_ebit_attr": q(ev_ebit_attr) if ev_ebit_attr is not None else "N/M",
        "ex_cash_pe_attr": q(ex_cash_pe_attr),
        "div_yield_pct": str(dy),
        "aftermarket_pct": p["aftermarket_pct"],
        "dso_days": q(dso, "0.1"),
        "bad_debt_pct_25ye": p["bad_debt_pct_25ye"],
        "note": p["note"],
    }
    peers_summary.append(row)

by_name = {x["name"]: x for x in peers_summary}
check(by_name["广日股份"]["pb"] == "0.74" and by_name["广日股份"]["pe_ttm"] == "11.23", "Guangri PB/PE")
check(by_name["上海机电"]["pb"] == "1.14" and by_name["上海机电"]["pe_ttm"] == "24.03", "Shanghai Electric PB/PE")
check(by_name["上海机电"]["ev_ebit_attr"] == "11.98", "Shanghai Electric lookthrough EV/EBIT == 11.98")
check(by_name["康力电梯"]["pb"] == "1.11" and by_name["康力电梯"]["pe_ttm"] == "31.57", "Canny PB/PE")
check(by_name["快意电梯"]["pb"] == "3.78" and by_name["快意电梯"]["pe_ttm"] == "136.96", "IFE PB/PE")
check(by_name["梅轮电梯"]["pb"] == "1.36" and by_name["梅轮电梯"]["pe_ttm"] == "65.59", "Meilun PB/PE")
check(by_name["OTIS"]["pe_ttm"] == "17.40" and by_name["OTIS"]["ev_ebit_attr"] == "14.84", "OTIS PE/EV-EBIT")
check(by_name["KONE"]["pb"] == "11.37" and by_name["KONE"]["pe_ttm"] == "32.22", "KONE PB/PE")
check(by_name["Schindler"]["pb"] == "6.79" and by_name["Schindler"]["pe_ttm"] == "29.32", "Schindler PB/PE")

sh_pb_exact = (D("16.26") * sh_shares) / D("14298021831.00")
pb_prem_pct = pct(sh_pb_exact - anchor["pb_26q3"], anchor["pb_26q3"])
check(pb_prem_pct > D("53") and pb_prem_pct < D("55"), "Shanghai Electric PB premium over Guangri ≈ +53.8%")

out_data = {
    "meta": {
        "chapter": 4,
        "title": "广日股份（600894.SH）第4章：重估NAV、股东回报规划续期博弈与同业横比复算数据（零双扣修正版）",
        "generated_date": "2026-12-13",
        "price_anchor_date": "2026-12-11",
        "assertions_total": assert_count,
        "assertions_failed": failed_assertions,
    },
    "valuation_anchor": {
        "close_price": str(anchor["price"]),
        "shares": str(anchor["shares"]),
        "mkt_cap_yi": yi4(anchor["mkt_cap"]),
        "equity_parent_26q3_yi": yi4(anchor["equity_parent_26q3"]),
        "bvps_26q3": q4(anchor["bvps_26q3"]),
        "pb_26q3": q4(anchor["pb_26q3"]),
        "np_parent_ttm_yi": yi4(anchor["np_parent_ttm"]),
        "pe_ttm": q(anchor["pe_ttm"]),
        "roe_ttm_pct": str(anchor["roe_ttm_pct"]),
        "ttm_dps": str(anchor["ttm_dps"]),
        "div_yield_pct": str(anchor["div_yield_pct"]),
    },
    "bs_decomposition_26q3": {
        "mod_A_net_cash_ex_divpay_yi": yi4(mod_A_net_cash_ex_divpay),
        "mod_B_lti_26q3_yi": yi4(mod_B_lti_26q3),
        "hitachi_book_26q3_est_yi": yi4(hitachi_book_26q3_est),
        "lti_funds_26h1_yi": yi4(lti_funds_26h1),
        "mod_C_fvtpl_26q3_yi": yi4(mod_C_fvtpl_26q3),
        "mod_D_ops_parent_book_yi": yi4(mod_D_ops_parent_book),
        "yida_econ_pct": "47.00% (45%直接 + 2%透过国发广日20%×10%)",
        "net_cash_L0_yi": yi4(net_cash_L0),
        "net_cash_ex_divpay_yi": yi4(net_cash_ex_divpay),
        "net_cash_L2_yi": yi4(net_cash_L2),
        "net_cash_L3_base_yi": yi4(net_cash_L3_base),
        "net_cash_L3_strict_yi": yi4(net_cash_L3_strict),
        "property_base_26h1": {
            "ip_net_wan": wan(ip_net_26h1),
            "rent_26h1_wan": wan(rent_inc_26h1),
            "ip_implied_55pct_yi": yi(ip_implied_55pct),
            "fa_bld_net_yi": yi(fa_bld_net_26h1),
            "land_net_yi": yi(land_net_26h1),
        },
    },
    "sotp_and_nav": {
        "hitachi_reval_yi": {"pess_6_5x": yi(hitachi_pe_pess), "base_8x": yi(hitachi_pe_base), "opt_9_5x": yi(hitachi_pe_opt)},
        "hitachi_ddm_yi": {"pess": yi(ddm_pess), "base": yi(ddm_base), "opt": yi(ddm_opt)},
        "fin_and_funds_reval_yi": {"book": yi(mod_C_fvtpl_26q3 + lti_funds_26h1), "pess": yi(fin_val_pess), "base": yi(fin_val_base), "opt": yi(fin_val_opt)},
        "ops_reval_yi": {"book": yi(mod_D_ops_parent_book), "pess": yi(ops_val_pess), "base": yi(ops_val_base), "opt": yi(ops_val_opt)},
        "cash_haircut_yi": {"pess": yi(cash_haircut_pess), "base": yi(cash_haircut_base), "opt": yi(cash_haircut_opt)},
        "total_nav_yi": {"liquidation": yi(nav_liquidation), "pess": yi(nav_pathA_pess), "base": yi(nav_pathA_base), "opt": yi(nav_pathA_opt), "base_L2": yi(nav_pathB_L2_base)},
        "nav_per_share": {
            "liquidation": q(nav_liquidation / anchor["shares"]),
            "pess": q(nav_pathA_pess / anchor["shares"]),
            "base": q(nav_pathA_base / anchor["shares"]),
            "opt": q(nav_pathA_opt / anchor["shares"]),
            "base_L2": q(nav_pathB_L2_base / anchor["shares"]),
        },
        "p_nav": {
            "liquidation": q(anchor["mkt_cap"] / nav_liquidation, "0.001"),
            "pess": q(anchor["mkt_cap"] / nav_pathA_pess, "0.001"),
            "base": q(anchor["mkt_cap"] / nav_pathA_base, "0.001"),
            "opt": q(anchor["mkt_cap"] / nav_pathA_opt, "0.001"),
        },
        "reverse_implied_7_66": {
            "ev_ex_cash_exdivpay_yi": yi(ev_ex_cash_exdivpay),
            "ev_ex_cash_L2_yi": yi(ev_ex_cash_L2),
            "ev_ex_cash_L3b_yi": yi(ev_ex_cash_L3b),
            "implied_hitachi_if_ops0_yi": yi(implied_hitachi_if_ops0),
            "implied_hitachi_pe_if_ops0": q(implied_hitachi_pe_if_ops0),
            "implied_hitachi_div_yield_if_ops0_pct": str(implied_hitachi_div_yield_if_ops0),
            "implied_ops_at_base_hitachi_yi": yi(implied_ops_at_base_hitachi),
            "holding_discount_vs_base_nav_pct": str(holding_discount_base_pct),
            "holding_discount_vs_pess_nav_pct": str(holding_discount_pess_pct),
            "uncalled_funds_commit_yi": yi(uncalled_funds),
            "yida_buyout_floor_yi": yi(yida_buyout_floor),
        },
    },
    "shareholder_returns_and_broken_book": {
        "history_2016_2025": [
            {
                "year": x["year"],
                "np_parent_wan": wan(x["np_parent_yuan"]),
                "dps": str(x["dps"]),
                "cash_div_wan": wan(x["cash_div_yuan"]),
                "buyback_wan": wan(x["buyback_cancel_yuan"]),
                "payout_pct": str(pct(x["cash_div_yuan"] + x["buyback_cancel_yuan"], x["np_parent_yuan"])),
                "note": x["note"],
            }
            for x in div_history
        ],
        "cum_10y_np_yi": yi(cum_10y_np),
        "cum_10y_div_yi": yi(cum_10y_div),
        "cum_10y_buyback_yi": yi(cum_10y_buyback),
        "cum_10y_payout_pct": str(cum_10y_payout_pct),
        "cum_10y_total_return_pct": str(cum_10y_total_return_pct),
        "parent_funnel": {
            "share_cap_26q3_yi": yi(parent_share_cap_26q3),
            "surplus_reserve_26q3_yi": yi(parent_surplus_26q3),
            "surplus_ratio_pct": str(parent_surplus_ratio),
            "undistributed_26h1_yi": yi(parent_undist_26h1),
            "parent_cash_26h1_yi": yi(parent_cash_26h1),
        },
        "fy26_scenarios": fy26_scenarios,
        "plan27_29_scenarios": plan27_29_scenarios,
        "csrc_10_broken_book": {
            "bvps_24ar_incl_treasury": q4(bvps_24ar_incl),
            "bvps_24ar_excl_treasury": q4(bvps_24ar_excl),
            "bvps_25ar": q4(bvps_25ar),
            "last_above_incl": last_above_incl,
            "last_above_excl": last_above_excl,
            "consec_trading_days_incl": consec_days_incl,
            "consec_trading_days_excl": consec_days_excl,
            "triggered_12m_date_incl": "2026-10-16",
            "triggered_12m_date_excl": "2026-09-09",
        },
        "buyback_comparison": {
            "hist_shares": str(rep_shares),
            "hist_cost_yi": yi(rep_cost),
            "hist_avg_price": q(rep_avg_px),
            "sim_2y_bvps": q4(bvps_after_2y),
            "sim_2y_bvps_accr_pct": str(bvps_accr_2y_pct),
            "sim_2y_eps_accr_pct": str(eps_accr_2y_pct),
            "sim_5y_bvps": q4(bvps_after_5y),
            "sim_5y_bvps_accr_pct": str(bvps_accr_5y_pct),
            "sim_5y_eps_accr_pct": str(eps_accr_5y_pct),
        },
    },
    "peer_comparison": {
        "fx_rates_261211": {k: str(v) for k, v in fx.items()},
        "gr_lookthrough_ebit_yi": yi(gr_lookthrough_ebit),
        "gr_lookthrough_ev_ebit_exdivpay": q(gr_lookthrough_ev_ebit),
        "gr_lookthrough_ev_ebit_L3b": q(gr_lookthrough_ev_ebit_L3b),
        "gr_ex_cash_core_pe_exdivpay": q(gr_ex_cash_core_pe_exdivpay),
        "gr_ex_cash_core_pe_L3b": q(gr_ex_cash_core_pe_L3b),
        "sh_ev_ebit_attr": q(sh_ev_ebit_attr),
        "sh_ex_cash_core_pe": q(sh_ex_cash_core_pe),
        "sh_pb_premium_over_gr_pct": str(pb_prem_pct),
        "peers": peers_summary,
    },
}

out_path = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "重估NAV股东回报与同业横比复算数据_20261213.json",
)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out_data, f, ensure_ascii=False, indent=2)

print(f"SUCCESS: {assert_count}/{assert_count} assertions passed (failed={failed_assertions})")
print("BS mod A/B/C/D (亿):", yi4(mod_A_net_cash_ex_divpay), yi4(mod_B_lti_26q3), yi4(mod_C_fvtpl_26q3), yi4(mod_D_ops_parent_book))
print("NAV total (亿):", out_data["sotp_and_nav"]["total_nav_yi"])
print("NAV/share (元):", out_data["sotp_and_nav"]["nav_per_share"])
print("P/NAV:", out_data["sotp_and_nav"]["p_nav"])
print("Reverse implied 7.66:", out_data["sotp_and_nav"]["reverse_implied_7_66"])
print("GR peer row:", by_name["广日股份"])
print("GR core PE exdivpay / L3b:", q(gr_ex_cash_core_pe_exdivpay), "/", q(gr_ex_cash_core_pe_L3b))
print("GR EV/EBIT exdivpay / L3b:", q(gr_lookthrough_ev_ebit), "/", q(gr_lookthrough_ev_ebit_L3b))
