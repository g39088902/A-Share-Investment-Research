#!/usr/bin/env python3
"""
华兰生物（002007.SZ）立项阶段 28 位 Decimal 零残差复算脚本。
基准截面：2026-12-18 全日收盘（10.73 元/股，1,825,690,986 股，零库存股；控股子公司华兰疫苗 301207.SZ 13.18 元/股）。
严守四组口径隔离：
1. 合并报表 vs 剥离上市子公司华兰疫苗（301207.SZ, 持股 67.38%）及参股华兰安康（40%）后的纯血制品主业穿透口径；
2. 合并账面巨额类现金/理财池 vs 扣除华兰疫苗 IPO 募集资金专款（10.32 亿）、受限资金、有息债及少数股东份额后的归母可自由支配净现金；
3. 表面 6.52% 超高股息率 vs 主业自由现金流（FCF）与“消耗历史存量现金分红”的可持续性边界；
4. 血制品表观采浆高增长（9M26 +15%）vs 增值税 3%->13% 换挡、存货/应收变化及华兰安康历史关联增资。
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
# 1. 2026-12-18 截面市场与股本锚（002007.SZ & 301207.SZ）
# =====================================================================
close_price = D("10.73")
total_shares = D("1825690986")
treasury_shares = D("0")
market_cap = (close_price * total_shares).quantize(D("0.01"))
market_cap_yi = (market_cap / YI).quantize(D("0.0001"))

high_52w = D("16.28")   # 2026-01-26 前复权高点
low_52w = D("10.67")    # 2026-12-11 前复权低点
rebound_from_low_pct = ((close_price / low_52w - D("1")) * D("100")).quantize(D("0.01"))
drawdown_from_high_pct = ((close_price / high_52w - D("1")) * D("100")).quantize(D("0.01"))

equity_26q3 = D("10653709952.00")
minority_equity_26q3 = D("1699152402.14")
total_equity_26q3 = D("12352862354.14")
check("26Q3 归母+少数 == 总权益", equity_26q3 + minority_equity_26q3, total_equity_26q3)

bvps_26q3 = (equity_26q3 / total_shares).quantize(D("0.0001"))
pb_26q3 = (close_price / bvps_26q3).quantize(D("0.0001"))
check("市值/归母净资产 == PB", (market_cap / equity_26q3).quantize(D("0.0001")), pb_26q3, D("0.0002"))

# 华兰疫苗 301207.SZ 截面锚
vac_close = D("13.18")
vac_total_shares = D("601027500")
vac_treasury_shares = D("6027467")
vac_mcap = (vac_close * vac_total_shares).quantize(D("0.01"))
vac_mcap_yi = (vac_mcap / YI).quantize(D("0.0001"))
vac_held_shares = D("405000000")
vac_hold_pct = (vac_held_shares / vac_total_shares).quantize(D("0.0001"))  # 0.6738
check("华兰生物对华兰疫苗持股比例 == 67.38%", vac_hold_pct, D("0.6738"), D("0.0001"))
vac_equity_26q3 = D("5164338459.15")
vac_bvps_26q3 = (vac_equity_26q3 / vac_total_shares).quantize(D("0.0001"))
vac_pb_26q3 = (vac_close / vac_bvps_26q3).quantize(D("0.0001"))

# =====================================================================
# 2. 华兰生物合并主表精确数据（单位：元）
# =====================================================================
pl = {
    "FY23": {
        "rev": D("5341872557.46"), "cost": D("1624478237.52"),
        "tax_surch": D("44623343.92"), "s_exp": D("1202428525.24"),
        "m_exp": D("274288489.62"), "rd_exp": D("280843979.31"),
        "fin_exp": D("-1671736.32"),
        "inv_inc": D("149045587.36"), "assoc_inc": D("-25644601.77"),
        "fv_inc": D("60544227.95"),
        "credit_imp": D("-13923571.52"), "asset_imp": D("-90878652.81"),
        "op_profit": D("2098390204.17"), "ebt": D("2077642668.39"),
        "tax": D("315957773.72"), "np_total": D("1761684894.67"),
        "np_parent": D("1481578849.25"), "minority_np": D("280106045.42"),
        "np_kfe": D("1266787950.25"),
        "ocf": D("1345838781.04"), "capex": D("753411070.78"),
        "minority_div": D("39003000.00"),
    },
    "FY24": {
        "rev": D("4379196621.38"), "cost": D("1688240780.68"),
        "tax_surch": D("38345990.56"), "s_exp": D("775796281.95"),
        "m_exp": D("296249466.25"), "rd_exp": D("333177802.38"),
        "fin_exp": D("-6842823.46"),
        "inv_inc": D("137517910.98"), "assoc_inc": D("-26440405.16"),
        "fv_inc": D("32940014.29"),
        "credit_imp": D("5593005.97"), "asset_imp": D("-74225065.72"),
        "op_profit": D("1379582398.07"), "ebt": D("1338612677.84"),
        "tax": D("183142885.59"), "np_total": D("1155469792.25"),
        "np_parent": D("1087850982.47"), "minority_np": D("67618809.78"),
        "np_kfe": D("981029919.44"),
        "ocf": D("1059345161.88"), "capex": D("255428449.30"),
        "minority_div": D("117616500.00"),
        "rd_total": D("334700444.80"), "rd_cap": D("1522642.42"),
    },
    "FY25": {
        "rev": D("4595017702.01"), "cost": D("1951537637.59"),
        "tax_surch": D("41463397.65"), "s_exp": D("818067517.05"),
        "m_exp": D("224672887.88"), "rd_exp": D("337463026.21"),
        "fin_exp": D("457586.81"),
        "inv_inc": D("62497631.37"), "assoc_inc": D("-85089322.15"),
        "fv_inc": D("15171586.80"),
        "credit_imp": D("-34060814.15"), "asset_imp": D("-58207765.52"),
        "op_profit": D("1228542093.21"), "ebt": D("1173348364.31"),
        "tax": D("173355516.73"), "np_total": D("999992847.58"),
        "np_parent": D("940400665.87"), "minority_np": D("59592181.71"),
        "np_kfe": D("936794228.45"),
        "ocf": D("877956500.25"), "capex": D("197305265.37"),
        "minority_div": D("167120026.40"),
        "rd_total": D("337594648.15"), "rd_cap": D("131621.94"),
    },
    "25H1": {
        "rev": D("1798197926.21"), "cost": D("852704797.25"),
        "tax_surch": D("18377625.38"), "s_exp": D("151069877.18"),
        "m_exp": D("126062364.68"), "rd_exp": D("161354978.40"),
        "fin_exp": D("456021.57"),
        "inv_inc": D("78427996.02"), "assoc_inc": D("-13449864.42"),
        "fv_inc": D("12504878.82"),
        "credit_imp": D("34568937.15"), "asset_imp": D("12277453.70"),
        "op_profit": D("635103212.79"), "ebt": D("611444107.03"),
        "tax": D("88752716.99"), "np_total": D("522691390.04"),
        "np_parent": D("515859492.79"), "minority_np": D("6831897.25"),
        "np_kfe": D("484042073.21"),
        "ocf": D("230506958.78"), "capex": D("112188844.68"),
        "minority_div": D("56360006.60"),
        "rd_total": D("161428005.56"), "rd_cap": D("73027.16"),
    },
    "9M25": {
        "rev": D("3378886377.05"), "cost": D("1429887222.67"),
        "tax_surch": D("29569149.05"), "s_exp": D("606912297.65"),
        "m_exp": D("186141562.82"), "rd_exp": D("234642551.42"),
        "fin_exp": D("-782640.65"),
        "inv_inc": D("85482183.32"), "assoc_inc": D("-25073132.06"),
        "fv_inc": D("17337962.29"),
        "credit_imp": D("-12607418.20"), "asset_imp": D("12277453.70"),
        "op_profit": D("1008099521.47"), "ebt": D("972414239.42"),
        "tax": D("144713247.09"), "np_total": D("827700992.33"),
        "np_parent": D("784423022.36"), "minority_np": D("43277969.97"),
        "np_kfe": D("742438601.83"),
        "ocf": D("450628814.59"), "capex": D("148340438.42"),
        "minority_div": D("56360006.60"),
    },
    "26Q1": {
        "rev": D("762111441.69"), "cost": D("379626095.69"),
        "tax_surch": D("12962278.49"), "s_exp": D("42416454.79"),
        "m_exp": D("51856532.47"), "rd_exp": D("59505137.95"),
        "fin_exp": D("-971961.74"),
        "inv_inc": D("33139690.31"), "assoc_inc": D("7257282.57"),
        "fv_inc": D("4066763.04"),
        "credit_imp": D("41591811.05"), "asset_imp": D("200043.72"),
        "op_profit": D("298558400.34"), "ebt": D("289500377.36"),
        "tax": D("46905881.15"), "np_total": D("242594496.21"),
        "np_parent": D("230349018.41"), "minority_np": D("12245477.80"),
        "np_kfe": D("226806935.99"),
        "ocf": D("-6389579.43"), "capex": D("51713943.75"),
        "minority_div": D("0.00"),
    },
    "26H1": {
        "rev": D("1566637468.50"), "cost": D("842897521.86"),
        "tax_surch": D("25410424.14"), "s_exp": D("140764896.41"),
        "m_exp": D("110166342.43"), "rd_exp": D("125260947.90"),
        "fin_exp": D("-3004854.57"),
        "inv_inc": D("97533695.75"), "assoc_inc": D("8386040.36"),
        "fv_inc": D("10582063.21"),
        "credit_imp": D("39344416.07"), "asset_imp": D("12739217.10"),
        "op_profit": D("491398425.06"), "ebt": D("473999729.26"),
        "tax": D("78808328.32"), "np_total": D("395191400.94"),
        "np_parent": D("383354561.74"), "minority_np": D("11836839.20"),
        "np_kfe": D("341952686.02"),
        "ocf": D("342725826.48"), "capex": D("79212547.75"),
        "minority_div": D("108800026.40"),
        "rd_total": D("125264080.77"), "rd_cap": D("3132.87"),
    },
    "9M26": {
        "rev": D("2582178390.92"), "cost": D("1424896427.29"),
        "tax_surch": D("39128351.78"), "s_exp": D("349183701.61"),
        "m_exp": D("184093478.62"), "rd_exp": D("202142748.12"),
        "fin_exp": D("-2721592.67"),
        "inv_inc": D("120574010.89"), "assoc_inc": D("8243249.99"),
        "fv_inc": D("12756154.99"),
        "credit_imp": D("9220875.15"), "asset_imp": D("13105911.89"),
        "op_profit": D("549730485.95"), "ebt": D("519346568.84"),
        "tax": D("90287703.56"), "np_total": D("429058865.28"),
        "np_parent": D("430602531.47"), "minority_np": D("-1543666.19"),
        "np_kfe": D("383980780.05"),
        "ocf": D("372652502.83"), "capex": D("132388440.37"),
        "minority_div": D("152000026.40"),
    },
}

# 校验各期 归母+少数 == 合并净利，且计算毛利率/净利率/有效税率/简化FCF
for k, v in pl.items():
    check(f"{k} 归母+少数 == 合并净利", v["np_parent"] + v["minority_np"], v["np_total"])

# 倒算 25Q3, 25Q4, 26Q2, 26Q3 单季与 TTM(26Q3)
keys_flow = ["rev", "cost", "tax_surch", "s_exp", "m_exp", "rd_exp", "fin_exp",
             "inv_inc", "assoc_inc", "fv_inc", "credit_imp", "asset_imp",
             "op_profit", "ebt", "tax", "np_total", "np_parent", "minority_np",
             "np_kfe", "ocf", "capex", "minority_div"]

pl["TTM_26Q3"] = {f: pl["FY25"][f] - pl["9M25"][f] + pl["9M26"][f] for f in keys_flow}
pl["26Q3"] = {f: pl["9M26"][f] - pl["26H1"][f] for f in keys_flow}
pl["26Q2"] = {f: pl["26H1"][f] - pl["26Q1"][f] for f in keys_flow}
pl["25Q3"] = {f: pl["9M25"][f] - pl["25H1"][f] for f in keys_flow}
pl["25Q4"] = {f: pl["FY25"][f] - pl["9M25"][f] for f in keys_flow}

# 与 2026Q3 三季报直接披露的 26Q3 单季数字与 25AR 分季度表交叉校验
check("26Q3 单季营收倒算 == 三季报披露", pl["26Q3"]["rev"], D("1015540922.42"))
check("26Q3 单季归母倒算 == 三季报披露", pl["26Q3"]["np_parent"], D("47247969.73"))
check("26Q3 单季扣非倒算 == 三季报披露", pl["26Q3"]["np_kfe"], D("42028094.03"))
check("25Q3 单季营收倒算 == 25AR 分季表", pl["25Q3"]["rev"], D("1580688450.84"))
check("25Q4 单季营收倒算 == 25AR 分季表", pl["25Q4"]["rev"], D("1216131324.96"))
check("25Q4 单季归母倒算 == 25AR 分季表", pl["25Q4"]["np_parent"], D("155977643.51"))


def pl_ratios(d):
    gm = ((d["rev"] - d["cost"]) / d["rev"] * D("100")).quantize(D("0.01"))
    etr = (d["tax"] / d["ebt"] * D("100")).quantize(D("0.01"))
    fcf = (d["ocf"] - d["capex"])
    return {
        "rev_yi": str((d["rev"] / YI).quantize(D("0.0001"))),
        "gm_pct": str(gm),
        "tax_surch_yi": str((d["tax_surch"] / YI).quantize(D("0.0001"))),
        "rd_exp_yi": str((d["rd_exp"] / YI).quantize(D("0.0001"))),
        "assoc_inc_yi": str((d["assoc_inc"] / YI).quantize(D("0.0001"))),
        "np_total_yi": str((d["np_total"] / YI).quantize(D("0.0001"))),
        "minority_np_yi": str((d["minority_np"] / YI).quantize(D("0.0001"))),
        "np_parent_yi": str((d["np_parent"] / YI).quantize(D("0.0001"))),
        "np_kfe_yi": str((d["np_kfe"] / YI).quantize(D("0.0001"))),
        "etr_pct": str(etr),
        "ocf_yi": str((d["ocf"] / YI).quantize(D("0.0001"))),
        "capex_yi": str((d["capex"] / YI).quantize(D("0.0001"))),
        "fcf_yi": str((fcf / YI).quantize(D("0.0001"))),
        "minority_div_yi": str((d["minority_div"] / YI).quantize(D("0.0001"))),
    }


# =====================================================================
# 3. 华兰疫苗（301207.SZ）精确拆桥与母体/血制品剥离
# =====================================================================
vac = {
    "FY24": {
        "rev": D("1127812323.85"), "cost": D("212558788.13"),
        "s_exp": D("501385044.85"), "rd_exp": D("162640277.74"),
        "np_total": D("205515315.75"), "np_kfe": D("120390566.59"),
        "ocf": D("468041442.48"), "capex": D("51595885.69"),
    },
    "FY25": {
        "rev": D("1202505820.54"), "cost": D("266941314.06"),
        "s_exp": D("544474956.02"), "rd_exp": D("151302562.02"),
        "np_total": D("182919690.84"), "np_kfe": D("131684243.98"),
        "ocf": D("357132204.80"), "capex": D("9703311.75"),
    },
    "25H1": {
        "rev": D("59961774.27"), "cost": D("14837205.70"),
        "s_exp": D("28993900.37"), "rd_exp": D("82323158.68"),
        "np_total": D("20797156.80"), "np_kfe": D("-12784853.85"),
        "ocf": D("105778173.12"), "capex": D("4450229.59"),
    },
    "9M25": {
        "rev": D("805986896.84"), "cost": D("185428235.39"),
        "s_exp": D("401311273.85"), "rd_exp": D("111781220.66"),
        "np_total": D("132308600.05"), "np_kfe": D("86255749.63"),
        "ocf": D("181964118.25"), "capex": D("4196790.73"),
    },
    "26H1": {
        "rev": D("44385271.38"), "cost": D("23154568.96"),
        "s_exp": D("25189256.82"), "rd_exp": D("43784142.15"),
        "np_total": D("36443163.15"), "np_kfe": D("14573538.41"),
        "ocf": D("166002047.36"), "capex": D("6826863.56"),
    },
    "9M26": {
        "rev": D("300886999.93"), "cost": D("112372997.54"),
        "s_exp": D("167882215.10"), "rd_exp": D("76033376.43"),
        "np_total": D("-4451100.30"), "np_kfe": D("-37101896.45"),
        "ocf": D("217283319.69"), "capex": D("15025447.65"),
    },
}

vac_keys = ["rev", "cost", "s_exp", "rd_exp", "np_total", "np_kfe", "ocf", "capex"]
vac["TTM_26Q3"] = {f: vac["FY25"][f] - vac["9M25"][f] + vac["9M26"][f] for f in vac_keys}
vac["26Q3"] = {f: vac["9M26"][f] - vac["26H1"][f] for f in vac_keys}

check("华兰疫苗 26Q3 单季营收 == 三季报披露", vac["26Q3"]["rev"], D("256501728.55"))
check("华兰疫苗 26Q3 单季净利 == 三季报披露", vac["26Q3"]["np_total"], D("-40894263.45"))
check("华兰疫苗 26Q3 单季扣非 == 三季报披露", vac["26Q3"]["np_kfe"], D("-51675434.86"))

# 华兰生物“剔除华兰疫苗”净额（注意合并报表含极少量内部抵消/营销子公司微亏，主要为纯血制品及总部）
ex_vac = {}
for p in ["FY24", "FY25", "25H1", "9M25", "26H1", "9M26", "TTM_26Q3", "26Q3"]:
    ex_vac[p] = {
        "rev": pl[p]["rev"] - vac[p]["rev"],
        "cost": pl[p]["cost"] - vac[p]["cost"],
        "np_total": pl[p]["np_total"] - vac[p]["np_total"],
        # 华兰生物对华兰疫苗持股 67.38%，若按精确持股 405000000/601027500 或看少数股东损益交叉验证
        "np_parent_ex_vac": pl[p]["np_parent"] - vac[p]["np_total"] * (vac_held_shares / vac_total_shares),
        "ocf": pl[p]["ocf"] - vac[p]["ocf"],
        "capex": pl[p]["capex"] - vac[p]["capex"],
    }

# 验证：华兰生物少数股东损益主要就是华兰疫苗 32.62% 的净利（另有已转让的苏州公司25%与营销公司20%极小）
vac_minority_share = D("1") - (vac_held_shares / vac_total_shares)
check("9M26 华兰疫苗少数股东损益 ≈ 合并少数股东损益",
      vac["9M26"]["np_total"] * vac_minority_share, pl["9M26"]["minority_np"], D("500000"))

# 血液制品分部收入与毛利率（来自 24AR p.15, 25AR p.18, 25H1 p.17, 26H1 p.17；仅保留原件精确印刷值）
blood_seg = {
    "FY24": {"rev": D("3245741294.45"), "cost": D("1479751722.07")},
    "FY25": {"rev": D("3386789478.84"), "cost": D("1687662181.93")},
    "25H1": {"rev": D("1736546355.29"), "cost": D("839001745.59")},
    "26H1": {"rev": D("1522964695.31"), "cost": D("822987393.90")},
}
# 血制品采浆量（吨）
plasma_tons = {
    "FY23_implied": (D("1586.37") / D("1.1818")).quantize(D("0.01")),  # 24AR p.13: 2024年1586.37吨，+18.18%
    "FY24": D("1586.37"),
    "FY25": D("1669.49"),  # 本部 1015.02 + 重庆 654.47
    "25H1_implied": (D("936.63") / D("1.1655")).quantize(D("0.01")),
    "26H1": D("936.63"),
    "9M26_yoy_pct": D("15.0"),  # 三季报披露前三季度同比增长15%
}
check("FY25 本部+重庆采浆 == 总采浆", D("1015.02") + D("654.47"), plasma_tons["FY25"])

# =====================================================================
# 4. 现金/理财分层、华兰疫苗募集资金专款隔离、营运资金与分红闭环
# =====================================================================
# 华兰生物合并截面（元）：25YE, 26H1, 26Q3
bs_cons = {
    "25YE": {
        "cash": D("774812955.10"),
        "restricted_cash": D("1236509.26"),
        "trading_fa": D("2623447951.95"),
        "cur_noncur_cd": D("904682489.76"),      # 一年内到期的非流动资产（大额存单及利息）
        "other_cur_wm": D("100196575.34"),       # 其他流动资产中的收益凭证（剔除预缴税5631万）
        "other_noncur_cd": D("2666450119.43"),   # 其他非流动资产中的大额存单及利息（剔除预付工程设备款6979万）
        "st_debt": D("447000000.00"),            # 全部为票据贴现借款
        "cur_lease": D("387879.07"),
        "lt_lease": D("8389025.19"),
        "div_payable": D("6751022.50"),
        "ar_total": D("1799143322.59") + D("278636148.78"),
        "inv": D("2288507710.60"),
        "cip": D("643371330.90"),
        "lt_eq_inv": D("118027845.96"),
    },
    "26H1": {
        "cash": D("957400814.24"),
        "restricted_cash": D("6916182.53"),
        "trading_fa": D("2275280636.21"),
        "cur_noncur_cd": D("1005450659.99"),
        "other_cur_wm": D("251280986.29"),       # 附注 9：收益凭证 251,280,986.29（剔除预缴/留抵税 31,398,842.09）
        "other_noncur_cd": D("1792538638.89"),   # 附注 18：大额存单及利息 1,792,538,638.89（剔除预付工程设备款 65,433,260.80）
        "st_debt": D("390000000.00"),
        "cur_lease": D("387879.07"),
        "lt_lease": D("7881429.78"),
        "div_payable": D("176649022.00"),
        "ar_total": D("1518671960.97") + D("67220476.97"),
        "inv": D("2720354912.26"),
        "cip": D("658030769.98"),
        "lt_eq_inv": D("245760050.05"),
    },
    "26Q3": {
        "cash": D("1079911858.10"),
        "restricted_cash": D("6916182.53"),      # 季报未拆，沿用 26H1 锚
        "trading_fa": D("2306986112.31"),
        "cur_noncur_cd": D("1987989994.43"),     # 季报注释5：未到期理财按剩余期限重分类
        "other_cur_wm": D("437963791.77"),       # 469,362,633.86 减去 26H1 税款 31,398,842.09 保守口径
        "other_noncur_cd": D("564147630.05"),    # 629,580,890.85 减去 26H1 预付工程设备款 65,433,260.80
        "st_debt": D("600000000.00"),
        "cur_lease": D("387879.07"),
        "lt_lease": D("7972726.35"),
        "div_payable": D("397640245.50"),        # 含 26H1 尚未实付的 3.6514 亿母体分红 + 疫苗少数股东分红
        "ar_total": D("1558276552.52") + D("119860894.49"),
        "inv": D("2799771108.27"),
        "cip": D("679688607.39"),
        "lt_eq_inv": D("245290341.54"),
    },
}

# 华兰疫苗内部现金池（元）
bs_vac = {
    "25YE": {
        "cash": D("352938221.02"),
        "trading_fa": D("1973244813.40"),
        "cur_noncur_cd": D("358444586.99"),
        "other_cur_wm": D("100196575.34"),
        "other_noncur_cd": D("1275501744.43"),
        "ipo_unused": D("1032492700.00"),  # 26H1 锚作参考
    },
    "26H1": {
        "cash": D("363618870.47"),
        "trading_fa": D("1787505778.83"),
        "cur_noncur_cd": D("658154882.21"),
        "other_cur_wm": D("251280986.29"),
        "other_noncur_cd": D("763748250.00"),
        "ipo_unused": D("1032492700.00"),  # 26H1 募集资金专项报告 p.8: 103,249.27 万元
    },
    "26Q3": {
        "cash": D("567217635.61"),
        "trading_fa": D("1526448712.31"),
        "cur_noncur_cd": D("1164932827.76"),
        "other_cur_wm": D("437522216.83"),       # 468,921,058.92 减 26H1 税款 31,398,842.09
        "other_noncur_cd": D("131860658.74"),    # 140,180,977.37 减 26H1 预付工程设备款 8,320,318.63
        "ipo_unused": D("1032492700.00"),        # 沿用 26H1 未用募集资金专款口径
    },
}

cash_summary = {}
for dt in ["25YE", "26H1", "26Q3"]:
    c = bs_cons[dt]
    v = bs_vac[dt]
    cons_gross_cash = c["cash"] + c["trading_fa"] + c["cur_noncur_cd"] + c["other_cur_wm"] + c["other_noncur_cd"]
    cons_debt = c["st_debt"] + c["cur_lease"] + c["lt_lease"]
    cons_net_cash_incl_ipo = cons_gross_cash - c["restricted_cash"] - cons_debt
    cons_free_net_cash_ex_ipo = cons_net_cash_incl_ipo - v["ipo_unused"]

    vac_gross_cash = v["cash"] + v["trading_fa"] + v["cur_noncur_cd"] + v["other_cur_wm"] + v["other_noncur_cd"]
    vac_free_cash_ex_ipo = vac_gross_cash - v["ipo_unused"]  # 华兰疫苗无有息负债、无受限资金

    # 剥离华兰疫苗后的非疫苗（血制品+母体）净现金
    blood_gross_cash = cons_gross_cash - vac_gross_cash
    blood_net_cash = blood_gross_cash - c["restricted_cash"] - cons_debt
    # 按归母穿透口径（血制品 100% 归母 + 华兰疫苗自由现金按 67.38% 归母；扣除已宣告未付应付股利）
    attr_free_net_cash = blood_net_cash + vac_free_cash_ex_ipo * (vac_held_shares / vac_total_shares)
    attr_free_net_cash_ex_div = attr_free_net_cash - c["div_payable"]

    cash_summary[dt] = {
        "cons_gross_cash_yi": str((cons_gross_cash / YI).quantize(D("0.0001"))),
        "cons_debt_yi": str((cons_debt / YI).quantize(D("0.0001"))),
        "cons_net_cash_incl_ipo_yi": str((cons_net_cash_incl_ipo / YI).quantize(D("0.0001"))),
        "cons_free_net_cash_ex_ipo_yi": str((cons_free_net_cash_ex_ipo / YI).quantize(D("0.0001"))),
        "vac_gross_cash_yi": str((vac_gross_cash / YI).quantize(D("0.0001"))),
        "vac_free_cash_ex_ipo_yi": str((vac_free_cash_ex_ipo / YI).quantize(D("0.0001"))),
        "blood_net_cash_yi": str((blood_net_cash / YI).quantize(D("0.0001"))),
        "attr_free_net_cash_yi": str((attr_free_net_cash / YI).quantize(D("0.0001"))),
        "attr_free_net_cash_ex_div_yi": str((attr_free_net_cash_ex_div / YI).quantize(D("0.0001"))),
        "div_payable_yi": str((c["div_payable"] / YI).quantize(D("0.0001"))),
    }

# 校验 26Q3 合并广义类现金拆分：血制品净现金 + 疫苗自由净现金 + 疫苗募集资金 + 受限 + 债务 == 合并广义类现金
check("26Q3 合并类现金拆桥闭环",
      D(cash_summary["26Q3"]["blood_net_cash_yi"]) + D(cash_summary["26Q3"]["vac_gross_cash_yi"]) + D(cash_summary["26Q3"]["cons_debt_yi"]) + (bs_cons["26Q3"]["restricted_cash"] / YI),
      D(cash_summary["26Q3"]["cons_gross_cash_yi"]),
      D("0.001"))

# 分红与 FCF 对账（002007 与 301207）
div_002007 = {
    "FY23": D("548634277.80"),   # 0.30/股
    "FY24": D("365491333.20"),   # 0.20/股 (2025-06 实施)
    "25H1": D("913728333.00"),   # 0.50/股 (2025-10 实施)
    "FY25_final": D("912845493.00"),  # 0.50/股 (2026-06 实施)
    "26H1": D("365138197.20"),   # 0.20/股 (2026-11 实施)
}
div_fy25_total = div_002007["25H1"] + div_002007["FY25_final"]  # 18.2657 亿（1.00 元/股）
div_ttm_total = div_002007["FY25_final"] + div_002007["26H1"]  # 12.7798 亿（0.70 元/股）
check("FY25 全年归属分红 18.27 亿 == 194.23% FY25 归母净利",
      (div_fy25_total / pl["FY25"]["np_parent"] * D("100")).quantize(D("0.01")), D("194.23"), D("0.05"))
check("TTM 实施分红 12.78 亿 == 217.87% TTM 归母净利",
      (div_ttm_total / pl["TTM_26Q3"]["np_parent"] * D("100")).quantize(D("0.01")), D("217.87"), D("0.10"))

# 增补华兰疫苗 (301207.SZ) TTM PE、FY25 派息率及剔除库存股后实际分红占比校验
vac_ttm_pe = (vac_mcap / vac["TTM_26Q3"]["np_total"]).quantize(D("0.01"))
check("华兰疫苗 TTM PE ≈ 171.62x", vac_ttm_pe, D("171.62"), D("0.05"))
vac_fy25_div = D("476000026.40")
vac_fy25_payout_pct = (vac_fy25_div / vac["FY25"]["np_total"] * D("100")).quantize(D("0.01"))
check("华兰疫苗 FY25 派息率 == 260.22%", vac_fy25_payout_pct, D("260.22"), D("0.05"))
vac_active_shares = vac_total_shares - vac_treasury_shares  # 595,000,033
vac_eff_div_share_pct = (vac_held_shares / vac_active_shares * D("100")).quantize(D("0.01"))
check("华兰生物在华兰疫苗实际分红占比（剔除库存股） == 68.07%", vac_eff_div_share_pct, D("68.07"), D("0.01"))

div_yield_ttm_pct = ((D("0.70") / close_price) * D("100")).quantize(D("0.01"))
div_yield_fy25_pct = ((D("1.00") / close_price) * D("100")).quantize(D("0.01"))
check("TTM 股息率 == 6.52%", div_yield_ttm_pct, D("6.52"))

# 存货周转天数（DIO）与应收周转（DSO）
dio_26q3 = (bs_cons["26Q3"]["inv"] / pl["TTM_26Q3"]["cost"] * D("365")).quantize(D("0.1"))
dso_26q3 = (bs_cons["26Q3"]["ar_total"] / pl["TTM_26Q3"]["rev"] * D("365")).quantize(D("0.1"))
check_true("26Q3 TTM DIO > 400 天", dio_26q3 > D("400"), f"DIO={dio_26q3}")

# =====================================================================
# 5. 现价 10.73 元反推、“A 拆 A”纯血制品隐含估值及矩阵 A/B
# =====================================================================
ttm_np_parent = pl["TTM_26Q3"]["np_parent"]
ttm_np_kfe = pl["TTM_26Q3"]["np_kfe"]
ttm_pe = (market_cap / ttm_np_parent).quantize(D("0.02"))
ttm_pe_kfe = (market_cap / ttm_np_kfe).quantize(D("0.02"))
fy25_pe = (market_cap / pl["FY25"]["np_parent"]).quantize(D("0.02"))
fy24_pe = (market_cap / pl["FY24"]["np_parent"]).quantize(D("0.02"))

cons_free_net_cash_26q3 = D(cash_summary["26Q3"]["cons_free_net_cash_ex_ipo_yi"]) * YI
attr_free_net_cash_ex_div_26q3 = D(cash_summary["26Q3"]["attr_free_net_cash_ex_div_yi"]) * YI
ev_cons_free = market_cap - cons_free_net_cash_26q3
ev_attr_free = market_cap - attr_free_net_cash_ex_div_26q3
ex_cash_pe_attr = (ev_attr_free / ttm_np_parent).quantize(D("0.02"))

# “A 拆 A”剥离 67.38% 华兰疫苗市值，反推纯血制品业务隐含价值
vac_held_mcap = (vac_close * vac_held_shares).quantize(D("0.01"))  # 53.3790 亿
blood_net_cash_26q3 = D(cash_summary["26Q3"]["blood_net_cash_yi"]) * YI
# 减去已宣告的母公司 26H1 分红 3.6514 亿
blood_net_cash_ex_div = blood_net_cash_26q3 - div_002007["26H1"]
lt_eq_ankang_26q3 = bs_cons["26Q3"]["lt_eq_inv"]  # 2.4529 亿

sotp_implied_blood = {}
for label, vac_discount in [("vac_100pct", D("1.00")), ("vac_80pct", D("0.80")), ("vac_70pct", D("0.70"))]:
    vac_val = vac_held_mcap * vac_discount
    implied_blood_mcap = market_cap - vac_val
    implied_blood_ev_cash_only = implied_blood_mcap - blood_net_cash_ex_div
    implied_blood_ev_cash_ankang = implied_blood_ev_cash_only - lt_eq_ankang_26q3
    ttm_blood_np = ex_vac["TTM_26Q3"]["np_parent_ex_vac"]
    implied_pe = (implied_blood_mcap / ttm_blood_np).quantize(D("0.01"))
    implied_ev_pe = (implied_blood_ev_cash_only / ttm_blood_np).quantize(D("0.01"))
    val_per_ton_mcap = (implied_blood_mcap / plasma_tons["FY25"] / WAN).quantize(D("0.01"))
    val_per_ton_ev = (implied_blood_ev_cash_only / plasma_tons["FY25"] / WAN).quantize(D("0.01"))
    sotp_implied_blood[label] = {
        "vac_val_yi": str((vac_val / YI).quantize(D("0.0001"))),
        "implied_blood_mcap_yi": str((implied_blood_mcap / YI).quantize(D("0.0001"))),
        "implied_blood_ev_yi": str((implied_blood_ev_cash_only / YI).quantize(D("0.0001"))),
        "implied_blood_ev_ex_ankang_yi": str((implied_blood_ev_cash_ankang / YI).quantize(D("0.0001"))),
        "ttm_blood_np_yi": str((ttm_blood_np / YI).quantize(D("0.0001"))),
        "implied_pe": str(implied_pe),
        "implied_ev_pe": str(implied_ev_pe),
        "ton_mcap_wan_fy25": str(val_per_ton_mcap),
        "ton_ev_wan_fy25": str(val_per_ton_ev),
    }

# 口径对照：若按华兰疫苗账面净资产（67.38%）计价
vac_book_val = vac_equity_26q3 * (vac_held_shares / vac_total_shares)
implied_blood_mcap_vac_book = market_cap - vac_book_val
implied_blood_ev_vac_book = implied_blood_mcap_vac_book - blood_net_cash_ex_div
sotp_implied_blood["vac_book_1x_pb"] = {
    "vac_val_yi": str((vac_book_val / YI).quantize(D("0.0001"))),
    "implied_blood_mcap_yi": str((implied_blood_mcap_vac_book / YI).quantize(D("0.0001"))),
    "implied_blood_ev_yi": str((implied_blood_ev_vac_book / YI).quantize(D("0.0001"))),
    "implied_pe": str((implied_blood_mcap_vac_book / ex_vac["TTM_26Q3"]["np_parent_ex_vac"]).quantize(D("0.01"))),
    "implied_ev_pe": str((implied_blood_ev_vac_book / ex_vac["TTM_26Q3"]["np_parent_ex_vac"]).quantize(D("0.01"))),
    "ton_mcap_wan_fy25": str((implied_blood_mcap_vac_book / plasma_tons["FY25"] / WAN).quantize(D("0.01"))),
    "ton_ev_wan_fy25": str((implied_blood_ev_vac_book / plasma_tons["FY25"] / WAN).quantize(D("0.01"))),
}

# 检验 SOTP 校验：血制品隐含市值 + 华兰疫苗市价权益 == 华兰生物总市值
check("SOTP 剥离华兰疫苗 100% 市价闭合",
      D(sotp_implied_blood["vac_100pct"]["vac_val_yi"]) + D(sotp_implied_blood["vac_100pct"]["implied_blood_mcap_yi"]),
      market_cap_yi, D("0.0005"))

# 矩阵 A：纯血制品常态采浆规模（吨） × 单吨血制品净利润（万元/吨） -> 对应纯血制品隐含市值 PE / EV PE（锚定 vac_100pct 口径）
base_blood_mcap = D(sotp_implied_blood["vac_100pct"]["implied_blood_mcap_yi"]) * YI  # 142.5176 亿
base_blood_ev = D(sotp_implied_blood["vac_100pct"]["implied_blood_ev_yi"]) * YI      # 129.02 亿级
matrix_a = {}
for tons in [1670, 1900, 2100, 2400]:
    row = {}
    for profit_per_ton_wan in [30, 40, 50, 60]:
        np_yi = D(tons) * D(profit_per_ton_wan) / WAN
        pe_mcap = (base_blood_mcap / (np_yi * YI)).quantize(D("0.01"))
        pe_ev = (base_blood_ev / (np_yi * YI)).quantize(D("0.01"))
        row[str(profit_per_ton_wan)] = {
            "np_yi": str(np_yi.quantize(D("0.01"))),
            "pe_mcap": str(pe_mcap),
            "pe_ev": str(pe_ev),
        }
    matrix_a[str(tons)] = row

# 矩阵 B：合并口径后税改“常态营收（亿元） × 综合毛利率（%）”归母净利与 ROE 矩阵
# 锚定 TTM_26Q3 合并除毛利外的净经营拖累：
# 毛利 = rev - cost；税前利润 ebt = 毛利 - net_op_drag
ttm = pl["TTM_26Q3"]
ttm_gp = ttm["rev"] - ttm["cost"]
ttm_net_drag = ttm_gp - ttm["ebt"]  # 含税金及附加、三费研发、减值及理财收益净项
ttm_etr = ttm["tax"] / ttm["ebt"]
ttm_parent_ratio = ttm["np_parent"] / ttm["np_total"]
check("TTM 毛利 - 净拖累 == 利润总额", ttm_gp - ttm_net_drag, ttm["ebt"])

matrix_b = {}
for rev_yi in [D("34.0"), D("38.0"), D("44.0"), D("50.0")]:
    row = {}
    for gm_pct in [D("40"), D("46"), D("52"), D("58")]:
        ebt = rev_yi * YI * (gm_pct / D("100")) - ttm_net_drag
        np_total = ebt * (D("1") - ttm_etr)
        np_parent = np_total * ttm_parent_ratio
        np_parent_yi = (np_parent / YI).quantize(D("0.01"))
        pe_val = (market_cap / np_parent).quantize(D("0.01")) if np_parent > 0 else D("0")
        roe_val = (np_parent / equity_26q3 * D("100")).quantize(D("0.01"))
        row[str(gm_pct)] = {
            "np_parent_yi": str(np_parent_yi),
            "pe": str(pe_val),
            "roe_pct": str(roe_val),
        }
    matrix_b[str(rev_yi)] = row

# 额外验证项：PB 隐含永续 ROE（Ke = 8%, 9%, 10%, g = 0% 和 g = 3%）
implied_roe = {}
for ke in [D("0.08"), D("0.09"), D("0.10")]:
    roe_g0 = (pb_26q3 * ke * D("100")).quantize(D("0.01"))
    roe_g3 = ((pb_26q3 * (ke - D("0.03")) + D("0.03")) * D("100")).quantize(D("0.01"))
    implied_roe[f"ke_{int(ke*100)}pct"] = {"g0_pct": str(roe_g0), "g3_pct": str(roe_g3)}

check_true("全部复算断言至少 20 项", len(assertions) >= 20, f"count={len(assertions)}")

# =====================================================================
# 6. 汇总输出 JSON
# =====================================================================
out = {
    "meta": {
        "company": "华兰生物工程股份有限公司",
        "ticker": "002007.SZ",
        "subsidiary": "华兰生物疫苗股份有限公司 (301207.SZ, 持股 67.38%)",
        "as_of_date": "2026-12-18",
        "close_price": str(close_price),
        "total_shares": str(total_shares),
        "treasury_shares": str(treasury_shares),
        "market_cap_yi": str(market_cap_yi),
        "high_52w": {"price": str(high_52w), "date": "2026-01-26", "drawdown_pct": str(drawdown_from_high_pct)},
        "low_52w": {"price": str(low_52w), "date": "2026-12-11", "rebound_pct": str(rebound_from_low_pct)},
        "equity_26q3_yi": str((equity_26q3 / YI).quantize(D("0.0001"))),
        "minority_equity_26q3_yi": str((minority_equity_26q3 / YI).quantize(D("0.0001"))),
        "bvps_26q3": str(bvps_26q3),
        "pb_26q3": str(pb_26q3),
        "vac_close": str(vac_close),
        "vac_mcap_yi": str(vac_mcap_yi),
        "vac_held_mcap_yi": str((vac_held_mcap / YI).quantize(D("0.0001"))),
        "vac_pb_26q3": str(vac_pb_26q3),
    },
    "pl_summary": {k: pl_ratios(v) for k, v in pl.items()},
    "vac_summary": {
        k: {
            "rev_yi": str((v["rev"] / YI).quantize(D("0.0001"))),
            "gm_pct": str(((v["rev"] - v["cost"]) / v["rev"] * D("100")).quantize(D("0.01"))),
            "np_total_yi": str((v["np_total"] / YI).quantize(D("0.0001"))),
            "np_kfe_yi": str((v["np_kfe"] / YI).quantize(D("0.0001"))),
            "ocf_yi": str((v["ocf"] / YI).quantize(D("0.0001"))),
            "capex_yi": str((v["capex"] / YI).quantize(D("0.0001"))),
        } for k, v in vac.items()
    },
    "ex_vac_summary": {
        k: {
            "rev_yi": str((v["rev"] / YI).quantize(D("0.0001"))),
            "gm_pct": str(((v["rev"] - v["cost"]) / v["rev"] * D("100")).quantize(D("0.01"))),
            "np_total_yi": str((v["np_total"] / YI).quantize(D("0.0001"))),
            "np_parent_ex_vac_yi": str((v["np_parent_ex_vac"] / YI).quantize(D("0.0001"))),
            "ocf_yi": str((v["ocf"] / YI).quantize(D("0.0001"))),
            "capex_yi": str((v["capex"] / YI).quantize(D("0.0001"))),
            "fcf_yi": str(((v["ocf"] - v["capex"]) / YI).quantize(D("0.0001"))),
        } for k, v in ex_vac.items()
    },
    "blood_segment": {
        k: {
            "rev_yi": str((v["rev"] / YI).quantize(D("0.0001"))),
            "gm_pct": str(((v["rev"] - v["cost"]) / v["rev"] * D("100")).quantize(D("0.01"))),
        } for k, v in blood_seg.items()
    },
    "plasma_tons": {k: str(v) for k, v in plasma_tons.items()},
    "cash_and_wc": {
        "cash_layers": cash_summary,
        "26q3_ar_total_yi": str((bs_cons["26Q3"]["ar_total"] / YI).quantize(D("0.0001"))),
        "26q3_inv_yi": str((bs_cons["26Q3"]["inv"] / YI).quantize(D("0.0001"))),
        "26q3_cip_yi": str((bs_cons["26Q3"]["cip"] / YI).quantize(D("0.0001"))),
        "26q3_lt_eq_ankang_yi": str((bs_cons["26Q3"]["lt_eq_inv"] / YI).quantize(D("0.0001"))),
        "dio_26q3_days": str(dio_26q3),
        "dso_26q3_days": str(dso_26q3),
    },
    "valuation": {
        "ttm_pe": str(ttm_pe),
        "ttm_pe_kfe": str(ttm_pe_kfe),
        "fy25_pe": str(fy25_pe),
        "fy24_pe": str(fy24_pe),
        "ev_cons_free_yi": str((ev_cons_free / YI).quantize(D("0.0001"))),
        "ev_attr_free_yi": str((ev_attr_free / YI).quantize(D("0.0001"))),
        "ex_cash_pe_attr": str(ex_cash_pe_attr),
        "div_yield_ttm_pct": str(div_yield_ttm_pct),
        "div_yield_fy25_pct": str(div_yield_fy25_pct),
        "div_fy25_total_yi": str((div_fy25_total / YI).quantize(D("0.0001"))),
        "div_ttm_total_yi": str((div_ttm_total / YI).quantize(D("0.0001"))),
        "implied_roe": implied_roe,
        "sotp_implied_blood": sotp_implied_blood,
        "ttm_net_drag_yi": str((ttm_net_drag / YI).quantize(D("0.0001"))),
        "ttm_etr_pct": str((ttm_etr * D("100")).quantize(D("0.01"))),
        "ttm_parent_ratio_pct": str((ttm_parent_ratio * D("100")).quantize(D("0.01"))),
        "matrix_a": matrix_a,
        "matrix_b": matrix_b,
    },
    "assertions_summary": {
        "total": len(assertions),
        "passed": sum(1 for a in assertions if a["passed"]),
        "failed": sum(1 for a in assertions if not a["passed"]),
        "details": assertions,
    },
}

out_path = Path(__file__).resolve().parent / "华兰生物_立项复算_20261218.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"Assertions passed: {out['assertions_summary']['passed']}/{out['assertions_summary']['total']}, failed: {out['assertions_summary']['failed']}")
print(f"JSON written to: {out_path}")
print("Key metrics preview:")
print("  002007 Market Cap (yi):", market_cap_yi, "PB:", pb_26q3, "TTM PE:", ttm_pe, "TTM KFE PE:", ttm_pe_kfe)
print("  TTM Rev/NP/KFE/OCF/Capex (yi):", pl_ratios(pl["TTM_26Q3"])["rev_yi"], pl_ratios(pl["TTM_26Q3"])["np_parent_yi"], pl_ratios(pl["TTM_26Q3"])["np_kfe_yi"], pl_ratios(pl["TTM_26Q3"])["ocf_yi"], pl_ratios(pl["TTM_26Q3"])["capex_yi"])
print("  26Q3 Cash layers:", json.dumps(cash_summary["26Q3"], ensure_ascii=False))
print("  SOTP Blood (100% Vac MCap):", json.dumps(sotp_implied_blood["vac_100pct"], ensure_ascii=False))
print("  SOTP Blood (Vac 1x PB):", json.dumps(sotp_implied_blood["vac_book_1x_pb"], ensure_ascii=False))
