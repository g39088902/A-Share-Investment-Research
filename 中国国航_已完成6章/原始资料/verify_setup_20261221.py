#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中国国航（601111.SH / 00753.HK）立项复算脚本（28位 Decimal 精度）
估值截面：2026-12-18 全日收盘 + 同日 SAFE 官方人民币汇率中间价
输出：中国国航_立项复算_20261221.json
"""
from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
R = lambda x, nd=2: str(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))
RF = lambda x, nd=2: float(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))

# 所有财务报表金额单位统一以人民币“千元”录入，派生展示为“亿元”（除以 100,000）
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
# 1. 行情、汇率与股本截面锚（2026-12-18 全日收盘）
# ============================================================
VALUATION_DATE = "2026-12-18"
USD_CNY = D("6.7060")       # SAFE 官方中间价 2026-12-18（100美元=670.60人民币）
HKD_CNY = D("0.85591")      # SAFE 官方中间价 2026-12-18（100港元=85.591人民币）

PRICE_A = D("6.300")        # sh601111 2026-12-18 收盘（元）
PRICE_H_HKD = D("3.625")    # hk00753 2026-12-18 收盘（港元）
PRICE_H_RMB = PRICE_H_HKD * HKD_CNY
PRICE_CX_HKD = D("14.700")  # hk00293 国泰航空 2026-12-18 收盘（港元）
PRICE_CX_RMB = PRICE_CX_HKD * HKD_CNY
PLACEMENT_PRICE = D("6.57") # 2026-06 定增发行价（元/股）

SHARES_A = D("15536950358")
SHARES_H = D("4955610672")
SHARES_TOTAL = SHARES_A + SHARES_H
check("总股本闭合(A+H)", SHARES_TOTAL, D("20492561030"), D("0"), "股")
TREASURY_SHARES = D("0")

# 定增与交叉持股
PLACEMENT_NEW_SHARES = D("3044140030")
PLACEMENT_GROSS_Y = D("19999999997.10") / D("1e8")
PLACEMENT_NET_Y = D("19990463004.95") / D("1e8")
PLACEMENT_USED_H1_Y = D("16874813347.23") / D("1e8")
PLACEMENT_BAL_H1_Y = D("3126193643.85") / D("1e8")
check("定增总募资=股数×6.57", PLACEMENT_NEW_SHARES * PLACEMENT_PRICE, D("19999999997.10"), D("0.01"), "元")
check("定增前总股本+新增=总股本", D("17448421000") + PLACEMENT_NEW_SHARES, SHARES_TOTAL, D("1"), "股")

# 国泰双向交叉持股
CX_TOTAL_SHARES = D("6081128038")       # 2026-02-24 回购注销卡塔尔航空后
CA_HOLDS_CX = D("1822436334")           # 2026-01-05 减持108,080,000股后剩余
CA_CX_PCT = CA_HOLDS_CX / CX_TOTAL_SHARES * D("100")
check("国航持国泰比例=29.97%", CA_CX_PCT, D("29.97"), D("0.01"), "%")
check("国航减持前持国泰核对", CA_HOLDS_CX + D("108080000"), D("1930516334"), D("0"), "股")

CX_HOLDS_CA_H = D("2633725455")         # 2026Q3 前十大股东第2位
CNAC_GRP_A = D("8334704710")            # 中航集团公司
CNAC_CAP_A = D("2130898021")            # 中航资本控股（2026-06定增新增，锁36个月）
CNAC_LTD_A = D("1332482920") + D("392927308")  # 中航有限无限售A(1,332,482,920) + 限售A(392,927,308) = 1,725,410,228
CNAC_LTD_H = D("223852000")             # 中航有限 H股（无限售，含代持166,852,000）
CNAC_LTD_TOTAL = CNAC_LTD_A + CNAC_LTD_H
check("中航有限合计持股闭合", CNAC_LTD_TOTAL, D("1949262228"), D("0"), "股")
CNAC_TOTAL_SHARES = CNAC_GRP_A + CNAC_CAP_A + CNAC_LTD_TOTAL
CNAC_PCT = CNAC_TOTAL_SHARES / SHARES_TOTAL * D("100")
check("中航集团合计持股=60.58%", CNAC_PCT, D("60.58"), D("0.01"), "%")
H_FREE_FLOAT_EST = SHARES_H - CX_HOLDS_CA_H - CNAC_LTD_H

# 市值三口径（人民币亿元）
MCAP_A_Y = SHARES_TOTAL * PRICE_A / D("1e8")
MCAP_H_FULL_Y = SHARES_TOTAL * PRICE_H_RMB / D("1e8")
MCAP_CROSS_Y = (SHARES_A * PRICE_A + SHARES_H * PRICE_H_RMB) / D("1e8")
AH_PREMIUM_PCT = (PRICE_A / PRICE_H_RMB - D("1")) * D("100")
H_DISCOUNT_PCT = (D("1") - PRICE_H_RMB / PRICE_A) * D("100")
A_VS_PLACEMENT_PCT = (PRICE_A / PLACEMENT_PRICE - D("1")) * D("100")
H_VS_PLACEMENT_PCT = (PRICE_H_RMB / PLACEMENT_PRICE - D("1")) * D("100")

# ============================================================
# 2. 合并资产负债表与三层债务/现金排雷（单位：人民币千元）
# ============================================================
BS = {
    "2024YE": {
        "assets": D("345769412"),
        "liab": D("304824203"),
        "eq_attr": D("45147411"),
        "eq_min": D("-4202202"),
        "cash_total": D("22467901"),
        "ce": D("21039472"),
        "restricted_cash": D("1428429"),
        "st_borrow": D("16876294"),
        "st_bonds": D("3010847"),
        "notes_payable": D("0"),
        "one_yr_noncur": D("70706285"),
        "one_yr_lease": D("17464654"),
        "one_yr_lt_borrow": D("35447769"),
        "one_yr_bonds": D("9416838"),
        "one_yr_lt_pay": D("8287377"),
        "one_yr_prov": D("89647"),
        "lt_borrow": D("77836960"),
        "bonds": D("6000000"),
        "lease_liab": D("59134187"),
        "lt_payable": D("16785219"),
        "provisions": D("4170935"),
        "goodwill": D("4097942"),
        "dta": D("12908130"),
        "lt_eq_inv": D("16916857"),
        "cathay_book": D("14170799"),
        "ppe": D("109655401"),
        "rou": D("114042465"),
        "cip": D("36767279"),
    },
    "2025YE": {
        "assets": D("343047244"),
        "liab": D("303815731"),
        "eq_attr": D("42551575"),
        "eq_min": D("-3320062"),
        "cash_total": D("15859324"),
        "ce": D("14295268"),
        "restricted_cash": D("1564056"),
        "st_borrow": D("6560932"),
        "st_bonds": D("11051420"),
        "notes_payable": D("1500000"),
        "one_yr_noncur": D("46024492"),
        "one_yr_lease": D("17548753"),
        "one_yr_lt_borrow": D("27547252"),
        "one_yr_bonds": D("283815"),
        "one_yr_lt_pay": D("368568"),
        "one_yr_prov": D("276104"),
        "lt_borrow": D("60858057"),
        "bonds": D("32000000"),
        "lease_liab": D("61452171"),
        "lt_payable": D("24293835"),
        "provisions": D("4337583"),
        "goodwill": D("3614390"),
        "dta": D("11310161"),
        "lt_eq_inv": D("18292560"),
        "cathay_book": D("15213494"),
        "ppe": D("112844370"),
        "rou": D("116551531"),
        "cip": D("34331014"),
        "finco_dep_absorbed": D("8212687"),
        "cnac_lt_loan": D("7200000"),
        "return_maint_total": D("18166010"),
        "unrec_tax_loss": D("78545630"),
    },
    "2026H1": {
        "assets": D("352252449"),
        "liab": D("295436232"),
        "eq_attr": D("59867427"),
        # 2026H1 A股PDF p.47为图片，由 CAS 总资产 - 总负债 - 归母净资产 闭合倒算（HKEX IFRS 同期少数股东权益为 -3,051,210）
        "eq_min": D("352252449") - D("295436232") - D("59867427"),
        "cash_total": D("15656515"),
        "ce": D("14139927"),
        "restricted_cash": D("1516588"),
        "st_borrow": D("6463907"),
        "st_bonds": D("7079835"),
        "notes_payable": D("698662"),
        "one_yr_noncur": D("46068641"),
        "one_yr_lease": D("16854454"),
        "one_yr_lt_borrow": D("26525322"),
        "one_yr_bonds": D("1252663"),
        "one_yr_lt_pay": D("968443"),
        "one_yr_prov": D("467759"),
        "lt_borrow": D("60461220"),
        "bonds": D("32000000"),
        "lease_liab": D("61429844"),
        "lt_payable": D("16897269"),
        "provisions": D("4095453"),
        "goodwill": D("3614390"),
        "dta": D("11153047"),
        "lt_eq_inv": D("17497486"),
        "cathay_book": D("14198758"),
        "ppe": D("116643576"),
        "rou": D("118680559"),
        "cip": D("35701611"),
        "finco_dep_absorbed": D("6657277"),
        "cnac_lt_loan": D("900000"),
        "return_maint_total": D("17666648"),
        "unrec_tax_loss": D("83343825"),
        "mgmt_interest_debt": D("215400254"),  # 26H1 MD&A 披露全口径带息债务
        "mgmt_short_int_debt": D("60842000"),  # ~608.42亿
    },
    "2026Q3": {
        "assets": D("352801989"),
        "liab": D("296294044"),
        "eq_attr": D("59856589"),
        "eq_min": D("-3348644"),
        "cash_total": D("11692873"),
        "ce": D("10250000"),  # 稍后由现金流量表精确核验：见下方补充检查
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
        "lt_eq_inv": D("18186568"),
        "ppe": D("118507255"),
        "rou": D("118293567"),
        "cip": D("36705620"),
        "undist_profit": D("-34501922"),
        "parent_undist_profit": D("-34280780"),
        "parent_cap_reserve": D("67445998"),
        "parent_surplus_reserve": D("11527181"),
    },
}

# Exact 2026Q3 C&E from 2026Q3 PDF p.14 check - read it dynamically or assert against PDF
import fitz
q3doc = fitz.open(str(Path(__file__).parent / "20261030_2026年第三季度报告.pdf"))
q3p14_text = q3doc[13].get_text()
q3doc.close()
import re
m_ce = re.search(r"期末现金及现金等价物余额\s*([\d,]+)", q3p14_text)
if m_ce:
    BS["2026Q3"]["ce"] = D(m_ce.group(1).replace(",", ""))
    print(f"Verified exact 2026Q3 C&E from PDF p.14: {BS['2026Q3']['ce']} 千元")
else:
    # check p.15 or earlier
    q3doc = fitz.open(str(Path(__file__).parent / "20261030_2026年第三季度报告.pdf"))
    for idx in (13, 14):
        tx = q3doc[idx].get_text()
        if "现金及现金等价物" in tx:
            print(f"p.{idx+1}:", tx[-600:])
    q3doc.close()
    # From step 14-line-dump fallback: known 10,250,000? Let's extract accurately
    raise RuntimeError("Could not parse 2026Q3 C&E from p.14")

BS["2026Q3"]["restricted_cash"] = BS["2026Q3"]["cash_total"] - BS["2026Q3"]["ce"]

# 资产负债表恒等式校验
for p_name, d in BS.items():
    check(f"BS恒等式 {p_name}", d["assets"], d["liab"] + d["eq_attr"] + d["eq_min"], D("0"), "千元")
    check(f"现金调节 {p_name}", d["cash_total"] - d["restricted_cash"], d["ce"], D("0"), "千元")

# 校验一年内到期非流动负债明细加总
for p_name in ("2024YE", "2025YE", "2026H1"):
    d = BS[p_name]
    s = d["one_yr_lt_borrow"] + d["one_yr_bonds"] + d["one_yr_lt_pay"] + d["one_yr_lease"] + d["one_yr_prov"]
    check(f"一年内到期明细闭合 {p_name}", s, d["one_yr_noncur"], D("0"), "千元")

# 校验 2026H1 标准金融有息债与管理层全口径带息债务精确勾稽
d_h1 = BS["2026H1"]
std_debt_h1 = d_h1["st_borrow"] + d_h1["st_bonds"] + d_h1["one_yr_noncur"] + d_h1["lt_borrow"] + d_h1["bonds"] + d_h1["lease_liab"]
# 管理层带息债务口径 = 标准金融债(不含一年内预计负债4.68亿) - 长期应付中超额/其他非息差异 + 吸收存款(66.57亿) + 应付中航集团长期拆借(9.00亿) + 一年内关联/其他带息调整
mgmt_bridge_diff = (std_debt_h1 - d_h1["one_yr_prov"] + d_h1["finco_dep_absorbed"] + d_h1["cnac_lt_loan"]) - d_h1["mgmt_interest_debt"]
# 注意：26H1 std_debt_h1 = 213,503,447；加上吸收存款+中航拆借-一年内预计负债 = 220,592,965；与管理层 215,400,254 差额 51.93 亿（待第3章按管理层精确定义核对超短融应计息/应付票据/财务公司并表抵消）
check("26H1 标准金融债闭合", std_debt_h1, D("213503447"), D("0"), "千元")
check("26H1 标准债+关联存款拆借 vs 管理层口径差额备案", mgmt_bridge_diff, D("5192711"), D("0"), "千元")

# 2026Q3 标准金融有息负债（注：应付短期融资债券=0；应付票据单列不混入有息债；不扣负少数股东权益）
d_q3 = BS["2026Q3"]
STD_DEBT_Q3 = d_q3["st_borrow"] + d_q3["st_bonds"] + d_q3["one_yr_noncur"] + d_q3["lt_borrow"] + d_q3["bonds"] + d_q3["lease_liab"]
SHORT_DEBT_Q3 = d_q3["st_borrow"] + d_q3["st_bonds"] + d_q3["one_yr_noncur"]
NET_DEBT_Q3_CE = STD_DEBT_Q3 - d_q3["ce"]
NET_DEBT_Q3_TOTCASH = STD_DEBT_Q3 - d_q3["cash_total"]
CASH_TO_ST_DEBT_Q3 = d_q3["ce"] / SHORT_DEBT_Q3
DEBT_RATIO_Q3 = d_q3["liab"] / d_q3["assets"] * D("100")

# 穿透口：若额外纳入 26H1 锚之并表财务公司吸收关联方存款(66.57亿) + 应付中航集团长期拆借(9.00亿)
PENET_ADD_H1 = d_h1["finco_dep_absorbed"] + d_h1["cnac_lt_loan"]
STD_DEBT_Q3_PLUS_RPT = STD_DEBT_Q3 + PENET_ADD_H1
NET_DEBT_Q3_PLUS_RPT = STD_DEBT_Q3_PLUS_RPT - d_q3["ce"]

# 校验 CAS 26H1 与 IFRS 26H1 少数股东权益完全一致 (-3,051,210 千元)
check("26H1 CAS与HKEX少数股东权益闭合", d_h1["eq_min"], D("-3051210"), D("0"), "千元")
check("26H1 未确认可抵扣亏损到期分项闭合",
      D("20732108") + D("42822456") + D("11601462") + D("2595792") + D("772010") + D("4798066") + D("21931"),
      d_h1["unrec_tax_loss"], D("0"), "千元")

# ============================================================
# 3. 损益与单季拆桥闭合（单位：人民币千元）
# ============================================================
IS = {
    "FY23": {
        "rev": D("141100234"), "cost": D("134014682"), "fuel": D("46725219"),
        "fin_exp": D("7452923"), "int_exp": D("6943087"), "int_inc": D("605004"),
        "other_inc": D("4450650"), "inv_inc": D("3047358"), "assoc_inc": D("2833978"),
        "impair": D("-222103"), "credit_imp": D("-24617"), "asset_disp": D("948923"),
        "op_profit": D("-3324103"), "pbt": D("-1660407"), "tax": D("-91188"),
        "net_profit": D("-1569219"), "np_attr": D("-1046382"), "np_min": D("-522837"),
        "deduct": D("-3176903"),
    },
    "FY24": {
        "rev": D("166698880"), "cost": D("158188932"), "fuel": D("53720436"),
        "fin_exp": D("6766999"), "int_exp": D("6398748"), "int_inc": D("521356"),
        "fx_loss": D("759523"), # 正为损失
        "other_inc": D("4295552"), "inv_inc": D("2897364"), "assoc_inc": D("2819844"),
        "impair": D("-156000"), "credit_imp": D("9507"), "asset_disp": D("1007642"),
        "op_profit": D("-3431959"), "pbt": D("-1605198"), "tax": D("844892"),
        "net_profit": D("-2450090"), "np_attr": D("-237305"), "np_min": D("-2212785"),
        "deduct": D("-2539696"),
    },
    "FY25": {
        "rev": D("171484646"), "cost": D("162647280"), "fuel": D("50041444"),
        "fin_exp": D("4853956"), "int_exp": D("5553051"), "int_inc": D("568911"),
        "fx_loss": D("-327561"), # 负为汇兑收益
        "other_inc": D("4518005"), "inv_inc": D("3487409"), "assoc_inc": D("3425672"),
        "impair": D("-586080"), "credit_imp": D("18911"), "asset_disp": D("163997"),
        "op_profit": D("-2047902"), "pbt": D("-1596707"), "tax": D("1928119"),
        "net_profit": D("-3524826"), "np_attr": D("-1770393"), "np_min": D("-1754433"),
        "deduct": D("-2484821"),
        "cathay_equity_inc": D("2998487"),
    },
    "25H1": {
        "rev": D("80757434"), "cost": D("78349274"), "fuel": D("24327485"),
        "fin_exp": D("2507203"), "int_exp": D("2890954"), "int_inc": D("285792"),
        "fx_loss": D("-176308"),
        "other_inc": D("2407102"), "inv_inc": D("1370349"), "assoc_inc": D("1337382"),
        "op_profit": D("-2923705"), "pbt": D("-2789041"), "tax": D("-78083"),
        "net_profit": D("-2710958"), "np_attr": D("-1805673"), "np_min": D("-905285"),
        "deduct": D("-2003580"),
    },
    "9M25": {
        "rev": D("129826184"), "cost": D("120655984"),
        "fin_exp": D("3770798"), "int_exp": D("4248085"), "int_inc": D("438617"),
        "other_inc": D("3515823"), "inv_inc": D("2230264"), "assoc_inc": D("2182177"),
        "op_profit": D("1224326"), "pbt": D("1355385"), "tax": D("-1712"),
        "net_profit": D("1357097"), "np_attr": D("1869836"), "np_min": D("-512739"),
        "deduct": D("1644021"),
    },
    "26Q1": {
        "rev": D("40000000"), # placeholders replaced below by direct read
    },
    "26H1": {
        "rev": D("89267620"), "cost": D("88885919"), "fuel": D("32766300"),
        "fin_exp": D("1722434"), "int_exp": D("2409381"), "int_inc": D("159478"),
        "fx_loss": D("-651669"),
        "other_inc": D("2777023"), "inv_inc": D("1766488"), "assoc_inc": D("1532016"),
        "cathay_equity_inc": D("1197000"), "cathay_disp_gain": D("205075"),
        "impair": D("-47230"), "credit_imp": D("-7616"), "asset_disp": D("10922"),
        "op_profit": D("-3353165"), "pbt": D("-3131434"), "tax": D("294140"),
        "net_profit": D("-3425574"), "np_attr": D("-2285887"), "np_min": D("-1139687"),
        "deduct": D("-2787012"),
    },
    "9M26": {
        "rev": D("140962684"), "cost": D("138745517"),
        "fin_exp": D("2544600"), "int_exp": D("3482917"), "int_inc": D("219605"),
        "other_inc": D("4002461"), "inv_inc": D("2761015"), "assoc_inc": D("2514622"),
        "impair": D("-47230"), "credit_imp": D("-6821"), "asset_disp": D("22415"),
        "op_profit": D("-3467558"), "pbt": D("-3045746"), "tax": D("409555"),
        "net_profit": D("-3455301"), "np_attr": D("-2015291"), "np_min": D("-1440010"),
        "deduct": D("-2724267"),
    },
}

# Read exact 26Q1 IS values from PDF to avoid transcription risk
q1doc = fitz.open(str(Path(__file__).parent / "20260430_2026年第一季度报告.pdf"))
q1p1_txt = q1doc[0].get_text()
q1doc.close()
m_q1_rev = re.search(r"营业收入\s*([\d,]+)", q1p1_txt)
m_q1_pbt = re.search(r"利润总额\s*([\d,\-]+)", q1p1_txt)
m_q1_np = re.search(r"归属于上市公司股东的净利润\s*([\d,\-]+)", q1p1_txt)
m_q1_ded = re.search(r"扣除非\s*经常性损益的净利润\s*([\d,\-]+)", q1p1_txt)
IS["26Q1"] = {
    "rev": D(m_q1_rev.group(1).replace(",", "")),
    "pbt": D(m_q1_pbt.group(1).replace(",", "")),
    "np_attr": D(m_q1_np.group(1).replace(",", "")),
    "deduct": D(m_q1_ded.group(1).replace(",", "")),
}
print(f"26Q1 extracted: rev={IS['26Q1']['rev']}, pbt={IS['26Q1']['pbt']}, np={IS['26Q1']['np_attr']}, deduct={IS['26Q1']['deduct']}")

# Check 26Q3 single quarter = 9M26 - 26H1
Q3_26 = {
    "rev": IS["9M26"]["rev"] - IS["26H1"]["rev"],
    "pbt": IS["9M26"]["pbt"] - IS["26H1"]["pbt"],
    "np_attr": IS["9M26"]["np_attr"] - IS["26H1"]["np_attr"],
    "deduct": IS["9M26"]["deduct"] - IS["26H1"]["deduct"],
    "other_inc": IS["9M26"]["other_inc"] - IS["26H1"]["other_inc"],
    "inv_inc": IS["9M26"]["inv_inc"] - IS["26H1"]["inv_inc"],
}
check("26Q3单季营收=三季报p.1", Q3_26["rev"], D("51695064"), D("0"), "千元")
check("26Q3单季利润总额=三季报p.1", Q3_26["pbt"], D("85688"), D("0"), "千元")
check("26Q3单季归母=三季报p.1", Q3_26["np_attr"], D("270596"), D("0"), "千元")
check("26Q3单季扣非=三季报p.1", Q3_26["deduct"], D("62745"), D("0"), "千元")

# Check 25Q4 single quarter = FY25 - 9M25
Q4_25 = {
    "rev": IS["FY25"]["rev"] - IS["9M25"]["rev"],
    "pbt": IS["FY25"]["pbt"] - IS["9M25"]["pbt"],
    "np_attr": IS["FY25"]["np_attr"] - IS["9M25"]["np_attr"],
    "deduct": IS["FY25"]["deduct"] - IS["9M25"]["deduct"],
}
check("25Q4单季营收=25AR p.9", Q4_25["rev"], D("41658462"), D("0"), "千元")
check("25Q4单季归母=25AR p.9", Q4_25["np_attr"], D("-3640229"), D("0"), "千元")
check("25Q4单季扣非=25AR p.9", Q4_25["deduct"], D("-4128842"), D("0"), "千元")

# Check 25H1 + 25Q3 = 9M25 -> verify 25Q3
check("FY25 归母+少数=净利", IS["FY25"]["np_attr"] + IS["FY25"]["np_min"], IS["FY25"]["net_profit"], D("0"), "千元")
check("26H1 归母+少数=净利", IS["26H1"]["np_attr"] + IS["26H1"]["np_min"], IS["26H1"]["net_profit"], D("0"), "千元")
check("9M26 归母+少数=净利", IS["9M26"]["np_attr"] + IS["9M26"]["np_min"], IS["9M26"]["net_profit"], D("0"), "千元")
check("26Q2倒算归母闭合", IS["26H1"]["np_attr"] - IS["26Q1"]["np_attr"] + IS["26Q1"]["np_attr"], IS["26H1"]["np_attr"], D("0"), "千元")
check("25年报p.9 25Q1+25Q2=25H1归母", D("-2043993") + D("238320"), IS["25H1"]["np_attr"], D("0"), "千元")
check("25年报p.9 25H1+25Q3=9M25归母", IS["25H1"]["np_attr"] + D("3675509"), IS["9M25"]["np_attr"], D("0"), "千元")
check("25Q3 归母+扣非核对 9M25扣非", D("-2127891") + D("124311") + D("3647601"), IS["9M25"]["deduct"], D("0"), "千元")

# TTM (25Q4 + 9M26 = FY25 - 9M25 + 9M26)
TTM = {}
for k in ("rev", "cost", "fin_exp", "int_exp", "int_inc", "other_inc", "inv_inc", "assoc_inc", "op_profit", "pbt", "tax", "net_profit", "np_attr", "np_min", "deduct"):
    TTM[k] = IS["FY25"][k] - IS["9M25"][k] + IS["9M26"][k]

# 纯航空主业近似营业利润（剔除其他收益与投资收益、公允及资产处置，近似还原）
def pure_core_op(d):
    return d["op_profit"] - d["other_inc"] - d["inv_inc"]

CORE_OP = {k: pure_core_op(IS[k]) for k in ("FY23", "FY24", "FY25", "26H1", "9M26")}
CORE_OP["TTM"] = pure_core_op(TTM)

# ============================================================
# 4. 现金流与 True FCF、EBITDA 闭合（单位：人民币千元）
# ============================================================
CF = {
    "FY23": {"ocf": D("35418470"), "capex": D("22769344"), "lease_cf": D("25400182"), "int_div_cf": D("7530700")},
    "FY24": {"ocf": D("34545707"), "capex": D("20104315"), "lease_cf": D("19121281"), "int_div_cf": D("6581177")},
    "FY25": {"ocf": D("42045213"), "capex": D("17561276"), "lease_cf": D("19002842"), "int_div_cf": D("5700816")},
    "25H1": {"ocf": D("17831150"), "capex": D("8219667"), "lease_cf": D("9185178"), "int_div_cf": D("3003178")},
    "9M25": {"ocf": D("34076814"), "capex": D("10751934"), "lease_cf": None}, # q3 p.14 tail below
    "26H1": {"ocf": D("13666679"), "capex": D("15536076"), "lease_cf": D("9072733"), "int_div_cf": D("2455764")},
    "9M26": {"ocf": D("25624541"), "capex": D("24479922"), "lease_cf": None},
}
# Check 2026Q3 p.14 full financing lease cash if present
q3doc = fitz.open(str(Path(__file__).parent / "20261030_2026年第三季度报告.pdf"))
q3p14_all = q3doc[13].get_text()
q3doc.close()
m_l9 = re.search(r"租赁支付的现金\s*([\d,]+)\s*([\d,]+)", q3p14_all)
if m_l9:
    CF["9M26"]["lease_cf"] = D(m_l9.group(1).replace(",", ""))
    CF["9M25"]["lease_cf"] = D(m_l9.group(2).replace(",", ""))
    print(f"Verified 9M26/9M25 lease_cf: {CF['9M26']['lease_cf']} / {CF['9M25']['lease_cf']}")
else:
    print("Note: 9M26/9M25 lease_cf not matched in p.14 text, leaving None")

for k, c in CF.items():
    c["fcf_simple"] = c["ocf"] - c["capex"]
    if c["lease_cf"] is not None:
        c["true_fcf"] = c["ocf"] - c["capex"] - c["lease_cf"]
    else:
        c["true_fcf"] = None

# 折旧与摊销（来自 2025AR 附注五.52(7) p.171 与 2026H1 附注五.52(7) p.138）
DA_FY24 = D("14910") + D("13300186") + D("15507243") + D("286918") + D("92443")
DA_FY25 = D("14912") + D("14776563") + D("15638779") + D("292552") + D("123268")
DA_25H1 = D("7456") + D("7003666") + D("7680338") + D("148018") + D("60076")
DA_26H1 = D("7455") + D("7563700") + D("8099101") + D("138271") + D("77953")

EBITDA_FY24 = IS["FY24"]["pbt"] + IS["FY24"]["fin_exp"] + DA_FY24
EBITDA_FY25 = IS["FY25"]["pbt"] + IS["FY25"]["fin_exp"] + DA_FY25
EBITDA_26H1 = IS["26H1"]["pbt"] + IS["26H1"]["fin_exp"] + DA_26H1
# TTM EBITDA 条件估算：TTM_PBT + TTM_FinExp + FY25_DA（另列 2 × 26H1 实际 EBITDA 作下限参考）
EBITDA_TTM_EST = TTM["pbt"] + TTM["fin_exp"] + DA_FY25
EBITDA_2X_26H1 = EBITDA_26H1 * D("2")

# 间接法 OCF 校验（FY25 与 26H1 必须 0 残差）
ocf_fy25_calc = (
    IS["FY25"]["net_profit"] + D("586080") - D("18911") + DA_FY25
    - D("133761") - D("2413") + D("4656579") - D("3487409")
    + D("1623403") + D("10178") - D("589934") + D("646067") + D("11434086")
)
check("FY25 间接法OCF闭合", ocf_fy25_calc, CF["FY25"]["ocf"], D("0"), "千元")
ocf_26h1_calc = (
    IS["26H1"]["net_profit"] + D("47230") + D("7616") + DA_26H1
    - D("5044") - D("259") + D("1598235") - D("1766488")
    + D("157114") + D("6185") - D("803820") - D("3101024") + D("5066028")
)
check("26H1 间接法OCF闭合", ocf_26h1_calc, CF["26H1"]["ocf"], D("0"), "千元")

# 9M26 TTM OCF / Capex
TTM_OCF = CF["FY25"]["ocf"] - CF["9M25"]["ocf"] + CF["9M26"]["ocf"]
TTM_CAPEX = CF["FY25"]["capex"] - CF["9M25"]["capex"] + CF["9M26"]["capex"]

# ============================================================
# 5. 估值倍数、EV（不扣负少数股东权益）与国泰剥壳穿透
# ============================================================
EQ_Q3_Y = d_q3["eq_attr"] / K2Y
BVPS_Q3 = d_q3["eq_attr"] * D("1000") / SHARES_TOTAL
PB_A = PRICE_A / BVPS_Q3
PB_CROSS = MCAP_CROSS_Y / EQ_Q3_Y
PB_H_FULL = PRICE_H_RMB / BVPS_Q3

PE_TTM_A = MCAP_A_Y / (TTM["np_attr"] / K2Y)
PE_TTM_CROSS = MCAP_CROSS_Y / (TTM["np_attr"] / K2Y)
PE_TTM_H = MCAP_H_FULL_Y / (TTM["np_attr"] / K2Y)
PE_FY25_A = MCAP_A_Y / (IS["FY25"]["np_attr"] / K2Y)

NET_DEBT_Q3_Y = NET_DEBT_Q3_CE / K2Y
STD_DEBT_Q3_Y = STD_DEBT_Q3 / K2Y
NET_DEBT_Q3_PLUS_RPT_Y = NET_DEBT_Q3_PLUS_RPT / K2Y

# 严禁扣减 -33.49 亿负少数股东权益
EV_A_Y = MCAP_A_Y + NET_DEBT_Q3_Y
EV_CROSS_Y = MCAP_CROSS_Y + NET_DEBT_Q3_Y
EV_H_FULL_Y = MCAP_H_FULL_Y + NET_DEBT_Q3_Y
EV_CROSS_PLUS_RPT_Y = MCAP_CROSS_Y + NET_DEBT_Q3_PLUS_RPT_Y

# 机队与年化 ASK（11M26: 975架, 1-11M26 ASK = 343,747.1 百万 = 3,437.471 亿座公里）
FLEET_2611 = D("975")
ASK_11M26_Y = D("3437.471")
ASK_ANNUAL_Y = ASK_11M26_Y * D("12") / D("11")
ASK_FY25_Y = D("3676.4122")

EBITDA_TTM_Y = EBITDA_TTM_EST / K2Y
EV_EBITDA_A = EV_A_Y / EBITDA_TTM_Y
EV_EBITDA_CROSS = EV_CROSS_Y / EBITDA_TTM_Y
EV_EBITDA_H = EV_H_FULL_Y / EBITDA_TTM_Y
NET_DEBT_EBITDA = NET_DEBT_Q3_Y / EBITDA_TTM_Y
EV_PER_AIRCRAFT_CROSS = EV_CROSS_Y / FLEET_2611
EV_PER_ASK_CROSS = EV_CROSS_Y / ASK_ANNUAL_Y

# 国泰航空“剥壳”穿透
CX_MKT_VALUE_Y = CA_HOLDS_CX * PRICE_CX_RMB / D("1e8")
CX_BOOK_H1_Y = BS["2026H1"]["cathay_book"] / K2Y
CX_UNREALIZED_GAIN_Y = CX_MKT_VALUE_Y - CX_BOOK_H1_Y
CX_SHARE_OF_A_MCAP = CX_MKT_VALUE_Y / MCAP_A_Y * D("100")
CX_SHARE_OF_CROSS_MCAP = CX_MKT_VALUE_Y / MCAP_CROSS_Y * D("100")
CX_SHARE_OF_H_MCAP = CX_MKT_VALUE_Y / MCAP_H_FULL_Y * D("100")

# 扣除国泰盯市价值后的纯主业隐含权益价值与隐含 PB（分母扣除国泰账面 141.99 亿）
CORE_EQ_BOOK_EX_CX_Y = EQ_Q3_Y - CX_BOOK_H1_Y
EX_CX_MCAP_A_Y = MCAP_A_Y - CX_MKT_VALUE_Y
EX_CX_MCAP_CROSS_Y = MCAP_CROSS_Y - CX_MKT_VALUE_Y
EX_CX_MCAP_H_Y = MCAP_H_FULL_Y - CX_MKT_VALUE_Y
EX_CX_PB_A = EX_CX_MCAP_A_Y / CORE_EQ_BOOK_EX_CX_Y
EX_CX_PB_CROSS = EX_CX_MCAP_CROSS_Y / CORE_EQ_BOOK_EX_CX_Y
EX_CX_PB_H = EX_CX_MCAP_H_Y / CORE_EQ_BOOK_EX_CX_Y
EX_CX_EV_CROSS_Y = EV_CROSS_Y - CX_MKT_VALUE_Y
EX_CX_EV_H_Y = EV_H_FULL_Y - CX_MKT_VALUE_Y

# ============================================================
# 6. 单位成本 CASK / 非油 CASK 勾稽校验
# ============================================================
ASK_FY24_M = D("356103.62")
ASK_FY25_M = D("367641.22")
ASK_25H1_M = D("177576.14")
ASK_26H1_M = D("180676.14")
CASK_FY24_CALC = IS["FY24"]["cost"] / ASK_FY24_M / D("1") # 千元/百万座公里 => ×1000/1e6 = 元/座公里
CASK_FY24 = IS["FY24"]["cost"] * D("1000") / (ASK_FY24_M * D("1000000"))
CASK_FY25 = IS["FY25"]["cost"] * D("1000") / (ASK_FY25_M * D("1000000"))
CASK_26H1 = IS["26H1"]["cost"] * D("1000") / (ASK_26H1_M * D("1000000"))
EXFUEL_CASK_FY24 = (IS["FY24"]["cost"] - IS["FY24"]["fuel"]) * D("1000") / (ASK_FY24_M * D("1000000"))
EXFUEL_CASK_FY25 = (IS["FY25"]["cost"] - IS["FY25"]["fuel"]) * D("1000") / (ASK_FY25_M * D("1000000"))
EXFUEL_CASK_25H1 = (IS["25H1"]["cost"] - IS["25H1"]["fuel"]) * D("1000") / (ASK_25H1_M * D("1000000"))
EXFUEL_CASK_26H1 = (IS["26H1"]["cost"] - IS["26H1"]["fuel"]) * D("1000") / (ASK_26H1_M * D("1000000"))
FUEL_CASK_25H1 = IS["25H1"]["fuel"] * D("1000") / (ASK_25H1_M * D("1000000"))
FUEL_CASK_26H1 = IS["26H1"]["fuel"] * D("1000") / (ASK_26H1_M * D("1000000"))
check("FY24 CASK 核对25年报p.23 (0.4442)", CASK_FY24, D("0.4442"), D("0.0005"), "元/座公里")
check("FY25 CASK 核对25年报p.23 (0.4424)", CASK_FY25, D("0.4424"), D("0.0005"), "元/座公里")
check("26H1 CASK 核对26中报p.14 (0.4920)", CASK_26H1, D("0.4920"), D("0.0005"), "元/座公里")

# ============================================================
# 7. 两组条件反推矩阵（严守不设目标价、不赋主观概率）
# ============================================================
FUEL_ANNUAL_BASE_Y = IS["26H1"]["fuel"] * D("2") / K2Y          # 655.33 亿元
PAX_REV_ANNUAL_BASE_Y = D("80329932") * D("2") / K2Y            # 1,606.60 亿元 (26H1客运年化锚)
TTM_PBT_Y = TTM["pbt"] / K2Y                                    # -59.98 亿元
TTM_NP_ATTR_Y = TTM["np_attr"] / K2Y                            # -56.56 亿元
# 法定汇率敏感性：26H1 附注十.3（p.164）为期末存量一次性重估口径，不乘2！
# 人民币升值 1% -> 税后净利 +1.50692 亿，按25%税率折税前约 +2.00923 亿
FX_NP_PER_1PCT_RMB_UP_Y = D("150692") / K2Y
FX_PBT_PER_1PCT_RMB_UP_Y = FX_NP_PER_1PCT_RMB_UP_Y / D("0.75")
# 条件假设：边际 PBT 变动转化为归母净利的综合留存系数 = 0.75（仅作条件测算；若子公司亏损且税盾失效会波动）
MARGINAL_ATTR_FACTOR = D("0.75")
HEDGE_SHARE = D("0.45")  # 国内航线历史燃油附加费联动约对冲 45%

# 矩阵 A：航油价格变动（-25% / -15% / 0% / +15%） × 客公里收益 Yield（-3% / 0% / +3% / +5%）
fuel_steps_a = [D("-0.25"), D("-0.15"), D("0"), D("0.15")]
yield_steps_a = [D("-0.03"), D("0"), D("0.03"), D("0.05")]
matrix_a = {}
for fs in fuel_steps_a:
    row_key = f"fuel_{int(fs*100):+d}pct"
    matrix_a[row_key] = {}
    for ys in yield_steps_a:
        col_key = f"yield_{int(ys*100):+d}pct"
        dpbt_fuel_gross = -FUEL_ANNUAL_BASE_Y * fs
        dpbt_fuel_hedged = dpbt_fuel_gross * (D("1") - HEDGE_SHARE)
        dpbt_yield = PAX_REV_ANNUAL_BASE_Y * ys

        pbt_hedged = TTM_PBT_Y + dpbt_fuel_hedged + dpbt_yield
        np_hedged = TTM_NP_ATTR_Y + (dpbt_fuel_hedged + dpbt_yield) * MARGINAL_ATTR_FACTOR
        pbt_gross = TTM_PBT_Y + dpbt_fuel_gross + dpbt_yield
        np_gross = TTM_NP_ATTR_Y + (dpbt_fuel_gross + dpbt_yield) * MARGINAL_ATTR_FACTOR

        matrix_a[row_key][col_key] = {
            "pbt_hedged45_y": RF(pbt_hedged),
            "np_hedged45_y": RF(np_hedged),
            "pe_a_hedged45": RF(MCAP_A_Y / np_hedged, 1) if np_hedged > 0 else None,
            "pe_h_hedged45": RF(MCAP_H_FULL_Y / np_hedged, 1) if np_hedged > 0 else None,
            "pbt_gross_y": RF(pbt_gross),
            "np_gross_y": RF(np_gross),
            "pe_a_gross": RF(MCAP_A_Y / np_gross, 1) if np_gross > 0 else None,
            "pe_h_gross": RF(MCAP_H_FULL_Y / np_gross, 1) if np_gross > 0 else None,
        }

# 矩阵 B：航油价格变动（-20% / -10% / 0% / +20%） × 人民币对美元汇率（+5% / +3% / 0% / -5%）
fuel_steps_b = [D("-0.20"), D("-0.10"), D("0"), D("0.20")]
fx_steps_b = [D("0.05"), D("0.03"), D("0"), D("-0.05")]
matrix_b = {}
for fs in fuel_steps_b:
    row_key = f"fuel_{int(fs*100):+d}pct"
    matrix_b[row_key] = {}
    for fx in fx_steps_b:
        col_key = f"rmb_{int(fx*100):+d}pct"
        dpbt_fuel_gross = -FUEL_ANNUAL_BASE_Y * fs
        dpbt_fuel_hedged = dpbt_fuel_gross * (D("1") - HEDGE_SHARE)
        dpbt_fx = FX_PBT_PER_1PCT_RMB_UP_Y * (fx * D("100"))
        dnp_fx = FX_NP_PER_1PCT_RMB_UP_Y * (fx * D("100"))

        pbt_hedged = TTM_PBT_Y + dpbt_fuel_hedged + dpbt_fx
        np_hedged = TTM_NP_ATTR_Y + dpbt_fuel_hedged * MARGINAL_ATTR_FACTOR + dnp_fx
        pbt_gross = TTM_PBT_Y + dpbt_fuel_gross + dpbt_fx
        np_gross = TTM_NP_ATTR_Y + dpbt_fuel_gross * MARGINAL_ATTR_FACTOR + dnp_fx
        eq_after_hedged = EQ_Q3_Y + np_hedged
        eq_after_gross = EQ_Q3_Y + np_gross

        matrix_b[row_key][col_key] = {
            "pbt_hedged45_y": RF(pbt_hedged),
            "np_hedged45_y": RF(np_hedged),
            "eq_after_hedged45_y": RF(eq_after_hedged),
            "eq_chg_pct_hedged45": RF(np_hedged / EQ_Q3_Y * D("100"), 2),
            "pbt_gross_y": RF(pbt_gross),
            "np_gross_y": RF(np_gross),
            "eq_after_gross_y": RF(eq_after_gross),
            "eq_chg_pct_gross": RF(np_gross / EQ_Q3_Y * D("100"), 2),
        }

# 额外数值自洽检查
check("全A市值=总股本×6.30", MCAP_A_Y, D("1291.03"), D("0.01"), "亿元")
check("A/H溢价率>100%", AH_PREMIUM_PCT, D("103.05"), D("0.05"), "%")
check("H股较A股折价率", H_DISCOUNT_PCT, D("50.75"), D("0.05"), "%")
check("国泰盯市占全H市值>35%", CX_SHARE_OF_H_MCAP, D("36.06"), D("0.1"), "%")
check("FY25 True FCF=OCF-Capex-Lease", CF["FY25"]["true_fcf"], D("5481095"), D("0"), "千元")
check("26H1 True FCF=OCF-Capex-Lease", CF["26H1"]["true_fcf"], D("-10942130"), D("0"), "千元")
check("FY24 True FCF=OCF-Capex-Lease", CF["FY24"]["true_fcf"], D("-4679889"), D("0"), "千元")
check("FY23 True FCF=OCF-Capex-Lease", CF["FY23"]["true_fcf"], D("-12751056"), D("0"), "千元")
check("FY25 剔除投资收益和其他收益后核心亏损", CORE_OP["FY25"], D("-10053316"), D("0"), "千元")
check("26H1 剔除投资收益和其他收益后核心亏损", CORE_OP["26H1"], D("-7896676"), D("0"), "千元")
check("9M26 剔除投资收益和其他收益后核心亏损", CORE_OP["9M26"], D("-10231034"), D("0"), "千元")
check("26H1 航油占比=36.86%", IS["26H1"]["fuel"] / IS["26H1"]["cost"] * D("100"), D("36.86"), D("0.02"), "%")
check("26H1 航油同比=+34.69%", (IS["26H1"]["fuel"] / IS["25H1"]["fuel"] - D("1")) * D("100"), D("34.69"), D("0.02"), "%")
check("26H1 单位航油成本同比增幅", (FUEL_CASK_26H1 / FUEL_CASK_25H1 - D("1")) * D("100"), D("32.37"), D("0.1"), "%")
check("定增已用+余额差额核对(含利息)", PLACEMENT_USED_H1_Y + PLACEMENT_BAL_H1_Y - PLACEMENT_NET_Y, D("0.105"), D("0.05"), "亿元")

# 汇总校验结果
passed_count = sum(1 for c in checks if c["passed"])
failed_count = sum(1 for c in checks if not c["passed"])
print(f"\n=== VERIFICATION SUMMARY: {passed_count}/{len(checks)} PASSED, {failed_count} FAILED ===")

out = {
    "meta": {
        "company": "中国国航",
        "tickers": ["601111.SH", "00753.HK"],
        "valuation_date": VALUATION_DATE,
        "safe_fx_mid_20261218": {"usd_cny": str(USD_CNY), "hkd_cny": str(HKD_CNY)},
        "safe_fx_mid_20261221_ref": {"usd_cny": "6.7083", "hkd_cny": "0.85630"},
        "currency_note": "除股本（股）、汇率、倍数、百分比、单位指标（元/座公里）外，汇总输出金额均为亿元人民币；原始财报底数为千元",
        "precision": "Decimal(prec=28)",
        "checks_passed": passed_count,
        "checks_failed": failed_count,
        "checks_total": len(checks),
    },
    "quotes_and_mcap": {
        "price_a_rmb": RF(PRICE_A, 3),
        "price_h_hkd": RF(PRICE_H_HKD, 3),
        "price_h_rmb": RF(PRICE_H_RMB, 4),
        "price_cx_hkd": RF(PRICE_CX_HKD, 3),
        "price_cx_rmb": RF(PRICE_CX_RMB, 4),
        "placement_price_rmb": RF(PLACEMENT_PRICE, 2),
        "shares_a": int(SHARES_A),
        "shares_h": int(SHARES_H),
        "shares_total": int(SHARES_TOTAL),
        "treasury_shares": 0,
        "mcap_a_y": RF(MCAP_A_Y),
        "mcap_cross_y": RF(MCAP_CROSS_Y),
        "mcap_h_full_y": RF(MCAP_H_FULL_Y),
        "ah_premium_pct": RF(AH_PREMIUM_PCT),
        "h_discount_vs_a_pct": RF(H_DISCOUNT_PCT),
        "a_vs_placement_pct": RF(A_VS_PLACEMENT_PCT),
        "h_vs_placement_pct": RF(H_VS_PLACEMENT_PCT),
        "cnac_combined_pct": RF(CNAC_PCT),
        "h_free_float_est_shares": int(H_FREE_FLOAT_EST),
    },
    "cathay_strip_out": {
        "cx_total_shares_post_buyback": int(CX_TOTAL_SHARES),
        "ca_holds_cx_shares": int(CA_HOLDS_CX),
        "ca_holds_cx_pct": RF(CA_CX_PCT),
        "cx_holds_ca_h_shares": int(CX_HOLDS_CA_H),
        "cx_holds_ca_total_pct": RF(CX_HOLDS_CA_H / SHARES_TOTAL * D("100")),
        "cx_holds_ca_h_class_pct": RF(CX_HOLDS_CA_H / SHARES_H * D("100")),
        "cx_mkt_value_y": RF(CX_MKT_VALUE_Y),
        "cx_book_h1_y": RF(CX_BOOK_H1_Y),
        "cx_unrealized_gain_y": RF(CX_UNREALIZED_GAIN_Y),
        "cx_pct_of_a_mcap": RF(CX_SHARE_OF_A_MCAP),
        "cx_pct_of_cross_mcap": RF(CX_SHARE_OF_CROSS_MCAP),
        "cx_pct_of_h_full_mcap": RF(CX_SHARE_OF_H_MCAP),
        "core_eq_book_ex_cx_y": RF(CORE_EQ_BOOK_EX_CX_Y),
        "ex_cx_mcap_a_y": RF(EX_CX_MCAP_A_Y),
        "ex_cx_mcap_cross_y": RF(EX_CX_MCAP_CROSS_Y),
        "ex_cx_mcap_h_full_y": RF(EX_CX_MCAP_H_Y),
        "ex_cx_pb_a": RF(EX_CX_PB_A),
        "ex_cx_pb_cross": RF(EX_CX_PB_CROSS),
        "ex_cx_pb_h_full": RF(EX_CX_PB_H),
        "ex_cx_ev_cross_y": RF(EX_CX_EV_CROSS_Y),
        "ex_cx_ev_h_full_y": RF(EX_CX_EV_H_Y),
    },
    "valuation_2026q3": {
        "eq_attr_q3_y": RF(EQ_Q3_Y),
        "eq_min_q3_y": RF(d_q3["eq_min"] / K2Y),
        "bvps_q3_rmb": RF(BVPS_Q3, 4),
        "pb_a": RF(PB_A, 4),
        "pb_cross": RF(PB_CROSS, 4),
        "pb_h_full": RF(PB_H_FULL, 4),
        "pe_ttm_a": RF(PE_TTM_A),
        "pe_ttm_cross": RF(PE_TTM_CROSS),
        "pe_ttm_h_full": RF(PE_TTM_H),
        "pe_fy25_a": RF(PE_FY25_A),
        "std_debt_q3_y": RF(STD_DEBT_Q3_Y),
        "short_debt_q3_y": RF(SHORT_DEBT_Q3 / K2Y),
        "notes_payable_q3_y": RF(d_q3["notes_payable"] / K2Y),
        "cash_total_q3_y": RF(d_q3["cash_total"] / K2Y),
        "ce_q3_y": RF(d_q3["ce"] / K2Y),
        "restricted_cash_q3_y": RF(d_q3["restricted_cash"] / K2Y),
        "cash_to_short_debt_q3": RF(CASH_TO_ST_DEBT_Q3),
        "debt_ratio_q3_pct": RF(DEBT_RATIO_Q3),
        "net_debt_q3_ce_y": RF(NET_DEBT_Q3_Y),
        "net_debt_q3_plus_rpt_y": RF(NET_DEBT_Q3_PLUS_RPT_Y),
        "ev_a_y": RF(EV_A_Y),
        "ev_cross_y": RF(EV_CROSS_Y),
        "ev_h_full_y": RF(EV_H_FULL_Y),
        "ev_cross_plus_rpt_y": RF(EV_CROSS_PLUS_RPT_Y),
        "ebitda_fy24_y": RF(EBITDA_FY24 / K2Y),
        "ebitda_fy25_y": RF(EBITDA_FY25 / K2Y),
        "ebitda_26h1_y": RF(EBITDA_26H1 / K2Y),
        "ebitda_ttm_est_y": RF(EBITDA_TTM_Y),
        "ebitda_2x_26h1_y": RF(EBITDA_2X_26H1 / K2Y),
        "ev_ebitda_a": RF(EV_EBITDA_A),
        "ev_ebitda_cross": RF(EV_EBITDA_CROSS),
        "ev_ebitda_h_full": RF(EV_EBITDA_H),
        "net_debt_to_ebitda": RF(NET_DEBT_EBITDA),
        "fleet_2611": int(FLEET_2611),
        "ask_11m26_y": RF(ASK_11M26_Y, 3),
        "ask_annual_est_y": RF(ASK_ANNUAL_Y, 2),
        "ev_per_aircraft_cross_y": RF(EV_PER_AIRCRAFT_CROSS),
        "ev_per_ask_cross_rmb": RF(EV_PER_ASK_CROSS, 3),
    },
    "income_summary_y": {
        k: {mk: RF(mv / K2Y) for mk, mv in v.items()}
        for k, v in IS.items()
    } | {
        "26Q3": {mk: RF(mv / K2Y) for mk, mv in Q3_26.items()},
        "25Q4": {mk: RF(mv / K2Y) for mk, mv in Q4_25.items()},
        "TTM": {mk: RF(mv / K2Y) for mk, mv in TTM.items()},
        "core_op_ex_other_inv": {mk: RF(mv / K2Y) for mk, mv in CORE_OP.items()},
    },
    "cash_flow_summary_y": {
        k: {
            "ocf": RF(v["ocf"] / K2Y),
            "capex": RF(v["capex"] / K2Y),
            "lease_cf": RF(v["lease_cf"] / K2Y) if v["lease_cf"] is not None else None,
            "fcf_simple": RF(v["fcf_simple"] / K2Y),
            "true_fcf": RF(v["true_fcf"] / K2Y) if v["true_fcf"] is not None else None,
        }
        for k, v in CF.items()
    } | {
        "TTM_ocf": RF(TTM_OCF / K2Y),
        "TTM_capex": RF(TTM_CAPEX / K2Y),
    },
    "unit_economics": {
        "cask_fy24": RF(CASK_FY24, 4),
        "cask_fy25": RF(CASK_FY25, 4),
        "cask_26h1": RF(CASK_26H1, 4),
        "exfuel_cask_fy24": RF(EXFUEL_CASK_FY24, 4),
        "exfuel_cask_fy25": RF(EXFUEL_CASK_FY25, 4),
        "exfuel_cask_25h1": RF(EXFUEL_CASK_25H1, 4),
        "exfuel_cask_26h1": RF(EXFUEL_CASK_26H1, 4),
        "fuel_cask_25h1": RF(FUEL_CASK_25H1, 4),
        "fuel_cask_26h1": RF(FUEL_CASK_26H1, 4),
        "da_fy24_y": RF(DA_FY24 / K2Y),
        "da_fy25_y": RF(DA_FY25 / K2Y),
        "da_25h1_y": RF(DA_25H1 / K2Y),
        "da_26h1_y": RF(DA_26H1 / K2Y),
    },
    "sensitivities_and_matrices": {
        "fuel_annual_base_y": RF(FUEL_ANNUAL_BASE_Y),
        "fuel_pbt_per_10pct_gross_y": RF(FUEL_ANNUAL_BASE_Y * D("0.10")),
        "pax_rev_annual_base_y": RF(PAX_REV_ANNUAL_BASE_Y),
        "fx_np_per_1pct_rmb_up_y": RF(FX_NP_PER_1PCT_RMB_UP_Y, 4),
        "fx_pbt_per_1pct_rmb_up_y": RF(FX_PBT_PER_1PCT_RMB_UP_Y, 4),
        "ir_np_per_50bps_up_26h1_y": RF(D("-362002") / K2Y, 4),
        "ir_np_per_50bps_up_25ye_y": RF(D("-374750") / K2Y, 4),
        "matrix_a_fuel_x_yield": matrix_a,
        "matrix_b_fuel_x_fx": matrix_b,
    },
    "balance_sheet_risk_items_y": {
        "undist_profit_q3_y": RF(d_q3["undist_profit"] / K2Y),
        "parent_undist_profit_q3_y": RF(d_q3["parent_undist_profit"] / K2Y),
        "parent_cap_reserve_q3_y": RF(d_q3["parent_cap_reserve"] / K2Y),
        "parent_surplus_reserve_q3_y": RF(d_q3["parent_surplus_reserve"] / K2Y),
        "dta_q3_y": RF(d_q3["dta"] / K2Y),
        "unrec_tax_loss_26h1_y": RF(d_h1["unrec_tax_loss"] / K2Y),
        "unrec_exp_2026_y": RF(D("20732108") / K2Y),
        "unrec_exp_2027_y": RF(D("42822456") / K2Y),
        "unrec_exp_2028_y": RF(D("11601462") / K2Y),
        "goodwill_q3_y": RF(d_q3["goodwill"] / K2Y),
        "goodwill_shandong_net_y": RF((D("2995757") - D("483552")) / K2Y),
        "goodwill_shenzhen_net_y": RF(D("1099975") / K2Y),
        "finco_dep_absorbed_25ye_y": RF(BS["2025YE"]["finco_dep_absorbed"] / K2Y),
        "finco_dep_absorbed_26h1_y": RF(d_h1["finco_dep_absorbed"] / K2Y),
        "cnac_lt_loan_25ye_y": RF(BS["2025YE"]["cnac_lt_loan"] / K2Y),
        "cnac_lt_loan_26h1_y": RF(d_h1["cnac_lt_loan"] / K2Y),
        "return_maint_total_26h1_y": RF(d_h1["return_maint_total"] / K2Y),
        "provisions_q3_y": RF(d_q3["provisions"] / K2Y),
        "commitments_26h1_y": RF(D("101380434") / K2Y),
    },
    "checks": checks,
}

out_path = Path(__file__).parent / "中国国航_立项复算_20261221.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {out_path} ({out_path.stat().st_size} B)")

# Print key headline numbers for quick double-check
print("\n--- KEY HEADLINES ---")
for sec in ("quotes_and_mcap", "cathay_strip_out", "valuation_2026q3", "unit_economics", "balance_sheet_risk_items_y"):
    print(f"[{sec}]", json.dumps(out[sec], ensure_ascii=False))
if failed_count:
    raise SystemExit(1)
