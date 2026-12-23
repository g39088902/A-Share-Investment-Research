#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
港铁公司（00066.HK）立项复算脚本（28位 Decimal 精度）
估值截面：2026-12-23 全日收盘（腾讯接口）+ 同日中国货币网（CFETS）官方人民币汇率中间价
输出：港铁公司_立项复算_20261223.json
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


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0"), unit: str = ""):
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
# 模块 1：行情、汇率、股本与筹码锚（2026-12-23 全日收盘）
# ============================================================
VALUATION_DATE = "2026-12-23"
SETUP_DATE = "2026-12-23"

FX = {
    "HKD_CNY": D("0.85629"),
    "USD_CNY": D("6.7081"),
    "EUR_CNY": D("7.1768"),
    "AUD_CNY": D("4.3619"),
    "GBP_CNY": D("8.5807"),
    "JPY100_CNY": D("4.1493"),
    "SGD_CNY": D("5.1557"),
}
USD_HKD_IMPLIED = FX["USD_CNY"] / FX["HKD_CNY"]

PRICE_HKD = D("31.100")
PRICE_PREV_HKD = D("30.980")
PRICE_RMB = PRICE_HKD * FX["HKD_CNY"]
HIGH_52W_INTRADAY = D("37.880")   # 2026-02-26
LOW_52W_INTRADAY = D("29.580")    # 2026-01-02
HIGH_52W_CLOSE = D("37.540")      # 2026-02-24
LOW_52W_CLOSE = D("29.800")       # 2025-12-31
MULTI_YR_HIGH = D("55.750")       # 2019-07
MULTI_YR_LOW = D("23.050")        # 2024-04

DD_52W_INTRADAY_PCT = (PRICE_HKD / HIGH_52W_INTRADAY - 1) * D("100")
DD_52W_CLOSE_PCT = (PRICE_HKD / HIGH_52W_CLOSE - 1) * D("100")
REBOUND_52W_LOW_PCT = (PRICE_HKD / LOW_52W_INTRADAY - 1) * D("100")
check("距52周盘中高点回撤%", DD_52W_INTRADAY_PCT, D("-17.90"), D("0.01"), "%")
check("距52周收盘高点回撤%", DD_52W_CLOSE_PCT, D("-17.16"), D("0.01"), "%")

# 股本与筹码（2026-11 证券变动月报表 p.2 & 2026 中期报告 p.40/42/56）
SHARES_TOTAL = D("6224823171")
TREASURY_SHARES = D("0")
ES_UNVESTED_26AGM = D("11445230")      # 2026 AGM 投票公告注(3) 激励信托未归属股
FSI_SHARES = D("4634173932")           # 26IR p.40 财政司司长法团（代特区政府）
FSI_PCT = FSI_SHARES / SHARES_TOTAL * D("100")
EXCHANGE_FUND_PCT = D("0.16")          # 26IR p.40 金管局外汇基金约 0.16%
PUBLIC_PCT_EX_EF = D("100") - FSI_PCT - EXCHANGE_FUND_PCT
PUBLIC_SHARES_EST = SHARES_TOTAL * PUBLIC_PCT_EX_EF / D("100")
check("FSI持股占比=74.45%", FSI_PCT, D("74.45"), D("0.01"), "%")
check("公众流通占比≈25.39%", PUBLIC_PCT_EX_EF, D("25.39"), D("0.01"), "%")

MCAP_HKDM = SHARES_TOTAL * PRICE_HKD / D("1e6")
MCAP_RMBM = MCAP_HKDM * FX["HKD_CNY"]
PUBLIC_MCAP_HKDM = PUBLIC_SHARES_EST * PRICE_HKD / D("1e6")
check("总市值(百万港元)=193592.00", MCAP_HKDM, D("193592.00"), D("0.05"), "HK$M")
check("总市值折人民币(亿元)≈1657.71", MCAP_RMBM / D("100"), D("1657.71"), D("0.05"), "亿元")

# 股息锚（香港本地注册非红筹，港股通个人实扣 20%）
DPS_INTERIM = D("0.42")
DPS_FINAL = D("0.89")
DPS_ANNUAL = DPS_INTERIM + DPS_FINAL
DIV_CASH_FY25 = D("8155")              # 25AR_Ann p.46 / 26IR Note 9: 2,614 + 5,541 = 8,155
check("全年DPS=HK$1.31", DPS_ANNUAL, D("1.31"), D("0"), "HK$")
check("26IR中期+末期股息合计=8155M", D("2614") + D("5541"), DIV_CASH_FY25, D("0"), "HK$M")
check("按总股本核验年派现(百万港元)", SHARES_TOTAL * DPS_ANNUAL / D("1e6"), DIV_CASH_FY25, D("1"), "HK$M")
DIV_YIELD_PRETAX = DPS_ANNUAL / PRICE_HKD * D("100")
DIV_YIELD_SC_NET = DIV_YIELD_PRETAX * D("0.80")   # 港股通个人 20% 所得税
check("税前静态股息率≈4.21%", DIV_YIELD_PRETAX, D("4.21"), D("0.01"), "%")
check("港股通20%税后股息率≈3.37%", DIV_YIELD_SC_NET, D("3.37"), D("0.01"), "%")

# 同业收盘快照（2026-12-23 全日收盘，腾讯接口）
PEERS_SNAPSHOT = {
    "HK_Utilities": {
        "00002.HK_中电控股": {"price_hkd": "76.550", "pe_ttm_ref": "18.48", "mcap_hkdb": "1934.00"},
        "00003.HK_香港中华煤气": {"price_hkd": "7.215", "pe_ttm_ref": "23.67", "mcap_hkdb": "1346.31"},
        "00006.HK_电能实业": {"price_hkd": "64.500", "pe_ttm_ref": "22.04", "mcap_hkdb": "1374.56"},
        "01038.HK_长江基建集团": {"price_hkd": "71.200", "pe_ttm_ref": "21.71", "mcap_hkdb": "1793.96"},
    },
    "HK_Landlords_Developers": {
        "00823.HK_领展房产基金": {"price_hkd": "39.380", "pe_ttm_ref": "-13.77", "mcap_hkdb": "1018.35"},
        "00016.HK_新鸿基地产": {"price_hkd": "105.600", "pe_ttm_ref": "14.28", "mcap_hkdb": "3060.06"},
        "01113.HK_长实集团": {"price_hkd": "50.700", "pe_ttm_ref": "16.36", "mcap_hkdb": "1774.39"},
        "01972.HK_太古地产": {"price_hkd": "24.500", "pe_ttm_ref": "-92.01", "mcap_hkdb": "1410.58"},
        "01997.HK_九龙仓置业": {"price_hkd": "32.820", "pe_ttm_ref": "-23.41", "mcap_hkdb": "996.49"},
    },
    "Mainland_Rail_Infra": {
        "601816.SH_京沪高铁": {"price_rmb": "5.47", "pe_ttm_ref": "19.70", "pb_ref": "1.28", "mcap_rmbb": "2676.23"},
        "00525.HK_广深铁路H": {"price_hkd": "2.120", "pe_ttm_ref": "9.47", "mcap_hkdb": "149.48"},
        "001965.SZ_招商公路": {"price_rmb": "10.73", "pe_ttm_ref": "15.81", "pb_ref": "1.04", "mcap_rmbb": "729.11"},
    },
}

# ============================================================
# 模块 2：FY23–TTM(26H1) 利润表与分部拆桥（百万港元 HK$M）
# ============================================================
PERIODS = ["FY23", "FY24", "FY25", "25H1", "26H1"]

