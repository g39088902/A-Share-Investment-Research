#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""联芸科技（688449.SH）第三章纯标准库 28 位 Decimal 零残差复算脚本。

覆盖模块：
1. 真实 FCF 四层还原（FY21/FY22–TTM(26Q3)）、单季现金流解剖（26Q1/26Q2/26Q3/25Q3）与收现比；
2. 间接法 OCF 调节表（FY22–26H1）与仁芯致远预收 2,290.42 万闭环核销；
3. 营运资金周转天数（DSO/DIO/DPO/预付天数/CCC）、预付 19.95× 与存货/应收排雷 + 8.98 亿备货 4×4 跌价压测；
4. 滨江总部大楼全链路会计追踪（投房→固资）与 26Q3 1,967.17 万公允差额零残差破案 + 美元净敞口汇兑弹性；
5. 研发费用明细与会计质量、零税率双层护盾（DTA/DTL 互抵 + 2027 到期窗口 + 高新失败/盛合变现测算）与政府补助退坡悬崖；
6. 流动性分级穿透（对比官方 9.68 亿最低现金保有量）、2027E 跑道 3×4 压测矩阵与跨章锚点零分差勾稽。

数据来源：仓内 39 份 CNINFO 官方 PDF 原件 + 立项/第 1/第 2 章复算 JSON。
"""

from __future__ import annotations

import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(BASE_DIR, "联芸科技_第三章资产负债表高研发零税率与FCF复算_20261223.json")

CHECKS_PASSED = 0
CHECKS_FAILED = 0
CHECK_LOG: list[dict] = []


def D(val: str | int | float) -> Decimal:
    return Decimal(str(val))


def q2(x: Decimal) -> float:
    return float(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def q4(x: Decimal) -> float:
    return float(x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def assert_close(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.02")) -> None:
    global CHECKS_PASSED, CHECKS_FAILED
    diff = abs(actual - expected)
    ok = diff <= tol
    if ok:
        CHECKS_PASSED += 1
    else:
        CHECKS_FAILED += 1
    CHECK_LOG.append({
        "name": name,
        "actual": str(actual.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
        "expected": str(expected.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
        "diff": str(diff.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
        "ok": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}")


def assert_true(name: str, cond: bool, detail: str = "") -> None:
    global CHECKS_PASSED, CHECKS_FAILED
    if cond:
        CHECKS_PASSED += 1
    else:
        CHECKS_FAILED += 1
    CHECK_LOG.append({"name": name, "ok": cond, "detail": detail})
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")


def main() -> None:
    # Load cross-chapter anchors
    with open(os.path.join(BASE_DIR, "联芸科技_立项复算_20261223.json"), "r", encoding="utf-8") as f:
        setup = json.load(f)
    with open(os.path.join(BASE_DIR, "联芸科技_第一章业务全景与客户绑定复算_20261223.json"), "r", encoding="utf-8") as f:
        ch1 = json.load(f)
    with open(os.path.join(BASE_DIR, "联芸科技_第二章第二曲线与梦想期权复算_20261223.json"), "r", encoding="utf-8") as f:
        ch2 = json.load(f)

    # All monetary values below are in 人民币万元 (yuan / 10,000) unless noted _yuan.
    WAN = D("10000")
    YI = D("100000000")

    # =========================================================================
    # MODULE 1: Direct Cash Flow Statement & Four-Layer FCF (yuan exact)
    # =========================================================================
    # Exact yuan figures directly extracted from CNINFO PDFs:
    # Prospectus p.167-168 (FY21, FY22, FY23); 24AR p.123 (FY24); 25AR p.119-120 (FY25);
    # 25H1 p.81; 25Q3 p.11-12 (9M25); 26Q1 p.11-12; 26H1 p.81-82; 26Q3 p.11-12 (9M26).
    is_yuan = {
        "FY22": {"rev": D("573090360.86"), "cost": D("344138690.22"), "np": D("-79160562.21"), "rd": D("252736622.44"), "other_inc": D("17198512.66")},
        "FY23": {"rev": D("1033736244.79"), "cost": D("561745990.54"), "np": D("52229636.63"), "core_np": D("31050000.00"), "rd": D("379712277.25"), "other_inc": D("35712819.12")},
        "FY24": {"rev": D("1173783923.29"), "cost": D("616566322.82"), "np": D("118058640.59"), "core_np": D("44070000.00"), "rd": D("425184774.27"), "other_inc": D("101332815.23")},
        "FY25": {"rev": D("1327129441.63"), "cost": D("644616333.34"), "np": D("142158465.39"), "core_np": D("101550000.00"), "rd": D("502770241.70"), "other_inc": D("73075856.25")},
        "25H1": {"rev": D("609721474.32"), "cost": D("294760846.40"), "np": D("56134963.73"), "rd": D("249308018.41"), "other_inc": D("38650285.33")},
        "9M25": {"rev": D("920874439.52"), "cost": D("447557771.16"), "np": D("90056656.92"), "core_np": D("62140000.00"), "rd": D("364728189.21"), "other_inc": D("53157976.05")},
        "26Q1": {"rev": D("355275119.99"), "cost": D("172460288.70"), "np": D("8860305.34"), "core_np": D("6070000.00"), "rd": D("146931964.93"), "other_inc": D("8984794.90")},
        "26H1": {"rev": D("854109397.31"), "cost": D("428313474.54"), "np": D("519551700.50"), "core_np": D("56530000.00"), "rd": D("303887507.30"), "other_inc": D("20463414.36")},
        "9M26": {"rev": D("1369086052.45"), "cost": D("683468160.91"), "np": D("326397483.41"), "core_np": D("70056143.20"), "rd": D("516059060.35"), "other_inc": D("25080285.98")},
    }
    # Derive 26Q2, 26Q3, 25Q3, TTM_26Q3
    for k_out, k_tot, k_sub in [("26Q2", "26H1", "26Q1"), ("26Q3", "9M26", "26H1"), ("25Q3", "9M25", "25H1")]:
        is_yuan[k_out] = {f: is_yuan[k_tot][f] - is_yuan[k_sub][f] for f in ["rev", "cost", "np", "rd", "other_inc"]}
    is_yuan["26Q3"]["core_np"] = D("13530989.36")
    assert_close("26Q3_core_np_check", is_yuan["9M26"]["core_np"] - is_yuan["26H1"]["core_np"], is_yuan["26Q3"]["core_np"], D("6000"))
    is_yuan["26Q2"]["core_np"] = is_yuan["26H1"]["core_np"] - is_yuan["26Q1"]["core_np"]
    is_yuan["TTM_26Q3"] = {
        f: is_yuan["FY25"][f] + is_yuan["9M26"][f] - is_yuan["9M25"][f]
        for f in ["rev", "cost", "np", "core_np", "rd", "other_inc"]
    }
    # Cross-check with setup JSON
    assert_close("setup_ttm_rev", is_yuan["TTM_26Q3"]["rev"] / YI, D(setup["income_statement_yi"]["TTM_26Q3"]["rev"]), D("0.0005"))
    assert_close("setup_ttm_core_np", is_yuan["TTM_26Q3"]["core_np"] / YI, D(setup["income_statement_yi"]["TTM_26Q3"]["core_attrib"]), D("0.0005"))
    assert_close("setup_ttm_rd", is_yuan["TTM_26Q3"]["rd"] / YI, D(setup["income_statement_yi"]["TTM_26Q3"]["rd"]), D("0.0005"))
    assert_close("setup_26q3_rd", is_yuan["26Q3"]["rd"] / YI, D(setup["income_statement_yi"]["26Q3"]["rd"]), D("0.0005"))

    cf_yuan = {
        "FY22": {
            "sales_cash": D("722479438.41"), "tax_refund": D("32697965.22"), "other_in": D("149221596.80"),
            "buy_cash": D("602709924.57"), "staff_cash": D("231120716.74"), "tax_paid": D("1852196.50"), "other_out": D("68408616.70"),
            "ocf": D("307545.92"), "capex": D("33991007.30"), "govt_cash": D("93775000.00"),  # Prospectus p.250 deferred inc added 9,377.50万
        },
        "FY23": {
            "sales_cash": D("1059483525.39"), "tax_refund": D("0.00"), "other_in": D("41718819.39"),
            "buy_cash": D("558693961.08"), "staff_cash": D("276991406.46"), "tax_paid": D("5660455.76"), "other_out": D("86960292.37"),
            "ocf": D("172896229.11"), "capex": D("78848374.19"), "govt_cash": D("32619060.83"),
        },
        "FY24": {
            "sales_cash": D("1170401687.31"), "tax_refund": D("44133985.55"), "other_in": D("56322469.14"),
            "buy_cash": D("865476871.01"), "staff_cash": D("304420429.17"), "tax_paid": D("7001998.81"), "other_out": D("116527052.44"),
            "ocf": D("-22568209.43"), "capex": D("76438719.83"), "govt_cash": D("46931223.60"),
        },
        "FY25": {
            "sales_cash": D("2010257765.74"), "tax_refund": D("77179457.86"), "other_in": D("87175567.86"),
            "buy_cash": D("1485239304.41"), "staff_cash": D("337805758.06"), "tax_paid": D("8187121.21"), "other_out": D("188045133.21"),
            "ocf": D("155335474.57"), "capex": D("59638603.60"), "govt_cash": D("68736369.78"),
        },
        "25H1": {
            "sales_cash": D("1024798975.18"), "tax_refund": D("13635284.92"), "other_in": D("50881426.78"),
            "buy_cash": D("791733398.69"), "staff_cash": D("180889860.90"), "tax_paid": D("7626576.66"), "other_out": D("127035293.41"),
            "ocf": D("-17969442.78"), "capex": D("24817032.28"), "govt_cash": D("41967512.80"),
        },
        "9M25": {
            "sales_cash": D("1551878741.79"), "tax_refund": D("61344943.21"), "other_in": D("65795040.67"),
            "buy_cash": D("1136485263.52"), "staff_cash": D("256986377.39"), "tax_paid": D("7783530.89"), "other_out": D("169124017.89"),
            "ocf": D("108639535.98"), "capex": D("44949672.92"),
        },
        "26Q1": {
            "sales_cash": D("916551270.13"), "tax_refund": D("501383.69"), "other_in": D("2981495.83"),
            "buy_cash": D("700628291.02"), "staff_cash": D("85931180.84"), "tax_paid": D("3246041.23"), "other_out": D("40695207.56"),
            "ocf": D("89533429.00"), "capex": D("375008841.73"),
        },
        "26H1": {
            "sales_cash": D("1862517058.78"), "tax_refund": D("40748268.16"), "other_in": D("11177609.26"),
            "buy_cash": D("1455673102.06"), "staff_cash": D("238622821.29"), "tax_paid": D("5363311.06"), "other_out": D("80090927.60"),
            "ocf": D("134692774.19"), "capex": D("419721989.04"), "govt_cash": D("9083726.08"),
        },
        "9M26": {
            "sales_cash": D("2508825842.75"), "tax_refund": D("80757267.45"), "other_in": D("13131961.36"),
            "buy_cash": D("2080053052.83"), "staff_cash": D("353427934.57"), "tax_paid": D("6658810.70"), "other_out": D("201965007.07"),
            "ocf": D("-39389733.61"), "capex": D("479849169.94"),
        },
    }

    # Verify direct cash flow identity for all raw periods
    for p, d in cf_yuan.items():
        in_tot = d["sales_cash"] + d["tax_refund"] + d["other_in"]
        out_tot = d["buy_cash"] + d["staff_cash"] + d["tax_paid"] + d["other_out"]
        assert_close(f"cf_identity_{p}", in_tot - out_tot, d["ocf"], D("0.01"))

    # Derive single quarters & TTM
    cf_fields = ["sales_cash", "tax_refund", "other_in", "buy_cash", "staff_cash", "tax_paid", "other_out", "ocf", "capex"]
    for k_out, k_tot, k_sub in [("26Q2", "26H1", "26Q1"), ("26Q3", "9M26", "26H1"), ("25Q3", "9M25", "25H1")]:
        cf_yuan[k_out] = {f: cf_yuan[k_tot][f] - cf_yuan[k_sub][f] for f in cf_fields}
    cf_yuan["TTM_26Q3"] = {f: cf_yuan["FY25"][f] + cf_yuan["9M26"][f] - cf_yuan["9M25"][f] for f in cf_fields}
    # Estimate 26Q3 govt cash using 26Q3 other_in = 195.44万 (all non-grant + grant upper bound)
    cf_yuan["26Q3"]["govt_cash_upper"] = cf_yuan["26Q3"]["other_in"]  # 1,954,352.10 yuan
    cf_yuan["9M26"]["govt_cash_upper"] = cf_yuan["26H1"]["govt_cash"] + cf_yuan["26Q3"]["other_in"]
    cf_yuan["TTM_26Q3"]["govt_cash_est"] = (
        cf_yuan["FY25"]["govt_cash"] - cf_yuan["25H1"]["govt_cash"]
        + cf_yuan["26H1"]["govt_cash"] + D("0")
    )  # conservative: omit 25Q3/26Q3 undisclosed split; note 25H2 total govt_cash = 26,768,856.98
    hq_ipo_spent = D("349122356.04")  # 2026H1 IPO fund report p.9 exact
    assert_close("hq_ipo_vs_setup", hq_ipo_spent / YI, D(setup["cash_flow_yi"]["hq_ipo_spent_26h1"]), D("0.0005"))

    # Also cross-check 26H1 & 9M26 & TTM OCF/Capex vs setup JSON
    assert_close("setup_ttm_ocf", cf_yuan["TTM_26Q3"]["ocf"] / YI, D(setup["cash_flow_yi"]["TTM_26Q3_ocf"]), D("0.0005"))
    assert_close("setup_ttm_capex", cf_yuan["TTM_26Q3"]["capex"] / YI, D(setup["cash_flow_yi"]["TTM_26Q3_capex"]), D("0.0005"))
    assert_close("setup_9m26_ocf", cf_yuan["9M26"]["ocf"] / YI, D(setup["cash_flow_yi"]["9M26"]["ocf"]), D("0.0005"))

    # Note on cash receipts ratio vs revenue: explain why 25/26 sales_cash >> rev (agency/VAT/export?)
    # Wait: 25FY sales_cash = 20.10亿 vs rev 13.27亿 (151.5%!), 26H1 sales_cash = 18.63亿 vs rev 8.54亿 (218.1%!)!
    # Check Prospectus/25AR: 销售商品收到现金 + 购买商品支付现金 both huge in 25/26 because of 13% VAT + gross-settled pass-through/代购 or wafer/OSAT netting?
    # Let's quantify exact ratio AND net (sales_cash - buy_cash) vs gross profit!
    fcf_table_wan = {}
    for p in ["FY22", "FY23", "FY24", "FY25", "25H1", "25Q3", "9M25", "26Q1", "26Q2", "26H1", "26Q3", "9M26", "TTM_26Q3"]:
        d = cf_yuan[p]
        rev = is_yuan[p]["rev"]
        gp = rev - is_yuan[p]["cost"]
        ocf = d["ocf"]
        capex = d["capex"]
        fcf_raw = ocf - capex
        hq_add = hq_ipo_spent if p in ["26Q1", "26H1", "9M26", "TTM_26Q3"] else D("0")
        fcf_ex_hq = fcf_raw + hq_add
        govt_c = d.get("govt_cash")
        fcf_pure = (fcf_ex_hq - govt_c) if govt_c is not None else None
        net_trade_cash = d["sales_cash"] - d["buy_cash"]
        entry = {
            "rev_wan": q2(rev / WAN),
            "gp_wan": q2(gp / WAN),
            "sales_cash_wan": q2(d["sales_cash"] / WAN),
            "buy_cash_wan": q2(d["buy_cash"] / WAN),
            "net_trade_cash_wan": q2(net_trade_cash / WAN),
            "staff_cash_wan": q2(d["staff_cash"] / WAN),
            "tax_refund_wan": q2(d["tax_refund"] / WAN),
            "tax_paid_wan": q2(d["tax_paid"] / WAN),
            "other_in_wan": q2(d["other_in"] / WAN),
            "other_out_wan": q2(d["other_out"] / WAN),
            "ocf_wan": q2(ocf / WAN),
            "capex_wan": q2(capex / WAN),
            "fcf_raw_wan": q2(fcf_raw / WAN),
            "fcf_ex_hq_wan": q2(fcf_ex_hq / WAN),
            "govt_cash_wan": q2(govt_c / WAN) if govt_c is not None else None,
            "fcf_pure_ex_hq_govt_wan": q2(fcf_pure / WAN) if fcf_pure is not None else None,
            "sales_cash_to_rev_pct": q2(d["sales_cash"] / rev * 100),
            "buy_cash_to_cost_pct": q2(d["buy_cash"] / is_yuan[p]["cost"] * 100),
            "net_trade_cash_to_gp_pct": q2(net_trade_cash / gp * 100),
            "fcf_ex_hq_margin_pct": q2(fcf_ex_hq / rev * 100),
        }
        if p in ["FY23", "FY24", "FY25", "9M25", "26Q1", "26Q2", "26H1", "26Q3", "9M26", "TTM_26Q3"]:
            cnp = is_yuan[p]["core_np"]
            entry["core_np_wan"] = q2(cnp / WAN)
            entry["ocf_to_core_np_x"] = q2(ocf / cnp)
        fcf_table_wan[p] = entry

    # Key assertions on 26Q3 single quarter cash flow
    assert_close("26q3_ocf_exact_wan", cf_yuan["26Q3"]["ocf"] / WAN, D("-17408.25"), D("0.05"))
    assert_close("26q3_sales_cash_wan", cf_yuan["26Q3"]["sales_cash"] / WAN, D("64630.88"), D("0.05"))
    assert_close("26q3_buy_cash_wan", cf_yuan["26Q3"]["buy_cash"] / WAN, D("62438.00"), D("0.05"))
    assert_close("26q3_staff_cash_wan", cf_yuan["26Q3"]["staff_cash"] / WAN, D("11480.51"), D("0.05"))
    assert_close("26q3_other_out_wan", cf_yuan["26Q3"]["other_out"] / WAN, D("12187.41"), D("0.05"))
    assert_close("26q3_net_trade_cash_wan", (cf_yuan["26Q3"]["sales_cash"] - cf_yuan["26Q3"]["buy_cash"]) / WAN, D("2192.88"), D("0.05"))
    assert_close("26q3_capex_wan", cf_yuan["26Q3"]["capex"] / WAN, D("6012.72"), D("0.05"))
    assert_close("26q3_fcf_wan", (cf_yuan["26Q3"]["ocf"] - cf_yuan["26Q3"]["capex"]) / WAN, D("-23420.97"), D("0.05"))
    # Cumulative FY22-26H1 pure FCF (ex HQ & ex govt cash)
    cum_pure_fy22_25 = sum(
        (cf_yuan[p]["ocf"] - cf_yuan[p]["capex"] - cf_yuan[p]["govt_cash"]) for p in ["FY22", "FY23", "FY24", "FY25"]
    )
    cum_pure_fy22_26h1 = cum_pure_fy22_25 + (cf_yuan["26H1"]["ocf"] - cf_yuan["26H1"]["capex"] + hq_ipo_spent - cf_yuan["26H1"]["govt_cash"])
    cum_raw_fy22_25 = sum((cf_yuan[p]["ocf"] - cf_yuan[p]["capex"]) for p in ["FY22", "FY23", "FY24", "FY25"])
    cum_govt_fy22_25 = sum(cf_yuan[p]["govt_cash"] for p in ["FY22", "FY23", "FY24", "FY25"])
    assert_close("cum_pure_fy22_25_check", cum_pure_fy22_25, cum_raw_fy22_25 - cum_govt_fy22_25, D("0.01"))
    assert_true("cum_pure_fy22_26h1_negative", cum_pure_fy22_26h1 < 0, f"cum_pure={cum_pure_fy22_26h1/WAN:.2f}万")
    # 4-year FY22-FY25 govt cash vs FCF
    assert_true("govt_cash_exceeds_raw_fcf_fy22_25", cum_govt_fy22_25 > cum_raw_fy22_25,
                f"govt={cum_govt_fy22_25/WAN:.2f}万 > raw_fcf={cum_raw_fy22_25/WAN:.2f}万")

    # =========================================================================
    # MODULE 2: Indirect OCF Reconciliation (FY22-26H1) & Renxin 2,290.42万
    # =========================================================================
    # Exact yuan from 24AR p.197, 25AR p.191, 26H1 p.156, Prospectus p.257 (wan), Inquiry p.58-59 (wan)
    indirect_wan = {
        "FY22": {
            "np": D("-7916.06"), "impair_asset": D("1608.51"), "impair_credit": D("101.99"),
            "da_fa": D("1959.73"), "da_rou": D("559.83"), "da_int": D("219.75"), "da_lt": D("72.48"),
            "disp_loss": D("26.94"), "scrap_loss": D("44.05"), "fv_loss": D("70.00"),
            "fin_exp": D("159.84"), "inv_loss": D("-204.57"), "sbc": D("3438.35"),
            "d_inv": D("-15059.80"), "d_ar": D("2559.77"), "d_ap": D("12389.94"), "ocf": D("30.75"),
        },
        "FY23": {
            "np": D("5222.9637"), "impair_asset": D("650.7496"), "impair_credit": D("78.4264"),
            "da_fa": D("2947.1743"), "da_rou": D("700.4170"), "da_int": D("1309.7334"), "da_lt": D("127.0278"),
            "disp_loss": D("0.00"), "scrap_loss": D("128.6150"), "fv_loss": D("3.5423"),
            "fin_exp": D("334.9168"), "inv_loss": D("-64.5099"), "sbc": D("4874.3208"),
            "d_inv": D("20996.9097"), "d_ar": D("-19752.7695"), "d_ap": D("-267.8946"), "ocf": D("17289.6229"),
        },
        "FY24": {
            "np": D("11805.8641"), "impair_asset": D("1293.0919"), "impair_credit": D("721.7314"),
            "da_fa": D("3503.6939"), "da_rou": D("662.7252"), "da_int": D("1974.2372"), "da_lt": D("115.1574"),
            "disp_loss": D("2.9716"), "scrap_loss": D("13.1297"), "fv_loss": D("1.3691"),
            "fin_exp": D("481.4210"), "inv_loss": D("-77.7217"), "sbc": D("3932.1872"),
            "d_inv": D("-13894.5162"), "d_ar": D("-18127.4665"), "d_ap": D("5335.3040"), "ocf": D("-2256.8209"),
        },
        "FY25": {
            "np": D("14215.8465"), "impair_asset": D("307.2164"), "impair_credit": D("-652.7980"),
            "da_fa": D("3932.6178"), "da_rou": D("726.2536"), "da_int": D("1803.8943"), "da_lt": D("108.4959"),
            "disp_loss": D("0.00"), "scrap_loss": D("1.7699"), "fv_loss": D("-528.5592"),
            "fin_exp": D("382.6115"), "inv_loss": D("-147.7205"), "sbc": D("5353.9983"),
            "d_inv": D("-27060.0755"), "d_ar": D("15596.5940"), "d_ap": D("1493.4026"), "ocf": D("15533.5475"),
        },
        "26Q1": {
            "np": D("886.03"), "impair_asset": D("176.60"), "impair_credit": D("151.88"),
            "da_fa": D("1049.81"), "da_rou": D("189.03"), "da_int": D("517.35"), "da_lt": D("24.67"),
            "disp_loss": D("0.00"), "scrap_loss": D("2.23"), "fv_loss": D("-28.25"),
            "fin_exp": D("85.22"), "inv_loss": D("-55.49"), "sbc": D("1346.00"),
            "d_inv": D("-1617.79"), "d_ar": D("3388.30"), "d_ap": D("2837.75"), "ocf": D("8953.34"),
        },
        "26H1": {
            "np": D("51955.1701"), "impair_asset": D("607.4332"), "impair_credit": D("45.0176"),
            "da_fa": D("2215.3842"), "da_rou": D("416.1664"), "da_int": D("1045.3991"), "da_lt": D("61.5143"),
            "disp_loss": D("-2.1265"), "scrap_loss": D("3.0744"), "fv_loss": D("-45642.0110"),
            "fin_exp": D("157.9691"), "inv_loss": D("-92.5749"), "sbc": D("3133.4879"),
            "d_inv": D("-6817.6657"), "d_ar": D("167.8663"), "d_ap": D("6215.1728"), "ocf": D("13469.2774"),
        },
    }
    indirect_summary = {}
    for p, d in indirect_wan.items():
        wc = d["d_inv"] + d["d_ar"] + d["d_ap"]
        non_cash = d["impair_asset"] + d["impair_credit"] + d["da_fa"] + d["da_rou"] + d["da_int"] + d["da_lt"] + d["disp_loss"] + d["scrap_loss"] + d["fv_loss"] + d["fin_exp"] + d["inv_loss"] + d["sbc"]
        recon = d["np"] + non_cash + wc
        assert_close(f"indirect_ocf_{p}", recon, d["ocf"], D("0.05"))
        indirect_summary[p] = {
            "np_wan": q2(d["np"]),
            "da_total_wan": q2(d["da_fa"] + d["da_rou"] + d["da_int"] + d["da_lt"]),
            "sbc_wan": q2(d["sbc"]),
            "fv_loss_adj_wan": q2(d["fv_loss"]),
            "wc_total_wan": q2(wc),
            "d_inv_wan": q2(d["d_inv"]),
            "d_ar_wan": q2(d["d_ar"]),
            "d_ap_wan": q2(d["d_ap"]),
            "ocf_before_wc_wan": q2(d["np"] + non_cash),
            "ocf_wan": q2(d["ocf"]),
        }
    # Verify 26H1 D&A matches setup
    assert_close("setup_26h1_da", (indirect_wan["26H1"]["da_fa"] + indirect_wan["26H1"]["da_rou"] + indirect_wan["26H1"]["da_int"] + indirect_wan["26H1"]["da_lt"]) / WAN, D(setup["cash_flow_yi"]["26H1"]["da"]), D("0.0005"))
    # Verify 26H1 SBC matches Ch2 / setup
    assert_close("26h1_sbc_check", indirect_wan["26H1"]["sbc"] / WAN, D("0.3133"), D("0.0005"))
    # 26Q2 implied indirect working capital
    q2_d_inv = indirect_wan["26H1"]["d_inv"] - indirect_wan["26Q1"]["d_inv"]
    q2_d_ar = indirect_wan["26H1"]["d_ar"] - indirect_wan["26Q1"]["d_ar"]
    q2_d_ap = indirect_wan["26H1"]["d_ap"] - indirect_wan["26Q1"]["d_ap"]
    assert_close("26q2_d_inv_wan", q2_d_inv, D("-5199.88"), D("0.05"))
    assert_close("26q2_d_ar_wan", q2_d_ar, D("-3220.43"), D("0.05"))
    assert_close("26q2_d_ap_wan", q2_d_ap, D("3377.42"), D("0.05"))

    # Renxin Zhiyuan 2,290.42万 prepayment reconciliation (26Q1 -> 26H1 -> 26Q3)
    renxin_q1_prepay = D("2290.42")
    cl_25ye_service = D("214.1910")
    cl_25ye_goods = D("1223.4677")
    cl_25ye_rebate = D("3082.1729")
    cl_25ye_lt = D("25.5118")
    cl_25ye_cur = D("4494.3199")
    assert_close("cl_25ye_sum", cl_25ye_service + cl_25ye_goods + cl_25ye_rebate - cl_25ye_lt, cl_25ye_cur, D("0.01"))
    cl_26h1_service = D("216.3510")
    cl_26h1_goods = D("6664.9814")
    cl_26h1_rebate = D("2588.4727")
    cl_26h1_cur = D("9444.2934")
    assert_close("cl_26h1_sum", cl_26h1_service + cl_26h1_goods + cl_26h1_rebate - cl_25ye_lt, cl_26h1_cur, D("0.01"))
    cl_26q1_cur = D("7000.3499")
    cl_26q3_cur = D("10558.9690")
    assert_close("renxin_share_of_26q1_ar_adj_pct", renxin_q1_prepay / indirect_wan["26Q1"]["d_ar"] * 100, D("67.60"), D("0.05"))
    # Total other business (tech service) revenue in 26H1 was ONLY 1,318.79万 (26H1 Note 61 p.148)!
    other_rev_26h1_wan = D("1318.7884")
    assert_true("renxin_exceeds_26h1_service_rev", renxin_q1_prepay > other_rev_26h1_wan,
                f"Renxin 2,290.42万 > total 26H1 other/service rev {other_rev_26h1_wan:.2f}万!")
    assert_true("renxin_exceeds_26h1_service_cl", renxin_q1_prepay > cl_26h1_service,
                f"Renxin 2,290.42万 >> 26H1 ending 预收服务款 {cl_26h1_service:.2f}万!")
    renxin_check = {
        "renxin_26q1_inc_wan": q2(renxin_q1_prepay),
        "renxin_pct_of_26q1_d_ar": q2(renxin_q1_prepay / indirect_wan["26Q1"]["d_ar"] * 100),
        "cl_25ye_cur_wan": q2(cl_25ye_cur),
        "cl_26q1_cur_wan": q2(cl_26q1_cur),
        "cl_26h1_cur_wan": q2(cl_26h1_cur),
        "cl_26q3_cur_wan": q2(cl_26q3_cur),
        "cl_26h1_service_wan": q2(cl_26h1_service),
        "cl_26h1_goods_wan": q2(cl_26h1_goods),
        "cl_26h1_rebate_wan": q2(cl_26h1_rebate),
        "cl_26h1_goods_inc_wan": q2(cl_26h1_goods - cl_25ye_goods),
        "cl_25ye_service_recognized_in_26h1_wan": 214.19,
        "total_26h1_other_rev_wan": q2(other_rev_26h1_wan),
        "renxin_minus_26h1_other_rev_wan": q2(renxin_q1_prepay - other_rev_26h1_wan),
    }

    # =========================================================================
    # MODULE 3: Working Capital Days, Prepayment 19.95x, Inventory 4x4 & AR
    # =========================================================================
    # Exact balances (wan) for FY21-26Q3
    bs_wan = {
        "21YE": {"cash": D("3775.07"), "wm": D("11391.29"), "ar_net": D("11591.27"), "prepay": D("517.67"), "inv_net": D("22039.75"), "ap": D("4750.98"), "cl": D("23.78")},
        "22YE": {"cash": D("6946.54"), "wm": D("5204.91"), "cd_1y": D("1001.19"), "ar_net": D("15691.07"), "ar_gross": D("15857.50"), "prepay": D("2807.76"), "inv_net": D("40345.20"), "ap": D("6067.70"), "cl": D("10342.40")},
        "23YE": {"cash": D("19886.95"), "wm": D("4201.37"), "cd_1y": D("0"), "ar_net": D("27274.99"), "ar_gross": D("27520.93"), "prepay": D("2395.18"), "inv_net": D("18259.12"), "inv_gross": D("20725.07"), "ap": D("4020.61"), "cl": D("2552.01")},
        "24YE": {"cash": D("118166.8647"), "wm": D("0"), "cd_1y": D("0"), "cd_lt": D("2065.2699"), "ar_net": D("44377.2075"), "ar_gross": D("45349.7596"), "prepay": D("362.6317"), "inv_net": D("30894.1014"), "inv_gross": D("34345.5330"), "ap": D("9714.4189"), "cl": D("2342.5070"), "def_inc": D("3334.4983"), "short_debt": D("8306.9403"), "long_debt": D("0"), "cur_lt_debt": D("1898.5170"), "lease_nc": D("1209.0323"), "lt_pay_nc": D("161.8626"), "assets": D("208647.9098"), "liab": D("37663.0892"), "eq": D("170984.8206")},
        "25Q3": {"cash": D("89281.2623"), "wm": D("29069.3630"), "cd_1y": D("2111.6425"), "ar_net": D("22513.4369"), "prepay": D("2290.9672"), "inv_net": D("62772.0038"), "ap": D("9963.7144"), "cl": D("9754.4651"), "def_inc": D("3004.1354"), "short_debt": D("10006.8530"), "long_debt": D("0"), "assets": D("227155.4818"), "liab": D("43198.3779"), "eq": D("183957.1039")},
        "25YE": {"cash": D("118918.3658"), "wm": D("0"), "cd_1y": D("3137.1219"), "cd_lt": D("5029.7425"), "ar_net": D("31249.6748"), "ar_gross": D("31562.6531"), "prepay": D("850.4227"), "inv_net": D("57651.8513"), "inv_gross": D("60000.0018"), "ap": D("12676.5905"), "cl": D("4494.3199"), "def_inc": D("2261.3566"), "short_debt": D("10008.0631"), "long_debt": D("0"), "cur_lt_debt": D("1822.8022"), "lease_nc": D("757.9282"), "lt_pay_nc": D("1632.6066"), "assets": D("235497.0788"), "liab": D("44927.5724"), "eq": D("190569.5064")},
        "26Q1": {"cash": D("87320.9675"), "wm": D("5560.9260"), "cd_1y": D("1016.7644"), "ar_net": D("30532.5170"), "ar_gross": D("30992.52"), "prepay": D("1236.9449"), "inv_net": D("59076.4398"), "inv_gross": D("60990.85"), "ap": D("14807.9382"), "cl": D("7000.3499"), "def_inc": D("1602.0871"), "short_debt": D("12009.6078"), "long_debt": D("0"), "other_nc_assets": D("40783.8901"), "assets": D("244978.9135"), "liab": D("52238.6836"), "eq": D("192740.2299")},
        "26H1": {"cash": D("72102.9669"), "wm": D("9233.7841"), "cd_1y": D("1024.2329"), "cd_lt": D("5086.7699"), "ar_net": D("34548.3815"), "ar_gross": D("34898.1418"), "prepay": D("5397.9296"), "inv_net": D("63856.1010"), "inv_gross": D("65995.0480"), "ap": D("20464.1939"), "cl": D("9444.2934"), "def_inc": D("1468.7342"), "short_debt": D("9007.6192"), "long_debt": D("0"), "cur_lt_debt": D("2061.4337"), "lease_nc": D("659.7165"), "lt_pay_nc": D("913.9125"), "other_nc_assets": D("5610.1608"), "assets": D("300277.3403"), "liab": D("57081.6953"), "eq": D("243195.6449")},
        "26Q3": {"cash": D("66292.1458"), "wm": D("11061.8727"), "cd_1y": D("1031.5425"), "ar_net": D("37494.7748"), "prepay": D("16967.8472"), "inv_net": D("72873.6017"), "ap": D("15359.3934"), "cl": D("10558.9690"), "def_inc": D("1147.8519"), "short_debt": D("24011.3133"), "long_debt": D("6955.4600"), "cur_lt_debt": D("2475.5590"), "lease_nc": D("621.2843"), "lt_pay_nc": D("2123.0824"), "other_nc_assets": D("7340.6147"), "assets": D("303641.3336"), "liab": D("77926.9686"), "eq": D("225714.3650")},
    }
    # Check BS balancing
    for p in ["24YE", "25Q3", "25YE", "26Q1", "26H1", "26Q3"]:
        assert_close(f"bs_balance_{p}", bs_wan[p]["liab"] + bs_wan[p]["eq"], bs_wan[p]["assets"], D("0.01"))
    # Cross-check 26Q3 vs setup
    assert_close("setup_26q3_assets", bs_wan["26Q3"]["assets"] / WAN, D(setup["balance_sheet_yi"]["26Q3"]["total_assets"]), D("0.0005"))
    assert_close("setup_26q3_eq", bs_wan["26Q3"]["eq"] / WAN, D(setup["balance_sheet_yi"]["26Q3"]["equity"]), D("0.0005"))

    # Turnover days: average balance (standard) & ending balance (point-in-time)
    def calc_ccc(end_k: str, beg_k: str, rev_wan: Decimal, cost_wan: Decimal, days: Decimal = D("365")) -> dict:
        avg_ar = (bs_wan[end_k]["ar_net"] + bs_wan[beg_k]["ar_net"]) / 2
        avg_inv = (bs_wan[end_k]["inv_net"] + bs_wan[beg_k]["inv_net"]) / 2
        avg_ap = (bs_wan[end_k]["ap"] + bs_wan[beg_k]["ap"]) / 2
        avg_pp = (bs_wan[end_k]["prepay"] + bs_wan[beg_k]["prepay"]) / 2
        dso_avg = avg_ar / rev_wan * days
        dio_avg = avg_inv / cost_wan * days
        dpo_avg = avg_ap / cost_wan * days
        dpp_avg = avg_pp / cost_wan * days
        ccc_avg = dso_avg + dio_avg + dpp_avg - dpo_avg
        dso_end = bs_wan[end_k]["ar_net"] / rev_wan * days
        dio_end = bs_wan[end_k]["inv_net"] / cost_wan * days
        dpo_end = bs_wan[end_k]["ap"] / cost_wan * days
        dpp_end = bs_wan[end_k]["prepay"] / cost_wan * days
        ccc_end = dso_end + dio_end + dpp_end - dpo_end
        return {
            "dso_avg": q2(dso_avg), "dio_avg": q2(dio_avg), "dpp_avg": q2(dpp_avg), "dpo_avg": q2(dpo_avg), "ccc_avg": q2(ccc_avg),
            "dso_end": q2(dso_end), "dio_end": q2(dio_end), "dpp_end": q2(dpp_end), "dpo_end": q2(dpo_end), "ccc_end": q2(ccc_end),
        }

    ccc_table = {
        "FY22": calc_ccc("22YE", "21YE", is_yuan["FY22"]["rev"] / WAN, is_yuan["FY22"]["cost"] / WAN),
        "FY23": calc_ccc("23YE", "22YE", is_yuan["FY23"]["rev"] / WAN, is_yuan["FY23"]["cost"] / WAN),
        "FY24": calc_ccc("24YE", "23YE", is_yuan["FY24"]["rev"] / WAN, is_yuan["FY24"]["cost"] / WAN),
        "FY25": calc_ccc("25YE", "24YE", is_yuan["FY25"]["rev"] / WAN, is_yuan["FY25"]["cost"] / WAN),
        "TTM_26Q3": calc_ccc("26Q3", "25Q3", is_yuan["TTM_26Q3"]["rev"] / WAN, is_yuan["TTM_26Q3"]["cost"] / WAN),
    }
    # Check official Inquiry p.28 FY25 gross-based CCC approximation
    fy25_inv_avg_g = (bs_wan["25YE"]["inv_gross"] + bs_wan["24YE"]["inv_gross"]) / 2
    fy25_ar_avg_g = (bs_wan["25YE"]["ar_gross"] + bs_wan["24YE"]["ar_gross"]) / 2
    fy25_ap_avg = (bs_wan["25YE"]["ap"] + bs_wan["24YE"]["ap"]) / 2
    assert_close("inquiry_fy25_dio_gross", fy25_inv_avg_g / (is_yuan["FY25"]["cost"] / WAN) * 365, D("267.11"), D("0.05"))
    assert_close("inquiry_fy25_dso_gross", fy25_ar_avg_g / (is_yuan["FY25"]["rev"] / WAN) * 365, D("105.77"), D("0.05"))
    assert_close("inquiry_fy25_dpo", fy25_ap_avg / (is_yuan["FY25"]["cost"] / WAN) * 365, D("63.39"), D("0.05"))

    # Prepayment jump ratio
    prepay_26q3_vs_25ye = bs_wan["26Q3"]["prepay"] / bs_wan["25YE"]["prepay"]
    prepay_26q3_vs_24ye = bs_wan["26Q3"]["prepay"] / bs_wan["24YE"]["prepay"]
    prepay_26q3_qoq_add = bs_wan["26Q3"]["prepay"] - bs_wan["26H1"]["prepay"]
    assert_close("prepay_26q3_vs_25ye_x", prepay_26q3_vs_25ye, D(setup["cash_and_debt_yi"]["prepay_26q3_vs_25ye_x"]), D("0.02"))
    assert_close("prepay_26q3_qoq_add_wan", prepay_26q3_qoq_add, D("11569.92"), D("0.05"))
    # Top 5 prepayments 26H1 (p.118)
    prepay_26h1_top5 = {
        "supplier_1_tsmc": {"amt_wan": 4443.66, "pct": 82.32},
        "supplier_2": {"amt_wan": 741.37, "pct": 13.73},
        "akin_gump_law": {"amt_wan": 34.05, "pct": 0.63},
        "chinaflashmarket": {"amt_wan": 30.00, "pct": 0.56},
        "hangzhou_tongyi": {"amt_wan": 28.00, "pct": 0.52},
    }
    assert_close("prepay_26h1_top5_sum", sum(D(v["amt_wan"]) for v in prepay_26h1_top5.values()), D("5277.09"), D("0.05"))
    assert_close("prepay_25ye_tsmc_pct", D("752.8745") / bs_wan["25YE"]["prepay"] * 100, D("88.53"), D("0.05"))
    # Total stocking exposure at 26Q3
    stocking_26q3 = bs_wan["26Q3"]["inv_net"] + bs_wan["26Q3"]["prepay"]
    stocking_26q3_pct_assets = stocking_26q3 / bs_wan["26Q3"]["assets"] * 100
    assert_close("stocking_26q3_wan", stocking_26q3, D("89841.45"), D("0.05"))
    assert_close("stocking_26q3_pct_assets", stocking_26q3_pct_assets, D("29.59"), D("0.05"))

    # Inventory breakdown & provision rates (FY23-26H1)
    inv_breakdown = {
        "23YE": {"raw_g": D("2743.56"), "wip_g": D("10790.48"), "fg_g": D("7191.02"), "git_g": D("0"), "prov": D("2465.95"), "gross_ex_cl": D("20725.07")},
        "24YE": {"raw_g": D("4660.86"), "wip_g": D("10938.14"), "fg_g": D("18706.89"), "git_g": D("39.65"), "prov": D("3451.43"), "gross_ex_cl": D("34345.53")},
        "25YE": {"raw_g": D("4724.00"), "wip_g": D("21659.69"), "fg_g": D("32119.07"), "git_g": D("1382.66"), "cl_cost": D("114.58"), "prov": D("2348.15"), "gross_ex_cl": D("59885.42")},
        "26Q1": {"raw_g": D("8646.66"), "wip_g": D("23172.71"), "fg_g": D("28586.21"), "git_g": D("470.69"), "cl_cost": D("114.58"), "prov": D("1914.41"), "gross_ex_cl": D("60876.27")},
        "26H1": {"raw_g": D("8419.59"), "wip_g": D("30016.85"), "fg_g": D("25028.39"), "git_g": D("2292.69"), "cl_cost": D("237.52"), "prov": D("2138.95"), "gross_ex_cl": D("65757.53")},
    }
    inv_rates = {}
    for k, v in inv_breakdown.items():
        s = v["raw_g"] + v["wip_g"] + v["fg_g"] + v["git_g"]
        assert_close(f"inv_sum_{k}", s, v["gross_ex_cl"], D("0.05"))
        inv_rates[k] = {
            "gross_ex_cl_wan": q2(v["gross_ex_cl"]),
            "prov_wan": q2(v["prov"]),
            "prov_rate_pct": q2(v["prov"] / v["gross_ex_cl"] * 100),
            "prov_rate_incl_cl_pct": q2(v["prov"] / (v["gross_ex_cl"] + v.get("cl_cost", D("0"))) * 100),
        }
    assert_close("inv_26h1_prov_rate_incl_cl", D(inv_rates["26H1"]["prov_rate_incl_cl_pct"]), D("3.24"), D("0.01"))
    # Inventory 1Y+ share check
    inv_over1y_26q1 = (D("3548.58") + D("1285.78")) / D("60876.27") * 100
    assert_close("inv_over1y_26q1_pct", inv_over1y_26q1, D("7.94"), D("0.05"))
    # 26H1 impairment charge vs prior periods
    assert_close("26h1_inv_imp_rate_vs_24ye_drop_bps", (D(inv_rates["24YE"]["prov_rate_pct"]) - D(inv_rates["26H1"]["prov_rate_pct"])) * 100, D("680"), D("2"))

    # 4x4 Stocking Write-Down Stress Matrix on 26Q3 net inventory (72,873.60万) & prepayment (16,967.85万)
    inv_stress_rates = [D("0.03"), D("0.06"), D("0.10"), D("0.15")]
    pp_stress_rates = [D("0.00"), D("0.05"), D("0.10"), D("0.15")]
    ttm_core_np_wan = is_yuan["TTM_26Q3"]["core_np"] / WAN
    eq_26q3_wan = bs_wan["26Q3"]["eq"]
    matrix_impairment = []
    for ir in inv_stress_rates:
        row = []
        for pr in pp_stress_rates:
            loss_wan = bs_wan["26Q3"]["inv_net"] * ir + bs_wan["26Q3"]["prepay"] * pr
            pct_core = loss_wan / ttm_core_np_wan * 100
            pct_eq = loss_wan / eq_26q3_wan * 100
            row.append({
                "inv_rate_pct": int(ir * 100),
                "pp_rate_pct": int(pr * 100),
                "loss_wan": q2(loss_wan),
                "pct_of_ttm_core_np": q2(pct_core),
                "pct_of_26q3_equity": q2(pct_eq),
            })
        matrix_impairment.append(row)
    assert_close("imp_matrix_10_5", D(matrix_impairment[2][1]["loss_wan"]), D("8135.75"), D("0.05"))
    assert_close("imp_matrix_15_15", D(matrix_impairment[3][3]["loss_wan"]), D("13476.22"), D("0.05"))
    assert_true("imp_matrix_15_15_wipes_ttm_core", D(matrix_impairment[3][3]["loss_wan"]) > ttm_core_np_wan, "15%/15% loss wipes >100% TTM core NP")

    # AR concentration & ECL audit
    ar_26h1_top5_sum = D("7802.41") + D("7480.20") + D("5344.35") + D("4127.31") + D("2495.75")
    assert_close("ar_26h1_top5_sum", ar_26h1_top5_sum, D("27250.01"), D("0.05"))
    assert_close("ar_26h1_top5_pct", ar_26h1_top5_sum / bs_wan["26H1"]["ar_gross"] * 100, D("78.08"), D("0.05"))
    ar_26h1_overdue = D("10462.97")
    ar_26h1_overdue_pct = ar_26h1_overdue / bs_wan["26H1"]["ar_gross"] * 100
    assert_close("ar_26h1_overdue_pct", ar_26h1_overdue_pct, D("29.98"), D("0.05"))
    ar_26h1_prov_rate = D("349.7603") / bs_wan["26H1"]["ar_gross"] * 100
    assert_close("ar_26h1_prov_rate", ar_26h1_prov_rate, D("1.00"), D("0.01"))
    # Verify 26Q1 overdue spike vs 25YE & 26H1
    ar_26q1_overdue_pct = D("17821.75") / D("30992.52") * 100
    assert_close("ar_26q1_overdue_pct_ch1", ar_26q1_overdue_pct, D("57.50"), D("0.02"))
    # Discrepancy notice: 25AR p.152 top5 = 25,983.72万 (82.32%) vs 25AR p.201 risk note = 24,547.79万 (77.78%)
    assert_close("ar_25ye_note_diff", D("25983.7212") - D("24547.7911"), D("1435.93"), D("0.05"))
    ar_audit = {
        "23YE_overdue_pct": q2((D("7587.21") + D("61.20")) / D("27520.93") * 100),
        "24YE_overdue_pct": q2((D("17091.69") + D("2627.46")) / D("45349.76") * 100),
        "25YE_overdue_pct": q2((D("9497.31") + D("1.60")) / D("31562.65") * 100),
        "26Q1_overdue_pct": q2(ar_26q1_overdue_pct),
        "26H1_overdue_pct": q2(ar_26h1_overdue_pct),
        "26H1_top5_pct": q2(ar_26h1_top5_sum / bs_wan["26H1"]["ar_gross"] * 100),
        "26H1_prov_rate_pct": q2(ar_26h1_prov_rate),
        "26H1_rp_customer2_pct": q2(D("7480.20") / bs_wan["26H1"]["ar_gross"] * 100),
        "26H1_rp_ecl_pct": 0.10,
        "26H1_pool_within_pct": 0.73,
        "26H1_pool_overdue_6m_pct": 2.18,
    }

    # =========================================================================
    # MODULE 4: HQ Building Tracking, 26Q3 1,967万 FV Gap Forensic, FX Exposure
    # =========================================================================
    hq_inv_prop_orig = D("9967.3942")   # 26H1 p.128 exact
    hq_fa_bldg_orig = D("23345.6386")   # 26H1 p.129 exact
    hq_total_ex_vat = hq_inv_prop_orig + hq_fa_bldg_orig  # 33,313.0328万
    hq_implied_vat_rate = (hq_ipo_spent / WAN - hq_total_ex_vat) / hq_total_ex_vat * 100
    assert_close("hq_ex_vat_wan", hq_total_ex_vat, D("33313.03"), D("0.05"))
    assert_true("hq_implied_vat_near_5pct", D("4.5") <= hq_implied_vat_rate <= D("5.5"), f"vat={hq_implied_vat_rate:.2f}%")
    # Check 26H1 depreciation -> implied annual dep & useful life (assuming 5% residual, ~3-5 months)
    hq_dep_inv_prop = D("52.6057")
    hq_dep_fa = D("123.2131")
    hq_dep_tot = hq_dep_inv_prop + hq_dep_fa
    # Notice: if 20 years life, 5% residual -> annual dep = 33,313.03 * 0.95 / 20 = 1,582.37万/yr = 131.86万/mo
    # If 30 years life, 5% residual -> annual dep = 1,054.91万/yr = 87.91万/mo -> 175.82万 = EXACTLY 2.00 months!!
    annual_dep_30y_5res = hq_total_ex_vat * D("0.95") / D("30")
    implied_months_30y = hq_dep_tot / (annual_dep_30y_5res / D("12"))
    assert_close("hq_dep_matches_2mo_30y", implied_months_30y, D("2.00"), D("0.02"))
    # Verify 26Q3 InvProp -> FA reclassification: 26H1 (9,914.79 + 32,800.95) = 42,715.74万 vs 26Q3 FA 42,957.01万 (+241.27万 net capex less dep)
    assert_close("hq_26q3_reclass_base", D("9914.7885") + D("32800.9465"), D("42715.74"), D("0.05"))
    assert_close("hq_26q3_fa_diff", D("42957.0064") - D("42715.7350"), D("241.27"), D("0.05"))
    # Rental yield on HQ leased portion (26H1 p.159 rental income 201.12万 for ~2mo on 9,914.79万 InvProp + 1,426.19万 FA leased)
    hq_rental_26h1 = D("201.1219")
    hq_audit = {
        "budget_total_wan": 36600.00,
        "ipo_committed_wan": 34913.00,
        "ipo_actual_spent_26h1_wan": q2(hq_ipo_spent / WAN),
        "inv_prop_orig_wan": q2(hq_inv_prop_orig),
        "fa_bldg_orig_wan": q2(hq_fa_bldg_orig),
        "total_orig_ex_tax_wan": q2(hq_total_ex_vat),
        "implied_vat_pct": q2(hq_implied_vat_rate),
        "dep_26h1_wan": q2(hq_dep_tot),
        "implied_annual_dep_30y_wan": q2(annual_dep_30y_5res),
        "implied_months_dep_at_30y": q2(implied_months_30y),
        "rental_income_26h1_wan": q2(hq_rental_26h1),
        "reclass_26q3_invprop_plus_fa_wan": q2(D("9914.7885") + D("32800.9465")),
        "fa_26q3_wan": q2(D("42957.0064")),
        "fa_26q3_net_change_wan": q2(D("42957.0064") - D("42715.7350")),
        "other_nc_26q1_spike_wan": q2(bs_wan["26Q1"]["other_nc_assets"]),
        "hq_pct_of_26q3_equity": q2((hq_total_ex_vat - hq_dep_tot) / bs_wan["26Q3"]["eq"] * 100),
    }

    # ZERO-RESIDUAL FORENSIC: 26Q3 1,967.17万 Fair Value Gap!
    fv_h1_yuan = D("456420109.91")
    fv_9m_yuan = D("249482633.66")
    fv_q3_yuan = fv_9m_yuan - fv_h1_yuan  # -206,937,476.25
    assert_close("fv_q3_matches_non_rec_p2", fv_q3_yuan, D("-206937476.25"), D("0.01"))
    oncf_h1_yuan = D("555794914.68")
    oncf_q3_yuan = D("368529182.28")
    oncf_chg_q3_yuan = oncf_q3_yuan - oncf_h1_yuan  # -187,265,732.40
    tr_h1_yuan = D("92337841.11")
    tr_q3_yuan = D("110618727.40")
    tr_chg_q3_yuan = tr_q3_yuan - tr_h1_yuan  # +18,280,886.29
    inv_paid_q3_yuan = D("445999990.40") - D("397999990.40")  # 48,000,000.00
    inv_recd_q3_yuan = D("276000000.00") - D("266000000.00")  # 10,000,000.00
    net_inv_cash_q3_yuan = inv_paid_q3_yuan - inv_recd_q3_yuan  # 38,000,000.00
    inv_inc_cash_q3_yuan = D("1819079.68") - D("1771709.82")    # 47,369.86
    # ZERO-RESIDUAL IDENTITY:
    lhs = tr_chg_q3_yuan + oncf_chg_q3_yuan
    rhs = net_inv_cash_q3_yuan + fv_q3_yuan - inv_inc_cash_q3_yuan
    assert_close("26q3_fv_gap_zero_residual_yuan", lhs, rhs, D("0.01"))
    # Compare with H1 identity as proof of accounting mechanics
    h1_tr_oncf_cd = (D("92337841.11") - D("0")) + (D("555794914.68") - D("40000000.00")) + (D("10242328.80") + D("50867698.62") - D("31371219.11") - D("50297424.65"))
    h1_rhs = (D("397999990.40") - D("266000000.00")) + D("456420109.91") + D("925748.96") - D("1771709.82")
    assert_close("26h1_inv_identity_zero_residual_yuan", h1_tr_oncf_cd, h1_rhs, D("0.01"))
    fv_gap_q3_yuan = fv_q3_yuan - oncf_chg_q3_yuan  # -19,671,743.85
    # Test Case 2: 20,000,000.00 new equity investment in OtherNCFinAsset
    sj_shares = D("3048780")
    sj_mv_h1 = D("193.61") * sj_shares
    sj_bv_h1 = D("515794914.68")
    sj_disc_h1 = (1 - sj_bv_h1 / sj_mv_h1) * 100
    sj_mv_q3 = D("115.78") * sj_shares
    sj_bv_q3_case1 = oncf_q3_yuan - D("40000000.00")
    sj_disc_q3_case1 = (1 - sj_bv_q3_case1 / sj_mv_q3) * 100
    sj_bv_q3_case2 = oncf_q3_yuan - D("40000000.00") - D("20000000.00")
    sj_disc_q3_case2 = (1 - sj_bv_q3_case2 / sj_mv_q3) * 100
    wm_fv_case2_yuan = fv_q3_yuan - (sj_bv_q3_case2 - sj_bv_h1)
    # Cross-check 26Q3 1yr CD + Long CD accrued interest
    inv_inc_q3_yuan = D("1288707.87") - D("925748.96")
    cd_1yr_chg_q3 = D("10315424.70") - D("10242328.80")
    implied_lt_cd_accr = inv_inc_q3_yuan - cd_1yr_chg_q3
    assert_close("26q3_sj_disc_case2_near_h1", sj_disc_q3_case2, sj_disc_h1, D("0.10"))
    fv_forensic = {
        "fv_q3_pl_wan": q2(fv_q3_yuan / WAN),
        "oncf_chg_q3_wan": q2(oncf_chg_q3_yuan / WAN),
        "gap_fv_minus_oncf_wan": q2(fv_gap_q3_yuan / WAN),
        "inv_paid_q3_wan": q2(inv_paid_q3_yuan / WAN),
        "inv_recd_q3_wan": q2(inv_recd_q3_yuan / WAN),
        "net_inv_cash_q3_wan": q2(net_inv_cash_q3_yuan / WAN),
        "tr_chg_q3_wan": q2(tr_chg_q3_yuan / WAN),
        "inv_inc_cash_q3_wan": q2(inv_inc_cash_q3_yuan / WAN),
        "zero_residual_yuan": q2(lhs - rhs),
        "sj_disc_h1_pct": q2(sj_disc_h1),
        "case1_0_new_eq_sj_disc_pct": q2(sj_disc_q3_case1),
        "case1_implied_wm_fv_wan": q2(fv_gap_q3_yuan / WAN),
        "case2_2000w_new_eq_sj_bv_wan": q2(sj_bv_q3_case2 / WAN),
        "case2_2000w_new_eq_sj_disc_pct": q2(sj_disc_q3_case2),
        "case2_implied_wm_fv_wan": q2(wm_fv_case2_yuan / WAN),
        "implied_lt_cd_accrued_q3_wan": q2(implied_lt_cd_accr / WAN),
        "implied_other_nc_prepay_inc_q3_wan": q2((D("73406147.24") - D("56101608.26") - implied_lt_cd_accr) / WAN),
    }

    # FX Exposure & Finance Expense Decomposition (FY24, FY25, 26H1, 9M26)
    fx_wan = {
        "FY24": {"int_exp": D("481.4210"), "int_inc": D("241.5700"), "fx_loss": D("-87.9150"), "fee": D("7.5725"), "tot": D("159.5084"),
                 "usd_cash_rmb": D("2845.9322"), "usd_ap_rmb": D("827.2528"), "usd_cur_lt_rmb": D("68.8820"), "usd_lt_pay_rmb": D("967.1944"), "rate": D("7.1884")},
        "FY25": {"int_exp": D("382.6115"), "int_inc": D("819.6390"), "fx_loss": D("1408.3490"), "fee": D("8.2538"), "tot": D("979.5752"),
                 "usd_cash_rmb": D("10168.4884"), "usd_ap_rmb": D("2437.7793"), "usd_cur_lt_rmb": D("544.3630"), "usd_lt_pay_rmb": D("1376.9268"), "rate": D("7.0288")},
        "26H1": {"int_exp": D("157.9691"), "int_inc": D("189.7683"), "fx_loss": D("1057.1107"), "fee": D("8.8124"), "tot": D("1034.1239"),
                 "usd_cash_rmb": D("6656.3808"), "usd_ap_rmb": D("3178.9970"), "usd_cur_lt_rmb": D("677.4239"), "usd_lt_pay_rmb": D("692.8494"), "rate": D("6.8109")},
    }
    fx_out = {}
    for k, d in fx_wan.items():
        assert_close(f"fin_exp_{k}", d["int_exp"] - d["int_inc"] + d["fx_loss"] + d["fee"], d["tot"], D("0.02"))
        net_usd_rmb = d["usd_cash_rmb"] - d["usd_ap_rmb"] - d["usd_cur_lt_rmb"] - d["usd_lt_pay_rmb"]
        sens_5pct = net_usd_rmb * D("0.05")
        sens_3pct = net_usd_rmb * D("0.03")
        fx_out[k] = {
            "net_usd_exposure_rmb_wan": q2(net_usd_rmb),
            "net_usd_exposure_musd": q2(net_usd_rmb * WAN / d["rate"] / D("1000000")),
            "rate": float(d["rate"]),
            "fx_loss_wan": q2(d["fx_loss"]),
            "sens_3pct_wan": q2(sens_3pct),
            "sens_5pct_wan": q2(sens_5pct),
            "fin_exp_tot_wan": q2(d["tot"]),
        }
    # Match official sensitivity disclosures (FY24: 491千元, FY25: 2,905千元, 26H1: 1,054千元)
    assert_close("fx_sens_5pct_fy24", D(fx_out["FY24"]["sens_5pct_wan"]), D("49.1"), D("0.5"))
    assert_close("fx_sens_5pct_fy25", D(fx_out["FY25"]["sens_5pct_wan"]), D("290.5"), D("0.5"))
    assert_close("fx_sens_5pct_26h1", D(fx_out["26H1"]["sens_5pct_wan"]), D("105.4"), D("0.5"))
    # 9M26 implied FX loss + fees
    fin_9m26_tot = D("1407.6020")
    fin_9m26_net_int = D("294.9670") - D("256.4001")
    fin_9m26_fx_plus_fee = fin_9m26_tot - fin_9m26_net_int
    assert_close("9m26_fx_plus_fee_wan", fin_9m26_fx_plus_fee, D("1369.04"), D("0.05"))
    assert_close("9m26_fx_pct_of_core_np", fin_9m26_fx_plus_fee / (is_yuan["9M26"]["core_np"] / WAN) * 100, D("19.54"), D("0.05"))
    fx_out["9M26_implied"] = {
        "fin_exp_tot_wan": q2(fin_9m26_tot),
        "net_int_wan": q2(fin_9m26_net_int),
        "fx_plus_fee_wan": q2(fin_9m26_fx_plus_fee),
        "pct_of_9m26_core_np": q2(fin_9m26_fx_plus_fee / (is_yuan["9M26"]["core_np"] / WAN) * 100),
        "26q3_fx_plus_fee_wan": q2(fin_9m26_fx_plus_fee - D("1057.1107") - D("8.8124")),
    }

    # =========================================================================
    # MODULE 5: R&D Structure, Zero-Tax Dual Shield & Govt Grant Cliff
    # =========================================================================
    rd_wan = {
        "FY23": {"salary": D("23740.3027"), "sbc": D("2938.6992"), "ip_royalty": D("4222.7717"), "da": D("3692.0257"), "tapeout": D("2249.1999"), "mat": D("401.1233"), "rent": D("207.9169"), "test": D("236.0456"), "other": D("283.1429"), "total": D("37971.2277")},
        "FY24": {"salary": D("26582.4231"), "sbc": D("1858.5025"), "ip_royalty": D("3200.7304"), "da": D("4774.9115"), "tapeout": D("4071.0036"), "mat": D("604.2855"), "rent": D("294.5264"), "test": D("486.2599"), "other": D("645.8345"), "total": D("42518.4774")},
        "FY25": {"salary": D("28672.9140"), "sbc": D("2526.6002"), "ip_royalty": D("4477.9454"), "da": D("4811.4420"), "tapeout": D("8175.1615"), "mat": D("448.8365"), "rent": D("248.0236"), "test": D("434.0950"), "other": D("482.0060"), "total": D("50277.0242")},
        "25H1": {"salary": D("13032.3194"), "sbc": D("1309.5368"), "ip_royalty": D("58.8956"), "da": D("2367.3320"), "tapeout": D("7116.8109"), "mat": D("304.4710"), "rent": D("110.6109"), "test": D("359.5934"), "other": D("271.2318"), "total": D("24930.8018")},
        "26H1": {"salary": D("20213.8042"), "sbc": D("1640.5891"), "ip_royalty": D("996.5330"), "da": D("2449.0043"), "tapeout": D("4192.7848"), "mat": D("258.3865"), "rent": D("188.7568"), "test": D("118.0402"), "other": D("330.8520"), "total": D("30388.7507")},
    }
    for k, d in rd_wan.items():
        s = sum(v for kk, v in d.items() if kk != "total")
        assert_close(f"rd_sum_{k}", s, d["total"], D("0.05"))
    # Tapeout growth FY23->FY25 & YoY FY25 vs FY24
    assert_close("tapeout_fy25_yoy_pct", (rd_wan["FY25"]["tapeout"] / rd_wan["FY24"]["tapeout"] - 1) * 100, D("100.81"), D("0.05"))
    assert_close("ip_fy25_yoy_pct", (rd_wan["FY25"]["ip_royalty"] / rd_wan["FY24"]["ip_royalty"] - 1) * 100, D("39.90"), D("0.05"))
    assert_close("rd_salary_26h1_yoy_pct", (rd_wan["26H1"]["salary"] / rd_wan["25H1"]["salary"] - 1) * 100, D("55.10"), D("0.05"))
    assert_close("rd_fy25_share_rev_pct", rd_wan["FY25"]["total"] / (is_yuan["FY25"]["rev"] / WAN) * 100, D("37.88"), D("0.02"))
    # 26Q3 R&D = 21,217.16万 -> 9M26 = 51,605.91万, already exceeds FY25 full-year 50,277.02万!
    assert_true("9m26_rd_exceeds_fy25_rd", is_yuan["9M26"]["rd"] > is_yuan["FY25"]["rd"], "9M26 RD > FY25 full-year RD!")

    # Tax reconciliation (FY24, FY25, 26H1)
    tax_recon = {
        "FY24": {"ebt": D("11805.8641"), "at_15": D("1770.8796"), "non_ded": D("613.3336"), "rd_super": D("-5832.9860"), "use_prior": D("0"), "unrec_dta": D("3448.7727"), "tax": D("0")},
        "FY25": {"ebt": D("14215.8465"), "at_15": D("2132.3770"), "sub_rate": D("0"), "non_ded": D("814.9361"), "rd_super": D("-6894.9918"), "use_prior": D("-152.1080"), "unrec_dta": D("4099.7867"), "tax": D("0")},
        "26H1": {"ebt": D("51955.1701"), "at_15": D("7793.2755"), "sub_rate": D("0.2030"), "non_ded": D("281.9212"), "rd_super": D("-4196.9528"), "use_prior": D("7.4223"), "unrec_dta": D("2960.6355"), "unrec_dtl": D("-6846.5047"), "tax": D("0")},
    }
    for k, d in tax_recon.items():
        s = sum(v for kk, v in d.items() if kk not in ("ebt", "tax"))
        assert_close(f"tax_recon_{k}", s, D("0"), D("0.05"))
    # Gross DTA/DTL netting check (26H1 p.134-135)
    assert_close("26h1_dta_dtl_netting", D("6855.9277") + D("179.5532"), D("7035.4809"), D("0.01"))
    assert_close("26h1_dtl_sum", D("6846.5047") + D("188.9763"), D("7035.4809"), D("0.01"))
    # Unrecognized tax loss carryforwards expiry table (25YE vs 26H1, p.135)
    loss_exp = {
        "2026": (D("1909.0370"), D("0")),
        "2027": (D("5351.5715"), D("0")),
        "2028": (D("4367.8881"), D("493.3622")),
        "2029": (D("7404.8129"), D("484.7820")),
        "2030": (D("6826.0004"), D("2136.9805")),
        "2031": (D("4854.5529"), D("6372.2101")),
        "2032": (D("12905.2386"), D("9422.1092")),
        "2033": (D("17122.0813"), D("12408.8506")),
        "2034": (D("26154.6061"), D("16818.2673")),
        "2035": (D("27523.6261"), D("27523.6261")),
        "2036": (D("0"), D("9969.9321")),
    }
    assert_close("loss_25ye_total", sum(v[0] for v in loss_exp.values()), D("114419.4151"), D("0.05"))
    assert_close("loss_26h1_total", sum(v[1] for v in loss_exp.values()), D("85630.1201"), D("0.05"))
    # Notice: 26H1 recognized DTA loss = 45,711.82万 + unrecognized 85,630.12万 = 131,341.94万 total pool!
    total_loss_pool_26h1 = D("45711.8174") + D("85630.1201")
    loss_pool_diff = total_loss_pool_26h1 - D("114419.4151") - D("54.7652")
    assert_close("loss_pool_net_increase_26h1", loss_pool_diff, D("16867.76"), D("0.10"))
    # If high-tech fails (15% -> 25%):
    # (a) Shenghe 3.9939亿 gain (12-22锚, cost 0.6000亿 -> gain 3.3939亿):
    sj_gain_1222_wan = (D("131.00") * sj_shares - D("59999990.40")) / WAN
    sj_tax_15_wan = sj_gain_1222_wan * D("0.15")
    sj_tax_25_wan = sj_gain_1222_wan * D("0.25")
    # (b) Loss carryforward expiry risk: losses from 2028-2030 = 3,115万, but if 10y -> 5y window, losses prior to 2032 expire by 2026!
    loss_2028_2031 = sum(loss_exp[y][1] for y in ["2028", "2029", "2030", "2031"])
    loss_2032_2036 = sum(loss_exp[y][1] for y in ["2032", "2033", "2034", "2035", "2036"])
    # (c) Steady-state 6.75亿 EBT tax impact if RD super-deduction remains: 15% vs 25%
    steady_rd_super_2027 = D("72000") * D("1.0") * D("0.15")  # 7.2亿 R&D * 100% super-deduction * 15% = 1.08亿
    tax_risk = {
        "sj_gain_1222_wan": q2(sj_gain_1222_wan),
        "sj_tax_at_15_wan": q2(sj_tax_15_wan),
        "sj_tax_at_25_wan": q2(sj_tax_25_wan),
        "sj_tax_delta_10pct_wan": q2(sj_tax_25_wan - sj_tax_15_wan),
        "loss_26h1_recognized_for_dtl_wan": q2(D("45711.8174")),
        "loss_26h1_unrecognized_wan": q2(D("85630.1201")),
        "loss_26h1_total_pool_wan": q2(total_loss_pool_26h1),
        "unrec_loss_exp_2028_2031_wan": q2(loss_2028_2031),
        "unrec_loss_exp_2032_2036_wan": q2(loss_2032_2036),
        "rd_72000_super_shield_at_15_wan": q2(steady_rd_super_2027),
        "rd_72000_super_shield_at_25_wan": q2(D("72000") * D("0.25")),
        "ic_vat_super_credit_fy25_wan": 399.07,
        "ic_vat_super_credit_26h1_wan": 345.35,
    }
    assert_close("sj_net_after_15pct_matches_setup", (D("131.00") * sj_shares / WAN - sj_tax_15_wan) / WAN, D("3.4848"), D("0.001"))

    # Government grant / Other income cliff (FY23-9M26)
    other_inc_table = {
        "FY23": {"subsidy": D("3280.9660"), "vat_credit": D("271.6017"), "tax_refund": D("18.7142"), "total": D("3571.2819")},
        "FY24": {"subsidy": D("9854.6572"), "vat_credit": D("255.2147"), "tax_refund": D("23.4096"), "total": D("10133.2815")},
        "FY25": {"subsidy": D("6882.4037"), "vat_credit": D("399.0729"), "tax_refund": D("26.1091"), "total": D("7307.5856")},
        "25H1": {"subsidy": D("3447.0151"), "vat_credit": D("391.9043"), "tax_refund": D("26.1091"), "total": D("3865.0285")},
        "26H1": {"subsidy": D("1696.1054"), "vat_credit": D("345.3464"), "tax_refund": D("4.8896"), "total": D("2046.3414")},
    }
    for k, d in other_inc_table.items():
        assert_close(f"other_inc_{k}", d["subsidy"] + d["vat_credit"] + d["tax_refund"], d["total"], D("0.02"))
    def_inc_trend = {
        "22YE": D("9270.72"), "23YE": D("9251.66"), "24YE": D("3334.4983"),
        "25Q3": D("3004.1354"), "25YE": D("2261.3566"), "26Q1": D("1602.0871"),
        "26H1": D("1468.7342"), "26Q3": D("1147.8519"),
    }
    assert_close("def_inc_26q3_vs_22ye_drop_pct", (def_inc_trend["26Q3"] / def_inc_trend["22YE"] - 1) * 100, D("-87.62"), D("0.05"))
    assert_close("26q3_other_inc_wan", is_yuan["26Q3"]["other_inc"] / WAN, D("461.69"), D("0.05"))
    # Compare other_inc to GAAP NP
    other_inc_ratios = {
        "FY24_pct_of_np": q2(other_inc_table["FY24"]["total"] / (is_yuan["FY24"]["np"] / WAN) * 100),
        "FY25_pct_of_np": q2(other_inc_table["FY25"]["total"] / (is_yuan["FY25"]["np"] / WAN) * 100),
        "26Q3_pct_of_core_np": q2((is_yuan["26Q3"]["other_inc"] / WAN) / (is_yuan["26Q3"]["core_np"] / WAN) * 100),
        "9M26_yoy_drop_pct": q2((is_yuan["9M26"]["other_inc"] / is_yuan["9M25"]["other_inc"] - 1) * 100),
        "26Q3_yoy_drop_pct": q2((is_yuan["26Q3"]["other_inc"] / is_yuan["25Q3"]["other_inc"] - 1) * 100),
    }

    # =========================================================================
    # MODULE 6: Liquidity Hierarchy, 9.68亿 Floor & 2027E 3x4 Runway Matrix
    # =========================================================================
    ipo_26h1_cash_wan = D("16673.2584")
    ipo_26h1_wm_wan = D("8200.0000")
    ipo_26h1_tot_wan = ipo_26h1_cash_wan + ipo_26h1_wm_wan  # 24,873.26万 (incl 15,421.93万 AIoT + 1,761.89万 存储 + 6,539.90万 基地 + ~1,149.5万 利息/收益)
    assert_close("ipo_26h1_tot_vs_setup", ipo_26h1_tot_wan / WAN, D(setup["cash_and_debt_yi"]["ipo_remaining_26h1_total"]), D("0.0005"))
    ipo_project_unspent = D("1761.8863") + D("15421.9334") + D("6539.9044")  # 23,723.72万
    assert_close("ipo_unspent_vs_26h1_report", ipo_project_unspent, D("23723.7241"), D("0.01"))
    ipo_interest_accrued = ipo_26h1_tot_wan - ipo_project_unspent
    assert_close("ipo_interest_check", ipo_interest_accrued, D("1149.46"), D("0.10"))

    liq_table = {}
    for k in ["24YE", "25YE", "26H1", "26Q3"]:
        b = bs_wan[k]
        liq_cash = b["cash"] + b["wm"] + b["cd_1y"]
        bank_debt = b["short_debt"] + b["long_debt"]
        broad_debt = bank_debt + b["cur_lt_debt"] + b["lease_nc"] + b["lt_pay_nc"]
        liq_table[k] = {
            "cash_wan": q2(b["cash"]),
            "wm_wan": q2(b["wm"]),
            "cd_1y_wan": q2(b["cd_1y"]),
            "liq_cash_wan": q2(liq_cash),
            "cd_lt_wan": q2(b["cd_lt"]) if "cd_lt" in b else None,
            "bank_debt_wan": q2(bank_debt),
            "non_bank_debt_wan": q2(broad_debt - bank_debt),
            "broad_debt_wan": q2(broad_debt),
            "net_liq_ex_bank_wan": q2(liq_cash - bank_debt),
            "net_liq_ex_broad_wan": q2(liq_cash - broad_debt),
        }
    # Official minimum cash floor from Inquiry p.28 (25YE audited)
    min_cash_floor_wan = D("96819.29")
    liq_26q3_wan = D(liq_table["26Q3"]["liq_cash_wan"])
    gap_vs_min_cash_26q3 = liq_26q3_wan - min_cash_floor_wan
    # Free cash at 26H1 (ex IPO 2.49亿 & bank debt) and estimated 26Q3 (assuming IPO fund burned at half H1 R&D pace ~0.5亿 or still ~2.0-2.49亿)
    free_cash_26h1_ex_ipo_bank = D(liq_table["26H1"]["liq_cash_wan"]) - ipo_26h1_tot_wan - D(liq_table["26H1"]["bank_debt_wan"])
    assert_close("free_cash_26h1_vs_setup", free_cash_26h1_ex_ipo_bank / WAN, D(setup["cash_and_debt_yi"]["free_cash_26h1_ex_ipo_bank"]), D("0.0005"))
    free_cash_26q3_ex_ipo_249 = D(liq_table["26Q3"]["net_liq_ex_bank_wan"]) - ipo_26h1_tot_wan
    free_cash_26q3_ex_ipo_200 = D(liq_table["26Q3"]["net_liq_ex_bank_wan"]) - D("20000.00")
    assert_true("26q3_liq_below_official_floor", liq_26q3_wan < min_cash_floor_wan,
                f"26Q3 liq {liq_26q3_wan:.2f}万 < floor {min_cash_floor_wan:.2f}万 (gap {gap_vs_min_cash_26q3:.2f}万)")
    # Verify bank debt surge
    bank_debt_chg_pct = (D(liq_table["26Q3"]["bank_debt_wan"]) / D(liq_table["25YE"]["bank_debt_wan"]) - 1) * 100
    assert_close("bank_debt_surge_vs_setup", bank_debt_chg_pct, D(setup["cash_and_debt_yi"]["bank_debt_26q3_vs_25ye_pct"]), D("0.05"))
    # Verify 26Q3 cash flow financing line: 取得借款 2.99亿 - 偿还 0.90亿 = +2.09亿 net borrowing!
    assert_close("26q3_net_borrowing_cf", (D("29947.0290") - D("9000.0000")), D("20947.03"), D("0.05"))
    assert_close("26q3_single_q_borrow_net", (D("29947.0290") - D("5000.0000")) - (D("9000.0000") - D("6000.0000")), D("21947.03"), D("0.05"))

    # 2027E Liquidity Runway 3x4 Matrix (starting from 26Q3 base: free net cash ex IPO 2.49亿 & bank debt = 22,545.55万 = 2.25亿; total liq cash = 78,386.00万 = 7.84亿)
    # Note: Also show 26Q3 broad debt baseline & assume 26Q4 flat FCF=0 as static anchor (or note explicitly!).
    # Rows: 2027E Operating FCF (+1.5亿 / -1.5亿 / -3.5亿)
    # Cols: Capital Actions: (0) No placement + Hold SJ (0); (1) No placement + Sell SJ @131 after 15% tax (+3.4848亿); (2) Placement @28.76 (+13.2296亿); (3) Placement @44.82 full (+20.6168亿)
    base_free_net_yi = free_cash_26q3_ex_ipo_249 / WAN  # ~2.2546亿 (strictly ex IPO 2.49亿 & ex bank debt 3.10亿)
    base_liq_cash_yi = liq_26q3_wan / WAN               # 7.8386亿
    fcf_2027_scenarios = [
        ("乐观周转释放", D("1.50")),
        ("基准研发墙压制", D("-1.50")),
        ("周期反转+流片大年", D("-3.50")),
    ]
    cap_actions = [
        ("无定增+不卖盛合", D("0.00")),
        ("无定增+现价卖盛合(税后)", D("3.4848")),
        ("28.76元8折定增(4,600万股)", D("13.2296")),
        ("44.82元满募定增(4,600万股)", D("20.6168")),
    ]
    runway_matrix = []
    for fname, fval in fcf_2027_scenarios:
        row = []
        for cname, cval in cap_actions:
            end_free_net = base_free_net_yi + fval + cval
            end_liq = base_liq_cash_yi + fval + cval
            status = "充裕" if end_liq >= D("9.6819") else ("跌破9.68亿底线" if end_free_net >= 0 else "自由净现金转负!")
            row.append({
                "fcf_scenario": fname,
                "fcf_yi": q2(fval),
                "cap_action": cname,
                "cap_in_yi": q2(cval),
                "end_free_net_cash_yi": q2(end_free_net),
                "end_liq_cash_yi": q2(end_liq),
                "gap_vs_968_floor_yi": q2(end_liq - D("9.6819")),
                "status": status,
            })
        runway_matrix.append(row)
    # Sanity checks on runway matrix
    assert_true("runway_base_no_cap_below_floor", D(runway_matrix[1][0]["end_liq_cash_yi"]) < D("9.6819"), "Base FCF -1.5亿 + no cap < 9.68亿 floor")
    assert_true("runway_bear_no_cap_neg_free", D(runway_matrix[2][0]["end_free_net_cash_yi"]) < 0, "Bear FCF -3.5亿 + no cap => free net cash negative!")
    assert_true("runway_base_sell_sj_still_near_floor", D(runway_matrix[1][1]["end_liq_cash_yi"]) >= D("9.6819"), "Selling SJ lifts base liq cash right above 9.68亿")
    # Also cross-check Ch2 placement gap
    assert_close("ch2_placement_8折_check", D("4600") * D("28.76") / WAN, D("13.2296"), D("0.001"))

    # =========================================================================
    # CROSS-CHAPTER HARD ANCHOR CHECKS (final integrity barrier)
    # =========================================================================
    assert_close("ch1_tsmc_share_anchor", D(ch1["module4_supply_chain_and_global_peers"]["tsmc_share_pct"]["FY25"]), D("76.21"), D("0.05"))
    assert_close("ch2_rd_wall_low_yi", D(ch2["module2_rd_wall_and_ongoing"]["rd_wall_27_29_avg_yi"][0]), D("7.03"), D("0.02"))
    assert_close("ch2_gen5_ufs_final_cum_wan", D(ch2["module2_rd_wall_and_ongoing"]["gen5_ufs_final_cum_wan"]), D("110570.55"), D("1.0"))
    assert_close("setup_ev_core_anchor", D(setup["valuation_1222"]["ev_core_after_tax_yi"]), D("156.7433"), D("0.0005"))

    # Assemble JSON payload
    payload = {
        "meta": {
            "company": "联芸科技（杭州）股份有限公司",
            "code": "688449.SH",
            "chapter": "第三章｜资产负债表排雷、高研发与零税率真相及FCF审计",
            "trade_date": "2026-12-22",
            "close_price": 35.95,
            "shares_total": 460000000,
            "mv_yi": 165.37,
            "ev_core_yi": 156.7433,
            "fx_usd_cny": 6.706,
            "checks_passed": CHECKS_PASSED,
            "checks_failed": CHECKS_FAILED,
            "checks_total": CHECKS_PASSED + CHECKS_FAILED,
        },
        "module1_cash_flow_and_fcf_wan": {
            "table": fcf_table_wan,
            "hq_ipo_spent_26h1_wan": q2(hq_ipo_spent / WAN),
            "cum_fy22_25_raw_fcf_wan": q2(cum_raw_fy22_25 / WAN),
            "cum_fy22_25_govt_cash_wan": q2(cum_govt_fy22_25 / WAN),
            "cum_fy22_25_pure_fcf_wan": q2(cum_pure_fy22_25 / WAN),
            "cum_fy22_26h1_pure_fcf_wan": q2(cum_pure_fy22_26h1 / WAN),
        },
        "module2_indirect_ocf_and_renxin": {
            "indirect_summary_wan": indirect_summary,
            "q2_implied_wc_wan": {"d_inv": q2(q2_d_inv), "d_ar": q2(q2_d_ar), "d_ap": q2(q2_d_ap)},
            "renxin_reconciliation_wan": renxin_check,
        },
        "module3_working_capital_and_impairment": {
            "ccc_days": ccc_table,
            "prepay_26q3_vs_25ye_x": q2(prepay_26q3_vs_25ye),
            "prepay_26q3_vs_24ye_x": q2(prepay_26q3_vs_24ye),
            "prepay_26q3_qoq_add_wan": q2(prepay_26q3_qoq_add),
            "prepay_26h1_top5": prepay_26h1_top5,
            "stocking_26q3_wan": q2(stocking_26q3),
            "stocking_26q3_pct_assets": q2(stocking_26q3_pct_assets),
            "inventory_provision_rates": inv_rates,
            "matrix_4x4_stocking_writedown": matrix_impairment,
            "ar_audit": ar_audit,
        },
        "module4_hq_fv_forensic_and_fx": {
            "hq_building": hq_audit,
            "fv_26q3_forensic": fv_forensic,
            "fx_exposure": fx_out,
        },
        "module5_rd_tax_and_govt_cliff": {
            "rd_breakdown_wan": {k: {kk: q2(vv) for kk, vv in v.items()} for k, v in rd_wan.items()},
            "tax_reconciliation_wan": {k: {kk: q2(vv) for kk, vv in v.items()} for k, v in tax_recon.items()},
            "loss_expiry_table_wan": {k: {"25YE": q2(v[0]), "26H1": q2(v[1])} for k, v in loss_exp.items()},
            "tax_risk_quantified": tax_risk,
            "other_income_wan": {k: {kk: q2(vv) for kk, vv in v.items()} for k, v in other_inc_table.items()},
            "deferred_income_trend_wan": {k: q2(v) for k, v in def_inc_trend.items()},
            "other_inc_ratios": other_inc_ratios,
        },
        "module6_liquidity_and_2027_runway": {
            "liquidity_hierarchy_wan": liq_table,
            "ipo_26h1_breakdown_wan": {
                "cash": q2(ipo_26h1_cash_wan),
                "wm": q2(ipo_26h1_wm_wan),
                "total": q2(ipo_26h1_tot_wan),
                "unspent_projects": q2(ipo_project_unspent),
                "interest_income": q2(ipo_interest_accrued),
            },
            "official_min_cash_floor_wan": q2(min_cash_floor_wan),
            "26q3_gap_vs_floor_wan": q2(gap_vs_min_cash_26q3),
            "free_cash_26h1_ex_ipo_bank_wan": q2(free_cash_26h1_ex_ipo_bank),
            "free_cash_26q3_ex_ipo_249_wan": q2(free_cash_26q3_ex_ipo_249),
            "free_cash_26q3_ex_ipo_200_wan": q2(free_cash_26q3_ex_ipo_200),
            "bank_debt_surge_pct": q2(bank_debt_chg_pct),
            "runway_matrix_3x4": runway_matrix,
        },
        "checks": CHECK_LOG,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"OK: {CHECKS_PASSED}/{CHECKS_PASSED + CHECKS_FAILED} checks passed, {CHECKS_FAILED} failed.")
    print(f"Wrote {OUT_JSON}")
    print("\n--- KEY HIGHLIGHTS ---")
    print("Cum FY22-25 raw FCF (万):", payload["module1_cash_flow_and_fcf_wan"]["cum_fy22_25_raw_fcf_wan"])
    print("Cum FY22-25 govt cash (万):", payload["module1_cash_flow_and_fcf_wan"]["cum_fy22_25_govt_cash_wan"])
    print("Cum FY22-25 pure FCF (万):", payload["module1_cash_flow_and_fcf_wan"]["cum_fy22_25_pure_fcf_wan"])
    print("Cum FY22-26H1 pure FCF (万):", payload["module1_cash_flow_and_fcf_wan"]["cum_fy22_26h1_pure_fcf_wan"])
    print("26Q3 OCF (万):", fcf_table_wan["26Q3"]["ocf_wan"], "sales_cash:", fcf_table_wan["26Q3"]["sales_cash_wan"], "buy_cash:", fcf_table_wan["26Q3"]["buy_cash_wan"], "other_out:", fcf_table_wan["26Q3"]["other_out_wan"])
    print("CCC avg days:", {k: v["ccc_avg"] for k, v in ccc_table.items()})
    print("HQ implied VAT%:", hq_audit["implied_vat_pct"], "implied months @30y:", hq_audit["implied_months_dep_at_30y"])
    print("26Q3 FV forensic:", fv_forensic)
    print("26Q3 gap vs 9.68亿 floor (万):", payload["module6_liquidity_and_2027_runway"]["26q3_gap_vs_floor_wan"])
    print("Free cash 26Q3 ex IPO 2.49亿 & bank (万):", payload["module6_liquidity_and_2027_runway"]["free_cash_26q3_ex_ipo_249_wan"])


if __name__ == "__main__":
    main()
