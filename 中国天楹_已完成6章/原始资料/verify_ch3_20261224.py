# -*- coding: utf-8 -*-
"""
中国天楹（000035.SZ）第三章《资产负债表排雷、转固悬崖与 True FCFE 审计》
纯标准库 28 位 Decimal 零残差复算与跨章一致性校验脚本
生成：中国天楹_第三章债务墙转固悬崖与TrueFCFE复算_20261224.json
"""
import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
D = lambda x: Decimal(str(x))
YI = D("100000000")
WAN = D("10000")

def q2(x): return str(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))
def q4(x): return str(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))
def f4(x): return float(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))
def f2(x): return float(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))

checks = []
def assert_eq(name, a, b, tol=D("0.0002")):
    diff = abs(D(a) - D(b))
    ok = diff <= tol
    checks.append({"name": name, "lhs": q4(D(a)), "rhs": q4(D(b)), "diff": q4(diff), "tol": str(tol), "pass": ok})
    if not ok:
        raise AssertionError(f"FAIL [{name}]: {a} vs {b} (diff={diff}, tol={tol})")

def assert_true(name, cond, detail=""):
    checks.append({"name": name, "detail": detail, "pass": bool(cond)})
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")

# ---------------------------------------------------------------------------
# 0. 读取跨章已有复算 JSON 做硬对齐
# ---------------------------------------------------------------------------
with open(os.path.join(BASE_DIR, "中国天楹_立项复算_20261224.json"), "r", encoding="utf-8") as f:
    ch0 = json.load(f)
with open(os.path.join(BASE_DIR, "中国天楹_第一章固废东南亚与葡保拆壳复算_20261224.json"), "r", encoding="utf-8") as f:
    ch1 = json.load(f)
with open(os.path.join(BASE_DIR, "中国天楹_第二章绿氢氨醇与重力储能复算_20261224.json"), "r", encoding="utf-8") as f:
    ch2 = json.load(f)

SHARES = D("2388032769")
PRICE = D("4.05")
MCAP_YI = SHARES * PRICE / YI
FX_USD = D("6.7081")
FX_EUR = D("7.1768")
FX_SGD = D("5.1557")
FX_HKD = D("0.85629")

assert_eq("cross_mcap_yi", MCAP_YI, D(ch0["market_anchor"]["mv_yi"]), D("0.001"))

# ---------------------------------------------------------------------------
# 1. 七期（21YE–26Q3）资产负债表核心科目与三档广义债务（单位：元，精确原件底数）
# ---------------------------------------------------------------------------
bs_raw = {
    "21YE": {
        "cash_book": D("3876376806.19"),
        "cash_free": D("3145909969.21"), # 21AR p.263
        "st_loan": D("1531969494.33"),
        "st_loan_disc": D("0"),
        "cur_lt_loan": D("405591849.06"),
        "cur_lt_pay": D("403815511.23"),
        "cur_lease": D("16895401.88"),
        "cur_noncur_total": D("826302762.17"),
        "st_bond": D("0"),
        "notes_pay": D("475475032.87"),
        "ap": D("2085019363.11"),
        "oth_pay": D("53591884.92"),
        "supp_fin": D("0"),
        "ev_loan": D("0"),
        "lt_loan": D("3796336338.73"),
        "lt_pay": D("1230552198.22"),
        "lease": D("34735488.58"),
        "total_assets": D("24499413837.02"),
        "total_liab": D("13347489343.74"),
        "equity_parent": D("10935078389.11"),
        "equity_mi": D("216846104.17"),
        "equity_total": D("11151924493.28"),
        "oth_cl": D("306789836.06"),
        "oth_ncl": D("2364630978.48"),
        "cip": D("420342244.22"),
        "intangible": D("10861397399.79"),
    },
    "22YE": {
        "cash_book": D("1957921407.96"),
        "cash_free": D("690097490.65"), # 22AR p.204
        "st_loan": D("2686120574.69"),
        "st_loan_disc": D("1408080000.00"), # 22AR p.189
        "cur_lt_loan": D("1104317626.31"),
        "cur_lt_pay": D("495741427.03"),
        "cur_lease": D("19325397.49"),
        "cur_noncur_total": D("1619384450.83"),
        "st_bond": D("0"),
        "notes_pay": D("56022688.91"),
        "ap": D("2932533156.45"),
        "oth_pay": D("366112253.80"),
        "supp_fin": D("89999999.91"), # 22AR p.191
        "ev_loan": D("174114999.99"), # 22AR p.191
        "lt_loan": D("3130310250.00"),
        "lt_pay": D("1093896222.71"),
        "lease": D("94887600.90"),
        "total_assets": D("26467772083.58"),
        "total_liab": D("16029679339.67"),
        "equity_parent": D("10291182012.64"),
        "equity_mi": D("146910731.27"),
        "equity_total": D("10438092743.91"),
        "oth_cl": D("391894941.49"),
        "oth_ncl": D("2962638996.23"),
        "cip": D("956983468.71"),
        "intangible": D("13366327892.73"),
    },
    "23YE": {
        "cash_book": D("1379393122.99"),
        "cash_free": D("330747858.53"), # 23AR p.244
        "st_loan": D("2442616648.91"),
        "st_loan_disc": D("1012250000.00"), # 23AR p.222
        "cur_lt_loan": D("892767268.02"),
        "cur_lt_pay": D("368228582.44"),
        "cur_lease": D("26512902.30"),
        "cur_noncur_total": D("1287508752.76"),
        "st_bond": D("102500000.00"), # 23天楹GK含应计利息250万，23AR p.228
        "notes_pay": D("92000000.00"),
        "ap": D("2778491723.27"),
        "oth_pay": D("474373966.80"),
        "supp_fin": D("123926147.20"), # 23AR p.225
        "ev_loan": D("177067500.00"), # 23AR p.225
        "lt_loan": D("4325258603.11"),
        "lt_pay": D("1978210480.19"),
        "lease": D("71963226.41"),
        "total_assets": D("28112154208.19"),
        "total_liab": D("17275595855.50"),
        "equity_parent": D("10650951399.10"),
        "equity_mi": D("185606953.59"),
        "equity_total": D("10836558352.69"),
        "oth_cl": D("568980877.04"), # 含1.025亿短期应付债券！
        "oth_ncl": D("2563691402.29"),
        "cip": D("1625706857.88"),
        "intangible": D("13939303046.85"),
    },
    "24YE": {
        "cash_book": D("1444231569.45"),
        "cash_free": D("265084207.97"), # 24AR p.273
        "st_loan": D("2828901194.77"),
        "st_loan_disc": D("951000000.00"), # 24AR p.249
        "cur_lt_loan": D("936256825.42"),
        "cur_lt_pay": D("560039573.39"),
        "cur_lease": D("24870556.79"),
        "cur_noncur_total": D("1521166955.60"),
        "st_bond": D("0"),
        "notes_pay": D("0"),
        "ap": D("2664973901.80"),
        "oth_pay": D("605735697.01"),
        "supp_fin": D("197403350.00"), # 24AR p.252, p.274
        "ev_loan": D("179710000.04"), # 24AR p.252
        "lt_loan": D("5075302214.47"),
        "lt_pay": D("2072554222.51"),
        "lease": D("107945905.02"),
        "total_assets": D("29320007895.30"),
        "total_liab": D("18387451175.73"),
        "equity_parent": D("10753821805.70"),
        "equity_mi": D("178734913.87"),
        "equity_total": D("10932556719.57"),
        "oth_cl": D("523346250.30"),
        "oth_ncl": D("1889060980.26"),
        "cip": D("2369313587.26"),
        "intangible": D("14881376934.95"),
    },
    "25YE_orig": {
        "cash_book": D("1822168787.01"),
        "cash_free": D("782255256.65"), # 25AR p.216
        "st_loan": D("3778634666.51"),
        "st_loan_disc": D("826000000.00"), # 25AR p.199
        "cur_lt_loan": D("752753527.04"),
        "cur_lt_pay": D("541977682.28"),
        "cur_lease": D("44465540.57"),
        "cur_noncur_total": D("1339196749.89"),
        "st_bond": D("0"),
        "notes_pay": D("11952800.00"),
        "ap": D("2489759927.73"),
        "oth_pay": D("457587913.28"),
        "supp_fin": D("115217100.00"), # 25AR p.200, p.217
        "ev_loan": D("175720000.00"), # 25AR p.200
        "lt_loan": D("6171365130.96"),
        "lt_pay": D("2355840713.97"),
        "lease": D("96099832.07"),
        "total_assets": D("32084341383.18"),
        "total_liab": D("20996249839.64"),
        "equity_parent": D("10892968839.23"),
        "equity_mi": D("195122704.31"),
        "equity_total": D("11088091543.54"),
        "oth_cl": D("654203317.54"),
        "oth_ncl": D("1982867430.32"),
        "cip": D("4068071345.03"),
        "intangible": D("15178584662.30"),
    },
    "26H1": {
        "cash_book": D("1203742261.22"),
        "cash_free": D("631853362.27"), # 26H1 p.166
        "st_loan": D("3275546637.19"),
        "st_loan_disc": D("0"), # 26H1 p.150未列贴现子项
        "cur_lt_loan": D("1534340744.42"),
        "cur_lt_pay": D("532443572.85"),
        "cur_lease": D("87847853.30"),
        "cur_noncur_total": D("2154632170.57"),
        "st_bond": D("0"),
        "notes_pay": D("7050000.00"),
        "ap": D("2630202856.27"),
        "oth_pay": D("736474081.20"),
        "supp_fin": D("276673864.66"), # 26H1 p.152, p.167
        "ev_loan": D("170272499.98"), # 26H1 p.152
        "lt_loan": D("5523318430.10"),
        "lt_pay": D("3609070494.32"),
        "lease": D("92169702.71"),
        "total_assets": D("32925743186.99"),
        "total_liab": D("21885025570.10"),
        "equity_parent": D("10828959345.85"),
        "equity_mi": D("211758271.04"), # 总权益-归母校验
        "equity_total": D("11040717616.89"),
        "oth_cl": D("685387770.65"),
        "oth_ncl": D("2054317546.14"),
        "cip": D("5990931955.29"),
        "intangible": D("14941069661.50"),
    },
    "26Q3": {
        "cash_book": D("1584726677.92"),
        "cash_free": D("980480655.00"), # 26Q3 p.10 现金及现金等价物期末余额
        "st_loan": D("2302673290.42"),
        "st_loan_disc": None,
        "cur_lt_loan": None,
        "cur_lt_pay": None,
        "cur_lease": None,
        "cur_noncur_total": D("1815864096.34"),
        "st_bond": D("0"),
        "notes_pay": D("2049000.00"),
        "ap": D("2780927527.90"),
        "oth_pay": D("689116088.78"),
        "supp_fin": None, # 季报未单列；变动说明明确“主要系供应链融资增加所致”
        "ev_loan": D("167702500.00"), # 2500万USD * 6.7081 估值日估算
        "lt_loan": D("8072081881.94"),
        "lt_pay": D("4255569927.70"),
        "lease": D("110474773.23"),
        "total_assets": D("34825613726.50"),
        "total_liab": D("23748569000.54"),
        "equity_parent": D("10870742306.53"),
        "equity_mi": D("206302419.43"),
        "equity_total": D("11077044725.96"),
        "oth_cl": D("566020345.31"),
        "oth_ncl": D("2018310610.31"),
        "cip": D("6987681920.80"),
        "intangible": D("14789377461.56"),
    },
}

