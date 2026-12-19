#!/usr/bin/env python3
"""
天坛生物 (600161.SH) 第四章独立 28 位精度 Decimal 复算与对账脚本
研究主题: 估值体系、11.11 元现价反推、2021-2026 PIT 历史估值带、国内外血制品龙头穿透横比及筹码信用盘审计
输出: research/AH-Share-Investment-Research/天坛生物/原始资料/天坛生物_估值反推与国内外同业横比复算_20261219.json

合规红线:
- 严禁引用任何外部私有仓路径；仅读取本子模块内部合法路径。
- 严格区分已核原件、原件勾稽还原、条件测算与待核缺口；不设目标价、不分配主观概率。
"""

from __future__ import annotations

import json
import math
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

getcontext().prec = 28

ROOT = Path(__file__).resolve().parent
SETUP_JSON = ROOT / "天坛生物_立项复算_20261218.json"
CH1_JSON = ROOT / "天坛生物_业务全景采浆网络与税改周期复算_20261218.json"
CH2_JSON = ROOT / "天坛生物_三大基地产能新品管线与吨浆产值复算_20261218.json"
CH3_JSON = ROOT / "天坛生物_双层股权减值边界与归母FCFE复算_20261218.json"
HUALAN_JSON = ROOT.parent.parent / "华兰生物" / "原始资料" / "华兰生物_立项复算_20261218.json"
PEER_DIR = ROOT / "同业与估值资料_20261219"
OUT_JSON = ROOT / "天坛生物_估值反推与国内外同业横比复算_20261219.json"

YI = Decimal("100000000")
WAN = Decimal("10000")
M = Decimal("1000000")


def D(val: Any) -> Decimal:
    return Decimal(str(val))


def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def q4(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


checks: List[Dict[str, Any]] = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = Decimal("0.01")) -> None:
    diff = abs(lhs - rhs)
    ok = diff <= tol
    checks.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: lhs={lhs} vs rhs={rhs}, diff={diff} > tol={tol}")


def check_true(name: str, cond: bool, detail: str = "") -> None:
    checks.append({
        "name": name,
        "detail": detail,
        "passed": bool(cond),
    })
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")


def percentile_stats(vals: List[Decimal], cur: Decimal) -> Dict[str, Any]:
    s = sorted(vals)
    n = len(s)
    assert n > 0

    def pct(p: float) -> Decimal:
        idx = p * (n - 1)
        lo = int(math.floor(idx))
        hi = int(math.ceil(idx))
        if lo == hi:
            return s[lo]
        frac = D(str(idx - lo))
        return s[lo] + (s[hi] - s[lo]) * frac

    mean_v = sum(s) / D(n)
    below = sum(1 for v in s if v <= cur)
    cur_pct = D(below) / D(n) * D("100")
    return {
        "n": n,
        "min": str(q2(s[0])),
        "p10": str(q2(pct(0.10))),
        "p25": str(q2(pct(0.25))),
        "median": str(q2(pct(0.50))),
        "mean": str(q2(mean_v)),
        "p75": str(q2(pct(0.75))),
        "p90": str(q2(pct(0.90))),
        "max": str(q2(s[-1])),
        "current": str(q2(cur)),
        "current_percentile_pct": str(q2(cur_pct)),
    }


def solve_irr(cashflows: List[Decimal]) -> Decimal:
    """二分法求解年化 IRR（支持任意精确 cashflows）。"""
    def npv(r: Decimal) -> Decimal:
        total = Decimal("0")
        for t, cf in enumerate(cashflows):
            total += cf / ((Decimal("1") + r) ** t)
        return total

    lo = Decimal("-0.90")
    hi = Decimal("2.00")
    nlo = npv(lo)
    for _ in range(120):
        mid = (lo + hi) / Decimal("2")
        nmid = npv(mid)
        if abs(nmid) < Decimal("1e-18"):
            return mid
        if (nlo > 0 and nmid > 0) or (nlo < 0 and nmid < 0):
            lo = mid
            nlo = nmid
        else:
            hi = mid
    return (lo + hi) / Decimal("2")


def solve_implied_g_2stage(ev: Decimal, cf0: Decimal, ke: Decimal, g_term: Decimal, years: int = 10) -> Decimal:
    """两阶段折现模型反推显性期（years 年）复合增速 g，使 PV == ev。"""
    def pv(g: Decimal) -> Decimal:
        total = Decimal("0")
        cf = cf0
        for t in range(1, years + 1):
            cf = cf * (Decimal("1") + g)
            total += cf / ((Decimal("1") + ke) ** t)
        tv = cf * (Decimal("1") + g_term) / (ke - g_term)
        total += tv / ((Decimal("1") + ke) ** years)
        return total

    lo = Decimal("-0.20")
    hi = Decimal("0.50")
    for _ in range(120):
        mid = (lo + hi) / Decimal("2")
        if pv(mid) < ev:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / Decimal("2")


