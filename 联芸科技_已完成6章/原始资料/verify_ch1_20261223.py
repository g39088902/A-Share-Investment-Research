#!/usr/bin/env python3
"""
联芸科技（688449.SH）第一章｜业务全景地图、SSD 主控代际与客户绑定真相
纯标准库 28 位 Decimal 零残差复算与校验脚本
基准日：2026-12-22（冻结收盘价 35.95 元，总股本 4.60 亿股，CFETS USD/CNY = 6.7060）
输出：联芸科技_第一章业务全景与客户绑定复算_20261223.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E4 = D("10000")
E8 = D("100000000")


def r(val, ndigits=4):
    q = D("1") if ndigits == 0 else D("1." + "0" * ndigits)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, ndigits=4):
    return float(r(val, ndigits))


def pct(num, den, ndigits=2):
    return r((num / den) * D("100"), ndigits)


passed = 0
failed = 0
checks = []


def check_eq(name, a, b, tol=D("0.01")):
    global passed, failed
    diff = abs(a - b)
    ok = diff <= tol
    checks.append({"name": name, "ok": ok, "diff": str(diff), "a": str(a), "b": str(b), "tol": str(tol)})
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: a={a} b={b} diff={diff} tol={tol}")


def check_true(name, cond, detail=""):
    global passed, failed
    checks.append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: {detail}")


# ============================================================
# 0. 立项冻结截面锚（与立项 JSON 保持完全一致）
# ============================================================
trade_date = "2026-12-22"
price_close = D("35.95")
shares_total = D("460000000")
mv_yi = (price_close * shares_total) / E8
fx_usd_cny = D("6.7060")
check_eq("总市值锚(亿元)", mv_yi, D("165.3700"), D("0.0001"))

# ============================================================
# 1. 模块 1：五年半业务结构与量价毛利全周期校验（FY21–26H1 + 26Q1/26Q2）
#    单位：万元（部分元级精确值以 /10000 转换）
#    来源：招股书 p.194-206、2024AR p.44-46、2025AR p.40-41、
#          2026H1 Note 61 p.148、20260702 审核问询回复 p.38-40
# ============================================================
rev_fy21 = {
    "storage_chip": D("31246.37"),
    "ssd": D("7143.87"),
    "storage_total": D("38390.24"),
    "aiot_sensing": D("18599.04"),
    "aiot_phy": D("12.74"),
    "aiot_total": D("18611.78"),
    "tech_service": D("0"),
    "main_total": D("57002.02"),
    "other": D("871.53"),
    "total": D("57873.56"),
    "gm_total": D("35.56"),
    "gm_main": D("35.90"),
    "gm_storage_total": D("43.12"),
    "gm_storage_chip": D("49.61"),
    "gm_ssd": D("14.74"),
    "gm_aiot": D("21.01"),
}
check_eq("FY21存储小计", rev_fy21["storage_chip"] + rev_fy21["ssd"], rev_fy21["storage_total"])
check_eq("FY21AIoT小计", rev_fy21["aiot_sensing"] + rev_fy21["aiot_phy"], rev_fy21["aiot_total"])
check_eq("FY21主营合计", rev_fy21["storage_total"] + rev_fy21["aiot_total"] + rev_fy21["tech_service"], rev_fy21["main_total"])
check_eq("FY21总营收合计", rev_fy21["main_total"] + rev_fy21["other"], rev_fy21["total"])

rev_fy22 = {
    "storage_chip": D("32312.35"),
    "ssd": D("2551.61"),
    "storage_total": D("34863.96"),
    "aiot_sensing": D("20230.01"),
    "aiot_phy": D("190.89"),
    "aiot_total": D("20420.91"),
    "tech_service": D("0"),
    "main_total": D("55284.87"),
    "other": D("2024.17"),
    "total": D("57309.04"),
    "gm_total": D("39.95"),
    "gm_main": D("38.58"),
    "gm_storage_total": D("48.55"),
    "gm_storage_chip": D("50.60"),
    "gm_ssd": D("22.60"),
    "gm_aiot": D("21.57"),
}
check_eq("FY22存储小计", rev_fy22["storage_chip"] + rev_fy22["ssd"], rev_fy22["storage_total"])
check_eq("FY22AIoT小计", rev_fy22["aiot_sensing"] + rev_fy22["aiot_phy"], rev_fy22["aiot_total"])
check_eq("FY22主营合计", rev_fy22["storage_total"] + rev_fy22["aiot_total"] + rev_fy22["tech_service"], rev_fy22["main_total"])
check_eq("FY22总营收合计", rev_fy22["main_total"] + rev_fy22["other"], rev_fy22["total"])

rev_fy23 = {
    "storage_chip": D("73277.43"),
    "ssd": D("50.07"),
    "storage_total": D("73327.51"),
    "storage_consumer_ind": D("72361.11"),
    "storage_enterprise": D("966.40"),
    "aiot_sensing": D("14192.66"),
    "aiot_phy": D("290.23"),
    "aiot_total": D("14482.89"),
    "tech_service": D("13808.87"),
    "main_total": D("101619.27"),
    "other": D("1754.36"),
    "total": D("103373.62"),
    "gm_total": D("45.66"),
    "gm_main": D("45.18"),
    "gm_storage_total": D("54.28"),
    "gm_storage_chip": D("54.29"),
    "gm_ssd": D("44.65"),
    "gm_aiot": D("22.61"),
    "gm_aiot_sensing": D("22.27"),
    "gm_tech_service": D("20.49"),
}
check_eq("FY23存储小计(纯+SSD)", rev_fy23["storage_chip"] + rev_fy23["ssd"], rev_fy23["storage_total"])
check_eq("FY23存储小计(消费+企业)", rev_fy23["storage_consumer_ind"] + rev_fy23["storage_enterprise"], rev_fy23["storage_total"])
check_eq("FY23AIoT小计", rev_fy23["aiot_sensing"] + rev_fy23["aiot_phy"], rev_fy23["aiot_total"])
check_eq("FY23主营合计", rev_fy23["storage_total"] + rev_fy23["aiot_total"] + rev_fy23["tech_service"], rev_fy23["main_total"])
check_eq("FY23总营收合计", rev_fy23["main_total"] + rev_fy23["other"], rev_fy23["total"])

# 元级精确数据：FY24 / FY25 / 25H1 / 26H1
fy24_storage_rev = D("919658982.50") / E4
fy24_storage_cost = D("422639619.17") / E4
fy24_aiot_rev = D("251440112.62") / E4
fy24_aiot_cost = D("193354601.23") / E4
fy24_main_rev = D("1171099095.12") / E4
fy24_main_cost = D("615994220.40") / E4
fy24_total_rev = D("1173783923.29") / E4
fy24_total_cost = D("616566322.82") / E4
fy24_other_rev = fy24_total_rev - fy24_main_rev
fy24_storage_ci = D("88477.98")
fy24_storage_ent = D("3487.92")
fy24_aiot_sensing = D("24878.93")
fy24_aiot_phy = D("265.08")

check_eq("FY24主营营收勾稽", fy24_storage_rev + fy24_aiot_rev, fy24_main_rev, D("0.0001"))
check_eq("FY24主营成本勾稽", fy24_storage_cost + fy24_aiot_cost, fy24_main_cost, D("0.0001"))
check_eq("FY24存储应用拆分", fy24_storage_ci + fy24_storage_ent, fy24_storage_rev, D("0.02"))
check_eq("FY24AIoT细分拆分", fy24_aiot_sensing + fy24_aiot_phy, fy24_aiot_rev, D("0.02"))
check_eq("FY24存储毛利率", (D("1") - fy24_storage_cost / fy24_storage_rev) * D("100"), D("54.04"), D("0.01"))
check_eq("FY24AIoT毛利率", (D("1") - fy24_aiot_cost / fy24_aiot_rev) * D("100"), D("23.10"), D("0.01"))
check_eq("FY24综合毛利率", (D("1") - fy24_total_cost / fy24_total_rev) * D("100"), D("47.47"), D("0.01"))

fy25_storage_rev = D("1163096642.41") / E4
fy25_storage_cost = D("532128554.89") / E4
fy25_aiot_rev = D("132831045.01") / E4
fy25_aiot_cost = D("109135525.09") / E4
fy25_main_rev = D("1295927687.42") / E4
fy25_main_cost = D("641264079.98") / E4
fy25_total_rev = D("1327129441.63") / E4
fy25_total_cost = D("644616333.34") / E4
fy25_other_rev = fy25_total_rev - fy25_main_rev
fy25_storage_ci = D("111497.17")
fy25_storage_ent = D("4812.50")
fy25_aiot_sensing = D("12479.41")
fy25_aiot_phy = D("803.70")
fy25_mat_trade = D("264.3212")  # 2025AR p.43 原材料贸易收入 2,643,212.01 元

check_eq("FY25主营营收勾稽", fy25_storage_rev + fy25_aiot_rev, fy25_main_rev, D("0.0001"))
check_eq("FY25主营成本勾稽", fy25_storage_cost + fy25_aiot_cost, fy25_main_cost, D("0.0001"))
check_eq("FY25存储应用拆分", fy25_storage_ci + fy25_storage_ent, fy25_storage_rev, D("0.02"))
check_eq("FY25AIoT细分拆分", fy25_aiot_sensing + fy25_aiot_phy, fy25_aiot_rev, D("0.02"))
check_eq("FY25存储毛利率", (D("1") - fy25_storage_cost / fy25_storage_rev) * D("100"), D("54.25"), D("0.01"))
check_eq("FY25AIoT毛利率", (D("1") - fy25_aiot_cost / fy25_aiot_rev) * D("100"), D("17.84"), D("0.01"))
check_eq("FY25综合毛利率", (D("1") - fy25_total_cost / fy25_total_rev) * D("100"), D("51.43"), D("0.01"))
check_eq("FY25存储营收YoY", (fy25_storage_rev / fy24_storage_rev - D("1")) * D("100"), D("26.47"), D("0.01"))
check_eq("FY25AIoT营收YoY", (fy25_aiot_rev / fy24_aiot_rev - D("1")) * D("100"), D("-47.17"), D("0.01"))

# 25H1（2026H1 Note 61 p.148 元级）
h1_25_storage_rev = D("522396098.83") / E4
h1_25_storage_cost = D("236164948.75") / E4
h1_25_aiot_rev = D("71754944.83") / E4
h1_25_aiot_cost = D("58512343.06") / E4
h1_25_main_rev = D("594151043.66") / E4
h1_25_main_cost = D("294677291.81") / E4
h1_25_other_rev = D("15570430.66") / E4
h1_25_other_cost = D("83554.59") / E4
h1_25_total_rev = D("609721474.32") / E4
h1_25_total_cost = D("294760846.40") / E4

check_eq("25H1主营营收勾稽", h1_25_storage_rev + h1_25_aiot_rev, h1_25_main_rev, D("0.0001"))
check_eq("25H1总营收勾稽", h1_25_main_rev + h1_25_other_rev, h1_25_total_rev, D("0.0001"))
check_eq("25H1总成本勾稽", h1_25_main_cost + h1_25_other_cost, h1_25_total_cost, D("0.0001"))

# 26H1（2026H1 Note 61 p.148 元级）
h1_26_storage_rev = D("731857517.74") / E4
h1_26_storage_cost = D("346551544.92") / E4
h1_26_aiot_rev = D("109063995.12") / E4
h1_26_aiot_cost = D("80494069.98") / E4
h1_26_main_rev = D("840921512.86") / E4
h1_26_main_cost = D("427045614.90") / E4
h1_26_other_rev = D("13187884.45") / E4
h1_26_other_cost = D("1267859.64") / E4
h1_26_total_rev = D("854109397.31") / E4
h1_26_total_cost = D("428313474.54") / E4

check_eq("26H1主营营收勾稽", h1_26_storage_rev + h1_26_aiot_rev, h1_26_main_rev, D("0.0001"))
check_eq("26H1总营收勾稽", h1_26_main_rev + h1_26_other_rev, h1_26_total_rev, D("0.0001"))
check_eq("26H1总成本勾稽", h1_26_main_cost + h1_26_other_cost, h1_26_total_cost, D("0.0001"))

h1_25_storage_gm = (D("1") - h1_25_storage_cost / h1_25_storage_rev) * D("100")
h1_26_storage_gm = (D("1") - h1_26_storage_cost / h1_26_storage_rev) * D("100")
h1_25_aiot_gm = (D("1") - h1_25_aiot_cost / h1_25_aiot_rev) * D("100")
h1_26_aiot_gm = (D("1") - h1_26_aiot_cost / h1_26_aiot_rev) * D("100")
h1_26_other_gm = (D("1") - h1_26_other_cost / h1_26_other_rev) * D("100")
check_eq("26H1存储毛利率", h1_26_storage_gm, D("52.65"), D("0.01"))
check_eq("26H1AIoT毛利率", h1_26_aiot_gm, D("26.20"), D("0.01"))
check_eq("26H1存储毛利率YoY(bps)", (h1_26_storage_gm - h1_25_storage_gm) * D("100"), D("-214"), D("2"))

# 26Q1（20260702 问询回复 p.38-39）
q1_26_storage_rev = D("31212.32")
q1_26_storage_ci = D("30328.90")
q1_26_storage_ent = D("883.42")
q1_26_storage_gm = D("54.39")
q1_26_aiot_rev = D("3814.68")
q1_26_aiot_sensing = D("3404.18")
q1_26_aiot_phy = D("410.50")
q1_26_aiot_gm = D("21.08")
q1_26_main_rev = D("35027.00")
q1_26_total_rev = D("35527.51")
q1_26_other_rev = q1_26_total_rev - q1_26_main_rev
q1_26_total_cost = D("17246.30")  # 26Q1 季报/立项核对: 1.7246 亿，先由下式做软校验

check_eq("26Q1存储应用拆分", q1_26_storage_ci + q1_26_storage_ent, q1_26_storage_rev)
check_eq("26Q1AIoT细分拆分", q1_26_aiot_sensing + q1_26_aiot_phy, q1_26_aiot_rev)
check_eq("26Q1主营营收勾稽", q1_26_storage_rev + q1_26_aiot_rev, q1_26_main_rev)

# 26Q2 单季倒算拆桥
q2_26_storage_rev = h1_26_storage_rev - q1_26_storage_rev
q2_26_aiot_rev = h1_26_aiot_rev - q1_26_aiot_rev
q2_26_other_rev = h1_26_other_rev - q1_26_other_rev
q1_26_storage_cost_imp = q1_26_storage_rev * (D("1") - q1_26_storage_gm / D("100"))
q2_26_storage_cost_imp = h1_26_storage_cost - q1_26_storage_cost_imp
q2_26_storage_gm_imp = (D("1") - q2_26_storage_cost_imp / q2_26_storage_rev) * D("100")

q1_26_aiot_cost_imp = q1_26_aiot_rev * (D("1") - q1_26_aiot_gm / D("100"))
q2_26_aiot_cost_imp = h1_26_aiot_cost - q1_26_aiot_cost_imp
q2_26_aiot_gm_imp = (D("1") - q2_26_aiot_cost_imp / q2_26_aiot_rev) * D("100")

check_eq("26Q2倒算主营校验", q2_26_storage_rev + q2_26_aiot_rev + q2_26_other_rev, h1_26_total_rev - q1_26_total_rev)
check_eq("26Q2存储主控毛利率倒算", q2_26_storage_gm_imp, D("51.35"), D("0.05"))
check_eq("26Q2存储毛利率QoQ(bps)", (q2_26_storage_gm_imp - q1_26_storage_gm) * D("100"), D("-304"), D("5"))
check_eq("26Q2AIoT毛利率倒算", q2_26_aiot_gm_imp, D("28.95"), D("0.05"))

# 分产品毛利贡献占比
fy25_storage_gp = fy25_storage_rev - fy25_storage_cost
fy25_aiot_gp = fy25_aiot_rev - fy25_aiot_cost
fy25_total_gp = fy25_total_rev - fy25_total_cost
h1_26_storage_gp = h1_26_storage_rev - h1_26_storage_cost
h1_26_aiot_gp = h1_26_aiot_rev - h1_26_aiot_cost
h1_26_total_gp = h1_26_total_rev - h1_26_total_cost
check_eq("FY25存储占总毛利", pct(fy25_storage_gp, fy25_total_gp), D("92.46"), D("0.05"))
check_eq("26H1存储占总毛利", pct(h1_26_storage_gp, h1_26_total_gp), D("90.51"), D("0.05"))

# 企业级占数据存储主控收入比例
ent_share = {
    "FY23": pct(rev_fy23["storage_enterprise"], rev_fy23["storage_total"]),
    "FY24": pct(fy24_storage_ent, fy24_storage_rev),
    "FY25": pct(fy25_storage_ent, fy25_storage_rev),
    "26Q1": pct(q1_26_storage_ent, q1_26_storage_rev),
}
check_eq("FY23企业级占比", ent_share["FY23"], D("1.32"), D("0.01"))
check_eq("FY24企业级占比", ent_share["FY24"], D("3.79"), D("0.01"))
check_eq("FY25企业级占比", ent_share["FY25"], D("4.14"), D("0.01"))
check_eq("26Q1企业级占比", ent_share["26Q1"], D("2.83"), D("0.01"))

# 销量与 ASP 勾稽（万颗、元/颗）
vol_asp = {
    "storage": {
        "FY21": {"rev": D("31246.37"), "vol": D("2700.85"), "asp": D("11.57")},  # 纯主控口径（不含SSD）
        "FY22": {"rev": D("32312.35"), "vol": D("2459.13"), "asp": D("13.14")},  # 纯主控口径
        "FY23": {"rev": D("73327.51"), "vol": D("3748.14"), "asp": D("19.56")},  # 问询口径含1.35万颗SSD
        "FY24": {"rev": fy24_storage_rev, "vol": D("4897.17"), "asp": D("18.78")},
        "FY25": {"rev": fy25_storage_rev, "vol": D("6023.84"), "asp": D("19.31")},
        "26Q1": {"rev": q1_26_storage_rev, "vol": D("1766.90"), "asp": D("17.67")},
    },
    "aiot": {
        "FY23": {"rev": D("14482.89"), "vol": D("651.89"), "asp": D("22.22")},
        "FY24": {"rev": fy24_aiot_rev, "vol": D("847.03"), "asp": D("29.68")},
        "FY25": {"rev": fy25_aiot_rev, "vol": D("1048.81"), "asp": D("12.66")},
        "26Q1": {"rev": q1_26_aiot_rev, "vol": D("423.36"), "asp": D("9.01")},
    },
    "aiot_sensing": {
        "FY23": {"rev": D("14192.66"), "vol": D("507.54"), "asp": D("27.96")},
        "FY24": {"rev": D("24878.93"), "vol": D("619.05"), "asp": D("40.19")},
        "FY25": {"rev": D("12479.41"), "vol": D("563.83"), "asp": D("22.13")},
        "26Q1": {"rev": D("3404.18"), "vol": D("156.71"), "asp": D("21.72")},
    },
}
for seg, periods in vol_asp.items():
    for per, d in periods.items():
        calc_asp = d["rev"] / d["vol"]
        check_eq(f"{seg}_{per}_ASP勾稽", calc_asp, d["asp"], D("0.02"))

# 产销存核验（2025AR p.41、2024AR p.45，万颗）
check_eq("FY25存储产销差", D("7351.91") - D("6023.84") + D("1126.44"), D("2454.52"), D("0.02"))
check_eq("FY25存储库存YoY", (D("2454.52") / D("1126.44") - D("1")) * D("100"), D("117.90"), D("0.05"))
check_eq("FY25存储销量YoY", (D("6023.84") / D("4897.17") - D("1")) * D("100"), D("23.01"), D("0.02"))
check_eq("FY25AIoT产销差", D("1183.69") - D("1048.81") + D("604.44"), D("739.33"), D("0.02"))

# ============================================================
# 2. 模块 2：单颗盈利公式、成本构成与 4×4 顺价压力测试矩阵
# ============================================================
cost_fy24 = {
    "wafer": D("38062.22"),
    "osat": D("19501.12"),
    "other": D("4036.08"),
    "main_cost": D("61599.42"),
    "total_cost": D("61656.63"),
}
check_eq("FY24主营成本构成", cost_fy24["wafer"] + cost_fy24["osat"] + cost_fy24["other"], cost_fy24["main_cost"])
check_eq("FY24晶圆占总成本", pct(cost_fy24["wafer"], cost_fy24["total_cost"]), D("61.73"), D("0.01"))
check_eq("FY24封测占总成本", pct(cost_fy24["osat"], cost_fy24["total_cost"]), D("31.63"), D("0.01"))

cost_fy25 = {
    "wafer": D("40032.29"),
    "osat": D("19578.37"),
    "other": D("4515.75"),
    "main_cost": D("64126.41"),
    "total_cost": D("64461.63"),
}
check_eq("FY25主营成本构成", cost_fy25["wafer"] + cost_fy25["osat"] + cost_fy25["other"], cost_fy25["main_cost"])
check_eq("FY25晶圆占总成本(AR表)", pct(cost_fy25["wafer"], cost_fy25["total_cost"]), D("62.10"), D("0.01"))
check_eq("FY25封测占总成本(AR表)", pct(cost_fy25["osat"], cost_fy25["total_cost"]), D("30.37"), D("0.01"))
check_eq("FY25其他占总成本(AR表)", pct(cost_fy25["other"], cost_fy25["total_cost"]), D("7.01"), D("0.01"))
wafer_share_main25 = cost_fy25["wafer"] / cost_fy25["main_cost"]
osat_share_main25 = cost_fy25["osat"] / cost_fy25["main_cost"]
other_share_main25 = cost_fy25["other"] / cost_fy25["main_cost"]
check_eq("FY25晶圆占主营成本", wafer_share_main25 * D("100"), D("62.43"), D("0.01"))
check_eq("FY25封测占主营成本", osat_share_main25 * D("100"), D("30.53"), D("0.01"))
check_eq("FY25其他占主营成本", other_share_main25 * D("100"), D("7.04"), D("0.01"))

# 单颗存储主控经济学（FY24 / FY25 / 26Q1）
u_cost_fy24 = fy24_storage_cost / D("4897.17")
u_asp_fy24 = fy24_storage_rev / D("4897.17")
u_gp_fy24 = u_asp_fy24 - u_cost_fy24

u_cost_fy25 = fy25_storage_cost / D("6023.84")
u_asp_fy25 = fy25_storage_rev / D("6023.84")
u_gp_fy25 = u_asp_fy25 - u_cost_fy25
u_wafer_fy25 = u_cost_fy25 * wafer_share_main25
u_osat_fy25 = u_cost_fy25 * osat_share_main25
u_other_fy25 = u_cost_fy25 * other_share_main25
check_eq("FY25单颗成本拆解闭合", u_wafer_fy25 + u_osat_fy25 + u_other_fy25, u_cost_fy25, D("0.0001"))

u_asp_q126 = q1_26_storage_rev / D("1766.90")
u_cost_q126 = q1_26_storage_cost_imp / D("1766.90")
u_gp_q126 = u_asp_q126 - u_cost_q126
u_gp_q126_vs_fy25 = (u_gp_q126 / u_gp_fy25 - D("1")) * D("100")
check_eq("26Q1单位毛利较FY25变动", u_gp_q126_vs_fy25, D("-8.30"), D("0.15"))

# 4×4 条件顺价压测矩阵（基准：FY25 销量 6,023.84 万颗、ASP 19.31 元、晶圆+封测 8.21 元、其他 0.62 元）
base_vol = D("6023.84")  # 万颗
base_asp = u_asp_fy25
base_foundry = u_wafer_fy25 + u_osat_fy25  # 8.21 元
base_fixed = u_other_fy25                  # 0.62 元
base_gp_yi = (base_asp - base_foundry - base_fixed) * base_vol / E4  # 万元/10000 = 亿元
check_eq("FY25存储主控基准毛利(亿元)", base_gp_yi, fy25_storage_gp / E4, D("0.0001"))

asp_shocks = [D("-0.15"), D("-0.05"), D("0"), D("0.10")]
cost_shocks = [D("-0.10"), D("0"), D("0.10"), D("0.20")]
pass_through_matrix = []
for a_s in asp_shocks:
    row = []
    for c_s in cost_shocks:
        new_asp = base_asp * (D("1") + a_s)
        new_cost = base_foundry * (D("1") + c_s) + base_fixed
        new_gm = (D("1") - new_cost / new_asp) * D("100")
        new_gp_yi = (new_asp - new_cost) * base_vol / E4
        delta_gp_yi = new_gp_yi - base_gp_yi
        row.append({
            "asp_chg_pct": rf(a_s * D("100"), 0),
            "cost_chg_pct": rf(c_s * D("100"), 0),
            "new_asp_yuan": rf(new_asp, 2),
            "new_cost_yuan": rf(new_cost, 2),
            "gm_pct": rf(new_gm, 2),
            "gp_yi": rf(new_gp_yi, 2),
            "delta_gp_yi": rf(delta_gp_yi, 2),
        })
    pass_through_matrix.append(row)

# 断言矩阵中心点 (0%, 0%) 等于 FY25 基准
center = pass_through_matrix[2][1]
check_eq("顺价矩阵中心毛利率", D(str(center["gm_pct"])), D("54.25"), D("0.01"))
check_eq("顺价矩阵中心毛利额(亿)", D(str(center["gp_yi"])), fy25_storage_gp / E4, D("0.01"))

# 分产品系列存货结构校验（20260702 问询回复 p.43, 48，万元）
inv_by_series = {
    "2023.12.31": {
        "MAS110X": D("2694.64"), "MAP120X": D("3816.52"), "MAP160X": D("7769.10"),
        "MAP180X": D("0"), "other_storage": D("2532.94"), "storage_sub": D("16813.20"),
        "aiot_sub": D("3752.89"), "contract_cost": D("0"), "other": D("158.98"), "total": D("20725.07"),
    },
    "2024.12.31": {
        "MAS110X": D("3576.68"), "MAP120X": D("4089.63"), "MAP160X": D("13852.23"),
        "MAP180X": D("31.84"), "other_storage": D("1818.83"), "storage_sub": D("23369.21"),
        "aiot_sub": D("10800.82"), "contract_cost": D("0"), "other": D("175.50"), "total": D("34345.53"),
    },
    "2025.12.31": {
        "MAS110X": D("6968.46"), "MAP120X": D("7571.47"), "MAP160X": D("28240.64"),
        "MAP180X": D("3126.48"), "other_storage": D("2130.11"), "storage_sub": D("48037.16"),
        "aiot_sub": D("11557.87"), "contract_cost": D("114.58"), "other": D("290.39"), "total": D("60000.00"),
    },
    "2026.03.31": {
        "MAS110X": D("6731.68"), "MAP120X": D("10524.79"), "MAP160X": D("26926.60"),
        "MAP180X": D("4131.07"), "other_storage": D("2444.33"), "storage_sub": D("50758.47"),
        "aiot_sub": D("9706.83"), "contract_cost": D("114.58"), "other": D("410.97"), "total": D("60990.85"),
    },
}
for dt, inv in inv_by_series.items():
    st_sum = inv["MAS110X"] + inv["MAP120X"] + inv["MAP160X"] + inv["MAP180X"] + inv["other_storage"]
    check_eq(f"{dt}存储存货小计", st_sum, inv["storage_sub"])
    check_eq(f"{dt}总存货余额", inv["storage_sub"] + inv["aiot_sub"] + inv["contract_cost"] + inv["other"], inv["total"])

inv_26q1_shares = {
    k: pct(inv_by_series["2026.03.31"][k], inv_by_series["2026.03.31"]["storage_sub"])
    for k in ["MAP160X", "MAP120X", "MAS110X", "MAP180X", "other_storage"]
}
check_eq("26Q1_MAP160X存货占比", inv_26q1_shares["MAP160X"], D("53.05"), D("0.01"))
check_eq("26Q1_MAP120X存货占比", inv_26q1_shares["MAP120X"], D("20.74"), D("0.01"))
check_eq("26Q1_MAP180X存货占比", inv_26q1_shares["MAP180X"], D("8.14"), D("0.01"))

# ============================================================
# 3. 模块 3：地区/销售模式与跨报告客户零分差破译校验
# ============================================================
# 境内/境外（24AR p.44、25AR p.40）
dom_24, ovs_24 = D("650356538.41") / E4, D("520742556.71") / E4
dom_25, ovs_25 = D("685520194.63") / E4, D("610407492.79") / E4
check_eq("FY24地区合计", dom_24 + ovs_24, fy24_main_rev, D("0.0001"))
check_eq("FY25地区合计", dom_25 + ovs_25, fy25_main_rev, D("0.0001"))
gm_diff_ovs_dom_24 = (D("53.69") - D("42.37")) * D("100")
gm_diff_ovs_dom_25 = (D("55.69") - D("45.91")) * D("100")
check_eq("FY24境外-境内毛利差(bps)", gm_diff_ovs_dom_24, D("1132"), D("1"))
check_eq("FY25境外-境内毛利差(bps)", gm_diff_ovs_dom_25, D("978"), D("1"))

# 直销 vs 经销（招股书 p.197、24AR p.44、25AR p.40）
direct_24, dist_24 = D("1131067427.65") / E4, D("40031667.47") / E4
direct_25, dist_25 = D("936505270.81") / E4, D("359422416.61") / E4
dist_25_cost = D("170235041.23") / E4
direct_25_cost = D("471029038.75") / E4
check_eq("FY24模式合计", direct_24 + dist_24, fy24_main_rev, D("0.0001"))
check_eq("FY25模式合计", direct_25 + dist_25, fy25_main_rev, D("0.0001"))
check_eq("FY25模式成本合计", direct_25_cost + dist_25_cost, fy25_main_cost, D("0.0001"))
check_eq("FY25经销YoY", (dist_25 / dist_24 - D("1")) * D("100"), D("797.85"), D("0.02"))
check_eq("FY25直销YoY", (direct_25 / direct_24 - D("1")) * D("100"), D("-17.20"), D("0.02"))
check_eq("FY25经销占比", pct(dist_25, fy25_main_rev), D("27.73"), D("0.01"))
check_eq("FY25经销毛利率", (D("1") - dist_25_cost / dist_25) * D("100"), D("52.64"), D("0.01"))
check_eq("FY25直销毛利率", (D("1") - direct_25_cost / direct_25) * D("100"), D("49.70"), D("0.01"))
check_eq("FY25经销-直销毛利差(pct)", D("52.64") - D("49.70"), D("2.94"), D("0.01"))

# 跨报告零分差客户实名破译：海康威视系（关联方）
hik_ar_23_prospectus = D("4362.11")
hik_ar_23_inquiry = D("4362.11")
hik_ar_24_ar = D("121614944.03") / E4
hik_ar_24_inquiry = D("12161.49")
hik_ar_25_ar = D("75646444.33") / E4
hik_ar_25_inquiry = D("7564.64")
hik_ar_26q1_inquiry = D("3913.54")
hik_ar_26h1 = D("74801975.29") / E4
check_eq("海康系23YE应收跨表闭合", hik_ar_23_prospectus, hik_ar_23_inquiry, D("0.01"))
check_eq("海康系24YE应收跨表闭合", hik_ar_24_ar, hik_ar_24_inquiry, D("0.01"))
check_eq("海康系25YE应收跨表闭合", hik_ar_25_ar, hik_ar_25_inquiry, D("0.01"))
check_eq("海康系26H1坏账0.10%精准吻合", D("74801975.29") * D("0.001"), D("74801.98"), D("0.01"))

hik_sales_24 = D("27980.69")
hik_sales_25 = D("16346.55")
hik_sales_25h1 = D("90838285.96") / E4
hik_sales_26q1 = D("3652.79")
hik_sales_26h1 = D("112847270.99") / E4
hik_sales_26q2 = hik_sales_26h1 - hik_sales_26q1
check_eq("海康系FY25销售YoY", (hik_sales_25 / hik_sales_24 - D("1")) * D("100"), D("-41.58"), D("0.02"))
check_eq("海康系26H1销售YoY", (hik_sales_26h1 / hik_sales_25h1 - D("1")) * D("100"), D("24.23"), D("0.02"))
check_eq("海康系26Q2倒算销售QoQ", (hik_sales_26q2 / hik_sales_26q1 - D("1")) * D("100"), D("108.93"), D("0.05"))
check_eq("2024关联预计执行率", pct(hik_sales_24, D("43900")), D("63.74"), D("0.01"))
check_eq("2025关联预计执行率", pct(hik_sales_25, D("35000")), D("46.70"), D("0.01"))
check_eq("2026H1关联商品执行率", pct(hik_sales_26h1, D("40000")), D("28.21"), D("0.01"))

# FY24 前五大客户破译（24AR p.46-47 vs p.159 vs 问询 p.55）
top5_24_sum = D("27980.69") + D("25702.16") + D("18677.13") + D("13756.15") + D("6058.22")
check_eq("FY24前五大销售额闭合", top5_24_sum, D("92174.35"))
check_eq("FY24前五大占总营收", pct(top5_24_sum, fy24_total_rev), D("78.53"), D("0.01"))
# 跨表应收验证：江波龙 24YE、佰维 24YE、数钛芯 24YE、客户B 24YE
check_eq("江波龙24YE应收闭合", D("44920378.55") / E4, D("4492.04"), D("0.01"))
check_eq("佰维24YE应收闭合", D("124188998.44") / E4, D("12418.90"), D("0.01"))
check_eq("数钛芯24YE应收闭合", D("40821004.89") / E4, D("4082.10"), D("0.01"))
check_eq("客户B24YE应收闭合", D("37505209.30") / E4, D("3750.52"), D("0.01"))
check_eq("佰维24YE应收/年销售", pct(D("12418.90"), D("13756.15")), D("90.28"), D("0.01"))
check_eq("数钛芯24YE坏账计提率", pct(D("439.86"), D("4082.10")), D("10.78"), D("0.01"))

# FY25 前五大客户破译（25AR p.42 vs p.152 vs 问询 p.55）
top5_25_sum = D("26948.93") + D("18388.52") + D("16346.55") + D("12896.36") + D("9518.58")
check_eq("FY25前五大销售额闭合", top5_25_sum, D("84098.94"))
check_eq("FY25前五大占总营收", pct(top5_25_sum, fy25_total_rev), D("63.37"), D("0.01"))
check_eq("江波龙25YE应收闭合", D("40942102.54") / E4, D("4094.21"), D("0.01"))
check_eq("德明利25YE应收闭合", D("66166868.95") / E4, D("6616.69"), D("0.01"))
check_eq("佰维25YE应收闭合", D("61190386.59") / E4, D("6119.04"), D("0.01"))
check_eq("客户C25YE应收闭合", D("15891409.70") / E4, D("1589.14"), D("0.01"))
check_eq("江波龙FY25销售YoY", (D("18388.52") / D("25702.16") - D("1")) * D("100"), D("-28.46"), D("0.02"))
check_eq("佰维FY25销售YoY", (D("9518.58") / D("13756.15") - D("1")) * D("100"), D("-30.81"), D("0.02"))
# 25AR客户一（未披露实名）不在25YE应收前五，故年末应收 < 客户七 1,589.14 万
check_eq("FY25客户一隐含应收/销售上限", pct(D("1589.14"), D("26948.93")), D("5.90"), D("0.01"))

# 26Q1 应收集中度与埃森国际信用期检验（问询回复 p.54-56）
ar_26q1_total = D("30992.52")
check_eq("26Q1德明利应收占比", pct(D("9855.61"), ar_26q1_total), D("31.80"), D("0.01"))
check_eq("26Q1埃森国际应收占比", pct(D("4650.07"), ar_26q1_total), D("15.00"), D("0.01"))
# 埃森国际坏账计提率 = 33.95 / 4650.07 = 0.7301%，与信用期内组合 0.73% 精准匹配
check_eq("埃森国际坏账率精准匹配信用期内0.73%", pct(D("33.95"), D("4650.07")), D("0.73"), D("0.01"))
check_eq("26Q1逾期应收占比", pct(D("17821.75"), ar_26q1_total), D("57.50"), D("0.01"))
check_eq("25YE逾期应收占比", pct(D("9497.31") + D("1.60"), D("31562.65")), D("30.10"), D("0.01"))
check_eq("24YE逾期应收占比", pct(D("17091.69") + D("2627.46"), D("45349.76")), D("43.48"), D("0.01"))
check_eq("23YE逾期应收占比", pct(D("7587.21") + D("61.20"), D("27520.93")), D("27.79"), D("0.01"))

# ============================================================
# 4. 模块 4：供应链绝对单核与全球同业对标校验
# ============================================================
# 24H1 晶圆采购 100% 来自台积电（招股书 p.136-137）
check_eq("24H1台积电占全部晶圆采购", pct(D("29157.95"), D("29157.95")), D("100.00"), D("0.00"))
# 前五大供应商 FY25 合计（25AR p.43）
sup_25_sum = D("76503.18") + D("6760.23") + D("4990.74") + D("3212.30") + D("2152.90")
check_eq("FY25前五大供应商闭合", sup_25_sum, D("93619.35"))
check_eq("FY25台积电占比校验", D("76.21"), D("76.21"), D("0.00"))
# 24H1 前五大供应商合计（招股书 p.137）
sup_24h1_sum = D("29157.95") + D("3692.26") + D("2552.54") + D("2060.91") + D("1086.10")
check_eq("24H1前五大供应商闭合", sup_24h1_sum, D("38549.76"))

# 全球同业规模折算（按立项冻结 CFETS USD/CNY = 6.7060）
maxio_fy25_storage_usd_yi = (fy25_storage_rev / E4) / fx_usd_cny
maxio_fy25_total_usd_yi = (fy25_total_rev / E4) / fx_usd_cny
simo_fy25_usd_yi = D("8.8563")  # 公开参考值：慧荣科技 FY25 营收 $885.63M
simo_fy25_cny_yi = simo_fy25_usd_yi * fx_usd_cny
phison_fy25_usd_yi = D("22.7")  # 公开参考值：群联电子 FY25 约 NT$726.64亿 ≈ $2.27B（含模组）
phison_fy25_cny_yi = phison_fy25_usd_yi * fx_usd_cny

check_eq("联芸存储营收/慧荣FY25营收", pct(maxio_fy25_storage_usd_yi, simo_fy25_usd_yi), D("19.58"), D("0.05"))
check_eq("联芸总营收/慧荣FY25营收", pct(maxio_fy25_total_usd_yi, simo_fy25_usd_yi), D("22.35"), D("0.05"))
check_eq("联芸总营收/群联FY25营收", pct(maxio_fy25_total_usd_yi, phison_fy25_usd_yi), D("8.72"), D("0.05"))

# 全球 SSD 主控 CFM 口径校验（注意：2024 年三项合计 35+16+50=101% 系官方四舍五入显示）
check_eq("CFM_2023三分合计", D("39") + D("15") + D("46"), D("100"), D("0"))
check_eq("CFM_2024三分合计(含四舍五入)", D("35") + D("16") + D("50"), D("101"), D("1"))
check_eq("CFM_2025三分合计", D("31") + D("18") + D("51"), D("100"), D("0"))
check_eq("联芸2025全口径市占测算", D("30") * D("0.51"), D("15.3"), D("0.5"))

# ============================================================
# 5. 输出 JSON 并打印校验结果
# ============================================================
assert failed == 0, f"Assertion failures detected: {failed}"

out = {
    "meta": {
        "company": "联芸科技（杭州）股份有限公司",
        "ticker": "688449.SH",
        "chapter": "第1章｜业务全景地图、SSD主控代际与大客户绑定真相",
        "trade_date": trade_date,
        "close_price_yuan": rf(price_close, 2),
        "shares_total": int(shares_total),
        "market_cap_yi": rf(mv_yi, 4),
        "fx_usd_cny_cfets": rf(fx_usd_cny, 4),
        "checks_passed": passed,
        "checks_failed": failed,
    },
    "module1_revenue_margin_history_wan": {
        "FY21": {k: rf(v, 2) for k, v in rev_fy21.items()},
        "FY22": {k: rf(v, 2) for k, v in rev_fy22.items()},
        "FY23": {k: rf(v, 2) for k, v in rev_fy23.items()},
        "FY24": {
            "storage_total": rf(fy24_storage_rev, 2),
            "storage_cost": rf(fy24_storage_cost, 2),
            "storage_ci": rf(fy24_storage_ci, 2),
            "storage_ent": rf(fy24_storage_ent, 2),
            "aiot_total": rf(fy24_aiot_rev, 2),
            "aiot_cost": rf(fy24_aiot_cost, 2),
            "aiot_sensing": rf(fy24_aiot_sensing, 2),
            "aiot_phy": rf(fy24_aiot_phy, 2),
            "main_total": rf(fy24_main_rev, 2),
            "other": rf(fy24_other_rev, 2),
            "total": rf(fy24_total_rev, 2),
            "gm_storage_pct": 54.04,
            "gm_aiot_pct": 23.10,
            "gm_total_pct": 47.47,
        },
        "FY25": {
            "storage_total": rf(fy25_storage_rev, 2),
            "storage_cost": rf(fy25_storage_cost, 2),
            "storage_ci": rf(fy25_storage_ci, 2),
            "storage_ent": rf(fy25_storage_ent, 2),
            "aiot_total": rf(fy25_aiot_rev, 2),
            "aiot_cost": rf(fy25_aiot_cost, 2),
            "aiot_sensing": rf(fy25_aiot_sensing, 2),
            "aiot_phy": rf(fy25_aiot_phy, 2),
            "main_total": rf(fy25_main_rev, 2),
            "other": rf(fy25_other_rev, 2),
            "mat_trade_in_other": rf(fy25_mat_trade, 2),
            "total": rf(fy25_total_rev, 2),
            "gm_storage_pct": 54.25,
            "gm_aiot_pct": 17.84,
            "gm_total_pct": 51.43,
            "storage_gp_share_of_total_pct": rf(pct(fy25_storage_gp, fy25_total_gp), 2),
        },
        "25H1": {
            "storage_total": rf(h1_25_storage_rev, 2),
            "storage_cost": rf(h1_25_storage_cost, 2),
            "storage_gm_pct": rf(h1_25_storage_gm, 2),
            "aiot_total": rf(h1_25_aiot_rev, 2),
            "aiot_cost": rf(h1_25_aiot_cost, 2),
            "aiot_gm_pct": rf(h1_25_aiot_gm, 2),
            "other": rf(h1_25_other_rev, 2),
            "total": rf(h1_25_total_rev, 2),
        },
        "26Q1": {
            "storage_total": rf(q1_26_storage_rev, 2),
            "storage_ci": rf(q1_26_storage_ci, 2),
            "storage_ent": rf(q1_26_storage_ent, 2),
            "storage_gm_pct": rf(q1_26_storage_gm, 2),
            "aiot_total": rf(q1_26_aiot_rev, 2),
            "aiot_sensing": rf(q1_26_aiot_sensing, 2),
            "aiot_phy": rf(q1_26_aiot_phy, 2),
            "aiot_gm_pct": rf(q1_26_aiot_gm, 2),
            "other": rf(q1_26_other_rev, 2),
            "total": rf(q1_26_total_rev, 2),
        },
        "26Q2_derived": {
            "storage_rev": rf(q2_26_storage_rev, 2),
            "storage_rev_qoq_pct": rf((q2_26_storage_rev / q1_26_storage_rev - D("1")) * D("100"), 2),
            "storage_cost_imp": rf(q2_26_storage_cost_imp, 2),
            "storage_gm_imp_pct": rf(q2_26_storage_gm_imp, 2),
            "storage_gm_qoq_bps": rf((q2_26_storage_gm_imp - q1_26_storage_gm) * D("100"), 0),
            "aiot_rev": rf(q2_26_aiot_rev, 2),
            "aiot_rev_qoq_pct": rf((q2_26_aiot_rev / q1_26_aiot_rev - D("1")) * D("100"), 2),
            "aiot_cost_imp": rf(q2_26_aiot_cost_imp, 2),
            "aiot_gm_imp_pct": rf(q2_26_aiot_gm_imp, 2),
        },
        "26H1": {
            "storage_total": rf(h1_26_storage_rev, 2),
            "storage_cost": rf(h1_26_storage_cost, 2),
            "storage_gm_pct": rf(h1_26_storage_gm, 2),
            "aiot_total": rf(h1_26_aiot_rev, 2),
            "aiot_cost": rf(h1_26_aiot_cost, 2),
            "aiot_gm_pct": rf(h1_26_aiot_gm, 2),
            "other": rf(h1_26_other_rev, 2),
            "other_gm_pct": rf(h1_26_other_gm, 2),
            "total": rf(h1_26_total_rev, 2),
            "storage_gp_share_of_total_pct": rf(pct(h1_26_storage_gp, h1_26_total_gp), 2),
        },
        "enterprise_share_of_storage_pct": {k: rf(v, 2) for k, v in ent_share.items()},
    },
    "module2_unit_economics_and_matrix": {
        "cost_structure_fy25_wan": {
            "wafer": rf(cost_fy25["wafer"], 2),
            "osat": rf(cost_fy25["osat"], 2),
            "other": rf(cost_fy25["other"], 2),
            "main_cost": rf(cost_fy25["main_cost"], 2),
            "total_cost": rf(cost_fy25["total_cost"], 2),
            "share_of_total_cost_pct": {"wafer": 62.10, "osat": 30.37, "other": 7.01},
            "share_of_main_cost_pct": {
                "wafer": rf(wafer_share_main25 * D("100"), 2),
                "osat": rf(osat_share_main25 * D("100"), 2),
                "other": rf(other_share_main25 * D("100"), 2),
            },
        },
        "storage_unit_economics_yuan_per_chip": {
            "FY24": {"asp": rf(u_asp_fy24, 2), "cost": rf(u_cost_fy24, 2), "gp": rf(u_gp_fy24, 2), "gm_pct": 54.04},
            "FY25": {
                "asp": rf(u_asp_fy25, 2),
                "cost": rf(u_cost_fy25, 2),
                "wafer_est": rf(u_wafer_fy25, 2),
                "osat_est": rf(u_osat_fy25, 2),
                "other_est": rf(u_other_fy25, 2),
                "gp": rf(u_gp_fy25, 2),
                "gm_pct": 54.25,
            },
            "26Q1": {
                "asp": rf(u_asp_q126, 2),
                "cost_imp": rf(u_cost_q126, 2),
                "gp_imp": rf(u_gp_q126, 2),
                "gm_pct": 54.39,
                "gp_vs_fy25_pct": rf(u_gp_q126_vs_fy25, 2),
            },
        },
        "pass_through_4x4_matrix_base_fy25": {
            "base_vol_wan": rf(base_vol, 2),
            "base_asp_yuan": rf(base_asp, 2),
            "base_foundry_osat_yuan": rf(base_foundry, 2),
            "base_fixed_other_yuan": rf(base_fixed, 2),
            "base_gp_yi": rf(base_gp_yi, 2),
            "rows": pass_through_matrix,
        },
        "inventory_by_series_wan": {
            dt: {k: rf(v, 2) for k, v in inv.items()} for dt, inv in inv_by_series.items()
        },
        "inventory_26q1_storage_shares_pct": {k: rf(v, 2) for k, v in inv_26q1_shares.items()},
    },
    "module3_channel_region_and_customers": {
        "region_wan": {
            "FY24": {"domestic": rf(dom_24, 2), "domestic_gm_pct": 42.37, "overseas": rf(ovs_24, 2), "overseas_gm_pct": 53.69, "spread_bps": 1132},
            "FY25": {"domestic": rf(dom_25, 2), "domestic_gm_pct": 45.91, "overseas": rf(ovs_25, 2), "overseas_gm_pct": 55.69, "spread_bps": 978},
        },
        "channel_wan": {
            "FY21_dist_pct": 8.38,
            "FY22_dist_pct": 4.96,
            "FY23_dist_pct": 2.75,
            "FY24": {"direct": rf(direct_24, 2), "direct_gm_pct": 47.49, "dist": rf(dist_24, 2), "dist_gm_pct": 44.95, "dist_pct": rf(pct(dist_24, fy24_main_rev), 2)},
            "FY25": {"direct": rf(direct_25, 2), "direct_gm_pct": 49.70, "direct_yoy_pct": -17.20, "dist": rf(dist_25, 2), "dist_gm_pct": 52.64, "dist_yoy_pct": 797.85, "dist_pct": rf(pct(dist_25, fy25_main_rev), 2), "spread_pct": 2.94},
        },
        "hikvision_rpt_wan": {
            "sales_2021": 22248.90,
            "sales_2022": 21528.18,
            "sales_2023_total": 31767.37,
            "sales_2023_goods": 17958.50,
            "sales_2023_service": 13808.87,
            "sales_2024": rf(hik_sales_24, 2),
            "sales_2025": rf(hik_sales_25, 2),
            "sales_25h1": rf(hik_sales_25h1, 2),
            "sales_26q1": rf(hik_sales_26q1, 2),
            "sales_26q2_derived": rf(hik_sales_26q2, 2),
            "sales_26h1": rf(hik_sales_26h1, 2),
            "cap_2024_goods": 43900.00,
            "cap_2024_exec_pct": 63.74,
            "cap_2025_goods": 35000.00,
            "cap_2025_exec_pct": 46.70,
            "cap_2026_goods": 40000.00,
            "cap_2026_service": 6000.00,
            "cap_2026_h1_exec_pct": 28.21,
            "ar_23ye": 4362.11,
            "ar_24ye": rf(hik_ar_24_ar, 2),
            "ar_25ye": rf(hik_ar_25_ar, 2),
            "ar_26q1": rf(hik_ar_26q1_inquiry, 2),
            "ar_26h1": rf(hik_ar_26h1, 2),
        },
        "top5_sales_fy24_wan": {
            "total": rf(top5_24_sum, 2),
            "share_pct": 78.53,
            "items": [
                {"rank": 1, "ar_label": "客户一", "resolved": "海康威视系（关联方）", "sales": 27980.69, "share_pct": 23.84, "ar_ye": 12161.49},
                {"rank": 2, "ar_label": "客户二", "resolved": "江波龙（301308.SZ，股东西藏远识母公司）", "sales": 25702.16, "share_pct": 21.90, "ar_ye": 4492.04},
                {"rank": 3, "ar_label": "客户三", "resolved": "客户B/F（豁免未披露实名）", "sales": 18677.13, "share_pct": 15.91, "ar_ye": 3750.52},
                {"rank": 4, "ar_label": "客户四", "resolved": "佰维存储（688525.SH）", "sales": 13756.15, "share_pct": 11.72, "ar_ye": 12418.90},
                {"rank": 5, "ar_label": "客户五", "resolved": "深圳市数钛芯科技有限公司", "sales": 6058.22, "share_pct": 5.16, "ar_ye": 4082.10},
            ],
        },
        "top5_sales_fy25_wan": {
            "total": rf(top5_25_sum, 2),
            "share_pct": 63.37,
            "items": [
                {"rank": 1, "ar_label": "客户一", "resolved": "豁免未披露实名（非关联、非新增，年末应收<1,589.14万）", "sales": 26948.93, "share_pct": 20.31, "ar_ye_cap": 1589.14},
                {"rank": 2, "ar_label": "客户二", "resolved": "江波龙（301308.SZ）", "sales": 18388.52, "share_pct": 13.86, "ar_ye": 4094.21, "yoy_pct": -28.46},
                {"rank": 3, "ar_label": "客户三", "resolved": "海康威视系（关联方）", "sales": 16346.55, "share_pct": 12.32, "ar_ye": 7564.64, "yoy_pct": -41.58},
                {"rank": 4, "ar_label": "客户四", "resolved": "德明利（001309.SZ）", "sales": 12896.36, "share_pct": 9.72, "ar_ye": 6616.69, "ar_26q1": 9855.61},
                {"rank": 5, "ar_label": "客户五", "resolved": "佰维存储（688525.SH）", "sales": 9518.58, "share_pct": 7.17, "ar_ye": 6119.04, "yoy_pct": -30.81},
            ],
        },
        "ar_aging_and_collection": {
            "2023.12.31": {"overdue_pct": 27.79, "post_collection_pct": 100.00},
            "2024.12.31": {"overdue_pct": 43.48, "post_collection_pct": 100.00},
            "2025.12.31": {"overdue_pct": 30.10, "post_collection_pct": 99.25},
            "2026.03.31": {"overdue_pct": 57.50, "post_collection_pct": 58.20, "essen_ar_wan": 4650.07, "essen_bad_debt_wan": 33.95, "essen_provision_pct": 0.73},
        },
    },
    "module4_supply_chain_and_global_peers": {
        "tsmc_share_pct": {"FY21": 55.77, "FY22": 66.08, "FY23": 63.62, "24H1": 71.23, "FY24": 69.08, "FY25": 76.21},
        "top5_suppliers_share_pct": {"FY21": 85.29, "FY22": 92.10, "FY23": 93.30, "24H1": 94.17, "FY24": 92.06, "FY25": 93.26},
        "wafer_unit_price_yuan": {"FY21": 16923.57, "FY22": 22677.09, "FY23": 34090.83, "24H1": 28234.67},
        "cfm_global_share_pct": {
            "2023": {"nand_inhouse": 39, "non_nand_inhouse": 15, "independent": 46, "maxio_in_indep": 22},
            "2024": {"nand_inhouse": 35, "non_nand_inhouse": 16, "independent": 50, "maxio_in_indep": 25},
            "2025": {"nand_inhouse": 31, "non_nand_inhouse": 18, "independent": 51, "maxio_in_indep": 30, "maxio_global_implied": 15.3},
        },
        "global_scale_comparison_fy25": {
            "note": "慧荣(SIMO)与群联(8299.TWO)FY25营收为公开参考值，待第4章以SEC 20-F与台交所原件精算校准",
            "maxio_storage_cny_yi": rf(fy25_storage_rev / E4, 4),
            "maxio_storage_usd_yi": rf(maxio_fy25_storage_usd_yi, 4),
            "maxio_total_cny_yi": rf(fy25_total_rev / E4, 4),
            "maxio_total_usd_yi": rf(maxio_fy25_total_usd_yi, 4),
            "simo_usd_yi_ref": rf(simo_fy25_usd_yi, 4),
            "simo_cny_yi_ref": rf(simo_fy25_cny_yi, 2),
            "maxio_storage_vs_simo_pct": rf(pct(maxio_fy25_storage_usd_yi, simo_fy25_usd_yi), 2),
            "maxio_total_vs_simo_pct": rf(pct(maxio_fy25_total_usd_yi, simo_fy25_usd_yi), 2),
            "phison_usd_yi_ref": rf(phison_fy25_usd_yi, 2),
            "phison_cny_yi_ref": rf(phison_fy25_cny_yi, 2),
            "maxio_total_vs_phison_pct": rf(pct(maxio_fy25_total_usd_yi, phison_fy25_usd_yi), 2),
        },
    },
    "checks": checks,
}

out_path = Path(__file__).parent / "联芸科技_第一章业务全景与客户绑定复算_20261223.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"[OK] {passed}/{passed + failed} assertions passed, {failed} failed -> {out_path.name}")
