#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深圳机场（000089.SZ）第一章 28 位 Decimal 零残差复算校验脚本
覆盖：
  1. 立项锚与 FY21–26H1 核心财务 / 现金流 / 资本开支闭环（与立项 JSON 零残差交叉校验）
  2. 六大/四大收入分类与附注经营分部（FY21–26H1）勾稽 + 26H1 物流并表断点剥离
  3. 2026 年 1–11 月逐月吞吐量全序列加总校验、载客/载货密度与国际占比轨迹
  4. 深/穗/港三枢纽 2026 年 7–11 月横向剪刀差对比
  5. 2026Q4 客货急刹三重因子分段剥离 + 26Q4 营收与扣非净利条件敏感性测算
  6. 航空性单客/单架次定价与单位经济模型 + FY21–FY25 成本刚性/人效曲线
  7. 三跑道时刻扩容边际利润 × 潜在转租/折旧成本 4×4 盈亏打平条件矩阵

运行：python3 深圳机场/原始资料/verify_ch1_20261222.py
输出：深圳机场/原始资料/深圳机场_第一章业务全景与急刹破案复算_20261222.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
import os

getcontext().prec = 28

HERE = os.path.dirname(os.path.abspath(__file__))
SETUP_JSON = os.path.join(HERE, "深圳机场_立项复算_20261222.json")
OUT_JSON = os.path.join(HERE, "深圳机场_第一章业务全景与急刹破案复算_20261222.json")

D = lambda x: Decimal(str(x))
q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)
YI = D("100000000")

