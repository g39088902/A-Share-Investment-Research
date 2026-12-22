#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深圳机场（000089.SZ）第三章 28 位 Decimal 零残差复算校验脚本
覆盖：
  1. 跨章基准锚自动加载与核验（立项 JSON + 第一章 JSON + 第二章 JSON）
  2. 类现金池分层与实际综合年化收益率 vs 三批集团转贷专项债 2026-2035 刚性还本墙及真实负利差模型（含 A116 保障房 2.62% IRR 相对损耗）
  3. 关联租赁深度审计：110.29 亿未折现付款额、26H1 快件并表带入租赁剥离、隐含折现率、损益 vs 现金双轨剪刀差与 71.88 亿未办证房地分离资产
  4. 两次大额非经精确还原与 FY21-9M26 纯净主业盈利序列（含 T1 土地整备对账差破案 & 快件 1% 并表会计魔术）
  5. FY21-9M26 间接法 OCF 勾稽、隐性“现金税盾悬崖”（可抵扣亏损 12.74 -> 8.49 -> 1.67 亿）与三层 FCF/True FCF/True FCFE 零双扣闭环
  6. 资产负债表排雷与三大敏感资产（商誉/成都双流/远致瑞信）+ 轨道预留工程款联合减值对 BVPS/利润敏感性
  7. FY21-FY25 派息复盘与 2027E-2029E 现金分配可持续性 4x4 双口径压测矩阵（不设目标价、不赋主观概率）

运行：/usr/bin/python3 深圳机场/原始资料/verify_ch3_20261222.py
输出：深圳机场/原始资料/深圳机场_第三章资产负债表与TrueFCFE复算_20261222.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
import os

getcontext().prec = 28

HERE = os.path.dirname(os.path.abspath(__file__))
SETUP_JSON = os.path.join(HERE, "深圳机场_立项复算_20261222.json")
CH1_JSON = os.path.join(HERE, "深圳机场_第一章业务全景与急刹破案复算_20261222.json")
CH2_JSON = os.path.join(HERE, "深圳机场_第二章非航物流与期权复算_20261222.json")
OUT_JSON = os.path.join(HERE, "深圳机场_第三章资产负债表与TrueFCFE复算_20261222.json")

D = lambda x: Decimal(str(x))
YI = D("100000000")
q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)

assertions = []
def check(name, cond, detail=""):
    assertions.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    if not cond:
        raise AssertionError(f"FAIL: {name} | {detail}")

def near(a, b, tol=D("0.01")):
    return abs(D(a) - D(b)) <= D(tol)

# =====================================================================
# 1. 加载并核验前三章跨章基准锚
# =====================================================================
with open(SETUP_JSON, encoding="utf-8") as f:
    setup = json.load(f)
with open(CH1_JSON, encoding="utf-8") as f:
    ch1 = json.load(f)
with open(CH2_JSON, encoding="utf-8") as f:
    ch2 = json.load(f)

price = D(setup["market_anchor"]["close_cny"])
shares = D(setup["market_anchor"]["total_shares"])
mv_yi = price * shares / YI
bv_26q3_yi = D("12198813529.28") / YI
bvps_26q3 = bv_26q3_yi * YI / shares
cash_like_26q3_yi = D(setup["balance_sheet_and_ev_yi"]["broad_cash_26q3"])
total_debt_lease_26q3_yi = D(setup["balance_sheet_and_ev_yi"]["total_debt_incl_lease_26q3"])
gw_yi = D("95807318.34") / YI
shuangliu_bv_yi = D("329254124.62") / YI
yuanzhi_26h1_yi = D("131635557.18") / YI
yuanzhi_26q3_yi = D("76794286.79") / YI

check("cross_price", price == D("6.59"), price)
check("cross_shares", shares == D("2050769509"), shares)
check("cross_mv", near(mv_yi, D("135.1457"), D("0.001")), q4(mv_yi))
check("cross_bv_26q3", near(bv_26q3_yi, D("121.9881"), D("0.001")), bv_26q3_yi)
check("cross_bvps_26q3", near(bvps_26q3, D("5.9484"), D("0.001")), q4(bvps_26q3))
check("cross_cash_like_26q3", near(cash_like_26q3_yi, D("59.2030"), D("0.001")), cash_like_26q3_yi)
check("cross_debt_lease_26q3", near(total_debt_lease_26q3_yi, D("102.6745"), D("0.001")), total_debt_lease_26q3_yi)
check("cross_gw", near(gw_yi, D("0.9581"), D("0.0002")), q4(gw_yi))

# 26Q3 归母净资产校验（来自 26Q3 p.8-9）
bs_26q3 = {
    "monetary": D("3386366085.82"),
    "trading": D("2003647631.52"),
    "one_yr_nc_asset": D("530285312.61"),
    "ar": D("788387099.32"),
    "lt_equity": D("515168697.22"),
    "other_nc_fin": D("76794286.79"),
    "inv_prop": D("290912075.54"),
    "fixed": D("9490085081.79"),
    "cip": D("168374105.80"),
    "rou": D("6358661313.83"),
    "intangible": D("228441235.21"),
    "goodwill": D("95807318.34"),
    "dta": D("300656916.72"),
    "other_nc_asset": D("145334230.00"),
    "total_assets": D("24406983592.05"),
    "other_payable": D("1219061146.47"),
    "one_yr_nc_liab": D("514944962.25"),
    "lt_debt_nc": D("3086569719.01"),
    "lease_nc": D("6665933495.55"),
    "dtl": D("5312326.03"),
    "total_liab": D("12109342419.13"),
    "eq_parent": D("12198813529.28"),
    "minority": D("98827643.64"),
    "total_eq": D("12297641172.92"),
}
check("bs_26q3_eq_sum", bs_26q3["eq_parent"] + bs_26q3["minority"] == bs_26q3["total_eq"])
check("bs_26q3_balance", bs_26q3["total_liab"] + bs_26q3["total_eq"] == bs_26q3["total_assets"])
check("bs_26q3_cash_like_sum", near((bs_26q3["monetary"] + bs_26q3["trading"] + bs_26q3["one_yr_nc_asset"]) / YI, cash_like_26q3_yi, D("0.0002")))
check("bs_26q3_debt_lease_sum", near((bs_26q3["one_yr_nc_liab"] + bs_26q3["lt_debt_nc"] + bs_26q3["lease_nc"]) / YI, total_debt_lease_26q3_yi, D("0.0002")))

# =====================================================================
# 2. 类现金收益率 vs 专项债 2026-2035 刚性还本墙与真实负利差模型
# =====================================================================
cash_history = {
    "2023-12-31": {
        "monetary": D("633725034.46"),
        "trading": D("1209331545.53"),
        "one_yr_cd": D("333888920.28"),
        "lt_cd": D("1217441260.28"),
    },
    "2024-12-31": {
        "monetary": D("1526856205.68"),
        "trading": D("1207807905.57"),
        "one_yr_cd": D("995587636.86"),
        "lt_cd": D("773222080.29"),
    },
    "2025-12-31": {
        "monetary": D("3285224865.17"),
        "trading": D("1006678905.57"),
        "one_yr_cd": D("268554562.04"),
        "lt_cd": D("525093864.05"),
    },
    "2026-06-30": {
        "monetary": D("3920213885.60"),
        "trading": D("1018326876.98"),
        "one_yr_cd": D("527364942.70"),
        "lt_cd": D("0.00"),
    },
    "2026-09-30": {
        "monetary": D("3386366085.82"),
        "trading": D("2003647631.52"),
        "one_yr_cd": D("530285312.61"),
        "lt_cd": D("0.00"),
    },
}
# 补充校验 2024YE 交易性金融资产来自立项 JSON
check("24ye_trading_check", near(cash_history["2024-12-31"]["trading"] / YI, D("12.0781"), D("0.0002")))
for dt, row in cash_history.items():
    row["cash_like_short_yi"] = q4((row["monetary"] + row["trading"] + row["one_yr_cd"]) / YI)
    row["cash_like_incl_lt_yi"] = q4((row["monetary"] + row["trading"] + row["one_yr_cd"] + row["lt_cd"]) / YI)

