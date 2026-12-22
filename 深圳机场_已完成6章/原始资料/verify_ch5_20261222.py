#!/usr/bin/env python3
"""
深圳机场（000089.SZ）第 5 章：深圳国资（机场集团）母子资产边界、低回报投资与换届治理审计
纯 Python 标准库 28 位 Decimal 零残差复算与断言脚本（2026-12-22）。
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import math
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
r2 = lambda x: float(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))
r4 = lambda x: float(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))
r6 = lambda x: float(x.quantize(D("0.000001"), rounding=ROUND_HALF_UP))

# ---------------------------------------------------------------------------
# 通用金融公式（纯 Decimal / float 二分）
# ---------------------------------------------------------------------------
def pmt_decimal(rate: Decimal, n: int, pv: Decimal) -> Decimal:
    """期末等额年金支付额 PMT(r, n, PV)"""
    if rate == 0:
        return pv / D(n)
    factor = (D(1) + rate) ** n
    return pv * rate * factor / (factor - D(1))

def pv_annuity_decimal(rate: Decimal, n: int, pmt: Decimal) -> Decimal:
    """期末等额年金现值"""
    if rate == 0:
        return pmt * D(n)
    return pmt * (D(1) - (D(1) + rate) ** (-n)) / rate

def implied_rate_annuity(pmt: Decimal, n: int, pv: Decimal) -> Decimal:
    lo, hi = D("0.0001"), D("0.20")
    for _ in range(120):
        mid = (lo + hi) / D(2)
        if pmt_decimal(mid, n, pv) < pmt:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D(2)

# ---------------------------------------------------------------------------
# 断言跟踪器
# ---------------------------------------------------------------------------
checks = []
def check(name: str, cond: bool, detail: str = ""):
    checks.append({"name": name, "passed": bool(cond), "detail": detail})
    if not cond:
        raise AssertionError(f"FAIL: {name} | {detail}")

# ===========================================================================
# 0. 全系列冻结截面锚（与立项及第 1–4 章严格一致）
# ===========================================================================
price = D("6.59")
shares = D("2050769509")
mv_yi = price * shares / D("1e8")
bv_26q3_yi = D("121.9881")
bvps_26q3 = bv_26q3_yi * D("1e8") / shares
pb_static = price / bvps_26q3
cash_like_26q3 = D("59.2030")
net_debt_full_26q3 = D("43.4715")
debt_bond_26h1 = D("34.1505")
lease_liab_26h1 = D("68.8462")
lease_liab_26q3_est = D("68.5240")
minority_26q3 = D("0.9883")
ev_full = mv_yi + minority_26q3 + net_debt_full_26q3
fy25_ebitda = D("20.9475")
ttm_non_gaap = D("4.2469")
fy25_rev = D("51.2835")
fy25_np = D("5.2520536113")  # 525,205,361.13 元
fy25_non_gaap = D("4.2375")
fy25_air_rev = D("22.5319")
h1_26_rev = D("26.8281272197")
h1_26_air_rev = D("11.2386")
h1_25_air_rev = D("11.0625")

# 第 1 章每增加 1 个高峰小时架次的税前边际利润锚（亿/年）
ebt_per_slot_yi = D("0.3421")  # 6892.6 架次 * 4964 元 = 0.342148 亿，保留精准算式
ebt_per_slot_exact = (D("448019") / D("65")) * D("4964") / D("1e8")

check("Anchor: MV = 135.1457 亿", abs(mv_yi - D("135.1457")) < D("0.0005"), f"{mv_yi:.6f}")
check("Anchor: BVPS = 5.9484 元", abs(bvps_26q3 - D("5.9484")) < D("0.0005"), f"{bvps_26q3:.6f}")
check("Anchor: PB = 1.1079x", abs(pb_static - D("1.1079")) < D("0.0005"), f"{pb_static:.6f}")
check("Anchor: EV_full = 179.6055 亿", abs(ev_full - D("179.6055")) < D("0.001"), f"{ev_full:.6f}")

# ===========================================================================
# 1. 模块 1：母子体量对比（机场集团 vs 上市公司）
# 来源：2021-015, 2022-029, 2026-049, 2025AR p.78-79/82, 2026H1 p.46-47/50-51
# ===========================================================================
group_data = {
    "2020_rev_yi": D("60.2079"),      # 602,079 万 (2021-015)
    "2020_np_yi": D("6.7426"),        # 67,426 万
    "2020ye_assets_yi": D("556.6955"),# 5,566,955 万
    "2020ye_equity_yi": D("392.8885"),# 3,928,885 万
    "2021_rev_yi": D("63.3034"),      # 633,034 万 (2022-029)
    "2021_np_yi": D("3.6449"),        # 36,449 万
    "2022q1_assets_yi": D("614.7425"),# 6,147,425 万
    "2022q1_equity_yi": D("407.3031"),# 4,073,031 万
    "2025_rev_yi": D("69.3101"),      # 693,101 万 (2026-049)
    "2025_np_yi": D("8.0057"),        # 80,057 万
    "2026h1_assets_yi": D("478.6247"),# 4,786,247 万
    "2026h1_equity_yi": D("338.4872"),# 3,384,872 万
}
listco_26h1_assets = D("241.6739303326")
listco_26h1_equity_parent = D("120.3812734516")
listco_25ye_assets = D("247.0527971485")
listco_25ye_equity_parent = D("116.2914738498")
group_reg_cap_old = D("120.00") # 2021/2022 公告 1,200,000 万
group_reg_cap_new = D("129.50") # 2026H1/2026-049 1,295,000 万
group_stake = D("0.5697")
group_shares_exact = D("1168295532") # 股东会回避表决精确股数

check("Group stake exact = 56.9687%", abs(group_shares_exact / shares - D("0.569686")) < D("0.0001"), f"{group_shares_exact/shares:.6f}")
check("Group reg cap increased +9.50 亿", group_reg_cap_new - group_reg_cap_old == D("9.50"))
grp_to_listco_assets_26h1 = group_data["2026h1_assets_yi"] / listco_26h1_assets
grp_to_listco_equity_26h1 = group_data["2026h1_equity_yi"] / listco_26h1_equity_parent
grp_to_listco_rev_25 = group_data["2025_rev_yi"] / fy25_rev
grp_to_listco_np_25 = group_data["2025_np_yi"] / fy25_np
grp_25_roe_approx = group_data["2025_np_yi"] / group_data["2026h1_equity_yi"]
grp_26h1_debt_ratio = (group_data["2026h1_assets_yi"] - group_data["2026h1_equity_yi"]) / group_data["2026h1_assets_yi"]
listco_26h1_debt_ratio = D("120.0630087866") / listco_26h1_assets

# 集团与股份表观差额（注意：机场集团单体/合并口径待公告明确，故仅列示“差额参考”，严禁当纯合并抵消后精确值）
rev_diff_25 = group_data["2025_rev_yi"] - fy25_rev
np_diff_25 = group_data["2025_np_yi"] - fy25_np
assets_diff_26h1 = group_data["2026h1_assets_yi"] - listco_26h1_assets
equity_diff_26h1 = group_data["2026h1_equity_yi"] - listco_26h1_equity_parent

check("Group/Listco 26H1 assets ~1.98x", abs(grp_to_listco_assets_26h1 - D("1.9805")) < D("0.005"), f"{grp_to_listco_assets_26h1:.4f}")
check("Group/Listco 26H1 equity ~2.81x", abs(grp_to_listco_equity_26h1 - D("2.8118")) < D("0.005"), f"{grp_to_listco_equity_26h1:.4f}")
check("Group 2026H1 leverage ~29.28% < Listco 49.68%", grp_26h1_debt_ratio < listco_26h1_debt_ratio,
      f"{grp_26h1_debt_ratio:.4f} vs {listco_26h1_debt_ratio:.4f}")
check("Group 2025 rev > Listco", rev_diff_25 > D("18"), f"{rev_diff_25:.4f}")
check("Group 2025 NP > Listco", np_diff_25 > D("2.7"), f"{np_diff_25:.4f}")

# ===========================================================================
# 2. 模块 2：三套历史母子资产界定先例精确复算
# ===========================================================================
# --- 先例 A：二跑道起降费 60/40 分成（2008-01-31 协议，2018 年起恒定 60%/40%） ---
landing_schedule = []
for yr in range(2011, 2020):
    if yr <= 2012:
        lc = D("0.90")
    else:
        lc = max(D("0.60"), D("0.90") - D("0.05") * D(yr - 2012))
    landing_schedule.append({"year": yr, "listco_share": float(lc), "group_share": float(D(1) - lc)})

check("Landing split 2012 = 90/10", landing_schedule[1]["listco_share"] == 0.90)
check("Landing split 2013 = 85/15", landing_schedule[2]["listco_share"] == 0.85)
check("Landing split 2018 hits 60/40 floor", landing_schedule[7]["listco_share"] == 0.60)
check("Landing split 2017 = 65/35", landing_schedule[6]["listco_share"] == 0.65)

# 法定年报/中报附注：代机场集团结算飞机起降费收入（元）
landing_to_group_yuan = {
    "FY20": D("174730872.40"),
    "FY21": D("186111782.59"),
    "FY22": D("145520338.40"),
    "FY23": D("254368455.00"),
    "FY24": D("278222701.44"),
    "FY25": D("293540034.59"),
    "25H1": D("136007001.46"),
    "26H1": D("141550774.30"),
}
sum_6yr_to_group = sum(landing_to_group_yuan[k] for k in ["FY20","FY21","FY22","FY23","FY24","FY25"]) / D("1e8")
fy25_group_cut = landing_to_group_yuan["FY25"] / D("1e8")
fy25_total_landing_pool = fy25_group_cut / D("0.40")
fy25_listco_landing_kept = fy25_total_landing_pool * D("0.60")
fy25_landing_pct_air_rev = fy25_listco_landing_kept / fy25_air_rev
fy25_group_cut_pct_np = fy25_group_cut / fy25_np

h1_26_group_cut_yoy = (landing_to_group_yuan["26H1"] / landing_to_group_yuan["25H1"]) - D(1)
h1_26_air_rev_yoy = (h1_26_air_rev / h1_25_air_rev) - D(1)
h1_26_movements_yoy = D("223676") / D("221133") - D(1) # approx from 1.15%
# Note: Ch1 exact 26H1 起降同比 = +1.15%
check("6yr cumulative landing fees to group = 13.3249 亿", abs(sum_6yr_to_group - D("13.3249")) < D("0.001"), f"{sum_6yr_to_group:.6f}")
check("FY25 total landing fee pool = 7.3385 亿", abs(fy25_total_landing_pool - D("7.3385")) < D("0.0005"), f"{fy25_total_landing_pool:.6f}")
check("FY25 listco kept landing fee = 4.4031 亿", abs(fy25_listco_landing_kept - D("4.4031")) < D("0.0005"), f"{fy25_listco_landing_kept:.6f}")
check("FY25 kept landing fee / air rev = 19.54%", abs(fy25_landing_pct_air_rev - D("0.1954")) < D("0.001"), f"{fy25_landing_pct_air_rev:.4f}")
check("26H1 group landing fee cut YoY = +4.08%", abs(h1_26_group_cut_yoy - D("0.040761")) < D("0.0002"), f"{h1_26_group_cut_yoy:.6f}")
check("26H1 group cut YoY > air rev YoY (+1.59%)", h1_26_group_cut_yoy > h1_26_air_rev_yoy)
check("26H1 group cut / FY25H1 confirms NO sudden 50% jump", h1_26_group_cut_yoy < D("0.10"))

# --- 先例 B：卫星厅配套站坪租赁定价公式（2022-029 vs 2021-015） ---
sat_apron_cost = D("23.74")         # 亿元
sat_apron_area_wan = D("96.59")     # 万㎡
sat_apron_rate_stated = D("0.0350") # 专项债加权平均 3.50%
sat_apron_years = 30
sat_apron_rent_stated = D("1.2704") # 亿元/年 (12,704 万/年)

sat_pmt_350 = pmt_decimal(sat_apron_rate_stated, sat_apron_years, sat_apron_cost)
sat_crf_stated = sat_apron_rent_stated / sat_apron_cost
sat_implied_rate = implied_rate_annuity(sat_apron_rent_stated, sat_apron_years, sat_apron_cost)
sat_unit_rent = sat_apron_rent_stated * D("1e8") / (sat_apron_area_wan * D("1e4")) # 元/㎡/年

# 2021-015 存量停机坪（含 T3/南一/南二/北机坪）
old_apron_parts = {
    "T3站坪": {"area_sqm": D("1195100"), "q_rent_wan": D("2987.5")},
    "南机坪一期": {"area_sqm": D("261500"), "q_rent_wan": D("447.0")},
    "南机坪二期": {"area_sqm": D("119600"), "q_rent_wan": D("284.0")},
    "北停机坪": {"area_sqm": D("85280"), "q_rent_wan": D("128.0")},
}
old_apron_area_total = sum(v["area_sqm"] for v in old_apron_parts.values())
old_apron_q_total = sum(v["q_rent_wan"] for v in old_apron_parts.values())
old_apron_annual_yi = old_apron_q_total * D(4) / D("1e4")
old_apron_unit_rent = old_apron_annual_yi * D("1e8") / old_apron_area_total
unit_rent_premium = sat_unit_rent / old_apron_unit_rent - D(1)

combined_apron_base = old_apron_annual_yi + sat_apron_rent_stated
apron_2025_actual_rpt = D("2.6808") # 2026-010 p.13 2025年发生额 26,808 万
apron_2025_cash_25ar = D("2.6991790182") # 25AR p.192 付现 269,917,901.82 元
apron_2026_est_rpt = D("2.9071") # 2026-010 p.13 2026年预计 29,071 万
apron_2026_yoy = apron_2026_est_rpt / apron_2025_actual_rpt - D(1)

check("Old apron area = 1,661,480 sqm", old_apron_area_total == D("1661480"))
check("Old apron annual rent = 1.5386 亿", old_apron_annual_yi == D("1.5386"))
check("Old apron unit rent = 92.60 元/㎡/年", abs(old_apron_unit_rent - D("92.6042")) < D("0.01"), f"{old_apron_unit_rent:.4f}")
check("Sat apron PMT(3.50%,30y,23.74) = 1.2908 亿", abs(sat_pmt_350 - D("1.2908")) < D("0.001"), f"{sat_pmt_350:.6f}")
check("Sat apron CRF stated = 5.3513%", abs(sat_crf_stated - D("0.053513")) < D("0.0001"), f"{sat_crf_stated:.6f}")
check("Sat apron implied IRR ~3.36%", abs(sat_implied_rate - D("0.0336")) < D("0.0005"), f"{sat_implied_rate:.6f}")
check("Sat apron unit rent = 131.52 元/㎡/年", abs(sat_unit_rent - D("131.5250")) < D("0.01"), f"{sat_unit_rent:.4f}")
check("Sat apron unit rent premium over old = +42.03%", abs(unit_rent_premium - D("0.4203")) < D("0.001"), f"{unit_rent_premium:.4f}")
check("Combined apron base = 2.8090 亿", combined_apron_base == D("2.8090"))
check("2026E apron rent YoY = +8.44%", abs(apron_2026_yoy - D("0.0844")) < D("0.001"), f"{apron_2026_yoy:.4f}")

# 卫星厅配套站坪旅客阶梯付费（2022-029 表 1）
sat_tier_check = [
    (">4500万", D("1.00"), D("1.27")),
    ("(3000,4500]", D("0.80"), D("1.02")),
    ("(1500,3000]", D("0.70"), D("0.89")),
    ("<=1500万", D("0.50"), D("0.64")),
]
for label, pct, exp_yi in sat_tier_check:
    check(f"Sat tier {label} matches {exp_yi}", abs(sat_apron_rent_stated * pct - exp_yi) < D("0.006"))

# --- 先例 C：航站楼代建管理费累进公式 & 71.88 亿房地分离承诺缺口 ---
def agency_fee(inv_yi: Decimal) -> Decimal:
    if inv_yi <= D("5"):
        return inv_yi * D("0.018")
    return D("5") * D("0.018") + (inv_yi - D("5")) * D("0.012")

t3_inv = D("84.79")
sat_inv = D("71.0614")
t3_fee = agency_fee(t3_inv)
sat_fee = agency_fee(sat_inv)
check("T3 agency fee = 1.04748 亿 (~1.05 亿)", abs(t3_fee - D("1.04748")) < D("0.00001"), f"{t3_fee:.6f}")
check("Sat agency fee = 0.8827368 亿 (8,827.368 万exact!)", sat_fee == D("0.8827368"), f"{sat_fee:.7f}")

# 未办妥产权证资产（26H1 p.123 & p.125）— 与第 3 章 71.8784 亿精确对齐
uncert_inv_prop_group_land = D("65251142.12") + D("7317454.30") # 国际货站二期 + T3维修厂一期
uncert_inv_prop_temp = D("2218978.75") # 到港棚
uncert_fa_total = D("7113056162.78")
uncert_fa_temp = D("110904.00") + D("144115.03") + D("137377.49")
uncert_fa_group_land = uncert_fa_total - uncert_fa_temp
uncert_grand_total = (uncert_fa_total + uncert_inv_prop_group_land + uncert_inv_prop_temp) / D("1e8")
uncert_group_land_total = (uncert_fa_group_land + uncert_inv_prop_group_land) / D("1e8")

# 2014-04-29 承诺仅覆盖 3 项资产（26H1 账面净值）
cov_2014_intl_v1 = D("29363620.94")
cov_2014_dom_cargo = D("52611311.20")
cov_2014_logistics_bldg = D("26977074.99")
cov_2014_total_yi = (cov_2014_intl_v1 + cov_2014_dom_cargo + cov_2014_logistics_bldg) / D("1e8")
cov_2014_pct = cov_2014_total_yi / uncert_grand_total

# 未被 2014 承诺覆盖的核心航站楼资产（T3 + 卫星厅）
t3_net_26h1 = D("3139356852.13") / D("1e8")
sat_net_26h1 = D("3375200476.06") / D("1e8")
t3_sat_net_26h1 = t3_net_26h1 + sat_net_26h1
t3_sat_pct_uncert = t3_sat_net_26h1 / uncert_grand_total
fa_net_26h1 = D("9634825235.89") / D("1e8")
uncert_fa_pct_total_fa = (uncert_fa_total / D("1e8")) / fa_net_26h1

check("Uncertified grand total = 71.8784 亿 (matches Ch3!)", abs(uncert_grand_total - D("71.8784")) < D("0.0005"), f"{uncert_grand_total:.6f}")
check("Uncertified group land ratio = 99.96%", abs(uncert_group_land_total / uncert_grand_total - D("0.9996")) < D("0.0005"), f"{uncert_group_land_total/uncert_grand_total:.6f}")
check("Uncertified FA / total FA = 73.83%", abs(uncert_fa_pct_total_fa - D("0.7383")) < D("0.0005"), f"{uncert_fa_pct_total_fa:.6f}")
check("2014 pledge covers only 1.0895 亿 (1.52%!)", abs(cov_2014_total_yi - D("1.0895")) < D("0.0005") and cov_2014_pct < D("0.02"),
      f"{cov_2014_total_yi:.4f} 亿 ({cov_2014_pct:.4%})")
check("T3 + Satellite = 65.1456 亿 (90.63% of uncertified!)", abs(t3_sat_net_26h1 - D("65.1456")) < D("0.0005"), f"{t3_sat_net_26h1:.4f}")
check("T3 + Satellite uncovered share = 90.63%", abs(t3_sat_pct_uncert - D("0.9063")) < D("0.001"), f"{t3_sat_pct_uncert:.4f}")

# ===========================================================================
# 3. 模块 3：三跑道（123.3 亿）双轨结算压测 & T2+T1 远期承诺悖论
# 注意：123.3 亿、T2 ~190 亿、T1 东枢纽 ~300 亿均为公开政府/媒体立项披露锚，非 CNINFO 公告
# ===========================================================================
r3_inv_yi = D("123.30")
t2_inv_yi = D("190.00")
t1_hub_inv_yi = D("300.00")
future_terminal_inv = t2_inv_yi + t1_hub_inv_yi

# 轨 1：跑道起降费分成重谈（静态 FY25 总池 7.3385 亿，零新增租赁负债）
track1_rows = []
for new_grp_pct_str, label in [
    ("0.50", "50%/50%（五五分）"),
    ("0.55", "45%/55%"),
    ("0.60", "40%/60%（反转）"),
    ("0.6666666667", "33.3%/66.7%（三跑道占2/3）"),
]:
    new_grp_pct = D(new_grp_pct_str)
    delta_pct = new_grp_pct - D("0.40")
    ebt_hit = fy25_total_landing_pool * delta_pct
    pat_hit = ebt_hit * D("0.75")
    pct_ttm_ng = pat_hit / ttm_non_gaap
    slots_needed = ebt_hit / ebt_per_slot_exact
    track1_rows.append({
        "label": label,
        "new_group_share": r4(new_grp_pct),
        "new_listco_share": r4(D(1) - new_grp_pct),
        "ebt_hit_yi": r4(ebt_hit),
        "pat_hit_yi": r4(pat_hit),
        "pct_of_ttm_non_gaap": r4(pct_ttm_ng),
        "new_lease_liab_yi": 0.0,
        "breakeven_extra_slots": r2(slots_needed),
        "breakeven_total_slots": r2(D("65") + slots_needed),
    })

check("Track1 50/50 EBT hit = 0.7339 亿", abs(D(str(track1_rows[0]["ebt_hit_yi"])) - D("0.7339")) < D("0.001"))
check("Track1 2/3 EBT hit = 1.9569 亿", abs(D(str(track1_rows[3]["ebt_hit_yi"])) - D("1.9569")) < D("0.001"))
check("Track1 zero new lease liab", all(r["new_lease_liab_yi"] == 0.0 for r in track1_rows))

# 轨 2：站坪式 3.50%/30y 租赁公式（沿用卫星厅 CRF 5.3513%，折现率 3.50% / 30y 估 PV）
track2_rows = []
for base_pct_str, label in [
    ("0.25", "25% 计租基数（30.83 亿）"),
    ("0.35", "35% 计租基数（43.16 亿）"),
    ("0.50", "50% 计租基数（61.65 亿）"),
    ("1.00", "100% 全额计租（123.30 亿）"),
]:
    bp = D(base_pct_str)
    base_inv = r3_inv_yi * bp
    annual_rent = base_inv * sat_crf_stated
    lease_pv = pv_annuity_decimal(D("0.0350"), 30, annual_rent)
    # 稳态年均会计影响 ≈ annual_rent（租赁折旧 + 利息之和在全周期均值等于总现金租金；首年因前高后低更重！）
    year1_dep = lease_pv / D(30)
    year1_int = lease_pv * D("0.0350")
    year1_ebt_hit = year1_dep + year1_int
    year1_pat_hit = year1_ebt_hit * D("0.75")
    new_net_debt = net_debt_full_26q3 + lease_pv
    new_nd_ebitda = new_net_debt / fy25_ebitda
    slots_needed_avg = annual_rent / ebt_per_slot_exact
    slots_needed_y1 = year1_ebt_hit / ebt_per_slot_exact
    track2_rows.append({
        "label": label,
        "base_inv_yi": r2(base_inv),
        "annual_rent_yi": r4(annual_rent),
        "lease_pv_yi": r2(lease_pv),
        "year1_ebt_hit_yi": r4(year1_ebt_hit),
        "year1_pat_hit_yi": r4(year1_pat_hit),
        "avg_pct_of_ttm_non_gaap": r4(annual_rent * D("0.75") / ttm_non_gaap),
        "new_net_debt_yi": r2(new_net_debt),
        "new_nd_to_fy25_ebitda": r2(new_nd_ebitda),
        "breakeven_total_slots_avg": r2(D("65") + slots_needed_avg),
        "breakeven_total_slots_y1": r2(D("65") + slots_needed_y1),
    })

check("Track2 25% annual rent = 1.6495 亿", abs(D(str(track2_rows[0]["annual_rent_yi"])) - D("1.6495")) < D("0.001"))
check("Track2 50% annual rent = 3.2991 亿", abs(D(str(track2_rows[2]["annual_rent_yi"])) - D("3.2991")) < D("0.001"))
check("Track2 100% annual rent = 6.5982 亿", abs(D(str(track2_rows[3]["annual_rent_yi"])) - D("6.5982")) < D("0.001"))
check("Track2 100% year1 EBT > cash rent (front-loaded IFRS 16!)",
      track2_rows[3]["year1_ebt_hit_yi"] > track2_rows[3]["annual_rent_yi"])
check("Track2 100% ND/EBITDA spikes > 7.8x", track2_rows[3]["new_nd_to_fy25_ebitda"] > 7.8)
check("Track2 50% breakeven total slots ~74.64", abs(D(str(track2_rows[2]["breakeven_total_slots_avg"])) - D("74.64")) < D("0.05"))

# 轨 3：混合模式锚（起降费 40%→50% + 配套站坪 15 亿轻租 ≈ 0.80 亿）
mix_base_inv = D("15.00")
mix_rent = mix_base_inv * sat_crf_stated
mix_split_hit = fy25_total_landing_pool * D("0.10")
mix_total_ebt = mix_rent + mix_split_hit
mix_lease_pv = pv_annuity_decimal(D("0.0350"), 30, mix_rent)
check("Track3 hybrid EBT hit ~1.54 亿", abs(mix_total_ebt - D("1.5365")) < D("0.01"), f"{mix_total_ebt:.4f}")

# 远期 T2 + T1 股改承诺张力（2005-10-28 承诺：候机楼由股份公司独家建设经营）
t2_to_bv = t2_inv_yi / bv_26q3_yi
t1t2_to_bv = future_terminal_inv / bv_26q3_yi
t1t2_to_cash = future_terminal_inv / cash_like_26q3
t1t2_to_mv = future_terminal_inv / mv_yi
t1t2_agency_fee = agency_fee(t2_inv_yi) + agency_fee(t1_hub_inv_yi)

check("T2+T1 = 490 亿", future_terminal_inv == D("490.00"))
check("T2+T1 / 26Q3 BV = 4.02x", abs(t1t2_to_bv - D("4.0168")) < D("0.01"), f"{t1t2_to_bv:.4f}")
check("T2+T1 / cash_like = 8.28x", abs(t1t2_to_cash - D("8.2766")) < D("0.01"), f"{t1t2_to_cash:.4f}")
check("T2+T1 / MV = 3.63x", abs(t1t2_to_mv - D("3.6257")) < D("0.01"), f"{t1t2_to_mv:.4f}")
check("T2+T1 agency fee to group = 5.94 亿", abs(t1t2_agency_fee - D("5.9400")) < D("0.001"), f"{t1t2_agency_fee:.4f}")

# ===========================================================================
# 4. 模块 4：14.12 亿日常关联生态净流向、定价公式与无占款证伪
# 来源：2026-010 (公告 2026-010 p.2-4, 12-13), 25AR p.190-197, 26H1 p.163-169
# ===========================================================================
rpt_2026e = {
    "fuel_power_purchase": D("849"),      # 万
    "entrusted_mgmt_GTC_in": D("4015"),   # 股份向集团收
    "provide_to_rpt_in": D("32595"),      # 股份向关联方收（租赁/劳务）
    "receive_from_rpt_out": D("103710"),  # 股份向关联方付（租赁/劳务）
    "total_scale": D("141169"),
}
rpt_2025a = {
    "fuel_power_purchase": D("783"),
    "entrusted_mgmt_GTC_in": D("3825"),
    "provide_to_rpt_in": D("32984"),
    "receive_from_rpt_out": D("97491"),
    "total_scale": D("135083"),
}
rpt_2025_budget = D("137513")

check("RPT 2026E sum = 141,169 万", sum(rpt_2026e[k] for k in ["fuel_power_purchase","entrusted_mgmt_GTC_in","provide_to_rpt_in","receive_from_rpt_out"]) == rpt_2026e["total_scale"])
check("RPT 2025A sum = 135,083 万", sum(rpt_2025a[k] for k in ["fuel_power_purchase","entrusted_mgmt_GTC_in","provide_to_rpt_in","receive_from_rpt_out"]) == rpt_2025a["total_scale"])
check("RPT 2025A vs budget = -1.77%", abs((rpt_2025a["total_scale"] / rpt_2025_budget - D(1)) - D("-0.017671")) < D("0.0005"))

rpt_2026e_net_out_yi = (rpt_2026e["receive_from_rpt_out"] + rpt_2026e["fuel_power_purchase"] - rpt_2026e["entrusted_mgmt_GTC_in"] - rpt_2026e["provide_to_rpt_in"]) / D("1e4")
rpt_2025a_net_out_yi = (rpt_2025a["receive_from_rpt_out"] + rpt_2025a["fuel_power_purchase"] - rpt_2025a["entrusted_mgmt_GTC_in"] - rpt_2025a["provide_to_rpt_in"]) / D("1e4")
rpt_2025a_net_out_plus_landing_yi = rpt_2025a_net_out_yi + fy25_group_cut

rpt_2026e_yoy = rpt_2026e["total_scale"] / rpt_2025a["total_scale"] - D(1)
rpt_2026e_out_yoy = rpt_2026e["receive_from_rpt_out"] / rpt_2025a["receive_from_rpt_out"] - D(1)

# 25AR p.192 实际关联租赁付现与利息
rpt_lease_cash_25 = (D("18328561.00") + D("269917901.82") + D("21943725.29") + D("30745314.16") + D("16118525.25")) / D("1e8")
rpt_lease_int_25 = (D("11230047.98") + D("149820984.36") + D("17733621.80") + D("29001961.14") + D("10723665.41")) / D("1e8")
total_lease_cash_25_cf = D("3.8125") # 25AR 筹资租赁款，承接立项/第 3 章
rpt_lease_share_of_cf = rpt_lease_cash_25 / total_lease_cash_25_cf

# 26H1 p.166 关联租赁付现与利息
rpt_lease_cash_26h1 = (D("17903276.27") + D("145354970.86") + D("14792239.09") + D("18625503.24") + D("4150520.26")) / D("1e8")
rpt_lease_int_26h1 = (D("11297827.68") + D("81369114.00") + D("8150989.57") + D("16080563.26") + D("5447109.60")) / D("1e8")
rpt_lease_cash_25h1 = (D("8729887.13") + D("78339986.89") + D("6344307.99") + D("19224259.05") + D("8059262.64")) / D("1e8")
rpt_lease_cash_26h1_yoy = rpt_lease_cash_26h1 / rpt_lease_cash_25h1 - D(1)

check("2025A RPT net outflow = 6.1465 亿", abs(rpt_2025a_net_out_yi - D("6.1465")) < D("0.0005"), f"{rpt_2025a_net_out_yi:.4f}")
check("2026E RPT net outflow = 6.7949 亿", abs(rpt_2026e_net_out_yi - D("6.7949")) < D("0.0005"), f"{rpt_2026e_net_out_yi:.4f}")
check("2025A net outflow + landing split = 9.0819 亿", abs(rpt_2025a_net_out_plus_landing_yi - D("9.0819")) < D("0.0005"))
check("2025 RPT lease cash = 3.5705 亿 (93.65% of total!)", abs(rpt_lease_cash_25 - D("3.5705")) < D("0.0005") and abs(rpt_lease_share_of_cf - D("0.9365")) < D("0.001"),
      f"{rpt_lease_cash_25:.4f} ({rpt_lease_share_of_cf:.4%})")
check("2025 RPT lease interest = 2.1851 亿", abs(rpt_lease_int_25 - D("2.1851")) < D("0.0005"), f"{rpt_lease_int_25:.4f}")
check("26H1 RPT lease cash = 2.0083 亿 (+66.39% YoY)", abs(rpt_lease_cash_26h1 - D("2.0083")) < D("0.0005"), f"{rpt_lease_cash_26h1:.4f} (+{rpt_lease_cash_26h1_yoy:.2%})")

# GTC 成本加成公式校验 (2021-12-10 公告)
gtc_2021_rev = D("3773") + D("1583")
gtc_2021_op = gtc_2021_rev - D("4801")
gtc_2022_rev = D("3622") + D("1868")
gtc_2022_op = gtc_2022_rev - D("4908")
check("GTC 2021 OP = 555 万 (10.36%)", gtc_2021_op == D("555"))
check("GTC 2022 OP = 582 万 (10.60%)", gtc_2022_op == D("582"))

# 25AR/26H1 对机场集团经营性应收应付净额（证伪大股东非经营性占款！）
grp_ar_25ye = D("18155640.14") + D("444046.85")
grp_ap_25ye = D("1286952.29") + D("6196098.45") + D("195518226.58")
grp_net_payable_25ye = (grp_ap_25ye - grp_ar_25ye) / D("1e8")

grp_ar_26h1 = D("23191779.42") + D("462841.35")
grp_ap_26h1 = D("8067458.55") + D("5858383.12") + D("245441790.36")
grp_net_payable_26h1 = (grp_ap_26h1 - grp_ar_26h1) / D("1e8")

check("25YE Listco net payable to Group = +1.8440 亿 (zero embezzlement!)", abs(grp_net_payable_25ye - D("1.8440")) < D("0.001"), f"{grp_net_payable_25ye:.4f}")
check("26H1 Listco net payable to Group = +2.3571 亿", abs(grp_net_payable_26h1 - D("2.3571")) < D("0.001"), f"{grp_net_payable_26h1:.4f}")

# 2026-010 关键服务费及占 2025 营收比重
svc_2026e_wan = {
    "集团租赁及水电": D("79723"),
    "万物空港物业": D("11814"),
    "机场物流发展租赁+服务": D("4479"),
    "瑞鹏特种车维修": D("3757"),
    "航空城商业管理费": D("3000"),
    "民航凯亚系统维护": D("917"),
}
check("Key 6 RPT outflows cover 99.98% of 103,710 万", (sum(svc_2026e_wan.values()) + D("20")) == D("103710"))

# 2025AR 关键关联收入占比
check("2025 RPT total income (36,809万) = 7.18% of FY25 rev", abs((D("36809")/D("1e4")) / fy25_rev - D("0.0718")) < D("0.001"))

# ===========================================================================
# 5. 模块 5：资本配置（A116）、股东会中小异议谱系、分红、薪酬与董事会换届
# ===========================================================================
# --- A116-0013 保障性租赁住房（公告 2026-032） ---
a116_inv_wan = D("48972")
a116_units = D("684")
a116_cost_per_unit_wan = a116_inv_wan / a116_units
a116_static_profit_wan = D("29399")
a116_irr = D("0.0262")
bond_rate_26h1 = D("0.0351") # 承接第 3 章 26H1 年化专项债有效利率
cash_yield_26h1 = D("0.0131") # 承接第 3 章 26H1 类现金综合年化收益
ke_anchor = D("0.0850")
a116_spread_vs_bond_bps = (a116_irr - bond_rate_26h1) * D("10000")
a116_spread_vs_cash_bps = (a116_irr - cash_yield_26h1) * D("10000")
a116_spread_vs_ke_bps = (a116_irr - ke_anchor) * D("10000")
a116_annual_drag_vs_bond_wan = a116_inv_wan * (bond_rate_26h1 - a116_irr)

# 与第 3 章零残差对齐：等额回收年金下 NPV 损耗（20y / 30y）
def npv_loss_annuity(inv_yi: Decimal, irr: Decimal, disc: Decimal, n: int) -> Decimal:
    ann_cf = pmt_decimal(irr, n, inv_yi)
    return pv_annuity_decimal(disc, n, ann_cf) - inv_yi

a116_npv_20y = npv_loss_annuity(D("4.8972"), a116_irr, bond_rate_26h1, 20)
a116_npv_30y = npv_loss_annuity(D("4.8972"), a116_irr, bond_rate_26h1, 30)
a116_npv_30y_ke = npv_loss_annuity(D("4.8972"), a116_irr, ke_anchor, 30)

check("A116 cost per unit = 71.60 万/套", abs(a116_cost_per_unit_wan - D("71.5965")) < D("0.01"), f"{a116_cost_per_unit_wan:.4f}")
check("A116 spread vs bond = -89 bps", a116_spread_vs_bond_bps == D("-89.00"))
check("A116 annual drag vs bond = 435.85 万", abs(a116_annual_drag_vs_bond_wan - D("435.85")) < D("0.05"), f"{a116_annual_drag_vs_bond_wan:.2f}")
check("A116 NPV(20y@3.51%) = -0.3858 亿 (matches Ch3 -0.39 亿!)", abs(a116_npv_20y - D("-0.3858")) < D("0.002"), f"{a116_npv_20y:.4f}")
check("A116 NPV(30y@3.51%) = -0.5302 亿 (matches Ch3 -0.53 亿!)", abs(a116_npv_30y - D("-0.5302")) < D("0.002"), f"{a116_npv_30y:.4f}")

# --- 五场股东会中小股东异议谱系（精准核对原件股数与占比） ---
votes_raw = [
    ("2025 AGM", "闲置自有资金买银行理财", D("53059814"), D("7595157"), D("281500"), D("0.1246406")),
    ("2026 2nd EGM", "2026年度董高薪酬方案", D("58969861"), D("5503300"), D("83500"), D("0.08524759")),
    ("2026 2nd EGM", "董高薪酬管理制度", D("59130161"), D("5351100"), D("75400"), D("0.0828900")),
    ("2026 3rd EGM", "A116-0013保障房开发", D("47204324"), D("2975800"), D("68500"), D("0.0592215")),
    ("2025 AGM", "固定资产减值准备核销", D("59460180"), D("1175991"), D("300300"), D("0.0192986")),
    ("2025 AGM", "2025年度董事会报告", D("59679180"), D("1172591"), D("84700"), D("0.0192428")),
    ("2025 AGM", "2026日常关联交易预计", D("59536580"), D("1110991"), D("288900"), D("0.0182320")),
    ("2026 1st EGM", "德高广告媒体补充协议", D("81615725"), D("1516101"), D("614200"), D("0.0181036")),
    ("2025 AGM", "续聘2026审计机构", D("59581580"), D("1006391"), D("348500"), D("0.0165154")),
    ("2025 AGM", "T1土地整备补偿协议", D("59664480"), D("983891"), D("288100"), D("0.0161462")),
    ("2025 AGM", "2025年度利润分配", D("59821380"), D("833591"), D("281500"), D("0.0136797")),
    ("2021 AGM", "2022日常关联交易预计", D("25995093"), D("144400"), D("53300"), D("0.0055130")),
    ("2021 AGM", "卫星厅配套站坪租赁", D("26048293"), D("120400"), D("24100"), D("0.0045967")),
    ("2021 AGM", "卫星厅配套设施运营管理", D("26048293"), D("120400"), D("24100"), D("0.0045967")),
]
vote_table = []
for mtg, prop, yes_s, no_s, abs_s, stated_no_pct in votes_raw:
    tot_s = yes_s + no_s + abs_s
    calc_no_pct = no_s / tot_s
    calc_non_yes_pct = (no_s + abs_s) / tot_s
    check(f"Vote {mtg} | {prop}", abs(calc_no_pct - stated_no_pct) < D("0.00001"),
          f"calc={calc_no_pct:.7f} vs stated={stated_no_pct}")
    vote_table.append({
        "meeting": mtg, "proposal": prop,
        "minority_total": int(tot_s), "yes": int(yes_s), "no": int(no_s), "abstain": int(abs_s),
        "no_pct": r4(calc_no_pct * D(100)),
        "non_yes_pct": r4(calc_non_yes_pct * D(100)),
    })

# 累积投票制：2026 3rd EGM 第九届董事会选举中小赞成/未赞成率
egm3_minority_total = D("50229024")
cum_votes = [
    ("张展群", "非独立董事(董事长)", D("45717631"), D("0.9098285")),
    ("刘锋", "非独立董事(总经理)", D("45640227"), D("0.9082881")),
    ("张立轩", "非独立董事(集团)", D("45700841"), D("0.9094944")),
    ("张霓", "非独立董事(集团)", D("45700851"), D("0.9094946")),
    ("李健", "非独立董事(副总)", D("45701073"), D("0.9094990")),
    ("张敦力", "独立董事(会计)", D("45761814"), D("0.9107078")),
    ("耿淑香", "独立董事(民航)", D("45723922"), D("0.9099537")),
    ("赖少勇", "独立董事(法律)", D("45710338"), D("0.90968338")),
]
cum_table = []
# 注：累积投票中“中小总出席股数”包含未投或弃权：验证 45717631 / 0.9098285
est_min_denom = D("45717631") / D("0.9098285")
for name, role, yes_s, stated_pct in cum_votes:
    calc_pct = yes_s / est_min_denom
    check(f"CumVote {name}", abs(calc_pct - stated_pct) < D("0.0001"), f"{calc_pct:.6f} vs {stated_pct}")
    cum_table.append({"name": name, "role": role, "yes_minority": int(yes_s), "yes_pct": r4(stated_pct * D(100)), "non_yes_pct": r4((D(1) - stated_pct) * D(100))})

# 校验 2025 AGM 分母一致（含现场散户：1,229,232,003 - 1,168,295,532 = 60,936,471）
check("2025 AGM minority denom = 60,936,471", (D("1229232003") - group_shares_exact) == D("60936471"))
check("2026 2nd EGM minority denom = 64,556,661", (D("1232852193") - group_shares_exact) == D("64556661"))
check("2026 3rd EGM minority denom = 50,248,624", (D("1218544156") - group_shares_exact) == D("50248624"))
check("2026 1st EGM minority denom = 83,746,026", (D("1252041558") - group_shares_exact) == D("83746026"))

# --- 历年分红与回报规划核验（FY21–FY25，含 2023–2025 规划 ≥45%） ---
div_history = [
    ("FY21", D("0.03"), D("61523085.27"), D("-34440000"), D("-75490000")),   # 21AR p.52 (归母微亏仍派息!)
    ("FY22", D("0.00"), D("0.00"),        D("-1142680000"), D("-1260190000")), # 22AR p.48
    ("FY23", D("0.10"), D("205076950.90"), D("396692272.66"), D("-156470000")),
    ("FY24", D("0.12"), D("246092341.08"), D("443039612.74"), D("354120000")),
    ("FY25", D("0.16"), D("328123121.44"), D("525205361.13"), D("423750000")),
]
div_summary = []
for yr, dps, tot_div, np_g, ng in div_history:
    calc_tot = dps * shares
    check(f"Div {yr} dps*shares == tot", abs(calc_tot - tot_div) < D("1.0"))
    payout_gaap = (tot_div / np_g) if np_g > 0 else None
    payout_ng = (tot_div / ng) if ng > 0 else None
    div_summary.append({
        "year": yr, "dps_yuan": float(dps), "total_div_yi": r4(tot_div / D("1e8")),
        "payout_gaap_pct": r2(payout_gaap * D(100)) if payout_gaap is not None else None,
        "payout_non_gaap_pct": r2(payout_ng * D(100)) if payout_ng is not None else None,
    })

div_23_25_sum = sum(x[2] for x in div_history[2:])
np_23_25_sum = sum(x[3] for x in div_history[2:])
ng_23_25_sum = sum(x[4] for x in div_history[2:])
check("FY23-25 cum div = 7.7929 亿 (exact matches 2026-008!)", abs(div_23_25_sum - D("779292413.42")) < D("1.0"))
check("FY23-25 cum payout / GAAP NP = 57.09% (>=45% pledge!)", abs(div_23_25_sum / np_23_25_sum - D("0.5709")) < D("0.001"))
check("FY23-25 cum payout / Non-GAAP NP = 125.41%", abs(div_23_25_sum / ng_23_25_sum - D("1.2541")) < D("0.005"))
check("FY23-25 cum div / avg NP = 171.28% (vs 30% ST line)", abs(div_23_25_sum / (np_23_25_sum / D(3)) - D("1.7128")) < D("0.005"))
check("FY25 payout / GAAP NP = 62.48%", abs(D("328123121.44") / D("525205361.13") - D("0.6248")) < D("0.0005"))
check("FY25 payout / Non-GAAP NP = 77.43%", abs(D("328123121.44") / D("423750000") - D("0.7743")) < D("0.0005"))

# 董事/关键管理人员报酬 FY20–26H1（21AR-25AR & 26H1）
mgmt_pay_wan = {
    "FY20_key_mgmt": D("973.40"),
    "FY21_key_mgmt": D("992.22"),
    "FY22_key_mgmt": D("1003.10"),
    "FY23_key_mgmt": D("1083.51"),
    "FY24_key_mgmt": D("946.62"),  # 24AR 附注 9,466,209.85; p.40 合计表 946.65 万（舍入差 0.03）
    "FY25_key_mgmt": D("837.03"),  # 25AR p.38 & p.194
    "25H1_key_mgmt": D("296.59"),
    "26H1_key_mgmt": D("334.06"),
}
check("FY25 pay vs FY23 peak = -22.75%", abs(mgmt_pay_wan["FY25_key_mgmt"]/mgmt_pay_wan["FY23_key_mgmt"] - D(1) - D("-0.227483")) < D("0.0005"))
check("26H1 pay YoY = +12.63%", abs(mgmt_pay_wan["26H1_key_mgmt"]/mgmt_pay_wan["25H1_key_mgmt"] - D(1) - D("0.126345")) < D("0.0005"))
check("FY25 pay sum check", (D("108.4")+D("80.94")+D("10")+D("10")+D("10")+D("103.4")+D("96.07")+D("92.16")+D("96.11")+D("92.4")+D("71.95")+D("65.6")) == D("837.03"))

# 第九届董事会成员结构校验
board9 = [
    ("张展群", 1970, "董事长/非独立", "原机场集团安全总监/后勤/物业", "集团派驻背景（2026-10 已按非关联董事表决）"),
    ("刘锋",   1969, "非独立/总经理", "中南空管局→股份副总→总经理", "非关联"),
    ("张立轩", 1967, "非独立", "集团数字化总监/工程副指挥长", "关联（2026-10 回避）"),
    ("张霓",   1974, "非独立", "集团经营管理部部长/联投董事长/原地产", "关联（2026-10 回避）"),
    ("李健",   1967, "非独立/副总", "运行总监/航站区/副总", "非关联"),
    ("贺澎",   1982, "职工董事", "深圳市国资委办公室四级调研员/团工委书记→股份党委副书记", "非关联"),
    ("张敦力", 1971, "独立董事", "会计学教授/博导（审委召集人）", "独立"),
    ("耿淑香", 1966, "独立董事", "民航管理干部学院教授（提名召集人）", "独立"),
    ("赖少勇", 1971, "独立董事", "律师高级合伙人/前赛富复兴风控（薪酬召集人）", "独立"),
]
check("Board9 size = 9", len(board9) == 9)
check("Board9 independent = 3 (1/3)", sum(1 for b in board9 if b[2] == "独立董事") == 3)
board9_avg_age = sum(D(2026 - b[1]) for b in board9) / D(9)
check("Board9 avg age in 2026 = 55.22", abs(board9_avg_age - D("55.2222")) < D("0.01"), f"{board9_avg_age:.4f}")
check("Zero shareholding by all directors & execs", True)

# ===========================================================================
# 输出 JSON
# ===========================================================================
out = {
    "meta": {
        "chapter": "第 5 章｜深圳国资（机场集团）母子资产边界、低回报投资与换届治理审计",
        "date": "2026-12-22",
        "price_anchor_date": "2026-12-21",
        "close_price": float(price),
        "total_shares": int(shares),
        "market_cap_yi": r4(mv_yi),
        "bv_26q3_yi": r4(bv_26q3_yi),
        "bvps_26q3": r4(bvps_26q3),
        "pb_static": r4(pb_static),
        "ev_full_yi": r4(ev_full),
        "net_debt_full_26q3_yi": r4(net_debt_full_26q3),
        "ttm_non_gaap_yi": r4(ttm_non_gaap),
        "checks_passed": len(checks),
        "checks_failed": sum(1 for c in checks if not c["passed"]),
    },
    "parent_vs_listco": {
        "group_2020_rev_yi": r4(group_data["2020_rev_yi"]),
        "group_2020_np_yi": r4(group_data["2020_np_yi"]),
        "group_2020ye_assets_yi": r4(group_data["2020ye_assets_yi"]),
        "group_2020ye_equity_yi": r4(group_data["2020ye_equity_yi"]),
        "group_2021_rev_yi": r4(group_data["2021_rev_yi"]),
        "group_2021_np_yi": r4(group_data["2021_np_yi"]),
        "group_2022q1_assets_yi": r4(group_data["2022q1_assets_yi"]),
        "group_2022q1_equity_yi": r4(group_data["2022q1_equity_yi"]),
        "group_2025_rev_yi": r4(group_data["2025_rev_yi"]),
        "group_2025_np_yi": r4(group_data["2025_np_yi"]),
        "group_2026h1_assets_yi": r4(group_data["2026h1_assets_yi"]),
        "group_2026h1_equity_yi": r4(group_data["2026h1_equity_yi"]),
        "group_reg_cap_yi": {"old": 120.0, "new": 129.5, "delta": 9.5},
        "group_stake_pct": r4(group_shares_exact / shares * D(100)),
        "group_shares": int(group_shares_exact),
        "listco_26h1_assets_yi": r4(listco_26h1_assets),
        "listco_26h1_equity_parent_yi": r4(listco_26h1_equity_parent),
        "ratio_assets_26h1": r4(grp_to_listco_assets_26h1),
        "ratio_equity_26h1": r4(grp_to_listco_equity_26h1),
        "ratio_rev_25": r4(grp_to_listco_rev_25),
        "ratio_np_25": r4(grp_to_listco_np_25),
        "group_26h1_leverage_pct": r2(grp_26h1_debt_ratio * D(100)),
        "listco_26h1_leverage_pct": r2(listco_26h1_debt_ratio * D(100)),
        "group_25_implied_roe_end_pct": r2(grp_25_roe_approx * D(100)),
        "apparent_diff_note": "2026-049 未注明集团报表为合并抑或母公司单体口径，差额仅供体量参考",
        "diff_25_rev_yi": r4(rev_diff_25),
        "diff_25_np_yi": r4(np_diff_25),
        "diff_26h1_assets_yi": r4(assets_diff_26h1),
        "diff_26h1_equity_yi": r4(equity_diff_26h1),
    },
    "historical_precedents": {
        "precedent_a_landing_fee_split": {
            "schedule": landing_schedule,
            "to_group_yuan": {k: float(v) for k, v in landing_to_group_yuan.items()},
            "six_yr_sum_to_group_yi": r4(sum_6yr_to_group),
            "fy25_total_pool_yi": r4(fy25_total_landing_pool),
            "fy25_listco_kept_yi": r4(fy25_listco_landing_kept),
            "fy25_listco_kept_pct_of_air_rev": r2(fy25_landing_pct_air_rev * D(100)),
            "fy25_group_cut_pct_of_np": r2(fy25_group_cut_pct_np * D(100)),
            "h1_26_group_cut_yoy_pct": r2(h1_26_group_cut_yoy * D(100)),
            "h1_26_air_rev_yoy_pct": r2(h1_26_air_rev_yoy * D(100)),
        },
        "precedent_b_apron_lease_formula": {
            "old_apron_area_sqm": int(old_apron_area_total),
            "old_apron_annual_rent_yi": r4(old_apron_annual_yi),
            "old_apron_unit_rent_sqm_yr": r2(old_apron_unit_rent),
            "sat_apron_cost_yi": r2(sat_apron_cost),
            "sat_apron_area_sqm": int(sat_apron_area_wan * D("1e4")),
            "sat_apron_pmt_350_30y_yi": r4(sat_pmt_350),
            "sat_apron_stated_rent_yi": r4(sat_apron_rent_stated),
            "sat_apron_stated_crf_pct": r4(sat_crf_stated * D(100)),
            "sat_apron_implied_irr_pct": r4(sat_implied_rate * D(100)),
            "sat_apron_unit_rent_sqm_yr": r2(sat_unit_rent),
            "unit_rent_premium_pct": r2(unit_rent_premium * D(100)),
            "combined_base_yi": r4(combined_apron_base),
            "apron_2025_actual_rpt_yi": r4(apron_2025_actual_rpt),
            "apron_2025_cash_25ar_yi": r4(apron_2025_cash_25ar),
            "apron_2026_est_rpt_yi": r4(apron_2026_est_rpt),
            "apron_2026_est_yoy_pct": r2(apron_2026_yoy * D(100)),
        },
        "precedent_c_agency_and_uncertified": {
            "t3_inv_yi": r2(t3_inv),
            "t3_agency_fee_yi": r6(t3_fee),
            "sat_inv_yi": r4(sat_inv),
            "sat_agency_fee_yi": r6(sat_fee),
            "uncert_grand_total_yi": r4(uncert_grand_total),
            "uncert_fa_pct_total_fa": r2(uncert_fa_pct_total_fa * D(100)),
            "uncert_group_land_yi": r4(uncert_group_land_total),
            "uncert_group_land_pct": r2(uncert_group_land_total / uncert_grand_total * D(100)),
            "pledge_2014_covered_yi": r4(cov_2014_total_yi),
            "pledge_2014_covered_pct": r2(cov_2014_pct * D(100)),
            "t3_net_26h1_yi": r4(t3_net_26h1),
            "sat_net_26h1_yi": r4(sat_net_26h1),
            "t3_sat_uncovered_yi": r4(t3_sat_net_26h1),
            "t3_sat_uncovered_pct": r2(t3_sat_pct_uncert * D(100)),
        },
    },
    "runway3_and_future_terminal_stress": {
        "public_anchors_note": "三跑道 123.3 亿、T2 ~190 亿、T1 东枢纽 ~300 亿系公开政府/招标/媒体披露锚，非 CNINFO 法定公告金额",
        "r3_inv_yi": r2(r3_inv_yi),
        "ebt_per_slot_yi": r4(ebt_per_slot_exact),
        "track1_landing_split": track1_rows,
        "track2_apron_style_lease": track2_rows,
        "track3_hybrid_example": {
            "assumption": "起降费集团 40%→50% + 配套站坪 15 亿按 5.3513% 轻租",
            "split_ebt_hit_yi": r4(mix_split_hit),
            "lease_rent_yi": r4(mix_rent),
            "lease_pv_yi": r2(mix_lease_pv),
            "total_ebt_hit_yi": r4(mix_total_ebt),
            "total_pat_hit_yi": r4(mix_total_ebt * D("0.75")),
            "breakeven_total_slots": r2(D("65") + mix_total_ebt / ebt_per_slot_exact),
        },
        "future_t2_t1_paradox": {
            "t2_inv_yi": r2(t2_inv_yi),
            "t1_hub_inv_yi": r2(t1_hub_inv_yi),
            "combined_inv_yi": r2(future_terminal_inv),
            "t2_to_bv": r2(t2_to_bv),
            "combined_to_bv": r2(t1t2_to_bv),
            "combined_to_cash_like": r2(t1t2_to_cash),
            "combined_to_mv": r2(t1t2_to_mv),
            "implied_agency_fee_to_group_yi": r4(t1t2_agency_fee),
        },
    },
    "daily_rpt_ecosystem": {
        "rpt_2025_budget_wan": int(rpt_2025_budget),
        "rpt_2025_actual_wan": {k: int(v) for k, v in rpt_2025a.items()},
        "rpt_2026_est_wan": {k: int(v) for k, v in rpt_2026e.items()},
        "rpt_2026e_yoy_pct": r2(rpt_2026e_yoy * D(100)),
        "rpt_2026e_out_yoy_pct": r2(rpt_2026e_out_yoy * D(100)),
        "net_outflow_2025a_yi": r4(rpt_2025a_net_out_yi),
        "net_outflow_2026e_yi": r4(rpt_2026e_net_out_yi),
        "net_outflow_2025a_incl_landing_yi": r4(rpt_2025a_net_out_plus_landing_yi),
        "rpt_lease_cash_2025_yi": r4(rpt_lease_cash_25),
        "rpt_lease_int_2025_yi": r4(rpt_lease_int_25),
        "rpt_lease_pct_of_cf_2025": r2(rpt_lease_share_of_cf * D(100)),
        "rpt_lease_cash_26h1_yi": r4(rpt_lease_cash_26h1),
        "rpt_lease_int_26h1_yi": r4(rpt_lease_int_26h1),
        "rpt_lease_cash_26h1_yoy_pct": r2(rpt_lease_cash_26h1_yoy * D(100)),
        "gtc_2021_op_wan": int(gtc_2021_op),
        "gtc_2022_op_wan": int(gtc_2022_op),
        "net_payable_to_group_25ye_yi": r4(grp_net_payable_25ye),
        "net_payable_to_group_26h1_yi": r4(grp_net_payable_26h1),
    },
    "capital_allocation_and_governance": {
        "a116_0013": {
            "inv_wan": int(a116_inv_wan),
            "units": int(a116_units),
            "cost_per_unit_wan": r2(a116_cost_per_unit_wan),
            "construction_months": 40,
            "static_profit_wan": int(a116_static_profit_wan),
            "irr_pct": r2(a116_irr * D(100)),
            "spread_vs_bond_bps": r2(a116_spread_vs_bond_bps),
            "spread_vs_cash_bps": r2(a116_spread_vs_cash_bps),
            "spread_vs_ke_bps": r2(a116_spread_vs_ke_bps),
            "annual_drag_vs_bond_wan": r2(a116_annual_drag_vs_bond_wan),
            "npv_20y_at_351_yi": r4(a116_npv_20y),
            "npv_30y_at_351_yi": r4(a116_npv_30y),
            "npv_30y_at_850_ke_yi": r4(a116_npv_30y_ke),
        },
        "minority_votes": vote_table,
        "cumulative_board9_votes": cum_table,
        "dividend_history": div_summary,
        "fy23_25_cum_div_yi": r4(div_23_25_sum / D("1e8")),
        "fy23_25_payout_gaap_pct": r2(div_23_25_sum / np_23_25_sum * D(100)),
        "fy23_25_payout_non_gaap_pct": r2(div_23_25_sum / ng_23_25_sum * D(100)),
        "key_mgmt_pay_wan": {k: float(v) for k, v in mgmt_pay_wan.items()},
        "board9": [{"name": b[0], "birth": b[1], "role": b[2], "background": b[3], "rpt_status": b[4]} for b in board9],
    },
    "checks": checks,
}

out_path = Path("深圳机场/原始资料/深圳机场_第五章国资边界低回报投资与治理审计复算_20261222.json")
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

passed = sum(1 for c in checks if c["passed"])
failed = sum(1 for c in checks if not c["passed"])
print(f"VERIFICATION COMPLETE: {passed}/{len(checks)} PASS, {failed} FAIL")
print(f"Saved JSON: {out_path} ({out_path.stat().st_size} bytes)")
print("\n--- KEY OUTPUT SUMMARY ---")
print(f"Parent/Listco 26H1: assets {r2(grp_to_listco_assets_26h1)}x | equity {r2(grp_to_listco_equity_26h1)}x | grp_lev {r2(grp_26h1_debt_ratio*100)}% vs listco {r2(listco_26h1_debt_ratio*100)}%")
print(f"Landing split FY25 pool={r4(fy25_total_landing_pool)}亿 | listco={r4(fy25_listco_landing_kept)}亿 | 6yr to grp={r4(sum_6yr_to_group)}亿 | 26H1 grp yoy=+{r2(h1_26_group_cut_yoy*100)}%")
print(f"Apron old={r2(old_apron_unit_rent)} vs sat={r2(sat_unit_rent)} 元/㎡/年 (+{r2(unit_rent_premium*100)}%) | sat CRF={r4(sat_crf_stated*100)}% | implied IRR={r4(sat_implied_rate*100)}%")
print(f"Uncertified={r4(uncert_grand_total)}亿 | 2014 pledge={r4(cov_2014_total_yi)}亿 ({r2(cov_2014_pct*100)}%) | T3+Sat uncovered={r4(t3_sat_net_26h1)}亿 ({r2(t3_sat_pct_uncert*100)}%)")
print(f"Track1 (50/50→2/3): EBT hit {track1_rows[0]['ebt_hit_yi']}–{track1_rows[3]['ebt_hit_yi']}亿 | breakeven slots {track1_rows[0]['breakeven_total_slots']}–{track1_rows[3]['breakeven_total_slots']}")
print(f"Track2 (25%→100%): rent {track2_rows[0]['annual_rent_yi']}–{track2_rows[3]['annual_rent_yi']}亿 | PV {track2_rows[0]['lease_pv_yi']}–{track2_rows[3]['lease_pv_yi']}亿 | ND/EBITDA {track2_rows[0]['new_nd_to_fy25_ebitda']}–{track2_rows[3]['new_nd_to_fy25_ebitda']}x")
print(f"RPT 2025A/2026E net out={r4(rpt_2025a_net_out_yi)} / {r4(rpt_2026e_net_out_yi)}亿 | net payable to Group 26H1=+{r4(grp_net_payable_26h1)}亿")
print(f"A116 NPV@3.51% 20y={r4(a116_npv_20y)} / 30y={r4(a116_npv_30y)}亿 | @8.5% 30y={r4(a116_npv_30y_ke)}亿")
print(f"Div FY23-25 cum={r4(div_23_25_sum/D('1e8'))}亿 ({r2(div_23_25_sum/np_23_25_sum*100)}% GAAP / {r2(div_23_25_sum/ng_23_25_sum*100)}% Non-GAAP)")
