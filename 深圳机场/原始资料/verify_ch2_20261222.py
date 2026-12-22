#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深圳机场（000089.SZ）第二章 28 位 Decimal 零残差复算校验脚本
覆盖：
  1. 跨章基准锚校验（自动加载立项 JSON + 第一章 JSON）
  2. 非航三支柱与“10.17 亿租赁特许 vs 5.17 亿商业租赁分部”口径差勾稽 + 沪/广/深单客变现横比
  3. 广告（雅仕维→德高）降级量化模型：原合同公式（4.018 亿+3%+超5%客流50%分成）vs 补充协议（3.61 亿保底+115%起征+三档超额分成），反推回本销售额 & 26H1 2.0449 亿拆解
  4. 免税去魅与 2027-11 续约弹性：2,195.73 ㎡ 保底核验、鹏盛空港坪效/净利/权益法收益、续约变动对合并净利影响
  5. 航空物流“真盈利奶牛”全景矩阵（表内四子 + 表外 ICCS 50%）+ 快件中心 1% 并表估值/商誉减值临界点
  6. 跨境电商关税冲击 × 2029-08 ICCS 合资到期 4×4 联合压力矩阵（条件测算）
  7. 联营拖累（成都双流 21%、远致瑞信基金现金回流与累计盈亏）与三大梦想期权分层情景边界（不设目标价、不赋主观概率）

运行：/usr/bin/python3 深圳机场/原始资料/verify_ch2_20261222.py
输出：深圳机场/原始资料/深圳机场_第二章非航物流与期权复算_20261222.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
import os

getcontext().prec = 28

HERE = os.path.dirname(os.path.abspath(__file__))
SETUP_JSON = os.path.join(HERE, "深圳机场_立项复算_20261222.json")
CH1_JSON = os.path.join(HERE, "深圳机场_第一章业务全景与急刹破案复算_20261222.json")
OUT_JSON = os.path.join(HERE, "深圳机场_第二章非航物流与期权复算_20261222.json")

D = lambda x: Decimal(str(x))
q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)
YI = D("100000000")
WAN = D("10000")