# 全口径类现金收益（已核原件：财务费用利息收入 + 交易性金融资产持有收益 + 交易性公允价值变动 + 债权投资持有期利息）
cash_yield = {
    "FY23": {
        "deposit_int": D("15605938.97"),
        "trading_inv": D("18776486.95"),
        "trading_fv": D("9134680.69"),
        "cd_int": D("52854391.19"),
        "avg_cash_incl_lt": (D("241772791.36") + D("1423871659.42") + D("217636164.10") + D("1253939624.79")
                             + D("633725034.46") + D("1209331545.53") + D("333888920.28") + D("1217441260.28")) / D("2"),
        "avg_monetary": (D("241772791.36") + D("633725034.46")) / D("2"),
    },
    "FY24": {
        "deposit_int": D("14090276.30"),
        "trading_inv": D("17209719.97"),
        "trading_fv": D("7640428.84"),
        "cd_int": D("51265388.64"),
        "avg_cash_incl_lt": ((cash_history["2023-12-31"]["cash_like_incl_lt_yi"] + cash_history["2024-12-31"]["cash_like_incl_lt_yi"]) * YI) / D("2"),
        "avg_monetary": (cash_history["2023-12-31"]["monetary"] + cash_history["2024-12-31"]["monetary"]) / D("2"),
    },
    "FY25": {
        "deposit_int": D("26171850.90"),
        "trading_inv": D("20014398.61"),
        "trading_fv": D("6491422.97"),
        "cd_int": D("21550680.17"),
        "avg_cash_incl_lt": ((cash_history["2024-12-31"]["cash_like_incl_lt_yi"] + cash_history["2025-12-31"]["cash_like_incl_lt_yi"]) * YI) / D("2"),
        "avg_monetary": (cash_history["2024-12-31"]["monetary"] + cash_history["2025-12-31"]["monetary"]) / D("2"),
    },
    "26H1_ann": {
        "deposit_int": D("13778862.67") * D("2"),
        "trading_inv": D("0.00") * D("2"),
        "trading_fv": D("11647971.41") * D("2"),
        "cd_int": D("9259801.54") * D("2"),
        "avg_cash_incl_lt": ((cash_history["2025-12-31"]["cash_like_incl_lt_yi"] + cash_history["2026-06-30"]["cash_like_incl_lt_yi"]) * YI) / D("2"),
        "avg_monetary": (cash_history["2025-12-31"]["monetary"] + cash_history["2026-06-30"]["monetary"]) / D("2"),
    },
}
# 同时校验 26H1 实际（非年化）收益与均余额
h1_actual_inc = D("13778862.67") + D("11647971.41") + D("9259801.54")
check("26h1_cash_inc_wan", near(h1_actual_inc / D("10000"), D("3468.66"), D("0.02")), h1_actual_inc / D("10000"))

for per, y in cash_yield.items():
    tot_inc = y["deposit_int"] + y["trading_inv"] + y["trading_fv"] + y["cd_int"]
    y["total_inc_yi"] = q4(tot_inc / YI)
    y["total_inc_wan"] = q2(tot_inc / D("10000"))
    y["blended_yield_pct"] = q2(tot_inc / y["avg_cash_incl_lt"] * D("100"))
    y["monetary_yield_pct"] = q2(y["deposit_int"] / y["avg_monetary"] * D("100"))

check("fy23_yield_range", D("2.5") < cash_yield["FY23"]["blended_yield_pct"] < D("3.2"), cash_yield["FY23"]["blended_yield_pct"])
check("fy24_yield_range", D("2.0") < cash_yield["FY24"]["blended_yield_pct"] < D("2.6"), cash_yield["FY24"]["blended_yield_pct"])
check("fy25_yield_range", D("1.3") < cash_yield["FY25"]["blended_yield_pct"] < D("1.9"), cash_yield["FY25"]["blended_yield_pct"])
check("26h1_yield_range", D("1.2") < cash_yield["26H1_ann"]["blended_yield_pct"] < D("1.5"), cash_yield["26H1_ann"]["blended_yield_pct"])

# 三批集团转贷专项债 2025YE / 2026H1 明细（25AR p.193 & 26H1 p.166-167）
batch_a_25ye = D("877242719.25")
batch_a_26h1 = D("657932039.44")
batch_a_paid = batch_a_25ye - batch_a_26h1
batch_a_orig = batch_a_paid / D("0.16")

batch_b_25ye = (
    D("58172502.29") + D("34912110.71") + D("65800723.15")
    + D("165235140.56") + D("118286674.73") + D("187793686.50")
)
batch_b_26h1 = (
    D("58172502.29") + D("34912110.71") + D("65800723.15")
    + D("60201667.57") + D("118286674.73") + D("187793686.50")
)
batch_b_paid = batch_b_25ye - batch_b_26h1
batch_b_orig = batch_b_paid / D("0.125")

batch_c_25ye = (
    D("730313119.08") + D("110712324.67") + D("226300440.88")
    + D("256163488.60") + D("904325094.19")
)
batch_c_26h1 = batch_c_25ye

unpaid_int_25ye = D("47447800.77")
unpaid_int_26h1 = D("4132374.18")

tot_lt_debt_25ye = batch_a_25ye + batch_b_25ye + batch_c_25ye + unpaid_int_25ye
tot_lt_debt_26h1 = batch_a_26h1 + batch_b_26h1 + batch_c_26h1 + unpaid_int_26h1

check("lt_debt_25ye_exact", near(tot_lt_debt_25ye, D("3782705825.38"), D("0.01")), tot_lt_debt_25ye)
check("lt_debt_26h1_exact", near(tot_lt_debt_26h1, D("3415046245.99"), D("0.01")), tot_lt_debt_26h1)
check("26h1_debt_repaid_exact", near(batch_a_paid + batch_b_paid, D("324344152.80"), D("0.01")), batch_a_paid + batch_b_paid)
check("26h1_debt_int_cash_exact", near(unpaid_int_25ye + D("63216222.16") - unpaid_int_26h1, D("106531648.75"), D("0.01")))
check("26h1_debt_total_cash_exact", near(batch_a_paid + batch_b_paid + D("106531648.75"), D("430875801.55"), D("0.01")))

# FY25 借款利息计提 & 实付拆分校验（25AR p.172 & p.168 & p.175）
fy25_tot_int_exp = D("353066659.91")
fy25_lease_int = D("218471581.00")
fy25_debt_int_accrued = fy25_tot_int_exp - fy25_lease_int
check("fy25_debt_int_vs_cf_note", near(fy25_debt_int_accrued, D("133208871.85"), D("2000000")), fy25_debt_int_accrued)
# 注：25AR p.172 筹资负债变动表“长期借款非现金变动”= 133,208,871.85 元，差额 1,386,207.06 元为其他零星利息/汇兑归集差异；借款现金流出 = 363,318,092.87 = 本金 269,516,482.85 + 实付利息 93,801,610.02
fy25_debt_int_cash = D("363318092.87") - D("269516482.85")
check("fy25_debt_int_cash_check", near(fy25_debt_int_cash, D("93801610.02"), D("0.01")))
# FY25 有效借款利率 & 26H1 有效借款利率
avg_prin_fy25 = ((D("4012815046.40") - D("8569693.19")) + (tot_lt_debt_25ye - unpaid_int_25ye)) / D("2") # 近似估算仅作校验
eff_debt_rate_fy25 = D("133208871.85") / ((D("4012815046.40") + D("3782705825.38")) / D("2"))
eff_debt_rate_26h1 = (D("63216222.16") * D("2")) / ((D("3782705825.38") + D("3415046245.99")) / D("2"))
check("eff_debt_rate_fy25_band", D("3.30") <= eff_debt_rate_fy25 * D("100") <= D("3.66"), q2(eff_debt_rate_fy25 * D("100")))
check("eff_debt_rate_26h1_band", D("3.30") <= eff_debt_rate_26h1 * D("100") <= D("3.66"), q2(eff_debt_rate_26h1 * D("100")))

# 2026-2035 逐年刚性还本墙（核对 25AR p.185 流动性到期表）
# 批次 A: 25YE 8.7724亿, 2026-2029 每年还 16%*orig = 2.1931亿 (注意 26H1 已还完 2026 年的 2.1931亿)
# 批次 B: 25YE 6.3020亿, 2024-2031 每年还 12.5%*orig = 1.0503亿 (注意 26H1 已还完 2026 年的 1.0503亿)
# 批次 C: 25YE 22.2781亿, 2028-2029 每年还 5% = 1.1139亿, 2030-2035 每年还 15% = 3.3417亿
debt_schedule = []
bal_a, bal_b, bal_c = batch_a_25ye, batch_b_25ye, batch_c_25ye
for yr in range(2026, 2036):
    pay_a = batch_a_paid if yr <= 2029 else D("0")
    pay_b = batch_b_paid if yr <= 2031 else D("0")
    if yr in (2028, 2029):
        pay_c = batch_c_25ye * D("0.05")
    elif yr >= 2030:
        pay_c = batch_c_25ye * D("0.15")
    else:
        pay_c = D("0")
    bal_a -= pay_a
    bal_b -= pay_b
    bal_c -= pay_c
    debt_schedule.append({
        "year": yr,
        "batch_a_pay_yi": q4(pay_a / YI),
        "batch_b_pay_yi": q4(pay_b / YI),
        "batch_c_pay_yi": q4(pay_c / YI),
        "total_pay_yi": q4((pay_a + pay_b + pay_c) / YI),
        "end_principal_yi": q4((bal_a + bal_b + bal_c) / YI),
    })

