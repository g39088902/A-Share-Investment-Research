#!/usr/bin/env python3
"""
招商公路（001965.SZ）立项 28 位 Decimal 零残差复算与校验脚本
基准日：2026-12-22（A/H 全日收盘后）
输出：招商公路_立项复算_20261222.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")


def yi(yuan_str):
    return D(yuan_str) / E8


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
# 1. 行情、汇率与股本锚（2026-12-22 全日收盘）
# ============================================================
trade_date = "2026-12-22"
price_close = D("10.66")
prev_close = D("10.63")
high_52w = D("11.19")   # 2026-12-15
low_52w = D("8.66")     # 2026-04-13
shares_total = D("6795094992")  # 2025-10-30注销回购25,242,402股后总股本（2026Q3核实）
shares_before_cancel = D("6820337394")
shares_cancelled = D("25242402")
check_eq("股本注销勾稽", shares_before_cancel - shares_cancelled, shares_total, D("0"))

mv_yuan = price_close * shares_total
mv_yi = mv_yuan / E8  # 724.3571 亿
check_eq("总市值勾稽(亿元)", mv_yi, D("724.3571261472"), D("0.0001"))

rebound_from_low = (price_close / low_52w - D("1")) * D("100")
drawdown_from_high = (price_close / high_52w - D("1")) * D("100")

# CFETS 2026-12-22 9:15 汇率中间价
fx = {
    "USD/CNY": D("6.7060"),
    "HKD/CNY": D("0.85631"),
    "EUR/CNY": D("7.1751"),
    "100JPY/CNY": D("4.1464"),
}

# ============================================================
# 2. 合并利润表（元 -> 精确保留 Decimal，输出亿元）
#    来源：2024AR(p.142), 2025AR(p.9,10,104-105), 2025H1(p.55-56),
#          2025Q3(p.2,8-9), 2026Q1(p.2,9-10), 2026H1(p.8,53-54), 2026Q3(p.2,8-9)
# ============================================================
is_raw = {
    "FY23": {
        "rev": D("9731355008.25"),
        "cost": D("6134765286.55"),
        "tax_sur": D("64865898.17"),
        "sell": D("97108786.97"),
        "admin": D("551527500.89"),
        "rd": D("188612412.75"),
        "fin_exp": D("1068097868.94"),
        "int_exp": D("1315146108.33"),
        "int_inc": D("259538025.82"),
        "inv_inc": D("5988223088.20"),
        "assoc_inc": D("4331500073.86"),
        "credit_imp": D("-47824170.45"),
        "asset_imp": D("-67469298.89"),
        "op_profit": D("7566909354.65"),
        "ebt": D("7604513487.18"),
        "income_tax": D("388380127.75"),
        "net_profit": D("7216133359.43"),
        "attrib": D("6766648808.34"),
        "minority": D("449484551.09"),
        "non_rec": D("1671649902.42"),
        "core_attrib": D("5094998905.92"),
        "eps_basic": D("1.0553"),
    },
    "FY24": {
        "rev": D("12711004049.53"),
        "cost": D("8378269809.08"),
        "tax_sur": D("79682379.42"),
        "sell": D("80437630.88"),
        "admin": D("672145625.47"),
        "rd": D("187022550.79"),
        "fin_exp": D("1719972397.54"),
        "int_exp": D("1840464426.97"),
        "int_inc": D("127341616.21"),
        "inv_inc": D("4998158538.55"),
        "assoc_inc": D("4374013214.53"),
        "credit_imp": D("-116892762.77"),
        "asset_imp": D("-191273646.11"),
        "op_profit": D("6382297996.46"),
        "ebt": D("6418196812.34"),
        "income_tax": D("482056401.49"),
        "net_profit": D("5936140410.85"),
        "attrib": D("5322235002.26"),
        "minority": D("613905408.59"),
        "non_rec": D("464730708.63"),
        "core_attrib": D("4857504293.63"),
        "perp_int": D("155850000.00"),
        "eps_basic": D("0.7681"),
    },
    "FY25": {
        "rev": D("13360481923.55"),
        "cost": D("9375361473.67"),
        "tax_sur": D("94174018.55"),
        "sell": D("90025099.50"),
        "admin": D("740369693.02"),
        "rd": D("174944548.78"),
        "fin_exp": D("1459611131.01"),
        "int_exp": D("1546063269.82"),
        "int_inc": D("108493432.67"),
        "inv_inc": D("4453369026.77"),
        "assoc_inc": D("4402053454.30"),
        "credit_imp": D("-129086914.55"),
        "asset_imp": D("-243950051.27"),
        "op_profit": D("5560740871.32"),
        "ebt": D("5640193566.67"),
        "income_tax": D("533421764.06"),
        "net_profit": D("5106771802.61"),
        "attrib": D("4610171908.56"),
        "minority": D("496599894.05"),
        "non_rec": D("83490288.21"),
        "core_attrib": D("4526681620.35"),
        "perp_int": D("147476986.29"),
        "eps_basic": D("0.6557"),
    },
    "25H1": {
        "rev": D("5663192874.31"),
        "cost": D("3737462362.03"),
        "fin_exp": D("744864517.06"),
        "int_exp": D("796708362.51"),
        "int_inc": D("57427992.64"),
        "inv_inc": D("2352919075.04"),
        "assoc_inc": D("2327540481.61"),
        "credit_imp": D("10943628.95"),
        "asset_imp": D("962311.33"),
        "op_profit": D("3092935997.29"),
        "ebt": D("3125747826.68"),
        "income_tax": D("280347425.77"),
        "net_profit": D("2845400400.91"),
        "attrib": D("2503519083.18"),
        "minority": D("341881317.73"),
        "core_attrib": D("2486904843.93"),
        "non_rec": D("16614239.25"),
        "eps_basic": D("0.3684"),
    },
    "9M25": {
        "rev": D("8703208429.26"),
        "cost": D("5727296802.91"),
        "fin_exp": D("1097189034.09"),
        "int_exp": D("1178687036.81"),
        "int_inc": D("82654585.38"),
        "inv_inc": D("3578598486.25"),
        "assoc_inc": D("3553240639.46"),
        "credit_imp": D("-8411815.26"),
        "asset_imp": D("6903848.64"),
        "op_profit": D("4764646389.58"),
        "ebt": D("4853875783.87"),
        "income_tax": D("430743055.13"),
        "net_profit": D("4423132728.74"),
        "attrib": D("4012365445.14"),
        "minority": D("410767283.60"),
        "core_attrib": D("3944429413.22"),
        "non_rec": D("67936031.92"),
        "eps_basic": D("0.5723"),
    },
    "26Q1": {
        "rev": D("3556530103.95"),
        "cost": D("2636525828.17"),
        "fin_exp": D("337791544.35"),
        "int_exp": D("349889121.89"),
        "int_inc": D("22647560.41"),
        "inv_inc": D("1247737265.09"),
        "assoc_inc": D("1247737265.09"),
        "credit_imp": D("24831119.17"),
        "asset_imp": D("-11641932.40"),
        "op_profit": D("1613874746.10"),
        "ebt": D("1621840936.74"),
        "income_tax": D("124954530.08"),
        "net_profit": D("1496886406.66"),
        "attrib": D("1348715888.89"),
        "minority": D("148170517.77"),
        "core_attrib": D("1346528427.99"),
        "non_rec": D("2187460.90"),
        "eps_basic": D("0.1945"),
    },
    "26H1": {
        "rev": D("7184560900.94"),
        "cost": D("5405963557.92"),
        "fin_exp": D("669689719.05"),
        "int_exp": D("693605057.24"),
        "int_inc": D("51072635.25"),
        "inv_inc": D("2485697553.64"),
        "assoc_inc": D("2457009884.35"),
        "credit_imp": D("11801838.78"),
        "asset_imp": D("-2616252.52"),
        "op_profit": D("3147984544.43"),
        "ebt": D("3170217035.52"),
        "income_tax": D("265459929.72"),
        "net_profit": D("2904757105.80"),
        "attrib": D("2604997833.79"),
        "minority": D("299759272.01"),  # check net_profit - attrib
        "core_attrib": D("2585576977.68"),
        "non_rec": D("19420856.11"),
        "eps_basic": D("0.3752"),
    },
    "9M26": {
        "rev": D("10946947648.50"),
        "cost": D("8256897057.93"),
        "fin_exp": D("980309049.63"),
        "int_exp": D("1028194902.07"),
        "int_inc": D("77861255.57"),
        "inv_inc": D("3749254891.46"),
        "assoc_inc": D("3721051191.51"),
        "credit_imp": D("47633145.78"),
        "asset_imp": D("4782208.60"),
        "op_profit": D("4821420679.44"),
        "ebt": D("4856104722.87"),
        "income_tax": D("384800432.73"),
        "net_profit": D("4471304290.14"),
        "attrib": D("4013457949.72"),
        "minority": D("457846340.42"),
        "core_attrib": D("3994384154.55"),
        "non_rec": D("19073795.17"),
        "eps_basic": D("0.5765"),
    },
}

# Check basic IS identities
for p in ("FY23", "FY24", "FY25", "25H1", "9M25", "26Q1", "26H1", "9M26"):
    x = is_raw[p]
    check_eq(f"{p} 利润总额-所得税=净利润", x["ebt"] - x["income_tax"], x["net_profit"], D("0.01"))
    check_eq(f"{p} 归母+少数=净利润", x["attrib"] + x["minority"], x["net_profit"], D("0.01"))
    check_eq(f"{p} 扣非+非经=归母", x["core_attrib"] + x["non_rec"], x["attrib"], D("0.05"))

# Verify 25Q4 and 26Q2/26Q3 single-quarter bridges
q2_26_rev = is_raw["26H1"]["rev"] - is_raw["26Q1"]["rev"]
q2_26_attrib = is_raw["26H1"]["attrib"] - is_raw["26Q1"]["attrib"]
q2_26_core = is_raw["26H1"]["core_attrib"] - is_raw["26Q1"]["core_attrib"]
q2_26_assoc = is_raw["26H1"]["assoc_inc"] - is_raw["26Q1"]["assoc_inc"]

q3_26_rev = is_raw["9M26"]["rev"] - is_raw["26H1"]["rev"]
q3_26_attrib = is_raw["9M26"]["attrib"] - is_raw["26H1"]["attrib"]
q3_26_core = is_raw["9M26"]["core_attrib"] - is_raw["26H1"]["core_attrib"]
q3_26_nonrec = is_raw["9M26"]["non_rec"] - is_raw["26H1"]["non_rec"]
q3_26_assoc = is_raw["9M26"]["assoc_inc"] - is_raw["26H1"]["assoc_inc"]
q3_26_cost = is_raw["9M26"]["cost"] - is_raw["26H1"]["cost"]
q3_26_int = is_raw["9M26"]["int_exp"] - is_raw["26H1"]["int_exp"]
q3_26_min = is_raw["9M26"]["minority"] - is_raw["26H1"]["minority"]

check_eq("26Q3 单季营收校验", q3_26_rev, D("3762386747.56"), D("0.01"))
check_eq("26Q3 单季归母校验", q3_26_attrib, D("1408460115.93"), D("0.01"))
check_eq("26Q3 单季扣非校验", q3_26_core, D("1408807176.87"), D("0.01"))
check_eq("26Q3 单季非经校验", q3_26_nonrec, D("-347060.94"), D("0.01"))

q4_25_rev = is_raw["FY25"]["rev"] - is_raw["9M25"]["rev"]
q4_25_attrib = is_raw["FY25"]["attrib"] - is_raw["9M25"]["attrib"]
q4_25_core = is_raw["FY25"]["core_attrib"] - is_raw["9M25"]["core_attrib"]
q4_25_assoc = is_raw["FY25"]["assoc_inc"] - is_raw["9M25"]["assoc_inc"]
q4_25_credit = is_raw["FY25"]["credit_imp"] - is_raw["9M25"]["credit_imp"]
q4_25_asset = is_raw["FY25"]["asset_imp"] - is_raw["9M25"]["asset_imp"]

check_eq("25Q4 单季营收校验(25AR p.9)", q4_25_rev, D("4657273494.29"), D("0.01"))
check_eq("25Q4 单季归母校验(25AR p.9)", q4_25_attrib, D("597806463.42"), D("0.01"))
check_eq("25Q4 单季扣非校验(25AR p.9)", q4_25_core, D("582252207.13"), D("0.01"))

# TTM (26Q3) = FY25 - 9M25 + 9M26
ttm = {}
for k in ("rev", "cost", "fin_exp", "int_exp", "int_inc", "inv_inc", "assoc_inc", "credit_imp", "asset_imp", "op_profit", "ebt", "income_tax", "net_profit", "attrib", "minority", "core_attrib", "non_rec"):
    ttm[k] = is_raw["FY25"][k] - is_raw["9M25"][k] + is_raw["9M26"][k]

check_eq("TTM 归母+少数=净利润", ttm["attrib"] + ttm["minority"], ttm["net_profit"], D("0.01"))
check_eq("TTM 扣非+非经=归母", ttm["core_attrib"] + ttm["non_rec"], ttm["attrib"], D("0.05"))
check_eq("TTM 利润总额-税=净利", ttm["ebt"] - ttm["income_tax"], ttm["net_profit"], D("0.01"))

# 25Q4 减值占全年比重校验
check_true("25Q4信用减值占比>90%", abs(q4_25_credit) > abs(is_raw["FY25"]["credit_imp"]) * D("0.9"), f"q4={q4_25_credit}")
check_true("25Q4资产减值>全年(前三季转回)", abs(q4_25_asset) > abs(is_raw["FY25"]["asset_imp"]), f"q4={q4_25_asset}")

# ============================================================
# 3. 永续债利息与归母普通股净利润口径校准
# ============================================================
# FY24 实际扣除永续债利息（25AR p.111 权益变动表）: 155,850,000.00
# FY25 实际扣除永续债利息（25AR p.110 权益变动表 / 分配预案 p.2）: 147,476,986.29
# 26H1 公告 EPS 隐含扣除永续债利息: 2,604,997,833.79 - 0.3752 * 6,795,094,992 = 55,478,192.79 (对比 26H1 p.134 未分配"其他" 55,224,383.55!)
# 9M26 公告 EPS 隐含扣除永续债利息: 4,013,457,949.72 - 0.5765 * 6,795,094,992 = 96,085,686.83
# 26Q3 存量 4 笔永续债：
#   - 25招商公路MTN002 (20亿, 3+N, 2025-09-10 发行，利率未在本目录 PDF 明示，待第3章补采募集书核验；用 25AR/26H1 计提推算)
#   - 25招路KY01 (15.50亿, 2+N, 2.00%, 年息 0.3100亿)
#   - 25招路KY02 (17.50亿, 2+N, 1.90%, 年息 0.3325亿)
#   - 平安-招商公路京津塘高速基础设施债权投资计划 (20亿, 3+N, 2026-06-25 发行，利率未公告披露)
fy24_perp = D("155850000.00")
fy25_perp = D("147476986.29")
h1_26_perp_note = D("55224383.55")  # 26H1 p.134 未分配利润"其他"（永续债利息）
h1_26_perp_eps_imp = is_raw["26H1"]["attrib"] - is_raw["26H1"]["eps_basic"] * shares_total
m9_26_perp_eps_imp = is_raw["9M26"]["attrib"] - is_raw["9M26"]["eps_basic"] * shares_total
m9_25_perp_eps_imp = is_raw["9M25"]["attrib"] - is_raw["9M25"]["eps_basic"] * D("6820337394")
h1_25_perp_note = D("77284520.59")  # 26H1 p.134 上期列

# 26H1 note42 计提永续债股利反向核验 25MTN002 年化票息（2026-01-01..2026-06-30 = 181天）
mtn002_h1_accrual = D("22513424.66")  # 26H1 p.132 本期增加
mtn002_implied_rate = mtn002_h1_accrual / D("2000000000") * D("365") / D("181")
ky01_h1_accrual = D("15372602.74")
ky01_implied_rate = ky01_h1_accrual / D("1550000000") * D("365") / D("181")
ky02_h1_accrual = D("16488356.15")
ky02_implied_rate = ky02_h1_accrual / D("1750000000") * D("365") / D("181")
check_eq("25招路KY01计提隐含票息=2.00%", ky01_implied_rate, D("0.0200"), D("0.0002"))
check_eq("25招路KY02计提隐含票息=1.90%", ky02_implied_rate, D("0.0190"), D("0.0002"))

# 26Q3 归母普通股 TTM：两种口径对照
# 1) 基于 EPS 隐含（FY25实际永续息 - 9M25隐含 + 9M26隐含）
# 2) 基于 26Q3 73.16亿满年化静态永续息（按前三笔 1.10亿 + 20亿平安暂按 ~2.10%-2.30% 假设 0.44亿 ≈ 1.54亿/年；仅作条件参考）
fy25_attrib_common = is_raw["FY25"]["attrib"] - fy25_perp
fy24_attrib_common = is_raw["FY24"]["attrib"] - fy24_perp
m9_26_attrib_common_imp = is_raw["9M26"]["attrib"] - m9_26_perp_eps_imp
m9_25_attrib_common_imp = is_raw["9M25"]["attrib"] - m9_25_perp_eps_imp
# 注意 26Q1-Q3 25MTN002+KY01+KY02 季度约 0.27-0.28亿，26Q3 新增 20亿平安导致单季永续息跳至 ~0.41亿（9M26 0.96亿 - 26H1 0.55亿 = 0.41亿）
q3_26_perp_eps_imp = m9_26_perp_eps_imp - h1_26_perp_note
ttm_perp_est_q3 = fy25_perp - D("109000000") + m9_26_perp_eps_imp  # 用 26Q3 note 校验：25Q4 约 0.38亿 + 9M26 0.96亿 = 1.34亿（用稳健代理 1.34-1.55亿）
# 更直接精确：用 26Q3 eps_basic 推导 9M26 vs FY25-9M25
# 25Q4 永续债利息：FY25 actual 147,476,986.29 - 9M25 精确加权差异（直接报告 25AR p.9 25Q4 eps? 直接算FY25_perp - 9M25_perp_imp）
fy25_eps_common_check = (fy25_attrib_common / shares_total)  # 0.6568 vs 公告 0.6557 (因加权股本略高)
# 用 25H1(0.7728亿)+25Q3(约0.317亿? 查 25Q3 EPS 0.5723: 40.1237-0.5723*68.2034 = 1.0909亿!)
q4_25_perp_imp = fy25_perp - m9_25_perp_eps_imp
ttm_perp_imp = q4_25_perp_imp + m9_26_perp_eps_imp
# 注意：因 2025 年加权股本未精确拆出，26Q3 单独披露每股收益已按 6,795,094,992 股算：
check_eq("26Q3 归母普通股EPS核验(9M26)", (is_raw["9M26"]["attrib"] - m9_26_perp_eps_imp) / shares_total, D("0.5765"), D("0.0001"))
ttm_attrib_common_exact_proxy = ttm["attrib"] - ttm_perp_imp
ttm_attrib_common_full_runrate = ttm["attrib"] - D("160000000")  # 按 73亿满年化 ~2.2% 粗估 1.60亿

# 25FY 分红率勾稽（20260403 预案公告 p.2）
dps_fy25 = D("0.373")
dps_fy24 = D("0.417")
dps_fy23 = D("0.531")  # 待后续确认，此处仅用公告 36.216亿总额核验 FY23 分红额
div_fy25_total = dps_fy25 * shares_total
div_fy24_actual = D("2836421820.27")  # 2024实施公告实派总额（剔1,836.66万回购专户股）
div_fy24_pre = D("2844080693.30")     # 2025预案表口径
div_fy23_total = D("3621599091.78")   # 2025预案表口径
buyback_fy25 = D("310050473.00")      # 2025预案表口径（含费用）
buyback_fy25_ex_fee = D("310009184.90")  # 回购结果公告不含交易费用
buyback_avg_px = buyback_fy25_ex_fee / shares_cancelled

check_eq("FY25派现总额核验", div_fy25_total, D("2534570432.02"), D("0.01"))
check_eq("FY25派现/归母=54.98%", pct(div_fy25_total, is_raw["FY25"]["attrib"], 2), D("54.98"), D("0.01"))
check_eq("FY25派现/扣永续息归母=56.79%", pct(div_fy25_total, fy25_attrib_common, 2), D("56.79"), D("0.01"))
div_yield_fy25 = dps_fy25 / price_close * D("100")
div_yoy_fy25 = (dps_fy25 / dps_fy24 - D("1")) * D("100")

# ============================================================
# 4. 四大板块/产品收入与毛利拆解（IFRIC 12 零毛利改扩建灌水剥离）
# ============================================================
seg_raw = {
    "FY23": {
        "toll_op_rev": D("6336862536.86"),
        "rebuild_rev": D("0"),
        "tech_rev": D("2194138682.54"),
        "smart_rev": D("824489193.24"),
        "eco_rev": D("375864595.61"),
    },
    "FY24": {
        "toll_op_rev": D("9685717837.61"),
        "toll_op_cost": D("5630158720.76"),
        "rebuild_rev": D("0"),
        "rebuild_cost": D("0"),
        "tech_rev": D("2168985214.37"),
        "tech_cost": D("1936538136.38"),
        "smart_rev": D("437235314.87"),
        "smart_cost": D("485153335.41"),
        "eco_rev": D("419065682.68"),
        "eco_cost": D("326419616.53"),
    },
    "FY25": {
        "toll_op_rev": D("9056223799.49"),
        "toll_op_cost": D("5485738698.32"),
        "rebuild_rev": D("1314114298.87"),
        "rebuild_cost": D("1314114298.87"),
        "tech_rev": D("2016219188.44"),
        "tech_cost": D("1742370124.08"),
        "smart_rev": D("621914572.23"),
        "smart_cost": D("546426665.42"),
        "eco_rev": D("352010064.52"),
        "eco_cost": D("286711686.98"),
    },
    "25H1": {
        "toll_op_rev": D("4477865133.17"),
        "rebuild_rev": D("0"),
        "tech_rev": D("914581383.13"),
        "smart_rev": D("151902696.46"),
        "eco_rev": D("118843661.55"),
    },
    "26H1": {
        "toll_op_rev": D("4295004056.19"),
        "toll_op_cost": D("2685065400.39"),
        "rebuild_rev": D("1591555919.12"),
        "rebuild_cost": D("1591555919.12"),
        "tech_rev": D("1009061742.17"),
        "tech_cost": D("875444517.83"),
        "smart_rev": D("165191162.45"),
        "eco_rev": D("123748021.01"),
    },
}

for p in ("FY23", "FY24", "FY25", "25H1", "26H1"):
    s = seg_raw[p]
    tot = s["toll_op_rev"] + s["rebuild_rev"] + s["tech_rev"] + s["smart_rev"] + s["eco_rev"]
    check_eq(f"{p} 板块收入合计=营业收入", tot, is_raw[p]["rev"], D("0.01"))
    if "toll_op_cost" in s and "tech_cost" in s and "smart_cost" in s:
        tc = s["toll_op_cost"] + s["rebuild_cost"] + s["tech_cost"] + s["smart_cost"] + s["eco_cost"]
        check_eq(f"{p} 板块成本合计=营业成本", tc, is_raw[p]["cost"], D("0.01"))

fy25_rev_ex_rebuild = is_raw["FY25"]["rev"] - seg_raw["FY25"]["rebuild_rev"]
h1_26_rev_ex_rebuild = is_raw["26H1"]["rev"] - seg_raw["26H1"]["rebuild_rev"]
h1_26_rev_ex_rebuild_yoy = (h1_26_rev_ex_rebuild / is_raw["25H1"]["rev"] - D("1")) * D("100")
fy25_rev_ex_rebuild_yoy = (fy25_rev_ex_rebuild / is_raw["FY24"]["rev"] - D("1")) * D("100")
# 改扩建占增量比
h1_26_rev_delta = is_raw["26H1"]["rev"] - is_raw["25H1"]["rev"]
check_true("26H1改扩建增量>总营收增量", seg_raw["26H1"]["rebuild_rev"] > h1_26_rev_delta)

# ============================================================
# 5. 分层资产负债表与三档债务口径（2024YE / 2025YE / 2026H1 / 2026Q3）
#    来源：2024AR(p.138-139), 2025AR(p.99-101,173,176-177), 2026H1(p.48-50,127,130-132), 2026Q3(p.5-7)
# ============================================================
bs = {
    "2024YE": {
        "cash": D("9249724836.53"),
        "cash_fin_co": D("4307363486.92"),
        "cash_restricted": D("61959809.12"),
        "ar": D("1724869093.75"),
        "contract_asset": D("2414370621.04"),
        "div_rec": D("621545987.95"),
        "lt_eq_inv": D("53280577991.86"),
        "fvoci": D("887816298.90"),
        "intang": D("85353768163.35"),
        "cip": D("508193339.00"),
        "fixed": D("2277965983.51"),
        "rou": D("164081994.36"),
        "goodwill": D("0"),
        "total_assets": D("159169493582.77"),
        "ap": D("2337352034.39"),
        "st_debt": D("2443192965.85"),
        "cur_noncur": D("7124895217.05"),
        "cur_noncur_debt": D("3382556938.63") + D("3500000000.00") + D("24008.03") + D("42101588.34"),
        "other_cur_debt": D("180110000.00"),  # 委托贷款
        "lt_loan": D("38349286765.94"),
        "bonds": D("9500000000.00"),
        "lease": D("149922713.20"),
        "lt_pay": D("504815058.62"),
        "lt_pay_debt": D("450840708.03"),  # 应付股东借款（剔减资款4250万/往来/专项）
        "other_noncur_debt": D("0"),
        "total_liab": D("70387643088.43"),
        "perp": D("5331437534.25"),
        "eq_attrib": D("71228591543.44"),
        "eq_minority": D("17553258950.90"),
        "eq_total": D("88781850494.34"),
    },
    "2025YE": {
        "cash": D("10074028504.63"),
        "cash_fin_co": D("7432828362.99"),
        "cash_restricted": D("55743350.83"),
        "ar": D("1474603543.07"),
        "contract_asset": D("2539161477.27"),
        "div_rec": D("621473205.09"),
        "lt_eq_inv": D("57868404091.63"),
        "fvoci": D("1236254386.27"),
        "intang": D("83118668173.81"),
        "cip": D("446114846.14"),
        "fixed": D("2131259850.10"),
        "rou": D("132371470.18"),
        "goodwill": D("0"),
        "total_assets": D("162418433553.48"),
        "ap": D("2748427120.09"),
        "st_debt": D("920619426.73"),
        "cur_noncur": D("5042601571.13"),
        "cur_noncur_debt": D("1763984449.33") + D("3000000000.00") + D("18087500.00") + D("43450621.05"),
        "other_cur_debt": D("1505189589.04"),  # 超短期融资券
        "lt_loan": D("36936423698.87"),
        "bonds": D("11503964794.51"),
        "lease": D("112792035.16"),
        "lt_pay": D("1107308601.68"),
        "lt_pay_debt": D("433000000.00") + D("603087500.00") - D("18087500.00"),  # 长期股东借款+融资租赁借款(剔一年内已计)
        "other_noncur_debt": D("1000000000.00"),  # 保险债权计划
        "total_liab": D("70787167532.04"),
        "perp": D("5323064520.54"),
        "eq_attrib": D("74277550562.65"),
        "eq_minority": D("17353715458.79"),
        "eq_total": D("91631266021.44"),
    },
    "2026H1": {
        "cash": D("11233943901.19"),
        "cash_fin_co": D("7421468955.57"),
        "cash_restricted": D("56094866.20"),
        "ar": D("1696665680.52"),
        "contract_asset": D("2550598526.75"),
        "lt_eq_inv": D("57969681721.82"),
        "fvoci": D("928039880.11"),
        "intang": D("82917113468.99"),
        "cip": D("576334174.31"),
        "fixed": D("2047622902.04"),
        "rou": D("110152864.65"),
        "goodwill": D("0"),
        "total_assets": D("164851172906.18"),
        "ap": D("3621620727.81"),
        "st_debt": D("956570624.68"),
        "cur_noncur": D("4894583344.91"),
        "cur_noncur_debt": D("1577790513.06") + D("3000000000.00") + D("27405129.59") + D("35361389.30"),
        "other_cur_debt": D("1505376575.35"),  # 超短期融资券 26SCP002
        "lt_loan": D("33897038834.78"),
        "bonds": D("11503113515.96"),
        "lease": D("111881210.13"),
        "lt_pay": D("1574684374.58"),
        "lt_pay_debt": D("433000000.00") + D("1018652629.59") - D("27405129.59"),  # 股东借款+融资租赁借款(净长期)
        "other_noncur_debt": D("1000000000.00"),  # 保险债权计划
        "total_liab": D("71357596608.58"),
        "perp": D("7300850000.00"),
        "eq_attrib": D("76004037195.83"),
        "eq_minority": D("17489539101.77"),
        "eq_total": D("93493576297.60"),
    },
    "2026Q3": {
        "cash": D("10108420028.72"),
        "cce": D("10032158906.87"),
        "cash_restricted_imp": D("10108420028.72") - D("10032158906.87"),  # 0.7626亿
        "ar": D("1594906895.80"),
        "contract_asset": D("2567686199.99"),
        "div_rec": D("844355905.09"),
        "lt_eq_inv": D("58725073532.54"),
        "fvoci": D("849799997.62"),
        "intang": D("84648011386.63"),
        "cip": D("656045079.25"),
        "fixed": D("2008808495.88"),
        "rou": D("102322123.79"),
        "goodwill": D("0"),
        "total_assets": D("165241968219.08"),
        "ap": D("5710682662.23"),
        "st_debt": D("913038558.63"),
        "cur_noncur": D("4964782905.66"),  # Q3未拆明细；按26H1结构：非债项(未逾期利息+职工薪酬)=2.54亿
        "cur_noncur_debt_est": D("4964782905.66") - D("254026312.96"),  # 条件锚：剔26H1非债项
        "other_cur_debt_est": D("1505376575.35"),  # Q3未拆；按26H1超短融规模代理（其他流动负债总额15.63亿）
        "other_cur_total": D("1563394118.41"),
        "lt_loan": D("33046997411.36"),
        "bonds": D("11502680821.89"),
        "lease": D("112957390.24"),
        "lt_pay": D("1621587288.55"),
        "lt_pay_debt_est": D("1471147500.00"),  # 条件锚：按26H1扣除减资/往来/专项≈1.50亿
        "other_noncur_total": D("1024321278.47"),
        "other_noncur_debt_est": D("1000000000.00"),  # 保险债权计划
        "total_liab": D("70481507588.59"),
        "perp": D("7316371004.57"),
        "eq_attrib": D("77311923165.65"),
        "eq_minority": D("17448537464.84"),
        "eq_total": D("94760460630.49"),
    },
}

for dt, b in bs.items():
    check_eq(f"{dt} 资产=负债+权益", b["total_assets"], b["total_liab"] + b["eq_total"], D("0.01"))
    check_eq(f"{dt} 归母+少数=所有者权益", b["eq_attrib"] + b["eq_minority"], b["eq_total"], D("0.01"))

# 校验 2026Q3 三档债务口径（元 -> 亿）
q3 = bs["2026Q3"]
# 口径1：常规报表有息债（短借 + 一年内到期非流全部 + 长借 + 应付债券 + 租赁负债）
debt_conv_q3 = q3["st_debt"] + q3["cur_noncur"] + q3["lt_loan"] + q3["bonds"] + q3["lease"]
# 口径2：全口径有息债（口径1中扣非债项2.54亿 + 其他流动负债超短融代理15.05亿 + 其他非流动保险债权10.00亿 + 长期应付款融资债代理14.71亿）
debt_all_q3 = q3["st_debt"] + q3["cur_noncur_debt_est"] + q3["other_cur_debt_est"] + q3["lt_loan"] + q3["bonds"] + q3["lease"] + q3["lt_pay_debt_est"] + q3["other_noncur_debt_est"]
# 口径3：广义有息准债（口径2 + 永续债73.16亿）
debt_broad_q3 = debt_all_q3 + q3["perp"]

# 对照：2026H1 精确（无拆解估算误差）
h1 = bs["2026H1"]
debt_all_h1 = h1["st_debt"] + h1["cur_noncur_debt"] + h1["other_cur_debt"] + h1["lt_loan"] + h1["bonds"] + h1["lease"] + h1["lt_pay_debt"] + h1["other_noncur_debt"]
debt_broad_h1 = debt_all_h1 + h1["perp"]
# 2025YE 精确
y25 = bs["2025YE"]
debt_all_25 = y25["st_debt"] + y25["cur_noncur_debt"] + y25["other_cur_debt"] + y25["lt_loan"] + y25["bonds"] + y25["lease"] + y25["lt_pay_debt"] + y25["other_noncur_debt"]
debt_broad_25 = debt_all_25 + y25["perp"]

# 应付账款跳升校验
ap_jump_q3 = q3["ap"] - y25["ap"]
ap_jump_pct = (q3["ap"] / y25["ap"] - D("1")) * D("100")
check_eq("应付账款增幅=107.78%", r(ap_jump_pct, 2), D("107.78"), D("0.01"))

# 两金（AR + 合同资产）
two_gold_24 = bs["2024YE"]["ar"] + bs["2024YE"]["contract_asset"]
two_gold_25 = bs["2025YE"]["ar"] + bs["2025YE"]["contract_asset"]
two_gold_h1 = bs["2026H1"]["ar"] + bs["2026H1"]["contract_asset"]
two_gold_q3 = bs["2026Q3"]["ar"] + bs["2026Q3"]["contract_asset"]

# 财司存款占比
fin_co_share_25 = pct(y25["cash_fin_co"], y25["cash"], 2)
fin_co_share_h1 = pct(h1["cash_fin_co"], h1["cash"], 2)

# ============================================================
# 6. 现金流闭环与 D&A / EBITDA（2024AR / 2025AR / 2025H1 / 2025Q3 / 2026Q1 / 2026H1 / 2026Q3）
# ============================================================
cf = {
    "FY23": {
        "ocf": D("4437621274.00"),
        "inv_div_cash": D("2225094872.80"),
        "capex": D("538879596.42"),
        "inv_pay": D("2214343462.39"),
        "acq_sub": D("0"),
        "disp_sub": D("0"),
        "div_int_paid": D("4287321958.33"),
        "min_div_paid": D("354354401.25"),
        "da_fixed": D("276212558.30"),
        "da_rou": D("41662856.02"),
        "da_intang": D("2007304195.60"),
        "da_lt_defer": D("244334398.28"),
    },
    "FY24": {
        "ocf": D("7120773359.51"),
        "inv_div_cash": D("2521114185.82"),
        "capex": D("1248860833.90"),
        "inv_pay": D("1837434012.81"),
        "acq_sub": D("4425385099.46"),
        "disp_sub": D("2569018302.20"),
        "div_int_paid": D("6322800256.26"),
        "min_div_paid": D("762107279.71"),
        "da_fixed": D("341656864.50"),
        "da_rou": D("43347012.85"),
        "da_intang": D("3626446665.40"),
        "da_lt_defer": D("304548731.83"),
    },
    "FY25": {
        "ocf": D("6511290313.31"),
        "inv_div_cash": D("2971811256.72"),
        "capex": D("1163767197.13"),
        "inv_pay": D("1917536900.39"),
        "acq_sub": D("0"),
        "disp_sub": D("0"),
        "div_int_paid": D("5259011308.64"),
        "min_div_paid": D("768439105.11"),
        "da_fixed": D("233104994.04"),
        "da_rou": D("53278813.87"),
        "da_intang": D("3647202762.64"),
        "da_lt_defer": D("208661477.83"),
    },
    "25H1": {
        "ocf": D("2914588863.05"),
        "inv_div_cash": D("741824743.06"),
        "capex": D("297030161.43"),
        "inv_pay": D("368837193.23"),
        "div_int_paid": D("745603553.84"),
        "min_div_paid": D("102772681.24"),
        "da_fixed": D("118726526.45"),
        "da_rou": D("20582253.70"),
        "da_intang": D("1796122475.21"),
        "da_lt_defer": D("110855645.92"),
    },
    "9M25": {
        "ocf": D("4666432532.86"),
        "inv_div_cash": D("2319613302.17"),
        "capex": D("507569316.17"),
        "inv_pay": D("1732555109.55"),
        "div_int_paid": D("4593113540.36"),
        "min_div_paid": D("520257935.45"),
    },
    "26Q1": {
        "ocf": D("1220864216.50"),
        "inv_div_cash": D("0"),
        "capex": D("675601328.10"),
        "inv_pay": D("29689999.64"),
        "div_int_paid": D("266550390.39"),
        "min_div_paid": D("0"),
    },
    "26H1": {
        "ocf": D("2751558788.38"),
        "inv_div_cash": D("1004805082.39"),
        "capex": D("1182801335.35"),
        "inv_pay": D("30201024.64"),
        "div_int_paid": D("870927562.16"),
        "min_div_paid": D("217280208.93"),
        "da_fixed": D("115136406.78"),
        "da_rou": D("23008967.11"),
        "da_intang": D("1832995574.68"),
        "da_lt_defer": D("80809695.09"),
    },
    "9M26": {
        "ocf": D("4750066779.19"),
        "inv_div_cash": D("2492895385.04"),
        "capex": D("1801556088.45"),
        "inv_pay": D("45367095.80"),
        "div_int_paid": D("4068703085.47"),
        "min_div_paid": D("439080818.69"),
    },
}

# Calculate TTM CF & verify D&A/EBITDA
ttm_cf = {}
for k in ("ocf", "inv_div_cash", "capex", "inv_pay", "div_int_paid", "min_div_paid"):
    ttm_cf[k] = cf["FY25"][k] - cf["9M25"][k] + cf["9M26"][k]

# Check 25AR FY25 cash interest check: 52.59 - 28.36(普通股) - 7.68(少数) - 1.47(永续) ≈ 15.08亿 (vs 利润表利息费用 15.46亿!)
fy25_implied_int_paid = cf["FY25"]["div_int_paid"] - div_fy24_actual - cf["FY25"]["min_div_paid"] - fy25_perp
check_true("FY25筹资实付利息合理对齐利润表利息费用", D("1400000000") < fy25_implied_int_paid < D("1650000000"), f"implied={fy25_implied_int_paid}")

# 26H1 D&A & FY25 D&A & EBITDA (合并口径 vs 剔联营并表口径)
da_fy23 = cf["FY23"]["da_fixed"] + cf["FY23"]["da_rou"] + cf["FY23"]["da_intang"] + cf["FY23"]["da_lt_defer"]
da_fy24 = cf["FY24"]["da_fixed"] + cf["FY24"]["da_rou"] + cf["FY24"]["da_intang"] + cf["FY24"]["da_lt_defer"]
da_fy25 = cf["FY25"]["da_fixed"] + cf["FY25"]["da_rou"] + cf["FY25"]["da_intang"] + cf["FY25"]["da_lt_defer"]
da_26h1 = cf["26H1"]["da_fixed"] + cf["26H1"]["da_rou"] + cf["26H1"]["da_intang"] + cf["26H1"]["da_lt_defer"]

# EBITDA = 营业利润 + 利息费用 + D&A（合并口径，含联营）; ex_assoc = EBITDA - 投资收益（严口径）
ebitda_fy25_incl_inv = is_raw["FY25"]["op_profit"] + is_raw["FY25"]["int_exp"] + da_fy25
ebitda_fy25_ex_inv = ebitda_fy25_incl_inv - is_raw["FY25"]["inv_inc"]
ebitda_fy24_incl_inv = is_raw["FY24"]["op_profit"] + is_raw["FY24"]["int_exp"] + da_fy24
ebitda_fy24_ex_inv = ebitda_fy24_incl_inv - is_raw["FY24"]["inv_inc"]
ebitda_26h1_ann_ex_inv = (is_raw["26H1"]["op_profit"] + is_raw["26H1"]["int_exp"] + da_26h1 - is_raw["26H1"]["inv_inc"]) * D("2")

# 实收联营分红兑现率（取得投资收益收到的现金 / 权益法联营合营收益）
div_payout_conv_fy23 = pct(cf["FY23"]["inv_div_cash"], is_raw["FY23"]["assoc_inc"], 2)
div_payout_conv_fy24 = pct(cf["FY24"]["inv_div_cash"], is_raw["FY24"]["assoc_inc"], 2)
div_payout_conv_fy25 = pct(cf["FY25"]["inv_div_cash"], is_raw["FY25"]["assoc_inc"], 2)
div_payout_conv_9m26 = pct(cf["9M26"]["inv_div_cash"], is_raw["9M26"]["assoc_inc"], 2)
div_payout_conv_ttm = pct(ttm_cf["inv_div_cash"], ttm["assoc_inc"], 2)

# 三层 Free Cash Flow（亿元）
def fcf_layers(period_cf, int_exp_val, perp_val):
    simple_fcf = period_cf["ocf"] - period_cf["capex"]
    true_fcf_pre_inv = period_cf["ocf"] + period_cf["inv_div_cash"] - period_cf["capex"] - int_exp_val - perp_val - period_cf["min_div_paid"]
    true_fcfe_post_inv = true_fcf_pre_inv - period_cf["inv_pay"]
    return {
        "simple_fcf_yi": rf(simple_fcf / E8, 2),
        "true_fcf_pre_inv_yi": rf(true_fcf_pre_inv / E8, 2),
        "true_fcfe_post_inv_yi": rf(true_fcfe_post_inv / E8, 2),
    }

fcf_fy24 = fcf_layers(cf["FY24"], is_raw["FY24"]["int_exp"], fy24_perp)
fcf_fy25 = fcf_layers(cf["FY25"], is_raw["FY25"]["int_exp"], fy25_perp)
fcf_ttm = fcf_layers(ttm_cf, ttm["int_exp"], ttm_perp_imp)

# 9M26 Capex YoY
capex_9m26_ratio = cf["9M26"]["capex"] / cf["9M25"]["capex"]
check_true("9M26 Capex 暴增 > 3.5x", capex_9m26_ratio > D("3.5"), f"ratio={capex_9m26_ratio}")

# ============================================================
# 7. 多口径估值基准（2026-12-22 收盘 10.66 元）
# ============================================================
eq_common_q3 = q3["eq_attrib"] - q3["perp"]
bvps_nom_q3 = q3["eq_attrib"] / shares_total
bvps_common_q3 = eq_common_q3 / shares_total
pb_nom_q3 = price_close / bvps_nom_q3
pb_common_q3 = price_close / bvps_common_q3

check_eq("真实普通股BVPS校验", bvps_common_q3, D("10.3009"), D("0.001"))
check_eq("名义PB<1而真实普通股PB>1", D("1") if (pb_nom_q3 < D("1") and pb_common_q3 > D("1")) else D("0"), D("1"), D("0"))

pe_ttm_nom = mv_yuan / ttm["attrib"]
pe_ttm_core = mv_yuan / ttm["core_attrib"]
pe_ttm_common = mv_yuan / ttm_attrib_common_exact_proxy
pe_fy25_common = mv_yuan / fy25_attrib_common

roe_ttm_common = ttm_attrib_common_exact_proxy / eq_common_q3 * D("100")
roe_fy25_common = fy25_attrib_common / (y25["eq_attrib"] - y25["perp"]) * D("100")

# PB-ROE 反推隐含永续 ROE：ROE = g + PB * (Ke - g)
implied_roe_g0 = {f"Ke_{k}%": rf((D("0") + pb_common_q3 * D(k)), 2) for k in ("7", "8", "9", "10")}
implied_roe_g15 = {f"Ke_{k}%": rf((D("1.5") + pb_common_q3 * (D(k) - D("1.5"))), 2) for k in ("7", "8", "9", "10")}

# EV（全口径债务 & 广义准债）与 EV/EBITDA
net_debt_conv_q3 = debt_conv_q3 - q3["cash"]
net_debt_all_q3 = debt_all_q3 - q3["cash"]
net_debt_broad_q3 = debt_broad_q3 - q3["cash"]

ev_all_q3 = mv_yuan + q3["eq_minority"] + net_debt_all_q3
ev_broad_q3 = mv_yuan + q3["eq_minority"] + net_debt_broad_q3
ev_ex_assoc_all = ev_all_q3 - q3["lt_eq_inv"]
ev_ex_assoc_broad = ev_broad_q3 - q3["lt_eq_inv"]
ev_ex_assoc_fvoci_broad = ev_ex_assoc_broad - q3["fvoci"]

ev_ebitda_fy25_incl_broad = ev_broad_q3 / ebitda_fy25_incl_inv
ev_ebitda_fy25_ex_broad = ev_ex_assoc_broad / ebitda_fy25_ex_inv
ev_ebitda_fy25_ex_all = ev_ex_assoc_all / ebitda_fy25_ex_inv

# 并表股权扣除联营与 FVOCI 账面后隐含股权价值
mv_ex_lt_eq_yi = (mv_yuan - q3["lt_eq_inv"]) / E8
mv_ex_lt_eq_fvoci_yi = (mv_yuan - q3["lt_eq_inv"] - q3["fvoci"]) / E8

# ============================================================
# 8. 两大 4×4 条件反推 / 压力矩阵（不设目标价、不赋主观概率）
# ============================================================
# 矩阵 A：双引擎盈利反推矩阵（行=联营合营权益法投资收益，列=并表净贡献[剔联营归母净利-永续息]）
# 当前 TTM 基准拆解锚：
ttm_non_assoc_common = ttm_attrib_common_exact_proxy - ttm["assoc_inc"]
fy25_non_assoc_common = fy25_attrib_common - is_raw["FY25"]["assoc_inc"]

matrix_a_rows = [D("36"), D("42"), D("46"), D("52")]
matrix_a_cols = [D("-4.0"), D("-1.0"), D("2.0"), D("5.0")]
matrix_a = []
for ar_val in matrix_a_rows:
    row = []
    for na_val in matrix_a_cols:
        ni = ar_val + na_val
        pe = mv_yi / ni
        roe = ni / (eq_common_q3 / E8) * D("100")
        row.append({
            "assoc_yi": rf(ar_val, 1),
            "non_assoc_common_yi": rf(na_val, 1),
            "common_ni_yi": rf(ni, 1),
            "implied_pe": rf(pe, 2),
            "roe_pct": rf(roe, 2),
        })
    matrix_a.append(row)

# 矩阵 B：2027E-2029E 改扩建洪峰期 True FCFE 与 FY25 基准派息（25.35亿）覆盖压力矩阵
# 统一扣减刚性财务分配 = TTM 利息费用(~13.96亿) + 73亿永续债满年化估算(~1.60亿) + 少数股东股利(~6.87亿，取TTM 6.87亿) = 22.43亿（取整 22.50 亿锚定，并在说明中列明组成！）
ttm_fixed_fin_exact = ttm["int_exp"] + D("160000000") + ttm_cf["min_div_paid"]
fixed_fin_anchor = D("22.50")  # 亿/年
div_anchor = div_fy25_total / E8  # 25.3457 亿/年
matrix_b_rows = [D("80"), D("90"), D("100"), D("110")]  # 年度造血总池 = 合并OCF + 联营实收股利
matrix_b_cols = [D("20"), D("40"), D("60"), D("80")]     # 年度广义Capex及对外投资 = 并表Capex + 联营/基金投资
matrix_b = []
for pool in matrix_b_rows:
    row = []
    for cap in matrix_b_cols:
        fcfe = pool - cap - fixed_fin_anchor
        cov = fcfe / div_anchor
        gap = fcfe - div_anchor
        row.append({
            "inflow_pool_yi": rf(pool, 0),
            "broad_capex_inv_yi": rf(cap, 0),
            "true_fcfe_yi": rf(fcfe, 2),
            "div_coverage_x": rf(cov, 2),
            "gap_vs_fy25_div_yi": rf(gap, 2),
        })
    matrix_b.append(row)

# 断言矩阵完整性与关键边界
check_eq("矩阵A规模=4x4", D(len(matrix_a) * len(matrix_a[0])), D("16"), D("0"))
check_eq("矩阵B规模=4x4", D(len(matrix_b) * len(matrix_b[0])), D("16"), D("0"))
check_true("矩阵B(100,20)正覆盖", D(str(matrix_b[2][0]["true_fcfe_yi"])) > div_anchor)
check_true("矩阵B(100,60)负缺口", D(str(matrix_b[2][2]["true_fcfe_yi"])) < div_anchor)

# 2026Q3 前十大股东集中度核验
top10_shares = [
    4241425880,  # 招商局集团 62.42%
    393700787,   # 蜀道资本 5.79%
    358330000,   # 中信金融资产 5.27%
    179184167,   # 天津京津塘 2.64%
    161190547,   # 中国人寿传统 2.37%
    112363863,   # 泰康人寿分红 1.65%
    81890951,    # 北京首发 1.21%
    80657879,    # 香港中央结算 1.19%
    61570052,    # 中国诚通 0.91%
    55611862,    # 中国人寿分红 0.82%
]
top10_pct = pct(D(sum(top10_shares)), shares_total, 2)
cmg_pct = pct(D(top10_shares[0]), shares_total, 2)
shudao_pledge = D("177165354")
shudao_pledge_pct = pct(shudao_pledge, D(top10_shares[1]), 2)
check_eq("招商局集团持股=62.42%", cmg_pct, D("62.42"), D("0.01"))
check_eq("蜀道资本质押占其持股=45.00%", shudao_pledge_pct, D("45.00"), D("0.01"))

# 泰康2024-11减持至4.99% → 2026Q3 1.65%（累计再减持核验）
taikang_2411 = D("341016787")
taikang_26q3 = D("112363863")
taikang_drop = taikang_2411 - taikang_26q3
check_true("泰康24-11至今大幅减仓>2亿股", taikang_drop > D("200000000"))

# 2026-12-22 公路同业快照（腾讯接口，静态参考）
peers_snapshot = [
    {"name": "招商公路", "code": "001965.SZ", "px": 10.66, "mv_yi": 724.36},
    {"name": "宁沪高速A", "code": "600377.SH", "px": 13.93, "mv_yi": 701.76},
    {"name": "宁沪高速H", "code": "00177.HK", "px_hkd": 11.070, "px_cny": rf(D("11.070") * fx["HKD/CNY"], 4)},
    {"name": "皖通高速A", "code": "600012.SH", "px": 17.71, "mv_yi": 302.59},
    {"name": "皖通高速H", "code": "00995.HK", "px_hkd": 14.570, "px_cny": rf(D("14.570") * fx["HKD/CNY"], 4)},
    {"name": "粤高速A", "code": "000429.SZ", "px": 13.96, "mv_yi": 291.88},
    {"name": "粤高速B", "code": "200429.SZ", "px_hkd": 9.45, "px_cny": rf(D("9.45") * fx["HKD/CNY"], 4)},
    {"name": "山东高速", "code": "600350.SH", "px": 10.40, "mv_yi": 501.33},
    {"name": "深高速A", "code": "600548.SH", "px": 8.58, "mv_yi": 217.75},
    {"name": "深高速H", "code": "00548.HK", "px_hkd": 6.880, "px_cny": rf(D("6.880") * fx["HKD/CNY"], 4)},
    {"name": "越秀交通基建", "code": "01052.HK", "px_hkd": 3.255, "px_cny": rf(D("3.255") * fx["HKD/CNY"], 4)},
    {"name": "四川成渝A", "code": "601107.SH", "px": 6.81, "mv_yi": 208.25},
    {"name": "四川成渝H", "code": "00107.HK", "px_hkd": 5.260, "px_cny": rf(D("5.260") * fx["HKD/CNY"], 4)},
    {"name": "招商高速公路REIT", "code": "180203.SZ", "px": 6.910, "mv_yi": 34.31},
]

# 京津塘改扩建投入进度校验
jjt_budget_22 = D("173.45")   # 2022-10-31 工可估算 1,734,500 万元
jjt_budget_25r = D("154.36")  # 2025-11 评级报告表4
jjt_25ye_cum = D("1429149177.36") / E8
jjt_26h1_cum = D("2303889178.22") / E8
jjt_budget_26h1_imp = jjt_26h1_cum / D("0.1567")
jjt_budget_25ye_imp = jjt_25ye_cum / D("0.0972")
check_eq("京津塘进度隐含预算一致(~147亿)", jjt_budget_26h1_imp, jjt_budget_25ye_imp, D("0.2"))

# 额外核验：FY25与26H1通行费与改扩建毛利率
toll_gm_fy24 = pct(seg_raw["FY24"]["toll_op_rev"] - seg_raw["FY24"]["toll_op_cost"], seg_raw["FY24"]["toll_op_rev"], 2)
toll_gm_fy25 = pct(seg_raw["FY25"]["toll_op_rev"] - seg_raw["FY25"]["toll_op_cost"], seg_raw["FY25"]["toll_op_rev"], 2)
toll_gm_26h1 = pct(seg_raw["26H1"]["toll_op_rev"] - seg_raw["26H1"]["toll_op_cost"], seg_raw["26H1"]["toll_op_rev"], 2)
tech_gm_fy24 = pct(seg_raw["FY24"]["tech_rev"] - seg_raw["FY24"]["tech_cost"], seg_raw["FY24"]["tech_rev"], 2)
tech_gm_fy25 = pct(seg_raw["FY25"]["tech_rev"] - seg_raw["FY25"]["tech_cost"], seg_raw["FY25"]["tech_rev"], 2)
tech_gm_26h1 = pct(seg_raw["26H1"]["tech_rev"] - seg_raw["26H1"]["tech_cost"], seg_raw["26H1"]["tech_rev"], 2)
smart_gm_fy24 = pct(seg_raw["FY24"]["smart_rev"] - seg_raw["FY24"]["smart_cost"], seg_raw["FY24"]["smart_rev"], 2)
smart_gm_fy25 = pct(seg_raw["FY25"]["smart_rev"] - seg_raw["FY25"]["smart_cost"], seg_raw["FY25"]["smart_rev"], 2)

check_eq("FY25 投资运营(剔改扩建)毛利率=39.43%", toll_gm_fy25, D("39.43"), D("0.01"))
check_eq("26H1 投资运营(剔改扩建)毛利率=37.48%", toll_gm_26h1, D("37.48"), D("0.01"))
check_eq("FY25 交通科技毛利率=13.58%", tech_gm_fy25, D("13.58"), D("0.01"))
check_eq("26H1 交通科技毛利率=13.24%", tech_gm_26h1, D("13.24"), D("0.01"))

# 输出汇总断言数量
total_asserts = passed + failed
print(f"Assertions: {passed}/{total_asserts} PASS, {failed} FAIL")
assert failed == 0, f"Verification failed with {failed} errors!"

# ============================================================
# 9. 落盘 JSON
# ============================================================
def fmt_is_yi(d):
    return {k: rf(v / E8, 4) if k != "eps_basic" else rf(v, 4) for k, v in d.items()}


out = {
    "meta": {
        "company": "招商公路",
        "code": "001965.SZ",
        "trade_date": trade_date,
        "fx_cfets_20261222": {k: str(v) for k, v in fx.items()},
        "assertions_passed": passed,
        "assertions_failed": failed,
    },
    "market_anchor": {
        "price_close": rf(price_close, 2),
        "prev_close": rf(prev_close, 2),
        "low_52w": rf(low_52w, 2),
        "low_52w_date": "2026-04-13",
        "high_52w": rf(high_52w, 2),
        "high_52w_date": "2026-12-15",
        "rebound_from_low_pct": rf(rebound_from_low, 2),
        "drawdown_from_high_pct": rf(drawdown_from_high, 2),
        "shares_total": int(shares_total),
        "shares_cancelled_2025": int(shares_cancelled),
        "buyback_avg_px": rf(buyback_avg_px, 2),
        "market_cap_yi": rf(mv_yi, 4),
    },
    "income_statement_yi": {
        **{p: fmt_is_yi(is_raw[p]) for p in ("FY23", "FY24", "FY25", "25H1", "9M25", "26Q1", "26H1", "9M26")},
        "TTM_26Q3": fmt_is_yi(ttm),
        "single_quarters": {
            "25Q4": {
                "rev": rf(q4_25_rev / E8, 4),
                "attrib": rf(q4_25_attrib / E8, 4),
                "core_attrib": rf(q4_25_core / E8, 4),
                "assoc_inc": rf(q4_25_assoc / E8, 4),
                "credit_imp": rf(q4_25_credit / E8, 4),
                "asset_imp": rf(q4_25_asset / E8, 4),
            },
            "26Q2_derived": {
                "rev": rf(q2_26_rev / E8, 4),
                "attrib": rf(q2_26_attrib / E8, 4),
                "core_attrib": rf(q2_26_core / E8, 4),
                "assoc_inc": rf(q2_26_assoc / E8, 4),
            },
            "26Q3_checked": {
                "rev": rf(q3_26_rev / E8, 4),
                "cost": rf(q3_26_cost / E8, 4),
                "int_exp": rf(q3_26_int / E8, 4),
                "assoc_inc": rf(q3_26_assoc / E8, 4),
                "attrib": rf(q3_26_attrib / E8, 4),
                "core_attrib": rf(q3_26_core / E8, 4),
                "non_rec": rf(q3_26_nonrec / E8, 4),
                "minority": rf(q3_26_min / E8, 4),
            },
        },
    },
    "perpetual_and_common_profit": {
        "fy24_perp_int_yi": rf(fy24_perp / E8, 4),
        "fy25_perp_int_yi": rf(fy25_perp / E8, 4),
        "h1_25_perp_note_yi": rf(h1_25_perp_note / E8, 4),
        "h1_26_perp_note_yi": rf(h1_26_perp_note / E8, 4),
        "h1_26_perp_eps_imp_yi": rf(h1_26_perp_eps_imp / E8, 4),
        "m9_25_perp_eps_imp_yi": rf(m9_25_perp_eps_imp / E8, 4),
        "m9_26_perp_eps_imp_yi": rf(m9_26_perp_eps_imp / E8, 4),
        "q3_26_perp_eps_imp_yi": rf(q3_26_perp_eps_imp / E8, 4),
        "q4_25_perp_imp_yi": rf(q4_25_perp_imp / E8, 4),
        "ttm_perp_imp_yi": rf(ttm_perp_imp / E8, 4),
        "mtn002_implied_rate_pct": rf(mtn002_implied_rate * D("100"), 2),
        "ky01_coupon_pct": 2.00,
        "ky02_coupon_pct": 1.90,
        "fy24_attrib_common_yi": rf(fy24_attrib_common / E8, 4),
        "fy25_attrib_common_yi": rf(fy25_attrib_common / E8, 4),
        "ttm_attrib_common_proxy_yi": rf(ttm_attrib_common_exact_proxy / E8, 4),
        "ttm_attrib_common_full_runrate_yi": rf(ttm_attrib_common_full_runrate / E8, 4),
        "fy25_non_assoc_common_yi": rf(fy25_non_assoc_common / E8, 4),
        "ttm_non_assoc_common_yi": rf(ttm_non_assoc_common / E8, 4),
    },
    "dividend": {
        "dps_fy24": rf(dps_fy24, 3),
        "dps_fy25": rf(dps_fy25, 3),
        "div_yoy_fy25_pct": rf(div_yoy_fy25, 2),
        "div_fy25_total_yi": rf(div_fy25_total / E8, 4),
        "div_fy24_actual_yi": rf(div_fy24_actual / E8, 4),
        "div_fy23_total_yi": rf(div_fy23_total / E8, 4),
        "buyback_fy25_yi": rf(buyback_fy25 / E8, 4),
        "payout_ratio_fy25_attrib_pct": rf(pct(div_fy25_total, is_raw["FY25"]["attrib"], 2), 2),
        "payout_ratio_fy25_common_pct": rf(pct(div_fy25_total, fy25_attrib_common, 2), 2),
        "div_yield_fy25_pct": rf(div_yield_fy25, 2),
    },
    "segments_yi": {
        "FY23": {k: rf(v / E8, 4) for k, v in seg_raw["FY23"].items()},
        "FY24": {k: rf(v / E8, 4) for k, v in seg_raw["FY24"].items()},
        "FY25": {k: rf(v / E8, 4) for k, v in seg_raw["FY25"].items()},
        "25H1": {k: rf(v / E8, 4) for k, v in seg_raw["25H1"].items()},
        "26H1": {k: rf(v / E8, 4) for k, v in seg_raw["26H1"].items()},
        "margins_pct": {
            "toll_gm_fy24": rf(toll_gm_fy24, 2),
            "toll_gm_fy25": rf(toll_gm_fy25, 2),
            "toll_gm_26h1": rf(toll_gm_26h1, 2),
            "tech_gm_fy24": rf(tech_gm_fy24, 2),
            "tech_gm_fy25": rf(tech_gm_fy25, 2),
            "tech_gm_26h1": rf(tech_gm_26h1, 2),
            "smart_gm_fy24": rf(smart_gm_fy24, 2),
            "smart_gm_fy25": rf(smart_gm_fy25, 2),
        },
        "rev_ex_rebuild_yi": {
            "FY25": rf(fy25_rev_ex_rebuild / E8, 4),
            "FY25_yoy_pct": rf(fy25_rev_ex_rebuild_yoy, 2),
            "26H1": rf(h1_26_rev_ex_rebuild / E8, 4),
            "26H1_yoy_pct": rf(h1_26_rev_ex_rebuild_yoy, 2),
        },
    },
    "balance_sheet_yi": {
        dt: {k: rf(v / E8, 4) for k, v in b.items()}
        for dt, b in bs.items()
    },
    "debt_summary_yi": {
        "2025YE_all_debt": rf(debt_all_25 / E8, 2),
        "2025YE_broad_debt": rf(debt_broad_25 / E8, 2),
        "2026H1_all_debt": rf(debt_all_h1 / E8, 2),
        "2026H1_broad_debt": rf(debt_broad_h1 / E8, 2),
        "2026Q3_conv_debt": rf(debt_conv_q3 / E8, 2),
        "2026Q3_all_debt_est": rf(debt_all_q3 / E8, 2),
        "2026Q3_broad_debt_est": rf(debt_broad_q3 / E8, 2),
        "2026Q3_net_debt_conv": rf(net_debt_conv_q3 / E8, 2),
        "2026Q3_net_debt_all_est": rf(net_debt_all_q3 / E8, 2),
        "2026Q3_net_debt_broad_est": rf(net_debt_broad_q3 / E8, 2),
        "ap_jump_q3_vs_25ye_yi": rf(ap_jump_q3 / E8, 2),
        "ap_jump_q3_vs_25ye_pct": rf(ap_jump_pct, 2),
        "two_gold_24_yi": rf(two_gold_24 / E8, 2),
        "two_gold_25_yi": rf(two_gold_25 / E8, 2),
        "two_gold_h1_yi": rf(two_gold_h1 / E8, 2),
        "two_gold_q3_yi": rf(two_gold_q3 / E8, 2),
        "fin_co_cash_share_25_pct": rf(fin_co_share_25, 2),
        "fin_co_cash_share_h1_pct": rf(fin_co_share_h1, 2),
    },
    "cash_flow_yi": {
        **{p: {k: rf(v / E8, 4) for k, v in d.items()} for p, d in cf.items()},
        "TTM_26Q3": {k: rf(v / E8, 4) for k, v in ttm_cf.items()},
        "capex_9m26_vs_9m25_x": rf(capex_9m26_ratio, 2),
        "fy25_implied_int_paid_yi": rf(fy25_implied_int_paid / E8, 2),
        "da_yi": {
            "FY23": rf(da_fy23 / E8, 4),
            "FY24": rf(da_fy24 / E8, 4),
            "FY25": rf(da_fy25 / E8, 4),
            "26H1": rf(da_26h1 / E8, 4),
        },
        "ebitda_yi": {
            "FY24_incl_inv": rf(ebitda_fy24_incl_inv / E8, 2),
            "FY24_ex_inv": rf(ebitda_fy24_ex_inv / E8, 2),
            "FY25_incl_inv": rf(ebitda_fy25_incl_inv / E8, 2),
            "FY25_ex_inv": rf(ebitda_fy25_ex_inv / E8, 2),
            "26H1_ann_ex_inv": rf(ebitda_26h1_ann_ex_inv / E8, 2),
        },
        "assoc_div_cash_conversion_pct": {
            "FY23": rf(div_payout_conv_fy23, 2),
            "FY24": rf(div_payout_conv_fy24, 2),
            "FY25": rf(div_payout_conv_fy25, 2),
            "9M26": rf(div_payout_conv_9m26, 2),
            "TTM_26Q3": rf(div_payout_conv_ttm, 2),
        },
        "fcf_layers": {
            "FY24": fcf_fy24,
            "FY25": fcf_fy25,
            "TTM_26Q3": fcf_ttm,
        },
    },
    "valuation": {
        "eq_common_q3_yi": rf(eq_common_q3 / E8, 4),
        "bvps_nom_q3": rf(bvps_nom_q3, 4),
        "bvps_common_q3": rf(bvps_common_q3, 4),
        "pb_nom_q3": rf(pb_nom_q3, 4),
        "pb_common_q3": rf(pb_common_q3, 4),
        "pe_ttm_nom": rf(pe_ttm_nom, 2),
        "pe_ttm_core": rf(pe_ttm_core, 2),
        "pe_ttm_common_proxy": rf(pe_ttm_common, 2),
        "pe_fy25_common": rf(pe_fy25_common, 2),
        "roe_ttm_common_pct": rf(roe_ttm_common, 2),
        "roe_fy25_common_pct": rf(roe_fy25_common, 2),
        "implied_roe_g0_pct": implied_roe_g0,
        "implied_roe_g15_pct": implied_roe_g15,
        "ev_all_q3_yi": rf(ev_all_q3 / E8, 2),
        "ev_broad_q3_yi": rf(ev_broad_q3 / E8, 2),
        "ev_ex_assoc_all_yi": rf(ev_ex_assoc_all / E8, 2),
        "ev_ex_assoc_broad_yi": rf(ev_ex_assoc_broad / E8, 2),
        "ev_ex_assoc_fvoci_broad_yi": rf(ev_ex_assoc_fvoci_broad / E8, 2),
        "ev_ebitda_fy25_incl_broad": rf(ev_ebitda_fy25_incl_broad, 2),
        "ev_ebitda_fy25_ex_assoc_all": rf(ev_ebitda_fy25_ex_all, 2),
        "ev_ebitda_fy25_ex_assoc_broad": rf(ev_ebitda_fy25_ex_broad, 2),
        "mv_ex_lt_eq_yi": rf(mv_ex_lt_eq_yi, 2),
        "mv_ex_lt_eq_fvoci_yi": rf(mv_ex_lt_eq_fvoci_yi, 2),
    },
    "jingjintang_rebuild": {
        "budget_2022_notice_yi": rf(jjt_budget_22, 2),
        "budget_2025_rating_yi": rf(jjt_budget_25r, 2),
        "cum_25ye_yi": rf(jjt_25ye_cum, 2),
        "cum_26h1_yi": rf(jjt_26h1_cum, 2),
        "progress_25ye_pct": 9.72,
        "progress_26h1_pct": 15.67,
        "implied_budget_yi": rf(jjt_budget_26h1_imp, 2),
    },
    "shareholders_26q3": {
        "holders_count": 38532,
        "top10_pct": rf(top10_pct, 2),
        "cmg_pct": rf(cmg_pct, 2),
        "shudao_pledge_pct_of_holding": rf(shudao_pledge_pct, 2),
        "taikang_2411_shares": int(taikang_2411),
        "taikang_26q3_shares": int(taikang_26q3),
        "taikang_drop_shares": int(taikang_drop),
    },
    "matrices": {
        "matrix_a_dual_engine_pe": matrix_a,
        "matrix_b_fcfe_div_coverage": {
            "fixed_fin_anchor_yi": rf(fixed_fin_anchor, 2),
            "ttm_fixed_fin_exact_yi": rf(ttm_fixed_fin_exact / E8, 2),
            "div_anchor_fy25_yi": rf(div_anchor, 4),
            "rows": matrix_b,
        },
    },
    "peers_snapshot_20261222": peers_snapshot,
}

out_path = Path(__file__).parent / "招商公路_立项复算_20261222.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {out_path}")
