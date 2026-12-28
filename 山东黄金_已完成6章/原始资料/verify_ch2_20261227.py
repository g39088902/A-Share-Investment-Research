#!/usr/bin/env python3
"""
山东黄金（600547.SH / 01787.HK）第二章深度研究全口径 28 位 Decimal 复算校验脚本
主题：成本曲线、金价传导机制与全球/本土同业横比
冻结截面：2026-12-24（A股 24.470 元 / H股 16.620 港元 / CFETS USD=6.7040, HKD=0.85545）
所有数据取自公司及同业官方财报/公告原件，并与立项及第一章 JSON 台账零漂移校验。
"""

from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")
OZ_PER_TONNE = D("32150.7466")
G_PER_OZ = D("31.1034768")

BASE_DIR = Path(__file__).resolve().parent
SETUP_JSON = BASE_DIR / "山东黄金_立项复算_20261227.json"
CH1_JSON = BASE_DIR / "山东黄金_第一章产能底座西岭整合与26Q3坍塌复算_20261227.json"
OUT_JSON = BASE_DIR / "山东黄金_第二章成本曲线金价传导与同业横比复算_20261227.json"

passed = 0
failed = 0
checks_log: list[dict[str, str]] = []


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.02")) -> None:
    global passed, failed
    diff = abs(actual - expected)
    ok = diff <= tol
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff}")
    checks_log.append(
        {
            "name": name,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
            "status": "PASS" if ok else "FAIL",
        }
    )


def r(val: Decimal, places: int = 2) -> float:
    fmt = "1" if places == 0 else "0." + "0" * places
    return float(val.quantize(D(fmt), rounding=ROUND_HALF_UP))


def q(val: Decimal, places: int = 2) -> str:
    fmt = "1" if places == 0 else "0." + "0" * places
    return str(val.quantize(D(fmt), rounding=ROUND_HALF_UP))