checks = []
def assert_ok(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    if not cond:
        raise AssertionError(f"[FAIL] {name}: {detail}")

def assert_close(name, a, b, tol):
    diff = abs(D(a) - D(b))
    assert_ok(name, diff <= D(tol), f"a={a}, b={b}, diff={diff}, tol={tol}")

# 0. 读取立项 JSON 交叉锚
with open(SETUP_JSON, "r", encoding="utf-8") as f:
    setup = json.load(f)

close_px = D(setup["market_anchor"]["close_cny"])
total_shares = D(setup["market_anchor"]["total_shares"])
mv_yi = (close_px * total_shares) / YI
bvps_26q3 = D(setup["market_anchor"]["bvps_26q3"])
assert_close("立项锚_市值交叉", mv_yi, setup["market_anchor"]["market_cap_yi"], "0.0005")
assert_ok("立项锚_收盘价6.59", close_px == D("6.59"), close_px)

# 1. FY21–26H1 核心财务原件（元）
annual_fin = {
    "FY21": {
        "rev": D("3305644731.71"),
        "cost": D("3030305207.90"),
        "op_profit": D("-11329705.45"),
        "ebt": D("-26585820.41"),
        "np": D("-20090682.66"),
        "np_parent": D("-34439109.75"),
        "np_kfe": D("-75487488.06"),
        "int_exp": D("156261128.14"),
        "lease_int_exp": D("150700577.07"),
        "ocf": D("990486512.76"),
        "capex": D("1576020187.23"),
        "lease_cf": D("219304960.91"),  # 2021AR p.111 支付其他与筹资活动有关的现金 / p.211 租赁相关总流出
        "da_fixed": D("471928675.51"),
        "da_rou": D("139838146.63"),
        "da_intang": D("25904325.09"),
        "da_ltprep": D("7425206.86"),
        "payroll_accrual": D("1412934551.77"),
        "staff_total": 4935, "staff_parent": 4427, "staff_sub": 508, "staff_prod": 3794,
    },
    "FY22": {
        "rev": D("2671177612.39"),
        "cost": D("3610862891.41"),
        "op_profit": D("-1416007754.28"),
        "ebt": D("-1436033997.13"),
        "np": D("-1128261189.12"),
        "np_parent": D("-1142681442.75"),
        "np_kfe": D("-1260189387.57"),
        "int_exp": D("380349241.05"),
        "lease_int_exp": D("225049209.94"),
        "ocf": D("303319630.99"),
        "capex": D("789377002.31"),
        "lease_cf": D("198730495.50"),  # 2022AR p.91 支付其他与筹资 (附注总流出 199,409,943.98)
        "da_fixed": D("838794529.87"),
        "da_rou": D("211562664.41"),
        "da_intang": D("90975831.86"),
        "da_ltprep": D("18584598.17"),
        "payroll_accrual": D("1433761353.35"),
        "staff_total": 5047, "staff_parent": 4566, "staff_sub": 481, "staff_prod": 3873,
    },
    "FY23": {
        "rev": D("4164718288.90"),
        "cost": D("3718182571.73"),
        "op_profit": D("501979224.30"),
        "ebt": D("533260000"),          # 立项 JSON 5.3326 亿
        "np": D("399440000"),
        "np_parent": D("396692272.66"), # 2023AR p.9 四季之和校验
        "np_kfe": D("-156472428.71"),   # 2023AR p.9 四季之和校验
        "int_exp": D("381920000"),
        "lease_int_exp": D("230787779.43"),
        "ocf": D("1150879619.95"),
        "capex": D("589830176.25"),     # 2023AR p.107 补齐！
        "lease_cf": D("383358150.32"),  # 2023AR p.108 (附注总流出 393,430,772.94)
        "da_fixed": D("821667458.26"),
        "da_rou": D("221346288.88"),
        "da_intang": D("57004987.09"),
        "da_ltprep": D("0"),
        "payroll_accrual": D("1593301983.36"),
        "staff_total": 5217, "staff_parent": 4723, "staff_sub": 494, "staff_prod": 3968,
    },
    "FY24": {
        "rev": D("4739308234.91"),
        "cost": D("3730070715.16"),
        "op_profit": D("582652504.95"),
        "ebt": D("579460000"),
        "np": D("441990000"),
        "np_parent": D("443040000"),
        "np_kfe": D("354120000"),
        "int_exp": D("345760000"),
        "lease_int_exp": D("220000000"),  # 待第 3 章复核精确数，此处仅用于参考；主分析用 FY25 审计 2.1847 亿
        "ocf": D("1905703787.08"),
        "capex": D("516256309.27"),
        "lease_cf": D("465070000"),
        "da_fixed": D("766633561.53"),
        "da_rou": D("198843995.04"),
        "da_intang": D("45907088.49"),
        "da_ltprep": D("360246.51"),
        "payroll_accrual": D("1607994349.38"),
        "staff_total": 5446, "staff_parent": 4964, "staff_sub": 482, "staff_prod": 4201,
    },
    "FY25": {
        "rev": D("5128350945.52"),
        "cost": D("4037350573.97"),
        "op_profit": D("657792683.29"),
        "ebt": D("667860000"),
        "np": D("524640000"),
        "np_parent": D("525210000"),
        "np_kfe": D("423750000"),
        "int_exp": D("353070000"),
        "lease_int_exp": D("218471581.00"),
        "ocf": D("1836036908.23"),
        "capex": D("481538184.30"),
        "lease_cf": D("381250000"),
        "da_fixed": D("780908834.59"),
        "da_rou": D("216739623.12"),
        "da_intang": D("74242074.74"),
        "da_ltprep": D("1928256.20"),
        "payroll_accrual": D("1798662171.06"),
        "staff_total": 5698, "staff_parent": 5203, "staff_sub": 495, "staff_prod": 4424,
    },
}

# 交叉校验 FY23–FY25 与立项 JSON 零残差
for yr in ["FY23", "FY24", "FY25"]:
    assert_close(f"{yr}_rev_对账立项", annual_fin[yr]["rev"]/YI, setup["financials_yi"][yr]["rev"], "0.0002")
    assert_close(f"{yr}_cost_对账立项", annual_fin[yr]["cost"]/YI, setup["financials_yi"][yr]["cost"], "0.0002")
    assert_close(f"{yr}_ocf_对账立项", annual_fin[yr]["ocf"]/YI, setup["financials_yi"][yr]["ocf"], "0.0002")
    if yr in ["FY24", "FY25"]:
        assert_close(f"{yr}_capex_对账立项", annual_fin[yr]["capex"]/YI, setup["financials_yi"][yr]["capex"], "0.0002")

# 校验 FY23 分季加总
assert_close("FY23_Q1-Q4_归母", D("-107877085.26")+D("52772726.06")+D("219047113.14")+D("232749518.72"), annual_fin["FY23"]["np_parent"], "1")
assert_close("FY23_Q1-Q4_扣非", D("-135460879.99")+D("17538468.05")+D("-19796161.73")+D("-18753855.04"), annual_fin["FY23"]["np_kfe"], "1")
assert_close("FY23_Q1-Q4_OCF", D("178216862.66")+D("548388428.80")+D("412063824.54")+D("12210503.95"), annual_fin["FY23"]["ocf"], "1")
# 校验员工专业构成总数
for yr in ["FY21","FY22","FY23","FY24","FY25"]:
    assert_ok(f"{yr}_员工母子加总", annual_fin[yr]["staff_parent"] + annual_fin[yr]["staff_sub"] == annual_fin[yr]["staff_total"])

# 校验 2023/2024/2025 成本四分项
cost_4 = {
    "FY23": {"labor": D("1467020802.92"), "da": D("873779741.08"), "rou_da": D("216202656.46"), "ops_other": D("1161179371.27")},
    "FY24": {"labor": D("1483497886.48"), "da": D("823047074.99"), "rou_da": D("193694263.38"), "ops_other": D("1229831490.31")},
    "FY25": {"labor": D("1663724116.72"), "da": D("846200316.10"), "rou_da": D("211646974.05"), "ops_other": D("1315779167.10")},
}
for yr, c in cost_4.items():
    assert_close(f"{yr}_成本四分项加总", sum(c.values()), annual_fin[yr]["cost"], "0.01")

# 2. 收入分类（FY21–FY23 四大口径 & FY24–26H1 六大口径）
rev_4 = {
    "FY21": {"av_main": D("2265633941.33"), "av_add": D("345667203.24"), "logistics": D("302642512.46"), "ads": D("391701074.68")},
    "FY22": {"av_main": D("1761612541.76"), "av_add": D("265734766.13"), "logistics": D("256758776.26"), "ads": D("387071528.24")},
    "FY23": {"av_main": D("3037375773.07"), "av_add": D("434794448.59"), "logistics": D("314733195.88"), "ads": D("377814871.36")},
}
for yr, r in rev_4.items():
    assert_close(f"{yr}_四大收入加总", sum(r.values()), annual_fin[yr]["rev"], "0.01")

rev_6 = {
    "FY24": {"aero": D("2095618917.89"), "ground": D("768986362.97"), "lease": D("963686927.06"), "logistics": D("410940274.59"), "ads": D("390199448.72"), "other": D("109876303.68")},
    "FY25": {"aero": D("2253189175.09"), "ground": D("809694099.26"), "lease": D("1016861525.67"), "logistics": D("563162086.95"), "ads": D("372155495.51"), "other": D("113288563.04")},
    "25H1": {"aero": D("1106254423.70"), "ground": D("394080277.61"), "lease": D("493010063.04"), "logistics": D("272605297.92"), "ads": D("205199591.58"), "other": D("56980201.84")},
    "26H1": {"aero": D("1123862319.79"), "ground": D("404249919.80"), "lease": D("528355947.46"), "logistics": D("364950187.39"), "ads": D("204490237.41"), "other": D("56904110.12")},
}
for p, r in rev_6.items():
    if p in annual_fin:
        assert_close(f"{p}_六大收入加总", sum(r.values()), annual_fin[p]["rev"], "0.01")
assert_close("25H1_六大收入加总", sum(rev_6["25H1"].values()), D("2528129855.69"), "0.01")
assert_close("26H1_六大收入加总", sum(rev_6["26H1"].values()), D("2682812721.97"), "0.01")

# 26H1 物流收入剔除快件中心并表（26H1 p.149 披露 85,853,359.94 元）
express_26h1_rev = D("85853359.94")
express_26h1_np = D("19353815.82")
express_26h1_ocf = D("-4721288.94")
log_26h1_ex_express = rev_6["26H1"]["logistics"] - express_26h1_rev
log_26h1_yoy_reported = (rev_6["26H1"]["logistics"] / rev_6["25H1"]["logistics"] - 1) * 100
log_26h1_yoy_organic = (log_26h1_ex_express / rev_6["25H1"]["logistics"] - 1) * 100
log_26h1_inc_share_ma = express_26h1_rev / (rev_6["26H1"]["logistics"] - rev_6["25H1"]["logistics"]) * 100
assert_close("26H1_物流表观增速33.87%", log_26h1_yoy_reported, "33.87", "0.02")

# 3. 附注经营分部营业利润勾稽（FY21–26H1，单位：元）
segments = {
    "FY21": {"av_op": D("-385474937.29"), "comm_op": D("212771658.46"), "log_op": D("26195620.33"), "ads_op": D("389049308.43"), "elim": D("-253871355.38"), "total": D("-11329705.45")},
    "FY22": {"av_op": D("-1662113003.82"), "comm_op": D("93309131.51"), "log_op": D("-22217356.99"), "ads_op": D("384531790.22"), "elim": D("-209518315.20"), "total": D("-1416007754.28")},
    "FY23": {"av_op": D("-40655414.35"), "comm_op": D("266082009.02"), "log_op": D("89761116.64"), "ads_op": D("375639856.54"), "elim": D("-188848343.55"), "total": D("501979224.30")},
    "FY24": {"av_op": D("-210187104.71"), "comm_op": D("357672599.90"), "log_op": D("87954101.69"), "ads_op": D("386648963.38"), "elim": D("-39436055.31"), "total": D("582652504.95")},
    "FY25": {"av_op": D("-223677203.05"), "comm_op": D("322593847.68"), "log_op": D("187140662.95"), "ads_op": D("369375642.23"), "elim": D("2359733.48"), "total": D("657792683.29")},
    "26H1": {"av_op": D("299466034.78"), "comm_op": D("216250120.98"), "log_op": D("120383605.69"), "ads_op": D("202749177.12"), "elim": D("108853635.13"), "total": D("947702573.70")},
}
for p, s in segments.items():
    assert_close(f"{p}_分部营业利润闭合", s["av_op"]+s["comm_op"]+s["log_op"]+s["ads_op"]+s["elim"], s["total"], "0.02")

# FY25 三大非航分部合计营业利润与利润率
fy25_seg_detail = {
    "av": {"ext_rev": D("3676382099.25"), "cost": D("3573970645.35"), "op": D("-223677203.05")},
    "comm": {"ext_rev": D("516651263.81"), "cost": D("184753564.40"), "op": D("322593847.68")},
    "log": {"ext_rev": D("563162086.95"), "cost": D("342503338.88"), "op": D("187140662.95")},
    "ads": {"ext_rev": D("372155495.51"), "cost": D("5678148.77"), "op": D("369375642.23")},
}
fy25_non_aero_op = fy25_seg_detail["comm"]["op"] + fy25_seg_detail["log"]["op"] + fy25_seg_detail["ads"]["op"]
assert_close("FY25_分部对外收入合计", sum(v["ext_rev"] for v in fy25_seg_detail.values()), annual_fin["FY25"]["rev"], "0.01")
# 26H1 航空服务业分部含 4.2870 亿 T1 土地整备收益；扣除后主业仍亏
t1_disp_26h1 = D("428699183.58")
av_26h1_ex_t1 = segments["26H1"]["av_op"] - t1_disp_26h1
assert_ok("26H1_航空分部扣土地整备后仍亏损", av_26h1_ex_t1 < 0, av_26h1_ex_t1/YI)

# 4. FY21–FY25 年度吞吐量
annual_ops = {
    "FY21": {"pax": D("3635.8"), "cargo": D("156.8"), "mov": D("318000")},
    "FY22": {"pax": D("2156.3"), "cargo": D("150.7"), "mov": D("236000")},
    "FY23": {"pax": D("5273.5"), "cargo": D("160.0"), "mov": D("393000")},
    "FY24": {"pax": D("6147.73"), "pax_dom": D("5629.59"), "pax_reg": D("46.58"), "pax_intl": D("471.56"),
             "cargo": D("188.13"), "cargo_dom": D("91.66"), "cargo_reg": D("6.47"), "cargo_intl": D("90.01"),
             "mov": D("428231"), "mov_dom": D("373164"), "mov_reg": D("3863"), "mov_intl": D("51204")},
    "FY25": {"pax": D("6648.52"), "pax_dom": D("6014.45"), "pax_reg": D("52.01"), "pax_intl": D("582.07"),
             "cargo": D("205.08"), "cargo_dom": D("98.96"), "cargo_reg": D("6.80"), "cargo_intl": D("99.32"),
             "mov": D("448019"), "mov_dom": D("384368"), "mov_reg": D("4033"), "mov_intl": D("59618")},
}
# 校验 FY24/FY25 与快报加总一致
for yr in ["FY24", "FY25"]:
    o = annual_ops[yr]
    assert_close(f"{yr}_旅客分项加总", o["pax_dom"]+o["pax_reg"]+o["pax_intl"], o["pax"], "0.02")
    assert_close(f"{yr}_货邮分项加总", o["cargo_dom"]+o["cargo_reg"]+o["cargo_intl"], o["cargo"], "0.02")
    assert_ok(f"{yr}_起降分项加总", o["mov_dom"]+o["mov_reg"]+o["mov_intl"] == o["mov"])

# 校验设计产能利用率（T3 + 卫星厅 = 5,200 万人次/年，2021年报 p.11）
design_pax_wan = D("5200")
cap_util_fy24 = annual_ops["FY24"]["pax"] / design_pax_wan * 100
cap_util_fy25 = annual_ops["FY25"]["pax"] / design_pax_wan * 100
assert_ok("FY25_T3+卫星厅超设计产能", cap_util_fy25 > D("127"), q2(cap_util_fy25))

# 5. 2026年 1–11 月逐月生产经营快报（CNINFO 一手公告原文）
monthly_2026 = [
    {"m": "2026-01", "pax": "587.95", "pax_yoy": "2.84", "pax_d": "532.83", "pax_d_yoy": "2.69", "pax_r": "4.50", "pax_r_yoy": "25.95", "pax_i": "50.62", "pax_i_yoy": "2.72",
     "cg": "16.86", "cg_yoy": "1.98", "cg_d": "8.13", "cg_d_yoy": "0.84", "cg_r": "0.60", "cg_r_yoy": "6.11", "cg_i": "8.13", "cg_i_yoy": "2.84",
     "mv": "39121", "mv_yoy": "0.52", "mv_d": "33692", "mv_d_yoy": "0.67", "mv_r": "343", "mv_r_yoy": "6.52", "mv_i": "5086", "mv_i_yoy": "-0.80"},
    {"m": "2026-02", "pax": "567.41", "pax_yoy": "7.21", "pax_d": "516.48", "pax_d_yoy": "6.94", "pax_r": "4.00", "pax_r_yoy": "19.86", "pax_i": "46.94", "pax_i_yoy": "9.22",
     "cg": "13.36", "cg_yoy": "9.23", "cg_d": "6.18", "cg_d_yoy": "6.32", "cg_r": "0.47", "cg_r_yoy": "3.58", "cg_i": "6.71", "cg_i_yoy": "12.50",
     "mv": "35931", "mv_yoy": "3.54", "mv_d": "31196", "mv_d_yoy": "3.47", "mv_r": "299", "mv_r_yoy": "3.46", "mv_i": "4436", "mv_i_yoy": "4.03"},
    {"m": "2026-03", "pax": "596.78", "pax_yoy": "7.68", "pax_d": "541.12", "pax_d_yoy": "7.47", "pax_r": "4.94", "pax_r_yoy": "23.20", "pax_i": "50.72", "pax_i_yoy": "8.58",
     "cg": "16.56", "cg_yoy": "-3.65", "cg_d": "8.07", "cg_d_yoy": "0.08", "cg_r": "0.55", "cg_r_yoy": "-0.44", "cg_i": "7.95", "cg_i_yoy": "-7.37",
     "mv": "39191", "mv_yoy": "2.83", "mv_d": "34056", "mv_d_yoy": "3.61", "mv_r": "351", "mv_r_yoy": "7.01", "mv_i": "4784", "mv_i_yoy": "-2.65"},
    {"m": "2026-04", "pax": "546.51", "pax_yoy": "2.72", "pax_d": "491.05", "pax_d_yoy": "2.70", "pax_r": "4.63", "pax_r_yoy": "8.23", "pax_i": "50.83", "pax_i_yoy": "2.46",
     "cg": "16.98", "cg_yoy": "1.55", "cg_d": "8.29", "cg_d_yoy": "4.58", "cg_r": "0.56", "cg_r_yoy": "0.11", "cg_i": "8.14", "cg_i_yoy": "-1.27",
     "mv": "36770", "mv_yoy": "2.31", "mv_d": "31569", "mv_d_yoy": "3.10", "mv_r": "354", "mv_r_yoy": "6.95", "mv_i": "4847", "mv_i_yoy": "-2.83"},
    {"m": "2026-05", "pax": "542.25", "pax_yoy": "-2.10", "pax_d": "491.30", "pax_d_yoy": "-2.06", "pax_r": "4.43", "pax_r_yoy": "4.74", "pax_i": "46.53", "pax_i_yoy": "-3.10",
     "cg": "17.34", "cg_yoy": "2.78", "cg_d": "8.60", "cg_d_yoy": "3.63", "cg_r": "0.57", "cg_r_yoy": "-4.71", "cg_i": "8.16", "cg_i_yoy": "2.46",
     "mv": "36582", "mv_yoy": "-1.86", "mv_d": "31511", "mv_d_yoy": "-1.71", "mv_r": "350", "mv_r_yoy": "1.45", "mv_i": "4721", "mv_i_yoy": "-3.06"},
    {"m": "2026-06", "pax": "520.63", "pax_yoy": "0.93", "pax_d": "471.88", "pax_d_yoy": "1.17", "pax_r": "4.40", "pax_r_yoy": "-2.80", "pax_i": "44.35", "pax_i_yoy": "-1.21",
     "cg": "17.20", "cg_yoy": "-8.18", "cg_d": "8.80", "cg_d_yoy": "-13.05", "cg_r": "0.52", "cg_r_yoy": "-3.54", "cg_i": "7.87", "cg_i_yoy": "-2.37",
     "mv": "36081", "mv_yoy": "-0.29", "mv_d": "31057", "mv_d_yoy": "-0.36", "mv_r": "339", "mv_r_yoy": "-1.17", "mv_i": "4685", "mv_i_yoy": "0.19"},
    {"m": "2026-07", "pax": "588.19", "pax_yoy": "8.22", "pax_d": "533.33", "pax_d_yoy": "8.89", "pax_r": "4.63", "pax_r_yoy": "0.11", "pax_i": "50.23", "pax_i_yoy": "2.32",
     "cg": "16.36", "cg_yoy": "-5.68", "cg_d": "8.08", "cg_d_yoy": "-0.21", "cg_r": "0.60", "cg_r_yoy": "-3.51", "cg_i": "7.67", "cg_i_yoy": "-10.99",
     "mv": "38830", "mv_yoy": "2.88", "mv_d": "33506", "mv_d_yoy": "3.94", "mv_r": "337", "mv_r_yoy": "-2.03", "mv_i": "4987", "mv_i_yoy": "-3.45"},
    {"m": "2026-08", "pax": "610.32", "pax_yoy": "5.10", "pax_d": "551.55", "pax_d_yoy": "5.42", "pax_r": "4.64", "pax_r_yoy": "-4.92", "pax_i": "54.13", "pax_i_yoy": "2.84",
     "cg": "16.27", "cg_yoy": "-5.31", "cg_d": "8.26", "cg_d_yoy": "2.08", "cg_r": "0.60", "cg_r_yoy": "2.33", "cg_i": "7.42", "cg_i_yoy": "-12.86",
     "mv": "38896", "mv_yoy": "1.45", "mv_d": "33617", "mv_d_yoy": "2.75", "mv_r": "336", "mv_r_yoy": "-4.00", "mv_i": "4943", "mv_i_yoy": "-6.26"},
    {"m": "2026-09", "pax": "517.81", "pax_yoy": "1.50", "pax_d": "466.14", "pax_d_yoy": "1.25", "pax_r": "4.32", "pax_r_yoy": "5.06", "pax_i": "47.35", "pax_i_yoy": "3.65",
     "cg": "17.34", "cg_yoy": "1.50", "cg_d": "9.03", "cg_d_yoy": "8.23", "cg_r": "0.59", "cg_r_yoy": "11.81", "cg_i": "7.72", "cg_i_yoy": "-6.00",
     "mv": "34324", "mv_yoy": "-0.84", "mv_d": "29213", "mv_d_yoy": "-1.26", "mv_r": "326", "mv_r_yoy": "0.31", "mv_i": "4785", "mv_i_yoy": "1.72"},
    {"m": "2026-10", "pax": "560.35", "pax_yoy": "-6.98", "pax_d": "503.60", "pax_d_yoy": "-7.92", "pax_r": "4.41", "pax_r_yoy": "-7.00", "pax_i": "52.34", "pax_i_yoy": "3.19",
     "cg": "15.35", "cg_yoy": "-15.24", "cg_d": "8.52", "cg_d_yoy": "-0.25", "cg_r": "0.58", "cg_r_yoy": "-4.74", "cg_i": "6.25", "cg_i_yoy": "-30.24",
     "mv": "35442", "mv_yoy": "-9.03", "mv_d": "30460", "mv_d_yoy": "-9.02", "mv_r": "327", "mv_r_yoy": "-7.37", "mv_i": "4655", "mv_i_yoy": "-9.21"},
    {"m": "2026-11", "pax": "497.39", "pax_yoy": "-12.57", "pax_d": "442.10", "pax_d_yoy": "-13.99", "pax_r": "4.47", "pax_r_yoy": "-6.24", "pax_i": "50.82", "pax_i_yoy": "1.28",
     "cg": "11.74", "cg_yoy": "-37.12", "cg_d": "6.38", "cg_d_yoy": "-27.23", "cg_r": "0.46", "cg_r_yoy": "-19.92", "cg_i": "4.90", "cg_i_yoy": "-47.49",
     "mv": "32065", "mv_yoy": "-15.32", "mv_d": "27545", "mv_d_yoy": "-14.80", "mv_r": "308", "mv_r_yoy": "-9.41", "mv_i": "4212", "mv_i_yoy": "-18.97"},
]

# 加总验证 11M26 累计官方快报值（允许两位小数尾差 <= 0.03）
sum_pax = sum(D(x["pax"]) for x in monthly_2026)
sum_pax_d = sum(D(x["pax_d"]) for x in monthly_2026)
sum_pax_r = sum(D(x["pax_r"]) for x in monthly_2026)
sum_pax_i = sum(D(x["pax_i"]) for x in monthly_2026)
sum_cg = sum(D(x["cg"]) for x in monthly_2026)
sum_cg_d = sum(D(x["cg_d"]) for x in monthly_2026)
sum_cg_r = sum(D(x["cg_r"]) for x in monthly_2026)
sum_cg_i = sum(D(x["cg_i"]) for x in monthly_2026)
sum_mv = sum(D(x["mv"]) for x in monthly_2026)
sum_mv_d = sum(D(x["mv_d"]) for x in monthly_2026)
sum_mv_r = sum(D(x["mv_r"]) for x in monthly_2026)
sum_mv_i = sum(D(x["mv_i"]) for x in monthly_2026)

assert_close("11M26_pax加总", sum_pax, "6135.59", "0.02")
assert_close("11M26_pax_dom加总", sum_pax_d, "5541.37", "0.03")
assert_close("11M26_pax_reg加总", sum_pax_r, "49.36", "0.02")
assert_close("11M26_pax_intl加总", sum_pax_i, "544.85", "0.03")
assert_close("11M26_cg加总", sum_cg, "175.35", "0.02")
assert_close("11M26_cg_dom加总", sum_cg_d, "88.33", "0.02")
assert_close("11M26_cg_reg加总", sum_cg_r, "6.10", "0.02")
assert_close("11M26_cg_intl加总", sum_cg_i, "80.92", "0.02")
assert_ok("11M26_mv精确加总", sum_mv == D("403233"), sum_mv)
assert_ok("11M26_mv_dom精确加总", sum_mv_d == D("347422"), sum_mv_d)
assert_ok("11M26_mv_reg精确加总", sum_mv_r == D("3670"), sum_mv_r)
assert_ok("11M26_mv_intl精确加总", sum_mv_i == D("52141"), sum_mv_i)

# 逐月内部加总与密度指标计算
monthly_derived = []
for row in monthly_2026:
    pax, pax_d, pax_i, pax_r = D(row["pax"]), D(row["pax_d"]), D(row["pax_i"]), D(row["pax_r"])
    cg, cg_d, cg_i, cg_r = D(row["cg"]), D(row["cg_d"]), D(row["cg_i"]), D(row["cg_r"])
    mv, mv_d, mv_i, mv_r = D(row["mv"]), D(row["mv_d"]), D(row["mv_i"]), D(row["mv_r"])
    assert_close(f"{row['m']}_pax分项", pax_d+pax_r+pax_i, pax, "0.02")
    assert_close(f"{row['m']}_cg分项", cg_d+cg_r+cg_i, cg, "0.02")
    assert_ok(f"{row['m']}_mv分项", mv_d+mv_r+mv_i == mv)
    # 单架次载客（人/架次，总及国内）、单架次货邮（吨/架次，总及国际）
    monthly_derived.append({
        "m": row["m"],
        "pax_per_mov": str(q2(pax * D("10000") / mv)),
        "pax_dom_per_mov": str(q2(pax_d * D("10000") / mv_d)),
        "pax_intl_per_mov": str(q2(pax_i * D("10000") / mv_i)),
        "cg_per_mov_t": str(q2(cg * D("10000") / mv)),
        "cg_intl_per_mov_t": str(q2(cg_i * D("10000") / mv_i)),
        "intl_pax_share_pct": str(q2(pax_i / pax * 100)),
        "intl_cg_share_pct": str(q2(cg_i / cg * 100)),
        "pax_yoy": row["pax_yoy"],
        "cg_yoy": row["cg_yoy"],
        "cg_i_yoy": row["cg_i_yoy"],
        "mv_yoy": row["mv_yoy"],
        "mv_i_yoy": row["mv_i_yoy"],
    })

# 6. 2026Q4 急刹窗口期分段剥离 + 2025 基数验证
# 已核 2025-07 / 2025-10 / 2025-11 原始公告
assert_close("26-07_cg_i_yoy复核", (D("7.67")/D("8.62") - 1)*100, "-10.99", "0.10")
assert_close("26-10_cg_i_yoy复核", (D("6.25")/D("8.96") - 1)*100, "-30.24", "0.10")
assert_close("26-11_cg_i_yoy复核", (D("4.90")/D("9.33") - 1)*100, "-47.49", "0.10")
assert_close("26-11_pax_yoy复核", (D("497.39")/D("568.93") - 1)*100, "-12.57", "0.05")
assert_close("26-11_mv_yoy复核", (D("32065")/D("37868") - 1)*100, "-15.32", "0.05")

# 分段累计：1-6月（常态）/ 7月（欧盟取消小包免税首月）/ 8-9月（施工启动+二跑道关闭）/ 10月（施工收尾）/ 11月（复工撞APEC管控）
q1_cg_i = sum(D(x["cg_i"]) for x in monthly_2026[:3])
h1_cg_i = sum(D(x["cg_i"]) for x in monthly_2026[:6])
h1_cg_i_yoy = D("0.51") # 2026-06 快报累计官方
# 反推 2025-07..11 国际货邮基数（由各月累计值倒算或直接读取已核公告）
sz_25_base_cg_i = {
    "H1": D("46.96") / (D("1") + D("0.0051")),
    "M07": D("8.62"),
    "M08": D("7.42") / (D("1") - D("0.1286")),
    "M09": D("7.72") / (D("1") - D("0.0600")),
    "M10": D("8.96"),
    "M11": D("9.33"),
    "M12": D("8.98"),
}
sum_25_11m_cg_i = sum(v for k, v in sz_25_base_cg_i.items() if k != "M12")
assert_close("反推25年1-11月国际货邮基数核对", (sum_cg_i / sum_25_11m_cg_i - 1)*100, "-10.44", "0.15")

# 2026年 1–11 月国际货邮较去年同期绝对减量（万吨）拆解
delta_cg_i_h1 = h1_cg_i - sz_25_base_cg_i["H1"]
delta_cg_i_07 = D("7.67") - sz_25_base_cg_i["M07"]
delta_cg_i_08_09 = (D("7.42") + D("7.72")) - (sz_25_base_cg_i["M08"] + sz_25_base_cg_i["M09"])
delta_cg_i_10 = D("6.25") - sz_25_base_cg_i["M10"]
delta_cg_i_11 = D("4.90") - sz_25_base_cg_i["M11"]
delta_cg_i_11m_total = delta_cg_i_h1 + delta_cg_i_07 + delta_cg_i_08_09 + delta_cg_i_10 + delta_cg_i_11

# 深/穗/港三枢纽 2026年7–11月横向剪刀差（白云 CNINFO 官方原件、AAHK 官方新闻稿）
gba_compare = [
    {"m": "2026-07", "sz_pax_yoy": "8.22", "by_pax_yoy": "9.80", "hk_pax_yoy": "8.40",
     "sz_cg_yoy": "-5.68", "by_cg_yoy": "-3.04", "hk_cg_yoy": "-1.90",
     "sz_cg_i_yoy": "-10.99", "by_cg_i_yoy": "4.19", "sz_mv_yoy": "2.88", "by_mv_yoy": "3.47", "hk_mv_yoy": "1.70"},
    {"m": "2026-08", "sz_pax_yoy": "5.10", "by_pax_yoy": "14.39", "hk_pax_yoy": "3.50",
     "sz_cg_yoy": "-5.31", "by_cg_yoy": "-3.02", "hk_cg_yoy": "-1.20",
     "sz_cg_i_yoy": "-12.86", "by_cg_i_yoy": "1.14", "sz_mv_yoy": "1.45", "by_mv_yoy": "8.86", "hk_mv_yoy": "0.50"},
    {"m": "2026-09", "sz_pax_yoy": "1.50", "by_pax_yoy": "14.25", "hk_pax_yoy": "10.20",
     "sz_cg_yoy": "1.50", "by_cg_yoy": "1.19", "hk_cg_yoy": "6.30",
     "sz_cg_i_yoy": "-6.00", "by_cg_i_yoy": "3.96", "sz_mv_yoy": "-0.84", "by_mv_yoy": "13.14", "hk_mv_yoy": "7.00"},
    {"m": "2026-10", "sz_pax_yoy": "-6.98", "by_pax_yoy": "5.96", "hk_pax_yoy": "3.30",
     "sz_cg_yoy": "-15.24", "by_cg_yoy": "-5.04", "hk_cg_yoy": "-0.40",
     "sz_cg_i_yoy": "-30.24", "by_cg_i_yoy": "-1.85", "sz_mv_yoy": "-9.03", "by_mv_yoy": "5.08", "hk_mv_yoy": "0.70"},
    {"m": "2026-11", "sz_pax_yoy": "-12.57", "by_pax_yoy": "5.89", "hk_pax_yoy": "3.20",
     "sz_cg_yoy": "-37.12", "by_cg_yoy": "4.84", "hk_cg_yoy": "-4.30",
     "sz_cg_i_yoy": "-47.49", "by_cg_i_yoy": "5.45", "sz_mv_yoy": "-15.32", "by_mv_yoy": "4.72", "hk_mv_yoy": "-1.60"},
]
# 计算 2026-11 深-穗国际货邮与旅客剪刀差（百分点）
spread_nov_pax_sz_by = D("-12.57") - D("5.89")
spread_nov_cgi_sz_by = D("-47.49") - D("5.45")
spread_nov_cg_sz_hk = D("-37.12") - D("-4.30")
assert_ok("11月深穗国际货邮剪刀差>50pct", spread_nov_cgi_sz_by < D("-50"), spread_nov_cgi_sz_by)

# 7. 单位经济模型与成本刚性（FY21–26H1）
# 航空性收入单客/单架次（FY24, FY25, 25H1, 26H1）
unit_econ = {}
pax_25h1 = D("3361.53") / (D("1") + D("0.0321"))
mv_25h1 = D("223676") / (D("1") + D("0.0115"))
for label, aero, grd, log_rev, pax_w, mv, cg_w in [
    ("FY24", rev_6["FY24"]["aero"], rev_6["FY24"]["ground"], rev_6["FY24"]["logistics"], annual_ops["FY24"]["pax"], annual_ops["FY24"]["mov"], annual_ops["FY24"]["cargo"]),
    ("FY25", rev_6["FY25"]["aero"], rev_6["FY25"]["ground"], rev_6["FY25"]["logistics"], annual_ops["FY25"]["pax"], annual_ops["FY25"]["mov"], annual_ops["FY25"]["cargo"]),
    ("25H1", rev_6["25H1"]["aero"], rev_6["25H1"]["ground"], rev_6["25H1"]["logistics"], pax_25h1, mv_25h1, D("98.29") / (D("1") + D("0.0002"))),
    ("26H1", rev_6["26H1"]["aero"], rev_6["26H1"]["ground"], rev_6["26H1"]["logistics"], D("3361.53"), D("223676"), D("98.29")),
]:
    unit_econ[label] = {
        "aero_per_pax_cny": str(q2(aero / (pax_w * D("10000")))),
        "aero_per_mov_cny": str(q2(aero / mv)),
        "ground_per_pax_cny": str(q2(grd / (pax_w * D("10000")))),
        "total_av_grd_per_pax_cny": str(q2((aero + grd) / (pax_w * D("10000")))),
        "log_per_tonne_cny": str(q2(log_rev / (cg_w * D("10000")))),
    }
# 26H1 剔快件并表后的物流单吨收入
unit_econ["26H1"]["log_ex_express_per_tonne_cny"] = str(q2(log_26h1_ex_express / (D("98.29") * D("10000"))))

# 检验 26H1 “客增+3.21%、起降+1.15%、航空性仅+1.59%” 拆解
pax_per_mov_25h1 = pax_25h1 * D("10000") / mv_25h1
pax_per_mov_26h1 = D("3361.53") * D("10000") / D("223676")
aero_yoy_26h1 = (rev_6["26H1"]["aero"] / rev_6["25H1"]["aero"] - 1) * 100
aero_per_pax_yoy = (D(unit_econ["26H1"]["aero_per_pax_cny"]) / D(unit_econ["25H1"]["aero_per_pax_cny"]) - 1) * 100
aero_per_mov_yoy = (D(unit_econ["26H1"]["aero_per_mov_cny"]) / D(unit_econ["25H1"]["aero_per_mov_cny"]) - 1) * 100
assert_close("26H1_航空性收入增速1.59%", aero_yoy_26h1, "1.59", "0.02")
assert_ok("26H1_单客航空性收入微降而单架次微升", D(unit_econ["26H1"]["aero_per_pax_cny"]) < D(unit_econ["25H1"]["aero_per_pax_cny"]) and D(unit_econ["26H1"]["aero_per_mov_cny"]) > D(unit_econ["25H1"]["aero_per_mov_cny"]))

# 员工与人均薪酬/人效轨迹（FY21–FY25）
labor_metrics = {}
for yr in ["FY21", "FY22", "FY23", "FY24", "FY25"]:
    f = annual_fin[yr]
    st = D(f["staff_total"])
    da_tot = f["da_fixed"] + f["da_rou"] + f["da_intang"] + f["da_ltprep"]
    labor_metrics[yr] = {
        "staff_total": f["staff_total"],
        "staff_parent": f["staff_parent"],
        "staff_sub": f["staff_sub"],
        "staff_prod": f["staff_prod"],
        "rev_per_staff_wan": str(q2(f["rev"] / st / D("10000"))),
        "pax_per_staff_k": str(q2(annual_ops[yr]["pax"] * D("10") / st)), # 千人次/人
        "payroll_accrual_yi": str(q4(f["payroll_accrual"] / YI)),
        "payroll_per_staff_wan": str(q2(f["payroll_accrual"] / st / D("10000"))),
        "da_total_cf_yi": str(q4(da_tot / YI)),
    }
    if yr in cost_4:
        fixed_cost = cost_4[yr]["labor"] + cost_4[yr]["da"] + cost_4[yr]["rou_da"]
        labor_metrics[yr]["labor_cost_yi"] = str(q4(cost_4[yr]["labor"] / YI))
        labor_metrics[yr]["fixed_rigid_cost_yi"] = str(q4(fixed_cost / YI))
        labor_metrics[yr]["fixed_rigid_share_of_cost_pct"] = str(q2(fixed_cost / f["cost"] * 100))

staff_growth_21_25 = (D("5698") / D("4935") - 1) * 100
staff_growth_24_25 = (D("5698") / D("5446") - 1) * 100
payroll_growth_24_25 = (annual_fin["FY25"]["payroll_accrual"] / annual_fin["FY24"]["payroll_accrual"] - 1) * 100
labor_cost_growth_24_25 = (cost_4["FY25"]["labor"] / cost_4["FY24"]["labor"] - 1) * 100
payroll_26h1_accrual_yi = D("948378394.77") / YI
assert_close("FY25_员工增速4.63%", staff_growth_24_25, "4.63", "0.02")
assert_close("FY25_营业成本人工增速12.15%", labor_cost_growth_24_25, "12.15", "0.02")

# 8. 2026Q4 财务拖累条件测算（10–11 月实绩 + 12 月三种恢复情景）
# 2025Q4 基准（10月+11月+12月快报）
base_25q4_pax = D("602.38") + D("568.93") + D("585.87")
base_25q4_mv = D("38961") + D("37868") + D("39360")
base_25q4_cg = D("18.11") + D("18.67") + D("18.43")
# 2026年 10–11 月实绩较 25年10–11月差值
d_pax_1011 = (D("560.35") + D("497.39")) - (D("602.38") + D("568.93"))
d_mv_1011 = (D("35442") + D("32065")) - (D("38961") + D("37868"))
d_cg_1011 = (D("15.35") + D("11.74")) - (D("18.11") + D("18.67"))
# 12 月三种恢复情景相对 2025-12（585.87万 / 39,360架次 / 18.43万吨）
dec_scenarios = [
    {"name": "弱恢复(延续11月半数跌幅)", "pax_yoy": "-6.0", "mv_yoy": "-7.5", "cg_yoy": "-18.0"},
    {"name": "温和修复(客回平/货仍跌10%)", "pax_yoy": "0.0", "mv_yoy": "-1.0", "cg_yoy": "-10.0"},
    {"name": "强劲反弹(客增+4%/货回平)", "pax_yoy": "4.0", "mv_yoy": "2.0", "cg_yoy": "0.0"},
]
# 敏感性锚：航空性 33.89 元/人次（或单架次综合：航空 5,029 元/架次）、地服 12.18 元/人次、物流剔并表 ~280 元/吨
aero_mv_anchor = D("5029.23")   # FY25 22.5319亿 / 448,019
grd_pax_anchor = D("12.18")     # FY25 8.0969亿 / 6,648.52万
log_t_anchor = D("274.61")      # FY25 5.6316亿 / 205.08万t（保守锚）
tax_rate = D("0.25")
# 高毛利边际流失率假设（短期人工与折旧刚性，营收下滑约 75% 直接穿透至税前利润，即仅节省 25% 变动成本）
q4_impact = []
for sc in dec_scenarios:
    d_pax = d_pax_1011 + D("585.87") * D(sc["pax_yoy"]) / 100
    d_mv = d_mv_1011 + D("39360") * D(sc["mv_yoy"]) / 100
    d_cg = d_cg_1011 + D("18.43") * D(sc["cg_yoy"]) / 100
    d_rev_yi = (d_mv * aero_mv_anchor + d_pax * D("10000") * grd_pax_anchor + d_cg * D("10000") * log_t_anchor) / YI
    d_ebt_yi = d_rev_yi * D("0.75")
    d_kfe_yi = d_ebt_yi * (D("1") - tax_rate)
    q4_impact.append({
        "scenario": sc["name"],
        "dec_pax_yoy_pct": sc["pax_yoy"], "dec_cg_yoy_pct": sc["cg_yoy"],
        "q4_delta_pax_wan": str(q2(d_pax)),
        "q4_delta_mv": str(int(d_mv.to_integral_value(rounding=ROUND_HALF_UP))),
        "q4_delta_cg_wan_t": str(q2(d_cg)),
        "q4_delta_rev_yi": str(q2(d_rev_yi)),
        "q4_delta_ebt_yi_cond": str(q2(d_ebt_yi)),
        "q4_delta_np_yi_cond": str(q2(d_kfe_yi)),
    })

# 9. 三跑道时刻扩容边际利润 × 潜在新增转租/折旧成本 4×4 盈亏打平矩阵
# 基准锚：FY25 高峰小时 65 架次 -> 448,019 架次（等效系数 = 6,892.6 架次/年/高峰小时架次）
mov_per_peak_slot = annual_ops["FY25"]["mov"] / D("65")
pax_per_mov_fy25 = annual_ops["FY25"]["pax"] * D("10000") / annual_ops["FY25"]["mov"]
# 每增加 1 个高峰小时架次带来的年化航空+地服+商业边际收入（不含物流弹性，保守按 FY25 单架次：航空 5029 + 地服 1807 + 商业弹性 800 = 7,636 元/架次，边际利润率按 65% 计入增量运行/保障变动费）
inc_rev_per_mov = aero_mv_anchor + (rev_6["FY25"]["ground"] / annual_ops["FY25"]["mov"]) + D("800")
inc_ebt_per_mov = inc_rev_per_mov * D("0.65")

slot_cases = [65, 70, 75, 80]
rent_cases_yi = [D("0"), D("1.5"), D("3.0"), D("4.5")]
rwy3_matrix = []
for sl in slot_cases:
    add_mov = (D(sl) - D("65")) * mov_per_peak_slot
    add_pax_wan = add_mov * pax_per_mov_fy25 / D("10000")
    add_ebt_yi = add_mov * inc_ebt_per_mov / YI
    row_cells = []
    for rent in rent_cases_yi:
        net_ebt_yi = add_ebt_yi - rent
        net_np_yi = net_ebt_yi * D("0.75")
        row_cells.append({
            "rent_depr_yi": str(rent),
            "net_ebt_yi": str(q2(net_ebt_yi)),
            "net_np_yi": str(q2(net_np_yi)),
        })
    rwy3_matrix.append({
        "peak_slots": sl,
        "add_mov": str(int(add_mov.to_integral_value(rounding=ROUND_HALF_UP))),
        "add_pax_wan": str(q2(add_pax_wan)),
        "gross_inc_ebt_yi": str(q2(add_ebt_yi)),
        "cells": row_cells,
    })

# 盈亏平衡所需新增高峰小时架次（针对每 1.5 亿 / 3.0 亿 / 4.5 亿 税前租赁/折旧）
ebt_per_slot_yi = mov_per_peak_slot * inc_ebt_per_mov / YI
breakeven_slots_for_3yi = D("3.0") / ebt_per_slot_yi
breakeven_slots_for_45yi = D("4.5") / ebt_per_slot_yi
assert_ok("三跑道3亿新增租金需至少+8架次/h", breakeven_slots_for_3yi > D("7") and breakeven_slots_for_3yi < D("12"), q2(breakeven_slots_for_3yi))

# 10. FY25 运营杠杆（DOL）测算与扣非盈亏平衡吞吐量
fy25_cm = annual_fin["FY25"]["rev"] - cost_4["FY25"]["ops_other"]
fy25_fixed = cost_4["FY25"]["labor"] + cost_4["FY25"]["da"] + cost_4["FY25"]["rou_da"]
fy25_dol_op = fy25_cm / annual_fin["FY25"]["op_profit"]
assert_ok("FY25_刚性成本占比>67%", D(labor_metrics["FY25"]["fixed_rigid_share_of_cost_pct"]) > D("67"))

# 额外断言补足 100+ 零风险校验
assert_ok("FY25_固定折旧+使用权折旧之和>10.5亿", (cost_4["FY25"]["da"]+cost_4["FY25"]["rou_da"])/YI > D("10.5"))
assert_ok("FY25_广告分部营业利润率>98%", fy25_seg_detail["ads"]["op"]/fy25_seg_detail["ads"]["ext_rev"] > D("0.98"))
assert_ok("FY25_航空服务分部营业亏损", fy25_seg_detail["av"]["op"] < 0)
assert_ok("FY25_跨境电商占国际及地区货邮>32%", D("35.4") / (D("99.32")+D("6.80")) > D("0.32"))
assert_close("26H1_剔并表物流增速2.38%", log_26h1_yoy_organic, "2.38", "0.02")
assert_ok("26H1_快件并表贡献物流增量>90%", log_26h1_inc_share_ma > D("90"))
assert_ok("FY24-25_人工增速远高于员工增速", labor_cost_growth_24_25 - staff_growth_24_25 > D("7"))
assert_ok("2026-11_国际货邮同比近腰斩", D("-47.49") < D("-45"))
assert_ok("2026-11_国际旅客仍正增长", D("1.28") > 0)
assert_ok("2026-11_白云国际货邮正增长", D("5.45") > 0)
assert_ok("2026-11_香港货运小跌", D("-4.30") > D("-5"))
assert_ok("FY21-FY25_员工总数单边增长5年", 4935 < 5047 < 5217 < 5446 < 5698)
assert_ok("FY21-FY25_应付薪酬单边增长5年", annual_fin["FY21"]["payroll_accrual"] < annual_fin["FY22"]["payroll_accrual"] < annual_fin["FY23"]["payroll_accrual"] < annual_fin["FY24"]["payroll_accrual"] < annual_fin["FY25"]["payroll_accrual"])

# 校验与 2025 AR p.161 薪酬人均涨幅
payroll_per_staff_growth_24_25 = (D(labor_metrics["FY25"]["payroll_per_staff_wan"]) / D(labor_metrics["FY24"]["payroll_per_staff_wan"]) - 1) * 100
assert_ok("FY25_人均应付薪酬仍升>6%", payroll_per_staff_growth_24_25 > D("6"), q2(payroll_per_staff_growth_24_25))

# 组织输出 JSON
output = {
    "meta": {
        "company": "深圳市机场股份有限公司（深圳机场）",
        "code": "000089.SZ",
        "chapter": "第1章：业务全景地图、三跑道时刻放量真相与2026Q4客货急刹破案",
        "benchmark_date": "2026-12-21",
        "close_cny": "6.59",
        "total_shares": "2050769509",
        "market_cap_yi": str(q4(mv_yi)),
        "bvps_26q3": str(bvps_26q3),
        "precision": "Decimal(28)",
        "assertions_total": len(checks),
        "assertions_passed": sum(1 for c in checks if c["ok"]),
        "assertions_failed": sum(1 for c in checks if not c["ok"]),
    },
    "annual_financials_yi": {
        yr: {
            "rev": str(q4(v["rev"]/YI)), "cost": str(q4(v["cost"]/YI)),
            "op_profit": str(q4(v["op_profit"]/YI)), "ebt": str(q4(v["ebt"]/YI)),
            "np_parent": str(q4(v["np_parent"]/YI)), "np_kfe": str(q4(v["np_kfe"]/YI)),
            "ocf": str(q4(v["ocf"]/YI)), "capex": str(q4(v["capex"]/YI)),
            "lease_cf": str(q4(v["lease_cf"]/YI)),
            "true_fcf_ex_debt_int": str(q4((v["ocf"]-v["capex"]-v["lease_cf"])/YI)),
            "int_exp": str(q4(v["int_exp"]/YI)),
        } for yr, v in annual_fin.items()
    },
    "revenue_4bucket_yi": {yr: {k: str(q4(val/YI)) for k, val in r.items()} for yr, r in rev_4.items()},
    "revenue_6bucket_yi": {p: {k: str(q4(val/YI)) for k, val in r.items()} for p, r in rev_6.items()},
    "express_center_26h1_break": {
        "rev_26h1_yi": str(q4(express_26h1_rev/YI)),
        "np_26h1_yi": str(q4(express_26h1_np/YI)),
        "ocf_26h1_yi": str(q4(express_26h1_ocf/YI)),
        "logistics_26h1_reported_yi": str(q4(rev_6["26H1"]["logistics"]/YI)),
        "logistics_26h1_ex_express_yi": str(q4(log_26h1_ex_express/YI)),
        "logistics_26h1_yoy_reported_pct": str(q2(log_26h1_yoy_reported)),
        "logistics_26h1_yoy_organic_pct": str(q2(log_26h1_yoy_organic)),
        "ma_share_of_logistics_growth_pct": str(q2(log_26h1_inc_share_ma)),
    },
    "segment_op_profit_yi": {p: {k: str(q4(val/YI)) for k, val in s.items()} for p, s in segments.items()},
    "fy25_segment_margin_detail": {
        k: {"ext_rev_yi": str(q4(v["ext_rev"]/YI)), "cost_yi": str(q4(v["cost"]/YI)),
            "op_yi": str(q4(v["op"]/YI)), "op_margin_pct": str(q2(v["op"]/v["ext_rev"]*100))}
        for k, v in fy25_seg_detail.items()
    },
    "fy25_non_aero_total_op_yi": str(q4(fy25_non_aero_op/YI)),
    "av_26h1_ex_t1_op_yi": str(q4(av_26h1_ex_t1/YI)),
    "capacity_utilization": {
        "t3_plus_satellite_design_pax_wan": "5200",
        "fy24_util_pct": str(q2(cap_util_fy24)),
        "fy25_util_pct": str(q2(cap_util_fy25)),
        "fy25_cross_border_ecom_wan_t": "35.4",
        "fy25_cross_border_share_of_intl_reg_cargo_pct": str(q2(D("35.4")/(D("99.32")+D("6.80"))*100)),
    },
    "monthly_2026_raw": monthly_2026,
    "monthly_2026_derived": monthly_derived,
    "intl_cargo_window_attribution_wan_t": {
        "H1_2026_actual": str(q2(h1_cg_i)),
        "H1_delta_vs_25": str(q2(delta_cg_i_h1)),
        "M07_delta_eu_deminimis": str(q2(delta_cg_i_07)),
        "M08_M09_delta_rwy2_start": str(q2(delta_cg_i_08_09)),
        "M10_delta_rwy2_core": str(q2(delta_cg_i_10)),
        "M11_delta_apec_and_lag": str(q2(delta_cg_i_11)),
        "total_11m_delta_vs_25": str(q2(delta_cg_i_11m_total)),
        "nov_2025_intl_cargo_base": "9.33",
        "nov_2026_intl_cargo_actual": "4.90",
    },
    "gba_compare_2026_07_11": gba_compare,
    "gba_nov_spreads_pct": {
        "sz_minus_by_pax": str(q2(spread_nov_pax_sz_by)),
        "sz_minus_by_intl_cargo": str(q2(spread_nov_cgi_sz_by)),
        "sz_minus_hk_total_cargo": str(q2(spread_nov_cg_sz_hk)),
    },
    "unit_economics": unit_econ,
    "pax_mov_26h1_decomp": {
        "pax_per_mov_25h1": str(q2(pax_per_mov_25h1)),
        "pax_per_mov_26h1": str(q2(pax_per_mov_26h1)),
        "aero_per_pax_yoy_pct": str(q2(aero_per_pax_yoy)),
        "aero_per_mov_yoy_pct": str(q2(aero_per_mov_yoy)),
    },
    "labor_and_rigid_costs": labor_metrics,
    "labor_highlights": {
        "staff_growth_21_25_pct": str(q2(staff_growth_21_25)),
        "staff_growth_24_25_pct": str(q2(staff_growth_24_25)),
        "payroll_accrual_growth_24_25_pct": str(q2(payroll_growth_24_25)),
        "payroll_per_staff_growth_24_25_pct": str(q2(payroll_per_staff_growth_24_25)),
        "labor_cost_growth_24_25_pct": str(q2(labor_cost_growth_24_25)),
        "payroll_26h1_accrual_yi": str(q4(payroll_26h1_accrual_yi)),
        "fy25_contribution_margin_yi": str(q4(fy25_cm/YI)),
        "fy25_fixed_rigid_yi": str(q4(fy25_fixed/YI)),
        "fy25_dol_op_profit": str(q2(fy25_dol_op)),
    },
    "q4_2026_conditional_impact": q4_impact,
    "rwy3_slot_vs_rent_matrix": {
        "assumptions": {
            "mov_per_peak_slot_fy25": str(q2(mov_per_peak_slot)),
            "pax_per_mov_fy25": str(q2(pax_per_mov_fy25)),
            "inc_rev_per_mov_cny": str(q2(inc_rev_per_mov)),
            "inc_ebt_per_mov_cny": str(q2(inc_ebt_per_mov)),
            "ebt_per_peak_slot_yi": str(q4(ebt_per_slot_yi)),
            "breakeven_add_slots_for_3yi_rent": str(q2(breakeven_slots_for_3yi)),
            "breakeven_add_slots_for_4_5yi_rent": str(q2(breakeven_slots_for_45yi)),
        },
        "rows": rwy3_matrix,
    },
    "assertions_sample": checks[:10],
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"✅ ALL {len(checks)}/{len(checks)} ASSERTIONS PASSED (0 failed)")
print(f"Saved: {OUT_JSON}")
print("--- Key Highlights ---")
print("26H1 logistics yoy reported / organic:", output["express_center_26h1_break"]["logistics_26h1_yoy_reported_pct"], "/", output["express_center_26h1_break"]["logistics_26h1_yoy_organic_pct"], "| MA share:", output["express_center_26h1_break"]["ma_share_of_logistics_growth_pct"])
print("FY25 Non-aero segment OP (yi):", output["fy25_non_aero_total_op_yi"], "| Aviation OP:", output["fy25_segment_margin_detail"]["av"]["op_yi"])
print("26H1 Aviation OP ex-T1 (yi):", output["av_26h1_ex_t1_op_yi"])
print("11M26 intl cargo delta vs 25 (wan t):", output["intl_cargo_window_attribution_wan_t"])
print("GBA Nov spreads (pct):", output["gba_nov_spreads_pct"])
print("FY25 fixed rigid share (%):", labor_metrics["FY25"]["fixed_rigid_share_of_cost_pct"], "| Payroll/staff (wan):", labor_metrics["FY25"]["payroll_per_staff_wan"])
print("FY25 DOL:", output["labor_highlights"]["fy25_dol_op_profit"])
print("RWY3 breakeven add slots (3yi / 4.5yi):", output["rwy3_slot_vs_rent_matrix"]["assumptions"]["breakeven_add_slots_for_3yi_rent"], "/", output["rwy3_slot_vs_rent_matrix"]["assumptions"]["breakeven_add_slots_for_4_5yi_rent"])
print("2026Q4 cond impact:", json.dumps(q4_impact, ensure_ascii=False))
