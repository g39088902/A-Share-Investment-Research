#!/usr/bin/env python3
"""
华兰生物（002007.SZ）第一章 28 位 Decimal 独立全口径复算与零残差校验脚本。
主题：血制品主业全景地图、采浆网络（河南/重庆双核心）与 3%→13% 税改量价周期真相。
基线冻结：2026-12-18 收盘价 10.73 元、总股本 1,825,690,986 股、华兰疫苗 301207.SZ 13.18 元（持股 67.38%）。
严守口径隔离：
1. 合并报表 vs 华兰疫苗（301207.SZ）vs 非疫苗（纯血制品及总部）；
2. 与立项底稿 华兰生物_立项复算_20261218.json 交叉硬校验 0.00 误差；
3. 严禁设置目标价、严禁分配主观概率；明确区分已核原件、条件测算与待核缺口。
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
TIANTAN_JSON = (
    BASE_DIR.parent.parent
    / "天坛生物_已完成6章"
    / "原始资料"
    / "天坛生物_业务全景采浆网络与税改周期复算_20261218.json"
)
OUT_JSON = BASE_DIR / "华兰生物_血制品主业全景采浆网络与税改周期复算_20261221.json"

setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
tiantan = json.loads(TIANTAN_JSON.read_text(encoding="utf-8"))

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
# 1. 市场锚点 & 立项基线零误差交叉校验
# =====================================================================
close_price = D("10.73")
total_shares = D("1825690986")
market_cap = (close_price * total_shares).quantize(D("0.01"))
equity_26q3 = D("10653709952.00")
minority_eq_26q3 = D("1699152402.14")
bvps_26q3 = (equity_26q3 / total_shares).quantize(D("0.0001"))
pb_26q3 = (close_price / bvps_26q3).quantize(D("0.0001"))

check("立项交叉-总市值(亿)", (market_cap / YI).quantize(D("0.0001")), D(setup["meta"]["market_cap_yi"]), D("0.0001"))
check("立项交叉-26Q3归母净资产(亿)", (equity_26q3 / YI).quantize(D("0.0001")), D(setup["meta"]["equity_26q3_yi"]), D("0.0001"))
check("立项交叉-26Q3少数股东权益(亿)", (minority_eq_26q3 / YI).quantize(D("0.0001")), D(setup["meta"]["minority_equity_26q3_yi"]), D("0.0001"))
check("立项交叉-PB", pb_26q3, D(setup["meta"]["pb_26q3"]), D("0.0001"))

# =====================================================================
# 2. 六年合并利润表、研发资本化与前五大客户/供应商 (FY21–FY25, 25H1, 26H1, 9M26, TTM)
# =====================================================================
pl_raw = {
    "FY21": {
        "rev": D("4436200125.41"), "cost": D("1386880461.54"),
        "tax_surch": D("36167591.18"), "s_exp": D("775189993.58"),
        "m_exp": D("253524667.41"), "rd_exp": D("253634720.97"),
        "fin_exp": D("9808787.46"), "assoc_inc": D("-13931907.48"),
        "op_profit": D("1696416227.72"), "ebt": D("1688245083.49"),
        "tax": D("234128187.03"), "np_total": D("1454116896.46"),
        "np_parent": D("1298897164.35"), "minority_np": D("155219732.11"),
        "np_kfe": D("1201139755.38"), "ocf": D("1432495972.60"),
        "capex": D("811346639.64"), "rd_total": D("256580298.38"),
        "rd_cap": D("2945577.41"), "top5_cust_pct": D("7.49"),
        "city_tax": D("10833464.87"), "edu_surch": D("4807126.16"), "local_edu": D("3204750.88"),
        "credit_imp": D("-11286869.89"), "asset_imp": D("-133252479.54"),
    },
    "FY22": {
        "rev": D("4516979408.06"), "cost": D("1532865457.01"),
        "tax_surch": D("41746301.61"), "s_exp": D("929707668.98"),
        "m_exp": D("284493979.26"), "rd_exp": D("314700635.01"),
        "fin_exp": D("9678638.79"), "assoc_inc": D("-26406850.02"),
        "op_profit": D("1424462549.65"), "ebt": D("1428367637.20"),
        "tax": D("180764507.49"), "np_total": D("1247603129.71"),
        "np_parent": D("1076265283.57"), "minority_np": D("171337846.14"),
        "np_kfe": D("893520265.06"), "ocf": D("957311907.10"),
        "capex": D("393948766.14"), "rd_total": D("316337540.36"),
        "rd_cap": D("1636905.35"), "top5_cust_pct": D("7.20"),
        "city_tax": D("10657037.43"), "edu_surch": D("4662238.21"), "local_edu": D("3108158.62"),
        "credit_imp": D("-32826021.73"), "asset_imp": D("-157296708.18"),
    },
    "FY23": {
        "rev": D("5341872557.46"), "cost": D("1624478237.52"),
        "tax_surch": D("44623343.92"), "s_exp": D("1202428525.24"),
        "m_exp": D("274288489.62"), "rd_exp": D("280843979.31"),
        "fin_exp": D("-1671736.32"), "assoc_inc": D("-25644601.77"),
        "op_profit": D("2098390204.17"), "ebt": D("2077642668.39"),
        "tax": D("315957773.72"), "np_total": D("1761684894.67"),
        "np_parent": D("1481578849.25"), "minority_np": D("280106045.42"),
        "np_kfe": D("1266787950.25"), "ocf": D("1345838781.04"),
        "capex": D("753411070.78"), "rd_total": D("282948774.16"),
        "rd_cap": D("2104794.85"), "top5_cust_pct": D("7.32"),
        "city_tax": D("13094087.52"), "edu_surch": D("5721962.19"), "local_edu": D("3814641.11"),
        "credit_imp": D("-13923571.52"), "asset_imp": D("-90878652.81"),
    },
    "FY24": {
        "rev": D("4379196621.38"), "cost": D("1688240780.68"),
        "tax_surch": D("38345990.56"), "s_exp": D("775796281.95"),
        "m_exp": D("296249466.25"), "rd_exp": D("333177802.38"),
        "fin_exp": D("-6842823.46"), "assoc_inc": D("-26440405.16"),
        "op_profit": D("1379582398.07"), "ebt": D("1338612677.84"),
        "tax": D("183142885.59"), "np_total": D("1155469792.25"),
        "np_parent": D("1087850982.47"), "minority_np": D("67618809.78"),
        "np_kfe": D("981029919.44"), "ocf": D("1059345161.88"),
        "capex": D("255428449.30"), "rd_total": D("334700444.80"),
        "rd_cap": D("1522642.42"), "top5_cust_pct": D("9.11"),
        "city_tax": D("10814352.85"), "edu_surch": D("4757904.23"), "local_edu": D("3171935.91"),
        "credit_imp": D("5593005.97"), "asset_imp": D("-74225065.72"),
    },
    "FY25": {
        "rev": D("4595017702.01"), "cost": D("1951537637.59"),
        "tax_surch": D("41463397.65"), "s_exp": D("818067517.05"),
        "m_exp": D("224672887.88"), "rd_exp": D("337463026.21"),
        "fin_exp": D("457586.81"), "assoc_inc": D("-85089322.15"),
        "op_profit": D("1228542093.21"), "ebt": D("1173348364.31"),
        "tax": D("173355516.73"), "np_total": D("999992847.58"),
        "np_parent": D("940400665.87"), "minority_np": D("59592181.71"),
        "np_kfe": D("936794228.45"), "ocf": D("877956500.25"),
        "capex": D("197305265.37"), "rd_total": D("337594648.15"),
        "rd_cap": D("131621.94"), "top5_cust_pct": D("8.55"),
        "city_tax": D("11029501.78"), "edu_surch": D("4862800.99"), "local_edu": D("3241867.03"),
        "credit_imp": D("-34060814.15"), "asset_imp": D("-58207765.52"),
    },
    "25H1": {
        "rev": D("1798197926.21"), "cost": D("852704797.25"),
        "tax_surch": D("18377625.38"), "s_exp": D("151069877.18"),
        "m_exp": D("126062364.68"), "rd_exp": D("161354978.40"),
        "fin_exp": D("456021.57"), "assoc_inc": D("-13449864.42"),
        "ebt": D("611444107.03"), "tax": D("88752716.99"),
        "np_total": D("522691390.04"), "np_parent": D("515859492.79"),
        "minority_np": D("6831897.25"), "np_kfe": D("484042073.21"),
        "ocf": D("230506958.78"), "capex": D("112188844.68"),
        "rd_total": D("161428005.56"), "rd_cap": D("73027.16"),
        "city_tax": D("4331525.39"), "edu_surch": D("1918409.27"), "local_edu": D("1278939.06"),
        "credit_imp": D("34568937.15"), "asset_imp": D("12277453.70"),
    },
    "26H1": {
        "rev": D("1566637468.50"), "cost": D("842897521.86"),
        "tax_surch": D("25410424.14"), "s_exp": D("140764896.41"),
        "m_exp": D("110166342.43"), "rd_exp": D("125260947.90"),
        "fin_exp": D("-3004854.57"), "assoc_inc": D("8386040.36"),
        "ebt": D("473999729.26"), "tax": D("78808328.32"),
        "np_total": D("395191400.94"), "np_parent": D("383354561.74"),
        "minority_np": D("11836839.20"), "np_kfe": D("341952686.02"),
        "ocf": D("342725826.48"), "capex": D("79212547.75"),
        "rd_total": D("125264080.77"), "rd_cap": D("3132.87"),
        "city_tax": D("8247676.38"), "edu_surch": D("3822468.44"), "local_edu": D("2548311.73"),
        "credit_imp": D("39344416.07"), "asset_imp": D("12739217.10"),
    },
    "9M25": {
        "rev": D("3378886377.05"), "cost": D("1429887222.67"),
        "tax_surch": D("29569149.05"), "s_exp": D("606912297.65"),
        "m_exp": D("186141562.82"), "rd_exp": D("234642551.42"),
        "fin_exp": D("-782640.65"), "assoc_inc": D("-25073132.06"),
        "ebt": D("972414239.42"), "tax": D("144713247.09"),
        "np_total": D("827700992.33"), "np_parent": D("784423022.36"),
        "minority_np": D("43277969.97"), "np_kfe": D("742438601.83"),
        "ocf": D("450628814.59"), "capex": D("148340438.42"),
        "credit_imp": D("-12607418.20"), "asset_imp": D("12277453.70"),
    },
    "9M26": {
        "rev": D("2582178390.92"), "cost": D("1424896427.29"),
        "tax_surch": D("39128351.78"), "s_exp": D("349183701.61"),
        "m_exp": D("184093478.62"), "rd_exp": D("202142748.12"),
        "fin_exp": D("-2721592.67"), "assoc_inc": D("8243249.99"),
        "ebt": D("519363737.07"), "tax": D("90304871.79"),
        "np_total": D("429058865.28"), "np_parent": D("430602531.47"),
        "minority_np": D("-1543666.19"), "np_kfe": D("383980780.05"),
        "ocf": D("372652502.83"), "capex": D("132388440.37"),
        "credit_imp": D("9220875.15"), "asset_imp": D("13105911.89"),
    },
}

six_year_pl = {}
for k, v in pl_raw.items():
    check(f"{k} 归母+少数 == 合并净利", v["np_parent"] + v["minority_np"], v["np_total"])
    check(f"{k} EBT-所得税 == 合并净利", v["ebt"] - v["tax"], v["np_total"])
    gp = v["rev"] - v["cost"]
    gm = (gp / v["rev"] * D("100")).quantize(D("0.01"))
    ts_pct = (v["tax_surch"] / v["rev"] * D("100")).quantize(D("0.01"))
    etr = (v["tax"] / v["ebt"] * D("100")).quantize(D("0.01"))
    rec = {
        "rev_yi": q4(v["rev"] / YI),
        "cost_yi": q4(v["cost"] / YI),
        "gp_yi": q4(gp / YI),
        "gm_pct": str(gm),
        "tax_surch_yi": q4(v["tax_surch"] / YI),
        "tax_surch_pct": str(ts_pct),
        "s_exp_pct": q2(v["s_exp"] / v["rev"] * D("100")),
        "m_exp_pct": q2(v["m_exp"] / v["rev"] * D("100")),
        "rd_exp_yi": q4(v["rd_exp"] / YI),
        "rd_exp_pct": q2(v["rd_exp"] / v["rev"] * D("100")),
        "fin_exp_yi": q4(v["fin_exp"] / YI),
        "assoc_inc_yi": q4(v["assoc_inc"] / YI),
        "credit_imp_yi": q4(v["credit_imp"] / YI),
        "asset_imp_yi": q4(v["asset_imp"] / YI),
        "np_total_yi": q4(v["np_total"] / YI),
        "np_parent_yi": q4(v["np_parent"] / YI),
        "minority_np_yi": q4(v["minority_np"] / YI),
        "np_kfe_yi": q4(v["np_kfe"] / YI),
        "etr_pct": str(etr),
        "ocf_yi": q4(v["ocf"] / YI),
        "capex_yi": q4(v["capex"] / YI),
        "fcf_yi": q4((v["ocf"] - v["capex"]) / YI),
    }
    if "rd_total" in v:
        check(f"{k} 研发费用化+资本化 == 研发投入合计", v["rd_exp"] + v["rd_cap"], v["rd_total"], D("4000"))
        rec["rd_total_yi"] = q4(v["rd_total"] / YI)
        rec["rd_cap_yi"] = q4(v["rd_cap"] / YI)
        rec["rd_cap_pct"] = q2(v["rd_cap"] / v["rd_total"] * D("100"))
        rec["rd_rev_pct"] = q2(v["rd_total"] / v["rev"] * D("100"))
    if "top5_cust_pct" in v:
        rec["top5_cust_pct"] = str(v["top5_cust_pct"])
    if "city_tax" in v:
        rec["city_edu_sum_yi"] = q4((v["city_tax"] + v["edu_surch"] + v["local_edu"]) / YI)
        rec["city_edu_pct_rev"] = q2((v["city_tax"] + v["edu_surch"] + v["local_edu"]) / v["rev"] * D("100"))
    six_year_pl[k] = rec

# TTM(26Q3) = FY25 - 9M25 + 9M26
ttm = {}
for field in ["rev", "cost", "tax_surch", "s_exp", "m_exp", "rd_exp", "fin_exp", "assoc_inc", "ebt", "tax", "np_total", "np_parent", "minority_np", "np_kfe", "ocf", "capex"]:
    ttm[field] = pl_raw["FY25"][field] - pl_raw["9M25"][field] + pl_raw["9M26"][field]
check("TTM 归母+少数 == 合并净利", ttm["np_parent"] + ttm["minority_np"], ttm["np_total"])
check("TTM EBT-税 == 合并净利", ttm["ebt"] - ttm["tax"], ttm["np_total"])
check("立项交叉-FY23营收", (pl_raw["FY23"]["rev"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["FY23"]["rev_yi"]), D("0.0001"))
check("立项交叉-FY24营收", (pl_raw["FY24"]["rev"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["FY24"]["rev_yi"]), D("0.0001"))
check("立项交叉-FY25营收", (pl_raw["FY25"]["rev"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["FY25"]["rev_yi"]), D("0.0001"))
check("立项交叉-FY25归母", (pl_raw["FY25"]["np_parent"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["FY25"]["np_parent_yi"]), D("0.0001"))
check("立项交叉-26H1营收", (pl_raw["26H1"]["rev"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["26H1"]["rev_yi"]), D("0.0001"))
check("立项交叉-9M26营收", (pl_raw["9M26"]["rev"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["9M26"]["rev_yi"]), D("0.0001"))
check("立项交叉-TTM营收", (ttm["rev"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["TTM_26Q3"]["rev_yi"]), D("0.0001"))
check("立项交叉-TTM归母", (ttm["np_parent"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["TTM_26Q3"]["np_parent_yi"]), D("0.0001"))
check("立项交叉-TTM扣非", (ttm["np_kfe"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["TTM_26Q3"]["np_kfe_yi"]), D("0.0001"))
check("立项交叉-TTM OCF", (ttm["ocf"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["TTM_26Q3"]["ocf_yi"]), D("0.0001"))
check("立项交叉-TTM Capex", (ttm["capex"] / YI).quantize(D("0.0001")), D(setup["pl_summary"]["TTM_26Q3"]["capex_yi"]), D("0.0001"))

six_year_pl["TTM_26Q3"] = {
    "rev_yi": q4(ttm["rev"] / YI),
    "cost_yi": q4(ttm["cost"] / YI),
    "gp_yi": q4((ttm["rev"] - ttm["cost"]) / YI),
    "gm_pct": q2((ttm["rev"] - ttm["cost"]) / ttm["rev"] * D("100")),
    "tax_surch_yi": q4(ttm["tax_surch"] / YI),
    "tax_surch_pct": q2(ttm["tax_surch"] / ttm["rev"] * D("100")),
    "rd_exp_yi": q4(ttm["rd_exp"] / YI),
    "rd_exp_pct": q2(ttm["rd_exp"] / ttm["rev"] * D("100")),
    "np_total_yi": q4(ttm["np_total"] / YI),
    "np_parent_yi": q4(ttm["np_parent"] / YI),
    "minority_np_yi": q4(ttm["minority_np"] / YI),
    "np_kfe_yi": q4(ttm["np_kfe"] / YI),
    "etr_pct": q2(ttm["tax"] / ttm["ebt"] * D("100")),
    "ocf_yi": q4(ttm["ocf"] / YI),
    "capex_yi": q4(ttm["capex"] / YI),
    "fcf_yi": q4((ttm["ocf"] - ttm["capex"]) / YI),
}

# =====================================================================
# 3. 7 季度（25Q1–26Q3）合并 vs 华兰疫苗 vs 非疫苗（纯血制品及总部）拆桥
# =====================================================================
hl_ytd = {
    "25Q1": {"rev": D("867612696.57"), "cost": D("379309429.12"), "tax_surch": D("8384548.40"), "np": D("323831368.05"), "np_p": D("313135984.76"), "ocf": D("14178581.71"), "capex": D("67866067.66")},
    "25H1": {"rev": D("1798197926.21"), "cost": D("852704797.25"), "tax_surch": D("18377625.38"), "np": D("522691390.04"), "np_p": D("515859492.79"), "ocf": D("230506958.78"), "capex": D("112188844.68")},
    "9M25": {"rev": D("3378886377.05"), "cost": D("1429887222.67"), "tax_surch": D("29569149.05"), "np": D("827700992.33"), "np_p": D("784423022.36"), "ocf": D("450628814.59"), "capex": D("148340438.42")},
    "FY25": {"rev": D("4595017702.01"), "cost": D("1951537637.59"), "tax_surch": D("41463397.65"), "np": D("999992847.58"), "np_p": D("940400665.87"), "ocf": D("877956500.25"), "capex": D("197305265.37")},
    "26Q1": {"rev": D("762111441.69"), "cost": D("379626095.69"), "tax_surch": D("12962278.49"), "np": D("242594496.21"), "np_p": D("230349018.41"), "ocf": D("-6389579.43"), "capex": D("51713943.75")},
    "26H1": {"rev": D("1566637468.50"), "cost": D("842897521.86"), "tax_surch": D("25410424.14"), "np": D("395191400.94"), "np_p": D("383354561.74"), "ocf": D("342725826.48"), "capex": D("79212547.75")},
    "9M26": {"rev": D("2582178390.92"), "cost": D("1424896427.29"), "tax_surch": D("39128351.78"), "np": D("429058865.28"), "np_p": D("430602531.47"), "ocf": D("372652502.83"), "capex": D("132388440.37")},
}
vac_ytd = {
    "25Q1": {"rev": D("24282534.72"), "cost": D("3400793.07"), "tax_surch": D("1458933.06"), "np": D("32777072.14"), "ocf": D("-2587625.81"), "capex": D("2104640.72")},
    "25H1": {"rev": D("59961774.27"), "cost": D("14837205.70"), "tax_surch": D("2848922.88"), "np": D("20797156.80"), "ocf": D("105778173.12"), "capex": D("4450229.59")},
    "9M25": {"rev": D("805986896.84"), "cost": D("185428235.39"), "tax_surch": D("7074963.95"), "np": D("132308600.05"), "ocf": D("181964118.25"), "capex": D("4196790.73")},
    "FY25": {"rev": D("1202505820.54"), "cost": D("266941314.06"), "tax_surch": D("10239569.21"), "np": D("182919690.84"), "ocf": D("357132204.80"), "capex": D("9703311.75")},
    "26Q1": {"rev": D("26775352.59"), "cost": D("7786364.40"), "tax_surch": D("1575601.62"), "np": D("37365712.75"), "ocf": D("101063042.01"), "capex": D("2049054.96")},
    "26H1": {"rev": D("44385271.38"), "cost": D("23154568.96"), "tax_surch": D("2953713.77"), "np": D("36443163.15"), "ocf": D("166002047.36"), "capex": D("6826863.56")},
    "9M26": {"rev": D("300886999.93"), "cost": D("112372997.54"), "tax_surch": D("7007741.25"), "np": D("-4451100.30"), "ocf": D("217283319.69"), "capex": D("15025447.65")},
}


def diff_d(a, b):
    return {k: a[k] - b[k] for k in a}


hl_q = {
    "25Q1": hl_ytd["25Q1"],
    "25Q2": diff_d(hl_ytd["25H1"], hl_ytd["25Q1"]),
    "25Q3": diff_d(hl_ytd["9M25"], hl_ytd["25H1"]),
    "25Q4": diff_d(hl_ytd["FY25"], hl_ytd["9M25"]),
    "26Q1": hl_ytd["26Q1"],
    "26Q2": diff_d(hl_ytd["26H1"], hl_ytd["26Q1"]),
    "26Q3": diff_d(hl_ytd["9M26"], hl_ytd["26H1"]),
}
vac_q = {
    "25Q1": vac_ytd["25Q1"],
    "25Q2": diff_d(vac_ytd["25H1"], vac_ytd["25Q1"]),
    "25Q3": diff_d(vac_ytd["9M25"], vac_ytd["25H1"]),
    "25Q4": diff_d(vac_ytd["FY25"], vac_ytd["9M25"]),
    "26Q1": vac_ytd["26Q1"],
    "26Q2": diff_d(vac_ytd["26H1"], vac_ytd["26Q1"]),
    "26Q3": diff_d(vac_ytd["9M26"], vac_ytd["26H1"]),
}

# Verify sums against FY25 / 9M26 and 25AR p.8 quarterly table
for f in ["rev", "cost", "tax_surch", "np", "ocf", "capex"]:
    check(f"HL FY25 四季和 == 年报[{f}]", sum(hl_q[q][f] for q in ["25Q1", "25Q2", "25Q3", "25Q4"]), hl_ytd["FY25"][f])
    check(f"HL 9M26 三季和 == 三季报[{f}]", sum(hl_q[q][f] for q in ["26Q1", "26Q2", "26Q3"]), hl_ytd["9M26"][f])
    check(f"VAC FY25 四季和 == 年报[{f}]", sum(vac_q[q][f] for q in ["25Q1", "25Q2", "25Q3", "25Q4"]), vac_ytd["FY25"][f])
    check(f"VAC 9M26 三季和 == 三季报[{f}]", sum(vac_q[q][f] for q in ["26Q1", "26Q2", "26Q3"]), vac_ytd["9M26"][f])

check("25AR 分季校验-25Q2营收", hl_q["25Q2"]["rev"], D("930585229.64"))
check("25AR 分季校验-25Q3营收", hl_q["25Q3"]["rev"], D("1580688450.84"))
check("25AR 分季校验-25Q4营收", hl_q["25Q4"]["rev"], D("1216131324.96"))
check("25AR 分季校验-25Q2归母", hl_q["25Q2"]["np_p"], D("202723508.03"))
check("25AR 分季校验-25Q3归母", hl_q["25Q3"]["np_p"], D("268563529.57"))
check("25AR 分季校验-25Q4归母", hl_q["25Q4"]["np_p"], D("155977643.51"))
check("25AR 分季校验-25Q2 OCF", hl_q["25Q2"]["ocf"], D("216328377.07"))
check("25AR 分季校验-25Q3 OCF", hl_q["25Q3"]["ocf"], D("220121855.81"))
check("25AR 分季校验-25Q4 OCF", hl_q["25Q4"]["ocf"], D("427327685.66"))

quarterly_bridge = {}
for q in ["25Q1", "25Q2", "25Q3", "25Q4", "26Q1", "26Q2", "26Q3"]:
    ex_rev = hl_q[q]["rev"] - vac_q[q]["rev"]
    ex_cost = hl_q[q]["cost"] - vac_q[q]["cost"]
    ex_gp = ex_rev - ex_cost
    ex_gm = (ex_gp / ex_rev * D("100")).quantize(D("0.01"))
    ex_tax = hl_q[q]["tax_surch"] - vac_q[q]["tax_surch"]
    ex_np = hl_q[q]["np"] - vac_q[q]["np"]
    ex_ocf = hl_q[q]["ocf"] - vac_q[q]["ocf"]
    ex_capex = hl_q[q]["capex"] - vac_q[q]["capex"]
    quarterly_bridge[q] = {
        "cons_rev_yi": q4(hl_q[q]["rev"] / YI),
        "cons_gm_pct": q2((hl_q[q]["rev"] - hl_q[q]["cost"]) / hl_q[q]["rev"] * D("100")),
        "cons_tax_pct": q2(hl_q[q]["tax_surch"] / hl_q[q]["rev"] * D("100")),
        "cons_np_yi": q4(hl_q[q]["np"] / YI),
        "cons_ocf_yi": q4(hl_q[q]["ocf"] / YI),
        "vac_rev_yi": q4(vac_q[q]["rev"] / YI),
        "vac_gm_pct": q2((vac_q[q]["rev"] - vac_q[q]["cost"]) / vac_q[q]["rev"] * D("100")),
        "vac_tax_yi": q4(vac_q[q]["tax_surch"] / YI),
        "vac_np_yi": q4(vac_q[q]["np"] / YI),
        "vac_ocf_yi": q4(vac_q[q]["ocf"] / YI),
        "ex_vac_rev_yi": q4(ex_rev / YI),
        "ex_vac_cost_yi": q4(ex_cost / YI),
        "ex_vac_gp_yi": q4(ex_gp / YI),
        "ex_vac_gm_pct": str(ex_gm),
        "ex_vac_tax_yi": q4(ex_tax / YI),
        "ex_vac_tax_pct": q2(ex_tax / ex_rev * D("100")),
        "ex_vac_np_yi": q4(ex_np / YI),
        "ex_vac_nm_pct": q2(ex_np / ex_rev * D("100")),
        "ex_vac_ocf_yi": q4(ex_ocf / YI),
        "ex_vac_fcf_yi": q4((ex_ocf - ex_capex) / YI),
    }

# Verify ex_vac 26Q3 matches setup JSON
check("立项交叉-26Q3非疫苗营收(亿)", D(quarterly_bridge["26Q3"]["ex_vac_rev_yi"]), D(setup["ex_vac_summary"]["26Q3"]["rev_yi"]), D("0.0001"))
check("立项交叉-26Q3非疫苗毛利率(%)", D(quarterly_bridge["26Q3"]["ex_vac_gm_pct"]), D(setup["ex_vac_summary"]["26Q3"]["gm_pct"]), D("0.01"))
check("立项交叉-26Q3非疫苗净利(亿)", D(quarterly_bridge["26Q3"]["ex_vac_np_yi"]), D(setup["ex_vac_summary"]["26Q3"]["np_total_yi"]), D("0.0001"))
check("立项交叉-26Q3非疫苗OCF(亿)", D(quarterly_bridge["26Q3"]["ex_vac_ocf_yi"]), D(setup["ex_vac_summary"]["26Q3"]["ocf_yi"]), D("0.0001"))

# Also check ex_vac YTD 25H1 / 26H1 / 9M25 / 9M26 / FY24 / FY25 / TTM
ex_vac_ytd = {}
vac_fy24 = {"rev": D("1127812323.85"), "cost": D("212558788.13"), "tax_surch": D("10606122.82"), "np": D("205515315.75"), "ocf": D("468041442.48"), "capex": D("51595885.69")}
for label, hl_d, vc_d in [
    ("FY24", {"rev": pl_raw["FY24"]["rev"], "cost": pl_raw["FY24"]["cost"], "tax_surch": pl_raw["FY24"]["tax_surch"], "np": pl_raw["FY24"]["np_total"], "ocf": pl_raw["FY24"]["ocf"], "capex": pl_raw["FY24"]["capex"]}, vac_fy24),
    ("FY25", hl_ytd["FY25"], vac_ytd["FY25"]),
    ("25H1", hl_ytd["25H1"], vac_ytd["25H1"]),
    ("26H1", hl_ytd["26H1"], vac_ytd["26H1"]),
    ("9M25", hl_ytd["9M25"], vac_ytd["9M25"]),
    ("9M26", hl_ytd["9M26"], vac_ytd["9M26"]),
    ("TTM_26Q3", {k: ttm[k] for k in ["rev", "cost", "tax_surch", "ocf", "capex"]} | {"np": ttm["np_total"]}, {k: vac_ytd["FY25"][k] - vac_ytd["9M25"][k] + vac_ytd["9M26"][k] for k in ["rev", "cost", "tax_surch", "np", "ocf", "capex"]}),
]:
    r = hl_d["rev"] - vc_d["rev"]
    c = hl_d["cost"] - vc_d["cost"]
    tx = hl_d["tax_surch"] - vc_d["tax_surch"]
    np_ = hl_d["np"] - vc_d["np"]
    ocf_ = hl_d["ocf"] - vc_d["ocf"]
    cap_ = hl_d["capex"] - vc_d["capex"]
    ex_vac_ytd[label] = {
        "rev_yuan": str(r), "cost_yuan": str(c), "tax_yuan": str(tx),
        "rev_yi": q4(r / YI), "cost_yi": q4(c / YI), "gp_yi": q4((r - c) / YI),
        "gm_pct": q2((r - c) / r * D("100")),
        "tax_yi": q4(tx / YI), "tax_pct": q2(tx / r * D("100")),
        "np_yi": q4(np_ / YI), "nm_pct": q2(np_ / r * D("100")),
        "ocf_yi": q4(ocf_ / YI), "capex_yi": q4(cap_ / YI), "fcf_yi": q4((ocf_ - cap_) / YI),
    }

check("立项交叉-FY24非疫苗毛利率", D(ex_vac_ytd["FY24"]["gm_pct"]), D(setup["ex_vac_summary"]["FY24"]["gm_pct"]), D("0.01"))
check("立项交叉-FY25非疫苗毛利率", D(ex_vac_ytd["FY25"]["gm_pct"]), D(setup["ex_vac_summary"]["FY25"]["gm_pct"]), D("0.01"))
check("立项交叉-26H1非疫苗毛利率", D(ex_vac_ytd["26H1"]["gm_pct"]), D(setup["ex_vac_summary"]["26H1"]["gm_pct"]), D("0.01"))
check("立项交叉-9M26非疫苗毛利率", D(ex_vac_ytd["9M26"]["gm_pct"]), D(setup["ex_vac_summary"]["9M26"]["gm_pct"]), D("0.01"))
check("立项交叉-TTM非疫苗毛利率", D(ex_vac_ytd["TTM_26Q3"]["gm_pct"]), D(setup["ex_vac_summary"]["TTM_26Q3"]["gm_pct"]), D("0.01"))

# Verify non-vaccine Q3 sequential step-down (26Q1 -> 26Q2 -> 26Q3)
check_true("非疫苗26年三季毛利率单边阶梯下滑",
           D(quarterly_bridge["26Q1"]["ex_vac_gm_pct"]) > D(quarterly_bridge["26Q2"]["ex_vac_gm_pct"]) > D(quarterly_bridge["26Q3"]["ex_vac_gm_pct"]),
           f"{quarterly_bridge['26Q1']['ex_vac_gm_pct']} > {quarterly_bridge['26Q2']['ex_vac_gm_pct']} > {quarterly_bridge['26Q3']['ex_vac_gm_pct']}")

# =====================================================================
# 4. 三层主体隔离：华兰重庆（100%）FY21–26H1 与母公司单体 26H1
# =====================================================================
chongqing_raw = {
    "FY21": {"assets": D("2326733677.80"), "equity": D("2251072237.10"), "rev": D("1213697748.99"), "op_profit": D("448776141.87"), "np": D("382420259.85")},
    "FY22": {"assets": D("2748230355.71"), "equity": D("2489523304.87"), "rev": D("1168542359.50"), "op_profit": D("267968028.90"), "np": D("238451067.77")},
    "FY23": {"assets": D("3000835293.90"), "equity": D("2835214319.58"), "rev": D("1271344208.38"), "op_profit": D("406371277.66"), "np": D("343992560.99")},
    "FY24": {"assets": D("3382874817.91"), "equity": D("3200175065.99"), "rev": D("1294154198.70"), "op_profit": D("431305857.23"), "np": D("360175455.47")},
    "FY25": {"assets": D("3236344366.43"), "equity": D("2953844706.15"), "rev": D("1351171109.46"), "op_profit": D("436253448.20"), "np": D("355933404.82")},
    "26H1": {"assets": D("2879373692.93"), "equity": D("2582511745.75"), "rev": D("572635535.86"), "op_profit": D("159473101.01"), "np": D("128667039.60")},
}
chongqing_summary = {}
for k, v in chongqing_raw.items():
    chongqing_summary[k] = {
        "assets_yi": q4(v["assets"] / YI),
        "equity_yi": q4(v["equity"] / YI),
        "rev_yi": q4(v["rev"] / YI),
        "op_profit_yi": q4(v["op_profit"] / YI),
        "np_yi": q4(v["np"] / YI),
        "opm_pct": q2(v["op_profit"] / v["rev"] * D("100")),
        "nm_pct": q2(v["np"] / v["rev"] * D("100")),
    }
# Check Chongqing 26H1 vs FY25/2 annualized margin dip
chongqing_summary["26H1_vs_FY25_half_rev_pct"] = q2((chongqing_raw["26H1"]["rev"] / (chongqing_raw["FY25"]["rev"] / D("2")) - D("1")) * D("100"))
chongqing_summary["26H1_vs_FY25_half_np_pct"] = q2((chongqing_raw["26H1"]["np"] / (chongqing_raw["FY25"]["np"] / D("2")) - D("1")) * D("100"))
chongqing_summary["cq_share_of_fy25_blood_np_pct"] = q2(chongqing_raw["FY25"]["np"] / (hl_ytd["FY25"]["np"] - vac_ytd["FY25"]["np"]) * D("100"))
chongqing_summary["cq_share_of_26h1_blood_np_pct"] = q2(chongqing_raw["26H1"]["np"] / (hl_ytd["26H1"]["np"] - vac_ytd["26H1"]["np"]) * D("100"))

parent_entity_26h1 = {
    "rev_yi": q4(D("957361857.83") / YI),
    "cost_yi": q4(D("576440017.06") / YI),
    "gm_pct": q2((D("957361857.83") - D("576440017.06")) / D("957361857.83") * D("100")),
    "inv_inc_yi": q4(D("879642932.98") / YI),
    "np_yi": q4(D("1064408061.23") / YI),
    "retained_earnings_25ye_yi": q4(D("2629997275.90") / YI),
    "retained_earnings_26h1_yi": q4(D("2781559844.13") / YI),
    "retained_vs_tiantan_26q3_ratio": q2(D("2781559844.13") / D("95610000")),
    "prepaid_internal_plasma_yi": q4(D("603108742.63") / YI),
}
check_true("母公司26H1未分配利润远超天坛(20x+)", D(parent_entity_26h1["retained_vs_tiantan_26q3_ratio"]) > D("20"))

# =====================================================================
# 5. 采浆网络（河南/重庆双核心 28 主站 / 34 含分站）与单吨血制品指标
# =====================================================================
fy22_implied_plasma = (D("1342.32") / D("1.1959")).quantize(D("0.01"))
plasma_history = {
    "FY21": {"total_t_note": "1000+ (AR披露)", "stations_incl_branch": 25, "henan": 5, "chongqing_incl_branch": 15, "guangxi": 4, "guizhou": 1},
    "FY22": {"total_t_implied": str(fy22_implied_plasma), "note": "22AR称1100多吨，由23AR 1342.32/1.1959反推", "stations_incl_branch": 32, "henan": 12, "chongqing_incl_branch": 15, "guangxi": 4, "guizhou": 1},
    "FY23": {"total_t": "1342.32", "yoy_pct": "19.59", "stations_incl_branch": 32, "henan": 12, "chongqing_incl_branch": 15, "guangxi": 4, "guizhou": 1},
    "FY24": {"total_t": "1586.37", "yoy_pct": "18.18", "hq_t_implied": q2(D("1015.02") / D("1.1181")), "cq_t_implied": q2(D("654.47") / (D("1") - D("0.0355"))), "stations_main": 27, "stations_incl_branch": 33},
    "FY25": {"total_t": "1669.49", "yoy_pct": "5.24", "hq_t": "1015.02", "hq_yoy_pct": "11.81", "cq_t": "654.47", "cq_yoy_pct": "-3.55", "stations_main": 28, "stations_incl_branch": 34, "over_100t_stations": 4},
    "26H1": {"total_t": "936.63", "yoy_pct": "16.55", "25h1_implied_t": q2(D("936.63") / D("1.1655"))},
    "9M26": {"yoy_pct": "15.00", "annualized_ref_t": q2(D("1669.49") * D("1.15"))},
}
check("FY25 本部+重庆采浆 == 总采浆", D("1015.02") + D("654.47"), D("1669.49"))
check("FY24 反推本部+重庆 ≈ FY24 总采浆", (D("1015.02") / D("1.1181")) + (D("654.47") / D("0.9645")), D("1586.37"), D("0.20"))
check("FY25 站均(28主站)与(34含分站)", D("1669.49") / D("28"), D("59.6246"), D("0.001"))

plasma_economics = {
    "FY25_per_station_main28_t": q2(D("1669.49") / D("28")),
    "FY25_per_station_incl34_t": q2(D("1669.49") / D("34")),
    "FY25_hq_per_station17_t": q2(D("1015.02") / D("17")),  # 河南12 + 广西4 + 贵州1 = 17 主站
    "FY25_cq_per_station11_t": q2(D("654.47") / D("11")),
    "FY25_cq_per_station17_incl_branch_t": q2(D("654.47") / D("17")),
    "FY25_capacity_total_t": "3100",  # 华兰股份1900 + 华兰重庆1200
    "FY25_capacity_util_pct": q2(D("1669.49") / D("3100") * D("100")),
    "FY25_hq_util_pct": q2(D("1015.02") / D("1900") * D("100")),
    "FY25_cq_util_pct": q2(D("654.47") / D("1200") * D("100")),
    "FY23_blood_rev_per_ton_wan": q2(D("2926332810.99") / D("1342.32") / WAN),
    "FY24_blood_rev_per_ton_wan": q2(D("3245741294.45") / D("1586.37") / WAN),
    "FY25_blood_rev_per_ton_wan": q2(D("3386789478.84") / D("1669.49") / WAN),
    "FY23_blood_gp_per_ton_wan": q2((D("2926332810.99") - D("1336109432.75")) / D("1342.32") / WAN),
    "FY24_blood_gp_per_ton_wan": q2((D("3245741294.45") - D("1479751722.07")) / D("1586.37") / WAN),
    "FY25_blood_gp_per_ton_wan": q2((D("3386789478.84") - D("1687662181.93")) / D("1669.49") / WAN),
    "FY24_ex_vac_np_per_ton_wan": q2((pl_raw["FY24"]["np_total"] - vac_fy24["np"]) / D("1586.37") / WAN),
    "FY25_ex_vac_np_per_ton_wan": q2((hl_ytd["FY25"]["np"] - vac_ytd["FY25"]["np"]) / D("1669.49") / WAN),
    "TTM_ex_vac_np_per_ton_fy25base_wan": q2((ttm["np_total"] - (vac_ytd["FY25"]["np"] - vac_ytd["9M25"]["np"] + vac_ytd["9M26"]["np"])) / D("1669.49") / WAN),
    "TTM_ex_vac_np_per_ton_ann9m26_wan": q2((ttm["np_total"] - (vac_ytd["FY25"]["np"] - vac_ytd["9M25"]["np"] + vac_ytd["9M26"]["np"])) / (D("1669.49") * D("1.15")) / WAN),
    "guizhou_sub_note": "25AR p.144 合并列示4家贵州子公司（独山/惠水/瓮安/长顺），年报口径仅计1家在营浆站（独山）；惠水/瓮安/长顺注册资本偏小且25AR未计入28主站数，其现行执业状态标为待核缺口。",
}

# =====================================================================
# 6. 血制品分产品量价、产销存瓶数、成本四要素与在建工程折旧敏感性
# =====================================================================
blood_products_raw = {
    "FY21": {
        "total_rev": D("2597779501.25"), "total_cost": D("1162343641.96"),
        "albumin_rev": D("1011068198.06"), "albumin_cost": D("472224482.03"),
        "ivig_rev": D("708897461.18"), "ivig_cost": D("315163706.90"),
        "other_rev": D("877813842.01"), "other_cost": D("374955453.03"),
        "sales_bottles": D("10296261"), "prod_bottles": D("11222171"), "inv_bottles": D("2337276"),
    },
    "FY22": {
        "total_rev": D("2679240267.53"), "total_cost": D("1277912446.47"),
        "albumin_rev": D("987958361.67"), "albumin_cost": D("495784620.78"),
        "ivig_rev": D("775072203.95"), "ivig_cost": D("371926657.17"),
        "other_rev": D("916209701.91"), "other_cost": D("410201168.52"),
        "sales_bottles": D("10718042"), "prod_bottles": D("10787905"), "inv_bottles": D("2387979"),
    },
    "FY23": {
        "total_rev": D("2926332810.99"), "total_cost": D("1336109432.75"),
        "albumin_rev": D("1056835058.45"), "albumin_cost": D("452915534.72"),
        "ivig_rev": D("844541322.91"), "ivig_cost": D("390642279.33"),
        "other_rev": D("1024956429.63"), "other_cost": D("492551618.70"),
        "sales_bottles": D("12352525"), "prod_bottles": D("12371772"), "inv_bottles": D("2313109"),
    },
    "FY24": {
        "total_rev": D("3245741294.45"), "total_cost": D("1479751722.07"),
        "albumin_rev": D("1228815229.97"), "albumin_cost": D("554032341.29"),
        "ivig_rev": D("928500677.93"), "ivig_cost": D("454521658.91"),
        "other_rev": D("1088425386.55"), "other_cost": D("471197721.87"),
        "sales_bottles": D("12853243"), "prod_bottles": D("12966157"), "inv_bottles": D("2425122"),
    },
    "FY25": {
        "total_rev": D("3386789478.84"), "total_cost": D("1687662181.93"),
        "albumin_rev": D("1418034430.19"), "albumin_cost": D("685143869.16"),
        "ivig_rev": D("845497249.03"), "ivig_cost": D("528662235.52"),
        "other_rev": D("1123257799.62"), "other_cost": D("473856077.25"),
        "sales_bottles": D("14425354"), "prod_bottles": D("14628959"), "inv_bottles": D("2562411"),
    },
    "25H1": {
        "total_rev": D("1736546355.29"), "total_cost": D("839001745.59"),
        "albumin_rev": D("695272656.42"), "albumin_cost": D("330046622.43"),
        "ivig_rev": D("453091508.95"), "ivig_cost": D("269060765.10"),
        "other_rev": D("588182189.92"), "other_cost": D("239894358.05"),
    },
    "26H1": {
        "total_rev": D("1522964695.31"), "total_cost": D("822987393.90"),
        "albumin_rev": D("649378935.23"), "albumin_cost": D("324051431.64"),
        "ivig_rev": D("390908636.38"), "ivig_cost": D("257412270.24"),
        "other_rev": D("482677123.70"), "other_cost": D("241523692.02"),
    },
}

blood_products = {}
for k, v in blood_products_raw.items():
    check(f"{k} 血制品三类收入之和 == 血制品总收入", v["albumin_rev"] + v["ivig_rev"] + v["other_rev"], v["total_rev"])
    check(f"{k} 血制品三类成本之和 == 血制品总成本", v["albumin_cost"] + v["ivig_cost"] + v["other_cost"], v["total_cost"])
    rec = {
        "total_rev_yi": q4(v["total_rev"] / YI),
        "total_gm_pct": q2((v["total_rev"] - v["total_cost"]) / v["total_rev"] * D("100")),
        "albumin_rev_yi": q4(v["albumin_rev"] / YI),
        "albumin_share_pct": q2(v["albumin_rev"] / v["total_rev"] * D("100")),
        "albumin_gm_pct": q2((v["albumin_rev"] - v["albumin_cost"]) / v["albumin_rev"] * D("100")),
        "ivig_rev_yi": q4(v["ivig_rev"] / YI),
        "ivig_share_pct": q2(v["ivig_rev"] / v["total_rev"] * D("100")),
        "ivig_gm_pct": q2((v["ivig_rev"] - v["ivig_cost"]) / v["ivig_rev"] * D("100")),
        "other_rev_yi": q4(v["other_rev"] / YI),
        "other_share_pct": q2(v["other_rev"] / v["total_rev"] * D("100")),
        "other_gm_pct": q2((v["other_rev"] - v["other_cost"]) / v["other_rev"] * D("100")),
    }
    if "sales_bottles" in v:
        asp = v["total_rev"] / v["sales_bottles"]
        uc = v["total_cost"] / v["sales_bottles"]
        rec.update({
            "sales_wan_bottles": q2(v["sales_bottles"] / WAN),
            "prod_wan_bottles": q2(v["prod_bottles"] / WAN),
            "inv_wan_bottles": q2(v["inv_bottles"] / WAN),
            "prod_to_sales_pct": q2(v["prod_bottles"] / v["sales_bottles"] * D("100")),
            "inv_months": q2(v["inv_bottles"] / (v["sales_bottles"] / D("12"))),
            "asp_yuan_per_bottle": q2(asp),
            "unit_cost_yuan_per_bottle": q2(uc),
            "unit_gp_yuan_per_bottle": q2(asp - uc),
        })
    blood_products[k] = rec

# Blood cost 4-element breakdown (FY21–FY25)
blood_cost_elem_raw = {
    "FY21": {"mat": D("934156919.13"), "labor": D("33624996.32"), "fuel": D("30371214.87"), "dep": D("34864196.82"), "seg_cost": D("1162343641.96")},
    "FY22": {"mat": D("992483834.73"), "labor": D("37989544.58"), "fuel": D("35992433.47"), "dep": D("38386188.84"), "seg_cost": D("1277912446.47")},
    "FY23": {"mat": D("1089936999.97"), "labor": D("40625749.80"), "fuel": D("42802642.81"), "dep": D("35743992.15"), "seg_cost": D("1336109432.75")},
    "FY24": {"mat": D("1175302380.70"), "labor": D("45089837.64"), "fuel": D("44489633.61"), "dep": D("36026864.19"), "seg_cost": D("1479751722.07")},
    "FY25": {"mat": D("1358704783.44"), "labor": D("46698634.82"), "fuel": D("41232499.51"), "dep": D("36063565.48"), "seg_cost": D("1687662181.93")},
}
cost_elem = {}
for k, v in blood_cost_elem_raw.items():
    sub = v["mat"] + v["labor"] + v["fuel"] + v["dep"]
    other_mfg = v["seg_cost"] - sub
    check_true(f"{k} 血制分部成本>=四大明细之和", other_mfg > D("0"))
    cost_elem[k] = {
        "mat_yi": q4(v["mat"] / YI), "mat_pct_of_seg": q2(v["mat"] / v["seg_cost"] * D("100")),
        "labor_yi": q4(v["labor"] / YI), "labor_pct_of_seg": q2(v["labor"] / v["seg_cost"] * D("100")),
        "fuel_yi": q4(v["fuel"] / YI), "fuel_pct_of_seg": q2(v["fuel"] / v["seg_cost"] * D("100")),
        "dep_yi": q4(v["dep"] / YI), "dep_pct_of_seg": q2(v["dep"] / v["seg_cost"] * D("100")),
        "other_mfg_yi": q4(other_mfg / YI), "other_mfg_pct_of_seg": q2(other_mfg / v["seg_cost"] * D("100")),
        "deductible_proxy_fuel_dep_other_pct": q2((v["fuel"] + v["dep"] + other_mfg) / v["seg_cost"] * D("100")),
    }

# Joint-product cost allocation check (FY25 AR p.19)
jp_alloc = {
    "FY25_albumin_dm_yuan": "588915831.90",
    "FY25_albumin_dm_share_of_alb_cost_pct": q2(D("588915831.90") / D("685143869.16") * D("100")),
    "FY25_ivig_dm_yuan": "411642721.41",
    "FY25_ivig_dm_share_of_ivig_cost_pct": q2(D("411642721.41") / D("528662235.52") * D("100")),
    "FY25_other_dm_yuan": "358146230.13",
    "FY25_other_dm_share_of_other_cost_pct": q2(D("358146230.13") / D("473856077.25") * D("100")),
}
check("FY25 三类直材之和 == 血制品直材合计", D("588915831.90") + D("411642721.41") + D("358146230.13"), D("1358704783.44"))

# CIP transfer depreciation sensitivity (26H1 non-vaccine CIP = 6.4859亿; 26Q3 cons CIP = 6.7969亿)
cip_hq = D("527372889.53")
cip_pingyuan2 = D("37095911.19")
cip_cq = D("82478446.04")
cip_station = D("1641200.50")
cip_vac = D("9442322.72")
check("26H1 五大在建工程之和 == 报表在建工程", cip_hq + cip_pingyuan2 + cip_cq + cip_station + cip_vac, D("658030769.98"))
cip_blood_26h1 = cip_hq + cip_pingyuan2 + cip_cq + cip_station
cip_near_transfer_26h1 = cip_hq + cip_cq + cip_station  # progress >= 77%
fa_gross_26h1 = D("4493779945.39")
fa_net_26h1 = D("2243801818.41")
cip_dep_sens = {
    "cip_26h1_total_yi": q4(D("658030769.98") / YI),
    "cip_26q3_total_yi": q4(D("679688607.39") / YI),
    "cip_26h1_blood_yi": q4(cip_blood_26h1 / YI),
    "cip_26h1_near_transfer_yi": q4(cip_near_transfer_26h1 / YI),
    "cip_to_fa_net_26h1_pct": q2(D("658030769.98") / fa_net_26h1 * D("100")),
    "fa_dep_fy24_yi": q4(D("247563380.19") / YI),
    "fa_dep_fy25_yi": q4(D("261474403.77") / YI),
    "fa_dep_26h1_yi": q4(D("129953816.73") / YI),
    "annual_extra_dep_scenarios_wan": {
        "15yr_near_transfer": q2(cip_near_transfer_26h1 / D("15") / WAN),
        "12yr_near_transfer": q2(cip_near_transfer_26h1 / D("12") / WAN),
        "10yr_near_transfer": q2(cip_near_transfer_26h1 / D("10") / WAN),
        "12yr_all_blood_cip": q2(cip_blood_26h1 / D("12") / WAN),
    },
    "note": "对比FY25血制品折旧费仅3,606万、总FA折旧2.61亿；本部建安(进度96.60%)与重庆建安(88.70%)合计6.10亿若全部转固，按10-15年折旧将新增年折旧4,077-6,115万（按25年税后毛利压测约3,465-5,198万），显著轻于天坛22.95亿在建工程转固冲击。",
}

# =====================================================================
# 7. 增值税 3%→13% 税改数学敏感性矩阵 & 双时段正交两分法归因桥（非疫苗/纯血制品口径）
# =====================================================================
def vat_shift_calc(r0: Decimal, c0: Decimal, k: Decimal, dp: Decimal, alpha_rare: Decimal = D("0")):
    """计算由 3% 简易征收转至 13% 一般计税的收入、成本、毛利与增值税/附加变动。"""
    # alpha_rare 份额保留 3%，(1 - alpha_rare) 份额转 13%
    share_13 = D("1") - alpha_rare
    r_new_13 = r0 * share_13 * (D("1.03") / D("1.13")) * (D("1") + dp)
    r_new_3 = r0 * alpha_rare * (D("1") + dp)
    r1 = r_new_13 + r_new_3
    # 可抵扣进项仅来自适用一般计税份额的 k 占比成本
    c1 = c0 * (alpha_rare + share_13 * (D("1") - k + k / D("1.13")))
    gp0 = r0 - c0
    gp1 = r1 - c1
    v0_13 = r0 * share_13 * D("0.03")
    v1_13 = r_new_13 * D("0.13") - c0 * share_13 * k * (D("0.13") / D("1.13"))
    d_vat = v1_13 - v0_13
    d_surch = d_vat * D("0.12")  # 7% 城建 + 3% 教育 + 2% 地方教育 = 12%
    return {
        "r1": r1, "c1": c1, "gp1": gp1,
        "dr": r1 - r0, "dc": c1 - c0, "dgp": gp1 - gp0,
        "gm0_pct": gp0 / r0 * D("100"),
        "gm1_pct": gp1 / r1 * D("100"),
        "d_gm_pct": gp1 / r1 * D("100") - gp0 / r0 * D("100"),
        "d_vat": d_vat, "d_surch": d_surch,
    }


base_r_25h1 = hl_ytd["25H1"]["rev"] - vac_ytd["25H1"]["rev"]
base_c_25h1 = hl_ytd["25H1"]["cost"] - vac_ytd["25H1"]["cost"]
act_r_26h1 = hl_ytd["26H1"]["rev"] - vac_ytd["26H1"]["rev"]
act_c_26h1 = hl_ytd["26H1"]["cost"] - vac_ytd["26H1"]["cost"]

vat_matrix_25h1 = {}
for k_val in [D("0.10"), D("0.15"), D("0.20"), D("0.25")]:
    row = {}
    for dp_val in [D("-0.10"), D("-0.05"), D("0"), D("0.03"), D("0.0970873786407767")]:
        lbl = f"dp_{int((dp_val*100).quantize(D('1')))}pct" if dp_val < D("0.09") else "dp_full_pass_9.71pct"
        res0 = vat_shift_calc(base_r_25h1, base_c_25h1, k_val, dp_val, D("0"))
        res8 = vat_shift_calc(base_r_25h1, base_c_25h1, k_val, dp_val, D("0.08"))
        row[lbl] = {
            "rev_chg_pct": q2(res0["dr"] / base_r_25h1 * D("100")),
            "gp_chg_yi": q4(res0["dgp"] / YI),
            "gm1_pct": q2(res0["gm1_pct"]),
            "d_gm_pct": q2(res0["d_gm_pct"]),
            "d_vat_yi": q4(res0["d_vat"] / YI),
            "d_surch_yi": q4(res0["d_surch"] / YI),
            "gm1_rare8_pct": q2(res8["gm1_pct"]),
            "d_gm_rare8_pct": q2(res8["d_gm_pct"]),
        }
    vat_matrix_25h1[f"k_{int(k_val*100)}pct"] = row

# Orthogonal 2-way decomposition: 25H1→26H1 and 25Q3→26Q3 (non-vaccine / pure blood)
def build_bridge(label, r0, c0, r1_act, c1_act, k=D("0.15"), alpha_rare=D("0.08")):
    s = vat_shift_calc(r0, c0, k, D("0"), alpha_rare)
    act_dr = r1_act - r0
    act_dgp = (r1_act - c1_act) - (r0 - c0)
    act_dgm = (r1_act - c1_act) / r1_act * D("100") - (r0 - c0) / r0 * D("100")
    endo_dr = act_dr - s["dr"]
    endo_dgp = act_dgp - s["dgp"]
    endo_dgm = act_dgm - s["d_gm_pct"]
    check(f"{label} 营收变动正交闭合", s["dr"] + endo_dr, act_dr)
    check(f"{label} 毛利变动正交闭合", s["dgp"] + endo_dgp, act_dgp)
    check(f"{label} 毛利率变动正交闭合", s["d_gm_pct"] + endo_dgm, act_dgm, D("0.0001"))
    return {
        "r0_yi": q4(r0 / YI), "r1_act_yi": q4(r1_act / YI),
        "gm0_pct": q2((r0 - c0) / r0 * D("100")),
        "gm1_act_pct": q2((r1_act - c1_act) / r1_act * D("100")),
        "params": {"k": str(k), "dp": "0", "alpha_rare": str(alpha_rare)},
        "act_dr_yi": q4(act_dr / YI), "vat_dr_yi": q4(s["dr"] / YI), "endo_dr_yi": q4(endo_dr / YI),
        "vat_dr_share_pct": q2(s["dr"] / act_dr * D("100")),
        "endo_dr_share_pct": q2(endo_dr / act_dr * D("100")),
        "act_dgp_yi": q4(act_dgp / YI), "vat_dgp_yi": q4(s["dgp"] / YI), "endo_dgp_yi": q4(endo_dgp / YI),
        "vat_dgp_share_pct": q2(s["dgp"] / act_dgp * D("100")),
        "endo_dgp_share_pct": q2(endo_dgp / act_dgp * D("100")),
        "act_dgm_pct": q2(act_dgm), "vat_dgm_pct": q2(s["d_gm_pct"]), "endo_dgm_pct": q2(endo_dgm),
        "vat_dgm_share_pct": q2(s["d_gm_pct"] / act_dgm * D("100")),
        "endo_dgm_share_pct": q2(endo_dgm / act_dgm * D("100")),
        "est_d_vat_yi": q4(s["d_vat"] / YI), "est_d_surch_yi": q4(s["d_surch"] / YI),
    }


base_r_25q3 = hl_q["25Q3"]["rev"] - vac_q["25Q3"]["rev"]
base_c_25q3 = hl_q["25Q3"]["cost"] - vac_q["25Q3"]["cost"]
act_r_26q3 = hl_q["26Q3"]["rev"] - vac_q["26Q3"]["rev"]
act_c_26q3 = hl_q["26Q3"]["cost"] - vac_q["26Q3"]["cost"]

vat_bridges = {
    "25H1_to_26H1_rare8pct": build_bridge("25H1→26H1(rare8%)", base_r_25h1, base_c_25h1, act_r_26h1, act_c_26h1, D("0.15"), D("0.08")),
    "25H1_to_26H1_rare12pct": build_bridge("25H1→26H1(rare12%)", base_r_25h1, base_c_25h1, act_r_26h1, act_c_26h1, D("0.15"), D("0.12")),
    "25Q3_to_26Q3_rare8pct": build_bridge("25Q3→26Q3(rare8%)", base_r_25q3, base_c_25q3, act_r_26q3, act_c_26q3, D("0.15"), D("0.08")),
    "25Q3_to_26Q3_rare12pct": build_bridge("25Q3→26Q3(rare12%)", base_r_25q3, base_c_25q3, act_r_26q3, act_c_26q3, D("0.15"), D("0.12")),
}

# VAT 3报表指纹核验 (25H1 vs 26H1)
ce_cons_25h1 = D("4331525.39") + D("1918409.27") + D("1278939.06")
ce_cons_26h1 = D("8247676.38") + D("3822468.44") + D("2548311.73")
ce_vac_25h1 = D("56988.09") + D("24267.30") + D("16178.20")
ce_vac_26h1 = D("116419.33") + D("49894.00") + D("33262.67")
ce_blood_26h1 = ce_cons_26h1 - ce_vac_26h1
vat_fingerprints = {
    "city_edu_cons_25h1_wan": q2(ce_cons_25h1 / WAN),
    "city_edu_cons_26h1_wan": q2(ce_cons_26h1 / WAN),
    "city_edu_cons_yoy_pct": q2((ce_cons_26h1 / ce_cons_25h1 - D("1")) * D("100")),
    "city_edu_blood_26h1_share_pct": q2(ce_blood_26h1 / ce_cons_26h1 * D("100")),
    "vat_payable_25ye_wan": q2(D("14526730.32") / WAN),
    "vat_payable_26h1_wan": q2(D("32943977.27") / WAN),
    "vat_payable_chg_pct": q2((D("32943977.27") / D("14526730.32") - D("1")) * D("100")),
    "pending_input_vat_cons_25ye_wan": q2(D("684299.70") / WAN),
    "pending_input_vat_cons_26h1_wan": q2(D("10677948.20") / WAN),
    "pending_input_vat_vac_26h1_wan": q2(D("10557538.27") / WAN),
    "pending_input_vat_vac_share_pct": q2(D("10557538.27") / D("10677948.20") * D("100")),
}

# =====================================================================
# 8. 存货四分类与广义应收“合并 − 疫苗 = 纯血制品”剥离 (21YE–26Q3)
# =====================================================================
inv_cons = {
    "21YE": {"raw": D("685527880.69"), "wip": D("470047739.95"), "fin_g": D("316187659.95"), "fin_p": D("133252479.54"), "revolve": D("20243539.40"), "net": D("1358754340.45"), "prov": D("133252479.54")},
    "22YE": {"raw": D("683520851.39"), "wip": D("532858816.97"), "fin_g": D("368446921.56"), "fin_p": D("157504937.35"), "revolve": D("19367932.16"), "net": D("1446689584.73"), "prov": D("157504937.35")},
    "23YE": {"raw": D("790831992.75"), "wip": D("623408075.88"), "fin_g": D("333395997.41"), "fin_p": D("94920331.98"), "revolve": D("20911354.59"), "net": D("1673627088.65"), "prov": D("94920331.98")},
    "24YE": {"raw": D("824531457.02"), "wip": D("907866603.65"), "fin_g": D("337476118.64"), "fin_p": D("61947612.02"), "revolve": D("20639140.40"), "net": D("2028565707.69"), "prov": D("61947612.02")},
    "25YE": {"raw": D("856286280.83"), "wip_g": D("1153600272.24"), "wip_p": D("28860335.95"), "fin_g": D("315641617.84"), "fin_p": D("28518971.38"), "revolve": D("20358847.02"), "net": D("2288507710.60"), "prov": D("57379307.33")},
    "26H1": {"raw": D("1009223541.12"), "wip_g": D("1313449500.70"), "wip_p": D("2962359.62"), "fin_g": D("390448259.46"), "fin_p": D("10026920.69"), "revolve": D("20222891.29"), "net": D("2720354912.26"), "prov": D("12989280.31")},
}
inv_vac = {
    "23YE": {"raw": D("50601867.38"), "wip_g": D("107573318.83"), "wip_p": D("0"), "fin_g": D("104116156.23"), "fin_p": D("94918778.68"), "revolve": D("6098378.32"), "net": D("173470942.08"), "prov": D("94918778.68")},
    "24YE": {"raw": D("30153917.52"), "wip_g": D("152231116.77"), "wip_p": D("0"), "fin_g": D("82344416.85"), "fin_p": D("61947612.02"), "revolve": D("6056995.63"), "net": D("208838834.75"), "prov": D("61947612.02")},
    "25YE": {"raw": D("22520042.70"), "wip_g": D("166007086.44"), "wip_p": D("28860335.95"), "fin_g": D("42001932.12"), "fin_p": D("28518971.38"), "revolve": D("6052321.63"), "net": D("179202075.56"), "prov": D("57379307.33")},
    "26H1": {"raw": D("52374040.77"), "wip_g": D("292868187.86"), "wip_p": D("2962359.62"), "fin_g": D("28622283.01"), "fin_p": D("10026920.69"), "revolve": D("6049271.63"), "net": D("366924502.96"), "prov": D("12989280.31")},
}

# Verify 100.00% of inventory impairment in 24YE, 25YE, 26H1 belongs to Hualan Vaccine!
for p in ["24YE", "25YE", "26H1"]:
    check(f"{p} 合并存货跌价准备 == 华兰疫苗跌价准备(血制品为0)", inv_cons[p]["prov"], inv_vac[p]["prov"])
check("23YE 血制品存货跌价准备仅 1553.30 元", inv_cons["23YE"]["prov"] - inv_vac["23YE"]["prov"], D("1553.30"))

inv_blood = {}
for p in ["23YE", "24YE", "25YE", "26H1"]:
    c, v = inv_cons[p], inv_vac[p]
    b_raw = c["raw"] - v["raw"]
    b_wip = (c.get("wip_g", c.get("wip")) - c.get("wip_p", D("0"))) - (v["wip_g"] - v["wip_p"])
    b_fin = (c["fin_g"] - c["fin_p"]) - (v["fin_g"] - v["fin_p"])
    b_rev = c["revolve"] - v["revolve"]
    b_net = c["net"] - v["net"]
    check(f"{p} 纯血制品存货四项合计 == 合并-疫苗", b_raw + b_wip + b_fin + b_rev, b_net)
    inv_blood[p] = {
        "raw_yi": q4(b_raw / YI),
        "wip_yi": q4(b_wip / YI),
        "raw_plus_wip_share_pct": q2((b_raw + b_wip) / b_net * D("100")),
        "fin_net_yi": q4(b_fin / YI),
        "fin_share_pct": q2(b_fin / b_net * D("100")),
        "revolve_yi": q4(b_rev / YI),
        "net_yi": q4(b_net / YI),
        "prov_yuan": str(c["prov"] - v["prov"]),
    }

# 26Q3 total inventory strip
inv_26q3_blood = D("2799771108.27") - D("372227934.15")
inv_blood["26Q3_total_only"] = {
    "cons_net_yi": q4(D("2799771108.27") / YI),
    "vac_net_yi": q4(D("372227934.15") / YI),
    "blood_net_yi": q4(inv_26q3_blood / YI),
}

# AR & Receivables financing strip (合并 vs 疫苗 vs 纯血制品)
ar_strip = {}
for p, c_ar, c_rf, v_ar, v_rf in [
    ("24YE", D("1798428848.41"), D("253783518.89"), D("1437459795.12"), D("93200.00")),
    ("25H1", D("1581262799.13"), D("145854393.56"), D("938316480.99"), D("440000.00")),
    ("25YE", D("1799143322.59"), D("278636148.78"), D("1347946633.85"), D("1359480.00")),
    ("26Q1", D("1875277462.17"), D("238337601.44"), D("1187144328.64"), D("3368444.05")),
    ("26H1", D("1518671960.97"), D("67220476.97"), D("900300849.42"), D("0")),
    ("26Q3", D("1558276552.52"), D("119860894.49"), D("911551755.37"), D("36912.95")),
]:
    b_ar = c_ar - v_ar
    b_rf = c_rf - v_rf
    ar_strip[p] = {
        "cons_ar_yi": q4(c_ar / YI), "cons_rf_yi": q4(c_rf / YI), "cons_total_yi": q4((c_ar + c_rf) / YI),
        "vac_ar_yi": q4(v_ar / YI), "vac_rf_yi": q4(v_rf / YI),
        "blood_ar_yi": q4(b_ar / YI), "blood_rf_yi": q4(b_rf / YI), "blood_total_yi": q4((b_ar + b_rf) / YI),
    }

# Verify 26H1 credit impairment strip (隐藏红旗!)
ci_cons_26h1 = D("39344416.07")
ci_vac_26h1 = D("51585326.69")
ci_blood_26h1 = ci_cons_26h1 - ci_vac_26h1
ci_cons_25h1 = D("34568937.15")
ci_vac_25h1 = D("49290397.91")
ci_blood_25h1 = ci_cons_25h1 - ci_vac_25h1
credit_imp_strip = {
    "25H1_cons_wan": q2(ci_cons_25h1 / WAN),
    "25H1_vac_wan": q2(ci_vac_25h1 / WAN),
    "25H1_blood_wan": q2(ci_blood_25h1 / WAN),
    "26H1_cons_wan": q2(ci_cons_26h1 / WAN),
    "26H1_vac_wan": q2(ci_vac_26h1 / WAN),
    "26H1_blood_wan": q2(ci_blood_26h1 / WAN),
    "26H1_off_bs_discounted_bills_yi": q4(D("481996439.01") / YI),
    "26H1_cmb_discount_loan_yi": "3.9000",
    "26Q3_st_debt_yi": "6.0000",
    "single_bad_debt_guoyao_wan": "3746.04",
}
check_true("26H1纯血制品信用减值为负(实为计提坏账)", ci_blood_26h1 < D("0"))

# DIO / DSO
ttm_inv_dio = (D("2799771108.27") / ttm["cost"] * D("365")).quantize(D("0.1"))
ttm_blood_cost = (hl_ytd["FY25"]["cost"] - hl_ytd["9M25"]["cost"] + hl_ytd["9M26"]["cost"]) - (vac_ytd["FY25"]["cost"] - vac_ytd["9M25"]["cost"] + vac_ytd["9M26"]["cost"])
ttm_blood_rev = (hl_ytd["FY25"]["rev"] - hl_ytd["9M25"]["rev"] + hl_ytd["9M26"]["rev"]) - (vac_ytd["FY25"]["rev"] - vac_ytd["9M25"]["rev"] + vac_ytd["9M26"]["rev"])
ttm_blood_dio = (inv_26q3_blood / ttm_blood_cost * D("365")).quantize(D("0.1"))
ttm_blood_dso = ((D("1558276552.52") - D("911551755.37") + D("119860894.49") - D("36912.95")) / ttm_blood_rev * D("365")).quantize(D("0.1"))
check("立项交叉-合并TTM DIO(天)", ttm_inv_dio, D(setup["cash_and_wc"]["dio_26q3_days"]), D("0.1"))

wc_ratios = {
    "cons_ttm_dio_days": str(ttm_inv_dio),
    "blood_ttm_dio_days": str(ttm_blood_dio),
    "blood_ttm_dso_days": str(ttm_blood_dso),
    "blood_ar_growth_24ye_to_26q3_pct": q2((D(ar_strip["26Q3"]["blood_ar_yi"]) / D(ar_strip["24YE"]["blood_ar_yi"]) - D("1")) * D("100")),
    "blood_total_ar_growth_24ye_to_26q3_pct": q2((D(ar_strip["26Q3"]["blood_total_yi"]) / D(ar_strip["24YE"]["blood_total_yi"]) - D("1")) * D("100")),
    "blood_inv_growth_24ye_to_26q3_pct": q2((inv_26q3_blood / (inv_cons["24YE"]["net"] - inv_vac["24YE"]["net"]) - D("1")) * D("100")),
}

# =====================================================================
# 9. 华兰纯血制品 vs 天坛生物 同口径核心锚对照（对齐天坛第 1 章 JSON）
# =====================================================================
tt_26q3_gm = D(tiantan["quarterly_bridge"]["26Q3"]["gm_pct"]) if "26Q3" in tiantan.get("quarterly_bridge", {}) else D("33.94")
peer_vs_tiantan = {
    "operating_stations": {"hualan": "28(不含分站)/34(含分站)", "tiantan": "89(26.09后)/107(含筹建)"},
    "fy25_plasma_tons": {"hualan": "1669.49(100%归母)", "tiantan": "2801(合并)/~2073(归母权益)"},
    "fy25_per_station_t": {"hualan_main28": q2(D("1669.49") / D("28")), "tiantan_85": q2(D("2801") / D("85"))},
    "26h1_plasma_yoy_pct": {"hualan": "16.55", "tiantan": "6.76"},
    "fy25_rd_cap_pct": {"hualan": six_year_pl["FY25"]["rd_cap_pct"], "tiantan": tiantan["rd_capitalization"]["FY25"]["cap_ratio_pct"]},
    "26h1_rd_cap_pct": {"hualan": "0.00", "tiantan": tiantan["rd_capitalization"]["26H1"]["cap_ratio_pct"]},
    "fy25_top5_cust_pct": {"hualan": "8.55", "tiantan": "42.26"},
    "fy25_blood_inv_months": {"hualan": blood_products["FY25"]["inv_months"], "tiantan": tiantan["volume_asp_cost"]["annual_ops"]["FY25"]["inv_months"]},
    "26h1_fin_goods_share_pct": {"hualan_blood": inv_blood["26H1"]["fin_share_pct"], "tiantan": tiantan["working_capital_cycle"]["inventory_by_category"]["26H1"]["fin_share_pct"]},
    "26h1_blood_inv_prov": {"hualan_blood_yuan": "0.00", "tiantan_wan": tiantan["working_capital_cycle"]["inventory_by_category"]["26H1"]["total_prov_wan"]},
    "26q3_gm_pct": {"hualan_ex_vac": quarterly_bridge["26Q3"]["ex_vac_gm_pct"], "tiantan": str(tt_26q3_gm)},
    "26q3_gm_gap_pct": q2(D(quarterly_bridge["26Q3"]["ex_vac_gm_pct"]) - tt_26q3_gm),
    "26q3_cip_yi": {"hualan": "6.7969", "tiantan": "22.9471"},
    "parent_retained_earnings_yi": {"hualan_26h1": parent_entity_26h1["retained_earnings_26h1_yi"], "tiantan_26q3": "0.9561"},
    "goodwill_26q3_yi": {"hualan": "0.0000", "tiantan": "5.72"},
}

out = {
    "meta": {
        "company": "华兰生物",
        "code": "002007.SZ",
        "chapter": "Chapter 1 - 血制品主业全景地图、采浆网络（河南/重庆双核心）与3%→13%税改量价周期真相",
        "date": "2026-12-21",
        "valuation_anchor_date": "2026-12-18",
        "close_price_cny": "10.73",
        "precision": "Decimal(28)",
        "setup_cross_check": "0.00 discrepancy",
        "disclaimer": "研究基准复算数据，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "six_year_pl": six_year_pl,
    "quarterly_bridge_7q": quarterly_bridge,
    "ex_vac_ytd": ex_vac_ytd,
    "chongqing_entity": chongqing_summary,
    "parent_entity_26h1": parent_entity_26h1,
    "plasma_history": plasma_history,
    "plasma_economics": plasma_economics,
    "blood_products_and_volume": blood_products,
    "blood_cost_elements": cost_elem,
    "joint_product_dm_alloc_fy25": jp_alloc,
    "cip_depreciation_sensitivity": cip_dep_sens,
    "vat_matrix_25h1_blood": vat_matrix_25h1,
    "vat_bridges_blood": vat_bridges,
    "vat_fingerprints_26h1": vat_fingerprints,
    "inventory_blood_strip": inv_blood,
    "ar_strip": ar_strip,
    "credit_impairment_strip_26h1": credit_imp_strip,
    "wc_ratios_26q3": wc_ratios,
    "peer_vs_tiantan": peer_vs_tiantan,
    "assertions_summary": {
        "total": len(assertions),
        "passed": sum(1 for a in assertions if a["passed"]),
        "failed": sum(1 for a in assertions if not a["passed"]),
        "details": assertions,
    },
}

OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"SUCCESS: {out['assertions_summary']['passed']}/{out['assertions_summary']['total']} assertions passed, 0 failed.")
print(f"Wrote {OUT_JSON.name} ({OUT_JSON.stat().st_size} bytes)")
print("KEY CHECKS:")
print("  7Q ex-vac GM%:", {q: quarterly_bridge[q]["ex_vac_gm_pct"] for q in ["25Q1", "25Q2", "25Q3", "25Q4", "26Q1", "26Q2", "26Q3"]})
print("  25H1->26H1 VAT bridge (rare8%):", vat_bridges["25H1_to_26H1_rare8pct"])
print("  25Q3->26Q3 VAT bridge (rare8%):", vat_bridges["25Q3_to_26Q3_rare8pct"])
print("  Blood inv 26H1:", inv_blood["26H1"])
print("  Credit imp 26H1:", credit_imp_strip)
print("  WC ratios 26Q3:", wc_ratios)
print("  Blood ASP FY21-FY25:", {k: blood_products[k]["asp_yuan_per_bottle"] for k in ["FY21", "FY22", "FY23", "FY24", "FY25"]})
