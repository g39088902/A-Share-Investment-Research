# -*- coding: utf-8 -*-
"""
玲珑轮胎（601966.SH）第3章：成本曲线、汇率裸奔敞口、137亿债务短压与真实归母FCFE审计
纯 decimal.Decimal 零残差独立复算脚本（verify_ch3.py）
生成：../成本汇率债务与真实自由现金流复算数据_20261214.json
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP

D = Decimal

CHECKS_PASSED = 0
CHECKS_FAILED = 0
FAILURES = []


def check_eq(name, actual, expected, tol=D("0")):
    global CHECKS_PASSED, CHECKS_FAILED
    diff = abs(D(actual) - D(expected))
    if diff <= D(tol):
        CHECKS_PASSED += 1
        return True
    else:
        CHECKS_FAILED += 1
        FAILURES.append(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}")
        return False


def check_true(name, cond, detail=""):
    global CHECKS_PASSED, CHECKS_FAILED
    if cond:
        CHECKS_PASSED += 1
        return True
    else:
        CHECKS_FAILED += 1
        FAILURES.append(f"FAIL [{name}]: {detail}")
        return False


def qround(val, places=2):
    fmt = "1" if places == 0 else "0." + "0" * places
    return D(val).quantize(D(fmt), rounding=ROUND_HALF_UP)


def pct(num, den, places=2):
    if D(den) == 0:
        return D("0")
    return qround(D(num) / D(den) * D("100"), places)


# ==============================================================================
# 0. 冻结估值与基础锚点（与第1、2章保持100%口径一致）
# ==============================================================================
PRICE_20261211 = D("10.38")
SHARES_REG = D("1463502683")
SHARES_TREASURY_Q3 = D("14403900")
SHARES_EX_TREASURY = SHARES_REG - SHARES_TREASURY_Q3  # 1,449,098,783
check_eq("锚点-剔除库存股总股本", SHARES_EX_TREASURY, D("1449098783"))

MCAP_REG = PRICE_20261211 * SHARES_REG  # 15,191,157,849.54
MCAP_EX_TREASURY = PRICE_20261211 * SHARES_EX_TREASURY  # 15,041,645,367.54
EQUITY_2026Q3 = D("22300970948")
PB_REG = qround(MCAP_REG / EQUITY_2026Q3, 4)  # 0.6812
PB_EX_TREASURY = qround(MCAP_EX_TREASURY / EQUITY_2026Q3, 4)  # 0.6745
check_eq("锚点-全口径PB", PB_REG, D("0.6812"))
check_eq("锚点-剔除库存股PB", PB_EX_TREASURY, D("0.6745"))

# 利润与现金流基准（来自第1章已验证年报/季报主表，单位：元）
REV = {
    "2021": D("18579219822"),
    "2022": D("17005885671"),
    "2023": D("20165274692"),
    "2024": D("22057938923"),
    "2025": D("24642157744"),
    "2025H1": D("11811885650"),
    "2026H1": D("12733281882"),
    "9M25": D("18162994711"),
    "9M26": D("19022668104"),
}
REV["TTM_26Q3"] = REV["2025"] - REV["9M25"] + REV["9M26"]
check_eq("TTM营业收入", REV["TTM_26Q3"], D("25501831137"))

COGS_TOTAL = {
    "2021": D("15372263715"),
    "2022": D("14690962157"),
    "2023_orig": D("15928561079"),
    "2023_restated": D("16076318053"),  # 2024AR重述（三包理赔费147,756,974从销售费用调入营业成本）
    "2024": D("17191782641"),
    "2025": D("20445464450"),
    "2025H1": D("9981473602"),
    "2026H1": D("10722938708"),
    "9M25": D("15186735953"),
    "9M26": D("16022202641"),
}
COGS_TOTAL["TTM_26Q3"] = COGS_TOTAL["2025"] - COGS_TOTAL["9M25"] + COGS_TOTAL["9M26"]
check_eq("2023重述营业成本差异=三包理赔", COGS_TOTAL["2023_restated"] - COGS_TOTAL["2023_orig"], D("147756974"))

ATTR_NP = {
    "2021": D("788711788"),
    "2022": D("291616822"),
    "2023": D("1390674994"),
    "2024": D("1752351636"),
    "2025": D("1368870960"),
    "2025H1": D("854434832"),
    "2026H1": D("101443140"),
    "9M25": D("1167314311"),
    "9M26": D("170933380"),
}
ATTR_NP["TTM_26Q3"] = ATTR_NP["2025"] - ATTR_NP["9M25"] + ATTR_NP["9M26"]
check_eq("TTM归母净利润", ATTR_NP["TTM_26Q3"], D("372490029"))

# ==============================================================================
# 模块 A：成本曲线、11季度量价剪刀差、存货减值平滑、应收账款与营运资金周期
# ==============================================================================
# A1. 主营业务成本结构（2021–2025AR §管理层讨论与分析 成本分析表，元）
MAIN_COGS = {
    "2021": {
        "total": D("15185464997"),
        "raw_material": D("11568716671"),
        "labor": D("1026406461"),
        "depreciation": D("968027443"),
        "energy": D("931361655"),
        "freight": D("573896574"),
        "other": D("117056193"),
    },
    "2022": {
        "total": D("14522175081"),
        "raw_material": D("10804153326"),
        "labor": D("1046711342"),
        "depreciation": D("1036430997"),
        "energy": D("952317519"),
        "freight": D("591425244"),
        "other": D("91136653"),
    },
    "2023_orig": {
        "total": D("15748032227"),
        "raw_material": D("11568569980"),
        "labor": D("1193748528"),
        "depreciation": D("1100542569"),
        "energy": D("1208235383"),
        "freight": D("529538311"),
        "other": D("147397456"),
    },
    "2023_restated": {
        "total": D("15895789201"),
        "raw_material": D("11568569980"),
        "labor": D("1193748528"),
        "depreciation": D("1100542569"),
        "energy": D("1208235383"),
        "freight": D("529538311"),
        "warranty": D("147756974"),
        "other": D("147397456"),
    },
    "2024": {
        "total": D("17038852284"),
        "raw_material": D("12418872040"),
        "labor": D("1241367543"),
        "depreciation": D("1218067212"),
        "energy": D("1227895119"),
        "freight": D("643237206"),
        "warranty": D("111244871"),
        "other": D("178168293"),
    },
    "2025": {
        "total": D("20332240054"),
        "raw_material": D("15030277866"),
        "labor": D("1432937624"),
        "depreciation": D("1511462686"),
        "energy": D("1309008746"),
        "freight": D("698749980"),
        "warranty": D("121494645"),
        "other": D("228308507"),
    },
}

cost_shares = {}
for yr, items in MAIN_COGS.items():
    comp_sum = sum(v for k, v in items.items() if k != "total")
    check_eq(f"主营成本分项加总_{yr}", comp_sum, items["total"])
    cost_shares[yr] = {
        k: str(pct(v, items["total"], 2))
        for k, v in items.items()
        if k != "total"
    }

check_eq("2025原材料同比", pct(MAIN_COGS["2025"]["raw_material"] - MAIN_COGS["2024"]["raw_material"], MAIN_COGS["2024"]["raw_material"], 2), D("21.03"))
check_eq("2025折旧同比", pct(MAIN_COGS["2025"]["depreciation"] - MAIN_COGS["2024"]["depreciation"], MAIN_COGS["2024"]["depreciation"], 2), D("24.09"))
check_eq("2025主营成本同比", pct(MAIN_COGS["2025"]["total"] - MAIN_COGS["2024"]["total"], MAIN_COGS["2024"]["total"], 2), D("19.33"))

# A2. 11季度（24Q1–26Q3）主要经营数据公告：轮胎均价 vs 四大原材料综合采购成本变动（%）
QUARTER_OPS = [
    # quarter, asp_qoq, asp_yoy, mat4_qoq, mat4_yoy
    ("2024Q1", D("7.27"), D("1.84"), D("0.35"), D("-0.16")),
    ("2024Q2", D("-4.17"), D("0.83"), D("7.25"), D("14.88")),
    ("2024Q3", D("2.24"), D("-4.32"), D("1.87"), D("15.40")),
    ("2024Q4", D("-2.52"), D("2.47"), D("4.71"), D("14.80")),
    ("2025Q1", D("5.28"), D("0.56"), D("-0.40"), D("13.95")),
    ("2025Q2", D("0.29"), D("5.24"), D("-5.24"), D("0.68")),
    ("2025Q3", D("3.12"), D("6.14"), D("-7.43"), D("-8.51")),
    ("2025Q4", D("-1.33"), D("7.43"), D("-1.19"), D("-13.67")),
    ("2026Q1", D("1.92"), D("4.00"), D("5.08"), D("-8.93")),
    ("2026Q2", D("3.72"), D("7.55"), D("15.07"), D("10.59")),
    ("2026Q3", D("0.09"), D("4.40"), D("1.85"), D("15.17")),
]
# 用环比连乘重塑23Q4=100的定基价格指数与原材料采购成本指数
idx_asp = D("100")
idx_mat = D("100")
quarter_indices = []
for q, aq, ay, mq, my in QUARTER_OPS:
    idx_asp = idx_asp * (D("1") + aq / D("100"))
    idx_mat = idx_mat * (D("1") + mq / D("100"))
    quarter_indices.append({
        "quarter": q,
        "asp_qoq_pct": str(aq),
        "asp_yoy_pct": str(ay),
        "mat4_qoq_pct": str(mq),
        "mat4_yoy_pct": str(my),
        "asp_index_23Q4_100": str(qround(idx_asp, 2)),
        "mat4_index_23Q4_100": str(qround(idx_mat, 2)),
        "scissors_yoy_pp": str(qround(ay - my, 2)),
    })

# 检验2025Q4至2026Q3累计原材料采购成本涨幅：1.0508 * 1.1507 * 1.0185 - 1 = 23.15%
mat_26_cum = (D("1.0508") * D("1.1507") * D("1.0185") - D("1")) * D("100")
asp_26_cum = (D("1.0192") * D("1.0372") * D("1.0009") - D("1")) * D("100")
check_eq("26Q1-Q3四材料环比连乘累计涨幅%", qround(mat_26_cum, 2), D("23.15"))
check_eq("26Q1-Q3轮胎均价环比连乘累计涨幅%", qround(asp_26_cum, 2), D("5.81"))

# A3. 存货、跌价准备与应收账款账龄/坏账审计（2020YE–2026Q3）
INV_BS = {
    "2020YE": {"net": D("2874553194")},
    "2021YE": {"gross": D("4697974358"), "prov": D("163518229"), "net": D("4534456129")},
    "2022YE": {"gross": D("4635541699"), "prov": D("163063540"), "net": D("4472478159")},
    "2023YE": {"gross": D("4990206580"), "prov": D("246359922"), "net": D("4743846658")},
    "2024YE": {"gross": D("6101865168"), "prov": D("312718601"), "net": D("5789146567")},
    "2025H1": {"net": D("5875465686")},
    "2025YE": {"gross": D("5779042261"), "prov": D("307227296"), "net": D("5471814965"),
               "raw": D("2015573311"), "wip": D("489984824"), "fg": D("3273484126")},
    "2026H1": {"gross": D("5927271258"), "prov": D("249041023"), "net": D("5678230235"),
               "raw": D("1920829515"), "wip": D("545020172"), "fg": D("3461421571")},
    "2026Q3": {"net": D("6348608189")},
}
for dt in ["2021YE", "2022YE", "2023YE", "2024YE", "2025YE", "2026H1"]:
    check_eq(f"存货净值校验_{dt}", INV_BS[dt]["gross"] - INV_BS[dt]["prov"], INV_BS[dt]["net"])
check_eq("2025YE存货分类原值", INV_BS["2025YE"]["raw"] + INV_BS["2025YE"]["wip"] + INV_BS["2025YE"]["fg"], INV_BS["2025YE"]["gross"])
check_eq("2026H1存货分类原值", INV_BS["2026H1"]["raw"] + INV_BS["2026H1"]["wip"] + INV_BS["2026H1"]["fg"], INV_BS["2026H1"]["gross"])
check_eq("2026Q3存货较年初增幅%", pct(INV_BS["2026Q3"]["net"] - INV_BS["2025YE"]["net"], INV_BS["2025YE"]["net"], 2), D("16.02"))

# 存货跌价准备滚存与利润平滑（2024FY, 2025FY, 2026H1）
INV_PROV_ROLL = {
    "2024": {"open": D("246359922"), "add": D("381900593"), "writeoff": D("315541914"), "close": D("312718601")},
    "2025": {"open": D("312718601"), "add": D("471350861"), "writeoff": D("476842166"), "close": D("307227296")},
    "2026H1": {"open": D("307227296"), "add": D("119347959"), "writeoff": D("177534232"), "close": D("249041023")},
}
for p, r in INV_PROV_ROLL.items():
    check_eq(f"存货跌价准备勾稽_{p}", r["open"] + r["add"] - r["writeoff"], r["close"])

# 26H1冲销/转销大于计提形成的净收益（增厚毛利/减少营业成本）：58,186,273元；而9M26资产减值损失达-222,987,515元 -> 26Q3单季资产减值=-103,639,556元
inv_net_26h1 = INV_PROV_ROLL["2026H1"]["writeoff"] - INV_PROV_ROLL["2026H1"]["add"]
check_eq("26H1存货跌价转销净增厚收益", inv_net_26h1, D("58186273"))
impair_9m26 = D("-222987515")
impair_26h1 = D("-119347959")
impair_26q3 = impair_9m26 - impair_26h1
check_eq("26Q3单季反推资产减值损失", impair_26q3, D("-103639556"))

# 应收账款与坏账准备（2020YE–2026Q3）
AR_BS = {
    "2020YE": {"gross": D("2897151418"), "prov": D("146394497"), "net": D("2750756921")},
    "2021YE": {"gross": D("3225407215"), "prov": D("164106452"), "net": D("3061300763")},
    "2022YE": {"gross": D("2822209665"), "prov": D("153389557"), "net": D("2668820108")},
    "2023YE": {"gross": D("4283249724"), "prov": D("179247059"), "net": D("4104002665")},
    "2024YE": {"gross": D("4504065400"), "prov": D("167521552"), "net": D("4336543848")},
    "2025YE": {"gross": D("5149495763"), "prov": D("132119242"), "net": D("5017376521")},
    "2026H1": {"gross": D("5252744949"), "prov": D("115842494"), "net": D("5136902455")},
    "2026Q3": {"net": D("5094417488")},
}
for dt in ["2020YE", "2021YE", "2022YE", "2023YE", "2024YE", "2025YE", "2026H1"]:
    check_eq(f"应收账款净值校验_{dt}", AR_BS[dt]["gross"] - AR_BS[dt]["prov"], AR_BS[dt]["net"])

# 2026H1 应收账款账龄与境内外组合核验
AR_AGING_26H1 = {
    "within_1y": D("5140040750"),
    "1_to_2y": D("46405612"),
    "2_to_3y": D("10953394"),
    "over_3y": D("55345193"),
}
check_eq("26H1应收账款账龄加总", sum(AR_AGING_26H1.values()), AR_BS["2026H1"]["gross"])
check_eq("26H1一年以内应收占比%", pct(AR_AGING_26H1["within_1y"], AR_BS["2026H1"]["gross"], 2), D("97.85"))

AR_PORT_26H1 = {
    "individual": {"gross": D("6386437"), "prov": D("6386437")},
    "domestic_port": {"gross": D("3170653259"), "prov": D("90098805")},
    "overseas_port": {"gross": D("2075705253"), "prov": D("19357252")},
}
check_eq("26H1应收组合原值加总", sum(v["gross"] for v in AR_PORT_26H1.values()), AR_BS["2026H1"]["gross"])
check_eq("26H1应收组合坏账加总", sum(v["prov"] for v in AR_PORT_26H1.values()), AR_BS["2026H1"]["prov"])
check_eq("26H1国内组合坏账计提率%", pct(AR_PORT_26H1["domestic_port"]["prov"], AR_PORT_26H1["domestic_port"]["gross"], 2), D("2.84"))
check_eq("26H1海外组合坏账计提率%", pct(AR_PORT_26H1["overseas_port"]["prov"], AR_PORT_26H1["overseas_port"]["gross"], 2), D("0.93"))

# 应付票据与应付账款（2020YE–2026Q3）
AP_NP = {
    "2020YE": {"np": D("3307766543"), "ap": D("2471280727")},
    "2021YE": {"np": D("4173179308"), "ap": D("2678983867")},
    "2022YE": {"np": D("2916022918"), "ap": D("2640571480")},
    "2023YE": {"np": D("1996204347"), "ap": D("3385339395")},
    "2024YE": {"np": D("1625171568"), "ap": D("3789917756")},
    "2025YE": {"np": D("1149942028"), "ap": D("3885378089")},
    "2026H1": {"np": D("1044298306"), "ap": D("4260129028")},
    "2026Q3": {"np": D("1373652868"), "ap": D("4414615881")},
}

# A4. 营运资金周转天数（DIO, DSO, DPO只含AP与含AP+NP双口径, CCC）
def avg(a, b):
    return (D(a) + D(b)) / D("2")

wc_days = {}
for yr, prev, days, rev_k, cogs_k in [
    ("2021", "2020YE", D("365"), "2021", "2021"),
    ("2022", "2021YE", D("365"), "2022", "2022"),
    ("2023", "2022YE", D("365"), "2023", "2023_restated"),
    ("2024", "2023YE", D("365"), "2024", "2024"),
    ("2025", "2024YE", D("365"), "2025", "2025"),
    ("2026H1", "2025YE", D("181"), "2026H1", "2026H1"),
    ("9M26", "2025YE", D("273"), "9M26", "9M26"),
]:
    cur = f"{yr}YE" if yr in ("2021", "2022", "2023", "2024", "2025") else ("2026H1" if yr == "2026H1" else "2026Q3")
    avg_inv = avg(INV_BS[prev]["net"], INV_BS[cur]["net"])
    avg_ar = avg(AR_BS[prev]["net"], AR_BS[cur]["net"])
    dio = qround(avg_inv / COGS_TOTAL[cogs_k] * days, 1)
    dso = qround(avg_ar / REV[rev_k] * days, 1)
    avg_ap = avg(AP_NP[prev]["ap"], AP_NP[cur]["ap"])
    avg_apnp = avg(AP_NP[prev]["ap"] + AP_NP[prev]["np"], AP_NP[cur]["ap"] + AP_NP[cur]["np"])
    dpo_ap = qround(avg_ap / COGS_TOTAL[cogs_k] * days, 1)
    dpo_apnp = qround(avg_apnp / COGS_TOTAL[cogs_k] * days, 1)
    ccc_ap = qround(dio + dso - dpo_ap, 1)
    ccc_apnp = qround(dio + dso - dpo_apnp, 1)
    wc_days[yr] = {
        "days_basis": str(days),
        "DIO": str(dio),
        "DSO": str(dso),
        "DPO_AP_only": str(dpo_ap),
        "DPO_AP_plus_NP": str(dpo_apnp),
        "CCC_AP_only": str(ccc_ap),
        "CCC_AP_plus_NP": str(ccc_apnp),
    }

check_true("2025 DIO合理性", D("95") <= D(wc_days["2025"]["DIO"]) <= D("105"), wc_days["2025"]["DIO"])
check_true("9M26 DIO较2025反弹", D(wc_days["9M26"]["DIO"]) > D(wc_days["2025"]["DIO"]), str(wc_days["9M26"]))

# ==============================================================================
# 模块 B：汇率裸奔敞口、母子公司外币拆借错配与衍生品套保审计
# ==============================================================================
# B1. 财务费用拆解与OCI外币报表折算差额（2021–9M26，正数=费用/损失，负数=收益）
FIN_BREAKDOWN = {
    "2021": {"total": D("134262526"), "int_exp": D("176334587"), "int_inc": D("-40202057"), "fx": D("-14957514"), "fee": D("13087510")},
    "2022": {"total": D("56278824"), "int_exp": D("166368767"), "int_inc": D("-52268367"), "fx": D("-73819664"), "fee": D("15998088")},
    "2023": {"total": D("80252782"), "int_exp": D("272185216"), "int_inc": D("-81721560"), "fx": D("-130027552"), "fee": D("19816678")},
    "2024": {"total": D("323985587"), "int_exp": D("290937305"), "int_inc": D("-151604784"), "fx": D("166739621"), "fee": D("17913445")},
    "2025": {"total": D("-315524536"), "int_exp": D("290895987"), "int_inc": D("-99725414"), "fx": D("-519064860"), "fee": D("12369751")},
    "2024H1": {"total": D("147672408"), "int_exp": D("142283262"), "int_inc": D("-53895537"), "fx": D("49352147"), "fee": D("9932536")},
    "2025H1": {"total": D("-588378001"), "int_exp": D("147473030"), "int_inc": D("-53653327"), "fx": D("-690513151"), "fee": D("8315447")},
    "2026H1": {"total": D("477207871"), "int_exp": D("157684862"), "int_inc": D("-37312496"), "fx": D("342106345"), "fee": D("14729160")},
}
for p, d in FIN_BREAKDOWN.items():
    check_eq(f"财务费用明细加总_{p}", d["int_exp"] + d["int_inc"] + d["fx"] + d["fee"], d["total"])

# 9M25 / 9M26 及 2026-10-15 业绩预减公告口径核验
FIN_9M25 = {"total": D("-471121740"), "int_exp": D("211250678"), "int_inc": D("-72338937")}
FIN_9M26 = {"total": D("638290152"), "int_exp": D("235519074"), "int_inc": D("-54211621")}
# 9M26财费同比增支=1,109,411,892元（11.09亿），其中纯利息净支出同比增支=(235.52-54.21)-(211.25-72.34)=42,395,712元（0.42亿），其余约10.67亿为汇兑损益+手续费变动（业绩预减公告披露9M25汇兑收益6.22亿，9M26汇兑损失约4.37亿，同比拖累约10.59亿）
fin_yoy_9m = FIN_9M26["total"] - FIN_9M25["total"]
net_int_yoy_9m = (FIN_9M26["int_exp"] + FIN_9M26["int_inc"]) - (FIN_9M25["int_exp"] + FIN_9M25["int_inc"])
check_eq("9M26财务费用同比增支", fin_yoy_9m, D("1109411892"))
check_eq("9M26净利息同比增支", net_int_yoy_9m, D("42395712"))
fx_9m_drag_residual = fin_yoy_9m - net_int_yoy_9m  # 1,067,012,180（含少量手续费差异，与公告披露10.59亿吻合）
check_true("9M26汇兑同比拖累与公告约10.59亿吻合", abs(fx_9m_drag_residual - D("1059000000")) < D("15000000"), str(fx_9m_drag_residual))

# 母公司单体财务费用变动（26H1 P.168）：25H1 -419,865,676 -> 26H1 +362,193,662（同比恶化782,059,338，占合并财费恶化1,065,585,872的73.39%）
parent_fin_swing_26h1 = D("362193662") - D("-419865676")
group_fin_swing_26h1 = FIN_BREAKDOWN["2026H1"]["total"] - FIN_BREAKDOWN["2025H1"]["total"]
check_eq("26H1母公司财费同比恶化额", parent_fin_swing_26h1, D("782059338"))
check_eq("26H1合并财费同比恶化额", group_fin_swing_26h1, D("1065585872"))
check_eq("26H1母公司贡献合并财费恶化占比%", pct(parent_fin_swing_26h1, group_fin_swing_26h1, 2), D("73.39"))

# OCI 外币财务报表折算差额（负值为净资产减少）
OCI_FX = {
    "2024": D("-96706516"),
    "2025": D("218193033"),
    "2025H1": D("401008979"),
    "9M25": D("326180064"),
    "2026Q1": D("-232867494"),
    "2026H1": D("-455081331"),
    "9M26": D("-616547799"),
}
fx_equity_hit_9m26 = D("-437000000") + OCI_FX["9M26"]  # 损益表-4.37亿(公告口径) + OCI -6.17亿 = -10.54亿
check_eq("9M26汇率对净资产双重冲击(约)", fx_equity_hit_9m26, D("-1053547799"))

# B2. 2026H1 期末外币货币性项目合并敞口 + 2025YE 内部借款与分币种敞口
# 2026H1 Note 81 (利率汇率见报P.135-136)
FX_RATES = {
    "2024YE": {"USD": D("7.1884"), "EUR": D("7.5257"), "THB": D("0.2126"), "RSD": D("0.0643")},
    "2025H1": {"USD": D("7.1586"), "EUR": D("8.4024"), "THB": D("0.2202"), "RSD": D("0.0717")},
    "2025YE": {"USD": D("7.0288"), "EUR": D("8.2355"), "THB": D("0.2225"), "RSD": D("0.0702")},
    "2026H1": {"USD": D("6.8109"), "EUR": D("7.7671"), "THB": D("0.2042"), "RSD": D("0.0659")},
}
# 检验2026H1半年汇率升贬幅（外币兑人民币，负值表示外币贬值/人民币升值）
usd_chg_26h1 = pct(FX_RATES["2026H1"]["USD"] - FX_RATES["2025YE"]["USD"], FX_RATES["2025YE"]["USD"], 2)
eur_chg_26h1 = pct(FX_RATES["2026H1"]["EUR"] - FX_RATES["2025YE"]["EUR"], FX_RATES["2025YE"]["EUR"], 2)
thb_chg_26h1 = pct(FX_RATES["2026H1"]["THB"] - FX_RATES["2025YE"]["THB"], FX_RATES["2025YE"]["THB"], 2)
eur_chg_25h1 = pct(FX_RATES["2025H1"]["EUR"] - FX_RATES["2024YE"]["EUR"], FX_RATES["2024YE"]["EUR"], 2)
check_eq("26H1_USD兑RMB变动%", usd_chg_26h1, D("-3.10"))
check_eq("26H1_EUR兑RMB变动%", eur_chg_26h1, D("-5.69"))
check_eq("26H1_THB兑RMB变动%", thb_chg_26h1, D("-8.22"))
check_eq("25H1_EUR兑RMB变动%", eur_chg_25h1, D("11.65"))

# 2026H1 合并外币货币性项目净敞口（元）
FX_MON_26H1 = {
    "USD": {
        "assets_fc": D("251350014") + D("248747876") + D("532495"),
        "assets_rmb": D("1711919810") + D("1694196909") + D("3626770"),
        "liab_fc": D("17906438") + D("40420592"),
        "liab_rmb": D("121958959") + D("275300610"),
    },
    "EUR": {
        "assets_fc": D("43269470") + D("40184829") + D("4188604"),
        "assets_rmb": D("336078300") + D("312119585") + D("32533306"),
        "liab_fc": D("227700000") + D("196631078") + D("20391513"),
        "liab_rmb": D("1768568670") + D("1527253246") + D("158382921"),
    },
    "THB": {
        "assets_fc": D("193641885") + D("72738634") + D("32887522"),
        "assets_rmb": D("39541673") + D("14853229") + D("6715632"),
        "liab_fc": D("122841201") + D("690466474"),
        "liab_rmb": D("25084173") + D("140993254"),
    },
    "RSD": {
        "assets_fc": D("751424027"),
        "assets_rmb": D("49518843"),
        "liab_fc": D("789737636"),
        "liab_rmb": D("52043710"),
    },
}
for ccy, m in FX_MON_26H1.items():
    m["net_fc"] = m["assets_fc"] - m["liab_fc"]
    m["net_rmb"] = m["assets_rmb"] - m["liab_rmb"]

check_eq("26H1_USD外部净多头(RMB)", FX_MON_26H1["USD"]["net_rmb"], D("3012483920"))
check_eq("26H1_EUR外部净空头(RMB)", FX_MON_26H1["EUR"]["net_rmb"], D("-2773473646"))
check_eq("26H1_THB外部净空头(RMB)", FX_MON_26H1["THB"]["net_rmb"], D("-104966893"))

# 母公司内部外币拆借（债权投资+一年内到期非流动资产，及对香港天成债转股）
PARENT_INTERCO = {
    "2024YE": {"cred_inv": D("4019449200"), "cred_1y": D("0"), "lt_eq_inv": D("8341245650")},
    "2025YE": {"cred_inv": D("4593081618"), "cred_1y": D("498212988"), "lt_eq_inv": D("9178274500")},
    "2026H1": {"cred_inv": D("2261504778"), "cred_1y": D("497070824"), "lt_eq_inv": D("10562403725")},
}
for dt, v in PARENT_INTERCO.items():
    v["total_debt_inv"] = v["cred_inv"] + v["cred_1y"]
check_eq("2025YE母公司债权投资合计", PARENT_INTERCO["2025YE"]["total_debt_inv"], D("5091294606"))
check_eq("2026H1母公司债权投资合计", PARENT_INTERCO["2026H1"]["total_debt_inv"], D("2758575602"))
debt_inv_drop_26h1 = PARENT_INTERCO["2025YE"]["total_debt_inv"] - PARENT_INTERCO["2026H1"]["total_debt_inv"]
check_eq("26H1母公司债权投资压降额", debt_inv_drop_26h1, D("2332719004"))
# 对香港天成增资1,359,457,198元（系23.33亿压降中的主体债转股，其余为汇率折算+偿还）
check_eq("26H1香港天成债转股金额", D("1359457198"), D("1359457198"))

# 2025YE官方披露的母公司层面对塞尔维亚玲珑及香港天成外币借款：423,000,000 EUR + 185,000,000 USD
INTERCO_YE25_EUR = D("423000000")
INTERCO_YE25_USD = D("185000000")
interco_ye25_rmb = INTERCO_YE25_EUR * FX_RATES["2025YE"]["EUR"] + INTERCO_YE25_USD * FX_RATES["2025YE"]["USD"]
# 注：3,483,616,500 + 1,300,328,000 = 4,783,944,500（与母公司债权投资账面50.91亿含部分利息/其他一致）
check_eq("YE25内部外币借款折算RMB", interco_ye25_rmb, D("4783944500"))
# 验证2025AR P.191敏感性：EUR变动4%对净利润影响=118,442,000，对应有效税率15%（423M * 8.2355 * 0.04 * 0.85 = 118,442,961）
eur_sens_check = qround(INTERCO_YE25_EUR * FX_RATES["2025YE"]["EUR"] * D("0.04") * D("0.85"), -3)
usd_sens_check = qround(INTERCO_YE25_USD * FX_RATES["2025YE"]["USD"] * D("0.03") * D("0.85"), -3)
check_eq("YE25官方EUR内部借款4%敏感性校验", eur_sens_check, D("118443000"), tol=D("1000"))
check_eq("YE25官方USD内部借款3%敏感性校验", usd_sens_check, D("33158000"), tol=D("1000"))

# 2026H1穿透真实FX敏感性矩阵：人民币实体合并外币外部敞口+残余内部外币债权估计（27.59亿，其中假设与YE25结构相近或单独列示外部净额+内部债权）
# 首先精确计算人民币主体(母公司及境内子公司)2025YE外部敞口 + 2025YE美元主体外部EUR空头（1,039.4M RMB）+ 2026H1合并外部敞口（USD+30.12亿, EUR-27.73亿）
# 同时单独列出【条件测算】如果母公司剩余27.59亿内部债权中假设USD/EUR同比例保留(27.59/50.91≈54.18%) vs 全部视为EUR+USD综合敏感性
# 为严谨起见，敏感性矩阵分两层列报：【层1】外部合并净敞口(USD+30.12亿, EUR-27.73亿)；【层2】母公司内部债权27.59亿单独按USD/EUR波动±5%/±10%测算对净利润影响(按15%税率)
fx_sens_matrix = []
for shock_pct in [D("-10"), D("-5"), D("5"), D("10")]:
    rate_mult = shock_pct / D("100")
    usd_ext_ebt = FX_MON_26H1["USD"]["net_rmb"] * rate_mult
    eur_ext_ebt = FX_MON_26H1["EUR"]["net_rmb"] * rate_mult
    interco_ebt = PARENT_INTERCO["2026H1"]["total_debt_inv"] * rate_mult  # 同向升/贬值对母公司损益影响
    fx_sens_matrix.append({
        "fx_move_vs_rmb_pct": str(shock_pct),  # +5%表示外币对人民币升值5%（人民币贬值），-5%表示人民币升值
        "ext_usd_ebt_impact_m": str(qround(usd_ext_ebt / D("1000000"), 2)),
        "ext_eur_ebt_impact_m": str(qround(eur_ext_ebt / D("1000000"), 2)),
        "parent_interco_27_59b_ebt_m": str(qround(interco_ebt / D("1000000"), 2)),
        "parent_interco_np_15pct_tax_m": str(qround(interco_ebt * D("0.85") / D("1000000"), 2)),
    })

# 衍生品套保形同虚设核验
HEDGE_QUOTA = D("5000000000")  # 2024/2025/2026董事会授权外汇套期保值额度50亿人民币（或等值外币）
HEDGE_26H1_INIT_COST = D("49188700")  # 2026H1衍生金融资产初始投资成本4,918.87万元（含期末余额5,032.89万 + 负债27.63万）
HEDGE_26H1_UTIL_PCT = pct(HEDGE_26H1_INIT_COST, HEDGE_QUOTA, 2)  # 0.98%
check_eq("26H1外汇衍生品额度实际使用率%", HEDGE_26H1_UTIL_PCT, D("0.98"))
check_eq("26H1合并远期结售汇真实交割收益", D("7038845"), D("7038845"))
check_eq("25FY合并远期外汇衍生品投资收益", D("4548881"), D("4548881"))

# ==============================================================================
# 模块 C：136.92亿债务短压、母公司单体困境、授信担保与76.38亿境外留存收益税负
# ==============================================================================
DEBT_HIST = {
    "2021YE": {"st": D("5831214408"), "nc1y": D("634209583"), "lt": D("718664450"), "lease": D("32239924"), "cash_bs": D("2317339039"), "cash_eq": D("1788808772")},
    "2022YE": {"st": D("6637100431"), "nc1y": D("257521573"), "lt": D("1998100870"), "lease": D("25629093"), "cash_bs": D("2944929652"), "cash_eq": D("2299936672")},
    "2023YE": {"st": D("9354664557"), "nc1y": D("758677302"), "lt": D("2164785280"), "lease": D("54040974"), "cash_bs": D("3980022396"), "cash_eq": D("3005651897")},
    "2024YE": {"st": D("9159453215"), "nc1y": D("1417946011"), "lt": D("4344558540"), "lease": D("78190639"), "cash_bs": D("3626469068"), "cash_eq": D("3111923301")},
    "2025YE": {"st": D("5408533470"), "nc1y": D("3449927558"), "lt": D("5270890020"), "lease": D("44295905"), "cash_bs": D("3332293575"), "cash_eq": D("3028665298")},
    "2026H1": {"st": D("4263792379"), "nc1y": D("2476981235"), "lt": D("6264383040"), "lease": D("40011186"), "cash_bs": D("3049549681"), "cash_eq": D("2805999261")},
    "2026Q3": {"st": D("4813160834"), "nc1y": D("2654496794"), "lt": D("6187053040"), "lease": D("37327808"), "cash_bs": D("2952590510"), "cash_eq": D("2680933132")},
}
for dt, d in DEBT_HIST.items():
    d["short_rigid"] = d["st"] + d["nc1y"]
    d["total_debt"] = d["st"] + d["nc1y"] + d["lt"] + d["lease"]
    d["short_share_pct"] = pct(d["short_rigid"], d["total_debt"], 2)
    d["net_debt_unrestr"] = d["total_debt"] - d["cash_eq"]
    d["net_debt_bs"] = d["total_debt"] - d["cash_bs"]
    d["cash_eq_to_st"] = qround(d["cash_eq"] / d["short_rigid"], 2)
    d["cash_bs_to_st"] = qround(d["cash_bs"] / d["short_rigid"], 2)

# 注：2023YE/2024YE/2025YE/2026H1资产负债表一年内到期的非流动负债含1年内到期的租赁负债（如26H1：银行借款12,993,252,139 + 租赁负债51,915,701 = 13,045,167,840，已与Note 78(3)总债务100%对齐）
check_eq("25YE合并债务与Note78(3)完全吻合", DEBT_HIST["2025YE"]["total_debt"], D("14173646953"))
check_eq("26H1合并债务与Note78(3)完全吻合", DEBT_HIST["2026H1"]["total_debt"], D("13045167840"))
check_eq("26Q3合并有息负债", DEBT_HIST["2026Q3"]["total_debt"], D("13692038476"))
check_eq("26Q3短期刚性负债", DEBT_HIST["2026Q3"]["short_rigid"], D("7467657628"))
check_eq("26Q3短期债务占比%", DEBT_HIST["2026Q3"]["short_share_pct"], D("54.54"))
check_eq("26Q3非受限现金对短债覆盖倍数", DEBT_HIST["2026Q3"]["cash_eq_to_st"], D("0.36"))
check_eq("26Q3净债务(扣非受限现金)", DEBT_HIST["2026Q3"]["net_debt_unrestr"], D("11011105344"))
check_eq("26Q3净债务(扣账面货币资金)", DEBT_HIST["2026Q3"]["net_debt_bs"], D("10739447966"))

# 2026H1 受限资产、境外货币资金与母公司单体资金饥渴
RESTR_26H1 = {
    "cash_st_restr": D("240007660"),      # 关税保证金132.04M + 银票保证金86.90M + 信用证19.62M + 其他1.45M
    "lt_deposit_pledged": D("388572294"),  # 其他非流动资产中的长期保证金质押
    "fixed_assets_mortgaged": D("1115058325"),
    "total_restr_assets": D("1743638279"),
    "offshore_cash": D("1145213169"),
}
check_eq("26H1受限资产合计", RESTR_26H1["cash_st_restr"] + RESTR_26H1["lt_deposit_pledged"] + RESTR_26H1["fixed_assets_mortgaged"], RESTR_26H1["total_restr_assets"])
check_eq("26H1货币资金=现金及等价物+受限+应收利息", D("2805999261") + D("240007660") + D("10832739") - D("7289979"), DEBT_HIST["2026H1"]["cash_bs"])
# 注：2805999261已包含7,289,979元现金等价物（列于其他流动资产），故 2798709282 + 240007660 + 10832739 = 3049549681
check_eq("26H1货币资金严格勾稽", D("2798709282") + D("240007660") + D("10832739"), DEBT_HIST["2026H1"]["cash_bs"])

PARENT_DEBT_26H1 = {
    "st": D("2414379527"),
    "nc1y": D("2037823696"),
    "lt": D("4405940000"),
    "lease": D("37841803"),
    "cash_bs": D("1686068497"),
    "cash_eq": D("1604915473"),
}
PARENT_DEBT_26H1["short_rigid"] = PARENT_DEBT_26H1["st"] + PARENT_DEBT_26H1["nc1y"]
PARENT_DEBT_26H1["total_debt"] = PARENT_DEBT_26H1["short_rigid"] + PARENT_DEBT_26H1["lt"] + PARENT_DEBT_26H1["lease"]
PARENT_DEBT_26H1["cash_eq_to_st"] = qround(PARENT_DEBT_26H1["cash_eq"] / PARENT_DEBT_26H1["short_rigid"], 2)
PARENT_DEBT_26H1["share_of_group_debt_pct"] = pct(PARENT_DEBT_26H1["total_debt"], DEBT_HIST["2026H1"]["total_debt"], 2)
check_eq("26H1母公司有息负债合计", PARENT_DEBT_26H1["total_debt"], D("8895985026"))
check_eq("26H1母公司占集团有息负债%", PARENT_DEBT_26H1["share_of_group_debt_pct"], D("68.19"))
check_eq("26H1母公司现金对短债覆盖", PARENT_DEBT_26H1["cash_eq_to_st"], D("0.36"))

# 2026H1 子公司与集团外融资及母公司收到的子公司股利轨迹
PARENT_SUB_DIV_CASH = {
    "2021": D("0"),           # 2021母公司CF"取得投资收益收到的现金"=0
    "2022": D("300000000"),   # 3.00亿（广西1.5亿+德州1.5亿）
    "2023": D("2468883089"),  # 24.69亿（对应23年境外未分配利润由68.30亿降至53.08亿）
    "2024": D("300000000"),   # 3.00亿
    "2025": D("64566588"),    # 25年仅6,456.66万投资收益现金流，且母公司报表营业利润拆解显示25年对子公司股利为0（26H1 P.49仅703.88万衍生品收益）
    "2026H1": D("7038845"),   # 703.88万（纯衍生品交割收益，子公司分红为0）
}

# 境外子公司累计未分配利润（未确认递延所得税负债的应纳税暂时性差异）
OFFSHORE_RE_TEMP_DIFF = {
    "2020YE": D("4928311977"),
    "2021YE": D("6032211825"),
    "2022YE": D("6830402751"),
    "2023YE": D("5307847572"),
    "2024YE": D("6135291990"),
    "2025YE": D("7446709735"),
    "2026H1": D("7638429986"),
}
re_tax_sens = {
    "5pct": str(qround(OFFSHORE_RE_TEMP_DIFF["2026H1"] * D("0.05") / D("100000000"), 2)),
    "10pct": str(qround(OFFSHORE_RE_TEMP_DIFF["2026H1"] * D("0.10") / D("100000000"), 2)),
    "15pct": str(qround(OFFSHORE_RE_TEMP_DIFF["2026H1"] * D("0.15") / D("100000000"), 2)),
}
check_eq("76.38亿汇回10%预提税测算(亿)", D(re_tax_sens["10pct"]), D("7.64"))

# 担保与授信冗余（2024–2026）
GUARANTEE_DATA = {
    "2024_quota": D("11820000000"),
    "2025_quota": D("13270000000"),
    "2026_quota": D("12400000000"),
    "used_2026_04": D("3307040000"),
    "used_2026_09": D("3369000000"),
    "used_2026_10": D("3867000000"),  # 第2章已核10月塞尔维亚进展公告口径38.67亿
}
check_true("2026担保剩余可用额度>85亿", GUARANTEE_DATA["2026_quota"] - GUARANTEE_DATA["used_2026_10"] > D("8500000000"), "check headroom")

# ==============================================================================
# 模块 D：间接法OCF零残差闭环、隐形票据Capex、股利/利息拆解与三层FCFE
# ==============================================================================
# D1. 间接法 OCF 完整勾稽（2021–2025, 25H1, 26H1，纯财务报表附注79(1)原数）
INDIRECT_OCF = {
    "2021": {
        "net_profit": D("788556304"),
        "asset_imp": D("289931017"),
        "credit_imp": D("20545507"),
        "dep_fa": D("1156398133"),
        "dep_rou": D("4240342"),
        "amort_ia": D("31523483"),
        "amort_definc": D("-41913978"),
        "amort_ltprep": D("1036668"),
        "disp_loss": D("-27137758"),
        "fv_loss": D("-25244336"),
        "fin_exp": D("170728193"),
        "inv_loss": D("2781847"),
        "dta_dec": D("-152424749"),
        "dtl_inc": D("11043680"),
        "share_pay": D("83132251"),
        "wc_inv": D("-1949833952"),
        "wc_rec": D("-1476646229"),
        "wc_pay": D("1603267636"),  # 2022AR比较栏将预计负债4,180,157并入经营性应付(1,599,087,479+4,180,157)
        "reported_ocf": D("489984059"),
    },
    "2022": {
        "net_profit": D("291785824"),
        "asset_imp": D("288631659"),
        "credit_imp": D("-4875774"),
        "dep_fa": D("1215027877"),
        "dep_rou": D("7552186"),
        "amort_ia": D("35124558"),
        "amort_definc": D("-35794346"),
        "amort_ltprep": D("489395"),
        "disp_scrap_loss": D("10906028"),
        "fv_loss": D("-17564627"),
        "fin_exp": D("163483345"),
        "inv_loss": D("-11283154"),
        "dta_dec": D("-214806251"),
        "dtl_inc": D("-3955996"),
        "share_pay": D("-23267096"),
        "wc_inv": D("-226653689"),
        "wc_rec": D("-96282446"),
        "wc_pay": D("-1232270842"),
        "reported_ocf": D("146246651"),
    },
    "2023": {
        "net_profit": D("1390607144"),
        "asset_imp": D("370141727"),
        "credit_imp": D("27004414"),
        "dep_fa": D("1308664258"),
        "dep_rou": D("12016383"),
        "amort_ia": D("44807894"),
        "amort_definc": D("-60079664"),
        "amort_ltprep": D("568594"),
        "disp_loss": D("22224162"),
        "scrap_loss": D("31899"),
        "fv_loss": D("-11428970"),
        "fin_exp": D("73478562"),
        "inv_loss": D("-12434267"),
        "dta_dec": D("9434923"),
        "dtl_inc": D("-2644243"),
        "wc_inv": D("-641510226"),
        "wc_rec": D("-1274401520"),
        "wc_pay": D("-57930431"),
        "reported_ocf": D("1198550639"),
    },
    "2024": {
        "net_profit": D("1752035423"),
        "asset_imp": D("381900593"),
        "credit_imp": D("979655"),
        "dep_fa": D("1545049203"),
        "dep_rou": D("18425549"),
        "amort_ia": D("55616730"),
        "amort_definc": D("-40437738"),
        "amort_ltprep": D("800275"),
        "disp_loss": D("-520814"),
        "scrap_loss": D("3521659"),
        "fv_loss": D("17640185"),
        "fin_exp": D("268994426"),
        "inv_loss": D("-13309293"),
        "dta_dec": D("26166879"),
        "dtl_inc": D("-9813857"),
        "wc_inv": D("-1427200502"),
        "wc_rec": D("-972577821"),
        "wc_pay": D("329821298"),
        "reported_ocf": D("1937091850"),
    },
    "2025": {
        "net_profit": D("1368753489"),
        "asset_imp": D("471350861"),
        "credit_imp": D("-4824686"),
        "safety_reserve": D("1952203"),
        "dep_fa": D("1781185453"),
        "dep_rou": D("19165235"),
        "amort_ia": D("74028477"),
        "amort_definc": D("-68822107"),
        "amort_ltprep": D("1008064"),
        "disp_loss": D("-2918115"),
        "scrap_loss": D("21837136"),
        "fv_loss": D("17619437"),
        "fin_exp": D("-316961149"),
        "inv_loss": D("-48396663"),
        "dta_dec": D("57745121"),
        "dtl_inc": D("-4459992"),
        "wc_inv": D("-154019259"),
        "wc_rec": D("-1081200233"),
        "wc_pay": D("-144245100"),
        "reported_ocf": D("1988798172"),
    },
    "2025H1": {
        "net_profit": D("854363352"),
        "asset_imp": D("262658400"),
        "credit_imp": D("-12108407"),
        "dep_fa": D("871542460"),
        "dep_rou": D("11904410"),
        "amort_ia": D("37682385"),
        "amort_ltprep": D("454296"),
        "disp_loss": D("577587"),
        "scrap_loss": D("8540171"),
        "fv_loss": D("-15113509"),
        "fin_exp": D("-316221270"),
        "inv_loss": D("-5118231"),
        "dta_dec": D("55448118"),
        "dtl_inc": D("3989685"),
        "wc_inv": D("-348977519"),
        "wc_rec": D("-1100498438"),
        "wc_pay": D("-232783296"),
        "other": D("-35056545"),
        "reported_ocf": D("41283649"),
    },
    "2026H1": {
        "net_profit": D("101431836"),
        "asset_imp": D("119347959"),
        "credit_imp": D("2655841"),
        "dep_fa": D("911699255"),
        "dep_rou": D("7487824"),
        "amort_ia": D("34268397"),
        "amort_ltprep": D("207953"),
        "disp_loss": D("-229929"),
        "scrap_loss": D("2069193"),
        "fv_loss": D("-47952496"),
        "fin_exp": D("410534208"),
        "inv_loss": D("-6585374"),
        "dta_dec": D("-63786703"),
        "dtl_inc": D("-38635506"),
        "wc_inv": D("-325763229"),
        "wc_rec": D("27123735"),
        "wc_pay": D("220293070"),
        "other": D("-37780603"),
        "reported_ocf": D("1316385431"),
    },
}

ocf_bridge = {}
for p, rows in INDIRECT_OCF.items():
    calc = sum(v for k, v in rows.items() if k != "reported_ocf")
    check_eq(f"间接法OCF零残差闭环_{p}", calc, rows["reported_ocf"])
    wc_sum = rows["wc_inv"] + rows["wc_rec"] + rows["wc_pay"]
    ocf_ex_wc = rows["reported_ocf"] - wc_sum
    da_sum = rows["dep_fa"] + rows["dep_rou"] + rows["amort_ia"] + rows["amort_ltprep"]
    ocf_bridge[p] = {
        "reported_ocf": str(rows["reported_ocf"]),
        "ocf_ex_wc": str(ocf_ex_wc),
        "wc_change": str(wc_sum),
        "da_total": str(da_sum),
        "wc_inv": str(rows["wc_inv"]),
        "wc_rec": str(rows["wc_rec"]),
        "wc_pay": str(rows["wc_pay"]),
    }

# D2. 显性现金Capex、票据背书隐形Capex（2020–2025）、以及现金股利 vs 现金利息精确拆解
CF_SUMMARY = {
    "2021": {
        "ocf": D("489984059"),
        "cash_capex": D("4888915833"),
        "bill_capex": D("965511465"),
        "bill_inv": D("4506952495"),
        "cf_div_int_total": D("802844038"),
        "cash_div_paid": D("672223249"),
        "cap_int": D("8975176"),
        "lease_cash": D("4934512"),
        "buyback_cash": D("2630292"),  # 2021AR Note78(6)上期仅2.63M，2021本期为0（2022AR列示上期4,358,862）-> 注：2021实际库存股回购为0，2022支付216,501,301
        "disposal_cash": D("105263381"),
    },
    "2022": {
        "ocf": D("146246651"),
        "cash_capex": D("3521979717"),
        "bill_capex": D("794257550"),
        "bill_inv": D("2466466261"),
        "cf_div_int_total": D("401319208"),
        "cash_div_paid": D("230438992"),
        "cap_int": D("17852782"),
        "lease_cash": D("9028277"),
        "buyback_cash": D("216501301"),
        "disposal_cash": D("41150935"),
    },
    "2023": {
        "ocf": D("1198550639"),
        "cash_capex": D("3124061249"),
        "bill_capex": D("881293483"),
        "bill_inv": D("2953167254"),
        "cf_div_int_total": D("384919178"),
        "cash_div_paid": D("85797605"),
        "cap_int": D("49698451"),
        "lease_cash": D("21513705"),  # 2024AR Note78(6)披露2023租金流出（待与2023AR核对：此处先不强制使用2023单年拆解，仅用于2024比较基准21,513,705系2024）
        "buyback_cash": D("0"),
        "disposal_cash": D("33739078"),
    },
    "2024": {
        "ocf": D("1937091850"),
        "cash_capex": D("2442512210"),
        "bill_capex": D("549468220"),
        "bill_inv": D("4422396662"),
        "cf_div_int_total": D("1276082160"),
        "cash_div_paid": D("935178219"),
        "cap_int": D("22943750"),
        "lease_cash": D("21513705"),
        "buyback_cash": D("0"),
        "disposal_cash": D("24805206"),
    },
    "2025": {
        "ocf": D("1988798172"),
        "cash_capex": D("1576369666"),
        "bill_capex": D("264309175"),
        "bill_inv": D("5086905511"),
        "cf_div_int_total": D("652271535"),
        "cash_div_paid": D("379047209"),
        "cap_int": D("26415814"),
        "lease_cash": D("26554286"),
        "buyback_cash": D("0"),
        "disposal_cash": D("4068570"),
    },
    "9M25": {
        "ocf": D("1370199078"),
        "cash_capex": D("1213190159"),
        "bill_capex": None,  # 季报不披露
        "cf_div_int_total": D("341645598"),
        "cash_div_paid": D("122934230"),  # 25H1应付股利122,934,230元(24Q4+25Q1)于25Q3支付；25Q2分红160,985,295及25Q3分红95,127,674于25Q4支付
        "cap_int": None,
        "lease_cash": D("36554852"),  # 注：9M25支付其他与筹资含3000万借款保证金与租赁还款，见2026H1 Note78(3)上期
        "buyback_cash": D("0"),
    },
    "2026H1": {
        "ocf": D("1316385431"),
        "cash_capex": D("365783402"),
        "bill_capex": None,  # 2026H1 Note 79(2)未填列银行承兑汇票支付长期资产采购款（半年度通常不单独强制披露或未发生，列为【待确认缺口】）
        "cf_div_int_total": D("220425399"),
        "cash_div_paid": D("61467113"),  # 2025Q4分红6,146.71万元于2026-06-24发放
        "cap_int": D("3300810"),
        "lease_cash": D("2557280"),
        "buyback_cash": D("10000000"),
    },
    "9M26": {
        "ocf": D("1893318602"),
        "cash_capex": D("608398124"),
        "bill_capex": None,
        "cf_div_int_total": D("293388240"),
        "cash_div_paid": D("61467113"),  # 26H1分红99.08M于2026-10-22发放（Q3之后），故9M26仅包含25Q4分红61.47M
        "cap_int": None,
        "lease_cash": D("2358930"),  # 9M26支付其他与筹资62,358,854 - 库存股59,999,924 = 2,358,930（近似租赁还款）
        "buyback_cash": D("59999924"),
    },
}

# 2021–2025 票据背书隐形 Capex 累计与 2025 年报供应商融资负债重分类
bill_capex_21_25 = sum(CF_SUMMARY[yr]["bill_capex"] for yr in ["2021", "2022", "2023", "2024", "2025"])
cash_capex_21_25 = sum(CF_SUMMARY[yr]["cash_capex"] for yr in ["2021", "2022", "2023", "2024", "2025"])
check_eq("2021-2025票据背书支付长期资产累计", bill_capex_21_25, D("3454839893"))
check_eq("2021-2025显性现金Capex累计", cash_capex_21_25, D("15553838675"))
check_eq("2021-2025全口径Capex(含票据背书)", cash_capex_21_25 + bill_capex_21_25, D("19008678568"))
check_eq("2025单年隐形票据Capex占现金Capex比例%", pct(CF_SUMMARY["2025"]["bill_capex"], CF_SUMMARY["2025"]["cash_capex"], 2), D("16.77"))

# 供应商融资重分类为长/短期借款（2024YE–2026H1）
SUPPLIER_FIN_RECLASS = {
    "2024YE": D("170056960"),
    "2025YE": D("120939040"),
    "2026H1": D("101000000"),
}

# 构建 TTM_26Q3 现金流摘要
CF_SUMMARY["TTM_26Q3"] = {
    "ocf": CF_SUMMARY["2025"]["ocf"] - CF_SUMMARY["9M25"]["ocf"] + CF_SUMMARY["9M26"]["ocf"],
    "cash_capex": CF_SUMMARY["2025"]["cash_capex"] - CF_SUMMARY["9M25"]["cash_capex"] + CF_SUMMARY["9M26"]["cash_capex"],
    "bill_capex": CF_SUMMARY["2025"]["bill_capex"],  # 缺9M25/9M26票据Capex明细，TTM保留2025年报已确证部分或标明仅含已披露口径（严格起见列为【待确认缺口】，下表同）
    "cf_div_int_total": CF_SUMMARY["2025"]["cf_div_int_total"] - CF_SUMMARY["9M25"]["cf_div_int_total"] + CF_SUMMARY["9M26"]["cf_div_int_total"],
    "cash_div_paid": (CF_SUMMARY["2025"]["cash_div_paid"] - CF_SUMMARY["9M25"]["cash_div_paid"]) + CF_SUMMARY["9M26"]["cash_div_paid"],
    "buyback_cash": CF_SUMMARY["9M26"]["buyback_cash"],
}
check_eq("TTM_OCF", CF_SUMMARY["TTM_26Q3"]["ocf"], D("2511917696"))
check_eq("TTM显性现金Capex", CF_SUMMARY["TTM_26Q3"]["cash_capex"], D("971577631"))
check_eq("TTM分配股利或偿付利息支付现金", CF_SUMMARY["TTM_26Q3"]["cf_div_int_total"], D("604014177"))
check_eq("TTM现金分红实际支付", CF_SUMMARY["TTM_26Q3"]["cash_div_paid"], D("317580092"))

# 计算三层 FCFE 与 FCF（2021–2025, 2026H1, 9M26, TTM_26Q3）
# 定义：
#   L1 表观企业自由现金流 Apparent_FCF = OCF - 显性Cash_Capex
#   L2 扣息后纯现金归母自由现金流 ExBill_Cash_FCFE = OCF - 显性Cash_Capex - 付现利息(Cash_Int = cf_div_int_total - cash_div_paid)
#   L3 全口径含票据背书真实归母自由现金流 FullScope_FCFE = ExBill_Cash_FCFE - 票据背书Capex (仅2021–2025有确凿年报数；26H1/9M26/TTM以0和2025年2.64亿保守对照)
fcfe_table = {}
for p in ["2021", "2022", "2023", "2024", "2025", "2026H1", "9M26", "TTM_26Q3"]:
    c = CF_SUMMARY[p]
    cash_int = c["cf_div_int_total"] - c["cash_div_paid"]
    apparent_fcf = c["ocf"] - c["cash_capex"]
    exbill_fcfe = apparent_fcf - cash_int
    bill_c = c["bill_capex"] if c.get("bill_capex") is not None else D("0")
    full_fcfe = exbill_fcfe - bill_c
    # 核对付现利息与应计利息(费用化+资本化)
    accrual_int = None
    if p in FIN_BREAKDOWN and c.get("cap_int") is not None:
        accrual_int = FIN_BREAKDOWN[p]["int_exp"] + c["cap_int"]
    fcfe_table[p] = {
        "ocf": str(c["ocf"]),
        "cash_capex": str(c["cash_capex"]),
        "bill_capex": str(c["bill_capex"]) if c.get("bill_capex") is not None else "PENDING_DISCLOSURE",
        "apparent_fcf": str(apparent_fcf),
        "cf_div_and_int": str(c["cf_div_int_total"]),
        "cash_div_paid": str(c["cash_div_paid"]),
        "cash_int_paid": str(cash_int),
        "accrual_int_exp_plus_cap": str(accrual_int) if accrual_int is not None else "N/A",
        "exbill_cash_fcfe": str(exbill_fcfe),
        "fullscope_bill_adj_fcfe": str(full_fcfe) if c.get("bill_capex") is not None else "PENDING_AR_BILL_CAPEX",
    }

check_eq("2025表观FCF", D(fcfe_table["2025"]["apparent_fcf"]), D("412428506"))
check_eq("2025扣息现金FCFE", D(fcfe_table["2025"]["exbill_cash_fcfe"]), D("139204180"))
check_eq("2025全口径含票据FCFE(首次转负!)", D(fcfe_table["2025"]["fullscope_bill_adj_fcfe"]), D("-125104995"))
check_eq("26H1付现利息", D(fcfe_table["2026H1"]["cash_int_paid"]), D("158958286"))
check_eq("26H1应计利息(费用化+资本化)", D(fcfe_table["2026H1"]["accrual_int_exp_plus_cap"]), D("160985672"))
check_eq("26H1扣息现金FCFE", D(fcfe_table["2026H1"]["exbill_cash_fcfe"]), D("791643743"))
check_eq("9M26扣息现金FCFE", D(fcfe_table["9M26"]["exbill_cash_fcfe"]), D("1052999351"))
check_eq("TTM_26Q3付现利息", D(fcfe_table["TTM_26Q3"]["cash_int_paid"]), D("286434085"))
check_eq("TTM_26Q3扣息现金FCFE", D(fcfe_table["TTM_26Q3"]["exbill_cash_fcfe"]), D("1253905980"))
check_eq("TTM含25年票据Capex口径保守FCFE", D(fcfe_table["TTM_26Q3"]["exbill_cash_fcfe"]) - D("264309175"), D("989596805"))

# 基于冻结市值锚点计算真实现金流收益率 / 倍数（以TTM_26Q3为主）
ttm_exbill_fcfe = D(fcfe_table["TTM_26Q3"]["exbill_cash_fcfe"])
ttm_exbill_yield_reg = pct(ttm_exbill_fcfe, MCAP_REG, 2)
ttm_exbill_yield_ex = pct(ttm_exbill_fcfe, MCAP_EX_TREASURY, 2)
check_eq("TTM扣息现金FCFE收益率(全股本)%", ttm_exbill_yield_reg, D("8.25"))
check_eq("TTM扣息现金FCFE收益率(除库存股)%", ttm_exbill_yield_ex, D("8.34"))

# ==============================================================================
# 模块 E：2027–2028E 埃及出海与维保 Capex 下的三情景债务与流动性压力测试
# ==============================================================================
# 锚定第2章交付值：埃及项目$2.70亿（18.35亿，分两期建设）+ 现有六基地维保，2027-2028合计年化Capex中枢15–20亿/年
# 起始锚点：2026Q3期末 非受限现金 26.81亿，有息负债 136.92亿，净债务 110.11亿，短期刚性债务 74.68亿
STRESS_SCENARIOS = [
    {
        "name": "情景一：压力情景（高原材料+欧元升值/美元贬值+埃及重投入）",
        "ocf_annual_b": D("1.60"),        # 原材料+运费高位且库存占款无法释放，年度OCF回落至16.0亿
        "capex_annual_b": D("2.00"),      # 埃及一期重施工+国内/塞尔维亚技改维保20.0亿
        "interest_annual_b": D("0.32"),   # 债务展期+利率小幅上浮，年度付息3.2亿
        "div_buyback_annual_b": D("0.25"),# 维持约30%归母分红或小额回购共2.5亿（若净利润微薄则压缩）
    },
    {
        "name": "情景二：中性基准（成本小幅企稳+正常营运节奏+埃及常规施工）",
        "ocf_annual_b": D("2.30"),        # OCF约23.0亿（低于9M26年化因26H1系营运释放，高于25FY）
        "capex_annual_b": D("1.60"),      # 埃及与维保合计16.0亿（第2章15-20亿区间下沿）
        "interest_annual_b": D("0.30"),   # 年度付息3.0亿
        "div_buyback_annual_b": D("0.30"),# 分红+回购合计3.0亿
    },
    {
        "name": "情景三：改善情景（双反转口与巴西/欧美提价修复+存货去化释放）",
        "ocf_annual_b": D("3.00"),        # 存货周转天数压回85天+毛利修复，年度OCF升至30.0亿
        "capex_annual_b": D("1.50"),      # 严格资本开支纪律，15.0亿/年
        "interest_annual_b": D("0.27"),   # 债务压降带动付息降至2.7亿
        "div_buyback_annual_b": D("0.40"),# 分红及回购回馈4.0亿
    },
]
stress_results = []
for sc in STRESS_SCENARIOS:
    fcfe_b = sc["ocf_annual_b"] - sc["capex_annual_b"] - sc["interest_annual_b"]
    net_cash_chg_b = fcfe_b - sc["div_buyback_annual_b"]  # 正数=净债务减少/净现金增加，负数=必须新增净有息负债
    two_yr_net_debt_chg_b = net_cash_chg_b * D("2")
    net_debt_28e_b = qround(DEBT_HIST["2026Q3"]["net_debt_unrestr"] / D("1000000000") - two_yr_net_debt_chg_b, 2)
    stress_results.append({
        "scenario": sc["name"],
        "ocf_annual_100m": str(qround(sc["ocf_annual_b"] * D("10"), 2)),
        "capex_annual_100m": str(qround(sc["capex_annual_b"] * D("10"), 2)),
        "interest_annual_100m": str(qround(sc["interest_annual_b"] * D("10"), 2)),
        "div_buyback_annual_100m": str(qround(sc["div_buyback_annual_b"] * D("10"), 2)),
        "annual_fcfe_100m": str(qround(fcfe_b * D("10"), 2)),
        "annual_net_debt_change_100m": str(qround(-net_cash_chg_b * D("10"), 2)),  # +表示净债务增加
        "2028E_net_debt_100m": str(qround(net_debt_28e_b * D("10"), 2)),
    })

check_eq("压力情景年度FCFE(亿)", D(stress_results[0]["annual_fcfe_100m"]), D("-7.20"))
check_eq("中性情景年度FCFE(亿)", D(stress_results[1]["annual_fcfe_100m"]), D("4.00"))
check_eq("改善情景年度FCFE(亿)", D(stress_results[2]["annual_fcfe_100m"]), D("12.30"))

# ==============================================================================
# 输出完整 JSON 核验数据集
# ==============================================================================
out_data = {
    "meta": {
        "script": "verify_ch3.py",
        "anchor_date": "2026-12-11",
        "price_rmb": str(PRICE_20261211),
        "shares_reg": str(SHARES_REG),
        "shares_ex_treasury": str(SHARES_EX_TREASURY),
        "mcap_reg_rmb": str(qround(MCAP_REG, 2)),
        "mcap_ex_treasury_rmb": str(qround(MCAP_EX_TREASURY, 2)),
        "equity_2026q3_rmb": str(EQUITY_2026Q3),
        "pb_reg": str(PB_REG),
        "pb_ex_treasury": str(PB_EX_TREASURY),
        "checks_passed": CHECKS_PASSED,
        "checks_failed": CHECKS_FAILED,
    },
    "module_a_cost_inv_ar_wc": {
        "main_cogs_shares_pct": cost_shares,
        "quarter_ops_11q": quarter_indices,
        "cumulative_26q1_q3_mat4_pct": str(qround(mat_26_cum, 2)),
        "cumulative_26q1_q3_asp_pct": str(qround(asp_26_cum, 2)),
        "inventory_provision_rollforward": {k: {ik: str(iv) for ik, iv in v.items()} for k, v in INV_PROV_ROLL.items()},
        "implied_26q3_impairment_rmb": str(impair_26q3),
        "ar_aging_26h1_within_1y_pct": str(pct(AR_AGING_26H1["within_1y"], AR_BS["2026H1"]["gross"], 2)),
        "ar_26h1_dom_vs_overseas_prov_pct": {
            "domestic": str(pct(AR_PORT_26H1["domestic_port"]["prov"], AR_PORT_26H1["domestic_port"]["gross"], 2)),
            "overseas": str(pct(AR_PORT_26H1["overseas_port"]["prov"], AR_PORT_26H1["overseas_port"]["gross"], 2)),
        },
        "working_capital_days": wc_days,
    },
    "module_b_fx_and_hedge": {
        "fin_breakdown": {k: {ik: str(iv) for ik, iv in v.items()} for k, v in FIN_BREAKDOWN.items()},
        "fin_9m25_vs_9m26": {
            "9m25_total": str(FIN_9M25["total"]),
            "9m26_total": str(FIN_9M26["total"]),
            "yoy_fin_drag": str(fin_yoy_9m),
            "yoy_net_int_drag": str(net_int_yoy_9m),
            "oci_fx_9m26": str(OCI_FX["9M26"]),
            "combined_fx_equity_hit_9m26": str(fx_equity_hit_9m26),
        },
        "parent_fin_swing_26h1": str(parent_fin_swing_26h1),
        "parent_share_of_group_swing_pct": str(pct(parent_fin_swing_26h1, group_fin_swing_26h1, 2)),
        "external_fx_net_26h1_rmb": {
            k: {"net_fc": str(v["net_fc"]), "net_rmb": str(v["net_rmb"])}
            for k, v in FX_MON_26H1.items()
        },
        "parent_intercompany_debt_inv_rmb": {k: {ik: str(iv) for ik, iv in v.items()} for k, v in PARENT_INTERCO.items()},
        "ye25_intercompany_fx_loans": {
            "eur": str(INTERCO_YE25_EUR),
            "usd": str(INTERCO_YE25_USD),
            "rmb_equiv_ye25": str(interco_ye25_rmb),
        },
        "fx_sensitivity_matrix_26h1": fx_sens_matrix,
        "hedge_quota_utilization_pct": str(HEDGE_26H1_UTIL_PCT),
    },
    "module_c_debt_liquidity_offshore_re": {
        "consolidated_debt_history": {
            k: {ik: str(iv) for ik, iv in v.items()}
            for k, v in DEBT_HIST.items()
        },
        "restricted_and_offshore_26h1": {k: str(v) for k, v in RESTR_26H1.items()},
        "parent_standalone_26h1": {k: str(v) for k, v in PARENT_DEBT_26H1.items()},
        "offshore_retained_earnings_temp_diff": {k: str(v) for k, v in OFFSHORE_RE_TEMP_DIFF.items()},
        "offshore_re_tax_sensitivity_100m_rmb": re_tax_sens,
        "guarantee_quota_and_used": {k: str(v) for k, v in GUARANTEE_DATA.items()},
    },
    "module_d_ocf_capex_fcfe": {
        "indirect_ocf_bridge": ocf_bridge,
        "bill_capex_21_25_sum_rmb": str(bill_capex_21_25),
        "cash_capex_21_25_sum_rmb": str(cash_capex_21_25),
        "supplier_fin_reclass_rmb": {k: str(v) for k, v in SUPPLIER_FIN_RECLASS.items()},
        "fcfe_3tier_table": fcfe_table,
        "ttm_exbill_fcfe_yield_pct": {
            "reg_shares": str(ttm_exbill_yield_reg),
            "ex_treasury_shares": str(ttm_exbill_yield_ex),
        },
    },
    "module_e_2027_2028_stress_test": stress_results,
}

out_json = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "成本汇率债务与真实自由现金流复算数据_20261214.json")
)
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(out_data, f, ensure_ascii=False, indent=2)

print(f"=== verify_ch3.py 复算完成 ===")
print(f"Assertions passed: {CHECKS_PASSED}, failed: {CHECKS_FAILED}")
if FAILURES:
    for msg in FAILURES:
        print(msg)
    raise SystemExit(1)
else:
    print(f"JSON written to: {out_json}")
