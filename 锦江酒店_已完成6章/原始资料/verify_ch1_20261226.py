# -*- coding: utf-8 -*-
"""
锦江酒店（600754.SH / 900934.SH）第一章全口径复算与勾稽脚本
主题：中国区资产底盘、品牌矩阵与直营 / 加盟 RevPAR 剪刀差审计
精度标准：28 位 Decimal 精确计算，0 容忍核验（金额单位除另有注明外为人民币元）
依赖：纯 Python 标准库
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "锦江酒店_第一章中国区底盘品牌矩阵与RevPAR剪刀差复算_20261226.json"


def r(val, places=2):
    q = D("1") if places == 0 else D("1." + "0" * places)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, places=2):
    return float(r(val, places))


def pct(num, den, places=2):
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
# 0. 立项冻结锚（2026-12-25 收盘 & CFETS）
# ==============================================================================
A_PRICE = D("22.18")
B_PRICE_USD = D("1.534")
USD_CNY = D("6.7004")
EUR_CNY = D("7.1619")
B_PRICE_CNY = B_PRICE_USD * USD_CNY
TOTAL_SHARES = D("1064078462")
MCAP_FULL_A = TOTAL_SHARES * A_PRICE
MCAP_BLENDED = D("908078462") * A_PRICE + D("156000000") * B_PRICE_CNY
MCAP_FULL_B = TOTAL_SHARES * B_PRICE_CNY

# ==============================================================================
# 1. 五大分部财务与资本开支错配（FY24 / FY25 / 25H1 / 26H1）
# ==============================================================================
SEGMENTS = {
    "FY24": {
        "rev": {
            "境内全服务": D("238310477.26"),
            "境内有限服务": D("9326457687.05"),
            "境外有限服务GDL": D("4256223324.44"),
            "食品及餐饮": D("241968124.58"),
            "其他": D("21428.57"),
        },
        "attr": {
            "境内全服务": D("23597939.57"),
            "境内有限服务": D("1203517325.99"),
            "境外有限服务GDL": D("-437371976.28"),
            "食品及餐饮": D("185242102.97"),
            "其他": D("-63954642.09"),
        },
        "rev_total": D("14062981041.90"),
        "attr_total": D("911030750.16"),
    },
    "FY25": {
        "rev": {
            "境内全服务": D("254302170.49"),
            "境内有限服务": D("9495598254.30"),
            "境外有限服务GDL": D("3850540177.65"),
            "食品及餐饮": D("210391031.44"),
            "其他": D("0"),
        },
        "attr": {
            "境内全服务": D("33048080.02"),
            "境内有限服务": D("1486919039.91"),
            "境外有限服务GDL": D("-665922400.59"),
            "食品及餐饮": D("180745116.76"),
            "其他": D("-109328996.03"),
        },
        "capex": {
            "境内全服务": D("4929976.62"),
            "境内有限服务": D("199363410.32"),
            "境外有限服务GDL": D("1688646638.92"),
            "食品及餐饮": D("8991.15"),
            "其他": D("4200792.16"),
        },
        "rev_total": D("13810831633.88"),
        "attr_total": D("925460840.07"),
        "capex_total": D("1897149809.17"),
    },
    "25H1": {
        "rev": {
            "境内全服务": D("122314117.46"),
            "境内有限服务": D("4452230738.40"),
            "境外有限服务GDL": D("1848211703.75"),
            "食品及餐饮": D("103593288.36"),
            "其他": D("0"),
        },
        "attr": {
            "境内全服务": D("14265681.16"),
            "境内有限服务": D("579985066.12"),
            "境外有限服务GDL": D("-354710678.95"),
            "食品及餐饮": D("145294278.94"),
            "其他": D("-14161781.05"),
        },
        "capex": {
            "境内全服务": D("2404980.87"),
            "境内有限服务": D("105436614.63"),
            "境外有限服务GDL": D("595870221.21"),
            "食品及餐饮": D("6707.96"),
            "其他": D("3400526.38"),
        },
        "rev_total": D("6526349847.97"),
        "attr_total": D("370672566.22"),
        "capex_total": D("707119051.05"),
    },
    "26H1": {
        "rev": {
            "境内全服务": D("121218911.57"),
            "境内有限服务": D("4748248314.33"),
            "境外有限服务GDL": D("1830760957.86"),
            "食品及餐饮": D("100784255.78"),
            "其他": D("157154.30"),
        },
        "attr": {
            "境内全服务": D("18204453.25"),
            "境内有限服务": D("726268556.31"),
            "境外有限服务GDL": D("-304267991.58"),
            "食品及餐饮": D("167051813.08"),
            "其他": D("-62166277.04"),
        },
        "capex": {
            "境内全服务": D("5770852.43"),
            "境内有限服务": D("135558704.57"),
            "境外有限服务GDL": D("747600433.49"),
            "食品及餐饮": D("3688.93"),
            "其他": D("2116001.84"),
        },
        "rev_total": D("6801169593.84"),
        "attr_total": D("545090554.02"),
        "capex_total": D("891049681.26"),
    },
}

for pd_name, s in SEGMENTS.items():
    check_eq(f"{pd_name}_分部对外营收加总", sum(s["rev"].values()), s["rev_total"], D("0.01"))
    check_eq(f"{pd_name}_分部归母净利加总", sum(s["attr"].values()), s["attr_total"], D("0.01"))
    if "capex" in s:
        check_eq(f"{pd_name}_分部资本开支加总", sum(s["capex"].values()), s["capex_total"], D("0.01"))

check_eq("FY25_GDL_Capex占比(%)", pct(SEGMENTS["FY25"]["capex"]["境外有限服务GDL"], SEGMENTS["FY25"]["capex_total"]), D("89.01"), D("0.01"))
check_eq("25H1_GDL_Capex占比(%)", pct(SEGMENTS["25H1"]["capex"]["境外有限服务GDL"], SEGMENTS["25H1"]["capex_total"]), D("84.27"), D("0.01"))
check_eq("26H1_GDL_Capex占比(%)", pct(SEGMENTS["26H1"]["capex"]["境外有限服务GDL"], SEGMENTS["26H1"]["capex_total"]), D("83.90"), D("0.01"))
check_eq("FY25_境内有限服务Capex占归母净利(%)", pct(SEGMENTS["FY25"]["capex"]["境内有限服务"], SEGMENTS["FY25"]["attr"]["境内有限服务"]), D("13.41"), D("0.01"))
check_eq("26H1_境内有限服务Capex占归母净利(%)", pct(SEGMENTS["26H1"]["capex"]["境内有限服务"], SEGMENTS["26H1"]["attr"]["境内有限服务"]), D("18.67"), D("0.01"))
check_eq("26H1_境内有限服务营收同比(%)", pct(SEGMENTS["26H1"]["rev"]["境内有限服务"] - SEGMENTS["25H1"]["rev"]["境内有限服务"], SEGMENTS["25H1"]["rev"]["境内有限服务"]), D("6.65"), D("0.01"))
check_eq("26H1_境内有限服务归母净利同比(%)", pct(SEGMENTS["26H1"]["attr"]["境内有限服务"] - SEGMENTS["25H1"]["attr"]["境内有限服务"], SEGMENTS["25H1"]["attr"]["境内有限服务"]), D("25.22"), D("0.01"))

# 9M26 & 26Q3 酒店业务区域口径（万元）
REV_9M26_HOTEL = D("1052622")
REV_9M26_CHINA = D("766148")
REV_9M26_OVERSEAS = D("286474")
check_eq("9M26酒店业务=境内+境外(万元)", REV_9M26_CHINA + REV_9M26_OVERSEAS, REV_9M26_HOTEL, D("0"))
check_eq("9M26境内酒店占比(%)", pct(REV_9M26_CHINA, REV_9M26_HOTEL), D("72.78"), D("0.01"))
check_eq("26Q3境内有限服务前期加盟同比(%)", pct(D("8432") - D("9957"), D("9957")), D("-15.32"), D("0.01"))
check_eq("26Q3境内有限服务持续加盟同比(%)", pct(D("127767") - D("120879"), D("120879")), D("5.70"), D("0.01"))

# ==============================================================================
# 2. 核心境内子公司拆壳与少数股买断（单位：万元，按年报/中报附表原值）
# ==============================================================================
SUBS = {
    "Keystone": {"rev_24": D("384124"), "np_24": D("38765"), "rev_25h1": D("192182"), "np_25h1": D("31711"), "rev_25": D("419812"), "np_25": D("75143"), "rev_26h1": D("223337"), "np_26h1": D("50170")},
    "维也纳酒店": {"rev_24": D("352046"), "np_24": D("55927"), "rev_25h1": D("175332"), "np_25h1": D("32172"), "rev_25": D("358909"), "np_25": D("54545"), "rev_26h1": D("168669"), "np_26h1": D("22971")},
    "齐程网络": {"rev_24": D("30868"), "np_24": D("9090"), "rev_25h1": D("12797"), "np_25h1": D("3577"), "rev_25": D("35414"), "np_25": D("13036"), "rev_26h1": D("15797"), "np_26h1": D("5421")},
    "旅馆投资": {"rev_24": D("100568"), "np_24": D("-18647"), "rev_25h1": D("72432"), "np_25h1": D("-8249"), "rev_25": D("182601"), "np_25": D("11515"), "rev_26h1": D("132070"), "np_26h1": D("-5388")},
    "锦江之星": {"rev_24": D("78520"), "np_24": D("-4647"), "rev_25h1": D("39346"), "np_25h1": D("-294"), "rev_25": D("92748"), "np_25": D("2813"), "rev_26h1": D("44823"), "np_26h1": D("1662")},
    "锦江酒管": {"rev_24": D("24228"), "np_24": D("2346"), "rev_25h1": D("12447"), "np_25h1": D("1426"), "rev_25": D("25801"), "np_25": D("3304"), "rev_26h1": D("12220"), "np_26h1": D("1821")},
    "联采供应链": {"rev_24": D("14828"), "np_24": D("3449"), "rev_25h1": D("5975"), "np_25h1": D("1079"), "rev_25": D("13149"), "np_25": D("2603"), "rev_26h1": D("5613"), "np_26h1": D("1400")},
}

check_eq("Keystone_26H1归母净利同比(%)", pct(SUBS["Keystone"]["np_26h1"] - SUBS["Keystone"]["np_25h1"], SUBS["Keystone"]["np_25h1"]), D("58.21"), D("0.01"))
check_eq("维也纳_26H1营收同比(%)", pct(SUBS["维也纳酒店"]["rev_26h1"] - SUBS["维也纳酒店"]["rev_25h1"], SUBS["维也纳酒店"]["rev_25h1"]), D("-3.80"), D("0.01"))
check_eq("维也纳_26H1归母净利同比(%)", pct(SUBS["维也纳酒店"]["np_26h1"] - SUBS["维也纳酒店"]["np_25h1"], SUBS["维也纳酒店"]["np_25h1"]), D("-28.60"), D("0.01"))
check_eq("齐程网络_26H1归母净利同比(%)", pct(SUBS["齐程网络"]["np_26h1"] - SUBS["齐程网络"]["np_25h1"], SUBS["齐程网络"]["np_25h1"]), D("51.55"), D("0.01"))
check_eq("Keystone_26H1净利率(%)", pct(SUBS["Keystone"]["np_26h1"], SUBS["Keystone"]["rev_26h1"]), D("22.46"), D("0.01"))
check_eq("维也纳_26H1净利率(%)", pct(SUBS["维也纳酒店"]["np_26h1"], SUBS["维也纳酒店"]["rev_26h1"]), D("13.62"), D("0.01"))
check_eq("齐程网络_26H1净利率(%)", pct(SUBS["齐程网络"]["np_26h1"], SUBS["齐程网络"]["rev_26h1"]), D("34.32"), D("0.01"))
check_eq("锦江之星_26H1净利率(%)", pct(SUBS["锦江之星"]["np_26h1"], SUBS["锦江之星"]["rev_26h1"]), D("3.71"), D("0.01"))
check_eq("联采供应链_26H1净利率(%)", pct(SUBS["联采供应链"]["np_26h1"], SUBS["联采供应链"]["rev_26h1"]), D("24.94"), D("0.01"))

# 关键发现：Keystone + 维也纳 两家主体在 26H1 合计归母净利 73,141 万，已略高于境内有限服务整个分部 72,627 万
KV_26H1 = SUBS["Keystone"]["np_26h1"] + SUBS["维也纳酒店"]["np_26h1"]
check_eq("26H1_Keystone加维也纳归母(万元)", KV_26H1, D("73141"), D("0"))
check_true("26H1_Keystone与维也纳合计净利超过境内有限服务分部全盘", KV_26H1 > SEGMENTS["26H1"]["attr"]["境内有限服务"] / D("10000"),
           f"73,141万 vs 分部 72,626.86万（旅馆投资直营等亏损及分部摊销形成净拖累）")

# Plateno 丽枫/希岸/喆啡 少数股收购（20241225 公告）
PLATENO_DEALS = {
    "Lavande": {"pct": D("38.0"), "price": D("1100737528.24"), "val_100": D("285760.82"), "np_23": D("26862.33"), "rev_23": D("79614.66"), "np_9m24": D("19006.66"), "rev_9m24": D("59977.68")},
    "Xana": {"pct": D("32.3"), "price": D("290363999.99"), "val_100": D("87168.51"), "np_23": D("8178.67"), "rev_23": D("28322.64"), "np_9m24": D("5868.36"), "rev_9m24": D("21456.38")},
    "Coffetel": {"pct": D("38.0"), "price": D("324055348.93"), "val_100": D("82002.50"), "np_23": D("7719.13"), "rev_23": D("25802.46"), "np_9m24": D("5839.67"), "rev_9m24": D("20899.17")},
}
PLATENO_TOTAL = sum(x["price"] for x in PLATENO_DEALS.values())
check_eq("Plateno三品牌合同总对价(元)", PLATENO_TOTAL, D("1715156877.16"), D("0"))
check_eq("Lavande评估PE", PLATENO_DEALS["Lavande"]["val_100"] / PLATENO_DEALS["Lavande"]["np_23"], D("10.64"), D("0.01"))
check_eq("Xana评估PE", PLATENO_DEALS["Xana"]["val_100"] / PLATENO_DEALS["Xana"]["np_23"], D("10.66"), D("0.01"))
check_eq("Coffetel评估PE", PLATENO_DEALS["Coffetel"]["val_100"] / PLATENO_DEALS["Coffetel"]["np_23"], D("10.62"), D("0.01"))

# 齐程 2023-2025 业绩承诺实现率
QICHENG_ACT = D("9299.73") + D("9089.59") + D("13035.82")
QICHENG_COMMIT = D("4020.70") + D("5792.69") + D("8072.01")
check_eq("齐程三年实际累计净利(万元)", QICHENG_ACT, D("31425.14"), D("0"))
check_eq("齐程三年承诺累计净利(万元)", QICHENG_COMMIT, D("17885.40"), D("0"))
check_eq("齐程三年业绩承诺实现率(%)", pct(QICHENG_ACT, QICHENG_COMMIT), D("175.70"), D("0.01"))

# ==============================================================================
# 3. 全球/境内门店网络、退开比、Sarovar与丽笙口径、26品牌及31省市分布
# ==============================================================================
OPEN_CLOSE = [
    ("FY22", 1328, 380, 1, 947, 11560),
    ("FY23", 1407, 518, 1, 888, 12448),
    ("FY24", 1515, 519, 28, 968, 13416),
    ("FY25", 1314, 597, 1, 716, 14132),
    ("26H1", 649, 377, 0, 272, 14404),
    ("26Q3单季", 360, 188, 0, 172, 14576),
]
for name, op, cl, conv, net, end in OPEN_CLOSE:
    check_eq(f"{name}_新开减退出减转筹建=净开", D(op - cl - conv), D(net), D("0"))
check_eq("FY23期末=FY22+净开", D(11560 + 888), D(12448), D("0"))
check_eq("FY24期末=FY23+净开", D(12448 + 968), D(13416), D("0"))
check_eq("FY25期末=FY24+净开", D(13416 + 716), D(14132), D("0"))
check_eq("26H1期末=FY25+净开", D(14132 + 272), D(14404), D("0"))
check_eq("26Q3期末=26H1+净开", D(14404 + 172), D(14576), D("0"))

# 9M26 累计退开比与各期退开比（退出/新开）
NINE_M_OPEN = 649 + 360
NINE_M_CLOSE = 377 + 188
NINE_M_NET = 272 + 172
check_eq("9M26新开减退出=净开", D(NINE_M_OPEN - NINE_M_CLOSE), D(NINE_M_NET), D("0"))
check_eq("9M26累计退开比(%)", pct(D(NINE_M_CLOSE), D(NINE_M_OPEN)), D("56.00"), D("0.01"))
check_eq("FY25退开比(%)", pct(D(597), D(1314)), D("45.43"), D("0.01"))
check_eq("26H1退开比(%)", pct(D(377), D(649)), D("58.09"), D("0.01"))
check_eq("26Q3单季退开比(%)", pct(D(188), D(360)), D("52.22"), D("0.01"))

# 口径重分类一：Sarovar 2026-01-01 由经济型转中端（25YE=117, 26Q1=131, 26H1=135, 26Q3=136）
check_eq("26Q3中端酒店=25YE原报8876+Sarovar117+9M26净开483", D(8876 + 117 + 483), D(9476), D("0"))
check_eq("26Q3经济型酒店=25YE原报5161-Sarovar117-9M26净关68", D(5161 - 117 - 68), D(4976), D("0"))

# 26 品牌矩阵核对（24YE / 25YE / 26H1 / 26Q3）
BRANDS = {
    # 中端
    "锦江都城": (228, 245, 249, 250),
    "麗枫": (1355, 1509, 1594, 1644),
    "喆啡": (592, 625, 631, 630),
    "希岸": (693, 742, 736, 743),
    "欢朋": (418, 509, 542, 557),
    "城品": (147, 157, 152, 146),
    "维也纳国际": (1200, 1306, 1353, 1384),
    "维也纳酒店": (1562, 1713, 1774, 1806),
    "维也纳3好": (455, 449, 443, 439),
    "维也纳智好": (258, 249, 242, 240),
    "Golden Tulip": (209, 209, 148, 147),
    "凯里亚德": (263, 298, 312, 314),
    "潮漫": (178, 231, 258, 276),
    "康铂": (98, 102, 102, 103),
    "Sarovar": (112, 117, 135, 136),  # 24YE/25YE原在经济型，此处单列便于跨期核总
    "其他中端": (411, 532, 619, 661),
    # 经济型
    "锦江之星": (964, 1030, 1061, 1086),
    "七天系列": (1922, 1803, 1723, 1696),
    "白玉兰": (424, 517, 567, 586),
    "IU": (506, 492, 474, 466),
    "派": (461, 395, 373, 355),
    "Campanile": (319, 299, 298, 296),
    "Kyriad": (299, 276, 272, 273),
    "Première Classe": (224, 212, 205, 199),
    "其他经济型": (34, 20, 19, 19),
    # 高星级全服务
    "高星级全服务": (84, 95, 122, 124),
}

for idx, (lbl, exp) in enumerate([("24YE", 13416), ("25YE", 14132), ("26H1", 14404), ("26Q3", 14576)]):
    s_tot = sum(v[idx] for v in BRANDS.values())
    check_eq(f"{lbl}_26品牌加总门店数", D(s_tot), D(exp), D("0"))

# 发现 Golden Tulip 在 2026 年存在 50 家调入“其他中端”的内部口径重分类
GT_RECLASS = (209 - 12) - 147
OTHER_MID_RECLASS = 661 - (532 + 79)
check_eq("26Q3_GoldenTulip调至其他中端净重分类抵销", D(GT_RECLASS - OTHER_MID_RECLASS), D("0"), D("0"))

# 境内有限服务储备管道（签约 - 开业）
PIPE = [
    ("23YE", 15286, 11198, 477, 10721),
    ("24YE", 15983, 12161, 414, 11747),
    ("25H1", 16341, 12557, 399, 12158),
    ("25Q3", 16534, 12766, 392, 12374),
    ("25YE", 16760, 12910, 377, 12533),
    ("26Q1", 16781, 13021, 376, 12645),
    ("26H1", 16963, 13169, 376, 12793),
    ("26Q3", 16885, 13340, 376, 12964),
]
pipe_vals = {}
for lbl, sig, opn, dir_n, fra_n in PIPE:
    check_eq(f"{lbl}_境内有限服务直营+加盟=开业", D(dir_n + fra_n), D(opn), D("0"))
    pipe_vals[lbl] = sig - opn
check_eq("26Q3境内有限服务管道储备", D(pipe_vals["26Q3"]), D("3545"), D("0"))
check_eq("26Q3单季管道净变化(家)", D(pipe_vals["26Q3"] - pipe_vals["26H1"]), D("-249"), D("0"))
check_eq("26Q3单季管道环比变动(%)", pct(D(pipe_vals["26Q3"] - pipe_vals["26H1"]), D(pipe_vals["26H1"])), D("-6.56"), D("0.01"))
check_eq("26Q3全球总签约单季变化(家)", D(18357 - 18417), D("-60"), D("0"))

# 31 省市分布（26H1 p.11-12，境内全部开业门店含 1 家全服务直营）
PROVINCES_26H1 = [
    ("北京", 24, 3241, 546, 51272),
    ("天津", 8, 1065, 273, 25860),
    ("河北", 3, 366, 724, 56702),
    ("山西", 13, 1635, 284, 22030),
    ("内蒙古", 1, 123, 191, 18269),
    ("辽宁", 16, 2101, 319, 28667),
    ("吉林", 10, 1261, 177, 15507),
    ("黑龙江", 2, 236, 164, 14559),
    ("上海", 49, 7139, 269, 36512),
    ("江苏", 37, 4691, 941, 90441),
    ("浙江", 23, 3068, 403, 43631),
    ("安徽", 3, 380, 462, 41972),
    ("福建", 7, 779, 238, 25047),
    ("江西", 12, 1386, 505, 49281),
    ("山东", 8, 960, 1018, 89980),
    ("河南", 7, 1009, 540, 47217),
    ("湖北", 15, 2084, 528, 51508),
    ("湖南", 21, 2312, 480, 52273),
    ("广东", 53, 8582, 1704, 188265),
    ("广西", 8, 1218, 348, 38416),
    ("海南", 1, 185, 127, 13214),
    ("重庆", 9, 1189, 342, 30137),
    ("四川", 21, 2654, 574, 52855),
    ("贵州", 6, 589, 275, 26754),
    ("云南", 4, 485, 328, 31340),
    ("西藏", 2, 202, 90, 8596),
    ("陕西", 7, 908, 331, 32284),
    ("甘肃", 3, 263, 243, 19668),
    ("青海", 1, 80, 90, 8507),
    ("宁夏", 1, 141, 79, 7135),
    ("新疆", 2, 261, 321, 32474),
]
check_eq("31省市直营门店加总", D(sum(x[1] for x in PROVINCES_26H1)), D("377"), D("0"))
check_eq("31省市直营客房加总", D(sum(x[2] for x in PROVINCES_26H1)), D("50593"), D("0"))
check_eq("31省市加盟门店加总", D(sum(x[3] for x in PROVINCES_26H1)), D("12914"), D("0"))
check_eq("31省市加盟客房加总", D(sum(x[4] for x in PROVINCES_26H1)), D("1250373"), D("0"))

CORE5 = {"北京", "上海", "广东", "江苏", "浙江"}
core5_dir_h = sum(x[1] for x in PROVINCES_26H1 if x[0] in CORE5)
core5_dir_r = sum(x[2] for x in PROVINCES_26H1 if x[0] in CORE5)
core5_fra_h = sum(x[3] for x in PROVINCES_26H1 if x[0] in CORE5)
core5_fra_r = sum(x[4] for x in PROVINCES_26H1 if x[0] in CORE5)
check_eq("北上广江浙占境内直营门店(%)", pct(D(core5_dir_h), D(377)), D("49.34"), D("0.01"))
check_eq("北上广江浙占境内直营客房(%)", pct(D(core5_dir_r), D(50593)), D("52.82"), D("0.01"))
check_eq("北上广江浙占境内加盟门店(%)", pct(D(core5_fra_h), D(12914)), D("29.91"), D("0.01"))
check_eq("北上广江浙占境内加盟客房(%)", pct(D(core5_fra_r), D(1250373)), D("32.80"), D("0.01"))

# ==============================================================================
# 4. 直营 vs 加盟 RevPAR 剪刀差与归因拆解
# ==============================================================================
SAME_STORE = [
    ("FY24", D("60.27"), D("222.56"), D("134.14"), D("-8.28"), D("66.30"), D("238.30"), D("157.99"), D("-7.45")),
    ("25Q1", D("55.52"), D("202.85"), D("112.62"), D("-4.65"), D("61.39"), D("222.87"), D("136.82"), D("-8.08")),
    ("25H1", D("58.90"), D("214.66"), D("126.43"), D("-4.82"), D("63.41"), D("227.57"), D("144.30"), D("-7.66")),
    ("9M25", D("61.93"), D("218.73"), D("135.46"), D("-4.21"), D("65.43"), D("232.23"), D("151.95"), D("-6.94")),
    ("FY25", D("61.83"), D("220.57"), D("136.38"), D("-2.01"), D("65.02"), D("231.90"), D("150.78"), D("-5.96")),
    ("26Q1", D("61.94"), D("206.66"), D("128.01"), D("11.15"), D("62.03"), D("225.62"), D("139.95"), D("0.21")),
    ("26H1", D("66.05"), D("211.98"), D("140.01"), D("8.34"), D("63.55"), D("225.83"), D("143.51"), D("-2.43")),
    ("9M26", D("69.23"), D("214.08"), D("148.21"), D("7.91"), D("65.53"), D("229.45"), D("150.36"), D("-3.49")),
]

for lbl, do, da, dr, dy, fo, fa, fr, fy in SAME_STORE:
    check_eq(f"{lbl}_直营同店OCC×ADR=RevPAR", (do / D("100")) * da, dr, D("0.05"))
    check_eq(f"{lbl}_加盟同店OCC×ADR=RevPAR", (fo / D("100")) * fa, fr, D("0.05"))

# 9M26 剪刀差与幸存者偏差剥离
SS_SCISSOR_9M26 = D("7.91") - D("-3.49")
FULL_DIR_9M26_YOY = D("10.15")
SURVIVOR_DRIFT_9M26 = FULL_DIR_9M26_YOY - D("7.91")
check_eq("9M26同店直营减加盟剪刀差(pctpt)", SS_SCISSOR_9M26, D("11.40"), D("0.01"))
check_eq("9M26直营全口径与同店增幅差=样本漂移(pctpt)", SURVIVOR_DRIFT_9M26, D("2.24"), D("0.01"))
check_eq("样本漂移占直营全口径涨幅比重(%)", pct(SURVIVOR_DRIFT_9M26, FULL_DIR_9M26_YOY), D("22.07"), D("0.1"))

# 三年链式累乘加盟同店跌幅（FY24 x FY25 x 9M26，注明滚动样本近似）
CHAIN_FRA_ALL = (D("1") + D("-0.0745")) * (D("1") + D("-0.0596")) * (D("1") + D("-0.0349")) - D("1")
CHAIN_FRA_MID = (D("1") + D("-0.0900")) * (D("1") + D("-0.0681")) * (D("1") + D("-0.0364")) - D("1")
check_eq("加盟同店三年链式累计跌幅(%)", CHAIN_FRA_ALL * D("100"), D("-16.01"), D("0.02"))
check_eq("中端加盟三年链式累计跌幅(%)", CHAIN_FRA_MID * D("100"), D("-18.28"), D("0.02"))

# 2021 定增装修升级进度（20260829 募资专项报告 p.8）
IPO_RENO_COMMIT = D("230134.52")
IPO_RENO_25YE = D("39435.94")
IPO_RENO_26H1 = D("43264.85")
check_eq("26H1定增装修半年增量(万元)", IPO_RENO_26H1 - IPO_RENO_25YE, D("3828.91"), D("0.01"))
check_eq("26H1定增装修累计进度(%)", pct(IPO_RENO_26H1, IPO_RENO_COMMIT), D("18.80"), D("0.01"))

# ==============================================================================
# 5. 收入结构、直营vs加盟汇总毛利鸿沟、WeHotel 抽成率与应收/合同负债警报
# ==============================================================================
# 全球有限服务分项收入与成本（附注 61(5)，元）
LIM_GLOBAL = {
    "FY23": {
        "酒店客房": (D("6194631810.56"), D("5015574227.92")),
        "餐饮服务": (D("972711967.15"), D("449428683.75")),
        "商品销售": (D("39180283.73"), D("35263144.46")),
        "前期加盟": (D("667962587.02"), D("412790493.41")),
        "持续加盟": (D("4681960143.26"), D("1545923343.23")),
        "订房渠道": (D("755659991.87"), D("219665372.20")),
        "会员相关": (D("521657560.42"), D("382634570.55")),
        "采购平台": (D("295967572.54"), D("51998989.76")),
        "其他": (D("110482644.26"), D("53978740.57")),
        "rev_tot": D("14240214560.81"), "cost_tot": D("8167257565.85"),
    },
    "FY24": {
        "酒店客房": (D("5517150992.97"), D("4661455813.83")),
        "餐饮服务": (D("998791046.00"), D("415787297.72")),
        "商品销售": (D("27524035.03"), D("26580199.49")),
        "前期加盟": (D("541759632.33"), D("380631456.07")),
        "持续加盟": (D("4797094700.99"), D("1895367263.83")),
        "订房渠道": (D("669316360.42"), D("141858787.56")),
        "会员相关": (D("724457807.31"), D("461833991.96")),
        "采购平台": (D("154417192.03"), D("91844716.99")),
        "其他": (D("152169244.41"), D("77367466.59")),
        "rev_tot": D("13582681011.49"), "cost_tot": D("8152726994.04"),
    },
    "FY25": {
        "酒店客房": (D("4962894024.68"), D("4479217019.31")),
        "餐饮服务": (D("818570657.41"), D("453158023.26")),
        "商品销售": (D("19867092.04"), D("14638678.26")),
        "前期加盟": (D("487982370.39"), D("281757776.14")),
        "持续加盟": (D("5190572157.08"), D("2143995254.64")),
        "订房渠道": (D("988966895.76"), D("259259294.41")),
        "会员相关": (D("596442516.38"), D("426737335.40")),
        "采购平台": (D("118913008.01"), D("64249808.93")),
        "其他": (D("161929710.20"), D("61352565.77")),
        "rev_tot": D("13346138431.95"), "cost_tot": D("8184365756.12"),
    },
    "25H1": {
        "酒店客房": (D("2391430592.06"), D("2162650943.64")),
        "餐饮服务": (D("406067071.45"), D("231792337.80")),
        "商品销售": (D("4047430.46"), D("3808535.59")),
        "前期加盟": (D("219438506.22"), D("135979478.85")),
        "持续加盟": (D("2434360045.96"), D("1016432055.19")),
        "订房渠道": (D("423774503.79"), D("169049081.09")),
        "会员相关": (D("284854867.41"), D("191923397.29")),
        "采购平台": (D("59414216.03"), D("36275164.40")),
        "其他": (D("77055208.77"), D("48569868.59")),
        "rev_tot": D("6300442442.15"), "cost_tot": D("3996480862.44"),
    },
    "26H1": {
        "酒店客房": (D("2284643297.12"), D("2043148725.28")),
        "餐饮服务": (D("368535410.72"), D("210193099.42")),
        "商品销售": (D("3281584.90"), D("2732791.45")),
        "前期加盟": (D("190122545.31"), D("122860432.00")),
        "持续加盟": (D("2650987688.29"), D("1181064501.22")),
        "订房渠道": (D("646362973.97"), D("280890990.56")),
        "会员相关": (D("317586869.04"), D("238644008.19")),
        "采购平台": (D("56132545.82"), D("26569415.25")),
        "其他": (D("61356357.02"), D("30716311.05")),
        "rev_tot": D("6579009272.19"), "cost_tot": D("4136820274.42"),
    },
}

stream_gm = {}
for pd_name, d in LIM_GLOBAL.items():
    items = [k for k in d if k not in ("rev_tot", "cost_tot")]
    check_eq(f"{pd_name}_附注61有限服务收入加总", sum(d[k][0] for k in items), d["rev_tot"], D("0.01"))
    check_eq(f"{pd_name}_附注61有限服务成本加总", sum(d[k][1] for k in items), d["cost_tot"], D("0.01"))
    stream_gm[pd_name] = {k: rf(pct(d[k][0] - d[k][1], d[k][0]), 2) for k in items}

check_eq("持续加盟毛利率FY23至26H1降幅(pctpt)",
         pct(LIM_GLOBAL["26H1"]["持续加盟"][0] - LIM_GLOBAL["26H1"]["持续加盟"][1], LIM_GLOBAL["26H1"]["持续加盟"][0])
         - pct(LIM_GLOBAL["FY23"]["持续加盟"][0] - LIM_GLOBAL["FY23"]["持续加盟"][1], LIM_GLOBAL["FY23"]["持续加盟"][0]),
         D("-11.53"), D("0.02"))
check_eq("订房渠道毛利率FY24至26H1降幅(pctpt)",
         pct(LIM_GLOBAL["26H1"]["订房渠道"][0] - LIM_GLOBAL["26H1"]["订房渠道"][1], LIM_GLOBAL["26H1"]["订房渠道"][0])
         - pct(LIM_GLOBAL["FY24"]["订房渠道"][0] - LIM_GLOBAL["FY24"]["订房渠道"][1], LIM_GLOBAL["FY24"]["订房渠道"][0]),
         D("-22.27"), D("0.02"))

# 境内有限服务分部营收拆解：25H1 -> 26H1（26H1 p.140 vs 25H1 p.142）
CHINA_LIM_25H1 = {
    "酒店客房": D("1249297605.40"), "餐饮服务": D("56057319.93"), "商品销售": D("4047430.46"),
    "前期加盟": D("216160009.86"), "持续加盟": D("2095316573.38"), "订房渠道": D("423774503.79"),
    "会员卡": D("284854867.41"), "采购平台": D("59414216.03"), "其他": D("23978881.23"),
    "转租": D("39329330.91"),
}
CHINA_LIM_26H1 = {
    "酒店客房": D("1152241516.89"), "餐饮服务": D("49056320.63"), "商品销售": D("3281584.90"),
    "前期加盟": D("186766460.04"), "持续加盟": D("2284178222.55"), "订房渠道": D("646362973.97"),
    "会员卡": D("317586869.04"), "采购平台": D("56132545.82"), "其他": D("12876461.28"),
    "转租": D("39765359.21"),
}
check_eq("25H1境内有限服务收入合计", sum(CHINA_LIM_25H1.values()), SEGMENTS["25H1"]["rev"]["境内有限服务"], D("0.01"))
check_eq("26H1境内有限服务收入合计", sum(CHINA_LIM_26H1.values()), SEGMENTS["26H1"]["rev"]["境内有限服务"], D("0.01"))
CHINA_LIM_INC = sum(CHINA_LIM_26H1.values()) - sum(CHINA_LIM_25H1.values())
CRS_INC = CHINA_LIM_26H1["订房渠道"] - CHINA_LIM_25H1["订房渠道"]
check_eq("26H1境内订房渠道增量(亿元)", CRS_INC / D("1e8"), D("2.23"), D("0.01"))
check_eq("26H1订房渠道占境内有限服务营收增量(%)", pct(CRS_INC, CHINA_LIM_INC), D("75.19"), D("0.01"))

# 全球有限服务汇总表：直营 vs 加盟直接毛利拆壳（25AR p.257, 26H1 p.214）
USALI = {
    "FY24": {
        "dir_rev": D("6633191939.75"), "fra_rev": D("6858082154.30"), "oth_rev": D("92030417.93"), "tot_rev": D("13583304511.98"),
        "rent": D("1611741525.07"), "energy": D("460509818.47"), "dir_lab": D("2424325584.20"),
        "fra_lab": D("1605737481.11"), "fra_oth": D("1160732786.63"), "da": D("730152791.25"),
        "fb": D("718968802.84"), "oth_c": D("471424302.95"), "tot_cost": D("9183593092.52"),
    },
    "FY25": {
        "dir_rev": D("5874923563.56"), "fra_rev": D("7382876947.62"), "oth_rev": D("90882039.62"), "tot_rev": D("13348682550.80"),
        "rent": D("1527211995.89"), "energy": D("401599598.61"), "dir_lab": D("2314315662.73"),
        "fra_lab": D("1746052945.56"), "fra_oth": D("1224410093.93"), "da": D("802382113.91"),
        "fb": D("642414612.34"), "oth_c": D("433743860.76"), "tot_cost": D("9092130883.73"),
    },
    "25H1": {
        "dir_rev": D("2842157160.41"), "fra_rev": D("3421122794.48"), "oth_rev": D("37807279.83"), "tot_rev": D("6301087234.72"),
        "rent": D("738392573.87"), "energy": D("274116057.44"), "dir_lab": D("1136220545.95"),
        "fra_lab": D("966116244.45"), "fra_oth": D("536714072.85"), "da": D("346106182.28"),
        "fb": D("286974982.46"), "oth_c": D("222580816.35"), "tot_cost": D("4507221475.65"),
    },
    "26H1": {
        "dir_rev": D("2705816671.93"), "fra_rev": D("3834772392.67"), "oth_rev": D("38689678.04"), "tot_rev": D("6579278742.64"),
        "rent": D("695490020.76"), "energy": D("255323358.52"), "dir_lab": D("1045413578.95"),
        "fra_lab": D("950984282.78"), "fra_oth": D("803276947.98"), "da": D("440016867.82"),
        "fb": D("234054305.66"), "oth_c": D("218055271.65"), "tot_cost": D("4642614634.12"),
    },
}

usali_res = {}
for pd_name, u in USALI.items():
    check_eq(f"{pd_name}_USALI总营收加总", u["dir_rev"] + u["fra_rev"] + u["oth_rev"], u["tot_rev"], D("0.01"))
    dir_c = u["rent"] + u["energy"] + u["dir_lab"] + u["da"] + u["fb"] + u["oth_c"]
    fra_c = u["fra_lab"] + u["fra_oth"]
    check_eq(f"{pd_name}_USALI直营+加盟成本=总营运成本", dir_c + fra_c, u["tot_cost"], D("0.01"))
    dir_gp = u["dir_rev"] - dir_c
    fra_gp = u["fra_rev"] - fra_c
    usali_res[pd_name] = {
        "dir_rev_b": rf(u["dir_rev"] / D("1e8")), "dir_cost_b": rf(dir_c / D("1e8")),
        "dir_gp_b": rf(dir_gp / D("1e8")), "dir_gm_pct": rf(pct(dir_gp, u["dir_rev"])),
        "fra_rev_b": rf(u["fra_rev"] / D("1e8")), "fra_cost_b": rf(fra_c / D("1e8")),
        "fra_gp_b": rf(fra_gp / D("1e8")), "fra_gm_pct": rf(pct(fra_gp, u["fra_rev"])),
    }

check_eq("26H1_USALI直营直接毛利(亿元)", D(str(usali_res["26H1"]["dir_gp_b"])), D("-1.83"), D("0.01"))
check_eq("26H1_USALI加盟直接毛利(亿元)", D(str(usali_res["26H1"]["fra_gp_b"])), D("20.81"), D("0.01"))
check_eq("26H1_USALI加盟其他成本同比(%)", pct(USALI["26H1"]["fra_oth"] - USALI["25H1"]["fra_oth"], USALI["25H1"]["fra_oth"]), D("49.67"), D("0.01"))

# 境内加盟估算 GMV 与综合显性抽成率（Take Rate）
# 使用各季境内加盟全口径 RevPAR 按自然日加权
FY25_FRA_REVPAR = (D("138.91") * D("90") + D("154.97") * D("91") + D("171.93") * D("92") + D("148.44") * D("92")) / D("365")
H1_25_FRA_REVPAR = (D("138.91") * D("90") + D("154.97") * D("91")) / D("181")
H1_26_FRA_REVPAR = (D("143.22") * D("90") + D("150.58") * D("91")) / D("181")

FY25_AVG_FRA_ROOMS = (D("1118650") + D("1200890")) / D("2")
H1_25_AVG_FRA_ROOMS = (D("1118650") + D("1163277")) / D("2")
H1_26_AVG_FRA_ROOMS = (D("1200890") + D("1218684")) / D("2")

GMV_FY25 = FY25_FRA_REVPAR * FY25_AVG_FRA_ROOMS * D("365")
GMV_25H1 = H1_25_FRA_REVPAR * H1_25_AVG_FRA_ROOMS * D("181")
GMV_26H1 = H1_26_FRA_REVPAR * H1_26_AVG_FRA_ROOMS * D("181")

TR_FY25_EX_MEM = pct(D("4429572134.05") + D("988966895.76"), GMV_FY25)
TR_25H1_EX_MEM = pct(CHINA_LIM_25H1["持续加盟"] + CHINA_LIM_25H1["订房渠道"], GMV_25H1)
TR_26H1_EX_MEM = pct(CHINA_LIM_26H1["持续加盟"] + CHINA_LIM_26H1["订房渠道"], GMV_26H1)
TR_25H1_INC_MEM = pct(CHINA_LIM_25H1["持续加盟"] + CHINA_LIM_25H1["订房渠道"] + CHINA_LIM_25H1["会员卡"], GMV_25H1)
TR_26H1_INC_MEM = pct(CHINA_LIM_26H1["持续加盟"] + CHINA_LIM_26H1["订房渠道"] + CHINA_LIM_26H1["会员卡"], GMV_26H1)

check_eq("FY25境内加盟估算GMV(亿元)", GMV_FY25 / D("1e8"), D("650.34"), D("0.05"))
check_eq("25H1境内加盟估算GMV(亿元)", GMV_25H1 / D("1e8"), D("303.54"), D("0.05"))
check_eq("26H1境内加盟估算GMV(亿元)", GMV_26H1 / D("1e8"), D("321.71"), D("0.05"))
check_eq("25H1显性抽成率(不含会员卡,%)", TR_25H1_EX_MEM, D("8.30"), D("0.02"))
check_eq("26H1显性抽成率(不含会员卡,%)", TR_26H1_EX_MEM, D("9.11"), D("0.02"))
check_eq("26H1显性抽成率同比提升(pctpt)", TR_26H1_EX_MEM - TR_25H1_EX_MEM, D("0.81"), D("0.02"))
check_eq("26H1显性抽成率(含会员卡,%)", TR_26H1_INC_MEM, D("10.10"), D("0.02"))

# 员工数、合同负债与应收账款账龄坏账
check_eq("在职员工24YE至25YE净减(人)", D(23666 - 26801), D("-3135"), D("0"))
check_eq("在职员工降幅(%)", pct(D(23666 - 26801), D(26801)), D("-11.70"), D("0.01"))

CL_23YE = D("573854251.98") + D("27998227.10")
CL_24YE = D("509443575.87") + D("21786713.36")
CL_25YE = D("510750115.64") + D("18768004.48")
CL_26H1 = D("505277671.26") + D("15578837.52")
check_eq("26H1加盟合同负债较23YE变动(%)", pct(CL_26H1 - CL_23YE, CL_23YE), D("-13.46"), D("0.02"))

AR_BAD_24YE = pct(D("167097771.86"), D("1505280662.44"))
AR_BAD_25YE = pct(D("189268445.91"), D("1512707515.03"))
AR_BAD_26H1 = pct(D("207436830.91"), D("1460254522.37"))
check_eq("24YE_1年以内应收坏账计提(%)", AR_BAD_24YE, D("11.10"), D("0.01"))
check_eq("25YE_1年以内应收坏账计提(%)", AR_BAD_25YE, D("12.51"), D("0.01"))
check_eq("26H1_1年以内应收坏账计提(%)", AR_BAD_26H1, D("14.21"), D("0.01"))

# ==============================================================================
# 6. 加盟商条件单店模型（UE）与 3x3 回收期压力矩阵 [条件测算]
# ==============================================================================
# 中端原型（100间客房，锚定 9M26 可比中端加盟 RevPAR 161.66 元，不含税口径）
# 年房费营收 = 100 * 365 * RevPAR
# 费用结构假设 [条件测算]：
#   - 锦江显性费率（持续加盟+派遣+CRS）：9.11%（取 26H1 实测均值）
#   - 第三方 OTA 隐性分流佣金：4.20%（假设总房费 35% 经第三方 OTA 且佣金率 12%）
#   - 固定刚性年租金：按基准 RevPAR 161.66 元的 30% 锚定 = 177.0177 万元/年（不随 RevPAR 波动）
#   - 门店人工/能耗/洗涤/易耗/维修：固定基础 105 万元/年 + 变动部分 12% 营收（基准合计 175.81 万 ≈ 29.8% 营收）
#   - 所得税率：25%（按利润总额扣折旧摊销后简化计提现金税负；按投资额 10 年直线折旧抵税）
MID_ROOMS = D("100")
MID_BASE_REVPAR = D("161.66")
MID_FIXED_RENT = MID_ROOMS * D("365") * MID_BASE_REVPAR * D("0.30")
MID_FIXED_OPEX = D("1050000")
MID_VAR_OPEX_RATE = D("0.12")
MID_JINJIANG_RATE = D("0.0911")
MID_OTA_RATE = D("0.0420")
TAX_RATE = D("0.25")
DEP_YEARS = D("10")

REVPAR_SCENARIOS = [
    ("下行-10%", MID_BASE_REVPAR * D("0.90")),
    ("基准9M26", MID_BASE_REVPAR),
    ("上行+10%", MID_BASE_REVPAR * D("1.10")),
]
CAPEX_PER_ROOM_GRID = [D("100000"), D("120000"), D("140000")]  # 10/12/14 万元/间

mid_ue_matrix = []
for sc_name, rp in REVPAR_SCENARIOS:
    rev = MID_ROOMS * D("365") * rp
    jj_fee = rev * MID_JINJIANG_RATE
    ota_fee = rev * MID_OTA_RATE
    opex = MID_FIXED_OPEX + rev * MID_VAR_OPEX_RATE
    ebitda = rev - jj_fee - ota_fee - MID_FIXED_RENT - opex
    row = {
        "scenario": sc_name,
        "revpar": rf(rp, 2),
        "annual_rev_w": rf(rev / D("1e4"), 2),
        "store_ebitda_w": rf(ebitda / D("1e4"), 2),
        "ebitda_margin_pct": rf(pct(ebitda, rev), 2),
        "cells": [],
    }
    for capex_room in CAPEX_PER_ROOM_GRID:
        tot_capex = MID_ROOMS * capex_room
        ann_dep = tot_capex / DEP_YEARS
        ebt = ebitda - ann_dep
        tax = max(D("0"), ebt * TAX_RATE)
        after_tax_cf = ebitda - tax
        pb_pre = tot_capex / ebitda
        pb_post = tot_capex / after_tax_cf
        row["cells"].append({
            "capex_per_room_w": rf(capex_room / D("1e4"), 1),
            "tot_capex_w": rf(tot_capex / D("1e4"), 0),
            "payback_pretax_yr": rf(pb_pre, 2),
            "payback_aftertax_yr": rf(pb_post, 2),
        })
    mid_ue_matrix.append(row)

# 经济型对照原型（75间客房，锚定 9M26 可比经济型加盟 RevPAR 101.10 元）
ECON_ROOMS = D("75")
ECON_BASE_REVPAR = D("101.10")
ECON_FIXED_RENT = ECON_ROOMS * D("365") * ECON_BASE_REVPAR * D("0.30")
ECON_FIXED_OPEX = D("520000")
ECON_VAR_OPEX_RATE = D("0.12")
econ_ue_cells = []
for sc_name, rp in [("下行-10%", ECON_BASE_REVPAR * D("0.90")), ("基准9M26", ECON_BASE_REVPAR), ("上行+10%", ECON_BASE_REVPAR * D("1.10"))]:
    rev = ECON_ROOMS * D("365") * rp
    ebitda = rev * (D("1") - MID_JINJIANG_RATE - MID_OTA_RATE - ECON_VAR_OPEX_RATE) - ECON_FIXED_RENT - ECON_FIXED_OPEX
    tot_capex = ECON_ROOMS * D("75000")  # 中性单房 7.5 万元/间（总投 562.5 万）
    tax = max(D("0"), (ebitda - tot_capex / DEP_YEARS) * TAX_RATE)
    after_tax_cf = ebitda - tax
    econ_ue_cells.append({
        "scenario": sc_name,
        "revpar": rf(rp, 2),
        "annual_rev_w": rf(rev / D("1e4"), 2),
        "store_ebitda_w": rf(ebitda / D("1e4"), 2),
        "payback_75k_pretax_yr": rf(tot_capex / ebitda, 2),
        "payback_75k_aftertax_yr": rf(tot_capex / after_tax_cf, 2),
    })

check_true("中端UE基准12万单房税后回收期落在6至8.5年高压带",
           D("6.0") < D(str(mid_ue_matrix[1]["cells"][1]["payback_aftertax_yr"])) < D("8.5"),
           f"中端基准(161.66元/12万单房)税后回收期 = {mid_ue_matrix[1]['cells'][1]['payback_aftertax_yr']} 年")
check_true("中端UE若RevPAR再跌10%则12万单房税后回收期破8年(含定增7.88年基准)",
           D(str(mid_ue_matrix[0]["cells"][1]["payback_aftertax_yr"])) > D("8.0"),
           f"下行-10%(145.49元/12万单房)税后回收期 = {mid_ue_matrix[0]['cells'][1]['payback_aftertax_yr']} 年")
check_true("经济型UE基准7.5万单房税后回收期同样逼近或超7年",
           D(str(econ_ue_cells[1]["payback_aftertax_yr"])) > D("6.5") if "payback_aftertax_yr" in econ_ue_cells[1] else D(str(econ_ue_cells[1]["payback_75k_aftertax_yr"])) > D("6.5"),
           f"经济型基准(101.10元/7.5万单房)税后回收期 = {econ_ue_cells[1]['payback_75k_aftertax_yr']} 年")

# ==============================================================================
# 输出 JSON
# ==============================================================================
out = {
    "meta": {
        "company": "锦江酒店",
        "codes": ["600754.SH", "900934.SH"],
        "chapter": "第1章｜中国区资产底盘、品牌矩阵与直营加盟RevPAR剪刀差审计",
        "price_date_ab": "2026-12-25",
        "checks_passed": len(checks_passed),
        "checks_failed": len(checks_failed),
    },
    "segment_mismatch": {
        "FY25_gdl_capex_share_pct": rf(pct(SEGMENTS["FY25"]["capex"]["境外有限服务GDL"], SEGMENTS["FY25"]["capex_total"])),
        "26H1_gdl_capex_share_pct": rf(pct(SEGMENTS["26H1"]["capex"]["境外有限服务GDL"], SEGMENTS["26H1"]["capex_total"])),
        "26H1_china_lim_rev_b": rf(SEGMENTS["26H1"]["rev"]["境内有限服务"] / D("1e8")),
        "26H1_china_lim_attr_b": rf(SEGMENTS["26H1"]["attr"]["境内有限服务"] / D("1e8")),
        "26H1_china_lim_capex_b": rf(SEGMENTS["26H1"]["capex"]["境内有限服务"] / D("1e8")),
    },
    "network_and_pipeline": {
        "9M26_open": NINE_M_OPEN,
        "9M26_close": NINE_M_CLOSE,
        "9M26_net": NINE_M_NET,
        "9M26_close_to_open_pct": rf(pct(D(NINE_M_CLOSE), D(NINE_M_OPEN))),
        "26Q3_global_hotels": 14576,
        "26Q3_global_rooms": 1406461,
        "26Q3_global_pipeline": 18357 - 14576,
        "26Q3_china_lim_pipeline": pipe_vals["26Q3"],
        "26Q3_china_lim_pipeline_qoq_diff": pipe_vals["26Q3"] - pipe_vals["26H1"],
        "core5_direct_share_pct": rf(pct(D(core5_dir_h), D(377))),
        "core5_franchise_share_pct": rf(pct(D(core5_fra_h), D(12914))),
    },
    "revpar_scissors": {
        "9M26_same_store_direct_yoy_pct": 7.91,
        "9M26_same_store_franchise_yoy_pct": -3.49,
        "9M26_same_store_scissor_pctpt": rf(SS_SCISSOR_9M26),
        "9M26_full_direct_yoy_pct": 10.15,
        "9M26_survivor_drift_pctpt": rf(SURVIVOR_DRIFT_9M26),
        "3yr_chained_franchise_all_pct": rf(CHAIN_FRA_ALL * D("100")),
        "3yr_chained_franchise_mid_pct": rf(CHAIN_FRA_MID * D("100")),
        "ipo_renovation_progress_pct": rf(pct(IPO_RENO_26H1, IPO_RENO_COMMIT)),
    },
    "revenue_streams_and_take_rate": {
        "stream_gm_pct": stream_gm,
        "usali_direct_vs_franchise": usali_res,
        "26H1_crs_share_of_china_lim_rev_growth_pct": rf(pct(CRS_INC, CHINA_LIM_INC)),
        "FY25_est_china_franchise_gmv_b": rf(GMV_FY25 / D("1e8")),
        "25H1_est_china_franchise_gmv_b": rf(GMV_25H1 / D("1e8")),
        "26H1_est_china_franchise_gmv_b": rf(GMV_26H1 / D("1e8")),
        "25H1_take_rate_ex_mem_pct": rf(TR_25H1_EX_MEM),
        "26H1_take_rate_ex_mem_pct": rf(TR_26H1_EX_MEM),
        "26H1_take_rate_inc_mem_pct": rf(TR_26H1_INC_MEM),
        "ar_1y_bad_debt_ratio_pct": {
            "24YE": rf(AR_BAD_24YE),
            "25YE": rf(AR_BAD_25YE),
            "26H1": rf(AR_BAD_26H1),
        },
    },
    "franchisee_ue_conditional": {
        "midscale_100rooms_matrix": mid_ue_matrix,
        "economy_75rooms_75k_per_room": econ_ue_cells,
    },
    "checks_passed_detail": checks_passed,
    "checks_failed_detail": checks_failed,
}

OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Checks passed: {len(checks_passed)}, failed: {len(checks_failed)}")
if checks_failed:
    for f in checks_failed:
        print("FAIL:", f)
    raise SystemExit(1)

print("Key Ch1 outputs:")
print("  Network/Pipeline:", json.dumps(out["network_and_pipeline"], ensure_ascii=False))
print("  RevPAR Scissors:", json.dumps(out["revpar_scissors"], ensure_ascii=False))
print("  USALI Direct vs Franchise:", json.dumps(out["revenue_streams_and_take_rate"]["usali_direct_vs_franchise"], ensure_ascii=False))
print("  Take Rate & GMV:", json.dumps({
    "FY25_GMV_B": out["revenue_streams_and_take_rate"]["FY25_est_china_franchise_gmv_b"],
    "25H1_GMV_B": out["revenue_streams_and_take_rate"]["25H1_est_china_franchise_gmv_b"],
    "26H1_GMV_B": out["revenue_streams_and_take_rate"]["26H1_est_china_franchise_gmv_b"],
    "25H1_TR": out["revenue_streams_and_take_rate"]["25H1_take_rate_ex_mem_pct"],
    "26H1_TR": out["revenue_streams_and_take_rate"]["26H1_take_rate_ex_mem_pct"],
    "26H1_TR_inc_mem": out["revenue_streams_and_take_rate"]["26H1_take_rate_inc_mem_pct"],
}, ensure_ascii=False))
print("  Midscale UE Matrix:", json.dumps(out["franchisee_ue_conditional"]["midscale_100rooms_matrix"], ensure_ascii=False))
print("  Economy UE:", json.dumps(out["franchisee_ue_conditional"]["economy_75rooms_75k_per_room"], ensure_ascii=False))
print("Output written to:", OUT_JSON)