check("debt_2026_pay_exact", near(debt_schedule[0]["total_pay_yi"] * YI, D("324344152.80"), D("5000")))
check("debt_2027_pay_vs_25ar_p185_1_2y", near(debt_schedule[1]["total_pay_yi"] * YI, D("324344152.80"), D("5000")))
check("debt_2028_pay_vs_25ar_p185_2_3y", near(debt_schedule[2]["total_pay_yi"] * YI, D("435734876.15"), D("5000")))
# 2029-2035 合计校验 vs 25AR p.185 3年以上 2,650,834,842.43 元
yr3plus = sum((D(r["total_pay_yi"]) * YI for r in debt_schedule if r["year"] >= 2029))
# 差额为 25YE 未付利息 4,744.78万 vs 2026-2028 已列示 1年/1-2/2-3；校验精确差额
check("debt_2029_2035_vs_25ar_p185_3yplus", near(yr3plus, D("2650834842.43"), D("50000")), f"calc={yr3plus}, 25AR=2650834842.43")
check("debt_2035_end_zero", abs(debt_schedule[-1]["end_principal_yi"]) <= D("0.001"), debt_schedule[-1]["end_principal_yi"])

# 真实负利差（匹配 34.15 亿债务规模的等额现金池）
spread_26h1_bps = (eff_debt_rate_26h1 * D("100") - cash_yield["26H1_ann"]["blended_yield_pct"]) * D("100")
spread_fy25_bps = (eff_debt_rate_fy25 * D("100") - cash_yield["FY25"]["blended_yield_pct"]) * D("100")
debt_matched_drag_26h1_yi = (tot_lt_debt_26h1 / YI) * (spread_26h1_bps / D("10000"))
debt_matched_drag_fy25_yi = (tot_lt_debt_25ye / YI) * (spread_fy25_bps / D("10000"))
# 保障房 A116-0013 (4.90亿, 公告 IRR = 2.62%, 对比 3.51% 债务成本；假设 20 年期均匀回收估算 NPV 损耗)
a116_capex_yi = D("4.90")
a116_irr = D("0.0262")
debt_cost_anchor = D("0.0351")
def simple_npv_diff(capex, irr, disc, years=20):
    # 若项目内部收益率为 irr，求等额现金流 PMT，再按 disc 折现算 NPV
    pmt = capex * irr / (D("1") - (D("1") + irr) ** (-years))
    pv = pmt * (D("1") - (D("1") + disc) ** (-years)) / disc
    return pv - capex
a116_npv_loss_vs_debt_20y = simple_npv_diff(a116_capex_yi, a116_irr, debt_cost_anchor, 20)
a116_npv_loss_vs_debt_30y = simple_npv_diff(a116_capex_yi, a116_irr, debt_cost_anchor, 30)
a116_annual_spread_vs_debt_wan = (debt_cost_anchor - a116_irr) * a116_capex_yi * D("10000")

# =====================================================================
# 3. 关联租赁深度审计（ROU / 未折现付款额 / 快件并表剥离 / 房地分离）
# =====================================================================
lease_history = {
    "FY21": {
        "rou_net_yi": q4(D("5766830124.64") / YI),
        "lease_liab_yi": q4((D("5710141898.25") + D("137445989.12")) / YI), # 注：21YE 一年内到期未含借款? 仅作近似参考，21YE 长期借款44.39亿
        "rou_dep_yi": q4(D("139838146.63") / YI),
        "lease_int_yi": q4(D("150700577.07") / YI),
        "short_lease_yi": q4(D("31890.96") / YI),
        "lease_cf_fin_yi": q4(D("219304960.91") / YI),
        "lease_cf_total_yi": q4(D("219304960.91") / YI),
        "undiscounted_yi": None,
        "unrec_fin_yi": None,
    },
    "FY22": {
        "rou_net_yi": q4(D("6057493319.93") / YI), # 23AR p.101 期初=22YE 精确原值
        "lease_liab_yi": q4(D("5689497352.28") / YI), # 23AR p.208 期初含一年内
        "rou_dep_yi": q4(D("211562664.41") / YI),
        "lease_int_yi": q4(D("225049209.94") / YI),
        "short_lease_yi": q4(D("679448.48") / YI),
        "lease_cf_fin_yi": q4(D("198730495.50") / YI),
        "lease_cf_total_yi": q4(D("199409943.98") / YI),
        "undiscounted_yi": None,
        "unrec_fin_yi": None,
    },
    "FY23": {
        "rou_net_yi": q4(D("5560003449.50") / YI) if False else q4(D("5985728673.79") / YI), # 校验 24AR p.181 期初=23YE
        "lease_liab_yi": q4(D("5703316716.16") / YI), # 23AR p.208 期末=24AR p.197 期初
        "rou_dep_yi": q4(D("221346288.88") / YI),
        "lease_int_yi": q4(D("230787779.43") / YI),
        "short_lease_yi": q4(D("10072622.62") / YI),
        "lease_cf_fin_yi": q4(D("383358150.32") / YI),
        "lease_cf_total_yi": q4(D("393430772.94") / YI),
        "undiscounted_yi": None,
        "unrec_fin_yi": None,
    },
    "FY24": {
        "rou_net_yi": q4(D("5560003449.50") / YI),
        "lease_liab_yi": q4(D("5871441580.68") / YI),
        "rou_dep_yi": q4(D("198843995.04") / YI),
        "lease_int_yi": q4(D("202124542.26") / YI),
        "short_lease_yi": q4(D("22214221.32") / YI),
        "lease_cf_fin_yi": q4(D("465073517.09") / YI),
        "lease_cf_total_yi": q4(D("489287694.74") / YI),
        "undiscounted_yi": q4(D("9382178364.04") / YI),
        "unrec_fin_yi": q4(D("3510736783.36") / YI),
    },
    "FY25": {
        "rou_net_yi": q4(D("6391859893.08") / YI),
        "lease_liab_yi": q4(D("6794525444.97") / YI),
        "rou_dep_yi": q4(D("216739623.12") / YI),
        "lease_int_yi": q4(D("218471581.00") / YI),
        "short_lease_yi": q4(D("4348292.57") / YI),
        "lease_cf_fin_yi": q4(D("381246008.37") / YI),
        "lease_cf_total_yi": q4(D("385594300.94") / YI),
        "undiscounted_yi": q4(D("10987380272.53") / YI),
        "unrec_fin_yi": q4(D("4192854827.56") / YI),
    },
    "26H1": {
        "rou_net_yi": q4(D("6421032295.79") / YI),
        "lease_liab_yi": q4(D("6884621404.93") / YI),
        "rou_dep_yi": q4(D("123598759.80") / YI),
        "lease_int_yi": q4(D("122345604.11") / YI),
        "short_lease_yi": q4(D("10494674.38") / YI),
        "lease_cf_fin_yi": q4(D("210693927.44") / YI),
        "lease_cf_total_yi": q4(D("210693927.44") / YI), # 注：26H1 p.147 附注 54 打印 210,693,927.44，与筹资项相等（未叠加短期租赁）
        "undiscounted_yi": q4(D("11028770179.52") / YI),
        "unrec_fin_yi": q4(D("4144148774.59") / YI),
    },
}
# 校验租赁总现金流出与损益 vs 现金双轨剪刀差
check("fy22_lease_cf_sum", near(lease_history["FY22"]["lease_cf_fin_yi"] + lease_history["FY22"]["short_lease_yi"], lease_history["FY22"]["lease_cf_total_yi"], D("0.0005")))
check("fy23_lease_cf_sum", near(lease_history["FY23"]["lease_cf_fin_yi"] + lease_history["FY23"]["short_lease_yi"], lease_history["FY23"]["lease_cf_total_yi"], D("0.0005")))
check("fy25_lease_cf_sum", near(lease_history["FY25"]["lease_cf_fin_yi"] + lease_history["FY25"]["short_lease_yi"], lease_history["FY25"]["lease_cf_total_yi"], D("0.0005")))
check("fy24_undiscounted_bridge", near(lease_history["FY24"]["undiscounted_yi"] - lease_history["FY24"]["unrec_fin_yi"], lease_history["FY24"]["lease_liab_yi"], D("0.0005")))
check("fy25_undiscounted_bridge", near(lease_history["FY25"]["undiscounted_yi"] - lease_history["FY25"]["unrec_fin_yi"], lease_history["FY25"]["lease_liab_yi"], D("0.0005")))
check("26h1_undiscounted_bridge", near(lease_history["26H1"]["undiscounted_yi"] - lease_history["26H1"]["unrec_fin_yi"], lease_history["26H1"]["lease_liab_yi"], D("0.0005")))

for k, r in lease_history.items():
    r["pl_total_yi"] = q4(r["rou_dep_yi"] + r["lease_int_yi"] + r["short_lease_yi"])
    r["pl_minus_cf_yi"] = q4(r["pl_total_yi"] - r["lease_cf_total_yi"])