REV_HK_TRANS = {"FY23": D("20131"), "FY24": D("23013"), "FY25": D("23595"), "25H1": D("11509"), "26H1": D("11850")}
REV_HK_SC    = {"FY23": D("5117"),  "FY24": D("5343"),  "FY25": D("5345"),  "25H1": D("2621"),  "26H1": D("2615")}
REV_HK_PROP  = {"FY23": D("5079"),  "FY24": D("5379"),  "FY25": D("5067"),  "25H1": D("2657"),  "26H1": D("2593")}
REV_ML_INTL  = {"FY23": D("25955"), "FY24": D("25467"), "FY25": D("20686"), "25H1": D("10183"), "26H1": D("8845")}
REV_OTHER    = {"FY23": D("700"),   "FY24": D("809"),   "FY25": D("758"),   "25H1": D("376"),   "26H1": D("328")}
REV_ML_PD    = {"FY23": D("0"),     "FY24": D("0"),     "FY25": D("14"),    "25H1": D("14"),    "26H1": D("0")}
REV_TOTAL    = {"FY23": D("56982"), "FY24": D("60011"), "FY25": D("55465"), "25H1": D("27360"), "26H1": D("26231")}

for k in PERIODS:
    check(f"{k}总营收分项闭合", REV_HK_TRANS[k] + REV_HK_SC[k] + REV_HK_PROP[k] + REV_ML_INTL[k] + REV_OTHER[k] + REV_ML_PD[k], REV_TOTAL[k], D("0"), "HK$M")

def ttm(d: dict[str, Decimal]) -> Decimal:
    val = d["FY25"] - d["25H1"] + d["26H1"]
    d["TTM"] = val
    return val

for d in [REV_HK_TRANS, REV_HK_SC, REV_HK_PROP, REV_ML_INTL, REV_OTHER, REV_ML_PD, REV_TOTAL]:
    ttm(d)

check("TTM总营收=54336", REV_TOTAL["TTM"], D("54336"), D("0"), "HK$M")
check("TTM营收分项闭合", REV_HK_TRANS["TTM"] + REV_HK_SC["TTM"] + REV_HK_PROP["TTM"] + REV_ML_INTL["TTM"] + REV_OTHER["TTM"] + REV_ML_PD["TTM"], REV_TOTAL["TTM"], D("0"), "HK$M")
check("FY25总营收YoY%=-7.6%", (REV_TOTAL["FY25"] / REV_TOTAL["FY24"] - 1) * 100, D("-7.6"), D("0.1"), "%")
check("26H1总营收YoY%=-4.1%", (REV_TOTAL["26H1"] / REV_TOTAL["25H1"] - 1) * 100, D("-4.1"), D("0.1"), "%")

# 经常性经营利润（EBITDA前）
OPEX_REC     = {"FY23": D("-41659"), "FY24": D("-42104"), "FY25": D("-37750"), "25H1": D("-18512"), "26H1": D("-17277")}
OPEX_ML_PD   = {"FY23": D("-13"),    "FY24": D("-3"),     "FY25": D("-5"),     "25H1": D("-10"),    "26H1": D("-1")}
EBITDA_REC   = {"FY23": D("15323"),  "FY24": D("17907"),  "FY25": D("17701"),  "25H1": D("8834"),   "26H1": D("8954")}
EBITDA_ML_PD = {"FY23": D("-13"),    "FY24": D("-3"),     "FY25": D("9"),      "25H1": D("4"),      "26H1": D("-1")}
EBITDA_PRE_PD = {"FY23": D("15310"), "FY24": D("17904"),  "FY25": D("17710"),  "25H1": D("8838"),   "26H1": D("8953")}

for k in PERIODS:
    rec_rev = REV_TOTAL[k] - REV_ML_PD[k]
    check(f"{k}经常性EBITDA闭合", rec_rev + OPEX_REC[k], EBITDA_REC[k], D("0"), "HK$M")
    check(f"{k}内地物发EBITDA闭合", REV_ML_PD[k] + OPEX_ML_PD[k], EBITDA_ML_PD[k], D("0"), "HK$M")
    check(f"{k}含内地物发EBITDA闭合", EBITDA_REC[k] + EBITDA_ML_PD[k], EBITDA_PRE_PD[k], D("0"), "HK$M")

for d in [OPEX_REC, OPEX_ML_PD, EBITDA_REC, EBITDA_ML_PD, EBITDA_PRE_PD]:
    ttm(d)
check("TTM经常性EBITDA=17821", EBITDA_REC["TTM"], D("17821"), D("0"), "HK$M")
check("TTM含内地物发EBITDA=17825", EBITDA_PRE_PD["TTM"], D("17825"), D("0"), "HK$M")

# 香港物业发展税前利润、投资物业公允变动、D&A、VAP、联营合营、利息、税项
HK_PD_PBT   = {"FY23": D("2329"),  "FY24": D("12185"), "FY25": D("13212"), "25H1": D("6594"),  "26H1": D("14595")}
IP_FV_PRETAX = {"FY23": D("1386"), "FY24": D("-1703"), "FY25": D("-2060"), "25H1": D("-1224"), "26H1": D("205")}
DA          = {"FY23": D("-6105"), "FY24": D("-6144"), "FY25": D("-6396"), "25H1": D("-3099"), "26H1": D("-3374")}
ONEROUS     = {"FY23": D("-1022"), "FY24": D("0"),     "FY25": D("0"),     "25H1": D("0"),     "26H1": D("0")}
VAP         = {"FY23": D("-2355"), "FY24": D("-3025"), "FY25": D("-3330"), "25H1": D("-1534"), "26H1": D("-1706")}
ASSOC_JV    = {"FY23": D("1259"),  "FY24": D("1340"),  "FY25": D("787"),   "25H1": D("601"),   "26H1": D("771")}
PBIT        = {"FY23": D("10802"), "FY24": D("20557"), "FY25": D("19923"), "25H1": D("10176"), "26H1": D("19444")}
FIN_CHARGES = {"FY23": D("-1139"), "FY24": D("-1032"), "FY25": D("-1006"), "25H1": D("-620"),  "26H1": D("112")}
PBT         = {"FY23": D("9663"),  "FY24": D("19525"), "FY25": D("18917"), "25H1": D("9556"),  "26H1": D("19556")}
TAX         = {"FY23": D("-1575"), "FY24": D("-3458"), "FY25": D("-3359"), "25H1": D("-1734"), "26H1": D("-2937")}
NP_TOTAL    = {"FY23": D("8088"),  "FY24": D("16067"), "FY25": D("15558"), "25H1": D("7822"),  "26H1": D("16619")}
NP_PERP     = {"FY23": D("0"),     "FY24": D("0"),     "FY25": D("636"),   "25H1": D("24"),    "26H1": D("618")}
NP_NCI      = {"FY23": D("304"),   "FY24": D("295"),   "FY25": D("245"),   "25H1": D("89"),    "26H1": D("129")}
NP_ATTR     = {"FY23": D("7784"),  "FY24": D("15772"), "FY25": D("14677"), "25H1": D("7709"),  "26H1": D("15872")}

for k in PERIODS:
    check(f"{k}PBIT闭合", EBITDA_PRE_PD[k] + HK_PD_PBT[k] + IP_FV_PRETAX[k] + DA[k] + ONEROUS[k] + VAP[k] + ASSOC_JV[k], PBIT[k], D("0"), "HK$M")
    check(f"{k}PBT闭合", PBIT[k] + FIN_CHARGES[k], PBT[k], D("0"), "HK$M")
    check(f"{k}净利润闭合", PBT[k] + TAX[k], NP_TOTAL[k], D("0"), "HK$M")
    check(f"{k}归母闭合", NP_TOTAL[k] - NP_PERP[k] - NP_NCI[k], NP_ATTR[k], D("0"), "HK$M")

for d in [HK_PD_PBT, IP_FV_PRETAX, DA, ONEROUS, VAP, ASSOC_JV, PBIT, FIN_CHARGES, PBT, TAX, NP_TOTAL, NP_PERP, NP_NCI, NP_ATTR]:
    ttm(d)

