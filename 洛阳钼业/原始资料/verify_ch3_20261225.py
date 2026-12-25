#!/usr/bin/env python3
"""
洛阳钼业（603993.SH / 03993.HK）第 3 章 28 位 Decimal 零残差复算与校验脚本
主题：资产负债表排雷、9M26 OCF 背离破案、2027-01 $12 亿 CB 兑付、IXM 贸易融资拆壳与 True FCFE 审计
基准截面：2026-12-24（沿用立项与第 1–2 章冻结锚：A 股 12.520 元 / H 股 11.310 港元 = 9.6751 元）
输出：洛阳钼业_第三章资产负债表OCF背离可转债IXM拆壳与TrueFCFE复算_20261225.json
说明：纯标准库、无外部包/临时目录依赖；仅供研究核验，不设目标价、不赋主观概率。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")
E4 = D("10000")


def r(val, ndigits=4):
    q = D("1") if ndigits == 0 else D("1." + "0" * ndigits)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, ndigits=4):
    return float(r(val, ndigits))


def pct(num, den, ndigits=2):
    return r((num / den) * D("100"), ndigits)


passed = 0
failed = 0
checks = []


def check_eq(name, a, b, tol=D("0.02")):
    global passed, failed
    diff = abs(a - b)
    ok = diff <= tol
    checks.append({"name": name, "ok": ok, "diff": str(diff)})
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: a={a} b={b} diff={diff} tol={tol}")


def check_true(name, cond, detail=""):
    global passed, failed
    checks.append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: {detail}")


# ============================================================
# 1. 冻结截面锚（2026-12-24）
# ============================================================
px_a = D("12.520")
px_h_hkd = D("11.310")
fx_usd = D("6.7040")       # CFETS 2026-12-24 USD/CNY
fx_hkd = D("0.85545")      # CFETS 2026-12-24 HKD/CNY
px_h_cny = px_h_hkd * fx_hkd

shares_a_issued = D("17460842176")
shares_a_treasury = D("57686300")  # 截至 2026-12-22 翌日披露报表
shares_a_ex_tr = shares_a_issued - shares_a_treasury
shares_h_issued = D("3933468000")
shares_total = shares_a_issued + shares_h_issued
shares_ex_tr = shares_total - shares_a_treasury

mv_a_yi = px_a * shares_total / E8
mv_h_yi = px_h_cny * shares_total / E8
mv_mix_yi = (px_a * shares_a_issued + px_h_cny * shares_h_issued) / E8

check_eq("锚点-总股本(股)", shares_total, D("21394310176"), D("0"))
check_eq("锚点-A股全口径总市值(亿)", r(mv_a_yi, 2), D("2678.57"), D("0.01"))
check_eq("锚点-H股全口径总市值(亿)", r(mv_h_yi, 2), D("2069.93"), D("0.01"))

# ============================================================
# 2. 四项伪鬼故事清场与受限资产/浮息/商誉核验（25AR / 26H1 / 26Q3）
# ============================================================
# 2.1 永续债 & 其他权益工具
other_eq_24ye = D("1000000000.00")
perp_redeem_25 = D("1000000000.00")  # 25AR p.184 赎回永续债 10 亿
other_eq_25ye = D("0")
other_eq_26h1 = D("292087876.54")    # 26H1 p.172：100% 为 2027 CB 权益部分
other_eq_26q3 = D("292087876.54")    # 26Q3 p.13：其中：可转换债券 292,087,876.54 元

# 2.2 商誉（全部系历史巴西磷业务，26H1 p.152 & 26Q3 p.12）
gw_gross_26h1 = D("643842048.66")
gw_imp_26h1 = D("230207658.47")
gw_net_26h1 = gw_gross_26h1 - gw_imp_26h1
gw_net_26q3 = D("409030962.33")
check_eq("商誉26H1净值闭合(元)", gw_net_26h1, D("413634390.19"), D("0.01"))

# 2.3 预计负债（26H1 p.169 & 26Q3 p.13）
prov_rehab_25ye = D("2424110303.80")
prov_lit_25ye = D("331781251.83")
prov_25ye = prov_rehab_25ye + prov_lit_25ye
prov_rehab_26h1 = D("2793832043.47")
prov_lit_26h1 = D("440362925.16")
prov_26h1 = prov_rehab_26h1 + prov_lit_26h1
prov_26q3 = D("2999992968.24")
anglo_indemnity_26h1 = D("121203079.99")   # 26H1 p.157 补偿性资产（英美资源）
brazil_lit_deposit_26h1 = D("222169997.90") # 26H1 p.157 巴西诉讼保证金

check_eq("预计负债25YE闭合(元)", prov_25ye, D("2755891555.63"), D("0.01"))
check_eq("预计负债26H1闭合(元)", prov_26h1, D("3234194968.63"), D("0.01"))

# 2.4 受限资产（25AR p.167 & 26H1 p.158）
rest_25ye = {
    "cash": D("1341354428.30"),
    "hft_fa": D("2493103760.53"),
    "inv": D("11666765279.47"),
    "due1y_nc": D("660000000.00"),
    "tot": D("16161223468.30"),
}
rest_26h1 = {
    "cash": D("2087391271.84"),
    "hft_fa": D("0"),
    "inv": D("9963733719.00"),
    "due1y_nc": D("280000000.00"),
    "tot": D("12331124990.84"),
}
check_eq("受限资产25YE加总闭合(元)", rest_25ye["cash"] + rest_25ye["hft_fa"] + rest_25ye["inv"] + rest_25ye["due1y_nc"], rest_25ye["tot"], D("0.01"))
check_eq("受限资产26H1加总闭合(元)", rest_26h1["cash"] + rest_26h1["hft_fa"] + rest_26h1["inv"] + rest_26h1["due1y_nc"], rest_26h1["tot"], D("0.01"))

# 受限现金明细（26H1 p.130）
rest_cash_26h1_items = D("99985375.57") + D("739759025.10") + D("1150000000.00") + D("97646871.17")
check_eq("26H1受限货币资金明细闭合(元)", rest_cash_26h1_items, rest_26h1["cash"], D("0.01"))

# 2.5 浮息借款与利率敏感性（26H1 p.159, 166, 200）
bank_loans_26h1 = D("35860970221.23") + D("1608537976.53") + D("598000000.00")
float_loans_26h1 = D("8135419000")  # 26H1 p.200：浮动利率借款余额 8,135,419 千元
float_share_26h1 = pct(float_loans_26h1, bank_loans_26h1, 2)
rate_50bp_impact = float_loans_26h1 * D("0.005")
check_eq("26H1浮息+50bp税前影响(元)", r(rate_50bp_impact, 0), D("40677095"), D("1000"))

# ============================================================
# 3. 四期全口径债务分层（经典口径 vs 剔 Gécamines 纯金融口径）与非债义务
# ============================================================
# 精确元值（25AR, 26H1 p.73-74/166/170, 26Q3 p.11-13）
bs_raw = {
    "24YE": {
        "cash": D("30427258389.26"), "cash_eq": D("27280717697.81"),
        "hft_fa": D("6509905551.61"), "deriv_a": D("1393127738.63"), "other_ca": D("2929115294.46"),
        "inv": D("29878326307.04"), "lt_inv": D("7224831357.59"), "tot_assets": D("170236431691.82"),
        "st_debt": D("13960237085.28"), "hft_fl": D("2835872062.19"), "deriv_l": D("1454738253.36"),
        "due1y": D("6210958935.89"), "due1y_gecamines": D("704962821.28"),
        "other_cl": D("830355325.34"), "cb_book": D("0"), "cb_face": D("0"),
        "lt_debt": D("9333840115.73"), "bond": D("0"), "lease": D("136870676.80"),
        "other_ncl": D("19374952854.42"), "tot_liab": D("84294195547.05"),
        "eq_attr": D("71022993716.51"), "mi_eq": D("14919242428.26"), "tot_eq": D("85942236144.77"),
    },
    "25YE": {
        "cash": D("33563955852.45"), "cash_eq": D("30682025424.15"),
        "hft_fa": D("13642641515.48"), "deriv_a": D("1845993109.55"), "other_ca": D("10234292119.94"),
        "inv": D("40600637422.42"), "lt_inv": D("7053870748.59"), "tot_assets": D("200932364610.99"),
        "st_debt": D("27128885828.23"), "hft_fl": D("8184442794.65"), "deriv_l": D("10425800911.43"),
        "due1y": D("3488014284.30"), "due1y_gecamines": D("739031450.82"),
        "other_cl": D("969249337.52"), "cb_book": D("0"), "cb_face": D("0"),
        "lt_debt": D("1166200000.00"), "bond": D("0"), "lease": D("91437311.92"),
        "other_ncl": D("18911536415.76"), "tot_liab": D("101145637570.27"),
        "eq_attr": D("82435342286.07"), "mi_eq": D("17351384754.65"), "tot_eq": D("99786727040.72"),
    },
    "26H1": {
        "cash": D("42522841070.39"), "cash_eq": D("39485449798.55"),
        "hft_fa": D("16087665708.02"), "deriv_a": D("2940310572.93"), "other_ca": D("10075883617.70"),
        "inv": D("45109226337.46"), "lt_inv": D("6838211809.73"), "tot_assets": D("227735726807.97"),
        "st_debt": D("35860970221.23"), "hft_fl": D("9161412127.65"), "deriv_l": D("6194704488.28"),
        "due1y": D("2515189966.83"), "due1y_gecamines": D("744419126.07"),
        "other_cl": D("9377541928.36"), "cb_book": D("7959231885.35"), "cb_face": D("1200000000") * fx_usd,
        "lt_debt": D("598000000.00"), "bond": D("0"), "lease": D("104906825.29"),
        "other_ncl": D("17778209237.93"), "tot_liab": D("118782407889.70"),
        "eq_attr": D("90000000000"),  # 注：26H1 权益明细未用，改核负债+资产总额
        "tot_eq": D("108953318918.27"),
    },
    "26Q3": {
        "cash": D("45058144716.75"), "cash_eq": D("42186334731.50"),
        "hft_fa": D("22611981245.24"), "deriv_a": D("4356512618.27"), "other_ca": D("7409846166.69"),
        "inv": D("53996444436.44"), "lt_inv": D("6760806585.85"), "tot_assets": D("246010188276.35"),
        "st_debt": D("46642578315.11"), "hft_fl": D("9775035159.88"), "deriv_l": D("8181356505.76"),
        "due1y": D("2231197486.94"), "due1y_gecamines": D("744419126.07"),  # 季报未单拆，沿用 26H1 应计当期
        "other_cl": D("9849473681.82"), "cb_book": D("8044800000.00"), "cb_face": D("1200000000") * fx_usd,
        "lt_debt": D("296000000.00"), "bond": D("1500000000.00"), "lease": D("153811057.29"),
        "other_ncl": D("17323165749.77"), "tot_liab": D("131242053140.33"),
        "eq_attr": D("94747813361.63"), "mi_eq": D("20020321774.39"), "tot_eq": D("114768135136.02"),
    },
}

check_eq("BS[26H1] A=L+E", bs_raw["26H1"]["tot_liab"] + bs_raw["26H1"]["tot_eq"], bs_raw["26H1"]["tot_assets"], D("1.0"))
check_eq("BS[26Q3] A=L+E", bs_raw["26Q3"]["tot_liab"] + bs_raw["26Q3"]["tot_eq"], bs_raw["26Q3"]["tot_assets"], D("1.0"))

debt_summary = {}
for per, b in bs_raw.items():
    cb_use = b["cb_book"] if per != "26Q3" else b["cb_face"]
    classic_st = b["st_debt"] + b["due1y"] + cb_use
    classic_lt = b["lt_debt"] + b["bond"] + b["lease"]
    classic_tot = classic_st + classic_lt

    pure_st = classic_st - b["due1y_gecamines"]
    pure_tot = classic_tot - b["due1y_gecamines"]

    net_classic_cash = classic_tot - b["cash"]
    net_classic_eq = classic_tot - b["cash_eq"]
    net_pure_cash = pure_tot - b["cash"]

    debt_summary[per] = {
        "classic_st_yi": classic_st / E8,
        "classic_lt_yi": classic_lt / E8,
        "classic_tot_yi": classic_tot / E8,
        "classic_st_pct": pct(classic_st, classic_tot, 2),
        "pure_st_yi": pure_st / E8,
        "pure_tot_yi": pure_tot / E8,
        "pure_st_pct": pct(pure_st, pure_tot, 2),
        "net_classic_cash_yi": net_classic_cash / E8,
        "net_classic_eq_yi": net_classic_eq / E8,
        "net_pure_cash_yi": net_pure_cash / E8,
        "cash_to_classic_st": b["cash"] / classic_st,
        "casheq_to_classic_st": b["cash_eq"] / classic_st,
        "cash_to_pure_st": b["cash"] / pure_st,
        "lev_pct": pct(b["tot_liab"], b["tot_assets"], 2),
    }

check_eq("经典债24YE(亿)", r(debt_summary["24YE"]["classic_tot_yi"], 2), D("296.42"), D("0.01"))
check_eq("经典债25YE(亿)", r(debt_summary["25YE"]["classic_tot_yi"], 2), D("318.75"), D("0.01"))
check_eq("经典债26H1(亿)", r(debt_summary["26H1"]["classic_tot_yi"], 2), D("470.38"), D("0.01"))
check_eq("经典债26Q3(亿)", r(debt_summary["26Q3"]["classic_tot_yi"], 2), D("588.68"), D("0.01"))
check_eq("26Q3经典短债占比(%)", debt_summary["26Q3"]["classic_st_pct"], D("96.69"), D("0.01"))
check_eq("26H1纯金融债(亿)", r(debt_summary["26H1"]["pure_tot_yi"], 2), D("462.94"), D("0.01"))
check_eq("26Q3纯金融债估(亿)", r(debt_summary["26Q3"]["pure_tot_yi"], 2), D("581.24"), D("0.01"))
check_eq("26Q3经典净债(扣货币,亿)", r(debt_summary["26Q3"]["net_classic_cash_yi"], 2), D("138.10"), D("0.01"))
check_eq("26Q3经典净债(扣等价物,亿)", r(debt_summary["26Q3"]["net_classic_eq_yi"], 2), D("166.82"), D("0.01"))
check_eq("26Q3资产负债率(%)", debt_summary["26Q3"]["lev_pct"], D("53.35"), D("0.01"))

# 非金融类债与或有义务台账（26H1 p.159-160, 165, 170）
other_ncl_26h1 = {
    "contract_liab_lt": D("10540270406.12"),
    "metal_stream_lt": D("6285147535.19"),
    "metal_stream_total": D("6563914668.92"),  # 含一年内 2.79 亿（注：或计入其他流动/预提/一年内）
    "gecamines_lt": D("949722319.73"),
    "gecamines_1y": D("744419126.07"),
    "other": D("3068976.89"),
}
check_eq("26H1其他非流动负债闭合(元)", other_ncl_26h1["contract_liab_lt"] + other_ncl_26h1["metal_stream_lt"] + other_ncl_26h1["gecamines_lt"] + other_ncl_26h1["other"], bs_raw["26H1"]["other_ncl"], D("1.0"))
gecamines_pv_26h1 = other_ncl_26h1["gecamines_lt"] + other_ncl_26h1["gecamines_1y"]
gecamines_pv_25ye = D("1631631548.01") + D("739031450.82")
check_eq("26H1 Gécamines剩余PV(亿)", r(gecamines_pv_26h1 / E8, 2), D("16.94"), D("0.01"))
check_eq("25YE Gécamines剩余PV(亿)", r(gecamines_pv_25ye / E8, 2), D("23.71"), D("0.01"))

odin_opt_deriv_25ye = D("1522779755.59")
odin_opt_deriv_26h1 = D("1429113357.81")
brazil_contingent_26h1 = D("270003681.00")
brazil_contingent_cap = D("115000000") * fx_usd
brazil_contingent_extra = brazil_contingent_cap - brazil_contingent_26h1

# 未折现合同负债到期（26H1 p.203，单位千元）
undisc_1y = D("75337933")
undisc_1_2y = D("1522639")
undisc_2_5y = D("202437")
undisc_5y_plus = D("5342")
undisc_tot = undisc_1y + undisc_1_2y + undisc_2_5y + undisc_5y_plus
check_eq("26H1未折现金融负债闭合(千元)", undisc_tot, D("77068351"), D("0"))
undisc_1y_pct = pct(undisc_1y, undisc_tot, 2)
check_eq("26H1一年内未折现负债占比(%)", undisc_1y_pct, D("97.75"), D("0.01"))

# ============================================================
# 4. IXM 贸易流动性拆壳与 RMI 调整后净负债（Glencore 口径）
# ============================================================
# 26H1 交易性金融资产剥壳（26H1 p.131）：
hft_fa_26h1 = {
    "ixm_ar_fvtpl": D("10139087653.03"),
    "struct_dep": D("300055479.45"),
    "wealth_mgmt": D("1003983525.69"),
    "fund_prod": D("3585741124.74"),
    "other": D("1058797925.11"),
}
check_eq("26H1交易性FA闭合(元)", sum(hft_fa_26h1.values()), bs_raw["26H1"]["hft_fa"], D("1.0"))
pure_fin_hft_26h1 = bs_raw["26H1"]["hft_fa"] - hft_fa_26h1["ixm_ar_fvtpl"]
hft_ar_share_26h1 = pct(hft_fa_26h1["ixm_ar_fvtpl"], bs_raw["26H1"]["hft_fa"], 2)
check_eq("26H1交易性FA中IXM应收占比(%)", hft_ar_share_26h1, D("63.02"), D("0.01"))

hft_fa_25ye = {
    "ixm_ar_fvtpl": D("11533125889.19"),
    "fin_wealth": D("13642641515.48") - D("11533125889.19"),
}

# IXM 存货（25AR p.152 & 26H1 p.138-139）
ixm_inv = {
    "25YE": {"fvtpl": D("14097857397.62"), "cost": D("6235833536.30")},
    "26H1": {"fvtpl": D("12034205465.46"), "cost": D("6269079532.82")},
}
ixm_inv_tot_25ye = ixm_inv["25YE"]["fvtpl"] + ixm_inv["25YE"]["cost"]
ixm_inv_tot_26h1 = ixm_inv["26H1"]["fvtpl"] + ixm_inv["26H1"]["cost"]
check_eq("25YE IXM双口径贸易存货(亿)", r(ixm_inv_tot_25ye / E8, 2), D("203.34"), D("0.01"))
check_eq("26H1 IXM双口径贸易存货(亿)", r(ixm_inv_tot_26h1 / E8, 2), D("183.03"), D("0.01"))

# 衍生品保证金（24YE / 25YE / 26H1，25AR p.153 & 26H1 p.140）
deriv_margin_24ye = D("1764513234.39")
deriv_margin_25ye = D("8671855078.73")
deriv_margin_26h1 = D("6935760037.31")
margin_jump_25_pct = (deriv_margin_25ye / deriv_margin_24ye - 1) * 100
check_eq("25YE保证金较24YE暴增(%)", r(margin_jump_25_pct, 1), D("391.5"), D("0.2"))

# 净贸易高流动性营运资本（Net Trading Liquid WC）
trade_assets_25ye = ixm_inv_tot_25ye + hft_fa_25ye["ixm_ar_fvtpl"] + deriv_margin_25ye + bs_raw["25YE"]["deriv_a"]
trade_liab_25ye = bs_raw["25YE"]["hft_fl"] + (bs_raw["25YE"]["deriv_l"] - odin_opt_deriv_25ye)
net_trade_wc_25ye = trade_assets_25ye - trade_liab_25ye

trade_assets_26h1 = ixm_inv_tot_26h1 + hft_fa_26h1["ixm_ar_fvtpl"] + deriv_margin_26h1 + (bs_raw["26H1"]["deriv_a"] + D("46003777.96"))
trade_liab_26h1 = (bs_raw["26H1"]["hft_fl"] - brazil_contingent_26h1) + (bs_raw["26H1"]["deriv_l"] - odin_opt_deriv_26h1)
net_trade_wc_26h1 = trade_assets_26h1 - trade_liab_26h1

check_eq("25YE净贸易流动WC(亿)", r(net_trade_wc_25ye / E8, 2), D("252.98"), D("0.02"))
check_eq("26H1净贸易流动WC(亿)", r(net_trade_wc_26h1 / E8, 2), D("247.07"), D("0.02"))

# RMI 调整后净负债（26H1 精确核对）
# 经典净负债 45.15 亿（纯金融 37.71 亿），减 纯金融理财 59.49 亿，再减 RMI 贸易存货
rmi_nd_26h1_100 = debt_summary["26H1"]["net_classic_cash_yi"] - pure_fin_hft_26h1 / E8 - ixm_inv_tot_26h1 / E8
rmi_nd_26h1_80 = debt_summary["26H1"]["net_classic_cash_yi"] - pure_fin_hft_26h1 / E8 - (ixm_inv_tot_26h1 * D("0.8")) / E8
rmi_nd_26h1_fvtpl_only = debt_summary["26H1"]["net_classic_cash_yi"] - pure_fin_hft_26h1 / E8 - ixm_inv["26H1"]["fvtpl"] / E8
check_true("26H1 RMI调整后全口径均为净现金", rmi_nd_26h1_100 < 0 and rmi_nd_26h1_80 < 0 and rmi_nd_26h1_fvtpl_only < 0)

# ============================================================
# 5. 2027-01 $12 亿 CB、26Q3-Q4 科创债破案与流动性墙
# ============================================================
cb_principal_usd = D("1200000000")
cb_net_usd = D("1187500000")
cb_face_cny = cb_principal_usd * fx_usd
cb_conv_init = D("28.03")
cb_conv_adj = D("27.55")
cb_otm_pct = (px_h_hkd / cb_conv_adj - D("1")) * D("100")
cb_parity_up_pct = (cb_conv_adj / px_h_hkd - D("1")) * D("100")
cb_shares_adj = D("339554265")  # 26H1 p.171 & 20260514 公告

check_eq("2027 CB深度价外程度(%)", r(cb_otm_pct, 2), D("-58.95"), D("0.01"))
check_eq("2027 CB平价需上涨(%)", r(cb_parity_up_pct, 2), D("143.59"), D("0.01"))

# 26Q3 应付债券 15 亿（2026-09 第一期科创债 15 亿 @ 1.58%）+ 26Q4 第二期 15 亿 @ 1.50%
scibond_reg_quota = D("80")
scibond_tranche1 = D("15.00")   # 2026-09, 3+2Y, 1.58%
scibond_tranche2 = D("15.00")   # 2026-10, 3+2Y, 1.50%
scibond_rem_quota = scibond_reg_quota - scibond_tranche1 - scibond_tranche2

# 26Q3 境内现金与境外现金对比（用 26H1 境外比例 57.81% 与绝对额 245.83 亿核对 CB 覆盖）
overseas_cash_26h1 = D("24583180252.95")  # 26H1 p.130
overseas_cash_share_26h1 = pct(overseas_cash_26h1, bs_raw["26H1"]["cash"], 2)
overseas_cash_cb_cov = overseas_cash_26h1 / cb_face_cny
check_eq("26H1境外货币资金占比(%)", overseas_cash_share_26h1, D("57.81"), D("0.01"))
check_eq("26H1境外现金对CB覆盖倍数", r(overseas_cash_cb_cov, 2), D("3.06"), D("0.01"))

# 银行授信垫（2025 跟踪评级 p.11）
credit_total_24ye = D("1890.86")
credit_unused_24ye = D("1537.68")
credit_used_24ye = credit_total_24ye - credit_unused_24ye
est_debt_inc_24_to_26q3 = debt_summary["26Q3"]["classic_tot_yi"] - debt_summary["24YE"]["classic_tot_yi"] - cb_face_cny / E8
est_credit_unused_26q3 = credit_unused_24ye - est_debt_inc_24_to_26q3
check_true("估算26Q3未用银行授信>1200亿", est_credit_unused_26q3 > D("1200"), f"{est_credit_unused_26q3}")

# 26Q4 Pro-forma 已知期后现金变动：
# 1) 科创债二期 15 亿（偿还等额短债，对总债与净债中性）
# 2) 2026-10 新认购两只 PE 基金 9.00 亿（南京源峰 5 亿 + 杭州和谐成长四期 4 亿）
# 3) A 股出售式回购（11 月至 12-22 买 5,768.63 万股，按已披露 11-30 3,457.25 万股耗资 4.1269 亿 + 12-01~12-22 约 2,311.38 万股 × ~12.4 元估 ~2.87 亿，合计约 7.00 亿；若履约 10 亿下限则余 ~3 亿，获招行 18 亿专项贷承诺）
buyback_to_1130_yi = D("4.126946")
buyback_dec_est_yi = (shares_a_treasury - D("34572500")) * D("12.40") / E8
buyback_est_to_1222_yi = buyback_to_1130_yi + buyback_dec_est_yi
pe_fund_26q4_yi = D("9.00")

# ============================================================
# 6. FY24–26H1 OCF 间接法零残差闭合 + 26Q3 单季拆桥 + VAT 退税
# ============================================================
ocf_ind = {
    "FY24": {
        "np": D("15459442489.95"), "imp_a": D("195059147.51"), "imp_c": D("5862679.45"),
        "dep_fa": D("4265654727.24"), "dep_rou": D("152198653.30"), "amo_ia": D("1683248103.13"), "amo_lt": D("53847517.69"),
        "disp": D("-66475010.13"), "scrap": D("26910512.46"), "fv": D("1375599138.49"), "fin": D("4468424059.03"),
        "inv_loss": D("-958805198.08"), "dt_chg": D("554284638.49"),
        "wc_inv": D("1366646288.45"), "wc_rec": D("235820968.06"), "wc_pay": D("3122136342.14"),
        "prov_chg": D("93451386.18"), "def_inc": D("-10401536.92"), "spec_res": D("127186334.38"), "oci_pl": D("236564300.90"),
        "ocf_rep": D("32386655541.72"),
    },
    "FY25": {
        "np": D("24027407307.59"), "imp_a": D("41960591.89"), "imp_c": D("-1285181.85"),
        "dep_fa": D("4942503576.63"), "dep_rou": D("138570337.85"), "amo_ia": D("2171961256.01"), "amo_lt": D("43882699.18"),
        "disp": D("18416593.97"), "scrap": D("42748130.11"), "fv": D("7688124922.01"), "fin": D("2122797366.57"),
        "inv_loss": D("-751789644.54"), "dt_chg": D("-777330465.42"),
        "wc_inv": D("-11209532239.58"), "wc_rec": D("-15378352208.55"), "wc_pay": D("7723598668.67"),
        "prov_chg": D("-74639640.06"), "def_inc": D("-8879462.53"), "spec_res": D("109801059.59"), "oci_pl": D("-26902958.76"),
        "ocf_rep": D("20843060708.78"),
    },
    "25H1": {
        "np": D("9843025525.06"), "imp_a": D("-14792077.90"), "imp_c": D("8523413.94"),
        "dep_fa": D("2334296987.33"), "dep_rou": D("69849827.59"), "amo_ia": D("1111256984.53"), "amo_lt": D("22087260.03"),
        "disp": D("9612963.73"), "scrap": D("5233406.70"), "fv": D("1152560996.52"), "fin": D("1762632833.62"),
        "inv_loss": D("-273312181.23"), "dt_chg": D("-812707348.09"),
        "wc_inv": D("1419171942.24"), "wc_rec": D("-5081480833.87"), "wc_pay": D("286507875.95"),
        "other": D("166200744.19"),
        "ocf_rep": D("12008668320.34"),
    },
    "26H1": {
        "np": D("18450206488.19"), "imp_a": D("8484295.93"), "imp_c": D("38299235.59"),
        "dep_fa": D("2805360349.83"), "dep_rou": D("73706700.14"), "amo_ia": D("1009702563.00"), "amo_lt": D("21501258.89"),
        "disp": D("-13790929.32"), "scrap": D("959647.14"), "fv": D("37687891.97"), "fin": D("2591288457.46"),
        "inv_loss": D("-785815741.49"), "dt_chg": D("-2231099269.55"),
        "wc_inv": D("-5837676011.01"), "wc_rec": D("-1545052138.48"), "wc_pay": D("856687011.89"),
        "other": D("853240925.23"),
        "ocf_rep": D("16333690735.41"),
    },
}

ocf_wc_analysis = {}
for per, d in ocf_ind.items():
    calc = sum(v for k, v in d.items() if k != "ocf_rep")
    check_eq(f"OCF间接法[{per}]闭合(元)", calc, d["ocf_rep"], D("1.0"))
    wc = d["wc_inv"] + d["wc_rec"] + d["wc_pay"]
    da = d["dep_fa"] + d["dep_rou"] + d["amo_ia"] + d["amo_lt"]
    ocf_ex_wc = d["ocf_rep"] - wc
    ocf_wc_analysis[per] = {
        "ocf_yi": d["ocf_rep"] / E8,
        "wc_yi": wc / E8,
        "ocf_ex_wc_yi": ocf_ex_wc / E8,
        "da_yi": da / E8,
        "wc_inv_yi": d["wc_inv"] / E8,
        "wc_rec_yi": d["wc_rec"] / E8,
        "wc_pay_yi": d["wc_pay"] / E8,
    }

check_eq("FY24 WC变动(亿)", r(ocf_wc_analysis["FY24"]["wc_yi"], 2), D("47.25"), D("0.01"))
check_eq("FY25 WC变动(亿)", r(ocf_wc_analysis["FY25"]["wc_yi"], 2), D("-188.64"), D("0.01"))
check_eq("26H1 WC变动(亿)", r(ocf_wc_analysis["26H1"]["wc_yi"], 2), D("-65.26"), D("0.01"))
check_eq("FY25剔WC内生OCF(亿)", r(ocf_wc_analysis["FY25"]["ocf_ex_wc_yi"], 2), D("397.07"), D("0.01"))

# 26Q3 单季直法拆桥（9M26 - 26H1）
cf_26h1_dir = {
    "sales_in": D("137767537921.02"), "other_in": D("1118549735.10"),
    "goods_out": D("104722232499.75"), "emp_out": D("3255871002.52"),
    "tax_out": D("14337402380.38"), "other_out": D("236891038.06"),
    "ocf": D("16333690735.41"),
}
cf_9m26_dir = {
    "sales_in": D("202098855241.09"), "other_in": D("2261377938.42"),
    "goods_out": D("162432999922.63"), "emp_out": D("4377454465.89"),
    "tax_out": D("23289894604.06"), "other_out": D("787834131.00"),
    "ocf": D("13472050055.93"),
}
cf_26q3_dir = {k: cf_9m26_dir[k] - cf_26h1_dir[k] for k in cf_9m26_dir}
check_eq("26Q3单季OCF闭合(亿)", r(cf_26q3_dir["ocf"] / E8, 2), D("-28.62"), D("0.01"))
check_eq("26Q3单季收现减付现净贸易差(亿)", r((cf_26q3_dir["sales_in"] - cf_26q3_dir["goods_out"]) / E8, 2), D("66.21"), D("0.01"))
check_eq("26Q3单季缴税(亿)", r(cf_26q3_dir["tax_out"] / E8, 2), D("89.52"), D("0.01"))

# 刚果金 VAT 退税积压（24YE / 25YE / 26H1）
vat_refund_cb = {"24YE": D("4573730785.78"), "25YE": D("4936682722.39"), "26H1": D("4850609574.50")}
vat_refund_tot = {"24YE": D("4651621135.50"), "25YE": D("4936682722.39"), "26H1": D("5168038949.56")}
snel_loan_26h1 = D("1680797020.51")

# ============================================================
# 7. 母公司单体现金池、未分配利润红线、担保与日元敞口
# ============================================================
parent = {
    "25YE": {
        "cash": D("5745041429.97"), "cash_eq": D("3927485148.36"), "hft": D("1050776411.53"),
        "due1y_a": D("919367717.71"), "other_rec": D("5418045733.04"), "div_rec": D("4480327529.42"),
        "lt_eq": D("38530637182.97"), "tot_a": D("56458769651.28"),
        "st_debt": D("1200758388.89"), "notes": D("0"), "other_pay": D("10894859742.71"),
        "due1y_l": D("2138217581.11"), "lt_debt": D("968200000.00"), "tot_l": D("16879929352.89"),
        "ret_earn": D("6124086956.03"), "tot_eq": D("39578840298.39"),
        "np": D("6110484598.17"), "inv_inc_cf": D("4256364995.28"),
    },
    "26H1": {
        "cash": D("6029034204.66"), "cash_eq": D("3845500606.84"), "hft": D("1473128070.15"),
        "due1y_a": D("455394914.62"), "other_rec": D("4050202411.11"), "div_rec": D("1802341533.41"),
        "lt_eq": D("45824614017.98"), "tot_a": D("64185424669.33"),
        "st_debt": D("0"), "notes": D("524000000.00"), "other_pay": D("22695204790.30"),
        "due1y_l": D("1584512688.74"), "lt_debt": D("400000000.00"), "tot_l": D("27256059597.93"),
        "ret_earn": D("3398610647.17"), "tot_eq": D("36929365071.40"),
        "np": D("3393296401.77"), "inv_inc_cf": D("2697351938.22"),
    },
}

parent_ext_debt_26h1 = parent["26H1"]["st_debt"] + parent["26H1"]["due1y_l"] + parent["26H1"]["lt_debt"]
parent_broad_cash_26h1 = parent["26H1"]["cash"] + parent["26H1"]["hft"] + parent["26H1"]["due1y_a"]
parent_other_pay_inc = parent["26H1"]["other_pay"] - parent["25YE"]["other_pay"]
fy25_div_paid = D("6118772710.63")  # 26H1 p.171：0.286 * 21,394,310,176
mid26_div_paid = D("2032000000")    # 26Q3 p.10：20.32 亿
parent_ret_roll_26h1 = parent["25YE"]["ret_earn"] + parent["26H1"]["np"] - fy25_div_paid
parent_ret_post_mid = parent["26H1"]["ret_earn"] - mid26_div_paid

check_eq("母公司26H1资产=负债+权益", parent["26H1"]["tot_l"] + parent["26H1"]["tot_eq"], parent["26H1"]["tot_a"], D("1.0"))
check_eq("母公司26H1未分配利润勾稽(元)", parent_ret_roll_26h1, parent["26H1"]["ret_earn"], D("100.0"))
check_eq("母公司26H1外部有息债(亿)", r(parent_ext_debt_26h1 / E8, 2), D("19.85"), D("0.01"))
check_eq("母公司26H1广义流动垫(亿)", r(parent_broad_cash_26h1 / E8, 2), D("79.58"), D("0.01"))
check_eq("母公司其他应付款半年暴增(亿)", r(parent_other_pay_inc / E8, 2), D("118.00"), D("0.01"))
check_eq("母公司扣中期分红后剩余未分配(亿)", r(parent_ret_post_mid / E8, 2), D("13.67"), D("0.02"))

# 担保矩阵（20261218 公告 & 20260919 公告）
guar_total = D("352.52")
guar_wholly = D("349.56")
guar_external = guar_total - guar_wholly  # 2.96 亿（含广西华友 1.25 亿 + 原非全资余项）
guar_tazara_new = D("3.4804")            # 2026-09-19 批准为坦赞铁路（4.995%）提供最高 3.4804 亿担保额度
check_eq("担保非全资/外部差额(亿)", guar_external, D("2.96"), D("0.01"))
check_eq("全资担保占总担保(%)", pct(guar_wholly, guar_total, 2), D("99.16"), D("0.01"))

# 日元现金与汇率敏度（25AR p.145 & 26H1 p.186, 199）
jpy_cash_24ye = D("1294562214.07")
jpy_cash_25ye = D("4193761448.32")
jpy_cash_26h1 = D("6720295356.72")
jpy_yoy_half = (jpy_cash_26h1 / jpy_cash_25ye - 1) * 100
check_eq("26H1日元现金较25YE增幅(%)", r(jpy_yoy_half, 1), D("60.2"), D("0.2"))

# ============================================================
# 8. 全口径真实融资成本与三层 True FCFE 历史还原（FY24–TTM 26Q3）
# ============================================================
fin_cost = {
    "FY24": {"bond": D("83360547.83"), "lease": D("30415730.81"), "bank": D("3647053586.81"), "stream": D("282471778.02"), "tot_int": D("4043301643.47"), "cap_int": D("0"), "fx": D("163952950.55"), "int_inc": D("1649638853.86")},
    "FY25": {"bond": D("21484931.54"), "lease": D("21976960.85"), "bank": D("2285930459.05"), "stream": D("301321669.20"), "tot_int": D("2630714020.64"), "cap_int": D("0"), "fx": D("-913718247.50"), "int_inc": D("1644470637.14")},
    "25H1": {"bond": D("21484931.54"), "lease": D("11749512.88"), "bank": D("1189960848.07"), "stream": D("148476191.10"), "tot_int": D("1371671483.59"), "cap_int": D("0"), "fx": D("50335574.42"), "int_inc": D("798758089.17")},
    "26H1": {"bond": D("158455596.59"), "lease": D("13062812.64"), "bank": D("1151567589.35"), "stream": D("149296391.80"), "tot_int": D("1472382390.38"), "cap_int": D("0"), "fx": D("1049416731.90"), "int_inc": D("901627692.78")},
}
for per, fc in fin_cost.items():
    check_eq(f"利息明细[{per}]闭合", fc["bond"] + fc["lease"] + fc["bank"] + fc["stream"], fc["tot_int"], D("1.0"))
    fc["cash_int"] = fc["tot_int"] - fc["stream"] - (fc["bond"] if per == "26H1" else D("0"))  # 26H1 债券利息实为 2027 零息 CB 非现金折价摊销

# 三层 True FCFE（统一全扣现金+非现金P&L总利息 vs 纯现金利息双轨；精确扣减已知项）
# 关键现金流原件（单位：元）
cf_hist = {
    "FY24": {
        "ocf": D("32386655541.72"), "capex": D("4901319114.82"), "ma_sub": D("4985788.54"),
        "lumina_in_capex": D("0"), "wheaton_rep": D("0"), "lt_fin_buy": D("50000000.00"),
        "int_pl": D("4043301643.47"), "int_cash_only": D("3760829865.45"),
        "lease_prin": D("259226282.52"), "mi_div": D("633055010.00"), "gecamines_pay": D("1582110000.00"),
        "div_int_paid": D("7527012034.65"), "perp_div": D("56200000.00"),
    },
    "FY25": {
        "ocf": D("20843060708.78"), "capex": D("7583479880.58"), "ma_sub": D("0"),
        "lumina_in_capex": D("2842673760.53"), "wheaton_rep": D("719436947.43"), "lt_fin_buy": D("101919322.00") + D("35670954.80"),
        "int_pl": D("2630714020.64"), "int_cash_only": D("2329392351.44"),
        "lease_prin": D("149012965.74"), "mi_div": D("902146480.00"), "gecamines_pay": D("865860000.00"),
        "div_int_paid": D("8730528932.39"), "perp_div": D("56200000.00"),
    },
    "9M26": {
        "ocf": D("13472050055.93"), "capex": D("8096116834.65"), "ma_sub": D("5916083983.51"),
        "lumina_in_capex": D("0"), "wheaton_rep": D("0"), "lt_fin_buy": D("355000000.00"),  # 至 26H1 购买非流金融资产
        "int_pl": D("2155882780.27"), "int_cash_only": D("2155882780.27") - D("149296391.80") * D("1.5") - D("158455596.59") * D("1.5"),
        "lease_prin": D("110000000.00"),  # 估算（年化参考 25 年）
        "mi_div": D("223942075.00"), "gecamines_pay": D("691985000.00"),
        "div_int_paid": D("9852972360.49"), "perp_div": D("0"),
    },
    "TTM_26Q3": {
        "ocf": D("20843060708.78") + D("13472050055.93") - D("15864160180.24"),
        "capex": D("7583479880.58") + D("8096116834.65") - D("5018145349.79"),
        "ma_sub": D("5916083983.51"),
        "lumina_in_capex": D("0"),  # 剔除仅影响 FY25 的 25Q2 Lumina 调整（因 Lumina 于 25-06 交割，不在 TTM 25Q4–26Q3 内）
        "wheaton_rep": D("0"),      # 2025-09-16 发生于 25Q3，不在 TTM 25Q4–26Q3 内
        "lt_fin_buy": D("456919322.00") - D("50000000.00"),
        "int_pl": D("2630714020.64") + D("2155882780.27") - D("1965274846.70"),
        "int_cash_only": (D("2630714020.64") + D("2155882780.27") - D("1965274846.70")) - D("301321669.20") - D("158455596.59") * D("1.5"),
        "lease_prin": D("150000000.00"),
        "mi_div": D("902146480.00") + D("223942075.00") - D("838694582.50"),
        "gecamines_pay": D("865860000.00") - D("717350000.00") + D("691985000.00"),
        "div_int_paid": D("8730528932.39") + D("9852972360.49") - D("8266185078.78"),
        "perp_div": D("0"),
    },
}

fcfe_table = {}
for per, c in cf_hist.items():
    tier1_simple = c["ocf"] - c["capex"]
    org_capex = c["capex"] - c["lumina_in_capex"]
    # Tier 2A（立项严谨口径：扣 P&L 总利息，不含 Gécamines 分期资本化补偿）
    tier2a_setup_like = c["ocf"] - org_capex - c["int_pl"] - c["mi_div"]
    # Tier 2B（全口径纯内生 True FCFE：扣纯现金利息 + 租赁本金 + 少数股利 + 永续息 + Gécamines 权益金现金流）
    tier2b_pure_cash = c["ocf"] - org_capex - c["int_cash_only"] - c["lease_prin"] - c["mi_div"] - c["perp_div"] - c["gecamines_pay"]
    # Tier 3（含外延并购、金属流回购与非流金融/PE 基金投入）
    tier3_setup_like = tier2a_setup_like - c["lumina_in_capex"] - c["ma_sub"]
    tier3_full_cash = tier2b_pure_cash - c["lumina_in_capex"] - c["ma_sub"] - c["wheaton_rep"] - c["lt_fin_buy"]

    fcfe_table[per] = {
        "ocf_yi": c["ocf"] / E8,
        "capex_rep_yi": c["capex"] / E8,
        "org_capex_yi": org_capex / E8,
        "tier1_simple_yi": tier1_simple / E8,
        "tier2a_setup_like_yi": tier2a_setup_like / E8,
        "tier2b_pure_cash_yi": tier2b_pure_cash / E8,
        "tier3_setup_like_yi": tier3_setup_like / E8,
        "tier3_full_cash_yi": tier3_full_cash / E8,
    }

check_eq("FY25简化FCF(亿)", r(fcfe_table["FY25"]["tier1_simple_yi"], 2), D("132.60"), D("0.01"))
check_eq("FY25立项内生FCFE(亿)", r(fcfe_table["FY25"]["tier2a_setup_like_yi"], 2), D("125.69"), D("0.02"))
check_eq("FY25立项含Lumina FCFE(亿)", r(fcfe_table["FY25"]["tier3_setup_like_yi"], 2), D("97.27"), D("0.02"))
check_eq("TTM简化FCF(亿)", r(fcfe_table["TTM_26Q3"]["tier1_simple_yi"], 2), D("77.90"), D("0.01"))
check_eq("TTM立项不含并购FCFE(亿)", r(fcfe_table["TTM_26Q3"]["tier2a_setup_like_yi"], 2), D("46.81"), D("0.02"))
check_eq("TTM立项含巴西金矿FCFE(亿)", r(fcfe_table["TTM_26Q3"]["tier3_setup_like_yi"], 2), D("-12.35"), D("0.02"))

# ============================================================
# 9. 2027E 资本开支墙与四情景 True FCFE / CB 硬兑压力测试
# ============================================================
# 26H1 重大在建工程余投（26H1 p.148-149，人民币亿元）
kfm2_budget = D("72.3928")  # 72.39 亿（注：原外币 $10.84 亿按当时汇率 7.03，随汇率浮动；第1章已投资 $6.86 亿余 $3.98 亿 = 26.68 亿）
kfm2_rem_usd = D("3.98") * fx_usd  # 26.68 亿 (即美元余投按冻汇折人民币)
drc_power_budget = (D("2030644935.11") + D("981478385.31") + D("1002227337.33") + D("1447560121.07") + D("699654058.51")) / E8
drc_power_spent_26h1 = (D("543962424.50") + D("314933128.70") + D("150972625.86") + D("661830762.86") + D("319884868.72")) / E8
drc_power_rem = drc_power_budget - drc_power_spent_26h1
check_eq("26H1刚果金五大电力工程总预算(亿)", r(drc_power_budget, 2), D("61.62"), D("0.02"))
check_eq("26H1刚果金电力已投(亿)", r(drc_power_spent_26h1, 2), D("19.92"), D("0.02"))
check_eq("26H1刚果金电力余投(亿)", r(drc_power_rem, 2), D("41.70"), D("0.02"))
check_eq("KFM二期未投美元折人民币(亿)", r(kfm2_rem_usd, 2), D("26.68"), D("0.01"))

# 补充：全口径平均借款利率 & TTM 含股利后净欠缺校验 & 26H1 RMI 多口径值校验
avg_debt_fy24_yi = D("350")  # 期初(约404)与期末(296)平均约 350 亿
avg_debt_fy25_yi = (debt_summary["24YE"]["classic_tot_yi"] + debt_summary["25YE"]["classic_tot_yi"]) / D("2")
avg_debt_26h1_yi = (debt_summary["25YE"]["classic_tot_yi"] + debt_summary["26H1"]["classic_tot_yi"]) / D("2")
eff_rate_fy25 = (fin_cost["FY25"]["tot_int"] - fin_cost["FY25"]["stream"]) / (avg_debt_fy25_yi * E8) * D("100")
eff_rate_26h1_ann = (fin_cost["26H1"]["tot_int"] - fin_cost["26H1"]["stream"]) * D("2") / (avg_debt_26h1_yi * E8) * D("100")
eff_rate_26h1_cash_ann = fin_cost["26H1"]["cash_int"] * D("2") / (avg_debt_26h1_yi * E8) * D("100")
check_true("FY25隐含利率约7.57%", D("7.4") < eff_rate_fy25 < D("7.8"), f"{eff_rate_fy25}")
check_true("26H1年化含CB摊销利率约6.7% / 纯现金约5.9%", D("6.5") < eff_rate_26h1_ann < D("7.0") and D("5.7") < eff_rate_26h1_cash_ann < D("6.1"))

# 26H1 净贸易WC及RMI净现金值校验
check_eq("26H1 RMI 100%口径净现金(亿)", r(rmi_nd_26h1_100, 2), D("-197.37"), D("0.02"))
check_eq("26H1 RMI 80%折价净现金(亿)", r(rmi_nd_26h1_80, 2), D("-160.76"), D("0.02"))
check_eq("26H1 RMI FVTPL单口径净现金(亿)", r(rmi_nd_26h1_fvtpl_only, 2), D("-134.68"), D("0.02"))

# 26Q3 母体/整体现金净缺口与派息闭环（TTM 派息 61.19 + 20.32 = 81.51 亿）
ttm_common_div_yi = D("61.19") + D("20.32")
ttm_post_div_gap_setup = fcfe_table["TTM_26Q3"]["tier3_setup_like_yi"] - ttm_common_div_yi
ttm_post_div_gap_full = fcfe_table["TTM_26Q3"]["tier3_full_cash_yi"] - ttm_common_div_yi
check_eq("TTM派息合计(亿)", ttm_common_div_yi, D("81.51"), D("0"))
check_eq("TTM立项含金矿派息后缺口(亿)", r(ttm_post_div_gap_setup, 2), D("-93.86"), D("0.02"))
check_eq("TTM全口径含金矿派息后缺口(亿)", r(ttm_post_div_gap_full, 2), D("-102.45"), D("0.02"))

# 2027 CB 隐含实际利率推算（26H1 155天 1.5846 亿，对应期初 79.59-1.58=78.01 亿 -> 年化约 ~4.76%）
cb_beg_approx = bs_raw["26H1"]["cb_book"] - fin_cost["26H1"]["bond"]
cb_ann_rate_approx = (fin_cost["26H1"]["bond"] / cb_beg_approx) * (D("365") / D("155")) * D("100")
check_true("2027 CB隐含年化折价摊销利率在4.4%–5.1%之间", D("4.4") < cb_ann_rate_approx < D("5.1"), f"{cb_ann_rate_approx}")

# 四情景 2027E 现金流与 2027-01 CB 硬兑压力测试（直接衔接第 2 章非对称归母净利）
# 情景设定：
# S1: 中周期常态（铜 70k × 钴 3.12万t -> 第2章归母 251.3 亿），WC 轻微流出 -20 亿，Capex 140 亿（KFM II 收尾+电力+奥丁爬坡+维持性），现金派息 61.19 亿，回购余款 3 亿
# S2: 周期底+钴封关延续+刚性扩产（铜 60k × 钴 0t -> 第2章归母 180.7 亿），WC 流出 -50 亿，Capex 140 亿，派息 55 亿，回购余款 3 亿
# S3: 周期底+钴封关+收缩保现（铜 60k × 钴 0t -> 归母 180.7 亿），WC 0（不再加压贸易存货），Capex 压至 80 亿，派息 55 亿，回购余款 3 亿
# S4: 极端流动性冲击（铜 60k × 钴 0t，另巴西金矿因金价跌至$3000 减损 -18 亿致归母 162.7 亿），IXM 追保/钴库再占 WC -100 亿，Capex 120 亿，触发巴西顶格或有尾款 7.71 亿，派息 61.19 亿，回购 10 亿余款
# 统一锚定 26Q3 起点：货币资金 450.58 亿，经典金融债 588.68 亿（内含 2027 CB 80.45 亿），经典净债 138.10 亿
# 另假设：2026Q4 单季内生回流净现金近似中性（+20 亿）并支付 9 亿 PE 基金 + ~3 亿回购 = 净增 +8 亿，为保严谨基准对比，直接从 26Q3 期末基准滚动测试 2027E

stress_scenarios = [
    {"id": "S1_中周期常态", "attr_np": D("251.30"), "mi_ratio": D("0.15"), "da": D("82.0"), "wc": D("-20.0"), "capex": D("140.0"), "gec_pay": D("7.5"), "contingent_au": D("1.5"), "div_paid": D("61.19"), "buyback_pe": D("12.0")},
    {"id": "S2_低谷封关刚扩", "attr_np": D("180.70"), "mi_ratio": D("0.15"), "da": D("82.0"), "wc": D("-50.0"), "capex": D("140.0"), "gec_pay": D("7.5"), "contingent_au": D("2.7"), "div_paid": D("55.00"), "buyback_pe": D("12.0")},
    {"id": "S3_低谷收缩保现", "attr_np": D("180.70"), "mi_ratio": D("0.15"), "da": D("82.0"), "wc": D("0.0"), "capex": D("80.0"), "gec_pay": D("7.5"), "contingent_au": D("2.7"), "div_paid": D("55.00"), "buyback_pe": D("12.0")},
    {"id": "S4_极端双杀追保", "attr_np": D("162.70"), "mi_ratio": D("0.14"), "da": D("82.0"), "wc": D("-100.0"), "capex": D("120.0"), "gec_pay": D("7.5"), "contingent_au": D("7.71"), "div_paid": D("61.19"), "buyback_pe": D("19.0")},
]

stress_out = {}
start_net_debt = debt_summary["26Q3"]["net_classic_cash_yi"]
cb_yi = cb_face_cny / E8
start_cash = bs_raw["26Q3"]["cash"] / E8

for s in stress_scenarios:
    tot_np = s["attr_np"] / (D("1") - s["mi_ratio"])
    mi_np = tot_np - s["attr_np"]
    mi_div = mi_np * D("0.20")  # 按 9M26 实绩低少数派息率（22-37亿）估算约 20% 派现
    # 注：CAS 下 OCF 已在净利润内扣除了费用化利息（约 25 亿）与租赁折旧，为算内生 FCFE，需按：
    # CAS OCF = tot_np + da + wc + 非现金利息(3.0)；其中归母 FCFE 扣 mi_div、gec_pay、lease(1.5)
    ocf_est = tot_np + s["da"] + s["wc"] + D("3.0")
    fcfe_27e = ocf_est - s["capex"] - mi_div - s["gec_pay"] - D("1.5")
    # 自由净现金流在还 CB 80.45 亿 + 分红 + 期后回购/PE 基金前的结余 -> 决定期末净负债变化
    net_cash_chg_before_fin = fcfe_27e - s["contingent_au"] - s["div_paid"] - s["buyback_pe"]
    end_net_debt = start_net_debt - net_cash_chg_before_fin
    # 若完全用现金硬兑 80.45 亿 CB 且不新增短债，则 27E 需用现金池/新长债补足：
    cash_need_if_no_roll = cb_yi - net_cash_chg_before_fin
    # 备用池：26Q3 货币资金 450.58 + 科创债余量 50 + 授信 >1200
    stress_out[s["id"]] = {
        "attr_np_yi": rf(s["attr_np"], 2),
        "ocf_est_yi": rf(ocf_est, 2),
        "fcfe_27e_yi": rf(fcfe_27e, 2),
        "net_cash_chg_yi": rf(net_cash_chg_before_fin, 2),
        "end_net_debt_yi": rf(end_net_debt, 2),
        "end_nd_to_ebitda_approx": rf(end_net_debt / (s["attr_np"] * D("1.75")), 2),
        "cash_draw_if_zero_new_debt_yi": rf(cash_need_if_no_roll, 2),
        "rem_cash_if_zero_new_debt_yi": rf(start_cash - cash_need_if_no_roll, 2),
    }

check_true("S1中周期27E FCFE>150亿", stress_out["S1_中周期常态"]["fcfe_27e_yi"] > 150)
check_true("S2低谷刚扩27E FCFE>90亿", stress_out["S2_低谷封关刚扩"]["fcfe_27e_yi"] > 90)
check_true("S3低谷收缩保现净债降至10亿内", stress_out["S3_低谷收缩保现"]["end_net_debt_yi"] < 10)
check_true("S4极端下零新债硬兑CB后账面仍余>240亿现金", stress_out["S4_极端双杀追保"]["rem_cash_if_zero_new_debt_yi"] > 240)
check_true("S4极端净负债仍<1.0x EBITDA", stress_out["S4_极端双杀追保"]["end_nd_to_ebitda_approx"] < 1.0)

# ============================================================
# 10. 汇总写入 JSON 并打印报告
# ============================================================
out = {
    "meta": {
        "company": "洛阳栾川钼业集团股份有限公司",
        "codes": ["603993.SH", "03993.HK"],
        "chapter": "第3章｜资产负债表排雷、9M26 OCF背离破案、2027-01 CB兑付、IXM贸易融资拆壳与True FCFE审计",
        "frozen_date": "2026-12-24",
        "report_date": "2026-12-25",
        "checks_passed": passed,
        "checks_failed": failed,
        "disclaimer": "仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "anchors": {
        "px_a": rf(px_a, 3), "px_h_hkd": rf(px_h_hkd, 3), "px_h_cny": rf(px_h_cny, 4),
        "fx_usd": rf(fx_usd, 4), "fx_hkd": rf(fx_hkd, 5),
        "shares_total": int(shares_total), "shares_treasury": int(shares_a_treasury),
        "mv_a_yi": rf(mv_a_yi, 2), "mv_h_yi": rf(mv_h_yi, 2), "mv_mix_yi": rf(mv_mix_yi, 2),
    },
    "pseudo_risks_cleared": {
        "perp_24ye_yi": rf(other_eq_24ye / E8, 2),
        "perp_26q3_yi": 0.0,
        "cb_eq_26q3_yi": rf(other_eq_26q3 / E8, 2),
        "gw_26h1_yi": rf(gw_net_26h1 / E8, 2),
        "gw_26q3_yi": rf(gw_net_26q3 / E8, 2),
        "prov_26h1_yi": rf(prov_26h1 / E8, 2),
        "prov_26q3_yi": rf(prov_26q3 / E8, 2),
        "restricted_25ye_yi": rf(rest_25ye["tot"] / E8, 2),
        "restricted_26h1_yi": rf(rest_26h1["tot"] / E8, 2),
        "float_loans_26h1_yi": rf(float_loans_26h1 / E8, 2),
        "float_share_26h1_pct": rf(float_share_26h1, 2),
        "rate_50bp_impact_yi": rf(rate_50bp_impact / E8, 2),
        "cap_interest_25_26h1_yi": 0.0,
    },
    "debt_structure": {k: {kk: rf(vv, 2) for kk, vv in v.items()} for k, v in debt_summary.items()},
    "non_debt_obligations_26h1_yi": {
        "contract_liab_lt": rf(other_ncl_26h1["contract_liab_lt"] / E8, 2),
        "metal_stream_total": rf(other_ncl_26h1["metal_stream_total"] / E8, 2),
        "gecamines_pv": rf(gecamines_pv_26h1 / E8, 2),
        "odin_wheaton_opt": rf(odin_opt_deriv_26h1 / E8, 2),
        "brazil_contingent_book": rf(brazil_contingent_26h1 / E8, 2),
        "brazil_contingent_cap": rf(brazil_contingent_cap / E8, 2),
        "brazil_contingent_extra_max": rf(brazil_contingent_extra / E8, 2),
        "undiscounted_1y_pct": rf(undisc_1y_pct, 2),
    },
    "ixm_rmi_analysis_yi": {
        "hft_fa_26h1_total": rf(bs_raw["26H1"]["hft_fa"] / E8, 2),
        "hft_fa_26h1_ixm_ar": rf(hft_fa_26h1["ixm_ar_fvtpl"] / E8, 2),
        "hft_fa_26h1_pure_fin": rf(pure_fin_hft_26h1 / E8, 2),
        "ixm_inv_25ye_total": rf(ixm_inv_tot_25ye / E8, 2),
        "ixm_inv_26h1_total": rf(ixm_inv_tot_26h1 / E8, 2),
        "ixm_inv_26h1_fvtpl": rf(ixm_inv["26H1"]["fvtpl"] / E8, 2),
        "ixm_inv_26h1_cost": rf(ixm_inv["26H1"]["cost"] / E8, 2),
        "deriv_margin_24ye": rf(deriv_margin_24ye / E8, 2),
        "deriv_margin_25ye": rf(deriv_margin_25ye / E8, 2),
        "deriv_margin_26h1": rf(deriv_margin_26h1 / E8, 2),
        "net_trade_wc_25ye": rf(net_trade_wc_25ye / E8, 2),
        "net_trade_wc_26h1": rf(net_trade_wc_26h1 / E8, 2),
        "rmi_nd_26h1_100": rf(rmi_nd_26h1_100, 2),
        "rmi_nd_26h1_80": rf(rmi_nd_26h1_80, 2),
        "rmi_nd_26h1_fvtpl_only": rf(rmi_nd_26h1_fvtpl_only, 2),
    },
    "cb_and_refinancing": {
        "cb_face_cny_yi": rf(cb_face_cny / E8, 2),
        "cb_conv_adj_hkd": rf(cb_conv_adj, 2),
        "cb_otm_pct": rf(cb_otm_pct, 2),
        "cb_shares_adj": int(cb_shares_adj),
        "scibond_reg_quota_yi": rf(scibond_reg_quota, 2),
        "scibond_tranche1_2609_yi": rf(scibond_tranche1, 2),
        "scibond_tranche2_2610_yi": rf(scibond_tranche2, 2),
        "scibond_rem_yi": rf(scibond_rem_quota, 2),
        "overseas_cash_26h1_yi": rf(overseas_cash_26h1 / E8, 2),
        "overseas_cash_share_26h1_pct": rf(overseas_cash_share_26h1, 2),
        "overseas_cash_cb_cov": rf(overseas_cash_cb_cov, 2),
        "est_credit_unused_26q3_yi": rf(est_credit_unused_26q3, 2),
        "buyback_est_to_1222_yi": rf(buyback_est_to_1222_yi, 2),
        "pe_fund_26q4_yi": rf(pe_fund_26q4_yi, 2),
    },
    "ocf_and_parent": {
        "indirect_wc": {k: {kk: rf(vv, 2) for kk, vv in v.items()} for k, v in ocf_wc_analysis.items()},
        "q3_direct_yi": {k: rf(v / E8, 2) for k, v in cf_26q3_dir.items()},
        "vat_refund_cb_yi": {k: rf(v / E8, 2) for k, v in vat_refund_cb.items()},
        "snel_loan_26h1_yi": rf(snel_loan_26h1 / E8, 2),
        "parent_26h1_yi": {
            "cash": rf(parent["26H1"]["cash"] / E8, 2),
            "cash_eq": rf(parent["26H1"]["cash_eq"] / E8, 2),
            "broad_cash": rf(parent_broad_cash_26h1 / E8, 2),
            "ext_debt": rf(parent_ext_debt_26h1 / E8, 2),
            "other_pay": rf(parent["26H1"]["other_pay"] / E8, 2),
            "other_pay_inc": rf(parent_other_pay_inc / E8, 2),
            "ret_earn_26h1": rf(parent["26H1"]["ret_earn"] / E8, 2),
            "ret_earn_post_mid26": rf(parent_ret_post_mid / E8, 2),
            "lev_pct": rf(pct(parent["26H1"]["tot_l"], parent["26H1"]["tot_a"], 2), 2),
        },
        "guarantees_yi": {"total": rf(guar_total, 2), "wholly": rf(guar_wholly, 2), "external": rf(guar_external, 2), "tazara_new": rf(guar_tazara_new, 2)},
        "jpy_cash_yi": {"24YE": rf(jpy_cash_24ye / E8, 2), "25YE": rf(jpy_cash_25ye / E8, 2), "26H1": rf(jpy_cash_26h1 / E8, 2)},
    },
    "fcfe_history_yi": {k: {kk: rf(vv, 2) for kk, vv in v.items()} for k, v in fcfe_table.items()},
    "capex_wall_26h1_yi": {
        "kfm2_rem": rf(kfm2_rem_usd, 2),
        "drc_power_budget": rf(drc_power_budget, 2),
        "drc_power_rem": rf(drc_power_rem, 2),
    },
    "rates_and_gaps": {
        "eff_rate_fy25_ex_stream_pct": rf(eff_rate_fy25, 2),
        "eff_rate_26h1_ann_ex_stream_pct": rf(eff_rate_26h1_ann, 2),
        "eff_rate_26h1_cash_ann_pct": rf(eff_rate_26h1_cash_ann, 2),
        "cb_ann_rate_approx_pct": rf(cb_ann_rate_approx, 2),
        "ttm_common_div_yi": rf(ttm_common_div_yi, 2),
        "ttm_post_div_gap_setup_yi": rf(ttm_post_div_gap_setup, 2),
        "ttm_post_div_gap_full_yi": rf(ttm_post_div_gap_full, 2),
    },
    "stress_2027e": stress_out,
}

out_path = Path(__file__).with_name("洛阳钼业_第三章资产负债表OCF背离可转债IXM拆壳与TrueFCFE复算_20261225.json")
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"=== 洛阳钼业第3章 Decimal 校验结果 ===")
print(f"Passed: {passed}, Failed: {failed}")
print(f"26Q3 经典债: {out['debt_structure']['26Q3']['classic_tot_yi']} 亿 (短债 {out['debt_structure']['26Q3']['classic_st_pct']}%) | 纯金融债估: {out['debt_structure']['26Q3']['pure_tot_yi']} 亿")
print(f"26H1 IXM 净贸易流动WC: {out['ixm_rmi_analysis_yi']['net_trade_wc_26h1']} 亿 | RMI 80%折价净负债: {out['ixm_rmi_analysis_yi']['rmi_nd_26h1_80']} 亿")
print(f"OCF WC变动(亿): FY24={out['ocf_and_parent']['indirect_wc']['FY24']['wc_yi']} -> FY25={out['ocf_and_parent']['indirect_wc']['FY25']['wc_yi']} -> 26H1={out['ocf_and_parent']['indirect_wc']['26H1']['wc_yi']}")
print(f"True FCFE(亿): FY25 Tier1={out['fcfe_history_yi']['FY25']['tier1_simple_yi']} | Tier2B纯现金={out['fcfe_history_yi']['FY25']['tier2b_pure_cash_yi']} | Tier3含并购={out['fcfe_history_yi']['FY25']['tier3_full_cash_yi']}")
print(f"True FCFE(亿): TTM Tier1={out['fcfe_history_yi']['TTM_26Q3']['tier1_simple_yi']} | Tier2B纯现金={out['fcfe_history_yi']['TTM_26Q3']['tier2b_pure_cash_yi']} | Tier3含金矿={out['fcfe_history_yi']['TTM_26Q3']['tier3_full_cash_yi']}")
for k, v in stress_out.items():
    print(f"27E {k}: attr={v['attr_np_yi']} | OCF={v['ocf_est_yi']} | FCFE={v['fcfe_27e_yi']} | end_ND={v['end_net_debt_yi']} | rem_cash_zero_debt={v['rem_cash_if_zero_new_debt_yi']}")
if failed > 0:
    raise SystemExit(1)