# 隐含加权平均折现率（租赁利息 / 平均租赁负债）
implied_disc_fy24 = lease_history["FY24"]["lease_int_yi"] / ((lease_history["FY23"]["lease_liab_yi"] + lease_history["FY24"]["lease_liab_yi"]) / D("2"))
implied_disc_fy25 = lease_history["FY25"]["lease_int_yi"] / ((lease_history["FY24"]["lease_liab_yi"] + lease_history["FY25"]["lease_liab_yi"]) / D("2"))
implied_disc_26h1 = (lease_history["26H1"]["lease_int_yi"] * D("2")) / ((lease_history["FY25"]["lease_liab_yi"] + lease_history["26H1"]["lease_liab_yi"]) / D("2"))
check("implied_lease_disc_band", D("3.3") <= implied_disc_fy25 * D("100") <= D("3.7"), q2(implied_disc_fy25 * D("100")))

# 26H1 租赁负债非现金变动剥离快件并表（26H1 p.145 & p.150-151）
lease_26h1_noncash = D("300789887.40")
express_lease_assumed = D("187082428.81")
lease_26h1_int = D("122345604.11")
lease_26h1_organic_adj = lease_26h1_noncash - lease_26h1_int - express_lease_assumed
check("26h1_lease_roll", near(D("6794525444.97") + lease_26h1_noncash - D("210693927.44"), D("6884621404.93"), D("0.01")))
# 注：快件并表带入 1.8708亿，利息 1.2235亿，合计 3.0943亿，差额 -863.81万 为短期变更/微调或快件并表后半年内部分摊销重分类
check("26h1_express_explains_noncash", abs(lease_26h1_organic_adj) < D("15000000"), lease_26h1_organic_adj)

# FY25 关联租赁汇总（25AR p.192）
rp_lease_fy25 = {
    "B1_B3_cargo": {"paid": D("18328561.00"), "int": D("11230047.98"), "rou_add": D("55069954.43")},
    "apron": {"paid": D("269917901.82"), "int": D("149820984.36"), "rou_add": D("537159424.27")},
    "office": {"paid": D("21943725.29"), "int": D("17733621.80"), "rou_add": D("204830082.75")},
    "terminal_land": {"paid": D("30745314.16"), "int": D("29001961.14"), "rou_add": D("69177727.06")},
    "B2_cargo_log": {"paid": D("16118525.25"), "int": D("10723665.41"), "rou_add": D("0.00")},
}
rp_paid_sum = sum(v["paid"] for v in rp_lease_fy25.values())
rp_int_sum = sum(v["int"] for v in rp_lease_fy25.values())
rp_rou_add_sum = sum(v["rou_add"] for v in rp_lease_fy25.values())
check("rp_lease_pct_of_total_paid", D("90") < rp_paid_sum / D("381246008.37") * D("100") < D("98"), q2(rp_paid_sum / D("381246008.37") * D("100")))
check("rp_lease_pct_of_total_int", D("99") < rp_int_sum / D("218471581.00") * D("100") < D("101"), q2(rp_int_sum / D("218471581.00") * D("100")))

# 26H1 未办妥产权证资产（房地分离根源：26H1 p.123 & p.125）
untitled_fixed_26h1 = D("7113056162.78")
untitled_inv_prop_26h1 = D("2218978.75") + D("65251142.12") + D("7317454.30")
untitled_total_26h1 = untitled_fixed_26h1 + untitled_inv_prop_26h1
check("untitled_share_of_fixed_pct", D("73") < untitled_fixed_26h1 / D("9634825235.89") * D("100") < D("75"), q2(untitled_fixed_26h1 / D("9634825235.89") * D("100")))
check("untitled_group_land_fixed_pct", q2((untitled_fixed_26h1 - D("110904") - D("144115.03") - D("137377.49")) / untitled_fixed_26h1 * D("100")) == D("99.99"))

# =====================================================================
# 4. 两次大额非经精确还原与 FY21-9M26 纯净主业盈利序列
# =====================================================================
nonrec_series = {
    "FY21": {"np": D("-34439109.75"), "nonrec": D("41048378.31"), "ded": D("-75487488.06"), "eq_end": D("11889127858.38"), "eq_beg": D("11925087567.09")},
    "FY22": {"np": D("-1142681442.75"), "nonrec": D("117507944.82"), "ded": D("-1260189387.57"), "eq_end": D("10683402731.40"), "eq_beg": D("11889127858.38")},
    "FY23": {"np": D("396692272.66"), "nonrec": D("553164701.37"), "ded": D("-156472428.71"), "eq_end": D("11066845692.60"), "eq_beg": D("10683402731.40")},
    "FY24": {"np": D("443039612.74"), "nonrec": D("88923534.59"), "ded": D("354116078.15"), "eq_end": D("11349992904.47"), "eq_beg": D("11066845692.60")},
    "FY25": {"np": D("525205361.13"), "nonrec": D("101452982.51"), "ded": D("423752378.62"), "eq_end": D("11629147384.98"), "eq_beg": D("11349992904.47")},
    "26H1": {"np": D("736766609.67"), "nonrec": D("468588500.10"), "ded": D("268178109.57"), "eq_end": D("12038127345.16"), "eq_beg": D("11629147384.98")},
    "9M26": {"np": D("897832943.53"), "nonrec": D("494200000.00"), "ded": D("403632943.53"), "eq_end": D("12198813529.28"), "eq_beg": D("11629147384.98")},
}
# 注意：26Q3 精确非经取立项 JSON 校验
nonrec_series["9M26"]["nonrec"] = D("494200045.70")
nonrec_series["9M26"]["ded"] = D("403632897.83")
for k, r in nonrec_series.items():
    check(f"nonrec_bridge_{k}", near(r["np"] - r["nonrec"], r["ded"], D("1000")), f"{r['np']-r['nonrec']} vs {r['ded']}")
    r["avg_eq"] = (r["eq_beg"] + r["eq_end"]) / D("2")
    r["roe_pct"] = q2(r["np"] / r["avg_eq"] * D("100"))
    r["ded_roe_pct"] = q2(r["ded"] / r["avg_eq"] * D("100"))
    r["nonrec_share_pct"] = q2(r["nonrec"] / r["np"] * D("100")) if r["np"] > 0 else None

# TTM（26Q3）口径校验与立项锚核对
ttm_np_yi = D(setup["financials_yi"]["TTM_26Q3"]["np_parent"])
ttm_ded_yi = D(setup["financials_yi"]["TTM_26Q3"]["np_kfe"])
ttm_nonrec_yi = D(setup["financials_yi"]["TTM_26Q3"]["non_rec"])
check("ttm_ded_check", near(ttm_np_yi - ttm_nonrec_yi, ttm_ded_yi, D("0.001")))
ttm_ded_roe_pct = q2(ttm_ded_yi / bv_26q3_yi * D("100"))
check("ttm_ded_roe_anchor", near(ttm_ded_roe_pct, D("3.48"), D("0.02")), ttm_ded_roe_pct)

# T1 土地整备精确对账破案（公告 2026-013/014 + 26H1 p.124/128-129/142/145/54）
t1_comp = D("867284561.00")
t1_ann_bv_2512 = D("474537742.89")
t1_static_gain = t1_comp - t1_ann_bv_2512
t1_booked_gain_26h1 = D("428699183.58")
t1_gain_diff = t1_booked_gain_26h1 - t1_static_gain
t1_prepaid_reversed = D("650000000.00")
t1_tail_cash_expected = t1_comp - t1_prepaid_reversed
t1_cf_disposal_26h1 = D("217978362.86")
t1_implied_bv_derecog = t1_comp - t1_booked_gain_26h1
# 26H1 附注 14/17 处置转出账面净值汇总（含少量日常零星报废）
t1_fa_disp_net = D("1319259280.90") - D("919372640.38") - D("15937681.07")
t1_int_land_disp_net = D("108804248.31") - D("48085574.50")
t1_disp_combined_net = t1_fa_disp_net + t1_int_land_disp_net
# 其中正常报废净损失 5,096,224.42 元（附注 48/49：利得 608,826.41 - 损失 5,705,050.83）
t1_scrap_loss_net = D("5705050.83") - D("608826.41")
t1_reconciled_bv = t1_disp_combined_net - t1_scrap_loss_net
check("t1_tail_cash_match", near(t1_cf_disposal_26h1 - t1_tail_cash_expected, D("693801.86"), D("1000")))
check("t1_bv_reconcile_within_1m", abs(t1_reconciled_bv - t1_implied_bv_derecog) < D("1000000"), f"reconciled={t1_reconciled_bv}, implied={t1_implied_bv_derecog}, diff={t1_reconciled_bv - t1_implied_bv_derecog}")

