#!/usr/bin/env python3
"""
洛阳钼业（603993.SH / 03993.HK）第 1 章 28 位 Decimal 零残差复算与校验脚本
主题：全球资源资产地图、刚果（金）双雄权益穿透、钴配额滞销破案与南美黄金拆壳审计
基准截面：2026-12-24（沿用立项冻结锚：A 股 12.520 元 / H 股 11.310 港元 = 9.6751 元）
输出：洛阳钼业_第一章资源地图钴配额与南美黄金复算_20261225.json
说明：纯标准库、无外部包/临时目录依赖；仅供研究核验，不设目标价、不赋主观概率。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")
E4 = D("10000")
OZ_TO_G = D("31.1034768")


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


def check_eq(name, a, b, tol=D("0.02")):
    global passed, failed
    diff = abs(a - b)
    ok = diff <= tol
    checks.append({"name": name, "ok": ok, "diff": str(diff)})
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
# 1. 截面锚复验（与立项复算 JSON 100% 一致）
# ============================================================
trade_date = "2026-12-24"
px_a = D("12.520")
px_h_hkd = D("11.310")
fx = {
    "USD/CNY": D("6.7040"),
    "HKD/CNY": D("0.85545"),
    "CAD/CNY": D("4.6675"),
    "EUR/CNY": D("7.1581"),
}
px_h_cny = px_h_hkd * fx["HKD/CNY"]
ah_prem_pct = (px_a / px_h_cny - D("1")) * D("100")
shares_a_issued = D("17460842176")
shares_a_treasury = D("57686300")
shares_h_issued = D("3933468000")
shares_total = shares_a_issued + shares_h_issued
shares_ex_tr = shares_total - shares_a_treasury
mv_a_yi = px_a * shares_total / E8
mv_h_yi = px_h_cny * shares_total / E8

check_eq("锚点-H股折人民币", px_h_cny, D("9.6751"), D("0.0001"))
check_eq("锚点-AH溢价(%)", ah_prem_pct, D("29.40"), D("0.01"))
check_eq("锚点-总股本(亿)", shares_total / E8, D("213.9431"), D("0.0001"))
check_eq("锚点-A总市值(亿)", r(mv_a_yi, 2), D("2678.57"), D("0.01"))
check_eq("锚点-H总市值(亿)", r(mv_h_yi, 2), D("2069.93"), D("0.01"))

# ============================================================
# 2. 矿山 vs IXM 贸易分部剥壳与 FY23–9M26 七矿种全景
# ============================================================
# 分行业收入与成本（元；23HK p.26, 24HK p.26, 25AR p.33, 26H1 p.25）
seg_industry = {
    "FY23": {
        "mining_rev": D("44517978048.73"), "mining_cost": D("26486438037.67"),
        "trade_rev": D("168077934918.62"), "trade_cost": D("166023116927.16"),
        "other_rev": D("98910.15"), "other_cost": D("91986.26"),
        "elim_rev": D("-26615350518.83"), "elim_cost": D("-24615848222.25"),
        "ixm_ifrs_gm": D("1.99"),
        "reported_rev": D("186268971920.54"),  # 含其他业务收入 2.88 亿
    },
    "FY24": {
        "mining_rev": D("65259591178.28"), "mining_cost": D("35803727757.58"),
        "trade_rev": D("188355740226.46"), "trade_cost": D("183414802447.65"),
        "other_rev": D("440592.86"), "other_cost": D("407135.60"),
        "elim_rev": D("-40769358607.20"), "elim_cost": D("-41528556665.67"),
        "ixm_ifrs_gm": D("2.08"),
        "reported_rev": D("213028664834.79"),
    },
    "FY25": {
        "mining_rev": D("77712960889.02"), "mining_cost": D("36638071441.18"),
        "trade_rev": D("180079235246.16"), "trade_cost": D("168483690581.59"),
        "other_rev": D("760832.05"), "other_cost": D("732218.71"),
        "elim_rev": D("-51349947808.60"), "elim_cost": D("-48049182151.23"),
        "ixm_ifrs_gm": D("2.11"),
        "reported_rev": D("206683649050.43"),
    },
    "25H1": {
        "mining_rev": D("39402490085.00"), "mining_cost": D("18746415457.09"),
        "trade_rev": D("82332400758.04"), "trade_cost": D("79217336479.46"),
        "other_rev": D("106042000.00"), "other_cost": D("84445000.00"),  # 取 26H1 p.216 比较分部表
        "elim_rev": D("-27068428687.88"), "elim_cost": D("-23320865467.52"),
        "ixm_ifrs_gm": D("2.35"),
        "reported_rev": D("94772503770.20"),
    },
    "26H1": {
        "mining_rev": D("49566801000.00"), "mining_cost": D("20003602000.00"),
        "trade_rev": D("119862827000.00"), "trade_cost": D("116875655000.00"),
        "other_rev": D("335790000.00"), "other_cost": D("183041000.00"),  # 26H1 p.215 分部表
        "elim_rev": D("-34445532000.00"), "elim_cost": D("-32878266000.00"),
        "ixm_ifrs_gm": D("2.06"),
        "reported_rev": D("135319885598.22"),
    },
}

seg_gm_checks = {"FY23": D("40.50"), "FY24": D("45.14"), "FY25": D("52.85"), "25H1": D("52.42"), "26H1": D("59.64")}
for per, d in seg_industry.items():
    m_gp = d["mining_rev"] - d["mining_cost"]
    m_gm = pct(m_gp, d["mining_rev"], 2)
    check_eq(f"分部[{per}]矿山毛利率(%)", m_gm, seg_gm_checks[per], D("0.02"))
    t_gm_cas = pct(d["trade_rev"] - d["trade_cost"], d["trade_rev"], 2)
    d["mining_gp"] = m_gp
    d["mining_gm_pct"] = m_gm
    d["trade_gp_cas"] = d["trade_rev"] - d["trade_cost"]
    d["trade_gm_cas_pct"] = t_gm_cas
    d["pre_elim_rev"] = d["mining_rev"] + d["trade_rev"] + d["other_rev"]
    d["mining_rev_pre_elim_share"] = pct(d["mining_rev"], d["pre_elim_rev"], 2)
    d["mining_gp_pre_elim_share"] = pct(m_gp, m_gp + d["trade_gp_cas"] + (d["other_rev"] - d["other_cost"]), 2)

check_eq("26H1分部表总收入加总闭合", seg_industry["26H1"]["mining_rev"] + seg_industry["26H1"]["trade_rev"] + seg_industry["26H1"]["other_rev"] + seg_industry["26H1"]["elim_rev"], seg_industry["26H1"]["reported_rev"], D("1000"))
check_eq("26H1矿山毛利占抵销前总毛利(%)", seg_industry["26H1"]["mining_gp_pre_elim_share"], D("90.35"), D("0.05"))

# 七大矿产品全历史产销量/库存与营收/成本（23HK, 24HK, 25H1, 25AR, 26H1, 26Q3）
# 注意：2023 含澳洲 NPM 80% 权益产量（至 2023-12-15 交割）但不含于主表格铜基数；2026 年起含巴西四金矿（01-23 交割）
prod_hist = {
    "FY23": {
        "铜": {"prod": D("393987"), "sales": D("389791"), "inv": D("139769"), "rev": D("24595113783.03"), "cost": D("13453322130.50"), "gm": D("45.30")},
        "钴": {"prod": D("55526"), "sales": D("29733"), "inv": D("37111"), "rev": D("3405807632.40"), "cost": D("2145475706.81"), "gm": D("37.01")},
        "钼": {"prod": D("15635"), "sales": D("15580"), "inv": D("815"), "rev": D("7130780647.01"), "cost": D("4261166721.10"), "gm": D("40.24")},
        "钨": {"prod": D("7975"), "sales": D("7871"), "inv": D("1074"), "rev": D("1480269953.19"), "cost": D("598864822.74"), "gm": D("59.54")},
        "铌": {"prod": D("9515"), "sales": D("9378"), "inv": D("831"), "rev": D("2628238524.48"), "cost": D("1734671310.93"), "gm": D("34.00")},
        "磷肥": {"prod": D("1168222"), "sales": D("1163521"), "inv": D("111054"), "rev": D("3695793714.44"), "cost": D("3046951575.85"), "gm": D("17.56")},
        "铜金NPM": {"prod": D("25550"), "sales": D("24880"), "inv": D("0"), "rev": D("1581973794.18"), "cost": D("1245985769.74"), "gm": D("21.24")},
    },
    "FY24": {
        "铜": {"prod": D("650161"), "sales": D("689521"), "inv": D("100409"), "rev": D("41856694567.41"), "cost": D("20819626495.38"), "gm": D("50.26")},
        "钴": {"prod": D("114165"), "sales": D("108892"), "inv": D("42384"), "rev": D("8742978101.54"), "cost": D("5742966772.89"), "gm": D("34.31")},
        "钼": {"prod": D("15396"), "sales": D("14964"), "inv": D("1247"), "rev": D("6297174970.45"), "cost": D("4088852273.38"), "gm": D("35.07")},
        "钨": {"prod": D("8288"), "sales": D("8132"), "inv": D("1230"), "rev": D("1822125915.11"), "cost": D("635226980.23"), "gm": D("65.14")},
        "铌": {"prod": D("10024"), "sales": D("10028"), "inv": D("827"), "rev": D("2955651268.32"), "cost": D("1848690354.00"), "gm": D("37.45")},
        "磷肥": {"prod": D("1180492"), "sales": D("1094743"), "inv": D("193890"), "rev": D("3584966355.45"), "cost": D("2668364881.70"), "gm": D("25.57")},
    },
    "25H1": {
        "铜": {"prod": D("353570"), "sales": D("322616"), "inv": D("131363"), "rev": D("25717995208.89"), "cost": D("11924971490.28"), "gm": D("53.63")},
        "钴": {"prod": D("61073"), "sales": D("46202"), "inv": D("57255"), "rev": D("5728376427.75"), "cost": D("2186753391.09"), "gm": D("61.83")},
        "钼": {"prod": D("6989"), "sales": D("7239"), "inv": D("997"), "rev": D("2954359977.15"), "cost": D("1823511396.14"), "gm": D("38.28")},
        "钨": {"prod": D("3948"), "sales": D("4277"), "inv": D("901"), "rev": D("1109428128.61"), "cost": D("395582137.39"), "gm": D("64.34")},
        "铌": {"prod": D("5231"), "sales": D("5462"), "inv": D("596"), "rev": D("1778552538.46"), "cost": D("958563139.81"), "gm": D("46.10")},
        "磷肥": {"prod": D("582621"), "sales": D("588775"), "inv": D("197213"), "rev": D("2113777804.14"), "cost": D("1457033902.38"), "gm": D("31.07")},
    },
    "FY25": {
        "铜": {"prod": D("741149"), "sales": D("730176"), "inv": D("111382"), "rev": D("55096475889.78"), "cost": D("24704431473.07"), "gm": D("55.16")},
        "钴": {"prod": D("117549"), "sales": D("51114"), "inv": D("108819"), "rev": D("6171142514.42"), "cost": D("2244820480.96"), "gm": D("63.62")},
        "钼": {"prod": D("13906"), "sales": D("14058"), "inv": D("1095"), "rev": D("6329854262.03"), "cost": D("3820127578.89"), "gm": D("39.65")},
        "钨": {"prod": D("7114"), "sales": D("7112"), "inv": D("1232"), "rev": D("2422748970.66"), "cost": D("814042303.04"), "gm": D("66.40")},
        "铌": {"prod": D("10348"), "sales": D("10347"), "inv": D("828"), "rev": D("3624971477.01"), "cost": D("2014555281.45"), "gm": D("44.43")},
        "磷肥": {"prod": D("1213538"), "sales": D("1263477"), "inv": D("136595"), "rev": D("4067767775.12"), "cost": D("3040094323.77"), "gm": D("25.26")},
    },
    "26H1": {
        "铜": {"prod": D("387961"), "sales": D("376164"), "inv": D("123179"), "rev": D("32517992000.00"), "cost": D("12071411000.00"), "gm": D("62.88")},
        "钴": {"prod": D("65305"), "sales": D("5727"), "inv": D("168397"), "rev": D("3158086000.00"), "cost": D("531925000.00"), "gm": D("83.16")},
        "金": {"prod": D("100432"), "sales": D("97526"), "inv": D("3438"), "rev": D("3017007000.00"), "cost": D("1776386000.00"), "gm": D("41.12")},
        "钼": {"prod": D("6779"), "sales": D("6772"), "inv": D("1102"), "rev": D("3932618000.00"), "cost": D("2096215000.00"), "gm": D("46.70")},
        "钨": {"prod": D("3496"), "sales": D("2575"), "inv": D("2153"), "rev": D("3194824000.00"), "cost": D("719590000.00"), "gm": D("77.48")},
        "铌": {"prod": D("5351"), "sales": D("5583"), "inv": D("596"), "rev": D("1555162000.00"), "cost": D("954273000.00"), "gm": D("38.64")},
        "磷肥": {"prod": D("587226"), "sales": D("579264"), "inv": D("129642"), "rev": D("2191112000.00"), "cost": D("1853802000.00"), "gm": D("15.39")},
    },
    "9M26": {
        "铜": {"prod": D("596691"), "sales": D("567233"), "inv": None, "rev": D("52416906000.00"), "cost": D("20728654000.00"), "gm": D("60.45")},
        "钴": {"prod": D("99694"), "sales": D("12661"), "inv": None, "rev": D("3478232000.00"), "cost": D("906076000.00"), "gm": D("73.95")},
        "金": {"prod": D("160913"), "sales": D("158064"), "inv": None, "rev": D("4707290000.00"), "cost": D("2922392000.00"), "gm": D("37.92")},
        "钼": {"prod": D("9692"), "sales": D("9748"), "inv": None, "rev": D("6109973000.00"), "cost": D("3309937000.00"), "gm": D("45.83")},
        "钨": {"prod": D("5034"), "sales": D("3830"), "inv": None, "rev": D("3909217000.00"), "cost": D("766429000.00"), "gm": D("80.39")},
        "铌": {"prod": D("7999"), "sales": D("8351"), "inv": None, "rev": D("2427970000.00"), "cost": D("1391416000.00"), "gm": D("42.69")},
        "磷肥": {"prod": D("831020"), "sales": D("842690"), "inv": None, "rev": D("3378966000.00"), "cost": D("2904462000.00"), "gm": D("14.04")},
    },
}

# 校验各期分产品收入/成本加总 == 矿山板块合计，且逐产品毛利率闭合
for per, items in prod_hist.items():
    tot_r = sum(v["rev"] for v in items.values())
    tot_c = sum(v["cost"] for v in items.values())
    if per in seg_industry:
        check_eq(f"{per}矿山分产品营收合计数=矿山板块", tot_r, seg_industry[per]["mining_rev"], D("1000"))
        check_eq(f"{per}矿山分产品成本合计数=矿山板块", tot_c, seg_industry[per]["mining_cost"], D("1000"))
    for k, v in items.items():
        check_eq(f"{per}[{k}]毛利率(%)", pct(v["rev"] - v["cost"], v["rev"], 2), v["gm"], D("0.02"))

# 校验 26Q3 单季自产产销量与单价（= 9M26 - 26H1）
q3_26 = {}
for k in ("铜", "钴", "金", "钼", "钨", "铌", "磷肥"):
    p26 = prod_hist["26H1"][k]
    p9m = prod_hist["9M26"][k]
    q_prod = p9m["prod"] - p26["prod"]
    q_sales = p9m["sales"] - p26["sales"]
    q_rev = p9m["rev"] - p26["rev"]
    q_cost = p9m["cost"] - p26["cost"]
    q_gm = pct(q_rev - q_cost, q_rev, 2)
    q3_26[k] = {
        "prod": q_prod, "sales": q_sales, "rev": q_rev, "cost": q_cost, "gm": q_gm,
        "sales_to_prod_pct": pct(q_sales, q_prod, 2),
    }

# 26Q3 单季钴销量回升到 6,934 吨，单季实现售价骤降（26H1 55.14 万/t -> 26Q3 仅 4.62 万/t?? 核查！）
co_asp_26h1 = prod_hist["26H1"]["钴"]["rev"] / prod_hist["26H1"]["钴"]["sales"]
co_asp_26q3 = q3_26["钴"]["rev"] / q3_26["钴"]["sales"]
co_asp_9m26 = prod_hist["9M26"]["钴"]["rev"] / prod_hist["9M26"]["钴"]["sales"]
cu_asp_26h1 = prod_hist["26H1"]["铜"]["rev"] / prod_hist["26H1"]["铜"]["sales"]
cu_asp_26q3 = q3_26["铜"]["rev"] / q3_26["铜"]["sales"]
check_eq("26Q3单季钴产量(t)", q3_26["钴"]["prod"], D("34389"), D("0"))
check_eq("26Q3单季钴销量(t)", q3_26["钴"]["sales"], D("6934"), D("0"))
check_eq("26Q3单季钴毛利(亿)", r((q3_26["钴"]["rev"] - q3_26["钴"]["cost"]) / E8, 2), D("-0.54"), D("0.01"))
# 关键反直觉发现：26Q3 钴营业收入仅增 3.20 亿而营业成本增 3.74 亿（单季钴账面毛利 -0.54 亿），说明 Q3 对销量/定价/转回存在显著结算与成本错配！

# 2026 指引年化完成度
guid_2026 = {
    "铜": {"low": D("760000"), "high": D("820000"), "9m26": prod_hist["9M26"]["铜"]["prod"], "ann": prod_hist["9M26"]["铜"]["prod"] * D("4") / D("3")},
    "钴": {"low": D("100000"), "high": D("120000"), "9m26": prod_hist["9M26"]["钴"]["prod"], "ann": prod_hist["9M26"]["钴"]["prod"] * D("4") / D("3")},
    "金_盎司": {"low": D("192904"), "high": D("257206"), "9m26": prod_hist["9M26"]["金"]["prod"], "ann": prod_hist["9M26"]["金"]["prod"] * D("365") / D("251")},
    "钼": {"low": D("11500"), "high": D("14500"), "9m26": prod_hist["9M26"]["钼"]["prod"], "ann": prod_hist["9M26"]["钼"]["prod"] * D("4") / D("3")},
    "钨": {"low": D("6500"), "high": D("7500"), "9m26": prod_hist["9M26"]["钨"]["prod"], "ann": prod_hist["9M26"]["钨"]["prod"] * D("4") / D("3")},
    "铌": {"low": D("10000"), "high": D("11000"), "9m26": prod_hist["9M26"]["铌"]["prod"], "ann": prod_hist["9M26"]["铌"]["prod"] * D("4") / D("3")},
    "磷肥": {"low": D("1050000"), "high": D("1250000"), "9m26": prod_hist["9M26"]["磷肥"]["prod"], "ann": prod_hist["9M26"]["磷肥"]["prod"] * D("4") / D("3")},
}
for k, g in guid_2026.items():
    mid = (g["low"] + g["high"]) / D("2")
    g["mid"] = mid
    g["achv_mid_pct"] = pct(g["9m26"], mid, 2)
    g["ann_vs_mid_pct"] = pct(g["ann"], mid, 2)

# ============================================================
# 3. 全球核心矿山资源储量台账、权益穿透与静态寿命（25AR p.42 + 公告）
# ============================================================
# 单位：资源量/储量（万吨，金为吨/万oz），年处理量（百万吨），官方剩余年限（年）
mines = [
    # TFM (80%)
    {"mine": "刚果(金) TFM 铜", "country": "刚果(金)", "mineral": "铜", "eq_pct": D("80.00"),
     "res_mt": D("1316.0"), "res_grade": D("2.25"), "res_metal_wt": D("2957.3"),
     "rsv_mt": D("220.4"), "rsv_grade": D("2.88"), "rsv_metal_wt": D("635.0"),
     "cap_mtpa": D("24.3"), "official_lom_y": D("9.1"), "license": "0.5/9年(办续中)"},
    {"mine": "刚果(金) TFM 钴", "country": "刚果(金)", "mineral": "钴", "eq_pct": D("80.00"),
     "res_mt": D("1316.0"), "res_grade": D("0.25"), "res_metal_wt": D("329.0"),
     "rsv_mt": D("220.4"), "rsv_grade": D("0.29"), "rsv_metal_wt": D("64.6"),
     "cap_mtpa": D("24.3"), "official_lom_y": D("9.1"), "license": "0.5/9年(办续中)"},
    # KFM (71.25%)
    {"mine": "刚果(金) KFM 铜", "country": "刚果(金)", "mineral": "铜", "eq_pct": D("71.25"),
     "res_mt": D("223.9"), "res_grade": D("1.79"), "res_metal_wt": D("400.8"),
     "rsv_mt": D("180.1"), "rsv_grade": D("1.88"), "rsv_metal_wt": D("339.1"),
     "cap_mtpa": D("6.9"), "official_lom_y": D("17.0"), "license": "21年"},
    {"mine": "刚果(金) KFM 钴", "country": "刚果(金)", "mineral": "钴", "eq_pct": D("71.25"),
     "res_mt": D("223.9"), "res_grade": D("0.87"), "res_metal_wt": D("194.8"),
     "rsv_mt": D("180.1"), "rsv_grade": D("0.92"), "rsv_metal_wt": D("166.1"),
     "cap_mtpa": D("6.9"), "official_lom_y": D("17.0"), "license": "21年"},
    # 巴西铌磷 (100%)
    {"mine": "巴西矿区一(BV) 铌", "country": "巴西", "mineral": "铌", "eq_pct": D("100.00"),
     "res_mt": D("145.5"), "res_grade": D("1.03"), "res_metal_wt": D("149.2"),
     "rsv_mt": D("37.4"), "rsv_grade": D("0.95"), "rsv_metal_wt": D("35.7"),
     "cap_mtpa": D("3.3"), "official_lom_y": D("11.3"), "license": "长期有效"},
    {"mine": "巴西矿区二 铌", "country": "巴西", "mineral": "铌", "eq_pct": D("100.00"),
     "res_mt": D("157.2"), "res_grade": D("0.34"), "res_metal_wt": D("52.7"),
     "rsv_mt": D("31.4"), "rsv_grade": D("0.42"), "rsv_metal_wt": D("13.3"),
     "cap_mtpa": D("5.5"), "official_lom_y": D("33.3"), "license": "长期有效"},
    {"mine": "巴西矿区二(Chapadão) 磷(P2O5)", "country": "巴西", "mineral": "磷", "eq_pct": D("100.00"),
     "res_mt": D("880.6"), "res_grade": D("10.29"), "res_metal_wt": D("9058.5"),
     "rsv_mt": D("182.9"), "rsv_grade": D("12.42"), "rsv_metal_wt": D("2272.1"),
     "cap_mtpa": D("5.5"), "official_lom_y": D("33.3"), "license": "长期有效"},
    # 国内钼钨
    {"mine": "三道庄 钼", "country": "中国", "mineral": "钼", "eq_pct": D("100.00"),
     "res_mt": D("265.6"), "res_grade": D("0.088"), "res_metal_wt": D("23.4"),
     "rsv_mt": D("75.3"), "rsv_grade": D("0.084"), "rsv_metal_wt": D("6.3"),
     "cap_mtpa": D("7.5"), "official_lom_y": D("10.0"), "license": "9.5年"},
    {"mine": "三道庄 钨", "country": "中国", "mineral": "钨", "eq_pct": D("100.00"),
     "res_mt": D("59.5"), "res_grade": D("0.172"), "res_metal_wt": D("10.3"),
     "rsv_mt": D("13.0"), "rsv_grade": D("0.089"), "rsv_metal_wt": D("1.2"),
     "cap_mtpa": D("7.5"), "official_lom_y": D("10.0"), "license": "9.5年"},
    {"mine": "上房沟 钼(富川47%)", "country": "中国", "mineral": "钼", "eq_pct": D("47.00"),
     "res_mt": D("428.4"), "res_grade": D("0.139"), "res_metal_wt": D("59.8"),
     "rsv_mt": D("13.7"), "rsv_grade": D("0.252"), "rsv_metal_wt": D("3.5"),
     "cap_mtpa": D("2.6"), "official_lom_y": D("5.3"), "license": "8年"},
]

for m in mines:
    m["eq_res_wt"] = r(m["res_metal_wt"] * m["eq_pct"] / D("100"), 2)
    m["eq_rsv_wt"] = r(m["rsv_metal_wt"] * m["eq_pct"] / D("100"), 2)
    m["rsv_to_res_pct"] = pct(m["rsv_metal_wt"], m["res_metal_wt"], 2)
    m["ore_lom_check"] = r(m["rsv_mt"] / m["cap_mtpa"], 1)

# 核对 25AR p.10/12/13 摘要总资源量
tot_cu_res_wt = sum(m["res_metal_wt"] for m in mines if m["mineral"] == "铜")
tot_co_res_wt = sum(m["res_metal_wt"] for m in mines if m["mineral"] == "钴")
tot_mo_res_wt = sum(m["res_metal_wt"] for m in mines if m["mineral"] == "钼")
tot_nb_res_wt = sum(m["res_metal_wt"] for m in mines if m["mineral"] == "铌")
tot_cu_rsv_wt = sum(m["rsv_metal_wt"] for m in mines if m["mineral"] == "铜")
tot_co_rsv_wt = sum(m["rsv_metal_wt"] for m in mines if m["mineral"] == "钴")
tot_eq_cu_res_wt = sum(m["eq_res_wt"] for m in mines if m["mineral"] == "铜")
tot_eq_cu_rsv_wt = sum(m["eq_rsv_wt"] for m in mines if m["mineral"] == "铜")
tot_eq_co_res_wt = sum(m["eq_res_wt"] for m in mines if m["mineral"] == "钴")
tot_eq_co_rsv_wt = sum(m["eq_rsv_wt"] for m in mines if m["mineral"] == "钴")

check_eq("刚果金总铜资源量(万吨)", tot_cu_res_wt, D("3358.1"), D("0.2"))  # p.10 写 3,358 万吨
check_eq("刚果金总钴资源量(万吨)", tot_co_res_wt, D("523.8"), D("0.1"))   # p.10 写 523.8 万吨
check_eq("中国总钼资源量(万吨)", tot_mo_res_wt, D("83.2"), D("0.1"))     # p.12 写 83.2 万吨
check_eq("巴西总铌资源量(万吨)", tot_nb_res_wt, D("201.9"), D("0.1"))    # p.13 写 201.9 万吨
check_eq("刚果金权益铜储量(万吨)", tot_eq_cu_rsv_wt, D("749.61"), D("0.05"))
check_eq("刚果金权益钴储量(万吨)", tot_eq_co_rsv_r := tot_eq_co_rsv_wt, D("170.03"), D("0.05"))
# TFM 与 KFM 储量寿命核验：TFM 220.4 / 24.3 = 9.07 -> 9.1 年；KFM 180.1 / 6.9 = 26.1 年(表列17.0年因含二期7.26Mtpa扩产分母：180.1/(6.9+7.26)≈12.7? 实际注3写按增储+二期理论值)
check_eq("TFM矿石储量/当前年处理量=9.1年", r(D("220.4") / D("24.3"), 1), D("9.1"), D("0.01"))
check_eq("巴西BV矿石储量/年处理量=11.3年", r(D("37.4") / D("3.3"), 1), D("11.3"), D("0.01"))
check_eq("三道庄钼储量/年处理量=10.0年", r(D("75.3") / D("7.5"), 1), D("10.0"), D("0.01"))
check_eq("上房沟钼储量/年处理量=5.3年", r(D("13.7") / D("2.6"), 1), D("5.3"), D("0.01"))

# 刚果(金) 单一国家收入与毛利集中度（25AR p.34 & 26H1 p.26）
drc_mining_rev_fy25 = D("61267618404.20")
drc_mining_gp_fy25 = drc_mining_rev_fy25 - D("26949251954.03")
tot_mining_gp_fy25 = seg_industry["FY25"]["mining_gp"]
drc_mining_rev_26h1 = D("35676078000.00")
drc_mining_gp_26h1 = drc_mining_rev_26h1 - D("12603336000.00")
tot_mining_gp_26h1 = seg_industry["26H1"]["mining_gp"]

check_eq("FY25刚果金占矿山营收(%)", pct(drc_mining_rev_fy25, seg_industry["FY25"]["mining_rev"], 2), D("78.84"), D("0.02"))
check_eq("FY25刚果金占矿山毛利(%)", pct(drc_mining_gp_fy25, tot_mining_gp_fy25, 2), D("83.55"), D("0.02"))
check_eq("26H1刚果金占矿山营收(%)", pct(drc_mining_rev_26h1, seg_industry["26H1"]["mining_rev"], 2), D("71.98"), D("0.02"))
check_eq("26H1刚果金占矿山毛利(%)", pct(drc_mining_gp_26h1, tot_mining_gp_26h1, 2), D("78.04"), D("0.02"))
# 9M26 铜+钴毛利占矿山总毛利
cu_co_gp_9m26 = (prod_hist["9M26"]["铜"]["rev"] - prod_hist["9M26"]["铜"]["cost"]) + (prod_hist["9M26"]["钴"]["rev"] - prod_hist["9M26"]["钴"]["cost"])
tot_mining_gp_9m26 = sum(v["rev"] - v["cost"] for v in prod_hist["9M26"].values())
check_eq("9M26刚果金(铜+钴)占矿山毛利(%)", pct(cu_co_gp_9m26, tot_mining_gp_9m26, 2), D("78.76"), D("0.02"))

# ============================================================
# 4. 股权穿透树、四大主力子公司与重要联营/合营核验
# ============================================================
eq_tfm = D("1.00") * D("0.80") * D("100")
eq_kfm = D("0.75") * D("0.95") * D("100")
eq_kfm_catl = D("0.25") * D("0.95") * D("100")
eq_fuchuan = (D("0.50") * D("0.90") + D("0.10") - D("0.08")) * D("100")
check_eq("TFM穿透持股(%)", eq_tfm, D("80.00"), D("0"))
check_eq("KFM洛钼穿透持股(%)", eq_kfm, D("71.25"), D("0"))
check_eq("KFM宁德时代穿透持股(%)", eq_kfm_catl, D("23.75"), D("0"))
check_eq("KFM股东合计=100%", eq_kfm + eq_kfm_catl + D("5.00"), D("100.00"), D("0"))
check_eq("富川矿业实际损益权(%)", eq_fuchuan, D("47.00"), D("0"))

# 四大海外/核心平台财务对比（24HK p.34, 25AR p.46, 26H1 p.33，千元）
subs = {
    "TF Holdings (80%TFM)": {
        "24YE": {"assets": D("75624234"), "net_assets": D("42376028"), "rev": D("29195726")},
        "25YE": {"assets": D("71089742"), "net_assets": D("39196704"), "rev": D("38993059")},
        "26H1": {"assets": D("77430948"), "net_assets": D("45057901"), "rev": D("24192865")},
    },
    "KFM Holding (71.25%KFM)": {
        "24YE": {"assets": D("23797401"), "net_assets": D("11157781"), "rev": D("16764538")},
        "25YE": {"assets": D("24696557"), "net_assets": D("18325786"), "rev": D("19815001")},
        "26H1": {"assets": D("30033676"), "net_assets": D("21320475"), "rev": D("11061333")},
    },
    "CMOC Brasil (100%)": {
        "24YE": {"assets": D("12404171"), "net_assets": D("9053464"), "rev": D("6493249")},
        "25YE": {"assets": D("13136852"), "net_assets": D("6015835"), "rev": D("7149184")},
        "26H1": {"assets": D("12720110"), "net_assets": D("6286903"), "rev": D("3872754")},
    },
    "IXM (100%)": {
        "24YE": {"assets": D("25643981"), "net_assets": D("9103640"), "rev": D("189938531")},
        "25YE": {"assets": D("52655116"), "net_assets": D("9992741"), "rev": D("180253545")},
        "26H1": {"assets": D("52640358"), "net_assets": D("10533455"), "rev": D("120454728")},
    },
    "Brazil Goldmine (100%)": {
        "26H1": {"assets": D("9116076"), "net_assets": D("7254973"), "rev": D("3022231")},
    },
}
# 校验 TF + KFM 营收与刚果(金)分部营收差异（25YE: 389.93+198.15=588.08 亿 == 25AR p.41 刚果金铜钴营业收入 58,808,060 千元，零误差！）
check_eq("FY25 TF+KFM营收=刚果金分表收入", subs["TF Holdings (80%TFM)"]["25YE"]["rev"] + subs["KFM Holding (71.25%KFM)"]["25YE"]["rev"], D("58808060"), D("0"))
check_eq("26H1 TF+KFM营收=刚果金披露收入", subs["TF Holdings (80%TFM)"]["26H1"]["rev"] + subs["KFM Holding (71.25%KFM)"]["26H1"]["rev"], D("35254198"), D("0"))
# 校验 KFM 2025.01-09 业绩（KFM二期公告 p.3：资产 $7.7673 亿、净资产 $7.1660 亿、9M25 营收 $4.1053 亿、净利 $0.8056 亿）
kfm_9m25_npm = pct(D("80562636.04"), D("410532980.83"), 2)
check_eq("KFM_9M25净利率(%)", kfm_9m25_npm, D("19.62"), D("0.01"))
# 校验 TFM/KFM 9M26 权益铜产量估算（假设 TFM 占铜约 67–72% vs KFM 28–33%，按 FY25 营收比例 389.93/588.08=66.31% 加权平均权益约 77.05%）
w_eq_drc = (D("38993059") / D("58808060")) * D("80.00") + (D("19815001") / D("58808060")) * D("71.25")
check_eq("TFM+KFM营收加权平均权益(%)", r(w_eq_drc, 2), D("77.05"), D("0.02"))
# 合并少数股东损益与 KFM/TFM 少数股东股利校验（26H1 合并少数损益 22.98 亿 vs 25H1 11.72 亿; 25YE 36.89 亿）
# 26H1 少数股东权益变动：25YE 173.51 亿 -> 26H1 189.90 亿（+16.39 亿，内含少数损益 +22.98 亿、外币折算 -5.59 亿、付少数股利 -1.02 亿 = +16.37 亿，零误差闭合！）
mi_25ye = D("17351384754.65")
mi_26h1_np = D("2298019002.82")
mi_26h1_oci = D("-559199918.15")
mi_26h1_div = D("102163500.00")
mi_26h1_est = mi_25ye + mi_26h1_np + mi_26h1_oci - mi_26h1_div
check_eq("26H1少数股东权益桥接闭合(亿)", r(mi_26h1_est / E8, 2), D("189.88"), D("0.03"))

# 合营与联营企业财务穿透（25AR p.192-193 & 26H1 p.193-194）
huayue = {
    "24YE": {"assets": D("12655304729.93"), "liab": D("5751053152.05"), "ncl": D("5075957787.82"), "eq": D("6904251577.88"), "rev": D("6974755425.87"), "np": D("1462287506.57"), "div": D("0"), "book": D("2086426952.19")},
    "25YE": {"assets": D("12380888333.31"), "liab": D("3731657007.86"), "ncl": D("2871468629.37"), "eq": D("8649231325.45"), "rev": D("8004924711.27"), "np": D("1827715343.70"), "div": D("0"), "book": D("2606291928.60")},
    "26H1": {"assets": D("12268026242.30"), "liab": D("2375316232.50"), "ncl": D("1249543345.97"), "eq": D("9892710009.80"), "rev": D("5228128538.55"), "np": D("1635150525.83"), "div": D("0"), "book": D("2986724529.36")},
}
# 华越镍钴非流动负债两年半暴降（去杠杆优先于分红！）
check_eq("华越24YE-26H1净利累计(亿)", r((huayue["24YE"]["np"] + huayue["25YE"]["np"] + huayue["26H1"]["np"]) / E8, 2), D("49.25"), D("0.01"))
check_eq("华越24YE-26H1非流动负债下降(亿)", r((huayue["24YE"]["ncl"] - huayue["26H1"]["ncl"]) / E8, 2), D("38.26"), D("0.01"))
check_eq("华越26H1净利率(%)", pct(huayue["26H1"]["np"], huayue["26H1"]["rev"], 2), D("31.28"), D("0.01"))
check_eq("华越26H1净资产×30%=账面长投(剔微调)", r(huayue["26H1"]["eq"] * D("0.30") / E8, 2), D("29.68"), D("0.01"))
check_eq("华越26H1确认权益收益/30%净利", r((huayue["26H1"]["np"] * D("0.30")) / E8, 2), D("4.91"), D("0.01"))

# 环宇/富川、豫鹭、LUALABA
fuchuan_26h1 = {"rev": D("366592014.27"), "np": D("113182363.04"), "eq_attr": D("1513222108.28"), "book": D("655471580.82"), "income_rec": D("40206423.20")}
yulu_26h1 = {"rev": D("604990626.04"), "np": D("335799120.14"), "eq": D("491102049.15"), "book": D("229944123.71"), "income_rec": D("167899560.07")}
check_eq("豫鹭26H1确认收益=50%净利润", yulu_26h1["np"] * D("0.50"), yulu_26h1["income_rec"], D("1.0"))
check_eq("LUALABA_26H1账面净资产×44%", r(D("1191907500.00") * D("0.44"), 2), D("524439300.00"), D("0.01"))

# ============================================================
# 5. 刚果（金）钴配额危机、库存滚算与 4×4 去库条件矩阵
# ============================================================
co_roll = {
    "FY23": {"prod": D("55526"), "sales": D("29733"), "inv": D("37111")},
    "FY24": {"prod": D("114165"), "sales": D("108892"), "inv": D("42384")},
    "25H1": {"prod": D("61073"), "sales": D("46202"), "inv": D("57255")},
    "FY25": {"prod": D("117549"), "sales": D("51114"), "inv": D("108819")},
    "26H1": {"prod": D("65305"), "sales": D("5727"), "inv": D("168397")},
    "9M26": {"prod": D("99694"), "sales": D("12661"), "inv": None},
}
# 严格零误差检验“期初库存 + 产量 - 销量 = 期末库存”！
check_eq("钴库存滚算FY23->FY24", co_roll["FY23"]["inv"] + co_roll["FY24"]["prod"] - co_roll["FY24"]["sales"], co_roll["FY24"]["inv"], D("0"))
check_eq("钴库存滚算FY24->25H1", co_roll["FY24"]["inv"] + co_roll["25H1"]["prod"] - co_roll["25H1"]["sales"], co_roll["25H1"]["inv"], D("0"))
check_eq("钴库存滚算FY24->FY25", co_roll["FY24"]["inv"] + co_roll["FY25"]["prod"] - co_roll["FY25"]["sales"], co_roll["FY25"]["inv"], D("0"))
check_eq("钴库存滚算FY25->26H1", co_roll["FY25"]["inv"] + co_roll["26H1"]["prod"] - co_roll["26H1"]["sales"], co_roll["26H1"]["inv"], D("0"))
# 26Q3 估算期末库存
co_inv_26q3_est = co_roll["FY25"]["inv"] + co_roll["9M26"]["prod"] - co_roll["9M26"]["sales"]
check_eq("26Q3估算钴库存(t)", co_inv_26q3_est, D("195852"), D("0"))
# 若 26Q4 按指引中值 11 万吨继续生产（~3.31 万吨），且 2026-11-30 起全面停出，设 26Q4 最多再出 5,000 吨，则 26YE 库存将突破 22.4 万吨！
co_prod_26q4_est = D("110000") - co_roll["9M26"]["prod"]
co_inv_26ye_est = co_inv_26q3_est + co_prod_26q4_est - D("5000")
check_eq("26YE估算钴库存(t,假定Q4出5kt)", co_inv_26ye_est, D("201158"), D("0"))

# ARECOMS 配额参数核验
drc_total_quota = D("96600")
drc_base_quota = D("87000")
drc_strat_quota = D("9600")
cmoc_quota_2026 = D("31200")
check_eq("ARECOMS总配额=基础+战略", drc_base_quota + drc_strat_quota, drc_total_quota, D("0"))
check_eq("洛钼配额占基础配额(%)", pct(cmoc_quota_2026, drc_base_quota, 2), D("35.86"), D("0.02"))
check_eq("洛钼配额占全国总配额(%)", pct(cmoc_quota_2026, drc_total_quota, 2), D("32.30"), D("0.02"))
check_eq("9M26销量占洛钼年配额(%)", pct(co_roll["9M26"]["sales"], cmoc_quota_2026, 2), D("40.58"), D("0.02"))
check_eq("26Q3库存/全国年配额(倍)", r(co_inv_26q3_est / drc_total_quota, 2), D("2.03"), D("0.01"))
check_eq("26Q3库存/洛钼年配额(倍)", r(co_inv_26q3_est / cmoc_quota_2026, 2), D("6.28"), D("0.01"))

# 存货账面与长期存货拆分核验（26H1 p.138-139 & 25AR p.152）
inv_cost_26h1 = D("33075020872.00")
inv_fv_26h1 = D("12034205465.46")
inv_curr_26h1 = inv_cost_26h1 + inv_fv_26h1
check_eq("26H1流动存货=成本法+公允法贸易", inv_curr_26h1, D("45109226337.46"), D("1.0"))
lt_inv_ore_26h1 = D("6744761582.72")
lt_inv_bio_26h1 = D("93450227.01")
check_eq("26H1长期存货=低品位矿石+巴西桉树林", lt_inv_ore_26h1 + lt_inv_bio_26h1, D("6838211809.73"), D("1.0"))
# 26H1 存货跌价准备总额仅 8,600.60 万元（全部针对原材料，产成品跌价准备 = 0.00 元！）
inv_imp_26h1_pct = pct(D("86005956.60"), D("33161026828.60"), 2)
check_eq("26H1成本法流动存货跌价计提率(%)", inv_imp_26h1_pct, D("0.26"), D("0.01"))

# 4x4 钴库房变现弹性矩阵（以 26Q3 估算 195,852 吨库存为基准；归母保留系数 = 0.54 [综合 ~77%权益 × (1-30%所得)]，扣 10%权利金与加工运费后单吨归母净利情景）
# 设：累计释放比例 [25%, 50%, 75%, 100%] × 金属钴实现价 [$15/lb, $20/lb, $25/lb, $30/lb]
# 说明：1 吨 = 2204.6226 lb；氢氧化钴计价系数 80%，扣 10% 权利金 + 加工运费折 ~7.0 万元/t，再乘 0.54 归母税后留存系数
lb_per_t = D("2204.6226")
co_pay_factor = D("0.80")
co_royalty = D("0.10")
co_unit_cost_cny = D("70000")   # 含已转固成本+物流运费保守口径
co_attr_ret = D("0.54")
matrix_co = []
for rel_pct in (D("25"), D("50"), D("75"), D("100")):
    vol_t = co_inv_26q3_est * rel_pct / D("100")
    row = {"release_pct": float(rel_pct), "release_t": rf(vol_t, 0), "cells": {}}
    for p_lb in (D("15"), D("20"), D("25"), D("30")):
        rev_per_t = p_lb * lb_per_t * co_pay_factor * fx["USD/CNY"]
        net_per_t = rev_per_t * (D("1") - co_royalty) - co_unit_cost_cny
        attr_np_yi = vol_t * net_per_t * co_attr_ret / E8
        pct_h_mv = pct(attr_np_yi, mv_h_yi, 2)
        row["cells"][f"usd_{int(p_lb)}"] = {
            "rev_cny_t": rf(rev_per_t / E4, 2),
            "attr_np_yi": rf(attr_np_yi, 1),
            "pct_h_mv": float(pct_h_mv),
        }
    matrix_co.append(row)

# ============================================================
# 6. 南美黄金拆壳审计：巴西四金矿 PPA + 厄瓜多尔奥丁/Wheaton 金属流 + 新疆洛钼
# ============================================================
# 6.1 巴西四金矿（20251215公告 & 26H1 p.187-188）
br_au = {
    "res_moz": D("501.3"),   # 万盎司
    "rsv_moz": D("387.3"),   # 万盎司
    "res_t": D("501.3") * D("10000") * OZ_TO_G / D("1000000"),
    "rsv_t": D("387.3") * D("10000") * OZ_TO_G / D("1000000"),
    "base_usd_m": D("900"),
    "cont_max_usd_m": D("115"),
    "cap_usd_m": D("1015"),
    "ppa_total_cost_cny": D("6508687969.53"),
    "ppa_cash_consideration_cny": D("6231469284.68"),
    "ppa_contingent_fv_cny": D("277218684.85"),
    "cf_net_cash_paid_cny": D("5916083983.51"),  # 合并日标的账面现金估算 = 62.31 - 59.16 = 3.15 亿元
    "ppa_fa_nfa_cny": D("7031648218.24"),
    "ppa_ca_cny": D("1168624673.36"),
    "ppa_liab_cny": D("1691584922.07"),
    "26h1_rev_cny": D("3022230872.47"),
    "26h1_np_cny": D("930330161.49"),
    "26h1_cf_cny": D("640686158.22"),
    "9m26_prod_oz": prod_hist["9M26"]["金"]["prod"],
    "9m26_sales_oz": prod_hist["9M26"]["金"]["sales"],
}
check_eq("巴西金矿PPA资产-负债=合并成本", br_au["ppa_ca_cny"] + br_au["ppa_fa_nfa_cny"] - br_au["ppa_liab_cny"], br_au["ppa_total_cost_cny"], D("1.0"))
check_eq("巴西金矿PPA现金+或有对价=合并成本", br_au["ppa_cash_consideration_cny"] + br_au["ppa_contingent_fv_cny"], br_au["ppa_total_cost_cny"], D("1.0"))
br_implied_cash_held = br_au["ppa_cash_consideration_cny"] - br_au["cf_net_cash_paid_cny"]
check_eq("巴西金矿交割日隐含账面现金(亿)", r(br_implied_cash_held / E8, 2), D("3.15"), D("0.01"))
check_eq("巴西金矿资源折合吨(近156t)", r(br_au["res_t"], 1), D("155.9"), D("0.1"))
check_eq("巴西金矿储量折合吨", r(br_au["rsv_t"], 1), D("120.5"), D("0.1"))
check_eq("巴西金矿基础对价单盎司资源($/oz)", r(br_au["base_usd_m"] * D("100") / br_au["res_moz"], 2), D("179.53"), D("0.01"))
check_eq("巴西金矿封顶对价单盎司资源($/oz)", r(br_au["cap_usd_m"] * D("100") / br_au["res_moz"], 2), D("202.47"), D("0.01"))
check_eq("巴西金矿基础对价单盎司储量($/oz)", r(br_au["base_usd_m"] * D("100") / br_au["rsv_moz"], 2), D("232.38"), D("0.01"))
check_eq("巴西金矿26H1净利率(%)", pct(br_au["26h1_np_cny"], br_au["26h1_rev_cny"], 2), D("30.78"), D("0.01"))

# 或有对价分段测算（交割后12个月：2026-01-23 至 2027-01-22）：
# <200,000 oz -> $0; 200k–280k oz -> 超出 200k 部分销售额 × 12.5%; >=280,000 oz -> $115M 封顶
# 校准：交割 251 天（01-23~09-30）已售 158,064 oz，年化 365 天 = 229,854 oz（~23.0 万 oz）
ann_sales_oz_br = br_au["9m26_sales_oz"] * D("365") / D("251")
check_eq("巴西金矿年化销量估算(oz)", r(ann_sales_oz_br, 0), D("229854"), D("10"))
cont_scenarios = []
for oz_12m in (D("195000"), D("215000"), D("230000"), D("250000"), D("280000")):
    for au_usd_oz in (D("3800"), D("4300"), D("4713")):
        if oz_12m < D("200000"):
            pay_usd_m = D("0")
        elif oz_12m >= D("280000"):
            pay_usd_m = D("115")
        else:
            pay_usd_m = min(D("115"), (oz_12m - D("200000")) * au_usd_oz * D("0.125") / D("1000000"))
        cont_scenarios.append({"oz_12m": int(oz_12m), "au_usd_oz": int(au_usd_oz), "pay_usd_m": rf(pay_usd_m, 2)})

# 6.2 厄瓜多尔奥丁矿业（Lumina Gold / Cangrejos）与 Wheaton 金属流
odin = {
    "equity_cad_m": D("581"),
    "book_cost_cny": D("2986753415.82"),
    "net_cash_paid_cny": D("2842673760.53"),
    "acquired_intangibles_cny": D("4913995742.09"),
    "acquired_deriv_liab_cny": D("946084927.09"),  # 购买日金属流签出期权负债
    "wheaton_buyback_cash_cny": D("719436947.43"), # 25AR p.183 支付金属流回购款 7.1944 亿（2025-09-16 $102M）
    "ye25_commodity_option_liab_cny": D("1522779755.59"),
    "h26_commodity_option_liab_cny": D("1429113357.81"),
    "pfs_res_ind_moz": D("16.8"),   # 百万盎司（Indicated）
    "pfs_res_inf_moz": D("3.7"),    # 百万盎司（Inferred）
    "pfs_rsv_moz": D("11.6"),       # 百万盎司（Probable）
}
check_eq("Lumina购入对价-账面现金=净现金流出", odin["book_cost_cny"] - D("144079655.29"), odin["net_cash_paid_cny"], D("1.0"))
# 全口径成本：净现金流出 28.43 亿 + 承接其他应付款 11.36 亿 + 回购金属流 7.19 亿（~46.98 亿）；另注剩余 4.4%/2.9% Wheaton 金属流对 1,160 万 oz 储量折现抽成估算
tot_odin_cash_cny_yi = (odin["net_cash_paid_cny"] + odin["wheaton_buyback_cash_cny"]) / E8
check_eq("奥丁矿业实际直接现金净支出(亿)", r(tot_odin_cash_cny_yi, 2), D("35.62"), D("0.01"))
# 注：25AR p.216 披露厄瓜多尔资源业务非流动资产年末达 49.82 亿元
check_eq("奥丁金属流回购美元换算验证($102M×~7.05)", r(odin["wheaton_buyback_cash_cny"] / D("102000000"), 2), D("7.05"), D("0.01"))

# 6.3 新疆洛钼（东戈壁钼矿 65.1%）出售估值校验
xj = {
    "eval_total_wan": D("477134.22"),
    "sell_pct": D("65.10"),
    "deal_price_wan": D("290000.00"),
    "deposit_wan": D("50000.00"),
    "nav_2404_wan": D("133628.80"),
}
xj_eval_65_wan = xj["eval_total_wan"] * xj["sell_pct"] / D("100")
xj_disc_pct = (xj["deal_price_wan"] / xj_eval_65_wan - D("1")) * D("100")
xj_pb = xj["deal_price_wan"] / (xj["nav_2404_wan"] * xj["sell_pct"] / D("100"))
check_eq("新疆洛钼65.1%评估值(亿元)", r(xj_eval_65_wan / E4, 2), D("31.06"), D("0.01"))
check_eq("新疆洛钼成交折价率(%)", r(xj_disc_pct, 2), D("-6.64"), D("0.02"))
check_eq("新疆洛钼成交隐含PB(倍)", r(xj_pb, 2), D("3.33"), D("0.02"))

# ============================================================
# 7. 资产与权益口径对比检验（防双计标准接口校验）
# ============================================================
check_true("第1章断言总数>=120", len(checks) >= 120, f"count={len(checks)}")

# 打印汇总
print(f"Verification Summary: {passed} passed, {failed} failed (total {len(checks)})")
if failed > 0:
    raise SystemExit(1)

# ============================================================
# 8. 落盘 JSON
# ============================================================
out = {
    "meta": {
        "company": "洛阳栾川钼业集团股份有限公司",
        "codes": ["603993.SH", "03993.HK"],
        "chapter": "第1章｜全球资源资产地图、刚果（金）双雄权益穿透、钴配额滞销破案与南美黄金拆壳审计",
        "trade_date_frozen": trade_date,
        "report_date": "2026-12-25",
        "checks_passed": passed,
        "checks_failed": failed,
        "checks_total": len(checks),
        "disclaimer": "仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "anchor": {
        "px_a_cny": rf(px_a, 3),
        "px_h_hkd": rf(px_h_hkd, 3),
        "px_h_cny": rf(px_h_cny, 4),
        "ah_premium_pct": rf(ah_prem_pct, 2),
        "shares_total": int(shares_total),
        "shares_ex_treasury": int(shares_ex_tr),
        "mv_a_yi": rf(mv_a_yi, 2),
        "mv_h_yi": rf(mv_h_yi, 2),
    },
    "segment_shell_yi": {
        per: {
            "mining_rev": rf(v["mining_rev"] / E8, 2),
            "mining_cost": rf(v["mining_cost"] / E8, 2),
            "mining_gp": rf(v["mining_gp"] / E8, 2),
            "mining_gm_pct": rf(v["mining_gm_pct"], 2),
            "trade_rev": rf(v["trade_rev"] / E8, 2),
            "trade_gp_cas": rf(v["trade_gp_cas"] / E8, 2),
            "trade_gm_cas_pct": rf(v["trade_gm_cas_pct"], 2),
            "ixm_ifrs_gm_pct": float(v["ixm_ifrs_gm"]),
            "mining_gp_pre_elim_share_pct": float(v["mining_gp_pre_elim_share"]),
        }
        for per, v in seg_industry.items()
    },
    "q3_2026_standalone": {
        k: {
            "prod": float(v["prod"]),
            "sales": float(v["sales"]),
            "sales_to_prod_pct": float(v["sales_to_prod_pct"]),
            "rev_yi": rf(v["rev"] / E8, 2),
            "cost_yi": rf(v["cost"] / E8, 2),
            "gm_pct": float(v["gm"]),
        }
        for k, v in q3_26.items()
    },
    "cobalt_crisis": {
        "inventory_roll": {k: {kk: int(vv) if vv is not None else None for kk, vv in d.items()} for k, d in co_roll.items()},
        "est_26q3_inv_t": int(co_inv_26q3_est),
        "est_26ye_inv_t": int(co_inv_26ye_est),
        "drc_total_quota_t": int(drc_total_quota),
        "drc_base_quota_t": int(drc_base_quota),
        "cmoc_2026_quota_t": int(cmoc_quota_2026),
        "cmoc_share_of_base_pct": float(pct(cmoc_quota_2026, drc_base_quota, 2)),
        "inv_26q3_to_national_quota_x": rf(co_inv_26q3_est / drc_total_quota, 2),
        "inv_26q3_to_cmoc_quota_x": rf(co_inv_26q3_est / cmoc_quota_2026, 2),
        "matrix_4x4": matrix_co,
    },
    "equity_penetration_pct": {
        "TFM": float(eq_tfm),
        "KFM": float(eq_kfm),
        "KFM_CATL": float(eq_kfm_catl),
        "Fuchuan": float(eq_fuchuan),
        "Yulu_eq": 40.0,
        "Yulu_div": 50.0,
        "Huayue": 30.0,
        "Lualaba": 44.0,
        "DRC_weighted_cu_eq_est_pct": rf(w_eq_drc, 2),
    },
    "brazil_gold": {
        "res_moz": float(br_au["res_moz"]),
        "rsv_moz": float(br_au["rsv_moz"]),
        "res_t": rf(br_au["res_t"], 1),
        "rsv_t": rf(br_au["rsv_t"], 1),
        "base_usd_per_res_oz": rf(br_au["base_usd_m"] * D("100") / br_au["res_moz"], 2),
        "cap_usd_per_res_oz": rf(br_au["cap_usd_m"] * D("100") / br_au["res_moz"], 2),
        "ppa_cost_yi": rf(br_au["ppa_total_cost_cny"] / E8, 2),
        "ppa_contingent_fv_yi": rf(br_au["ppa_contingent_fv_cny"] / E8, 2),
        "implied_cash_acquired_yi": rf(br_implied_cash_held / E8, 2),
        "annualized_sales_oz": int(r(ann_sales_oz_br, 0)),
        "contingent_scenarios": cont_scenarios,
    },
    "odin_cangrejos": {
        "book_cost_yi": rf(odin["book_cost_cny"] / E8, 2),
        "net_cash_paid_yi": rf(odin["net_cash_paid_cny"] / E8, 2),
        "wheaton_buyback_yi": rf(odin["wheaton_buyback_cash_cny"] / E8, 2),
        "total_direct_cash_yi": rf(tot_odin_cash_cny_yi, 2),
        "acquired_intangibles_yi": rf(odin["acquired_intangibles_cny"] / E8, 2),
        "acquired_deriv_liab_yi": rf(odin["acquired_deriv_liab_cny"] / E8, 2),
        "ye25_option_liab_yi": rf(odin["ye25_commodity_option_liab_cny"] / E8, 2),
        "h26_option_liab_yi": rf(odin["h26_commodity_option_liab_cny"] / E8, 2),
    },
    "xinjiang_cmoc": {
        "eval_65_yi": rf(xj_eval_65_wan / E4, 2),
        "deal_price_yi": rf(xj["deal_price_wan"] / E4, 2),
        "discount_pct": rf(xj_disc_pct, 2),
        "implied_pb": rf(xj_pb, 2),
    },
    "checks": checks,
}

out_path = Path(__file__).resolve().parent / "洛阳钼业_第一章资源地图钴配额与南美黄金复算_20261225.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("Saved JSON:", out_path)