# 26H1 Note 7 利息与财务费用精确勾稽
NOTE7_INT_GROSS_FX = D("1899") + D("336") + D("16") + D("43") + D("-22")
check("26H1 Note7毛利息+汇兑=2272", NOTE7_INT_GROSS_FX, D("2272"), D("0"), "HK$M")
NOTE7_DERIV = D("-375")
NOTE7_CAP_INT = D("-793")
NOTE7_INT_INC = D("-1216")
NOTE7_NET_EXP = NOTE7_INT_GROSS_FX + NOTE7_DERIV + NOTE7_CAP_INT + NOTE7_INT_INC
check("26H1 Note7净财务费用=-112(收益+112)", NOTE7_NET_EXP, D("-112"), D("0"), "HK$M")

# 归母三大支柱拆解
REC_HK       = {"FY23": D("4940"), "FY24": D("5981"), "FY25": D("4962"), "25H1": D("2973"), "26H1": D("2917")}
REC_EX_HK    = {"FY23": D("-659"), "FY24": D("1229"), "FY25": D("691"),  "25H1": D("418"),  "26H1": D("517")}
REC_PROFIT   = {"FY23": D("4281"), "FY24": D("7210"), "FY25": D("5653"), "25H1": D("3391"), "26H1": D("3434")}
PD_HK        = {"FY23": D("2035"), "FY24": D("10235"), "FY25": D("11066"), "25H1": D("5530"), "26H1": D("12223")}
PD_ML        = {"FY23": D("48"),   "FY24": D("30"),    "FY25": D("18"),    "25H1": D("12"),   "26H1": D("10")}
PD_PROFIT    = {"FY23": D("2083"), "FY24": D("10265"), "FY25": D("11084"), "25H1": D("5542"), "26H1": D("12233")}
UNDERLYING   = {"FY23": D("6364"), "FY24": D("17475"), "FY25": D("16737"), "25H1": D("8933"), "26H1": D("15667")}
IP_FV_POSTAX = {"FY23": D("1420"), "FY24": D("-1703"), "FY25": D("-2060"), "25H1": D("-1224"), "26H1": D("205")}

for k in PERIODS:
    check(f"{k}经常性归母闭合", REC_HK[k] + REC_EX_HK[k], REC_PROFIT[k], D("0"), "HK$M")
    check(f"{k}物发税后闭合", PD_HK[k] + PD_ML[k], PD_PROFIT[k], D("0"), "HK$M")
    check(f"{k}Underlying闭合", REC_PROFIT[k] + PD_PROFIT[k], UNDERLYING[k], D("0"), "HK$M")
    check(f"{k}三大支柱=报表归母", UNDERLYING[k] + IP_FV_POSTAX[k], NP_ATTR[k], D("0"), "HK$M")

for d in [REC_HK, REC_EX_HK, REC_PROFIT, PD_HK, PD_ML, PD_PROFIT, UNDERLYING, IP_FV_POSTAX]:
    ttm(d)

check("TTM经常性归母=5696", REC_PROFIT["TTM"], D("5696"), D("0"), "HK$M")
check("TTM物发税后=17775", PD_PROFIT["TTM"], D("17775"), D("0"), "HK$M")
check("TTM Underlying=23471", UNDERLYING["TTM"], D("23471"), D("0"), "HK$M")
check("TTM报表归母=22840", NP_ATTR["TTM"], D("22840"), D("0"), "HK$M")
PD_SHARE_TTM_PCT = PD_PROFIT["TTM"] / NP_ATTR["TTM"] * D("100")
check("TTM物发占报表归母%=77.82%", PD_SHARE_TTM_PCT, D("77.82"), D("0.01"), "%")
check("FY24投资物业公允拆解闭合", D("-3821") + D("2118"), IP_FV_POSTAX["FY24"], D("0"), "HK$M")
check("FY25投资物业公允拆解闭合", D("-3538") + D("1478"), IP_FV_POSTAX["FY25"], D("0"), "HK$M")
check("26H1投资物业公允拆解闭合(HK+ML)", D("358") + D("-153"), IP_FV_POSTAX["26H1"], D("0"), "HK$M")

# 分部 EBIT（经常性）
EBIT_HK_TRANS = {"FY23": D("-1111"), "FY24": D("-63"),   "FY25": D("-254"), "25H1": D("98"),   "26H1": D("-141")}
EBIT_HK_SC    = {"FY23": D("3792"),  "FY24": D("3773"),  "FY25": D("3660"), "25H1": D("1798"), "26H1": D("1755")}
EBIT_HK_PROP  = {"FY23": D("3999"),  "FY24": D("4169"),  "FY25": D("3821"), "25H1": D("2084"), "26H1": D("2011")}
EBIT_ML_INTL  = {"FY23": D("524"),   "FY24": D("1223"),  "FY25": D("1198"), "25H1": D("409"),  "26H1": D("430")}
EBIT_OTHER_PS = {"FY23": D("-341"),  "FY24": D("-364"),  "FY25": D("-450"), "25H1": D("-188"), "26H1": D("-181")}
EBIT_REC_TOT  = {"FY23": D("8122"),  "FY24": D("10078"), "FY25": D("8762"), "25H1": D("4802"), "26H1": D("4645")}

for k in PERIODS:
    check(f"{k}经常性总EBIT闭合", EBIT_HK_TRANS[k] + EBIT_HK_SC[k] + EBIT_HK_PROP[k] + EBIT_ML_INTL[k] + EBIT_OTHER_PS[k] + ASSOC_JV[k], EBIT_REC_TOT[k], D("0"), "HK$M")
for d in [EBIT_HK_TRANS, EBIT_HK_SC, EBIT_HK_PROP, EBIT_ML_INTL, EBIT_OTHER_PS, EBIT_REC_TOT]:
    ttm(d)
check("TTM HK客运EBIT=-493(连亏)", EBIT_HK_TRANS["TTM"], D("-493"), D("0"), "HK$M")
check("TTM HK车站商务EBIT=3617", EBIT_HK_SC["TTM"], D("3617"), D("0"), "HK$M")
check("TTM HK收租管理EBIT=3748", EBIT_HK_PROP["TTM"], D("3748"), D("0"), "HK$M")

# 26H1 分部税前闭合校验（26IR Note 3 p.49）
check("26H1 HK客运D&A+VAP闭合", D("4056") - D("2830") - D("1367"), D("-141"), D("0"), "HK$M")
check("26H1 HK车站商务D&A+VAP闭合", D("2242") - D("151") - D("336"), D("1755"), D("0"), "HK$M")
check("26H1 HK物业租赁D&A+VAP闭合", D("2026") - D("12") - D("3"), D("2011"), D("0"), "HK$M")
check("26H1 联营合营拆分闭合(ML/Intl+Other)", D("540") + D("231"), D("771"), D("0"), "HK$M")

# 永续债满年化分派校验（2025-06-25 OC/PS Series 222 & 223）
PERP_S222_USD = D("1500")   # 4.875% NC5.5 (2030-12-24 First Reset, 2035-12-24 +25bp, 2050-12-24 +100bp)
PERP_S223_USD = D("1500")   # 5.625% NC10.5 (2035-12-24 First Reset +25bp, 2055-12-24 +100bp)
PERP_COUPON_USD = PERP_S222_USD * D("0.04875") + PERP_S223_USD * D("0.05625")
PERP_COUPON_HKD_IMPLIED = PERP_COUPON_USD * USD_HKD_IMPLIED
check("永续债年化美元分派=US$157.5M", PERP_COUPON_USD, D("157.5"), D("0.01"), "US$M")
check("永续债年化港元分派≈HK$1234M", PERP_COUPON_HKD_IMPLIED, D("1234"), D("5"), "HK$M")
# Note 26H1 实际归属永续债持有人利润 618M * 2 = 1236M（接近 7.85 港元兑美元汇率折算）
check("26H1永续分派年化(618×2)=1236M", D("618") * 2, D("1236"), D("0"), "HK$M")

