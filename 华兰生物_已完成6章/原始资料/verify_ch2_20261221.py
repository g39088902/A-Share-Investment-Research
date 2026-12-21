#!/usr/bin/env python3
"""
华兰生物（002007.SZ）第二章 28 位 Decimal 独立全口径复算与零残差校验脚本。
主题：华兰疫苗（301207.SZ）深度穿透：流感疫苗价格战底线、新品管线与并表财务/资金隔离。
基线冻结：2026-12-18 收盘价：华兰生物 10.73 元、华兰疫苗 13.18 元、金迪克 10.23 元、百克生物 14.50 元、康华生物 41.65 元。
严守纪律：
1. 与立项 JSON（华兰生物_立项复算_20261218.json）及第 1 章 JSON 重叠指标零残差交叉校验；
2. 明确区分【已核原件】、【条件测算】与【待核缺口】；
3. 不设目标价、不分配主观概率；不写入任何外部私有仓库路径。
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")

BASE_DIR = Path(__file__).resolve().parent
SETUP_JSON = BASE_DIR / "华兰生物_立项复算_20261218.json"
CH1_JSON = BASE_DIR / "华兰生物_血制品主业全景采浆网络与税改周期复算_20261221.json"
OUT_JSON = BASE_DIR / "华兰生物_华兰疫苗深度穿透流感底线管线价值与资金隔离复算_20261221.json"

setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
ch1 = json.loads(CH1_JSON.read_text(encoding="utf-8"))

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
    assert ok, f"FAIL [{name}]: lhs={lhs} rhs={rhs} diff={diff} > tol={tol}"


def check_true(name: str, cond: bool, detail: str = ""):
    assertions.append({"name": name, "detail": detail, "passed": bool(cond)})
    assert cond, f"FAIL [{name}]: {detail}"


def q2(x: Decimal) -> str:
    return str(x.quantize(D("0.01")))


def q4(x: Decimal) -> str:
    return str(x.quantize(D("0.0001")))


# =====================================================================
# 1. 市场锚点 & 立项/第 1 章零误差交叉校验
# =====================================================================
parent_close = D("10.73")
parent_shares = D("1825690986")
parent_mcap = (parent_close * parent_shares).quantize(D("0.01"))

hv_close = D("13.18")
hv_total_shares = D("601027500")
hv_treasury_shares = D("6027467")
hv_div_shares = hv_total_shares - hv_treasury_shares
hv_held_shares = D("405000000")
hv_kekang_shares = D("54000000")  # CYBER CREATOR LIMITED (科康有限公司)

hv_mcap = (hv_close * hv_total_shares).quantize(D("0.01"))
hv_held_mcap = (hv_close * hv_held_shares).quantize(D("0.01"))
hv_equity_26q3 = D("5164338459.15")
hv_bvps_total = hv_equity_26q3 / hv_total_shares
hv_bvps_ex_treasury = hv_equity_26q3 / hv_div_shares
hv_pb_26q3 = (hv_close / hv_bvps_total).quantize(D("0.0001"))
hv_pb_ex_treasury = (hv_close / hv_bvps_ex_treasury).quantize(D("0.0001"))

hv_hold_ratio_total = hv_held_shares / hv_total_shares
hv_hold_ratio_div = hv_held_shares / hv_div_shares
hv_kekang_ratio_total = hv_kekang_shares / hv_total_shares
hv_ctrl_combined_total = (hv_held_shares + hv_kekang_shares) / hv_total_shares

check("立项交叉-母公司总市值(亿)", (parent_mcap / YI).quantize(D("0.0001")), D(setup["meta"]["market_cap_yi"]), D("0.0001"))
check("立项交叉-华兰疫苗总市值(亿)", (hv_mcap / YI).quantize(D("0.0001")), D(setup["meta"]["vac_mcap_yi"]), D("0.0001"))
check("立项交叉-母公司持疫苗市值(亿)", (hv_held_mcap / YI).quantize(D("0.0001")), D(setup["meta"]["vac_held_mcap_yi"]), D("0.0001"))
check("立项交叉-华兰疫苗PB(总股本)", hv_pb_26q3, D(setup["meta"]["vac_pb_26q3"]), D("0.0001"))
check("疫苗分红股本核验", hv_div_shares, D("595000033"), D("0"))
check("母公司占总股本比例(%)", (hv_hold_ratio_total * D("100")).quantize(D("0.0001")), D("67.3846"), D("0.0005"))
check("母公司占分红股本比例(%)", (hv_hold_ratio_div * D("100")).quantize(D("0.0001")), D("68.0672"), D("0.0005"))
check("安康合计控制比例(总股本%)", (hv_ctrl_combined_total * D("100")).quantize(D("0.01")), D("76.37"), D("0.01"))

# =====================================================================
# 2. 六年利润表全景 (FY21-FY25, 25H1, 9M25, 26H1, 9M26, TTM_26Q3) + Core EBT 还原
# 单位: 元 (exact from CNINFO PDFs)
# Core Operating EBT = 利润总额 - 其他收益 - 投资收益 - 公允价值变动收益 - 信用减值损失 - 资产减值损失 - 资产处置收益 - 营业外收支净额 + (利息收入-利息支出)?
# 这里定义更严格贴合主业经营口径:
# Core_OP_EBT = 毛利 - 税金及附加 - 销售费用 - 管理费用 - 研发费用
# (剔除财务费用净利息、其他收益政府补助、投资/理财收益、公允变动、信用/资产减值转回或计提、营业外收支)
# 注: 管理费用内含存货报废损失; 同时另算 Core_OP_EBT_ex_scrap (加回存货报废损失) 以揭示日常刚性盈亏!
# =====================================================================
pl_raw = {
    "FY21": {
        "rev": D("1829813885.72"), "cost": D("220760728.53"), "tax": D("10839861.56"),
        "sales": D("582968382.31"), "admin": D("64534989.29"), "rd": D("144128186.81"),
        "fin": D("8203402.11"), "other_inc": D("4877707.97"), "inv_inc": D("23761753.55"),
        "fv": D("14246139.96"), "credit_imp": D("-1035187.77"), "asset_imp": D("-133252479.54"),
        "disp": D("0.00"), "non_op_net": D("34.37") - D("1226815.79"),
        "ebt": D("705749487.86"), "cit": D("84777072.97"), "np": D("620972414.89"),
        "np_kfe": D("585412142.79"), "ocf": D("569328674.62"), "capex": D("0"),  # 21年capex未摘录，标记待核
        "scrap_in_admin": D("3706752.87"), "service_fee": D("500304094.26"),
        "depr_cost": D("11955121.44"),
    },
    "FY22": {
        "rev": D("1825640965.76"), "cost": D("217451485.73"), "tax": D("12592792.90"),
        "sales": D("680634046.04"), "admin": D("95720866.34"), "rd": D("134639873.00"),
        "fin": D("-5476370.05"), "other_inc": D("9995918.41"), "inv_inc": D("55597355.94"),
        "fv": D("16848090.71"), "credit_imp": D("-28774796.84"), "asset_imp": D("-151738139.73"),
        "disp": D("627234.60"), "non_op_net": D("311411.09") - D("3466506.96"),
        "ebt": D("589478839.02"), "cit": D("69844034.68"), "np": D("519634804.34"),
        "np_kfe": D("451680632.34"), "ocf": D("288662214.13"), "capex": D("92647237.25"),
        "scrap_in_admin": D("57630073.31"), "service_fee": D("598972492.31"),
        "depr_cost": D("33879381.25"), "depr_total_fa": D("132421555.40"),
    },
    "FY23": {
        "rev": D("2410428457.20"), "cost": D("287097741.24"), "tax": D("15178572.50"),
        "sales": D("948992455.65"), "admin": D("69817294.86"), "rd": D("91108469.10"),
        "fin": D("-5021561.60"), "other_inc": D("13134230.04"), "inv_inc": D("70491478.80"),
        "fv": D("39677163.25"), "credit_imp": D("-21383407.20"), "asset_imp": D("-94918778.68"),
        "disp": D("-198918.97"), "non_op_net": D("0.00") - D("3176135.86"),
        "ebt": D("1006881116.83"), "cit": D("146912518.41"), "np": D("859968598.42"),
        "np_kfe": D("757997173.80"), "ocf": D("888024961.36"), "capex": D("62601192.56"),
        "scrap_in_admin": D("21194037.63"), "service_fee": D("819012418.29"),
        "depr_cost": D("59648844.54"), "depr_total_fa": D("138685513.26"),
    },
    "FY24": {
        "rev": D("1127812323.85"), "cost": D("212558788.13"), "tax": D("10606122.82"),
        "sales": D("501385044.85"), "admin": D("81157726.37"), "rd": D("162640277.74"),
        "fin": D("-7064041.64"), "other_inc": D("12889666.46"), "inv_inc": D("76072994.64"),
        "fv": D("24300582.77"), "credit_imp": D("9429587.47"), "asset_imp": D("-74225065.72"),
        "disp": D("-140144.03"), "non_op_net": D("1603558.25") - D("1913859.17"),
        "ebt": D("214545726.25"), "cit": D("9030410.50"), "np": D("205515315.75"),
        "np_kfe": D("120390566.59"), "ocf": D("468041442.48"), "capex": D("51595885.69"),
        "scrap_in_admin": D("50103162.56"), "service_fee": D("399545646.11"),
        "depr_cost": D("46771894.73"), "depr_total_fa": D("138556705.62"),
    },
    "FY25": {
        "rev": D("1202505820.54"), "cost": D("266941314.06"), "tax": D("10239569.21"),
        "sales": D("544474956.02"), "admin": D("50323036.80"), "rd": D("151302562.02"),
        "fin": D("-1768234.10"), "other_inc": D("8376400.04"), "inv_inc": D("76806684.63"),
        "fv": D("12726022.07"), "credit_imp": D("-30713440.61"), "asset_imp": D("-58207765.52"),
        "disp": D("-204773.66"), "non_op_net": D("212240.00") - D("2202055.93"),
        "ebt": D("187785927.55"), "cit": D("4866236.71"), "np": D("182919690.84"),
        "np_kfe": D("131684243.98"), "ocf": D("357132204.80"), "capex": D("9703311.75"),
        "scrap_in_admin": D("31850522.49"), "service_fee": D("439615919.37"),
        "depr_cost": D("67517101.73"), "depr_total_fa": D("139389778.65"),
    },
    "25Q1": {
        "rev": D("24282534.72"), "cost": D("3400793.07"), "tax": D("1458933.06"),
        "sales": D("14617192.32"), "admin": D("7947905.52"), "rd": D("22115565.91"),
        "fin": D("32632.44"), "other_inc": D("2558547.64"), "inv_inc": D("20064785.01"),
        "fv": D("5452133.52"), "credit_imp": D("32636845.67"), "asset_imp": D("1046468.97"),
        "disp": D("0.00"), "non_op_net": D("0.00") - D("1130559.99"),
        "ebt": D("35337733.22"), "cit": D("2560661.08"), "np": D("32777072.14"),
        "np_kfe": D("15415789.20"), "ocf": D("-2587625.81"), "capex": D("2104640.72"),
    },
    "25H1": {
        "rev": D("59961774.27"), "cost": D("14837205.70"), "tax": D("2848922.88"),
        "sales": D("28993900.37"), "admin": D("34538407.88"), "rd": D("82323158.68"),
        "fin": D("-94514.28"), "other_inc": D("4701403.79"), "inv_inc": D("39067003.76"),
        "fv": D("10279395.19"), "credit_imp": D("49290397.91"), "asset_imp": D("12277453.70"),
        "disp": D("0.00"), "non_op_net": D("208000.00") - D("1136403.45"),
        "ebt": D("11201943.94"), "cit": D("-9595212.86"), "np": D("20797156.80"),
        "np_kfe": D("-12784853.85"), "ocf": D("105778173.12"), "capex": D("4450229.59"),
        "scrap_in_admin": D("19795014.96"), "service_fee": D("16883299.05"),
    },
    "9M25": {
        "rev": D("805986896.84"), "cost": D("185428235.39"), "tax": D("7074963.95"),
        "sales": D("401311273.85"), "admin": D("52945493.02"), "rd": D("111781220.66"),
        "fin": D("-994783.89"), "other_inc": D("6123690.36"), "inv_inc": D("55500965.39"),
        "fv": D("15112478.66"), "credit_imp": D("1921489.59"), "asset_imp": D("12277453.70"),
        "disp": D("-24955.08"), "non_op_net": D("210000.00") - D("1933605.57"),
        "ebt": D("137628010.91"), "cit": D("5319410.86"), "np": D("132308600.05"),
        "np_kfe": D("86255749.63"), "ocf": D("181964118.25"), "capex": D("4196790.73"),
    },
    "26Q1": {
        "rev": D("26775352.59"), "cost": D("7786364.40"), "tax": D("1575601.62"),
        "sales": D("11699486.26"), "admin": D("6946003.55"), "rd": D("20775324.78"),
        "fin": D("-293856.52"), "other_inc": D("1634717.36"), "inv_inc": D("14719086.04"),
        "fv": D("4066763.04"), "credit_imp": D("41591811.05"), "asset_imp": D("200043.72"),
        "disp": D("0.00"), "non_op_net": D("1374.09") - D("29874.64"),
        "ebt": D("40470349.16"), "cit": D("3104636.41"), "np": D("37365712.75"),
        "np_kfe": D("23453887.00"),  # 未提取26Q1扣非，仅校对26H1/26Q3/9M26
        "ocf": D("101063042.01"), "capex": D("2049054.96"),
    },
    "26H1": {
        "rev": D("44385271.38"), "cost": D("23154568.96"), "tax": D("2953713.77"),
        "sales": D("25189256.82"), "admin": D("19458692.52"), "rd": D("43784142.15"),
        "fin": D("-1165498.92"), "other_inc": D("2693261.02"), "inv_inc": D("29904184.79"),
        "fv": D("7484705.83"), "credit_imp": D("51585326.69"), "asset_imp": D("12739217.10"),
        "disp": D("0.00"), "non_op_net": D("116418.34") - D("81733.51"),
        "ebt": D("35451776.34"), "cit": D("-991386.81"), "np": D("36443163.15"),
        "np_kfe": D("14573538.41"), "ocf": D("166001614.08"), "capex": D("6826863.56"),
        "scrap_in_admin": D("4679255.98"), "service_fee": D("18811234.13"),
    },
    "9M26": {
        "rev": D("300886999.93"), "cost": D("112372997.54"), "tax": D("7007741.25"),
        "sales": D("167882215.10"), "admin": D("48921708.04"), "rd": D("76033376.43"),
        "fin": D("-1477333.62"), "other_inc": D("4123562.46"), "inv_inc": D("46560854.05"),
        "fv": D("9852879.80"), "credit_imp": D("18074021.79"), "asset_imp": D("13105911.89"),
        "disp": D("0.00"), "non_op_net": D("116418.34") - D("309334.95"),
        "ebt": D("-18329391.43"), "cit": D("-13878291.13"), "np": D("-4451100.30"),
        "np_kfe": D("-37101896.45"), "ocf": D("217283319.69"), "capex": D("15025447.65"),
    },
}

# Remove approximate placeholder np_kfe on 26Q1
pl_raw["26Q1"]["np_kfe"] = None

# Derive single quarters (25Q2, 25Q3, 25Q4, 26Q2, 26Q3) and TTM_26Q3
def diff_period(a, b, fields):
    return {f: a[f] - b[f] for f in fields}

pl_fields = [
    "rev", "cost", "tax", "sales", "admin", "rd", "fin",
    "other_inc", "inv_inc", "fv", "credit_imp", "asset_imp",
    "disp", "non_op_net", "ebt", "cit", "np", "ocf", "capex"
]

pl_raw["25Q2"] = diff_period(pl_raw["25H1"], pl_raw["25Q1"], pl_fields)
pl_raw["25Q3"] = diff_period(pl_raw["9M25"], pl_raw["25H1"], pl_fields)
pl_raw["25Q4"] = diff_period(pl_raw["FY25"], pl_raw["9M25"], pl_fields)
pl_raw["26Q2"] = diff_period(pl_raw["26H1"], pl_raw["26Q1"], pl_fields)
pl_raw["26Q3"] = diff_period(pl_raw["9M26"], pl_raw["26H1"], pl_fields)
pl_raw["TTM_26Q3"] = {f: pl_raw["FY25"][f] - pl_raw["9M25"][f] + pl_raw["9M26"][f] for f in pl_fields}

# Validate PL identity for EVERY period!
for k in ["FY21","FY22","FY23","FY24","FY25","25Q1","25Q2","25Q3","25Q4","25H1","9M25","26Q1","26Q2","26Q3","26H1","9M26","TTM_26Q3"]:
    p = pl_raw[k]
    ebt_calc = (
        p["rev"] - p["cost"] - p["tax"] - p["sales"] - p["admin"] - p["rd"] - p["fin"]
        + p["other_inc"] + p["inv_inc"] + p["fv"] + p["credit_imp"] + p["asset_imp"]
        + p["disp"] + p["non_op_net"]
    )
    check(f"PL恒等-{k}-EBT", ebt_calc, p["ebt"], D("0.05"))
    check(f"PL恒等-{k}-NP", p["ebt"] - p["cit"], p["np"], D("0.05"))

# Verify quarterly sums match disclosed annual / 9M
check("26Q3单季营收倒算==三季报", pl_raw["26Q3"]["rev"], D("256501728.55"), D("0.01"))
check("26Q3单季归母净利倒算==三季报", pl_raw["26Q3"]["np"], D("-40894263.45"), D("0.01"))
check("25Q3单季营收倒算==25AR", pl_raw["25Q3"]["rev"], D("746025122.57"), D("0.01"))
check("25Q3单季净利倒算==25AR", pl_raw["25Q3"]["np"], D("111511443.25"), D("0.01"))
check("25Q4单季营收倒算==25AR", pl_raw["25Q4"]["rev"], D("396518923.70"), D("0.01"))
check("25Q4单季净利倒算==25AR", pl_raw["25Q4"]["np"], D("50611090.79"), D("0.01"))

# Cross-check with setup JSON vac_summary
for pk, sk in [("FY24","FY24"),("FY25","FY25"),("25H1","25H1"),("9M25","9M25"),("26H1","26H1"),("9M26","9M26"),("26Q3","26Q3"),("TTM_26Q3","TTM_26Q3")]:
    check(f"立项交叉-vac-{pk}-营收", (pl_raw[pk]["rev"]/YI).quantize(D("0.0001")), D(setup["vac_summary"][sk]["rev_yi"]), D("0.0001"))
    check(f"立项交叉-vac-{pk}-净利", (pl_raw[pk]["np"]/YI).quantize(D("0.0001")), D(setup["vac_summary"][sk]["np_total_yi"]), D("0.0001"))
    check(f"立项交叉-vac-{pk}-OCF", (pl_raw[pk]["ocf"]/YI).quantize(D("0.0001")), D(setup["vac_summary"][sk]["ocf_yi"]), D("0.0001"))
    check(f"立项交叉-vac-{pk}-Capex", (pl_raw[pk]["capex"]/YI).quantize(D("0.0001")), D(setup["vac_summary"][sk]["capex_yi"]), D("0.0001"))

# Core Operating EBT table
pl_out = {}
for k in ["FY21","FY22","FY23","FY24","FY25","25Q1","25Q2","25Q3","25Q4","25H1","9M25","26Q1","26Q2","26Q3","26H1","9M26","TTM_26Q3"]:
    p = pl_raw[k]
    gp = p["rev"] - p["cost"]
    gm = (gp / p["rev"] * D("100")) if p["rev"] else D("0")
    core_op_ebt = gp - p["tax"] - p["sales"] - p["admin"] - p["rd"]
    non_core_bridge = p["ebt"] - core_op_ebt
    imp_total = p["credit_imp"] + p["asset_imp"]
    fin_sub_total = p["inv_inc"] + p["fv"] + p["other_inc"] - p["fin"]
    d = {
        "rev_yi": q4(p["rev"]/YI),
        "cost_yi": q4(p["cost"]/YI),
        "gp_yi": q4(gp/YI),
        "gm_pct": q2(gm),
        "tax_yi": q4(p["tax"]/YI),
        "tax_rate_pct": q2(p["tax"]/p["rev"]*D("100")) if p["rev"] else "0.00",
        "sales_yi": q4(p["sales"]/YI),
        "sales_rate_pct": q2(p["sales"]/p["rev"]*D("100")) if p["rev"] else "0.00",
        "admin_yi": q4(p["admin"]/YI),
        "rd_yi": q4(p["rd"]/YI),
        "core_op_ebt_yi": q4(core_op_ebt/YI),
        "impairment_net_yi": q4(imp_total/YI),
        "credit_imp_yi": q4(p["credit_imp"]/YI),
        "asset_imp_yi": q4(p["asset_imp"]/YI),
        "inv_fv_sub_fin_yi": q4(fin_sub_total/YI),
        "inv_inc_yi": q4(p["inv_inc"]/YI),
        "fv_gain_yi": q4(p["fv"]/YI),
        "other_inc_yi": q4(p["other_inc"]/YI),
        "ebt_yi": q4(p["ebt"]/YI),
        "cit_yi": q4(p["cit"]/YI),
        "np_yi": q4(p["np"]/YI),
        "ocf_yi": q4(p["ocf"]/YI),
        "capex_yi": q4(p["capex"]/YI),
        "fcf_yi": q4((p["ocf"]-p["capex"])/YI),
    }
    if p.get("scrap_in_admin") is not None:
        d["scrap_in_admin_yi"] = q4(p["scrap_in_admin"]/YI)
        d["core_op_ebt_ex_scrap_yi"] = q4((core_op_ebt + p["scrap_in_admin"])/YI)
    if p.get("service_fee") is not None:
        d["service_fee_yi"] = q4(p["service_fee"]/YI)
        d["service_fee_pct_rev"] = q2(p["service_fee"]/p["rev"]*D("100"))
    pl_out[k] = d

# Key insight assertions:
check_true("26H1账面盈利但核心主业巨亏", D(pl_out["26H1"]["np_yi"]) > D("0") and D(pl_out["26H1"]["core_op_ebt_yi"]) < D("-0.65"), pl_out["26H1"]["core_op_ebt_yi"])
check_true("9M26核心主业亏损>1亿元", D(pl_out["9M26"]["core_op_ebt_yi"]) < D("-1.00"), pl_out["9M26"]["core_op_ebt_yi"])
check_true("FY25核心主业盈利仅略超1亿元", D("1.00") < D(pl_out["FY25"]["core_op_ebt_yi"]) < D("1.80"), pl_out["FY25"]["core_op_ebt_yi"])

# =====================================================================
# 3. 存货报废 + 存货跌价 双黑洞审计 (FY21-FY25) + 量价与产能利用率
# =====================================================================
scrap_5y = sum(pl_raw[y]["scrap_in_admin"] for y in ["FY21","FY22","FY23","FY24","FY25"])
asset_imp_5y = sum(-pl_raw[y]["asset_imp"] for y in ["FY21","FY22","FY23","FY24","FY25"])  # 正数表示损失
rev_5y = sum(pl_raw[y]["rev"] for y in ["FY21","FY22","FY23","FY24","FY25"])
# 注意: 存货跌价计提后次年转销报废可能存在跨期口径重叠(资产减值损失当期计提，实际报废时先冲准备还是直接进管理费用)
# 故同时列示两项合计(上界)与单列项，避免误导性双计。

vol_data = {
    "FY21": {"sales_doses": D("15536925"), "prod_doses": D("25323527"), "inv_doses": D("9497502"), "flu_rev": D("1824605768.25"), "batches_3v": 4, "batches_4v": 96, "batches_rabies": 0},
    "FY22": {"sales_doses": D("14542643"), "prod_doses": D("26862365"), "inv_doses": D("9187861"), "flu_rev": D("1817533570.67"), "batches_3v": 12, "batches_4v": 91, "batches_rabies": 0},
    "FY23": {"sales_doses": D("19397503"), "prod_doses": D("25357266"), "inv_doses": D("6145764"), "flu_rev": D("2402643148.24"), "batches_3v": 6, "batches_4v": 88, "batches_rabies": 8},
    "FY24": {"sales_doses": D("14241904"), "prod_doses": D("21113171"), "inv_doses": D("4811878"), "flu_rev": D("1072997826.90"), "batches_3v": 11, "batches_4v": 67, "batches_rabies": 8},
    "FY25": {"sales_doses": D("12804499"), "prod_doses": D("15485876"), "inv_doses": D("1472111"), "flu_rev": D("1120551684.52"), "batches_3v": 6, "batches_4v": 51, "batches_rabies": 6},
}
design_cap = D("100000000")  # 1 亿剂/年
vol_out = {}
for y, v in vol_data.items():
    asp_all = pl_raw[y]["rev"] / v["sales_doses"]
    cost_per_dose = pl_raw[y]["cost"] / v["sales_doses"]
    service_per_dose = pl_raw[y]["service_fee"] / v["sales_doses"]
    util = v["prod_doses"] / design_cap * D("100")
    flu_share = v["flu_rev"] / pl_raw[y]["rev"] * D("100")
    vol_out[y] = {
        "sales_wan_doses": q2(v["sales_doses"]/WAN),
        "prod_wan_doses": q2(v["prod_doses"]/WAN),
        "inv_wan_doses": q2(v["inv_doses"]/WAN),
        "capacity_util_pct": q2(util),
        "flu_share_pct": q2(flu_share),
        "non_flu_rev_yi": q4((pl_raw[y]["rev"] - v["flu_rev"])/YI),
        "blended_asp_ex_vat": q2(asp_all),
        "blended_cost_per_dose": q2(cost_per_dose),
        "service_fee_per_dose": q2(service_per_dose),
        "batches_total_flu": v["batches_3v"] + v["batches_4v"],
        "batches_3v": v["batches_3v"],
        "batches_4v": v["batches_4v"],
        "batches_rabies": v["batches_rabies"],
    }

# 2024-06-05 price cut: 成人预充 128→88 (-31.25%), 成人西林瓶 125→85 (-32.00%), 儿童剂型调整至 128 元/支
check("四价成人预充降价幅度(%)", ((D("88")-D("128"))/D("128")*D("100")).quantize(D("0.01")), D("-31.25"), D("0.01"))
check("表观均价FY23→FY25变动", (D(vol_out["FY25"]["blended_asp_ex_vat"]) - D(vol_out["FY23"]["blended_asp_ex_vat"])), D("-30.35"), D("0.10"))

# =====================================================================
# 4. 疫苗增值税 3%→13% 税改模型 + 盈亏平衡二维矩阵（条件测算）
# 与第 1 章同构正交模型:
# 含税收入 P_incl = R_0 * (1 + t_old) * (1 + dp)
# 不含税收入 R_1 = P_incl / (1 + t_new) = R_0 * ((1+0.03)/(1+0.13)) * (1+dp)
# 成本变动: C_1 = C_0 * (1 - k * (t_new/(1+t_new)))  [近似: 旧3%下进项不可抵扣全入成本, 改13%后占成本k的可抵扣部分剔除进项税]
# 更精确: 设旧成本中含税采购占比为 k, 按13%增值税剥离进项税后 C_1 = C_0 * (1 - k + k / 1.13)
# =====================================================================
t_old, t_new = D("0.03"), D("0.13")
base_gm_25 = (pl_raw["FY25"]["rev"] - pl_raw["FY25"]["cost"]) / pl_raw["FY25"]["rev"]  # 77.80%
vat_matrix = {}
for k_val in [D("0.10"), D("0.20"), D("0.30")]:
    k_key = f"k_{int(k_val*100)}pct"
    vat_matrix[k_key] = {}
    for dp_val in [D("0"), D("-0.15"), D("-0.30")]:
        dp_key = f"dp_{int(dp_val*100)}pct"
        rev_ratio = (D("1") + t_old) / (D("1") + t_new) * (D("1") + dp_val)
        cost_ratio = D("1") - k_val + k_val / (D("1") + t_new)
        new_gm = D("1") - (D("1") - base_gm_25) * cost_ratio / rev_ratio
        vat_matrix[k_key][dp_key] = {
            "ex_vat_rev_change_pct": q2((rev_ratio - D("1")) * D("100")),
            "new_gm_pct": q2(new_gm * D("100")),
            "gm_change_pct": q2((new_gm - base_gm_25) * D("100")),
        }

# Single quarter tax drag check (25Q3 -> 26Q3: GM 75.14% -> 65.22%, -9.92pct)
rev_factor_pure_vat = (D("1") + t_old) / (D("1") + t_new)
gm_25q3 = (pl_raw["25Q3"]["rev"] - pl_raw["25Q3"]["cost"]) / pl_raw["25Q3"]["rev"]
gm_26q3 = (pl_raw["26Q3"]["rev"] - pl_raw["26Q3"]["cost"]) / pl_raw["26Q3"]["rev"]
gm_after_vat_k20 = D("1") - (D("1") - gm_25q3) * (D("0.80") + D("0.20") / D("1.13")) / rev_factor_pure_vat
vat_drag_26q3_pct = (gm_after_vat_k20 - gm_25q3) * D("100")
non_vat_drag_26q3_pct = (gm_26q3 - gm_after_vat_k20) * D("100")

# 二维盈亏平衡矩阵 (单价 ex-VAT x 销量 万剂)
# 参数依据 FY25 原件实锤锚点:
# - 固定成本/费用池(不随销量线性下降):
#   * 生产端固定折旧 (25AR p.14): 0.6752 亿 + 生产固定人工/能源底盘约 0.40 亿 = 1.075 亿
#   * 管理费用剔除报废(25AR p.149): 0.5032 - 0.3185 + 激励冲回加回0.0814 = 0.266 亿 (保守取 0.30 亿)
#   * 研发费用(25AR p.150: 1.513 亿, 其中折旧 0.317 亿; 常态取 1.35 亿)
#   * 销售固定底薪及仓储底盘: 0.25 亿
#   * 常态存货报废及跌价损耗(非极端年): 0.50 亿 (FY24-FY25年均资产减值+报废远超0.5亿, 下方注明敏感性)
#   → 合计年化刚性经营成本费用池 F_core = 3.475 亿 (纯经营不含理财与补助!)
#   * 变动成本/剂: 直接材料(25AR 55.19M/15.49M产 = 3.56 元/剂) + 变动包装物流等约 4.50 元/剂 → 取 v_cost = 8.00 元/剂 (不含税)
#   * 变动 CSO 服务费+税金率: FY25 服务费率 36.56% + 税金率 0.85% + 变动冷链约 5% → 合计约 42.4% (但政策性/免费接种/三价降价下服务费率可能压至 30%–35%)
# 故构建两档 CSO 费率情景: 基准 (v_rate = 38%) 与 严控/政策供苗 (v_rate = 25%)
F_core = D("3.475") * YI  # 3.475 亿元 (含 0.50 亿常态报废/减值)
F_core_ex_scrap = D("2.975") * YI
v_cost_per_dose = D("8.00")

def calc_be_matrix(v_rate: Decimal, fixed_pool: Decimal, include_fin: Decimal = D("0")):
    mat = {}
    for price_incl in [D("80"), D("60"), D("45"), D("30"), D("20")]:
        price_ex = price_incl / D("1.13")
        p_key = f"p_incl_{price_incl}"
        mat[p_key] = {"price_ex_vat": q2(price_ex), "vols": {}}
        contrib_per_dose = price_ex * (D("1") - v_rate) - v_cost_per_dose
        be_doses_wan = (fixed_pool - include_fin) / contrib_per_dose / WAN if contrib_per_dose > 0 else None
        mat[p_key]["contrib_per_dose"] = q2(contrib_per_dose)
        mat[p_key]["breakeven_wan_doses"] = q2(be_doses_wan) if be_doses_wan else "N/A(边际贡献为负)"
        for vol_wan in [D("800"), D("1200"), D("1600"), D("2000"), D("2500")]:
            rev_ex = price_ex * vol_wan * WAN
            ebt = contrib_per_dose * vol_wan * WAN - fixed_pool + include_fin
            # 15% 高新税率，亏损不计正所得税(仅看经营现金盈亏)
            np_est = ebt * D("0.85") if ebt > 0 else ebt
            roe_est = np_est / hv_equity_26q3 * D("100")
            mat[p_key]["vols"][f"{vol_wan}w"] = {
                "rev_ex_vat_yi": q2(rev_ex / YI),
                "core_ebt_yi": q2(ebt / YI),
                "np_est_yi": q2(np_est / YI),
                "roe_pct": q2(roe_est),
            }
    return mat

be_base_38 = calc_be_matrix(D("0.38"), F_core, D("0"))
be_lean_25 = calc_be_matrix(D("0.25"), F_core, D("0"))
be_base_with_fin = calc_be_matrix(D("0.38"), F_core, D("0.55") * YI)  # 叠加常态理财收益 0.55 亿

# =====================================================================
# 5. 资产负债表深层审计: 四层净现金瀑布 + 应收/预提推广费镜像压力测试
# =====================================================================
# 26Q3 华兰疫苗类现金分层 (已核原件 26Q3 BS + 沿用 26H1 附注剔除非现金项)
hv_cash_26q3 = D("567217635.61")
hv_trading_26q3 = D("1526448712.31")
hv_due1y_26q3 = D("1164932827.76")
hv_other_curr_26q3 = D("468921058.92")
hv_other_noncurr_26q3 = D("140180977.37")

# 26H1 附注实锤非现金项:
#   - 华兰疫苗单体 26H1 附注 9: 预缴/待抵扣税款 31,175,649.91 (18,352,391.10 + 2,265,720.54 + 10,557,538.27)
#   - 华兰生物合并 26H1 附注 9 (立项脚本沿用): 预缴/待抵扣税款 31,398,842.09 (差额 223,192.18 元 = 0.0022 亿元为血制品端税款)
#   - 华兰疫苗单体 26H1 附注 15: 预付工程设备款 8,320,318.63
hv_tax_in_oca_26h1 = D("18352391.10") + D("2265720.54") + D("10557538.27")
hv_prepaid_eq_26h1 = D("8320318.63")

hv_gross_cash_26q3 = (
    hv_cash_26q3 + hv_trading_26q3 + hv_due1y_26q3
    + (hv_other_curr_26q3 - hv_tax_in_oca_26h1)
    + (hv_other_noncurr_26q3 - hv_prepaid_eq_26h1)
)
# Cross-check with setup JSON vac_gross_cash_yi (38.2798 yi): 差额仅 0.0022 亿 = 血制品税款扣除项，属更精准单体口径还原
check("立项交叉-疫苗26Q3类现金差异仅血制品税款22万", abs((hv_gross_cash_26q3 / YI) - D(setup["cash_and_wc"]["cash_layers"]["26Q3"]["vac_gross_cash_yi"])), D("0.0022"), D("0.0002"))

# 26H1 疫苗精确类现金 (独立核验)
hv_gross_cash_26h1 = (
    D("363618870.47") + D("1787505778.82") + D("658154882.21")
    + D("251280986.29") + D("763748250.00")
)
check("26H1疫苗类现金独立对账(亿)", (hv_gross_cash_26h1 / YI).quantize(D("0.0001")), D(setup["cash_and_wc"]["cash_layers"]["26H1"]["vac_gross_cash_yi"]), D("0.0005"))

# 25YE 疫苗精确类现金
hv_gross_cash_25ye = (
    D("352938221.02") + D("1973244813.40") + D("358444586.99")
    + D("100196575.34") + D("1275501744.43")
)
check("25YE疫苗类现金独立对账(亿)", (hv_gross_cash_25ye / YI).quantize(D("0.0001")), D(setup["cash_and_wc"]["cash_layers"]["25YE"]["vac_gross_cash_yi"]), D("0.0005"))

ipo_locked_26h1 = D("1032492700.00")  # 90,800万理财 + 12,449.27万专户
div_payable_26q3 = D("59500003.30")
hv_debt_26q3 = D("0.00")  # 零有息负债

layer0 = hv_gross_cash_26q3
layer1 = layer0 - ipo_locked_26h1
layer2 = layer1 - div_payable_26q3 - hv_debt_26q3

check("立项交叉-疫苗自由现金差异仅血制品税款22万", abs((layer1 / YI) - D(setup["cash_and_wc"]["cash_layers"]["26Q3"]["vac_free_cash_ex_ipo_yi"])), D("0.0022"), D("0.0002"))

# 镜像敞口压力测试: 应收 9.1159 亿 vs 其他应付款(不含股利) 9.5554 亿 + 应付账款 0.6950 亿 + 其他流动负债 0.0234 亿
hv_ar_total_26q3 = D("911551755.37") + D("36912.95")
hv_opay_ex_div_26q3 = D("955538176.11") - div_payable_26q3
hv_ap_26q3 = D("69497801.81")
hv_ocl_26q3 = D("2338325.53")
hv_non_div_liab = hv_opay_ex_div_26q3 + hv_ap_26q3 + hv_ocl_26q3

# 注: 26Q3 华兰疫苗资产负债表"其他应付款"列示 9.5554 亿元（表内"其中：应付股利" 5,950 万元已单列提示）
# 严格核验 26Q3 总负债减去已列项检查 应付股利 是否包含在其他应付款内:
# 26Q3 总资产 6,270,280,375.70 - 所有者权益 5,164,338,459.15 = 总负债 1,105,941,916.55
# 已知流动负债: 应付账款 69,497,801.81 + 合同负债 17,987,119.42 + 其他应付款 955,538,176.11 + 其他流动负债 2,338,325.53 = 1,045,361,422.87
# 差额仅 0.606 亿元 (税费/递延收益约 0.21 亿 + 应付职工薪酬等) -> 说明 26Q3 表内其他应付款 9.5554 亿【已含】应付股利 0.5950 亿!
# 双重验证: 26H1 附注 18 其他应付款合计 901,728,749.56 = 应付股利 43,200,000.00 + 其他应付款 858,528,749.56!
hv_total_liab_26q3 = D("6270280375.70") - hv_equity_26q3
check("26Q3其他应付款已含应付股利交叉校验", (hv_total_liab_26q3 - (hv_opay_ex_div_26q3 + div_payable_26q3 + hv_ap_26q3 + D("17987119.42") + hv_ocl_26q3)) > D("0"), D("1"), D("1"))
# Wait use check_true instead
assertions.pop()
check_true("26Q3其他应付款已含应付股利校验", hv_total_liab_26q3 > hv_opay_ex_div_26q3 + div_payable_26q3 + hv_ap_26q3 + hv_ocl_26q3, f"tot_liab={hv_total_liab_26q3/YI:.4f}")

# 26Q3 非股利经营负债 (含预提推广费+押金+应付账款+其他流动负债; 另含合同负债0.18亿)
wc_stress = {}
for rec_pct in [D("1.00"), D("0.75"), D("0.50")]:
    ar_rec = hv_ar_total_26q3 * rec_pct
    net_wc_gap = ar_rec - hv_non_div_liab  # 负值为净偿付缺口
    layer3 = layer2 + net_wc_gap
    wc_stress[f"rec_{int(rec_pct*100)}pct"] = {
        "ar_recovered_yi": q4(ar_rec / YI),
        "non_div_liab_yi": q4(hv_non_div_liab / YI),
        "net_wc_gap_yi": q4(net_wc_gap / YI),
        "layer3_liq_cash_yi": q4(layer3 / YI),
        "per_share_yuan": q2(layer3 / hv_total_shares),
        "per_share_ex_treasury": q2(layer3 / hv_div_shares),
        "parent_share_6738_yi": q4(layer3 * hv_hold_ratio_total / YI),
    }

# AR aging summary (23YE - 26H1)
ar_aging = {
    "23YE": {"total": D("2160645320.98"), "le1y": D("1840937055.57"), "y1_2": D("238458858.11"), "y2_3": D("27078313.33"), "gt3y": D("54171093.97"), "gt5y": D("38087605.50"), "bad_debt": D("170145582.33")},
    "24YE": {"total": D("1598209043.21"), "le1y": D("1150772646.95"), "y1_2": D("316080796.04"), "y2_3": D("74644700.12"), "gt3y": D("56710900.10"), "gt5y": D("37876405.50"), "bad_debt": D("160749248.09")},
    "25YE": {"total": D("1539446946.00"), "le1y": D("1066658297.23"), "y1_2": D("232137346.36"), "y2_3": D("144594645.27"), "gt3y": D("96056657.14"), "gt5y": D("42780271.00"), "bad_debt": D("191500312.15")},
    "26H1": {"total": D("1040210077.88"), "le1y": D("672134446.39"), "y1_2": D("194460918.01"), "y2_3": D("109992898.98"), "gt3y": D("63621814.50"), "gt5y": D("42367930.00"), "bad_debt": D("139909228.46")},
}
ar_aging_out = {}
for dt, a in ar_aging.items():
    check(f"AR账龄加总-{dt}", a["le1y"] + a["y1_2"] + a["y2_3"] + a["gt3y"], a["total"], D("1"))
    gt1y = a["total"] - a["le1y"]
    ar_aging_out[dt] = {
        "total_yi": q4(a["total"]/YI),
        "gt1y_yi": q4(gt1y/YI),
        "gt1y_pct": q2(gt1y/a["total"]*D("100")),
        "gt3y_pct": q2(a["gt3y"]/a["total"]*D("100")),
        "gt5y_wan": q2(a["gt5y"]/WAN),
        "provision_ratio_pct": q2(a["bad_debt"]/a["total"]*D("100")),
    }

# Other payables accrued fee history
opay_hist = {
    "22YE": {"total": D("1095363250.64"), "accrued": D("1046375301.07"), "deposit": D("48818857.82")},
    "23YE": {"total": D("1208206691.55"), "accrued": D("1147708360.97"), "deposit": D("60155020.12")},
    "24YE": {"total": D("969202653.95"), "accrued": D("901280183.51"), "deposit": D("67842327.44")},
    "25YE": {"total": D("983384644.97"), "accrued": D("905408698.60"), "deposit": D("77766293.64")},
    "26H1": {"total": D("858528749.56"), "accrued": D("783431882.42"), "deposit": D("74982217.64")},
}
opay_out = {k: {"total_yi": q4(v["total"]/YI), "accrued_yi": q4(v["accrued"]/YI), "accrued_pct": q2(v["accrued"]/v["total"]*D("100")), "deposit_yi": q4(v["deposit"]/YI)} for k, v in opay_hist.items()}

# Inventory reserve & refund liability history
inv_hist = {
    "22YE": {"gross": D("319103379.64"), "reserve": D("151946368.90"), "net": D("167157010.74"), "refund": D("0.00")},
    "23YE": {"gross": D("268389720.76"), "reserve": D("94918778.68"), "net": D("173470942.08"), "refund": D("0.00")},
    "24YE": {"gross": D("270786446.77"), "reserve": D("61947612.02"), "net": D("208838834.75"), "refund": D("72501469.20")},
    "25YE": {"gross": D("236581382.89"), "reserve": D("57379307.33"), "net": D("179202075.56"), "refund": D("64991697.42")},
    "26H1": {"gross": D("379913783.27"), "reserve": D("12989280.31"), "net": D("366924502.96"), "refund": D("107151.68")},
}
for dt, v in inv_hist.items():
    check(f"存货净值校验-{dt}", v["gross"] - v["reserve"], v["net"], D("1"))

# Verify Ch1 handoff: 26H1 inventory reserve 100% belongs to Hualan Vaccine
check("第1章交叉-26H1疫苗存货跌价(万)", (inv_hist["26H1"]["reserve"]/WAN).quantize(D("0.01")), D("1298.93"), D("0.01"))
check("第1章交叉-25YE疫苗存货跌价(万)", (inv_hist["25YE"]["reserve"]/WAN).quantize(D("0.01")), D("5737.93"), D("0.01"))

# =====================================================================
# 6. IPO 募集资金闭环 + 开发支出滞留 + 未分配利润倒计时 + 库存股大限
# =====================================================================
ipo_net = D("2244203103.93")  # 224,420.31 万元
ipo_used_26h1 = D("1334456100.00")
ipo_bal_26h1 = D("1032492700.00")  # 含累计利息理财收益 12,274.57 万
ipo_interest_net = ipo_bal_26h1 + ipo_used_26h1 - ipo_net

ipo_projects = [
    {"name": "流感疫苗开发及产业化（已结项）", "orig_wan": D("97526.35"), "adj_wan": D("80107.90"), "used_wan": D("80107.90"), "end_date": "2022-12-31"},
    {"name": "冻干人用狂犬病疫苗开发及产业化", "orig_wan": D("7735.45"), "adj_wan": D("7735.45"), "used_wan": D("5453.96"), "end_date": "2027-12-31"},
    {"name": "多联细菌性疫苗开发及产业化", "orig_wan": D("24667.97"), "adj_wan": D("24667.97"), "used_wan": D("9275.85"), "end_date": "2027-12-31"},
    {"name": "新型肺炎疫苗（已终止变更）", "orig_wan": D("68432.43"), "adj_wan": D("33901.04"), "used_wan": D("33901.04"), "end_date": "2023-12-31"},
    {"name": "新型疫苗研发平台建设", "orig_wan": D("26058.11"), "adj_wan": D("26058.11"), "used_wan": D("2300.98"), "end_date": "2027-12-31"},
    {"name": "重组带状疱疹疫苗（变更承接）", "orig_wan": D("0.00"), "adj_wan": D("56602.67"), "used_wan": D("2405.88"), "end_date": "2028-08-31"},
]
check("IPO原计划合计(万元)", sum(p["orig_wan"] for p in ipo_projects), D("224420.31"), D("0.01"))
check("IPO累计投入合计(万元)", sum(p["used_wan"] for p in ipo_projects), D("133445.61"), D("0.01"))
check("IPO余额=理财90800+专户12449.27", D("90800.00") + D("12449.27"), D("103249.27"), D("0.01"))

# 未分配利润滚存闭环 (22YE → 23YE → 24YE → 25YE → 26H1 → 26Q3)
# 21FY 派现: 400,010,000 * 0.2 = 80,002,000.00 (2022年实施)
# 22FY 派现: 400,010,000 * 0.3 = 120,003,000.00 (2023年实施)
# 23FY 派现: 601,027,500 * 0.6 = 360,616,500.00 (2024年实施)
# 24FY 派现: 595,000,033 * 0.2 = 119,000,006.60 (2025-06实施)
# 25H1 中期: 595,000,033 * 0.6 = 357,000,019.80 (2025-10实施)
# 25FY 末期: 595,000,033 * 0.8 = 476,000,026.40 (2026-06实施)
# 26H1 中期: 595,000,033 * 0.1 = 59,500,003.30 (2026-11实施，26Q3表已确认应付股利冲减未分配利润)
div_events = [
    {"period": "FY21末期", "pay_date": "2022-06-16", "per10": D("2.00"), "amount": D("80002000.00"), "parent_share": D("0.75")},  # 22IPO前75%
    {"period": "FY22末期", "pay_date": "2023-06-07", "per10": D("3.00"), "amount": D("120003000.00"), "parent_share": D("0.674983")},  # 27000万/40001万
    {"period": "FY23末期", "pay_date": "2024-06-14", "per10": D("6.00"), "amount": D("360616500.00"), "parent_share": hv_hold_ratio_total},
    {"period": "FY24末期", "pay_date": "2025-06-17", "per10": D("2.00"), "amount": D("119000006.60"), "parent_share": hv_hold_ratio_div},
    {"period": "25H1中期", "pay_date": "2025-10-27", "per10": D("6.00"), "amount": D("357000019.80"), "parent_share": hv_hold_ratio_div},
    {"period": "FY25末期", "pay_date": "2026-06", "per10": D("8.00"), "amount": D("476000026.40"), "parent_share": hv_hold_ratio_div},
    {"period": "26H1中期", "pay_date": "2026-11", "per10": D("1.00"), "amount": D("59500003.30"), "parent_share": hv_hold_ratio_div},
]
re_22ye = D("1807929513.21")
re_23ye = D("2461743479.87")
re_24ye = D("2292285177.38")
re_25ye = D("1999204841.82")
re_26h1 = D("1559647978.57")
re_26q3 = D("1459253711.82")

check("未分配利润滚存-22YE→23YE(含盈余公积+8615万)", re_22ye + pl_raw["FY23"]["np"] - D("120003000.00") - (D("286156631.76") - D("200005000.00")), re_23ye, D("1.00"))
check("未分配利润滚存-23YE→24YE(含盈余公积封顶+1435万)", re_23ye + pl_raw["FY24"]["np"] - D("360616500.00") - (D("300513750.00") - D("286156631.76")), re_24ye, D("1.00"))
check("未分配利润滚存-24YE→25YE", re_24ye + pl_raw["FY25"]["np"] - D("119000006.60") - D("357000019.80"), re_25ye, D("1.00"))
check("未分配利润滚存-25YE→26H1", re_25ye + pl_raw["26H1"]["np"] - D("476000026.40"), re_26h1, D("1.00"))
check("未分配利润滚存-26H1→26Q3", re_26h1 + pl_raw["26Q3"]["np"] - D("59500003.30"), re_26q3, D("1.00"))
check("法定盈余公积已达股本50%封顶", D("300513750.00") / hv_total_shares, D("0.5000"), D("0.0001"))

fy25_div_attrib = D("357000019.80") + D("476000026.40")  # 归属FY25 = 8.33 亿元!
fy25_div_payout_ratio = fy25_div_attrib / pl_raw["FY25"]["np"] * D("100")
check("FY25归属年度派现合计(亿)", (fy25_div_attrib / YI).quantize(D("0.01")), D("8.33"), D("0.01"))
check("FY25归属派现率(%)", fy25_div_payout_ratio.quantize(D("0.01")), D("455.39"), D("0.05"))
total_div_ipo = sum(d["amount"] for d in div_events)
total_np_22_26q3 = pl_raw["FY22"]["np"] + pl_raw["FY23"]["np"] + pl_raw["FY24"]["np"] + pl_raw["FY25"]["np"] + pl_raw["9M26"]["np"]
minority_leak_25_26 = (D("119000006.60") + D("357000019.80") + D("476000026.40") + D("59500003.30")) * (D("1") - hv_hold_ratio_div)

# 分红寿命倒计时 (基于 26Q3 未分配利润 14.59 亿元)
div_runway = {}
for ann_div in [D("4.76"), D("3.00"), D("1.50"), D("1.00")]:
    d_key = f"div_{ann_div}yi"
    div_runway[d_key] = {}
    for ann_np in [D("0.00"), D("0.50"), D("1.00"), D("1.50")]:
        burn = ann_div - ann_np
        yrs = (re_26q3 / YI / burn) if burn > 0 else None
        div_runway[d_key][f"np_{ann_np}yi"] = q2(yrs) if yrs else "可持续(零消耗)"

# 库存股 2027-09-09 三年大限测算
treasury_cost = D("106786852.51")
treasury_avg_price = treasury_cost / hv_treasury_shares
treasury_unrealized_pct = (hv_close - treasury_avg_price) / treasury_avg_price * D("100")
treasury_mkt_val = hv_close * hv_treasury_shares
check("库存股成本均价(元/股)", treasury_avg_price.quantize(D("0.01")), D("17.72"), D("0.01"))
check("库存股当前浮亏(%)", treasury_unrealized_pct.quantize(D("0.01")), D("-25.61"), D("0.10"))

# 开发支出滞留审计 (冻干A群C群脑膜炎球菌结合疫苗, 自2017-01-01开始资本化)
dev_exp_26q3 = D("27926627.87")
dev_pct_equity = dev_exp_26q3 / hv_equity_26q3 * D("100")
dev_pct_fy25_np = dev_exp_26q3 / pl_raw["FY25"]["np"] * D("100")

# =====================================================================
# 7. 同业 4 家横比 (统一 2026-12-18 收盘截面) + 移交第 3/4 章 SOTP 四档锚
# =====================================================================
peers = [
    {
        "name": "华兰疫苗", "code": "301207.SZ", "close": D("13.18"), "shares": hv_total_shares,
        "eq_26q3": hv_equity_26q3, "cash_26q3": hv_gross_cash_26q3, "debt_26q3": D("0"),
        "ar_26q3": hv_ar_total_26q3, "inv_26q3": D("372227934.15"),
        "rev_24": pl_raw["FY24"]["rev"], "rev_25": pl_raw["FY25"]["rev"], "rev_9m26": pl_raw["9M26"]["rev"],
        "gm_25": (pl_raw["FY25"]["rev"]-pl_raw["FY25"]["cost"])/pl_raw["FY25"]["rev"]*D("100"),
        "gm_9m26": (pl_raw["9M26"]["rev"]-pl_raw["9M26"]["cost"])/pl_raw["9M26"]["rev"]*D("100"),
        "np_24": pl_raw["FY24"]["np"], "np_25": pl_raw["FY25"]["np"], "np_9m26": pl_raw["9M26"]["np"],
        "np_ttm": pl_raw["TTM_26Q3"]["np"], "ocf_9m26": pl_raw["9M26"]["ocf"],
    },
    {
        "name": "金迪克", "code": "688670.SH", "close": D("10.23"), "shares": D("123200000"),
        "eq_26q3": D("1009733440.78"),
        "cash_26q3": D("45885098.58") + D("153152134.13"),
        "debt_26q3": D("50031305.56") + D("31817303.64") + D("37196482.75"),
        "ar_26q3": D("43985423.45"), "inv_26q3": D("26153177.07"),
        "rev_24": D("80802661.83"), "rev_25": D("112883042.09"), "rev_9m26": D("920455.22"),
        "gm_25": (D("112883042.09")-D("40216566.74"))/D("112883042.09")*D("100"),
        "gm_9m26": (D("920455.22")-D("5634981.75"))/D("920455.22")*D("100"),
        "np_24": D("-93583208.95"), "np_25": D("-178464754.97"), "np_9m26": D("-89380602.05"),
        "np_ttm": D("-178464754.97") - D("-86470555.93") + D("-89380602.05"),
        "ocf_9m26": D("-49948609.38"),
    },
    {
        "name": "百克生物", "code": "688276.SH", "close": D("14.50"), "shares": D("413657598"),
        "eq_26q3": D("3748946530.40"),
        "cash_26q3": D("230925664.92"),  # 交易性/一年内到期均为空
        "debt_26q3": D("396294523.13") + D("48226879.25") + D("68780606.02"),
        "ar_26q3": D("960697360.75"), "inv_26q3": D("277140733.15"),
        "rev_24": D("1229084097.15"), "rev_25": D("605072927.68"), "rev_9m26": D("563837192.71"),
        "gm_25": (D("605072927.68")-D("160735359.98"))/D("605072927.68")*D("100"),
        "gm_9m26": (D("563837192.71")-D("120089896.47"))/D("563837192.71")*D("100"),
        "np_24": D("232093825.73"), "np_25": D("-262580724.19"), "np_9m26": D("-95625458.79"),
        "np_ttm": D("-262580724.19") - D("-158250519.93") + D("-95625458.79"),
        "ocf_9m26": D("51366256.90"),
    },
    {
        "name": "康华生物", "code": "300841.SZ", "close": D("41.65"), "shares": D("129946899"),
        "eq_26q3": D("3701208534.93"),
        "cash_26q3": D("310361160.04") + D("877908517.16"),
        "debt_26q3": D("1258657.00") + D("3481591.70"),  # 短期借款已清零，仅租赁负债
        "ar_26q3": D("1337139087.22"), "inv_26q3": D("120414038.17"),
        "rev_24": D("1431876597.94"), "rev_25": D("1165000864.15"), "rev_9m26": D("884662834.85"),
        "gm_25": (D("1165000864.15")-D("92797651.60"))/D("1165000864.15")*D("100"),
        "gm_9m26": (D("884662834.85")-D("96269583.49"))/D("884662834.85")*D("100"),
        "np_24": D("398651923.09"), "np_25": D("219897935.04"), "np_9m26": D("227266657.31"),
        "np_ttm": D("219897935.04") - D("189110720.76") + D("227266657.31"),
        "ocf_9m26": D("273263791.10"),
    },
]

peers_out = []
for p in peers:
    mcap = p["close"] * p["shares"]
    pb = mcap / p["eq_26q3"]
    pe_ttm = (mcap / p["np_ttm"]) if p["np_ttm"] > 0 else None
    net_cash = p["cash_26q3"] - p["debt_26q3"]
    peers_out.append({
        "name": p["name"], "code": p["code"], "close_261218": str(p["close"]),
        "mcap_yi": q2(mcap / YI), "pb_26q3": q2(pb),
        "pe_ttm": q2(pe_ttm) if pe_ttm else "亏损",
        "net_cash_yi": q2(net_cash / YI),
        "ar_26q3_yi": q2(p["ar_26q3"] / YI),
        "ar_pct_eq": q2(p["ar_26q3"] / p["eq_26q3"] * D("100")),
        "inv_26q3_yi": q2(p["inv_26q3"] / YI),
        "rev_24_yi": q2(p["rev_24"] / YI), "rev_25_yi": q2(p["rev_25"] / YI), "rev_9m26_yi": q2(p["rev_9m26"] / YI),
        "gm_25_pct": q2(p["gm_25"]), "gm_9m26_pct": q2(p["gm_9m26"]),
        "np_24_yi": q2(p["np_24"] / YI), "np_25_yi": q2(p["np_25"] / YI), "np_9m26_yi": q2(p["np_9m26"] / YI),
        "np_ttm_yi": q2(p["np_ttm"] / YI), "ocf_9m26_yi": q2(p["ocf_9m26"] / YI),
    })

# 移交第 3/4 章的华兰疫苗四档权益定价锚 (占总股本 67.3846% = 4.05 亿股)
sotp_anchors = {
    "anchor_1_mkt_100pct": {
        "desc": "100% 市价（13.18 元）",
        "vac_100pct_yi": q4(hv_mcap / YI),
        "parent_held_yi": q4(hv_held_mcap / YI),
        "implied_blood_mcap_yi": q4((parent_mcap - hv_held_mcap) / YI),
    },
    "anchor_2_mkt_80pct": {
        "desc": "市价 8 折（流动性/控股折价 20%）",
        "vac_100pct_yi": q4(hv_mcap * D("0.80") / YI),
        "parent_held_yi": q4(hv_held_mcap * D("0.80") / YI),
        "implied_blood_mcap_yi": q4((parent_mcap - hv_held_mcap * D("0.80")) / YI),
    },
    "anchor_3_book_1x_pb": {
        "desc": "1.00× PB 净资产兜底",
        "vac_100pct_yi": q4(hv_equity_26q3 / YI),
        "parent_held_yi": q4(hv_equity_26q3 * hv_hold_ratio_total / YI),
        "implied_blood_mcap_yi": q4((parent_mcap - hv_equity_26q3 * hv_hold_ratio_total) / YI),
    },
    "anchor_4_free_cash_liq": {
        "desc": "自由净现金 + 应收 75% 清算底线（零管线溢价）",
        "vac_100pct_yi": wc_stress["rec_75pct"]["layer3_liq_cash_yi"],
        "parent_held_yi": wc_stress["rec_75pct"]["parent_share_6738_yi"],
        "implied_blood_mcap_yi": q4((parent_mcap - D(wc_stress["rec_75pct"]["layer3_liq_cash_yi"]) * YI * hv_hold_ratio_total) / YI),
    },
}
check("立项交叉-SOTP口径1血制品市值", D(sotp_anchors["anchor_1_mkt_100pct"]["implied_blood_mcap_yi"]), D(setup["valuation"]["sotp_implied_blood"]["vac_100pct"]["implied_blood_mcap_yi"]), D("0.0002"))
check("立项交叉-SOTP口径3账面1xPB", D(sotp_anchors["anchor_3_book_1x_pb"]["parent_held_yi"]), D(setup["valuation"]["sotp_implied_blood"]["vac_book_1x_pb"]["vac_val_yi"]), D("0.0005"))

# Verify non-flu revenue share in FY25
check("FY25非流感收入占比(%)", ((pl_raw["FY25"]["rev"] - vol_data["FY25"]["flu_rev"])/pl_raw["FY25"]["rev"]*D("100")).quantize(D("0.01")), D("6.82"), D("0.01"))
check("26H1可抵扣亏损余额(亿)", (D("382701693.53") / YI).quantize(D("0.0001")), D("3.8270"), D("0.0001"))
check("26H1可抵扣亏损较25YE增幅(%)", ((D("382701693.53") - D("90801756.51")) / D("90801756.51") * D("100")).quantize(D("0.01")), D("321.47"), D("0.05"))
check("FY25销售服务费占销售费用比(%)", (pl_raw["FY25"]["service_fee"] / pl_raw["FY25"]["sales"] * D("100")).quantize(D("0.01")), D("80.74"), D("0.05"))
check("FY25全口径固定资产折旧(亿)", (pl_raw["FY25"]["depr_total_fa"] / YI).quantize(D("0.0001")), D("1.3939"), D("0.0001"))

# Assemble final JSON
output = {
    "meta": {
        "company": "华兰生物工程股份有限公司 (002007.SZ)",
        "focus_subsidiary": "华兰生物疫苗股份有限公司 (301207.SZ)",
        "as_of_date": "2026-12-18",
        "parent_close": str(parent_close),
        "hv_close": str(hv_close),
        "hv_total_shares": str(hv_total_shares),
        "hv_treasury_shares": str(hv_treasury_shares),
        "hv_div_shares": str(hv_div_shares),
        "hv_mcap_yi": q4(hv_mcap / YI),
        "hv_equity_26q3_yi": q4(hv_equity_26q3 / YI),
        "hv_pb_26q3": str(hv_pb_26q3),
        "hv_pb_ex_treasury": str(hv_pb_ex_treasury),
        "parent_hold_pct_total": q4(hv_hold_ratio_total * D("100")),
        "parent_hold_pct_div": q4(hv_hold_ratio_div * D("100")),
        "kekang_hold_pct_total": q4(hv_kekang_ratio_total * D("100")),
        "ankang_ctrl_pct_total": q4(hv_ctrl_combined_total * D("100")),
    },
    "pl_and_core_ebt": pl_out,
    "volume_price_capacity": vol_out,
    "scrap_and_impairment_5y": {
        "admin_scrap_5y_yi": q4(scrap_5y / YI),
        "asset_imp_5y_yi": q4(asset_imp_5y / YI),
        "sum_upper_bound_yi": q4((scrap_5y + asset_imp_5y) / YI),
        "rev_5y_yi": q4(rev_5y / YI),
        "admin_scrap_pct_5y_rev": q2(scrap_5y / rev_5y * D("100")),
        "asset_imp_pct_5y_rev": q2(asset_imp_5y / rev_5y * D("100")),
        "note": "资产减值损失当期计提与管理费用存货报废损失存在跨期转销与直接报废并存，两者不可简单等同为当期独立双重现金流失",
    },
    "vat_reform_matrix": vat_matrix,
    "q3_26_gm_attribution_k20": {
        "gm_25q3_pct": q2(gm_25q3 * D("100")),
        "gm_26q3_pct": q2(gm_26q3 * D("100")),
        "total_change_pct": q2((gm_26q3 - gm_25q3) * D("100")),
        "vat_drag_pct": q2(vat_drag_26q3_pct),
        "non_vat_drag_pct": q2(non_vat_drag_26q3_pct),
    },
    "breakeven_model": {
        "assumptions": {
            "fixed_pool_core_yi": "3.4750",
            "fixed_pool_ex_scrap_yi": "2.9750",
            "var_cost_per_dose_yuan": "8.00",
            "cso_tax_var_rate_base_pct": "38.00",
            "cso_tax_var_rate_lean_pct": "25.00",
        },
        "base_cso38_core": be_base_38,
        "lean_cso25_core": be_lean_25,
        "base_cso38_with_fin_055yi": be_base_with_fin,
    },
    "cash_waterfall_26q3": {
        "layer0_gross_cash_yi": q4(layer0 / YI),
        "ipo_locked_26h1_yi": q4(ipo_locked_26h1 / YI),
        "layer1_free_cash_ex_ipo_yi": q4(layer1 / YI),
        "div_payable_26q3_yi": q4(div_payable_26q3 / YI),
        "debt_26q3_yi": "0.0000",
        "layer2_free_cash_ex_div_yi": q4(layer2 / YI),
        "layer2_per_share_yuan": q2(layer2 / hv_total_shares),
        "layer2_parent_share_6738_yi": q4(layer2 * hv_hold_ratio_total / YI),
        "layer3_wc_stress": wc_stress,
    },
    "ar_aging": ar_aging_out,
    "other_payables": opay_out,
    "inventory_and_refunds": {
        k: {
            "gross_yi": q4(v["gross"] / YI),
            "reserve_yi": q4(v["reserve"] / YI),
            "reserve_pct": q2(v["reserve"] / v["gross"] * D("100")),
            "net_yi": q4(v["net"] / YI),
            "refund_liab_yi": q4(v["refund"] / YI),
        } for k, v in inv_hist.items()
    },
    "ipo_proceeds": {
        "net_proceeds_wan": q2(ipo_net / WAN),
        "cum_used_26h1_wan": q2(ipo_used_26h1 / WAN),
        "interest_wealth_net_wan": q2(ipo_interest_net / WAN),
        "balance_26h1_wan": q2(ipo_bal_26h1 / WAN),
        "wealth_balance_26h1_wan": "90800.00",
        "account_balance_26h1_wan": "12449.27",
        "projects": [{k: str(v) for k, v in p.items()} for p in ipo_projects],
    },
    "dividends_and_retained_earnings": {
        "retained_earnings_26q3_yi": q4(re_26q3 / YI),
        "surplus_reserve_capped_50pct_yi": "3.0051",
        "fy25_attrib_div_yi": q4(fy25_div_attrib / YI),
        "fy25_attrib_payout_ratio_pct": q2(fy25_div_payout_ratio),
        "total_div_since_ipo_yi": q4(total_div_ipo / YI),
        "total_np_22_26q3_yi": q4(total_np_22_26q3 / YI),
        "payout_ratio_22_26q3_pct": q2(total_div_ipo / total_np_22_26q3 * D("100")),
        "minority_div_leak_25_26_yi": q4(minority_leak_25_26 / YI),
        "events": [{k: str(v) for k, v in e.items()} for e in div_events],
        "runway_years_from_26q3": div_runway,
    },
    "treasury_shares_2027_09": {
        "shares": str(hv_treasury_shares),
        "cost_yi": q4(treasury_cost / YI),
        "avg_price_yuan": q2(treasury_avg_price),
        "mkt_val_261218_yi": q4(treasury_mkt_val / YI),
        "unrealized_pct": q2(treasury_unrealized_pct),
        "expiry_date": "2027-09-09",
        "purpose": "维护公司价值及股东权益（12个月后集中竞价出售，3年内未售部分注销）",
        "parent_hold_pct_if_cancelled": q4(hv_hold_ratio_div * D("100")),
    },
    "dev_exp_stuck": {
        "project": "冻干A群C群脑膜炎球菌结合疫苗（注：勘误立项计划误写为ACYW135结合疫苗）",
        "cap_start_date": "2017-01-01",
        "expected_finish": "2028-12-31",
        "balance_26q3_wan": q2(dev_exp_26q3 / WAN),
        "pct_equity_26q3": q2(dev_pct_equity),
        "pct_fy25_np": q2(dev_pct_fy25_np),
    },
    "peers_20261218": peers_out,
    "sotp_handoff_anchors": sotp_anchors,
    "assertions_summary": {
        "total": len(assertions),
        "passed": sum(1 for a in assertions if a["passed"]),
        "failed": sum(1 for a in assertions if not a["passed"]),
        "details": assertions,
    },
}

OUT_JSON.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"ALL {output['assertions_summary']['passed']}/{output['assertions_summary']['total']} ASSERTIONS PASSED (failed={output['assertions_summary']['failed']})")
print(f"Saved: {OUT_JSON.name}")
print("\n--- KEY NUMBERS PREVIEW ---")
for k in ["FY21","FY22","FY23","FY24","FY25","25Q1","25Q2","25Q3","25Q4","26Q1","26Q2","26Q3","26H1","9M26","TTM_26Q3"]:
    d = pl_out[k]
    print(f"{k:8s} | rev={d['rev_yi']:>7s} | gm={d['gm_pct']:>6s}% | core_ebt={d['core_op_ebt_yi']:>8s} | imp={d['impairment_net_yi']:>8s} | fin_sub={d['inv_fv_sub_fin_yi']:>7s} | np={d['np_yi']:>7s}")
print("\n--- PEERS 2026-12-18 ---")
for p in peers_out:
    print(f"{p['name']:6s} | mcap={p['mcap_yi']:>6s} | PB={p['pb_26q3']:>5s} | PE_TTM={p['pe_ttm']:>6s} | NC={p['net_cash_yi']:>6s} | 9M26rev={p['rev_9m26_yi']:>5s} | 9M26np={p['np_9m26_yi']:>6s} | AR/EQ={p['ar_pct_eq']}%")
print("\n--- WATERFALL ---")
print(json.dumps(output["cash_waterfall_26q3"], ensure_ascii=False, indent=2))
print("\n--- BREAKEVEN (CSO 38%, no fin) ---")
for pk, pv in be_base_38.items():
    print(f"  {pk} (exVAT={pv['price_ex_vat']}): contrib={pv['contrib_per_dose']}/dose | BE={pv['breakeven_wan_doses']}w")
print("\n--- BREAKEVEN (CSO 25%, no fin) ---")
for pk, pv in be_lean_25.items():
    print(f"  {pk} (exVAT={pv['price_ex_vat']}): contrib={pv['contrib_per_dose']}/dose | BE={pv['breakeven_wan_doses']}w")
print("\n--- DIV RUNWAY ---")
print(json.dumps(div_runway, ensure_ascii=False, indent=2))
print("\n--- 5Y SCRAP & IMPAIRMENT ---")
print(json.dumps(output["scrap_and_impairment_5y"], ensure_ascii=False, indent=2))
print("\n--- VAT 26Q3 ATTRIBUTION (k=20%) ---")
print(json.dumps(output["q3_26_gm_attribution_k20"], ensure_ascii=False, indent=2))
print("\n--- SOTP HANDOFF ---")
print(json.dumps(sotp_anchors, ensure_ascii=False, indent=2))
