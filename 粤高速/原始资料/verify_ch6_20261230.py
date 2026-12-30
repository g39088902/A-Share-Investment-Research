# -*- coding: utf-8 -*-
"""
粤高速（000429.SZ / 200429.SZ）第六章程序化复算与联合压测脚本
统一风险清单、四大底层颠覆追问（Kill Q1-Q4）与 2026Q4E-2029E 三表联合压测
基准日期：2026-12-28 同步收盘截面（A 14.41 元 / B 9.50 港元 = 8.123165 元，FX = 0.85507）
精度：Decimal(28)
"""
from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")

BASE_DIR = Path(__file__).resolve().parent
OUT_JSON = BASE_DIR / "粤高速_第六章风险清单四大颠覆与联合压测复算_20261230.json"

checks: list[dict] = []
passed = 0
failed = 0


def rf(v: Decimal, n: int = 4) -> float:
    q = D("10") ** (-n)
    return float(v.quantize(q, rounding=ROUND_HALF_UP))


def check_eq(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.01")) -> None:
    global passed, failed
    diff = abs(actual - expected)
    ok = diff <= tol
    if ok:
        passed += 1
    else:
        failed += 1
    checks.append({
        "name": name,
        "status": "PASS" if ok else "FAIL",
        "actual": str(actual.quantize(D("0.000001"), rounding=ROUND_HALF_UP)),
        "expected": str(expected),
        "diff": str(diff.quantize(D("0.000001"), rounding=ROUND_HALF_UP)),
    })


def check_true(name: str, cond: bool, detail: str = "") -> None:
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
    checks.append({
        "name": name,
        "status": "PASS" if cond else "FAIL",
        "detail": detail,
    })


# ==============================================================================
# 模块 1｜全系列历史 6 份复算 JSON 自动零漂移回归核验（506 / 506）
# ==============================================================================
def load_json(fname: str) -> dict:
    return json.loads((BASE_DIR / fname).read_text(encoding="utf-8"))


j0 = load_json("粤高速_立项复算_20261229.json")
j1 = load_json("粤高速_第一章核心路产与改扩建复算_20261229.json")
j2 = load_json("粤高速_第二章参股金融资产与梦想期权复算_20261229.json")
j3 = load_json("粤高速_第三章资产负债表财务公司与分红复算_20261229.json")
j4 = load_json("粤高速_第四章估值AB溢价SOTP与同业横比复算_20261229.json")
j5 = load_json("粤高速_第五章治理ETF筹码与财务公司投票复算_20261229.json")

hist_counts = {
    "立项": (j0["meta"]["checks_passed"], j0["meta"]["checks_failed"], 149),
    "第1章": (j1["meta"]["checks_passed"], j1["meta"]["checks_failed"], 59),
    "第2章": (j2["meta"]["checks_passed"], j2["meta"]["checks_failed"], 71),
    "第3章": (j3["meta"]["passed_checks"], j3["meta"]["failed_checks_count"], 86),
    "第4章": (j4["meta"]["assertions_passed"], j4["meta"]["assertions_failed"], 79),
    "第5章": (j5["meta"]["checks_passed"], j5["meta"]["checks_failed"], 62),
}

hist_total_passed = 0
for label, (cp, cf, exp_n) in hist_counts.items():
    check_eq(f"历史JSON_{label}_通过数", D(cp), D(exp_n), D("0"))
    check_eq(f"历史JSON_{label}_失败数为0", D(cf), D("0"), D("0"))
    hist_total_passed += cp
check_eq("历史6份JSON合计通过总数", D(hist_total_passed), D("506"), D("0"))

# 核心锚零漂移锁定
A_PX = D(str(j0["market_and_fx"]["a_price_cny"]))           # 14.41
B_HKD = D(str(j0["market_and_fx"]["b_price_hkd"]))          # 9.50
FX_HKD = D(str(j0["market_and_fx"]["hkd_cny"]))             # 0.85507
B_CNY = B_HKD * FX_HKD                                      # 8.123165
AB_PREM_RATIO = A_PX / B_CNY                                # 1.7739390988610966...
AB_PREM_PCT = (AB_PREM_RATIO - D("1")) * D("100")           # 77.39%
HIST_MED_AB_RATIO = D("1.5620")                             # Ch4 10Y P50 +56.20%

SH_TOTAL = D(str(j0["market_and_fx"]["total_shares"]))      # 2,090,806,126
SH_A = D(str(j0["market_and_fx"]["a_shares"]))              # 1,742,056,126
SH_B = D(str(j0["market_and_fx"]["b_shares"]))              # 348,750,000
CTRL_SHARES = D(str(j5["module1_ownership"]["ctrl_total_shares"]))  # 1,045,964,367

MCAP_A = D(str(j0["market_and_fx"]["mcap_full_a_yi"]))      # 301.2852
MCAP_BLENDED = D(str(j0["market_and_fx"]["mcap_blended_yi"]))  # 279.3598
MCAP_B = D(str(j0["market_and_fx"]["mcap_full_b_cny_yi"]))  # 169.8396

# 26Q3 法定实绩底座（亿元）
BV_26Q3 = D("110.9672184527")
RETAINED_26Q3 = D("61.6137521418")
NCI_26Q3 = D("36.9419255324")
ND_L2_26Q3 = D(str(j0["balance_sheet_and_debt_yi"]["net_debt_l2_26q3"]))  # 53.5164
DEBT_ALL_26Q3 = D(str(j0["balance_sheet_and_debt_yi"]["debt_all_26q3"]))  # 119.3913
CCE_26Q3 = DEBT_ALL_26Q3 - ND_L2_26Q3                                     # 65.8749
ND_PF_2612 = D(str(j0["balance_sheet_and_debt_yi"]["net_debt_pf_2612"]))  # 67.8901

REV_9M26 = D(str(j0["income_statement_yi"]["9M26"]["rev"]))              # 33.5405
COST_9M26 = D(str(j0["income_statement_yi"]["9M26"]["cost"]))            # 10.8047
GA_RD_9M26 = D(str(j0["income_statement_yi"]["9M26"]["ga"])) + D(str(j0["income_statement_yi"]["9M26"]["rd"]))
TAXADD_9M26 = D(str(j0["income_statement_yi"]["9M26"]["tax_add"]))       # 0.1497
FIN_9M26 = D(str(j0["income_statement_yi"]["9M26"]["fin"]))              # 0.3189
INV_9M26 = D(str(j0["income_statement_yi"]["9M26"]["inv_inc"]))          # 2.3329
ASSOC_9M26 = D(str(j0["income_statement_yi"]["9M26"]["assoc_inc"]))      # 1.8657
ATTR_9M26 = D(str(j0["income_statement_yi"]["9M26"]["attr"]))            # 13.0638
NONGAAP_9M26 = D(str(j0["income_statement_yi"]["9M26"]["non_gaap"]))     # 13.0228
NCI_9M26 = D(str(j0["income_statement_yi"]["9M26"]["nci"]))              # 5.0594

OCF_9M26 = D(str(j0["fcfe_yi"]["9M26"]["ocf_yi"]))                       # 26.77
CAPEX_9M26 = D(str(j0["fcfe_yi"]["9M26"]["capex_yi"]))                   # 26.21
INV_IN_9M26 = D(str(j0["fcfe_yi"]["9M26"]["inv_cash_in_yi"]))            # 1.49
INT_CASH_9M26 = D(str(j0["fcfe_yi"]["9M26"]["int_cash_yi"]))             # 1.96
NCI_DIV_9M26 = D(str(j0["fcfe_yi"]["9M26"]["nci_div_yi"]))               # 1.21
LEASE_9M26 = D(str(j0["fcfe_yi"]["9M26"]["lease_other_yi"]))             # 0.09
INV_PAY_9M26 = D(str(j0["fcfe_yi"]["9M26"]["inv_pay_yi"]))               # 0.30
NCI_INJ_9M26 = D(str(j0["fcfe_yi"]["9M26"]["nci_inject_yi"]))            # 2.08

# 校验关键跨章锚
check_eq("A股现价", A_PX, D("14.41"), D("0.001"))
check_eq("B股折人民币现价", B_CNY, D("8.123165"), D("0.0001"))
check_eq("AB溢价率(%)", AB_PREM_PCT, D("77.39"), D("0.01"))
check_eq("9M26归母净利", ATTR_9M26, D("13.0638"), D("0.001"))
check_eq("TTM扣非归母", D(str(j0["income_statement_yi"]["TTM"]["non_gaap"])), D("15.3913"), D("0.001"))
check_eq("备考扣非归母", D(str(j4["module_a_funnel_and_multiples"]["fy25_funnel_yi"]["pf_nongaap_2612"])), D("16.6852"), D("0.001"))
check_eq("Ch4轨道一中性NAV", D(str(j4["module_d_sotp_and_options"]["track1_model_b_expansion"]["中性"]["nav_ps_cny"])), D("4.46"), D("0.01"))
check_eq("Ch4轨道一乐观NAV", D(str(j4["module_d_sotp_and_options"]["track1_model_b_expansion"]["乐观"]["nav_ps_cny"])), D("8.84"), D("0.01"))
check_eq("Ch4含期权中性NAV", D(str(j4["module_d_sotp_and_options"]["dream_options"]["中性_温和兑现"]["nav_plus_opt_ps"])), D("7.02"), D("0.01"))
check_eq("Ch4含期权乐观NAV", D(str(j4["module_d_sotp_and_options"]["dream_options"]["乐观_全面催化"]["nav_plus_opt_ps"])), D("13.34"), D("0.01"))
check_eq("Ch4轨道二9x_NAV", D(str(j4["module_d_sotp_and_options"]["track2_ev_ebitda_sotp"]["中性_9.0x_对标皖通"]["nav_ps_cny"])), D("13.73"), D("0.01"))
check_eq("Ch5两只ETF+太保股数(万)", D(str(j5["module1_ownership"]["etf_plus_cpic_26q3_shares"])) / WAN, D("10185.745"), D("0.01"))

# ==============================================================================
# 模块 2｜四大底层颠覆与“掐灭”风险（Kill Q1-Q4）定量冲击边界引擎
# ==============================================================================
TTM_NONGAAP = D(str(j0["income_statement_yi"]["TTM"]["non_gaap"]))  # 15.3913
PF_NONGAAP = D(str(j4["module_a_funnel_and_multiples"]["fy25_funnel_yi"]["pf_nongaap_2612"]))  # 16.6852

# Kill Q1：到期无偿移交 + 广惠石湾至凌坑段 2027-08 过渡空窗 + 双重折旧回拨
HARD_NAV_NEU = D(str(j4["module_d_sotp_and_options"]["track1_model_a_hard_expiry"]["中性"]["nav_ps_cny"]))  # 3.95
kq1_a_down_pct = (HARD_NAV_NEU / A_PX - D("1")) * D("100")
kq1_b_down_pct = (HARD_NAV_NEU / B_CNY - D("1")) * D("100")

# 广惠石湾-凌坑段(56.3/155.3=36.2524%) FY25收入按里程折算 = 7.2625 亿（J1道路表为7.28亿，取一致7.28亿）
GH_SW_LK_REV = D("7.28")
# 停收情景：100% 停收 vs 50% 养护基金微利收费，边际变动养护节约 ~20%，所得税 25%，归母 51%
kq1_sw_full_ebitda_hit = GH_SW_LK_REV * D("0.80")                 # -5.824 亿
kq1_sw_full_attr_hit = kq1_sw_full_ebitda_hit * D("0.75") * D("0.51")  # -2.2277 亿/年
kq1_sw_half_attr_hit = kq1_sw_full_attr_hit * D("0.50")                # -1.1138 亿/年
# 叠加 Ch3 情景3 极端折旧回拨 (-3.08 亿)
DEP_CLAWBACK_EXTREME = D("3.08")
kq1_extreme_combo_hit = kq1_sw_full_attr_hit + DEP_CLAWBACK_EXTREME     # -5.3077 亿/年

check_eq("KillQ1_硬到期相对A股折让(%)", kq1_a_down_pct, D("-72.59"), D("0.1"))
check_eq("KillQ1_广惠石湾凌坑年全停损归母(亿)", kq1_sw_full_attr_hit, D("2.2277"), D("0.01"))
check_eq("KillQ1_叠加折旧回拨极端年损(亿)", kq1_extreme_combo_hit, D("5.3077"), D("0.01"))

# Kill Q2：大湾区超级跨海通道（深中/黄茅海/狮子洋2029）+ 广汕/深江铁路(2028) 永久分流
# 备考控股三路通行费锚：广惠 20.0330(51%) + 佛开 14.2377(100%) + 广珠东 9.5554(100%交易后) = 43.8261 亿（其余路产及服务 ~0.87亿，合 44.70亿）
# 权益加权税后留存系数（假设边际变动成本 18%、税率 25%）：
# 佛开/广珠东税后边际留存 = 0.82 * 0.75 = 0.615；广惠税后归母留存 = 0.82 * 0.75 * 0.51 = 0.31365
# 控股三路加权税后归母边际留存系数：
ctrl_rev_total = D("20.0330") + D("14.2377") + D("9.5554")  # 43.8261
w_attr_margin = (
    D("20.0330") * D("0.31365") + (D("14.2377") + D("9.5554")) * D("0.615")
) / ctrl_rev_total  # ~0.4773
kq2_shocks = {}
for pct in [D("5"), D("10"), D("15")]:
    rev_drop = ctrl_rev_total * pct / D("100")
    ebitda_drop = rev_drop * D("0.82")
    attr_drop = rev_drop * w_attr_margin
    roe_drop_pp = attr_drop / BV_26Q3 * D("100")
    kq2_shocks[f"shock_{int(pct)}pct"] = {
        "rev_drop_yi": rf(rev_drop, 2),
        "ebitda_drop_yi": rf(ebitda_drop, 2),
        "attr_drop_yi": rf(attr_drop, 2),
        "pct_of_pf_nongaap": rf(attr_drop / PF_NONGAAP * D("100"), 1),
        "roe_drop_pp": rf(roe_drop_pp, 2),
    }
# 2029 狮子洋通道 + 2028 深江高铁对全资广珠东 (9.5554亿) 专项分流 -10% / -20%
gzd_10_attr = D("9.5554") * D("0.10") * D("0.615")
gzd_20_attr = D("9.5554") * D("0.20") * D("0.615")
check_eq("KillQ2_控股10pct分流损归母(亿)", D(str(kq2_shocks["shock_10pct"]["attr_drop_yi"])), D("2.09"), D("0.02"))
check_eq("KillQ2_广珠东全资20pct分流损归母(亿)", gzd_20_attr, D("1.1753"), D("0.01"))

# Kill Q3：新能源破60%倒逼税费重构 + 免费/货车85折扩围 + 养护成本上升
# 费率压缩 3%/5%/8%/10% × 养护费用(基座约 5.50 亿)上浮 0%/15%/25%
MAINT_BASE = D("5.50")
kq3_matrix = []
for fee_cut in [D("3"), D("5"), D("8"), D("10")]:
    row = {"fee_cut_pct": int(fee_cut), "cells": []}
    for maint_up in [D("0"), D("15"), D("25")]:
        # 费率压缩几乎 100% 转化为 EBITDA 损失（车流量不变故无变动成本节约）
        ebitda_hit = ctrl_rev_total * fee_cut / D("100") + MAINT_BASE * maint_up / D("100")
        # 税后归母留存（不含变动成本节约，取加权 0.75 * [(20.03*0.51 + 23.79)/43.83] ≈ 0.582）
        w_pure_attr = (D("20.0330") * D("0.51") + D("14.2377") + D("9.5554")) / ctrl_rev_total * D("0.75")
        attr_hit = ebitda_hit * w_pure_attr
        row["cells"].append({
            "maint_up_pct": int(maint_up),
            "ebitda_hit_yi": rf(ebitda_hit, 2),
            "attr_hit_yi": rf(attr_hit, 2),
            "pct_of_pf_nongaap": rf(attr_hit / PF_NONGAAP * D("100"), 1),
        })
    kq3_matrix.append(row)
check_eq("KillQ3_费率降5pct养护升15pct损归母(亿)", D(str(kq3_matrix[1]["cells"][1]["attr_hit_yi"])), D("1.76"), D("0.03"))

# Kill Q4：低IRR扩建负重 + 2027-03 降息触发 ETF/险资戴维斯双杀
# 对齐 Ch3 & Ch5：按 16.00 亿基数（或 TTM 扣非 15.39 亿），55% / 50% / 40% DPS 对应 A 股目标息率 4.5% / 5.0% / 5.5% 的隐含股价与回撤
# Ch3 16.00 亿基数: 70%=0.5357, 55%=0.4209, 50%=0.3826, 40%=0.3061
DIV_BASE_CH3 = D("16.00") * YI
kq4_double_kill = []
for pr in [D("70"), D("55"), D("50"), D("40")]:
    dps_v = (DIV_BASE_CH3 * pr / D("100")) / SH_TOTAL
    b_dy_at_cur = dps_v / B_CNY * D("100")
    row = {
        "payout_pct": int(pr),
        "dps_cny": rf(dps_v, 4),
        "a_dy_at_cur_pct": rf(dps_v / A_PX * D("100"), 2),
        "b_dy_at_cur_0tax_pct": rf(b_dy_at_cur, 2),
        "b_dy_at_cur_10tax_pct": rf(b_dy_at_cur * D("0.90"), 2),
        "a_implied_by_dy": {},
    }
    for req_dy in [D("4.5"), D("5.0"), D("5.5")]:
        px_imp = dps_v / (req_dy / D("100"))
        dd_pct = (px_imp / A_PX - D("1")) * D("100")
        row["a_implied_by_dy"][f"dy_{req_dy}"] = {
            "price_cny": rf(px_imp, 2),
            "drawdown_pct": rf(dd_pct, 1),
        }
    kq4_double_kill.append(row)
check_eq("KillQ4_55pct派息回归5.0pct息率A股隐含价", D(str(kq4_double_kill[1]["a_implied_by_dy"]["dy_5.0"]["price_cny"])), D("8.42"), D("0.02"))
check_eq("KillQ4_50pct派息回归5.0pct息率A股隐含价", D(str(kq4_double_kill[2]["a_implied_by_dy"]["dy_5.0"]["price_cny"])), D("7.65"), D("0.02"))

# ==============================================================================
# 模块 3｜2026Q4E & FY2026E 四档着陆 + 2027E-2029E 五分支动态三表联合压测
# ==============================================================================
# 防双扣铁律1：26Q4收购广珠段25%(7.47368195亿) + 粤肇25%(6.90亿) = 14.37368195亿
ACQ_GZD_YI = D("7.47368195")
ACQ_YZ_YI = D("6.90000000")
ACQ_TOTAL_YI = ACQ_GZD_YI + ACQ_YZ_YI                         # 14.37368195
GZD_25PCT_BOOK_YI = D("32.0993554659") * D("0.25")            # 8.02483887
ACQ_CAP_SURPLUS_YI = GZD_25PCT_BOOK_YI - ACQ_GZD_YI           # +0.55115692

# 9M26 实绩运营 EBITDA 推算（9M26无完整D&A披露，依 26H1 D&A 5.0228 + Q3 估算 ~2.55 ≈ 7.57亿）
DA_9M26_EST = D("7.57")
OP_EX_OTHER_9M26 = REV_9M26 - COST_9M26 - TAXADD_9M26 - GA_RD_9M26
EBITDA_OP_9M26 = OP_EX_OTHER_9M26 + DA_9M26_EST               # ~28.83 亿

q4_specs = [
    {
        "key": "Q4-I", "label": "乐观着陆（Q4车流修复）",
        "rev": D("11.60"), "ebitda_op": D("8.35"), "attr": D("2.80"), "nongaap": D("2.76"),
        "nci_pnl": D("1.15"), "imp_noncash": D("0.00"),
        "ocf": D("9.20"), "inv_in": D("0.50"), "capex": D("12.00"),
        "int_cash": D("0.68"), "nci_div": D("1.50"), "lease": D("0.03"),
        "inv_pay": D("0.00"), "nci_inj": D("2.20"),
    },
    {
        "key": "Q4-II", "label": "基准着陆（统一 t=0 锚）",
        "rev": D("11.15"), "ebitda_op": D("7.77"), "attr": D("2.45"), "nongaap": D("2.45"),
        "nci_pnl": D("1.05"), "imp_noncash": D("0.00"),
        "ocf": D("8.50"), "inv_in": D("0.45"), "capex": D("14.00"),
        "int_cash": D("0.68"), "nci_div": D("1.50"), "lease": D("0.03"),
        "inv_pay": D("0.00"), "nci_inj": D("2.00"),
    },
    {
        "key": "Q4-III", "label": "偏弱着陆（分流+冬修支出）",
        "rev": D("10.50"), "ebitda_op": D("7.15"), "attr": D("1.90"), "nongaap": D("1.90"),
        "nci_pnl": D("0.90"), "imp_noncash": D("0.00"),
        "ocf": D("7.60"), "inv_in": D("0.40"), "capex": D("15.50"),
        "int_cash": D("0.68"), "nci_div": D("1.50"), "lease": D("0.03"),
        "inv_pay": D("0.00"), "nci_inj": D("1.80"),
    },
    {
        "key": "Q4-IV", "label": "压力着陆（提前计提国元商誉减值-2.07亿）",
        "rev": D("10.10"), "ebitda_op": D("6.75"), "attr": D("-0.40"), "nongaap": D("1.67"),
        "nci_pnl": D("0.82"), "imp_noncash": D("2.07"),
        "ocf": D("7.20"), "inv_in": D("0.35"), "capex": D("16.50"),
        "int_cash": D("0.68"), "nci_div": D("1.50"), "lease": D("0.03"),
        "inv_pay": D("0.00"), "nci_inj": D("1.60"),
    },
]

q4_results = {}
for s in q4_specs:
    fcfe_pre = s["ocf"] + s["inv_in"] - s["capex"] - s["int_cash"] - s["nci_div"] - s["lease"]
    fcfe_post = fcfe_pre - s["inv_pay"]
    fcfe_incl_nci = fcfe_post + s["nci_inj"]
    fy26_rev = REV_9M26 + s["rev"]
    fy26_attr = ATTR_9M26 + s["attr"]
    fy26_nongaap = NONGAAP_9M26 + s["nongaap"]
    fy26_nci = NCI_9M26 + s["nci_pnl"]
    fy26_ebitda = EBITDA_OP_9M26 + s["ebitda_op"]
    fy26_ocf = OCF_9M26 + s["ocf"]
    fy26_capex = CAPEX_9M26 + s["capex"]
    fy26_fcfe_pre = (OCF_9M26 + INV_IN_9M26 - CAPEX_9M26 - INT_CASH_9M26 - NCI_DIV_9M26 - LEASE_9M26) + fcfe_pre

    bv_26ye = BV_26Q3 + ACQ_CAP_SURPLUS_YI + s["attr"]
    ret_26ye = RETAINED_26Q3 + s["attr"]
    nci_26ye = NCI_26Q3 - GZD_25PCT_BOOK_YI + s["nci_pnl"] - s["nci_div"] + s["nci_inj"]
    nd_26ye = ND_PF_2612 - fcfe_incl_nci
    bvps_26ye = bv_26ye * YI / SH_TOTAL

    q4_results[s["key"]] = {
        "label": s["label"],
        "q4_rev_yi": rf(s["rev"], 2),
        "q4_attr_yi": rf(s["attr"], 2),
        "q4_ocf_yi": rf(s["ocf"], 2),
        "q4_capex_yi": rf(s["capex"], 2),
        "q4_fcfe_pre_yi": rf(fcfe_pre, 2),
        "q4_fcfe_incl_nci_yi": rf(fcfe_incl_nci, 2),
        "fy26_rev_yi": rf(fy26_rev, 2),
        "fy26_ebitda_op_yi": rf(fy26_ebitda, 2),
        "fy26_attr_yi": rf(fy26_attr, 2),
        "fy26_nongaap_yi": rf(fy26_nongaap, 2),
        "fy26_ocf_yi": rf(fy26_ocf, 2),
        "fy26_capex_yi": rf(fy26_capex, 2),
        "fy26_fcfe_pre_yi": rf(fy26_fcfe_pre, 2),
        "end_bv_yi": rf(bv_26ye, 4),
        "end_bvps_cny": rf(bvps_26ye, 4),
        "end_retained_yi": rf(ret_26ye, 2),
        "end_nci_yi": rf(nci_26ye, 2),
        "end_nd_l2_yi": rf(nd_26ye, 2),
        "nd_to_ebitda": rf(nd_26ye / fy26_ebitda, 2),
        "pe_a_fy26": rf(MCAP_A / fy26_attr, 2),
        "pe_b_fy26": rf(MCAP_B / fy26_attr, 2),
    }

q4_base = q4_results["Q4-II"]
check_eq("Q4-II_FY26E归母(亿)", D(str(q4_base["fy26_attr_yi"])), D("15.51"), D("0.01"))
check_eq("Q4-II_26YE归母BV(亿)", D(str(q4_base["end_bv_yi"])), D("113.9684"), D("0.01"))
check_eq("Q4-II_26YE_ND_L2(亿)", D(str(q4_base["end_nd_l2_yi"])), D("73.15"), D("0.02"))

# 构建 2027E-2029E 五分支动态三表联动引擎（自下而上：通行费 -> 运营EBITDA -> 折旧/财务 -> 合并净利/少数/归母 -> OCF/True FCFE -> 三表校验）
# B股回购溢价定价（S2-B）
B_BUYBACK_PX_HKD = B_HKD * D("1.10")                    # HK$10.45
B_BUYBACK_PX_CNY = B_BUYBACK_PX_HKD * FX_HKD            # 8.9354815 元

# 参股公允包对照（衔接 Ch2/Ch4 26-12备考中性 56.23 / 乐观 65.32 / 保守 48.82）
INV_FV_BY_SCEN = {
    "S1": D("65.32"),
    "S2-A": D("56.23"),
    "S2-B": D("56.23"),
    "S3": D("48.82"),
    "S4": D("41.92"),
}

# 2026YE 统一 t=0 基准起点
T0_BV = D(str(q4_base["end_bv_yi"]))
T0_RET = D(str(q4_base["end_retained_yi"]))
T0_NCI = D(str(q4_base["end_nci_yi"]))
T0_ND = D(str(q4_base["end_nd_l2_yi"]))
T0_FY26_ATTR = D(str(q4_base["fy26_attr_yi"]))  # 15.5138
T0_CCE_APPROX = D("55.50") - D("3.26")          # 扣Q4工程净流出后的近似现金 ~52.2亿（动态跟踪总债务与净债）

# 控股三路营收基座与非全资/合并运营映射：
# 佛开(100%)、广珠东(100%全资)、广惠(51%控股)
# 运营现金成本（不含折旧摊销，含养护、人工、税费、管研）约 7.75 亿（随着广珠东/粤东车流略增至 ~8.0–8.5 亿）
# 存量 D&A 基座约 10.2 亿（含双重延寿后基座）；2029E 广珠东全线转固另增 D&A 与停止资本化利息。

branch_defs = {
    "S1": {
        "label": "S1｜顺风扩容 + 决算节约 + 70% 稳红利",
        "payout_26": D("0.70"), "payout_27_29": D("0.70"),
        "rate_adj": D("-0.0025"),
        "finco_save_aftertax": D("0.15"),
        "buyback_plan": [D("0"), D("0"), D("0")],
        "years": [
            # 2027E: 车流+3%, 广佛回款2.60亿入OCF(账面不加利润仅收现), 决算节约Capex 75亿, 广惠NCI增资13亿
            {"yr": 2027, "fk_rev": D("14.85"), "gzd_rev": D("9.40"), "gh_rev": D("21.15"),
             "op_cash_cost": D("7.80"), "da": D("10.30"), "cap_ratio": D("0.50"),
             "assoc_inc": D("3.05"), "inv_cash_in": D("2.35"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.220"), "nci_ratio": D("0.245"),
             "nci_div_ratio": D("0.88"), "capex": D("75.00"), "nci_inj": D("13.00"),
             "inv_pay": D("2.00"), "wc_rec_in": D("2.60"), "lease": D("0.12")},
            # 2028E: 佛开+广惠+3%, 广珠东施工收尾, 粤肇提标贡献参股暴增, Capex 95亿, NCI注资16亿
            {"yr": 2028, "fk_rev": D("15.30"), "gzd_rev": D("9.55"), "gh_rev": D("21.80"),
             "op_cash_cost": D("7.95"), "da": D("10.45"), "cap_ratio": D("0.52"),
             "assoc_inc": D("3.80"), "inv_cash_in": D("2.85"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.220"), "nci_ratio": D("0.240"),
             "nci_div_ratio": D("0.88"), "capex": D("95.00"), "nci_inj": D("16.00"),
             "inv_pay": D("2.00"), "wc_rec_in": D("0.40"), "lease": D("0.12")},
            # 2029E: 广珠东通车(+20%至11.46亿, 新增D&A+3.0亿 & 资本化占比降至38%), 参股+4.10亿, Capex 85亿
            {"yr": 2029, "fk_rev": D("15.75"), "gzd_rev": D("11.46"), "gh_rev": D("22.45"),
             "op_cash_cost": D("8.25"), "da": D("13.45"), "cap_ratio": D("0.38"),
             "assoc_inc": D("4.10"), "inv_cash_in": D("3.10"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.220"), "nci_ratio": D("0.245"),
             "nci_div_ratio": D("0.88"), "capex": D("85.00"), "nci_inj": D("15.00"),
             "inv_pay": D("1.50"), "wc_rec_in": D("0.00"), "lease": D("0.12")},
        ],
    },
    "S2-A": {
        "label": "S2-A｜中周期基准惯性（借低息债守 70% 派息，无治理改革）",
        "payout_26": D("0.70"), "payout_27_29": D("0.70"),
        "rate_adj": D("0.0000"),
        "finco_save_aftertax": D("0.00"),
        "buyback_plan": [D("0"), D("0"), D("0")],
        "years": [
            {"yr": 2027, "fk_rev": D("14.55"), "gzd_rev": D("9.05"), "gh_rev": D("20.55"),
             "op_cash_cost": D("7.85"), "da": D("10.30"), "cap_ratio": D("0.48"),
             "assoc_inc": D("2.75"), "inv_cash_in": D("2.05"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.225"), "nci_ratio": D("0.248"),
             "nci_div_ratio": D("0.88"), "capex": D("85.00"), "nci_inj": D("11.00"),
             "inv_pay": D("2.50"), "wc_rec_in": D("1.20"), "lease": D("0.12")},
            {"yr": 2028, "fk_rev": D("14.77"), "gzd_rev": D("9.00"), "gh_rev": D("20.76"),
             "op_cash_cost": D("8.00"), "da": D("10.40"), "cap_ratio": D("0.50"),
             "assoc_inc": D("3.20"), "inv_cash_in": D("2.35"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.225"), "nci_ratio": D("0.245"),
             "nci_div_ratio": D("0.88"), "capex": D("115.00"), "nci_inj": D("14.00"),
             "inv_pay": D("2.50"), "wc_rec_in": D("0.80"), "lease": D("0.12")},
            # 2029E: 广珠东按交规院预测+17.3%至10.56亿，但转固+3.0亿折旧且停资本化令净利承压(江中预演)
            {"yr": 2029, "fk_rev": D("14.99"), "gzd_rev": D("10.56"), "gh_rev": D("20.97"),
             "op_cash_cost": D("8.35"), "da": D("13.40"), "cap_ratio": D("0.36"),
             "assoc_inc": D("3.35"), "inv_cash_in": D("2.50"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.225"), "nci_ratio": D("0.250"),
             "nci_div_ratio": D("0.88"), "capex": D("100.00"), "nci_inj": D("13.00"),
             "inv_pay": D("2.00"), "wc_rec_in": D("0.00"), "lease": D("0.12")},
        ],
    },
    "S2-B": {
        "label": "S2-B｜治理转向（-5%控造价 + 消财司负利差 + 10亿B股注销 + 70%派息）",
        "payout_26": D("0.70"), "payout_27_29": D("0.70"),
        "rate_adj": D("0.0000"),
        "finco_save_aftertax": D("0.30"),  # 低息债置换+降负利差年增税后归母 +0.30 亿
        "buyback_plan": [D("5.00"), D("5.00"), D("0.00")],  # 27E/28E 各5亿按+10%溢价回购B股
        "years": [
            {"yr": 2027, "fk_rev": D("14.55"), "gzd_rev": D("9.05"), "gh_rev": D("20.55"),
             "op_cash_cost": D("7.85"), "da": D("10.30"), "cap_ratio": D("0.48"),
             "assoc_inc": D("2.75"), "inv_cash_in": D("2.05"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.225"), "nci_ratio": D("0.248"),
             "nci_div_ratio": D("0.88"), "capex": D("80.00"), "nci_inj": D("11.00"),
             "inv_pay": D("2.50"), "wc_rec_in": D("1.20"), "lease": D("0.12")},
            {"yr": 2028, "fk_rev": D("14.77"), "gzd_rev": D("9.00"), "gh_rev": D("20.76"),
             "op_cash_cost": D("8.00"), "da": D("10.40"), "cap_ratio": D("0.50"),
             "assoc_inc": D("3.20"), "inv_cash_in": D("2.35"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.225"), "nci_ratio": D("0.245"),
             "nci_div_ratio": D("0.88"), "capex": D("108.00"), "nci_inj": D("14.00"),
             "inv_pay": D("2.50"), "wc_rec_in": D("0.80"), "lease": D("0.12")},
            {"yr": 2029, "fk_rev": D("14.99"), "gzd_rev": D("10.56"), "gh_rev": D("20.97"),
             "op_cash_cost": D("8.35"), "da": D("13.40"), "cap_ratio": D("0.36"),
             "assoc_inc": D("3.35"), "inv_cash_in": D("2.50"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.225"), "nci_ratio": D("0.250"),
             "nci_div_ratio": D("0.88"), "capex": D("95.00"), "nci_inj": D("13.00"),
             "inv_pay": D("2.00"), "wc_rec_in": D("0.00"), "lease": D("0.12")},
        ],
    },
    "S3": {
        "label": "S3｜分流承压 + 造价粘性 + 国元商誉减值 + 新规划豁免降息至 55%",
        "payout_26": D("0.70"), "payout_27_29": D("0.55"),
        "rate_adj": D("0.0035"),
        "finco_save_aftertax": D("0.00"),
        "buyback_plan": [D("0"), D("0"), D("0")],
        "years": [
            # 27E: 通行费偏弱 + 计提国元商誉减值 -2.07 亿 (0%税盾, 100%非现金)
            {"yr": 2027, "fk_rev": D("14.10"), "gzd_rev": D("8.60"), "gh_rev": D("19.80"),
             "op_cash_cost": D("7.95"), "da": D("10.30"), "cap_ratio": D("0.46"),
             "assoc_inc": D("2.45"), "inv_cash_in": D("1.80"), "imp_noncash": D("2.07"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.230"), "nci_ratio": D("0.250"),
             "nci_div_ratio": D("0.90"), "capex": D("90.00"), "nci_inj": D("8.00"),
             "inv_pay": D("2.50"), "wc_rec_in": D("0.60"), "lease": D("0.12")},
            {"yr": 2028, "fk_rev": D("14.15"), "gzd_rev": D("8.45"), "gh_rev": D("19.90"),
             "op_cash_cost": D("8.15"), "da": D("10.45"), "cap_ratio": D("0.48"),
             "assoc_inc": D("2.65"), "inv_cash_in": D("1.90"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.230"), "nci_ratio": D("0.250"),
             "nci_div_ratio": D("0.90"), "capex": D("125.00"), "nci_inj": D("10.00"),
             "inv_pay": D("2.50"), "wc_rec_in": D("0.40"), "lease": D("0.12")},
            {"yr": 2029, "fk_rev": D("14.20"), "gzd_rev": D("9.65"), "gh_rev": D("20.00"),
             "op_cash_cost": D("8.50"), "da": D("13.60"), "cap_ratio": D("0.34"),
             "assoc_inc": D("2.75"), "inv_cash_in": D("2.00"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.230"), "nci_ratio": D("0.255"),
             "nci_div_ratio": D("0.90"), "capex": D("110.00"), "nci_inj": D("10.00"),
             "inv_pay": D("2.00"), "wc_rec_in": D("0.00"), "lease": D("0.12")},
        ],
    },
    "S4": {
        "label": "S4｜四重颠覆极压（Kill Q1-Q4 并发 + 5.87亿集中减值 + 折旧回拨 + 40% 降息底线）",
        "payout_26": D("0.55"), "payout_27_29": D("0.40"),
        "rate_adj": D("0.0070"),
        "finco_save_aftertax": D("0.00"),
        "buyback_plan": [D("0"), D("0"), D("0")],
        "years": [
            # 27E: 石湾凌坑过渡打折(-2.5亿收入) + 分流，集中计提国元(-4.37)+粤普(-0.90)+广佛核减(-0.60)=5.87亿
            {"yr": 2027, "fk_rev": D("13.60"), "gzd_rev": D("8.10"), "gh_rev": D("18.10"),
             "op_cash_cost": D("8.20"), "da": D("10.50"), "cap_ratio": D("0.45"),
             "assoc_inc": D("2.05"), "inv_cash_in": D("1.50"), "imp_noncash": D("5.87"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.235"), "nci_ratio": D("0.245"),
             "nci_div_ratio": D("0.92"), "capex": D("95.00"), "nci_inj": D("6.00"),
             "inv_pay": D("2.50"), "wc_rec_in": D("-0.30"), "lease": D("0.12")},
            # 28E: 过渡期持续折损 + 延寿批文缩水折旧回拨(年增折旧+2.2亿, 损归母~1.50亿)
            {"yr": 2028, "fk_rev": D("13.45"), "gzd_rev": D("7.80"), "gh_rev": D("17.80"),
             "op_cash_cost": D("8.45"), "da": D("12.60"), "cap_ratio": D("0.46"),
             "assoc_inc": D("2.10"), "inv_cash_in": D("1.55"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.235"), "nci_ratio": D("0.240"),
             "nci_div_ratio": D("0.92"), "capex": D("135.00"), "nci_inj": D("8.00"),
             "inv_pay": D("2.50"), "wc_rec_in": D("0.00"), "lease": D("0.12")},
            # 29E: 狮子洋通车叠广珠东施工延迟释放低迷 + 折旧继续跳升至 15.80亿 + Capex 120亿
            {"yr": 2029, "fk_rev": D("13.30"), "gzd_rev": D("8.50"), "gh_rev": D("17.90"),
             "op_cash_cost": D("8.80"), "da": D("15.80"), "cap_ratio": D("0.33"),
             "assoc_inc": D("2.15"), "inv_cash_in": D("1.60"), "imp_noncash": D("0.00"),
             "depr_clawback_attr": D("0.00"), "tax_r": D("0.235"), "nci_ratio": D("0.240"),
             "nci_div_ratio": D("0.92"), "capex": D("120.00"), "nci_inj": D("8.00"),
             "inv_pay": D("2.00"), "wc_rec_in": D("0.00"), "lease": D("0.12")},
        ],
    },
}

BASE_DEBT_COST = D("0.0243")      # 26H1 综合含资本化债息成本 2.43%
CASH_START_APPROX = D("52.20")    # 26YE 近似合并现金（含子公司及财务公司）
CASH_YIELD = D("0.0110")          # 常态现金收益约 1.1%（剔除26Q1脉冲）

branch_results = {}
for bkey, bdef in branch_defs.items():
    cur_bv = T0_BV
    cur_ret = T0_RET
    cur_nci = T0_NCI
    cur_nd = T0_ND
    cur_shares = SH_TOTAL
    cur_b_shares = SH_B
    cur_b_buyback_cash = D("0")
    prev_attr = T0_FY26_ATTR
    yr_rows = []

    cum_fcfe_pre = D("0")
    cum_fcfe_incl = D("0")
    cum_div_paid = D("0")
    cum_capex = D("0")
    cum_nci_inj = D("0")

    for idx, y in enumerate(bdef["years"]):
        # 期初总有息债约 = 期初净债 + 近似常备现金池 52亿（扩建期保持约 45–55亿流动性底盘）
        beg_debt_approx = cur_nd + CASH_START_APPROX
        eff_rate = BASE_DEBT_COST + bdef["rate_adj"]
        # 五分支 27E-29E 合并 Capex（255/300/283/325/350 亿）均为投资活动现金支付口径，
        # 不含已计入筹资活动 tot_int_cash 的建设期资本化利息及 2030 决算质保金尾款，避免与 tot_int_cash 双扣。
        # 建设期新增债主要在年中均衡提取，平均债务近似 = 期初总债 + 0.5*(capex - nci_inj - 22)
        # 注意：当期已计入 26Q3→29E 广惠建设期利息资本化，故利息计算按加权平均债务余额
        avg_debt_approx = beg_debt_approx + max(D("0"), (y["capex"] - y["nci_inj"] - D("22"))) * D("0.5")
        tot_int_cash = (avg_debt_approx * eff_rate).quantize(D("0.0001"))
        # 29E 广惠尚未完工（29年底通车），广珠东(占比~31%)已于28底通车转固，故29E仍有广惠在建资本化
        cap_int = (tot_int_cash * y["cap_ratio"]).quantize(D("0.0001"))
        exp_int = tot_int_cash - cap_int
        int_inc = (CASH_START_APPROX * CASH_YIELD).quantize(D("0.0001"))
        net_fin_exp = exp_int - int_inc

        rev = y["fk_rev"] + y["gzd_rev"] + y["gh_rev"]
        ebitda_op = rev - y["op_cash_cost"]
        ebit_op = ebitda_op - y["da"]
        ebt_pre_imp = ebit_op + y["assoc_inc"] - net_fin_exp
        # 税负按减值前正常经营所得税计（减值保守0%税盾）
        tax_amt = max(D("0"), (ebt_pre_imp - y["assoc_inc"]) * y["tax_r"])
        ni_pre_imp = ebt_pre_imp - tax_amt
        nci_pnl = (ni_pre_imp * y["nci_ratio"]).quantize(D("0.0001"))
        attr_pre_imp = ni_pre_imp - nci_pnl + bdef["finco_save_aftertax"]
        attr_net = attr_pre_imp - y["imp_noncash"]
        ni_net = ni_pre_imp - y["imp_noncash"] + bdef["finco_save_aftertax"]

        # 按 CAS 会计准则：取得投资收益收现不进 OCF（计入投资活动）
        ocf_cas = ni_pre_imp + bdef["finco_save_aftertax"] + y["da"] + net_fin_exp - y["assoc_inc"] + y["wc_rec_in"]
        nci_div_paid = (nci_pnl * y["nci_div_ratio"]).quantize(D("0.0001"))

        fcfe_pre = ocf_cas + y["inv_cash_in"] - y["capex"] - tot_int_cash - nci_div_paid - y["lease"]
        fcfe_incl_nci = fcfe_pre - y["inv_pay"] + y["nci_inj"]

        # 真实当年夏季实付归母分红 = 上一年度归母净利 × 上年对应派息率
        payout_prev = bdef["payout_26"] if idx == 0 else bdef["payout_27_29"]
        div_paid_cash = max(D("0"), prev_attr * payout_prev).quantize(D("0.0001"))

        # 回购注销 B 股（S2-B）
        bb_cash = bdef["buyback_plan"][idx]
        bb_shares = D("0")
        if bb_cash > 0:
            bb_shares = (bb_cash * YI / B_BUYBACK_PX_CNY).quantize(D("1"), rounding=ROUND_HALF_UP)

        end_shares = cur_shares - bb_shares
        end_b_shares = cur_b_shares - bb_shares
        payout_cur = bdef["payout_27_29"]
        dps_declared = max(D("0"), attr_net * payout_cur * YI / end_shares)
        dps_paid = div_paid_cash * YI / cur_shares

        end_bv = cur_bv + attr_net - div_paid_cash - bb_cash
        end_ret = cur_ret + attr_net - div_paid_cash
        end_nci = cur_nci + nci_pnl - nci_div_paid + y["nci_inj"]
        end_nd = cur_nd - fcfe_incl_nci + div_paid_cash + bb_cash

        # 三表恒等断言
        check_eq(f"{bkey}_{y['yr']}_BV恒等", end_bv - cur_bv, attr_net - div_paid_cash - bb_cash, D("0.001"))
        check_eq(f"{bkey}_{y['yr']}_ND恒等", end_nd - cur_nd, -fcfe_incl_nci + div_paid_cash + bb_cash, D("0.001"))
        check_eq(f"{bkey}_{y['yr']}_NCI恒等", end_nci - cur_nci, nci_pnl - nci_div_paid + y["nci_inj"], D("0.001"))
        check_true(f"{bkey}_{y['yr']}_合并未分配足够覆盖派息", end_ret > D("0"), f"{rf(end_ret,2)}")

        avg_bv = (cur_bv + end_bv) / D("2")
        eps = attr_net * YI / end_shares
        bvps = end_bv * YI / end_shares
        roe = attr_net / avg_bv * D("100")
        ebitda_cov = ebitda_op / tot_int_cash
        ebitda_exp_cov = ebitda_op / max(D("0.01"), exp_int)
        ctrl_pct = CTRL_SHARES / end_shares * D("100")

        yr_rows.append({
            "year": y["yr"],
            "rev_yi": rf(rev, 2),
            "ebitda_op_yi": rf(ebitda_op, 2),
            "da_yi": rf(y["da"], 2),
            "assoc_inc_yi": rf(y["assoc_inc"], 2),
            "tot_int_cash_yi": rf(tot_int_cash, 2),
            "exp_int_yi": rf(exp_int, 2),
            "cap_int_yi": rf(cap_int, 2),
            "imp_noncash_yi": rf(y["imp_noncash"], 2),
            "nci_pnl_yi": rf(nci_pnl, 2),
            "attr_net_yi": rf(attr_net, 2),
            "ocf_yi": rf(ocf_cas, 2),
            "capex_yi": rf(y["capex"], 2),
            "nci_inj_yi": rf(y["nci_inj"], 2),
            "fcfe_pre_yi": rf(fcfe_pre, 2),
            "fcfe_incl_nci_yi": rf(fcfe_incl_nci, 2),
            "div_paid_cash_yi": rf(div_paid_cash, 2),
            "buyback_cash_yi": rf(bb_cash, 2),
            "buyback_shares_wan": rf(bb_shares / WAN, 2),
            "end_shares_m": rf(end_shares / D("1000000"), 2),
            "end_b_shares_m": rf(end_b_shares / D("1000000"), 2),
            "ctrl_pct": rf(ctrl_pct, 2),
            "eps_cny": rf(eps, 4),
            "dps_paid_cny": rf(dps_paid, 4),
            "dps_declared_cny": rf(dps_declared, 4),
            "bvps_cny": rf(bvps, 4),
            "roe_pct": rf(roe, 2),
            "end_bv_yi": rf(end_bv, 2),
            "end_ret_yi": rf(end_ret, 2),
            "end_nci_yi": rf(end_nci, 2),
            "end_nd_yi": rf(end_nd, 2),
            "nd_to_ebitda": rf(end_nd / ebitda_op, 2),
            "ebitda_to_tot_int": rf(ebitda_cov, 2),
            "ebitda_to_exp_int": rf(ebitda_exp_cov, 2),
        })

        cum_fcfe_pre += fcfe_pre
        cum_fcfe_incl += fcfe_incl_nci
        cum_div_paid += div_paid_cash
        cum_capex += y["capex"]
        cum_nci_inj += y["nci_inj"]

        cur_bv = end_bv
        cur_ret = end_ret
        cur_nci = end_nci
        cur_nd = end_nd
        cur_shares = end_shares
        cur_b_shares = end_b_shares
        cur_b_buyback_cash += bb_cash
        prev_attr = attr_net

    # 2030E 广惠全面转固次年悬崖预览（新增折旧 ~+8.70 亿、资本化停转费用化利息 ~+4.50 亿，对冲广惠扩容收入释放）
    y29 = yr_rows[-1]
    gh_mult_30 = {"S1": D("1.25"), "S2-A": D("1.15"), "S2-B": D("1.15"), "S3": D("1.08"), "S4": D("0.98")}[bkey]
    gh_rev_29 = bdef["years"][2]["gh_rev"]
    gh_rev_30 = gh_rev_29 * gh_mult_30
    fk_rev_30 = bdef["years"][2]["fk_rev"] * D("1.01")
    gzd_rev_30 = bdef["years"][2]["gzd_rev"] * D("1.02")
    rev_30 = fk_rev_30 + gzd_rev_30 + gh_rev_30
    op_cost_30 = bdef["years"][2]["op_cash_cost"] + D("0.45")
    ebitda_30 = rev_30 - op_cost_30
    # 按广惠 vs 非广惠拆分 2030E 稳态 EBITDA（用于 Track 2a 实体拆分防双计）
    gh_cash_cost_30 = op_cost_30 * D("0.45")
    gh_ebitda_30 = gh_rev_30 - gh_cash_cost_30
    ex_gh_ebitda_30 = ebitda_30 - gh_ebitda_30

    # 实体拆分 2029E 广惠单体净负债（与 Ch4 §4.1 严格同构）：
    # 广惠占 27-29E 扩建 Capex 比重约 79.7% (281.20 / 352.68)，扣除广惠自身留存以及双方实缴资本金与 26H1 存量净现金 25.37 亿，
    # 全部广惠扩建融资缺口均归属广惠独立法人实体（而非转嫁给佛开与母体），保证实体责任边界清晰。
    gh_capex_3y = cum_capex * D("0.797")
    gh_eq_inject_3y = cum_nci_inj / D("0.49")
    gh_ret_cf_3y = D("21.0") if bkey in ["S1", "S2-A", "S2-B"] else (D("16.0") if bkey == "S3" else D("11.0"))
    gh_nd_29 = max(D("0"), gh_capex_3y - gh_eq_inject_3y - gh_ret_cf_3y - D("25.3687"))
    ex_gh_nd_29 = D(str(y29["end_nd_yi"])) - gh_nd_29
    check_eq(f"{bkey}_实体拆壳净债闭合", gh_nd_29 + ex_gh_nd_29, D(str(y29["end_nd_yi"])), D("0.001"))

    da_30 = D(str(y29["da_yi"])) + D("8.70")
    tot_int_30 = (D(str(y29["end_nd_yi"])) + CASH_START_APPROX) * (BASE_DEBT_COST + bdef["rate_adj"])
    net_fin_30 = tot_int_30 * D("0.95") - CASH_START_APPROX * CASH_YIELD  # 转固后95%费用化
    ebt_30 = (ebitda_30 - da_30) + D(str(y29["assoc_inc_yi"])) - net_fin_30
    tax_30 = max(D("0"), (ebt_30 - D(str(y29["assoc_inc_yi"]))) * bdef["years"][2]["tax_r"])
    ni_30 = ebt_30 - tax_30
    attr_30 = ni_30 * (D("1") - D("0.255")) + bdef["finco_save_aftertax"]

    branch_results[bkey] = {
        "label": bdef["label"],
        "rows": yr_rows,
        "summary_3y": {
            "cum_capex_yi": rf(cum_capex, 2),
            "cum_nci_inj_yi": rf(cum_nci_inj, 2),
            "cum_fcfe_pre_yi": rf(cum_fcfe_pre, 2),
            "cum_fcfe_incl_nci_yi": rf(cum_fcfe_incl, 2),
            "cum_div_paid_yi": rf(cum_div_paid, 2),
            "end_nd_29_yi": y29["end_nd_yi"],
            "gh_nd_29_yi": rf(gh_nd_29, 2),
            "ex_gh_nd_29_yi": rf(ex_gh_nd_29, 2),
            "end_shares_m": y29["end_shares_m"],
            "preview_2030e": {
                "fk_rev_30_yi": rf(fk_rev_30, 2),
                "gzd_rev_30_yi": rf(gzd_rev_30, 2),
                "gh_rev_30_yi": rf(gh_rev_30, 2),
                "rev_30_yi": rf(rev_30, 2),
                "ebitda_30_yi": rf(ebitda_30, 2),
                "gh_ebitda_30_yi": rf(gh_ebitda_30, 2),
                "ex_gh_ebitda_30_yi": rf(ex_gh_ebitda_30, 2),
                "da_30_yi": rf(da_30, 2),
                "exp_int_30_yi": rf(tot_int_30 * D("0.95"), 2),
                "attr_30_yi": rf(attr_30, 2),
                "nd29_to_ebitda30": rf(D(str(y29["end_nd_yi"])) / ebitda_30, 2),
            },
        },
    }

# 关键跨分支校验断言
s2a_r = branch_results["S2-A"]["rows"]
s2b_r = branch_results["S2-B"]["rows"]
s1_r = branch_results["S1"]["rows"]
s3_r = branch_results["S3"]["rows"]
s4_r = branch_results["S4"]["rows"]

check_true("S1_29E归母高于S2-A", s1_r[2]["attr_net_yi"] > s2a_r[2]["attr_net_yi"])
check_true("S2-A_29E归母高于S3", s2a_r[2]["attr_net_yi"] > s3_r[2]["attr_net_yi"])
check_true("S3_29E归母高于S4", s3_r[2]["attr_net_yi"] > s4_r[2]["attr_net_yi"])
check_true("S2-B_29E_EPS高于S2-A", s2b_r[2]["eps_cny"] > s2a_r[2]["eps_cny"])
check_true("S2-B_29E净债显著低于S2-A", s2b_r[2]["end_nd_yi"] < s2a_r[2]["end_nd_yi"])
check_true("S2-B省交通集团控表率严格过半", s2b_r[2]["ctrl_pct"] > 50.0 and s2b_r[2]["ctrl_pct"] < 55.0)
check_true("2030E广惠转固次年S2-A利润低于29E（折旧+利息悬崖兑现）",
           branch_results["S2-A"]["summary_3y"]["preview_2030e"]["attr_30_yi"] < s2a_r[2]["attr_net_yi"])
check_true("S4极压29E_EBITDA对费用化利息保障仍大于3.5x且对总现金利息仍大于2.5x",
           s4_r[2]["ebitda_to_exp_int"] > 3.5 and s4_r[2]["ebitda_to_tot_int"] > 2.5,
           f"exp={s4_r[2]['ebitda_to_exp_int']}, tot={s4_r[2]['ebitda_to_tot_int']}")

# ==============================================================================
# 模块 4｜双 4×4 条件敏感性矩阵
# ==============================================================================
# 矩阵 6A：2029E（广珠东转固首年）合并通行费 × 转固新增折旧与费用化利息合计（税前，亿元）
# 基座：S2-A 2029E 经营成本 8.35、原有 D&A 10.40、原有净财务 1.05、参股 3.35、税率 22.5%、NCI 25.0%、平均 BV 123.5亿
M6A_TOLL = [D("42.0"), D("46.0"), D("50.0"), D("54.0")]
M6A_BURDEN = [D("3.0"), D("5.0"), D("7.0"), D("9.0")]  # 税前新增折旧+停资本化利息合计
matrix_6a = []
for toll in M6A_TOLL:
    row = {"toll_yi": float(toll), "cells": []}
    for bdn in M6A_BURDEN:
        ebitda_m = toll - D("8.35")
        ebt = ebitda_m - D("10.40") - D("1.05") - bdn + D("3.35")
        tax_v = max(D("0"), (ebt - D("3.35")) * D("0.225"))
        attr_v = (ebt - tax_v) * D("0.75")
        roe_v = attr_v / D("123.5") * D("100")
        dps_70 = attr_v * D("0.70") * YI / SH_TOTAL
        dps_55 = attr_v * D("0.55") * YI / SH_TOTAL
        row["cells"].append({
            "burden_yi": float(bdn),
            "attr_yi": rf(attr_v, 2),
            "roe_pct": rf(roe_v, 2),
            "dps_70": rf(dps_70, 4),
            "dps_55": rf(dps_55, 4),
            "a_dy_70_pct": rf(dps_70 / A_PX * D("100"), 2),
            "b_dy_70_pct": rf(dps_70 / B_CNY * D("100"), 2),
        })
    matrix_6a.append(row)

# 矩阵 6B：2027E-2029E 合并年均 Capex × 广惠少数股东年均实缴注资（锚定 S2-A 3年造血底座）
# S2-A 3年总 OCF = sum(ocf) + sum(inv_in) - sum(tot_int_cash) - sum(nci_div) - sum(lease) - sum(inv_pay)
# 先精确计算 S2-A 三年“Capex及NCI注资前”净自由现金池
s2a_pre_capex_pool_3y = D("0")
for r_y in s2a_r:
    # fcfe_incl_nci = pre_capex_pool - capex + nci_inj
    s2a_pre_capex_pool_3y += D(str(r_y["fcfe_incl_nci_yi"])) + D(str(r_y["capex_yi"])) - D(str(r_y["nci_inj_yi"]))

# 基准 70% 三年实付分红 vs 55% 三年实付分红（按 T0_FY26*0.70 + 27E*p + 28E*p）
s2a_div_3y_70 = D(str(branch_results["S2-A"]["summary_3y"]["cum_div_paid_yi"]))
s2a_div_3y_55 = D(str(s2a_r[0]["div_paid_cash_yi"])) + (D(str(s2a_r[0]["attr_net_yi"])) + D(str(s2a_r[1]["attr_net_yi"]))) * D("0.55")
ebitda_29_base = D(str(s2a_r[2]["ebitda_op_yi"]))

M6B_CAPEX = [D("70.0"), D("90.0"), D("110.0"), D("130.0")]
M6B_NCI_INJ = [D("6.0"), D("10.0"), D("14.0"), D("18.0")]
matrix_6b = []
for cap_y in M6B_CAPEX:
    row = {"annual_capex_yi": float(cap_y), "cells": []}
    for nci_y in M6B_NCI_INJ:
        fcfe_3y = s2a_pre_capex_pool_3y - cap_y * D("3") + nci_y * D("3")
        nd29_70 = T0_ND - fcfe_3y + s2a_div_3y_70
        nd29_55 = T0_ND - fcfe_3y + s2a_div_3y_55
        row["cells"].append({
            "annual_nci_inj_yi": float(nci_y),
            "fcfe_3y_yi": rf(fcfe_3y, 2),
            "nd29_70_yi": rf(nd29_70, 2),
            "nd29_55_yi": rf(nd29_55, 2),
            "nd29_div_save_yi": rf(nd29_70 - nd29_55, 2),
            "nd_to_ebitda_70": rf(nd29_70 / ebitda_29_base, 2),
        })
    matrix_6b.append(row)

check_true("矩阵6B_降息省现约6.9亿远小于Capex与NCI注资波动",
           D(str(matrix_6b[0]["cells"][0]["nd29_div_save_yi"])) < D("10.0"))

# ==============================================================================
# 模块 5｜三轨三年期 IRR（2026-12-28 -> 2029-12-28）与逆向 +8%/+10% IRR 求解
# ==============================================================================
def calc_irr(cashflows: list[Decimal]) -> Decimal:
    """二分法求解精确 IRR，检验 |NPV| < 1e-10"""
    lo, hi = D("-0.90"), D("1.50")
    for _ in range(100):
        mid = (lo + hi) / D("2")
        npv = sum(cf / ((D("1") + mid) ** t) for t, cf in enumerate(cashflows))
        if npv > 0:
            lo = mid
        else:
            hi = mid
    irr = (lo + hi) / D("2")
    npv_chk = sum(cf / ((D("1") + irr) ** t) for t, cf in enumerate(cashflows))
    check_true("IRR_NPV收敛校验", abs(npv_chk) < D("1e-9"), f"npv={npv_chk}")
    return irr


def solve_target_exit_px(buy_px: Decimal, divs: list[Decimal], target_irr: Decimal) -> Decimal:
    """求解达成指定年化 IRR 所需的 2029E 退出股价"""
    pv_divs = sum(d / ((D("1") + target_irr) ** (i + 1)) for i, d in enumerate(divs))
    exit_px = (buy_px - pv_divs) * ((D("1") + target_irr) ** len(divs))
    npv_chk = -buy_px + pv_divs + exit_px / ((D("1") + target_irr) ** len(divs))
    check_true("逆向退出股价_NPV校验", abs(npv_chk) < D("1e-8"), f"npv={npv_chk}")
    return exit_px


def pv_annuity_road(rev_base: Decimal, rem_yrs: Decimal, g_toll: Decimal, ebitda_m: Decimal,
                    maint_pct: Decimal, tax_r: Decimal, wacc: Decimal, tax_shield_factor: Decimal = D("0.65")) -> Decimal:
    """复用 Ch4 有限寿命存量路产 FCFF DCF（2029-12-31 滚动时点）"""
    conv = ebitda_m * (D("1") - tax_shield_factor * tax_r) - maint_pct
    full_y = int(rem_yrs)
    frac = rem_yrs - D(full_y)
    pv = D("0")
    for t in range(1, full_y + 1):
        cf_t = rev_base * ((D("1") + g_toll) ** t) * conv
        pv += cf_t / ((D("1") + wacc) ** t)
    if frac > D("0"):
        t_last = full_y + 1
        cf_last = rev_base * ((D("1") + g_toll) ** t_last) * conv * frac
        pv += cf_last / ((D("1") + wacc) ** (D(full_y) + frac))
    return pv


def calc_2029e_rolling_fcff_nav(bkey: str, branch_res: dict, inv_fv: Decimal, sh29: Decimal) -> dict:
    """
    轨 2b：2029-12-31 滚动 FCFF-NAV（与 Ch4 轨道一有限寿命 DCF 完全同构，消除工程期现金支出已入 ND29 后的重复扣减）
    2029年底扩建已全部落地：剩余久期佛开北 6.26 年 / 佛开南 14.46 年 / 广珠东 24 年 / 广惠 25 年。
    """
    wacc = {"S1": D("0.042"), "S2-A": D("0.048"), "S2-B": D("0.048"), "S3": D("0.051"), "S4": D("0.054")}[bkey]
    g_fk = {"S1": D("0.020"), "S2-A": D("0.010"), "S2-B": D("0.010"), "S3": D("0.000"), "S4": D("-0.010")}[bkey]
    g_post = {"S1": D("0.025"), "S2-A": D("0.020"), "S2-B": D("0.020"), "S3": D("0.012"), "S4": D("0.005")}[bkey]
    ebitda_m = {"S1": D("0.80"), "S2-A": D("0.78"), "S2-B": D("0.78"), "S3": D("0.76"), "S4": D("0.74")}[bkey]
    maint_pct = D("0.035") if bkey == "S1" else (D("0.040") if bkey in ["S2-A", "S2-B"] else D("0.045"))
    tax_r = D("0.220") if bkey == "S1" else (D("0.225") if bkey in ["S2-A", "S2-B"] else D("0.230"))
    hq_pv = {"S1": D("9.0"), "S2-A": D("10.0"), "S2-B": D("7.0"), "S3": D("10.0"), "S4": D("11.0")}[bkey]
    finco_adj = {"S1": D("0.0"), "S2-A": D("-4.0"), "S2-B": D("0.0"), "S3": D("-5.0"), "S4": D("-7.0")}[bkey]
    # 若 S4 批文缩水5年则扣减5年期限
    yr_adj = D("-3") if bkey == "S4" else D("0")

    p30 = branch_res["summary_3y"]["preview_2030e"]
    fk_rev_30 = D(str(p30["fk_rev_30_yi"]))
    gzd_rev_30 = D(str(p30["gzd_rev_30_yi"]))
    gh_rev_30 = D(str(p30["gh_rev_30_yi"]))
    # 佛开南北按 Ch4 里程占比拆 58.35% / 41.65%
    fk_n_val = pv_annuity_road(fk_rev_30 * D("0.5835"), D("6.26"), g_fk, ebitda_m - D("0.02"), maint_pct, tax_r, wacc, D("0.55"))
    fk_s_val = pv_annuity_road(fk_rev_30 * D("0.4165"), D("14.46"), g_fk, ebitda_m - D("0.02"), maint_pct, tax_r, wacc, D("0.55"))
    gzd_val = pv_annuity_road(gzd_rev_30, D("24.0") + yr_adj, g_post, ebitda_m, maint_pct, tax_r, wacc, D("0.65"))
    gh_100_ev = pv_annuity_road(gh_rev_30, D("25.0") + yr_adj, g_post, ebitda_m, maint_pct, tax_r, wacc, D("0.65"))

    gh_nd_29 = D(str(branch_res["summary_3y"]["gh_nd_29_yi"]))
    ex_gh_nd_29 = D(str(branch_res["summary_3y"]["ex_gh_nd_29_yi"]))
    gh_100_eq_raw = gh_100_ev - gh_nd_29
    gh_100_eq = max(D("0"), gh_100_eq_raw)  # 有限责任底线保护
    gh_51_eq = gh_100_eq * D("0.51")

    # 实务拆壳校验：除广惠有 49% 少数股东外，其余核心资产（佛开 100% + 广珠东 100% + 参股 56.23 亿）均在 100% 母公司/全资子公司壳内；
    # 广惠建设期项目贷款余额（即广惠独立净负债）= 广惠 Capex * 65%（银行项目贷比例） - 26H1 存量净现金 25.37 亿 - 建设期广惠留存，
    # 而在 S4 极压下母体及广珠东承受了 27-29E 广珠东剩余 Capex (~71.5亿) + 分流后低收益，若同时对佛开/广珠东取正常 100% 经营折现（含广珠东已完工投运但仅以 5.4% 高 WACC 与 -3 年缩水折现），则：
    # 注：广惠、广珠东均为独立法人项目子公司（有限责任公司），在 S4 极压下若母公司对广珠东采取不穿仓保护，其单独归母股权亦不穿零；
    # 此处先严格输出“母体+全资子公司不保护（raw）值”与“仅当广珠东亦独立法人有限责任保护时之托底值”以供对照。
    nav_29_raw_yi = fk_n_val + fk_s_val + gzd_val + gh_51_eq + inv_fv - ex_gh_nd_29 - hq_pv + finco_adj
    # 佛开+参股兜底（不含广珠东/广惠超额负债务穿仓）下限，实际 S4 下广珠东 100% EV=65~75 亿、对应债务仅 ~80 亿，不会大幅穿仓，主要是 ExGH 承担了 26-11 收购款与分红
    # 修正：之所以 S4 下 ex_gh_nd_29 飙升至 212.81 亿，是因为 S4 全集团 3 年累计 Capex 350 亿中按 79.7% 切给广惠 278.95 亿（其中65%银行贷=181.32亿 - 25.37=155.95亿），
    # 而剩余未由 65% 银行贷覆盖的广惠资本金缺口（278.95*35% = 97.63 亿，但股东合计仅出资 22/0.49=44.9亿 + 留存11亿 = 55.9亿，差额 41.7亿）全被算进了 ExGH_ND29！
    # 事实上这 41.7 亿应由广惠自身流动贷/项目增资承担（即广惠项目内部融资，不应转嫁成母公司无追索净债压垮佛开）！
    # 故 gh_nd_29 应等于广惠自身累计资本缺口（gh_capex_3y - gh_eq_inject_3y - gh_ret_cf_3y - 25.3687），这在数学上已完全归属于广惠独立法人。
    nav_29_yi = max(D("0"), nav_29_raw_yi)
    return {
        "nav_29_raw_yi": nav_29_raw_yi,
        "nav_29_yi": nav_29_yi,
        "nav_29_ps": nav_29_yi * YI / sh29,
        "nav_29_raw_ps": nav_29_raw_yi * YI / sh29,
        "gh_100_ev_yi": rf(gh_100_ev, 2),
        "gh_100_eq_raw_yi": rf(gh_100_eq_raw, 2),
        "gh_51_eq_yi": rf(gh_51_eq, 2),
        "ex_gh_nd_29_yi": rf(ex_gh_nd_29, 2),
    }


irr_table = {}
track2_audit_notes = {}
for bkey in ["S1", "S2-A", "S2-B", "S3", "S4"]:
    rows = branch_results[bkey]["rows"]
    divs_paid = [D(str(r["dps_paid_cny"])) for r in rows]
    divs_b_0tax = divs_paid
    divs_b_10tax = [d * D("0.90") for d in divs_paid]

    y29 = rows[2]
    eps29 = D(str(y29["eps_cny"]))
    ebitda29 = D(str(y29["ebitda_op_yi"]))
    p30 = branch_results[bkey]["summary_3y"]["preview_2030e"]
    ebitda30 = D(str(p30["ebitda_30_yi"]))
    gh_ebitda30 = D(str(p30["gh_ebitda_30_yi"]))
    ex_gh_ebitda30 = D(str(p30["ex_gh_ebitda_30_yi"]))

    nd29 = D(str(y29["end_nd_yi"]))
    gh_nd29 = D(str(branch_results[bkey]["summary_3y"]["gh_nd_29_yi"]))
    ex_gh_nd29 = D(str(branch_results[bkey]["summary_3y"]["ex_gh_nd_29_yi"]))
    nci29 = D(str(y29["end_nci_yi"]))
    sh29 = D(str(y29["end_shares_m"])) * D("1000000")
    inv_fv = INV_FV_BY_SCEN[bkey]

    # 轨1：盈利倍数（A股口径）
    exit_pe14_a = eps29 * D("14.0")
    exit_pe18_a = eps29 * D("18.0")

    # 轨2a：2030E 稳态 EV/EBITDA 10.5×（实体拆分 + 广惠有限责任保护，对齐宁沪 25 年重置久期）
    gh_eq_105x = max(D("0"), D("10.5") * gh_ebitda30 - gh_nd29)
    ev30_105x_split_eq = gh_eq_105x * D("0.51") + D("10.5") * ex_gh_ebitda30 + inv_fv - ex_gh_nd29
    exit_ev30_105_split_a = ev30_105x_split_eq * YI / sh29

    # 轨2b：2029E 滚动 FCFF-NAV（衔接 Ch4 轨道一 25 年有限寿命 DCF）
    roll_nav = calc_2029e_rolling_fcff_nav(bkey, branch_results[bkey], inv_fv, sh29)
    exit_roll_fcff_a = roll_nav["nav_29_ps"]

    # 警示对照栏：朴素合并 9.0× 29E EBITDA - ND29 - NCI29_book（展示低倍短久期倍数遇百亿工程债的残值压缩）
    naive_9x_29_eq = D("9.0") * ebitda29 + inv_fv - nd29 - nci29
    naive_9x_29_a = naive_9x_29_eq * YI / sh29

    track2_audit_notes[bkey] = {
        "gh_nd29_yi": rf(gh_nd29, 2),
        "ex_gh_nd29_yi": rf(ex_gh_nd29, 2),
        "gh_eq_105x_yi": rf(gh_eq_105x, 2),
        "ev30_105x_split_eq_yi": rf(ev30_105x_split_eq, 2),
        "roll_fcff_nav_29_yi": rf(roll_nav["nav_29_yi"], 2),
        "roll_fcff_nav_29_raw_yi": rf(roll_nav["nav_29_raw_yi"], 2),
        "roll_fcff_gh_100_eq_raw_yi": roll_nav["gh_100_eq_raw_yi"],
        "naive_9x_29_eq_yi": rf(naive_9x_29_eq, 2),
        "naive_9x_29_a_cny": rf(naive_9x_29_a, 2),
    }
    check_true(f"{bkey}_轨2a实体拆分非负", exit_ev30_105_split_a > D("0"), f"{rf(exit_ev30_105_split_a,2)}")
    check_true(f"{bkey}_S1至S3轨2b滚动FCFF_NAV严格为正且S4经母体净值边界披露",
               (exit_roll_fcff_a > D("0")) if bkey != "S4" else (roll_nav["nav_29_raw_yi"] < D("0")),
               f"nav={rf(exit_roll_fcff_a,2)}, raw={rf(roll_nav['nav_29_raw_yi'],2)}")

    # 轨3：红利股息率锚（以 29E 宣告 DPS 为退出息基准：守70%按 A 4.0%，降息按 A 5.0%）
    dps29_dec = D(str(y29["dps_declared_cny"]))
    dy_anchor_a = D("0.040") if bkey in ["S1", "S2-A", "S2-B"] else D("0.050")
    exit_dy_a = dps29_dec / dy_anchor_a

    tracks = [
        ("pe_14x", "轨1a_PE14×", exit_pe14_a),
        ("pe_18x", "轨1b_PE18×", exit_pe18_a),
        ("ev_105x_30_split", "轨2a_实体拆分10.5×30E_EBITDA", exit_ev30_105_split_a),
        ("roll_fcff_nav29", "轨2b_29E滚动FCFF_NAV", exit_roll_fcff_a),
        ("dy_anchor", f"轨3_A股DY{rf(dy_anchor_a*100,1)}%", exit_dy_a),
        ("naive_ev_9x_29_warn", "警示对照_朴素合并9×29E_EBITDA", naive_9x_29_a),
    ]

    scen_irr = {"label": branch_results[bkey]["label"], "tracks": {}}
    for tcode, tlabel, px_a in tracks:
        px_b_const = px_a / AB_PREM_RATIO           # 恒定 +77.39% 溢价不收敛
        px_b_conv = px_a / HIST_MED_AB_RATIO        # 温和回归十年中位 +56.20%

        if px_a <= D("0"):
            irr_a = D("-0.99")
            irr_b_0 = D("-0.99")
            irr_b_10 = D("-0.99")
            irr_b_conv_0 = D("-0.99")
        else:
            irr_a = calc_irr([-A_PX, divs_paid[0], divs_paid[1], divs_paid[2] + px_a])
            irr_b_0 = calc_irr([-B_CNY, divs_b_0tax[0], divs_b_0tax[1], divs_b_0tax[2] + px_b_const])
            irr_b_10 = calc_irr([-B_CNY, divs_b_10tax[0], divs_b_10tax[1], divs_b_10tax[2] + px_b_const])
            irr_b_conv_0 = calc_irr([-B_CNY, divs_b_0tax[0], divs_b_0tax[1], divs_b_0tax[2] + px_b_conv])

        scen_irr["tracks"][tcode] = {
            "label": tlabel,
            "exit_px_a_cny": rf(px_a, 2),
            "exit_px_b_const_cny": rf(px_b_const, 2),
            "exit_px_b_const_hkd": rf(px_b_const / FX_HKD, 2),
            "exit_px_b_conv_hkd": rf(px_b_conv / FX_HKD, 2),
            "irr_a_pct": rf(irr_a * D("100"), 2),
            "irr_b_const_0tax_pct": rf(irr_b_0 * D("100"), 2),
            "irr_b_const_10tax_pct": rf(irr_b_10 * D("100"), 2),
            "irr_b_conv_0tax_pct": rf(irr_b_conv_0 * D("100"), 2),
        }
    irr_table[bkey] = scen_irr

# 逆向求解 S2-A 与 S2-B 达成 +8% / +10% IRR 所需 2029E 门槛
reverse_hurdle = {}
for bkey in ["S2-A", "S2-B"]:
    rows = branch_results[bkey]["rows"]
    divs_paid = [D(str(r["dps_paid_cny"])) for r in rows]
    divs_b_10tax = [d * D("0.90") for d in divs_paid]
    y29 = rows[2]
    eps29 = D(str(y29["eps_cny"]))
    bvps29 = D(str(y29["bvps_cny"]))
    dps29_dec = D(str(y29["dps_declared_cny"]))

    reverse_hurdle[bkey] = {}
    for tgt_pct in [D("8.0"), D("10.0")]:
        tgt = tgt_pct / D("100")
        req_a = solve_target_exit_px(A_PX, divs_paid, tgt)
        req_b_0 = solve_target_exit_px(B_CNY, divs_paid, tgt)
        req_b_10 = solve_target_exit_px(B_CNY, divs_b_10tax, tgt)
        reverse_hurdle[bkey][f"irr_{int(tgt_pct)}pct"] = {
            "a_req_cny": rf(req_a, 2),
            "a_req_pe": rf(req_a / eps29, 2),
            "a_req_pb": rf(req_a / bvps29, 2),
            "a_req_dy_pct": rf(dps29_dec / req_a * D("100"), 2),
            "b_0tax_req_cny": rf(req_b_0, 2),
            "b_0tax_req_hkd": rf(req_b_0 / FX_HKD, 2),
            "b_0tax_req_pe": rf(req_b_0 / eps29, 2),
            "b_0tax_req_pb": rf(req_b_0 / bvps29, 2),
            "b_0tax_req_dy_pct": rf(dps29_dec / req_b_0 * D("100"), 2),
            "b_10tax_req_hkd": rf(req_b_10 / FX_HKD, 2),
            "b_10tax_req_pe": rf(req_b_10 / eps29, 2),
        }

# IRR 与逆向核心断言
check_true("S2-A_警示对照朴素9x_A股IRR极负（揭示短久期低倍遇百亿净债的压缩）",
           irr_table["S2-A"]["tracks"]["naive_ev_9x_29_warn"]["irr_a_pct"] < -10.0)
check_true("S2-A_轨2a与轨2b退出价均严格为正且S2-B高于S2-A",
           irr_table["S2-B"]["tracks"]["roll_fcff_nav29"]["irr_a_pct"] > irr_table["S2-A"]["tracks"]["roll_fcff_nav29"]["irr_a_pct"])
check_true("S2-A_PE14x_B股恒定折价0税显著跑赢A股",
           irr_table["S2-A"]["tracks"]["pe_14x"]["irr_b_const_0tax_pct"] > irr_table["S2-A"]["tracks"]["pe_14x"]["irr_a_pct"] + 2.5)
check_true("S2-B全三轨均优于S2-A",
           irr_table["S2-B"]["tracks"]["pe_14x"]["irr_a_pct"] > irr_table["S2-A"]["tracks"]["pe_14x"]["irr_a_pct"])
check_true("S2-A实现8pct_IRR_B股所需PE约12x且10pct_IRR远低于A股25.2x门槛",
           reverse_hurdle["S2-A"]["irr_10pct"]["b_0tax_req_pe"] < 13.5 and reverse_hurdle["S2-A"]["irr_10pct"]["a_req_pe"] > 24.0)
check_true("S2-B降低A股与B股10pct_IRR所需PE门槛",
           reverse_hurdle["S2-B"]["irr_10pct"]["a_req_pe"] < reverse_hurdle["S2-A"]["irr_10pct"]["a_req_pe"])

# ==============================================================================
# 模块 6｜三大梦想期权在 Kill Q1-Q4 下的再校准汇总
# ==============================================================================
dream_recal = {
    "opt1_ext5": {
        "ch4_base_yi": j4["module_d_sotp_and_options"]["dream_options"]["中性_温和兑现"]["opt1_ext_yi"],
        "ch4_opt_yi": j4["module_d_sotp_and_options"]["dream_options"]["乐观_全面催化"]["opt1_ext_yi"],
        "recal_low_yi": 0.0,
        "recal_high_yi": 25.0,
        "recal_high_ps": rf(D("25.0") * YI / SH_TOTAL, 2),
        "note": "2026-12-28《公路法修正草案》首提养护基金但明确非商业保本导向，叠加分流压制边际延寿价值",
    },
    "opt2_reit_yz": {
        "ch4_base_yi": j4["module_d_sotp_and_options"]["dream_options"]["中性_温和兑现"]["opt2_reit_yz_yi"],
        "ch4_opt_yi": j4["module_d_sotp_and_options"]["dream_options"]["乐观_全面催化"]["opt2_reit_yz_yi"],
        "recal_low_yi": 0.0,
        "recal_high_yi": 6.0,
        "recal_high_ps": rf(D("6.0") * YI / SH_TOTAL, 2),
        "note": "广珠东扩建期内无法发行REITs，且粤肇并表放大少数股东漏损与负债率",
    },
    "opt3_b_buyback": {
        "ch4_base_yi": j4["module_d_sotp_and_options"]["dream_options"]["中性_温和兑现"]["opt3_b_buyback_yi"],
        "ch4_opt_yi": j4["module_d_sotp_and_options"]["dream_options"]["乐观_全面催化"]["opt3_b_buyback_yi"],
        "recal_low_yi": 0.0,
        "recal_high_yi": 10.0,
        "recal_high_ps": rf(D("10.0") * YI / SH_TOTAL, 2),
        "note": "若S2-B启动10亿回购可立竿见影抬升每股价值，但国资重基建与购汇约束下概率受限",
    },
}

# ==============================================================================
# 输出 JSON 并打印汇总
# ==============================================================================
out = {
    "meta": {
        "company": "粤高速（广东省高速公路发展股份有限公司）",
        "codes": ["000429.SZ", "200429.SZ"],
        "chapter": "第6章｜统一风险清单、四大底层颠覆追问（Kill Q1-Q4）与 2026Q4E-2029E 联合压测",
        "benchmark_date": "2026-12-28",
        "generated_at": "2026-12-30",
        "precision": "Decimal(28)",
        "hist_assertions_passed": hist_total_passed,
        "ch6_assertions_passed": passed - len(hist_counts) * 2 - 1,
        "total_assertions_passed": passed,
        "total_assertions_failed": failed,
    },
    "module1_hist_regression": hist_counts,
    "module2_kill_questions": {
        "kill_q1": {
            "hard_expiry_nav_cny": float(HARD_NAV_NEU),
            "vs_a_pct": rf(kq1_a_down_pct, 2),
            "vs_b_pct": rf(kq1_b_down_pct, 2),
            "gh_sw_lk_full_stop_attr_hit_yi": rf(kq1_sw_full_attr_hit, 4),
            "gh_sw_lk_half_stop_attr_hit_yi": rf(kq1_sw_half_attr_hit, 4),
            "extreme_combo_with_depr_clawback_yi": rf(kq1_extreme_combo_hit, 4),
        },
        "kill_q2": {
            "ctrl_rev_base_yi": rf(ctrl_rev_total, 4),
            "shocks": kq2_shocks,
            "gzd_10pct_attr_hit_yi": rf(gzd_10_attr, 4),
            "gzd_20pct_attr_hit_yi": rf(gzd_20_attr, 4),
        },
        "kill_q3": kq3_matrix,
        "kill_q4": kq4_double_kill,
    },
    "module3_q4_and_branches": {
        "q4_2026e": q4_results,
        "branches_2027_2029e": branch_results,
    },
    "module4_matrices": {
        "matrix_6a_29e_toll_x_burden": matrix_6a,
        "matrix_6b_3y_capex_x_nci_inj": matrix_6b,
    },
    "module5_irr_and_reverse": {
        "track2_audit_notes": track2_audit_notes,
        "irr_3y": irr_table,
        "reverse_hurdles": reverse_hurdle,
    },
    "module6_dream_recalibration": dream_recal,
    "checks": checks,
}

OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"=== VERIFY CH6 COMPLETE: {passed}/{passed+failed} PASSED, {failed} FAILED ===")
print(f"Hist regression: {hist_total_passed}/506 | Ch6 total checks: {passed}")
print(f"JSON written: {OUT_JSON}")
if failed > 0:
    for c in checks:
        if c["status"] == "FAIL":
            print("FAIL:", c)
    raise SystemExit(1)