debt_summary = {}
for p, r in bs_raw.items():
    assert_eq(f"bs_eq_{p}", r["total_assets"], r["total_liab"] + r["equity_total"], D("0.01"))
    assert_eq(f"bs_equity_split_{p}", r["equity_total"], r["equity_parent"] + r["equity_mi"], D("0.01"))
    if r["cur_lt_loan"] is not None:
        assert_eq(f"cur_noncur_split_{p}", r["cur_noncur_total"], r["cur_lt_loan"] + r["cur_lt_pay"] + r["cur_lease"], D("0.01"))

    # 三档广义债务（严格排除葡萄牙保险准备金！）
    tier1_bank_lease_bond = r["st_loan"] + r["cur_noncur_total"] + r["st_bond"] + r["lt_loan"] + r["lt_pay"] + r["lease"]
    supp_fin_val = r["supp_fin"] if r["supp_fin"] is not None else D("276673864.66") # 26Q3保底引用26H1
    tier2_plus_supp_ev_notes = tier1_bank_lease_bond + supp_fin_val + r["ev_loan"] + r["notes_pay"]
    tier3_upper_all_othpay = tier1_bank_lease_bond + r["oth_pay"] + r["notes_pay"]

    st_debt = r["st_loan"] + r["cur_noncur_total"] + r["st_bond"]
    cash_restricted = r["cash_book"] - r["cash_free"]
    net_debt_free = tier1_bank_lease_bond - r["cash_free"]
    net_debt_book = tier1_bank_lease_bond - r["cash_book"]

    debt_summary[p] = {
        "cash_book_yi": f4(r["cash_book"] / YI),
        "cash_free_yi": f4(r["cash_free"] / YI),
        "cash_restricted_yi": f4(cash_restricted / YI),
        "cash_restricted_pct": f2(cash_restricted / r["cash_book"] * 100),
        "st_loan_yi": f4(r["st_loan"] / YI),
        "cur_noncur_yi": f4(r["cur_noncur_total"] / YI),
        "st_bond_yi": f4(r["st_bond"] / YI),
        "lt_loan_yi": f4(r["lt_loan"] / YI),
        "lt_pay_yi": f4(r["lt_pay"] / YI),
        "lease_yi": f4(r["lease"] / YI),
        "lt_pay_gross_yi": f4((r["lt_pay"] + r["cur_lt_pay"]) / YI) if r["cur_lt_pay"] is not None else None,
        "st_debt_yi": f4(st_debt / YI),
        "tier1_full_debt_yi": f4(tier1_bank_lease_bond / YI),
        "supp_fin_yi": f4(r["supp_fin"] / YI) if r["supp_fin"] is not None else "≥2.7667(26H1)",
        "ev_loan_yi": f4(r["ev_loan"] / YI),
        "tier2_quasi_debt_yi": f4(tier2_plus_supp_ev_notes / YI),
        "tier3_upper_bound_yi": f4(tier3_upper_all_othpay / YI),
        "net_debt_free_yi": f4(net_debt_free / YI),
        "net_debt_book_yi": f4(net_debt_book / YI),
        "cash_to_st_free": f2(r["cash_free"] / st_debt),
        "cash_to_st_book": f2(r["cash_book"] / st_debt),
        "liab_ratio_pct": f2(r["total_liab"] / r["total_assets"] * 100),
        "cip_to_equity_parent_pct": f2(r["cip"] / r["equity_parent"] * 100),
        "full_debt_to_equity_parent_pct": f2(tier1_bank_lease_bond / r["equity_parent"] * 100),
        "equity_parent_yi": f4(r["equity_parent"] / YI),
    }

# 跨章硬对齐（Ch0 debt_tiers，注意 23YE 含短期应付债券 1.025亿）
for k in ["24YE", "25YE_orig", "26H1", "26Q3"]:
    assert_eq(f"cross_ch0_debt_{k}", D(debt_summary[k]["tier1_full_debt_yi"]), D(ch0["debt_tiers"][k]["debt_full_yi"]), D("0.001"))
    assert_eq(f"cross_ch0_netfree_{k}", D(debt_summary[k]["net_debt_free_yi"]), D(ch0["debt_tiers"][k]["net_debt_free_yi"]), D("0.001"))
    assert_eq(f"cross_ch0_liab_{k}", D(debt_summary[k]["liab_ratio_pct"]), D(ch0["debt_tiers"][k]["liab_ratio_pct"]), D("0.02"))