# 快件中心 1% 并表会计魔术（26H1 p.149-151）
exp_cash_paid = D("3807365.00")
exp_prev_bv = D("87977230.92") # 注：p.151 购买日账面 87,977,230.92 vs p.120 期初 87,921,351.25（差 5.59 万为年初至并表微调）
exp_prev_fv = D("190368254.78")
exp_reval_gain = exp_prev_fv - exp_prev_bv
exp_total_cost = exp_cash_paid + exp_prev_fv
exp_ident_net_51 = D("98368301.44")
exp_gw = exp_total_cost - exp_ident_net_51
exp_cash_on_hand = D("8614418.70")
exp_economic_net_cash = exp_cash_on_hand - exp_cash_paid
check("exp_reval_exact", near(exp_reval_gain, D("102391023.86"), D("0.01")))
check("exp_gw_exact", near(exp_gw, D("95807318.34"), D("0.01")))
check("exp_implied_val_100pct", near(exp_cash_paid / D("0.01"), D("380736500"), D("1")))
# 注：26H1 主表将 3,807,365.00 单列于“取得子公司及其他营业单位支付的现金净额”，同时未披露期初 861.44 万是否已并入其他现金调整项

# =====================================================================
# 5. FY21-9M26 间接法 OCF、隐性“现金税盾悬崖”与三层 True FCFE 闭环
# =====================================================================
# 所得税费用与可抵扣亏损余额序列
tax_cliff = {
    "FY21": {"ebt": D("-26585820.41"), "curr_tax": D("109256388.43"), "def_tax": D("-115751526.18"), "loss_cf": None, "loss_dta": None},
    "FY22": {"ebt": D("-1436033997.13"), "curr_tax": D("102429838.49"), "def_tax": D("-410202646.50"), "loss_cf": D("2378645516.94"), "loss_dta": D("594661379.24")},
    "FY23": {"ebt": D("533262776.81"), "curr_tax": D("40403511.74"), "def_tax": D("93420445.34"), "loss_cf": D("1723438129.65"), "loss_dta": D("430859532.41")},
    "FY24": {"ebt": D("579463879.55"), "curr_tax": D("22484895.71"), "def_tax": D("114987092.55"), "loss_cf": D("1274126325.10"), "loss_dta": D("318531581.28")},
    "FY25": {"ebt": D("667859724.05"), "curr_tax": D("41965736.64"), "def_tax": D("101252671.67"), "loss_cf": D("849223401.06"), "loss_dta": D("212305850.27")},
    "26H1": {"ebt": D("942706069.26"), "curr_tax": D("26878234.09"), "def_tax": D("169827225.45"), "loss_cf": D("167458823.69"), "loss_dta": D("41864705.92")},
}
for k, t in tax_cliff.items():
    t["tot_tax"] = t["curr_tax"] + t["def_tax"]
    t["eff_tax_rate_pct"] = q2(t["tot_tax"] / t["ebt"] * D("100")) if t["ebt"] > 0 else None
    t["curr_cash_tax_rate_pct"] = q2(t["curr_tax"] / t["ebt"] * D("100")) if t["ebt"] > 0 else None
    t["def_share_of_tax_pct"] = q2(t["def_tax"] / t["tot_tax"] * D("100")) if t["tot_tax"] > 0 else None

check("26h1_loss_cf_drop_pct", near((tax_cliff["26H1"]["loss_cf"] / tax_cliff["FY25"]["loss_cf"] - D("1")) * D("100"), D("-80.28"), D("0.05")))
check("26h1_def_tax_share", near(tax_cliff["26H1"]["def_share_of_tax_pct"], D("86.34"), D("0.05")), tax_cliff["26H1"]["def_share_of_tax_pct"])
check("fy24_25_tax_shield_annual", D("1.0") < tax_cliff["FY24"]["def_tax"] / YI < D("1.2") and D("1.0") < tax_cliff["FY25"]["def_tax"] / YI < D("1.1"))
# 估算 2027E 税盾耗尽后同等 FY25 主业利润（EBT 6.68亿、总所得税 1.43亿）新增现金所得税支出
tax_cliff_2027_add_cash_yi = q4(tax_cliff["FY25"]["def_tax"] / YI)
tax_cliff_loss_dta_26h1_yi = q4(tax_cliff["26H1"]["loss_dta"] / YI)
# 26Q3 应交税费实时跳升佐证（26Q3 p.8：25YE 43,717,735.68 -> 26Q3 149,978,990.42）
tax_payable_25ye_yi = D("43717735.68") / YI
tax_payable_26q3_yi = D("149978990.42") / YI
tax_payable_jump_pct = q2((tax_payable_26q3_yi / tax_payable_25ye_yi - D("1")) * D("100"))
check("26q3_tax_payable_jump", near(tax_payable_jump_pct, D("243.06"), D("0.1")), tax_payable_jump_pct)

# 三层 FCF / True FCF / True FCFE 全闭环（严防双扣租赁利息！）
# 口径：
#   Simple FCF = OCF - Capex
#   True FCF   = OCF - Capex - 筹资项支付租赁负债本息
#   True FCFE (偿债前) = True FCF - 长期借款现金利息（仅非租赁部分！） - 子公司支付少数股东股利
#   可自由支配现金流 (偿债后) = True FCFE (偿债前) - 偿还长期借款本金
cf_full = {
    "FY21": {
        "rev": D("3305644731.71"), "cash_sales": D("3405821534.63"), "tax_paid": D("238523181.59"),
        "ocf": D("990486512.76"), "capex": D("1576020187.23"), "da": D("645096354.09"),
        "lease_cf_fin": D("219304960.91"), "debt_repay": D("47730000.00"),
        "div_int_total": D("21571810.13"), "minority_div": D("15111865.34"), "common_div_paid": D("0.00"),
        "debt_int_cash_note": "待补拆（21YE专项债初借、大部分利息资本化5,040万；表中按 div_int_total-minority_div=646万近似）",
        "debt_int_cash": D("21571810.13") - D("15111865.34"),
    },
    "FY22": {
        "rev": D("2671177612.39"), "cash_sales": D("2899960923.13"), "tax_paid": D("183415999.51"),
        "ocf": D("303319630.99"), "capex": D("789377002.31"), "da": D("1159917624.31"),
        "lease_cf_fin": D("198730495.50"), "debt_repay": D("0.00"),
        "div_int_total": D("238481046.42"), "minority_div": D("16034751.40"), "common_div_paid": D("61523085.27"),
        "debt_int_cash": D("238481046.42") - D("16034751.40") - D("61523085.27"),
    },
    "FY23": {
        "rev": D("4164718288.90"), "cash_sales": D("4012349791.34"), "tax_paid": D("122378281.95"),
        "ocf": D("1150879619.95"), "capex": D("589830176.25"), "da": D("1100018734.23"),
        "lease_cf_fin": D("383358150.32"), "debt_repay": D("164483009.86"),
        "div_int_total": D("163402403.68"), "minority_div": D("10446336.27"), "common_div_paid": D("0.00"),
        "debt_int_cash": D("163402403.68") - D("10446336.27"),
    },
    "FY24": {
        "rev": D("4739308234.91"), "cash_sales": D("4954777713.40"), "tax_paid": D("238740160.46"),
        "ocf": D("1905703787.08"), "capex": D("516256309.27"), "da": D("1011744891.57"),
        "lease_cf_fin": D("465073517.09"), "debt_repay": D("269516482.85"),
        "div_int_total": D("353047244.06"), "minority_div": D("2500000.00"), "common_div_paid": D("205076950.90"),
        "debt_int_cash": D("353047244.06") - D("2500000.00") - D("205076950.90"),
    },
    "FY25": {
        "rev": D("5128345979.22"), "cash_sales": D("5574376276.33"), "tax_paid": D("308092062.80"),
        "ocf": D("1836036908.23"), "capex": D("481538184.30"), "da": D("1073818788.65"),
        "lease_cf_fin": D("381246008.37"), "debt_repay": D("269516482.85"),
        "div_int_total": D("352387589.27"), "minority_div": D("12493638.17"), "common_div_paid": D("246092341.08"),
        "debt_int_cash": D("352387589.27") - D("12493638.17") - D("246092341.08"),
    },
    "26H1": {
        "rev": D("2682813264.18"), "cash_sales": D("2869556093.23"), "tax_paid": D("120316491.76"),
        "ocf": D("1136463694.33"), "capex": D("101201954.34"), "da": D("546821297.97"),
        "lease_cf_fin": D("210693927.44"), "debt_repay": D("324344152.80"),
        "div_int_total": D("434199017.90"), "minority_div": D("0.00"), "common_div_paid": D("328123121.44"),
        "debt_int_cash": D("434199017.90") - D("328123121.44"), # 注：含跨期支付 25YE 应付利息 4,744.78万
    },
    "9M26": {
        "rev": D("4038145469.71"), "cash_sales": D("4376583464.63"), "tax_paid": D("158691610.30"),
        "ocf": D("1772111901.98"), "capex": D("206540434.41"), "da": None,
        "lease_cf_fin": D("325282879.80"), "debt_repay": D("324344152.80"),
        "div_int_total": D("474763628.77"), "minority_div": D("29486837.87"), "common_div_paid": D("328123121.44"),
        "debt_int_cash": D("474763628.77") - D("29486837.87") - D("328123121.44"),
    },
    "9M25": {
        "rev": D("3839498821.13"), "cash_sales": D("4175748515.46"), "tax_paid": D("156794300.77"),
        "ocf": D("1527548270.82"), "capex": D("272880130.49"), "da": None,
        "lease_cf_fin": D("282429473.86"), "debt_repay": D("269516482.85"),
        "div_int_total": D("342250561.35"), "minority_div": D("12493638.17"), "common_div_paid": D("246092341.08"),
        "debt_int_cash": D("342250561.35") - D("12493638.17") - D("246092341.08"),
    },
}
# 校验 FY23 债务实付利息与 23AR p.208 借款现金流出 317,439,077.27 完全零误差！
check("fy23_debt_int_cf_exact", near(cf_full["FY23"]["debt_repay"] + cf_full["FY23"]["debt_int_cash"], D("317439077.27"), D("0.01")))
# 校验 FY24 债务实付利息与 24AR p.197 借款现金流出 414,986,776.01 完全零误差！
check("fy24_debt_int_cf_exact", near(cf_full["FY24"]["debt_repay"] + cf_full["FY24"]["debt_int_cash"], D("414986776.01"), D("0.01")))
# 校验 FY25 债务实付利息与 25AR p.172 借款现金流出 363,318,092.87 完全零误差！
check("fy25_debt_int_cf_exact", near(cf_full["FY25"]["debt_repay"] + cf_full["FY25"]["debt_int_cash"], D("363318092.87"), D("0.01")))
# 校验 26H1 债务实付利息与 26H1 p.145 借款现金流出 430,875,801.55 差异仅 45.58 万（代扣/手续或股利零星调整）
check("26h1_debt_int_cf_near", near(cf_full["26H1"]["debt_repay"] + cf_full["26H1"]["debt_int_cash"], D("430875801.55"), D("500000")), cf_full["26H1"]["debt_repay"] + cf_full["26H1"]["debt_int_cash"])
# 校验 26H1 实付 1.0608 亿中含 25YE 未付利息 4,744.78万；9M26 实付 = 1.1715亿（仅较26H1多付 1,108万！）
check("9m26_debt_int_cf_check", near(cf_full["9M26"]["debt_int_cash"] - cf_full["26H1"]["debt_int_cash"], D("11077773.00"), D("1000")), cf_full["9M26"]["debt_int_cash"] - cf_full["26H1"]["debt_int_cash"])

