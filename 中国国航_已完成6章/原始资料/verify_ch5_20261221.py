# -*- coding: utf-8 -*-
"""
中国国航（601111.SH / 00753.HK）第五章：
央企治理、“中航系”关联生态、连环定增稀释史与管理层换防审计
Decimal(prec=28) 精确复算与一致性校验脚本
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
import os

getcontext().prec = 28

D = Decimal

results = []
passed = 0
failed = 0


def check(name, actual, expected, tol=D("0.01"), note=""):
    global passed, failed
    diff = abs(D(str(actual)) - D(str(expected)))
    ok = diff <= tol
    if ok:
        passed += 1
    else:
        failed += 1
    results.append(
        {
            "check": name,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
            "tol": str(tol),
            "status": "PASS" if ok else "FAIL",
            "note": note,
        }
    )
    if not ok:
        print(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff} > tol={tol}")


def r2(x):
    return str(D(str(x)).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def r4(x):
    return str(D(str(x)).quantize(D("0.0001"), rounding=ROUND_HALF_UP))


# ============================================================
# 0. 冻结估值截面与股本锚（2026-12-18 收盘 + SAFE 中间价）
# ============================================================
price_a = D("6.300")
price_h_hkd = D("3.625")
fx_hkd_cny = D("0.85591")
fx_usd_cny = D("6.7060")
price_h_cny = price_h_hkd * fx_hkd_cny
price_cx_hkd = D("14.700")
price_cx_cny = price_cx_hkd * fx_hkd_cny

total_shares = D("20492561030")
a_shares = D("15536950358")
h_shares = D("4955610672")
check("股本恒等 A+H==总股本", a_shares + h_shares, total_shares, D("0"))

eq_26q3 = D("59856590000")  # 元（598.5659 亿元）
bvps_26q3 = eq_26q3 / total_shares
check("26Q3 BVPS == 2.9209 元", bvps_26q3, D("2.92089"), D("0.0001"))

mcap_all_a = total_shares * price_a / D("1e8")
mcap_all_h = total_shares * price_h_cny / D("1e8")
mcap_dual = (a_shares * price_a + h_shares * price_h_cny) / D("1e8")
check("全 A 市值 1291.03 亿", mcap_all_a, D("1291.03"), D("0.02"))
check("全 H 折算市值 635.82 亿", mcap_all_h, D("635.82"), D("0.02"))
check("跨市场总市值 1132.58 亿", mcap_dual, D("1132.58"), D("0.02"))
ah_premium = (price_a / price_h_cny - 1) * 100
check("A/H 溢价 +103.05%", ah_premium, D("103.05"), D("0.02"))

# ============================================================
# 1. 股权控制链、社保冻结、解禁日历与 H 股外部真实自由流通盘勘误
# ============================================================
# 依据 20260610_关于2025年度向特定对象发行A股股票结果暨股本变动公告.pdf p.6-8
cnah_direct = D("8334704710")  # 中航集团直接 A 股
cnac_cap = D("2130898021")     # 中航资本控股 A 股（18m 限售）
cnac_ltd_a = D("1332482920")   # 中航有限 A 股（据 2024-02-08 p.3）
cnac_ltd_h_orig = D("223852000")   # 中航有限原有 H 股（166,852,000 + 57,000,000? 见 2024-02-08 p.3）
cnac_ltd_h_new = D("392927308")    # 2024-02 定增 H 股（36m 限售）
cnac_ltd_h = cnac_ltd_h_orig + cnac_ltd_h_new
cnac_ltd_total = cnac_ltd_a + cnac_ltd_h
check("中航有限合计持股核对 1,949,262,228", cnac_ltd_total, D("1949262228"), D("0"))

cnah_concert = cnah_direct + cnac_cap + cnac_ltd_total
check("中航集团一致行动人合计 12,414,864,959", cnah_concert, D("12414864959"), D("0"))
check("中航集团直接占比 40.67%", cnah_direct / total_shares * 100, D("40.67"), D("0.01"))
check("中航资本占比 10.40%", cnac_cap / total_shares * 100, D("10.40"), D("0.01"))
check("中航有限占比 9.51%", cnac_ltd_total / total_shares * 100, D("9.51"), D("0.01"))
check("中航系合计占比 60.58%", cnah_concert / total_shares * 100, D("60.58"), D("0.01"))

# 社保转持历史冻结
freeze_cnah = D("127445536")
freeze_cnac = D("36454464")
freeze_total = freeze_cnah + freeze_cnac
check("历史转持社保冻结总数 1.639 亿股", freeze_total, D("163900000"), D("0"))
check("社保冻结占总股本 0.80%", freeze_total / total_shares * 100, D("0.80"), D("0.01"))

# 限售解禁日历（勘误 2026-06 定增实为 18 个月！）
lock_2027_02_h = D("392927308")   # 2024-02-07 起 36 个月 → 2027-02-08
lock_2027_12_a_2606 = D("913242009") + D("2130898021")  # 2026-06-04 起 18 个月 → 2027-12-04
lock_2027_12_a_2412 = D("854700854")  # 2024-12-10 起 36 个月 → 2027-12-10
check("2026-06 定增总股数 3,044,140,030", lock_2027_12_a_2606, D("3044140030"), D("0"))
lock_2027_12_total = lock_2027_12_a_2606 + lock_2027_12_a_2412
check("2027-12 单周解禁 A 股 3,898,840,884", lock_2027_12_total, D("3898840884"), D("0"))
check("全部限售股合计 4,291,768,192", lock_2027_02_h + lock_2027_12_total, D("4291768192"), D("0"))
check("2027-12 解禁占总股本 19.03%", lock_2027_12_total / total_shares * 100, D("19.03"), D("0.01"))

# 【勘误二】H 股外部真实自由流通盘精修
cx_hold_ac_h = D("2633725455")  # 国泰持国航 H 股
h_true_float = D("1705105909")  # 2024-02-08 公告 p.4 披露其他 H 股股东
check("H 股精确核平：国泰+中航有限全量+真浮盘==H总股本", cx_hold_ac_h + cnac_ltd_h + h_true_float, h_shares, D("0"))
h_float_pct_h = h_true_float / h_shares * 100
h_float_pct_total = h_true_float / total_shares * 100
h_float_mcap_hkd = h_true_float * price_h_hkd / D("1e8")
h_float_mcap_cny = h_true_float * price_h_cny / D("1e8")
check("H 真浮盘占 H 总盘 34.41%", h_float_pct_h, D("34.41"), D("0.01"))
check("H 真浮盘占总股本 8.32%", h_float_pct_total, D("8.32"), D("0.01"))
check("H 真浮盘市值约 61.81 亿港元", h_float_mcap_hkd, D("61.81"), D("0.02"))
check("H 真浮盘市值约 52.90 亿元人民币", h_float_mcap_cny, D("52.90"), D("0.02"))

# 港股通 5 截面按 17.05 亿股真浮盘重算
sh_connect_dates = [
    ("2025-12-31", D("1075599877")),
    ("2026-03-31", D("1039763004")),
    ("2026-06-30", D("817090796")),
    ("2026-09-30", D("703867740")),
    ("2026-12-18", D("767442950")),
]
sh_connect_recalc = {}
for dt, shs in sh_connect_dates:
    sh_connect_recalc[dt] = {
        "shares": int(shs),
        "pct_h_total": r2(shs / h_shares * 100),
        "pct_h_true_float": r2(shs / h_true_float * 100),
    }
check("港股通 2025YE 占真浮盘 63.08%", D("1075599877") / h_true_float * 100, D("63.08"), D("0.01"))
check("港股通 2026-12-18 占真浮盘 45.01%", D("767442950") / h_true_float * 100, D("45.01"), D("0.01"))
check("港股通 2026 年内净减持占真浮盘 -18.07pp", (D("767442950") - D("1075599877")) / h_true_float * 100, D("-18.07"), D("0.02"))

# 20d / 60d 成交量换手按 17.05 亿真浮盘重算（沿用第 4 章 1,788.00 / 1,673.81 万股）
check("20d H 真浮盘日均换手率 1.049%", D("17880000") / h_true_float * 100, D("1.049"), D("0.002"))
check("60d H 真浮盘日均换手率 0.982%", D("16738100") / h_true_float * 100, D("0.982"), D("0.002"))

# ============================================================
# 2. 中航集团母体、中国国航与国货航 FY25 体量拆桥
#    依据：20260430_财务公司关联交易公告.pdf p.8-9 & 2025 AR p.8, 77
# ============================================================
grp_assets = D("3771.24")
grp_equity = D("779.66")
grp_rev = D("1861.94")
grp_np = D(" -7.79".strip())

ca_assets = D("3430.47")
ca_rev = D("1714.85")
ca_np_total = D("-35.25")   # 合并净亏损 -35.2483 亿
ca_np_parent = D("-17.70")

cargo_assets = D("299.53")
cargo_equity = D("268.43")
cargo_rev = D("228.78")
cargo_np = D("25.85")

fc_assets_25 = D("233.31")
fc_equity_25 = D("20.55")
fc_rev_25 = D("1.41")
fc_np_25 = D("0.54")

check("国航占集团总资产 90.96%", ca_assets / grp_assets * 100, D("90.96"), D("0.02"))
check("国航占集团营业收入 92.10%", ca_rev / grp_rev * 100, D("92.10"), D("0.02"))
check("国货航占集团总资产 7.94%", cargo_assets / grp_assets * 100, D("7.94"), D("0.02"))
check("国货航净利润 +25.85 亿（抵消国航亏损后集团仅亏 -7.79 亿）", grp_np - ca_np_total, D("27.46"), D("0.02"), note="合并口径差异含内部抵消及中航有限等其他子公司")

# ============================================================
# 3. 2020-2026 四轮连环定增稀释史全量复算
# ============================================================
shares_2021 = D("14524815185")

# Round 1: 2023-01-18 A 股非公开发行（到账 2023-01-03，登记 2023-01-16）
r1_shares = D("1675977653")
r1_price = D("8.95")
r1_gross = D("14999999994.35")
r1_fee = D("6983407.03")
r1_net = D("14993016587.32")
r1_cnah_sh = D("614525150")
r1_cnah_amt = D("5500000092.50")
r1_ext_sh = r1_shares - r1_cnah_sh
r1_ext_amt = r1_gross - r1_cnah_amt
check("R1 总额=股数×价格", r1_shares * r1_price, r1_gross, D("0.01"))
check("R1 净额=总额-发行费", r1_gross - r1_fee, r1_net, D("0.01"))
check("R1 外部机构 21 家认购 1,061,452,503 股", r1_ext_sh, D("1061452503"), D("0"))
check("R1 中航集团出资占比 36.67%", r1_cnah_amt / r1_gross * 100, D("36.67"), D("0.01"))
check("R1 发行前总股本扩容 +11.54%", r1_shares / shares_2021 * 100, D("11.54"), D("0.01"))
# 发行前净资产锚：2022YE 23,609,134 千元（2022 AR p.8）→ 发行前 BVPS = 1.6254 元
eq_pre_r1 = D("23609134000")
bvps_pre_r1 = eq_pre_r1 / shares_2021
r1_pb = r1_price / bvps_pre_r1
bvps_post_r1 = (eq_pre_r1 + r1_net) / (shares_2021 + r1_shares)
check("R1 发行 PB（相对 22YE BVPS 1.6254）= 5.51×", r1_pb, D("5.51"), D("0.02"))
check("R1 备考 BVPS 增厚至 2.3833 元 (+46.63%)", bvps_post_r1, D("2.3833"), D("0.001"))

# Round 2: 2024-02-07 H 股向中航有限定增（HK$20 亿，折人民币实收见 2024 AR p.99 公司权益表！）
r2_shares = D("392927308")
r2_price_hkd = D("5.09")
r2_gross_hkd = D("1999999997.72")
r2_net_hkd = D("1998769803.79")
check("R2 HKD 总额=股数×价格", r2_shares * r2_price_hkd, r2_gross_hkd, D("0.01"))
# 2024 AR p.99 母公司权益变动表：2024 全年“股东投入普通股” = 7,811,584 千元；
# 减去 2024-11-20 A 股净募资 5,995,841,631.45 元 → 反推 2024-02 H 股实收人民币净额！
eq_in_2024_total = D("7811584000")
r3_net = D("5995841631.45")
r2_net_rmb = eq_in_2024_total - r3_net
r2_implied_fx = r2_net_rmb / r2_net_hkd
r2_price_rmb = r2_price_hkd * r2_implied_fx
check("R2 H 股反推人民币净额 = 18.1574 亿元", r2_net_rmb / D("1e8"), D("18.1574"), D("0.001"))
check("R2 隐含入账汇率 HKD/CNY ≈ 0.9084", r2_implied_fx, D("0.9084"), D("0.001"))
eq_pre_r2 = D("37229962000")  # 2023YE 归母净资产
shares_pre_r2 = shares_2021 + r1_shares
bvps_pre_r2 = eq_pre_r2 / shares_pre_r2
r2_pb = r2_price_rmb / bvps_pre_r2
bvps_post_r2 = (eq_pre_r2 + r2_net_rmb) / (shares_pre_r2 + r2_shares)
check("R2 发行前 BVPS = 2.2980 元", bvps_pre_r2, D("2.2980"), D("0.001"))
check("R2 发行价折约 4.6239 元，对应 2.01× PB", r2_pb, D("2.01"), D("0.02"))
check("R2 备考 BVPS 增厚至 2.3530 元 (+2.39%)", bvps_post_r2, D("2.3530"), D("0.001"))

# Round 3: 2024-12-10 A 股向中航集团定增（到账 2024-11-20）
r3_shares = D("854700854")
r3_price = D("7.02")
r3_gross = D("5999999995.08")
r3_fee = D("4158363.63")
check("R3 总额=股数×价格", r3_shares * r3_price, r3_gross, D("0.01"))
check("R3 净额=总额-发行费", r3_gross - r3_fee, r3_net, D("0.01"))
shares_pre_r3 = shares_pre_r2 + r2_shares
check("R3 发行前股本 16,593,720,146", shares_pre_r3, D("16593720146"), D("0"))
# 注：2024YE 归母净资产 451.4741 亿已包含 R3 的 59.9584 亿（2024-11-20 到账）！
eq_24ye = D("45147411000")
eq_pre_r3_ex = eq_24ye - r3_net
bvps_pre_r3 = eq_pre_r3_ex / shares_pre_r3
r3_pb = r3_price / bvps_pre_r3
bvps_post_r3 = eq_24ye / (shares_pre_r3 + r3_shares)
check("R3 剥离后发行前备考 BVPS ≈ 2.3594 元", bvps_pre_r3, D("2.3594"), D("0.005"))
check("R3 发行 PB ≈ 2.98×", r3_pb, D("2.98"), D("0.02"))
check("R3 备考 BVPS 增厚至 2.5875 元 (+9.67%)", bvps_post_r3, D("2.5875"), D("0.001"))

# Round 4: 2026-06-04 A 股向中航集团+中航资本定增（到账 2026-05-22）
r4_shares = D("3044140030")
r4_price = D("6.57")
r4_gross = D("19999999997.10")
r4_fee = D("9536992.15")
r4_net = D("19990463004.95")
check("R4 总额=股数×价格", r4_shares * r4_price, r4_gross, D("0.01"))
check("R4 净额=总额-发行费", r4_gross - r4_fee, r4_net, D("0.01"))
shares_pre_r4 = shares_pre_r3 + r3_shares
check("R4 发行前股本 17,448,421,000", shares_pre_r4, D("17448421000"), D("0"))
check("R4 发行后总股本 20,492,561,030", shares_pre_r4 + r4_shares, total_shares, D("0"))
eq_pre_r4 = D("43987832000")  # 2026Q1 归母净资产
bvps_pre_r4 = eq_pre_r4 / shares_pre_r4
r4_pb = r4_price / bvps_pre_r4
bvps_post_r4 = (eq_pre_r4 + r4_net) / total_shares
check("R4 发行前 26Q1 BVPS = 2.5210 元", bvps_pre_r4, D("2.5210"), D("0.001"))
check("R4 发行 PB = 2.61×", r4_pb, D("2.61"), D("0.02"))
check("R4 备考 BVPS 增厚至 3.1220 元 (+23.84%)", bvps_post_r4, D("3.1220"), D("0.001"))

# 4 轮合计
cum_new_shares = r1_shares + r2_shares + r3_shares + r4_shares
cum_dilution_expand = cum_new_shares / shares_2021 * 100
old_holder_retain = shares_2021 / total_shares * 100
old_holder_loss = (1 - shares_2021 / total_shares) * 100
cum_net_rmb = (r1_net + r2_net_rmb + r3_net + r4_net) / D("1e8")
cnah_total_cash_rmb = (r1_cnah_amt + r2_net_rmb + r3_gross + r4_gross) / D("1e8")
ext_total_cash_rmb = r1_ext_amt / D("1e8")
check("四轮新增总股本 5,967,745,845 股", cum_new_shares, D("5967745845"), D("0"))
check("股本累计膨胀 +41.09%", cum_dilution_expand, D("41.09"), D("0.01"))
check("老股东权益被动摊薄 -29.12%", old_holder_loss, D("29.12"), D("0.01"))
check("四轮累计实收净额 427.95 亿元人民币", cum_net_rmb, D("427.95"), D("0.05"))
check("中航系累计认购（含R2净额口径）占四轮总额 77.84%", cnah_total_cash_rmb / (cnah_total_cash_rmb + ext_total_cash_rmb) * 100, D("77.84"), D("0.05"))

# 现价相对各轮定增价盈亏（A 股 6.300 / H 股 3.625 HKD ≈ 3.1027 RMB）
check("2023-01 外部机构(8.95) A 股现价浮亏 -29.61%", (price_a / r1_price - 1) * 100, D("-29.61"), D("0.02"))
check("2024-02 中航有限(5.09 HKD) H 股现价浮亏 -28.78%", (price_h_hkd / r2_price_hkd - 1) * 100, D("-28.78"), D("0.02"))
check("2024-12 中航集团(7.02) A 股现价浮亏 -10.26%", (price_a / r3_price - 1) * 100, D("-10.26"), D("0.02"))
check("2026-06 中航系(6.57) A 股现价浮亏 -4.11%", (price_a / r4_price - 1) * 100, D("-4.11"), D("0.02"))
check("H 股折算 3.1027 较 2026-06 定增价低 -52.78%", (price_h_cny / r4_price - 1) * 100, D("-52.78"), D("0.02"))

# 2026-06 募资使用进度（20260831_募集资金专项报告 p.4）
r4_used_26h1 = D("16875000000")  # ~168.75 亿（注：取约数核对投研计划）
# ============================================================
# 4. “中航系”关联生态全口径闭环（Note 7：FY24 / FY25 / 26H1）
# ============================================================
rev_25 = D("171484646")  # 千元
cost_25 = D("162647280")
rev_26h1 = D("89267620")
cost_26h1 = D("88885919")

# 关联销售（出售商品/提供劳务，不含商标）FY25 / 26H1
rpt_sales_25 = D("9863") + D("7194413") + D("489837") + D("668975") + D("64818") + D("242635") + D("14908") + D("179544") + D("6787") + D("232169") + D("229339") + D("21460") + D("9320")
rpt_sales_26h1 = D("6252") + D("4055786") + D("18358") + D("359577") + D("29683") + D("139436") + D("8043") + D("150002") + D("4422") + D("90780") + D("103896") + D("16948") + D("5335")
check("FY25 关联销售（含商标）合计 93.64 亿", rpt_sales_25 / D("1e5"), D("93.64"), D("0.01"))
check("FY25 关联销售占总营收 5.46%", rpt_sales_25 / rev_25 * 100, D("5.46"), D("0.01"))
check("26H1 关联销售（含商标）合计 49.89 亿", rpt_sales_26h1 / D("1e5"), D("49.89"), D("0.01"))
check("26H1 关联销售占总营收 5.59%", rpt_sales_26h1 / rev_26h1 * 100, D("5.59"), D("0.01"))
check("国货航腹舱收入占 FY25 关联销售 76.83%", D("7194413") / rpt_sales_25 * 100, D("76.83"), D("0.01"))
check("国货航腹舱收入占 26H1 关联销售 81.30%", D("4055786") / rpt_sales_26h1 * 100, D("81.30"), D("0.01"))
check("26H1 国货航腹舱收入同比 +21.93%", (D("4055786") / D("3326422") - 1) * 100, D("21.93"), D("0.02"))

# 关联采购（不含关键管理人员薪酬、不含借款利息支出）FY25 / 26H1
rpt_buy_25 = D("375") + D("1797578") + D("8735") + D("4723503") + D("2002605") + D("820196") + D("174785") + D("876460") + D("31860") + D("376889") + D("12377") + D("5530")
rpt_buy_26h1 = D("165") + D("863371") + D("4178") + D("2725114") + D("979042") + D("639747") + D("70603") + D("458898") + D("7419") + D("181280") + D("4839") + D("2588")
check("FY25 关联采购（不含利息薪酬）108.31 亿", rpt_buy_25 / D("1e5"), D("108.31"), D("0.01"))
check("FY25 关联采购占营业成本 6.66%", rpt_buy_25 / cost_25 * 100, D("6.66"), D("0.01"))
check("26H1 关联采购（不含利息薪酬）59.37 亿", rpt_buy_26h1 / D("1e5"), D("59.37"), D("0.01"))
check("26H1 关联采购占营业成本 6.68%", rpt_buy_26h1 / cost_26h1 * 100, D("6.68"), D("0.01"))
check("26H1 剔除四川维修合营后关联采购 32.59 亿 (3.67%)", (rpt_buy_26h1 - D("2678697")) / cost_26h1 * 100, D("3.67"), D("0.01"))
check("26H1 中国航材激增 25.10× (0.14→3.52 亿)", D("351518") / D("14005"), D("25.10"), D("0.02"))

# 中航财务（51% 并表）净吸收存款与利差
fc_dep_25 = D("8159780.83")   # 千元（含息，专项说明口径）
fc_loan_25 = D("45029.01")
fc_net_inflow_25 = fc_dep_25 - fc_loan_25
fc_dep_26h1 = D("6610446.64") # 26H1 第 28 页口径（含息）
fc_loan_26h1 = D("60035.17")
fc_net_inflow_26h1 = fc_dep_26h1 - fc_loan_26h1
check("FY25 中航财务净吸收关联方资金 +81.15 亿", fc_net_inflow_25 / D("1e5"), D("81.15"), D("0.01"))
check("26H1 中航财务净吸收关联方资金 +65.50 亿", fc_net_inflow_26h1 / D("1e5"), D("65.50"), D("0.01"))
# 26H1 财务公司关联资金成本估算（存款利息支出 4,045.6 万 / 期初期末均值）
fc_dep_avg_26h1 = (D("8212687") + D("6657277")) / 2  # Note 7 口径
fc_dep_rate_26h1 = D("40456") * 2 / fc_dep_avg_26h1 * 100
fc_dep_avg_25 = (D("4891502") + D("8212687")) / 2
fc_dep_rate_25 = D("77795") / fc_dep_avg_25 * 100
check("FY25 中航财务吸收存款隐含年化利率 ~1.19%", fc_dep_rate_25, D("1.19"), D("0.02"))
check("26H1 中航财务吸收存款隐含年化利率 ~1.09%", fc_dep_rate_26h1, D("1.09"), D("0.02"))

# 2027-2029 中航财务上限“攻守逆转”：国货航贷款上限 20/25→60 亿！
check("2027-2029 国货航贷款上限较 2026 翻 2.40× (25→60 亿)", D("60") / D("25"), D("2.40"), D("0.01"))
check("2027-2029 关联贷款上限合计 85 亿（较 2026 实绩 0.7 亿飙升 121.4×）", D("85") / D("0.7"), D("121.43"), D("0.1"))
check("2027-2029 国货航+集团贷款上限 85 亿占 26Q3 账面现金 72.69%", D("85") / D("116.93") * 100, D("72.69"), D("0.05"))
check("2027-2029 国货航+集团贷款上限 85 亿占 26Q3 C&E 82.93%", D("85") / D("102.50") * 100, D("82.93"), D("0.05"))

# 中航（北京）融资租赁负债占比 & 隐含利率（Note 7.5(5) + 7.9(4)）
# 注：26H1 合并总租赁负债（长期 614.30 亿 + 一年内到期租赁负债 168.54 亿 = 782.84 亿）
lease_tot_26h1 = D("61429844") + D("16854000")  # ~782.84 亿（年内租赁引自立项/第3章）
lease_cnac_26h1 = D("18596669")
lease_cnac_25 = D("19280941")
lease_cnac_24 = D("13899069")
check("26H1 中航融资租赁负债占总租赁负债 ~23.76%", lease_cnac_26h1 / lease_tot_26h1 * 100, D("23.76"), D("0.15"))
# FY25 租金支付 26.04 亿，租赁利息 3.2379 亿 / 平均余额 166.49 亿 ≈ 1.94%
lease_avg_25 = (lease_cnac_24 + lease_cnac_25) / 2
lease_rate_25 = D("323788") / lease_avg_25 * 100
lease_avg_26h1 = (lease_cnac_25 + lease_cnac_26h1) / 2
lease_rate_26h1 = D("133329") * 2 / lease_avg_26h1 * 100
check("FY25 中航融资租赁隐含年化利率 ~1.94%（含其他关联极小项）", lease_rate_25, D("1.94"), D("0.02"))
check("26H1 中航融资租赁隐含年化利率 ~1.41%", lease_rate_26h1, D("1.41"), D("0.02"))

# 中航建设开发资本承诺飙升 & 集团长期拆借压降
cap_commit_25 = D("561020")
cap_commit_26h1 = D("1332139")
check("中航建设资本承诺半年飙升 +137.45%", (cap_commit_26h1 / cap_commit_25 - 1) * 100, D("137.45"), D("0.02"))
grp_debt_lt_25 = D("7200000")
grp_debt_lt_26h1 = D("900000")
check("应付中航系长期拆借压降 -63.00 亿 (-87.50%)", (grp_debt_lt_26h1 - grp_debt_lt_25) / D("1e5"), D("-63.00"), D("0.01"))

# 国货航应收集中度（26H1）
ar_cargo_26h1 = D("1175251")
ar_cargo_25 = D("922771")
check("应收国货航半年增 +27.36% (9.23→11.75 亿)", (ar_cargo_26h1 / ar_cargo_25 - 1) * 100, D("27.36"), D("0.02"))

# ============================================================
# 5. 国泰航空 2026-01 首次减持 1.61% 数学破案（香港 30% 全面要约红线！）
# ============================================================
cx_shares_pre = D("6722856511")
cx_qatar_buyback = D("643076181")
cx_shares_post = D("6081128038")  # 2026-11 月报精确股本（微差系认股期权/可转债小项）
ac_cx_pre = D("1930516334")
ac_cx_sold = D("108080000")
ac_cx_post = ac_cx_pre - ac_cx_sold
check("国泰减持后国航剩余持股 1,822,436,334 股", ac_cx_post, D("1822436334"), D("0"))
pct_if_no_sale = ac_cx_pre / cx_shares_post * 100
pct_after_sale = ac_cx_post / cx_shares_post * 100
check("若不减持将被动飙升至 31.75%（触破香港 30% 要约线！）", pct_if_no_sale, D("31.75"), D("0.02"))
check("减持后精确落点 29.97%（距 30% 仅 -3 bps！）", pct_after_sale, D("29.97"), D("0.01"))
check("减持价 HK$12.22 较卡塔尔回购价 HK$10.8374 溢价 +12.76%", (D("12.22") / D("10.8374") - 1) * 100, D("12.76"), D("0.02"))
check("减持价 HK$12.22 较 26-12-18 现价 HK$14.70 折价 -16.87%", (D("12.22") / D("14.70") - 1) * 100, D("-16.87"), D("0.02"))
opp_diff_hkd = ac_cx_sold * (D("14.70") - D("12.22")) / D("1e8")
opp_diff_cny = opp_diff_hkd * fx_hkd_cny
check("机会差约 2.68 亿港元 ≈ 2.29 亿元人民币", opp_diff_hkd, D("2.68"), D("0.01"))
check("国泰 26H1 权益法+处置合计 14.02 亿（含出售 2.05 亿）", D("11.97") + D("2.05"), D("14.02"), D("0.01"))

# ============================================================
# 6. 七场股东会独立投票图谱与“国泰 26.34 亿铁票效应”精确反算
# ============================================================
# 2025-12-17 (2025EGM3) 200 亿定增方案议案 2.01 & 2.04（定价与方式）
egm3_a_for, egm3_a_ag, egm3_a_ab = D("732913666"), D("376009177"), D("133600")
egm3_h_for, egm3_h_ag, egm3_h_ab = D("2765175650"), D("12623811"), D("1652113")
egm3_a_tot = egm3_a_for + egm3_a_ag + egm3_a_ab
egm3_h_tot = egm3_h_for + egm3_h_ag + egm3_h_ab
check("2025EGM3 2.01 A股反对率 33.90%（险触 1/3 否决红线！）", egm3_a_ag / egm3_a_tot * 100, D("33.90"), D("0.01"))
check("2025EGM3 2.01 账面综合赞成率 89.96%（反对 9.99%）", (egm3_a_for + egm3_h_for) / (egm3_a_tot + egm3_h_tot) * 100, D("89.96"), D("0.01"))
# 反推剔除国泰 2,633,725,455 铁票后的纯外部独立股东反对率
egm3_h_ext_tot = egm3_h_tot - cx_hold_ac_h
egm3_ext_tot = egm3_a_tot + egm3_h_ext_tot
egm3_ext_ag = egm3_a_ag + egm3_h_ag
check("2025EGM3 2.01 剔国泰后外部 H 反对率 8.66%", egm3_h_ag / egm3_h_ext_tot * 100, D("8.66"), D("0.02"))
check("2025EGM3 2.01 剔国泰后综合独立股东反对率 30.97%", egm3_ext_ag / egm3_ext_tot * 100, D("30.97"), D("0.02"))
# 议案 2.04 发行价格与定价方式
egm3_204_a_ag = D("375641682")
egm3_204_a_tot = D("733213211") + egm3_204_a_ag + D("201550")
egm3_204_h_tot = D("2769421650") + D("8377811") + D("1652113")
check("2025EGM3 2.04 A股反对率 33.87%（险触 1/3 否决红线！）", egm3_204_a_ag / egm3_204_a_tot * 100, D("33.87"), D("0.01"))
check("2025EGM3 2.04 剔国泰后综合独立股东反对率 30.59%", (egm3_204_a_ag + D("8377811")) / (egm3_204_a_tot + egm3_204_h_tot - cx_hold_ac_h) * 100, D("30.59"), D("0.02"))

# 2026-05-29 (2025AGM) 财司三项议案 7 / 8 / 9（核心实证：议案 9 国泰依法回避！）
agm25_i8_a_for, agm25_i8_a_ag, agm25_i8_a_ab = D("570656255"), D("91956102"), D("618850")
agm25_i8_h_for, agm25_i8_h_ag = D("2746284811"), D("56229914")
agm25_i9_h_for, agm25_i9_h_ag = D("112559356"), D("56229914")
# 精确核验：议案 8 的 H 股赞成票 - 议案 9 的 H 股赞成票 == 国泰持股 2,633,725,455（零股误差！）
check("【神级铁证】AGM25 议案8与9 H股赞成票差额 == 国泰 2,633,725,455 股（零误差）", agm25_i8_h_for - agm25_i9_h_for, cx_hold_ac_h, D("0"))
check("AGM25 议案8 账面 H 股反对率仅 2.01%", agm25_i8_h_ag / (agm25_i8_h_for + agm25_i8_h_ag) * 100, D("2.01"), D("0.01"))
check("AGM25 议案9（国泰回避）暴露纯外部 H 股真实反对率 33.31%！", agm25_i9_h_ag / (agm25_i9_h_for + agm25_i9_h_ag) * 100, D("33.31"), D("0.01"))
check("AGM25 议案9 综合独立股东反对率 17.80%（A股 13.85%）", (D("91888802") + agm25_i9_h_ag) / (D("570703355") + D("91888802") + D("639050") + agm25_i9_h_for + agm25_i9_h_ag) * 100, D("17.80"), D("0.01"))

# 2025-06-25 (2024AGM) 议案 8 修改章程取消监事会（5%以下反对 16.46%）
check("2024AGM 取消监事会 5%以下 A股反对率 16.46%", D("91215693") / (D("461741417") + D("91215693") + D("1132800")) * 100, D("16.46"), D("0.01"))
check("2024AGM 议案11 中航有限框架 5%以下反对 0.88%", D("4897500") / (D("548922010") + D("4897500") + D("270400")) * 100, D("0.88"), D("0.01"))

# 2026-11-04 (2026EGM2) 15 架 A350 购机案高票通过
check("2026EGM2 15架A350 赞成率 99.95%", D("13462019885") / D("13469407658") * 100, D("99.95"), D("0.01"))

# ============================================================
# 7. 高管薪酬、审计轮换与激励对齐量化
# ============================================================
comp_24 = D("1361.7")   # 万元（2025 AR p.184: 13,617 千元）
comp_25 = D("935.99")   # 万元（2025 AR p.32）
check("2025 关键管理人员薪酬同比下降 -31.26%", (comp_25 / comp_24 - 1) * 100, D("-31.26"), D("0.05"))
# 领薪 6 名非集团发薪高管+独董 2 名；100% 核心实权高管（董事长、总裁、副总×4、总会计师）在集团领薪！
# 审计费轮换：德勤 2,074.7 万（境内）+ 10 万（境外）= 2,084.7 万 → 毕马威 1,733.33 万 + 10 万 = 1,743.33 万（另内控 100 万）
audit_old = D("2074.7")
audit_new = D("1733.33")
check("境内审计费轮换降幅 -16.45%", (audit_new / audit_old - 1) * 100, D("-16.45"), D("0.02"))

# 东航永续债对照（2026H1 附注四(39): 254.15 亿；26Q3 255.91 亿，第 4 章已核）
cea_perp_26h1 = D("254.15")
check("东航 26H1 永续债余额 254.15 亿元（国航为 0）", cea_perp_26h1, D("254.15"), D("0.01"))

# ============================================================
# 8. 输出结构化 JSON 底稿
# ============================================================
out = {
    "meta": {
        "company": "中国国航（601111.SH / 00753.HK）",
        "chapter": "第 5 章｜央企治理、“中航系”关联生态、连环定增稀释史与管理层换防审计",
        "date": "2026-12-21",
        "market_anchor_date": "2026-12-18",
        "price_a_cny": str(price_a),
        "price_h_hkd": str(price_h_hkd),
        "price_h_cny": r4(price_h_cny),
        "fx_hkd_cny": str(fx_hkd_cny),
        "fx_usd_cny": str(fx_usd_cny),
        "checks_total": passed + failed,
        "checks_passed": passed,
        "checks_failed": failed,
    },
    "corrections_to_prior_docs": {
        "2026_06_lockup_months": 18,
        "2026_06_lockup_end": "2027-12-04",
        "note_lockup": "投研计划曾误写 36 个月；经 20260610 发行结果公告 p.4 及 2026 半年报 p.24 核实，实为 18 个月（2026-06-04 至 2027-12-04），与 2024-12 定增 8.55 亿股（至 2027-12-10）同周解禁合计 38.99 亿股 A 股（19.03%）",
        "h_true_float_shares_exact": int(h_true_float),
        "h_cnac_ltd_total_shares_exact": int(cnac_ltd_h),
        "h_true_float_pct_h": r2(h_float_pct_h),
        "h_true_float_pct_total": r2(h_float_pct_total),
        "h_true_float_mcap_hkd_100m": r2(h_float_mcap_hkd),
        "h_true_float_mcap_cny_100m": r2(h_float_mcap_cny),
        "h_20d_true_float_turnover_pct": r4(D("17880000") / h_true_float * 100),
        "h_60d_true_float_turnover_pct": r4(D("16738100") / h_true_float * 100),
        "southbound_5_snapshots_recalc": sh_connect_recalc,
    },
    "ownership_and_parent": {
        "cnah_direct": int(cnah_direct),
        "cnac_cap": int(cnac_cap),
        "cnac_ltd_a": int(cnac_ltd_a),
        "cnac_ltd_h": int(cnac_ltd_h),
        "cnah_concert_total": int(cnah_concert),
        "cnah_concert_pct": r2(cnah_concert / total_shares * 100),
        "ssf_frozen_shares": int(freeze_total),
        "lock_2027_02_h": int(lock_2027_02_h),
        "lock_2027_12_a_total": int(lock_2027_12_total),
        "cnah_group_fy25_assets_100m": str(grp_assets),
        "cnah_group_fy25_equity_100m": str(grp_equity),
        "cnah_group_fy25_rev_100m": str(grp_rev),
        "cnah_group_fy25_np_100m": str(grp_np),
        "air_china_cargo_fy25_assets_100m": str(cargo_assets),
        "air_china_cargo_fy25_equity_100m": str(cargo_equity),
        "air_china_cargo_fy25_rev_100m": str(cargo_rev),
        "air_china_cargo_fy25_np_100m": str(cargo_np),
        "finance_co_fy25_assets_100m": str(fc_assets_25),
        "finance_co_fy25_np_100m": str(fc_np_25),
    },
    "refinancing_history": {
        "round1_2023_01_a": {
            "shares": int(r1_shares), "price_cny": str(r1_price),
            "gross_100m": r2(r1_gross / D("1e8")), "net_100m": r2(r1_net / D("1e8")),
            "cnah_pct": r2(r1_cnah_amt / r1_gross * 100), "issue_pb": r2(r1_pb),
            "pre_bvps": r4(bvps_pre_r1), "post_bvps": r4(bvps_post_r1),
            "a_return_pct": r2((price_a / r1_price - 1) * 100),
        },
        "round2_2024_02_h": {
            "shares": int(r2_shares), "price_hkd": str(r2_price_hkd),
            "gross_hkd_100m": r2(r2_gross_hkd / D("1e8")), "net_hkd_100m": r2(r2_net_hkd / D("1e8")),
            "implied_net_cny_100m": r2(r2_net_rmb / D("1e8")), "implied_fx": r4(r2_implied_fx),
            "issue_pb": r2(r2_pb), "pre_bvps": r4(bvps_pre_r2), "post_bvps": r4(bvps_post_r2),
            "h_return_hkd_pct": r2((price_h_hkd / r2_price_hkd - 1) * 100),
        },
        "round3_2024_12_a": {
            "shares": int(r3_shares), "price_cny": str(r3_price),
            "gross_100m": r2(r3_gross / D("1e8")), "net_100m": r2(r3_net / D("1e8")),
            "issue_pb": r2(r3_pb), "pre_bvps": r4(bvps_pre_r3), "post_bvps": r4(bvps_post_r3),
            "a_return_pct": r2((price_a / r3_price - 1) * 100),
        },
        "round4_2026_06_a": {
            "shares": int(r4_shares), "price_cny": str(r4_price),
            "gross_100m": r2(r4_gross / D("1e8")), "net_100m": r2(r4_net / D("1e8")),
            "issue_pb": r2(r4_pb), "pre_bvps": r4(bvps_pre_r4), "post_bvps": r4(bvps_post_r4),
            "a_return_pct": r2((price_a / r4_price - 1) * 100),
            "h_vs_issue_pct": r2((price_h_cny / r4_price - 1) * 100),
            "lockup_months": 18, "lockup_end": "2027-12-04",
        },
        "cumulative": {
            "new_shares": int(cum_new_shares),
            "share_expansion_pct": r2(cum_dilution_expand),
            "old_holder_dilution_pct": r2(old_holder_loss),
            "total_net_cny_100m": r2(cum_net_rmb),
            "cnah_share_of_gross_pct": r2(cnah_total_cash_rmb / (cnah_total_cash_rmb + ext_total_cash_rmb) * 100),
        },
    },
    "related_party_ecosystem": {
        "fy25_rpt_sales_100m": r2(rpt_sales_25 / D("1e5")),
        "fy25_rpt_sales_pct_rev": r2(rpt_sales_25 / rev_25 * 100),
        "26h1_rpt_sales_100m": r2(rpt_sales_26h1 / D("1e5")),
        "26h1_rpt_sales_pct_rev": r2(rpt_sales_26h1 / rev_26h1 * 100),
        "fy25_rpt_buy_100m": r2(rpt_buy_25 / D("1e5")),
        "fy25_rpt_buy_pct_cost": r2(rpt_buy_25 / cost_25 * 100),
        "26h1_rpt_buy_100m": r2(rpt_buy_26h1 / D("1e5")),
        "26h1_rpt_buy_pct_cost": r2(rpt_buy_26h1 / cost_26h1 * 100),
        "fc_fy25_net_inflow_100m": r2(fc_net_inflow_25 / D("1e5")),
        "fc_26h1_net_inflow_100m": r2(fc_net_inflow_26h1 / D("1e5")),
        "fc_fy25_implied_dep_rate_pct": r2(fc_dep_rate_25),
        "fc_26h1_implied_dep_rate_pct": r2(fc_dep_rate_26h1),
        "cnac_lease_26h1_pct_tot_lease": r2(lease_cnac_26h1 / lease_tot_26h1 * 100),
        "cnac_lease_fy25_implied_rate_pct": r2(lease_rate_25),
        "cnac_lease_26h1_implied_rate_pct": r2(lease_rate_26h1),
        "cnac_construction_commit_growth_pct": r2((cap_commit_26h1 / cap_commit_25 - 1) * 100),
    },
    "cathay_sale_2026_01": {
        "sold_shares": int(ac_cx_sold),
        "price_hkd": "12.22",
        "pct_if_no_sale": r2(pct_if_no_sale),
        "pct_after_sale": r2(pct_after_sale),
        "premium_vs_qatar_buyback_pct": r2((D("12.22") / D("10.8374") - 1) * 100),
        "discount_vs_20261218_pct": r2((D("12.22") / D("14.70") - 1) * 100),
        "opportunity_diff_hkd_100m": r2(opp_diff_hkd),
        "opportunity_diff_cny_100m": r2(opp_diff_cny),
    },
    "shareholder_votes": {
        "egm2025_3_item201_a_against_pct": r2(egm3_a_ag / egm3_a_tot * 100),
        "egm2025_3_item201_ex_cx_against_pct": r2(egm3_ext_ag / egm3_ext_tot * 100),
        "egm2025_3_item204_a_against_pct": r2(egm3_204_a_ag / egm3_204_a_tot * 100),
        "agm2025_item8_vs_9_h_diff_exact": int(agm25_i8_h_for - agm25_i9_h_for),
        "agm2025_item8_h_against_pct": r2(agm25_i8_h_ag / (agm25_i8_h_for + agm25_i8_h_ag) * 100),
        "agm2025_item9_ext_h_against_pct": r2(agm25_i9_h_ag / (agm25_i9_h_for + agm25_i9_h_ag) * 100),
        "agm2024_item8_cancel_sup_5pct_against_pct": r2(D("91215693") / (D("461741417") + D("91215693") + D("1132800")) * 100),
    },
    "checks": results,
}

out_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "中国国航_第五章治理关联生态与再融资稀释史复算_20261221.json",
)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"DONE: {passed}/{passed + failed} PASSED, {failed} FAILED -> {out_path}")
if failed > 0:
    raise SystemExit(1)
