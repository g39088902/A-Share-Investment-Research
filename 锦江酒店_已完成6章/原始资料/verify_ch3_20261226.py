# -*- coding: utf-8 -*-
"""
锦江酒店（600754.SH / 900934.SH）第三章全口径复算与勾稽脚本
主题：资产负债表排雷 —— 112 亿商誉、22 亿闲置募资、98.6 亿欧元担保与 True FCFE
精度标准：28 位 Decimal 精确计算，0 容忍核验（金额单位除另有注明外为人民币元）
依赖：纯 Python 标准库
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "锦江酒店_第三章资产负债表排雷商誉募资担保与TrueFCFE复算_20261226.json"


def r(val, places=2):
    q = D("1") if places == 0 else D("1." + "0" * places)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, places=2):
    return float(r(val, places))


def pct(num, den):
    return (num / den) * D("100")


checks_passed = []
checks_failed = []


def check_eq(name, calc, reported, tol=D("0.02")):
    diff = abs(calc - reported)
    ok = diff <= tol
    rec = {
        "check": name,
        "calc": str(r(calc, 6)),
        "reported": str(r(reported, 6)),
        "diff": str(diff),
        "tol": str(tol),
        "ok": ok,
    }
    if ok:
        checks_passed.append(rec)
    else:
        checks_failed.append(rec)
    return ok


def check_true(name, cond, detail=""):
    rec = {"check": name, "ok": bool(cond), "detail": detail}
    if cond:
        checks_passed.append(rec)
    else:
        checks_failed.append(rec)
    return bool(cond)


# ==============================================================================
# 0. 冻结基准日（2026-12-25）与全市场口径锚
# ==============================================================================
A_PRICE = D("22.18")
B_PRICE_USD = D("1.534")
USD_CNY = D("6.7004")
EUR_CNY = D("7.1619")
EUR_CNY_24YE = D("7.5257")
EUR_CNY_25YE = D("8.2355")
EUR_CNY_26H1 = D("7.7671")
EUR_CNY_26Q3 = D("7.6215")
B_PRICE_CNY = B_PRICE_USD * USD_CNY

TOTAL_SHARES = D("1064078462")
A_SHARES = D("908078462")
B_SHARES = D("156000000")

MCAP_FULL_A = TOTAL_SHARES * A_PRICE
MCAP_BLENDED = A_SHARES * A_PRICE + B_SHARES * B_PRICE_CNY
MCAP_FULL_B = TOTAL_SHARES * B_PRICE_CNY
MCAP_FULL_B_USD = TOTAL_SHARES * B_PRICE_USD

EQ_ATTR_26Q3 = D("15791136216.88")
BVPS_26Q3 = EQ_ATTR_26Q3 / TOTAL_SHARES
TTM_26Q3_ATTR = D("1234560941.10")
TTM_26Q3_DED = D("1187507436.82")
DIV_2025_TOTAL = D("543812206.44")

check_eq("冻结_B股折人民币(元)", B_PRICE_CNY, D("10.278414"), D("0.0001"))
check_eq("冻结_A股对B股溢价(%)", pct(A_PRICE - B_PRICE_CNY, B_PRICE_CNY), D("115.79"), D("0.01"))
check_eq("冻结_全A市值(亿元)", MCAP_FULL_A / D("1e8"), D("236.01"), D("0.01"))
check_eq("冻结_混合市值(亿元)", MCAP_BLENDED / D("1e8"), D("217.45"), D("0.01"))
check_eq("冻结_全B市值(亿元)", MCAP_FULL_B / D("1e8"), D("109.37"), D("0.01"))
check_eq("冻结_26Q3_BVPS(元)", BVPS_26Q3, D("14.84"), D("0.01"))

# ==============================================================================
# 1. 资产负债表排雷：伪风险清场、负有形净资产与四大隐蔽暗雷
# ==============================================================================
BS_CORE = {
    "24YE": {
        "assets": D("46109968568.56"), "liab": D("30427462145.03"),
        "attr_eq": D("15408558388.80"), "mi": D("273948034.73"),
        "goodwill": D("11440004325.45"), "intang": D("6798908890.93"),
        "ret_earn": D("3318596808.44"),
    },
    "25YE": {
        "assets": D("45904903702.48"), "liab": D("29629765994.48"),
        "attr_eq": D("16004528290.21"), "mi": D("270609417.79"),
        "goodwill": D("11643527119.50"), "intang": D("7060091881.23"),
        "ret_earn": D("3838187893.37"),
    },
    "26H1": {
        "assets": D("45040355849.20"), "liab": D("28838014811.76"),
        "attr_eq": D("15971879570.63"), "mi": D("230461466.81"),
        "goodwill": D("11355749990.70"), "intang": D("6869893465.18"),
        "ret_earn": D("3839466240.95"),
    },
    "26Q3": {
        "assets": D("45620738841.24"), "liab": D("29712816195.90"),
        "attr_eq": D("15791136216.88"), "mi": D("116786428.46"),
        "goodwill": D("11246363416.81"), "intang": D("6776552475.34"),
        "ret_earn": D("4349536436.15"),
    },
}

tangible_eq_series = {}
for k, v in BS_CORE.items():
    check_eq(f"{k}_总资产=负债+权益", v["liab"] + v["attr_eq"] + v["mi"], v["assets"])
    gw_int = v["goodwill"] + v["intang"]
    tang = v["attr_eq"] - gw_int
    tangible_eq_series[k] = {
        "gw_plus_intang_b": rf(gw_int / D("1e8"), 2),
        "gw_plus_intang_pct_eq": rf(pct(gw_int, v["attr_eq"]), 2),
        "tangible_attr_eq_b": rf(tang / D("1e8"), 2),
    }

check_eq("24YE_有形归母净资产(亿元)", (BS_CORE["24YE"]["attr_eq"] - BS_CORE["24YE"]["goodwill"] - BS_CORE["24YE"]["intang"]) / D("1e8"), D("-28.30"), D("0.01"))
check_eq("25YE_有形归母净资产(亿元)", (BS_CORE["25YE"]["attr_eq"] - BS_CORE["25YE"]["goodwill"] - BS_CORE["25YE"]["intang"]) / D("1e8"), D("-26.99"), D("0.01"))
check_eq("26H1_有形归母净资产(亿元)", (BS_CORE["26H1"]["attr_eq"] - BS_CORE["26H1"]["goodwill"] - BS_CORE["26H1"]["intang"]) / D("1e8"), D("-22.54"), D("0.01"))
check_eq("26Q3_有形归母净资产(亿元)", (BS_CORE["26Q3"]["attr_eq"] - BS_CORE["26Q3"]["goodwill"] - BS_CORE["26Q3"]["intang"]) / D("1e8"), D("-22.32"), D("0.01"))
check_eq("26Q3_商誉无形占归母净资产(%)", pct(BS_CORE["26Q3"]["goodwill"] + BS_CORE["26Q3"]["intang"], BS_CORE["26Q3"]["attr_eq"]), D("114.13"), D("0.01"))

# 受限资产与诉讼冻结货币资金（附注31）
RESTR_24YE = D("19837409.17")
LIT_FROZEN_24YE = D("11713643.61")
RESTR_25YE = D("45499081.59")
LIT_FROZEN_25YE = D("45068875.32")
RESTR_26H1 = D("48786218.33")
LIT_FROZEN_26H1 = D("48455995.49")
check_eq("25YE受限资产分项加总", LIT_FROZEN_25YE + D("200000.00") + D("230206.27"), RESTR_25YE)
check_eq("26H1受限资产分项加总", LIT_FROZEN_26H1 + D("200000.00") + D("130222.84"), RESTR_26H1)
check_eq("诉讼冻结资金_24YE至26H1增幅(%)", pct(LIT_FROZEN_26H1 - LIT_FROZEN_24YE, LIT_FROZEN_24YE), D("313.67"), D("0.02"))
check_eq("24-25募资专户遭法院划扣合计(万元)", D("3.42") + D("1.27") + D("22.91"), D("27.60"), D("0.01"))

# 隐蔽非金融负债：Sarovar/HP 看跌期权、养老金、预计负债、资产置换税金
PUT_SAROVAR_25 = D("157956876.82")
PUT_HP_25 = D("8745021.33")
PUT_TOTAL_25 = PUT_SAROVAR_25 + PUT_HP_25
PUT_SAROVAR_26H1 = D("143955418.97")
PUT_HP_26H1 = D("9068003.04")
PUT_TOTAL_26H1 = PUT_SAROVAR_26H1 + PUT_HP_26H1
check_eq("25YE_欧印少数股看跌期权重分类至其他应付款", PUT_TOTAL_25, D("166701898.15"))
check_eq("26H1_欧印少数股看跌期权重分类至其他应付款", PUT_TOTAL_26H1, D("153023422.01"))

PENSION_26H1 = D("72825180.72")
PROVISION_26Q3 = D("108247211.33")
RESTRUCT_TAX_26H1 = D("58623449.29")

# DTA 可抵扣亏损风险与未确认到期亏损（附注29）
DTA_GROSS_26H1 = D("3217434101.50")
DTA_NET_26H1 = D("1437186843.50")
DTA_LOSS_26H1 = D("1316780966.31")
TAX_LOSS_BASE_24 = D("4797810956.37")
TAX_LOSS_BASE_25 = D("5057083495.68")
TAX_LOSS_BASE_26H1 = D("5148235391.91")
check_eq("26H1_已确认可抵扣亏损DTA占净列示DTA(%)", pct(DTA_LOSS_26H1, DTA_NET_26H1), D("91.62"), D("0.01"))

UNREC_LOSS_EXPIRY_26H1 = {
    "2026": D("123928513.30"),
    "2027": D("409133868.88"),
    "2028": D("592436195.36"),
    "2029": D("474776438.45"),
    "2030": D("238295468.01"),
    "2031+": D("346296756.36"),
}
check_eq("26H1_未确认DTA可抵扣亏损到期分项加总", sum(UNREC_LOSS_EXPIRY_26H1.values()), D("2184867240.36"))
check_eq("26H1_可抵扣亏损DTA隐含平均税率(%)", pct(DTA_LOSS_26H1, TAX_LOSS_BASE_26H1), D("25.58"), D("0.01"))

# ==============================================================================
# 2. 112 亿商誉 + 61 亿品牌深度审计、GDL 参数破案与「孰低」分红红线
# ==============================================================================
GW_NET_25YE = {
    "Keystone": D("5766874767.03"),
    "GDL": D("4779629423.94"),
    "维也纳&百岁村": D("668816710.56"),
    "上海齐程": D("428206217.97"),
}
GW_GROSS_25YE_EX_IMPAIRED = sum(GW_NET_25YE.values())
GW_IMPAIRED_FULL = D("40171417.85") + D("3740756.59")  # 金广快捷 + 都之华
check_eq("25YE_全额减值商誉加总", GW_IMPAIRED_FULL, D("43912174.44"))
check_eq("25YE_合并商誉净值勾稽", GW_GROSS_25YE_EX_IMPAIRED, BS_CORE["25YE"]["goodwill"])
check_eq("25YE_商誉原值勾稽", GW_GROSS_25YE_EX_IMPAIRED + GW_IMPAIRED_FULL, D("11687439293.94"))
check_eq("25YE_Keystone占商誉净值(%)", pct(GW_NET_25YE["Keystone"], BS_CORE["25YE"]["goodwill"]), D("49.53"), D("0.01"))
check_eq("25YE_GDL占商誉净值(%)", pct(GW_NET_25YE["GDL"], BS_CORE["25YE"]["goodwill"]), D("41.05"), D("0.01"))

# 26H1 GDL商誉变动：期初47.80 - 汇率-2.70 - 处置9店0.1822 = 44.92亿
GDL_GW_26H1 = D("4779629423.94") - D("269552608.00") - D("18224520.80")
check_eq("26H1_GDL商誉期末余额勾稽", GDL_GW_26H1, D("4491852295.14"))
check_eq("26H1_合并商誉净值勾稽",
         GW_NET_25YE["Keystone"] + GDL_GW_26H1 + GW_NET_25YE["维也纳&百岁村"] + GW_NET_25YE["上海齐程"],
         BS_CORE["26H1"]["goodwill"])

# 商标及品牌（使用寿命不确定，不摊销）
BRAND_24YE = {"GDL": D("2335406205.67"), "Keystone": D("2965600000.00"), "维也纳": D("758100000.00")}
BRAND_25YE = {"GDL": D("2538535935.59"), "Keystone": D("2965600000.00"), "维也纳": D("758100000.00")}
check_eq("24YE_不确定寿命品牌加总", sum(BRAND_24YE.values()), D("6059106205.67"))
check_eq("25YE_不确定寿命品牌加总", sum(BRAND_25YE.values()), D("6262235935.59"))
BRAND_26H1_TOT = D("6115950240.67")
BRAND_26H1_GDL_EST = BRAND_26H1_TOT - BRAND_25YE["Keystone"] - BRAND_25YE["维也纳"]
check_eq("26H1_GDL品牌余额倒算(亿元)", BRAND_26H1_GDL_EST / D("1e8"), D("23.92"), D("0.01"))

# 四大商誉资产组 24YE vs 25YE 减值测试对比
CGU_DATA = {
    "GDL": {
        "24": {"carrying": D("9828231720.20"), "rec": D("12000858256.89"), "cagr": D("3.67"), "g": D("1.65")},
        "25": {"carrying": D("11226313455.44"), "rec": D("12378780050.00"), "cagr": D("4.54"), "g": D("2.00")},
    },
    "Keystone": {
        "24": {"carrying": D("11070455177.19"), "rec": D("14103000000.00"), "cagr": D("6.31"), "g": D("2.00")},
        "25": {"carrying": D("10706066704.41"), "rec": D("14720000000.00"), "cagr": D("4.68"), "g": D("2.00")},
    },
    "维也纳&百岁村": {
        "24": {"carrying": D("3359084531.32"), "rec": D("4888000000.00"), "cagr": D("0.01"), "g": D("2.00")},
        "25": {"carrying": D("3038940198.34"), "rec": D("5000000000.00"), "cagr": D("0.04"), "g": D("2.00")},
    },
    "上海齐程": {
        "24": {"carrying": D("444705982.76"), "rec": D("1377000000.00"), "cagr": D("3.66"), "g": D("0.00")},
        "25": {"carrying": D("434594127.01"), "rec": D("1419000000.00"), "cagr": D("1.43"), "g": D("0.00")},
    },
}

check_eq("24YE_四大CGU账面价值加总", sum(CGU_DATA[k]["24"]["carrying"] for k in CGU_DATA), D("24702477411.47"))
check_eq("24YE_四大CGU可收回金额加总", sum(CGU_DATA[k]["24"]["rec"] for k in CGU_DATA), D("32368858256.89"))
check_eq("25YE_四大CGU账面价值加总", sum(CGU_DATA[k]["25"]["carrying"] for k in CGU_DATA), D("25405914485.20"))
check_eq("25YE_四大CGU可收回金额加总", sum(CGU_DATA[k]["25"]["rec"] for k in CGU_DATA), D("33517780050.00"))

cgu_summary = {}
for k, yr_d in CGU_DATA.items():
    hr24 = yr_d["24"]["rec"] - yr_d["24"]["carrying"]
    hr25 = yr_d["25"]["rec"] - yr_d["25"]["carrying"]
    cgu_summary[k] = {
        "24YE_carrying_b": rf(yr_d["24"]["carrying"] / D("1e8"), 2),
        "24YE_rec_b": rf(yr_d["24"]["rec"] / D("1e8"), 2),
        "24YE_headroom_b": rf(hr24 / D("1e8"), 2),
        "24YE_headroom_pct": rf(pct(hr24, yr_d["24"]["carrying"]), 2),
        "25YE_carrying_b": rf(yr_d["25"]["carrying"] / D("1e8"), 2),
        "25YE_rec_b": rf(yr_d["25"]["rec"] / D("1e8"), 2),
        "25YE_headroom_b": rf(hr25 / D("1e8"), 2),
        "25YE_headroom_pct": rf(pct(hr25, yr_d["25"]["carrying"]), 2),
    }

GDL_C25 = CGU_DATA["GDL"]["25"]["carrying"]
GDL_R25 = CGU_DATA["GDL"]["25"]["rec"]
GDL_HR25 = GDL_R25 - GDL_C25
check_eq("GDL_24YE安全垫(亿元)", (CGU_DATA["GDL"]["24"]["rec"] - CGU_DATA["GDL"]["24"]["carrying"]) / D("1e8"), D("21.73"), D("0.01"))
check_eq("GDL_25YE安全垫(亿元)", GDL_HR25 / D("1e8"), D("11.52"), D("0.01"))
check_eq("GDL_25YE安全垫比例(%)", pct(GDL_HR25, GDL_C25), D("10.27"), D("0.01"))
check_eq("GDL_25YE欧元安全垫(亿欧@8.2355)", (GDL_HR25 / EUR_CNY_25YE) / D("1e8"), D("1.40"), D("0.01"))
check_eq("GDL_25YE商誉加品牌合计(亿元)", (GW_NET_25YE["GDL"] + BRAND_25YE["GDL"]) / D("1e8"), D("73.18"), D("0.01"))

# 两阶段 DCF 参数回退与 4x4 击穿矩阵
def pv_index(cagr, g, wacc):
    pv = D("0")
    cf = D("1")
    for t in range(1, 6):
        cf = cf * (D("1") + cagr)
        pv += cf / ((D("1") + wacc) ** t)
    tv = cf * (D("1") + g) / (wacc - g)
    pv += tv / ((D("1") + wacc) ** 5)
    return pv

rollback_tests = []
for w_anchor in [D("0.085"), D("0.095"), D("0.105")]:
    idx_25 = pv_index(D("0.0454"), D("0.0200"), w_anchor)
    idx_24 = pv_index(D("0.0367"), D("0.0165"), w_anchor)
    rec_rb = GDL_R25 * (idx_24 / idx_25)
    drop_amt = GDL_R25 - rec_rb
    rem_hr = rec_rb - GDL_C25
    # Test +100bps WACC alone
    idx_w100 = pv_index(D("0.0454"), D("0.0200"), w_anchor + D("0.010"))
    rec_w100 = GDL_R25 * (idx_w100 / idx_25)
    imp_w100 = max(D("0"), GDL_C25 - rec_w100)
    rollback_tests.append({
        "wacc_anchor_pct": rf(w_anchor * D("100"), 1),
        "pv_drop_pct": rf((idx_24 / idx_25 - D("1")) * D("100"), 2),
        "pv_drop_b": rf(drop_amt / D("1e8"), 2),
        "headroom_eaten_pct": rf(pct(drop_amt, GDL_HR25), 1),
        "remaining_headroom_b": rf(rem_hr / D("1e8"), 2),
        "wacc_plus100bps_impairment_b": rf(imp_w100 / D("1e8"), 2),
    })

check_true("三大WACC锚下参数回退均吞噬68%-82%安全垫",
           all(D("68") <= D(str(x["headroom_eaten_pct"])) <= D("82") for x in rollback_tests))
check_true("三大WACC锚下+100bps均直接击穿11.52亿安全垫",
           all(x["wacc_plus100bps_impairment_b"] > 1.5 for x in rollback_tests))

# 基准 WACC = 9.5% 4x4 击穿矩阵
WACC_BASE = D("0.095")
IDX_BASE_25 = pv_index(D("0.0454"), D("0.0200"), WACC_BASE)
DWACC_GRID = [D("0.000"), D("0.005"), D("0.010"), D("0.015")]
CF_SHOCK_GRID = [D("0.00"), D("-0.10"), D("-0.20"), D("-0.30")]

gdl_4x4_matrix = []
for dw in DWACC_GRID:
    row = {"delta_wacc_bps": int(dw * D("10000")), "cells": []}
    idx_w = pv_index(D("0.0454"), D("0.0200"), WACC_BASE + dw)
    for cs in CF_SHOCK_GRID:
        rec_sc = GDL_R25 * (idx_w / IDX_BASE_25) * (D("1") + cs)
        gap = rec_sc - GDL_C25
        imp = max(D("0"), -gap)
        row["cells"].append({
            "cf_shock_pct": int(cs * D("100")),
            "rec_b": rf(rec_sc / D("1e8"), 2),
            "headroom_or_deficit_b": rf(gap / D("1e8"), 2),
            "impairment_b": rf(imp / D("1e8"), 2),
        })
    gdl_4x4_matrix.append(row)

# 汇率中性验证（7.1619 vs 8.2355）
GDL_HR_EUR = GDL_HR25 / EUR_CNY_25YE
GDL_HR_AT_SPOT = GDL_HR_EUR * EUR_CNY
check_eq("GDL_25YE安全垫折算现汇7.1619(亿元)", GDL_HR_AT_SPOT / D("1e8"), D("10.02"), D("0.01"))
check_eq("GDL_25YE人民币安全垫汇率缩水幅度(%)", pct(EUR_CNY - EUR_CNY_25YE, EUR_CNY_25YE), D("-13.04"), D("0.01"))

# 合并 vs 母公司未分配利润「孰低原则」红线
PARENT_RET_EARN_25 = D("4965296954.05")
PARENT_RET_EARN_26H1 = D("5143737460.91")
PARENT_JINLU_INV = D("2700000000.00")
CONSOL_RET_EARN_26H1 = BS_CORE["26H1"]["ret_earn"]
CONSOL_RET_EARN_26Q3 = BS_CORE["26Q3"]["ret_earn"]
check_true("合并未分配利润低于母公司(孰低原则紧约束端)",
           CONSOL_RET_EARN_26H1 < PARENT_RET_EARN_26H1,
           f"26H1合并{rf(CONSOL_RET_EARN_26H1/D('1e8'))}亿 < 母公司{rf(PARENT_RET_EARN_26H1/D('1e8'))}亿")

# ==============================================================================
# 3. 现金三层剥壳、母公司空壳化穿帮、财务公司集中度与双重负利差
# ==============================================================================
CASH_26H1 = D("8592327007.65")
TD_NONCUR_26H1 = D("93062455.56")
TD_1Y_NONCUR_26H1 = D("86761425.99")
BROAD_CASH_26H1 = CASH_26H1 + TD_NONCUR_26H1 + TD_1Y_NONCUR_26H1

IPO_UNSPENT_26H1 = D("2213827700.00")   # 221,382.77 万元
IPO_TD_26H1 = D("1700000000.00")
IPO_ACCT_26H1 = D("513827700.00")
check_eq("26H1_定增闲置专款=定存+专户", IPO_TD_26H1 + IPO_ACCT_26H1, IPO_UNSPENT_26H1)

FREE_CASH_L1_26H1 = CASH_26H1 - IPO_UNSPENT_26H1 - RESTR_26H1  # 自由经营现金
OTHER_PAY_COLL_26H1 = D("1909856343.46")  # 代收款
OTHER_PAY_DEP_26H1 = D("930780537.24")    # 定金和押金
FREE_CASH_L2_26H1 = FREE_CASH_L1_26H1 - OTHER_PAY_COLL_26H1
FREE_CASH_L3_26H1 = FREE_CASH_L2_26H1 - OTHER_PAY_DEP_26H1

check_eq("26H1_广义含非流动存款(亿元)", BROAD_CASH_26H1 / D("1e8"), D("87.72"), D("0.01"))
check_eq("26H1_一层剥壳自由经营现金(亿元)", FREE_CASH_L1_26H1 / D("1e8"), D("63.30"), D("0.01"))
check_eq("26H1_二层剥壳剔代收款后(亿元)", FREE_CASH_L2_26H1 / D("1e8"), D("44.20"), D("0.01"))
check_eq("26H1_三层剥壳剔代收押金后(亿元)", FREE_CASH_L3_26H1 / D("1e8"), D("34.89"), D("0.01"))

# 2021 定增资金使用与加权存款利率
IPO_NET_2021 = D("4978545167.30")
IPO_ADJ_RENO = D("2301345200.00")
IPO_CUM_RENO_26H1 = D("432648500.00")
check_eq("26H1_酒店装修升级募投进度(%)", pct(IPO_CUM_RENO_26H1, IPO_ADJ_RENO), D("18.80"), D("0.01"))
IPO_WEIGHTED_RATE = (
    D("20000") * D("1.00") + D("30000") * D("0.80") + D("80000") * D("1.30")
    + D("20000") * D("1.20") + D("20000") * D("1.00")
) / D("170000")
check_eq("26H1_17亿定增定存加权收益率(%)", IPO_WEIGHTED_RATE, D("1.13"), D("0.01"))

# 母公司现金空壳化与 29.01 亿子公司抽血资金池（26H1）
P_CASH_25YE = D("2860081026.80")
P_CASH_26H1 = D("2223260048.54")
P_IPO_ACCT_26H1 = D("209549300") + D("8089800") + D("54100") + D("54000")
P_IPO_FROZEN_26H1 = IPO_TD_26H1 + P_IPO_ACCT_26H1
P_FREE_CASH_26H1 = P_CASH_26H1 - P_IPO_FROZEN_26H1
P_FINCO_26H1 = D("172946585.78")
P_EXT_FREE_26H1 = P_FREE_CASH_26H1 - P_FINCO_26H1

check_eq("26H1_母公司名下定增冻款(亿元)", P_IPO_FROZEN_26H1 / D("1e8"), D("19.18"), D("0.01"))
check_eq("26H1_母公司名下定增冻款占母公司现金(%)", pct(P_IPO_FROZEN_26H1, P_CASH_26H1), D("86.26"), D("0.01"))
check_eq("26H1_母公司真实自由现金(亿元)", P_FREE_CASH_26H1 / D("1e8"), D("3.06"), D("0.01"))
check_eq("26H1_母公司外部商业银行自由现金(亿元)", P_EXT_FREE_26H1 / D("1e8"), D("1.33"), D("0.01"))

# 25YE 母公司自由现金（19亿定存 + 1.01251亿专户）
P_IPO_FROZEN_25YE = D("1900000000") + D("84641300") + D("16501700") + D("54000") + D("54000")
P_FREE_CASH_25YE = P_CASH_25YE - P_IPO_FROZEN_25YE
check_eq("25YE_母公司真实自由现金(亿元)", P_FREE_CASH_25YE / D("1e8"), D("8.59"), D("0.01"))

# 母公司内部拆入资金池
P_POOL_24YE = D("900667333.34")
P_POOL_25YE = D("690254680.50") + D("2411582624.92")
P_POOL_26H1 = D("990245791.59") + D("100077777.73") + D("1811069999.86")
check_eq("25YE_母公司内部拆入资金池(亿元)", P_POOL_25YE / D("1e8"), D("31.02"), D("0.01"))
check_eq("26H1_母公司内部拆入资金池(亿元)", P_POOL_26H1 / D("1e8"), D("29.01"), D("0.01"))
check_eq("25YE_内部拆入资金池较24YE增幅(%)", pct(P_POOL_25YE - P_POOL_24YE, P_POOL_24YE), D("244.39"), D("0.02"))

# 财务公司集中度与双重负利差
FINCO_DEP_CASH_26H1 = D("3831110669.84")
FINCO_DEP_TOTAL_INCL_INT_26H1 = FINCO_DEP_CASH_26H1 + TD_NONCUR_26H1 + TD_1Y_NONCUR_26H1
FINCO_INT_REC_26H1 = D("3795098.22")
FINCO_DEP_PRIN_26H1 = FINCO_DEP_TOTAL_INCL_INT_26H1 - FINCO_INT_REC_26H1
check_eq("26H1_财务公司存款本金与风险报告400714万勾稽(万元)", FINCO_DEP_PRIN_26H1 / D("1e4"), D("400714.00"), D("0.5"))
FINCO_TOTAL_LIAB_26H1 = D("11571823200.00")
check_eq("26H1_上市公司存款占财务公司总负债(%)", pct(FINCO_DEP_TOTAL_INCL_INT_26H1, FINCO_TOTAL_LIAB_26H1), D("34.66"), D("0.01"))
check_eq("26H1_财务公司存款占公司自由经营现金(%)", pct(FINCO_DEP_TOTAL_INCL_INT_26H1, FREE_CASH_L1_26H1), D("63.37"), D("0.10"))

FINCO_AVG_DEP_25 = (D("3799405446.01") + D("281239231.22") + D("3701594892.00") + D("86910255.56") + D("91214852.79")) / D("2")
FINCO_INT_INC_25 = D("47965863.64")
check_eq("FY25_财务公司存款隐含年化收益率(%)", pct(FINCO_INT_INC_25, FINCO_AVG_DEP_25), D("1.21"), D("0.02"))

# 关联方 Master Melon 利差
MM_EUR = D("300600000")
MM_CNY_26H1 = MM_EUR * EUR_CNY_26H1
check_eq("26H1_MasterMelon欧元借款折人民币", MM_CNY_26H1, D("2334790260.00"))
MM_EXTRA_SPREAD_LOW = D("0.0035")   # +80bps vs +45bps
MM_EXTRA_SPREAD_HIGH = D("0.0050")  # +80bps vs +30bps
check_eq("MasterMelon额外利差年多付(万欧_35bps)", (MM_EUR * MM_EXTRA_SPREAD_LOW) / D("1e4"), D("105.21"), D("0.01"))
check_eq("MasterMelon额外利差年多付(万欧_50bps)", (MM_EUR * MM_EXTRA_SPREAD_HIGH) / D("1e4"), D("150.30"), D("0.01"))

# 境内外货币错配（26H1 外币存款 vs 114.75 亿欧债）
FX_DEPOSITS_26H1 = (
    D("2835389.35") + D("488755254.21") + D("3225343.66") + D("35908739.86")
    + D("40910403.33") + D("5412615.76") + D("10339303.08") + D("351199.29")
    + D("6029291.15") + D("13210475.74") + D("5748704.33")
)
EUR_BANK_CASH_26H1 = D("488755254.21")
EUR_DEBT_26H1 = D("11474636892.39")  # Ch2 精确核对之 114.75 亿欧债（含兹罗提）
check_eq("26H1_全部外币银行存款合计(亿元)", FX_DEPOSITS_26H1 / D("1e8"), D("6.13"), D("0.01"))
check_eq("26H1_境外有息债/全部外币现金倍数(x)", EUR_DEBT_26H1 / FX_DEPOSITS_26H1, D("18.73"), D("0.05"))
check_eq("26H1_境外有息债/欧元现金倍数(x)", EUR_DEBT_26H1 / EUR_BANK_CASH_26H1, D("23.48"), D("0.05"))

# ==============================================================================
# 4. 债务墙、未折现到期轮廓、IFRS 16 租赁负债与 98.60 亿跨境担保
# ==============================================================================
PURE_FIN_DEBT_24 = D("950813416.07") + D("4419584313.66") + D("151503458.68") + D("7044525009.05")
PURE_FIN_DEBT_25 = D("1126849611.82") + D("2217166712.09") + D("9000000.00") + D("9283267103.53")
PURE_FIN_DEBT_26H1 = D("1100821623.45") + D("2576420498.60") + D("4513500.00") + D("8929871779.41")
LEASE_24 = D("1330585620.87") + D("7178916072.27")
LEASE_25 = D("1210943755.29") + D("6479149928.42")
LEASE_26H1 = D("1088871085.03") + D("6032098941.31")

NET_FIN_DEBT_26H1 = PURE_FIN_DEBT_26H1 - CASH_26H1
REAL_NET_FIN_DEBT_26H1 = PURE_FIN_DEBT_26H1 - FREE_CASH_L1_26H1
check_eq("26H1_表观纯金融净负债(亿元)", NET_FIN_DEBT_26H1 / D("1e8"), D("40.19"), D("0.01"))
check_eq("26H1_剥离闲置募资及受限后真实净负债(亿元)", REAL_NET_FIN_DEBT_26H1 / D("1e8"), D("62.82"), D("0.01"))

# 26H1 未折现到期轮廓（p.163）
UNDISC_26H1 = {
    "st_loan": {"1y": D("1108074238.46"), "1_5y": D("0"), "5y+": D("0")},
    "lt_loan": {"1y": D("2604873836.48"), "1_5y": D("9148717037.63"), "5y+": D("0")},
    "rel_loan": {"1y": D("4540050.00"), "1_5y": D("4624350.00"), "5y+": D("0")},
    "lease": {"1y": D("1379250422.79"), "1_5y": D("3817337183.74"), "5y+": D("3492073365.04")},
    "ap": {"1y": D("1502779767.16"), "1_5y": D("0"), "5y+": D("0")},
    "other_ap": {"1y": D("3555114952.15"), "1_5y": D("0"), "5y+": D("0")},
    "lt_pay": {"1y": D("0"), "1_5y": D("3304307.10"), "5y+": D("0")},
}
UNDISC_FIN_1Y = UNDISC_26H1["st_loan"]["1y"] + UNDISC_26H1["lt_loan"]["1y"] + UNDISC_26H1["rel_loan"]["1y"]
UNDISC_FIN_1_5Y = UNDISC_26H1["st_loan"]["1_5y"] + UNDISC_26H1["lt_loan"]["1_5y"] + UNDISC_26H1["rel_loan"]["1_5y"]
UNDISC_FIN_LEASE_1Y = UNDISC_FIN_1Y + UNDISC_26H1["lease"]["1y"]
UNDISC_LEASE_TOT = UNDISC_26H1["lease"]["1y"] + UNDISC_26H1["lease"]["1_5y"] + UNDISC_26H1["lease"]["5y+"]
check_eq("26H1_1年内未折现纯金融还本付息(亿元)", UNDISC_FIN_1Y / D("1e8"), D("37.17"), D("0.01"))
check_eq("26H1_1年内未折现金融+租赁(亿元)", UNDISC_FIN_LEASE_1Y / D("1e8"), D("50.97"), D("0.01"))
check_eq("26H1_1-5年未折现纯金融还本付息(亿元)", UNDISC_FIN_1_5Y / D("1e8"), D("91.53"), D("0.01"))
check_eq("26H1_未折现总租赁负债(亿元)", UNDISC_LEASE_TOT / D("1e8"), D("86.89"), D("0.01"))
check_eq("26H1_租赁未确认融资费用(亿元)", (UNDISC_LEASE_TOT - LEASE_26H1) / D("1e8"), D("15.68"), D("0.01"))

# 2028-02~04 超级欧元到期墙（民生两笔 + Master Melon + 中行7980万）
PEAK_28Q1_EUR = D("238601666.66") + D("60399166.66") + D("300600000.00") + D("79800000.00")
PEAK_28Q1_CNY_26H1 = PEAK_28Q1_EUR * EUR_CNY_26H1
check_eq("2028Q1_欧元债务集中到期规模(亿欧)", PEAK_28Q1_EUR / D("1e8"), D("6.794"), D("0.001"))
check_eq("2028Q1_欧元到期墙折合人民币(@7.7671,亿元)", PEAK_28Q1_CNY_26H1 / D("1e8"), D("52.77"), D("0.01"))

# 利率敏感性裂口：官方半年影响 vs 独立12.20亿欧浮息欧债敞口
FLOAT_EUR_DEBT = D("1220070400")  # ~12.20亿欧浮息欧债
SHOCK_100BPS_EUR = FLOAT_EUR_DEBT * D("0.01")
SHOCK_100BPS_CNY = SHOCK_100BPS_EUR * EUR_CNY
check_eq("独立EURIBOR+100bps年增息(万欧)", SHOCK_100BPS_EUR / D("1e4"), D("1220.07"), D("0.05"))
check_eq("独立EURIBOR+100bps年增息(@7.1619,万元)", SHOCK_100BPS_CNY / D("1e4"), D("8738.02"), D("0.5"))

# 98.60 亿跨境担保额度使用率与 GDL 26Q1 负债率
GUAR_CAP_EUR = D("1600000000")
GUAR_BAL_261215_EUR = D("1365561200")
GUAR_BAL_261215_CNY = D("9859898100")
check_eq("20261215_担保额度使用率(%)", pct(GUAR_BAL_261215_EUR, GUAR_CAP_EUR), D("85.35"), D("0.01"))
check_eq("20261215_担保占25YE归母净资产(%)", pct(GUAR_BAL_261215_CNY, BS_CORE["25YE"]["attr_eq"]), D("61.61"), D("0.01"))
check_eq("GDL_26Q1资产负债率(%)", pct(D("138686.23"), D("173302.67")), D("80.03"), D("0.01"))

# ==============================================================================
# 5. 间接法 OCF 闭环、维也纳两期付款破案、True FCFE 与 2027E 分红压测
# ==============================================================================
# 5.1 间接法 OCF 零残差全核对（FY23 / FY24 / FY25 / 25H1 / 26H1）
INDIRECT_OCF = {
    "FY23": {
        "np": D("1277184390.13"),
        "non_cash": (
            D("13234486.89") + D("54674216.41")
            + D("420888706.11") + D("1218585050.15") + D("186081459.66") + D("396023397.64")
            + D("-63482451.60") + D("8378610.26") + D("-160961610.12")
            + D("769452779.35") + D("-206242526.58")
            + D("-178497139.77") + D("32190632.68")
        ),
        "wc": D("1532473.20") + D("-307907563.38") + D("1700584024.90"),
        "ocf_rep": D("5161718935.93"),
    },
    "FY24": {
        "np": D("1144305778.79"),
        "non_cash": (
            D("7923239.09") + D("129847560.94")
            + D("421601958.03") + D("1216492180.27") + D("204156367.56") + D("382144360.64")
            + D("-92523044.94") + D("3778504.34") + D("-42220942.44")
            + D("676692116.03") + D("-630432002.28")
            + D("-122621609.77") + D("-120125158.74")
        ),
        "wc": D("17607111.48") + D("153685531.13") + D("211372455.62"),
        "ocf_rep": D("3561684405.75"),
    },
    "FY25": {
        "np": D("989381579.03"),
        "non_cash": (
            D("4410432.12") + D("7901982.42")
            + D("507513012.94") + D("1086658896.08") + D("220460061.74") + D("380174622.21")
            + D("18662741.79") + D("12295854.81") + D("46981000.00")
            + D("655986738.73") + D("-309656586.02")
            + D("-167512975.54") + D("-3017204.52")
        ),
        "wc": D("4537832.98") + D("-133558447.05") + D("-19867373.53"),
        "ocf_rep": D("3301352168.19"),
    },
    "25H1": {
        "np": D("403024006.34"),
        "non_cash": (
            D("1184808.06") + D("-3349584.61")
            + D("220067724.46") + D("554128846.01") + D("108479375.17") + D("180869487.67")
            + D("-4022087.11") + D("0") + D("3728039.77")
            + D("351410552.29") + D("-167605037.25")
            + D("-116851583.71") + D("39294676.72")
        ),
        "wc": D("5152833.14") + D("33673761.62") + D("-277973102.56"),
        "ocf_rep": D("1331212716.01"),
    },
    "26H1": {
        "np": D("569121434.58"),
        "non_cash": (
            D("356581.83") + D("-2761441.26")
            + D("262333390.71") + D("480464327.09") + D("108327478.27") + D("198403297.81")
            + D("14052787.66") + D("600145.60") + D("55594000.00")
            + D("288773733.08") + D("-169473213.31")
            + D("-53597607.06") + D("-91752204.66")
        ),
        "wc": D("6345767.29") + D("311465575.01") + D("124390978.98"),
        "ocf_rep": D("2102645031.62"),
    },
}

for p_name, d in INDIRECT_OCF.items():
    check_eq(f"{p_name}_间接法OCF完全闭合", d["np"] + d["non_cash"] + d["wc"], d["ocf_rep"])

WC_SWING_26H1 = INDIRECT_OCF["26H1"]["wc"] - INDIRECT_OCF["25H1"]["wc"]
OCF_DELTA_26H1 = INDIRECT_OCF["26H1"]["ocf_rep"] - INDIRECT_OCF["25H1"]["ocf_rep"]
check_eq("26H1_WC单项摇摆(亿元)", WC_SWING_26H1 / D("1e8"), D("6.81"), D("0.01"))
check_eq("26H1_WC摇摆占OCF增量(%)", pct(WC_SWING_26H1, OCF_DELTA_26H1), D("88.32"), D("0.05"))

OCF_25Q3 = D("1458547329.27")
OCF_26Q3 = D("3360198588.18") - D("2102645031.62")
check_eq("26Q3单季OCF(亿元)", OCF_26Q3 / D("1e8"), D("12.58"), D("0.01"))
check_eq("26Q3单季OCF同比(%)", pct(OCF_26Q3 - OCF_25Q3, OCF_25Q3), D("-13.78"), D("0.01"))

# 5.2 维也纳 8.11 亿两期付款勾稽与三年资本流向账
VIENNA_PRICE_TOT = D("810984000.00")  # 81,003.04万 + 95.36万
OTHER_FIN_26Q3 = D("1845004028.77") - D("1010175904.41")
OTHER_AP_DELTA_26Q3 = D("3981287509.50") - D("3555114952.15")
CAP_RES_DROP_26Q3 = D("10429182639.35") - D("9696257707.90")
MI_DROP_26Q3 = D("230461466.81") - D("116786428.46")
check_eq("26Q3单季_支付其他筹资现金(亿元)", OTHER_FIN_26Q3 / D("1e8"), D("8.35"), D("0.01"))
check_eq("26Q3单季_其他应付款净增加(亿元)", OTHER_AP_DELTA_26Q3 / D("1e8"), D("4.26"), D("0.01"))
check_eq("26Q3单季_资本公积下降(亿元)", CAP_RES_DROP_26Q3 / D("1e8"), D("7.33"), D("0.01"))
check_eq("26Q3单季_少数股东权益下降(亿元)", MI_DROP_26Q3 / D("1e8"), D("1.14"), D("0.01"))

# 三年（FY24-9M26）少数股买断 vs 资产变卖回血
MINORITY_BUYOUT_TOT = D("989518607.07") + D("261859433.95") + D("288902269.12") + D("169968139.05") + VIENNA_PRICE_TOT
ASSET_DISPOSAL_CASH_TOT = D("1709795462.48") + D("495972701.86") + D("233278525.81") + D("532551080.90") + D("130221948.57")
check_eq("FY24至9M26_少数股买断总现金消耗(亿元)", MINORITY_BUYOUT_TOT / D("1e8"), D("25.21"), D("0.01"))
check_eq("FY24至9M26_处置子公司及长期资产现金总回血(亿元)", ASSET_DISPOSAL_CASH_TOT / D("1e8"), D("31.02"), D("0.01"))

# 5.3 多口径 True FCFE（FY23 / FY24 / FY25 / 25H1 / 26H1 / TTM26Q3）
FCFE_SERIES = {
    "FY23": {
        "ocf": D("5161718935.93"), "capex": D("800019315.52"), "lease": D("1732749630.95"),
        "int_exp": D("473961595.13"), "int_inc": D("208577083.23"), "mi_div": D("222675239.80"),
    },
    "FY24": {
        "ocf": D("3561684405.75"), "capex": D("981561482.86"), "lease": D("1854388962.45"),
        "int_exp": D("532205881.17"), "int_inc": D("160681864.31"), "mi_div": D("325858632.58"),
    },
    "FY25": {
        "ocf": D("3301352168.19"), "capex": D("1845048287.71"), "lease": D("1469241041.50"),
        "int_exp": D("374952857.39"), "int_inc": D("97892978.46"), "mi_div": D("59214070.59"),
    },
    "25H1": {
        "ocf": D("1331212716.01"), "capex": D("687741764.98"), "lease": D("760216650.76"),
        "int_exp": D("201972634.12"), "int_inc": D("53046665.60"), "mi_div": D("0"),
    },
    "26H1": {
        "ocf": D("2102645031.62"), "capex": D("1008794330.02"), "lease": D("673680745.54"),
        "int_exp": D("170007059.33"), "int_inc": D("50007252.87"), "mi_div": D("45985956.66"),
    },
}

# TTM26Q3 构造（9M26 季报未单拆支付租赁费，采用 FY25 - 25H1 + 26H1 代理）
TTM_OCF = D("3301352168.19") - D("2789760045.28") + D("3360198588.18")
TTM_CAPEX = D("1845048287.71") - D("1268888218.51") + D("1179149886.75")
TTM_LEASE_EST = D("1469241041.50") - D("760216650.76") + D("673680745.54")
TTM_INT_EXP = D("374952857.39") - D("287723841.63") + D("267373272.59")
TTM_INT_INC = D("97892978.46") - D("75506266.77") + D("76647226.20")
TTM_MI_DIV = D("59214070.59") - D("59214070.59") + D("59986016.03")
FCFE_SERIES["TTM26Q3_est"] = {
    "ocf": TTM_OCF, "capex": TTM_CAPEX, "lease": TTM_LEASE_EST,
    "int_exp": TTM_INT_EXP, "int_inc": TTM_INT_INC, "mi_div": TTM_MI_DIV,
}

fcfe_out = {}
for k, v in FCFE_SERIES.items():
    app_fcf = v["ocf"] - v["capex"]
    net_int = v["int_exp"] - v["int_inc"]
    true_fcfe_consol = app_fcf - v["lease"] - net_int
    true_fcfe_attr = true_fcfe_consol - v["mi_div"]
    fcfe_out[k] = {
        "ocf_b": rf(v["ocf"] / D("1e8"), 2),
        "capex_b": rf(v["capex"] / D("1e8"), 2),
        "lease_b": rf(v["lease"] / D("1e8"), 2),
        "net_fin_int_b": rf(net_int / D("1e8"), 2),
        "apparent_fcf_b": rf(app_fcf / D("1e8"), 2),
        "true_fcfe_consol_b": rf(true_fcfe_consol / D("1e8"), 2),
        "mi_div_b": rf(v["mi_div"] / D("1e8"), 2),
        "true_fcfe_attr_b": rf(true_fcfe_attr / D("1e8"), 2),
    }

check_eq("FY23_归母TrueFCFE(亿元)", D(str(fcfe_out["FY23"]["true_fcfe_attr_b"])), D("21.41"), D("0.01"))
check_eq("FY24_归母TrueFCFE(亿元)", D(str(fcfe_out["FY24"]["true_fcfe_attr_b"])), D("0.28"), D("0.01"))
check_eq("FY25_合并TrueFCFE(亿元)", D(str(fcfe_out["FY25"]["true_fcfe_consol_b"])), D("-2.90"), D("0.01"))
check_eq("FY25_归母TrueFCFE(亿元)", D(str(fcfe_out["FY25"]["true_fcfe_attr_b"])), D("-3.49"), D("0.01"))
check_eq("26H1_合并TrueFCFE(亿元)", D(str(fcfe_out["26H1"]["true_fcfe_consol_b"])), D("3.00"), D("0.01"))
check_eq("26H1_归母TrueFCFE(亿元)", D(str(fcfe_out["26H1"]["true_fcfe_attr_b"])), D("2.54"), D("0.01"))
check_eq("TTM26Q3_估算合并TrueFCFE(亿元)", D(str(fcfe_out["TTM26Q3_est"]["true_fcfe_consol_b"])), D("4.80"), D("0.02"))
check_eq("TTM26Q3_估算归母TrueFCFE(亿元)", D(str(fcfe_out["TTM26Q3_est"]["true_fcfe_attr_b"])), D("4.20"), D("0.02"))

# 5.4 2027E 3x3 分红覆盖压力测试矩阵（固定租赁13.50亿 + 净息2.40亿 + 少数股分红0.15亿）
OCF_GRID_27E = [D("30.0"), D("36.0"), D("42.0")]
CAPEX_GRID_27E = [D("18.0"), D("12.0"), D("8.0")]
LEASE_27E = D("13.50")
NET_INT_27E = D("2.40")
MI_DIV_27E = D("0.15")
DIV_BASE_B = DIV_2025_TOTAL / D("1e8")

div_stress_matrix = []
for ocf_v in OCF_GRID_27E:
    row = {"ocf_b": rf(ocf_v, 1), "cells": []}
    for cx_v in CAPEX_GRID_27E:
        fcfe_a = ocf_v - cx_v - LEASE_27E - NET_INT_27E - MI_DIV_27E
        cov = pct(fcfe_a, DIV_BASE_B) if fcfe_a > D("0") else D("0")
        surplus = fcfe_a - DIV_BASE_B
        row["cells"].append({
            "capex_b": rf(cx_v, 1),
            "true_fcfe_attr_b": rf(fcfe_a, 2),
            "div_coverage_pct": rf(cov, 1),
            "post_div_surplus_b": rf(surplus, 2),
        })
    div_stress_matrix.append(row)

check_true("2027E_Capex=18亿时OCF=36亿仍无法覆5.44亿分红",
           div_stress_matrix[1]["cells"][0]["post_div_surplus_b"] < 0)
check_true("2027E_Capex压降至12亿且OCF=36亿时足额覆盖分红",
           div_stress_matrix[1]["cells"][1]["post_div_surplus_b"] > 2.0)

# ==============================================================================
# 汇总导出 JSON 与控制台断言汇报
# ==============================================================================
summary = {
    "meta": {
        "company": "锦江酒店",
        "codes": ["600754.SH", "900934.SH"],
        "chapter": "第三章：资产负债表排雷 —— 112 亿商誉、22 亿闲置募资、98.6 亿欧元担保与 True FCFE",
        "price_date": "2026-12-25",
        "checks_passed": len(checks_passed),
        "checks_failed": len(checks_failed),
    },
    "tangible_equity_and_hidden_liabilities": {
        "tangible_eq_series": tangible_eq_series,
        "litigation_frozen_24_25_26h1_m": [rf(LIT_FROZEN_24YE / D("1e4"), 2), rf(LIT_FROZEN_25YE / D("1e4"), 2), rf(LIT_FROZEN_26H1 / D("1e4"), 2)],
        "put_option_sarovar_hp_26h1_m": rf(PUT_TOTAL_26H1 / D("1e4"), 2),
        "dta_loss_26h1_b": rf(DTA_LOSS_26H1 / D("1e8"), 2),
        "dta_loss_pct_of_net_dta": rf(pct(DTA_LOSS_26H1, DTA_NET_26H1), 2),
        "unrec_loss_26h1_b": rf(sum(UNREC_LOSS_EXPIRY_26H1.values()) / D("1e8"), 2),
    },
    "goodwill_and_gdl_stress": {
        "cgu_summary": cgu_summary,
        "gdl_rollback_tests": rollback_tests,
        "gdl_4x4_impairment_matrix_wacc95": gdl_4x4_matrix,
        "gdl_headroom_25ye_cny_b": rf(GDL_HR25 / D("1e8"), 2),
        "gdl_headroom_25ye_eur_b": rf((GDL_HR25 / EUR_CNY_25YE) / D("1e8"), 2),
        "gdl_headroom_at_spot71619_b": rf(GDL_HR_AT_SPOT / D("1e8"), 2),
        "consol_vs_parent_ret_earn_26h1_b": [rf(CONSOL_RET_EARN_26H1 / D("1e8"), 2), rf(PARENT_RET_EARN_26H1 / D("1e8"), 2)],
    },
    "cash_parent_and_finco": {
        "cash_26h1_layers_b": {
            "gross": rf(CASH_26H1 / D("1e8"), 2),
            "broad_incl_noncur_td": rf(BROAD_CASH_26H1 / D("1e8"), 2),
            "free_l1_ex_ipo_restr": rf(FREE_CASH_L1_26H1 / D("1e8"), 2),
            "free_l2_ex_coll": rf(FREE_CASH_L2_26H1 / D("1e8"), 2),
            "free_l3_ex_dep": rf(FREE_CASH_L3_26H1 / D("1e8"), 2),
        },
        "ipo_weighted_yield_pct": rf(IPO_WEIGHTED_RATE, 4),
        "parent_cash_26h1_b": rf(P_CASH_26H1 / D("1e8"), 2),
        "parent_ipo_frozen_26h1_b": rf(P_IPO_FROZEN_26H1 / D("1e8"), 2),
        "parent_free_cash_26h1_b": rf(P_FREE_CASH_26H1 / D("1e8"), 2),
        "parent_ext_free_cash_26h1_b": rf(P_EXT_FREE_26H1 / D("1e8"), 2),
        "parent_internal_pool_24_25_26h1_b": [rf(P_POOL_24YE / D("1e8"), 2), rf(P_POOL_25YE / D("1e8"), 2), rf(P_POOL_26H1 / D("1e8"), 2)],
        "finco_dep_share_of_finco_liab_pct": rf(pct(FINCO_DEP_TOTAL_INCL_INT_26H1, FINCO_TOTAL_LIAB_26H1), 2),
        "fx_bank_cash_26h1_b": rf(FX_DEPOSITS_26H1 / D("1e8"), 2),
        "eur_debt_vs_fx_cash_x": rf(EUR_DEBT_26H1 / FX_DEPOSITS_26H1, 2),
    },
    "debt_maturity_and_guarantees": {
        "undiscounted_26h1_b": {
            "fin_1y": rf(UNDISC_FIN_1Y / D("1e8"), 2),
            "fin_plus_lease_1y": rf(UNDISC_FIN_LEASE_1Y / D("1e8"), 2),
            "fin_1_5y": rf(UNDISC_FIN_1_5Y / D("1e8"), 2),
            "lease_tot": rf(UNDISC_LEASE_TOT / D("1e8"), 2),
            "lease_unrec_fin_cost": rf((UNDISC_LEASE_TOT - LEASE_26H1) / D("1e8"), 2),
        },
        "peak_28q1_eur_b": rf(PEAK_28Q1_EUR / D("1e8"), 3),
        "peak_28q1_cny_b": rf(PEAK_28Q1_CNY_26H1 / D("1e8"), 2),
        "guar_261215_eur_b": rf(GUAR_BAL_261215_EUR / D("1e8"), 2),
        "guar_261215_cny_b": rf(GUAR_BAL_261215_CNY / D("1e8"), 2),
        "guar_usage_pct": rf(pct(GUAR_BAL_261215_EUR, GUAR_CAP_EUR), 2),
    },
    "ocf_and_true_fcfe": {
        "wc_swing_26h1_b": rf(WC_SWING_26H1 / D("1e8"), 2),
        "wc_share_of_ocf_delta_pct": rf(pct(WC_SWING_26H1, OCF_DELTA_26H1), 2),
        "ocf_26q3_b": rf(OCF_26Q3 / D("1e8"), 2),
        "minority_buyout_tot_24_26q3_b": rf(MINORITY_BUYOUT_TOT / D("1e8"), 2),
        "asset_disposal_tot_24_26q3_b": rf(ASSET_DISPOSAL_CASH_TOT / D("1e8"), 2),
        "fcfe_series_b": fcfe_out,
        "dividend_stress_27e": div_stress_matrix,
    },
    "checks_passed_detail": checks_passed,
    "checks_failed_detail": checks_failed,
}

OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Checks passed: {len(checks_passed)}, failed: {len(checks_failed)}")
if checks_failed:
    for f in checks_failed:
        print("FAIL:", f)
    raise SystemExit(1)
print("Output written to:", OUT_JSON)