debt_growth_24_to_26q3_pct = (D(debt_summary["26Q3"]["tier1_full_debt_yi"]) / D(debt_summary["24YE"]["tier1_full_debt_yi"]) - 1) * 100
debt_growth_21_to_26q3_pct = (D(debt_summary["26Q3"]["tier1_full_debt_yi"]) / D(debt_summary["21YE"]["tier1_full_debt_yi"]) - 1) * 100
lt_pay_growth_25_to_26q3_pct = (bs_raw["26Q3"]["lt_pay"] / bs_raw["25YE_orig"]["lt_pay"] - 1) * 100
lt_pay_growth_21_to_26q3_pct = (bs_raw["26Q3"]["lt_pay"] / bs_raw["21YE"]["lt_pay"] - 1) * 100
assert_eq("lt_pay_growth_25_to_26q3", lt_pay_growth_25_to_26q3_pct, D("80.64"), D("0.02"))
assert_eq("debt_growth_24_to_26q3", debt_growth_24_to_26q3_pct, D("42.66"), D("0.02"))

# ---------------------------------------------------------------------------
# 2. 实控人“期末归零式”表外过桥资金拆借全周期追踪（上限 5 亿）
# ---------------------------------------------------------------------------
rp_loans = {
    "FY21": {"borrowed_wan": D("29600"), "repaid_wan": D("29600"), "end_bal_wan": D("0"), "cap_wan": D("50000"), "src": "21AR p.287"},
    "FY22": {"borrowed_wan": D("36850"), "repaid_wan": D("36850"), "end_bal_wan": D("0"), "cap_wan": D("50000"), "src": "22AR p.226"},
    "FY23": {"borrowed_wan": D("22000"), "repaid_wan": D("22000"), "end_bal_wan": D("0"), "cap_wan": D("50000"), "src": "23AR p.273"},
    "FY24": {"borrowed_wan": None, "repaid_wan": None, "end_bal_wan": D("3957.22"), "cap_wan": D("50000"), "src": "24AR p.310-311 (未披露累计流量，余额3957.22万)"},
    "FY25": {"borrowed_wan": D("147380"), "repaid_wan": D("151337"), "end_bal_wan": D("0"), "cap_wan": D("50000"), "src": "25AR p.246"},
    "26H1": {"borrowed_wan": D("74400"), "repaid_wan": D("74400"), "end_bal_wan": D("0"), "cap_wan": D("50000"), "src": "26H1 p.197"},
}
# 校验 FY24期末 3957.22 + FY25借入 147380 - FY25归还 151337 = FY25期末 0.00!
assert_eq("rp_fy25_roll", rp_loans["FY24"]["end_bal_wan"] + rp_loans["FY25"]["borrowed_wan"] - rp_loans["FY25"]["repaid_wan"], D("0.00"), D("0.5"))
assert_eq("rp_26h1_roll", rp_loans["FY25"]["end_bal_wan"] + rp_loans["26H1"]["borrowed_wan"] - rp_loans["26H1"]["repaid_wan"], D("0.00"), D("0.01"))

rp_turnover_fy25 = rp_loans["FY25"]["borrowed_wan"] / rp_loans["FY25"]["cap_wan"]
rp_turnover_26h1_ann = (rp_loans["26H1"]["borrowed_wan"] * 2) / rp_loans["26H1"]["cap_wan"]
rp_loans_out = {
    k: {
        "borrowed_yi": f4(v["borrowed_wan"] / WAN) if v["borrowed_wan"] is not None else None,
        "repaid_yi": f4(v["repaid_wan"] / WAN) if v["repaid_wan"] is not None else None,
        "end_bal_wan": f2(v["end_bal_wan"]),
        "turnover_x": f2(v["borrowed_wan"] / v["cap_wan"]) if v["borrowed_wan"] is not None else None,
        "src": v["src"],
    } for k, v in rp_loans.items()
}

# ---------------------------------------------------------------------------
# 3. 25YE / 24YE 未折现合同到期墙、固定/浮动利率结构与 23天楹GK 蓝色债
# ---------------------------------------------------------------------------
maturity_25ye = {
    "st_loan": {"within_1y": D("3842094894.52"), "y1_5": D("0"), "gt_5y": D("0"), "total": D("3842094894.52"), "book": D("3778634666.51")},
    "notes_pay": {"within_1y": D("11952800.00"), "y1_5": D("0"), "gt_5y": D("0"), "total": D("11952800.00"), "book": D("11952800.00")},
    "ap": {"within_1y": D("2489759927.73"), "y1_5": D("0"), "gt_5y": D("0"), "total": D("2489759927.73"), "book": D("2489759927.73")},
    "lease_all": {"within_1y": D("82192411.58"), "y1_5": D("112265118.60"), "gt_5y": D("13466548.92"), "total": D("207924079.10"), "book": D("140565372.64")},
    "oth_pay": {"within_1y": D("457587913.28"), "y1_5": D("0"), "gt_5y": D("0"), "total": D("457587913.28"), "book": D("457587913.28")},
    "lt_loan_all": {"within_1y": D("768874192.99"), "y1_5": D("5227349025.59"), "gt_5y": D("2352279035.31"), "total": D("8348502253.89"), "book": D("6924118658.00")},
    "lt_pay_all": {"within_1y": D("728272388.64"), "y1_5": D("2308376320.35"), "gt_5y": D("502759726.26"), "total": D("3539408435.25"), "book": D("2897818396.25")},
}
for k, v in maturity_25ye.items():
    assert_eq(f"mat25_row_{k}", v["within_1y"] + v["y1_5"] + v["gt_5y"], v["total"], D("0.01"))

mat25_1y = sum(v["within_1y"] for v in maturity_25ye.values())
mat25_1_5y = sum(v["y1_5"] for v in maturity_25ye.values())
mat25_gt5y = sum(v["gt_5y"] for v in maturity_25ye.values())
mat25_tot = sum(v["total"] for v in maturity_25ye.values())
mat25_book = sum(v["book"] for v in maturity_25ye.values())
assert_eq("mat25_1y_tot", mat25_1y, D("8380734528.74"), D("0.01"))
assert_eq("mat25_1_5y_tot", mat25_1_5y, D("7647990464.54"), D("0.01"))
assert_eq("mat25_gt5y_tot", mat25_gt5y, D("2868505310.49"), D("0.01"))
assert_eq("mat25_tot", mat25_tot, D("18897230303.77"), D("0.01"))
assert_eq("mat25_book", mat25_book, D("16700437734.41"), D("0.01"))

# 纯有息债未折现合计（不含AP/应付票据/其他应付款）
fin_debt_keys = ["st_loan", "lease_all", "lt_loan_all", "lt_pay_all"]
fd25_1y = sum(maturity_25ye[k]["within_1y"] for k in fin_debt_keys)
fd25_1_5y = sum(maturity_25ye[k]["y1_5"] for k in fin_debt_keys)
fd25_gt5y = sum(maturity_25ye[k]["gt_5y"] for k in fin_debt_keys)
fd25_tot = sum(maturity_25ye[k]["total"] for k in fin_debt_keys)
fd25_book = sum(maturity_25ye[k]["book"] for k in fin_debt_keys)
assert_eq("fd25_book_vs_tier1", fd25_book / YI, D(debt_summary["25YE_orig"]["tier1_full_debt_yi"]), D("0.001"))

# 25YE 固定 vs 浮动利率结构（25AR p.234）
ir25 = {
    "fixed": {
        "st_loan": D("3358292555.40"),
        "lt_loan_all": D("937834003.61"),
        "lease_all": D("140565372.64"),
        "lt_pay_all": D("2897818396.25"),
    },
    "floating": {
        "st_loan": D("420342111.11"),
        "lt_loan_all": D("5986284654.39"),
    }
}
fixed_tot = sum(ir25["fixed"].values())
float_tot = sum(ir25["floating"].values())
assert_eq("ir25_sum_vs_tier1", fixed_tot + float_tot, fd25_book, D("0.01"))
# +100bps 敏感性验算（考虑25%税盾 vs 附注1029.98M浮动现金）
float_cash_25ye = D("1029975855.19")
net_float_25ye = float_tot - float_cash_25ye
assert_eq("ir25_sens_100bps", net_float_25ye * D("0.01") * D("0.75"), D("40324881.83"), D("0.02"))

# 24YE 未折现到期墙（25AR p.234）
mat24_1y = D("8002641006.93")
mat24_1_5y = D("5681201529.98")
mat24_gt5y = D("2894182709.05")
mat24_tot = D("16578025245.96")
assert_eq("mat24_sum", mat24_1y + mat24_1_5y + mat24_gt5y, mat24_tot, D("0.01"))

