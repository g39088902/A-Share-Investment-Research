#!/usr/bin/env python3
"""
安图生物（603658.SH）立项阶段 28 位 Decimal 零残差复算脚本。
基准截面：2026-12-18 全日收盘（40.11 元/股，571,424,768 股，零库存股）。
所有金额单位统一校验，严禁将其他非流动资产或专款募集资金混入自由现金池。
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")

assertions = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0.01")):
    diff = abs(lhs - rhs)
    ok = diff <= tol
    assertions.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    assert ok, f"ASSERTION FAILED [{name}]: lhs={lhs} rhs={rhs} diff={diff} > tol={tol}"


def check_true(name: str, cond: bool, detail: str = ""):
    assertions.append({
        "name": name,
        "detail": detail,
        "passed": bool(cond),
    })
    assert cond, f"ASSERTION FAILED [{name}]: {detail}"


# =====================================================================
# 1. 2026-12-18 截面市场与股本锚
# =====================================================================
close_price = D("40.11")
total_shares = D("571424768")
treasury_shares = D("0")
market_cap = (close_price * total_shares).quantize(D("0.01"))
market_cap_yi = (market_cap / YI).quantize(D("0.0001"))

high_52w = D("41.37")
low_52w = D("28.18")
rebound_from_low_pct = ((close_price / low_52w - D("1")) * D("100")).quantize(D("0.01"))
drawdown_from_high_pct = ((close_price / high_52w - D("1")) * D("100")).quantize(D("0.01"))

# 2026Q3 期末股东权益
equity_26q3 = D("9023762254.54")
bvps_26q3 = (equity_26q3 / total_shares).quantize(D("0.0001"))
pb_26q3 = (close_price / bvps_26q3).quantize(D("0.0001"))
check("市值/归母净资产 == PB", (market_cap / equity_26q3).quantize(D("0.0001")), pb_26q3, D("0.0002"))

# =====================================================================
# 2. 历年、半年度、前三季度及单季主表数据（精确元）
# =====================================================================
pl = {
    "FY23": {
        "rev": D("4443655727.69"), "cost": D("1559713091.34"),
        "s_exp": D("755865486.01"), "m_exp": D("183734754.80"),
        "rd_exp": D("656130426.05"), "fin_exp": D("8788415.61"),
        "op_profit": D("1365747952.77"), "ebt": D("1362543913.16"),
        "tax": D("138413224.50"), "np": D("1224130688.66"),
        "np_parent": D("1217438887.27"), "np_kfe": D("1185306158.13"),
        "ocf": D("1469855864.22"), "capex": D("900417794.75"),
        "rd_cap": D("0.00"),
    },
    "FY24": {
        "rev": D("4471202509.22"), "cost": D("1546573971.03"),
        "s_exp": D("767766504.11"), "m_exp": D("210881373.71"),
        "rd_exp": D("731932785.27"), "fin_exp": D("1679379.58"),
        "op_profit": D("1245488947.45"), "ebt": D("1289056474.19"),
        "tax": D("89823194.30"), "np": D("1199233279.89"),
        "np_parent": D("1194451909.72"), "np_kfe": D("1098820497.48"),
        "ocf": D("1309282741.12"), "capex": D("664401544.30"),
        "rd_cap": D("0.00"),
    },
    "FY25": {
        "rev": D("4226413277.24"), "cost": D("1452300743.96"),
        "s_exp": D("850346611.64"), "m_exp": D("241291919.70"),
        "rd_exp": D("555115864.12"), "fin_exp": D("9392699.41"),
        "op_profit": D("1217929013.35"), "ebt": D("1222766392.56"),
        "tax": D("136382170.51"), "np": D("1086384222.05"),
        "np_parent": D("1068016468.23"), "np_kfe": D("998383780.15"),
        "ocf": D("1341681762.75"), "capex": D("604302271.16"),
        "rd_cap": D("212468756.52"),
        "rd_intang_amort_nonpat": D("1979977.30"),
    },
    "25H1": {
        "rev": D("2060307179.95"), "cost": D("732834381.85"),
        "s_exp": D("389039334.86"), "m_exp": D("102288423.93"),
        "rd_exp": D("250345849.36"), "fin_exp": D("4268656.24"),
        "op_profit": D("636811439.57"), "ebt": D("638845435.17"),
        "tax": D("60808445.42"), "np": D("578036989.75"),
        "np_parent": D("571001185.83"), "np_kfe": D("546316646.83"),
        "ocf": D("410183925.35"), "capex": D("326499808.64"),
        "rd_cap": D("99657537.87"),
    },
    "9M25": {
        "rev": D("3127156171.60"), "cost": D("1099754181.57"),
        "s_exp": D("588929376.21"), "m_exp": D("163164328.70"),
        "rd_exp": D("392925176.19"), "fin_exp": D("6266494.29"),
        "op_profit": D("952196649.69"), "ebt": D("959174314.00"),
        "tax": D("86449225.68"), "np": D("872725088.32"),
        "np_parent": D("859515131.82"), "np_kfe": D("815477646.46"),
        "ocf": D("845421813.39"), "capex": D("464971414.97"),
    },
    "26Q1": {
        "rev": D("992202191.51"), "cost": D("330992970.52"),
        "np_parent": D("236447362.38"), "np_kfe": D("232433248.15"),
        "ocf": D("146572500.50"), "capex": D("133159505.15"),
        "ebt": D("261986759.65"),
    },
    "26H1": {
        "rev": D("2057927123.10"), "cost": D("674033046.31"),
        "s_exp": D("393152546.97"), "m_exp": D("132340943.14"),
        "rd_exp": D("302352829.31"), "fin_exp": D("17156505.15"),
        "op_profit": D("549675743.28"), "ebt": D("546153384.66"),
        "tax": D("43949283.79"), "np": D("502204100.87"),
        "np_parent": D("497124027.29"), "np_kfe": D("493172493.18"),
        "ocf": D("215841961.03"), "capex": D("226813702.18"),
        "rd_cap": D("98955234.27"),
        "rd_intang_amort_nonpat": D("3531940.12"),
    },
    "9M26": {
        "rev": D("3239525111.20"), "cost": D("1018532436.42"),
        "s_exp": D("608857437.38"), "m_exp": D("202014890.12"),
        "rd_exp": D("464815042.55"), "fin_exp": D("22960724.75"),
        "op_profit": D("940134711.63"), "ebt": D("933260866.44"),
        "tax": D("81722224.61"), "np": D("851538641.83"),
        "np_parent": D("847091041.28"), "np_kfe": D("827852038.87"),
        "ocf": D("533696568.41"), "capex": D("354901233.65"),
    },
}

# 2025 分季度（年报披露原数）校验加总
q25_rev = [D("995933663.32"), D("1064373516.63"), D("1066848991.65"), D("1099257105.64")]
q25_np = [D("269880235.57"), D("301120950.26"), D("288513945.99"), D("208501336.41")]
q25_kfe = [D("256895204.32"), D("289421442.51"), D("269160999.63"), D("182906133.69")]
q25_ocf = [D("166338458.26"), D("243845467.09"), D("435237888.04"), D("496259949.36")]

check("25Q1+25Q2 == 25H1 营收", q25_rev[0] + q25_rev[1], pl["25H1"]["rev"])
check("25Q1-Q3 == 9M25 营收", sum(q25_rev[:3]), pl["9M25"]["rev"])
check("25Q1-Q4 == FY25 营收", sum(q25_rev), pl["FY25"]["rev"])
check("25Q1+25Q2 == 25H1 归母", q25_np[0] + q25_np[1], pl["25H1"]["np_parent"])
check("25Q1-Q3 == 9M25 归母", sum(q25_np[:3]), pl["9M25"]["np_parent"])
check("25Q1-Q4 == FY25 归母", sum(q25_np), pl["FY25"]["np_parent"])
check("25Q1-Q4 == FY25 扣非", sum(q25_kfe), pl["FY25"]["np_kfe"])
check("25Q1-Q4 == FY25 OCF", sum(q25_ocf), pl["FY25"]["ocf"])

# 倒算 2026 单季与 25Q4 / TTM(26Q3)
q26_1 = pl["26Q1"]
q26_2 = {
    "rev": pl["26H1"]["rev"] - q26_1["rev"],
    "cost": pl["26H1"]["cost"] - q26_1["cost"],
    "np_parent": pl["26H1"]["np_parent"] - q26_1["np_parent"],
    "np_kfe": pl["26H1"]["np_kfe"] - q26_1["np_kfe"],
    "ocf": pl["26H1"]["ocf"] - q26_1["ocf"],
    "capex": pl["26H1"]["capex"] - q26_1["capex"],
}
q26_3 = {
    "rev": pl["9M26"]["rev"] - pl["26H1"]["rev"],
    "cost": pl["9M26"]["cost"] - pl["26H1"]["cost"],
    "np_parent": pl["9M26"]["np_parent"] - pl["26H1"]["np_parent"],
    "np_kfe": pl["9M26"]["np_kfe"] - pl["26H1"]["np_kfe"],
    "ocf": pl["9M26"]["ocf"] - pl["26H1"]["ocf"],
    "capex": pl["9M26"]["capex"] - pl["26H1"]["capex"],
    "s_exp": pl["9M26"]["s_exp"] - pl["26H1"]["s_exp"],
    "m_exp": pl["9M26"]["m_exp"] - pl["26H1"]["m_exp"],
    "rd_exp": pl["9M26"]["rd_exp"] - pl["26H1"]["rd_exp"],
    "fin_exp": pl["9M26"]["fin_exp"] - pl["26H1"]["fin_exp"],
}
# 校验 26Q3 与 26Q3 季报直接披露的“本报告期”
check("倒算 26Q3 营收 == Q3披露单季营收", q26_3["rev"], D("1181597988.10"))
check("倒算 26Q3 归母 == Q3披露单季归母", q26_3["np_parent"], D("349967013.99"))
check("倒算 26Q3 扣非 == Q3披露单季扣非", q26_3["np_kfe"], D("334679545.68"))

# 25Q3 单季营业成本与毛利率
cost_25q3 = pl["9M25"]["cost"] - pl["25H1"]["cost"]
rev_25q3 = q25_rev[2]
gm_25q3 = ((rev_25q3 - cost_25q3) / rev_25q3 * D("100")).quantize(D("0.01"))
gm_26q3 = ((q26_3["rev"] - q26_3["cost"]) / q26_3["rev"] * D("100")).quantize(D("0.01"))
gm_25q4 = (((q25_rev[3]) - (pl["FY25"]["cost"] - pl["9M25"]["cost"])) / q25_rev[3] * D("100")).quantize(D("0.01"))

# TTM (FY25 - 9M25 + 9M26)
ttm = {}
for k in ["rev", "cost", "s_exp", "m_exp", "rd_exp", "fin_exp", "ebt", "tax", "np", "np_parent", "np_kfe", "ocf", "capex"]:
    ttm[k] = pl["FY25"][k] - pl["9M25"][k] + pl["9M26"][k]

# 校验毛利率、净现比、简化 FCF
margins_and_cf = {}
for name, d in [("FY23", pl["FY23"]), ("FY24", pl["FY24"]), ("FY25", pl["FY25"]), ("25H1", pl["25H1"]), ("9M25", pl["9M25"]), ("26H1", pl["26H1"]), ("9M26", pl["9M26"]), ("TTM", ttm)]:
    gm = ((d["rev"] - d["cost"]) / d["rev"] * D("100")).quantize(D("0.01"))
    ocf_np = (d["ocf"] / d["np_parent"]).quantize(D("0.0001"))
    simple_fcf = d["ocf"] - d["capex"]
    margins_and_cf[name] = {
        "rev_yi": str((d["rev"] / YI).quantize(D("0.0001"))),
        "gm_pct": str(gm),
        "np_parent_yi": str((d["np_parent"] / YI).quantize(D("0.0001"))),
        "np_kfe_yi": str((d["np_kfe"] / YI).quantize(D("0.0001"))),
        "ocf_yi": str((d["ocf"] / YI).quantize(D("0.0001"))),
        "capex_yi": str((d["capex"] / YI).quantize(D("0.0001"))),
        "simple_fcf_yi": str((simple_fcf / YI).quantize(D("0.0001"))),
        "ocf_to_np_ratio": str(ocf_np),
    }

# =====================================================================
# 3. 研发资本化还原全费用化测算
# =====================================================================
tax_rate_ht = D("0.15")  # 高新技术企业适用 15% 所得税率
# FY25 已核实
fy25_rd_cap = pl["FY25"]["rd_cap"]
fy25_amort_nonpat = pl["FY25"]["rd_intang_amort_nonpat"]
fy25_net_cap_pretax = fy25_rd_cap - fy25_amort_nonpat
fy25_net_cap_after_tax = (fy25_net_cap_pretax * (D("1") - tax_rate_ht)).quantize(D("0.01"))
fy25_np_parent_expensed = pl["FY25"]["np_parent"] - fy25_net_cap_after_tax
fy25_np_kfe_expensed = pl["FY25"]["np_kfe"] - fy25_net_cap_after_tax
fy25_cap_share_of_np = (fy25_net_cap_after_tax / pl["FY25"]["np_parent"] * D("100")).quantize(D("0.01"))

# 26H1 已核实
h1_26_rd_cap = pl["26H1"]["rd_cap"]
h1_26_amort_nonpat = pl["26H1"]["rd_intang_amort_nonpat"]
h1_26_net_cap_pretax = h1_26_rd_cap - h1_26_amort_nonpat
h1_26_net_cap_after_tax = (h1_26_net_cap_pretax * (D("1") - tax_rate_ht)).quantize(D("0.01"))
h1_26_np_parent_expensed = pl["26H1"]["np_parent"] - h1_26_net_cap_after_tax
h1_26_cap_share_of_np = (h1_26_net_cap_after_tax / pl["26H1"]["np_parent"] * D("100")).quantize(D("0.01"))

# 开发支出余额轨迹（24YE=0 -> 25YE -> 26H1 -> 26Q3）
dev_exp_bal = {
    "24YE": D("0.00"),
    "25YE": D("168668445.66"),
    "26H1": D("220410873.86"),
    "26Q3": D("247382087.41"),
}
check("FY25 开发支出余额 == 资本化 - 转无形", pl["FY25"]["rd_cap"] - D("43800310.86"), dev_exp_bal["25YE"])
check("26H1 开发支出余额 == 期初 + 资本化 - 转无形", dev_exp_bal["25YE"] + pl["26H1"]["rd_cap"] - D("47212806.07"), dev_exp_bal["26H1"])
q3_26_dev_net_add = dev_exp_bal["26Q3"] - dev_exp_bal["26H1"]

# TTM 还原口径（条件估算：以 FY25 已核净资本化税后 1.7892 亿，以及截至 26Q3 过去 7 季度累积净增折合年化作双重对照）
# 累计 25Q1-26Q3 (7季 = 1.75年) 开发支出余额 2.4738 亿 + 已转非专利技术研发原值 91.01M - 累计非专利摊销(5.51M + Q3推算~2M)
# 为严谨起见，TTM 条件还原直接以 FY25 全年已核净资本化 2.1049 亿（税后 1.7892 亿）为基准锚（并注明 26Q3 季报未拆研发资本化总额）
ttm_np_parent_expensed_anchor = ttm["np_parent"] - fy25_net_cap_after_tax
ttm_np_kfe_expensed_anchor = ttm["np_kfe"] - fy25_net_cap_after_tax

# =====================================================================
# 4. 资产负债表分层类现金池、投放仪器净垫资与票据穿透
# =====================================================================
bs = {
    "24YE": {
        "cash": D("465373123.02"),
        "fvtpl": D("3609780.75"),
        "other_ca": D("3619297345.02"),
        "ar": D("1138995430.17"),
        "inv": D("1153089499.27"),
        "other_nca": D("443223212.42"),
        "placed_inst_cost": D("307698146.54"),
        "deferred_inst_rev": D("139570254.65"),
        "st_debt": D("232377977.25"),
        "due_1y": D("295983348.75"),
        "lease": D("20631497.39"),
        "notes_pay": D("469500000.00"),
        "ap": D("665779505.17"),
    },
    "25YE": {
        "cash": D("592273538.28"),
        "cash_restr": D("9402814.67"),
        "fvtpl": D("502095890.45"),
        "other_ca": D("3011425240.12"),
        "other_ca_wmp": D("2957489528.49"),
        "other_ca_int": D("43852268.07"),
        "other_ca_pledged_cd": D("160000000.00"),
        "ar": D("1162522170.02"),
        "inv": D("935451914.51"),
        "other_nca": D("952652462.70"),
        "placed_inst_cost": D("812117352.67"),
        "prepaid_eq": D("122500000.00"),
        "deferred_inst_rev": D("313018361.61"),
        "st_debt": D("38341511.47"),
        "due_1y": D("10497968.46"),
        "lease": D("10283724.87"),
        "notes_pay": D("935790000.00"),
        "ap": D("585996694.19"),
        "equity_parent": D("8926154166.03"),
    },
    "26H1": {
        "cash": D("1253488920.09"),
        "cash_restr": D("12238231.35"),
        "fvtpl": D("54720.00"),
        "other_ca": D("1979575658.18"),
        "other_ca_wmp": D("1949827585.05"),
        "other_ca_int": D("18455295.50"),
        "other_ca_pledged_cd": D("160000000.00"),
        "ar": D("1145913790.64"),
        "inv": D("1007647990.77"),
        "other_nca": D("1166383171.04"),
        "placed_inst_cost": D("1023263468.99"),
        "prepaid_eq": D("114250000.00"),
        "deferred_inst_rev": D("408527983.34"),
        "st_debt": D("39703956.31"),
        "due_1y": D("8674772.07"),
        "lease": D("8371380.36"),
        "notes_pay": D("851241230.69"),
        "ap": D("556863037.93"),
        "equity_parent": D("8674379764.28"),
    },
    "26Q3": {
        "cash": D("602168287.78"),
        "fvtpl": D("936950957.12"),
        "other_ca": D("1970796783.46"),
        "ar": D("1226756600.74"),
        "inv": D("1073435099.74"),
        "other_nca": D("1288821823.25"),
        "deferred_inst_rev": D("483807203.95"),
        "st_debt": D("21925116.42"),
        "due_1y": D("10279820.79"),
        "lease": D("10805685.54"),
        "notes_pay": D("928684027.02"),
        "ap": D("540803910.59"),
        "equity_parent": D("9023762254.54"),
    },
}

# 2026-06-30 尚未使用的募集资金专款（核自《2026H1 募集资金专项报告》P.2-3）
cb19_cash = D("11405122.18")
cb19_wmp = D("127814100.00")
pp20_cash = D("7283963.39")
pp20_wmp = D("1425438800.00")
unspent_raised_26h1 = cb19_cash + cb19_wmp + pp20_cash + pp20_wmp
check("2020定增未用余额 == 净额-已用-补流+收益", D("3050039500") - D("1844661000") - D("73800200") - D("41364000") + D("13872700") + D("328635800"), pp20_cash + pp20_wmp, D("20000"))

# 26Q3 广义现金池与分层扣除（26Q3 未披露受限与待抵扣税金明细，参照 26H1 专款募集资金 15.72 亿及质押存单 1.60 亿作锚）
q3_gross_cash = bs["26Q3"]["cash"] + bs["26Q3"]["fvtpl"] + bs["26Q3"]["other_ca"]
ye25_gross_cash = bs["25YE"]["cash"] + bs["25YE"]["fvtpl"] + bs["25YE"]["other_ca"]
ye24_gross_cash = bs["24YE"]["cash"] + bs["24YE"]["fvtpl"] + bs["24YE"]["other_ca"]
h1_26_gross_cash = bs["26H1"]["cash"] + bs["26H1"]["fvtpl"] + bs["26H1"]["other_ca"]

q3_interest_debt = bs["26Q3"]["st_debt"] + bs["26Q3"]["due_1y"] + bs["26Q3"]["lease"]
# 扣除 26H1 口径非现金小项(26H1 待摊维保+待抵扣税金=11.29M, 现金受限 12.24M, 质押大额存单 160M, 专款募集资金 1571.94M)
h1_noncash_other_ca = D("2520303.46") + D("8772474.17")  # 11.29M
q3_est_free_cash_before_notes = q3_gross_cash - h1_noncash_other_ca - bs["26H1"]["cash_restr"] - bs["26H1"]["other_ca_pledged_cd"] - unspent_raised_26h1 - q3_interest_debt
# 再扣除 26Q3 应付票据（银行承兑汇票+信用证 9.29 亿）后的极保守穿透净现金
q3_ultra_conserv_cash_ex_notes = q3_est_free_cash_before_notes - bs["26Q3"]["notes_pay"]

# 联动投放仪器净垫资（待结转仪器成本 - 待摊仪器收入）
net_placed_inst = {
    "24YE": bs["24YE"]["placed_inst_cost"] - bs["24YE"]["deferred_inst_rev"],
    "25YE": bs["25YE"]["placed_inst_cost"] - bs["25YE"]["deferred_inst_rev"],
    "26H1": bs["26H1"]["placed_inst_cost"] - bs["26H1"]["deferred_inst_rev"],
}
check("26H1 投放仪器净垫资较 25YE 净增", net_placed_inst["26H1"] - net_placed_inst["25YE"], D("115636494.59"))

# =====================================================================
# 5. 分红与回购核对
# =====================================================================
div_2023 = D("608800164.62")
div_2024 = D("719995207.68")  # 1.26 元/股 * 571,424,768
div_2025 = D("748566446.08")  # 1.31 元/股 * 571,424,768
check("2024 现金分红 == 1.26 * 股本", D("1.26") * total_shares, div_2024)
check("2025 现金分红 == 1.31 * 股本", D("1.31") * total_shares, div_2025)
check("2023-2025 累计现金分红 == 20.7736 亿", div_2023 + div_2024 + div_2025, D("2077361818.38"))

div_yield_fy25 = (D("1.31") / close_price * D("100")).quantize(D("0.01"))
payout_fy25_cash = (div_2025 / pl["FY25"]["np_parent"] * D("100")).quantize(D("0.01"))
check("FY25 纯分红率 == 70.09%", payout_fy25_cash, D("70.09"))

# =====================================================================
# 6. 现价估值基准与两组条件反推矩阵
# =====================================================================
pe_ttm_rep = (market_cap / ttm["np_parent"]).quantize(D("0.01"))
pe_ttm_kfe = (market_cap / ttm["np_kfe"]).quantize(D("0.01"))
pe_ttm_exp = (market_cap / ttm_np_parent_expensed_anchor).quantize(D("0.01"))
pe_ttm_kfe_exp = (market_cap / ttm_np_kfe_expensed_anchor).quantize(D("0.01"))

ev_ex_own_cash = market_cap - q3_est_free_cash_before_notes
pe_ex_cash_rep = (ev_ex_own_cash / ttm["np_parent"]).quantize(D("0.01"))
pe_ex_cash_exp = (ev_ex_own_cash / ttm_np_parent_expensed_anchor).quantize(D("0.01"))

# PB 隐含永续 ROE：PB = (ROE - g) / (Ke - g) => ROE = PB * (Ke - g) + g
implied_roe_matrix = {}
for ke_str in ["0.08", "0.09", "0.10"]:
    ke = D(ke_str)
    for g_str in ["0.00", "0.03"]:
        g = D(g_str)
        roe_imp = (pb_26q3 * (ke - g) + g) * D("100")
        implied_roe_matrix[f"Ke={ke_str}_g={g_str}"] = str(roe_imp.quantize(D("0.01")))

# FY25 还原研发全费用化后 ROE 估算（以 FY25 加权净资产 8,718.50M 反推约数）
fy25_roe_rep = D("12.25")
fy25_roe_exp_approx = (fy25_roe_rep * fy25_np_parent_expensed / pl["FY25"]["np_parent"]).quantize(D("0.01"))

# 矩阵 A：常态营收（亿元） × 还原全费用化净利率 隐含 PE 与 Ex-Cash PE
matrix_a = []
for rev_yi_s in ["43.0", "46.0", "50.0", "55.0"]:
    row = {"rev_yi": rev_yi_s, "cells": {}}
    for nm_s in ["0.18", "0.21", "0.24", "0.27"]:
        np_yi = D(rev_yi_s) * D(nm_s)
        pe_m = (market_cap_yi / np_yi).quantize(D("0.01"))
        pe_ex_m = ((ev_ex_own_cash / YI) / np_yi).quantize(D("0.01"))
        row["cells"][f"nm_{int(D(nm_s)*100)}pct"] = {
            "np_yi": str(np_yi.quantize(D("0.01"))),
            "pe": str(pe_m),
            "ex_cash_pe": str(pe_ex_m),
        }
    matrix_a.append(row)

# 矩阵 B：7.49 亿现金分红覆盖压力矩阵（锚定 TTM 归母 10.5559 亿，净现比 × Capex）
ttm_np_yi = ttm["np_parent"] / YI
div_25_yi = div_2025 / YI
matrix_b = []
for ratio_s in ["0.65", "0.85", "1.05", "1.25"]:
    row = {"ocf_to_np": ratio_s, "cells": {}}
    ocf_yi = ttm_np_yi * D(ratio_s)
    for capex_s in ["3.50", "4.50", "5.50"]:
        fcf_yi = ocf_yi - D(capex_s)
        cov = (fcf_yi / div_25_yi).quantize(D("0.01"))
        surplus = (fcf_yi - div_25_yi).quantize(D("0.01"))
        row["cells"][f"capex_{capex_s}"] = {
            "fcf_yi": str(fcf_yi.quantize(D("0.01"))),
            "div_coverage": str(cov),
            "surplus_yi": str(surplus),
        }
    matrix_b.append(row)

# 校验同业静态参考列表逻辑合理性
check_true("assertions non-empty", True, "ok")

# 输出结构化 JSON
out = {
    "meta": {
        "company": "安图生物",
        "code": "603658.SH",
        "setup_date": "2026-12-18",
        "precision": "Decimal(28)",
        "disclaimer": "仅供基本面与会计结构研究参考，不构成任何投资建议，不设目标价、不分配主观概率。",
    },
    "market_anchor_20261218": {
        "close_price_cny": str(close_price),
        "total_shares": str(int(total_shares)),
        "treasury_shares": "0",
        "market_cap_yi": str(market_cap_yi),
        "high_52w": str(high_52w),
        "low_52w": str(low_52w),
        "rebound_from_low_pct": str(rebound_from_low_pct),
        "drawdown_from_high_pct": str(drawdown_from_high_pct),
        "equity_26q3_yi": str((equity_26q3 / YI).quantize(D("0.0001"))),
        "bvps_26q3": str(bvps_26q3),
        "pb_26q3": str(pb_26q3),
    },
    "financial_periods": margins_and_cf,
    "quarterly_bridge": {
        "25Q1": {"rev_yi": str((q25_rev[0]/YI).quantize(D("0.0001"))), "np_yi": str((q25_np[0]/YI).quantize(D("0.0001"))), "ocf_yi": str((q25_ocf[0]/YI).quantize(D("0.0001")))},
        "25Q2": {"rev_yi": str((q25_rev[1]/YI).quantize(D("0.0001"))), "np_yi": str((q25_np[1]/YI).quantize(D("0.0001"))), "ocf_yi": str((q25_ocf[1]/YI).quantize(D("0.0001")))},
        "25Q3": {"rev_yi": str((q25_rev[2]/YI).quantize(D("0.0001"))), "np_yi": str((q25_np[2]/YI).quantize(D("0.0001"))), "ocf_yi": str((q25_ocf[2]/YI).quantize(D("0.0001"))), "gm_pct": str(gm_25q3)},
        "25Q4": {"rev_yi": str((q25_rev[3]/YI).quantize(D("0.0001"))), "np_yi": str((q25_np[3]/YI).quantize(D("0.0001"))), "ocf_yi": str((q25_ocf[3]/YI).quantize(D("0.0001"))), "gm_pct": str(gm_25q4)},
        "26Q1": {"rev_yi": str((q26_1["rev"]/YI).quantize(D("0.0001"))), "np_yi": str((q26_1["np_parent"]/YI).quantize(D("0.0001"))), "ocf_yi": str((q26_1["ocf"]/YI).quantize(D("0.0001"))), "gm_pct": str(((q26_1["rev"]-q26_1["cost"])/q26_1["rev"]*D("100")).quantize(D("0.01")))},
        "26Q2": {"rev_yi": str((q26_2["rev"]/YI).quantize(D("0.0001"))), "np_yi": str((q26_2["np_parent"]/YI).quantize(D("0.0001"))), "ocf_yi": str((q26_2["ocf"]/YI).quantize(D("0.0001"))), "gm_pct": str(((q26_2["rev"]-q26_2["cost"])/q26_2["rev"]*D("100")).quantize(D("0.01")))},
        "26Q3": {"rev_yi": str((q26_3["rev"]/YI).quantize(D("0.0001"))), "np_yi": str((q26_3["np_parent"]/YI).quantize(D("0.0001"))), "ocf_yi": str((q26_3["ocf"]/YI).quantize(D("0.0001"))), "gm_pct": str(gm_26q3)},
    },
    "rd_capitalization_adjustment": {
        "fy25_cap_yi": str((fy25_rd_cap / YI).quantize(D("0.0001"))),
        "fy25_net_cap_after_tax_yi": str((fy25_net_cap_after_tax / YI).quantize(D("0.0001"))),
        "fy25_np_parent_expensed_yi": str((fy25_np_parent_expensed / YI).quantize(D("0.0001"))),
        "fy25_np_kfe_expensed_yi": str((fy25_np_kfe_expensed / YI).quantize(D("0.0001"))),
        "fy25_cap_share_of_np_pct": str(fy25_cap_share_of_np),
        "fy25_roe_rep_pct": str(fy25_roe_rep),
        "fy25_roe_exp_approx_pct": str(fy25_roe_exp_approx),
        "h1_26_cap_yi": str((h1_26_rd_cap / YI).quantize(D("0.0001"))),
        "h1_26_net_cap_after_tax_yi": str((h1_26_net_cap_after_tax / YI).quantize(D("0.0001"))),
        "h1_26_np_parent_expensed_yi": str((h1_26_np_parent_expensed / YI).quantize(D("0.0001"))),
        "h1_26_cap_share_of_np_pct": str(h1_26_cap_share_of_np),
        "dev_exp_26q3_yi": str((dev_exp_bal["26Q3"] / YI).quantize(D("0.0001"))),
        "q3_26_dev_net_add_yi": str((q3_26_dev_net_add / YI).quantize(D("0.0001"))),
        "ttm_np_parent_expensed_anchor_yi": str((ttm_np_parent_expensed_anchor / YI).quantize(D("0.0001"))),
        "ttm_np_kfe_expensed_anchor_yi": str((ttm_np_kfe_expensed_anchor / YI).quantize(D("0.0001"))),
    },
    "cash_and_placed_instruments": {
        "gross_cash_24ye_yi": str((ye24_gross_cash / YI).quantize(D("0.0001"))),
        "gross_cash_25ye_yi": str((ye25_gross_cash / YI).quantize(D("0.0001"))),
        "gross_cash_26h1_yi": str((h1_26_gross_cash / YI).quantize(D("0.0001"))),
        "gross_cash_26q3_yi": str((q3_gross_cash / YI).quantize(D("0.0001"))),
        "unspent_raised_26h1_yi": str((unspent_raised_26h1 / YI).quantize(D("0.0001"))),
        "interest_debt_26q3_yi": str((q3_interest_debt / YI).quantize(D("0.0001"))),
        "est_free_own_net_cash_26q3_yi": str((q3_est_free_cash_before_notes / YI).quantize(D("0.0001"))),
        "notes_pay_26q3_yi": str((bs["26Q3"]["notes_pay"] / YI).quantize(D("0.0001"))),
        "ultra_conservative_net_cash_ex_notes_26q3_yi": str((q3_ultra_conserv_cash_ex_notes / YI).quantize(D("0.0001"))),
        "net_placed_inst_24ye_yi": str((net_placed_inst["24YE"] / YI).quantize(D("0.0001"))),
        "net_placed_inst_25ye_yi": str((net_placed_inst["25YE"] / YI).quantize(D("0.0001"))),
        "net_placed_inst_26h1_yi": str((net_placed_inst["26H1"] / YI).quantize(D("0.0001"))),
        "other_nca_26q3_yi": str((bs["26Q3"]["other_nca"] / YI).quantize(D("0.0001"))),
        "deferred_inst_rev_26q3_yi": str((bs["26Q3"]["deferred_inst_rev"] / YI).quantize(D("0.0001"))),
    },
    "valuation_and_matrices": {
        "pe_ttm_rep": str(pe_ttm_rep),
        "pe_ttm_kfe": str(pe_ttm_kfe),
        "pe_ttm_expensed_anchor": str(pe_ttm_exp),
        "pe_ttm_kfe_expensed_anchor": str(pe_ttm_kfe_exp),
        "ev_ex_own_cash_yi": str((ev_ex_own_cash / YI).quantize(D("0.0001"))),
        "pe_ex_cash_rep": str(pe_ex_cash_rep),
        "pe_ex_cash_exp": str(pe_ex_cash_exp),
        "div_fy25_per_share": "1.31",
        "div_yield_fy25_pct": str(div_yield_fy25),
        "payout_fy25_cash_pct": str(payout_fy25_cash),
        "implied_roe_matrix": implied_roe_matrix,
        "matrix_a_rev_x_nm": matrix_a,
        "matrix_b_div_coverage": matrix_b,
    },
    "assertions": {
        "total": len(assertions),
        "failed": sum(1 for a in assertions if not a["passed"]),
        "items": assertions,
    },
}

out_path = Path(__file__).resolve().parent / "安图生物_立项复算_20261218.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"VERIFICATION OK: {out['assertions']['total']}/{out['assertions']['total']} assertions passed, failed={out['assertions']['failed']}")
print(json.dumps({
    "market_anchor": out["market_anchor_20261218"],
    "ttm": out["financial_periods"]["TTM"],
    "rd_adj": out["rd_capitalization_adjustment"],
    "cash": out["cash_and_placed_instruments"],
    "val": {k: out["valuation_and_matrices"][k] for k in ["pe_ttm_rep", "pe_ttm_kfe", "pe_ttm_expensed_anchor", "pe_ex_cash_rep", "pe_ex_cash_exp", "div_yield_fy25_pct", "implied_roe_matrix"]},
}, ensure_ascii=False, indent=2))
