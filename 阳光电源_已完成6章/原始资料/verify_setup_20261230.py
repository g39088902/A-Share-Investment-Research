# -*- coding: utf-8 -*-
"""
阳光电源（300274.SZ）立项投研计划自动化复算与口径校验脚本
基准日：2026-12-29（最新完整已收盘 A 股交易日，避免混用 12-30 盘中未收盘报价）
精度：decimal.Decimal(prec=28)
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
Q3 = lambda x: x.quantize(D("0.001"), rounding=ROUND_HALF_UP)
Q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)
E2B = lambda x: D(x) / D("100000000")  # 元 -> 亿元

checks = []

def check_eq(name, actual, expected, tol="0.02"):
    a = D(actual)
    e = D(expected)
    diff = abs(a - e)
    ok = diff <= D(tol)
    checks.append({
        "name": name,
        "ok": ok,
        "actual": str(a),
        "expected": str(e),
        "diff": str(diff),
        "tol": str(tol),
    })
    return ok

def check_true(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    return bool(cond)

BASE_DIR = os.path.dirname(__file__)

# ==============================================================================
# 1. 行情基准日（2026-12-29）、CFETS 官方汇率锚与 52 周极值
# ==============================================================================
with open(os.path.join(BASE_DIR, "market_20261229.json"), "r", encoding="utf-8") as f:
    mkt = json.load(f)

close_1229 = D(mkt["sungrow_52w_kline"]["close"])  # 62.37
fx_usd = D(mkt["fx_20261229"]["USD/CNY"])          # 6.7002
fx_eur = D(mkt["fx_20261229"]["EUR/CNY"])          # 7.1413
fx_hkd = D(mkt["fx_20261229"]["HKD/CNY"])          # 0.85475
fx_100jpy = D(mkt["fx_20261229"]["100JPY/CNY"])    # 4.1174
fx_gbp = D(mkt["fx_20261229"]["GBP/CNY"])          # 8.5492
fx_aud = D(mkt["fx_20261229"]["AUD/CNY"])          # 4.3577
fx_cad = D(mkt["fx_20261229"]["CAD/CNY"])          # 4.6621
fx_cny_sar = D(mkt["fx_20261229"]["CNY/SAR"])      # 0.56082
fx_cny_aed = D(mkt["fx_20261229"]["CNY/AED"])      # 0.54894
fx_cny_thb = D(mkt["fx_20261229"]["CNY/THB"])      # 5.0882

check_eq("基准日2026-12-29收盘价", close_1229, "62.37", "0")
check_eq("CFETS USD/CNY", fx_usd, "6.7002", "0")
check_eq("CFETS EUR/CNY", fx_eur, "7.1413", "0")
check_eq("CFETS HKD/CNY", fx_hkd, "0.85475", "0")

low_52w_intraday = D(mkt["sungrow_52w_kline"]["min_intraday"]["price"])   # 61.19 (2026-12-29)
high_52w_intraday = D(mkt["sungrow_52w_kline"]["max_intraday"]["price"])  # 191.71 (2026-05-27)
low_52w_close = D(mkt["sungrow_52w_kline"]["min_close"]["price"])         # 62.37 (2026-12-29)
high_52w_close = D(mkt["sungrow_52w_kline"]["max_close"]["price"])        # 190.09 (2026-05-28)

dd_from_intraday_high = (close_1229 / high_52w_intraday - D("1")) * D("100")
dd_from_close_high = (close_1229 / high_52w_close - D("1")) * D("100")
rb_from_intraday_low = (close_1229 / low_52w_intraday - D("1")) * D("100")

check_eq("距52周盘中高点191.71回撤(%)", Q2(dd_from_intraday_high), "-67.47", "0.01")
check_eq("距52周收盘高点190.09回撤(%)", Q2(dd_from_close_high), "-67.19", "0.01")
check_eq("较52周盘中低点61.19反弹(%)", Q2(rb_from_intraday_low), "1.93", "0.01")
check_eq("52周K线交易日数", mkt["sungrow_52w_kline"]["n_days"], "243", "0")

# ==============================================================================
# 2. 股本演进、库存股“激励专池”（零注销）精确勾稽与双口径市值
# ==============================================================================
# 2023年度权益分派（2024-06-13 除权除息）：1,485,150,984 + 588,060,440 (每10股转增4股) = 2,073,211,424
sh_pre_split = D("1485150984")
sh_split_add = D("588060440")
sh_total = sh_pre_split + sh_split_add
check_eq("2023转增后法定总股本", sh_total, "2073211424", "0")

# 库存股精准桥接（2026-09-15 -> 2026-09-30 -> 2026-11-30）
treasury_2604_pre = D("20388163")   # 2025H1权益分派后 & 2025年报分红预案披露日
vest_2604_to_05 = D("5845000")      # 2022预留三+2023首二+2025首一（2026-05-06公告）
treasury_260506 = treasury_2604_pre - vest_2604_to_05
check_eq("2026-05-06库存股余额", treasury_260506, "14543163", "0")

treasury_260915 = D("15727014")     # 2026年半年度权益分派实施公告
vest_260930 = D("343000")           # 2023激励预留二期归属（2026-10-01公告，归属日2026-09-30）
treasury_260930 = treasury_260915 - vest_260930
check_eq("2026-09-30库存股与26Q3季报完全一致", treasury_260930, "15384014", "0")

# 2026年5-10亿回购（上限188元，全部用于ESOP/股权激励，零注销！）进度核验
bb26_0831 = D("3047601")            # 2026-09-02公告，支出324,964,267.85元
bb26_0930 = D("3047601")            # 2026-10-09公告，9月零回购
bb26_1031 = D("3442801")            # 2026-11-03公告，支出354,868,310.66元
bb26_1120 = D("5301130")            # 2026-11-20公告，支出500,005,663.07元（跨5亿下限）
bb26_1130 = D("5715430")            # 2026-12-02公告，支出529,993,956.07元（不含费用）
bb26_spend_1130 = D("529993956.07")
bb26_avg_px = bb26_spend_1130 / bb26_1130

check_eq("2026年9月回购股数=0", bb26_0930 - bb26_0831, "0", "0")
check_eq("2026年10月回购股数", bb26_1031 - bb26_0930, "395200", "0")
check_eq("2026年11月回购股数", bb26_1130 - bb26_1031, "2272629", "0")
check_eq("2026年回购截至11-30均价(元/股)", Q2(bb26_avg_px), "92.73", "0.02")
check_eq("2026年回购占总股本(%)", Q4(bb26_1130 / sh_total * D("100")), "0.2757", "0.0001")
bb26_float_loss_pct = (close_1229 / bb26_avg_px - D("1")) * D("100")
check_eq("现价较2026回购均价浮亏(%)", Q2(bb26_float_loss_pct), "-32.74", "0.02")

# 推算截至2026-11-30最新库存股（10-11月无归属公告）
treasury_261130 = treasury_260930 + (bb26_1130 - bb26_0930)
sh_eff_26q3 = sh_total - treasury_260930
sh_eff_261130 = sh_total - treasury_261130
check_eq("26Q3剔库存有效股本", sh_eff_26q3, "2057827410", "0")
check_eq("2026-11-30推算库存股", treasury_261130, "18051843", "0")
check_eq("2026-11-30剔库存有效股本", sh_eff_261130, "2055159581", "0")

# 2026员工持股计划（10亿元2025专项激励基金，零公司级业绩KPI，二级市场买股）
esop26_shares = D("7213327")
esop26_avg_px = D("138.61")
esop26_spend = D("999839136.75")
check_eq("2026 ESOP购买总金额(亿元)", Q2(E2B(esop26_spend)), "10.00", "0.01")
check_eq("2026 ESOP均价验算", Q2(esop26_spend / esop26_shares), "138.61", "0.01")
esop26_float_loss_pct = (close_1229 / esop26_avg_px - D("1")) * D("100")
esop26_float_loss_100m = E2B((close_1229 - esop26_avg_px) * esop26_shares)
check_eq("2026 ESOP现价浮亏(%)", Q2(esop26_float_loss_pct), "-55.00", "0.02")
check_eq("2026 ESOP账面浮亏(亿元)", Q2(esop26_float_loss_100m), "-5.50", "0.02")

# 历史2023/2024/2025回购均价（全部非注销，用于激励/ESOP）
bb23_sh, bb23_amt = D("11512334"), D("996648688.03")
bb24_sh, bb24_amt = D("5859877"), D("501208542.21")
bb25_sh, bb25_amt = D("5255103"), D("300023059.07")
check_eq("2023回购均价", Q2(bb23_amt / bb23_sh), "86.57", "0.02")
check_eq("2024回购均价", Q2(bb24_amt / bb24_sh), "85.53", "0.02")
check_eq("2025回购均价", Q2(bb25_amt / bb25_sh), "57.09", "0.02")

# 控股股东曹仁贤与一致行动人苏蕾（2026-12-10最新质押公告）
cao_shares = D("631411200")
su_shares = D("3676009")
ctrl_shares = cao_shares + su_shares
cao_pledge = D("18650000")
check_eq("曹仁贤持股占总股本(%)", Q2(cao_shares / sh_total * D("100")), "30.46", "0.01")
check_eq("一致行动人合计持股占比(%)", Q2(ctrl_shares / sh_total * D("100")), "30.63", "0.01")
check_eq("曹仁贤个人质押率(%)", Q2(cao_pledge / cao_shares * D("100")), "2.95", "0.01")
check_eq("一致行动人质押占总股本(%)", Q2(cao_pledge / sh_total * D("100")), "0.90", "0.01")

# 高管2025-11/12精准高位减持（2025-12-24公告）
exec_sales = [
    ("顾亦磊", D("157500"), D("183.82")),
    ("吴家貌", D("130000"), D("175.86")),
    ("邓德军", D("128500"), D("176.57")),
    ("汪雷", D("7700"), D("178.57")),
]
exec_sale_shares = sum(s for _, s, _ in exec_sales)
exec_sale_amt = sum(s * p for _, s, p in exec_sales)
exec_sale_avg = exec_sale_amt / exec_sale_shares
check_eq("董监高2025年末减持总股数", exec_sale_shares, "423700", "0")
check_eq("董监高减持均价(元/股)", Q2(exec_sale_avg), "179.13", "0.05")
check_eq("董监高减持套现额(亿元)", Q2(E2B(exec_sale_amt)), "0.76", "0.01")
check_eq("现价较董监高减持均价回撤(%)", Q2((close_1229 / exec_sale_avg - D("1")) * D("100")), "-65.18", "0.05")

# 双口径总市值（亿元）
mv_total = E2B(sh_total * close_1229)
mv_eff_q3 = E2B(sh_eff_26q3 * close_1229)
mv_eff_1130 = E2B(sh_eff_261130 * close_1229)
check_eq("法定总股本总市值(亿元)", Q2(mv_total), "1293.06", "0.02")
check_eq("26Q3剔库存有效市值(亿元)", Q2(mv_eff_q3), "1283.47", "0.02")
check_eq("11-30剔库存有效市值(亿元)", Q2(mv_eff_1130), "1281.80", "0.02")

# ==============================================================================
# 3. 跨期损益表与单季闭合（FY23追溯调整后 - FY25, 25Q1-25Q4, 9M25, 26Q1, 26Q2, 26H1, 26Q3, 9M26, TTM）
# 全部取自 24AR(P107-108)/25AR(P10,110-111)/25Q3(P9)/26Q1(P8-9)/26H1(P91-92)/26Q3(P9-10)
# 单位：元 -> 转换为亿元
# ==============================================================================
is_b = {
    "FY23": {  # 24AR 追溯重述（解释第18号：质保费计入营业成本）
        "rev": E2B("72250674939.46"), "cost": E2B("52612695154.79"),
        "tax": E2B("324453897.24"), "sell": E2B("2871722864.66"),
        "admin": E2B("873167416.41"), "rd": E2B("2447389317.47"),
        "fin_exp": E2B("20595018.70"), "int_exp": E2B("318936658.27"), "int_inc": E2B("198329706.84"),
        "other_inc": E2B("266145031.37"), "inv_inc": E2B("96558622.32"), "assoc_inc": E2B("-2984635.20"),
        "fv": E2B("36192212.68"), "cred_imp": E2B("-727817342.49"), "asset_imp": E2B("-1300637092.52"),
        "asset_disp": E2B("-4638267.85"),
        "op_profit": E2B("11466454433.70"), "pbt": E2B("11459963161.04"),
        "itax": E2B("1851223389.07"), "np": E2B("9608739771.97"),
        "np_p": E2B("9439561800.25"), "np_k": E2B("9215604036.77"), "mi": E2B("169177971.72"),
    },
    "FY24": {  # 25AR 比较数
        "rev": E2B("77856966964.63"), "cost": E2B("54544610426.28"),
        "tax": E2B("403070046.62"), "sell": E2B("3760597360.02"),
        "admin": E2B("1200830749.71"), "rd": E2B("3163519949.94"),
        "fin_exp": E2B("290407496.71"), "int_exp": E2B("391866132.48"), "int_inc": E2B("256726871.75"),
        "fx_pnl": E2B("11751251.99"),
        "other_inc": E2B("365563129.42"), "inv_inc": E2B("419573893.25"), "assoc_inc": E2B("11318772.62"),
        "fv": E2B("64319431.00"), "cred_imp": E2B("-1002249850.96"), "asset_imp": E2B("-777799786.84"),
        "asset_disp": E2B("874902.51"),
        "op_profit": E2B("13564212653.73"), "pbt": E2B("13544291141.69"),
        "itax": E2B("2280063879.64"), "np": E2B("11264227262.05"),
        "np_p": E2B("11036278921.36"), "np_k": E2B("10692731577.61"), "mi": E2B("227948340.69"),
    },
    "FY25": {  # 25AR
        "rev": E2B("89184357325.77"), "cost": E2B("60795459298.16"),
        "tax": E2B("508765624.75"), "sell": E2B("4831817218.29"),
        "admin": E2B("1714657812.21"), "rd": E2B("4174970413.81"),
        "fin_exp": E2B("39552697.47"), "int_exp": E2B("346953688.50"), "int_inc": E2B("392523338.59"),
        "fx_pnl": E2B("-52981738.26"),
        "other_inc": E2B("624894345.25"), "inv_inc": E2B("671483574.19"), "assoc_inc": E2B("49941453.72"),
        "fv": E2B("62013683.93"), "cred_imp": E2B("-801847460.85"), "asset_imp": E2B("-1382675123.93"),
        "asset_disp": E2B("2225116.52"),
        "op_profit": E2B("16295228396.19"), "pbt": E2B("16259966657.59"),
        "itax": E2B("2727113118.68"), "np": E2B("13532853538.91"),
        "np_p": E2B("13461279955.37"), "np_k": E2B("12829035682.50"), "mi": E2B("71573583.54"),
    },
    "25H1": {  # 26H1 比较数
        "rev": E2B("43533124447.18"), "cost": E2B("28576035628.96"),
        "tax": E2B("265769360.44"), "sell": E2B("2289873322.58"),
        "admin": E2B("837696437.72"), "rd": E2B("2037242865.60"),
        "fin_exp": E2B("-263104953.21"), "int_exp": E2B("190776235.83"), "int_inc": E2B("189453225.66"),
        "fx_pnl": E2B("-328144327.73"),
        "other_inc": E2B("202997023.29"), "inv_inc": E2B("292118553.23"), "assoc_inc": E2B("18123692.23"),
        "fv": E2B("51119812.73"), "cred_imp": E2B("-263425240.74"), "asset_imp": E2B("-693292829.91"),
        "asset_disp": E2B("1191505.67"),
        "op_profit": E2B("9380320609.36"), "pbt": E2B("9368453260.59"),
        "itax": E2B("1538225926.20"), "np": E2B("7830227334.39"),
        "np_p": E2B("7734577947.85"), "np_k": E2B("7495238617.70"), "mi": E2B("95649386.54"),
    },
    "9M25": {  # 26Q3 比较数 / 25Q3
        "rev": E2B("66401909119.56"), "cost": E2B("43242431633.59"),
        "tax": E2B("398383896.13"), "sell": E2B("3534607844.15"),
        "admin": E2B("1272460283.69"), "rd": E2B("3140488693.44"),
        "fin_exp": E2B("-121811240.13"), "int_exp": E2B("273187496.95"), "int_inc": E2B("295683936.42"),
        "other_inc": E2B("412817537.72"), "inv_inc": E2B("461721099.06"), "assoc_inc": E2B("54712505.00"),
        "fv": E2B("58124631.90"), "cred_imp": E2B("-323132072.02"), "asset_imp": E2B("-957297010.33"),
        "asset_disp": E2B("3349549.94"),
        "op_profit": E2B("14590931744.96"), "pbt": E2B("14580491715.68"),
        "itax": E2B("2626051034.54"), "np": E2B("11954440681.14"),
        "np_p": E2B("11881223611.34"), "np_k": E2B("11485846885.68"), "mi": E2B("73217069.80"),
    },
    "26Q1": {  # 26Q1
        "rev": E2B("15560645284.03"), "cost": E2B("10384718463.61"),
        "tax": E2B("62723855.48"), "sell": E2B("985492881.67"),
        "admin": E2B("359164211.34"), "rd": E2B("974255952.19"),
        "fin_exp": E2B("327560340.11"), "int_exp": E2B("47502933.70"), "int_inc": E2B("118688137.61"),
        "other_inc": E2B("194307495.86"), "inv_inc": E2B("145493086.54"), "assoc_inc": E2B("-9513265.39"),
        "fv": E2B("80128206.97"), "cred_imp": E2B("-46242595.48"), "asset_imp": E2B("-181199382.55"),
        "asset_disp": E2B("919907.98"),
        "op_profit": E2B("2660136298.95"), "pbt": E2B("2657683267.00"),
        "itax": E2B("411749525.27"), "np": E2B("2245933741.73"),
        "np_p": E2B("2291269562.74"), "np_k": E2B("2032367774.89"), "mi": E2B("-45335821.01"),
    },
    "26H1": {  # 26H1
        "rev": E2B("30912265605.12"), "cost": E2B("19808104013.62"),
        "tax": E2B("127843930.13"), "sell": E2B("2129530868.76"),
        "admin": E2B("749785337.71"), "rd": E2B("2095282391.75"),
        "fin_exp": E2B("368196606.04"), "int_exp": E2B("102961407.15"), "int_inc": E2B("391509294.87"),
        "fx_pnl": E2B("586808023.63"),
        "other_inc": E2B("305594041.57"), "inv_inc": E2B("326804458.53"), "assoc_inc": E2B("18515350.53"),
        "fv": E2B("668995588.23"), "cred_imp": E2B("-302789526.08"), "asset_imp": E2B("-293504286.12"),
        "asset_disp": E2B("1644816.52"),
        "op_profit": E2B("6340267549.76"), "pbt": E2B("6340722286.69"),
        "itax": E2B("1181724574.02"), "np": E2B("5158997712.67"),
        "np_p": E2B("5258509295.38"), "np_k": E2B("4275499654.46"), "mi": E2B("-99511582.71"),
    },
    "9M26": {  # 26Q3
        "rev": E2B("48862539355.74"), "cost": E2B("32472260171.67"),
        "tax": E2B("208814123.43"), "sell": E2B("3408294658.13"),
        "admin": E2B("1169943216.29"), "rd": E2B("3265974748.14"),
        "fin_exp": E2B("501111762.57"), "int_exp": E2B("180878743.99"), "int_inc": E2B("587470535.76"),
        "other_inc": E2B("509407181.65"), "inv_inc": E2B("405141095.24"), "assoc_inc": E2B("34792765.49"),
        "fv": E2B("118965767.43"), "cred_imp": E2B("-450534216.68"), "asset_imp": E2B("-563514747.51"),
        "asset_disp": E2B("-4089049.78"),
        "op_profit": E2B("7851516705.86"), "pbt": E2B("7845591270.44"),
        "itax": E2B("1395263441.40"), "np": E2B("6450327829.04"),
        "np_p": E2B("6599041239.80"), "np_k": E2B("5968134651.38"), "mi": E2B("-148713410.76"),
    },
}

# Verify statutory income statement arithmetic for every period
for p, d in is_b.items():
    check_eq(f"{p} NP=NP_p+MI", d["np_p"] + d["mi"], d["np"], "0.0001")
    check_eq(f"{p} NP=PBT-itax", d["pbt"] - d["itax"], d["np"], "0.0001")
    calc_op = (d["rev"] - d["cost"] - d["tax"] - d["sell"] - d["admin"] - d["rd"] - d["fin_exp"]
               + d["other_inc"] + d["inv_inc"] + d["fv"] + d["cred_imp"] + d["asset_imp"] + d["asset_disp"])
    check_eq(f"{p} 营业利润勾稽", calc_op, d["op_profit"], "0.001")

# Single quarters
def sub_dict(a, b):
    return {k: a[k] - b[k] for k in a if k in b}

q25_3 = sub_dict(is_b["9M25"], is_b["25H1"])
q25_4 = sub_dict(is_b["FY25"], is_b["9M25"])
q26_2 = sub_dict(is_b["26H1"], is_b["26Q1"])
q26_3 = sub_dict(is_b["9M26"], is_b["26H1"])
ttm = {k: q25_4[k] + is_b["9M26"][k] for k in q25_4}

# Cross-check 25AR P10 quarterly disclosures
check_eq("25Q3单季营收=25AR P10", q25_3["rev"], E2B("22868784672.38"), "0.0001")
check_eq("25Q4单季营收=25AR P10", q25_4["rev"], E2B("22782448206.21"), "0.0001")
check_eq("25Q3单季归母=25AR P10", q25_3["np_p"], E2B("4146645663.49"), "0.0001")
check_eq("25Q4单季归母=25AR P10", q25_4["np_p"], E2B("1580056344.03"), "0.0001")
check_eq("25Q4单季扣非=25AR P10", q25_4["np_k"], E2B("1343188796.82"), "0.0001")

# Cross-check 26Q3 quarterly disclosures (26Q3 P2)
check_eq("26Q3单季营收=季报", q26_3["rev"], E2B("17950273750.62"), "0.0001")
check_eq("26Q3单季归母=季报", q26_3["np_p"], E2B("1340531944.42"), "0.0001")
check_eq("26Q3单季扣非=季报", q26_3["np_k"], E2B("1692634996.92"), "0.0001")

# Gross margins (%)
gm = {}
for name, d in [("FY23", is_b["FY23"]), ("FY24", is_b["FY24"]), ("FY25", is_b["FY25"]),
                ("25H1", is_b["25H1"]), ("9M25", is_b["9M25"]), ("25Q3", q25_3), ("25Q4", q25_4),
                ("26Q1", is_b["26Q1"]), ("26Q2", q26_2), ("26H1", is_b["26H1"]),
                ("26Q3", q26_3), ("9M26", is_b["9M26"]), ("TTM", ttm)]:
    gm[name] = (D("1") - d["cost"] / d["rev"]) * D("100")

check_eq("FY23综合毛利率(重述后%)", Q2(gm["FY23"]), "27.18", "0.01")
check_eq("FY24综合毛利率(%)", Q2(gm["FY24"]), "29.94", "0.01")
check_eq("FY25综合毛利率(%)", Q2(gm["FY25"]), "31.83", "0.01")
check_eq("25Q4单季毛利率(%)", Q2(gm["25Q4"]), "22.95", "0.01")
check_eq("26Q1综合毛利率(%)", Q2(gm["26Q1"]), "33.26", "0.01")
check_eq("26Q2综合毛利率(%)", Q2(gm["26Q2"]), "38.62", "0.01")
check_eq("26H1综合毛利率(%)", Q2(gm["26H1"]), "35.92", "0.01")
check_eq("26Q3综合毛利率(%)", Q2(gm["26Q3"]), "29.45", "0.01")
check_eq("9M26综合毛利率(%)", Q2(gm["9M26"]), "33.54", "0.01")
check_eq("TTM综合毛利率(%)", Q2(gm["TTM"]), "30.18", "0.01")

# YoY checks
check_eq("9M26营收YoY(%)", Q2((is_b["9M26"]["rev"] / is_b["9M25"]["rev"] - D("1")) * D("100")), "-26.41", "0.01")
check_eq("9M26归母YoY(%)", Q2((is_b["9M26"]["np_p"] / is_b["9M25"]["np_p"] - D("1")) * D("100")), "-44.46", "0.01")
check_eq("9M26扣非YoY(%)", Q2((is_b["9M26"]["np_k"] / is_b["9M25"]["np_k"] - D("1")) * D("100")), "-48.04", "0.01")
check_eq("26Q3单季营收YoY(%)", Q2((q26_3["rev"] / q25_3["rev"] - D("1")) * D("100")), "-21.51", "0.01")
check_eq("26Q3单季归母YoY(%)", Q2((q26_3["np_p"] / q25_3["np_p"] - D("1")) * D("100")), "-67.67", "0.01")
check_eq("26Q3单季扣非YoY(%)", Q2((q26_3["np_k"] / q25_3["np_k"] - D("1")) * D("100")), "-57.58", "0.01")
check_eq("26Q3单季公允价值变动收益(亿元)", Q2(q26_3["fv"]), "-5.50", "0.01")

# 25AR incentive fund reconciliation: 143.2284 - 134.6128 = 8.61565 亿 (税后) -> ~10 亿税前!
np_ex_incentive_25 = E2B("14322844955.37")
incentive_after_tax_25 = np_ex_incentive_25 - is_b["FY25"]["np_p"]
check_eq("FY25专项激励基金税后影响(亿元)", Q2(incentive_after_tax_25), "8.62", "0.01")

# R&D ratios & zero capitalization
rd_ratio_25 = is_b["FY25"]["rd"] / is_b["FY25"]["rev"] * D("100")
rd_ratio_9m26 = is_b["9M26"]["rd"] / is_b["9M26"]["rev"] * D("100")
check_eq("FY25研发费用率(%)", Q2(rd_ratio_25), "4.68", "0.01")
check_eq("9M26研发费用率(%)", Q2(rd_ratio_9m26), "6.68", "0.01")

# ==============================================================================
# 4. 分产品、分地区与单位经济性（GW / GWh）
# ==============================================================================
seg = {
    "inverter": {
        "FY23_rev": E2B("27653073535.51"), "FY23_gw": D("130"), "FY23_gm_orig": D("37.93"),
        "FY24_rev": E2B("29127038840.90"), "FY24_cost": E2B("20128005523.30"), "FY24_gw": D("147"),
        "FY25_rev": E2B("31136227796.45"), "FY25_cost": E2B("20343111393.30"), "FY25_gw": D("143"),
        "26H1_rev": E2B("12388453592.48"), "26H1_cost": E2B("7095850685.20"),
    },
    "storage": {
        "FY23_rev": E2B("17801524369.61"), "FY23_gwh": D("10.5"), "FY23_gm_orig": D("37.47"),
        "FY24_rev": E2B("24959166127.81"), "FY24_cost": E2B("15800853291.38"), "FY24_gwh": D("28"),
        "FY25_rev": E2B("37286578546.48"), "FY25_cost": E2B("23682105488.49"), "FY25_gwh": D("43"),
        "26H1_rev": E2B("15455765101.22"), "26H1_cost": E2B("10443361762.81"),
    },
    "dev": {
        "FY23_rev": E2B("24733981049.88"), "FY23_gm_orig": D("16.36"),
        "FY24_rev": E2B("21003004297.89"), "FY24_cost": E2B("16928415601.21"), "FY24_dgw": D("4.82"), "FY24_dpx": D("3.06"),
        "FY25_rev": E2B("16559405664.57"), "FY25_cost": E2B("14158446561.52"), "FY25_dgw": D("3.22"), "FY25_dpx": D("2.74"),
        "26H1_rev": E2B("1257637111.98"), "26H1_dgw": D("0.27"), "26H1_dpx": D("1.76"),
    },
    "china": {
        "FY23_rev": E2B("38881345230.41"), "FY23_gm_orig": D("20.73"),
        "FY24_rev": E2B("41562998555.18"), "FY24_cost": E2B("32873989804.32"),
        "FY25_rev": E2B("35192739598.85"), "FY25_cost": E2B("28593150240.79"),
        "25H1_rev": E2B("18154605903.14"), "26H1_rev": E2B("8222457801.52"),
    },
    "overseas": {
        "FY23_rev": E2B("33369329709.05"), "FY23_gm_orig": D("41.57"),
        "FY24_rev": E2B("36293968409.45"), "FY24_cost": E2B("21670620621.96"),
        "FY25_rev": E2B("53991617726.92"), "FY25_cost": E2B("32202309057.37"),
        "25H1_rev": E2B("25378518544.04"), "26H1_rev": E2B("22689807803.60"),
    },
}

inv_gm_24 = (D("1") - seg["inverter"]["FY24_cost"] / seg["inverter"]["FY24_rev"]) * D("100")
inv_gm_25 = (D("1") - seg["inverter"]["FY25_cost"] / seg["inverter"]["FY25_rev"]) * D("100")
inv_gm_26h1 = (D("1") - seg["inverter"]["26H1_cost"] / seg["inverter"]["26H1_rev"]) * D("100")
sto_gm_24 = (D("1") - seg["storage"]["FY24_cost"] / seg["storage"]["FY24_rev"]) * D("100")
sto_gm_25 = (D("1") - seg["storage"]["FY25_cost"] / seg["storage"]["FY25_rev"]) * D("100")
sto_gm_26h1 = (D("1") - seg["storage"]["26H1_cost"] / seg["storage"]["26H1_rev"]) * D("100")
cn_gm_24 = (D("1") - seg["china"]["FY24_cost"] / seg["china"]["FY24_rev"]) * D("100")
cn_gm_25 = (D("1") - seg["china"]["FY25_cost"] / seg["china"]["FY25_rev"]) * D("100")
ov_gm_24 = (D("1") - seg["overseas"]["FY24_cost"] / seg["overseas"]["FY24_rev"]) * D("100")
ov_gm_25 = (D("1") - seg["overseas"]["FY25_cost"] / seg["overseas"]["FY25_rev"]) * D("100")

check_eq("FY24逆变器毛利率(%)", Q2(inv_gm_24), "30.90", "0.01")
check_eq("FY25逆变器毛利率(%)", Q2(inv_gm_25), "34.66", "0.01")
check_eq("26H1逆变器毛利率(%)", Q2(inv_gm_26h1), "42.72", "0.01")
check_eq("FY24储能毛利率(%)", Q2(sto_gm_24), "36.69", "0.01")
check_eq("FY25储能毛利率(%)", Q2(sto_gm_25), "36.49", "0.01")
check_eq("26H1储能毛利率(%)", Q2(sto_gm_26h1), "32.43", "0.01")
check_eq("FY25中国大陆毛利率(%)", Q2(cn_gm_25), "18.75", "0.01")
check_eq("FY25海外毛利率(%)", Q2(ov_gm_25), "40.36", "0.01")
check_eq("FY25海外毛利贡献占比(%)", Q2((seg["overseas"]["FY25_rev"] - seg["overseas"]["FY25_cost"]) / (is_b["FY25"]["rev"] - is_b["FY25"]["cost"]) * D("100")), "76.76", "0.01")
check_eq("FY25海外营收占比(%)", Q2(seg["overseas"]["FY25_rev"] / is_b["FY25"]["rev"] * D("100")), "60.54", "0.01")
check_eq("26H1海外营收占比(%)", Q2(seg["overseas"]["26H1_rev"] / is_b["26H1"]["rev"] * D("100")), "73.40", "0.01")
check_eq("26H1储能占营收比(%)", Q2(seg["storage"]["26H1_rev"] / is_b["26H1"]["rev"] * D("100")), "50.00", "0.01")
check_eq("26H1新能源投资开发YoY(%)", Q2((seg["dev"]["26H1_rev"] / E2B("8397881016.13") - D("1")) * D("100")), "-85.02", "0.01")

# Unit revenue (ASP proxy) — 1 GWh = 10 亿 Wh; 亿元 / GWh = 10^-1 元/Wh -> divide by 10!
sto_asp_23 = seg["storage"]["FY23_rev"] / seg["storage"]["FY23_gwh"] / D("10")  # 元/Wh
sto_asp_24 = seg["storage"]["FY24_rev"] / seg["storage"]["FY24_gwh"] / D("10")
sto_asp_25 = seg["storage"]["FY25_rev"] / seg["storage"]["FY25_gwh"] / D("10")
inv_asp_23 = seg["inverter"]["FY23_rev"] / seg["inverter"]["FY23_gw"] / D("10")  # 元/W
inv_asp_24 = seg["inverter"]["FY24_rev"] / seg["inverter"]["FY24_gw"] / D("10")
inv_asp_25 = seg["inverter"]["FY25_rev"] / seg["inverter"]["FY25_gw"] / D("10")

check_eq("FY23储能单Wh表观均价(元/Wh)", Q2(sto_asp_23), "1.70", "0.01")
check_eq("FY24储能单Wh表观均价(元/Wh)", Q2(sto_asp_24), "0.89", "0.01")
check_eq("FY25储能单Wh表观均价(元/Wh)", Q2(sto_asp_25), "0.87", "0.01")
check_eq("FY23逆变器单W表观均价(元/W)", Q3(inv_asp_23), "0.213", "0.001")
check_eq("FY24逆变器单W表观均价(元/W)", Q3(inv_asp_24), "0.198", "0.001")
check_eq("FY25逆变器单W表观均价(元/W)", Q3(inv_asp_25), "0.218", "0.001")

# ==============================================================================
# 5. 四层净现金拆壳桥（25YE / 26H1 / 26Q3）与刚性负债防重计核验
# ==============================================================================
bs = {
    "25YE": {
        "cash": E2B("22830813801.40"), "trading_fa": E2B("10998373082.45"),
        "restricted_cash": E2B("832849085.50"), "overseas_cash": E2B("1646753344.95"),
        "st_debt": E2B("2422445831.62"), "curr_ncl": E2B("505285183.12"),
        "lt_debt": E2B("3064882285.75"), "lease": E2B("373415158.11"),
        "lt_payable": E2B("1708740672.31"),  # 含未进1Y的融资租赁+回购权投资款+非金融借款
        "trading_fl": E2B("190782140.93"), "deriv_fl": D("0"),
        "provisions": E2B("5700814735.06"), "warranty": E2B("5568917783.49"),
        "inventory": E2B("27255416854.83"), "prepay": E2B("1340443522.85"),
        "ar": E2B("23499559286.28"), "ar_notes": E2B("1233619771.56"), "ar_fin": E2B("1782439348.21"),
        "contract_asset": E2B("1658609112.80"),
        "ap_notes": E2B("15562127005.53"), "ap": E2B("21073707627.27"), "contract_liab": E2B("10655117674.16"),
        "total_assets": E2B("118679392074.17"), "total_liab": E2B("68907524405.28"),
        "eq_p": E2B("46610878177.03"), "mi_eq": E2B("3160989491.86"), "eq_tot": E2B("49771867668.89"),
        "parent_cash": E2B("17784949103.97"), "parent_tfa": E2B("10327224600.51"),
        "parent_ret": E2B("30514173625.59"),
    },
    "26H1": {
        "cash": E2B("31523135504.44"), "trading_fa": E2B("4045499315.58"),
        "trading_fa_equity_tools": E2B("1402983576.34"),
        "restricted_cash": E2B("662564744.10"), "overseas_cash": E2B("1765372454.11"),
        "st_debt": E2B("2541767016.14"), "curr_ncl": E2B("1461429731.81"),
        "lt_debt": E2B("3518752902.21"), "lease": E2B("327041822.96"),
        "lt_payable": E2B("818136390.15"),
        "trading_fl": E2B("140183154.79"), "deriv_fl": E2B("239780602.80"),
        "provisions": E2B("5883027423.36"), "warranty": E2B("5683132243.94"),
        "inventory": E2B("32153103713.37"), "prepay": E2B("4712837317.65"),
        "ar": E2B("20899139907.24"), "ar_notes": E2B("2334356465.16"), "ar_fin": E2B("690405891.56"),
        "contract_asset": E2B("1486388698.23"),
        "ap_notes": E2B("19798413009.46"), "ap": E2B("20675437960.28"), "contract_liab": E2B("11655597338.42"),
        "total_assets": E2B("127091294044.05"), "total_liab": E2B("73909585380.75"),
        "eq_p": E2B("50140072624.48"), "mi_eq": E2B("3041636038.82"), "eq_tot": E2B("53181708663.30"),
        "parent_cash": E2B("26430064872.53"), "parent_tfa": E2B("2425647044.40"),
        "parent_ret": E2B("30054291549.57"),
    },
    "26Q3": {
        "cash": E2B("27338143417.69"), "trading_fa": E2B("4528132286.25"),
        "restricted_cash": E2B("662564744.10"),  # 锚定 26H1 受限货币资金（条件测算）
        "st_debt": E2B("3285246562.38"), "curr_ncl": E2B("1319521467.11"),
        "lt_debt": E2B("2875767248.23"), "lease": E2B("446061445.86"),
        "lt_payable": E2B("963474634.00"),
        "trading_fl": E2B("79271243.68"), "deriv_fl": E2B("646449960.00"),
        "provisions": E2B("5846278479.77"),
        "inventory": E2B("40971756327.98"), "prepay": E2B("5430218579.33"),
        "ar": E2B("21838325604.35"), "ar_notes": E2B("2193909421.38"), "ar_fin": E2B("677056017.53"),
        "contract_asset": E2B("1549100018.61"),
        "ap_notes": E2B("20992357319.54"), "ap": E2B("25618111360.00"), "contract_liab": E2B("14665501338.50"),
        "other_nl_fa": E2B("2423021356.47"), "lte": E2B("856949013.53"),
        "total_assets": E2B("136734279409.10"), "total_liab": E2B("84277640100.03"),
        "eq_p": E2B("49444569208.60"), "mi_eq": E2B("3012070100.47"), "eq_tot": E2B("52456639309.07"),
    },
}

# Balance sheet identities
for p, b in bs.items():
    check_eq(f"{p} 资产=负债+权益", b["total_liab"] + b["eq_tot"], b["total_assets"], "0.0001")
    check_eq(f"{p} 总权益=归母+少数", b["eq_p"] + b["mi_eq"], b["eq_tot"], "0.0001")

# Verify 26H1 1Y non-current liabilities exact sum
curr_ncl_sum_26h1 = E2B("315723227.70") + E2B("1073609435.58") + E2B("69568117.28") + E2B("2528951.25")
check_eq("26H1 一年内到期非流动负债明细闭合", curr_ncl_sum_26h1, bs["26H1"]["curr_ncl"], "0.0001")

# Verify 26H1 inventory breakdown exact sum
inv_sum_26h1 = E2B("6926242123.85") + E2B("1121633789.45") + E2B("17721268096.62") + E2B("6383959703.45")
check_eq("26H1 存货分类账面价值闭合", inv_sum_26h1, bs["26H1"]["inventory"], "0.0001")

# Verify 26H1 warranty % of provisions
warr_ratio_26h1 = bs["26H1"]["warranty"] / bs["26H1"]["provisions"] * D("100")
check_eq("26H1 保证类质保占预计负债(%)", Q2(warr_ratio_26h1), "96.60", "0.01")
warr_ratio_25ye = bs["25YE"]["warranty"] / bs["25YE"]["provisions"] * D("100")
check_eq("25YE 保证类质保占预计负债(%)", Q2(warr_ratio_25ye), "97.69", "0.01")

# 26Q3 debt & net cash tiers
b3 = bs["26Q3"]
broad_cash_26q3 = b3["cash"] + b3["trading_fa"]
avail_cash_26q3 = broad_cash_26q3 - b3["restricted_cash"]
conv_debt_26q3 = b3["st_debt"] + b3["curr_ncl"] + b3["lt_debt"] + b3["lease"]
full_debt_26q3 = conv_debt_26q3 + b3["lt_payable"]  # 含未进1Y的融资租赁+回购权投资款
fl_fin_26q3 = b3["trading_fl"] + b3["deriv_fl"]

net_cash_t1 = b3["cash"] - conv_debt_26q3               # 狭义净现金（货币资金 - 常规有息债）
net_cash_t2 = avail_cash_26q3 - full_debt_26q3          # 可用广义净现金（扣全口径刚性债含长期应付款）
net_cash_t2b = net_cash_t2 - fl_fin_26q3                # 再扣交易性+衍生金融负债
net_cash_t3 = net_cash_t2 - b3["provisions"]            # 极端再扣58.46亿预计负债（质保金）

# Check also 25YE & 26H1 full debt
full_debt_25ye = bs["25YE"]["st_debt"] + bs["25YE"]["curr_ncl"] + bs["25YE"]["lt_debt"] + bs["25YE"]["lease"] + bs["25YE"]["lt_payable"]
full_debt_26h1 = bs["26H1"]["st_debt"] + bs["26H1"]["curr_ncl"] + bs["26H1"]["lt_debt"] + bs["26H1"]["lease"] + bs["26H1"]["lt_payable"]

ex_cash_mv_t2 = mv_total - net_cash_t2
ev_t2 = ex_cash_mv_t2 + b3["mi_eq"]  # 合并EV（含账面少数股东权益30.12亿）

check_eq("26Q3 广义现金(亿元)", Q2(broad_cash_26q3), "318.66", "0.01")
check_eq("26Q3 可用广义现金(锚26H1受限,亿元)", Q2(avail_cash_26q3), "312.04", "0.01")
check_eq("26Q3 常规有息债(亿元)", Q2(conv_debt_26q3), "79.27", "0.01")
check_eq("26Q3 全口径刚性金融负债(含长期应付款,亿元)", Q2(full_debt_26q3), "88.90", "0.01")
check_eq("26Q3 Tier I 狭义净现金(亿元)", Q2(net_cash_t1), "194.12", "0.01")
check_eq("26Q3 Tier II 可用广义净现金(亿元)", Q2(net_cash_t2), "223.14", "0.01")
check_eq("26Q3 Tier IIb 扣衍生交易负债净现金(亿元)", Q2(net_cash_t2b), "215.88", "0.01")
check_eq("26Q3 Tier III 极端全扣质保预计负债净现金(亿元)", Q2(net_cash_t3), "164.67", "0.02")
check_eq("26Q3 Tier II净现金占总市值(%)", Q2(net_cash_t2 / mv_total * D("100")), "17.26", "0.01")
check_eq("26Q3 扣Tier II净现金 Ex-Cash MV(亿元)", Q2(ex_cash_mv_t2), "1069.92", "0.02")
check_eq("26Q3 合并 EV_T2(含MI 30.12亿,亿元)", Q2(ev_t2), "1100.04", "0.02")
check_eq("26Q3 资产负债率(%)", Q2(b3["total_liab"] / b3["total_assets"] * D("100")), "61.64", "0.01")

# Working capital alerts
check_eq("26Q3 存货较年初增幅(%)", Q2((b3["inventory"] / bs["25YE"]["inventory"] - D("1")) * D("100")), "50.33", "0.01")
check_eq("26Q3 预付款较年初增幅(%)", Q2((b3["prepay"] / bs["25YE"]["prepay"] - D("1")) * D("100")), "305.11", "0.01")
check_eq("26Q3 存货占总资产(%)", Q2(b3["inventory"] / b3["total_assets"] * D("100")), "29.96", "0.01")
ap_float_26q3 = b3["ap_notes"] + b3["ap"]
ar_all_26q3 = b3["ar"] + b3["ar_notes"] + b3["ar_fin"] + b3["contract_asset"]
check_eq("26Q3 应付票据+账款浮存金(亿元)", Q2(ap_float_26q3), "466.10", "0.01")
check_eq("26Q3 广义应收+合同资产(亿元)", Q2(ar_all_26q3), "262.58", "0.01")
check_eq("26Q3 存货占归母净资产(%)", Q2(b3["inventory"] / b3["eq_p"] * D("100")), "82.86", "0.01")

# Parent standalone cash coverage
parent_cash_26h1 = bs["26H1"]["parent_cash"] + bs["26H1"]["parent_tfa"]
check_eq("26H1 母公司广义现金(亿元)", Q2(parent_cash_26h1), "288.56", "0.01")
check_eq("26H1 母公司未分配利润(亿元)", Q2(bs["26H1"]["parent_ret"]), "300.54", "0.01")

# ==============================================================================
# 6. 现金流、D&A/EBITDA 与常态 True FCFE 闭环（FY23 - TTM）
# ==============================================================================
cf = {
    "FY23": {
        "ocf": E2B("6981838977.28"), "capex": E2B("2741238644.00"),
        "div_int": E2B("640318279.02"), "mi_div": E2B("37595727.30"),
        "fx_cf": E2B("24738607.63"),
    },
    "FY24": {
        "ocf": E2B("12068326644.66"), "capex": E2B("2785952760.93"),
        "div_int": E2B("1737973100.43"), "mi_div": E2B("0"),
        "fx_cf": E2B("-23849279.49"),
    },
    "FY25": {
        "ocf": E2B("16917778579.11"), "capex": E2B("3008018823.60"),
        "div_int": E2B("4448237949.52"), "mi_div": E2B("60867829.41"),
        "fx_cf": E2B("-72321267.29"),
    },
    "9M25": {
        "ocf": E2B("9913690247.24"), "capex": E2B("2059134990.13"),
        "mi_div": E2B("60889329.41"), "fx_cf": E2B("-2077268.61"),
    },
    "26Q1": {
        "ocf": E2B("1208404186.03"), "capex": E2B("654404859.12"),
        "mi_div": D("0"), "fx_cf": E2B("-217744836.10"),
    },
    "26H1": {
        "ocf": E2B("3735133201.04"), "capex": E2B("1174747639.47"),
        "mi_div": E2B("6713393.35"), "fx_cf": E2B("-491361775.87"),
    },
    "9M26": {
        "ocf": E2B("3647616985.34"), "capex": E2B("2037388288.23"),
        "mi_div": E2B("6713393.35"), "fx_cf": E2B("-709697827.64"),
        "staff_paid": E2B("7422288275.73"), "tax_refund": E2B("2618386474.22"),
    },
}

q26_2_ocf = cf["26H1"]["ocf"] - cf["26Q1"]["ocf"]
q26_3_ocf = cf["9M26"]["ocf"] - cf["26H1"]["ocf"]
q26_3_capex = cf["9M26"]["capex"] - cf["26H1"]["capex"]
q26_3_fcf = q26_3_ocf - q26_3_capex
ttm_ocf = cf["FY25"]["ocf"] - cf["9M25"]["ocf"] + cf["9M26"]["ocf"]
ttm_capex = cf["FY25"]["capex"] - cf["9M25"]["capex"] + cf["9M26"]["capex"]
ttm_fcf = ttm_ocf - ttm_capex
ttm_mi_div = cf["FY25"]["mi_div"] - cf["9M25"]["mi_div"] + cf["9M26"]["mi_div"]
ttm_true_fcfe = ttm_fcf - ttm["int_exp"] - ttm_mi_div

check_eq("26Q2单季OCF(亿元)", Q2(q26_2_ocf), "25.27", "0.01")
check_eq("26Q3单季OCF转负(亿元)", Q2(q26_3_ocf), "-0.88", "0.01")
check_eq("26Q3单季Capex(亿元)", Q2(q26_3_capex), "8.63", "0.01")
check_eq("26Q3单季简化FCF(亿元)", Q2(q26_3_fcf), "-9.50", "0.01")
check_eq("9M26 OCF YoY(%)", Q2((cf["9M26"]["ocf"] / cf["9M25"]["ocf"] - D("1")) * D("100")), "-63.21", "0.01")
check_eq("TTM OCF(亿元)", Q2(ttm_ocf), "106.52", "0.01")
check_eq("TTM Capex(亿元)", Q2(ttm_capex), "29.86", "0.01")
check_eq("TTM 简化FCF(亿元)", Q2(ttm_fcf), "76.65", "0.01")
check_eq("TTM True FCFE代理(不含租赁本金,亿元)", Q2(ttm_true_fcfe), "74.04", "0.02")
check_eq("TTM True FCFE Yield(%)", Q2(ttm_true_fcfe / mv_total * D("100")), "5.73", "0.01")
check_eq("FY25 简化FCF(亿元)", Q2(cf["FY25"]["ocf"] - cf["FY25"]["capex"]), "139.10", "0.01")
check_eq("FY25 True FCFE代理(亿元)", Q2(cf["FY25"]["ocf"] - cf["FY25"]["capex"] - is_b["FY25"]["int_exp"] - cf["FY25"]["mi_div"]), "135.02", "0.01")

# D&A & EBITDA (FY24, FY25, 26H1年化)
da_fy24 = E2B("681989359.34") + E2B("101352815.73") + E2B("36601967.55") + E2B("45408578.64")
da_fy25 = E2B("1020777040.96") + E2B("91427464.14") + E2B("51526498.02") + E2B("48318213.43")
da_26h1 = E2B("589724858.58") + E2B("43278973.02") + E2B("39077287.46") + E2B("22362910.25")
ebitda_fy24 = is_b["FY24"]["pbt"] + is_b["FY24"]["int_exp"] + da_fy24
ebitda_fy25 = is_b["FY25"]["pbt"] + is_b["FY25"]["int_exp"] + da_fy25
ebitda_26h1 = is_b["26H1"]["pbt"] + is_b["26H1"]["int_exp"] + da_26h1
ebitda_26h1_ann = ebitda_26h1 * D("2")

check_eq("FY24 D&A(亿元)", Q2(da_fy24), "8.65", "0.01")
check_eq("FY25 D&A(亿元)", Q2(da_fy25), "12.12", "0.01")
check_eq("26H1 D&A(亿元)", Q2(da_26h1), "6.94", "0.01")
check_eq("FY25 EBITDA(亿元)", Q2(ebitda_fy25), "178.19", "0.01")
check_eq("26H1年化 EBITDA(亿元)", Q2(ebitda_26h1_ann), "142.76", "0.01")

# ==============================================================================
# 7. 估值锚与股息率（2026-12-29 现价 62.37 元）
# ==============================================================================
bvps_tot = b3["eq_p"] / sh_total * D("100000000")
bvps_eff = b3["eq_p"] / sh_eff_26q3 * D("100000000")
pe_ttm = mv_total / ttm["np_p"]
pe_k_ttm = mv_total / ttm["np_k"]
pe_fy25 = mv_total / is_b["FY25"]["np_p"]
pe_ann_9m26 = mv_total / (is_b["9M26"]["np_p"] * D("4") / D("3"))
pb_tot = close_1229 / bvps_tot
ex_cash_pe_ttm = ex_cash_mv_t2 / ttm["np_p"]
ex_cash_pe_fy25 = ex_cash_mv_t2 / is_b["FY25"]["np_p"]
ev_ebitda_fy25 = ev_t2 / ebitda_fy25
ev_ebitda_26h1ann = ev_t2 / ebitda_26h1_ann

# 股息与派息率
div_fy24_amt = E2B("2216725885.88")  # 2025-06-05 实施每10股10.80元（精确 2,052,524,361 * 1.08 = 2,216,726,309.88）
div_25h1_amt = E2B("1950182097.95")  # 10派9.50元
div_25h2_amt = E2B("1420481100.09")  # 10派6.90元
div_26h1_amt = E2B("1316790022.40")  # 10派6.40元
div_fy25_amt = div_25h1_amt + div_25h2_amt
div_ttm_amt = div_25h2_amt + div_26h1_amt
dps_fy25 = D("0.95") + D("0.69")     # 1.64 元/股（按参分股本）
dps_ttm = D("0.69") + D("0.64")      # 1.33 元/股（按参分股本）
dps_ttm_tot_norm = div_ttm_amt / sh_total * D("100000000")  # 按总股本折算

dy_ttm_exempt = dps_ttm / close_1229 * D("100")
dy_ttm_10 = dy_ttm_exempt * D("0.9")
dy_fy25_exempt = dps_fy25 / close_1229 * D("100")
payout_fy25 = div_fy25_amt / is_b["FY25"]["np_p"] * D("100")
payout_26h1 = div_26h1_amt / is_b["26H1"]["np_p"] * D("100")

check_eq("26Q3 BVPS(总股本,元)", Q2(bvps_tot), "23.85", "0.01")
check_eq("26Q3 BVPS(剔库存,元)", Q2(bvps_eff), "24.03", "0.01")
check_eq("TTM PE(×)", Q2(pe_ttm), "15.81", "0.02")
check_eq("TTM 扣非PE(×)", Q2(pe_k_ttm), "17.69", "0.02")
check_eq("FY25 PE(×)", Q2(pe_fy25), "9.61", "0.02")
check_eq("9M26年化PE(×)", Q2(pe_ann_9m26), "14.70", "0.02")
check_eq("PB(总股本,×)", Q2(pb_tot), "2.62", "0.02")
check_eq("扣Tier II净现金 Ex-Cash TTM PE(×)", Q2(ex_cash_pe_ttm), "13.08", "0.02")
check_eq("EV_T2 / FY25 EBITDA(×)", Q2(ev_ebitda_fy25), "6.17", "0.02")
check_eq("EV_T2 / 26H1年化EBITDA(×)", Q2(ev_ebitda_26h1ann), "7.71", "0.02")
check_eq("FY25派现总额(亿元)", Q2(div_fy25_amt), "33.71", "0.01")
check_eq("FY25现金派息率(%)", Q2(payout_fy25), "25.04", "0.01")
check_eq("26H1现金派息率(%)", Q2(payout_26h1), "25.04", "0.01")
check_eq("TTM派现总额(亿元)", Q2(div_ttm_amt), "27.37", "0.01")
check_eq("TTM股息率(免税,%)", Q2(dy_ttm_exempt), "2.13", "0.01")
check_eq("TTM股息率(扣10%税,%)", Q2(dy_ttm_10), "1.92", "0.01")
check_eq("FY25静态股息率(%)", Q2(dy_fy25_exempt), "2.63", "0.01")

# ==============================================================================
# 8. 同业表折人民币市值核验（20只证券：14A + 6US）
# ==============================================================================
peer_table = []
for p in mkt["peers"]:
    if p["currency"] == "CNY":
        mv_cny = D(p["est_mv_1229_100m"])
        mv_orig = p["est_mv_1229_100m"]
        pe_ref = p.get("qt_pe_ttm_ref", "")
        pb_ref = p.get("qt_pb_ref", "")
    else:
        mv_orig = p["qt_mv_100m_usd"]
        mv_cny = D(mv_orig) * fx_usd
        pe_ref = p.get("qt_pe_ttm", "")
        pb_ref = ""
    peer_table.append({
        "symbol": p["symbol"], "name": p["name"], "market": p["market"],
        "currency": p["currency"], "close_1229": p["close_1229"],
        "mv_orig_100m": mv_orig, "mv_cny_100m": str(Q2(mv_cny)),
        "pe_ref": pe_ref, "pb_ref": pb_ref, "role": p["role"],
    })
check_true("同业表数量=20", len(peer_table) == 20, len(peer_table))

# ==============================================================================
# 9. 两大 4×4 条件敏感性矩阵（不设目标价、不赋主观概率）
# ==============================================================================
# 矩阵 A：2027E 合并营收 (亿元) × 综合归母净利率 (%)
revs_27 = [D("550"), D("700"), D("850"), D("1000")]
npms_27 = [D("8"), D("11"), D("14"), D("17")]
matrix_a = []
for r in revs_27:
    row = {"rev_100m": str(r), "cells": []}
    for m in npms_27:
        np_p = r * m / D("100")
        pe = mv_total / np_p
        ex_pe = ex_cash_mv_t2 / np_p
        roe = np_p / b3["eq_p"] * D("100")
        row["cells"].append({
            "npm_pct": str(m),
            "np_p_100m": str(Q2(np_p)),
            "pe": str(Q2(pe)),
            "ex_cash_pe": str(Q2(ex_pe)),
            "roe_pct": str(Q2(roe)),
        })
    matrix_a.append(row)

check_eq("矩阵A(700亿,11%)=77亿", matrix_a[1]["cells"][1]["np_p_100m"], "77.00", "0.01")
check_eq("矩阵A(850亿,14%)=119亿", matrix_a[2]["cells"][2]["np_p_100m"], "119.00", "0.01")

# 矩阵 B：稳态合并 OCF × 年度 Capex 及股权/基金投资
# 固定扣除：费用化利息 2.5 亿 + 少数股东股利 0.5 亿 + 租赁本金 1.0 亿 = 4.0 亿/年
# 对比基准：按 TTM 归母 81.79 亿的 25% 常规分红 (20.45 亿) 及 30% 分红 (24.54 亿)
ocfs = [D("50"), D("90"), D("130"), D("170")]
capexs = [D("20"), D("35"), D("50"), D("70")]
fixed_leak = D("4.0")
div_25_ref = Q2(ttm["np_p"] * D("0.25"))  # 20.45 亿
matrix_b = []
for o in ocfs:
    row = {"ocf_100m": str(o), "cells": []}
    for c in capexs:
        true_fcfe = o - c - fixed_leak
        fy_pct = true_fcfe / mv_total * D("100")
        surplus = true_fcfe - div_25_ref
        row["cells"].append({
            "capex_inv_100m": str(c),
            "true_fcfe_100m": str(Q2(true_fcfe)),
            "fcfe_yield_pct": str(Q2(fy_pct)),
            "surplus_after_25pct_div_100m": str(Q2(surplus)),
        })
    matrix_b.append(row)

check_eq("矩阵B(90,35)True FCFE=51亿", matrix_b[1]["cells"][1]["true_fcfe_100m"], "51.00", "0.01")
check_eq("矩阵B(130,35)True FCFE=91亿", matrix_b[2]["cells"][1]["true_fcfe_100m"], "91.00", "0.01")

# ==============================================================================
# 10. 汇总校验与落盘
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = sum(1 for c in checks if not c["ok"])

result = {
    "company": "阳光电源股份有限公司",
    "tickers": ["300274.SZ"],
    "benchmark_date": "2026-12-29",
    "summary": {"total_checks": len(checks), "passed": passed, "failed": failed},
    "market_and_fx": {
        "close_1229_cny": str(close_1229),
        "fx_usd_cny": str(fx_usd),
        "fx_eur_cny": str(fx_eur),
        "fx_hkd_cny": str(fx_hkd),
        "fx_100jpy_cny": str(fx_100jpy),
        "fx_gbp_cny": str(fx_gbp),
        "fx_aud_cny": str(fx_aud),
        "fx_cad_cny": str(fx_cad),
        "fx_cny_sar": str(fx_cny_sar),
        "fx_cny_aed": str(fx_cny_aed),
        "fx_cny_thb": str(fx_cny_thb),
        "min_52w_intraday": str(low_52w_intraday),
        "max_52w_intraday": str(high_52w_intraday),
        "min_52w_close": str(low_52w_close),
        "max_52w_close": str(high_52w_close),
        "dd_from_intraday_high_pct": str(Q2(dd_from_intraday_high)),
        "dd_from_close_high_pct": str(Q2(dd_from_close_high)),
    },
    "shares_and_mv": {
        "sh_total": str(sh_total),
        "treasury_260930": str(treasury_260930),
        "treasury_261130": str(treasury_261130),
        "sh_eff_26q3": str(sh_eff_26q3),
        "sh_eff_261130": str(sh_eff_261130),
        "mv_total_100m": str(Q2(mv_total)),
        "mv_eff_q3_100m": str(Q2(mv_eff_q3)),
        "mv_eff_1130_100m": str(Q2(mv_eff_1130)),
        "bb26_shares_1130": str(bb26_1130),
        "bb26_spend_1130_cny": str(bb26_spend_1130),
        "bb26_avg_px": str(Q2(bb26_avg_px)),
        "esop26_shares": str(esop26_shares),
        "esop26_avg_px": str(esop26_avg_px),
        "esop26_float_loss_pct": str(Q2(esop26_float_loss_pct)),
        "cao_shares": str(cao_shares),
        "cao_pledge": str(cao_pledge),
        "cao_pledge_pct": str(Q2(cao_pledge / cao_shares * D("100"))),
        "exec_sale_shares": str(exec_sale_shares),
        "exec_sale_avg_px": str(Q2(exec_sale_avg)),
    },
    "income_statement_100m": {
        k: {sk: str(Q2(sv)) for sk, sv in v.items()}
        for k, v in {
            "FY23": is_b["FY23"], "FY24": is_b["FY24"], "FY25": is_b["FY25"],
            "25H1": is_b["25H1"], "9M25": is_b["9M25"],
            "25Q3": q25_3, "25Q4": q25_4,
            "26Q1": is_b["26Q1"], "26Q2": q26_2, "26H1": is_b["26H1"],
            "26Q3": q26_3, "9M26": is_b["9M26"], "TTM": ttm,
        }.items()
    },
    "gross_margins_pct": {k: str(Q2(v)) for k, v in gm.items()},
    "balance_sheet_tiers_100m": {
        "full_debt_25ye": str(Q2(full_debt_25ye)),
        "full_debt_26h1": str(Q2(full_debt_26h1)),
        "conv_debt_26q3": str(Q2(conv_debt_26q3)),
        "full_debt_26q3": str(Q2(full_debt_26q3)),
        "broad_cash_26q3": str(Q2(broad_cash_26q3)),
        "avail_cash_26q3": str(Q2(avail_cash_26q3)),
        "net_cash_t1": str(Q2(net_cash_t1)),
        "net_cash_t2": str(Q2(net_cash_t2)),
        "net_cash_t2b": str(Q2(net_cash_t2b)),
        "net_cash_t3": str(Q2(net_cash_t3)),
        "ex_cash_mv_t2": str(Q2(ex_cash_mv_t2)),
        "ev_t2": str(Q2(ev_t2)),
        "ap_float_26q3": str(Q2(ap_float_26q3)),
        "ar_all_26q3": str(Q2(ar_all_26q3)),
        "parent_cash_26h1": str(Q2(parent_cash_26h1)),
    },
    "cashflow_100m": {
        "FY23": {k: str(Q2(v)) for k, v in cf["FY23"].items()},
        "FY24": {k: str(Q2(v)) for k, v in cf["FY24"].items()},
        "FY25": {k: str(Q2(v)) for k, v in cf["FY25"].items()},
        "26H1": {k: str(Q2(v)) for k, v in cf["26H1"].items()},
        "9M26": {k: str(Q2(v)) for k, v in cf["9M26"].items()},
        "26Q2_ocf": str(Q2(q26_2_ocf)),
        "26Q3_ocf": str(Q2(q26_3_ocf)),
        "26Q3_capex": str(Q2(q26_3_capex)),
        "26Q3_fcf": str(Q2(q26_3_fcf)),
        "ttm_ocf": str(Q2(ttm_ocf)),
        "ttm_capex": str(Q2(ttm_capex)),
        "ttm_fcf": str(Q2(ttm_fcf)),
        "ttm_true_fcfe_proxy": str(Q2(ttm_true_fcfe)),
        "da_fy24": str(Q2(da_fy24)),
        "da_fy25": str(Q2(da_fy25)),
        "da_26h1": str(Q2(da_26h1)),
        "ebitda_fy25": str(Q2(ebitda_fy25)),
        "ebitda_26h1_ann": str(Q2(ebitda_26h1_ann)),
    },
    "valuation": {
        "bvps_tot": str(Q2(bvps_tot)),
        "bvps_eff": str(Q2(bvps_eff)),
        "pe_ttm": str(Q2(pe_ttm)),
        "pe_k_ttm": str(Q2(pe_k_ttm)),
        "pe_fy25": str(Q2(pe_fy25)),
        "pe_ann_9m26": str(Q2(pe_ann_9m26)),
        "pb_tot": str(Q2(pb_tot)),
        "ex_cash_pe_ttm": str(Q2(ex_cash_pe_ttm)),
        "ev_ebitda_fy25": str(Q2(ev_ebitda_fy25)),
        "ev_ebitda_26h1ann": str(Q2(ev_ebitda_26h1ann)),
        "dps_fy25": str(dps_fy25),
        "dps_ttm": str(dps_ttm),
        "div_fy25_100m": str(Q2(div_fy25_amt)),
        "div_ttm_100m": str(Q2(div_ttm_amt)),
        "payout_fy25_pct": str(Q2(payout_fy25)),
        "dy_ttm_exempt_pct": str(Q2(dy_ttm_exempt)),
        "dy_ttm_10_pct": str(Q2(dy_ttm_10)),
        "dy_fy25_exempt_pct": str(Q2(dy_fy25_exempt)),
        "div_25_ref_100m": str(div_25_ref),
    },
    "peers": peer_table,
    "matrix_a_rev_x_npm": matrix_a,
    "matrix_b_ocf_x_capex": matrix_b,
    "checks": checks,
}

out_path = os.path.join(BASE_DIR, "阳光电源_立项复算_20261230.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"Summary: {passed}/{len(checks)} checks passed, {failed} failed.")
if failed > 0:
    for c in checks:
        if not c["ok"]:
            print("FAIL:", c)
    raise SystemExit(1)
print("Saved:", out_path)