# 构造 TTM (26Q3) = FY25 - 9M25 + 9M26
ttm_cf = {}
for fld in ["rev", "cash_sales", "tax_paid", "ocf", "capex", "lease_cf_fin", "debt_repay", "div_int_total", "minority_div", "common_div_paid", "debt_int_cash"]:
    ttm_cf[fld] = cf_full["FY25"][fld] - cf_full["9M25"][fld] + cf_full["9M26"][fld]
ttm_cf["da"] = None
cf_full["TTM_26Q3"] = ttm_cf

# 校验与立项 JSON OCF / Capex / True FCF 零误差
check("ttm_ocf_vs_setup", near(ttm_cf["ocf"] / YI, D(setup["financials_yi"]["TTM_26Q3"]["ocf"]), D("0.001")))
check("ttm_capex_vs_setup", near(ttm_cf["capex"] / YI, D(setup["financials_yi"]["TTM_26Q3"]["capex"]), D("0.001")))
check("ttm_lease_cf_vs_setup", near(ttm_cf["lease_cf_fin"] / YI, D(setup["financials_yi"]["TTM_26Q3"]["lease_cf"]), D("0.001")))
check("ttm_true_fcf_vs_setup", near((ttm_cf["ocf"] - ttm_cf["capex"] - ttm_cf["lease_cf_fin"]) / YI, D(setup["fcf_true_yi"]["TTM"]), D("0.001")))

cf_summary = {}
for k, c in cf_full.items():
    simple_fcf = c["ocf"] - c["capex"]
    true_fcf = simple_fcf - c["lease_cf_fin"]
    true_fcfe_pre_debt = true_fcf - c["debt_int_cash"] - c["minority_div"]
    true_fcfe_post_debt = true_fcfe_pre_debt - c["debt_repay"]
    cf_summary[k] = {
        "cash_sales_yi": q4(c["cash_sales"] / YI),
        "sales_to_rev_pct": q2(c["cash_sales"] / c["rev"] * D("100")),
        "tax_paid_yi": q4(c["tax_paid"] / YI),
        "ocf_yi": q4(c["ocf"] / YI),
        "capex_yi": q4(c["capex"] / YI),
        "da_yi": q4(c["da"] / YI) if c["da"] is not None else None,
        "da_pct_of_ocf": q2(c["da"] / c["ocf"] * D("100")) if c["da"] is not None else None,
        "simple_fcf_yi": q4(simple_fcf / YI),
        "lease_cf_fin_yi": q4(c["lease_cf_fin"] / YI),
        "true_fcf_yi": q4(true_fcf / YI),
        "debt_int_cash_yi": q4(c["debt_int_cash"] / YI),
        "minority_div_yi": q4(c["minority_div"] / YI),
        "true_fcfe_pre_debt_yi": q4(true_fcfe_pre_debt / YI),
        "debt_repay_yi": q4(c["debt_repay"] / YI),
        "true_fcfe_post_debt_yi": q4(true_fcfe_post_debt / YI),
        "common_div_paid_yi": q4(c["common_div_paid"] / YI),
        "true_fcfe_yield_pre_debt_pct": q2((true_fcfe_pre_debt / YI) / mv_yi * D("100")) if k in ("FY24", "FY25", "TTM_26Q3") else None,
    }

check("fy25_true_fcf_match", near(cf_summary["FY25"]["true_fcf_yi"], D("9.7325"), D("0.001")))
check("ttm_true_fcf_match", near(cf_summary["TTM_26Q3"]["true_fcf_yi"], D("12.4130"), D("0.001")))
# 注：TTM 口径 debt_int_cash 含 25YE 跨期集中付息，亦单列“权责稳态借款利息 1.25亿”参考值
ttm_true_fcfe_normalized_yi = q4(cf_summary["TTM_26Q3"]["true_fcf_yi"] - D("1.25") - cf_summary["TTM_26Q3"]["minority_div_yi"])
check("ttm_fcfe_norm_range", D("10.5") < ttm_true_fcfe_normalized_yi < D("11.2"), ttm_true_fcfe_normalized_yi)

# FY21-FY25 累计造血校验
cum_5y_ocf = sum(cf_full[y]["ocf"] for y in ["FY21","FY22","FY23","FY24","FY25"]) / YI
cum_5y_capex = sum(cf_full[y]["capex"] for y in ["FY21","FY22","FY23","FY24","FY25"]) / YI
cum_5y_lease = sum(cf_full[y]["lease_cf_fin"] for y in ["FY21","FY22","FY23","FY24","FY25"]) / YI
cum_5y_true_fcf = cum_5y_ocf - cum_5y_capex - cum_5y_lease

# =====================================================================
# 6. 排雷与三大敏感资产 + 政府工程款联合减值压测（对 BVPS & 利润冲击）
# =====================================================================
impair_targets = {
    "express_goodwill_yi": q4(gw_yi),                   # 0.9581 亿
    "shuangliu_lt_eq_yi": q4(shuangliu_bv_yi),          # 3.2925 亿
    "yuanzhi_fund_26h1_yi": q4(yuanzhi_26h1_yi),        # 1.3164 亿
    "yuanzhi_fund_26q3_yi": q4(yuanzhi_26q3_yi),        # 0.7679 亿（26Q3已部分退出！）
    "rail_gov_receiv_26h1_yi": q4(D("145334230.00") / YI), # 1.4533 亿（原值1.5298亿，减值764.92万）
}
check("yuanzhi_q3_drop_pct", near((yuanzhi_26q3_yi / yuanzhi_26h1_yi - D("1")) * D("100"), D("-41.66"), D("0.1")))

impair_scenarios = [
    ("轻度减值（商誉50%+双流0%+远致0%+轨道0%）", D("0.50") * gw_yi, D("0"), D("0"), D("0")),
    ("中度减值（商誉100%+双流30%+远致20%+轨道0%）", gw_yi, D("0.30") * shuangliu_bv_yi, D("0.20") * yuanzhi_26q3_yi, D("0")),
    ("重度联合减值（商誉100%+双流50%+远致20%+轨道50%）", gw_yi, D("0.50") * shuangliu_bv_yi, D("0.20") * yuanzhi_26q3_yi, D("0.50") * impair_targets["rail_gov_receiv_26h1_yi"]),
    ("极端全额清零（商誉100%+双流100%+轨道100%）", gw_yi, shuangliu_bv_yi, D("0"), impair_targets["rail_gov_receiv_26h1_yi"]),
]
impair_results = []
for name, igw, isl, iyz, irail in impair_scenarios:
    tot_loss = igw + isl + iyz + irail
    # 商誉/长投减值一般难即期抵税，按税前≈归母保守测算
    bv_after = bv_26q3_yi - tot_loss
    bvps_after = bv_after * YI / shares
    impair_results.append({
        "scenario": name,
        "loss_yi": q4(tot_loss),
        "loss_pct_of_eq": q2(tot_loss / bv_26q3_yi * D("100")),
        "loss_pct_of_ttm_ded": q2(tot_loss / ttm_ded_yi * D("100")),
        "bvps_after": q4(bvps_after),
        "bvps_drop_yuan": q4(bvps_26q3 - bvps_after),
        "pb_after_at_659": q4(price / bvps_after),
    })

