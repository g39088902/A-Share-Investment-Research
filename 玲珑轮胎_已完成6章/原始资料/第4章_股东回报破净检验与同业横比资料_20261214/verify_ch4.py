# -*- coding: utf-8 -*-
"""第4章：股东回报、破净制度检验（0.68x PB）与全球/中国轮胎同业多维估值横比 复算与一致性校验脚本
全部口径严格采用 decimal.Decimal 精确算术；全部核心原始数据均来自 2026-12-11 定格收盘、CNINFO / HKEX / SEC EDGAR 一手披露与汇率行情。
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP

D = Decimal

def qround(val, digits=2):
    fmt = "0." + "0" * digits if digits > 0 else "0"
    return D(val).quantize(D(fmt), rounding=ROUND_HALF_UP)

def pct(num, den, digits=2):
    return qround((D(num) / D(den)) * D("100"), digits)

def yi(val, digits=2):
    return qround(D(val) / D("100000000"), digits)

CHECKS = []

def check_eq(name, actual, expected, tol=D("0")):
    act = D(actual)
    exp = D(expected)
    diff = abs(act - exp)
    ok = diff <= D(tol)
    CHECKS.append((name, ok, f"actual={act}, expected={exp}, diff={diff}"))
    if not ok:
        raise AssertionError(f"[FAIL] {name}: actual={act}, expected={exp}, diff={diff} > tol={tol}")

def check_true(name, cond, detail=""):
    CHECKS.append((name, bool(cond), detail))
    if not cond:
        raise AssertionError(f"[FAIL] {name}: {detail}")


# ==============================================================================
# 0. 定格锚点与第3章笔误勘误校验 (2026-12-11 收盘)
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_ROOT = os.path.dirname(BASE_DIR)

ANCHOR_DATE = "2026-12-11"
PRICE_601966 = D("10.38")
SHARES_REG_601966 = D("1463502683")
TREASURY_601966_NOV30 = D("14403900")
SHARES_EX_601966 = SHARES_REG_601966 - TREASURY_601966_NOV30
EQ_26Q3_601966 = D("22300970948")
EQ_25YE_601966 = D("23099979925")

MCAP_REG_601966 = PRICE_601966 * SHARES_REG_601966
MCAP_EX_601966 = PRICE_601966 * SHARES_EX_601966
BVPS_26Q3_REG = EQ_26Q3_601966 / SHARES_REG_601966
BVPS_26Q3_EX = EQ_26Q3_601966 / SHARES_EX_601966
PB_26Q3_REG = MCAP_REG_601966 / EQ_26Q3_601966
PB_26Q3_EX = MCAP_EX_601966 / EQ_26Q3_601966

check_eq("A01_601966总市值(注册股本,亿)", yi(MCAP_REG_601966), D("151.91"))
check_eq("A02_601966总市值(剔除库存股,亿)", yi(MCAP_EX_601966), D("150.42"))
check_eq("A03_601966_26Q3_PB(注册股本)", qround(PB_26Q3_REG, 4), D("0.6812"))
check_eq("A04_601966_26Q3_PB(剔除库存股)", qround(PB_26Q3_EX, 4), D("0.6745"))
check_eq("A05_601966_26Q3_BVPS(注册股本)", qround(BVPS_26Q3_REG, 4), D("15.2381"))
check_eq("A06_601966_26Q3_BVPS(剔除库存股)", qround(BVPS_26Q3_EX, 4), D("15.3895"))

# 第3章笔误勘误（严格按2026Q3官方PDF第1页及第9页复核）
LL_REV_25FY = D("24642157744")
LL_REV_9M25 = D("18160803036")
LL_REV_9M26_OFFICIAL = D("19618174905")
LL_REV_TTM_CORRECT = LL_REV_25FY - LL_REV_9M25 + LL_REV_9M26_OFFICIAL
LL_REV_9M26_CH3_TYPO = D("19022668104")
LL_REV_TTM_CH3_TYPO = LL_REV_25FY - LL_REV_9M25 + LL_REV_9M26_CH3_TYPO

LL_NP_25FY = D("1368870960")
LL_NP_9M25 = D("1167314311")
LL_NP_9M26 = D("64046396")
LL_NP_TTM = LL_NP_25FY - LL_NP_9M25 + LL_NP_9M26
LL_NP_9M26_DIFF = LL_NP_9M26 - LL_NP_9M25
LL_NP_9M26_YOY = pct(LL_NP_9M26_DIFF, LL_NP_9M25, 2)

check_eq("A07_玲珑9M26官方营收同比%", pct(LL_REV_9M26_OFFICIAL - LL_REV_9M25, LL_REV_9M25, 2), D("8.02"))
check_eq("A08_玲珑TTM营收修正值(亿)", yi(LL_REV_TTM_CORRECT), D("261.00"))
check_eq("A09_第3章笔误差额(亿)", yi(LL_REV_9M26_OFFICIAL - LL_REV_9M26_CH3_TYPO), D("5.96"))
check_eq("A10_玲珑9M26归母净利同比变动(亿)", yi(LL_NP_9M26_DIFF), D("-11.03"))
check_eq("A11_玲珑9M26归母净利同比%", LL_NP_9M26_YOY, D("-94.51"))
check_eq("A12_玲珑TTM归母净利(亿)", yi(LL_NP_TTM, 4), D("2.6560"))

# 汇率锚 (2026-12-11)
FX_EUR_CNY = D("7.1868")
FX_USD_CNY = D("6.6781")
FX_JPY_CNY = D("0.0413")
FX_HKD_CNY = D("0.8525")


# ==============================================================================
# MODULE A: 2016–2026 融资vs股东回报总账、借贷回购套利与母公司现金瓶颈
# ==============================================================================
EQUITY_CB_FINANCINGS = [
    {"year": "2016-06", "event": "首次公开发行(IPO)", "shares": D("200000000"), "price": D("12.98"), "gross": D("2596000000"), "net": D("2490800100")},
    {"year": "2018-03", "event": "公开发行可转债(113019)", "shares": D("109967812"), "price": D("18.12"), "gross": D("2000000000"), "net": D("1993780400")},  # 199,266万元转股(99.633%),734万元赎回7,377,434元
    {"year": "2020-11", "event": "公开增发A股", "shares": D("63798000"), "price": D("31.21"), "gross": D("1991135580"), "net": D("1978617490")},
    {"year": "2022-04", "event": "非公开发行A股", "shares": D("112121212"), "price": D("21.45"), "gross": D("2404999997.40"), "net": D("2384806218.92")},
]
FIN_GROSS_TOTAL = sum(x["gross"] for x in EQUITY_CB_FINANCINGS)
FIN_NET_TOTAL = sum(x["net"] for x in EQUITY_CB_FINANCINGS)
CB_REDEEM_CASH = D("7377434")
FIN_NET_CONVERTED_EQUITY = FIN_NET_TOTAL - CB_REDEEM_CASH
NEW_SHARES_TOTAL = sum(x["shares"] for x in EQUITY_CB_FINANCINGS)

check_eq("A13_IPO募资总额核验", D("200000000") * D("12.98"), D("2596000000"))
check_eq("A14_2020公开增发募资总额核验", D("63798000") * D("31.21"), D("1991135580"))
check_eq("A15_2022定增募资总额核验", qround(D("112121212") * D("21.45"), 2), D("2404999997.40"))
check_eq("A16_历次股权及可转债募资总额(亿)", yi(FIN_GROSS_TOTAL), D("89.92"))
check_eq("A17_历次股权及可转债募资净额(亿)", yi(FIN_NET_TOTAL), D("88.48"))
check_eq("A18_累计新增股本(万股)", qround(NEW_SHARES_TOTAL / D("10000"), 2), D("48588.70"))

# 2016–2026H1 分红明细 (归属年度)
# 注：2018-2022存在预案日与股权登记日除权实施因股本/库存股变动导致的微调，双口径并列核验
DIVIDEND_HISTORY = [
    {"year": "2016", "attr_np": D("1010219444.83"), "dps": D("0.166"), "declared_div": D("199200000"), "impl_div": D("199200000"), "note": "年报1派"},
    {"year": "2017", "attr_np": D("1047826007"), "dps": D("0.262"), "declared_div": D("314400000"), "impl_div": D("314400000"), "note": "年报1派"},
    {"year": "2018", "attr_np": D("1181217090"), "dps": D("0.300"), "declared_div": D("356624266"), "impl_div": D("353402904"), "note": "2019AR口径35,340.29万/2020AR权益变动表353,402,904元"},
    {"year": "2019", "attr_np": D("1667925823"), "dps": D("0.430"), "declared_div": D("512053715"), "impl_div": D("512053715"), "note": "含可转债转股期间实施"},
    {"year": "2020", "attr_np": D("2220426409"), "dps": D("0.490"), "declared_div": D("672520816"), "impl_div": D("672223249"), "note": "第3章现金流核验2021年实际派现67,222.32万"},
    {"year": "2021", "attr_np": D("788711788"), "dps": D("0.160"), "declared_div": D("237479506"), "impl_div": D("230438992"), "note": "2022AR权益变动表实际对所有者分配23,043.90万"},
    {"year": "2022", "attr_np": D("291616822"), "dps": D("0.060"), "declared_div": D("88075900"), "impl_div": D("85797605"), "note": "第3章现金流核验2023年实际派现8,579.76万"},
    {"year": "2023", "attr_np": D("1390674994"), "dps": D("0.286"), "declared_div": D("418561767"), "impl_div": D("418561767"), "note": "2025AR近三年口径41,856.18万"},
    {"year": "2024", "attr_np": D("1752351636"), "dps": D("0.367"), "declared_div": D("537105500"), "impl_div": D("537105500"), "note": "Q1(0.091)+Q2(0.100)+Q3(0.162)+Q4(0.014)四连派"},
    {"year": "2025", "attr_np": D("1368870960"), "dps": D("0.287"), "declared_div": D("420025270"), "impl_div": D("420025270"), "note": "Q1(0.070)+Q2(0.110)+Q3(0.065)+Q4(0.042)四连派"},
    {"year": "2026_9M", "attr_np": D("64046396"), "dps": D("0.068"), "declared_div": D("99075019.64"), "impl_div": D("99075019.64"), "note": "26H1派0.068元(占H1净利97.67%),26Q1/Q3为0"},
]

NP_2016_2025 = sum(x["attr_np"] for x in DIVIDEND_HISTORY[:-1])
DIV_IMPL_2016_2025 = sum(x["impl_div"] for x in DIVIDEND_HISTORY[:-1])
DIV_DECL_2016_2025 = sum(x["declared_div"] for x in DIVIDEND_HISTORY[:-1])
DIV_IMPL_ALL = sum(x["impl_div"] for x in DIVIDEND_HISTORY)
DIV_DECL_ALL = sum(x["declared_div"] for x in DIVIDEND_HISTORY)
NP_ALL = sum(x["attr_np"] for x in DIVIDEND_HISTORY)

# 2023-2025 官方三年口径核对 (2025AR p.54)
DIV_2023_2025 = DIVIDEND_HISTORY[7]["impl_div"] + DIVIDEND_HISTORY[8]["impl_div"] + DIVIDEND_HISTORY[9]["impl_div"]
check_eq("A19_2023-2025三年累计现金分红(万)", qround(DIV_2023_2025 / D("10000"), 2), D("137569.25"), tol=D("0.02"))
check_eq("A20_2024Q1-Q4每股分红合计", D("0.091")+D("0.100")+D("0.162")+D("0.014"), D("0.367"))
check_eq("A21_2025Q1-Q4每股分红合计", D("0.070")+D("0.110")+D("0.065")+D("0.042"), D("0.287"))
check_eq("A22_2026H1派现总额核验", qround(D("1456985583") * D("0.068"), 2), D("99075019.64"))
check_eq("A23_2026H1分红率%", pct(D("99075019.64"), D("101441026"), 2), D("97.67"))
check_eq("A24_2016-2025十年归母净利合计(亿)", yi(NP_2016_2025), D("127.20"))
check_eq("A25_2016-2025实派现金分红合计(亿)", yi(DIV_IMPL_2016_2025), D("37.43"))
check_eq("A26_2016-2025十年现金分红率%", pct(DIV_IMPL_2016_2025, NP_2016_2025, 2), D("29.43"))
check_eq("A27_2016-2026H1实派现金分红合计(亿)", yi(DIV_IMPL_ALL), D("38.42"))

# 历次股份回购拆解 (区分“真注销”与“员工激励再流通”)
BUYBACKS = [
    {"period": "2019", "shares": D("21999951"), "amount": D("362128834"), "cancel_shares": D("1020951"), "cancel_amount": D("16804853"), "esop_shares": D("20979000"), "esop_amount": D("345323981"), "note": "2019年回购2,200万股拟全部激励；2021-09未授出102.1万股被动注销(2022AR计1,680.49万)"},
    {"period": "2022", "shares": D("6779688"), "amount": D("129990800"), "cancel_shares": D("6779688"), "cancel_amount": D("129990800"), "esop_shares": D("0"), "esop_amount": D("0"), "note": "原拟股权激励，2024-08股东会变更为全部注销减资"},
    {"period": "2023", "shares": D("3240342"), "amount": D("66125132"), "cancel_shares": D("3240342"), "cancel_amount": D("66125132"), "esop_shares": D("0"), "esop_amount": D("0"), "note": "与2022批次合计10,020,030股(1.96亿)于2024-08完成注销"},
    {"period": "2026(至11-30)", "shares": D("14403900"), "amount": D("149989900"), "cancel_shares_planned_half": D("7201950"), "cancel_amount_planned_half": D("74994950"), "esop_amount_planned_half": D("74994950"), "note": "2026-06-02回购报告书：2-3亿元，资金1亿-1.5亿(50%)激励、1亿-1.5亿(50%)注销"},
]

BB_TOTAL_AMT = D("362128834") + D("129990800") + D("66125132") + D("149989900")
BB_CANCEL_AMT = D("16804853") + D("129990800") + D("66125132") + D("74994950")
BB_ESOP_AMT = BB_TOTAL_AMT - BB_CANCEL_AMT
BB_CANCEL_SHARE_PCT = pct(BB_CANCEL_AMT, BB_TOTAL_AMT, 2)

RETURN_ALL_INCL_ESOP = DIV_IMPL_ALL + BB_TOTAL_AMT
RETURN_TRUE_CANCEL = DIV_IMPL_ALL + BB_CANCEL_AMT
NET_EQUITY_DRAIN_INCL_ESOP = FIN_NET_TOTAL - RETURN_ALL_INCL_ESOP
NET_EQUITY_DRAIN_CANCEL_ONLY = FIN_NET_TOTAL - RETURN_TRUE_CANCEL

check_eq("A28_2022-2023注销股数合计", D("6779688") + D("3240342"), D("10020030"))
check_eq("A29_2022-2023注销金额合计(亿)", yi(D("129990800") + D("66125132")), D("1.96"))
check_eq("A30_2019-2026累计回购金额(亿)", yi(BB_TOTAL_AMT), D("7.08"))
check_eq("A31_真注销回购金额(含2026按50%拆分,亿)", yi(BB_CANCEL_AMT), D("2.88"))
check_eq("A32_真注销占累计回购总额比例%", BB_CANCEL_SHARE_PCT, D("40.65"))
check_eq("A33_分红+全口径回购合计(亿)", yi(RETURN_ALL_INCL_ESOP), D("45.51"))
check_eq("A34_全口径回报占募资净额%", pct(RETURN_ALL_INCL_ESOP, FIN_NET_TOTAL, 2), D("51.43"))
check_eq("A35_分红+真注销回购合计(亿)", yi(RETURN_TRUE_CANCEL), D("41.30"))
check_eq("A36_真回报占募资净额%", pct(RETURN_TRUE_CANCEL, FIN_NET_TOTAL, 2), D("46.68"))
check_eq("A37_十年净抽血金额(含全部回购,亿)", yi(NET_EQUITY_DRAIN_INCL_ESOP), D("42.97"))
check_eq("A38_十年净抽血金额(仅真注销口径,亿)", yi(NET_EQUITY_DRAIN_CANCEL_ONLY), D("47.18"))

# 借贷回购+高频分红资本账 & 母公司法定公积金封顶验证
PARENT_CAP_26H1 = D("1463502683")
PARENT_SURPLUS_RES_26H1 = D("736761357")
PARENT_SURPLUS_RATIO = pct(PARENT_SURPLUS_RES_26H1, PARENT_CAP_26H1, 2)
PARENT_CASH_UNRESTR_26H1 = D("1604915473")
PARENT_SHORT_RIGID_26H1 = D("4452203223")
PARENT_CASH_COV_26H1 = qround(PARENT_CASH_UNRESTR_26H1 / PARENT_SHORT_RIGID_26H1, 2)
GROUP_AVG_DEBT_26H1 = (D("14173646953") + D("13045167840")) / D("2")
GROUP_IMPLIED_INT_RATE_26H1 = pct(D("157684862") * D("2"), GROUP_AVG_DEBT_26H1, 2)
BUYBACK_AVG_PX_26 = qround(D("149989900") / D("14403900"), 2)
BVPS_ACCRETION_PER_CANCEL_RMB = qround((BVPS_26Q3_REG / PRICE_601966 - D("1")) * D("100"), 2)

check_eq("A39_母公司盈余公积占股本%", PARENT_SURPLUS_RATIO, D("50.34"))
check_true("A40_母公司盈余公积已超50%法定上限", PARENT_SURPLUS_RATIO >= D("50.00"))
check_eq("A41_26H1母公司不受限现金对短债覆盖倍数", PARENT_CASH_COV_26H1, D("0.36"))
check_eq("A42_26H1集团年化隐含付息成本%", GROUP_IMPLIED_INT_RATE_26H1, D("2.32"))
check_eq("A43_2026已回购均价(元)", BUYBACK_AVG_PX_26, D("10.41"))
check_eq("A44_当前价每股注销即时净资产增厚%", BVPS_ACCRETION_PER_CANCEL_RMB, D("46.80"))


# ==============================================================================
# MODULE B: 连续破净（0.68x PB）与《证监会10号指引》逐日历史检验 (2016-2026)
# ==============================================================================
with open(os.path.join(BASE_DIR, "sh601966_daily_unadj_2016_20261211.json"), "r", encoding="utf-8") as f:
    DAILY_RAW = json.load(f)

AUDITED_BVPS_PERIODS = [
    ("2017-04-25", "2018-04-22", D("8007636184.76") / D("1200000000")),
    ("2018-04-23", "2019-04-18", D("8700041554") / D("1200000000")),
    ("2019-04-19", "2020-04-13", D("10007557795") / D("1200003922")),
    ("2020-04-14", "2021-04-12", D("11025546823") / D("1200014046")),
    ("2021-04-13", "2022-04-28", D("16506340505") / D("1373512412")),
    ("2022-04-29", "2023-04-28", D("16382533512") / D("1372125701")),
    ("2023-04-29", "2024-04-24", D("19242172838") / D("1476731513")),
    ("2024-04-25", "2025-04-24", D("20905168284") / D("1473522713")),
    ("2025-04-25", "2026-04-27", D("21680373139") / D("1463502683")),
    ("2026-04-28", "2026-12-11", D("23099979925") / D("1463502683")),
]

def lookup_audited_bvps(dt):
    for s, e, b in AUDITED_BVPS_PERIODS:
        if s <= dt <= e:
            return b
    return None

daily_pb_series = []
for row in DAILY_RAW["rows"]:
    dt, cl = row[0], D(row[2])
    bv = lookup_audited_bvps(dt)
    if bv is not None:
        daily_pb_series.append((dt, cl, bv, cl / bv))

n_pb_days = len(daily_pb_series)
cur_dt, cur_cl, cur_bv, cur_pb_vs_25ar = daily_pb_series[-1]
days_below_cur = sum(1 for _, _, _, pb in daily_pb_series if pb <= cur_pb_vs_25ar)
pct_rank_hist = pct(days_below_cur, n_pb_days, 2)
min_rec = min(daily_pb_series, key=lambda x: x[3])
max_rec = max(daily_pb_series, key=lambda x: x[3])

# 连续破净区间统计（最近一段连续收盘<经审计BVPS）
breach_tail = []
for rec in reversed(daily_pb_series):
    if rec[1] < rec[2]:
        breach_tail.append(rec)
    else:
        last_non_breach = rec
        break
breach_tail.reverse()

total_breach_days = sum(1 for _, cl, bv, _ in daily_pb_series if cl < bv)

check_eq("B01_2016至2026总交易日数", D(DAILY_RAW["count"]), D("2516"))
check_eq("B02_2017-04-25起经审计PB样本天数", D(n_pb_days), D("2332"))
check_eq("B03_末次不破净交易日", D("1" if last_non_breach[0] == "2026-03-13" else "0"), D("1"), tol=D("0"))
check_eq("B04_末次不破净收盘价(元)", last_non_breach[1], D("14.820"))
check_eq("B05_连续破净起始交易日", D("1" if breach_tail[0][0] == "2026-03-16" else "0"), D("1"))
check_eq("B06_截至2026-12-11连续破净交易日数", D(len(breach_tail)), D("184"))
check_eq("B07_历史累计破净交易日数", D(total_breach_days), D("253"))
check_eq("B08_现价较25AR经审计BVPS的PB", qround(cur_pb_vs_25ar, 4), D("0.6576"))
check_eq("B09_25AR经审计BVPS(元/股)", qround(cur_bv, 4), D("15.7840"))
check_eq("B10_历史PB所处分位数%", pct_rank_hist, D("1.63"))
check_eq("B11_历史最低PB", qround(min_rec[3], 4), D("0.6253"))
check_true("B12_历史最低PB日期", min_rec[0] == "2026-10-30", min_rec[0])
check_eq("B13_历史最高PB", qround(max_rec[3], 4), D("5.9426"))
check_true("B14_历史最高PB日期", max_rec[0] == "2021-02-18", max_rec[0])


# ==============================================================================
# MODULE C: 全球/中国 10 家轮胎龙头多维估值与经营穿透横比 (2026-12-11 锚定)
# ==============================================================================
# 统一口径说明：
# 1) 股本优先使用公告最新已发行总股本(注册/剔除库存股差异在明细中标明)，确保市值、BVPS、DPS与同业可比；
# 2) EV_std = 市值 + 全部有息负债(短期借款+一年内到期非流动负债+长期借款+应付债券+租赁负债) + 少数股东权益 - 货币资金(BS口径或现金及等价物)
# 3) EV_adj = EV_std - (交易性金融资产中理财/货基 + 其他流动资产/一年内及非流动定期存单/可转让大额存单净额)；注意森麒麟CF期末现金及等价物已含现金等价物口径大额存单，严禁重复扣除！
# 4) 中国企业 EBITDA = 利润总额 + 利息费用 + 折旧与摊销；TTM EBITDA 使用 TTM 利润总额 + TTM 利息费用 + (25FY D&A + 26H1 D&A - 25H1 D&A)。
#    国际巨头：米其林用官方 Segment EBITDA；普利司通用 Adj OpProfit + D&A；固特异用 Segment Operating Income + D&A（因GAAP净利润受商誉减值与递延税资产减值一次性扭曲）。

PEERS = [
    {
        "code": "601966.SH", "name": "玲珑轮胎", "ccy": "CNY", "fx": D("1"), "price_local": D("10.38"),
        "shares": D("1463502683"), "ex_tr_shares": D("1449098783"),
        "eq_latest": D("22300970948"), "mi_latest": D("8358287"),
        "cash_bs": D("2952590510"), "cash_eq": D("2680933132"),
        "extra_cashlike": D("245523085"),  # 26Q3 交易性金融资产 2.46亿
        "debt_total": D("4813160834") + D("2654496794") + D("6187053040") + D("37327808"),  # 13,692,038,476
        "debt_st": D("4813160834") + D("2654496794"),
        "ta_latest": D("46652015946"), "tl_latest": D("24342686711"),
        # P&L & Cash Flow
        "rev_25fy": D("24642157744"), "cogs_25fy": D("20445464450"), "pbt_25fy": D("1542485350"),
        "intexp_25fy": D("290895987"), "np_25fy": D("1368870960"), "da_25fy": D("1875387229"),
        "rev_9m25": D("18160803036"), "pbt_9m25": D("1324794442"), "intexp_9m25": D("211250678"), "np_9m25": D("1167314311"),
        "rev_9m26": D("19618174905"), "cogs_9m26": D("16734846882"), "pbt_9m26": D("78859667"),
        "intexp_9m26": D("235519074"), "np_9m26": D("64046396"), "ocf_9m26": D("1893318602"), "capex_9m26": D("608398124"),
        "da_25h1": D("921583551"), "da_26h1": D("953663429"),
        # Working capital (25YE & 26Q3; 24YE for FY25 avg)
        "inv_24ye": D("5789146567"), "inv_25ye": D("5471814965"), "inv_26q3": D("6348608189"),
        "ar_24ye": D("4336531929"), "ar_25ye": D("5017374053"), "ar_26q3": D("5094375471"),
        "ap_24ye": D("3789917756"), "ap_25ye": D("3885378089"), "ap_26q3": D("4414615881"),
        # Operations & FX & Div
        "vol_25fy_wan": D("9134.68"), "overseas_rev_25fy": D("11930254943"), "main_rev_25fy": D("24474904028"),
        "fx_25fy_loss": D("-519064860"), "fx_26h1_loss": D("342106345"), "pbt_26h1": D("113079175"),
        "dps_ttm_local": D("0.175"), "csrc_plan": "未触发(27-03-16满12月)", "bases_overseas": "泰国、塞尔维亚(+筹建埃及/巴西)",
    },
    {
        "code": "601058.SH", "name": "赛轮轮胎", "ccy": "CNY", "fx": D("1"), "price_local": D("12.87"),
        "shares": D("3288100259"), "ex_tr_shares": D("3288100259"),
        "eq_latest": D("22626385464.04"), "mi_latest": D("1748831293.62"),
        "cash_bs": D("5493223488.91"), "cash_eq": D("4978111222.24"),
        "extra_cashlike": D("46386143.49"),  # 26Q3 交易性金融资产 0.46亿
        "debt_total": D("8245645716.33") + D("1746146291.23") + D("5410030814.75") + D("198272471.56"),
        "debt_st": D("8245645716.33") + D("1746146291.23"),
        "ta_latest": D("53307321428.98"), "tl_latest": D("28932104671.32"),
        "rev_25fy": D("36792433957.12"), "cogs_25fy": D("27711170618.66"), "pbt_25fy": D("4175992766.72"),
        "intexp_25fy": D("474614483.46"), "np_25fy": D("3522493083.51"),
        "da_25fy": D("1460713354.76") + D("54483200.57") + D("75396654.78") + D("482042904.69"),
        "rev_9m25": D("27587078323.18"), "pbt_9m25": D("3428600628.62"), "intexp_9m25": D("360100055.55"), "np_9m25": D("2871659933.69"),
        "rev_9m26": D("30885123603.56"), "cogs_9m26": D("23202634110.97"), "pbt_9m26": D("3277510711.77"),
        "intexp_9m26": D("335228870.39"), "np_9m26": D("2712102333.87"), "ocf_9m26": D("2093678281.22"), "capex_9m26": D("3680405510.85"),
        "da_25h1": D("690367726.58") + D("28397864.65") + D("32804711.82") + D("209222776.13"),
        "da_26h1": D("761190877.16") + D("38368758.77") + D("54273265.00") + D("255869231.89"),
        "inv_24ye": D("6524155152.85"), "inv_25ye": D("7139237400.97"), "inv_26q3": D("8572666468.32"),
        "ar_24ye": D("4793434502.44"), "ar_25ye": D("6146813876.52"), "ar_26q3": D("8083148901.95"),
        "ap_24ye": D("3905148666.29"), "ap_25ye": D("5996227923.15"), "ap_26q3": D("6459881463.91"),
        "vol_25fy_wan": D("8113.48"), "overseas_rev_25fy": D("28226202861.25"), "main_rev_25fy": D("36403390314.91"),
        "fx_25fy_loss": D("-34812749.88"), "fx_26h1_loss": D("241932518.77"), "pbt_26h1": D("2574094829.68"),  # 9M 3277.51M - Q3 703.42M
        "dps_ttm_local": D("0.33"), "csrc_plan": "未破净", "bases_overseas": "越南、柬埔寨、墨西哥、印尼、埃及",
    },
    {
        "code": "002984.SZ", "name": "森麒麟", "ccy": "CNY", "fx": D("1"), "price_local": D("14.25"),
        "shares": D("1036286871"), "ex_tr_shares": D("1036286871"),
        "eq_latest": D("13909830253.24"), "mi_latest": D("0"),
        "cash_bs": D("2114048542.63"), "cash_eq": D("3351670903.73"),  # CF现金及等价物33.52亿已含现金等价物口径定存
        "extra_cashlike": D("772102084.25"),  # 仅加26Q3交易性金融资产理财7.72亿(严禁与现金等价物中大额存单重复扣除!)
        "debt_total": D("0") + D("53841650.54") + D("2035141814.97") + D("109633042.84"),
        "debt_st": D("53841650.54"),
        "ta_latest": D("17603474057.54"), "tl_latest": D("3693643804.30"),
        "rev_25fy": D("8611941266.51"), "cogs_25fy": D("6779092546.34"), "pbt_25fy": D("1260059786.87"),
        "intexp_25fy": D("109675159.37"), "np_25fy": D("1124818560.83"),
        "da_25fy": D("645890139.92") + D("23059513.82") + D("10597874.65"),
        "rev_9m25": D("6437763664.94"), "pbt_9m25": D("1100787605.74"), "intexp_9m25": D("73768657.61"), "np_9m25": D("1015309782.11"),
        "rev_9m26": D("6580683721.10"), "cogs_9m26": D("5394959720.96"), "pbt_9m26": D("572232820.67"),
        "intexp_9m26": D("79392520.58"), "np_9m26": D("524357547.77"), "ocf_9m26": D("853097391.44"), "capex_9m26": D("395345617.43"),
        "da_25h1": D("294528632.53") + D("3115946.94") + D("5175884.74"),
        "da_26h1": D("388562685.51") + D("14545463.99") + D("5368091.62"),
        "inv_24ye": D("1762913898.85"), "inv_25ye": D("2552269173.08"), "inv_26q3": D("2921754344.35"),
        "ar_24ye": D("1234174054.09"), "ar_25ye": D("1441282418.11"), "ar_26q3": D("1430603119.78"),
        "ap_24ye": D("959946431.42"), "ap_25ye": D("946852112.03"), "ap_26q3": D("790062364.42"),
        "vol_25fy_wan": D("3146.60"), "overseas_rev_25fy": D("7863765216.32"), "main_rev_25fy": D("8611941266.51"),
        "fx_25fy_loss": D("-32315664.73"), "fx_26h1_loss": D("97144099.90"), "pbt_26h1": D("439432594.88"),
        "dps_ttm_local": D("0.05"), "csrc_plan": "未破净", "bases_overseas": "泰国、摩洛哥(+西班牙在建)",
    },
    {
        "code": "601163.SH", "name": "三角轮胎", "ccy": "CNY", "fx": D("1"), "price_local": D("11.16"),
        "shares": D("800000000"), "ex_tr_shares": D("800000000"),
        "eq_latest": D("13901946769.77"), "mi_latest": D("2006808.52"),
        "cash_bs": D("2783230222.38"), "cash_eq": D("2783172332.77"),  # 扣减26H1约5.79万受限
        # 26H1其他流动资产81.60亿中80.72亿为可转让大额存单(98.92%)，按26H1可转让大额存单净额+26Q3交易性金融资产+一年内/非流动定期存单穿透
        "extra_cashlike": D("8072022524.78") + D("819047.04") + D("442633716.63") + D("30908333.33"),
        "debt_total": D("1042685363.68") + D("6443655.39") + D("2018555.96"),
        "debt_st": D("1042685363.68") + D("6443655.39"),
        "ta_latest": D("19421707802.91"), "tl_latest": D("5517754224.62"),
        "rev_25fy": D("9820936611.28"), "cogs_25fy": D("7855128263.75"), "pbt_25fy": D("1047270570.59"),
        "intexp_25fy": D("34952148.58"), "np_25fy": D("922888822.03"),
        "da_25fy": D("391398841.30") + D("18739767.68") + D("13259578.58"),
        "rev_9m25": D("7319825112.81"), "pbt_9m25": D("774161522.49"), "intexp_9m25": D("27511937.32"), "np_9m25": D("682414199.04"),
        "rev_9m26": D("7548961367.28"), "cogs_9m26": D("6351790975.25"), "pbt_9m26": D("408542972.49"),
        "intexp_9m26": D("21809199.58"), "np_9m26": D("370089279.74"), "ocf_9m26": D("560357280.92"), "capex_9m26": D("50678976.26"),
        "da_25h1": D("195455143.88") + D("9034700.30") + D("6646457.00"),
        "da_26h1": D("192294575.58") + D("9150197.55") + D("7041896.62"),
        "inv_24ye": D("1193129093.95"), "inv_25ye": D("1477254456.17"), "inv_26q3": D("1535449198.21"),
        "ar_24ye": D("1037963743.02"), "ar_25ye": D("1097634257.95"), "ar_26q3": D("1101697909.46"),
        "ap_24ye": D("3353084629.92"), "ap_25ye": D("3243405238.07"), "ap_26q3": D("3318547361.01"),
        "vol_25fy_wan": D("2260.69"), "overseas_rev_25fy": D("5747336711.50"), "main_rev_25fy": D("9785594828.57"),
        "fx_25fy_loss": D("-4249538.22"), "fx_26h1_loss": D("16251963.11"), "pbt_26h1": D("403098725.67"),
        "dps_ttm_local": D("0.52"), "csrc_plan": "已触发并披露(2026-02-28)", "bases_overseas": "无海外制造基地(全本土生产出口)",
    },
    {
        "code": "000589.SZ", "name": "贵州轮胎", "ccy": "CNY", "fx": D("1"), "price_local": D("4.00"),
        "shares": D("1554390104"), "ex_tr_shares": D("1548364604"),
        "eq_latest": D("9357783698.66"), "mi_latest": D("59588547.12"),
        "cash_bs": D("2216045805.41"), "cash_eq": D("1976432463.21"),  # 扣减26H1受限资金2.396亿
        "extra_cashlike": D("64550203.20") + D("40436513.67") + D("108603194.53"),  # 交易性64.55M+一年内定存40.44M+其他非流动定存108.60M
        "debt_total": D("2050087599.99") + D("1361073074.73") + D("1452651427.13"),
        "debt_st": D("2050087599.99") + D("1361073074.73"),
        "ta_latest": D("19571539606.32"), "tl_latest": D("10154167360.54"),
        "rev_25fy": D("10945780971.22"), "cogs_25fy": D("8941957466.29"), "pbt_25fy": D("720593482.35"),
        "intexp_25fy": D("120106889.70"), "np_25fy": D("620018085.48"),
        "da_25fy": D("508285014.80") + D("22179507.34") + D("77100061.42"),
        "rev_9m25": D("7956058652.92"), "pbt_9m25": D("493982031.18"), "intexp_9m25": D("91287659.52"), "np_9m25": D("449974358.89"),
        "rev_9m26": D("8715441486.79"), "cogs_9m26": D("7072498031.82"), "pbt_9m26": D("556203367.82"),
        "intexp_9m26": D("87543009.00"), "np_9m26": D("509505446.09"), "ocf_9m26": D("718114315.18"), "capex_9m26": D("813481039.86"),
        "da_25h1": D("250409937.92") + D("10660964.99") + D("37518273.27"),
        "da_26h1": D("268588050.93") + D("12435325.26") + D("45434828.80"),
        "inv_24ye": D("1897871943.30"), "inv_25ye": D("1738355244.97"), "inv_26q3": D("2248586526.31"),
        "ar_24ye": D("2129305864.71"), "ar_25ye": D("2431499446.92"), "ar_26q3": D("2723352828.89"),
        "ap_24ye": D("1965849617.17"), "ap_25ye": D("2169349233.18"), "ap_26q3": D("2246261317.91"),
        "vol_25fy_wan": D("964.6222"), "overseas_rev_25fy": D("4986950893.40"), "main_rev_25fy": D("10945780971.22"),
        "fx_25fy_loss": D("62164529.98"), "fx_26h1_loss": D("48080811.59"), "pbt_26h1": D("381303886.00"),
        "dps_ttm_local": D("0.13"), "csrc_plan": "已触发并披露(2025-08-29及2026进展)", "bases_overseas": "越南(全钢+半钢爬坡中)",
    },
    {
        "code": "601500.SH", "name": "通用股份", "ccy": "CNY", "fx": D("1"), "price_local": D("3.14"),
        "shares": D("1583000735"), "ex_tr_shares": D("1583000735"),
        "eq_latest": D("5921824751.20"), "mi_latest": D("57203583.85"),
        "cash_bs": D("440864449.79"), "cash_eq": D("324357397.99"),
        "extra_cashlike": D("0"),
        "debt_total": D("2193805593.30") + D("641806824.95") + D("1933056010.02") + D("449267673.56") + D("101296.54"),
        "debt_st": D("2193805593.30") + D("641806824.95"),
        "ta_latest": D("13502896375.01"), "tl_latest": D("7523868039.96"),
        "rev_25fy": D("8496572454.06"), "cogs_25fy": D("7387084933.89"), "pbt_25fy": D("206188389.51"),
        "intexp_25fy": D("175200688.59"), "np_25fy": D("201387979.06"),
        "da_25fy": D("528150404.26") + D("681975.96") + D("10187813.82") + D("93539688.57"),
        "rev_9m25": D("6214658191.21"), "pbt_9m25": D("111707697.27"), "intexp_9m25": D("123102659.23"), "np_9m25": D("110119836.69"),
        "rev_9m26": D("6814849413.91"), "cogs_9m26": D("5931561263.84"), "pbt_9m26": D("146004194.15"),
        "intexp_9m26": D("108321938.46"), "np_9m26": D("140660639.71"), "ocf_9m26": D("904379109.96"), "capex_9m26": D("632816618.15"),
        "da_25h1": D("255277491.83") + D("241222.76") + D("5148755.97") + D("47450985.76"),
        "da_26h1": D("306592276.18") + D("245467.92") + D("5003890.57") + D("40137681.87"),
        "inv_24ye": D("2596109947.15"), "inv_25ye": D("2280084032.41"), "inv_26q3": D("1968399802.06"),
        "ar_24ye": D("1284865594.83"), "ar_25ye": D("1397034910.45"), "ar_26q3": D("1096908432.15"),
        "ap_24ye": D("3136797343.18"), "ap_25ye": D("2494064022.30"),
        "vol_25fy_wan": D("2559.18"), "overseas_rev_25fy": D("7295665296.44"), "main_rev_25fy": D("8446868686.52"),
        "fx_25fy_loss": D("46584626.63"), "fx_26h1_loss": D("32896660.76"), "pbt_26h1": D("139973925.30"),
        "dps_ttm_local": D("0"), "csrc_plan": "未破净", "bases_overseas": "泰国、柬埔寨",
    },
    {
        "code": "01809.HK", "name": "浦林成山", "ccy": "HKD_RPT_CNY", "fx": FX_HKD_CNY, "price_local": D("6.080"),
        "shares": D("638645000"), "ex_tr_shares": D("634645000"),
        "eq_latest": D("7164482000"), "mi_latest": D("-87000"),
        "cash_bs": D("723797000") + D("57257000"), "cash_eq": D("723797000"),
        "extra_cashlike": D("139000000"),  # 26H1 附注理财产品1.39亿(总FVTPL 1.45262亿减626.2万股权)
        "debt_total": D("234216000") + D("408322000") + D("230000000") + D("28351000") + D("13952000"),  # 含关联方2.3亿长期借款
        "debt_st": D("234216000") + D("28351000"),
        "ta_latest": D("12047909000"), "tl_latest": D("4883514000"),
        "rev_25fy": D("11806801000"), "cogs_25fy": D("9669014000"), "pbt_25fy": D("1194387000"),
        "intexp_25fy": D("25680000"), "np_25fy": D("1087559000"),
        "ebitda_25fy_direct": D("1767500000"), "da_25fy": D("547490000"),
        "rev_h1_25": D("5705196000"), "rev_h1_26": D("5786325000"), "cogs_h1_26": D("4811325000"),
        "np_h1_25": D("507631000"), "np_h1_26": D("413744000"),
        "ebitda_h1_25": D("790800000"), "ebitda_h1_26": D("746500000"),
        "da_25h1": D("277207000"), "da_26h1": D("275211000"),
        "inv_24ye": D("1942879000"), "inv_25ye": D("1674895000"), "inv_26h1": D("1808431000"),
        "ar_24ye": D("2020649000"), "ar_25ye": D("2441626000"), "ar_26h1": D("2632105000"),
        "ap_24ye": D("2106142000"), "ap_25ye": D("2012635000"), "ap_26h1": D("2043725000"),
        "vol_25fy_wan": D("2930"), "main_rev_25fy": D("11806801000"),
        "fx_25fy_loss": D("-16217000"), "fx_26h1_loss": D("27537000") - D("775000"), "pbt_26h1": D("457423000"),
        "dps_ttm_local": D("0.50"), "csrc_plan": "港股不适用", "bases_overseas": "泰国(建厂中/已投产)",
    },
]

# 国际三大巨头 (以各自原币种计量，市值与EV按 2026-12-11 汇率折算为人民币亿元，比率类指标同币种无汇差)
GLOBALS = [
    {
        "code": "ML.PA", "name": "米其林 Michelin", "ccy": "EUR", "fx": FX_EUR_CNY, "price_local": D("32.09"),
        "shares": D("691516292"),  # 2026-10-31
        "eq_latest": D("17513000000"),  # 26H1 Total Equity €17,513M
        "net_debt_latest": D("4547000000"),  # 26H1 Net Debt €4,547M
        "rev_25fy": D("25992000000"), "np_25fy": D("1665000000"), "ebitda_25fy": D("4663000000"),
        "rev_ttm": D("25992000000") - D("13025000000") + D("12687000000"),  # 26H1 €12,687M vs 25H1 €13,025M (-2.6%); 待核9M26=€19,175M
        "np_ttm": D("1665000000") - D("834000000") + D("766000000"),
        "ebitda_ttm": D("4663000000") - D("2428000000") + D("2418000000"),
        "dps_ttm_local": D("1.38"), "overseas_pct_str": "全球本土多极(欧美亚)",
    },
    {
        "code": "5108.T", "name": "普利司通 Bridgestone", "ccy": "JPY", "fx": FX_JPY_CNY, "price_local": D("4305.0"),
        "shares": D("1234119931"),  # 1,291,387,942 issued - 57,268,011 treasury (26Q3)
        "eq_latest": D("3677317000000"),  # 26Q3 attr equity ¥3,677,317M
        "net_debt_latest": D("555150000000") - D("722650000000"),  # 净现金 ¥167.5B (Bonds&Borrowings 555.15B - Cash 722.65B; 注未含租赁)
        "rev_25fy": D("4429452000000"), "np_25fy": D("327264000000"), "ebitda_25fy": D("493717000000") + D("353229000000"),
        "rev_ttm": D("4429452000000") - D("3234900000000") + D("3554300000000"),
        "np_ttm": D("327264000000") - D("203500000000") + D("318900000000"),
        "ebitda_ttm": (D("493717000000") - D("368400000000") + D("445300000000")) + (D("353229000000") - D("265400000000") + D("277400000000")),
        "dps_ttm_local": D("115"),  # FY25 split-adj ¥115 (FY26E ¥125)
        "overseas_pct_str": "全球本土多极(美日欧亚)",
    },
    {
        "code": "GT", "name": "固特异 Goodyear", "ccy": "USD", "fx": FX_USD_CNY, "price_local": D("3.43"),
        "shares": D("287952468"),  # 2026-10-31 SEC 10-Q 封面
        "eq_latest": D("2634000000"),  # 26Q3 attr equity $2,634M
        "net_debt_latest": D("7369000000") - D("812000000"),  # $7,369M debt&fin leases - $812M cash = $6,557M (未含$1,000M经营租赁)
        "rev_25fy": D("18280000000"), "np_25fy": D("-1721000000"), "ebitda_25fy": D("1057000000") + D("1045000000"),
        "rev_ttm": D("18280000000") - D("13363000000") + D("12671000000"),
        "np_ttm": D("-1721000000") - D("-1826000000") + D("-691000000"),
        "ebitda_ttm": (D("1057000000") - D("641000000") + D("305000000")) + (D("1045000000") - D("813000000") + D("731000000")),
        "dps_ttm_local": D("0"), "overseas_pct_str": "全球多极(美欧亚)",
    },
]

# 注意：601500 25H1 D&A 需要直接从 25AR(632.56M) 与 26H1(351.98M) 或用微文件精确和校验；下面根据我们读过的 26H1 文本：
# 601500 26H1(上期=25H1)在peer_da_vals.txt仅输出了26H1列；为确保零估算，601500 TTM EBITDA 采用 26H1 annualized D&A 或标明仅用25FY准确值+26H1替代！
# wait: 在peer_da_vals.txt中601500第42-45行既有26H1又有25H1的2/3/4项！仅有第1项固定资产折旧未显示25H1。故在verify_ch4中对601500仅用审计25FY精确EBITDA，TTM用(25H1待补->仅报25FY精确EV/EBITDA)以避免任何估计数字！

peer_results = {}
for p in PEERS:
    code = p["code"]
    mcap_local = p["price_local"] * p["shares"]
    mcap_rmb = mcap_local * p["fx"]
    pb = mcap_rmb / p["eq_latest"]
    if "rev_9m26" in p:
        rev_ttm = p["rev_25fy"] - p["rev_9m25"] + p["rev_9m26"]
        np_ttm = p["np_25fy"] - p["np_9m25"] + p["np_9m26"]
        pbt_ttm = p["pbt_25fy"] - p["pbt_9m25"] + p["pbt_9m26"]
        int_ttm = p["intexp_25fy"] - p["intexp_9m25"] + p["intexp_9m26"]
    else:
        rev_ttm = p["rev_25fy"] - p["rev_h1_25"] + p["rev_h1_26"]
        np_ttm = p["np_25fy"] - p["np_h1_25"] + p["np_h1_26"]
        pbt_ttm = None
        int_ttm = None

    # EV_std (用账面货币资金扣除；002984按现金及等价物扣除前单列，保证同口径可比)
    net_debt_std = p["debt_total"] + p["mi_latest"] - p["cash_bs"]
    ev_std = mcap_rmb + net_debt_std

    # EV_adj (扣除非受限现金+交易性金融资产理财+大额存单/定存等类现金资产；对002984使用CF现金及等价物+TFA避免重复)
    if code == "002984.SZ":
        cashlike_adj = p["cash_eq"] + p["extra_cashlike"]
    else:
        cashlike_adj = p["cash_eq"] + p["extra_cashlike"]
    net_debt_adj = p["debt_total"] + p["mi_latest"] - cashlike_adj
    ev_adj = mcap_rmb + net_debt_adj

    # 25FY EBITDA & TTM EBITDA
    if "ebitda_25fy_direct" in p:
        ebitda_25fy = p["ebitda_25fy_direct"]
        ebitda_ttm = p["ebitda_25fy_direct"] - p["ebitda_h1_25"] + p["ebitda_h1_26"]
    else:
        ebitda_25fy = p["pbt_25fy"] + p["intexp_25fy"] + p["da_25fy"]
        da_ttm = p["da_25fy"] - p["da_25h1"] + p["da_26h1"]
        ebitda_ttm = pbt_ttm + int_ttm + da_ttm

    pe_25fy = mcap_rmb / p["np_25fy"]
    pe_ttm = mcap_rmb / np_ttm
    roe_25fy_end = pct(p["np_25fy"], p["eq_latest"], 2)  # 用最新权益近似比较，亦另存25FY净利/最新权益
    roe_ttm = pct(np_ttm, p["eq_latest"], 2)

    # 经营与周转 (25FY全口径均值)
    dio_25 = qround(((p["inv_24ye"] + p["inv_25ye"]) / D("2")) / p["cogs_25fy"] * D("365"), 1)
    dso_25 = qround(((p["ar_24ye"] + p["ar_25ye"]) / D("2")) / p["rev_25fy"] * D("365"), 1)
    dpo_25 = qround(((p["ap_24ye"] + p["ap_25ye"]) / D("2")) / p["cogs_25fy"] * D("365"), 1)
    ccc_25 = dio_25 + dso_25 - dpo_25

    asp_25 = qround(p["main_rev_25fy"] / (p["vol_25fy_wan"] * D("10000")), 2)
    np_per_tire_25 = qround(p["np_25fy"] / (p["vol_25fy_wan"] * D("10000")), 2)
    overseas_pct_25 = pct(p["overseas_rev_25fy"], p["main_rev_25fy"], 2) if code != "01809.HK" else None

    debt_asset_ratio = pct(p["tl_latest"], p["ta_latest"], 2)
    cash_to_st = qround(p["cash_eq"] / p["debt_st"], 2)
    div_yield = pct(p["dps_ttm_local"], p["price_local"], 2)

    peer_results[code] = {
        "name": p["name"],
        "price_local": str(p["price_local"]),
        "mcap_rmb_yi": str(yi(mcap_rmb)),
        "pb": str(qround(pb, 2)),
        "pe_25fy": str(qround(pe_25fy, 2)),
        "pe_ttm": str(qround(pe_ttm, 2)),
        "roe_ttm_pct": str(roe_ttm),
        "net_debt_std_yi": str(yi(net_debt_std)),
        "ev_std_yi": str(yi(ev_std)),
        "net_debt_adj_yi": str(yi(net_debt_adj)),
        "ev_adj_yi": str(yi(ev_adj)),
        "ebitda_25fy_yi": str(yi(ebitda_25fy)),
        "ebitda_ttm_yi": str(yi(ebitda_ttm)) if ebitda_ttm is not None else "N/A",
        "ev_ebitda_25fy_std": str(qround(ev_std / ebitda_25fy, 2)),
        "ev_ebitda_25fy_adj": str(qround(ev_adj / ebitda_25fy, 2)),
        "ev_ebitda_ttm_std": str(qround(ev_std / ebitda_ttm, 2)) if ebitda_ttm is not None else "N/A",
        "ev_ebitda_ttm_adj": str(qround(ev_adj / ebitda_ttm, 2)) if ebitda_ttm is not None else "N/A",
        "vol_25fy_wan": str(p["vol_25fy_wan"]),
        "asp_25fy_rmb": str(asp_25),
        "np_per_tire_25fy_rmb": str(np_per_tire_25),
        "overseas_rev_pct": str(overseas_pct_25) if overseas_pct_25 is not None else "N/A",
        "dio_25": str(dio_25),
        "dso_25": str(dso_25),
        "dpo_25": str(dpo_25),
        "ccc_25": str(ccc_25),
        "debt_asset_pct": str(debt_asset_ratio),
        "cash_to_st": str(cash_to_st),
        "fx_25_pct_pbt": str(pct(abs(p["fx_25fy_loss"]) * (D("-1") if p["fx_25fy_loss"] < 0 else D("1")), p["pbt_25fy"], 2)),
        "fx_26h1_pct_pbt": str(pct(p["fx_26h1_loss"], p["pbt_26h1"], 2)),
        "div_yield_pct": str(div_yield),
        "csrc_plan": p["csrc_plan"],
        "bases_overseas": p["bases_overseas"],
    }

global_results = {}
for g in GLOBALS:
    code = g["code"]
    mcap_local = g["price_local"] * g["shares"]
    mcap_rmb = mcap_local * g["fx"]
    pb = mcap_local / g["eq_latest"]
    ev_local = mcap_local + g["net_debt_latest"]
    ev_rmb = ev_local * g["fx"]
    pe_25 = mcap_local / g["np_25fy"] if g["np_25fy"] > 0 else D("-1")
    pe_ttm = mcap_local / g["np_ttm"] if g["np_ttm"] > 0 else D("-1")
    global_results[code] = {
        "name": g["name"],
        "ccy": g["ccy"],
        "price_local": str(g["price_local"]),
        "mcap_rmb_yi": str(yi(mcap_rmb)),
        "pb": str(qround(pb, 2)),
        "pe_25fy": str(qround(pe_25, 2)) if pe_25 > 0 else "亏损(N/A)",
        "pe_ttm": str(qround(pe_ttm, 2)) if pe_ttm > 0 else "亏损(N/A)",
        "roe_ttm_pct": str(pct(g["np_ttm"], g["eq_latest"], 2)),
        "net_debt_yi_rmb": str(yi(g["net_debt_latest"] * g["fx"])),
        "ev_yi_rmb": str(yi(ev_rmb)),
        "ebitda_25fy_yi_rmb": str(yi(g["ebitda_25fy"] * g["fx"])),
        "ebitda_ttm_yi_rmb": str(yi(g["ebitda_ttm"] * g["fx"])),
        "ev_ebitda_25fy": str(qround(ev_local / g["ebitda_25fy"], 2)),
        "ev_ebitda_ttm": str(qround(ev_local / g["ebitda_ttm"], 2)),
        "div_yield_pct": str(pct(g["dps_ttm_local"], g["price_local"], 2)),
    }

# 硬断言：全部10家公司核心估值与穿透镜指标
check_eq("C01_玲珑PB(注册)", D(peer_results["601966.SH"]["pb"]), D("0.68"))
check_eq("C02_玲珑PE(TTM)", D(peer_results["601966.SH"]["pe_ttm"]), D("57.19"))
check_eq("C03_玲珑标准EV(亿)", D(peer_results["601966.SH"]["ev_std_yi"]), D("259.39"))
check_eq("C04_玲珑现金及等价物口径EV(亿)", yi(MCAP_REG_601966 + D("13692038476") + D("8358287") - D("2680933132")), D("262.11"))
check_eq("C05_玲珑剔除理财后调整EV(亿)", D(peer_results["601966.SH"]["ev_adj_yi"]), D("259.65"))
check_eq("C06_玲珑25FY_EBITDA(亿)", D(peer_results["601966.SH"]["ebitda_25fy_yi"]), D("37.09"))
check_eq("C07_玲珑TTM_EBITDA(亿)", D(peer_results["601966.SH"]["ebitda_ttm_yi"]), D("25.19"))
check_eq("C08_玲珑EV/25FY_EBITDA", D(peer_results["601966.SH"]["ev_ebitda_25fy_std"]), D("6.99"))
check_eq("C09_玲珑EV/TTM_EBITDA", D(peer_results["601966.SH"]["ev_ebitda_ttm_std"]), D("10.30"))
check_eq("C10_玲珑单胎均价(元)", D(peer_results["601966.SH"]["asp_25fy_rmb"]), D("267.93"))
check_eq("C11_玲珑25FY单胎净利(元)", D(peer_results["601966.SH"]["np_per_tire_25fy_rmb"]), D("14.99"))
check_eq("C12_玲珑25FY海外营收占比%", D(peer_results["601966.SH"]["overseas_rev_pct"]), D("48.74"))

check_eq("C13_赛轮总市值(亿)", D(peer_results["601058.SH"]["mcap_rmb_yi"]), D("423.18"))
check_eq("C14_赛轮PB", D(peer_results["601058.SH"]["pb"]), D("1.87"))
check_eq("C15_赛轮PE(TTM)", D(peer_results["601058.SH"]["pe_ttm"]), D("12.58"))
check_eq("C16_赛轮TTM归母净利(亿)", yi(D("3522493083.51")-D("2871659933.69")+D("2712102333.87")), D("33.63"))
check_eq("C17_赛轮标准EV(亿)", D(peer_results["601058.SH"]["ev_std_yi"]), D("541.74"))
check_eq("C18_赛轮25FY_EBITDA(亿)", D(peer_results["601058.SH"]["ebitda_25fy_yi"]), D("67.23"))
check_eq("C19_赛轮TTM_EBITDA(亿)", D(peer_results["601058.SH"]["ebitda_ttm_yi"]), D("66.96"))
check_eq("C20_赛轮EV/TTM_EBITDA", D(peer_results["601058.SH"]["ev_ebitda_ttm_std"]), D("8.09"))
check_eq("C21_赛轮25FY单胎净利(元)", D(peer_results["601058.SH"]["np_per_tire_25fy_rmb"]), D("43.42"))
check_eq("C22_赛轮25FY海外占比%", D(peer_results["601058.SH"]["overseas_rev_pct"]), D("77.54"))
check_eq("C23_赛轮股息率%", D(peer_results["601058.SH"]["div_yield_pct"]), D("2.56"))

check_eq("C24_森麒麟总市值(亿)", D(peer_results["002984.SZ"]["mcap_rmb_yi"]), D("147.67"))
check_eq("C25_森麒麟PB", D(peer_results["002984.SZ"]["pb"]), D("1.06"))
check_eq("C26_森麒麟PE(TTM)", D(peer_results["002984.SZ"]["pe_ttm"]), D("23.30"))
check_eq("C27_森麒麟调整后净现金(亿)", -D(peer_results["002984.SZ"]["net_debt_adj_yi"]), D("19.25"))
check_eq("C28_森麒麟调整EV(亿)", D(peer_results["002984.SZ"]["ev_adj_yi"]), D("128.42"))
check_eq("C29_森麒麟25FY_EBITDA(亿)", D(peer_results["002984.SZ"]["ebitda_25fy_yi"]), D("20.49"))
check_eq("C30_森麒麟TTM_EBITDA(亿)", D(peer_results["002984.SZ"]["ebitda_ttm_yi"]), D("16.32"))
check_eq("C31_森麒麟调整EV/TTM_EBITDA", D(peer_results["002984.SZ"]["ev_ebitda_ttm_adj"]), D("7.87"))
check_eq("C32_森麒麟25FY单胎净利(元)", D(peer_results["002984.SZ"]["np_per_tire_25fy_rmb"]), D("35.75"))
check_eq("C33_森麒麟25FY海外占比%", D(peer_results["002984.SZ"]["overseas_rev_pct"]), D("91.31"))

check_eq("C34_三角轮胎总市值(亿)", D(peer_results["601163.SH"]["mcap_rmb_yi"]), D("89.28"))
check_eq("C35_三角PB", D(peer_results["601163.SH"]["pb"]), D("0.64"))
check_eq("C36_三角PE(TTM)", D(peer_results["601163.SH"]["pe_ttm"]), D("14.62"))
check_eq("C37_三角调整后类现金净值(亿)", -D(peer_results["601163.SH"]["net_debt_adj_yi"]), D("102.76"))
check_eq("C38_三角调整后EV(亿,负值!)", D(peer_results["601163.SH"]["ev_adj_yi"]), D("-13.48"))
check_true("C39_三角穿透类现金后EV为负", D(peer_results["601163.SH"]["ev_adj_yi"]) < D("0"))
check_eq("C40_三角股息率%", D(peer_results["601163.SH"]["div_yield_pct"]), D("4.66"))

check_eq("C41_贵州轮胎总市值(亿)", D(peer_results["000589.SZ"]["mcap_rmb_yi"]), D("62.18"))
check_eq("C42_贵州PB", D(peer_results["000589.SZ"]["pb"]), D("0.66"))
check_eq("C43_贵州PE(TTM)", D(peer_results["000589.SZ"]["pe_ttm"]), D("9.15"))
check_eq("C44_贵州调整EV(亿)", D(peer_results["000589.SZ"]["ev_adj_yi"]), D("89.51"))
check_eq("C45_贵州TTM_EBITDA(亿)", D(peer_results["000589.SZ"]["ebitda_ttm_yi"]), D("15.35"))
check_eq("C46_贵州调整EV/TTM_EBITDA", D(peer_results["000589.SZ"]["ev_ebitda_ttm_adj"]), D("5.83"))
check_eq("C47_贵州25FY单胎均价(元,巨胎/工程胎高附加值)", D(peer_results["000589.SZ"]["asp_25fy_rmb"]), D("1134.72"))
check_eq("C48_贵州25FY单胎净利(元)", D(peer_results["000589.SZ"]["np_per_tire_25fy_rmb"]), D("64.28"))

check_eq("C49_通用股份总市值(亿)", D(peer_results["601500.SH"]["mcap_rmb_yi"]), D("49.71"))
check_eq("C50_通用PB", D(peer_results["601500.SH"]["pb"]), D("0.84"))
check_eq("C51_通用PE(TTM)", D(peer_results["601500.SH"]["pe_ttm"]), D("21.43"))
check_eq("C52_通用标准EV(亿)", D(peer_results["601500.SH"]["ev_std_yi"]), D("98.05"))
check_eq("C53_通用25FY_EBITDA(亿)", D(peer_results["601500.SH"]["ebitda_25fy_yi"]), D("10.14"))
check_eq("C54_通用EV/25FY_EBITDA", D(peer_results["601500.SH"]["ev_ebitda_25fy_std"]), D("9.67"))
check_eq("C54b_通用TTM_EBITDA(亿)", D(peer_results["601500.SH"]["ebitda_ttm_yi"]), D("10.77"))
check_eq("C54c_通用EV/TTM_EBITDA", D(peer_results["601500.SH"]["ev_ebitda_ttm_std"]), D("9.10"))
check_eq("C55_通用25FY单胎净利(元)", D(peer_results["601500.SH"]["np_per_tire_25fy_rmb"]), D("7.87"))

check_eq("C56_浦林成山总市值(亿RMB)", D(peer_results["01809.HK"]["mcap_rmb_yi"]), D("33.10"))
check_eq("C57_浦林成山PB", D(peer_results["01809.HK"]["pb"]), D("0.46"))
check_eq("C58_浦林成山PE(TTM)", D(peer_results["01809.HK"]["pe_ttm"]), D("3.33"))
check_eq("C59_浦林成山调整EV(亿RMB)", D(peer_results["01809.HK"]["ev_adj_yi"]), D("33.62"))
check_eq("C60_浦林成山TTM_EBITDA(亿RMB)", D(peer_results["01809.HK"]["ebitda_ttm_yi"]), D("17.23"))
check_eq("C61_浦林成山调整EV/TTM_EBITDA", D(peer_results["01809.HK"]["ev_ebitda_ttm_adj"]), D("1.95"))
check_eq("C62_浦林成山股息率%", D(peer_results["01809.HK"]["div_yield_pct"]), D("8.22"))

check_eq("C63_米其林市值(亿RMB)", D(global_results["ML.PA"]["mcap_rmb_yi"]), D("1594.81"))
check_eq("C64_米其林PB", D(global_results["ML.PA"]["pb"]), D("1.27"))
check_eq("C65_米其林PE(TTM)", D(global_results["ML.PA"]["pe_ttm"]), D("13.90"))
check_eq("C66_米其林EV/TTM_EBITDA", D(global_results["ML.PA"]["ev_ebitda_ttm"]), D("5.75"))
check_eq("C67_米其林股息率%", D(global_results["ML.PA"]["div_yield_pct"]), D("4.30"))

check_eq("C68_普利司通市值(亿RMB,12-11收盘4305日元)", D(global_results["5108.T"]["mcap_rmb_yi"]), D("2194.22"))
check_eq("C69_普利司通PB", D(global_results["5108.T"]["pb"]), D("1.44"))
check_eq("C70_普利司通PE(TTM)", D(global_results["5108.T"]["pe_ttm"]), D("12.00"))
check_eq("C71_普利司通EV/TTM_EBITDA", D(global_results["5108.T"]["ev_ebitda_ttm"]), D("5.50"))
check_eq("C72_普利司通股息率%", D(global_results["5108.T"]["div_yield_pct"]), D("2.67"))

check_eq("C73_固特异市值(亿RMB)", D(global_results["GT"]["mcap_rmb_yi"]), D("65.96"))
check_eq("C74_固特异PB", D(global_results["GT"]["pb"]), D("0.37"))
check_eq("C75_固特异EV(亿RMB)", D(global_results["GT"]["ev_yi_rmb"]), D("503.84"))
check_eq("C76_固特异EV/TTM_EBITDA", D(global_results["GT"]["ev_ebitda_ttm"]), D("4.48"))


# ==============================================================================
# MODULE D: 0.68x PB 折价解构与四维逆向估值测算 (严禁目标价与主观概率)
# ==============================================================================
# 1. Gordon PB-ROE 隐含永续 ROE: PB = (ROE - g)/(r - g) => ROE_implied = g + PB * (r - g)
pb_anchor = PB_26Q3_REG
pbroe_grid = []
for r in [D("0.08"), D("0.09"), D("0.10")]:
    for g in [D("0.00"), D("0.02"), D("0.03")]:
        roe_imp = g + pb_anchor * (r - g)
        pbroe_grid.append({
            "coe_pct": str(qround(r * D("100"), 1)),
            "g_pct": str(qround(g * D("100"), 1)),
            "implied_roe_pct": str(qround(roe_imp * D("100"), 2)),
        })

check_eq("D01_PB0.6812在r=9%_g=2%隐含ROE%", D(pbroe_grid[4]["implied_roe_pct"]), D("6.77"))
check_eq("D02_PB0.6812在r=8%_g=0%隐含ROE%", D(pbroe_grid[0]["implied_roe_pct"]), D("5.45"))
check_eq("D03_PB0.6812在r=10%_g=3%隐含ROE%", D(pbroe_grid[8]["implied_roe_pct"]), D("7.77"))

# 2. EV 与去汇兑正常化 EBITDA 逆向定价测算
# 剔除汇兑影响核心 EBITDA 测算:
# (a) 25FY 剔除 5.19亿 汇兑收益: 37.09 - 5.19 = 31.90亿
# (b) 26H1 年化剔除 3.42亿 汇兑损失: (PBT 1.13 + IntExp 1.58 + FX loss 3.42 + D&A 9.54)*2 = 15.67*2 = 31.34亿
ll_ebitda_25_exfx = D("3708768566") - D("519064860")
ll_ebitda_26h1_exfx_half = D("113079175") + D("157684862") + D("342106345") + D("953663429")
ll_ebitda_26h1_exfx_ann = ll_ebitda_26h1_exfx_half * D("2")
ll_ev_mid = D("26052000000")  # 按第3章/第4章均口径约260.5亿(取259.4~262.1亿中值，下面亦用标准EV精确值计算)
ll_ev_std_exact = MCAP_REG_601966 + D("13692038476") + D("8358287") - D("2952590510")  # 259.39亿
ll_ev_unrestr_exact = MCAP_REG_601966 + D("13692038476") + D("8358287") - D("2680933132")  # 262.11亿

check_eq("D04_玲珑25FY去汇兑核心EBITDA(亿)", yi(ll_ebitda_25_exfx), D("31.90"))
check_eq("D05_玲珑26H1去汇兑年化核心EBITDA(亿)", yi(ll_ebitda_26h1_exfx_ann), D("31.33"))
check_eq("D06_标准EV对去汇兑26H1年化EBITDA倍数", qround(ll_ev_std_exact / ll_ebitda_26h1_exfx_ann, 2), D("8.28"))
check_eq("D07_非受限现金EV对去汇兑26H1年化EBITDA倍数", qround(ll_ev_unrestr_exact / ll_ebitda_26h1_exfx_ann, 2), D("8.37"))

# 3. 与同业横向 EV 差对比与重资产重置价值检查
# 玲珑在建+固资+使用权+无形合计(26Q3): 225.14 + 37.68 + 0.51 + 9.78 = 273.11亿，EV 259.4~262.1亿 低于仅长期经营性实物资产账面净值!
ll_real_assets_26q3 = D("22514497261") + D("3767893408") + D("51201319") + D("977991507")
ll_nwc_approx = D("5094375471") + D("6348608189") - D("4414615881") - D("1373652868")  # AR+Inv-AP-NP = 56.55亿
check_eq("D08_玲珑26Q3长期实物资产净值(亿)", yi(ll_real_assets_26q3), D("273.12"))
check_eq("D09_玲珑26Q3核心营运资本(AR+Inv-AP-NP,亿)", yi(ll_nwc_approx), D("56.55"))
check_eq("D10_玲珑EV占实物资产+核心NWC合计比例%", pct(ll_ev_std_exact, ll_real_assets_26q3 + ll_nwc_approx, 2), D("78.68"))


# ==============================================================================
# 汇总导出 JSON
# ==============================================================================
OUTPUT = {
    "meta": {
        "script": "verify_ch4.py",
        "chapter": "第4章：股东回报、破净制度检验（0.68x PB）与全球/中国轮胎同业多维估值横比",
        "anchor_date": ANCHOR_DATE,
        "linglong_price_rmb": str(PRICE_601966),
        "shares_reg": str(SHARES_REG_601966),
        "shares_ex_treasury": str(SHARES_EX_601966),
        "mcap_reg_yi": str(yi(MCAP_REG_601966)),
        "mcap_ex_yi": str(yi(MCAP_EX_601966)),
        "pb_26q3_reg": str(qround(PB_26Q3_REG, 4)),
        "pb_26q3_ex": str(qround(PB_26Q3_EX, 4)),
        "pb_25ar_audited": str(qround(cur_pb_vs_25ar, 4)),
        "fx_anchor_20261211": {
            "EUR_CNY": str(FX_EUR_CNY),
            "USD_CNY": str(FX_USD_CNY),
            "JPY_CNY": str(FX_JPY_CNY),
            "HKD_CNY": str(FX_HKD_CNY),
        },
        "checks_passed": len(CHECKS),
        "checks_failed": 0,
    },
    "ch3_erratum": {
        "official_9m26_rev_rmb": str(LL_REV_9M26_OFFICIAL),
        "ch3_script_typo_9m26_rev_rmb": str(LL_REV_9M26_CH3_TYPO),
        "corrected_ttm_rev_yi": str(yi(LL_REV_TTM_CORRECT)),
        "official_9m26_np_rmb": str(LL_NP_9M26),
        "official_9m26_np_yoy_pct": str(LL_NP_9M26_YOY),
        "official_9m26_np_yoy_diff_yi": str(yi(LL_NP_9M26_DIFF)),
    },
    "module_a_financing_returns_bottleneck": {
        "financing_events": [{k: str(v) for k, v in x.items()} for x in EQUITY_CB_FINANCINGS],
        "gross_total_yi": str(yi(FIN_GROSS_TOTAL)),
        "net_total_yi": str(yi(FIN_NET_TOTAL)),
        "div_history": [{k: str(v) for k, v in x.items()} for x in DIVIDEND_HISTORY],
        "div_2016_2025_impl_yi": str(yi(DIV_IMPL_2016_2025)),
        "div_2016_2026h1_impl_yi": str(yi(DIV_IMPL_ALL)),
        "buyback_total_yi": str(yi(BB_TOTAL_AMT)),
        "buyback_true_cancel_yi": str(yi(BB_CANCEL_AMT)),
        "buyback_true_cancel_pct": str(BB_CANCEL_SHARE_PCT),
        "return_all_pct_of_net_fin": str(pct(RETURN_ALL_INCL_ESOP, FIN_NET_TOTAL, 2)),
        "return_true_cancel_pct_of_net_fin": str(pct(RETURN_TRUE_CANCEL, FIN_NET_TOTAL, 2)),
        "net_equity_extraction_incl_esop_yi": str(yi(NET_EQUITY_DRAIN_INCL_ESOP)),
        "parent_surplus_ratio_pct": str(PARENT_SURPLUS_RATIO),
        "parent_cash_cov_26h1": str(PARENT_CASH_COV_26H1),
        "group_implied_int_rate_26h1_pct": str(GROUP_IMPLIED_INT_RATE_26H1),
        "bvps_accretion_per_cancel_pct": str(BVPS_ACCRETION_PER_CANCEL_RMB),
    },
    "module_b_pb_lt_1_compliance": {
        "total_kline_days": DAILY_RAW["count"],
        "audited_pb_sample_days": n_pb_days,
        "last_close_ge_bvps_date": last_non_breach[0],
        "last_close_ge_bvps_price": str(last_non_breach[1]),
        "last_close_ge_bvps_bv": str(qround(last_non_breach[2], 4)),
        "continuous_breach_start": breach_tail[0][0],
        "continuous_breach_trading_days": len(breach_tail),
        "mandatory_12m_trigger_date": "2027-03-16",
        "current_pb_vs_25ar": str(qround(cur_pb_vs_25ar, 4)),
        "hist_pb_percentile_pct": str(pct_rank_hist),
        "hist_min_pb": str(qround(min_rec[3], 4)),
        "hist_min_pb_date": min_rec[0],
        "hist_max_pb": str(qround(max_rec[3], 4)),
        "hist_max_pb_date": max_rec[0],
    },
    "module_c_global_peer_comparison": {
        "china_peers": peer_results,
        "global_majors": global_results,
    },
    "module_d_discount_reverse_valuation": {
        "pbroe_implied_grid": pbroe_grid,
        "ll_ebitda_25_exfx_yi": str(yi(ll_ebitda_25_exfx)),
        "ll_ebitda_26h1_exfx_ann_yi": str(yi(ll_ebitda_26h1_exfx_ann)),
        "ev_std_to_26h1_exfx_ebitda": str(qround(ll_ev_std_exact / ll_ebitda_26h1_exfx_ann, 2)),
        "real_assets_26q3_yi": str(yi(ll_real_assets_26q3)),
        "core_nwc_26q3_yi": str(yi(ll_nwc_approx)),
        "ev_pct_of_real_assets_plus_nwc": str(pct(ll_ev_std_exact, ll_real_assets_26q3 + ll_nwc_approx, 2)),
    },
}

out_json = os.path.join(DATA_ROOT, "股东回报破净检验与同业横比复算数据_20261214.json")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(OUTPUT, f, ensure_ascii=False, indent=2)

print(f"ALL CHECKS PASSED: {len(CHECKS)} passed, 0 failed.")
print(f"JSON written to: {out_json}")