# ============================================================
# 模块 3：23YE–26H1 资产负债表、四层净债/真杠杆与两颗现金雷
# ============================================================
BS_DATES = ["23YE", "24YE", "25YE", "26H1"]
TOT_ASSETS = {"23YE": D("346426"), "24YE": D("367499"), "25YE": D("398938"), "26H1": D("492338")}
TOT_LIAB   = {"23YE": D("167570"), "24YE": D("181366"), "25YE": D("182543"), "26H1": D("263880")}
NET_ASSETS = {"23YE": D("178856"), "24YE": D("186133"), "25YE": D("216395"), "26H1": D("228458")}
EQ_ATTR    = {"23YE": D("178344"), "24YE": D("185625"), "25YE": D("192215"), "26H1": D("204274")}
EQ_PERP    = {"23YE": D("0"),      "24YE": D("0"),      "25YE": D("23496"),  "26H1": D("23496")}
EQ_NCI     = {"23YE": D("512"),    "24YE": D("508"),    "25YE": D("684"),    "26H1": D("688")}

for k in BS_DATES:
    check(f"{k}资产-负债=净资产", TOT_ASSETS[k] - TOT_LIAB[k], NET_ASSETS[k], D("0"), "HK$M")
    check(f"{k}总权益分项闭合", EQ_ATTR[k] + EQ_PERP[k] + EQ_NCI[k], NET_ASSETS[k], D("0"), "HK$M")

# 26H1 & 25YE 资产分项完全闭合
ASSETS_26H1 = D("93603") + D("112411") + D("42088") + D("7") + D("22357") + D("43378") + D("98") + D("14435") + D("530") + D("17973") + D("4164") + D("2178") + D("3249") + D("15524") + D("6346") + D("113997")
check("26H1资产分项闭合", ASSETS_26H1, TOT_ASSETS["26H1"], D("0"), "HK$M")
ASSETS_25YE = D("93188") + D("110862") + D("41654") + D("7") + D("17879") + D("43054") + D("138") + D("13614") + D("509") + D("7276") + D("2862") + D("1691") + D("3021") + D("13562") + D("5379") + D("44242")
check("25YE资产分项闭合", ASSETS_25YE, TOT_ASSETS["25YE"], D("0"), "HK$M")

# 26H1 & 25YE 负债分项完全闭合
LIAB_26H1 = D("16") + D("57217") + D("4056") + D("2777") + D("170339") + D("9839") + D("2391") + D("129") + D("17116")
check("26H1负债分项闭合", LIAB_26H1, TOT_LIAB["26H1"], D("0"), "HK$M")
LIAB_25YE = D("49") + D("58824") + D("1850") + D("3655") + D("88874") + D("9886") + D("2401") + D("125") + D("16879")
check("25YE负债分项闭合", LIAB_25YE, TOT_LIAB["25YE"], D("0"), "HK$M")

# 关键单项
CASH       = {"23YE": D("22375"), "24YE": D("27886"), "25YE": D("44242"), "26H1": D("113997")}
SEC_INV    = {"23YE": D("862"),   "24YE": D("1952"),  "25YE": D("7276"),  "26H1": D("17973")}
GROSS_DEBT = {"23YE": D("59491"), "24YE": D("77568"), "25YE": D("88923"), "26H1": D("170355")}  # 短借+长借债
CONC_OBL   = {"23YE": D("10059"), "24YE": D("9969"),  "25YE": D("9886"),  "26H1": D("9839")}
NCI_LOAN   = {"23YE": D("141"),   "24YE": D("116"),   "25YE": D("125"),   "26H1": D("129")}
# 26H1 证券投资剥离（Note 28B p.69）：非上市股权 1,011M、上市债 233M → 银行 MTN/债券/CD = 16,729M（26IR p.29 简报 "HK$16.7 billion"）
BANK_MTN_26H1 = SEC_INV["26H1"] - D("1011") - D("233")
BANK_MTN_25YE = SEC_INV["25YE"] - D("974") - D("231")
check("26H1银行MTN/债/CD=16729M", BANK_MTN_26H1, D("16729"), D("0"), "HK$M")
check("25YE银行MTN/债/CD=6071M", BANK_MTN_25YE, D("6071"), D("0"), "HK$M")

# 26H1 现金及现金等价物闭合（26IR p.47）
check("26H1现金=CCE+超3m定存", D("61563") + D("52434"), CASH["26H1"], D("0"), "HK$M")
check("26H1总借款=短借+长借债", D("16") + D("170339"), GROSS_DEBT["26H1"], D("0"), "HK$M")

# 四层净债务与杠杆穿透（26IR p.31 注 5 官方精确公式校验！）
# L1: 官方口径净债 = (短借 + 长借债 + 特许权负债 + NCI贷款) - (现金 + 银行MTN/CD)
OFFICIAL_ND_26H1 = GROSS_DEBT["26H1"] + CONC_OBL["26H1"] + NCI_LOAN["26H1"] - CASH["26H1"] - BANK_MTN_26H1
OFFICIAL_GEARING_26H1 = OFFICIAL_ND_26H1 / NET_ASSETS["26H1"] * D("100")
check("26H1官方净债务=49597M", OFFICIAL_ND_26H1, D("49597"), D("0"), "HK$M")
check("26H1官方净负债率=21.7%", OFFICIAL_GEARING_26H1, D("21.7"), D("0.05"), "%")

OFFICIAL_ND_25YE = GROSS_DEBT["25YE"] + CONC_OBL["25YE"] + NCI_LOAN["25YE"] - CASH["25YE"] - BANK_MTN_25YE
OFFICIAL_GEARING_25YE = OFFICIAL_ND_25YE / NET_ASSETS["25YE"] * D("100")
check("25YE官方净债务=48621M", OFFICIAL_ND_25YE, D("48621"), D("0"), "HK$M")
check("25YE官方净负债率=22.5%", OFFICIAL_GEARING_25YE, D("22.5"), D("0.05"), "%")

# L2: 纯现金口径常规净债（不含永续、含特许权负债、不扣MTN）
L2_ND_CASH_26H1 = GROSS_DEBT["26H1"] + CONC_OBL["26H1"] - CASH["26H1"]
L2_GEARING_EQ_ATTR = L2_ND_CASH_26H1 / EQ_ATTR["26H1"] * D("100")
check("L2纯现金常规净债=66197M", L2_ND_CASH_26H1, D("66197"), D("0"), "HK$M")
check("L2占普通股权益%=32.41%", L2_GEARING_EQ_ATTR, D("32.41"), D("0.01"), "%")

# L3: 广义准净债（永续债移入准债、扣现金及流动性证券 MTN 16,729M）
L3_ND_BROAD_MTN_26H1 = GROSS_DEBT["26H1"] + CONC_OBL["26H1"] + EQ_PERP["26H1"] - CASH["26H1"] - BANK_MTN_26H1
L3_GEARING_EQ_ATTR = L3_ND_BROAD_MTN_26H1 / EQ_ATTR["26H1"] * D("100")
check("L3广义准净债(扣MTN)=72964M", L3_ND_BROAD_MTN_26H1, D("72964"), D("0"), "HK$M")
check("L3占普通股权益%=35.72%", L3_GEARING_EQ_ATTR, D("35.72"), D("0.01"), "%")

# L4: 严口径广义准净债（含永续债、仅扣现金）
L4_ND_STRICT_26H1 = GROSS_DEBT["26H1"] + CONC_OBL["26H1"] + EQ_PERP["26H1"] - CASH["26H1"]
L4_GEARING_EQ_ATTR = L4_ND_STRICT_26H1 / EQ_ATTR["26H1"] * D("100")
check("L4严口径广义准净债=89693M", L4_ND_STRICT_26H1, D("89693"), D("0"), "HK$M")
check("L4占普通股权益%=43.91%", L4_GEARING_EQ_ATTR, D("43.91"), D("0.01"), "%")