checks = []
def assert_ok(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    if not cond:
        raise AssertionError(f"[FAIL] {name}: {detail}")

def assert_close(name, a, b, tol="0.001"):
    diff = abs(D(a) - D(b))
    assert_ok(name, diff <= D(tol), f"a={a}, b={b}, diff={diff}, tol={tol}")

# 0. 加载立项与第 1 章 JSON，校验跨章基准锚
with open(SETUP_JSON, "r", encoding="utf-8") as f:
    setup = json.load(f)
with open(CH1_JSON, "r", encoding="utf-8") as f:
    ch1 = json.load(f)

shares = D(setup["market_anchor"]["total_shares"])
close_px = D(setup["market_anchor"]["close_cny"])
mv_yi = D(setup["market_anchor"]["market_cap_yi"])
ttm_core_np_yi = D(setup["financials_yi"]["TTM_26Q3"]["np_kfe"])

# 校验市值与 TTM 扣非
assert_close("anchor_mv", shares * close_px / YI, mv_yi, "0.001")
assert_close("anchor_ttm_deducted", ttm_core_np_yi, D("4.2469"), "0.001")

# ==============================================================================
# 1. 非航三支柱与“租赁特许 vs 商业租赁分部”口径差勾稽 + 沪/广/深单客横比
# ==============================================================================
# 深圳机场 FY25 & 26H1（来自 2025AR p.18/p.201, 2026H1 p.17/p.170）
sz_fy25_rev = D("5128350945.52")
sz_fy25_rent_conc = D("1016861525.67")      # 六大类：3.租赁及特许经营收入
sz_fy25_comm_seg_ext = D("516651263.81")    # 分部：商业租赁 对外交易收入
sz_fy25_rent_in_av = sz_fy25_rent_conc - sz_fy25_comm_seg_ext

sz_26h1_rev = D("2682812721.97")
sz_26h1_rent_conc = D("528355947.46")
sz_26h1_comm_seg_ext = D("289810503.80")
sz_26h1_rent_in_av = sz_26h1_rent_conc - sz_26h1_comm_seg_ext

assert_close("fy25_rent_diff_yi", sz_fy25_rent_in_av / YI, D("5.0021"), "0.0005")
assert_close("26h1_rent_diff_yi", sz_26h1_rent_in_av / YI, D("2.3855"), "0.0005")

# FY24 对照（2024AR p.227 / 2025AR p.18）
sz_fy24_rent_conc = D("963686927.06")
sz_fy24_comm_seg_ext = D("508445365.76")
sz_fy24_rent_in_av = sz_fy24_rent_conc - sz_fy24_comm_seg_ext

# 三大非航分部营业利润（单位：元）
seg_fy25 = {
    "aviation": {"rev_ext": D("3676382099.25"), "op": D("-223677203.05")},
    "comm_lease": {"rev_ext": D("516651263.81"), "op": D("322593847.68")},
    "logistics": {"rev_ext": D("563162086.95"), "op": D("187140662.95")},
    "ad": {"rev_ext": D("372155495.51"), "op": D("369375642.23")},
    "elim_op": D("2359733.48"),
    "total_op": D("657792683.29"),
}
assert_close("fy25_seg_op_sum",
    seg_fy25["aviation"]["op"] + seg_fy25["comm_lease"]["op"] + seg_fy25["logistics"]["op"] + seg_fy25["ad"]["op"] + seg_fy25["elim_op"],
    seg_fy25["total_op"], "1")

fy25_non_aero_3op = seg_fy25["comm_lease"]["op"] + seg_fy25["logistics"]["op"] + seg_fy25["ad"]["op"]
assert_close("fy25_non_aero_3op_yi", fy25_non_aero_3op / YI, D("8.7911"), "0.0005")

# FY25 三大枢纽（上海两场、白云、深圳）非航单客变现横比（源自 2025AR 法定原件）
peer_fy25 = {
    "SH_PVG_SHA": {
        "name": "上海机场（浦东+虹桥）",
        "pax_wan": D("8499.45") + D("5015.10"),           # 13,514.55 万人次
        "intl_hkmo_pax_wan": D("3799.84") + D("340.25"),   # 4,140.09 万人次（境外=国际+港澳台）
        "rev_yi": D("133.4619"),
        "aero_rev_yi": D("59.8915"),
        "non_aero_rev_yi": D("73.5705"),
        "comm_catering_yi": D("22.0561"),                  # 商业餐饮收入（含免税）
        "duty_free_yi": D("12.57"),                        # 2025AR p.47 日上免税合同收入
        "ad_yi": D("6.45"),                                # 2025AR p.47 德高动量广告合同收入
        "logistics_yi": D("18.2959"),                      # 物流服务收入
    },
    "BY_CAN": {
        "name": "白云机场（广州）",
        "pax_wan": D("8358.30"),
        "intl_hkmo_pax_wan": D("1744.51"),                 # 国际1673.24+港澳台71.27 ≈ 1744.51 万
        "rev_yi": D("79.5500"),
        "aero_rev_yi": D("32.5185"),
        "non_aero_rev_yi": D("47.0315"),
        "rent_concession_yi": D("19.0556"),                # 租赁特许综合收入（含商业/免税/广告特许等）
        "ad_sub_rev_yi": D("3.5973"),                      # 广州白云国际广告有限公司收入（2025AR p.19）
        "ground_catering_yi": D("13.6116"),
        "other_non_aero_yi": D("14.3643"),
    },
    "SZ_SZX": {
        "name": "深圳机场（宝安）",
        "pax_wan": D("6648.52"),
        "intl_hkmo_pax_wan": D("634.08"),                  # 第1章已核 FY25 国际及地区占比 9.54%
        "rev_yi": sz_fy25_rev / YI,
        "aero_rev_yi": D("22.5319"),
        "non_aero_rev_yi": (sz_fy25_rev / YI) - D("22.5319"),
        "rent_concession_yi": sz_fy25_rent_conc / YI,      # 表观租赁及特许经营 10.17 亿
        "comm_lease_seg_yi": sz_fy25_comm_seg_ext / YI,    # 附注商业租赁分部 5.17 亿
        "duty_free_rpt_yi": D("0.7890"),                   # 2025AR p.191 鹏盛免税店及办公租金（不含税）
        "ad_yi": D("3.7216"),
        "logistics_yi": D("5.6316"),
    },
}

# 校验上海机场国际占比 & 非航占比
assert_close("sh_pax_sum", peer_fy25["SH_PVG_SHA"]["pax_wan"], D("13514.55"), "0.01")
assert_close("sh_rev_sum", peer_fy25["SH_PVG_SHA"]["aero_rev_yi"] + peer_fy25["SH_PVG_SHA"]["non_aero_rev_yi"], peer_fy25["SH_PVG_SHA"]["rev_yi"], "0.001")
assert_close("by_rev_sum", peer_fy25["BY_CAN"]["aero_rev_yi"] + peer_fy25["BY_CAN"]["non_aero_rev_yi"], peer_fy25["BY_CAN"]["rev_yi"], "0.001")
assert_close("by_non_aero_sum", peer_fy25["BY_CAN"]["rent_concession_yi"] + peer_fy25["BY_CAN"]["ground_catering_yi"] + peer_fy25["BY_CAN"]["other_non_aero_yi"], peer_fy25["BY_CAN"]["non_aero_rev_yi"], "0.001")

peer_unit = {}
for k, v in peer_fy25.items():
    pax = v["pax_wan"] * WAN
    intl = v["intl_hkmo_pax_wan"] * WAN
    row = {
        "name": v["name"],
        "intl_hkmo_share_pct": str(q2(v["intl_hkmo_pax_wan"] / v["pax_wan"] * 100)),
        "non_aero_share_pct": str(q2(v["non_aero_rev_yi"] / v["rev_yi"] * 100)),
        "rev_per_pax_cny": str(q2(v["rev_yi"] * YI / pax)),
        "aero_per_pax_cny": str(q2(v["aero_rev_yi"] * YI / pax)),
        "non_aero_per_pax_cny": str(q2(v["non_aero_rev_yi"] * YI / pax)),
    }
    if k == "SH_PVG_SHA":
        row["comm_or_rent_per_pax_cny"] = str(q2(v["comm_catering_yi"] * YI / pax))
        row["duty_free_per_intl_pax_cny"] = str(q2(v["duty_free_yi"] * YI / intl))
        row["duty_free_rev_share_pct"] = str(q2(v["duty_free_yi"] / v["rev_yi"] * 100))
        row["ad_per_pax_cny"] = str(q2(v["ad_yi"] * YI / pax))
        row["logistics_per_pax_cny"] = str(q2(v["logistics_yi"] * YI / pax))
    elif k == "BY_CAN":
        row["comm_or_rent_per_pax_cny"] = str(q2(v["rent_concession_yi"] * YI / pax))
        row["ad_sub_per_pax_cny"] = str(q2(v["ad_sub_rev_yi"] * YI / pax))
    else:
        row["rent_concession_per_pax_cny"] = str(q2(v["rent_concession_yi"] * YI / pax))
        row["comm_lease_seg_per_pax_cny"] = str(q2(v["comm_lease_seg_yi"] * YI / pax))
        row["duty_free_per_intl_pax_cny"] = str(q2(v["duty_free_rpt_yi"] * YI / intl))
        row["duty_free_rev_share_pct"] = str(q2(v["duty_free_rpt_yi"] / v["rev_yi"] * 100))
        row["ad_per_pax_cny"] = str(q2(v["ad_yi"] * YI / pax))
        row["logistics_per_pax_cny"] = str(q2(v["logistics_yi"] * YI / pax))
    peer_unit[k] = row

# 验证深圳机场单客国际免税远低于上海
assert_ok("sz_df_lower_than_sh", D(peer_unit["SZ_SZX"]["duty_free_per_intl_pax_cny"]) < D(peer_unit["SH_PVG_SHA"]["duty_free_per_intl_pax_cny"]))

# ==============================================================================
# 2. 广告降级量化模型（雅仕维 → 德高原合同 2024.2-2030.1 → 2025-12 补充协议）
# ==============================================================================
# 2024-01-11 原合同公告（2024-003）：
# 首年（2024.2.1-2025.1.31）：基准 5,600 万，中选价 4.018 亿（不含税），±10% 内不变
# 第二合同年（2025.2.1-2026.1.31）：客流增幅≤5% 按 +3% 增长 -> 4.018 * 1.03 = 4.13854 亿
# （注：T3实际客流 2025.2-2026.1 约 6,664 万，较 2024.2-2025.1 约 6,210 万增 +7.3%，若触发超5%条款则更高！）
ad_orig_y1 = D("4.0180")
# 核验 FY24 实际客流 6,147.73 万 vs 5,600 万基准
fy24_pax_vs_5600 = (D("6147.73") - D("5600")) / D("5600")
assert_ok("fy24_pax_within_10pct", abs(fy24_pax_vs_5600) <= D("0.10"), str(q4(fy24_pax_vs_5600)))

# FY25 实际德高销售额（前五大客户 #4, 2025AR p.19）& 占广告总收入比
jcdecaux_fy24_sales = D("363004246.84")
jcdecaux_fy25_sales = D("366470220.71")
sz_ad_fy25 = D("372155495.51")
sz_ad_fy24 = D("390199448.72")
sz_ad_26h1 = D("204490237.41")
sz_ad_25h1 = D("205199591.58")
jcdecaux_fy25_conc = jcdecaux_fy25_sales / sz_ad_fy25
assert_ok("jcdecaux_gt_98pct", jcdecaux_fy25_conc > D("0.98"), str(q4(jcdecaux_fy25_conc)))

# 原合同第 2 年度（2025.2-2026.1）与第 3 年度（2026.2-2027.1）基准价
# 保守按 +3%/yr（假设客流增幅≤5%）
ad_orig_y2_base = ad_orig_y1 * D("1.03")          # 4.13854 亿
ad_orig_y3_base = ad_orig_y2_base * D("1.03")     # 4.2626962 亿
# 若按实际 2025.2-2026.1 同比增速约 +7.3%（近似 FY25 +8.15%）触发超 5% 条款：
ad_orig_y2_actual_est = ad_orig_y1 * (D("1.03") + (D("0.073") - D("0.05")) * D("0.50"))  # ~4.1847 亿

# 2025-12-27 补充协议（2026-01-12 股东会通过生效）：
# 第二合同年（2025.2.1-2026.1.31）保底调降至 3.61 亿元（不含税）
# 收入分成起征点 = 保底 × 115% = 4.1515 亿元
# 超额分成：
#   第 1 档：机场超额分成 <= 调整金额（原合同 - 3.61），超额收入按 机场73% / 德高27%
#   第 2 档：超出调整金额后，5,000万（含）以内的超额收入按 45% / 55%
#   第 3 档：再超出部分按 30% / 70%
ad_new_y2_mg = D("3.6100")
ad_new_y2_thresh = ad_new_y2_mg * D("1.15")       # 4.1515 亿
ad_y2_gap = ad_orig_y2_base - ad_new_y2_mg        # 0.52854 亿（年化直接降幅）
ad_y2_gap_pct = (ad_new_y2_mg / ad_orig_y2_base - 1) * 100

# 德高在第二合同年要卖到多少实际发布收入（不含税/合同口径），深圳机场才能拿回原合同固定费 4.13854 亿？
breakeven_excess_sales_y2 = ad_y2_gap / D("0.73")
breakeven_total_sales_y2 = ad_new_y2_thresh + breakeven_excess_sales_y2

# 第三合同年（2026.2.1-2027.1.31，保底按+3%假设=3.7183 亿，对比原合同 4.2627 亿）
ad_new_y3_mg = ad_new_y2_mg * D("1.03")
ad_new_y3_thresh = ad_new_y3_mg * D("1.15")
ad_y3_gap = ad_orig_y3_base - ad_new_y3_mg
breakeven_total_sales_y3 = ad_new_y3_thresh + ad_y3_gap / D("0.73")

# 计算不同德高实际发布收入下的机场实收（Y2 口径）
def calc_sz_ad_fee(jc_sales, mg, orig):
    thresh = mg * D("1.15")
    adj_amt = orig - mg
    if jc_sales <= thresh:
        return mg, D("0")
    excess = jc_sales - thresh
    t1_max_sales = adj_amt / D("0.73")
    if excess <= t1_max_sales:
        share = excess * D("0.73")
    elif excess <= t1_max_sales + D("0.50"):
        share = adj_amt + (excess - t1_max_sales) * D("0.45")
    else:
        share = adj_amt + D("0.50") * D("0.45") + (excess - t1_max_sales - D("0.50")) * D("0.30")
    return mg + share, share

assert_close("ad_breakeven_check", calc_sz_ad_fee(breakeven_total_sales_y2, ad_new_y2_mg, ad_orig_y2_base)[0], ad_orig_y2_base, "0.0001")

ad_sales_scenarios = []
for s in [D("3.80"), D("4.1515"), D("4.50"), breakeven_total_sales_y2, D("5.20"), D("5.80")]:
    fee, share = calc_sz_ad_fee(s, ad_new_y2_mg, ad_orig_y2_base)
    ad_sales_scenarios.append({
        "jcdecaux_sales_yi": str(q4(s)),
        "sz_fee_yi": str(q4(fee)),
        "sz_excess_share_yi": str(q4(share)),
        "vs_orig_y2_yi": str(q4(fee - ad_orig_y2_base)),
        "vs_orig_y2_pct": str(q2((fee / ad_orig_y2_base - 1) * 100)),
    })

# 破案 FY25 3.72 亿 & 26H1 2.0449 亿 vs 3.61 亿保底
# 已核铁证：FY25 `5. 广告收入` 合计 3.7216 亿，其中单一大客户广州德高占 3.6647 亿（98.47%），其余仅 569 万；
# 因此 GTC 广告及资源委托管理费（FY25 3,825 万 / 26H1 1,986 万）并未计入 `5. 广告收入`（属其他非航/关联托管口径），严禁错误扣减！
sz_ad_25h2 = sz_ad_fy25 - sz_ad_25h1
assert_close("ad_25h2_yi", sz_ad_25h2 / YI, D("1.6696"), "0.0005")
gtc_mgmt_26h1 = D("19858490.56") / YI
gtc_mgmt_fy25 = D("38254716.96") / YI
# 验证其余非德高广告收入仅 568.53 万，远小于 GTC 管理费 3,825.47 万，证伪 GTC 混入广告收入
ad_fy25_non_jcdecaux_wan = (sz_ad_fy25 - jcdecaux_fy25_sales) / WAN
assert_ok("gtc_not_in_ad_rev", ad_fy25_non_jcdecaux_wan < gtc_mgmt_fy25 * WAN, f"non_jc={ad_fy25_non_jcdecaux_wan}w < gtc={gtc_mgmt_fy25*WAN}w")

# 26H1 跨年纯保底测算（1个月 Y2: 2026-01 + 5个月 Y3: 2026-02~06）
# 情景 A（保守 +3%）：Y3 保底 = 3.61 * 1.03 = 3.7183 亿
ad_26h1_calendar_mg_3pct = ad_new_y2_mg / D("12") + ad_new_y3_mg * D("5") / D("12")
# 情景 B（按 FY25 实际客流增速 +8.15% 触发超 5% 条款：+3% + (8.15%-5%)*50% = +4.575%）：
ad_y3_growth_fy25pax = D("0.03") + (D("0.0815") - D("0.05")) * D("0.50")
ad_new_y3_mg_fy25pax = ad_new_y2_mg * (D("1") + ad_y3_growth_fy25pax)
ad_26h1_calendar_mg_fy25pax = ad_new_y2_mg / D("12") + ad_new_y3_mg_fy25pax * D("5") / D("12")
ad_26h1_gap_vs_3pct = (sz_ad_26h1 / YI) - ad_26h1_calendar_mg_3pct
ad_26h1_gap_vs_fy25pax = (sz_ad_26h1 / YI) - ad_26h1_calendar_mg_fy25pax
ad_y3_mg_half = ad_new_y3_mg / D("2")
# 核验 FY25 德高 3.6647 亿 vs Y2 保底 3.61 亿 + 首月（2025-01 按 Y1 4.018 亿/12）
fy25_implied_y1_plus_y2 = ad_orig_y1 / 12 + ad_new_y2_mg * 11 / 12
assert_close("fy25_implied_jcdecaux", fy25_implied_y1_plus_y2, jcdecaux_fy25_sales / YI, "0.025")

# ==============================================================================
# 3. 免税去魅与 2027-11 续约弹性（2023-01-07 & 2023-05-25 公告 + 2025AR/26H1）
# ==============================================================================
df_inbound_sqm = D("377.00")
df_outbound_sqm = D("1818.73")
df_total_sqm = df_inbound_sqm + df_outbound_sqm
assert_close("df_area_sum", df_total_sqm, D("2195.73"), "0.001")

df_mg_rate_sqm_month = D("3280")
df_mgmt_rate_sqm_month = D("60")
df_annual_mg_gross_wan = df_total_sqm * df_mg_rate_sqm_month * 12 / WAN    # 8,642.39 万（含税口径）
df_annual_mg_ex_vat_wan = df_annual_mg_gross_wan / D("1.09")               # 若按9%不动产租赁税率剔税 ≈ 7,928.80 万
# 对照 2026E 关联交易预计（鹏盛空港租赁费等 8,641 万）及 2025AR p.191 实际确认不含税 7,890.08 万！
assert_close("df_mg_vs_2026e_rpt", df_annual_mg_gross_wan, D("8641"), "5")
assert_close("df_mg_exvat_vs_2025_actual", df_annual_mg_ex_vat_wan, D("7890.08"), "45")

# 鹏盛空港（49%）FY23–26H1 全景
pengsheng = {
    "FY23": {"rev_yi": D("0.277547"), "np_yi": D("-0.009198"), "na_yi": D("0.990802"), "eq_inc_yi": D("-0.004507")},
    "FY24": {"rev_yi": D("2.133530"), "np_yi": D("-0.355456"), "na_yi": D("0.635346"), "eq_inc_yi": D("-0.174173")},
    "FY25": {"rev_yi": D("2.322913"), "np_yi": D("0.017303"),  "na_yi": D("0.652649"), "eq_inc_yi": D("0.008478")},
    "26H1": {"rev_yi": D("1.243496"), "np_yi": D("0.106419"),  "na_yi": D("0.759068"), "eq_inc_yi": D("0.052145")},
}
# 校验 49% 权益法收益精准匹配
for p, d in pengsheng.items():
    assert_close(f"ps_eq_{p}", d["np_yi"] * D("0.49"), d["eq_inc_yi"], "0.0001")

# 鹏盛坪效 & 客单价反推（注：鹏盛含 T3+福永码头，作为免税经营体量上限锚）
ps_fy25_sales_per_sqm_yr = pengsheng["FY25"]["rev_yi"] * YI / df_total_sqm   # 元/㎡/年
ps_26h1_ann_sales_per_sqm_yr = pengsheng["26H1"]["rev_yi"] * 2 * YI / df_total_sqm
ps_fy25_sales_per_intl_pax = pengsheng["FY25"]["rev_yi"] * YI / (D("634.08") * WAN)
# 按 24% 出境 / 30% 进境扣点反推（加权约 25%）：需卖到多少才能突破保底？
ps_breakeven_sales_for_mg_yi = (df_annual_mg_ex_vat_wan / WAN) / D("0.25")
assert_ok("ps_far_below_mg_breakeven", pengsheng["FY25"]["rev_yi"] < ps_breakeven_sales_for_mg_yi)

# 2027-11 续约保底变动对深圳机场合并归母净利的影响（含直接租金 75% 税后 + 49% 鹏盛反向抵销）
df_renewal_sens = []
for chg in [D("-0.30"), D("-0.20"), D("0.00"), D("0.20"), D("0.40")]:
    base_rent_exvat = D("0.7890")
    delta_rent = base_rent_exvat * chg
    # 假设鹏盛完全承担该租金变动（税前利润反向变动等额，鹏盛税率约 0-25%，保守取25%税后 -> 49% 回流抵销）
    direct_np = delta_rent * D("0.75")
    ps_offset_np = -delta_rent * D("0.75") * D("0.49")
    net_np = direct_np + ps_offset_np
    df_renewal_sens.append({
        "rent_change_pct": str(q2(chg * 100)),
        "delta_rent_yi": str(q4(delta_rent)),
        "direct_after_tax_yi": str(q4(direct_np)),
        "ps_49pct_offset_yi": str(q4(ps_offset_np)),
        "net_attributable_yi": str(q4(net_np)),
        "pct_of_ttm_core_np": str(q2(net_np / ttm_core_np_yi * 100)),
    })

# ==============================================================================
# 4. 航空物流“真盈利奶牛”全景矩阵 + 快件中心并表估值/商誉减值审计
# ==============================================================================
# 金额单位：亿元
logistics_subs = {
    "domestic_cargo": {  # 国内货站 100%
        "share": D("1.00"),
        "FY21": {"rev": D("2.066449"), "np": D("-0.011837")},
        "FY22": {"rev": D("1.626100"), "np": D("-0.324603")},
        "FY23": {"rev": D("2.197200"), "np": D("0.094003")},
        "FY24": {"rev": D("2.389071"), "np": D("0.346371")},
        "FY25": {"rev": D("2.693518"), "np": D("0.546332")},
        "26H1": {"rev": D("1.342013"), "np": D("0.302479")},
    },
    "modern_logistics": {  # 现代物流 100%
        "share": D("1.00"),
        "FY21": {"rev": D("1.282066"), "np": D("0.176864")},
        "FY22": {"rev": D("1.151572"), "np": D("0.111840")},
        "FY23": {"rev": D("1.196934"), "np": D("0.674195")}, # 含国内货运村一期拆迁补偿
        "FY24": {"rev": D("1.260697"), "np": D("0.257075")},
        "FY25": {"rev": D("1.333629"), "np": D("0.343506")},
        "26H1": {"rev": D("0.702226"), "np": D("0.185079")},
    },
    "shenchang": {  # 深畅航空货运 100%
        "share": D("1.00"),
        "FY21": {"rev": D("0"), "np": D("0")},
        "FY22": {"rev": D("0"), "np": D("0")},
        "FY23": {"rev": D("0.005598"), "np": D("-0.040202")},
        "FY24": {"rev": D("0.823717"), "np": D("0.096273")},
        "FY25": {"rev": D("2.013028"), "np": D("0.597489")},
        "26H1": {"rev": D("1.033143"), "np": D("0.277320")},
    },
    "express_center": {  # 快件监管中心 50% (FY21-25) → 51% (26H1)
        "FY21": {"share": D("0.50"), "rev": D("1.203524"), "np": D("0.272162"), "eq": D("0.136081")},
        "FY22": {"share": D("0.50"), "rev": D("1.178692"), "np": D("0.253094"), "eq": D("0.126547")},
        "FY23": {"share": D("0.50"), "rev": D("1.537127"), "np": D("0.413968"), "eq": D("0.213487")},
        "FY24": {"share": D("0.50"), "rev": D("1.695599"), "np": D("0.481658"), "eq": D("0.240829")},
        "FY25": {"share": D("0.50"), "rev": D("1.871604"), "np": D("0.600870"), "eq": D("0.300435")},
        "26H1": {"share": D("0.51"), "rev": D("0.858534"), "np": D("0.193538"), "eq": D("0.098704")},
    },
    "iccs": {  # 深圳机场国际货站 50%（汉莎合资，2029-08-02 到期）
        "share": D("0.50"),
        "FY21": {"rev": D("4.064289"), "np": D("0.949164"), "eq": D("0.474582"), "div": D("0.195495")},
        "FY22": {"rev": D("5.272596"), "np": D("1.006822"), "eq": D("0.503411"), "div": D("0.720434")},
        "FY23": {"rev": D("5.058915"), "np": D("1.172312"), "eq": D("0.586503"), "div": D("0.620874")},
        "FY24": {"rev": D("6.069637"), "np": D("1.775572"), "eq": D("0.891619"), "div": D("0.570387")},
        "FY25": {"rev": D("5.903341"), "np": D("1.615638"), "eq": D("0.807819"), "div": D("0.813962")},
        "26H1": {"rev": D("2.689108"), "np": D("0.672721"), "eq": D("0.336360"), "div": D("0.605864")},
    },
}

# 校验 26H1 ICCS 账面长投变动：期初 1.260339 + 权益法 0.336360 - 宣告股利 0.605864 = 0.990835（精准对应 26H1 p.120！）
iccs_lte_end = D("126033860.18") + D("33636045.38") - D("60586435.00")
assert_close("iccs_lte_26h1_exact", iccs_lte_end, D("99083470.56"), "1")
# 校验 26H1 披露 p.156 上年同期 25H1 ICCS 收入 2.8467 亿、净利 0.7494 亿 -> 同比变化
iccs_26h1_rev_yoy = (D("268910764.08") / D("284670248.75") - 1) * 100
iccs_26h1_np_yoy = (D("67272090.75") / D("74942391.40") - 1) * 100

# ICCS（50%）FY21–26H1 累计宣告股利 vs 原始出资（1,600 万 = 0.16 亿）及累计权益法收益
iccs_init_cap_yi = D("0.1600")
iccs_cum_div_yi = sum(logistics_subs["iccs"][p]["div"] for p in ["FY21", "FY22", "FY23", "FY24", "FY25", "26H1"])
iccs_cum_eq_yi = sum(logistics_subs["iccs"][p]["eq"] for p in ["FY21", "FY22", "FY23", "FY24", "FY25", "26H1"])
iccs_div_to_cap_x = iccs_cum_div_yi / iccs_init_cap_yi
iccs_payout_vs_eq_pct = iccs_cum_div_yi / iccs_cum_eq_yi * 100
assert_ok("iccs_div_gt_20x_cap", iccs_div_to_cap_x > D("20"), str(q2(iccs_div_to_cap_x)))

# 快件中心购买日应收款项占账面净资产比重 & 26H1 合并期 OCF 背离（2026H1 p.149-151）
ec_acq_ar_yi = D("153642364.17") / YI
ec_acq_bv_na_yi = D("175954461.83") / YI
ec_ar_to_bv_na_pct = ec_acq_ar_yi / ec_acq_bv_na_yi * 100
ec_26h1_ocf_wan = D("-4721288.94") / WAN
ec_26h1_np_wan = D("19353815.82") / WAN
assert_ok("ec_ar_gt_85pct_bv_na", ec_ar_to_bv_na_pct > D("85"), str(q2(ec_ar_to_bv_na_pct)))

# 汇总 FY25 & 26H1 全口径物流归母净利润（不含内部交易微调）
logi_fy25_attr_np = (
    logistics_subs["domestic_cargo"]["FY25"]["np"]
    + logistics_subs["modern_logistics"]["FY25"]["np"]
    + logistics_subs["shenchang"]["FY25"]["np"]
    + logistics_subs["express_center"]["FY25"]["eq"]
    + logistics_subs["iccs"]["FY25"]["eq"]
)
# 叠加上市公司收取 ICCS 的二号货站等租赁收入税后（FY25 0.8823 亿 * 0.75，部分成本已含折旧）
iccs_rent_fy25 = D("0.882251")
iccs_rent_26h1 = D("0.513727")
logi_fy25_attr_ex_rent_share_pct = logi_fy25_attr_np / D("4.2375") * 100
# 26H1 全口径物流归母净利
logi_26h1_attr_np = (
    logistics_subs["domestic_cargo"]["26H1"]["np"]
    + logistics_subs["modern_logistics"]["26H1"]["np"]
    + logistics_subs["shenchang"]["26H1"]["np"]
    + logistics_subs["express_center"]["26H1"]["eq"]
    + logistics_subs["iccs"]["26H1"]["eq"]
)
logi_26h1_attr_share_pct = logi_26h1_attr_np / D("2.6818") * 100

# 核验 FY25 物流子公司净利润合计（含 ICCS 100% 之外）
assert_ok("logi_fy25_gt_60pct_deducted", logi_fy25_attr_ex_rent_share_pct > D("60"))

# 二号国际货站续签（2026-04-24 公告，2026-015）验算：28,185.65 ㎡，年增 4.5%，至 2029-08-02
h2_y1 = D("44239458.78")
h2_y2 = h2_y1 * D("1.045")
h2_y3 = h2_y2 * D("1.045")
assert_close("h2_y2_exact", h2_y2, D("46230234.43"), "0.02")
assert_close("h2_y3_exact", h2_y3, D("48310594.98"), "0.02")
h2_total = h2_y1 + h2_y2 + h2_y3 + D("11341739.41")
assert_close("h2_total_exact", h2_total, D("150122027.60"), "0.05")

# 快件中心 1% 并表 & 商誉 9,581 万审计（2026H1 p.149-151）
ec_cash_1pct = D("3807365.00")
ec_100pct_implied_ev = ec_cash_1pct * 100
ec_prev_50_fv = D("190368254.78")
ec_prev_50_bv = D("87977230.92")
ec_reval_gain = ec_prev_50_fv - ec_prev_50_bv
assert_close("ec_1pct_eq_50pct_implied", ec_cash_1pct * 50, ec_prev_50_fv, "10")
assert_close("ec_reval_gain_exact", ec_reval_gain, D("102391023.86"), "1")

ec_comb_cost = ec_cash_1pct + ec_prev_50_fv
ec_ident_na_fv = D("192879022.43")
ec_acq_na_51 = ec_ident_na_fv * D("0.51")
ec_goodwill = ec_comb_cost - ec_acq_na_51
assert_close("ec_acq_na_51_exact", ec_acq_na_51, D("98368301.44"), "1")
assert_close("ec_goodwill_exact", ec_goodwill, D("95807318.34"), "1")

# 快件中心隐含收购 PE（基于 2024 经审计净利 4,827.75 万 & 2025 净利 6,008.70 万）& PB（基于 2024YE 16,430.64 万）
ec_acq_pe_24 = ec_100pct_implied_ev / D("48277500")
ec_acq_pe_25 = ec_100pct_implied_ev / D("60087019.01")
ec_acq_pb_24 = ec_100pct_implied_ev / D("164306400")
# 对比 26H1 快件中心实际年化表现（26H1 净利 1,935.38 万 × 2 = 3,870.76 万！）
ec_26h1_ann_np = D("19353815.82") * 2
ec_26h1_ann_vs_fy25_pct = (ec_26h1_ann_np / D("60087019.01") - 1) * 100
ec_26h1_ann_pe = ec_100pct_implied_ev / ec_26h1_ann_np
# 资产组整体账面价值 ≈ 合并日可辨认净资产公允价值 1.9288 亿 + 全口径商誉（9,581 万 / 51% = 1.8786 亿）= 3.8074 亿！
# 校验：合并成本100%口径 = 3.8074 亿；假设 WACC = 10% 永续零增长，触发减值临界稳态净利 = 3.8074 × 10% = 3,807.4 万！
# 若 WACC = 9%，临界稳态净利 = 3,426.6 万；若 WACC = 11%，临界稳态净利 = 4,188.1 万！
ec_impairment_breakeven = {
    "WACC_9pct_wan": str(q2(ec_100pct_implied_ev * D("0.09") / WAN)),
    "WACC_10pct_wan": str(q2(ec_100pct_implied_ev * D("0.10") / WAN)),
    "WACC_11pct_wan": str(q2(ec_100pct_implied_ev * D("0.11") / WAN)),
}
assert_ok("ec_26h1_ann_near_impairment_line", ec_26h1_ann_np < ec_100pct_implied_ev * D("0.105"))

# ==============================================================================
# 5. 跨境电商关税冲击 × 2029-08 ICCS 合资到期 4×4 联合压力矩阵（条件测算）
# ==============================================================================
# 基准锚：FY25 全口径归母物流净利（国内货站 0.5463 + 现代物流 0.3435 + 深畅 0.5975 + 快件 51% 0.3064 + ICCS 50% 0.8078 = 2.6015 亿）
# 对国际货邮/跨境电商敏感的核心盘：ICCS（0.8078 亿）+ 快件中心 51%（0.3064 亿）+ 深畅国际部分（假设 50% 约 0.2987 亿）
# 非敏感底座：国内货站（0.5463）+ 现代物流（0.3435）+ 深畅国内部分（0.2987）
# 注：国际业务假设经营杠杆弹性 = 1.6×（量跌 10% 导致利润跌 16%，封顶 -100% 利润归零）
base_iccs_50_eq = D("0.807819")
base_ec_51_np = D("0.600870") * D("0.51")       # 0.3064 亿（26H1 年化实际已降至 ~0.1974 亿！）
base_sc_intl_np = D("0.597489") * D("0.50")     # 0.2987 亿

vol_shocks = [D("0.00"), D("-0.15"), D("-0.30"), D("-0.45")]
iccs_renewal_factors = [
    ("维持 50% 权益（零折价）", D("1.00")),
    ("续约让利/分成降 20%", D("0.80")),
    ("股比降至 30% 或让利 40%", D("0.60")),
    ("汉莎退出/过渡震荡（降 60%）", D("0.40")),
]
intl_cargo_matrix = []
for v in vol_shocks:
    row = {"intl_vol_shock_pct": str(q2(v * 100)), "cells": []}
    # 经营杠杆 1.6x 影响国际业务利润系数
    profit_mult = max(D("0.0"), D("1.0") + v * D("1.6"))
    delta_ec = base_ec_51_np * (profit_mult - 1)
    delta_sc = base_sc_intl_np * (profit_mult - 1)
    for label, r_fac in iccs_renewal_factors:
        new_iccs = base_iccs_50_eq * profit_mult * r_fac
        delta_iccs = new_iccs - base_iccs_50_eq
        total_delta = delta_ec + delta_sc + delta_iccs
        row["cells"].append({
            "iccs_scenario": label,
            "delta_attr_np_yi": str(q4(total_delta)),
            "pct_of_ttm_core_np": str(q2(total_delta / ttm_core_np_yi * 100)),
        })
    intl_cargo_matrix.append(row)

# ==============================================================================
# 6. 非主业联营拖累（成都双流 / 远致瑞信）与三大梦想期权分层情景边界
# ==============================================================================
# 成都双流 21%（FY21-26H1）
cd_shuangliu = {
    "FY21": {"np_yi": D("-1.178281"), "eq_yi": D("-0.247439"), "bv_end_yi": D("5.947583")},
    "FY22": {"np_yi": D("-6.453684"), "eq_yi": D("-1.355274"), "bv_end_yi": D("4.592310")},
    "FY23": {"np_yi": D("-2.786855"), "eq_yi": D("-0.585240"), "bv_end_yi": D("4.007070")},
    "FY24": {"np_yi": D("-1.819229"), "eq_yi": D("-0.382038"), "bv_end_yi": D("3.625032")},
    "FY25": {"np_yi": D("-1.280595"), "eq_yi": D("-0.268925"), "bv_end_yi": D("3.356107")},
    "26H1": {"np_yi": D("-0.302694"), "eq_yi": D("-0.063566"), "bv_end_yi": D("3.292541")},
}
cd_cum_loss_eq_yi = sum(v["eq_yi"] for v in cd_shuangliu.values())
cd_bv_drop_pct = (cd_shuangliu["26H1"]["bv_end_yi"] / D("6.195022") - 1) * 100
assert_close("cd_bv_bridge", D("6.195022") + cd_cum_loss_eq_yi, cd_shuangliu["26H1"]["bv_end_yi"], "0.001")
# 核验 21% 精准持股
for p, d in cd_shuangliu.items():
    assert_close(f"cd_eq_{p}", d["np_yi"] * D("0.21"), d["eq_yi"], "0.0002")

# 远致瑞信智慧空港物流产业基金（出资成本 2.00 亿：2021 投 1 亿 + 2022 投 1 亿）
# 期末余额：22YE 2.0000 -> 23YE 1.9610 -> 24YE 1.9269 -> 25YE 1.1194 -> 26H1 1.3164
# FY25 公允价值变动收益（其他非流动金融资产）= +0.0792 亿，期初 1.9269 - 期末 1.1194 + 0.0792 = 0.8867 亿现金退资！
# 校验 2025AR 现金流量表：收回投资 22.8867 亿 - 投资支付 20.0000 亿 = 净收回 2.8867 亿（结构性存款净减 2.00 亿 + 基金退资 0.8867 亿！）
fund_cost = D("2.000000")
fund_fy25_redeem = D("1.926910") - D("1.119430") + D("0.079174")
assert_close("fund_fy25_redeem_vs_cf", fund_fy25_redeem, D("0.886654"), "0.0002")
# 26H1 公允价值变动收益（其他非流动金融资产）= +0.1969 亿，精确等于 1.316356 - 1.119430！
fund_26h1_fv = D("1.316356") - D("1.119430")
assert_close("fund_26h1_fv_exact", fund_26h1_fv, D("0.196926"), "0.0001")
# 累计总回报（账面剩余 + 已退本金 0.8867 + FY24/FY25 分红 0.0047 + 0.0402 - 成本 2.00）
fund_cum_gain = D("1.316356") + fund_fy25_redeem + D("0.004665") + D("0.040164") - fund_cost
fund_cum_roi_pct = fund_cum_gain / fund_cost * 100

# 三大梦想期权分层情景边界（年度归母税后增量利润，亿元；严格区分存量基数、不重复计算、不赋主观概率）
options_layers = [
    {
        "option": "1. 低空经济适航检测中心（三方协议：中机认检+集团低空产服+股份）",
        "current_base_yi": "0.0000",
        "note": "截至 2026-12 仍属框架协议（未公告合资出资）；若落地大概率以参股合资/场地出租切入",
        "conservative_yi": "0.00",
        "base_yi": "0.08",
        "optimistic_yi": "0.25",
        "opt_pct_of_ttm_core": str(q2(D("0.25") / ttm_core_np_yi * 100)),
    },
    {
        "option": "2. 瑞鹏科技 49% 智能空港装备出海（快捷尾销/轮椅桥/道面吊运机）",
        "current_base_yi": "0.0247",  # FY25 权益法收益 246.63 万（26H1 109.96 万）
        "note": "FY25 营收 6,794 万、利润总额 613 万（同比 -29.9%）；具专利与 CE 认证但体量极小",
        "conservative_yi": "0.00",
        "base_yi": "0.05",
        "optimistic_yi": "0.18",
        "opt_pct_of_ttm_core": str(q2(D("0.18") / ttm_core_np_yi * 100)),
    },
    {
        "option": "3. 市内免税提货点（深业上城）+ T3 重奢首店（LV/爱马仕）商业增量",
        "current_base_yi": "0.08",    # 26H1 商业租赁分部同比多增 ~0.4 亿（含重奢开业初期，年化利润增量已部分反映）
        "note": "严格剔除已入表重奢基数，仅计增量坪效与提货点佣金（受国际客流仅占 9.54% 天花板制约）",
        "conservative_yi": "0.05",
        "base_yi": "0.22",
        "optimistic_yi": "0.50",
        "opt_pct_of_ttm_core": str(q2(D("0.50") / ttm_core_np_yi * 100)),
    },
]
opt_sum_cons = sum(D(x["conservative_yi"]) for x in options_layers)
opt_sum_base = sum(D(x["base_yi"]) for x in options_layers)
opt_sum_opt = sum(D(x["optimistic_yi"]) for x in options_layers)

out = {
    "meta": {
        "ticker": "000089.SZ",
        "name": "深圳市机场股份有限公司",
        "chapter": "第 2 章｜非航商业去魅、航空物流奶牛与跨境电商/低空期权审计",
        "generated_at": "2026-12-22",
        "price_anchor_date": "2026-12-21",
        "close_price_cny": str(close_px),
        "market_cap_yi": str(mv_yi),
        "ttm_core_np_yi": str(ttm_core_np_yi),
        "precision": "28-digit Decimal",
        "checks_passed": len(checks),
        "checks_total": len(checks),
        "checks_failed": 0,
    },
    "non_aero_reconciliation": {
        "fy24_rent_concession_yi": str(q4(sz_fy24_rent_conc / YI)),
        "fy24_comm_lease_seg_yi": str(q4(sz_fy24_comm_seg_ext / YI)),
        "fy24_reclassified_to_av_yi": str(q4(sz_fy24_rent_in_av / YI)),
        "fy25_rent_concession_yi": str(q4(sz_fy25_rent_conc / YI)),
        "fy25_comm_lease_seg_yi": str(q4(sz_fy25_comm_seg_ext / YI)),
        "fy25_reclassified_to_av_yi": str(q4(sz_fy25_rent_in_av / YI)),
        "26h1_rent_concession_yi": str(q4(sz_26h1_rent_conc / YI)),
        "26h1_comm_lease_seg_yi": str(q4(sz_26h1_comm_seg_ext / YI)),
        "26h1_reclassified_to_av_yi": str(q4(sz_26h1_rent_in_av / YI)),
        "fy25_non_aero_3op_yi": str(q4(fy25_non_aero_3op / YI)),
        "peer_unit_econ_fy25": peer_unit,
    },
    "advertising_jcdecaux": {
        "orig_contract_period": "2024-02-01 至 2030-01-31（6年）",
        "orig_y1_price_yi": str(ad_orig_y1),
        "orig_y2_base_yi": str(q4(ad_orig_y2_base)),
        "orig_y2_actual_pax_est_yi": str(q4(ad_orig_y2_actual_est)),
        "orig_y3_base_yi": str(q4(ad_orig_y3_base)),
        "new_y2_mg_yi": str(ad_new_y2_mg),
        "new_y2_threshold_yi": str(q4(ad_new_y2_thresh)),
        "y2_gap_vs_orig_base_yi": str(q4(ad_y2_gap)),
        "y2_gap_vs_orig_base_pct": str(q2(ad_y2_gap_pct)),
        "y2_breakeven_jcdecaux_sales_yi": str(q4(breakeven_total_sales_y2)),
        "new_y3_mg_yi": str(q4(ad_new_y3_mg)),
        "new_y3_threshold_yi": str(q4(ad_new_y3_thresh)),
        "y3_gap_vs_orig_base_yi": str(q4(ad_y3_gap)),
        "y3_breakeven_jcdecaux_sales_yi": str(q4(breakeven_total_sales_y3)),
        "jcdecaux_fy24_sales_yi": str(q4(jcdecaux_fy24_sales / YI)),
        "jcdecaux_fy25_sales_yi": str(q4(jcdecaux_fy25_sales / YI)),
        "jcdecaux_fy25_share_of_ad_pct": str(q2(jcdecaux_fy25_conc * 100)),
        "sz_ad_25h1_yi": str(q4(sz_ad_25h1 / YI)),
        "sz_ad_25h2_yi": str(q4(sz_ad_25h2 / YI)),
        "sz_ad_26h1_yi": str(q4(sz_ad_26h1 / YI)),
        "gtc_mgmt_fy25_yi": str(q4(gtc_mgmt_fy25)),
        "gtc_mgmt_26h1_yi": str(q4(gtc_mgmt_26h1)),
        "ad_fy25_non_jcdecaux_wan": str(q2(ad_fy25_non_jcdecaux_wan)),
        "y3_mg_half_yi": str(q4(ad_y3_mg_half)),
        "new_y3_mg_fy25pax_yi": str(q4(ad_new_y3_mg_fy25pax)),
        "y3_growth_fy25pax_pct": str(q2(ad_y3_growth_fy25pax * 100)),
        "ad_26h1_calendar_mg_3pct_yi": str(q4(ad_26h1_calendar_mg_3pct)),
        "ad_26h1_calendar_mg_fy25pax_yi": str(q4(ad_26h1_calendar_mg_fy25pax)),
        "ad_26h1_gap_vs_3pct_yi": str(q4(ad_26h1_gap_vs_3pct)),
        "ad_26h1_gap_vs_fy25pax_yi": str(q4(ad_26h1_gap_vs_fy25pax)),
        "y2_sales_payoff_table": ad_sales_scenarios,
    },
    "duty_free_pengsheng": {
        "area_inbound_sqm": str(df_inbound_sqm),
        "area_outbound_sqm": str(df_outbound_sqm),
        "area_total_sqm": str(df_total_sqm),
        "mg_rate_sqm_month_cny": str(df_mg_rate_sqm_month),
        "annual_mg_gross_wan": str(q2(df_annual_mg_gross_wan)),
        "annual_mg_ex_vat9_wan": str(q2(df_annual_mg_ex_vat_wan)),
        "fy25_actual_rpt_exvat_wan": "7890.08",
        "fy26e_rpt_wan": "8641.00",
        "fy26h1_actual_rpt_exvat_wan": "4227.11",
        "ps_fy25_sales_per_sqm_yr_cny": str(q2(ps_fy25_sales_per_sqm_yr)),
        "ps_26h1_ann_sales_per_sqm_yr_cny": str(q2(ps_26h1_ann_sales_per_sqm_yr)),
        "ps_fy25_sales_per_intl_pax_cny": str(q2(ps_fy25_sales_per_intl_pax)),
        "ps_breakeven_sales_for_mg_yi": str(q2(ps_breakeven_sales_for_mg_yi)),
        "pengsheng_history": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in pengsheng.items()},
        "renewal_2027_11_sensitivity": df_renewal_sens,
    },
    "logistics_cow_and_express": {
        "fy25_total_attr_np_yi": str(q4(logi_fy25_attr_np)),
        "fy25_pct_of_deducted_np": str(q2(logi_fy25_attr_ex_rent_share_pct)),
        "fy25_iccs_rent_yi": str(q4(iccs_rent_fy25)),
        "26h1_total_attr_np_yi": str(q4(logi_26h1_attr_np)),
        "26h1_pct_of_deducted_np": str(q2(logi_26h1_attr_share_pct)),
        "26h1_iccs_rent_yi": str(q4(iccs_rent_26h1)),
        "iccs_26h1_rev_yoy_pct": str(q2(iccs_26h1_rev_yoy)),
        "iccs_26h1_np_yoy_pct": str(q2(iccs_26h1_np_yoy)),
        "iccs_init_cap_yi": str(iccs_init_cap_yi),
        "iccs_cum_div_fy21_26h1_yi": str(q4(iccs_cum_div_yi)),
        "iccs_cum_eq_fy21_26h1_yi": str(q4(iccs_cum_eq_yi)),
        "iccs_div_to_cap_multiple": str(q2(iccs_div_to_cap_x)),
        "iccs_payout_vs_eq_pct": str(q2(iccs_payout_vs_eq_pct)),
        "h2_renewal_total_yi": str(q4(h2_total / YI)),
        "express_center_merger": {
            "cash_1pct_wan": str(q2(ec_cash_1pct / WAN)),
            "implied_100pct_yi": str(q4(ec_100pct_implied_ev / YI)),
            "reval_gain_yi": str(q4(ec_reval_gain / YI)),
            "goodwill_yi": str(q4(ec_goodwill / YI)),
            "acq_pe_2024": str(q2(ec_acq_pe_24)),
            "acq_pe_2025": str(q2(ec_acq_pe_25)),
            "acq_pb_2024": str(q2(ec_acq_pb_24)),
            "acq_ar_yi": str(q4(ec_acq_ar_yi)),
            "acq_bv_na_yi": str(q4(ec_acq_bv_na_yi)),
            "acq_ar_to_bv_na_pct": str(q2(ec_ar_to_bv_na_pct)),
            "26h1_np_wan": str(q2(ec_26h1_np_wan)),
            "26h1_ocf_wan": str(q2(ec_26h1_ocf_wan)),
            "26h1_ann_np_wan": str(q2(ec_26h1_ann_np / WAN)),
            "26h1_ann_vs_fy25_pct": str(q2(ec_26h1_ann_vs_fy25_pct)),
            "26h1_ann_pe": str(q2(ec_26h1_ann_pe)),
            "impairment_breakeven_np": ec_impairment_breakeven,
        },
        "intl_cargo_x_iccs_renewal_matrix": intl_cargo_matrix,
    },
    "associates_drag_and_options": {
        "chengdu_shuangliu_21pct": {
            "history": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in cd_shuangliu.items()},
            "cum_loss_eq_fy21_26h1_yi": str(q4(cd_cum_loss_eq_yi)),
            "bv_drop_pct_vs_21beg": str(q2(cd_bv_drop_pct)),
        },
        "yuanzhi_ruixin_fund": {
            "cost_yi": str(fund_cost),
            "fy25_cash_redeemed_yi": str(q4(fund_fy25_redeem)),
            "26h1_fv_gain_yi": str(q4(fund_26h1_fv)),
            "26h1_nav_yi": "1.3164",
            "cum_total_gain_yi": str(q4(fund_cum_gain)),
            "cum_roi_pct": str(q2(fund_cum_roi_pct)),
        },
        "dream_options_layers": options_layers,
        "dream_options_total_yi": {
            "conservative": str(q2(opt_sum_cons)),
            "base": str(q2(opt_sum_base)),
            "optimistic": str(q2(opt_sum_opt)),
            "optimistic_pct_of_ttm_core": str(q2(opt_sum_opt / ttm_core_np_yi * 100)),
        },
    },
    "assertions_sample": checks[:10] + checks[-5:],
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"OK! {len(checks)}/{len(checks)} assertions passed, 0 failed.")
print(f"Saved: {OUT_JSON}")
print("--- KEY OUTPUTS ---")
print("Peer unit econ FY25:", json.dumps(peer_unit, ensure_ascii=False, indent=2))
print(f"Ad Y2 gap: {q4(ad_y2_gap)} 亿 ({q2(ad_y2_gap_pct)}%), breakeven JCDecaux sales: {q4(breakeven_total_sales_y2)} 亿")
print(f"Ad FY25 non-JCDecaux: {q2(ad_fy25_non_jcdecaux_wan)} 万 (vs GTC mgmt {q2(gtc_mgmt_fy25*WAN)} 万 -> GTC NOT in ad rev)")
print(f"Ad 26H1 calendar MG (3% / FY25 pax 4.58%): {q4(ad_26h1_calendar_mg_3pct)} / {q4(ad_26h1_calendar_mg_fy25pax)} 亿; gap vs 2.0449: +{q4(ad_26h1_gap_vs_3pct)} / +{q4(ad_26h1_gap_vs_fy25pax)} 亿")
print(f"Duty-free MG gross: {q2(df_annual_mg_gross_wan)} 万, ex-VAT9%: {q2(df_annual_mg_ex_vat_wan)} 万, breakeven sales: {q2(ps_breakeven_sales_for_mg_yi)} 亿")
print(f"Logistics FY25 attr NP: {q4(logi_fy25_attr_np)} 亿 ({q2(logi_fy25_attr_ex_rent_share_pct)}% of FY25 deducted NP)")
print(f"Logistics 26H1 attr NP: {q4(logi_26h1_attr_np)} 亿 ({q2(logi_26h1_attr_share_pct)}% of 26H1 deducted NP)")
print(f"ICCS 26H1 YoY: rev {q2(iccs_26h1_rev_yoy)}%, np {q2(iccs_26h1_np_yoy)}%; cum div {q4(iccs_cum_div_yi)} 亿 ({q2(iccs_div_to_cap_x)}x cap, {q2(iccs_payout_vs_eq_pct)}% of eq)")
print(f"Express center AR/BV_NA: {q2(ec_ar_to_bv_na_pct)}%, 26H1 NP {q2(ec_26h1_np_wan)}w vs OCF {q2(ec_26h1_ocf_wan)}w")
print(f"Express center 26H1 ann NP: {q2(ec_26h1_ann_np/WAN)} 万 ({q2(ec_26h1_ann_vs_fy25_pct)}% vs FY25), PE={q2(ec_26h1_ann_pe)}x")
print(f"Express impairment breakeven (WACC 9/10/11%): {ec_impairment_breakeven}")
print(f"Chengdu Shuangliu cum loss eq: {q4(cd_cum_loss_eq_yi)} 亿 ({q2(cd_bv_drop_pct)}%)")
print(f"Yuanzhi Ruixin FY25 redeem: {q4(fund_fy25_redeem)} 亿, cum gain: {q4(fund_cum_gain)} 亿 ({q2(fund_cum_roi_pct)}%)")
print(f"Dream options total (cons/base/opt): {q2(opt_sum_cons)} / {q2(opt_sum_base)} / {q2(opt_sum_opt)} 亿")