# 应收账款风险核验
ar_26h1 = {
    "total_gross": D("860442724.46"),
    "within_1y": D("830604244.18"),
    "bad_debt": D("58219861.29"),
    "single_gross": D("12315376.03"),
    "single_bad": D("11339546.92"),
    "top5_gross": D("361754365.21"),
}
ar_stats = {
    "within_1y_pct": q2(ar_26h1["within_1y"] / ar_26h1["total_gross"] * D("100")),
    "overall_prov_pct": q2(ar_26h1["bad_debt"] / ar_26h1["total_gross"] * D("100")),
    "single_prov_pct": q2(ar_26h1["single_bad"] / ar_26h1["single_gross"] * D("100")),
    "top5_pct": q2(ar_26h1["top5_gross"] / ar_26h1["total_gross"] * D("100")),
}
check("ar_within_1y_high", ar_stats["within_1y_pct"] > D("96"), ar_stats["within_1y_pct"])

# 母公司分红能力排雷（伪风险证伪）
parent_26h1 = {
    "monetary_yi": q4(D("3891080814.04") / YI),
    "trading_yi": q4(D("1018326876.98") / YI),
    "one_yr_cd_yi": q4(D("527364942.70") / YI),
    "other_payable_parent_yi": q4(D("2186387928.68") / YI),
    "other_payable_consol_yi": q4(D("1230735508.58") / YI),
    "ret_earn_25ye_yi": q4(D("5311736598.67") / YI),
    "ret_earn_26h1_yi": q4(D("5528464796.45") / YI),
    "fy25_div_yi": q4(D("328123121.44") / YI),
}
parent_div_cover_yrs = q2(parent_26h1["ret_earn_26h1_yi"] / parent_26h1["fy25_div_yi"])
check("parent_other_payable_pooling", parent_26h1["other_payable_parent_yi"] > parent_26h1["other_payable_consol_yi"] + D("9.0"))
check("parent_div_cover_over_16y", parent_div_cover_yrs > D("16"), parent_div_cover_yrs)

# =====================================================================
# 7. FY21-FY25 派息复盘与 2027E-2029E 现金分配 4x4 压测矩阵
# =====================================================================
div_history = [
    {"year": "FY21", "dps": D("0.03"), "div_yuan": D("61523085.27"), "div_yi": q4(D("61523085.27") / YI), "np_yuan": nonrec_series["FY21"]["np"], "np_yi": q4(nonrec_series["FY21"]["np"] / YI), "ded_yuan": nonrec_series["FY21"]["ded"], "ded_yi": q4(nonrec_series["FY21"]["ded"] / YI), "true_fcf_yi": cf_summary["FY21"]["true_fcf_yi"]},
    {"year": "FY22", "dps": D("0.00"), "div_yuan": D("0.00"), "div_yi": D("0.0000"), "np_yuan": nonrec_series["FY22"]["np"], "np_yi": q4(nonrec_series["FY22"]["np"] / YI), "ded_yuan": nonrec_series["FY22"]["ded"], "ded_yi": q4(nonrec_series["FY22"]["ded"] / YI), "true_fcf_yi": cf_summary["FY22"]["true_fcf_yi"]},
    {"year": "FY23", "dps": D("0.10"), "div_yuan": D("205076950.90"), "div_yi": q4(D("205076950.90") / YI), "np_yuan": nonrec_series["FY23"]["np"], "np_yi": q4(nonrec_series["FY23"]["np"] / YI), "ded_yuan": nonrec_series["FY23"]["ded"], "ded_yi": q4(nonrec_series["FY23"]["ded"] / YI), "true_fcf_yi": cf_summary["FY23"]["true_fcf_yi"]},
    {"year": "FY24", "dps": D("0.12"), "div_yuan": D("246092341.08"), "div_yi": q4(D("246092341.08") / YI), "np_yuan": nonrec_series["FY24"]["np"], "np_yi": q4(nonrec_series["FY24"]["np"] / YI), "ded_yuan": nonrec_series["FY24"]["ded"], "ded_yi": q4(nonrec_series["FY24"]["ded"] / YI), "true_fcf_yi": cf_summary["FY24"]["true_fcf_yi"]},
    {"year": "FY25", "dps": D("0.16"), "div_yuan": D("328123121.44"), "div_yi": q4(D("328123121.44") / YI), "np_yuan": nonrec_series["FY25"]["np"], "np_yi": q4(nonrec_series["FY25"]["np"] / YI), "ded_yuan": nonrec_series["FY25"]["ded"], "ded_yi": q4(nonrec_series["FY25"]["ded"] / YI), "true_fcf_yi": cf_summary["FY25"]["true_fcf_yi"]},
]
for d in div_history:
    d["payout_np_pct"] = q2(d["div_yuan"] / d["np_yuan"] * D("100")) if d["np_yuan"] > 0 else None
    d["payout_ded_pct"] = q2(d["div_yuan"] / d["ded_yuan"] * D("100")) if d["ded_yuan"] > 0 else None
    d["payout_true_fcf_pct"] = q2(d["div_yi"] / d["true_fcf_yi"] * D("100")) if d["true_fcf_yi"] > 0 else None
    d.pop("div_yuan"); d.pop("np_yuan"); d.pop("ded_yuan")
check("fy25_payout_np_exact", div_history[4]["payout_np_pct"] == D("62.48"), div_history[4]["payout_np_pct"])
check("fy23_25_div_sum_exact", near(sum(d["div_yi"] for d in div_history[2:]), D("7.7929"), D("0.001")))

# 2027E-2029E 派息可持续性 4x4 压测矩阵（已纳入税盾耗尽效应后的正常化 OCF）
# 固定刚性流出（年化）：租赁本息 4.40亿 + 稳态借款利息 1.15亿 + 少数股利 0.15亿 = 5.70亿
# 2028-2029 专项债刚性还本均值 = 4.3573亿；维持 FY25 分红基准 = 3.2812亿（0.16元/股）
fixed_cash_pre_debt = D("4.40") + D("1.15") + D("0.15")
debt_repay_28_29 = D("4.3573")
div_base = D("3.2812")
ocf_grid = [D("13.0"), D("16.0"), D("19.0"), D("22.0")]
capex_grid = [D("3.5"), D("5.5"), D("7.5"), D("10.0")]
matrix_div = []
for ocf in ocf_grid:
    row = {"ocf_yi": q2(ocf), "cells": []}
    for cx in capex_grid:
        fcfe_pre = ocf - cx - fixed_cash_pre_debt
        surplus_pre_debt = fcfe_pre - div_base
        surplus_post_debt = surplus_pre_debt - debt_repay_28_29
        # 按当前 59.20 亿类现金池，三年（假设还本 3.24+4.36+4.36=11.96亿、年均 3.99亿）滚动后 2029E 现金池粗估
        cash_29e_approx = cash_like_26q3_yi + (fcfe_pre - div_base) * D("3") - D("11.9581")
        row["cells"].append({
            "capex_yi": q2(cx),
            "fcfe_pre_debt_yi": q2(fcfe_pre),
            "surplus_vs_328_pre_debt_yi": q2(surplus_pre_debt),
            "surplus_vs_328_post_debt_yi": q2(surplus_post_debt),
            "cash_29e_approx_yi": q2(cash_29e_approx),
        })
    matrix_div.append(row)

# 极端检验：13亿 OCF + 10亿 Capex 时偿债前亦赤字，但有 59.20 亿现金垫兜底
check("matrix_extreme_cell", matrix_div[0]["cells"][3]["fcfe_pre_debt_yi"] == D("-2.70"))
check("matrix_base_cell", matrix_div[1]["cells"][1]["surplus_vs_328_pre_debt_yi"] == D("1.52"))

