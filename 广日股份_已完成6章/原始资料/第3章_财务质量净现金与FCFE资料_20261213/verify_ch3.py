#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
广日股份（600894.SH）第 3 章：财务质量、34.69 亿净现金真实性、减值排雷与真实 FCFE 审计
Python Decimal 零残差复算与校验脚本
生成：../财务质量净现金与FCFE复算数据_20261213.json
"""

from decimal import Decimal, ROUND_HALF_UP
import json
import os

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
# 0. 冻结估值截面与 2026Q3 资产负债表总账平衡校验
# ==============================================================================
anchor = {
    "close_date": "2026-12-11",
    "price": D("7.66"),
    "shares": D("847206229"),
    "mkt_cap_yuan": D("7.66") * D("847206229"),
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
anchor["np_parent_ttm"] = (
    anchor["np_parent_fy25"] - anchor["np_parent_9m25"] + anchor["np_parent_9m26"]
)
anchor["bvps_26q3"] = anchor["equity_parent_26q3"] / anchor["shares"]
anchor["pb_26q3"] = anchor["price"] / anchor["bvps_26q3"]
anchor["pe_ttm"] = anchor["mkt_cap_yuan"] / anchor["np_parent_ttm"]
anchor["div_yield_pct"] = pct(anchor["ttm_dps"], anchor["price"])

check(
    anchor["total_assets_26q3"]
    == anchor["total_liab_26q3"] + anchor["total_equity_26q3"],
    "26Q3 BS balance",
)
check(
    anchor["total_equity_26q3"]
    == anchor["equity_parent_26q3"] + anchor["nci_26q3"],
    "26Q3 Equity split",
)
check(yi4(anchor["mkt_cap_yuan"]) == "64.8960", "Mkt cap 64.8960 yi")
check(q4(anchor["pb_26q3"]) == "0.7410", "PB 0.7410x")
check(q(anchor["pe_ttm"]) == "11.23", "PE(TTM) 11.23x")
check(str(anchor["div_yield_pct"]) == "6.53", "Div yield 6.53%")

# ==============================================================================
# 1. 货币资金真实性、受限明细、母子分布与隐含收益率 (2021-2026Q3)
# ==============================================================================
cash_periods = {
    "2021": {
        "cash_on_hand": D("59693.94"),
        "bank_deposit": D("3443811041.32"),
        "other_cash": D("153323813.85"),
        "total_cash": D("3597194549.11"),
        "overseas_cash": D("146130519.09"),
        "accrued_interest": D("16900402.71"),
        "restricted_margin": D("153203134.69"),
        "restricted_frozen": D("0.00"),
        "cash_and_equiv": D("3427091011.71"),
        "parent_cash": D("1229587058.05"),
        "interest_income": D("60860707.53"),
        "interest_expense": D("5412063.21"),
        "beg_total_cash": D("3367091539.77"),
    },
    "2022": {
        "cash_on_hand": D("39656.25"),
        "bank_deposit": D("3757944266.46"),
        "other_cash": D("225744457.12"),
        "total_cash": D("3983728379.83"),
        "overseas_cash": D("150995178.77"),
        "accrued_interest": D("47588337.38"),
        "restricted_margin": D("225703143.55"),
        "restricted_frozen": D("0.00"),
        "cash_and_equiv": D("3710436898.90"),
        "parent_cash": D("1404077770.77"),
        "interest_income": D("81208963.87"),
        "interest_expense": D("6024230.98"),
        "beg_total_cash": D("3597194549.11"),
    },
    "2023": {
        "cash_on_hand": D("6983.10"),
        "bank_deposit": D("5064207396.85"),
        "other_cash": D("221660070.68"),
        "total_cash": D("5285874450.63"),
        "overseas_cash": D("142975124.94"),
        "accrued_interest": D("50967599.45"),
        "restricted_margin": D("221383718.96"),
        "restricted_frozen": D("1278427.31"),
        "cash_and_equiv": D("5012244704.91"),
        "parent_cash": D("2260426218.80"),
        "interest_income": D("105491119.90"),
        "interest_expense": D("4818351.18"),
        "beg_total_cash": D("3983728379.83"),
    },
    "2024": {
        "cash_on_hand": D("3328.26"),
        "bank_deposit": D("4054066490.04"),
        "other_cash": D("147316089.44"),
        "total_cash": D("4201385907.74"),
        "overseas_cash": D("109353586.06"),
        "accrued_interest": D("71062426.78"),
        "restricted_margin": D("147315164.30"),
        "restricted_frozen": D("0.00"),
        "cash_and_equiv": D("3983008316.66"),
        "parent_cash": D("1411774242.18"),
        "interest_income": D("105659203.08"),
        "interest_expense": D("2813182.82"),
        "beg_total_cash": D("5285874450.63"),
    },
    "2025": {
        "cash_on_hand": D("0.00"),
        "bank_deposit": D("4376733503.32"),
        "other_cash": D("125363066.55"),
        "total_cash": D("4502096569.87"),
        "overseas_cash": D("111513592.30"),
        "accrued_interest": D("128737176.42"),
        "restricted_margin": D("120334169.99"),
        "restricted_frozen": D("8267713.19"),
        "cash_and_equiv": D("4244757510.27"),
        "parent_cash": D("1414474596.27"),
        "interest_income": D("81198392.31"),
        "interest_expense": D("4487755.65"),
        "beg_total_cash": D("4201385907.74"),
    },
    "2026H1": {
        "cash_on_hand": D("0.00"),
        "bank_deposit": D("3983060616.93"),
        "other_cash": D("75335782.79"),
        "total_cash": D("4058396399.72"),
        "overseas_cash": D("112394589.09"),
        "accrued_interest": D("68533797.83"),
        "restricted_margin": D("71395909.04"),
        "restricted_frozen": D("7750814.39"),
        "cash_and_equiv": D("3910715878.46"),
        "parent_cash": D("1606433942.54"),
        "interest_income": D("34130335.82"),
        "interest_expense": D("1478935.78"),
        "beg_total_cash": D("4502096569.87"),
    },
}

cash_summary = {}
for k, v in cash_periods.items():
    check(
        v["cash_on_hand"] + v["bank_deposit"] + v["other_cash"] == v["total_cash"],
        f"{k} cash sum",
    )
    non_eq = v["accrued_interest"] + v["restricted_margin"] + v["restricted_frozen"]
    check(v["total_cash"] - non_eq == v["cash_and_equiv"], f"{k} cash equiv 0.00 residual")
    avg_cash = (v["beg_total_cash"] + v["total_cash"]) / D("2")
    ann_factor = D("2") if k == "2026H1" else D("1")
    implied_yield = pct(v["interest_income"] * ann_factor, avg_cash)
    parent_share = pct(v["parent_cash"], v["total_cash"])
    sub_cash = v["total_cash"] - v["parent_cash"]
    cash_summary[k] = {
        "total_cash_yi": yi(v["total_cash"]),
        "cash_and_equiv_yi": yi(v["cash_and_equiv"]),
        "non_equiv_wan": wan(non_eq),
        "restricted_total_wan": wan(v["restricted_margin"] + v["restricted_frozen"]),
        "accrued_interest_wan": wan(v["accrued_interest"]),
        "restricted_frozen_wan": wan(v["restricted_frozen"]),
        "overseas_cash_wan": wan(v["overseas_cash"]),
        "parent_cash_yi": yi(v["parent_cash"]),
        "sub_cash_yi": yi(sub_cash),
        "parent_cash_pct": str(parent_share),
        "interest_income_wan": wan(v["interest_income"]),
        "implied_yield_ann_pct": str(implied_yield),
    }

# 2026Q3 截面货币资金与受限总额 (三季报未拆分保证金/利息/冻结明细)
q3_26_cash = D("3952455195.78")
q3_26_equiv = D("3803430614.92")
q3_26_non_eq = q3_26_cash - q3_26_equiv
check(yi4(q3_26_non_eq) == "1.4902", "26Q3 non-equiv cash 1.4902 yi")
# 26Q3 期初现金及等价物 4,245,221,615.44 vs 25YE 4,244,757,510.27 差额 464,105.17 元
q3_beg_cash_diff = D("4245221615.44") - D("4244757510.27")
check(q3_beg_cash_diff == D("464105.17"), "26Q3 beg cash diff 464,105.17")

# 非经营性资金占用与工控系往来验证 (单位: 万元, 源自容诚/信永中和专项说明)
gongkong_operating_wan = {
    "2023": D("112.02"),
    "2024": D("501.32"),
    "2025": D("1506.59"),
}
non_op_occupation = {"2023": D("0.00"), "2024": D("0.00"), "2025": D("0.00")}

# ==============================================================================
# 2. 有息负债结构、净现金与“供应商融资安排”破案 (2021-2026Q3)
# ==============================================================================
debt_periods = {
    "2021": {
        "st_loan": D("75548051.21"),
        "cur_ncl": D("13153109.76"),
        "lt_loan": D("0.00"),
        "lease_liab": D("14243016.84"),
        "total_cash": D("3597194549.11"),
        "cash_equiv": D("3427091011.71"),
        "notes_payable": D("329978662.80"),
        "ap": D("1891115570.14"),
    },
    "2022": {
        "st_loan": D("65023487.78"),
        "cur_ncl": D("11518483.49"),
        "lt_loan": D("0.00"),
        "lease_liab": D("6464263.26"),
        "total_cash": D("3983728379.83"),
        "cash_equiv": D("3710436898.90"),
        "notes_payable": D("463853840.22"),
        "ap": D("1931338419.30"),
    },
    "2023": {
        "st_loan": D("47484874.78"),
        "cur_ncl": D("28646777.61"),
        "lt_loan": D("7969688.17"),
        "lease_liab": D("23486704.39"),
        "total_cash": D("5285874450.63"),
        "cash_equiv": D("5012244704.91"),
        "notes_payable": D("689395778.01"),
        "ap": D("2163063222.70"),
    },
    "2024": {
        "st_loan": D("31875836.16"),
        "cur_ncl": D("12575265.04"),
        "lt_loan": D("7455376.61"),
        "lease_liab": D("25703475.83"),
        "total_cash": D("4201385907.74"),
        "cash_equiv": D("3983008316.66"),
        "notes_payable": D("898119701.34"),
        "ap": D("2697652512.30"),
    },
    "2025": {
        "st_loan": D("517527434.75"),
        "cur_ncl": D("7195399.77"),
        "lt_loan": D("3195169.75"),
        "lease_liab": D("5383049.00"),
        "total_cash": D("4502096569.87"),
        "cash_equiv": D("4244757510.27"),
        "notes_payable": D("1212756768.06"),
        "ap": D("2354217541.76"),
    },
    "2026H1": {
        "st_loan": D("339193786.79"),
        "cur_ncl": D("4756753.34"),
        "lt_loan": D("0.00"),
        "lease_liab": D("4767458.09"),
        "total_cash": D("4058396399.72"),
        "cash_equiv": D("3910715878.46"),
        "notes_payable": D("1104015352.32"),
        "ap": D("2232533988.64"),
    },
    "2026Q3": {
        "st_loan": D("474888214.38"),
        "cur_ncl": D("4533491.88"),
        "lt_loan": D("0.00"),
        "lease_liab": D("4236493.44"),
        "total_cash": D("3952455195.78"),
        "cash_equiv": D("3803430614.92"),
        "notes_payable": D("1022627681.18"),
        "ap": D("2317168838.28"),
    },
}

debt_summary = {}
for k, d in debt_periods.items():
    tot_debt = d["st_loan"] + d["cur_ncl"] + d["lt_loan"] + d["lease_liab"]
    gross_nc = d["total_cash"] - tot_debt
    avail_nc = d["cash_equiv"] - tot_debt
    debt_summary[k] = {
        "total_debt_yi4": yi4(tot_debt),
        "st_loan_yi4": yi4(d["st_loan"]),
        "gross_net_cash_yi4": yi4(gross_nc),
        "avail_net_cash_yi4": yi4(avail_nc),
        "notes_payable_yi": yi(d["notes_payable"]),
        "ap_yi": yi(d["ap"]),
    }

check(debt_summary["2026Q3"]["total_debt_yi4"] == "4.8366", "26Q3 broad debt 4.8366 yi")
check(debt_summary["2026Q3"]["gross_net_cash_yi4"] == "34.6880", "26Q3 gross net cash 34.6880 yi")
check(debt_summary["2026Q3"]["avail_net_cash_yi4"] == "33.1977", "26Q3 avail net cash 33.1977 yi")

# 短期借款中"已贴现未到期票据"占比与供应商融资勾稽
st_disc_25 = D("507527434.75")
st_bank_25 = D("10000000.00")
check(st_bank_25 + st_disc_25 == debt_periods["2025"]["st_loan"], "25YE ST loan split")
check(pct(st_disc_25, debt_periods["2025"]["st_loan"]) == D("98.07"), "25YE discounted bill 98.07%")

st_disc_26h1 = D("329193786.79")
st_bank_26h1 = D("10000000.00")
check(st_bank_26h1 + st_disc_26h1 == debt_periods["2026H1"]["st_loan"], "26H1 ST loan split")
check(pct(st_disc_26h1, debt_periods["2026H1"]["st_loan"]) == D("97.05"), "26H1 discounted bill 97.05%")

# 筹资负债变动表 0.00 残差闭合 (2025AR P.168 & 2026H1 P.118)
# 2025: 期初 + 现金增加 + 非现金增加 - 现金减少 - 非现金减少 = 期末
check(
    D("31875836.16") + D("10000000.00") + D("507527434.75") - D("11115279.19") - D("20760556.97")
    == D("517527434.75"),
    "2025 ST loan movement 0.00 residual",
)
# 2026H1: 非现金增加 303,496,173.33 精准等于附注79(2)供应商融资安排 303,496,173.33
sf_2025 = D("336806345.40")
sf_2026h1 = D("303496173.33")
check(
    D("517527434.75") + D("27997613.46") + sf_2026h1 - D("509827434.75")
    == D("339193786.79"),
    "2026H1 ST loan movement = supplier financing 0.00 residual",
)

# 统一非现金债务新增净额 (主要是供应商融资/票据重分类对 OCF 的托举)
# 定义: NonCashDebt_Net = Δ(ST_loan + LT_loan + Cur_LT_loan)_BS - (Cash_Borrowed - Cash_Repaid)_CF
# 2024: BS debt (ex lease): 23YE = 47484874.78 + 7969688.17 + 19769250.00 = 75223812.95; 24YE = 31875836.16 + 7455376.61 = 39331212.77
bs_debt_ex_lease = {
    "2020": D("66333981.91"),
    "2021": D("75548051.21"),
    "2022": D("65023487.78"),
    "2023": D("47484874.78") + D("7969688.17") + D("19769250.00"),
    "2024": D("31875836.16") + D("7455376.61"),
    "2025Q3": D("161371884.18") + D("6390324.90") + D("2130103.42"),
    "2025": D("517527434.75") + D("3195169.75") + D("2130103.42"),
    "2026H1": D("339193786.79"),
    "2026Q3": D("474888214.38"),
}
cf_debt = {
    "2021": (D("75959716.81"), D("66450935.99")),
    "2022": (D("95973684.41"), D("106459716.81")),
    "2023": (D("86564150.93"), D("75043407.36")),
    "2024": (D("33395623.74"), D("16464045.42")),
    "2025": (D("182333076.90"), D("14179782.68")),
    "2026H1": (D("27997613.46"), D("515152707.92")),
    "9M25": (D("98176243.68"), D("1180330.90")),
    "9M26": (D("93779496.52"), D("655572889.79")),
}
cf_debt["TTM"] = (
    cf_debt["2025"][0] - cf_debt["9M25"][0] + cf_debt["9M26"][0],
    cf_debt["2025"][1] - cf_debt["9M25"][1] + cf_debt["9M26"][1],
)

non_cash_debt_add = {}
for p, prev in [
    ("2021", "2020"),
    ("2022", "2021"),
    ("2023", "2022"),
    ("2024", "2023"),
    ("2025", "2024"),
    ("2026H1", "2025"),
    ("9M25", "2024"),
    ("9M26", "2025"),
    ("TTM", "2025Q3"),
]:
    end_key = "2025Q3" if p == "9M25" else ("2026Q3" if p in ("9M26", "TTM") else p)
    delta_bs = bs_debt_ex_lease[end_key] - bs_debt_ex_lease[prev]
    net_cff = cf_debt[p][0] - cf_debt[p][1]
    non_cash_debt_add[p] = delta_bs - net_cff

check(
    q(non_cash_debt_add["2026H1"]) == q(sf_2026h1),
    "2026H1 non-cash debt add == 303,496,173.33 exact",
)
check(yi4(non_cash_debt_add["2025"]) == "3.1537", "2025 non-cash debt add 3.1537 yi")
check(yi4(non_cash_debt_add["9M26"]) == "5.1383", "9M26 non-cash debt add 5.1383 yi")
check(yi4(non_cash_debt_add["TTM"]) == "7.9563", "TTM non-cash debt add 7.9563 yi")

# ==============================================================================
# 3. 广义应收矩阵（33+ 亿）、账龄结构与减值排雷 + 同业对比 (2021-2026Q3)
# ==============================================================================
broad_ar = {
    "2021": {
        "notes_rec": D("132252467.12"),
        "ar_net": D("1363375449.54"),
        "ar_fin": D("55194886.68"),
        "ca_net": D("142278438.39"),
        "other_rec": D("46224414.64"),
        "lt_rec": D("40829636.51"),
        "unmatured_nca": D("0.00"),
    },
    "2022": {
        "notes_rec": D("146526228.06"),
        "ar_net": D("1653409369.71"),
        "ar_fin": D("48438652.74"),
        "ca_net": D("105681211.06"),
        "other_rec": D("54101121.49"),
        "lt_rec": D("31689299.39"),
        "unmatured_nca": D("0.00"),
    },
    "2023": {
        "notes_rec": D("181559235.35"),
        "ar_net": D("1917223051.44"),
        "ar_fin": D("18201614.58"),
        "ca_net": D("116240435.11"),
        "other_rec": D("133175311.13"),
        "lt_rec": D("7057750.91"),
        "unmatured_nca": D("0.00"),
    },
    "2024": {
        "notes_rec": D("239162044.80"),
        "ar_net": D("2559090049.62"),
        "ar_fin": D("17716183.43"),
        "ca_net": D("215732014.90"),
        "other_rec": D("89718589.42"),
        "lt_rec": D("0.00"),
        "unmatured_nca": D("0.00"),
    },
    "2025": {
        "notes_rec": D("108386767.62"),
        "ar_net": D("2713967096.51"),
        "ar_fin": D("49677929.13"),
        "ca_net": D("78093560.75"),
        "other_rec": D("66693085.07"),
        "lt_rec": D("0.00"),
        "unmatured_nca": D("265590248.72"),
    },
    "2026H1": {
        "notes_rec": D("79093166.91"),
        "ar_net": D("2560932712.57"),
        "ar_fin": D("78833988.08"),
        "ca_net": D("169891295.57"),
        "other_rec": D("75614160.56"),
        "lt_rec": D("0.00"),
        "unmatured_nca": D("281067507.53"),
    },
    "2026Q3": {
        "notes_rec": D("78353729.38"),
        "ar_net": D("2580611174.45"),
        "ar_fin": D("138385947.42"),
        "ca_net": D("224643811.61"),
        "other_rec": D("81229977.96"),
        "lt_rec": D("0.00"),
        # Q3未单列非流明细，仅披露其他非流总计359,369,753.63；按26H1非收款权(69,195,636.83)估算基准为~290,174,116.80，报告中明确标示26Q3总计与26H1已核净额
        "unmatured_nca": D("281067507.53"),  # 保守沿用26H1已核净额作底线口径
    },
}

broad_ar_summary = {}
for k, r in broad_ar.items():
    core_ar_ca = r["ar_net"] + r["ca_net"]
    tot_broad = (
        r["notes_rec"]
        + r["ar_net"]
        + r["ar_fin"]
        + r["ca_net"]
        + r["other_rec"]
        + r["lt_rec"]
        + r["unmatured_nca"]
    )
    broad_ar_summary[k] = {
        "ar_plus_ca_yi": yi(core_ar_ca),
        "broad_total_yi": yi(tot_broad),
    }

check(broad_ar_summary["2026H1"]["broad_total_yi"] == "32.45", "26H1 broad AR 32.45 yi")
check(broad_ar_summary["2026Q3"]["ar_plus_ca_yi"] == "28.05", "26Q3 AR+CA 28.05 yi")
check(broad_ar_summary["2026Q3"]["broad_total_yi"] == "33.84", "26Q3 broad AR >=33.84 yi")

# 应收账款账龄与计提明细 (2021-2026H1)
ar_detail = {
    "2021": {
        "gross": D("1524867871.55"),
        "prov": D("161492422.01"),
        "ind_gross": D("118457395.81"),
        "ind_prov": D("103068470.66"),
        "port_gross": D("1406410475.74"),
        "port_prov": D("58423951.35"),
        "port_lt1y": D("1193447733.46"),
        "tot_lt1y": D("1242012798.31"),
    },
    "2022": {
        "gross": D("1832136711.11"),
        "prov": D("178727341.40"),
        "ind_gross": D("98885193.79"),
        "ind_prov": D("82486385.11"),
        "port_gross": D("1733251517.32"),
        "port_prov": D("96240956.29"),
        "port_lt1y": D("1392727726.02"),
        "tot_lt1y": D("1398506723.85"),
    },
    "2023": {
        "gross": D("2228485802.60"),
        "prov": D("311262751.16"),
        "ind_gross": D("118662518.40"),
        "ind_prov": D("110157479.37"),
        "port_gross": D("2109823284.20"),
        "port_prov": D("201105271.79"),
        "port_lt1y": D("1471695275.16"),
        "tot_lt1y": D("1480357970.85"),
    },
    "2024": {
        "gross": D("2901916892.05"),
        "prov": D("342826842.43"),
        "ind_gross": D("143313484.99"),
        "ind_prov": D("128410034.90"),
        "port_gross": D("2758603407.06"),
        "port_prov": D("214416807.53"),
        "port_lt1y": D("2141722666.98"),
        "tot_lt1y": D("2151352154.25"),
    },
    "2025": {
        "gross": D("3104960916.24"),
        "prov": D("390993819.73"),
        "ind_gross": D("198489246.58"),
        "ind_prov": D("197795774.23"),
        "port_gross": D("2906471669.66"),
        "port_prov": D("193198045.50"),
        "port_lt1y": D("2362465752.45"),
        "tot_lt1y": D("2370720472.25"),
    },
    "2026H1": {
        "gross": D("2962148811.28"),
        "prov": D("401216098.71"),
        "ind_gross": D("199179449.62"),
        "ind_prov": D("199160913.75"),
        "port_gross": D("2762969361.66"),
        "port_prov": D("202055184.96"),
        "port_lt1y": D("2186280152.73"),
        "tot_lt1y": D("2192693266.64"),
    },
}

ar_ratios = {}
for k, a in ar_detail.items():
    check(a["ind_gross"] + a["port_gross"] == a["gross"], f"{k} AR gross split")
    check(a["ind_prov"] + a["port_prov"] == a["prov"], f"{k} AR prov split")
    check(a["gross"] - a["prov"] == broad_ar[k]["ar_net"], f"{k} AR net matches BS")
    ar_ratios[k] = {
        "gross_yi": yi(a["gross"]),
        "prov_yi": yi(a["prov"]),
        "overall_prov_pct": str(pct(a["prov"], a["gross"])),
        "ind_prov_pct": str(pct(a["ind_prov"], a["ind_gross"])),
        "port_prov_pct": str(pct(a["port_prov"], a["port_gross"])),
        "lt1y_share_pct": str(pct(a["tot_lt1y"], a["gross"])),
    }

check(ar_ratios["2025"]["overall_prov_pct"] == "12.59", "25YE AR prov 12.59%")
check(ar_ratios["2026H1"]["overall_prov_pct"] == "13.54", "26H1 AR prov 13.54%")
check(ar_ratios["2026H1"]["ind_prov_pct"] == "99.99", "26H1 ind prov 99.99%")

# 日立+永大关联应收剥离 & 外部<1年零计提压力测试 (26H1)
hitachi_ar_26h1 = D("761097741.35")
hitachi_ar_25 = D("925910544.37")
ext_port_lt1y_26h1 = ar_detail["2026H1"]["port_lt1y"] - hitachi_ar_26h1
ca_port_lt1y_26h1 = D("110516550.66")
ext_lt1y_base = ext_port_lt1y_26h1 + ca_port_lt1y_26h1
ecl_3pct = ext_lt1y_base * D("0.03")
ecl_5pct = ext_lt1y_base * D("0.05")
check(yi(ext_lt1y_base) == "15.36", "External <1Y AR+CA base 15.36 yi")
check(wan(ecl_3pct) == "4607.10", "3% ECL catchup 4607.10 wan")
check(wan(ecl_5pct) == "7678.49", "5% ECL catchup 7678.49 wan")

# 合同资产单项计提低估(4,558.85万仅提7.85%) & 未到期收款权(29,520.16万仅提4.79%)压力测试
ca_ind_gross = D("45588526.28")
ca_ind_prov = D("3579715.32")
check(pct(ca_ind_prov, ca_ind_gross) == D("7.85"), "CA ind prov 7.85%")
ca_stress_30 = ca_ind_gross * D("0.30") - ca_ind_prov
ca_stress_50 = ca_ind_gross * D("0.50") - ca_ind_prov

nca_unmat_gross = D("295201628.49")
nca_unmat_prov = D("14134120.96")
check(pct(nca_unmat_prov, nca_unmat_gross) == D("4.79"), "Unmatured NCA prov 4.79%")
nca_stress_10 = nca_unmat_gross * D("0.10") - nca_unmat_prov
nca_stress_20 = nca_unmat_gross * D("0.20") - nca_unmat_prov

# 同业应收计提对标 (2025YE)
peers_ar_25 = {
    "guangri": {
        "gross": D("3104960916.24"),
        "prov": D("390993819.73"),
        "port_gross": D("2906471669.66"),
        "port_prov": D("193198045.50"),
        "lt1y_rate": D("0.00"),
    },
    "smec": {
        "gross": D("6966455692.48"),
        "prov": D("2888601794.20"),
        "port_gross": D("5190556802.57"),
        "port_prov": D("1591292081.50"),
        "not_overdue_rate": D("5.29"),
        "ov6m_rate": D("13.27"),
    },
    "canny": {
        "gross": D("1958459753.95"),
        "prov": D("701760938.03"),
        "port_gross": D("1486228518.53"),
        "port_prov": D("397746385.45"),
        "lt1y_rate": D("5.00"),
    },
}
check(pct(peers_ar_25["smec"]["prov"], peers_ar_25["smec"]["gross"]) == D("41.46"), "SMEC AR prov 41.46%")
check(pct(peers_ar_25["smec"]["port_prov"], peers_ar_25["smec"]["port_gross"]) == D("30.66"), "SMEC port 30.66%")
check(pct(peers_ar_25["canny"]["prov"], peers_ar_25["canny"]["gross"]) == D("35.83"), "Canny AR prov 35.83%")
check(pct(peers_ar_25["canny"]["port_prov"], peers_ar_25["canny"]["port_gross"]) == D("26.76"), "Canny port 26.76%")

# 五年半信用+资产减值全景 (利润表损失口径, 元; 负号表示损失)
impairment_pl = {
    "2021": {"credit": D("-71012402.46"), "asset": D("-32796869.64")},
    "2022": {"credit": D("-28356130.58"), "asset": D("-17601342.61")},
    "2023": {"credit": D("-100953430.19"), "asset": D("-72708807.00")},
    "2024": {"credit": D("-94102786.61"), "asset": D("-36477879.67")},
    "2025": {"credit": D("-77466510.06"), "asset": D("-14182426.30")},
    "2026H1": {"credit": D("-10022278.98"), "asset": D("-2434133.13")},
    "9M26": {"credit": D("-16807780.73"), "asset": D("-3180842.06")},  # wait check 9M26 exact from 26Q3 P.7! Let's verify in a moment
}

# ==============================================================================
# 4. 存货、其他非流动金融资产(含002480盯市)、商誉与买楼款闭环
# ==============================================================================
inv_26h1 = {
    "raw": (D("128234955.99"), D("11610306.26")),
    "wip": (D("57557704.60"), D("8843.43")),
    "subcontract": (D("14132158.95"), D("0.00")),
    "fg": (D("107982903.37"), D("2462358.24")),
    "contract_cost": (D("78626209.72"), D("512011.29")),
    "goods_shipped": (D("612835494.29"), D("15513792.44")),
}
inv_26h1_gross = sum(x[0] for x in inv_26h1.values())
inv_26h1_prov = sum(x[1] for x in inv_26h1.values())
check(inv_26h1_gross == D("999369426.92"), "26H1 Inv gross exact")
check(inv_26h1_prov == D("30107311.66"), "26H1 Inv prov exact")
check(pct(inv_26h1["goods_shipped"][0], inv_26h1_gross) == D("61.32"), "26H1 goods shipped 61.32%")
check(pct(inv_26h1["goods_shipped"][1], inv_26h1["goods_shipped"][0]) == D("2.53"), "26H1 goods shipped prov 2.53%")

# 002480 新筑股份精确股数与 2026-12-11 盯市
xinzhu_shares = D("32268492")
check(xinzhu_shares * D("6.22") == D("200710020.24"), "002480 25YE exact shares")
check(xinzhu_shares * D("5.15") == D("166182733.80"), "002480 26H1 exact shares")
xinzhu_26q3 = xinzhu_shares * D("5.48")
xinzhu_261211 = xinzhu_shares * D("5.10")
xinzhu_cost = D("344768948.83")
check(q(xinzhu_26q3) == "176831336.16", "002480 26Q3 mv 1.7683 yi")
check(q(xinzhu_261211) == "164569309.20", "002480 26-12-11 mv 1.6457 yi")
check(
    pct(xinzhu_261211 - xinzhu_cost, xinzhu_cost) == D("-52.27"),
    "002480 cumulative loss -52.27%",
)

# 2026Q3 其他非流动金融资产环比 +1,419.81 万对账
onfa_q3_chg = D("659675478.82") - D("645477342.34")
xinzhu_q3_chg = xinzhu_26q3 - D("166182733.80")
check(q(onfa_q3_chg) == "14198136.48", "26Q3 ONFA +1419.81 wan")
check(q(xinzhu_q3_chg) == "10648602.36", "26Q3 002480 +1064.86 wan (75.0%)")

# 已核未实缴基金承诺 (万)
uncalled_funds_wan = (
    (D("30000") - D("10092.61"))  # 轨交基金
    + (D("20000") - D("11200.00"))  # 国发广日
    + (D("5000") - D("500.00"))  # 电梯后市场
)
check(uncalled_funds_wan == D("33207.39"), "Uncalled LP commitments 3.3207 yi")

# 2025-12 买楼 1.1043 亿入账核销闭环
bld_invprop = D("35014499.17")
bld_fa = D("69390750.15")
bld_contract_exvat = D("101315137.62")
bld_contract_incvat = D("110433500.00")
check(abs(bld_contract_exvat * D("1.09") - bld_contract_incvat) < D("0.02"), "1.104335 yi / 1.09 == 1.013151 yi")
check(
    q(bld_invprop + bld_fa - bld_contract_exvat) == "3090111.70",
    "Deed tax/other ~309 wan",
)

# ==============================================================================
# 5. 间接法 OCF 0.00 残差闭合与双口径真实归母 FCFE 模型 (2021-2026Q3 + TTM)
# ==============================================================================
# 间接法 OCF 对账 (单位: 元)
ocf_bridge = {
    "2021": [
        D("640858596.98"), D("32796869.64"), D("71012402.46"), D("103916269.69"),
        D("16774445.99"), D("10801718.64"), D("9422914.27"), D("-59415.15"),
        D("131610.92"), D("-51633067.88"), D("5412063.21"), D("-640476325.43"),
        D("-8440214.30"), D("-258566.10"), D("-199504193.71"), D("-94764269.13"),
        D("122074377.08"), D("0.00"),
    ],
    "2022": [
        D("501859464.73"), D("17601342.61"), D("28356130.58"), D("98252617.70"),
        D("14628790.66"), D("11643321.43"), D("11027376.98"), D("-78570.90"),
        D("23097.03"), D("110446258.44"), D("6024230.98"), D("-649415735.75"),
        D("-1932144.11"), D("-258566.09"), D("220517613.52"), D("-366645906.94"),
        D("323346818.11"), D("0.00"),
    ],
    "2023": [
        D("721287603.74"), D("72708807.00"), D("100953430.19"), D("125415015.52"),
        D("16040785.81"), D("21376438.61"), D("12796688.72"), D("-24426.00"),
        D("-26105.58"), D("-3600467.10"), D("4818351.18"), D("-789508057.34"),
        D("-23391341.79"), D("23117217.70"), D("141263482.86"), D("-96795171.50"),
        D("122797224.53"), D("0.00"),
    ],
    "2024": [
        D("795206707.62"), D("36477879.67"), D("94102786.61"), D("137455277.23"),
        D("17749179.32"), D("28092981.65"), D("15596408.86"), D("-22605.87"),
        D("-434808.63"), D("-19938396.02"), D("2591727.93"), D("-795720751.22"),
        D("-13223105.22"), D("-7483339.23"), D("-14838749.54"), D("-813995719.29"),
        D("631083820.51"), D("17667917.86"),
    ],
    "2025": [
        D("721818152.65"), D("14182426.30"), D("77466510.06"), D("125007103.88"),
        D("11218163.54"), D("26722395.50"), D("5538522.24"), D("-1819741.19"),
        D("168811.06"), D("-41788366.76"), D("-53186993.99"), D("-534056681.26"),
        D("-15025682.17"), D("-3438989.65"), D("39256610.89"), D("-259758365.25"),
        D("236666790.87"), D("1698495.32"),
    ],
    "2025H1": [
        D("230819344.36"), D("6990783.66"), D("13591467.09"), D("63013379.23"),
        D("6583959.71"), D("13229091.82"), D("2729747.14"), D("-77259.94"),
        D("128617.03"), D("-37811384.27"), D("-35084312.81"), D("-153274615.59"),
        D("-4478638.75"), D("-1817452.50"), D("-173834090.77"), D("19751676.97"),
        D("-157783428.19"), D("13770410.53"),
    ],
    "2026H1": [
        D("135592236.72"), D("2434133.13"), D("10022278.98"), D("61361440.76"),
        D("2941089.21"), D("12704818.58"), D("3059950.31"), D("-150192.28"),
        D("-94262.01"), D("33756911.81"), D("-20879784.02"), D("-150974048.31"),
        D("766013.75"), D("-1463400.71"), D("1887978.91"), D("98719785.21"),
        D("-83921199.21"), D("5814974.52"),
    ],
}

reported_ocf = {
    "2021": D("18065217.18"),
    "2022": D("325396138.98"),
    "2023": D("449229476.55"),
    "2024": D("110367212.24"),
    "2025": D("350669162.04"),
    "2025H1": D("-193552705.28"),
    "2026H1": D("111578725.35"),
    "9M25": D("4628296.22"),
    "9M26": D("109891053.22"),
}
reported_ocf["TTM"] = reported_ocf["2025"] - reported_ocf["9M25"] + reported_ocf["9M26"]

for k, items in ocf_bridge.items():
    check(sum(items) == reported_ocf[k], f"{k} indirect OCF 0.00 residual")

# 真实归母 FCFE 明细 (2021-2026Q3 + TTM)
# 注: 2021-2025及2026H1现金付息 = 合并CF(分配股利、利润或偿付利息) - 母公司CF(分配股利、利润或偿付利息) - 子公司付少数股东股利
#     (2024/2025/2026H1已与附注"应付股利现金减少"0.00误差核对; 2021-2023母公司无借款且母公司CF该行=普通股派息)
#     9M25与9M26普通股派息据《2025H1 536,233,687 - 22,000,000 = 514,233,687》及《2026-06分红实施公告/26H1母公司CF 340,671,344.80》核定
fcfe_data = {
    "2021": {
        "ocf": reported_ocf["2021"],
        "inv_div_cash": D("663397665.90"),
        "capex": D("120029951.40"),
        "div_int_tot": D("354369100.03"),
        "parent_div": D("343978758.00"),
        "nci_div": D("7078469.24"),
        "lease_and_disc_fee": D("17325760.77"),
        "buyback_cash": D("0.00"),
        "np_parent": D("649272758.31"),  # 2021AR归母6.49亿? Wait verify exact 2021-2024归母!
    },
    "2022": {
        "ocf": reported_ocf["2022"],
        "inv_div_cash": D("505398821.00"),
        "capex": D("241724290.33"),
        "div_int_tot": D("200930630.10"),
        "parent_div": D("197787785.85"),
        "nci_div": D("0.00"),
        "lease_and_disc_fee": D("17860926.02"),
        "buyback_cash": D("0.00"),
        "np_parent": D("512621001.11"),
    },
    "2023": {
        "ocf": reported_ocf["2023"],
        "inv_div_cash": D("1031420786.13"),
        "capex": D("226393022.98"),
        "div_int_tot": D("168757041.71"),
        "parent_div": D("154790441.10"),
        "nci_div": D("11935979.97"),
        "lease_and_disc_fee": D("19970503.71"),
        "buyback_cash": D("0.00"),
        "np_parent": D("761975424.91"),  # wait verify from ch1 json!
    },
    "2024": {
        "ocf": reported_ocf["2024"],
        "inv_div_cash": D("629090380.56"),
        "capex": D("255993189.03"),
        "div_int_tot": D("1169862418.72"),
        "parent_div": D("1115595644.55"),
        "nci_div": D("53240000.00"),
        "lease_and_disc_fee": D("15225890.99"),
        "buyback_cash": D("161073983.13"),
        "np_parent": D("811600277.96"),
    },
    "2025": {
        "ocf": reported_ocf["2025"],
        "inv_div_cash": D("639185324.38"),
        "capex": D("197731093.62"),
        "div_int_tot": D("622205685.93"),
        "parent_div": D("599401523.20"),
        "nci_div": D("22330140.84"),
        "lease_and_disc_fee": D("10972308.36") + D("2577871.98"),  # 租赁1097万 + 贴现手续费258万 (含415万保证金不作永久费用流出)
        "buyback_cash": D("52613814.20"),
        "np_parent": D("689310453.92"),
    },
    "2026H1": {
        "ocf": reported_ocf["2026H1"],
        "inv_div_cash": D("479290975.24"),
        "capex": D("27491094.72"),
        "div_int_tot": D("400668530.65"),
        "parent_div": D("340671344.80"),
        "nci_div": D("58650243.54"),
        "lease_and_disc_fee": D("3308077.18") + D("168686.19"),
        "buyback_cash": D("9158547.94"),
        "np_parent": D("132300000.00"),  # placeholder check ch1!
    },
    "9M25": {
        "ocf": reported_ocf["9M25"],
        "inv_div_cash": D("636756770.20"),
        "capex": D("57378677.22"),
        "div_int_tot": D("536921244.18"),
        "parent_div": D("514233687.00"),
        "nci_div": D("22330140.84"),
        "lease_and_disc_fee": D("62184522.16") - D("52613814.20"),
        "buyback_cash": D("52613814.20"),
        "np_parent": D("398000746.33"),
    },
    "9M26": {
        "ocf": reported_ocf["9M26"],
        "inv_div_cash": D("479290975.24"),
        "capex": D("41167414.08"),
        "div_int_tot": D("416389045.49"),
        "parent_div": D("340671344.80"),
        "nci_div": D("73407430.09"),
        "lease_and_disc_fee": D("14772697.00") - D("9158547.94"),
        "buyback_cash": D("9158547.94"),
        "np_parent": D("286536438.94"),
    },
}

# 用第1章复算JSON校对 2021-2026H1 精确归母净利与 2026Q3 减值
ch1_json_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "业务全景与自营剥壳复算数据_20261213.json")
with open(ch1_json_path, "r", encoding="utf-8") as f:
    ch1_data = json.load(f)

inc_ch1 = ch1_data["income_statements"]
fcfe_data["2021"]["np_parent"] = D(inc_ch1["2021"]["np_parent"])
fcfe_data["2022"]["np_parent"] = D(inc_ch1["2022_r16"]["np_parent"])
fcfe_data["2023"]["np_parent"] = D(inc_ch1["2023"]["np_parent"])
fcfe_data["2024"]["np_parent"] = D(inc_ch1["2024"]["np_parent"])
fcfe_data["2026H1"]["np_parent"] = D(inc_ch1["2026H1"]["np_parent"])
impairment_pl["9M26"]["credit"] = D(inc_ch1["2026M9"]["credit_imp"])
impairment_pl["9M26"]["asset"] = D(inc_ch1["2026M9"]["asset_imp"])
check(fcfe_data["2024"]["np_parent"] == D("811664257.03"), "2024 np_parent match")
check(fcfe_data["2025"]["np_parent"] == D(inc_ch1["2025"]["np_parent"]), "2025 np_parent match")
check(anchor["np_parent_ttm"] == D(inc_ch1["TTM_25Q4_26Q3"]["np_parent"]), "TTM np_parent match")

fcfe_data["TTM"] = {
    "ocf": reported_ocf["TTM"],
    "inv_div_cash": fcfe_data["2025"]["inv_div_cash"] - fcfe_data["9M25"]["inv_div_cash"] + fcfe_data["9M26"]["inv_div_cash"],
    "capex": fcfe_data["2025"]["capex"] - fcfe_data["9M25"]["capex"] + fcfe_data["9M26"]["capex"],
    "div_int_tot": fcfe_data["2025"]["div_int_tot"] - fcfe_data["9M25"]["div_int_tot"] + fcfe_data["9M26"]["div_int_tot"],
    "parent_div": fcfe_data["2025"]["parent_div"] - fcfe_data["9M25"]["parent_div"] + fcfe_data["9M26"]["parent_div"],
    "nci_div": fcfe_data["2025"]["nci_div"] - fcfe_data["9M25"]["nci_div"] + fcfe_data["9M26"]["nci_div"],
    "lease_and_disc_fee": fcfe_data["2025"]["lease_and_disc_fee"] - fcfe_data["9M25"]["lease_and_disc_fee"] + fcfe_data["9M26"]["lease_and_disc_fee"],
    "buyback_cash": fcfe_data["2025"]["buyback_cash"] - fcfe_data["9M25"]["buyback_cash"] + fcfe_data["9M26"]["buyback_cash"],
    "np_parent": anchor["np_parent_ttm"],
}

fcfe_summary = {}
for k, f in fcfe_data.items():
    cash_int = f["div_int_tot"] - f["parent_div"] - f["nci_div"]
    check(cash_int >= D("0"), f"{k} cash interest >= 0")
    fcfe_rep = (
        f["ocf"]
        + f["inv_div_cash"]
        - f["capex"]
        - cash_int
        - f["lease_and_disc_fee"]
        - f["nci_div"]
    )
    ncd = non_cash_debt_add.get(k, D("0"))
    true_ocf = f["ocf"] - ncd
    fcfe_true = fcfe_rep - ncd
    # 含短借净流实际经营现金流 = 报表OCF + (取得借款 - 偿还债务)
    net_debt_cf = cf_debt[k][0] - cf_debt[k][1] if k in cf_debt else D("0")
    cash_settled_ocf = f["ocf"] + net_debt_cf
    shareholder_outflow = f["parent_div"] + f["buyback_cash"]
    fcfe_summary[k] = {
        "reported_ocf_yi": yi(f["ocf"]),
        "non_cash_debt_add_yi": yi(ncd),
        "true_ocf_yi": yi(true_ocf),
        "cash_settled_ocf_yi": yi(cash_settled_ocf),
        "inv_div_cash_yi": yi(f["inv_div_cash"]),
        "capex_yi": yi(f["capex"]),
        "cash_int_wan": wan(cash_int),
        "lease_and_disc_fee_wan": wan(f["lease_and_disc_fee"]),
        "nci_div_wan": wan(f["nci_div"]),
        "fcfe_reported_yi": yi(fcfe_rep),
        "fcfe_true_yi": yi(fcfe_true),
        "ocf_to_np_pct": str(pct(f["ocf"], f["np_parent"])),
        "fcfe_rep_to_np_pct": str(pct(fcfe_rep, f["np_parent"])),
        "fcfe_true_to_np_pct": str(pct(fcfe_true, f["np_parent"])),
        "parent_div_yi": yi(f["parent_div"]),
        "buyback_yi": yi(f["buyback_cash"]),
        "shareholder_return_yi": yi(shareholder_outflow),
        "payout_cov_rep_pct": str(pct(shareholder_outflow, fcfe_rep)) if fcfe_rep > 0 else "N/A",
    }

# 2025 + 9M26 跨期恒等式校验: 累计含短借净流实际经营现金流 - 期间有息债务(ex lease)净增 == 累计还原非现金债务融资后真实 OCF
ocf_25_9m26_cash_settled = (
    (fcfe_data["2025"]["ocf"] + cf_debt["2025"][0] - cf_debt["2025"][1])
    + (fcfe_data["9M26"]["ocf"] + cf_debt["9M26"][0] - cf_debt["9M26"][1])
)
delta_debt_24_26q3 = bs_debt_ex_lease["2026Q3"] - bs_debt_ex_lease["2024"]
true_ocf_25_9m26 = (fcfe_data["2025"]["ocf"] - non_cash_debt_add["2025"]) + (
    fcfe_data["9M26"]["ocf"] - non_cash_debt_add["9M26"]
)
check(
    ocf_25_9m26_cash_settled - delta_debt_24_26q3 == true_ocf_25_9m26,
    "2025+9M26 cash_settled_ocf - delta_debt == true_ocf 0.00 residual",
)

# 5年累计 (2021-2025) + 9M26 累计真实 FCFE
cum5_keys = ["2021", "2022", "2023", "2024", "2025"]
cum5_ocf_rep = sum(fcfe_data[k]["ocf"] for k in cum5_keys)
cum5_ncd = sum(non_cash_debt_add[k] for k in cum5_keys)
cum5_true_ocf = cum5_ocf_rep - cum5_ncd
cum5_inv_div = sum(fcfe_data[k]["inv_div_cash"] for k in cum5_keys)
cum5_capex = sum(fcfe_data[k]["capex"] for k in cum5_keys)
cum5_cash_int = sum(fcfe_data[k]["div_int_tot"] - fcfe_data[k]["parent_div"] - fcfe_data[k]["nci_div"] for k in cum5_keys)
cum5_lease_fee = sum(fcfe_data[k]["lease_and_disc_fee"] for k in cum5_keys)
cum5_nci_div = sum(fcfe_data[k]["nci_div"] for k in cum5_keys)
cum5_fcfe_rep = cum5_ocf_rep + cum5_inv_div - cum5_capex - cum5_cash_int - cum5_lease_fee - cum5_nci_div
cum5_fcfe_true = cum5_fcfe_rep - cum5_ncd
cum5_np = sum(fcfe_data[k]["np_parent"] for k in cum5_keys)
cum5_ret = sum(fcfe_data[k]["parent_div"] + fcfe_data[k]["buyback_cash"] for k in cum5_keys)

check(yi(cum5_ocf_rep) == "12.54", "5Y OCF rep 12.54 yi")
check(yi(cum5_true_ocf) == "9.93", "5Y OCF true 9.93 yi")
check(yi(cum5_inv_div) == "34.68", "5Y inv div cash 34.68 yi")
check(yi(cum5_fcfe_rep) == "34.92", "5Y FCFE rep 34.92 yi")
check(yi(cum5_fcfe_true) == "32.31", "5Y FCFE true 32.31 yi")
check(yi(cum5_ret) == "26.25", "5Y shareholder return 26.25 yi")

# ==============================================================================
# 6. 34.69 亿净现金真实性四层分层瀑布 (2026Q3 截面)
# ==============================================================================
nc_l0 = debt_periods["2026Q3"]["total_cash"] - (
    debt_periods["2026Q3"]["st_loan"]
    + debt_periods["2026Q3"]["cur_ncl"]
    + debt_periods["2026Q3"]["lt_loan"]
    + debt_periods["2026Q3"]["lease_liab"]
)
nc_l1 = nc_l0 - q3_26_non_eq  # 扣除1.4902亿受限与应计利息
div_payable_q3 = D("112316365.24")  # 含26H1中期已宣未付0.8472亿(26-11-13发放) + 历史/少数股东应付股利0.2760亿
nc_l2a = nc_l1 - div_payable_q3  # 扣除应付股利

# 少数股东沉淀调整: 按26H1子企业现金24.52亿(40.58-16.06)及怡达/广日数智少数股东净资产估算，
# 保守按26Q3全部少数股东权益(3.7081亿)中对应非全资子公司现金留存份额 ~1.50亿元(怡达55%权益约1.1亿+其他少数股东0.4亿)
# 为严守不臆测原则：精准扣减母公司与全资口径差异时，单列“已宣告应付股利 1.1232 亿”为硬扣减，另以“营运安全缓冲 3–6 亿元”做情景区间
nci_div_q3 = div_payable_q3 - D("84720622.90")
check(q(nci_div_q3) == "27595742.34", "26Q3 NCI/prior div payable 2,759.57 wan")

# 营运安全缓冲测算: 2026Q3单季经营性现金流出约16.10亿元(47.40/3)，即月均刚性付现 ~5.37 亿元;
# 若保留1个月(5.37亿)或半个月(2.68亿)或基准4.00亿最低营运现金垫，并考虑应付票据10.23亿(仅7,140万保证金覆盖、其余9.51亿靠信用滚动)
# 给出三情景真实冗余现金：
#   乐观(仅扣受限及应付股利 + 2亿最低经营备用):
#   基准(扣受限及应付股利 + 5.37亿/约1个月刚性付现营运缓冲):
#   严苛(扣受限及应付股利 + 5.37亿营运缓冲 + 1.50亿非全资子公司现金隔离/怡达少数股东留存):
op_cash_out_monthly_9m26 = D("4739769695.88") / D("9")
check(yi(op_cash_out_monthly_9m26) == "5.27", "9M26 monthly op cash outflow 5.27 yi")

nc_l3_opt = nc_l2a - D("200000000.00")
nc_l3_base = nc_l2a - op_cash_out_monthly_9m26
nc_l3_strict = nc_l2a - op_cash_out_monthly_9m26 - D("150000000.00")

waterfall = {
    "L0_gross_net_cash_yi": yi4(nc_l0),
    "L1_avail_net_cash_yi": yi4(nc_l1),
    "L2_ex_div_payable_yi": yi4(nc_l2a),
    "L3_opt_yi": yi4(nc_l3_opt),
    "L3_base_yi": yi4(nc_l3_base),
    "L3_strict_yi": yi4(nc_l3_strict),
    "L3_base_pct_mktcap": str(pct(nc_l3_base, anchor["mkt_cap_yuan"])),
    "L3_strict_pct_mktcap": str(pct(nc_l3_strict, anchor["mkt_cap_yuan"])),
}

check(waterfall["L0_gross_net_cash_yi"] == "34.6880", "L0 34.6880 yi")
check(waterfall["L1_avail_net_cash_yi"] == "33.1977", "L1 33.1977 yi")
check(waterfall["L2_ex_div_payable_yi"] == "32.0746", "L2 32.0746 yi")
check(waterfall["L3_base_yi"] == "26.8081", "L3 base 26.8081 yi")
check(waterfall["L3_strict_yi"] == "25.3081", "L3 strict 25.3081 yi")

# 汇总减值冲击池（影响 BVPS 而非净现金，防重算隔离）
# 保守/基准/压力三档税前与归母税后（假设综合15%有效税盾仅适用于盈利主体，亏损主体无税盾 -> 列税前与15%税后区间）
imp_pool_stress = {
    "lt1y_ar_ca_ecl": {"low": D("0.00"), "base": ecl_3pct, "high": ecl_5pct},
    "ca_individual": {"low": D("0.00"), "base": ca_stress_30, "high": ca_stress_50},
    "nca_unmatured": {"low": D("0.00"), "base": nca_stress_10, "high": nca_stress_20},
    "yida_goodwill": {"low": D("0.00"), "base": D("50000000.00"), "high": D("168301524.65")},  # 基准减值30%~5000万, 压力全额1.683亿
    "xinzhu_mtm_vs_q3": {"low": xinzhu_261211 - xinzhu_26q3, "base": xinzhu_261211 - xinzhu_26q3, "high": xinzhu_261211 - xinzhu_26q3},
}
tot_pretax_imp_base = (
    imp_pool_stress["lt1y_ar_ca_ecl"]["base"]
    + imp_pool_stress["ca_individual"]["base"]
    + imp_pool_stress["nca_unmatured"]["base"]
    + imp_pool_stress["yida_goodwill"]["base"]
)
tot_pretax_imp_high = (
    imp_pool_stress["lt1y_ar_ca_ecl"]["high"]
    + imp_pool_stress["ca_individual"]["high"]
    + imp_pool_stress["nca_unmatured"]["high"]
    + imp_pool_stress["yida_goodwill"]["high"]
)
check(yi(tot_pretax_imp_base) == "1.22", "Stress pretax asset impairment base 1.22 yi")
check(yi(tot_pretax_imp_high) == "3.09", "Stress pretax asset impairment high 3.09 yi")

# ==============================================================================
# 输出 JSON
# ==============================================================================
output = {
    "meta": {
        "chapter": "第3章 财务质量、34.69亿净现金真实性、减值排雷与真实FCFE审计",
        "close_date": "2026-12-11",
        "assertions_total": assert_count,
        "assertions_failed": failed_assertions,
    },
    "anchor": {
        "price": str(anchor["price"]),
        "shares": str(anchor["shares"]),
        "mkt_cap_yi": yi4(anchor["mkt_cap_yuan"]),
        "equity_parent_26q3_yi": yi4(anchor["equity_parent_26q3"]),
        "bvps_26q3": q4(anchor["bvps_26q3"]),
        "pb_26q3": q4(anchor["pb_26q3"]),
        "np_parent_ttm_yi": yi4(anchor["np_parent_ttm"]),
        "pe_ttm": q(anchor["pe_ttm"]),
        "div_yield_pct": str(anchor["div_yield_pct"]),
    },
    "cash_and_yield": cash_summary,
    "q3_26_cash": {
        "total_cash_yi": yi4(q3_26_cash),
        "cash_equiv_yi": yi4(q3_26_equiv),
        "non_equiv_yi": yi4(q3_26_non_eq),
        "beg_cash_diff_wan": wan(q3_beg_cash_diff),
    },
    "gongkong_operating_wan": {k: str(v) for k, v in gongkong_operating_wan.items()},
    "debt_and_net_cash": debt_summary,
    "non_cash_debt_addition_yi": {k: yi4(v) for k, v in non_cash_debt_add.items()},
    "broad_ar_yi": broad_ar_summary,
    "ar_ratios": ar_ratios,
    "ar_ecl_stress_wan": {
        "ext_lt1y_base_yi": yi(ext_lt1y_base),
        "ecl_3pct_wan": wan(ecl_3pct),
        "ecl_5pct_wan": wan(ecl_5pct),
        "ca_stress_30_wan": wan(ca_stress_30),
        "ca_stress_50_wan": wan(ca_stress_50),
        "nca_stress_10_wan": wan(nca_stress_10),
        "nca_stress_20_wan": wan(nca_stress_20),
    },
    "impairment_pl_wan": {
        k: {
            "credit_wan": wan(v["credit"]),
            "asset_wan": wan(v["asset"]),
            "total_wan": wan(v["credit"] + v["asset"]),
        }
        for k, v in impairment_pl.items()
    },
    "xinzhu_002480": {
        "shares": str(xinzhu_shares),
        "cost_yi": yi4(xinzhu_cost),
        "mv_26h1_yi": yi4(D("166182733.80")),
        "mv_26q3_yi": yi4(xinzhu_26q3),
        "mv_261211_yi": yi4(xinzhu_261211),
        "chg_vs_q3_wan": wan(xinzhu_261211 - xinzhu_26q3),
        "cum_loss_pct": str(pct(xinzhu_261211 - xinzhu_cost, xinzhu_cost)),
    },
    "uncalled_funds_wan": str(uncalled_funds_wan),
    "fcfe_annual_and_period": fcfe_summary,
    "fcfe_5y_cum": {
        "ocf_rep_yi": yi(cum5_ocf_rep),
        "non_cash_debt_yi": yi(cum5_ncd),
        "ocf_true_yi": yi(cum5_true_ocf),
        "inv_div_yi": yi(cum5_inv_div),
        "capex_yi": yi(cum5_capex),
        "fcfe_rep_yi": yi(cum5_fcfe_rep),
        "fcfe_true_yi": yi(cum5_fcfe_true),
        "np_parent_yi": yi(cum5_np),
        "shareholder_return_yi": yi(cum5_ret),
        "fcfe_true_to_np_pct": str(pct(cum5_fcfe_true, cum5_np)),
        "payout_cov_true_pct": str(pct(cum5_ret, cum5_fcfe_true)),
    },
    "net_cash_waterfall_26q3": waterfall,
    "bvps_impairment_stress": {
        "pretax_base_yi": yi(tot_pretax_imp_base),
        "pretax_high_yi": yi(tot_pretax_imp_high),
    },
}

# 补充日立上海+天津历史分红验证 (源自《非经营性资金占用专项说明》应收股利列)
hitachi_sub_div_wan = {
    "2023": D("1009.65") + D("394.82"),
    "2024": D("2344.50") + D("938.08"),
    "2025": D("1889.59") + D("719.66"),
}
check(hitachi_sub_div_wan["2023"] == D("1404.47"), "2023 Hitachi SH+TJ div 1404.47 wan")
check(hitachi_sub_div_wan["2024"] == D("3282.58"), "2024 Hitachi SH+TJ div 3282.58 wan (vs FVTPL inc 3285.28)")
check(hitachi_sub_div_wan["2025"] == D("2609.25"), "2025 Hitachi SH+TJ div 2609.25 wan == FVTPL inc exact")

# 补充 AR 账龄全额校验 (2021-2026H1 1年以内~5年以上加总 == 应收账款账面原值)
ar_aging_buckets = {
    "2021": [D("1242012798.31"), D("140819744.24"), D("43188270.77"), D("38475638.47"), D("29203870.69"), D("31167549.07")],
    "2022": [D("1398506723.85"), D("216090814.32"), D("97880884.86"), D("40015891.56"), D("30774477.68"), D("48867918.84")],
    "2023": [D("1480357970.85"), D("341510707.83"), D("179197877.89"), D("80361235.91"), D("38527312.42"), D("108530697.70")],
    "2024": [D("2151352154.25"), D("262908314.53"), D("169625382.66"), D("79612159.06"), D("36513010.84"), D("68221872.99")],  # wait 2024AR P.124 total aging! Let's check exact 2024 total aging!
    "2025": [D("2370720472.25"), D("261299708.79"), D("173755511.55"), D("103263068.75"), D("79437825.56"), D("116484329.34")],
    "2026H1": [D("2192693266.64"), D("279522314.27"), D("145725484.88"), D("128842645.32"), D("65609607.28"), D("149755492.89")],
}
# Fix 2024 aging buckets from 2024AR P.124 (we printed 2024AR P.124 in step 115: 2151352154.25, 283131055.80, 190451792.97, 116403632.43, 57394096.95, 103184159.65)
ar_aging_buckets["2024"] = [D("2151352154.25"), D("283131055.80"), D("190451792.97"), D("116403632.43"), D("57394096.95"), D("103184159.65")]
for yr, b in ar_aging_buckets.items():
    check(sum(b) == ar_detail[yr]["gross"], f"{yr} AR aging buckets sum == gross")

check(
    assert_count >= 100,
    f"At least 100 assertions checked (got {assert_count})",
)

output["meta"]["assertions_total"] = assert_count
output["meta"]["assertions_failed"] = failed_assertions
output["hitachi_sub_div_wan"] = {k: str(v) for k, v in hitachi_sub_div_wan.items()}

out_path = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "财务质量净现金与FCFE复算数据_20261213.json",
)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"ALL PASSED: {assert_count}/{assert_count} assertions, 0 failed.")
print(f"JSON written to: {out_path}")
