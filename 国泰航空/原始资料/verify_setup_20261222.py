#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
国泰航空（00293.HK）立项复算脚本（28位 Decimal 精度）
估值截面：2026-12-21 全日收盘 + 同日 SAFE / 中国外汇交易中心官方人民币汇率中间价
输出：国泰航空_立项复算_20261222.json
"""
from __future__ import annotations

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
R = lambda x, nd=2: str(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))
RF = lambda x, nd=2: float(x.quantize(Decimal(10) ** -nd, rounding=ROUND_HALF_UP))

checks: list[dict] = []


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("1"), unit: str = ""):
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
# 1. 行情、汇率与股权演进截面锚（2026-12-21 全日收盘）
# ============================================================
VALUATION_DATE = "2026-12-21"
SETUP_DATE = "2026-12-22"

HKD_CNY = D("0.85630")
USD_CNY = D("6.7083")
SGD_CNY = D("5.1510")
EUR_CNY = D("7.1627")
JPY100_CNY = D("4.1475")

PRICE_CX_HKD = D("14.590")
PRICE_CX_PREV_HKD = D("14.700")
PRICE_CX_RMB = PRICE_CX_HKD * HKD_CNY
CX_52W_HIGH = D("16.280")
CX_52W_LOW = D("11.060")

PRICE_CA_H_HKD = D("3.600")
PRICE_CA_A_RMB = D("6.290")
PRICE_ACC_A_RMB = D("3.720")      # 国货航 001391.SZ
PRICE_SWIRE_A_HKD = D("101.600")
PRICE_SWIRE_B_HKD = D("14.780")

# 股本演进（2026年11月证券变动月报表 p.2 & 2026中期报告 Note 17 p.42）
SHARES_24YE = D("6439409250")
CB_CONV_FY25 = D("283447261")
SHARES_25YE = D("6722856511")
check("24YE→25YE股本(可转债转股)", SHARES_24YE + CB_CONV_FY25, SHARES_25YE, D("0"), "股")

CB_CONV_JAN26 = D("1347708")       # 2026-01 HK$10M @ HK$7.42
QATAR_BUYBACK = D("643076181")     # 2026-02-24 完成回购，2026-03-26 注销
QATAR_PRICE = D("10.8374")
QATAR_COST_HKDM = QATAR_BUYBACK * QATAR_PRICE / D("1e6")
check("卡航回购总代价≈HK$6,969M", QATAR_COST_HKDM, D("6969.27"), D("0.1"), "HK$M")

SHARES_TOTAL = D("6081128038")
TREASURY_SHARES = D("0")
check("25YE→26H1/26-11股本闭合", SHARES_25YE + CB_CONV_JAN26 - QATAR_BUYBACK, SHARES_TOTAL, D("0"), "股")

# 股权大洗牌台账（2026-02-24 卡航回购完成后 → 2026-11-26 太古第三次减持后）
SWIRE_POST_QATAR = D("2896753089")
CA_HOLDS_CX = D("1822436334")
CA_SOLD_JAN26 = D("108080000")
check("国航减持前持股核对", CA_HOLDS_CX + CA_SOLD_JAN26, D("1930516334"), D("0"), "股")

SWIRE_SELL_MAR26 = D("153059000")      # @ HK$11.74, net HK$1,789M
SWIRE_SELL_MAR26_PRICE = D("11.74")
SWIRE_SELL_MAR26_NET_M = D("1789")
SWIRE_POST_MAR26 = SWIRE_POST_QATAR - SWIRE_SELL_MAR26
check("太古3月配售后持股", SWIRE_POST_MAR26, D("2743694089"), D("0"), "股")

SWIRE_SELL_SEP26 = D("362645011")      # EB加速换股 @ HK$13.20, gross HK$4,787M
SWIRE_SELL_SEP26_PRICE = D("13.20")
SWIRE_SELL_SEP26_GROSS_M = D("4787")
SWIRE_EB_BUYBACK_M = D("5115")         # HK$4,689M @ 109.08%
SWIRE_POST_SEP26 = SWIRE_POST_MAR26 - SWIRE_SELL_SEP26
check("太古9月加速换股后持股", SWIRE_POST_SEP26, D("2381049078"), D("0"), "股")

SWIRE_SELL_NOV26 = D("252655000")      # @ HK$14.23, gross HK$3,595M, net HK$3,575M
SWIRE_SELL_NOV26_PRICE = D("14.23")
SWIRE_SELL_NOV26_GROSS_M = D("3595")
SWIRE_SELL_NOV26_NET_M = D("3575")
SWIRE_CURRENT = SWIRE_POST_SEP26 - SWIRE_SELL_NOV26
SWIRE_TOTAL_SOLD = SWIRE_SELL_MAR26 + SWIRE_SELL_SEP26 + SWIRE_SELL_NOV26
check("太古三轮累计减持股数", SWIRE_TOTAL_SOLD, D("768359011"), D("0"), "股")
check("太古三轮后剩余持股", SWIRE_CURRENT, D("2128394078"), D("0"), "股")
SWIRE_GROSS_SUM_M = SWIRE_SELL_MAR26 * SWIRE_SELL_MAR26_PRICE / D("1e6") + SWIRE_SELL_SEP26_GROSS_M + SWIRE_SELL_NOV26_GROSS_M

PUBLIC_POST_QATAR = SHARES_TOTAL - SWIRE_POST_QATAR - CA_HOLDS_CX
PUBLIC_CURRENT = SHARES_TOTAL - SWIRE_CURRENT - CA_HOLDS_CX
check("三方合计股数=总股本", SWIRE_CURRENT + CA_HOLDS_CX + PUBLIC_CURRENT, SHARES_TOTAL, D("0"), "股")

SWIRE_PCT = SWIRE_CURRENT / SHARES_TOTAL * D("100")
CA_PCT = CA_HOLDS_CX / SHARES_TOTAL * D("100")
PUBLIC_PCT = PUBLIC_CURRENT / SHARES_TOTAL * D("100")
check("太古当前占比=35.00%", SWIRE_PCT, D("35.00"), D("0.01"), "%")
check("国航当前占比=29.97%", CA_PCT, D("29.97"), D("0.01"), "%")
check("公众当前占比=35.03%", PUBLIC_PCT, D("35.03"), D("0.01"), "%")

# 市值
MCAP_HKDM = SHARES_TOTAL * PRICE_CX_HKD / D("1e6")
MCAP_RMBM = MCAP_HKDM * HKD_CNY
check("总市值(百万港元)", MCAP_HKDM, D("88723.66"), D("0.05"), "HK$M")

# ============================================================
# 2. 损益表与核心拆分（单位：百万港元 HK$M）
# ============================================================
# 收入
REV = {
    "FY23": D("94485"),
    "FY24": D("104371"),
    "FY25": D("116766"),
    "25H1": D("54309"),
    "26H1": D("68061"),
}
REV["TTM"] = REV["FY25"] - REV["25H1"] + REV["26H1"]
check("FY25收入分项闭合", D("78848") + D("27572") + D("10346"), REV["FY25"], D("0"), "HK$M")
check("25H1收入分项闭合", D("37212") + D("12761") + D("4336"), REV["25H1"], D("0"), "HK$M")
check("26H1收入分项闭合", D("47342") + D("15702") + D("5017"), REV["26H1"], D("0"), "HK$M")
check("26H1收入YoY%", (REV["26H1"] / REV["25H1"] - 1) * 100, D("25.3"), D("0.1"), "%")

PASS_REV_TTM = (D("78848") - D("37212") + D("47342"))
CARGO_REV_TTM = (D("27572") - D("12761") + D("15702"))
OTHER_REV_TTM = (D("10346") - D("4336") + D("5017"))
PASS_CARGO_REV_TTM = PASS_REV_TTM + CARGO_REV_TTM
check("TTM收入分项闭合", PASS_REV_TTM + CARGO_REV_TTM + OTHER_REV_TTM, REV["TTM"], D("0"), "HK$M")

# 燃油成本（毛油费 + 套保损益[损失正/收益负] = 净油费）
FUEL_GROSS = {"FY23": D("25683"), "FY24": D("28295"), "FY25": D("30637"), "25H1": D("14436"), "26H1": D("24102")}
FUEL_HEDGE = {"FY23": D("-694"),  "FY24": D("-35"),   "FY25": D("707"),   "25H1": D("218"),   "26H1": D("-878")}
FUEL_NET   = {"FY23": D("24989"), "FY24": D("28260"), "FY25": D("31344"), "25H1": D("14654"), "26H1": D("23224")}
for k in FUEL_NET:
    check(f"{k}净燃油闭合", FUEL_GROSS[k] + FUEL_HEDGE[k], FUEL_NET[k], D("0"), "HK$M")
FUEL_NET["TTM"] = FUEL_NET["FY25"] - FUEL_NET["25H1"] + FUEL_NET["26H1"]
FUEL_GROSS["TTM"] = FUEL_GROSS["FY25"] - FUEL_GROSS["25H1"] + FUEL_GROSS["26H1"]
FUEL_HEDGE["TTM"] = FUEL_HEDGE["FY25"] - FUEL_HEDGE["25H1"] + FUEL_HEDGE["26H1"]
check("TTM净燃油闭合", FUEL_GROSS["TTM"] + FUEL_HEDGE["TTM"], FUEL_NET["TTM"], D("0"), "HK$M")
check("26H1净燃油YoY%", (FUEL_NET["26H1"] / FUEL_NET["25H1"] - 1) * 100, D("58.5"), D("0.1"), "%")

# 营业费用与非经常前营业利润
OPEX = {"FY23": D("81486"), "FY24": D("91194"), "FY25": D("102693"), "25H1": D("48383"), "26H1": D("61466")}
OP_BEFORE_NR = {"FY23": D("12999"), "FY24": D("13177"), "FY25": D("14073"), "25H1": D("5926"), "26H1": D("6595")}
for k in OP_BEFORE_NR:
    check(f"{k}非经常前营业利润闭合", REV[k] - OPEX[k], OP_BEFORE_NR[k], D("0"), "HK$M")
OP_BEFORE_NR["TTM"] = OP_BEFORE_NR["FY25"] - OP_BEFORE_NR["25H1"] + OP_BEFORE_NR["26H1"]

# 分部 EBIT（非经常前）核对
SEG_EBIT = {
    "FY23": {"company": D("11588"), "hke": D("850"),  "ahk": D("924"), "svc": D("-363")},
    "FY24": {"company": D("12166"), "hke": D("-204"), "ahk": D("957"), "svc": D("258")},
    "FY25": {"company": D("13781"), "hke": D("-996"), "ahk": D("954"), "svc": D("334")},
    "25H1": {"company": D("5842"),  "hke": D("-524"), "ahk": D("474"), "svc": D("134")},
    "26H1": {"company": D("6024"),  "hke": D("-73"),  "ahk": D("481"), "svc": D("163")},
}
for k, d in SEG_EBIT.items():
    check(f"{k}分部EBIT闭合", d["company"] + d["hke"] + d["ahk"] + d["svc"], OP_BEFORE_NR[k], D("0"), "HK$M")

# D&A（折旧 + 无形摊销）
DA = {
    "FY23": D("4266") + D("7464") + D("594"),     # 2024AR Note 5 p.25
    "FY24": D("3787") + D("7676") + D("596"),     # 2024AR Note 5 p.25 (Note: segment total 12,065 includes 6M diff?)
    "FY25": D("11570"),                           # 2025AR_Res Note 3 p.21
    "25H1": D("1690") + D("3709") + D("332"),     # 2026IR Note 5 p.35
    "26H1": D("1517") + D("4113") + D("316"),     # 2026IR Note 5 p.35
}
DA["TTM"] = DA["FY25"] - DA["25H1"] + DA["26H1"]
check("FY25分部D&A合计", D("10177") + D("742") + D("2") + D("649"), DA["FY25"], D("0"), "HK$M")
check("FY24 D&A vs 分部口径差", D("12065") - DA["FY24"], D("6"), D("0"), "HK$M")

# 核心经营 EBITDA（不含联营、不含非经常项）
EBITDA_CORE_INCL_HAECO = OP_BEFORE_NR["TTM"] + DA["TTM"]
HAECO_ONE_OFF = D("878")   # FY25 HAECO ITM 提前终止合约一次性收益（计入 Other services and recoveries）
EBITDA_CORE_EX_HAECO = EBITDA_CORE_INCL_HAECO - HAECO_ONE_OFF
EBITDA_FY25_EX_HAECO = OP_BEFORE_NR["FY25"] + DA["FY25"] - HAECO_ONE_OFF
check("TTM核心EBITDA(含HAECO)", EBITDA_CORE_INCL_HAECO, D("26527"), D("0"), "HK$M")
check("TTM核心EBITDA(剔HAECO)", EBITDA_CORE_EX_HAECO, D("25649"), D("0"), "HK$M")

# 营业利润 → 利润总额 → 归母净利润
NR_DEEMED = {"FY23": D("1929"), "FY24": D("578"), "FY25": D("0"), "25H1": D("0"), "26H1": D("1432")}
NR_OTHER  = {"FY23": D("197"),  "FY24": D("173"), "FY25": D("385"), "25H1": D("0"), "26H1": D("-479")}
OP_PROFIT = {"FY23": D("15125"), "FY24": D("13928"), "FY25": D("14458"), "25H1": D("5926"), "26H1": D("7548")}
NET_FIN   = {"FY23": D("-2733"), "FY24": D("-3056"), "FY25": D("-2677"), "25H1": D("-1477"), "26H1": D("-1088")}
ASSOC_PBT = {"FY23": D("-1534"), "FY24": D("331"),   "FY25": D("529"),   "25H1": D("-128"),  "26H1": D("440")}
PBT       = {"FY23": D("10858"), "FY24": D("11203"), "FY25": D("12310"), "25H1": D("4321"),  "26H1": D("6900")}
TAX       = {"FY23": D("-1068"), "FY24": D("-1315"), "FY25": D("-1482"), "25H1": D("-670"),  "26H1": D("-656")}
NP_TOTAL  = {"FY23": D("9790"),  "FY24": D("9888"),  "FY25": D("10828"), "25H1": D("3651"),  "26H1": D("6244")}
NCI_PL    = {"FY23": D("1"),     "FY24": D("0"),     "FY25": D("0"),     "25H1": D("0"),     "26H1": D("1")}
NP_ATTR   = {"FY23": D("9789"),  "FY24": D("9888"),  "FY25": D("10828"), "25H1": D("3651"),  "26H1": D("6243")}
PREF_DIV  = {"FY23": D("722"),   "FY24": D("281"),   "FY25": D("0"),     "25H1": D("0"),     "26H1": D("0")}
NP_ORD    = {k: NP_ATTR[k] - PREF_DIV[k] for k in NP_ATTR}
UNDERLYING = {"FY23": D("7663"), "FY24": D("9137"), "FY25": D("9565"), "25H1": D("3651"), "26H1": D("5290")}
ASSOC_PAT = {"FY23": D("-1562"), "FY24": D("288"),  "FY25": D("447"),  "25H1": D("-181"), "26H1": D("410")}

for k in ["FY23", "FY24", "FY25", "25H1", "26H1"]:
    check(f"{k}营业利润闭合", OP_BEFORE_NR[k] + NR_DEEMED[k] + NR_OTHER[k], OP_PROFIT[k], D("0"), "HK$M")
    check(f"{k}PBT闭合", OP_PROFIT[k] + NET_FIN[k] + ASSOC_PBT[k], PBT[k], D("0"), "HK$M")
    check(f"{k}净利润闭合", PBT[k] + TAX[k], NP_TOTAL[k], D("0"), "HK$M")
    check(f"{k}归母闭合", NP_TOTAL[k] - NCI_PL[k], NP_ATTR[k], D("0"), "HK$M")

check("FY23经常性净利闭合", NP_ATTR["FY23"] - NR_DEEMED["FY23"] - NR_OTHER["FY23"], UNDERLYING["FY23"], D("0"), "HK$M")
check("FY24经常性净利闭合", NP_ATTR["FY24"] - NR_DEEMED["FY24"] - NR_OTHER["FY24"], UNDERLYING["FY24"], D("0"), "HK$M")
check("FY25经常性净利闭合(含HAECO 878M)", NP_ATTR["FY25"] - NR_OTHER["FY25"] - HAECO_ONE_OFF, UNDERLYING["FY25"], D("0"), "HK$M")
check("26H1经常性净利闭合", NP_ATTR["26H1"] - NR_DEEMED["26H1"] - NR_OTHER["26H1"], UNDERLYING["26H1"], D("0"), "HK$M")

NP_ATTR["TTM"] = NP_ATTR["FY25"] - NP_ATTR["25H1"] + NP_ATTR["26H1"]
NP_ORD["TTM"] = NP_ORD["FY25"] - NP_ORD["25H1"] + NP_ORD["26H1"]
UNDERLYING["TTM"] = UNDERLYING["FY25"] - UNDERLYING["25H1"] + UNDERLYING["26H1"]
ASSOC_PAT["TTM"] = ASSOC_PAT["FY25"] - ASSOC_PAT["25H1"] + ASSOC_PAT["26H1"]
PBT["TTM"] = PBT["FY25"] - PBT["25H1"] + PBT["26H1"]
TAX["TTM"] = TAX["FY25"] - TAX["25H1"] + TAX["26H1"]
NET_FIN["TTM"] = NET_FIN["FY25"] - NET_FIN["25H1"] + NET_FIN["26H1"]

check("TTM报表归母净利", NP_ATTR["TTM"], D("13420"), D("0"), "HK$M")
check("TTM经常性归母净利", UNDERLYING["TTM"], D("11204"), D("0"), "HK$M")
check("TTM联营税后归母", ASSOC_PAT["TTM"], D("1038"), D("0"), "HK$M")
UNDERLYING_EX_ASSOC_TTM = UNDERLYING["TTM"] - ASSOC_PAT["TTM"]
check("TTM剔联营纯主业经常性净利", UNDERLYING_EX_ASSOC_TTM, D("10166"), D("0"), "HK$M")
NR_GAP_PCT = (UNDERLYING["TTM"] - NP_ATTR["TTM"]) / NP_ATTR["TTM"] * D("100")
check("TTM经常性较报表折价%", NR_GAP_PCT, D("-16.51"), D("0.01"), "%")

# ============================================================
# 3. 资产负债表穿透（23YE / 24YE / 25YE / 26H1，百万港元）
# ============================================================
BS = {
    "23YE": {"ppe": D("116088"), "intang": D("14539"), "assoc": D("16046"), "liquid": D("15530"),
             "ib_nc": D("57771"), "ib_c": D("10523"), "contract_c": D("15223"), "ncl": D("-22744"),
             "eq_attr": D("60026"), "nci": D("7"), "dtl": D("7756"), "liq_avail": D("19985")},
    "24YE": {"ppe": D("116457"), "intang": D("14420"), "assoc": D("16371"), "liquid": D("10534"),
             "ib_nc": D("56849"), "ib_c": D("11626"), "contract_c": D("18365"), "ncl": D("-30993"),
             "eq_attr": D("52500"), "nci": D("7"), "dtl": D("7990"), "liq_avail": D("19073")},
    "25YE": {"ppe": D("117856"), "intang": D("14335"), "assoc": D("17317"), "liquid": D("12289"),
             "ib_nc": D("45193"), "ib_c": D("13908"), "contract_c": D("21650"), "ncl": D("-36513"),
             "eq_attr": D("60110"), "nci": D("7"), "dtl": D("8671"), "liq_avail": D("24957")},
    "26H1": {"ppe": D("115861"), "intang": D("14268"), "assoc": D("18869"), "liquid": D("16228"),
             "ib_nc": D("45960"), "ib_c": D("17535"), "contract_c": D("25524"), "ncl": D("-36764"),
             "eq_attr": D("58018"), "nci": D("8"), "dtl": D("9083"), "liq_avail": D("23575")},
}
for k, b in BS.items():
    tot_debt = b["ib_nc"] + b["ib_c"]
    net_debt = tot_debt - b["liquid"]
    b["tot_debt"] = tot_debt
    b["net_debt"] = net_debt
check("23YE净借款", BS["23YE"]["net_debt"], D("52764"), D("0"), "HK$M")
check("24YE净借款", BS["24YE"]["net_debt"], D("57941"), D("0"), "HK$M")
check("25YE净借款", BS["25YE"]["net_debt"], D("46812"), D("0"), "HK$M")
check("26H1净借款", BS["26H1"]["net_debt"], D("47267"), D("0"), "HK$M")

# 26H1 借款细分与流动资金核平
LOANS_26H1 = D("25070") + D("13221")
LEASE_ASSET_TRANS_26H1 = D("15434")
LEASE_NO_TRANS_26H1 = D("9770")
check("26H1总借款三分闭合", LOANS_26H1 + LEASE_ASSET_TRANS_26H1 + LEASE_NO_TRANS_26H1, BS["26H1"]["tot_debt"], D("0"), "HK$M")
check("26H1契约口径净借款(剔无权经营租约)", BS["26H1"]["net_debt"] - LEASE_NO_TRANS_26H1, D("37497"), D("0"), "HK$M")
check("25YE契约口径净借款(剔无权经营租约)", BS["25YE"]["net_debt"] - D("10460"), D("36352"), D("0"), "HK$M")

LIQ_CCE_26H1 = D("7499")
LIQ_TD_26H1 = D("4814")
LIQ_BONDS_26H1 = D("3912")
LIQ_OTHER_26H1 = D("3")
check("26H1流动资金四项闭合", LIQ_CCE_26H1 + LIQ_TD_26H1 + LIQ_BONDS_26H1 + LIQ_OTHER_26H1, BS["26H1"]["liquid"], D("0"), "HK$M")
check("26H1可用无限制流动资金闭合", BS["26H1"]["liquid"] - D("3") - D("639") + D("7989"), BS["26H1"]["liq_avail"], D("0"), "HK$M")
check("25YE可用无限制流动资金重述核平(原25435-透支478)", D("25435") - D("478"), BS["25YE"]["liq_avail"], D("0"), "HK$M")
check("半年未动用承诺授信缩水", D("7989") - D("13149"), D("-5160"), D("0"), "HK$M")

# 商誉、联营与资本承诺
GOODWILL_TOTAL = D("7884") + D("3616") + D("115")
check("商誉净值闭合(25YE/26H1)", GOODWILL_TOTAL, D("11615"), D("0"), "HK$M")
check("26H1联营账面闭合(国航+国货航+非上市+商誉)", D("9645") + D("6462") + D("364") + D("2398"), BS["26H1"]["assoc"], D("0"), "HK$M")
check("26H1国航账面含商誉=12043M", D("9645") + D("2398"), D("12043"), D("0"), "HK$M")
COMMIT_TOTAL_26H1 = D("129601") + D("717") + D("12147") + D("916")
check("26H1资本承诺闭合", COMMIT_TOTAL_26H1, D("143381"), D("0"), "HK$M")
check("25YE资本承诺闭合", D("127700") + D("850") + D("8480") + D("664"), D("137694"), D("0"), "HK$M")

# 2026-11 新购 11 架 A330-900 目录价（HK$39,889M / US$5,114M）
ORDER_A330NEO_HKDM = D("39889")
check("承诺+新购目录价参考", COMMIT_TOTAL_26H1 + ORDER_A330NEO_HKDM, D("183270"), D("0"), "HK$M")

# ============================================================
# 4. 现金流与派息闭环（百万港元）
# ============================================================
CF = {
    "FY23": {"ocf": D("26408"), "capex": D("6801"), "loan_and_lease": D("16386"), "div_ord": D("0"),    "div_pref": D("1969"), "dps": D("0.43")},
    "FY24": {"ocf": D("23541"), "capex": D("9207"), "loan_and_lease": D("11812"), "div_ord": D("4056"), "div_pref": D("471"),  "dps": D("0.69")},
    "FY25": {"ocf": D("25381"), "capex": D("9830"), "loan_and_lease": D("19683"), "div_ord": D("4491"), "div_pref": D("0"),    "dps": D("0.84")},
    "25H1": {"ocf": D("11153"), "capex": D("4094"), "loan_and_lease": D("12547"), "div_ord": D("3155"), "div_pref": D("0"),    "dps": D("0.20")},
    "26H1": {"ocf": D("13673"), "capex": D("3707"), "loan_and_lease": D("7809"),  "div_ord": D("3892"), "div_pref": D("0"),    "dps": D("0.26")},
}
CF["TTM"] = {
    "ocf": CF["FY25"]["ocf"] - CF["25H1"]["ocf"] + CF["26H1"]["ocf"],
    "capex": CF["FY25"]["capex"] - CF["25H1"]["capex"] + CF["26H1"]["capex"],
    "loan_and_lease": CF["FY25"]["loan_and_lease"] - CF["25H1"]["loan_and_lease"] + CF["26H1"]["loan_and_lease"],
    "div_ord": CF["FY25"]["div_ord"] - CF["25H1"]["div_ord"] + CF["26H1"]["div_ord"],
    "dps": CF["FY25"]["dps"] - CF["25H1"]["dps"] + CF["26H1"]["dps"],
}
for k, c in CF.items():
    c["simple_fcf"] = c["ocf"] - c["capex"]

check("TTM OCF", CF["TTM"]["ocf"], D("27901"), D("0"), "HK$M")
check("TTM Capex", CF["TTM"]["capex"], D("9443"), D("0"), "HK$M")
check("TTM表观简化FCF", CF["TTM"]["simple_fcf"], D("18458"), D("0"), "HK$M")
LEASE_PRIN_PROXY = D("4300")    # 参照26H1一年内到期租赁负债 4,314M 条件代理
TRUE_FCF_TTM_PROXY = CF["TTM"]["simple_fcf"] - LEASE_PRIN_PROXY
check("TTM条件TrueFCF代理", TRUE_FCF_TTM_PROXY, D("14158"), D("0"), "HK$M")

TTM_DPS = CF["TTM"]["dps"]
check("TTM DPS=HK$0.90", TTM_DPS, D("0.90"), D("0"), "HKD")
ANNUAL_DIV_AT_CUR_SHARES = TTM_DPS * SHARES_TOTAL / D("1e6")
check("现股本下TTM年化派现", ANNUAL_DIV_AT_CUR_SHARES, D("5473.02"), D("0.05"), "HK$M")

# ============================================================
# 5. 现价估值、双上市联营剥壳与港股通税后股息率
# ============================================================
BVPS_26H1 = BS["26H1"]["eq_attr"] * D("1e6") / SHARES_TOTAL
PB_26H1 = PRICE_CX_HKD / BVPS_26H1
PE_TTM_REP = MCAP_HKDM / NP_ATTR["TTM"]
PE_TTM_UNDER = MCAP_HKDM / UNDERLYING["TTM"]
PE_FY25_REP = MCAP_HKDM / NP_ATTR["FY25"]
PE_FY25_UNDER = MCAP_HKDM / UNDERLYING["FY25"]

EV_HKDM = MCAP_HKDM + BS["26H1"]["net_debt"] + BS["26H1"]["nci"]
EV_EBITDA_EX_HAECO = EV_HKDM / EBITDA_CORE_EX_HAECO
EV_EBITDA_INCL_HAECO = EV_HKDM / EBITDA_CORE_INCL_HAECO
EV_EX_OPL_HKDM = MCAP_HKDM + (BS["26H1"]["net_debt"] - LEASE_NO_TRANS_26H1) + BS["26H1"]["nci"]

DIV_YIELD_TTM_GROSS = TTM_DPS / PRICE_CX_HKD * D("100")
DIV_YIELD_TTM_NET20 = DIV_YIELD_TTM_GROSS * D("0.80")
DIV_YIELD_FY25_GROSS = D("0.84") / PRICE_CX_HKD * D("100")
DIV_YIELD_FY25_NET20 = DIV_YIELD_FY25_GROSS * D("0.80")

# 上市联营盯市剥壳（2026-12-21）
CA_H_SHARES_HELD = D("2633725455")
CA_MKT_HKDM = CA_H_SHARES_HELD * PRICE_CA_H_HKD / D("1e6")
CA_GAP_VS_NBV_HKDM = CA_MKT_HKDM - D("12043")   # 若计入2,398M商誉的减值敞口参考

ACC_TOTAL_SHARES = D("12208881230")
ACC_MCAP_RMBM = ACC_TOTAL_SHARES * PRICE_ACC_A_RMB / D("1e6")
ACC_ECON_PCT = D("0.2101")
ACC_DIRECT_SHARES = D("1308823500")
ACC_DIRECT_PCT = ACC_DIRECT_SHARES / ACC_TOTAL_SHARES
ACC_MKT_2101_HKDM = ACC_MCAP_RMBM * ACC_ECON_PCT / HKD_CNY
ACC_MKT_DIRECT_HKDM = ACC_DIRECT_SHARES * PRICE_ACC_A_RMB / D("1e6") / HKD_CNY

TWO_ASSOC_MKT_2101 = CA_MKT_HKDM + ACC_MKT_2101_HKDM
TWO_ASSOC_PCT_OF_MCAP = TWO_ASSOC_MKT_2101 / MCAP_HKDM * D("100")
EX_ASSOC_MCAP_2101 = MCAP_HKDM - TWO_ASSOC_MKT_2101
EX_ASSOC_EQ_ALL_ASSOC = BS["26H1"]["eq_attr"] - BS["26H1"]["assoc"]        # 扣全部联营18,869M
EX_ASSOC_EQ_LISTED_ONLY = BS["26H1"]["eq_attr"] - D("12043") - D("6462")   # 仅扣两家上市联营账面18,505M
EX_ASSOC_PB_LISTED = EX_ASSOC_MCAP_2101 / EX_ASSOC_EQ_LISTED_ONLY
EX_ASSOC_PB_ALL = EX_ASSOC_MCAP_2101 / EX_ASSOC_EQ_ALL_ASSOC
EX_ASSOC_PE_UNDER = EX_ASSOC_MCAP_2101 / UNDERLYING_EX_ASSOC_TTM
EX_ASSOC_EV = EV_HKDM - TWO_ASSOC_MKT_2101
EX_ASSOC_EV_EBITDA = EX_ASSOC_EV / EBITDA_CORE_EX_HAECO

# 仅按直接持股10.72%国货航的保守剥壳口径
TWO_ASSOC_MKT_DIRECT = CA_MKT_HKDM + ACC_MKT_DIRECT_HKDM
EX_ASSOC_MCAP_DIRECT = MCAP_HKDM - TWO_ASSOC_MKT_DIRECT

# 26H1之后国航26Q2/26Q3滞后入表冲击（3个月滞后：国航26Q2 -40.00亿 RMB、26Q3 +2.71亿 RMB）
CA_26Q2_LAG_HKDM = D("-4000") * D("0.1285") / HKD_CNY
CA_26Q3_LAG_HKDM = D("271") * D("0.1285") / HKD_CNY

check("PB 26H1核验", PB_26H1, D("1.5292"), D("0.001"), "x")
check("TTM报表PE核验", PE_TTM_REP, D("6.61"), D("0.02"), "x")
check("TTM经常性PE核验", PE_TTM_UNDER, D("7.92"), D("0.02"), "x")
check("EV/CoreEBITDA(剔HAECO)", EV_EBITDA_EX_HAECO, D("5.30"), D("0.02"), "x")
check("税前TTM股息率%", DIV_YIELD_TTM_GROSS, D("6.17"), D("0.01"), "%")
check("港股通20%税后TTM股息率%", DIV_YIELD_TTM_NET20, D("4.93"), D("0.01"), "%")
check("国航盯市(HK$M)", CA_MKT_HKDM, D("9481.41"), D("0.05"), "HK$M")
check("国货航10.72%直接占比%", ACC_DIRECT_PCT * 100, D("10.72"), D("0.01"), "%")
check("双上市联营占市值%", TWO_ASSOC_PCT_OF_MCAP, D("23.25"), D("0.05"), "%")
check("纯主业隐含经常性PE", EX_ASSOC_PE_UNDER, D("6.70"), D("0.05"), "x")
check("纯主业隐含EV/EBITDA", EX_ASSOC_EV_EBITDA, D("4.50"), D("0.05"), "x")

# ============================================================
# 6. 两大条件反推敏感性矩阵（28位 Decimal）
# ============================================================
# 矩阵 A：净航油成本变动 × 客货运综合 Yield 变动（底座 TTM 经常性 11,204M，香港利得税 16.5% -> 留存 0.835）
FUEL_PASS_THROUGH = D("0.45")   # 条件假设：燃油附加费+套保综合缓冲 45%
AFTER_TAX_KEEP = D("1") - D("0.165")
fuel_deltas = [D("-0.25"), D("-0.15"), D("0"), D("0.15")]
yield_deltas = [D("-0.08"), D("-0.04"), D("0"), D("0.04")]

matrix_a = []
for fd in fuel_deltas:
    row = []
    for yd in yield_deltas:
        rev_impact = PASS_CARGO_REV_TTM * yd
        fuel_impact_unhedged = -FUEL_NET["TTM"] * fd
        fuel_impact_hedged = fuel_impact_unhedged * (D("1") - FUEL_PASS_THROUGH)
        np_hedged = UNDERLYING["TTM"] + (rev_impact + fuel_impact_hedged) * AFTER_TAX_KEEP
        np_unhedged = UNDERLYING["TTM"] + (rev_impact + fuel_impact_unhedged) * AFTER_TAX_KEEP
        pe_hedged = (MCAP_HKDM / np_hedged) if np_hedged > 0 else None
        pe_unhedged = (MCAP_HKDM / np_unhedged) if np_unhedged > 0 else None
        row.append({
            "fuel_chg_pct": R(fd * 100, 0),
            "yield_chg_pct": R(yd * 100, 0),
            "np_hedged_hkdb": R(np_hedged / 100, 2),
            "pe_hedged": R(pe_hedged, 2) if pe_hedged else "亏损",
            "np_unhedged_hkdb": R(np_unhedged / 100, 2),
            "pe_unhedged": R(pe_unhedged, 2) if pe_unhedged else "亏损",
        })
    matrix_a.append(row)

# 矩阵 A 基准格校验
check("矩阵A基准格(0%,0%)等于TTM经常性", D(matrix_a[2][2]["np_hedged_hkdb"]), UNDERLYING["TTM"] / 100, D("0.01"), "亿港元")

# 矩阵 B：稳态 OCF × 十年换代期年度 Capex 对 TTM 派息（HK$54.73 亿）覆盖压力
ocf_levels = [D("20000"), D("25000"), D("30000"), D("35000")]
capex_levels = [D("8000"), D("13000"), D("18000"), D("23000")]
matrix_b = []
for ocf in ocf_levels:
    row = []
    for cx in capex_levels:
        true_fcf = ocf - cx - LEASE_PRIN_PROXY
        cov = true_fcf / ANNUAL_DIV_AT_CUR_SHARES
        gap = true_fcf - ANNUAL_DIV_AT_CUR_SHARES
        row.append({
            "ocf_hkdb": R(ocf / 100, 0),
            "capex_hkdb": R(cx / 100, 0),
            "true_fcf_hkdb": R(true_fcf / 100, 2),
            "div_coverage_x": R(cov, 2),
            "gap_hkdb": R(gap / 100, 2),
        })
    matrix_b.append(row)

check("矩阵B(250,180)TrueFCF=27亿", D(matrix_b[1][2]["true_fcf_hkdb"]), D("27.00"), D("0.01"), "亿港元")
check("矩阵B(250,230)TrueFCF=-23亿", D(matrix_b[1][3]["true_fcf_hkdb"]), D("-23.00"), D("0.01"), "亿港元")

# ============================================================
# 7. 输出结构化 JSON
# ============================================================
passed_cnt = sum(1 for c in checks if c["passed"])
failed_cnt = len(checks) - passed_cnt

out = {
    "meta": {
        "company": "国泰航空有限公司 (Cathay Pacific Airways Limited)",
        "ticker": "00293.HK",
        "setup_date": SETUP_DATE,
        "valuation_date": VALUATION_DATE,
        "stock_connect_effective": "2026-10-13",
        "tax_note": "香港本地注册非红筹公司，香港股息预扣税0%，内地个人经港股通实扣20%",
        "fx_safe_20261221": {
            "HKD_CNY": str(HKD_CNY),
            "USD_CNY": str(USD_CNY),
            "SGD_CNY": str(SGD_CNY),
            "EUR_CNY": str(EUR_CNY),
            "JPY100_CNY": str(JPY100_CNY),
        },
        "checks_passed": passed_cnt,
        "checks_failed": failed_cnt,
        "checks_total": len(checks),
    },
    "market_and_shares": {
        "close_hkd": R(PRICE_CX_HKD, 3),
        "prev_close_hkd": R(PRICE_CX_PREV_HKD, 3),
        "close_rmb": R(PRICE_CX_RMB, 4),
        "unadj_52w_high_hkd": R(CX_52W_HIGH, 3),
        "unadj_52w_low_hkd": R(CX_52W_LOW, 3),
        "shares_total": str(SHARES_TOTAL),
        "treasury_shares": str(TREASURY_SHARES),
        "mcap_hkdb": R(MCAP_HKDM / 100, 2),
        "mcap_rmbb": R(MCAP_RMBM / 100, 2),
        "qatar_buyback_shares": str(QATAR_BUYBACK),
        "qatar_buyback_cost_hkdb": R(QATAR_COST_HKDM / 100, 2),
        "swire_current_shares": str(SWIRE_CURRENT),
        "swire_current_pct": R(SWIRE_PCT, 2),
        "swire_total_sold_2026": str(SWIRE_TOTAL_SOLD),
        "swire_gross_proceeds_2026_est_hkdb": R(SWIRE_GROSS_SUM_M / 100, 2),
        "air_china_holds_shares": str(CA_HOLDS_CX),
        "air_china_holds_pct": R(CA_PCT, 2),
        "public_float_shares": str(PUBLIC_CURRENT),
        "public_float_pct": R(PUBLIC_PCT, 2),
    },
    "income_statement_hkdm": {
        "revenue": {k: str(v) for k, v in REV.items()},
        "fuel_gross": {k: str(v) for k, v in FUEL_GROSS.items()},
        "fuel_hedge_loss_pos": {k: str(v) for k, v in FUEL_HEDGE.items()},
        "fuel_net": {k: str(v) for k, v in FUEL_NET.items()},
        "op_before_nr": {k: str(v) for k, v in OP_BEFORE_NR.items()},
        "segment_ebit_before_nr": {k: {sk: str(sv) for sk, sv in d.items()} for k, d in SEG_EBIT.items()},
        "da_total": {k: str(v) for k, v in DA.items()},
        "ebitda_core_ttm_incl_haeco": str(EBITDA_CORE_INCL_HAECO),
        "ebitda_core_ttm_ex_haeco": str(EBITDA_CORE_EX_HAECO),
        "ebitda_core_fy25_ex_haeco": str(EBITDA_FY25_EX_HAECO),
        "np_attr_total": {k: str(v) for k, v in NP_ATTR.items()},
        "pref_div": {k: str(v) for k, v in PREF_DIV.items()},
        "np_attr_ordinary": {k: str(v) for k, v in NP_ORD.items()},
        "underlying_profit": {k: str(v) for k, v in UNDERLYING.items()},
        "assoc_pat": {k: str(v) for k, v in ASSOC_PAT.items()},
        "underlying_ex_assoc_ttm": str(UNDERLYING_EX_ASSOC_TTM),
        "ttm_underlying_vs_reported_pct": R(NR_GAP_PCT, 2),
        "pass_cargo_rev_ttm": str(PASS_CARGO_REV_TTM),
        "air_china_26q2_lag_hkdm": R(CA_26Q2_LAG_HKDM, 2),
        "air_china_26q3_lag_hkdm": R(CA_26Q3_LAG_HKDM, 2),
    },
    "balance_sheet_hkdm": {
        k: {sk: str(sv) for sk, sv in b.items()} for k, b in BS.items()
    },
    "cash_flow_hkdm": {
        k: {sk: str(sv) for sk, sv in c.items()} for k, c in CF.items()
    },
    "valuation_and_sotp": {
        "bvps_26h1_hkd": R(BVPS_26H1, 4),
        "pb_26h1": R(PB_26H1, 4),
        "pe_ttm_reported": R(PE_TTM_REP, 2),
        "pe_ttm_underlying": R(PE_TTM_UNDER, 2),
        "pe_fy25_reported": R(PE_FY25_REP, 2),
        "pe_fy25_underlying": R(PE_FY25_UNDER, 2),
        "ev_hkdb": R(EV_HKDM / 100, 2),
        "ev_ebitda_ttm_ex_haeco": R(EV_EBITDA_EX_HAECO, 2),
        "ev_ebitda_ttm_incl_haeco": R(EV_EBITDA_INCL_HAECO, 2),
        "div_yield_ttm_gross_pct": R(DIV_YIELD_TTM_GROSS, 2),
        "div_yield_ttm_net20_pct": R(DIV_YIELD_TTM_NET20, 2),
        "div_yield_fy25_gross_pct": R(DIV_YIELD_FY25_GROSS, 2),
        "div_yield_fy25_net20_pct": R(DIV_YIELD_FY25_NET20, 2),
        "annual_div_cur_shares_hkdb": R(ANNUAL_DIV_AT_CUR_SHARES / 100, 2),
        "true_fcf_ttm_proxy_hkdb": R(TRUE_FCF_TTM_PROXY / 100, 2),
        "air_china_mkt_hkdb": R(CA_MKT_HKDM / 100, 2),
        "air_china_nbv_minus_mkt_hkdb": R(CA_GAP_VS_NBV_HKDM / 100, 2),
        "acc_mcap_rmbb": R(ACC_MCAP_RMBM / 100, 2),
        "acc_2101_mkt_hkdb": R(ACC_MKT_2101_HKDM / 100, 2),
        "acc_1072_direct_mkt_hkdb": R(ACC_MKT_DIRECT_HKDM / 100, 2),
        "two_assoc_2101_mkt_hkdb": R(TWO_ASSOC_MKT_2101 / 100, 2),
        "two_assoc_pct_of_mcap": R(TWO_ASSOC_PCT_OF_MCAP, 2),
        "ex_assoc_mcap_2101_hkdb": R(EX_ASSOC_MCAP_2101 / 100, 2),
        "ex_assoc_mcap_direct_hkdb": R(EX_ASSOC_MCAP_DIRECT / 100, 2),
        "ex_assoc_pb_listed_only": R(EX_ASSOC_PB_LISTED, 2),
        "ex_assoc_pb_all_assoc": R(EX_ASSOC_PB_ALL, 2),
        "ex_assoc_pe_underlying": R(EX_ASSOC_PE_UNDER, 2),
        "ex_assoc_ev_hkdb": R(EX_ASSOC_EV / 100, 2),
        "ex_assoc_ev_ebitda_ex_haeco": R(EX_ASSOC_EV_EBITDA, 2),
    },
    "matrix_a_fuel_x_yield": matrix_a,
    "matrix_b_ocf_x_capex": matrix_b,
    "checks": checks,
}

out_path = Path(__file__).with_name("国泰航空_立项复算_20261222.json")
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE: {passed_cnt}/{len(checks)} passed, {failed_cnt} failed -> {out_path}")
if failed_cnt > 0:
    raise SystemExit(1)
