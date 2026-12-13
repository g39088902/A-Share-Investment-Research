# -*- coding: utf-8 -*-
"""
华阳股份（600348.SH）第7章：国资治理、华阳集团关联交易与财务公司穿透
全量高精度核验与复算脚本（decimal.Decimal, prec=40, ROUND_HALF_UP）

所有底稿数值均直接采自巨潮资讯网（CNINFO）已归档定期报告与专项公告原件：
- 华阳股份 2021–2025 年年度报告、2026 年半年度报告、2026 年三季度报告
- 治理与财务公司资料_20261213/（34 份专项公告、股东会决议、ESG、关联方财务报告及三方审计扫描件）
- 财务质量与永续债资料_20261213/（26华阳Y5募集说明书、2026年跟踪评级报告、2026-08-27财务公司风险评估报告、联合资信关注公告等）
- 矿井与转型资料_20261213/（七元矿权补充协议、华阳碳材合资公告）
- 与第 5、6 章复算 JSON 严格对齐冻结基准（2026-12-07 收盘 7.88 元、3,607,500,000 股、市值 284.27 亿元）
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
import os

getcontext().prec = 40
getcontext().rounding = ROUND_HALF_UP


def D(v):
    return Decimal(str(v))


def q2(v):
    return str(v.quantize(Decimal("0.01")))


def q4(v):
    return str(v.quantize(Decimal("0.0001")))


def q6(v):
    return str(v.quantize(Decimal("0.000001")))


checks = []


def add_check(name, lhs, rhs, tol=Decimal("0.01")):
    diff = abs(lhs - rhs)
    ok = diff <= tol
    checks.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    return ok


# ==============================================================================
# 0. 基础行情与跨章对齐锚点（对齐第 5、6 章）
# ==============================================================================
SHARES_PRE_BONUS = D("2405000000")       # 2021-2022（10送5前总股本）
SHARES_POST_BONUS = D("3607500000")      # 2023-2026（10送5后总股本）
ANCHOR_PRICE = D("7.88")                 # 2026-12-07 收盘价（元）
LATEST_PRICE = D("7.98")                 # 2026-12-11 收盘价（元）
MARKET_CAP_YUAN = SHARES_POST_BONUS * ANCHOR_PRICE          # 28,427,100,000.00 元
MARKET_CAP_YI = MARKET_CAP_YUAN / D("1e8")                  # 284.2710 亿元
PROFORMA_COMMON_EQ_YI = D("281.6562")    # 第6章：26Q3 归母381.44亿 - 永续债99.76亿 - 250.47万费用冲减
PROFORMA_TRUE_PB = D("284.2710") / PROFORMA_COMMON_EQ_YI    # ~1.0093x
PROFORMA_COMMON_NP_TTM_YI = D("20.4494") # 第6章：TTM备考普通股净利润（亿）

add_check("基础_总股本送股比例校验_2405x1.5=3607.5", SHARES_PRE_BONUS * D("1.5"), SHARES_POST_BONUS, tol=D("0"))
add_check("基础_20261207总市值亿元校验", MARKET_CAP_YI, D("284.271"), tol=D("0.001"))

# ==============================================================================
# Module A: 控股股东华阳集团股权穿透、母公司债务压力与体外亏损缺口
# ==============================================================================
# A1. 华阳集团上层国资产权结构（2026-05-23 变更完成，单位：%）
parent_holders_pct = {
    "山西省国资委": D("53.8051"),
    "中国信达资产管理股份有限公司": D("34.6720"),
    "山西省财政厅": D("5.9783"),
    "山西焦煤集团有限责任公司": D("5.5446"),
}
parent_holders_sum = sum(parent_holders_pct.values())
add_check("A1_华阳集团穿透股权加总=100%", parent_holders_sum, D("100.0000"), tol=D("0.0001"))

# A2. 华阳集团持有华阳股份股份、质押、融券/信用担保证券及历年股利（单位：股 / 元）
hy_group_shares_pre = D("1335347578")    # 2021-2022 期末（2021年减持67,690,662股后）
hy_group_shares_post = D("2003021367")   # 2023-2026Q3 期末
add_check("A2_华阳集团10送5前后持股校验", hy_group_shares_pre * D("1.5"), hy_group_shares_post, tol=D("0"))

hy_group_stake_pct = hy_group_shares_post / SHARES_POST_BONUS * D("100")
add_check("A2_华阳集团持股比例=55.52%", hy_group_stake_pct, D("55.5238"), tol=D("0.01"))

pledged_2021 = D("633828458")
pledged_2022 = D("525519120")            # 2022-01-13 解除可交债质押108,309,338股
pledged_2023_to_26q3 = D("275559560")    # 2023-10-19 解除512,719,120股后（基于10送5后）
add_check("A2_2022年1月解除可交债质押校验", pledged_2021 - D("108309338"), pledged_2022, tol=D("0"))
add_check("A2_2023年10月送股后质押变化校验", pledged_2022 * D("1.5") - D("512719120"), pledged_2023_to_26q3, tol=D("0"))

pledge_ratio_stake = pledged_2023_to_26q3 / hy_group_shares_post * D("100")
pledge_ratio_total = pledged_2023_to_26q3 / SHARES_POST_BONUS * D("100")
add_check("A2_质押占华阳集团持股比=13.76%", pledge_ratio_stake, D("13.7572"), tol=D("0.01"))
add_check("A2_质押占公司总股本比=7.64%", pledge_ratio_total, D("7.6385"), tol=D("0.01"))

# 5.40375亿股中信证券信用担保证券表决权复原恒等式
# 2025-12-30 第三次临时股东会：出席总股数1,634,449,281；关联议案非关联股东同意+反对+弃权=171,802,914
# 2026-11-17 第二次临时股东会：解除540,375,000信用担保证券划转后，非关联股东最高票约30,251,122，出席总股数2,033,272,489
margin_collateral_shares = D("540375000")
egm25_3_total_voted = D("1634449281")
egm25_3_non_rpt_voted = D("171802914")
egm25_3_parent_voted = egm25_3_total_voted - egm25_3_non_rpt_voted  # 1,462,646,367
add_check(
    "A2_2025EGM3华阳集团实际投票=持股扣除5.40375亿担保股",
    hy_group_shares_post - margin_collateral_shares,
    egm25_3_parent_voted,
    tol=D("0"),
)
egm26_2_total_voted = D("2033272489")
egm26_2_implied_minority = egm26_2_total_voted - hy_group_shares_post  # 30,251,122

# A3. 华阳集团与关联体外主体（太化集团、华阳新材600281）财务健康度（单位：万元，源自2026关联交易预计p6 & 26华阳Y5募集书p42）
parent_fin = {
    "2024_audited": {
        "assets_wan": D("19967909.87"),
        "liab_wan": D("15747218.36"),
        "attr_eq_wan": D("1640992.34"),
        "rev_wan": D("5654612.55"),
        "net_profit_wan": D("-97200"),       # 25Y3/26Y5合并口径 -9.72 亿元（待核对注：25Y3披露-9.72亿，26Y5待对齐）
        "attr_np_wan": D("-212245.17"),
    },
    "9M25_unaudited": {
        "assets_wan": D("19602568.97"),
        "liab_wan": D("15598364.57"),
        "attr_eq_wan": D("1359634.61"),
        "rev_wan": D("4404378.48"),
        "attr_np_wan": D("-116469.63"),
    },
    "2025_from_26Y5": {
        "assets_yi": D("1998.56"),
        "total_eq_yi": D("402.33"),
        "rev_yi": D("540.04"),
        "net_profit_yi": D("-4.65"),
    },
}
dar_parent_2024 = parent_fin["2024_audited"]["liab_wan"] / parent_fin["2024_audited"]["assets_wan"] * D("100")
dar_parent_9m25 = parent_fin["9M25_unaudited"]["liab_wan"] / parent_fin["9M25_unaudited"]["assets_wan"] * D("100")
liab_parent_2025_yi = parent_fin["2025_from_26Y5"]["assets_yi"] - parent_fin["2025_from_26Y5"]["total_eq_yi"]
dar_parent_2025 = liab_parent_2025_yi / parent_fin["2025_from_26Y5"]["assets_yi"] * D("100")

add_check("A3_华阳集团2024资产负债率=78.86%", dar_parent_2024, D("78.8626"), tol=D("0.01"))
add_check("A3_华阳集团9M25资产负债率=79.57%", dar_parent_9m25, D("79.5731"), tol=D("0.01"))
add_check("A3_华阳集团2025推算资产负债率=79.87%", dar_parent_2025, D("79.8690"), tol=D("0.01"))

# 2024年华阳集团合并净资产(资产-负债) vs 归母净资产 -> 少数股东权益（核心即600348非控股权等）
total_eq_parent_2024_yi = (parent_fin["2024_audited"]["assets_wan"] - parent_fin["2024_audited"]["liab_wan"]) / D("10000")
minority_eq_parent_2024_yi = total_eq_parent_2024_yi - parent_fin["2024_audited"]["attr_eq_wan"] / D("10000")
# 2025年华阳集团合并净利润(-4.65亿) vs 华阳股份合并净利润(21.7043亿) -> 集团体外合并层净亏损差额
listco_np_2025_yi = D("2170425263.18") / D("1e8")
ex_listco_np_gap_2025_yi = parent_fin["2025_from_26Y5"]["net_profit_yi"] - listco_np_2025_yi  # -4.65 - 21.7043 = -26.3543亿
listco_np_2024_yi = D("2603736975.68") / D("1e8")
# 2024华阳股份归母净利22.2475亿 * 55.5238% = 12.3527亿；而华阳集团归母净利为 -21.2245亿 -> 集团母公司及其他体外归母净损约 -33.58亿！
listco_parent_np_2024_yi = D("22.2475")
ex_listco_attr_np_2024_yi = (parent_fin["2024_audited"]["attr_np_wan"] / D("10000")) - listco_parent_np_2024_yi * (hy_group_stake_pct / D("100"))

add_check("A3_2024华阳集团总权益约422.07亿", total_eq_parent_2024_yi, D("422.0692"), tol=D("0.01"))
add_check("A3_2025华阳集团合并净利减华阳股份净利=-26.35亿", ex_listco_np_gap_2025_yi, D("-26.3543"), tol=D("0.01"))

# 太化集团（托管/同受华阳集团控制，资不抵债）
taihua_2024 = {"assets": D("3624306.34"), "liab": D("4060388.80"), "attr_eq": D("-270854.18"), "rev": D("313482.34"), "attr_np": D("-18138.13")}
taihua_9m25 = {"assets": D("3529400.55"), "liab": D("3996404.98"), "attr_eq": D("-290879.10"), "rev": D("269146.35"), "attr_np": D("-20251.06")}
taihua_dar_2024 = taihua_2024["liab"] / taihua_2024["assets"] * D("100")
taihua_dar_9m25 = taihua_9m25["liab"] / taihua_9m25["assets"] * D("100")
add_check("A3_太化集团2024负债率=112.03%", taihua_dar_2024, D("112.0322"), tol=D("0.01"))
add_check("A3_太化集团9M25负债率=113.23%", taihua_dar_9m25, D("113.2318"), tol=D("0.01"))

# A4. 2021–2025 年度华阳股份普通股现金分红及华阳集团实得现金分红（核验年度现金回流）
ord_divs = [
    {"year": 2021, "total_yuan": D("1202500000.00"), "parent_shares": hy_group_shares_pre,  "total_shares": SHARES_PRE_BONUS},
    {"year": 2022, "total_yuan": D("2109185000.00"), "parent_shares": hy_group_shares_pre,  "total_shares": SHARES_PRE_BONUS},
    {"year": 2023, "total_yuan": D("2590185000.00"), "parent_shares": hy_group_shares_post, "total_shares": SHARES_POST_BONUS},
    {"year": 2024, "total_yuan": D("1114717500.00"), "parent_shares": hy_group_shares_post, "total_shares": SHARES_POST_BONUS},
    {"year": 2025, "total_yuan": D("854977500.00"),  "parent_shares": hy_group_shares_post, "total_shares": SHARES_POST_BONUS},
]
cum_ord_div_21_25 = Decimal("0")
cum_parent_div_21_25 = Decimal("0")
for d in ord_divs:
    share_pct = d["parent_shares"] / d["total_shares"]
    d["parent_div_yuan"] = d["total_yuan"] * share_pct
    cum_ord_div_21_25 += d["total_yuan"]
    cum_parent_div_21_25 += d["parent_div_yuan"]

add_check("A4_2021-2025普通股现金分红累计=78.71565亿", cum_ord_div_21_25 / D("1e8"), D("78.71565"), tol=D("0.0001"))
add_check("A4_2021-2025华阳集团按55.5238%分得红利=43.7059亿", cum_parent_div_21_25 / D("1e8"), D("43.7059"), tol=D("0.001"))

# ==============================================================================
# Module B: 华阳财务公司（2021–2026H1）资金集中管理、存款剪刀差、净输血测算
# ==============================================================================
# 注：2025年末 58.16亿(纯存款 5,815,596,864.14元) + 6,672,440.00元(其他货币资金/保函保证金) = 5,822,269,304.14元(58.22亿)
#     2026H1末 53.25亿(纯存款 5,325,010,345.27元) + 2,000,000.00元(其他货币资金) = 5,327,010,345.27元(53.27亿)
add_check("B0_2025末纯存款+其他货币资金=58.2227亿", D("5815596864.14") + D("6672440.00"), D("5822269304.14"), tol=D("0"))
add_check("B0_2026H1纯存款+其他货币资金=53.2701亿", D("5325010345.27") + D("2000000.00"), D("5327010345.27"), tol=D("0"))

# 5.5年财务公司核心数据（单位：元）
finco_series = [
    {
        "period": "2021",
        "listco_cash_total": D("16068030219.78"),
        "listco_dep_beg": D("5880694807.14"),
        "listco_dep_in": D("117758505751.04"),
        "listco_dep_out": D("112808086832.64"),
        "listco_dep_end": D("10831113725.54"),  # 2021AR Sec5；注2022AR追溯调整期初为10,836,792,700
        "listco_loan_end": D("130000000.00"),
        "listco_dep_int": D("44317109.87"),
        "listco_loan_int": D("16271512.18"),
        "listco_fee": D("1893040.98") + D("1695788.16"),  # 委贷189.30万+承兑169.58万
        "fc_assets": D("22379399600"),
        "fc_liab": D("18327895000"),
        "fc_equity": D("4051504600"),
        "fc_rev": D("724287800"),
        "fc_np": D("311494400"),
        "fc_dep_all": None,
        "fc_loan_all": None,
        "fc_div_to_listco": D("0"),  # 未单独披露或0（待核查）
        "stake_pct": D("27.59"),
    },
    {
        "period": "2022",
        "listco_cash_total": D("17434668773.04"),
        "listco_dep_beg": D("10836792700.00"),
        "listco_dep_in": D("104812709900.00"),
        "listco_dep_out": D("104520392300.00"),
        "listco_dep_end": D("11129284847.74"),  # Note 6(1)精确值（Sec5万元表1,112,911.03万，差17.38万尾差/子科目口径）
        "listco_loan_end": D("50000000.00"),
        "listco_dep_int": D("101665256.40"),
        "listco_loan_int": D("2905083.33"),
        "listco_fee": D("2288916.58") + D("27968.56"),
        "fc_assets": D("21368190200"),
        "fc_liab": D("17350059100"),
        "fc_equity": D("4018131100"),
        "fc_rev": D("472487800"),
        "fc_np": D("266626500"),
        "fc_dep_all": None,
        "fc_loan_all": None,
        "fc_div_to_listco": D("82770000.00"),
        "stake_pct": D("27.59"),
    },
    {
        "period": "2023",
        "listco_cash_total": D("14497415392.10"),
        "listco_dep_beg": D("11129284847.74"),
        "listco_dep_in": D("99191580200.00"),
        "listco_dep_out": D("102195877600.00"),
        "listco_dep_end": D("8124987420.35"),
        "listco_loan_end": D("0.00"),
        "listco_dep_int": D("104685222.14"),
        "listco_loan_int": D("639777.78"),
        "listco_fee": D("1328264.15") + D("59691.91"),
        "fc_assets": D("19472354000"),
        "fc_liab": D("15416607700"),
        "fc_equity": D("4055746300"),
        "fc_rev": D("403546000"),
        "fc_np": D("277615200"),
        "fc_dep_all": D("15298926300"),
        "fc_loan_all": D("12388350600"),
        "fc_div_to_listco": D("66216000.00"),
        "stake_pct": D("27.59"),
    },
    {
        "period": "2024",
        "listco_cash_total": D("11619833086.12"),
        "listco_dep_beg": D("8124987420.35"),
        "listco_dep_in": D("108147385300.00"),
        "listco_dep_out": D("110542374100.00"),
        "listco_dep_end": D("5729998586.76"),
        "listco_loan_end": D("40000000.00"),
        "listco_dep_int": D("61849218.88"),
        "listco_loan_int": D("4794890.25"),
        "listco_fee": D("2049966.42") + D("12054.51"),
        "fc_assets": D("17143786600"),
        "fc_liab": D("12840438600"),
        "fc_equity": D("4303348000"),
        "fc_rev": D("304244200"),
        "fc_np": D("247601700"),
        "fc_dep_all": D("12736601400"),
        "fc_loan_all": D("10479152700"),
        "fc_div_to_listco": D("0.00"),
        "stake_pct": D("27.59"),
    },
    {
        "period": "2025",
        "listco_cash_total": D("11882237496.43"),
        "listco_dep_beg": D("5729998586.76"),
        "listco_dep_in": D("88180697014.39"),
        "listco_dep_out": D("88088426297.01"),
        "listco_dep_end": D("5822269304.14"),
        "listco_loan_end": D("10000000.00"),
        "listco_dep_int": D("39569095.74"),
        "listco_loan_int": D("2395291.67"),
        "listco_fee": D("1022286.79") + D("22562.89"),
        "fc_assets": D("16089360000"),
        "fc_liab": D("11560795400"),
        "fc_equity": D("4528564700"),
        "fc_rev": D("383133300"),
        "fc_np": D("225216700"),
        "fc_dep_all": None,
        "fc_loan_all": None,
        "fc_div_to_listco": D("0.00"),
        "stake_pct": D("34.49"),
    },
    {
        "period": "2026H1",
        "listco_cash_total": D("11163679802.95"),
        "listco_dep_beg": D("5822269304.14"),
        "listco_dep_in": D("42806765400.00"),
        "listco_dep_out": D("43302024400.00"),
        "listco_dep_end": D("5327010345.27"),
        "listco_loan_end": D("0.00"),
        "listco_dep_int": D("18012930.72"),
        "listco_loan_int": D("3137366.64"),
        "listco_fee": D("0.00"),  # 2026H1 附注未披露当期委贷/保函手续费（仅列上期/未填）
        "fc_assets": D("17334749100"),
        "fc_liab": D("12683739400"),
        "fc_equity": D("4651009800"),
        "fc_rev": D("182990100"),
        "fc_np": D("122445100"),
        "fc_dep_all": None,
        "fc_loan_all": None,
        "fc_div_to_listco": D("0.00"),
        "stake_pct": D("34.49"),
    },
]

# B1. 2025 资金流水与年末余额精确勾稽（专项说明汇总表）
add_check(
    "B1_2025财务公司存款期初+存入-取出=期末精确至分",
    finco_series[4]["listco_dep_beg"] + finco_series[4]["listco_dep_in"] - finco_series[4]["listco_dep_out"],
    finco_series[4]["listco_dep_end"],
    tol=D("0"),
)

# B2. 财务公司存款占比 & 隐含收益率 & 第5章负利差对照
cum_dep_int = Decimal("0")
cum_loan_int_fee = Decimal("0")
for row in finco_series:
    avg_dep = (row["listco_dep_beg"] + row["listco_dep_end"]) / D("2")
    raw_yield = row["listco_dep_int"] / avg_dep * D("100")
    if row["period"] == "2026H1":
        ann_yield = raw_yield * D("2")
    else:
        ann_yield = raw_yield
    row["cash_share_pct"] = row["listco_dep_end"] / row["listco_cash_total"] * D("100")
    row["implied_yield_ann_pct"] = ann_yield
    row["net_export_yuan"] = row["listco_dep_end"] - row["listco_loan_end"]
    row["turnover_x"] = row["listco_dep_in"] / row["listco_dep_end"]
    cum_dep_int += row["listco_dep_int"]
    cum_loan_int_fee += (row["listco_loan_int"] + row["listco_fee"])

# 对齐第5章隐含存款利率：2025 = 0.69%（基于平均余额57.76亿为0.6850%，或基于58.22亿/第5章口径0.6850%->0.69%），2026H1 = 0.65%
add_check("B2_2025财务公司隐含存款年化收益率=0.69%", finco_series[4]["implied_yield_ann_pct"], D("0.6850"), tol=D("0.01"))
add_check("B2_2026H1财务公司隐含存款年化收益率=0.65%", finco_series[5]["implied_yield_ann_pct"], D("0.6462"), tol=D("0.01"))
add_check("B2_2025财务公司存款周转率=15.15倍", finco_series[4]["turnover_x"], D("15.1454"), tol=D("0.01"))

# 第5章利差机会成本校验：2.86%外部借款成本 - 0.6850% -> 2.175% (第5章披露 2.17 pct, 年化损失 1.2661 亿元)
ch5_spread_yi = D("1.2661")
# 以第5章1.2661亿元按 8%/10% 贴现永续资本化（治理折价维度一，仅供量化敏感性参考，非目标价）
finco_drag_cap_8pct_yi = ch5_spread_yi / D("0.08")    # 15.8263 亿元
finco_drag_cap_10pct_yi = ch5_spread_yi / D("0.10")   # 12.6610 亿元
finco_drag_pct_mc_8pct = finco_drag_cap_8pct_yi / MARKET_CAP_YI * D("100")
finco_drag_pct_mc_10pct = finco_drag_cap_10pct_yi / MARKET_CAP_YI * D("100")
add_check("B2_5.5年累计存款利息收入=3.7010亿元", cum_dep_int / D("1e8"), D("3.7010"), tol=D("0.001"))

# B3. 财务公司资产负债表滚动分红与 2025-11 6.90% 股权收购估值验证
# 2023 -> 2024: 405,574.63 + 24,760.17 = 430,334.80 (零分红)
# 2024 -> 2025: 430,334.80 + 22,521.67 = 452,856.47 (零分红)
# 2025 -> 2026H1: 452,856.47 + 12,244.51 = 465,100.98 (零分红)
add_check("B3_财务公司2024零分红权益恒等式", D("405574.63") + D("24760.17"), D("430334.80"), tol=D("0.01"))
add_check("B3_财务公司2025零分红权益恒等式", D("430334.80") + D("22521.67"), D("452856.47"), tol=D("0.01"))
add_check("B3_财务公司2026H1零分红权益恒等式", D("452856.47") + D("12244.51"), D("465100.98"), tol=D("0.01"))

# 2025年11月向三维华邦收购6.90%股权作价 307,428,258.06 元
finco_acq_cost_yuan = D("307428258.06")
finco_acq_stake = D("0.0690")
finco_implied_100pct_yi = finco_acq_cost_yuan / finco_acq_stake / D("1e8")  # 44.5548 亿元
finco_acq_pb_vs_24eq = finco_implied_100pct_yi / (D("430334.80") / D("10000"))
finco_acq_pb_vs_25eq = finco_implied_100pct_yi / (D("452856.47") / D("10000"))
add_check("B3_6.90%股权交易折合财务公司整体估值=44.55亿", finco_implied_100pct_yi, D("44.5548"), tol=D("0.01"))
add_check("B3_2025末长投持股34.49%按净资产份额=156177.36万", D("452856.47") * D("0.3448717"), D("156177.36"), tol=D("5.0"))  # 34.49%披露四舍五入至两位小数

# B4. 财务公司向非上市公司体外成员单位输血测算（2023、2024 可比期准确值）
fc_23_non_listco_loans_yi = (D("12388350600") - D("0")) / D("1e8")
fc_24_non_listco_loans_yi = (D("10479152700") - D("40000000")) / D("1e8")
fc_23_listco_dep_share_pct = D("8124987420.35") / D("15298926300") * D("100")
fc_24_listco_dep_share_pct = D("5729998586.76") / D("12736601400") * D("100")
add_check("B4_2023财务公司存款中华阳股份占比=53.11%", fc_23_listco_dep_share_pct, D("53.1082"), tol=D("0.01"))
add_check("B4_2024财务公司存款中华阳股份占比=44.99%", fc_24_listco_dep_share_pct, D("44.9884"), tol=D("0.01"))
add_check("B4_2024财务公司对非上市主体放贷=104.39亿", fc_24_non_listco_loans_yi, D("104.3915"), tol=D("0.01"))

# ==============================================================================
# Module C: 日常关联交易规模、2025公告与年报口径勾稽、往来坏账与营运资金占用
# ==============================================================================
# C1. 2023-2026E 关联采购与关联销售（日常关联交易执行/预计公告口径，单位：万元）
rpt_ann = [
    {"year": "2023",   "pur_wan": D("640442.40"), "sal_wan": D("332568.14"), "cost_yi": D("157.1323"), "rev_yi": D("285.1816")},
    {"year": "2024",   "pur_wan": D("438417.37"), "sal_wan": D("50318.19"),  "cost_yi": D("164.3239"), "rev_yi": D("250.6020")},
    {"year": "2025",   "pur_wan": D("422958.77"), "sal_wan": D("93388.96"),  "cost_yi": D("129.8431"), "rev_yi": D("214.4433")},
    {"year": "2026E",  "pur_wan": D("538657.00"), "sal_wan": D("77971.00"),  "cost_yi": None,          "rev_yi": None},
]
for r in rpt_ann:
    r["net_pur_wan"] = r["pur_wan"] - r["sal_wan"]
    if r["cost_yi"]:
        r["pur_share_cost_pct"] = (r["pur_wan"] / D("10000")) / r["cost_yi"] * D("100")
        r["sal_share_rev_pct"] = (r["sal_wan"] / D("10000")) / r["rev_yi"] * D("100")

# C2. 2025年关联采购口径精确勾稽：2026-04-27执行公告(422,958.77万) vs 2025AR附注/评级报告(3,976,112,877.54元 = 39.76亿)
pur_25_note_yuan = D("3976112877.54")
pur_25_ann_wan = D("422958.77")
# 公告含三类非附注“购销”表格项目：资产租赁(21,203.41万)、托管费用(3,576.74万)、财务费用(567.33万)
non_gouxiao_25_wan = D("21203.41") + D("3576.74") + D("567.33")
add_check(
    "C2_2025年报附注关联采购39.76亿+租赁托管财务2.53亿=执行公告42.30亿",
    pur_25_note_yuan / D("10000") + non_gouxiao_25_wan,
    pur_25_ann_wan,
    tol=D("0.05"),
)

# 物资经销公司采购占比（2025：设备83,563.79万 + 材料配件138,276.30万 = 221,840.09万）
wuzi_25_wan = D("83563.79") + D("138276.30")
wuzi_share_25_pct = wuzi_25_wan / pur_25_ann_wan * D("100")
hongxia_25_wan = D("73399.83") + D("47438.97") + D("1695.61")  # 宏厦三+宏厦建筑工程及托管
hongxia_share_25_pct = hongxia_25_wan / pur_25_ann_wan * D("100")
add_check("C2_2025物资经销公司采购占关联采购52.45%", wuzi_share_25_pct, D("52.4496"), tol=D("0.05"))

# C3. 关联应收/应付未结算项目与坏账演化（2022–2026H1）
rpt_ar_history = [
    {"period": "2022",   "rpt_ar_gross_yuan": D("3188704284.06"), "rpt_ar_bd_yuan": D("1626334957.98")},
    {"period": "2023",   "rpt_ar_gross_yuan": D("3167445083.77"), "rpt_ar_bd_yuan": D("1980982961.29")},
    {"period": "2024",   "rpt_ar_gross_yuan": D("1557287658.88"), "rpt_ar_bd_yuan": D("1259242766.94")},  # 2025AR期初栏
    {"period": "2025",   "rpt_ar_gross_yuan": D("2733085381.54"), "rpt_ar_bd_yuan": D("1788755172.20")},
    {"period": "2026H1", "rpt_ar_gross_yuan": D("2722171350.29"), "rpt_ar_bd_yuan": D("1840559043.39")},
]
for r in rpt_ar_history:
    r["rpt_ar_net_yuan"] = r["rpt_ar_gross_yuan"] - r["rpt_ar_bd_yuan"]
    r["rpt_bd_cov_pct"] = r["rpt_ar_bd_yuan"] / r["rpt_ar_gross_yuan"] * D("100")

# 核对2025YE与2026H1全公司应收账款占比
tot_ar_gross_25 = D("4678912357.71")
tot_ar_bd_25 = D("2835186916.70")
tot_ar_gross_26h1 = D("4707140537.32")
tot_ar_bd_26h1 = D("2914783191.03")

rpt_ar_share_gross_25 = rpt_ar_history[3]["rpt_ar_gross_yuan"] / tot_ar_gross_25 * D("100")
rpt_ar_share_gross_26h1 = rpt_ar_history[4]["rpt_ar_gross_yuan"] / tot_ar_gross_26h1 * D("100")
rpt_ar_share_bd_26h1 = rpt_ar_history[4]["rpt_ar_bd_yuan"] / tot_ar_bd_26h1 * D("100")

add_check("C3_2025关联应收账款坏账覆盖率=65.45%", rpt_ar_history[3]["rpt_bd_cov_pct"], D("65.4482"), tol=D("0.01"))
add_check("C3_2026H1关联应收账款坏账覆盖率=67.61%", rpt_ar_history[4]["rpt_bd_cov_pct"], D("67.6136"), tol=D("0.01"))
add_check("C3_2026H1关联应收占全公司应收原值=57.83%", rpt_ar_share_gross_26h1, D("57.8307"), tol=D("0.05"))
add_check("C3_2026H1关联应收坏账占全公司总坏账=63.15%", rpt_ar_share_bd_26h1, D("63.1457"), tol=D("0.05"))

# 2026H1 Top4 关联前五大应收账款合计占比
top4_rpt_ar_26h1_yuan = D("492596675.56") + D("382073767.69") + D("320670029.58") + D("308238219.19")
top4_rpt_bd_26h1_yuan = D("63866526.55") + D("340637065.95") + D("320670029.58") + D("289933322.28")
add_check(
    "C3_2026H1Top4关联应收+富宝源=前五名17.7550亿",
    top4_rpt_ar_26h1_yuan + D("271924052.76"),
    D("1775502744.78"),
    tol=D("0"),
)

# 2025YE & 2026H1 关联净营运资金/债权债务余额全表（不含货币资金）
wc_25 = {
    "ar_net": rpt_ar_history[3]["rpt_ar_net_yuan"],
    "prepay_net": D("113697678.97") - D("15574818.01"),
    "other_rec_net": D("884350400.56") - D("865766969.21"),
    "ap": D("3590284426.18"),
    "np": D("62936235.24"),
    "other_pay": D("643362843.94"),
    "pre_rec": D("242161.71"),
    "contract_liab": D("33920889.84"),
    "curr_noncurr_liab": D("42801328.10"),
    "lease_liab": D("384824318.59"),
    "div_payable": D("367500000.00"),
}
wc_26h1 = {
    "ar_net": rpt_ar_history[4]["rpt_ar_net_yuan"],
    "prepay_net": D("195355192.17") - D("15574818.01"),
    "other_rec_net": D("1048832719.74") - D("867419223.17"),
    "ap": D("3086571812.13"),
    "np": D("36252772.00"),
    "other_pay": D("655000460.23"),
    "pre_rec": D("564197.48"),
    "contract_liab": D("45487533.74"),
    "curr_noncurr_liab": D("22050453.93"),
    "lease_liab": D("373529712.02"),
    "div_payable": D("294000000.00"),
}
tot_rec_net_25 = wc_25["ar_net"] + wc_25["prepay_net"] + wc_25["other_rec_net"]
tot_pay_25 = wc_25["ap"] + wc_25["np"] + wc_25["other_pay"] + wc_25["pre_rec"] + wc_25["contract_liab"]
tot_rec_net_26h1 = wc_26h1["ar_net"] + wc_26h1["prepay_net"] + wc_26h1["other_rec_net"]
tot_pay_26h1 = wc_26h1["ap"] + wc_26h1["np"] + wc_26h1["other_pay"] + wc_26h1["pre_rec"] + wc_26h1["contract_liab"]

net_rpt_wc_25_yi = (tot_pay_25 - tot_rec_net_25) / D("1e8")
net_rpt_wc_26h1_yi = (tot_pay_26h1 - tot_rec_net_26h1) / D("1e8")
# 注：应付账款等净占款主要系对物资经销/宏厦/集团的经营性应付款项，但同期存放在财务公司货币资金高达58.22亿/53.27亿！
add_check("C3_2026H1关联经营净应付款合计38.24亿减应收净额12.43亿=25.81亿", net_rpt_wc_26h1_yi, D("25.8100"), tol=D("0.01"))

# ==============================================================================
# Module D: 公司治理、高管薪酬与中小股东反对率时间序列
# ==============================================================================
exec_comp_wan = {
    "2021": D("1146.33"),
    "2022": D("1248.94"),
    "2023": D("1103.85"),
    "2024": D("862.90"),
    "2025": D("849.11"),
}
comp_chg_25_vs_22_pct = (exec_comp_wan["2025"] - exec_comp_wan["2022"]) / exec_comp_wan["2022"] * D("100")
attr_np_chg_25_vs_22_pct = (D("17.0303") - D("70.2396")) / D("70.2396") * D("100")
add_check("D1_2025关键高管薪酬较2022高点变动=-32.01%", comp_chg_25_vs_22_pct, D("-32.0135"), tol=D("0.01"))
add_check("D1_2025归母净利润较2022高点变动=-75.75%", attr_np_chg_25_vs_22_pct, D("-75.7540"), tol=D("0.01"))

# 中小股东（<5%）重大议案反对+弃权率核验（源自各次股东大会决议公告，均直接采用公告披露的反对%+弃权%之和校验）
minority_dissent = [
    {"meeting": "2023AGM (2024-05-30)", "item": "2024年日常关联交易预计",       "against": D("17.9552"), "abstain": D("0.0027"), "total_dissent": D("17.9579")},
    {"meeting": "2024AGM (2025-05-27)", "item": "2025年日常关联交易预计",       "against": D("11.4416"), "abstain": D("0.0043"), "total_dissent": D("11.4459")},
    {"meeting": "2024AGM (2025-05-27)", "item": "董事、监事薪酬议案",           "against": D("6.4533"),  "abstain": D("0.0065"), "total_dissent": D("6.4598")},
    {"meeting": "2025EGM2 (2025-09-23)","item": "取消监事会及修订公司章程",     "against": D("4.1605"),  "abstain": D("0.0184"), "total_dissent": D("4.1789")},
    {"meeting": "2025EGM2 (2025-09-23)","item": "修订股东会议事规则（等四项制度均超33%）", "against": D("33.3684"), "abstain": D("0.0184"), "total_dissent": D("33.3868")},
    {"meeting": "2025EGM2 (2025-09-23)","item": "修订董事会议事规则",           "against": D("34.2213"), "abstain": D("0.0184"), "total_dissent": D("34.2397")},
    {"meeting": "2025EGM2 (2025-09-23)","item": "修订独立董事工作制度",         "against": D("34.7245"), "abstain": D("0.0184"), "total_dissent": D("34.7429")},
    {"meeting": "2025EGM3 (2025-12-30)","item": "续签财务公司金融服务协议",     "against": D("3.8902"),  "abstain": D("0.1027"), "total_dissent": D("3.9929")},
    {"meeting": "2025EGM3 (2025-12-30)","item": "2026年日常关联交易预计",       "against": D("4.0005"),  "abstain": D("0.1325"), "total_dissent": D("4.1330")},
    {"meeting": "2025EGM3 (2025-12-30)","item": "七元矿权委托服务补充协议",     "against": D("0.5067"),  "abstain": D("0.1043"), "total_dissent": D("0.6110")},
    {"meeting": "2025AGM (2026-06-16)", "item": "2025年度利润分配预案",         "against": D("12.7618"), "abstain": D("0.0213"), "total_dissent": D("12.7831")},
    {"meeting": "2025AGM (2026-06-16)", "item": "董事薪酬方案",                 "against": D("15.4050"), "abstain": D("0.0197"), "total_dissent": D("15.4247")},
    {"meeting": "2025AGM (2026-06-16)", "item": "买董责险议案",                 "against": D("14.3160"), "abstain": D("0.0199"), "total_dissent": D("14.3359")},
    {"meeting": "2026EGM1 (2026-09-15)","item": "公开发行23亿元可续期公司债",   "against": D("8.5256"),  "abstain": D("0.0433"), "total_dissent": D("8.5689")},
]
for item in minority_dissent:
    add_check(f"D2_股东会反对加弃权_{item['meeting']}_{item['item']}", item["against"] + item["abstain"], item["total_dissent"], tol=D("0.0001"))

# 2026EGM2 累积投票制第九届董事会非独立董事最高/最低中小支持率
add_check("D2_2026EGM2非独董王永革未赞成比例=12.69%", D("100.0000") - D("87.3119"), D("12.6881"), tol=D("0.0001"))
add_check("D2_2026EGM2非独董王大力未赞成比例=12.69%", D("100.0000") - D("87.3118"), D("12.6882"), tol=D("0.0001"))
add_check("D2_2026EGM2独立董事吴秋生未赞成比例=9.61%",  D("100.0000") - D("90.3910"), D("9.6090"),  tol=D("0.0001"))

# ==============================================================================
# Module E: 治理折价多维量化感度框架（无主观目标价、无概率赋权）
# ==============================================================================
# 1) 财务公司低息滞留负利差资本化价值（1.2661 亿元/年 @ 8%/10% 贴现）= 12.66 - 15.83 亿元
# 2) 关联应收账款剩余未提足坏账账面净值（26H1: 8.8161亿元；其中对华阳集团1830万、兆丰铝电4144万、阳煤五矿4.2873亿、寺家庄1.8525亿等）
rpt_ar_net_26h1_yi = rpt_ar_history[4]["rpt_ar_net_yuan"] / D("1e8")
# 重点风险三项合计（阳煤五矿净额4.2873亿 + 兆丰铝电净额0.4144亿 + 华阳集团净额0.1830亿 + 新宇岩土0.3868亿 + 亚美0.1731亿）
risky_rpt_ar_net_yi = (
    (D("492596675.56") - D("63866526.55"))
    + (D("382073767.69") - D("340637065.95"))
    + (D("308238219.19") - D("289933322.28"))
    + (D("80174362.59") - D("41491205.54"))
    + (D("47429660.37") - D("30123728.79"))
) / D("1e8")
# 若对该8.82亿元关联应收净额按假设性20%/50%/100%再减值情景测算占市值比例：
rpt_ar_stress = {
    "20pct": (rpt_ar_net_26h1_yi * D("0.20")),
    "50pct": (rpt_ar_net_26h1_yi * D("0.50")),
    "100pct": rpt_ar_net_26h1_yi,
}
# 3) 2025年日常关联采购(42.30亿)若按假设性 1% / 3% / 5% 关联采购定价让利空间估算（扣25%税后净利弹性 & 对第6章TTM备考普通股净利20.45亿影响）
proc_423_yi = pur_25_ann_wan / D("10000")
proc_margin_sens = {}
for pct_str, rate in [("1pct", D("0.01")), ("3pct", D("0.03")), ("5pct", D("0.05"))]:
    pretax = proc_423_yi * rate
    aftertax = pretax * D("0.75")
    np_boost_pct = aftertax / PROFORMA_COMMON_NP_TTM_YI * D("100")
    proc_margin_sens[pct_str] = {
        "pretax_yi": q4(pretax),
        "aftertax_yi": q4(aftertax),
        "share_of_ttm_common_np_pct": q2(np_boost_pct),
    }

# 4) 第6章 SOTP 零重复扣减下治理贴现参照：财务公司12.66亿+若50%关联应收再减值4.41亿 = 17.07亿（占冻结总市值284.27亿的6.00%）
add_check("E1_26H1关联应收账款净额=8.8161亿元", rpt_ar_net_26h1_yi, D("8.8161"), tol=D("0.01"))
add_check("E1_3pct采购成本让利对应税后约0.9517亿元", D(proc_margin_sens["3pct"]["aftertax_yi"]), D("0.9517"), tol=D("0.01"))

# ==============================================================================
# 输出 JSON 结果
# ==============================================================================
passed_cnt = sum(1 for c in checks if c["passed"])
failed_cnt = len(checks) - passed_cnt

out_data = {
    "meta": {
        "chapter": "第7章：国资治理、华阳集团关联交易与财务公司穿透",
        "generated_at": "2026-12-13",
        "precision": "decimal.Decimal(prec=40, ROUND_HALF_UP)",
        "anchor_date": "2026-12-07",
        "anchor_price_yuan": str(ANCHOR_PRICE),
        "latest_price_yuan": str(LATEST_PRICE),
        "total_shares": str(SHARES_POST_BONUS),
        "market_cap_yi": q4(MARKET_CAP_YI),
        "proforma_common_eq_yi": str(PROFORMA_COMMON_EQ_YI),
        "proforma_true_pb": q4(PROFORMA_TRUE_PB),
    },
    "module_A_parent_and_ownership": {
        "parent_holders_pct": {k: str(v) for k, v in parent_holders_pct.items()},
        "hy_group_shares_post": str(hy_group_shares_post),
        "hy_group_stake_pct": q4(hy_group_stake_pct),
        "pledged_shares": str(pledged_2023_to_26q3),
        "pledge_ratio_of_stake_pct": q2(pledge_ratio_stake),
        "pledge_ratio_of_total_pct": q2(pledge_ratio_total),
        "margin_collateral_shares": str(margin_collateral_shares),
        "egm25_3_parent_voted": str(egm25_3_parent_voted),
        "egm26_2_implied_minority": str(egm26_2_implied_minority),
        "parent_dar_2024_pct": q2(dar_parent_2024),
        "parent_dar_9m25_pct": q2(dar_parent_9m25),
        "parent_dar_2025_pct": q2(dar_parent_2025),
        "parent_2024_total_eq_yi": q2(total_eq_parent_2024_yi),
        "parent_2024_minority_eq_yi": q2(minority_eq_parent_2024_yi),
        "parent_ex_listco_2025_np_gap_yi": q2(ex_listco_np_gap_2025_yi),
        "parent_ex_listco_2024_attr_np_est_yi": q2(ex_listco_attr_np_2024_yi),
        "taihua_dar_2024_pct": q2(taihua_dar_2024),
        "taihua_dar_9m25_pct": q2(taihua_dar_9m25),
        "dividends_2021_2025_cum_yi": q4(cum_ord_div_21_25 / D("1e8")),
        "dividends_to_parent_2021_2025_cum_yi": q4(cum_parent_div_21_25 / D("1e8")),
        "dividends_by_year": [
            {
                "year": d["year"],
                "total_yi": q4(d["total_yuan"] / D("1e8")),
                "parent_yi": q4(d["parent_div_yuan"] / D("1e8")),
            }
            for d in ord_divs
        ],
    },
    "module_B_finance_company": {
        "series": [
            {
                "period": r["period"],
                "listco_dep_end_yi": q4(r["listco_dep_end"] / D("1e8")),
                "listco_cash_total_yi": q4(r["listco_cash_total"] / D("1e8")),
                "cash_share_pct": q2(r["cash_share_pct"]),
                "listco_loan_end_yi": q4(r["listco_loan_end"] / D("1e8")),
                "net_export_yi": q4(r["net_export_yuan"] / D("1e8")),
                "turnover_x": q2(r["turnover_x"]),
                "listco_dep_int_wan": q2(r["listco_dep_int"] / D("10000")),
                "listco_loan_int_wan": q2(r["listco_loan_int"] / D("10000")),
                "listco_fee_wan": q2(r["listco_fee"] / D("10000")),
                "implied_yield_ann_pct": q2(r["implied_yield_ann_pct"]),
                "fc_assets_yi": q2(r["fc_assets"] / D("1e8")),
                "fc_liab_yi": q2(r["fc_liab"] / D("1e8")),
                "fc_equity_yi": q2(r["fc_equity"] / D("1e8")),
                "fc_rev_yi": q2(r["fc_rev"] / D("1e8")),
                "fc_np_yi": q2(r["fc_np"] / D("1e8")),
                "fc_div_to_listco_wan": q2(r["fc_div_to_listco"] / D("10000")),
                "stake_pct": str(r["stake_pct"]),
            }
            for r in finco_series
        ],
        "cum_5_5yr_dep_int_yi": q4(cum_dep_int / D("1e8")),
        "cum_5_5yr_loan_int_and_fee_yi": q4(cum_loan_int_fee / D("1e8")),
        "finco_acq_6_9pct_yi": q4(finco_acq_cost_yuan / D("1e8")),
        "finco_acq_implied_100pct_yi": q4(finco_implied_100pct_yi),
        "finco_acq_pb_vs_24eq": q2(finco_acq_pb_vs_24eq),
        "finco_acq_pb_vs_25eq": q2(finco_acq_pb_vs_25eq),
        "fc_2023_listco_dep_share_pct": q2(fc_23_listco_dep_share_pct),
        "fc_2024_listco_dep_share_pct": q2(fc_24_listco_dep_share_pct),
        "fc_2023_non_listco_loans_yi": q2(fc_23_non_listco_loans_yi),
        "fc_2024_non_listco_loans_yi": q2(fc_24_non_listco_loans_yi),
        "ch5_spread_drag_annual_yi": str(ch5_spread_yi),
        "finco_drag_cap_8pct_yi": q2(finco_drag_cap_8pct_yi),
        "finco_drag_cap_10pct_yi": q2(finco_drag_cap_10pct_yi),
        "finco_drag_pct_mc_8pct": q2(finco_drag_pct_mc_8pct),
        "finco_drag_pct_mc_10pct": q2(finco_drag_pct_mc_10pct),
    },
    "module_C_rpt_and_working_capital": {
        "rpt_annual_flows": [
            {
                "year": r["year"],
                "pur_yi": q2(r["pur_wan"] / D("10000")),
                "sal_yi": q2(r["sal_wan"] / D("10000")),
                "net_pur_yi": q2(r["net_pur_wan"] / D("10000")),
                "pur_share_cost_pct": q2(r["pur_share_cost_pct"]) if r.get("pur_share_cost_pct") else None,
                "sal_share_rev_pct": q2(r["sal_share_rev_pct"]) if r.get("sal_share_rev_pct") else None,
            }
            for r in rpt_ann
        ],
        "wuzi_share_25_pct": q2(wuzi_share_25_pct),
        "hongxia_share_25_pct": q2(hongxia_share_25_pct),
        "rpt_ar_history": [
            {
                "period": r["period"],
                "gross_yi": q2(r["rpt_ar_gross_yuan"] / D("1e8")),
                "bad_debt_yi": q2(r["rpt_ar_bd_yuan"] / D("1e8")),
                "net_yi": q2(r["rpt_ar_net_yuan"] / D("1e8")),
                "cov_pct": q2(r["rpt_bd_cov_pct"]),
            }
            for r in rpt_ar_history
        ],
        "rpt_ar_share_gross_25_pct": q2(rpt_ar_share_gross_25),
        "rpt_ar_share_gross_26h1_pct": q2(rpt_ar_share_gross_26h1),
        "rpt_ar_share_bd_26h1_pct": q2(rpt_ar_share_bd_26h1),
        "net_rpt_wc_25_yi": q2(net_rpt_wc_25_yi),
        "net_rpt_wc_26h1_yi": q2(net_rpt_wc_26h1_yi),
        "tot_rec_net_26h1_yi": q2(tot_rec_net_26h1 / D("1e8")),
        "tot_pay_26h1_yi": q2(tot_pay_26h1 / D("1e8")),
        "lease_and_curr_26h1_yi": q2((wc_26h1["lease_liab"] + wc_26h1["curr_noncurr_liab"]) / D("1e8")),
        "div_payable_mi_26h1_yi": q2(wc_26h1["div_payable"] / D("1e8")),
    },
    "module_D_governance_and_dissent": {
        "exec_comp_wan": {k: str(v) for k, v in exec_comp_wan.items()},
        "comp_chg_25_vs_22_pct": q2(comp_chg_25_vs_22_pct),
        "attr_np_chg_25_vs_22_pct": q2(attr_np_chg_25_vs_22_pct),
        "minority_dissent": [
            {
                "meeting": i["meeting"],
                "item": i["item"],
                "against_pct": str(i["against"]),
                "abstain_pct": str(i["abstain"]),
                "total_dissent_pct": str(i["total_dissent"]),
            }
            for i in minority_dissent
        ],
    },
    "module_E_governance_sensitivity": {
        "rpt_ar_net_26h1_yi": q4(rpt_ar_net_26h1_yi),
        "risky_rpt_ar_net_26h1_yi": q2(risky_rpt_ar_net_yi),
        "rpt_ar_stress_yi": {k: q2(v) for k, v in rpt_ar_stress.items()},
        "proc_margin_sensitivity_on_42_30yi": proc_margin_sens,
    },
    "checks_summary": {
        "total": len(checks),
        "passed": passed_cnt,
        "failed": failed_cnt,
    },
    "checks": checks,
}

out_dir = os.path.dirname(os.path.abspath(__file__))
out_json = os.path.join(out_dir, "国资治理与财务公司复算数据_20261213.json")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(out_data, f, ensure_ascii=False, indent=2)

print(f"第7章复算完成：{passed_cnt}/{len(checks)} 通过，{failed_cnt} 失败")
for c in checks:
    status = "PASS" if c["passed"] else "FAIL"
    print(f"  [{status}] {c['name']}: lhs={c['lhs']}, rhs={c['rhs']}, diff={c['diff']}")

if failed_cnt > 0:
    raise SystemExit(1)
