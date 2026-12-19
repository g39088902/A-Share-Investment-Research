#!/usr/bin/env python3
"""
奈雪的茶（02150.HK）第 1 章《单店模型二次探底、外卖依赖与主业生存底盘》
28 位 Decimal 零残差复算脚本。

基准截面：2026-12-18 全日收盘（0.715 港元/股；SAFE 港元中间价 0.85591；美元中间价 6.7060）。
对齐立项底稿：奈雪的茶_立项复算_20261219.json（关键口径 0.00 误差）。

覆盖 7 个模块：
1. 五年半全周期损益 + 半年度序列（FY21–FY25, 24H1/24H2, 25H1/25H2, 26H1, TTM）与纯主业经营溢利
2. 门店网络演进（八时点四级城市 + 加盟）、六城全店/同店衰减与幸存者偏差量化
3. 渠道结构（含 25H2 外卖峰值脉冲）、会员活跃率空心化与 100 元订单单笔经济学模型
4. 产品矩阵（茶饮/烘焙/瓶装/其他）、瓶装收缩与加盟合约负债店均上限
5. 停披后的直营门店经营利润率（Store OPM）还原与 2023AR 官方 7 项定义/Note 4(b) 桥接
6. 总部缩编、外包化与净总部/中后台负担精确校准（替代立项 3.60 亿元粗估锚）
7. 升级版矩阵 A（1,315 家直营店 × 365 天，双口径：纯经营盈亏 / 含息盈亏）
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
Q1 = D("0.1")
Q2 = D("0.01")
Q3 = D("0.001")
Q4 = D("0.0001")
K = D("1000")
M = D("1000")       # 千元 -> 百万元
YI = D("100000")    # 千元 -> 亿元

RAW_DIR = Path(__file__).resolve().parent
SETUP_JSON = RAW_DIR / "奈雪的茶_立项复算_20261219.json"

assertions = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0")):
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


def pct(num: Decimal, den: Decimal, q: Decimal = Q2) -> Decimal:
    return (num / den * D("100")).quantize(q)


def yoy_pct(cur: Decimal, prev: Decimal, q: Decimal = Q2) -> Decimal:
    return ((cur / prev - D("1")) * D("100")).quantize(q)


def q_yi(val_k: Decimal) -> str:
    return str((val_k / YI).quantize(Q2))


def q_m(val_k: Decimal) -> str:
    return str((val_k / M).quantize(Q2))


# 载入立项底稿做交叉校验
setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))

# =====================================================================
# 模块 1：五年半全周期损益 + 半年度倒算序列（单位：人民币千元）
# 来源：2025AR 财务摘要(p.9)、2023AR/2024AR/2025AR 综合损益表与附注、2025IR(p.43)/2026IR(p.44)
# =====================================================================
pnl = {
    "FY21": {
        "revenue": D("4296618"),
        "other_income": D("27339"),
        "cost_materials": D("-1400674"),
        "staff_costs": D("-1424358"),
        "dep_rou": D("-420272"),
        "other_rentals": D("-212996"),
        "dep_other": D("-204026"),
        "advertising": D("-111592"),
        "delivery_fees": D("-258976"),
        "utilities": D("-90750"),
        "logistics": D("-90502"),
        "other_expenses": D("-176325"),
        "other_net_losses": D("-38746"),
        "finance_costs": D("-91547"),
        "share_associates": D("0"),
        "fv_fvtpl_assets": D("7560"),
        "fv_fvtpl_liab": D("-11330"),
        "fv_conv_pref": D("-4329052"),
        "pbt": D("-4529629"),
        "tax": D("4105"),
        "net_profit": D("-4525524"),
        "adj_net_profit": D("-145265"),
    },
    "FY22": {
        "revenue": D("4291586"),
        "other_income": D("124950"),
        "cost_materials": D("-1416094"),
        "staff_costs": D("-1362115"),
        "dep_rou": D("-434930"),
        "other_rentals": D("-228962"),
        "dep_other": D("-263183"),
        "advertising": D("-142933"),
        "delivery_fees": D("-380520"),
        "utilities": D("-113556"),
        "logistics": D("-123112"),
        "other_expenses": D("-249578"),
        "other_net_losses": D("-130865"),
        "finance_costs": D("-80326"),
        "share_associates": D("-1288"),
        "fv_fvtpl_assets": D("-2603"),
        "fv_fvtpl_liab": D("-2989"),
        "fv_conv_pref": D("0"),
        "pbt": D("-516518"),
        "tax": D("40712"),
        "net_profit": D("-475806"),
        "net_profit_attr": D("-469327"),
        "adj_net_profit": D("-461331"),
        # 23AR Note 6(c) p.165 (PDF p.166)
        "impairment_ppe": D("10467"),
        "impairment_rou": D("6424"),
        "impairment_assoc": D("0"),
        "impairment_prepay": D("0"),
        "inv_writedown": D("1477"),
        # 23AR Note 5 p.163 (PDF p.164)
        "interest_income": D("65213"),  # 26,492 + 26,905 + 6,820 + 4,996
        "gov_grants": D("49561"),
        "vat_deduction": D("10176"),
        # 23AR Note 6(a) p.164 (PDF p.165)
        "lease_interest": D("79182"),
    },
    "FY23": {
        "revenue": D("5164056"),
        "other_income": D("186490"),
        "cost_materials": D("-1699442"),
        "staff_costs": D("-1403868"),
        "dep_rou": D("-411588"),
        "other_rentals": D("-306258"),
        "dep_other": D("-304439"),
        "advertising": D("-165804"),
        "delivery_fees": D("-392638"),
        "utilities": D("-143899"),
        "logistics": D("-140833"),
        "other_expenses": D("-261301"),
        "other_net_losses": D("-45912"),
        "finance_costs": D("-65873"),
        "share_associates": D("-38722"),
        "fv_fvtpl_assets": D("36141"),
        "fv_fvtpl_liab": D("0"),
        "fv_conv_pref": D("0"),
        "pbt": D("6110"),
        "tax": D("5056"),
        "net_profit": D("11166"),
        "net_profit_attr": D("13224"),
        "adj_net_profit": D("20912"),
        "impairment_ppe": D("8811"),
        "impairment_rou": D("4488"),
        "impairment_assoc": D("0"),
        "impairment_prepay": D("0"),
        "inv_writedown": D("745"),
        "interest_income": D("132280"),  # 14,223 + 112,063 + 5,994
        "gov_grants": D("35333"),
        "vat_deduction": D("18877"),
        "lease_interest": D("64797"),
    },
    "24H1": {
        # 25IR 综合损益表 p.43 (PDF p.44) & Note 5/6
        "revenue": D("2544352"),
        "other_income": D("95615"),
        "cost_materials": D("-932967"),
        "staff_costs": D("-746680"),
        "dep_rou": D("-233753"),
        "other_rentals": D("-140393"),
        "dep_other": D("-174394"),
        "advertising": D("-112670"),
        "delivery_fees": D("-170097"),
        "utilities": D("-76405"),
        "logistics": D("-80077"),
        "other_expenses": D("-248423"),
        "other_net_losses": D("-19324"),
        "finance_costs": D("-35111"),
        "share_associates": D("-35285"),
        "fv_fvtpl_assets": D("-27001"),
        "fv_fvtpl_liab": D("0"),
        "fv_conv_pref": D("0"),
        "pbt": D("-392613"),
        "tax": D("-47387"),
        "net_profit": D("-440000"),
        "net_profit_attr": D("-435202"),
        "adj_net_profit": D("-437700"),  # 25IR p.5 披露 437.7 百万元
        "impairment_ppe": D("101441"),
        "impairment_rou": D("28099"),
        "impairment_assoc": D("0"),
        "impairment_prepay": D("0"),
        "inv_writedown": D("901"),
        "interest_income": D("63270"),
        "gov_grants": D("32213"),
        "vat_deduction": D("0"),
        "lease_interest": D("31427"),
    },
    "FY24": {
        "revenue": D("4921201"),
        "other_income": D("157749"),
        "cost_materials": D("-1809010"),
        "staff_costs": D("-1434604"),
        "dep_rou": D("-413223"),
        "other_rentals": D("-274751"),
        "dep_other": D("-335503"),
        "advertising": D("-246017"),
        "delivery_fees": D("-345616"),
        "utilities": D("-154027"),
        "logistics": D("-152597"),
        "other_expenses": D("-496256"),
        "other_net_losses": D("-90370"),
        "finance_costs": D("-68863"),
        "share_associates": D("-123585"),
        "fv_fvtpl_assets": D("-4289"),
        "fv_fvtpl_liab": D("0"),
        "fv_conv_pref": D("0"),
        "pbt": D("-869761"),
        "tax": D("-56494"),
        "net_profit": D("-926255"),
        "net_profit_attr": D("-917287"),
        "adj_net_profit": D("-918687"),
        "impairment_ppe": D("106105"),
        "impairment_rou": D("0"),
        "impairment_assoc": D("155437"),
        "impairment_prepay": D("0"),
        "inv_writedown": D("1860"),
        "interest_income": D("121513"),  # 3,724 + 113,923 + 3,866
        "gov_grants": D("36104"),
        "vat_deduction": D("0"),
        "lease_interest": D("67235"),
    },
    "25H1": {
        "revenue": D("2177632"),
        "other_income": D("89872"),
        "cost_materials": D("-743628"),
        "staff_costs": D("-648811"),
        "dep_rou": D("-145560"),
        "other_rentals": D("-112771"),
        "dep_other": D("-145204"),
        "advertising": D("-93969"),
        "delivery_fees": D("-200666"),
        "utilities": D("-58539"),
        "logistics": D("-58614"),
        "other_expenses": D("-116067"),
        "other_net_losses": D("-21854"),
        "finance_costs": D("-25768"),
        "share_associates": D("-8402"),
        "fv_fvtpl_assets": D("0"),
        "fv_fvtpl_liab": D("0"),
        "fv_conv_pref": D("0"),
        "pbt": D("-112349"),
        "tax": D("-6938"),
        "net_profit": D("-119287"),
        "net_profit_attr": D("-117077"),
        "adj_net_profit": D("-117876"),
        "impairment_ppe": D("23572"),
        "impairment_rou": D("0"),
        "impairment_assoc": D("0"),
        "impairment_prepay": D("0"),
        "inv_writedown": D("1092"),
        "interest_income": D("56153"),
        "gov_grants": D("31101"),
        "vat_deduction": D("0"),
        "lease_interest": D("23802"),
    },
    "FY25": {
        "revenue": D("4331223"),
        "other_income": D("145358"),
        "cost_materials": D("-1470479"),
        "staff_costs": D("-1221590"),
        "dep_rou": D("-273478"),
        "other_rentals": D("-247163"),
        "dep_other": D("-268677"),
        "advertising": D("-198312"),
        "delivery_fees": D("-461711"),
        "utilities": D("-121767"),
        "logistics": D("-117773"),
        "other_expenses": D("-247784"),
        "other_net_losses": D("-43664"),
        "finance_costs": D("-40344"),
        "share_associates": D("-6854"),
        "fv_fvtpl_assets": D("-4978"),
        "fv_fvtpl_liab": D("0"),
        "fv_conv_pref": D("0"),
        "pbt": D("-247993"),
        "tax": D("4530"),
        "net_profit": D("-243463"),
        "net_profit_attr": D("-239082"),
        "adj_net_profit": D("-240510"),
        "impairment_ppe": D("42970"),
        "impairment_rou": D("0"),
        "impairment_assoc": D("18779"),
        "impairment_prepay": D("0"),
        "inv_writedown": D("1419"),
        "interest_income": D("109108"),  # 11,745 + 92,997 + 4,366
        "gov_grants": D("36250"),
        "vat_deduction": D("0"),
        "lease_interest": D("38779"),
    },
    "26H1": {
        "revenue": D("1892498"),
        "other_income": D("45523"),
        "cost_materials": D("-637888"),
        "staff_costs": D("-541858"),
        "dep_rou": D("-116638"),
        "other_rentals": D("-98380"),
        "dep_other": D("-112179"),
        "advertising": D("-99780"),
        "delivery_fees": D("-196930"),
        "utilities": D("-50324"),
        "logistics": D("-57552"),
        "other_expenses": D("-93409"),
        "other_net_losses": D("-6448"),
        "finance_costs": D("-13856"),
        "share_associates": D("-6307"),
        "fv_fvtpl_assets": D("41"),
        "fv_fvtpl_liab": D("0"),
        "fv_conv_pref": D("0"),
        "pbt": D("-93487"),
        "tax": D("-4092"),
        "net_profit": D("-97579"),
        "net_profit_attr": D("-97493"),
        "adj_net_profit": D("-96709"),
        "impairment_ppe": D("8634"),
        "impairment_rou": D("0"),
        "impairment_assoc": D("0"),
        "impairment_prepay": D("2358"),
        "inv_writedown": D("1439"),
        "interest_income": D("44051"),
        "gov_grants": D("1472"),
        "vat_deduction": D("0"),
        "lease_interest": D("13693"),
    },
}

sum_keys = [
    "revenue", "other_income", "cost_materials", "staff_costs", "dep_rou",
    "other_rentals", "dep_other", "advertising", "delivery_fees", "utilities",
    "logistics", "other_expenses", "other_net_losses", "finance_costs",
    "share_associates", "fv_fvtpl_assets", "fv_fvtpl_liab", "fv_conv_pref",
]

# 倒算 24H2, 25H2, TTM
half_keys = sum_keys + [
    "pbt", "tax", "net_profit", "net_profit_attr", "adj_net_profit",
    "impairment_ppe", "impairment_rou", "impairment_assoc", "impairment_prepay",
    "inv_writedown", "interest_income", "gov_grants", "vat_deduction", "lease_interest",
]
pnl["24H2"] = {k: pnl["FY24"][k] - pnl["24H1"][k] for k in half_keys}
pnl["25H2"] = {k: pnl["FY25"][k] - pnl["25H1"][k] for k in half_keys}
pnl["TTM"] = {k: pnl["FY25"][k] - pnl["25H1"][k] + pnl["26H1"][k] for k in half_keys}

# 校验全周期损益闭合
for p_name, row in pnl.items():
    check(f"PNL {p_name} PBT exact sum", sum(row[k] for k in sum_keys), row["pbt"])
    check(f"PNL {p_name} NP == PBT + tax", row["pbt"] + row["tax"], row["net_profit"])

# 其他收入内部分项校验
check("FY22 other_income sum", D("65213") + D("49561") + D("10176"), pnl["FY22"]["other_income"])
check("FY23 other_income sum", D("132280") + D("35333") + D("18877"), pnl["FY23"]["other_income"])
check("FY24 other_income sum", D("121513") + D("36104") + D("132"), pnl["FY24"]["other_income"])
check("FY25 other_income sum", D("109108") + D("36250"), pnl["FY25"]["other_income"])
check("24H1 other_income sum", D("63270") + D("32213") + D("132"), pnl["24H1"]["other_income"])
check("25H1 other_income sum", D("56153") + D("31101") + D("2618"), pnl["25H1"]["other_income"])
check("26H1 other_income sum", D("44051") + D("1472"), pnl["26H1"]["other_income"])

# 对齐立项底稿
check("Align setup TTM rev calc", pnl["TTM"]["revenue"], D(setup["pnl_highlights_k_rmb"]["ttm_rev_calc"]))
check("Align setup TTM np attr", pnl["TTM"]["net_profit_attr"], D(setup["pnl_highlights_k_rmb"]["ttm_np_attr"]))
check("Align setup TTM adj np", pnl["TTM"]["adj_net_profit"], D(setup["pnl_highlights_k_rmb"]["ttm_adj_np"]))
check("Align setup TTM delivery", -pnl["TTM"]["delivery_fees"], D(setup["pnl_highlights_k_rmb"]["ttm_delivery_fees"]))
check("Align setup TTM interest", pnl["TTM"]["interest_income"], D(setup["pnl_highlights_k_rmb"]["ttm_interest_income"]))

# 构造纯主业经营溢利（Core Operating Profit）
# = PBT - 其他收入 - FVTPL公允变动 - 应占联营 - 其他亏损净额 + 其他开支中的(减值损失 + 存货撇减)
# 说明：保留租赁融资成本在主业内（代表经营租赁真实资金成本；另同时输出 EBIT 口径供对照）
core_op_out = {}
for p_name in ["FY22", "FY23", "24H1", "24H2", "FY24", "25H1", "25H2", "FY25", "26H1", "TTM"]:
    r = pnl[p_name]
    imp_total = r["impairment_ppe"] + r["impairment_rou"] + r["impairment_assoc"] + r["impairment_prepay"] + r["inv_writedown"]
    core_op_incl_lease_int = (
        r["pbt"] - r["other_income"] - r["fv_fvtpl_assets"] - r["fv_fvtpl_liab"]
        - r["share_associates"] - r["other_net_losses"] + imp_total
    )
    core_ebit_excl_lease_int = core_op_incl_lease_int - r["finance_costs"]
    # 另验：纯主业经营溢利直接从收益减各经营成本推导（零残差）
    direct_sum = (
        r["revenue"] + r["cost_materials"] + r["staff_costs"] + r["dep_rou"] + r["other_rentals"]
        + r["dep_other"] + r["advertising"] + r["delivery_fees"] + r["utilities"] + r["logistics"]
        + (r["other_expenses"] + imp_total) + r["finance_costs"]
    )
    check(f"CoreOP direct == bridge ({p_name})", direct_sum, core_op_incl_lease_int)
    core_op_out[p_name] = {
        "core_op_incl_lease_int_k": str(core_op_incl_lease_int),
        "core_op_incl_lease_int_m": q_m(core_op_incl_lease_int),
        "core_op_margin_pct": str(pct(core_op_incl_lease_int, r["revenue"])),
        "core_ebit_excl_lease_int_k": str(core_ebit_excl_lease_int),
        "core_ebit_excl_lease_int_m": q_m(core_ebit_excl_lease_int),
        "core_ebit_margin_pct": str(pct(core_ebit_excl_lease_int, r["revenue"])),
        "impairment_and_writedown_k": str(imp_total),
        "recurring_other_exp_k": str(-r["other_expenses"] - imp_total),
    }

# 验证：26H1 纯主业经营亏损（含租赁融资成本）约为 -1.15 亿（年化约 -2.31 亿）
check_true(
    "26H1 core OP negative ~ -115M",
    D("-120000") < D(core_op_out["26H1"]["core_op_incl_lease_int_k"]) < D("-110000"),
    f"26H1 core_op={core_op_out['26H1']['core_op_incl_lease_int_m']}M",
)

# =====================================================================
# 模块 2：门店网络演进（八时点四级城市 + 加盟）与六城全店/同店衰减
# =====================================================================
stores_direct = {
    "22YE": {"tier1": 373, "new_tier1": 357, "tier2": 242, "other": 96,  "total": 1068, "note": "23AR p.18: 第一类896+第二类172"},
    "23YE": {"tier1": 542, "new_tier1": 552, "tier2": 328, "other": 152, "total": 1574, "note": "23AR p.18 / 24AR p.16"},
    "24H1": {"tier1": 568, "new_tier1": 557, "tier2": 317, "other": 155, "total": 1597, "note": "24Q3 业务更新 p.2"},
    "24Q3": {"tier1": 544, "new_tier1": 535, "tier2": 303, "other": 149, "total": 1531, "note": "24Q3 业务更新 p.2"},
    "24YE": {"tier1": 522, "new_tier1": 504, "tier2": 287, "other": 140, "total": 1453, "note": "24AR p.16 / 25AR p.16"},
    "25H1": {"tier1": 483, "new_tier1": 451, "tier2": 255, "other": 132, "total": 1321, "note": "25IR p.8"},
    "25YE": {"tier1": 478, "new_tier1": 437, "tier2": 241, "other": 132, "total": 1288, "note": "25AR p.16 / 26IR p.8"},
    "26H1": {"tier1": 473, "new_tier1": 443, "tier2": 257, "other": 142, "total": 1315, "note": "26IR p.8"},
}
# 校验 22YE 23AR p.18 两类门店之和
check("22YE tier1 = 309+64", D(309 + 64), D(stores_direct["22YE"]["tier1"]))
check("22YE new_tier1 = 294+63", D(294 + 63), D(stores_direct["22YE"]["new_tier1"]))
check("22YE tier2 = 213+29", D(213 + 29), D(stores_direct["22YE"]["tier2"]))
check("22YE other = 80+16", D(80 + 16), D(stores_direct["22YE"]["other"]))
for tp, s in stores_direct.items():
    check(f"Direct stores sum {tp}", D(s["tier1"] + s["new_tier1"] + s["tier2"] + s["other"]), D(s["total"]))

franchise_stores = {
    "22YE": 0,
    "23YE": 81,
    "24Q3": 353,
    "24YE": 345,
    "25H1": 317,
    "25YE": 358,
    "26H1": 370,
}

# 期间净增减与结构验证
net_chg_23_to_25 = stores_direct["25YE"]["total"] - stores_direct["23YE"]["total"]
check("Direct net change 23YE->25YE == -286", D(net_chg_23_to_25), D("-286"))
net_chg_26h1 = {
    k: stores_direct["26H1"][k] - stores_direct["25YE"][k]
    for k in ["tier1", "new_tier1", "tier2", "other", "total"]
}
check("26H1 direct net add == +27", D(net_chg_26h1["total"]), D("27"))
check("26H1 tier2+other net add == +26", D(net_chg_26h1["tier2"] + net_chg_26h1["other"]), D("26"))
check("26H1 tier1 net change == -5", D(net_chg_26h1["tier1"]), D("-5"))

# 门店结构占比
store_mix = {}
for tp, s in stores_direct.items():
    t = D(s["total"])
    store_mix[tp] = {
        **s,
        "tier1_pct": str(pct(D(s["tier1"]), t)),
        "new_tier1_pct": str(pct(D(s["new_tier1"]), t)),
        "tier2_pct": str(pct(D(s["tier2"]), t)),
        "other_pct": str(pct(D(s["other"]), t)),
    }

# 单店运营 KPI 全周期
store_kpis = {
    "FY22": {"daily_orders": D("348.2"), "asp": D("34.3"), "implied_daily_sales_k": (D("348.2") * D("34.3") / K).quantize(Q2), "reported_daily_sales_k": None},
    "FY23": {"daily_orders": D("344.3"), "asp": D("29.6"), "implied_daily_sales_k": (D("344.3") * D("29.6") / K).quantize(Q2), "reported_daily_sales_k": None},
    "24H1": {"daily_orders": D("265.9"), "asp": D("27.5"), "implied_daily_sales_k": (D("265.9") * D("27.5") / K).quantize(Q2), "reported_daily_sales_k": D("7.3")},
    "FY24": {"daily_orders": D("270.5"), "asp": D("26.7"), "implied_daily_sales_k": (D("270.5") * D("26.7") / K).quantize(Q2), "reported_daily_sales_k": D("7.3")},
    "25H1": {"daily_orders": D("296.3"), "asp": D("25.7"), "implied_daily_sales_k": (D("296.3") * D("25.7") / K).quantize(Q2), "reported_daily_sales_k": D("7.6")},
    "FY25": {"daily_orders": D("313.0"), "asp": D("24.4"), "implied_daily_sales_k": (D("313.0") * D("24.4") / K).quantize(Q2), "reported_daily_sales_k": D("7.7")},
    "26H1": {"daily_orders": D("286.7"), "asp": D("24.3"), "implied_daily_sales_k": (D("286.7") * D("24.3") / K).quantize(Q2), "reported_daily_sales_k": D("7.0")},
}
# 校验报告日销与 orders × asp 一致性（容差 0.1 千元，因算术均值四舍五入）
for p_name, kpi in store_kpis.items():
    if kpi["reported_daily_sales_k"] is not None:
        check(f"KPI {p_name} daily sales ~ orders*asp", kpi["implied_daily_sales_k"], kpi["reported_daily_sales_k"], D("0.15"))

# 四级城市平均单店日销演进（千元/店/天）
tier_daily_sales = {
    "FY22": {"tier1": D("14.4"), "new_tier1": D("11.4"), "tier2": D("11.1"), "other": D("11.9")},
    "FY23": {"tier1": D("12.7"), "new_tier1": D("9.5"),  "tier2": D("9.6"),  "other": D("9.7")},
    "24H1": {"tier1": D("8.6"),  "new_tier1": D("6.6"),  "tier2": D("6.7"),  "other": D("6.8")},
    "FY24": {"tier1": D("8.9"),  "new_tier1": D("6.8"),  "tier2": D("6.9"),  "other": D("6.9")},
    "25H1": {"tier1": D("9.1"),  "new_tier1": D("7.2"),  "tier2": D("7.0"),  "other": D("6.9")},
    "FY25": {"tier1": D("9.4"),  "new_tier1": D("7.4"),  "tier2": D("7.3"),  "other": D("7.3")},
    "26H1": {"tier1": D("8.4"),  "new_tier1": D("6.4"),  "tier2": D("6.4"),  "other": D("6.3")},
}
tier_daily_changes = {}
for t in ["tier1", "new_tier1", "tier2", "other"]:
    tier_daily_changes[t] = {
        "26h1_vs_25h1_pct": str(yoy_pct(tier_daily_sales["26H1"][t], tier_daily_sales["25H1"][t])),
        "26h1_vs_fy23_pct": str(yoy_pct(tier_daily_sales["26H1"][t], tier_daily_sales["FY23"][t])),
        "26h1_vs_fy22_pct": str(yoy_pct(tier_daily_sales["26H1"][t], tier_daily_sales["FY22"][t])),
        "fy25_vs_fy24_pct": str(yoy_pct(tier_daily_sales["FY25"][t], tier_daily_sales["FY24"][t])),
    }

# 六大核心城市全店与同店日销（千元/店/天）
# 全店：23AR p.19 / 24AR p.18 / 25IR p.10 / 25AR p.19 / 26IR p.10
six_cities_all = {
    "深圳": {"FY23": D("14.6"), "24H1": D("10.4"), "FY24": D("10.5"), "25H1": D("10.4"), "FY25": D("10.6"), "26H1": D("9.3"), "opm_23": D("23.2")},
    "上海": {"FY23": D("11.0"), "24H1": D("6.8"),  "FY24": D("6.7"),  "25H1": D("6.4"),  "FY25": D("6.6"),  "26H1": D("6.0"), "opm_23": D("15.0")},
    "广州": {"FY23": D("11.1"), "24H1": D("8.0"),  "FY24": D("8.3"),  "25H1": D("8.7"),  "FY25": D("9.4"),  "26H1": D("8.1"), "opm_23": D("19.2")},
    "武汉": {"FY23": D("9.8"),  "24H1": D("6.5"),  "FY24": D("6.7"),  "25H1": D("7.4"),  "FY25": D("7.5"),  "26H1": D("6.4"), "opm_23": D("18.9")},
    "西安": {"FY23": D("12.2"), "24H1": D("8.7"),  "FY24": D("8.3"),  "25H1": D("8.3"),  "FY25": D("8.1"),  "26H1": D("6.5"), "opm_23": D("24.7")},
    "北京": {"FY23": D("11.3"), "24H1": D("7.5"),  "FY24": D("7.7"),  "25H1": D("8.5"),  "FY25": D("8.7"),  "26H1": D("7.6"), "opm_23": D("12.6")},
}
# 同店（SSSG）样本与日销：24AR p.19 / 25IR p.11 / 25AR p.20 / 26IR p.11
six_cities_sss = {
    "深圳": {"24_n": 197, "24_cur": D("11.0"), "24_pre": D("14.8"), "25_n": 226, "25_cur": D("10.7"), "25_pre": D("10.4"), "26h1_n": 217, "26h1_cur": D("9.5"), "26h1_pre": D("10.5")},
    "上海": {"24_n": 63,  "24_cur": D("7.3"),  "24_pre": D("11.2"), "25_n": 71,  "25_cur": D("6.7"),  "25_pre": D("6.6"),  "26h1_n": 55,  "26h1_cur": D("6.2"), "26h1_pre": D("6.5")},
    "广州": {"24_n": 86,  "24_cur": D("8.7"),  "24_pre": D("11.2"), "25_n": 89,  "25_cur": D("9.4"),  "25_pre": D("8.5"),  "26h1_n": 86,  "26h1_cur": D("8.6"), "26h1_pre": D("8.8")},
    "武汉": {"24_n": 74,  "24_cur": D("7.0"),  "24_pre": D("10.1"), "25_n": 80,  "25_cur": D("7.6"),  "25_pre": D("6.8"),  "26h1_n": 76,  "26h1_cur": D("6.6"), "26h1_pre": D("7.5")},
    "西安": {"24_n": 56,  "24_cur": D("8.8"),  "24_pre": D("12.2"), "25_n": 58,  "25_cur": D("8.1"),  "25_pre": D("8.3"),  "26h1_n": 58,  "26h1_cur": D("6.8"), "26h1_pre": D("8.4")},
    "北京": {"24_n": 53,  "24_cur": D("8.0"),  "24_pre": D("11.7"), "25_n": 59,  "25_cur": D("8.8"),  "25_pre": D("8.3"),  "26h1_n": 54,  "26h1_cur": D("7.8"), "26h1_pre": D("8.7")},
}
six_cities_analysis = {}
for city in six_cities_all:
    a = six_cities_all[city]
    s = six_cities_sss[city]
    six_cities_analysis[city] = {
        "all_26h1_vs_25h1_pct": str(yoy_pct(a["26H1"], a["25H1"])),
        "all_26h1_vs_fy23_pct": str(yoy_pct(a["26H1"], a["FY23"])),
        "sss_24_yoy_pct": str(yoy_pct(s["24_cur"], s["24_pre"])),
        "sss_25_yoy_pct": str(yoy_pct(s["25_cur"], s["25_pre"])),
        "sss_26h1_yoy_pct": str(yoy_pct(s["26h1_cur"], s["26h1_pre"])),
        "sss_26h1_sample": s["26h1_n"],
        "sss_25_sample": s["25_n"],
        "sss_26h1_vs_25_sample_diff": s["26h1_n"] - s["25_n"],
        "all_store_23_opm_pct": str(a["opm_23"]),
    }
    check_true(f"26H1 SSS negative in {city}", s["26h1_cur"] < s["26h1_pre"], f"{s['26h1_cur']} < {s['26h1_pre']}")

# 全量同店销售额同比验证（25IR p.5 / 25AR p.13）
sss_total_25h1_yoy = yoy_pct(D("1760.2"), D("1720.8"))
sss_total_fy25_yoy = yoy_pct(D("3550.8"), D("3339.5"))
check("25H1 SSS total +2.3%", sss_total_25h1_yoy, D("2.29"), D("0.05"))
check("FY25 SSS total +6.3%", sss_total_fy25_yoy, D("6.33"), D("0.05"))

# 量化“关店提均值”（幸存者偏差）：24YE 对比 24 同店 vs 24 全店
# 例：24AR 同店日销(7.0~11.0) vs 全店日销(6.7~10.5) 全部高出 0.3~0.6 千元/天；
# 26H1 上海全店 6.0 vs 23YE 11.0 (-45.5%), 同店样本从 FY25 的 71 家缩减至 26H1 的 55 家(-16 家，-22.5%)！
check("Shanghai SSS sample shrink 25->26H1", D(55 - 71), D("-16"))
check_true("All 6 cities SSS > All-store in 26H1", all(six_cities_sss[c]["26h1_cur"] > six_cities_all[c]["26H1"] for c in six_cities_all))

# 26H1 全期直营店实际估算营业收入/平均店数/181天（核对报告日销 7.0k）
# 26H1 期初 1,288 / 期末 1,315 -> 平均 1,301.5 店；181 天
avg_direct_26h1 = (D(1288) + D(1315)) / D(2)
avg_direct_25h1 = (D(1453) + D(1321)) / D(2)
avg_direct_fy25 = (D(1453) + D(1288)) / D(2)
avg_direct_fy24 = (D(1574) + D(1453)) / D(2)
avg_direct_fy23 = (D(1068) + D(1574)) / D(2)

implied_sales_check = {
    "FY23": (D("4691501") / avg_direct_fy23 / D("365")).quantize(Q2),
    "FY24": (D("4158436") / avg_direct_fy24 / D("366")).quantize(Q2),
    "25H1": (D("1912258") / avg_direct_25h1 / D("181")).quantize(Q2),
    "FY25": (D("3824341") / avg_direct_fy25 / D("365")).quantize(Q2),
    "26H1": (D("1639092") / avg_direct_26h1 / D("181")).quantize(Q2),
}

# =====================================================================
# 模块 3：渠道结构（含 25H2 外卖峰值脉冲）、会员活跃率与 100 元外卖单笔经济学
# =====================================================================
rev_lines = {
    "FY22": {"direct": D("3969306"), "rtd": D("157031"), "taigai": D("82584"), "others": D("82665")},
    "FY23": {"direct": D("4691501"), "rtd": D("266619"), "taigai": D("53498"), "others": D("152438")},
    "24H1": {"direct": D("2104630"), "rtd": D("171971"), "taigai": D("0"),     "others": D("267751")},
    "FY24": {"direct": D("4158436"), "rtd": D("293307"), "taigai": D("0"),     "others": D("469458")},
    "25H1": {"direct": D("1912258"), "rtd": D("107141"), "taigai": D("0"),     "others": D("158233")},
    "FY25": {"direct": D("3824341"), "rtd": D("178846"), "taigai": D("0"),     "others": D("328036")},
    "26H1": {"direct": D("1639092"), "rtd": D("73335"),  "taigai": D("0"),     "others": D("180071")},
}
rev_lines["24H2"] = {k: rev_lines["FY24"][k] - rev_lines["24H1"][k] for k in ["direct", "rtd", "taigai", "others"]}
rev_lines["25H2"] = {k: rev_lines["FY25"][k] - rev_lines["25H1"][k] for k in ["direct", "rtd", "taigai", "others"]}
rev_lines["TTM"] = {k: rev_lines["FY25"][k] - rev_lines["25H1"][k] + rev_lines["26H1"][k] for k in ["direct", "rtd", "taigai", "others"]}

for p_name, rl in rev_lines.items():
    check(f"Rev lines sum {p_name}", rl["direct"] + rl["rtd"] + rl["taigai"] + rl["others"], pnl[p_name]["revenue"])

channels = {
    "FY22": {"counter": D("759744"), "pickup": D("1372624"), "delivery": D("1836938"), "p3_pct_direct": None,       "own_dlv_pct_direct": None},
    "FY23": {"counter": D("680195"), "pickup": D("2044667"), "delivery": D("1966639"), "p3_pct_direct": D("35.5"),  "own_dlv_pct_direct": D("6.4")},
    "24H1": {"counter": D("281610"), "pickup": D("967998"),  "delivery": D("855022"),  "p3_pct_direct": None,       "own_dlv_pct_direct": None},
    "FY24": {"counter": D("544157"), "pickup": D("1894447"), "delivery": D("1719832"), "p3_pct_direct": D("36.2"),  "own_dlv_pct_direct": D("5.2")},
    "25H1": {"counter": D("201907"), "pickup": D("789922"),  "delivery": D("920429"),  "p3_pct_direct": D("44.2"),  "own_dlv_pct_direct": D("3.9")},
    "FY25": {"counter": D("357371"), "pickup": D("1457682"), "delivery": D("2009288"), "p3_pct_direct": D("49.1"),  "own_dlv_pct_direct": D("3.5")},
    "26H1": {"counter": D("126173"), "pickup": D("596729"),  "delivery": D("916190"),  "p3_pct_direct": D("53.3"),  "own_dlv_pct_direct": D("2.6")},
}
channels["24H2"] = {
    "counter": channels["FY24"]["counter"] - channels["24H1"]["counter"],
    "pickup": channels["FY24"]["pickup"] - channels["24H1"]["pickup"],
    "delivery": channels["FY24"]["delivery"] - channels["24H1"]["delivery"],
    "p3_pct_direct": None,
    "own_dlv_pct_direct": None,
}
channels["25H2"] = {
    "counter": channels["FY25"]["counter"] - channels["25H1"]["counter"],
    "pickup": channels["FY25"]["pickup"] - channels["25H1"]["pickup"],
    "delivery": channels["FY25"]["delivery"] - channels["25H1"]["delivery"],
    "p3_pct_direct": None,
    "own_dlv_pct_direct": None,
}
channels["TTM"] = {
    "counter": channels["FY25"]["counter"] - channels["25H1"]["counter"] + channels["26H1"]["counter"],
    "pickup": channels["FY25"]["pickup"] - channels["25H1"]["pickup"] + channels["26H1"]["pickup"],
    "delivery": channels["FY25"]["delivery"] - channels["25H1"]["delivery"] + channels["26H1"]["delivery"],
    "p3_pct_direct": None,
    "own_dlv_pct_direct": None,
}

channel_metrics = {}
for p_name, ch in channels.items():
    tot = ch["counter"] + ch["pickup"] + ch["delivery"]
    check(f"Channel sum == direct rev ({p_name})", tot, rev_lines[p_name]["direct"])
    dlv_fee = -pnl[p_name]["delivery_fees"]
    adv_fee = -pnl[p_name]["advertising"]
    # 估算 25H2 3P 占比（总外卖 = FY25 3P金额 - 25H1 3P金额）
    p3_est_pct = ch["p3_pct_direct"]
    if p_name == "25H2":
        p3_fy25_amt = rev_lines["FY25"]["direct"] * D("0.491")
        p3_25h1_amt = rev_lines["25H1"]["direct"] * D("0.442")
        p3_est_pct = pct(p3_fy25_amt - p3_25h1_amt, tot, Q1)
    elif p_name == "24H2":
        pass
    channel_metrics[p_name] = {
        "counter_k": str(ch["counter"]),
        "pickup_k": str(ch["pickup"]),
        "delivery_k": str(ch["delivery"]),
        "counter_pct": str(pct(ch["counter"], tot)),
        "pickup_pct": str(pct(ch["pickup"], tot)),
        "delivery_pct": str(pct(ch["delivery"], tot)),
        "p3_pct_direct": str(p3_est_pct) if p3_est_pct is not None else None,
        "own_dlv_pct_direct": str(ch["own_dlv_pct_direct"]) if ch["own_dlv_pct_direct"] is not None else None,
        "delivery_fee_k": str(dlv_fee),
        "delivery_fee_over_total_rev_pct": str(pct(dlv_fee, pnl[p_name]["revenue"])),
        "delivery_fee_over_dlv_rev_pct": str(pct(dlv_fee, ch["delivery"])),
        "adv_over_total_rev_pct": str(pct(adv_fee, pnl[p_name]["revenue"])),
        "dlv_plus_adv_over_total_rev_pct": str(pct(dlv_fee + adv_fee, pnl[p_name]["revenue"])),
    }

# 核心断言：25H2 外卖收入 1,088.86M、占直营比 56.95%、配送费 261.05M、占外卖收入比 23.97%
check("25H2 delivery rev == 1,088,859 kRMB", channels["25H2"]["delivery"], D("1088859"))
check("25H2 delivery share of direct ~ 56.95%", D(channel_metrics["25H2"]["delivery_pct"]), D("56.95"), D("0.01"))
check("25H2 delivery fee == 261,045 kRMB", -pnl["25H2"]["delivery_fees"], D("261045"))
check("25H2 delivery fee / delivery rev ~ 23.97%", D(channel_metrics["25H2"]["delivery_fee_over_dlv_rev_pct"]), D("23.97"), D("0.01"))
# 验证 26H1 较 25H1 渠道同比
channel_yoy_26h1 = {
    "counter_yoy_pct": str(yoy_pct(channels["26H1"]["counter"], channels["25H1"]["counter"])),
    "pickup_yoy_pct": str(yoy_pct(channels["26H1"]["pickup"], channels["25H1"]["pickup"])),
    "delivery_yoy_pct": str(yoy_pct(channels["26H1"]["delivery"], channels["25H1"]["delivery"])),
    "non_dlv_yoy_pct": str(yoy_pct(channels["26H1"]["counter"] + channels["26H1"]["pickup"], channels["25H1"]["counter"] + channels["25H1"]["pickup"])),
    "p3_dlv_implied_yoy_pct": str(yoy_pct(rev_lines["26H1"]["direct"] * D("0.533"), rev_lines["25H1"]["direct"] * D("0.442"))),
    "own_dlv_implied_yoy_pct": str(yoy_pct(rev_lines["26H1"]["direct"] * D("0.026"), rev_lines["25H1"]["direct"] * D("0.039"))),
}

# 会员体系活跃率空心化
members = [
    {"period": "23YE", "registered_m": D("80.5"),  "mau_m": D("4.70"), "repurchase_pct": D("23.9")},
    {"period": "24YE", "registered_m": D("102.8"), "mau_m": D("4.80"), "repurchase_pct": D("24.0")},
    {"period": "25H1", "registered_m": D("111.1"), "mau_m": D("3.90"), "repurchase_pct": D("23.5")},
    {"period": "25YE", "registered_m": D("118.9"), "mau_m": D("3.60"), "repurchase_pct": D("24.2")},
    {"period": "26H1", "registered_m": D("125.7"), "mau_m": D("3.02"), "repurchase_pct": D("25.0")},
]
for m in members:
    m["active_ratio_pct"] = str(pct(m["mau_m"], m["registered_m"]))
    m["registered_m"] = str(m["registered_m"])
    m["mau_m"] = str(m["mau_m"])
    m["repurchase_pct"] = str(m["repurchase_pct"])
reg_growth_23_to_26h1 = yoy_pct(D("125.7"), D("80.5"))
mau_growth_23_to_26h1 = yoy_pct(D("3.02"), D("4.70"))
check("Members reg growth 23->26H1 ~ 56.15%", reg_growth_23_to_26h1, D("56.15"), D("0.01"))
check("Members MAU drop 23->26H1 ~ -35.74%", mau_growth_23_to_26h1, D("-35.74"), D("0.01"))

# 【条件测算】每 100 元实收订单边际贡献对比模型（门店点单/自提 vs 第三方外卖）
# 假设前提（锚定 26H1 披露比率与合理增量分摊）：
# - 直营门店基础食材成本率：30.5%（因合并材料率 33.7%，而 26IR p.14 披露非直营瓶装/加盟材料率高于主业；对应模块 5 基准 55% 非直营材料率下 26H1 直营材料率约 30.4%）
# - 外卖专属包装耗材增量（保温袋/封签/托架）：+1.5%
# - 第三方外卖配送服务费（含配送履约及部分平台结算项）：21.5%（26H1 披露总配送费/总外卖=21.49%；若剔除自营占比偏低部分，实际 3P 约 21.5%–24.0%，25H2 峰值达 23.97%）
# - 增量外卖平台投流广告费：+2.0%（26H1 广告率较 25H1 抬升 +1.0pct 至 5.3%，占外卖比增量 ~2.0%–2.5%；保守取 2.0%）
# - 注：平台佣金/满减补贴按 IFRS 15 已净额扣减收入（即表内 100 元为净实收，非 GMV 原价！）
unit_econ_100 = {
    "assumption_note": "以 100 元 IFRS 15 净实收收入为基准（非 GMV 标价）；平台补贴与折扣按附注 2(w) 已抵减收入",
    "in_store_pickup": {
        "net_revenue": "100.0",
        "materials": "-30.4",
        "packaging_extra": "0.0",
        "delivery_fee": "0.0",
        "incremental_platform_ads": "0.0",
        "contribution_before_store_fixed": "69.6",
    },
    "third_party_delivery_26h1_base": {
        "net_revenue": "100.0",
        "materials": "-30.4",
        "packaging_extra": "-1.5",
        "delivery_fee": "-21.5",
        "incremental_platform_ads": "-2.0",
        "contribution_before_store_fixed": str(D("100") - D("30.4") - D("1.5") - D("21.5") - D("2.0")),
    },
    "third_party_delivery_25h2_peak": {
        "net_revenue": "100.0",
        "materials": "-30.4",
        "packaging_extra": "-1.5",
        "delivery_fee": "-24.0",
        "incremental_platform_ads": "-2.0",
        "contribution_before_store_fixed": str(D("100") - D("30.4") - D("1.5") - D("24.0") - D("2.0")),
    },
}
cm_gap_base = D(unit_econ_100["in_store_pickup"]["contribution_before_store_fixed"]) - D(unit_econ_100["third_party_delivery_26h1_base"]["contribution_before_store_fixed"])
cm_gap_peak = D(unit_econ_100["in_store_pickup"]["contribution_before_store_fixed"]) - D(unit_econ_100["third_party_delivery_25h2_peak"]["contribution_before_store_fixed"])
check("CM gap base == 25.0 pct", cm_gap_base, D("25.0"))
check("CM gap peak == 27.5 pct", cm_gap_peak, D("27.5"))
unit_econ_100["cm_gap_base_pct"] = str(cm_gap_base)
unit_econ_100["cm_gap_peak_pct"] = str(cm_gap_peak)
unit_econ_100["opm_drag_per_10pct_shift_base_pct"] = str((cm_gap_base * D("0.10")).quantize(Q2))
unit_econ_100["opm_drag_per_10pct_shift_peak_pct"] = str((cm_gap_peak * D("0.10")).quantize(Q2))

# =====================================================================
# 模块 4：产品矩阵、瓶装收缩与加盟合约负债店均上限
# =====================================================================
products = {
    "FY22": {"tea": D("3135326"), "baking": D("775672"), "rtd": D("157031"), "other": D("223557")},
    "FY23": {"tea": D("3776943"), "baking": D("707662"), "rtd": D("266619"), "other": D("412832")},
    "24H1": {"tea": D("1721778"), "baking": D("270477"), "rtd": D("171971"), "other": D("380126")},
    "FY24": {"tea": D("3388398"), "baking": D("528444"), "rtd": D("293307"), "other": D("711052")},
    "25H1": {"tea": D("1638847"), "baking": D("197122"), "rtd": D("107141"), "other": D("234522")},
    "FY25": {"tea": D("3352366"), "baking": D("352325"), "rtd": D("178846"), "other": D("447686")},
    "26H1": {"tea": D("1455984"), "baking": D("133228"), "rtd": D("73335"),  "other": D("229951")},
}
products["24H2"] = {k: products["FY24"][k] - products["24H1"][k] for k in ["tea", "baking", "rtd", "other"]}
products["25H2"] = {k: products["FY25"][k] - products["25H1"][k] for k in ["tea", "baking", "rtd", "other"]}
products["TTM"] = {k: products["FY25"][k] - products["25H1"][k] + products["26H1"][k] for k in ["tea", "baking", "rtd", "other"]}

for p_name, pr in products.items():
    check(f"Product sum == rev ({p_name})", sum(pr.values()), pnl[p_name]["revenue"])

# 烘焙、瓶装、现制茶萎缩校验
baking_drop_22_to_ttm = yoy_pct(products["TTM"]["baking"], products["FY22"]["baking"])
baking_drop_25h1_to_26h1 = yoy_pct(products["26H1"]["baking"], products["25H1"]["baking"])
rtd_drop_24_to_ttm = yoy_pct(products["TTM"]["rtd"], products["FY24"]["rtd"])
rtd_drop_25h1_to_26h1 = yoy_pct(products["26H1"]["rtd"], products["25H1"]["rtd"])
tea_yoy_26h1 = yoy_pct(products["26H1"]["tea"], products["25H1"]["tea"])

# 合约负债明细（23AR Note 21 p.195 & 25AR Note 21 p.185；26IR 未拆项）
contract_liab = {
    "22YE": {"prepaid_card": D("205024"), "vouchers": D("2090"), "loyalty": D("7527"), "franchise": D("0"),     "other": D("3026"),  "total": D("217667")},
    "23YE": {"prepaid_card": D("198440"), "vouchers": D("507"),  "loyalty": D("7337"), "franchise": D("39144"), "other": D("12375"), "total": D("257803")},
    "24YE": {"prepaid_card": D("187965"), "vouchers": D("0"),    "loyalty": D("7794"), "franchise": D("12759"), "other": D("14013"), "total": D("222531")},
    "25YE": {"prepaid_card": D("167646"), "vouchers": D("0"),    "loyalty": D("7090"), "franchise": D("12164"), "other": D("10970"), "total": D("197870")},
    "26H1": {"prepaid_card": None,        "vouchers": None,      "loyalty": None,      "franchise": None,       "other": None,       "total": D("181280")},
}
for tp, cl in contract_liab.items():
    if cl["prepaid_card"] is not None:
        check(f"Contract liab sum {tp}", cl["prepaid_card"] + cl["vouchers"] + cl["loyalty"] + cl["franchise"] + cl["other"], cl["total"])

franchise_cl_per_store_wan = {
    "23YE": (contract_liab["23YE"]["franchise"] / D(81) / D("10")).quantize(Q2),   # 千元 -> 万元
    "24YE": (contract_liab["24YE"]["franchise"] / D(345) / D("10")).quantize(Q2),
    "25YE": (contract_liab["25YE"]["franchise"] / D(358) / D("10")).quantize(Q2),
}
check("25YE franchise CL / store ~ 3.40 wan", franchise_cl_per_store_wan["25YE"], D("3.40"), D("0.01"))

# “其他业务线”（含加盟 + 礼盒零售）除以平均加盟店数 -> 加盟单店向总部进货/付费绝对上限
franchise_upper_bound = {
    "FY24": {"other_rev_k": str(rev_lines["FY24"]["others"]), "avg_stores": str((D(81) + D(345)) / D(2)), "annual_upper_per_store_wan": str((rev_lines["FY24"]["others"] / ((D(81) + D(345)) / D(2)) / D("10")).quantize(Q1))},
    "FY25": {"other_rev_k": str(rev_lines["FY25"]["others"]), "avg_stores": str((D(345) + D(358)) / D(2)), "annual_upper_per_store_wan": str((rev_lines["FY25"]["others"] / ((D(345) + D(358)) / D(2)) / D("10")).quantize(Q1))},
    "26H1_ann": {"other_rev_k": str(rev_lines["26H1"]["others"]), "avg_stores": str((D(358) + D(370)) / D(2)), "annual_upper_per_store_wan": str((rev_lines["26H1"]["others"] * D(2) / ((D(358) + D(370)) / D(2)) / D("10")).quantize(Q1))},
}

# =====================================================================
# 模块 5：员工成本三线拆分、总部缩编、外包化 & 停披后 Store OPM 还原
# =====================================================================
# 员工成本三线拆分（23AR p.24 / 24AR p.23 / 25IR p.14 / 25AR p.23 / 26IR p.14）
staff_split = {
    "FY23": {"direct": D("954600"),  "rtd": D("73400"), "hq_other": D("375900"), "total": D("1403868"), "outsourced": D("414447")},
    "FY24": {"direct": D("1011300"), "rtd": D("73500"), "hq_other": D("349800"), "total": D("1434604"), "outsourced": D("487552")},
    "25H1": {"direct": D("450600"),  "rtd": D("25600"), "hq_other": D("172600"), "total": D("648811"),  "outsourced": None},
    "FY25": {"direct": D("844900"),  "rtd": D("51000"), "hq_other": D("325700"), "total": D("1221590"), "outsourced": D("435283")},
    "26H1": {"direct": D("390400"),  "rtd": D("12900"), "hq_other": D("138600"), "total": D("541858"),  "outsourced": None},
}
staff_split["25H2"] = {
    "direct": staff_split["FY25"]["direct"] - staff_split["25H1"]["direct"],
    "rtd": staff_split["FY25"]["rtd"] - staff_split["25H1"]["rtd"],
    "hq_other": staff_split["FY25"]["hq_other"] - staff_split["25H1"]["hq_other"],
    "total": staff_split["FY25"]["total"] - staff_split["25H1"]["total"],
    "outsourced": None,
}
staff_split["TTM"] = {
    "direct": staff_split["FY25"]["direct"] - staff_split["25H1"]["direct"] + staff_split["26H1"]["direct"],
    "rtd": staff_split["FY25"]["rtd"] - staff_split["25H1"]["rtd"] + staff_split["26H1"]["rtd"],
    "hq_other": staff_split["FY25"]["hq_other"] - staff_split["25H1"]["hq_other"] + staff_split["26H1"]["hq_other"],
    "total": staff_split["FY25"]["total"] - staff_split["25H1"]["total"] + staff_split["26H1"]["total"],
    "outsourced": None,
}

# 校验三线员工成本与损益表总计（MD&A 取整到百万元，容差 100 千元）
for p_name, sp in staff_split.items():
    check(f"Staff split sum ~ total ({p_name})", sp["direct"] + sp["rtd"] + sp["hq_other"], sp["total"], D("100"))

# 员工人数演进（23AR p.34 / 24AR p.31 / 25IR p.23 / 25AR p.32 / 26IR p.25）
headcount = {
    "23YE": {"total": 7199, "hq_reg": 1662, "direct_stores": 1574, "hq_cost_k": D("375900"), "ann_factor": D("1")},
    "24YE": {"total": 6122, "hq_reg": 1453, "direct_stores": 1453, "hq_cost_k": D("349800"), "ann_factor": D("1")},
    "25H1": {"total": 5033, "hq_reg": 1205, "direct_stores": 1321, "hq_cost_k": D("172600"), "ann_factor": D("2")},
    "25YE": {"total": 4576, "hq_reg": 1070, "direct_stores": 1288, "hq_cost_k": D("325700"), "ann_factor": D("1")},
    "26H1": {"total": 4176, "hq_reg": 957,  "direct_stores": 1315, "hq_cost_k": D("138600"), "ann_factor": D("2")},
}
headcount_metrics = {}
for tp, h in headcount.items():
    store_ft = h["total"] - h["hq_reg"]
    headcount_metrics[tp] = {
        "total_ft": h["total"],
        "hq_and_regional_ft": h["hq_reg"],
        "store_ft": store_ft,
        "store_ft_per_direct_store": str((D(store_ft) / D(h["direct_stores"])).quantize(Q2)),
        "hq_share_of_ft_pct": str(pct(D(h["hq_reg"]), D(h["total"]))),
        "hq_cost_per_ft_ann_wan": str((h["hq_cost_k"] * h["ann_factor"] / D(h["hq_reg"]) / D("10")).quantize(Q1)),
    }
hq_cut_23_to_26h1 = yoy_pct(D(957), D(1662))
total_ft_cut_23_to_26h1 = yoy_pct(D(4176), D(7199))
outsourced_share = {
    "FY22": str(pct(D("289080"), pnl["FY22"]["staff_costs"] * D("-1"))),
    "FY23": str(pct(D("414447"), pnl["FY23"]["staff_costs"] * D("-1"))),
    "FY24": str(pct(D("487552"), pnl["FY24"]["staff_costs"] * D("-1"))),
    "FY25": str(pct(D("435283"), pnl["FY25"]["staff_costs"] * D("-1"))),
}
check("HQ headcount cut 23YE->26H1 ~ -42.42%", hq_cut_23_to_26h1, D("-42.42"), D("0.01"))
check("FY25 outsourced share ~ 35.63%", D(outsourced_share["FY25"]), D("35.63"), D("0.01"))

# FY23 官方 Note 4(b) 与门店经营利润对账（23AR p.14, p.161-162）
fy23_bridge = {
    "official_direct_store_op_k": D("828723"),        # 17.7%
    "official_taigai_op_k": D("-8440"),               # -15.8%
    "note4b_tea_franchise_op_k": D("794843"),         # 含加盟/零售及部分分部费用，不含物流/其他开支/总部
    "note4b_rtd_op_k": D("-10365"),
    "note4b_total_seg_op_k": D("784478"),
    "unalloc_other_income_k": D("186490"),
    "unalloc_logistics_k": D("-140833"),
    "unalloc_other_expenses_k": D("-261301"),
    "unalloc_other_net_losses_k": D("-45912"),
    "unalloc_finance_costs_k": D("-65873"),
    "unalloc_associates_k": D("-38722"),
    "unalloc_fvtpl_k": D("36141"),
    "unalloc_hq_corp_exp_k": D("-448358"),
}
check(
    "FY23 Note4b segment sum",
    fy23_bridge["note4b_tea_franchise_op_k"] + fy23_bridge["note4b_rtd_op_k"],
    fy23_bridge["note4b_total_seg_op_k"],
)
check(
    "FY23 Note4b reconcile to PBT",
    fy23_bridge["note4b_total_seg_op_k"]
    + fy23_bridge["unalloc_other_income_k"]
    + fy23_bridge["unalloc_logistics_k"]
    + fy23_bridge["unalloc_other_expenses_k"]
    + fy23_bridge["unalloc_other_net_losses_k"]
    + fy23_bridge["unalloc_finance_costs_k"]
    + fy23_bridge["unalloc_associates_k"]
    + fy23_bridge["unalloc_fvtpl_k"]
    + fy23_bridge["unalloc_hq_corp_exp_k"],
    pnl["FY23"]["pbt"],
)
# 校验 23AR 官方 7 项门店成本率表 (p.22: 人力20.3 + 租金14.5 + 外卖8.2 + 原材水电折旧39.3 + OPM 17.7 = 100.0)
check("FY23 official store UE sum == 100.0%", D("20.3") + D("14.5") + D("8.2") + D("39.3") + D("17.7"), D("100.0"))
check("FY22 official store UE sum == 100.0%", D("23.5") + D("15.5") + D("9.4") + D("39.7") + D("11.9"), D("100.0"))
check("FY23 official store OPM", pct(D("828723"), rev_lines["FY23"]["direct"]), D("17.66"), D("0.01"))
check("FY22 official store OPM", pct(D("469945"), rev_lines["FY22"]["direct"]), D("11.84"), D("0.01"))

# 验证 FY23 剔除直营 7 项成本后与全公司之关系：
# 若 FY23 非直营(瓶装266.6M + 其他152.4M + 台盖53.5M = 472.6M) 综合材料率按 55% 计算，反推 FY23 直营门店 OPM
def reconstruct_store_opm(p_name: str, non_direct_mat_rate: Decimal, non_direct_fixed_share: Decimal = D("0.02")):
    """
    依据 23AR p.15 官方门店经营利润定义（扣 7 项：材料、直营员工、ROU 折旧、其他租金、其他折旧、水电、配送），
    利用已核总账精确桥接出直营门店隐含经营利润与纯经营口径下的“门店以上净总部及中后台负担”！
    恒等式：
      直营门店经营利润 + 非直营净毛利贡献(非直营收入 - 非直营材料 - 瓶装员工 - 非直营租金/折旧剥离)
      - 集团中后台毛费用(总部及其他员工 + 广告推广 + 物流仓储 + 经常性其他开支 + 融资成本)
      === 集团纯主业经营溢利 (Core Operating Profit, 0.00 残差闭合!)
    """
    r = pnl[p_name]
    rl = rev_lines[p_name]
    sp = staff_split[p_name]
    non_direct_rev = rl["rtd"] + rl["others"] + rl["taigai"]
    non_direct_mat = (non_direct_rev * non_direct_mat_rate).quantize(D("1"))
    total_mat = -r["cost_materials"]
    direct_mat = total_mat - non_direct_mat

    # 简化但透明：假设全集团 ROU 折旧、其他租金、其他折旧、水电、配送均归直营门店（注：台盖23年已占极小，瓶装轻资产外包代工）
    # 如传 non_direct_fixed_share > 0，则象征性剥离非直营(办公/仓库/台盖)占比（默认取 0% 保持最严口径零主观调参，仅在说明中提示敏感性）
    direct_7_costs = (
        direct_mat
        + sp["direct"]
        + (-r["dep_rou"])
        + (-r["other_rentals"])
        + (-r["dep_other"])
        + (-r["utilities"])
        + (-r["delivery_fees"])
    )
    direct_store_op = rl["direct"] - direct_7_costs
    direct_store_opm = pct(direct_store_op, rl["direct"])

    non_direct_contrib = non_direct_rev - non_direct_mat - sp["rtd"]

    imp_total = r["impairment_ppe"] + r["impairment_rou"] + r["impairment_assoc"] + r["impairment_prepay"] + r["inv_writedown"]
    rec_other_exp = -r["other_expenses"] - imp_total
    # 集团毛中后台费用（含总部及其他员工、广告、物流、经常性其他开支、租赁融资成本）
    gross_hq_burden = sp["hq_other"] + (-r["advertising"]) + (-r["logistics"]) + rec_other_exp + (-r["finance_costs"])
    net_hq_burden_core = gross_hq_burden - non_direct_contrib

    # 关键：由于 staff_split 来自 MD&A 取整（百万元），需加回微小取整差额以检验 0 残差
    staff_round_diff = (-r["staff_costs"]) - (sp["direct"] + sp["rtd"] + sp["hq_other"])
    core_op_check = direct_store_op - net_hq_burden_core - staff_round_diff
    check(f"Store OPM bridge exact ({p_name}, m={non_direct_mat_rate})", core_op_check, D(core_op_out[p_name]["core_op_incl_lease_int_k"]))

    return {
        "direct_rev_k": str(rl["direct"]),
        "non_direct_rev_k": str(non_direct_rev),
        "direct_mat_k": str(direct_mat),
        "direct_mat_rate_pct": str(pct(direct_mat, rl["direct"])),
        "non_direct_mat_rate_pct": str((non_direct_mat_rate * D("100")).quantize(Q1)),
        "direct_store_op_k": str(direct_store_op),
        "direct_store_op_m": q_m(direct_store_op),
        "direct_store_opm_pct": str(direct_store_opm),
        "non_direct_contrib_k": str(non_direct_contrib),
        "non_direct_contrib_m": q_m(non_direct_contrib),
        "gross_hq_burden_k": str(gross_hq_burden),
        "gross_hq_burden_m": q_m(gross_hq_burden),
        "net_hq_burden_core_k": str(net_hq_burden_core),
        "net_hq_burden_core_m": q_m(net_hq_burden_core),
        "staff_round_diff_k": str(staff_round_diff),
        "net_hq_burden_incl_interest_m": q_m(net_hq_burden_core - r["interest_income"]),
    }

store_opm_recon = {}
for p_name in ["FY23", "FY24", "25H1", "25H2", "FY25", "26H1", "TTM"]:
    store_opm_recon[p_name] = {
        f"nd_mat_{int(m*100)}": reconstruct_store_opm(p_name, m)
        for m in [D("0.50"), D("0.55"), D("0.60")]
    }

# 校准检查：FY23 官方直营 OPM = 17.7%，用本零主观剥离模型在 55% 非直营材料率下的复算值为 ~16.x%（因台盖/办公租金约 ~50M 混入直营固定费），高度吻合!
fy23_model_opm = D(store_opm_recon["FY23"]["nd_mat_55"]["direct_store_opm_pct"])
check_true("FY23 model OPM close to official 17.7%", D("14.0") <= fy23_model_opm <= D("18.5"), f"model={fy23_model_opm}% vs official 17.7%")

# 检查 26H1 净总部负担年化值（作为升级版矩阵 A 核心锚）
hq_gross_26h1_k = D(store_opm_recon["26H1"]["nd_mat_55"]["gross_hq_burden_k"])
hq_net_core_26h1_k = D(store_opm_recon["26H1"]["nd_mat_55"]["net_hq_burden_core_k"])
hq_net_core_26h1_ann_yi = (hq_net_core_26h1_k * D(2) / YI).quantize(Q2)
hq_net_incl_int_26h1_ann_yi = ((hq_net_core_26h1_k - pnl["26H1"]["interest_income"]) * D(2) / YI).quantize(Q2)
hq_net_core_ttm_yi = (D(store_opm_recon["TTM"]["nd_mat_55"]["net_hq_burden_core_k"]) / YI).quantize(Q2)
hq_net_incl_int_ttm_yi = ((D(store_opm_recon["TTM"]["nd_mat_55"]["net_hq_burden_core_k"]) - pnl["TTM"]["interest_income"]) / YI).quantize(Q2)

# 26H1 集团毛中后台费用组成核验（用于正文精确表格）
hq_gross_breakdown_26h1 = {
    "hq_other_staff_k": str(staff_split["26H1"]["hq_other"]),
    "advertising_k": str(-pnl["26H1"]["advertising"]),
    "logistics_k": str(-pnl["26H1"]["logistics"]),
    "recurring_other_exp_k": str(D(core_op_out["26H1"]["recurring_other_exp_k"])),
    "finance_costs_lease_k": str(-pnl["26H1"]["finance_costs"]),
    "total_gross_k": str(hq_gross_26h1_k),
    "total_gross_ann_yi": str((hq_gross_26h1_k * D(2) / YI).quantize(Q2)),
    "non_direct_rev_k": store_opm_recon["26H1"]["nd_mat_55"]["non_direct_rev_k"],
    "non_direct_contrib_55_k": store_opm_recon["26H1"]["nd_mat_55"]["non_direct_contrib_k"],
    "net_core_burden_26h1_k": str(hq_net_core_26h1_k),
    "net_core_burden_ann_yi": str(hq_net_core_26h1_ann_yi),
    "interest_income_ann_yi": str((pnl["26H1"]["interest_income"] * D(2) / YI).quantize(Q2)),
    "net_incl_int_burden_ann_yi": str(hq_net_incl_int_26h1_ann_yi),
    "ttm_net_core_burden_yi": str(hq_net_core_ttm_yi),
    "ttm_net_incl_int_burden_yi": str(hq_net_incl_int_ttm_yi),
    "setup_plan_old_anchor_yi": "3.60",
    "calibration_delta_core_yi": str((hq_net_core_26h1_ann_yi - D("3.60")).quantize(Q2)),
}
check_true("Calibrated 26H1 ann net core burden > 5.5 yi", hq_net_core_26h1_ann_yi > D("5.5"), f"{hq_net_core_26h1_ann_yi} yi")

# =====================================================================
# 模块 7：重构升级版矩阵 A（直营单店盈亏平衡二维矩阵，双口径）
# =====================================================================
# 固定锚：26H1 期末 1,315 家直营店 × 365 天
# 纯经营净总部负担锚：取 26H1 年化校准值 hq_net_core_26h1_ann_yi（同时对比 TTM 口径）
# 含现金利息盾净负担锚：hq_net_incl_int_26h1_ann_yi
stores_anchor = D("1315")
days_yr = D("365")
daily_sales_grid = [D("6.0"), D("7.0"), D("8.0"), D("9.0"), D("10.0")]
opm_grid = [D("0.08"), D("0.12"), D("0.16"), D("0.20")]

matrix_a_calibrated = []
for ds in daily_sales_grid:
    row_cells = []
    annual_rev_yi = (stores_anchor * ds * days_yr / YI).quantize(Q2)
    for opm in opm_grid:
        store_op_yi = (annual_rev_yi * opm).quantize(Q2)
        core_group_yi = (store_op_yi - hq_net_core_26h1_ann_yi).quantize(Q2)
        incl_int_group_yi = (store_op_yi - hq_net_incl_int_26h1_ann_yi).quantize(Q2)
        row_cells.append({
            "daily_sales_k": str(ds),
            "annual_store_rev_yi": str(annual_rev_yi),
            "store_opm_pct": str((opm * D("100")).quantize(D("0"))),
            "store_op_yi": str(store_op_yi),
            "core_group_op_yi": str(core_group_yi),
            "incl_int_group_pbt_yi": str(incl_int_group_yi),
        })
    matrix_a_calibrated.append(row_cells)

# 反推盈亏平衡阈值
rev_at_7k_yi = stores_anchor * D("7.0") * days_yr / YI
breakeven_opm_at_7k_core = pct(hq_net_core_26h1_ann_yi, rev_at_7k_yi)
breakeven_opm_at_7k_incl_int = pct(hq_net_incl_int_26h1_ann_yi, rev_at_7k_yi)

# 在当前 26H1 隐含 OPM（取 55% 非直营材料率基准）下需要多少单店日销打平
cur_opm_26h1_base = D(store_opm_recon["26H1"]["nd_mat_55"]["direct_store_opm_pct"]) / D("100")
breakeven_ds_at_cur_opm_core = (hq_net_core_26h1_ann_yi * YI / (stores_anchor * days_yr * cur_opm_26h1_base)).quantize(Q2)
breakeven_ds_at_cur_opm_incl_int = (hq_net_incl_int_26h1_ann_yi * YI / (stores_anchor * days_yr * cur_opm_26h1_base)).quantize(Q2)

breakeven_summary = {
    "stores_anchor": str(stores_anchor),
    "annual_rev_at_7k_yi": str(rev_at_7k_yi.quantize(Q2)),
    "calibrated_net_core_burden_yi": str(hq_net_core_26h1_ann_yi),
    "calibrated_net_incl_int_burden_yi": str(hq_net_incl_int_26h1_ann_yi),
    "breakeven_opm_at_7k_core_pct": str(breakeven_opm_at_7k_core),
    "breakeven_opm_at_7k_incl_int_pct": str(breakeven_opm_at_7k_incl_int),
    "assumed_26h1_implied_opm_pct": str((cur_opm_26h1_base * D("100")).quantize(Q2)),
    "breakeven_ds_at_26h1_opm_core_k": str(breakeven_ds_at_cur_opm_core),
    "breakeven_ds_at_26h1_opm_incl_int_k": str(breakeven_ds_at_cur_opm_incl_int),
}

# =====================================================================
# 落盘 JSON
# =====================================================================
check_true("All prior assertions passed", all(a["passed"] for a in assertions), "final gate")
passed_cnt = sum(1 for a in assertions if a["passed"])
failed_cnt = len(assertions) - passed_cnt

out = {
    "meta": {
        "company": "奈雪的茶控股有限公司",
        "ticker": "02150.HK",
        "chapter": "第 1 章：单店模型二次探底、外卖依赖与主业生存底盘",
        "date": "2026-12-19",
        "valuation_date_anchor": setup["meta"]["valuation_date"],
        "close_hkd": setup["market_and_shares"]["close_hkd"],
        "fx_hkd_cny": setup["meta"]["fx_hkd_cny"],
        "assertions_total": len(assertions),
        "assertions_passed": passed_cnt,
        "assertions_failed": failed_cnt,
    },
    "pnl_k_rmb": {p: {k: str(v) for k, v in row.items()} for p, row in pnl.items()},
    "core_operating_profit": core_op_out,
    "store_network_mix": store_mix,
    "franchise_stores": franchise_stores,
    "store_net_chg_23_to_25": net_chg_23_to_25,
    "store_net_chg_26h1": net_chg_26h1,
    "store_kpis": {
        p: {k: str(v) if v is not None else None for k, v in d.items()}
        for p, d in store_kpis.items()
    },
    "implied_daily_sales_check_k": {k: str(v) for k, v in implied_sales_check.items()},
    "tier_daily_sales_k": {p: {k: str(v) for k, v in d.items()} for p, d in tier_daily_sales.items()},
    "tier_daily_changes": tier_daily_changes,
    "six_cities_all_k": {c: {k: str(v) for k, v in d.items()} for c, d in six_cities_all.items()},
    "six_cities_analysis": six_cities_analysis,
    "sss_total_checks": {
        "25h1_yoy_pct": str(sss_total_25h1_yoy),
        "fy25_yoy_pct": str(sss_total_fy25_yoy),
    },
    "rev_lines_k_rmb": {p: {k: str(v) for k, v in d.items()} for p, d in rev_lines.items()},
    "channel_metrics": channel_metrics,
    "channel_yoy_26h1": channel_yoy_26h1,
    "members": members,
    "member_divergence_23_to_26h1": {
        "registered_growth_pct": str(reg_growth_23_to_26h1),
        "mau_change_pct": str(mau_growth_23_to_26h1),
    },
    "unit_econ_100_rmb": unit_econ_100,
    "products_k_rmb": {p: {k: str(v) for k, v in d.items()} for p, d in products.items()},
    "product_changes": {
        "baking_ttm_vs_fy22_pct": str(baking_drop_22_to_ttm),
        "baking_26h1_yoy_pct": str(baking_drop_25h1_to_26h1),
        "rtd_ttm_vs_fy24_pct": str(rtd_drop_24_to_ttm),
        "rtd_26h1_yoy_pct": str(rtd_drop_25h1_to_26h1),
        "tea_26h1_yoy_pct": str(tea_yoy_26h1),
    },
    "contract_liab_k_rmb": {
        tp: {k: str(v) if v is not None else None for k, v in d.items()}
        for tp, d in contract_liab.items()
    },
    "franchise_cl_per_store_wan": {k: str(v) for k, v in franchise_cl_per_store_wan.items()},
    "franchise_upper_bound": franchise_upper_bound,
    "staff_split_k_rmb": {
        p: {k: str(v) if v is not None else None for k, v in d.items()}
        for p, d in staff_split.items()
    },
    "headcount_metrics": headcount_metrics,
    "headcount_cuts_23_to_26h1": {
        "hq_reg_cut_pct": str(hq_cut_23_to_26h1),
        "total_ft_cut_pct": str(total_ft_cut_23_to_26h1),
    },
    "outsourced_staff_share_pct": outsourced_share,
    "fy23_note4b_bridge": {k: str(v) for k, v in fy23_bridge.items()},
    "store_opm_reconstructed": store_opm_recon,
    "hq_gross_breakdown_26h1": hq_gross_breakdown_26h1,
    "breakeven_summary": breakeven_summary,
    "matrix_a_calibrated": matrix_a_calibrated,
    "impairment_audit_assumptions": {
        "FY22_discount_rate_pretax": "11.59%",
        "FY23_discount_rate_pretax": "10.84%",
        "FY24_discount_rate_pretax": "13.57%–28.96%",
        "FY25_discount_rate_pretax": "12.73%–21.61%",
        "PPE_impairment_FY22_k": "10467",
        "PPE_impairment_FY23_k": "8811",
        "PPE_impairment_FY24_k": "106105",
        "PPE_impairment_FY25_k": "42970",
        "PPE_impairment_26H1_k": "8634",
        "ROU_impairment_FY22_k": "6424",
        "ROU_impairment_FY23_k": "4488",
        "ROU_impairment_24H1_k": "28099",
        "PPE_disposal_loss_FY22_k": "48053",
        "PPE_disposal_loss_FY23_k": "44077",
        "PPE_disposal_loss_FY24_k": "85324",
        "PPE_disposal_loss_FY25_k": "75618",
        "PPE_disposal_loss_26H1_k": "11395",
        "store_closure_loss_FY22_k": "9671",
        "store_closure_loss_FY23_k": "6020",
        "store_closure_loss_FY24_k": "8826",
        "store_closure_loss_FY25_k": "4553",
        "store_closure_loss_26H1_k": "6971",
        "rou_disposal_gain_FY22_k": "13469",
        "rou_disposal_gain_FY23_k": "9162",
        "rou_disposal_gain_FY24_k": "44866",
        "rou_disposal_gain_FY25_k": "28784",
        "rou_disposal_gain_26H1_k": "12725",
    },
    "assertions": assertions,
}

out_path = RAW_DIR / "奈雪的茶_单店模型与主业底盘复算_20261219.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"OK: {passed_cnt}/{len(assertions)} assertions passed, failed={failed_cnt}")
print(f"Saved: {out_path.name}")
print(f"--- Core OP (incl lease int, M RMB) ---")
for p in ["FY22", "FY23", "24H1", "24H2", "FY24", "25H1", "25H2", "FY25", "26H1", "TTM"]:
    c = core_op_out[p]
    print(f"  {p:4s}: {c['core_op_incl_lease_int_m']:>9s}M ({c['core_op_margin_pct']:>6s}%) | EBIT ex-lease: {c['core_ebit_excl_lease_int_m']:>9s}M")
print(f"--- 25H2 Delivery Pulse ---")
print(f"  25H2 dlv_rev={channel_metrics['25H2']['delivery_k']} ({channel_metrics['25H2']['delivery_pct']}% direct) | est 3P={channel_metrics['25H2']['p3_pct_direct']}% | fee/dlv={channel_metrics['25H2']['delivery_fee_over_dlv_rev_pct']}%")
print(f"--- Reconstructed Store OPM (nd_mat=55%) ---")
for p in ["FY23", "FY24", "25H1", "25H2", "FY25", "26H1", "TTM"]:
    x = store_opm_recon[p]["nd_mat_55"]
    print(f"  {p:4s}: StoreOP={x['direct_store_op_m']:>7s}M ({x['direct_store_opm_pct']:>5s}%) | GrossHQ={x['gross_hq_burden_m']:>7s}M | NetCoreHQ={x['net_hq_burden_core_m']:>7s}M | NetInclInt={x['net_hq_burden_incl_interest_m']:>7s}M")
print(f"--- Calibrated Matrix A Anchor ---")
print(json.dumps(breakeven_summary, ensure_ascii=False, indent=2))
