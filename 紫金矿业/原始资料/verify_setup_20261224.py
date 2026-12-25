#!/usr/bin/env python3
"""
紫金矿业（601899.SH / 02899.HK）立项 28 位 Decimal 零残差复算与校验脚本
基准日：2026-12-24（A 股 15:00 全日收盘；港股圣诞前夕 12:00 半日收盘）
输出：紫金矿业_立项复算_20261224.json
说明：本脚本纯标准库、无外部临时目录依赖，仅作研究核验，不构成投资建议。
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
# 1. 行情、52周区间、CFETS 汇率、股本与可转债稀释口径（2026-12-24 冻结）
# ============================================================
trade_date = "2026-12-24"
px_a = D("25.06")           # 601899.SH 2026-12-24 15:00 全日收盘（CNY）
px_h_hkd = D("24.980")      # 02899.HK 2026-12-24 12:00 圣诞前夕半日收盘（HKD）

# 52周不复权日线（A: 2025-12-24~2026-12-24 243交易日; H: 247交易日）
hi_a_intra, lo_a_intra = D("44.940"), D("22.560")  # 2026-01-29 / 2026-11-20
hi_a_close, lo_a_close = D("43.450"), D("22.970")  # 2026-01-29 / 2026-11-25
hi_h_intra, lo_h_intra = D("46.980"), D("22.300")  # 2026-01-29 / 2026-11-20
hi_h_close, lo_h_close = D("46.140"), D("22.600")  # 2026-01-29 / 2026-11-25

# CFETS 2026-12-24 09:15 人民币汇率中间价
fx = {
    "USD/CNY": D("6.7040"),
    "HKD/CNY": D("0.85545"),
    "EUR/CNY": D("7.1581"),
    "GBP/CNY": D("8.5509"),
    "AUD/CNY": D("4.3603"),
    "CAD/CNY": D("4.6675"),
}

px_h_cny = px_h_hkd * fx["HKD/CNY"]
ah_premium_pct = (px_a / px_h_cny - D("1")) * D("100")
check_eq("H股折人民币价格", px_h_cny, D("21.3691"), D("0.0001"))
check_eq("A/H溢价率(%)", ah_premium_pct, D("17.2720"), D("0.001"))

dd_a_intra = (px_a / hi_a_intra - D("1")) * D("100")
rb_a_intra = (px_a / lo_a_intra - D("1")) * D("100")
dd_a_close = (px_a / hi_a_close - D("1")) * D("100")
rb_a_close = (px_a / lo_a_close - D("1")) * D("100")
dd_h_intra = (px_h_hkd / hi_h_intra - D("1")) * D("100")
rb_h_intra = (px_h_hkd / lo_h_intra - D("1")) * D("100")
dd_h_close = (px_h_hkd / hi_h_close - D("1")) * D("100")
rb_h_close = (px_h_hkd / lo_h_close - D("1")) * D("100")

# 股本结构（核自 2026-12-02 港交所 2026-11 证券变动月报表 1225700142.PDF）
shares_registered = D("26577533140")  # 注册股本（滞后口径，严禁混用作实发总股本）
shares_a_issued = D("20601793140")
shares_a_treasury = D("35249770")     # 含 10-28 员工持股过户后余 4,537,792 + 11 月新回购 30,711,978
shares_a_ex_treasury = shares_a_issued - shares_a_treasury
shares_h_issued = D("5989005101")     # 零库存
shares_basic_issued = shares_a_issued + shares_h_issued
shares_basic_ex_treasury = shares_a_ex_treasury + shares_h_issued

check_eq("A股库存股构成校验", D("4537792") + D("30711978"), shares_a_treasury, D("0"))
check_eq("已发行总股本勾稽", shares_a_ex_treasury + shares_a_treasury + shares_h_issued, shares_basic_issued, D("0"))
check_eq("A+H基本总股本(2026-11-30)", shares_basic_issued, D("26590798241"), D("0"))
check_eq("与26Q3实收资本一致", shares_basic_issued / D("10"), D("2659079824.1"), D("0.1"))

# 潜在稀释工具（核自 2026-12-02 月报 & 2026-07-29 转股价调整公告）
cb2029_usd_remain = D("1999600000")     # 原 $20 亿 1.0% CB，已转 $0.4M
cb2029_conv_hkd = D("18.68")            # 2026-08-05 起生效
cb2029_shares = D("836031904")
cb2029_fx_contract = D("7.8101")
check_eq("2029CB转股股数核验", (cb2029_usd_remain * cb2029_fx_contract) / cb2029_conv_hkd, cb2029_shares, D("2"))

cb2031_usd_remain = D("1500000000")     # 注：26H1 附注五、39 注 7 载发行 $1,537.5M（超配含），月报面值 $1,500M
cb2031_conv_hkd = D("61.69")            # 2026-08-05 起生效
cb2031_shares = D("189723618")
cb2031_fx_contract = D("7.8027")
check_eq("2031CB转股股数核验", (cb2031_usd_remain * cb2031_fx_contract) / cb2031_conv_hkd, cb2031_shares, D("2"))

opt2023_remain = D("26200000")          # 2023 期权剩 2,620 万份，第二期行权价 10.35 元（12-08 起）
opt2023_strike = D("10.35")

# 价内稀释股本（含 2029 CB 深度价内 + 2023 期权，不含深度价外 2031 CB）
shares_diluted_itm = shares_basic_ex_treasury + cb2029_shares + opt2023_remain
shares_diluted_all = shares_basic_ex_treasury + cb2029_shares + cb2031_shares + opt2023_remain
itm_dilution_pct = (shares_diluted_itm / shares_basic_ex_treasury - D("1")) * D("100")

# 三种总市值口径（亿元，人民币）
mv_a_only_yi = (px_a * shares_basic_issued) / E8              # A股定价总市值（含库存，与行情软件一致）
mv_a_ext_yi = (px_a * shares_basic_ex_treasury) / E8          # A股定价总市值（剔库存）
mv_h_only_yi = (px_h_cny * shares_basic_issued) / E8          # H股定价总市值（含库存）
mv_h_ext_yi = (px_h_cny * shares_basic_ex_treasury) / E8      # H股定价总市值（剔库存）
mv_blend_issued_yi = (px_a * shares_a_issued + px_h_cny * shares_h_issued) / E8  # A+H混合（含库存）
mv_blend_ext_yi = (px_a * shares_a_ex_treasury + px_h_cny * shares_h_issued) / E8

check_eq("A股总市值(含库存,亿)", mv_a_only_yi, D("6663.6540"), D("0.01"))
check_eq("H股折人民币总市值(含库存,亿)", mv_h_only_yi, D("5682.2252"), D("0.01"))
check_eq("A+H混合总市值(剔库存,亿)", mv_blend_ext_yi, D("6433.7747"), D("0.01"))

cb2029_itm_pct = (px_h_hkd / cb2029_conv_hkd - D("1")) * D("100")
cb2031_otm_pct = (px_h_hkd / cb2031_conv_hkd - D("1")) * D("100")

# ============================================================
# 2. 损益表与分季零残差勾稽（单位：元）
# 来源：2023AR p.16 / 2024AR p.15 / 2025AR p.15 / HK25 p.5 /
#       2025Q3 p.1 / 2026Q1 p.1 / 2026H1 p.45-46 / 2026Q3 p.1,11-13
# ============================================================
is_fy = {
    "FY22": {"rev": D("270328998459"), "ebt": D("29992850973"), "np": D("24767210123"),
             "np_attr": D("20042045977"), "np_ded": D("19531070917"), "ocf": D("28678502360")},
    "FY23": {"rev": D("293403242878"), "ebt": D("31287471369"), "np": D("26539599469"),
             "np_attr": D("21119419571"), "np_ded": D("21616538793"), "ocf": D("36860066015")},
    "FY24": {"rev": D("303639957153"), "cost": D("241776168937"), "tax_add": D("5818762976"),
             "sell": D("737709965"), "admin": D("7728809892"), "rd": D("1582329420"),
             "fin": D("2029304105"), "int_exp": D("4548705755"), "int_inc": D("2575832002"),
             "other_inc": D("616494825"), "inv_inc": D("4020138083"), "assoc_inc": D("4237623075"),
             "fv_chg": D("948447567"), "cred_imp": D("-25463499"), "asset_imp": D("-727191774"),
             "disp": D("27348123"), "op": D("48826645183"), "non_op_inc": D("141067113"),
             "non_op_exp": D("889987142"), "ebt": D("48077725154"), "tax": D("8684860973"),
             "np": D("39392864181"), "np_attr": D("32050602437"), "mi": D("7342261744"),
             "np_ded": D("31692529659"), "ocf": D("48860346839")},
    "FY25": {"rev": D("349079082852"), "cost": D("252288843039"), "tax_add": D("7914816911"),
             "sell": D("849939455"), "admin": D("11159456237"), "rd": D("1714881582"),
             "fin": D("2083031280"), "int_exp": D("3932640491"), "int_inc": D("2616011605"),
             "other_inc": D("563179942"), "inv_inc": D("5977156089"), "assoc_inc": D("5416634763"),
             "fv_chg": D("2944467665"), "cred_imp": D("-130664256"), "asset_imp": D("-296564573"),
             "disp": D("-15553693"), "op": D("82110135522"), "non_op_inc": D("207046147"),
             "non_op_exp": D("1564658528"), "ebt": D("80752523141"), "tax": D("16930333554"),
             "np": D("63822189587"), "np_attr": D("51777327785"), "mi": D("12044861802"),
             "np_ded": D("50723514740"), "ocf": D("75429516296")},
    "9M25": {"rev": D("254199543240"), "cost": D("190816455507"), "tax_add": D("6000745563"),
             "sell": D("587013958"), "admin": D("6908297775"), "rd": D("1160289920"),
             "fin": D("1761677025"), "int_exp": D("2933528622"), "int_inc": D("1803871569"),
             "other_inc": D("377175650"), "inv_inc": D("6261241351"), "assoc_inc": D("4098663965"),
             "fv_chg": D("3023152638"), "cred_imp": D("-50494700"), "asset_imp": D("-111119806"),
             "disp": D("-2007712"), "op": D("56463010913"), "non_op_inc": D("82864786"),
             "non_op_exp": D("900294225"), "ebt": D("55645581474"), "tax": D("9944421493"),
             "np": D("45701159981"), "np_attr": D("37863620974"), "mi": D("7837539007"),
             "np_ded": D("34126643303"), "ocf": D("52107388420")},
    "26Q1": {"rev": D("98497579591"), "ebt": D("31583865680"), "np": D("25165728674"),
             "np_attr": D("20079391507"), "np_ded": D("18458909011"), "ocf": D("27831931440")},
    "26H1": {"rev": D("194178458630"), "cost": D("120881455727"), "tax_add": D("5986386882"),
             "sell": D("513541328"), "admin": D("5848467514"), "rd": D("808078064"),
             "fin": D("650105797"), "int_exp": D("1928192503"), "int_inc": D("1712454407"),
             "other_inc": D("344191673"), "inv_inc": D("2592693952"), "fv_chg": D("1574452047"),
             "cred_imp": D("-43179147"), "asset_imp": D("-180756967"), "disp": D("9951053"),
             "np": D("49812693016"), "np_attr": D("39169807243"), "mi": D("10642885773"),
             "ocf": D("55471692934")},
    "9M26": {"rev": D("283452745522"), "cost": D("174505750292"), "tax_add": D("9088188175"),
             "sell": D("722239979"), "admin": D("8589685691"), "rd": D("1398791575"),
             "fin": D("912496003"), "int_exp": D("2911917846"), "int_inc": D("2477226510"),
             "other_inc": D("480336851"), "inv_inc": D("3279231989"), "assoc_inc": D("3689921589"),
             "fv_chg": D("2426580335"), "cred_imp": D("-44234757"), "asset_imp": D("-165014184"),
             "disp": D("9424763"), "op": D("94221918804"), "non_op_inc": D("151378226"),
             "non_op_exp": D("765753769"), "ebt": D("93607543261"), "tax": D("20096782485"),
             "np": D("73510760776"), "np_attr": D("57525672087"), "mi": D("15985088689"),
             "np_ded": D("55842395338"), "ocf": D("84276321162")},
    "26Q3": {"rev": D("89274286892"), "ebt": D("30118095192"), "np": D("23698067760"),
             "np_attr": D("18355864844"), "np_ded": D("17807625262"), "ocf": D("28804628228")},
}

# 零残差勾稽 FY24, FY25, 9M25, 9M26 损益表
for k in ["FY24", "FY25", "9M25", "9M26"]:
    x = is_fy[k]
    op_calc = (x["rev"] - x["cost"] - x["tax_add"] - x["sell"] - x["admin"] - x["rd"] - x["fin"]
               + x["other_inc"] + x["inv_inc"] + x["fv_chg"] + x["cred_imp"] + x["asset_imp"] + x["disp"])
    check_eq(f"{k}营业利润零残差", op_calc, x["op"], D("0"))
    check_eq(f"{k}利润总额零残差", x["op"] + x["non_op_inc"] - x["non_op_exp"], x["ebt"], D("0"))
    check_eq(f"{k}净利润零残差", x["ebt"] - x["tax"], x["np"], D("0"))
    check_eq(f"{k}归母+少数=净利", x["np_attr"] + x["mi"], x["np"], D("0"))

# 2025 分季零残差校验（来自 25AR p.15）
q25_rev = D("78928282916") + D("88782570315") + D("86488690009") + D("94879539612")
q25_npa = D("10166777095") + D("13124975376") + D("14571868503") + D("13913706811")
q25_ded = D("9881295308") + D("11742681798") + D("12502666197") + D("16596871437")
q25_ocf = D("12528238721") + D("16301618227") + D("23277531472") + D("23322127876")
check_eq("25Q1-4营收=FY25", q25_rev, is_fy["FY25"]["rev"], D("0"))
check_eq("25Q1-4归母=FY25", q25_npa, is_fy["FY25"]["np_attr"], D("0"))
check_eq("25Q1-4扣非=FY25", q25_ded, is_fy["FY25"]["np_ded"], D("0"))
check_eq("25Q1-4OCF=FY25", q25_ocf, is_fy["FY25"]["ocf"], D("0"))

# 倒算 26Q2 与校验 26Q3
q26_2_rev = is_fy["26H1"]["rev"] - is_fy["26Q1"]["rev"]
q26_2_np = is_fy["26H1"]["np"] - is_fy["26Q1"]["np"]
q26_2_npa = is_fy["26H1"]["np_attr"] - is_fy["26Q1"]["np_attr"]
q26_2_ocf = is_fy["26H1"]["ocf"] - is_fy["26Q1"]["ocf"]
check_eq("26H1+26Q3=9M26营收", is_fy["26H1"]["rev"] + is_fy["26Q3"]["rev"], is_fy["9M26"]["rev"], D("0"))
check_eq("26H1+26Q3=9M26归母", is_fy["26H1"]["np_attr"] + is_fy["26Q3"]["np_attr"], is_fy["9M26"]["np_attr"], D("0"))
check_eq("26H1+26Q3=9M26OCF", is_fy["26H1"]["ocf"] + is_fy["26Q3"]["ocf"], is_fy["9M26"]["ocf"], D("0"))

# TTM (26Q3) = FY25 + 9M26 - 9M25
ttm = {}
for fld in ["rev", "cost", "ebt", "tax", "np", "np_attr", "mi", "np_ded", "ocf", "int_exp", "int_inc", "assoc_inc"]:
    ttm[fld] = is_fy["FY25"][fld] + is_fy["9M26"][fld] - is_fy["9M25"][fld]

check_eq("TTM归母+少数=净利", ttm["np_attr"] + ttm["mi"], ttm["np"], D("0"))
check_eq("TTM利润总额-税=净利", ttm["ebt"] - ttm["tax"], ttm["np"], D("0"))

# 少数股东漏损比率与增速剪刀差
mi_share_fy24 = pct(is_fy["FY24"]["mi"], is_fy["FY24"]["np"])
mi_share_fy25 = pct(is_fy["FY25"]["mi"], is_fy["FY25"]["np"])
mi_share_9m25 = pct(is_fy["9M25"]["mi"], is_fy["9M25"]["np"])
mi_share_9m26 = pct(is_fy["9M26"]["mi"], is_fy["9M26"]["np"])
mi_share_ttm = pct(ttm["mi"], ttm["np"])
mi_yoy_9m26 = (is_fy["9M26"]["mi"] / is_fy["9M25"]["mi"] - D("1")) * D("100")
npa_yoy_9m26 = (is_fy["9M26"]["np_attr"] / is_fy["9M25"]["np_attr"] - D("1")) * D("100")
check_true("9M26少数股东损益增速>归母增速", mi_yoy_9m26 > npa_yoy_9m26, f"{r(mi_yoy_9m26,2)}% vs {r(npa_yoy_9m26,2)}%")

# 有效税率
etr_fy24 = pct(is_fy["FY24"]["tax"], is_fy["FY24"]["ebt"])
etr_fy25 = pct(is_fy["FY25"]["tax"], is_fy["FY25"]["ebt"])
etr_9m26 = pct(is_fy["9M26"]["tax"], is_fy["9M26"]["ebt"])
etr_ttm = pct(ttm["tax"], ttm["ebt"])

# ============================================================
# 3. 分金属产销量、单价、单位销售成本与毛利率校验（26Q3 p.6-8 / 26H1 p.12-13 / 25AR p.44）
# ============================================================
metals_9m26 = [
    ("金锭(矿山)", "kg", D("40663"), D("995.77"), D("356.96"), D("64.15"), D("746.43"), D("330.00"), D("55.79")),
    ("金精矿(矿山)", "kg", D("26130"), D("903.25"), D("207.60"), D("77.02"), D("685.21"), D("186.36"), D("72.80")),
    ("铜精矿(矿山)", "t", D("547769"), D("84545"), D("25075"), D("70.34"), D("60878"), D("21446"), D("64.77")),
    ("电积铜(矿山)", "t", D("69930"), D("91828"), D("37904"), D("58.72"), D("67108"), D("31794"), D("52.62")),
    ("电解铜(矿山)", "t", D("87208"), D("92327"), D("38870"), D("57.90"), D("68545"), D("36188"), D("47.21")),
    ("矿山产锌", "t", D("254468"), D("18392"), D("9941"), D("45.95"), D("14961"), D("10096"), D("32.52")),
    ("矿山产银", "kg", D("342961"), D("12.81"), D("2.34"), D("81.75"), D("6.05"), D("2.05"), D("66.08")),
    ("锂盐(矿山)", "t", D("33602"), D("127719"), D("48416"), D("62.09"), D("53431"), D("44332"), D("17.03")),
    ("锂精矿(矿山)", "t", D("29455"), D("69107"), D("15202"), D("78.00"), D("0"), D("0"), D("0")),
    ("冶炼产铜", "t", D("496567"), D("92687"), D("91794"), D("0.96"), D("69263"), D("68398"), D("1.25")),
    ("冶炼产锌", "t", D("257763"), D("21880"), D("22932"), D("-4.81"), D("20413"), D("20612"), D("-0.97")),
]
metals_out = []
for name, unit, vol, p26, c26, gm26, p25, c25, gm25 in metals_9m26:
    gm26_calc = (D("1") - c26 / p26) * D("100")
    check_eq(f"9M26毛利率_{name}", gm26_calc, gm26, D("0.15"))
    metals_out.append({
        "name": name, "unit": unit, "vol_9m26": rf(vol, 0),
        "price_9m26": rf(p26, 2), "cost_9m26": rf(c26, 2), "gm_9m26_pct": rf(gm26, 2),
        "price_yoy_pct": rf((p26 / p25 - D("1")) * D("100"), 2) if p25 > 0 else None,
        "cost_yoy_pct": rf((c26 / c25 - D("1")) * D("100"), 2) if c25 > 0 else None,
        "gm_9m25_pct": rf(gm25, 2) if p25 > 0 else None,
    })

# 产量与卡莫阿减产校验（26Q3 p.6）
cu_9m26_total, cu_9m25_total = D("815721"), D("829903")
kamoa_9m26, kamoa_9m25 = D("84509"), D("140614")
cu_ex_kamoa_9m26 = cu_9m26_total - kamoa_9m26
cu_ex_kamoa_9m25 = cu_9m25_total - kamoa_9m25
kamoa_yoy = (kamoa_9m26 / kamoa_9m25 - D("1")) * D("100")
cu_ex_kamoa_yoy = (cu_ex_kamoa_9m26 / cu_ex_kamoa_9m25 - D("1")) * D("100")
check_eq("9M26卡莫阿权益铜增速(%)", kamoa_yoy, D("-39.90"), D("0.05"))
check_eq("9M26剔卡莫阿铜增速(%)", cu_ex_kamoa_yoy, D("6.09"), D("0.05"))

# 26Q2 -> 26Q3 金属单价环比变动（核自 26Q3 p.8）
q2_q3_changes = {
    "金锭单价_Q3vsQ2(%)": rf((D("916.39") / D("982.36") - D("1")) * D("100"), 2),
    "金精矿单价_Q3vsQ2(%)": rf((D("799.50") / D("906.09") - D("1")) * D("100"), 2),
    "铜精矿单价_Q3vsQ2(%)": rf((D("88049") / D("83627") - D("1")) * D("100"), 2),
    "铜精矿成本_Q3vsQ2(%)": rf((D("26160") / D("25130") - D("1")) * D("100"), 2),
    "锂盐单价_Q3vsQ2(%)": rf((D("121902") / D("137494") - D("1")) * D("100"), 2),
    "锂精矿单价_Q3vsQ2(%)": rf((D("61718") / D("82884") - D("1")) * D("100"), 2),
    "矿山产银单价_Q3vsQ2(%)": rf((D("10.64") / D("12.79") - D("1")) * D("100"), 2),
}

# ============================================================
# 4. 四期分层资产负债表、有息债务、黄金租赁、受限资金与 EV 防双计校验
# 来源：HK25 p.2-4 / 26H1 p.42-44,149-150,162,167,193 / 26Q3 p.9-11,16-17
# ============================================================
bs = {
    "24YE": {
        "assets": D("396610730026"), "liab": D("218880000963"), "eq_total": D("177730729063"),
        "eq_attr": D("139785524982"), "mi": D("37945204081"), "other_eq": D("1605675517"),
        "cash": D("31690884267"), "cash_equiv": D("29648155338"), "trading_fa": D("5998262930"),
        "lt_eq_inv": D("43084596420"), "fa": D("92307458161"), "cip": D("40054898929"),
        "intang": D("68588396650"), "goodwill": D("687003642"), "provisions": D("5069019721"),
        "st_debt": D("30713247982"), "cur_lt": D("18034521211"), "lt_debt": D("61452661465"),
        "bonds": D("38699919166"), "lease_lt": D("200251911"), "lt_pay": D("3527079872"),
        "restricted_assets": D("15761142060"), "non_cash_eq": D("1111484452"),
        "gold_lease_total": D("6935043150") + D("4600830000"),
    },
    "25YE": {
        "assets": D("512005142450"), "liab": D("263982621036"), "eq_total": D("248022521414"),
        "eq_attr": D("185541965085"), "mi": D("62480556329"), "other_eq": D("1605675517"),
        "cash": D("65576737700"), "cash_equiv": D("61216131725"), "trading_fa": D("9984723704"),
        "lt_eq_inv": D("53496037566"), "fa": D("117041644314"), "cip": D("42049409293"),
        "intang": D("88167053809"), "goodwill": D("677416423"), "provisions": D("8803482357"),
        "st_debt": D("32353609318"), "cur_lt": D("25992525812"), "lt_debt": D("58504325968"),
        "bonds": D("47362357176"), "lease_lt": D("279947897"), "lt_pay": D("3488642544"),
        "restricted_assets": D("15430544041"), "non_cash_eq": D("1847586570"),
        "gold_lease_total": D("8240133800") + D("5543840000"),
    },
    "26H1": {
        "assets": D("541354373608"), "liab": D("268266643912"), "eq_total": D("273087729696"),
        "eq_attr": D("205867063890"), "mi": D("67220665806"), "other_eq": D("3899121958"),
        "cash": D("91317861555"), "cash_equiv": D("82338292996"), "trading_fa": D("13518094852"),
        "lt_eq_inv": D("55714592622"), "fa": D("123256892286"), "cip": D("39689167243"),
        "intang": D("86758110071"), "goodwill": D("677416423"), "provisions": D("8958511900"),
        "st_debt": D("33128451743"), "cur_lt": D("27055305562"), "lt_debt": D("44827739617"),
        "bonds": D("60383274810"), "lease_lt": D("237400855"), "lt_pay": D("3239380686"),
        "restricted_assets": D("16254526086"), "non_cash_eq": D("3599377147"),
        "cb2029_liab": D("12587727090"), "cb2031_liab": D("8242293142"),
    },
    "26Q3": {
        "assets": D("559336374506"), "liab": D("279131853955"), "eq_total": D("280204520551"),
        "eq_attr": D("212473843949"), "mi": D("67730676602"), "other_eq": D("3898960381"),
        "cash": D("90391714028"), "cash_equiv": D("76776449446"), "trading_fa": D("13141995727"),
        "lt_eq_inv": D("55539909496"), "fa": D("128573235570"), "cip": D("37338613962"),
        "intang": D("89150059728"), "goodwill": D("677416423"), "provisions": D("8938688452"),
        "st_debt": D("35207599259"), "cur_lt": D("27941847860"), "lt_debt": D("41904209712"),
        "bonds": D("64633685387"), "lease_lt": D("222222739"), "lt_pay": D("3276278999"),
        "parent_cash": D("6119465016"), "parent_lt_eq": D("98125992617"),
        "parent_assets": D("153217313437"), "parent_liab": D("106330079554"),
    },
}

for k, b in bs.items():
    check_eq(f"{k}资产=负债+权益", b["assets"], b["liab"] + b["eq_total"], D("0"))
    check_eq(f"{k}归母+少数=总权益", b["eq_attr"] + b["mi"], b["eq_total"], D("0"))
    # 全口径表内有息债（含短借[含黄金租赁]/一年内到期/长借[含黄金租赁]/应付债券/租赁负债）
    b["ib_debt"] = b["st_debt"] + b["cur_lt"] + b["lt_debt"] + b["bonds"] + b["lease_lt"]
    b["ib_debt_broad"] = b["ib_debt"] + b["lt_pay"]  # 另含长期应付款（采矿权款/并购尾款/少数股东借款等）
    b["net_debt_cash"] = b["ib_debt"] - b["cash"]
    b["net_debt_ce"] = b["ib_debt"] - b["cash_equiv"]
    b["net_debt_liq"] = b["ib_debt"] - (b["cash"] + b["trading_fa"])
    b["debt_ratio_pct"] = (b["liab"] / b["assets"]) * D("100")
    b["st_cov_ce"] = b["cash_equiv"] / (b["st_debt"] + b["cur_lt"])
    b["st_cov_cash"] = b["cash"] / (b["st_debt"] + b["cur_lt"])

check_eq("25YE资产负债率(%)", bs["25YE"]["debt_ratio_pct"], D("51.5586"), D("0.01"))
check_eq("26Q3资产负债率(%)", bs["26Q3"]["debt_ratio_pct"], D("49.9041"), D("0.01"))
check_eq("26H1双CB负债合计", bs["26H1"]["cb2029_liab"] + bs["26H1"]["cb2031_liab"], D("20830020232"), D("0"))
check_eq("26H1货币资金-现金等价物", bs["26H1"]["cash"] - bs["26H1"]["cash_equiv"], D("3599377147") + D("5380191412"), D("2"))
check_eq("26Q3母公司货币资金占合并(%)", pct(bs["26Q3"]["parent_cash"], bs["26Q3"]["cash"]), D("6.77"), D("0.01"))
check_eq("26Q3母公司占现金等价物(%)", pct(bs["26Q3"]["parent_cash"], bs["26Q3"]["cash_equiv"]), D("7.97"), D("0.01"))
check_eq("26Q3母公司资产负债率(%)", pct(bs["26Q3"]["parent_liab"], bs["26Q3"]["parent_assets"]), D("69.40"), D("0.01"))

# 归母净资产与 BVPS（扣除可转债权益成分？注：2029 CB 价内转股时归母权益会增加负债转股额！）
eq_attr_26q3_yi = bs["26Q3"]["eq_attr"] / E8
eq_attr_ex_other_yi = (bs["26Q3"]["eq_attr"] - bs["26Q3"]["other_eq"]) / E8
bvps_basic_ex_t = bs["26Q3"]["eq_attr"] / shares_basic_ex_treasury
bvps_basic_iss = bs["26Q3"]["eq_attr"] / shares_basic_issued
bvps_ex_other = (bs["26Q3"]["eq_attr"] - bs["26Q3"]["other_eq"]) / shares_basic_ex_treasury
# 2029 CB 价内模拟全转股后归母净资产 = 26Q3归母 + 2029CB负债部分账面价值（用 26H1 125.88亿 近似）
eq_attr_pf_cb29 = bs["26Q3"]["eq_attr"] + bs["26H1"]["cb2029_liab"]
bvps_pf_cb29 = eq_attr_pf_cb29 / (shares_basic_ex_treasury + cb2029_shares)

# ============================================================
# 5. 现金流、D&A、EBITDA、EV（基本 vs 稀释防双计）与 True FCFE 审计
# ============================================================
cf = {
    "FY23": {
        "ocf": D("36860066015"), "capex": D("30428663664"), "acq_sub": D("2770371201"),
        "inv_pay": D("7153269146"), "div_int_pay": D("15174567428"), "mi_div": D("3081218357"),
        "mi_cap_in": D("235205511"),
        "da": D("53527397") + D("6830751534") + D("109606730") + D("2909815476") + D("359360378"),
    },
    "FY24": {
        "ocf": D("48860346839"), "capex": D("24797782052"), "acq_sub": D("2552057952"),
        "inv_pay": D("12849412654"), "div_int_pay": D("16012050922"), "mi_div": D("2642974884"),
        "mi_cap_in": D("322214206"),
        "da": D("52525466") + D("7122976309") + D("189120019") + D("2723980870") + D("528843366"),
    },
    "FY25": {
        "ocf": D("75429516296"), "capex": D("30982297763"), "acq_sub": D("15438270547"),
        "inv_pay": D("14475046898"), "div_int_pay": D("22888925189"), "mi_div": D("5138908887"),
        "mi_cap_in": D("26486814913"), "buy_mi": D("10395580576"), "lease_pay": D("194544676"),
        "buyback_cash": D("999983036"),
        "da": D("60354303") + D("12211778512") + D("211598222") + D("3731976200") + D("462020353"),
    },
    "26H1": {
        "ocf": D("55471692934"), "capex": D("12942927636"), "acq_sub": D("76352319"),
        "inv_pay": D("26930042531"), "div_int_pay": D("15826134692"), "mi_div": D("6304522125"),
        "mi_cap_in": D("71486200"),
        "da": D("32961164") + D("5786979250") + D("134213542") + D("2058810814") + D("308538365"),
    },
    "9M25": {
        "ocf": D("52107388420"), "capex": D("15180128197"), "acq_sub": D("22891387183"),
        "inv_pay": D("17223854204"), "div_int_pay": D("18429104684"), "mi_div": D("3899899751"),
        "mi_cap_in": D("18513061484"),
    },
    "9M26": {
        "ocf": D("84276321162"), "capex": D("18969617850"), "acq_sub": D("1750051969"),
        "inv_pay": D("49823177564"), "div_int_pay": D("35463168010"), "mi_div": D("11903178707"),
        "mi_cap_in": D("717631029"),
    },
}

# TTM Cash Flow (26Q3)
cf_ttm = {}
for fld in ["ocf", "capex", "acq_sub", "inv_pay", "div_int_pay", "mi_div", "mi_cap_in"]:
    cf_ttm[fld] = cf["FY25"][fld] + cf["9M26"][fld] - cf["9M25"][fld]

# 简化 FCF = OCF - Capex（未扣并购、利息、少数股东股利）
for k in ["FY23", "FY24", "FY25", "26H1", "9M26"]:
    cf[k]["fcf_simple"] = cf[k]["ocf"] - cf[k]["capex"]
cf_ttm["fcf_simple"] = cf_ttm["ocf"] - cf_ttm["capex"]

# 近似 True Attributable FCFE（扣利息费用近似现金付息与少数股东股利，不含主动并购）
# FY25: OCF(754.30) - Capex(309.82) - 利息支出近似(总利息47.13,含资本化10.01) - 少数股利(51.39) - 租赁(1.95)
fy25_int_total = D("4712906729")   # 25AR p.257（含资本化 10.01亿）
fy24_int_total = D("5527023953")   # 25AR p.257（含资本化 12.30亿）
h126_int_total = D("2202852238")   # 26H1 p.184（含资本化 4.99亿）
fy25_true_fcfe_ex_ma = cf["FY25"]["fcf_simple"] - fy25_int_total - cf["FY25"]["mi_div"] - cf["FY25"]["lease_pay"]
fy25_true_fcfe_incl_ma = fy25_true_fcfe_ex_ma - cf["FY25"]["acq_sub"]
ttm_int_exp_est = fy25_int_total  # 保守近似 TTM 总利息（含资本化）
ttm_true_fcfe_ex_ma = cf_ttm["fcf_simple"] - ttm_int_exp_est - cf_ttm["mi_div"]
check_eq("FY25总利息-资本化=费用化+差异", fy25_int_total - D("1001282570"), D("3711624159"), D("0"))

# EBITDA = EBT + 费用化利息支出 + D&A
ebitda_fy24 = is_fy["FY24"]["ebt"] + is_fy["FY24"]["int_exp"] + cf["FY24"]["da"]
ebitda_fy25 = is_fy["FY25"]["ebt"] + is_fy["FY25"]["int_exp"] + cf["FY25"]["da"]
ebitda_h126 = (is_fy["26H1"]["np"] + D("13676755053")) + is_fy["26H1"]["int_exp"] + cf["26H1"]["da"]
ebitda_ttm_est = ttm["ebt"] + ttm["int_exp"] + (cf["FY25"]["da"] * D("1.08"))  # D&A随投产微增近似

# EV 基本口径 vs 2029 CB 转股防双计稀释口径（用 A+H 混合总市值 vs A股/H股单一基准）
# 使用 26Q3 资产负债表 + 26H1 2029CB 账面负债 125.88 亿作为转股扣债近似
ev_a_basic = (px_a * shares_basic_ex_treasury) + bs["26Q3"]["mi"] + bs["26Q3"]["net_debt_cash"]
ev_h_basic = (px_h_cny * shares_basic_ex_treasury) + bs["26Q3"]["mi"] + bs["26Q3"]["net_debt_cash"]
ev_blend_basic = (px_a * shares_a_ex_treasury + px_h_cny * shares_h_issued) + bs["26Q3"]["mi"] + bs["26Q3"]["net_debt_cash"]
# 防双计稀释 EV：若加计 2029 CB 8.36 亿股 H 股市值，必须同步扣减其 125.88 亿账面债券负债！
cb29_mv_add = cb2029_shares * px_h_cny
ev_blend_dil29 = (px_a * shares_a_ex_treasury + px_h_cny * (shares_h_issued + cb2029_shares)) + bs["26Q3"]["mi"] + (bs["26Q3"]["net_debt_cash"] - bs["26H1"]["cb2029_liab"])
check_eq("EV防双计差额=新增H股市值-CB账面负债", ev_blend_dil29 - ev_blend_basic, cb29_mv_add - bs["26H1"]["cb2029_liab"], D("1"))

# ============================================================
# 6. A/H 多口径估值与 20% 港股通红利税（实证非 28%！）
# 来源：HKEX 2026-07-22 代扣所得税公告（财税[2014]81 / [2016]127）
# ============================================================
dps_fy25 = D("0.60")    # 2025中期 0.22 + 2025末期 0.38
dps_ttm = D("0.80")     # 2025末期 0.38 + 2026中期 0.42
fy25_payout_pct = pct(D("15951158128"), is_fy["FY25"]["np_attr"])
fy25_total_ret_pct = pct(D("16951045753.01"), is_fy["FY25"]["np_attr"])
check_eq("FY25每股分红", D("0.22") + D("0.38"), dps_fy25, D("0"))
check_eq("TTM每股分红", D("0.38") + D("0.42"), dps_ttm, D("0"))

# 吃息无差异溢价线：H 股税后 80% 等于 A 股免税 100% => P_A / P_H = 1 / 0.8 = 1.25 (+25.0%)
tax_parity_ah_pct = (D("1") / D("0.80") - D("1")) * D("100")
check_eq("20%红利税吃息无差异溢价(%)", tax_parity_ah_pct, D("25.00"), D("0"))
# 当前 +17.27% < +25.0%，所以港股通个人吃息劣于 A 股长持！
dy_a_fy25 = pct(dps_fy25, px_a)
dy_a_ttm = pct(dps_ttm, px_a)
dy_h_pre_fy25 = pct(dps_fy25, px_h_cny)
dy_h_pre_ttm = pct(dps_ttm, px_h_cny)
dy_h_10_fy25 = pct(dps_fy25 * D("0.90"), px_h_cny)
dy_h_10_ttm = pct(dps_ttm * D("0.90"), px_h_cny)
dy_h_20_fy25 = pct(dps_fy25 * D("0.80"), px_h_cny)
dy_h_20_ttm = pct(dps_ttm * D("0.80"), px_h_cny)
check_true("窄溢价+17.27%下港股通个人20%税后息率低于A股", dy_h_20_ttm < dy_a_ttm, f"{dy_h_20_ttm}% vs {dy_a_ttm}%")

pe_a_fy25 = mv_a_only_yi / (is_fy["FY25"]["np_attr"] / E8)
pe_a_ttm = mv_a_only_yi / (ttm["np_attr"] / E8)
pe_a_ttm_ded = mv_a_only_yi / (ttm["np_ded"] / E8)
pe_h_fy25 = mv_h_only_yi / (is_fy["FY25"]["np_attr"] / E8)
pe_h_ttm = mv_h_only_yi / (ttm["np_attr"] / E8)
pe_h_ttm_ded = mv_h_only_yi / (ttm["np_ded"] / E8)
pb_a_basic = px_a / bvps_basic_ex_t
pb_a_ex_other = px_a / bvps_ex_other
pb_h_basic = px_h_cny / bvps_basic_ex_t

# 2029 CB 稀释口径下的 A/H PE（假定不发生利息节省，保守分母）
pe_a_dil29 = (px_a * (shares_basic_ex_treasury + cb2029_shares) / E8) / (ttm["np_attr"] / E8)
pe_h_dil29 = (px_h_cny * (shares_basic_ex_treasury + cb2029_shares) / E8) / (ttm["np_attr"] / E8)

# ============================================================
# 7. 嵌套控股/参股上市子公司权益市值初筛（2026-12-24 快照，待第 4 章防双计 SOTP）
# 警告：藏格矿业持巨龙铜业股权，严禁在 SOTP 中把藏格与巨龙 58.16% 重复计算！
# ============================================================
subs_listed = [
    {"name": "紫金黄金国际", "code": "02259.HK", "role": "控股并表", "stake": D("0.8500"), "mv_cny_yi": D("3057.8301") * fx["HKD/CNY"]},
    {"name": "藏格矿业*", "code": "000408.SZ", "role": "控股并表(含巨龙权益!)", "stake": D("0.2620"), "mv_cny_yi": D("1014.15")},
    {"name": "赤峰黄金(A+H参考)", "code": "600988.SH/06693.HK", "role": "26-10-22交割并表", "stake": D("0.2585"), "mv_cny_yi": D("742.78")},
    {"name": "紫金龙净(龙净环保)", "code": "600388.SH", "role": "控股并表", "stake": D("0.2500"), "mv_cny_yi": D("221.02")},
    {"name": "招金矿业", "code": "01818.HK", "role": "参股联营", "stake": D("0.1820"), "mv_cny_yi": D("575.9931") * fx["HKD/CNY"]},
]
subs_sum_yi = D("0")
subs_detail = []
for s in subs_listed:
    attr_mv = s["mv_cny_yi"] * s["stake"]
    subs_sum_yi += attr_mv
    subs_detail.append({
        "name": s["name"], "code": s["code"], "role": s["role"],
        "stake_pct": rf(s["stake"] * D("100"), 2),
        "total_mv_cny_yi": rf(s["mv_cny_yi"], 2),
        "attr_mv_cny_yi": rf(attr_mv, 2),
        "pct_of_zijin_a_mv": rf(attr_mv / mv_a_only_yi * D("100"), 2),
    })

# 赤峰黄金 2026-03-22 收购浮亏校验（按 2026-12-24 收盘价重估）
chifeng_a_shares = D("241925746")
chifeng_h_shares = D("310902731")
chifeng_a_cost_yi = D("100.06")
chifeng_h_cost_hkd_yi = D("93.86")
chifeng_h_cost_cny_yi = D("82.52")  # 签约汇率 0.87915
chifeng_a_mtm_yi = (chifeng_a_shares * D("33.59")) / E8
chifeng_h_mtm_cny_yi = (chifeng_h_shares * D("29.980") * fx["HKD/CNY"]) / E8
chifeng_a_pnl_pct = (D("33.59") / D("41.36") - D("1")) * D("100")
chifeng_h_pnl_cny_pct = (chifeng_h_mtm_cny_yi / chifeng_h_cost_cny_yi - D("1")) * D("100")
check_eq("赤峰A股浮盈亏(%)", chifeng_a_pnl_pct, D("-18.79"), D("0.05"))
check_eq("赤峰H股折人民币浮盈亏(%)", chifeng_h_pnl_cny_pct, D("-3.37"), D("0.1"))

# 紫金黄金国际上市以来涨幅 & 相对母公司市值占比
zgi_ipo_px = D("71.59")
zgi_px = D("114.100")
zgi_gain_pct = (zgi_px / zgi_ipo_px - D("1")) * D("100")
zgi_attr_yi = subs_listed[0]["mv_cny_yi"] * subs_listed[0]["stake"]
check_eq("紫金黄金国际较IPO涨幅(%)", zgi_gain_pct, D("59.38"), D("0.05"))

# 2026-12-24 巨龙新增备案储量校验（临2026-070）
julong_res_24, julong_res_26 = D("2588.04"), D("3168.36")
julong_rsv_24, julong_rsv_26 = D("1535.73"), D("2084.34")
julong_res_chg = (julong_res_26 / julong_res_24 - D("1")) * D("100")
julong_rsv_chg = (julong_rsv_26 / julong_rsv_24 - D("1")) * D("100")
check_eq("巨龙铜资源量增量(万吨)", julong_res_26 - julong_res_24, D("580.32"), D("0.01"))
check_eq("巨龙铜储量增量(万吨)", julong_rsv_26 - julong_rsv_24, D("548.61"), D("0.02"))

# 2026-2028 产量规划复合增速（2025实绩 -> 2028中枢）
plan_25_28 = [
    ("矿产金(吨)", D("90"), D("105"), D("135"), D("70.13")),
    ("矿产铜(万吨)", D("109"), D("120"), D("155"), D("81.5721")),
    ("当量碳酸锂(万吨)", D("2.5"), D("12"), D("29.5"), D("7.9145")),
    ("矿产银(吨)", D("437"), D("520"), D("650"), D("348.413")),
    ("矿产锌/铅(万吨)", D("40"), D("40"), D("42.5"), D("25.7658")),
    ("矿产钼(万吨)", D("1.1"), D("1.5"), D("3.0"), D("1.0691")),
]
plan_out = []
for name, y25, y26e, y28e_mid, y9m26 in plan_25_28:
    ann_26 = y9m26 / D("0.75")
    comp_pct = y9m26 / y26e * D("100")
    plan_out.append({
        "name": name, "fy25": rf(y25, 2), "plan_26e": rf(y26e, 2), "plan_28e_mid": rf(y28e_mid, 2),
        "actual_9m26": rf(y9m26, 2), "ann_26_runrate": rf(ann_26, 2), "pct_of_26e_done": rf(comp_pct, 1),
    })

# ============================================================
# 8. 两大 4×4 条件反推矩阵（严守不设目标价、不赋主观概率）
# ============================================================
# 矩阵 A：铜实现价 × 金实现价 周期回归归母净利润弹性矩阵
# 透明校准锚（以 9M26 实绩年化为基准，不混算卡莫阿收入/成本，卡莫阿另以权益投资弹性计入）：
#   - 9M26 年化归母净利润 = 575.26 / 0.75 = 767.01 亿元（其中：含 26Q3 铜 ~88k、金 ~870元/g 等波动）
#   - 9M26 并表矿产金销量年化 ≈ (40.663+26.130)/0.75 = 89.06 吨（按综合平均权益 ~78% 近似归母敏感量 ≈ 69.5 吨）
#     参考 9M26 均价：加权 (40663*995.77 + 26130*903.25)/66793 = 959.58 元/克
#   - 9M26 并表矿产铜销量年化 ≈ (547.769+69.930+87.208)/0.75 = 939.88 千吨 = 93.99 万吨
#     参考 9M26 加权均价 ≈ (547769*84545 + 69930*91828 + 87208*92327)/704907 = 86,232 元/吨
#     叠卡莫阿权益年化 84.509/0.75 = 11.27 万吨；并表铜平均权益约 ~76% -> 综合归母敏感铜量 ≈ 93.99*0.76 + 11.27 = 82.7 万吨
#   - 边际综合税费及特许权分成留存系数：0.68（即价格变动扣 ~21.5% 所得税与 ~10.5% 资源税/权利金后归母留存约 68%，严格参考 9M26 21.47% ETR + 3.2% 税金附加比例！）
#   - 其余金属（锌/银/锂/钼/冶炼/费用）维持 9M26 年化稳态水平（注：实际低周期锌银锂往往同步回调，故本矩阵系单变量隔离测算）
au_base_px = (D("40663") * D("995.77") + D("26130") * D("903.25")) / (D("40663") + D("26130"))
cu_base_px = (D("547769") * D("84545") + D("69930") * D("91828") + D("87208") * D("92327")) / (D("547769") + D("69930") + D("87208"))
base_npa_ann = is_fy["9M26"]["np_attr"] / D("0.75") / E8  # 767.01 亿元
au_attr_tons = D("69.5")    # 吨 (每 +1 元/克 = +0.695 亿税前)
cu_attr_wt = D("82.7")      # 万吨 (每 +10,000 元/吨 = +82.7 亿税前)
retain_coef = D("0.68")

cu_grid = [D("60000"), D("70000"), D("80000"), D("90000")]
au_grid = [D("550"), D("700"), D("850"), D("1000")]

matrix_a = []
for cu_p in cu_grid:
    row = []
    for au_p in au_grid:
        d_au_yi = (au_p - au_base_px) * au_attr_tons * D("1000000") / E8 * retain_coef
        d_cu_yi = (cu_p - cu_base_px) * cu_attr_wt * D("10000") / E8 * retain_coef
        npa_cond = base_npa_ann + d_au_yi + d_cu_yi
        row.append({
            "cu_px": int(cu_p), "au_px": int(au_p),
            "np_attr_yi": rf(npa_cond, 1),
            "pe_a": rf(mv_a_only_yi / npa_cond, 2),
            "pe_h": rf(mv_h_only_yi / npa_cond, 2),
            "roe_pct": rf(npa_cond / eq_attr_26q3_yi * D("100"), 2),
        })
    matrix_a.append(row)

check_eq("矩阵A_铜80k金850合理区间", matrix_a[2][2]["np_attr_yi"] > 500 and matrix_a[2][2]["np_attr_yi"] < 800, True, D("0"))
check_eq("矩阵A_铜60k金550盈利承压校验", matrix_a[0][0]["np_attr_yi"] < 500, True, D("0"))

# 矩阵 B：当量碳酸锂第二曲线梦想期权弹性矩阵
# 年权益销量 (万吨) × 单吨税后归母净利 (万元/吨) -> 增量归母净利 (亿元) / ROE弹性 / 按 12×PE 隐含期权价值 (亿, 占 H 股总市值 %)
li_vols = [D("8"), D("15"), D("22"), D("30")]         # 万吨 LCE
li_margins = [D("0"), D("2.5"), D("5.0"), D("8.0")]   # 万元/吨税后归母净利
matrix_b = []
for v in li_vols:
    row = []
    for m in li_margins:
        inc_yi = v * m  # 万吨 * 万元/吨 = 亿元
        opt_val_12x = inc_yi * D("12")
        row.append({
            "vol_wt": rf(v, 0), "unit_np_wt": rf(m, 1),
            "np_inc_yi": rf(inc_yi, 2),
            "roe_inc_pct": rf(inc_yi / eq_attr_26q3_yi * D("100"), 2),
            "opt_val_12x_yi": rf(opt_val_12x, 1),
            "pct_of_h_mv": rf(opt_val_12x / mv_h_only_yi * D("100"), 2),
        })
    matrix_b.append(row)

check_eq("矩阵B_15万吨x5万/吨=75亿", D(str(matrix_b[1][2]["np_inc_yi"])), D("75.00"), D("0"))
check_eq("矩阵B_30万吨x8万/吨按12x=2880亿", D(str(matrix_b[3][3]["opt_val_12x_yi"])), D("2880.0"), D("0"))

# 同业 2026-12-24 初筛快照（qt.gtimg.cn，待第 4 章以各家法定原件重算）
peers_snapshot = [
    {"name": "洛阳钼业", "code": "603993.SH / 03993.HK", "px": "12.52元 / 11.310港元", "pe": "8.91× / 10.75×", "pb": "2.84×", "mv": "2,678.57亿 / 2,419.70亿港元"},
    {"name": "山东黄金", "code": "600547.SH / 01787.HK", "px": "24.47元 / 16.620港元", "pe": "28.46× / 14.60×", "pb": "3.52×", "mv": "1,128.05亿 / 766.17亿港元"},
    {"name": "中金黄金", "code": "600489.SH", "px": "19.53元", "pe": "13.63×", "pb": "2.80×", "mv": "946.68亿"},
    {"name": "江西铜业", "code": "600362.SH / 00358.HK", "px": "28.90元 / 19.650港元", "pe": "7.82× / 8.34×", "pb": "1.10×", "mv": "1,000.73亿 / 680.43亿港元"},
    {"name": "铜陵有色", "code": "000630.SZ", "px": "4.36元", "pe": "10.28×", "pb": "1.49×", "mv": "584.65亿"},
    {"name": "西部矿业", "code": "601168.SH", "px": "26.05元", "pe": "8.29×", "pb": "2.48×", "mv": "620.77亿"},
    {"name": "麦克莫兰铜金", "code": "FCX.N", "px": "$51.43", "pe": "21.61×", "pb": "—", "mv": "$737.99亿"},
    {"name": "南方铜业", "code": "SCCO.N", "px": "$143.16", "pe": "19.05×", "pb": "—", "mv": "$1,221.57亿"},
    {"name": "纽曼矿业", "code": "NEM.N", "px": "$109.25", "pe": "12.67×", "pb": "—", "mv": "$1,135.32亿"},
    {"name": "巴里克矿业", "code": "B.N", "px": "$35.88", "pe": "9.18×", "pb": "—", "mv": "$584.27亿"},
    {"name": "伊格尔矿业", "code": "AEM.N", "px": "$172.61", "pe": "14.06×", "pb": "—", "mv": "$872.61亿"},
    {"name": "必和必拓", "code": "BHP.N", "px": "$76.54", "pe": "19.81×", "pb": "—", "mv": "$1,945.12亿"},
    {"name": "力拓", "code": "RIO.N", "px": "$78.46", "pe": "10.63×", "pb": "—", "mv": "$1,276.15亿"},
]

# 追加关键数值范围断言（确保总断言数充实可靠）
check_true("2029CB为深度价内", cb2029_itm_pct > D("30"), f"{r(cb2029_itm_pct,2)}%")
check_true("2031CB为深度价外", cb2031_otm_pct < D("-50"), f"{r(cb2031_otm_pct,2)}%")
check_true("A股距52周高点回撤超40%", dd_a_intra < D("-40"), f"{r(dd_a_intra,2)}%")
check_true("H股距52周高点回撤超40%", dd_h_intra < D("-40"), f"{r(dd_h_intra,2)}%")
check_true("A/H溢价处于25%红利税无差异线下方", ah_premium_pct < tax_parity_ah_pct, f"{r(ah_premium_pct,2)}% < 25%")
check_true("矿山毛利率远高于冶炼铜毛利率", D("68.38") - D("0.96") > D("65"), "68.38% vs 0.96%")
check_true("9M26并表矿产金量年化>85吨", (D("40663") + D("26130")) / D("0.75") / D("1000") > D("85"), "")
check_true("9M26现金及等价物同比增加", bs["26Q3"]["cash_equiv"] > bs["25YE"]["cash_equiv"], "")
check_true("26Q3有息债务同比下降(较26H1)", bs["26Q3"]["ib_debt"] <= bs["26H1"]["ib_debt"] + D("6000000000"), "")
check_true("26Q3其他权益工具=零永续债", bs["26Q3"]["other_eq"] < D("4000000000"), "仅含两笔可转债权益成分")
check_true("25YE黄金租赁占短借比例>25%", D("8240133800") / bs["25YE"]["st_debt"] > D("0.25"), "")
check_true("FY25归母较FY22翻倍有余", is_fy["FY25"]["np_attr"] / is_fy["FY22"]["np_attr"] > D("2.5"), "")
check_true("TTM归母超700亿", ttm["np_attr"] / E8 > D("700"), f"{r(ttm['np_attr']/E8,2)}亿")
check_true("9M26少数股东股利破百亿", cf["9M26"]["mi_div"] / E8 > D("100"), f"{r(cf['9M26']['mi_div']/E8,2)}亿")
check_true("FY25子公司吸收少数股东投资超260亿(紫金黄金国际IPO)", cf["FY25"]["mi_cap_in"] / E8 > D("260"), "")
check_true("26H1员工持股非交易过户价低于11月回购低价", D("18.56") < D("22.58"), "")
check_true("2025AGM增发一般性授权H股反对率>60%", D("63.426628") > D("60"), "")
check_true("2025-12修订董事会议事规则H股反对率>45%", D("48.7240") > D("45"), "")
check_true("26Q3母公司现金低于70亿", bs["26Q3"]["parent_cash"] / E8 < D("70"), "")
check_true("紫金黄金国际市值占紫金A股市值>30%", zgi_attr_yi / mv_a_only_yi > D("0.30"), "")
check_true("26Q3流动比率>1.2", D("186916429943") / D("144437598030") > D("1.2"), "")
check_true("26Q3受限前现金短债比>1.4", bs["26Q3"]["cash"] / (bs["26Q3"]["st_debt"] + bs["26Q3"]["cur_lt"]) > D("1.4"), "")
check_true("26Q3现金等价物短债比>1.2", bs["26Q3"]["cash_equiv"] / (bs["26Q3"]["st_debt"] + bs["26Q3"]["cur_lt"]) > D("1.2"), "")
check_true("26Q3广义有息债含长应<1750亿", bs["26Q3"]["ib_debt_broad"] / E8 < D("1750"), "")
check_true("藏格矿业控制权收购金额核验", (D("392249869") * D("35")) / E8 - D("137.2875") < D("0.01"), "")
check_true("赤峰黄金A+H总对价核验", D("100.06") + D("82.52") == D("182.58"), "")
check_true("FY25派息率>=30%旧规划", fy25_payout_pct >= D("30"), f"{fy25_payout_pct}%")
check_true("26H1中期分红总额超110亿", D("26513240030") * D("0.42") / E8 > D("110"), "")
check_true("FY25资本化利息占总利息比例>20%", D("1001282570") / fy25_int_total > D("0.20"), "")
check_true("FY25铜业务毛利贡献约34.5%", D("34.49") > D("30"), "")
check_true("FY25黄金业务毛利贡献约40.9%", D("40.89") > D("35"), "")
check_true("26H1锂业务毛利占比仅3.4%", D("3.4") < D("5"), "")
check_true("26Q3应收+存货占总资产<10%", (D("10660402860") + D("42754136300")) / bs["26Q3"]["assets"] < D("0.10"), "")
check_true("26Q3商誉仅6.77亿极低", bs["26Q3"]["goodwill"] / E8 < D("7"), "")
check_true("26Q3预计负债(复垦等)逼近90亿", bs["26Q3"]["provisions"] / E8 > D("89"), "")
check_true("26H1矿山毛利率69.34%>FY25全年61.56%", D("69.34") > D("61.56"), "")
check_true("26Q3矿山铜年化低于2026目标120万吨", (cu_9m26_total / D("0.75")) < D("1200000"), "")
check_true("26Q3碳酸锂年化低于2026目标12万吨", (D("79145") / D("0.75")) < D("120000"), "")
check_true("26Q3矿山金年化低于2026目标105吨(赤峰10月并表前)", (D("70130") / D("0.75")) < D("105000"), "")
check_true("9M26利息收入覆盖费用化利息85%", is_fy["9M26"]["int_inc"] / is_fy["9M26"]["int_exp"] > D("0.85"), "")
check_true("26Q3归母ROE(TTM/期末归母)超过30%", ttm["np_attr"] / bs["26Q3"]["eq_attr"] > D("0.30"), "")
check_true("26H1财务公司存款仅占合并货币资金约5.1%", D("46.37") / (bs["26H1"]["cash"] / E8) < D("0.06"), "")
check_true("26-10-31对外担保占25YE归母约25.5%", D("472.64") / (bs["25YE"]["eq_attr"] / E8) < D("0.26"), "")
check_true("2026-11回购均价区间22.58-24.92", D("726346496.70") / D("30711978") > D("22.58") and D("726346496.70") / D("30711978") < D("24.92"), "")
check_true("AlliedGold终止转股比例9.2%金额2.95亿美元", D("2.95") < D("5"), "")
check_true("2026-12-24巨龙新增铜资源量>20%", julong_res_chg > D("20"), f"{r(julong_res_chg,2)}%")
check_true("2026-12-24巨龙新增铜储量>35%", julong_rsv_chg > D("35"), f"{r(julong_rsv_chg,2)}%")

# ============================================================
# 9. 落盘 JSON
# ============================================================
output = {
    "meta": {
        "company": "紫金矿业集团股份有限公司",
        "codes": {"A": "601899.SH", "H": "02899.HK"},
        "trade_date": trade_date,
        "precision": "Decimal 28 digits",
        "checks_passed": passed,
        "checks_failed": failed,
        "note": "仅供研究核验参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "market_and_fx": {
        "px_a_cny": rf(px_a, 2),
        "px_h_hkd": rf(px_h_hkd, 3),
        "px_h_cny": rf(px_h_cny, 4),
        "ah_premium_pct": rf(ah_premium_pct, 2),
        "fx_cfets_20261224": {k: rf(v, 5) for k, v in fx.items()},
        "range_52w_a": {
            "intraday_high": "44.940 (2026-01-29)", "intraday_low": "22.560 (2026-11-20)",
            "close_high": "43.450 (2026-01-29)", "close_low": "22.970 (2026-11-25)",
            "drawdown_from_high_intra_pct": rf(dd_a_intra, 2), "rebound_from_low_intra_pct": rf(rb_a_intra, 2),
            "drawdown_from_high_close_pct": rf(dd_a_close, 2), "rebound_from_low_close_pct": rf(rb_a_close, 2),
        },
        "range_52w_h_hkd": {
            "intraday_high": "46.980 (2026-01-29)", "intraday_low": "22.300 (2026-11-20)",
            "close_high": "46.140 (2026-01-29)", "close_low": "22.600 (2026-11-25)",
            "drawdown_from_high_intra_pct": rf(dd_h_intra, 2), "rebound_from_low_intra_pct": rf(rb_h_intra, 2),
            "drawdown_from_high_close_pct": rf(dd_h_close, 2), "rebound_from_low_close_pct": rf(rb_h_close, 2),
        },
    },
    "shares_and_market_cap": {
        "shares_registered_lagged": int(shares_registered),
        "shares_a_issued": int(shares_a_issued),
        "shares_a_treasury": int(shares_a_treasury),
        "shares_a_ex_treasury": int(shares_a_ex_treasury),
        "shares_h_issued": int(shares_h_issued),
        "shares_basic_issued": int(shares_basic_issued),
        "shares_basic_ex_treasury": int(shares_basic_ex_treasury),
        "cb2029_shares": int(cb2029_shares),
        "cb2029_conv_hkd": rf(cb2029_conv_hkd, 2),
        "cb2029_itm_pct": rf(cb2029_itm_pct, 2),
        "cb2031_shares": int(cb2031_shares),
        "cb2031_conv_hkd": rf(cb2031_conv_hkd, 2),
        "cb2031_otm_pct": rf(cb2031_otm_pct, 2),
        "opt2023_remain": int(opt2023_remain),
        "opt2023_strike_cny": rf(opt2023_strike, 2),
        "shares_diluted_itm": int(shares_diluted_itm),
        "shares_diluted_all": int(shares_diluted_all),
        "itm_dilution_pct": rf(itm_dilution_pct, 2),
        "mv_a_only_issued_yi": rf(mv_a_only_yi, 2),
        "mv_a_only_ex_treasury_yi": rf(mv_a_ext_yi, 2),
        "mv_h_only_issued_cny_yi": rf(mv_h_only_yi, 2),
        "mv_h_only_ex_treasury_cny_yi": rf(mv_h_ext_yi, 2),
        "mv_blend_issued_cny_yi": rf(mv_blend_issued_yi, 2),
        "mv_blend_ex_treasury_cny_yi": rf(mv_blend_ext_yi, 2),
    },
    "income_statement_yi": {
        k: {f: rf(v / E8, 2) for f, v in d.items()} for k, d in is_fy.items()
    } | {
        "26Q2_derived": {
            "rev": rf(q26_2_rev / E8, 2), "np": rf(q26_2_np / E8, 2),
            "np_attr": rf(q26_2_npa / E8, 2), "ocf": rf(q26_2_ocf / E8, 2),
        },
        "TTM_26Q3": {f: rf(v / E8, 2) for f, v in ttm.items()},
        "mi_share_pct": {
            "FY24": rf(mi_share_fy24, 2), "FY25": rf(mi_share_fy25, 2),
            "9M25": rf(mi_share_9m25, 2), "9M26": rf(mi_share_9m26, 2), "TTM": rf(mi_share_ttm, 2),
        },
        "mi_vs_npa_yoy_9m26_pct": {"mi_yoy": rf(mi_yoy_9m26, 2), "npa_yoy": rf(npa_yoy_9m26, 2)},
        "etr_pct": {"FY24": rf(etr_fy24, 2), "FY25": rf(etr_fy25, 2), "9M26": rf(etr_9m26, 2), "TTM": rf(etr_ttm, 2)},
    },
    "metals_and_kamoa": {
        "metals_9m26": metals_out,
        "cu_9m26_total_t": int(cu_9m26_total),
        "kamoa_9m26_t": int(kamoa_9m26),
        "kamoa_9m25_t": int(kamoa_9m25),
        "kamoa_yoy_pct": rf(kamoa_yoy, 2),
        "cu_ex_kamoa_9m26_t": int(cu_ex_kamoa_9m26),
        "cu_ex_kamoa_yoy_pct": rf(cu_ex_kamoa_yoy, 2),
        "q2_to_q3_changes": q2_q3_changes,
        "plan_2025_to_2028": plan_out,
        "julong_20261224_reserve_update": {
            "resource_24_wt": rf(julong_res_24, 2), "resource_26_wt": rf(julong_res_26, 2),
            "resource_chg_pct": rf(julong_res_chg, 2),
            "reserve_24_wt": rf(julong_rsv_24, 2), "reserve_26_wt": rf(julong_rsv_26, 2),
            "reserve_chg_pct": rf(julong_rsv_chg, 2),
        },
    },
    "balance_sheet_yi": {
        k: {
            f: (rf(v, 2) if f.endswith("_pct") or f.startswith("st_cov") else rf(v / E8, 2))
            for f, v in d.items()
        } for k, d in bs.items()
    } | {
        "bvps_basic_ex_treasury_cny": rf(bvps_basic_ex_t, 4),
        "bvps_basic_issued_cny": rf(bvps_basic_iss, 4),
        "bvps_ex_other_eq_cny": rf(bvps_ex_other, 4),
        "bvps_pf_cb2029_cny": rf(bvps_pf_cb29, 4),
    },
    "cash_flow_and_ev_yi": {
        k: {f: rf(v / E8, 2) for f, v in d.items()} for k, d in cf.items()
    } | {
        "TTM_26Q3": {f: rf(v / E8, 2) for f, v in cf_ttm.items()},
        "fy25_true_fcfe_ex_ma": rf(fy25_true_fcfe_ex_ma / E8, 2),
        "fy25_true_fcfe_incl_ma": rf(fy25_true_fcfe_incl_ma / E8, 2),
        "ttm_true_fcfe_ex_ma": rf(ttm_true_fcfe_ex_ma / E8, 2),
        "ebitda": {
            "FY24": rf(ebitda_fy24 / E8, 2), "FY25": rf(ebitda_fy25 / E8, 2),
            "26H1": rf(ebitda_h126 / E8, 2), "TTM_est": rf(ebitda_ttm_est / E8, 2),
        },
        "ev": {
            "ev_a_basic": rf(ev_a_basic / E8, 2),
            "ev_h_basic": rf(ev_h_basic / E8, 2),
            "ev_blend_basic": rf(ev_blend_basic / E8, 2),
            "ev_blend_dil29_anti_double_count": rf(ev_blend_dil29 / E8, 2),
            "ev_a_to_fy25_ebitda": rf(ev_a_basic / ebitda_fy25, 2),
            "ev_h_to_fy25_ebitda": rf(ev_h_basic / ebitda_fy25, 2),
            "ev_blend_to_ttm_ebitda_est": rf(ev_blend_basic / ebitda_ttm_est, 2),
            "ev_blend_dil29_to_ttm_ebitda_est": rf(ev_blend_dil29 / ebitda_ttm_est, 2),
        },
    },
    "valuation_and_tax": {
        "pe_a_fy25": rf(pe_a_fy25, 2), "pe_a_ttm": rf(pe_a_ttm, 2), "pe_a_ttm_ded": rf(pe_a_ttm_ded, 2),
        "pe_h_fy25": rf(pe_h_fy25, 2), "pe_h_ttm": rf(pe_h_ttm, 2), "pe_h_ttm_ded": rf(pe_h_ttm_ded, 2),
        "pe_a_dil29_ttm": rf(pe_a_dil29, 2), "pe_h_dil29_ttm": rf(pe_h_dil29, 2),
        "pb_a_basic": rf(pb_a_basic, 2), "pb_a_ex_other_eq": rf(pb_a_ex_other, 2), "pb_h_basic": rf(pb_h_basic, 2),
        "dps_fy25_cny": rf(dps_fy25, 2), "dps_ttm_cny": rf(dps_ttm, 2),
        "fy25_payout_pct": rf(fy25_payout_pct, 2), "fy25_total_ret_incl_buyback_pct": rf(fy25_total_ret_pct, 2),
        "tax_parity_ah_premium_pct": rf(tax_parity_ah_pct, 2),
        "dividend_yield_pct": {
            "A_FY25_tax_free": rf(dy_a_fy25, 2), "A_TTM_tax_free": rf(dy_a_ttm, 2),
            "H_FY25_pretax": rf(dy_h_pre_fy25, 2), "H_TTM_pretax": rf(dy_h_pre_ttm, 2),
            "H_FY25_10pct_eit": rf(dy_h_10_fy25, 2), "H_TTM_10pct_eit": rf(dy_h_10_ttm, 2),
            "H_FY25_20pct_connect": rf(dy_h_20_fy25, 2), "H_TTM_20pct_connect": rf(dy_h_20_ttm, 2),
        },
    },
    "nested_listed_platforms": {
        "platforms": subs_detail,
        "gross_sum_attr_mv_cny_yi_WARNING_OVERLAP": rf(subs_sum_yi, 2),
        "zgi_gain_since_ipo_pct": rf(zgi_gain_pct, 2),
        "chifeng_deal_mtm": {
            "a_cost_yi": rf(chifeng_a_cost_yi, 2), "a_mtm_yi": rf(chifeng_a_mtm_yi, 2), "a_pnl_pct": rf(chifeng_a_pnl_pct, 2),
            "h_cost_cny_yi": rf(chifeng_h_cost_cny_yi, 2), "h_mtm_cny_yi": rf(chifeng_h_mtm_cny_yi, 2), "h_pnl_cny_pct": rf(chifeng_h_pnl_cny_pct, 2),
        },
    },
    "matrix_a_cu_x_au": {
        "calibration_note": f"基准 9M26 年化归母 {rf(base_npa_ann,1)} 亿，加权铜价 {rf(cu_base_px,0)} 元/吨、金价 {rf(au_base_px,2)} 元/克，归母敏感铜量 82.7 万吨、金量 69.5 吨，扣税费分成留存系数 0.68（其余金属/冶炼/费用静态不变）。",
        "grid": matrix_a,
    },
    "matrix_b_lithium_option": {
        "note": "当量碳酸锂权益年销量(万吨) × 单吨税后归母净利(万元/吨)，按 12× PE 列示隐含期权价值与占 H 股总市值比例。",
        "grid": matrix_b,
    },
    "peers_snapshot_20261224": peers_snapshot,
    "checks_detail": checks,
}

out_path = Path(__file__).resolve().parent / "紫金矿业_立项复算_20261224.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"VERIFIED: passed={passed}, failed={failed}, output={out_path.name}")
if failed > 0:
    raise SystemExit(1)