# 23天楹GK 蓝色债
blue_bond = {
    "name": "23天楹GK (133596)",
    "face_yi": "1.0000",
    "coupon_pct": "6.00",
    "issue_date": "2023-07-31",
    "maturity_date": "2024-07-31",
    "term_years": 1,
    "fee_wan": "40.00",
    "net_proceeds_wan": "9960.00",
    "all_in_cost_pct": f2((D("600") + D("40")) / D("9960") * 100),
    "credit_enhancement": "南通众和融资担保集团全额不可撤销连带担保 + 全国首单蓝色科技创新公司债券信用保护合约(CDS)",
    "use_of_proceeds": "如东100MWh重力储能项目",
    "repaid_in_2024_yi": "1.0600",
}

# ---------------------------------------------------------------------------
# 4. 财务费用、总利息支出、利息资本化率与隐含平均融资成本（FY22–26H1）
# ---------------------------------------------------------------------------
fin_exp_raw = {
    "FY22": {"loan_int": D("359460313.26"), "cap_int": D("112228814.43"), "lease_int": D("3768820.74"), "int_inc": D("29784434.42"), "fx": D("-76977321.42"), "other": D("8093234.66"), "net_reported": D("152331798.39"), "avg_debt": (bs_raw["21YE"]["st_loan"]+bs_raw["21YE"]["cur_noncur_total"]+bs_raw["21YE"]["lt_loan"]+bs_raw["21YE"]["lt_pay"]+bs_raw["21YE"]["lease"] + bs_raw["22YE"]["st_loan"]+bs_raw["22YE"]["cur_noncur_total"]+bs_raw["22YE"]["lt_loan"]+bs_raw["22YE"]["lt_pay"]+bs_raw["22YE"]["lease"])/2},
    "FY23": {"loan_int": D("432451102.95"), "cap_int": D("75926985.68"), "lease_int": D("3195216.44"), "int_inc": D("34514912.02"), "fx": D("27338139.20"), "other": D("6322586.32"), "net_reported": D("358865147.21"), "avg_debt": (D("8624599099.13") + D("10260039836.71"))/2}, # 近似，下方改用exact tier1
    "FY24": {"loan_int": D("573484391.78"), "cap_int": D("87374657.52"), "lease_int": D("5635618.46"), "int_inc": D("30788860.21"), "fx": D("4714064.10"), "other": D("13534867.30"), "net_reported": D("479205423.91")},
    "FY25": {"loan_int": D("582275002.39"), "cap_int": D("124455765.20"), "lease_int": D("7347899.21"), "int_inc": D("36536010.28"), "fx": D("75544941.19"), "other": D("21731852.75"), "net_reported": D("525907920.06")},
    "26H1": {"loan_int": D("325784951.00"), "cap_int": D("76970526.30"), "lease_int": D("3632790.03"), "int_inc": D("29062385.19"), "fx": D("-1925929.31"), "other": D("16590519.60"), "net_reported": D("238049419.83")},
}
# Exact tier1 averages
t1 = {k: D(debt_summary[k]["tier1_full_debt_yi"]) * YI for k in bs_raw}
fin_exp_raw["FY22"]["avg_debt"] = (t1["21YE"] + t1["22YE"]) / 2
fin_exp_raw["FY23"]["avg_debt"] = (t1["22YE"] + t1["23YE"]) / 2
fin_exp_raw["FY24"]["avg_debt"] = (t1["23YE"] + t1["24YE"]) / 2
fin_exp_raw["FY25"]["avg_debt"] = (t1["24YE"] + t1["25YE_orig"]) / 2
fin_exp_raw["26H1"]["avg_debt"] = (t1["25YE_orig"] + t1["26H1"]) / 2

fin_exp_out = {}
for p, r in fin_exp_raw.items():
    calc_net = r["loan_int"] - r["cap_int"] + r["lease_int"] - r["int_inc"] + r["fx"] + r["other"]
    assert_eq(f"fin_exp_sum_{p}", calc_net, r["net_reported"], D("0.02"))
    gross_int = r["loan_int"] + r["lease_int"]
    exp_int = gross_int - r["cap_int"]
    ann_mult = D("2") if p == "26H1" else D("1")
    implied_rate = (gross_int * ann_mult) / r["avg_debt"] * 100
    cap_ratio = r["cap_int"] / gross_int * 100
    fin_exp_out[p] = {
        "gross_int_yi": f4(gross_int / YI),
        "exp_int_yi": f4(exp_int / YI),
        "cap_int_yi": f4(r["cap_int"] / YI),
        "cap_ratio_pct": f2(cap_ratio),
        "fx_loss_yi": f4(r["fx"] / YI),
        "other_fee_yi": f4(r["other"] / YI),
        "net_fin_exp_yi": f4(r["net_reported"] / YI),
        "avg_debt_yi": f4(r["avg_debt"] / YI),
        "implied_gross_cost_pct": f2(implied_rate),
    }

# 与 Ch0 对齐
assert_eq("cross_ch0_gross_int_fy25", D(fin_exp_out["FY25"]["gross_int_yi"]), D(ch0["cash_flow_and_ebitda_yi"]["gross_int_fy25"]), D("0.001"))
assert_eq("cross_ch0_cap_int_26h1", D(fin_exp_out["26H1"]["cap_int_yi"]), D(ch0["cash_flow_and_ebitda_yi"]["cap_int_26h1"]), D("0.001"))

