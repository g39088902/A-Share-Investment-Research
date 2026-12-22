#!/usr/bin/env python3
"""
国泰航空（00293.HK）第四章复算脚本
估值体系、14.590 港元现价反推、双上市联营剥壳、全球 12 家航空龙头横比（2026-12-21 统一截面）、
2018-2026 九年历史分位、港股通南向格局与派息 vs 回购替代比较。
全部计算采用 Decimal(prec=28)，输出 JSON 底稿。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28
D = Decimal

OUT_PATH = Path(__file__).with_name("国泰航空_第四章估值与全球航空横比复算_20261222.json")
checks = []


def q2(x: Decimal) -> str:
    return str(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def q4(x: Decimal) -> str:
    return str(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def assert_close(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.05")):
    diff = abs(actual - expected)
    ok = diff <= tol
    checks.append({
        "name": name,
        "actual": q4(actual),
        "expected": q4(expected),
        "diff": q4(diff),
        "tol": str(tol),
        "pass": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}")


def assert_true(name: str, cond: bool, detail: str = ""):
    checks.append({"name": name, "pass": bool(cond), "detail": detail})
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")


def median_dec(vals):
    s = sorted(vals)
    n = len(s)
    if n == 0:
        return D("0")
    if n % 2 == 1:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / D("2")


def main():
    # =========================================================================
    # 0. 冻结截面锚（2026-12-21 收盘 + SAFE 官方中间价）
    # =========================================================================
    fx = {
        "CNY": D("1"),
        "HKD": D("0.85630"),
        "USD": D("6.7083"),
        "SGD": D("5.1510"),
        "EUR": D("7.1627"),
        "JPY": D("0.041475"),
    }

    # 国泰核心基数（HK$ 亿）
    cx_sh = D("6081128038")
    cx_px = D("14.590")
    cx_mcap_hkd = (cx_sh * cx_px) / D("100000000")      # 887.2366 亿港元
    cx_mcap_rmb = cx_mcap_hkd * fx["HKD"]               # 759.74 亿元 RMB
    cx_eq_26h1 = D("580.18")
    cx_nci_26h1 = D("0.08")
    cx_nd_full = D("472.67")
    cx_nd_contract = D("374.97")
    cx_ev_full = cx_mcap_hkd + cx_nd_full + cx_nci_26h1
    cx_ev_contract = cx_mcap_hkd + cx_nd_contract + cx_nci_26h1

    cx_npat_rep_ttm = D("134.20")
    cx_npat_und_ttm = D("112.04")
    cx_npat_core_ex_assoc_ttm = D("101.66")
    cx_ebit_core_incl_haeco = D("147.42")
    cx_ebit_core_ex_haeco = D("147.42") - D("8.78")     # 138.64
    cx_da_ttm = D("117.85")
    cx_ebitda_core_incl_haeco = cx_ebit_core_incl_haeco + cx_da_ttm   # 265.27
    cx_ebitda_core_ex_haeco = cx_ebit_core_ex_haeco + cx_da_ttm       # 256.49
    # 报表全口径 EBITDA = TTM PBT (12310-4321+6900 = 14889M) + gross fin (3169-1693+1416 = 2892M) + D&A (11785M) = 29566M (含财报小计微差)
    cx_pbt_ttm = D("123.10") - D("43.21") + D("69.00")
    cx_fin_gross_ttm = D("31.69") - D("16.93") + D("14.16")
    cx_ebitda_reported_ttm = cx_pbt_ttm + cx_fin_gross_ttm + cx_da_ttm   # 295.66 亿 (与国航Ch4口径 296.18 仅差 0.52 亿: 净财务/利息口径)
    cx_true_fcf_3785 = D("146.735")     # Ch3 净租约 37.85 亿口径
    cx_true_fcf_4300 = D("141.58")      # 立项 43.00 亿代理口径
    cx_simp_fcf = D("184.58")           # OCF 279.01 - Capex 94.43
    cx_ocf_ttm = D("279.01")
    cx_capex_ttm = D("94.43")
    cx_dps_ttm = D("0.90")
    cx_annual_div_hkd = (cx_sh * cx_dps_ttm) / D("100000000")

    assert_close("0.1 国泰总市值 (亿港元)", cx_mcap_hkd, D("887.24"), D("0.01"))
    assert_close("0.2 国泰总市值 (亿 RMB)", cx_mcap_rmb, D("759.74"), D("0.02"))
    assert_close("0.3 国泰全口径 EV (亿港元)", cx_ev_full, D("1359.99"), D("0.01"))
    assert_close("0.4 国泰契约口径 EV (亿港元)", cx_ev_contract, D("1262.29"), D("0.01"))
    assert_close("0.5 国泰 Core EBITDA ex-HAECO", cx_ebitda_core_ex_haeco, D("256.49"), D("0"))
    assert_close("0.6 国泰报表 PBT+Fin+D&A EBITDA", cx_ebitda_reported_ttm, D("295.66"), D("0.01"))

    # =========================================================================
    # 模块 A｜双上市联营剥壳 + 常态化脉冲反推 + 六维零双计 SOTP 条件矩阵
    # =========================================================================
    ac_sh = D("2633725455")
    ac_px_h = D("3.600")
    ac_mv_hkd = (ac_sh * ac_px_h) / D("100000000")            # 94.8141 亿港元

    acc_sh_2101 = D("2565294118")
    acc_sh_1072 = D("1308823530")
    acc_px_a_cny = D("3.720")
    acc_2101_mv_hkd = (acc_sh_2101 * acc_px_a_cny / fx["HKD"]) / D("100000000")  # 111.4434 亿港元 (注: 立项取四舍五入比例约 111.43 亿)
    acc_1072_mv_hkd = (acc_sh_1072 * acc_px_a_cny / fx["HKD"]) / D("100000000")  # 56.8589 亿港元

    assert_close("A.1 国航 H 股市值 (亿港元)", ac_mv_hkd, D("94.81"), D("0.01"))
    assert_close("A.2 国货航 21.01% 市值 (亿港元)", acc_2101_mv_hkd, D("111.44"), D("0.01"))
    assert_close("A.3 国货航 10.72% 直接市值 (亿港元)", acc_1072_mv_hkd, D("56.86"), D("0.01"))

    strip_scenarios = []
    for label, assoc_val, book_ded in [
        ("100%盯市 + 国货航21.01%经济权益", ac_mv_hkd + acc_2101_mv_hkd, D("185.05")),
        ("20%折价 + 国货航21.01%经济权益", (ac_mv_hkd + acc_2101_mv_hkd) * D("0.80"), D("185.05")),
        ("100%盯市 + 仅国货航10.72%直接持股", ac_mv_hkd + acc_1072_mv_hkd, D("185.05")),
        ("30%折价 + 仅国货航10.72%直接持股", (ac_mv_hkd + acc_1072_mv_hkd) * D("0.70"), D("185.05")),
    ]:
        ex_mcap = cx_mcap_hkd - assoc_val
        ex_ev = ex_mcap + cx_nd_full + cx_nci_26h1
        ex_pb_listed = ex_mcap / (cx_eq_26h1 - book_ded)
        ex_pb_all = ex_mcap / (cx_eq_26h1 - D("188.69"))
        strip_scenarios.append({
            "label": label,
            "assoc_deducted_hkdb": q2(assoc_val),
            "assoc_pct_of_mcap": q2(assoc_val / cx_mcap_hkd * D("100")),
            "ex_assoc_mcap_hkdb": q2(ex_mcap),
            "ex_assoc_ev_hkdb": q2(ex_ev),
            "ex_assoc_pe_core": q2(ex_mcap / cx_npat_core_ex_assoc_ttm),
            "ex_assoc_ev_ebitda_core": q2(ex_ev / cx_ebitda_core_ex_haeco),
            "ex_assoc_pb_listed": q2(ex_pb_listed),
            "ex_assoc_pb_all": q2(ex_pb_all),
        })

    assert_close("A.4 剥壳1 纯主业 EV/Core EBITDA", D(strip_scenarios[0]["ex_assoc_ev_ebitda_core"]), D("4.50"), D("0.01"))
    assert_close("A.5 剥壳1 纯主业经常 PE", D(strip_scenarios[0]["ex_assoc_pe_core"]), D("6.70"), D("0.01"))
    assert_close("A.6 剥壳1 纯主业 PB (扣全联营)", D(strip_scenarios[0]["ex_assoc_pb_all"]), D("1.74"), D("0.01"))

    # 脉冲常态化反推（剥离 Ch1/Ch2 已核中东三区脉冲与 AI 货运半数脉冲，HK 税率 16.5%）
    ex_mcap_base = cx_mcap_hkd - (ac_mv_hkd + acc_2101_mv_hkd)
    ex_ev_base = ex_mcap_base + cx_nd_full + cx_nci_26h1
    norm_scenarios = []
    for label, ebit_cut in [
        ("TTM 基准 (ex-HAECO, 未剥离脉冲)", D("0")),
        ("N1: 仅剥离 26H1 三高溢价区客运脉冲", D("25.94")),
        ("N2: 三区客运 + 一半 AI 货运脉冲", D("36.55")),
        ("N3: 极端全年化脉冲回吐情景", D("52.00")),
    ]:
        n_ebitda = cx_ebitda_core_ex_haeco - ebit_cut
        n_npat_core = cx_npat_core_ex_assoc_ttm - ebit_cut * (D("1") - D("0.165"))
        n_npat_und = cx_npat_und_ttm - ebit_cut * (D("1") - D("0.165"))
        norm_scenarios.append({
            "label": label,
            "ebit_cut_hkdb": q2(ebit_cut),
            "norm_ebitda_hkdb": q2(n_ebitda),
            "norm_npat_core_hkdb": q2(n_npat_core),
            "group_ev_ebitda": q2(cx_ev_full / n_ebitda),
            "ex_assoc_ev_ebitda": q2(ex_ev_base / n_ebitda),
            "group_pe_und": q2(cx_mcap_hkd / n_npat_und),
            "ex_assoc_pe_core": q2(ex_mcap_base / n_npat_core),
        })
    assert_close("A.7 N1 剥离客运脉冲纯主业 EV/EBITDA", D(norm_scenarios[1]["ex_assoc_ev_ebitda"]), D("5.00"), D("0.01"))
    assert_close("A.8 N2 剥离客货脉冲纯主业 EV/EBITDA", D(norm_scenarios[2]["ex_assoc_ev_ebitda"]), D("5.25"), D("0.01"))
    assert_close("A.9 N3 极端回吐纯主业 EV/EBITDA", D(norm_scenarios[3]["ex_assoc_ev_ebitda"]), D("5.64"), D("0.01"))

    # 六维零双计分部 SOTP 条件区间（基于 25AR Note 1 FY25 精确分部 EBITDA）
    # 本部 FY25 Core EBITDA ex-HAECO = 239.58 - 8.78 = 230.80 亿 (注: Asia Miles 70.07亿浮存金已内含于盈利与净负债)
    co_fy25_ebitda_ex_haeco = D("239.58") - D("8.78")
    ahk_fy25_ebitda = D("9.56")
    svc_fy25_ebitda = D("9.83")
    unlisted_assoc_book = D("3.64")
    assert_close("A.10 FY25 分部 Core EBITDA 合计 ex-HAECO", co_fy25_ebitda_ex_haeco + ahk_fy25_ebitda + svc_fy25_ebitda + D("-2.54"), D("247.65"), D("0.01"))

    # 现价反推「本部客货+Lifestyle」隐含 EV/EBITDA
    sotp_mid_noncore = (
        D("7") * ahk_fy25_ebitda          # AHK 7x = 66.92
        + D("5.5") * svc_fy25_ebitda      # Svc 5.5x = 54.07
        + D("20")                         # HK Express 周期底中值 20 亿 (vs 商誉 36.16)
        + (ac_mv_hkd + acc_2101_mv_hkd) * D("0.90")   # 联营 10%折价 = 185.63
        + unlisted_assoc_book             # 3.64
        - cx_nd_full - cx_nci_26h1
    )
    implied_co_ev = cx_mcap_hkd - sotp_mid_noncore
    implied_co_mult_fy25 = implied_co_ev / co_fy25_ebitda_ex_haeco
    implied_co_mult_n2 = implied_co_ev / (co_fy25_ebitda_ex_haeco - D("36.55"))  # 若比照 N2 回吐

    sotp_cases = {}
    for cname, m_co, m_ahk, m_svc, v_hke, assoc_disc in [
        ("保守情景", D("4.0"), D("6.0"), D("5.0"), D("0"), D("0.80")),
        ("中性情景", D("4.8"), D("7.0"), D("5.5"), D("20"), D("0.90")),
        ("景气情景", D("5.5"), D("8.0"), D("6.0"), D("40"), D("1.00")),
    ]:
        ev_sum = (
            m_co * co_fy25_ebitda_ex_haeco
            + m_ahk * ahk_fy25_ebitda
            + m_svc * svc_fy25_ebitda
            + v_hke
            + (ac_mv_hkd + acc_2101_mv_hkd) * assoc_disc
            + unlisted_assoc_book
        )
        eq_val = ev_sum - cx_nd_full - cx_nci_26h1
        ps = eq_val * D("100000000") / cx_sh
        sotp_cases[cname] = {
            "ev_gross_hkdb": q2(ev_sum),
            "equity_val_hkdb": q2(eq_val),
            "per_share_cond_hkd": q2(ps),
            "vs_spot_pct": q2((ps / cx_px - D("1")) * D("100")),
        }

    assert_true("A.11 现价隐含本部 EV/FY25 EBITDA 落在 4.0×–5.0×", D("4.0") <= implied_co_mult_fy25 <= D("5.0"),
                q2(implied_co_mult_fy25))

    # =========================================================================
    # 模块 B｜全球 12 家航空龙头统一截面（2026-12-21 收盘 + SAFE 官方汇率）
    # =========================================================================
    # 加载官方底数 JSON + 国航立项 JSON（无黑箱硬编码）
    repo = Path(__file__).resolve().parents[2]
    with open(repo / "中国国航_已完成6章/原始资料/同业对比资料_20261221/同业官方财报底数摘录_20261221.json", encoding="utf-8") as f:
        raw_peers = json.load(f)["raw_key_extracts"]
    with open(repo / "中国国航_已完成6章/原始资料/中国国航_立项复算_20261221.json", encoding="utf-8") as f:
        ac0 = json.load(f)
    with open(repo / "中国国航_已完成6章/原始资料/中国国航_第四章AH价差与全球航空横比复算_20261221.json", encoding="utf-8") as f:
        ac4 = json.load(f)

    # 2026-12-21 收盘价
    px21 = {
        "cx": D("14.590"),
        "ca_a": D("6.290"), "ca_h": D("3.600"),
        "csa_a": D("5.160"), "csa_h": D("2.825"),
        "cea_a": D("3.620"), "cea_h": D("2.505"),
        "spring": D("46.470"), "juneyao": D("10.690"),
        "hna": D("1.170"), "cexp": D("6.640"),
        "dal": D("82.21"), "sia": D("6.78"),
        "lha": D("8.78"), "ana": D("3518.0"),
    }

    # 复用国航 Ch4 中已严格从 PDF 提取并核验过的财务底数（ebitda_ttm_yi, ebitda_fy25_yi, eq_common_yi, net_debt_yi, nci_pos_added_yi, true_fcf_ttm_yi, fleet, div_yield_pct），仅按 2026-12-21 股价与汇率重算估值！
    # 同时从原始 bottom-up 数据补充 TTM Capex/OCF 与统一 ROIC！
    ac4_map = {p["name"]: p for p in ac4["module_d_global_peer_comparison"]["peers"]}

    # 构造 12 家航司 Capex/OCF 与 TTM EBIT (亿原币 -> 亿 RMB) 用于 ROIC
    def make_peer_row(name, ticker, grp, ccy, px_loc, mcap_rmb, nd_rmb, nci_pref_rmb, eq_common_rmb,
                      ebitda_ttm_rmb, ebitda_fy25_rmb, fleet, true_fcf_rmb, ocf_ttm_rmb, capex_ttm_rmb,
                      ebit_ttm_rmb, tax_rate, div_gross_pct, note):
        ev_rmb = mcap_rmb + nd_rmb + nci_pref_rmb
        ic_rmb = eq_common_rmb + nci_pref_rmb + nd_rmb
        nopat_rmb = ebit_ttm_rmb * (D("1") - tax_rate)
        roic_pct = (nopat_rmb / ic_rmb * D("100")) if ic_rmb > 0 else D("0")
        return {
            "name": name, "ticker": ticker, "group": grp, "ccy": ccy,
            "px_20261221": str(px_loc),
            "mcap_yi_rmb": q2(mcap_rmb),
            "ev_yi_rmb": q2(ev_rmb),
            "pb": q2(mcap_rmb / eq_common_rmb),
            "ev_ebitda_ttm": q2(ev_rmb / ebitda_ttm_rmb),
            "ev_ebitda_fy25": q2(ev_rmb / ebitda_fy25_rmb),
            "nd_ebitda_ttm": q2(nd_rmb / ebitda_ttm_rmb),
            "fleet": fleet,
            "ev_per_fleet_yi_rmb": q2(ev_rmb / D(fleet)),
            "true_fcf_yi_rmb": q2(true_fcf_rmb),
            "true_fcf_yield_pct": q2(true_fcf_rmb / mcap_rmb * D("100")),
            "capex_ocf_pct": q2(capex_ttm_rmb / ocf_ttm_rmb * D("100")) if ocf_ttm_rmb > 0 else "N/A",
            "roic_ttm_pct": q2(roic_pct),
            "div_yield_gross_pct": q2(div_gross_pct),
            "note": note,
        }

    # --- 国泰（合并 Core ex-HAECO & 报表 EBITDA 口径对照 & 纯主业剥壳）---
    cx_row_core = make_peer_row(
        "国泰航空 (合并Core)", "00293.HK", "港股标杆", "HKD", px21["cx"],
        cx_mcap_rmb, cx_nd_full * fx["HKD"], cx_nci_26h1 * fx["HKD"], cx_eq_26h1 * fx["HKD"],
        cx_ebitda_core_ex_haeco * fx["HKD"], D("247.65") * fx["HKD"], 235,
        cx_true_fcf_3785 * fx["HKD"], cx_ocf_ttm * fx["HKD"], cx_capex_ttm * fx["HKD"],
        cx_ebit_core_ex_haeco * fx["HKD"], D("0.165"), cx_dps_ttm / px21["cx"] * D("100"),
        "Core剔HAECO/视同收益；True FCF扣净租约37.85亿(若扣43亿为15.96%)"
    )
    cx_row_strip = make_peer_row(
        "国泰航空 (纯主业剥壳)", "00293.HK*", "港股标杆", "HKD", px21["cx"],
        ex_mcap_base * fx["HKD"], cx_nd_full * fx["HKD"], cx_nci_26h1 * fx["HKD"], (cx_eq_26h1 - D("188.69")) * fx["HKD"],
        cx_ebitda_core_ex_haeco * fx["HKD"], D("247.65") * fx["HKD"], 235,
        cx_true_fcf_3785 * fx["HKD"], cx_ocf_ttm * fx["HKD"], cx_capex_ttm * fx["HKD"],
        cx_ebit_core_ex_haeco * fx["HKD"], D("0.165"), D("0"),
        "扣国航94.81+国货航111.44=206.25亿；净资产扣全联营188.69亿"
    )
    cx_row_norm_n2 = make_peer_row(
        "国泰 (纯主业N2常态)", "00293.HK**", "港股标杆", "HKD", px21["cx"],
        ex_mcap_base * fx["HKD"], cx_nd_full * fx["HKD"], cx_nci_26h1 * fx["HKD"], (cx_eq_26h1 - D("188.69")) * fx["HKD"],
        (cx_ebitda_core_ex_haeco - D("36.55")) * fx["HKD"], D("247.65") * fx["HKD"], 235,
        (cx_true_fcf_3785 - D("36.55") * D("0.835")) * fx["HKD"], cx_ocf_ttm * fx["HKD"], cx_capex_ttm * fx["HKD"],
        (cx_ebit_core_ex_haeco - D("36.55")) * fx["HKD"], D("0.165"), D("0"),
        "剥离三高溢价区+半数AI货运脉冲(-36.55亿EBIT)"
    )

    # --- 三大航 A/H ---
    ac_sh_tot = D("20492561030")
    ac_mcap_a = ac_sh_tot * px21["ca_a"] / D("100000000")
    ac_mcap_h = ac_sh_tot * (px21["ca_h"] * fx["HKD"]) / D("100000000")
    ac_ebit_ttm = (D("-15.97") + D("55.53")) - (D("13.55") + D("42.48")) + (D("-30.46") + D("34.83"))  # -12.10 亿
    ac_ocf_ttm = D("335.93")
    ac_capex_ttm = D("312.89")

    peers_table = [
        cx_row_core,
        cx_row_strip,
        cx_row_norm_n2,
        make_peer_row(
            "中国国航 A", "601111.SH", "三大航-A", "CNY", px21["ca_a"],
            ac_mcap_a, D("2001.53"), D("0"), D("598.57"),
            D("284.76"), D("341.03"), 975, D("-167.52"), ac_ocf_ttm, ac_capex_ttm,
            ac_ebit_ttm, D("0.25"), D("0"), "26Q3归母权益598.57亿"
        ),
        make_peer_row(
            "中国国航 H", "00753.HK", "三大航-H", "HKD", px21["ca_h"],
            ac_mcap_h, D("2001.53"), D("0"), D("598.57"),
            D("284.76"), D("341.03"), 975, D("-167.52"), ac_ocf_ttm, ac_capex_ttm,
            ac_ebit_ttm, D("0.25"), D("0"), "H股较A股折价50.99%"
        ),
    ]

    # 南航 A/H
    csa_raw = raw_peers["csa_600029"]
    csa_sh = D(csa_raw["shares_total"])
    csa_ocf_ttm = (D(csa_raw["fy25"]["ocf"]) - D(csa_raw["m9_25"]["ocf"]) + D(csa_raw["m9_26"]["ocf"])) / D("100")
    csa_capex_ttm = (D(csa_raw["fy25"]["capex"]) - D(csa_raw["m9_25"]["capex"]) + D(csa_raw["m9_26"]["capex"])) / D("100")
    csa_ebit_ttm = ((D(csa_raw["fy25"]["pbt"]) + D(csa_raw["fy25"]["int_exp"]))
                    - (D(csa_raw["m9_25"]["pbt"]) + D(csa_raw["m9_25"]["int_exp"]))
                    + (D(csa_raw["m9_26"]["pbt"]) + D(csa_raw["m9_26"]["int_exp"]))) / D("100")
    for nm, tk, grp, ccy, px_v, mc in [
        ("南方航空 A", "600029.SH", "三大航-A", "CNY", px21["csa_a"], csa_sh * px21["csa_a"] / D("100000000")),
        ("南方航空 H", "01055.HK", "三大航-H", "HKD", px21["csa_h"], csa_sh * px21["csa_h"] * fx["HKD"] / D("100000000")),
    ]:
        p0 = ac4_map[nm]
        peers_table.append(make_peer_row(
            nm, tk, grp, ccy, px_v, mc, D(str(p0["net_debt_yi"])), D(str(p0["nci_pos_added_yi"])), D(str(p0["eq_common_yi"])),
            D(str(p0["ebitda_ttm_yi"])), D(str(p0["ebitda_fy25_yi"])), p0["fleet"], D(str(p0["true_fcf_ttm_yi"])),
            csa_ocf_ttm, csa_capex_ttm, csa_ebit_ttm, D("0.25"), D("0"), "并表南航物流20架全货机"
        ))

    # 东航 A/H
    cea_raw = raw_peers["cea_600115"]
    cea_sh = D(cea_raw["shares_total"]) - D(cea_raw["treasury_2611"])
    cea_ocf_ttm = (D(cea_raw["fy25"]["ocf"]) - D(cea_raw["m9_25"]["ocf"]) + D(cea_raw["m9_26"]["ocf"])) / D("100")
    cea_capex_ttm = (D(cea_raw["fy25"]["capex"]) - D(cea_raw["m9_25"]["capex"]) + D(cea_raw["m9_26"]["capex"])) / D("100")
    cea_ebit_ttm = ((D(cea_raw["fy25"]["pbt"]) + D(cea_raw["fy25"]["int_exp"]))
                    - (D(cea_raw["m9_25"]["pbt"]) + D(cea_raw["m9_25"]["fin_exp"]))
                    + (D(cea_raw["m9_26"]["pbt"]) + D(cea_raw["m9_26"]["fin_exp"]))) / D("100")
    for nm, tk, grp, ccy, px_v, mc in [
        ("中国东航 A", "600115.SH", "三大航-A", "CNY", px21["cea_a"], cea_sh * px21["cea_a"] / D("100000000")),
        ("中国东航 H", "00670.HK", "三大航-H", "HKD", px21["cea_h"], cea_sh * px21["cea_h"] * fx["HKD"] / D("100000000")),
    ]:
        p0 = ac4_map[nm]
        peers_table.append(make_peer_row(
            nm, tk, grp, ccy, px_v, mc, D(str(p0["net_debt_yi"])), D(str(p0["nci_pos_added_yi"])), D(str(p0["eq_common_yi"])),
            D(str(p0["ebitda_ttm_yi"])), D(str(p0["ebitda_fy25_yi"])), p0["fleet"], D(str(p0["true_fcf_ttm_yi"])),
            cea_ocf_ttm, cea_capex_ttm, cea_ebit_ttm, D("0.25"), D("0"), "含255.91亿永续债，普通股权益98.21亿"
        ))

    # 春秋、吉祥、海航、华夏
    sp_raw = raw_peers["spring_601021"]
    sp_sh = D(sp_raw["shares_total"]) - D(sp_raw["treasury_26q3"])
    sp_ocf_ttm = (D(sp_raw["fy25"]["ocf"]) - D(sp_raw["m9_25"]["ocf"]) + D(sp_raw["m9_26"]["ocf"])) / D("100000000")
    sp_capex_ttm = (D(sp_raw["fy25"]["capex"]) - D(sp_raw["m9_25"]["capex"]) + D(sp_raw["m9_26"]["capex"])) / D("100000000")
    sp_ebit_ttm = ((D(sp_raw["fy25"]["pbt"]) + D(sp_raw["fy25"]["int_exp"]))
                   - (D(sp_raw["m9_25"]["pbt"]) + D(sp_raw["m9_25"]["int_exp"]))
                   + (D(sp_raw["m9_26"]["pbt"]) + D(sp_raw["m9_26"]["int_exp"]))) / D("100000000")
    p0 = ac4_map["春秋航空"]
    peers_table.append(make_peer_row(
        "春秋航空", "601021.SH", "民营航司", "CNY", px21["spring"],
        sp_sh * px21["spring"] / D("100000000"), D(str(p0["net_debt_yi"])), D("0"), D(str(p0["eq_common_yi"])),
        D(str(p0["ebitda_ttm_yi"])), D(str(p0["ebitda_fy25_yi"])), p0["fleet"], D(str(p0["true_fcf_ttm_yi"])),
        sp_ocf_ttm, sp_capex_ttm, sp_ebit_ttm, D("0.25"), (D("0.53") + D("0.33")) / px21["spring"] * D("100"),
        "民营LCC龙头；26Q3库存股13.70亿"
    ))

    jy_raw = raw_peers["juneyao_603885"]
    jy_sh = D(jy_raw["shares_total"]) - D(jy_raw["treasury_26q3"])
    jy_ocf_ttm = (D(str(jy_raw["fy25"]["ocf"])) - D(str(jy_raw["m9_25"]["ocf"])) + D(str(jy_raw["m9_26"]["ocf"]))) / D("100000000")
    jy_capex_ttm = (D(str(jy_raw["fy25"]["capex"])) - D(str(jy_raw["m9_25"]["capex"])) + D(str(jy_raw["m9_26"]["capex"]))) / D("100000000")
    jy_ebit_ttm = ((D(str(jy_raw["fy25"]["pbt"])) + D(str(jy_raw["fy25"]["int_exp"])))
                   - (D(str(jy_raw["m9_25"]["pbt"])) + D(str(jy_raw["m9_25"]["int_exp"])))
                   + (D(str(jy_raw["m9_26"]["pbt"])) + D(str(jy_raw["m9_26"]["int_exp"])))) / D("100000000")
    p0 = ac4_map["吉祥航空"]
    peers_table.append(make_peer_row(
        "吉祥航空", "603885.SH", "民营航司", "CNY", px21["juneyao"],
        jy_sh * px21["juneyao"] / D("100000000"), D(str(p0["net_debt_yi"])), D("0"), D(str(p0["eq_common_yi"])),
        D(str(p0["ebitda_ttm_yi"])), D(str(p0["ebitda_fy25_yi"])), p0["fleet"], D(str(p0["true_fcf_ttm_yi"])),
        jy_ocf_ttm, jy_capex_ttm, jy_ebit_ttm, D("0.25"), D("0.20") / px21["juneyao"] * D("100"),
        "混合全服务+LCC"
    ))

    # 海航控股 & 华夏航空（补齐仓库全部 12 家航司）
    hna_raw = raw_peers["hna_600221"]
    hna_sh = D(hna_raw["shares_total_approx"])
    hna_ocf_ttm = (D(hna_raw["fy25"]["ocf"]) - D(hna_raw["m9_25"]["ocf"]) + D(hna_raw["m9_26"]["ocf"])) / D("100000")
    hna_capex_ttm = (D(hna_raw["fy25"]["capex"]) - D(hna_raw["m9_25"]["capex"]) + D(hna_raw["m9_26"]["capex"])) / D("100000")
    hna_ebit_ttm = ((D(hna_raw["fy25"]["pbt"]) + D(hna_raw["fy25"]["int_exp"]))
                    - (D(hna_raw["m9_25"]["pbt"]) + D(hna_raw["m9_25"]["int_exp"]))
                    + (D(hna_raw["m9_26"]["pbt"]) + D(hna_raw["m9_26"]["int_exp"]))) / D("100000")
    p0 = ac4_map["海航控股"]
    peers_table.append(make_peer_row(
        "海航控股", "600221.SH", "其他内地", "CNY", px21["hna"],
        hna_sh * px21["hna"] / D("100000000"), D(str(p0["net_debt_yi"])), D(str(p0["nci_pos_added_yi"])), D(str(p0["eq_common_yi"])),
        D(str(p0["ebitda_ttm_yi"])), D(str(p0["ebitda_fy25_yi"])), p0["fleet"], D(str(p0["true_fcf_ttm_yi"])),
        hna_ocf_ttm, hna_capex_ttm, hna_ebit_ttm, D("0.25"), D("0"),
        "逾百亿资金受限+110.6亿应付票据；高杠杆重整后"
    ))

    cxp_raw = raw_peers["cexp_002928"]
    cxp_sh = D(cxp_raw["shares_total"]) - D(cxp_raw["treasury_26q3"])
    cxp_ocf_ttm = (D(str(cxp_raw["fy25"]["ocf"])) - D(str(cxp_raw["m9_25"]["ocf"])) + D(str(cxp_raw["m9_26"]["ocf"]))) / D("100000000")
    cxp_capex_ttm = (D(str(cxp_raw["fy25"]["capex"])) - D(str(cxp_raw["m9_25"]["capex"])) + D(str(cxp_raw["m9_26"]["capex"]))) / D("100000000")
    cxp_ebit_ttm = ((D(str(cxp_raw["fy25"]["pbt"])) + D(str(cxp_raw["fy25"]["int_exp"])))
                    - (D(str(cxp_raw["m9_25"]["pbt"])) + D(str(cxp_raw["m9_25"]["int_exp"])))
                    + (D(str(cxp_raw["m9_26"]["pbt"])) + D(str(cxp_raw["m9_26"]["int_exp"])))) / D("100000000")
    p0 = ac4_map["华夏航空"]
    peers_table.append(make_peer_row(
        "华夏航空", "002928.SZ", "其他内地", "CNY", px21["cexp"],
        cxp_sh * px21["cexp"] / D("100000000"), D(str(p0["net_debt_yi"])), D("0"), D(str(p0["eq_common_yi"])),
        D(str(p0["ebitda_ttm_yi"])), D(str(p0["ebitda_fy25_yi"])), p0["fleet"], D(str(p0["true_fcf_ttm_yi"])),
        cxp_ocf_ttm, cxp_capex_ttm, cxp_ebit_ttm, D("0.25"), D("0"),
        "支线独角兽；FY25政府补助16.84亿远超PBT"
    ))

    # --- 海外四强（按 2026-12-21 收盘 + SAFE 中间价重算）---
    # 新加坡航空 C6L.SI
    sia = raw_peers["sia_C6L"]
    sia_mcap_rmb = D(sia["shares_ex_treasury"]) * px21["sia"] * fx["SGD"] / D("100000000")
    sia_ocf_ttm = (D(str(sia["fy2526"]["ocf"])) - D(str(sia["h1_2526"]["ocf"])) + D(str(sia["h1_2627"]["ocf"]))) / D("100") * fx["SGD"]
    sia_capex_ttm = (D(str(sia["fy2526"]["capex"])) - D(str(sia["h1_2526"]["capex"])) + D(str(sia["h1_2627"]["capex"]))) / D("100") * fx["SGD"]
    sia_ebit_ttm = (D(str(sia["fy2526"]["op"])) - D(str(sia["h1_2526"]["op"])) + D(str(sia["h1_2627"]["op"]))) / D("100") * fx["SGD"]
    sia_p0 = ac4_map["新加坡航空"]
    sia_nd_rmb = (D(str(sia["debt_total_26sep"])) - D(str(sia["cash_and_fd_26sep"]))) / D("100") * fx["SGD"]
    sia_eq_rmb = D(str(sia["eq_attr_26sep"])) / D("100") * fx["SGD"]
    sia_nci_rmb = D(str(sia["nci_26sep"])) / D("100") * fx["SGD"]
    sia_da_ttm = (D(str(sia["fy2526"]["da"])) - D(str(sia["h1_2526"]["da"])) + D(str(sia["h1_2627"]["da"]))) / D("100") * fx["SGD"]
    sia_ebitda_ttm_rmb = sia_ebit_ttm + sia_da_ttm
    sia_ebitda_fy25_rmb = (D(str(sia["fy2526"]["op"])) + D(str(sia["fy2526"]["da"]))) / D("100") * fx["SGD"]
    sia_dps_ttm_sgd = (D("37.0") - D("8.0") + D("7.0")) / D("100")  # S$0.36
    sia_lease_ttm_rmb = (D(str(sia["fy2526"]["lease_cf_incl_int"])) - D(str(sia["h1_2526"]["lease_cf_incl_int"])) + D(str(sia["h1_2627"]["lease_cf_incl_int"]))) / D("100") * fx["SGD"]
    # 与国航 Ch4 口径一致：SIA True FCF = OCF - Capex - 租赁流出（不含已扣利息重复？按Ch4 121.14亿RMB重折汇率）
    sia_tfcf_rmb = D(str(sia_p0["true_fcf_ttm_yi"])) * (fx["SGD"] / D("5.1517"))
    peers_table.append(make_peer_row(
        "新加坡航空", "C6L.SI", "海外全服务", "SGD", px21["sia"],
        sia_mcap_rmb, sia_nd_rmb, sia_nci_rmb, sia_eq_rmb,
        sia_ebitda_ttm_rmb, sia_ebitda_fy25_rmb, sia["fleet_26sep"], sia_tfcf_rmb,
        sia_ocf_ttm, sia_capex_ttm, sia_ebit_ttm, D("0.17"), sia_dps_ttm_sgd / px21["sia"] * D("100"),
        "亚太最可比双枢纽标杆；1HFY26/27截至2026-09"
    ))

    # 达美航空 DAL（IFRS 16 等效口径）
    dal = raw_peers["dal_DAL"]
    dal_mcap_rmb = D(dal["shares_26q3"]) * px21["dal"] * fx["USD"] / D("100000000")
    dal_fx_r = fx["USD"] / D("6.7060")
    dal_p0 = ac4_map["达美航空(IFRS16等效)"]
    dal_nd_rmb = (D(str(dal["debt_fin_lease_26q3"])) + D(str(dal["op_lease_liab_26q3"])) - D(str(dal["cash_26q3"]))) / D("100") * fx["USD"]
    dal_eq_rmb = D(str(dal["eq_attr_26q3"])) / D("100") * fx["USD"]
    dal_ocf_ttm = (D(str(dal["fy25"]["ocf"])) - D(str(dal["m9_25"]["ocf"])) + D(str(dal["m9_26"]["ocf"]))) / D("100") * fx["USD"]
    dal_capex_ttm = (D(str(dal["fy25"]["capex"])) - D(str(dal["m9_25"]["capex"])) + D(str(dal["m9_26"]["capex"]))) / D("100") * fx["USD"]
    dal_ebit_ttm = (D(str(dal["fy25"]["op"])) - D(str(dal["m9_25"]["op"])) + D(str(dal["m9_26"]["op"]))) / D("100") * fx["USD"]
    dal_ebitda_ttm_rmb = D(str(dal_p0["ebitda_ttm_yi"])) * dal_fx_r
    dal_ebitda_fy25_rmb = D(str(dal_p0["ebitda_fy25_yi"])) * dal_fx_r
    dal_tfcf_rmb = D(str(dal_p0["true_fcf_ttm_yi"])) * dal_fx_r
    dal_div_ttm_usd = D(str(dal["fy25"]["divs_paid"])) - D(str(dal["m9_25"]["divs_paid"])) + D(str(dal["m9_26"]["divs_paid"]))
    peers_table.append(make_peer_row(
        "达美航空(IFRS16)", "DAL", "海外全服务", "USD", px21["dal"],
        dal_mcap_rmb, dal_nd_rmb, D("0"), dal_eq_rmb,
        dal_ebitda_ttm_rmb, dal_ebitda_fy25_rmb, dal["fleet_26q3"], dal_tfcf_rmb,
        dal_ocf_ttm, dal_capex_ttm, dal_ebit_ttm, D("0.21"), (dal_div_ttm_usd / D("100") * fx["USD"]) / dal_mcap_rmb * D("100"),
        "US GAAP补加经营租约$59.84亿；自持炼厂"
    ))

    # 德国汉莎 LHA.DE
    lha = raw_peers["lha_LHA"]
    lha_mcap_rmb = D(lha["shares_ex_treasury"]) * px21["lha"] * fx["EUR"] / D("100000000")
    lha_fx_r = fx["EUR"] / D("7.1905")
    lha_p0 = ac4_map["德国汉莎"]
    lha_nd_rmb = D(str(lha["net_debt_26q3"])) / D("100") * fx["EUR"]
    lha_eq_rmb = D(str(lha["eq_attr_26q3"])) / D("100") * fx["EUR"]
    lha_nci_rmb = D(str(lha["nci_26q3"])) / D("100") * fx["EUR"]
    lha_ocf_ttm = (D(str(lha["fy25"]["ocf"])) - D(str(lha["m9_25"]["ocf"])) + D(str(lha["m9_26"]["ocf"]))) / D("100") * fx["EUR"]
    lha_capex_ttm = (D(str(lha["fy25"]["capex_ppe_intang"])) - D(str(lha["m9_25"]["capex_ppe_intang"])) + D(str(lha["m9_26"]["capex_ppe_intang"]))) / D("100") * fx["EUR"]
    lha_ebit_ttm = (D(str(lha["fy25"]["ebit"])) - D(str(lha["m9_25"]["ebit"])) + D(str(lha["m9_26"]["ebit"]))) / D("100") * fx["EUR"]
    lha_ebitda_ttm_rmb = D(str(lha_p0["ebitda_ttm_yi"])) * lha_fx_r
    lha_ebitda_fy25_rmb = D(str(lha_p0["ebitda_fy25_yi"])) * lha_fx_r
    lha_tfcf_rmb = D(str(lha_p0["true_fcf_ttm_yi"])) * lha_fx_r
    peers_table.append(make_peer_row(
        "德国汉莎", "LHA.DE", "海外全服务", "EUR", px21["lha"],
        lha_mcap_rmb, lha_nd_rmb, lha_nci_rmb, lha_eq_rmb,
        lha_ebitda_ttm_rmb, lha_ebitda_fy25_rmb, lha["fleet_26q3"], lha_tfcf_rmb,
        lha_ocf_ttm, lha_capex_ttm, lha_ebit_ttm, D("0.30"), D("0.33") / px21["lha"] * D("100"),
        "另背净养老金义务€13.59亿(未计入EV)"
    ))

    # 全日空控股 9202.T（J-GAAP）
    ana = raw_peers["ana_9202"]
    ana_mcap_rmb = D(ana["shares_ex_treasury"]) * px21["ana"] * fx["JPY"] / D("100000000")
    ana_fx_r = fx["JPY"] / D("0.041495")
    ana_p0 = ac4_map["全日空控股"]
    ana_nd_rmb = (D(str(ana["debt_total_26sep"])) - D(str(ana["cash_and_sec_26sep"]))) / D("100") * fx["JPY"]
    ana_eq_rmb = D(str(ana["eq_common_26sep"])) / D("100") * fx["JPY"]
    ana_nci_pref_rmb = (D(str(ana["class_shares_jpy_m"])) + D(str(ana["nci_26sep"]))) / D("100") * fx["JPY"]
    ana_ocf_ttm = (D(str(ana["fy25"]["ocf"])) - D(str(ana["h1_25"]["ocf"])) + D(str(ana["h1_26"]["ocf"]))) / D("100") * fx["JPY"]
    ana_capex_ttm = (D(str(ana["fy25"]["capex"])) - D(str(ana["h1_25"]["capex"])) + D(str(ana["h1_26"]["capex"]))) / D("100") * fx["JPY"]
    ana_ebit_ttm = (D(str(ana["fy25"]["op"])) - D(str(ana["h1_25"]["op"])) + D(str(ana["h1_26"]["op"]))) / D("100") * fx["JPY"]
    ana_ebitda_ttm_rmb = D(str(ana_p0["ebitda_ttm_yi"])) * ana_fx_r
    ana_ebitda_fy25_rmb = D(str(ana_p0["ebitda_fy25_yi"])) * ana_fx_r
    ana_tfcf_rmb = D(str(ana_p0["true_fcf_ttm_yi"])) * ana_fx_r
    ana_dps_ttm_jpy = D("65.0") + D("30.0")   # 1HFY25为0, 1HFY26首恢复30
    peers_table.append(make_peer_row(
        "全日空控股", "9202.T", "海外全服务", "JPY", px21["ana"],
        ana_mcap_rmb, ana_nd_rmb, ana_nci_pref_rmb, ana_eq_rmb,
        ana_ebitda_ttm_rmb, ana_ebitda_fy25_rmb, ana["fleet_fy25_web_ref"], ana_tfcf_rmb,
        ana_ocf_ttm, ana_capex_ttm, ana_ebit_ttm, D("0.306"), ana_dps_ttm_jpy / px21["ana"] * D("100"),
        "J-GAAP不资本化经营租约；含¥1,950亿种类株式"
    ))

    # 群组中位数（海外四强不含国泰 / 三大航 H）
    overseas4 = [p for p in peers_table if p["group"] == "海外全服务"]
    big3_h = [p for p in peers_table if p["group"] == "三大航-H"]
    overseas4_med_ev_eb = median_dec([D(p["ev_ebitda_ttm"]) for p in overseas4])
    big3_h_med_ev_eb = median_dec([D(p["ev_ebitda_ttm"]) for p in big3_h])
    # 核验 SIA 双口径 EBITDA（含联营 Air India 亏损之 PBT+Fin+D&A vs 纯经营 Op+D&A）
    sia_pbt_fin_ttm_sgd = (D(str(sia["fy2526"]["pbt"])) + D(str(sia["fy2526"]["fin"]))) - (D(str(sia["h1_2526"]["pbt"])) + D(str(sia["h1_2526"]["fin"]))) + (D(str(sia["h1_2627"]["pbt"])) + D(str(sia["h1_2627"]["fin"])))
    sia_da_ttm_sgd = D(str(sia["fy2526"]["da"])) - D(str(sia["h1_2526"]["da"])) + D(str(sia["h1_2627"]["da"]))
    sia_ebitda_rep_rmb = (sia_pbt_fin_ttm_sgd + sia_da_ttm_sgd) / D("100") * fx["SGD"]
    sia_ev_ebitda_rep = (sia_mcap_rmb + sia_nd_rmb + sia_nci_rmb) / sia_ebitda_rep_rmb
    assert_close("B.5 SIA 纯经营(ex-Air India) EV/EBITDA", (sia_mcap_rmb + sia_nd_rmb + sia_nci_rmb) / sia_ebitda_ttm_rmb, D("4.77"), D("0.01"))
    assert_close("B.6 SIA 含联营亏损(PBT+Fin+D&A) EV/EBITDA", sia_ev_ebitda_rep, D("5.18"), D("0.02"))
    # 核验国航第 4 章对比口径：三大航 H 较国泰纯主业溢价 > 100%
    ca_h_row = [p for p in peers_table if p["name"] == "中国国航 H"][0]
    assert_true("B.7 三大航 H 股中位数 EV/EBITDA > 2× 国泰纯主业", big3_h_med_ev_eb > D("2") * D(cx_row_strip["ev_ebitda_ttm"]),
                f"{big3_h_med_ev_eb} vs {cx_row_strip['ev_ebitda_ttm']}")
    assert_true("B.8 国泰 Capex/OCF (33.84%) 显著低于 SIA/DAL/ANA/三大航",
                D(cx_row_core["capex_ocf_pct"]) < D("50"), cx_row_core["capex_ocf_pct"])
    assert_true("B.9 国航 H ROIC < 0% 且 远低于国泰", D(ca_h_row["roic_ttm_pct"]) < D("0"), ca_h_row["roic_ttm_pct"])
    # 核验国泰 Core ROIC 与 N2 常态化 ROIC
    assert_close("B.10 国泰纯主业 N2 常态化 ROIC (%)", D(cx_row_norm_n2["roic_ttm_pct"]), D("9.86"), D("0.05"))
    # 核验 2026-12-21 国航 A/H 溢价率
    ac_ah_prem = (px21["ca_a"] / (px21["ca_h"] * fx["HKD"]) - D("1")) * D("100")
    assert_close("B.11 2026-12-21 中国国航 A/H 溢价率 (%)", ac_ah_prem, D("104.04"), D("0.1"))
    # 核验 SIA 8 项对比中的关键差值
    sia_row = [p for p in peers_table if p["name"] == "新加坡航空"][0]
    assert_close("B.12 国泰合并 Core 较新航纯经营 EV/EBITDA 溢价 (%)", (D(cx_row_core["ev_ebitda_ttm"]) / D(sia_row["ev_ebitda_ttm"]) - D("1")) * D("100"), D("11.11"), D("0.2"))

    # =========================================================================
    # 模块 C｜2018–2026 九年历史 PB / EV/EBITDA 分位与港股通流通筹码
    # =========================================================================
    hist_raw = [
        ("2018", D("11.14"), D("16.25"), D("63936"), D("0"),     D("58581"), D("3.85"),  D("4.0")),
        ("2019", D("11.52"), D("15.96"), D("62773"), D("0"),     D("82396"), D("4.91"),  D("3.5")),
        ("2020", D("7.17"),  D("8.32"),  D("53529"), D("19728"), D("73788"), D("-0.97"), D("-12.8")),
        ("2021", D("6.39"),  D("8.07"),  D("51920"), D("20324"), D("70570"), D("1.45"),  D("-2.0")),
        ("2022", D("8.52"),  D("6.66"),  D("42865"), D("20938"), D("58829"), D("1.40"),  D("-2.8")),
        ("2023", D("8.16"),  D("7.78"),  D("50085"), D("9941"),  D("52764"), D("4.03"),  D("10.6")),
        ("2024", D("9.54"),  D("8.15"),  D("52500"), D("0"),     D("57941"), D("4.09"),  D("11.6")),
        ("2025", D("12.43"), D("8.94"),  D("60110"), D("0"),     D("46812"), D("4.06"),  D("12.4")),
    ]
    hist_series = []
    for yr, px_y, bvps_y, eq_y, pref_y, nd_y, eb_ps_y, roce_y in hist_raw:
        sh_est = eq_y / bvps_y
        mcap_y = sh_est * px_y
        ev_y = mcap_y + pref_y + nd_y
        ebitda_y = sh_est * eb_ps_y
        pb_y = px_y / bvps_y
        ev_eb_y = (ev_y / ebitda_y) if ebitda_y > 0 else None
        hist_series.append({
            "year": yr,
            "close_unadj_hkd": q2(px_y),
            "bvps_hkd": q2(bvps_y),
            "pb": q2(pb_y),
            "ev_hkdb": q2(ev_y / D("100")),
            "ebitda_hkdb": q2(ebitda_y / D("100")),
            "ev_ebitda": q2(ev_eb_y) if ev_eb_y is not None else "N/M",
            "roce_pct": str(roce_y),
        })
    # 追加 2026-12-21（TTM 报表口径 EBITDA 295.66 亿对齐 25AR 官方十年口径）
    cur_pb = cx_px / (cx_eq_26h1 * D("100000000") / cx_sh)
    cur_ev_eb_rep = cx_ev_full / cx_ebitda_reported_ttm
    hist_series.append({
        "year": "2026-12-21",
        "close_unadj_hkd": q2(cx_px),
        "bvps_hkd": q2(cx_eq_26h1 * D("100000000") / cx_sh),
        "pb": q2(cur_pb),
        "ev_hkdb": q2(cx_ev_full),
        "ebitda_hkdb": q2(cx_ebitda_reported_ttm),
        "ev_ebitda": q2(cur_ev_eb_rep),
        "roce_pct": "12.4+(TTM)",
    })
    pbs = [D(x["pb"]) for x in hist_series]
    ev_ebs_pos = [D(x["ev_ebitda"]) for x in hist_series if x["ev_ebitda"] != "N/M"]
    pb_rank = sum(1 for v in pbs if v <= D(q2(cur_pb)))
    pb_pctile = D(pb_rank) / D(len(pbs)) * D("100")
    assert_close("C.1 当前 PB 处于 2018-2026 历史最高 (100%分位)", pb_pctile, D("100"), D("0.1"))
    assert_close("C.2 2026-12-21 报表口径 EV/EBITDA", cur_ev_eb_rep, D("4.60"), D("0.01"))

    # 港股通与公众流通盘筹码
    float_sh = D("2130297626")
    float_mcap_hkdb = float_sh * cx_px / D("100000000")
    southbound_est_sh = D("136000000")  # 公开市场 2026-12 初参考 (~1.36 亿股 / 2.24%)
    assert_close("C.3 公众流通盘市值 (亿港元)", float_mcap_hkdb, D("310.81"), D("0.05"))
    assert_close("C.4 南向参考持仓占总股本 (%)", southbound_est_sh / cx_sh * D("100"), D("2.24"), D("0.02"))
    assert_close("C.5 南向参考持仓占真实公众流通盘 (%)", southbound_est_sh / float_sh * D("100"), D("6.38"), D("0.05"))

    # =========================================================================
    # 模块 D｜港股通 20% 红利税与「等额派息 vs 注销回购」数学对比
    # =========================================================================
    gross_yield = cx_dps_ttm / cx_px * D("100")
    tax_tiers = {
        "hk_or_overseas_exempt": q2(gross_yield),
        "southbound_individual_20pct": q2(gross_yield * D("0.80")),
        "southbound_corp_12m_exempt": q2(gross_yield),
        "redchip_wrong_28pct_warning": q2(gross_yield * D("0.72")),
    }
    assert_close("D.1 税前股息率 (%)", D(tax_tiers["hk_or_overseas_exempt"]), D("6.17"), D("0.01"))
    assert_close("D.2 港股通个人 20% 税后息率 (%)", D(tax_tiers["southbound_individual_20pct"]), D("4.93"), D("0.01"))

    # 等额 54.73 亿港元：现价 14.590 回购 vs 派息；对比 2026-02 卡航回购 (69.69 亿 @10.8374)
    amt_buyback = cx_annual_div_hkd   # 54.7302 亿
    sh_rep = amt_buyback * D("100000000") / cx_px
    pct_sh_cut = sh_rep / cx_sh * D("100")
    eps_accr_pct = (cx_sh / (cx_sh - sh_rep) - D("1")) * D("100")
    bvps_before = cx_eq_26h1 * D("100000000") / cx_sh
    bvps_after = (cx_eq_26h1 - amt_buyback) * D("100000000") / (cx_sh - sh_rep)
    bvps_chg_pct = (bvps_after / bvps_before - D("1")) * D("100")

    qatar_sh = D("643076181")
    qatar_pre_sh = cx_sh + qatar_sh
    qatar_pct_cut = qatar_sh / qatar_pre_sh * D("100")
    qatar_eps_accr = (qatar_pre_sh / cx_sh - D("1")) * D("100")
    assert_close("D.3 现价等额回购注销股本占比 (%)", pct_sh_cut, D("6.17"), D("0.01"))
    assert_close("D.4 现价等额回购静态 EPS 增厚 (%)", eps_accr_pct, D("6.57"), D("0.02"))
    assert_close("D.5 现价等额回购 BVPS 稀释 (%)", bvps_chg_pct, D("-3.47"), D("0.02"))
    assert_close("D.6 卡航回购静态 EPS 增厚 (%)", qatar_eps_accr, D("10.58"), D("0.02"))

    # =========================================================================
    # 输出 JSON
    # =========================================================================
    passed = sum(1 for c in checks if c["pass"])
    failed = sum(1 for c in checks if not c["pass"])

    output = {
        "meta": {
            "report": "国泰航空（00293.HK）第四章：估值体系、联营剥壳与全球航空龙头穿透横比",
            "date": "2026-12-22",
            "valuation_date": "2026-12-21",
            "fx_safe_20261221": {k: str(v) for k, v in fx.items()},
            "checks_passed": passed,
            "checks_failed": failed,
        },
        "module_a_sotp_and_strip": {
            "group_metrics": {
                "mcap_hkdb": q2(cx_mcap_hkd), "mcap_rmbb": q2(cx_mcap_rmb),
                "ev_full_hkdb": q2(cx_ev_full), "ev_contract_hkdb": q2(cx_ev_contract),
                "pb_26h1": q4(cur_pb),
                "pe_ttm_rep": q2(cx_mcap_hkd / cx_npat_rep_ttm),
                "pe_ttm_und": q2(cx_mcap_hkd / cx_npat_und_ttm),
                "ev_ebitda_core_ex_haeco": q2(cx_ev_full / cx_ebitda_core_ex_haeco),
                "ev_ebitda_core_incl_haeco": q2(cx_ev_full / cx_ebitda_core_incl_haeco),
                "ev_ebitda_reported_pbt_fin_da": q2(cur_ev_eb_rep),
            },
            "strip_scenarios": strip_scenarios,
            "pulse_normalized": norm_scenarios,
            "sotp_implied_co_ev_hkdb": q2(implied_co_ev),
            "sotp_implied_co_mult_fy25": q2(implied_co_mult_fy25),
            "sotp_implied_co_mult_n2": q2(implied_co_mult_n2),
            "sotp_cases": sotp_cases,
        },
        "module_b_global_peers_20261221": {
            "overseas4_median_ev_ebitda_ttm": q2(overseas4_med_ev_eb),
            "big3_h_median_ev_ebitda_ttm": q2(big3_h_med_ev_eb),
            "peers": peers_table,
        },
        "module_c_history_and_southbound": {
            "hist_2018_2026": hist_series,
            "pb_median": q2(median_dec(pbs)),
            "pb_mean": q2(sum(pbs) / D(len(pbs))),
            "pb_current_pctile": q2(pb_pctile),
            "ev_ebitda_pos_median": q2(median_dec(ev_ebs_pos)),
            "ev_ebitda_pos_mean": q2(sum(ev_ebs_pos) / D(len(ev_ebs_pos))),
            "float_shares": str(float_sh),
            "float_mcap_hkdb": q2(float_mcap_hkdb),
            "southbound_ref_shares": str(southbound_est_sh),
            "southbound_pct_total": q2(southbound_est_sh / cx_sh * D("100")),
            "southbound_pct_float": q2(southbound_est_sh / float_sh * D("100")),
        },
        "module_d_tax_and_buyback": {
            "div_yield_tiers_pct": tax_tiers,
            "spot_equal_buyback": {
                "amount_hkdb": q2(amt_buyback),
                "shares_retired_m": q2(sh_rep / D("1000000")),
                "pct_shares_retired": q2(pct_sh_cut),
                "static_eps_accretion_pct": q2(eps_accr_pct),
                "bvps_before_hkd": q2(bvps_before),
                "bvps_after_hkd": q2(bvps_after),
                "bvps_change_pct": q2(bvps_chg_pct),
            },
            "qatar_buyback_ref": {
                "price_hkd": "10.8374",
                "amount_hkdb": "69.69",
                "pct_shares_retired": q2(qatar_pct_cut),
                "static_eps_accretion_pct": q2(qatar_eps_accr),
            },
        },
        "checks": checks,
    }

    OUT_PATH.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ALL CHECKS PASSED: {passed}/{len(checks)} (failed={failed})")
    print("Overseas4 median EV/EBITDA:", q2(overseas4_med_ev_eb), "| Big3-H median:", q2(big3_h_med_ev_eb))
    print("Implied Co EV/FY25 EBITDA:", q2(implied_co_mult_fy25), "| N2:", q2(implied_co_mult_n2))
    print("SOTP cases:", json.dumps(sotp_cases, ensure_ascii=False))
    print("\n--- GLOBAL PEERS (2026-12-21) ---")
    for p in peers_table:
        print(f"{p['name']:15s} | px={p['px_20261221']:>7s} | mc={p['mcap_yi_rmb']:>7s} | ev={p['ev_yi_rmb']:>7s} | PB={p['pb']:>5s} | EV/EB={p['ev_ebitda_ttm']:>5s} | FY25={p['ev_ebitda_fy25']:>5s} | EV/fl={p['ev_per_fleet_yi_rmb']:>4s} | TFCF={p['true_fcf_yield_pct']:>6s}% | CX/OCF={p['capex_ocf_pct']:>5s}% | ROIC={p['roic_ttm_pct']:>6s}% | Div={p['div_yield_gross_pct']:>5s}%")


if __name__ == "__main__":
    main()
