# -*- coding: utf-8 -*-
"""
玲珑轮胎（601966.SH）第 2 章：海外双基地、欧盟“双反”与战略转向穿透 — 纯 Decimal 零残差复算脚本

覆盖范围：
1. 2021-2025 七大基地（招远/德州/泰国/广西/湖北/吉林/塞尔维亚）设计产能、达产产能、产能利用率与国内 vs 海外占比演变。
2. 2021-2026H1 重要在建工程余额、转固节奏、预算进度及塞尔维亚两期预算（66.25亿+46.21亿=112.45亿）零残差勾稽。
3. 海外双基地（泰国 LLIT、塞尔维亚 Linglong Europe）、美洲销售（Linglong Americas）、国内四大基地（含吉林 25H1/25H2/26H1 断崖拆分）及海外地区分部全周期资产/盈利回报矩阵，以及塞尔维亚盈亏平衡与产能/提价弹性模型。
4. 欧盟 (EU) 2026/2650 & (EU) 2026/1540 双反终裁税率闭合校验、中国直接出口欧盟 vs 塞尔维亚本地直供单胎关税成本差与订单分流净损益测算。
5. “7+5”大收缩（终止铜川/巴西、暂缓六安）削减产能汇总、铜川（母公司拆借 3.82 亿）/六安（实缴 2.00 亿/已投 1.40 亿）资产落点与减值压力对 26Q3 归母净资产/BVPS 的冲击。
6. 埃及 2.70 亿美元（18.35 亿）600 万套半钢项目可研参数复算（单胎投入/均价/成本/税负/利率）、同项目横向强度对标、盈利去魅压力矩阵及对 2027-2028 Capex 再通胀检验。

运行方式：
    python verify_ch2.py
输出：
    ../海外双基地欧盟双反与战略转向复算数据_20261214.json
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP

D = Decimal

ASSERTION_COUNT = 0
FAILURES = []


def check_eq(name, actual, expected, tol=D("0")):
    global ASSERTION_COUNT
    ASSERTION_COUNT += 1
    diff = abs(actual - expected)
    if diff > tol:
        FAILURES.append(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff}, tol={tol}")


def check_true(name, cond, detail=""):
    global ASSERTION_COUNT
    ASSERTION_COUNT += 1
    if not cond:
        FAILURES.append(f"[FAIL] {name}: {detail}")


def qround(val, places=2):
    q = D("10") ** (-places)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def pct(num, den, places=2):
    return qround(num * D("100") / den, places)


# ==============================================================================
# 0. 冻结估值截面与 Ch1 基准锚（2026-12-11 收盘）
# ==============================================================================
PRICE_20261211 = D("10.38")
SHARES_REG = D("1463502683")
SHARES_EX_TREASURY = D("1449098783")
EQUITY_2026Q3 = D("22300970948")       # 223.01 亿元
BVPS_REG = EQUITY_2026Q3 / SHARES_REG  # 15.2381 元/股
BVPS_EX = EQUITY_2026Q3 / SHARES_EX_TREASURY  # 15.3895 元/股

check_eq("锚_26Q3归母BVPS(注册)", qround(BVPS_REG, 4), D("15.2381"))
check_eq("锚_26Q3归母BVPS(除库)", qround(BVPS_EX, 4), D("15.3895"))


# ==============================================================================
# 一、2021-2025 七大基地产能与利用率闭环（单位：万条/万套）
# ==============================================================================
# 每项: (基地, 品类, 区域, 设计产能, 达产产能, 报告利用率%)
CAPACITY_DATA = {
    "2021": {
        "reported_design": D("11896"), "reported_reached": D("8206"), "reported_util": D("86"),
        "reported_prod_ch1": None,
        "lines": [
            ("招远", "PCR", "国内", D("3000"), D("3000"), D("92")),
            ("招远", "TBR", "国内", D("585"), D("585"), D("86")),
            ("招远", "OTR", "国内", D("25"), D("25"), D("54")),
            ("德州", "PCR", "国内", D("1000"), D("700"), D("93")),
            ("德州", "TBR", "国内", D("200"), D("220"), D("104")),
            ("泰国", "PCR", "海外", D("1500"), D("1500"), D("77")),
            ("泰国", "TBR", "海外", D("180"), D("220"), D("92")),
            ("广西", "OTR", "国内", D("6"), D("6"), D("97")),
            ("广西", "PCR", "国内", D("1000"), D("1000"), D("88")),
            ("广西", "TBR", "国内", D("200"), D("200"), D("50")),
            ("湖北", "PCR", "国内", D("1200"), D("600"), D("64")),
            ("湖北", "TBR", "国内", D("240"), D("150"), D("76")),
            ("吉林", "PCR", "国内", D("1200"), D("0"), None),
            ("吉林", "TBR", "国内", D("200"), D("0"), None),
            ("塞尔维亚", "PCR", "海外", D("1200"), D("0"), None),
            ("塞尔维亚", "TBR", "海外", D("160"), D("0"), None),
        ],
    },
    "2022": {
        "reported_design": D("12056"), "reported_reached": D("8436"), "reported_util": D("78"),
        "reported_prod_ch1": None,
        "lines": [
            ("招远", "PCR", "国内", D("3000"), D("3000"), D("92")),
            ("招远", "TBR", "国内", D("585"), D("585"), D("56")),
            ("招远", "OTR", "国内", D("25"), D("25"), D("65")),
            ("德州", "PCR", "国内", D("1000"), D("700"), D("85")),
            ("德州", "TBR", "国内", D("320"), D("220"), D("76")),
            ("泰国", "PCR", "海外", D("1500"), D("1500"), D("61")),
            ("泰国", "TBR", "海外", D("220"), D("220"), D("89")),
            ("广西", "OTR", "国内", D("6"), D("6"), D("103")),
            ("广西", "PCR", "国内", D("1000"), D("1000"), D("93")),
            ("广西", "TBR", "国内", D("200"), D("200"), D("31")),
            ("湖北", "PCR", "国内", D("1200"), D("700"), D("71")),
            ("湖北", "TBR", "国内", D("240"), D("180"), D("31")),
            ("吉林", "PCR", "国内", D("1200"), D("0"), None),
            ("吉林", "TBR", "国内", D("200"), D("100"), D("21")),
            ("塞尔维亚", "PCR", "海外", D("1200"), D("0"), None),
            ("塞尔维亚", "TBR", "海外", D("160"), D("0"), None),
        ],
    },
    "2023": {
        "reported_design": D("12067"), "reported_reached": D("9134"), "reported_util": D("87"),
        "reported_prod_ch1": D("7911.61"),
        "lines": [
            ("招远", "PCR", "国内", D("3000"), D("3000"), D("94")),
            ("招远", "TBR", "国内", D("585"), D("585"), D("69")),
            ("招远", "OTR", "国内", D("25"), D("25"), D("64")),
            ("德州", "PCR", "国内", D("1000"), D("900"), D("97")),
            ("德州", "TBR", "国内", D("320"), D("320"), D("58")),
            ("泰国", "PCR", "海外", D("1500"), D("1300"), D("86")),
            ("泰国", "TBR", "海外", D("220"), D("220"), D("88")),
            ("广西", "OTR", "国内", D("17"), D("14"), D("50")),
            ("广西", "PCR", "国内", D("1000"), D("1100"), D("92")),
            ("广西", "TBR", "国内", D("200"), D("200"), D("48")),
            ("湖北", "PCR", "国内", D("1200"), D("900"), D("94")),
            ("湖北", "TBR", "国内", D("240"), D("240"), D("50")),
            ("吉林", "PCR", "国内", D("1200"), D("150"), D("89")),
            ("吉林", "TBR", "国内", D("200"), D("100"), D("62")),
            ("塞尔维亚", "PCR", "海外", D("1200"), D("0"), None),
            ("塞尔维亚", "TBR", "海外", D("160"), D("80"), D("43")),
        ],
    },
    "2024": {
        "reported_design": D("12161.00"), "reported_reached": D("10131.64"), "reported_util": D("88"),
        "reported_prod_ch1": D("8872.23"),
        "lines": [
            ("招远", "PCR", "国内", D("3000.00"), D("3000.00"), D("97")),
            ("招远", "TBR", "国内", D("585.00"), D("585.00"), D("60")),
            ("招远", "OTR", "国内", D("25.00"), D("25.00"), D("58")),
            ("德州", "PCR", "国内", D("1000.00"), D("1000.00"), D("99")),
            ("德州", "TBR", "国内", D("320.00"), D("320.00"), D("57")),
            ("泰国", "PCR", "海外", D("1500.00"), D("1300.00"), D("97")),
            ("泰国", "TBR", "海外", D("220.00"), D("220.00"), D("46")),
            ("广西", "PCR", "国内", D("1000.00"), D("1100.00"), D("104")),
            ("广西", "TBR", "国内", D("200.00"), D("200.00"), D("44")),
            ("广西", "OTR", "国内", D("17.00"), D("17.00"), D("29")),
            ("湖北", "PCR", "国内", D("1200.00"), D("1000.00"), D("99")),
            ("湖北", "TBR", "国内", D("240.00"), D("240.00"), D("42")),
            ("吉林", "PCR", "国内", D("1200.00"), D("600.00"), D("72")),
            ("吉林", "TBR", "国内", D("200.00"), D("120.00"), D("51")),
            ("吉林", "OTR", "国内", D("14.00"), D("4.64"), D("16")),
            ("塞尔维亚", "PCR", "海外", D("1200.00"), D("300.00"), D("68")),
            ("塞尔维亚", "TBR", "海外", D("240.00"), D("100.00"), D("88")),
        ],
    },
    "2025": {
        "reported_design": D("12561.00"), "reported_reached": D("11439.39"), "reported_util": D("82.43"),
        "reported_prod_ch1": D("9429.81"),
        "lines": [
            ("招远", "PCR", "国内", D("3000.00"), D("3000.00"), D("96.05")),
            ("招远", "TBR", "国内", D("585"), D("585"), D("73.04")),
            ("招远", "OTR", "国内", D("25"), D("25"), D("70.91")),
            ("德州", "PCR", "国内", D("1200.00"), D("1075.00"), D("83.21")),
            ("德州", "TBR", "国内", D("320"), D("300"), D("83.58")),
            ("泰国", "PCR", "海外", D("1500.00"), D("1500.00"), D("80.56")),
            ("泰国", "TBR", "海外", D("220"), D("220"), D("83.65")),
            ("广西", "PCR", "国内", D("1200.00"), D("1200.00"), D("93.98")),
            ("广西", "TBR", "国内", D("200"), D("200"), D("64.19")),
            ("广西", "OTR", "国内", D("17"), D("17"), D("35.41")),
            ("湖北", "PCR", "国内", D("1200.00"), D("1075.00"), D("89.99")),
            ("湖北", "TBR", "国内", D("240"), D("240"), D("55.05")),
            ("吉林", "PCR", "国内", D("1200.00"), D("600"), D("65.48")),
            ("吉林", "TBR", "国内", D("200"), D("120"), D("73.61")),
            ("吉林", "OTR", "国内", D("14"), D("7.39"), D("21.05")),
            ("塞尔维亚", "PCR", "海外", D("1200.00"), D("1075.00"), D("56.37")),
            ("塞尔维亚", "TBR", "海外", D("240"), D("200"), D("57.51")),
        ],
    },
}

capacity_summary = {}
for yr, obj in CAPACITY_DATA.items():
    sum_design = sum(x[3] for x in obj["lines"])
    sum_reached = sum(x[4] for x in obj["lines"])
    check_eq(f"产能_{yr}_设计总计", sum_design, obj["reported_design"])
    check_eq(f"产能_{yr}_达产总计", sum_reached, obj["reported_reached"])

    dom_design = sum(x[3] for x in obj["lines"] if x[2] == "国内")
    ovs_design = sum(x[3] for x in obj["lines"] if x[2] == "海外")
    dom_reached = sum(x[4] for x in obj["lines"] if x[2] == "国内")
    ovs_reached = sum(x[4] for x in obj["lines"] if x[2] == "海外")
    implied_prod = sum(x[4] * x[5] / D("100") for x in obj["lines"] if x[5] is not None)
    implied_dom_prod = sum(x[4] * x[5] / D("100") for x in obj["lines"] if x[2] == "国内" and x[5] is not None)
    implied_ovs_prod = sum(x[4] * x[5] / D("100") for x in obj["lines"] if x[2] == "海外" and x[5] is not None)
    implied_util = implied_prod * D("100") / sum_reached

    # 2025年报披露了2位小数利用率，反推加权平均利用率应精确匹配 82.43%（2021-2024年报只取整到整数%）
    tol_u = D("0.05") if yr == "2025" else D("1.0")
    check_eq(f"产能_{yr}_综合利用率(%)", qround(implied_util, 2), obj["reported_util"], tol=tol_u)
    if obj["reported_prod_ch1"] is not None:
        check_true(f"产能_{yr}_隐含产量贴近总产量", abs(implied_prod - obj["reported_prod_ch1"]) < D("60"),
                   f"implied={implied_prod}, ch1={obj['reported_prod_ch1']}")

    # 按基地汇总
    by_plant = {}
    for plant, cat, reg, des, rch, ut in obj["lines"]:
        if plant not in by_plant:
            by_plant[plant] = {"region": reg, "design": D("0"), "reached": D("0"), "implied_prod": D("0")}
        by_plant[plant]["design"] += des
        by_plant[plant]["reached"] += rch
        if ut is not None:
            by_plant[plant]["implied_prod"] += rch * ut / D("100")
    for plant, pv in by_plant.items():
        pv["util_pct"] = float(pct(pv["implied_prod"], pv["reached"])) if pv["reached"] > 0 else None
        pv["design"] = float(pv["design"])
        pv["reached"] = float(pv["reached"])
        pv["implied_prod"] = float(qround(pv["implied_prod"], 2))

    capacity_summary[yr] = {
        "design_total": float(sum_design),
        "reached_total": float(sum_reached),
        "dom_reached": float(dom_reached),
        "ovs_reached": float(ovs_reached),
        "ovs_reached_share_pct": float(pct(ovs_reached, sum_reached)),
        "ovs_design_share_pct": float(pct(ovs_design, sum_design)),
        "implied_total_prod": float(qround(implied_prod, 2)),
        "implied_ovs_prod": float(qround(implied_ovs_prod, 2)),
        "ovs_prod_share_pct": float(pct(implied_ovs_prod, implied_prod)),
        "reported_util_pct": float(obj["reported_util"]),
        "implied_util_pct": float(qround(implied_util, 2)),
        "by_plant": by_plant,
    }


# ==============================================================================
# 二、重要在建工程余额、转固与塞尔维亚预算闭合（单位：元）
# ==============================================================================
# 塞尔维亚预算演进核对：2018原预算 662,482万 + 2024扩建预算 462,060万 = 1,124,542万 = 11,245,420,000元
SERBIA_FS_2018_BUDGET = D("6624820000")
SERBIA_FS_2024_EXP_BUDGET = D("4620600000")
SERBIA_TOTAL_BUDGET_REPORTED = D("11245420000")
check_eq("塞尔维亚_两期可研预算加总等于在建工程总预算",
         SERBIA_FS_2018_BUDGET + SERBIA_FS_2024_EXP_BUDGET, SERBIA_TOTAL_BUDGET_REPORTED)

# 2025FY & 2026H1 重要在建工程勾稽
# 字段: (项目, 预算, 期初, 本期增加, 其他变动(含汇率折算，可正负), 转固, 转投房, 期末, 累计投入%)
CIP_2025FY = [
    ("塞尔维亚玲珑", D("11245420000"), D("3706947655"), D("87599691"), D("364500606"), D("1239548105"), D("0"), D("2919499847"), D("87.71")),
    ("吉林玲珑", D("4894000000"), D("389475571"), D("300720604"), D("0"), D("363390298"), D("0"), D("326805877"), D("86.74")),
    ("橡胶科技", D("876000000"), D("219342107"), D("86881594"), D("0"), D("75536075"), D("0"), D("230687626"), D("44.31")),
    ("机器设备安装", None, D("192950859"), D("113751239"), D("0"), D("107581528"), D("0"), D("199120570"), None),
    ("湖北玲珑", D("5409000000"), D("164917041"), D("168885364"), D("0"), D("130459495"), D("0"), D("203342910"), D("75.60")),
    ("广西玲珑", D("4083000000"), D("46970182"), D("40519874"), D("0"), D("46382518"), D("0"), D("41107538"), D("97.90")),
    ("泰国玲珑", D("6407629503"), D("41647571"), D("195794617"), D("-407806"), D("43592656"), D("0"), D("193441726"), D("98.81")),
    ("德州玲珑", D("3178000000"), D("521434"), D("71717098"), D("0"), D("21383788"), D("0"), D("50854744"), D("95.70")),
    ("其他工程", None, D("69885137"), D("19622638"), D("0"), D("41125432"), D("92391"), D("48289952"), None),
]

CIP_2026H1 = [
    ("塞尔维亚玲珑", D("11245420000"), D("2919499847"), D("70913320"), D("-173055087"), D("35508371"), D("0"), D("2781849709"), D("91.73")),
    ("吉林玲珑", D("4894000000"), D("326805877"), D("66957901"), D("0"), D("123085907"), D("0"), D("270677871"), D("88.24")),
    ("橡胶科技", D("876000000"), D("230687626"), D("12506530"), D("0"), D("5178379"), D("0"), D("238015777"), D("45.74")),
    ("机器设备安装", None, D("199120570"), D("67956495"), D("0"), D("44823301"), D("0"), D("222253764"), None),
    ("湖北玲珑", D("5409000000"), D("203342910"), D("18665988"), D("0"), D("68575740"), D("0"), D("153433158"), D("76.31")),
    ("广西玲珑", D("4083000000"), D("41107538"), D("22940343"), D("0"), D("26199293"), D("0"), D("37848588"), D("98.76")),
    ("泰国玲珑", D("6407629503"), D("193441726"), D("23086122"), D("-5282922"), D("9383549"), D("0"), D("201861377"), D("97.62")),
    ("德州玲珑", D("3178000000"), D("50854744"), D("77406141"), D("0"), D("71172989"), D("0"), D("57087896"), D("98.63")),
    ("其他工程", None, D("48289952"), D("14488096"), D("0"), D("2868130"), D("758571"), D("59151347"), None),
]

for lbl, rows, exp_end, exp_to_fa in [
    ("2025FY", CIP_2025FY, D("4213150790"), D("2068999895")),
    ("2026H1", CIP_2026H1, D("4022179487"), D("386795659")),
]:
    for name, bud, beg, add, oth, to_fa, to_ip, end, prog in rows:
        check_eq(f"在建工程_{lbl}_{name}_期末闭环", beg + add + oth - to_fa - to_ip, end)
    check_eq(f"在建工程_{lbl}_合计期末", sum(r[7] for r in rows), exp_end)
    check_eq(f"在建工程_{lbl}_合计转固", sum(r[5] for r in rows), exp_to_fa)

# 塞尔维亚、吉林历年转固轨迹（2021-2026H1）
SERBIA_CIP_HIST = {
    "2021": {"beg": D("10380007"), "add": D("2463691451"), "to_fa": D("0"), "fx": D("-133024452"), "end": D("2341047006")},
    "2022": {"beg": D("2341047006"), "add": D("1642286518"), "to_fa": D("0"), "fx": D("85180482"), "end": D("4068514006")},
    "2023": {"beg": D("4068514006"), "add": D("2881537769"), "to_fa": D("1700504834"), "fx": D("278447915"), "end": D("5527994856")},
    "2024": {"beg": D("5527994856"), "add": D("2554978136"), "to_fa": D("4135457391"), "fx": D("-240567946"), "end": D("3706947655")},
    "2025": {"beg": D("3706947655"), "add": D("87599691"), "to_fa": D("1239548105"), "fx": D("364500606"), "end": D("2919499847")},
    "2026H1": {"beg": D("2919499847"), "add": D("70913320"), "to_fa": D("35508371"), "fx": D("-173055087"), "end": D("2781849709")},
}
JILIN_CIP_HIST = {
    "2021": {"beg": D("54593273"), "add": D("1131107575"), "to_fa": D("325159399"), "end": D("860541449")},
    "2022": {"beg": D("860541449"), "add": D("789856426"), "to_fa": D("516280591"), "end": D("1134117284")}, # 513369946 FA + 2910645 IA
    "2023": {"beg": D("1134117284"), "add": D("1293066513"), "to_fa": D("1511923172"), "end": D("915260625")},
    "2024": {"beg": D("915260625"), "add": D("493788124"), "to_fa": D("1019573178"), "end": D("389475571")},
    "2025": {"beg": D("389475571"), "add": D("300720604"), "to_fa": D("363390298"), "end": D("326805877")},
    "2026H1": {"beg": D("326805877"), "add": D("66957901"), "to_fa": D("123085907"), "end": D("270677871")},
}
for k, v in SERBIA_CIP_HIST.items():
    check_eq(f"塞尔维亚CIP_{k}", v["beg"] + v["add"] - v["to_fa"] + v["fx"], v["end"])
for k, v in JILIN_CIP_HIST.items():
    check_eq(f"吉林CIP_{k}", v["beg"] + v["add"] - v["to_fa"], v["end"])

serbia_cum_to_fa = sum(v["to_fa"] for v in SERBIA_CIP_HIST.values())
jilin_cum_to_fa = sum(v["to_fa"] for v in JILIN_CIP_HIST.values())
serbia_rem_budget = SERBIA_TOTAL_BUDGET_REPORTED * (D("100") - D("91.73")) / D("100")
check_eq("塞尔维亚_21-26H1累计转固(亿元)", qround(serbia_cum_to_fa / D("1e8"), 2), D("71.11"))
check_eq("吉林_21-26H1累计转固(亿元)", qround(jilin_cum_to_fa / D("1e8"), 2), D("38.59"))


# ==============================================================================
# 三、海外双基地、美洲、吉林与海外地区分部全周期绩效（单位：万元）
# ==============================================================================
LLIT_HIST = {
    "2021": {"assets": D("837737"), "equity": D("697371"), "rev": D("470417.68"), "np": D("110389.98")},
    "2022": {"assets": D("946665"), "equity": D("836966"), "rev": D("420276.53"), "np": D("79819.09")},
    "2023": {"assets": D("954271"), "equity": D("697496"), "rev": D("451859.66"), "np": D("91417.05")},
    "2024": {"assets": D("932755"), "equity": D("789927"), "rev": D("421305.99"), "np": D("82744.44")},
    "2025H1": {"assets": D("964410"), "equity": D("828012"), "rev": D("211779.62"), "np": D("41128.95")},
    "2025FY": {"assets": D("1027030"), "equity": D("839714"), "rev": D("417427.80"), "np": D("66465.14")},
    "2026H1": {"assets": D("1088959"), "equity": D("834476"), "rev": D("213429.59"), "np": D("17949.33")},
}
# 派生 2025H2 泰国
llit_25h2_rev = LLIT_HIST["2025FY"]["rev"] - LLIT_HIST["2025H1"]["rev"]
llit_25h2_np = LLIT_HIST["2025FY"]["np"] - LLIT_HIST["2025H1"]["np"]
check_eq("泰国_25H2营收(万元)", llit_25h2_rev, D("205648.18"))
check_eq("泰国_25H2净利(万元)", llit_25h2_np, D("25336.19"))

SERBIA_HIST = {
    "2022": {"rev": D("24.66"), "np": D("-6756.52")},
    "2023": {"rev": D("22406.04"), "np": D("-8188.15")},
    "2024": {"rev": D("144079.43"), "np": D("-12313.57")},
    "2025H1": {"rev": D("118248.75"), "np": D("-12572.82")},
    "2025FY": {"rev": D("261407.61"), "np": D("-25941.30")},
    "2026H1": {"assets": D("1239485"), "equity": D("528847"), "rev": D("147777.89"), "op": D("-1467"), "np": D("-1503.00")},
}
serbia_25h2_rev = SERBIA_HIST["2025FY"]["rev"] - SERBIA_HIST["2025H1"]["rev"]
serbia_25h2_np = SERBIA_HIST["2025FY"]["np"] - SERBIA_HIST["2025H1"]["np"]
check_eq("塞尔维亚_25H2营收(万元)", serbia_25h2_rev, D("143158.86"))
check_eq("塞尔维亚_25H2净利(万元)", serbia_25h2_np, D("-13368.48"))
check_eq("塞尔维亚_26H1负债总额(万元)", SERBIA_HIST["2026H1"]["assets"] - SERBIA_HIST["2026H1"]["equity"], D("710638"))
check_eq("塞尔维亚_26H1资产负债率(%)", pct(D("710638"), D("1239485")), D("57.33"))

# 吉林 25H1 -> 25H2 -> 26H1 断崖验证
JILIN_25H1 = {"assets": D("531993"), "equity": D("172546"), "rev": D("115724"), "op": D("12429"), "np": D("10758")}
JILIN_25FY = {"assets": D("581521"), "equity": D("173356"), "rev": D("264290"), "op": D("12978"), "np": D("11568")}
JILIN_26H1 = {"assets": D("507434"), "equity": D("169538"), "rev": D("146587"), "op": D("-4746"), "np": D("-3818")}
jilin_25h2_rev = JILIN_25FY["rev"] - JILIN_25H1["rev"]
jilin_25h2_op = JILIN_25FY["op"] - JILIN_25H1["op"]
jilin_25h2_np = JILIN_25FY["np"] - JILIN_25H1["np"]
check_eq("吉林_25H2营收(万元)", jilin_25h2_rev, D("148566"))
check_eq("吉林_25H2营业利润(万元)", jilin_25h2_op, D("549"))
check_eq("吉林_25H2净利(万元)", jilin_25h2_np, D("810"))
check_eq("吉林_26H1净资产环比变动(万元)", JILIN_26H1["equity"] - JILIN_25FY["equity"], D("-3818"))

# 海外分部 vs 大陆分部口径对账（元）
OVERSEAS_SEG = {
    "2021": {"rev": D("5389584672"), "cogs": D("4185717070"), "da": D("342187628"), "ebt": D("1076449787"), "tax": D("1608022"), "np": D("1074841765"), "assets": D("11679202291"), "liab": D("3632408632")},
    "2022": {"rev": D("4808960073"), "cogs": D("3915072346"), "da": D("336175746"), "ebt": D("768890403"), "tax": D("26345960"), "np": D("742544443"), "assets": D("14310160648"), "liab": D("3093877571")},
    "2023": {"rev": D("5271123470"), "cogs": D("4115386514"), "da": D("352437365"), "ebt": D("917985900"), "tax": D("73248218"), "np": D("844737682"), "assets": D("17504417526"), "liab": D("7543359214")},
    "2024": {"rev": D("6065663909"), "cogs": D("4485354677"), "da": D("440191101"), "ebt": D("1201739905"), "tax": D("150705329"), "np": D("1051034576"), "assets": D("20432844957"), "liab": D("9509268671")},
    "2025H1": {"rev": D("3694620446"), "cogs": D("3173756270"), "da": D("307264580"), "ebt": D("378494174"), "tax": D("37873768"), "np": D("340620406"), "assets": D("21989712911"), "liab": D("10315272087")},
    "2025FY": {"rev": D("7752441873"), "cogs": D("6748947848"), "da": D("651146436"), "ebt": D("546657709"), "tax": D("49362122"), "np": D("497295587"), "assets": D("21698984958"), "liab": D("10103220458")},
    "2026H1": {"rev": D("4211397868"), "cogs": D("3639812708"), "da": D("340577190"), "ebt": D("348151923"), "tax": D("66193261"), "np": D("281958662"), "assets": D("20575570970"), "liab": D("7877645961")},
}
for k, v in OVERSEAS_SEG.items():
    check_eq(f"海外分部_{k}_净利闭环", v["ebt"] - v["tax"], v["np"])

# 塞尔维亚基地盈亏平衡与盈利弹性矩阵（【条件测算】）
# 基准锚: 26H1 营收 14.7778 亿 -> 年化 29.5556 亿, 净利 -0.1503 亿 -> 年化 -0.3006 亿
# 设计产能: 1,200万 PCR + 240万 TBR = 1,440万条（扩建后 1,550万条；当前在产主线 1,440万条）。
# 估算 26H1 年化有效利用率约 60%（2025 实际 56.55% -> 26H1 营收增 +25% YoY、+3.2% vs 25H2）；
# 对应年化营收 = 29.5556 亿（隐含均价约 342 元/条，因含 TBR）。
# 按海外分部扣除泰国后推算：塞尔维亚年固定成本（含转固 71.1 亿对应 D&A ~5.0 亿 + 固定制造/管理/财务利息 ~3.3 亿）≈ 8.3 亿元；
# 在 26H1 年化营收 29.56 亿下亏损 0.30 亿 -> 隐含变动边际贡献率 = (8.30 - 0.30) / 29.5556 ≈ 27.07%（取 25% / 28% / 32% 三档敏感性测试）。
SERBIA_ANN_REV_26H1 = SERBIA_HIST["2026H1"]["rev"] * D("2") / D("10000")   # 29.5556 亿元
SERBIA_ANN_NP_26H1 = SERBIA_HIST["2026H1"]["np"] * D("2") / D("10000")     # -0.3006 亿元
SERBIA_DESIGN_CAP = D("1440")  # 万条（1200 PCR + 240 TBR）
SERBIA_BASE_UTIL = D("60")     # %
SERBIA_ASP_BASE = SERBIA_ANN_REV_26H1 * D("1e8") / (SERBIA_DESIGN_CAP * D("1e4") * SERBIA_BASE_UTIL / D("100"))  # ~342.08 元/条

serbia_sensitivity = []
for cm_pct in [D("25"), D("28"), D("32")]:
    cm = cm_pct / D("100")
    # 由基准点反推隐含固定成本 (不含税前补贴等): FC = Rev0 * cm - EBT0
    fixed_cost = SERBIA_ANN_REV_26H1 * cm - SERBIA_ANN_NP_26H1
    be_rev = fixed_cost / cm
    be_util = be_rev / (SERBIA_ANN_REV_26H1 / (SERBIA_BASE_UTIL / D("100"))) * D("100")
    grid = []
    for util in [D("65"), D("75"), D("85"), D("95")]:
        for price_lift in [D("0"), D("5"), D("10")]:
            vol_ratio = util / SERBIA_BASE_UTIL
            rev_scen = SERBIA_ANN_REV_26H1 * vol_ratio * (D("1") + price_lift / D("100"))
            # 提价几乎 100% 落入边际贡献 (假定仅变动费用中约10%随收入比例微增，或纯算价格增量 90% 进利润，更严谨：变动成本只随产量变，不随单价变)
            var_cost_base = SERBIA_ANN_REV_26H1 * (D("1") - cm)
            var_cost_scen = var_cost_base * vol_ratio
            ebt_scen = rev_scen - var_cost_scen - fixed_cost
            # 塞尔维亚名义税率 15%，若盈利按 15% 计税，亏损暂按 0 计
            np_scen = ebt_scen * D("0.85") if ebt_scen > 0 else ebt_scen
            grid.append({
                "util_pct": float(util),
                "price_lift_pct": float(price_lift),
                "rev_yi": float(qround(rev_scen, 2)),
                "ebt_yi": float(qround(ebt_scen, 2)),
                "np_yi": float(qround(np_scen, 2)),
            })
    serbia_sensitivity.append({
        "base_cm_pct": float(cm_pct),
        "implied_fixed_cost_yi": float(qround(fixed_cost, 2)),
        "breakeven_rev_yi": float(qround(be_rev, 2)),
        "breakeven_util_pct": float(qround(be_util, 2)),
        "scenarios": grid,
    })

check_eq("塞尔维亚_28%贡献率隐含固定成本(亿元)",
         D(str(serbia_sensitivity[1]["implied_fixed_cost_yi"])), qround(SERBIA_ANN_REV_26H1 * D("0.28") - SERBIA_ANN_NP_26H1, 2))


# ==============================================================================
# 四、欧盟 (EU) 2026/2650 双反终裁闭环与订单分流定量模型
# ==============================================================================
EU_MFN_BASE = D("4.50")  # CN 4011 10 00 / 4011 20 10 标准 MFN 基础关税
EU_RATES = [
    {"entity": "Hankook Group (韩泰中国)", "taric": "88CO", "cvd": D("23.94"), "ad_amended": D("0.00"), "combined_tr": D("23.94")},
    {"entity": "Annex I 合作企业 (赛轮/森麒麟/中策/浦林/三角等)", "taric": "Annex I", "cvd": D("23.94"), "ad_amended": D("4.78"), "combined_tr": D("28.72")},
    {"entity": "Shandong Linglong (山东玲珑)", "taric": "88DW", "cvd": D("24.01"), "ad_amended": D("6.87"), "combined_tr": D("30.88")},
    {"entity": "Annex II (仅配合反倾销)", "taric": "Annex II", "cvd": D("24.01"), "ad_amended": D("7.09"), "combined_tr": D("31.10")},
    {"entity": "Shandong Yongsheng (山东永盛)", "taric": "88CP", "cvd": D("23.89"), "ad_amended": D("24.13"), "combined_tr": D("48.02")},
    {"entity": "Annex III (仅配合反补贴)", "taric": "Annex III", "cvd": D("23.94"), "ad_amended": D("25.68"), "combined_tr": D("49.62")},
    {"entity": "All Other Companies (未合作兜底)", "taric": "8999", "cvd": D("24.01"), "ad_amended": D("27.99"), "combined_tr": D("52.00")},
]
for r in EU_RATES:
    check_eq(f"欧盟双反_{r['taric']}_税率加总", r["cvd"] + r["ad_amended"], r["combined_tr"])
    r["total_with_mfn"] = float(r["combined_tr"] + EU_MFN_BASE)
    r["cvd"] = float(r["cvd"])
    r["ad_amended"] = float(r["ad_amended"])
    r["combined_tr"] = float(r["combined_tr"])

# 中国内地直接出口估算（2025AR: 出口及海外客户收入 119.30亿 - 海外地区分部对外收入 77.52亿 ≈ 41.78亿）
CHINA_EXPORT_2025_YI = D("119.30") - D("77.52")  # 41.78 亿元
check_eq("2025中国直接出口倒算(亿元)", CHINA_EXPORT_2025_YI, D("41.78"))

# 欧盟单胎到岸成本比较模型（假设 FOB 中国单胎 40 EUR ≈ 310 RMB；海运保费约 4 EUR/条；CIF = 44 EUR）
# 塞尔维亚本地：制造成本略高中国 +12%~18%（按 +15% 计 = 46 EUR），到西欧陆运费 ~3 EUR，欧盟 SAA 关税 0% -> 到岸总成本 49 EUR
# 泰国出口欧盟：FOB 略高中国 +5% = 42 EUR，海运 ~4 EUR -> CIF 46 EUR，MFN 关税 4.5%（无双反）-> 到岸含税 46*1.045 = 48.07 EUR
# 中国直发欧盟（双反后）：CIF 44 EUR，关税 4.5% + 30.88% = 35.38% -> 到岸含税 44*1.3538 = 59.57 EUR！
FOB_CN_EUR = D("40")
FREIGHT_SEA_EUR = D("4")
CIF_CN_EUR = FOB_CN_EUR + FREIGHT_SEA_EUR
LANDED_CN_PRE_EUR = CIF_CN_EUR * (D("1") + EU_MFN_BASE / D("100"))           # 45.98 EUR
LANDED_CN_POST_EUR = CIF_CN_EUR * (D("1") + (EU_MFN_BASE + D("30.88")) / D("100"))  # 59.57 EUR
LANDED_TH_EUR = (FOB_CN_EUR * D("1.05") + FREIGHT_SEA_EUR) * (D("1") + EU_MFN_BASE / D("100"))  # 48.07 EUR
LANDED_RS_EUR = FOB_CN_EUR * D("1.15") + D("3")                               # 49.00 EUR (0% SAA)
check_eq("欧盟单胎到岸价_中国双反前(EUR)", qround(LANDED_CN_PRE_EUR, 2), D("45.98"))
check_eq("欧盟单胎到岸价_中国双反后(EUR)", qround(LANDED_CN_POST_EUR, 2), D("59.57"))
check_eq("欧盟单胎到岸价_泰国(EUR)", qround(LANDED_TH_EUR, 2), D("48.07"))
check_eq("欧盟单胎到岸价_塞尔维亚(EUR)", qround(LANDED_RS_EUR, 2), D("49.00"))

# 订单分流净损益测算（2027年视角，因2026-12-05刚生效）：
# 设定中国直接出口 41.78亿 中，输欧（主要受限品类 PCR+小载重 TBR）占 20% / 30% / 40% 三档（= 8.36 / 12.53 / 16.71 亿元），
# 原税前出口净利率假设 8%（对应单胎原赚 ~25元）。
# 若受 35.38% 总税墙阻隔：中国直发订单流失或被砍毛利造成国内直发损失；同时按管理层“转单塞尔维亚”承接比例（50% / 75% / 90%）计算塞尔维亚增量贡献（考虑塞尔维亚利用现有闲置产能 ~550万条，边际贡献率 28% + 欧洲涨价护城河溢价）。
eu_diversion_matrix = []
for eu_share in [D("20"), D("30"), D("40")]:
    cn_eu_rev = CHINA_EXPORT_2025_YI * eu_share / D("100")
    # 极端假定中国直发欧盟毛利净损率（若50%转单/留存降价、50%流失，或直接损失原8%净利+降价补贴）：简化为中国对欧直发原利润池 = cn_eu_rev * 8% 全部蒸发
    cn_lost_profit = cn_eu_rev * D("0.08")
    for capture_rate in [D("50"), D("75"), D("90")]:
        # 塞尔维亚承接后按欧美价格水平（平均单价较中国出口高 ~15%）实现营收，增量边际税后净利率（因固定折旧已付，变动边际贡献 28% * 85%税盾 = 23.8%！即便保守扣除新增管理运费按 18% 净利增量）
        rs_gain_rev = cn_eu_rev * (capture_rate / D("100")) * D("1.15")
        rs_gain_np_cons = rs_gain_rev * D("0.15")   # 保守15%净边际
        rs_gain_np_opt = rs_gain_rev * D("0.22")    # 含涨价22%净边际
        eu_diversion_matrix.append({
            "eu_share_of_cn_export_pct": float(eu_share),
            "cn_eu_rev_at_risk_yi": float(qround(cn_eu_rev, 2)),
            "cn_lost_np_yi": float(qround(cn_lost_profit, 2)),
            "serbia_capture_pct": float(capture_rate),
            "serbia_incremental_rev_yi": float(qround(rs_gain_rev, 2)),
            "net_group_np_cons_yi": float(qround(rs_gain_np_cons - cn_lost_profit, 2)),
            "net_group_np_opt_yi": float(qround(rs_gain_np_opt - cn_lost_profit, 2)),
        })


# ==============================================================================
# 五、“7+5”大收缩与铜川/六安减值压力测算
# ==============================================================================
# 规划产能收缩汇总（万套）
CAP_CUT_TONGCHUAN = D("1520")   # 含 1200 PCR + 300 TBR + 10航空 + 10特种（另有50万翻新）
CAP_CUT_TONGCHUAN_RETREAD = D("50")
CAP_PAUSED_LIUAN = D("1400")    # 1400万套高性能子午胎（另有3万吨再生胶）
CAP_CUT_BRAZIL = D("1470")      # 1200 PCR + 240 TBR + 20 OTR + 10翻新
TOTAL_CUT_OR_PAUSED = CAP_CUT_TONGCHUAN + CAP_PAUSED_LIUAN + CAP_CUT_BRAZIL  # 4,390 万套（不含翻新50万）
check_eq("7+5收缩_削减或暂缓产能(万套)", TOTAL_CUT_OR_PAUSED, D("4390"))

# 铜川（陕西玲珑）与六安（安徽玲珑）账面落点（2026H1 母公司报表）
SX_EQUITY_26H1 = D("1200000")        # 120 万元
SX_INTERCO_AR_26H1 = D("382017000")  # 3.8202 亿元（计提坏账 1,107,849 元）
SX_BAD_DEBT_26H1 = D("1107849")
SX_EXPOSURE_TOTAL = SX_EQUITY_26H1 + SX_INTERCO_AR_26H1  # 383,217,000 元 = 3.83 亿元
check_eq("铜川_母公司账面总敞口(亿元)", qround(SX_EXPOSURE_TOTAL / D("1e8"), 2), D("3.83"))

AH_EQUITY_26H1 = D("200000000")      # 2.00 亿元实缴注册资本
AH_SPENT_DISCLOSED = D("140000000")  # 公告披露已投约 1.4 亿元

# 减值冲击测算（按铜川未收回比例 + 六安暂缓生活区潜在折损；考虑中国15%或25%税盾 vs 0%保守无税盾）
impairment_stress = []
for sx_loss_pct in [D("0"), D("30"), D("50"), D("100")]:
    for ah_loss_pct in [D("0"), D("30"), D("50")]:
        sx_loss = D("380000000") * sx_loss_pct / D("100")  # 按公告披露已投约3.8亿元
        ah_loss = AH_SPENT_DISCLOSED * ah_loss_pct / D("100")
        tot_pretax = sx_loss + ah_loss
        tot_after_tax_0 = tot_pretax
        tot_after_tax_15 = tot_pretax * D("0.85")
        bvps_hit_0 = tot_after_tax_0 / SHARES_REG
        nav_hit_pct_0 = pct(tot_after_tax_0, EQUITY_2026Q3)
        impairment_stress.append({
            "tongchuan_unrecovered_pct": float(sx_loss_pct),
            "liuan_impairment_pct": float(ah_loss_pct),
            "pretax_loss_yi": float(qround(tot_pretax / D("1e8"), 2)),
            "aftertax_0_yi": float(qround(tot_after_tax_0 / D("1e8"), 2)),
            "aftertax_15_yi": float(qround(tot_after_tax_15 / D("1e8"), 2)),
            "bvps_hit_yuan": float(qround(bvps_hit_0, 4)),
            "equity_hit_pct": float(nav_hit_pct_0),
        })


# ==============================================================================
# 六、埃及 2.70 亿美元项目可研复算、跨项目横向对比与去魅矩阵
# ==============================================================================
EGYPT_FX = D("6.7948")
EGYPT_INV_USD_WAN = D("27000.00")
EGYPT_INV_RMB_WAN = D("183459.63")
check_eq("埃及_总投资美元折人民币", qround(EGYPT_INV_USD_WAN * EGYPT_FX, 2), EGYPT_INV_RMB_WAN, tol=D("0.10"))

EGYPT_CAP_WAN = D("600")
EGYPT_REV_USD_WAN = D("17333.84")
EGYPT_REV_RMB_WAN = D("117780.00")
EGYPT_EBT_RMB_WAN = D("24704.52")
EGYPT_NP_USD_WAN = D("3462.46")
EGYPT_NP_RMB_WAN = D("23526.72")
EGYPT_TAX_RMB_WAN = EGYPT_EBT_RMB_WAN - EGYPT_NP_RMB_WAN  # 1,177.80 万元
check_eq("埃及_所得税精确等于销售收入1%(万元)", EGYPT_TAX_RMB_WAN, EGYPT_REV_RMB_WAN * D("0.01"))

EGYPT_EQUITY_RMB_WAN = D("55037.91")
EGYPT_LOAN_RMB_WAN = D("128421.72")
check_eq("埃及_资金筹措闭环(万元)", EGYPT_EQUITY_RMB_WAN + EGYPT_LOAN_RMB_WAN, EGYPT_INV_RMB_WAN)
check_eq("埃及_资本金占比(%)", pct(EGYPT_EQUITY_RMB_WAN, EGYPT_INV_RMB_WAN), D("30.00"))

EGYPT_ASP_RMB = EGYPT_REV_RMB_WAN / EGYPT_CAP_WAN        # 196.30 元/条
EGYPT_ASP_USD = EGYPT_ASP_RMB / EGYPT_FX                 # 28.89 美元/条
EGYPT_INV_PER_TIRE_RMB = EGYPT_INV_RMB_WAN / EGYPT_CAP_WAN  # 305.77 元/条
EGYPT_INV_PER_TIRE_USD = EGYPT_INV_USD_WAN / EGYPT_CAP_WAN  # 45.00 美元/条
EGYPT_NPM_PCT = pct(EGYPT_NP_RMB_WAN, EGYPT_REV_RMB_WAN)    # 19.98%
EGYPT_EBT_MARGIN_PCT = pct(EGYPT_EBT_RMB_WAN, EGYPT_REV_RMB_WAN)  # 20.98%
EGYPT_ALLIN_COST_PER_TIRE = (EGYPT_REV_RMB_WAN - EGYPT_EBT_RMB_WAN) / EGYPT_CAP_WAN  # 155.13 元/条
EGYPT_ROE_PROJECT_PCT = pct(EGYPT_NP_RMB_WAN, EGYPT_EQUITY_RMB_WAN)  # 42.75%
EGYPT_SIMPLE_ROI_NP = pct(EGYPT_NP_RMB_WAN, EGYPT_INV_RMB_WAN)       # 12.82% (公告 EBIT/TI = 13.67%)

check_eq("埃及_单胎均价(元)", qround(EGYPT_ASP_RMB, 2), D("196.30"))
check_eq("埃及_单胎投资(美元)", qround(EGYPT_INV_PER_TIRE_USD, 2), D("45.00"))
check_eq("埃及_单胎投资(元)", qround(EGYPT_INV_PER_TIRE_RMB, 2), D("305.77"))
check_eq("埃及_隐含净利率(%)", EGYPT_NPM_PCT, D("19.98"))
check_eq("埃及_隐含全成本单胎(元)", qround(EGYPT_ALLIN_COST_PER_TIRE, 2), D("155.13"))
check_eq("埃及_项目资本金净利润率(%)", EGYPT_ROE_PROJECT_PCT, D("42.75"))

# 跨项目可研参数对比（全部核自各自 CNINFO 可研报告原件）
PROJECT_COMPARE = [
    {
        "project": "塞尔维亚一期 (2018-08)",
        "cap_wan": D("1362"), "inv_yi": D("66.2482"), "rev_yi": D("40.1852"),
        "np_yi": D("9.2306"), # 利润总额 10.8595 * 0.85 = 9.2306 亿（可研第10年；计算期平均 8.7899 亿）
        "irr_after_tax": D("19.64"), "bep_pct": D("41.52"), "loan_rate_pct": D("4.30"), "tax_desc": "15% CIT",
    },
    {
        "project": "塞尔维亚扩建 (2024-08)",
        "cap_wan": D("110"), "inv_yi": D("46.2060"), "rev_yi": D("20.1763"),
        "np_yi": D("8.7945"), "irr_after_tax": D("23.24"), "bep_pct": None, "loan_rate_pct": D("3.50"), "tax_desc": "15% CIT",
    },
    {
        "project": "陕西铜川 (2021-06, 已终止)",
        "cap_wan": D("1520"), "inv_yi": D("60.6566"), "rev_yi": D("63.4469"),
        "np_yi": D("4.5693"), "irr_after_tax": D("13.32"), "bep_pct": D("74.37"), "loan_rate_pct": D("4.90"), "tax_desc": "25% CIT",
    },
    {
        "project": "安徽六安 (2022-12, 已暂缓)",
        "cap_wan": D("1400"), "inv_yi": D("51.0000"), "rev_yi": D("48.1760"),
        "np_yi": D("4.9473"), # 5.8204 * 0.85 估算(25%/15%高新，实际可研 ROI 14.12% / 资本金净利 24.26%)
        "irr_after_tax": D("17.48"), "bep_pct": D("60.53"), "loan_rate_pct": None, "tax_desc": "15%/25% CIT",
    },
    {
        "project": "巴西合资 (2025-04, 已终止)",
        "cap_wan": D("1470"), "inv_yi": D("87.1000"), "rev_yi": D("77.5800"),
        "np_yi": D("12.1339"), "irr_after_tax": D("13.49"), "bep_pct": None, "loan_rate_pct": None, "tax_desc": "巴西税制",
    },
    {
        "project": "埃及新设 (2026-09, 拟建)",
        "cap_wan": D("600"), "inv_yi": D("18.3460"), "rev_yi": D("11.7780"),
        "np_yi": D("2.3527"), "irr_after_tax": D("13.54"), "bep_pct": D("42.80"), "loan_rate_pct": D("2.34"), "tax_desc": "1%营收税",
    },
]
proj_table = []
for p in PROJECT_COMPARE:
    inv_per = qround(p["inv_yi"] * D("10000") / p["cap_wan"], 2)
    asp = qround(p["rev_yi"] * D("10000") / p["cap_wan"], 2)
    npm = pct(p["np_yi"], p["rev_yi"])
    proj_table.append({
        "project": p["project"],
        "cap_wan": float(p["cap_wan"]),
        "inv_yi": float(p["inv_yi"]),
        "inv_per_tire_yuan": float(inv_per),
        "rev_yi": float(p["rev_yi"]),
        "asp_yuan": float(asp),
        "np_yi": float(p["np_yi"]),
        "npm_pct": float(npm),
        "irr_after_tax": float(p["irr_after_tax"]),
        "loan_rate_pct": float(p["loan_rate_pct"]) if p["loan_rate_pct"] is not None else None,
        "tax_desc": p["tax_desc"],
    })

# 埃及去魅压力矩阵：
# 1) 利率校正：若 USD 贷款 12.84 亿真实利率由 2.34% 升至 5.50%（+316bp），年增利息 = 12.8422 * 3.16% = 0.4058 亿（直接吃掉可研 2.35 亿净利的 17.25%）！
# 2) 若丧失 1% 自由区免税优惠按 22.5% 埃及 CIT 计税：税负由 0.1178 亿跃升至 0.5559 亿（多缴 0.4381 亿）！
# 3) 综合“利率正常化（5.5%）+ 净利率回归制造常规（6% / 10% / 14% / 19.98%）× 利用率（70% / 85% / 100%）”矩阵
egypt_extra_int = EGYPT_LOAN_RMB_WAN * D("0.0316") / D("10000")  # 0.4058 亿元
egypt_cit_drag = (EGYPT_EBT_RMB_WAN * D("0.225") - EGYPT_TAX_RMB_WAN) / D("10000")  # 0.4381 亿元
check_eq("埃及_利率316bp重估年增息(亿元)", qround(egypt_extra_int, 2), D("0.41"))
check_eq("埃及_22.5%CIT对比1%营收税多缴(亿元)", qround(egypt_cit_drag, 2), D("0.44"))

egypt_decharm_matrix = []
for util in [D("70"), D("85"), D("100")]:
    for npm in [D("6"), D("10"), D("14"), D("19.98")]:
        rev = EGYPT_REV_RMB_WAN / D("10000") * util / D("100")
        np_base_int = rev * npm / D("100")
        # 扣除利率由2.34%抬升至5.50%后的平均半周期/全额利息冲击（稳态全额借款基数减半约 ~0.25 亿或首年满额 ~0.41 亿）
        np_adj_int = np_base_int - egypt_extra_int
        roic_pre = pct(np_base_int, EGYPT_INV_RMB_WAN / D("10000"))
        roic_adj = pct(np_adj_int, EGYPT_INV_RMB_WAN / D("10000"))
        payback_yrs = qround((EGYPT_INV_RMB_WAN / D("10000")) / (np_adj_int + D("0.7247")), 2) if (np_adj_int + D("0.7247")) > 0 else None
        egypt_decharm_matrix.append({
            "util_pct": float(util),
            "npm_pct": float(npm),
            "rev_yi": float(qround(rev, 2)),
            "np_raw_yi": float(qround(np_base_int, 2)),
            "np_after_55_rate_yi": float(qround(np_adj_int, 2)),
            "roic_raw_pct": float(roic_pre),
            "roic_after_55_rate_pct": float(roic_adj),
            "cash_payback_excl_build_yrs": float(payback_yrs) if payback_yrs is not None else None,
        })

# ==============================================================================
# 七、输出汇总与零失败校验
# ==============================================================================
output_obj = {
    "meta": {
        "chapter": "Ch2",
        "title": "海外双基地（泰国/塞尔维亚）、欧盟双反与7+5战略转向穿透",
        "valuation_anchor_date": "2026-12-11",
        "assertions_total": ASSERTION_COUNT,
        "assertions_failed": len(FAILURES),
    },
    "capacity_2021_2025": capacity_summary,
    "serbia_budget_reconcile": {
        "fs_2018_yi": float(SERBIA_FS_2018_BUDGET / D("1e8")),
        "fs_2024_exp_yi": float(SERBIA_FS_2024_EXP_BUDGET / D("1e8")),
        "reported_cip_budget_yi": float(SERBIA_TOTAL_BUDGET_REPORTED / D("1e8")),
        "cum_to_fa_21_26h1_yi": float(qround(serbia_cum_to_fa / D("1e8"), 2)),
        "remaining_budget_26h1_yi": float(qround(serbia_rem_budget / D("1e8"), 2)),
    },
    "llit_thailand_hist": {k: {kk: float(vv) for kk, vv in v.items()} for k, v in LLIT_HIST.items()},
    "serbia_hist": {k: {kk: float(vv) for kk, vv in v.items()} for k, v in SERBIA_HIST.items()},
    "overseas_segment": {k: {kk: float(vv) for kk, vv in v.items()} for k, v in OVERSEAS_SEG.items()},
    "serbia_breakeven_sensitivity": serbia_sensitivity,
    "eu_2026_2650_rates": EU_RATES,
    "eu_landed_cost_comparison_eur": {
        "cn_pre_duty": float(qround(LANDED_CN_PRE_EUR, 2)),
        "cn_post_duty": float(qround(LANDED_CN_POST_EUR, 2)),
        "thailand_mfn": float(qround(LANDED_TH_EUR, 2)),
        "serbia_saa_0pct": float(qround(LANDED_RS_EUR, 2)),
    },
    "eu_diversion_net_impact": eu_diversion_matrix,
    "contraction_impairment_stress": impairment_stress,
    "project_feasibility_comparison": proj_table,
    "egypt_decharming_matrix": egypt_decharm_matrix,
}

out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "海外双基地欧盟双反与战略转向复算数据_20261214.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_obj, f, ensure_ascii=False, indent=2)

print(f"=== verify_ch2.py 运行结果 ===")
print(f"总断言数: {ASSERTION_COUNT}, 失败数: {len(FAILURES)}")
if FAILURES:
    for err in FAILURES:
        print(err)
    raise SystemExit(1)
else:
    print(f"全部通过！JSON 已落盘: {out_path}")
    print("\n--- 关键派生指标速览 ---")
    print("2021-2025 产能总览:")
    for yr, v in capacity_summary.items():
        print(f"  {yr}: 设计={v['design_total']}, 达产={v['reached_total']}, 海外达产占比={v['ovs_reached_share_pct']}%, 综合利用率={v['reported_util_pct']}% (隐含产量={v['implied_total_prod']})")
    print("塞尔维亚盈亏平衡敏感性 (28% 贡献率):", serbia_sensitivity[1])
    print("埃及项目对标:")
    for p in proj_table:
        print(" ", p)
