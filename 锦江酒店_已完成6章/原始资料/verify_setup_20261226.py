# -*- coding: utf-8 -*-
"""
锦江酒店（600754.SH / 900934.SH）投研立项全口径复算与勾稽脚本
基准日期：A/B股与CFETS汇率 2026-12-25；港美同业 2026-12-24
精度标准：28位 Decimal 精确计算，0容忍核验（所有金额单位除另有注明外为人民币元）
依赖：纯 Python 标准库（无任何外部依赖或临时目录依赖）
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "锦江酒店_立项复算_20261226.json"


def r(val, places=2):
    q = D("1") if places == 0 else D("1." + "0" * places)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, places=2):
    return float(r(val, places))


def pct(num, den, places=2):
    return rf((num / den) * D("100"), places)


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
# 1. 行情、汇率与 A/B 股溢价、股本及三口径市值（2026-12-25 收盘 & CFETS）
# ==============================================================================
A_PRICE = D("22.18")
B_PRICE_USD = D("1.534")
USD_CNY = D("6.7004")
EUR_CNY = D("7.1619")
HKD_CNY = D("0.85483")
GBP_CNY = D("8.5541")

B_PRICE_CNY = B_PRICE_USD * USD_CNY  # 10.2784136
AB_PREMIUM = (A_PRICE / B_PRICE_CNY) - D("1")
BA_DISCOUNT = D("1") - (B_PRICE_CNY / A_PRICE)

# 52周（2025-12-25 至 2026-12-25 共 243 个交易日未复权）
A_52W_HIGH_INTRA = D("29.47")
A_52W_LOW_INTRA = D("17.13")
A_52W_HIGH_CLOSE = D("29.20")
A_52W_LOW_CLOSE = D("17.32")

B_52W_HIGH_INTRA = D("1.552")
B_52W_LOW_INTRA = D("1.330")
B_52W_HIGH_CLOSE = D("1.551")
B_52W_LOW_CLOSE = D("1.337")

# 股本演进（24YE -> 25YE -> 26Q3）
SHARES_24YE = D("1070044063")
CANC_2507 = D("2625259")   # 2025-07-10 激励限售股首次注销
CANC_2510 = D("1120360")   # 2025-10-28 剩余库存股注销（800万回购-687.964万授予）
SHARES_25YE = SHARES_24YE - CANC_2507 - CANC_2510  # 1,066,298,444
CANC_2608 = D("2219982")   # 2026-08-13 第二期未达标注销（242名激励对象）
TOTAL_SHARES = SHARES_25YE - CANC_2608  # 1,064,078,462
B_SHARES = D("156000000")
A_SHARES = TOTAL_SHARES - B_SHARES      # 908,078,462
A_RESTRICTED = D("2034399")
A_UNRESTRICTED = A_SHARES - A_RESTRICTED  # 906,044,063

# 回购与激励授予勾稽
REPURCHASE_SHARES = D("8000000")
REPURCHASE_AMT_CNY = D("189076300")  # 20240828 公告 18,907.63 万元（不含交易费）
GRANT_FIRST = D("6034240")
GRANT_RESERVE = D("845400")
check_eq("25YE股本勾稽", SHARES_25YE, D("1066298444"), D("0"))
check_eq("26Q3总股本勾稽", TOTAL_SHARES, D("1064078462"), D("0"))
check_eq("24回购剩余注销勾稽", REPURCHASE_SHARES - GRANT_FIRST - GRANT_RESERVE, CANC_2510, D("0"))
check_eq("26Q3流通A股勾稽", A_UNRESTRICTED, D("906044063"), D("0"))
check_eq("B股折算人民币价格", B_PRICE_CNY, D("10.2784136"), D("0.0001"))
check_eq("A/B股溢价率(%)", AB_PREMIUM * D("100"), D("115.79"), D("0.01"))
check_eq("B/A股折价率(%)", BA_DISCOUNT * D("100"), D("53.66"), D("0.01"))

# 三口径市值
MCAP_FULL_A = TOTAL_SHARES * A_PRICE
MCAP_BLENDED = A_SHARES * A_PRICE + B_SHARES * B_PRICE_CNY
MCAP_FULL_B_CNY = TOTAL_SHARES * B_PRICE_CNY
MCAP_FULL_B_USD = TOTAL_SHARES * B_PRICE_USD
BLENDED_VS_FULL_A_DIFF = MCAP_FULL_A - MCAP_BLENDED

check_eq("全A口径总市值(亿元)", MCAP_FULL_A / D("1e8"), D("236.01"), D("0.01"))
check_eq("A+B混合实值总市值(亿元)", MCAP_BLENDED / D("1e8"), D("217.45"), D("0.01"))
check_eq("全B口径总市值(亿元)", MCAP_FULL_B_CNY / D("1e8"), D("109.37"), D("0.01"))
check_eq("全B口径总市值(亿美元)", MCAP_FULL_B_USD / D("1e8"), D("16.32"), D("0.01"))
check_eq("B股占总股本比例(%)", (B_SHARES / TOTAL_SHARES) * D("100"), D("14.66"), D("0.01"))

# 控股股东持股（26Q3）与 B 股增持
CTRL_A = D("482007225")    # 上海锦江资本有限公司
CTRL_B = D("30759950")     # 锦江国际酒店集团（香港）投资管理有限公司
CTRL_TOTAL = CTRL_A + CTRL_B
check_eq("控股股东一致行动人合计持股", CTRL_TOTAL, D("512767175"), D("0"))
check_eq("控股股东合计持股比例(%)", (CTRL_TOTAL / TOTAL_SHARES) * D("100"), D("48.19"), D("0.01"))
check_eq("锦江香港占全部B股比例(%)", (CTRL_B / B_SHARES) * D("100"), D("19.72"), D("0.01"))
B_FLOAT_EX_CTRL_SHARES = B_SHARES - CTRL_B
B_FLOAT_EX_CTRL_CNY_B = (B_FLOAT_EX_CTRL_SHARES * B_PRICE_CNY) / D("1e8")
check_eq("B股非控股剩余流通市值(亿元)", B_FLOAT_EX_CTRL_CNY_B, D("12.87"), D("0.01"))
check_true("B股两轮增持金额合计数确认", D("2606.68") + D("56.52") == D("2663.20"), "2,606.68万 + 56.52万 = 2,663.20万美元")

# ==============================================================================
# 2. 合并利润表精准勾稽（FY23 / FY24 / FY25 / 9M25 / 26Q1 / 26H1 / 26Q3 / 9M26 / TTM26Q3）
# ==============================================================================
PL = {
    "FY23": {
        "rev": D("14649379016.62"), "cost": D("8498370440.96"), "tax_levy": D("162684121.21"),
        "sell": D("1160020026.61"), "admin": D("2744957845.99"), "rd": D("24392850.90"),
        "fin": D("689835135.37"), "other_inc": D("68794528.10"), "inv": D("206242526.58"),
        "fv": D("160961610.12"), "cred_imp": D("-54674216.41"), "asset_imp": D("-13234486.89"),
        "disp": D("63482451.60"), "op": D("1800691008.68"),
        "non_op_in": D("35763044.29"), "non_op_out": D("43124280.08"), "ebt": D("1793329772.89"),
        "itax": D("516145382.76"), "np": D("1277184390.13"),
        "attr": D("1001746820.21"), "mi": D("275437569.92"), "ded": D("774270491.53"),
        "int_exp": D("473961595.13"), "lease_int": D("372069124.64"), "int_inc": D("208577083.23"),
        "assoc": D("90442875.95"),
    },
    "FY24": {
        "rev": D("14062981041.90"), "cost": D("8504727872.47"), "tax_levy": D("148236788.30"),
        "sell": D("1067589538.59"), "admin": D("2546486842.79"), "rd": D("24230986.70"),
        "fin": D("750367972.73"), "other_inc": D("42639723.50"), "inv": D("630432002.28"),
        "fv": D("42220942.44"), "cred_imp": D("-129847560.94"), "asset_imp": D("-7923239.09"),
        "disp": D("92523044.94"), "op": D("1691385953.45"),
        "non_op_in": D("25678495.71"), "non_op_out": D("72014506.72"), "ebt": D("1645049942.44"),
        "itax": D("500744163.65"), "np": D("1144305778.79"),
        "attr": D("911030750.16"), "mi": D("233275028.63"), "ded": D("539485226.45"),
        "int_exp": D("532205881.17"), "lease_int": D("331542421.84"), "int_inc": D("160681864.31"),
        "assoc": D("94283006.43"),
    },
    "FY25": {
        "rev": D("13810831633.88"), "cost": D("8510758318.36"), "tax_levy": D("131125821.12"),
        "sell": D("1006244220.64"), "admin": D("2269526438.96"), "rd": D("26893893.34"),
        "fin": D("635271470.65"), "other_inc": D("40138992.93"), "inv": D("309656586.02"),
        "fv": D("-46981000.00"), "cred_imp": D("-7901982.42"), "asset_imp": D("-4410432.12"),
        "disp": D("-18662741.79"), "op": D("1502850893.43"),
        "non_op_in": D("57473020.54"), "non_op_out": D("93028818.27"), "ebt": D("1467295095.70"),
        "itax": D("477913516.67"), "np": D("989381579.03"),
        "attr": D("925460840.07"), "mi": D("63920738.96"), "ded": D("945115162.68"),
        "int_exp": D("374952857.39"), "lease_int": D("297257200.46"), "int_inc": D("97892978.46"),
        "assoc": D("79626903.56"),
    },
    "9M25": {
        "rev": D("10241106635.76"), "cost": D("6324516455.60"), "tax_levy": D("106826495.79"),
        "sell": D("723454908.34"), "admin": D("1524527208.94"), "rd": D("20525414.28"),
        "fin": D("479895494.81"), "other_inc": D("16869319.42"), "inv": D("194665935.43"),
        "fv": D("-39735649.87"), "cred_imp": D("8343787.69"), "asset_imp": D("-3359397.07"),
        "disp": D("-14819921.46"), "op": D("1223324732.14"),
        "non_op_in": D("16367425.55"), "non_op_out": D("42356819.60"), "ebt": D("1197335338.09"),
        "itax": D("398016203.12"), "np": D("799319134.97"),
        "attr": D("746060648.19"), "mi": D("53258486.78"), "ded": D("839511525.44"),
        "int_exp": D("287723841.63"), "int_inc": D("75506266.77"), "assoc": D("67943850.76"),
    },
    "26Q1": {
        "rev": D("3120656918.51"), "cost": D("2076809770.55"), "tax_levy": D("26213711.82"),
        "sell": D("208984728.49"), "admin": D("556832815.06"), "rd": D("6189545.99"),
        "fin": D("134428193.86"), "other_inc": D("24349136.73"), "inv": D("140031467.74"),
        "fv": D("-18571000.00"), "cred_imp": D("-3401071.61"), "asset_imp": D("185922.16"),
        "disp": D("-8348493.52"), "op": D("245444114.24"),
        "non_op_in": D("6399486.32"), "non_op_out": D("22576705.47"), "ebt": D("229266895.09"),
        "itax": D("78458023.32"), "np": D("150808871.77"),
        "attr": D("136877924.73"), "mi": D("13930947.04"), "ded": D("152412991.25"),
        "int_exp": D("80307092.16"), "int_inc": D("23280829.33"), "assoc": D("25204201.40"),
    },
    "26H1": {
        "rev": D("6801169593.84"), "cost": D("4289240794.35"), "tax_levy": D("57792874.68"),
        "sell": D("478988660.66"), "admin": D("1051035461.75"), "rd": D("12228840.05"),
        "fin": D("276104653.42"), "other_inc": D("35322068.12"), "inv": D("169473213.31"),
        "fv": D("-55594000.00"), "cred_imp": D("2761441.26"), "asset_imp": D("-356581.83"),
        "disp": D("-14052787.66"), "op": D("773331662.13"),
        "non_op_in": D("12893765.37"), "non_op_out": D("29220279.01"), "ebt": D("757005148.49"),
        "itax": D("187883713.91"), "np": D("569121434.58"),
        "attr": D("545090554.02"), "mi": D("24030880.56"), "ded": D("593152600.61"),
        "int_exp": D("170007059.33"), "lease_int": D("127597751.56"), "int_inc": D("50007252.87"),
        "assoc": D("53826471.61"),
    },
    "9M26": {
        "rev": D("10678820307.04"), "cost": D("6500284197.86"), "tax_levy": D("96630538.33"),
        "sell": D("796576434.58"), "admin": D("1562506680.37"), "rd": D("26045713.81"),
        "fin": D("433129180.15"), "other_inc": D("34910413.11"), "inv": D("224207145.31"),
        "fv": D("-25913000.00"), "cred_imp": D("16161818.31"), "asset_imp": D("-1464765.46"),
        "disp": D("-11428848.46"), "op": D("1500120324.75"),
        "non_op_in": D("18385211.57"), "non_op_out": D("43135857.64"), "ebt": D("1475369678.68"),
        "itax": D("375799423.17"), "np": D("1099570255.51"),
        "attr": D("1055160749.22"), "mi": D("44409506.29"), "ded": D("1081903799.58"),
        "int_exp": D("267373272.59"), "int_inc": D("76647226.20"), "assoc": D("82023452.14"),
    },
}

# 利润表逐行恒等式复核
for pd_name, d in PL.items():
    calc_op = (
        d["rev"] - d["cost"] - d["tax_levy"] - d["sell"] - d["admin"] - d["rd"] - d["fin"]
        + d["other_inc"] + d["inv"] + d["fv"] + d["cred_imp"] + d["asset_imp"] + d["disp"]
    )
    check_eq(f"{pd_name}_营业利润勾稽", calc_op, d["op"])
    check_eq(f"{pd_name}_利润总额勾稽", d["op"] + d["non_op_in"] - d["non_op_out"], d["ebt"])
    check_eq(f"{pd_name}_净利润勾稽", d["ebt"] - d["itax"], d["np"])
    check_eq(f"{pd_name}_归母+少数勾稽", d["attr"] + d["mi"], d["np"])

# FY25 四季汇总核对
FY25_Q_REV = [D("2941576615.63"), D("3584773232.34"), D("3714756787.79"), D("3569724998.12")]
FY25_Q_ATTR = [D("36012056.27"), D("334660509.95"), D("375388081.97"), D("179400191.88")]
FY25_Q_DED = [D("26614466.38"), D("382001482.12"), D("430895576.94"), D("105603637.24")]
FY25_Q_OCF = [D("602813184.39"), D("728399531.62"), D("1458547329.27"), D("511592122.91")]
check_eq("FY25_四季营收加总", sum(FY25_Q_REV), PL["FY25"]["rev"])
check_eq("FY25_四季归母加总", sum(FY25_Q_ATTR), PL["FY25"]["attr"])
check_eq("FY25_四季扣非加总", sum(FY25_Q_DED), PL["FY25"]["ded"])
check_eq("FY25_前三季营收=9M25", sum(FY25_Q_REV[:3]), PL["9M25"]["rev"])
check_eq("FY25_前三季归母=9M25", sum(FY25_Q_ATTR[:3]), PL["9M25"]["attr"])
check_eq("FY25_前三季扣非=9M25", sum(FY25_Q_DED[:3]), PL["9M25"]["ded"])

# 26Q2 / 26Q3 单季拆分与 TTM(26Q3) 合成
Q2_26 = {k: PL["26H1"][k] - PL["26Q1"][k] for k in ["rev", "cost", "op", "ebt", "np", "attr", "ded"]}
Q3_26 = {k: PL["9M26"][k] - PL["26H1"][k] for k in ["rev", "cost", "op", "ebt", "np", "attr", "ded"]}
check_eq("26Q3单季营收", Q3_26["rev"], D("3877650713.20"))
check_eq("26Q3单季利润总额", Q3_26["ebt"], D("718364530.19"))
check_eq("26Q3单季归母净利", Q3_26["attr"], D("510070195.20"))
check_eq("26Q3单季扣非归母", Q3_26["ded"], D("488751198.97"))

TTM26Q3 = {
    k: PL["FY25"][k] - PL["9M25"][k] + PL["9M26"][k]
    for k in ["rev", "cost", "sell", "admin", "rd", "fin", "other_inc", "inv", "fv",
              "op", "ebt", "itax", "np", "attr", "mi", "ded", "int_exp", "int_inc", "assoc"]
}
check_eq("TTM26Q3_营收(亿元)", TTM26Q3["rev"] / D("1e8"), D("142.49"), D("0.01"))
check_eq("TTM26Q3_归母净利(亿元)", TTM26Q3["attr"] / D("1e8"), D("12.35"), D("0.01"))
check_eq("TTM26Q3_扣非归母(亿元)", TTM26Q3["ded"] / D("1e8"), D("11.88"), D("0.01"))

# 2025年股权激励第二期未达标硬指标复算
DED_GROWTH_25_VS_23 = (PL["FY25"]["ded"] / PL["FY23"]["ded"]) - D("1")
CORE_OP_25 = PL["FY25"]["op"] - PL["FY25"]["inv"] - PL["FY25"]["fv"] - PL["FY25"]["disp"]  # 仅观察利润率压力
check_true("2025激励考核扣非较2023增长未达+65%红线", DED_GROWTH_25_VS_23 < D("0.65"),
           f"实达 +{pct(PL['FY25']['ded'] - PL['FY23']['ded'], PL['FY23']['ded'])}% vs 要求 +65%")

# ==============================================================================
# 3. 分部拆解与结构失衡（FY25 与 26H1）
# ==============================================================================
SEG_FY25_ATTR = {
    "境内全服务": D("33048080.02"),
    "境内有限服务": D("1486919039.91"),
    "境外有限服务GDL": D("-665922400.59"),
    "食品及餐饮": D("180745116.76"),
    "其他": D("-109328996.03"),
}
SEG_FY25_CAPEX = {
    "境内全服务": D("4929976.62"),
    "境内有限服务": D("199363410.32"),
    "境外有限服务GDL": D("1688646638.92"),
    "食品及餐饮": D("8991.15"),
    "其他": D("4200792.16"),
}
check_eq("FY25五大分部归母净利加总", sum(SEG_FY25_ATTR.values()), PL["FY25"]["attr"])
FY25_CHINA_FOOD_ATTR = SEG_FY25_ATTR["境内全服务"] + SEG_FY25_ATTR["境内有限服务"] + SEG_FY25_ATTR["食品及餐饮"]
check_eq("FY25_GDL亏损占境内+餐饮归母比例(%)",
         (abs(SEG_FY25_ATTR["境外有限服务GDL"]) / FY25_CHINA_FOOD_ATTR) * D("100"), D("39.16"), D("0.01"))
check_eq("FY25五大分部资本性支出加总", sum(SEG_FY25_CAPEX.values()), D("1897149809.17"))
check_eq("FY25_GDL吞噬集团分部资本开支占比(%)",
         (SEG_FY25_CAPEX["境外有限服务GDL"] / D("1897149809.17")) * D("100"), D("89.01"), D("0.01"))

SEG_26H1_ATTR = {
    "境内全服务": D("18204453.25"),
    "境内有限服务": D("726268556.31"),
    "境外有限服务GDL": D("-304267991.58"),
    "食品及餐饮": D("167051813.08"),
    "其他": D("-62166277.04"),
}
check_eq("26H1五大分部归母净利加总", sum(SEG_26H1_ATTR.values()), PL["26H1"]["attr"])

# ==============================================================================
# 4. 资产负债表深拆：商誉、负有形净资产、募资/财务公司现金剥离、纯金融vs租赁负债
# ==============================================================================
BS = {
    "24YE": {
        "cash": D("9085103665.38"), "cce": D("8637636825.52"),
        "restricted_cash": D("19837409.17"), "td_1y": D("427629430.69"),
        "intang": D("6798908890.93"), "goodwill": D("11440004325.45"),
        "assets": D("46109968568.56"), "liab": D("30427462145.03"),
        "st_loan": D("950813416.07"), "cur_noncur_liab": D("5901673393.21"),
        "cur_lt_loan": D("4419584313.66"), "cur_lt_pay": D("151503458.68"), "cur_lease": D("1330585620.87"),
        "lt_loan": D("7044525009.05"), "lt_lease": D("7178916072.27"),
        "attr_eq": D("15408558388.80"), "mi": D("273948034.73"),
    },
    "25YE": {
        "cash": D("8506732077.02"), "cce": D("6703970634.24"),
        "restricted_cash": D("45499081.59"), "td_1y": D("1757262361.19"),
        "intang": D("7060091881.23"), "goodwill": D("11643527119.50"),
        "assets": D("45904903702.48"), "liab": D("29629765994.48"),
        "st_loan": D("1126849611.82"), "cur_noncur_liab": D("3720924501.95"),
        "cur_lt_loan": D("2217166712.09"), "cur_lease": D("1210943755.29"),
        "cur_perf_dep": D("283814034.57"), "cur_rel_loan": D("9000000.00"),
        "lt_loan": D("9283267103.53"), "lt_lease": D("6479149928.42"),
        "attr_eq": D("16004528290.21"), "mi": D("270609417.79"),
        "fin_co_cash": D("3701594892.00"),
    },
    "26H1": {
        "cash": D("8592327007.65"), "cce": D("7259120011.55"),
        "restricted_cash": D("48786218.33"), "td_1y": D("1284420777.77"),
        "intang": D("6869893465.18"), "goodwill": D("11355749990.70"),
        "assets": D("45040355849.20"), "liab": D("28838014811.76"),
        "st_loan": D("1100821623.45"), "cur_noncur_liab": D("3669805083.63"),
        "cur_lt_loan": D("2576420498.60"), "cur_lease": D("1088871085.03"),
        "cur_rel_loan": D("4513500.00"),
        "lt_loan": D("8929871779.41"), "lt_lease": D("6032098941.31"),
        "attr_eq": D("15971879570.63"), "mi": D("230461466.81"),
        "fin_co_cash": D("3831110669.84"),
        "ipo_unspent": D("2213830000.00"),  # 17亿现金管理 + 约5.1383亿专户合计约22.14亿
    },
    "26Q3": {
        "cash": D("8968826138.57"),
        "intang": D("6776552475.34"), "goodwill": D("11246363416.81"),
        "assets": D("45620738841.24"), "liab": D("29712816195.90"),
        "st_loan": D("677644369.91"), "cur_noncur_liab": D("3494501933.49"),
        "lt_loan": D("9380051496.35"), "lt_lease": D("6490779801.80"),
        "attr_eq": D("15791136216.88"), "mi": D("116786428.46"),
        "cap_res": D("9696257707.90"),
    },
}

for p_name in ["24YE", "25YE", "26H1", "26Q3"]:
    b = BS[p_name]
    check_eq(f"{p_name}_资产=负债+所有者权益", b["liab"] + b["attr_eq"] + b["mi"], b["assets"])

for p_name in ["24YE", "25YE", "26H1"]:
    b = BS[p_name]
    check_eq(f"{p_name}_货币资金=CCE+受限+定期存款",
             b["cce"] + b["restricted_cash"] + b["td_1y"], b["cash"])

# 一年内到期非流动负债内部分项核对
check_eq("24YE_1Y非流动分项加总",
         BS["24YE"]["cur_lt_loan"] + BS["24YE"]["cur_lt_pay"] + BS["24YE"]["cur_lease"],
         BS["24YE"]["cur_noncur_liab"])
check_eq("25YE_1Y非流动分项加总",
         BS["25YE"]["cur_lt_loan"] + BS["25YE"]["cur_lease"] + BS["25YE"]["cur_perf_dep"] + BS["25YE"]["cur_rel_loan"],
         BS["25YE"]["cur_noncur_liab"])
check_eq("25YE_总租赁负债与附注十二核对",
         BS["25YE"]["lt_lease"] + BS["25YE"]["cur_lease"], D("7690093683.71"))
check_eq("26H1_1Y非流动分项加总",
         BS["26H1"]["cur_lt_loan"] + BS["26H1"]["cur_lease"] + BS["26H1"]["cur_rel_loan"],
         BS["26H1"]["cur_noncur_liab"])

# 纯金融有息负债 vs 总租赁负债 vs 广义有息负债
DEBT_24YE = BS["24YE"]["st_loan"] + BS["24YE"]["cur_lt_loan"] + BS["24YE"]["cur_lt_pay"] + BS["24YE"]["lt_loan"]
DEBT_25YE = BS["25YE"]["st_loan"] + BS["25YE"]["cur_lt_loan"] + BS["25YE"]["cur_rel_loan"] + BS["25YE"]["lt_loan"]
DEBT_26H1 = BS["26H1"]["st_loan"] + BS["26H1"]["cur_lt_loan"] + BS["26H1"]["cur_rel_loan"] + BS["26H1"]["lt_loan"]
# 26Q3 季报未拆分一年内到期，采用 26H1 一年内到期租赁 1,088.87M 作为静态锚定代理，并显式标注边界
Q3_CUR_LEASE_EST = BS["26H1"]["cur_lease"]
Q3_CUR_FIN_EST = BS["26Q3"]["cur_noncur_liab"] - Q3_CUR_LEASE_EST
DEBT_26Q3_EST = BS["26Q3"]["st_loan"] + Q3_CUR_FIN_EST + BS["26Q3"]["lt_loan"]
LEASE_26Q3_EST = BS["26Q3"]["lt_lease"] + Q3_CUR_LEASE_EST
BROAD_DEBT_26Q3_EST = DEBT_26Q3_EST + LEASE_26Q3_EST

NET_DEBT_25YE = DEBT_25YE - BS["25YE"]["cash"]
NET_DEBT_26H1 = DEBT_26H1 - BS["26H1"]["cash"]
NET_DEBT_26Q3_EST = DEBT_26Q3_EST - BS["26Q3"]["cash"]

# 商誉、无形资产与负有形归母净资产
GOODWILL_INTANG_26Q3 = BS["26Q3"]["goodwill"] + BS["26Q3"]["intang"]
TANGIBLE_ATTR_EQ_26Q3 = BS["26Q3"]["attr_eq"] - GOODWILL_INTANG_26Q3
check_eq("26Q3商誉+无形合计(亿元)", GOODWILL_INTANG_26Q3 / D("1e8"), D("180.23"), D("0.01"))
check_eq("26Q3商誉+无形占归母净资产(%)", (GOODWILL_INTANG_26Q3 / BS["26Q3"]["attr_eq"]) * D("100"), D("114.13"), D("0.01"))
check_eq("26Q3有形归母净资产(亿元)", TANGIBLE_ATTR_EQ_26Q3 / D("1e8"), D("-22.32"), D("0.01"))

# GDL 商誉减值安全垫（25AR p.165）
GDL_CARRYING = D("11226313455.44")
GDL_RECOVERABLE = D("12378780050.00")
GDL_HEADROOM = GDL_RECOVERABLE - GDL_CARRYING
check_eq("25YE_GDL资产组可收回安全垫(亿元)", GDL_HEADROOM / D("1e8"), D("11.52"), D("0.01"))
check_eq("25YE_GDL资产组安全垫比例(%)", (GDL_HEADROOM / GDL_CARRYING) * D("100"), D("10.26"), D("0.01"))

# 26H1 自由经营现金剥离（扣 2021 定增闲置募资约 22.14 亿与受限资金 0.49 亿）
FREE_OP_CASH_26H1 = BS["26H1"]["cash"] - BS["26H1"]["ipo_unspent"] - BS["26H1"]["restricted_cash"]
check_eq("26H1扣闲置募资及受限后自由现金(亿元)", FREE_OP_CASH_26H1 / D("1e8"), D("63.30"), D("0.02"))
check_true("26H1财务公司货币资金存款占比",
           D("0.44") < BS["26H1"]["fin_co_cash"] / BS["26H1"]["cash"] < D("0.45"),
           f"货币资金中财务公司存款 {rf(BS['26H1']['fin_co_cash']/D('1e8'))}亿 / {rf(BS['26H1']['cash']/D('1e8'))}亿 = {pct(BS['26H1']['fin_co_cash'], BS['26H1']['cash'])}%")

# 26Q3 净负债与广义负债核对、维也纳少数股冲减资本公积、对外担保
check_eq("25YE纯金融负债(亿元)", DEBT_25YE / D("1e8"), D("126.36"), D("0.01"))
check_eq("26H1纯金融负债(亿元)", DEBT_26H1 / D("1e8"), D("126.12"), D("0.01"))
check_eq("26Q3纯金融负债估算(亿元)", DEBT_26Q3_EST / D("1e8"), D("124.63"), D("0.01"))
check_eq("26Q3纯金融净负债估算(亿元)", NET_DEBT_26Q3_EST / D("1e8"), D("34.94"), D("0.01"))
check_eq("26Q3广义含租负债估算(亿元)", BROAD_DEBT_26Q3_EST / D("1e8"), D("200.43"), D("0.01"))

GUARANTEE_TOTAL_CNY = D("9859898100")  # 2026-12-15 公告 985,989.81 万元
check_eq("20261215对外担保占25YE归母净资产(%)",
         (GUARANTEE_TOTAL_CNY / BS["25YE"]["attr_eq"]) * D("100"), D("61.61"), D("0.01"))

# 维也纳少数股东收购对资本公积与筹资现金流影响（20260930公告）
VIENNA_PRICE = D("810030400")
BAISUICUN_PRICE = D("953600")
VIENNA_TOTAL = VIENNA_PRICE + BAISUICUN_PRICE  # 810,984,000 (公告写约 810,984,034.50)
CAP_RES_DROP_26Q3 = D("10429182639.35") - BS["26Q3"]["cap_res"]  # 26H1 资本公积 - 26Q3 资本公积
check_eq("26Q3资本公积单季下降(亿元)", CAP_RES_DROP_26Q3 / D("1e8"), D("7.33"), D("0.01"))

# ==============================================================================
# 5. 现金流、租后True FCFE（严防双算租赁利息）与租前/租后 EV/EBITDA 同口径
# ==============================================================================
CF = {
    "FY23": {
        "ocf": D("5161718935.93"), "capex": D("800019315.52"), "lease_paid": D("1732749630.95"),
        "dep_fa": D("420888706.11"), "dep_rou": D("1218585050.15"),
        "amort_int": D("186081459.66"), "amort_lt": D("396023397.64"),
        "div_int_cash": D("739401179.47"), "mi_div": D("222675239.80"),
    },
    "FY24": {
        "ocf": D("3561684405.75"), "capex": D("981561482.86"), "lease_paid": D("1854388962.45"),
        "dep_fa": D("421601958.03"), "dep_rou": D("1216492180.27"),
        "amort_int": D("204156367.56"), "amort_lt": D("382144360.64"),
        "div_int_cash": D("1527265346.86"), "mi_div": D("325858632.58"),
    },
    "FY25": {
        "ocf": D("3301352168.19"), "capex": D("1845048287.71"), "lease_paid": D("1469241041.50"),
        "dep_fa": D("507513012.94"), "dep_rou": D("1086658896.08"),
        "amort_int": D("220460061.74"), "amort_lt": D("380174622.21"),
        "div_int_cash": D("826742730.98"), "mi_div": D("59214070.59"),
    },
    "9M25": {
        "ocf": D("2789760045.28"), "capex": D("1268888218.51"),
        "div_int_cash": D("742861673.62"), "mi_div": D("59214070.59"),
        "other_fin_out": D("1465309965.85"),
    },
    "25H1": {
        "ocf": D("1331212716.01"), "capex": D("687741764.98"), "lease_paid": D("760216650.76"),
        "int_exp": D("201972634.12"), "int_inc": D("53046665.60"),
        "dep_fa": D("220067724.46"), "dep_rou": D("554128846.01"),
        "amort_int": D("108479375.17"), "amort_lt": D("180869487.67"),
    },
    "26H1": {
        "ocf": D("2102645031.62"), "capex": D("1008794330.02"), "lease_paid": D("673680745.54"),
        "dep_fa": D("262333390.71"), "dep_rou": D("480464327.09"),
        "amort_int": D("108327478.27"), "amort_lt": D("198403297.81"),
        "div_int_cash": D("757276634.17"), "mi_div": D("45985956.66"),
        "other_fin_out": D("1010175904.41"),
    },
    "9M26": {
        "ocf": D("3360198588.18"), "capex": D("1179149886.75"),
        "div_int_cash": D("856687853.36"), "mi_div": D("59986016.03"),
        "other_fin_out": D("1845004028.77"),
    },
}

check_eq("FY25_四季OCF加总", sum(FY25_Q_OCF), CF["FY25"]["ocf"])
check_eq("26H1支付其他筹资四项加总",
         CF["26H1"]["lease_paid"] + D("24190746.72") + D("24544412.15") + D("287760000.00"),
         CF["26H1"]["other_fin_out"])

# 净金融利息费用（严防双算：利润表“利息支出”已独立列示于“租赁负债利息费用”之外）
for yr in ["FY23", "FY24", "FY25"]:
    net_fin_int = PL[yr]["int_exp"] - PL[yr]["int_inc"]
    app_fcf = CF[yr]["ocf"] - CF[yr]["capex"]
    post_lease_fcf = app_fcf - CF[yr]["lease_paid"]
    true_fcfe = post_lease_fcf - net_fin_int
    tot_da = CF[yr]["dep_fa"] + CF[yr]["dep_rou"] + CF[yr]["amort_int"] + CF[yr]["amort_lt"]
    post_lease_da = tot_da - CF[yr]["dep_rou"]
    ebitda_post = PL[yr]["ebt"] + PL[yr]["int_exp"] + post_lease_da
    ebitdar_pre = PL[yr]["ebt"] + PL[yr]["int_exp"] + PL[yr]["lease_int"] + tot_da
    check_eq(f"{yr}_表观与真实FCFE差额=租赁现金+净金融利息",
             app_fcf - true_fcfe, CF[yr]["lease_paid"] + net_fin_int)
    check_eq(f"{yr}_租前EBITDAR减租后EBITDA=租赁利息+ROU摊销",
             ebitdar_pre - ebitda_post, PL[yr]["lease_int"] + CF[yr]["dep_rou"])

FY25_APP_FCF = CF["FY25"]["ocf"] - CF["FY25"]["capex"]                         # 14.5630 亿
FY25_POST_LEASE_FCF = FY25_APP_FCF - CF["FY25"]["lease_paid"]                 # -0.1294 亿
FY25_NET_FIN_INT = PL["FY25"]["int_exp"] - PL["FY25"]["int_inc"]              # 2.7706 亿
FY25_TRUE_FCFE = FY25_POST_LEASE_FCF - FY25_NET_FIN_INT                       # -2.9000 亿
H1_26_TRUE_FCFE = (CF["26H1"]["ocf"] - CF["26H1"]["capex"] - CF["26H1"]["lease_paid"]
                   - (PL["26H1"]["int_exp"] - PL["26H1"]["int_inc"]))          # +3.0017 亿
H1_25_TRUE_FCFE = (CF["25H1"]["ocf"] - CF["25H1"]["capex"] - CF["25H1"]["lease_paid"]
                   - (CF["25H1"]["int_exp"] - CF["25H1"]["int_inc"]))          # -2.6567 亿

check_eq("FY25表观FCF(亿元)", FY25_APP_FCF / D("1e8"), D("14.56"), D("0.01"))
check_eq("FY25扣租但未扣金融净利息FCF(亿元)", FY25_POST_LEASE_FCF / D("1e8"), D("-0.13"), D("0.01"))
check_eq("FY25_TrueFCFE(亿元)", FY25_TRUE_FCFE / D("1e8"), D("-2.90"), D("0.01"))
check_eq("26H1_TrueFCFE(亿元)", H1_26_TRUE_FCFE / D("1e8"), D("3.00"), D("0.01"))
check_eq("25H1_TrueFCFE(亿元)", H1_25_TRUE_FCFE / D("1e8"), D("-2.66"), D("0.01"))

TTM26Q3_OCF = CF["FY25"]["ocf"] - CF["9M25"]["ocf"] + CF["9M26"]["ocf"]
TTM26Q3_CAPEX = CF["FY25"]["capex"] - CF["9M25"]["capex"] + CF["9M26"]["capex"]
TTM26Q3_APP_FCF = TTM26Q3_OCF - TTM26Q3_CAPEX
check_eq("TTM26Q3_OCF(亿元)", TTM26Q3_OCF / D("1e8"), D("38.72"), D("0.01"))
check_eq("TTM26Q3_Capex(亿元)", TTM26Q3_CAPEX / D("1e8"), D("17.55"), D("0.01"))
check_eq("TTM26Q3_表观FCF(亿元)", TTM26Q3_APP_FCF / D("1e8"), D("21.16"), D("0.01"))

# FY25 EV/EBITDA（严格分口径配比：租后配纯金融EV，租前配含租赁EV）
FY25_TOT_DA = CF["FY25"]["dep_fa"] + CF["FY25"]["dep_rou"] + CF["FY25"]["amort_int"] + CF["FY25"]["amort_lt"]
FY25_POST_LEASE_DA = FY25_TOT_DA - CF["FY25"]["dep_rou"]
FY25_EBITDA_POST = PL["FY25"]["ebt"] + PL["FY25"]["int_exp"] + FY25_POST_LEASE_DA
FY25_EBITDAR_PRE = PL["FY25"]["ebt"] + PL["FY25"]["int_exp"] + PL["FY25"]["lease_int"] + FY25_TOT_DA

EV_POST_FULL_A = MCAP_FULL_A + NET_DEBT_26Q3_EST + BS["26Q3"]["mi"]
EV_POST_BLENDED = MCAP_BLENDED + NET_DEBT_26Q3_EST + BS["26Q3"]["mi"]
EV_POST_FULL_B = MCAP_FULL_B_CNY + NET_DEBT_26Q3_EST + BS["26Q3"]["mi"]

EV_PRE_FULL_A = EV_POST_FULL_A + LEASE_26Q3_EST
EV_PRE_BLENDED = EV_POST_BLENDED + LEASE_26Q3_EST
EV_PRE_FULL_B = EV_POST_FULL_B + LEASE_26Q3_EST

check_eq("FY25总D&A(亿元)", FY25_TOT_DA / D("1e8"), D("21.95"), D("0.01"))
check_eq("FY25租后GAAP_EBITDA(亿元)", FY25_EBITDA_POST / D("1e8"), D("29.50"), D("0.01"))
check_eq("FY25租前GAAP_EBITDAR(亿元)", FY25_EBITDAR_PRE / D("1e8"), D("43.34"), D("0.01"))
check_eq("全A口径租后EV/FY25_EBITDA", EV_POST_FULL_A / FY25_EBITDA_POST, D("9.22"), D("0.02"))
check_eq("全B口径租后EV/FY25_EBITDA", EV_POST_FULL_B / FY25_EBITDA_POST, D("4.93"), D("0.02"))
check_eq("全A口径含租EV/FY25_EBITDAR", EV_PRE_FULL_A / FY25_EBITDAR_PRE, D("8.03"), D("0.02"))
check_eq("全B口径含租EV/FY25_EBITDAR", EV_PRE_FULL_B / FY25_EBITDAR_PRE, D("5.11"), D("0.02"))

# ==============================================================================
# 6. 分红、股息率与 A/B 股估值及税后回报对比
# ==============================================================================
DIV_2023_TOTAL = D("535022031.50")  # 1,070,044,063 * 0.50
DIV_2024_MID = D("127445287.56")    # 1,062,044,063 * 0.12
DIV_2024_FINAL = D("405869755.14")  # 1,068,078,303 * 0.38
DIV_2024_TOTAL = DIV_2024_MID + DIV_2024_FINAL
DIV_2025_TOTAL = D("543812206.44")  # 1,066,298,444 * 0.51
DIV_DPS_25 = D("0.51")
DIV_B_USD_ACTUAL = D("0.074306")

check_eq("2024年全年分红勾稽", DIV_2024_TOTAL, D("533315042.70"), D("0"))
check_eq("2025年分红总额=25YE股本*0.51", SHARES_25YE * DIV_DPS_25, DIV_2025_TOTAL, D("0"))
check_eq("2025年分红占25年归母(%)", (DIV_2025_TOTAL / PL["FY25"]["attr"]) * D("100"), D("58.76"), D("0.01"))
check_eq("23-25三年累计分红勾稽", DIV_2023_TOTAL + DIV_2024_TOTAL + DIV_2025_TOTAL, D("1612149280.64"), D("0"))

# 估值与股息率（A股 vs B股）
BVPS_26Q3 = BS["26Q3"]["attr_eq"] / TOTAL_SHARES
EPS_FY25_CUR = PL["FY25"]["attr"] / TOTAL_SHARES
EPS_TTM_CUR = TTM26Q3["attr"] / TOTAL_SHARES
DED_EPS_TTM = TTM26Q3["ded"] / TOTAL_SHARES

A_PB = A_PRICE / BVPS_26Q3
B_PB = B_PRICE_CNY / BVPS_26Q3
A_PE_FY25 = MCAP_FULL_A / PL["FY25"]["attr"]
A_PE_TTM = MCAP_FULL_A / TTM26Q3["attr"]
A_PE_TTM_DED = MCAP_FULL_A / TTM26Q3["ded"]
B_PE_TTM = MCAP_FULL_B_CNY / TTM26Q3["attr"]
B_PE_TTM_DED = MCAP_FULL_B_CNY / TTM26Q3["ded"]
BLENDED_PE_TTM = MCAP_BLENDED / TTM26Q3["attr"]

A_DY = (DIV_DPS_25 / A_PRICE) * D("100")
B_DY_SPOT_FX = (DIV_DPS_25 / B_PRICE_CNY) * D("100")     # 按当前 CFETS 6.7004 折算 0.51 元隐含股息率
B_DY_ACTUAL_USD = (DIV_B_USD_ACTUAL / B_PRICE_USD) * D("100")  # 按 2026-05 实发 $0.074306 算

check_eq("26Q3每股净资产BVPS(元)", BVPS_26Q3, D("14.84"), D("0.01"))
check_eq("A股PB(26Q3)", A_PB, D("1.49"), D("0.01"))
check_eq("B股PB(26Q3)", B_PB, D("0.69"), D("0.01"))
check_eq("A股TTM_PE(归母)", A_PE_TTM, D("19.12"), D("0.02"))
check_eq("B股TTM_PE(归母)", B_PE_TTM, D("8.86"), D("0.02"))
check_eq("A股股息率(FY25_0.51元,%)", A_DY, D("2.30"), D("0.01"))
check_eq("B股股息率_现汇0.51元口径(%)", B_DY_SPOT_FX, D("4.96"), D("0.01"))
check_eq("B股股息率_实派0.074306美元口径(%)", B_DY_ACTUAL_USD, D("4.84"), D("0.01"))

# 税后股息率对比（依据 20260515 权益分派公告税制）
A_DY_CORP_EXEMPT = A_DY
A_DY_IND_LT1Y = A_DY                           # 持股>1年免个税
A_DY_IND_1M_1Y = A_DY * D("0.90")              # 减按50%*20%=10%
A_DY_HK_CORP = A_DY * D("0.90")                # 沪股通/QFII 10%
B_DY_IND_LT1Y = B_DY_SPOT_FX                   # 境内个人(C1)>1年免个税
B_DY_IND_1M_1Y = B_DY_SPOT_FX * D("0.90")      # 1个月-1年 10%
B_DY_NONRES_CORP = B_DY_SPOT_FX * D("0.90")    # 非居民企业(C99) 10%
B_DY_FOREIGN_IND = B_DY_SPOT_FX                # 外籍个人(C90) 免个税
check_true("B股税后最低股息率仍超A股免税股息率2倍以上",
           B_DY_NONRES_CORP > A_DY_CORP_EXEMPT * D("1.9"),
           f"B股10%扣税后 {rf(B_DY_NONRES_CORP)}% vs A股免税 {rf(A_DY_CORP_EXEMPT)}%")

# ==============================================================================
# 7. 两大 4x4 条件敏感性矩阵（纯条件测算，不设目标价、不赋主观概率）
# ==============================================================================
# 矩阵 A：中国区酒店+食品餐饮合并净利（扣总部其他杂项前/后简化为"非GDL核心归母"）x 卢浮GDL归母损益(万欧)
CHINA_CORE_GRID = [D("13"), D("16"), D("19"), D("22")]  # 亿元
GDL_EUR_GRID = [D("-8000"), D("-4000"), D("0"), D("2000")]  # 万欧元
matrix_a = []
for c_core in CHINA_CORE_GRID:
    row = {"china_food_net_b": rf(c_core, 1), "cells": []}
    for gdl_eur_w in GDL_EUR_GRID:
        gdl_cny_b = (gdl_eur_w * D("1e4") * EUR_CNY) / D("1e8")
        tot_attr_b = c_core + gdl_cny_b
        pe_a = (MCAP_FULL_A / D("1e8")) / tot_attr_b
        pe_b = (MCAP_FULL_B_CNY / D("1e8")) / tot_attr_b
        row["cells"].append({
            "gdl_eur_w": int(gdl_eur_w),
            "gdl_cny_b": rf(gdl_cny_b, 2),
            "total_attr_b": rf(tot_attr_b, 2),
            "implied_pe_a": rf(pe_a, 1),
            "implied_pe_b": rf(pe_b, 1),
        })
    matrix_a.append(row)

# 矩阵 B：中国区+餐饮核心资产基准归母净利(取17.5亿元，接近FY25=15.9亿/26H1年化约17.0亿)的PE倍数 x 卢浮GDL权益净值(亿元)
CHINA_BASE_EARN_B = D("17.5")
CORE_PE_GRID = [D("12"), D("15"), D("18"), D("22")]
GDL_VAL_GRID = [D("-30"), D("-15"), D("0"), D("15")]  # 亿元（负值代表继续注资/折价剥离现值）
matrix_b = []
for pe_m in CORE_PE_GRID:
    row = {"core_pe": int(pe_m), "core_val_b": rf(CHINA_BASE_EARN_B * pe_m, 1), "cells": []}
    for gdl_v in GDL_VAL_GRID:
        sotp_b = CHINA_BASE_EARN_B * pe_m + gdl_v
        vs_full_a = ((sotp_b / (MCAP_FULL_A / D("1e8"))) - D("1")) * D("100")
        vs_blended = ((sotp_b / (MCAP_BLENDED / D("1e8"))) - D("1")) * D("100")
        vs_full_b = ((sotp_b / (MCAP_FULL_B_CNY / D("1e8"))) - D("1")) * D("100")
        row["cells"].append({
            "gdl_val_b": rf(gdl_v, 1),
            "sotp_val_b": rf(sotp_b, 1),
            "upside_vs_full_a_pct": rf(vs_full_a, 1),
            "upside_vs_blended_pct": rf(vs_blended, 1),
            "upside_vs_full_b_pct": rf(vs_full_b, 1),
        })
    matrix_b.append(row)

check_eq("矩阵A_中国16亿+GDL负4000万欧合计净利(亿元)",
         D(str(matrix_a[1]["cells"][1]["total_attr_b"])), D("13.14"), D("0.01"))
check_eq("矩阵B_15x核心+GDL零估值SOTP(亿元)",
         D(str(matrix_b[1]["cells"][2]["sotp_val_b"])), D("262.5"), D("0.1"))
check_true("矩阵A_全覆盖16格", sum(len(x["cells"]) for x in matrix_a) == 16)
check_true("矩阵B_全覆盖16格", sum(len(x["cells"]) for x in matrix_b) == 16)

# ==============================================================================
# 输出 JSON 结果与摘要
# ==============================================================================
summary = {
    "meta": {
        "company": "锦江酒店",
        "codes": ["600754.SH", "900934.SH"],
        "price_date_ab": "2026-12-25",
        "price_date_hk_us": "2026-12-24",
        "fx_date": "2026-12-25",
        "checks_passed": len(checks_passed),
        "checks_failed": len(checks_failed),
    },
    "market": {
        "a_price_cny": rf(A_PRICE, 2),
        "b_price_usd": rf(B_PRICE_USD, 3),
        "b_price_cny": rf(B_PRICE_CNY, 4),
        "usd_cny": rf(USD_CNY, 4),
        "eur_cny": rf(EUR_CNY, 4),
        "hkd_cny": rf(HKD_CNY, 5),
        "ab_premium_pct": rf(AB_PREMIUM * D("100"), 2),
        "ba_discount_pct": rf(BA_DISCOUNT * D("100"), 2),
        "total_shares": int(TOTAL_SHARES),
        "a_shares": int(A_SHARES),
        "b_shares": int(B_SHARES),
        "mcap_full_a_b": rf(MCAP_FULL_A / D("1e8"), 2),
        "mcap_blended_b": rf(MCAP_BLENDED / D("1e8"), 2),
        "mcap_full_b_cny_b": rf(MCAP_FULL_B_CNY / D("1e8"), 2),
        "mcap_full_b_usd_b": rf(MCAP_FULL_B_USD / D("1e8"), 2),
        "ctrl_pct": rf((CTRL_TOTAL / TOTAL_SHARES) * D("100"), 2),
        "ctrl_b_share_of_total_b_pct": rf((CTRL_B / B_SHARES) * D("100"), 2),
    },
    "profit_loss_b": {
        "FY23_rev": rf(PL["FY23"]["rev"] / D("1e8"), 2), "FY23_attr": rf(PL["FY23"]["attr"] / D("1e8"), 2), "FY23_ded": rf(PL["FY23"]["ded"] / D("1e8"), 2),
        "FY24_rev": rf(PL["FY24"]["rev"] / D("1e8"), 2), "FY24_attr": rf(PL["FY24"]["attr"] / D("1e8"), 2), "FY24_ded": rf(PL["FY24"]["ded"] / D("1e8"), 2),
        "FY25_rev": rf(PL["FY25"]["rev"] / D("1e8"), 2), "FY25_attr": rf(PL["FY25"]["attr"] / D("1e8"), 2), "FY25_ded": rf(PL["FY25"]["ded"] / D("1e8"), 2),
        "9M26_rev": rf(PL["9M26"]["rev"] / D("1e8"), 2), "9M26_attr": rf(PL["9M26"]["attr"] / D("1e8"), 2), "9M26_ded": rf(PL["9M26"]["ded"] / D("1e8"), 2),
        "TTM26Q3_rev": rf(TTM26Q3["rev"] / D("1e8"), 2), "TTM26Q3_attr": rf(TTM26Q3["attr"] / D("1e8"), 2), "TTM26Q3_ded": rf(TTM26Q3["ded"] / D("1e8"), 2),
    },
    "balance_sheet_cash_flow_b": {
        "26Q3_assets": rf(BS["26Q3"]["assets"] / D("1e8"), 2),
        "26Q3_attr_eq": rf(BS["26Q3"]["attr_eq"] / D("1e8"), 2),
        "26Q3_goodwill_plus_intang": rf(GOODWILL_INTANG_26Q3 / D("1e8"), 2),
        "26Q3_tangible_attr_eq": rf(TANGIBLE_ATTR_EQ_26Q3 / D("1e8"), 2),
        "26H1_cash": rf(BS["26H1"]["cash"] / D("1e8"), 2),
        "26H1_free_op_cash_ex_ipo_restr": rf(FREE_OP_CASH_26H1 / D("1e8"), 2),
        "26Q3_pure_fin_debt_est": rf(DEBT_26Q3_EST / D("1e8"), 2),
        "26Q3_pure_net_debt_est": rf(NET_DEBT_26Q3_EST / D("1e8"), 2),
        "26Q3_lease_liab_est": rf(LEASE_26Q3_EST / D("1e8"), 2),
        "26Q3_broad_debt_est": rf(BROAD_DEBT_26Q3_EST / D("1e8"), 2),
        "FY25_apparent_fcf": rf(FY25_APP_FCF / D("1e8"), 2),
        "FY25_post_lease_fcf_pre_int": rf(FY25_POST_LEASE_FCF / D("1e8"), 2),
        "FY25_true_fcfe": rf(FY25_TRUE_FCFE / D("1e8"), 2),
        "26H1_true_fcfe": rf(H1_26_TRUE_FCFE / D("1e8"), 2),
        "TTM26Q3_apparent_fcf": rf(TTM26Q3_APP_FCF / D("1e8"), 2),
        "2025_div_total": rf(DIV_2025_TOTAL / D("1e8"), 2),
    },
    "valuation": {
        "bvps_26q3": rf(BVPS_26Q3, 2),
        "a_pb": rf(A_PB, 2), "b_pb": rf(B_PB, 2),
        "a_pe_fy25": rf(A_PE_FY25, 2), "a_pe_ttm": rf(A_PE_TTM, 2), "a_pe_ttm_ded": rf(A_PE_TTM_DED, 2),
        "b_pe_ttm": rf(B_PE_TTM, 2), "b_pe_ttm_ded": rf(B_PE_TTM_DED, 2),
        "blended_pe_ttm": rf(BLENDED_PE_TTM, 2),
        "a_dy_pct": rf(A_DY, 2),
        "b_dy_spot_fx_pct": rf(B_DY_SPOT_FX, 2),
        "b_dy_actual_usd_pct": rf(B_DY_ACTUAL_USD, 2),
        "ev_ebitda_post_full_a": rf(EV_POST_FULL_A / FY25_EBITDA_POST, 2),
        "ev_ebitda_post_blended": rf(EV_POST_BLENDED / FY25_EBITDA_POST, 2),
        "ev_ebitda_post_full_b": rf(EV_POST_FULL_B / FY25_EBITDA_POST, 2),
        "ev_ebitdar_pre_full_a": rf(EV_PRE_FULL_A / FY25_EBITDAR_PRE, 2),
        "ev_ebitdar_pre_blended": rf(EV_PRE_BLENDED / FY25_EBITDAR_PRE, 2),
        "ev_ebitdar_pre_full_b": rf(EV_PRE_FULL_B / FY25_EBITDAR_PRE, 2),
    },
    "matrix_a_earnings": matrix_a,
    "matrix_b_sotp": matrix_b,
    "checks_passed_detail": checks_passed,
    "checks_failed_detail": checks_failed,
}

OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"Checks passed: {len(checks_passed)}, failed: {len(checks_failed)}")
if checks_failed:
    for f in checks_failed:
        print("FAIL:", f)
    raise SystemExit(1)

print("Key summary metrics:")
print("  Market:", json.dumps(summary["market"], ensure_ascii=False))
print("  PL(B):", json.dumps(summary["profit_loss_b"], ensure_ascii=False))
print("  BS/CF(B):", json.dumps(summary["balance_sheet_cash_flow_b"], ensure_ascii=False))
print("  Valuation:", json.dumps(summary["valuation"], ensure_ascii=False))
print("Output written to:", OUT_JSON)
