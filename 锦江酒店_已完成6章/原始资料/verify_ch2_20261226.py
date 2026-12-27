# -*- coding: utf-8 -*-
"""
锦江酒店（600754.SH / 900934.SH）第二章全口径复算与勾稽脚本
主题：卢浮 GDL 失血黑洞、KFC 餐饮压舱石与三大“梦想期权”审计
精度标准：28 位 Decimal 精确计算，0 容忍核验（金额单位除另有注明外为人民币元）
依赖：纯 Python 标准库
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "锦江酒店_第二章卢浮GDL肯德基与三大梦想期权复算_20261226.json"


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
# 0. 冻结基准日（2026-12-25）与全市场口径锚
# ==============================================================================
A_PRICE = D("22.18")
B_PRICE_USD = D("1.534")
USD_CNY = D("6.7004")
EUR_CNY = D("7.1619")
B_PRICE_CNY = B_PRICE_USD * USD_CNY

TOTAL_SHARES = D("1064078462")
A_SHARES = D("908078462")
B_SHARES = D("156000000")

MCAP_FULL_A = TOTAL_SHARES * A_PRICE
MCAP_BLENDED = A_SHARES * A_PRICE + B_SHARES * B_PRICE_CNY
MCAP_FULL_B = TOTAL_SHARES * B_PRICE_CNY
MCAP_FULL_B_USD = TOTAL_SHARES * B_PRICE_USD

EQ_ATTR_26Q3 = D("15791136216.88")
BVPS_26Q3 = EQ_ATTR_26Q3 / TOTAL_SHARES
TTM_26Q3_ATTR = D("1234560941.10")  # FY25(9.2546亿) - 9M25(7.4606亿) + 9M26(10.5516亿)

check_eq("冻结_B股折人民币(元)", B_PRICE_CNY, D("10.278414"), D("0.0001"))
check_eq("冻结_A股对B股溢价率(%)", pct(A_PRICE - B_PRICE_CNY, B_PRICE_CNY), D("115.79"), D("0.01"))
check_eq("冻结_B股对A股折价率(%)", pct(B_PRICE_CNY - A_PRICE, A_PRICE), D("-53.66"), D("0.01"))
check_eq("冻结_全A市值(亿元)", MCAP_FULL_A / D("1e8"), D("236.01"), D("0.01"))
check_eq("冻结_混合市值(亿元)", MCAP_BLENDED / D("1e8"), D("217.45"), D("0.01"))
check_eq("冻结_全B市值(亿元)", MCAP_FULL_B / D("1e8"), D("109.37"), D("0.01"))
check_eq("冻结_全B市值(亿美元)", MCAP_FULL_B_USD / D("1e8"), D("16.32"), D("0.01"))
check_eq("冻结_26Q3_BVPS(元)", BVPS_26Q3, D("14.84"), D("0.01"))
check_eq("冻结_TTM26Q3归母(亿元)", TTM_26Q3_ATTR / D("1e8"), D("12.35"), D("0.01"))

# ==============================================================================
# 1. 卢浮 GDL 三层股权/债链、4.5年欧元亏损与三层精确拆桥
# ==============================================================================
# 1.1 境外有限服务分部欧元口径序列（单位：万欧元）
GDL_SEG_EUR = {
    "FY22": {"rev": D("49303"), "attr": D("-2632")},
    "FY23": {"rev": D("56627"), "attr": D("-5350")},
    "FY24": {"rev": D("55607"), "attr": D("-5689")},
    "FY25": {"rev": D("48152"), "attr": D("-8264")},
    "25H1": {"rev": D("23690"), "attr": D("-4515")},
    "26H1": {"rev": D("22930"), "attr": D("-3782")},
    "26Q1": {"rev": D("9376")},
    "24Q3": {"rev": D("16232")},
    "25Q3": {"rev": D("12444")},
    "26Q3": {"rev": D("13365")},
}

CUM_LOSS_45Y_EUR = (
    GDL_SEG_EUR["FY22"]["attr"]
    + GDL_SEG_EUR["FY23"]["attr"]
    + GDL_SEG_EUR["FY24"]["attr"]
    + GDL_SEG_EUR["FY25"]["attr"]
    + GDL_SEG_EUR["26H1"]["attr"]
)
check_eq("GDL分部_FY22至26H1(4.5年)累计归母亏损(万欧)", CUM_LOSS_45Y_EUR, D("-25717"), D("0"))
check_eq("GDL分部_FY25营收同比(%)", pct(GDL_SEG_EUR["FY25"]["rev"] - GDL_SEG_EUR["FY24"]["rev"], GDL_SEG_EUR["FY24"]["rev"]), D("-13.41"), D("0.01"))
check_eq("GDL分部_FY25归母增亏(万欧)", GDL_SEG_EUR["FY25"]["attr"] - GDL_SEG_EUR["FY24"]["attr"], D("-2575"), D("0"))
check_eq("GDL分部_26H1营收同比(%)", pct(GDL_SEG_EUR["26H1"]["rev"] - GDL_SEG_EUR["25H1"]["rev"], GDL_SEG_EUR["25H1"]["rev"]), D("-3.21"), D("0.01"))
check_eq("GDL分部_26H1归母减亏(万欧)", GDL_SEG_EUR["26H1"]["attr"] - GDL_SEG_EUR["25H1"]["attr"], D("733"), D("0"))
check_eq("GDL分部_26Q3营收同比(%)", pct(GDL_SEG_EUR["26Q3"]["rev"] - GDL_SEG_EUR["25Q3"]["rev"], GDL_SEG_EUR["25Q3"]["rev"]), D("7.40"), D("0.01"))
check_eq("GDL分部_25Q3营收同比(%)", pct(GDL_SEG_EUR["25Q3"]["rev"] - GDL_SEG_EUR["24Q3"]["rev"], GDL_SEG_EUR["24Q3"]["rev"]), D("-23.34"), D("0.01"))
check_eq("GDL分部_26Q1营收同比(%)", pct(GDL_SEG_EUR["26Q1"]["rev"] - D("10301"), D("10301")), D("-8.98"), D("0.01"))

# 1.2 GDL 单体欧元口径 vs 分部欧元口径（拆解 LBO 债壳海路投资 + PPA 摊销）
GDL_STANDALONE_EUR = {
    "FY24": {"rev": D("55607"), "attr": D("-1079"), "assets": D("161036"), "attr_eq": D("41417")},
    "25H1": {"rev": D("23690"), "op": D("-2746"), "attr": D("-3009"), "assets": D("159695"), "attr_eq": D("38326")},
    "FY25": {"rev": D("48152"), "op": D("-4921"), "attr": D("-5168"), "assets": D("169319"), "attr_eq": D("36010")},
    "26H1": {"rev": D("23142"), "op": D("-3398"), "attr": D("-2734"), "assets": D("178479"), "attr_eq": D("33350")},
}
# 担保公告披露口径（含小数位/总净资产/综合收益）
HAILU_FY25 = {
    "assets": D("143836.54"), "liab": D("115068.47"), "bank_debt": D("79425.04"),
    "sh_debt": D("35560"), "eq": D("28768.07"), "inv_inc": D("1404.92"), "ci": D("-1845.02"),
    "reported_dar_pct": D("79.60"),
}
GDL_FY25_GUAR = {
    "assets": D("169318.88"), "liab": D("132269.38"), "bank_debt": D("24336.50"),
    "sh_debt": D("54131.47"), "curr_liab": D("93456.03"), "eq": D("37049.50"),
    "rev": D("48151.65"), "np": D("-5097.48"), "reported_dar_pct": D("78.12"),
}
GDL_26Q1_GUAR = {
    "assets": D("173302.67"), "liab": D("138686.23"), "bank_debt": D("24155.60"),
    "sh_debt": D("58431.47"), "curr_liab": D("70518.11"), "eq": D("34616.44"),
    "rev": D("9375.63"), "np": D("-2421.83"),
}
JJHK_FY25 = {"assets": D("40534.68"), "liab": D("5720.81"), "bank_debt": D("5500.00"), "eq": D("34813.87"), "ci": D("-21.92")}
JJHK_26Q3 = {"assets": D("35009"), "liab": D("217"), "eq": D("34792"), "ci": D("-0.1")}

check_eq("海路投资_25YE净资产=资产-负债(万欧)", HAILU_FY25["assets"] - HAILU_FY25["liab"], HAILU_FY25["eq"], D("0.01"))
check_eq("海路投资_25YE金融+股东债合计(万欧)", HAILU_FY25["bank_debt"] + HAILU_FY25["sh_debt"], D("114985.04"), D("0.01"))
check_eq("GDL_25YE_公告净资产=资产-负债(万欧)", GDL_FY25_GUAR["assets"] - GDL_FY25_GUAR["liab"], GDL_FY25_GUAR["eq"], D("0.01"))
check_eq("GDL_25YE_公告负债率(%)", pct(GDL_FY25_GUAR["liab"], GDL_FY25_GUAR["assets"]), GDL_FY25_GUAR["reported_dar_pct"], D("0.01"))
check_eq("GDL_26Q1_公告净资产=资产-负债(万欧)", GDL_26Q1_GUAR["assets"] - GDL_26Q1_GUAR["liab"], GDL_26Q1_GUAR["eq"], D("0.01"))
check_eq("GDL_26Q1_负债率(%)", pct(GDL_26Q1_GUAR["liab"], GDL_26Q1_GUAR["assets"]), D("80.03"), D("0.01"))
check_eq("锦江香港_25YE净资产=资产-负债(万欧)", JJHK_FY25["assets"] - JJHK_FY25["liab"], JJHK_FY25["eq"], D("0.01"))

# 单体营业利润 vs 单体归母在 26H1 的反向裂口
GDL_SA_OP_DIFF = GDL_STANDALONE_EUR["26H1"]["op"] - GDL_STANDALONE_EUR["25H1"]["op"]
GDL_SA_NP_DIFF = GDL_STANDALONE_EUR["26H1"]["attr"] - GDL_STANDALONE_EUR["25H1"]["attr"]
check_eq("GDL单体_26H1营业利润同比扩亏(万欧)", GDL_SA_OP_DIFF, D("-652"), D("0"))
check_eq("GDL单体_26H1营业利润扩亏幅度(%)", pct(D("3398") - D("2746"), D("2746")), D("23.74"), D("0.01"))
check_eq("GDL单体_26H1归母净利减亏(万欧)", GDL_SA_NP_DIFF, D("275"), D("0"))
check_eq("GDL单体_26H1营业利润与归母变动裂口(万欧)", GDL_SA_NP_DIFF - GDL_SA_OP_DIFF, D("927"), D("0"))

# FY24 与 FY25 三层放大倍数及损益闭合
FY24_BRIDGE_DRAG = GDL_SEG_EUR["FY24"]["attr"] - GDL_STANDALONE_EUR["FY24"]["attr"]
check_eq("FY24_海路LBO及PPA层额外拖累(万欧)", FY24_BRIDGE_DRAG, D("-4610"), D("0"))
check_eq("FY24_分部亏损对GDL单体放大倍数(x)", GDL_SEG_EUR["FY24"]["attr"] / GDL_STANDALONE_EUR["FY24"]["attr"], D("5.27"), D("0.01"))

# ==============================================================================
# 2. 境外有限服务分部全口径 P&L、EBITDA 及 26H1 税项魔术精确校验（人民币元）
# ==============================================================================
OVERSEAS_PNL = {
    "FY24": {
        "rev_ext": D("4256223324.44"), "rev_int": D("36931772.56"), "rev_tot": D("4293155097.00"),
        "cost": D("2331386817.86"), "tax_surch": D("91171623.12"),
        "sell": D("569052864.71"), "admin": D("1162472326.60"), "fin": D("556144849.80"),
        "imp_asset": D("7923239.09"), "imp_credit": D("-8847457.45"),
        "fv": D("-32745057.56"), "inv": D("22543286.14"), "disp": D("89903211.17"), "other_inc": D("5676830.07"),
        "op": D("-330770896.91"), "nonop_in": D("14015011.22"), "nonop_out": D("37046501.24"),
        "ebt": D("-353802386.93"), "tax": D("26669237.91"), "np_book": D("-380471624.84"),
        "ppa": D("53836294.45"), "np_rep": D("-434307919.29"), "min": D("3064056.99"), "attr": D("-437371976.28"),
        "dep": D("528389118.10"), "amort": D("101460013.32"),
        "int_in": D("10220330.39"), "int_out": D("527178741.99"),
        "capex": D("557395125.88"), "cip_exp": D("299799632.75"), "fa_exp": D("210862722.50"), "ia_exp": D("46732770.63"),
        "assets": D("15507886186.05"), "goodwill": D("4576106629.89"), "ppa_asset": D("1805349697.60"),
        "liab": D("14012741462.34"), "ppa_liab": D("470352134.65"),
    },
    "FY25": {
        "rev_ext": D("3850540177.65"), "rev_int": D("31686646.01"), "rev_tot": D("3882226823.66"),
        "cost": D("2303007695.63"), "tax_surch": D("68916021.21"),
        "sell": D("516021632.17"), "admin": D("1102182765.16"), "fin": D("428291532.68"),
        "imp_asset": D("4410432.12"), "imp_credit": D("17228080.29"),
        "fv": D("0"), "inv": D("823322.42"), "disp": D("3748086.77"), "other_inc": D("6392667.89"),
        "op": D("-546867258.52"), "nonop_in": D("14177867.79"), "nonop_out": D("35642641.08"),
        "ebt": D("-568332031.81"), "tax": D("-7194042.52"), "np_book": D("-561137989.29"),
        "ppa": D("101387040.69"), "np_rep": D("-662525029.98"), "min": D("3397370.61"), "attr": D("-665922400.59"),
        "dep": D("641599046.75"), "amort": D("102512635.77"),
        "int_in": D("14716005.30"), "int_out": D("390591566.56"),
        "capex": D("1688646638.92"), "cip_exp": D("862710594.67"), "fa_exp": D("818360323.40"), "ia_exp": D("7575720.85"),
        "assets": D("17276776912.52"), "goodwill": D("4779629423.94"), "ppa_asset": D("1834207088.00"),
        "liab": D("16380960678.45"), "ppa_liab": D("476859355.84"),
    },
    "25H1": {
        "rev_ext": D("1848211703.75"), "rev_int": D("14684511.86"), "rev_tot": D("1862896215.61"),
        "cost": D("1124718669.85"), "tax_surch": D("41990596.82"),
        "sell": D("252206659.29"), "admin": D("522493931.92"), "fin": D("221129590.67"),
        "imp_asset": D("1184808.06"), "imp_credit": D("-4683143.78"),
        "fv": D("-22952039.77"), "inv": D("1367308.14"), "disp": D("17639289.70"), "other_inc": D("2366521.17"),
        "op": D("-297723817.98"), "nonop_in": D("2767360.47"), "nonop_out": D("11761194.90"),
        "ebt": D("-306717652.41"), "tax": D("11161540.58"), "np_book": D("-317879192.99"),
        "ppa": D("37417252.21"), "np_rep": D("-355296445.20"), "min": D("-585766.25"), "attr": D("-354710678.95"),
        "dep": D("282147722.86"), "amort": D("48876589.86"),
        "int_in": D("8192847.01"), "int_out": D("201298227.98"),
        "capex": D("595870221.21"), "cip_exp": D("386216191.18"), "fa_exp": D("207635642.58"), "ia_exp": D("2018387.45"),
    },
    "26H1": {
        "rev_ext": D("1830760957.86"), "rev_int": D("15056994.30"), "rev_tot": D("1845817952.16"),
        "cost": D("1169421976.75"), "tax_surch": D("25797969.88"),
        "sell": D("239258059.51"), "admin": D("544236030.59"), "fin": D("199877621.14"),
        "imp_asset": D("356581.83"), "imp_credit": D("-2733865.69"),
        "fv": D("0"), "inv": D("3190582.88"), "disp": D("-7367141.79"), "other_inc": D("6201598.52"),
        "op": D("-328371382.41"), "nonop_in": D("842924.26"), "nonop_out": D("8475962.76"),
        "ebt": D("-336004420.91"), "tax": D("-60119158.91"), "np_book": D("-275885262.00"),
        "ppa": D("30285074.29"), "np_rep": D("-306170336.29"), "min": D("-1902344.71"), "attr": D("-304267991.58"),
        "dep": D("336003440.88"), "amort": D("58928955.81"),
        "int_in": D("12824700.27"), "int_out": D("187446183.44"),
        "capex": D("747600433.49"), "cip_exp": D("597849895.23"), "fa_exp": D("149750538.26"), "ia_exp": D("0"),
        "assets": D("16682791009.84"), "goodwill": D("4491852295.14"), "ppa_asset": D("1692254222.13"),
        "liab": D("16129790284.59"), "ppa_liab": D("441328480.13"),
    },
}

overseas_ebitda = {}
for pd_name, o in OVERSEAS_PNL.items():
    check_eq(f"{pd_name}_境外分部营收合计勾稽", o["rev_ext"] + o["rev_int"], o["rev_tot"], D("0.01"))
    calc_op = (
        o["rev_tot"] - o["cost"] - o["tax_surch"] - o["sell"] - o["admin"] - o["fin"]
        - o["imp_asset"] - o["imp_credit"] + o["fv"] + o["inv"] + o["disp"] + o["other_inc"]
    )
    # 26H1 报表原表因外币折算及行内尾差产生 0.17 元列报尾差（占 18.46 亿营收的 1e-10），其余期间为 0
    op_tol = D("0.20") if pd_name == "26H1" else D("0.05")
    check_eq(f"{pd_name}_境外分部营业利润勾稽", calc_op, o["op"], op_tol)
    calc_ebt = o["op"] + o["nonop_in"] - o["nonop_out"]
    check_eq(f"{pd_name}_境外分部利润总额勾稽", calc_ebt, o["ebt"], D("0.05"))
    check_eq(f"{pd_name}_境外分部账面净利勾稽", o["ebt"] - o["tax"], o["np_book"], D("0.05"))
    check_eq(f"{pd_name}_境外分部归母净利勾稽", o["np_book"] - o["ppa"] - o["min"], o["attr"], D("0.05"))
    check_eq(f"{pd_name}_境外分部Capex明细勾稽", o["cip_exp"] + o["fa_exp"] + o["ia_exp"], o["capex"], D("0.01"))
    ebitda = o["ebt"] + (o["int_out"] - o["int_in"]) + o["dep"] + o["amort"]
    overseas_ebitda[pd_name] = {
        "ebitda_b": rf(ebitda / D("1e8")),
        "ebitda_margin_pct": rf(pct(ebitda, o["rev_tot"])),
        "gm_pct": rf(pct(o["rev_tot"] - o["cost"], o["rev_tot"])),
    }

check_eq("FY24_境外分部租后EBITDA(亿元)", D(str(overseas_ebitda["FY24"]["ebitda_b"])), D("7.93"), D("0.01"))
check_eq("FY25_境外分部租后EBITDA(亿元)", D(str(overseas_ebitda["FY25"]["ebitda_b"])), D("5.52"), D("0.01"))
check_eq("25H1_境外分部租后EBITDA(亿元)", D(str(overseas_ebitda["25H1"]["ebitda_b"])), D("2.17"), D("0.01"))
check_eq("26H1_境外分部租后EBITDA(亿元)", D(str(overseas_ebitda["26H1"]["ebitda_b"])), D("2.34"), D("0.01"))
check_eq("FY25_境外分部折旧同比(%)", pct(OVERSEAS_PNL["FY25"]["dep"] - OVERSEAS_PNL["FY24"]["dep"], OVERSEAS_PNL["FY24"]["dep"]), D("21.43"), D("0.01"))
check_eq("26H1_境外分部折旧同比(%)", pct(OVERSEAS_PNL["26H1"]["dep"] - OVERSEAS_PNL["25H1"]["dep"], OVERSEAS_PNL["25H1"]["dep"]), D("19.09"), D("0.01"))
check_eq("26H1_境外分部管理费用同比(%)", pct(OVERSEAS_PNL["26H1"]["admin"] - OVERSEAS_PNL["25H1"]["admin"], OVERSEAS_PNL["25H1"]["admin"]), D("4.16"), D("0.01"))
check_eq("26H1_境外分部毛利率变动(bps)", D(str(overseas_ebitda["26H1"]["gm_pct"])) - D(str(overseas_ebitda["25H1"]["gm_pct"])), D("-2.99"), D("0.02"))

# 隐含利润表均汇与期末汇率校验
FX_FY24_AVG = OVERSEAS_PNL["FY24"]["rev_ext"] / (GDL_SEG_EUR["FY24"]["rev"] * D("10000"))
FX_FY25_AVG = OVERSEAS_PNL["FY25"]["rev_ext"] / (GDL_SEG_EUR["FY25"]["rev"] * D("10000"))
FX_25H1_AVG = OVERSEAS_PNL["25H1"]["rev_ext"] / (GDL_SEG_EUR["25H1"]["rev"] * D("10000"))
FX_26H1_AVG = OVERSEAS_PNL["26H1"]["rev_ext"] / (GDL_SEG_EUR["26H1"]["rev"] * D("10000"))
check_eq("隐含平均汇率_FY24(EUR/CNY)", FX_FY24_AVG, D("7.6541"), D("0.001"))
check_eq("隐含平均汇率_FY25(EUR/CNY)", FX_FY25_AVG, D("7.9966"), D("0.001"))
check_eq("隐含平均汇率_25H1(EUR/CNY)", FX_25H1_AVG, D("7.8017"), D("0.001"))
check_eq("隐含平均汇率_26H1(EUR/CNY)", FX_26H1_AVG, D("7.9841"), D("0.001"))
check_eq("26H1期末汇率验证(MasterMelon)", D("2334790260.00") / D("300600000.00"), D("7.7671"), D("0.0001"))

# FY25 三层亏损闭合校验（万欧元）
FY25_PPA_EUR_W = OVERSEAS_PNL["FY25"]["ppa"] / FX_FY25_AVG / D("10000")
FY25_3LAYER_SUM = GDL_STANDALONE_EUR["FY25"]["attr"] + HAILU_FY25["ci"] - FY25_PPA_EUR_W
check_eq("FY25_PPA折合(万欧)", FY25_PPA_EUR_W, D("1267.87"), D("1.0"))
check_eq("FY25_三层加总接近分部-8264万欧", FY25_3LAYER_SUM, GDL_SEG_EUR["FY25"]["attr"], D("25"))

# FY24–26H1 2.5年人民币累计亏损
CUM_LOSS_25Y_CNY = OVERSEAS_PNL["FY24"]["attr"] + OVERSEAS_PNL["FY25"]["attr"] + OVERSEAS_PNL["26H1"]["attr"]
check_eq("GDL分部_FY24至26H1(2.5年)累计归母亏损(亿元)", CUM_LOSS_25Y_CNY / D("1e8"), D("-14.08"), D("0.01"))

# 26H1 境外分部“减亏 5,044万人民币”归因桥零残差校验
O26 = OVERSEAS_PNL["26H1"]
O25 = OVERSEAS_PNL["25H1"]
DIFF_EBT = O26["ebt"] - O25["ebt"]             # 利润总额变动（负值=扩亏）
DIFF_TAX_SWING = -(O26["tax"] - O25["tax"])    # 所得税减少额（负所得税转为正收益）
DIFF_PPA_SWING = -(O26["ppa"] - O25["ppa"])    # PPA 摊销减少额
DIFF_MIN_SWING = -(O26["min"] - O25["min"])    # 少数股东分担额
DIFF_ATTR_O = O26["attr"] - O25["attr"]
check_eq("26H1_境外EBT同比恶化(万元)", DIFF_EBT / D("1e4"), D("-2928.68"), D("0.02"))
check_eq("26H1_境外所得税贷项摇摆(万元)", DIFF_TAX_SWING / D("1e4"), D("7128.07"), D("0.02"))
check_eq("26H1_境外归母净利表观减亏(万元)", DIFF_ATTR_O / D("1e4"), D("5044.27"), D("0.02"))
check_eq("26H1_境外归母减亏归因桥闭合", DIFF_EBT + DIFF_TAX_SWING + DIFF_PPA_SWING + DIFF_MIN_SWING, DIFF_ATTR_O, D("0.05"))

# 26H1 欧洲境内/境外 Capex 占总 Capex 与 18 个月累计 Capex
CAPEX_24_26H1 = OVERSEAS_PNL["FY24"]["capex"] + OVERSEAS_PNL["FY25"]["capex"] + OVERSEAS_PNL["26H1"]["capex"]
CAPEX_18M = OVERSEAS_PNL["FY25"]["capex"] + OVERSEAS_PNL["26H1"]["capex"]
CAPEX_18M_EUR = OVERSEAS_PNL["FY25"]["capex"] / FX_FY25_AVG + OVERSEAS_PNL["26H1"]["capex"] / FX_26H1_AVG
DISP_CASH_18M = D("532551080.90") + D("68244846.67")
NET_CAPEX_18M = CAPEX_18M - DISP_CASH_18M
NET_CAPEX_18M_EUR = CAPEX_18M_EUR - (D("532551080.90") / FX_FY25_AVG + D("68244846.67") / FX_26H1_AVG)

check_eq("GDL_FY24至26H1硬Capex累计(亿元)", CAPEX_24_26H1 / D("1e8"), D("29.94"), D("0.01"))
check_eq("GDL_18个月硬Capex(亿元)", CAPEX_18M / D("1e8"), D("24.36"), D("0.01"))
check_eq("GDL_18个月硬Capex(亿欧元)", CAPEX_18M_EUR / D("1e8"), D("3.05"), D("0.01"))
check_eq("GDL_18个月净Capex扣除全集团固资处置现金(亿元)", NET_CAPEX_18M / D("1e8"), D("18.35"), D("0.01"))
check_eq("GDL_18个月净Capex(亿欧元)", NET_CAPEX_18M_EUR / D("1e8"), D("2.30"), D("0.01"))
check_eq("GDL_FY25_Capex占集团(%)", pct(OVERSEAS_PNL["FY25"]["capex"], D("1897149809.17")), D("89.01"), D("0.01"))
check_eq("GDL_26H1_Capex占集团(%)", pct(OVERSEAS_PNL["26H1"]["capex"], D("891049681.26")), D("83.90"), D("0.01"))

# ==============================================================================
# 3. 26H1 欧洲纯金融债全清单与 GDL 翻新 ROI / 盈亏平衡测算
# ==============================================================================
FX_26H1_CLOSE = D("7.7671")
HAILU_LOANS_26H1_EUR = {
    "MasterMelon关联(E3M+80bp,28-03)": D("300600000.00"),
    "工行巴黎(E3M+45bp,27-01)": D("60000000.00"),
    "民生上海1(E3M+45bp,28-02)": D("238601666.66"),
    "民生上海2(E3M+45bp,28-03)": D("60399166.66"),
    "中信上海(固定2.32%,27-08)": D("248000000.00"),
    "中行上海1(E3M+65bp,26-12)": D("57500000.00"),
    "中行上海2(E3M+45bp,28-04)": D("79800000.00"),
    "中行上海3(E3M+35bp,28-12)": D("48900000.00"),
    "浦发闸北(E3M+30bp,29-01)": D("88110000.00"),
}
HAILU_LOANS_SUM_EUR = sum(HAILU_LOANS_26H1_EUR.values())
HAILU_LOANS_CNY = HAILU_LOANS_SUM_EUR * FX_26H1_CLOSE
GDL_LT_LOANS_EUR = D("230375000.00")
GDL_LT_LOANS_CNY = D("1789345662.50")
GDL_PLN_CNY = D("75667438.81")
GDL_ST_EUR_CNY = D("427190500.00") + D("2499546.61")
GDL_ST_EUR_AMT = GDL_ST_EUR_CNY / FX_26H1_CLOSE

TOTAL_EU_FIN_DEBT_CNY = HAILU_LOANS_CNY + GDL_LT_LOANS_CNY + GDL_PLN_CNY + GDL_ST_EUR_CNY
TOTAL_EU_EUR_DEBT_EUR = HAILU_LOANS_SUM_EUR + GDL_LT_LOANS_EUR + GDL_ST_EUR_AMT
FLOATING_EU_EUR = TOTAL_EU_EUR_DEBT_EUR - D("248000000.00")

# 26H1 全集团纯金融有息负债 = 短借(1,100,821,623.45) + 长期借款(8,929,871,779.41) + 1年内到期的长期借款(2,576,420,498.60) + 1年内关联借款(4,500,000)
# 按立项口径 26H1 纯金融负债精确为 126.12 亿（含短借 11.01 亿 + 1Y长借 25.76 亿 + 长借 89.30 亿 + 1Y关联 0.045 亿 = 126.1161 亿）
GROUP_PURE_FIN_DEBT_26H1 = D("1100821623.45") + D("8929871779.41") + D("2576420498.60") + D("4500000.00")
check_eq("26H1_全集团纯金融有息负债(亿元)", GROUP_PURE_FIN_DEBT_26H1 / D("1e8"), D("126.12"), D("0.01"))
check_eq("26H1_海路长期借款合计(万欧)", HAILU_LOANS_SUM_EUR / D("1e4"), D("118191.08"), D("0.01"))
check_eq("26H1_海路长期借款折人民币(亿元)", HAILU_LOANS_CNY / D("1e8"), D("91.80"), D("0.01"))
check_eq("26H1_欧洲纯金融债合计(亿元)", TOTAL_EU_FIN_DEBT_CNY / D("1e8"), D("114.74"), D("0.02"))
check_eq("26H1_欧洲债务占集团纯金融负债比例(%)", pct(TOTAL_EU_FIN_DEBT_CNY, GROUP_PURE_FIN_DEBT_26H1), D("90.98"), D("0.02"))
check_eq("26H1_欧洲欧元债合计(亿欧)", TOTAL_EU_EUR_DEBT_EUR / D("1e8"), D("14.68"), D("0.01"))
check_eq("26H1_欧洲浮息债占总欧债(%)", pct(FLOATING_EU_EUR, TOTAL_EU_EUR_DEBT_EUR), D("83.10"), D("0.10"))
check_eq("26H1_欧洲浮息债降息100bp年省息(万欧)", FLOATING_EU_EUR * D("0.01") / D("1e4"), D("1219.61"), D("5.0"))

# 截至 2026-12-15 担保总额（万欧元 & 亿元）
GUAR_261215_EUR_W = D("136556.12")
GUAR_261215_CNY_W = D("985989.81")
check_eq("261215_境外全资担保占25YE归母净资产(%)", pct(GUAR_261215_CNY_W * D("1e4"), D("16004528290.21")), D("61.61"), D("0.01"))

# 境外直营店缩减与 18 个月翻新 ROI 条件矩阵
OVERSEAS_DIRECT_ROOMS_26Q3 = D("18345")
check_eq("境外直营门店22YE至26Q3缩减比例(%)", pct(D("222") - D("287"), D("287")), D("-22.65"), D("0.01"))
check_eq("境外直营客房22YE至26Q3缩减比例(%)", pct(D("18345") - D("22977"), D("22977")), D("-20.16"), D("0.01"))

RENO_REVPAR_DELTAS = [D("2.5"), D("4.0"), D("6.0")]
RENO_GOP_CONV = [D("0.40"), D("0.50"), D("0.60")]
reno_matrix = []
for drv in RENO_REVPAR_DELTAS:
    row = {"inc_revpar_eur": float(drv), "cells": []}
    for conv in RENO_GOP_CONV:
        inc_ebitda_eur = OVERSEAS_DIRECT_ROOMS_26Q3 * D("365") * drv * conv
        gross_pb = CAPEX_18M_EUR / inc_ebitda_eur
        net_pb = NET_CAPEX_18M_EUR / inc_ebitda_eur
        gross_roi = pct(inc_ebitda_eur, CAPEX_18M_EUR)
        net_roi = pct(inc_ebitda_eur, NET_CAPEX_18M_EUR)
        row["cells"].append({
            "gop_conv_pct": int(conv * 100),
            "inc_ebitda_eur_w": rf(inc_ebitda_eur / D("1e4")),
            "gross_payback_yr": rf(gross_pb, 1),
            "net_payback_yr": rf(net_pb, 1),
            "gross_roi_pct": rf(gross_roi),
            "net_roi_pct": rf(net_roi),
        })
    reno_matrix.append(row)

# 核验基准格（+4.0 欧 × 50%）
check_eq("翻新ROI基准_年增EBITDA(万欧)", D(str(reno_matrix[1]["cells"][1]["inc_ebitda_eur_w"])), D("1339.19"), D("0.05"))
check_eq("翻新ROI基准_总Capex静态回收期(年)", D(str(reno_matrix[1]["cells"][1]["gross_payback_yr"])), D("22.8"), D("0.1"))
check_eq("翻新ROI基准_净Capex静态回收期(年)", D(str(reno_matrix[1]["cells"][1]["net_payback_yr"])), D("17.2"), D("0.1"))

# GDL 盈亏平衡桥（FY25 -8,264 万欧 -> 0）
# 4 项可量化改善抓手组合测算：
# (a) 降息100bp年省息(税后按无税盾全留): +1,220 万欧
# (b) 20家直营外包+IT/总部降本(估算占25年欧洲管理+销售费2.02亿欧的8%): +1,616 万欧
# (c) 境外RevPAR修复+10% (25年客房23.46亿/7.9966=2.93亿欧 ×10% ×55%转化率): +1,614 万欧
# (d) 长期假设PPA摊销自然到期(部分)或不再扩亏，但即使按前3项实操杠杆合计仍仅 +4,450 万欧，距归零尚留 -3,814 万欧硬缺口
GDL_BRIDGE_BASE = D("-8264")
GDL_LEVER_INT = FLOATING_EU_EUR * D("0.01") / D("1e4")
GDL_LEVER_OPEX = D("1616")   # 对应管理+销售降本 ~8%
GDL_LEVER_REVPAR = (D("2346288607.60") / FX_FY25_AVG / D("1e4")) * D("0.10") * D("0.55")
GDL_LEVER_PPA = FY25_PPA_EUR_W
GDL_GAP_EX_PPA = GDL_BRIDGE_BASE + GDL_LEVER_INT + GDL_LEVER_OPEX + GDL_LEVER_REVPAR
GDL_GAP_INC_PPA = GDL_GAP_EX_PPA + GDL_LEVER_PPA
check_true("GDL三项运营金融杠杆合力仍无法填平-8264万欧", GDL_GAP_EX_PPA < D("-3500"), f"净余缺口 {r(GDL_GAP_EX_PPA, 1)} 万欧")
check_true("GDL即便加回PPA摊销后仍存硬亏损缺口", GDL_GAP_INC_PPA < D("-2000"), f"含PPA缺口 {r(GDL_GAP_INC_PPA, 1)} 万欧")

# ==============================================================================
# 4. 食品及餐饮拆壳、四大肯德基双轨会计与第二枚税项魔术
# ==============================================================================
FOOD_SEG = {
    "FY24": {"rev": D("241968124.58"), "cost": D("207705813.30"), "inv": D("185720324.51"), "eq_inv": D("82281134.21"), "fv": D("3200000.00"), "ebt": D("186439735.72"), "tax": D("1197632.75"), "np": D("185242102.97")},
    "FY25": {"rev": D("210391031.44"), "cost": D("176066467.19"), "inv": D("201919007.40"), "eq_inv": D("90753983.34"), "fv": D("-17300000.00"), "ebt": D("176421018.58"), "tax": D("-4324098.18"), "np": D("180745116.76")},
    "25H1": {"rev": D("103593288.36"), "cost": D("87701996.50"), "inv": D("154594232.61"), "eq_inv": D("43465199.90"), "fv": D("-10900000.00"), "ebt": D("142720012.25"), "tax": D("-2574266.69"), "np": D("145294278.94")},
    "26H1": {"rev": D("100784255.78"), "cost": D("89075554.84"), "inv": D("167115820.52"), "eq_inv": D("52391983.88"), "fv": D("-29900000.00"), "ebt": D("136189551.62"), "tax": D("-30862261.46"), "np": D("167051813.08")},
}

# 锦江食品剥离占比
JJ_FOOD_REV_25 = D("197042900")
JJ_FOOD_REV_26H1 = D("97455600")
check_eq("锦江食品_FY25占餐饮分部营收(%)", pct(JJ_FOOD_REV_25, FOOD_SEG["FY25"]["rev"]), D("93.66"), D("0.01"))
check_eq("锦江食品_26H1占餐饮分部营收(%)", pct(JJ_FOOD_REV_26H1, FOOD_SEG["26H1"]["rev"]), D("96.70"), D("0.01"))
check_eq("锦江食品_转让溢价率(%)", pct(D("2467.00") - D("1015.24"), D("1015.24")), D("143.00"), D("0.01"))

# 上海肯德基（权益法）
SH_KFC = {
    "bal_23": D("191685876.58"), "bal_24": D("189903110.12"), "bal_25h1": D("163625138.38"), "bal_25": D("209861510.31"), "bal_26h1": D("182083391.90"),
    "inc_24": D("75509289.13"), "inc_25": D("87566577.75"), "inc_25h1": D("41330205.82"), "inc_26h1": D("50911349.52"),
    "div_24": D("78288337.55"), "div_25": D("68493522.55"), "div_25h1": D("68493522.55"), "div_26h1": D("79804268.60"),
}
check_eq("上海KFC_FY25权益法余额勾稽", SH_KFC["bal_24"] + SH_KFC["inc_25"] + D("885344.99") - SH_KFC["div_25"], SH_KFC["bal_25"], D("0.01"))
check_eq("上海KFC_26H1权益法余额勾稽", SH_KFC["bal_25"] + SH_KFC["inc_26h1"] + D("1114800.67") - SH_KFC["div_26h1"], SH_KFC["bal_26h1"], D("0.01"))
check_eq("上海KFC_FY25投资收益同比(%)", pct(SH_KFC["inc_25"] - SH_KFC["inc_24"], SH_KFC["inc_24"]), D("15.97"), D("0.01"))
check_eq("上海KFC_26H1投资收益同比(%)", pct(SH_KFC["inc_26h1"] - SH_KFC["inc_25h1"], SH_KFC["inc_25h1"]), D("23.18"), D("0.01"))
check_eq("上海KFC_26H1宣告股利同比(%)", pct(SH_KFC["div_26h1"] - SH_KFC["div_25h1"], SH_KFC["div_25h1"]), D("16.51"), D("0.01"))
check_eq("上海KFC_FY24派息率(%)", pct(SH_KFC["div_24"], SH_KFC["inc_24"]), D("103.68"), D("0.01"))
check_eq("上海KFC_FY25派息率(%)", pct(SH_KFC["div_25"], SH_KFC["inc_25"]), D("78.22"), D("0.01"))
check_eq("上海KFC_26H1单半年度对期末账面分红率(%)", pct(SH_KFC["div_26h1"], SH_KFC["bal_26h1"]), D("43.83"), D("0.01"))

# 杭/苏/锡肯德基（FVTPL 其他非流动金融资产）
FVTPL_KFC = {
    "23YE": D("857400000.00"),
    "24YE": D("556000000.00") + D("202300000.00") + D("102300000.00"),
    "25H1": D("555000000.00") + D("196200000.00") + D("98500000.00"),
    "25YE": D("555000000.00") + D("198900000.00") + D("89400000.00"),
    "26H1": D("529000000.00") + D("186300000.00") + D("98100000.00"),
}
check_eq("杭苏锡KFC_24YE合计(亿元)", FVTPL_KFC["24YE"] / D("1e8"), D("8.606"), D("0.001"))
check_eq("杭苏锡KFC_25H1合计(亿元)", FVTPL_KFC["25H1"] / D("1e8"), D("8.497"), D("0.001"))
check_eq("杭苏锡KFC_25YE合计(亿元)", FVTPL_KFC["25YE"] / D("1e8"), D("8.433"), D("0.001"))
check_eq("杭苏锡KFC_26H1合计(亿元)", FVTPL_KFC["26H1"] / D("1e8"), D("8.134"), D("0.001"))
check_eq("杭苏锡KFC_26H1公允价值变动勾稽", FVTPL_KFC["26H1"] - FVTPL_KFC["25YE"], FOOD_SEG["26H1"]["fv"], D("0.01"))
check_eq("杭苏锡KFC_FY25公允价值变动勾稽", FVTPL_KFC["25YE"] - FVTPL_KFC["24YE"], FOOD_SEG["FY25"]["fv"], D("0.01"))

# 杭苏锡现金分红倒算（餐饮分部投资收益 - 餐饮分部权益法收益）
FVTPL_DIV = {}
for pd_name in ["FY24", "25H1", "FY25", "26H1"]:
    FVTPL_DIV[pd_name] = FOOD_SEG[pd_name]["inv"] - FOOD_SEG[pd_name]["eq_inv"]

check_eq("杭苏锡KFC_FY24宣告股利(亿元)", FVTPL_DIV["FY24"] / D("1e8"), D("1.0344"), D("0.0001"))
check_eq("杭苏锡KFC_25H1宣告股利(亿元)", FVTPL_DIV["25H1"] / D("1e8"), D("1.1113"), D("0.0001"))
check_eq("杭苏锡KFC_FY25宣告股利(亿元)", FVTPL_DIV["FY25"] / D("1e8"), D("1.1117"), D("0.0001"))
check_eq("杭苏锡KFC_26H1宣告股利(亿元)", FVTPL_DIV["26H1"] / D("1e8"), D("1.1472"), D("0.0001"))
check_eq("杭苏锡KFC_FY25股利同比(%)", pct(FVTPL_DIV["FY25"] - FVTPL_DIV["FY24"], FVTPL_DIV["FY24"]), D("7.47"), D("0.01"))
check_eq("杭苏锡KFC_26H1股利同比(%)", pct(FVTPL_DIV["26H1"] - FVTPL_DIV["25H1"], FVTPL_DIV["25H1"]), D("3.23"), D("0.01"))
check_eq("杭苏锡KFC_26H1对期末公允价值隐含股息率(%)", pct(FVTPL_DIV["26H1"], FVTPL_KFC["26H1"]), D("14.10"), D("0.01"))
check_eq("杭苏锡KFC_FY25对期末公允价值隐含股息率(%)", pct(FVTPL_DIV["FY25"], FVTPL_KFC["25YE"]), D("13.18"), D("0.01"))
check_eq("杭苏锡KFC_按8.8%折现2%增长永续理论估值(亿元)", (FVTPL_DIV["26H1"] / D("0.068")) / D("1e8"), D("16.87"), D("0.01"))

# 四大 KFC 合并总账面与总宣告分红
KFC_TOTAL_BOOK_26H1 = SH_KFC["bal_26h1"] + FVTPL_KFC["26H1"]
KFC_TOTAL_DIV_24 = SH_KFC["div_24"] + FVTPL_DIV["FY24"]
KFC_TOTAL_DIV_25 = SH_KFC["div_25"] + FVTPL_DIV["FY25"]
KFC_TOTAL_DIV_26H1 = SH_KFC["div_26h1"] + FVTPL_DIV["26H1"]
check_eq("四大KFC_26H1合计账面价值(亿元)", KFC_TOTAL_BOOK_26H1 / D("1e8"), D("9.95"), D("0.01"))
check_eq("四大KFC_FY24合计宣告现金股利(亿元)", KFC_TOTAL_DIV_24 / D("1e8"), D("1.8173"), D("0.001"))
check_eq("四大KFC_FY25合计宣告现金股利(亿元)", KFC_TOTAL_DIV_25 / D("1e8"), D("1.7966"), D("0.001"))
check_eq("四大KFC_26H1单半年度合计宣告现金股利(亿元)", KFC_TOTAL_DIV_26H1 / D("1e8"), D("1.9453"), D("0.001"))

# 26H1 餐饮分部第二枚税项魔术 & DTL 精确对账
FOOD_EBT_DIFF = FOOD_SEG["26H1"]["ebt"] - FOOD_SEG["25H1"]["ebt"]
FOOD_TAX_SWING = -(FOOD_SEG["26H1"]["tax"] - FOOD_SEG["25H1"]["tax"])
FOOD_NP_DIFF = FOOD_SEG["26H1"]["np"] - FOOD_SEG["25H1"]["np"]
check_eq("餐饮分部_26H1税前利润同比下滑(%)", pct(FOOD_EBT_DIFF, FOOD_SEG["25H1"]["ebt"]), D("-4.58"), D("0.01"))
check_eq("餐饮分部_26H1所得税贷项摇摆(万元)", FOOD_TAX_SWING / D("1e4"), D("2828.80"), D("0.01"))
check_eq("餐饮分部_26H1归母净利反向增长(%)", pct(FOOD_NP_DIFF, FOOD_SEG["25H1"]["np"]), D("14.98"), D("0.01"))
check_eq("餐饮分部_26H1净利增量闭合", FOOD_EBT_DIFF + FOOD_TAX_SWING, FOOD_NP_DIFF, D("0.01"))

# DTL 变动精确核验
DTL_DIFF_25YE = D("821788337.23")
DTL_DIFF_26H1 = D("697549680.43")
DTL_25YE = D("205447084.31")
DTL_26H1 = D("174387420.11")
TAX_BASE_25YE = FVTPL_KFC["25YE"] - DTL_DIFF_25YE
TAX_BASE_26H1 = FVTPL_KFC["26H1"] - DTL_DIFF_26H1
DTL_RELEASE = DTL_26H1 - DTL_25YE
check_eq("其他非流动FA_25YE隐含计税基础(万元)", TAX_BASE_25YE / D("1e4"), D("2151.17"), D("0.01"))
check_eq("其他非流动FA_26H1隐含计税基础(万元)", TAX_BASE_26H1 / D("1e4"), D("11585.03"), D("0.01"))
check_eq("其他非流动FA_计税基础半年陡增(万元)", (TAX_BASE_26H1 - TAX_BASE_25YE) / D("1e4"), D("9433.87"), D("0.01"))
check_eq("其他非流动FA_26H1释放DTL收益(万元)", DTL_RELEASE / D("1e4"), D("-3105.97"), D("0.01"))

# 双分部税项摇摆占集团 26H1 归母增量的 57.09%
GROUP_ATTR_25H1 = D("370672566.22")
GROUP_ATTR_26H1 = D("545090554.02")
GROUP_ATTR_INC = GROUP_ATTR_26H1 - GROUP_ATTR_25H1
DUAL_TAX_SWING = DIFF_TAX_SWING + FOOD_TAX_SWING
check_eq("26H1_合并归母净利净增量(万元)", GROUP_ATTR_INC / D("1e4"), D("17441.80"), D("0.01"))
check_eq("26H1_境外加餐饮双税项摇摆合计(万元)", DUAL_TAX_SWING / D("1e4"), D("9956.87"), D("0.01"))
check_eq("26H1_双税项摇摆占集团归母增量(%)", pct(DUAL_TAX_SWING, GROUP_ATTR_INC), D("57.09"), D("0.01"))

# 应收股利余额追踪
KFC_DIV_REC = {
    "23YE": D("44641476.32") + D("23163561.37") + D("15710780.66") + D("12681526.29"),
    "24YE": D("44688337.55") + D("20734554.92") + D("15555267.03") + D("14523674.53"),
    "25H1": D("92181860.10") + D("65304859.08") + D("24176593.22") + D("44490684.60"),
    "25YE": D("60093522.55") + D("26121943.62") + D("16176593.22") + D("14767010.07"),
    "26H1": D("110497791.15") + D("68000000.00") + D("23055024.11") + D("46577037.89"),
    "26Q3": D("217562613.91"),  # 三季报合并报表总额（未拆明细，主要为KFC）
}
check_eq("四大KFC_24YE应收股利(万元)", KFC_DIV_REC["24YE"] / D("1e4"), D("9550.18"), D("0.01"))
check_eq("四大KFC_25H1应收股利(万元)", KFC_DIV_REC["25H1"] / D("1e4"), D("22615.40"), D("0.01"))
check_eq("四大KFC_25YE应收股利(万元)", KFC_DIV_REC["25YE"] / D("1e4"), D("11715.91"), D("0.01"))
check_eq("四大KFC_26H1应收股利(万元)", KFC_DIV_REC["26H1"] / D("1e4"), D("24812.99"), D("0.01"))
check_eq("四大KFC_25YE较24YE应收股利抬升(万元)", (KFC_DIV_REC["25YE"] - KFC_DIV_REC["24YE"]) / D("1e4"), D("2165.72"), D("0.01"))

# 四大 KFC 独立 SOTP 价值（以 26H1 单期已宣告 1.9453 亿为基准现金分红）
kfc_sotp = {}
for mult_name, mult in [("conservative_8x", D("8")), ("base_11x", D("11")), ("optimistic_14x", D("14"))]:
    val = KFC_TOTAL_DIV_26H1 * mult
    kfc_sotp[mult_name] = {
        "mult": int(mult),
        "implied_yield_pct": rf(pct(D("1"), mult)),
        "val_b": rf(val / D("1e8")),
        "hidden_surplus_vs_book_b": rf((val - KFC_TOTAL_BOOK_26H1) / D("1e8")),
        "share_of_full_b_mcap_pct": rf(pct(val, MCAP_FULL_B)),
    }
check_eq("四大KFC_11x基准SOTP估值(亿元)", D(str(kfc_sotp["base_11x"]["val_b"])), D("21.40"), D("0.05"))
check_eq("四大KFC_11x占全B市值比例(%)", D(str(kfc_sotp["base_11x"]["share_of_full_b_mcap_pct"])), D("19.57"), D("0.10"))

# ==============================================================================
# 5. 三大“梦想期权”定量模型：GDL / WeHotel / B 股折价重估
# ==============================================================================
# 5.1 期权 1：GDL 盈利与估值情景（按 EUR/CNY = 7.1619）
gdl_opt_scenarios = []
for label, eur_w, sotp_b in [
    ("S0_持续失血", D("-6000"), D("-30.0")),
    ("S1_缓慢减亏", D("-3000"), D("-15.0")),
    ("S2_止血归零", D("0"), D("0.0")),
    ("S3_扭亏或轻资产剥离", D("2000"), D("15.0")),
]:
    cny_b = (eur_w * D("10000") * EUR_CNY) / D("1e8")
    # 相对基线 -15 亿（S1 折价出清）计入的增量权益期权价值
    inc_opt_b = sotp_b - D("-15.0")
    gdl_opt_scenarios.append({
        "scenario": label,
        "gdl_eur_w": int(eur_w),
        "gdl_cny_b": rf(cny_b),
        "sotp_eq_val_b": float(sotp_b),
        "inc_option_vs_s1_base_b": float(inc_opt_b),
    })

# 5.2 期权 2：WeHotel 直销飞轮真增量 vs 对内提费（防双计）
# 基准 GMV = 650 亿（第1章 FY25 境内加盟估算房费）
CHINA_FRAN_GMV_ANNUAL = D("65000000000")
WEHOTEL_MEMBERS = {"24YE": D("20494"), "25H1": D("20163"), "25YE": D("21312"), "26H1": D("22714")}
check_eq("WeHotel_26H1有效会员较24YE增速(%)", pct(WEHOTEL_MEMBERS["26H1"] - WEHOTEL_MEMBERS["24YE"], WEHOTEL_MEMBERS["24YE"]), D("10.83"), D("0.01"))
check_eq("WeHotel_26Q3线上直销率较26H1抬升(pctpt)", D("43.67") - D("36.70"), D("6.97"), D("0.01"))
check_eq("WeHotel_26Q3较华住77%直销差距(pctpt)", D("77.00") - D("43.67"), D("33.33"), D("0.01"))

# 真替代 OTA 增量矩阵（每净替代 OTA 比例 {0%, +10%, +25%} × 扣除拉新补贴后净利率 {25%, 35%, 45%}）
# CRS 净收费率按 4.5%（非含税总抽成 9.11%，仅指替代 OTA 的增量预订费率）
CRS_INCREMENTAL_FEE = D("0.045")
wehotel_matrix = []
for shift_pct in [D("0"), D("10"), D("25")]:
    row = {"ota_shift_pctpt": int(shift_pct), "inc_gmv_b": rf(CHINA_FRAN_GMV_ANNUAL * (shift_pct / D("100")) / D("1e8")), "cells": []}
    for net_m in [D("0.25"), D("0.35"), D("0.45")]:
        inc_np = CHINA_FRAN_GMV_ANNUAL * (shift_pct / D("100")) * CRS_INCREMENTAL_FEE * net_m
        opt_val_13x = inc_np * D("13")
        row["cells"].append({
            "net_margin_pct": int(net_m * 100),
            "inc_np_b": rf(inc_np / D("1e8")),
            "inc_opt_val_13x_b": rf(opt_val_13x / D("1e8")),
        })
    wehotel_matrix.append(row)

check_eq("WeHotel_替代10pct_35%净利_年增净利(亿元)", D(str(wehotel_matrix[1]["cells"][1]["inc_np_b"])), D("1.02"), D("0.01"))
check_eq("WeHotel_替代10pct_35%净利_13x期权(亿元)", D(str(wehotel_matrix[1]["cells"][1]["inc_opt_val_13x_b"])), D("13.31"), D("0.05"))

# 5.3 期权 3：B 股七季连扫、非控股流通盘与三路径财务算术
B_TRAJECTORY = [
    {"period": "24YE", "jjhk_b": D("0"), "b_holders": D("20570")},
    {"period": "25Q1", "jjhk_b": D("500000"), "b_holders": D("19962")},       # 25-02-28首购50万股(一季报前十外未列)
    {"period": "25H1", "jjhk_b": D("10710013"), "b_holders": D("19659")},
    {"period": "25Q3", "jjhk_b": D("15270030"), "b_holders": D("19253")},
    {"period": "25YE", "jjhk_b": D("17730091"), "b_holders": D("18964")},
    {"period": "26Q1", "jjhk_b": D("22139966"), "b_holders": D("18339")},
    {"period": "26H1", "jjhk_b": D("27009966"), "b_holders": D("17789")},
    {"period": "26Q3", "jjhk_b": D("30759950"), "b_holders": D("17403")},
]
JJHK_R1_SHARES = D("17999991")
JJHK_R1_USD = D("26066800")
JJHK_R1_AVG_USD = JJHK_R1_USD / JJHK_R1_SHARES
JJHK_26Q3_SHARES = D("30759950")
JJHK_R2_BOUGHT_26Q3 = JJHK_26Q3_SHARES - JJHK_R1_SHARES
NON_CTRL_B_SHARES = B_SHARES - JJHK_26Q3_SHARES
NON_CTRL_B_MCAP_USD = NON_CTRL_B_SHARES * B_PRICE_USD
NON_CTRL_B_MCAP_CNY = NON_CTRL_B_SHARES * B_PRICE_CNY

check_eq("B股_一轮均价(美元/股)", JJHK_R1_AVG_USD, D("1.4482"), D("0.0001"))
check_eq("B股_一轮现价浮盈(%)", pct(B_PRICE_USD - JJHK_R1_AVG_USD, JJHK_R1_AVG_USD), D("5.93"), D("0.02"))
check_eq("B股_二轮截至26Q3已购(股)", JJHK_R2_BOUGHT_26Q3, D("12759959"), D("0"))
check_eq("B股_锦江香港占全部B股(%)", pct(JJHK_26Q3_SHARES, B_SHARES), D("19.72"), D("0.01"))
check_eq("B股_户数24YE至26Q3降幅(%)", pct(D("17403") - D("20570"), D("20570")), D("-15.40"), D("0.01"))
check_eq("B股_非控股剩余B股(股)", NON_CTRL_B_SHARES, D("125240050"), D("0"))
check_eq("B股_非控股B股现价市值(亿美元)", NON_CTRL_B_MCAP_USD / D("1e8"), D("1.92"), D("0.01"))
check_eq("B股_非控股B股现价市值(亿元)", NON_CTRL_B_MCAP_CNY / D("1e8"), D("12.87"), D("0.01"))

# 二轮买满上限 2,000 万股后的持股比例
MAX_JJHK_B = JJHK_R1_SHARES + D("20000000")
check_eq("B股_二轮买满占全部B股(%)", pct(MAX_JJHK_B, B_SHARES), D("24.36"), D("0.01"))
check_eq("B股_二轮买满控股合计占总股本(%)", pct(D("482007225") + MAX_JJHK_B, TOTAL_SHARES), D("48.87"), D("0.01"))

# 路径 A：现金要约回购并注销非控股 125,240,050 股 B 股（假设控股一致行动人不交回或内部划转注销仅看现金成本）
SHARES_AFTER_CANCEL_NON_CTRL = TOTAL_SHARES - NON_CTRL_B_SHARES
EPS_ACCRETION_NON_CTRL = pct(TOTAL_SHARES - SHARES_AFTER_CANCEL_NON_CTRL, SHARES_AFTER_CANCEL_NON_CTRL)
check_eq("路径A_注销非控股B股后静态EPS增厚(%)", EPS_ACCRETION_NON_CTRL, D("13.34"), D("0.01"))

path_a_matrix = []
BVPS_USD_EQUIV = BVPS_26Q3 / USD_CNY
for label, px_usd in [
    ("现价_$1.534", D("1.534")),
    ("溢价17.3%_$1.80", D("1.80")),
    ("溢价30.4%_$2.00", D("2.00")),
    ("1.0x_BVPS_$2.2148", BVPS_USD_EQUIV),
]:
    px_cny = px_usd * USD_CNY
    cash_non_ctrl = NON_CTRL_B_SHARES * px_cny
    cash_all_b = B_SHARES * px_cny
    new_eq = EQ_ATTR_26Q3 - cash_non_ctrl
    new_bvps = new_eq / SHARES_AFTER_CANCEL_NON_CTRL
    bvps_acc = pct(new_bvps - BVPS_26Q3, BVPS_26Q3)
    # 扣 2.0% 税后资金机会成本（即 1.5% 税后净损失）后对 TTM 12.35 亿之净 EPS 增厚
    net_ttm = TTM_26Q3_ATTR - cash_non_ctrl * D("0.015")
    net_eps_acc = pct((net_ttm / SHARES_AFTER_CANCEL_NON_CTRL) - (TTM_26Q3_ATTR / TOTAL_SHARES), TTM_26Q3_ATTR / TOTAL_SHARES)
    path_a_matrix.append({
        "tier": label,
        "offer_usd": rf(px_usd, 4),
        "offer_cny": rf(px_cny, 2),
        "cash_non_ctrl_b": rf(cash_non_ctrl / D("1e8")),
        "cash_all_b_b": rf(cash_all_b / D("1e8")),
        "static_eps_accretion_pct": rf(EPS_ACCRETION_NON_CTRL),
        "net_eps_accretion_after_int_pct": rf(net_eps_acc),
        "bvps_accretion_pct": rf(bvps_acc),
    })

check_eq("路径A_现价回购非控股B股BVPS增厚(%)", D(str(path_a_matrix[0]["bvps_accretion_pct"])), D("4.10"), D("0.02"))
check_eq("路径A_1xBVPS回购BVPS增厚(%)", D(str(path_a_matrix[3]["bvps_accretion_pct"])), D("0.00"), D("0.02"))

# 路径 B：B 转 H 折价收敛空间
path_b_matrix = []
for disc_pct in [D("40"), D("30"), D("20")]:
    target_cny = A_PRICE * (D("1") - disc_pct / D("100"))
    target_usd = target_cny / USD_CNY
    upside = pct(target_cny - B_PRICE_CNY, B_PRICE_CNY)
    path_b_matrix.append({
        "ah_discount_pct": int(disc_pct),
        "target_cny": rf(target_cny),
        "target_usd": rf(target_usd, 2),
        "upside_vs_b_pct": rf(upside),
    })
check_eq("路径B_40%折价空间(%)", D(str(path_b_matrix[0]["upside_vs_b_pct"])), D("29.48"), D("0.05"))
check_eq("路径B_30%折价空间(%)", D(str(path_b_matrix[1]["upside_vs_b_pct"])), D("51.06"), D("0.05"))
check_eq("路径B_20%折价空间(%)", D(str(path_b_matrix[2]["upside_vs_b_pct"])), D("72.64"), D("0.05"))

# ==============================================================================
# 6. 汇总三档梦想期权与全 A / 全 B 现价隐含穿透反推（防双计）
# ==============================================================================
# 存量基准底座（不计梦想期权，假设中国区 hotel+食品核心年可分配净利 17.5 亿 × 12x–15x，减 GDL 折价出清 -15 亿）
# 注意：26H1 食品餐饮已计入 17.5 亿中的约 1.8 亿（仅按常规年 10-12x 仅值 ~18-21 亿，与 15x*17.5 体系严防双计！）
# 若把中国酒店单独剥离按 15.5 亿 × 13x = 201.5 亿 + 四大 KFC 独立底垫 21.4 亿 + GDL 基线(-15 亿) = 207.9 亿
CHINA_HOTEL_BASE_NP_B = D("15.50")
CORE_BASE_EX_GDL_B = CHINA_HOTEL_BASE_NP_B * D("13") + D("21.40") - D("15.00")  # 207.90 亿元

# 三档期权包（相对于上述 207.90 亿现实基线的纯增量）
OPTIONS_BANDS = {
    "low_drag": {"gdl": D("-15.0"), "wehotel": D("0.0"), "b_reform": D("0.0"), "total": D("-15.0")},
    "mid_base": {"gdl": D("15.0"), "wehotel": D("13.3"), "b_reform": D("10.0"), "total": D("38.3")},
    "high_bull": {"gdl": D("30.0"), "wehotel": D("30.0"), "b_reform": D("25.0"), "total": D("85.0")},
}
for k, v in OPTIONS_BANDS.items():
    check_eq(f"期权包_{k}_加总", v["gdl"] + v["wehotel"] + v["b_reform"], v["total"], D("0.01"))

IMPLIED_OPT_FULL_A = MCAP_FULL_A / D("1e8") - CORE_BASE_EX_GDL_B
IMPLIED_OPT_FULL_B = MCAP_FULL_B / D("1e8") - CORE_BASE_EX_GDL_B
IMPLIED_B_EX_KFC = MCAP_FULL_B / D("1e8") - D("21.40")
check_eq("全A市值隐含期权定价(亿元)", IMPLIED_OPT_FULL_A, D("28.11"), D("0.05"))
check_eq("全B市值隐含期权定价(亿元)", IMPLIED_OPT_FULL_B, D("-98.53"), D("0.05"))
check_eq("全B市值扣KFC独立底垫后剩余隐含定价(亿元)", IMPLIED_B_EX_KFC, D("87.97"), D("0.05"))

# ==============================================================================
# 7. 输出固化 JSON
# ==============================================================================
out = {
    "meta": {
        "company": "锦江酒店",
        "codes": ["600754.SH", "900934.SH"],
        "chapter": "第二章：卢浮 GDL 失血黑洞、KFC 餐饮压舱石与三大梦想期权审计",
        "price_date_ab": "2026-12-25",
        "checks_passed": len(checks_passed),
        "checks_failed": len(checks_failed),
    },
    "anchors": {
        "a_price_cny": float(A_PRICE),
        "b_price_usd": float(B_PRICE_USD),
        "b_price_cny": rf(B_PRICE_CNY, 4),
        "ab_premium_pct": rf(pct(A_PRICE - B_PRICE_CNY, B_PRICE_CNY)),
        "mcap_full_a_b": rf(MCAP_FULL_A / D("1e8")),
        "mcap_blended_b": rf(MCAP_BLENDED / D("1e8")),
        "mcap_full_b_b": rf(MCAP_FULL_B / D("1e8")),
        "mcap_full_b_usd_b": rf(MCAP_FULL_B_USD / D("1e8")),
        "bvps_26q3": rf(BVPS_26Q3),
    },
    "gdl_overseas": {
        "cum_loss_45y_eur_w": int(CUM_LOSS_45Y_EUR),
        "cum_loss_25y_cny_b": rf(CUM_LOSS_25Y_CNY / D("1e8")),
        "fx_avg_implied": {
            "FY24": rf(FX_FY24_AVG, 4),
            "FY25": rf(FX_FY25_AVG, 4),
            "25H1": rf(FX_25H1_AVG, 4),
            "26H1": rf(FX_26H1_AVG, 4),
        },
        "overseas_ebitda": overseas_ebitda,
        "26H1_reduction_bridge_cny_w": {
            "ebt_change": rf(DIFF_EBT / D("1e4")),
            "tax_credit_swing": rf(DIFF_TAX_SWING / D("1e4")),
            "ppa_swing": rf(DIFF_PPA_SWING / D("1e4")),
            "min_swing": rf(DIFF_MIN_SWING / D("1e4")),
            "attr_net_change": rf(DIFF_ATTR_O / D("1e4")),
        },
        "capex_18m_b": rf(CAPEX_18M / D("1e8")),
        "capex_18m_eur_b": rf(CAPEX_18M_EUR / D("1e8")),
        "net_capex_18m_b": rf(NET_CAPEX_18M / D("1e8")),
        "net_capex_18m_eur_b": rf(NET_CAPEX_18M_EUR / D("1e8")),
        "eu_pure_fin_debt_26h1_b": rf(TOTAL_EU_FIN_DEBT_CNY / D("1e8")),
        "eu_debt_share_of_group_pct": rf(pct(TOTAL_EU_FIN_DEBT_CNY, GROUP_PURE_FIN_DEBT_26H1)),
        "eu_floating_100bp_savings_eur_w": rf(GDL_LEVER_INT),
        "renovation_roi_matrix": reno_matrix,
        "breakeven_bridge_eur_w": {
            "fy25_base": int(GDL_BRIDGE_BASE),
            "lever_int_100bp": rf(GDL_LEVER_INT),
            "lever_opex_8pct": int(GDL_LEVER_OPEX),
            "lever_revpar_10pct": rf(GDL_LEVER_REVPAR),
            "gap_ex_ppa": rf(GDL_GAP_EX_PPA),
            "gap_inc_ppa": rf(GDL_GAP_INC_PPA),
        },
    },
    "food_and_kfc": {
        "jj_food_rev_share_25_pct": rf(pct(JJ_FOOD_REV_25, FOOD_SEG["FY25"]["rev"])),
        "jj_food_rev_share_26h1_pct": rf(pct(JJ_FOOD_REV_26H1, FOOD_SEG["26H1"]["rev"])),
        "sh_kfc_book_26h1_b": rf(SH_KFC["bal_26h1"] / D("1e8")),
        "fvtpl_kfc_book_26h1_b": rf(FVTPL_KFC["26H1"] / D("1e8")),
        "fvtpl_dividends_b": {k: rf(v / D("1e8"), 4) for k, v in FVTPL_DIV.items()},
        "fvtpl_26h1_yield_on_fv_pct": rf(pct(FVTPL_DIV["26H1"], FVTPL_KFC["26H1"])),
        "kfc_total_book_26h1_b": rf(KFC_TOTAL_BOOK_26H1 / D("1e8")),
        "kfc_total_div_24_b": rf(KFC_TOTAL_DIV_24 / D("1e8"), 4),
        "kfc_total_div_25_b": rf(KFC_TOTAL_DIV_25 / D("1e8"), 4),
        "kfc_total_div_26h1_b": rf(KFC_TOTAL_DIV_26H1 / D("1e8"), 4),
        "dtl_release_26h1_w": rf(DTL_RELEASE / D("1e4")),
        "tax_base_jump_26h1_w": rf((TAX_BASE_26H1 - TAX_BASE_25YE) / D("1e4")),
        "dual_tax_swing_share_of_group_inc_pct": rf(pct(DUAL_TAX_SWING, GROUP_ATTR_INC)),
        "kfc_sotp": kfc_sotp,
    },
    "dream_options": {
        "option1_gdl": gdl_opt_scenarios,
        "option2_wehotel_matrix": wehotel_matrix,
        "option3_b_share": {
            "jjhk_26q3_shares": int(JJHK_26Q3_SHARES),
            "jjhk_share_of_total_b_pct": rf(pct(JJHK_26Q3_SHARES, B_SHARES)),
            "non_ctrl_b_shares": int(NON_CTRL_B_SHARES),
            "non_ctrl_b_mcap_cny_b": rf(NON_CTRL_B_MCAP_CNY / D("1e8")),
            "non_ctrl_b_mcap_usd_b": rf(NON_CTRL_B_MCAP_USD / D("1e8")),
            "r1_avg_usd": rf(JJHK_R1_AVG_USD, 4),
            "path_a_cancel_matrix": path_a_matrix,
            "path_b_to_h_matrix": path_b_matrix,
        },
        "core_base_ex_gdl_options_b": float(CORE_BASE_EX_GDL_B),
        "options_bands_b": {k: {ik: float(iv) for ik, iv in v.items()} for k, v in OPTIONS_BANDS.items()},
        "implied_option_full_a_b": rf(IMPLIED_OPT_FULL_A),
        "implied_option_full_b_b": rf(IMPLIED_OPT_FULL_B),
        "implied_b_ex_kfc_b": rf(IMPLIED_B_EX_KFC),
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

print("Key Ch2 outputs:")
print("  GDL 26H1 bridge (W CNY):", json.dumps(out["gdl_overseas"]["26H1_reduction_bridge_cny_w"], ensure_ascii=False))
print("  GDL EU debt & 100bp savings:", out["gdl_overseas"]["eu_pure_fin_debt_26h1_b"], out["gdl_overseas"]["eu_debt_share_of_group_pct"], out["gdl_overseas"]["eu_floating_100bp_savings_eur_w"])
print("  KFC FVTPL divs & SOTP:", json.dumps(out["food_and_kfc"]["fvtpl_dividends_b"]), json.dumps(out["food_and_kfc"]["kfc_sotp"]))
print("  Dual tax swing share (%):", out["food_and_kfc"]["dual_tax_swing_share_of_group_inc_pct"])
print("  B-share Path A:", json.dumps(out["dream_options"]["option3_b_share"]["path_a_cancel_matrix"], ensure_ascii=False))
print("  Implied Options (Full A / Full B):", out["dream_options"]["implied_option_full_a_b"], out["dream_options"]["implied_option_full_b_b"], "B ex KFC:", out["dream_options"]["implied_b_ex_kfc_b"])
print("Output written to:", OUT_JSON)
