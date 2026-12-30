# -*- coding: utf-8 -*-
"""
长鑫科技 (688825.SH) 投研总结与价值判断《绝对中性价复算》脚本
基准日锚：2026-12-29 收盘价 36.67 元（CFETS 2026-12-29 09:15 USD/CNY = 6.7002）
纯 Python 标准库 + 28 位 Decimal 运算，零第三方依赖。
输出：长鑫科技_绝对中性价复算_20261230.json
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CH0_JSON = os.path.join(BASE_DIR, "长鑫科技_立项复算_20261230.json")
CH1_JSON = os.path.join(BASE_DIR, "长鑫科技_第一章三厂产权产品代际与经销渠道复算_20261230.json")
CH2_JSON = os.path.join(BASE_DIR, "长鑫科技_第二章DRAM周期动力学折旧曲线与梦想期权复算_20261230.json")
CH3_JSON = os.path.join(BASE_DIR, "长鑫科技_第三章资产负债表排雷税盾与TrueFCFE复算_20261230.json")
CH4_JSON = os.path.join(BASE_DIR, "长鑫科技_第四章估值体系防双计SOTP与全球存储龙头横比复算_20261230.json")
CH5_JSON = os.path.join(BASE_DIR, "长鑫科技_第五章无实控人治理兆易关联生态与天量解禁博弈复算_20261230.json")
CH6_JSON = os.path.join(BASE_DIR, "长鑫科技_第六章统一风险清单与2026Q4_2029E联合压测复算_20261230.json")
OUT_JSON = os.path.join(BASE_DIR, "长鑫科技_绝对中性价复算_20261230.json")


def D(x):
    return Decimal(str(x))


def q(val, digits="0.01"):
    return str(val.quantize(D(digits), rounding=ROUND_HALF_UP))


def d_pow(base, exp):
    return (base.ln() * exp).exp()


YI = D("100000000")
checks = {"passed": 0, "failed": 0, "failures": []}


def check_eq(name, actual, expected, tol=D("0.01")):
    diff = abs(actual - expected)
    if diff <= tol:
        checks["passed"] += 1
    else:
        checks["failed"] += 1
        checks["failures"].append(
            f"EQ FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}"
        )


def check_true(name, cond, detail=""):
    if cond:
        checks["passed"] += 1
    else:
        checks["failed"] += 1
        checks["failures"].append(f"TRUE FAIL [{name}]: {detail}")


with open(CH0_JSON, "r", encoding="utf-8") as fh:
    ch0 = json.load(fh)
with open(CH1_JSON, "r", encoding="utf-8") as fh:
    ch1 = json.load(fh)
with open(CH2_JSON, "r", encoding="utf-8") as fh:
    ch2 = json.load(fh)
with open(CH3_JSON, "r", encoding="utf-8") as fh:
    ch3 = json.load(fh)
with open(CH4_JSON, "r", encoding="utf-8") as fh:
    ch4 = json.load(fh)
with open(CH5_JSON, "r", encoding="utf-8") as fh:
    ch5 = json.load(fh)
with open(CH6_JSON, "r", encoding="utf-8") as fh:
    ch6 = json.load(fh)

# ==============================================================================
# 0. 全系列跨章基准锚零漂移校验（立项 + Ch1-Ch6）
# ==============================================================================
px = D(ch0["market_and_fx"]["close_20261229"])
sh_total = D(ch0["market_and_fx"]["total_shares"])
sh_yi = sh_total / YI
mcap_yi = D(ch0["market_and_fx"]["mcap_yi"])
usd_cny = D(ch0["market_and_fx"]["fx_cfets_20261229_0915"]["USD/CNY"])
mcap_usd_yi = mcap_yi / usd_cny
ipo_px = D("8.66")
ipo_mcap_yi = ipo_px * sh_yi
high_px = D("61.80")
dd_from_high_pct = (px / high_px - D("1")) * D("100")

eq_par_26q3_yi = D(ch6["anchors"]["eq_par_26q3_yi"])
bvps_26q3 = eq_par_26q3_yi / sh_yi
eq_par_26ye_s2_yi = D(ch6["fy2026_landing_table_a"]["S2"]["end26_eq_par_yi"])
bvps_26ye_s2 = eq_par_26ye_s2_yi / sh_yi

check_eq("Anchor_px", px, D("36.67"), D("0"))
check_eq("Anchor_sh_yi", sh_yi, D("678.84099077"), D("0.0001"))
check_eq("Anchor_mcap", px * sh_yi, mcap_yi, D("0.01"))
check_eq("Anchor_mcap_usd", mcap_usd_yi, D("3715.28"), D("0.02"))
check_eq("Anchor_dd_high", dd_from_high_pct, D("-40.66"), D("0.01"))
check_eq("Anchor_bvps_q3", bvps_26q3, D("3.7840"), D("0.0005"))
check_eq("Anchor_bvps_26ye", bvps_26ye_s2, D("4.5171"), D("0.0005"))

# 校验前七份脚本断言计数
prior_assertions = {
    "ch0_setup": int(ch0["meta"]["assertions_passed"]),
    "ch1": int(ch1["meta"]["assertions_passed"]),
    "ch2": int(ch2["meta"]["assertions_passed"]),
    "ch3": int(ch3["meta"]["assertions_passed"]),
    "ch4": int(ch4["meta"]["assertions_passed"]),
    "ch5": int(ch5["checks"]["passed"]),
    "ch6": int(ch6["checks"]["passed"]),
}
prior_total = sum(prior_assertions.values())
check_eq("Prior_total_assertions", D(prior_total), D("1529"), D("0"))

# 承接 Ch4 / Ch6 核心 SOTP 与防双计锚
val_fabs_base_yi = D(ch4["sotp_scenarios"]["base"]["val_fabs_true_yi"])  # 4770.42
opt_ch2_base_yi = D(ch4["sotp_scenarios"]["base"]["dream_options_yi"])  # 456.17
opt_ch6_cautious_yi = D(ch6["dream_options_recalibrated"]["post_kill_total_yi"]["cautious"])  # -250.00
opt_ch6_base_yi = D(ch6["dream_options_recalibrated"]["post_kill_total_yi"]["base"])  # 122.91
opt_ch6_opt_yi = D(ch6["dream_options_recalibrated"]["post_kill_total_yi"]["optimistic"])  # 1060.23
gov_disc_rate = D("0.10")
nc_nodbl_base_yi = D("662.135")  # Ch4 base midpoint of 639.94 - 684.33

check_eq("Ch4_val_fabs_base", val_fabs_base_yi, D("4770.42"), D("0.01"))
check_eq("Ch4_opt_ch2_base", opt_ch2_base_yi, D("456.17"), D("0.01"))
check_eq("Ch6_opt_base", opt_ch6_base_yi, D("122.91"), D("0.01"))
check_eq("Ch4_sotp_base_recheck", (val_fabs_base_yi + opt_ch2_base_yi) * (D("1") - gov_disc_rate) + nc_nodbl_base_yi, D("5366.07"), D("0.02"))

# ==============================================================================
# 1. 主裁决锚：跨周期动态绝对中性价（防双计）
# ==============================================================================
# 1A. 静态底盘（Kill 校准版 vs Ch4 原版）
static_kill_base_yi = (val_fabs_base_yi + opt_ch6_base_yi) * (D("1") - gov_disc_rate) + nc_nodbl_base_yi
static_kill_base_ps = static_kill_base_yi / sh_yi

static_ch4_base_yi = D(ch4["sotp_scenarios"]["base"]["sotp_true_yi"])
static_ch4_base_ps = static_ch4_base_yi / sh_yi

check_eq("Static_kill_base_yi", static_kill_base_yi, D("5066.13"), D("0.05"))
check_eq("Static_kill_base_ps", static_kill_base_ps, D("7.46"), D("0.01"))
check_eq("Static_ch4_base_ps", static_ch4_base_ps, D("7.90"), D("0.01"))

# 1B. 2026Q4E-2029E 过渡期超额归母 True FCFE 现值（高于 2000 亿强常态 329.84 亿/年部分，WACC=9.5%）
steady_fcfe_annual_yi = D("329.84")
steady_fcfe_qtr_yi = steady_fcfe_annual_yi / D("4")
wacc_neutral = D("0.095")
attr_q3_pct = D("0.6117")

# 26Q4E S2 合并 FCF = 2864.46 - 2177.53 = 686.93
fcf_9m26_cons = D(ch3["cash_flow_and_fcfe"]["tracks_yi"]["9M26"]["track_a_headline_fcf_yi"])
fcf_fy26_s2_cons = D(ch6["fy2026_landing_table_a"]["S2"]["fy26_cons_fcf_yi"])
fcf_26q4_s2_cons = fcf_fy26_s2_cons - fcf_9m26_cons
fcf_26q4_s2_par = fcf_26q4_s2_cons * attr_q3_pct
excess_26q4_yi = fcf_26q4_s2_par - steady_fcfe_qtr_yi
pv_excess_26q4_yi = excess_26q4_yi  # 已落地季度末，不折现

s2_rows = ch6["three_statement_2027_2029_table_b"]["S2"]["rows"]
fcfe_27_s2 = D(s2_rows[0]["true_fcfe_par_yi"])
fcfe_28_s2 = D(s2_rows[1]["true_fcfe_par_yi"])
fcfe_29_s2 = D(s2_rows[2]["true_fcfe_par_yi"])

excess_27_yi = fcfe_27_s2 - steady_fcfe_annual_yi
excess_28_yi = fcfe_28_s2 - steady_fcfe_annual_yi
excess_29_yi = fcfe_29_s2 - steady_fcfe_annual_yi

pv_excess_27_yi = excess_27_yi / (D("1") + wacc_neutral)
pv_excess_28_yi = excess_28_yi / d_pow(D("1") + wacc_neutral, D("2"))
pv_excess_29_yi = excess_29_yi / d_pow(D("1") + wacc_neutral, D("3"))

pv_excess_total_yi = pv_excess_26q4_yi + pv_excess_27_yi + pv_excess_28_yi + pv_excess_29_yi
pv_excess_total_ps = pv_excess_total_yi / sh_yi

check_eq("Excess_26q4_yi", excess_26q4_yi, D("337.74"), D("0.05"))
check_eq("PV_excess_27_yi", pv_excess_27_yi, D("393.76"), D("0.05"))
check_eq("PV_excess_28_yi", pv_excess_28_yi, D("64.58"), D("0.05"))
check_eq("PV_excess_29_yi", pv_excess_29_yi, D("82.18"), D("0.05"))
check_eq("PV_excess_total_yi", pv_excess_total_yi, D("878.26"), D("0.10"))

# 1C. 主裁决绝对中性价
neutral_main_yi = static_kill_base_yi + pv_excess_total_yi
neutral_main_ps = neutral_main_yi / sh_yi
premium_vs_neutral_pct = (px / neutral_main_ps - D("1")) * D("100")
mcap_over_neutral_mult = px / neutral_main_ps
downside_to_neutral_pct = (neutral_main_ps / px - D("1")) * D("100")
neutral_vs_ipo_pct = (neutral_main_ps / ipo_px - D("1")) * D("100")

neutral_ch4_plus_excess_yi = static_ch4_base_yi + pv_excess_total_yi
neutral_ch4_plus_excess_ps = neutral_ch4_plus_excess_yi / sh_yi

check_eq("Neutral_main_yi", neutral_main_yi, D("5944.39"), D("0.20"))
check_eq("Neutral_main_ps", neutral_main_ps, D("8.76"), D("0.02"))
check_eq("Neutral_ch4_excess_ps", neutral_ch4_plus_excess_ps, D("9.20"), D("0.02"))
check_eq("Mcap_over_neutral", mcap_over_neutral_mult, D("4.19"), D("0.02"))
check_eq("Downside_to_neutral", downside_to_neutral_pct, D("-76.12"), D("0.10"))

# ==============================================================================
# 2. 五把独立估值尺子交叉验算（收敛区间 8.0-10.5 元/股）
# ==============================================================================
# 尺子 2: Ch6 S2 基准三表 2029E 退出价（含累息 0.3888 元）按 9.5% 折现 3 年
s2_eps_29 = D(s2_rows[2]["eps_yuan"])
s2_cum_div_ps = D("0.3888")
df_3y = d_pow(D("1") + wacc_neutral, D("3"))

s2_exit_15x_tot = s2_eps_29 * D("15") + s2_cum_div_ps
s2_exit_18x_tot = s2_eps_29 * D("18") + s2_cum_div_ps
s2_exit_20x_tot = s2_eps_29 * D("20") + s2_cum_div_ps

ruler2_15x_pv = s2_exit_15x_tot / df_3y
ruler2_18x_pv = s2_exit_18x_tot / df_3y
ruler2_20x_pv = s2_exit_20x_tot / df_3y

check_eq("Ruler2_15x", ruler2_15x_pv, D("8.55"), D("0.02"))
check_eq("Ruler2_18x", ruler2_18x_pv, D("10.21"), D("0.02"))
check_eq("Ruler2_20x", ruler2_20x_pv, D("11.31"), D("0.02"))

# 尺子 3: 两阶段归母 True FCFE 折现（26Q4E 超额 + S2 27E-29E 现金流 + 2030E 永续稳态 329.84~400 亿 @ WACC 9.5%, g 3.0% + 防双计净现金 662.135 亿）
g_term = D("0.03")
pv_27_29_fcfe = (
    fcfe_27_s2 / (D("1") + wacc_neutral)
    + fcfe_28_s2 / d_pow(D("1") + wacc_neutral, D("2"))
    + fcfe_29_s2 / d_pow(D("1") + wacc_neutral, D("3"))
)

def dcf_2stage_ps(term_fcfe_yi):
    tv_29 = term_fcfe_yi * (D("1") + g_term) / (wacc_neutral - g_term)
    pv_tv = tv_29 / df_3y
    tot_yi = nc_nodbl_base_yi + fcf_26q4_s2_par + pv_27_29_fcfe + pv_tv
    return tot_yi, tot_yi / sh_yi

dcf_low_yi, dcf_low_ps = dcf_2stage_ps(D("329.84"))
dcf_high_yi, dcf_high_ps = dcf_2stage_ps(D("400.00"))
check_eq("Ruler3_dcf_low", dcf_low_ps, D("9.47"), D("0.02"))
check_eq("Ruler3_dcf_high", dcf_high_ps, D("10.72"), D("0.02"))

# 尺子 4: 全球存储同业 EV_fair 还原对标（取 Ch6/Ch4 中周期 EV 基准，加 Tier 2 净现金 1,759.83 亿后按 26Q3 归母比 61.17% 穿透）
t2_nc_26q3_yi = D("1759.83")

def peer_ev_to_ps(ev_yi):
    mcap_tot_yi = ev_yi + t2_nc_26q3_yi
    mcap_par_yi = mcap_tot_yi * attr_q3_pct
    return mcap_par_yi, mcap_par_yi / sh_yi

nanya_wpm_ev_yi = D(ch6["kill_q1_to_q4"]["kill_q2_commodity_dram_reanchor"]["ev_at_nanya_wpm_yi"])  # 7538.84
_, ruler4_nanya_ps = peer_ev_to_ps(nanya_wpm_ev_yi)

mid_ebit_5y0_yi = D(ch4["mid_cycle_ebit_benchmark"]["cxmt_mid_ebit_5y0_yi"])  # 492.57
mid_ebit_rep_yi = D(ch4["mid_cycle_ebit_benchmark"]["cxmt_mid_ebit_rep_yi"])  # 680.00
hynix_mult = D(ch4["mid_cycle_ebit_benchmark"]["hynix_ev_mid_ebit"])  # 12.97
mu_mult = D(ch4["mid_cycle_ebit_benchmark"]["mu_ev_mid_ebit"])  # 22.09

_, ruler4_hynix_5y0_ps = peer_ev_to_ps(mid_ebit_5y0_yi * hynix_mult)
_, ruler4_hynix_rep_ps = peer_ev_to_ps(mid_ebit_rep_yi * hynix_mult)
_, ruler4_mu_5y0_ps = peer_ev_to_ps(mid_ebit_5y0_yi * mu_mult)

check_eq("Ruler4_nanya", ruler4_nanya_ps, D("8.38"), D("0.02"))
check_eq("Ruler4_hynix_5y0", ruler4_hynix_5y0_ps, D("7.34"), D("0.02"))
check_eq("Ruler4_hynix_rep", ruler4_hynix_rep_ps, D("9.53"), D("0.02"))
check_eq("Ruler4_mu_5y0", ruler4_mu_5y0_ps, D("11.39"), D("0.02"))

# 尺子 5: PB-ROE 锚（26YE S2 归母 BVPS 4.5171 元，对标南亚 2.42x / 海力士 2.67x 给 2.0x-2.3x）
ruler5_pb20 = bvps_26ye_s2 * D("2.0")
ruler5_pb23 = bvps_26ye_s2 * D("2.3")
check_eq("Ruler5_pb20", ruler5_pb20, D("9.03"), D("0.01"))
check_eq("Ruler5_pb23", ruler5_pb23, D("10.39"), D("0.01"))

# ==============================================================================
# 3. 四把极端对照尺
# ==============================================================================
# 尺子 A: 周期寒冬底线（Ch4 谨慎 SOTP）
extreme_cautious_yi = D(ch4["sotp_scenarios"]["cautious"]["sotp_true_yi"])
extreme_cautious_ps = D(ch4["sotp_scenarios"]["cautious"]["sotp_true_per_share"])

# 尺子 B: 静态零余温底盘（7.46 - 7.90 元）
# 尺子 C: 乐观全期权 / AI 长牛上沿（Ch4 乐观 SOTP 17.07 元 / S1 18x-20x 折现）
extreme_opt_sotp_yi = D(ch4["sotp_scenarios"]["optimistic"]["sotp_true_yi"])
extreme_opt_sotp_ps = D(ch4["sotp_scenarios"]["optimistic"]["sotp_true_per_share"])

s1_rows = ch6["three_statement_2027_2029_table_b"]["S1"]["rows"]
s1_eps_29 = D(s1_rows[2]["eps_yuan"])
s1_cum_div_ps = D("1.0746")
s1_18x_pv = (s1_eps_29 * D("18") + s1_cum_div_ps) / df_3y
s1_20x_pv = (s1_eps_29 * D("20") + s1_cum_div_ps) / df_3y

check_eq("Extreme_cautious_ps", extreme_cautious_ps, D("3.40"), D("0.01"))
check_eq("Extreme_opt_sotp_ps", extreme_opt_sotp_ps, D("17.07"), D("0.01"))
check_eq("Extreme_s1_18x_pv", s1_18x_pv, D("16.93"), D("0.02"))
check_eq("Extreme_s1_20x_pv", s1_20x_pv, D("18.72"), D("0.02"))

# 尺子 D: 现价反推尺（Ch4）
implied_perm_fcfe_yi = D("1705.77")
premium_layer_yi = D(ch4["price_decomposition"]["scarcity_and_cycle_extrapolation_yi"])
premium_layer_ps = D(ch4["price_decomposition"]["scarcity_per_share"])
premium_layer_pct = D(ch4["price_decomposition"]["scarcity_pct_of_mcap"])

check_eq("Price_decomp_layer3_pct", premium_layer_pct, D("72.51"), D("0.01"))
check_eq("Price_decomp_layer3_ps", premium_layer_ps, D("26.59"), D("0.01"))

# ==============================================================================
# 4. 不同买入价的三年期年化 IRR 赔率阶梯矩阵
# ==============================================================================
buy_prices = [D("36.67"), D("25.00"), D("20.00"), D("15.00"), D("12.00"), D("10.00"), D("8.76"), D("8.66")]
s2_tot_15 = s2_eps_29 * D("15") + s2_cum_div_ps
s2_tot_20 = s2_eps_29 * D("20") + s2_cum_div_ps
s1_tot_15 = s1_eps_29 * D("15") + s1_cum_div_ps
s1_tot_20 = s1_eps_29 * D("20") + s1_cum_div_ps

irr_ladder = []
for bp in buy_prices:
    def calc_irr(tot_val):
        return (d_pow(tot_val / bp, D("1") / D("3")) - D("1")) * D("100")

    irr_ladder.append({
        "buy_px": q(bp, "0.01"),
        "vs_now_pct": q((bp / px - D("1")) * D("100"), "0.01"),
        "vs_neutral_pct": q((bp / neutral_main_ps - D("1")) * D("100"), "0.01"),
        "s2_15x_irr_pct": q(calc_irr(s2_tot_15), "0.01"),
        "s2_20x_irr_pct": q(calc_irr(s2_tot_20), "0.01"),
        "s1_15x_irr_pct": q(calc_irr(s1_tot_15), "0.01"),
        "s1_20x_irr_pct": q(calc_irr(s1_tot_20), "0.01"),
    })

# 校验几个关键阶梯点
check_eq("IRR_3667_s2_15", D(irr_ladder[0]["s2_15x_irr_pct"]), D("-32.59"), D("0.05"))
check_eq("IRR_3667_s1_20", D(irr_ladder[0]["s1_20x_irr_pct"]), D("-12.49"), D("0.05"))
check_eq("IRR_876_s2_15", D(irr_ladder[6]["s2_15x_irr_pct"]), D("8.63"), D("0.10"))
check_eq("IRR_876_s2_20", D(irr_ladder[6]["s2_20x_irr_pct"]), D("19.23"), D("0.10"))
check_eq("IRR_866_s2_15", D(irr_ladder[7]["s2_15x_irr_pct"]), D("9.05"), D("0.10"))

# 校验总计 8 份脚本断言全通过
check_true("All_irr_monotonic", D(irr_ladder[7]["s2_15x_irr_pct"]) > D(irr_ladder[3]["s2_15x_irr_pct"]) > D(irr_ladder[0]["s2_15x_irr_pct"]), "IRR monotonicity")

total_assertions_8_scripts = prior_total + checks["passed"] + checks["failed"]
check_true("Summary_checks_zero_fail", checks["failed"] == 0, str(checks["failures"]))

out_data = {
    "meta": {
        "company": "长鑫科技集团股份有限公司",
        "code": "688825.SH",
        "doc": "投研总结与价值判断（零背景通俗版）",
        "benchmark_date": "2026-12-29",
        "decimal_precision": 28,
        "assertions_passed": checks["passed"],
        "assertions_failed": checks["failed"],
        "failures": checks["failures"],
        "prior_7_scripts_assertions": prior_assertions,
        "prior_7_scripts_total": prior_total,
        "all_8_scripts_total_assertions": total_assertions_8_scripts,
    },
    "anchors": {
        "close_20261229": q(px),
        "total_shares_yi": q(sh_yi, "0.0001"),
        "mcap_yi": q(mcap_yi),
        "mcap_usd_yi": q(mcap_usd_yi),
        "ipo_price": q(ipo_px),
        "ipo_mcap_yi": q(ipo_mcap_yi),
        "post_ipo_high": q(high_px),
        "drawdown_from_high_pct": q(dd_from_high_pct),
        "bvps_26q3": q(bvps_26q3, "0.0001"),
        "bvps_26ye_s2": q(bvps_26ye_s2, "0.0001"),
    },
    "neutral_value_verdict": {
        "static_kill_base_yi": q(static_kill_base_yi),
        "static_kill_base_ps": q(static_kill_base_ps),
        "static_ch4_base_yi": q(static_ch4_base_yi),
        "static_ch4_base_ps": q(static_ch4_base_ps),
        "transition_excess_pv": {
            "wacc_pct": "9.50",
            "steady_fcfe_annual_yi": q(steady_fcfe_annual_yi),
            "q4_26_s2_par_yi": q(fcf_26q4_s2_par),
            "pv_26q4_excess_yi": q(pv_excess_26q4_yi),
            "pv_27_excess_yi": q(pv_excess_27_yi),
            "pv_28_excess_yi": q(pv_excess_28_yi),
            "pv_29_excess_yi": q(pv_excess_29_yi),
            "pv_excess_total_yi": q(pv_excess_total_yi),
            "pv_excess_total_ps": q(pv_excess_total_ps),
        },
        "main_neutral_yi": q(neutral_main_yi),
        "main_neutral_ps": q(neutral_main_ps),
        "ch4_plus_excess_yi": q(neutral_ch4_plus_excess_yi),
        "ch4_plus_excess_ps": q(neutral_ch4_plus_excess_ps),
        "dynamic_neutral_range_ps": "8.00-10.50",
        "vs_close_premium_pct": q(premium_vs_neutral_pct),
        "close_over_neutral_mult": q(mcap_over_neutral_mult),
        "downside_to_neutral_pct": q(downside_to_neutral_pct),
        "neutral_vs_ipo_pct": q(neutral_vs_ipo_pct),
    },
    "five_rulers_cross_check": {
        "ruler1_dynamic_sotp_ps": f"{q(neutral_main_ps)}-{q(neutral_ch4_plus_excess_ps)}",
        "ruler2_s2_exit_pv_15x_ps": q(ruler2_15x_pv),
        "ruler2_s2_exit_pv_18x_ps": q(ruler2_18x_pv),
        "ruler2_s2_exit_pv_20x_ps": q(ruler2_20x_pv),
        "ruler3_dcf_2stage_low_yi": q(dcf_low_yi),
        "ruler3_dcf_2stage_low_ps": q(dcf_low_ps),
        "ruler3_dcf_2stage_high_yi": q(dcf_high_yi),
        "ruler3_dcf_2stage_high_ps": q(dcf_high_ps),
        "ruler4_nanya_wpm_ps": q(ruler4_nanya_ps),
        "ruler4_hynix_5y0_ps": q(ruler4_hynix_5y0_ps),
        "ruler4_hynix_rep_ps": q(ruler4_hynix_rep_ps),
        "ruler4_mu_5y0_ps": q(ruler4_mu_5y0_ps),
        "ruler5_pb_roe_20x_ps": q(ruler5_pb20),
        "ruler5_pb_roe_23x_ps": q(ruler5_pb23),
    },
    "four_extreme_benchmarks": {
        "cautious_winter_floor_yi": q(extreme_cautious_yi),
        "cautious_winter_floor_ps": q(extreme_cautious_ps),
        "static_base_floor_ps": f"{q(static_kill_base_ps)}-{q(static_ch4_base_ps)}",
        "optimistic_ceiling_sotp_yi": q(extreme_opt_sotp_yi),
        "optimistic_ceiling_sotp_ps": q(extreme_opt_sotp_ps),
        "optimistic_s1_pv_18x_20x_ps": f"{q(s1_18x_pv)}-{q(s1_20x_pv)}",
        "current_price_implied_perm_fcfe_yi": q(implied_perm_fcfe_yi),
        "current_price_scarcity_premium_yi": q(premium_layer_yi),
        "current_price_scarcity_premium_ps": q(premium_layer_ps),
        "current_price_scarcity_premium_pct": q(premium_layer_pct),
    },
    "irr_buy_price_ladder": irr_ladder,
}

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(out_data, fh, ensure_ascii=False, indent=2)

print(f"Summary verification finished: passed={checks['passed']}, failed={checks['failed']}")
if checks["failed"] > 0:
    for err in checks["failures"]:
        print(err)
    raise SystemExit(1)
print(f"Total 8-script assertions: {total_assertions_8_scripts}")
print(f"Main neutral price: {q(neutral_main_ps)} yuan ({q(neutral_main_yi)} yi)")