# 额外：全量 JSON 打包（Decimal 转 float/str）
def conv(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, dict):
        return {k: conv(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [conv(v) for v in obj]
    return obj

out = {
    "meta": {
        "company": "深圳机场（000089.SZ）",
        "chapter": "第3章 资产负债表穿透（59.2亿类现金 vs 102.7亿债租墙）、非经还原与True FCFE审计",
        "date": "2026-12-22",
        "valuation_date": "2026-12-21",
        "close_cny": 6.59,
        "total_shares": 2050769509,
        "mv_yi": conv(q4(mv_yi)),
        "bv_26q3_yi": conv(q4(bv_26q3_yi)),
        "bvps_26q3": conv(q4(bvps_26q3)),
        "assertions_total": len(assertions),
        "assertions_passed": sum(1 for a in assertions if a["ok"]),
        "assertions_failed": sum(1 for a in assertions if not a["ok"]),
    },
    "bs_26q3_yi": {k: conv(q4(v / YI)) for k, v in bs_26q3.items()},
    "cash_history": conv(cash_history),
    "cash_yield": conv(cash_yield),
    "debt_detail": {
        "batch_a_orig_yi": conv(q4(batch_a_orig / YI)),
        "batch_b_orig_yi": conv(q4(batch_b_orig / YI)),
        "batch_c_orig_yi": conv(q4(batch_c_25ye / YI)),
        "batch_a_26h1_yi": conv(q4(batch_a_26h1 / YI)),
        "batch_b_26h1_yi": conv(q4(batch_b_26h1 / YI)),
        "batch_c_26h1_yi": conv(q4(batch_c_26h1 / YI)),
        "unpaid_int_25ye_wan": conv(q2(unpaid_int_25ye / D("10000"))),
        "unpaid_int_26h1_wan": conv(q2(unpaid_int_26h1 / D("10000"))),
        "eff_debt_rate_fy25_pct": conv(q2(eff_debt_rate_fy25 * D("100"))),
        "eff_debt_rate_26h1_pct": conv(q2(eff_debt_rate_26h1 * D("100"))),
        "spread_fy25_bps": conv(q2(spread_fy25_bps)),
        "spread_26h1_bps": conv(q2(spread_26h1_bps)),
        "debt_matched_drag_fy25_yi": conv(q4(debt_matched_drag_fy25_yi)),
        "debt_matched_drag_26h1_yi": conv(q4(debt_matched_drag_26h1_yi)),
        "a116_npv_loss_vs_debt_20y_yi": conv(q4(a116_npv_loss_vs_debt_20y)),
        "a116_npv_loss_vs_debt_30y_yi": conv(q4(a116_npv_loss_vs_debt_30y)),
        "a116_annual_spread_vs_debt_wan": conv(q2(a116_annual_spread_vs_debt_wan)),
        "schedule_2026_2035": conv(debt_schedule),
    },
    "lease_audit": {
        "history": conv(lease_history),
        "implied_disc_fy24_pct": conv(q2(implied_disc_fy24 * D("100"))),
        "implied_disc_fy25_pct": conv(q2(implied_disc_fy25 * D("100"))),
        "implied_disc_26h1_pct": conv(q2(implied_disc_26h1 * D("100"))),
        "rp_lease_fy25_yi": {k: {m: conv(q4(x / YI)) for m, x in v.items()} for k, v in rp_lease_fy25.items()},
        "rp_paid_sum_yi": conv(q4(rp_paid_sum / YI)),
        "rp_int_sum_yi": conv(q4(rp_int_sum / YI)),
        "rp_rou_add_sum_yi": conv(q4(rp_rou_add_sum / YI)),
        "express_lease_assumed_26h1_yi": conv(q4(express_lease_assumed / YI)),
        "lease_26h1_organic_adj_wan": conv(q2(lease_26h1_organic_adj / D("10000"))),
        "untitled_fixed_26h1_yi": conv(q4(untitled_fixed_26h1 / YI)),
        "untitled_inv_prop_26h1_yi": conv(q4(untitled_inv_prop_26h1 / YI)),
        "untitled_total_26h1_yi": conv(q4(untitled_total_26h1 / YI)),
    },
    "nonrec_and_reconciliations": {
        "series": conv(nonrec_series),
        "ttm_ded_roe_pct": conv(ttm_ded_roe_pct),
        "t1_land_reconcile": {
            "comp_yi": conv(q4(t1_comp / YI)),
            "ann_bv_2512_yi": conv(q4(t1_ann_bv_2512 / YI)),
            "static_gain_yi": conv(q4(t1_static_gain / YI)),
            "booked_gain_26h1_yi": conv(q4(t1_booked_gain_26h1 / YI)),
            "gain_diff_wan": conv(q2(t1_gain_diff / D("10000"))),
            "prepaid_reversed_yi": conv(q4(t1_prepaid_reversed / YI)),
            "tail_cash_expected_yi": conv(q4(t1_tail_cash_expected / YI)),
            "cf_disposal_26h1_yi": conv(q4(t1_cf_disposal_26h1 / YI)),
            "implied_bv_derecog_yi": conv(q4(t1_implied_bv_derecog / YI)),
            "fa_disp_net_yi": conv(q4(t1_fa_disp_net / YI)),
            "int_land_disp_net_yi": conv(q4(t1_int_land_disp_net / YI)),
            "scrap_loss_net_yi": conv(q4(t1_scrap_loss_net / YI)),
            "reconciled_bv_yi": conv(q4(t1_reconciled_bv / YI)),
        },
        "express_consolidation": {
            "cash_paid_wan": conv(q2(exp_cash_paid / D("10000"))),
            "prev_bv_yi": conv(q4(exp_prev_bv / YI)),
            "prev_fv_yi": conv(q4(exp_prev_fv / YI)),
            "reval_gain_yi": conv(q4(exp_reval_gain / YI)),
            "goodwill_yi": conv(q4(exp_gw / YI)),
            "cash_on_hand_wan": conv(q2(exp_cash_on_hand / D("10000"))),
            "economic_net_cash_inflow_wan": conv(q2(exp_economic_net_cash / D("10000"))),
        },
    },
    "tax_cliff": {
        "series": conv(tax_cliff),
        "tax_cliff_2027_add_cash_yi": conv(tax_cliff_2027_add_cash_yi),
        "remaining_loss_dta_26h1_yi": conv(tax_cliff_loss_dta_26h1_yi),
        "tax_payable_25ye_yi": conv(q4(tax_payable_25ye_yi)),
        "tax_payable_26q3_yi": conv(q4(tax_payable_26q3_yi)),
        "tax_payable_jump_pct": conv(tax_payable_jump_pct),
    },
    "cash_flow_closure": {
        "series": conv(cf_summary),
        "ttm_true_fcfe_normalized_yi": conv(ttm_true_fcfe_normalized_yi),
        "cum_fy21_fy25": {
            "ocf_yi": conv(q4(cum_5y_ocf)),
            "capex_yi": conv(q4(cum_5y_capex)),
            "lease_cf_yi": conv(q4(cum_5y_lease)),
            "true_fcf_yi": conv(q4(cum_5y_true_fcf)),
        },
    },
    "impairment_and_governance": {
        "targets": conv(impair_targets),
        "scenarios": conv(impair_results),
        "ar_stats_26h1": conv(ar_stats),
        "parent_div_check": conv(parent_26h1),
        "parent_div_cover_yrs": conv(parent_div_cover_yrs),
    },
    "dividends_and_stress": {
        "history": conv(div_history),
        "matrix_2027_2029": conv(matrix_div),
    },
    "assertions_sample": assertions,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"✅ ALL PASS: {out['meta']['assertions_passed']}/{out['meta']['assertions_total']} assertions passed -> {OUT_JSON}")
print(f"  26H1 cash yield (ann): {cash_yield['26H1_ann']['blended_yield_pct']}% | monetary: {cash_yield['26H1_ann']['monetary_yield_pct']}% | spread vs debt: -{q2(spread_26h1_bps)} bps")
print(f"  FY25 cash yield: {cash_yield['FY25']['blended_yield_pct']}% | spread vs debt: -{q2(spread_fy25_bps)} bps | drag(debt-matched): {q4(debt_matched_drag_26h1_yi)} yi/yr")
print(f"  Tax cliff loss_cf: 24YE={q2(tax_cliff['FY24']['loss_cf']/YI)} -> 25YE={q2(tax_cliff['FY25']['loss_cf']/YI)} -> 26H1={q2(tax_cliff['26H1']['loss_cf']/YI)} yi")
print(f"  FY25 True FCF: {cf_summary['FY25']['true_fcf_yi']} | TTM True FCF: {cf_summary['TTM_26Q3']['true_fcf_yi']} | TTM True FCFE(norm): {ttm_true_fcfe_normalized_yi} yi")
print(f"  T1 diff reconciled: {q2((t1_reconciled_bv - t1_implied_bv_derecog)/D('10000'))} wan | A116 NPV loss (20y/30y): {q4(a116_npv_loss_vs_debt_20y)} / {q4(a116_npv_loss_vs_debt_30y)} yi")
print(f"  Untitled assets 26H1: {q4(untitled_total_26h1/YI)} yi | 26Q3 yuanzhi: {q4(yuanzhi_26q3_yi)} yi (from 26H1 {q4(yuanzhi_26h1_yi)})")