# 净资产每股与 PB
BVPS_ORD = EQ_ATTR["26H1"] * D("1e6") / SHARES_TOTAL
BVPS_TOT = NET_ASSETS["26H1"] * D("1e6") / SHARES_TOTAL
PB_ORD = PRICE_HKD / BVPS_ORD
PB_TOT = PRICE_HKD / BVPS_TOT
check("普通股BVPS=HK$32.8160", BVPS_ORD, D("32.8160"), D("0.001"), "HK$")
check("真实普通股PB=0.9477x", PB_ORD, D("0.9477"), D("0.0005"), "x")
check("总权益表观PB=0.8474x", PB_TOT, D("0.8474"), D("0.0005"), "x")

# 两颗政府/税务现金雷
HSR_SETTLEMENT_26H2 = D("2250")          # 2026-10-02 和解契据公告：赔付政府 2,250M
SCL_WRITEBACK_EST = D("600")             # 拟择机回拨红磡剩余拨备约 600M（余额 718M）
SETTLEMENT_NET_PL = SCL_WRITEBACK_EST - HSR_SETTLEMENT_26H2
check("高铁+沙中线和解净损益影响=-1650M", SETTLEMENT_NET_PL, D("-1650"), D("0"), "HK$M")

IRD_DISPUTED_TOTAL = D("6800")           # 26IR Note 8B p.53: 07/08–26H1 累计争议税额
IRD_TRC_BOUGHT = D("3300")               # 已强制购买储税券 3.3B（挂于应收账款）
IRD_CASH_GAP = IRD_DISPUTED_TOTAL - IRD_TRC_BOUGHT
ANNUAL_FAP = D("750")
ANNUAL_VAP_TTM = -VAP["TTM"]             # 3,502M
ANNUAL_TAX_HIT_IF_LOSE = (ANNUAL_FAP + ANNUAL_VAP_TTM) * D("0.165")
check("IRD败诉剩余现金缺口=3500M", IRD_CASH_GAP, D("3500"), D("0"), "HK$M")
check("IRD败诉年度新增税负≈701.6M", ANNUAL_TAX_HIT_IF_LOSE, D("701.58"), D("0.1"), "HK$M")

# ============================================================
# 模块 4：现金流闭环与三层 True FCFE（百万港元 HK$M）
# ============================================================
OCF        = {"FY23": D("11197"),  "FY24": D("18491"),  "FY25": D("11874"),  "25H1": D("6481"),   "26H1": D("7862")}
PD_NET_CF  = {"FY23": D("6102"),   "FY24": D("1748"),   "FY25": D("10833"),  "25H1": D("9127"),   "26H1": D("10045")}
FAP_VAP_CF = {"FY23": D("-1073"),  "FY24": D("-3105"),  "FY25": D("-3775"),  "25H1": D("-3025"),  "26H1": D("-3330")}
CAPEX_CF   = {"FY23": D("-12576"), "FY24": D("-19416"), "FY25": D("-19594"), "25H1": D("-8632"),  "26H1": D("-10496")}
DIV_PERP_CF= {"FY23": D("0"),      "FY24": D("0"),      "FY25": D("-612"),   "25H1": D("0"),      "26H1": D("-618")}
DIV_ORD_CF = {"FY23": D("-7595"),  "FY24": D("-7946"),  "FY25": D("-8155"),  "25H1": D("-5541"),  "26H1": D("-5541")}

for d in [OCF, PD_NET_CF, FAP_VAP_CF, CAPEX_CF, DIV_PERP_CF, DIV_ORD_CF]:
    ttm(d)

# 校验 FY25 下半年恰好支付固定年费 FAP 750M
check("FY25 FAP+VAP减25H1 VAP=固定年费750M", -(FAP_VAP_CF["FY25"] - FAP_VAP_CF["25H1"]), D("750"), D("0"), "HK$M")
# 校验 26H1 物业收付净额闭合
check("26H1物业开发净收款闭合", D("11520") - D("1475"), PD_NET_CF["26H1"], D("0"), "HK$M")
check("FY25物业开发净收款闭合", D("13729") - D("2896"), PD_NET_CF["FY25"], D("0"), "HK$M")

# Capex 拆分（维护更新 vs 新铁路延线）
CAPEX_MAINT_HK = {"FY24": D("11486"), "FY25": D("10115"), "25H1": D("4560"), "26H1": D("5360")}
CAPEX_EXT_HK   = {"FY24": D("5817"),  "FY25": D("8191"),  "25H1": D("3838"), "26H1": D("4695")}
CAPEX_MAINT_HK["TTM"] = CAPEX_MAINT_HK["FY25"] - CAPEX_MAINT_HK["25H1"] + CAPEX_MAINT_HK["26H1"]
CAPEX_EXT_HK["TTM"]   = CAPEX_EXT_HK["FY25"]   - CAPEX_EXT_HK["25H1"]   + CAPEX_EXT_HK["26H1"]
check("FY25维护Capex+延线+其他=总Capex", D("10115") + D("8191") + D("947") + D("341"), -CAPEX_CF["FY25"], D("0"), "HK$M")
check("26H1维护Capex+延线+其他=总Capex", D("5360") + D("4695") + D("167") + D("178") + D("96"), -CAPEX_CF["26H1"], D("0"), "HK$M")
check("TTM维护更新Capex=10915M", CAPEX_MAINT_HK["TTM"], D("10915"), D("0"), "HK$M")
check("TTM新铁路延线Capex=9048M", CAPEX_EXT_HK["TTM"], D("9048"), D("0"), "HK$M")

# 实付净利息与租赁本金代理（26H1 精确数：实付利息 -1,518 + 实收利息 +992 = -526；租赁本金 -152；25AR 净利息 -943）
NET_INT_26H1 = D("-1518") + D("992")
LEASE_26H1 = D("-152")
check("26H1净利息支付=-526M", NET_INT_26H1, D("-526"), D("0"), "HK$M")
check("26H1净筹资现金流闭合", D("86648") - D("3821") + NET_INT_26H1 + LEASE_26H1, D("82149"), D("0"), "HK$M")

# 条件 TTM 净利息+租赁本金代理：25AR 净利息(-943) 未单拆 25H1，取保守区间 [-1,000, -1,300]（参考 26H1 年化净利息+租赁 = (-526 - 152)×2 = -1,356M，25AR 净利息 -943M）
INT_LEASE_PROXY_LOW = D("-1000")
INT_LEASE_PROXY_HIGH = D("-1356")

# 三层 True FCFE（TTM，百万港元）
# 第一层：纯经常性业务自给 FCFE = OCF - FAP/VAP - HK维护更新Capex - 净利息/租赁 - 永续分派
L1_FCFE_LOW  = OCF["TTM"] + FAP_VAP_CF["TTM"] - CAPEX_MAINT_HK["TTM"] + INT_LEASE_PROXY_HIGH + DIV_PERP_CF["TTM"]
L1_FCFE_HIGH = OCF["TTM"] + FAP_VAP_CF["TTM"] - CAPEX_MAINT_HK["TTM"] + INT_LEASE_PROXY_LOW  + DIV_PERP_CF["TTM"]
# 第二层：合并含物业开发与新延线（派息前 True FCFE）
L2_FCFE_LOW  = OCF["TTM"] + PD_NET_CF["TTM"] + FAP_VAP_CF["TTM"] + CAPEX_CF["TTM"] + INT_LEASE_PROXY_HIGH + DIV_PERP_CF["TTM"]
L2_FCFE_HIGH = OCF["TTM"] + PD_NET_CF["TTM"] + FAP_VAP_CF["TTM"] + CAPEX_CF["TTM"] + INT_LEASE_PROXY_LOW  + DIV_PERP_CF["TTM"]
# 第三层：扣除普通股现金股息 8,155M 后年度融资前净缺口
L3_GAP_LOW  = L2_FCFE_LOW  + DIV_ORD_CF["TTM"]
L3_GAP_HIGH = L2_FCFE_HIGH + DIV_ORD_CF["TTM"]