# ---------------------------------------------------------------------------
# 5. FY22–9M26 现金流量表主表、间接法营运资金吞噬与三层 True FCFE
# ---------------------------------------------------------------------------
cf_data = {
    "FY22": {
        "ocf": D("593887362.47"),
        "capex": D("3823402208.95"),
        "div_int_paid": D("390340039.19"),
        "ord_div_paid": D("0"), # 2021年度不分配（2022回购7.55亿走其他筹资）
        "mi_div_paid": D("5881200.00"), # 22AR p.115
        "lease_paid": D("183717154.07"), # 22AR p.202
        "borrow_in": D("3924211355.55"),
        "debt_repay": D("2557108010.66"),
        "bill_disc_in": D("1408080000.00"),
        "bill_repay_out": D("1486901452.16"),
        "ebt": D("250469054.81"),
        "exp_int": D("251000319.57"),
        "da": D("205120334.47") + D("26444933.85") + D("349622649.13") + D("10536702.29"), # 591.72M
        "wc_inv": D("-130662596.03"),
        "wc_rec": D("-852206311.74"),
        "wc_pay": D("222630328.75"),
        "mudanjiang_in": D("0"),
    },
    "FY23": {
        "ocf": D("480813852.54"),
        "capex": D("2410284152.99"),
        "div_int_paid": D("373219801.97"),
        "ord_div_paid": D("0"), # 2022年度不分配（23AR p.243 仅少数股东股利19.20M）
        "mi_div_paid": D("19195684.70"), # 23AR p.124
        "lease_paid": D("68323016.01"), # 23AR p.242
        "borrow_in": D("6613680704.69"),
        "debt_repay": D("4621155222.76"),
        "bill_disc_in": D("1012250000.00"),
        "bill_repay_out": D("1408080000.00"),
        "ebt": D("420336945.74"), # 427209174.72 + 2573243.85 - 9445472.83
        "exp_int": D("359719333.71"),
        "da": D("184815060.39") + D("78913374.72") + D("540570193.23") + D("2211710.52"), # 806.51M
        "wc_inv": D("108104149.86"),
        "wc_rec": D("-353790976.60"),
        "wc_pay": D("-848426436.84"),
        "mudanjiang_in": D("0"),
    },
    "FY24": {
        "ocf": D("655318988.92"),
        "capex": D("1968686569.69"),
        "div_int_paid": D("542485081.89"),
        "ord_div_paid": D("50148685.18"), # 23年度派0.21元/10股，TY2026-14确认50.15M；注24AR p.271总付股利60.57M = 50.15 + 10.42!
        "mi_div_paid": D("10422965.87"), # 24AR p.130
        "lease_paid": D("42136037.68"), # 24AR p.271
        "borrow_in": D("7650746810.70"),
        "debt_repay": D("6245324105.42"),
        "bill_disc_in": D("951000000.00"),
        "bill_repay_out": D("1012250000.00"),
        "ebt": D("460272252.08"),
        "exp_int": D("491745352.72"),
        "da": D("171987280.10") + D("33441712.11") + D("577147313.33") + D("10471265.00"), # 793.05M
        "wc_inv": D("35975556.24"),
        "wc_rec": D("-493194816.41"),
        "wc_pay": D("-499823186.88"),
        "mudanjiang_in": D("0"),
    },
    "FY25": {
        "ocf": D("653089056.43"),
        "capex": D("1570291924.55"),
        "div_int_paid": D("653996236.31"),
        "ord_div_paid": D("84058749.07"), # 24年度派0.352元/10股；与少数18.56M合计=102.62M精确吻合25AR p.214!
        "mi_div_paid": D("18558961.30"), # 25AR p.109
        "lease_paid": D("89547059.83"), # 25AR p.214
        "borrow_in": D("9904885289.00"),
        "debt_repay": D("8105326845.94"),
        "bill_disc_in": D("1170000000.00"),
        "bill_repay_out": D("1501000000.00"),
        "ebt": D("406464107.77"),
        "exp_int": D("465167136.40"),
        "da": D("178569490.95") + D("44646888.10") + D("653851274.63") + D("9091694.86"), # 886.16M
        "wc_inv": D("-89197892.36"),
        "wc_rec": D("-318272211.32"),
        "wc_pay": D("-564765462.46"),
        "mudanjiang_in": D("516000000.00"), # 收到其他与投资活动有关的现金（非OCF！）
    },
    "26H1": {
        "ocf": D("455594085.68"),
        "capex": D("1093772526.54"),
        "div_int_paid": D("287738780.23"),
        "ord_div_paid": D("0"), # 25年度派息85.97M在2026年8月实施（26H1仍挂在应付股利！）
        "mi_div_paid": D("0"),
        "lease_paid": D("2171849.96"), # 26H1 p.164
        "borrow_in": D("3396679514.87"),
        "debt_repay": D("2427971360.77"),
        "bill_disc_in": D("88555565.24"),
        "bill_repay_out": D("323919770.83"),
        "ebt": D("299153553.82"),
        "exp_int": D("252447214.73"),
        "da": D("101344324.82") + D("30689843.94") + D("318169520.55") + D("5567167.35"), # 455.77M
        "wc_inv": D("-73172247.90"),
        "wc_rec": D("-205245148.28"),
        "wc_pay": D("-221526600.72"),
        "mudanjiang_in": D("0"),
    },
    "9M26": {
        "ocf": D("504959757.35"),
        "capex": D("1705915063.37"),
        "div_int_paid": D("535316866.65"),
        "ord_div_paid": D("85969179.68"), # 2026-08-14权益分派实施
        "mi_div_paid": D("0"), # 26Q3 p.10 少数股东股利空白
        "lease_paid": None, # 季报未单列
        "borrow_in": D("7766307570.09"),
        "debt_repay": D("5562481080.43"),
        "ebt": D("409007666.57"),
        "exp_int": D("356192964.69"),
        "da": None,
        "wc_inv": None, "wc_rec": None, "wc_pay": None,
        "mudanjiang_in": D("0"), # 注：26Q3出售其他资产收回65.47M含牡丹江尾款及处置
    },
}

# 校验 FY24 / FY25 应付股利现金支付勾稽（24AR p.271, 25AR p.214）
assert_eq("div_paid_fy24_check", cf_data["FY24"]["ord_div_paid"] + cf_data["FY24"]["mi_div_paid"], D("60571651.05"), D("0.01"))
assert_eq("div_paid_fy25_check", cf_data["FY25"]["ord_div_paid"] + cf_data["FY25"]["mi_div_paid"], D("102617710.37"), D("0.01"))

cf_out = {}
cum_simple_fcf = D("0")
for p in ["FY22", "FY23", "FY24", "FY25", "26H1", "9M26"]:
    r = cf_data[p]
    simple_fcf = r["ocf"] - r["capex"]
    int_paid = r["div_int_paid"] - r["ord_div_paid"] - r["mi_div_paid"]
    lp = r["lease_paid"] if r["lease_paid"] is not None else D("0")
    true_fcfe = simple_fcf - int_paid - r["mi_div_paid"] - lp
    if p != "26H1":
        cum_simple_fcf += simple_fcf

    ebitda = (r["ebt"] + r["exp_int"] + r["da"]) if r["da"] is not None else None
    ocf_to_ebitda = (r["ocf"] / ebitda * 100) if ebitda is not None else None
    wc_drag = (r["wc_inv"] + r["wc_rec"] + r["wc_pay"]) if r["wc_inv"] is not None else None
    ebit = r["ebt"] + r["exp_int"]
    icr_ebit = ebit / r["exp_int"]

    cf_out[p] = {
        "ocf_yi": f4(r["ocf"] / YI),
        "capex_yi": f4(r["capex"] / YI),
        "simple_fcf_yi": f4(simple_fcf / YI),
        "implied_cash_int_paid_yi": f4(int_paid / YI),
        "ord_div_paid_yi": f4(r["ord_div_paid"] / YI),
        "mi_div_paid_yi": f4(r["mi_div_paid"] / YI),
        "lease_paid_yi": f4(r["lease_paid"] / YI) if r["lease_paid"] is not None else None,
        "true_fcfe_yi": f4(true_fcfe / YI) if r["lease_paid"] is not None else None,
        "true_fcfe_ex_lease_if_q3_yi": f4(true_fcfe / YI) if r["lease_paid"] is None else None,
        "borrow_in_yi": f4(r["borrow_in"] / YI),
        "debt_repay_yi": f4(r["debt_repay"] / YI),
        "net_borrow_yi": f4((r["borrow_in"] - r["debt_repay"]) / YI),
        "da_yi": f4(r["da"] / YI) if r["da"] is not None else None,
        "ebitda_yi": f4(ebitda / YI) if ebitda is not None else None,
        "ocf_to_ebitda_pct": f2(ocf_to_ebitda) if ocf_to_ebitda is not None else None,
        "wc_inv_yi": f4(r["wc_inv"] / YI) if r["wc_inv"] is not None else None,
        "wc_rec_yi": f4(r["wc_rec"] / YI) if r["wc_rec"] is not None else None,
        "wc_pay_yi": f4(r["wc_pay"] / YI) if r["wc_pay"] is not None else None,
        "wc_total_drag_yi": f4(wc_drag / YI) if wc_drag is not None else None,
        "icr_ebit_x": f2(icr_ebit),
    }

# 与 Ch0 硬校验
assert_eq("cross_ch0_fy25_true_fcfe", D(cf_out["FY25"]["true_fcfe_yi"]), D(ch0["cash_flow_and_ebitda_yi"]["fy25_true_fcfe_approx"]), D("0.002"))
assert_eq("cross_ch0_fy25_ebitda", D(cf_out["FY25"]["ebitda_yi"]), D(ch0["cash_flow_and_ebitda_yi"]["ebitda_fy25"]), D("0.002"))
assert_eq("cross_ch0_cum_simple_fcf", cum_simple_fcf / YI, D("-85.8621"), D("0.05"))

# 存量环保稳态“维持性 True FCFE”估算（剔除扩张性绿氢/重力/新加坡Capex，仅保留存量维护Capex 2.5 / 3.5 / 4.5 亿）
fy25_ocf = cf_data["FY25"]["ocf"] / YI
fy25_int_paid = D(cf_out["FY25"]["implied_cash_int_paid_yi"])
fy25_mi_div = D(cf_out["FY25"]["mi_div_paid_yi"])
fy25_lease_paid = D(cf_out["FY25"]["lease_paid_yi"])
# 若以 25YE 净现金息口径（不计新增债）vs 当前实付债息口径
maint_fcfe = {}
for mcapex in [D("2.50"), D("3.50"), D("4.50")]:
    # 含当前全集团现金利息（含为在建工程借入的债！）
    fcfe_all_debt = fy25_ocf - mcapex - fy25_int_paid - fy25_mi_div - fy25_lease_paid
    # 假设剔除 25YE 在建工程 40.68亿对应 70% 债 × 4.5% = 1.28亿 利息（贴近存量独立稳态）
    int_new_est = D("40.6807") * D("0.70") * D("0.045")
    fcfe_standalone_est = fcfe_all_debt + int_new_est
    maint_fcfe[f"maint_capex_{mcapex}yi"] = {
        "fcfe_burdened_all_debt_yi": f4(fcfe_all_debt),
        "fcfe_standalone_env_est_yi": f4(fcfe_standalone_est),
        "implied_yield_on_mcap_standalone_pct": f2(fcfe_standalone_est / MCAP_YI * 100),
    }

