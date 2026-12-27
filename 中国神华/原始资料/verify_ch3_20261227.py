# -*- coding: utf-8 -*-
"""
中国神华（601088.SH / 01088.HK）第 3 章自动化复算与口径校验脚本
主题：资产负债表排雷、净负债反转、国能财务公司审计、专项储备真相与实业真 True FCFE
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
# 模块 0：冻结市场基准日锚与股本口径（100% 对齐立项 / Ch1 / Ch2 JSON）
# ==============================================================================
a_close = D("51.370")
h_close_hkd = D("42.100")
fx_hkd_cny = D("0.85545")
h_close_cny = h_close_hkd * fx_hkd_cny  # 36.014445 元
ah_premium_pct = (a_close / h_close_cny - D("1")) * D("100")

sh_total = D("21866434304")
sh_a = D("18311952304")
sh_h = D("3554482000")
mv_all_a = sh_total * a_close / D("1e8")
mv_hybrid = (sh_a * a_close + sh_h * h_close_cny) / D("1e8")
mv_all_h_cny = sh_total * h_close_cny / D("1e8")
mv_all_h_hkd = sh_total * h_close_hkd / D("1e8")

check_eq("A/H溢价(%)", Q2(ah_premium_pct), "42.64", "0.01")
check_eq("全A总市值(亿元)", Q2(mv_all_a), "11232.79", "0.01")
check_eq("A+H混合市值(亿元)", Q2(mv_hybrid), "10686.98", "0.01")
check_eq("全H折人民币市值(亿元)", Q2(mv_all_h_cny), "7875.07", "0.01")

# ==============================================================================
# 模块 1：资产负债表剧变全拆壳、货币资金结构与四口径净负债（含关联保理审计层）
# 来源：2025AR p.210/233-236；2026H1 p.76-78/138/157/161-163/174-175；2026Q3 p.13-14/17-18
# ==============================================================================
# 货币资金拆壳（亿元）
cash_25o_tot = D("967.72")
cce_25o = D("232.88")
td3m_25o = D("558.47")
restr_25o = D("176.37")
fc_dep_25o = D("412.47")
overseas_25o = D("35.44")
check_eq("25YE(原)货币资金拆壳合计数", cce_25o + td3m_25o + restr_25o, cash_25o_tot, "0.01")

cash_25r_tot = D("1410.13")
cce_25r = D("504.87")
td3m_25r = D("704.49")
restr_25r = D("200.77")
fc_dep_25r = D("811.51")
check_eq("25YE(重述)货币资金拆壳合计数", cce_25r + td3m_25r + restr_25r, cash_25r_tot, "0.01")

cash_26h1_tot = D("1355.92")
cce_26h1 = D("516.73")
td3m_26h1 = D("657.22")
restr_26h1 = D("181.97")
fc_dep_26h1 = D("702.00")
overseas_26h1 = D("47.28")
struct_dep_26h1 = D("67.01")  # 26H1 交易性金融资产（结构性存款），26Q3清零
check_eq("26H1货币资金拆壳合计数", cce_26h1 + td3m_26h1 + restr_26h1, cash_26h1_tot, "0.01")

cce_26h1_pct = cce_26h1 / cash_26h1_tot * D("100")
td3m_26h1_pct = td3m_26h1 / cash_26h1_tot * D("100")
restr_26h1_pct = restr_26h1 / cash_26h1_tot * D("100")
fc_dep_26h1_pct = fc_dep_26h1 / cash_26h1_tot * D("100")
overseas_26h1_pct = overseas_26h1 / cash_26h1_tot * D("100")

check_eq("26H1_CCE占比(%)", Q2(cce_26h1_pct), "38.11", "0.01")
check_eq("26H1_3M以上定存占比(%)", Q2(td3m_26h1_pct), "48.47", "0.01")
check_eq("26H1_受限资金占比(%)", Q2(restr_26h1_pct), "13.42", "0.01")
check_eq("26H1_存放财务公司占比(%)", Q2(fc_dep_26h1_pct), "51.77", "0.01")
check_eq("26H1_境外存款占比(%)", Q2(overseas_26h1_pct), "3.49", "0.01")

cash_26q3_rpt = D("1331.74")
cce_26q3 = D("597.55")
cce_26q3_pct = cce_26q3 / cash_26q3_rpt * D("100")
check_eq("26Q3_CCE占比(%)", Q2(cce_26q3_pct), "44.87", "0.01")

# 2026-12 备考现金调整（扣 10/11月派发 2026 中期股息 212.56 亿 + 计入 12-01 H 股配售净额 57.54 亿）
div_26h1_paid = D("212.56")
h_place_net_cny = D("57.54")
cash_pf_2612 = cash_26q3_rpt - div_26h1_paid + h_place_net_cny
avail_cash_25o = cash_25o_tot - restr_25o
avail_cash_25r = cash_25r_tot - restr_25r
avail_cash_26h1 = cash_26h1_tot - restr_26h1
avail_cash_26q3 = cash_26q3_rpt - restr_26h1  # 沿用26H1受限资金
avail_cash_pf = cash_pf_2612 - restr_26h1
cce_pf_est = cce_26q3 - div_26h1_paid + h_place_net_cny

check_eq("2026-12备考货币资金(亿元)", cash_pf_2612, "1176.72", "0.01")
check_eq("2026-12备考可用非受限现金(亿元)", avail_cash_pf, "994.75", "0.01")
check_eq("2026-12备考估算CCE(亿元)", cce_pf_est, "442.53", "0.01")

# 负债端拆分（亿元）
# 1Y 非流负债中纯金融债比例（26H1：151.56 + 1.81 = 153.37 / 252.65 = 60.7045%）
fin_1y_ratio_26h1 = (D("151.56") + D("1.81")) / D("252.65")
check_eq("26H1一年内到期纯金融债占比(%)", Q2(fin_1y_ratio_26h1 * D("100")), "60.70", "0.01")

# 25YE(原) 纯金融债（25AR p.233-235）：短借 4.09 + 1Y长借 62.23 + 1Y租赁 3.06 + 长借 282.68 + 租赁 9.71
debt_t1_25o = D("4.09") + D("62.23") + D("3.06") + D("282.68") + D("9.71")
nonfin_25o = D("23.45") + D("4.90") + D("142.50") + D("99.60")  # 1Y长应+1Y预计+长应+预计
check_eq("25YE(原)纯金融有息债(亿元)", debt_t1_25o, "361.77", "0.01")
check_eq("25YE(原)非金融刚性负债(亿元)", nonfin_25o, "270.45", "0.01")

# 25YE(重述11标的)：短借 131.18 + 1Y长借 165.06 + 1Y租赁 4.27 + 长借 729.25 + 租赁 11.15
debt_t1_25r = D("131.18") + D("165.06") + D("4.27") + D("729.25") + D("11.15")
nonfin_25r = D("107.12") + D("24.93") + D("299.46") + D("155.48")
check_eq("25YE(重述)纯金融有息债(亿元)", debt_t1_25r, "1040.91", "0.01")
check_eq("25YE(重述)非金融刚性负债(亿元)", nonfin_25r, "586.99", "0.01")

# 26H1：短借 675.49 + 1Y长借 151.56 + 1Y租赁 1.81 + 长借 749.23 + 租赁 10.32
debt_t1_26h1 = D("675.49") + D("151.56") + D("1.81") + D("749.23") + D("10.32")
nonfin_26h1 = D("69.20") + D("30.08") + D("275.62") + D("156.08")
check_eq("26H1纯金融有息债(亿元)", debt_t1_26h1, "1588.41", "0.01")
check_eq("26H1非金融刚性负债(亿元)", nonfin_26h1, "530.98", "0.01")

# 26Q3：短借 619.81 + 1Y总 237.45（按H1纯金融占比拆出144.14金融 / 93.31非金融） + 长借 760.40 + 租赁 10.87
one_yr_tot_26q3 = D("237.45")
one_yr_fin_26q3 = Q2(one_yr_tot_26q3 * fin_1y_ratio_26h1)
one_yr_nonfin_26q3 = one_yr_tot_26q3 - one_yr_fin_26q3
debt_t1_26q3 = D("619.81") + one_yr_fin_26q3 + D("760.40") + D("10.87")
nonfin_26q3 = one_yr_nonfin_26q3 + D("268.25") + D("156.96")
check_eq("26Q3_1Y纯金融债拆分(亿元)", one_yr_fin_26q3, "144.14", "0.01")
check_eq("26Q3纯金融有息债(亿元)", debt_t1_26q3, "1535.22", "0.01")
check_eq("26Q3非金融刚性负债(亿元)", nonfin_26q3, "518.52", "0.01")

# 冻结三口径净负债（100%对齐立项JSON）
nd1_25o, nd2_25o, nd3_25o = debt_t1_25o - cash_25o_tot, debt_t1_25o - avail_cash_25o, debt_t1_25o + nonfin_25o - avail_cash_25o
nd1_25r, nd2_25r, nd3_25r = debt_t1_25r - cash_25r_tot, debt_t1_25r - avail_cash_25r, debt_t1_25r + nonfin_25r - avail_cash_25r
nd1_26h1, nd2_26h1, nd3_26h1 = debt_t1_26h1 - cash_26h1_tot, debt_t1_26h1 - avail_cash_26h1, debt_t1_26h1 + nonfin_26h1 - avail_cash_26h1
nd1_26q3, nd2_26q3, nd3_26q3 = debt_t1_26q3 - cash_26q3_rpt, debt_t1_26q3 - avail_cash_26q3, debt_t1_26q3 + nonfin_26q3 - avail_cash_26q3
nd1_pf, nd2_pf, nd3_pf = debt_t1_26q3 - cash_pf_2612, debt_t1_26q3 - avail_cash_pf, debt_t1_26q3 + nonfin_26q3 - avail_cash_pf

check_eq("25YE(原)口径II真净负债", nd2_25o, "-429.58", "0.01")
check_eq("25YE(重述)口径II真净负债", nd2_25r, "-168.45", "0.01")
check_eq("26H1口径II真净负债", nd2_26h1, "414.46", "0.01")
check_eq("26Q3口径II真净负债", nd2_26q3, "385.45", "0.01")
check_eq("2026-12备考口径I纯金融净负债", nd1_pf, "358.50", "0.01")
check_eq("2026-12备考口径II扣受限真净负债", nd2_pf, "540.47", "0.01")
check_eq("2026-12备考口径III广义全刚性净负债", nd3_pf, "1058.99", "0.02")
check_eq("一年口径II净负债累计净增额(25YE原->26-12备考)", nd2_pf - nd2_25o, "970.05", "0.01")

# 第 3 章法务穿透审计层：未终止确认的关联保理融资（其他流动负债明细：26H1 p.162/204；25AR p.234）
fac_25o = D("30.55")
fac_25r = D("100.05")
fac_26h1 = D("96.27")  # 占26H1其他流动负债112.95亿的85.23%
# 26Q3其他流动负债115.30亿，保理款下限沿用26H1实数96.27亿（若按26H1比例85.2324%则98.27亿）
fac_ratio_26h1 = fac_26h1 / D("112.95")
fac_26q3_est = Q2(D("115.30") * fac_ratio_26h1)
nd2_plus_pf_low = nd2_pf + fac_26h1
nd3_plus_pf_low = nd3_pf + fac_26h1
nd2_plus_pf_prop = nd2_pf + fac_26q3_est

check_eq("26H1关联保理占其他流动负债(%)", Q2(fac_ratio_26h1 * D("100")), "85.23", "0.01")
check_eq("2026-12备考穿透保理后净负债II+(下限)", nd2_plus_pf_low, "636.74", "0.01")
check_eq("2026-12备考穿透保理后净负债III+(下限)", nd3_plus_pf_low, "1155.26", "0.02")
check_eq("2026-12备考按比例估算关联保理(亿元)", fac_26q3_est, "98.27", "0.01")
check_eq("2026-12备考穿透保理后净负债II+(按比例)", nd2_plus_pf_prop, "638.74", "0.01")

# 备考归母净资产与资产负债率
bv_26q3_rpt = D("4445.69")
bv_pf_2612 = bv_26q3_rpt + h_place_net_cny
mi_26q3 = D("969.25")
eq_26q3 = bv_26q3_rpt + mi_26q3
liab_26q3 = D("3736.46")
assets_26q3 = D("9151.40")
debt_ratio_26q3 = liab_26q3 / assets_26q3 * D("100")
# 备考总资产与总负债（10/11月支付股息212.56同时消减现金与应付股利；12月H配售+57.54同时增加现金与净资产）
assets_pf = assets_26q3 - div_26h1_paid + h_place_net_cny
liab_pf = liab_26q3 - div_26h1_paid
debt_ratio_pf = liab_pf / assets_pf * D("100")
check_eq("2026-12备考归母净资产(亿元)", bv_pf_2612, "4503.23", "0.01")
check_eq("26Q3表观资产负债率(%)", Q2(debt_ratio_26q3), "40.83", "0.01")
check_eq("2026-12备考资产负债率(%)", Q2(debt_ratio_pf), "39.17", "0.01")

# ==============================================================================
# 模块 2：债务到期墙、利率与美元债敞口、300亿债券注册及表外承诺
# 来源：2026H1 p.157/162/169/190-194/207；HKEX 2026H1 p.137-138；20261024公告
# ==============================================================================
# 26H1 借款本金期限分布（亿元，HKEX p.137-138）
bk_26h1_lt1y = D("675.49") + D("151.56")  # 827.05
bk_26h1_1_2y = D("174.37")
bk_26h1_2_5y = D("190.56")
bk_26h1_gt5y = D("384.30")
bk_26h1_tot = bk_26h1_lt1y + bk_26h1_1_2y + bk_26h1_2_5y + bk_26h1_gt5y
check_eq("26H1银行及其他借款本金合计(亿元)", bk_26h1_tot, "1576.28", "0.01")

bk_25r_lt1y = D("131.18") + D("165.06")  # 296.24
bk_25r_tot = D("1025.49")
sh_lt1y_26h1_pct = bk_26h1_lt1y / bk_26h1_tot * D("100")
sh_lt1y_25r_pct = bk_25r_lt1y / bk_25r_tot * D("100")
check_eq("26H1借款<1Y占比(%)", Q2(sh_lt1y_26h1_pct), "52.47", "0.01")
check_eq("25YE(重述)借款<1Y占比(%)", Q2(sh_lt1y_25r_pct), "28.89", "0.01")
check_eq("半年短债占比飙升(pp)", Q2(sh_lt1y_26h1_pct - sh_lt1y_25r_pct), "23.58", "0.01")

# 担保/抵押借款占比 vs 无抵押信用借款（HKEX p.137）
unsecured_26h1 = D("1465.31")
secured_26h1 = D("110.97")
check_eq("26H1无抵押信用借款占比(%)", Q2(unsecured_26h1 / bk_26h1_tot * D("100")), "92.96", "0.01")

# 合约未折现现金流墙（26H1 p.193，亿元）
cf_wall_1y = D("852.50") + D("13.16") + D("521.68") + D("500.24") + D("69.20") + D("2.12")
cf_wall_tot = D("1617.27") + D("13.16") + D("521.68") + D("500.24") + D("316.01") + D("13.13")
check_eq("26H1一年内到期金融合约现金流合计(亿元)", cf_wall_1y, "1958.90", "0.01")
check_eq("26H1全部金融合约现金流合计(亿元)", cf_wall_tot, "2981.49", "0.01")
# 剔除应付账款/票据/其他应付款后的刚性融资合约现金流（借款+长应+租赁）
fin_wall_1y = D("852.50") + D("69.20") + D("2.12")
fin_wall_tot = D("1617.27") + D("316.01") + D("13.13")
check_eq("26H1一年内刚性融资+矿权合约现金流(亿元)", fin_wall_1y, "923.82", "0.01")
check_eq("26H1全期刚性融资+矿权合约现金流(亿元)", fin_wall_tot, "1946.41", "0.01")

# 综合融资成本与利息资本化率（26H1 p.169；25AR p.242；23AR p.239）
int_gross_26h1 = D("27.21") + D("0.13")  # 贷款及应付款27.21 + 租赁0.13 = 27.34
int_cap_26h1 = D("3.13")
int_exp_26h1 = int_gross_26h1 - int_cap_26h1
check_eq("26H1财务费用口径净利息支出(亿元)", int_exp_26h1, "24.21", "0.01")
cap_rate_26h1 = int_cap_26h1 / int_gross_26h1 * D("100")
check_eq("26H1利息资本化比例(%)", Q2(cap_rate_26h1), "11.45", "0.01")
# 年化毛利息成本率（分母取25YE重述与26H1纯金融债均值：1314.66亿；加保理均值为1412.82亿）
avg_debt_26h1 = (debt_t1_25r + debt_t1_26h1) / D("2")
implied_cost_ann_pct = (int_gross_26h1 * D("2")) / avg_debt_26h1 * D("100")
check_eq("26H1年化毛融资成本率(不含保理分母,%)", Q2(implied_cost_ann_pct), "4.16", "0.01")
# 含长期应付款折现息与保理成本时隐含成本略高；若仅银行借款年化27.21*2/(1025.49+1576.28)*2 = 4.18%（注：含矿权价款未确认融资费用摊销）
# 账面平均现金利息收益率（分母取25YE重述与26H1货币均值1383.03亿）
avg_cash_26h1 = (cash_25r_tot + cash_26h1_tot) / D("2")
cash_yield_ann_pct = (D("10.82") * D("2")) / avg_cash_26h1 * D("100")
check_eq("26H1年化货币资金利息收益率(%)", Q2(cash_yield_ann_pct), "1.56", "0.01")

# 2026-10-24/12-22 拟注册发债 300 亿元置换覆盖率
bond_reg_tot = D("300.00")  # 债务融资工具200亿 + 公司债100亿
bond_vs_st_26q3 = bond_reg_tot / D("619.81") * D("100")
bond_vs_parent_st = bond_reg_tot / D("505.29") * D("100")
check_eq("300亿发债额度覆盖26Q3合并短借(%)", Q2(bond_vs_st_26q3), "48.40", "0.01")
check_eq("300亿发债额度覆盖26H1母体短借(%)", Q2(bond_vs_parent_st), "59.37", "0.01")

# 外币借款（26H1 p.190）与利率敏感度（p.191）
usd_debt_26h1 = D("70.69")
jpy_debt_26h1 = D("0.73") + D("1.97")  # 2.70
fx_debt_tot_26h1 = usd_debt_26h1 + jpy_debt_26h1
check_eq("26H1外币借款折人民币合计(亿元)", fx_debt_tot_26h1, "73.39", "0.01")
# 资本承诺（26H1 p.207）与受限资产（p.175）
cap_commit_26h1 = D("910.52")
restr_assets_26h1 = D("199.41")

# ==============================================================================
# 模块 3：国能财务公司独立穿透审计（40% 参股不并表）
# 来源：23AR p.107-108/256；25AR p.258；25-12-20 增资公告；HKEX 26H1 p.88-91；26H1风险报告
# ==============================================================================
fc_stats = {
    "2023": {"assets": D("2755.85"), "liab": D("2423.69"), "eq": D("332.16"), "rev": D("46.70"), "np": D("29.30"),
             "sh_dep": D("744.66"), "sh_loan": D("109.92"), "max_dep": D("749.88"), "car": D("12.90"), "liq": D("33.89"), "inv_cap": D("58.63")},
    "2024": {"assets": D("2910.35"), "liab": D("2536.82"), "eq": D("373.54"), "rev": D("49.64"), "np": D("35.00"),
             "sh_dep": D("749.19"), "sh_loan": D("116.42"), "max_dep": D("749.19"), "car": None, "liq": None, "inv_cap": None},
    "2025": {"assets": D("2109.26"), "liab": D("1696.81"), "eq": D("412.45"), "rev": D("42.51"), "np": D("42.06"),
             "sh_dep": D("412.47"), "sh_loan": D("129.05"), "max_dep": D("748.87"), "car": None, "liq": None, "inv_cap": None},
    "26H1": {"assets": D("2147.20"), "liab": D("1722.32"), "eq": D("424.88"), "rev": D("11.95"), "np": D("12.21"),
             "sh_dep": D("702.00"), "sh_loan": D("275.30"), "max_dep": None, "car": D("21.06"), "liq": D("81.46"), "inv_cap": D("65.20")},
}
# 注：25YE在25AR p.258合并重分类为2122.36亿总资产（因权益法调表口径微差13.10亿），风险报告经审计口径为2109.26亿
fc_rev_yoy_26h1 = (D("11.95") / D("22.36") - D("1")) * D("100")
fc_np_yoy_26h1 = (D("12.21") / D("17.99") - D("1")) * D("100")
fc_shrink_25q3_25ye = D("2109.26") - D("2984.46")  # 缩表 -875.20 亿
sh_dep_share_fc_liab_26h1 = D("702.00") / D("1722.32") * D("100")
sh_net_fund_to_fc_26h1 = D("702.00") - D("275.30")
sh_broad_fc_exp_26h1 = D("702.00") + D("41.98")  # 存款702亿 + 应收财务公司承兑汇票41.98亿（p.139）
fc_bill_share_26h1 = D("41.98") / D("80.67") * D("100")

check_eq("财务公司26H1营收同比(%)", Q2(fc_rev_yoy_26h1), "-46.56", "0.01")
check_eq("财务公司26H1净利同比(%)", Q2(fc_np_yoy_26h1), "-32.13", "0.01")
check_eq("财务公司25Q3->25YE缩表(亿元)", fc_shrink_25q3_25ye, "-875.20", "0.01")
check_eq("神华存款占财务公司总负债(%)", Q2(sh_dep_share_fc_liab_26h1), "40.76", "0.01")
check_eq("神华对财务公司净流动性输血(亿元)", sh_net_fund_to_fc_26h1, "426.70", "0.01")
check_eq("财务公司承兑汇票占应收票据(%)", Q2(fc_bill_share_26h1), "52.04", "0.01")
check_eq("26H1对财务公司广义总敞口(亿元)", sh_broad_fc_exp_26h1, "743.98", "0.01")
check_eq("25YE(重述)存放超750亿上限(亿元)", fc_dep_25r - D("750.00"), "61.51", "0.01")
check_eq("26H1存放超27-29新上限700亿(亿元)", fc_dep_26h1 - D("700.00"), "2.00", "0.01")

# 60亿元增资后账面价值与年化权益回报（26H1 p.146）
fc_bv_beg = D("170.22")
fc_bv_add = D("60.00")
fc_bv_eq_inc = D("4.88")
fc_bv_end = D("235.19")
check_eq("26H1财务公司长投变动核对", fc_bv_beg + fc_bv_add + fc_bv_eq_inc + D("0.09"), fc_bv_end, "0.01")
fc_ann_roe_on_avg = (fc_bv_eq_inc * D("2")) / fc_bv_end * D("100")  # 按增资后期末净账面计年化回报
check_eq("增资后财务公司股权年化账面ROE(%)", Q2(fc_ann_roe_on_avg), "4.15", "0.01")

# ==============================================================================
# 模块 4：专项储备、双准则孰低分红机制与营业外/税务异常审计
# 来源：23AR p.9/234；25H1 p.7/156；25AR p.11/236/238/245-247；26H1 p.165/171-172/229；26Q3 p.4/14
# ==============================================================================
sr_seq = {
    "23YE_orig": D("195.77"),
    "24YE_rest_hj": D("238.92"),
    "25H1_rest_hj": D("259.89"),
    "25YE_orig": D("248.28"),
    "25YE_rest11": D("324.91"),
    "26H1_rest": D("344.66"),
    "26Q3_rest": D("348.71"),
}
check_eq("并表11标的带入专项储备增量(亿元)", sr_seq["25YE_rest11"] - sr_seq["25YE_orig"], "76.63", "0.01")
check_eq("26H1专项储备母公司净增加(亿元)", D("45.81") - D("26.06"), "19.75", "0.01")
check_eq("26H1专项储备合并净增加(含MI,亿元)", D("52.31") - D("28.90"), "23.41", "0.01")

# CAS vs IFRS 归母净利与净资产剪刀差（亿元）
ifrs_cas_np_diff = {
    "FY23": D("646.25") - D("596.94"),    # +49.31
    "FY24r": D("595.44") - D("558.05"),   # +37.39
    "FY25o": D("542.18") - D("528.49"),   # +13.69
    "9M25r": D("463.36") - D("427.80"),   # +35.56
    "26H1": D("310.54") - D("287.15"),    # +23.39
    "9M26": D("473.17") - D("444.03"),    # +29.14
}
check_eq("9M26_IFRS高于CAS净利(亿元)", ifrs_cas_np_diff["9M26"], "29.14", "0.01")
ifrs_cas_ann_diff = Q2(ifrs_cas_np_diff["9M26"] * D("4") / D("3"))
check_eq("9M26年化IFRS高出CAS(亿元)", ifrs_cas_ann_diff, "38.85", "0.01")
# 按75%分红率测算“双准则孰低”锚定CAS带来的年度现金留存安全垫
div_shield_75 = Q2(ifrs_cas_ann_diff * D("0.75"))
check_eq("双准则孰低75%派息下年度现金留存护垫(亿元)", div_shield_75, "29.14", "0.01")

# 营业外与税务异常审计（亿元）
# 26H1罚没及滞纳金 7.20亿（25H1重述 0.92亿），以前年度所得税调整 10.57亿（25H1重述 0.57亿）
fine_26h1 = D("7.20")
fine_25h1 = D("0.92")
fine_yoy = (fine_26h1 / fine_25h1 - D("1")) * D("100")
tax_adj_26h1 = D("10.57")
tax_adj_25h1 = D("0.57")
tax_adj_yoy = (tax_adj_26h1 / tax_adj_25h1 - D("1")) * D("100")
nonop_exp_26h1 = D("8.20")
nonop_exp_9m26 = D("13.62")
nonop_exp_q3 = nonop_exp_9m26 - nonop_exp_26h1
compliance_tax_bleed = nonop_exp_9m26 + tax_adj_26h1  # 9M26营业外支出13.62 + 26H1以前年度税调10.57 = 24.19亿

check_eq("26H1罚没滞纳金同比(%)", Q2(fine_yoy), "682.61", "0.01")
check_eq("26H1以前年度税调同比(%)", Q2(tax_adj_yoy), "1754.39", "0.01")
check_eq("26Q3单季营业外支出(亿元)", nonop_exp_q3, "5.42", "0.01")
check_eq("26年已暴露营业外支出+补税总额(亿元)", compliance_tax_bleed, "24.19", "0.01")

# 2025AR 冲销41.18亿“煤炭资源领域专项整治”预计负债（25AR p.236/246）
check_eq("25AR冲销整治预计负债占FY25归母(%)", Q2(D("41.18") / D("528.49") * D("100")), "7.79", "0.01")

# ==============================================================================
# 模块 5：母公司单体分红韧性与全周期实业真 True FCFE 闭环
# 来源：25AR p.152-166；26H1 p.79-94/166/226；26Q3 p.17-18；立项JSON
# ==============================================================================
# 母公司单体关键比率
p_curr_assets_26h1 = D("1353.93")
p_curr_liab_26h1 = D("2602.97")
p_curr_ratio_26h1 = p_curr_assets_26h1 / p_curr_liab_26h1
p_curr_ratio_25ye = D("1155.33") / D("1470.23")
p_st_debt_26h1 = D("505.29")
p_st_share_consol = p_st_debt_26h1 / D("675.49") * D("100")
p_other_pay_26h1 = D("1909.66")
p_other_pay_25ye = D("1226.37")
p_undist_26h1 = D("1866.09")
p_undist_25ye = D("1970.03")
ann_div_ref = D("435.96")  # 25末期 223.40 + 26中期 212.56
p_undist_cover = p_undist_26h1 / ann_div_ref

check_eq("母公司26H1流动比率(x)", Q2(p_curr_ratio_26h1), "0.52", "0.01")
check_eq("母公司25YE流动比率(x)", Q2(p_curr_ratio_25ye), "0.79", "0.01")
check_eq("母公司短借占合并短借(%)", Q2(p_st_share_consol), "74.80", "0.01")
check_eq("母公司其他应付款半年增量(亿元)", p_other_pay_26h1 - p_other_pay_25ye, "683.29", "0.01")
check_eq("母公司未分配利润对436亿年分红覆盖倍数(x)", Q2(p_undist_cover), "4.28", "0.01")
check_eq("合并未分配利润扣子公司盈余公积后余额(26H1,亿元)", D("2261.81") - D("398.25"), "1863.56", "0.01")

# 实业真 True FCFE 序列（100%对齐立项JSON）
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

# 轨道 A (法定拼接 TTM: FY25原 - 9M25原 + 9M26重述)
ocf_25q4_o = D("750.59") - D("652.53")     # 98.06
capex_25q4_o = D("483.98") - D("305.11")   # 178.87
int_25q4_o = D("23.85") - D("18.38")       # 5.47
mi_div_25q4_o = D("205.88") - D("162.55")  # 43.33
fcf_ttm_a, fcfe_ttm_a = calc_fcfe(ocf_25q4_o + D("927.00"), capex_25q4_o + D("471.81"),
                                  int_25q4_o + D("35.81"), mi_div_25q4_o + D("61.69"), "7.80")
# 轨道 B (新神华9M26×4/3年化)
ocf_ttm_b = Q2(D("927.00") * D("4") / D("3"))
capex_ttm_b = Q2(D("471.81") * D("4") / D("3"))
fcf_ttm_b = Q2(fcf_9m26 * D("4") / D("3"))
fcfe_ttm_b = Q2(fcfe_9m26 * D("4") / D("3"))

check_eq("FY23 True FCFE", fcfe_23, "427.97", "0.01")
check_eq("FY24(重述) True FCFE", fcfe_24r, "429.45", "0.01")
check_eq("FY25(原) True FCFE", fcfe_25o, "30.84", "0.01")
check_eq("26H1 True FCFE", fcfe_26h1, "217.13", "0.01")
check_eq("9M26 True FCFE", fcfe_9m26, "351.84", "0.01")
check_eq("轨道A_TTM True FCFE", fcfe_ttm_a, "220.28", "0.02")
check_eq("轨道B_新神华年化True FCFE", fcfe_ttm_b, "469.12", "0.02")

# 准格尔能源一次性大额派现对 FY25 少数股东股利的影响（25AR p.257）
zge_mi_div_25 = D("141.91")
zge_mi_share_25 = zge_mi_div_25 / D("205.88") * D("100")
check_eq("2025年准格尔能源向MI宣告分红占合并MI派现(%)", Q2(zge_mi_share_25), "68.93", "0.01")

# 9M26 净现比与分红覆盖度
ocf_np_26h1 = D("546.64") / D("355.20")
ocf_np_9m26 = D("927.00") / D("545.55")
fcfe_div_cov_b = fcfe_ttm_b / ann_div_ref
check_eq("26H1净现比(OCF/净利润)", Q2(ocf_np_26h1), "1.54", "0.01")
check_eq("9M26净现比(OCF/净利润)", Q2(ocf_np_9m26), "1.70", "0.01")
check_eq("轨道B_TrueFCFE对年度分红覆盖倍数(x)", Q2(fcfe_div_cov_b), "1.08", "0.01")
# 常态化少数股东股利调整（95亿/年替代9M26年化82.25亿）下的归一化 True FCFE
fcfe_norm_b = ocf_ttm_b - capex_ttm_b - D("47.75") - D("95.00") - D("7.80")
check_eq("常态MI股利95亿校准后新神华TrueFCFE(亿元)", Q2(fcfe_norm_b), "456.37", "0.05")
check_eq("校准后TrueFCFE对年度分红覆盖倍数(x)", Q2(fcfe_norm_b / ann_div_ref), "1.05", "0.01")

# ==============================================================================
# 模块 6：两大 4x4 条件敏感性矩阵（2027E 降债vs分红约束；债务置换与利率敏感度）
# ==============================================================================
# 矩阵 A：2027E 现金 Capex (450/600/750/900) x 现金分红率 (65%/70%/75%/80%)
# 基准锚：2027E OCF = 1236.00亿（9M26年化），固定扣减 = 150.55亿（利息47.75+MI股利95.00+租赁7.80）-> 即简化固定扣减151.00亿（对齐立项矩阵B）
# 归母净利润基准 = 592.04亿；起初净负债 = 备考口径II 540.47亿；EBITDA锚 = 1277.92亿（9M26年化）
base_ocf = D("1236.00")
fixed_drain = D("151.00")
base_np = D("592.04")
start_nd2 = nd2_pf  # 540.47
ebitda_anchor = D("1277.92")

capex_tiers = [D("450"), D("600"), D("750"), D("900")]
payout_tiers = [D("0.65"), D("0.70"), D("0.75"), D("0.80")]

matrix_a = []
for cx in capex_tiers:
    row = []
    fcfe_c = base_ocf - cx - fixed_drain
    for pr in payout_tiers:
        div_c = Q2(base_np * pr)
        net_delev = fcfe_c - div_c  # >0 表示净降债，<0 表示资金缺口须增债或耗现金
        end_nd2 = start_nd2 - net_delev
        nd_ebitda = end_nd2 / ebitda_anchor
        row.append({
            "capex_yi": str(cx),
            "payout_pct": str(int(pr * 100)),
            "true_fcfe_yi": str(Q2(fcfe_c)),
            "div_yi": str(div_c),
            "net_delev_yi": str(Q2(net_delev)),
            "end_nd2_yi": str(Q2(end_nd2)),
            "nd_ebitda_x": str(Q2(nd_ebitda)),
        })
    matrix_a.append(row)

# 验证基准情景 (Capex 600亿, 分红率 75%)
check_eq("矩阵A_(600亿Capex,75%分红)TrueFCFE", matrix_a[1][2]["true_fcfe_yi"], "485.00", "0.01")
check_eq("矩阵A_(600亿Capex,75%分红)年度净降债", matrix_a[1][2]["net_delev_yi"], "40.97", "0.01")
check_eq("矩阵A_(600亿Capex,75%分红)27YE净负债", matrix_a[1][2]["end_nd2_yi"], "499.50", "0.01")
# 验证重投情景 (Capex 750亿, 分红率 75%)
check_eq("矩阵A_(750亿Capex,75%分红)资金缺口", matrix_a[2][2]["net_delev_yi"], "-109.03", "0.01")
check_eq("矩阵A_(750亿Capex,75%分红)27YE净负债", matrix_a[2][2]["end_nd2_yi"], "649.50", "0.01")

# 矩阵 B：2027E 债务置换与利率敏感度矩阵
# 综合有息融资利率 (2.0% / 2.5% / 3.0% / 3.5%) x 2027平均有息债规模 (1200 / 1500 / 1800 / 2100 亿)
# 假设平均可用生息现金 = 1000亿，存款收益率 1.50%（收入15.00亿），实际税率 21.6%，归母留存率 81.4%（1 - MI占净利18.6%），基准净财务利息(9M26年化) = 35.81*4/3 - 16.17*4/3 = 47.75 - 21.56 = 26.19亿
rate_tiers = [D("0.020"), D("0.025"), D("0.030"), D("0.035")]
debt_tiers = [D("1200"), D("1500"), D("1800"), D("2100")]
cash_int_inc_base = D("15.00")
net_int_anchor = D("26.19")
after_tax_parent_factor = (D("1") - D("0.216")) * (D("1") - D("0.186"))  # 0.638176

matrix_b = []
for rt in rate_tiers:
    row = []
    for db in debt_tiers:
        gross_int = db * rt
        net_int = gross_int - cash_int_inc_base
        np_delta = -(net_int - net_int_anchor) * after_tax_parent_factor
        icr = ebitda_anchor / gross_int
        row.append({
            "rate_pct": str(Q1(rt * D("100"))),
            "debt_yi": str(db),
            "gross_int_yi": str(Q2(gross_int)),
            "net_int_yi": str(Q2(net_int)),
            "parent_np_delta_yi": str(Q2(np_delta)),
            "ebitda_icr_x": str(Q1(icr)),
        })
    matrix_b.append(row)

check_eq("矩阵B_(2.5%,1500亿债)毛利息(亿元)", matrix_b[1][1]["gross_int_yi"], "37.50", "0.01")
check_eq("矩阵B_(2.5%,1500亿债)EBITDA保障倍数(x)", matrix_b[1][1]["ebitda_icr_x"], "34.1", "0.1")
check_eq("矩阵B_(3.5%,2100亿债)归母净利影响(亿元)", matrix_b[3][3]["parent_np_delta_yi"], "-20.62", "0.05")

# ==============================================================================
# 汇总检查与 JSON 导出
# ==============================================================================
total_checks = len(checks)
passed = sum(1 for c in checks if c["ok"])
failed = total_checks - passed

print(f"=== 第 3 章复算校验汇总: {passed}/{total_checks} 通过, {failed} 失败 ===")
for c in checks:
    if not c["ok"]:
        print("FAIL:", c)

assert failed == 0, f"存在 {failed} 项校验未通过！"

out = {
    "meta": {
        "company": "中国神华 (601088.SH / 01088.HK)",
        "chapter": "第 3 章：资产负债表排雷、财务公司审计与实业真 True FCFE",
        "benchmark_date": "2026-12-24",
        "total_checks": total_checks,
        "passed": passed,
        "failed": failed,
    },
    "balance_sheet_and_net_debt": {
        "cash_25o_tot_yi": str(cash_25o_tot),
        "cash_25r_tot_yi": str(cash_25r_tot),
        "cash_26h1_tot_yi": str(cash_26h1_tot),
        "cash_26q3_rpt_yi": str(cash_26q3_rpt),
        "cash_pf_2612_yi": str(cash_pf_2612),
        "avail_cash_pf_yi": str(avail_cash_pf),
        "cce_26h1_yi": str(cce_26h1),
        "cce_26q3_yi": str(cce_26q3),
        "cce_pf_est_yi": str(cce_pf_est),
        "restr_cash_26h1_yi": str(restr_26h1),
        "debt_t1_25o_yi": str(debt_t1_25o),
        "debt_t1_25r_yi": str(debt_t1_25r),
        "debt_t1_26h1_yi": str(debt_t1_26h1),
        "debt_t1_26q3_yi": str(debt_t1_26q3),
        "nonfin_26q3_yi": str(nonfin_26q3),
        "nd1_pf_yi": str(nd1_pf),
        "nd2_25o_yi": str(nd2_25o),
        "nd2_25r_yi": str(nd2_25r),
        "nd2_26h1_yi": str(nd2_26h1),
        "nd2_26q3_yi": str(nd2_26q3),
        "nd2_pf_yi": str(nd2_pf),
        "nd3_pf_yi": str(nd3_pf),
        "factoring_26h1_yi": str(fac_26h1),
        "factoring_26q3_est_yi": str(fac_26q3_est),
        "nd2_plus_pf_low_yi": str(nd2_plus_pf_low),
        "nd3_plus_pf_low_yi": str(nd3_plus_pf_low),
        "bv_pf_2612_yi": str(bv_pf_2612),
        "debt_ratio_26q3_pct": str(Q2(debt_ratio_26q3)),
        "debt_ratio_pf_pct": str(Q2(debt_ratio_pf)),
    },
    "debt_wall_and_rates": {
        "bk_26h1_tot_yi": str(bk_26h1_tot),
        "bk_26h1_lt1y_yi": str(bk_26h1_lt1y),
        "sh_lt1y_26h1_pct": str(Q2(sh_lt1y_26h1_pct)),
        "sh_lt1y_25r_pct": str(Q2(sh_lt1y_25r_pct)),
        "unsecured_26h1_pct": str(Q2(unsecured_26h1 / bk_26h1_tot * D("100"))),
        "cf_wall_1y_yi": str(cf_wall_1y),
        "fin_wall_1y_yi": str(fin_wall_1y),
        "fin_wall_tot_yi": str(fin_wall_tot),
        "int_gross_26h1_yi": str(int_gross_26h1),
        "int_cap_26h1_yi": str(int_cap_26h1),
        "implied_cost_ann_pct": str(Q2(implied_cost_ann_pct)),
        "cash_yield_ann_pct": str(Q2(cash_yield_ann_pct)),
        "bond_reg_tot_yi": str(bond_reg_tot),
        "bond_vs_st_26q3_pct": str(Q2(bond_vs_st_26q3)),
        "bond_vs_parent_st_pct": str(Q2(bond_vs_parent_st)),
        "fx_debt_tot_26h1_yi": str(fx_debt_tot_26h1),
        "cap_commit_26h1_yi": str(cap_commit_26h1),
        "restr_assets_26h1_yi": str(restr_assets_26h1),
    },
    "finance_company": {
        "fc_rev_yoy_26h1_pct": str(Q2(fc_rev_yoy_26h1)),
        "fc_np_yoy_26h1_pct": str(Q2(fc_np_yoy_26h1)),
        "fc_shrink_25q3_25ye_yi": str(fc_shrink_25q3_25ye),
        "sh_dep_26h1_yi": str(fc_dep_26h1),
        "sh_loan_26h1_yi": str(D("275.30")),
        "sh_dep_share_fc_liab_pct": str(Q2(sh_dep_share_fc_liab_26h1)),
        "sh_net_fund_to_fc_yi": str(sh_net_fund_to_fc_26h1),
        "sh_broad_fc_exp_26h1_yi": str(sh_broad_fc_exp_26h1),
        "fc_ann_roe_on_avg_pct": str(Q2(fc_ann_roe_on_avg)),
    },
    "special_reserve_and_tax": {
        "sr_seq_yi": {k: str(v) for k, v in sr_seq.items()},
        "ifrs_cas_np_diff_yi": {k: str(v) for k, v in ifrs_cas_np_diff.items()},
        "ifrs_cas_ann_diff_yi": str(ifrs_cas_ann_diff),
        "div_shield_75_yi": str(div_shield_75),
        "fine_26h1_yi": str(fine_26h1),
        "fine_yoy_pct": str(Q2(fine_yoy)),
        "tax_adj_26h1_yi": str(tax_adj_26h1),
        "tax_adj_yoy_pct": str(Q2(tax_adj_yoy)),
        "nonop_exp_9m26_yi": str(nonop_exp_9m26),
        "nonop_exp_q3_yi": str(nonop_exp_q3),
        "compliance_tax_bleed_yi": str(compliance_tax_bleed),
    },
    "parent_and_fcfe": {
        "p_curr_ratio_26h1": str(Q2(p_curr_ratio_26h1)),
        "p_curr_ratio_25ye": str(Q2(p_curr_ratio_25ye)),
        "p_st_share_consol_pct": str(Q2(p_st_share_consol)),
        "p_other_pay_delta_yi": str(p_other_pay_26h1 - p_other_pay_25ye),
        "p_undist_cover_x": str(Q2(p_undist_cover)),
        "fcfe_fy23_yi": str(fcfe_23),
        "fcfe_fy24r_yi": str(fcfe_24r),
        "fcfe_fy25o_yi": str(fcfe_25o),
        "fcfe_26h1_yi": str(fcfe_26h1),
        "fcfe_9m26_yi": str(fcfe_9m26),
        "fcfe_ttm_a_yi": str(fcfe_ttm_a),
        "fcfe_ttm_b_yi": str(fcfe_ttm_b),
        "fcfe_norm_b_yi": str(Q2(fcfe_norm_b)),
        "fcfe_div_cov_b_x": str(Q2(fcfe_div_cov_b)),
    },
    "matrices": {
        "matrix_a_delev_vs_div": matrix_a,
        "matrix_b_rates_vs_debt": matrix_b,
    },
    "checks": checks,
}

out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "中国神华_第三章资产负债表财务公司与TrueFCFE复算_20261227.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(f"已写入结构化底账 JSON: {out_path}")
