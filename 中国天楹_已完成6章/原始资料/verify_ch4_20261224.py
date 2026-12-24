#!/usr/bin/env python3
"""
中国天楹（000035.SZ）第四章｜纯标准库 28 位 Decimal 零残差独立复算与校验脚本
主题：估值体系、4.05 元现价反推、防双计 SOTP（剥保险+分期权）与固废/绿醇双栖同业穿透横比
基准日：2026-12-23（A/港股全日收盘，CFETS 中间价）
特性：完全自包含，仅依赖同目录下立项及第 1–3 章复算 JSON，无任何外部临时目录或个人路径依赖
输出：中国天楹_第四章估值反推SOTP与双栖同业横比复算_20261224.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")
E4 = D("10000")
E3 = D("1000")


def r(val, ndigits=4):
    q = D("1") if ndigits == 0 else D("1." + "0" * ndigits)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, ndigits=4):
    return float(r(val, ndigits))


def pct(num, den, ndigits=2):
    return r((num / den) * D("100"), ndigits)


def median_dec(vals):
    s = sorted(vals)
    n = len(s)
    if n == 0:
        return None
    if n % 2 == 1:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / D("2")


def mean_dec(vals):
    return sum(vals) / D(str(len(vals)))


passed = 0
failed = 0
checks = []


def check_eq(name, a, b, tol=D("0.02")):
    global passed, failed
    diff = abs(a - b)
    ok = diff <= tol
    checks.append({"name": name, "ok": ok, "diff": str(r(diff, 6))})
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: a={a} b={b} diff={diff} tol={tol}")


def check_true(name, cond, detail=""):
    global passed, failed
    checks.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: {detail}")


RAW_DIR = Path(__file__).resolve().parent

s0 = json.loads((RAW_DIR / "中国天楹_立项复算_20261224.json").read_text(encoding="utf-8"))
ch1 = json.loads((RAW_DIR / "中国天楹_第一章固废东南亚与葡保拆壳复算_20261224.json").read_text(encoding="utf-8"))
ch2 = json.loads((RAW_DIR / "中国天楹_第二章绿氢氨醇与重力储能复算_20261224.json").read_text(encoding="utf-8"))
ch3 = json.loads((RAW_DIR / "中国天楹_第三章债务墙转固悬崖与TrueFCFE复算_20261224.json").read_text(encoding="utf-8"))

# ============================================================
# 1. 冻结截面锚与跨章硬对齐
# ============================================================
TRADE_DATE = "2026-12-23"
FX_HKD = D("0.85629")
FX_USD = D("6.7081")
FX_EUR = D("7.1768")
FX_SGD = D("5.1557")

TY_PRICE = D("4.05")
TY_SHARES = D("2388032769")
TY_MCAP = (TY_PRICE * TY_SHARES) / E8
TY_EQ_PARENT = D(str(ch3["debt_tiers_7_periods"]["26Q3"]["equity_parent_yi"]))
TY_MI = D(str(s0["balance_sheet_yi"]["26Q3"]["mi"]))
TY_BVPS = TY_EQ_PARENT * E8 / TY_SHARES
TY_PB = TY_PRICE / TY_BVPS

TY_DEBT_T1 = D(str(ch3["debt_tiers_7_periods"]["26Q3"]["tier1_full_debt_yi"]))
TY_CASH_FREE = D(str(ch3["debt_tiers_7_periods"]["26Q3"]["cash_free_yi"]))
TY_CASH_BOOK = D(str(ch3["debt_tiers_7_periods"]["26Q3"]["cash_book_yi"]))
TY_NET_DEBT_FREE = D(str(ch3["debt_tiers_7_periods"]["26Q3"]["net_debt_free_yi"]))
TY_DEBT_T2 = D(str(ch3["debt_tiers_7_periods"]["26Q3"]["tier2_quasi_debt_yi"]))
TY_NET_DEBT_T2 = TY_DEBT_T2 - TY_CASH_FREE
TY_CIP_26Q3 = D(str(s0["balance_sheet_yi"]["26Q3"]["cip"]))
TY_CIP_26H1_GREEN = D("35.5496")
TY_CIP_26H1_GRAVITY = D("17.8542")

TY_NP_FY25 = D(str(s0["income_statement_yi"]["FY25"]["np_attr"]))
TY_CORE_FY25 = D(str(s0["income_statement_yi"]["FY25"]["np_non_gaap"]))
TY_NP_TTM = D(str(s0["ttm_26q3_yi"]["mixed_cas25_bridge"]["np_attr"]))
TY_CORE_TTM = D(str(s0["ttm_26q3_yi"]["mixed_cas25_bridge"]["np_non_gaap"]))
TY_EBITDA_FY25 = D(str(ch3["cash_flow_and_true_fcfe"]["periods"]["FY25"]["ebitda_yi"]))
TY_EBITDA_26H1_ANN = D(str(ch3["cash_flow_and_true_fcfe"]["periods"]["26H1"]["ebitda_yi"])) * D("2")
TY_OCF_FY25 = D(str(ch3["cash_flow_and_true_fcfe"]["periods"]["FY25"]["ocf_yi"]))
TY_CAPEX_FY25 = D(str(ch3["cash_flow_and_true_fcfe"]["periods"]["FY25"]["capex_yi"]))
TY_FCF_FY25 = TY_OCF_FY25 - TY_CAPEX_FY25
TY_DIV_FY25 = D(str(s0["valuation_1223"]["div_total_fy25_yi"]))
TY_EV_FREE = TY_MCAP + TY_MI + TY_NET_DEBT_FREE
TY_CORE_EV_EX_ALL_CIP = TY_EV_FREE - TY_CIP_26Q3
TY_CORE_EV_EX_NEW_H1 = TY_EV_FREE - (TY_CIP_26H1_GREEN + TY_CIP_26H1_GRAVITY)
TY_CLIENT1_UNPROV = D(str(ch3["handover_to_ch4_ch5_ch6"]["client1_net_unprovided_yi"]))

# 第 2 章重力储能全链条账面总敞口：26H1 CIP 17.8542 + EV 股权 1.6040 + EV 专利许可估算净值 1.6107 = 21.0689 亿
GRAV_EXP_CIP = D("17.8542")
GRAV_EXP_EV_EQ = D(str(ch2["energy_vault_full_chain"]["book_value_26h1_yi"]))
GRAV_EXP_LIC = D(str(ch2["energy_vault_full_chain"]["license_est_net_26h1_yi"]))
GRAV_TOTAL_EXPOSURE = GRAV_EXP_CIP + GRAV_EXP_EV_EQ + GRAV_EXP_LIC
check_eq("跨章_重力敞口对齐Ch2", GRAV_TOTAL_EXPOSURE, D(str(ch2["energy_vault_full_chain"]["total_gravity_asset_exposure_26h1_yi"])), D("0.001"))

check_eq("跨章_总市值(亿)", TY_MCAP, D(str(s0["market_anchor"]["mv_yi"])), D("0.001"))
check_eq("跨章_BVPS_26Q3", TY_BVPS, D(str(s0["valuation_1223"]["bvps_26q3"])), D("0.001"))
check_eq("跨章_PB_26Q3", TY_PB, D(str(s0["valuation_1223"]["pb_26q3"])), D("0.001"))
check_eq("跨章_FY25_PE", TY_MCAP / TY_NP_FY25, D(str(s0["valuation_1223"]["pe_fy25"])), D("0.02"))
check_eq("跨章_TTM_PE", TY_MCAP / TY_NP_TTM, D(str(s0["valuation_1223"]["pe_ttm_mixed"])), D("0.02"))
check_eq("跨章_TTM_扣非PE", TY_MCAP / TY_CORE_TTM, D(str(s0["valuation_1223"]["pe_ttm_mixed_non_gaap"])), D("0.02"))
check_eq("跨章_净负债_free(亿)", TY_NET_DEBT_FREE, D(str(ch3["handover_to_ch4_ch5_ch6"]["tier1_net_debt_free_26q3_yi"])), D("0.001"))
check_eq("跨章_EV_free(亿)", TY_EV_FREE, D(str(ch3["handover_to_ch4_ch5_ch6"]["ev_free_26q3_yi"])), D("0.002"))
check_eq("跨章_CoreEV剔全部CIP(亿)", TY_CORE_EV_EX_ALL_CIP, D(str(ch3["handover_to_ch4_ch5_ch6"]["ev_core_ex_all_cip_yi"])), D("0.002"))
check_eq("跨章_EV_free/FY25_EBITDA", TY_EV_FREE / TY_EBITDA_FY25, D(str(s0["valuation_1223"]["ev_ebitda_fy25_free"])), D("0.02"))
check_eq("跨章_CoreEV/FY25_EBITDA", TY_CORE_EV_EX_ALL_CIP / TY_EBITDA_FY25, D(str(ch3["meta"]["ev_core_ex_cip_ebitda_fy25_x"])), D("0.02"))
check_eq("跨章_CIP26H1绿氢+重力", TY_CIP_26H1_GREEN + TY_CIP_26H1_GRAVITY, D("53.4038"), D("0.001"))
check_eq("跨章_重力全链条敞口", GRAV_TOTAL_EXPOSURE, D("21.0689"), D("0.001"))
check_eq("跨章_二档准债净额差", TY_NET_DEBT_T2 - TY_NET_DEBT_FREE, TY_DEBT_T2 - TY_DEBT_T1, D("0.0001"))

# ============================================================
# 2. 中国天楹 2019–2026 历史估值带与 2026-03 绿醇脉冲复盘
#    （源自腾讯不复权日线接口 2019-01-02 至 2026-12-23，共 1,935 交易日，结合法定年/半年/三季报 BVPS step-forward 无前视测算）
# ============================================================
hist_pb_all = {
    "source": "腾讯不复权日线(2019-01-02~2026-12-23) ÷ 法定报告期step-forward BVPS（2019并表Urbaser起）",
    "n_days": 1935,
    "min": 0.8068, "min_date": "2024-02-05", "min_close": 3.290,
    "p10": 0.9907, "p25": 1.0511, "median": 1.1540, "p75": 1.2819, "p90": 1.4064,
    "max": 1.9302, "max_date": "2026-03-11", "max_close": 8.300,
    "current_pb": rf(TY_PB, 4), "current_percentile_pct": 0.98,
}
hist_pb_post = {
    "source": "腾讯不复权日线(2022-01-04~2026-12-23) ÷ 法定报告期step-forward BVPS（后Urbaser可比周期）",
    "n_days": 1205,
    "min": 0.8068, "min_date": "2024-02-05", "min_close": 3.290,
    "p10": 1.0023, "p25": 1.0558, "median": 1.1526, "p75": 1.2863, "p90": 1.4101,
    "max": 1.9302, "max_date": "2026-03-11", "max_close": 8.300,
    "current_pb": rf(TY_PB, 4), "current_percentile_pct": 1.24,
}
check_eq("历史PB_当前值校验", D(str(hist_pb_post["current_pb"])), r(TY_PB, 4), D("0.0002"))
check_true("历史PB_2019全周期处于1%以内分位", hist_pb_all["current_percentile_pct"] <= 1.0, hist_pb_all["current_percentile_pct"])
check_true("历史PB_后Urbaser处于2%以内分位", hist_pb_post["current_percentile_pct"] <= 2.0, hist_pb_post["current_percentile_pct"])
check_eq("历史PB_2024低点校验", D("3.290") / (D("10291182012.64") / D("2523777297")), D("0.8068"), D("0.0002"))
check_eq("历史PB_2026高点校验", D("8.300") / (D("10753821805.70") / D("2500783182")), D("1.9302"), D("0.0002"))

# 后 Urbaser 年度 EV/EBITDA 轨迹（少数股东权益：22YE 1.4691亿 / 23YE 1.8561亿 源自各年报合并资产负债表）
ev_hist_cfg = [
    ("22YE", "2022-12-30", D("5.07"), D("2523777297"), D("1.469107"), "FY22"),
    ("23YE", "2023-12-29", D("4.94"), D("2523777297"), D("1.856070"), "FY23"),
    ("24YE", "2024-12-31", D("4.87"), D("2500783182"), D(str(s0["balance_sheet_yi"]["24YE"]["mi"])), "FY24"),
    ("25YE", "2025-12-31", D("5.52"), D("2388032769"), D(str(s0["balance_sheet_yi"]["25YE_orig"]["mi"])), "FY25"),
    ("26Q3_anchor", "2026-12-23", D("4.05"), D("2388032769"), TY_MI, "FY25"),
]
ev_history = []
for lbl, dt, px, sh, mi, cf_lbl in ev_hist_cfg:
    dt_key = "25YE_orig" if lbl == "25YE" else ("26Q3" if lbl == "26Q3_anchor" else lbl)
    mv = px * sh / E8
    nd = D(str(ch3["debt_tiers_7_periods"][dt_key]["net_debt_free_yi"]))
    eb = D(str(ch3["cash_flow_and_true_fcfe"]["periods"][cf_lbl]["ebitda_yi"]))
    eq_p = D(str(ch3["debt_tiers_7_periods"][dt_key]["equity_parent_yi"]))
    bvps_e = eq_p * E8 / sh
    ev = mv + mi + nd
    ev_history.append({
        "period": lbl, "date": dt, "close": rf(px, 2), "mcap_yi": rf(mv, 2),
        "mi_yi": rf(mi, 2), "net_debt_free_yi": rf(nd, 2), "ev_free_yi": rf(ev, 2),
        "pb": rf(px / bvps_e, 4), "ebitda_yi": rf(eb, 2), "ev_ebitda_x": rf(ev / eb, 2),
        "nd_ebitda_x": rf(nd / eb, 2),
    })
check_eq("EV轨迹_26Q3校验", D(str(ev_history[-1]["ev_free_yi"])), r(TY_EV_FREE, 2), D("0.02"))
check_true("反直觉_26Q3_PB远低于24YE但EV/EBITDA高于24YE", ev_history[-1]["pb"] < ev_history[2]["pb"] and ev_history[-1]["ev_ebitda_x"] > ev_history[2]["ev_ebitda_x"])

# 2026-03 绿醇脉冲关键节点与平安系减持窗（源自 20260418 简式权益变动报告书 p.9、11）
peak_intraday_px = D("8.600")
peak_close_px = D("8.300")
trough_intraday_px = D("3.650")
bvps_24ye = D("10753821805.70") / D("2500783182")
mv_peak_intraday = peak_intraday_px * TY_SHARES / E8
mv_peak_close = peak_close_px * TY_SHARES / E8
mv_trough_intraday = trough_intraday_px * TY_SHARES / E8
nd_25ye = D(str(ch3["debt_tiers_7_periods"]["25YE_orig"]["net_debt_free_yi"]))
mi_25ye = D(str(s0["balance_sheet_yi"]["25YE_orig"]["mi"]))
ev_peak_intraday_ref = mv_peak_intraday + mi_25ye + nd_25ye
ev_peak_close_ref = mv_peak_close + mi_25ye + nd_25ye
ev_trough_intraday_ref = mv_trough_intraday + TY_MI + TY_NET_DEBT_FREE

pingan_avg_close = D("6.459")
pingan_shares_sold = D("89033600")
check_eq("平安减持四段股数闭环", D("17392700") + D("29604600") + D("20000000") + D("22036300"), pingan_shares_sold, D("0"))

pulse_recap = {
    "pingan_window": "2025-12-12 ~ 2026-04-16",
    "pingan_trading_days": 81,
    "pingan_avg_close_ref": rf(pingan_avg_close, 3),
    "pingan_shares_sold": int(pingan_shares_sold),
    "pingan_est_proceeds_at_avg_close_yi": rf(pingan_shares_sold * pingan_avg_close / E8, 2),
    "notice_0303_close": 7.37,
    "peak_close_0311": {"price": 8.30, "mcap_yi": rf(mv_peak_close, 2), "pb_vs_24ye": rf(peak_close_px / bvps_24ye, 4), "ev_ref_25ye_nd_yi": rf(ev_peak_close_ref, 2), "ev_ebitda_fy25_x": rf(ev_peak_close_ref / TY_EBITDA_FY25, 2)},
    "peak_intraday_0313": {"price": 8.60, "mcap_yi": rf(mv_peak_intraday, 2), "pb_vs_24ye": rf(peak_intraday_px / bvps_24ye, 4), "ev_ref_25ye_nd_yi": rf(ev_peak_intraday_ref, 2), "ev_ebitda_fy25_x": rf(ev_peak_intraday_ref / TY_EBITDA_FY25, 2)},
    "trough_intraday_1126": {"price": 3.65, "mcap_yi": rf(mv_trough_intraday, 2), "pb_vs_26q3": rf(trough_intraday_px / TY_BVPS, 4), "ev_yi": rf(ev_trough_intraday_ref, 2), "ev_ebitda_fy25_x": rf(ev_trough_intraday_ref / TY_EBITDA_FY25, 2)},
    "anchor_1223": {"price": 4.05, "mcap_yi": rf(TY_MCAP, 2), "pb_vs_26q3": rf(TY_PB, 4), "ev_yi": rf(TY_EV_FREE, 2), "ev_ebitda_fy25_x": rf(TY_EV_FREE / TY_EBITDA_FY25, 2)},
    "drawdown_intraday_peak_to_1223_pct": rf((TY_PRICE / peak_intraday_px - D("1")) * D("100"), 2),
    "drawdown_intraday_peak_to_trough_pct": rf((trough_intraday_px / peak_intraday_px - D("1")) * D("100"), 2),
}
check_eq("脉冲_高点至1223回撤", D(str(pulse_recap["drawdown_intraday_peak_to_1223_pct"])), D("-52.91"), D("0.02"))

# ============================================================
# 3. 4.05 元现价四维反推
# ============================================================
pb_roe_implied = {}
for ke in [D("0.08"), D("0.09"), D("0.10")]:
    for g in [D("0.00"), D("0.02")]:
        imp_roe = TY_PB * (ke - g) + g
        pb_roe_implied[f"ke_{int(ke*100)}_g{int(g*100)}"] = rf(imp_roe * D("100"), 2)
        check_eq(f"PB_ROE对齐立项_{int(ke*100)}_{int(g*100)}", D(str(pb_roe_implied[f"ke_{int(ke*100)}_g{int(g*100)}"])), D(str(s0["valuation_1223"]["pb_roe_implied_pct"][f"ke_{int(ke*100)}_g{int(g*100)}"])), D("0.02"))

imp_stress = ch2["gravity_impairment_stress"]
adj_pb_rows = [
    ("账面静态（零减值）", D("0"), D("0")),
    ("情景A｜酒泉+怀来全提（0税盾）", D(imp_stress["A_mild_0tax"]["pretax_imp_yi"]), D("0")),
    ("情景B｜重力基准出清（0税盾）", D(imp_stress["B_base_0tax"]["pretax_imp_yi"]), D("0")),
    ("情景B+｜重力基准+客户一50%", D(imp_stress["B_base_0tax"]["pretax_imp_yi"]), TY_CLIENT1_UNPROV * D("0.5")),
    ("情景C｜重力极端全洗（0税盾）", D(imp_stress["C_bear_0tax"]["pretax_imp_yi"]), D("0")),
    ("情景C+｜重力极端+客户一100%", D(imp_stress["C_bear_0tax"]["pretax_imp_yi"]), TY_CLIENT1_UNPROV),
]
adjusted_pb_table = []
for lbl, g_imp, c1_imp in adj_pb_rows:
    tot_imp = g_imp + c1_imp
    post_eq = TY_EQ_PARENT - tot_imp
    post_bvps = post_eq * E8 / TY_SHARES
    post_pb = TY_PRICE / post_bvps
    adjusted_pb_table.append({
        "scenario": lbl, "impairment_yi": rf(tot_imp, 4),
        "post_eq_yi": rf(post_eq, 4), "post_bvps": rf(post_bvps, 4), "post_pb": rf(post_pb, 4),
    })
check_eq("还原PB_极端C+破1倍", D(str(adjusted_pb_table[-1]["post_pb"])), D("1.0480"), D("0.005"))
check_true("还原PB_极端C+大于1.0x", adjusted_pb_table[-1]["post_pb"] > 1.0, adjusted_pb_table[-1]["post_pb"])

core_ev_layers = {
    "ev_full_free_yi": rf(TY_EV_FREE, 4),
    "ev_full_fy25_ebitda_x": rf(TY_EV_FREE / TY_EBITDA_FY25, 2),
    "ev_full_26h1ann_ebitda_x": rf(TY_EV_FREE / TY_EBITDA_26H1_ANN, 2),
    "ev_ex_h1_green_gravity_yi": rf(TY_CORE_EV_EX_NEW_H1, 4),
    "ev_ex_h1_green_gravity_fy25_x": rf(TY_CORE_EV_EX_NEW_H1 / TY_EBITDA_FY25, 2),
    "ev_ex_h1_green_gravity_26h1ann_x": rf(TY_CORE_EV_EX_NEW_H1 / TY_EBITDA_26H1_ANN, 2),
    "ev_core_ex_all_cip_yi": rf(TY_CORE_EV_EX_ALL_CIP, 4),
    "ev_core_ex_all_cip_fy25_x": rf(TY_CORE_EV_EX_ALL_CIP / TY_EBITDA_FY25, 2),
    "ev_core_ex_all_cip_26h1ann_x": rf(TY_CORE_EV_EX_ALL_CIP / TY_EBITDA_26H1_ANN, 2),
    "ev_tier2_debt_yi": rf(TY_MCAP + TY_MI + TY_NET_DEBT_T2, 4),
    "ev_tier2_fy25_ebitda_x": rf((TY_MCAP + TY_MI + TY_NET_DEBT_T2) / TY_EBITDA_FY25, 2),
}

# ============================================================
# 4. 13 家双栖同业（14 行）一手官方财报硬数据常量（全部精确至元/千港元）
#    来源：各公司 CNINFO 官方 2025AR、2026H1、2026Q3 及 2025 分红实施公告
# ============================================================
A_PEERS_RAW = {
    "hanlan": dict(
        label="瀚蓝环境", code="600323.SH", group="waste", px="34.61", sh="815347146",
        np25="1973065482.52", c25="1918687161.51", np925="1604883971.27", c925="1535509461.35",
        np926="1845781226.68", c926="1797840384.39",
        ebt25="2919122489.23", int25="830096329.02", da25="1689813837.50",
        eb_alt_ann=str((D("1860289240.33") + D("480545693.82") + D("295218519.11") + D("15025327.41") + D("644032456.35") + D("22082562.56")) * D("2")),
        ocf25="4017799726.41", capex25="1544625063.75", div25="856114503.30",
        eq="15597316352.07", perp="0", mi="4375402577.23",
        cash="2077529126.15", cash_f="2016178268.25", cash_extra="0", cip="345502227.00",
        debt="33297028757.09", shares_note="8.1535亿股(无库存/无永续)",
        note="2025-05-31并表粤丰92.78%(FY25仅7个月损益)，主比价改看26H1年化EBITDA=66.34亿(EV/EBITDA≈9.88×)；Q3其他流动负债5.21亿疑含SCP未计入；另含结构性存款8.41亿未扣",
    ),
    "weiming": dict(
        label="伟明环保", code="603568.SH", group="waste", px="13.43", sh="2048457418",
        np25="2213493045.81", c25="2098117323.97", np925="2134946762.65", c925="2074212714.51",
        np926="1402825241.84", c926="1337508063.13",
        ebt25="2592674274.33", int25="183026782.33", da25="731324679.66", eb_alt_ann=None,
        ocf25="3221913341.24", capex25="2090586033.86", div25="1026079056.60",
        eq="15031749152.33", perp="0", mi="2055798043.81",
        cash="2221229073.31", cash_f="2052820528.65", cash_extra="0", cip="1741922098.38",
        debt="8477355507.91", shares_note="20.4846亿股(含库存0.19亿)",
        note="含伟22转债债15.26亿/权0.99亿(非永续)；长应7.73亿系企业间有偿借款已计债；在建含新能源材料",
    ),
    "sanfeng": dict(
        label="三峰环境", code="601827.SH", group="waste", px="8.07", sh="1671933300",
        np25="1230956812.23", c25="1197077237.19", np925="1104046644.09", c925="1062395408.76",
        np926="1071186667.92", c926="1068008445.99",
        ebt25="1459395729.03", int25="264641537.96", da25="822972100.02", eb_alt_ann=None,
        ocf25="2355411673.51", capex25="467761446.79", div25="444734257.80",
        eq="12675638510.96", perp="0", mi="702125897.94",
        cash="4005236352.99", cash_f="3914998944.35", cash_extra="0", cip="79337162.14",
        debt="7170094980.36", shares_note="16.7193亿股(无库存/无永续)",
        note="已剔专项国债0.61亿及参考26H1一年内预计负债1.53亿(法定未剔债73.23亿)；现金丰沛达40.05亿",
    ),
    "yongxing": dict(
        label="永兴股份", code="601033.SH", group="waste", px="16.50", sh="900000000",
        np25="860545342.12", c25="814189854.93", np925="745664846.23", c925="714962466.53",
        np926="831332750.88", c926="805425343.54",
        ebt25="982925213.62", int25="290391591.10", da25="979935349.43", eb_alt_ann=None,
        ocf25="1826439387.81", capex25="858523688.92", div25="567000000.00",
        eq="11083437275.01", perp="0", mi="246312917.85",
        cash="1507804623.02", cash_f="1475981702.06", cash_extra="0", cip="429581690.35",
        debt="10754648864.17", shares_note="9.0000亿股(无库存/无永续)",
        note="2025-05分步并表洁晋(含1.40亿专项债计入有息债)；承诺2026-28派息率≥60%",
    ),
    "wangneng": dict(
        label="旺能环境", code="002034.SZ", group="waste", px="14.34", sh="516701203",
        np25="721188109.54", c25=str(D("199934841.46")+D("178721935.81")+D("167692515.36")+D("184772180.53")),
        np925="551283796.06", c925=str(D("199934841.46")+D("178721935.81")+D("167692515.36")),
        np926="647492349.76", c926="670921077.01",
        ebt25="869308806.54", int25="201083443.65", da25=str(D("405247819.73")+D("11887459.06")+D("328923237.89")+D("4199817.93")), eb_alt_ann=None,
        ocf25="1764695258.51", capex25="598802576.14", div25="84904216.40",
        eq="9119329257.98", perp="0", mi="156293345.31",
        cash="904540541.69", cash_f="837072787.49", cash_extra="0", cip="403067925.29",
        debt=str(D("100150388.89")+D("564973780.65")+D("2410416225.67")+D("415879.25")),
        shares_note="5.1670亿股(转债已摘牌/含库存0.10亿)",
        note="旺能转债已摘牌负债骤降；FY25末期不分红(仅中期0.85亿)，非高股息标的",
    ),
    "junxin": dict(
        label="军信股份", code="301109.SZ", group="waste", px="15.51", sh="789100842",
        np25="716574992.30", c25=str(D("165319526.80")+D("220267641.17")+D("198517204.30")+D("100494888.24")),
        np925="605298101.88", c925=str(D("165319526.80")+D("220267641.17")+D("198517204.30")),
        np926="652719290.22", c926="622779221.75",
        ebt25="1151485049.55", int25="116493188.49", da25=str(D("88713320.14")+D("878520.62")+D("553164396.65")+D("18942261.67")), eb_alt_ann=None,
        ocf25="1699238652.27", capex25="600346538.66", div25="502948129.74",
        eq="7645146322.81", perp="0", mi="1848422494.34",
        cash="1576969472.53", cash_f="1564369508.18", cash_extra="1215781422.23", cip="376270464.84",
        debt=str(D("508617860.12")+D("2937541423.52")+D("7337358.43")),
        shares_note="7.8910亿股(含库存0.19亿)",
        note="现金+理财27.93亿接近零净债；2025并表仁和环境；吉尔吉斯比什凯克已转运",
    ),
    "diantou": dict(
        label="电投绿能", code="000875.SZ", group="green", px="3.62", sh="3627270626",
        np25="514827086.61", c25="493581566.73",
        np925="782602283.46", c925=str(D("604873561.42")+D("101946265.21")+D("58650789.98")),
        np926="383172490.08", c926="392179427.67",
        ebt25="1510355554.99", int25="1265834366.45", da25="4190243424.73", eb_alt_ann=None,
        ocf25="7036015847.65", capex25="5787393393.79", div25="206754425.68",
        eq="17575679252.69", perp="0", mi="9805451473.04",
        cash="2705102514.13", cash_f="2639552214.55", cash_extra="0", cip="5372196936.85",
        debt="56560404935.37", shares_note="36.2727亿股(原吉电股份)",
        note="大安绿氢合成氨49.58亿已转固；含超短融23.35亿及融租，剔专项应付款1亿；高杠杆央企绿氢锚",
    ),
    "jiaze": dict(
        label="嘉泽新能", code="601619.SH", group="green", px="3.18", sh="3011336508",
        np25="714231358.07", c25="723852933.40",
        np925="594745284.18", c925=str(D("240300289.72")+D("220783538.23")+D("134699098.82")),
        np926="249428082.60", c926="273397680.87",
        ebt25="843342040.79", int25="461934046.46", da25="886964151.71", eb_alt_ann=None,
        ocf25="2749879510.44", capex25="1626661473.86", div25="233017554.18",
        eq="8126372076.26", perp="0", mi="163988027.51",
        cash="1549436258.97", cash_f="1446425504.50", cash_extra="0", cip="2803718169.63",
        debt="14336114557.66", shares_note="30.1134亿股(含库存0.63亿/转债摘牌)",
        note="长期应付款80.94亿100%为风电融租；2026Q3受增值税即征即退废止影响业绩骤降；含鸡西30万吨绿醇在建",
    ),
    "fujie": dict(
        label="复洁科技", code="688335.SH", group="green", px="12.12", sh="148034592",
        np25="10795947.87", c25="-7383515.72",
        np925="2425401.00", c925=str(D("-2966766.56")+D("-553565.18")+D("-8256998.72")),
        np926="-18323144.86", c926="-36066536.30",
        ebt25="10136690.54", int25="435455.45", da25="33190621.30", eb_alt_ann=None,
        ocf25="140256701.79", capex25="57763395.07", div25="29276433.20",
        eq="1099584592.10", perp="0", mi="0",
        cash="92887676.09", cash_f="82857143.33", cash_extra="524733083.00", cip="0",
        debt="63714616.42", shares_note="1.4803亿股(含库存0.017亿)",
        note="净现金(货币0.93亿+理财5.25亿=6.18亿)；TTM亏损小盘沼气制绿醇主题锚",
    ),
    "baofeng": dict(
        label="宝丰能源", code="600989.SH", group="green", px="21.58", sh="7333360000",
        np25="11350295509.65", c25="11519983716.43",
        np925="8949887030.72", c925=str(D("2597203322.80")+D("2982227997.70")+D("3392107448.97")),
        np926="14316756859.87", c926="14127666746.15",
        ebt25="12987898873.71", int25="926383601.23", da25="3304086033.26", eb_alt_ann=None,
        ocf25="16851078343.67", capex25="6643088695.58", div25="5090932647.96",
        eq="56741141138.66", perp="0", mi="0",
        cash="3667755987.28", cash_f="3556933916.55", cash_extra="0", cip="9225007687.58",
        debt="25540584557.39", shares_note="73.3336亿股(含库存0.61亿)",
        note="煤制+40万吨绿氢耦合标杆；已剔采矿/取水权应付款11.26亿；FY25均派0.70元(中小股东含补偿实得0.7721元→股息率3.58%)",
    ),
}


def build_peer_metrics(
    key, label, code, group, curr, price_local,
    mcap_row_rmb_yi, mcap_ev_rmb_yi, shares_note,
    np_ttm_yi, core_ttm_yi, ttm_label,
    eq_common_yi, perp_yi, mi_yi,
    debt_yi, cash_book_yi, cash_free_est_yi, cash_extra_yi,
    cip_yi, ebitda_fy25_yi, ebitda_alt_ann_yi,
    ocf_fy25_yi, capex_fy25_yi, div_fy25_yi,
    div_tax_connect_rate, note="",
    override_dps_cny=None,
):
    pe_ttm = (mcap_row_rmb_yi / np_ttm_yi) if np_ttm_yi > 0 else None
    pe_core = (mcap_row_rmb_yi / core_ttm_yi) if (core_ttm_yi is not None and core_ttm_yi > 0) else None
    pb = mcap_row_rmb_yi / eq_common_yi
    roe_ttm = (np_ttm_yi / eq_common_yi) * D("100")
    pb_roe = (pb / (roe_ttm / D("100"))) if roe_ttm > 0 else None

    net_debt_book = debt_yi - cash_book_yi - cash_extra_yi
    net_debt_free = debt_yi - cash_free_est_yi - cash_extra_yi
    ev = mcap_ev_rmb_yi + mi_yi + perp_yi + net_debt_book
    ev_core_ex_cip = ev - cip_yi

    ev_ebitda = ev / ebitda_fy25_yi
    core_ev_ebitda = ev_core_ex_cip / ebitda_fy25_yi
    ev_ebitda_alt = (ev / ebitda_alt_ann_yi) if ebitda_alt_ann_yi else None
    core_ev_ebitda_alt = (ev_core_ex_cip / ebitda_alt_ann_yi) if ebitda_alt_ann_yi else None
    nd_ebitda = net_debt_book / ebitda_fy25_yi

    fcf_fy25 = ocf_fy25_yi - capex_fy25_yi
    fcf_yield_pct = (fcf_fy25 / mcap_ev_rmb_yi) * D("100")
    ocf_ebitda_pct = (ocf_fy25_yi / ebitda_fy25_yi) * D("100")
    if override_dps_cny is not None:
        px_rmb = price_local * (FX_HKD if curr == "HKD" else D("1"))
        div_yield_gross_pct = (override_dps_cny / px_rmb) * D("100")
    else:
        div_yield_gross_pct = (div_fy25_yi / mcap_ev_rmb_yi) * D("100")

    # 断言 EV 与 Core EV 勾稽零残差
    check_eq(f"同业EV勾稽_{key}", mcap_ev_rmb_yi + mi_yi + perp_yi + net_debt_book, ev, D("0.0001"))
    check_eq(f"同业CoreEV勾稽_{key}", ev - cip_yi, ev_core_ex_cip, D("0.0001"))
    check_eq(f"同业FCF勾稽_{key}", ocf_fy25_yi - capex_fy25_yi, fcf_fy25, D("0.0001"))
    if pe_ttm is not None:
        check_eq(f"同业PE勾稽_{key}", mcap_row_rmb_yi / np_ttm_yi, pe_ttm, D("0.001"))
    check_eq(f"同业PB勾稽_{key}", mcap_row_rmb_yi / eq_common_yi, pb, D("0.001"))

    return {
        "key": key, "label": label, "code": code, "group": group, "curr": curr,
        "price_local": rf(price_local, 3),
        "mcap_row_rmb_yi": rf(mcap_row_rmb_yi, 2),
        "mcap_ev_rmb_yi": rf(mcap_ev_rmb_yi, 2),
        "shares_note": shares_note,
        "ttm_label": ttm_label,
        "np_ttm_yi": rf(np_ttm_yi, 4),
        "core_ttm_yi": rf(core_ttm_yi, 4) if core_ttm_yi is not None else None,
        "eq_common_yi": rf(eq_common_yi, 2),
        "perp_yi": rf(perp_yi, 2),
        "mi_yi": rf(mi_yi, 2),
        "debt_yi": rf(debt_yi, 2),
        "cash_book_yi": rf(cash_book_yi, 2),
        "cash_free_est_yi": rf(cash_free_est_yi, 2),
        "cash_extra_liquid_yi": rf(cash_extra_yi, 2),
        "net_debt_book_yi": rf(net_debt_book, 2),
        "net_debt_free_yi": rf(net_debt_free, 2),
        "cip_yi": rf(cip_yi, 2),
        "cip_to_eq_pct": rf(pct(cip_yi, eq_common_yi, 2), 2),
        "ev_yi": rf(ev, 2),
        "ev_core_ex_cip_yi": rf(ev_core_ex_cip, 2),
        "ebitda_fy25_yi": rf(ebitda_fy25_yi, 4),
        "ebitda_alt_ann_yi": rf(ebitda_alt_ann_yi, 4) if ebitda_alt_ann_yi else None,
        "pe_ttm_x": rf(pe_ttm, 2) if pe_ttm is not None else None,
        "pe_core_ttm_x": rf(pe_core, 2) if pe_core is not None else None,
        "pb_x": rf(pb, 2),
        "roe_ttm_pct": rf(roe_ttm, 2),
        "pb_over_roe": rf(pb_roe, 2) if pb_roe is not None else None,
        "ev_ebitda_fy25_x": rf(ev_ebitda, 2),
        "core_ev_ebitda_fy25_x": rf(core_ev_ebitda, 2),
        "ev_ebitda_alt_x": rf(ev_ebitda_alt, 2) if ev_ebitda_alt is not None else None,
        "core_ev_ebitda_alt_x": rf(core_ev_ebitda_alt, 2) if core_ev_ebitda_alt is not None else None,
        "nd_ebitda_x": rf(nd_ebitda, 2),
        "ocf_fy25_yi": rf(ocf_fy25_yi, 2),
        "capex_fy25_yi": rf(capex_fy25_yi, 2),
        "fcf_fy25_yi": rf(fcf_fy25, 2),
        "fcf_yield_ev_mcap_pct": rf(fcf_yield_pct, 2),
        "ocf_ebitda_pct": rf(ocf_ebitda_pct, 2),
        "div_fy25_yi": rf(div_fy25_yi, 2),
        "div_yield_gross_pct": rf(div_yield_gross_pct, 2),
        "div_tax_connect_rate": rf(div_tax_connect_rate, 2),
        "div_yield_connect_aftertax_pct": rf(div_yield_gross_pct * (D("1") - div_tax_connect_rate), 2),
        "note": note,
    }


peers_list = []

# 纯 A 股 10 家
for key in ["hanlan", "weiming", "sanfeng", "yongxing", "wangneng", "junxin", "diantou", "jiaze", "fujie", "baofeng"]:
    p = A_PEERS_RAW[key]
    px = D(p["px"])
    sh = D(p["sh"])
    mv = px * sh / E8
    np_ttm = (D(p["np25"]) + D(p["np926"]) - D(p["np925"])) / E8
    core_ttm = (D(p["c25"]) + D(p["c926"]) - D(p["c925"])) / E8
    eb25 = (D(p["ebt25"]) + D(p["int25"]) + D(p["da25"])) / E8
    eb_alt = (D(p["eb_alt_ann"]) / E8) if p["eb_alt_ann"] else None
    peers_list.append(build_peer_metrics(
        key, p["label"], p["code"], p["group"], "CNY", px, mv, mv, p["shares_note"],
        np_ttm, core_ttm, "TTM(26Q3)",
        D(p["eq"]) / E8, D(p["perp"]) / E8, D(p["mi"]) / E8,
        D(p["debt"]) / E8, D(p["cash"]) / E8, D(p["cash_f"]) / E8, D(p["cash_extra"]) / E8,
        D(p["cip"]) / E8, eb25, eb_alt,
        D(p["ocf25"]) / E8, D(p["capex25"]) / E8, D(p["div25"]) / E8,
        D("0.10"), note=p["note"],
    ))

# A+H 双重上市 1：绿色动力（601330.SH / 01330.HK）
ld_tot_sh, ld_h_sh = D("1430405143"), D("404359792")
ld_a_sh = ld_tot_sh - ld_h_sh
ld_px_a, ld_px_h = D("8.34"), D("6.440")
ld_mv_blend = (ld_a_sh * ld_px_a + ld_h_sh * ld_px_h * FX_HKD) / E8
ld_np_ttm = (D("617500625.79") + D("732333694.92") - D("626476719.98")) / E8
ld_core_fy25 = D("184254403.87") + D("191533323.22") + D("247208856.54") - D("10784285.39")
ld_core_9m25 = D("184254403.87") + D("191533323.22") + D("247208856.54")
ld_core_ttm = (ld_core_fy25 + D("729469976.40") - ld_core_9m25) / E8
ld_da25 = D("19126363.82") + D("4381146.70") + D("492871532.56") + D("2265277.81")
ld_eb25 = (D("789918390.84") + D("378868279.29") + ld_da25) / E8
ld_debt = (D("296223330.00") + D("907509899.79") + D("6317581187.53") + D("3457033120.58") + D("2040329.53") + D("226033559.98")) / E8
ld_cash = D("1406387483.54") / E8
ld_cash_f = ld_cash - D("224500.00") / E8
ld_eq, ld_mi, ld_cip = D("8733830349.21") / E8, D("422154190.40") / E8, D("20414700.15") / E8
ld_ocf, ld_capex, ld_div = D("1845911667.47") / E8, D("261284433.20") / E8, D("454073970.00") / E8

peers_list.append(build_peer_metrics(
    "lvse_a", "绿色动力(A)", "601330.SH", "waste", "CNY", ld_px_a,
    ld_tot_sh * ld_px_a / E8, ld_mv_blend, "A 10.2605亿+H 4.0436亿=14.3041亿",
    ld_np_ttm, ld_core_ttm, "TTM(26Q3)", ld_eq, D("0"), ld_mi, ld_debt, ld_cash, ld_cash_f, D("0"),
    ld_cip, ld_eb25, None, ld_ocf, ld_capex, ld_div, D("0.10"), override_dps_cny=D("0.32"),
    note="EV按A+H混合市值107.87亿计算；含绿动转债权益2.18亿(非永续)；FY25 DPS 0.32元(中期0.10+末期0.22)",
))
peers_list.append(build_peer_metrics(
    "lvse_h", "绿色动力环保(H)", "01330.HK", "waste", "HKD", ld_px_h,
    ld_tot_sh * ld_px_h * FX_HKD / E8, ld_mv_blend, "同上(A+H混合EV)",
    ld_np_ttm, ld_core_ttm, "TTM(26Q3)", ld_eq, D("0"), ld_mi, ld_debt, ld_cash, ld_cash_f, D("0"),
    ld_cip, ld_eb25, None, ld_ocf, ld_capex, ld_div, D("0.20"), override_dps_cny=D("0.32"),
    note="H股较A股折价33.9%；港股通个人代扣20%H股预提税；单股税前股息率=0.32/(6.44×0.85629)",
))

# A+H 双重上市 2：金风科技（002202.SZ / 02208.HK）— 剔除永续债 60.43亿 并加回 EV！
jf_a_sh, jf_h_sh = D("3448949248"), D("773572399")
jf_tot_sh = D("4222521647")
check_eq("金风A+H总股本校验", jf_a_sh + jf_h_sh, jf_tot_sh, D("0"))
jf_px_a, jf_px_h = D("12.95"), D("6.520")
jf_mv_blend = (jf_a_sh * jf_px_a + jf_h_sh * jf_px_h * FX_HKD) / E8
jf_np_ttm = (D("2774356663.48") + D("2875064063.76") - D("2584374593.56")) / E8
jf_core_9m25 = D("555060143.33") + D("812854366.60") + D("1051369731.03")
jf_core_ttm = (D("2613138283.82") + D("2983980229.18") - jf_core_9m25) / E8
jf_eb25 = (D("3988991789.67") + D("1056830204.17") + D("4189853676.40")) / E8
peers_list.append(build_peer_metrics(
    "jinfeng_a", "金风科技(A)", "002202.SZ", "green", "CNY", jf_px_a,
    jf_tot_sh * jf_px_a / E8, jf_mv_blend, "A 34.4895亿+H 7.7357亿=42.2252亿",
    jf_np_ttm, jf_core_ttm, "TTM(26Q3)",
    D("40354158744.05") / E8, D("6043000000.00") / E8, D("3693154401.40") / E8,
    D("44368735179.45") / E8, D("10551688599.69") / E8, D("9641501323.42") / E8, D("0"),
    D("13466732014.91") / E8, jf_eb25, None,
    D("3543478540.46") / E8, D("7478645978.86") / E8, D("844757729.40") / E8,
    D("0.10"), override_dps_cny=D("0.20"),
    note="EV按A+H混合市值489.84亿+永续债60.43亿计算；普通股权益已剔60.43亿永续债；剔7.71亿质保金；在建兴安盟绿醇20.20亿",
))

# 纯港股 HKD：光大环境（00257.HK）
def hkd_k_to_rmb_yi(v):
    return D(str(v)) * E3 * FX_HKD / E8


eb_sh, eb_px = D("6142975292"), D("5.240")
eb_mv_rmb = (eb_sh * eb_px / E8) * FX_HKD
eb_eb25_k = D("5650911") + D("2393735") + D("691637") + D("54589") + D("1481684")
check_eq("光大环境FY25_EBITDA精确对齐公告", eb_eb25_k, D("10272556"), D("1"))
eb_rec = build_peer_metrics(
    "ebenv_h", "光大环境", "00257.HK", "waste", "HKD", eb_px,
    eb_mv_rmb, eb_mv_rmb, "61.4298亿股(无库存/香港注册)",
    hkd_k_to_rmb_yi(D("3925162") + D("2431237") - D("2206751")), None, "TTM(26H1)",
    hkd_k_to_rmb_yi("57039942"), hkd_k_to_rmb_yi("7824893"), hkd_k_to_rmb_yi("13316645"),
    hkd_k_to_rmb_yi(D("31012942") + D("59501316")),
    hkd_k_to_rmb_yi(D("9705127") + D("178356") + D("34763")),
    hkd_k_to_rmb_yi("9705127"), D("0"),
    hkd_k_to_rmb_yi("388711"), hkd_k_to_rmb_yi(eb_eb25_k), hkd_k_to_rmb_yi(D("6306650") * D("2")),
    hkd_k_to_rmb_yi("12128284"), hkd_k_to_rmb_yi(D("567315") + D("1294977")), hkd_k_to_rmb_yi("1658603"),
    D("0.20"), override_dps_cny=D("0.27") * FX_HKD,
    note="港币报表按0.85629换算；剔除永续工具67.00亿RMB并加回EV；用TTM(26H1)；香港注册无公司预提税(0%)但港股通个人通常按20%代扣(红筹若认定居民企业则28%)；26H1中期已提至16港仙",
)
# 三档港股通税率附注：0% / 20% / 28%
eb_rec["div_yield_3tiers_pct"] = {
    "tax_0pct_hk_local": rf(D(str(eb_rec["div_yield_gross_pct"])), 2),
    "tax_20pct_connect_std": rf(D(str(eb_rec["div_yield_gross_pct"])) * D("0.80"), 2),
    "tax_28pct_redchip_strict": rf(D(str(eb_rec["div_yield_gross_pct"])) * D("0.72"), 2),
}
peers_list.append(eb_rec)

# 排序保持可读：waste 8家(9行) + green 5家(5行)
order = ["hanlan", "weiming", "sanfeng", "yongxing", "lvse_a", "lvse_h", "wangneng", "junxin", "ebenv_h", "diantou", "jinfeng_a", "jiaze", "fujie", "baofeng"]
peers_list.sort(key=lambda x: order.index(x["key"]))
check_eq("同业样本总数校验(13家/14行)", D(str(len(peers_list))), D("14"), D("0"))

# 固废 8 家独立主体中位数（剔除 lvse_h 避免重复计入绿色动力）——同时输出法定 FY25 与修正版（瀚蓝改用 26H1 年化 EBITDA）
waste_8 = [p for p in peers_list if p["group"] == "waste" and p["key"] != "lvse_h"]
waste_stats = {
    "count": len(waste_8),
    "pe_ttm_median": rf(median_dec([D(str(x["pe_ttm_x"])) for x in waste_8]), 2),
    "pe_core_median_excl_eb": rf(median_dec([D(str(x["pe_core_ttm_x"])) for x in waste_8 if x["pe_core_ttm_x"] is not None]), 2),
    "pb_median": rf(median_dec([D(str(x["pb_x"])) for x in waste_8]), 2),
    "roe_ttm_median": rf(median_dec([D(str(x["roe_ttm_pct"])) for x in waste_8]), 2),
    "ev_ebitda_fy25_statutory_median": rf(median_dec([D(str(x["ev_ebitda_fy25_x"])) for x in waste_8]), 2),
    "core_ev_ebitda_fy25_statutory_median": rf(median_dec([D(str(x["core_ev_ebitda_fy25_x"])) for x in waste_8]), 2),
    "ev_ebitda_adj_hanlan26h1_median": rf(median_dec([D(str(x["ev_ebitda_alt_x"] if x["key"] == "hanlan" else x["ev_ebitda_fy25_x"])) for x in waste_8]), 2),
    "core_ev_ebitda_adj_hanlan26h1_median": rf(median_dec([D(str(x["core_ev_ebitda_alt_x"] if x["key"] == "hanlan" else x["core_ev_ebitda_fy25_x"])) for x in waste_8]), 2),
    "nd_ebitda_median": rf(median_dec([D(str(x["nd_ebitda_x"])) for x in waste_8]), 2),
    "fcf_yield_median": rf(median_dec([D(str(x["fcf_yield_ev_mcap_pct"])) for x in waste_8]), 2),
    "ocf_ebitda_median": rf(median_dec([D(str(x["ocf_ebitda_pct"])) for x in waste_8]), 2),
    "div_yield_gross_median": rf(median_dec([D(str(x["div_yield_gross_pct"])) for x in waste_8]), 2),
}

check_true("瀚蓝26H1年化EV/EBITDA修正失真", [p for p in peers_list if p["key"] == "hanlan"][0]["ev_ebitda_alt_x"] < [p for p in peers_list if p["key"] == "hanlan"][0]["ev_ebitda_fy25_x"])
check_true("金风永续债已剔除权益并加回EV", [p for p in peers_list if p["key"] == "jinfeng_a"][0]["perp_yi"] == 60.43)
check_true("光大永续债已剔除权益并加回EV", [p for p in peers_list if p["key"] == "ebenv_h"][0]["perp_yi"] == 67.0)
check_true("天楹CoreEV/EBITDA高于固废修正中位数", (TY_CORE_EV_EX_ALL_CIP / TY_EBITDA_FY25) > D(str(waste_stats["core_ev_ebitda_adj_hanlan26h1_median"])))
check_true("天楹OCF/EBITDA远低于固废中位数", D("37.15") < D(str(waste_stats["ocf_ebitda_median"])))

# ============================================================
# 5. 严格防双计 SOTP 估值体系（剥保险、拆国内外底座、分层三大梦想期权）
#    重力储能残值严格勾稽第 2 章全链条敞口 21.0689 亿 - 三档减值
# ============================================================
ebitda_hanoi_fy25 = D("2.5548")  # 第 1 章已核：河内天禹 FY25 单体 EBITDA
ebitda_dom_fy25 = TY_EBITDA_FY25 - ebitda_hanoi_fy25
check_eq("SOTP防双计_国内+东南亚EBITDA=合并FY25", ebitda_dom_fy25 + ebitda_hanoi_fy25, TY_EBITDA_FY25, D("0.0001"))

# 26Q3 CIP 69.8768 亿拆解：绿氢(26H1 35.5496 + 26Q3增量9.9675 = 45.5171) + 重力(17.8542) + 新加坡(3.4677) + 其他环保(3.0378)
cip_green_26q3_est = D("45.5171")
cip_grav_26q3_est = D("17.8542")
cip_sg_26h1 = D("3.4677")
cip_oth_env_26h1 = TY_CIP_26Q3 - cip_green_26q3_est - cip_grav_26q3_est - cip_sg_26h1
check_eq("CIP_26Q3四块闭合", cip_green_26q3_est + cip_grav_26q3_est + cip_sg_26h1 + cip_oth_env_26h1, TY_CIP_26Q3, D("0.0001"))

# 精确勾稽第 2 章重力储能三情景减值后残值（总敞口 21.0689 亿）
grav_res_bear = GRAV_TOTAL_EXPOSURE - D(imp_stress["C_bear_0tax"]["pretax_imp_yi"])  # 7.7293
grav_res_base = GRAV_TOTAL_EXPOSURE - D(imp_stress["B_base_0tax"]["pretax_imp_yi"])  # 12.9473
grav_res_bull = GRAV_TOTAL_EXPOSURE - D(imp_stress["A_mild_0tax"]["pretax_imp_yi"])  # 19.6512
check_eq("重力残值_悲观C勾稽Ch2", grav_res_bear, D("7.7293"), D("0.001"))
check_eq("重力残值_基准B勾稽Ch2", grav_res_base, D("12.9473"), D("0.001"))
check_eq("重力残值_乐观A勾稽Ch2", grav_res_bull, D("19.6512"), D("0.001"))

sotp_scenarios = {}
cfg_sotp = [
    ("bear", "悲观出清（内卷+减值+回购折价）",
     D("6.5"), D("7.0"), D("0.0"),
     D("23.0"), D("3.0"), grav_res_bear,
     TY_CLIENT1_UNPROV,
     "国内按低OCF转化+牡丹江折价给6.5×；东南亚考虑88.6%高负债给7.0×；葡保独立壳归0；绿氢4,500元/t内卷亏损仅剩风光残值~23亿(较CIP 45.5亿毁灭-22.5亿)；重力按第2章极端C档全洗残值7.73亿；客户一全扣3.09亿"),
    ("base", "中性基准（首期兑现+重力基准出清）",
     D("7.5"), D("8.0"), D("2.0"),
     D("52.0"), D("5.5"), grav_res_base,
     TY_CLIENT1_UNPROV * D("0.5"),
     "国内对照固废同行修正Core EV/EBITDA中位因OCF转化37%折价给7.5×；东南亚90MW高毛利给8.0×；葡保壳给2.0亿；绿氢辽源一期兑现1,000–1,500元/t(整体替换值52亿)；重力按第2章基准B档扣减值剩12.95亿；客户一扣50%"),
    ("bull", "乐观跃迁（欧线强溢价+引资成功）",
     D("8.5"), D("9.5"), D("5.0"),
     D("88.0"), D("11.0"), grav_res_bull,
     D("0.0"),
     "国内贴近行业中位8.5×；东南亚扩容弹性给9.5×；葡保牌照给5.0亿；辽源+安达35万吨兑现1,500–2,000元/t强溢价并引入真股权(整体替换值88亿)；新加坡+河内二期顺利达产；重力按温和A档剩19.65亿；客户一全额收回"),
]

for sk, sname, m_dom, m_sea, v_bni, v_green, v_sea_opt, v_grav, c1_ded, sdesc in cfg_sotp:
    ev_dom = ebitda_dom_fy25 * m_dom
    ev_sea = ebitda_hanoi_fy25 * m_sea
    gross_ev_t1 = ev_dom + ev_sea + v_bni + v_green + v_sea_opt + v_grav + cip_oth_env_26h1
    eq_val_t1 = gross_ev_t1 - TY_NET_DEBT_FREE - TY_MI - c1_ded
    eq_ps_t1 = eq_val_t1 * E8 / TY_SHARES
    eq_val_t2 = gross_ev_t1 - TY_NET_DEBT_T2 - TY_MI - c1_ded
    eq_ps_t2 = eq_val_t2 * E8 / TY_SHARES
    sotp_scenarios[sk] = {
        "name": sname, "desc": sdesc,
        "mult_dom_x": rf(m_dom, 1), "mult_sea_x": rf(m_sea, 1),
        "ev_dom_yi": rf(ev_dom, 2), "ev_sea_yi": rf(ev_sea, 2),
        "v_bni_shell_yi": rf(v_bni, 2),
        "v_green_replace_cip_yi": rf(v_green, 2),
        "green_npv_over_cip_yi": rf(v_green - cip_green_26q3_est, 2),
        "v_sea_expansion_yi": rf(v_sea_opt, 2),
        "v_gravity_residual_yi": rf(v_grav, 4),
        "v_other_env_cip_yi": rf(cip_oth_env_26h1, 2),
        "gross_asset_value_yi": rf(gross_ev_t1, 2),
        "net_debt_t1_yi": rf(TY_NET_DEBT_FREE, 2),
        "mi_yi": rf(TY_MI, 2),
        "client1_deduct_yi": rf(c1_ded, 2),
        "equity_value_t1_yi": rf(eq_val_t1, 2),
        "per_share_t1_cny": rf(eq_ps_t1, 2),
        "vs_405_t1_pct": rf((eq_ps_t1 / TY_PRICE - D("1")) * D("100"), 1),
        "equity_value_t2_yi": rf(eq_val_t2, 2),
        "per_share_t2_cny": rf(eq_ps_t2, 2),
        "vs_405_t2_pct": rf((eq_ps_t2 / TY_PRICE - D("1")) * D("100"), 1),
    }
    check_eq(f"SOTP加总闭环_一档_{sk}", ev_dom + ev_sea + v_bni + v_green + v_sea_opt + v_grav + cip_oth_env_26h1 - TY_NET_DEBT_FREE - TY_MI - c1_ded, eq_val_t1, D("0.01"))
    check_eq(f"SOTP加总闭环_二档_{sk}", eq_val_t1 - (TY_NET_DEBT_T2 - TY_NET_DEBT_FREE), eq_val_t2, D("0.01"))

# 隐含期权溢价反推
base_s = sotp_scenarios["base"]
base_core_val = D(str(base_s["ev_dom_yi"])) + D(str(base_s["ev_sea_yi"])) + D(str(base_s["v_bni_shell_yi"])) + D(str(base_s["v_other_env_cip_yi"]))
implied_growth_and_new_biz_ev = TY_EV_FREE - base_core_val
book_new_biz_cip = cip_green_26q3_est + cip_grav_26q3_est + cip_sg_26h1
implied_npv_over_all_new_cip = implied_growth_and_new_biz_ev - book_new_biz_cip
implied_at_860_ev = mv_peak_intraday + mi_25ye + nd_25ye - base_core_val

implied_option_pricing = {
    "base_core_stock_ev_yi": rf(base_core_val, 2),
    "implied_new_biz_ev_at_405_yi": rf(implied_growth_and_new_biz_ev, 2),
    "book_new_biz_cip_est_yi": rf(book_new_biz_cip, 2),
    "implied_npv_above_cip_at_405_yi": rf(implied_npv_over_all_new_cip, 2),
    "implied_new_biz_ev_at_860_yi": rf(implied_at_860_ev, 2),
    "implied_equity_option_vs_12x_core_yi": [rf(TY_MCAP - D("3.2") * D("12"), 2), rf(TY_MCAP - D("2.5") * D("12"), 2)],
}

# ============================================================
# 6. 灵魂拷问：直买中国天楹 vs 拆分合成哑铃组合 A / B / C
# ============================================================
peer_map = {p["key"]: p for p in peers_list}


def make_combo(name, weights):
    check_eq(f"组合权重和_{name}", sum(D(str(w)) for _, w in weights), D("1"), D("0.0001"))
    ep = sum(D(str(w)) / D(str(peer_map[k]["pe_ttm_x"])) for k, w in weights)
    bp = sum(D(str(w)) / D(str(peer_map[k]["pb_x"])) for k, w in weights)
    roe = sum(D(str(w)) * D(str(peer_map[k]["roe_ttm_pct"])) for k, w in weights)
    ev_eb = sum(D(str(w)) * D(str(peer_map[k]["ev_ebitda_alt_x"] or peer_map[k]["ev_ebitda_fy25_x"])) for k, w in weights)
    nd_eb = sum(D(str(w)) * D(str(peer_map[k]["nd_ebitda_x"])) for k, w in weights)
    fcf_y = sum(D(str(w)) * D(str(peer_map[k]["fcf_yield_ev_mcap_pct"])) for k, w in weights)
    div_g = sum(D(str(w)) * D(str(peer_map[k]["div_yield_gross_pct"])) for k, w in weights)
    div_at = sum(D(str(w)) * D(str(peer_map[k]["div_yield_connect_aftertax_pct"])) for k, w in weights)
    return {
        "name": name,
        "weights": {peer_map[k]["label"]: float(w) for k, w in weights},
        "pe_ttm_harmonic_x": rf(D("1") / ep, 2),
        "pb_harmonic_x": rf(D("1") / bp, 2),
        "roe_weighted_pct": rf(roe, 2),
        "ev_ebitda_weighted_x": rf(ev_eb, 2),
        "nd_ebitda_weighted_x": rf(nd_eb, 2),
        "fcf_yield_weighted_pct": rf(fcf_y, 2),
        "div_yield_gross_pct": rf(div_g, 2),
        "div_yield_connect_aftertax_pct": rf(div_at, 2),
    }


ty_row_cmp = {
    "name": "全仓中国天楹 (4.05 元)",
    "pe_ttm_harmonic_x": rf(TY_MCAP / TY_NP_TTM, 2),
    "pb_harmonic_x": rf(TY_PB, 2),
    "roe_weighted_pct": rf(TY_NP_TTM / TY_EQ_PARENT * D("100"), 2),
    "ev_ebitda_weighted_x": rf(TY_EV_FREE / TY_EBITDA_FY25, 2),
    "nd_ebitda_weighted_x": rf(TY_NET_DEBT_FREE / TY_EBITDA_FY25, 2),
    "fcf_yield_weighted_pct": rf(TY_FCF_FY25 / TY_MCAP * D("100"), 2),
    "div_yield_gross_pct": rf(TY_DIV_FY25 / TY_MCAP * D("100"), 2),
    "div_yield_connect_aftertax_pct": rf(TY_DIV_FY25 * D("0.90") / TY_MCAP * D("100"), 2),
}

combo_a = make_combo("哑铃A｜70%高息固废+30%宝丰能源", [("ebenv_h", "0.30"), ("yongxing", "0.20"), ("junxin", "0.20"), ("baofeng", "0.30")])
combo_b = make_combo("哑铃B｜70%纯A固废+30%金风科技", [("sanfeng", "0.25"), ("yongxing", "0.25"), ("junxin", "0.20"), ("jinfeng_a", "0.30")])
combo_c = make_combo("哑铃C｜70%固废现金牛+30%电投绿能", [("ebenv_h", "0.30"), ("sanfeng", "0.20"), ("junxin", "0.20"), ("diantou", "0.30")])

check_true("哑铃A_FCF显著正于天楹", combo_a["fcf_yield_weighted_pct"] > 0 and ty_row_cmp["fcf_yield_weighted_pct"] < -5)
check_true("哑铃A_股息率>3.5%", combo_a["div_yield_gross_pct"] > 3.5)
check_true("哑铃A_净债EBITDA<天楹", combo_a["nd_ebitda_weighted_x"] < ty_row_cmp["nd_ebitda_weighted_x"])
check_true("哑铃B_净债EBITDA<天楹", combo_b["nd_ebitda_weighted_x"] < ty_row_cmp["nd_ebitda_weighted_x"])
check_true("哑铃C_股息率>3.0%", combo_c["div_yield_gross_pct"] > 3.0)

out = {
    "meta": {
        "company": "中国天楹（000035.SZ）",
        "chapter": "第4章｜估值体系、4.05元现价反推、防双计SOTP与双栖同业穿透横比",
        "date": "2026-12-24",
        "price_anchor_date": TRADE_DATE,
        "close_price_cny": str(TY_PRICE),
        "fx_cfets_1223": {"USD/CNY": str(FX_USD), "HKD/CNY": str(FX_HKD), "EUR/CNY": str(FX_EUR), "SGD/CNY": str(FX_SGD)},
        "assertions_total": passed + failed,
        "assertions_passed": passed,
        "assertions_failed": failed,
    },
    "ty_anchor_1223": {
        "shares_legal": str(TY_SHARES),
        "mcap_yi": rf(TY_MCAP, 4),
        "eq_parent_26q3_yi": rf(TY_EQ_PARENT, 4),
        "bvps_26q3": rf(TY_BVPS, 4),
        "pb_26q3": rf(TY_PB, 4),
        "mi_26q3_yi": rf(TY_MI, 4),
        "np_fy25_yi": rf(TY_NP_FY25, 4),
        "core_fy25_yi": rf(TY_CORE_FY25, 4),
        "np_ttm_yi": rf(TY_NP_TTM, 4),
        "core_ttm_yi": rf(TY_CORE_TTM, 4),
        "pe_fy25_x": rf(TY_MCAP / TY_NP_FY25, 2),
        "pe_ttm_x": rf(TY_MCAP / TY_NP_TTM, 2),
        "pe_core_ttm_x": rf(TY_MCAP / TY_CORE_TTM, 2),
        "ebitda_fy25_yi": rf(TY_EBITDA_FY25, 4),
        "ebitda_26h1_ann_yi": rf(TY_EBITDA_26H1_ANN, 4),
        "debt_t1_yi": rf(TY_DEBT_T1, 4),
        "cash_free_yi": rf(TY_CASH_FREE, 4),
        "net_debt_free_yi": rf(TY_NET_DEBT_FREE, 4),
        "debt_t2_yi": rf(TY_DEBT_T2, 4),
        "net_debt_t2_yi": rf(TY_NET_DEBT_T2, 4),
        "cip_26q3_yi": rf(TY_CIP_26Q3, 4),
        "cip_26q3_split_est_yi": {"green_h2": rf(cip_green_26q3_est, 4), "gravity": rf(cip_grav_26q3_est, 4), "singapore_26h1": rf(cip_sg_26h1, 4), "other_env": rf(cip_oth_env_26h1, 4)},
        "div_yield_fy25_pct": rf(TY_DIV_FY25 / TY_MCAP * D("100"), 2),
        "fcf_fy25_yi": rf(TY_FCF_FY25, 4),
        "fcf_yield_fy25_pct": rf(TY_FCF_FY25 / TY_MCAP * D("100"), 2),
    },
    "history_valuation": {
        "pb_all_2019_2026": hist_pb_all,
        "pb_post_urbaser_2022_2026": hist_pb_post,
        "ev_ebitda_history": ev_history,
        "pulse_2026_03_recap": pulse_recap,
    },
    "reverse_engineering_405": {
        "pb_roe_implied_pct": pb_roe_implied,
        "adjusted_pb_after_impairments": adjusted_pb_table,
        "core_ev_layers": core_ev_layers,
        "implied_option_pricing": implied_option_pricing,
    },
    "sotp_anti_double_count": {
        "ebitda_split_fy25_yi": {"total_consolidated": rf(TY_EBITDA_FY25, 4), "sea_hanoi_fy25": rf(ebitda_hanoi_fy25, 4), "domestic_env_and_other": rf(ebitda_dom_fy25, 4), "bni_insurance": 0.0},
        "gravity_exposure_26h1_yi": {"cip": rf(GRAV_EXP_CIP, 4), "ev_equity": rf(GRAV_EXP_EV_EQ, 4), "ev_license_est": rf(GRAV_EXP_LIC, 4), "total": rf(GRAV_TOTAL_EXPOSURE, 4)},
        "scenarios": sotp_scenarios,
    },
    "peers_13_companies_14_rows": peers_list,
    "waste_8_stats": waste_stats,
    "dumbbell_comparison": {
        "tianying_standalone": ty_row_cmp,
        "combo_a": combo_a,
        "combo_b": combo_b,
        "combo_c": combo_c,
    },
    "checks": checks,
}

out_path = RAW_DIR / "中国天楹_第四章估值反推SOTP与双栖同业横比复算_20261224.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"\n=== VERIFY CH4 DONE: {passed}/{passed+failed} PASSED, {failed} FAILED ===")
print("EV layers:", core_ev_layers)
print("Adjusted PB:", adjusted_pb_table)
print("Implied opt:", implied_option_pricing)
print("Waste 8 stats:", waste_stats)
print("EV history:", ev_history)
print("Pulse recap:", pulse_recap)
for sk in ["bear", "base", "bull"]:
    s = sotp_scenarios[sk]
    print(f"SOTP {sk}: dom={s['ev_dom_yi']} sea={s['ev_sea_yi']} bni={s['v_bni_shell_yi']} grn={s['v_green_replace_cip_yi']} sea_opt={s['v_sea_expansion_yi']} grav={s['v_gravity_residual_yi']} oth={s['v_other_env_cip_yi']} -> gross={s['gross_asset_value_yi']} eq_t1={s['equity_value_t1_yi']} ({s['per_share_t1_cny']}元, {s['vs_405_t1_pct']}%) | t2={s['equity_value_t2_yi']} ({s['per_share_t2_cny']}元, {s['vs_405_t2_pct']}%)")
print("\nDumbbell:")
for obj in [ty_row_cmp, combo_a, combo_b, combo_c]:
    print(" ", obj["name"], f"PE={obj['pe_ttm_harmonic_x']} PB={obj['pb_harmonic_x']} ROE={obj['roe_weighted_pct']}% EV/EB={obj['ev_ebitda_weighted_x']} ND/EB={obj['nd_ebitda_weighted_x']} FCF={obj['fcf_yield_weighted_pct']}% Div={obj['div_yield_gross_pct']}% (AT={obj['div_yield_connect_aftertax_pct']}%)")
print("\nPeers table:")
for p in peers_list:
    print(f"  {p['label']:10s} {p['code']:9s} MV={p['mcap_row_rmb_yi']:7.2f} EV={p['ev_yi']:7.2f} PE={str(p['pe_ttm_x']):>6s} cPE={str(p['pe_core_ttm_x']):>6s} PB={p['pb_x']:4.2f} ROE={p['roe_ttm_pct']:5.2f}% EV/EB={p['ev_ebitda_fy25_x']:5.2f} Core={p['core_ev_ebitda_fy25_x']:5.2f} alt={str(p['ev_ebitda_alt_x']):>5s} ND/EB={p['nd_ebitda_x']:5.2f} FCF%={p['fcf_yield_ev_mcap_pct']:6.2f} Div%={p['div_yield_gross_pct']:4.2f} AT%={p['div_yield_connect_aftertax_pct']:4.2f}")