def main() -> None:
    setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
    ch1 = json.loads(CH1_JSON.read_text(encoding="utf-8"))

    # =========================================================================
    # Module 0: 立项 & 第一章台账零漂移校验
    # =========================================================================
    fx_hkd = D(setup["meta"]["fx_cfets_20261224"]["HKD/CNY"])
    fx_usd = D(setup["meta"]["fx_cfets_20261224"]["USD/CNY"])
    check("M0_立项汇率HKD/CNY", fx_hkd, D("0.85545"), D("0.00001"))
    check("M0_立项汇率USD/CNY", fx_usd, D("6.7040"), D("0.0001"))

    shares_sd = D(str(setup["market_and_shares"]["shares_total"]))
    px_sd_a = D(setup["market_and_shares"]["a_close_24"])
    px_sd_h_hkd = D(setup["market_and_shares"]["h_close_24_hkd"])
    px_sd_h_cny = px_sd_h_hkd * fx_hkd
    mv_sd_a_yi = shares_sd * px_sd_a / YI
    mv_sd_h_yi = shares_sd * px_sd_h_cny / YI
    mv_sd_hyb_yi = D(setup["market_and_shares"]["mv_hybrid_yi"])

    check("M0_全A市值(亿)", mv_sd_a_yi, D(setup["market_and_shares"]["mv_all_a_yi"]), D("0.01"))
    check("M0_全H市值(亿)", mv_sd_h_yi, D(setup["market_and_shares"]["mv_all_h_cny_yi"]), D("0.01"))
    check("M0_26Q3普通股权益(亿)", D(setup["balance_sheet_yi"]["26Q3"]["eq_ord"]), D("320.53"), D("0.01"))
    check("M0_26Q3含永续净债(亿)", D(setup["balance_sheet_yi"]["26Q3"]["net_debt_inc_perp"]), D("691.34"), D("0.01"))
    check("M0_TTM普通股归母净利(亿)", D(setup["pnl_yi"]["TTM_26Q3"]["np_ord"]), D("34.65"), D("0.01"))
    check("M0_TTM_EBITDA估(亿)", D(setup["cash_flow_yi"]["ebitda_ttm_est_yi"]), D("205.49"), D("0.01"))
    check("M0_TTM_TrueFCFE(亿)", D(setup["cash_flow_yi"]["true_fcfe_ttm_yi"]), D("-15.57"), D("0.01"))
    check("M0_Ch1_FY25自产金单位成本", D(ch1["unit_gold_cny_g"]["FY25"]["cost"]), D("392.23"), D("0.01"))
    check("M0_Ch1_26H1自产金单位成本", D(ch1["unit_gold_cny_g"]["26H1"]["cost"]), D("449.85"), D("0.01"))

    # =========================================================================
    # Module 1: 自产金成本曲线（FY23-26H1）、五要素剥壳与“剔除山金国际”拆解
    # =========================================================================
    # FY24/FY25/25H1/26H1 为财报原件元级；FY23 按 24AR p.18 同比增幅(+40.08% / +45.17% / +14.18%)精确反推
    rev_24 = D("25025859629.66")
    cost_24 = D("13251305685.41")
    sales_24_kg = D("45240.75")
    prod_24_kg = D("46171.94")

    rev_23 = rev_24 / D("1.4008")
    cost_23 = cost_24 / D("1.4517")
    sales_23_kg = sales_24_kg / D("1.1418")
    prod_23_kg = D("41780.00")  # 23AR摘要 p.4: 41.78吨

    self_gold_series = {
        "FY23": {"rev": rev_23, "cost": cost_23, "sales_kg": sales_23_kg, "prod_kg": prod_23_kg, "source": "24AR p.18同比反推 & 23AR摘要 p.4"},
        "FY24": {"rev": rev_24, "cost": cost_24, "sales_kg": sales_24_kg, "prod_kg": prod_24_kg, "source": "24AR p.18 / 25AR p.267"},
        "25H1": {"rev": D("17006208188.51"), "cost": D("8137269698.01"), "sales_kg": D("23600.00"), "prod_kg": D("24710.00"), "source": "25H1 p.10/159/200"},
        "FY25": {"rev": D("38395834507.41"), "cost": D("18978317766.15"), "sales_kg": D("48385.99"), "prod_kg": D("48891.81"), "source": "25AR p.18/267"},
        "26H1": {"rev": D("20558335077.59"), "cost": D("8979099580.69"), "sales_kg": D("19960.00"), "prod_kg": D("19100.00"), "source": "26H1 p.12/170"},
    }

    unit_curve = {}
    for p, d in self_gold_series.items():
        grams = d["sales_kg"] * D("1000")
        asp = d["rev"] / grams
        uc = d["cost"] / grams
        ugp = asp - uc
        gm = (d["rev"] - d["cost"]) / d["rev"] * D("100")
        unit_curve[p] = {
            "rev_yi": r(d["rev"] / YI, 2),
            "cost_yi": r(d["cost"] / YI, 2),
            "prod_t": r(d["prod_kg"] / D("1000"), 2),
            "sales_t": r(d["sales_kg"] / D("1000"), 2),
            "asp_cny_g": r(asp, 2),
            "unit_cost_cny_g": r(uc, 2),
            "unit_gp_cny_g": r(ugp, 2),
            "gm_pct": r(gm, 2),
            "source": d["source"],
        }

    check("M1_FY23_GM匹配24AR倒推(48.91%)", D(str(unit_curve["FY23"]["gm_pct"])), D("47.05") + D("1.86"), D("0.05"))
    check("M1_FY24单位成本", D(str(unit_curve["FY24"]["unit_cost_cny_g"])), D("292.91"), D("0.01"))
    check("M1_25H1单位成本", D(str(unit_curve["25H1"]["unit_cost_cny_g"])), D("344.80"), D("0.01"))
    check("M1_FY25单位成本", D(str(unit_curve["FY25"]["unit_cost_cny_g"])), D("392.23"), D("0.01"))
    check("M1_26H1单位成本", D(str(unit_curve["26H1"]["unit_cost_cny_g"])), D("449.85"), D("0.01"))

    cost_chg_23_26h1 = (D(str(unit_curve["26H1"]["unit_cost_cny_g"])) / D(str(unit_curve["FY23"]["unit_cost_cny_g"])) - D("1")) * D("100")
    cost_chg_24_26h1 = (D(str(unit_curve["26H1"]["unit_cost_cny_g"])) / D(str(unit_curve["FY24"]["unit_cost_cny_g"])) - D("1")) * D("100")
    cost_yoy_26h1 = (D(str(unit_curve["26H1"]["unit_cost_cny_g"])) / D(str(unit_curve["25H1"]["unit_cost_cny_g"])) - D("1")) * D("100")
    check("M1_单位成本26H1较FY23涨幅(%)", cost_chg_23_26h1, D("95.26"), D("0.15"))
    check("M1_单位成本26H1较FY24涨幅(%)", cost_chg_24_26h1, D("53.58"), D("0.05"))
    check("M1_单位成本26H1同比涨幅(%)", cost_yoy_26h1, D("30.47"), D("0.05"))

    # 26Q3 单季产销量（26Q3 p.6）
    prod_9m26_kg = D("26214.73")
    sales_9m26_kg = D("28609.65")
    prod_26q3_kg = prod_9m26_kg - D("19100.00")
    sales_26q3_kg = sales_9m26_kg - D("19960.00")

    # 黄金行业五要素成本拆解（24AR p.19 / 25AR p.18，单位：万元）并剥离外购金与小金条
    gold_ind_cost_wan = {
        "FY23": {
            "raw": D("3951447.72"),
            "power": D("79606.84"),
            "labor": D("141799.77"),
            "outsourcing": D("158859.30"),
            "moh": D("389493.62"),
            "total": D("4721207.26"),
        },
        "FY24": {
            "raw": D("4850805.11"),
            "power": D("87452.22"),
            "labor": D("172642.96"),
            "outsourcing": D("272314.63"),
            "moh": D("613508.84"),
            "total": D("5996723.76"),
            "ext_gold_cost": D("3638171.372339"),
            "gold_bar_cost": D("1015373.290359"),
        },
        "FY25": {
            "raw": D("5669869.64"),
            "power": D("97262.42"),
            "labor": D("208468.71"),
            "outsourcing": D("525705.58"),
            "moh": D("780976.46"),
            "total": D("7282282.80"),
            "ext_gold_cost": D("4284620.072825"),
            "gold_bar_cost": D("1013968.599635"),
        },
    }
    stripped_mining_cost = {}
    for yr in ("FY24", "FY25"):
        gi = gold_ind_cost_wan[yr]
        pure_raw = gi["raw"] - gi["ext_gold_cost"] - gi["gold_bar_cost"]
        pure_total = gi["total"] - gi["ext_gold_cost"] - gi["gold_bar_cost"]
        byprod_cost = (D("540289297.16") + D("38576580.82") + D("12937193.26") + D("86076163.11") + D("151992701.22")) / WAN if yr == "FY24" else (D("541675088.16") + D("53099135.79") + D("21900122.55") + D("82866732.49") + D("159082380.58")) / WAN
        stripped_mining_cost[yr] = {
            "reported_gold_ind_yi": r(gi["total"] / WAN, 2),
            "ext_gold_plus_bar_yi": r((gi["ext_gold_cost"] + gi["gold_bar_cost"]) / WAN, 2),
            "stripped_mining_plus_byprod_yi": r(pure_total / WAN, 2),
            "implied_byprod_cost_yi": r(byprod_cost / WAN, 2),
            "reconciled_self_gold_cost_yi": r((pure_total - byprod_cost) / WAN, 2),
            "pure_raw_and_consumables_yi": r(pure_raw / WAN, 2),
            "power_yi": r(gi["power"] / WAN, 2),
            "labor_yi": r(gi["labor"] / WAN, 2),
            "outsourcing_yi": r(gi["outsourcing"] / WAN, 2),
            "moh_yi": r(gi["moh"] / WAN, 2),
        }
    check(
        "M1_FY25剥壳后矿产总成本勾稽自产金+伴生矿",
        D(str(stripped_mining_cost["FY25"]["reconciled_self_gold_cost_yi"])),
        D(str(unit_curve["FY25"]["cost_yi"])),
        D("0.05"),
    )
    out_2y_growth = (gold_ind_cost_wan["FY25"]["outsourcing"] / gold_ind_cost_wan["FY23"]["outsourcing"] - D("1")) * D("100")
    out_1y_growth = (gold_ind_cost_wan["FY25"]["outsourcing"] / gold_ind_cost_wan["FY24"]["outsourcing"] - D("1")) * D("100")
    check("M1_外包费用FY25同比增速(%)", out_1y_growth, D("93.05"), D("0.02"))
    check("M1_外包费用2年累计增速(%)", out_2y_growth, D("230.92"), D("0.05"))

    # D&A 拆解（24AR p.257, 25AR p.192/223-224/231-232, 26H1 p.142/172-173/179）
    da_periods = {
        "FY23": {
            "fa": D("2852111832.56"), "rou": D("74995427.24"), "intang": D("1070249393.23"), "lt_prepaid": D("19831112.46"),
            "mining_right_amort": None, "ga_da": None, "rd_da": None,
        },
        "FY24": {
            "fa": D("3617830237.49"), "rou": D("106878505.78"), "intang": D("1253347702.10"), "lt_prepaid": D("17114572.78"),
            "mining_right_amort": None, "ga_da": D("279223402.76") + D("83154905.32"), "rd_da": D("21925159.51"),
        },
        "25H1": {
            "fa": D("2357452434.30"), "rou": D("64286014.71"), "intang": D("645896752.83"), "lt_prepaid": D("12784791.03"),
            "mining_right_amort": None, "ga_da": D("195284659.90") + D("49145668.59"), "rd_da": D("7353019.60"),
        },
        "FY25": {
            "fa": D("5282817745.89"), "rou": D("118321399.87"), "intang": D("1846055080.66"), "lt_prepaid": D("39554462.56"),
            "mining_right_amort": D("1735014975.72"), "ga_da": D("356717121.11") + D("129576558.87"), "rd_da": D("16821270.17"),
        },
        "26H1": {
            "fa": D("2519576595.86"), "rou": D("51045659.39"), "intang": D("685317919.94"), "lt_prepaid": D("14346174.60"),
            "mining_right_amort": D("629646891.92"), "ga_da": D("198727815.86") + D("59482367.72"), "rd_da": D("7489936.54"),
        },
    }
    da_summary = {}
    for p, dv in da_periods.items():
        tot_da = dv["fa"] + dv["rou"] + dv["intang"] + dv["lt_prepaid"]
        non_mfg_da = (dv["ga_da"] or D("0")) + (dv["rd_da"] or D("0"))
        cogs_da = tot_da - non_mfg_da if dv["ga_da"] is not None else None
        grams = self_gold_series[p]["sales_kg"] * D("1000")
        da_summary[p] = {
            "tot_da_yi": r(tot_da / YI, 2),
            "fa_depr_yi": r(dv["fa"] / YI, 2),
            "intang_amort_yi": r(dv["intang"] / YI, 2),
            "mining_right_amort_yi": r(dv["mining_right_amort"] / YI, 2) if dv["mining_right_amort"] else None,
            "ga_rd_da_yi": r(non_mfg_da / YI, 2) if dv["ga_da"] is not None else None,
            "mining_cogs_da_yi": r(cogs_da / YI, 2) if cogs_da is not None else None,
            "mining_cogs_da_cny_g": r(cogs_da / grams, 2) if cogs_da is not None else None,
        }
    check("M1_FY25总DA(亿)", D(str(da_summary["FY25"]["tot_da_yi"])), D("72.87"), D("0.01"))
    check("M1_26H1总DA(亿)", D(str(da_summary["26H1"]["tot_da_yi"])), D("32.70"), D("0.01"))

    # 剔除山金国际(000975.SZ)后，山东黄金本部+贝拉德罗+纳穆蒂尼“核心盘”克金成本拆解
    sj_data = {
        "FY24": {"sales_kg": D("8050.00"), "prod_kg": D("8040.00"), "asp": D("549.60"), "uc_post_ppa": D("145.40"), "uc_pre_ppa": D("126.25")},
        "FY25": {"sales_kg": D("7111.28"), "prod_kg": D("7600.00"), "asp": D("774.08"), "uc_post_ppa": D("142.18"), "uc_pre_ppa": D("123.09")},
        "26H1": {"sales_kg": D("3630.00"), "prod_kg": D("3260.00"), "asp": D("1011.06"), "uc_post_ppa": D("163.69"), "uc_pre_ppa": D("145.64")},
    }
    ex_shanjin_decomp = {}
    for p in ("FY24", "FY25", "26H1"):
        tot_cost = self_gold_series[p]["cost"]
        tot_sales_kg = self_gold_series[p]["sales_kg"]
        sj = sj_data[p]
        sj_cost = sj["sales_kg"] * D("1000") * sj["uc_post_ppa"]
        core_cost = tot_cost - sj_cost
        core_sales_kg = tot_sales_kg - sj["sales_kg"]
        core_uc = core_cost / (core_sales_kg * D("1000"))

        # 母公司层面并购山金国际PPA溢价摊销敏感性（假设每年4亿/6亿在合并报表矿权摊销中，即半年2亿/3亿）
        ppa_mid = D("200000000") if p == "26H1" else D("400000000")
        ppa_high = D("300000000") if p == "26H1" else D("600000000")
        core_uc_ppa_mid = (core_cost - ppa_mid) / (core_sales_kg * D("1000"))
        core_uc_ppa_high = (core_cost - ppa_high) / (core_sales_kg * D("1000"))

        ex_shanjin_decomp[p] = {
            "consol_sales_t": r(tot_sales_kg / D("1000"), 2),
            "consol_unit_cost_cny_g": r(tot_cost / (tot_sales_kg * D("1000")), 2),
            "sj_sales_t": r(sj["sales_kg"] / D("1000"), 2),
            "sj_unit_cost_post_ppa_cny_g": r(sj["uc_post_ppa"], 2),
            "sj_unit_cost_pre_ppa_cny_g": r(sj["uc_pre_ppa"], 2),
            "ex_sj_core_sales_t": r(core_sales_kg / D("1000"), 2),
            "ex_sj_core_cost_yi": r(core_cost / YI, 2),
            "ex_sj_core_unit_cost_cny_g": r(core_uc, 2),
            "core_vs_sj_multiple_x": r(core_uc / sj["uc_post_ppa"], 2),
            "ex_sj_core_unit_cost_after_parent_ppa_mid_cny_g": r(core_uc_ppa_mid, 2),
            "ex_sj_core_unit_cost_after_parent_ppa_high_cny_g": r(core_uc_ppa_high, 2),
        }
    check("M1_26H1剔除山金核心盘单位成本破500", D(str(ex_shanjin_decomp["26H1"]["ex_sj_core_unit_cost_cny_g"])), D("513.46"), D("0.10"))

    # =========================================================================
    # Module 2: 双轨全成本核算与全球 WGC AISC 曲线定位（FY24 / FY25 / 26H1）
    # =========================================================================
    pnl_items = {
        "FY24": {
            "tax_add": D("1296133009.19"),
            "res_tax": D("1040056489.97"),
            "sga_rd": D("184583367.35") + D("2855068490.35") + D("770411080.33"),
            "fin_exp": D("2288180225.57"),
            "perp_int": D("405000000"),
            "byprod_gp": D("1002300000"),  # Ch1 FY24 伴生矿毛利 10.02亿
            "capex": D("20103000000"),
            "safety_accrued": D("450000000"),
            "period_avg_fx": D("7.1217"),
        },
        "FY25": {
            "tax_add": D("2220005304.24"),
            "res_tax": D("2022007193.91"),
            "sga_rd": D("167202418.53") + D("3614114140.13") + D("992891266.26"),
            "fin_exp": D("1909719033.44"),
            "perp_int": D("507000000"),
            "byprod_gp": D("1113100000"),  # Ch1 FY25 伴生矿毛利 11.13亿
            "capex": D("12929000000"),
            "safety_accrued": D("462781567.23"),
            "period_avg_fx": D("7.1429"),
        },
        "26H1": {
            "tax_add": D("1292014383.62"),
            "res_tax": D("1159102936.10"),
            "sga_rd": D("160724283.21") + D("1528635412.89") + D("373024587.19"),
            "fin_exp": D("846059920.15"),
            "perp_int": D("246000000"),
            "byprod_gp": D("1258100000"),  # Ch1 26H1 伴生矿毛利 12.58亿
            "capex": D("5870000000"),
            "safety_accrued": D("139130545.19"),
            "period_avg_fx": D("6.9800"),
        },
    }

    dual_track = {}
    for p in ("FY24", "FY25", "26H1"):
        sg = self_gold_series[p]
        grams = sg["sales_kg"] * D("1000")
        pi = pnl_items[p]
        unit_cogs = sg["cost"] / grams
        unit_tax_add = pi["tax_add"] / grams
        unit_res_tax = pi["res_tax"] / grams
        unit_sga_rd_100 = pi["sga_rd"] / grams
        unit_sga_rd_90 = unit_sga_rd_100 * D("0.90")
        unit_fin = pi["fin_exp"] / grams
        unit_byprod_gp = pi["byprod_gp"] / grams
        unit_perp_cash = pi["perp_int"] / grams

        # Track A: 会计全成本盈亏平衡金价
        pretax_breakeven_gross = unit_cogs + unit_tax_add + unit_sga_rd_90 + unit_fin
        pretax_breakeven_net_byprod = pretax_breakeven_gross - unit_byprod_gp
        # 普通股税前门槛：考虑约30%有效税率 + 少数股东归属稀释前永续债税前刚性开销 ≈ perp/(1-0.28)
        unit_perp_pretax_equiv = unit_perp_cash / D("0.72")
        ord_breakeven_net_byprod = pretax_breakeven_net_byprod + unit_perp_pretax_equiv

        # Track B: WGC AISC Proxy (Cash Op Cost + Resource/Surcharges + 90% G&A/R&D + Sustaining Capex)
        mining_da_yi = D(str(da_summary[p]["mining_cogs_da_yi"])) * YI
        unit_mining_da = mining_da_yi / grams
        cash_op_cost_gross = unit_cogs - unit_mining_da
        cash_op_cost_net_byprod = cash_op_cost_gross - unit_byprod_gp

        # Sustaining Capex Sensitivity: 35% Capex, 40% Capex (Base), Mining D&A proxy
        sust_35 = pi["capex"] * D("0.35") / grams
        sust_40 = pi["capex"] * D("0.40") / grams
        sust_da = unit_mining_da

        def to_usd_oz(cny_g: Decimal, fx: Decimal) -> Decimal:
            return cny_g * G_PER_OZ / fx

        aisc_base_gross = cash_op_cost_gross + unit_tax_add + unit_sga_rd_90 + sust_40
        aisc_base_net_byprod = cash_op_cost_net_byprod + unit_tax_add + unit_sga_rd_90 + sust_40
        aisc_da_gross = cash_op_cost_gross + unit_tax_add + unit_sga_rd_90 + sust_da
        aisc_35_net = cash_op_cost_net_byprod + unit_tax_add + unit_sga_rd_90 + sust_35

        dual_track[p] = {
            "track_a_accounting_cny_g": {
                "unit_cogs": r(unit_cogs, 2),
                "unit_tax_add": r(unit_tax_add, 2),
                "unit_res_tax_only": r(unit_res_tax, 2),
                "unit_sga_rd_90pct": r(unit_sga_rd_90, 2),
                "unit_fin_exp": r(unit_fin, 2),
                "unit_byprod_gp_credit": r(-unit_byprod_gp, 2),
                "pretax_breakeven_gross": r(pretax_breakeven_gross, 2),
                "pretax_breakeven_net_byprod": r(pretax_breakeven_net_byprod, 2),
                "unit_perp_pretax_equiv": r(unit_perp_pretax_equiv, 2),
                "ord_breakeven_net_byprod": r(ord_breakeven_net_byprod, 2),
                "ord_breakeven_usd_oz_frozen_fx": r(to_usd_oz(ord_breakeven_net_byprod, fx_usd), 0),
            },
            "track_b_wgc_aisc_proxy": {
                "cash_op_cost_gross_cny_g": r(cash_op_cost_gross, 2),
                "cash_op_cost_net_byprod_cny_g": r(cash_op_cost_net_byprod, 2),
                "sust_capex_35pct_cny_g": r(sust_35, 2),
                "sust_capex_40pct_cny_g": r(sust_40, 2),
                "sust_capex_da_anchor_cny_g": r(sust_da, 2),
                "aisc_base_40pct_gross_cny_g": r(aisc_base_gross, 2),
                "aisc_base_40pct_gross_usd_oz_frozen": r(to_usd_oz(aisc_base_gross, fx_usd), 0),
                "aisc_base_40pct_gross_usd_oz_period_fx": r(to_usd_oz(aisc_base_gross, pi["period_avg_fx"]), 0),
                "aisc_base_40pct_byprod_cny_g": r(aisc_base_net_byprod, 2),
                "aisc_base_40pct_byprod_usd_oz_frozen": r(to_usd_oz(aisc_base_net_byprod, fx_usd), 0),
                "aisc_base_40pct_byprod_usd_oz_period_fx": r(to_usd_oz(aisc_base_net_byprod, pi["period_avg_fx"]), 0),
                "aisc_da_anchor_gross_usd_oz_frozen": r(to_usd_oz(aisc_da_gross, fx_usd), 0),
                "aisc_35pct_byprod_usd_oz_frozen": r(to_usd_oz(aisc_35_net, fx_usd), 0),
            },
        }
    check("M2_26H1单位资源税跃升(元/克)", D(str(dual_track["26H1"]["track_a_accounting_cny_g"]["unit_res_tax_only"])), D("58.07"), D("0.05"))
    check("M2_26H1_AISC_CoProd_冻结汇率高于Q3阈值1980", D("1") if dual_track["26H1"]["track_b_wgc_aisc_proxy"]["aisc_base_40pct_gross_usd_oz_frozen"] > 1980 else D("0"), D("1"), D("0"))

    # =========================================================================
    # Module 3: 税制悬崖（加纳 5%→12%）与“金价 ±100 元/克归母留存漏斗”
    # =========================================================================
    # 加纳 Cardinal Namdini（持股 85%, CIT 35%）
    ghana_cliff = {}
    namdini_vols_t = {"fy25_5p424t": D("5.424"), "steady_8p0t": D("8.000")}
    ghana_scenarios = [
        ("gold_3500", D("3500"), D("0.085"), D("0.05")),  # 条件假设8.5%过渡档
        ("gold_4300", D("4300"), D("0.105"), D("0.05")),  # 条件假设10.5%过渡档
        ("gold_4600", D("4600"), D("0.120"), D("0.05")),  # 12%顶格
        ("gold_5000", D("5000"), D("0.120"), D("0.05")),  # 12%顶格
    ]
    for label, au_usd, new_rate, old_rate in ghana_scenarios:
        delta_rate = new_rate - old_rate
        per_oz_drag_usd = au_usd * delta_rate
        row = {"au_usd_oz": float(au_usd), "new_royalty_pct": float(new_rate * 100), "delta_vs_5pct_pct": float(delta_rate * 100), "per_oz_pretax_usd": r(per_oz_drag_usd, 2)}
        for v_key, vt in namdini_vols_t.items():
            oz = vt * OZ_PER_TONNE
            pretax_cny_yi = oz * per_oz_drag_usd * fx_usd / YI
            # CIT 35%, 山东黄金持有 85%
            after_tax_ord_cny_yi = pretax_cny_yi * D("0.65") * D("0.85")
            row[v_key] = {"pretax_hit_yi": r(pretax_cny_yi, 2), "ord_np_hit_yi": r(after_tax_ord_cny_yi, 2)}
        ghana_cliff[label] = row

    check("M3_加纳4600美元8吨满格增负普通股归母(亿)", D(str(ghana_cliff["gold_4600"]["steady_8p0t"]["ord_np_hit_yi"])), D("3.07"), D("0.05"))

    # 金价 ±100 元/克归母净利留存漏斗：山东黄金（常态 vs 26压力结构） vs 山金国际（低税低少数股东结构）
    funnel_models = {
        "sd_normal_fy25_mix": {
            "desc": "山东黄金_常态结构(FY25销量48.39t / 常态少数股东占比28.5%)",
            "vol_t": D("48.38599"),
            "royalty_up": D("0.058"), "royalty_down": D("0.048"),
            "cit_up": D("0.28"), "cit_down": D("0.26"),
            "mi_share": D("0.285"),
            "base_ord_np_yi": D("42.32"),
        },
        "sd_stress_26_mix": {
            "desc": "山东黄金_26年压力结构(减产40t / 本部承压致MI占比升至42%)",
            "vol_t": D("40.00"),
            "royalty_up": D("0.062"), "royalty_down": D("0.048"),
            "cit_up": D("0.31"), "cit_down": D("0.25"),
            "mi_share": D("0.420"),
            "base_ord_np_yi": D("34.65"),
        },
        "shanjin_intl": {
            "desc": "山金国际(FY25销量7.11t / 低税低少数股东)",
            "vol_t": D("7.11128"),
            "royalty_up": D("0.042"), "royalty_down": D("0.040"),
            "cit_up": D("0.235"), "cit_down": D("0.235"),
            "mi_share": D("0.091"),
            "base_ord_np_yi": D("29.72"),
        },
    }
    gold_100_funnel = {}
    for mk, fm in funnel_models.items():
        rev_step_yi = fm["vol_t"] * D("1.0")  # 1吨 * 100元/克 = 1亿元
        ret_up = (D("1") - fm["royalty_up"]) * (D("1") - fm["cit_up"]) * (D("1") - fm["mi_share"])
        ret_down = (D("1") - fm["royalty_down"]) * (D("1") - fm["cit_down"]) * (D("1") - fm["mi_share"])
        np_up_yi = rev_step_yi * ret_up
        np_down_yi = -rev_step_yi * ret_down
        gold_100_funnel[mk] = {
            "desc": fm["desc"],
            "rev_delta_per_100_yi": r(rev_step_yi, 2),
            "retention_up_pct": r(ret_up * D("100"), 2),
            "retention_down_pct": r(ret_down * D("100"), 2),
            "ord_np_up_yi": r(np_up_yi, 2),
            "ord_np_down_yi": r(np_down_yi, 2),
            "elasticity_up_pct_of_base": r(np_up_yi / fm["base_ord_np_yi"] * D("100"), 2),
            "elasticity_down_pct_of_base": r(np_down_yi / fm["base_ord_np_yi"] * D("100"), 2),
            "asymmetry_down_vs_up_ratio": r(ret_down / ret_up, 3),
        }

    # =========================================================================
    # Module 4: 套保损益、315 亿黄金租赁 Combo 与 2026-07-01 套期会计审计
    # =========================================================================
    # 衍生品净损益（24AR p.252, 25AR p.225, 25H1 p.163, 26H1 p.174）
    deriv_pnl = {
        "FY23": {
            "gold_fut_td": D("-94300288.03"),
            "disposal_deriv": D("33247154.60"),
            "disposal_tfl": D("-350576406.00"),  # 注：FY23含交易性金融负债处置(主为黄金租赁平仓)
            "options": D("0"),
            "warrants": D("0"),
            "deriv_fv_chg": D("-92310433.93"),
            "embedded_fv": D("0"),
        },
        "FY24": {
            "gold_fut_td": D("-233660615.99"),
            "disposal_deriv": D("-53729604.48"),
            "disposal_tfl": D("-1574050.00"),
            "options": D("0"),
            "warrants": D("0"),
            "deriv_fv_chg": D("-42668493.21"),
            "embedded_fv": D("0"),
        },
        "25H1": {
            "gold_fut_td": D("-482096067.84"),
            "disposal_deriv": D("91162761.74"),
            "disposal_tfl": D("-11442000.00"),
            "options": D("-77207104.20"),
            "warrants": D("31864493.20"),
            "deriv_fv_chg": D("16821424.28"),
            "embedded_fv": D("-77807528.05"),
        },
        "FY25": {
            "gold_fut_td": D("-881709710.65"),
            "disposal_deriv": D("111311222.70"),
            "disposal_tfl": D("-1574050.00"),
            "options": D("0"),
            "warrants": D("0"),
            "deriv_fv_chg": D("-271662686.21"),
            "embedded_fv": D("0"),
        },
        "26H1": {
            "gold_fut_td": D("84677702.43"),
            "disposal_deriv": D("-305596389.06"),
            "disposal_tfl": D("0"),
            "options": D("238205064.52"),
            "warrants": D("31864493.20"),
            "deriv_fv_chg": D("46469568.24"),
            "embedded_fv": D("0"),
        },
    }
    sge_au9999_avg = {
        "FY24": D("548.49"),     # 中国黄金协会/SGE 2024全年Au9999均价（且与招金25AR p.11 798.12/1.4551=548.50吻合）
        "25H1": D("725.55"),     # 招金26H1中期报告 SGE Au9999 均价
        "FY25": D("798.12"),     # 招金25AR p.11 SGE Au9999 全年均价
        "26H1": D("1058.39"),    # 招金26H1中期报告 SGE Au9999 加权均价
    }
    deriv_audit = {}
    for p, dv in deriv_pnl.items():
        # 剔除交易性金融负债处置(FY23 TFL -3.51亿主系金融负债平仓)后纯粹衍生品(期货/T+D/期权/仓单/远期)损益
        pure_deriv = dv["gold_fut_td"] + dv["disposal_deriv"] + dv["options"] + dv["warrants"] + dv["deriv_fv_chg"] + dv["embedded_fv"]
        incl_tfl = pure_deriv + dv["disposal_tfl"]
        grams = self_gold_series[p]["sales_kg"] * D("1000")
        asp = self_gold_series[p]["rev"] / grams
        unit_pure = pure_deriv / grams
        net_asp = asp + unit_pure
        sge_spot = sge_au9999_avg.get(p)
        deriv_audit[p] = {
            "pure_deriv_pnl_yi": r(pure_deriv / YI, 2),
            "incl_tfl_pnl_yi": r(incl_tfl / YI, 2),
            "unit_deriv_impact_cny_g": r(unit_pure, 2),
            "realized_asp_cny_g": r(asp, 2),
            "net_deriv_realized_asp_cny_g": r(net_asp, 2),
            "sge_au9999_avg_cny_g": float(sge_spot) if sge_spot else None,
            "gross_spread_vs_sge_cny_g": r(asp - sge_spot, 2) if sge_spot else None,
            "net_spread_vs_sge_cny_g": r(net_asp - sge_spot, 2) if sge_spot else None,
        }
    check("M4_FY25衍生品净亏损(亿)", D(str(deriv_audit["FY25"]["pure_deriv_pnl_yi"])), D("-10.42"), D("0.01"))
    check("M4_26H1衍生品净收益(亿)", D(str(deriv_audit["26H1"]["pure_deriv_pnl_yi"])), D("0.96"), D("0.01"))

    gold_leasing_bs = {
        "24YE": {"st_borrow": D("97.31"), "lt_borrow": D("0.00"), "tfl_fv": D("8.57"), "total_yi": D("105.88")},
        "25YE": {"st_borrow": D("123.15"), "lt_borrow": D("9.64"), "tfl_fv": D("0.00"), "total_yi": D("132.79")},
        "26H1": {"st_borrow": D("136.48"), "lt_borrow": D("26.92"), "tfl_fv": D("0.00"), "total_yi": D("163.40")},
    }
    check("M4_26H1黄金租赁全额转入摊余成本借款余额(亿)", gold_leasing_bs["26H1"]["st_borrow"] + gold_leasing_bs["26H1"]["lt_borrow"], D("163.40"), D("0.01"))

    # =========================================================================
    # Module 5: 2026-12-24 统一锚点 10 家全球与本土金企横向比价（含永续债双穿透）
    # =========================================================================
    # 统一口径 EV = MV + Penetrated Net Debt (含永续债本金) + MI Equity
    # 市场池 A：纯金企池；市场池 B：多金属参考池（含铜/多金属，单吨黄金EV不可直接横比）
    peers_raw = [
        # Pool A: Pure-Play Gold Peers
        {
            "pool": "A_PureGold", "label": "山东黄金 A", "code": "600547.SH", "ccy": "CNY",
            "mv_yi": mv_sd_a_yi, "cash_yi": D("143.64"), "ib_debt_ex_perp_yi": D("694.60"), "perp_yi": D("140.38"), "mi_eq_yi": D("210.84"), "ord_eq_yi": D("320.53"),
            "np_ord_ttm_yi": D("34.65"), "ebitda_ttm_yi": D("205.49"), "ocf_ttm_yi": D("156.23"), "capex_ttm_yi": D("134.40"),
            "au_25_t": D("48.89"), "au_reserves_t": D("615.96"), "unit_cost_cny_g": D("449.85"), "aisc_usd_oz": D("2666"),
            "cost_basis": "26H1财报自产金单位成本449.85(剔除山金后~513) / WGC AISC Proxy(Co-Prod $2,666 / By-Prod $2,374)",
        },
        {
            "pool": "A_PureGold", "label": "山东黄金 H", "code": "01787.HK", "ccy": "HKD",
            "mv_yi": mv_sd_h_yi, "cash_yi": D("143.64"), "ib_debt_ex_perp_yi": D("694.60"), "perp_yi": D("140.38"), "mi_eq_yi": D("210.84"), "ord_eq_yi": D("320.53"),
            "np_ord_ttm_yi": D("34.65"), "ebitda_ttm_yi": D("205.49"), "ocf_ttm_yi": D("156.23"), "capex_ttm_yi": D("134.40"),
            "au_25_t": D("48.89"), "au_reserves_t": D("615.96"), "unit_cost_cny_g": D("449.85"), "aisc_usd_oz": D("2666"),
            "cost_basis": "同上，按H股全股本折算市值与穿透EV",
        },
        {
            "pool": "A_PureGold", "label": "山金国际", "code": "000975.SZ", "ccy": "CNY",
            "mv_yi": D("2772527436") * D("25.560") / YI, "cash_yi": D("46.67"), "ib_debt_ex_perp_yi": D("22.83"), "perp_yi": D("0"), "mi_eq_yi": D("19.18"), "ord_eq_yi": D("166.74"),
            # 9M26 NP_attr 32.01 + FY25 29.72 - 9M25 24.60 = 37.13
            "np_ord_ttm_yi": D("29.72") - D("24.60") + D("32.01"),
            # EBITDA TTM approx: TTM PBT (42.72 - 35.26 + 48.74 = 56.20) + TTM Int (~0.80) + TTM D&A (~6.80) = 63.80
            "ebitda_ttm_yi": (D("42.72") - D("35.26") + D("48.74")) + D("0.80") + D("6.80"),
            "ocf_ttm_yi": D("46.80") - D("36.92") + D("43.46"),
            "capex_ttm_yi": D("12.93") - D("7.41") + D("17.70"),
            "au_25_t": D("7.60"), "au_reserves_t": D("149.48"), "unit_cost_cny_g": D("163.69"), "aisc_usd_oz": None,
            "cost_basis": "26H1摊销后克金成本163.69(9M26为173.18);另含37.54亿大额存单未入现金",
        },
        {
            "pool": "A_PureGold", "label": "紫金黄金国际 H", "code": "02259.HK", "ccy": "HKD",
            "mv_yi": D("2612.29"), "cash_yi": D("3868.973") * fx_usd / D("100"), "ib_debt_ex_perp_yi": (D("343.335") + D("86.691") + D("27.320") + D("53.286")) * fx_usd / D("100"),
            "perp_yi": D("0"), "mi_eq_yi": D("563.923") * fx_usd / D("100"), "ord_eq_yi": D("9339.043") * fx_usd / D("100"),
            "np_ord_ttm_yi": D("169.74"), "ebitda_ttm_yi": D("333.94"),
            # OCF TTM = FY25 2402 - 25H1 est 900 + 26H1 1798 ≈ 3300M USD (exact in Zijin Ch4 FCF yield 6.37% * 2612.29 = 166.4亿)
            "ocf_ttm_yi": None, "capex_ttm_yi": None, "fcf_ttm_yi_override": D("166.40"),
            "au_25_t": D("46.90"), "au_reserves_t": None, "unit_cost_cny_g": D("361.6"), "aisc_usd_oz": D("1678"),
            "cost_basis": "26H1官方AISC $1,678/oz (按6.7040折361.6元/克); 净现金$3,358M(-225.14亿)",
        },
        {
            "pool": "A_PureGold", "label": "赤峰黄金 A", "code": "600988.SH", "ccy": "CNY",
            # 2026-10-22向紫金定增310,902,731 H股后总股本 2,211,313,909; 备考净现金 136.76亿(即45.36 - 7.47 + 98.87亿定增款)
            "mv_yi": D("2211313909") * D("33.59") / YI, "cash_yi": D("45.36") + D("98.87"), "ib_debt_ex_perp_yi": D("7.47"),
            "perp_yi": D("0"), "mi_eq_yi": D("35.72"), "ord_eq_yi": D("147.86") + D("98.87"),
            "np_ord_ttm_yi": D("30.82") - D("20.58") + D("22.85"),
            "ebitda_ttm_yi": (D("49.26") - D("32.94") + D("42.68")) + (D("1.14") - D("0.86") + D("0.52")) + D("11.35"),
            "ocf_ttm_yi": D("55.56") - D("30.36") + D("31.17"),
            "capex_ttm_yi": D("23.27") - D("15.37") + D("23.78"),
            "au_25_t": D("14.51"), "au_reserves_t": D("105.76"), "unit_cost_cny_g": D("403.33"), "aisc_usd_oz": D("2293"),
            "cost_basis": "9M26单位成本403.33/官方AISC 494.31元/克($2,293/oz@6.704);总股本含10月定增",
        },
        {
            "pool": "A_PureGold", "label": "赤峰黄金 H", "code": "06693.HK", "ccy": "HKD",
            "mv_yi": D("2211313909") * D("29.980") * fx_hkd / YI, "cash_yi": D("45.36") + D("98.87"), "ib_debt_ex_perp_yi": D("7.47"),
            "perp_yi": D("0"), "mi_eq_yi": D("35.72"), "ord_eq_yi": D("147.86") + D("98.87"),
            "np_ord_ttm_yi": D("30.82") - D("20.58") + D("22.85"),
            "ebitda_ttm_yi": (D("49.26") - D("32.94") + D("42.68")) + (D("1.14") - D("0.86") + D("0.52")) + D("11.35"),
            "ocf_ttm_yi": D("55.56") - D("30.36") + D("31.17"),
            "capex_ttm_yi": D("23.27") - D("15.37") + D("23.78"),
            "au_25_t": D("14.51"), "au_reserves_t": D("105.76"), "unit_cost_cny_g": D("403.33"), "aisc_usd_oz": D("2293"),
            "cost_basis": "同上，按H股全股本折算市值与穿透EV(含定增募资备考净现金136.76亿)",
        },
        {
            "pool": "A_PureGold", "label": "招金矿业 H", "code": "01818.HK", "ccy": "HKD",
            "mv_yi": D("3542393204") * D("16.260") * fx_hkd / YI, "cash_yi": D("41.90"),
            # ZJ 25AR Note 48 资本管理明确净负债含吸收存款+超短融(对应26Q3其他流动负债32.52亿)
            "ib_debt_ex_perp_yi": D("179.44") + D("32.52"), "perp_yi": D("66.47"),
            "mi_eq_yi": D("46.42"), "ord_eq_yi": D("268.77") - D("66.47"),
            # NP ord TTM = (FY25 36.14-2.39=33.75) - (9M25 21.17-1.79=19.38) + (9M26 19.70-1.63=18.07) = 32.44
            "np_ord_ttm_yi": D("33.75") - (D("21.17") - D("1.79")) + (D("19.70") - D("1.63")),
            "ebitda_ttm_yi": (D("55.69") - D("35.71") + D("33.84")) + (D("5.02") - D("2.73") + D("2.79")) + D("17.98"),
            "ocf_ttm_yi": D("64.38") - D("38.00") + D("33.12"),
            "capex_ttm_yi": D("28.99") - D("17.43") + D("13.67"),
            "au_25_t": D("19.79"), "au_reserves_t": D("521.24"), "unit_cost_cny_g": D("322.97"), "aisc_usd_oz": None,
            "cost_basis": "26H1境内克金成本322.97元/克(海外$1,838/oz);同口径穿透66.47亿永续债及利息",
        },
        {
            "pool": "A_PureGold", "label": "Newmont", "code": "NEM.N", "ccy": "USD",
            "mv_yi": D("1039.193") * D("108.69") / D("100") * fx_usd, "cash_yi": D("88.27") * fx_usd, "ib_debt_ex_perp_yi": D("50.87") * fx_usd,
            "perp_yi": D("0"), "mi_eq_yi": D("1.75") * fx_usd, "ord_eq_yi": D("356.75") * fx_usd,
            "np_ord_ttm_yi": (D("70.85") - D("57.84") + D("79.39")) * fx_usd,
            "ebitda_ttm_yi": (D("113.42") - D("80.96") + D("107.92") + D("2.29") - D("1.96") + D("1.05") + D("25.21") - D("18.56") + D("18.68")) * fx_usd,
            "ocf_ttm_yi": (D("103.34") - D("67.13") + D("94.77")) * fx_usd,
            "capex_ttm_yi": (D("30.35") - D("22.27") + D("22.16")) * fx_usd,
            "au_25_t": D("183.17"), "au_reserves_t": D("3676.4"), "unit_cost_cny_g": r(D("1869") * fx_usd / G_PER_OZ, 2), "aisc_usd_oz": D("1869"),
            "cost_basis": "9M26 Co-Product AISC $1,869/oz (By-Product $1,365/oz);归母产量183.17t",
        },
        {
            "pool": "A_PureGold", "label": "Barrick Mining", "code": "B.N", "ccy": "USD",
            "mv_yi": D("1629.0") * D("35.70") / D("100") * fx_usd, "cash_yi": D("55.89") * fx_usd, "ib_debt_ex_perp_yi": D("46.80") * fx_usd,
            "perp_yi": D("0"), "mi_eq_yi": D("97.69") * fx_usd, "ord_eq_yi": D("275.74") * fx_usd,
            "np_ord_ttm_yi": (D("49.93") - D("25.87") + D("41.36")) * fx_usd,
            "ebitda_ttm_yi": (D("88.05") - D("47.98") + D("84.91") + D("1.38") - D("1.63") + D("1.03") + D("19.06") - D("13.07") + D("16.22")) * fx_usd,
            "ocf_ttm_yi": (D("76.89") - D("49.63") + D("67.47")) * fx_usd,
            "capex_ttm_yi": (D("38.21") - D("27.14") + D("34.90")) * fx_usd,
            "au_25_t": D("101.24"), "au_reserves_t": D("2643.8"), "unit_cost_cny_g": r(D("1831") * fx_usd / G_PER_OZ, 2), "aisc_usd_oz": D("1831"),
            "cost_basis": "9M26 AISC $1,831/oz (Q3 $1,911/oz); 净现金$909M但MI 97.69B$较重",
        },
        {
            "pool": "A_PureGold", "label": "Agnico Eagle", "code": "AEM.N", "ccy": "USD",
            "mv_yi": D("505.546") * D("171.45") / D("100") * fx_usd, "cash_yi": D("36.131") * fx_usd, "ib_debt_ex_perp_yi": D("3.281") * fx_usd,
            "perp_yi": D("0"), "mi_eq_yi": D("0"), "ord_eq_yi": D("296.168") * fx_usd,
            "np_ord_ttm_yi": (D("44.615") - D("29.384") + D("46.488")) * fx_usd,
            "ebitda_ttm_yi": (D("67.039") - D("43.868") + D("68.547") + D("0.911") - D("0.740") + D("0.468") + D("16.453") - D("12.237") + D("13.010")) * fx_usd,
            "ocf_ttm_yi": (D("68.171") - D("47.056") + D("52.450")) * fx_usd,
            "capex_ttm_yi": (D("24.182") - D("16.169") + D("23.258")) * fx_usd,
            "au_25_t": D("107.23"), "au_reserves_t": D("1724.4"), "unit_cost_cny_g": r(D("1529") * fx_usd / G_PER_OZ, 2), "aisc_usd_oz": D("1529"),
            "cost_basis": "9M26 By-Product AISC $1,529/oz (Co-Product $1,613/oz); Tier-1司法区+0 MI",
        },
        # Pool B: Multi-Metal Reference Pool (Copper/Gold Giants — Do NOT rank EV/tonne gold!)
        {
            "pool": "B_MultiMetal", "label": "中金黄金 A", "code": "600489.SH", "ccy": "CNY",
            "mv_yi": D("48.4731") * D("19.53"), "cash_yi": D("143.89"), "ib_debt_ex_perp_yi": D("222.11"),
            "perp_yi": D("0"), "mi_eq_yi": D("72.30"), "ord_eq_yi": D("338.56"),
            "np_ord_ttm_yi": D("49.34") - D("36.79") + D("56.89"),
            "ebitda_ttm_yi": (D("73.60") - D("56.36") + D("93.72")) + (D("3.97") - D("2.89") + D("2.76")) + D("23.92"),
            "ocf_ttm_yi": None,
            "capex_ttm_yi": None,
            "fcf_ttm_yi_override": D("49.98"),  # 对齐紫金第四章JSON FCF Yield 5.28% (基于OCF 82.60 - 估算Capex 32.62)
            "au_25_t": D("18.40"), "au_reserves_t": None, "unit_cost_cny_g": None, "aisc_usd_oz": None,
            "cost_basis": "含矿产铜6.62万t(采矿业整体毛利率53.9%); 未单拆矿产金克金成本",
        },
        {
            "pool": "B_MultiMetal", "label": "紫金矿业 A", "code": "601899.SH", "ccy": "CNY",
            "mv_yi": D("6663.65"), "cash_yi": D("861.46"), "ib_debt_ex_perp_yi": D("1699.10"),
            "perp_yi": D("0"), "mi_eq_yi": D("466.00"), "ord_eq_yi": D("2124.74"),
            "np_ord_ttm_yi": D("714.43"), "ebitda_ttm_yi": D("1375.95"),
            "ocf_ttm_yi": None, "capex_ttm_yi": None, "fcf_ttm_yi_override": D("728.34"),
            "au_25_t": D("90.0"), "au_reserves_t": None, "unit_cost_cny_g": D("298.53"), "aisc_usd_oz": None,
            "cost_basis": "9M26矿产金加权成本298.53元/克($1,385/oz);铜金锂多元巨头",
        },
        {
            "pool": "B_MultiMetal", "label": "紫金矿业 H", "code": "02899.HK", "ccy": "HKD",
            "mv_yi": D("5682.23"), "cash_yi": D("861.46"), "ib_debt_ex_perp_yi": D("1699.10"),
            "perp_yi": D("0"), "mi_eq_yi": D("466.00"), "ord_eq_yi": D("2124.74"),
            "np_ord_ttm_yi": D("714.43"), "ebitda_ttm_yi": D("1375.95"),
            "ocf_ttm_yi": None, "capex_ttm_yi": None, "fcf_ttm_yi_override": D("728.34"),
            "au_25_t": D("90.0"), "au_reserves_t": None, "unit_cost_cny_g": D("298.53"), "aisc_usd_oz": None,
            "cost_basis": "同上，按H股折算总市值(含铜109万t等非金资产)",
        },
    ]

    peer_matrix = []
    for pr in peers_raw:
        net_debt = pr["ib_debt_ex_perp_yi"] + pr["perp_yi"] - pr["cash_yi"]
        ev = pr["mv_yi"] + net_debt + pr["mi_eq_yi"]
        pe = pr["mv_yi"] / pr["np_ord_ttm_yi"]
        pb = pr["mv_yi"] / pr["ord_eq_yi"]
        ev_ebitda = ev / pr["ebitda_ttm_yi"]
        nd_ebitda = net_debt / pr["ebitda_ttm_yi"]
        if pr.get("fcf_ttm_yi_override") is not None:
            fcf_ttm = pr["fcf_ttm_yi_override"]
            capex_ocf_pct = None
        else:
            fcf_ttm = pr["ocf_ttm_yi"] - pr["capex_ttm_yi"]
            capex_ocf_pct = r(pr["capex_ttm_yi"] / pr["ocf_ttm_yi"] * D("100"), 1)
        ev_per_t_out = r(ev / pr["au_25_t"], 2) if (pr["pool"] == "A_PureGold" and pr["au_25_t"]) else None
        ev_per_t_res = r(ev * D("10000") / pr["au_reserves_t"], 1) if (pr["pool"] == "A_PureGold" and pr["au_reserves_t"]) else None  # 万元/吨

        peer_matrix.append({
            "pool": pr["pool"],
            "label": pr["label"],
            "code": pr["code"],
            "mv_yi": r(pr["mv_yi"], 2),
            "net_debt_pen_yi": r(net_debt, 2),
            "perp_yi": r(pr["perp_yi"], 2),
            "ev_pen_yi": r(ev, 2),
            "ord_eq_yi": r(pr["ord_eq_yi"], 2),
            "np_ord_ttm_yi": r(pr["np_ord_ttm_yi"], 2),
            "ebitda_ttm_yi": r(pr["ebitda_ttm_yi"], 2),
            "pe_ord_ttm": r(pe, 2),
            "pb_ord": r(pb, 2),
            "ev_ebitda_ttm": r(ev_ebitda, 2),
            "nd_ebitda_x": r(nd_ebitda, 2),
            "capex_ocf_ttm_pct": capex_ocf_pct,
            "fcf_yield_pct": r(fcf_ttm / pr["mv_yi"] * D("100"), 2),
            "au_25_t": float(pr["au_25_t"]) if pr["au_25_t"] else None,
            "au_reserves_t": float(pr["au_reserves_t"]) if pr["au_reserves_t"] else None,
            "ev_per_t_au_25_yi": ev_per_t_out,
            "ev_per_t_res_wan": ev_per_t_res,
            "unit_cost_cny_g": float(pr["unit_cost_cny_g"]) if pr["unit_cost_cny_g"] else None,
            "aisc_usd_oz": float(pr["aisc_usd_oz"]) if pr["aisc_usd_oz"] else None,
            "cost_basis": pr["cost_basis"],
        })

    # 校验同业关键横比锚点
    sd_a_row = next(x for x in peer_matrix if x["label"] == "山东黄金 A")
    sd_h_row = next(x for x in peer_matrix if x["label"] == "山东黄金 H")
    zgi_row = next(x for x in peer_matrix if x["label"] == "紫金黄金国际 H")
    zj_row = next(x for x in peer_matrix if x["label"] == "招金矿业 H")
    nem_row = next(x for x in peer_matrix if x["label"] == "Newmont")
    aem_row = next(x for x in peer_matrix if x["label"] == "Agnico Eagle")

    check("M5_山东黄金A穿透EV(亿)", D(str(sd_a_row["ev_pen_yi"])), D("2030.23"), D("0.02"))
    check("M5_山东黄金H穿透EV(亿)", D(str(sd_h_row["ev_pen_yi"])), D("1557.60"), D("0.02"))
    check("M5_紫金黄金国际EV/EBITDA对齐第四章(7.26x)", D(str(zgi_row["ev_ebitda_ttm"])), D("7.26"), D("0.02"))
    check("M5_Newmont_EV/EBITDA对齐第四章(6.55x)", D(str(nem_row["ev_ebitda_ttm"])), D("6.55"), D("0.05"))
    check("M5_Agnico_PE对齐第四章(14.04x)", D(str(aem_row["pe_ord_ttm"])), D("14.04"), D("0.05"))

    # 招金矿业剔除 `其他流动负债 32.52亿` 敏感性校验（假设其中部分非金融负债）
    zj_ev_ex_ocl = D(str(zj_row["ev_pen_yi"])) - D("32.52")
    zj_ev_ebitda_ex_ocl = zj_ev_ex_ocl / D(str(zj_row["ebitda_ttm_yi"]))
    check("M5_招金穿透永续债净杠杆高于1.5x", D(str(zj_row["nd_ebitda_x"])), D("3.08"), D("0.10"))

    out = {
        "meta": {
            "chapter": "Chapter 2",
            "title": "成本曲线、金价传导机制与全球/本土同业横比",
            "freeze_date": "2026-12-24",
            "precision": "28-digit Decimal",
            "assertions_passed": passed,
            "assertions_failed": failed,
        },
        "module_1_cost_curve": {
            "self_gold_series": unit_curve,
            "q3_2026_volume": {"prod_9m26_t": r(prod_9m26_kg / D("1000"), 2), "sales_9m26_t": r(sales_9m26_kg / D("1000"), 2), "prod_26q3_t": r(prod_26q3_kg / D("1000"), 2), "sales_26q3_t": r(sales_26q3_kg / D("1000"), 2)},
            "stripped_mining_cost_structure": stripped_mining_cost,
            "outsourcing_growth_pct": {"fy25_yoy": r(out_1y_growth, 2), "fy23_to_fy25_cum": r(out_2y_growth, 2)},
            "da_decomposition": da_summary,
            "ex_shanjin_core_decomp": ex_shanjin_decomp,
        },
        "module_2_dual_track_and_aisc": {
            "global_aisc_benchmarks_2025_usd_oz": {"q1_cutoff": 1415, "median": 1608, "q3_cutoff": 1980},
            "periods": dual_track,
        },
        "module_3_taxes_and_funnel": {
            "ghana_cardinal_namdini_cliff": ghana_cliff,
            "gold_100_cny_g_retention_funnel": gold_100_funnel,
        },
        "module_4_hedging_and_leasing": {
            "derivatives_and_sge_spread": deriv_audit,
            "gold_leasing_debt_migration_yi": {k: {ik: float(iv) for ik, iv in v.items()} for k, v in gold_leasing_bs.items()},
            "cas24_26q3_audit": {
                "effective_date": "2026-07-01",
                "deriv_assets_26q3_yi": 0.89,
                "shanjin_standalone_deriv_assets_26q3_yi": 0.89,
                "deriv_liab_26q3_yi": 0.00,
                "cash_flow_hedge_reserve_oci_9m26_yi": 0.00,
            },
        },
        "module_5_peer_benchmarking": {
            "peers": peer_matrix,
            "zhaojin_ex_other_curr_liab_sensitivity": {
                "net_debt_ex_ocl_yi": r(D(str(zj_row["net_debt_pen_yi"])) - D("32.52"), 2),
                "ev_ex_ocl_yi": r(zj_ev_ex_ocl, 2),
                "ev_ebitda_ex_ocl_x": r(zj_ev_ebitda_ex_ocl, 2),
            },
        },
        "checks": checks_log,
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Verify Chapter 2 Complete: PASSED={passed}, FAILED={failed}")
    print(f"Saved JSON -> {OUT_JSON}")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
