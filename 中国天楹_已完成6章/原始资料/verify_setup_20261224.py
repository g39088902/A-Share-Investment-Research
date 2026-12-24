#!/usr/bin/env python3
"""
中国天楹（000035.SZ）立项 28 位 Decimal 零残差复算与校验脚本
基准日：2026-12-23（A/港股全日收盘后）
输出：中国天楹_立项复算_20261224.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")
E4 = D("10000")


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
# 1. 行情、52周统计、汇率与股本市值锚（冻结 2026-12-23 全日收盘）
# ============================================================
trade_date = "2026-12-23"
price_close = D("4.05")          # 2026-12-23 全日收盘（腾讯日线接口）
price_ref_1224_noon = D("4.17")  # 2026-12-24 午间动态参考，不作冻结锚
high_52w_intraday = D("8.600")   # 2026-03-13
low_52w_intraday = D("3.650")    # 2026-11-26
high_52w_close = D("8.300")      # 2026-03-11
low_52w_close = D("3.720")       # 2026-11-26

# 法定总股本（见 2025 利润分配公告、2026 股东会登记日、2025-10-28 注销公告）
shares_pre_2024_cancel = D("2523777297")
cancel_2024_10 = D("22994115")     # 金额 97,699,616.84 元
shares_pre_2025_cancel = D("2500783182")
cancel_2025_10 = D("112750413")    # 金额 656,203,946.10 元
shares_total = D("2388032769")
shares_bs_reverse_acq = D("356180613")  # 2014 反向购买合并报表会计股本（严禁用于估值！）

check_eq("2024注销股本勾稽", shares_pre_2024_cancel - cancel_2024_10, shares_pre_2025_cancel, D("0"))
check_eq("2025注销股本勾稽", shares_pre_2025_cancel - cancel_2025_10, shares_total, D("0"))

mv_yuan = price_close * shares_total
mv_yi = mv_yuan / E8
check_eq("总市值勾稽(亿元)", mv_yi, D("96.7153"), D("0.0001"))

rebound_from_low_intraday = (price_close / low_52w_intraday - D("1")) * D("100")
drawdown_from_high_intraday = (price_close / high_52w_intraday - D("1")) * D("100")
rebound_from_low_close = (price_close / low_52w_close - D("1")) * D("100")
drawdown_from_high_close = (price_close / high_52w_close - D("1")) * D("100")

# CFETS 官方人民币汇率中间价
fx_1223 = {
    "USD/CNY": D("6.7081"),
    "HKD/CNY": D("0.85629"),
    "EUR/CNY": D("7.1768"),
    "SGD/CNY": D("5.1557"),
    "100JPY/CNY": D("4.1493"),
}
fx_1224 = {
    "USD/CNY": D("6.7040"),
    "HKD/CNY": D("0.85545"),
    "EUR/CNY": D("7.1581"),
    "SGD/CNY": D("5.1534"),
    "100JPY/CNY": D("4.1447"),
}

# ============================================================
# 2. 损益表与分季零残差勾稽（单位：元 -> 换算亿元）
# 来源：2023AR p.120-121 / 2024AR p.125-126 / 2025AR p.7-9, 105-106 /
#       2025H1 p.56 / 2025Q3 p.1,8-9 / 2026Q1 p.1,8-9 / 2026H1 p.7,59-60 / 2026Q3 p.1-2,8-9
# ============================================================
is_data = {
    "FY22": {
        "rev": D("6706701979.82"), "cost": D("5392086146.62"),
        "fin_exp": D("152331798.39"), "int_exp": D("251000319.57"), "int_inc": D("29784434.42"),
        "op_profit": D("232723226.62"), "ebt": D("250469054.81"), "tax": D("128855896.26"),
        "np": D("121613158.55"), "np_attr": D("123485132.53"), "mi": D("-1871973.98"),
    },
    "FY23": {
        "rev": D("5323630811.01"), "cost": D("3854059764.39"),
        "tax_add": D("49491288.10"), "sell": D("52098564.69"), "admin": D("540954017.59"),
        "rd": D("71733810.86"), "fin_exp": D("358865147.21"), "int_exp": D("359719333.71"),
        "int_inc": D("34514912.02"), "other_inc": D("78506393.08"), "inv_inc": D("-362856.10"),
        "fv_chg": D("-646491.21"), "cred_imp": D("-47764819.99"), "asset_imp": D("329214.90"),
        "disp_gain": D("719515.87"), "op_profit": D("427209174.72"),
        "non_op_inc": D("2573243.85"), "non_op_exp": D("9445472.83"),
        "ebt": D("420336945.74"), "tax": D("35993956.66"),
        "np": D("384342989.08"), "np_attr": D("337295273.42"), "mi": D("47047715.66"),
        "np_non_gaap": D("316125356.57"), "nr_item": D("21169916.85"),
    },
    "FY24": {
        "rev": D("5667336235.45"), "cost": D("4004723646.56"),
        "tax_add": D("51879957.59"), "sell": D("47211145.92"), "admin": D("499401352.65"),
        "rd": D("94947053.08"), "fin_exp": D("479205423.91"), "int_exp": D("491745352.72"),
        "int_inc": D("30788860.21"), "other_inc": D("125870175.20"), "inv_inc": D("420541.97"),
        "fv_chg": D("6572940.26"), "cred_imp": D("-108268955.13"), "asset_imp": D("-25929762.12"),
        "disp_gain": D("-64720.95"), "op_profit": D("488567874.97"),
        "non_op_inc": D("673503.32"), "non_op_exp": D("28969126.21"),
        "ebt": D("460272252.08"), "tax": D("149863362.10"),
        "np": D("310408889.98"), "np_attr": D("279979308.66"), "mi": D("30429581.32"),
        "np_non_gaap": D("252355235.60"), "nr_item": D("27624073.06"),
    },
    "FY25": {  # 经审计（旧准则）
        "rev": D("5283464987.58"), "cost": D("3742379673.59"),
        "tax_add": D("55064391.51"), "sell": D("41708184.41"), "admin": D("517131277.12"),
        "rd": D("66502388.78"), "fin_exp": D("525907920.06"), "int_exp": D("465167136.40"),
        "int_inc": D("36536010.28"), "other_inc": D("90359453.53"), "inv_inc": D("-29217960.02"),
        "fv_chg": D("-13862519.34"), "cred_imp": D("104758220.50"), "asset_imp": D("-78008440.31"),
        "disp_gain": D("203230.55"), "op_profit": D("409003137.02"),
        "non_op_inc": D("3258220.64"), "non_op_exp": D("5797249.89"),
        "ebt": D("406464107.77"), "tax": D("111008570.34"),
        "np": D("295455537.43"), "np_attr": D("283949932.62"), "mi": D("11505604.81"),
        "np_non_gaap": D("312906660.93"), "nr_item": D("-28956728.31"),
    },
    "25Q1_orig": {
        "rev": D("1206020654.12"), "np_attr": D("105597228.92"),
        "np_non_gaap": D("92656986.72"), "nr_item": D("12940242.20"),
    },
    "25Q1_rest": {
        "rev": D("1225763458.84"), "cost": D("809492664.24"),
        "tax_add": D("12198669.46"), "sell": D("12261530.22"), "admin": D("106942678.82"),
        "rd": D("22330046.63"), "fin_exp": D("138615253.23"), "int_exp": D("119023834.00"),
        "int_inc": D("6903992.89"), "other_inc": D("21134547.59"), "inv_inc": D("6039736.54"),
        "fv_chg": D("0"), "cred_imp": D("338992.39"), "asset_imp": D("-1369440.29"),
        "disp_gain": D("15889.49"), "op_profit": D("150082341.96"),
        "non_op_inc": D("3134572.88"), "non_op_exp": D("1339240.89"),
        "ebt": D("151877673.95"), "tax": D("37761000.98"),
        "np": D("114116672.97"), "np_attr": D("105198253.28"), "mi": D("8918419.69"),
        "np_non_gaap": D("92258011.08"),
    },
    "25H1_orig": {
        "rev": D("2576771813.52"), "cost": D("1780998938.61"),
        "np_attr": D("211544500.77"), "np_non_gaap": D("199318487.64"),
    },
    "25H1_rest": {
        "rev": D("2596514618.24"), "cost": D("1799849840.71"),
        "tax_add": D("25278720.17"), "sell": D("22066981.44"), "admin": D("238816784.69"),
        "rd": D("48502048.38"), "fin_exp": D("214550799.85"), "int_exp": D("224834688.27"),
        "int_inc": D("18549233.36"), "other_inc": D("28937911.36"), "inv_inc": D("3471030.36"),
        "fv_chg": D("-3928256.19"), "cred_imp": D("6125784.52"), "asset_imp": D("-497074.73"),
        "disp_gain": D("-64659.95"), "op_profit": D("281494178.37"),
        "non_op_inc": D("2724082.52"), "non_op_exp": D("1708133.09"),
        "ebt": D("282510127.80"), "tax": D("67874646.78"),
        "np": D("214635481.02"), "np_attr": D("211145525.13"), "mi": D("3489955.89"),
        "np_non_gaap": D("198919512.00"),
    },
    "9M25_orig": {
        "rev": D("3942265178.09"), "cost": D("2695916127.74"),
        "np": D("326600615.48"), "np_attr": D("313347692.85"), "mi": D("13252922.63"),
        "np_non_gaap": D("302866718.87"), "nr_item": D("10480973.98"),
    },
    "9M25_rest": {
        "rev": D("3962007982.81"), "cost": D("2722645931.84"),
        "tax_add": D("39501620.36"), "sell": D("29624153.16"), "admin": D("362953564.36"),
        "rd": D("73129087.22"), "fin_exp": D("379341380.48"), "int_exp": D("333393415.75"),
        "int_inc": D("22088447.71"), "other_inc": D("60330117.28"), "inv_inc": D("-2824115.91"),
        "fv_chg": D("-3928256.19"), "cred_imp": D("6624182.70"), "asset_imp": D("2597181.91"),
        "disp_gain": D("152265.95"), "op_profit": D("417763621.13"),
        "non_op_inc": D("4071109.47"), "non_op_exp": D("904462.77"),
        "ebt": D("420930267.83"), "tax": D("102607529.99"),
        "np": D("318322737.84"), "np_attr": D("305069815.21"), "mi": D("13252922.63"),
        "np_non_gaap": D("294588841.23"),
    },
    "25Q4_orig": {  # 来自 25AR p.8 分季度表（未按 CAS25 重述）
        "rev": D("1341199809.49"), "np_attr": D("-29397760.23"),
        "np_non_gaap": D("10039942.06"),
    },
    "26Q1": {
        "rev": D("1162062941.09"), "cost": D("736907742.23"),
        "tax_add": D("12471543.75"), "sell": D("8222366.52"), "admin": D("93859498.49"),
        "rd": D("13112763.49"), "fin_exp": D("133596015.65"), "int_exp": D("112664684.12"),
        "int_inc": D("7184427.06"), "other_inc": D("11910041.08"), "inv_inc": D("62621.00"),
        "fv_chg": D("0"), "cred_imp": D("-3370707.70"), "asset_imp": D("-1177332.35"),
        "disp_gain": D("-15903643.73"), "op_profit": D("155413989.26"),
        "non_op_inc": D("2380879.13"), "non_op_exp": D("1638224.53"),
        "ebt": D("156156643.86"), "tax": D("35089777.01"),
        "np": D("121066866.85"), "np_attr": D("110716961.45"), "mi": D("10349905.40"),
        "np_non_gaap": D("125036004.23"), "nr_item": D("-14319042.78"),
    },
    "26H1": {
        "rev": D("2687304535.57"), "cost": D("1830783412.37"),
        "tax_add": D("23858301.68"), "sell": D("14030013.22"), "admin": D("217291027.22"),
        "rd": D("48693135.09"), "fin_exp": D("238049419.83"), "int_exp": D("252447214.73"),
        "int_inc": D("29062385.19"), "other_inc": D("26088139.06"), "inv_inc": D("1678163.92"),
        "fv_chg": D("-6789660.48"), "cred_imp": D("-17785348.25"), "asset_imp": D("-263457.65"),
        "disp_gain": D("-16870010.18"), "op_profit": D("300657052.58"),
        "non_op_inc": D("532090.64"), "non_op_exp": D("2035589.40"),
        "ebt": D("299153553.82"), "tax": D("64104688.46"),
        "np": D("235048865.36"), "np_attr": D("213485560.70"), "mi": D("21563304.66"),
        "np_non_gaap": D("229694810.55"), "nr_item": D("-16209249.85"),
    },
    "9M26": {
        "rev": D("3968392310.43"), "cost": D("2737690342.24"),
        "tax_add": D("36238488.81"), "sell": D("22231218.49"), "admin": D("349083492.34"),
        "rd": D("74520753.42"), "fin_exp": D("344743398.39"), "int_exp": D("356192964.69"),
        "int_inc": D("31012108.04"), "other_inc": D("52084905.63"), "inv_inc": D("1538005.59"),
        "fv_chg": D("-8110675.20"), "cred_imp": D("-18931694.04"), "asset_imp": D("-2137771.41"),
        "disp_gain": D("-15568234.81"), "op_profit": D("412759152.50"),
        "non_op_inc": D("1218612.27"), "non_op_exp": D("4970098.20"),
        "ebt": D("409007666.57"), "tax": D("91398413.09"),
        "np": D("317609253.48"), "np_attr": D("283719095.40"), "mi": D("33890158.08"),
        "np_non_gaap": D("297826123.82"), "nr_item": D("-14107028.42"),
    },
}

# Verify IS arithmetic integrity
for p in ["FY23", "FY24", "FY25", "25Q1_rest", "25H1_rest", "9M25_rest", "26Q1", "26H1", "9M26"]:
    d = is_data[p]
    op_calc = d["rev"] - (d["cost"] + d["tax_add"] + d["sell"] + d["admin"] + d["rd"] + d["fin_exp"]) + d["other_inc"] + d["inv_inc"] + d["fv_chg"] + d["cred_imp"] + d["asset_imp"] + d["disp_gain"]
    check_eq(f"IS营业利润钩稽_{p}", op_calc, d["op_profit"], D("0.01"))
    check_eq(f"IS利润总额钩稽_{p}", d["op_profit"] + d["non_op_inc"] - d["non_op_exp"], d["ebt"], D("0.01"))
    check_eq(f"IS净利润钩稽_{p}", d["ebt"] - d["tax"], d["np"], D("0.01"))
    check_eq(f"IS归母+少数_{p}", d["np_attr"] + d["mi"], d["np"], D("0.01"))

for p in ["FY23", "FY24", "FY25", "26Q1", "26H1", "9M26"]:
    d = is_data[p]
    check_eq(f"IS扣非+非经_{p}", d["np_non_gaap"] + d["nr_item"], d["np_attr"], D("0.01"))

# Verify quarterly bridges
q26_2 = {
    "rev": is_data["26H1"]["rev"] - is_data["26Q1"]["rev"],
    "cost": is_data["26H1"]["cost"] - is_data["26Q1"]["cost"],
    "fin_exp": is_data["26H1"]["fin_exp"] - is_data["26Q1"]["fin_exp"],
    "int_exp": is_data["26H1"]["int_exp"] - is_data["26Q1"]["int_exp"],
    "np_attr": is_data["26H1"]["np_attr"] - is_data["26Q1"]["np_attr"],
    "np_non_gaap": is_data["26H1"]["np_non_gaap"] - is_data["26Q1"]["np_non_gaap"],
    "nr_item": is_data["26H1"]["nr_item"] - is_data["26Q1"]["nr_item"],
    "mi": is_data["26H1"]["mi"] - is_data["26Q1"]["mi"],
}
q26_3 = {
    "rev": is_data["9M26"]["rev"] - is_data["26H1"]["rev"],
    "cost": is_data["9M26"]["cost"] - is_data["26H1"]["cost"],
    "fin_exp": is_data["9M26"]["fin_exp"] - is_data["26H1"]["fin_exp"],
    "int_exp": is_data["9M26"]["int_exp"] - is_data["26H1"]["int_exp"],
    "np_attr": is_data["9M26"]["np_attr"] - is_data["26H1"]["np_attr"],
    "np_non_gaap": is_data["9M26"]["np_non_gaap"] - is_data["26H1"]["np_non_gaap"],
    "nr_item": is_data["9M26"]["nr_item"] - is_data["26H1"]["nr_item"],
    "mi": is_data["9M26"]["mi"] - is_data["26H1"]["mi"],
}
# Validate 26Q3 against reported standalone Q3 in 26Q3 report p.1-2
check_eq("26Q3单季营收核对", q26_3["rev"], D("1281087774.86"), D("0.01"))
check_eq("26Q3单季归母核对", q26_3["np_attr"], D("70233534.70"), D("0.01"))
check_eq("26Q3单季扣非核对", q26_3["np_non_gaap"], D("68131313.27"), D("0.01"))
check_eq("26Q3单季非经核对", q26_3["nr_item"], D("2102221.43"), D("0.01"))

# Validate 25Q3 restated & FY25 = 9M25_orig + 25Q4_orig
check_eq("25Q3重述营收核对", is_data["9M25_rest"]["rev"] - is_data["25H1_rest"]["rev"], D("1365493364.57"), D("0.01"))
check_eq("25Q3重述归母核对", is_data["9M25_rest"]["np_attr"] - is_data["25H1_rest"]["np_attr"], D("93924290.08"), D("0.01"))
check_eq("25Q3重述扣非核对", is_data["9M25_rest"]["np_non_gaap"] - is_data["25H1_rest"]["np_non_gaap"], D("95669329.23"), D("0.01"))
check_eq("FY25=9M25原+25Q4营收", is_data["9M25_orig"]["rev"] + is_data["25Q4_orig"]["rev"], is_data["FY25"]["rev"], D("0.01"))
check_eq("FY25=9M25原+25Q4归母", is_data["9M25_orig"]["np_attr"] + is_data["25Q4_orig"]["np_attr"], is_data["FY25"]["np_attr"], D("0.01"))
check_eq("FY25=9M25原+25Q4扣非", is_data["9M25_orig"]["np_non_gaap"] + is_data["25Q4_orig"]["np_non_gaap"], is_data["FY25"]["np_non_gaap"], D("0.01"))

# TTM (26Q3) — 两套口径均显式输出，防跨准则混淆
# 口径 A（标准混合：FY25审计 + 9M26 - 9M25重述 = 25Q4旧准则 + 9M26新准则）
ttm_mixed = {
    "rev": is_data["FY25"]["rev"] + is_data["9M26"]["rev"] - is_data["9M25_rest"]["rev"],
    "cost": is_data["FY25"]["cost"] + is_data["9M26"]["cost"] - is_data["9M25_rest"]["cost"],
    "int_exp": is_data["FY25"]["int_exp"] + is_data["9M26"]["int_exp"] - is_data["9M25_rest"]["int_exp"],
    "fin_exp": is_data["FY25"]["fin_exp"] + is_data["9M26"]["fin_exp"] - is_data["9M25_rest"]["fin_exp"],
    "np": is_data["FY25"]["np"] + is_data["9M26"]["np"] - is_data["9M25_rest"]["np"],
    "np_attr": is_data["FY25"]["np_attr"] + is_data["9M26"]["np_attr"] - is_data["9M25_rest"]["np_attr"],
    "np_non_gaap": is_data["FY25"]["np_non_gaap"] + is_data["9M26"]["np_non_gaap"] - is_data["9M25_rest"]["np_non_gaap"],
    "mi": is_data["FY25"]["mi"] + is_data["9M26"]["mi"] - is_data["9M25_rest"]["mi"],
}
# 口径 B（未重述基准对比：FY25审计 + 9M26 - 9M25未重述）— 供与行情软件 PE 核对
ttm_unrest_base = {
    "rev": is_data["FY25"]["rev"] + is_data["9M26"]["rev"] - is_data["9M25_orig"]["rev"],
    "np_attr": is_data["FY25"]["np_attr"] + is_data["9M26"]["np_attr"] - is_data["9M25_orig"]["np_attr"],
    "np_non_gaap": is_data["FY25"]["np_non_gaap"] + is_data["9M26"]["np_non_gaap"] - is_data["9M25_orig"]["np_non_gaap"],
}
check_eq("TTM混合归母=25Q4+9M26校验", ttm_mixed["np_attr"], is_data["25Q4_orig"]["np_attr"] + is_data["9M26"]["np_attr"] - (is_data["9M25_rest"]["np_attr"] - is_data["9M25_orig"]["np_attr"]), D("0.01"))

# ============================================================
# 3. CAS 25 首次执行追溯调整勾稽（2025-12-31 -> 2026-01-01）
# 来源：2026Q3 p.11-12
# ============================================================
cas25 = {
    "assets_before": D("32084341383.18"), "assets_after": D("32067826798.82"),
    "assets_diff_cash": D("193908.31"),
    "assets_diff_oca": D("-9326673.97"),
    "assets_diff_onca": D("-7381818.70"),
    "liab_before": D("20996249839.64"), "liab_after": D("21114168247.40"),
    "liab_diff_ocl": D("-15601503.74"),
    "liab_diff_oncl": D("133519911.50"),
    "eq_attr_before": D("10892968839.23"), "eq_attr_after": D("10758535847.11"),
    "eq_diff_oci": D("356181069.01"),
    "eq_diff_re": D("-490614061.13"),
    "mi": D("195122704.31"),
}
check_eq("CAS25资产差额勾稽", cas25["assets_after"] - cas25["assets_before"], cas25["assets_diff_cash"] + cas25["assets_diff_oca"] + cas25["assets_diff_onca"], D("0.01"))
check_eq("CAS25负债差额勾稽", cas25["liab_after"] - cas25["liab_before"], cas25["liab_diff_ocl"] + cas25["liab_diff_oncl"], D("0.01"))
check_eq("CAS25归母权益差额勾稽", cas25["eq_attr_after"] - cas25["eq_attr_before"], cas25["eq_diff_oci"] + cas25["eq_diff_re"], D("0.01"))
check_eq("CAS25会计恒等式勾稽", (cas25["assets_after"] - cas25["assets_before"]) - (cas25["liab_after"] - cas25["liab_before"]), cas25["eq_attr_after"] - cas25["eq_attr_before"], D("0.01"))

# ============================================================
# 4. 分行业与分地区收入/成本/毛利率勾稽（FY23 / FY24 / FY25 / 25H1 / 26H1）
# ============================================================
segments = {
    "FY24": {
        "industry": {
            "供电及垃圾处理服务": (D("2447151041.47"), D("1278316364.21")),
            "提供建造服务":       (D("1010600473.46"), D("835961229.46")),
            "城市环卫服务":       (D("1045927076.26"), D("798227641.60")),
            "其他(含保险/装备)":  (D("1163657644.26"), D("1092218411.29")),
        },
        "region": {
            "中国":         (D("3980923685.28"), D("2725278016.28")),
            "亚洲及其他地区": (D("756815893.34"),  D("350412221.22")),
            "欧洲":         (D("929596656.83"),  D("929033409.06")),
        },
    },
    "FY25": {
        "industry": {
            "供电及垃圾处理服务": (D("2536202105.98"), D("1326377456.71")),
            "提供建造服务":       (D("443033798.16"),  D("448823034.99")),
            "城市环卫服务":       (D("1017676487.63"), D("764307015.71")),
            "其他(含保险/装备)":  (D("1286552595.81"), D("1202872166.18")),
        },
        "region": {
            "中国":         (D("3428699099.83"), D("2369381105.55")),
            "亚洲及其他地区": (D("776290622.05"),  D("292757960.34")),
            "欧洲":         (D("1078475265.70"), D("1080240607.70")),
        },
    },
    "25H1_orig": {
        "industry": {
            "供电及垃圾处理服务": (D("1313511929.98"), D("679457583.09")),
            "提供建造服务":       (D("194905455.41"),  D("172898885.34")),
            "城市环卫服务":       (D("511491201.89"),  D("385727299.48")),
            "其他(含保险/装备)":  (D("556863226.24"),  D("542915170.70")),
        },
    },
    "26H1": {
        "industry": {
            "供电及垃圾处理服务": (D("1339331843.64"), D("650960595.96")),
            "提供建造服务":       (D("277237392.70"),  D("254822384.50")),
            "城市环卫服务":       (D("488255233.16"),  D("358932546.85")),
            "保险及其他":         (D("582480066.07"),  D("566067885.06")),
        },
        "region": {
            "中国":         (D("1791165480.78"), D("1205143075.40")),
            "亚洲及其他地区": (D("379113702.91"),  D("111011303.06")),
            "欧洲":         (D("517025351.88"),  D("514629033.91")),
        },
    },
}

for p, grp in segments.items():
    rev_ref = is_data[p]["rev"]
    cost_ref = is_data[p]["cost"]
    for dim, dmap in grp.items():
        s_rev = sum(v[0] for v in dmap.values())
        s_cost = sum(v[1] for v in dmap.values())
        check_eq(f"分项收入_{p}_{dim}", s_rev, rev_ref, D("0.01"))
        check_eq(f"分项成本_{p}_{dim}", s_cost, cost_ref, D("0.01"))

# 亚洲其他地区毛利率 vs 欧洲毛利率
asia_gp_25 = segments["FY25"]["region"]["亚洲及其他地区"][0] - segments["FY25"]["region"]["亚洲及其他地区"][1]
asia_gm_25 = asia_gp_25 / segments["FY25"]["region"]["亚洲及其他地区"][0] * D("100")
eu_gp_25 = segments["FY25"]["region"]["欧洲"][0] - segments["FY25"]["region"]["欧洲"][1]
eu_gm_25 = eu_gp_25 / segments["FY25"]["region"]["欧洲"][0] * D("100")
asia_gp_26h1 = segments["26H1"]["region"]["亚洲及其他地区"][0] - segments["26H1"]["region"]["亚洲及其他地区"][1]
asia_gm_26h1 = asia_gp_26h1 / segments["26H1"]["region"]["亚洲及其他地区"][0] * D("100")
eu_gp_26h1 = segments["26H1"]["region"]["欧洲"][0] - segments["26H1"]["region"]["欧洲"][1]
eu_gm_26h1 = eu_gp_26h1 / segments["26H1"]["region"]["欧洲"][0] * D("100")
# 剔除欧洲（保险+装备）与建造后核心固废毛利率参考
check_true("亚洲毛利率FY25>60%", asia_gm_25 > D("60"), str(r(asia_gm_25, 2)))
check_true("欧洲毛利率FY25转负", eu_gm_25 < D("0"), str(r(eu_gm_25, 2)))

# FY23 收入仅核分行业占比（24AR p.18-19）
fy23_rev_ind = {
    "供电及垃圾处理服务": D("2077434165.92"),
    "提供建造服务":       D("1091847440.66"),
    "城市环卫服务":       D("1061720866.86"),
    "其他(含保险/装备)":  D("1092628337.57"),
}
check_eq("分项收入_FY23_industry", sum(fy23_rev_ind.values()), is_data["FY23"]["rev"], D("0.01"))

# ============================================================
# 5. 五期分层资产负债表、保险环封、债务墙与在建工程明细
# ============================================================
bs = {
    "24YE": {
        "cash": D("1444231569.45"), "cash_free": D("265084207.97"), "cash_restr": D("1179147361.48"),
        "ar": D("2352589208.35"), "ca": D("429960432.59"), "oca": D("711168425.41"),
        "fa": D("2643546610.07"), "cip": D("2369313587.26"), "intang": D("14881376934.95"),
        "gw": D("139632682.72"), "onca": D("2774104303.29"),
        "total_assets": D("29320007895.30"),
        "st_debt": D("2828901194.77"), "cur_lt": D("1521166955.60"),
        "cur_lt_loan": D("936256825.42"), "cur_lt_pay": D("560039573.39"), "cur_lt_lease": D("24870556.79"),
        "lt_debt": D("5075302214.47"), "lt_pay": D("2072554222.51"), "lease_liab": D("107945905.02"),
        "ocl": D("523346250.30"), "oncl": D("1889060980.26"),
        "ap": D("2664973901.80"), "op": D("605735697.01"), "op_supply_fin": D("197403350.00"),
        "total_liab": D("18387451175.73"),
        "eq_attr": D("10753821805.70"), "mi": D("178734913.87"), "total_eq": D("10932556719.57"),
    },
    "25YE_orig": {
        "cash": D("1822168787.01"), "cash_free": D("782255256.65"), "cash_restr": D("1039913530.36"),
        "ar": D("1980865078.84"), "ca": D("519685992.49"), "hfs": D("575850933.93"), "oca": D("818359025.20"),
        "fa": D("1976093850.05"), "cip": D("4068071345.03"), "intang": D("15178584662.30"),
        "gw": D("78649264.62"), "onca": D("3246256457.92"),
        "total_assets": D("32084341383.18"),
        "st_debt": D("3778634666.51"), "cur_lt": D("1339196749.89"),
        "cur_lt_loan": D("752753527.04"), "cur_lt_pay": D("541977682.28"), "cur_lt_lease": D("44465540.57"),
        "lt_debt": D("6171365130.96"), "lt_pay": D("2355840713.97"), "lease_liab": D("96099832.07"),
        "ocl": D("654203317.54"), "oncl": D("1982867430.32"),
        "ap": D("2489759927.73"), "op": D("457587913.28"), "op_supply_fin": D("115217100.00"),
        "adv": D("516000000.00"),
        "total_liab": D("20996249839.64"),
        "eq_attr": D("10892968839.23"), "mi": D("195122704.31"), "total_eq": D("11088091543.54"),
    },
    "26H1": {
        "cash": D("1203742261.22"), "cash_free": D("631853362.27"), "cash_restr": D("571888898.95"),
        "ar": D("2061610719.74"), "ca": D("524691687.39"), "hfs": D("40135000.00"), "oca": D("929330718.50"),
        "fa": D("1901026073.75"), "cip": D("5990931955.29"), "intang": D("14941069661.50"),
        "gw": D("78649264.62"), "onca": D("3254819334.39"),
        "total_assets": D("32925743186.99"),
        "st_debt": D("3275546637.19"), "cur_lt": D("2154632170.57"),
        "cur_lt_loan": D("1534340744.42"), "cur_lt_pay": D("532443572.85"), "cur_lt_lease": D("87847853.30"),
        "lt_debt": D("5523318430.10"), "lt_pay": D("3609070494.32"), "lease_liab": D("92169702.71"),
        "ocl": D("685387770.65"), "oncl": D("2054317546.14"),
        "ap": D("2630202856.27"), "op": D("736474081.20"), "op_supply_fin": D("276673864.66"),
        "adv": D("0"),
        "total_liab": D("21885025570.10"),
        "eq_attr": D("10828959345.85"), "mi": D("211758271.04"), "total_eq": D("11040717616.89"),
    },
    "26Q3": {
        "cash": D("1584726677.92"), "cash_free": D("980480655.00"), "cash_restr": D("604246022.92"),
        "ar": D("1974682737.82"), "ca": D("574040586.86"), "hfs": D("0"), "oca": D("779273521.45"),
        "prep": D("277317526.01"), "inv": D("527707584.57"), "notes_r": D("62419983.32"), "oth_r": D("96216476.44"),
        "fa": D("2486636207.35"), "cip": D("6987681920.80"), "rou": D("239160098.50"), "intang": D("14789377461.56"),
        "gw": D("78649264.62"), "onca": D("3405493385.35"), "lteq": D("256348909.74"), "fvoci": D("133691734.98"),
        "ip": D("196570590.60"), "dta": D("244761103.71"), "lprep": D("40215303.87"), "ltr": D("90642651.03"),
        "total_assets": D("34825613726.50"),
        "st_debt": D("2302673290.42"), "cur_lt": D("1815864096.34"),
        "lt_debt": D("8072081881.94"), "lt_pay": D("4255569927.70"), "lease_liab": D("110474773.23"),
        "ocl": D("566020345.31"), "oncl": D("2018310610.31"),
        "ap": D("2780927527.90"), "op": D("689116088.78"), "adv": D("0"),
        "total_liab": D("23748569000.54"),
        "eq_attr": D("10870742306.53"), "mi": D("206302419.43"), "total_eq": D("11077044725.96"),
    },
}

# Verify BS identities
for k in ["24YE", "25YE_orig", "26H1", "26Q3"]:
    b = bs[k]
    check_eq(f"BS恒等式_{k}", b["total_liab"] + b["total_eq"], b["total_assets"], D("0.01"))
    check_eq(f"BS权益合计_{k}", b["eq_attr"] + b["mi"], b["total_eq"], D("0.01"))
    check_eq(f"BS货币资金拆分_{k}", b["cash_free"] + b["cash_restr"], b["cash"], D("0.01"))
    if "cur_lt_loan" in b:
        check_eq(f"BS一年内到期拆分_{k}", b["cur_lt_loan"] + b["cur_lt_pay"] + b["cur_lt_lease"], b["cur_lt"], D("0.01"))

# Verify 26Q3 current assets & non-current assets exact sum
q3_ca_sum = bs["26Q3"]["cash"] + bs["26Q3"]["notes_r"] + bs["26Q3"]["ar"] + bs["26Q3"]["prep"] + bs["26Q3"]["oth_r"] + bs["26Q3"]["inv"] + bs["26Q3"]["ca"] + bs["26Q3"]["oca"]
q3_nca_sum = bs["26Q3"]["ltr"] + bs["26Q3"]["lteq"] + bs["26Q3"]["fvoci"] + bs["26Q3"]["ip"] + bs["26Q3"]["fa"] + bs["26Q3"]["cip"] + bs["26Q3"]["rou"] + bs["26Q3"]["intang"] + bs["26Q3"]["gw"] + bs["26Q3"]["lprep"] + bs["26Q3"]["dta"] + bs["26Q3"]["onca"]
check_eq("26Q3流动资产加总", q3_ca_sum, D("5876385094.39"), D("0.01"))
check_eq("26Q3非流动资产加总", q3_nca_sum, D("28949228632.11"), D("0.01"))
check_eq("26Q3资产总计", q3_ca_sum + q3_nca_sum, bs["26Q3"]["total_assets"], D("0.01"))

# Three-tier debt calculation (26Q3)
debt_tiers = {}
for k in ["24YE", "25YE_orig", "26H1", "26Q3"]:
    b = bs[k]
    d_full = b["st_debt"] + b["cur_lt"] + b["lt_debt"] + b["lt_pay"] + b["lease_liab"]
    d_net_book = d_full - b["cash"]
    d_net_free = d_full - b["cash_free"]
    st_total = b["st_debt"] + b["cur_lt"]
    cash_st_free = b["cash_free"] / st_total
    cash_st_book = b["cash"] / st_total
    debt_tiers[k] = {
        "debt_full_yi": rf(d_full / E8),
        "net_debt_book_yi": rf(d_net_book / E8),
        "net_debt_free_yi": rf(d_net_free / E8),
        "st_debt_total_yi": rf(st_total / E8),
        "cash_to_st_free": rf(cash_st_free, 2),
        "cash_to_st_book": rf(cash_st_book, 2),
        "liab_ratio_pct": rf(pct(b["total_liab"], b["total_assets"])),
    }

# Exact traditional bank loans (excl. sale-leaseback & lease) for 24YE, 25YE, 26H1
bank_debt_24ye = bs["24YE"]["st_debt"] + bs["24YE"]["cur_lt_loan"] + bs["24YE"]["lt_debt"]
bank_debt_25ye = bs["25YE_orig"]["st_debt"] + bs["25YE_orig"]["cur_lt_loan"] + bs["25YE_orig"]["lt_debt"]
bank_debt_26h1 = bs["26H1"]["st_debt"] + bs["26H1"]["cur_lt_loan"] + bs["26H1"]["lt_debt"]
slb_24ye = bs["24YE"]["cur_lt_pay"] + bs["24YE"]["lt_pay"]
slb_25ye = bs["25YE_orig"]["cur_lt_pay"] + bs["25YE_orig"]["lt_pay"]
slb_26h1 = bs["26H1"]["cur_lt_pay"] + bs["26H1"]["lt_pay"]
check_eq("26H1全口径债务=银行+售后回租+租赁",
         bank_debt_26h1 + slb_26h1 + bs["26H1"]["cur_lt_lease"] + bs["26H1"]["lease_liab"],
         bs["26H1"]["st_debt"] + bs["26H1"]["cur_lt"] + bs["26H1"]["lt_debt"] + bs["26H1"]["lt_pay"] + bs["26H1"]["lease_liab"], D("0.01"))
# 26Q3 广义含供应链/其他应付款融资估计（按 26H1 供应链占其他应付款比例 276.67/736.47=37.57% 或全额参考）
debt_26q3_full = bs["26Q3"]["st_debt"] + bs["26Q3"]["cur_lt"] + bs["26Q3"]["lt_debt"] + bs["26Q3"]["lt_pay"] + bs["26Q3"]["lease_liab"]
debt_26q3_broad_op = debt_26q3_full + bs["26Q3"]["op"]  # 极端全计其他应付款作上界
debt_26q3_supply_est = debt_26q3_full + D("276673864.66")  # 沿用 26H1 已披露供应链保理下界

# 葡萄牙保险 B&I（Una Seguros）环封验证（25YE & 26H1 附注）
bi_25ye_assets = D("2431994140.26") + D("7432273.65") + D("347590725.17")  # 其他债权投资+独立账户+货基FVTPL
bi_25ye_liab = D("1745380927.53") + D("152666751.22") + D("7432273.65") + D("654203317.54")
bi_25ye_net_float = bi_25ye_assets - bi_25ye_liab
bi_26h1_assets = D("2313687831.76") + D("235741359.31")  # 其他债权投资+货基FVTPL (26H1独立账户已并入/调整)
bi_26h1_liab = D("1923921903.79") + D("685387770.65")    # 非流保险准备金 + 流动保险准备金
bi_26h1_net_float = bi_26h1_assets - bi_26h1_liab
check_true("25YE保险准备金占其他非流负债>95%", D("1905479952.40") / bs["25YE_orig"]["oncl"] > D("0.95"))
check_true("26H1保险准备金占其他非流负债>93%", D("1923921903.79") / bs["26H1"]["oncl"] > D("0.93"))

# 在建工程明细勾稽（24YE / 25YE / 26H1）
cip_26h1 = {
    "如东能楹重力储能": D("1159866433.87"),
    "张掖能楹重力储能": D("483788978.91"),
    "酒泉金塔重力储能": D("78000738.03"),
    "怀来天楹重力储能": D("63765926.77"),
    "吉林辽源风光储氢氨醇": D("2957086193.79"),
    "黑龙江安达风光储氢氨醇": D("509252362.60"),
    "内蒙古通辽风光储氢氨": D("88622070.08"),
    "新加坡垃圾焚烧发电": D("346771514.24"),
    "其他工程": D("303777737.00"),
}
check_eq("26H1在建工程明细加总", sum(cip_26h1.values()), bs["26H1"]["cip"], D("0.01"))
grav_24ye = D("1090635364.00") + D("446104013.95") + D("77999436.37") + D("63745585.35")
grav_25ye = D("1155451283.25") + D("479335832.03") + D("78000207.33") + D("63765926.77")
grav_26h1 = cip_26h1["如东能楹重力储能"] + cip_26h1["张掖能楹重力储能"] + cip_26h1["酒泉金塔重力储能"] + cip_26h1["怀来天楹重力储能"]
h2_26h1 = cip_26h1["吉林辽源风光储氢氨醇"] + cip_26h1["黑龙江安达风光储氢氨醇"] + cip_26h1["内蒙古通辽风光储氢氨"]
grav_26h1_share = pct(grav_26h1, bs["26H1"]["cip"])
h2_26h1_share = pct(h2_26h1, bs["26H1"]["cip"])
check_eq("重力储能26H1增量(仅887万)", grav_26h1 - grav_25ye, D("8868828.20"), D("0.01"))

# 受限资产核验（25YE & 26H1）
restr_assets_24ye = D("7677562732.08")
restr_assets_25ye = D("8897370832.22")
restr_assets_26h1 = D("8767056302.95")
restr_pct_26h1_assets = pct(restr_assets_26h1, bs["26H1"]["total_assets"])
restr_pct_26h1_eq = pct(restr_assets_26h1, bs["26H1"]["eq_attr"])

# ============================================================
# 6. 现金流、D&A、EBITDA 与三层 FCF 闭环
# ============================================================
cf = {
    "FY22": {"ocf": D("593887362.47"), "capex": D("3823402208.95"), "div_int": D("390340039.19")},
    "FY23": {
        "ocf": D("480813852.54"), "capex": D("2410284152.99"),
        "div_int": D("373219801.97"), "mi_div": D("19195684.70"),
        "da_fa": D("184815060.39"), "da_rou": D("78913374.72"), "da_intang": D("540570193.23"), "da_lprep": D("2211710.52"),
        "lease_paid": D("68323016.01"), "other_cf_in": D("1231428652.85"), "other_cf_out": D("1536478597.09"),
    },
    "FY24": {
        "ocf": D("655318988.92"), "capex": D("1968686569.69"),
        "div_int": D("542485081.89"), "mi_div": D("10422965.87"),
        "da_fa": D("171987280.10"), "da_rou": D("33441712.11"), "da_intang": D("577147313.33"), "da_lprep": D("10471265.00"),
        "lease_paid": D("42136037.68"), "other_cf_in": D("951000000.00"), "other_cf_out": D("1238111818.47"),
        "cap_int": D("87374657.52"), "gross_int_loan": D("573484391.78"),
    },
    "FY25": {
        "ocf": D("653089056.43"), "capex": D("1570291924.55"),
        "div_int": D("653996236.31"), "mi_div": D("18558961.30"),
        "disp_other_inv_in": D("516753193.52"),  # 含牡丹江预收 5.16 亿！
        "da_fa": D("178569490.95"), "da_rou": D("44646888.10"), "da_intang": D("653851274.63"), "da_lprep": D("9091694.86"),
        "lease_paid": D("89547059.83"), "other_cf_in": D("1296805591.33"), "other_cf_out": D("1626151149.92"),
        "cap_int": D("124455765.20"), "gross_int_loan": D("582275002.39"), "lease_int": D("7347899.21"),
    },
    "25H1": {
        "ocf": D("355165796.54"), "capex": D("419742312.11"),
        "da_fa": D("108697467.58"), "da_rou": D("29486706.51"), "da_intang": D("369587511.37"), "da_lprep": D("13174192.64"),
        "lease_paid": D("39985294.90"),
    },
    "9M25": {
        "ocf": D("496852268.31"), "capex": D("1059747940.14"),
        "div_int": D("423754658.79"), "other_cf_in": D("2179606495.66"), "other_cf_out": D("1541875010.23"),
    },
    "26H1": {
        "ocf": D("455594085.68"), "capex": D("1093772526.54"),
        "div_int": D("287738780.23"), "mi_div": D("0"),
        "da_fa": D("101344324.82"), "da_rou": D("30689843.94"), "da_intang": D("318169520.55"), "da_lprep": D("5567167.35"),
        "lease_paid": D("2171849.96"), "other_cf_in": D("88555565.24"), "other_cf_out": D("326091620.79"),
        "cap_int": D("76970526.30"), "gross_int_loan": D("325784951.00"), "lease_int": D("3632790.03"),
    },
    "9M26": {
        "ocf": D("504959757.35"), "capex": D("1705915063.37"),
        "div_int": D("535316866.65"), "other_cf_in": D("130244996.49"), "other_cf_out": D("487676228.83"),
        "borrow_in": D("7766307570.09"), "repay_out": D("5562481080.43"),
    },
}

# Compute D&A and EBITDA
for p in ["FY23", "FY24", "FY25", "25H1", "26H1"]:
    c = cf[p]
    c["da_total"] = c["da_fa"] + c["da_rou"] + c["da_intang"] + c["da_lprep"]
ebitda_fy23 = is_data["FY23"]["ebt"] + is_data["FY23"]["int_exp"] + cf["FY23"]["da_total"]
ebitda_fy24 = is_data["FY24"]["ebt"] + is_data["FY24"]["int_exp"] + cf["FY24"]["da_total"]
ebitda_fy25 = is_data["FY25"]["ebt"] + is_data["FY25"]["int_exp"] + cf["FY25"]["da_total"]
ebitda_26h1 = is_data["26H1"]["ebt"] + is_data["26H1"]["int_exp"] + cf["26H1"]["da_total"]
ebitda_26h1_ann = ebitda_26h1 * D("2")

# Validate FY25 financial expense interest bridge
check_eq("FY25利息费用勾稽", cf["FY25"]["gross_int_loan"] - cf["FY25"]["cap_int"] + cf["FY25"]["lease_int"], is_data["FY25"]["int_exp"], D("0.01"))
check_eq("FY24利息费用勾稽", cf["FY24"]["gross_int_loan"] - cf["FY24"]["cap_int"] + D("5635618.46"), is_data["FY24"]["int_exp"], D("0.01"))
check_eq("26H1利息费用勾稽", cf["26H1"]["gross_int_loan"] - cf["26H1"]["cap_int"] + cf["26H1"]["lease_int"], is_data["26H1"]["int_exp"], D("0.01"))

# Check TTM CF (FY25 + 9M26 - 9M25)
ttm_ocf = cf["FY25"]["ocf"] + cf["9M26"]["ocf"] - cf["9M25"]["ocf"]
ttm_capex = cf["FY25"]["capex"] + cf["9M26"]["capex"] - cf["9M25"]["capex"]
fcf_fy23 = cf["FY23"]["ocf"] - cf["FY23"]["capex"]
fcf_fy24 = cf["FY24"]["ocf"] - cf["FY24"]["capex"]
fcf_fy25 = cf["FY25"]["ocf"] - cf["FY25"]["capex"]
fcf_9m26 = cf["9M26"]["ocf"] - cf["9M26"]["capex"]
fcf_ttm = ttm_ocf - ttm_capex
# True FCFE approx (OCF - Capex - 实际现金利息含资本化 + 扣除少数股利; FY25 现金利息 = div_int 654.00M - FY24普通股股利 84.06M - 少数股利 18.56M = 551.38M)
fy24_div_paid_in_25 = D("84058749.07")
fy25_div_declared = D("85969179.68")  # 0.036 * 2,388,032,769
check_eq("2025派息金额勾稽", D("0.036") * shares_total, fy25_div_declared, D("0.01"))
fy25_int_paid_implied = cf["FY25"]["div_int"] - fy24_div_paid_in_25 - cf["FY25"]["mi_div"]
fy25_true_fcfe = fcf_fy25 - fy25_int_paid_implied - cf["FY25"]["mi_div"] - cf["FY25"]["lease_paid"]
# 9M26 现金利息估计（2025 股利 2026-08 派付 -> 85.97M 已在 9M26 div_int 535.32M 内）
m926_int_paid_implied = cf["9M26"]["div_int"] - fy25_div_declared

# 26H1 单季利息资本化率 / 总额增速
cap_int_h1_yoy = (cf["26H1"]["cap_int"] / D("50052351.53") - D("1")) * D("100")
gross_int_25 = cf["FY25"]["gross_int_loan"] + cf["FY25"]["lease_int"]
gross_int_26h1 = cf["26H1"]["gross_int_loan"] + cf["26H1"]["lease_int"]
gross_int_26h1_ann = gross_int_26h1 * D("2")

# ============================================================
# 7. 多口径估值基准（冻结 2026-12-23 收盘 4.05 元）
# ============================================================
bvps_26q3 = bs["26Q3"]["eq_attr"] / shares_total
bvps_25ye_orig = bs["25YE_orig"]["eq_attr"] / shares_total
bvps_2601_rest = cas25["eq_attr_after"] / shares_total
pb_26q3 = price_close / bvps_26q3
pb_25ye_orig = price_close / bvps_25ye_orig

pe_fy25 = mv_yuan / is_data["FY25"]["np_attr"]
pe_fy25_ng = mv_yuan / is_data["FY25"]["np_non_gaap"]
pe_ttm_mixed = mv_yuan / ttm_mixed["np_attr"]
pe_ttm_mixed_ng = mv_yuan / ttm_mixed["np_non_gaap"]
pe_ttm_unrest = mv_yuan / ttm_unrest_base["np_attr"]
roe_fy25 = pct(is_data["FY25"]["np_attr"], (bs["24YE"]["eq_attr"] + bs["25YE_orig"]["eq_attr"]) / D("2"))
roe_ttm_mixed = pct(ttm_mixed["np_attr"], bs["26Q3"]["eq_attr"])
roe_ttm_ng = pct(ttm_mixed["np_non_gaap"], bs["26Q3"]["eq_attr"])

dps_fy25 = D("0.036")
div_yield_fy25 = pct(dps_fy25, price_close)
payout_fy25 = pct(fy25_div_declared, is_data["FY25"]["np_attr"])

# PB-ROE implied sustainable ROE = PB * Ke (g=0) or Ke + (PB-1)*(Ke-g) (g=2%)
pb_roe = {}
for ke_str in ["0.08", "0.09", "0.10"]:
    ke = D(ke_str)
    pb_roe[f"ke_{int(ke*100)}_g0"] = rf((pb_26q3 * ke) * D("100"), 2)
    pb_roe[f"ke_{int(ke*100)}_g2"] = rf((D("0.02") + (pb_26q3 - D("1")) * (ke - D("0.02")) + D("0.02") * (pb_26q3 - D("1")) * D("0")) * D("100"), 2)
    # 精确 Gordon: PB = (ROE - g) / (Ke - g) => ROE = g + PB * (Ke - g)
    pb_roe[f"ke_{int(ke*100)}_g2"] = rf((D("0.02") + pb_26q3 * (ke - D("0.02"))) * D("100"), 2)

# Enterprise Value (26Q3 全口径有息债务；隔离葡萄牙保险准备金)
ev_book_cash = mv_yuan + bs["26Q3"]["mi"] + (debt_26q3_full - bs["26Q3"]["cash"])
ev_free_cash = mv_yuan + bs["26Q3"]["mi"] + (debt_26q3_full - bs["26Q3"]["cash_free"])
ev_ebitda_fy25_book = ev_book_cash / ebitda_fy25
ev_ebitda_fy25_free = ev_free_cash / ebitda_fy25
ev_ebitda_26h1ann_free = ev_free_cash / ebitda_26h1_ann
ev_to_mv_free = ev_free_cash / mv_yuan

# ============================================================
# 8. 两大 4×4 条件反推矩阵（不设目标价、不赋主观概率）
# ============================================================
# 矩阵 A：传统环保稳态归母净利 × 新业务转固折旧/利息费用化后净贡献 -> 归母净利 / 隐含 PE / 静态 ROE
trad_levels = [D("1.5"), D("2.5"), D("3.5"), D("4.5")]
new_levels = [D("-2.0"), D("0.0"), D("2.5"), D("5.0")]
matrix_a = []
for tn in trad_levels:
    row = []
    for nn in new_levels:
        tot = tn + nn
        imp_pe = rf(mv_yi / tot, 2) if tot > 0 else None
        imp_roe = rf(pct(tot * E8, bs["26Q3"]["eq_attr"]), 2)
        row.append({"trad_yi": float(tn), "new_yi": float(nn), "total_np_yi": float(tot), "implied_pe": imp_pe, "implied_roe_pct": imp_roe})
    matrix_a.append(row)

# 矩阵 B：绿醇商业化年产销量(万吨) × 绿醇吨净利(元/吨) -> 年净利增量(亿) / ROE弹性(pct) / 按12×PE对应隐含期权估值(亿)
vol_levels = [D("5"), D("10"), D("20"), D("35")]
margin_levels = [D("-500"), D("500"), D("1500"), D("2500")]
matrix_b = []
for v in vol_levels:
    row = []
    for m in margin_levels:
        np_inc_yi = (v * E4 * m) / E8
        roe_delta = pct(np_inc_yi * E8, bs["26Q3"]["eq_attr"])
        opt_val_12x = np_inc_yi * D("12")
        row.append({
            "vol_10kt": float(v), "margin_yuan_t": float(m),
            "np_inc_yi": rf(np_inc_yi, 2),
            "roe_delta_pct": rf(roe_delta, 2),
            "opt_val_12x_yi": rf(opt_val_12x, 2),
            "opt_val_pct_mv": rf(pct(opt_val_12x, mv_yi), 2),
        })
    matrix_b.append(row)

# ============================================================
# 9. 治理、质押、增持成本、担保墙与筹码比率验证
# ============================================================
# 控股一致行动人（2026-11-28 质押公告）
h_qc = D("442906007")
h_ysj = D("93901228")
h_kd = D("75345534")
h_ctrl_tot = h_qc + h_ysj + h_kd
check_eq("控股一致行动人股数勾稽", h_ctrl_tot, D("612152769"), D("0"))

pl_qc = D("276970000")
pl_ysj = D("58100000")
pl_kd = D("74000000")
pl_tot = pl_qc + pl_ysj + pl_kd
check_eq("质押股数勾稽", pl_tot, D("409070000"), D("0"))

ctrl_pct = pct(h_ctrl_tot, shares_total)
pl_of_held_pct = pct(pl_tot, h_ctrl_tot)
pl_of_total_pct = pct(pl_tot, shares_total)
kd_pl_pct = pct(pl_kd, h_kd)

# 两次贷款增持成本 vs 现价 4.05 元
inc_2025_sh = D("55333440")
inc_2025_amt = D("285998358.40")
inc_2025_avg = inc_2025_amt / inc_2025_sh
inc_2026_sh = D("21383824")
inc_2026_amt = D("99970400")  # 9,997.04 万元
inc_2026_avg = inc_2026_amt / inc_2026_sh
inc_2026_loss_pct = (price_close / inc_2026_avg - D("1")) * D("100")
inc_2025_loss_pct = (price_close / inc_2025_avg - D("1")) * D("100")

# 2026-04-18 平安系减持闭环
pa_sold_12 = D("17392700")   # 2025-12-12~12-18
pa_sold_03 = D("29604600")   # 2025-12-22~03-18
pa_sold_04a = D("20000000")  # 2026-03-19~04-08
pa_sold_04b = D("22036300")  # 2026-04-09~04-16
pa_sold_tot = pa_sold_12 + pa_sold_03 + pa_sold_04a + pa_sold_04b
pa_remain = D("119401630")
check_eq("平安系减持闭环(初始8.73%)", pa_remain + pa_sold_tot, D("208435230"), D("0"))
pa_init_pct = pct(D("208435230"), shares_total)
check_eq("平安系初始比例~8.73%", pa_init_pct, D("8.73"), D("0.01"))

# 2026Q3 前十大个人信用证券账户（郭劲松+李红英+沈宁信用部分）
credit_shares_top10 = D("51794770") + D("26842000") + D("18454700")
credit_pct_total = pct(credit_shares_top10, shares_total)

# 2026-12-05 担保余额（公告口径“最近一期经审计净资产”为含少数股东权益的合并总权益 110.8809 亿）
guar_total_yi = D("147.40")
guar_to_25ye_total_eq = pct(guar_total_yi * E8, bs["25YE_orig"]["total_eq"])
guar_to_25ye_eq = pct(guar_total_yi * E8, bs["25YE_orig"]["eq_attr"])
guar_to_26q3_eq = pct(guar_total_yi * E8, bs["26Q3"]["eq_attr"])
check_eq("担保占比核对2026-12-05公告(132.94%,合并总权益口径)", guar_to_25ye_total_eq, D("132.94"), D("0.02"))

# 2025 AGM 中小股东反对率核验
agm_154b_guar_opp = pct(D("16183952"), D("23544152"))
check_eq("2025AGM担保议案中小反对率", agm_154b_guar_opp, D("68.74"), D("0.01"))

# 2026-12-23 同业收盘快照（腾讯接口，标注待第4章重算）
peers_path = Path(__file__).with_name("peers_20261223.json")
existing_out = Path(__file__).with_name("中国天楹_立项复算_20261224.json")
if peers_path.exists():
    peers_raw = json.loads(peers_path.read_text(encoding="utf-8"))
elif existing_out.exists():
    peers_raw = json.loads(existing_out.read_text(encoding="utf-8")).get("peers_snapshot_1223", [])
else:
    peers_raw = []

# Validate 15 entries (1 self + 14 peer lines)
check_true("同业快照包含14条外部行", len([p for p in peers_raw if p["symbol"] != "sz000035"]) >= 14, str(len(peers_raw)))
check_true("26Q3非受限现金短债比<0.30x", bs["26Q3"]["cash_free"] / (bs["26Q3"]["st_debt"] + bs["26Q3"]["cur_lt"]) < D("0.30"))
check_true("26Q3负债率>68%", bs["26Q3"]["total_liab"] / bs["26Q3"]["total_assets"] > D("0.68"))
check_true("26Q3在建工程占归母净资产>64%", bs["26Q3"]["cip"] / bs["26Q3"]["eq_attr"] > D("0.64"))
check_true("26Q3全口径有息负债/归母净资产>150%", debt_26q3_full / bs["26Q3"]["eq_attr"] > D("1.50"))
check_true("南通乾创2026增持现价浮亏<-13%", inc_2026_loss_pct < D("-13.0"))

# 2025 年报 运营指标与三年回报统计
ops = {
    "FY23": {"waste_10kt": 705.0, "power_100m_kwh": 19.07, "steam_10kt": None},
    "FY24": {"waste_10kt": 849.0, "power_100m_kwh": 21.97, "steam_10kt": 170.0},
    "FY25": {"waste_10kt": 848.92, "power_100m_kwh": 21.50, "steam_10kt": 243.0},
    "26H1": {"waste_10kt": 426.41, "power_100m_kwh": 11.23, "steam_10kt": 108.0, "green_cert_sold_10k": 31.0},
}

# Build JSON output
output = {
    "meta": {
        "company": "中国天楹",
        "code": "000035.SZ",
        "trade_date_anchor": trade_date,
        "generated_at": "2026-12-24",
        "assertions_passed": passed,
        "assertions_failed": failed,
        "assertions_total": passed + failed,
    },
    "market_anchor": {
        "close_1223": rf(price_close, 2),
        "ref_noon_1224": rf(price_ref_1224_noon, 2),
        "high_52w_intraday": rf(high_52w_intraday, 3),
        "high_52w_intraday_date": "2026-03-13",
        "low_52w_intraday": rf(low_52w_intraday, 3),
        "low_52w_intraday_date": "2026-11-26",
        "high_52w_close": rf(high_52w_close, 3),
        "high_52w_close_date": "2026-03-11",
        "low_52w_close": rf(low_52w_close, 3),
        "low_52w_close_date": "2026-11-26",
        "rebound_from_low_intraday_pct": rf(rebound_from_low_intraday, 2),
        "drawdown_from_high_intraday_pct": rf(drawdown_from_high_intraday, 2),
        "rebound_from_low_close_pct": rf(rebound_from_low_close, 2),
        "drawdown_from_high_close_pct": rf(drawdown_from_high_close, 2),
        "shares_legal_total": int(shares_total),
        "shares_bs_reverse_acq": int(shares_bs_reverse_acq),
        "mv_yuan": rf(mv_yuan, 2),
        "mv_yi": rf(mv_yi, 4),
        "fx_cfets_1223": {k: float(v) for k, v in fx_1223.items()},
        "fx_cfets_1224": {k: float(v) for k, v in fx_1224.items()},
    },
    "income_statement_yi": {
        p: {k: rf(v / E8, 4) for k, v in d.items()}
        for p, d in is_data.items()
    },
    "single_quarters_26_yi": {
        "26Q2": {k: rf(v / E8, 4) for k, v in q26_2.items()},
        "26Q3": {k: rf(v / E8, 4) for k, v in q26_3.items()},
    },
    "ttm_26q3_yi": {
        "mixed_cas25_bridge": {k: rf(v / E8, 4) for k, v in ttm_mixed.items()},
        "unrestated_base_check": {k: rf(v / E8, 4) for k, v in ttm_unrest_base.items()},
    },
    "cas25_restatement_yuan": {k: rf(v, 2) for k, v in cas25.items()},
    "segments_yi": {
        p: {
            dim: {
                seg: {
                    "rev_yi": rf(v[0] / E8, 4),
                    "cost_yi": rf(v[1] / E8, 4),
                    "gp_yi": rf((v[0] - v[1]) / E8, 4),
                    "gm_pct": rf(pct(v[0] - v[1], v[0]), 2),
                }
                for seg, v in dmap.items()
            }
            for dim, dmap in grp.items()
        }
        for p, grp in segments.items()
    },
    "balance_sheet_yi": {
        k: {fk: rf(fv / E8, 4) for fk, fv in b.items()}
        for k, b in bs.items()
    },
    "debt_tiers": debt_tiers,
    "debt_breakdown_yi": {
        "bank_debt_24ye": rf(bank_debt_24ye / E8, 4),
        "bank_debt_25ye": rf(bank_debt_25ye / E8, 4),
        "bank_debt_26h1": rf(bank_debt_26h1 / E8, 4),
        "slb_total_24ye": rf(slb_24ye / E8, 4),
        "slb_total_25ye": rf(slb_25ye / E8, 4),
        "slb_total_26h1": rf(slb_26h1 / E8, 4),
        "debt_26q3_full": rf(debt_26q3_full / E8, 4),
        "debt_26q3_supply_est": rf(debt_26q3_supply_est / E8, 4),
        "debt_26q3_broad_op_upper": rf(debt_26q3_broad_op / E8, 4),
        "restr_assets_24ye": rf(restr_assets_24ye / E8, 4),
        "restr_assets_25ye": rf(restr_assets_25ye / E8, 4),
        "restr_assets_26h1": rf(restr_assets_26h1 / E8, 4),
        "restr_pct_26h1_assets": rf(restr_pct_26h1_assets, 2),
        "restr_pct_26h1_eq_attr": rf(restr_pct_26h1_eq, 2),
    },
    "insurance_ringfence_yi": {
        "bi_25ye_fin_assets": rf(bi_25ye_assets / E8, 4),
        "bi_25ye_liab": rf(bi_25ye_liab / E8, 4),
        "bi_25ye_net_diff": rf(bi_25ye_net_float / E8, 4),
        "bi_26h1_fin_assets": rf(bi_26h1_assets / E8, 4),
        "bi_26h1_liab": rf(bi_26h1_liab / E8, 4),
        "bi_26h1_net_diff": rf(bi_26h1_net_float / E8, 4),
    },
    "cip_yi": {
        "items_26h1": {k: rf(v / E8, 4) for k, v in cip_26h1.items()},
        "gravity_24ye": rf(grav_24ye / E8, 4),
        "gravity_25ye": rf(grav_25ye / E8, 4),
        "gravity_26h1": rf(grav_26h1 / E8, 4),
        "gravity_26h1_share_pct": rf(grav_26h1_share, 2),
        "h2_26h1": rf(h2_26h1 / E8, 4),
        "h2_26h1_share_pct": rf(h2_26h1_share, 2),
    },
    "cash_flow_and_ebitda_yi": {
        "ocf_fy23": rf(cf["FY23"]["ocf"] / E8, 4),
        "ocf_fy24": rf(cf["FY24"]["ocf"] / E8, 4),
        "ocf_fy25": rf(cf["FY25"]["ocf"] / E8, 4),
        "ocf_9m26": rf(cf["9M26"]["ocf"] / E8, 4),
        "ocf_ttm": rf(ttm_ocf / E8, 4),
        "capex_fy22": rf(cf["FY22"]["capex"] / E8, 4),
        "capex_fy23": rf(cf["FY23"]["capex"] / E8, 4),
        "capex_fy24": rf(cf["FY24"]["capex"] / E8, 4),
        "capex_fy25": rf(cf["FY25"]["capex"] / E8, 4),
        "capex_9m26": rf(cf["9M26"]["capex"] / E8, 4),
        "capex_ttm": rf(ttm_capex / E8, 4),
        "fcf_fy23": rf(fcf_fy23 / E8, 4),
        "fcf_fy24": rf(fcf_fy24 / E8, 4),
        "fcf_fy25": rf(fcf_fy25 / E8, 4),
        "fcf_9m26": rf(fcf_9m26 / E8, 4),
        "fcf_ttm": rf(fcf_ttm / E8, 4),
        "fy25_int_paid_implied": rf(fy25_int_paid_implied / E8, 4),
        "fy25_true_fcfe_approx": rf(fy25_true_fcfe / E8, 4),
        "m926_int_paid_implied": rf(m926_int_paid_implied / E8, 4),
        "da_fy23": rf(cf["FY23"]["da_total"] / E8, 4),
        "da_fy24": rf(cf["FY24"]["da_total"] / E8, 4),
        "da_fy25": rf(cf["FY25"]["da_total"] / E8, 4),
        "da_25h1": rf(cf["25H1"]["da_total"] / E8, 4),
        "da_26h1": rf(cf["26H1"]["da_total"] / E8, 4),
        "ebitda_fy23": rf(ebitda_fy23 / E8, 4),
        "ebitda_fy24": rf(ebitda_fy24 / E8, 4),
        "ebitda_fy25": rf(ebitda_fy25 / E8, 4),
        "ebitda_26h1": rf(ebitda_26h1 / E8, 4),
        "ebitda_26h1_ann": rf(ebitda_26h1_ann / E8, 4),
        "cap_int_fy24": rf(cf["FY24"]["cap_int"] / E8, 4),
        "cap_int_fy25": rf(cf["FY25"]["cap_int"] / E8, 4),
        "cap_int_26h1": rf(cf["26H1"]["cap_int"] / E8, 4),
        "cap_int_26h1_yoy_pct": rf(cap_int_h1_yoy, 2),
        "gross_int_fy25": rf(gross_int_25 / E8, 4),
        "gross_int_26h1": rf(gross_int_26h1 / E8, 4),
        "gross_int_26h1_ann": rf(gross_int_26h1_ann / E8, 4),
    },
    "valuation_1223": {
        "bvps_26q3": rf(bvps_26q3, 4),
        "bvps_25ye_orig": rf(bvps_25ye_orig, 4),
        "bvps_2601_rest": rf(bvps_2601_rest, 4),
        "pb_26q3": rf(pb_26q3, 4),
        "pb_25ye_orig": rf(pb_25ye_orig, 4),
        "pe_fy25": rf(pe_fy25, 2),
        "pe_fy25_non_gaap": rf(pe_fy25_ng, 2),
        "pe_ttm_mixed": rf(pe_ttm_mixed, 2),
        "pe_ttm_mixed_non_gaap": rf(pe_ttm_mixed_ng, 2),
        "pe_ttm_unrest_base": rf(pe_ttm_unrest, 2),
        "roe_fy25_pct": rf(roe_fy25, 2),
        "roe_ttm_mixed_pct": rf(roe_ttm_mixed, 2),
        "roe_ttm_non_gaap_pct": rf(roe_ttm_ng, 2),
        "dps_fy25": rf(dps_fy25, 3),
        "div_total_fy25_yi": rf(fy25_div_declared / E8, 4),
        "div_yield_fy25_pct": rf(div_yield_fy25, 2),
        "payout_fy25_pct": rf(payout_fy25, 2),
        "pb_roe_implied_pct": pb_roe,
        "ev_book_cash_yi": rf(ev_book_cash / E8, 4),
        "ev_free_cash_yi": rf(ev_free_cash / E8, 4),
        "ev_to_mv_free": rf(ev_to_mv_free, 2),
        "ev_ebitda_fy25_book": rf(ev_ebitda_fy25_book, 2),
        "ev_ebitda_fy25_free": rf(ev_ebitda_fy25_free, 2),
        "ev_ebitda_26h1ann_free": rf(ev_ebitda_26h1ann_free, 2),
    },
    "matrices": {
        "matrix_a_trad_vs_new": matrix_a,
        "matrix_b_methanol_option": matrix_b,
    },
    "governance_and_chips": {
        "ctrl_shares": int(h_ctrl_tot),
        "ctrl_pct": rf(ctrl_pct, 2),
        "pledged_shares": int(pl_tot),
        "pledged_of_held_pct": rf(pl_of_held_pct, 2),
        "pledged_of_total_pct": rf(pl_of_total_pct, 2),
        "nantong_kunde_pledge_pct": rf(kd_pl_pct, 2),
        "pledge_debt_6m_yi": 2.80,
        "pledge_debt_12m_yi": 5.50,
        "inc_2025_avg_px": rf(inc_2025_avg, 4),
        "inc_2025_loss_pct": rf(inc_2025_loss_pct, 2),
        "inc_2026_avg_px": rf(inc_2026_avg, 4),
        "inc_2026_loss_pct": rf(inc_2026_loss_pct, 2),
        "pingan_sold_total_shares": int(pa_sold_tot),
        "pingan_remain_shares": int(pa_remain),
        "pingan_init_pct": rf(pa_init_pct, 2),
        "top10_credit_shares": int(credit_shares_top10),
        "top10_credit_pct_total": rf(credit_pct_total, 2),
        "guar_total_yi": float(guar_total_yi),
        "guar_to_25ye_total_eq_pct": rf(guar_to_25ye_total_eq, 2),
        "guar_to_25ye_eq_pct": rf(guar_to_25ye_eq, 2),
        "guar_to_26q3_eq_pct": rf(guar_to_26q3_eq, 2),
        "agm2025_guar_small_opp_pct": rf(agm_154b_guar_opp, 2),
        "holders_26q1": 76462,
        "holders_26q3": 57333,
    },
    "operations": ops,
    "peers_snapshot_1223": peers_raw,
    "checks": checks,
}

out_path = Path(__file__).parent / "中国天楹_立项复算_20261224.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"Assertions: {passed}/{passed+failed} PASSED, {failed} FAILED")
print(f"MV={rf(mv_yi,4)}亿, BVPS={rf(bvps_26q3,4)}, PB={rf(pb_26q3,4)}x, PE_FY25={rf(pe_fy25,2)}x, PE_TTM_mixed={rf(pe_ttm_mixed,2)}x, PE_TTM_ng={rf(pe_ttm_mixed_ng,2)}x")
print(f"EV_free={rf(ev_free_cash/E8,4)}亿 ({rf(ev_to_mv_free,2)}x MV), EBITDA_FY25={rf(ebitda_fy25/E8,4)}亿, EV/EBITDA={rf(ev_ebitda_fy25_free,2)}x")
print(f"26Q3 debt_full={rf(debt_26q3_full/E8,4)}亿, net_debt_free={rf((debt_26q3_full-bs['26Q3']['cash_free'])/E8,4)}亿, cash/ST_free={rf(bs['26Q3']['cash_free']/(bs['26Q3']['st_debt']+bs['26Q3']['cur_lt']),2)}x")
print(f"26H1 grav={rf(grav_26h1/E8,4)}亿 ({rf(grav_26h1_share,2)}%), h2={rf(h2_26h1/E8,4)}亿 ({rf(h2_26h1_share,2)}%)")
print(f"FY25 FCF={rf(fcf_fy25/E8,4)}亿, TrueFCFE~{rf(fy25_true_fcfe/E8,4)}亿, TTM_OCF={rf(ttm_ocf/E8,4)}亿, TTM_Capex={rf(ttm_capex/E8,4)}亿, TTM_FCF={rf(fcf_ttm/E8,4)}亿")
print(f"Inc2026 avg={rf(inc_2026_avg,4)} (loss {rf(inc_2026_loss_pct,2)}%), Inc2025 avg={rf(inc_2025_avg,4)} (loss {rf(inc_2025_loss_pct,2)}%)")
print(f"Saved: {out_path}")
if failed > 0:
    raise SystemExit(1)
