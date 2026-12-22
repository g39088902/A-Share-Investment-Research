#!/usr/bin/env python3
"""
安图生物（603658.SH）第 1 章 28 位 Decimal 零残差复算与硬断言脚本。
主题：业务全景地图、化学发光/流水线基本盘与国内集采后“量价/毛利率”真相。
基准截面：2026-12-18 收盘 40.11 元/股，571,424,768 股（零库存股）。
所有原始金额均为人民币元（精确至分），严禁串口径或编造分领域收入拆分。
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")
HUN = D("100")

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


def q(val: Decimal, fmt: str = "0.0001") -> str:
    return str(val.quantize(D(fmt)))


def pct(num: Decimal, den: Decimal) -> Decimal:
    return (num / den * HUN).quantize(D("0.01"))


# =====================================================================
# 0. 读取立项复算 JSON 做零偏差锚定勾稽
# =====================================================================
base_dir = Path(__file__).resolve().parent
setup_json = json.loads((base_dir / "安图生物_立项复算_20261218.json").read_text(encoding="utf-8"))

close_price = D(setup_json["market_anchor_20261218"]["close_price_cny"])
total_shares = D(setup_json["market_anchor_20261218"]["total_shares"])
market_cap = (close_price * total_shares).quantize(D("0.01"))
check("立项锚：总市值 == 229.1985 亿", (market_cap / YI).quantize(D("0.0001")), D(setup_json["market_anchor_20261218"]["market_cap_yi"]), D("0.0001"))

# =====================================================================
# 1. 六年合并利润表与现金流核心序列（FY21–FY25, 25H1, 26H1, 9M25, 9M26）
#    注：FY23 同时保留 23AR 原列报 与 24AR 按解释18号重述后列报
#    （解释18号仅将保证类质保由销售费用重分类至营业成本，净利润 0 影响）
# =====================================================================
pl = {
    "FY21": {
        "rev": D("3765916988.71"), "cost": D("1525627833.34"),
        "tax_add": D("35570133.40"), "s_exp": D("629696638.42"),
        "m_exp": D("145653093.33"), "rd_exp": D("480958925.29"),
        "rd_cap": D("4995640.73"), "fin_exp": D("14588810.91"),
        "fx_loss": D("9651999.26"), "other_inc": D("49354983.41"),
        "inv_inc": D("108345741.40"), "fv_inc": D("32704.25"),
        "credit_imp": D("-14717427.49"), "asset_imp": D("-619105.52"),
        "disp_inc": D("-66425.92"), "op_profit": D("1076152024.15"),
        "non_op_inc": D("5197719.75"), "non_op_exp": D("15800516.30"),
        "ebt": D("1065549227.60"), "tax": D("85693457.74"),
        "np": D("979855769.86"), "np_parent": D("973663074.64"),
        "mi": D("6192695.22"), "np_kfe": D("956770319.76"),
        "ocf": D("1461234843.42"), "capex": D("1065843472.42"),
        "rev_share_fee": D("66501729.70"), "s_wage": D("317657847.86"),
        "s_travel": D("77817295.64"), "s_promo": D("45101751.00"),
    },
    "FY22": {
        "rev": D("4441627359.40"), "cost": D("1783656976.34"),
        "tax_add": D("46149962.81"), "s_exp": D("717835656.18"),
        "m_exp": D("164311365.18"), "rd_exp": D("568476026.60"),
        "rd_cap": D("3218760.99"), "fin_exp": D("-2041312.42"),
        "fx_loss": D("-7470461.15"), "other_inc": D("73060953.83"),
        "inv_inc": D("118585081.72"), "fv_inc": D("0.00"),
        "credit_imp": D("-22600517.32"), "asset_imp": D("-35776600.84"),
        "disp_inc": D("-125659.62"), "op_profit": D("1296381942.48"),
        "non_op_inc": D("4329621.20"), "non_op_exp": D("6996569.83"),
        "ebt": D("1293714993.85"), "tax": D("105032794.47"),
        "np": D("1188682199.38"), "np_parent": D("1167437129.39"),
        "mi": D("21245069.99"), "np_kfe": D("1119720943.73"),
        "ocf": D("1558422046.45"), "capex": D("938322991.76"),
        "rev_share_fee": D("78948790.78"), "s_wage": D("378369035.02"),
        "s_travel": D("79532832.70"), "s_promo": D("41397453.46"),
    },
    # FY23 (24AR 解释18号追溯重分类口径，与 FY24-26Q3 可比)
    "FY23": {
        "rev": D("4443655727.69"), "cost": D("1559713091.34"),
        "tax_add": D("50727338.55"), "s_exp": D("755865486.01"),
        "m_exp": D("183734754.80"), "rd_exp": D("656130426.05"),
        "rd_cap": D("0.00"), "fin_exp": D("8788415.61"),
        "fx_loss": D("-1193298.09"), "other_inc": D("62563558.61"),
        "inv_inc": D("129381351.61"), "fv_inc": D("579888.51"),
        "credit_imp": D("-22643567.95"), "asset_imp": D("-32691713.54"),
        "disp_inc": D("-137779.80"), "op_profit": D("1365747952.77"),
        "non_op_inc": D("3190228.03"), "non_op_exp": D("6394267.64"),
        "ebt": D("1362543913.16"), "tax": D("138413224.50"),
        "np": D("1224130688.66"), "np_parent": D("1217438887.27"),
        "mi": D("6691801.39"), "np_kfe": D("1185306158.13"),
        "ocf": D("1469855864.22"), "capex": D("900417794.75"),
        "rev_share_fee": D("70111339.71"), "s_wage": D("394436220.75"),
        "s_travel": D("101167384.11"), "s_promo": D("55791364.30"),
    },
    "FY24": {
        "rev": D("4471202509.22"), "cost": D("1546573971.03"),
        "tax_add": D("48316292.22"), "s_exp": D("767766504.11"),
        "m_exp": D("210881373.71"), "rd_exp": D("731932785.27"),
        "rd_cap": D("0.00"), "fin_exp": D("1679379.58"),
        "fx_loss": D("-628387.69"), "other_inc": D("105284799.74"),
        "inv_inc": D("92272195.90"), "fv_inc": D("3609780.75"),
        "credit_imp": D("-55606118.47"), "asset_imp": D("-62954217.56"),
        "disp_inc": D("-1169696.21"), "op_profit": D("1245488947.45"),
        "non_op_inc": D("62790815.15"), "non_op_exp": D("19223288.41"),
        "ebt": D("1289056474.19"), "tax": D("89823194.30"),
        "np": D("1199233279.89"), "np_parent": D("1194451909.72"),
        "mi": D("4781370.17"), "np_kfe": D("1098820497.48"),
        "ocf": D("1309282741.12"), "capex": D("664401544.30"),
        "rev_share_fee": D("38587363.77"), "s_wage": D("414320036.88"),
        "s_travel": D("106081392.61"), "s_promo": D("54350023.77"),
    },
    "FY25": {
        "rev": D("4226413277.24"), "cost": D("1452300743.96"),
        "tax_add": D("62570065.66"), "s_exp": D("850346611.64"),
        "m_exp": D("241291919.70"), "rd_exp": D("555115864.12"),
        "rd_cap": D("212468756.52"), "fin_exp": D("9392699.41"),
        "fx_loss": D("1603517.60"), "other_inc": D("89544334.04"),
        "inv_inc": D("104506851.42"), "fv_inc": D("-3495613.67"),
        "credit_imp": D("-8950967.28"), "asset_imp": D("-19708750.29"),
        "disp_inc": D("637786.38"), "op_profit": D("1217929013.35"),
        "non_op_inc": D("20022116.23"), "non_op_exp": D("15184737.02"),
        "ebt": D("1222766392.56"), "tax": D("136382170.51"),
        "np": D("1086384222.05"), "np_parent": D("1068016468.23"),
        "mi": D("18367753.82"), "np_kfe": D("998383780.15"),
        "ocf": D("1341681762.75"), "capex": D("604302271.16"),
        "rev_share_fee": D("27899884.70"), "s_wage": D("479302578.97"),
        "s_travel": D("115817579.58"), "s_promo": D("59588212.91"),
    },
    "25H1": {
        "rev": D("2060307179.95"), "cost": D("732834381.85"),
        "tax_add": D("27676624.21"), "s_exp": D("389039334.86"),
        "m_exp": D("102288423.93"), "rd_exp": D("250345849.36"),
        "rd_cap": D("99657537.87"), "fin_exp": D("4268656.24"),
        "fx_loss": D("-3459710.88"), "other_inc": D("28025398.61"),
        "inv_inc": D("67250439.05"), "fv_inc": D("-54112.42"),
        "op_profit": D("636811439.57"),
        "ebt": D("638845435.17"), "tax": D("60808445.42"),
        "np": D("578036989.75"), "np_parent": D("571001185.83"),
        "mi": D("7035803.92"), "np_kfe": D("546316646.83"),
        "ocf": D("410183925.35"), "capex": D("326499808.64"),
        "rev_share_fee": D("20510170.02"), "s_wage": D("212905623.30"),
    },
    "26H1": {
        "rev": D("2057927123.10"), "cost": D("674033046.31"),
        "tax_add": D("32626051.47"), "s_exp": D("393152546.97"),
        "m_exp": D("132340943.14"), "rd_exp": D("302352829.31"),
        "rd_cap": D("98955234.27"), "fin_exp": D("17156505.15"),
        "fx_loss": D("19637429.93"), "other_inc": D("12954305.42"),
        "inv_inc": D("29718977.45"),
        "op_profit": D("549675743.28"),
        "ebt": D("546153384.66"), "tax": D("43949283.79"),
        "np": D("502204100.87"), "np_parent": D("497124027.29"),
        "mi": D("5080073.58"), "np_kfe": D("493172493.18"),
        "ocf": D("215841961.03"), "capex": D("226813702.18"),
        "rev_share_fee": D("14564986.75"), "s_wage": D("217603364.85"),
    },
    "9M25": {
        "rev": D("3127156171.60"), "cost": D("1099754181.57"),
        "tax_add": D("43820703.41"), "s_exp": D("588929376.21"),
        "m_exp": D("163164328.70"), "rd_exp": D("392925176.19"),
        "fin_exp": D("6266494.29"), "other_inc": D("53916907.55"),
        "inv_inc": D("86016772.34"), "fv_inc": D("-2656044.42"),
        "credit_imp": D("-4405590.05"), "asset_imp": D("-12967991.55"),
        "disp_inc": D("-3315.41"), "op_profit": D("952196649.69"),
        "non_op_inc": D("18307958.53"), "non_op_exp": D("11330294.22"),
        "ebt": D("959174314.00"), "tax": D("86449225.68"),
        "np": D("872725088.32"), "np_parent": D("859515131.82"),
        "mi": D("13209956.50"), "np_kfe": D("815477646.46"),
        "ocf": D("845421813.39"), "capex": D("464971414.97"),
    },
    "9M26": {
        "rev": D("3239525111.20"), "cost": D("1018532436.42"),
        "tax_add": D("50480213.88"), "s_exp": D("608857437.38"),
        "m_exp": D("202014890.12"), "rd_exp": D("464815042.55"),
        "fin_exp": D("22960724.75"), "other_inc": D("36200677.46"),
        "inv_inc": D("39320816.22"), "fv_inc": D("1088630.62"),
        "credit_imp": D("-8657068.24"), "asset_imp": D("313557.02"),
        "disp_inc": D("3732.45"), "op_profit": D("940134711.63"),
        "non_op_inc": D("2937525.03"), "non_op_exp": D("9811370.22"),
        "ebt": D("933260866.44"), "tax": D("81722224.61"),
        "np": D("851538641.83"), "np_parent": D("847091041.28"),
        "mi": D("4447600.55"), "np_kfe": D("827852038.87"),
        "ocf": D("533696568.41"), "capex": D("354901233.65"),
    },
}

# 校验 2021–2025 + 9M25 + 9M26 合并利润表逐行加总平账
for per in ["FY21", "FY22", "FY23", "FY24", "FY25", "9M25", "9M26"]:
    d = pl[per]
    op_calc = (
        d["rev"] - d["cost"] - d["tax_add"] - d["s_exp"] - d["m_exp"] - d["rd_exp"] - d["fin_exp"]
        + d["other_inc"] + d["inv_inc"] + d["fv_inc"] + d["credit_imp"] + d["asset_imp"] + d["disp_inc"]
    )
    check(f"{per} 营业利润恒等式", op_calc, d["op_profit"])
    check(f"{per} 利润总额恒等式", d["op_profit"] + d["non_op_inc"] - d["non_op_exp"], d["ebt"])
    check(f"{per} 净利润恒等式", d["ebt"] - d["tax"], d["np"])
    check(f"{per} 归母+少数 == 净利润", d["np_parent"] + d["mi"], d["np"])

# 校验 23AR 原列报 -> 24AR 解释18号重分类（保证类质保 7,467,936.85 元）
check("23AR->24AR 解释18号营业成本重分类", D("1559713091.34") - D("1552245154.49"), D("7467936.85"))
check("23AR->24AR 解释18号销售费用重分类", D("763333422.86") - D("755865486.01"), D("7467936.85"))
# 24H1 解释18号重分类
check("24H1 解释18号营业成本重分类", D("768276556.47") - D("764394036.83"), D("3882519.64"))
check("24H1 解释18号销售费用重分类", D("368582706.27") - D("364700186.63"), D("3882519.64"))
# 9M24 解释18号重分类
check("9M24 解释18号营业成本重分类", D("1160375684.17") - D("1153825249.86"), D("6550434.31"))
check("9M24 解释18号销售费用重分类", D("551539143.37") - D("544988709.06"), D("6550434.31"))

# 校验与立项 JSON 零偏差
for per in ["FY23", "FY24", "FY25", "25H1", "9M25", "26H1", "9M26"]:
    check(f"立项勾稽 {per} 营收", (pl[per]["rev"] / YI).quantize(D("0.0001")), D(setup_json["financial_periods"][per]["rev_yi"]), D("0.0001"))
    check(f"立项勾稽 {per} 归母", (pl[per]["np_parent"] / YI).quantize(D("0.0001")), D(setup_json["financial_periods"][per]["np_parent_yi"]), D("0.0001"))
    check(f"立项勾稽 {per} OCF", (pl[per]["ocf"] / YI).quantize(D("0.0001")), D(setup_json["financial_periods"][per]["ocf_yi"]), D("0.0001"))

# TTM (26Q3) = FY25 - 9M25 + 9M26
ttm = {k: pl["FY25"][k] - pl["9M25"][k] + pl["9M26"][k] for k in ["rev", "cost", "tax_add", "s_exp", "m_exp", "rd_exp", "fin_exp", "ebt", "tax", "np", "np_parent", "mi", "np_kfe", "ocf", "capex"]}
check("立项勾稽 TTM 营收", (ttm["rev"] / YI).quantize(D("0.0001")), D(setup_json["financial_periods"]["TTM"]["rev_yi"]), D("0.0001"))
check("立项勾稽 TTM 归母", (ttm["np_parent"] / YI).quantize(D("0.0001")), D(setup_json["financial_periods"]["TTM"]["np_parent_yi"]), D("0.0001"))
check("立项勾稽 TTM 毛利率", pct(ttm["rev"] - ttm["cost"], ttm["rev"]), D(setup_json["financial_periods"]["TTM"]["gm_pct"]))

# =====================================================================
# 2. 11 季度连续桥接（24Q1 至 26Q3，统一按解释18号重述后可比口径）
# =====================================================================
# 2024 可比口径累计值（取自 25Q1/25H1/25Q3 报告比较期 + 24AR）
y24_q1 = {"rev": D("1089195256.05"), "cost": D("388561796.21"), "s_exp": D("178723852.76"), "m_exp": D("46553519.32"), "rd_exp": D("151149747.29"), "np_p": D("324212004.34"), "np_k": D("314005198.35"), "ocf": D("328402122.27")}
y24_h1 = {"rev": D("2207103914.63"), "cost": D("768276556.47"), "s_exp": D("364700186.63"), "m_exp": D("91426520.73"), "rd_exp": D("333232807.55"), "np_p": D("619513343.19"), "np_k": D("598933715.72"), "ocf": D("495490846.33")}
y24_9m = {"rev": D("3380035059.48"), "cost": D("1160375684.17"), "s_exp": D("544988709.06"), "m_exp": D("148095505.61"), "rd_exp": D("511265272.32"), "np_p": D("956174546.82"), "np_k": D("930499370.74"), "ocf": D("948965414.66")}
y24_fy = {"rev": pl["FY24"]["rev"], "cost": pl["FY24"]["cost"], "s_exp": pl["FY24"]["s_exp"], "m_exp": pl["FY24"]["m_exp"], "rd_exp": pl["FY24"]["rd_exp"], "np_p": pl["FY24"]["np_parent"], "np_k": pl["FY24"]["np_kfe"], "ocf": pl["FY24"]["ocf"]}

q24_1 = y24_q1
q24_2 = {k: y24_h1[k] - y24_q1[k] for k in y24_q1}
q24_3 = {k: y24_9m[k] - y24_h1[k] for k in y24_q1}
q24_4 = {k: y24_fy[k] - y24_9m[k] for k in y24_q1}

# 与 24AR p.9 披露分季度表逐项核对
check("24Q2 营收 == 24AR披露", q24_2["rev"], D("1117908658.58"))
check("24Q3 营收 == 24AR披露", q24_3["rev"], D("1172931144.85"))
check("24Q4 营收 == 24AR披露", q24_4["rev"], D("1091167449.74"))
check("24Q2 归母 == 24AR披露", q24_2["np_p"], D("295301338.85"))
check("24Q3 归母 == 24AR披露", q24_3["np_p"], D("336661203.63"))
check("24Q4 归母 == 24AR披露", q24_4["np_p"], D("238277362.90"))
check("24Q2 扣非 == 24AR披露", q24_2["np_k"], D("284928517.37"))
check("24Q3 扣非 == 24AR披露", q24_3["np_k"], D("331565655.02"))
check("24Q4 扣非 == 24AR披露", q24_4["np_k"], D("168321126.74"))
check("24Q2 OCF == 24AR披露", q24_2["ocf"], D("167088724.06"))
check("24Q3 OCF == 24AR披露", q24_3["ocf"], D("453474568.33"))
check("24Q4 OCF == 24AR披露", q24_4["ocf"], D("360317326.46"))

# 2025 单季
y25_q1 = {"rev": D("995933663.32"), "cost": D("347853931.15"), "s_exp": D("195260976.79"), "m_exp": D("58570851.10"), "rd_exp": D("130563085.75"), "np_p": D("269880235.57"), "np_k": D("256895204.32"), "ocf": D("166338458.26")}
y25_h1 = {k: pl["25H1"][{"np_p": "np_parent", "np_k": "np_kfe"}.get(k, k)] for k in y25_q1}
y25_9m = {k: pl["9M25"][{"np_p": "np_parent", "np_k": "np_kfe"}.get(k, k)] for k in y25_q1}
y25_fy = {k: pl["FY25"][{"np_p": "np_parent", "np_k": "np_kfe"}.get(k, k)] for k in y25_q1}

q25_1 = y25_q1
q25_2 = {k: y25_h1[k] - y25_q1[k] for k in y25_q1}
q25_3 = {k: y25_9m[k] - y25_h1[k] for k in y25_q1}
q25_4 = {k: y25_fy[k] - y25_9m[k] for k in y25_q1}

check("25Q2 营收 == 25AR披露", q25_2["rev"], D("1064373516.63"))
check("25Q3 营收 == 25AR披露", q25_3["rev"], D("1066848991.65"))
check("25Q4 营收 == 25AR披露", q25_4["rev"], D("1099257105.64"))
check("25Q3 归母 == 25AR披露", q25_3["np_p"], D("288513945.99"))
check("25Q4 归母 == 25AR披露", q25_4["np_p"], D("208501336.41"))
check("25Q4 扣非 == 25AR披露", q25_4["np_k"], D("182906133.69"))
check("25Q4 OCF == 25AR披露", q25_4["ocf"], D("496259949.36"))

# 2026 单季
y26_q1 = {"rev": D("992202191.51"), "cost": D("330992970.52"), "s_exp": D("198459731.57"), "m_exp": D("70708301.98"), "rd_exp": D("134113720.19"), "np_p": D("236447362.38"), "np_k": D("232433248.15"), "ocf": D("146572500.50")}
y26_h1 = {k: pl["26H1"][{"np_p": "np_parent", "np_k": "np_kfe"}.get(k, k)] for k in y26_q1}
y26_9m = {k: pl["9M26"][{"np_p": "np_parent", "np_k": "np_kfe"}.get(k, k)] for k in y26_q1}

q26_1 = y26_q1
q26_2 = {k: y26_h1[k] - y26_q1[k] for k in y26_q1}
q26_3 = {k: y26_9m[k] - y26_h1[k] for k in y26_q1}

check("26Q3 营收 == 26Q3披露单季", q26_3["rev"], D("1181597988.10"))
check("26Q3 归母 == 26Q3披露单季", q26_3["np_p"], D("349967013.99"))
check("26Q3 扣非 == 26Q3披露单季", q26_3["np_k"], D("334679545.68"))
check("26Q1-Q3 营收求和 == 9M26", q26_1["rev"] + q26_2["rev"] + q26_3["rev"], y26_9m["rev"])
check("26Q1-Q3 成本求和 == 9M26", q26_1["cost"] + q26_2["cost"] + q26_3["cost"], y26_9m["cost"])

quarters_11 = [
    ("24Q1", q24_1), ("24Q2", q24_2), ("24Q3", q24_3), ("24Q4", q24_4),
    ("25Q1", q25_1), ("25Q2", q25_2), ("25Q3", q25_3), ("25Q4", q25_4),
    ("26Q1", q26_1), ("26Q2", q26_2), ("26Q3", q26_3),
]
quarters_out = {}
for qn, qd in quarters_11:
    gm = pct(qd["rev"] - qd["cost"], qd["rev"])
    quarters_out[qn] = {
        "rev_yi": q(qd["rev"] / YI),
        "cost_yi": q(qd["cost"] / YI),
        "gm_pct": str(gm),
        "s_exp_yi": q(qd["s_exp"] / YI),
        "s_rate_pct": str(pct(qd["s_exp"], qd["rev"])),
        "m_exp_yi": q(qd["m_exp"] / YI),
        "rd_exp_yi": q(qd["rd_exp"] / YI),
        "np_parent_yi": q(qd["np_p"] / YI),
        "np_kfe_yi": q(qd["np_k"] / YI),
        "ocf_yi": q(qd["ocf"] / YI),
    }

# =====================================================================
# 3. 四维业务全景勾稽（FY21–FY25 主营业务 + FY23–26H1 Note 61 两套口径）
# =====================================================================
mda = {
    "FY21": {
        "main_rev": D("3686093044.42"), "main_cost": D("1456338770.69"),
        "other_biz_rev": D("79823944.29"), "other_biz_cost": D("69289062.65"),
        "reagent": (D("3045978195.34"), D("1037537034.03")),
        "inst": (D("544521582.61"), D("351709194.67")),
        "other": (D("95593266.47"), D("67092541.99")),
        "dom": (D("3603155847.62"), D("1392908736.97")),
        "ov": (D("82937196.80"), D("63430033.72")),
        "dist": (D("2792908018.37"), D("996915471.56")),
        "direct": (D("893185026.05"), D("459423299.13")),
    },
    "FY22": {
        "main_rev": D("4365865645.71"), "main_cost": D("1715410386.03"),
        "other_biz_rev": D("75761713.69"), "other_biz_cost": D("68246590.31"),
        "reagent": (D("3530318786.09"), D("1179777988.78")),
        "inst": (D("719874565.79"), D("455558166.12")),
        "other": (D("115672293.83"), D("80074231.13")),
        "dom": (D("4235856555.90"), D("1613782780.98")),
        "ov": (D("130009089.81"), D("101627605.05")),
        "dist": (D("3344463927.93"), D("1202081676.34")),
        "direct": (D("1021401717.78"), D("513328709.69")),
    },
    # FY23 主营表采用 23AR 原披露口径（与解释18号差 7,467,936.85）
    "FY23": {
        "main_rev": D("4367601890.93"), "main_cost": D("1485955955.67"),
        "other_biz_rev": D("76053836.76"), "other_biz_cost": D("66289198.82"),
        "reagent": (D("3814878569.78"), D("1108536894.28")),
        "inst": (D("482375967.22"), D("320588903.77")),
        "other": (D("70347353.93"), D("56830157.62")),
        "dom": (D("4158900120.82"), D("1356170283.49")),
        "ov": (D("208701770.11"), D("129785672.18")),
        "dist": (D("3483076677.10"), D("1101058756.24")),
        "direct": (D("884525213.83"), D("384897199.43")),
    },
    "FY24": {
        "main_rev": D("4389227118.45"), "main_cost": D("1490984045.80"),
        "other_biz_rev": D("81975390.77"), "other_biz_cost": D("55589925.23"),
        "reagent": (D("3796702442.27"), D("1103166262.24")),
        "inst": (D("525046526.71"), D("325917822.89")),
        "other": (D("67478149.47"), D("61899960.67")),
        "dom": (D("4104868117.68"), D("1287221084.82")),
        "ov": (D("284359000.77"), D("203762960.98")),
        "dist": (D("3646523824.58"), D("1131739270.13")),
        "direct": (D("742703293.87"), D("359244775.67")),
    },
    "FY25": {
        "main_rev": D("4141244008.40"), "main_cost": D("1399791783.91"),
        "other_biz_rev": D("85169268.84"), "other_biz_cost": D("52508960.05"),
        "reagent": (D("3612541163.91"), D("1073813131.43")),
        "inst": (D("520518330.83"), D("322668504.11")),
        "other": (D("8184513.66"), D("3310148.37")),
        "dom": (D("3757465151.62"), D("1184931320.76")),
        "ov": (D("383778856.79"), D("214860463.13")),
        "dist": (D("3376455613.61"), D("1067756793.28")),
        "direct": (D("764788394.79"), D("332034990.63")),
    },
}

for yr, d in mda.items():
    check(f"{yr} 主营+其他 == 总营收", d["main_rev"] + d["other_biz_rev"], pl[yr]["rev"])
    check(f"{yr} 主营分产品 == 主营营收", d["reagent"][0] + d["inst"][0] + d["other"][0], d["main_rev"])
    check(f"{yr} 主营分地区 == 主营营收", d["dom"][0] + d["ov"][0], d["main_rev"])
    check(f"{yr} 主营分渠道 == 主营营收", d["dist"][0] + d["direct"][0], d["main_rev"])
    check(f"{yr} 分产品成本 == 主营成本", d["reagent"][1] + d["inst"][1] + d["other"][1], d["main_cost"])
    check(f"{yr} 分地区成本 == 主营成本", d["dom"][1] + d["ov"][1], d["main_cost"], D("0.02"))
    check(f"{yr} 分渠道成本 == 主营成本", d["dist"][1] + d["direct"][1], d["main_cost"])

# Note 61 营业收入分解口径（含其他业务，合计数 == 合并总营收）
note61 = {
    "FY23": {
        "reagent": (D("3814878569.78"), D("1108536894.29")),
        "inst": (D("482375967.22"), D("320588903.77")),
        "maint": (D("51546728.35"), D("54942324.56")),
        "other": (D("94854462.34"), D("68177031.87")),
        "dom": (D("4234433063.84"), D("1422328065.68")),
        "ov": (D("209222663.85"), D("129917088.81")),
    },
    "FY24": {
        "reagent": (D("3796702442.27"), D("1103166262.24")),
        "inst": (D("525046526.71"), D("325917822.89")),
        "maint": (D("46141087.02"), D("44193375.25")),
        "other": (D("103312453.22"), D("73296510.65")),
        "dom": (D("4185469690.56"), D("1342300549.29")),
        "ov": (D("285732818.66"), D("204273421.74")),
    },
    "FY25": {
        "reagent": (D("3612541163.91"), D("1073813131.43")),
        "inst": (D("520518330.83"), D("322668504.10")),
        "maint": (D("39558193.38"), D("33927941.07")),
        "other": (D("53795589.12"), D("21891167.36")),
        "dom": (D("3840113378.48"), D("1236709920.28")),
        "ov": (D("386299898.76"), D("215590823.68")),
    },
    "24H1": {
        "reagent": (D("1857084931.31"), D("529359018.91")),
        "inst": (D("274684555.93"), D("171864201.34")),
        "maint": (D("23480558.97"), D("26903273.69")),
        "other": (D("51853868.42"), D("36267542.89")),
        "dom": (D("2076288024.20"), D("694526563.02")),
        "ov": (D("130815890.43"), D("69867473.81")),
    },
    "25H1": {
        "reagent": (D("1784777304.61"), D("563308984.56")),
        "inst": (D("226416200.28"), D("134785178.70")),
        "maint": (D("20196761.68"), D("19422471.68")),
        "other": (D("28916913.38"), D("15317746.91")),
        "dom": (D("1903615043.16"), D("653495430.33")),
        "ov": (D("156692136.79"), D("79338951.52")),
    },
    "26H1": {
        "reagent": (D("1747580711.14"), D("486300455.78")),
        "inst": (D("273505427.48"), D("166818947.74")),
        # 26H1 未单列维保收入，并入其他
        "maint": (D("0.00"), D("0.00")),
        "other": (D("36840984.48"), D("20913642.79")),
        "dom": (D("1837641085.66"), D("577455556.08")),
        "ov": (D("220286037.44"), D("96577490.23")),
    },
}

rev_target = {"FY23": pl["FY23"]["rev"], "FY24": pl["FY24"]["rev"], "FY25": pl["FY25"]["rev"], "24H1": y24_h1["rev"], "25H1": pl["25H1"]["rev"], "26H1": pl["26H1"]["rev"]}
for per, d in note61.items():
    check(f"Note61 {per} 产品合计 == 总营收", d["reagent"][0] + d["inst"][0] + d["maint"][0] + d["other"][0], rev_target[per])
    check(f"Note61 {per} 地区合计 == 总营收", d["dom"][0] + d["ov"][0], rev_target[per])

# FY25 营收 -2.4479 亿元拆桥（代理 vs 剔代理；境内 vs 境外）
fy25_rev_chg = pl["FY25"]["rev"] - pl["FY24"]["rev"]
agency_24 = D("616352700.00")  # 25AR p.34 代理产品上期 61,635.27 万元
agency_25 = D("506290800.00")  # 25AR p.34 代理产品本期 50,629.08 万元
agency_chg = agency_25 - agency_24
non_agency_24 = pl["FY24"]["rev"] - agency_24
non_agency_25 = pl["FY25"]["rev"] - agency_25
non_agency_chg = non_agency_25 - non_agency_24
check("FY25 代理变动+非代理变动 == 总营收变动", agency_chg + non_agency_chg, fy25_rev_chg)

dom_chg_25 = mda["FY25"]["dom"][0] - mda["FY24"]["dom"][0]
ov_chg_25 = mda["FY25"]["ov"][0] - mda["FY24"]["ov"][0]
other_biz_chg_25 = mda["FY25"]["other_biz_rev"] - mda["FY24"]["other_biz_rev"]
check("FY25 境内+境外+其他业务 == 总营收变动", dom_chg_25 + ov_chg_25 + other_biz_chg_25, fy25_rev_chg)

# =====================================================================
# 4. 25H1 -> 26H1 毛利率 +2.8152pct 双维度精确 Mix-Rate 分解
#    公式：GM_1 - GM_0 = sum_i [ w_{i,0}*(m_{i,1}-m_{i,0})   (Rate)
#                                + (w_{i,1}-w_{i,0})*m_{i,0} (Mix)
#                                + (w_{i,1}-w_{i,0})*(m_{i,1}-m_{i,0}) (Interaction) ]
# =====================================================================
def mix_rate_decompose(d0, d1, keys):
    r0_tot = sum(d0[k][0] for k in keys)
    r1_tot = sum(d1[k][0] for k in keys)
    c0_tot = sum(d0[k][1] for k in keys)
    c1_tot = sum(d1[k][1] for k in keys)
    gm0 = (r0_tot - c0_tot) / r0_tot
    gm1 = (r1_tot - c1_tot) / r1_tot
    rate_eff = D("0")
    mix_eff = D("0")
    inter_eff = D("0")
    detail = {}
    for k in keys:
        w0 = d0[k][0] / r0_tot
        w1 = d1[k][0] / r1_tot
        m0 = (d0[k][0] - d0[k][1]) / d0[k][0]
        m1 = (d1[k][0] - d1[k][1]) / d1[k][0]
        re_k = w0 * (m1 - m0)
        me_k = (w1 - w0) * m0
        ie_k = (w1 - w0) * (m1 - m0)
        rate_eff += re_k
        mix_eff += me_k
        inter_eff += ie_k
        detail[k] = {
            "w0_pct": q(w0 * HUN, "0.01"), "w1_pct": q(w1 * HUN, "0.01"),
            "m0_pct": q(m0 * HUN, "0.01"), "m1_pct": q(m1 * HUN, "0.01"),
            "delta_m_pct": q((m1 - m0) * HUN, "0.01"),
            "rate_pp": q(re_k * HUN, "0.0001"),
            "mix_pp": q(me_k * HUN, "0.0001"),
            "inter_pp": q(ie_k * HUN, "0.0001"),
        }
    return {
        "gm0_pct": q(gm0 * HUN, "0.0001"),
        "gm1_pct": q(gm1 * HUN, "0.0001"),
        "delta_gm_pp": q((gm1 - gm0) * HUN, "0.0001"),
        "rate_pp": q(rate_eff * HUN, "0.0001"),
        "mix_pp": q(mix_eff * HUN, "0.0001"),
        "inter_pp": q(inter_eff * HUN, "0.0001"),
        "detail": detail,
        "_raw": (gm1 - gm0, rate_eff + mix_eff + inter_eff),
    }

mr_region = mix_rate_decompose(note61["25H1"], note61["26H1"], ["dom", "ov"])
check("25H1->26H1 地区 Mix-Rate 恒等", mr_region["_raw"][1], mr_region["_raw"][0], D("0.0000001"))

# 产品维将 25H1 的 maint+other 合并为 other_plus_maint 与 26H1 口径一致
p25h1_grp = {
    "reagent": note61["25H1"]["reagent"],
    "inst": note61["25H1"]["inst"],
    "other_plus_maint": (note61["25H1"]["maint"][0] + note61["25H1"]["other"][0], note61["25H1"]["maint"][1] + note61["25H1"]["other"][1]),
}
p26h1_grp = {
    "reagent": note61["26H1"]["reagent"],
    "inst": note61["26H1"]["inst"],
    "other_plus_maint": note61["26H1"]["other"],
}
mr_product = mix_rate_decompose(p25h1_grp, p26h1_grp, ["reagent", "inst", "other_plus_maint"])
check("25H1->26H1 产品 Mix-Rate 恒等", mr_product["_raw"][1], mr_product["_raw"][0], D("0.0000001"))

# 同时做 FY24 -> FY25 地区 Mix-Rate 分解
mr_region_2425 = mix_rate_decompose(note61["FY24"], note61["FY25"], ["dom", "ov"])
check("FY24->FY25 地区 Mix-Rate 恒等", mr_region_2425["_raw"][1], mr_region_2425["_raw"][0], D("0.0000001"))

# =====================================================================
# 5. 五年产销量、库销比与成本结构（FY21–FY25，不含外购产品）
# =====================================================================
vol = {
    "FY21": {"imm_p": D("33331.47"), "imm_s": D("32689.09"), "imm_i": D("6670.74"),
             "mic_p": D("7894.97"), "mic_s": D("7910.22"), "mic_i": D("299.88"),
             "mol_p": D("327.01"), "mol_s": D("185.38"), "mol_i": D("24.09"),
             "bio_p": D("8500.95"), "bio_s": D("7997.36"), "bio_i": D("2177.31"),
             "ins_p": D("2925"), "ins_s": D("2158"), "ins_i": D("166")},
    "FY22": {"imm_p": D("39506.46"), "imm_s": D("35617.15"), "imm_i": D("9673.81"),
             "mic_p": D("8392.24"), "mic_s": D("8340.54"), "mic_i": D("319.38"),
             "mol_p": D("898.34"), "mol_s": D("679.21"), "mol_i": D("52.57"),
             "bio_p": D("10774.53"), "bio_s": D("9637.40"), "bio_i": D("3219.65"),
             "ins_p": D("3057"), "ins_s": D("2087"), "ins_i": D("270")},
    "FY23": {"imm_p": D("48792.12"), "imm_s": D("40588.31"), "imm_i": D("11695.55"),
             "mic_p": D("10047.23"), "mic_s": D("9896.19"), "mic_i": D("378.29"),
             "mol_p": D("204.99"), "mol_s": D("86.07"), "mol_i": D("51.60"),
             "bio_p": D("12298.00"), "bio_s": D("11836.85"), "bio_i": D("3498.74"),
             "ins_p": D("2904"), "ins_s": D("2114"), "ins_i": D("273")},
    "FY24": {"imm_p": D("53563.65"), "imm_s": D("47896.03"), "imm_i": D("13773.29"),
             "mic_p": D("11313.21"), "mic_s": D("10982.44"), "mic_i": D("570.61"),
             "mol_p": D("270.55"), "mol_s": D("227.12"), "mol_i": D("52.81"),
             "bio_p": D("14093.79"), "bio_s": D("12784.56"), "bio_i": D("4382.79"),
             "ins_p": D("4644"), "ins_s": D("3463"), "ins_i": D("695")},
    "FY25": {"imm_p": D("54289.26"), "imm_s": D("50981.60"), "imm_i": D("12627.20"),
             "mic_p": D("10791.15"), "mic_s": D("10972.18"), "mic_i": D("368.27"),
             "mol_p": D("518.80"), "mol_s": D("320.68"), "mol_i": D("89.41"),
             "bio_p": D("14209.34"), "bio_s": D("14031.21"), "bio_i": D("4021.15"),
             "ins_p": D("5834"), "ins_s": D("5637"), "ins_i": D("566")},
}

# 免疫试剂 21->25 CAGR 及 FY25 仪器表观单台均价（混合代理与自产联动投放，仅作对比指标）
imm_vol_cagr_21_25 = ((vol["FY25"]["imm_s"] / vol["FY21"]["imm_s"]) ** (D("1") / D("4")) - D("1")) * HUN
check("免疫试剂 FY25 销量增速 == 6.44%", ((vol["FY25"]["imm_s"] / vol["FY24"]["imm_s"]) - D("1")) * HUN, D("6.44"), D("0.01"))
check("自产仪器 FY25 销量增速 == 62.78%", ((vol["FY25"]["ins_s"] / vol["FY24"]["ins_s"]) - D("1")) * HUN, D("62.78"), D("0.01"))
check("生化试剂 FY25 销量增速 == 9.75%", ((vol["FY25"]["bio_s"] / vol["FY24"]["bio_s"]) - D("1")) * HUN, D("9.75"), D("0.01"))

# 试剂直接/间接成本拆分校验
cost_split = {
    "FY21": {"rg_dir": D("618937069.15"), "rg_ind": D("418599964.88"), "in_dir": D("341965344.77"), "in_ind": D("9743849.90")},
    "FY22": {"rg_dir": D("733506582.26"), "rg_ind": D("446271406.52"), "in_dir": D("442024011.04"), "in_ind": D("13534155.08")},
    "FY23": {"rg_dir": D("671539722.96"), "rg_ind": D("436997171.33"), "in_dir": D("308042865.52"), "in_ind": D("12546038.25")},
    "FY24": {"rg_dir": D("652794467.65"), "rg_ind": D("450371794.59"), "in_dir": D("314916785.56"), "in_ind": D("11001037.33")},
    "FY25": {"rg_dir": D("651170745.62"), "rg_ind": D("422642385.81"), "in_dir": D("312225636.53"), "in_ind": D("10442867.58")},
}
for yr, cs in cost_split.items():
    check(f"{yr} 试剂直接+间接 == 试剂总成本", cs["rg_dir"] + cs["rg_ind"], mda[yr]["reagent"][1])
    check(f"{yr} 仪器直接+间接 == 仪器总成本", cs["in_dir"] + cs["in_ind"], mda[yr]["inst"][1])

# =====================================================================
# 6. 母公司单体 vs 合并拆壳 & 联动投放仪器轨迹
# =====================================================================
parent_25 = {
    "reagent": (D("2912874732.82"), D("1033468370.99")),
    "inst": (D("389169328.21"), D("439005735.58")),
    "maint": (D("45328909.53"), D("38877320.72")),
    "other": (D("92451145.85"), D("65643896.94")),
    "rev": D("3439824116.41"), "cost": D("1576995324.23"),
}
parent_26h1 = {
    "reagent": (D("1426717325.94"), D("474585392.93")),
    "inst": (D("182246442.87"), D("206144970.88")),
    "other": (D("60091920.04"), D("40184183.69")),
    "rev": D("1669055688.85"), "cost": D("720914547.50"),
}
check("母公司 FY25 产品合计 == 营收", parent_25["reagent"][0] + parent_25["inst"][0] + parent_25["maint"][0] + parent_25["other"][0], parent_25["rev"])
check("母公司 26H1 产品合计 == 营收", parent_26h1["reagent"][0] + parent_26h1["inst"][0] + parent_26h1["other"][0], parent_26h1["rev"])

# 联动投放仪器净垫资 2021-2026H1 演变
placed_hist = {
    "21YE": {"cost": D("68311838.01"), "def_rev": D("46693111.53")},
    "22YE": {"cost": D("100029889.66"), "def_rev": D("70950142.03")},
    "23YE": {"cost": D("120885416.38"), "def_rev": D("87991861.00")},
    "24H1": {"cost": D("139787894.67"), "def_rev": D("0.00")},  # 24H1未单独抽取def_rev则不作net断言
    "24YE": {"cost": D("307698146.54"), "def_rev": D("139570254.65")},
    "25H1": {"cost": D("542871410.50"), "def_rev": D("207488679.84")},
    "25YE": {"cost": D("812117352.67"), "def_rev": D("313018361.61")},
    "26H1": {"cost": D("1023263468.99"), "def_rev": D("408527983.34")},
}
for k in ["24YE", "25YE", "26H1"]:
    net_yi = ((placed_hist[k]["cost"] - placed_hist[k]["def_rev"]) / YI).quantize(D("0.0001"))
    check(f"立项勾稽 {k} 净垫资", net_yi, D(setup_json["cash_and_placed_instruments"][f"net_placed_inst_{k.lower()}_yi"]), D("0.0001"))

# =====================================================================
# 7. 代理收缩被动抬升毛利率条件测算 & 集采“以量补价”净损益敏感性矩阵
# =====================================================================
# 基准锚：FY25 总营收 42.2641 亿，代理 5.0629 亿 (占比 11.98%)，综合 GM 65.64%
fy25_rev = pl["FY25"]["rev"]
fy25_gm = (fy25_rev - pl["FY25"]["cost"]) / fy25_rev
w_ag_25 = agency_25 / fy25_rev
proxy_gm_sensitivity = {}
for gm_ag_s in ["0.15", "0.20", "0.25", "0.30"]:
    gm_ag = D(gm_ag_s)
    # 剔除代理后自产/服务毛利率
    gm_core = (fy25_gm - w_ag_25 * gm_ag) / (D("1") - w_ag_25)
    # 代理占比每下降 1pct 对综合毛利率的被动抬升（pp）
    lift_per_1pp = (gm_core - gm_ag) * D("0.01") * HUN
    # 若代理收缩一半（占比降至 ~6%）且自产毛利率不变
    gm_half = gm_core * (D("1") - w_ag_25 / D("2")) + gm_ag * (w_ag_25 / D("2"))
    proxy_gm_sensitivity[f"ag_gm_{int(gm_ag*100)}pct"] = {
        "implied_core_gm_pct": q(gm_core * HUN, "0.01"),
        "lift_per_1pp_drop_pp": q(lift_per_1pp, "0.001"),
        "gm_if_agency_halved_pct": q(gm_half * HUN, "0.01"),
    }

# 集采“以量补价”净毛利额变化矩阵（条件测算）
# 基准：假设某集采品类基期毛利率 GM0 = 75%（贴近安图化学发光自产毛利带，单位成本 = 0.25 * P0）
# 新毛利额 / 原毛利额 = (1 + dv) * ((1 + dp) - 0.25 * (1 + dc)) / 0.75
vbp_matrix = []
for dc_s in ["0.00", "-0.10", "-0.15"]:
    dc = D(dc_s)
    block = {"unit_cost_chg_pct": q(dc * HUN, "0"), "rows": []}
    for dp_s in ["-0.10", "-0.20", "-0.30", "-0.40"]:
        dp = D(dp_s)
        new_gm = ((D("1") + dp) - D("0.25") * (D("1") + dc)) / (D("1") + dp)
        # 毛利额打平所需最小销量增速 dv_be
        gp_ratio_no_vol = ((D("1") + dp) - D("0.25") * (D("1") + dc)) / D("0.75")
        dv_be = (D("1") / gp_ratio_no_vol - D("1")) * HUN
        row = {
            "price_chg_pct": q(dp * HUN, "0"),
            "new_gm_pct": q(new_gm * HUN, "0.01"),
            "breakeven_vol_growth_pct": q(dv_be, "0.01"),
            "gp_index_by_vol": {},
        }
        for dv_s in ["0.10", "0.20", "0.35", "0.50"]:
            dv = D(dv_s)
            gp_idx = (D("1") + dv) * gp_ratio_no_vol * HUN
            row["gp_index_by_vol"][f"vol_+{int(dv*100)}pct"] = q(gp_idx, "0.1")
        block["rows"].append(row)
    vbp_matrix.append(block)

# 销售费用逆势扩张校验（FY21–FY25，9M26）
s_rate_24 = pct(pl["FY24"]["s_exp"], pl["FY24"]["rev"])
s_rate_25 = pct(pl["FY25"]["s_exp"], pl["FY25"]["rev"])
s_rate_25_minus_24 = s_rate_25 - s_rate_24
check("FY24->FY25 销售费用率跃升 == +2.95pct", s_rate_25_minus_24, D("2.95"), D("0.01"))
check("FY25 销售费用增额 8258万中工资增额占 78.69%", pct(pl["FY25"]["s_wage"] - pl["FY24"]["s_wage"], pl["FY25"]["s_exp"] - pl["FY24"]["s_exp"]), D("78.69"), D("0.02"))

# =====================================================================
# 8. 组装并导出 JSON
# =====================================================================
def clean_mr(mr):
    return {k: v for k, v in mr.items() if k != "_raw"}

summary_6yr = {}
for per in ["FY21", "FY22", "FY23", "FY24", "FY25", "25H1", "26H1", "9M25", "9M26"]:
    d = pl[per]
    summary_6yr[per] = {
        "rev_yi": q(d["rev"] / YI),
        "cost_yi": q(d["cost"] / YI),
        "gm_pct": str(pct(d["rev"] - d["cost"], d["rev"])),
        "tax_add_pct": str(pct(d["tax_add"], d["rev"])),
        "s_exp_yi": q(d["s_exp"] / YI),
        "s_rate_pct": str(pct(d["s_exp"], d["rev"])),
        "m_exp_yi": q(d["m_exp"] / YI),
        "m_rate_pct": str(pct(d["m_exp"], d["rev"])),
        "rd_exp_yi": q(d["rd_exp"] / YI),
        "rd_rate_pct": str(pct(d["rd_exp"], d["rev"])),
        "rd_cap_yi": q(d.get("rd_cap", D("0")) / YI) if "rd_cap" in d else None,
        "fin_exp_yi": q(d["fin_exp"] / YI),
        "other_inc_yi": q(d["other_inc"] / YI),
        "inv_inc_yi": q(d["inv_inc"] / YI),
        "op_profit_yi": q(d["op_profit"] / YI),
        "ebt_yi": q(d["ebt"] / YI),
        "eff_tax_rate_pct": str(pct(d["tax"], d["ebt"])),
        "np_yi": q(d["np"] / YI),
        "np_parent_yi": q(d["np_parent"] / YI),
        "np_kfe_yi": q(d["np_kfe"] / YI),
        "mi_yi": q(d["mi"] / YI),
        "net_margin_parent_pct": str(pct(d["np_parent"], d["rev"])),
        "ocf_yi": q(d["ocf"] / YI),
        "capex_yi": q(d["capex"] / YI),
        "simple_fcf_yi": q((d["ocf"] - d["capex"]) / YI),
        "ocf_to_np": q(d["ocf"] / d["np_parent"]),
    }

summary_6yr["TTM_26Q3"] = {
    "rev_yi": q(ttm["rev"] / YI),
    "cost_yi": q(ttm["cost"] / YI),
    "gm_pct": str(pct(ttm["rev"] - ttm["cost"], ttm["rev"])),
    "s_exp_yi": q(ttm["s_exp"] / YI),
    "s_rate_pct": str(pct(ttm["s_exp"], ttm["rev"])),
    "m_exp_yi": q(ttm["m_exp"] / YI),
    "rd_exp_yi": q(ttm["rd_exp"] / YI),
    "fin_exp_yi": q(ttm["fin_exp"] / YI),
    "eff_tax_rate_pct": str(pct(ttm["tax"], ttm["ebt"])),
    "np_parent_yi": q(ttm["np_parent"] / YI),
    "np_kfe_yi": q(ttm["np_kfe"] / YI),
    "net_margin_parent_pct": str(pct(ttm["np_parent"], ttm["rev"])),
    "ocf_yi": q(ttm["ocf"] / YI),
    "capex_yi": q(ttm["capex"] / YI),
    "simple_fcf_yi": q((ttm["ocf"] - ttm["capex"]) / YI),
    "ocf_to_np": q(ttm["ocf"] / ttm["np_parent"]),
}

out = {
    "meta": {
        "company": "安图生物",
        "code": "603658.SH",
        "chapter": "第 1 章：业务全景地图、化学发光/流水线基本盘与国内集采后“量价/毛利率”真相",
        "date": "2026-12-21",
        "market_anchor_date": "2026-12-18",
        "precision": "Decimal(28)",
        "disclaimer": "仅供基本面与商业模式研究参考，不构成任何投资建议，不设目标价、不分配主观概率。",
    },
    "income_and_cf_6yr": summary_6yr,
    "quarters_11": quarters_out,
    "mda_4d_breakdown": {
        yr: {
            k: {
                "rev_yi": q(v[0] / YI),
                "cost_yi": q(v[1] / YI),
                "gm_pct": str(pct(v[0] - v[1], v[0])),
                "share_of_main_pct": str(pct(v[0], d["main_rev"])),
            }
            for k, v in d.items() if isinstance(v, tuple)
        }
        for yr, d in mda.items()
    },
    "note61_breakdown": {
        per: {
            k: {
                "rev_yi": q(v[0] / YI),
                "cost_yi": q(v[1] / YI),
                "gm_pct": str(pct(v[0] - v[1], v[0])) if v[0] > 0 else None,
            }
            for k, v in d.items()
        }
        for per, d in note61.items()
    },
    "fy25_rev_bridge": {
        "total_chg_yi": q(fy25_rev_chg / YI),
        "agency_24_yi": q(agency_24 / YI),
        "agency_25_yi": q(agency_25 / YI),
        "agency_chg_yi": q(agency_chg / YI),
        "agency_share_of_drop_pct": str(pct(agency_chg, fy25_rev_chg)),
        "non_agency_24_yi": q(non_agency_24 / YI),
        "non_agency_25_yi": q(non_agency_25 / YI),
        "non_agency_chg_yi": q(non_agency_chg / YI),
        "dom_chg_yi": q(dom_chg_25 / YI),
        "ov_chg_yi": q(ov_chg_25 / YI),
        "other_biz_chg_yi": q(other_biz_chg_25 / YI),
    },
    "mix_rate_decompositions": {
        "h1_25_to_26_region": clean_mr(mr_region),
        "h1_25_to_26_product": clean_mr(mr_product),
        "fy24_to_25_region": clean_mr(mr_region_2425),
    },
    "proxy_gm_sensitivity": proxy_gm_sensitivity,
    "volume_and_cost_5yr": {
        yr: {
            "imm_sales_10k": str(vol[yr]["imm_s"]),
            "imm_prod_10k": str(vol[yr]["imm_p"]),
            "imm_inv_10k": str(vol[yr]["imm_i"]),
            "imm_ps_ratio_pct": str(pct(vol[yr]["imm_s"], vol[yr]["imm_p"])),
            "imm_inv_sales_months": q(vol[yr]["imm_i"] / vol[yr]["imm_s"] * D("12"), "0.01"),
            "mic_sales_10k": str(vol[yr]["mic_s"]),
            "mol_sales_10k": str(vol[yr]["mol_s"]),
            "bio_sales_10kml": str(vol[yr]["bio_s"]),
            "ins_prod": str(vol[yr]["ins_p"]),
            "ins_sales": str(vol[yr]["ins_s"]),
            "ins_ps_ratio_pct": str(pct(vol[yr]["ins_s"], vol[yr]["ins_p"])),
            "implied_ins_asp_wan": q(mda[yr]["inst"][0] / vol[yr]["ins_s"] / WAN, "0.01"),
            "reagent_direct_cost_yi": q(cost_split[yr]["rg_dir"] / YI),
            "reagent_indirect_cost_yi": q(cost_split[yr]["rg_ind"] / YI),
            "reagent_dir_share_of_rev_pct": str(pct(cost_split[yr]["rg_dir"], mda[yr]["reagent"][0])),
            "reagent_ind_share_of_rev_pct": str(pct(cost_split[yr]["rg_ind"], mda[yr]["reagent"][0])),
        }
        for yr in ["FY21", "FY22", "FY23", "FY24", "FY25"]
    },
    "imm_vol_cagr_21_25_pct": q(imm_vol_cagr_21_25, "0.01"),
    "placed_instruments_history": {
        k: {
            "pending_cost_yi": q(v["cost"] / YI),
            "deferred_rev_yi": q(v["def_rev"] / YI) if k != "24H1" else None,
            "net_advance_yi": q((v["cost"] - v["def_rev"]) / YI) if k != "24H1" else None,
        }
        for k, v in placed_hist.items()
    },
    "parent_vs_consol": {
        "FY25_parent_inst_gm_pct": str(pct(parent_25["inst"][0] - parent_25["inst"][1], parent_25["inst"][0])),
        "FY25_parent_reagent_gm_pct": str(pct(parent_25["reagent"][0] - parent_25["reagent"][1], parent_25["reagent"][0])),
        "26H1_parent_inst_gm_pct": str(pct(parent_26h1["inst"][0] - parent_26h1["inst"][1], parent_26h1["inst"][0])),
        "26H1_parent_reagent_gm_pct": str(pct(parent_26h1["reagent"][0] - parent_26h1["reagent"][1], parent_26h1["reagent"][0])),
    },
    "vbp_sensitivity_matrix": vbp_matrix,
    "assertions": {
        "total": len(assertions),
        "failed": sum(1 for a in assertions if not a["passed"]),
        "items": assertions,
    },
}

out_path = base_dir / "安图生物_业务全景化学发光基本盘与集采量价复算_20261221.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"VERIFICATION OK: {out['assertions']['total']}/{out['assertions']['total']} assertions passed, failed={out['assertions']['failed']}")
print("Key highlights:")
print("  25H1->26H1 region mix-rate:", json.dumps(out["mix_rate_decompositions"]["h1_25_to_26_region"], ensure_ascii=False))
print("  25H1->26H1 product mix-rate:", json.dumps(out["mix_rate_decompositions"]["h1_25_to_26_product"], ensure_ascii=False))
print("  FY25 rev bridge:", json.dumps(out["fy25_rev_bridge"], ensure_ascii=False))
print("  Proxy GM sensitivity:", json.dumps(out["proxy_gm_sensitivity"], ensure_ascii=False))
print("  IMM vol CAGR 21-25:", out["imm_vol_cagr_21_25_pct"], "%")
print("  Parent vs Consol:", json.dumps(out["parent_vs_consol"], ensure_ascii=False))
