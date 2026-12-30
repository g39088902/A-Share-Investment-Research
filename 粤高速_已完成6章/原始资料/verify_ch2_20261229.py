#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
粤高速（000429.SZ / 200429.SZ）第 2 章 28 位 Decimal 精度程序化复算脚本
主题：《54.87 亿参股与金融资产组合穿透及三大梦想期权审计》
冻结截面：2026-12-28 同步收盘（A: 14.41 CNY / B: 9.50 HKD = 8.123165 CNY, HKD/CNY=0.85507）
"""

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

D = lambda x: Decimal(str(x))
YI = D("100000000")
WAN = D("10000")
R2 = lambda x: float(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))
R3 = lambda x: float(x.quantize(D("0.001"), rounding=ROUND_HALF_UP))
R4 = lambda x: float(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))

passed = 0
failed = []

def check(name, cond, detail=""):
    global passed
    if cond:
        passed += 1
    else:
        failed.append(f"{name}: {detail}")
        print(f"[FAIL] {name}: {detail}")

def near(a, b, tol="0.02"):
    return abs(a - b) <= D(tol)

# ==============================================================================
# 0. 冻结行情、股本与汇率锚（与立项/第1章完全一致）
# ==============================================================================
HKD_CNY = D("0.85507")
A_PRICE = D("14.41")
B_PRICE_HKD = D("9.50")
B_PRICE_CNY = B_PRICE_HKD * HKD_CNY
TOTAL_SHARES = D("2090806126")
A_SHARES = D("1742056126")
B_SHARES = D("348750000")
XINYUE_B_SHARES = D("13201086")  # 26H1确认省交通集团全资境外新粤有限持有B股
B_PUBLIC_SHARES = B_SHARES - XINYUE_B_SHARES

MCAP_FULL_A = TOTAL_SHARES * A_PRICE / YI
MCAP_BLENDED = (A_SHARES * A_PRICE + B_SHARES * B_PRICE_CNY) / YI
MCAP_FULL_B_CNY = TOTAL_SHARES * B_PRICE_CNY / YI
B_PUBLIC_MCAP_HKD = B_PUBLIC_SHARES * B_PRICE_HKD / YI
B_PUBLIC_MCAP_CNY = B_PUBLIC_SHARES * B_PRICE_CNY / YI

check("b_price_cny", near(B_PRICE_CNY, D("8.123165"), "0.000001"), B_PRICE_CNY)
check("b_public_shares", B_PUBLIC_SHARES == D("335548914"), B_PUBLIC_SHARES)
check("b_public_mcap_hkd", near(B_PUBLIC_MCAP_HKD, D("31.8771"), "0.001"), B_PUBLIC_MCAP_HKD)
check("b_public_mcap_cny", near(B_PUBLIC_MCAP_CNY, D("27.2572"), "0.001"), B_PUBLIC_MCAP_CNY)

# 2026年A/B股真实流动性快照（2026-01-05 ~ 2026-12-28，239个交易日，腾讯日线）
A_AVG_DAILY_AMT_WAN = D("10629.32")  # 人民币万元
B_AVG_DAILY_AMT_HKD_WAN = D("560.44")  # 港元万元
B_AVG_DAILY_AMT_CNY_WAN = B_AVG_DAILY_AMT_HKD_WAN * HKD_CNY
AB_LIQ_RATIO = A_AVG_DAILY_AMT_WAN / B_AVG_DAILY_AMT_CNY_WAN
B_TURNOVER_DAILY_PCT = (B_AVG_DAILY_AMT_HKD_WAN * WAN / (B_SHARES * B_PRICE_HKD)) * D("100")

# ==============================================================================
# 1. FY25 与 26H1 长期股权投资（10家联营企业）逐家 0.01 元恒等闭环
# ==============================================================================
# 字段: (open, add, reduce, eq_inc, oci, other_eq, div, imp, other, close)
lti_fy25 = {
    "肇庆粤肇公路有限公司":       ("554108739.37", "179150000.00", "0", "41944961.21", "0", "0", "54150000.00", "0", "0", "721053700.58"),
    "广东江中高速公路有限公司":   ("599185872.46", "21150000.00", "0", "-14593022.83", "0", "0", "10920459.86", "0", "0", "594822389.77"),
    "赣州赣康高速公路有限责任公司": ("178670052.26", "0", "0", "15513866.16", "0", "0", "12000000.00", "0", "0", "182183918.42"),
    "赣州康大高速公路有限责任公司": ("271494771.93", "0", "0", "35503202.11", "0", "0", "30000000.00", "0", "0", "276997974.04"),
    "深圳惠盐高速公路有限公司":   ("401802859.16", "0", "0", "32068538.54", "0", "0", "0", "0", "0", "433871397.70"),
    "国元证券股份有限公司":       ("1086436061.59", "0", "0", "56542701.08", "-14809716.99", "0", "18626864.76", "0", "1786984.72", "1111329165.64"),
    "广东省粤普小额再贷款股份有限公司": ("225188581.81", "0", "0", "6590735.83", "0", "0", "10058805.32", "0", "0", "221720512.32"),
    "广东广乐高速公路有限公司":   ("0", "0", "0", "22256547.69", "0", "0", "15538696.31", "0", "798738620.32", "805456471.70"),
    "广东粤通启源芯动力科技有限公司": ("1236874.66", "0", "0", "-104640.39", "0", "251297.01", "0", "0", "0", "1383531.28"),
    "车库电桩控股（深圳）有限公司": ("14226195.60", "2088000.00", "0", "-2494320.60", "0", "0", "0", "0", "0", "13819875.00"),
}

lti_fy25_totals = {k: D("0") for k in ["open","add","red","inc","oci","oeq","div","imp","oth","close"]}
for name, vals in lti_fy25.items():
    o, a, r, inc, oci, oeq, div, imp, oth, c = [D(v) for v in vals]
    calc = o + a - r + inc + oci + oeq - div - imp + oth
    check(f"lti_fy25_close_{name[:4]}", calc == c, f"calc={calc} vs close={c}")
    for k, v in zip(lti_fy25_totals.keys(), [o,a,r,inc,oci,oeq,div,imp,oth,c]):
        lti_fy25_totals[k] += v

check("lti_fy25_total_open", lti_fy25_totals["open"] == D("3332350008.84"), lti_fy25_totals["open"])
check("lti_fy25_total_add", lti_fy25_totals["add"] == D("202388000.00"), lti_fy25_totals["add"])
check("lti_fy25_total_inc", lti_fy25_totals["inc"] == D("193228568.80"), lti_fy25_totals["inc"])
check("lti_fy25_total_div", lti_fy25_totals["div"] == D("151294826.25"), lti_fy25_totals["div"])
check("lti_fy25_total_oth", lti_fy25_totals["oth"] == D("800525605.04"), lti_fy25_totals["oth"])
check("lti_fy25_total_close", lti_fy25_totals["close"] == D("4362638936.45"), lti_fy25_totals["close"])

lti_26h1 = {
    "肇庆粤肇公路有限公司":       ("721053700.58", "38150000.00", "0", "20454741.86", "0", "0", "38150000.00", "0", "0", "741508442.44"),
    "广东江中高速公路有限公司":   ("594822389.77", "0", "0", "-350378.04", "0", "0", "0", "0", "0", "594472011.73"),
    "赣州赣康高速公路有限责任公司": ("182183918.42", "0", "0", "11854842.36", "0", "0", "0", "0", "0", "194038760.78"),
    "赣州康大高速公路有限责任公司": ("276997974.04", "0", "0", "21526285.70", "0", "0", "0", "0", "0", "298524259.74"),
    "深圳惠盐高速公路有限公司":   ("433871397.70", "0", "0", "9664466.22", "0", "0", "0", "0", "0", "443535863.92"),
    "国元证券股份有限公司":       ("1111329165.64", "0", "0", "40423523.96", "-18510244.56", "503.05", "10348258.20", "0", "0", "1122894689.89"),
    "广东省粤普小额再贷款股份有限公司": ("221720512.32", "0", "0", "699301.96", "0", "0", "0", "0", "0", "222419814.28"),
    "广东广乐高速公路有限公司":   ("805456471.70", "0", "0", "23395064.81", "0", "0", "39431050.32", "0", "0", "789420486.19"),
    "广东粤通启源芯动力科技有限公司": ("1383531.28", "0", "0", "-733431.39", "0", "-3255.40", "0", "0", "0", "646844.49"),
    "车库电桩控股（深圳）有限公司": ("13819875.00", "0", "0", "-947218.35", "0", "0", "0", "0", "0", "12872656.65"),
}

lti_26h1_totals = {k: D("0") for k in ["open","add","red","inc","oci","oeq","div","imp","oth","close"]}
for name, vals in lti_26h1.items():
    o, a, r, inc, oci, oeq, div, imp, oth, c = [D(v) for v in vals]
    calc = o + a - r + inc + oci + oeq - div - imp + oth
    check(f"lti_26h1_close_{name[:4]}", calc == c, f"calc={calc} vs close={c}")
    for k, v in zip(lti_26h1_totals.keys(), [o,a,r,inc,oci,oeq,div,imp,oth,c]):
        lti_26h1_totals[k] += v

check("lti_26h1_total_add", lti_26h1_totals["add"] == D("38150000.00"), lti_26h1_totals["add"])
check("lti_26h1_total_inc", lti_26h1_totals["inc"] == D("125987199.09"), lti_26h1_totals["inc"])
check("lti_26h1_total_div", lti_26h1_totals["div"] == D("87929308.52"), lti_26h1_totals["div"])
check("lti_26h1_total_close", lti_26h1_totals["close"] == D("4420333830.11"), lti_26h1_totals["close"])

# ==============================================================================
# 2. FVOCI、FVTPL 与 26H1 ↔ 26Q3 ↔ 2026-12 备考三态桥接
# ==============================================================================
fvoci_26h1_gd1 = D("70848199.05")
fvoci_26h1_ceb = D("679886788.16")
fvoci_26h1_total = fvoci_26h1_gd1 + fvoci_26h1_ceb
check("fvoci_26h1_total", fvoci_26h1_total == D("750734987.21"), fvoci_26h1_total)

fvtpl_26h1_biad = D("90061614.90")
fvtpl_26h1_zcz = D("105158152.45")
fvtpl_26h1_zsr = D("30000000.00")
fvtpl_26h1_total = fvtpl_26h1_biad + fvtpl_26h1_zcz + fvtpl_26h1_zsr
check("fvtpl_26h1_total", fvtpl_26h1_total == D("225219767.35"), fvtpl_26h1_total)

inv_26h1_total = lti_26h1_totals["close"] + fvoci_26h1_total + fvtpl_26h1_total
check("inv_26h1_total", inv_26h1_total == D("5396288584.67"), inv_26h1_total)

# 26Q3 合并报表三科目精确原值
lti_26q3 = D("4475985268.17")
fvoci_26q3 = D("786023228.81")
fvtpl_26q3 = D("225219767.35")
inv_26q3_total = lti_26q3 + fvoci_26q3 + fvtpl_26q3
check("inv_26q3_total", near(inv_26q3_total / YI, D("54.8723"), "0.0005"), inv_26q3_total / YI)

# 26Q3 vs 归母净资产 / 总资产占比
eq_attr_26q3 = D("11096721845.27")
assets_26q3 = D("28803568726.46")
inv_pct_eq_26q3 = inv_26q3_total / eq_attr_26q3 * D("100")
inv_pct_assets_26q3 = inv_26q3_total / assets_26q3 * D("100")

# 四大资产篮子（26H1 精确分项）
road_names = ["肇庆粤肇公路有限公司","广东江中高速公路有限公司","赣州赣康高速公路有限责任公司",
              "赣州康大高速公路有限责任公司","深圳惠盐高速公路有限公司","广东广乐高速公路有限公司"]
basket1_roads_26h1 = sum(D(lti_26h1[n][9]) for n in road_names)
basket1_roads_inc_fy25 = sum(D(lti_fy25[n][3]) for n in road_names)
basket1_roads_div_fy25 = sum(D(lti_fy25[n][6]) for n in road_names)
basket1_roads_inc_26h1 = sum(D(lti_26h1[n][3]) for n in road_names)
basket1_roads_div_26h1 = sum(D(lti_26h1[n][6]) for n in road_names)

basket2_listed_book_26h1 = D(lti_26h1["国元证券股份有限公司"][9]) + fvoci_26h1_ceb
basket3_yuepu_26h1 = D(lti_26h1["广东省粤普小额再贷款股份有限公司"][9])
basket4_unlisted_26h1 = (fvoci_26h1_gd1 + fvtpl_26h1_total +
                         D(lti_26h1["广东粤通启源芯动力科技有限公司"][9]) +
                         D(lti_26h1["车库电桩控股（深圳）有限公司"][9]))

check("four_baskets_sum_26h1",
      basket1_roads_26h1 + basket2_listed_book_26h1 + basket3_yuepu_26h1 + basket4_unlisted_26h1 == inv_26h1_total,
      "sum mismatch")

# 2026-12 备考（不含并表粤肇 vs 含并表粤肇）
inv_pf_no_consol = inv_26q3_total + D("690000000.00")
# 若粤肇并表：除剔除原粤肇25%账面741,508,442.44外，新增收购690,000,000也一并抵消
inv_pf_with_consol = inv_26q3_total - D(lti_26h1["肇庆粤肇公路有限公司"][9])

# FY25 全组合现金转化率
fy25_inv_inc = D("240056122.11")
fy25_inv_cash_in = D("172441889.64")
fy25_inv_pay = D("455038000.00")
fy25_inv_book_avg = (D("3332350008.84") + D("1768953885.85") + D("186494177.20") +
                     D("4362638936.45") + D("890653266.65") + D("195219767.35")) / D("2")
check("fy25_cash_conv", near(fy25_inv_cash_in / fy25_inv_inc * D("100"), D("71.83"), "0.05"),
      fy25_inv_cash_in / fy25_inv_inc * D("100"))

# ==============================================================================
# 3. 篮子 1 穿透：6 家参股高速核心指标（江中活体样本 / 广乐转法 / 康大赣康双星 / 惠盐 / 粤肇）
# ==============================================================================
# 江中高速 (15%)：25/26H1 权益法利润反推100%净利润
jz_inc_fy25 = D("-14593022.83")
jz_100_fy25 = jz_inc_fy25 / D("0.15")
jz_inc_26h1 = D("-350378.04")
jz_100_26h1 = jz_inc_26h1 / D("0.15")
check("jz_100_fy25", near(jz_100_fy25 / WAN, D("-9728.68"), "0.1"), jz_100_fy25 / WAN)
check("jz_100_26h1", near(jz_100_26h1 / WAN, D("-233.59"), "0.1"), jz_100_26h1 / WAN)

# 广乐高速 (9%) FVOCI转权益法恒等闭环 & 单体财务指标
gl_24ye_fv = D("799120728.12")
gl_25h1_oci_gain = D("21233073.82")
gl_25h1_transfer = D("820353801.94")
check("gl_25h1_transfer_identity", gl_24ye_fv + gl_25h1_oci_gain == gl_25h1_transfer,
      f"{gl_24ye_fv + gl_25h1_oci_gain} vs {gl_25h1_transfer}")
# FY25 全年结转差异: 25H1暂按8.2035亿转入(OCI累计7,200.55万)，年报定稿按7.9874亿转入(OCI累计5,039.03万)，差额2,161.52万恰等于期初应收股利!
gl_fy25_oci_reclass_diff = D("72005500.21") - D("50390318.59")
gl_25ye_open_div = D("21615181.62")
check("gl_oci_diff_equals_open_div", gl_fy25_oci_reclass_diff == gl_25ye_open_div,
      f"{gl_fy25_oci_reclass_diff} vs {gl_25ye_open_div}")
check("gl_transfer_diff_equals_open_div", gl_25h1_transfer - D("798738620.32") == gl_25ye_open_div,
      f"{gl_25h1_transfer - D('798738620.32')} vs {gl_25ye_open_div}")
# 广乐股利对账: 期初应收2,161.52万 + FVOCI期间38.21万 + 权益法期间1,553.87万 = 实收3,715.39万 + 38.21万?
gl_25_div_cash = D("37153877.93")
check("gl_25_div_match", D("21615181.62") + D("15538696.31") == gl_25_div_cash, "gl div mismatch")
# 广乐单体资产负债率（25YE vs 26H1）
gl_assets_25ye = D("20869484787.66")
gl_eq_25ye = D("8949516352.18")
gl_lev_25ye = (gl_assets_25ye - gl_eq_25ye) / gl_assets_25ye * D("100")
gl_assets_26h1 = D("20828109103.51")
gl_eq_26h1 = D("8771338735.40")
gl_lev_26h1 = (gl_assets_26h1 - gl_eq_26h1) / gl_assets_26h1 * D("100")
gl_26h1_div = D("39431050.32")
gl_26h1_div_yield = gl_26h1_div / D(lti_26h1["广东广乐高速公路有限公司"][9]) * D("100")
check("gl_lev_25ye", near(gl_lev_25ye, D("57.12"), "0.02"), gl_lev_25ye)
check("gl_lev_26h1", near(gl_lev_26h1, D("57.89"), "0.02"), gl_lev_26h1)
check("gl_26h1_div_yield", near(gl_26h1_div_yield, D("5.00"), "0.02"), gl_26h1_div_yield)

# 康大 + 赣康（30%各）ROE 与现金派息率
kd_gk_avg_25 = (D("271494771.93") + D("276997974.04") + D("178670052.26") + D("182183918.42")) / D("2")
kd_gk_inc_25 = D("35503202.11") + D("15513866.16")
kd_gk_div_25 = D("30000000.00") + D("12000000.00")
kd_gk_roe_25 = kd_gk_inc_25 / kd_gk_avg_25 * D("100")
kd_gk_payout_25 = kd_gk_div_25 / kd_gk_inc_25 * D("100")
kd_gk_avg_26h1 = (D("276997974.04") + D("298524259.74") + D("182183918.42") + D("194038760.78")) / D("2")
kd_gk_inc_26h1 = D("21526285.70") + D("11854842.36")
kd_gk_roe_26h1_ann = (kd_gk_inc_26h1 * D("2")) / kd_gk_avg_26h1 * D("100")
check("kd_gk_roe_25", near(kd_gk_roe_25, D("11.22"), "0.05"), kd_gk_roe_25)
check("kd_gk_payout_25", near(kd_gk_payout_25, D("82.33"), "0.05"), kd_gk_payout_25)
check("kd_gk_roe_26h1_ann", near(kd_gk_roe_26h1_ann, D("14.03"), "0.05"), kd_gk_roe_26h1_ann)

# 惠盐 (33.33%)
hy_roe_25 = D("32068538.54") / ((D("401802859.16") + D("433871397.70")) / D("2")) * D("100")
hy_roe_26h1_ann = (D("9664466.22") * D("2")) / ((D("433871397.70") + D("443535863.92")) / D("2")) * D("100")

# ==============================================================================
# 4. 篮子 2 & 3 穿透：国元证券（减值审计） / 光大银行 / 粤普小贷
# ==============================================================================
GY_SHARES = D("103482582")  # 已通过26H1分红0.10/股与25YE/26H1 FV零误差验证
GY_GOODWILL = D("207095632.54")
gy_history = [
    ("2022YE", "987931252.96", "780835620.42", "655044744.06", "6.33"),
    ("2023YE", "1027100533.47", "820004900.93", "706786035.06", "6.83"),
    ("2024YE", "1086436061.59", "879340429.05", "865114385.52", "8.36"),
    ("2025YE", "1111329165.64", "904233533.10", "864079559.70", "8.35"),
    ("2026H1", "1122894689.89", "915799057.35", "775084539.18", "7.49"),
]
gy_hist_out = []
for dt, bk, nav, fv, px in gy_history:
    bk_d, nav_d, fv_d, px_d = D(bk), D(nav), D(fv), D(px)
    check(f"gy_gw_{dt}", near(nav_d + GY_GOODWILL, bk_d, "65000"), f"{nav_d+GY_GOODWILL} vs {bk_d}")
    check(f"gy_px_{dt}", near(GY_SHARES * px_d, fv_d, "1.0"), f"{GY_SHARES*px_d} vs {fv_d}")
    gy_hist_out.append({
        "period": dt, "price": float(px_d), "book_yi": R4(bk_d/YI),
        "nav_share_yi": R4(nav_d/YI), "goodwill_yi": R4(GY_GOODWILL/YI),
        "mv_yi": R4(fv_d/YI), "diff_vs_book_yi": R4((fv_d-bk_d)/YI),
        "diff_pct": R2((fv_d-bk_d)/bk_d*D("100")),
        "diff_vs_nav_yi": R4((fv_d-nav_d)/YI),
    })

GY_PRICE_261228 = D("6.63")
gy_mv_261228 = GY_SHARES * GY_PRICE_261228
gy_book_26h1 = D("1122894689.89")
gy_nav_26h1 = D("915799057.35")
gy_diff_261228 = gy_mv_261228 - gy_book_26h1
gy_diff_pct_261228 = gy_diff_261228 / gy_book_26h1 * D("100")
gy_diff_vs_nav_261228 = gy_mv_261228 - gy_nav_26h1
gy_fy25_div = D("24835819.68")  # 实际收到
gy_fy25_div_decl = D("18626864.76")  # 宣告
gy_cash_yield_on_book = gy_fy25_div_decl / D("1111329165.64") * D("100")
# 0.10元/股（25年度末期）对应26H1每股市价/现价
gy_dps_25 = D("0.10")  # 2025年度每10股派1.00元
gy_dps_25_total = GY_SHARES * gy_dps_25
check("gy_26h1_div_010", gy_dps_25_total == D("10348258.20"), gy_dps_25_total)
check("gy_diff_261228", near(gy_diff_261228 / YI, D("-4.3681"), "0.001"), gy_diff_261228 / YI)
check("gy_diff_vs_nav_261228", near(gy_diff_vs_nav_261228 / YI, D("-2.2971"), "0.001"), gy_diff_vs_nav_261228 / YI)

# 国元潜在减值对粤高速TTM扣非(15.3913亿)与归母净资产(110.97亿)的冲击
ttm_nongaap = D("1539130000")
imp_gw_only = GY_GOODWILL  # -2.07亿（商誉全提）
imp_to_mv = -gy_diff_261228  # -4.37亿（盯市全提）
imp_gw_pct_ni = imp_gw_only / ttm_nongaap * D("100")
imp_mv_pct_ni = imp_to_mv / ttm_nongaap * D("100")

# 光大银行 (FVOCI)
CEB_SHARES = D("235254944")
CEB_COST = D("517560876.80")
CEB_PRICE_261228 = D("3.23")
ceb_mv_261228 = CEB_SHARES * CEB_PRICE_261228
ceb_diff_261228 = ceb_mv_261228 - fvoci_26h1_ceb
ceb_gain_vs_cost = ceb_mv_261228 - CEB_COST
ceb_dps_fy25 = D("0.175")  # 中期0.105 + 末期0.070
ceb_fy25_div_calc = CEB_SHARES * ceb_dps_fy25  # 26H1确认41,169,615.20恰等于235,254,944*0.175!
check("ceb_div_0175_exact", ceb_fy25_div_calc == D("41169615.20"), ceb_fy25_div_calc)
ceb_yield_on_mv = ceb_fy25_div_calc / ceb_mv_261228 * D("100")
ceb_yield_on_cost = ceb_fy25_div_calc / CEB_COST * D("100")

# 两项上市金融机构合计净浮亏
listed_net_diff = gy_diff_261228 + ceb_diff_261228
check("listed_net_diff", near(listed_net_diff / YI, D("-3.5682"), "0.001"), listed_net_diff / YI)
# 注意：相对于立项JSON用8.35*103421400估出来的6.8568亿，本脚本精准股数103,482,582×6.63=6.8609亿，差仅0.0041亿!

# 粤普小额再贷款 (15.48%)
yp_avg_25 = (D("225188581.81") + D("221720512.32")) / D("2")
yp_inc_25 = D("6590735.83")
yp_inc_24 = D("12818890.63")
yp_inc_26h1 = D("699301.96")
yp_roe_24 = yp_inc_24 / ((D("221858110.10") + D("225188581.81")) / D("2")) * D("100")
yp_roe_25 = yp_inc_25 / yp_avg_25 * D("100")
yp_roe_26h1_ann = (yp_inc_26h1 * D("2")) / ((D("221720512.32") + D("222419814.28")) / D("2")) * D("100")
check("yp_roe_cliff", yp_roe_24 > D("5.5") and yp_roe_25 < D("3.1") and yp_roe_26h1_ann < D("0.7"),
      f"{yp_roe_24:.2f}/{yp_roe_25:.2f}/{yp_roe_26h1_ann:.2f}")

# 篮子 4 非上市股权 & 创投现金收益率
nonlisted_fvtpl_gd1_25avg = (D("186494177.20") + D("59396524.45") + D("195219767.35") + D("69613512.09")) / D("2")
nonlisted_cash_inc_25 = D("1312198.90") + D("309289.49")  # FVTPL股息 + 广电一号股利
nonlisted_yield_25 = nonlisted_cash_inc_25 / nonlisted_fvtpl_gd1_25avg * D("100")
check("nonlisted_yield_low", near(nonlisted_yield_25, D("0.63"), "0.05"), nonlisted_yield_25)

# ==============================================================================
# 5. 投资包三档估值区间（供第 4 章防双计 SOTP 直接复用，不赋主观概率）
# ==============================================================================
# 基于 26H1 细项 + 26-12-28 盯市 + 26Q3 差额 (+0.91亿，含光大股价波动+0.80亿已计入盯市、剩余~0.11亿归参股留存)
# 保守：参股高速 0.85× 账面 | 国元/光大按12-28盯市再折10%流动性/减值垫 | 粤普小贷 0.60× | 非上市/创投 0.50×
# 中性：参股高速 1.00× 账面 | 国元/光大按12-28盯市 1.00× | 粤普小贷 0.80× | 非上市/创投 0.80×
# 乐观：参股高速 1.15× 账面 | 国元/光大按12-28净资产/盯市修复(国元按0.95×剔商誉BVPS、光大按0.50×PB=1.06×账面) | 粤普 1.00× | 非上市 1.00×
gy_opt = gy_nav_26h1  # 约等于1.0×净资产份额(剔商誉) = 9.16亿
ceb_opt = ceb_mv_261228 * D("1.15")  # 修复至约0.43×PB
sotp_inv = {}
for label, r_mult, gy_v, ceb_v, yp_mult, u_mult in [
    ("保守", D("0.85"), gy_mv_261228 * D("0.90"), ceb_mv_261228 * D("0.90"), D("0.60"), D("0.50")),
    ("中性", D("1.00"), gy_mv_261228,             ceb_mv_261228,             D("0.80"), D("0.80")),
    ("乐观", D("1.15"), gy_opt,                   ceb_opt,                   D("1.00"), D("1.00")),
]:
    total = (basket1_roads_26h1 * r_mult + gy_v + ceb_v +
             basket3_yuepu_26h1 * yp_mult + basket4_unlisted_26h1 * u_mult)
    diff_vs_26q3 = total - inv_26q3_total
    diff_pct_26q3 = diff_vs_26q3 / inv_26q3_total * D("100")
    sotp_inv[label] = {
        "roads_yi": R2(basket1_roads_26h1 * r_mult / YI),
        "guoyuan_yi": R2(gy_v / YI),
        "ceb_yi": R2(ceb_v / YI),
        "yuepu_yi": R2(basket3_yuepu_26h1 * yp_mult / YI),
        "unlisted_yi": R2(basket4_unlisted_26h1 * u_mult / YI),
        "total_yi": R2(total / YI),
        "diff_vs_26q3_yi": R2(diff_vs_26q3 / YI),
        "diff_vs_26q3_pct": R2(diff_pct_26q3),
        "per_share_cny": R2(total / TOTAL_SHARES),
    }
# 含 2026-11 收购粤肇 25%（+6.90亿）且不并表的中性锚
sotp_inv_pf_neutral = D(str(sotp_inv["中性"]["total_yi"])) + D("6.90")

# ==============================================================================
# 6. 期权 2A：广珠东完工后公募 REITs 轻资产循环情景测算
# ==============================================================================
# 2029-2053 广珠东主线(100%)预测收入总计 330.80亿（省交规院2026-09），假设稳态EBITDA率 68%、税后净现金流占收入约 52%
# 用简化平均法做情景锚：以 2029-2031 初期年通行费 ~9.0亿、中后期增长至 14.18亿（25年均约 11.8亿，净现金流率~50%≈5.9亿/年）
gzd_base_cf = D("9.00") * D("0.50")  # 首年稳态 4.5亿/年，以 g=2.0% 递增25年
def npv_25y(cf0, g, r, years=25):
    tot = D("0")
    for t in range(1, years + 1):
        cf = cf0 * ((D("1") + g) ** (t - 1))
        tot += cf / ((D("1") + r) ** t)
    return tot

reit_matrix = []
for r_str in ["0.06", "0.07", "0.08", "0.09"]:
    row = []
    ev = npv_25y(gzd_base_cf, D("0.0205"), D(r_str), 25)
    for retain_str in ["0.20", "0.34", "0.51"]:
        net_proceeds = ev * (D("1") - D(retain_str))
        # 注：若发行时需先偿还广珠东项目债 31.28亿（或假设带债/无债），并列毛回笼与扣31.28亿债后净回笼
        row.append({
            "discount_rate_pct": R2(D(r_str) * D("100")),
            "retain_pct": R2(D(retain_str) * D("100")),
            "ev_yi": R2(ev),
            "gross_cash_in_yi": R2(net_proceeds),
            "net_after_3128_debt_yi": R2(net_proceeds - D("31.28")),
        })
    reit_matrix.append(row)

# ==============================================================================
# 7. 期权 2B：粤肇 50% 谋并表对粤高速 26H1 / FY25 三表备考冲击
# ==============================================================================
# 粤高速 26H1 合并口径
yg_26h1_assets = D("28427504783.26")
yg_26h1_liab = D("14352765887.49")
yg_26h1_eq_attr = D("10579931626.06")
yg_26h1_nci = D("3494807269.71")
yg_fy25_rev = D("4469738160.51")
yg_fy25_ni = D("2488670000")
yg_fy25_attr = D("1801340000")
yg_fy25_nci_pnl = D("687330000")

# 粤肇 26H1 经审计数据（购买资产公告 p.4）
yz_26h1_assets = D("5594074100")
yz_26h1_liab = D("2650307700")
yz_26h1_net_assets = D("2943766400")
yz_fy25_rev = D("478551600")
yz_fy25_ni = D("168558100")
yz_25pct_book = D(lti_26h1["肇庆粤肇公路有限公司"][9])  # 741,508,442.44
yz_25pct_price = D("690000000.00")

# 备考并表（假设支付6.90亿现金后，剔除原25%账面7.42亿并入粤肇100%资产负债，少数股东50%）
pf_assets = yg_26h1_assets - yz_25pct_price - yz_25pct_book + yz_26h1_assets
pf_liab = yg_26h1_liab + yz_26h1_liab
pf_nci = yg_26h1_nci + yz_26h1_net_assets * D("0.50")
pf_rev_fy25 = yg_fy25_rev + yz_fy25_rev
pf_lev_before = yg_26h1_liab / yg_26h1_assets * D("100")
pf_lev_after = pf_liab / pf_assets * D("100")
# 稳态少数股东损益占比（扣除权益法原确认25%，增加50%归母并增50%少数）
pf_nci_pnl = yg_fy25_nci_pnl + yz_fy25_ni * D("0.50")
pf_ni = yg_fy25_ni - yz_fy25_ni * D("0.25") + yz_fy25_ni  # 注：归母增加+25%粤肇净利4,214万(不含融资成本)，少数股东增+50%
pf_nci_share_before = yg_fy25_nci_pnl / yg_fy25_ni * D("100")
pf_nci_share_after = pf_nci_pnl / pf_ni * D("100")

check("pf_lev_jump", pf_lev_after > pf_lev_before, f"{pf_lev_before:.2f} -> {pf_lev_after:.2f}")

# ==============================================================================
# 8. 期权 3：B 股回购注销弹性矩阵（多档资金 × 溢价）+ 资本配置对比（vs 广惠 5.08%）
# ==============================================================================
# 基准锚：TTM 扣非归母 15.3913亿、26Q3 归母净资产 110.9672亿、70%派息 10.7739亿
BASE_NI = D("15.3913")  # 亿
BASE_EQ = eq_attr_26q3 / YI  # 110.9672亿
BASE_EPS = BASE_NI * YI / TOTAL_SHARES
BASE_BVPS = BASE_EQ * YI / TOTAL_SHARES
BASE_DPS_70 = BASE_EPS * D("0.70")
# 回购资金机会成本（假设按 1.65% 税后 1.2375% 发债/融资，或 1.50% 存款税后 1.125%）：此处用税后 1.2375% 严苛扣减利润
AFTER_TAX_COST = D("0.012375")

buyback_matrix = []
for amt_yi_str in ["5.0", "10.0", "20.0", "27.26"]:
    amt_yi = D(amt_yi_str)
    row = []
    for prem_str in ["0.00", "0.10", "0.20"]:
        prem = D(prem_str)
        px_hkd = B_PRICE_HKD * (D("1") + prem)
        px_cny = px_hkd * HKD_CNY
        shares_retired = (amt_yi * YI) / px_cny
        if shares_retired > B_PUBLIC_SHARES:
            capped = True
            shares_retired = B_PUBLIC_SHARES
            actual_amt_yi = shares_retired * px_cny / YI
        else:
            capped = False
            actual_amt_yi = amt_yi
        new_shares = TOTAL_SHARES - shares_retired
        new_ni = BASE_NI - actual_amt_yi * AFTER_TAX_COST
        new_eq = BASE_EQ - actual_amt_yi
        new_eps = new_ni * YI / new_shares
        new_bvps = new_eq * YI / new_shares
        new_dps = new_eps * D("0.70")
        sh_red_pct = shares_retired / TOTAL_SHARES * D("100")
        eps_acc_pct = (new_eps / BASE_EPS - D("1")) * D("100")
        bvps_acc_pct = (new_bvps / BASE_BVPS - D("1")) * D("100")
        # 省下的年度分红（按70%基准）
        div_saved_yi = shares_retired * BASE_DPS_70 / YI
        # 回购后广东省交通集团实际控制表决权（原1,032,763,281 + 13,201,086 = 1,045,964,367）
        ctrl_shares = D("1032763281") + XINYUE_B_SHARES
        ctrl_pct_after = ctrl_shares / new_shares * D("100")
        row.append({
            "budget_yi": float(amt_yi),
            "actual_amt_yi": R2(actual_amt_yi),
            "capped_all_public_b": capped,
            "prem_pct": R2(prem * D("100")),
            "buy_px_hkd": R2(px_hkd),
            "shares_retired_wan": R2(shares_retired / WAN),
            "share_cut_pct": R2(sh_red_pct),
            "eps_accretion_pct": R2(eps_acc_pct),
            "bvps_accretion_pct": R2(bvps_acc_pct),
            "div_saved_yi": R3(div_saved_yi),
            "ctrl_pct_after": R2(ctrl_pct_after),
        })
    buyback_matrix.append(row)

# 资本配置直接对比：每投入 10 亿元
b_ey_ttm_nongaap = (BASE_NI / MCAP_FULL_B_CNY) * D("100")  # B股扣非盈利收益率
b_div_fy25_yield = (D("0.604") / B_PRICE_CNY) * D("100")
b_div_ttm70_yield = (BASE_DPS_70 / B_PRICE_CNY) * D("100")
gh_irr = D("5.08")
spread_ey_vs_gh = b_ey_ttm_nongaap - gh_irr
check("b_ey_beats_gh_irr", spread_ey_vs_gh > D("3.5"), f"{b_ey_ttm_nongaap:.2f}% vs {gh_irr}%")

# ==============================================================================
# 9. 输出结构化 JSON 底账
# ==============================================================================
out = {
    "meta": {
        "chapter": "第2章｜54.87亿参股与金融资产组合穿透及三大梦想期权审计",
        "benchmark_date": "2026-12-28",
        "generated_at": "2026-12-29",
        "precision": "Decimal(28)",
        "checks_passed": passed,
        "checks_failed": len(failed),
        "failed_checks": failed,
    },
    "market_and_b_share_fix": {
        "a_price_cny": float(A_PRICE),
        "b_price_hkd": float(B_PRICE_HKD),
        "b_price_cny": R4(B_PRICE_CNY),
        "hkd_cny": str(HKD_CNY),
        "total_shares": int(TOTAL_SHARES),
        "b_shares_total": int(B_SHARES),
        "xinyue_b_shares": int(XINYUE_B_SHARES),
        "b_public_shares": int(B_PUBLIC_SHARES),
        "b_public_mcap_hkd_yi": R2(B_PUBLIC_MCAP_HKD),
        "b_public_mcap_cny_yi": R2(B_PUBLIC_MCAP_CNY),
        "plan_typo_note": "总纲误将人民币27.26亿元当作港元二次乘0.85507得出23.33亿元；精准公允公众流通盘为31.88亿港元≈27.26亿元人民币",
        "a_avg_daily_amt_cny_wan_2026": R2(A_AVG_DAILY_AMT_WAN),
        "b_avg_daily_amt_hkd_wan_2026": R2(B_AVG_DAILY_AMT_HKD_WAN),
        "b_avg_daily_amt_cny_wan_2026": R2(B_AVG_DAILY_AMT_CNY_WAN),
        "ab_liquidity_ratio": R2(AB_LIQ_RATIO),
        "b_daily_turnover_pct": R3(B_TURNOVER_DAILY_PCT),
    },
    "portfolio_bridge_yi": {
        "fy25_total_avg_yi": R2(fy25_inv_book_avg / YI),
        "fy25_inv_inc_yi": R4(fy25_inv_inc / YI),
        "fy25_inv_cash_in_yi": R4(fy25_inv_cash_in / YI),
        "fy25_inv_pay_yi": R4(fy25_inv_pay / YI),
        "fy25_cash_conv_pct": R2(fy25_inv_cash_in / fy25_inv_inc * D("100")),
        "h1_26_lti_yi": R4(lti_26h1_totals["close"] / YI),
        "h1_26_fvoci_yi": R4(fvoci_26h1_total / YI),
        "h1_26_fvtpl_yi": R4(fvtpl_26h1_total / YI),
        "h1_26_total_yi": R4(inv_26h1_total / YI),
        "q3_26_lti_yi": R4(lti_26q3 / YI),
        "q3_26_fvoci_yi": R4(fvoci_26q3 / YI),
        "q3_26_fvtpl_yi": R4(fvtpl_26q3 / YI),
        "q3_26_total_yi": R4(inv_26q3_total / YI),
        "q3_26_pct_eq_attr": R2(inv_pct_eq_26q3),
        "q3_26_pct_assets": R2(inv_pct_assets_26q3),
        "pf_2612_no_consol_yi": R2(inv_pf_no_consol / YI),
        "pf_2612_with_yuezhao_consol_yi": R2(inv_pf_with_consol / YI),
        "baskets_26h1_yi": {
            "roads_6": R4(basket1_roads_26h1 / YI),
            "roads_6_share_pct": R2(basket1_roads_26h1 / inv_26h1_total * D("100")),
            "listed_fin_2_book": R4(basket2_listed_book_26h1 / YI),
            "listed_fin_2_share_pct": R2(basket2_listed_book_26h1 / inv_26h1_total * D("100")),
            "yuepu_loan_book": R4(basket3_yuepu_26h1 / YI),
            "yuepu_share_pct": R2(basket3_yuepu_26h1 / inv_26h1_total * D("100")),
            "unlisted_vc_6_book": R4(basket4_unlisted_26h1 / YI),
            "unlisted_share_pct": R2(basket4_unlisted_26h1 / inv_26h1_total * D("100")),
        },
    },
    "associates_fy25_26h1_summary": {
        "jiangzhong_100pct_np_fy25_wan": R2(jz_100_fy25 / WAN),
        "jiangzhong_100pct_np_26h1_wan": R2(jz_100_26h1 / WAN),
        "guangle_lev_25ye_pct": R2(gl_lev_25ye),
        "guangle_lev_26h1_pct": R2(gl_lev_26h1),
        "guangle_26h1_div_yield_on_book_pct": R2(gl_26h1_div_yield),
        "guangle_oci_reclass_diff_wan": R2(gl_fy25_oci_reclass_diff / WAN),
        "kd_gk_roe_25_pct": R2(kd_gk_roe_25),
        "kd_gk_payout_25_pct": R2(kd_gk_payout_25),
        "kd_gk_roe_26h1_ann_pct": R2(kd_gk_roe_26h1_ann),
        "huiyan_roe_25_pct": R2(hy_roe_25),
        "huiyan_roe_26h1_ann_pct": R2(hy_roe_26h1_ann),
        "yuepu_roe_24_pct": R2(yp_roe_24),
        "yuepu_roe_25_pct": R2(yp_roe_25),
        "yuepu_roe_26h1_ann_pct": R2(yp_roe_26h1_ann),
        "nonlisted_cash_yield_25_pct": R2(nonlisted_yield_25),
    },
    "listed_financials_mark_to_market": {
        "guoyuan_shares": int(GY_SHARES),
        "guoyuan_price_261228": float(GY_PRICE_261228),
        "guoyuan_mv_261228_yi": R4(gy_mv_261228 / YI),
        "guoyuan_book_26h1_yi": R4(gy_book_26h1 / YI),
        "guoyuan_nav_26h1_yi": R4(gy_nav_26h1 / YI),
        "guoyuan_goodwill_yi": R4(GY_GOODWILL / YI),
        "guoyuan_diff_vs_book_yi": R4(gy_diff_261228 / YI),
        "guoyuan_diff_vs_book_pct": R2(gy_diff_pct_261228),
        "guoyuan_diff_vs_nav_yi": R4(gy_diff_vs_nav_261228 / YI),
        "guoyuan_cash_yield_on_book_pct": R2(gy_cash_yield_on_book),
        "guoyuan_imp_gw_pct_ttm_nongaap": R2(imp_gw_pct_ni),
        "guoyuan_imp_mv_pct_ttm_nongaap": R2(imp_mv_pct_ni),
        "guoyuan_history": gy_hist_out,
        "ceb_shares": int(CEB_SHARES),
        "ceb_cost_yi": R4(CEB_COST / YI),
        "ceb_price_261228": float(CEB_PRICE_261228),
        "ceb_mv_261228_yi": R4(ceb_mv_261228 / YI),
        "ceb_book_26h1_yi": R4(fvoci_26h1_ceb / YI),
        "ceb_diff_vs_26h1_yi": R4(ceb_diff_261228 / YI),
        "ceb_gain_vs_cost_yi": R4(ceb_gain_vs_cost / YI),
        "ceb_fy25_div_wan": R2(ceb_fy25_div_calc / WAN),
        "ceb_yield_on_mv_pct": R2(ceb_yield_on_mv),
        "ceb_yield_on_cost_pct": R2(ceb_yield_on_cost),
        "listed_net_diff_vs_26h1_yi": R4(listed_net_diff / YI),
    },
    "sotp_investment_scenarios": sotp_inv,
    "sotp_pf_neutral_no_consol_yi": R2(sotp_inv_pf_neutral),
    "option2a_gzd_reits_matrix": reit_matrix,
    "option2b_yuezhao_consolidation": {
        "assets_before_yi": R2(yg_26h1_assets / YI),
        "assets_after_yi": R2(pf_assets / YI),
        "assets_chg_yi": R2((pf_assets - yg_26h1_assets) / YI),
        "liab_before_yi": R2(yg_26h1_liab / YI),
        "liab_after_yi": R2(pf_liab / YI),
        "liab_chg_yi": R2(yz_26h1_liab / YI),
        "lev_before_pct": R2(pf_lev_before),
        "lev_after_pct": R2(pf_lev_after),
        "lev_chg_pct": R2(pf_lev_after - pf_lev_before),
        "nci_eq_before_yi": R2(yg_26h1_nci / YI),
        "nci_eq_after_yi": R2(pf_nci / YI),
        "rev_fy25_before_yi": R2(yg_fy25_rev / YI),
        "rev_fy25_after_yi": R2(pf_rev_fy25 / YI),
        "rev_chg_pct": R2(yz_fy25_rev / yg_fy25_rev * D("100")),
        "nci_pnl_share_before_pct": R2(pf_nci_share_before),
        "nci_pnl_share_after_pct": R2(pf_nci_share_after),
    },
    "option3_b_share_buyback": {
        "b_ey_ttm_nongaap_pct": R2(b_ey_ttm_nongaap),
        "b_div_fy25_yield_pct": R2(b_div_fy25_yield),
        "b_div_ttm70_yield_pct": R2(b_div_ttm70_yield),
        "guanghui_cap_irr_pct": R2(gh_irr),
        "spread_b_ey_vs_gh_irr_pct": R2(spread_ey_vs_gh),
        "matrix": buyback_matrix,
    },
}

out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "粤高速_第二章参股金融资产与梦想期权复算_20261229.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"=== Chapter 2 Decimal Verification Complete: {passed} PASSED, {len(failed)} FAILED ===")
print(f"Saved: {out_path}")
if failed:
    raise SystemExit(1)
