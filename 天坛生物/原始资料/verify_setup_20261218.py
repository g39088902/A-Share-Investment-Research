#!/usr/bin/env python3
"""
天坛生物（600161.SH）立项阶段 28 位 Decimal 零残差复算脚本。
基准截面：2026-12-18 全日收盘（11.11 元/股，1,977,371,446 股，零库存股）。
严守四组口径隔离：合并 vs 归母（蓉生 74.005% 权益漏斗）、账面货币资金 vs 专款/财务公司隔离、
表观采浆增长 vs 存货/应收/增值税换挡、账面净资产 vs 商誉/开发支出/在建转固折旧约束。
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
close_price = D("11.11")
total_shares = D("1977371446")
treasury_shares = D("0")
market_cap = (close_price * total_shares).quantize(D("0.01"))
market_cap_yi = (market_cap / YI).quantize(D("0.0001"))

high_52w = D("17.43")  # 2026-01-13 前复权高点
low_52w = D("10.88")   # 2026-11-27 前复权低点
rebound_from_low_pct = ((close_price / low_52w - D("1")) * D("100")).quantize(D("0.01"))
drawdown_from_high_pct = ((close_price / high_52w - D("1")) * D("100")).quantize(D("0.01"))

equity_26q3 = D("11871344289.95")
minority_equity_26q3 = D("3673742249.56")
total_equity_26q3 = D("15545086539.51")
check("26Q3 归母+少数 == 总权益", equity_26q3 + minority_equity_26q3, total_equity_26q3)

bvps_26q3 = (equity_26q3 / total_shares).quantize(D("0.0001"))
pb_26q3 = (close_price / bvps_26q3).quantize(D("0.0001"))
check("市值/归母净资产 == PB", (market_cap / equity_26q3).quantize(D("0.0001")), pb_26q3, D("0.0002"))

# =====================================================================
# 2. 历年、半年度、前三季度及单季主表数据（精确元）
# =====================================================================
pl = {
    "FY23": {
        "rev": D("5180441799.76"), "cost": D("2550720565.86"),
        "tax_surch": D("48639863.94"), "s_exp": D("270516563.02"),
        "m_exp": D("469461905.96"), "rd_exp": D("139949764.24"),
        "fin_exp": D("-49525032.20"),
        "op_profit": D("1804994565.17"), "ebt": D("1798598439.65"),
        "tax": D("289139647.24"), "np_total": D("1509458792.41"),
        "np_parent": D("1109888597.22"), "minority_np": D("399570195.19"),
        "np_kfe": D("1104302920.41"),
        "ocf": D("2393576031.26"), "capex": D("1077540017.32"),
        "minority_div": D("28209657.18"),
    },
    "FY24": {
        "rev": D("6031865460.16"), "cost": D("2732440125.66"),
        "tax_surch": D("60953820.06"), "s_exp": D("133389253.72"),
        "m_exp": D("481024899.62"), "rd_exp": D("142786644.46"),
        "fin_exp": D("-32913962.10"),
        "op_profit": D("2557785310.27"), "ebt": D("2547217502.79"),
        "tax": D("434952986.44"), "np_total": D("2112264516.35"),
        "np_parent": D("1549164832.24"), "minority_np": D("563099684.11"),
        "np_kfe": D("1518650457.88"),
        "ocf": D("819780705.09"), "capex": D("1067411262.82"),
        "minority_div": D("105360198.39"),
        "rd_exp_note": D("124120863.87"), "rd_cap": D("192404726.86"),
        "rd_dev_to_pl": D("18665780.59"),
    },
    "FY25": {
        "rev": D("6168036314.63"), "cost": D("3463231712.76"),
        "tax_surch": D("73398596.62"), "s_exp": D("124903052.79"),
        "m_exp": D("496043575.85"), "rd_exp": D("159993236.22"),
        "fin_exp": D("-2060925.16"),
        "op_profit": D("1837307995.59"), "ebt": D("1822723792.40"),
        "tax": D("332841612.70"), "np_total": D("1489882179.70"),
        "np_parent": D("1090837981.20"), "minority_np": D("399044198.50"),
        "np_kfe": D("1076327393.28"),
        "ocf": D("338746658.63"), "capex": D("605531434.31"),
        "minority_div": D("212269503.11"),
        "rd_exp_note": D("144295980.21"), "rd_cap": D("206065395.38"),
        "rd_dev_to_pl": D("15697256.01"),
    },
    "25H1": {
        "rev": D("3110392965.34"), "cost": D("1698258337.49"),
        "tax_surch": D("31863323.00"), "s_exp": D("60356476.12"),
        "m_exp": D("232973894.35"), "rd_exp": D("56936180.12"),
        "fin_exp": D("-911899.70"),
        "op_profit": D("1041961680.23"), "ebt": D("1038370155.27"),
        "tax": D("172570069.13"), "np_total": D("865800086.14"),
        "np_parent": D("632562146.10"), "minority_np": D("233237940.04"),
        "np_kfe": D("618015305.40"),
        "ocf": D("-201904550.12"), "capex": D("325460519.56"),
        "minority_div": D("107143523.23"),
        "rd_exp_note": D("56936180.12"), "rd_cap": D("86908741.36"),
    },
    "9M25": {
        "rev": D("4465071868.98"), "cost": D("2508783669.51"),
        "tax_surch": D("50489295.10"), "s_exp": D("90082081.48"),
        "m_exp": D("358242659.95"), "rd_exp": D("103154562.83"),
        "fin_exp": D("58624.05"),
        "op_profit": D("1354283536.85"), "ebt": D("1347397281.36"),
        "tax": D("226940153.37"), "np_total": D("1120457127.99"),
        "np_parent": D("818686340.45"), "minority_np": D("301770787.54"),
        "np_kfe": D("802892461.06"),
        "ocf": D("116895028.07"), "capex": D("450530338.98"),
        "minority_div": D("212269503.11"),
    },
    "26Q1": {
        "rev": D("1141703634.53"), "cost": D("746775616.89"),
        "tax_surch": D("23503986.18"), "s_exp": D("21747340.81"),
        "m_exp": D("117660990.19"), "rd_exp": D("39185592.87"),
        "fin_exp": D("370158.97"),
        "op_profit": D("223388690.74"), "ebt": D("223217439.74"),
        "tax": D("44124181.08"), "np_total": D("179093258.66"),
        "np_parent": D("125866043.47"), "minority_np": D("53227215.19"),
        "np_kfe": D("113354599.51"),
        "ocf": D("-15508196.03"), "capex": D("187146547.77"),
        "minority_div": D("0.00"),
    },
    "26H1": {
        "rev": D("2595368216.39"), "cost": D("1661218056.00"),
        "tax_surch": D("53646027.82"), "s_exp": D("52515185.84"),
        "m_exp": D("243958233.45"), "rd_exp": D("71918610.55"),
        "fin_exp": D("651337.82"),
        "op_profit": D("522110927.39"), "ebt": D("520850668.28"),
        "tax": D("106286788.36"), "np_total": D("414563879.92"),
        "np_parent": D("298910184.66"), "minority_np": D("115653695.26"),
        "np_kfe": D("284814193.44"),
        "ocf": D("289356515.18"), "capex": D("341623365.70"),
        "minority_div": D("25990000.00"),
        "rd_exp_note": D("71918610.55"), "rd_cap": D("79641591.15"),
    },
    "9M26": {
        "rev": D("3852097635.83"), "cost": D("2491465969.61"),
        "tax_surch": D("76179464.56"), "s_exp": D("89884624.20"),
        "m_exp": D("371340702.64"), "rd_exp": D("85802112.69"),
        "fin_exp": D("932449.80"),
        "op_profit": D("754798111.92"), "ebt": D("750536000.78"),
        "tax": D("156670085.63"), "np_total": D("593865915.15"),
        "np_parent": D("427985328.95"), "minority_np": D("165880586.20"),
        "np_kfe": D("415352356.39"),
        "ocf": D("410164116.02"), "capex": D("464407581.43"),
        "minority_div": D("72874397.64"),
    },
}

# 校验每期 归母+少数 == 合并净利润
for k, v in pl.items():
    check(f"{k} 归母+少数==合并净利", v["np_parent"] + v["minority_np"], v["np_total"])

# 校验 FY24/FY25 附注研发费用与利润表研发费用闭合
check("FY24 附注费用化+转损益 == 利润表研发费用", pl["FY24"]["rd_exp_note"] + pl["FY24"]["rd_dev_to_pl"], pl["FY24"]["rd_exp"])
check("FY25 附注费用化+转损益 == 利润表研发费用", pl["FY25"]["rd_exp_note"] + pl["FY25"]["rd_dev_to_pl"], pl["FY25"]["rd_exp"])

# 校验 2025 分季度合计数与 FY25 闭合（25AR P.6）
q25_rev = [D("1317766404.91"), D("1792626560.43"), D("1354678903.64"), D("1702964445.65")]
q25_np = [D("244145675.45"), D("388416470.65"), D("186124194.35"), D("272151640.75")]
q25_kfe = [D("239155852.86"), D("378859452.54"), D("184877155.66"), D("273434932.22")]
q25_ocf = [D("-301639713.20"), D("99735163.08"), D("318799578.19"), D("221851630.56")]
check("25Q1+Q2 == 25H1 营收", q25_rev[0] + q25_rev[1], pl["25H1"]["rev"])
check("25Q1+Q2+Q3 == 9M25 营收", sum(q25_rev[:3]), pl["9M25"]["rev"])
check("25Q1..Q4 == FY25 营收", sum(q25_rev), pl["FY25"]["rev"])
check("25Q1..Q4 == FY25 归母净利", sum(q25_np), pl["FY25"]["np_parent"])
check("25Q1..Q4 == FY25 扣非净利", sum(q25_kfe), pl["FY25"]["np_kfe"])
check("25Q1..Q4 == FY25 OCF", sum(q25_ocf), pl["FY25"]["ocf"])

# TTM（26Q3）= FY25 + 9M26 - 9M25
ttm = {}
for field in ["rev", "cost", "tax_surch", "s_exp", "m_exp", "rd_exp", "fin_exp",
              "op_profit", "ebt", "tax", "np_total", "np_parent", "minority_np", "np_kfe",
              "ocf", "capex", "minority_div"]:
    ttm[field] = pl["FY25"][field] + pl["9M26"][field] - pl["9M25"][field]
check("TTM 归母+少数==合并净利", ttm["np_parent"] + ttm["minority_np"], ttm["np_total"])
pl["TTM"] = ttm

# 倒算 26Q2 与 26Q3 单季，及 25Q3/25Q4 单季毛利率对比
q26_1 = pl["26Q1"]
q26_2 = {f: pl["26H1"][f] - pl["26Q1"][f] for f in ["rev", "cost", "tax_surch", "s_exp", "m_exp", "rd_exp", "fin_exp", "op_profit", "ebt", "np_total", "np_parent", "minority_np", "np_kfe", "ocf", "capex"]}
q26_3 = {f: pl["9M26"][f] - pl["26H1"][f] for f in ["rev", "cost", "tax_surch", "s_exp", "m_exp", "rd_exp", "fin_exp", "op_profit", "ebt", "np_total", "np_parent", "minority_np", "np_kfe", "ocf", "capex"]}
check("26Q3 单季营收校验 26Q3季报", q26_3["rev"], D("1256729419.44"))
check("26Q3 单季归母校验 26Q3季报", q26_3["np_parent"], D("129075144.29"))
check("26Q3 单季扣非校验 26Q3季报", q26_3["np_kfe"], D("130538162.95"))

cost_25q3 = pl["9M25"]["cost"] - pl["25H1"]["cost"]
cost_25q4 = pl["FY25"]["cost"] - pl["9M25"]["cost"]
gm_25q3 = ((q25_rev[2] - cost_25q3) / q25_rev[2] * D("100")).quantize(D("0.01"))
gm_25q4 = ((q25_rev[3] - cost_25q4) / q25_rev[3] * D("100")).quantize(D("0.01"))
gm_26q1 = ((q26_1["rev"] - q26_1["cost"]) / q26_1["rev"] * D("100")).quantize(D("0.01"))
gm_26q2 = ((q26_2["rev"] - q26_2["cost"]) / q26_2["rev"] * D("100")).quantize(D("0.01"))
gm_26q3 = ((q26_3["rev"] - q26_3["cost"]) / q26_3["rev"] * D("100")).quantize(D("0.01"))

periods_summary = {}
for pname in ["FY23", "FY24", "FY25", "25H1", "9M25", "26H1", "9M26", "TTM"]:
    d = pl[pname]
    gm = ((d["rev"] - d["cost"]) / d["rev"] * D("100")).quantize(D("0.01"))
    minority_share = (d["minority_np"] / d["np_total"] * D("100")).quantize(D("0.01"))
    tax_rate = (d["tax"] / d["ebt"] * D("100")).quantize(D("0.01"))
    ocf_to_np_total = (d["ocf"] / d["np_total"]).quantize(D("0.01"))
    ocf_to_np_parent = (d["ocf"] / d["np_parent"]).quantize(D("0.01"))
    fcf = d["ocf"] - d["capex"]
    periods_summary[pname] = {
        "rev_yi": str((d["rev"] / YI).quantize(D("0.0001"))),
        "cost_yi": str((d["cost"] / YI).quantize(D("0.0001"))),
        "gm_pct": str(gm),
        "tax_surch_yi": str((d["tax_surch"] / YI).quantize(D("0.0001"))),
        "rd_exp_yi": str((d["rd_exp"] / YI).quantize(D("0.0001"))),
        "np_total_yi": str((d["np_total"] / YI).quantize(D("0.0001"))),
        "np_parent_yi": str((d["np_parent"] / YI).quantize(D("0.0001"))),
        "minority_np_yi": str((d["minority_np"] / YI).quantize(D("0.0001"))),
        "minority_share_pct": str(minority_share),
        "np_kfe_yi": str((d["np_kfe"] / YI).quantize(D("0.0001"))),
        "eff_tax_rate_pct": str(tax_rate),
        "ocf_yi": str((d["ocf"] / YI).quantize(D("0.0001"))),
        "capex_yi": str((d["capex"] / YI).quantize(D("0.0001"))),
        "fcf_simple_yi": str((fcf / YI).quantize(D("0.0001"))),
        "ocf_to_np_total": str(ocf_to_np_total),
        "ocf_to_np_parent": str(ocf_to_np_parent),
        "minority_div_yi": str((d["minority_div"] / YI).quantize(D("0.0001"))),
    }

# =====================================================================
# 3. 资产负债表分层现金、财务公司集中度、应收/存货/商誉/开发支出与主体隔离
# =====================================================================
bs = {
    "24YE": {
        "cash": D("2685655918.86"),
        "cash_equiv": D("1422920905.04"),
        "cash_fin_co": D("1622446572.71"),
        "parent_cash": D("1370134372.61"),
        "notes_rec": D("910012824.43"),
        "ar": D("203000923.47"),
        "rec_fin": D("7700000.00"),
        "inv": D("3869072356.24"),
        "inv_fg": D("469451034.81"),
        "fa": D("3307444385.66"),
        "cip": D("2478417197.40"),
        "dev_exp": D("390748316.33"),
        "goodwill": D("572146931.49"),
        "st_debt": D("0.00"),
        "due_1y": D("8964281.55"),
        "lease": D("44855346.91"),
        "notes_pay": D("5563305.32"),
        "equity_parent": D("11138704354.81"),
        "minority_equity": D("3394494225.81"),
        "parent_undist": D("266200866.49"),
    },
    "25YE": {
        "cash": D("1991007764.40"),
        "cash_equiv": D("1443597800.41"),
        "cash_fin_co": D("1713057118.53"),
        "parent_cash": D("1043039027.43"),
        "notes_rec": D("370323759.97"),
        "ar": D("1386287663.61"),
        "rec_fin": D("445266821.24"),
        "inv": D("4022107437.20"),
        "inv_fg": D("752331850.45"),
        "fa": D("3635343038.14"),
        "cip": D("2176521730.22"),
        "dev_exp": D("560601395.07"),
        "goodwill": D("572146931.49"),
        "st_debt": D("77115646.00"),
        "due_1y": D("15692515.75"),
        "lease": D("68007056.60"),
        "notes_pay": D("0.00"),
        "equity_parent": D("11735167115.14"),
        "minority_equity": D("3581078620.57"),
        "parent_undist": D("250731534.93"),
    },
    "26H1": {
        "cash": D("2167784176.58"),
        "cash_equiv": D("1341930897.14"),
        "cash_fin_co": D("2015182807.50"),
        "parent_cash": D("1455402681.06"),
        "notes_rec": D("273026536.98"),
        "ar": D("1545701029.28"),
        "rec_fin": D("542393700.90"),
        "inv": D("4127206795.45"),
        "inv_fg": D("1057301232.88"),
        "fa": D("3495731428.94"),
        "cip": D("2286986645.39"),
        "dev_exp": D("545459138.19"),
        "goodwill": D("572146931.49"),
        "st_debt": D("69802108.74"),
        "due_1y": D("14669156.68"),
        "lease": D("67736763.90"),
        "notes_pay": D("0.00"),
        "equity_parent": D("11940006290.26"),
        "minority_equity": D("3631744815.83"),
        "parent_undist": D("312645686.82"),
    },
    "26Q3": {
        "cash": D("1901372035.41"),
        "cash_equiv": D("1372852284.52"),
        "cash_fin_co": D("1678063800.00"),  # 2026-12-15 公告 167,806.38 万元
        "parent_cash": D("1107351993.25"),
        "notes_rec": D("235229469.69"),
        "ar": D("1476881371.81"),
        "rec_fin": D("513553867.51"),
        "inv": D("4256116010.24"),
        "fa": D("3451153711.45"),
        "cip": D("2294710960.48"),
        "dev_exp": D("587289836.93"),
        "goodwill": D("572146931.49"),
        "st_debt": D("558210.00"),
        "due_1y": D("15903019.24"),
        "lease": D("62787161.62"),
        "notes_pay": D("0.00"),
        "equity_parent": D("11871344289.95"),
        "minority_equity": D("3673742249.56"),
        "parent_undist": D("95608570.21"),
        "parent_due_1y": D("3572046.85"),
        "parent_lease": D("12450533.18"),
    },
}

# 26H1 受限资金严格校验
restr_26h1 = D("820374461.02") + D("460877.09") + D("643641.33") + D("119300.00") + D("4255000.00")
check("26H1 货币资金 - 受限定期/保证金 == 期末现金等价物", bs["26H1"]["cash"] - restr_26h1, bs["26H1"]["cash_equiv"])

# 未用募集资金余额（26H1 募集资金专项报告 P.2：11,796.49 万元）
unspent_raised_26h1 = D("117964900.00")

# 分层现金与财务公司占比
cash_metrics = {}
for p in ["24YE", "25YE", "26H1", "26Q3"]:
    b = bs[p]
    debt = b["st_debt"] + b["due_1y"] + b["lease"]
    restr = b["cash"] - b["cash_equiv"]
    fin_ratio = (b["cash_fin_co"] / b["cash"] * D("100")).quantize(D("0.01"))
    rec_total = b["notes_rec"] + b["ar"] + b["rec_fin"]
    net_cash_consol = b["cash"] - debt - unspent_raised_26h1
    free_liquid_cash = b["cash_equiv"] - debt - unspent_raised_26h1
    cash_metrics[p] = {
        "cash_yi": str((b["cash"] / YI).quantize(D("0.0001"))),
        "cash_equiv_yi": str((b["cash_equiv"] / YI).quantize(D("0.0001"))),
        "restricted_diff_yi": str((restr / YI).quantize(D("0.0001"))),
        "fin_co_deposit_yi": str((b["cash_fin_co"] / YI).quantize(D("0.0001"))),
        "fin_co_share_pct": str(fin_ratio),
        "parent_cash_yi": str((b["parent_cash"] / YI).quantize(D("0.0001"))),
        "interest_debt_yi": str((debt / YI).quantize(D("0.0001"))),
        "rec_total_yi": str((rec_total / YI).quantize(D("0.0001"))),
        "inv_yi": str((b["inv"] / YI).quantize(D("0.0001"))),
        "cip_yi": str((b["cip"] / YI).quantize(D("0.0001"))),
        "dev_exp_yi": str((b["dev_exp"] / YI).quantize(D("0.0001"))),
        "net_cash_consol_ex_raised_yi": str((net_cash_consol / YI).quantize(D("0.0001"))),
        "free_liquid_cash_ex_raised_yi": str((free_liquid_cash / YI).quantize(D("0.0001"))),
    }

# 26Q3 归母权益穿透净现金（母公司 100% + 成都蓉生等子公司按 74.005% 权益穿透）
rongsheng_share = D("0.74005")
b_q3 = bs["26Q3"]
q3_total_debt = b_q3["st_debt"] + b_q3["due_1y"] + b_q3["lease"]
q3_parent_debt = b_q3["parent_due_1y"] + b_q3["parent_lease"]
q3_sub_debt = q3_total_debt - q3_parent_debt
q3_sub_cash = b_q3["cash"] - b_q3["parent_cash"]
q3_parent_net_ex_raised = b_q3["parent_cash"] - q3_parent_debt - unspent_raised_26h1
q3_sub_net = q3_sub_cash - q3_sub_debt
q3_attr_net_cash = q3_parent_net_ex_raised + q3_sub_net * rongsheng_share
q3_consol_net_cash = b_q3["cash"] - q3_total_debt - unspent_raised_26h1

# 26Q3 存货与商誉占归母净资产比重
inv_to_rev_ttm_pct = (b_q3["inv"] / ttm["rev"] * D("100")).quantize(D("0.01"))
dio_ttm_days = (b_q3["inv"] / ttm["cost"] * D("365")).quantize(D("0.1"))
rec_to_rev_ttm_pct = ((b_q3["notes_rec"] + b_q3["ar"] + b_q3["rec_fin"]) / ttm["rev"] * D("100")).quantize(D("0.01"))
goodwill_to_eq_pct = (b_q3["goodwill"] / equity_26q3 * D("100")).quantize(D("0.01"))
dev_exp_to_eq_pct = (b_q3["dev_exp"] / equity_26q3 * D("100")).quantize(D("0.01"))

# =====================================================================
# 4. 分红与采浆/产品结构核对
# =====================================================================
div_2024_final = D("197737144.60")   # 0.10 * 1,977,371,446
div_2025_interim = D("296605716.90") # 0.15 * 1,977,371,446
div_2025_final = D("98868572.30")    # 0.05 * 1,977,371,446
div_2026_interim = D("197737144.60") # 0.10 * 1,977,371,446
div_fy25_total = div_2025_interim + div_2025_final
div_ttm_implemented = div_2025_final + div_2026_interim

check("2024年度派现 == 0.10*股本", D("0.10") * total_shares, div_2024_final)
check("2025中期派现 == 0.15*股本", D("0.15") * total_shares, div_2025_interim)
check("2025年度末期派现 == 0.05*股本", D("0.05") * total_shares, div_2025_final)
check("FY25 合计派现 == 0.20*股本", D("0.20") * total_shares, div_fy25_total)
check("FY25 派现占归母净利 == 36.25%", (div_fy25_total / pl["FY25"]["np_parent"] * D("100")).quantize(D("0.01")), D("36.25"))
check("26H1 中期派现占26H1归母 == 66.15%", (div_2026_interim / pl["26H1"]["np_parent"] * D("100")).quantize(D("0.01")), D("66.15"))

div_yield_fy25 = (D("0.20") / close_price * D("100")).quantize(D("0.01"))
div_yield_ttm = (D("0.15") / close_price * D("100")).quantize(D("0.01"))

# 采浆量（吨）
plasma_fy24 = D("2781")
plasma_fy25 = D("2801")
plasma_25h1 = D("1361")
plasma_26h1 = D("1453")
plasma_26h1_yoy = ((plasma_26h1 / plasma_25h1 - D("1")) * D("100")).quantize(D("0.01"))
# 估算 TTM 采浆参考值（FY25 + 26H1 - 25H1 = 2,893 吨，标注为条件测算）
plasma_ttm_est = plasma_fy25 + plasma_26h1 - plasma_25h1

# =====================================================================
# 5. 现价估值基准与两组条件反推矩阵
# =====================================================================
pe_ttm_rep = (market_cap / ttm["np_parent"]).quantize(D("0.01"))
pe_ttm_kfe = (market_cap / ttm["np_kfe"]).quantize(D("0.01"))
pe_fy25_rep = (market_cap / pl["FY25"]["np_parent"]).quantize(D("0.01"))
pe_fy24_rep = (market_cap / pl["FY24"]["np_parent"]).quantize(D("0.01"))

ev_consol_cash = market_cap - q3_consol_net_cash
ev_attr_cash = market_cap - q3_attr_net_cash
pe_ex_cash_consol = (ev_consol_cash / ttm["np_parent"]).quantize(D("0.01"))
pe_ex_cash_attr = (ev_attr_cash / ttm["np_parent"]).quantize(D("0.01"))

# 吨浆市值（万元/吨）：总市值 & 扣归母穿透净现金 EV
mcap_per_ton_fy25 = (market_cap / WAN / plasma_fy25).quantize(D("0.01"))
ev_per_ton_fy25_attr_cash = (ev_attr_cash / WAN / plasma_fy25).quantize(D("0.01"))
# 权益口径吨浆（按成都蓉生 74.005% 权益折算）
attr_tons_fy25 = plasma_fy25 * rongsheng_share
mcap_per_attr_ton_fy25 = (market_cap / WAN / attr_tons_fy25).quantize(D("0.01"))
ev_per_attr_ton_fy25 = (ev_attr_cash / WAN / attr_tons_fy25).quantize(D("0.01"))

# PB 隐含永续 ROE：ROE = PB * (Ke - g) + g
implied_roe_matrix = {}
for ke_str in ["0.08", "0.09", "0.10"]:
    ke = D(ke_str)
    for g_str in ["0.00", "0.03"]:
        g = D(g_str)
        roe_imp = (pb_26q3 * (ke - g) + g) * D("100")
        implied_roe_matrix[f"Ke={ke_str}_g={g_str}"] = str(roe_imp.quantize(D("0.01")))

# 矩阵 A：未来常态采浆规模（吨） × 单吨血浆归母净利润（万元/吨）隐含 PE 与 Ex-Cash PE
ev_attr_yi = ev_attr_cash / YI
matrix_a = []
for tons_s in ["2800", "3100", "3500", "4000"]:
    row = {"plasma_tons": tons_s, "cells": {}}
    for profit_per_ton_wan_s in ["25", "35", "45", "55"]:
        np_yi = (D(tons_s) * D(profit_per_ton_wan_s) * WAN) / YI
        pe_m = (market_cap_yi / np_yi).quantize(D("0.01"))
        pe_ex_m = (ev_attr_yi / np_yi).quantize(D("0.01"))
        row["cells"][f"p_{profit_per_ton_wan_s}w"] = {
            "np_yi": str(np_yi.quantize(D("0.01"))),
            "pe": str(pe_m),
            "ex_cash_pe": str(pe_ex_m),
        }
    matrix_a.append(row)

# 矩阵 B：VAT 切换后 常态营收（亿元） × 综合毛利率（%） 归母净利润与 PE / ROE 敏感度矩阵
# 固定参数锚定 TTM 实绩结构：
# TTM 非营业成本期间费用及税金净拖累 = tax_surch + s_exp + m_exp + rd_exp + fin_exp - (op_profit - (rev - cost - tax_surch - s_exp - m_exp - rd_exp - fin_exp))
# 直接计算 TTM 非毛利净营业拖累 = (rev - cost) - ebt
ttm_gp = ttm["rev"] - ttm["cost"]
ttm_non_gp_drag = ttm_gp - ttm["ebt"]  # 含三费、研发、税金及附加、减值、其他收益、投资收益等净拖累
ttm_tax_rate = ttm["tax"] / ttm["ebt"]
ttm_parent_share = ttm["np_parent"] / ttm["np_total"]
ttm_non_gp_drag_yi = ttm_non_gp_drag / YI
eq_26q3_yi = equity_26q3 / YI

matrix_b = []
for rev_s in ["52.0", "56.0", "62.0", "68.0"]:
    row = {"rev_yi": rev_s, "cells": {}}
    for gm_s in ["0.34", "0.38", "0.44", "0.50"]:
        gp_yi = D(rev_s) * D(gm_s)
        ebt_yi = gp_yi - ttm_non_gp_drag_yi
        np_total_yi = ebt_yi * (D("1") - ttm_tax_rate)
        np_parent_yi = np_total_yi * ttm_parent_share
        pe_m = (market_cap_yi / np_parent_yi).quantize(D("0.01"))
        roe_m = (np_parent_yi / eq_26q3_yi * D("100")).quantize(D("0.01"))
        row["cells"][f"gm_{int(D(gm_s)*100)}pct"] = {
            "np_parent_yi": str(np_parent_yi.quantize(D("0.01"))),
            "pe": str(pe_m),
            "roe_on_26q3_pct": str(roe_m),
        }
    matrix_b.append(row)

check_true("all checks completed", len(assertions) >= 20, f"count={len(assertions)}")

out = {
    "meta": {
        "company": "天坛生物",
        "code": "600161.SH",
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
        "minority_equity_26q3_yi": str((minority_equity_26q3 / YI).quantize(D("0.0001"))),
        "bvps_26q3": str(bvps_26q3),
        "pb_26q3": str(pb_26q3),
    },
    "financial_periods": periods_summary,
    "quarterly_bridge": {
        "25Q1": {"rev_yi": str((q25_rev[0]/YI).quantize(D("0.0001"))), "np_parent_yi": str((q25_np[0]/YI).quantize(D("0.0001"))), "ocf_yi": str((q25_ocf[0]/YI).quantize(D("0.0001")))},
        "25Q2": {"rev_yi": str((q25_rev[1]/YI).quantize(D("0.0001"))), "np_parent_yi": str((q25_np[1]/YI).quantize(D("0.0001"))), "ocf_yi": str((q25_ocf[1]/YI).quantize(D("0.0001")))},
        "25Q3": {"rev_yi": str((q25_rev[2]/YI).quantize(D("0.0001"))), "np_parent_yi": str((q25_np[2]/YI).quantize(D("0.0001"))), "ocf_yi": str((q25_ocf[2]/YI).quantize(D("0.0001"))), "gm_pct": str(gm_25q3)},
        "25Q4": {"rev_yi": str((q25_rev[3]/YI).quantize(D("0.0001"))), "np_parent_yi": str((q25_np[3]/YI).quantize(D("0.0001"))), "ocf_yi": str((q25_ocf[3]/YI).quantize(D("0.0001"))), "gm_pct": str(gm_25q4)},
        "26Q1": {"rev_yi": str((q26_1["rev"]/YI).quantize(D("0.0001"))), "np_parent_yi": str((q26_1["np_parent"]/YI).quantize(D("0.0001"))), "ocf_yi": str((q26_1["ocf"]/YI).quantize(D("0.0001"))), "gm_pct": str(gm_26q1)},
        "26Q2": {"rev_yi": str((q26_2["rev"]/YI).quantize(D("0.0001"))), "np_parent_yi": str((q26_2["np_parent"]/YI).quantize(D("0.0001"))), "ocf_yi": str((q26_2["ocf"]/YI).quantize(D("0.0001"))), "gm_pct": str(gm_26q2)},
        "26Q3": {"rev_yi": str((q26_3["rev"]/YI).quantize(D("0.0001"))), "np_parent_yi": str((q26_3["np_parent"]/YI).quantize(D("0.0001"))), "ocf_yi": str((q26_3["ocf"]/YI).quantize(D("0.0001"))), "gm_pct": str(gm_26q3)},
    },
    "cash_and_balance_sheet": {
        "by_period": cash_metrics,
        "q3_consol_net_cash_yi": str((q3_consol_net_cash / YI).quantize(D("0.0001"))),
        "q3_attr_net_cash_yi": str((q3_attr_net_cash / YI).quantize(D("0.0001"))),
        "q3_parent_undist_profit_yi": str((b_q3["parent_undist"] / YI).quantize(D("0.0001"))),
        "q3_inv_to_ttm_rev_pct": str(inv_to_rev_ttm_pct),
        "q3_dio_ttm_days": str(dio_ttm_days),
        "q3_rec_to_ttm_rev_pct": str(rec_to_rev_ttm_pct),
        "q3_goodwill_to_eq_pct": str(goodwill_to_eq_pct),
        "q3_dev_exp_to_eq_pct": str(dev_exp_to_eq_pct),
    },
    "plasma_and_dividends": {
        "plasma_fy24_t": str(plasma_fy24),
        "plasma_fy25_t": str(plasma_fy25),
        "plasma_25h1_t": str(plasma_25h1),
        "plasma_26h1_t": str(plasma_26h1),
        "plasma_26h1_yoy_pct": str(plasma_26h1_yoy),
        "plasma_ttm_est_t": str(plasma_ttm_est),
        "div_fy25_yi": str((div_fy25_total / YI).quantize(D("0.0001"))),
        "div_ttm_impl_yi": str((div_ttm_implemented / YI).quantize(D("0.0001"))),
        "div_yield_fy25_pct": str(div_yield_fy25),
        "div_yield_ttm_pct": str(div_yield_ttm),
    },
    "valuation_and_matrices": {
        "pe_ttm_rep": str(pe_ttm_rep),
        "pe_ttm_kfe": str(pe_ttm_kfe),
        "pe_fy25_rep": str(pe_fy25_rep),
        "pe_fy24_rep": str(pe_fy24_rep),
        "ev_consol_cash_yi": str((ev_consol_cash / YI).quantize(D("0.0001"))),
        "ev_attr_cash_yi": str((ev_attr_cash / YI).quantize(D("0.0001"))),
        "pe_ex_cash_consol": str(pe_ex_cash_consol),
        "pe_ex_cash_attr": str(pe_ex_cash_attr),
        "mcap_per_ton_fy25_wan": str(mcap_per_ton_fy25),
        "ev_per_ton_fy25_attr_cash_wan": str(ev_per_ton_fy25_attr_cash),
        "mcap_per_attr_ton_fy25_wan": str(mcap_per_attr_ton_fy25),
        "ev_per_attr_ton_fy25_wan": str(ev_per_attr_ton_fy25),
        "implied_roe_matrix": implied_roe_matrix,
        "ttm_model_anchors": {
            "ttm_non_gp_drag_yi": str(ttm_non_gp_drag_yi.quantize(D("0.0001"))),
            "ttm_eff_tax_rate_pct": str((ttm_tax_rate * D("100")).quantize(D("0.01"))),
            "ttm_parent_profit_share_pct": str((ttm_parent_share * D("100")).quantize(D("0.01"))),
        },
        "matrix_a_tons_x_profit": matrix_a,
        "matrix_b_rev_x_gm": matrix_b,
    },
    "assertions": {
        "total": len(assertions),
        "failed": sum(1 for a in assertions if not a["passed"]),
        "items": assertions,
    },
}

out_path = Path(__file__).resolve().parent / "天坛生物_立项复算_20261218.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"VERIFICATION OK: {out['assertions']['total']}/{out['assertions']['total']} assertions passed, failed={out['assertions']['failed']}")
print(json.dumps({
    "market": out["market_anchor_20261218"],
    "ttm": out["financial_periods"]["TTM"],
    "quarters": out["quarterly_bridge"],
    "cash": {k: out["cash_and_balance_sheet"][k] for k in ["q3_consol_net_cash_yi", "q3_attr_net_cash_yi", "q3_parent_undist_profit_yi", "q3_dio_ttm_days", "q3_rec_to_ttm_rev_pct", "q3_goodwill_to_eq_pct", "q3_dev_exp_to_eq_pct"]},
    "val": {k: out["valuation_and_matrices"][k] for k in ["pe_ttm_rep", "pe_ttm_kfe", "pe_ex_cash_attr", "mcap_per_ton_fy25_wan", "mcap_per_attr_ton_fy25_wan", "ev_per_attr_ton_fy25_wan", "implied_roe_matrix", "ttm_model_anchors"]},
}, ensure_ascii=False, indent=2))
