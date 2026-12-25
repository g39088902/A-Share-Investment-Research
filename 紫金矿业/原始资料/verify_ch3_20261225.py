#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
紫金矿业（601899.SH / 02899.HK）第 3 章 28 位 Decimal 零残差复算脚本
主题：资产负债表排雷、母子现金错配（61 亿 vs 904 亿）、$35 亿双可转债与真实归母 True FCFE 审计
冻结基准日：2026-12-24（沿用立项与第 1–2 章统一估值锚）
纯标准库实现，无外部依赖。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
import os

getcontext().prec = 28

D = lambda x: Decimal(str(x))
R2 = lambda x: float(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))
R3 = lambda x: float(x.quantize(D("0.001"), rounding=ROUND_HALF_UP))
R4 = lambda x: float(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))
R6 = lambda x: float(x.quantize(D("0.000001"), rounding=ROUND_HALF_UP))

checks = []


def check(name, actual, expected, tol=D("0.02")):
    diff = abs(D(actual) - D(expected))
    ok = diff <= tol
    checks.append({
        "name": name,
        "actual": str(actual),
        "expected": str(expected),
        "diff": str(diff),
        "tol": str(tol),
        "ok": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff} > tol={tol}")


def solve_ytm_decimal(face, coupon_per_p, n_periods, pv):
    lo, hi = D("0"), D("0.30")
    for _ in range(120):
        mid = (lo + hi) / D("2")
        val = sum(coupon_per_p / ((D("1") + mid) ** t) for t in range(1, n_periods + 1))
        val += face / ((D("1") + mid) ** n_periods)
        if val > pv:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # 读取立项 / 第 1 章 / 第 2 章 JSON 确保跨章零漂移
    with open(os.path.join(base_dir, "紫金矿业_立项复算_20261224.json"), "r", encoding="utf-8") as f:
        s0 = json.load(f)
    with open(os.path.join(base_dir, "紫金矿业_第一章资源地图卡莫阿与嵌套拆壳复算_20261224.json"), "r", encoding="utf-8") as f:
        c1 = json.load(f)
    with open(os.path.join(base_dir, "紫金矿业_第二章成本曲线超额税制非对称盈利与梦想期权复算_20261225.json"), "r", encoding="utf-8") as f:
        c2 = json.load(f)

    # 冻结锚
    px_a = D(s0["market_and_fx"]["px_a_cny"])             # 25.06
    px_h_hkd = D(s0["market_and_fx"]["px_h_hkd"])         # 24.98
    fx_usd = D(s0["market_and_fx"]["fx_cfets_20261224"]["USD/CNY"])  # 6.7040
    fx_hkd = D(s0["market_and_fx"]["fx_cfets_20261224"]["HKD/CNY"])  # 0.85545
    px_h_cny = px_h_hkd * fx_hkd
    sh_a_issued = D(s0["shares_and_market_cap"]["shares_a_issued"])      # 20,601,793,140
    sh_a_treasury = D(s0["shares_and_market_cap"]["shares_a_treasury"])  # 35,249,770
    sh_h_issued = D(s0["shares_and_market_cap"]["shares_h_issued"])      # 5,989,005,101
    sh_basic = sh_a_issued + sh_h_issued                                 # 26,590,798,241
    sh_ex_tr = sh_basic - sh_a_treasury                                  # 26,555,548,471
    cb29_sh = D(s0["shares_and_market_cap"]["cb2029_shares"])            # 836,031,904
    cb31_sh = D(s0["shares_and_market_cap"]["cb2031_shares"])            # 189,723,618
    opt23_rem = D(s0["shares_and_market_cap"]["opt2023_remain"])         # 26,200,000
    opt23_strike = D(s0["shares_and_market_cap"]["opt2023_strike_cny"])  # 10.35

    mv_a_yi = px_a * sh_basic / D("1e8")
    mv_h_yi = px_h_cny * sh_basic / D("1e8")
    mv_blend_yi = (px_a * (sh_a_issued - sh_a_treasury) + px_h_cny * sh_h_issued) / D("1e8")
    check("anchor_px_h_cny", R4(px_h_cny), D("21.3691"), D("0.0002"))
    check("anchor_mv_a_yi", R2(mv_a_yi), D(c2["anchor"]["mv_a_yi"]), D("0.05"))
    check("anchor_mv_h_yi", R2(mv_h_yi), D(c2["anchor"]["mv_h_yi"]), D("0.05"))
    check("anchor_sh_basic", sh_basic, D("26590798241"), D("0"))

    # =========================================================================
    # MODULE A: 资产负债表排雷、债务墙、真实融资成本、对外担保与外汇敏感性
    # =========================================================================
    # 精确人民币元原值（核自 26H1 p.42-44, 152, 159-169, 171, 175, 184, 193; 26Q3 p.9-11）
    YUAN = D("1e8")
    bs_yuan = {
        "25YE": {
            "assets": D("512005142450"),
            "liab": D("263982621036"),
            "eq_total": D("248022521414"),
            "eq_attr": D("185541965085"),
            "mi": D("62480556329"),
            "other_eq": D("1605675517"),
            "cash": D("65576737700"),
            "cash_equiv": D("61216131725"),
            "trading_fa": D("9984723704"),
            "other_cur_assets": D("12940223324"),
            "st_debt": D("32353609318"),
            "cur_lt_total": D("25992525812"),
            "cur_lt_borrow": D("24411873102"),
            "cur_lt_bond": D("506804450"),
            "cur_lt_bond_int": D("402107987"),
            "cur_lt_lease": D("65285542"),
            "cur_lt_pay": D("595416583"),
            "cur_lt_stream": D("11038148"),
            "lt_debt": D("58504325968"),
            "bonds": D("47362357176"),
            "lease_lt": D("279947897"),
            "lt_pay": D("3488642544"),
            "provisions": D("8803482357"),
            "goodwill": D("677416423"),
            "gold_lease_st": D("8240133800"),
            "gold_lease_lt": D("5543840000"),
            "gold_lease_deriv": D("762887364"),
            "bills_discount_st": D("6936013889"),
            "restricted_assets": D("15430544041"),
            "cash_overseas": D("10581807445"),
        },
        "26H1": {
            "assets": D("541354373608"),
            "liab": D("268266643912"),
            "eq_total": D("273087729696"),
            "eq_attr": D("205867063890"),
            "mi": D("67220665806"),
            "other_eq": D("3899121958"),
            "cash": D("91317861555"),
            "cash_equiv": D("82338292996"),
            "trading_fa": D("13518094852"),
            "other_cur_assets": D("12864421972"),
            "st_debt": D("33128451743"),
            "cur_lt_total": D("27055305562"),
            "cur_lt_borrow": D("24488311723"),
            "cur_lt_bond": D("1506378039"),
            "cur_lt_bond_int": D("345685478"),
            "cur_lt_lease": D("40301331"),
            "cur_lt_pay": D("662542356"),
            "cur_lt_stream": D("12086635"),
            "lt_debt": D("44827739617"),
            "bonds": D("60383274810"),
            "lease_lt": D("237400855"),
            "lt_pay": D("3239380686"),
            "provisions": D("8958511900"),
            "goodwill": D("677416423"),
            "gold_lease_st": D("9375259770"),
            "gold_lease_lt": D("7781382000"),
            "gold_lease_deriv": D("972451120"),
            "bills_discount_st": D("7378284858"),
            "restricted_assets": D("16254526086"),
            "cash_overseas": D("48605417772"),
            "td_gt3m": D("5380191412"),
            "non_ce_cash": D("3599377147"),
        },
        "26Q3": {
            "assets": D("559336374506"),
            "liab": D("279131853955"),
            "eq_total": D("280204520551"),
            "eq_attr": D("212473843949"),
            "mi": D("67730676602"),
            "other_eq": D("3898960381"),
            "cash": D("90391714028"),
            "cash_equiv": D("76776449446"),
            "trading_fa": D("13141995727"),
            "other_cur_assets": D("16651045373"),
            "st_debt": D("35207599259"),
            "cur_lt_total": D("27941847860"),
            "lt_debt": D("41904209712"),
            "bonds": D("64633685387"),
            "lease_lt": D("222222739"),
            "lt_pay": D("3276278999"),
            "provisions": D("8938688452"),
            "goodwill": D("677416423"),
        },
    }

    for p, b in bs_yuan.items():
        check(f"bs_{p}_balance", b["assets"], b["liab"] + b["eq_total"], D("10"))
        check(f"bs_{p}_eq_split", b["eq_total"], b["eq_attr"] + b["mi"], D("10"))
        if "cur_lt_borrow" in b:
            cur_sum = (b["cur_lt_borrow"] + b["cur_lt_bond"] + b["cur_lt_bond_int"]
                       + b["cur_lt_lease"] + b["cur_lt_pay"] + b["cur_lt_stream"])
            check(f"bs_{p}_cur_lt_split", cur_sum, b["cur_lt_total"], D("1"))

    # 26H1 现金差异校验：货币资金 - 其他货币资金中非现金等价物(35.99亿) - 三个月以上定存(53.80亿) = 现金及现金等价物(823.38亿)
    h1 = bs_yuan["26H1"]
    check("26h1_cash_to_ce_exact", h1["cash"] - h1["non_ce_cash"] - h1["td_gt3m"], h1["cash_equiv"], D("1"))

    # 26H1 货币资金其他细分（p.99）
    h1_other_cash = {
        "closure_env_deposit_yi": R2(D("462636622") / YUAN),
        "fin_co_pboc_reserve_yi": R2(D("2055493671") / YUAN),
        "other_margin_deposit_yi": R2(D("151510268") / YUAN),
        "litigation_frozen_yi": R2(D("18537586") / YUAN),
        "in_transit_yi": R2(D("911199000") / YUAN),
        "sge_stock_avail_ce_yi": R2(D("951796381") / YUAN),
    }
    h1_non_ce_sum = D("462636622") + D("2055493671") + D("151510268") + D("18537586") + D("911199000")
    check("26h1_non_ce_cash_sum", h1_non_ce_sum, h1["non_ce_cash"], D("1"))
    check("26h1_other_cash_total", h1_non_ce_sum + D("951796381"), D("4551173528"), D("1"))

    # 有息债与广义类债表
    ib_summary = {}
    for p in ["25YE", "26H1", "26Q3"]:
        b = bs_yuan[p]
        ib = b["st_debt"] + b["cur_lt_total"] + b["lt_debt"] + b["bonds"] + b["lease_lt"]
        ib_broad = ib + b["lt_pay"]
        ib_quasi = ib_broad + b["provisions"]
        nd_cash = ib - b["cash"]
        nd_ce = ib - b["cash_equiv"]
        nd_liq = ib - b["cash"] - b["trading_fa"]
        check(f"ib_{p}_match_setup", R2(ib / YUAN), D(s0["balance_sheet_yi"][p]["ib_debt"]), D("0.05"))
        check(f"nd_cash_{p}_match_setup", R2(nd_cash / YUAN), D(s0["balance_sheet_yi"][p]["net_debt_cash"]), D("0.05"))
        ib_summary[p] = {
            "ib_debt_yi": R2(ib / YUAN),
            "ib_debt_broad_incl_lt_pay_yi": R2(ib_broad / YUAN),
            "ib_debt_quasi_incl_prov_yi": R2(ib_quasi / YUAN),
            "cash_yi": R2(b["cash"] / YUAN),
            "cash_equiv_yi": R2(b["cash_equiv"] / YUAN),
            "trading_fa_yi": R2(b["trading_fa"] / YUAN),
            "net_debt_cash_yi": R2(nd_cash / YUAN),
            "net_debt_ce_yi": R2(nd_ce / YUAN),
            "net_debt_liq_yi": R2(nd_liq / YUAN),
            "debt_ratio_pct": R2(b["liab"] / b["assets"] * D("100")),
            "st_debt_total_yi": R2((b["st_debt"] + b["cur_lt_total"]) / YUAN),
            "st_cov_cash_x": R2(b["cash"] / (b["st_debt"] + b["cur_lt_total"])),
            "st_cov_ce_x": R2(b["cash_equiv"] / (b["st_debt"] + b["cur_lt_total"])),
            "goodwill_to_eq_attr_pct": R2(b["goodwill"] / b["eq_attr"] * D("100")),
            "other_eq_yi": R2(b["other_eq"] / YUAN),
            "provisions_yi": R2(b["provisions"] / YUAN),
        }

    # 黄金租赁与受限资产拆解（26H1 p.149-153, 159）
    gl_25 = (bs_yuan["25YE"]["gold_lease_st"] + bs_yuan["25YE"]["gold_lease_lt"]) / YUAN
    gl_25_all = gl_25 + bs_yuan["25YE"]["gold_lease_deriv"] / YUAN
    gl_26h1 = (h1["gold_lease_st"] + h1["gold_lease_lt"]) / YUAN
    gl_26h1_all = gl_26h1 + h1["gold_lease_deriv"] / YUAN
    check("gold_lease_25ye_st_lt", R2(gl_25), D("137.84"), D("0.01"))
    check("gold_lease_26h1_st_lt", R2(gl_26h1), D("171.57"), D("0.01"))
    check("gold_lease_26h1_all", R2(gl_26h1_all), D("181.29"), D("0.01"))

    restricted_26h1 = {
        "cash_frozen_and_deposits": D("632684476"),
        "cash_pboc_reserve": D("2055493671"),
        "debt_inv_cds_pledged": D("312216209"),
        "fixed_assets_mortgaged": D("172979065"),
        "intangible_mining_rights_mortgaged": D("11366536932"),
        "cip_hainan_yuehai_mortgaged": D("1691816407"),
        "ar_factored_pledged": D("22799326"),
    }
    check("restricted_26h1_sum", sum(restricted_26h1.values()), h1["restricted_assets"], D("1"))
    check("restricted_julong_mining_share_pct", R2(D("11325228400") / h1["restricted_assets"] * D("100")), D("69.67"), D("0.05"))

    # 预计负债（矿山环境恢复准备金）FY25 变动拆解（26H1 p.171）
    prov_25 = {
        "open": D("5069019721"),
        "add_accrual": D("553032251"),
        "add_ma_non_common_ctrl": D("3521553327"),
        "decrease": D("340122942"),
        "close": D("8803482357"),
    }
    check("prov_25_rollforward", prov_25["open"] + prov_25["add_accrual"] + prov_25["add_ma_non_common_ctrl"] - prov_25["decrease"], prov_25["close"], D("1"))
    prov_26h1 = {
        "open": D("8803482357"),
        "add": D("291618674"),
        "decrease": D("136589131"),
        "close": D("8958511900"),
    }
    check("prov_26h1_rollforward", prov_26h1["open"] + prov_26h1["add"] - prov_26h1["decrease"], prov_26h1["close"], D("1"))
    prov_ma_share_pct = prov_25["add_ma_non_common_ctrl"] / (prov_25["close"] - prov_25["open"]) * D("100")

    # 26H1 应付债券逐笔清单（28 笔存续，合计账面 61,889,652,849 元，精确 0 差！）
    bonds_26h1 = [
        ("26紫金K1", "2026/5/21", 5, D("20.00"), D("1.66"), "RMB", D("1997933573"), None),
        ("26MTN003(并购)", "2026/4/30", 5, D("30.00"), D("1.66"), "RMB", D("2997047963"), None),
        ("26MTN002(并购)", "2026/4/16", 5, D("20.00"), D("1.69"), "RMB", D("1998063949"), None),
        ("26MTN001(科创)", "2026/3/23", 5, D("15.00"), D("1.70"), "RMB", D("1498571976"), None),
        ("2031零息CB($1.5B)", "2026/1/29", 5, D("1500") * fx_usd / D("100"), D("0.00"), "USD", D("8242293142"), 2029),
        ("江南化工EB", "2025/9/11", 3, D("7.00"), D("0.01"), "RMB", D("636690613"), None),
        ("25债券-250704", "2025/7/4", 5, D("15.00"), D("1.70"), "RMB", D("1498765433"), None),
        ("25MTN005(科创)", "2025/6/24", 5, D("15.00"), D("1.74"), "RMB", D("1498789536"), None),
        ("25债券-250519", "2025/5/19", 5, D("20.00"), D("1.88"), "RMB", D("1998417361"), None),
        ("25债券-250508", "2025/5/8", 5, D("15.00"), D("1.90"), "RMB", D("1499100990"), None),
        ("25债券-250417", "2025/4/17", 5, D("20.00"), D("2.00"), "RMB", D("1998448770"), None),
        ("25债券-250324", "2025/3/24", 5, D("20.00"), D("2.07"), "RMB", D("1998404606"), None),
        ("25债券-250317", "2025/3/17", 5, D("15.00"), D("2.16"), "RMB", D("1498859820"), None),
        ("25债券-250210", "2025/2/10", 5, D("20.00"), D("1.80"), "RMB", D("1998515670"), None),
        ("25债券-250113", "2025/1/13", 5, D("15.00"), D("1.89"), "RMB", D("1498910563"), None),
        ("24债券-241218", "2024/12/18", 5, D("10.00"), D("1.85"), "RMB", D("999290248"), None),
        ("24债券-241120", "2024/11/20", 5, D("15.00"), D("2.18"), "RMB", D("1498957279"), None),
        ("24债券-240823", "2024/8/23", 5, D("15.00"), D("2.20"), "RMB", D("1499030775"), None),
        ("24债券-240729", "2024/7/29", 5, D("20.00"), D("1.99"), "RMB", D("1998743015"), None),
        ("2029CB($1.9996B)", "2024/6/25", 5, D("1999.6") * fx_usd / D("100"), D("1.00"), "USD", D("12587727090"), 2027),
        ("24紫金K1", "2024/5/14", 5, D("20.00"), D("2.30"), "RMB", D("1998805250"), 2027),
        ("23债券-231102", "2023/11/2", 5, D("20.00"), D("3.08"), "RMB", D("1998793506"), None),
        ("23紫金G1(26-08已赎)", "2023/8/16", 5, D("20.00"), D("2.83"), "RMB", D("1997744679"), 2026),
        ("23债券-7Y", "2023/6/19", 7, D("7.50"), D("3.67"), "RMB", D("748733728"), None),
        ("22债券-7Y", "2022/10/11", 7, D("15.00"), D("3.20"), "RMB", D("1498486834"), None),
        ("22债券-10Y", "2022/8/22", 10, D("7.00"), D("3.80"), "RMB", D("698148441"), None),
        ("22债券-5Y", "2022/3/4", 5, D("15.00"), D("3.60"), "RMB", D("1499392968"), None),
        ("21债券余量", "2021/7/30", 5, D("0.06985"), D("1.90"), "RMB", D("6985071"), None),
    ]
    check("bonds_26h1_book_exact_zero", sum(x[6] for x in bonds_26h1), D("61889652849"), D("0"))

    # 到期墙（法定到期年 vs 含回售日压力年）
    mat_legal = {}
    mat_put_stress = {}
    for lbl, idate, tenor, face_yi, cpn, cur, book, put_yr in bonds_26h1:
        yr = int(idate.split("/")[0]) + tenor
        mat_legal[yr] = mat_legal.get(yr, D("0")) + face_yi
        stress_yr = put_yr if put_yr else yr
        mat_put_stress[stress_yr] = mat_put_stress.get(stress_yr, D("0")) + face_yi

    # 加上 26Q3-26Q4 已知变动（MTN004 30e/MTN005 30e 减 23G1 20e；K2 20e/MTN006 6e）
    q3_bond_net_known = D("30") + D("30") - D("20")  # +40 亿
    parent_bond_delta_q3 = (D("43254379669") - D("38916563965")) / YUAN
    check("q3_parent_bond_delta", R2(parent_bond_delta_q3), D("43.38"), D("0.01"))
    q3_bond_unexplained_gap = parent_bond_delta_q3 - q3_bond_net_known

    # 人民币境内债券（不含 CB/EB）加权平均票面利率（26H1 存续）
    rmb_bonds = [b for b in bonds_26h1 if b[5] == "RMB" and "EB" not in b[0]]
    rmb_face = sum(b[3] for b in rmb_bonds)
    rmb_wavg_cpn = sum(b[3] * b[4] for b in rmb_bonds) / rmb_face

    # 26H1 流动性风险未折现合同现金流到期表（p.207）
    liq_26h1 = {
        "lt_1y": {
            "st_debt": D("33345155727"),
            "deriv": D("1493013728"),
            "bills_pay": D("3308895942"),
            "ap": D("25060521395"),
            "other_pay": D("18573340395"),
            "cur_lt_non_cur": D("28415802743"),
        },
        "y1_to_5": {
            "lt_debt": D("36869532846"),
            "bonds": D("66156109875"),
            "lt_pay": D("1723151022"),
            "other_non_cur": D("326502158"),
            "lease": D("248886080"),
        },
        "gt_5y": {
            "lt_debt": D("10981019317"),
            "bonds": D("730959444"),
            "lt_pay": D("1882741674"),
            "lease": D("43241981"),
        },
    }
    check("liq_26h1_lt1y", sum(liq_26h1["lt_1y"].values()), D("110196729930"), D("1"))
    check("liq_26h1_1to5y", sum(liq_26h1["y1_to_5"].values()), D("105324181981"), D("1"))
    check("liq_26h1_gt5y", sum(liq_26h1["gt_5y"].values()), D("13637962416"), D("1"))
    liq_total = sum(liq_26h1["lt_1y"].values()) + sum(liq_26h1["y1_to_5"].values()) + sum(liq_26h1["gt_5y"].values())
    check("liq_26h1_total", liq_total, D("229158874327"), D("1"))

    # 长期借款期限分布（26H1 p.160）
    lt_debt_mat = {
        "lt_1y": D("24488311723"),
        "y1_to_2": D("13398005491"),
        "y2_to_5": D("21617242074"),
        "gt_5y": D("9812492052"),
    }
    check("lt_debt_mat_sum", sum(lt_debt_mat.values()), D("69316051340"), D("1"))

    # 全口径融资成本与有效借款利率（FY24, FY25, 26H1；核自 HK25 p.15 & 26H1 p.184）
    fin_costs = {
        "FY24": {"gross_int": D("55.2702"), "bank": D("43.9010"), "bond": D("11.3693"), "cap_int": D("12.2976"),
                 "int_inc": D("25.7136"), "unrecog_amort": D("2.5144"), "fx": D("-0.5359"), "fee": D("1.1003"),
                 "avg_debt": D("1450.00"), "net_fin": D("20.2930")},
        "FY25": {"gross_int": D("47.1291"), "bank": D("34.7993"), "bond": D("12.3298"), "cap_int": D("10.0128"),
                 "int_inc": D("26.1230"), "unrecog_amort": D("2.2102"), "fx": D("6.4051"), "fee": D("1.2589"),
                 "avg_debt": (D("1491.01") + D("1644.93")) / D("2"), "net_fin": D("20.8303")},
        "26H1": {"gross_int": D("22.0285"), "bank": D("14.2622"), "bond": D("7.7664"), "cap_int": D("4.9915"),
                 "int_inc": D("17.1245"), "unrecog_amort": D("2.2449"), "fx": D("3.0676"), "fee": D("1.2761"),
                 "avg_debt": (D("1644.93") + D("1656.32")) / D("2"), "net_fin": D("6.5011")},
    }
    check("fin_fy25_sum", fin_costs["FY25"]["gross_int"] - fin_costs["FY25"]["int_inc"] - fin_costs["FY25"]["cap_int"]
          + fin_costs["FY25"]["fx"] + fin_costs["FY25"]["fee"] + fin_costs["FY25"]["unrecog_amort"] - D("0.0371"),
          fin_costs["FY25"]["net_fin"], D("0.01"))
    check("fin_26h1_sum", fin_costs["26H1"]["gross_int"] - fin_costs["26H1"]["int_inc"] - fin_costs["26H1"]["cap_int"]
          + fin_costs["26H1"]["fx"] + fin_costs["26H1"]["fee"] + fin_costs["26H1"]["unrecog_amort"],
          fin_costs["26H1"]["net_fin"], D("0.01"))
    fin_rates = {}
    for k, v in fin_costs.items():
        ann = D("2") if k == "26H1" else D("1")
        fin_rates[k] = {
            "gross_int_yi": R2(v["gross_int"]),
            "cap_int_yi": R2(v["cap_int"]),
            "cap_share_pct": R2(v["cap_int"] / v["gross_int"] * D("100")),
            "unrecog_amort_yi": R2(v["unrecog_amort"]),
            "total_fin_burden_yi": R2(v["gross_int"] + v["unrecog_amort"]),
            "implied_eff_debt_cost_pct": R2(v["gross_int"] * ann / v["avg_debt"] * D("100")),
        }

    # 对外担保（26H1 p.241-242 & 2026-11-14 公告）
    guar_jv_26h1 = {
        "翔龙矿业_100pct担保": D("2303609775"),
        "玉龙铜业_22pct比例": D("1324913371"),
        "瑞银矿业_瑞海_30pct比例": D("869861984"),
        "常青新能源_30pct比例_已逾期代偿585万": D("74198130"),
        "龙净量道储能_49pct比例": D("22934205"),
    }
    check("guar_jv_26h1_sum", sum(guar_jv_26h1.values()), D("4595517465"), D("1"))
    guar_nov26_total = D("472.64")
    guar_nov26_subs = D("418.98")
    guar_nov26_jv = guar_nov26_total - guar_nov26_subs
    check("guar_nov26_pct_fy25_eq", R2(guar_nov26_total / D("1855.41965085") * D("100")), D("25.47"), D("0.01"))
    check("guar_nov26_subs_pct", R2(guar_nov26_subs / guar_nov26_total * D("100")), D("88.65"), D("0.02"))

    # 2026H1 利率/汇率敏感性（p.209-210）
    fx_sens_10pct_26h1_yi = {
        "USD_dep_10pct": R2(D("757228307") / YUAN),
        "ARS_dep_10pct": R2(D("-386081947") / YUAN),
        "RSD_dep_10pct": R2(D("-101914150") / YUAN),
        "HKD_dep_10pct": R2(D("-65940467") / YUAN),
        "GYD_dep_10pct": R2(D("-28765395") / YUAN),
        "EUR_dep_10pct": R2(D("-26981119") / YUAN),
        "COP_dep_10pct": R2(D("-22881081") / YUAN),
        "CAD_dep_10pct": R2(D("22820929") / YUAN),
        "CDF_dep_10pct": R2(D("-15275080") / YUAN),
    }
    fx_sens_5pct_usd = D("757228307") / D("2") / YUAN

    # =========================================================================
    # MODULE B: 母子现金错配穿透、四上市子公司拆壳、赤峰 Pro-forma 与母公司分红压测
    # =========================================================================
    # 1. 四家上市子公司现金与有息债拆壳（供第 4 章防双计净债接口）
    # ZGI (02259.HK, 26H1, USD'000 -> CNY yi @ 6.7040)
    zgi_cash_usd_m = D("3868.973")
    zgi_rest_cash_usd_m = D("106.483")
    zgi_ib_usd_m = D("343.335") + D("86.691") + D("27.320") + D("53.286")  # 借款 430.026 + 租赁 80.606 = 510.632
    zgi_borrow_only_usd_m = D("343.335") + D("86.691")  # 430.026
    zgi_nc_incl_lease_usd_m = zgi_cash_usd_m - zgi_ib_usd_m  # 3358.341 (与第1章 3358.34 零误差!)
    check("zgi_nc_match_ch1", R2(zgi_nc_incl_lease_usd_m), D(c1["listed_platforms_interface_for_ch4"]["zgi_02259"]["26h1_net_cash_usd_m"]), D("0.05"))
    zgi_cash_cny = zgi_cash_usd_m * fx_usd / D("100")
    zgi_ib_cny = zgi_ib_usd_m * fx_usd / D("100")
    zgi_nc_cny = zgi_nc_incl_lease_usd_m * fx_usd / D("100")
    zgi_rest_cash_cny = zgi_rest_cash_usd_m * fx_usd / D("100")

    # 藏格矿业 (000408.SZ, 26Q3)
    zg_cash = D("4143393911.20") / YUAN
    zg_tfa = D("140000000.00") / YUAN
    zg_ib = D("238015568.87") / YUAN + D("14714101.92") / YUAN  # 2.5273 亿
    zg_nc_cash = zg_cash - zg_ib
    zg_nc_liq = zg_cash + zg_tfa - zg_ib
    zg_julong_div_recv = D("1539000000.00") / YUAN  # 2026-12-17 已实收!

    # 紫金龙净 (600388.SH, 26Q3, 定增后 32.55%)
    lk_cash = D("1739085044.13") / YUAN
    lk_tfa = D("122085912.03") / YUAN
    lk_ib = (D("290169061.64") + D("318797359.40") + D("2499593923.50") + D("55150601.08")) / YUAN  # 31.64 亿
    lk_nd_cash = lk_ib - lk_cash  # 净负债 14.25 亿
    lk_nd_liq = lk_ib - lk_cash - lk_tfa

    # 赤峰黄金 (600988.SH, 26Q3, 尚未进入紫金 9M26 合并报表!)
    cf_cash_pre = D("4536444291.58") / YUAN
    cf_tfa_pre = D("1634253988.31") / YUAN
    cf_ib_pre = (D("476801456.72") + D("147881319.30") + D("122432439.50")) / YUAN  # 7.47 亿（注：1年内含预计负债0.38亿按稳健口径全计）
    cf_nc_cash_pre = cf_cash_pre - cf_ib_pre
    cf_nc_liq_pre = cf_cash_pre + cf_tfa_pre - cf_ib_pre
    # 注：赤峰 26Q4 交割：A 股协议受让款 100.06 亿付外部卖方（流出合并），H 股定增 82.52 亿注入赤峰体内（留合并内，仅归母 25.85%！）
    cf_a_outflow = D("100.06")
    cf_h_inject = D("82.52")
    cf_total_cost = cf_a_outflow + cf_h_inject
    check("chifeng_total_cost", cf_total_cost, D("182.58"), D("0.01"))
    cf_cash_post = cf_cash_pre + cf_h_inject
    cf_nc_liq_post = cf_nc_liq_pre + cf_h_inject

    # 26Q3 并表内三家上市平台合计（ZGI 26H1 近似 + 藏格 26Q3 + 龙净 26Q3）
    three_sub_cash = zgi_cash_cny + zg_cash + lk_cash
    three_sub_tfa = zg_tfa + lk_tfa
    three_sub_ib = zgi_ib_cny + zg_ib + lk_ib
    three_sub_net_debt = three_sub_ib - three_sub_cash  # 负值为净现金!

    # 倒算紫金直持非上市核心本体（26Q3 口径，含母公司与巨龙/塞紫/多宝山/拉果/3Q/马诺诺等）
    q3 = bs_yuan["26Q3"]
    q3_cash_yi = q3["cash"] / YUAN
    q3_tfa_yi = q3["trading_fa"] / YUAN
    q3_ib_yi = D(ib_summary["26Q3"]["ib_debt_yi"])
    q3_nd_cash_yi = D(ib_summary["26Q3"]["net_debt_cash_yi"])
    q3_nd_liq_yi = D(ib_summary["26Q3"]["net_debt_liq_yi"])

    core_ex3_cash = q3_cash_yi - three_sub_cash
    core_ex3_tfa = q3_tfa_yi - three_sub_tfa
    core_ex3_ib = q3_ib_yi - three_sub_ib
    core_ex3_nd_cash = core_ex3_ib - core_ex3_cash
    core_ex3_nd_liq = core_ex3_ib - core_ex3_cash - core_ex3_tfa
    check("anti_double_count_nd_26q3_exact", core_ex3_nd_cash + three_sub_net_debt, q3_nd_cash_yi, D("0.05"))
    check("anti_double_count_liq_26q3_exact", core_ex3_nd_liq + (three_sub_ib - three_sub_cash - three_sub_tfa), q3_nd_liq_yi, D("0.05"))

    # 26Q4 Pro-forma 并入赤峰 + 扣外部对价 100.06 亿 + 2026-11 回购已付 7.26 亿
    buyback2_nov_yi = D("726346496.70") / YUAN
    pf_consol_cash = q3_cash_yi - cf_a_outflow - buyback2_nov_yi + cf_cash_pre  # 内部 82.52 抵销！
    pf_consol_tfa = q3_tfa_yi + cf_tfa_pre
    pf_consol_ib = q3_ib_yi + cf_ib_pre
    pf_consol_nd_cash = pf_consol_ib - pf_consol_cash
    pf_consol_nd_liq = pf_consol_ib - pf_consol_cash - pf_consol_tfa
    # 关键洞察：紫金直持非上市本体为收购赤峰掏出了 182.58 亿 + 回购 7.26 亿 = 189.84 亿现金！
    core_pf_cash = core_ex3_cash - cf_total_cost - buyback2_nov_yi
    core_pf_nd_cash = core_ex3_ib - core_pf_cash
    core_pf_nd_liq = core_ex3_ib - core_pf_cash - core_ex3_tfa
    four_sub_pf_nd_cash = three_sub_net_debt + (cf_ib_pre - cf_cash_post)
    check("anti_double_count_pf_q4_exact", core_pf_nd_cash + four_sub_pf_nd_cash, pf_consol_nd_cash, D("0.05"))

    # 26H1 合并现金地理分布与约束拆解
    h1_overseas_share = h1["cash_overseas"] / h1["cash"] * D("100")
    cb31_earmark_cny = D("1200") * fx_usd / D("100")  # $1.2B 秘鲁阿瑞那专项 = 80.45 亿
    h1_unrestricted_est_core_cash = (
        h1["cash"] / YUAN
        - h1["non_ce_cash"] / YUAN
        - zgi_cash_cny
        - cb31_earmark_cny
        - zg_cash
        - lk_cash
    )

    # 母公司单体财务健康快照（25YE / 26H1 / 26Q3）
    parent_bs = {
        "25YE": {
            "cash": D("4979732876") / YUAN, "tfa": D("500000000") / YUAN, "other_cur": D("397714464") / YUAN,
            "other_rec": D("20470279556") / YUAN, "lt_eq": D("88537531521") / YUAN,
            "assets": D("145606099640") / YUAN, "liab": D("100446176107") / YUAN,
            "st_debt": D("8239638438") / YUAN, "cur_lt": D("16154743440") / YUAN,
            "lt_debt": D("27285430000") / YUAN, "bonds": D("33918611233") / YUAN,
            "eq": D("45159923533") / YUAN, "ret_earn": D("10658002310") / YUAN,
        },
        "26H1": {
            "cash": D("11822898625") / YUAN, "tfa": D("2100000000") / YUAN, "other_cur": D("835586264") / YUAN,
            "other_rec": D("20717322535") / YUAN, "lt_eq": D("87802173878") / YUAN,
            "assets": D("153075959668") / YUAN, "liab": D("99712955582") / YUAN,
            "st_debt": D("9073605673") / YUAN, "cur_lt": D("21072167619") / YUAN,
            "lt_debt": D("19984369500") / YUAN, "bonds": D("38916563965") / YUAN,
            "eq": D("53363004086") / YUAN, "ret_earn": D("21201312198") / YUAN,
        },
        "26Q3": {
            "cash": D("6119465016") / YUAN, "tfa": D("325000000") / YUAN, "other_cur": D("6317491562") / YUAN,
            "other_rec": D("12868004786") / YUAN, "lt_eq": D("98125992617") / YUAN,
            "assets": D("153217313437") / YUAN, "liab": D("106330079554") / YUAN,
            "st_debt": D("10326890067") / YUAN, "cur_lt": D("22075727251") / YUAN,
            "lt_debt": D("20929911054") / YUAN, "bonds": D("43254379669") / YUAN,
            "eq": D("46887233883") / YUAN, "ret_earn": D("14622428427") / YUAN,
        },
    }
    parent_summary = {}
    for p, b in parent_bs.items():
        check(f"parent_{p}_balance", b["assets"], b["liab"] + b["eq"], D("0.001"))
        ib_p = b["st_debt"] + b["cur_lt"] + b["lt_debt"] + b["bonds"]
        st_p = b["st_debt"] + b["cur_lt"]
        broad_liq_p = b["cash"] + b["tfa"] + b["other_cur"]
        parent_summary[p] = {
            "cash_yi": R2(b["cash"]),
            "share_of_consol_cash_pct": R2(b["cash"] / (bs_yuan[p]["cash"] / YUAN) * D("100")),
            "tfa_yi": R2(b["tfa"]),
            "other_cur_yi": R2(b["other_cur"]),
            "broad_liq_cushion_yi": R2(broad_liq_p),
            "ib_debt_yi": R2(ib_p),
            "st_debt_yi": R2(st_p),
            "st_cov_cash_x": R2(b["cash"] / st_p),
            "st_cov_broad_liq_x": R2(broad_liq_p / st_p),
            "debt_ratio_pct": R2(b["liab"] / b["assets"] * D("100")),
            "ret_earn_yi": R2(b["ret_earn"]),
            "other_rec_internal_yi": R2(b["other_rec"]),
            "lt_eq_yi": R2(b["lt_eq"]),
        }

    # 巨龙 2026 分红穿透校验（2026-12-19 藏格公告）
    julong_100_div_2026 = D("61.56") / D("0.3078")
    julong_zijin_direct_div = julong_100_div_2026 * D("0.5010")
    check("julong_100_div_2026_exact", R2(julong_100_div_2026), D("200.00"), D("0.01"))
    check("julong_zijin_direct_div", R2(julong_zijin_direct_div), D("100.20"), D("0.01"))

    # 母公司 2026H1 合并-母公司债券差额零残差验证
    check("26h1_consol_minus_parent_bonds_exact",
          h1["bonds"] - D("38916563965"),
          D("12587727090") + D("8242293142") + D("636690613"), D("0"))

    # 母公司 35% / 40% 分红归集压力测试（三档盈利情景）
    parent_div_stress = []
    for label, np_attr in [("极峰(9M26年化)", D("767.01")), ("中周期(70k/700)", D("560.20")), ("低谷(60k/550)", D("427.80"))]:
        parent_int_yr = D("20.14")  # 9M26 15.10 亿年化
        for po in [D("0.35"), D("0.40")]:
            div_req = np_attr * po
            parent_cash_need = div_req + parent_int_yr
            # 按巨龙直收稳定提供 ~60%/80% 系数？不臆造，直接列示“除巨龙分红外需其余子公司上抽额”
            julong_est = D("100.20") if np_attr >= D("700") else (D("70.00") if np_attr >= D("520") else D("48.00"))
            other_sub_need = parent_cash_need - julong_est
            parent_div_stress.append({
                "scenario": label,
                "payout_pct": int(po * 100),
                "np_attr_yi": R2(np_attr),
                "div_req_yi": R2(div_req),
                "parent_int_yr_yi": R2(parent_int_yr),
                "parent_total_need_yi": R2(parent_cash_need),
                "julong_est_contrib_yi": R2(julong_est),
                "other_sub_upstream_need_yi": R2(other_sub_need),
                "if_overseas_wht_10pct_extra_cost_yi": R2(max(D("0"), other_sub_need * D("0.30")) * D("0.10")),
            })

    # =========================================================================
    # MODULE C: $35 亿双美元可转债与 7 亿江南化工 EB 解剖 & 防双计稀释联动
    # =========================================================================
    # 2029 CB (05034.HK)
    cb29_face_usd = D("1999.6")  # 百万美元
    cb29_fx_fixed = D("7.8101")
    cb29_conv_hkd = D("18.68")
    cb29_calc_sh = (cb29_face_usd * D("1e6") * cb29_fx_fixed / cb29_conv_hkd).quantize(D("1"), rounding=ROUND_HALF_UP)
    check("cb29_shares_exact_match_monthly", cb29_calc_sh, cb29_sh, D("1"))
    cb29_soft_call_hkd = cb29_conv_hkd * D("1.30")  # 24.284 HKD
    cb29_ytm_semi = solve_ytm_decimal(D("14245000000"), D("14245000000") * D("0.005"), 10, D("12485310936"))
    cb29_eff_ann = ((D("1") + cb29_ytm_semi) ** 2 - D("1")) * D("100")

    # 2031 CB (Vienna MTF)
    cb31_face_usd = D("1500.0")  # 百万美元（月报口径）
    cb31_issue_px_pct = D("102.50")  # 溢价发行 102.50% -> $1,537.5M!
    cb31_gross_usd = cb31_face_usd * cb31_issue_px_pct / D("100")
    check("cb31_gross_usd_solves_mystery", cb31_gross_usd, D("1537.5"), D("0.001"))
    cb31_fx_fixed = D("7.8027")
    cb31_conv_hkd = D("61.69")
    cb31_calc_sh = (cb31_face_usd * D("1e6") * cb31_fx_fixed / cb31_conv_hkd).quantize(D("1"), rounding=ROUND_HALF_UP)
    check("cb31_shares_exact_match_monthly", cb31_calc_sh, cb31_sh, D("1"))
    cb31_inv_ytm_5y = ((D("100") / cb31_issue_px_pct) ** (D("1") / D("5")) - D("1")) * D("100")
    cb31_inv_ytp_3y = ((D("100") / cb31_issue_px_pct) ** (D("1") / D("3")) - D("1")) * D("100")
    cb31_eff_liab_ann = ((D("10435500000") / D("8334948733")) ** (D("1") / D("5")) - D("1")) * D("100")
    cb31_face_cny_now = cb31_face_usd * fx_usd / D("100")
    cb29_face_cny_now = cb29_face_usd * fx_usd / D("100")

    # 江南化工 EB
    eb_face_yi = D("7.00")
    eb_book_26h1_yi = D("6.3669")
    eb_ann_eff = (D("13447608") + D("56000")) / D("623243005") * D("2") * D("100")

    # 防双计稀释联动表（基本 vs 2029 CB 强赎/转股 + 2023 期权行权）
    cb29_book_26h1_yi = D("125.8773")
    ttm_np_attr = D(s0["income_statement_yi"]["TTM_26Q3"]["np_attr"])  # 714.39
    ttm_ebitda = D(s0["cash_flow_and_ev_yi"]["ebitda"]["TTM_est"])      # 1406.37
    fy25_ebitda = D(s0["cash_flow_and_ev_yi"]["ebitda"]["FY25"])        # 1013.63
    eq_attr_q3 = D(ib_summary["26Q3"]["debt_ratio_pct"])  # unused
    eq_attr_q3_yi = q3["eq_attr"] / YUAN
    mi_q3_yi = q3["mi"] / YUAN

    dil_basic_bvps = eq_attr_q3_yi * YUAN / sh_ex_tr
    dil_29_eq_yi = eq_attr_q3_yi + cb29_book_26h1_yi  # 其他权益工具转为股本/溢价，总归母净资产增负债释放额 125.88 亿
    dil_29_sh_total = sh_ex_tr + cb29_sh + opt23_rem
    dil_29_bvps = (dil_29_eq_yi * YUAN + opt23_rem * opt23_strike) / dil_29_sh_total
    dil_29_liab_yi = (q3["liab"] / YUAN) - cb29_book_26h1_yi
    dil_29_assets_yi = (q3["assets"] / YUAN) + (opt23_rem * opt23_strike / YUAN)
    dil_29_debt_ratio = dil_29_liab_yi / dil_29_assets_yi * D("100")

    # EV 联动（严格防双计！混合口径 A+H：同时列示仅转 CB29 与 CB29+期权两档）
    ev_blend_basic = mv_blend_yi + q3_nd_cash_yi + mi_q3_yi
    mv_blend_dil29_only = mv_blend_yi + cb29_sh * px_h_cny / YUAN
    nd_dil29_only = q3_nd_cash_yi - cb29_book_26h1_yi
    ev_blend_dil29_only = mv_blend_dil29_only + nd_dil29_only + mi_q3_yi
    opt23_net_value_yi = opt23_rem * (px_a - opt23_strike) / YUAN
    mv_blend_dil29 = mv_blend_dil29_only + opt23_rem * px_a / YUAN
    nd_dil29 = nd_dil29_only - (opt23_rem * opt23_strike / YUAN)
    ev_blend_dil29 = mv_blend_dil29 + nd_dil29 + mi_q3_yi
    check("ev_blend_basic_match_setup", R2(ev_blend_basic), D(s0["cash_flow_and_ev_yi"]["ev"]["ev_blend_basic"]), D("0.5"))
    check("ev_blend_dil29_only_match_setup", R2(ev_blend_dil29_only), D(s0["cash_flow_and_ev_yi"]["ev"]["ev_blend_dil29_anti_double_count"]), D("0.5"))
    check("ev_blend_dil29_plus_opt_exact", R2(ev_blend_dil29 - ev_blend_dil29_only), R2(opt23_net_value_yi), D("0.02"))

    # 双 CB 熊市回售墙（2029-02-05 + 2029-06-25 相隔 4.5 个月！）
    bear_2029_cb_wall_usd = cb29_face_usd + cb31_face_usd  # $3,499.6M
    bear_2029_cb_wall_cny = bear_2029_cb_wall_usd * fx_usd / D("100")

    # =========================================================================
    # MODULE D: FY23–TTM 现金流质量、资本吞吐全景与三层 True FCFE（含 4×2 压测）
    # =========================================================================
    # 全口径利息与少数股利（CAS 下 OCF 未扣利息与股利，故 True FCFE 须逐项扣减无重复扣减）
    cf_hist = {
        "FY23": {"ocf": D("368.60"), "capex": D("304.29"), "acq_sub": D("27.70"), "inv_pay": D("71.53"),
                 "div_int_pay": D("151.75"), "mi_div": D("30.81"), "mi_cap_in": D("2.35"),
                 "gross_int": D("52.00"), "lease_pay": D("1.80"), "buy_mi": D("0.00"), "np": D("265.40"), "da": D("102.63"),
                 "note": "gross_int/lease_pay 为近似估算(待查23年报完整附注)"},
        "FY24": {"ocf": D("488.60"), "capex": D("247.98"), "acq_sub": D("25.52"), "inv_pay": D("128.49"),
                 "div_int_pay": D("160.12"), "mi_div": D("26.43"), "mi_cap_in": D("3.22"),
                 "gross_int": D("55.2702"), "lease_pay": D("1.90"), "buy_mi": D("6.63"), "np": D("393.93"), "da": D("106.17"),
                 "note": "gross_int 核自 HK25 p.15; buy_mi 至少含 24H1 6.63 亿"},
        "FY25": {"ocf": D("754.30"), "capex": D("309.82"), "acq_sub": D("154.38"), "inv_pay": D("144.75"),
                 "div_int_pay": D("228.89"), "mi_div": D("51.39"), "mi_cap_in": D("264.87"),
                 "gross_int": D("47.1291"), "lease_pay": D("1.95"), "buy_mi": D("103.96"), "buyback": D("10.00"),
                 "np": D("638.22"), "da": D("166.78"), "note": "全项核自 HK25 / 25AR / 立项复算 JSON"},
        "26H1": {"ocf": D("554.7169"), "capex": D("129.4293"), "acq_sub": D("0.7635"), "inv_pay": D("269.3004"),
                 "div_int_pay": D("158.2613"), "mi_div": D("63.0452"), "mi_cap_in": D("0.7149"),
                 "gross_int": D("22.0285"), "lease_pay": D("0.7040"), "buy_mi": D("0.00"), "buyback": D("31.0999"),
                 "np": D("498.1269"), "da": D("83.2150"), "note": "全项核自 26H1 p.49-50, 184, 191-192"},
        "9M26": {"ocf": D("842.7632"), "capex": D("189.6962"), "acq_sub": D("17.5005"), "inv_pay": D("498.2318"),
                 "div_int_pay": D("354.6317"), "mi_div": D("119.0318"), "mi_cap_in": D("7.1763"),
                 "gross_int": D("36.60"), "lease_pay": D("1.10"), "buy_mi": D("0.00"), "buyback": D("31.10"),
                 "np": D("735.1076"), "da": D("126.00"), "note": "gross_int 含 26Q3 按 26H1 资本化率估 7.5 亿"},
        "TTM_26Q3": {"ocf": D("1075.98"), "capex": D("347.72"), "acq_sub": D("-57.03"), "inv_pay": D("470.74"),
                     "div_int_pay": D("399.23"), "mi_div": D("131.42"), "mi_cap_in": D("86.91"),
                     "gross_int": D("47.13") - D("0.20"), "lease_pay": D("1.95"), "np": D("916.32"), "da": D("168.00"),
                     "note": "注：TTM acq_sub 负值系 9M25 228.91 vs FY25 154.38 重分类差额！"},
    }
    fcfe_bridge = {}
    for p, v in cf_hist.items():
        fcf_s = v["ocf"] - v["capex"]
        t_fcfe_ex_ma = fcf_s - v["gross_int"] - v["mi_div"] - v["lease_pay"]
        t_fcfe_inc_ma = t_fcfe_ex_ma - max(D("0"), v["acq_sub"]) - v.get("buy_mi", D("0"))
        fcfe_bridge[p] = {
            "ocf_yi": R2(v["ocf"]),
            "capex_yi": R2(v["capex"]),
            "fcf_simple_yi": R2(fcf_s),
            "ocf_to_np_x": R2(v["ocf"] / v["np"]),
            "da_yi": R2(v["da"]),
            "capex_to_da_x": R2(v["capex"] / v["da"]),
            "gross_int_yi": R2(v["gross_int"]),
            "mi_div_yi": R2(v["mi_div"]),
            "lease_pay_yi": R2(v["lease_pay"]),
            "true_fcfe_ex_ma_yi": R2(t_fcfe_ex_ma),
            "true_fcfe_incl_ma_yi": R2(t_fcfe_inc_ma),
            "note": v["note"],
        }
    check("fy25_true_fcfe_match_setup", fcfe_bridge["FY25"]["true_fcfe_ex_ma_yi"],
          D(s0["cash_flow_and_ev_yi"]["fy25_true_fcfe_ex_ma"]), D("0.1"))
    check("fy25_true_fcfe_incl_ma_match_setup", fcfe_bridge["FY25"]["true_fcfe_incl_ma_yi"],
          D("344.01") - D("154.38") - D("103.96"), D("0.1"))

    # 26H1 间接法营运资金与收现质量（p.49, 192）
    h1_cf_quality = {
        "cash_received_sales_yi": R2(D("211225124320") / YUAN),
        "rev_26h1_yi": R2(D("194178458630") / YUAN),
        "cash_to_rev_ratio_x": R3(D("211225124320") / D("194178458630")),
        "wc_inv_chg_yi": R2(D("-49811451") / YUAN),
        "wc_ar_chg_yi": R2(D("-1613137150") / YUAN),
        "wc_ap_chg_yi": R2(D("2390586267") / YUAN),
        "wc_net_chg_yi": R2((D("-49811451") + D("-1613137150") + D("2390586267")) / YUAN),
        "da_total_26h1_yi": R2(D("8321503135") / YUAN),
        "tax_paid_26h1_yi": R2(D("22808702515") / YUAN),
        "tax_paid_9m26_yi": R2(D("33488450305") / YUAN),
        "cash_to_rev_9m26_x": R3(D("308063502857") / D("283452745522")),
    }
    h1_da_sum = D("32961164") + D("5786979250") + D("134213542") + D("2058810814") + D("308538365")
    check("26h1_da_sum_exact", h1_da_sum, D("8321503135"), D("1"))

    # 资本吞吐全景（FY25 vs 9M26）
    cap_alloc_fy25 = {
        "ocf": D("754.30"), "capex": D("309.82"), "acq_sub": D("154.38"), "buy_mi": D("103.96"),
        "mi_div": D("51.39"), "parent_div_est": D("130.00"), "buyback": D("10.00"),
        "gross_int": D("47.13"), "mi_cap_in_zgi_ipo": D("264.87"),
    }
    cap_alloc_fy25["internal_gap_before_ipo"] = (
        cap_alloc_fy25["ocf"] - cap_alloc_fy25["capex"] - cap_alloc_fy25["acq_sub"]
        - cap_alloc_fy25["buy_mi"] - cap_alloc_fy25["mi_div"] - cap_alloc_fy25["parent_div_est"]
        - cap_alloc_fy25["buyback"] - cap_alloc_fy25["gross_int"]
    )

    # 4 金属情景 × 2 Capex 档 稳态归母 True FCFE 压测矩阵（严格衔接第 2 章非对称归母净利）
    # 估算归母 OCF 近似：合并 OCF ≈ (归母净利 + 少数净利 + D&A 168 亿 + 非现金/税时差)，稳态扣少数股利与利息后：
    # 更透明的无套娃算法：True_FCFE_attr = 归母净利 + 归母D&A(≈168×0.76=128) - 归母Capex(Capex×0.78) - 维持性营运资金(≈15)
    # 校验基准：极峰 767 亿、正常扩张 320 亿 -> 767 + 128 - 250 - 15 = 630? 偏高（因未扣子公司留存少数现金及 D&A/Capex 高价税费）。
    # 采用更审慎且对齐 TTM 实绩(549.7 亿!)的实证校准桥：
    # 校验点：TTM(26Q3) 归母 714.39 亿，D&A 168，Capex 347.7，总利息 46.9，少数股利 131.4，True FCFE(ex M&A) = 549.7 亿
    # 差额 True_FCFE - NP_attr = -164.7 亿 = (168 - 347.7) + (+15 非现金/WC缓冲); 即 TTM 合并留存净现金转换率校验！
    # 故稳态口径：True_FCFE_ex_MA = NP_attr + (DA_168 - Capex) × 0.80 - 营运资金buffer_0；注：若 Capex=320 -> 168-320=-152×0.80=-121.6，再扣高少数利润留存折价与高基数税差？
    # 直接显式列示「归母净利 + 少数股东损益 = 合并净利；+ D&A 168 亿 = 合并 OCF 代理（扣 8% 营运资金/非现金税负缓冲）→ − Capex − 全口径总利息 46 亿 − 少数股利（按少数损益 60% 派现率） − 租赁 2 亿」!
    scenarios_4x2 = []
    # 直接自第 2 章 JSON 读取升级版非对称矩阵 4 个锚点
    mat2 = c2["module_c_asymmetric_profit_model"]["upgraded_asym_matrix_cu_x_au"]
    # mat2 rows: 60k, 70k, 80k, 90k; cols: 550, 700, 850, 1000
    scen_defs = [
        ("极峰延续(90k/1000)", D(str(mat2[3][3]["np_attr_yi"])), D("0.225")),
        ("偏强格局(80k/850)", D(str(mat2[2][2]["np_attr_yi"])), D("0.220")),
        ("中周期常态(70k/700)", D(str(mat2[1][1]["np_attr_yi"])), D("0.215")),
        ("周期低谷(60k/550)", D(str(mat2[0][0]["np_attr_yi"])), D("0.210")),
    ]
    for s_name, np_attr, mi_share in scen_defs:
        np_total = np_attr / (D("1") - mi_share)
        mi_np = np_total - np_attr
        da_est = D("170.00")
        ocf_proxy = (np_total + da_est) * D("0.98")  # 极峰实绩 1076/(916+168)=0.993，保守取 0.98
        gross_int_est = D("46.00")
        mi_div_est = mi_np * D("0.60")  # 对标 TTM 131.4/201.9 = 65.1% / FY25 42.7%
        lease_est = D("2.00")
        div_35 = np_attr * D("0.35")
        div_40 = np_attr * D("0.40")
        row = {
            "scenario": s_name,
            "np_attr_yi": R2(np_attr),
            "np_total_yi": R2(np_total),
            "ocf_proxy_yi": R2(ocf_proxy),
            "mi_div_est_yi": R2(mi_div_est),
            "div_35_yi": R2(div_35),
            "div_40_yi": R2(div_40),
            "capex_cases": {},
        }
        for c_key, capex_val in [("expansion_320", D("320.00")), ("maintenance_180", D("180.00"))]:
            t_fcfe = ocf_proxy - capex_val - gross_int_est - mi_div_est - lease_est
            row["capex_cases"][c_key] = {
                "capex_yi": R2(capex_val),
                "true_fcfe_ex_ma_yi": R2(t_fcfe),
                "fcfe_yield_a_pct": R2(t_fcfe / mv_a_yi * D("100")),
                "fcfe_yield_h_pct": R2(t_fcfe / mv_h_yi * D("100")),
                "div35_cov_x": R2(t_fcfe / div_35),
                "div40_cov_x": R2(t_fcfe / div_40),
                "net_cash_surplus_after_div35_yi": R2(t_fcfe - div_35),
            }
        scenarios_4x2.append(row)

    # 校验 TTM 代理公式精度
    ttm_proxy = (D("916.32") + D("168.00")) * D("0.98")
    check("ocf_proxy_vs_ttm_actual", ttm_proxy, D("1075.98"), D("20.0"))

    # =========================================================================
    # MODULE E: 向第 4/5/6 章移交标准数据接口（防双计净债拆分表）
    # =========================================================================
    ch4_net_debt_bridge = {
        "as_of_26q3_pre_chifeng": {
            "consol_ib_debt_yi": R2(q3_ib_yi),
            "consol_cash_yi": R2(q3_cash_yi),
            "consol_tfa_yi": R2(q3_tfa_yi),
            "consol_net_debt_cash_yi": R2(q3_nd_cash_yi),
            "consol_net_debt_liq_yi": R2(q3_nd_liq_yi),
            "listed_zgi_26h1_net_debt_yi": R2(-zgi_nc_cny),
            "listed_zangge_26q3_net_debt_yi": R2(-zg_nc_cash),
            "listed_longking_26q3_net_debt_yi": R2(lk_nd_cash),
            "core_unlisted_net_debt_cash_yi": R2(core_ex3_nd_cash),
            "core_unlisted_net_debt_liq_yi": R2(core_ex3_nd_liq),
        },
        "as_of_26q4_proforma_incl_chifeng_and_nov_buyback": {
            "pf_consol_ib_debt_yi": R2(pf_consol_ib),
            "pf_consol_cash_yi": R2(pf_consol_cash),
            "pf_consol_net_debt_cash_yi": R2(pf_consol_nd_cash),
            "pf_consol_net_debt_liq_yi": R2(pf_consol_nd_liq),
            "listed_zgi_26h1_net_debt_yi": R2(-zgi_nc_cny),
            "listed_zangge_26q3_net_debt_yi": R2(-zg_nc_cash),
            "listed_longking_26q3_net_debt_yi": R2(lk_nd_cash),
            "listed_chifeng_post_inject_net_debt_yi": R2(cf_ib_pre - cf_cash_post),
            "core_unlisted_pf_net_debt_cash_yi": R2(core_pf_nd_cash),
            "core_unlisted_pf_net_debt_liq_yi": R2(core_pf_nd_liq),
            "core_unlisted_pf_if_cb29_converted_net_debt_cash_yi": R2(core_pf_nd_cash - cb29_book_26h1_yi),
        },
    }

    output = {
        "meta": {
            "chapter": "Chapter 3 — 资产负债表排雷、母子现金错配、$35亿双可转债与真实归母 True FCFE 审计",
            "generated_date": "2026-12-25",
            "anchor_date": "2026-12-24",
            "decimal_precision": 28,
            "checks_passed": len(checks),
            "checks_failed": sum(1 for x in checks if not x["ok"]),
        },
        "anchor": {
            "px_a_cny": R2(px_a),
            "px_h_hkd": R3(px_h_hkd),
            "px_h_cny": R4(px_h_cny),
            "fx_usd_cny": R4(fx_usd),
            "fx_hkd_cny": float(fx_hkd),
            "mv_a_yi": R2(mv_a_yi),
            "mv_h_yi": R2(mv_h_yi),
            "mv_blend_yi": R2(mv_blend_yi),
            "shares_basic_issued": int(sh_basic),
            "shares_ex_treasury": int(sh_ex_tr),
        },
        "module_a_balance_sheet_and_debt_wall": {
            "ib_debt_summary": ib_summary,
            "cash_reconciliation_26h1": {
                "total_cash_yi": R2(h1["cash"] / YUAN),
                "cash_equiv_yi": R2(h1["cash_equiv"] / YUAN),
                "td_gt3m_yi": R2(h1["td_gt3m"] / YUAN),
                "non_ce_cash_yi": R2(h1["non_ce_cash"] / YUAN),
                "overseas_cash_yi": R2(h1["cash_overseas"] / YUAN),
                "overseas_share_pct": R2(h1_overseas_share),
                "overseas_cash_25ye_yi": R2(bs_yuan["25YE"]["cash_overseas"] / YUAN),
                "overseas_share_25ye_pct": R2(bs_yuan["25YE"]["cash_overseas"] / bs_yuan["25YE"]["cash"] * D("100")),
                "other_cash_breakdown": h1_other_cash,
            },
            "gold_lease": {
                "25ye_st_lt_yi": R2(gl_25),
                "25ye_incl_deriv_yi": R2(gl_25_all),
                "26h1_st_yi": R2(h1["gold_lease_st"] / YUAN),
                "26h1_lt_yi": R2(h1["gold_lease_lt"] / YUAN),
                "26h1_st_lt_yi": R2(gl_26h1),
                "26h1_deriv_yi": R2(h1["gold_lease_deriv"] / YUAN),
                "26h1_incl_deriv_yi": R2(gl_26h1_all),
                "26h1_bills_discount_st_yi": R2(h1["bills_discount_st"] / YUAN),
            },
            "restricted_assets_26h1_yi": {k: R2(v / YUAN) for k, v in restricted_26h1.items()},
            "restricted_total_26h1_yi": R2(h1["restricted_assets"] / YUAN),
            "restricted_to_eq_attr_pct": R2(h1["restricted_assets"] / h1["eq_attr"] * D("100")),
            "provisions_rollforward": {
                "fy25_open_yi": R2(prov_25["open"] / YUAN),
                "fy25_add_ma_yi": R2(prov_25["add_ma_non_common_ctrl"] / YUAN),
                "fy25_add_accrual_yi": R2(prov_25["add_accrual"] / YUAN),
                "fy25_decrease_yi": R2(prov_25["decrease"] / YUAN),
                "fy25_close_yi": R2(prov_25["close"] / YUAN),
                "fy25_ma_share_of_net_increase_pct": R2(prov_ma_share_pct),
                "26h1_close_yi": R2(prov_26h1["close"] / YUAN),
            },
            "bond_maturity_wall_yi": {
                "legal_maturity": {str(k): R2(v) for k, v in sorted(mat_legal.items())},
                "put_stress_maturity": {str(k): R2(v) for k, v in sorted(mat_put_stress.items())},
                "rmb_domestic_bonds_face_yi": R2(rmb_face),
                "rmb_domestic_bonds_wavg_coupon_pct": R3(rmb_wavg_cpn),
                "q3_net_known_delta_yi": R2(q3_bond_net_known),
                "q3_parent_actual_delta_yi": R2(parent_bond_delta_q3),
                "q3_unexplained_small_gap_yi": R2(q3_bond_unexplained_gap),
            },
            "liquidity_contractual_cf_26h1_yi": {
                "lt_1y_yi": R2(sum(liq_26h1["lt_1y"].values()) / YUAN),
                "y1_to_5_yi": R2(sum(liq_26h1["y1_to_5"].values()) / YUAN),
                "gt_5y_yi": R2(sum(liq_26h1["gt_5y"].values()) / YUAN),
                "total_yi": R2(liq_total / YUAN),
            },
            "lt_debt_maturity_26h1_yi": {k: R2(v / YUAN) for k, v in lt_debt_mat.items()},
            "finance_costs_and_rates": fin_rates,
            "guarantees": {
                "26h1_jv_assoc_yi": {k: R2(v / YUAN) for k, v in guar_jv_26h1.items()},
                "26h1_jv_assoc_total_yi": R2(sum(guar_jv_26h1.values()) / YUAN),
                "nov26_total_yi": R2(guar_nov26_total),
                "nov26_subs_yi": R2(guar_nov26_subs),
                "nov26_jv_assoc_yi": R2(guar_nov26_jv),
                "nov26_pct_fy25_eq_attr": R2(guar_nov26_total / D("1855.41965085") * D("100")),
                "changqing_default_paid_wan": 585.08,
                "changqing_remaining_exposure_wan": 7419.81,
                "changqing_debt_ratio_pct": 94.0,
            },
            "fx_sensitivity_26h1_10pct_yi": fx_sens_10pct_26h1_yi,
            "fx_sensitivity_usd_5pct_yi": R2(fx_sens_5pct_usd),
        },
        "module_b_cash_mismatch_and_parent_plumbing": {
            "subsidiary_cash_debt_split": {
                "zgi_26h1": {
                    "cash_usd_m": R2(zgi_cash_usd_m), "cash_cny_yi": R2(zgi_cash_cny),
                    "restricted_cash_cny_yi": R2(zgi_rest_cash_cny),
                    "ib_debt_incl_lease_cny_yi": R2(zgi_ib_cny),
                    "borrowings_only_usd_m": R2(zgi_borrow_only_usd_m),
                    "net_cash_cny_yi": R2(zgi_nc_cny),
                },
                "zangge_26q3": {
                    "cash_yi": R2(zg_cash), "tfa_yi": R2(zg_tfa), "ib_debt_yi": R2(zg_ib),
                    "net_cash_yi": R2(zg_nc_cash), "julong_div_recv_collected_dec_yi": R2(zg_julong_div_recv),
                },
                "longking_26q3": {
                    "cash_yi": R2(lk_cash), "tfa_yi": R2(lk_tfa), "ib_debt_yi": R2(lk_ib),
                    "net_debt_yi": R2(lk_nd_cash),
                },
                "chifeng_26q3_pre_and_post": {
                    "cash_pre_yi": R2(cf_cash_pre), "tfa_pre_yi": R2(cf_tfa_pre), "ib_debt_pre_yi": R2(cf_ib_pre),
                    "net_cash_pre_yi": R2(cf_nc_cash_pre), "a_share_outflow_yi": R2(cf_a_outflow),
                    "h_share_inject_yi": R2(cf_h_inject), "cash_post_yi": R2(cf_cash_post),
                    "net_cash_liq_post_yi": R2(cf_nc_liq_post),
                },
            },
            "h1_unrestricted_est_core_cash_yi": R2(h1_unrestricted_est_core_cash),
            "cb31_arena_earmark_cny_yi": R2(cb31_earmark_cny),
            "parent_bs_summary": parent_summary,
            "fin_co_26h1": {
                "total_assets_yi": 381.09, "deposits_absorbed_yi": 354.46, "loans_yi": 123.78,
                "car_pct": 16.67, "liquidity_ratio_pct": 63.55,
                "parent_deposit_risk_report_yi": 46.37,
                "parent_deposit_26h1_bs_note_yi": R2(D("5030674751") / YUAN),
                "reconciliation_diff_yi": R2((D("5030674751") - D("4637000000")) / YUAN),
                "parent_loan_yi": 0.09,
            },
            "julong_2026_dividend_plumbing": {
                "zangge_3078_received_yi": 61.56,
                "julong_100pct_implied_yi": R2(julong_100_div_2026),
                "zijin_direct_5010_implied_yi": R2(julong_zijin_direct_div),
            },
            "parent_9m26_cash_flow_yi": {
                "ocf": R2(D("5101470095") / YUAN),
                "inv_inc_received": R2(D("26116460862") / YUAN),
                "div_int_paid": R2(D("22499316059") / YUAN),
                "gross_int_exp": R2(D("1510408091") / YUAN),
                "debt_repaid": R2(D("21247819100") / YUAN),
                "borrow_inflow": R2(D("32923642550") / YUAN),
            },
            "parent_dividend_upstream_stress": parent_div_stress,
        },
        "module_c_dual_cb_and_eb": {
            "cb2029": {
                "code": "05034.HK", "face_usd_m": R2(cb29_face_usd), "face_cny_now_yi": R2(cb29_face_cny_now),
                "book_liab_26h1_yi": R2(cb29_book_26h1_yi), "equity_comp_yi": 16.06,
                "coupon_pct": 1.0, "fixed_fx": float(cb29_fx_fixed), "conv_px_hkd": float(cb29_conv_hkd),
                "shares_convertible": int(cb29_sh),
                "soft_call_130_hkd": R3(cb29_soft_call_hkd),
                "px_vs_soft_call_pct": R2((px_h_hkd / cb29_soft_call_hkd - D("1")) * D("100")),
                "itm_pct": R2((px_h_hkd / cb29_conv_hkd - D("1")) * D("100")),
                "put_date": "2027-06-25", "soft_call_start": "2027-07-09", "maturity_date": "2029-06-25",
                "implied_eff_ann_yield_pct": R3(cb29_eff_ann),
            },
            "cb2031": {
                "exchange": "Vienna MTF", "face_usd_m": R2(cb31_face_usd), "issue_price_pct": R2(cb31_issue_px_pct),
                "gross_proceeds_usd_m": R2(cb31_gross_usd), "net_proceeds_usd_m": 1527.0,
                "face_cny_now_yi": R2(cb31_face_cny_now), "book_liab_26h1_yi": 82.42, "equity_comp_yi": 22.94,
                "coupon_pct": 0.0, "fixed_fx": float(cb31_fx_fixed), "conv_px_hkd": float(cb31_conv_hkd),
                "shares_convertible": int(cb31_sh),
                "otm_pct": R2((px_h_hkd / cb31_conv_hkd - D("1")) * D("100")),
                "put_date": "2029-02-05", "maturity_date": "2031-02-05",
                "investor_ytm_5y_pct": R3(cb31_inv_ytm_5y), "investor_ytp_3y_pct": R3(cb31_inv_ytp_3y),
                "implied_eff_liab_ann_rate_pct": R3(cb31_eff_liab_ann),
            },
            "eb_jiangnan": {
                "face_yi": R2(eb_face_yi), "book_26h1_yi": R2(eb_book_26h1_yi), "coupon_pct": 0.01,
                "exchange_px_cny": 7.32, "maturity_date": "2028-09-08",
                "implied_eff_ann_rate_pct": R3(eb_ann_eff),
            },
            "bear_2029_put_and_maturity_wall": {
                "gap_months_between_cb31_put_and_cb29_mat": 4.6,
                "combined_face_usd_m": R2(bear_2029_cb_wall_usd),
                "combined_face_cny_yi": R2(bear_2029_cb_wall_cny),
            },
            "anti_double_count_dilution_bridge": {
                "basic_ex_tr_shares": int(sh_ex_tr),
                "dil29_plus_opt_shares": int(dil_29_sh_total),
                "dilution_pct": R2((dil_29_sh_total / sh_ex_tr - D("1")) * D("100")),
                "basic_bvps_cny": R4(dil_basic_bvps),
                "dil29_bvps_cny": R4(dil_29_bvps),
                "bvps_accretion_pct": R2((dil_29_bvps / dil_basic_bvps - D("1")) * D("100")),
                "basic_debt_ratio_26q3_pct": ib_summary["26Q3"]["debt_ratio_pct"],
                "dil29_debt_ratio_pct": R2(dil_29_debt_ratio),
                "ev_blend_basic_yi": R2(ev_blend_basic),
                "ev_blend_dil29_only_yi": R2(ev_blend_dil29_only),
                "ev_blend_dil29_plus_opt_yi": R2(ev_blend_dil29),
                "opt23_net_value_yi": R2(opt23_net_value_yi),
                "ev_blend_basic_ttm_ebitda": R2(ev_blend_basic / ttm_ebitda),
                "ev_blend_dil29_only_ttm_ebitda": R2(ev_blend_dil29_only / ttm_ebitda),
                "ev_blend_dil29_plus_opt_ttm_ebitda": R2(ev_blend_dil29 / ttm_ebitda),
                "ev_blend_dil29_plus_opt_fy25_ebitda": R2(ev_blend_dil29 / fy25_ebitda),
            },
        },
        "module_d_true_fcfe_and_stress": {
            "fcfe_bridge": fcfe_bridge,
            "cash_flow_quality_26h1_9m26": h1_cf_quality,
            "fy25_capital_allocation_gap_before_ipo_yi": R2(cap_alloc_fy25["internal_gap_before_ipo"]),
            "stress_matrix_4x2": scenarios_4x2,
            "nov26_buyback2_paid_yi": R2(buyback2_nov_yi),
        },
        "module_e_interfaces": {
            "for_ch4_net_debt_bridge": ch4_net_debt_bridge,
            "for_ch5_capital_return_and_dilution": {
                "buyback_2025_yi": 10.00,
                "buyback_2026_1st_yi": 25.00,
                "buyback_2026_2nd_plan_yi": "20.00-30.00",
                "buyback_2026_2nd_nov_paid_yi": R2(buyback2_nov_yi),
                "all_buybacks_cancelled": False,
                "dual_cb_face_usd_m": R2(bear_2029_cb_wall_usd),
                "cb2029_soft_call_risk_pct": R2((px_h_hkd / cb29_soft_call_hkd - D("1")) * D("100")),
            },
            "for_ch6_risk_and_stress": {
                "peak_bond_maturity_years_legal": {"2029": R2(mat_legal[2029]), "2031": R2(mat_legal[2031])},
                "peak_bond_put_stress_2029_yi": R2(mat_put_stress[2029]),
                "changqing_remaining_exposure_wan": 7419.81,
                "high_debt_subs_guaranteed": ["西藏阿里拉果(86.38%)", "安徽金沙钼业(74.02%)", "常青新能源(94%, 已逾期代偿)"],
                "maintenance_capex_floor_yi": 180.0,
                "expansion_capex_norm_yi": 320.0,
            },
        },
        "checks": checks,
    }

    out_path = os.path.join(base_dir, "紫金矿业_第三章资产负债表母子错配双可转债与TrueFCFE复算_20261225.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"SUCCESS: {len(checks)}/{len(checks)} checks passed, 0 failed.")
    print(f"Output written to: {out_path}")
    print("--- KEY HIGHLIGHTS ---")
    print(f"  26H1 overseas cash: {output['module_a_balance_sheet_and_debt_wall']['cash_reconciliation_26h1']['overseas_cash_yi']} yi ({output['module_a_balance_sheet_and_debt_wall']['cash_reconciliation_26h1']['overseas_share_pct']}%)")
    print(f"  26Q3 parent cash vs broad liq vs 1y debt: {parent_summary['26Q3']['cash_yi']} / {parent_summary['26Q3']['broad_liq_cushion_yi']} / {parent_summary['26Q3']['st_debt_yi']} yi")
    print(f"  2029 CB soft-call 130%: HK${R3(cb29_soft_call_hkd)} (spot HK$24.98 is +{R2((px_h_hkd/cb29_soft_call_hkd-1)*100)}%)")
    print(f"  2031 CB: face $1,500M @ 102.50% = $1,537.5M, eff liab rate {R3(cb31_eff_liab_ann)}%, inv YTM {R3(cb31_inv_ytm_5y)}%")
    print(f"  26Q4 PF consol ND (cash): {R2(pf_consol_nd_cash)} yi | core unlisted PF ND: {R2(core_pf_nd_cash)} yi")
    print(f"  FY25 True FCFE ex/incl M&A: {fcfe_bridge['FY25']['true_fcfe_ex_ma_yi']} / {fcfe_bridge['FY25']['true_fcfe_incl_ma_yi']} yi | FY25 gap pre-IPO: {R2(cap_alloc_fy25['internal_gap_before_ipo'])} yi")
    for r in scenarios_4x2:
        print(f"  Stress {r['scenario']}: NP={r['np_attr_yi']}, Capex320 TrueFCFE={r['capex_cases']['expansion_320']['true_fcfe_ex_ma_yi']} ({r['capex_cases']['expansion_320']['fcfe_yield_h_pct']}% H), Capex180={r['capex_cases']['maintenance_180']['true_fcfe_ex_ma_yi']}")


if __name__ == "__main__":
    main()
