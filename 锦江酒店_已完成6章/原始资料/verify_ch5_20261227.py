# -*- coding: utf-8 -*-
"""
锦江酒店（600754.SH / 900934.SH）第五章全口径复算与勾稽脚本
主题：上海国资治理、B股增持 vs 停滞H股递表、少数股高溢价回购与激励失效审计
精度标准：28 位 Decimal 精确计算，0 容忍核验（金额单位除另有注明外为人民币元）
依赖：纯 Python 标准库
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "锦江酒店_第五章国资治理AB资本配置少数股回购与激励失效复算_20261227.json"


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
# 0. 冻结截面锚（2026-12-25，与立项及第1–4章完全对齐）
# ==============================================================================
A_PRICE = D("22.18")
B_PRICE_USD = D("1.534")
USD_CNY = D("6.7004")
EUR_CNY = D("7.1619")
HKD_CNY = D("0.85483")
B_PRICE_CNY = B_PRICE_USD * USD_CNY  # 10.2784136

TOTAL_SHARES = D("1064078462")
A_SHARES = D("908078462")
B_SHARES = D("156000000")
A_RESTRICTED = D("2034399")
A_UNRESTRICTED = A_SHARES - A_RESTRICTED  # 906,044,063

MCAP_FULL_A = TOTAL_SHARES * A_PRICE
MCAP_BLENDED = A_SHARES * A_PRICE + B_SHARES * B_PRICE_CNY
MCAP_FULL_B = TOTAL_SHARES * B_PRICE_CNY

EQ_ATTR_26Q3 = D("15791136216.88")
BVPS_26Q3 = EQ_ATTR_26Q3 / TOTAL_SHARES
BVPS_26Q3_HKD = BVPS_26Q3 / HKD_CNY

TTM_ATTR = D("1234560941.10")
TTM_DED = D("1187507436.82")
EPS_TTM = TTM_ATTR / TOTAL_SHARES
DIV_2025_DPS = D("0.51")
DIV_2025_TOTAL = D("543812206.44")  # 1,066,298,444 * 0.51

check_eq("锚_B股折人民币(元)", B_PRICE_CNY, D("10.278414"), D("0.0001"))
check_eq("锚_A对B溢价(%)", pct(A_PRICE - B_PRICE_CNY, B_PRICE_CNY), D("115.79"), D("0.01"))
check_eq("锚_全A市值(亿元)", MCAP_FULL_A / D("1e8"), D("236.01"), D("0.01"))
check_eq("锚_混合市值(亿元)", MCAP_BLENDED / D("1e8"), D("217.45"), D("0.01"))
check_eq("锚_全B市值(亿元)", MCAP_FULL_B / D("1e8"), D("109.37"), D("0.01"))
check_eq("锚_26Q3_BVPS(元)", BVPS_26Q3, D("14.84"), D("0.01"))
check_eq("锚_TTM_EPS(元)", EPS_TTM, D("1.1602"), D("0.001"))

# ==============================================================================
# 1. 国资控制链、董监高薪酬与持股结构（2024AR / 2025AR）
# ==============================================================================
CTRL_A = D("482007225")
CTRL_B_25YE = D("17730091")
CTRL_B_26H1 = D("27009966")
CTRL_B_26Q3 = D("30759950")
CTRL_TOTAL_26Q3 = CTRL_A + CTRL_B_26Q3

check_eq("控股_A股比例(%)", pct(CTRL_A, TOTAL_SHARES), D("45.30"), D("0.01"))
check_eq("控股_锦江香港占总股本(%)", pct(CTRL_B_26Q3, TOTAL_SHARES), D("2.89"), D("0.01"))
check_eq("控股_锦江香港占B股总盘(%)", pct(CTRL_B_26Q3, B_SHARES), D("19.72"), D("0.01"))
check_eq("控股_合计持股比例(%)", pct(CTRL_TOTAL_26Q3, TOTAL_SHARES), D("48.19"), D("0.01"))

EXEC_PAY_2024_WAN = [
    ("张晓强", D("0"), 0, True),
    ("许铭", D("0"), 0, True),
    ("周维", D("0"), 0, True),
    ("毛啸", D("98.18"), 75000, False),
    ("艾耕云", D("84.04"), 44000, False),
    ("孙持平", D("12"), 0, False),
    ("张晖明", D("12"), 0, False),
    ("徐建新", D("12"), 0, False),
    ("刘九评", D("12"), 0, False),
    ("管丽娟", D("0"), 0, True),
    ("徐铮", D("0"), 0, True),
    ("徐国荣", D("40.57"), 0, False),
    ("胡暋", D("71.81"), 39000, False),
    ("侯乐蕊", D("71.57"), 40000, False),
    ("赵雁飞", D("24.86"), 36000, False),
    ("钱康", D("20.01"), 12300, True),
    ("陈礼明", D("0"), 0, True),
    ("马名驹", D("0"), 0, True),
    ("沈莉", D("91.55"), 103700, False),
]
EXEC_PAY_2025_WAN = [
    ("张晓强", D("0"), 0, 0, True),
    ("许铭", D("0"), 0, 0, True),
    ("周维", D("0"), 0, 0, True),
    ("毛啸", D("99.31"), 45400, 0, False),
    ("李红", D("41.79"), 16800, 0, False),
    ("张晖明", D("12"), 0, 0, False),
    ("徐建新", D("12"), 0, 0, False),
    ("刘九评", D("12"), 0, 0, False),
    ("张磊", D("0"), 0, 0, False),
    ("艾耕云", D("60.99"), 26400, 106100, False),
    ("胡暋", D("47.52"), 23400, 0, False),
    ("侯乐蕊", D("46.50"), 24000, 0, False),
    ("钱康", D("35.00"), 36900, 0, False),
    ("孙持平", D("6"), 0, 0, False),
    ("赵雁飞", D("52.71"), 21600, 0, False),
]

sum_pay_24 = sum(x[1] for x in EXEC_PAY_2024_WAN)
sum_shares_24 = sum(x[2] for x in EXEC_PAY_2024_WAN)
sum_pay_25 = sum(x[1] for x in EXEC_PAY_2025_WAN)
sum_shares_25 = sum(x[2] + x[3] for x in EXEC_PAY_2025_WAN)

check_eq("24AR_董监高税前薪酬合计(万元)", sum_pay_24, D("550.59"), D("0.01"))
check_eq("24AR_董监高年末持股合计(股)", D(sum_shares_24), D("350000"), D("0"))
check_eq("25AR_董监高税前薪酬合计(万元)", sum_pay_25, D("425.81"), D("0.02"))
check_eq("25AR_董监高年末持股合计(股)", D(sum_shares_25), D("300600"), D("0"))
check_eq("25AR_董监高薪酬同比降幅(%)", pct(sum_pay_25 - sum_pay_24, sum_pay_24), D("-22.66"), D("0.02"))

# CFO 艾耕云自购 B 股与 A 股合计市值/年薪比
AI_A_25YE = D("26400")
AI_B_25YE = D("106100")
AI_PAY_25 = D("609900")
AI_B_VAL = AI_B_25YE * B_PRICE_CNY
AI_TOTAL_VAL = AI_A_25YE * A_PRICE + AI_B_VAL
check_eq("艾耕云_自购B股冻结算值(万元)", AI_B_VAL / D("1e4"), D("109.05"), D("0.01"))
check_eq("艾耕云_AB合计持股市值(万元)", AI_TOTAL_VAL / D("1e4"), D("167.61"), D("0.01"))
check_eq("艾耕云_B股市值对年薪倍数", AI_B_VAL / AI_PAY_25, D("1.79"), D("0.01"))
check_eq("艾耕云_总持股市值对年薪倍数", AI_TOTAL_VAL / AI_PAY_25, D("2.75"), D("0.01"))

# ==============================================================================
# 2. 2023–2026 八场股东会 A/B 分层投票温度计（含剔控股公众口径）
# ==============================================================================
# 注：经公告“5%以下股东表决总数”数学反证：
# - 2025-06-25(24AGM) 5%以下总票57,189,494 = 全场539,196,719 - 482,007,225(锦江资本A)，故锦江香港未投票(B=0)
# - 2026-03-25(26EGM1) 5%以下总票82,102,410 = 全场585,439,601 - 482,007,225 - 21,329,966(锦江香港B)
# - 2026-04-21(25AGM) 5%以下总票82,089,656 = 全场586,766,847 - 482,007,225 - 22,669,966(锦江香港B)

JJHK_260325 = D("585439601") - D("82102410") - CTRL_A
JJHK_260421 = D("586766847") - D("82089656") - CTRL_A
JJHK_250625_CHK = D("539196719") - D("57189494") - CTRL_A
check_eq("股东会反证_250625锦江香港参会B股", JJHK_250625_CHK, D("0"), D("0"))
check_eq("股东会反证_260325锦江香港参会B股", JJHK_260325, D("21329966"), D("0"))
check_eq("股东会反证_260421锦江香港参会B股", JJHK_260421, D("22669966"), D("0"))

AGMS = [
    # (meeting, item, title, related_avoid, a_for, a_ag, a_ab, b_for, b_ag, b_ab, ctrl_a_voted, ctrl_b_voted, rep_comb_ag_pct)
    ("2023-05-26(22AGM)", "8", "2022执行及2023日常关联交易", True, 96378789, 36087003, 1049735, 12899527, 17708685, 0, D("0"), D("0"), D("32.7775")),
    ("2023-05-26(22AGM)", "9", "变更募资收购WeHotel65%(关联)", True, 132451092, 14700, 1049735, 23965563, 6642649, 0, D("0"), D("0"), D("4.0562")),
    ("2023-05-26(22AGM)", "11", "变更募资收购WeHotel25%", False, 614458317, 14700, 1049735, 23965563, 6642649, 0, CTRL_A, D("0"), D("1.0303")),
    ("2023-10-26(23EGM2)", "1", "挂牌转让时尚之旅100%", False, 535919053, 4900, 0, 22065245, 0, 0, CTRL_A, D("0"), D("0.0009")),
    ("2024-06-28(23AGM)", "5", "2023分红及24中期计划", False, 571119831, 134100, 0, 18387101, 66400, 0, CTRL_A, D("0"), D("0.0340")),
    ("2024-06-28(23AGM)", "7", "2023执行及2024日常关联交易", True, 82002741, 7243965, 0, 11402857, 5225154, 1825490, D("0"), D("0"), D("11.5776")),
    ("2024-06-28(23AGM)", "8", "为全资子公司提供担保额度", False, 568054018, 3199913, 0, 17115395, 1338106, 0, CTRL_A, D("0"), D("0.7695")),
    ("2024-06-28(23AGM)", "9", "修订公司章程及其附件", False, 562971129, 8269602, 13200, 3208185, 15245316, 0, CTRL_A, D("0"), D("3.9876")),
    ("2024-09-20(24EGM1)", "1", "2024限制性股票激励计划草案", False, 570999763, 6540869, 94800, 10849702, 1384542, 3600, CTRL_A, D("0"), D("1.3436")),
    ("2025-06-25(24AGM)", "5", "2024分红及25中期计划", False, 523942136, 623217, 51010, 14210200, 370156, 0, CTRL_A, D("0"), D("0.1842")),
    ("2025-06-25(24AGM)", "7", "2024执行及2025日常关联交易", True, 18426334, 24078694, 104110, 10461050, 4119306, 0, D("0"), D("0"), D("49.3063")),
    ("2025-06-25(24AGM)", "8", "继续由锦江财务公司提供金融服务(50亿上限)", True, 18408234, 24093794, 107110, 10461150, 4119206, 0, D("0"), D("0"), D("49.3325")),
    ("2025-06-25(24AGM)", "9", "为全资子公司提供担保额度", False, 523447903, 1068350, 100110, 13024094, 1553562, 2700, CTRL_A, D("0"), D("0.4863")),
    ("2025-06-25(24AGM)", "11", "取消监事会并修订章程及治理制度", False, 497453571, 27051082, 111710, 1664048, 12916308, 0, CTRL_A, D("0"), D("7.4124")),
    ("2025-06-25(24AGM)", "13", "发行H股并在香港联交所主板上市", False, 523792236, 770217, 53910, 14521900, 58456, 0, CTRL_A, D("0"), D("0.1537")),
    ("2026-03-25(26EGM1)", "1", "调整H股募集资金使用计划", False, 548501627, 138217, 58900, 36736957, 3900, 0, CTRL_A, JJHK_260325, D("0.0243")),
    ("2026-04-21(25AGM)", "2", "2025年度利润分配方案", False, 548303348, 130917, 22010, 38287817, 22755, 0, CTRL_A, JJHK_260421, D("0.0262")),
    ("2026-04-21(25AGM)", "4", "聘请2026年度审计机构", False, 548281358, 112317, 62600, 37525084, 785488, 0, CTRL_A, JJHK_260421, D("0.1530")),
    ("2026-04-21(25AGM)", "5", "为全资子公司提供担保额度", False, 548018328, 414047, 23900, 37132751, 1177821, 0, CTRL_A, JJHK_260421, D("0.2713")),
]

agm_records = []
for mtg, item, title, avoid, af, aa, aab, bf, ba, bab, ca, cb, rep_ag in AGMS:
    a_tot = D(af + aa + aab)
    b_tot = D(bf + ba + bab)
    comb_tot = a_tot + b_tot
    comb_ag_pct = pct(D(aa + ba), comb_tot)
    check_eq(f"投票_{mtg}_#{item}_全口径反对率", comb_ag_pct, rep_ag, D("0.0005"))

    pub_a_tot = a_tot - ca
    pub_b_tot = b_tot - cb
    pub_comb_tot = pub_a_tot + pub_b_tot
    pub_a_ag_pct = pct(D(aa), pub_a_tot)
    pub_b_ag_pct = pct(D(ba), pub_b_tot)
    pub_comb_ag_pct = pct(D(aa + ba), pub_comb_tot)
    agm_records.append({
        "meeting": mtg,
        "item": item,
        "title": title,
        "related_avoid": avoid,
        "a_total": int(a_tot),
        "b_total": int(b_tot),
        "full_against_pct": rf(comb_ag_pct, 2),
        "full_a_against_pct": rf(pct(D(aa), a_tot), 2),
        "full_b_against_pct": rf(pct(D(ba), b_tot), 2),
        "pub_a_total": int(pub_a_tot),
        "pub_b_total": int(pub_b_tot),
        "pub_a_against_pct": rf(pub_a_ag_pct, 2),
        "pub_b_against_pct": rf(pub_b_ag_pct, 2),
        "pub_comb_against_pct": rf(pub_comb_ag_pct, 2),
    })

# 关键几项公众反对率定点校验
rec_map = {(x["meeting"], x["item"]): x for x in agm_records}
check_eq("23AGM_修章公众B反对率(%)", D(str(rec_map[("2024-06-28(23AGM)", "9")]["pub_b_against_pct"])), D("82.61"), D("0.01"))
check_eq("23AGM_修章公众A反对率(%)", D(str(rec_map[("2024-06-28(23AGM)", "9")]["pub_a_against_pct"])), D("9.27"), D("0.01"))
check_eq("24AGM_日常关联公众A反对率(%)", D(str(rec_map[("2025-06-25(24AGM)", "7")]["pub_a_against_pct"])), D("56.51"), D("0.01"))
check_eq("24AGM_财务公司50亿公众A反对率(%)", D(str(rec_map[("2025-06-25(24AGM)", "8")]["pub_a_against_pct"])), D("56.55"), D("0.01"))
check_eq("24AGM_取消监事会公众A反对率(%)", D(str(rec_map[("2025-06-25(24AGM)", "11")]["pub_a_against_pct"])), D("63.49"), D("0.01"))
check_eq("24AGM_取消监事会公众B反对率(%)", D(str(rec_map[("2025-06-25(24AGM)", "11")]["pub_b_against_pct"])), D("88.59"), D("0.01"))
check_eq("24AGM_取消监事会公众合计反对率(%)", D(str(rec_map[("2025-06-25(24AGM)", "11")]["pub_comb_against_pct"])), D("69.88"), D("0.02"))
check_eq("25AGM_担保额度公众B反对率(%)", D(str(rec_map[("2026-04-21(25AGM)", "5")]["pub_b_against_pct"])), D("7.53"), D("0.01"))

# ==============================================================================
# 3. 2015–2026 并购、少数股买断、关联注入与资产处置全账本
# ==============================================================================
# 3.1 铂涛三品牌（2024-12 公告，17.1516 亿）
PLATENO_DEALS = [
    ("Lavande(麗枫)", D("38"), D("1100737528.24"), D("19575600"), D("2857608200"), D("268623300"), D("239535200"), D("284155674.48"), D("816581853.75"), D("989518607.07")),
    ("Xana(希岸)", D("32.3"), D("290363999.99"), D("16106000"), D("871685100"), D("81786700"), D("73184200"), D("53665230.12"), D("236698769.87"), D("261859433.95")),
    ("Coffetel(喆啡)", D("38"), D("324055348.93"), D("19541100"), D("820025000"), D("77191300"), D("69033900"), D("61626174.50"), D("262429174.43"), D("288902269.12")),
]

plateno_contract_sum = sum(x[2] for x in PLATENO_DEALS)
plateno_na_sum = sum(x[7] for x in PLATENO_DEALS)
plateno_capres_sum = sum(x[8] for x in PLATENO_DEALS)
plateno_cash_24 = sum(x[9] for x in PLATENO_DEALS)
PLATENO_TAX_25 = D("169968139.05")  # 25AR p.193 收购Keystone之子公司少数股权代扣代缴所得税
plateno_cash_24_25 = plateno_cash_24 + PLATENO_TAX_25

check_eq("铂涛三品牌_合同对价合计(元)", plateno_contract_sum, D("1715156877.16"), D("0.01"))
check_eq("铂涛三品牌_归母净资产份额(元)", plateno_na_sum, D("399447079.10"), D("0.01"))
check_eq("铂涛三品牌_冲减资本公积(元)", plateno_capres_sum, D("1315709798.05"), D("0.01"))
check_eq("铂涛三品牌_24年付现净额(元)", plateno_cash_24, D("1540280310.14"), D("0.01"))
check_eq("铂涛三品牌_24+25实付含税总现金(元)", plateno_cash_24_25, D("1710248449.19"), D("0.01"))

plateno_summary = []
for name, pct_acq, price, pro_eq, app_val, np_aud, np_pro, na_acq, cap_red, cash24 in PLATENO_DEALS:
    pe_aud = app_val / np_aud
    pe_pro = app_val / np_pro
    pb_pro = app_val / pro_eq
    buy_min = price * D("0.60")
    buy_max = price * D("0.70")
    plateno_summary.append({
        "brand": name,
        "pct_acq": rf(pct_acq, 1),
        "price_b": rf(price / D("1e8"), 4),
        "pe_audited": rf(pe_aud, 2),
        "pe_proforma": rf(pe_pro, 2),
        "pb_proforma": rf(pb_pro, 2),
        "capres_ded_b": rf(cap_red / D("1e8"), 4),
        "buy_stock_60_70_b": [rf(buy_min / D("1e8"), 4), rf(buy_max / D("1e8"), 4)],
    })

check_eq("铂涛三品牌_60%强制购股下限(亿元)", plateno_contract_sum * D("0.60") / D("1e8"), D("10.29"), D("0.01"))
check_eq("铂涛三品牌_70%购股上限(亿元)", plateno_contract_sum * D("0.70") / D("1e8"), D("12.01"), D("0.01"))
check_eq("麗枫_备考PE", D("2857608200") / D("239535200"), D("11.93"), D("0.01"))
check_eq("希岸_备考PE", D("871685100") / D("73184200"), D("11.91"), D("0.01"))
check_eq("喆啡_备考PE", D("820025000") / D("69033900"), D("11.88"), D("0.01"))

# 3.2 维也纳三阶段收购与 13.4× 公式法务反算（2016 -> 2022 -> 2026-09）
V_NP_23 = D("635074567.95")   # 24AR p.205
V_NP_24 = D("559267543.79")   # 24AR p.205 & 25AR p.203
V_NP_25 = D("545454968.44")   # 25AR p.203 (20260930 公告 54,545.50 万)
V_NP_26H1 = D("229706100.00") # 20260930 公告 22,970.61 万
V_NP_25H1 = D("321700000.00") # Ch1 已核 (-28.60% YoY)

V_AVG_3Y = (V_NP_23 + V_NP_24 + V_NP_25) / D("3")
V_134X = V_AVG_3Y * D("13.4")
V_PRICE_10PCT = D("810030400.00")  # 81,003.04 万元
B_PRICE_10PCT = D("953600.00")     # 95.36 万元
V_TOTAL_10PCT = V_PRICE_10PCT + B_PRICE_10PCT
V_IMPLIED_100PCT = V_PRICE_10PCT * D("10")
V_IMPLIED_NET_DEBT = V_134X - V_IMPLIED_100PCT  # 负值表示维也纳账面净现金!

check_eq("维也纳_23-25三年平均净利(亿元)", V_AVG_3Y / D("1e8"), D("5.80"), D("0.01"))
check_eq("维也纳_13.4倍核心估值(亿元)", V_134X / D("1e8"), D("77.71"), D("0.01"))
check_eq("维也纳_公式反推基准日净现金(亿元)", -V_IMPLIED_NET_DEBT / D("1e8"), D("3.29"), D("0.01"))
check_eq("维也纳_26-09隐含FY25静态PE", V_IMPLIED_100PCT / V_NP_25, D("14.85"), D("0.01"))
check_eq("维也纳_26-09隐含26H1年化PE", V_IMPLIED_100PCT / (V_NP_26H1 * D("2")), D("17.63"), D("0.02"))
check_eq("维也纳_26-09较25YE净资产PB(7.94亿)", V_IMPLIED_100PCT / D("793894700"), D("10.20"), D("0.01"))
check_eq("维也纳_26-09较26H1净资产PB(4.78亿)", V_IMPLIED_100PCT / D("478145900"), D("16.94"), D("0.02"))
check_eq("维也纳+百岁村_10%合计对价(亿元)", V_TOTAL_10PCT / D("1e8"), D("8.11"), D("0.01"))

# 维也纳历史 3 阶段对比：2016(80% 17.488亿) / 2022(10% 2.186亿) / 2026(10% 8.1003亿)
V_PRICE_16_80 = D("1748800000")
V_PRICE_22_10 = D("218600000")
V_HIST_TOTAL = V_PRICE_16_80 + V_PRICE_22_10 + V_PRICE_10PCT + D("800000") + D("100000") + B_PRICE_10PCT
check_eq("维也纳+百岁村_三阶段100%收购总耗资(亿元)", V_HIST_TOTAL / D("1e8"), D("27.79"), D("0.01"))
check_eq("维也纳_2026较2022单价涨幅(%)", pct(V_PRICE_10PCT - V_PRICE_22_10, V_PRICE_22_10), D("270.55"), D("0.01"))

# 3.3 齐程网络 WeHotel（2022-11 65% 8.502亿 + 2023-04 25% 3.27亿 = 11.772亿）
WH_VAL_100 = D("1308000000")
WH_PRICE_65 = D("850200000")
WH_PRICE_25 = D("327000000")
WH_PRICE_90 = WH_PRICE_65 + WH_PRICE_25
check_eq("WeHotel_90%收购对价(亿元)", WH_PRICE_90 / D("1e8"), D("11.77"), D("0.01"))

WH_COMM_23_25 = D("40207000") + D("57926900") + D("80720100")
WH_ACT_23_25 = D("92997300") + D("90895900") + D("130358200")
check_eq("WeHotel_23-25承诺累计净利(万元)", WH_COMM_23_25 / D("1e4"), D("17885.40"), D("0.01"))
check_eq("WeHotel_23-25实际累计净利(万元)", WH_ACT_23_25 / D("1e4"), D("31425.14"), D("0.01"))
check_eq("WeHotel_累计承诺实现率(%)", pct(WH_ACT_23_25, WH_COMM_23_25), D("175.70"), D("0.01"))
check_eq("WeHotel_2022评估对应FY25PE", WH_VAL_100 / D("130358200"), D("10.03"), D("0.01"))

# 3.4 Keystone 铂涛（2016-2021）及集团关联注入/处置总账
KS_81 = D("8132540000")       # 81.0034%
KS_12 = D("1204778376.39")    # 12.0001% (2017-10)
KS_35_A = D("351216077.14")   # 3.49825% (2018-11)
KS_35_B = D("351216077.14")   # 3.49825% (2021-06)
KS_PARENT_100 = KS_81 + KS_12 + KS_35_A + KS_35_B
check_eq("Keystone_母体100%累计买价(亿元)", KS_PARENT_100 / D("1e8"), D("100.40"), D("0.01"))
check_eq("Keystone+三品牌少数股总现金投入(亿元)", (KS_PARENT_100 + plateno_contract_sum) / D("1e8"), D("117.55"), D("0.01"))

# 关联方股权注入（2022-2023）：WeHotel 65%(关联部分=锦江资管+锦江资本55%=71,940万, 含西藏弘毅10%=85,020万) + 锦江联采50%(15,166.67万) + 锦江酒管100%(46,100万)
RPT_INJECT_ALL = D("850200000") + D("151666667") + D("461000000")  # 含WeHotel65%(55%锦江系+10%弘毅)
RPT_INJECT_PURE_JJ = D("719400000") + D("151666667") + D("461000000")
check_eq("22-23关联注入含弘毅总对价(亿元)", RPT_INJECT_ALL / D("1e8"), D("14.63"), D("0.01"))
check_eq("22-23纯锦江系收现(亿元)", RPT_INJECT_PURE_JJ / D("1e8"), D("13.32"), D("0.01"))

# 2024-2026 资产处置回笼（时尚之旅 16.55亿 + 吉长堃4家 2.07亿 + 锦江食品 0.25亿，对应 Ch3/Ch5 校验）
DISP_24_26 = D("1654988900") + D("207090100") + D("24670000")
# 另有 2025 GDL 处置 39 家欧洲酒店（Ch2 已核 25H1+25H2 处置）; 单计境内 3 项股权出售 = 18.87 亿
check_eq("24-26境内三宗重大股权出售回笼(亿元)", DISP_24_26 / D("1e8"), D("18.87"), D("0.01"))

# ==============================================================================
# 4. 2015–2025 11年回报、ROE、分红兑现率与 2016/2021 定增审计
# ==============================================================================
HIST_11Y = [
    # (yr, rev_y, attr_y, ded_y, roe_pct, end_shares, dps, div_total_y)
    (2015, D("5562703070.87"), D("637609532.99"), D("301654926.37"), D("7.55"), D("804517740"), D("0.48"), D("804517740") * D("0.48")),
    (2016, D("10635544287.06"), D("694579421.81"), D("382639441.27"), D("6.94"), D("957936440"), D("0.48"), D("957936440") * D("0.48")),
    (2017, D("13582583602.89"), D("881758483.33"), D("672853877.81"), D("6.88"), D("957936440"), D("0.56"), D("957936440") * D("0.56")),
    (2018, D("14697420033.67"), D("1082460074.86"), D("739346531.29"), D("8.60"), D("957936440"), D("0.60"), D("957936440") * D("0.60")),
    (2019, D("15099024459.57"), D("1092499077.90"), D("892325019.73"), D("8.35"), D("957936440"), D("0.60"), D("957936440") * D("0.60")),
    (2020, D("9897556264.41"), D("110210911.66"), D("-669709106.77"), D("0.85"), D("957936440"), D("0.058"), D("957936440") * D("0.058")),
    (2021, D("11339134410.63"), D("100621020.29"), D("-121882728.71"), D("0.65"), D("1070044063"), D("0.053"), D("1070044063") * D("0.053")),
    (2022, D("11007622988.24"), D("113485830.77"), D("-203609873.34"), D("0.68"), D("1070044063"), D("0.060"), D("1070044063") * D("0.060")),
    (2023, D("14649379016.62"), D("1001746820.21"), D("774270491.53"), D("5.84"), D("1070044063"), D("0.500"), D("535022031.50")),
    (2024, D("14062981041.90"), D("911030750.16"), D("539485226.45"), D("5.43"), D("1070044063"), D("0.500"), D("533315042.70")),
    (2025, D("13810831633.88"), D("925460840.07"), D("945115162.68"), D("5.89"), D("1066298444"), D("0.510"), D("543812206.44")),
]

sum_attr_11y = sum(x[2] for x in HIST_11Y)
sum_ded_11y = sum(x[3] for x in HIST_11Y)
sum_div_11y = sum(x[7] for x in HIST_11Y)
sum_div_23_25 = sum(x[7] for x in HIST_11Y if x[0] >= 2023)
check_eq("近三年_23-25累计分红(元)", sum_div_23_25, D("1612149280.64"), D("0.01"))
check_eq("11年_归母净利润合计(亿元)", sum_attr_11y / D("1e8"), D("75.51"), D("0.01"))
check_eq("11年_扣非净利润合计(亿元)", sum_ded_11y / D("1e8"), D("42.52"), D("0.01"))
check_eq("11年_现金分红合计(亿元)", sum_div_11y / D("1e8"), D("43.21"), D("0.01"))
check_eq("11年_分红率(分红/归母 %)", pct(sum_div_11y, sum_attr_11y), D("57.22"), D("0.02"))
check_eq("11年_分红率(分红/扣非 %)", pct(sum_div_11y, sum_ded_11y), D("101.60"), D("0.02"))

# 2016 + 2021 两次定增股权融资合计 vs 11年分红
RAISE_2016_GROSS = D("4518180715.00")  # 153,418,700 * 29.45
RAISE_2021_GROSS = D("4999999985.80")  # 112,107,623 * 44.60
RAISE_2021_NET = D("4978545167.30")
RAISE_TOTAL_16_21 = RAISE_2016_GROSS + RAISE_2021_GROSS
check_eq("2016定增发行价校验(元)", RAISE_2016_GROSS / D("153418700"), D("29.45"), D("0.001"))
check_eq("2021定增发行价校验(元)", RAISE_2021_GROSS / D("112107623"), D("44.60"), D("0.001"))
check_eq("16+21两轮定增募资总额(亿元)", RAISE_TOTAL_16_21 / D("1e8"), D("95.18"), D("0.01"))
check_eq("11年累计分红覆盖两轮定增比例(%)", pct(sum_div_11y, RAISE_TOTAL_16_21), D("45.39"), D("0.02"))

# 2021 定增承配人浮亏测算 & 22.14 亿闲置资金闭环
CUM_DIV_20_25 = D("0.058") + D("0.053") + D("0.060") + D("0.500") + D("0.500") + D("0.510")
check_eq("2021定增机构至今含息绝对浮亏(%)", pct(A_PRICE + CUM_DIV_20_25 - D("44.60"), D("44.60")), D("-46.50"), D("0.02"))
check_eq("2021定增机构纯股价浮亏(%)", pct(A_PRICE - D("44.60"), D("44.60")), D("-50.27"), D("0.02"))

IPO_ADJ_RENO = D("2301345200")
IPO_SPENT_RENO = D("432648500")
IPO_UNSPENT_PRIN = IPO_ADJ_RENO - IPO_SPENT_RENO
IPO_INT_NET = D("345154000") - D("22900")
IPO_BAL_26H1 = IPO_UNSPENT_PRIN + IPO_INT_NET
check_eq("2021定增_装修项目投入进度(%)", pct(IPO_SPENT_RENO, IPO_ADJ_RENO), D("18.80"), D("0.01"))
check_eq("2021定增_26H1专户+现金管理余额(万元)", IPO_BAL_26H1 / D("1e4"), D("221382.77"), D("0.01"))
# 17亿定存加权平均利率校验（20260829 p.5）
TD_LIST = [
    (D("20000"), D("1.00")),
    (D("20000"), D("0.80")),
    (D("10000"), D("0.80")),
    (D("80000"), D("1.30")),
    (D("20000"), D("1.20")),
    (D("20000"), D("1.00")),
]
td_w_rate = sum(amt * rt for amt, rt in TD_LIST) / sum(amt for amt, _ in TD_LIST)
check_eq("26H1_17亿定存加权年利率(%)", td_w_rate, D("1.13"), D("0.01"))
check_eq("26H1_定增定存vsMasterMelon(4.67%)利差(bps)", (td_w_rate - D("4.67")) * D("100"), D("-354"), D("1"))

# ==============================================================================
# 5. 2024 限制性股票激励计划：800万股全生命周期闭环 & 第三期失效数学论证
# ==============================================================================
BUYBACK_SH = D("8000000")
BUYBACK_AMT = D("189076300.00")
BUYBACK_AVG = BUYBACK_AMT / BUYBACK_SH
GRANT_1 = D("6034240")      # 首次授予 142人 @ 11.85
GRANT_1_PX = D("11.85")
GRANT_1_CASH = GRANT_1 * GRANT_1_PX
GRANT_2 = D("845400")       # 预留授予 108人 @ 11.15
GRANT_2_PX = D("11.15")
GRANT_2_CASH = GRANT_2 * GRANT_2_PX
CANC_UNUSED = BUYBACK_SH - GRANT_1 - GRANT_2  # 1,120,360
CANC_UNUSED_COST = CANC_UNUSED * D("23.63")

CANC_T1 = D("2625259")      # 2025-07-10 注销（其中业绩不达标 2,413,696 = 6,034,240 * 40%）
CANC_T1_CASH = D("31111737.76")
CANC_T2 = D("2219982")      # 2026-08-13 注销（1,706,553 + 422,700 + 75,129 + 15,600）
CANC_T2_CASH = D("24190746.72")
REM_RESTRICTED = GRANT_1 + GRANT_2 - CANC_T1 - CANC_T2

check_eq("激励_回购均价(元)", BUYBACK_AVG, D("23.63"), D("0.01"))
check_eq("激励_首次收款校验(元)", GRANT_1_CASH, D("71505744.00"), D("0.01"))
check_eq("激励_预留收款校验(元)", GRANT_2_CASH, D("9426210.00"), D("0.01"))
check_eq("激励_未授出库存注销(股)", CANC_UNUSED, D("1120360"), D("0"))
check_eq("激励_首期40%不达标股数", GRANT_1 * D("0.40"), D("2413696"), D("0"))
check_eq("激励_2507注销分项合计数", D("2413696") + D("182688") + D("28875"), CANC_T1, D("0"))
check_eq("激励_2608注销分项合计数", D("1706553") + D("422700") + D("75129") + D("15600"), CANC_T2, D("0"))
check_eq("激励_剩余限售股精准闭环(股)", REM_RESTRICTED, D("2034399"), D("0"))

# 激励池净现金成本核算（不含利息与印花/过户费）：回购花 1.8908 亿 - 员工实缴 (0.7151+0.0943) + 两轮退还 (0.3111+0.2419)
NET_CASH_INCENTIVE = BUYBACK_AMT - (GRANT_1_CASH + GRANT_2_CASH) + (CANC_T1_CASH + CANC_T2_CASH)
check_eq("激励_截至26Q3净现金耗用(亿元)", NET_CASH_INCENTIVE / D("1e8"), D("1.6345"), D("0.001"))

# 考核门槛核验（FY24 / FY25 / FY26）
DED_23 = D("774270491.53")
DED_24 = D("539485226.45")
DED_25 = D("945115162.68")
DED_9M26 = D("1081903799.58")
DED_24Q4 = D("-99287864.55")
DED_25Q4 = D("105603637.24")

REQ_24_DED = DED_23 * D("1.30")
REQ_25_DED = DED_23 * D("1.65")
REQ_26_DED = DED_23 * D("2.00")
REQ_26Q4_GAP = REQ_26_DED - DED_9M26

check_eq("激励_FY24要求扣非门槛(亿元)", REQ_24_DED / D("1e8"), D("10.07"), D("0.01"))
check_eq("激励_FY25要求扣非门槛(亿元)", REQ_25_DED / D("1e8"), D("12.78"), D("0.01"))
check_eq("激励_FY25实际扣非较2023增幅(%)", pct(DED_25 - DED_23, DED_23), D("22.07"), D("0.01"))
check_eq("激励_FY26要求扣非门槛(亿元)", REQ_26_DED / D("1e8"), D("15.49"), D("0.01"))
check_eq("激励_FY26前9月已完扣非占门槛(%)", pct(DED_9M26, REQ_26_DED), D("69.87"), D("0.01"))
check_eq("激励_26Q4单季须完成扣非缺口(亿元)", REQ_26Q4_GAP / D("1e8"), D("4.67"), D("0.01"))
check_eq("激励_26Q4缺口为25Q4实绩倍数", REQ_26Q4_GAP / DED_25Q4, D("4.42"), D("0.02"))

# 若第三期亦全灭注销，剩余 2,034,399 股按调价后授予价估算退还（首次约11.0-11.3元、预留约10.6元）
# 精确按 2026-06-17 公告披露：2,219,982 股合计退还 24,190,746.72 元（均价 10.8968 元/股）
AVG_REFUND_PX_26 = CANC_T2_CASH / CANC_T2
EST_T3_REFUND = REM_RESTRICTED * AVG_REFUND_PX_26
EST_TOTAL_COST_ALL_FAIL = NET_CASH_INCENTIVE + EST_T3_REFUND
check_eq("激励_26年平均回购退还价(元/股)", AVG_REFUND_PX_26, D("10.90"), D("0.01"))
check_eq("激励_若三期全灭合计被动注销均价(元/股)", EST_TOTAL_COST_ALL_FAIL / BUYBACK_SH, D("23.20"), D("0.05"))

# 26Q3 财报权益变动的精确法务核验（T2注销+维也纳10%收购均已落账）
TREASURY_25YE = D("49822634.85")
TREASURY_26H1 = D("78100131.37")
TREASURY_26Q3 = D("25631888.13")
CAPRES_25YE = D("10399477329.39")
CAPRES_26H1 = D("10429182639.35")
CAPRES_26Q3 = D("9696257707.90")
MIN_EQ_26H1 = D("230461466.81")
MIN_EQ_26Q3 = D("116786428.46")

check_eq("财报核验_库存股25YE至26Q3净减=T2退现(元)", TREASURY_25YE - TREASURY_26Q3, CANC_T2_CASH, D("0.01"))
check_eq("财报核验_26Q3单季资本公积骤减(亿元)", (CAPRES_26Q3 - CAPRES_26H1) / D("1e8"), D("-7.33"), D("0.01"))
check_eq("财报核验_26Q3单季少数股东权益骤减(亿元)", (MIN_EQ_26Q3 - MIN_EQ_26H1) / D("1e8"), D("-1.14"), D("0.01"))
Q3_CAPRES_NON_INCENTIVE = (CAPRES_26H1 - CAPRES_26Q3) - ((TREASURY_26H1 - TREASURY_26Q3) - CANC_T2)
check_eq("财报核验_26Q3剔激励注销后资本公积减项=维也纳溢价(亿元)", Q3_CAPRES_NON_INCENTIVE / D("1e8"), D("6.83"), D("0.02"))

# ==============================================================================
# 6. H 股 1.0x PB 定价死锁悖论 & 反事实资本重配矩阵 & B 股四路径算术
# ==============================================================================
# 6.1 H 股 1.0x PB 发行底线 vs B 股与港股同业
check_eq("H股_1.0xPB底线折港元(HK$)", BVPS_26Q3_HKD, D("17.36"), D("0.01"))
check_eq("B股_现价折港元(HK$)", B_PRICE_CNY / HKD_CNY, D("12.02"), D("0.01"))
check_eq("H股底线较B股现价溢价(%)", pct(BVPS_26Q3 - B_PRICE_CNY, B_PRICE_CNY), D("44.38"), D("0.02"))

# 若强行按 15% 新股（超额前上限）在不同价格发 H 股，对 BVPS 与 EPS 的冲击
H_NEW_SHARES = (TOTAL_SHARES * D("0.15")) / D("0.85")  # 发行后占15% => 新增 = 15%/85% = 17.647%
H_POST_SHARES = TOTAL_SHARES + H_NEW_SHARES
h_issue_scenarios = []
for lbl, px_cny in [("按B股现价(10.28元/0.69xPB)", B_PRICE_CNY), ("按1.0xPB底线(14.84元)", BVPS_26Q3), ("按A股九折(19.96元/1.35xPB)", A_PRICE * D("0.90"))]:
    gross_b = (H_NEW_SHARES * px_cny) / D("1e8")
    new_bvps = (EQ_ATTR_26Q3 + H_NEW_SHARES * px_cny) / H_POST_SHARES
    new_eps_static = TTM_ATTR / H_POST_SHARES
    bvps_chg_pct = pct(new_bvps - BVPS_26Q3, BVPS_26Q3)
    eps_chg_pct = pct(new_eps_static - EPS_TTM, EPS_TTM)
    h_issue_scenarios.append({
        "scenario": lbl,
        "issue_px_cny": rf(px_cny, 2),
        "issue_px_hkd": rf(px_cny / HKD_CNY, 2),
        "new_shares_m": rf(H_NEW_SHARES / D("1e6"), 2),
        "gross_proceeds_b": rf(gross_b, 2),
        "bvps_chg_pct": rf(bvps_chg_pct, 2),
        "static_eps_chg_pct": rf(eps_chg_pct, 2),
    })

check_eq("H股_15%发行新增股数(百万股)", H_NEW_SHARES / D("1e6"), D("187.78"), D("0.01"))
check_eq("H股_按B价发15%摊薄BVPS(%)", D(str(h_issue_scenarios[0]["bvps_chg_pct"])), D("-4.61"), D("0.02"))
check_eq("H股_静态EPS摊薄(%)", D(str(h_issue_scenarios[0]["static_eps_chg_pct"])), D("-15.00"), D("0.01"))

# 6.2 反事实资本重配矩阵：拿 25.26 亿少数股买断资金（铂涛17.15亿+维也纳8.11亿）对比 A/B 回购注销
BUDGET_BUYOUT = plateno_contract_sum + V_TOTAL_10PCT  # 2,526,140,877.16
check_eq("铂涛+维也纳少数股买断总对价(亿元)", BUDGET_BUYOUT / D("1e8"), D("25.26"), D("0.01"))

PLATENO_NP_BOUGHT_PRO = sum((x[1] / D("100")) * x[6] for x in PLATENO_DEALS)  # 140,894,754.60
VIENNA_NP_BOUGHT_25 = D("0.10") * V_NP_25                                    # 54,545,496.84
VIENNA_NP_BOUGHT_26H1_ANN = D("0.10") * (V_NP_26H1 * D("2"))                 # 45,941,220.00
BUYOUT_NP_TOTAL_25 = PLATENO_NP_BOUGHT_PRO + VIENNA_NP_BOUGHT_25
BUYOUT_NP_TOTAL_26H1 = PLATENO_NP_BOUGHT_PRO + VIENNA_NP_BOUGHT_26H1_ANN
TD_NET_AFTER_TAX = (td_w_rate / D("100")) * D("0.75")  # 1.13% * (1 - 25%) = 0.8475%
HIST_BUYOUT_CAPRES_HIT = plateno_capres_sum + Q3_CAPRES_NON_INCENTIVE  # 13.16 + 6.83 ≈ 19.98亿

check_eq("少数股买断_铂涛+维也纳(FY25口径)增量归母(亿元)", BUYOUT_NP_TOTAL_25 / D("1e8"), D("1.95"), D("0.01"))
check_eq("少数股买断_合计买断综合PE(按维也纳26H1年化)", BUDGET_BUYOUT / BUYOUT_NP_TOTAL_26H1, D("13.52"), D("0.02"))
check_eq("少数股买断_合计直接冲减资本公积(亿元)", HIST_BUYOUT_CAPRES_HIT / D("1e8"), D("19.98"), D("0.02"))

cf_matrix = []
for lbl, px_cny, cap_limit in [
    ("实操_买断铂涛+维也纳少数股(增量净利1.87-1.95亿/零缩股)", None, None),
    ("反事实A_25.26亿按A股现价(22.18元)全额回购注销", A_PRICE, BUDGET_BUYOUT),
    ("反事实B1_12.87亿按B股现价(10.28元)清盘非控股B股", B_PRICE_CNY, (B_SHARES - CTRL_B_26Q3) * B_PRICE_CNY),
    ("反事实B2_16.73亿按B股+30%溢价(13.36元)要约注销", B_PRICE_CNY * D("1.30"), (B_SHARES - CTRL_B_26Q3) * B_PRICE_CNY * D("1.30")),
    ("反事实B3_19.31亿按B股+50%溢价(15.42元)要约注销", B_PRICE_CNY * D("1.50"), (B_SHARES - CTRL_B_26Q3) * B_PRICE_CNY * D("1.50")),
]:
    if px_cny is None:
        gross_eps_acc = pct(BUYOUT_NP_TOTAL_25, TTM_ATTR)
        net_np = BUYOUT_NP_TOTAL_25 - BUDGET_BUYOUT * TD_NET_AFTER_TAX
        net_eps_acc = pct(net_np, TTM_ATTR)
        bvps_hit = pct(-HIST_BUYOUT_CAPRES_HIT, EQ_ATTR_26Q3)
        cf_matrix.append({
            "option": lbl,
            "cash_spent_b": rf(BUDGET_BUYOUT / D("1e8"), 2),
            "leftover_cash_b": 0.0,
            "shares_cancelled_m": 0.0,
            "post_shares_m": rf(TOTAL_SHARES / D("1e6"), 2),
            "eps_accretion_pct": rf(gross_eps_acc, 2),
            "net_eps_accretion_after_td_pct": rf(net_eps_acc, 2),
            "bvps_accretion_pct": rf(bvps_hit, 2),
            "ctrl_pct_after": rf(pct(CTRL_TOTAL_26Q3, TOTAL_SHARES), 2),
            "note": "含权责全周期冲减资本公积19.98亿；零缩股、零控权提升",
        })
    else:
        canc_sh = cap_limit / px_cny
        post_sh = TOTAL_SHARES - canc_sh
        post_eq = EQ_ATTR_26Q3 - cap_limit
        new_eps = TTM_ATTR / post_sh
        net_new_eps = (TTM_ATTR - cap_limit * TD_NET_AFTER_TAX) / post_sh
        new_bvps = post_eq / post_sh
        leftover = BUDGET_BUYOUT - cap_limit
        cf_matrix.append({
            "option": lbl,
            "cash_spent_b": rf(cap_limit / D("1e8"), 2),
            "leftover_cash_b": rf(leftover / D("1e8"), 2),
            "shares_cancelled_m": rf(canc_sh / D("1e6"), 2),
            "post_shares_m": rf(post_sh / D("1e6"), 2),
            "eps_accretion_pct": rf(pct(new_eps - EPS_TTM, EPS_TTM), 2),
            "net_eps_accretion_after_td_pct": rf(pct(net_new_eps - EPS_TTM, EPS_TTM), 2),
            "bvps_accretion_pct": rf(pct(new_bvps - BVPS_26Q3, BVPS_26Q3), 2),
            "ctrl_pct_after": rf(pct(CTRL_TOTAL_26Q3, post_sh), 2),
            "note": f"尚余{rf(leftover / D('1e8'), 2)}亿可还4.67%高息欧债或充实主业现金",
        })

check_eq("反事实_A股全额回购注销EPS增厚(%)", D(str(cf_matrix[1]["eps_accretion_pct"])), D("12.00"), D("0.02"))
check_eq("反事实_B股+0%要约注销花费(亿元)", D(str(cf_matrix[2]["cash_spent_b"])), D("12.87"), D("0.01"))
check_eq("反事实_B股+0%要约注销EPS增厚(%)", D(str(cf_matrix[2]["eps_accretion_pct"])), D("13.34"), D("0.01"))
check_eq("反事实_B股+0%要约注销净EPS增厚(扣定存息 %)", D(str(cf_matrix[2]["net_eps_accretion_after_td_pct"])), D("12.34"), D("0.02"))
check_eq("反事实_B股+30%要约注销BVPS增厚(%)", D(str(cf_matrix[3]["bvps_accretion_pct"])), D("1.33"), D("0.01"))
check_eq("反事实_B股+0%注销后控股比例(%)", D(str(cf_matrix[2]["ctrl_pct_after"])), D("54.62"), D("0.01"))

# 控股 B 股两轮增持与剩余流通盘锁定推演
R1_SH = D("17999991")
R1_USD = D("26066800")
R2_INIT_SH = D("400000")
R2_INIT_USD = D("565200")
R2_Q3_EXTRA_SH = CTRL_B_26Q3 - R1_SH - R2_INIT_SH
check_eq("控股B股_一轮均价(美元)", R1_USD / R1_SH, D("1.448"), D("0.001"))
check_eq("控股B股_二轮截至26Q3累计股数", CTRL_B_26Q3 - R1_SH, D("12759959"), D("0"))
check_eq("控股B股_二轮超最小1000万下限(股)", (CTRL_B_26Q3 - R1_SH) - D("10000000"), D("2759959"), D("0"))
check_eq("控股B股_距二轮2000万上限余量(股)", D("20000000") - (CTRL_B_26Q3 - R1_SH), D("7240041"), D("0"))

# 若控股继续买满二轮 2000 万上限（即共持 37,999,991 股 B 股），占全部 B 股比例 & 总持股比例
CTRL_B_MAX_R2 = R1_SH + D("20000000")
check_eq("控股B股_二轮买满占全部B股(%)", pct(CTRL_B_MAX_R2, B_SHARES), D("24.36"), D("0.01"))
check_eq("控股B股_二轮买满后总持股比例(%)", pct(CTRL_A + CTRL_B_MAX_R2, TOTAL_SHARES), D("48.87"), D("0.01"))
# 若未来触及 50% 全面要约/强控线还差多少股
GAP_TO_50PCT = TOTAL_SHARES * D("0.50") - CTRL_TOTAL_26Q3
check_eq("控股_距50%控股线尚差股数(万股)", GAP_TO_50PCT / D("1e4"), D("1927.21"), D("0.01"))
check_eq("控股_按B股现价补齐50%线仅需(亿元)", (GAP_TO_50PCT * B_PRICE_CNY) / D("1e8"), D("1.98"), D("0.01"))

# ==============================================================================
# 输出 JSON 与终端核验报告
# ==============================================================================
result = {
    "meta": {
        "chapter": "第五章｜上海国资治理、B股增持 vs 停滞H股递表、少数股高溢价回购与激励失效审计",
        "freeze_date": "2026-12-25",
        "checks_passed": len(checks_passed),
        "checks_failed": len(checks_failed),
    },
    "anchors": {
        "a_price": rf(A_PRICE, 2),
        "b_price_usd": rf(B_PRICE_USD, 3),
        "b_price_cny": rf(B_PRICE_CNY, 4),
        "bvps_26q3": rf(BVPS_26Q3, 4),
        "bvps_26q3_hkd": rf(BVPS_26Q3_HKD, 2),
        "ctrl_a_shares": int(CTRL_A),
        "ctrl_b_26q3_shares": int(CTRL_B_26Q3),
        "ctrl_total_pct": rf(pct(CTRL_TOTAL_26Q3, TOTAL_SHARES), 2),
        "ctrl_b_of_b_pct": rf(pct(CTRL_B_26Q3, B_SHARES), 2),
    },
    "exec_governance": {
        "pay_2024_wan": rf(sum_pay_24, 2),
        "pay_2025_wan": rf(sum_pay_25, 2),
        "pay_yoy_pct": rf(pct(sum_pay_25 - sum_pay_24, sum_pay_24), 2),
        "ai_gengyun_b_shares": int(AI_B_25YE),
        "ai_gengyun_b_val_wan": rf(AI_B_VAL / D("1e4"), 2),
        "ai_gengyun_total_val_wan": rf(AI_TOTAL_VAL / D("1e4"), 2),
        "ai_gengyun_val_to_pay_x": rf(AI_TOTAL_VAL / AI_PAY_25, 2),
    },
    "agm_voting_thermometer": agm_records,
    "ma_and_minority_buyouts": {
        "plateno_3brands": plateno_summary,
        "plateno_contract_b": rf(plateno_contract_sum / D("1e8"), 4),
        "plateno_capres_ded_b": rf(plateno_capres_sum / D("1e8"), 4),
        "plateno_cash_24_b": rf(plateno_cash_24 / D("1e8"), 4),
        "plateno_tax_25_b": rf(PLATENO_TAX_25 / D("1e8"), 4),
        "vienna_3y_avg_np_b": rf(V_AVG_3Y / D("1e8"), 4),
        "vienna_134x_val_b": rf(V_134X / D("1e8"), 4),
        "vienna_implied_net_cash_b": rf(-V_IMPLIED_NET_DEBT / D("1e8"), 4),
        "vienna_implied_fy25_pe": rf(V_IMPLIED_100PCT / V_NP_25, 2),
        "vienna_implied_26h1_ann_pe": rf(V_IMPLIED_100PCT / (V_NP_26H1 * D("2")), 2),
        "vienna_100pct_3stage_cost_b": rf(V_HIST_TOTAL / D("1e8"), 2),
        "wehotel_23_25_commit_wan": rf(WH_COMM_23_25 / D("1e4"), 2),
        "wehotel_23_25_actual_wan": rf(WH_ACT_23_25 / D("1e4"), 2),
        "wehotel_achieve_pct": rf(pct(WH_ACT_23_25, WH_COMM_23_25), 2),
        "keystone_parent_100_b": rf(KS_PARENT_100 / D("1e8"), 2),
        "rpt_inject_22_23_all_b": rf(RPT_INJECT_ALL / D("1e8"), 2),
        "disposal_24_26_onshore_b": rf(DISP_24_26 / D("1e8"), 2),
    },
    "track_record_11y_and_ipo": {
        "sum_attr_11y_b": rf(sum_attr_11y / D("1e8"), 2),
        "sum_ded_11y_b": rf(sum_ded_11y / D("1e8"), 2),
        "sum_div_11y_b": rf(sum_div_11y / D("1e8"), 2),
        "payout_vs_attr_11y_pct": rf(pct(sum_div_11y, sum_attr_11y), 2),
        "payout_vs_ded_11y_pct": rf(pct(sum_div_11y, sum_ded_11y), 2),
        "raise_2016_plus_2021_b": rf(RAISE_TOTAL_16_21 / D("1e8"), 2),
        "div_cover_raises_pct": rf(pct(sum_div_11y, RAISE_TOTAL_16_21), 2),
        "ipo_2021_unspent_26h1_wan": rf(IPO_BAL_26H1 / D("1e4"), 2),
        "ipo_2021_td_weighted_rate_pct": rf(td_w_rate, 2),
        "hist_11y_rows": [
            {
                "year": yr,
                "rev_b": rf(rev_y / D("1e8"), 2),
                "attr_b": rf(attr_y / D("1e8"), 2),
                "ded_b": rf(ded_y / D("1e8"), 2),
                "roe_pct": rf(roe_pct, 2),
                "dps": rf(dps, 3),
                "div_b": rf(div_y / D("1e8"), 2),
            }
            for yr, rev_y, attr_y, ded_y, roe_pct, _, dps, div_y in HIST_11Y
        ],
    },
    "incentive_2024_lifecycle": {
        "buyback_shares": int(BUYBACK_SH),
        "buyback_amt_b": rf(BUYBACK_AMT / D("1e8"), 4),
        "buyback_avg_px": rf(BUYBACK_AVG, 2),
        "grant_1": int(GRANT_1),
        "grant_2": int(GRANT_2),
        "canc_unused": int(CANC_UNUSED),
        "canc_t1": int(CANC_T1),
        "canc_t2": int(CANC_T2),
        "remaining_restricted": int(REM_RESTRICTED),
        "net_cash_spent_to_26q3_b": rf(NET_CASH_INCENTIVE / D("1e8"), 4),
        "req_26_ded_b": rf(REQ_26_DED / D("1e8"), 2),
        "ded_9m26_b": rf(DED_9M26 / D("1e8"), 2),
        "req_26q4_gap_b": rf(REQ_26Q4_GAP / D("1e8"), 2),
        "req_26q4_vs_25q4_x": rf(REQ_26Q4_GAP / DED_25Q4, 2),
    },
    "h_share_vs_b_share_reallocation": {
        "h_1x_pb_hkd": rf(BVPS_26Q3_HKD, 2),
        "b_price_hkd": rf(B_PRICE_CNY / HKD_CNY, 2),
        "h_vs_b_premium_pct": rf(pct(BVPS_26Q3 - B_PRICE_CNY, B_PRICE_CNY), 2),
        "h_issue_15pct_scenarios": h_issue_scenarios,
        "counterfactual_reallocation_matrix": cf_matrix,
        "ctrl_b_max_r2_of_b_pct": rf(pct(CTRL_B_MAX_R2, B_SHARES), 2),
        "gap_to_50pct_ctrl_wan": rf(GAP_TO_50PCT / D("1e4"), 2),
        "gap_to_50pct_cost_at_b_b": rf((GAP_TO_50PCT * B_PRICE_CNY) / D("1e8"), 2),
    },
    "checks_passed_detail": checks_passed,
    "checks_failed_detail": checks_failed,
}

OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"=== 第五章全口径复算完成：{len(checks_passed)} 通过 / {len(checks_failed)} 失败 ===")
if checks_failed:
    for f in checks_failed:
        print("FAIL:", f)
    raise SystemExit(1)
print("输出 JSON:", OUT_JSON)