check("L1纯经常性TTM自给FCFE为负(-39~-43亿)", L1_FCFE_HIGH, D("-3970"), D("400"), "HK$M")
check("L2派息前合并TTM True FCFE为负(-28~-32亿)", L2_FCFE_HIGH, D("-2762"), D("400"), "HK$M")
check("L3普通股派息后年度现金净缺口≈-110~-114亿", L3_GAP_HIGH, D("-10917"), D("400"), "HK$M")

# ============================================================
# 模块 5：HK$2,045亿+ 资本开支超级周期与 HK$1,930.56亿 固定补地价扣减台账
# ============================================================
CAPEX_BUDGET_26_28 = {"2026E": D("27200"), "2027E": D("29800"), "2028E": D("27800")}
check("26-28官方资本开支预算=84800M", sum(CAPEX_BUDGET_26_28.values()), D("84800"), D("0"), "HK$M")
check("26-28分项预算闭合", D("41900") + D("31000") + D("10300") + D("1600"), D("84800"), D("0"), "HK$M")

# Note 30A 资本承诺（26H1，百万港元）
COMM_26H1 = D("41034") + D("26717") + D("4093") + D("88") + D("18163") + D("16732") + D("6374") + D("1308")
check("Note30A总资本承诺=114509M", COMM_26H1, D("114509"), D("0"), "HK$M")
check("Note30A已签约=42577M", D("18163") + D("16732") + D("6374") + D("1308"), D("42577"), D("0"), "HK$M")
check("Note30A未签约=71932M", D("41034") + D("26717") + D("4093") + D("88"), D("71932"), D("0"), "HK$M")
NOTE15_EXT_REM = D("5.3") + D("14.3") + D("12.2") + D("5.3") + D("6.5")   # HK$B
check("Note15五条新延线剩余承诺≈43.4B", NOTE15_EXT_REM, D("43.4"), D("0.3"), "HK$B")

TOTAL_COMM_INCL_NOL = COMM_26H1 + D("90000")   # 叠加北环线一二期约 HK$90.0B
COMM_VS_MCAP_PCT = TOTAL_COMM_INCL_NOL / MCAP_HKDM * D("100")
check("含北环线总承诺=204509M", TOTAL_COMM_INCL_NOL, D("204509"), D("0"), "HK$M")
check("总承诺占现总市值%>105%", COMM_VS_MCAP_PCT, D("105.64"), D("0.1"), "%")

# 六大新线造价 vs 固定补地价扣减额（HK$B）
REDUCTION_LEDGER = [
    {"project": "东涌线延线(TUE+ARO)", "est_cost_hkdb": "24.20", "reduction_hkdb": "18.3645", "completion": "2029", "source": "2023-02-28公告/26IR Note 15"},
    {"project": "屯门南延线(TME)", "est_cost_hkdb": "18.20", "reduction_hkdb": "24.20138", "completion": "2030", "source": "2023-09-05公告/26IR Note 15"},
    {"project": "古洞站及北环线前期(KTU)", "est_cost_hkdb": "10.80", "reduction_hkdb": "15.16039", "completion": "2027/2034", "source": "2023-09-05公告/26IR Note 15"},
    {"project": "洪水桥站(HSK)", "est_cost_hkdb": "8.30", "reduction_hkdb": "9.8500", "completion": "2030", "source": "2024-09-19公告/26IR Note 15"},
    {"project": "北环线第一部分(NOL Part 1)", "est_cost_hkdb": "31.40", "reduction_hkdb": "39.0500", "completion": "2034", "source": "2025-07-08公告"},
    {"project": "北环线第二部分(NOL Part 2, 推算二期)", "est_cost_hkdb": "58.60", "reduction_hkdb": "86.4300", "completion": "2034", "source": "2026-11-10公告(合共90B-31.4B)"},
]
TOTAL_REDUCTION_B = sum(D(x["reduction_hkdb"]) for x in REDUCTION_LEDGER)
TOTAL_EST_COST_B = sum(D(x["est_cost_hkdb"]) for x in REDUCTION_LEDGER)
check("六大新线固定扣减额合计≈193.0563B", TOTAL_REDUCTION_B, D("193.0563"), D("0.001"), "HK$B")
check("北环线一二期造价合计=90.0B", D("31.40") + D("58.60"), D("90.00"), D("0"), "HK$B")
check("六大新线总造价合计=151.50B", TOTAL_EST_COST_B, D("151.50"), D("0"), "HK$B")

# 26IR p.17 待招标土储总建筑面积（平方米）
GFA_NON_NOL1 = D("860500") + D("598400") + D("341900") + D("303300") + D("574100")
GFA_NOL1 = D("1109700")
GFA_TOTAL_LISTED = GFA_NON_NOL1 + GFA_NOL1
check("非北环线待招土储GFA=267.82万平", GFA_NON_NOL1, D("2678200"), D("0"), "sqm")
check("含北环线一期表列待招GFA=378.79万平", GFA_TOTAL_LISTED, D("3787900"), D("0"), "sqm")

# ============================================================
# 模块 6：估值截面、AGM 小股东投票拆壳与两大 4×4 条件反推矩阵
# ============================================================
PE_REPORTED_TTM   = MCAP_HKDM / NP_ATTR["TTM"]
PE_UNDERLYING_TTM = MCAP_HKDM / UNDERLYING["TTM"]
PE_REC_TTM        = MCAP_HKDM / REC_PROFIT["TTM"]
PE_REC_FY25       = MCAP_HKDM / REC_PROFIT["FY25"]
REC_DIV_COVER_TTM = REC_PROFIT["TTM"] / DIV_CASH_FY25 * D("100")

EV_BROAD_MTN = MCAP_HKDM + L3_ND_BROAD_MTN_26H1 + EQ_NCI["26H1"]
EV_STRICT    = MCAP_HKDM + L4_ND_STRICT_26H1    + EQ_NCI["26H1"]
EV_EBITDA_BROAD  = EV_BROAD_MTN / EBITDA_REC["TTM"]
EV_EBITDA_STRICT = EV_STRICT    / EBITDA_REC["TTM"]

check("报表TTM PE=8.48x", PE_REPORTED_TTM, D("8.48"), D("0.01"), "x")
check("Underlying TTM PE=8.25x", PE_UNDERLYING_TTM, D("8.25"), D("0.01"), "x")
check("TTM经常性PE=33.99x", PE_REC_TTM, D("33.99"), D("0.05"), "x")
check("FY25经常性PE=34.25x", PE_REC_FY25, D("34.25"), D("0.05"), "x")
check("EV_broad(含永续扣MTN)/经常性EBITDA≈15.0x", EV_EBITDA_BROAD, D("15.0"), D("0.1"), "x")
check("EV_strict(含永续仅扣现)/经常性EBITDA≈15.9x", EV_EBITDA_STRICT, D("15.9"), D("0.1"), "x")
check("TTM经常性净利对股息覆盖率=69.85%", REC_DIV_COVER_TTM, D("69.85"), D("0.05"), "%")

# 2026 AGM 小股东异议率拆壳（2026-05-27 投票公告 p.2-3）
AGM_KAM_FOR, AGM_KAM_AG = D("4944798770"), D("79458181")
AGM_KPMG_FOR, AGM_KPMG_AG = D("4937081534"), D("87077426")
AGM_DIV_TOT = D("5024278866") + D("35509")
NON_GOV_VOTES_KAM = (AGM_KAM_FOR + AGM_KAM_AG) - FSI_SHARES
NON_GOV_VOTES_KPMG = (AGM_KPMG_FOR + AGM_KPMG_AG) - FSI_SHARES
KAM_DISSENT_MINORITY_PCT = AGM_KAM_AG / NON_GOV_VOTES_KAM * D("100")
KPMG_DISSENT_MINORITY_PCT = AGM_KPMG_AG / NON_GOV_VOTES_KPMG * D("100")
check("AGM金泽培总反对%=1.58%", AGM_KAM_AG / (AGM_KAM_FOR + AGM_KAM_AG) * 100, D("1.58"), D("0.01"), "%")
check("AGM金泽培小股东反对%≈20.4%", KAM_DISSENT_MINORITY_PCT, D("20.37"), D("0.1"), "%")
check("AGM毕马威总反对%=1.73%", AGM_KPMG_AG / (AGM_KPMG_FOR + AGM_KPMG_AG) * 100, D("1.73"), D("0.01"), "%")
check("AGM毕马威小股东反对%≈22.3%", KPMG_DISSENT_MINORITY_PCT, D("22.33"), D("0.1"), "%")

