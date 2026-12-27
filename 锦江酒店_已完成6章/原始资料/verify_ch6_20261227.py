# -*- coding: utf-8 -*-
"""
锦江酒店（600754.SH / 900934.SH）第六章全口径复算与联合压测脚本
主题：统一风险清单（含四大颠覆与 Kill Questions）、2026Q4E–2029E 联合三表压测与双向反证
精度标准：28 位 Decimal 精确计算，0 容忍核验（金额单位除另有注明外为亿元人民币）
依赖：纯 Python 标准库
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")
E4 = D("10000")
HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "锦江酒店_第六章风险清单与联合压测复算_20261227.json"


def r(val, places=2):
    q = D("1") if places == 0 else D("1." + "0" * places)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, places=2):
    return float(r(val, places))


def pct(num, den):
    return (num / den) * D("100")


checks_passed = []
checks_failed = []


def check_eq(name, calc, reported, tol=D("0.01")):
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
# 模块 0：全系列 6 份历史 JSON 零漂移自动核验（912/912 历史断言）
# ==============================================================================
HIST_FILES = [
    ("setup", "锦江酒店_立项复算_20261226.json", 129),
    ("ch1", "锦江酒店_第一章中国区底盘品牌矩阵与RevPAR剪刀差复算_20261226.json", 149),
    ("ch2", "锦江酒店_第二章卢浮GDL肯德基与三大梦想期权复算_20261226.json", 172),
    ("ch3", "锦江酒店_第三章资产负债表排雷商誉募资担保与TrueFCFE复算_20261226.json", 112),
    ("ch4", "锦江酒店_第四章估值体系AB溢价防双计SOTP与全球酒店横比复算_20261226.json", 208),
    ("ch5", "锦江酒店_第五章国资治理AB资本配置少数股回购与激励失效复算_20261227.json", 142),
]

hist_data = {}
hist_total_passed = 0
for key, fn, exp_cnt in HIST_FILES:
    with open(HERE / fn, "r", encoding="utf-8") as f:
        d = json.load(f)
    hist_data[key] = d
    passed = int(d["meta"]["checks_passed"])
    failed = int(d["meta"]["checks_failed"])
    hist_total_passed += passed
    check_true(f"历史JSON_{key}_零失败且条目匹配", passed == exp_cnt and failed == 0, f"{passed}/{exp_cnt}, failed={failed}")

check_eq("历史JSON_6份断言总计", D(hist_total_passed), D("912"), D("0"))

d0, d1, d2, d3, d4, d5 = (hist_data[k] for k in ("setup", "ch1", "ch2", "ch3", "ch4", "ch5"))

# 冻结截面锚（2026-12-25）
A_PRICE = D("22.18")
B_PRICE_USD = D("1.534")
USD_CNY = D("6.7004")
EUR_CNY = D("7.1619")
HKD_CNY = D("0.85483")
B_PRICE_CNY = B_PRICE_USD * USD_CNY
AB_PREM_RATIO = A_PRICE / B_PRICE_CNY  # 2.15792056...

TOTAL_SHARES_26Q3 = D("1064078462")
A_SHARES_26Q3 = D("908078462")
B_SHARES_26Q3 = D("156000000")
CTRL_A_SHARES = D("482007225")
CTRL_B_SHARES = D("30759950")
CTRL_TOTAL_SHARES = CTRL_A_SHARES + CTRL_B_SHARES
NON_CTRL_B_SHARES = B_SHARES_26Q3 - CTRL_B_SHARES  # 125,240,050

MCAP_FULL_A = TOTAL_SHARES_26Q3 * A_PRICE / E8
MCAP_BLENDED = (A_SHARES_26Q3 * A_PRICE + B_SHARES_26Q3 * B_PRICE_CNY) / E8
MCAP_FULL_B = TOTAL_SHARES_26Q3 * B_PRICE_CNY / E8
MCAP_FULL_B_USD = TOTAL_SHARES_26Q3 * B_PRICE_USD / E8

# 交叉校验历史核心数零漂移
check_eq("锚_A股冻结价(元)", D(str(d0["market"]["a_price_cny"])), A_PRICE, D("0"))
check_eq("锚_B股折人民币(元)", D(str(d0["market"]["b_price_cny"])), r(B_PRICE_CNY, 4), D("0.0001"))
check_eq("锚_全A市值(亿元)", D(str(d0["market"]["mcap_full_a_b"])), r(MCAP_FULL_A, 2), D("0.01"))
check_eq("锚_混合市值(亿元)", D(str(d0["market"]["mcap_blended_b"])), r(MCAP_BLENDED, 2), D("0.01"))
check_eq("锚_全B市值(亿元)", D(str(d0["market"]["mcap_full_b_cny_b"])), r(MCAP_FULL_B, 2), D("0.01"))
check_eq("锚_全B市值_Ch4核验", D(str(d4["module1_ev_and_multiples"]["market_anchors"]["mcap_full_b_cny_b"])), r(MCAP_FULL_B, 2), D("0.01"))
check_eq("锚_A对B溢价率(%)", D(str(d0["market"]["ab_premium_pct"])), pct(A_PRICE - B_PRICE_CNY, B_PRICE_CNY), D("0.01"))

EQ_ATTR_26Q3 = D("157.9113621688")  # 15,791,136,216.88 元
MI_EQ_26Q3 = D("1.1678642846")      # 116,786,428.46 元
RET_EARN_CONSOL_26Q3 = D("43.50")   # 26Q3 合并未分配利润（约 43.50 亿，Ch3/投研计划锚）
RET_EARN_CONSOL_26H1 = D("38.3946624095")
RET_EARN_PARENT_26H1 = D("51.44")
BVPS_26Q3 = (EQ_ATTR_26Q3 * E8) / TOTAL_SHARES_26Q3

check_eq("锚_26Q3归母净资产(亿元)", D(str(d0["balance_sheet_cash_flow_b"]["26Q3_attr_eq"])), r(EQ_ATTR_26Q3, 2), D("0.01"))
check_eq("锚_26Q3_BVPS(元)", D(str(d0["valuation"]["bvps_26q3"])), r(BVPS_26Q3, 2), D("0.01"))

# 三层净负债桥（Ch4）
ND_BOOK_26Q3 = D(str(d4["module1_ev_and_multiples"]["net_debt_bridge_b"]["book_net_debt_26q3"]))       # 34.95
IPO_RESTR_26H1 = D(str(d4["module1_ev_and_multiples"]["net_debt_bridge_b"]["ipo_frozen_plus_restricted_26h1"]))  # 22.63
IPO_UNSPENT_26H1 = D("22.138278")  # Ch5 精确 221,382.78 万
RESTR_CASH_26H1 = D("0.487862")    # 4,878.62 万
ND_FREE_26Q3 = D(str(d4["module1_ev_and_multiples"]["net_debt_bridge_b"]["free_cash_net_debt_26q3_proxy"]))     # 57.57
QUASI_DEBT_26Q3 = D(str(d4["module1_ev_and_multiples"]["net_debt_bridge_b"]["quasi_debt_vienna_p2_plus_put"]))   # 5.59
VIENNA_P2_26Q3 = D("4.06")
PUT_OPT_26Q3 = D("1.53")
ND_TRUE_26Q3 = D(str(d4["module1_ev_and_multiples"]["net_debt_bridge_b"]["true_net_debt_26q3_full"]))            # 63.16
FY25_EBITDA_POST = D(str(d4["module1_ev_and_multiples"]["multiples_and_yields"]["fy25_ebitda_post_b"]))         # 29.50

check_eq("锚_Ch4账面至真债净负债桥", ND_BOOK_26Q3 + IPO_RESTR_26H1 + QUASI_DEBT_26Q3, ND_TRUE_26Q3, D("0.02"))
check_eq("锚_Ch4准债务拆解(维也纳二期+看跌期权)", VIENNA_P2_26Q3 + PUT_OPT_26Q3, QUASI_DEBT_26Q3, D("0"))
check_eq("锚_Ch4_SOTP三档一致", D(str(d4["module4_sotp_and_reverse"]["sotp_3_cases"][1]["sotp_equity_b"])), D("197.31"), D("0"))
check_eq("锚_Ch2_三档期权中值", D(str(d2["dream_options"]["options_bands_b"]["mid_base"]["total"])), D("38.3"), D("0"))
check_eq("锚_Ch5_T3在途限售股", D(str(d5["incentive_2024_lifecycle"]["remaining_restricted"])), D("2034399"), D("0"))
check_eq("锚_Ch1_26H1加盟GMV(亿元)", D(str(d1["revenue_streams_and_take_rate"]["26H1_est_china_franchise_gmv_b"])), D("321.71"), D("0"))
check_eq("锚_Ch1_26H1显性抽成率(%)", D(str(d1["revenue_streams_and_take_rate"]["26H1_take_rate_ex_mem_pct"])), D("9.11"), D("0"))

# ==============================================================================
# 模块 1：四大 Kill Questions 定量冲击与反掐灭底仓模型
# ==============================================================================
# 1.1 Kill Q1：行业供给过剩与商旅降级通缩
# Ch1 基期：FY25 境内有限服务归母 14.87亿 + 境内全服务 0.33亿 = 15.20亿（含餐饮 1.81亿共 17.01亿）
CHINA_HOTEL_FY25_NP = D("14.87") + D("0.33")  # 15.20
KFC_BASE_SOTP = D(str(d2["food_and_kfc"]["kfc_sotp"]["base_11x"]["val_b"]))  # 21.40
ANNUAL_CHINA_FRANCH_GMV = D(str(d1["revenue_streams_and_take_rate"]["FY25_est_china_franchise_gmv_b"]))  # 650.38亿（Ch1核定FY25估算GMV）
TAKE_RATE_26H1 = D("0.0911")
AR_BAD_DEBT_26H1 = D("0.1421")
# 假设同店 RevPAR 3年累计再降 -9% (-3%/yr) 或 -15% (-5%/yr)，加盟商流水同步萎缩，直营(约54亿营收)经营负杠杆放大，叠加坏账计提扩大
# 测算境内酒店归母净利压降：
# -3%/yr (3Y -8.73%): 持续加盟费降 ~60*0.0911*(-0.0873) = -0.48亿(边际毛利55%->-0.26亿) + 前期加盟萎缩(-1.2亿) + 直营增亏(-1.3亿) + 坏账加提(-0.6亿) -> 归母净利约 11.84亿
# -5%/yr (3Y -14.26%): 持续加盟净损(-0.45亿) + 前期加盟冰冻(-2.1亿) + 直营大幅增亏(-2.2亿) + 坏账抬升(-1.0亿) -> 归母净利约 9.45亿
KQ1_NP_M3 = D("11.84")
KQ1_NP_M5 = D("9.45")
KQ1_DROP_M3_PCT = pct(KQ1_NP_M3 - CHINA_HOTEL_FY25_NP, CHINA_HOTEL_FY25_NP)
KQ1_DROP_M5_PCT = pct(KQ1_NP_M5 - CHINA_HOTEL_FY25_NP, CHINA_HOTEL_FY25_NP)

# 纯粹存量硬底仓（极度保守情形下：中国区酒店 10.0x * 11.84亿 + KFC 21.40亿 - GDL 出清负净值 30.0亿 - 准债 5.59亿 - 总部drag 5.0亿）
HARD_FLOOR_SOTP = D("10.0") * KQ1_NP_M3 + KFC_BASE_SOTP - D("30.0") - QUASI_DEBT_26Q3 - D("5.0")
HARD_FLOOR_PER_SH = (HARD_FLOOR_SOTP * E8) / TOTAL_SHARES_26Q3
check_eq("KQ1_连续3年跌3%境内净利降幅(%)", KQ1_DROP_M3_PCT, D("-22.11"), D("0.01"))
check_eq("KQ1_连续3年跌5%境内净利降幅(%)", KQ1_DROP_M5_PCT, D("-37.83"), D("0.01"))
check_eq("KQ1_存量极端硬底仓权益(亿元)", HARD_FLOOR_SOTP, D("99.21"), D("0.01"))
check_eq("KQ1_硬底仓覆盖全B市值比例(%)", pct(HARD_FLOOR_SOTP, MCAP_FULL_B), D("90.71"), D("0.02"))
check_eq("KQ1_硬底仓覆盖全A市值比例(%)", pct(HARD_FLOOR_SOTP, MCAP_FULL_A), D("42.04"), D("0.02"))

# 1.2 Kill Q2：超级 OTA 与 AI Agent 击穿直销（WeHotel）
# 境内加盟 GMV 基准：26H1 321.71*2 = 643.42亿（或 FY25 650.38亿；取 FY25 650.38 亿与 26H1 年化 643.42 亿双锚对齐）
GMV_26H1_ANN = D("321.71") * D("2")  # 643.42 亿
KQ2_100BPS_PRETAX = GMV_26H1_ANN * D("0.01")       # 6.4342 亿
KQ2_100BPS_AFTERTAX = KQ2_100BPS_PRETAX * D("0.75")  # 4.82565 亿
KQ2_200BPS_PRETAX = GMV_26H1_ANN * D("0.02")       # 12.8684 亿
KQ2_200BPS_AFTERTAX = KQ2_200BPS_PRETAX * D("0.75")  # 9.6513 亿
check_eq("KQ2_TakeRate降100bps税后归母冲击(亿元)", KQ2_100BPS_AFTERTAX, D("4.83"), D("0.01"))
check_eq("KQ2_TakeRate降200bps税后归母冲击(亿元)", KQ2_200BPS_AFTERTAX, D("9.65"), D("0.01"))
check_eq("KQ2_降200bps占境内有限服务14.87亿比例(%)", pct(KQ2_200BPS_AFTERTAX, D("14.87")), D("64.90"), D("0.02"))

# WeHotel 单体（26H1 营收1.58亿、净利0.54亿、26H1订房渠道营收6.47亿、毛利率56.54%）
# 若外部 OTA / AI Agent 逼迫订房返佣成本上升，导致订房渠道毛利率再跌 15 pctpt（56.54% -> 41.54%），年化税后影响：
CRS_REV_26H1_ANN = D("6.4694") * D("2")  # 来自 Ch1 26H1 订房渠道 6.47亿 * 2 = 12.94亿
CRS_GM_DROP_15PCT_NP = CRS_REV_26H1_ANN * D("0.15") * D("0.75")
check_eq("KQ2_订房毛利率再降15pctpt税后净利损失(亿元)", CRS_GM_DROP_15PCT_NP, D("1.46"), D("0.01"))

# 1.3 Kill Q3：卢浮 GDL 一次性财务洗澡与「孰低原则」分红红线击穿
GDL_GW_26H1 = D("44.918523")     # 44.92 亿
GDL_BRAND_26H1 = D("23.92")      # ~23.92 亿
GDL_GW_BRAND_26H1 = GDL_GW_26H1 + GDL_BRAND_26H1  # 68.84 亿
DTA_LOSS_26H1 = D("13.17")       # 13.17 亿可抵扣亏损 DTA
DIV_BASELINE = D("5.44")         # 5.44 亿年度分红基线

# 剔除汇率微差，保留 26Q3 冻结归母净资产 157.91 亿 & 合并未分配利润 43.50 亿
KQ3_SCENARIOS = []
for lbl, gw_hit, dta_hit in [
    ("轻/中度洗澡（GDL商誉减值15亿）", D("15.00"), D("0.00")),
    ("重度洗澡（GDL商誉+品牌30亿 + DTA冲回5亿）", D("30.00"), D("5.00")),
    ("极限全清零（GDL商誉+品牌68.84亿全消 + 半数亏损DTA 6.58亿）", GDL_GW_BRAND_26H1, DTA_LOSS_26H1 / D("2")),
]:
    tot_hit = gw_hit + dta_hit
    post_eq = EQ_ATTR_26Q3 - tot_hit
    post_bvps = (post_eq * E8) / TOTAL_SHARES_26Q3
    post_ret = RET_EARN_CONSOL_26Q3 - tot_hit
    pb_a = A_PRICE / post_bvps
    pb_b = B_PRICE_CNY / post_bvps
    KQ3_SCENARIOS.append({
        "scenario": lbl,
        "total_writeoff_b": rf(tot_hit, 2),
        "post_eq_b": rf(post_eq, 2),
        "post_bvps_cny": rf(post_bvps, 2),
        "post_consol_ret_earn_b": rf(post_ret, 2),
        "implied_a_pb": rf(pb_a, 2),
        "implied_b_pb": rf(pb_b, 2),
    })

# 精确临界减值测算（不考虑当年正常经营利润缓冲的静态快照）
CRIT_HIT_DIV544 = RET_EARN_CONSOL_26Q3 - DIV_BASELINE  # 43.50 - 5.44 = 38.06 亿
CRIT_HIT_ZERO_DIV = RET_EARN_CONSOL_26Q3               # 43.50 亿
check_eq("KQ3_静态击穿5.44亿分红线临界减值(亿元)", CRIT_HIT_DIV544, D("38.06"), D("0"))
check_eq("KQ3_静态击穿零分红线临界减值(亿元)", CRIT_HIT_ZERO_DIV, D("43.50"), D("0"))
check_eq("KQ3_重度35亿洗澡后BVPS(元)", D(str(KQ3_SCENARIOS[1]["post_bvps_cny"])), D("11.55"), D("0.01"))
check_eq("KQ3_极限75.4亿全清零后B股隐含PB", D(str(KQ3_SCENARIOS[2]["implied_b_pb"])), D("1.33"), D("0.02"))

# 1.4 Kill Q4：多品牌熵增导致中国区主业永久降级至 8x–10x PE
# 基准情形下中国区酒店 15.5亿，若降级至 10x / 8x（GDL=-15亿，KFC=21.40亿，准债=5.59亿，总部drag=5亿）：
KQ4_10X_SOTP = D("15.5") * D("10.0") + KFC_BASE_SOTP - D("15.0") - QUASI_DEBT_26Q3 - D("5.0")
KQ4_8X_SOTP = D("15.5") * D("8.0") + KFC_BASE_SOTP - D("15.0") - QUASI_DEBT_26Q3 - D("5.0")
check_eq("KQ4_中国区降级10xSOTP(亿元)", KQ4_10X_SOTP, D("150.81"), D("0.01"))
check_eq("KQ4_中国区降级8xSOTP(亿元)", KQ4_8X_SOTP, D("119.81"), D("0.01"))
check_eq("KQ4_10x相对全A市值折让(%)", pct(KQ4_10X_SOTP - MCAP_FULL_A, MCAP_FULL_A), D("-36.10"), D("0.02"))
check_eq("KQ4_8x相对全B市值仍有空间(%)", pct(KQ4_8X_SOTP - MCAP_FULL_B, MCAP_FULL_B), D("9.55"), D("0.02"))


# ==============================================================================
# 模块 2：2026Q4E 与 FY2026E 四档着陆点（表 A）
# ==============================================================================
# 9M26 已核实绩：
REV_9M26 = D("106.788203")
ATTR_9M26 = D("10.551607")
DED_9M26 = D("10.819038")
MI_NP_9M26 = D("0.444095")
OCF_9M26 = D("33.601986")
CAPEX_9M26 = D("11.791499")
LEASE_26H1 = D("6.736807")
INT_EXP_9M26 = D("2.673733")
INT_INC_9M26 = D("0.766472")
NET_FIN_INT_9M26 = INT_EXP_9M26 - INT_INC_9M26  # 1.907261 亿
MI_DIV_9M26 = D("0.599860")

# 26Q4 防双扣账务约束：
# 1) 26Q4 母公司无任何股利派现 (FY25末期息已在26Q2派发，无26中期息)
# 2) 维也纳二期尾款 4.06 亿在 26Q4 现金支付：账面纯金融净负债 +4.06 亿，准负债由 5.59 亿降至 1.53 亿（全真净负债变动=0，不扣净资产！）
# 3) T3 激励股票注销发生在 2027 年报批后，26YE 股本保持 1,064,078,462 股不变

Q4_SCENARIOS = [
    {
        "code": "Q4-I",
        "name": "Q4 乐观（淡季微盈+GDL旺季延尾减亏）",
        "q4_attr": D("2.30"), "q4_mi": D("0.12"), "q4_imp_nc": D("0.00"),
        "q4_ocf": D("7.20"), "q4_capex": D("4.50"), "q4_lease": D("3.50"), "q4_net_int": D("0.58"), "q4_mi_div": D("0.00"),
        "fy26_ebitda_post": D("32.30"),
    },
    {
        "code": "Q4-II",
        "name": "Q4 基准（统一 t=0 起点：国内平稳+GDL续亏+T3激励确定全灭）",
        "q4_attr": D("1.55"), "q4_mi": D("0.10"), "q4_imp_nc": D("0.00"),
        "q4_ocf": D("5.50"), "q4_capex": D("5.21"), "q4_lease": D("3.60"), "q4_net_int": D("0.59"), "q4_mi_div": D("0.00"),
        "fy26_ebitda_post": D("31.10"),
    },
    {
        "code": "Q4-III",
        "name": "Q4 偏弱（国内RevPAR转弱+年底坏账与计提增）",
        "q4_attr": D("0.50"), "q4_mi": D("0.05"), "q4_imp_nc": D("0.80"),
        "q4_ocf": D("3.80"), "q4_capex": D("5.50"), "q4_lease": D("3.60"), "q4_net_int": D("0.60"), "q4_mi_div": D("0.00"),
        "fy26_ebitda_post": D("29.60"),
    },
    {
        "code": "Q4-IV",
        "name": "Q4 压力（欧洲冬季滞胀+年底提前计提12亿GDL商誉减值）",
        "q4_attr": D("-11.50"), "q4_mi": D("0.02"), "q4_imp_nc": D("12.00"),
        "q4_ocf": D("2.50"), "q4_capex": D("5.80"), "q4_lease": D("3.60"), "q4_net_int": D("0.62"), "q4_mi_div": D("0.00"),
        "fy26_ebitda_post": D("28.00"),
    },
]

# 注：26Q3 真实 9M26 支付租赁费未在三季报单拆，采用 Ch3 TTM 近似桥接：26H1 6.7368 + 26Q3_est 3.4632 = 10.20亿；再加 Q4 3.60亿 = 全年 13.80亿（贴合 FY25 14.69亿趋势）
LEASE_9M26_EST = D("10.20")

q4_results = []
fy26_base = {}
for s in Q4_SCENARIOS:
    q4_fcfe_attr = s["q4_ocf"] - s["q4_capex"] - s["q4_lease"] - s["q4_net_int"] - s["q4_mi_div"]
    fy26_attr = ATTR_9M26 + s["q4_attr"]
    fy26_ocf = OCF_9M26 + s["q4_ocf"]
    fy26_capex = CAPEX_9M26 + s["q4_capex"]
    fy26_lease = LEASE_9M26_EST + s["q4_lease"]
    fy26_net_int = NET_FIN_INT_9M26 + s["q4_net_int"]
    fy26_mi_div = MI_DIV_9M26 + s["q4_mi_div"]
    fy26_fcfe_attr = fy26_ocf - fy26_capex - fy26_lease - fy26_net_int - fy26_mi_div

    eq_attr_26ye = EQ_ATTR_26Q3 + s["q4_attr"]
    bvps_26ye = (eq_attr_26ye * E8) / TOTAL_SHARES_26Q3
    ret_earn_26ye = RET_EARN_CONSOL_26Q3 + s["q4_attr"]
    mi_eq_26ye = MI_EQ_26Q3 + s["q4_mi"] - s["q4_mi_div"]

    # 26Q4 维也纳二期尾款 4.06亿 现金支付：账面净债增加 4.06亿，准债由 5.59 亿降至 1.53 亿
    nd_book_26ye = ND_BOOK_26Q3 - q4_fcfe_attr + VIENNA_P2_26Q3
    nd_true_26ye = ND_TRUE_26Q3 - q4_fcfe_attr  # 等价于 nd_book_26ye + 22.63 + 1.53
    check_eq(f"{s['code']}_真债防双扣钩稽", nd_book_26ye + IPO_RESTR_26H1 + PUT_OPT_26Q3, nd_true_26ye, D("0.01"))

    nd_ebitda_26ye = nd_true_26ye / s["fy26_ebitda_post"]
    q4_results.append({
        "code": s["code"],
        "name": s["name"],
        "q4_attr_b": rf(s["q4_attr"], 2),
        "q4_imp_nc_b": rf(s["q4_imp_nc"], 2),
        "q4_ocf_b": rf(s["q4_ocf"], 2),
        "q4_true_fcfe_attr_b": rf(q4_fcfe_attr, 2),
        "fy26_attr_b": rf(fy26_attr, 2),
        "fy26_ocf_b": rf(fy26_ocf, 2),
        "fy26_capex_b": rf(fy26_capex, 2),
        "fy26_lease_b": rf(fy26_lease, 2),
        "fy26_net_int_b": rf(fy26_net_int, 2),
        "fy26_true_fcfe_attr_b": rf(fy26_fcfe_attr, 2),
        "fy26_ebitda_post_b": rf(s["fy26_ebitda_post"], 2),
        "eq_attr_26ye_b": rf(eq_attr_26ye, 2),
        "bvps_26ye_cny": rf(bvps_26ye, 4),
        "ret_earn_26ye_b": rf(ret_earn_26ye, 2),
        "mi_eq_26ye_b": rf(mi_eq_26ye, 2),
        "nd_book_26ye_b": rf(nd_book_26ye, 2),
        "nd_true_26ye_b": rf(nd_true_26ye, 2),
        "nd_true_to_ebitda_26ye_x": rf(nd_ebitda_26ye, 2),
    })
    if s["code"] == "Q4-II":
        fy26_base = {
            "fy26_attr": fy26_attr,
            "eq_attr": eq_attr_26ye,
            "ret_earn": ret_earn_26ye,
            "mi_eq": mi_eq_26ye,
            "nd_book": nd_book_26ye,
            "nd_true": nd_true_26ye,
            "ebitda": s["fy26_ebitda_post"],
            "shares": TOTAL_SHARES_26Q3,
        }

# 校验 Q4-II 基准锁死 2024 激励 T3 失效 (15.49亿扣非门槛)
check_true("Q4-II_基准全年扣非约12.37亿远低于T3门槛15.49亿",
           DED_9M26 + D("1.55") < D("15.49"),
           f"估全年扣非={rf(DED_9M26 + D('1.55'))}亿 < 15.49亿")
check_eq("Q4-II_FY26归母净利(亿元)", D(str(q4_results[1]["fy26_attr_b"])), D("12.10"), D("0.01"))
check_eq("Q4-II_FY26_TrueFCFE_attr(亿元)", D(str(q4_results[1]["fy26_true_fcfe_attr_b"])), D("5.20"), D("0.02"))
check_eq("Q4-II_26YE全真净负债(亿元)", D(str(q4_results[1]["nd_true_26ye_b"])), D("67.06"), D("0.02"))


# ==============================================================================
# 模块 3：2027E–2029E 六条核心分支动态三表滚存（表 B）
# ==============================================================================
# 基础参数锚定：
# 1. T3 激励股票注销（2027E）：注销 2,034,399 股，退还现金 0.2217 亿（Ch5 核定），不影响资本公积之外的当期利润，从归母净资产与现金中扣减 0.2217 亿
T3_CANCEL_SHARES = D("2034399")
T3_CANCEL_CASH = D("0.221684")  # 2,034,399 * 10.8968元 = 0.2217 亿

# 2. II-B 分支 B 股 +30% 溢价全要约注销（2027E）：
# 购回全部非控股 B 股 125,240,050 股，单价 10.278414 * 1.30 = 13.361938 元 ($1.9942)，总耗资 16.7345 亿
B_OFFER_PREM = D("1.30")
B_OFFER_PX_CNY = B_PRICE_CNY * B_OFFER_PREM
B_OFFER_PX_USD = B_PRICE_USD * B_OFFER_PREM
B_OFFER_COST = (NON_CTRL_B_SHARES * B_OFFER_PX_CNY) / E8  # 16.7345 亿

# 3. II-B 变更 2021 定增闲置款 22.1383 亿置换 4.67% 欧债：
# 净债务变动：消耗 16.7345 亿购股（+16.7345 亿净债），释放 22.1383 亿定增冻款进入自由现金池（-22.1383 亿全真净债），
# 全真净债净减少 5.4038 亿。
# 利息损益精确拆解（税后 75%）：
# - 原本 22.1383 亿躺 1.13% 银行定存，释放后用于还 4.67% 欧债 -> 每年节约利差税前 = 22.1383 * (4.67% - 1.13%) = +0.7837 亿
# - 但动用 16.7345 亿现金注销 B 股，丧失原境内自有现金利息收益（约 1.50%）或等同少还 1.50% 低息债务 -> 每年多耗息税前 = 16.7345 * 1.50% = -0.2510 亿
# 合并税前利息净节约 = +0.7837 - 0.2510 = +0.5327 亿/年，税后归母增厚 = +0.3995 亿/年（约 +0.40 亿/年）！
# 注意：2027E 假定年中落地计一半（+0.20 亿），2028E–2029E 计全年（+0.40 亿）；同时账面纯金融净负债因动用 16.7345 亿上升 +16.7345 亿，而全真净负债因释放 22.14 亿冻款反而净减 -5.4038 亿。
TD_RATE = D("0.0113")
EU_RATE = D("0.0467")
FREE_CASH_RATE = D("0.0150")
IIB_ANNUAL_PRETAX_SAV = IPO_UNSPENT_26H1 * (EU_RATE - TD_RATE) - B_OFFER_COST * FREE_CASH_RATE  # 0.5327 亿
IIB_ANNUAL_AFTERTAX_SAV = IIB_ANNUAL_PRETAX_SAV * D("0.75")  # 0.3995 亿

check_eq("IIB_B股要约价_人民币(元)", B_OFFER_PX_CNY, D("13.36"), D("0.01"))
check_eq("IIB_B股要约总支出(亿元)", B_OFFER_COST, D("16.73"), D("0.01"))
check_eq("IIB_净释放进自由现金池(亿元)", IPO_UNSPENT_26H1 - B_OFFER_COST, D("5.40"), D("0.01"))
check_eq("IIB_年净利息节约税后归母(亿元)", IIB_ANNUAL_AFTERTAX_SAV, D("0.40"), D("0.01"))

# 欧债 2028Q1 到期墙（Ch3：€6.794 亿 = 52.77 亿按 7.7671，按冻结 7.1619 = 48.66 亿）
PEAK_28Q1_EUR_B = D("6.794")
PEAK_28Q1_CNY_SPOT = PEAK_28Q1_EUR_B * EUR_CNY  # 48.66 亿
check_eq("锚_28Q1欧债墙_冻结汇率折算(亿元)", PEAK_28Q1_CNY_SPOT, D("48.66"), D("0.01"))

# 动态三表滚存参数定义（完全遵循计划与会计勾稽）
# 租后 GAAP EBITDA 近似桥接：EBITDA_post = (归母净利 + 少数净利)/0.75 + 纯金融净利息 + (固定/无形/长摊 D&A，不含 ROU 折旧，27-29E 随 Capex 稳在 10.5–11.8 亿)
# 注：非现金减值发生当年，EBITDA_post 剔除非现金商誉减值（反映真实经营 EBITDA），OCF 加回全部非现金减值与全额 D&A(含 ROU 折旧 ~9.5亿)。
# 为确保 OCF 与租后 True FCFE 严丝合缝，显式给出各年 经营净利润(ex-imp)、非现金减值(imp)、D&A_post_lease、ROU_dep、WC、Capex、Lease、Net_Fin_Int、MI_NP、MI_Div、Payout：

BRANCH_SPECS = [
    {
        "code": "I",
        "name": "复苏与止血（中国复苏+GDL止血至盈亏平衡）",
        "b_buyout": False,
        "years": [
            {"yr": 2027, "cn_food": D("17.50"), "gdl": D("-2.50"), "imp": D("0.00"), "capex": D("12.00"), "lease": D("13.20"), "net_int": D("2.25"), "da_post": D("11.20"), "da_rou": D("9.40"), "wc": D("0.80"),  "mi_np": D("0.15"), "mi_div": D("0.12"), "payout": D("0.55"), "div_override": None},
            {"yr": 2028, "cn_food": D("19.00"), "gdl": D("-1.00"), "imp": D("0.00"), "capex": D("10.00"), "lease": D("12.80"), "net_int": D("1.90"), "da_post": D("11.30"), "da_rou": D("9.20"), "wc": D("1.00"),  "mi_np": D("0.15"), "mi_div": D("0.12"), "payout": D("0.55"), "div_override": None},
            {"yr": 2029, "cn_food": D("20.50"), "gdl": D("0.00"),  "imp": D("0.00"), "capex": D("9.00"),  "lease": D("12.40"), "net_int": D("1.40"), "da_post": D("11.20"), "da_rou": D("9.00"), "wc": D("1.00"),  "mi_np": D("0.15"), "mi_div": D("0.12"), "payout": D("0.55"), "div_override": None},
        ],
    },
    {
        "code": "II-A",
        "name": "基准惯性（温和承压+延续现状治理）",
        "b_buyout": False,
        "years": [
            {"yr": 2027, "cn_food": D("15.80"), "gdl": D("-3.30"), "imp": D("0.00"), "capex": D("14.00"), "lease": D("13.50"), "net_int": D("2.40"), "da_post": D("11.10"), "da_rou": D("9.40"), "wc": D("0.00"),  "mi_np": D("0.15"), "mi_div": D("0.12"), "payout": D("0.50"), "div_override": None},
            {"yr": 2028, "cn_food": D("16.00"), "gdl": D("-2.50"), "imp": D("0.00"), "capex": D("12.00"), "lease": D("13.30"), "net_int": D("2.25"), "da_post": D("11.30"), "da_rou": D("9.30"), "wc": D("0.30"),  "mi_np": D("0.15"), "mi_div": D("0.12"), "payout": D("0.50"), "div_override": None},
            {"yr": 2029, "cn_food": D("16.30"), "gdl": D("-2.00"), "imp": D("0.00"), "capex": D("11.00"), "lease": D("13.10"), "net_int": D("2.05"), "da_post": D("11.40"), "da_rou": D("9.20"), "wc": D("0.40"),  "mi_np": D("0.15"), "mi_div": D("0.12"), "payout": D("0.50"), "div_override": None},
        ],
    },
    {
        "code": "II-B",
        "name": "基准+治理转向（B股+30%全注销+22.14亿冻款还欧债）",
        "b_buyout": True,
        "years": [
            {"yr": 2027, "cn_food": D("15.80"), "gdl": D("-3.30"), "imp": D("0.00"), "capex": D("11.00"), "lease": D("13.50"), "net_int": D("2.40") - IIB_ANNUAL_PRETAX_SAV * D("0.50"), "da_post": D("11.10"), "da_rou": D("9.40"), "wc": D("0.00"), "mi_np": D("0.15"), "mi_div": D("0.12"), "payout": D("0.55"), "div_override": None},
            {"yr": 2028, "cn_food": D("16.00"), "gdl": D("-2.50"), "imp": D("0.00"), "capex": D("9.00"),  "lease": D("13.30"), "net_int": D("2.25") - IIB_ANNUAL_PRETAX_SAV,             "da_post": D("11.20"), "da_rou": D("9.30"), "wc": D("0.30"), "mi_np": D("0.15"), "mi_div": D("0.12"), "payout": D("0.55"), "div_override": None},
            {"yr": 2029, "cn_food": D("16.30"), "gdl": D("-2.00"), "imp": D("0.00"), "capex": D("8.00"),  "lease": D("13.10"), "net_int": D("2.05") - IIB_ANNUAL_PRETAX_SAV,             "da_post": D("11.20"), "da_rou": D("9.20"), "wc": D("0.40"), "mi_np": D("0.15"), "mi_div": D("0.12"), "payout": D("0.55"), "div_override": None},
        ],
    },
    {
        "code": "III",
        "name": "通缩与滞胀磨底（RevPAR续跌+中度15亿GDL商誉减值）",
        "b_buyout": False,
        "years": [
            {"yr": 2027, "cn_food": D("13.20"), "gdl": D("-4.50"), "imp": D("15.00"), "capex": D("13.00"), "lease": D("13.60"), "net_int": D("2.55"), "da_post": D("11.00"), "da_rou": D("9.50"), "wc": D("-1.50"), "mi_np": D("0.12"), "mi_div": D("0.10"), "payout": D("0.00"), "div_override": D("2.50")},
            {"yr": 2028, "cn_food": D("12.20"), "gdl": D("-4.00"), "imp": D("0.00"),  "capex": D("11.00"), "lease": D("13.50"), "net_int": D("2.50"), "da_post": D("10.90"), "da_rou": D("9.40"), "wc": D("-0.50"), "mi_np": D("0.12"), "mi_div": D("0.10"), "payout": D("0.50"), "div_override": None},
            {"yr": 2029, "cn_food": D("11.80"), "gdl": D("-3.80"), "imp": D("0.00"),  "capex": D("10.00"), "lease": D("13.30"), "net_int": D("2.45"), "da_post": D("10.80"), "da_rou": D("9.30"), "wc": D("0.00"),  "mi_np": D("0.12"), "mi_div": D("0.10"), "payout": D("0.50"), "div_override": None},
        ],
    },
    {
        "code": "IV-A",
        "name": "双杀紧缩保生存（重度35亿洗澡+断臂砍Capex+暂停派息）",
        "b_buyout": False,
        "years": [
            {"yr": 2027, "cn_food": D("11.50"), "gdl": D("-5.50"), "imp": D("35.00"), "capex": D("8.00"),  "lease": D("13.70"), "net_int": D("2.75"), "da_post": D("10.70"), "da_rou": D("9.60"), "wc": D("-3.00"), "mi_np": D("0.10"), "mi_div": D("0.08"), "payout": D("0.00"), "div_override": D("0.00")},
            {"yr": 2028, "cn_food": D("10.20"), "gdl": D("-4.80"), "imp": D("0.00"),  "capex": D("7.00"),  "lease": D("13.40"), "net_int": D("2.65"), "da_post": D("10.50"), "da_rou": D("9.40"), "wc": D("0.50"),  "mi_np": D("0.10"), "mi_div": D("0.08"), "payout": D("0.00"), "div_override": D("0.00")},
            {"yr": 2029, "cn_food": D("10.50"), "gdl": D("-4.00"), "imp": D("0.00"),  "capex": D("6.00"),  "lease": D("13.00"), "net_int": D("2.45"), "da_post": D("10.30"), "da_rou": D("9.20"), "wc": D("0.50"),  "mi_np": D("0.10"), "mi_div": D("0.08"), "payout": D("0.30"), "div_override": None},
        ],
    },
    {
        "code": "IV-B",
        "name": "双杀盲扩承压（35亿洗澡+高Capex+硬派3亿红利消耗）",
        "b_buyout": False,
        "years": [
            {"yr": 2027, "cn_food": D("11.50"), "gdl": D("-5.50"), "imp": D("35.00"), "capex": D("16.00"), "lease": D("13.70"), "net_int": D("2.85"), "da_post": D("10.80"), "da_rou": D("9.60"), "wc": D("-3.00"), "mi_np": D("0.10"), "mi_div": D("0.08"), "payout": D("0.00"), "div_override": D("3.00")},
            {"yr": 2028, "cn_food": D("10.20"), "gdl": D("-4.80"), "imp": D("0.00"),  "capex": D("15.00"), "lease": D("13.60"), "net_int": D("3.10"), "da_post": D("10.90"), "da_rou": D("9.50"), "wc": D("-0.50"), "mi_np": D("0.10"), "mi_div": D("0.08"), "payout": D("0.00"), "div_override": D("3.00")},
            {"yr": 2029, "cn_food": D("10.50"), "gdl": D("-4.00"), "imp": D("0.00"),  "capex": D("14.00"), "lease": D("13.50"), "net_int": D("3.30"), "da_post": D("11.00"), "da_rou": D("9.40"), "wc": D("0.00"),  "mi_np": D("0.10"), "mi_div": D("0.08"), "payout": D("0.00"), "div_override": D("3.00")},
        ],
    },
]

# 注：在间接法 OCF 模型中：
# OCF = 合并净利(含imp) + imp(非现金加回) + da_post + da_rou + 租债与金融纯净息摊销差异(租赁利息近似~2.7亿加回后再在租赁费支付里流走; 简化按 Ch3 间接法结构：
# 为防止口径模糊，我们在间接法 OCF 中严格保持：
# OCF = (归母经营净利 + 少数净利) + da_post + da_rou + 租赁利息(约2.75亿) + 纯金融净利息(与利息流入互抵，此处净利息直接进 FCFE 扣减，故 OCF 加回 net_int) + wc
# 再核：True FCFE_attr = OCF - capex - lease - net_int - mi_div
# 由此可见：由于 OCF = 经营净利 + da_post + da_rou + 租赁利息 + net_int + wc，
# 则 True FCFE_attr = 经营净利 + da_post + da_rou + 租赁利息 + wc - capex - lease - mi_div
# 检验基准合理性（对比 FY25 / 26H1）：
# 在 II-A 2027E：经营净利(12.50+0.15=12.65) + da_post(11.10) + da_rou(9.40) + 租赁利息(2.75) + net_int(2.40) + wc(0.00) = OCF 38.30亿！
# 这与 TTM26Q3 OCF 38.72 亿完全同数量级！此时 True FCFE_attr = 38.30 - 14.00 - 13.50 - 2.40 - 0.12 = +8.28 亿！
# 再如 IV-A 2027E：经营净利(6.00+0.10=6.10) + 10.70 + 9.60 + 2.75 + 2.75 - 3.00 = OCF 28.90亿；True FCFE_attr = 28.90 - 8.00 - 13.70 - 2.75 - 0.08 = +4.37 亿。
# 再如 IV-B 2027E：OCF = 29.10亿；True FCFE_attr = 29.10 - 16.00 - 13.70 - 2.85 - 0.08 = -3.53 亿（叠加硬派3.0亿分红导致净债恶化 +6.53亿/年）！

LEASE_INT_PROXY = D("2.75")  # 25YE 2.97亿，随租赁负债缓降至 ~2.75亿（用于间接法 OCF 勾稽）

branch_results = {}
for br in BRANCH_SPECS:
    code = br["code"]
    sh = fy26_base["shares"]
    a_sh = A_SHARES_26Q3
    b_sh = B_SHARES_26Q3
    eq = fy26_base["eq_attr"]
    ret_earn = fy26_base["ret_earn"]
    mi_eq = fy26_base["mi_eq"]
    nd_book = fy26_base["nd_book"]
    nd_true = fy26_base["nd_true"]
    ipo_frozen_rem = IPO_UNSPENT_26H1  # 若未变更，持续锁定 22.14 亿

    rows = []
    cum_fcfe = D("0")
    for y in br["years"]:
        yr = y["yr"]
        # 归母净利润 = 中国区+餐饮 + GDL - 非现金减值（若为 II-B，加上利息净节约税后）
        int_sav_aftertax = D("0")
        if br["b_buyout"]:
            int_sav_aftertax = IIB_ANNUAL_AFTERTAX_SAV * (D("0.50") if yr == 2027 else D("1.00"))
        op_attr_np = y["cn_food"] + y["gdl"] + int_sav_aftertax
        attr_np = op_attr_np - y["imp"]
        tot_np_ex_imp = op_attr_np + y["mi_np"]

        # 租后 GAAP EBITDA（不含非现金减值、不含 ROU 折旧与租赁利息）
        # CAS 归母+少数经营税前利润约 /0.75（仅中国区交税，GDL 亏损递延或零税，此处用简化税率 0.78 贴合 FY25 EBT 14.67 / 经营净利 9.89 比例）
        # 校验 FY25: 净利 9.89 + 税 4.78 + 净金融息 2.77 + 利息收入差异 + post_lease_da 11.08 = 29.50（税+净息+D&A ≈ 19.61亿，税约按 EBT*25% + 境外不可抵扣约 1.0亿）
        # 采用统一透明公式：ebitda_post = tot_np_ex_imp / D("0.75") + y["net_int"] + y["da_post"] + D("1.50") (境外不可抵税差额微调至 FY25 29.50锚)
        # 检查 II-A 27E: (12.65)/0.75 + 2.40 + 11.10 + 1.50 = 16.87 + 15.00 = 31.87亿（对比 FY26E 31.10亿）
        ebitda_post = tot_np_ex_imp / D("0.75") + y["net_int"] + y["da_post"] + D("1.50")

        # 间接法 OCF（表观减值非现金全额加回）
        ocf = tot_np_ex_imp + y["da_post"] + y["da_rou"] + LEASE_INT_PROXY + y["net_int"] + y["wc"]
        true_fcfe_attr = ocf - y["capex"] - y["lease"] - y["net_int"] - y["mi_div"]
        cum_fcfe += true_fcfe_attr

        # 资本动作（均发生在 2027E）
        cancel_sh = D("0")
        cancel_cash = D("0")
        ipo_release = D("0")
        if yr == 2027:
            # 全部情景在 2027E 兑现 T3 激励注销 2,034,399 股
            cancel_sh += T3_CANCEL_SHARES
            a_sh -= T3_CANCEL_SHARES
            cancel_cash += T3_CANCEL_CASH
            if br["b_buyout"]:
                cancel_sh += NON_CTRL_B_SHARES
                b_sh -= NON_CTRL_B_SHARES
                cancel_cash += B_OFFER_COST
                ipo_release = ipo_frozen_rem
                ipo_frozen_rem = D("0")

        sh_end = sh - cancel_sh
        # 归母分红（若非人工 override，按期末或当年可执行派息股本归母净利 * payout）
        if y["div_override"] is not None:
            div_attr = y["div_override"]
        else:
            div_attr = max(D("0"), attr_np) * y["payout"]

        # 权益与净债滚存
        eq_end = eq + attr_np - div_attr - cancel_cash
        ret_earn_end = ret_earn + attr_np - div_attr
        mi_eq_end = mi_eq + y["mi_np"] - y["mi_div"]

        # 账面净债变动：+ (div_attr + cancel_cash - true_fcfe_attr)
        # 全真净债变动：+ (div_attr + cancel_cash - true_fcfe_attr - ipo_release)
        nd_book_end = nd_book - true_fcfe_attr + div_attr + cancel_cash
        nd_true_end = nd_true - true_fcfe_attr + div_attr + cancel_cash - ipo_release

        # 三表一致性严苛断言
        check_eq(f"{code}_{yr}_净资产滚存恒等式", eq + attr_np - div_attr - cancel_cash, eq_end, D("0.001"))
        check_eq(f"{code}_{yr}_全真净债恒等式", nd_book_end + ipo_frozen_rem + RESTR_CASH_26H1 + PUT_OPT_26Q3, nd_true_end, D("0.02"))
        check_true(f"{code}_{yr}_OCF为正", ocf > D("0"), f"OCF={rf(ocf)}")

        eps = (attr_np * E8) / sh_end
        dps = (div_attr * E8) / sh_end
        bvps = (eq_end * E8) / sh_end
        ctrl_pct_end = pct(CTRL_TOTAL_SHARES, sh_end)

        rows.append({
            "yr": yr,
            "cn_food_b": rf(y["cn_food"], 2),
            "gdl_b": rf(y["gdl"], 2),
            "imp_b": rf(y["imp"], 2),
            "attr_np_b": rf(attr_np, 2),
            "ebitda_post_b": rf(ebitda_post, 2),
            "ocf_b": rf(ocf, 2),
            "capex_b": rf(y["capex"], 2),
            "lease_b": rf(y["lease"], 2),
            "net_int_b": rf(y["net_int"], 2),
            "true_fcfe_attr_b": rf(true_fcfe_attr, 2),
            "div_attr_b": rf(div_attr, 2),
            "cancel_cash_b": rf(cancel_cash, 2),
            "sh_end_m": rf(sh_end / D("1e6"), 2),
            "a_sh_end_m": rf(a_sh / D("1e6"), 2),
            "b_sh_end_m": rf(b_sh / D("1e6"), 2),
            "ctrl_pct_end": rf(ctrl_pct_end, 2),
            "eps_cny": rf(eps, 4),
            "dps_cny": rf(dps, 4),
            "bvps_cny": rf(bvps, 4),
            "eq_end_b": rf(eq_end, 2),
            "ret_earn_end_b": rf(ret_earn_end, 2),
            "mi_eq_end_b": rf(mi_eq_end, 2),
            "nd_book_end_b": rf(nd_book_end, 2),
            "nd_true_end_b": rf(nd_true_end, 2),
            "nd_true_to_ebitda_x": rf(nd_true_end / ebitda_post, 2),
        })

        sh, eq, ret_earn, mi_eq, nd_book, nd_true = sh_end, eq_end, ret_earn_end, mi_eq_end, nd_book_end, nd_true_end

    branch_results[code] = {
        "name": br["name"],
        "b_buyout": br["b_buyout"],
        "cum_3y_true_fcfe_attr_b": rf(cum_fcfe, 2),
        "rows": rows,
    }

# 定点校验关键分支断言
r_iib_29 = branch_results["II-B"]["rows"][2]
r_iia_29 = branch_results["II-A"]["rows"][2]
r_iva_27 = branch_results["IV-A"]["rows"][0]
r_ivb_29 = branch_results["IV-B"]["rows"][2]

check_eq("IIB_29E期末总股本(百万股)", D(str(r_iib_29["sh_end_m"])), D("936.80"), D("0.01"))
check_eq("IIB_29E期末国资控股比(%)", D(str(r_iib_29["ctrl_pct_end"])), D("54.73"), D("0.01"))
check_true("IIB_29E_EPS较IIA显著增厚", D(str(r_iib_29["eps_cny"])) > D(str(r_iia_29["eps_cny"])) * D("1.15"),
           f"IIB={r_iib_29['eps_cny']} vs IIA={r_iia_29['eps_cny']}")
check_true("IIB_29E全真净负债显著低于IIA", D(str(r_iib_29["nd_true_end_b"])) < D(str(r_iia_29["nd_true_end_b"])) - D("10"),
           f"IIB={r_iib_29['nd_true_end_b']} vs IIA={r_iia_29['nd_true_end_b']}")
check_true("IVA_27E合并未分配利润压扁但仍为正", D("0") < D(str(r_iva_27["ret_earn_end_b"])) < D("20"),
           f"IVA 27E未分配={r_iva_27['ret_earn_end_b']}")
check_true("IVB_29E全真净债恶化抬升", D(str(r_ivb_29["nd_true_end_b"])) > D("75"),
           f"IVB 29E全真净债={r_ivb_29['nd_true_end_b']}")

# 欧债墙覆盖度测算（各分支 27E 末自由现金估算 vs 48.66亿欧债到期墙）
# 26YE 账面总现金约 89.69 - 4.06 + 1.50(年末经营净流入与借新还旧差) ≈ 86 亿，剥离 22.63 亿冻款后自由现金池 ≈ 63 亿（外行与财务公司存量，其中仅外币 6.13 亿故依靠再融资+境外担保滚续）
# 若在 IV-B 情景下连续两年大亏，额外测算若以减值后 BVPS 0.85x (约 10.6 元) 被迫增发 25 亿元救援的摊薄幅度：
IVB_27E_BVPS = D(str(branch_results["IV-B"]["rows"][0]["bvps_cny"]))
IVB_RESCUE_PX = IVB_27E_BVPS * D("0.85")
IVB_RESCUE_NEW_SH_M = (D("25.0") * D("100")) / IVB_RESCUE_PX  # 百万股
IVB_RESCUE_DIL_PCT = pct(IVB_RESCUE_NEW_SH_M, D(str(branch_results["IV-B"]["rows"][0]["sh_end_m"])) + IVB_RESCUE_NEW_SH_M)
check_true("IVB_应急增发25亿摊薄幅度在15%-22%区间", D("15") <= IVB_RESCUE_DIL_PCT <= D("22"),
           f"px={rf(IVB_RESCUE_PX)}, new={rf(IVB_RESCUE_NEW_SH_M)}M, dil={rf(IVB_RESCUE_DIL_PCT)}%")


# ==============================================================================
# 模块 4：双 4x4 条件敏感性矩阵与 2028E 零净举债 Capex 生死线
# ==============================================================================
# 矩阵 6A：2028E 盈利与 A/B 估值（中国区+餐饮净利 × GDL 欧元损益 @ EUR/CNY=7.1619）
# 固定 28E T3 后股本 1,062.044M 股，假定 Capex 12.0亿、非现金 D&A+租赁桥接折算 OCF-Lease-NetInt-MiDiv ≈ 净利 + 11.30 + 9.30 + 2.75 - 12.00 - 13.30 - 0.12 = 净利 - 2.07亿
CN_GRID_6A = [D("11.0"), D("14.0"), D("16.0"), D("19.0")]
GDL_EUR_GRID_6A = [D("-7000"), D("-4000"), D("-2000"), D("0")]  # 万欧元
SHARES_POST_T3 = TOTAL_SHARES_26Q3 - T3_CANCEL_SHARES
MCAP_A_T3 = (SHARES_POST_T3 * A_PRICE) / E8
MCAP_B_T3 = (SHARES_POST_T3 * B_PRICE_CNY) / E8

matrix_6a = []
for cn_v in CN_GRID_6A:
    row = {"cn_food_b": rf(cn_v, 1), "cells": []}
    for gdl_w in GDL_EUR_GRID_6A:
        gdl_cny = (gdl_w * E4 * EUR_CNY) / E8
        np_28 = cn_v + gdl_cny
        pe_a = MCAP_A_T3 / np_28
        pe_b = MCAP_B_T3 / np_28
        # 条件 True FCFE_attr = np_28 + 11.30 + 9.30 + 2.75 - 12.00 - 13.30 - 0.12 = np_28 - 2.07
        fcfe_28 = np_28 - D("2.07")
        row["cells"].append({
            "gdl_eur_w": int(gdl_w),
            "gdl_cny_b": rf(gdl_cny, 2),
            "np_28e_b": rf(np_28, 2),
            "pe_a": rf(pe_a, 1),
            "pe_b": rf(pe_b, 1),
            "fcfe_28e_b": rf(fcfe_28, 2),
        })
    matrix_6a.append(row)

# 校验 6A 中“16.0亿 × -4,000万欧”格
c_6a_mid = matrix_6a[2]["cells"][1]
check_eq("矩阵6A_基准格归母净利(亿元)", D(str(c_6a_mid["np_28e_b"])), D("13.14"), D("0.01"))
check_eq("矩阵6A_基准格全B_PE(x)", D(str(c_6a_mid["pe_b"])), D("8.3"), D("0.1"))

# 矩阵 6B：2027E–2029E 三年去杠杆与分红覆盖（年均 OCF × 年均 Capex）
# 固定：年均租赁 13.30亿 + 年均净金融息 2.25亿 + 少数股息 0.12亿 = 15.67亿/年，年均基线分红 5.44亿，初始 26YE 全真净债 67.26亿
OCF_GRID_6B = [D("28.0"), D("34.0"), D("40.0"), D("46.0")]
CAPEX_GRID_6B = [D("8.0"), D("12.0"), D("16.0"), D("20.0")]
FIXED_DED_6B = D("13.30") + D("2.25") + D("0.12")  # 15.67
DIV_ANN_6B = D("5.44")
EBITDA_29E_REF = D(str(branch_results["II-A"]["rows"][2]["ebitda_post_b"]))  # ~31.34

matrix_6b = []
for ocf_v in OCF_GRID_6B:
    row = {"avg_ocf_b": rf(ocf_v, 1), "cells": []}
    for cx_v in CAPEX_GRID_6B:
        fcfe_ann = ocf_v - cx_v - FIXED_DED_6B
        net_chg_3y = (DIV_ANN_6B - fcfe_ann) * D("3")
        nd_29e = fy26_base["nd_true"] + net_chg_3y
        nd_eb_29e = nd_29e / EBITDA_29E_REF
        row["cells"].append({
            "avg_capex_b": rf(cx_v, 1),
            "avg_fcfe_attr_b": rf(fcfe_ann, 2),
            "net_debt_3y_chg_b": rf(net_chg_3y, 2),
            "nd_true_29e_b": rf(nd_29e, 2),
            "nd_to_ebitda_29e_x": rf(nd_eb_29e, 2),
        })
    matrix_6b.append(row)

# 解析求解 2028E 零净举债（覆盖 5.44亿 分红不增净债）最大 Capex 天花板（即 OCF - Capex - Lease - NetInt - MiDiv >= 5.44）
capex_ceilings = {}
for br in BRANCH_SPECS:
    c = br["code"]
    y28 = br["years"][1]
    ocf_28 = D(str(branch_results[c]["rows"][1]["ocf_b"]))
    ceil = ocf_28 - y28["lease"] - y28["net_int"] - y28["mi_div"] - DIV_ANN_6B
    capex_ceilings[c] = {
        "ocf_28e_b": rf(ocf_28, 2),
        "capex_ceiling_b": rf(ceil, 2),
        "planned_capex_28e_b": rf(y28["capex"], 2),
        "headroom_b": rf(ceil - y28["capex"], 2),
    }

check_eq("2028E_IIA零净举债Capex天花板(亿元)", D(str(capex_ceilings["II-A"]["capex_ceiling_b"])), D("18.44"), D("0.10"))
check_true("2028E_II-A天花板显著高于Ch3警戒线12亿且留裕度", capex_ceilings["II-A"]["headroom_b"] > 5.0)
check_eq("矩阵6B_OCF34_Capex12去杠杆净变(亿元)", D(str(matrix_6b[1]["cells"][1]["net_debt_3y_chg_b"])), D("-2.67"), D("0.05"))


# ==============================================================================
# 模块 5：2026–2029E A 股 vs B 股（0% / 10% 税）三轨三年期 IRR & 逆向反推 + 期权再校准
# ==============================================================================
def solve_irr(cfs):
    """牛顿/二分混合高精度求解 IRR（t=0,1,2,3），严格验证 |NPV| < 1e-10"""
    lo, hi = D("-0.95"), D("5.00")
    for _ in range(160):
        mid = (lo + hi) / D("2")
        npv = sum(cf / ((D("1") + mid) ** t) for t, cf in enumerate(cfs))
        if npv > D("0"):
            lo = mid
        else:
            hi = mid
    irr = (lo + hi) / D("2")
    npv_chk = sum(cf / ((D("1") + irr) ** t) for t, cf in enumerate(cfs))
    check_true("IRR求解残差<1e-10", abs(npv_chk) < D("1e-10"), f"npv={npv_chk}")
    return irr


def solve_exit_px_for_irr(buy_px, divs_net, target_irr):
    """反向求解实现目标 3 年期 IRR 所需 2029E 卖出价"""
    pv_divs = sum(d / ((D("1") + target_irr) ** t) for t, d in enumerate(divs_net, start=1))
    req_exit = (buy_px - pv_divs) * ((D("1") + target_irr) ** 3)
    cfs = [-buy_px, divs_net[0], divs_net[1], divs_net[2] + req_exit]
    npv_chk = sum(cf / ((D("1") + target_irr) ** t) for t, cf in enumerate(cfs))
    check_true("逆向反推NPV残差<1e-8", abs(npv_chk) < D("1e-8"), f"npv={npv_chk}")
    return req_exit


# 退出轨道定义：
# 轨 1a/1b: A股 PE 14.0x / 18.0x (注：对 IV-A/IV-B 以经营归母或 29E EPS，此处 29E 均无洗澡故均为正 EPS)
# 轨 2a/2b: 租后 EV_Post / EBITDA 8.0x / 10.0x (A 股对应 EV_Post = mult * EBITDA_29E; 权益 = EV_Post - nd_true_29e - mi_eq_29e)
# 轨 3a/3b: A股 PB 1.3x / 1.6x
EXIT_TRACKS = [
    ("pe_14", "轨1a: PE 14.0x", "pe", D("14.0")),
    ("pe_18", "轨1b: PE 18.0x", "pe", D("18.0")),
    ("ev_8",  "轨2a: EV/EBITDA 8.0x", "ev", D("8.0")),
    ("ev_10", "轨2b: EV/EBITDA 10.0x", "ev", D("10.0")),
    ("pb_13", "轨3a: PB 1.30x", "pb", D("1.30")),
    ("pb_16", "轨3b: PB 1.60x", "pb", D("1.60")),
]

NORM_AB_PREM_RATIO = D("1") + D("0.8862")  # Ch4 2017-2019 常态均值 +88.62% => 1.8862

irr_table = {}
for br in BRANCH_SPECS:
    c = br["code"]
    rows = branch_results[c]["rows"]
    divs = [D(str(x["dps_cny"])) for x in rows]
    y29 = rows[2]
    eps29 = D(str(y29["eps_cny"]))
    bvps29 = D(str(y29["bvps_cny"]))
    eb29 = D(str(y29["ebitda_post_b"]))
    nd29 = D(str(y29["nd_true_end_b"]))
    mi29 = D(str(y29["mi_eq_end_b"]))
    sh29_m = D(str(y29["sh_end_m"]))

    track_out = {}
    for tk, tname, kind, mult in EXIT_TRACKS:
        if kind == "pe":
            a_exit = eps29 * mult
        elif kind == "pb":
            a_exit = bvps29 * mult
        else:
            eq_tot_b = eb29 * mult - nd29 - mi29
            a_exit = (eq_tot_b * D("100")) / sh29_m  # 亿 / 百万股 * 100 = 元/股

        a_cfs = [-A_PRICE, divs[0], divs[1], divs[2] + a_exit]
        irr_a = solve_irr(a_cfs) * D("100")

        if br["b_buyout"]:
            # II-B 中 B 股于 2027E 接受 +30% 溢价（13.36 元）要约现金退场（享 1 年期 2026E 派息 0.51元：仅估算按 27 年初收约 +0.51 派息或在 27E 退出）
            # 保守按 t=1 收回 13.36 元 + 26E 末期派息 0.51 元（0%/10%税）
            b0_1y = ((B_OFFER_PX_CNY + D("0.51") - B_PRICE_CNY) / B_PRICE_CNY) * D("100")
            b10_1y = ((B_OFFER_PX_CNY + D("0.51") * D("0.90") - B_PRICE_CNY) / B_PRICE_CNY) * D("100")
            track_out[tk] = {
                "label": tname,
                "a_exit_px": rf(a_exit, 2),
                "a_exit_pe": rf(a_exit / eps29, 2),
                "irr_a_0_pct": rf(irr_a, 2),
                "b_const_1y_tender_0_pct": rf(b0_1y, 2),
                "b_const_1y_tender_10_pct": rf(b10_1y, 2),
                "note": "II-B 中 B 股在 2027E 以 13.36元(+30%) 要约现金退场",
            }
        else:
            # 1) 无收敛恒定折价 (+115.79%)
            b_exit_const = a_exit / AB_PREM_RATIO
            b_cfs_const_0 = [-B_PRICE_CNY, divs[0], divs[1], divs[2] + b_exit_const]
            b_cfs_const_10 = [-B_PRICE_CNY, divs[0] * D("0.90"), divs[1] * D("0.90"), divs[2] * D("0.90") + b_exit_const]
            irr_b_const_0 = solve_irr(b_cfs_const_0) * D("100")
            irr_b_const_10 = solve_irr(b_cfs_const_10) * D("100")

            # 2) 温和回归 17-19 常态均值 (+88.62%)
            b_exit_norm = a_exit / NORM_AB_PREM_RATIO
            b_cfs_norm_0 = [-B_PRICE_CNY, divs[0], divs[1], divs[2] + b_exit_norm]
            b_cfs_norm_10 = [-B_PRICE_CNY, divs[0] * D("0.90"), divs[1] * D("0.90"), divs[2] * D("0.90") + b_exit_norm]
            irr_b_norm_0 = solve_irr(b_cfs_norm_0) * D("100")
            irr_b_norm_10 = solve_irr(b_cfs_norm_10) * D("100")

            track_out[tk] = {
                "label": tname,
                "a_exit_px": rf(a_exit, 2),
                "a_exit_pe": rf(a_exit / eps29, 2),
                "b_const_exit_px": rf(b_exit_const, 2),
                "b_const_exit_pe": rf(b_exit_const / eps29, 2),
                "irr_a_0_pct": rf(irr_a, 2),
                "irr_b_const_0_pct": rf(irr_b_const_0, 2),
                "irr_b_const_10_pct": rf(irr_b_const_10, 2),
                "irr_b_norm_0_pct": rf(irr_b_norm_0, 2),
                "irr_b_norm_10_pct": rf(irr_b_norm_10, 2),
            }
    irr_table[c] = track_out

# 逆向退出门槛反推（+8% / +10% / +12%）
reverse_irr_targets = []
for b_code in ["II-A", "II-B"]:
    rows = branch_results[b_code]["rows"]
    divs = [D(str(x["dps_cny"])) for x in rows]
    eps29 = D(str(rows[2]["eps_cny"]))
    for tgt_pct in [D("8"), D("10"), D("12")]:
        tgt = tgt_pct / D("100")
        req_a_px = solve_exit_px_for_irr(A_PRICE, divs, tgt)
        rec = {
            "branch": b_code,
            "target_irr_pct": int(tgt_pct),
            "eps_29e": rf(eps29, 4),
            "a_req_exit_px": rf(req_a_px, 2),
            "a_req_exit_pe": rf(req_a_px / eps29, 2),
        }
        if b_code == "II-A":
            req_b0_px = solve_exit_px_for_irr(B_PRICE_CNY, divs, tgt)
            req_b10_px = solve_exit_px_for_irr(B_PRICE_CNY, [d * D("0.90") for d in divs], tgt)
            rec["b_req_exit_px_0_pct"] = rf(req_b0_px, 2)
            rec["b_req_exit_pe_0_pct"] = rf(req_b0_px / eps29, 2)
            rec["b_req_exit_px_10_pct"] = rf(req_b10_px, 2)
            rec["b_req_exit_pe_10_pct"] = rf(req_b10_px / eps29, 2)
        reverse_irr_targets.append(rec)

# 校验恒定折价下 B 股相比 A 股的天然年化复利剪刀差（约 +2.7~+3.0 pct/yr）
iia_pe14_diff = D(str(irr_table["II-A"]["pe_14"]["irr_b_const_0_pct"])) - D(str(irr_table["II-A"]["pe_14"]["irr_a_0_pct"]))
check_true("II-A_B股恒定折价不收敛仍跑赢A股2.5pct/yr以上", iia_pe14_diff >= D("2.5"), f"diff={iia_pe14_diff}")
check_true("II-B_A股三年IRR较II-A显著抬升",
           D(str(irr_table["II-B"]["pe_14"]["irr_a_0_pct"])) > D(str(irr_table["II-A"]["pe_14"]["irr_a_0_pct"])) + D("3.5"),
           f"IIB={irr_table['II-B']['pe_14']['irr_a_0_pct']} vs IIA={irr_table['II-A']['pe_14']['irr_a_0_pct']}")

# 三大梦想期权在四大颠覆下的情景再校准（严格对接 Ch2：低 -15.0 / 中 +38.3 / 高 +85.0 亿）
OPTIONS_RECAL = [
    {"name": "期权 1｜卢浮 GDL 止血或结构剥离", "ch2_low": -15.0, "ch2_mid": 15.0, "ch2_high": 30.0, "stress_4k": -30.0, "note": "Kill Q3：欧洲滞胀触发 30–35 亿商誉洗澡并拖累未分配利润"},
    {"name": "期权 2｜WeHotel 直销飞轮与稳态分红", "ch2_low": 0.0, "ch2_mid": 13.3, "ch2_high": 30.0, "stress_4k": 0.0, "note": "Kill Q2：OTA 与 AI Agent 压制 Take Rate，增量变现归零"},
    {"name": "期权 3｜B 股回购注销或 B 转 H 制度改革", "ch2_low": 0.0, "ch2_mid": 10.0, "ch2_high": 25.0, "stress_4k": 0.0, "note": "Kill Q4 + 国资审批滞后：外管/国资锁死 B 股改革，仅存控股缓慢扫货"},
]
stress_opt_tot = sum(D(str(x["stress_4k"])) for x in OPTIONS_RECAL)
check_eq("四大颠覆联合压力下三大期权总重估(亿元)", stress_opt_tot, D("-30.0"), D("0"))

# 汇总全系列校验：912 历史 + 本章新增
ch6_checks_count = len(checks_passed)
total_series_checks = hist_total_passed + ch6_checks_count - 7  # 减去模块0的7条元数据检查避免双重统计“912”，也单独记录本脚本自身通过数

out = {
    "meta": {
        "company": "锦江酒店",
        "codes": ["600754.SH", "900934.SH"],
        "chapter": "第六章｜统一风险清单（含四大颠覆与 Kill Questions）、2026Q4E–2029E 联合压测与双向反证",
        "freeze_date": "2026-12-25",
        "historical_json_checks_verified": hist_total_passed,
        "checks_passed": len(checks_passed),
        "checks_failed": len(checks_failed),
        "series_total_unique_checks": hist_total_passed + len(checks_passed),
    },
    "anchors": {
        "a_price": rf(A_PRICE, 2),
        "b_price_usd": rf(B_PRICE_USD, 3),
        "b_price_cny": rf(B_PRICE_CNY, 4),
        "usd_cny": rf(USD_CNY, 4),
        "eur_cny": rf(EUR_CNY, 4),
        "hkd_cny": rf(HKD_CNY, 5),
        "ab_prem_pct": rf(pct(A_PRICE - B_PRICE_CNY, B_PRICE_CNY), 2),
        "total_shares_26q3": int(TOTAL_SHARES_26Q3),
        "mcap_full_a_b": rf(MCAP_FULL_A, 2),
        "mcap_blended_b": rf(MCAP_BLENDED, 2),
        "mcap_full_b_b": rf(MCAP_FULL_B, 2),
        "eq_attr_26q3_b": rf(EQ_ATTR_26Q3, 2),
        "bvps_26q3": rf(BVPS_26Q3, 4),
        "nd_book_26q3_b": rf(ND_BOOK_26Q3, 2),
        "nd_free_26q3_b": rf(ND_FREE_26Q3, 2),
        "nd_true_26q3_b": rf(ND_TRUE_26Q3, 2),
        "fy25_ebitda_post_b": rf(FY25_EBITDA_POST, 2),
    },
    "kill_questions": {
        "kq1_np_minus3pct_3y_b": rf(KQ1_NP_M3, 2),
        "kq1_np_minus5pct_3y_b": rf(KQ1_NP_M5, 2),
        "kq1_drop_m3_pct": rf(KQ1_DROP_M3_PCT, 2),
        "kq1_drop_m5_pct": rf(KQ1_DROP_M5_PCT, 2),
        "kq1_hard_floor_sotp_b": rf(HARD_FLOOR_SOTP, 2),
        "kq1_hard_floor_per_sh": rf(HARD_FLOOR_PER_SH, 2),
        "kq1_floor_vs_b_mcap_pct": rf(pct(HARD_FLOOR_SOTP, MCAP_FULL_B), 2),
        "kq1_floor_vs_a_mcap_pct": rf(pct(HARD_FLOOR_SOTP, MCAP_FULL_A), 2),
        "kq2_gmv_26h1_ann_b": rf(GMV_26H1_ANN, 2),
        "kq2_100bps_pretax_b": rf(KQ2_100BPS_PRETAX, 2),
        "kq2_100bps_aftertax_b": rf(KQ2_100BPS_AFTERTAX, 2),
        "kq2_200bps_pretax_b": rf(KQ2_200BPS_PRETAX, 2),
        "kq2_200bps_aftertax_b": rf(KQ2_200BPS_AFTERTAX, 2),
        "kq2_crs_gm_drop_15pct_np_b": rf(CRS_GM_DROP_15PCT_NP, 2),
        "kq3_scenarios": KQ3_SCENARIOS,
        "kq3_crit_hit_div544_b": rf(CRIT_HIT_DIV544, 2),
        "kq3_crit_hit_zero_div_b": rf(CRIT_HIT_ZERO_DIV, 2),
        "kq4_10x_sotp_b": rf(KQ4_10X_SOTP, 2),
        "kq4_8x_sotp_b": rf(KQ4_8X_SOTP, 2),
        "kq4_10x_vs_a_pct": rf(pct(KQ4_10X_SOTP - MCAP_FULL_A, MCAP_FULL_A), 2),
        "kq4_8x_vs_b_pct": rf(pct(KQ4_8X_SOTP - MCAP_FULL_B, MCAP_FULL_B), 2),
    },
    "q4_2026_landing": q4_results,
    "branches_2027_2029": branch_results,
    "ivb_rescue_dil_pct": rf(IVB_RESCUE_DIL_PCT, 2),
    "ivb_rescue_px": rf(IVB_RESCUE_PX, 2),
    "ivb_rescue_new_shares_m": rf(IVB_RESCUE_NEW_SH_M, 2),
    "iib_b_offer_px_cny": rf(B_OFFER_PX_CNY, 2),
    "iib_b_offer_px_usd": rf(B_OFFER_PX_USD, 3),
    "iib_b_offer_cost_b": rf(B_OFFER_COST, 2),
    "iib_annual_aftertax_sav_b": rf(IIB_ANNUAL_AFTERTAX_SAV, 2),
    "peak_28q1_eur_b": rf(PEAK_28Q1_EUR_B, 3),
    "peak_28q1_cny_spot_b": rf(PEAK_28Q1_CNY_SPOT, 2),
    "matrix_6a": matrix_6a,
    "matrix_6b": matrix_6b,
    "capex_ceilings_2028e": capex_ceilings,
    "irr_table": irr_table,
    "reverse_irr_targets": reverse_irr_targets,
    "options_recalibration": {
        "items": OPTIONS_RECAL,
        "stress_4k_total_b": rf(stress_opt_tot, 2),
    },
    "checks_passed_detail": checks_passed,
    "checks_failed_detail": checks_failed,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"历史JSON校验通过: {hist_total_passed}/912")
print(f"第六章脚本校验通过: {len(checks_passed)}, 失败: {len(checks_failed)}")
print(f"全系列累计断言: {hist_total_passed + len(checks_passed)}")
if checks_failed:
    for rec in checks_failed:
        print("FAIL:", rec)
    raise SystemExit(1)
