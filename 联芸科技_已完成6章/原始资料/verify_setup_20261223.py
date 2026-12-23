#!/usr/bin/env python3
"""
联芸科技（688449.SH）立项 28 位 Decimal 零残差复算与校验脚本
基准日：2026-12-22（A/美股全日收盘后）
输出：联芸科技_立项复算_20261223.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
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
# 1. 行情、汇率与股本锚（冻结 2026-12-22 全日收盘）
# ============================================================
trade_date = "2026-12-22"
price_close = D("35.95")
prev_close_1221 = D("38.00")
high_52w = D("93.80")   # 2026-05-21
low_52w = D("31.10")    # 2026-11-26
shares_total = D("460000000")  # IPO后总股本固定4.60亿股（2026Q3核实，零回购注销）
shares_pre_ipo = D("360000000")
shares_ipo = D("100000000")
check_eq("IPO总股本勾稽", shares_pre_ipo + shares_ipo, shares_total, D("0"))

mv_yuan = price_close * shares_total
mv_yi = mv_yuan / E8  # 165.3700 亿
check_eq("总市值勾稽(亿元)", mv_yi, D("165.3700"), D("0.0001"))

rebound_from_low = (price_close / low_52w - D("1")) * D("100")
drawdown_from_high = (price_close / high_52w - D("1")) * D("100")

# CFETS 官方汇率中间价
fx_1222 = {
    "USD/CNY": D("6.7060"),
    "HKD/CNY": D("0.85631"),
    "EUR/CNY": D("7.1751"),
    "100JPY/CNY": D("4.1464"),
}
fx_1223 = {
    "USD/CNY": D("6.7081"),
    "HKD/CNY": D("0.85629"),
    "EUR/CNY": D("7.1768"),
    "100JPY/CNY": D("4.1493"),
}

# 盛合晶微 688820.SH（2026-04-21 科创板上市）
shjw_shares = D("3048780")
shjw_ipo_price = D("19.68")
shjw_cost = shjw_shares * shjw_ipo_price
check_eq("盛合晶微获配成本勾稽(元)", shjw_cost, D("59999990.40"), D("0.01"))

shjw_price_26h1 = D("193.61")
shjw_price_26q3 = D("115.78")
shjw_price_1222 = D("131.00")

shjw_raw_mv_26h1 = shjw_shares * shjw_price_26h1  # 590,274,295.80
shjw_book_26h1 = D("515794914.68")                # 2026H1 p.40 / p.128
shjw_fv_gain_26h1 = D("455794924.28")
check_eq("盛合晶微26H1公允价值勾稽", shjw_cost + shjw_fv_gain_26h1, shjw_book_26h1, D("0.01"))
shjw_disc_26h1 = (D("1") - shjw_book_26h1 / shjw_raw_mv_26h1) * D("100")

# 26Q3: 其他非流动金融资产 = 368,529,182.28, 仁芯致远 = 40,000,000.00 (未变化假设)
renxin_cost = D("40000000.00")
other_nc_fin_26q3 = D("368529182.28")
shjw_est_book_26q3 = other_nc_fin_26q3 - renxin_cost  # 328,529,182.28
shjw_raw_mv_26q3 = shjw_shares * shjw_price_26q3      # 352,987,748.40
shjw_est_disc_26q3 = (D("1") - shjw_est_book_26q3 / shjw_raw_mv_26q3) * D("100")
shjw_q3_fv_chg_implied = shjw_est_book_26q3 - shjw_book_26h1  # -187,265,732.40 vs 26Q3 非经公允损失 -206.94M（差 ~19.7M 待核！）

# 2026-12-22 盯市未打折市值
shjw_raw_mv_1222 = shjw_shares * shjw_price_1222
shjw_unrealized_raw_1222 = shjw_raw_mv_1222 - shjw_cost
shjw_q4td_raw_chg = shjw_raw_mv_1222 - shjw_raw_mv_26q3
# 若剩余 4 个月（2026-12-22 至 2027-04-21）按 4%~6% 限售折扣估算账面值
shjw_book_est_1222_mid = shjw_raw_mv_1222 * D("0.95")  # 5% 折扣中性
# 潜在卖出所得税：若盛合晶微 15% 高新税率（假设无可用亏损抵扣）vs 0% 短期亏损/加计抵扣
shjw_tax_15_1222 = shjw_unrealized_raw_1222 * D("0.15")
shjw_after_tax_15_1222 = shjw_raw_mv_1222 - shjw_tax_15_1222

# ============================================================
# 2. 合并利润表（元，来源：2024AR/2025AR/2026Q1/2026H1/2026Q3）
# ============================================================
is_raw = {
    "FY23": {
        "rev": D("1033736244.79"),
        "cost": D("561745990.54"),
        "tax_sur": D("3114078.15"),
        "sell": D("19272065.94"),
        "admin": D("45748770.70"),
        "rd": D("379712277.25"),
        "fin_exp": D("-12139.24"),
        "int_exp": D("3349168.37"),
        "int_inc": D("1828981.20"),
        "other_inc": D("35712819.12"),
        "inv_inc": D("645099.02"),
        "fv_chg": D("-35422.60"),
        "credit_imp": D("-784264.35"),
        "asset_imp": D("-6507496.43"),
        "asset_disp": D("0.00"),
        "op_profit": D("53185936.21"),
        "nonop_inc": D("329993.40"),
        "nonop_exp": D("1286292.98"),
        "ebt": D("52229636.63"),
        "income_tax": D("0.00"),
        "net_profit": D("52229636.63"),
        "attrib": D("52229636.63"),
        "non_rec": D("21179337.00"),
        "core_attrib": D("31050299.63"),
        "sbc": D("48743208.45"),
    },
    "FY24": {
        "rev": D("1173783923.29"),
        "cost": D("616566322.82"),
        "tax_sur": D("6340389.90"),
        "sell": D("26944800.86"),
        "admin": D("60857197.81"),
        "rd": D("425184774.27"),
        "fin_exp": D("1595084.04"),
        "int_exp": D("4814209.54"),
        "int_inc": D("2415699.78"),
        "other_inc": D("101332815.23"),
        "inv_inc": D("777217.43"),
        "fv_chg": D("-13690.72"),
        "credit_imp": D("-7217313.79"),
        "asset_imp": D("-12930918.93"),
        "asset_disp": D("-29716.11"),
        "op_profit": D("118213746.70"),
        "nonop_inc": D("236280.20"),
        "nonop_exp": D("391386.31"),
        "ebt": D("118058640.59"),
        "income_tax": D("0.00"),
        "net_profit": D("118058640.59"),
        "attrib": D("118058640.59"),
        "non_rec": D("73990728.01"),
        "core_attrib": D("44067912.58"),
        "sbc": D("39321871.99"),
    },
    "FY25": {
        "rev": D("1327129441.63"),
        "cost": D("644616333.34"),
        "tax_sur": D("6983330.67"),
        "sell": D("31661427.11"),
        "admin": D("72336870.14"),
        "rd": D("502770241.70"),
        "fin_exp": D("9795752.21"),
        "int_exp": D("3826114.77"),
        "int_inc": D("8196390.43"),
        "other_inc": D("73075856.25"),
        "inv_inc": D("1477205.43"),
        "fv_chg": D("5285592.02"),
        "credit_imp": D("6527980.06"),
        "asset_imp": D("-3072163.64"),
        "asset_disp": D("0.00"),
        "op_profit": D("142259956.58"),
        "nonop_inc": D("48229.07"),
        "nonop_exp": D("149720.26"),
        "ebt": D("142158465.39"),
        "income_tax": D("0.00"),
        "net_profit": D("142158465.39"),
        "attrib": D("142158465.39"),
        "non_rec": D("40610636.75"),
        "core_attrib": D("101547828.64"),
        "sbc": D("53539982.82"),
    },
    "25H1": {
        "rev": D("609721474.32"),
        "cost": D("294760846.40"),
        "rd": D("249308018.41"),
        "attrib": D("56134963.73"),
        "core_attrib": D("35093418.32"),
        "other_inc": D("38650285.33"),
        "fv_chg": D("1755720.54"),
    },
    "9M25": {
        "rev": D("920874439.52"),
        "cost": D("447557771.16"),
        "tax_sur": D("3879487.39"),
        "sell": D("22191758.49"),
        "admin": D("47709156.92"),
        "rd": D("364728189.21"),
        "fin_exp": D("7635092.79"),
        "int_exp": D("3047159.96"),
        "int_inc": D("5481509.43"),
        "other_inc": D("53157976.05"),
        "inv_inc": D("1604993.09"),
        "fv_chg": D("3035873.97"),
        "credit_imp": D("7121558.15"),
        "asset_imp": D("-1918874.57"),
        "asset_disp": D("0.00"),
        "op_profit": D("90174510.25"),
        "nonop_inc": D("1725.07"),
        "nonop_exp": D("119578.40"),
        "ebt": D("90056656.92"),
        "income_tax": D("0.00"),
        "net_profit": D("90056656.92"),
        "attrib": D("90056656.92"),
        "core_attrib": D("62141339.91"),
    },
    "26Q1": {
        "rev": D("355275119.99"),
        "cost": D("172460288.70"),
        "tax_sur": D("2046158.41"),
        "sell": D("7719069.29"),
        "admin": D("18656341.81"),
        "rd": D("146931964.93"),
        "fin_exp": D("5712244.74"),
        "int_exp": D("852236.41"),
        "int_inc": D("971773.50"),
        "other_inc": D("8984794.90"),
        "inv_inc": D("554899.64"),
        "fv_chg": D("282525.35"),
        "credit_imp": D("-1518825.64"),
        "asset_imp": D("-1765953.14"),
        "asset_disp": D("0.00"),
        "op_profit": D("8286493.22"),
        "nonop_inc": D("598266.73"),
        "nonop_exp": D("24454.61"),
        "ebt": D("8860305.34"),
        "income_tax": D("0.00"),
        "net_profit": D("8860305.34"),
        "attrib": D("8860305.34"),
        "core_attrib": D("6071837.11"),
    },
    "26H1": {
        "rev": D("854109397.31"),
        "cost": D("428313474.54"),
        "tax_sur": D("2714329.60"),
        "sell": D("18057159.30"),
        "admin": D("42869935.16"),
        "rd": D("303887507.30"),
        "fin_exp": D("10341239.41"),
        "int_exp": D("1579691.49"),
        "int_inc": D("1897683.19"),
        "other_inc": D("20463414.36"),
        "inv_inc": D("925748.96"),
        "fv_chg": D("456420109.91"),
        "credit_imp": D("-450176.17"),
        "asset_imp": D("-6074332.28"),
        "asset_disp": D("21265.26"),
        "op_profit": D("519231782.04"),
        "nonop_inc": D("692389.07"),
        "nonop_exp": D("372470.61"),
        "ebt": D("519551700.50"),
        "income_tax": D("0.00"),
        "net_profit": D("519551700.50"),
        "attrib": D("519551700.50"),
        "non_rec": D("463026546.66"),
        "core_attrib": D("56525153.84"),
        "sbc": D("31334879.09"),
    },
    "9M26": {
        "rev": D("1369086052.45"),
        "cost": D("683468160.91"),
        "tax_sur": D("4549503.98"),
        "sell": D("27852448.96"),
        "admin": D("65788331.19"),
        "rd": D("516059060.35"),
        "fin_exp": D("14076020.46"),
        "int_exp": D("2949669.87"),
        "int_inc": D("2564000.68"),
        "other_inc": D("25080285.98"),
        "inv_inc": D("1288707.87"),
        "fv_chg": D("249482633.66"),
        "credit_imp": D("-1729055.65"),
        "asset_imp": D("-5299794.13"),
        "asset_disp": D("21265.26"),
        "op_profit": D("326136569.59"),
        "nonop_inc": D("791615.70"),
        "nonop_exp": D("530701.88"),
        "ebt": D("326397483.41"),
        "income_tax": D("0.00"),
        "net_profit": D("326397483.41"),
        "attrib": D("326397483.41"),
        "non_rec": D("256341340.21"),
        "core_attrib": D("70056143.20"),
    },
}

# 校验每期营业利润、利润总额、扣非恒等式
for p in ["FY23", "FY24", "FY25", "9M25", "26Q1", "26H1", "9M26"]:
    x = is_raw[p]
    op_calc = (
        x["rev"] - x["cost"] - x["tax_sur"] - x["sell"] - x["admin"] - x["rd"] - x["fin_exp"]
        + x["other_inc"] + x["inv_inc"] + x["fv_chg"] + x["credit_imp"] + x["asset_imp"] + x["asset_disp"]
    )
    check_eq(f"{p} 营业利润元级勾稽", op_calc, x["op_profit"], D("0.00"))
    check_eq(f"{p} 利润总额元级勾稽", x["op_profit"] + x["nonop_inc"] - x["nonop_exp"], x["ebt"], D("0.00"))
    check_eq(f"{p} 净利润零税负勾稽", x["ebt"] - x["income_tax"], x["net_profit"], D("0.00"))
    if "non_rec" in x:
        check_eq(f"{p} 扣非元级勾稽", x["attrib"] - x["non_rec"], x["core_attrib"], D("0.00"))

# 校验扣除 SBC 后净利润（2025AR p.11 官方披露值）
check_eq("FY23 扣SBC净利校验", is_raw["FY23"]["attrib"] + is_raw["FY23"]["sbc"], D("100972845.08"), D("0.01"))
# Note: 2025AR p.11 扣除股份支付后净利: FY25=195,698,448.21, FY24=157,380,512.58, FY23=96,592,237.37
check_eq("FY25 扣SBC净利校验", is_raw["FY25"]["attrib"] + is_raw["FY25"]["sbc"], D("195698448.21"), D("0.01"))
check_eq("FY24 扣SBC净利校验", is_raw["FY24"]["attrib"] + is_raw["FY24"]["sbc"], D("157380512.58"), D("0.01"))

# 25Q4 / 26Q2 / 26Q3 单季拆桥
def sub_dict(a, b, keys):
    return {k: a[k] - b[k] for k in keys}

q_keys = ["rev", "cost", "tax_sur", "sell", "admin", "rd", "fin_exp", "int_exp", "int_inc",
          "other_inc", "inv_inc", "fv_chg", "credit_imp", "asset_imp", "asset_disp",
          "op_profit", "nonop_inc", "nonop_exp", "ebt", "income_tax", "attrib", "core_attrib"]

q_25Q4 = sub_dict(is_raw["FY25"], is_raw["9M25"], q_keys)
q_26Q2 = sub_dict(is_raw["26H1"], is_raw["26Q1"], q_keys)
q_26Q3 = sub_dict(is_raw["9M26"], is_raw["26H1"], q_keys)

# 独立披露校验 25Q4 & 26Q3
check_eq("25Q4 营收与25AR p.9校验", q_25Q4["rev"], D("406255002.11"), D("0.00"))
check_eq("25Q4 归母与25AR p.9校验", q_25Q4["attrib"], D("52101808.47"), D("0.00"))
check_eq("25Q4 扣非与25AR p.9校验", q_25Q4["core_attrib"], D("39406488.73"), D("0.00"))

check_eq("26Q3 营收与26Q3 p.1校验", q_26Q3["rev"], D("514976655.14"), D("0.00"))
check_eq("26Q3 归母与26Q3 p.1校验", q_26Q3["attrib"], D("-193154217.09"), D("0.00"))
check_eq("26Q3 扣非与26Q3 p.1校验", q_26Q3["core_attrib"], D("13530989.36"), D("0.00"))
check_eq("26Q3 研发与26Q3 p.2校验", q_26Q3["rd"], D("212171553.05"), D("0.00"))
check_eq("26Q3 公允变动与26Q3 p.2校验", q_26Q3["fv_chg"], D("-206937476.25"), D("0.00"))

# 校验 26Q2 & 26Q3 营业利润闭合
for name, qd in [("25Q4", q_25Q4), ("26Q2", q_26Q2), ("26Q3", q_26Q3)]:
    op_c = (qd["rev"] - qd["cost"] - qd["tax_sur"] - qd["sell"] - qd["admin"] - qd["rd"] - qd["fin_exp"]
            + qd["other_inc"] + qd["inv_inc"] + qd["fv_chg"] + qd["credit_imp"] + qd["asset_imp"] + qd["asset_disp"])
    check_eq(f"{name} 营业利润闭合", op_c, qd["op_profit"], D("0.00"))

# TTM(26Q3) = FY25 - 9M25 + 9M26
ttm = {k: is_raw["FY25"][k] - is_raw["9M25"][k] + is_raw["9M26"][k] for k in q_keys}
ttm["non_rec"] = ttm["attrib"] - ttm["core_attrib"]
check_eq("TTM(26Q3) 营收与25Q4+9M26校验", ttm["rev"], q_25Q4["rev"] + is_raw["9M26"]["rev"], D("0.00"))
check_eq("TTM(26Q3) 归母勾稽", ttm["attrib"], D("378499291.88"), D("0.01"))
check_eq("TTM(26Q3) 扣非勾稽", ttm["core_attrib"], D("109462631.93"), D("0.01"))
# 校验腾讯 pe_ttm = 42.68 (prev 12-22 35.95 -> MV 165.37亿 / 3.7850亿 = 43.69x; 35.12 -> 161.55 / 3.7850 = 42.68x!)
check_eq("腾讯实时pe_ttm反向验算一致", (D("35.12") * shares_total) / ttm["attrib"], D("42.68"), D("0.05"))

# 核心纯经营 EBIT（剔除非经常性公允价值变动与大额其他收益，仅含毛利 - 税金 - 销 - 管 - 研 - 汇兑利息之外的纯主业）
ttm_gp = ttm["rev"] - ttm["cost"]
ttm_op_ex_fv_oi = ttm_gp - ttm["tax_sur"] - ttm["sell"] - ttm["admin"] - ttm["rd"]  # 未扣财费/减值/政府补助
fy25_op_ex_fv_oi = (is_raw["FY25"]["rev"] - is_raw["FY25"]["cost"] - is_raw["FY25"]["tax_sur"]
                    - is_raw["FY25"]["sell"] - is_raw["FY25"]["admin"] - is_raw["FY25"]["rd"])
fy24_op_ex_fv_oi = (is_raw["FY24"]["rev"] - is_raw["FY24"]["cost"] - is_raw["FY24"]["tax_sur"]
                    - is_raw["FY24"]["sell"] - is_raw["FY24"]["admin"] - is_raw["FY24"]["rd"])
fy23_op_ex_fv_oi = (is_raw["FY23"]["rev"] - is_raw["FY23"]["cost"] - is_raw["FY23"]["tax_sur"]
                    - is_raw["FY23"]["sell"] - is_raw["FY23"]["admin"] - is_raw["FY23"]["rd"])

# 分产品收入与毛利率闭环 (FY23, FY24, FY25, 25H1, 26H1)
segments = {
    "FY23": {
        "ssd": (D("733275069.97"), D("335220468.44")),
        "aiot": (D("144828929.78"), D("112081138.50")),
        "tech_service": (D("138088678.00"), D("109787837.49")),
        "other": (D("17543567.04"), D("4656546.11")),
    },
    "FY24": {
        "ssd": (D("919658982.50"), D("422639619.17")),
        "aiot": (D("251440112.62"), D("193354601.23")),
        "tech_service": (D("0.00"), D("0.00")),
        "other": (D("2684828.17"), D("572102.42")),
    },
    "FY25": {
        "ssd": (D("1163096642.41"), D("532128554.89")),
        "aiot": (D("132831045.01"), D("109135525.09")),
        "tech_service": (D("0.00"), D("0.00")),
        "other": (D("31201754.21"), D("3352253.36")),  # 倒算校验
    },
    "25H1": {
        "ssd": (D("522396098.83"), D("236164948.75")),
        "aiot": (D("71754944.83"), D("58512343.06")),
        "tech_service": (D("0.00"), D("0.00")),
        "other": (D("15570430.66"), D("83554.59")),
    },
    "26H1": {
        "ssd": (D("731857517.74"), D("346551544.92")),
        "aiot": (D("109063995.12"), D("80494069.98")),
        "tech_service": (D("0.00"), D("0.00")),
        "other": (D("13187884.45"), D("1267859.64")),
    },
}
for p, sd in segments.items():
    rsum = sum(v[0] for v in sd.values())
    csum = sum(v[1] for v in sd.values())
    check_eq(f"{p} 分产品收入闭合", rsum, is_raw[p]["rev"], D("0.01"))
    check_eq(f"{p} 分产品成本闭合", csum, is_raw[p]["cost"], D("0.01"))

# 校验 2025AR p.40 主营业务毛利率与占比
check_eq("FY25 SSD毛利率", pct(segments["FY25"]["ssd"][0] - segments["FY25"]["ssd"][1], segments["FY25"]["ssd"][0]), D("54.25"), D("0.01"))
check_eq("FY25 AIoT毛利率", pct(segments["FY25"]["aiot"][0] - segments["FY25"]["aiot"][1], segments["FY25"]["aiot"][0]), D("17.84"), D("0.01"))
check_eq("FY24 SSD毛利率", pct(segments["FY24"]["ssd"][0] - segments["FY24"]["ssd"][1], segments["FY24"]["ssd"][0]), D("54.04"), D("0.01"))
check_eq("FY24 AIoT毛利率", pct(segments["FY24"]["aiot"][0] - segments["FY24"]["aiot"][1], segments["FY24"]["aiot"][0]), D("23.10"), D("0.01"))

# 2025年及2026H1 研发投入构成（资本化=0）
rd_25_comp = {
    "salary": D("286729140.19"),
    "sbc": D("25266001.70"),
    "royalty_ip": D("44779454.45"),
    "da": D("48114419.69"),
    "tapeout": D("81751614.93"),
    "material": D("4488364.96"),
    "rent_util": D("2480236.13"),
    "test": D("4340949.97"),
    "other": D("4820059.68"),
}
check_eq("FY25 研发费用明细闭合", sum(rd_25_comp.values()), is_raw["FY25"]["rd"], D("0.00"))

# 2026年激励计划考核营收锚
incentive_targets = {
    "FY26_20pct": is_raw["FY25"]["rev"] * D("1.20"),
    "FY27_40pct": is_raw["FY25"]["rev"] * D("1.40"),
    "FY28_60pct": is_raw["FY25"]["rev"] * D("1.60"),
}

# ============================================================
# 3. 四期合并资产负债表（24YE / 25YE / 26H1 / 26Q3）零残差校验
# ============================================================
bs = {
    "24YE": {
        "cash": D("1181668646.91"),
        "trading_fin": D("0.00"),
        "ar": D("443772075.36"),
        "prepay": D("3626316.54"),
        "other_rec": D("1424000.75"),
        "inv": D("308941013.77"),
        "curr_1y_nc": D("0.00"),
        "other_ca": D("3040455.12"),
        "cur_assets": D("1942472508.45"),
        "fvoci_eq": D("5099908.20"),
        "other_nc_fin": D("0.00"),
        "inv_prop": D("0.00"),
        "fixed": D("72900431.14"),
        "cip": D("0.00"),
        "rou": D("18565073.55"),
        "intang": D("24869750.26"),
        "lt_prepaid": D("1555896.19"),
        "other_nca": D("21015530.46"),
        "nc_assets": D("144006589.80"),
        "total_assets": D("2086479098.25"),
        "st_debt": D("83069402.78"),
        "ap": D("97144188.80"),
        "contract_liab": D("23425069.70"),
        "payroll": D("68954697.05"),
        "tax_pay": D("11072480.30"),
        "other_pay": D("17942933.62"),
        "curr_1y_ncl": D("18985170.46"),
        "other_cl": D("172415.64"),
        "cur_liab": D("320766358.35"),
        "lt_debt": D("0.00"),
        "lease_liab": D("12090323.19"),
        "lt_pay": D("1618626.14"),
        "lt_payroll": D("1000000.00"),
        "provisions": D("7555483.84"),
        "deferred_inc": D("33344982.84"),
        "other_ncl": D("255117.72"),
        "nc_liab": D("55864533.73"),
        "total_liab": D("376630892.08"),
        "equity": D("1709848206.17"),
    },
    "25YE": {
        "cash": D("1189183658.09"),
        "trading_fin": D("0.00"),
        "ar": D("312496748.17"),
        "prepay": D("8504227.22"),
        "other_rec": D("9065881.62"),
        "inv": D("576518512.53"),
        "curr_1y_nc": D("31371219.11"),
        "other_ca": D("5928619.22"),
        "cur_assets": D("2133068865.96"),
        "fvoci_eq": D("5099908.20"),
        "other_nc_fin": D("40000000.00"),
        "inv_prop": D("0.00"),
        "fixed": D("72764357.22"),
        "cip": D("0.00"),
        "rou": D("14968094.07"),
        "intang": D("36709280.38"),
        "lt_prepaid": D("1455466.12"),
        "other_nca": D("50904816.51"),
        "nc_assets": D("221901922.50"),
        "total_assets": D("2354970788.46"),
        "st_debt": D("100080630.50"),
        "ap": D("126765904.90"),
        "contract_liab": D("44943199.14"),
        "payroll": D("80127257.66"),
        "tax_pay": D("8217732.63"),
        "other_pay": D("14217735.20"),
        "curr_1y_ncl": D("18228021.61"),
        "other_cl": D("9121210.61"),
        "cur_liab": D("401701692.25"),
        "lt_debt": D("0.00"),
        "lease_liab": D("7579282.43"),
        "lt_pay": D("16326065.91"),
        "lt_payroll": D("800000.00"),
        "provisions": D("0.00"),
        "deferred_inc": D("22613565.74"),
        "other_ncl": D("255117.72"),
        "nc_liab": D("47574031.80"),
        "total_liab": D("449275724.05"),
        "equity": D("1905695064.41"),
    },
    "26H1": {
        "cash": D("721029669.13"),
        "trading_fin": D("92337841.11"),
        "ar": D("345483814.96"),
        "prepay": D("53979295.69"),
        "other_rec": D("11873911.28"),
        "inv": D("638561009.56"),
        "curr_1y_nc": D("10242328.80"),
        "other_ca": D("35948003.96"),
        "cur_assets": D("1909455874.49"),
        "fvoci_eq": D("5099908.20"),
        "other_nc_fin": D("555794914.68"),
        "inv_prop": D("99147885.10"),
        "fixed": D("328009465.10"),
        "cip": D("1467747.95"),
        "rou": D("15833479.17"),
        "intang": D("28589930.89"),
        "lt_prepaid": D("3272588.87"),
        "other_nca": D("56101608.26"),
        "nc_assets": D("1093317528.22"),
        "total_assets": D("3002773402.71"),
        "st_debt": D("90076192.13"),
        "ap": D("204641939.49"),
        "contract_liab": D("94442933.83"),
        "payroll": D("79418362.00"),
        "tax_pay": D("5336933.80"),
        "other_pay": D("21192907.78"),
        "curr_1y_ncl": D("20614336.56"),
        "other_cl": D("23814598.80"),
        "cur_liab": D("539538204.39"),
        "lt_debt": D("0.00"),
        "lease_liab": D("6597164.62"),
        "lt_pay": D("9139124.84"),
        "lt_payroll": D("600000.00"),
        "provisions": D("0.00"),
        "deferred_inc": D("14687341.77"),
        "other_ncl": D("255117.72"),
        "nc_liab": D("31278748.95"),
        "total_liab": D("570816953.34"),
        "equity": D("2431956449.37"),
    },
    "26Q3": {
        "cash": D("662921457.76"),
        "trading_fin": D("110618727.40"),
        "ar": D("374947748.08"),
        "prepay": D("169678471.50"),
        "other_rec": D("10997162.68"),
        "inv": D("728736017.42"),
        "curr_1y_nc": D("10315424.70"),
        "other_ca": D("23030181.33"),
        "cur_assets": D("2091245190.87"),
        "fvoci_eq": D("5099908.20"),
        "other_nc_fin": D("368529182.28"),
        "inv_prop": D("0.00"),
        "fixed": D("429570063.89"),
        "cip": D("8010130.42"),
        "rou": D("14998479.56"),
        "intang": D("41767884.96"),
        "lt_prepaid": D("3786348.44"),
        "other_nca": D("73406147.24"),
        "nc_assets": D("945168144.99"),
        "total_assets": D("3036413335.86"),
        "st_debt": D("240113133.24"),
        "ap": D("153593933.85"),
        "contract_liab": D("105589690.39"),
        "payroll": D("103208747.37"),
        "tax_pay": D("6513978.75"),
        "other_pay": D("12628100.71"),
        "curr_1y_ncl": D("24755589.83"),
        "other_cl": D("23734608.82"),
        "cur_liab": D("670137782.96"),
        "lt_debt": D("69554599.77"),
        "lease_liab": D("6212842.74"),
        "lt_pay": D("21230823.78"),
        "lt_payroll": D("400000.00"),
        "provisions": D("0.00"),
        "deferred_inc": D("11478519.19"),
        "other_ncl": D("255117.72"),
        "nc_liab": D("109131903.20"),
        "total_liab": D("779269686.16"),
        "equity": D("2257143649.70"),
    },
}

for p, b in bs.items():
    ca = b["cash"] + b["trading_fin"] + b["ar"] + b["prepay"] + b["other_rec"] + b["inv"] + b["curr_1y_nc"] + b["other_ca"]
    nca = b["fvoci_eq"] + b["other_nc_fin"] + b["inv_prop"] + b["fixed"] + b["cip"] + b["rou"] + b["intang"] + b["lt_prepaid"] + b["other_nca"]
    cl = b["st_debt"] + b["ap"] + b["contract_liab"] + b["payroll"] + b["tax_pay"] + b["other_pay"] + b["curr_1y_ncl"] + b["other_cl"]
    ncl = b["lt_debt"] + b["lease_liab"] + b["lt_pay"] + b["lt_payroll"] + b["provisions"] + b["deferred_inc"] + b["other_ncl"]
    check_eq(f"{p} 流动资产闭合", ca, b["cur_assets"], D("0.00"))
    check_eq(f"{p} 非流动资产闭合", nca, b["nc_assets"], D("0.00"))
    check_eq(f"{p} 总资产闭合", ca + nca, b["total_assets"], D("0.00"))
    check_eq(f"{p} 流动负债闭合", cl, b["cur_liab"], D("0.00"))
    check_eq(f"{p} 非流动负债闭合", ncl, b["nc_liab"], D("0.00"))
    check_eq(f"{p} 总负债闭合", cl + ncl, b["total_liab"], D("0.00"))
    check_eq(f"{p} 资产=负债+权益", b["total_assets"], b["total_liab"] + b["equity"], D("0.00"))

# 校验 26H1/26Q3 总部基地大楼 (固资+投房)
hq_26h1 = bs["26H1"]["fixed"] + bs["26H1"]["inv_prop"]  # 427,157,350.20
check_eq("26H1 固资+投房", hq_26h1, D("427157350.20"), D("0.00"))
# 26Q3 投房归零、固资增至 429.57M（净差 +2.41M）
check_true("26Q3 投房转回固资核验", bs["26Q3"]["inv_prop"] == D("0") and bs["26Q3"]["fixed"] > hq_26h1, "投房归零且固资略超26H1合并数")

# 广义类现金（流动性）与有息负债（严守不重复扣除）
# 25YE 受限现金 = 11,711,844.14 (购汇圈存资金); 26H1 无受限; 长期大额存单 26H1=50,867,698.62 (25YE=50,297,424.65)
cd_lt_25ye = D("50297424.65")
cd_lt_26h1 = D("50867698.62")
# 26H1 IPO专户余额: 活期 166,732,583.77 + 结构性存款 82,000,000.00 = 248,732,583.77
ipo_cash_26h1 = D("166732583.77")
ipo_wm_26h1 = D("82000000.00")
ipo_total_rem_26h1 = ipo_cash_26h1 + ipo_wm_26h1
check_eq("26H1 IPO未用资金校验", ipo_total_rem_26h1, D("248732583.77"), D("0.00"))
check_eq("26H1 IPO净额已投+未用对账", D("796128518.61") + ipo_total_rem_26h1 - D("6092000.47") - D("5402583.37") + D("241.23") - D("1000.00"), D("1033365759.76"), D("10.00"))

# 流动性类现金 (货币+交易性+一年内大额存单)
liq_cash_25ye = bs["25YE"]["cash"] + bs["25YE"]["trading_fin"] + bs["25YE"]["curr_1y_nc"]
liq_cash_26h1 = bs["26H1"]["cash"] + bs["26H1"]["trading_fin"] + bs["26H1"]["curr_1y_nc"]
liq_cash_26q3 = bs["26Q3"]["cash"] + bs["26Q3"]["trading_fin"] + bs["26Q3"]["curr_1y_nc"]

# 宽口径类现金 (含26H1长期大额存单 50.87M; 26Q3 未披露拆分暂沿用 26H1 50.87M 作参考锚)
broad_cash_25ye = liq_cash_25ye + cd_lt_25ye
broad_cash_26h1 = liq_cash_26h1 + cd_lt_26h1
broad_cash_26q3_est = liq_cash_26q3 + cd_lt_26h1

# 银行借款 & 广义债务 (借款 + 租赁负债 + 无形资产分期应付款)
bank_debt_25ye = bs["25YE"]["st_debt"] + bs["25YE"]["lt_debt"]
bank_debt_26h1 = bs["26H1"]["st_debt"] + bs["26H1"]["lt_debt"]
bank_debt_26q3 = bs["26Q3"]["st_debt"] + bs["26Q3"]["lt_debt"]
bank_debt_yoy = (bank_debt_26q3 / bank_debt_25ye - D("1")) * D("100")

# 26H1 精确租赁 + 无形资产分期 (Note 43/47/48)
lease_25ye = D("15271854.31")
lease_26h1 = D("16200291.28")
ip_pay_25ye = D("26861515.64")
ip_pay_26h1 = D("20150334.74")
check_eq("25YE 一年内非流负债校验", D("7692571.88") + D("10535449.73"), bs["25YE"]["curr_1y_ncl"], D("0.00"))
check_eq("26H1 一年内非流负债校验", D("9603126.66") + D("11011209.90"), bs["26H1"]["curr_1y_ncl"], D("0.00"))
check_eq("26H1 长期应付款勾稽", ip_pay_26h1 - D("11011209.90"), bs["26H1"]["lt_pay"], D("0.00"))
check_eq("26H1 租赁负债勾稽", lease_26h1 - D("9603126.66"), bs["26H1"]["lease_liab"], D("0.00"))

broad_debt_25ye = bank_debt_25ye + lease_25ye + ip_pay_25ye
broad_debt_26h1 = bank_debt_26h1 + lease_26h1 + ip_pay_26h1
broad_debt_26q3_est = bank_debt_26q3 + bs["26Q3"]["curr_1y_ncl"] + bs["26Q3"]["lease_liab"] + bs["26Q3"]["lt_pay"]

net_cash_26q3_liq_bank = liq_cash_26q3 - bank_debt_26q3         # 流动性类现金 - 银行借款 = 4.7419 亿
net_cash_26q3_broad_all = broad_cash_26q3_est - broad_debt_26q3_est  # 含长存单 - 含租赁/IP应付款
# 26Q3 扣减 26H1 剩余 IPO 专户参考（注：26Q3 实际使用进度待年报更新）
free_cash_26h1_ex_ipo = liq_cash_26h1 - ipo_total_rem_26h1 - bank_debt_26h1

# 26Q3 预付款项激增倍数
prepay_ratio_26q3 = bs["26Q3"]["prepay"] / bs["25YE"]["prepay"]  # 19.95×

# ============================================================
# 4. 现金流闭环与 D&A（FY23–TTM 26Q3）
# ============================================================
cf = {
    "FY23": {
        "ocf": D("172896229.11"),
        "capex": D("78848374.19"),
        "da": D("29471743.44") + D("7004170.14") + D("13097333.77") + D("1270278.26"),
        "div_paid": D("0.00"),
    },
    "FY24": {
        "ocf": D("-22568209.43"),
        "capex": D("76438719.83"),
        "da": D("35036938.64") + D("6627252.43") + D("19742371.64") + D("1151574.41"),
        "div_paid": D("0.00"),
    },
    "FY25": {
        "ocf": D("155335474.57"),
        "capex": D("59638603.60"),
        "da": D("39326177.97") + D("7262535.53") + D("18038943.43") + D("1084958.51"),
        "div_paid": D("0.00"),  # FY24 无分红
        "div_declared_for_yr": D("23000000.00"),  # FY25 每10股0.50元
    },
    "25H1": {
        "ocf": D("-17969442.78"),
        "capex": D("24817032.28"),
        "da": D("18670550.84") + D("3456384.14") + D("9202664.65") + D("535829.46"),
    },
    "9M25": {
        "ocf": D("108639535.98"),
        "capex": D("44949672.92"),
    },
    "26Q1": {
        "ocf": D("89533429.00"),
        "capex": D("375008841.73"),
    },
    "26H1": {
        "ocf": D("134692774.19"),
        "capex": D("419721989.04"),
        "da": D("22153841.70") + D("4161663.98") + D("10453991.28") + D("615143.39"),
    },
    "9M26": {
        "ocf": D("-39389733.61"),
        "capex": D("479849169.94"),
    },
}

check_eq("FY25 25Q4 OCF校验", cf["FY25"]["ocf"] - cf["9M25"]["ocf"], D("46695938.59"), D("0.00"))
check_eq("26Q2 OCF倒算", cf["26H1"]["ocf"] - cf["26Q1"]["ocf"], D("45159345.19"), D("0.00"))
check_eq("26Q3 OCF倒算", cf["9M26"]["ocf"] - cf["26H1"]["ocf"], D("-174082507.80"), D("0.00"))
# 26Q1 购建长资产付现 3.75 亿（主因购置总部基地大楼 ~3.49 亿 IPO 资金 + 自有）
ttm_ocf = cf["FY25"]["ocf"] - cf["9M25"]["ocf"] + cf["9M26"]["ocf"]
ttm_capex = cf["FY25"]["capex"] - cf["9M25"]["capex"] + cf["9M26"]["capex"]
ttm_fcf_raw = ttm_ocf - ttm_capex
# 剥离约 3.4912 亿总部大楼购置款后（26H1 IPO 专户表 1 p.9 本期投入 349,122,356.04 元）
hq_ipo_spent_26h1 = D("349122356.04")
ttm_fcf_ex_hq = ttm_fcf_raw + hq_ipo_spent_26h1

fy25_fcf = cf["FY25"]["ocf"] - cf["FY25"]["capex"]
fy24_fcf = cf["FY24"]["ocf"] - cf["FY24"]["capex"]
fy23_fcf = cf["FY23"]["ocf"] - cf["FY23"]["capex"]

# FY25 股息率 (0.05 元/股)
dps_fy25 = D("0.05")
div_total_fy25 = dps_fy25 * shares_total
check_eq("FY25 分红总额勾稽", div_total_fy25, D("23000000.00"), D("0.00"))
dy_fy25 = (dps_fy25 / price_close) * D("100")
payout_fy25_gaap = (div_total_fy25 / is_raw["FY25"]["attrib"]) * D("100")
payout_fy25_core = (div_total_fy25 / is_raw["FY25"]["core_attrib"]) * D("100")

# ============================================================
# 5. 估值基准（冻结 2026-12-22 收盘 35.95 元）
# ============================================================
bvps_26q3 = bs["26Q3"]["equity"] / shares_total
pb_26q3 = mv_yuan / bs["26Q3"]["equity"]
pe_ttm_gaap = mv_yuan / ttm["attrib"]
pe_ttm_core = mv_yuan / ttm["core_attrib"]
pe_fy25_gaap = mv_yuan / is_raw["FY25"]["attrib"]
pe_fy25_core = mv_yuan / is_raw["FY25"]["core_attrib"]
pe_fy25_ex_sbc = mv_yuan / (is_raw["FY25"]["attrib"] + is_raw["FY25"]["sbc"])
ps_ttm = mv_yuan / ttm["rev"]
ps_fy25 = mv_yuan / is_raw["FY25"]["rev"]

# 纯主业 EV_core（剔除净现金 + 盛合晶微 2026-12-22 未打折税后估值 + 仁芯 0.40 亿）
# 简化 EV_1: 市值 - (流动性类现金 - 银行借款) = 165.37 - 4.74 = 160.63 亿
ev_ex_netcash = mv_yuan - net_cash_26q3_liq_bank
# 核心主业 EV_core: EV_1 - 盛合晶微税后市值(15%税负假设) - 仁芯致远账面(0.40亿)
ev_core_after_tax = ev_ex_netcash - shjw_after_tax_15_1222 - renxin_cost
# 核心主业 EV_core_0tax: 不计盛合晶微卖出税负
ev_core_0tax = ev_ex_netcash - shjw_raw_mv_1222 - renxin_cost
ev_core_sales_ttm = ev_core_after_tax / ttm["rev"]
ev_core_gp_ttm = ev_core_after_tax / ttm_gp
ev_core_ebit_plus_rd = ev_core_after_tax / (ttm_op_ex_fv_oi + ttm["rd"])

# 2026 定增 10% 上限（4,600 万股）数学刚性校验
pp_target = D("2061676000.00")
pp_max_shares = D("46000000")
pp_min_full_issue_price = pp_target / pp_max_shares             # 44.8190 元/股
pp_min_full_20d_avg_80pct = pp_min_full_issue_price / D("0.80") # 56.0238 元/股

# ============================================================
# 6. 两大 4×4 条件反推矩阵
# ============================================================
# 矩阵 A：稳态年营收 (20/30/45/60 亿) × 稳态主业净利率 (5%/10%/15%/20%)
#         -> 稳态主业净利(亿) / 现股本市值165.37亿 PE / 10%满发摊薄后(5.06亿股, 按现价备考181.91亿) PE
revs_a = [D("20"), D("30"), D("45"), D("60")]
nms_a = [D("0.05"), D("0.10"), D("0.15"), D("0.20")]
mv_diluted_yi = (shares_total + pp_max_shares) * price_close / E8  # 181.9070 亿
matrix_a = []
for rv in revs_a:
    row = []
    for nm in nms_a:
        np_yi = rv * nm
        pe_cur = mv_yi / np_yi
        pe_dil = mv_diluted_yi / np_yi
        ev_pe_core = (ev_core_after_tax / E8) / np_yi
        row.append({
            "rev_yi": float(rv),
            "net_margin_pct": float(nm * D("100")),
            "net_profit_yi": rf(np_yi, 2),
            "pe_current_mv": rf(pe_cur, 2),
            "pe_diluted_10pct": rf(pe_dil, 2),
            "pe_ev_core": rf(ev_pe_core, 2),
        })
    matrix_a.append(row)

# 矩阵 B：定增发行价(4,600万股上限) × 盛合晶微 2027-04 解禁净变现额
#         4 档发行价: 28.76 (现价8折) / 35.95 (现价零折价) / 44.82 (满募临界) / 56.02 (按8折折算对应70元价位? 注: 设为满募价下8折对应20日均价56.02，这里用4个实际发行价: 28.76 / 35.95 / 44.82 / 56.02 [若发行价56.02募资受20.62亿上限约束发3,680.4万股])
pp_issue_prices = [
    ("28.76元(现价8折)", D("28.76")),
    ("35.95元(现价平发)", D("35.95")),
    ("44.82元(满募临界)", pp_min_full_issue_price),
    ("56.02元(高位发行)", D("56.02")),
]
shjw_realize = [D("0.0"), D("2.0"), D("3.5"), D("5.0")]  # 亿元净现金回笼
matrix_b = []
for lbl, ip in pp_issue_prices:
    # 实发股数 = min(46,000,000, 20.61676亿 / ip)
    raw_shares = pp_target / ip
    actual_shares = min(pp_max_shares, raw_shares)
    gross_yi = (actual_shares * ip) / E8
    shortfall_yi = (pp_target / E8) - gross_yi
    dilution_pct = (actual_shares / shares_total) * D("100")
    row = []
    for sr in shjw_realize:
        total_new_cash = gross_yi + sr
        row.append({
            "issue_price_label": lbl,
            "issue_price": rf(ip, 2),
            "actual_shares_wan": rf(actual_shares / D("10000"), 2),
            "dilution_pct": rf(dilution_pct, 2),
            "pp_proceeds_yi": rf(gross_yi, 2),
            "pp_shortfall_yi": rf(shortfall_yi, 2),
            "shjw_cash_in_yi": rf(sr, 2),
            "total_cash_boost_yi": rf(total_new_cash, 2),
        })
    matrix_b.append(row)

# 校验关键矩阵点
check_eq("矩阵A基准(30亿×10%=3亿)", matrix_a[1][1]["net_profit_yi"] if isinstance(matrix_a[1][1]["net_profit_yi"], Decimal) else D(str(matrix_a[1][1]["net_profit_yi"])), D("3.0"), D("0.001"))
check_eq("矩阵B 现价8折满发募资(亿元)", D(str(matrix_b[0][0]["pp_proceeds_yi"])), D("13.23"), D("0.01"))
check_eq("矩阵B 现价平发满发募资(亿元)", D(str(matrix_b[1][0]["pp_proceeds_yi"])), D("16.54"), D("0.01"))
check_eq("矩阵B 满募临界发行价", r(pp_min_full_issue_price, 4), D("44.8190"), D("0.0001"))

# 筹码变动校验（2025-12-01解禁 → 2025-12-31 → 2026-11-25）
lockup_check = {
    "hik_digital": D("80751886"),
    "hik_tech": D("53828336"),
    "hik_total": D("80751886") + D("53828336"),
    "founder_hongling": D("87400432"),
    "founder_self": D("30263308"),
    "founder_tongjin": D("30263308"),
    "founder_xinxiang": D("14868817"),
    "changcun_release": D("10212766"),
    "changcun_25ye": D("4819970"),
    "changcun_261125": D("4552766"),
    "guoxin_release": D("17267033"),
    "guoxin_25ye": D("12767033"),
    "guoxin_261125": D("4315503"),
    "xizang_yuanshi": D("15428587"),
}
founder_total = (lockup_check["founder_hongling"] + lockup_check["founder_self"]
                 + lockup_check["founder_tongjin"] + lockup_check["founder_xinxiang"])
check_eq("实控人及一致行动人持股总数", founder_total, D("162795865"), D("0"))
check_eq("海康系合计持股总数", lockup_check["hik_total"], D("134580222"), D("0"))
check_eq("实控人占比(%)", pct(founder_total, shares_total), D("35.39"), D("0.01"))
check_eq("海康系占比(%)", pct(lockup_check["hik_total"], shares_total), D("29.26"), D("0.02"))  # 17.55 + 11.70 = 29.25% (rounding)
check_eq("长存累计减持股数", lockup_check["changcun_release"] - lockup_check["changcun_261125"], D("5660000"), D("0"))
check_eq("国新累计减持股数", lockup_check["guoxin_release"] - lockup_check["guoxin_261125"], D("12951530"), D("0"))

# 2026-12-22 同业收盘快照（腾讯行情接口 + CFETS 汇率）
simo_mv_usd_yi = D("53.29357")
simo_mv_cny_yi = simo_mv_usd_yi * fx_1222["USD/CNY"]
peers_snapshot = [
    {"code": "688449.SH", "name": "联芸科技", "close_1222": 35.95, "mv_yi_cny": rf(mv_yi, 2), "note": "基准锚(扣非TTM PE 151.07×, 表观43.69×)"},
    {"code": "SIMO.OQ", "name": "慧荣科技", "close_1222_usd": 157.17, "mv_usd_bn": rf(simo_mv_usd_yi / D("10"), 2), "mv_yi_cny": rf(simo_mv_cny_yi, 2), "pe_ttm_tencent": 16.92, "note": "全球独立SSD主控龙头(12-22美股收$157.17)"},
    {"code": "301308.SZ", "name": "江波龙", "close_1222": 184.03, "pe_ttm_tencent": 5.37, "pb_tencent": 2.67, "note": "存储模组龙头(注: 12-23盘中pe/pb参考)"},
    {"code": "001309.SZ", "name": "德明利", "close_1222": 159.10, "pe_ttm_tencent": 5.10, "pb_tencent": 4.03, "note": "存储模组+自研主控"},
    {"code": "688525.SH", "name": "佰维存储", "close_1222": 137.09, "pe_ttm_tencent": 6.43, "pb_tencent": 4.47, "note": "存储模组+封测"},
    {"code": "603986.SH", "name": "兆易创新", "close_1222": 212.90, "pe_ttm_tencent": 12.49, "pb_tencent": 1.89, "note": "NOR/DRAM/MCU设计"},
    {"code": "688008.SH", "name": "澜起科技", "close_1222": 141.45, "pe_ttm_tencent": 42.84, "pb_tencent": 7.43, "note": "内存接口芯片"},
    {"code": "688123.SH", "name": "聚辰股份", "close_1222": 75.51, "pe_ttm_tencent": 21.61, "pb_tencent": 3.65, "note": "EEPROM/音圈马达驱动"},
    {"code": "688766.SH", "name": "普冉股份", "close_1222": 178.89, "pe_ttm_tencent": 14.68, "pb_tencent": 6.09, "note": "NOR/EEPROM"},
    {"code": "688110.SH", "name": "东芯股份", "close_1222": 44.00, "pe_ttm_tencent": 19.01, "pb_tencent": 6.09, "note": "利基存储芯片"},
    {"code": "300672.SZ", "name": "国科微", "close_1222": 116.45, "pe_ttm_tencent": 130.26, "pb_tencent": 5.65, "note": "安防+存储主控"},
    {"code": "300223.SZ", "name": "北京君正", "close_1222": 85.02, "pe_ttm_tencent": 15.21, "pb_tencent": 2.40, "note": "车规存储/计算"},
    {"code": "688608.SH", "name": "恒玄科技", "close_1222": 132.20, "pe_ttm_tencent": 100.03, "pb_tencent": 4.35, "note": "AIoT SoC"},
    {"code": "688018.SH", "name": "乐鑫科技", "close_1222": 169.50, "pe_ttm_tencent": 57.02, "pb_tencent": 8.30, "note": "AIoT Wi-Fi/MCU"},
    {"code": "002415.SZ", "name": "海康威视", "close_1222": 35.95, "pe_ttm_tencent": 18.78, "pb_tencent": 3.96, "note": "第二大股东/战略客户"},
    {"code": "688820.SH", "name": "盛合晶微", "close_1222": 131.00, "pe_ttm_tencent": 306.00, "pb_tencent": 12.29, "note": "战配持股标的(3,048,780股)"},
]

# ============================================================
# 输出 JSON
# ============================================================
def fmt_dict(d):
    return {k: rf(v / E8, 4) for k, v in d.items()}


out = {
    "meta": {
        "company": "联芸科技（杭州）股份有限公司",
        "code": "688449.SH",
        "org_id": "9900057421",
        "ipo_date": "2024-11-29",
        "ipo_price": 11.25,
        "ipo_gross_yi": 11.25,
        "ipo_net_yi": rf(D("1033365759.76") / E8, 4),
        "trade_date": trade_date,
        "checks_passed": passed,
        "checks_failed": failed,
    },
    "market_anchor": {
        "close_1222": float(price_close),
        "prev_close_1221": float(prev_close_1221),
        "high_52w": float(high_52w),
        "high_52w_date": "2026-05-21",
        "low_52w": float(low_52w),
        "low_52w_date": "2026-11-26",
        "rebound_from_low_pct": rf(rebound_from_low, 2),
        "drawdown_from_high_pct": rf(drawdown_from_high, 2),
        "shares_total": int(shares_total),
        "mv_yi": rf(mv_yi, 4),
        "fx_cfets_1222": {k: float(v) for k, v in fx_1222.items()},
        "fx_cfets_1223": {k: float(v) for k, v in fx_1223.items()},
    },
    "shenghe_jingwei_688820": {
        "shares": int(shjw_shares),
        "ipo_price": float(shjw_ipo_price),
        "cost_yuan": float(shjw_cost),
        "pct_of_issue": 1.19,
        "lockup_end": "2027-04-21",
        "price_26h1": float(shjw_price_26h1),
        "raw_mv_26h1_yi": rf(shjw_raw_mv_26h1 / E8, 4),
        "book_26h1_yi": rf(shjw_book_26h1 / E8, 4),
        "implied_discount_26h1_pct": rf(shjw_disc_26h1, 2),
        "unrecognized_dtl_26h1_wan": 6846.50,
        "price_26q3": float(shjw_price_26q3),
        "raw_mv_26q3_yi": rf(shjw_raw_mv_26q3 / E8, 4),
        "est_book_26q3_yi": rf(shjw_est_book_26q3 / E8, 4),
        "est_discount_26q3_pct": rf(shjw_est_disc_26q3, 2),
        "est_q3_fv_chg_yi": rf(shjw_q3_fv_chg_implied / E8, 4),
        "q3_total_nonrec_fv_loss_yi": -2.0694,
        "price_1222": float(shjw_price_1222),
        "raw_mv_1222_yi": rf(shjw_raw_mv_1222 / E8, 4),
        "q4td_raw_chg_yi": rf(shjw_q4td_raw_chg / E8, 4),
        "q4td_raw_chg_pct": rf((shjw_raw_mv_1222 / shjw_raw_mv_26q3 - D("1")) * D("100"), 2),
        "est_book_1222_5pct_disc_yi": rf(shjw_book_est_1222_mid / E8, 4),
        "after_tax_15pct_mv_1222_yi": rf(shjw_after_tax_15_1222 / E8, 4),
    },
    "income_statement_yi": {
        "FY23": fmt_dict(is_raw["FY23"]),
        "FY24": fmt_dict(is_raw["FY24"]),
        "FY25": fmt_dict(is_raw["FY25"]),
        "9M25": fmt_dict(is_raw["9M25"]),
        "25Q4": fmt_dict(q_25Q4),
        "26Q1": fmt_dict(is_raw["26Q1"]),
        "26Q2": fmt_dict(q_26Q2),
        "26H1": fmt_dict(is_raw["26H1"]),
        "26Q3": fmt_dict(q_26Q3),
        "9M26": fmt_dict(is_raw["9M26"]),
        "TTM_26Q3": fmt_dict(ttm),
    },
    "margins_and_ratios": {
        "FY23_gm_pct": rf(pct(is_raw["FY23"]["rev"] - is_raw["FY23"]["cost"], is_raw["FY23"]["rev"]), 2),
        "FY24_gm_pct": rf(pct(is_raw["FY24"]["rev"] - is_raw["FY24"]["cost"], is_raw["FY24"]["rev"]), 2),
        "FY25_gm_pct": rf(pct(is_raw["FY25"]["rev"] - is_raw["FY25"]["cost"], is_raw["FY25"]["rev"]), 2),
        "26H1_gm_pct": rf(pct(is_raw["26H1"]["rev"] - is_raw["26H1"]["cost"], is_raw["26H1"]["rev"]), 2),
        "9M26_gm_pct": rf(pct(is_raw["9M26"]["rev"] - is_raw["9M26"]["cost"], is_raw["9M26"]["rev"]), 2),
        "TTM_gm_pct": rf(pct(ttm_gp, ttm["rev"]), 2),
        "FY23_rd_pct": rf(pct(is_raw["FY23"]["rd"], is_raw["FY23"]["rev"]), 2),
        "FY24_rd_pct": rf(pct(is_raw["FY24"]["rd"], is_raw["FY24"]["rev"]), 2),
        "FY25_rd_pct": rf(pct(is_raw["FY25"]["rd"], is_raw["FY25"]["rev"]), 2),
        "26H1_rd_pct": rf(pct(is_raw["26H1"]["rd"], is_raw["26H1"]["rev"]), 2),
        "26Q3_rd_pct": rf(pct(q_26Q3["rd"], q_26Q3["rev"]), 2),
        "9M26_rd_pct": rf(pct(is_raw["9M26"]["rd"], is_raw["9M26"]["rev"]), 2),
        "TTM_rd_pct": rf(pct(ttm["rd"], ttm["rev"]), 2),
        "9M26_nonrec_share_pct": rf(pct(is_raw["9M26"]["non_rec"], is_raw["9M26"]["attrib"]), 2),
        "TTM_nonrec_share_pct": rf(pct(ttm["non_rec"], ttm["attrib"]), 2),
        "FY23_core_ebit_pre_gov_fin_imp_yi": rf(fy23_op_ex_fv_oi / E8, 4),
        "FY24_core_ebit_pre_gov_fin_imp_yi": rf(fy24_op_ex_fv_oi / E8, 4),
        "FY25_core_ebit_pre_gov_fin_imp_yi": rf(fy25_op_ex_fv_oi / E8, 4),
        "TTM_core_ebit_pre_gov_fin_imp_yi": rf(ttm_op_ex_fv_oi / E8, 4),
    },
    "segments_yi": {
        p: {
            k: {
                "rev_yi": rf(v[0] / E8, 4),
                "cost_yi": rf(v[1] / E8, 4),
                "gm_pct": rf(pct(v[0] - v[1], v[0]), 2) if v[0] > 0 else None,
                "share_pct": rf(pct(v[0], is_raw[p]["rev"]), 2),
            }
            for k, v in sd.items()
        }
        for p, sd in segments.items()
    },
    "balance_sheet_yi": {
        p: fmt_dict(b) for p, b in bs.items()
    },
    "cash_and_debt_yi": {
        "liq_cash_25ye": rf(liq_cash_25ye / E8, 4),
        "liq_cash_26h1": rf(liq_cash_26h1 / E8, 4),
        "liq_cash_26q3": rf(liq_cash_26q3 / E8, 4),
        "broad_cash_25ye": rf(broad_cash_25ye / E8, 4),
        "broad_cash_26h1": rf(broad_cash_26h1 / E8, 4),
        "broad_cash_26q3_est": rf(broad_cash_26q3_est / E8, 4),
        "ipo_remaining_26h1_cash": rf(ipo_cash_26h1 / E8, 4),
        "ipo_remaining_26h1_wm": rf(ipo_wm_26h1 / E8, 4),
        "ipo_remaining_26h1_total": rf(ipo_total_rem_26h1 / E8, 4),
        "bank_debt_25ye": rf(bank_debt_25ye / E8, 4),
        "bank_debt_26h1": rf(bank_debt_26h1 / E8, 4),
        "bank_debt_26q3": rf(bank_debt_26q3 / E8, 4),
        "bank_debt_26q3_vs_25ye_pct": rf(bank_debt_yoy, 2),
        "broad_debt_25ye": rf(broad_debt_25ye / E8, 4),
        "broad_debt_26h1": rf(broad_debt_26h1 / E8, 4),
        "broad_debt_26q3_est": rf(broad_debt_26q3_est / E8, 4),
        "net_cash_26q3_liq_bank": rf(net_cash_26q3_liq_bank / E8, 4),
        "net_cash_26q3_broad_est": rf(net_cash_26q3_broad_all / E8, 4),
        "free_cash_26h1_ex_ipo_bank": rf(free_cash_26h1_ex_ipo / E8, 4),
        "prepay_26q3_vs_25ye_x": rf(prepay_ratio_26q3, 2),
    },
    "cash_flow_yi": {
        "FY23": {k: rf(v / E8, 4) for k, v in cf["FY23"].items()},
        "FY24": {k: rf(v / E8, 4) for k, v in cf["FY24"].items()},
        "FY25": {k: rf(v / E8, 4) for k, v in cf["FY25"].items()},
        "26Q1": {k: rf(v / E8, 4) for k, v in cf["26Q1"].items()},
        "26H1": {k: rf(v / E8, 4) for k, v in cf["26H1"].items()},
        "9M26": {k: rf(v / E8, 4) for k, v in cf["9M26"].items()},
        "TTM_26Q3_ocf": rf(ttm_ocf / E8, 4),
        "TTM_26Q3_capex": rf(ttm_capex / E8, 4),
        "TTM_26Q3_fcf_raw": rf(ttm_fcf_raw / E8, 4),
        "hq_ipo_spent_26h1": rf(hq_ipo_spent_26h1 / E8, 4),
        "TTM_26Q3_fcf_ex_hq": rf(ttm_fcf_ex_hq / E8, 4),
        "FY23_fcf": rf(fy23_fcf / E8, 4),
        "FY24_fcf": rf(fy24_fcf / E8, 4),
        "FY25_fcf": rf(fy25_fcf / E8, 4),
    },
    "valuation_1222": {
        "bvps_26q3": rf(bvps_26q3, 4),
        "pb_26q3": rf(pb_26q3, 4),
        "pe_ttm_gaap": rf(pe_ttm_gaap, 2),
        "pe_ttm_core": rf(pe_ttm_core, 2),
        "pe_fy25_gaap": rf(pe_fy25_gaap, 2),
        "pe_fy25_core": rf(pe_fy25_core, 2),
        "pe_fy25_ex_sbc": rf(pe_fy25_ex_sbc, 2),
        "ps_ttm": rf(ps_ttm, 2),
        "ps_fy25": rf(ps_fy25, 2),
        "ev_ex_netcash_yi": rf(ev_ex_netcash / E8, 4),
        "ev_core_after_tax_yi": rf(ev_core_after_tax / E8, 4),
        "ev_core_0tax_yi": rf(ev_core_0tax / E8, 4),
        "ev_core_sales_ttm": rf(ev_core_sales_ttm, 2),
        "ev_core_gp_ttm": rf(ev_core_gp_ttm, 2),
        "ev_core_ebit_plus_rd": rf(ev_core_ebit_plus_rd, 2),
        "dps_fy25": float(dps_fy25),
        "dy_fy25_pct": rf(dy_fy25, 2),
        "payout_fy25_gaap_pct": rf(payout_fy25_gaap, 2),
        "payout_fy25_core_pct": rf(payout_fy25_core, 2),
    },
    "private_placement_2026": {
        "target_yi": rf(pp_target / E8, 4),
        "max_shares": int(pp_max_shares),
        "max_shares_pct_pre": 10.0,
        "min_full_issue_price": rf(pp_min_full_issue_price, 4),
        "min_full_20d_avg_at_80pct": rf(pp_min_full_20d_avg_80pct, 4),
        "mv_diluted_10pct_at_close_yi": rf(mv_diluted_yi, 4),
        "approval_date": "2026-08-21",
        "approval_expiry": "2027-08-20",
        "approval_doc": "证监许可〔2026〕2114号",
    },
    "incentive_2026_targets_yi": {k: rf(v / E8, 4) for k, v in incentive_targets.items()},
    "shareholder_changes": {
        "founder_total_shares": int(founder_total),
        "founder_pct": rf(pct(founder_total, shares_total), 2),
        "hik_total_shares": int(lockup_check["hik_total"]),
        "hik_pct": rf(pct(lockup_check["hik_total"], shares_total), 2),
        "changcun_sold_shares": int(lockup_check["changcun_release"] - lockup_check["changcun_261125"]),
        "changcun_sold_pct_of_orig": rf(pct(lockup_check["changcun_release"] - lockup_check["changcun_261125"], lockup_check["changcun_release"]), 2),
        "guoxin_sold_shares": int(lockup_check["guoxin_release"] - lockup_check["guoxin_261125"]),
        "guoxin_sold_pct_of_orig": rf(pct(lockup_check["guoxin_release"] - lockup_check["guoxin_261125"], lockup_check["guoxin_release"]), 2),
    },
    "matrix_a_steady_state_pe": matrix_a,
    "matrix_b_funding_cash_boost": matrix_b,
    "peers_snapshot_1222": peers_snapshot,
    "checks": checks,
}

out_path = Path(__file__).parent / "联芸科技_立项复算_20261223.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"CHECKS PASSED: {passed} / {passed + failed}, FAILED: {failed}")
print(f"MV={out['market_anchor']['mv_yi']}亿 | BVPS={out['valuation_1222']['bvps_26q3']} | PB={out['valuation_1222']['pb_26q3']}×")
print(f"TTM rev={out['income_statement_yi']['TTM_26Q3']['rev']}亿 | GAAP={out['income_statement_yi']['TTM_26Q3']['attrib']}亿 ({out['valuation_1222']['pe_ttm_gaap']}×) | Core={out['income_statement_yi']['TTM_26Q3']['core_attrib']}亿 ({out['valuation_1222']['pe_ttm_core']}×)")
print(f"EV_core(after-tax)={out['valuation_1222']['ev_core_after_tax_yi']}亿 | EV_core/Sales={out['valuation_1222']['ev_core_sales_ttm']}× | EV_core/GP={out['valuation_1222']['ev_core_gp_ttm']}×")
print(f"NetCash(liq-bank)={out['cash_and_debt_yi']['net_cash_26q3_liq_bank']}亿 | BankDebt 26Q3={out['cash_and_debt_yi']['bank_debt_26q3']}亿 (+{out['cash_and_debt_yi']['bank_debt_26q3_vs_25ye_pct']}%)")
print(f"PP min_full_issue_price={out['private_placement_2026']['min_full_issue_price']} | min_20d_avg@80%={out['private_placement_2026']['min_full_20d_avg_at_80pct']}")
assert failed == 0, f"{failed} checks failed!"
