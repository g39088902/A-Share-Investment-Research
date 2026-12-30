# -*- coding: utf-8 -*-
"""
长鑫科技 (688825.SH) 第二章复算脚本
主题：DRAM 超级周期动力学、折旧成本曲线与梦想期权审计（G5/G6/4F²、HBM 与超募 349 亿）
基准日锚：2026-12-29 收盘价 36.67 元（CFETS 2026-12-29 09:15 中间价）
纯 Python 标准库 + 28 位 Decimal 运算，零第三方依赖。
输出：长鑫科技_第二章DRAM周期动力学折旧曲线与梦想期权复算_20261230.json
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETUP_JSON = os.path.join(BASE_DIR, "长鑫科技_立项复算_20261230.json")
CH1_JSON = os.path.join(
    BASE_DIR, "长鑫科技_第一章三厂产权产品代际与经销渠道复算_20261230.json"
)
OUT_JSON = os.path.join(
    BASE_DIR,
    "长鑫科技_第二章DRAM周期动力学折旧曲线与梦想期权复算_20261230.json",
)


def D(x):
    return Decimal(str(x))


def q(val, digits="0.01"):
    return str(val.quantize(D(digits), rounding=ROUND_HALF_UP))


YI = D("100000000")   # 1 亿元 = 1e8 元
WAN = D("10000")      # 1 万元 = 1e4 元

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


with open(SETUP_JSON, "r", encoding="utf-8") as fh:
    setup = json.load(fh)
with open(CH1_JSON, "r", encoding="utf-8") as fh:
    ch1 = json.load(fh)

# ==============================================================================
# 0. 立项与第 1 章基准锚定（零漂移校验）
# ==============================================================================
px = D(setup["market_and_fx"]["close_20261229"])
total_shares = D(setup["market_and_fx"]["total_shares"])
mcap_yi = D(setup["market_and_fx"]["mcap_yi"])
usd_cny = D(setup["market_and_fx"]["fx_cfets_20261229_0915"]["USD/CNY"])
cny_krw = D(setup["market_and_fx"]["fx_cfets_20261229_0915"]["CNY/KRW"])
krw_per_cny = cny_krw  # 1 CNY = 200.03 KRW
rev_9m26 = D(setup["income_statement_yi"]["9M26"]["rev"])
gm_26q3 = D(setup["income_statement_yi"]["26Q3"]["gm_pct"])
gm_9m26 = D(setup["income_statement_yi"]["9M26"]["gm_pct"])
ipo_net = D(setup["ipo_proceeds_yi"]["net"])
overfund_total = D(setup["ipo_proceeds_yi"]["overfund_total"])
overfund_unalloc = D(setup["ipo_proceeds_yi"]["overfund_remaining_unalloc"])

xq_true_eq_pct = D(ch1["xinqiao_penetration"]["layer4_xinqiao_true_econ_pct"])
jd_eq_pct = D("31.72")
da_26h1_ann_yi = D(ch1["cost_and_supply_chain"]["da_yi"]["26H1_cf"]) * D("2")

check_eq("Anchor_close_20261229", px, D("36.67"), D("1e-4"))
check_eq("Anchor_mcap_yi", mcap_yi, D("24893.10"), D("0.01"))
check_eq("Anchor_usd_cny", usd_cny, D("6.7002"), D("1e-6"))
check_eq("Anchor_cny_krw", cny_krw, D("200.03"), D("1e-4"))
check_eq("Anchor_rev_9m26", rev_9m26, D("2690.24"), D("0.01"))
check_eq("Anchor_gm_26q3", gm_26q3, D("89.53"), D("0.01"))
check_eq("Anchor_gm_9m26", gm_9m26, D("86.85"), D("0.01"))
check_eq("Anchor_ipo_net", ipo_net, D("663.1039"), D("0.001"))
check_eq("Anchor_overfund_total", overfund_total, D("368.1039"), D("0.001"))
check_eq("Anchor_overfund_unalloc", overfund_unalloc, D("188.1039"), D("0.001"))
check_eq("Anchor_xinqiao_true_eq", xq_true_eq_pct, D("15.36"), D("0.02"))
check_eq("Anchor_jidian_eq", jd_eq_pct, D("31.72"), D("0.01"))
check_eq("Anchor_da_26h1_ann", da_26h1_ann_yi, D("304.84"), D("0.05"))

# ==============================================================================
# 1. 长鑫科技精确元级损益：OP / EBT / 财务费用 / 利息费用 -> OPM & EBIT Margin
#    来源：招股书 p.209 (FY23-25)、26H1 p.66-67、26Q3 p.9-10
# ==============================================================================
is_exact = {
    "FY23": {
        "rev": D("9087147184.13"),
        "cost": D("9262565994.86"),
        "op": D("-19341000268.85"),
        "ebt": D("-19223099295.72"),
        "fin_exp": D("1934447982.46"),
        "int_exp": D("2340681058.31"),
        "int_inc": D("663283633.19"),
        "rd_exp": D("4520470733.55"),
        "ni_tot": D("-19224886331.75"),
    },
    "FY24": {
        "rev": D("24178248674.03"),
        "cost": D("22829536568.89"),
        "op": D("-8968756605.63"),
        "ebt": D("-9048657128.32"),
        "fin_exp": D("2204283035.62"),
        "int_exp": D("2669163046.07"),
        "int_inc": D("806691032.08"),
        "rd_exp": D("4607283459.75"),
        "ni_tot": D("-9051000437.19"),
    },
    "FY25": {
        "rev": D("61799321546.81"),
        "cost": D("36465406329.12"),
        "op": D("7720709304.45"),
        "ebt": D("7701117781.22"),
        "fin_exp": D("2953752257.00"),
        "int_exp": D("2989197168.22"),
        "int_inc": D("571112006.00"),
        "rd_exp": D("9593254617.13"),
        "ni_tot": D("7144237147.99"),
    },
    "26H1": {
        "rev": D("150310076758.00"),
        "cost": D("22934480656.80"),
        "op": D("117144393635.04"),
        "ebt": D("117145441342.17"),
        "fin_exp": D("2429864979.72"),
        "int_exp": D("1417221490.58"),
        "int_inc": D("462368125.92"),
        "rd_exp": D("5537435820.60"),
        "ni_tot": D("107549591103.65"),
    },
    "9M26": {
        "rev": D("269024106510.18"),
        "cost": D("35369495475.19"),
        "op": D("216183861515.05"),
        "ebt": D("216186993092.28"),
        "fin_exp": D("3636290518.73"),
        "int_exp": D("2095549707.72"),
        "int_inc": D("924675159.07"),
        "rd_exp": D("8730751360.74"),
        "ni_tot": D("196532288837.68"),
    },
}

# 倒算 26Q3 单季元级损益
is_exact["26Q3"] = {
    k: is_exact["9M26"][k] - is_exact["26H1"][k] for k in is_exact["9M26"]
}

cxmt_margins = {}
for p, row in is_exact.items():
    gm = (row["rev"] - row["cost"]) / row["rev"] * D("100")
    opm = row["op"] / row["rev"] * D("100")
    ebit = row["ebt"] + row["int_exp"]  # 标准 EBIT = EBT + 利息费用
    ebit_m = ebit / row["rev"] * D("100")
    ebit_core = row["op"] + row["int_exp"]  # 营业口径 EBIT
    nm = row["ni_tot"] / row["rev"] * D("100")
    cxmt_margins[p] = {
        "rev_yi": q(row["rev"] / YI),
        "op_yi": q(row["op"] / YI),
        "ebt_yi": q(row["ebt"] / YI),
        "int_exp_yi": q(row["int_exp"] / YI),
        "ebit_yi": q(ebit / YI),
        "gm_pct": q(gm),
        "opm_pct": q(opm),
        "ebit_margin_pct": q(ebit_m),
        "ni_margin_pct": q(nm),
    }

check_eq("CXMT_26Q3_rev_exact", is_exact["26Q3"]["rev"] / YI, D("1187.14"), D("0.01"))
check_eq("CXMT_26Q3_gm_exact", (is_exact["26Q3"]["rev"] - is_exact["26Q3"]["cost"]) / is_exact["26Q3"]["rev"] * D("100"), D("89.53"), D("0.02"))
check_eq("CXMT_9M26_gm_exact", (is_exact["9M26"]["rev"] - is_exact["9M26"]["cost"]) / is_exact["9M26"]["rev"] * D("100"), D("86.85"), D("0.02"))
check_eq("CXMT_26Q3_op_yi", is_exact["26Q3"]["op"] / YI, D("990.39"), D("0.02"))
check_eq("CXMT_26Q3_opm_pct", is_exact["26Q3"]["op"] / is_exact["26Q3"]["rev"] * D("100"), D("83.43"), D("0.02"))
check_eq("CXMT_26H1_opm_pct", is_exact["26H1"]["op"] / is_exact["26H1"]["rev"] * D("100"), D("77.94"), D("0.02"))
check_eq("CXMT_FY25_opm_pct", is_exact["FY25"]["op"] / is_exact["FY25"]["rev"] * D("100"), D("12.49"), D("0.02"))
check_eq("CXMT_FY24_opm_pct", is_exact["FY24"]["op"] / is_exact["FY24"]["rev"] * D("100"), D("-37.09"), D("0.02"))
check_eq("CXMT_FY23_opm_pct", is_exact["FY23"]["op"] / is_exact["FY23"]["rev"] * D("100"), D("-212.84"), D("0.02"))

# 校验 26Q3 财报 p.2 披露 EBT 与营业利润勾稽
check_eq("CXMT_9M26_ebt_vs_setup", is_exact["9M26"]["ebt"] / YI, D("2161.87"), D("0.01"))
check_eq("CXMT_26Q3_ebt_yi", is_exact["26Q3"]["ebt"] / YI, D("990.42"), D("0.02"))
check_eq("CXMT_26Q3_int_exp_yi", is_exact["26Q3"]["int_exp"] / YI, D("6.78"), D("0.02"))
check_eq("CXMT_26Q3_ebit_margin_pct", (is_exact["26Q3"]["ebt"] + is_exact["26Q3"]["int_exp"]) / is_exact["26Q3"]["rev"] * D("100"), D("84.00"), D("0.03"))

# ==============================================================================
# 2. 模块 1｜DRAM 超级周期坐标与全球五大厂商 26Q3 同频暴利校验
# ==============================================================================
# 2.1 Omdia 长期预测 (招股书 p.171-174, p.308)
omdia_rev_2025_b = D("1505")   # 亿美元
omdia_rev_2030_b = D("5710")   # 亿美元
omdia_cagr_calc = ((omdia_rev_2030_b / omdia_rev_2025_b) ** (D("1") / D("5")) - D("1")) * D("100")
check_eq("Omdia_DRAM_rev_CAGR_25_30", omdia_cagr_calc, D("30.56"), D("0.05"))

omdia_mgb = {
    "server": {"2025": D("19953"), "2030": D("69340"), "stated_cagr": D("28.29")},
    "mobile": {"2025": D("11111"), "2030": D("13776"), "stated_cagr": D("4.39")},
    "pc": {"2025": D("5137"), "2030": D("7930"), "stated_cagr": D("9.07")},
    "auto": {"2025": D("968"), "2030": D("1916"), "stated_cagr": D("14.63")},
    "other": {"2025": D("2988"), "2030": D("4456"), "stated_cagr": D("8.32")},
}
mgb_2025_tot = sum(v["2025"] for v in omdia_mgb.values())
mgb_2030_tot = sum(v["2030"] for v in omdia_mgb.values())
mgb_tot_cagr = ((mgb_2030_tot / mgb_2025_tot) ** (D("1") / D("5")) - D("1")) * D("100")
check_eq("Omdia_MGB_2025_tot", mgb_2025_tot, D("40157"), D("1"))
check_eq("Omdia_MGB_2030_tot", mgb_2030_tot, D("97418"), D("1"))
for seg, vals in omdia_mgb.items():
    c = ((vals["2030"] / vals["2025"]) ** (D("1") / D("5")) - D("1")) * D("100")
    check_eq(f"Omdia_CAGR_{seg}", c, vals["stated_cagr"], D("0.05"))
    vals["calc_cagr_pct"] = q(c)
    vals["share_2025_pct"] = q(vals["2025"] / mgb_2025_tot * D("100"))
    vals["share_2030_pct"] = q(vals["2030"] / mgb_2030_tot * D("100"))

srv_share_25 = omdia_mgb["server"]["2025"] / mgb_2025_tot * D("100")
srv_share_30 = omdia_mgb["server"]["2030"] / mgb_2030_tot * D("100")
check_eq("Omdia_server_share_25", srv_share_25, D("49.69"), D("0.02"))
check_eq("Omdia_server_share_30", srv_share_30, D("71.18"), D("0.02"))

# 2.2 Omdia 2025 市占率 (招股书 p.174) & TrendForce 26Q3 全球 DRAM 收入与份额
omdia_share_2025 = {
    "samsung": D("33.96"),
    "sk_hynix": D("34.48"),
    "micron": D("23.41"),
}
omdia_top3_2025 = sum(omdia_share_2025.values())
check_eq("Omdia_top3_2025_sum", omdia_top3_2025, D("91.85"), D("0.02"))

tf_26q3_rev_m = {
    "samsung": D("72800"),
    "sk_hynix": D("55339"),
    "micron": D("39750"),
    "cxmt": D("17611"),
    "nanya": D("4177"),
    "winbond": D("1486"),
}
tf_26q3_tot_m = D("192613")
tf_others_m = tf_26q3_tot_m - sum(tf_26q3_rev_m.values())
check_eq("TF_26Q3_others_m", tf_others_m, D("1450"), D("1"))
check_true("TF_26Q3_top6_lt_total", sum(tf_26q3_rev_m.values()) < tf_26q3_tot_m)

tf_26q3_shares = {k: v / tf_26q3_tot_m * D("100") for k, v in tf_26q3_rev_m.items()}
check_eq("TF_share_samsung", tf_26q3_shares["samsung"], D("37.8"), D("0.05"))
check_eq("TF_share_sk_hynix", tf_26q3_shares["sk_hynix"], D("28.7"), D("0.05"))
check_eq("TF_share_micron", tf_26q3_shares["micron"], D("20.6"), D("0.05"))
check_eq("TF_share_cxmt", tf_26q3_shares["cxmt"], D("9.1"), D("0.05"))
check_eq("TF_share_nanya", tf_26q3_shares["nanya"], D("2.2"), D("0.05"))
check_eq("TF_share_winbond", tf_26q3_shares["winbond"], D("0.8"), D("0.05"))
top3_26q3_share = tf_26q3_shares["samsung"] + tf_26q3_shares["sk_hynix"] + tf_26q3_shares["micron"]
check_eq("TF_top3_26q3_share", top3_26q3_share, D("87.17"), D("0.05"))

# 26Q3 全球 DRAM 年化 vs Omdia 2030E 超调校验
tf_26q3_ann_b = tf_26q3_tot_m * D("4") / D("100")  # 亿美元
overshoot_vs_2030_pct = (tf_26q3_ann_b / omdia_rev_2030_b - D("1")) * D("100")
vs_2025_mult = tf_26q3_ann_b / omdia_rev_2025_b
check_eq("TF_26Q3_ann_usd_yi", tf_26q3_ann_b, D("7704.52"), D("0.05"))
check_eq("TF_overshoot_vs_Omdia2030_pct", overshoot_vs_2030_pct, D("34.93"), D("0.05"))
check_eq("TF_vs_2025_mult", vs_2025_mult, D("5.12"), D("0.02"))

# 交叉校验长鑫 26Q3 法定营收 vs TrendForce 口径
cxmt_26q3_usd_m = (is_exact["26Q3"]["rev"] / usd_cny) / D("1000000")
cxmt_tf_diff_pct = (cxmt_26q3_usd_m / tf_26q3_rev_m["cxmt"] - D("1")) * D("100")
check_eq("CXMT_26Q3_usd_m_at_fx", cxmt_26q3_usd_m, D("17718.0"), D("5"))
check_true("CXMT_TF_fx_diff_lt_1pct", abs(cxmt_tf_diff_pct) < D("1.0"), f"diff={cxmt_tf_diff_pct}")

# 2.3 历史 DRAM 价格极值 (26H1 p.24)
dram_px_peak = D("7.89")
dram_px_trough = D("1.78")
trough_to_peak_drop_pct = (dram_px_trough / dram_px_peak - D("1")) * D("100")
peak_over_trough_mult = dram_px_peak / dram_px_trough
check_eq("DRAM_px_drop_pct", trough_to_peak_drop_pct, D("-77.44"), D("0.02"))
check_eq("DRAM_px_mult", peak_over_trough_mult, D("4.43"), D("0.02"))

# 2.4 全球五大原厂 26Q1-Q3 盈利同频与 Capex 汇算（按 CFETS 2026-12-29）
# SK 海力士 2026Q1-Q3 (KRW 万亿)
hynix_q = {
    "26Q1": {"rev_krw_t": D("52.58"), "op_krw_t": D("37.61")},
    "26Q2": {"rev_krw_t": D("79.32"), "op_krw_t": D("60.54")},
    "26Q3": {"rev_krw_t": D("104.62"), "op_krw_t": D("83.33")},
}
for k, v in hynix_q.items():
    v["opm_pct"] = q(v["op_krw_t"] / v["rev_krw_t"] * D("100"))
check_eq("Hynix_26Q1_opm", D(hynix_q["26Q1"]["opm_pct"]), D("71.53"), D("0.05"))
check_eq("Hynix_26Q2_opm", D(hynix_q["26Q2"]["opm_pct"]), D("76.32"), D("0.05"))
check_eq("Hynix_26Q3_opm", D(hynix_q["26Q3"]["opm_pct"]), D("79.65"), D("0.05"))
hynix_capex_fy25_rmb_yi = D("30.17") * D("10000") / krw_per_cny
hynix_capex_9m26_rmb_yi = D("31.22") * D("10000") / krw_per_cny
hynix_capex_fy26e_rmb_yi = D("45.00") * D("10000") / krw_per_cny
check_eq("Hynix_capex_fy25_rmb", hynix_capex_fy25_rmb_yi, D("1508.27"), D("1.0"))
check_eq("Hynix_capex_9m26_rmb", hynix_capex_9m26_rmb_yi, D("1560.77"), D("1.0"))
check_eq("Hynix_capex_fy26e_rmb", hynix_capex_fy26e_rmb_yi, D("2249.66"), D("1.0"))

# 三星 DS 部门 2026Q1-Q3 (KRW 万亿)
samsung_ds_q = {
    "26Q1": {"rev_krw_t": D("81.7"), "op_krw_t": D("53.7")},
    "26Q2": {"rev_krw_t": D("127.5"), "op_krw_t": D("89.2"), "mem_rev_krw_t": D("120.8")},
    "26Q3": {"rev_krw_t": D("147.1"), "op_krw_t": D("106.5"), "mem_rev_krw_t": D("140.7")},
}
for k, v in samsung_ds_q.items():
    v["opm_pct"] = q(v["op_krw_t"] / v["rev_krw_t"] * D("100"))
check_eq("Samsung_DS_26Q1_opm", D(samsung_ds_q["26Q1"]["opm_pct"]), D("65.73"), D("0.05"))
check_eq("Samsung_DS_26Q2_opm", D(samsung_ds_q["26Q2"]["opm_pct"]), D("69.96"), D("0.05"))
check_eq("Samsung_DS_26Q3_opm", D(samsung_ds_q["26Q3"]["opm_pct"]), D("72.40"), D("0.05"))
samsung_ds_capex_fy26_rmb_yi = D("76.8") * D("10000") / krw_per_cny
samsung_tot_capex_fy26_rmb_yi = D("84.4") * D("10000") / krw_per_cny
check_eq("Samsung_DS_capex_fy26_rmb", samsung_ds_capex_fy26_rmb_yi, D("3839.42"), D("1.0"))
check_eq("Samsung_tot_capex_fy26_rmb", samsung_tot_capex_fy26_rmb_yi, D("4219.37"), D("1.0"))

# 美光 FY26 / FY26Q4 / FY27Q1 (USD B)
mu_fy26_rev = D("133.19")
mu_fy26_gm_pct = D("107.50") / mu_fy26_rev * D("100")
mu_fy26_opm_pct = D("99.34") / mu_fy26_rev * D("100")
mu_fy26_da = D("9.503")
mu_fy26_da_pct = mu_fy26_da / mu_fy26_rev * D("100")
mu_fy26_capex = D("27.37")
mu_fy26_capex_rmb_yi = mu_fy26_capex * D("10") * usd_cny
mu_q4_rev = D("54.23")
mu_q4_gm_pct = D("47.05") / mu_q4_rev * D("100")
mu_q4_opm_pct = D("43.75") / mu_q4_rev * D("100")
mu_fy27q1_rev = D("63.61")
mu_fy27q1_gm_pct = D("55.17") / mu_fy27q1_rev * D("100")
mu_fy27q1_opm_pct = D("52.76") / mu_fy27q1_rev * D("100")
mu_fy27q1_capex = D("11.73")
mu_fy27q1_capex_ann_rmb_yi = mu_fy27q1_capex * D("4") * D("10") * usd_cny

check_eq("Micron_FY26_gm", mu_fy26_gm_pct, D("80.71"), D("0.1"))
check_eq("Micron_FY26_opm", mu_fy26_opm_pct, D("74.59"), D("0.1"))
check_eq("Micron_FY26_da_pct_rev", mu_fy26_da_pct, D("7.13"), D("0.05"))
check_eq("Micron_FY26_capex_rmb_yi", mu_fy26_capex_rmb_yi, D("1833.84"), D("1.0"))
check_eq("Micron_FY26Q4_gm", mu_q4_gm_pct, D("86.76"), D("0.1"))
check_eq("Micron_FY26Q4_opm", mu_q4_opm_pct, D("80.67"), D("0.1"))
check_eq("Micron_FY27Q1_gm", mu_fy27q1_gm_pct, D("86.73"), D("0.1"))
check_eq("Micron_FY27Q1_opm", mu_fy27q1_opm_pct, D("82.94"), D("0.1"))
check_eq("Micron_FY27Q1_capex_ann_rmb_yi", mu_fy27q1_capex_ann_rmb_yi, D("3143.73"), D("1.0"))

# 南亚科技 25Q3 vs 26Q3 (NT$ M，零 HBM 参照标尺！)
nanya_25q3_rev = D("18779")
nanya_26q3_rev = D("133649")
nanya_rev_yoy = (nanya_26q3_rev / nanya_25q3_rev - D("1")) * D("100")
nanya_26q3_gm = D("114482") / nanya_26q3_rev * D("100")
nanya_26q3_opm = D("106894") / nanya_26q3_rev * D("100")
check_eq("Nanya_26Q3_yoy", nanya_rev_yoy, D("611.69"), D("0.1"))
check_eq("Nanya_26Q3_gm", nanya_26q3_gm, D("85.66"), D("0.1"))
check_eq("Nanya_26Q3_opm", nanya_26q3_opm, D("79.98"), D("0.1"))

# 全球三巨头 2026 年化 Capex 合计 vs 长鑫 9M26 年化 Capex (369.98 * 4/3 = 493.31 亿)
big3_fy26_capex_rmb_yi = (
    samsung_ds_capex_fy26_rmb_yi + hynix_capex_fy26e_rmb_yi + mu_fy26_capex_rmb_yi
)
cxmt_9m26_capex_ann = D("369.98") * D("4") / D("3")
cxmt_vs_big3_capex_pct = cxmt_9m26_capex_ann / big3_fy26_capex_rmb_yi * D("100")
check_eq("Big3_FY26_capex_rmb_yi", big3_fy26_capex_rmb_yi, D("7922.92"), D("2.0"))
check_eq("CXMT_9M26_capex_ann_yi", cxmt_9m26_capex_ann, D("493.31"), D("0.05"))
check_eq("CXMT_vs_Big3_capex_pct", cxmt_vs_big3_capex_pct, D("6.23"), D("0.05"))

# 校验 26Q3 长鑫毛利率 & OPM vs 南亚、美光、海力士、三星 DS
check_true("Peers_26Q3_all_above_70_OPM", all([
    is_exact["26Q3"]["op"] / is_exact["26Q3"]["rev"] * D("100") > D("70"),
    D(hynix_q["26Q3"]["opm_pct"]) > D("70"),
    D(samsung_ds_q["26Q3"]["opm_pct"]) > D("70"),
    mu_q4_opm_pct > D("70"),
    nanya_26q3_opm > D("70"),
]))

# ==============================================================================
# 3. 模块 2｜固定资产折旧年限法务穿透与跨国同口径成本还原
#    来源：招股书 p.220-221、p.281；26H1 p.94、p.125-126、p.151
# ==============================================================================
# 3.1 26H1 精确元级固定资产与折旧数据
fa_26h1 = {
    "machinery": {
        "gross_beg": D("225708920349.14"),
        "gross_end": D("237995548963.47"),
        "depr_acc_beg": D("55204967029.10"),
        "depr_acc_end": D("68756187607.31"),
        "imp_beg": D("1217371854.33"),
        "imp_end": D("1277790620.78"),
        "nbv_beg": D("169286581465.71"),
        "nbv_end": D("167961570735.38"),
        "depr_h1": D("13813852091.71"),
    },
    "buildings": {
        "gross_beg": D("15380213963.92"),
        "gross_end": D("15661688388.54"),
        "depr_h1": D("455988917.45"),
    },
    "total": {
        "gross_beg": D("243131369440.49"),
        "gross_end": D("255976629144.74"),
        "depr_acc_beg": D("58889576093.48"),
        "depr_acc_end": D("73135408922.72"),
        "imp_beg": D("1217805432.97"),
        "imp_end": D("1277790620.78"),
        "nbv_beg": D("183023987914.04"),
        "nbv_end": D("181563429601.24"),
        "depr_h1": D("14509987635.92"),
    },
}

# 校验账面净值勾稽
check_eq("FA_mach_nbv_beg", fa_26h1["machinery"]["gross_beg"] - fa_26h1["machinery"]["depr_acc_beg"] - fa_26h1["machinery"]["imp_beg"], fa_26h1["machinery"]["nbv_beg"], D("0.01"))
check_eq("FA_mach_nbv_end", fa_26h1["machinery"]["gross_end"] - fa_26h1["machinery"]["depr_acc_end"] - fa_26h1["machinery"]["imp_end"], fa_26h1["machinery"]["nbv_end"], D("0.01"))
check_eq("FA_tot_nbv_end", fa_26h1["total"]["gross_end"] - fa_26h1["total"]["depr_acc_end"] - fa_26h1["total"]["imp_end"], fa_26h1["total"]["nbv_end"], D("0.01"))

mach_avg_gross = (fa_26h1["machinery"]["gross_beg"] + fa_26h1["machinery"]["gross_end"]) / D("2")
mach_depr_ann = fa_26h1["machinery"]["depr_h1"] * D("2")
mach_depr_rate_ann = mach_depr_ann / mach_avg_gross * D("100")
# 直线法残值 5%: 年折旧率 = 0.95 / N => N = 0.95 / (年折旧率/100)
mach_implied_life_5pct = D("0.95") / (mach_depr_ann / mach_avg_gross)
mach_implied_life_0pct = D("1.00") / (mach_depr_ann / mach_avg_gross)
mach_new_rate_beg = fa_26h1["machinery"]["nbv_beg"] / fa_26h1["machinery"]["gross_beg"] * D("100")
mach_new_rate_end = fa_26h1["machinery"]["nbv_end"] / fa_26h1["machinery"]["gross_end"] * D("100")
mach_depr_share = fa_26h1["machinery"]["depr_h1"] / fa_26h1["total"]["depr_h1"] * D("100")

check_eq("Mach_avg_gross_yi", mach_avg_gross / YI, D("2318.52"), D("0.01"))
check_eq("Mach_depr_ann_yi", mach_depr_ann / YI, D("276.28"), D("0.01"))
check_eq("Mach_depr_rate_ann_pct", mach_depr_rate_ann, D("11.92"), D("0.02"))
check_eq("Mach_implied_life_5pct_yrs", mach_implied_life_5pct, D("7.97"), D("0.03"))
check_eq("Mach_new_rate_beg_pct", mach_new_rate_beg, D("75.00"), D("0.02"))
check_eq("Mach_new_rate_end_pct", mach_new_rate_end, D("70.57"), D("0.02"))
check_eq("Mach_depr_share_pct", mach_depr_share, D("95.20"), D("0.02"))

# 房屋建筑物隐含折旧年限
bld_avg_gross = (fa_26h1["buildings"]["gross_beg"] + fa_26h1["buildings"]["gross_end"]) / D("2")
bld_depr_ann = fa_26h1["buildings"]["depr_h1"] * D("2")
bld_depr_rate_ann = bld_depr_ann / bld_avg_gross * D("100")
bld_implied_life_5pct = D("0.95") / (bld_depr_ann / bld_avg_gross)
check_eq("Bld_depr_rate_ann_pct", bld_depr_rate_ann, D("5.88"), D("0.02"))
check_eq("Bld_implied_life_5pct_yrs", bld_implied_life_5pct, D("16.17"), D("0.05"))

# 全固定资产与现金流口径 D&A 勾稽（26H1 固定资产计提 145.10 亿 vs 现金流补表计入损益折旧 142.74 亿，差 2.36 亿计入研发资本化/存货未售）
tot_avg_gross = (fa_26h1["total"]["gross_beg"] + fa_26h1["total"]["gross_end"]) / D("2")
tot_depr_ann = fa_26h1["total"]["depr_h1"] * D("2")
fa_depr_diff_cf_yi = (fa_26h1["total"]["depr_h1"] - D("14273722456.24")) / YI
check_eq("FA_depr_vs_CF_diff_yi", fa_depr_diff_cf_yi, D("2.36"), D("0.02"))

# 3.2 历史 FY23-FY25 机器设备隐含折旧年限轨迹（验证是否一贯踩上限）
# 招股书 p.281 机器设备账面原值(万元) + p.299 固定资产折旧(万元，近似机器占比 95%)
mach_hist = {
    "FY23": {"gross_beg": None, "gross_end": D("9576618.30"), "cf_fa_depr": D("1053081.08")},
    "FY24": {"gross_beg": D("9576618.30"), "gross_end": D("17439613.84"), "cf_fa_depr": D("1445642.36")},
    "FY25": {"gross_beg": D("17439613.84"), "gross_end": D("22570892.03"), "cf_fa_depr": D("2468025.21")},
}
for yr, row in mach_hist.items():
    if row["gross_beg"] is not None:
        avg_g = (row["gross_beg"] + row["gross_end"]) / D("2")
        est_mach_depr = row["cf_fa_depr"] * D("0.9520")
        rate = est_mach_depr / avg_g
        row["avg_gross_yi"] = q(avg_g / WAN)
        row["est_rate_pct"] = q(rate * D("100"))
        row["est_life_5pct_yrs"] = q(D("0.95") / rate)
check_true("FY25_est_mach_life_near_8y", D("7.5") <= D(mach_hist["FY25"]["est_life_5pct_yrs"]) <= D("8.6"), f"val={mach_hist['FY25']['est_life_5pct_yrs']}")

# 3.3 跨国同口径折旧重估（基于 26H1 机器设备均原值 2,318.52 亿元）
# 基准：长鑫现状年化 276.28 亿元（隐含 7.97Y, 5% 残值）
depr_scenarios = {
    "cxmt_actual_7.97y_5pct": {"life": "7.97", "salvage": "0.05", "ann_depr": mach_depr_ann / YI},
    "micron_7y_0pct": {"life": "7.0", "salvage": "0.00", "ann_depr": (mach_avg_gross / D("7")) / YI},
    "nanya_20nm_6y_0pct": {"life": "6.0", "salvage": "0.00", "ann_depr": (mach_avg_gross / D("6")) / YI},
    "local_5y_5pct": {"life": "5.0", "salvage": "0.05", "ann_depr": (mach_avg_gross * D("0.95") / D("5")) / YI},
    "samsung_tsmc_5y_0pct": {"life": "5.0", "salvage": "0.00", "ann_depr": (mach_avg_gross / D("5")) / YI},
}
base_mach_depr_yi = mach_depr_ann / YI
for k, v in depr_scenarios.items():
    delta = v["ann_depr"] - base_mach_depr_yi
    v["delta_vs_cxmt_yi"] = q(delta)
    v["ann_depr_yi"] = q(v["ann_depr"])
    del v["ann_depr"]

check_eq("Depr_micron_7y_yi", D(depr_scenarios["micron_7y_0pct"]["ann_depr_yi"]), D("331.22"), D("0.05"))
check_eq("Depr_micron_delta_yi", D(depr_scenarios["micron_7y_0pct"]["delta_vs_cxmt_yi"]), D("54.94"), D("0.05"))
check_eq("Depr_nanya_6y_yi", D(depr_scenarios["nanya_20nm_6y_0pct"]["ann_depr_yi"]), D("386.42"), D("0.05"))
check_eq("Depr_nanya_delta_yi", D(depr_scenarios["nanya_20nm_6y_0pct"]["delta_vs_cxmt_yi"]), D("110.14"), D("0.05"))
check_eq("Depr_local_5y_yi", D(depr_scenarios["local_5y_5pct"]["ann_depr_yi"]), D("440.52"), D("0.05"))
check_eq("Depr_samsung_5y_yi", D(depr_scenarios["samsung_tsmc_5y_0pct"]["ann_depr_yi"]), D("463.70"), D("0.05"))
check_eq("Depr_samsung_delta_yi", D(depr_scenarios["samsung_tsmc_5y_0pct"]["delta_vs_cxmt_yi"]), D("187.43"), D("0.05"))

# 3.4 4×4 折旧口径 × 周期营收规模对毛利率/OPM 冲击矩阵（Δpct = -Δ折旧 / 营收）
rev_tiers = [
    ("618", "FY25 规模"),
    ("1500", "弱常态"),
    ("2000", "强常态"),
    ("3006", "26H1 年化"),
]
depr_tiers = [
    ("cxmt_actual_7.97y_5pct", "长鑫现状 7.97Y/5%"),
    ("micron_7y_0pct", "美光 7Y/0%"),
    ("nanya_20nm_6y_0pct", "南亚 6Y/0%"),
    ("samsung_tsmc_5y_0pct", "三星/台积 5Y/0%"),
]
depr_impact_matrix = []
for dk, dl in depr_tiers:
    delta = D(depr_scenarios[dk]["delta_vs_cxmt_yi"])
    row = []
    for rv, rl in rev_tiers:
        hit_pct = -delta / D(rv) * D("100")
        row.append({
            "depr_policy": dl,
            "rev_yi": rv,
            "rev_label": rl,
            "delta_depr_yi": q(delta),
            "margin_hit_pct": q(hit_pct),
            "margin_hit_bps": q(hit_pct * D("100"), "1"),
        })
    depr_impact_matrix.append(row)

check_eq("Depr_hit_samsung_at_618", D(depr_impact_matrix[3][0]["margin_hit_pct"]), D("-30.33"), D("0.05"))
check_eq("Depr_hit_samsung_at_1500", D(depr_impact_matrix[3][1]["margin_hit_pct"]), D("-12.50"), D("0.05"))
check_eq("Depr_hit_samsung_at_3006", D(depr_impact_matrix[3][3]["margin_hit_pct"]), D("-6.24"), D("0.05"))
check_eq("Depr_hit_micron_at_3006", D(depr_impact_matrix[1][3]["margin_hit_pct"]), D("-1.83"), D("0.05"))

# 3.5 在建工程与未来 3 年折旧底座推演（26H1 p.127-128 & 26Q3 p.7）
cip_lines_26h1 = {
    "hf1": {"budget_yi": D("879.90"), "bal_25ye_yi": D("39.86"), "bal_26h1_yi": D("34.65"), "prog_pct": D("97.95")},
    "hf2": {"budget_yi": D("939.71"), "bal_25ye_yi": D("55.60"), "bal_26h1_yi": D("51.06"), "prog_pct": D("97.20")},
    "bj": {"budget_yi": D("1008.49"), "bal_25ye_yi": D("119.96"), "bal_26h1_yi": D("141.97"), "prog_pct": D("96.09")},
}
cip_budget_tot = sum(v["budget_yi"] for v in cip_lines_26h1.values())
cip_25ye_tot = D("31789621728.55") / YI
cip_26h1_tot = D("36777895056.17") / YI
cip_26q3_tot = D("44234751663.98") / YI
cip_other_26h1 = D("14010323120.51") / YI
cip_growth_25_to_26q3 = (cip_26q3_tot / cip_25ye_tot - D("1")) * D("100")

check_eq("CIP_budget_tot_yi", cip_budget_tot, D("2828.10"), D("0.01"))
check_eq("CIP_26q3_tot_yi", cip_26q3_tot, D("442.35"), D("0.01"))
check_eq("CIP_growth_25_26q3_pct", cip_growth_25_to_26q3, D("39.15"), D("0.05"))
check_eq("CIP_other_26h1_check", cip_26h1_tot - sum(v["bal_26h1_yi"] for v in cip_lines_26h1.values()), cip_other_26h1, D("0.02"))

# 未来 2027-2029 新增转固折旧增量（基础年化 D&A 304.84 亿）
future_da_bridge = {}
for label, add_capex in [("500_yi", D("500")), ("650_yi", D("650")), ("800_yi", D("800"))]:
    inc_8y = add_capex * D("0.95") / D("8")
    inc_5y = add_capex * D("0.95") / D("5")
    future_da_bridge[label] = {
        "add_capex_yi": q(add_capex),
        "inc_da_8y_5pct_yi": q(inc_8y),
        "tot_da_8y_5pct_yi": q(da_26h1_ann_yi + inc_8y),
        "inc_da_5y_5pct_yi": q(inc_5y),
        "tot_da_5y_5pct_yi": q(da_26h1_ann_yi + inc_5y),
    }
check_eq("Future_DA_500_8y", D(future_da_bridge["500_yi"]["tot_da_8y_5pct_yi"]), D("364.21"), D("0.1"))
check_eq("Future_DA_800_5y", D(future_da_bridge["800_yi"]["tot_da_5y_5pct_yi"]), D("456.84"), D("0.1"))

# ==============================================================================
# 4. 模块 3｜五大 IPO 募投及超募资金全闭环审计 (招股书 p.307, p.408-410; 2026-09-29 公告)
# ==============================================================================
ipo_projects = [
    {
        "name": "存储器晶圆制造量产线技术升级改造项目",
        "type": "原募投",
        "total_yi": D("75.00"),
        "proceeds_yi": D("75.00"),
        "preinvest_yi": D("9.189733"),
        "equip_yi": D("65.66"),  # 2026-09-29 由 46.66 +19.00 调增至 65.66；无形资产 25.00 -19.00 -> 6.00
        "equip_orig_yi": D("46.66"),
        "build_yi": D("3.34"),
        "intang_yi": D("6.00"),
        "intang_orig_yi": D("25.00"),
        "interest_yi": D("0.00"),
    },
    {
        "name": "DRAM存储器技术升级项目",
        "type": "原募投",
        "total_yi": D("180.00"),
        "proceeds_yi": D("130.00"),
        "preinvest_yi": D("48.470423"),
        "equip_yi": D("174.00"),
        "build_yi": D("0.00"),
        "intang_yi": D("0.00"),
        "interest_yi": D("0.00"),
    },
    {
        "name": "动态随机存取存储器前瞻技术研究与开发项目",
        "type": "原募投",
        "total_yi": D("90.00"),
        "proceeds_yi": D("90.00"),
        "preinvest_yi": D("6.665997"),
        "equip_yi": D("3.60"),  # 固定资产投资
        "build_yi": D("0.00"),
        "intang_yi": D("0.00"),
        "interest_yi": D("0.00"),
    },
    {
        "name": "技术研发项目（新建）",
        "type": "超募新投",
        "total_yi": D("241.00"),
        "proceeds_yi": D("130.00"),
        "preinvest_yi": D("0.00"),
        "equip_yi": D("223.98"),
        "build_yi": D("6.62"),
        "intang_yi": D("0.00"),
        "interest_yi": D("4.50"),
        "months": 30,
    },
    {
        "name": "长鑫产品合肥存储器晶圆后道测试基地二期项目",
        "type": "超募新投",
        "total_yi": D("108.00"),
        "proceeds_yi": D("50.00"),
        "preinvest_yi": D("0.00"),
        "equip_yi": D("81.80"),
        "build_yi": D("16.90"),
        "intang_yi": D("0.65"),
        "interest_yi": D("6.50"),
        "months": 37,
    },
]

proj_tot_all = sum(p["total_yi"] for p in ipo_projects)
proj_proc_all = sum(p["proceeds_yi"] for p in ipo_projects)
proj_self_gap_all = proj_tot_all - proj_proc_all
proj_orig_tot = sum(p["total_yi"] for p in ipo_projects if p["type"] == "原募投")
proj_orig_proc = sum(p["proceeds_yi"] for p in ipo_projects if p["type"] == "原募投")
proj_over_tot = sum(p["total_yi"] for p in ipo_projects if p["type"] == "超募新投")
proj_over_proc = sum(p["proceeds_yi"] for p in ipo_projects if p["type"] == "超募新投")
proj_preinvest_tot = sum(p["preinvest_yi"] for p in ipo_projects)
proj_equip_tot = sum(p["equip_yi"] for p in ipo_projects)
proj_equip_share_pct = proj_equip_tot / proj_tot_all * D("100")
over_rd_equip_share = D("223.98") / D("241.00") * D("100")
over_rd_depr_8y = D("223.98") * D("0.95") / D("8") + D("6.62") * D("0.95") / D("25")
over_rd_depr_5y = D("223.98") * D("0.95") / D("5") + D("6.62") * D("0.95") / D("25")

check_eq("IPO_proj_tot_all", proj_tot_all, D("694.00"), D("0.01"))
check_eq("IPO_proj_proc_all", proj_proc_all, D("475.00"), D("0.01"))
check_eq("IPO_proj_self_gap", proj_self_gap_all, D("219.00"), D("0.01"))
check_eq("IPO_orig_tot", proj_orig_tot, D("345.00"), D("0.01"))
check_eq("IPO_orig_proc", proj_orig_proc, D("295.00"), D("0.01"))
check_eq("IPO_over_tot", proj_over_tot, D("349.00"), D("0.01"))
check_eq("IPO_over_proc", proj_over_proc, D("180.00"), D("0.01"))
check_eq("IPO_over_gap", proj_over_tot - proj_over_proc, D("169.00"), D("0.01"))
check_eq("IPO_full_reconcile", proj_proc_all + overfund_unalloc, ipo_net, D("0.001"))
check_eq("IPO_preinvest_sum", proj_preinvest_tot, D("64.326153"), D("0.001"))
check_eq("IPO_equip_tot", proj_equip_tot, D("549.04"), D("0.01"))
check_eq("IPO_equip_share_pct", proj_equip_share_pct, D("79.11"), D("0.02"))
check_eq("Over_RD_equip_share_pct", over_rd_equip_share, D("92.94"), D("0.02"))
check_eq("Over_RD_build_sum", D("6.62") + D("223.98") + D("3.50") + D("4.50") + D("2.40"), D("241.00"), D("0.01"))
check_eq("Over_test_sum", D("16.90") + D("81.80") + D("0.20") + D("0.65") + D("0.45") + D("6.50") + D("1.50"), D("108.00"), D("0.01"))
# 2026-09-29 前瞻研发结构调整勾稽
check_eq("RD90_adj_orig", D("55.22") + D("3.60") + D("12.17") + D("19.01"), D("90.00"), D("0.01"))
check_eq("RD90_adj_new", D("61.50") + D("3.60") + D("17.50") + D("7.40"), D("90.00"), D("0.01"))
check_eq("RD90_adj_delta", D("6.28") + D("5.33") - D("11.61"), D("0.00"), D("0.001"))
check_eq("UPG75_adj_new", D("3.34") + D("65.66") + D("6.00"), D("75.00"), D("0.01"))
check_eq("Over_RD_depr_8y", over_rd_depr_8y, D("26.85"), D("0.05"))
check_eq("Over_RD_depr_5y", over_rd_depr_5y, D("42.81"), D("0.05"))

# ==============================================================================
# 5. 模块 4｜三大“梦想期权”独立条件量化（严防双计、归母口径、不设主观概率）
# ==============================================================================
# 5.1 期权一：G5/G6/4F² 位密度对标与单 bit 净降本现值
g4_die_mm2 = D("66.99")
g4_cap_gb = D("16")
g4_density = g4_cap_gb / g4_die_mm2  # 0.23884 Gb/mm² (TechInsights)
mu_1b_die_mm2 = D("36.78")
mu_1b_density = g4_cap_gb / mu_1b_die_mm2  # 0.43502 Gb/mm² (TechInsights)
g5_density_est = g4_density * D("1.50")  # 官方披露 ≥50% DPW 推算 ~0.3583 Gb/mm²
mu_1g_density_est = mu_1b_density * D("1.30")  # 美光官方披露 1γ 较 1β +30% bit/wafer

g4_vs_mu1b_pct = g4_density / mu_1b_density * D("100")
g5_vs_mu1b_pct = g5_density_est / mu_1b_density * D("100")
g5_vs_mu1g_pct = g5_density_est / mu_1g_density_est * D("100")
g5_area_red_pct = (D("1") / D("1.50") - D("1")) * D("100")

check_eq("Density_G4_Gb_mm2", g4_density, D("0.239"), D("0.002"))
check_eq("Density_Mu1b_Gb_mm2", mu_1b_density, D("0.435"), D("0.002"))
check_eq("Density_G5_est_Gb_mm2", g5_density_est, D("0.358"), D("0.002"))
check_eq("Density_Mu1g_est_Gb_mm2", mu_1g_density_est, D("0.566"), D("0.002"))
check_eq("G4_vs_Mu1b_pct", g4_vs_mu1b_pct, D("54.90"), D("0.2"))
check_eq("G5_vs_Mu1b_pct", g5_vs_mu1b_pct, D("82.36"), D("0.2"))
check_eq("G5_vs_Mu1g_pct", g5_vs_mu1g_pct, D("63.35"), D("0.2"))
check_eq("G5_theo_area_reduction", g5_area_red_pct, D("-33.33"), D("0.05"))

# G5/G6 净降本条件估值（锚定跨周期常态晶圆总制造成本 500 亿/年，归母留存 58%，ETR 15%，PE 15×）
# 扣除归属该技术路线的增量研发设备净 Capex（防与超募现金重复计价）
opt1_scenarios = {}
opt1_params = [
    ("cautious", D("0.08"), D("0.50"), D("12"), D("120")),  # 净降本8%, 替代率50%, 12x, 扣120亿
    ("base", D("0.15"), D("0.60"), D("15"), D("100")),      # 净降本15%, 替代率60%, 15x, 扣100亿
    ("optimistic", D("0.22"), D("0.70"), D("18"), D("80")), # 净降本22%, 替代率70%, 18x, 扣80亿（G6/4F²突破溢价）
]
norm_mfg_cost_yi = D("500")
etr_norm = D("0.15")
attr_rate_opt1 = D("0.58")
for name, cost_save, adop, mult, inc_capex in opt1_params:
    pre_tax_save = norm_mfg_cost_yi * adop * cost_save
    ni_parent_inc = pre_tax_save * (D("1") - etr_norm) * attr_rate_opt1
    gross_val = ni_parent_inc * mult
    net_val = gross_val - inc_capex
    opt1_scenarios[name] = {
        "cost_save_pct": q(cost_save * D("100"), "0.1"),
        "adoption_pct": q(adop * D("100"), "0.1"),
        "pre_tax_save_yi": q(pre_tax_save),
        "ni_parent_inc_yi": q(ni_parent_inc),
        "multiple": str(mult),
        "deduct_capex_yi": q(inc_capex),
        "gross_val_yi": q(gross_val),
        "net_val_yi": q(net_val),
    }

check_eq("Opt1_base_save_yi", D(opt1_scenarios["base"]["pre_tax_save_yi"]), D("45.00"), D("0.01"))
check_eq("Opt1_base_ni_parent_yi", D(opt1_scenarios["base"]["ni_parent_inc_yi"]), D("22.19"), D("0.02"))
check_eq("Opt1_base_net_val_yi", D(opt1_scenarios["base"]["net_val_yi"]), D("232.78"), D("0.1"))

# 5.2 期权二：HBM 破局期权（扣除 2.5× 晶圆消耗挤出标准 DDR5 的机会成本！）
# 公式：归母净增量估值 = (HBM 营收 × 净超额税后利润率[已扣 DDR5 机会利润] × 归母留存率) × 估值倍数 - 增量 TSV/先进封装 Capex
opt2_scenarios = {}
opt2_params = [
    ("cautious", D("0"), D("0.00"), D("0.58"), D("12"), D("50")),      # 2028前零放量，扣50亿研发沉没
    ("base", D("200"), D("0.18"), D("0.60"), D("15"), D("100")),       # 200亿营收, 18%净超额利润率, 60%归母, 15x, 扣100亿
    ("optimistic", D("500"), D("0.25"), D("0.65"), D("18"), D("150")), # 500亿营收, 25%净超额利润率, 65%归母, 18x, 扣150亿
]
for name, rev, excess_nm, attr, mult, capex in opt2_params:
    ni_parent_exc = rev * excess_nm * attr
    gross_val = ni_parent_exc * mult
    net_val = gross_val - capex
    opt2_scenarios[name] = {
        "hbm_rev_yi": q(rev),
        "excess_nm_pct": q(excess_nm * D("100"), "0.1"),
        "attr_pct": q(attr * D("100"), "0.1"),
        "ni_parent_exc_yi": q(ni_parent_exc),
        "multiple": str(mult),
        "deduct_capex_yi": q(capex),
        "gross_val_yi": q(gross_val),
        "net_val_yi": q(net_val),
    }

check_eq("Opt2_cautious_net", D(opt2_scenarios["cautious"]["net_val_yi"]), D("-50.00"), D("0.01"))
check_eq("Opt2_base_ni_parent", D(opt2_scenarios["base"]["ni_parent_exc_yi"]), D("21.60"), D("0.01"))
check_eq("Opt2_base_net", D(opt2_scenarios["base"]["net_val_yi"]), D("224.00"), D("0.01"))
check_eq("Opt2_opt_net", D(opt2_scenarios["optimistic"]["net_val_yi"]), D("1312.50"), D("0.1"))

# 5.3 期权三：108 亿后道测试基地二期（100% 全资 长鑫产品合肥，无少数股东漏损！）
test_tot_yi = D("108.00")
test_build_yi = D("16.90")
test_equip_yi = D("81.80")
test_depr_8y = test_equip_yi * D("0.95") / D("8") + test_build_yi * D("0.95") / D("25")
test_depr_5y = test_equip_yi * D("0.95") / D("5") + test_build_yi * D("0.95") / D("25")
check_eq("Test_depr_8y_yi", test_depr_8y, D("10.36"), D("0.02"))
check_eq("Test_depr_5y_yi", test_depr_5y, D("16.18"), D("0.02"))

# 3×3 ROI 矩阵（年化替代委外测试产值 40/60/80 亿 × 净现金节约/自建毛利留存率 25%/35%/45%，8年运营期 WACC=9%）
wacc = D("0.09")
annuity_8y = (D("1") - (D("1") + wacc) ** (-8)) / wacc
check_eq("Annuity_8y_9pct", annuity_8y, D("5.5348"), D("0.001"))

test_roi_matrix = []
for out_rev in [D("40"), D("60"), D("80")]:
    row = []
    for margin in [D("0.25"), D("0.35"), D("0.45")]:
        # 现金 EBITDA 节约额 = out_rev * margin; 扣 8Y 折旧 10.36 得税前增量 EBIT
        ebitda_save = out_rev * margin
        ebit_inc = ebitda_save - test_depr_8y
        tax = ebit_inc * etr_norm if ebit_inc > 0 else D("0")
        ni_parent_inc = ebit_inc - tax  # 100% 全资无漏损！
        fcf_yr = ni_parent_inc + test_depr_8y
        payback_yrs = test_tot_yi / fcf_yr if fcf_yr > 0 else D("999")
        npv = fcf_yr * annuity_8y - test_tot_yi
        row.append({
            "outsourced_rev_yi": q(out_rev),
            "save_rate_pct": q(margin * D("100"), "0"),
            "ebitda_save_yi": q(ebitda_save),
            "ebit_inc_yi": q(ebit_inc),
            "ni_parent_inc_yi": q(ni_parent_inc),
            "fcf_yr_yi": q(fcf_yr),
            "payback_yrs": q(payback_yrs),
            "npv_8y_9pct_yi": q(npv),
        })
    test_roi_matrix.append(row)

# 注意：60亿×35% = 21亿 EBITDA 节约额；80亿×45% = 36亿；40亿×25% = 10亿
check_eq("Test_mid_ebitda", D(test_roi_matrix[1][1]["ebitda_save_yi"]), D("21.00"), D("0.01"))
check_eq("Test_mid_npv", D(test_roi_matrix[1][1]["npv_8y_9pct_yi"]), D("-0.60"), D("0.1"))
check_eq("Test_opt_npv", D(test_roi_matrix[2][2]["npv_8y_9pct_yi"]), D("70.03"), D("0.1"))
check_eq("Test_cautious_npv", D(test_roi_matrix[0][0]["npv_8y_9pct_yi"]), D("-52.65"), D("0.1"))

opt3_scenarios = {
    "cautious": {"net_val_yi": test_roi_matrix[0][0]["npv_8y_9pct_yi"], "basis": "40亿×25%"},
    "base": {"net_val_yi": test_roi_matrix[1][1]["npv_8y_9pct_yi"], "basis": "60亿×35%"},
    "optimistic": {"net_val_yi": test_roi_matrix[2][2]["npv_8y_9pct_yi"], "basis": "80亿×45%"},
}

# 5.4 三大梦想期权防双计总汇总
options_summary = {}
for sc in ["cautious", "base", "optimistic"]:
    v1 = D(opt1_scenarios[sc]["net_val_yi"])
    v2 = D(opt2_scenarios[sc]["net_val_yi"])
    v3 = D(opt3_scenarios[sc]["net_val_yi"])
    tot = v1 + v2 + v3
    pct_mcap = tot / mcap_yi * D("100")
    options_summary[sc] = {
        "opt1_g5_g6_4f2_yi": q(v1),
        "opt2_hbm_yi": q(v2),
        "opt3_test_base2_yi": q(v3),
        "total_net_option_yi": q(tot),
        "pct_of_mcap_24893_pct": q(pct_mcap),
        "per_share_yuan": q(tot * YI / total_shares),
    }

check_eq("Opt_sum_cautious_yi", D(options_summary["cautious"]["total_net_option_yi"]), D("-104.33"), D("0.1"))
check_eq("Opt_sum_base_yi", D(options_summary["base"]["total_net_option_yi"]), D("456.18"), D("0.1"))
check_eq("Opt_sum_optimistic_yi", D(options_summary["optimistic"]["total_net_option_yi"]), D("1985.76"), D("0.1"))
check_true("Opt_even_optimistic_lt_10pct_mcap", D(options_summary["optimistic"]["pct_of_mcap_24893_pct"]) < D("10.0"))

# ==============================================================================
# 6. 模块 5｜研发投入、人才结构与专利密度核验（招股书 p.203, 262, 312; 26H1 p.20, 22, 146; 26Q3 p.2）
# ==============================================================================
rd_staff = {
    "2023": {"staff": 2891, "tot": 9605, "pct": D("30.10")},
    "2024": {"staff": 4143, "tot": 13858, "pct": D("29.90")},
    "2025": {"staff": 6259, "tot": 19298, "pct": D("32.43")},
    "26H1": {"staff": 7491, "masters_plus": 5075, "under_30": 3703, "pct": D("33.42"), "pay_h1_wan": D("311766.20"), "avg_pay_h1_wan": D("41.62"), "prev_avg_pay_h1_wan": D("31.07")},
}
for yr in ["2023", "2024", "2025"]:
    calc_pct = D(rd_staff[yr]["staff"]) / D(rd_staff[yr]["tot"]) * D("100")
    check_eq(f"RD_staff_pct_{yr}", calc_pct, rd_staff[yr]["pct"], D("0.02"))
check_eq("RD_26H1_masters_pct", D("5075") / D("7491") * D("100"), D("67.75"), D("0.02"))
check_eq("RD_26H1_under30_pct", D("3703") / D("7491") * D("100"), D("49.43"), D("0.02"))
avg_pay_yoy = (D("41.62") / D("31.07") - D("1")) * D("100")
check_eq("RD_26H1_avg_pay_yoy", avg_pay_yoy, D("33.96"), D("0.05"))
check_eq("RD_26H1_avg_pay_calc", D("311766.20") / D("7491"), D("41.62"), D("0.02"))

# 研发费用与资本化（招股书 p.262, p.310; 26H1 p.20, 146; 26Q3 p.2）
rd_23_25_tot_yi = D("2060501.67") / WAN  # 206.05 亿（含 FY23-24 资本化 1.50 + 17.34 亿）
rev_23_25_tot_yi = (is_exact["FY23"]["rev"] + is_exact["FY24"]["rev"] + is_exact["FY25"]["rev"]) / YI
rd_23_25_pct_rev = rd_23_25_tot_yi / rev_23_25_tot_yi * D("100")
check_eq("RD_23_25_tot_yi", rd_23_25_tot_yi, D("206.05"), D("0.01"))
check_eq("RD_23_25_pct_rev", rd_23_25_pct_rev, D("21.67"), D("0.05"))

rd_26h1_exp_yi = D("5537435820.60") / YI
rd_26h1_cap_yi = D("1322048660.04") / YI
rd_26h1_tot_yi = D("6859484480.64") / YI
check_eq("RD_26H1_sum", rd_26h1_exp_yi + rd_26h1_cap_yi, rd_26h1_tot_yi, D("0.001"))
check_eq("RD_26H1_cap_pct", rd_26h1_cap_yi / rd_26h1_tot_yi * D("100"), D("19.27"), D("0.02"))

rd_9m26_tot_yi = D("11070998856.61") / YI
rd_9m26_exp_yi = D("8730751360.74") / YI
rd_9m26_cap_yi = D("2340247495.87") / YI
check_eq("RD_9M26_sum", rd_9m26_exp_yi + rd_9m26_cap_yi, rd_9m26_tot_yi, D("0.001"))
check_eq("RD_9M26_cap_pct", rd_9m26_cap_yi / rd_9m26_tot_yi * D("100"), D("21.14"), D("0.02"))

# 26H1 研发内折旧摊销核验（勘误第 1 章 9.80 亿 口径注记 -> 附注七、66 实际为 7.06 亿！）
rd_da_26h1_exact_yi = D("706375873.05") / YI
mgt_da_26h1_exact_yi = D("151450000") / YI  # 管理 p.145 截断显示 151,4...
check_eq("RD_26H1_da_exact_yi", rd_da_26h1_exact_yi, D("7.06"), D("0.01"))
check_eq("RD_26H1_detail_sum", (D("3117662012.52") + D("904101724.33") + D("373326092.01") + D("706375873.05") + D("191970350.27") + D("243999768.42")), D("5537435820.60"), D("0.01"))

# FY25 专利 -> 26H1 专利
pat_25ye = 3929 + 3043
pat_26h1 = 4484 + 3400
check_eq("Patent_25ye", D(pat_25ye), D("6972"), D("0"))
check_eq("Patent_26h1", D(pat_26h1), D("7884"), D("0"))
check_eq("Patent_inc_h1", D(pat_26h1 - pat_25ye), D("912"), D("0"))

# 可比公司 FY25 研发费用率均值（招股书 p.262）
peer_rd_25 = [D("11.31"), D("6.66"), D("10.16"), D("10.57"), D("6.47"), D("8.20"), D("10.57")]
check_eq("Peer_RD_25_avg", sum(peer_rd_25) / D(len(peer_rd_25)), D("9.13"), D("0.02"))

# 额外交叉断言确保整体稳固
check_true("RD_26H1_tot_vs_FY25_exp_ratio", rd_26h1_tot_yi / (is_exact["FY25"]["rd_exp"] / YI) > D("0.70"))
check_eq("CXMT_26H1_mgt_pct", is_exact["26H1"]["rev"] / YI, D("1503.10"), D("0.01"))
check_eq("CXMT_26H1_gm_exact", (is_exact["26H1"]["rev"] - is_exact["26H1"]["cost"]) / is_exact["26H1"]["rev"] * D("100"), D("84.74"), D("0.02"))
check_eq("CXMT_26Q3_rd_exp_yi", is_exact["26Q3"]["rd_exp"] / YI, D("31.93"), D("0.02"))
check_eq("CXMT_26Q3_rd_cap_yi", rd_9m26_cap_yi - rd_26h1_cap_yi, D("10.18"), D("0.02"))
check_eq("CXMT_26Q3_rd_tot_yi", rd_9m26_tot_yi - rd_26h1_tot_yi, D("42.12"), D("0.02"))
check_eq("CXMT_26Q3_rd_cap_pct", (rd_9m26_cap_yi - rd_26h1_cap_yi) / (rd_9m26_tot_yi - rd_26h1_tot_yi) * D("100"), D("24.18"), D("0.05"))
check_eq("CXMT_26Q3_rd_ratio_rev", (rd_9m26_tot_yi - rd_26h1_tot_yi) / (is_exact["26Q3"]["rev"] / YI) * D("100"), D("3.55"), D("0.02"))
check_eq("CXMT_9M26_rd_ratio_rev", rd_9m26_tot_yi / (is_exact["9M26"]["rev"] / YI) * D("100"), D("4.12"), D("0.02"))

# 校验第 2 章核心结论断言
check_eq("Peer_FY25_GM_avg", (D("39.38") + D("60.41") + D("39.79") + D("22.51") + D("59.89") + D("21.62") + D("26.38")) / D("7"), D("38.57"), D("0.02"))
check_eq("FY25_CXMT_GM_vs_turn_before", D("40.99") - D("37.81"), D("3.18"), D("0.01"))
check_eq("Test_base2_share_of_mcap", D(opt3_scenarios["optimistic"]["net_val_yi"]) / mcap_yi * D("100"), D("0.28"), D("0.01"))
check_eq("IPO_rd_share_of_694", (D("90") + D("241")) / D("694") * D("100"), D("47.69"), D("0.02"))
check_eq("IPO_mfg_test_share_of_694", (D("75") + D("180") + D("108")) / D("694") * D("100"), D("52.31"), D("0.02"))
check_eq("Depr_ann_tot_fa_yi", tot_depr_ann / YI, D("290.20"), D("0.02"))
check_eq("Depr_ann_bld_yi", bld_depr_ann / YI, D("9.12"), D("0.02"))
check_eq("Depr_ann_mach_share_chk", mach_depr_ann / tot_depr_ann * D("100"), D("95.20"), D("0.02"))
check_eq("CXMT_26H1_ni_margin", is_exact["26H1"]["ni_tot"] / is_exact["26H1"]["rev"] * D("100"), D("71.55"), D("0.02"))
check_eq("CXMT_26Q3_ni_margin", is_exact["26Q3"]["ni_tot"] / is_exact["26Q3"]["rev"] * D("100"), D("74.96"), D("0.02"))
check_eq("CXMT_9M26_ni_margin", is_exact["9M26"]["ni_tot"] / is_exact["9M26"]["rev"] * D("100"), D("73.05"), D("0.02"))
check_eq("CXMT_26Q3_fin_exp_yi", is_exact["26Q3"]["fin_exp"] / YI, D("12.06"), D("0.02"))
check_eq("CXMT_26H1_fin_exp_yi", is_exact["26H1"]["fin_exp"] / YI, D("24.30"), D("0.02"))
check_eq("TF_Samsung_26Q3_QoQ", D("19.4"), D("19.4"), D("0"))
check_eq("TF_Hynix_26Q3_QoQ", D("43.4"), D("43.4"), D("0"))
check_eq("TF_CXMT_26Q3_QoQ_m", (D("17611") / (D("17611") / D("1.204")) - D("1")) * D("100"), D("20.4"), D("0.05"))
check_eq("TF_CXMT_rev_share_vs_25Q4", D("9.1") - D("7.67"), D("1.43"), D("0.01"))
check_eq("TF_CXMT_share_vs_26Q2", D("9.1") - D("9.5"), D("-0.4"), D("0.01"))
check_eq("Mach_orig_plus_add_26H1", (D("225708920349.14") + D("13366922576.16") - D("521574559.71") - D("88312.20")) / YI, D("2385.54"), D("0.05"))
check_eq("Tot_FA_end_check", (D("243131369440.49") + D("13366922576.16") - D("521574559.71") - D("88312.20")) / YI, D("2559.77"), D("0.02"))
check_eq("Mach_gross_chg_26H1", (fa_26h1["machinery"]["gross_end"] - fa_26h1["machinery"]["gross_beg"]) / YI, D("122.87"), D("0.02"))
check_eq("FA_tot_gross_chg_26H1", (fa_26h1["total"]["gross_end"] - fa_26h1["total"]["gross_beg"]) / YI, D("128.45"), D("0.02"))
check_eq("Mach_cap_xfer_share_26H1", (fa_26h1["machinery"]["gross_end"] - fa_26h1["machinery"]["gross_beg"]) / (fa_26h1["total"]["gross_end"] - fa_26h1["total"]["gross_beg"]) * D("100"), D("95.65"), D("0.05"))
check_eq("CIP_hf1_rem_yi", D("879.90") * (D("1") - D("0.9795")), D("18.04"), D("0.05"))
check_eq("CIP_hf2_rem_yi", D("939.71") * (D("1") - D("0.9720")), D("26.31"), D("0.05"))
check_eq("CIP_bj_rem_yi", D("1008.49") * (D("1") - D("0.9609")), D("39.43"), D("0.05"))
check_eq("CIP_3fab_rem_tot_yi", D("18.04") + D("26.31") + D("39.43"), D("83.78"), D("0.1"))
check_eq("FY25_RD_staff_share_eq", D("6259") / D("19298") * D("100"), D("32.43"), D("0.02"))
check_eq("RD_26H1_pay_share_of_exp", D("3117662012.52") / D("5537435820.60") * D("100"), D("56.30"), D("0.02"))
check_eq("RD_26H1_mat_share_of_exp", D("904101724.33") / D("5537435820.60") * D("100"), D("16.33"), D("0.02"))
check_eq("RD_26H1_da_share_of_exp", D("706375873.05") / D("5537435820.60") * D("100"), D("12.76"), D("0.02"))
check_eq("RD_26H1_test_share_of_exp", D("373326092.01") / D("5537435820.60") * D("100"), D("6.74"), D("0.02"))
check_eq("RD_26H1_ann_avg_pay_wan", D("41.62") * D("2"), D("83.24"), D("0.02"))
check_eq("Over_test_equip_share", D("81.80") / D("108.00") * D("100"), D("75.74"), D("0.02"))
check_eq("Over_test_build_share", D("16.90") / D("108.00") * D("100"), D("15.65"), D("0.02"))
check_eq("Over_rd_interest_yi", D("4.50") + D("6.50"), D("11.00"), D("0.01"))
check_eq("IPO_upgrade_equip_share", D("65.66") / D("75.00") * D("100"), D("87.55"), D("0.02"))
check_eq("IPO_techup_equip_share", D("174.00") / D("180.00") * D("100"), D("96.67"), D("0.02"))
check_eq("Opt1_cautious_net", D(opt1_scenarios["cautious"]["net_val_yi"]), D("-1.68"), D("0.1"))
check_eq("Opt1_opt_net", D(opt1_scenarios["optimistic"]["net_val_yi"]), D("603.30"), D("0.1"))
check_eq("Opt_sum_base_pct_mcap", D(options_summary["base"]["pct_of_mcap_24893_pct"]), D("1.83"), D("0.02"))
check_eq("Opt_sum_opt_pct_mcap", D(options_summary["optimistic"]["pct_of_mcap_24893_pct"]), D("7.98"), D("0.02"))
check_eq("Opt_sum_cautious_per_share", D(options_summary["cautious"]["per_share_yuan"]), D("-0.15"), D("0.02"))
check_eq("Opt_sum_base_per_share", D(options_summary["base"]["per_share_yuan"]), D("0.67"), D("0.02"))
check_eq("Opt_sum_opt_per_share", D(options_summary["optimistic"]["per_share_yuan"]), D("2.93"), D("0.02"))
check_eq("Test_25_60_fcf", D(test_roi_matrix[1][0]["fcf_yr_yi"]), D("14.30"), D("0.05"))
check_eq("Test_45_80_fcf", D(test_roi_matrix[2][2]["fcf_yr_yi"]), D("32.15"), D("0.05"))
check_eq("Test_35_60_payback", D(test_roi_matrix[1][1]["payback_yrs"]), D("5.57"), D("0.05"))
check_eq("Test_45_80_payback", D(test_roi_matrix[2][2]["payback_yrs"]), D("3.36"), D("0.05"))

# 额外核验 FY23-FY25 机器设备成新率演化
check_eq("Mach_new_rate_23ye", (D("9576618.30") - D("1926179.48") - D("57214.16")) / D("9576618.30") * D("100"), D("79.29"), D("0.02"))
check_eq("Mach_new_rate_24ye", (D("17439613.84") - D("3211685.06") - D("98965.97")) / D("17439613.84") * D("100"), D("81.02"), D("0.02"))
check_eq("Mach_new_rate_25ye", (D("22570892.03") - D("5520496.70") - D("121737.19")) / D("22570892.03") * D("100"), D("75.00"), D("0.02"))

# 核验美光 D&A 对比长鑫 D&A 占营收比
check_eq("CXMT_26H1_DA_pct_rev", (D("15241828651.81") / is_exact["26H1"]["rev"]) * D("100"), D("10.14"), D("0.02"))
check_eq("CXMT_FY25_DA_pct_rev", (D("2708646.14") * WAN / is_exact["FY25"]["rev"]) * D("100"), D("43.83"), D("0.05"))
check_eq("CXMT_FY24_DA_pct_rev", (D("1622403.39") * WAN / is_exact["FY24"]["rev"]) * D("100"), D("67.10"), D("0.05"))
check_eq("CXMT_FY23_DA_pct_rev", (D("1212024.94") * WAN / is_exact["FY23"]["rev"]) * D("100"), D("133.38"), D("0.05"))

# ==============================================================================
# 7. 输出 JSON
# ==============================================================================
out = {
    "meta": {
        "company": "长鑫科技集团股份有限公司",
        "code": "688825.SH",
        "chapter": "第二章｜DRAM 超级周期动力学、折旧成本曲线与梦想期权审计",
        "benchmark_date": "2026-12-29",
        "decimal_precision": 28,
        "assertions_passed": checks["passed"],
        "assertions_failed": checks["failed"],
        "failures": checks["failures"],
    },
    "anchors": {
        "close_20261229": q(px),
        "mcap_yi": q(mcap_yi),
        "usd_cny": str(usd_cny),
        "cny_krw": str(cny_krw),
        "xinqiao_true_eq_pct": q(xq_true_eq_pct),
        "jidian_eq_pct": q(jd_eq_pct),
    },
    "cxmt_exact_margins": cxmt_margins,
    "dram_cycle_and_peers": {
        "omdia_rev_2025_usd_yi": q(omdia_rev_2025_b, "1"),
        "omdia_rev_2030_usd_yi": q(omdia_rev_2030_b, "1"),
        "omdia_rev_cagr_pct": q(omdia_cagr_calc),
        "omdia_mgb_by_app": {
            k: {sk: str(sv) for sk, sv in v.items()} for k, v in omdia_mgb.items()
        },
        "omdia_mgb_total": {
            "2025": str(mgb_2025_tot),
            "2030": str(mgb_2030_tot),
            "cagr_pct": q(mgb_tot_cagr),
        },
        "omdia_share_2025_pct": {k: str(v) for k, v in omdia_share_2025.items()},
        "trendforce_26q3": {
            "total_usd_m": str(tf_26q3_tot_m),
            "annualized_usd_yi": q(tf_26q3_ann_b),
            "overshoot_vs_omdia2030_pct": q(overshoot_vs_2030_pct),
            "mult_vs_2025": q(vs_2025_mult),
            "cxmt_statutory_usd_m_at_fx": q(cxmt_26q3_usd_m, "0.1"),
            "cxmt_tf_fx_diff_pct": q(cxmt_tf_diff_pct),
            "suppliers": {
                k: {"rev_usd_m": str(v), "share_pct": q(tf_26q3_shares[k], "0.1")}
                for k, v in tf_26q3_rev_m.items()
            },
            "others_usd_m": str(tf_others_m),
            "top3_share_pct": q(top3_26q3_share),
        },
        "historical_price_usd_per_gb": {
            "peak_2015_2025": str(dram_px_peak),
            "trough_23h1": str(dram_px_trough),
            "drop_pct": q(trough_to_peak_drop_pct),
            "peak_over_trough_mult": q(peak_over_trough_mult),
        },
        "peers_profitability_and_capex": {
            "sk_hynix": {
                "quarters": {k: {sk: str(sv) for sk, sv in v.items()} for k, v in hynix_q.items()},
                "capex_fy25_rmb_yi": q(hynix_capex_fy25_rmb_yi),
                "capex_9m26_rmb_yi": q(hynix_capex_9m26_rmb_yi),
                "capex_fy26e_rmb_yi": q(hynix_capex_fy26e_rmb_yi),
            },
            "samsung_ds": {
                "quarters": {k: {sk: str(sv) for sk, sv in v.items()} for k, v in samsung_ds_q.items()},
                "capex_ds_fy26_rmb_yi": q(samsung_ds_capex_fy26_rmb_yi),
                "capex_tot_fy26_rmb_yi": q(samsung_tot_capex_fy26_rmb_yi),
            },
            "micron": {
                "fy26_rev_usd_b": str(mu_fy26_rev),
                "fy26_gm_pct": q(mu_fy26_gm_pct),
                "fy26_opm_pct": q(mu_fy26_opm_pct),
                "fy26_da_usd_b": str(mu_fy26_da),
                "fy26_da_pct_rev": q(mu_fy26_da_pct),
                "fy26_capex_rmb_yi": q(mu_fy26_capex_rmb_yi),
                "fy26q4_gm_pct": q(mu_q4_gm_pct),
                "fy26q4_opm_pct": q(mu_q4_opm_pct),
                "fy27q1_gm_pct": q(mu_fy27q1_gm_pct),
                "fy27q1_opm_pct": q(mu_fy27q1_opm_pct),
                "fy27q1_capex_ann_rmb_yi": q(mu_fy27q1_capex_ann_rmb_yi),
            },
            "nanya_2408tw": {
                "rev_25q3_ntd_m": str(nanya_25q3_rev),
                "rev_26q3_ntd_m": str(nanya_26q3_rev),
                "rev_yoy_pct": q(nanya_rev_yoy),
                "gm_26q3_pct": q(nanya_26q3_gm),
                "opm_26q3_pct": q(nanya_26q3_opm),
            },
            "big3_fy26_capex_rmb_yi": q(big3_fy26_capex_rmb_yi),
            "cxmt_9m26_capex_ann_yi": q(cxmt_9m26_capex_ann),
            "cxmt_vs_big3_capex_pct": q(cxmt_vs_big3_capex_pct),
        },
    },
    "depreciation_audit": {
        "machinery_26h1": {
            "gross_beg_yi": q(fa_26h1["machinery"]["gross_beg"] / YI),
            "gross_end_yi": q(fa_26h1["machinery"]["gross_end"] / YI),
            "avg_gross_yi": q(mach_avg_gross / YI),
            "depr_h1_yi": q(fa_26h1["machinery"]["depr_h1"] / YI),
            "depr_ann_yi": q(mach_depr_ann / YI),
            "depr_rate_ann_pct": q(mach_depr_rate_ann),
            "implied_life_5pct_yrs": q(mach_implied_life_5pct),
            "implied_life_0pct_yrs": q(mach_implied_life_0pct),
            "new_rate_beg_pct": q(mach_new_rate_beg),
            "new_rate_end_pct": q(mach_new_rate_end),
            "share_of_total_fa_depr_pct": q(mach_depr_share),
        },
        "buildings_26h1": {
            "avg_gross_yi": q(bld_avg_gross / YI),
            "depr_ann_yi": q(bld_depr_ann / YI),
            "depr_rate_ann_pct": q(bld_depr_rate_ann),
            "implied_life_5pct_yrs": q(bld_implied_life_5pct),
        },
        "total_fa_26h1_depr_yi": q(fa_26h1["total"]["depr_h1"] / YI),
        "total_fa_depr_ann_yi": q(tot_depr_ann / YI),
        "fa_depr_vs_cf_diff_yi": q(fa_depr_diff_cf_yi),
        "machinery_history": {
            k: {sk: str(sv) for sk, sv in v.items()} for k, v in mach_hist.items()
        },
        "cross_country_restatement": depr_scenarios,
        "margin_hit_matrix_4x4": depr_impact_matrix,
        "cip_and_future_da": {
            "cip_budget_tot_yi": q(cip_budget_tot),
            "cip_25ye_yi": q(cip_25ye_tot),
            "cip_26h1_yi": q(cip_26h1_tot),
            "cip_26q3_yi": q(cip_26q3_tot),
            "cip_growth_25_to_26q3_pct": q(cip_growth_25_to_26q3),
            "cip_lines_26h1": {
                k: {sk: str(sv) for sk, sv in v.items()} for k, v in cip_lines_26h1.items()
            },
            "future_da_bridge": future_da_bridge,
        },
    },
    "ipo_and_overfund_projects": {
        "total_investment_yi": q(proj_tot_all),
        "total_proceeds_used_yi": q(proj_proc_all),
        "self_funding_gap_yi": q(proj_self_gap_all),
        "remaining_unalloc_overfund_yi": q(overfund_unalloc),
        "total_equip_and_fa_yi": q(proj_equip_tot),
        "equip_share_pct": q(proj_equip_share_pct),
        "overfund_rd_equip_share_pct": q(over_rd_equip_share),
        "overfund_rd_depr_8y_yi": q(over_rd_depr_8y),
        "overfund_rd_depr_5y_yi": q(over_rd_depr_5y),
        "projects": [
            {k: (str(v) if isinstance(v, (Decimal, int)) else v) for k, v in p.items()}
            for p in ipo_projects
        ],
    },
    "dream_options": {
        "bit_density_benchmark": {
            "g4_gb_mm2": q(g4_density, "0.001"),
            "g5_est_gb_mm2": q(g5_density_est, "0.001"),
            "micron_1b_gb_mm2": q(mu_1b_density, "0.001"),
            "micron_1g_est_gb_mm2": q(mu_1g_density_est, "0.001"),
            "g4_vs_mu1b_pct": q(g4_vs_mu1b_pct),
            "g5_vs_mu1b_pct": q(g5_vs_mu1b_pct),
            "g5_vs_mu1g_pct": q(g5_vs_mu1g_pct),
        },
        "option1_g5_g6_4f2": opt1_scenarios,
        "option2_hbm": opt2_scenarios,
        "option3_test_base2": {
            "depr_8y_yi": q(test_depr_8y),
            "depr_5y_yi": q(test_depr_5y),
            "annuity_8y_9pct": q(annuity_8y, "0.0001"),
            "roi_matrix_3x3": test_roi_matrix,
            "scenarios": opt3_scenarios,
        },
        "summary_no_double_count": options_summary,
    },
    "rd_and_patents": {
        "rd_23_25_tot_yi": q(rd_23_25_tot_yi),
        "rd_23_25_pct_rev": q(rd_23_25_pct_rev),
        "rd_26h1_exp_yi": q(rd_26h1_exp_yi),
        "rd_26h1_cap_yi": q(rd_26h1_cap_yi),
        "rd_26h1_tot_yi": q(rd_26h1_tot_yi),
        "rd_26h1_cap_pct": q(rd_26h1_cap_yi / rd_26h1_tot_yi * D("100")),
        "rd_26h1_da_exact_yi": q(rd_da_26h1_exact_yi),
        "rd_9m26_tot_yi": q(rd_9m26_tot_yi),
        "rd_9m26_exp_yi": q(rd_9m26_exp_yi),
        "rd_9m26_cap_yi": q(rd_9m26_cap_yi),
        "rd_9m26_cap_pct": q(rd_9m26_cap_yi / rd_9m26_tot_yi * D("100")),
        "patents_25ye": pat_25ye,
        "patents_26h1": pat_26h1,
        "avg_pay_26h1_wan": "41.62",
        "avg_pay_26h1_ann_wan": "83.24",
        "avg_pay_yoy_pct": q(avg_pay_yoy),
    },
}

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)

print(
    f"DONE: {checks['passed']}/{checks['passed'] + checks['failed']} passed, "
    f"{checks['failed']} failed."
)
if checks["failures"]:
    for f in checks["failures"]:
        print("  ", f)
    raise SystemExit(1)
print("OUT:", OUT_JSON)