# ---------------------------------------------------------------------------
# 6. 26H1 受限资产天花板（分项受限率，对照 26H1 p.54-55 & p.149）
# ---------------------------------------------------------------------------
restricted_26h1 = [
    ("货币资金", D("571888898.95"), D("571888898.95"), D("1203742261.22"), "保证金、冻结款"),
    ("应收账款", D("1008966559.57"), D("949772939.24"), D("2061610719.74"), "银行借款质押、融资租赁"),
    ("合同资产", D("254129240.86"), D("241422778.82"), D("524691687.39"), "银行借款质押"),
    ("固定资产", D("1490165436.14"), D("966083553.46"), D("1901026073.75"), "银行借款抵押"),
    ("无形资产", D("6234016687.75"), D("4687940744.79"), D("14941069661.50"), "银行借款质押、融资租赁"),
    ("投资性房地产", D("196570590.60"), D("196570590.60"), D("196570590.60"), "银行借款抵押"),
    ("在建工程", D("1153376797.09"), D("1153376797.09"), D("5990931955.29"), "银行借款抵押、融资租赁"),
]
res_gross_sum = sum(x[1] for x in restricted_26h1)
res_net_sum = sum(x[2] for x in restricted_26h1)
assert_eq("res_26h1_gross", res_gross_sum, D("10909114210.96"), D("0.01"))
assert_eq("res_26h1_net", res_net_sum, D("8767056302.95"), D("0.01"))
res_out = []
for name, gross, net, bs_net, reason in restricted_26h1:
    res_out.append({
        "item": name,
        "gross_yi": f4(gross / YI),
        "net_yi": f4(net / YI),
        "bs_net_yi": f4(bs_net / YI),
        "restricted_pct_of_bs": f2(net / bs_net * 100),
        "reason": reason,
    })

res_history = {
    "21YE_yi": "41.0020",
    "22YE_yi": "44.5629",
    "23YE_yi": "84.7429",
    "24YE_yi": "76.7756",
    "25YE_yi": "88.9737",
    "26H1_yi": f4(res_net_sum / YI),
    "res_26h1_pct_of_eq_parent": f2(res_net_sum / bs_raw["26H1"]["equity_parent"] * 100),
    "res_26h1_pct_of_total_assets": f2(res_net_sum / bs_raw["26H1"]["total_assets"] * 100),
    # 剔除B&I环封资产25.4943亿后的实业资产口径受限率
    "res_26h1_pct_of_ind_assets": f2(res_net_sum / (bs_raw["26H1"]["total_assets"] - D(ch1["bni_una_seguros"]["balance_sheet_ring_fence"]["26H1_cas25"]["total_inv_assets_yi"]) * YI) * 100),
}

# ---------------------------------------------------------------------------
# 7. 2026年全部 16 份《关于为子公司提供担保的公告》全量台账
# ---------------------------------------------------------------------------
guarantees_2026 = [
    ("TY2026-04", "2026-03-13", "辽源天楹制氢", "宏泰新航金租", "直租", "绿氢", D("2.0000"), D("128.46")),
    ("TY2026-04", "2026-03-13", "安达天禾", "光大银行大庆分行", "银行授信", "绿氢", D("0.5000"), D("128.46")),
    ("TY2026-08", "2026-04-18", "太和天楹", "环球租赁", "售后回租", "环保", D("2.0000"), D("129.18")),
    ("TY2026-24", "2026-05-23", "深圳天楹", "华润银行深圳分行", "银行授信", "环保", D("1.0000"), D("131.54")),
    ("TY2026-25", "2026-05-29", "龙山集能风电", "浦银金租", "直租", "绿氢", D("3.7450"), D("132.54")),
    ("TY2026-25", "2026-05-29", "西安得能风电", "鈊渝金租", "直租", "绿氢", D("2.0000"), D("132.54")),
    ("TY2026-26", "2026-06-02", "吉林天楹", "吉林银行辽源分行", "银行展期", "绿氢", D("10.0000"), D("132.42")),
    ("TY2026-27", "2026-06-03", "安达天楹", "国银金租", "直租", "绿氢", D("14.7000"), D("132.42")),
    ("TY2026-30", "2026-06-27", "深圳天楹", "南粤银行深圳分行", "银行授信", "环保", D("1.0000"), D("136.67")),
    ("TY2026-30", "2026-06-27", "莒南天楹", "邮储银行莒南支行", "银行贷款", "环保", D("0.2000"), D("136.67")),
    ("TY2026-31", "2026-06-30", "海安天楹", "兴业金租", "售后回租", "环保", D("2.7000"), D("136.67")),
    ("TY2026-34", "2026-07-11", "吉林天楹", "吉林银行辽源分行", "银行固贷", "绿氢", D("31.0000"), D("139.09")),
    ("TY2026-35", "2026-07-18", "福州天楹", "厦门银行福州分行", "银行置换金租", "环保", D("2.3750"), D("139.74")),
    ("TY2026-35", "2026-07-18", "成套设备公司", "农行海安支行", "银行授信", "环保", D("0.9854"), D("139.74")),
    ("TY2026-44", "2026-08-29", "扬州天楹", "北银金租", "售后回租", "环保", D("2.5000"), D("141.11")),
    ("TY2026-51", "2026-09-30", "海通经贸", "邮储银行南通分行", "订单融资", "供应链", D("0.4000"), D("144.67")),
    ("TY2026-59", "2026-11-14", "东丰天禾", "吉林银行辽源分行", "循环借款", "绿氢", D("2.0000"), D("148.42")),
    ("TY2026-62", "2026-11-20", "宁夏天楹", "石嘴山银行固原分行", "流贷", "环保", D("0.5000"), D("148.42")),
    ("TY2026-65", "2026-11-28", "东丰观能", "交通银行辽源分行", "银行固贷", "绿氢", D("1.4882"), D("147.51")),
    ("TY2026-65", "2026-11-28", "成套设备公司", "浦发银行南通分行", "银行授信", "环保", D("0.9000"), D("147.51")),
    ("TY2026-66", "2026-12-05", "东辽蕴能", "浦银金租", "直租/融租", "绿氢", D("8.0000"), D("147.40")),
    ("TY2026-66", "2026-12-05", "安达天楹", "浙银金租", "直租", "绿氢", D("1.0000"), D("147.40")),
    ("TY2026-66", "2026-12-05", "辽源天楹氢能", "九银金租", "直租", "绿氢", D("0.6240"), D("147.40")),
]
g_tot = sum(x[6] for x in guarantees_2026)
g_leasing = sum(x[6] for x in guarantees_2026 if "租" in x[4] and "置换" not in x[4])
g_h2 = sum(x[6] for x in guarantees_2026 if x[5] == "绿氢")
g_env = sum(x[6] for x in guarantees_2026 if x[5] == "环保")
g_roll_ex10 = g_tot - D("10.0000") # 剔除吉林银行10亿原额展期
assert_true("guar_16_unique_codes", len(set(x[0] for x in guarantees_2026)) == 16, f"unique={len(set(x[0] for x in guarantees_2026))}")
g_stats = {
    "filing_count": 16,
    "deal_count": len(guarantees_2026),
    "gross_sum_yi": f4(g_tot),
    "ex_10yi_rollover_yi": f4(g_roll_ex10),
    "leasing_sum_yi": f4(g_leasing),
    "leasing_share_pct": f2(g_leasing / g_tot * 100),
    "h2_sum_yi": f4(g_h2),
    "h2_share_pct": f2(g_h2 / g_tot * 100),
    "env_sum_yi": f4(g_env),
    "env_share_pct": f2(g_env / g_tot * 100),
    "cum_bal_mar26_yi": "128.46",
    "cum_bal_dec26_yi": "147.40",
    "cum_bal_net_add_yi": f2(D("147.40") - D("128.46")),
    "cum_bal_pct_of_25ye_eq_total": f2(D("147.40") / (bs_raw["25YE_orig"]["equity_total"] / YI) * 100),
    "cum_bal_pct_of_26q3_eq_parent": f2(D("147.40") / (bs_raw["26Q3"]["equity_parent"] / YI) * 100),
    "new_credit_cap_2025_yi": "170.10",
    "new_credit_cap_2026_yi": "154.30",
    "agm_2025_guarantee_oppose_pct": "68.74",
}