# 矩阵 A：31.100 港元隐含常态盈利拆解矩阵（经常性净利 × 物业发展税后净利，亿港元）
MAT_A_REC = [D("45"), D("57"), D("70"), D("85")]
MAT_A_PD  = [D("30"), D("60"), D("100"), D("140")]
MCAP_YI = MCAP_HKDM / D("100")                    # 1,935.92 亿港元

MATRIX_A = []
for r_val in MAT_A_REC:
    row = []
    rec_cov = r_val / (DIV_CASH_FY25 / D("100")) * D("100")
    for p_val in MAT_A_PD:
        und = r_val + p_val
        pe = MCAP_YI / und
        row.append({
            "rec_yi": str(r_val),
            "pd_yi": str(p_val),
            "underlying_yi": str(und),
            "implied_pe": R(pe, 2),
            "rec_div_cover_pct": R(rec_cov, 1),
        })
    MATRIX_A.append(row)

# 矩阵 B：2026–2029 基建超级周期年度现金缺口与真杠杆临界矩阵（年度总 Capex × 年度物业开发净回款，亿港元）
# 常态基准（不含 Capex 与物业回款）= OCF 140 - FAP/VAP 41 - 净利息+租赁 12 - 永续分派 12.4 - 普通股现金息 81.55 = -6.95 亿/年
BASE_PRE_CAPEX_PD_YI = D("140") - D("41") - D("12") - D("12.4") - D("81.55")
check("矩阵B常态基数(不含Capex及物业)=-6.95亿/年", BASE_PRE_CAPEX_PD_YI, D("-6.95"), D("0.01"), "亿港元")

MAT_B_CAPEX = [D("220"), D("280"), D("340"), D("400")]
MAT_B_PD_CF = [D("40"), D("80"), D("120"), D("160")]
BASE_L3_ND_YI = L3_ND_BROAD_MTN_26H1 / D("100")   # 729.64 亿港元
EQ_ATTR_YI = EQ_ATTR["26H1"] / D("100")           # 2,042.74 亿港元

MATRIX_B = []
for cx in MAT_B_CAPEX:
    row = []
    for pd_cf in MAT_B_PD_CF:
        ann_gap = BASE_PRE_CAPEX_PD_YI + pd_cf - cx
        nd_3y = BASE_L3_ND_YI - ann_gap * D("3")
        gearing_3y = nd_3y / EQ_ATTR_YI * D("100")
        row.append({
            "capex_yi": str(cx),
            "pd_cf_yi": str(pd_cf),
            "annual_gap_yi": R(ann_gap, 2),
            "nd_3y_yi": R(nd_3y, 2),
            "gearing_3y_pct": R(gearing_3y, 1),
        })
    MATRIX_B.append(row)

# 校验矩阵 A & B 关键锚点（单位：亿港元）
check("矩阵A(57+100)隐含PE=12.33x", D(MATRIX_A[1][2]["implied_pe"]), D("12.33"), D("0.02"), "x")
check("矩阵A(45+30)隐含PE=25.81x", D(MATRIX_A[0][0]["implied_pe"]), D("25.81"), D("0.02"), "x")
check("矩阵A(57+60)隐含PE=16.55x", D(MATRIX_A[1][1]["implied_pe"]), D("16.55"), D("0.02"), "x")
check("矩阵B(Capex280,PD120)年度盈缺=-166.95亿", D(MATRIX_B[1][2]["annual_gap_yi"]), D("-166.95"), D("0.01"), "亿港元")
check("矩阵B(Capex280,PD120)3年后广义净债≈1230.5亿", D(MATRIX_B[1][2]["nd_3y_yi"]), D("1230.49"), D("0.05"), "亿港元")
check("矩阵B(Capex280,PD120)3年后广义净负债率≈60.2%", D(MATRIX_B[1][2]["gearing_3y_pct"]), D("60.2"), D("0.1"), "%")
check("矩阵B(Capex220,PD160)年度盈缺=-66.95亿", D(MATRIX_B[0][3]["annual_gap_yi"]), D("-66.95"), D("0.01"), "亿港元")
check("矩阵B(Capex400,PD40)3年后广义净负债率≈89.7%", D(MATRIX_B[3][0]["gearing_3y_pct"]), D("89.7"), D("0.1"), "%")

# Summary
passed = sum(1 for c in checks if c["passed"])
failed = len(checks) - passed