def main() -> None:
    setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
    ch1 = json.loads(CH1_JSON.read_text(encoding="utf-8"))
    ch2 = json.loads(CH2_JSON.read_text(encoding="utf-8"))
    ch3 = json.loads(CH3_JSON.read_text(encoding="utf-8"))
    hualan = json.loads(HUALAN_JSON.read_text(encoding="utf-8"))

    # =========================================================================
    # 0. 基线锚点零漂移同步（与立项及第 1–3 章严格闭合）
    # =========================================================================
    close_price = D("11.11")
    shares = D("1977371446")
    mcap_yi = (close_price * shares) / YI
    eq_26q3_yuan = D("11871344289.95")
    eq_26q3_yi = eq_26q3_yuan / YI
    minority_eq_26q3_yi = D("3673742249.56") / YI
    gw_26q3_yi = D("572146931.49") / YI
    tbv_26q3_yi = eq_26q3_yi - gw_26q3_yi
    bvps_26q3 = eq_26q3_yuan / shares
    pb_26q3 = mcap_yi / eq_26q3_yi
    ptbv_26q3 = mcap_yi / tbv_26q3_yi

    check("sync_mcap_yi", q4(mcap_yi), D(setup["market_anchor_20261218"]["market_cap_yi"]), D("0.0001"))
    check("sync_eq_26q3_yi", q4(eq_26q3_yi), D(setup["market_anchor_20261218"]["equity_26q3_yi"]), D("0.0001"))
    check("sync_bvps_26q3", q4(bvps_26q3), D(setup["market_anchor_20261218"]["bvps_26q3"]), D("0.0001"))
    check("sync_pb_26q3", q4(pb_26q3), D(setup["market_anchor_20261218"]["pb_26q3"]), D("0.0001"))

    # 净现金与 EV 同步（第 3 章四层瀑布）
    cash_wf = ch3["module4_finance_co_and_cash_waterfall"]["cash_waterfall_26q3_yi"]
    nc_consol_incl_td_yi = D(cash_wf["tier2_consol_net_cash_incl_td"])
    nc_consol_free_yi = D(cash_wf["tier2_consol_free_liq_net_cash"])
    nc_attr_yi = D(cash_wf["tier3_attr_net_cash_setup_anchor"])
    nc_attr_strict_yi = D(cash_wf["tier3_attr_net_cash_ex_div_payable"])

    check("sync_nc_attr", nc_attr_yi, D("15.1419"), D("0.0001"))
    check("sync_nc_consol", nc_consol_incl_td_yi, D("17.0416"), D("0.0001"))
    check("sync_nc_attr_strict", nc_attr_strict_yi, D("14.3185"), D("0.0001"))

    ev_attr_yi = mcap_yi - nc_attr_yi
    ev_attr_strict_yi = mcap_yi - nc_attr_strict_yi
    ev_consol_yi = mcap_yi - nc_consol_incl_td_yi
    # 严格企业价值 (含少数股东权益，用于对比合并 EBITDA)
    ev_firm_yi = mcap_yi + minority_eq_26q3_yi - nc_consol_incl_td_yi

    # 盈利锚同步
    ttm_rev_yi = D(ch1["six_year_pl"]["TTM"]["rev_yi"])
    ttm_np_p_yi = D(ch1["six_year_pl"]["TTM"]["np_parent_yi"])
    ttm_np_kfe_yi = D(setup["financial_periods"]["TTM"]["np_kfe_yi"])
    ttm_np_total_yi = D(ch1["six_year_pl"]["TTM"]["np_total_yi"])
    fy25_np_p_yi = D(ch1["six_year_pl"]["FY25"]["np_parent_yi"])
    fy24_np_p_yi = D(ch1["six_year_pl"]["FY24"]["np_parent_yi"])

    check("sync_ttm_np_p", ttm_np_p_yi, D("7.0014"), D("0.0001"))
    check("sync_ttm_np_kfe", ttm_np_kfe_yi, D("6.8879"), D("0.0001"))
    check("sync_ttm_rev", ttm_rev_yi, D("55.5506"), D("0.0001"))

    # TTM 合并 EBITDA (精确按 PBT + 利息费用 + D&A 复算)
    # 25AR p.89 PBT = 1,822,723,792.40; 25Q3 p.9 PBT = 1,347,397,281.36; 26Q3 p.9 PBT = 750,536,000.78
    pbt_fy25 = D("1822723792.40")
    pbt_9m25 = D("1347397281.36")
    pbt_9m26 = D("750536000.78")
    pbt_ttm_yi = (pbt_fy25 - pbt_9m25 + pbt_9m26) / YI
    # 利息费用: FY25 = 7,336,021.88; 9M25 = 7,571,310.11; 9M26 = 5,486,473.51
    int_exp_ttm_yi = (D("7336021.88") - D("7571310.11") + D("5486473.51")) / YI
    # D&A: FY25 = 固定资产折旧+使用权 348,834,129.26 + 无形 76,618,593.93 + 长期待摊 32,280,975.62 = 457,733,698.81
    da_fy25_yi = (D("348834129.26") + D("76618593.93") + D("32280975.62")) / YI
    # 26H1 D&A = 177,033,617.54 + 9,455,719.16 + 40,183,920.41 + 15,958,703.93 = 242,631,961.04
    # 25H1 D&A = 163,520,008.34 + 9,068,200.27 + 37,830,420.75 + 16,831,522.75 = 227,250,152.11
    da_26h1_yi = (D("177033617.54") + D("9455719.16") + D("40183920.41") + D("15958703.93")) / YI
    da_25h1_yi = (D("163520008.34") + D("9068200.27") + D("37830420.75") + D("16831522.75")) / YI
    da_ttm_26h1_yi = da_fy25_yi - da_25h1_yi + da_26h1_yi
    # 合并 EBITDA (TTM 26Q3 利润表 + TTM 26H1 D&A 锚，季报不强制披露单季 D&A 属标准估计)
    ebitda_ttm_yi = pbt_ttm_yi + int_exp_ttm_yi + da_ttm_26h1_yi
    ev_firm_to_ebitda = ev_firm_yi / ebitda_ttm_yi
    ev_attr_to_ebitda_attr = ev_attr_yi / (ebitda_ttm_yi * D("0.74005"))

    # Ch3 研发全费用化与减值场景锚
    rd_res = ch3["module3_impairment_and_rd"]["rd_full_expensing_restatement"]["TTM_est"]
    imp_scen = ch3["module3_impairment_and_rd"]["combined_impairment_scenarios"]
    check("sync_rd_pe_gross", D(rd_res["implied_pe_gross"]), D("38.20"))
    check("sync_rd_pe_net", D(rd_res["implied_pe_net"]), D("36.52"))
    check("sync_imp_extreme_pb", D(imp_scen["极端"]["adj_pb_at_11_11"]), D("1.9625"))

    # 采浆量锚
    plasma_fy25_t = D("2801")
    rs_pct = D("0.74005")
    plasma_attr_fy25_t = plasma_fy25_t * rs_pct
    ev_per_ton_consol = ev_attr_yi * WAN / plasma_fy25_t
    ev_per_ton_attr = ev_attr_yi * WAN / plasma_attr_fy25_t
    ev_strict_per_ton_attr = ev_attr_strict_yi * WAN / plasma_attr_fy25_t
    mcap_per_ton_consol = mcap_yi * WAN / plasma_fy25_t
    mcap_per_ton_attr = mcap_yi * WAN / plasma_attr_fy25_t
    check("sync_ev_per_ton_consol", q2(ev_per_ton_consol), D("730.25"))
    check("sync_ev_per_ton_attr", q2(ev_per_ton_attr), D("986.76"))
    check("sync_mcap_per_ton_attr", q2(mcap_per_ton_attr), D("1059.81"))

    # Ch3 Look-Through FCFE 稳态锚
    fcfe_fwd = ch3["module5_look_through_fcfe"]["forward_2027_2029_scenarios"]
    fcfe_s1 = D(fcfe_fwd["S1_承压延续"]["steady_attr_fcfe_yi"])
    fcfe_s2 = D(fcfe_fwd["S2_基准修复"]["steady_attr_fcfe_yi"])
    fcfe_s3 = D(fcfe_fwd["S3_放量去库"]["steady_attr_fcfe_yi"])
    check("sync_fcfe_s1", fcfe_s1, D("3.37"))
    check("sync_fcfe_s2", fcfe_s2, D("7.22"))
    check("sync_fcfe_s3", fcfe_s3, D("10.18"))

    # =========================================================================
    # 1. 模块一：2021-2026 Point-in-Time 历史估值带与同业相对 PB 溢折价
    # =========================================================================
    # 使用不复权日收盘价 × 当期实际总股本（消除送转股对历史市值的失真影响）
    tiantan_k = json.loads((PEER_DIR / "tiantan_day_2021_2026.json").read_text(encoding="utf-8"))["rows"]
    hualan_k = json.loads((PEER_DIR / "hualan_day_2021_2026.json").read_text(encoding="utf-8"))["rows"]
    raas_k = json.loads((PEER_DIR / "raas_day_2021_2026.json").read_text(encoding="utf-8"))["rows"]

    # 天坛生物 PIT 财报事件节点（严格按正式公告披露日生效，无前视偏差）
    # (生效日, 总股本, 归母净资产_元, 年度/TTM归母净利_元, 采浆量_吨, 说明)
    tt_pit_events: List[Tuple[str, Decimal, Decimal, Decimal, Decimal, str]] = [
        ("2021-01-01", D("1254440168"), D("4517946100.39"), D("639006857.10"), D("1706"), "FY20AR锚(2020年末股本12.54亿)"),
        ("2021-04-23", D("1373174615"), D("4517946100.39") + D("3331000000"), D("639006857.10"), D("1706"), "2021定增上市新增1.1873亿股"),
        ("2022-04-26", D("1373174615"), D("8052028807.53"), D("760012024.99"), D("1809"), "FY21AR披露"),
        ("2022-07-18", D("1647809538"), D("8052028807.53"), D("760012024.99"), D("1809"), "每10转2除权(总股本16.48亿)"),
        ("2023-04-25", D("1647809538"), D("8795740348.20"), D("881029002.17"), D("2035"), "FY22AR披露"),
        ("2024-03-29", D("1647809538"), D("9822579168.54"), D("1109888597.22"), D("2415"), "FY23AR披露"),
        ("2024-06-25", D("1977371446"), D("9822579168.54"), D("1109888597.22"), D("2415"), "23年报每10转2除权(总股本19.77亿)"),
        ("2025-03-29", D("1977371446"), D("11138704354.81"), D("1549164552.00"), D("2781"), "FY24AR披露"),
        ("2025-08-22", D("1977371446"), D("11573529356.31"), D("1455638810.92"), D("2781"), "25H1披露(TTM=FY24-24H1+25H1)"),
        ("2025-10-25", D("1977371446"), D("11573529356.31"), D("1316085686.00"), D("2781"), "25Q3披露(归母净利9M25=8.19亿,TTM估算)"),
        ("2026-03-28", D("1977371446"), D("11735167115.14"), D("1090840000.00"), D("2801"), "FY25AR披露"),
        ("2026-04-30", D("1977371446"), D("11735167115.14"), D("972560368.02"), D("2801"), "26Q1披露(TTM=FY25-25Q1+26Q1)"),
        ("2026-08-29", D("1977371446"), D("11940006290.26"), D("757188038.56"), D("2893"), "26H1披露(TTM=FY25-25H1+26H1)"),
        ("2026-10-30", D("1977371446"), D("11871344289.95"), D("700138988.50"), D("2801"), "26Q3披露(冻结锚TTM=7.0014亿)"),
    ]
    # 注意: 上表最后一项采用 FY25 采浆 2801t 作为静态吨浆比较锚，与立项口径 100% 统一；
    # 25Q3 TTM 精确计算校验: 25H1 净利 6.3256, 24H1 7.2609 -> FY24 15.4916 - 7.2609 + 6.3256 = 14.5564
    # 26Q1: 1.2587, 25Q1: 2.4415 -> FY25 10.9084 - 2.4415 + 1.2587 = 9.7256
    # 26H1: 2.9891, 25H1: 6.3256 -> FY25 10.9084 - 6.3256 + 2.9891 = 7.5719
    # 25Q3: 9M25=8.1869, FY24 9M24=10.5177(8.1869+2.3308? 25Q3单季1.8612/-42.84% -> 24Q3单季=3.2562)
    # 所以 9M24 = 7.2609 + 3.2562 = 10.5171 -> TTM_25Q3 = 15.4916 - 10.5171 + 8.1869 = 13.1614 亿
    check("pit_ttm_26h1_approx", q2(D("10.9084") - D("6.3256") + D("2.9891")), D("7.57"))
    check("pit_ttm_26q1_approx", q2(D("10.9084") - D("2.4415") + D("1.2587")), D("9.73"))

    def get_pit(dt: str, events: List[Tuple[str, Decimal, Decimal, Decimal, Decimal, str]]):
        cur = events[0]
        for ev in events:
            if ev[0] <= dt:
                cur = ev
            else:
                break
        return cur

    # 精确校验 2026-12-18 末日股本/收盘价
    check("tt_last_date", D("1") if tiantan_k[-1][0] == "2026-12-18" else D("0"), D("1"))
    check("tt_last_close", D(tiantan_k[-1][2]), close_price, D("0.001"))

    pit_pe_all: List[Decimal] = []
    pit_pb_all: List[Decimal] = []
    pit_ton_all: List[Decimal] = []
    pit_pe_3y: List[Decimal] = []
    pit_pb_3y: List[Decimal] = []
    pit_ton_3y: List[Decimal] = []
    # 近 20/60/120 日成交额（元）: 腾讯 kline 第 6 列为成交量(手=100股), 收盘价估算成交额 = vol * 100 * close
    vols_amt: List[Tuple[str, Decimal, Decimal]] = []

    for row in tiantan_k:
        dt, _, cl_s, _, _, vol_s = row[:6]
        cl = D(cl_s)
        vol_shou = D(vol_s)
        _, sh, eq, np, tons, _ = get_pit(dt, tt_pit_events)
        mc = cl * sh
        pe = mc / np
        pb = mc / eq
        ton_mcap_wan = mc / WAN / tons
        pit_pe_all.append(pe)
        pit_pb_all.append(pb)
        pit_ton_all.append(ton_mcap_wan)
        if dt >= "2024-01-01":
            pit_pe_3y.append(pe)
            pit_pb_3y.append(pb)
            pit_ton_3y.append(ton_mcap_wan)
        vols_amt.append((dt, vol_shou * D("100") * cl, vol_shou * D("100")))

    # 验证末日精确值与冻结算子吻合
    check("pit_last_pe", q2(pit_pe_all[-1]), q2(mcap_yi / ttm_np_p_yi), D("0.02"))
    check("pit_last_pb", q2(pit_pb_all[-1]), q2(pb_26q3), D("0.01"))

    # 流动性与自由流通换手率统计
    # 控股股东中国生物(46.59%) + 成都所(3.53%) = 50.12% (991,120,289股)
    ctrl_shares = D("921302854") + D("69817435")
    free_float_shares = shares - ctrl_shares
    check("free_float_pct", q2(free_float_shares / shares * 100), D("49.88"))

    liq_stats = {}
    for w in [20, 60, 120]:
        sub = vols_amt[-w:]
        avg_amt_yi = sum(x[1] for x in sub) / D(w) / YI
        avg_vol_wan = sum(x[2] for x in sub) / D(w) / WAN
        to_total_ann = avg_vol_wan * WAN / shares * D("250") * D("100")
        to_ff_ann = avg_vol_wan * WAN / free_float_shares * D("250") * D("100")
        liq_stats[f"d{w}"] = {
            "avg_daily_vol_wan_shares": str(q2(avg_vol_wan)),
            "avg_daily_amt_yi": str(q2(avg_amt_yi)),
            "ann_turnover_total_pct": str(q2(to_total_ann)),
            "ann_turnover_free_float_pct": str(q2(to_ff_ann)),
        }

    # 同期与华兰/莱士日度收盘价及市值对照（近 1 年 & 52 周）
    tt_map = {r[0]: D(r[2]) for r in tiantan_k}
    hl_map = {r[0]: D(r[2]) for r in hualan_k}
    rl_map = {r[0]: D(r[2]) for r in raas_k}
    # 2026 年初 vs 2026-12-18 股价区间跌幅（不复权简化，标注除息微差；天坛26-01-13高点前复权17.43）
    ytd_26_dates = [r[0] for r in tiantan_k if r[0] >= "2026-01-01"]
    check_true("ytd_26_nonempty", len(ytd_26_dates) > 200, str(len(ytd_26_dates)))
    tt_ytd_chg = (tt_map["2026-12-18"] / tt_map[ytd_26_dates[0]] - D("1")) * 100
    hl_ytd_chg = (hl_map["2026-12-18"] / hl_map[ytd_26_dates[0]] - D("1")) * 100
    rl_ytd_chg = (rl_map["2026-12-18"] / rl_map[ytd_26_dates[0]] - D("1")) * 100

    # 52w 回撤精确验证
    high_52w = D("17.43")
    low_52w = D("10.88")
    dd_from_high = (close_price / high_52w - D("1")) * 100
    up_from_low = (close_price / low_52w - D("1")) * 100
    check("dd_from_52w_high", q2(dd_from_high), D("-36.26"))
    check("up_from_52w_low", q2(up_from_low), D("2.11"))

    # 两融数据汇总
    margin_rows = json.loads((PEER_DIR / "tiantan_margin_1y.json").read_text(encoding="utf-8"))["rows"]
    m_latest = margin_rows[-1]
    m_rzye_vals = [D(str(r["rzye"])) / YI for r in margin_rows if r.get("rzye")]
    rzye_latest_yi = D(str(m_latest["rzye"])) / YI
    rqye_latest_wan = D(str(m_latest["rqye"])) / WAN
    margin_pct_ff_mcap = rzye_latest_yi / (free_float_shares * close_price / YI) * 100
    margin_pct_total_mcap = rzye_latest_yi / mcap_yi * 100
    margin_stats = {
        "as_of_date": m_latest["date"],
        "rzye_yi": str(q4(rzye_latest_yi)),
        "rqye_wan": str(q2(rqye_latest_wan)),
        "rzye_1y_min_yi": str(q2(min(m_rzye_vals))),
        "rzye_1y_max_yi": str(q2(max(m_rzye_vals))),
        "rzye_pct_total_mcap": str(q2(margin_pct_total_mcap)),
        "rzye_pct_free_float_mcap": str(q2(margin_pct_ff_mcap)),
        "sample_days": len(margin_rows),
        "start_date": margin_rows[0]["date"],
    }

    # =========================================================================
    # 2. 模块二：国内六大血制品龙头同口径穿透横比（2026-12-18 收盘冻结）
    # =========================================================================
    # 华兰生物数据直接取自同子模块内 华兰生物_立项复算_20261218.json
    hl_val = hualan["valuation"]
    hl_sotp_100 = hl_val["sotp_implied_blood"]["vac_100pct"]
    hl_sotp_80 = hl_val["sotp_implied_blood"]["vac_80pct"]
    hl_sotp_1pb = hl_val["sotp_implied_blood"]["vac_book_1x_pb"]

    dom_peers: List[Dict[str, Any]] = [
        {
            "name": "天坛生物", "code": "600161.SH", "close": "11.11",
            "mcap_yi": str(q2(mcap_yi)), "eq_yi": str(q2(eq_26q3_yi)),
            "gw_yi": str(q2(gw_26q3_yi)), "assoc_gw_yi": "0.00",
            "minority_eq_yi": str(q2(minority_eq_26q3_yi)),
            "net_cash_yi": str(q2(nc_attr_yi)),
            "ev_yi": str(q2(ev_attr_yi)),
            "plasma_consol_t": "2801", "plasma_attr_t": str(q2(plasma_attr_fy25_t)),
            "ttm_rev_yi": str(q2(ttm_rev_yi)), "ttm_np_p_yi": str(q2(ttm_np_p_yi)),
            "ttm_np_kfe_yi": str(q2(ttm_np_kfe_yi)),
            "pe_fy25": "20.14", "pe_fy25_rd_adj": "23.99",
            "rd_cap_fy25_pct": "58.82", "rd_cap_26h1_pct": "52.55",
            "gm_26q3_pct": "33.94", "fg_24_to_26h1_pct": "123.06",
            "dio_days": "450.8", "rec_to_rev_pct": "40.07",
            "ocf_9m26_yi": "4.10", "ocf_np_9m26": "0.96",
            "div_ttm_yi": "2.9661", "note": "核心资产成都蓉生持股74.005%，研发资本化高",
        },
        {
            "name": "华兰生物(合并/血制品SOTP)", "code": "002007.SZ", "close": "10.73",
            "mcap_yi": "195.90", "eq_yi": "106.54",
            "gw_yi": "0.00", "assoc_gw_yi": "0.00",
            "minority_eq_yi": "10.22",  # 26Q3 估算留注，主看SOTP剥离疫苗
            "net_cash_yi": "34.20",
            "ev_yi": hl_sotp_100["implied_blood_ev_yi"],  # 126.83 亿(纯血制品100%市价剥离)
            "plasma_consol_t": "1669.49", "plasma_attr_t": "1669.49",
            "ttm_rev_yi": "37.98", "ttm_np_p_yi": "5.87",
            "ttm_np_kfe_yi": "5.78",
            "pe_fy25": hl_val["fy25_pe"], "pe_fy25_rd_adj": "20.83",
            "rd_cap_fy25_pct": "0.04", "rd_cap_26h1_pct": "0.00",
            "gm_26q3_pct": "35.08", "fg_24_to_26h1_pct": "38.07",
            "dio_days": "525.0", "rec_to_rev_pct": "44.18",
            "ocf_9m26_yi": "3.73", "ocf_np_9m26": "0.87",
            "div_ttm_yi": "12.7798", "note": "零商誉、血制品100%归属、研发近100%费用化；6.52%息率含吃存量现金",
        },
        {
            "name": "上海莱士", "code": "002252.SZ", "close": "4.52",
            "mcap_yi": "297.99", "eq_yi": "324.89",
            "gw_yi": "81.99", "assoc_gw_yi": "92.40",  # GDS 45% 权益内嵌商誉
            "minority_eq_yi": "0.00",  # 26Q3 报告直接核实为 0
            "net_cash_yi": "-17.39",
            "ev_yi": "315.38",  # 含 GDS; 剔除 GDS 12x TTM 收益(42.17亿)后为 273.21 亿
            "plasma_consol_t": "2000", "plasma_attr_t": "2000",
            "ttm_rev_yi": "62.01", "ttm_np_p_yi": "10.85",
            "ttm_np_kfe_yi": "10.22",
            "pe_fy25": "18.90", "pe_fy25_rd_adj": "18.90",
            "rd_cap_fy25_pct": "0.00", "rd_cap_26h1_pct": "0.00",
            "gm_26q3_pct": "36.71", "fg_24_to_26h1_pct": "25.61",
            "dio_days": "519.3", "rec_to_rev_pct": "42.27",
            "ocf_9m26_yi": "1.84", "ocf_np_9m26": "0.19",
            "div_ttm_yi": "3.17", "note": "双层商誉174.39亿占净资产53.68%；伪破净；剔GDS后吨浆EV高",
        },
        {
            "name": "派林生物", "code": "000403.SZ", "close": "8.41",
            "mcap_yi": "79.93", "eq_yi": "79.59",
            "gw_yi": "25.36", "assoc_gw_yi": "0.00",
            "minority_eq_yi": "-0.06",  # 26Q3 PDF 直接核实 -551.25万
            "net_cash_yi": "-1.63",
            "ev_yi": "81.56",
            "plasma_consol_t": "1590", "plasma_attr_t": "1590",  # 含新疆德源外购浆
            "ttm_rev_yi": "24.18", "ttm_np_p_yi": "2.12",
            "ttm_np_kfe_yi": "1.83",
            "pe_fy25": "19.06", "pe_fy25_rd_adj": "23.06",
            "rd_cap_fy25_pct": "60.43", "rd_cap_26h1_pct": "61.74",
            "gm_26q3_pct": "31.15", "fg_24_to_26h1_pct": "102.30",
            "dio_days": "433.5", "rec_to_rev_pct": "33.40",
            "ocf_9m26_yi": "1.16", "ocf_np_9m26": "0.77",
            "div_ttm_yi": "1.41", "note": "2026-06-18已公告终止中国生物21.03%转让(2026-039)；外购浆依赖",
        },
        {
            "name": "博雅生物", "code": "300294.SZ", "close": "11.87",
            "mcap_yi": "59.85", "eq_yi": "74.50",
            "gw_yi": "6.18", "assoc_gw_yi": "0.00",
            "minority_eq_yi": "-0.002",  # 26Q3 PDF 直接核实 -19.68万
            "net_cash_yi": "29.84",
            "ev_yi": "30.01",
            "plasma_consol_t": "662.31", "plasma_attr_t": "662.31",
            "ttm_rev_yi": "14.32", "ttm_np_p_yi": "-1.68",
            "ttm_np_kfe_yi": "-1.88",
            "pe_fy25": "53.11", "pe_fy25_rd_adj": "78.17",
            "rd_cap_fy25_pct": "43.79", "rd_cap_26h1_pct": "54.07",
            "gm_26q3_pct": "39.07", "fg_24_to_26h1_pct": "50.10",
            "dio_days": "484.1", "rec_to_rev_pct": "52.36",
            "ocf_9m26_yi": "-0.70", "ocf_np_9m26": "-1.12",
            "div_ttm_yi": "0.37", "note": "唯一真有形破净+深净现金，但Q3营收-56.37%、TTM亏损",
        },
        {
            "name": "卫光生物", "code": "002880.SZ", "close": "18.03",
            "mcap_yi": "40.89", "eq_yi": "24.48",
            "gw_yi": "0.19", "assoc_gw_yi": "0.00",
            "minority_eq_yi": "0.33",  # 26Q3 PDF 直接核实 3285.59万
            "net_cash_yi": "-5.22",
            "ev_yi": "46.11",
            "plasma_consol_t": "602", "plasma_attr_t": "602",
            "ttm_rev_yi": "11.33", "ttm_np_p_yi": "1.70",
            "ttm_np_kfe_yi": "1.64",
            "pe_fy25": "16.60", "pe_fy25_rd_adj": "17.47",
            "rd_cap_fy25_pct": "23.81", "rd_cap_26h1_pct": "11.94",
            "gm_26q3_pct": "44.48", "fg_24_to_26h1_pct": "81.83",
            "dio_days": "552.7", "rec_to_rev_pct": "32.24",
            "ocf_9m26_yi": "-1.36", "ocf_np_9m26": "-1.67",
            "div_ttm_yi": "0.45", "note": "含8.24亿投资性房产缓冲；剔房产EV 37.88亿(629万/t)",
        },
    ]

    for p in dom_peers:
        mc = D(p["mcap_yi"])
        eq = D(p["eq_yi"])
        gw = D(p["gw_yi"])
        agw = D(p["assoc_gw_yi"])
        ev = D(p["ev_yi"])
        pa = D(p["plasma_attr_t"])
        np_p = D(p["ttm_np_p_yi"])
        np_k = D(p["ttm_np_kfe_yi"])
        div = D(p["div_ttm_yi"])

        p["pb"] = str(q2(mc / eq))
        p["gw_pct_eq"] = str(q2((gw + agw) / eq * 100))
        p["ptbv"] = str(q2(mc / (eq - gw)))
        p["ptbv_double_ex_gw"] = str(q2(mc / (eq - gw - agw)))
        p["ev_per_attr_ton_wan"] = str(q2(ev * WAN / pa))
        p["pe_ttm"] = str(q2(mc / np_p))
        p["pe_ttm_kfe"] = str(q2(mc / np_k))
        p["roe_ttm_pct"] = str(q2(np_p / eq * 100))
        p["div_yield_ttm_pct"] = str(q2(div / mc * 100))
        p["attr_np_per_ton_wan"] = str(q2(np_p * WAN / pa)) if p["name"] != "华兰生物(合并/血制品SOTP)" else str(q2(D("5.5548") * WAN / pa))

    # 校验双剔商誉后三大龙头 P/TBV 高度收敛 & 派林 1.47× & 博雅 0.88×
    peer_by_name = {p["name"]: p for p in dom_peers}
    check("peer_tt_ptbv", D(peer_by_name["天坛生物"]["ptbv_double_ex_gw"]), D("1.94"))
    check("peer_hl_ptbv", D(peer_by_name["华兰生物(合并/血制品SOTP)"]["ptbv_double_ex_gw"]), D("1.84"))
    check("peer_rl_ptbv_double", D(peer_by_name["上海莱士"]["ptbv_double_ex_gw"]), D("1.98"))
    check("peer_pl_ptbv", D(peer_by_name["派林生物"]["ptbv_double_ex_gw"]), D("1.47"))
    check("peer_by_ptbv", D(peer_by_name["博雅生物"]["ptbv_double_ex_gw"]), D("0.88"))
    check("peer_wg_ptbv", D(peer_by_name["卫光生物"]["ptbv_double_ex_gw"]), D("1.68"))
    # 莱士剔除 GDS 12x 收益 (42.17亿) 后的主业吨浆 EV
    rl_ev_ex_gds_12x = D("315.38") - D("42.17")
    rl_ev_ex_gds_book = D("315.38") - D("146.76")
    check("rl_ev_ton_ex_gds_12x", q2(rl_ev_ex_gds_12x * WAN / D("2000")), D("1366.05"))
    check("rl_ev_ton_ex_gds_book", q2(rl_ev_ex_gds_book * WAN / D("2000")), D("843.10"))

    # =========================================================================
    # 3. 模块三：国际三大血制品巨头跨市场穿透对标 (2026-12-18 收盘 + SAFE 中间价)
    # =========================================================================
    fx = {
        "USD_CNY": D("6.7060"),   # 2026-12-18 PBOC/CFETS 中间价
        "EUR_CNY": D("7.1905"),   # 2026-12-18 PBOC/CFETS 中间价
        "JPY_CNY": D("0.041495"), # 100 JPY = 4.1495 CNY
        "AUD_CNY": D("4.3204"),   # 2026-12-18 PBOC/CFETS 中间价
    }
    fx["AUD_USD"] = q4(fx["AUD_CNY"] / fx["USD_CNY"])

    # CSL Limited (CSL.AX, FY26 ended 2026-06-30)
    csl_px_aud = D("196.94")
    csl_sh_m = D("479.9")  # 百万股
    csl_mcap_aud_b = csl_px_aud * csl_sh_m / D("1000")
    csl_mcap_usd_b = csl_mcap_aud_b * (fx["AUD_CNY"] / fx["USD_CNY"])
    csl_mcap_cny_yi = csl_mcap_aud_b * fx["AUD_CNY"] * D("10")
    csl_net_debt_usd_b = D("9.383") # Total debt incl leases 10.896 - cash 1.513 = 9.383
    csl_ev_usd_b = csl_mcap_usd_b + csl_net_debt_usd_b
    csl_eq_usd_b = D("16.307")
    csl_rev_usd_b = D("15.797")
    csl_ebitda_und_usd_b = D("5.661")
    csl_npata_und_usd_b = D("3.098")
    csl_dps_usd = D("2.92")
    csl_behring_ig_pct = D("6248") / D("11387") * 100
    csl_behring_alb_pct = D("1115") / D("11387") * 100

    # Grifols S.A. (GRF.MC Class A + GRF-P.MC Class B, 9M26 ended 2026-09-30)
    grf_a_px = D("9.564")   # 2026-12-18 收盘 (EUR)
    grf_b_px = D("6.090")   # 2026-12-17 最新成交收盘 (EUR, 12-18无数据)
    grf_a_sh_m = D("426.129798")
    grf_b_sh_m = D("261.425110")
    grf_mcap_eur_b = (grf_a_px * grf_a_sh_m + grf_b_px * grf_b_sh_m) / D("1000")
    grf_mcap_cny_yi = grf_mcap_eur_b * fx["EUR_CNY"] * D("10")
    grf_nfd_eur_b = D("8.753")  # IFRS 含租赁口径净金融债 (9M26 披露)
    grf_ev_eur_b = grf_mcap_eur_b + grf_nfd_eur_b
    grf_eq_parent_eur_b = D("5.345")  # 归母权益 (9M26)
    grf_eq_total_eur_b = D("8.243")   # 总权益 (含少数权益/非控股权)
    # TTM = FY25 - 9M25 + 9M26
    grf_rev_ttm_eur_b = (D("7524") - D("5542") + D("5614")) / D("1000")
    grf_ebitda_ttm_eur_b = (D("1825") - D("1358") + D("1392")) / D("1000")
    grf_np_ttm_eur_b = (D("402") - D("304") + D("390")) / D("1000")

    # Takeda Pharmaceutical (4502.T, 1H FY26 ended 2026-09-30)
    tak_px_jpy = D("6787.0")
    tak_sh_b = D("1.59")  # 约 15.9 亿普通股 (ADR 1:0.5 对应 ~31.8 亿 ADS)
    tak_mcap_jpy_t = tak_px_jpy * tak_sh_b / D("1000")  # 万亿日元
    tak_mcap_cny_yi = tak_mcap_jpy_t * D("10000") * fx["JPY_CNY"]
    tak_net_debt_jpy_t = D("4.1571")  # bonds & loans 4,575.6B - cash 418.5B
    tak_ev_jpy_t = tak_mcap_jpy_t + tak_net_debt_jpy_t
    tak_eq_jpy_t = D("7.4172")  # 1H FY26 total equity
    tak_rev_ttm_jpy_t = (D("4505.7") - D("2219.5") + D("2407.0")) / D("1000")
    tak_cop_ttm_jpy_t = (D("1172.5") - D("639.2") + D("710.6")) / D("1000")  # Core Operating Profit
    # 按 1H FY26 Core EPS ¥308 及 FY25 ¥517 估算 TTM Core Net Profit（注：FY25 Reported 因 Amitiza 诉讼转亏）
    tak_core_ebitda_est_jpy_t = tak_net_debt_jpy_t / D("2.5")  # 由官方 1H FY26 Adj ND/Adj EBITDA ~2.5x 反推
    tak_dps_jpy = D("204")

    intl_peers = {
        "CSL_Limited": {
            "ticker": "CSL.AX", "period": "FY26 (ended 2026-06-30)",
            "price_local": "196.94 AUD", "shares_m": str(csl_sh_m),
            "mcap_local": f"{q2(csl_mcap_aud_b)} B AUD ({q2(csl_mcap_usd_b)} B USD)",
            "mcap_cny_yi": str(q2(csl_mcap_cny_yi)),
            "ev_local": f"{q2(csl_ev_usd_b)} B USD",
            "pe_underlying": str(q2(csl_mcap_usd_b / csl_npata_und_usd_b)),
            "pb": str(q2(csl_mcap_usd_b / csl_eq_usd_b)),
            "ev_ebitda": str(q2(csl_ev_usd_b / csl_ebitda_und_usd_b)),
            "div_yield_pct": str(q2(csl_dps_usd / (csl_px_aud * fx["AUD_CNY"] / fx["USD_CNY"]) * 100)),
            "ig_vs_alb_behring": f"Ig $6.25B ({q2(csl_behring_ig_pct)}%) vs Alb $1.12B ({q2(csl_behring_alb_pct)}%, -17% 因中国控费)",
            "note": "Statutory 因 Vifor 减值 $7.1B 亏 $2.58B；Underlying 口径稳健且回购 $1B",
        },
        "Grifols": {
            "ticker": "GRF.MC (A+B)", "period": "TTM 9M26 (ended 2026-09-30)",
            "price_local": "A: 9.564 EUR / B: 6.090 EUR",
            "shares_m": f"A:{grf_a_sh_m} + B:{grf_b_sh_m}",
            "mcap_local": f"{q2(grf_mcap_eur_b)} B EUR",
            "mcap_cny_yi": str(q2(grf_mcap_cny_yi)),
            "ev_local": f"{q2(grf_ev_eur_b)} B EUR (incl. IFRS 16 NFD)",
            "pe_ttm": str(q2(grf_mcap_eur_b / grf_np_ttm_eur_b)),
            "pb_parent": str(q2(grf_mcap_eur_b / grf_eq_parent_eur_b)),
            "ev_ebitda_adj": str(q2(grf_ev_eur_b / grf_ebitda_ttm_eur_b)),
            "div_yield_pct": str(q2(D("0.15") / grf_a_px * 100)),
            "leverage_ratio": "3.98x (credit agreement)",
            "note": "纯血制品可比度最高；9M26 FCF €298M；Q3 Biopharma +10.3% cc但中国白蛋白承压",
        },
        "Takeda": {
            "ticker": "4502.T", "period": "TTM 1H FY26 (ended 2026-09-30)",
            "price_local": "6,787 JPY", "shares_b": str(tak_sh_b),
            "mcap_local": f"{q2(tak_mcap_jpy_t)} T JPY",
            "mcap_cny_yi": str(q2(tak_mcap_cny_yi)),
            "ev_local": f"{q2(tak_ev_jpy_t)} T JPY",
            "ev_to_core_ebitda_est": str(q2(tak_ev_jpy_t / tak_core_ebitda_est_jpy_t)),
            "p_to_core_op": str(q2(tak_mcap_jpy_t / tak_cop_ttm_jpy_t)),
            "pb": str(q2(tak_mcap_jpy_t / tak_eq_jpy_t)),
            "div_yield_pct": str(q2(tak_dps_jpy / tak_px_jpy * 100)),
            "pdt_1h_fy26": "Ig ¥423.8B (SCIG +16.4%) vs Alb ¥69.1B (-6.9%, 明确归因中国控费)",
            "note": "综合跨国药企（PDT约占核心收入两成+）；FY25因Amitiza诉讼转亏，按Core看",
        },
    }
    check_true("csl_pe_reasonable", D("15") < D(intl_peers["CSL_Limited"]["pe_underlying"]) < D("25"), intl_peers["CSL_Limited"]["pe_underlying"])
    check_true("grf_ev_ebitda_reasonable", D("6") < D(intl_peers["Grifols"]["ev_ebitda_adj"]) < D("12"), intl_peers["Grifols"]["ev_ebitda_adj"])
    check_true("tak_pb_reasonable", D("1.0") < D(intl_peers["Takeda"]["pb"]) < D("2.5"), intl_peers["Takeda"]["pb"])

    # =========================================================================
    # 4. 模块四：四维双向估值反推模型（严格防双扣、不设目标价）
    # =========================================================================
    # 4.1 Gordon Growth PB-ROE 矩阵: PB = (ROE - g) / (Ke - g) => ROE = g + PB * (Ke - g)
    pb_bases = {
        "报表_PB_1.8506x": pb_26q3,
        "剔商誉_PTBV_1.9443x": ptbv_26q3,
        "极端减值后_PB_1.9625x": D(imp_scen["极端"]["adj_pb_at_11_11"]),
    }
    ttm_roe_pct = ttm_np_p_yi / eq_26q3_yi * 100
    ttm_roe_rd_gross_pct = D(rd_res["np_adj_gross_yi"]) / eq_26q3_yi * 100
    fy25_roe_pct = D("9.51")

    pb_roe_matrix: Dict[str, Any] = {}
    for label, pbv in pb_bases.items():
        pb_roe_matrix[label] = {}
        for ke_s in ["0.08", "0.09", "0.10"]:
            ke = D(ke_s)
            pb_roe_matrix[label][f"Ke_{int(ke*100)}pct"] = {}
            for g_s in ["0.00", "0.02", "0.03"]:
                g = D(g_s)
                roe_imp = (g + pbv * (ke - g)) * 100
                pb_roe_matrix[label][f"Ke_{int(ke*100)}pct"][f"g_{int(g*100)}pct"] = {
                    "implied_roe_pct": str(q2(roe_imp)),
                    "gap_vs_ttm_roe_bp": str(int((roe_imp - ttm_roe_pct) * 100)),
                    "gap_vs_ttm_rd_adj_bp": str(int((roe_imp - ttm_roe_rd_gross_pct) * 100)),
                }

    # 校验与立项 JSON Ke=8/9/10%, g=0% 完全一致
    check("pbroe_ke8_g0", D(pb_roe_matrix["报表_PB_1.8506x"]["Ke_8pct"]["g_0pct"]["implied_roe_pct"]), D("14.80"), D("0.01"))
    check("pbroe_ke9_g0", D(pb_roe_matrix["报表_PB_1.8506x"]["Ke_9pct"]["g_0pct"]["implied_roe_pct"]), D("16.66"), D("0.01"))
    check("pbroe_ke10_g0", D(pb_roe_matrix["报表_PB_1.8506x"]["Ke_10pct"]["g_0pct"]["implied_roe_pct"]), D("18.51"), D("0.01"))
    check("pbroe_ke8_g3", D(pb_roe_matrix["报表_PB_1.8506x"]["Ke_8pct"]["g_3pct"]["implied_roe_pct"]), D("12.25"), D("0.01"))

    # 4.2 Reverse DCF (Look-Through FCFE, 扣净现金利息近似调整: 净现金15.14亿*1.06%*0.85 = 0.14亿, 极小并透明披露)
    cash_int_after_tax_yi = nc_attr_yi * D("0.0106") * D("0.85")
    rev_dcf_perpetual: Dict[str, Any] = {}
    rev_dcf_2stage: Dict[str, Any] = {}
    for ke_s in ["0.08", "0.09", "0.10"]:
        ke = D(ke_s)
        kkey = f"Ke_{int(ke*100)}pct"
        rev_dcf_perpetual[kkey] = {}
        rev_dcf_2stage[kkey] = {}
        for g_s in ["0.02", "0.03"]:
            g = D(g_s)
            gkey = f"g_{int(g*100)}pct"
            req_fcfe_0 = ev_attr_yi * (ke - g) / (Decimal("1") + g)
            req_fcfe_strict = ev_attr_strict_yi * (ke - g) / (Decimal("1") + g)
            rev_dcf_perpetual[kkey][gkey] = {
                "req_steady_fcfe_yi": str(q2(req_fcfe_0)),
                "req_steady_fcfe_strict_yi": str(q2(req_fcfe_strict)),
                "ratio_vs_s2_steady_7.22": str(q2(req_fcfe_0 / fcfe_s2)),
            }
            # 两阶段反推 10 年复合增速: 基数 A = 2027E 基准 4.11亿; 基数 B = 稳态 7.22亿
            g10_from_411 = solve_implied_g_2stage(ev_attr_yi, D("4.11"), ke, g, 10)
            g10_from_722 = solve_implied_g_2stage(ev_attr_yi, fcfe_s2, ke, g, 10)
            rev_dcf_2stage[kkey][gkey] = {
                "g10y_from_27e_4.11_pct": str(q2(g10_from_411 * 100)),
                "g10y_from_steady_7.22_pct": str(q2(g10_from_722 * 100)),
            }

    # 正向两阶段 DCF 条件映射（非目标价，严格承接 Ch3 三情景 2027E→2029E 现金流 + 2030-2036E 温和增长）
    # S1: 27E=1.15, 28E=2.26, 29E=3.37, 随后 7 年年增 4%
    # S2: 27E=4.11, 28E=5.67, 29E=7.22, 随后 7 年年增 6%
    # S3: 27E=6.70, 28E=8.44, 29E=10.18, 随后 7 年年增 7%
    def fwd_dcf_per_share(cfs_3y: List[Decimal], g_mid: Decimal, ke: Decimal, g_term: Decimal) -> Tuple[Decimal, Decimal]:
        cfs = list(cfs_3y)
        last = cfs[-1]
        for _ in range(7):
            last = last * (Decimal("1") + g_mid)
            cfs.append(last)
        pv = Decimal("0")
        for t, cf in enumerate(cfs, start=1):
            pv += cf / ((Decimal("1") + ke) ** t)
        tv = cfs[-1] * (Decimal("1") + g_term) / (ke - g_term)
        pv += tv / ((Decimal("1") + ke) ** len(cfs))
        eq_val = pv + nc_attr_yi  # 加回归母穿透净现金（含财司低息现金）
        return eq_val, eq_val * YI / shares

    fwd_dcf_map: Dict[str, Any] = {}
    scen_specs = {
        "S1_承压延续": ([D("1.15"), D("2.26"), D("3.37")], D("0.04")),
        "S2_基准修复": ([D("4.11"), D("5.67"), D("7.22")], D("0.06")),
        "S3_放量去库": ([D("6.70"), D("8.44"), D("10.18")], D("0.07")),
    }
    for sname, (cfs3, gm) in scen_specs.items():
        fwd_dcf_map[sname] = {}
        for ke_s in ["0.08", "0.09", "0.10"]:
            ke = D(ke_s)
            ev_s, px_s = fwd_dcf_per_share(cfs3, gm, ke, D("0.025"))
            fwd_dcf_map[sname][f"Ke_{int(ke*100)}pct_gT2.5pct"] = {
                "implied_eq_yi": str(q2(ev_s)),
                "implied_per_share": str(q2(px_s)),
                "diff_vs_11.11_pct": str(q2((px_s / close_price - 1) * 100)),
            }

    # 4.3 SOTP 与同业锚条件映射（严防研发费用化与减值双扣）
    sotp_anchors: Dict[str, Any] = {}
    # ① 权益吨浆 EV 对标华兰纯血制品 (759.70 / 823.65 / 870.99 万/t)
    for tag, hl_ton in [("华兰_疫苗100%市价", D("759.70")), ("华兰_疫苗8折", D("823.65")), ("华兰_疫苗1xPB", D("870.99"))]:
        eq_v = hl_ton * plasma_attr_fy25_t / WAN + nc_attr_yi
        px_v = eq_v * YI / shares
        sotp_anchors[tag] = {
            "ev_ton_wan": str(hl_ton),
            "implied_mcap_yi": str(q2(eq_v)),
            "implied_px": str(q2(px_v)),
            "diff_vs_11.11_pct": str(q2((px_v / close_price - 1) * 100)),
        }
    # ② 破净/中性 PB 锚（对照基准减值后归母净资产 117.31 亿）
    adj_eq_base = D(imp_scen["基准"]["adj_eq_yi"])
    for pb_target in [D("1.00"), D("1.20"), D("1.50"), D("1.84")]:
        eq_v = adj_eq_base * pb_target
        px_v = eq_v * YI / shares
        sotp_anchors[f"基准减值净资产_{pb_target}xPB"] = {
            "implied_mcap_yi": str(q2(eq_v)),
            "implied_px": str(q2(px_v)),
            "diff_vs_11.11_pct": str(q2((px_v / close_price - 1) * 100)),
        }
    # ③ 稳态利润 × PE 条件映射矩阵（含净现金，不再另加净现金以防利息双计）
    pe_np_matrix: Dict[str, Any] = {}
    for np_steady in [D("7"), D("9"), D("11"), D("13"), D("15")]:
        row_d = {}
        for pe_m in [D("15"), D("18"), D("20"), D("25")]:
            px_v = (np_steady * pe_m * YI) / shares
            row_d[f"{int(pe_m)}x"] = str(q2(px_v))
        pe_np_matrix[f"NP_{int(np_steady)}yi"] = row_d

    # 4.4 2026-2029E 三年期年化 IRR 情景矩阵（11.11 元入场，含三年现金股息，不扣资本利得税）
    # S1 承压延续: 27-29E 年DPS 0.10 元, 2029E 归母净利 7.50 亿 (EPS 0.3793)
    # S2 基准修复: 27-29E 年DPS 0.15 / 0.18 / 0.20 元, 2029E 归母净利 10.50 亿 (EPS 0.5310)
    # S3 放量反转: 27-29E 年DPS 0.20 / 0.25 / 0.30 元, 2029E 归母净利 14.00 亿 (EPS 0.7080)
    irr_scenarios_spec = {
        "S1_承压延续": {"dps": [D("0.10"), D("0.10"), D("0.10")], "np_29e_yi": D("7.50")},
        "S2_基准修复": {"dps": [D("0.15"), D("0.18"), D("0.20")], "np_29e_yi": D("10.50")},
        "S3_放量反转": {"dps": [D("0.20"), D("0.25"), D("0.30")], "np_29e_yi": D("14.00")},
    }
    irr_matrix: Dict[str, Any] = {}
    for sname, sp in irr_scenarios_spec.items():
        eps_29e = sp["np_29e_yi"] * YI / shares
        dps_l = sp["dps"]
        res_exit = {}
        for pe_ex in [D("15"), D("18"), D("20"), D("25"), D("30")]:
            exit_px = eps_29e * pe_ex
            cfs = [-close_price, dps_l[0], dps_l[1], dps_l[2] + exit_px]
            irr_v = solve_irr(cfs) * 100
            res_exit[f"PE_{int(pe_ex)}x"] = {
                "exit_px": str(q2(exit_px)),
                "irr_pct": str(q2(irr_v)),
            }
        # 反解 0% / 8% 所需退出 PE
        def req_pe(target_r: Decimal) -> Decimal:
            pv_div = sum(d / ((1 + target_r) ** t) for t, d in enumerate(dps_l, start=1))
            need_exit = (close_price - pv_div) * ((1 + target_r) ** 3)
            return need_exit / eps_29e

        irr_matrix[sname] = {
            "eps_29e": str(q4(eps_29e)),
            "cum_dps_3y": str(q2(sum(dps_l))),
            "exits": res_exit,
            "breakeven_pe_0pct": str(q2(req_pe(D("0.00")))),
            "target_pe_8pct": str(q2(req_pe(D("0.08")))),
            "target_pe_10pct": str(q2(req_pe(D("0.10")))),
        }

    # =========================================================================
    # 5. 模块五：7 期前十大股东演变与五大自然人信用账户集群审计
    # =========================================================================
    # 直接源自已核定期报告 PDF（24AR p.80, 25H1 p.40, 25Q3 p.4-5, 25AR p.76, 26Q1 p.3-4, 26H1 p.37-38, 26Q3 p.4-5）
    sh_7p = [
        {"period": "24YE", "holders": 72729, "ctrl_pct": "50.12", "hkscc_wan": 3217.93, "shi_wan": 5515.72, "qiao_wan": 3227.83, "zhanglg_wan": None, "wu_wan": None, "zhangjf_wan": None, "note": "含社保112组合3,188万股、易方达医药2,188万股、华泰300 2,050万股"},
        {"period": "25H1", "holders": 77875, "ctrl_pct": "50.12", "hkscc_wan": 4404.75, "shi_wan": 5515.72, "qiao_wan": 3744.00, "zhanglg_wan": 1806.91, "wu_wan": None, "zhangjf_wan": None, "note": "乔晓辉增+516万股，张利国新进前十"},
        {"period": "25Q3", "holders": 79044, "ctrl_pct": "50.12", "hkscc_wan": 5433.12, "shi_wan": 5515.72, "qiao_wan": 3744.00, "zhanglg_wan": 1813.23, "wu_wan": None, "zhangjf_wan": None, "note": "陆股通达近7期峰值2.75%"},
        {"period": "25YE", "holders": 85233, "ctrl_pct": "50.12", "hkscc_wan": 5220.46, "shi_wan": 5515.72, "qiao_wan": 3744.00, "zhanglg_wan": 1813.23, "wu_wan": None, "zhangjf_wan": None, "note": "股东户数+7.8%，指数基金普遍减持"},
        {"period": "26Q1", "holders": 88197, "ctrl_pct": "50.12", "hkscc_wan": 3873.12, "shi_wan": 5515.72, "qiao_wan": 3744.00, "zhanglg_wan": 1813.23, "wu_wan": 1061.11, "zhangjf_wan": 1040.15, "note": "北京所0.95%划转中生；吴永强/张俊发新进，陆股通大幅减持-1,347万股"},
        {"period": "26H1", "holders": 84920, "ctrl_pct": "50.12", "hkscc_wan": 3967.10, "shi_wan": 5515.72, "qiao_wan": 4173.30, "zhanglg_wan": 1813.23, "wu_wan": 1061.11, "zhangjf_wan": 1040.15, "note": "乔晓辉逆势再增+429万股；天弘生物医药新进"},
        {"period": "26Q3", "holders": 85895, "ctrl_pct": "50.12", "hkscc_wan": 3930.79, "shi_wan": 5515.72, "qiao_wan": 4173.30, "zhanglg_wan": 1815.62, "wu_wan": 1061.11, "zhangjf_wan": 1040.15, "note": "张利国微增+2.4万股；5大自然人合计占总股本6.88%"},
    ]

    credit_5_26q3 = [
        {"name": "石雯", "total_sh": 55157206, "credit_sh": 55157206},
        {"name": "乔晓辉", "total_sh": 41733005, "credit_sh": 41733005},
        {"name": "张利国", "total_sh": 18156184, "credit_sh": 12404080},
        {"name": "吴永强", "total_sh": 10611098, "credit_sh": 10298098},
        {"name": "张俊发", "total_sh": 10401480, "credit_sh": 10401480},
    ]
    c5_total_sh = sum(D(x["total_sh"]) for x in credit_5_26q3)
    c5_credit_sh = sum(D(x["credit_sh"]) for x in credit_5_26q3)
    c5_credit_mcap_yi = c5_credit_sh * close_price / YI
    c5_credit_pct_total = c5_credit_sh / shares * 100
    c5_credit_pct_ff = c5_credit_sh / free_float_shares * 100
    avg_d20_amt_yi = D(liq_stats["d20"]["avg_daily_amt_yi"])
    avg_d60_amt_yi = D(liq_stats["d60"]["avg_daily_amt_yi"])
    check("credit_5_total_sh", c5_total_sh, D("136058973"))
    check("credit_5_credit_sh", c5_credit_sh, D("129993869"))
    check("credit_5_mcap_yi", q2(c5_credit_mcap_yi), D("14.44"))

    credit_summary = {
        "individuals": [
            {
                **x,
                "credit_ratio_pct": str(q2(D(x["credit_sh"]) / D(x["total_sh"]) * 100)),
                "credit_mcap_yi": str(q2(D(x["credit_sh"]) * close_price / YI)),
            }
            for x in credit_5_26q3
        ],
        "sum_total_shares": int(c5_total_sh),
        "sum_total_pct_of_shares": str(q2(c5_total_sh / shares * 100)),
        "sum_credit_shares": int(c5_credit_sh),
        "sum_credit_pct_of_shares": str(q2(c5_credit_pct_total)),
        "sum_credit_pct_of_free_float": str(q2(c5_credit_pct_ff)),
        "sum_credit_mcap_yi": str(q2(c5_credit_mcap_yi)),
        "days_to_absorb_at_d20_amt": str(q2(c5_credit_mcap_yi / avg_d20_amt_yi)),
        "days_to_absorb_at_d60_amt": str(q2(c5_credit_mcap_yi / avg_d60_amt_yi)),
        "note": "信用证券账户持股含自有担保品转入+融资买入两部分；同期全市场两融披露融资余额11.67亿元，不可将14.44亿元全部等同于融资负债",
    }

    # =========================================================================
    # 输出结构化 JSON 与汇总校验结果
    # =========================================================================
    payload = {
        "meta": {
            "company": "天坛生物 (600161.SH)",
            "chapter": "第 4 章：估值体系、11.11 元现价反推与国内外血制品龙头穿透横比",
            "valuation_date": "2026-12-18",
            "close_price": str(close_price),
            "shares": str(shares),
            "market_cap_yi": str(q4(mcap_yi)),
            "fx_anchor_20261218_safe": {k: str(v) for k, v in fx.items()},
            "disclaimer": "仅供基本面与估值框架研究参考，不构成投资建议，不设目标价，不分配主观概率。",
        },
        "tiantan_frozen_multiples": {
            "pb_26q3": str(q4(pb_26q3)),
            "ptbv_26q3": str(q4(ptbv_26q3)),
            "pb_extreme_impairment": str(D(imp_scen["极端"]["adj_pb_at_11_11"])),
            "pe_ttm": str(q2(mcap_yi / ttm_np_p_yi)),
            "pe_ttm_kfe": str(q2(mcap_yi / ttm_np_kfe_yi)),
            "pe_ttm_rd_adj_net": rd_res["implied_pe_net"],
            "pe_ttm_rd_adj_gross": rd_res["implied_pe_gross"],
            "pe_fy25": str(q2(mcap_yi / fy25_np_p_yi)),
            "pe_fy24_peak": str(q2(mcap_yi / fy24_np_p_yi)),
            "ev_attr_yi": str(q4(ev_attr_yi)),
            "ev_attr_strict_yi": str(q4(ev_attr_strict_yi)),
            "ev_consol_yi": str(q4(ev_consol_yi)),
            "ev_firm_incl_minority_yi": str(q4(ev_firm_yi)),
            "ex_cash_pe_attr": str(q2(ev_attr_yi / ttm_np_p_yi)),
            "ex_cash_pe_attr_rd_gross": str(q2(ev_attr_yi / D(rd_res["np_adj_gross_yi"]))),
            "pbt_ttm_yi": str(q4(pbt_ttm_yi)),
            "int_exp_ttm_yi": str(q4(int_exp_ttm_yi)),
            "da_ttm_26h1_est_yi": str(q4(da_ttm_26h1_yi)),
            "ebitda_ttm_consol_est_yi": str(q4(ebitda_ttm_yi)),
            "ev_firm_to_ebitda": str(q2(ev_firm_to_ebitda)),
            "ev_attr_to_ebitda_74pct": str(q2(ev_attr_to_ebitda_attr)),
            "mcap_per_ton_consol_wan": str(q2(mcap_per_ton_consol)),
            "mcap_per_ton_attr_wan": str(q2(mcap_per_ton_attr)),
            "ev_per_ton_consol_wan": str(q2(ev_per_ton_consol)),
            "ev_per_ton_attr_wan": str(q2(ev_per_ton_attr)),
            "ev_strict_per_ton_attr_wan": str(q2(ev_strict_per_ton_attr)),
            "div_yield_fy25_pct": str(q2(D("3.9547") / mcap_yi * 100)),
            "div_yield_ttm_impl_pct": str(q2(D("2.9661") / mcap_yi * 100)),
            "roe_ttm_pct": str(q2(ttm_roe_pct)),
            "roe_ttm_rd_adj_gross_pct": str(q2(ttm_roe_rd_gross_pct)),
            "cash_int_after_tax_yi": str(q4(cash_int_after_tax_yi)),
        },
        "module1_pit_history_and_liquidity": {
            "window_full_2021_2026": {
                "start": tiantan_k[0][0], "end": tiantan_k[-1][0], "days": len(tiantan_k),
                "pe_pit": percentile_stats(pit_pe_all, pit_pe_all[-1]),
                "pb_pit": percentile_stats(pit_pb_all, pit_pb_all[-1]),
                "ton_mcap_consol_wan_pit": percentile_stats(pit_ton_all, pit_ton_all[-1]),
            },
            "window_3y_2024_2026": {
                "days": len(pit_pe_3y),
                "pe_pit": percentile_stats(pit_pe_3y, pit_pe_3y[-1]),
                "pb_pit": percentile_stats(pit_pb_3y, pit_pb_3y[-1]),
                "ton_mcap_consol_wan_pit": percentile_stats(pit_ton_3y, pit_ton_3y[-1]),
            },
            "ytd_2026_unadj_price_chg_pct": {
                "tiantan_600161": str(q2(tt_ytd_chg)),
                "hualan_002007": str(q2(hl_ytd_chg)),
                "raas_002252": str(q2(rl_ytd_chg)),
                "tiantan_52w_dd_from_high_qfq_pct": str(q2(dd_from_high)),
                "tiantan_52w_up_from_low_qfq_pct": str(q2(up_from_low)),
            },
            "liquidity_and_turnover": liq_stats,
            "margin_trading_1y": margin_stats,
        },
        "module2_domestic_6_peers": {
            "peers": dom_peers,
            "raas_ev_ex_gds": {
                "ex_gds_12x_ttm_yi": str(q2(rl_ev_ex_gds_12x)),
                "ex_gds_12x_ton_wan": str(q2(rl_ev_ex_gds_12x * WAN / D("2000"))),
                "ex_gds_book_yi": str(q2(rl_ev_ex_gds_book)),
                "ex_gds_book_ton_wan": str(q2(rl_ev_ex_gds_book * WAN / D("2000"))),
            },
        },
        "module3_international_3_peers": intl_peers,
        "module4_reverse_valuation_and_irr": {
            "pb_roe_matrix": pb_roe_matrix,
            "reverse_dcf_perpetual": rev_dcf_perpetual,
            "reverse_dcf_2stage_10y": rev_dcf_2stage,
            "forward_dcf_conditional_map": fwd_dcf_map,
            "sotp_and_peer_anchors": sotp_anchors,
            "steady_np_by_pe_px_matrix": pe_np_matrix,
            "irr_2026_2029e_matrix": irr_matrix,
        },
        "module5_shareholders_and_credit_cluster": {
            "history_7p": sh_7p,
            "credit_5_cluster_26q3": credit_summary,
        },
        "assertions": {
            "total": len(checks),
            "passed": sum(1 for c in checks if c["passed"]),
            "failed": sum(1 for c in checks if not c["passed"]),
            "details": checks,
        },
    }

    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE: {payload['assertions']['passed']}/{payload['assertions']['total']} passed, {payload['assertions']['failed']} failed.")
    print(f"Saved: {OUT_JSON}")

    # Quick summary print for verification
    m1 = payload["module1_pit_history_and_liquidity"]
    print("\n--- PIT FULL (2021-2026) ---")
    for k in ["pe_pit", "pb_pit", "ton_mcap_consol_wan_pit"]:
        print(k, m1["window_full_2021_2026"][k])
    print("\n--- PIT 3Y (2024-2026) ---")
    for k in ["pe_pit", "pb_pit", "ton_mcap_consol_wan_pit"]:
        print(k, m1["window_3y_2024_2026"][k])
    print("\n--- LIQUIDITY & MARGIN ---")
    print("liq:", m1["liquidity_and_turnover"])
    print("margin:", m1["margin_trading_1y"])
    print("\n--- EBITDA & MULTIPLES ---")
    print("EBITDA TTM:", payload["tiantan_frozen_multiples"]["ebitda_ttm_consol_est_yi"], "EV_firm/EBITDA:", payload["tiantan_frozen_multiples"]["ev_firm_to_ebitda"])
    print("\n--- INTL PEERS ---")
    for k, v in intl_peers.items():
        print(k, v)


if __name__ == "__main__":
    main()