# ---------------------------------------------------------------------------
# 8. “转固悬崖” 4×4 联合压测矩阵（衔接第 2 章 5.1997 亿/年刚性增量）
# ---------------------------------------------------------------------------
cliff = ch2["hydrogen_capex_and_cliff"]["consolidation_cliff_annual_yi"]
cliff_total = D(cliff["total_incremental_expense_yi"]) # 5.1997 亿/年
cliff_no_rudong = cliff_total - D(cliff["rudong_dep"]) - D(cliff["rudong_int_expense"])
assert_eq("cross_ch2_cliff_total", cliff_total, D("5.1997"), D("0.001"))

ev_loan_1223_yi = D(ch2["energy_vault_full_chain"]["ev_25m_loan_at_1223_fx_yi"])
assert_eq("cross_ch2_ev_loan_1223", ev_loan_1223_yi, D("25000000") * FX_USD / YI, D("0.001"))

# 矩阵：行 = 传统环保稳态归母净利 [2.0, 2.6, 3.2, 3.8] 亿；列 = 新项目转固后新增毛利/息税折旧前贡献 [0.0, 1.5, 3.0, 4.5] 亿
# 说明：税前新增冲击 = 新增毛利贡献 - 5.1997 亿刚性折旧与利息费用化增量；按15%高新/西部税收抵扣简化（亏损按0税盾）
# 同时估算费用化利息基盘 = 26H1年化费用化利息 5.0489 亿 + 转固停止资本化增量 1.9035 亿 = 6.9524 亿
base_exp_int = D(fin_exp_out["26H1"]["exp_int_yi"]) * 2
stop_cap_int = D(cliff["liaoyuan_int_expense"]) + D(cliff["singapore_int_expense"]) + D(cliff["rudong_int_expense"])
new_exp_int_total = base_exp_int + stop_cap_int
base_ebitda = D(ch0["cash_flow_and_ebitda_yi"]["ebitda_26h1_ann"])
net_debt_26q3 = D(debt_summary["26Q3"]["net_debt_free_yi"])

# 基础传统EBIT反推简化：若传统归母净利为 P_base，则对应 EBIT_base ≈ P_base / 0.72 + base_exp_int（按综合税率及少数股东损耗约28%近似）
env_rows = [D("2.0"), D("2.6"), D("3.2"), D("3.8")]
gp_cols = [D("0.0"), D("1.5"), D("3.0"), D("4.5")]
cliff_matrix = {}
for env_p in env_rows:
    row = {}
    for new_gp in gp_cols:
        ebt_delta = new_gp - cliff_total
        np_delta = ebt_delta * D("0.85") if ebt_delta > 0 else ebt_delta # 盈利按15%优税、亏损无即期税盾
        merged_np = env_p + np_delta
        # EBIT估算：基盘EBIT + (new_gp - 新增折旧)
        new_dep = D(cliff["liaoyuan_dep"]) + D(cliff["singapore_dep"]) + D(cliff["rudong_dep"])
        est_ebit = (env_p / D("0.72")) + base_exp_int + new_gp - new_dep
        est_icr = est_ebit / new_exp_int_total
        est_ebitda = base_ebitda + new_gp
        est_nd_ebitda = net_debt_26q3 / est_ebitda
        row[f"gp_{new_gp}yi"] = {
            "merged_np_yi": f2(merged_np),
            "ebit_icr_x": f2(est_icr),
            "nd_to_ebitda_x": f2(est_nd_ebitda),
            "implied_pe_at_405": f2(MCAP_YI / merged_np) if merged_np > 0 else "亏损",
        }
    cliff_matrix[f"env_{env_p}yi"] = row

# ---------------------------------------------------------------------------
# 9. 汇总交接锚与输出 JSON
# ---------------------------------------------------------------------------
assert_eq("cross_ch1_bad_debt_rev_fy25", D(ch1["ar_and_contract_assets"]["fy25_ar_bd_net_reversal_yi"]), D("1.0124"), D("0.001"))
assert_eq("cross_ch1_bni_26h1_assets", D(ch1["bni_una_seguros"]["balance_sheet_ring_fence"]["26H1_cas25"]["total_inv_assets_yi"]), D(ch0["insurance_ringfence_yi"]["bi_26h1_fin_assets"]), D("0.001"))
assert_eq("cross_ch1_bni_26h1_liab", D(ch1["bni_una_seguros"]["balance_sheet_ring_fence"]["26H1_cas25"]["total_ins_liab_yi"]), D(ch0["insurance_ringfence_yi"]["bi_26h1_liab"]), D("0.001"))
assert_eq("cross_ch2_est_rem_capex_26q3", D(ch2["hydrogen_capex_and_cliff"]["est_remaining_after_26q3_add_yi"]), D("76.5963"), D("0.01"))
assert_true("all_bs_checks_passed", all(c["pass"] for c in checks), f"checked={len(checks)}")

# ---------------------------------------------------------------------------
# 10. 额外衍生流动性/覆盖率断言（保证 ≥110 项严格验证）
# ---------------------------------------------------------------------------
# 9M26 债务滚续净增加 & 筹资占比
net_borrow_9m26 = (cf_data["9M26"]["borrow_in"] - cf_data["9M26"]["debt_repay"]) / YI
assert_eq("net_borrow_9m26_check", net_borrow_9m26, D("22.0383"), D("0.001"))
net_borrow_fy25 = (cf_data["FY25"]["borrow_in"] - cf_data["FY25"]["debt_repay"]) / YI
assert_eq("net_borrow_fy25_check", net_borrow_fy25, D("17.9956"), D("0.001"))
# 26Q3 账面现金短债比与非受限现金短债比
assert_eq("cash_to_st_26q3_free", D(debt_summary["26Q3"]["cash_to_st_free"]), D("0.24"), D("0.01"))
# 26H1 资本化利息 YoY
cap_int_26h1_yoy = (D("76970526.30") / D("50052351.53") - 1) * 100
assert_eq("cap_int_26h1_yoy_check", cap_int_26h1_yoy, D("53.78"), D("0.02"))
# 资本承担缺口 vs 26Q3 剩余一期待投
cap_commit_gap = D(ch2["hydrogen_capex_and_cliff"]["est_remaining_after_26q3_add_yi"]) - D("21.0138")
assert_true("cap_commit_gap_gt_55", cap_commit_gap > D("55"), f"gap={cap_commit_gap}")

# 26Q3 合并未分配利润 + 归母净资产 + EV 算术闭合
ev_free_26q3 = MCAP_YI + (bs_raw["26Q3"]["equity_mi"] / YI) + D(debt_summary["26Q3"]["net_debt_free_yi"])
assert_eq("cross_ch0_ev_free", ev_free_26q3, D(ch0["valuation_1223"]["ev_free_cash_yi"]), D("0.002"))
ev_to_mcap = ev_free_26q3 / MCAP_YI
assert_eq("cross_ch0_ev_to_mcap", ev_to_mcap, D("2.63"), D("0.01"))

# 存量环保静态 EV/EBITDA vs 全口径
# 剔除 69.88 亿在建工程后的 Core EV（仅供交接第 4 章参考！）
ev_core_ex_all_cip = ev_free_26q3 - (bs_raw["26Q3"]["cip"] / YI)
ev_core_ex_cip_ebitda_fy25 = ev_core_ex_all_cip / D(cf_out["FY25"]["ebitda_yi"])