out = {
    "meta": {
        "company": "港铁公司（MTR Corporation Limited）",
        "code": "00066.HK",
        "valuation_date": VALUATION_DATE,
        "setup_date": SETUP_DATE,
        "price_hkd": str(PRICE_HKD),
        "price_rmb": R(PRICE_RMB, 4),
        "fx_cfets_20261223": {k: str(v) for k, v in FX.items()},
        "usd_hkd_implied": R(USD_HKD_IMPLIED, 4),
        "total_checks": len(checks),
        "passed": passed,
        "failed": failed,
    },
    "market_and_float": {
        "shares_total": str(SHARES_TOTAL),
        "treasury_shares": "0",
        "es_unvested_26agm": str(ES_UNVESTED_26AGM),
        "fsi_shares": str(FSI_SHARES),
        "fsi_pct": R(FSI_PCT, 2),
        "exchange_fund_pct": R(EXCHANGE_FUND_PCT, 2),
        "public_pct_ex_ef": R(PUBLIC_PCT_EX_EF, 2),
        "public_shares_est": R(PUBLIC_SHARES_EST, 0),
        "mcap_hkdm": R(MCAP_HKDM, 2),
        "mcap_rmbm": R(MCAP_RMBM, 2),
        "public_mcap_hkdm": R(PUBLIC_MCAP_HKDM, 2),
        "range_52w_intraday_hkd": [str(LOW_52W_INTRADAY), str(HIGH_52W_INTRADAY)],
        "range_52w_close_hkd": [str(LOW_52W_CLOSE), str(HIGH_52W_CLOSE)],
        "dd_52w_intraday_pct": R(DD_52W_INTRADAY_PCT, 2),
        "dd_52w_close_pct": R(DD_52W_CLOSE_PCT, 2),
        "rebound_52w_low_pct": R(REBOUND_52W_LOW_PCT, 2),
        "multi_yr_range_hkd": [str(MULTI_YR_LOW), str(MULTI_YR_HIGH)],
        "dps_annual_hkd": str(DPS_ANNUAL),
        "div_cash_annual_hkdm": str(DIV_CASH_FY25),
        "div_yield_pretax_pct": R(DIV_YIELD_PRETAX, 2),
        "div_yield_stock_connect_20pct_net": R(DIV_YIELD_SC_NET, 2),
    },
    "peers_snapshot_20261223": PEERS_SNAPSHOT,
    "income_statement_hkdm": {
        "periods": PERIODS + ["TTM"],
        "rev_total": {k: str(v) for k, v in REV_TOTAL.items()},
        "rev_hk_trans": {k: str(v) for k, v in REV_HK_TRANS.items()},
        "rev_hk_sc": {k: str(v) for k, v in REV_HK_SC.items()},
        "rev_hk_prop": {k: str(v) for k, v in REV_HK_PROP.items()},
        "rev_ml_intl": {k: str(v) for k, v in REV_ML_INTL.items()},
        "rev_other": {k: str(v) for k, v in REV_OTHER.items()},
        "rev_ml_pd": {k: str(v) for k, v in REV_ML_PD.items()},
        "ebitda_rec": {k: str(v) for k, v in EBITDA_REC.items()},
        "hk_pd_pbt": {k: str(v) for k, v in HK_PD_PBT.items()},
        "ip_fv_pretax": {k: str(v) for k, v in IP_FV_PRETAX.items()},
        "da": {k: str(v) for k, v in DA.items()},
        "vap": {k: str(v) for k, v in VAP.items()},
        "assoc_jv": {k: str(v) for k, v in ASSOC_JV.items()},
        "fin_charges": {k: str(v) for k, v in FIN_CHARGES.items()},
        "np_perp": {k: str(v) for k, v in NP_PERP.items()},
        "np_nci": {k: str(v) for k, v in NP_NCI.items()},
        "rec_profit": {k: str(v) for k, v in REC_PROFIT.items()},
        "pd_profit": {k: str(v) for k, v in PD_PROFIT.items()},
        "underlying": {k: str(v) for k, v in UNDERLYING.items()},
        "np_attr": {k: str(v) for k, v in NP_ATTR.items()},
        "ebit_hk_trans": {k: str(v) for k, v in EBIT_HK_TRANS.items()},
        "ebit_hk_sc": {k: str(v) for k, v in EBIT_HK_SC.items()},
        "ebit_hk_prop": {k: str(v) for k, v in EBIT_HK_PROP.items()},
        "ebit_ml_intl": {k: str(v) for k, v in EBIT_ML_INTL.items()},
        "pd_share_ttm_pct": R(PD_SHARE_TTM_PCT, 2),
        "perp_annual_coupon_usdm": R(PERP_COUPON_USD, 2),
        "perp_annual_coupon_hkdm_implied": R(PERP_COUPON_HKD_IMPLIED, 0),
    },
    "balance_sheet_and_leverage_hkdm": {
        "total_assets": {k: str(v) for k, v in TOT_ASSETS.items()},
        "total_liab": {k: str(v) for k, v in TOT_LIAB.items()},
        "net_assets": {k: str(v) for k, v in NET_ASSETS.items()},
        "eq_attr": {k: str(v) for k, v in EQ_ATTR.items()},
        "eq_perp": {k: str(v) for k, v in EQ_PERP.items()},
        "cash": {k: str(v) for k, v in CASH.items()},
        "sec_inv": {k: str(v) for k, v in SEC_INV.items()},
        "bank_mtn_26h1": str(BANK_MTN_26H1),
        "bank_mtn_25ye": str(BANK_MTN_25YE),
        "gross_debt": {k: str(v) for k, v in GROSS_DEBT.items()},
        "conc_obl": {k: str(v) for k, v in CONC_OBL.items()},
        "official_nd_26h1": str(OFFICIAL_ND_26H1),
        "official_gearing_26h1_pct": R(OFFICIAL_GEARING_26H1, 2),
        "official_nd_25ye": str(OFFICIAL_ND_25YE),
        "official_gearing_25ye_pct": R(OFFICIAL_GEARING_25YE, 2),
        "l2_nd_cash_26h1": str(L2_ND_CASH_26H1),
        "l2_gearing_eq_attr_pct": R(L2_GEARING_EQ_ATTR, 2),
        "l3_nd_broad_mtn_26h1": str(L3_ND_BROAD_MTN_26H1),
        "l3_gearing_eq_attr_pct": R(L3_GEARING_EQ_ATTR, 2),
        "l4_nd_strict_26h1": str(L4_ND_STRICT_26H1),
        "l4_gearing_eq_attr_pct": R(L4_GEARING_EQ_ATTR, 2),
        "bvps_ord_hkd": R(BVPS_ORD, 4),
        "pb_ord": R(PB_ORD, 4),
        "pb_tot": R(PB_TOT, 4),
        "hsr_settlement_26h2": str(HSR_SETTLEMENT_26H2),
        "scl_writeback_est": str(SCL_WRITEBACK_EST),
        "settlement_net_pl": str(SETTLEMENT_NET_PL),
        "ird_disputed_total": str(IRD_DISPUTED_TOTAL),
        "ird_trc_bought": str(IRD_TRC_BOUGHT),
        "ird_cash_gap": str(IRD_CASH_GAP),
        "annual_tax_hit_if_lose": R(ANNUAL_TAX_HIT_IF_LOSE, 2),
    },
    "cash_flow_and_true_fcfe_hkdm": {
        "ocf": {k: str(v) for k, v in OCF.items()},
        "pd_net_cf": {k: str(v) for k, v in PD_NET_CF.items()},
        "fap_vap_cf": {k: str(v) for k, v in FAP_VAP_CF.items()},
        "capex_cf": {k: str(v) for k, v in CAPEX_CF.items()},
        "capex_maint_hk": {k: str(v) for k, v in CAPEX_MAINT_HK.items()},
        "capex_ext_hk": {k: str(v) for k, v in CAPEX_EXT_HK.items()},
        "div_perp_cf": {k: str(v) for k, v in DIV_PERP_CF.items()},
        "div_ord_cf": {k: str(v) for k, v in DIV_ORD_CF.items()},
        "l1_rec_fcfe_ttm_range": [str(L1_FCFE_LOW), str(L1_FCFE_HIGH)],
        "l2_pre_div_fcfe_ttm_range": [str(L2_FCFE_LOW), str(L2_FCFE_HIGH)],
        "l3_post_div_gap_ttm_range": [str(L3_GAP_LOW), str(L3_GAP_HIGH)],
    },
    "capex_and_reduction_ledger": {
        "capex_budget_26_28_hkdm": {k: str(v) for k, v in CAPEX_BUDGET_26_28.items()},
        "note30a_comm_26h1_hkdm": str(COMM_26H1),
        "total_comm_incl_nol_hkdm": str(TOTAL_COMM_INCL_NOL),
        "comm_vs_mcap_pct": R(COMM_VS_MCAP_PCT, 2),
        "reduction_ledger": REDUCTION_LEDGER,
        "total_reduction_hkdb": R(TOTAL_REDUCTION_B, 4),
        "total_est_cost_hkdb": R(TOTAL_EST_COST_B, 2),
        "gfa_non_nol1_sqm": str(GFA_NON_NOL1),
        "gfa_nol1_sqm": str(GFA_NOL1),
        "gfa_total_listed_sqm": str(GFA_TOTAL_LISTED),
    },
    "valuation_and_matrices": {
        "pe_reported_ttm": R(PE_REPORTED_TTM, 2),
        "pe_underlying_ttm": R(PE_UNDERLYING_TTM, 2),
        "pe_rec_ttm": R(PE_REC_TTM, 2),
        "pe_rec_fy25": R(PE_REC_FY25, 2),
        "ev_broad_mtn_hkdm": R(EV_BROAD_MTN, 2),
        "ev_strict_hkdm": R(EV_STRICT, 2),
        "ev_ebitda_broad": R(EV_EBITDA_BROAD, 2),
        "ev_ebitda_strict": R(EV_EBITDA_STRICT, 2),
        "rec_div_cover_ttm_pct": R(REC_DIV_COVER_TTM, 2),
        "agm_kam_dissent_minority_pct": R(KAM_DISSENT_MINORITY_PCT, 2),
        "agm_kpmg_dissent_minority_pct": R(KPMG_DISSENT_MINORITY_PCT, 2),
        "matrix_a_implied_pe": MATRIX_A,
        "matrix_b_capex_vs_pd_cf": MATRIX_B,
    },
    "checks": checks,
}

out_path = Path(__file__).parent / "港铁公司_立项复算_20261223.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"DONE: {passed}/{len(checks)} passed, {failed} failed -> {out_path.name}")
if failed > 0:
    raise SystemExit(1)
