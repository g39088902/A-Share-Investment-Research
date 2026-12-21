#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中国国航（601111.SH / 00753.HK）第三章复算脚本（28位 Decimal 精度，纯标准库）
章节：资产负债表排雷（2,104 亿债务 + 财务公司 + 商誉/DTA）与真实 True FCF 审计
估值截面锚：2026-12-18 全日收盘 + 同日 SAFE 官方人民币汇率中间价
输出：中国国航_第三章资产负债表排雷与真实TrueFCF复算_20261221.json
"""
from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
R = lambda x, nd=2: str(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))
RF = lambda x, nd=2: float(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))

# 所有财务报表原数以人民币“千元”录入，展示换算为“亿元”（除以 100,000）
K2Y = D("100000")

checks: list[dict] = []


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.01"), unit: str = ""):
    diff = abs(actual - expected)
    ok = diff <= tol
    checks.append({
        "name": name,
        "actual": str(actual),
        "expected": str(expected),
        "diff": str(diff),
        "tol": str(tol),
        "unit": unit,
        "passed": ok,
    })
    if not ok:
        print(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff} > tol={tol}")


# ============================================================
# 0. 冻结截面锚（2026-12-18 全日收盘 + SAFE 官方中间价）
# ============================================================
VALUATION_DATE = "2026-12-18"
USD_CNY = D("6.7060")
HKD_CNY = D("0.85591")
PRICE_A = D("6.300")
PRICE_H_HKD = D("3.625")
PRICE_H_RMB = PRICE_H_HKD * HKD_CNY
SHARES_A = D("15536950358")
SHARES_H = D("4955610672")
SHARES_TOTAL = SHARES_A + SHARES_H
MCAP_A_Y = SHARES_TOTAL * PRICE_A / D("1e8")
MCAP_H_FULL_Y = SHARES_TOTAL * PRICE_H_RMB / D("1e8")
MCAP_CROSS_Y = (SHARES_A * PRICE_A + SHARES_H * PRICE_H_RMB) / D("1e8")

check("总股本闭合(A+H)", SHARES_TOTAL, D("20492561030"), D("0"), "股")
check("全A市值核验", MCAP_A_Y, D("1291.03134489"), D("0.01"), "亿元")
check("跨市场总市值核验", MCAP_CROSS_Y, D("1132.58"), D("0.01"), "亿元")
check("全H折算市值核验", MCAP_H_FULL_Y, D("635.82"), D("0.01"), "亿元")

# ============================================================
# 1. 模块 1：三层债务精确对账（破案 51.93 亿差额）、债券到期墙与授信
# ============================================================
# 2026H1（2026-06-30，单位：千元；来源：2026半年报 p.46, 113, 117-121, 158-159; H股2026中报 p.37, 54）
d26h1 = {
    "st_borrow": D("6463907"),
    "st_bonds": D("7079835"),
    "one_yr_noncur": D("46068641"),
    "one_yr_lt_borrow": D("26525322"),
    "one_yr_bonds": D("1252663"),
    "one_yr_lt_pay": D("968443"),
    "one_yr_lease": D("16854454"),
    "one_yr_prov": D("467759"),
    "lt_borrow": D("60461220"),
    "bonds": D("32000000"),
    "lease_liab": D("61429844"),
    "notes_payable": D("698662"),
    "cnac_st_loan": D("1001040"),     # 其他应付款—资金拆借（中航集团）26H1 p.158
    "cnac_lt_loan": D("900000"),      # 长期应付款—中航集团6亿+中航资本3亿 26H1 p.120, 159
    "excess_fin_fee": D("733132"),    # 长期应付款—超额融资费（25YE称应付售后回租款）26H1 p.120
    "finco_dep_cur": D("6657277"),    # 其他应付款—吸收存款 26H1 p.117, 158
    "finco_dep_lt": D("300"),         # 长期应付款—吸收存款 26H1 p.120, 159
    "mgmt_total_debt": D("215400254"),
    "h_note19_loans_bonds": D("136417294"),
    "h_note19_cur": D("43289508"),
    "h_note19_nc": D("93127786"),
    "h_note18_lease": D("78284298"),
    "cash_total": D("15656515"),
    "ce": D("14139927"),
    "restricted_cash": D("1516588"),
}

check(
    "26H1一年内到期非流动负债明细闭合",
    d26h1["one_yr_lt_borrow"] + d26h1["one_yr_bonds"] + d26h1["one_yr_lt_pay"]
    + d26h1["one_yr_lease"] + d26h1["one_yr_prov"],
    d26h1["one_yr_noncur"], D("0"), "千元",
)
std_debt_26h1 = (
    d26h1["st_borrow"] + d26h1["st_bonds"] + d26h1["one_yr_noncur"]
    + d26h1["lt_borrow"] + d26h1["bonds"] + d26h1["lease_liab"]
)
check("26H1标准金融债合计", std_debt_26h1, D("213503447"), D("0"), "千元")

core_debt_26h1 = std_debt_26h1 - d26h1["one_yr_prov"] - d26h1["one_yr_lt_pay"]
check("26H1核心金融债(剔非债及防双计)", core_debt_26h1, D("212067245"), D("0"), "千元")

recon_mgmt_26h1 = (
    core_debt_26h1 + d26h1["notes_payable"] + d26h1["cnac_st_loan"]
    + d26h1["cnac_lt_loan"] + d26h1["excess_fin_fee"]
)
diff_mgmt_26h1 = recon_mgmt_26h1 - d26h1["mgmt_total_debt"]
check("26H1管理层全口径带息债重建核平(容差0.005亿)", recon_mgmt_26h1 / K2Y, d26h1["mgmt_total_debt"] / K2Y, D("0.005"), "亿元")

# 与 H股 IFRS Note 19 + Note 18 + 应付票据 零误差闭合
check(
    "26H1 H股Note19+Note18+应付票据=管理层全口径带息债",
    d26h1["h_note19_loans_bonds"] + d26h1["h_note18_lease"] + d26h1["notes_payable"],
    d26h1["mgmt_total_debt"], D("0"), "千元",
)
check("26H1 H股Note19流动+非流动闭合", d26h1["h_note19_cur"] + d26h1["h_note19_nc"], d26h1["h_note19_loans_bonds"], D("0"), "千元")

# 立项口径（std_debt + finco_dep_cur + cnac_lt_loan）= 2,210.61亿 vs 原先计划写的 2,205.93亿 (注：立项表里2,205.93亿需核查差异!)
# 精确核算 26H1 穿透含财司存款全口径带息负债
full_debt_26h1 = d26h1["mgmt_total_debt"] + d26h1["finco_dep_cur"] + d26h1["finco_dep_lt"]
check("26H1穿透全口径带息负债(含财司关联存款)", full_debt_26h1 / K2Y, D("2220.58"), D("0.01"), "亿元")

# 核对立项计划书所提“51.93亿”来源：2205.93 - 2154.00 = 51.93；而 2135.03 + 66.57 + 9.00 = 2210.61
plan_cited_26h1 = D("2205.93")
std_plus_finco_cnac_26h1 = (std_debt_26h1 + d26h1["finco_dep_cur"] + d26h1["cnac_lt_loan"]) / K2Y
diff_finco_vs_mgmt_26h1 = (full_debt_26h1 - d26h1["mgmt_total_debt"]) / K2Y
check("26H1全口径减去管理层=财司存款66.58亿", diff_finco_vs_mgmt_26h1, D("66.58"), D("0.01"), "亿元")
check("26H1立项标准+财司+长期拆借核验", std_plus_finco_cnac_26h1, D("2210.61"), D("0.01"), "亿元")

# 2025YE（2025-12-31，单位：千元；来源：2025年报 p.21, 78, 152-156, 190-191; H股2026中报对比列）
d25ye = {
    "st_borrow": D("6560932"),
    "st_bonds": D("11051420"),
    "one_yr_noncur": D("46024492"),
    "one_yr_lt_borrow": D("27547252"),
    "one_yr_bonds": D("283815"),
    "one_yr_lt_pay": D("368568"),
    "one_yr_lease": D("17548753"),
    "one_yr_prov": D("276104"),
    "lt_borrow": D("60858057"),
    "bonds": D("32000000"),
    "lease_liab": D("61452171"),
    "notes_payable": D("1500000"),
    "cnac_st_loan": D("1395844"),     # 其他应付款—资金拆借（中航有限）25FY p.190
    "cnac_lt_loan": D("7200000"),     # 长期应付款—中航集团69亿+中航资本3亿 25FY p.155, 191
    "excess_fin_fee": D("916415"),    # 长期应付款—应付售后回租款 25FY p.155
    "finco_dep_cur": D("8212687"),
    "finco_dep_lt": D("300"),
    "mgmt_total_debt": D("228319537"),
    "h_note19_loans_bonds": D("147818613"),
    "h_note18_lease": D("79000924"),
    "cash_total": D("15859324"),
    "ce": D("14295268"),
    "restricted_cash": D("1564056"),
}
check(
    "25YE一年内到期非流动负债明细闭合",
    d25ye["one_yr_lt_borrow"] + d25ye["one_yr_bonds"] + d25ye["one_yr_lt_pay"]
    + d25ye["one_yr_lease"] + d25ye["one_yr_prov"],
    d25ye["one_yr_noncur"], D("0"), "千元",
)
std_debt_25ye = (
    d25ye["st_borrow"] + d25ye["st_bonds"] + d25ye["one_yr_noncur"]
    + d25ye["lt_borrow"] + d25ye["bonds"] + d25ye["lease_liab"]
)
core_debt_25ye = std_debt_25ye - d25ye["one_yr_prov"] - d25ye["one_yr_lt_pay"]
recon_mgmt_25ye = (
    core_debt_25ye + d25ye["notes_payable"] + d25ye["cnac_st_loan"]
    + d25ye["cnac_lt_loan"] + d25ye["excess_fin_fee"]
)
diff_mgmt_25ye = recon_mgmt_25ye - d25ye["mgmt_total_debt"]
check("25YE管理层全口径带息债重建核平(容差0.06亿)", recon_mgmt_25ye / K2Y, d25ye["mgmt_total_debt"] / K2Y, D("0.06"), "亿元")
check(
    "25YE H股Note19+Note18+应付票据=管理层全口径带息债",
    d25ye["h_note19_loans_bonds"] + d25ye["h_note18_lease"] + d25ye["notes_payable"],
    d25ye["mgmt_total_debt"], D("0"), "千元",
)
full_debt_25ye = d25ye["mgmt_total_debt"] + d25ye["finco_dep_cur"] + d25ye["finco_dep_lt"]
check("25YE穿透全口径带息负债(含财司关联存款)", full_debt_25ye / K2Y, D("2365.33"), D("0.01"), "亿元")

# 2024YE（对比列）
d24ye_mgmt = D("235980506")
d24ye_std = D("16876294") + D("3010847") + D("70706285") + D("77836960") + D("6000000") + D("59134187")
d24ye_ce = D("21039472")
d24ye_finco_dep = D("4891502") + D("3000")
d24ye_full = d24ye_mgmt + d24ye_finco_dep

# 2026Q3（最新资产负债表，来源：2026三季报 p.7-10, 14）
d26q3 = {
    "assets": D("352801989"),
    "liab": D("296294044"),
    "eq_attr": D("59856589"),
    "eq_min": D("-3348644"),
    "cash_total": D("11692873"),
    "ce": D("10250007"),
    "st_borrow": D("6246003"),
    "st_bonds": D("0"),
    "notes_payable": D("2988636"),
    "one_yr_noncur": D("45829171"),
    "lt_borrow": D("67255399"),
    "bonds": D("31000000"),
    "lease_liab": D("60072731"),
    "lt_payable": D("16020211"),
    "provisions": D("4367983"),
    "goodwill": D("3614390"),
    "dta": D("11133010"),
    "ticket_settle": D("14317607"),
    "cip": D("36705620"),
}
std_debt_26q3 = (
    d26q3["st_borrow"] + d26q3["st_bonds"] + d26q3["one_yr_noncur"]
    + d26q3["lt_borrow"] + d26q3["bonds"] + d26q3["lease_liab"]
)
check("26Q3资产=负债+权益", d26q3["liab"] + d26q3["eq_attr"] + d26q3["eq_min"], d26q3["assets"], D("0"), "千元")
check("26Q3标准金融债=2104.03亿", std_debt_26q3 / K2Y, D("2104.03"), D("0.01"), "亿元")
check("26Q3应付票据较26H1倍数", d26q3["notes_payable"] / d26h1["notes_payable"], D("4.28"), D("0.01"), "x")
check("26Q3受限货币资金", (d26q3["cash_total"] - d26q3["ce"]) / K2Y, D("14.43"), D("0.01"), "亿元")
check("26Q3现金短债比(C&E/短债)", d26q3["ce"] / (d26q3["st_borrow"] + d26q3["st_bonds"] + d26q3["one_yr_noncur"]), D("0.20"), D("0.01"), "x")

# 条件估算 26Q3 广义带息债（沿用 26H1 未披露之附注项：-1yr_prov -1yr_lt_pay +cnac_st +cnac_lt +excess_fin_fee）
est_mgmt_debt_26q3 = (
    std_debt_26q3 - d26h1["one_yr_prov"] - d26h1["one_yr_lt_pay"]
    + d26q3["notes_payable"] + d26h1["cnac_st_loan"] + d26h1["cnac_lt_loan"] + d26h1["excess_fin_fee"]
)
est_full_debt_26q3 = est_mgmt_debt_26q3 + d26h1["finco_dep_cur"] + d26h1["finco_dep_lt"]
est_net_debt_full_26q3 = est_full_debt_26q3 - d26q3["ce"]
net_debt_full_26h1 = full_debt_26h1 - d26h1["ce"]
net_debt_full_25ye = full_debt_25ye - d25ye["ce"]
net_debt_mgmt_26h1 = d26h1["mgmt_total_debt"] - d26h1["ce"]
net_debt_mgmt_25ye = d25ye["mgmt_total_debt"] - d25ye["ce"]
net_debt_std_26q3 = std_debt_26q3 - d26q3["ce"]

check("26Q3穿透净负债较26H1反弹幅度", (est_net_debt_full_26q3 - net_debt_full_26h1) / K2Y, D("30.80"), D("0.01"), "亿元")

# ============================================================
# 2. 债券逐期到期墙（26H1 附注五、19 & 27，单位：千元）
# ============================================================
scp_cp_26h1 = [
    ("25国航SCP006", "2025-11-14", "270天", "2026-08-11", D("2000000"), D("2020453")),
    ("25国航SCP007", "2025-11-24", "270天", "2026-08-21", D("2000000"), D("2019560")),
    ("25国航CP001",  "2025-09-19", "365天", "2026-09-19", D("3000000"), D("3039822")),
]
mtn_26h1 = [
    ("24MTN001", "2024-06-05", 3, 2027, "2027-06-05", D("1000000"), D("1001604")),
    ("24MTN002", "2024-09-20", 3, 2027, "2027-09-20", D("3000000"), D("3047385")),
    ("24MTN003", "2024-11-12", 3, 2027, "2027-11-12", D("2000000"), D("2027214")),
    ("25MTN001", "2025-03-20", 3, 2028, "2028-03-20", D("2500000"), D("2514321")),
    ("25MTN002", "2025-03-24", 5, 2030, "2030-03-24", D("2000000"), D("2011663")),
    ("25MTN003", "2025-04-18", 3, 2028, "2028-04-18", D("2000000"), D("2007380")),
    ("25MTN004", "2025-04-25", 3, 2028, "2028-04-25", D("2500000"), D("2509377")),
    ("25MTN005", "2025-05-23", 3, 2028, "2028-05-23", D("3000000"), D("3005674")),
    ("25MTN006", "2025-05-27", 3, 2028, "2028-05-27", D("3000000"), D("3005063")),
    ("25MTN007", "2025-06-24", 3, 2028, "2028-06-24", D("2000000"), D("2000667")),
    ("25MTN008", "2025-09-18", 3, 2028, "2028-09-18", D("3000000"), D("3046073")),
    ("25MTN009", "2025-09-23", 3, 2028, "2028-09-23", D("3000000"), D("3045268")),
    ("25MTN010", "2025-12-19", 3, 2028, "2028-12-19", D("1500000"), D("1514749")),
    ("25MTN011", "2025-12-23", 3, 2028, "2028-12-23", D("1500000"), D("1514133")),
    ("26MTN001", "2026-04-29", 2, 2028, "2028-04-29", D("500000"),  D("501389")),
    ("26MTN002", "2026-05-28", 2, 2028, "2028-05-28", D("500000"),  D("500703")),
]
sum_scp_face = sum(x[4] for x in scp_cp_26h1)
sum_scp_book = sum(x[5] for x in scp_cp_26h1)
sum_mtn_face = sum(x[5] for x in mtn_26h1)
sum_mtn_book = sum(x[6] for x in mtn_26h1)
check("26H1短融面值合计=70亿", sum_scp_face / K2Y, D("70.00"), D("0"), "亿元")
check("26H1短融账面余额闭合", sum_scp_book, d26h1["st_bonds"], D("0"), "千元")
check("26H1 MTN面值合计=330亿", sum_mtn_face / K2Y, D("330.00"), D("0"), "亿元")
check("26H1 MTN账面余额闭合", sum_mtn_book, D("33252663"), D("0"), "千元")

mtn_by_year = {}
for row in mtn_26h1:
    mtn_by_year[row[3]] = mtn_by_year.get(row[3], D("0")) + row[5]
check("2027到期MTN=60亿", mtn_by_year[2027] / K2Y, D("60.00"), D("0"), "亿元")
check("2028到期MTN=250亿", mtn_by_year[2028] / K2Y, D("250.00"), D("0"), "亿元")
check("2030到期MTN=20亿", mtn_by_year[2030] / K2Y, D("20.00"), D("0"), "亿元")
check("MTN年度拆分闭合", sum(mtn_by_year.values()), sum_mtn_face, D("0"), "千元")
mtn_2028_share = mtn_by_year[2028] / sum_mtn_face * D("100")
check("2028到期MTN占比=75.76%", mtn_2028_share, D("75.76"), D("0.01"), "%")

# 26Q3 债券变动精确勾稽（26Q3现金流量表 9M26 - 26H1）
bond_issue_26q3 = D("9400000") - D("7400000")
bond_repay_26q3 = D("17400000") - D("10400000")
check("26Q3偿还债券=26H1存量短融70亿", bond_repay_26q3, sum_scp_face, D("0"), "千元")
check("26Q3非流动应付债券变动闭合(320+20-30=310亿)", D("32000000") + bond_issue_26q3 - D("3000000"), d26q3["bonds"], D("0"), "千元")

# 附注十 未折现金融负债到期期限墙（26H1 p.163 vs 25YE p.195）
liq_26h1 = {
    "1y": D("97656544"), "1_2y": D("82051869"), "2_5y": D("57905473"), "5y_plus": D("20561346"),
    "total": D("258175232"), "book": D("248403953"),
    "1y_int": D("6535260") + D("7099409") + D("700297") + D("28251280") + D("1631600") + D("18444303") + D("989160"),
}
liq_25ye = {
    "1y": D("100706896"), "1_2y": D("63006694"), "2_5y": D("86658606"), "5y_plus": D("19625073"),
    "total": D("269997269"), "book": D("258477939"),
}
check("26H1未折现金融负债横向闭合", liq_26h1["1y"] + liq_26h1["1_2y"] + liq_26h1["2_5y"] + liq_26h1["5y_plus"], liq_26h1["total"], D("0"), "千元")
check("25YE未折现金融负债横向闭合", liq_25ye["1y"] + liq_25ye["1_2y"] + liq_25ye["2_5y"] + liq_25ye["5y_plus"], liq_25ye["total"], D("0"), "千元")
liq_1_2y_jump = (liq_26h1["1_2y"] - liq_25ye["1_2y"]) / K2Y
liq_1_2y_jump_pct = (liq_26h1["1_2y"] / liq_25ye["1_2y"] - D("1")) * D("100")
check("26H1 1-2年到期墙跳升+190.45亿", liq_1_2y_jump, D("190.45"), D("0.01"), "亿元")
check("26H1 1-2年到期墙增幅+30.23%", liq_1_2y_jump_pct, D("30.23"), D("0.01"), "%")

# 银行授信序列（已核年报原件 + 公开债市参考）
credit_lines = {
    "2021YE": {"total_y": D("1754.05"), "used_y": D("619.28"), "unused_y": D("1134.77"), "source": "2021年报 p.22/205"},
    "2022YE": {"total_y": D("1961.01"), "used_y": D("851.56"), "unused_y": D("1109.45"), "source": "2022年报 p.21/207"},
    "2024YE": {"total_y": D("2322.46"), "used_y": D("881.40"), "unused_y": D("1441.06"), "source": "2024年报 p.20/208"},
    "2026_TDFI45_ref": {"total_y": D("2905.11"), "used_y": D("805.46"), "unused_y": D("2099.65"), "source": "公开债市披露(待核原件) NAFMII TDFI45"},
}
for k, v in credit_lines.items():
    check(f"授信额度闭合({k})", v["used_y"] + v["unused_y"], v["total_y"], D("0.01"), "亿元")

# ============================================================
# 3. 模块 2：现金质量三层穿透、中航财务资金墙与定增资金去向
# ============================================================
cash_fx_26h1 = {"usd_rmb": D("3056738"), "hkd_rmb": D("1103682"), "eur_rmb": D("259588"), "overseas": D("2484680")}
fx_cash_total_26h1 = cash_fx_26h1["usd_rmb"] + cash_fx_26h1["hkd_rmb"] + cash_fx_26h1["eur_rmb"]
check("26H1主要外币现金合计=44.20亿", fx_cash_total_26h1 / K2Y, D("44.20"), D("0.01"), "亿元")
check("26H1境外存款占比=15.87%", cash_fx_26h1["overseas"] / d26h1["cash_total"] * D("100"), D("15.87"), D("0.01"), "%")

# 央行法定存款准备金净变动（现金流附注 p.138 / p.171 / p.182，正=净减少/释放现金，负=净增加/冻结现金）
stat_reserve_cf = {"FY23": D("223804"), "FY24": D("-226072"), "FY25": D("18686"), "26H1": D("4716")}

# 中航财务公司 26H1 关键数据（财务公司风险持续评估报告 p.7 + 26H1 p.117, 158）
finco_26h1 = {
    "assets_k": D("14357536.7"),
    "liab_k": D("12267233.3"),
    "equity_k": D("2090303.4"),
    "rev_k": D("77803.9"),
    "pbt_k": D("48357.3"),
    "np_k": D("36267.9"),
    "dep_cnac_k": D("531497"),
    "dep_jv_k": D("47130"),
    "dep_other_rpt_k": D("6078650"),  # 主为国货航等
    "dep_total_k": D("6657277"),
    "dep_25ye_k": D("8212687"),
    "dep_24ye_k": D("4891502"),
    "cnac_credit_k": D("8500000"),
    "cnac_max_loan_k": D("70000"),
    "aircargo_credit_k": D("4000000"),
    "aircargo_max_loan_k": D("0"),
}
check("中航财务资产=负债+权益", finco_26h1["liab_k"] + finco_26h1["equity_k"], finco_26h1["assets_k"], D("0.5"), "千元")
check("26H1财司吸收关联存款明细闭合", finco_26h1["dep_cnac_k"] + finco_26h1["dep_jv_k"] + finco_26h1["dep_other_rpt_k"], finco_26h1["dep_total_k"], D("0"), "千元")
check("26H1财司关联存款净流出=-15.55亿", (finco_26h1["dep_total_k"] - finco_26h1["dep_25ye_k"]) / K2Y, D("-15.55"), D("0.01"), "亿元")

# 定增专户余额（募集资金专项报告 p.4，元转千元）
placement_net_k = D("19990463.005")
placement_used_k = D("16874813.347")
placement_bal_k = D("3126193.644")
check("定增使用进度=84.41%", placement_used_k / placement_net_k * D("100"), D("84.41"), D("0.01"), "%")

# 纯自有自由经营现金（26H1 C&E - 财司关联存款 - 定增专户余款）
free_own_cash_26h1 = d26h1["ce"] - finco_26h1["dep_total_k"] - placement_bal_k
daily_op_outflow_26h1 = D("91345847") / D("182")  # 26H1 经营活动现金流出小计 / 182天
free_cash_days_26h1 = free_own_cash_26h1 / daily_op_outflow_26h1
check("26H1纯自有经营自由现金=43.56亿", free_own_cash_26h1 / K2Y, D("43.56"), D("0.01"), "亿元")
check("26H1纯自有自由现金覆盖日均流出天数", free_cash_days_26h1, D("8.68"), D("0.05"), "天")

# ============================================================
# 4. 模块 3：四大隐性暗雷（DTA / 未确认亏损 / 商誉 / 退租大修 / 抵押率）
# ============================================================
# 4.1 DTA & DTL 三层拆壳（26H1 p.111-112 & FY25 p.146-147）
dta_26h1 = {
    "impair": D("329205"),
    "tax_loss": D("3965191"),
    "interco": D("272561"),
    "accrued_exp": D("7202744"),
    "lease_prov": D("7662616"),
    "fvtpl": D("19"),
    "gross_total": D("19432336"),
    "offset": D("8279289"),
    "net": D("11153047"),
}
dtl_26h1 = {
    "ppe_dep": D("962237"),
    "rou": D("7142692"),
    "mna": D("21365"),
    "fvoci_eq": D("151734"),
    "fvoci_debt": D("7438"),
    "unreal_eq": D("54423"),
    "other": D("79251"),
    "gross_total": D("8419140"),
    "offset": D("8279289"),
    "net": D("139851"),
}
check("26H1未经抵销DTA闭合", sum(v for k, v in dta_26h1.items() if k not in ("gross_total", "offset", "net")), dta_26h1["gross_total"], D("0"), "千元")
check("26H1抵销后DTA净额闭合", dta_26h1["gross_total"] - dta_26h1["offset"], dta_26h1["net"], D("0"), "千元")
check("26H1未经抵销DTL闭合", sum(v for k, v in dtl_26h1.items() if k not in ("gross_total", "offset", "net")), dtl_26h1["gross_total"], D("0"), "千元")
check("26H1抵销后DTL净额闭合", dtl_26h1["gross_total"] - dtl_26h1["offset"], dtl_26h1["net"], D("0"), "千元")
check("26H1租赁/ROU DTA-DTL互抵净额", (dta_26h1["lease_prov"] - dtl_26h1["rou"]) / K2Y, D("5.20"), D("0.01"), "亿元")

dta_tax_loss_25ye = D("3964920")
dta_tax_loss_24ye = D("6305985")
check("FY25已确认亏损DTA猛冲=-23.41亿", (dta_tax_loss_25ye - dta_tax_loss_24ye) / K2Y, D("-23.41"), D("0.01"), "亿元")

# 未确认可抵扣亏损到期墙（税基，千元；26H1 p.112）
unrec_26h1 = {
    "2026": D("20732108"),
    "2027": D("42822456"),
    "2028": D("11601462"),
    "2029": D("2595792"),
    "2030": D("772010"),
    "2031": D("4798066"),
    "indefinite_hk": D("21931"),
    "total": D("83343825"),
}
check("26H1未确认亏损年度闭合", sum(v for k, v in unrec_26h1.items() if k != "total"), unrec_26h1["total"], D("0"), "千元")
unrec_26_27 = unrec_26h1["2026"] + unrec_26h1["2027"]
unrec_26_27_pct = unrec_26_27 / unrec_26h1["total"] * D("100")
check("2026-2027两年到期未确认亏损=635.55亿", unrec_26_27 / K2Y, D("635.55"), D("0.01"), "亿元")
check("2026-2027到期占比=76.26%", unrec_26_27_pct, D("76.26"), D("0.01"), "%")

# 26H1 所得税调节表闭合（26H1 p.134）
tax_rec_26h1 = D("-782859") + D("-383004") + D("-119199") + D("-7274") + D("13239") + D("1570320") + D("2917")
check("26H1所得税调节闭合=2.94亿", tax_rec_26h1, D("294140"), D("0"), "千元")

# 有效税负曲线条件测算（假定盈利子公司固定产生约 2.5亿当期税；合联营免税收益约 35亿；主体尚有亏损子公司未确认DTA）
# 注：如母公司/盈利子公司开始盈利且先抵扣未确认亏损，法定税率渐进显现；模拟不同 PBT 下的有效税负与税盾失效区间
tax_curve = []
for pbt_y in [D("-50"), D("-20"), D("0"), D("20"), D("50"), D("80"), D("120"), D("150")]:
    if pbt_y <= D("0"):
        # 亏损期：少数盈利子公司刚性缴税 ~2.5-3.0亿 + 若 DTA 冲回另计（此处不含一次性冲回）
        eff_tax = D("2.80")
    elif pbt_y <= D("50"):
        # 低盈利期：盈利子公司先抵未确认亏损，部分实缴 + 合联营投资收益(~35亿)免税
        taxable = max(D("0"), pbt_y - D("35"))
        eff_tax = D("2.80") + taxable * D("0.15")
    else:
        # 较强盈利期：逐步消耗2028+亏损盾，过渡至 ~15%-20% 混合有效税率（剔免税联营收益后约 25%）
        taxable_norm = max(D("0"), pbt_y - D("35"))
        eff_tax = D("2.80") + taxable_norm * D("0.20")
    etr = (eff_tax / pbt_y * D("100")) if pbt_y != D("0") else None
    tax_curve.append({
        "pbt_yi": RF(pbt_y, 0),
        "est_tax_ex_dta_wo_yi": RF(eff_tax, 2),
        "etr_pct": RF(etr, 1) if etr is not None else None,
        "after_tax_with_39_65_wo_yi": RF(pbt_y - eff_tax - D("39.65"), 2),
    })

# 4.2 商誉减值敏感性（26H1 p.110 & FY25 p.145）
gw_sd_gross = D("2995757")
gw_sd_imp = D("483552")
gw_sd_net = gw_sd_gross - gw_sd_imp
gw_sz_net = D("1099975")
gw_oth_net = D("131945") - D("129735")
check("26H1商誉净值明细闭合", gw_sd_net + gw_sz_net + gw_oth_net, d26q3["goodwill"], D("0"), "千元")
check("山航商誉已计提比例=16.14%", gw_sd_imp / gw_sd_gross * D("100"), D("16.14"), D("0.01"), "%")

# 条件 DCF 资产组估值敏感性（山航 CGU 基数取 ~270亿账面净运营资产/EV锚；深航 CGU 取 ~520亿；以 WACC=9.45%, g=2.0% 锚定零减值临界点反推隐含稳态 FCF）
def gw_dcf_sensitivity(base_ev: Decimal, rev_annual: Decimal, wacc0: Decimal, g0: Decimal, headroom0: Decimal, gw_cap: Decimal):
    # 由 Gordon 近似 base_ev + headroom0 = FCF0 * (1+g0) / (wacc0 - g0) 反推基期隐含永续 FCF0
    pv_target = base_ev + headroom0
    fcf0 = pv_target * (wacc0 - g0) / (D("1") + g0)
    grid = []
    for dw_bps in [D("0"), D("50"), D("100")]:
        w = wacc0 + dw_bps / D("10000")
        for dg_bps in [D("0"), D("-50")]:
            g = g0 + dg_bps / D("10000")
            for dm_pct in [D("0"), D("-1"), D("-2")]:
                # 假设 EBITDA 率变动 dm_pct 全额传导至税前自由现金流（简化近似 0.75 留存）
                fcf = fcf0 + rev_annual * (dm_pct / D("100")) * D("0.75")
                pv = fcf * (D("1") + g) / (w - g)
                gap = pv - base_ev  # <0 表示减值缺口
                imp = min(gw_cap, max(D("0"), -gap))
                grid.append({
                    "wacc_pct": RF(w * D("100"), 2),
                    "g_pct": RF(g * D("100"), 2),
                    "margin_chg_pct": RF(dm_pct, 1),
                    "pv_minus_carrying_yi": RF(gap, 2),
                    "implied_gw_imp_yi": RF(imp, 2),
                })
    return {"base_ev_yi": RF(base_ev, 1), "implied_steady_fcf_yi": RF(fcf0, 2), "grid": grid}

# 山航：FY25 刚减值 4.84亿 → 25YE headroom = 0（26H1 年化营收 213.02亿，资产总额 345.45亿 -> CGU 近似 ~270亿）
sd_gw_sens = gw_dcf_sensitivity(D("270"), D("213.02"), D("0.0945"), D("0.02"), D("0"), gw_sd_net / K2Y)
# 深航：FY25 零减值，假设乐观缓冲 headroom = 15亿（26H1 年化营收 353.48亿，资产总额 669.39亿 -> CGU 近似 ~520亿）
sz_gw_sens = gw_dcf_sensitivity(D("520"), D("353.48"), D("0.0945"), D("0.02"), D("15"), gw_sz_net / K2Y)

# 4.3 跨 CAS 四科目 220.17亿 退租大修与复原义务 零误差对账（26H1 p.120, 122 vs H股 p.37）
ret_cur_ap = D("1961301")
ret_cur_prov = D("467759")
ret_nc_ltp = D("17666648") - D("1961301")
ret_nc_prov = D("3882099")
check("26H1退租大修流动端CAS≈IFRS(差1千元)", ret_cur_ap + ret_cur_prov, D("2429059"), D("1"), "千元")
check("26H1退租大修非流动端CAS==IFRS(零误差)", ret_nc_ltp + ret_nc_prov, D("19587446"), D("0"), "千元")
ret_total_26h1 = ret_cur_ap + ret_cur_prov + ret_nc_ltp + ret_nc_prov
ret_total_25ye = D("2416213") + D("20149949")  # H股26H1 p.37 25YE 对比列
check("26H1退租大修及复原总义务=220.17亿", ret_total_26h1 / K2Y, D("220.17"), D("0.01"), "亿元")
check("26H1退租准备首次净减少=-5.50亿", (ret_total_26h1 - ret_total_25ye) / K2Y, D("-5.50"), D("0.01"), "亿元")

# 退租准备历史曲线（长期应付款附注总额，亿元）
ret_history_ltp = {
    "2021YE": D("63.73"),
    "2022YE": D("75.00"),  # 注：未在此脚本使用校验，仅在报表标注核对值
    "2023YE": D("137.39"),
    "2024YE": D("159.39"),
    "2025YE": D("181.66"),
    "2026H1": D("176.67"),
}
# 4.4 低资产抵押率（正面安全垫，26H1 p.106, 110, 105）
pledged_ppe = D("5191303")
pledged_land = D("22251")
ppe_net_26h1 = D("116643576")
aircraft_net_26h1 = D("91835591")
check("26H1固定资产抵押率=4.45%", pledged_ppe / ppe_net_26h1 * D("100"), D("4.45"), D("0.01"), "%")
check("26H1抵押物占固定资产净值=4.47%", (pledged_ppe + pledged_land) / ppe_net_26h1 * D("100"), D("4.47"), D("0.01"), "%")
check("26H1抵押物占自有飞机发动机净值上限", (pledged_ppe) / aircraft_net_26h1 * D("100"), D("5.65"), D("0.01"), "%")

# ============================================================
# 5. 模块 4：间接法 OCF 零误差闭合、票证结算与三层 True FCF / FCFE
# ============================================================
# 间接法调节项（来源：21FY p.181 / 22FY p.183 / 24FY p.182 / 25FY p.171 / 26H1 p.138，单位：千元）
indirect_ocf = {
    "FY21": {
        "np": D("-18829370"), "impair": D("337434"), "credit": D("-163148"),
        "ip_da": D("6336"), "ppe_da": D("9149469"), "rou_da": D("11580842"),
        "intang_da": D("209405"), "lt_pre_da": D("127912"),
        "disp": D("-23148"), "fv": D("404"), "fin_exp": D("4147560"), "inv_inc": D("745870"),
        "dta_chg": D("-3008591"), "dtl_chg": D("8275"),
        "wc_inv": D("-294893"), "wc_rec": D("-796868"), "wc_pay": D("9690283"),
        "reported_ocf": D("12887772"), "finco_dep_cf": None,
    },
    "FY22": {
        "np": D("-45175914"), "impair": D("65752"), "credit": D("-20784"),
        "ip_da": D("5215"), "ppe_da": D("8669421"), "rou_da": D("12347567"),
        "intang_da": D("223254"), "lt_pre_da": D("68296"),
        "disp": D("-26733"), "fv": D("-168"), "fin_exp": D("10332555"), "inv_inc": D("26534"),
        "dta_chg": D("-716898"), "dtl_chg": D("-15796"),
        "wc_inv": D("-468187"), "wc_rec": D("2894224"), "wc_pay": D("-4970395"),
        "reported_ocf": D("-16762057"), "finco_dep_cf": None,
    },
    "FY23": {
        "np": D("-1569219"), "impair": D("222103"), "credit": D("24617"),
        "ip_da": D("12632"), "ppe_da": D("11454107"), "rou_da": D("15361307"),
        "intang_da": D("293091"), "lt_pre_da": D("79025"),
        "disp": D("-919238"), "fv": D("893"), "fin_exp": D("7373280"), "inv_inc": D("-3047358"),
        "dta_chg": D("-226811"), "dtl_chg": D("-92748"),
        "wc_inv": D("-623648"), "wc_rec": D("-5284237"), "wc_pay": D("12360674"),
        "reported_ocf": D("35418470"), "finco_dep_cf": D("-705149"),
    },
    "FY24": {
        "np": D("-2450090"), "impair": D("156000"), "credit": D("-9507"),
        "ip_da": D("14910"), "ppe_da": D("13300186"), "rou_da": D("15507243"),
        "intang_da": D("286918"), "lt_pre_da": D("92443"),
        "disp": D("-977950"), "fv": D("-54"), "fin_exp": D("6636915"), "inv_inc": D("-2897364"),
        "dta_chg": D("795832"), "dtl_chg": D("-198981"),
        "wc_inv": D("-432413"), "wc_rec": D("-1088440"), "wc_pay": D("5810059"),
        "reported_ocf": D("34545707"), "finco_dep_cf": D("-2194012"),
    },
    "FY25": {
        "np": D("-3524826"), "impair": D("586080"), "credit": D("-18911"),
        "ip_da": D("14912"), "ppe_da": D("14776563"), "rou_da": D("15638779"),
        "intang_da": D("292552"), "lt_pre_da": D("123268"),
        "disp": D("-133761"), "fv": D("-2413"), "fin_exp": D("4656579"), "inv_inc": D("-3487409"),
        "dta_chg": D("1623403"), "dtl_chg": D("10178"),
        "wc_inv": D("-589934"), "wc_rec": D("646067"), "wc_pay": D("11434086"),
        "reported_ocf": D("42045213"), "finco_dep_cf": D("3318485"),
    },
    "25H1": {
        "np": D("-2710958"), "impair": D("85154"), "credit": D("2087"),
        "ip_da": D("7456"), "ppe_da": D("7003666"), "rou_da": D("7680338"),
        "intang_da": D("148018"), "lt_pre_da": D("60076"),
        "disp": D("-12620"), "fv": D("-663"), "fin_exp": D("2428854"), "inv_inc": D("-1370349"),
        "dta_chg": D("-199761"), "dtl_chg": D("-970"),
        "wc_inv": D("-527291"), "wc_rec": D("-1354582"), "wc_pay": D("6592695"),
        "reported_ocf": D("17831150"), "finco_dep_cf": D("1800439"),
    },
    "26H1": {
        "np": D("-3425574"), "impair": D("47230"), "credit": D("7616"),
        "ip_da": D("7455"), "ppe_da": D("7563700"), "rou_da": D("8099101"),
        "intang_da": D("138271"), "lt_pre_da": D("77953"),
        "disp": D("-5044"), "fv": D("-259"), "fin_exp": D("1598235"), "inv_inc": D("-1766488"),
        "dta_chg": D("157114"), "dtl_chg": D("6185"),
        "wc_inv": D("-803820"), "wc_rec": D("-3101024"), "wc_pay": D("5066028"),
        "reported_ocf": D("13666679"), "finco_dep_cf": D("-1555410"),
    },
}

indirect_summary = {}
for p, row in indirect_ocf.items():
    wc = row["wc_inv"] + row["wc_rec"] + row["wc_pay"]
    calc = sum(v for k, v in row.items() if k not in ("reported_ocf", "finco_dep_cf"))
    check(f"间接法OCF零误差闭合({p})", calc, row["reported_ocf"], D("0"), "千元")
    ocf_ex_wc = row["reported_ocf"] - wc
    ocf_ex_finco = (row["reported_ocf"] - row["finco_dep_cf"]) if row["finco_dep_cf"] is not None else None
    indirect_summary[p] = {
        "ocf_yi": RF(row["reported_ocf"] / K2Y, 2),
        "wc_yi": RF(wc / K2Y, 2),
        "ocf_ex_wc_yi": RF(ocf_ex_wc / K2Y, 2),
        "finco_dep_cf_yi": RF(row["finco_dep_cf"] / K2Y, 2) if row["finco_dep_cf"] is not None else None,
        "ocf_ex_finco_yi": RF(ocf_ex_finco / K2Y, 2) if ocf_ex_finco is not None else None,
        "da_total_yi": RF((row["ip_da"] + row["ppe_da"] + row["rou_da"] + row["intang_da"] + row["lt_pre_da"]) / K2Y, 2),
    }

# 三层现金流全景（FY21 - 9M26 + TTM26Q3，单位：千元）
# 注意：div_int_paid 为“偿付利息、分配股利支付的现金”绝对值；min_div 为“其中：子公司支付给少数股东的股利”绝对值；
#       inv_div_rec 为“取得投资收益收到的现金”（含国泰等现金分红）
cf_series = {
    "FY21": {"ocf": D("12887772"), "capex": D("6074638"), "lease_cf": D("15082110"), "div_int_paid": D("5783848"), "min_div": D("26549"), "inv_div_rec": D("115443")},
    "FY22": {"ocf": D("-16762057"), "capex": D("7637994"), "lease_cf": D("17561884"), "div_int_paid": D("6580039"), "min_div": D("643"), "inv_div_rec": D("276078")},
    "FY23": {"ocf": D("35418470"), "capex": D("22769344"), "lease_cf": D("25400182"), "div_int_paid": D("7530700"), "min_div": D("16734"), "inv_div_rec": D("215174")},
    "FY24": {"ocf": D("34545707"), "capex": D("20104315"), "lease_cf": D("19121281"), "div_int_paid": D("6581177"), "min_div": D("19491"), "inv_div_rec": D("1596521")},
    "FY25": {"ocf": D("42045213"), "capex": D("17561276"), "lease_cf": D("19002842"), "div_int_paid": D("5700816"), "min_div": D("29833"), "inv_div_rec": D("1491848")},
    "25H1": {"ocf": D("17831150"), "capex": D("8219667"), "lease_cf": D("9185178"), "div_int_paid": D("3003178"), "min_div": D("0"), "inv_div_rec": D("937323")},
    "9M25": {"ocf": D("34076814"), "capex": D("10751934"), "lease_cf": D("13308890"), "div_int_paid": D("4423147"), "min_div": D("15134"), "inv_div_rec": D("1060259")},
    "26H1": {"ocf": D("13666679"), "capex": D("15536076"), "lease_cf": D("9072733"), "div_int_paid": D("2455764"), "min_div": D("17551"), "inv_div_rec": D("1087391")},
    "9M26": {"ocf": D("25624541"), "capex": D("24479922"), "lease_cf": D("13362171"), "div_int_paid": D("3629374"), "min_div": D("17551"), "inv_div_rec": D("1290315")},
}
# 派生 TTM(26Q3) = FY25 + 9M26 - 9M25
cf_series["TTM_26Q3"] = {
    k: cf_series["FY25"][k] + cf_series["9M26"][k] - cf_series["9M25"][k]
    for k in cf_series["FY25"]
}

cf_summary = {}
for p, c in cf_series.items():
    fcf_simple = c["ocf"] - c["capex"]
    true_fcf = fcf_simple - c["lease_cf"]
    interest_paid_net_min = c["div_int_paid"] - c["min_div"]  # 母/子公司均无普通股派息，此处实为现金付息
    true_fcfe = true_fcf - interest_paid_net_min + c["inv_div_rec"]
    cf_summary[p] = {
        "ocf_yi": RF(c["ocf"] / K2Y, 2),
        "capex_yi": RF(c["capex"] / K2Y, 2),
        "lease_cf_yi": RF(c["lease_cf"] / K2Y, 2),
        "fcf_simple_yi": RF(fcf_simple / K2Y, 2),
        "true_fcf_yi": RF(true_fcf / K2Y, 2),
        "cash_interest_paid_yi": RF(interest_paid_net_min / K2Y, 2),
        "inv_div_rec_yi": RF(c["inv_div_rec"] / K2Y, 2),
        "true_fcfe_yi": RF(true_fcfe / K2Y, 2),
    }

check("FY25 True FCF=+54.81亿", D(str(cf_summary["FY25"]["true_fcf_yi"])), D("54.81"), D("0.01"), "亿元")
check("FY25 True FCFE=+13.02亿", D(str(cf_summary["FY25"]["true_fcfe_yi"])), D("13.02"), D("0.02"), "亿元")
check("9M26 True FCF=-122.18亿", D(str(cf_summary["9M26"]["true_fcf_yi"])), D("-122.18"), D("0.01"), "亿元")
check("9M26 True FCFE=-145.39亿", D(str(cf_summary["9M26"]["true_fcfe_yi"])), D("-145.39"), D("0.02"), "亿元")
check("TTM True FCF=-167.53亿", D(str(cf_summary["TTM_26Q3"]["true_fcf_yi"])), D("-167.53"), D("0.01"), "亿元")
check("9M26 Capex同比+127.68%", (cf_series["9M26"]["capex"] / cf_series["9M25"]["capex"] - D("1")) * D("100"), D("127.68"), D("0.01"), "%")

# 26H1 管理层 Capex 120.75亿 vs 现金流 Capex 155.36亿 差额
check("26H1现金流Capex与管理层披露差额=34.61亿", D("155.36") - D("120.75"), D("34.61"), D("0.01"), "亿元")

# 票证结算季节性（亿元）
ticket_settle = {
    "2024YE": D("110.99"),
    "2025Q3": D("122.00"),
    "2025YE": D("112.22"),
    "2026Q1": D("128.49"),
    "2026H1": D("139.37"),
    "2026Q3": D("143.18"),
}
check("9M26票证结算较年初净增=+30.96亿", ticket_settle["2026Q3"] - ticket_settle["2025YE"], D("30.96"), D("0.01"), "亿元")

# ============================================================
# 6. 模块 5：机队订单账本、折扣估算与 2027E-2030E 平衡表
# ============================================================
# 26H1 p.12 引进/退出计划 vs FY25 p.24 对比
fleet_plan = {
    "2026": {"in_25fy": 40, "in_26h1": 39, "out_26h1": 22, "net_26h1": 17, "detail_26h1": "A320:17, B737:10, B787:2, C919:10"},
    "2027": {"in_25fy": 61, "in_26h1": 44, "out_26h1": 13, "net_26h1": 31, "detail_26h1": "A320:11, B737:13, B787:10, C919:10"},
    "2028": {"in_25fy": 70, "in_26h1": 80, "out_26h1": 13, "net_26h1": 67, "detail_26h1": "A320:29, B737:33, B787:3, C919:15"},
}
check("2027计划较FY25推迟17架", D(fleet_plan["2027"]["in_25fy"] - fleet_plan["2027"]["in_26h1"]), D("17"), D("0"), "架")
check("2028交付净增67架", D(fleet_plan["2028"]["in_26h1"] - fleet_plan["2028"]["out_26h1"]), D("67"), D("0"), "架")

# 大额订单目录价与合理折扣估算（按 SAFE 2026-12-18 USD/CNY = 6.7060 折算；实付 45% / 50% / 55% 区间）
orders = {
    "C919_100_2024": {"count": 100, "undelivered": 89, "list_usd_yi": D("108.0"), "years": "2024-2031"},
    "A320NEO_60_2025": {"count": 60, "undelivered": 60, "list_usd_yi": D("95.3"), "years": "2028-2032"},
    "A350_15_2026": {"count": 15, "undelivered": 15, "list_usd_yi": D("60.9"), "years": "2029-2032"},
    "SZ_A320NEO_40_2026": {"count": 40, "undelivered": 40, "list_usd_yi": D("63.5"), "years": "2029-2032"},
}
new_2607_usd = orders["A350_15_2026"]["list_usd_yi"] + orders["SZ_A320NEO_40_2026"]["list_usd_yi"]
check("2026-07新签目录价合计=$124.4亿", new_2607_usd, D("124.4"), D("0"), "亿美元")
new_2607_rmb_list = new_2607_usd * USD_CNY
all_3_list_usd = orders["A320NEO_60_2025"]["list_usd_yi"] + new_2607_usd + orders["C919_100_2024"]["list_usd_yi"] * (D("89") / D("100"))
all_3_list_rmb = all_3_list_usd * USD_CNY
check("三大未交订单目录价折RMB(含89架C919)", all_3_list_rmb, D("2117.89"), D("0.1"), "亿元")

# 实付折扣 45% / 50% / 55% + 自购占 60%（其余 40% 进租赁）估算
discount_table = {}
for pay_ratio in [D("0.45"), D("0.50"), D("0.55")]:
    eff_rmb = all_3_list_rmb * pay_ratio
    cash_capex_share = eff_rmb * D("0.60")
    discount_table[f"pay_{int(pay_ratio*100)}pct"] = {
        "effective_total_rmb_yi": RF(eff_rmb, 1),
        "cash_capex_60pct_yi": RF(cash_capex_share, 1),
        "lease_fin_40pct_yi": RF(eff_rmb * D("0.40"), 1),
    }

# 2027E-2030E 三情景现金/债务滚续平衡表（起始锚：2026Q3 标准债 2,104.03亿 / 穿透全口径净负债 2,110.06亿；简化近似 2026E 末净负债 ≈ 2,160亿）
capex_base_path = {2027: D("210"), 2028: D("260"), 2029: D("240"), 2030: D("230")}
lease_cf_path = {2027: D("195"), 2028: D("205"), 2029: D("215"), 2030: D("220")}
bond_mat_path = {2027: D("60"), 2028: D("250"), 2029: D("0"), 2030: D("20")}
# 注：净现金付息-联营分红（2026年化约 48 - 14 = 34亿；略随净负债变动简化定锚 34-42亿）
scenarios_ocf = {
    "optimistic_low_oil": {
        "label": "乐观（油价回落$60–65，Yield稳增）",
        "ocf": {2027: D("500"), 2028: D("540"), 2029: D("560"), 2030: D("580")},
        "net_int_div": {2027: D("32"), 2028: D("30"), 2029: D("26"), 2030: D("22")},
    },
    "base_normal_oil": {
        "label": "基准（油价常态$68–75，温和修复）",
        "ocf": {2027: D("410"), 2028: D("440"), 2029: D("460"), 2030: D("475")},
        "net_int_div": {2027: D("36"), 2028: D("37"), 2029: D("37"), 2030: D("36")},
    },
    "stagflation_high_oil": {
        "label": "滞胀（高油$85+，人民币承压）",
        "ocf": {2027: D("290"), 2028: D("300"), 2029: D("320"), 2030: D("330")},
        "net_int_div": {2027: D("40"), 2028: D("46"), 2029: D("52"), 2030: D("58")},
    },
}

# 初始净负债取 2026Q3 估算穿透净负债 2,110.06 亿 + 2026Q4 淡季预计增债 ~50 亿 = 2,160 亿
START_ND_2026YE = D("2160")
proj_tables = {}
for sc_key, sc in scenarios_ocf.items():
    nd = START_ND_2026YE
    rows = []
    cum_true_fcf = D("0")
    cum_true_fcfe = D("0")
    for yr in [2027, 2028, 2029, 2030]:
        ocf = sc["ocf"][yr]
        cap = capex_base_path[yr]
        lcf = lease_cf_path[yr]
        nid = sc["net_int_div"][yr]
        true_fcf = ocf - cap - lcf
        true_fcfe = true_fcf - nid
        # 净负债简化滚续（注：租赁负债本金摊销已含于 lcf；近似若无新增股权融资，净负债随 -true_fcfe 变动，同时考虑每年新增经营租赁入表约 +30亿净差，此处仅做纯现金债务增减净额）
        nd = nd - true_fcfe
        cum_true_fcf += true_fcf
        cum_true_fcfe += true_fcfe
        rows.append({
            "year": yr,
            "ocf_yi": RF(ocf, 1),
            "capex_est_yi": RF(cap, 1),
            "lease_cf_est_yi": RF(lcf, 1),
            "true_fcf_yi": RF(true_fcf, 1),
            "net_int_minus_div_yi": RF(nid, 1),
            "true_fcfe_yi": RF(true_fcfe, 1),
            "mtn_maturity_yi": RF(bond_mat_path[yr], 0),
            "refi_need_excl_roll_yi": RF(bond_mat_path[yr] + max(D("0"), -true_fcfe), 1),
            "ending_pen_net_debt_yi": RF(nd, 1),
        })
    proj_tables[sc_key] = {
        "label": sc["label"],
        "cum_true_fcf_27_30_yi": RF(cum_true_fcf, 1),
        "cum_true_fcfe_27_30_yi": RF(cum_true_fcfe, 1),
        "end_net_debt_2030_yi": RF(nd, 1),
        "years": rows,
    }

# 校验 2027-2030 基准情景 True FCF 转正生死线（OCF >= capex + lease_cf）
breakeven_2027 = capex_base_path[2027] + lease_cf_path[2027]
breakeven_2028 = capex_base_path[2028] + lease_cf_path[2028]
check("2027 True FCF转正生死线=405亿", breakeven_2027, D("405"), D("0"), "亿元")
check("2028 True FCF转正生死线=465亿", breakeven_2028, D("465"), D("0"), "亿元")

# ============================================================
# 汇总检查 & 输出 JSON
# ============================================================
passed = sum(1 for c in checks if c["passed"])
failed = sum(1 for c in checks if not c["passed"])

output = {
    "meta": {
        "company": "中国国航 (601111.SH / 00753.HK)",
        "chapter": "第 3 章｜资产负债表排雷（2,104 亿债务 + 财务公司 + 商誉/DTA）与真实 True FCF 审计",
        "valuation_date": VALUATION_DATE,
        "usd_cny": str(USD_CNY),
        "hkd_cny": str(HKD_CNY),
        "price_a_rmb": str(PRICE_A),
        "price_h_hkd": str(PRICE_H_HKD),
        "price_h_rmb": R(PRICE_H_RMB, 4),
        "shares_total": int(SHARES_TOTAL),
        "checks_total": len(checks),
        "checks_passed": passed,
        "checks_failed": failed,
    },
    "debt_reconciliation_yi": {
        "2024YE": {
            "std_debt": RF(d24ye_std / K2Y, 2),
            "mgmt_debt": RF(d24ye_mgmt / K2Y, 2),
            "finco_dep": RF(d24ye_finco_dep / K2Y, 2),
            "full_pen_debt": RF(d24ye_full / K2Y, 2),
            "ce": RF(d24ye_ce / K2Y, 2),
            "net_debt_mgmt": RF((d24ye_mgmt - d24ye_ce) / K2Y, 2),
            "net_debt_full": RF((d24ye_full - d24ye_ce) / K2Y, 2),
        },
        "2025YE": {
            "std_debt": RF(std_debt_25ye / K2Y, 2),
            "core_debt": RF(core_debt_25ye / K2Y, 2),
            "notes_payable": RF(d25ye["notes_payable"] / K2Y, 2),
            "cnac_st_loan": RF(d25ye["cnac_st_loan"] / K2Y, 2),
            "cnac_lt_loan": RF(d25ye["cnac_lt_loan"] / K2Y, 2),
            "excess_fin_fee_slb": RF(d25ye["excess_fin_fee"] / K2Y, 2),
            "recon_mgmt_debt": RF(recon_mgmt_25ye / K2Y, 2),
            "mgmt_debt": RF(d25ye["mgmt_total_debt"] / K2Y, 2),
            "diff_mgmt_k": int(diff_mgmt_25ye),
            "finco_dep": RF((d25ye["finco_dep_cur"] + d25ye["finco_dep_lt"]) / K2Y, 2),
            "full_pen_debt": RF(full_debt_25ye / K2Y, 2),
            "ce": RF(d25ye["ce"] / K2Y, 2),
            "net_debt_mgmt": RF(net_debt_mgmt_25ye / K2Y, 2),
            "net_debt_full": RF(net_debt_full_25ye / K2Y, 2),
        },
        "2026H1": {
            "std_debt": RF(std_debt_26h1 / K2Y, 2),
            "core_debt": RF(core_debt_26h1 / K2Y, 2),
            "notes_payable": RF(d26h1["notes_payable"] / K2Y, 2),
            "cnac_st_loan": RF(d26h1["cnac_st_loan"] / K2Y, 2),
            "cnac_lt_loan": RF(d26h1["cnac_lt_loan"] / K2Y, 2),
            "excess_fin_fee_slb": RF(d26h1["excess_fin_fee"] / K2Y, 2),
            "recon_mgmt_debt": RF(recon_mgmt_26h1 / K2Y, 2),
            "mgmt_debt": RF(d26h1["mgmt_total_debt"] / K2Y, 2),
            "diff_mgmt_k": int(diff_mgmt_26h1),
            "plan_cited_2205_93_note": "立项表注记差额51.93亿系口径对比遗留，实测标准金融债2135.03+财司存款66.57+长期拆借9.00=2210.61亿，而管理层口径2154.00亿已精准包含应付票据6.99+短期拆借10.01+长期拆借9.00+超额融资费7.33且剔除财司关联存款66.57",
            "finco_dep": RF((d26h1["finco_dep_cur"] + d26h1["finco_dep_lt"]) / K2Y, 2),
            "full_pen_debt": RF(full_debt_26h1 / K2Y, 2),
            "ce": RF(d26h1["ce"] / K2Y, 2),
            "net_debt_mgmt": RF(net_debt_mgmt_26h1 / K2Y, 2),
            "net_debt_full": RF(net_debt_full_26h1 / K2Y, 2),
        },
        "2026Q3_est": {
            "std_debt": RF(std_debt_26q3 / K2Y, 2),
            "notes_payable": RF(d26q3["notes_payable"] / K2Y, 2),
            "est_mgmt_debt": RF(est_mgmt_debt_26q3 / K2Y, 2),
            "est_full_pen_debt": RF(est_full_debt_26q3 / K2Y, 2),
            "ce": RF(d26q3["ce"] / K2Y, 2),
            "restricted_cash": RF((d26q3["cash_total"] - d26q3["ce"]) / K2Y, 2),
            "net_debt_std": RF(net_debt_std_26q3 / K2Y, 2),
            "est_net_debt_full": RF(est_net_debt_full_26q3 / K2Y, 2),
            "cash_to_short_debt": RF(d26q3["ce"] / (d26q3["st_borrow"] + d26q3["st_bonds"] + d26q3["one_yr_noncur"]), 2),
            "debt_ratio_pct": RF(d26q3["liab"] / d26q3["assets"] * D("100"), 2),
            "rebound_vs_26h1_yi": RF((est_net_debt_full_26q3 - net_debt_full_26h1) / K2Y, 2),
        },
    },
    "bonds_maturity_wall_yi": {
        "scp_cp_26h1_settled_in_q3": [
            {"name": x[0], "issue": x[1], "tenor": x[2], "maturity": x[3], "face_yi": RF(x[4] / K2Y, 2), "book_yi": RF(x[5] / K2Y, 2)}
            for x in scp_cp_26h1
        ],
        "mtn_by_year_face_yi": {str(k): RF(v / K2Y, 2) for k, v in sorted(mtn_by_year.items())},
        "mtn_2028_share_pct": RF(mtn_2028_share, 2),
        "mtn_total_face_yi": RF(sum_mtn_face / K2Y, 2),
        "mtn_total_book_yi": RF(sum_mtn_book / K2Y, 2),
        "q3_bond_issue_yi": RF(bond_issue_26q3 / K2Y, 2),
        "q3_bond_repay_yi": RF(bond_repay_26q3 / K2Y, 2),
        "liquidity_undiscounted_26h1_yi": {k: RF(v / K2Y, 2) for k, v in liq_26h1.items()},
        "liquidity_undiscounted_25ye_yi": {k: RF(v / K2Y, 2) for k, v in liq_25ye.items()},
    },
    "credit_lines_yi": {k: {"total": RF(v["total_y"], 2), "used": RF(v["used_y"], 2), "unused": RF(v["unused_y"], 2), "source": v["source"]} for k, v in credit_lines.items()},
    "cash_quality_and_finco_yi": {
        "cash_fx_26h1": {k: RF(v / K2Y, 2) for k, v in cash_fx_26h1.items()},
        "fx_cash_total_26h1": RF(fx_cash_total_26h1 / K2Y, 2),
        "stat_reserve_cf": {k: RF(v / K2Y, 2) for k, v in stat_reserve_cf.items()},
        "finco_26h1": {
            "assets": RF(finco_26h1["assets_k"] / K2Y, 2),
            "liab": RF(finco_26h1["liab_k"] / K2Y, 2),
            "equity": RF(finco_26h1["equity_k"] / K2Y, 2),
            "rev": RF(finco_26h1["rev_k"] / K2Y, 2),
            "np": RF(finco_26h1["np_k"] / K2Y, 2),
            "dep_cnac": RF(finco_26h1["dep_cnac_k"] / K2Y, 2),
            "dep_jv": RF(finco_26h1["dep_jv_k"] / K2Y, 2),
            "dep_other_rpt": RF(finco_26h1["dep_other_rpt_k"] / K2Y, 2),
            "dep_total": RF(finco_26h1["dep_total_k"] / K2Y, 2),
            "cnac_credit": RF(finco_26h1["cnac_credit_k"] / K2Y, 2),
            "cnac_max_loan": RF(finco_26h1["cnac_max_loan_k"] / K2Y, 2),
            "aircargo_credit": RF(finco_26h1["aircargo_credit_k"] / K2Y, 2),
            "aircargo_max_loan": RF(finco_26h1["aircargo_max_loan_k"] / K2Y, 2),
        },
        "free_own_cash_26h1": RF(free_own_cash_26h1 / K2Y, 2),
        "daily_op_outflow_26h1": RF(daily_op_outflow_26h1 / K2Y, 2),
        "free_cash_cover_days_26h1": RF(free_cash_days_26h1, 2),
        "placement_used_yi": RF(placement_used_k / K2Y, 2),
        "placement_bal_yi": RF(placement_bal_k / K2Y, 2),
    },
    "balance_sheet_mines_yi": {
        "dta_26h1_breakdown": {k: RF(v / K2Y, 2) for k, v in dta_26h1.items()},
        "dtl_26h1_breakdown": {k: RF(v / K2Y, 2) for k, v in dtl_26h1.items()},
        "unrec_loss_expiry_26h1": {k: RF(v / K2Y, 2) for k, v in unrec_26h1.items()},
        "unrec_26_27_share_pct": RF(unrec_26_27_pct, 2),
        "tax_curve_model": tax_curve,
        "goodwill_shandong_sens": sd_gw_sens,
        "goodwill_shenzhen_sens": sz_gw_sens,
        "return_maint_cross_gaap_26h1": {
            "cur_ap": RF(ret_cur_ap / K2Y, 2),
            "cur_prov": RF(ret_cur_prov / K2Y, 2),
            "nc_ltp": RF(ret_nc_ltp / K2Y, 2),
            "nc_prov": RF(ret_nc_prov / K2Y, 2),
            "total_26h1": RF(ret_total_26h1 / K2Y, 2),
            "total_25ye": RF(ret_total_25ye / K2Y, 2),
        },
        "pledge_ratio_26h1_pct": {
            "vs_ppe_net": RF((pledged_ppe + pledged_land) / ppe_net_26h1 * D("100"), 2),
            "vs_aircraft_net": RF(pledged_ppe / aircraft_net_26h1 * D("100"), 2),
        },
    },
    "cash_flow_audit_yi": {
        "indirect_ocf": indirect_summary,
        "three_tier_cf": cf_summary,
        "ticket_settle_seasonality": {k: RF(v, 2) for k, v in ticket_settle.items()},
    },
    "fleet_orders_and_2027_2030_projection": {
        "fleet_plan_2026_2028": fleet_plan,
        "order_discount_estimates": discount_table,
        "all_3_orders_list_usd_yi": RF(all_3_list_usd, 2),
        "all_3_orders_list_rmb_yi": RF(all_3_list_rmb, 2),
        "breakeven_ocf_2027_yi": RF(breakeven_2027, 0),
        "breakeven_ocf_2028_yi": RF(breakeven_2028, 0),
        "scenarios": proj_tables,
    },
    "checks": checks,
}

out_path = Path(__file__).parent / "中国国航_第三章资产负债表排雷与真实TrueFCF复算_20261221.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE: {passed}/{len(checks)} passed, {failed} failed -> {out_path.name}")
print("26H1 mgmt diff (k RMB):", int(diff_mgmt_26h1), "| 25YE mgmt diff (k RMB):", int(diff_mgmt_25ye))
print("26Q3 est full net debt (yi):", RF(est_net_debt_full_26q3 / K2Y, 2))
print("FY25 True FCFE (yi):", cf_summary["FY25"]["true_fcfe_yi"], "| 9M26:", cf_summary["9M26"]["true_fcfe_yi"], "| TTM:", cf_summary["TTM_26Q3"]["true_fcfe_yi"])
print("Indirect OCF ex-WC:", {k: v["ocf_ex_wc_yi"] for k, v in indirect_summary.items()})
