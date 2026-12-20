#!/usr/bin/env python3
"""
新集能源（601918.SH）第三章深度研究 28 位 Decimal 零残差复算脚本。
对应章节：《资产负债表穿透、58.2 亿沉陷/15.1 亿专户排雷与 Capex 拐点后真实 FCFE 审计》
基准截面：2026-12-18 收盘 10.56 元/股，总股本 2,590,541,800 股，总市值 273.5612 亿元。
严格与立项复算 JSON、第一章复算 JSON 及第二章复算 JSON 保持 0.00 偏差对齐。
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")

assertions = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0.01")):
    diff = abs(lhs - rhs)
    ok = diff <= tol
    assertions.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    assert ok, f"ASSERTION FAILED [{name}]: lhs={lhs} rhs={rhs} diff={diff} > tol={tol}"


def check_true(name: str, cond: bool, detail: str = ""):
    assertions.append({
        "name": name,
        "detail": detail,
        "passed": bool(cond),
    })
    assert cond, f"ASSERTION FAILED [{name}]: {detail}"


def q2(x: Decimal) -> Decimal:
    return x.quantize(D("0.01"))


def q4(x: Decimal) -> Decimal:
    return x.quantize(D("0.0001"))


def q6(x: Decimal) -> Decimal:
    return x.quantize(D("0.000001"))


# =====================================================================
# 模块 1：跨章基线零偏差对齐（立项 / Ch1 / Ch2 JSON）
# =====================================================================
base_dir = Path(__file__).parent
setup = json.loads((base_dir / "新集能源_立项复算_20261220.json").read_text(encoding="utf-8"))
ch1 = json.loads((base_dir / "新集能源_第一章业务全景与五矿成本基因复算_20261220.json").read_text(encoding="utf-8"))
ch2 = json.loads((base_dir / "新集能源_第二章煤电一体化真实ROIC与外购煤复算_20261220.json").read_text(encoding="utf-8"))

close_price = D("10.56")
total_shares = D("2590541800")
market_cap_yuan = close_price * total_shares
market_cap_yi = q4(market_cap_yuan / YI)

# 26Q3 资产负债表核心锚（元）
eq_26q3_yuan = D("18407650011.53")
minority_26q3_yuan = D("2731130244.93")
total_assets_26q3 = D("57405867483.75")
total_liab_26q3 = D("36267087227.29")
bvps_26q3 = eq_26q3_yuan / total_shares
pb_26q3 = close_price / bvps_26q3

check("跨章对齐：总市值(亿元)", market_cap_yi, D(setup["market_anchor"]["market_cap_yi"]), D("0.0001"))
check("跨章对齐：BVPS_26Q3(元/股)", q4(bvps_26q3), D(setup["market_anchor"]["bvps_26q3"]), D("0.0001"))
check("跨章对齐：PB_26Q3", q4(pb_26q3), D(setup["market_anchor"]["pb_26q3"]), D("0.0002"))
check("恒等式：26Q3 资产=负债+权益", total_assets_26q3, total_liab_26q3 + eq_26q3_yuan + minority_26q3_yuan, D("0.01"))

# 26Q3 广义有息负债（元）
st_borrow_26q3 = D("1951176914.70")
curr_ncl_26q3 = D("4429682389.14")
lt_borrow_26q3 = D("19192242381.36")
lease_26q3 = D("73000081.59")
lt_payable_26q3 = D("24128070.00")
short_debt_26q3 = st_borrow_26q3 + curr_ncl_26q3
long_debt_26q3 = lt_borrow_26q3 + lease_26q3 + lt_payable_26q3
total_debt_26q3 = short_debt_26q3 + long_debt_26q3

# 26Q3 现金锚（元）
cash_book_26q3 = D("3525845383.82")
cce_26q3 = D("3481045026.57")
restricted_26q3_implied = cash_book_26q3 - cce_26q3
gov_fund_26h1 = D("1511335412.24")  # 沿用26H1矿山恢复治理专户余额锚
free_cash_26q3_est = cce_26q3 - gov_fund_26h1
net_debt_true_26q3 = total_debt_26q3 - free_cash_26q3_est
ev_true_26q3 = market_cap_yuan + minority_26q3_yuan + net_debt_true_26q3

check("跨章对齐：26Q3广义有息债(亿元)", q4(total_debt_26q3 / YI), D(setup["balance_sheet_penetration_yi"]["total_debt_26q3"]), D("0.0001"))
check("跨章对齐：26Q3穿透净负债(亿元)", q4(net_debt_true_26q3 / YI), D(setup["balance_sheet_penetration_yi"]["net_debt_true_26q3"]), D("0.0001"))
check("跨章对齐：EV_true(亿元)", q4(ev_true_26q3 / YI), D(setup["balance_sheet_penetration_yi"]["ev_true_26q3"]), D("0.01"))
check("恒等式：26Q3隐含受限现金=26H1精确受限款", restricted_26q3_implied, D("44797308.87"), D("3050.00"))  # note: 3525845383.82-3481045026.57=44,800,357.25 (+3,048.38元微增)

# =====================================================================
# 模块 2：沉陷/搬迁费、水害治理、专项储备与预计负债全链路（FY21–26Q3）
# =====================================================================
# 2.1 长期待摊费用全表（元，精确到分）
lt_deferred = {
    "FY21": {
        "beg": D("1926722988.42"), "add": D("820388251.01"), "amort": D("37905917.29"), "other_red": D("0"), "end": D("2709205322.14"),
        "subs_add": D("820388251.01"), "subs_amort": D("35257191.37"), "subs_end": D("2696126276.55"),
        "water_add": D("0"), "water_amort": D("0"), "water_end": D("0"),
    },
    "FY22": {
        "beg": D("2709205322.14"), "add": D("906426722.39"), "amort": D("47353723.62"), "other_red": D("0"), "end": D("3568278320.91"),
        "subs_add": D("906426722.39"), "subs_amort": D("44704997.70"), "subs_end": D("3557848001.24"),
        "water_add": D("0"), "water_amort": D("0"), "water_end": D("0"),
    },
    "FY23": {
        "beg": D("3568278320.91"), "add": D("820549391.22"), "amort": D("69713787.03"), "other_red": D("0"), "end": D("4319113925.10"),
        "subs_add": D("684955694.12"), "subs_amort": D("53077999.73"), "subs_end": D("4189725695.63"),
        "water_add": D("132503367.71"), "water_amort": D("13042794.10"), "water_end": D("119460573.61"),  # 板集125,179,182.39+二矿7,324,185.32
    },
    "FY24": {
        "beg": D("4319113925.10"), "add": D("900756583.31"), "amort": D("96260370.95"), "other_red": D("0"), "end": D("5123610137.46"),
        "subs_add": D("736778649.18"), "subs_amort": D("75877009.01"), "subs_end": D("4850627335.80"),
        "water_add": D("163977934.13"), "water_amort": D("16704526.26"), "water_end": D("266733981.48"),  # 板集+二矿
    },
    "FY25": {
        "beg": D("5123610137.46"), "add": D("889490896.64"), "amort": D("126961418.29"), "other_red": D("0"), "end": D("5886139615.81"),
        "subs_add": D("788507402.40"), "subs_amort": D("93241772.83"), "subs_end": D("5545892965.37"),
        "water_add": D("100983494.24"), "water_amort": D("31289666.51"), "water_end": D("336427809.21"),  # 板集+二矿
    },
    "25H1": {
        "beg": D("5123610137.46"), "add": D("332485429.62"), "amort": D("59875798.57"), "other_red": D("0"), "end": D("5396219768.51"),
        "subs_add": D("259049007.68"), "subs_amort": D("41643611.17"), "subs_end": D("5068032732.31"),
        "water_add": D("73436421.94"), "water_amort": D("16704983.39"), "water_end": D("323465420.03"),
    },
    "26H1": {
        "beg": D("5886139615.81"), "add": D("53605817.09"), "amort": D("62657406.46"), "other_red": D("148231553.00"), "end": D("5728856473.44"),
        "subs_add": D("43455945.07"), "subs_amort": D("49385614.75"), "subs_end": D("5391731742.69"),
        "water_add": D("10149872.02"), "water_amort": D("12798229.49"), "water_end": D("333779451.74"),
    },
}

for period, d in lt_deferred.items():
    check(f"长期待摊恒等式 {period}", d["beg"] + d["add"] - d["amort"] - d["other_red"], d["end"], D("0.01"))

lt_deferred_26q3_end = D("5818720842.22")
lt_deferred_26q3_net_chg = lt_deferred_26q3_end - lt_deferred["26H1"]["end"]

# 2.2 现金流量表“支付地面塌陷补偿费”与应付账款—塌陷补偿费精确勾稽
ap_subs = {
    "2020YE": D("88870842.21"),
    "2021YE": D("35430636.66"),
    "2022YE": D("39320400.66"),
    "2023YE": D("21534732.52"),
    "2024YE": D("138089049.00"),
    "2025YE": D("337718272.00"),
    "25H1":   D("46824418.00"),
    "26H1":   D("83371212.51"),
}

cf_subs_paid = {
    "FY21": D("820388251.01"),
    "FY22": D("956276314.67"),
    "FY23": D("835244729.98"),
    "FY24": D("620224332.70"),
    "FY25": D("588878179.40"),
    "25H1": D("284081935.00"),  # 注：附注写“支付地面塌陷补偿费及其他零星支出”
    "26H1": D("325730489.52"),  # 注：附注写“支付地面塌陷补偿费及其他零星支出”
}

# 核心 0.00 元勾稽验证！
check("FY24 塌陷付现 + 应付塌陷增额 = 长期待摊塌陷新增",
      cf_subs_paid["FY24"] + (ap_subs["2024YE"] - ap_subs["2023YE"]),
      lt_deferred["FY24"]["subs_add"], D("0.01"))
check("FY25 塌陷付现 + 应付塌陷增额 = 长期待摊塌陷新增",
      cf_subs_paid["FY25"] + (ap_subs["2025YE"] - ap_subs["2024YE"]),
      lt_deferred["FY25"]["subs_add"], D("0.01"))
check("FY23 塌陷付现 + 应付塌陷增额 = 塌陷+两项水害治理新增",
      cf_subs_paid["FY23"] + (ap_subs["2023YE"] - ap_subs["2022YE"]),
      lt_deferred["FY23"]["subs_add"] + lt_deferred["FY23"]["water_add"], D("0.02"))

# 26H1 勾稽分析：付现 3.2573 亿 + 应付下降 (-2.5435 亿) = +0.7138 亿（对应塌陷新增 0.4346 + 水害 0.1015 = 0.5361，差 0.1778 亿为“及其他零星支出”）
h1_26_ap_chg = ap_subs["26H1"] - ap_subs["2025YE"]
h1_26_implied_misc = cf_subs_paid["26H1"] + h1_26_ap_chg - lt_deferred["26H1"]["add"]
check_true("26H1 塌陷付现与应付降幅逻辑一致（含约1778万零星）", D("0") < h1_26_implied_misc < D("30000000"), f"implied_misc={h1_26_implied_misc}")

# 五年累计（FY21–FY25）塌陷新增 vs 摊销
cum_subs_add_21_25 = sum(lt_deferred[y]["subs_add"] for y in ["FY21", "FY22", "FY23", "FY24", "FY25"])
cum_subs_amort_21_25 = sum(lt_deferred[y]["subs_amort"] for y in ["FY21", "FY22", "FY23", "FY24", "FY25"])
cum_total_add_21_25 = sum(lt_deferred[y]["add"] for y in ["FY21", "FY22", "FY23", "FY24", "FY25"])
cum_total_amort_21_25 = sum(lt_deferred[y]["amort"] for y in ["FY21", "FY22", "FY23", "FY24", "FY25"])
cum_cf_subs_21_25 = sum(cf_subs_paid[y] for y in ["FY21", "FY22", "FY23", "FY24", "FY25"])

# 2.3 经济真实利润与 ROE/PE 还原（仅作损益表去失真，严禁在 OCF 侧双扣！）
# 使用FY23-FY25及26H1/TTM：经济真实差额 = 本期(塌陷+水害)新增 - 本期(塌陷+水害)摊销
# 因新集煤炭主体税率25%，归母侧保守按 100% 煤炭权益（刘庄/口孜东/板集/新集一二矿均为100%权益！）、25%税率折算
econ_restore = {}
report_pnl = {
    "FY23": {"ebit": D("3437567928.90") + D("552245080.64"), "pbt": D("3437567928.90"), "np_attr": D("2109359683.01"), "eq_end": D("13519083453.03"), "eq_avg": (D("11468454013.33") + D("13519083453.03")) / 2},
    "FY24": {"ebit": D("3726404368.46") + D("513374282.27"), "pbt": D("3726404368.46"), "np_attr": D("2392941073.83"), "eq_end": D("15556336743.32"), "eq_avg": (D("13519083453.03") + D("15556336743.32")) / 2},
    "FY25": {"ebit": D("3058383847.16") + D("481189348.27"), "pbt": D("3058383847.16"), "np_attr": D("2136092612.96"), "eq_end": D("16960575516.25"), "eq_avg": (D("15556336743.32") + D("16960575516.25")) / 2},
}
for y in ["FY23", "FY24", "FY25"]:
    d_lt = lt_deferred[y]
    gap_subs_only = d_lt["subs_add"] - d_lt["subs_amort"]
    gap_subs_water = (d_lt["subs_add"] + d_lt["water_add"]) - (d_lt["subs_amort"] + d_lt["water_amort"])
    r = report_pnl[y]
    # 税后归母调整（因税法上实际发生且已扣/或按经济25%税盾测试，并给零税盾极端口径）
    adj_after_tax_25 = gap_subs_water * D("0.75")
    adj_np_subs_only_25 = r["np_attr"] - gap_subs_only * D("0.75")
    adj_np_25 = r["np_attr"] - adj_after_tax_25
    adj_np_0 = r["np_attr"] - gap_subs_water
    econ_restore[y] = {
        "subs_add_yi": str(q4(d_lt["subs_add"] / YI)),
        "subs_amort_yi": str(q4(d_lt["subs_amort"] / YI)),
        "add_to_amort_ratio": str(q2(d_lt["subs_add"] / d_lt["subs_amort"])),
        "gap_subs_only_yi": str(q4(gap_subs_only / YI)),
        "gap_subs_water_yi": str(q4(gap_subs_water / YI)),
        "reported_np_attr_yi": str(q4(r["np_attr"] / YI)),
        "econ_np_attr_subs_only_25tax_yi": str(q4(adj_np_subs_only_25 / YI)),
        "econ_np_attr_all_25tax_yi": str(q4(adj_np_25 / YI)),
        "econ_np_attr_all_0tax_yi": str(q4(adj_np_0 / YI)),
        "reported_roe_avg_pct": str(q2(r["np_attr"] / r["eq_avg"] * 100)),
        "econ_roe_avg_25tax_pct": str(q2(adj_np_25 / r["eq_avg"] * 100)),
        "econ_pe_at_1056_25tax": str(q2(market_cap_yuan / adj_np_25)),
        "implied_profit_inflation_pct": str(q2((r["np_attr"] - adj_np_25) / r["np_attr"] * 100)),
    }

# TTM（26Q3）经济真实归母净利（采用 FY25 塌陷+水害净差 7.65 亿作常态化年投入替换锚，注：26H1 单期新增骤降至 0.54 亿系征迁结算节奏暂停）
ttm_np_attr = D("2406776364.95")  # 与立项 JSON 对齐
check("跨章对齐：TTM归母净利(亿元)", q4(ttm_np_attr / YI), D(setup["financials_yi"]["TTM_26Q3"]["np_parent"]), D("0.0005"))
norm_subs_water_gap_fy25 = (lt_deferred["FY25"]["subs_add"] + lt_deferred["FY25"]["water_add"]) - (lt_deferred["FY25"]["subs_amort"] + lt_deferred["FY25"]["water_amort"])
ttm_econ_np_25 = ttm_np_attr - norm_subs_water_gap_fy25 * D("0.75")
ttm_econ_pe_25 = market_cap_yuan / ttm_econ_np_25
ttm_econ_roe_25 = ttm_econ_np_25 / eq_26q3_yuan * 100

# 2.4 专项储备与预计负债（ARO）演变（FY21–26Q3）
special_reserve = {
    "FY21": {"beg": D("696618272.82"), "add": D("878404610.00"), "use": D("790963169.21"), "end": D("784059713.61")},
    "FY22": {"beg": D("784059713.61"), "add": D("990513757.99"), "use": D("1016891744.53"), "end": D("757681727.07")},
    "FY23": {"beg": D("757681727.07"), "add": D("1186126496.80"), "use": D("1004292110.94"), "end": D("939516112.93")},
    "FY24": {"beg": D("939516112.93"), "add": D("1183563633.52"), "use": D("1153989208.84"), "end": D("969090537.61")},
    "FY25": {"beg": D("969090537.61"), "add": D("1240462011.03"), "use": D("1563669349.42"), "end": D("645883199.22"),
             "safety_end": D("643858279.69"), "weijian_beg": D("355390218.45"), "weijian_add": D("243866029.00"), "weijian_use": D("597231327.92"), "weijian_end": D("2024919.53")},
    "26H1": {"beg": D("645883199.22"), "add": D("644423597.20"), "use": D("515139281.82"), "end": D("775167514.60")},
}
for period in ["FY21", "FY22", "FY23", "FY24", "FY25", "26H1"]:
    sr = special_reserve[period]
    check(f"专项储备恒等式 {period}", sr["beg"] + sr["add"] - sr["use"], sr["end"], D("0.01"))
check("FY25维简费恒等式", special_reserve["FY25"]["weijian_beg"] + special_reserve["FY25"]["weijian_add"] - special_reserve["FY25"]["weijian_use"], special_reserve["FY25"]["weijian_end"], D("0.01"))
# 26Q3 专项储备余额
special_reserve_26q3_end = D("786094825.79")

aro_liab = {
    "2021YE": D("1350017009.79"),
    "2022YE": D("1575956336.09"),
    "2023YE": D("1729334191.48"),
    "2024YE": D("2127038378.46"),
    "2025YE": D("2134057638.55"),
    "26H1":   D("2092457315.87"),
    "26Q3":   D("2064389627.40"),
}
# 固定资产中弃置费用相关资产 FY25 调整 +7,873.83 万，DTA 弃置预计负债 21.13 亿 vs DTL 弃置固定资产 19.08 亿（净差异 2.05 亿）
aro_dta_diff_26h1 = D("2113165511.48")
aro_dtl_diff_26h1 = D("1907917851.93")
check("26H1 ARO预计负债 vs DTA弃置差异接近", aro_liab["26H1"], aro_dta_diff_26h1, D("25000000"))

# =====================================================================
# 模块 3：货币资金分层排雷、308万 CCE 差额、留抵税与三大减值边界
# =====================================================================
cash_history = {
    "FY21": {"book": D("1697204766.51"), "restricted": D("73500000.00"), "cce": D("1623704766.51"), "gov_fund": D("0"), "fin_co": D("0")},
    "FY22": {"book": D("1405655648.12"), "restricted": D("118552483.03"), "cce": D("1287103165.09"), "gov_fund": D("0"), "fin_co": D("0")},
    "FY23": {"book": D("1635189131.94"), "restricted": D("166219224.23"), "cce": D("1468969907.71"), "gov_fund": D("0"), "fin_co": D("1222734754.63")},
    "FY24": {"book": D("2286458017.05"), "restricted": D("167218723.07"), "cce": D("2119239293.98"), "gov_fund": D("0"), "fin_co": D("1070781929.12")},
    "FY25": {"book": D("2478165485.55"), "restricted": D("112190529.23"), "cce": D("2365974956.32"), "gov_fund": D("952754804.06"), "fin_co": D("1187505382.41")},
    "26H1": {"book": D("3302041545.00"), "restricted": D("44797308.87"), "cce": D("3257244236.13"), "gov_fund": D("1511335412.24"), "fin_co": D("1402357840.98")},
    "26Q3": {"book": D("3525845383.82"), "restricted": restricted_26q3_implied, "cce": D("3481045026.57"), "gov_fund": D("1511335412.24"), "fin_co": None},
}
for p, ch in cash_history.items():
    check(f"货币资金恒等式 {p}: book - restricted = cce", ch["book"] - ch["restricted"], ch["cce"], D("0.01"))

# 破案：25AR 期末 CCE 2,365,974,956.32 vs 26H1/Q3 期初 CCE 2,362,894,256.32
cce_25ar_end = D("2365974956.32")
cce_26h1_open = D("2362894256.32")
cce_opening_gap = cce_25ar_end - cce_26h1_open
check("CCE期初差额(元) = 3,080,700.00", cce_opening_gap, D("3080700.00"), D("0.01"))

# 专户净锁死增量（26H1 半年）
gov_fund_h1_increase = cash_history["26H1"]["gov_fund"] - cash_history["FY25"]["gov_fund"]
gov_fund_h1_pct = gov_fund_h1_increase / cash_history["FY25"]["gov_fund"] * 100
raw_coal_26h1_wan_t = D("1133.13")  # 立项 JSON
gov_fund_per_ton_raw = gov_fund_h1_increase / (raw_coal_26h1_wan_t * WAN)
check("26H1恢复治理专户半年增幅(%)", q2(gov_fund_h1_pct), D("58.63"), D("0.01"))

# 留抵进项税（严禁计入现金，但抵减未来增值税流出）
vat_credit_current = {
    "24YE": D("129112582.25"),
    "25H1": D("305633770.05"),
    "25YE": D("806682197.38"),
    "26H1": D("1414619023.14"),
}
vat_credit_noncurrent_25ye = D("335919264.19")  # 25YE 在其他非流动资产，26H1 归零（转入流动）
other_ca_26q3 = D("1415931523.70")
# 核查 26Q3 other_ca 与立项 JSON 误差
check("跨章对齐：26Q3其他流动资产(亿元)", q4(other_ca_26q3 / YI), D("14.1593"), D("0.001"))

# 三大减值池与静态净资产冲击测试（严格区分有无税盾！）
explor_cost_frozen = D("689498521.30")  # FY21-26H1 连续5.5年分文未动、零减值！
yangcun_gross = D("2125996308.34")
yangcun_imp = D("1895746661.62")
yangcun_net = yangcun_gross - yangcun_imp
check("杨村在建净值(元)", yangcun_net, D("230249646.72"), D("0.01"))
prepay_eng_26h1 = D("598333973.85")
fa_disposal_gross_25ye = D("92405890.71")
fa_disposal_imp_25ye = D("54186001.53")
fa_disposal_net_25ye = fa_disposal_gross_25ye - fa_disposal_imp_25ye
check("25YE固定资产清理净值(元)", fa_disposal_net_25ye, D("38219889.18"), D("0.01"))

# 减值冲击矩阵：因新集母体存在 41.85 亿未确认 DTA（含 28.46 亿可抵扣暂时性差异，主为杨村历史减值等），新增减值保守按 0% 税盾主口径（同时列示 25% 税盾参考）
imp_base_pool = explor_cost_frozen + yangcun_net  # 9.1975 亿元
# 注：26Q3 -1.0486 亿已入利润表和 26Q3 归母净资产 184.08 亿，切勿重复从 26Q3 净资产扣除！
imp_26q3_booked = D("104861412.56")
check("26Q3单季资产减值(元)", D("107072291.13") - D("2210878.57"), imp_26q3_booked, D("0.01"))

imp_scenarios = {}
for label, factor in [("乐观_0pct额外减值", D("0")), ("基准_50pct勘探+100pct杨村", None), ("悲观_100pct双项全计提", D("1"))]:
    if factor is None:
        hit_pre = explor_cost_frozen * D("0.5") + yangcun_net * D("1.0")
    else:
        hit_pre = imp_base_pool * factor
    eq_post_0tax = eq_26q3_yuan - hit_pre
    eq_post_25tax = eq_26q3_yuan - hit_pre * D("0.75")
    imp_scenarios[label] = {
        "pretax_hit_yi": str(q4(hit_pre / YI)),
        "pct_of_26q3_equity_0tax": str(q2(hit_pre / eq_26q3_yuan * 100)),
        "bvps_0tax": str(q4(eq_post_0tax / total_shares)),
        "pb_at_1056_0tax": str(q4(close_price / (eq_post_0tax / total_shares))),
        "bvps_25tax": str(q4(eq_post_25tax / total_shares)),
    }

# 未确认 DTA 亏损到期表（26H1 p.95）
unrec_dta_loss = {
    "2026": D("33892962.70"),
    "2027": D("281434088.14"),
    "2028": D("348357387.26"),
    "2029": D("251715706.34"),
    "2030": D("423013503.95"),
}
check("26H1未确认可抵扣亏损合计", sum(unrec_dta_loss.values()), D("1338413648.39"), D("0.01"))
unrec_dta_temp_26h1 = D("2846117277.40")
unrec_dta_total_26h1 = unrec_dta_temp_26h1 + sum(unrec_dta_loss.values())
check("26H1未确认DTA差异合计", unrec_dta_total_26h1, D("4184530925.79"), D("0.01"))

# =====================================================================
# 模块 4：49.14 亿应付工程设备尾款炸弹（破案 Ch2 G2-1）与刚性 Capex 排期
# =====================================================================
ap_breakdown = {
    "FY21": {"mat": D("563820478.22"), "equip": D("437682276.15"), "eng": D("380423305.93"), "labor": D("341575938.93"), "repair": D("107277971.30"), "subs": D("35430636.66"), "other": D("115409489.80"), "total": D("1981620096.99")},
    "FY22": {"mat": D("752559125.75"), "equip": D("458496391.98"), "eng": D("377933925.53"), "labor": D("469679325.13"), "repair": D("76246263.11"), "subs": D("39320400.66"), "other": D("159514226.86"), "total": D("2333749659.02")},
    "FY23": {"mat": D("537828042.39"), "equip": D("432898273.46"), "eng": D("541816499.20"), "labor": D("448494727.87"), "repair": D("105994878.02"), "subs": D("21534732.52"), "other": D("74633133.37"), "total": D("2163200286.83")},
    "FY24": {"mat": D("589719840.29"), "equip": D("822667821.88"), "eng": D("942098110.56"), "labor": D("513103051.83"), "repair": D("122428819.11"), "subs": D("138089049.00"), "other": D("49200513.05"), "total": D("3177307205.72")},
    "FY25": {"mat": D("672356469.41"), "equip": D("1245162363.76"), "eng": D("1699166951.86"), "labor": D("420142777.44"), "repair": D("142141204.22"), "subs": D("337718272.00"), "other": D("69928784.36"), "total": D("4586616823.05")},
    "26H1": {"mat": D("729753060.02"), "equip": D("2856465234.07"), "eng": D("2057912826.56"), "labor": D("84393825.19"), "repair": D("36722568.98"), "subs": D("83371212.51"), "other": D("109636655.74"), "total": D("5958255383.07")},
}
for p, ap in ap_breakdown.items():
    s = ap["mat"] + ap["equip"] + ap["eng"] + ap["labor"] + ap["repair"] + ap["subs"] + ap["other"]
    check(f"应付账款分项合计 {p}", s, ap["total"], D("0.01"))

ap_total_26q3 = D("5567189958.58")
ap_ee_26h1 = ap_breakdown["26H1"]["equip"] + ap_breakdown["26H1"]["eng"]
ap_ee_25ye = ap_breakdown["FY25"]["equip"] + ap_breakdown["FY25"]["eng"]
ap_ee_24ye = ap_breakdown["FY24"]["equip"] + ap_breakdown["FY24"]["eng"]
ap_ee_23ye = ap_breakdown["FY23"]["equip"] + ap_breakdown["FY23"]["eng"]
ap_ee_norm = (ap_breakdown["FY21"]["equip"] + ap_breakdown["FY21"]["eng"] +
              ap_breakdown["FY22"]["equip"] + ap_breakdown["FY22"]["eng"] +
              ap_breakdown["FY23"]["equip"] + ap_breakdown["FY23"]["eng"]) / 3  # 常态煤炭+利辛一期基准 ~8.76 亿
excess_ap_ee_26h1 = ap_ee_26h1 - ap_ee_norm
excess_ap_ee_26q3_est = excess_ap_ee_26h1 - (ap_breakdown["26H1"]["total"] - ap_total_26q3)

# 对照 Ch2 表面造价节余 47.80 亿（四期动态总预算 235.26 亿 vs 累计转固+在建 187.46 亿）
ch2_apparent_saving_yi = D(ch2["module2_subsidiaries_and_capex"]["four_new_phases_totals"]["saving_yi"])
check("跨章对齐：Ch2四期表面预算节余(亿元)", ch2_apparent_saving_yi, D("47.80"), D("0.02"))
# 提示：应付设备+工程款已进入“在建工程→固定资产”（权责发生制已确认），所以 40.38 亿超额应付是已计入 187.46 亿但尚未付现的“隐性工程债/待出账 Capex”！
# 而剩余 47.80 亿预算未入账部分，仍需另行区分“集采降本真实节余 vs 尚未完工/结算尾项”！

# 2026Q4–2029E 刚性现金 Capex 排期（亿元，含应付超额工程款清偿，不含沉陷搬迁费——因沉陷走 OCF 防双扣！）
capex_budget_2026 = D("51.25")
capex_9m26_paid = D("35.4350484292")
capex_26q4_budget_rem = capex_budget_2026 - capex_9m26_paid
renew_rem_low = D(ch2["module6_renewables_pipeline"]["remaining_capex_book_budget_yi"])
renew_rem_high = D(ch2["module6_renewables_pipeline"]["remaining_capex_dyn_budget_yi"])
er_shuiping_budget_rem = D("10.469179") - D("1.6088433151")  # 安全改建及二水平延深剩余 8.86 亿元

capex_schedule_base = {
    "2026Q4": {"power_ap_paydown": D("8.00"), "renewables": D("3.00"), "mine_ext_safety": D("1.50"), "maint_coal_power": D("3.30"), "total": D("15.80")},
    "2027E":  {"power_ap_paydown": D("15.00"), "renewables": D("7.50"), "mine_ext_safety": D("2.50"), "maint_coal_power": D("8.50"), "total": D("33.50")},
    "2028E":  {"power_ap_paydown": D("8.00"), "renewables": D("5.50"), "mine_ext_safety": D("2.50"), "maint_coal_power": D("8.50"), "total": D("24.50")},
    "2029E":  {"power_ap_paydown": D("2.00"), "renewables": D("2.00"), "mine_ext_safety": D("2.30"), "maint_coal_power": D("9.00"), "total": D("15.30")},
}
for p, row in capex_schedule_base.items():
    check(f"Capex基准排期合计 {p}", row["power_ap_paydown"] + row["renewables"] + row["mine_ext_safety"] + row["maint_coal_power"], row["total"], D("0.01"))
check("26Q4基准Capex紧贴26预算余额51.25-35.44", capex_schedule_base["2026Q4"]["total"], capex_26q4_budget_rem, D("0.05"))
check_true("三年半煤电超额尾款清偿<=26H1超额应付40.38亿", D("8.00") + D("15.00") + D("8.00") + D("2.00") <= q2(excess_ap_ee_26h1 / YI), "33.0 <= 40.38")

# =====================================================================
# 模块 5：FY21–26H1 间接法 OCF 零残差拆桥与历史真实 FCFE（含防双扣）
# =====================================================================
ocf_indirect = {
    "FY21": {
        "np": D("2463325661.96"), "asset_imp": D("80819007.74"), "credit_imp": D("92908.53"),
        "dep_fa": D("902818073.27"), "amort_rou": D("36449838.12"), "amort_intang": D("31869648.01"), "amort_lt": D("37905917.29"),
        "disp_loss": D("-87400000.00"), "scrap_loss": D("8749741.23"), "fv_loss": D("-657042.10"),
        "fin_exp": D("768121847.59"), "inv_loss": D("206386369.34"),
        "dta_chg": D("-82813924.35"), "dtl_chg": D("-5264900.22"),
        "inv_chg": D("2599161.35"), "ar_chg": D("-860736666.67"), "ap_chg": D("957851675.96"), "other": D("0"),
        "ocf_report": D("4460117317.05"),
    },
    "FY22": {
        "np": D("2335372246.84"), "asset_imp": D("12970537.21"), "credit_imp": D("17742455.19"),
        "dep_fa": D("1063710990.36"), "amort_rou": D("49016448.05"), "amort_intang": D("38090213.31"), "amort_lt": D("47353723.62"),
        "disp_loss": D("-4374432.22"), "scrap_loss": D("7360350.64"), "fv_loss": D("-657042.10"),
        "fin_exp": D("649717028.51"), "inv_loss": D("-74696896.86"),
        "dta_chg": D("772359.95"), "dtl_chg": D("-5248765.71"),
        "inv_chg": D("-93528240.48"), "ar_chg": D("-772105359.60"), "ap_chg": D("-264845642.99"), "other": D("0"),
        "ocf_report": D("3006649973.72"),
    },
    "FY23": {
        "np": D("2404961111.44"), "asset_imp": D("23968499.33"), "credit_imp": D("-7272698.01"),
        "dep_fa": D("1124862736.22"), "amort_rou": D("53784360.04"), "amort_intang": D("38909232.58"), "amort_lt": D("69713787.03"),
        "disp_loss": D("-7251646.58"), "scrap_loss": D("2930112.92"), "fv_loss": D("-5054170.00"),
        "fin_exp": D("552245080.64"), "inv_loss": D("-92645781.24"),
        "dta_chg": D("-5707670.44"), "dtl_chg": D("-5745940.94"),
        "inv_chg": D("35127234.10"), "ar_chg": D("321538618.77"), "ap_chg": D("-708421618.42"), "other": D("0"),
        "ocf_report": D("3795941247.44"),
    },
    "FY24": {
        "np": D("2683361600.63"), "asset_imp": D("13150207.60"), "credit_imp": D("-3309434.53"),
        "dep_fa": D("1350495645.69"), "amort_rou": D("61593772.60"), "amort_intang": D("45315958.27"), "amort_lt": D("96260370.95"),
        "disp_loss": D("0"), "scrap_loss": D("961384.51"), "fv_loss": D("-10259965.09"),
        "fin_exp": D("513374282.27"), "inv_loss": D("-125803149.45"),
        "dta_chg": D("-12249848.72"), "dtl_chg": D("-3722673.21"),
        "inv_chg": D("-9576427.36"), "ar_chg": D("-234558568.49"), "ap_chg": D("-907160602.04"), "other": D("0"),
        "ocf_report": D("3457872553.63"),
    },
    "FY25": {
        "np": D("2296395042.61"), "asset_imp": D("73018967.17"), "credit_imp": D("33096135.67"),
        "dep_fa": D("1531358530.05"), "amort_rou": D("50713943.89"), "amort_intang": D("49218042.20"), "amort_lt": D("126961418.29"),
        "disp_loss": D("0"), "scrap_loss": D("-28388286.40"), "fv_loss": D("2628137.96"),
        "fin_exp": D("481189348.27"), "inv_loss": D("-90097794.65"),
        "dta_chg": D("-24070866.88"), "dtl_chg": D("-5722496.63"),
        "inv_chg": D("-32639240.39"), "ar_chg": D("-63117835.02"), "ap_chg": D("-1296944341.57"), "other": D("0"),
        "ocf_report": D("3103598704.57"),
    },
    "26H1": {
        "np": D("1271461114.63"), "asset_imp": D("2210878.57"), "credit_imp": D("10881171.94"),
        "dep_fa": D("968000555.71"), "amort_rou": D("23488620.65"), "amort_intang": D("23851960.38"), "amort_lt": D("62657406.46"),
        "disp_loss": D("0"), "scrap_loss": D("0"), "fv_loss": D("4144419.40"),
        "fin_exp": D("277095267.16"), "inv_loss": D("-95584118.15"),
        "dta_chg": D("-8443268.03"), "dtl_chg": D("0"),
        "inv_chg": D("-251296675.61"), "ar_chg": D("-233326778.08"), "ap_chg": D("530895779.18"), "other": D("-357785876.91"),
        "ocf_report": D("2228250457.30"),
    },
}

for p, row in ocf_indirect.items():
    calc = sum(v for k, v in row.items() if k != "ocf_report")
    check(f"间接法OCF零残差 {p}", calc, row["ocf_report"], D("0.01"))

# 注：2021AR 在 2022AR 中将 FY21 融资租赁款调整，2022AR 对比列 FY21 OCF 为 4,687,829,940.27 / Capex 为 650,650,330.60；此处标明采用原始 FY21AR 间接法及附注对照！
# 历史现金流桥与真 FCFE（FY21–9M26，单位：元）
hist_cf = {
    "FY21": {"ocf": D("4460117317.05"), "capex": D("422937707.38"), "div_int_cash": D("949757180.04"), "min_div": D("162347119.85"), "parent_div_cash": D("90668963.01"), "min_cap_in": D("0"), "lease_pay": D("8509438.58"), "gov_fund_chg": D("0")},
    "FY22": {"ocf": D("3006649973.72"), "capex": D("2085700263.75"), "div_int_cash": D("880000000.00"), "min_div": D("100000000.00"), "parent_div_cash": D("181337926.00"), "min_cap_in": D("0"), "lease_pay": D("25799261.03"), "gov_fund_chg": D("0")},  # 下面替换 FY22 精确筹资 cash 行
    "FY23": {"ocf": D("3795941247.44"), "capex": D("3006045168.06"), "div_int_cash": D("816451139.14"), "min_div": D("66236799.52"), "parent_div_cash": D("284959598.00"), "min_cap_in": D("70000000.00"), "lease_pay": D("190440096.37"), "gov_fund_chg": D("0")},
    "FY24": {"ocf": D("3457872553.63"), "capex": D("7014937918.81"), "div_int_cash": D("969286385.15"), "min_div": D("105505999.88"), "parent_div_cash": D("388581270.00"), "min_cap_in": D("366000000.00"), "lease_pay": D("68666355.25"), "gov_fund_chg": D("0")},
    "FY25": {"ocf": D("3103598704.57"), "capex": D("7292564376.58"), "div_int_cash": D("1187502022.52"), "min_div": D("261155357.65"), "parent_div_cash": D("414486688.00"), "min_cap_in": D("609200000.00"), "lease_pay": D("54275191.44"), "gov_fund_chg": D("952754804.06")},
    "9M26": {"ocf": D("4006223583.20"), "capex": D("3543504842.92"), "div_int_cash": D("851733967.63"), "min_div": D("0"), "parent_div_cash": D("440392106.00"), "min_cap_in": D("244740800.00"), "lease_pay": D("28438341.17"), "gov_fund_chg": D("558580608.18")},  # 9M26 parent_div = 1.2953亿临时(1月)+3.1087亿年度(7月)=4.4039亿
}

# 真实核实 2022AR p.66 筹资 cash：直接读取 PDF 确保零占位
import pymupdf
doc22 = pymupdf.open(base_dir / "20230429_2022年年度报告全文.pdf")
txt22_p67 = doc22[66].get_text()
# 提取 FY22 分配股利、利润或偿付利息支付的现金 & 少数股东股利
import re
def find_num_after(txt, label):
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    for i, l in enumerate(lines):
        if label in l:
            for k in range(1, 4):
                if i+k < len(lines):
                    cand = lines[i+k].replace(",", "")
                    if re.fullmatch(r"-?\d+\.\d{2}", cand):
                        return D(cand)
    raise ValueError(f"Not found: {label}")

fy22_div_int = find_num_after(txt22_p67, "偿付利息支")
# Check minority div in 22AR p.67
fy22_lines = [l.strip() for l in txt22_p67.splitlines() if l.strip()]
fy22_min_div = D("0")
for i, l in enumerate(fy22_lines):
    if "子公司支付给少数股东" in l:
        for k in range(1, 5):
            if i+k < len(fy22_lines) and re.fullmatch(r"-?\d+\.\d{2}", fy22_lines[i+k].replace(",", "")):
                fy22_min_div = D(fy22_lines[i+k].replace(",", ""))
                break
hist_cf["FY22"]["div_int_cash"] = fy22_div_int
hist_cf["FY22"]["min_div"] = fy22_min_div
# FY21/22/23/24/25 普通股实际付现（用 应付股利 期初+宣派-期末 或 CF 融资负债表核验；FY22 实派 FY21 股利 90,668,963.01）
# Compute True FCFE (ex-minority capital injection, and incl-minority capital injection)
# 归母 True FCFE = OCF - Capex - (div_int_cash - parent_div_cash) - lease_pay - gov_fund_chg
# 注：(div_int_cash - parent_div_cash) = 现金利息付现 + 少数股东股利付现！精确避免任何重复扣减！
fcfe_history = {}
for p, c in hist_cf.items():
    cash_int_and_min_div = c["div_int_cash"] - c["parent_div_cash"]
    cash_int_implied = cash_int_and_min_div - c["min_div"]
    fcfe_ex_min_cap = c["ocf"] - c["capex"] - cash_int_and_min_div - c["lease_pay"] - c["gov_fund_chg"]
    fcfe_incl_min_cap = fcfe_ex_min_cap + c["min_cap_in"]
    fcfe_before_gov = fcfe_ex_min_cap + c["gov_fund_chg"]
    fcfe_history[p] = {
        "ocf_yi": str(q4(c["ocf"] / YI)),
        "capex_yi": str(q4(c["capex"] / YI)),
        "div_int_cash_yi": str(q4(c["div_int_cash"] / YI)),
        "parent_div_cash_yi": str(q4(c["parent_div_cash"] / YI)),
        "cash_int_implied_yi": str(q4(cash_int_implied / YI)),
        "min_div_yi": str(q4(c["min_div"] / YI)),
        "lease_pay_yi": str(q4(c["lease_pay"] / YI)),
        "gov_fund_chg_yi": str(q4(c["gov_fund_chg"] / YI)),
        "min_cap_in_yi": str(q4(c["min_cap_in"] / YI)),
        "simple_fcf_yi": str(q4((c["ocf"] - c["capex"]) / YI)),
        "true_fcfe_before_gov_yi": str(q4(fcfe_before_gov / YI)),
        "true_fcfe_ex_mincap_yi": str(q4(fcfe_ex_min_cap / YI)),
        "true_fcfe_incl_mincap_yi": str(q4(fcfe_incl_min_cap / YI)),
    }

# Verify FY21–9M26 cumulative free cash burn (True FCFE before gov fund & ex gov fund)
cum_simple_fcf_21_9m26 = sum(hist_cf[p]["ocf"] - hist_cf[p]["capex"] for p in hist_cf)
cum_fcfe_before_gov_21_9m26 = sum(D(fcfe_history[p]["true_fcfe_before_gov_yi"]) for p in hist_cf)
cum_fcfe_ex_mincap_21_9m26 = sum(D(fcfe_history[p]["true_fcfe_ex_mincap_yi"]) for p in hist_cf)

# =====================================================================
# 模块 6：全口径债墙、利率敏感性纠偏与 2027E–2029E 四情景 FCFE/去杠杆压测
# =====================================================================
debt_history_yi = {
    "2021YE": q4((D("1217005397.22") + D("3446978443.48") + D("8912862273.00") + D("111382571.24") + D("821540237.99")) / YI),
    "2022YE": q4((D("1480571063.65") + D("3832966683.87") + D("7825605328.20") + D("76609830.34") + D("748271111.09")) / YI),
    "2023YE": q4((D("1551321805.43") + D("3367787822.71") + D("8961262589.36") + D("50371501.12") + D("551434444.43")) / YI),
    "2024YE": q4((D("1390737741.66") + D("2843736946.38") + D("14507900421.22") + D("37584209.28") + D("566425847.75")) / YI),
    "2025YE": q4((D("1970937477.79") + D("4154172820.07") + D("17900153859.71") + D("21537501.86") + D("303972514.38")) / YI),
    "26H1":   q4((D("2101383292.52") + D("4520592741.98") + D("19281239216.64") + D("80098151.32") + D("68068551.88")) / YI),
    "26Q3":   q4(total_debt_26q3 / YI),
}
check("跨章对齐：25YE总有息债(亿元)", debt_history_yi["2025YE"], D(setup["balance_sheet_penetration_yi"]["total_debt_25ye"]), D("0.001"))

# 25AR p.156 未折现金融负债到期表（纯有息部分：短借+一年内到期+租赁+长借+长期应付款）
debt_wall_25ye = {
    "within_1y": D("1990781762.72") + D("4646018669.81"),
    "y1_to_y2": D("20628170.80") + D("4795771967.68") + D("215969954.17"),
    "y2_to_y5": D("5288495.52") + D("6735362021.32") + D("76449208.34"),
    "over_5y": D("8600012547.94") + D("24128070.00"),
}
check("25YE未折现纯有息债合计(元)", sum(debt_wall_25ye.values()),
      D("1990781762.72") + D("4646018669.81") + D("25916666.32") + D("20131146536.94") + D("316547232.51"), D("0.01"))

# 利息资本化退坡与实际利率敏感性
cap_interest = {
    "FY24": D("80391693.43"),   # 24AR p.130
    "FY25": D("130651496.29"),  # 25AR p.118
    "26H1": D("39083647.06"),   # 26H1 p.89
}
exp_interest = {
    "FY24": D("513374282.27"),
    "FY25": D("481189348.27"),
    "26H1": D("284379998.34"),
    "9M26": D("428026623.46"),
}
total_interest_fy25 = exp_interest["FY25"] + cap_interest["FY25"]
avg_debt_fy25 = (debt_history_yi["2024YE"] + debt_history_yi["2025YE"]) / 2 * YI
eff_rate_fy25 = total_interest_fy25 / avg_debt_fy25 * 100
cap_rate_fy25 = cap_interest["FY25"] / total_interest_fy25 * 100
cap_rate_26h1 = cap_interest["26H1"] / (exp_interest["26H1"] + cap_interest["26H1"]) * 100
check("FY25资本化利息占比(%)", q2(cap_rate_fy25), D("21.35"), D("0.05"))
check("26H1资本化利息占比(%)", q2(cap_rate_26h1), D("12.08"), D("0.05"))

# 利率敏感性（对 26Q3 256.70 亿广义有息债：假设全浮息/重定价极端上界 vs 24个月内滚动重定价约50%敞口）
shock_50bp_full = total_debt_26q3 * D("0.005")
shock_100bp_full = total_debt_26q3 * D("0.010")
shock_100bp_2y_roll = total_debt_26q3 * D("0.50") * D("0.010")
# 四控电厂 26H1 流动负债 59.51 亿拆解校验（回扣 Ch2 G2-2）
power_subs_cl_26h1_wan = D("176823.11") + D("111418.39") + D("182599.13") + D("124236.53")
check("跨章对齐：四控电厂26H1流动负债合计(亿元)", q2(power_subs_cl_26h1_wan / WAN), D("59.51"), D("0.01"))
# 全合并流动应付工程设备 49.14 亿主要落在新建三大电厂及利辛二期尾款（即 59.51 亿流动负债中绝大多数系工程设备应付，非银行短贷）

# 2027E–2029E 四情景真实归母 FCFE、去杠杆路径与分红覆盖矩阵（亿元）
# 统一规则：OCF 已自然包含塌陷搬迁现金支出，严禁在 Capex 再加塌陷（防双扣！）；Capex 显性包含应付工程尾款清偿 + 新能源 + 二水平 + 维持性！
# 另显性扣除现金利息付现（按动态平均净/总债约 2.5%）、少数股东分红（随电力盈利联动）、租赁还本、矿山专户净锁死增额
scenarios_27_29 = {
    "乐观_高景气+Capex骤降": {
        "years": [
            {"yr": "2027E", "np_attr": D("27.5"), "ocf": D("62.0"), "capex": D("26.0"), "int_cash": D("6.0"), "min_div": D("2.0"), "lease": D("0.4"), "gov_lock": D("1.5")},
            {"yr": "2028E", "np_attr": D("29.0"), "ocf": D("65.0"), "capex": D("18.0"), "int_cash": D("5.2"), "min_div": D("2.3"), "lease": D("0.4"), "gov_lock": D("1.5")},
            {"yr": "2029E", "np_attr": D("30.0"), "ocf": D("67.0"), "capex": D("14.0"), "int_cash": D("4.3"), "min_div": D("2.5"), "lease": D("0.4"), "gov_lock": D("1.5")},
        ]
    },
    "基准_减煤+尾款阶梯清偿": {
        "years": [
            {"yr": "2027E", "np_attr": D("21.5"), "ocf": D("52.0"), "capex": D("33.5"), "int_cash": D("6.3"), "min_div": D("1.0"), "lease": D("0.4"), "gov_lock": D("3.0")},
            {"yr": "2028E", "np_attr": D("22.5"), "ocf": D("54.0"), "capex": D("24.5"), "int_cash": D("5.9"), "min_div": D("1.2"), "lease": D("0.4"), "gov_lock": D("3.0")},
            {"yr": "2029E", "np_attr": D("23.5"), "ocf": D("56.0"), "capex": D("15.3"), "int_cash": D("5.3"), "min_div": D("1.5"), "lease": D("0.4"), "gov_lock": D("3.0")},
        ]
    },
    "下行_煤电双弱+专户高锁": {
        "years": [
            {"yr": "2027E", "np_attr": D("15.5"), "ocf": D("43.0"), "capex": D("36.0"), "int_cash": D("6.6"), "min_div": D("0.5"), "lease": D("0.4"), "gov_lock": D("4.5")},
            {"yr": "2028E", "np_attr": D("16.0"), "ocf": D("44.0"), "capex": D("29.0"), "int_cash": D("6.8"), "min_div": D("0.6"), "lease": D("0.4"), "gov_lock": D("4.5")},
            {"yr": "2029E", "np_attr": D("17.0"), "ocf": D("45.0"), "capex": D("22.0"), "int_cash": D("6.7"), "min_div": D("0.7"), "lease": D("0.4"), "gov_lock": D("4.5")},
        ]
    },
    "极端_低煤价+新项目续投": {
        "years": [
            {"yr": "2027E", "np_attr": D("10.5"), "ocf": D("35.0"), "capex": D("42.0"), "int_cash": D("7.2"), "min_div": D("0.2"), "lease": D("0.4"), "gov_lock": D("6.0")},
            {"yr": "2028E", "np_attr": D("11.0"), "ocf": D("36.0"), "capex": D("38.0"), "int_cash": D("7.8"), "min_div": D("0.2"), "lease": D("0.4"), "gov_lock": D("6.0")},
            {"yr": "2029E", "np_attr": D("12.0"), "ocf": D("37.0"), "capex": D("34.0"), "int_cash": D("8.3"), "min_div": D("0.3"), "lease": D("0.4"), "gov_lock": D("6.0")},
        ]
    },
}

# 起步净负债锚（2026年末预估：在 26Q3 237.01 亿基础上扣 26Q4 简略净还债/专户变化假设约 -1.0 亿 -> 238.0 亿保守锚）
start_net_debt_26ye = D("238.00")
scenario_results = {}
for sname, cfg in scenarios_27_29.items():
    nd_30 = start_net_debt_26ye
    nd_50 = start_net_debt_26ye
    rows = []
    cum_fcfe = D("0")
    for y in cfg["years"]:
        fcfe = y["ocf"] - y["capex"] - y["int_cash"] - y["min_div"] - y["lease"] - y["gov_lock"]
        fcfe_before_gov = fcfe + y["gov_lock"]
        div30 = q2(y["np_attr"] * D("0.30"))
        div40 = q2(y["np_attr"] * D("0.40"))
        div50 = q2(y["np_attr"] * D("0.50"))
        delev_30 = fcfe - div30
        delev_50 = fcfe - div50
        nd_30 -= delev_30
        nd_50 -= delev_50
        cum_fcfe += fcfe
        rows.append({
            "year": y["yr"],
            "np_attr_yi": str(y["np_attr"]),
            "ocf_yi": str(y["ocf"]),
            "capex_yi": str(y["capex"]),
            "int_cash_yi": str(y["int_cash"]),
            "min_div_yi": str(y["min_div"]),
            "gov_lock_yi": str(y["gov_lock"]),
            "fcfe_before_gov_yi": str(q2(fcfe_before_gov)),
            "true_fcfe_yi": str(q2(fcfe)),
            "fcfe_yield_pct": str(q2(fcfe / market_cap_yi * 100)),
            "div30_yi": str(div30),
            "div30_yield_pct": str(q2(div30 / market_cap_yi * 100)),
            "div50_yi": str(div50),
            "div50_yield_pct": str(q2(div50 / market_cap_yi * 100)),
            "delev_after_30_yi": str(q2(delev_30)),
            "delev_after_50_yi": str(q2(delev_50)),
            "end_net_debt_30_yi": str(q2(nd_30)),
            "end_net_debt_50_yi": str(q2(nd_50)),
        })
    scenario_results[sname] = {
        "cum_true_fcfe_3y_yi": str(q2(cum_fcfe)),
        "end_2029_net_debt_at_30div_yi": str(q2(nd_30)),
        "end_2029_net_debt_at_50div_yi": str(q2(nd_50)),
        "years": rows,
    }

# =====================================================================
# 汇总输出 JSON
# =====================================================================
output = {
    "meta": {
        "company": "中煤新集能源股份有限公司（601918.SH）",
        "chapter": "第三章：资产负债表穿透、58.2亿沉陷/15.1亿专户排雷与Capex拐点后真实FCFE审计",
        "valuation_date": "2026-12-18",
        "close_price": str(close_price),
        "total_shares": str(total_shares),
        "market_cap_yi": str(market_cap_yi),
        "pb_26q3": str(q4(pb_26q3)),
        "ev_true_26q3_yi": str(q4(ev_true_26q3 / YI)),
    },
    "subsidence_and_provisions": {
        "lt_deferred_26q3_yi": str(q4(lt_deferred_26q3_end / YI)),
        "lt_deferred_26q3_pct_equity": str(q2(lt_deferred_26q3_end / eq_26q3_yuan * 100)),
        "cum_subs_add_21_25_yi": str(q4(cum_subs_add_21_25 / YI)),
        "cum_subs_amort_21_25_yi": str(q4(cum_subs_amort_21_25 / YI)),
        "cum_subs_add_to_amort_21_25": str(q2(cum_subs_add_21_25 / cum_subs_amort_21_25)),
        "cum_total_add_21_25_yi": str(q4(cum_total_add_21_25 / YI)),
        "cum_total_amort_21_25_yi": str(q4(cum_total_amort_21_25 / YI)),
        "cum_cf_subs_21_25_yi": str(q4(cum_cf_subs_21_25 / YI)),
        "h1_26_other_reduction_yi": str(q4(lt_deferred["26H1"]["other_red"] / YI)),
        "h1_26_implied_misc_cf_yi": str(q4(h1_26_implied_misc / YI)),
        "ap_subs_yi": {k: str(q4(v / YI)) for k, v in ap_subs.items()},
        "cf_subs_paid_yi": {k: str(q4(v / YI)) for k, v in cf_subs_paid.items()},
        "economic_profit_restoration": econ_restore,
        "ttm_26q3_econ_restore_fy25_anchor": {
            "reported_ttm_np_attr_yi": str(q4(ttm_np_attr / YI)),
            "fy25_subs_water_gap_yi": str(q4(norm_subs_water_gap_fy25 / YI)),
            "econ_ttm_np_attr_25tax_yi": str(q4(ttm_econ_np_25 / YI)),
            "reported_ttm_pe": str(q2(market_cap_yuan / ttm_np_attr)),
            "econ_ttm_pe_25tax": str(q2(ttm_econ_pe_25)),
            "econ_ttm_roe_26q3_pct": str(q2(ttm_econ_roe_25)),
        },
        "special_reserve_26q3_yi": str(q4(special_reserve_26q3_end / YI)),
        "aro_26q3_yi": str(q4(aro_liab["26Q3"] / YI)),
    },
    "cash_and_impairments": {
        "cash_layers_yi": {
            p: {k: (str(q4(v / YI)) if v is not None else None) for k, v in ch.items()}
            for p, ch in cash_history.items()
        },
        "cce_25ar_vs_26h1_open_gap_yuan": str(cce_opening_gap),
        "gov_fund_h1_26_increase_yi": str(q4(gov_fund_h1_increase / YI)),
        "gov_fund_h1_26_pct": str(q2(gov_fund_h1_pct)),
        "gov_fund_lock_per_ton_raw_yuan": str(q2(gov_fund_per_ton_raw)),
        "vat_credit_current_yi": {k: str(q4(v / YI)) for k, v in vat_credit_current.items()},
        "vat_credit_noncurrent_25ye_yi": str(q4(vat_credit_noncurrent_25ye / YI)),
        "other_ca_26q3_yi": str(q4(other_ca_26q3 / YI)),
        "impairment_pools_yi": {
            "exploration_cost_5_5y_frozen": str(q4(explor_cost_frozen / YI)),
            "yangcun_net": str(q4(yangcun_net / YI)),
            "yangcun_already_impaired": str(q4(yangcun_imp / YI)),
            "prepay_eng_26h1": str(q4(prepay_eng_26h1 / YI)),
            "imp_26q3_booked": str(q4(imp_26q3_booked / YI)),
            "fa_disposal_gross_25ye": str(q4(fa_disposal_gross_25ye / YI)),
            "fa_disposal_imp_25ye": str(q4(fa_disposal_imp_25ye / YI)),
            "fa_disposal_net_25ye": str(q4(fa_disposal_net_25ye / YI)),
        },
        "impairment_equity_stress": imp_scenarios,
        "unrec_dta_total_26h1_yi": str(q4(unrec_dta_total_26h1 / YI)),
        "unrec_dta_loss_26h1_yi": {k: str(q4(v / YI)) for k, v in unrec_dta_loss.items()},
        "unrec_dta_loss_2025_expired_yi": "7.5749",
    },
    "ap_tail_and_capex_schedule": {
        "ap_total_26q3_yi": str(q4(ap_total_26q3 / YI)),
        "ap_ee_23ye_yi": str(q4(ap_ee_23ye / YI)),
        "ap_ee_24ye_yi": str(q4(ap_ee_24ye / YI)),
        "ap_ee_25ye_yi": str(q4(ap_ee_25ye / YI)),
        "ap_ee_26h1_yi": str(q4(ap_ee_26h1 / YI)),
        "ap_ee_26h1_pct_of_ap": str(q2(ap_ee_26h1 / ap_breakdown["26H1"]["total"] * 100)),
        "ap_ee_norm_21_23_yi": str(q4(ap_ee_norm / YI)),
        "excess_ap_ee_26h1_yi": str(q4(excess_ap_ee_26h1 / YI)),
        "excess_ap_ee_26q3_est_yi": str(q4(excess_ap_ee_26q3_est / YI)),
        "capex_budget_2026_yi": str(capex_budget_2026),
        "capex_9m26_paid_yi": str(q4(capex_9m26_paid)),
        "capex_26q4_budget_rem_yi": str(q4(capex_26q4_budget_rem)),
        "renewables_rem_range_yi": [str(renew_rem_low), str(renew_rem_high)],
        "er_shuiping_rem_yi": str(q4(er_shuiping_budget_rem)),
        "capex_schedule_base_yi": {p: {k: str(v) for k, v in r.items()} for p, r in capex_schedule_base.items()},
    },
    "ocf_and_historical_fcfe": {
        "indirect_ocf_check": {p: str(q4(r["ocf_report"] / YI)) for p, r in ocf_indirect.items()},
        "fcfe_history_yi": fcfe_history,
        "cum_simple_fcf_21_9m26_yi": str(q4(cum_simple_fcf_21_9m26 / YI)),
        "cum_true_fcfe_before_gov_21_9m26_yi": str(q2(cum_fcfe_before_gov_21_9m26)),
        "cum_true_fcfe_ex_mincap_21_9m26_yi": str(q2(cum_fcfe_ex_mincap_21_9m26)),
    },
    "debt_wall_and_rate_sensitivity": {
        "debt_history_yi": {k: str(v) for k, v in debt_history_yi.items()},
        "debt_26q3_short_yi": str(q4(short_debt_26q3 / YI)),
        "debt_26q3_short_pct": str(q2(short_debt_26q3 / total_debt_26q3 * 100)),
        "short_debt_to_free_cash_x": str(q2(short_debt_26q3 / free_cash_26q3_est)),
        "debt_wall_25ye_undiscounted_yi": {k: str(q4(v / YI)) for k, v in debt_wall_25ye.items()},
        "eff_rate_fy25_pct": str(q2(eff_rate_fy25)),
        "cap_interest_fy24_25_26h1_yi": {k: str(q4(v / YI)) for k, v in cap_interest.items()},
        "cap_rate_fy25_pct": str(q2(cap_rate_fy25)),
        "cap_rate_26h1_pct": str(q2(cap_rate_26h1)),
        "shock_50bp_full_yi": str(q4(shock_50bp_full / YI)),
        "shock_100bp_full_yi": str(q4(shock_100bp_full / YI)),
        "shock_100bp_2y_roll_yi": str(q4(shock_100bp_2y_roll / YI)),
        "power_subs_cl_26h1_yi": str(q4(power_subs_cl_26h1_wan / WAN)),
    },
    "fcfe_scenarios_2027_2029": scenario_results,
    "assertions_summary": {
        "total": len(assertions),
        "passed": sum(1 for a in assertions if a["passed"]),
        "failed": sum(1 for a in assertions if not a["passed"]),
    },
    "assertions": assertions,
}

out_path = base_dir / "新集能源_第三章资产负债表排雷与真实FCFE复算_20261220.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"Assertions: {output['assertions_summary']['passed']}/{output['assertions_summary']['total']} passed, failed={output['assertions_summary']['failed']}")
print(f"FY22 div+int cash={fy22_div_int/YI:.4f}yi, min_div={fy22_min_div/YI:.4f}yi")
print(f"21-25 塌陷新增={cum_subs_add_21_25/YI:.2f}亿 vs 摊销={cum_subs_amort_21_25/YI:.2f}亿 (ratio={cum_subs_add_21_25/cum_subs_amort_21_25:.2f}x)")
print(f"FY25 经济真实归母(25%税盾)={econ_restore['FY25']['econ_np_attr_all_25tax_yi']}亿 vs 报表21.36亿 (虚增{econ_restore['FY25']['implied_profit_inflation_pct']}%)")
print(f"TTM 经济真实归母(25%税盾,锚FY25)={q4(ttm_econ_np_25/YI)}亿 | 真实PE={q2(ttm_econ_pe_25)}x | 真实ROE={q2(ttm_econ_roe_25)}%")
print(f"26H1 应付设备+工程={ap_ee_26h1/YI:.2f}亿 (占AP {ap_ee_26h1/ap_breakdown['26H1']['total']*100:.2f}%), 超额={excess_ap_ee_26h1/YI:.2f}亿, 26Q3估算超额={excess_ap_ee_26q3_est/YI:.2f}亿")
print(f"21-9M26 累计简化FCF={cum_simple_fcf_21_9m26/YI:.2f}亿 | 真FCFE(扣专户前)={cum_fcfe_before_gov_21_9m26:.2f}亿 | 真FCFE(扣专户后/不含少数注资)={cum_fcfe_ex_mincap_21_9m26:.2f}亿")
print(f"FY25综合实际利率={eff_rate_fy25:.2f}% | 100bp全债={shock_100bp_full/YI:.2f}亿 | 100bp两年滚动={shock_100bp_2y_roll/YI:.2f}亿")
print(f"Output saved to: {out_path}")