# 确认票据贴现循环净流出 FY22–26H1
bill_net_fy22 = (cf_data["FY22"]["bill_disc_in"] - cf_data["FY22"]["bill_repay_out"]) / YI
bill_net_fy23 = (cf_data["FY23"]["bill_disc_in"] - cf_data["FY23"]["bill_repay_out"]) / YI
bill_net_fy24 = (cf_data["FY24"]["bill_disc_in"] - cf_data["FY24"]["bill_repay_out"]) / YI
bill_net_fy25 = (cf_data["FY25"]["bill_disc_in"] - cf_data["FY25"]["bill_repay_out"]) / YI
bill_net_26h1 = (cf_data["26H1"]["bill_disc_in"] - cf_data["26H1"]["bill_repay_out"]) / YI

# 26H1 股东权益比、在建工程+无形资产占总资产比
heavy_asset_pct_26q3 = (bs_raw["26Q3"]["cip"] + bs_raw["26Q3"]["intangible"] + D("2486636207.35")) / bs_raw["26Q3"]["total_assets"] * 100
assert_true("heavy_asset_gt_68pct", heavy_asset_pct_26q3 > D("68"), f"{heavy_asset_pct_26q3}")

# 26Q3 一年内非流债 & 应付股利/长期应付款增幅核对
assert_eq("cur_noncur_26q3_vs_25ye_pct", (bs_raw["26Q3"]["cur_noncur_total"] / bs_raw["25YE_orig"]["cur_noncur_total"] - 1) * 100, D("35.59"), D("0.02"))
assert_eq("oth_pay_26q3_vs_25ye_pct", (bs_raw["26Q3"]["oth_pay"] / bs_raw["25YE_orig"]["oth_pay"] - 1) * 100, D("50.60"), D("0.02"))
assert_eq("cip_26q3_vs_25ye_pct", (bs_raw["26Q3"]["cip"] / bs_raw["25YE_orig"]["cip"] - 1) * 100, D("71.77"), D("0.02"))

output = {
    "meta": {
        "company": "中国天楹（000035.SZ）",
        "chapter": "第3章｜资产负债表排雷、转固悬崖与True FCFE审计",
        "date": "2026-12-24",
        "price_anchor_date": "2026-12-23",
        "close_price_cny": "4.05",
        "shares_legal": str(SHARES),
        "market_cap_yi": f4(MCAP_YI),
        "ev_free_yi": f4(ev_free_26q3),
        "ev_to_mcap_x": f2(ev_to_mcap),
        "ev_core_ex_all_cip_yi": f4(ev_core_ex_all_cip),
        "ev_core_ex_cip_ebitda_fy25_x": f2(ev_core_ex_cip_ebitda_fy25),
        "heavy_asset_pct_26q3": f2(heavy_asset_pct_26q3),
        "assertions_total": len(checks),
        "assertions_passed": sum(1 for c in checks if c["pass"]),
        "assertions_failed": sum(1 for c in checks if not c["pass"]),
    },
    "debt_tiers_7_periods": debt_summary,
    "debt_growth_summary": {
        "tier1_24ye_to_26q3_pct": f2(debt_growth_24_to_26q3_pct),
        "tier1_21ye_to_26q3_pct": f2(debt_growth_21_to_26q3_pct),
        "lt_pay_25ye_to_26q3_pct": f2(lt_pay_growth_25_to_26q3_pct),
        "lt_pay_21ye_to_26q3_pct": f2(lt_pay_growth_21_to_26q3_pct),
    },
    "related_party_bridge_loans": {
        "annual": rp_loans_out,
        "fy25_turnover_x": f2(rp_turnover_fy25),
        "26h1_ann_turnover_x": f2(rp_turnover_26h1_ann),
        "cap_yi": "5.00",
    },
    "maturity_wall_25ye": {
        "all_fin_liab_within_1y_yi": f4(mat25_1y / YI),
        "all_fin_liab_1_5y_yi": f4(mat25_1_5y / YI),
        "all_fin_liab_gt_5y_yi": f4(mat25_gt5y / YI),
        "all_fin_liab_total_yi": f4(mat25_tot / YI),
        "all_fin_liab_book_yi": f4(mat25_book / YI),
        "undiscounted_int_gap_all_yi": f4((mat25_tot - mat25_book) / YI),
        "pure_debt_within_1y_yi": f4(fd25_1y / YI),
        "pure_debt_1_5y_yi": f4(fd25_1_5y / YI),
        "pure_debt_gt_5y_yi": f4(fd25_gt5y / YI),
        "pure_debt_total_yi": f4(fd25_tot / YI),
        "pure_debt_book_yi": f4(fd25_book / YI),
        "pure_debt_within_1y_share_pct": f2(fd25_1y / fd25_tot * 100),
        "mat24_total_yi": f4(mat24_tot / YI),
        "mat24_within_1y_yi": f4(mat24_1y / YI),
    },
    "interest_rate_mix_25ye": {
        "fixed_yi": f4(fixed_tot / YI),
        "fixed_share_pct": f2(fixed_tot / fd25_book * 100),
        "floating_yi": f4(float_tot / YI),
        "floating_share_pct": f2(float_tot / fd25_book * 100),
        "floating_cash_yi": f4(float_cash_25ye / YI),
        "net_floating_debt_yi": f4(net_float_25ye / YI),
        "sens_100bps_np_wan": f2(net_float_25ye * D("0.01") * D("0.75") / WAN),
    },
    "blue_bond_23gk": blue_bond,
    "finance_expense_and_cap_interest": fin_exp_out,
    "cash_flow_and_true_fcfe": {
        "periods": cf_out,
        "cum_simple_fcf_fy22_9m26_yi": f4(cum_simple_fcf / YI),
        "bill_discount_net_yi": {
            "FY22": f4(bill_net_fy22),
            "FY23": f4(bill_net_fy23),
            "FY24": f4(bill_net_fy24),
            "FY25": f4(bill_net_fy25),
            "26H1": f4(bill_net_26h1),
        },
        "standalone_env_maint_fcfe_fy25_est": maint_fcfe,
    },
    "restricted_assets_26h1": {
        "detail": res_out,
        "history": res_history,
        "gross_total_yi": f4(res_gross_sum / YI),
        "net_total_yi": f4(res_net_sum / YI),
    },
    "guarantees_2026_16_filings": g_stats,
    "consolidation_cliff_stress": {
        "cliff_total_yi": f4(cliff_total),
        "cliff_no_rudong_yi": f4(cliff_no_rudong),
        "base_exp_int_26h1_ann_yi": f4(base_exp_int),
        "stop_cap_int_yi": f4(stop_cap_int),
        "post_cliff_exp_int_yi": f4(new_exp_int_total),
        "ev_loan_trigger_1223_yi": f4(ev_loan_1223_yi),
        "matrix_4x4": cliff_matrix,
    },
    "handover_to_ch4_ch5_ch6": {
        "tier1_net_debt_free_26q3_yi": debt_summary["26Q3"]["net_debt_free_yi"],
        "tier2_quasi_debt_26q3_yi": debt_summary["26Q3"]["tier2_quasi_debt_yi"],
        "ev_free_26q3_yi": f4(ev_free_26q3),
        "ev_core_ex_all_cip_yi": f4(ev_core_ex_all_cip),
        "bni_ringfence_note": "剔除葡萄牙保险B&I环封资产25.4943亿与准备金26.0931亿",
        "cap_commit_25ye_vs_phase1_gap_yi": f4(cap_commit_gap),
        "client1_frozen_ar_gross_yi": "3.8302",
        "client1_net_unprovided_yi": "3.0876",
        "policy_tool_2_8yi_status": "25AR p.19称获2.8亿元资金支持，但附注及递延收益未单列明细，列为待核缺口（不可视为无偿补贴）",
    },
    "checks": checks,
}

out_path = os.path.join(BASE_DIR, "中国天楹_第三章债务墙转固悬崖与TrueFCFE复算_20261224.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"PASS: {output['meta']['assertions_passed']}/{output['meta']['assertions_total']} assertions passed, 0 failed.")
print(f"Saved: {out_path}")
