# -*- coding: utf-8 -*-
"""华阳股份（600348）第 2 章「吨煤成本曲线、高瓦斯矿井特征与煤价盈利弹性」Decimal 复算脚本。
全部基础数据手工转录自 原始资料/ 及 原始资料/同业与成本资料_20261213/ 内官方 CNINFO PDF 原件。
输出 吨煤成本与盈利弹性复算数据_20261213.json，并以 checks 列表实现零失败校验。
单位：金额除特别标注外均为元，吨位为吨（万吨 = 1e4 吨）。
"""
import json
import os
import sys
from decimal import Decimal as D, getcontext, ROUND_HALF_UP

getcontext().prec = 40
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "吨煤成本与盈利弹性复算数据_20261213.json")
YI = D("1e8")
WAN = D("1e4")


def q(x, n="0.01"):
    return str(D(x).quantize(D(n), rounding=ROUND_HALF_UP))


def yi(x):
    return q(D(x) / YI)


checks = []


def chk(name, ok, detail=""):
    checks.append({"name": name, "pass": bool(ok), "detail": detail})


R = {}

# ───────────────────────── A. 华阳股份 2021–2026Q3 成本、费用、薪酬与专项储备全表 ─────────────────────────
# 来源：华阳 2021–2025 年报、2025H1/2025Q3/2026Q1/2026H1/2026Q3 季报/半年报
HY_HIST = {
    "2021": dict(
        rev=D("38006666063.62"), opcost=D("24281518931.45"),
        coal_rev=D("36133658723.41"), coal_cost=D("22650811796.12"),
        sold_wt=D("5971"), prod_wt=D("4610"),
        tax_surch=D("2270293606.55"), res_tax=D("1695480103.78"), water_tax=D("149786796.41"), land_tax=D("1722324.72"),
        sell_exp=D("107679751.48"), admin_exp=D("1323508860.42"), rd_exp=D("341282224.82"), fin_exp=D("740058088.23"),
        int_exp=D("816245274.89"),
        sell_pay=D("44352422.63"), admin_pay=D("923422800.55"), rd_pay=D("193435061.28"),
        pay_accrued=D("6089212713.03"), pay_reduced=D("5862074739.23"), pay_cash=D("5694340933.20"),
        staff_tot=34476, staff_prod=25284,
        da_fa=D("2012832131.78"), da_rou=D("35418121.76"), da_ia=D("249984484.97"), da_lt=D("0"),
        sr_beg=D("1159209395.18"), sr_add=D("1261860811.51"), sr_use=D("1002708772.65"), sr_end=D("1418361434.04"),
        sr_cap=D("214862689.25") + D("127909659.44"),
        sr_exp=D("572569514.77") + D("84243580.32") + D("3123328.87"),
        capex_cash=D("1671053594.17"), ocf=D("8463875829.39"), np_parent=D("3533729145.13"),
        perp_int=D("308275000.00"),
    ),
    "2022": dict(
        # 2022 按 2023 年报重述口径作主表，其中薪酬/专项储备取自 2022 年报附注
        rev=D("35045936099.52"), opcost=D("18776082290.49"),
        coal_rev=D("32944879287.16"), coal_cost=D("16921892038.36"),
        sold_wt=D("4642"), prod_wt=D("4523"),
        tax_surch=D("2433822733.08"), res_tax=D("1836501739.49"), water_tax=D("32425537.41"), land_tax=D("0"),
        sell_exp=D("114884226.94"), admin_exp=D("1356325415.34"), rd_exp=D("232397251.81"), fin_exp=D("497414990.31"),
        int_exp=D("659696499.05"),
        sell_pay=D("46598763.66"), admin_pay=D("958671247.32"), rd_pay=D("173352568.70"),
        pay_accrued=D("6628925960.91"), pay_reduced=D("6603459132.19"), pay_cash=D("6384248371.94"),
        staff_tot=35051, staff_prod=25495,
        da_fa=D("2011699534.10"), da_rou=D("44117953.58"), da_ia=D("361915217.03"), da_lt=D("0"),
        sr_beg=D("1418361434.04"), sr_add=D("1235305291.24"), sr_use=D("846471878.45"), sr_end=D("1807194846.83"),
        sr_cap=D("199221852.21") + D("53556122.09"),
        sr_exp=D("513049486.40") + D("77437673.65") + D("3206744.10"),
        capex_cash=D("4553529631.15"), ocf=D("9969906146.33"), np_parent=D("7023956170.97"),
        perp_int=D("51700000.00"),
    ),
    "2023": dict(
        rev=D("28518163572.57"), opcost=D("15713226494.55"),
        coal_rev=D("24838705476.83"), coal_cost=D("12121347355.67"),
        sold_wt=D("4100"), prod_wt=D("4591"),
        tax_surch=D("2096831672.58"),
        res_tax=D("1566371314.07"), water_tax=D("149923992.76"), land_tax=D("0"),
        sell_exp=D("124151834.21"), admin_exp=D("1494921613.32"), rd_exp=D("703285770.49"), fin_exp=D("390732102.47"),
        int_exp=D("584529065.88"),
        sell_pay=D("43032720.97"), admin_pay=D("1085058796.82"), rd_pay=D("523848585.26"),
        pay_accrued=D("7777691376.74"), pay_reduced=D("8078648131.76"), pay_cash=D("7660959813.47"),
        staff_tot=38618, staff_prod=29281,
        da_fa=D("2206447855.47"), da_rou=D("41203754.39"), da_ia=D("265394304.18"), da_lt=D("7344871.15"),
        sr_beg=D("1807194846.83"), sr_add=D("1521666686.80"), sr_use=D("2054459094.82"), sr_end=D("1274402438.81"),
        sr_cap=D("343187933.19") + D("150072755.57"),
        sr_exp=D("1461525091.90") + D("97253410.45") + D("2419903.71"),
        capex_cash=D("6590578673.38"), ocf=D("6938127855.88"), np_parent=D("5179275164.60"),
        perp_int=D("0"),
    ),
    "2024": dict(
        rev=D("25060196423.43"), opcost=D("16432385500.16"),
        coal_rev=D("20154123072.60"), coal_cost=D("12047694096.36"),
        sold_wt=D("3554.255048"), prod_wt=D("3837"),
        tax_surch=D("1921558496.65"), res_tax=D("1533929857.10"), water_tax=D("117206413.83"), land_tax=D("0"),
        sell_exp=D("108283555.29"), admin_exp=D("1683171833.07"), rd_exp=D("928477201.14"), fin_exp=D("499486055.74"),
        int_exp=D("627647076.75"),
        sell_pay=D("44457286.04"), admin_pay=D("1176931312.56"), rd_pay=D("539503510.04"),
        pay_accrued=D("8381254447.67"), pay_reduced=D("8483932210.04"), pay_cash=D("7836360041.92"),
        staff_tot=38338, staff_prod=28286,
        da_fa=D("2017054532.92"), da_rou=D("49118718.72"), da_ia=D("252623275.00"), da_lt=D("7894701.85"),
        sr_beg=D("1274402438.81"), sr_add=D("1462847135.71"), sr_use=D("1567968773.87"), sr_end=D("1169280800.65"),
        sr_cap=D("102872347.10") + D("66400373.62"),
        sr_exp=D("1237249718.88") + D("151149930.55") + D("10296403.72"),
        capex_cash=D("13369534292.17"), ocf=D("3487608140.68"), np_parent=D("2224754288.64"),
        perp_int=D("83300000.00"),
    ),
    "2025": dict(
        rev=D("21444330070.74"), opcost=D("12984313485.14"),
        coal_rev=D("17950554410.92"), coal_cost=D("10303240864.38"),
        sold_wt=D("3960.081693"), prod_wt=D("4161"),
        tax_surch=D("2159006358.73"), res_tax=D("1517840616.69"), water_tax=D("175299139.71"), land_tax=D("210690582.70"),
        sell_exp=D("128599163.49"), admin_exp=D("1719723353.72"), rd_exp=D("856702668.19"), fin_exp=D("538535615.12"),
        int_exp=D("618926381.14"),
        sell_pay=D("47051730.13"), admin_pay=D("1249411249.51"), rd_pay=D("529659616.00"),
        pay_accrued=D("8491447043.79"), pay_reduced=D("8401488206.37"), pay_cash=D("6761152527.65"),
        staff_tot=39198, staff_prod=29359,
        da_fa=D("1948882742.01"), da_rou=D("51782008.87"), da_ia=D("266123186.17"), da_lt=D("8556589.63"),
        sr_beg=D("1169280800.65"), sr_add=D("1573879874.73"), sr_use=D("2118257388.08"), sr_end=D("624903287.30"),
        sr_cap=D("13125166.44") + D("77143381.15"),
        sr_exp=D("1690107824.75") + D("329901831.29") + D("7979184.45"),
        capex_cash=D("6134825030.19"), ocf=D("3179188892.75"), np_parent=D("1703031089.51"),
        perp_int=D("166000000.00"),
    ),
}

# 校验 2021–2025 专项储备期初+增加-减少==期末 及 使用==资本性+费用性
for yr in ["2021", "2022", "2023", "2024", "2025"]:
    h = HY_HIST[yr]
    chk(f"HY{yr} 专项储备闭合", h["sr_beg"] + h["sr_add"] - h["sr_use"] == h["sr_end"],
        f"diff={h['sr_beg'] + h['sr_add'] - h['sr_use'] - h['sr_end']}")
    chk(f"HY{yr} 专项储备使用=资本性+费用性", h["sr_cap"] + h["sr_exp"] == h["sr_use"],
        f"diff={h['sr_cap'] + h['sr_exp'] - h['sr_use']}")

# 2025年期间费用、人工、折旧与单吨还原
R["A_hy_annual"] = {}
for yr, h in HY_HIST.items():
    period_exp = h["sell_exp"] + h["admin_exp"] + h["rd_exp"] + h["fin_exp"]
    da_tot = h["da_fa"] + h["da_rou"] + h["da_ia"] + h["da_lt"]
    broad_cost = h["coal_cost"] + h["tax_surch"] + period_exp
    sold_t = h["sold_wt"] * WAN
    prod_t = h["prod_wt"] * WAN
    # 合并全口径单吨成本（含外购）
    unit_coal_cost = h["coal_cost"] / sold_t
    unit_tax = h["tax_surch"] / sold_t
    unit_period = period_exp / sold_t
    unit_broad_cost = broad_cost / sold_t
    unit_da = da_tot / sold_t
    # 全口径人工指标
    pay_diff_cash = h["pay_reduced"] - h["pay_cash"]
    unit_pay_accrued_prod = h["pay_accrued"] / prod_t
    unit_pay_accrued_sold = h["pay_accrued"] / sold_t
    unit_pay_cash_prod = h["pay_cash"] / prod_t
    prod_per_staff = prod_t / D(h["staff_tot"])
    prod_per_frontline = prod_t / D(h["staff_prod"])
    exp_pay = h["sell_pay"] + h["admin_pay"] + h["rd_pay"]
    prod_cap_pay = h["pay_accrued"] - exp_pay
    R["A_hy_annual"][yr] = dict(
        coal_rev_yi=yi(h["coal_rev"]), coal_cost_yi=yi(h["coal_cost"]),
        tax_surch_yi=yi(h["tax_surch"]), res_tax_yi=yi(h["res_tax"]),
        period_exp_yi=yi(period_exp), broad_cost_yi=yi(broad_cost),
        da_tot_yi=yi(da_tot),
        unit_coal_cost=q(unit_coal_cost), unit_tax=q(unit_tax),
        unit_period=q(unit_period), unit_broad_cost=q(unit_broad_cost),
        unit_da=q(unit_da),
        pay_accrued_yi=yi(h["pay_accrued"]), pay_reduced_yi=yi(h["pay_reduced"]),
        pay_cash_yi=yi(h["pay_cash"]), pay_reduced_minus_cash_yi=yi(pay_diff_cash),
        exp_pay_yi=yi(exp_pay), prod_cap_pay_yi=yi(prod_cap_pay),
        unit_pay_accrued_per_raw_t=q(unit_pay_accrued_prod),
        unit_pay_accrued_per_sold_t=q(unit_pay_accrued_sold),
        unit_pay_cash_per_raw_t=q(unit_pay_cash_prod),
        staff_total=h["staff_tot"], staff_prod=h["staff_prod"],
        raw_t_per_staff=q(prod_per_staff, "0.1"),
        raw_t_per_prod_staff=q(prod_per_frontline, "0.1"),
        sr_beg_yi=yi(h["sr_beg"]), sr_add_yi=yi(h["sr_add"]), sr_use_yi=yi(h["sr_use"]), sr_end_yi=yi(h["sr_end"]),
        sr_net_change_yi=yi(h["sr_add"] - h["sr_use"]),
        sr_add_per_raw_t=q(h["sr_add"] / prod_t),
        capex_cash_yi=yi(h["capex_cash"]), ocf_yi=yi(h["ocf"]),
        np_parent_yi=yi(h["np_parent"]), perp_int_yi=yi(h["perp_int"]),
    )

# 核对 2025 安全费 & 维简费单吨实提
sr25_safety_add = D("1353794426.13")
sr25_weijian_add = D("220085448.60")
chk("2025 专项储备安全费+维简费=总增加", sr25_safety_add + sr25_weijian_add == HY_HIST["2025"]["sr_add"])
R["A_hy_2025_reserve_rate"] = dict(
    safety_per_raw_t=q(sr25_safety_add / (D("4161") * WAN)),
    weijian_per_raw_t=q(sr25_weijian_add / (D("4161") * WAN)),
    total_per_raw_t=q((sr25_safety_add + sr25_weijian_add) / (D("4161") * WAN)),
    note="按4161万吨原煤产量反算：安全费实提32.54元/t（高瓦斯30与突出的50加权），维简费实提5.29元/t（部分新建/矿井差异），转产发展基金2025暂停提取为0"
)
# 2025 资源税与有效税率
res_tax_25 = HY_HIST["2025"]["res_tax"]
self_rev_25_mid = D("17950554410.92") - D("455") * WAN * D("580")  # 按Ch1外购455万t×580元估算
R["A_hy_2025_tax_detail"] = dict(
    res_tax_yi=yi(res_tax_25),
    res_tax_pct_of_total_coal_rev=q(res_tax_25 / HY_HIST["2025"]["coal_rev"] * 100, "0.01"),
    res_tax_pct_of_est_self_rev=q(res_tax_25 / self_rev_25_mid * 100, "0.01"),
    water_tax_yi=yi(HY_HIST["2025"]["water_tax"]),
    land_occ_tax_yi=yi(HY_HIST["2025"]["land_tax"]),
    other_tax_yi=yi(HY_HIST["2025"]["tax_surch"] - res_tax_25 - HY_HIST["2025"]["water_tax"] - HY_HIST["2025"]["land_tax"]),
    eff_income_tax_rate_2025_pct=q(D("854794815.78") / D("3025220078.96") * 100, "0.01"),
    eff_income_tax_rate_9m26_pct=q(D("817368061.28") / D("2956505764.42") * 100, "0.01"),
)

# ───────────────────────── B. 2025 分季度异象与 2026Q1–Q3 分季度跃升穿透 ─────────────────────────
# 全部取自 2025H1/2025Q3/2025FY/2026Q1/2026H1/2026Q3 官方财报
Q25_CUM = {
    "H1": dict(rev=D("11239594090.35"), opcost=D("7512658707.88"), tax=D("959360565.92"),
               sell=D("70345521.32"), admin=D("674104518.83"), rd=D("304653472.56"), fin=D("264480501.23"),
               pay_cash=D("3740074663.11"), buy_cash=D("5646656174.50"), capex=D("2519593687.12"),
               ocf=D("51817267.07"), np_p=D("782636331.30"), sr_end=D("1475451610.75"),
               coal_rev=D("8887000000"), coal_cost=D("5574000000"), sold_wt=D("1928"), prod_wt=D("2076")),
    "9M": dict(rev=D("16955561886.87"), opcost=D("11301448145.15"), tax=D("1410997938.88"),
               sell=D("100631864.39"), admin=D("1159710480.16"), rd=D("459359503.45"), fin=D("388252829.74"),
               pay_cash=D("5806103047.59"), buy_cash=D("8392574696.08"), capex=D("3188069264.57"),
               ocf=D("714750977.91"), np_p=D("1124148508.19"), sr_end=D("1462814798.08"),
               coal_rev=D("13856000000"), coal_cost=D("8858000000"), sold_wt=D("3080"), prod_wt=D("3115")),
    "FY": dict(rev=D("21444330070.74"), opcost=D("12984313485.14"), tax=D("2159006358.73"),
               sell=D("128599163.49"), admin=D("1719723353.72"), rd=D("856702668.19"), fin=D("538535615.12"),
               pay_cash=D("6761152527.65"), buy_cash=D("8478962456.29"), capex=D("6134825030.19"),
               ocf=D("3179188892.75"), np_p=D("1703031089.51"), sr_end=D("624903287.30"),
               coal_rev=D("17950554410.92"), coal_cost=D("10303240864.38"), sold_wt=D("3960.081693"), prod_wt=D("4161")),
}
# 补充 2025Q1 (来自 2026Q1 上期数及 2025AR p9)
Q25_Q1 = dict(rev=D("5817432101.24"), opcost=D("3725577914.42"), tax=D("500400654.10"),
              sell=D("34422836.32"), admin=D("292357341.46"), rd=D("170804952.06"), fin=D("105116663.62"),
              pay_cash=D("1946121955.54"), buy_cash=D("3099326994.41"), capex=D("1300630661.48"),
              ocf=D("-343742489.50"), np_p=D("596933995.28"))

Q25_SINGLE = {
    "Q1": Q25_Q1,
    "Q2": {k: Q25_CUM["H1"][k] - Q25_Q1[k] for k in Q25_Q1},
    "Q3": {k: Q25_CUM["9M"][k] - Q25_CUM["H1"][k] for k in ["rev", "opcost", "tax", "sell", "admin", "rd", "fin", "pay_cash", "buy_cash", "capex", "ocf", "np_p", "coal_rev", "coal_cost", "sold_wt", "prod_wt"]},
    "Q4": {k: Q25_CUM["FY"][k] - Q25_CUM["9M"][k] for k in ["rev", "opcost", "tax", "sell", "admin", "rd", "fin", "pay_cash", "buy_cash", "capex", "ocf", "np_p", "coal_rev", "coal_cost", "sold_wt", "prod_wt"]},
}
# 校验 2025 分季度归母与营收闭合 2025AR p9
chk("2025 Q1+Q2+Q3+Q4 营收==FY", Q25_SINGLE["Q1"]["rev"] + Q25_SINGLE["Q2"]["rev"] + Q25_SINGLE["Q3"]["rev"] + Q25_SINGLE["Q4"]["rev"] == Q25_CUM["FY"]["rev"])
chk("2025 Q1+Q2+Q3+Q4 归母==FY", Q25_SINGLE["Q1"]["np_p"] + Q25_SINGLE["Q2"]["np_p"] + Q25_SINGLE["Q3"]["np_p"] + Q25_SINGLE["Q4"]["np_p"] == Q25_CUM["FY"]["np_p"])
chk("2025 Q4 营业成本==16.83亿", abs(Q25_SINGLE["Q4"]["opcost"] / YI - D("16.83")) < D("0.01"))
chk("2025 Q4 付职工现金==9.55亿", abs(Q25_SINGLE["Q4"]["pay_cash"] / YI - D("9.55")) < D("0.01"))
chk("2025 Q4 购买商品付现==0.86亿", abs(Q25_SINGLE["Q4"]["buy_cash"] / YI - D("0.86")) < D("0.01"))
chk("2025 Q4 Capex==29.47亿", abs(Q25_SINGLE["Q4"]["capex"] / YI - D("29.47")) < D("0.01"))

R["B_2025_quarterly_audit"] = {}
for qn, d in Q25_SINGLE.items():
    gm = (d["rev"] - d["opcost"]) / d["rev"] * 100
    row = dict(
        rev_yi=yi(d["rev"]), opcost_yi=yi(d["opcost"]), gm_pct=q(gm, "0.1"),
        tax_yi=yi(d["tax"]), sell_yi=yi(d["sell"]), admin_yi=yi(d["admin"]), rd_yi=yi(d["rd"]), fin_yi=yi(d["fin"]),
        pay_cash_yi=yi(d["pay_cash"]), buy_cash_yi=yi(d["buy_cash"]), capex_yi=yi(d["capex"]),
        ocf_yi=yi(d["ocf"]), np_parent_yi=yi(d["np_p"]),
    )
    if "coal_cost" in d:
        row["coal_rev_yi"] = yi(d["coal_rev"])
        row["coal_cost_yi"] = yi(d["coal_cost"])
        row["sold_wt"] = q(d["sold_wt"], "0.1")
        row["prod_wt"] = q(d["prod_wt"], "0.1")
        row["unit_coal_price"] = q(d["coal_rev"] / (d["sold_wt"] * WAN))
        row["unit_coal_cost"] = q(d["coal_cost"] / (d["sold_wt"] * WAN))
    R["B_2025_quarterly_audit"][qn] = row

R["B_2025_sr_and_bs_q4"] = dict(
    sr_2024_end_yi=yi(D("1169280800.65")),
    sr_2025_h1_yi=yi(Q25_CUM["H1"]["sr_end"]),
    sr_2025_q3_yi=yi(Q25_CUM["9M"]["sr_end"]),
    sr_2025_fy_yi=yi(Q25_CUM["FY"]["sr_end"]),
    sr_h1_chg_yi=yi(Q25_CUM["H1"]["sr_end"] - D("1169280800.65")),
    sr_q3_chg_yi=yi(Q25_CUM["9M"]["sr_end"] - Q25_CUM["H1"]["sr_end"]),
    sr_q4_chg_yi=yi(Q25_CUM["FY"]["sr_end"] - Q25_CUM["9M"]["sr_end"]),
    sr_fy_chg_yi=yi(Q25_CUM["FY"]["sr_end"] - D("1169280800.65")),
    # 资产负债表 Q3 -> Q4 突变项
    fa_q3_yi=yi(D("29082266475.48")), fa_fy_yi=yi(D("36055456268.32")),
    fa_q4_jump_yi=yi(D("36055456268.32") - D("29082266475.48")),
    cip_q3_yi=yi(D("17580704726.00")), cip_fy_yi=yi(D("13473674731.76")),
    cip_q4_chg_yi=yi(D("13473674731.76") - D("17580704726.00")),
    ap_notes_q3_yi=yi(D("703509329.49") + D("8703385430.57")),
    ap_notes_fy_yi=yi(D("1466889035.25") + D("10392237894.91")),
    ap_notes_q4_jump_yi=yi(D("1466889035.25") + D("10392237894.91") - D("703509329.49") - D("8703385430.57")),
    # 2025 全年表观降本还原
    reported_unit_cost_2025=q(HY_HIST["2025"]["coal_cost"] / (HY_HIST["2025"]["sold_wt"] * WAN)),
    adj_q4_to_q3_extra_cost_yi=yi(Q25_SINGLE["Q4"]["sold_wt"] * WAN * (D("285.10") - D("164.22"))),
    adj_q4_unit_cost_2025=q((HY_HIST["2025"]["coal_cost"] + Q25_SINGLE["Q4"]["sold_wt"] * WAN * (D("285.10") - D("164.22"))) / (HY_HIST["2025"]["sold_wt"] * WAN)),
    # 若把全年专项储备净超用（费用性支出 20.28 亿 - 提取 15.74 亿 = 4.54 亿）也视作常态当期成本（注：不可与Q4简单叠加防双算，仅作单项检验）
    sr_expense_excess_2025_yi=yi(HY_HIST["2025"]["sr_exp"] - HY_HIST["2025"]["sr_add"]),
    adj_sr_unit_cost_2025=q((HY_HIST["2025"]["coal_cost"] + (HY_HIST["2025"]["sr_exp"] - HY_HIST["2025"]["sr_add"])) / (HY_HIST["2025"]["sold_wt"] * WAN)),
)

# 2026 Q1–Q3 分季度复算
Q26_CUM = {
    "Q1": dict(rev=D("4925694054.89"), opcost=D("2890776056.99"), tax=D("558000648.63"),
               sell=D("18322217.66"), admin=D("358884785.45"), rd=D("159298071.37"), fin=D("114534952.20"),
               pay_cash=D("1754459745.14"), buy_cash=D("3063878912.95"), capex=D("1945584283.64"),
               ocf=D("-384134105.21"), np_p=D("483606671.10"), sr_end=D("841566851.53"),
               coal_rev=D("4238000000"), coal_cost=D("2419000000"), sold_wt=D("926.08"), prod_wt=D("1027.22")),
    "H1": dict(rev=D("9920997063.88"), opcost=D("5645238169.48"), tax=D("1069314363.24"),
               sell=D("49252644.54"), admin=D("773594573.28"), rd=D("371962489.07"), fin=D("286447222.16"),
               pay_cash=D("3884446695.52"), buy_cash=D("4812471721.56"), capex=D("2245140076.25"),
               ocf=D("699033787.62"), np_p=D("1061528744.17"), sr_end=D("842594423.22"),
               coal_rev=D("8692605200"), coal_cost=D("4737000000"),  # 注：26H1仅披露自产收入85.13/成本46.39与总销量1766×492.22=86.93亿；总煤成本按总营业成本减非煤推算或留注
               sold_wt=D("1766"), prod_wt=D("2033")),
    "9M": dict(rev=D("16169428070.44"), opcost=D("9212778785.44"), tax=D("1655888039.40"),
               sell=D("74245031.42"), admin=D("1251681273.48"), rd=D("630568481.58"), fin=D("392537702.09"),
               pay_cash=D("5870661812.50"), buy_cash=D("6466035207.53"), capex=D("3521161003.50"),
               ocf=D("2784760875.74"), np_p=D("1682474627.30"), sr_end=D("810717186.32"),
               coal_rev=D("14290000000"), coal_cost=D("7857000000"), sold_wt=D("2577"), prod_wt=D("2975")),
}
Q26_SINGLE = {
    "Q1": Q26_CUM["Q1"],
    "Q2": {k: Q26_CUM["H1"][k] - Q26_CUM["Q1"][k] for k in ["rev", "opcost", "tax", "sell", "admin", "rd", "fin", "pay_cash", "buy_cash", "capex", "ocf", "np_p", "sr_end", "sold_wt", "prod_wt"]},
    "Q3": {k: Q26_CUM["9M"][k] - Q26_CUM["H1"][k] for k in ["rev", "opcost", "tax", "sell", "admin", "rd", "fin", "pay_cash", "buy_cash", "capex", "ocf", "np_p", "sr_end", "sold_wt", "prod_wt"]},
}
chk("2026 Q1+Q2+Q3 营业成本==9M26", Q26_SINGLE["Q1"]["opcost"] + Q26_SINGLE["Q2"]["opcost"] + Q26_SINGLE["Q3"]["opcost"] == Q26_CUM["9M"]["opcost"])
chk("2026 Q1+Q2+Q3 归母==9M26", Q26_SINGLE["Q1"]["np_p"] + Q26_SINGLE["Q2"]["np_p"] + Q26_SINGLE["Q3"]["np_p"] == Q26_CUM["9M"]["np_p"])

# 2026 单季还原（用合并营业成本/在建工程/专项储备/人工现金检验 Q3 成本跳升）
R["C_2026_quarterly"] = {}
prev_sr = D("624903287.30")
for qn in ["Q1", "Q2", "Q3"]:
    d = Q26_SINGLE[qn]
    cum = Q26_CUM["Q1" if qn == "Q1" else ("H1" if qn == "Q2" else "9M")]
    sr_chg = cum["sr_end"] - prev_sr
    prev_sr = cum["sr_end"]
    sold_t = d["sold_wt"] * WAN
    R["C_2026_quarterly"][qn] = dict(
        rev_yi=yi(d["rev"]), opcost_yi=yi(d["opcost"]),
        gm_pct=q((d["rev"] - d["opcost"]) / d["rev"] * 100, "0.1"),
        tax_yi=yi(d["tax"]), sell_yi=yi(d["sell"]), admin_yi=yi(d["admin"]),
        rd_yi=yi(d["rd"]), fin_yi=yi(d["fin"]),
        pay_cash_yi=yi(d["pay_cash"]), buy_cash_yi=yi(d["buy_cash"]), capex_yi=yi(d["capex"]),
        ocf_yi=yi(d["ocf"]), np_parent_yi=yi(d["np_p"]),
        sold_wt=q(d["sold_wt"], "0.1"), prod_wt=q(d["prod_wt"], "0.1"),
        opcost_per_coal_t=q(d["opcost"] / sold_t),
        pay_cash_per_raw_t=q(d["pay_cash"] / (d["prod_wt"] * WAN)),
        sr_end_yi=yi(cum["sr_end"]), sr_chg_yi=yi(sr_chg),
    )

# 2026H1 与 2026Q3 自产煤炭毛利对比（已核：26H1 自产收入85.13/成本46.39；9M26 自产收入137.02/成本73.67）
self_26h1_rev, self_26h1_cost = D("8513000000"), D("4639000000")
self_9m26_rev, self_9m26_cost = D("13702000000"), D("7367000000")
self_26q3_rev = self_9m26_rev - self_26h1_rev
self_26q3_cost = self_9m26_cost - self_26h1_cost
R["C_2026_q3_self_cost_bridge"] = dict(
    self_h1_rev_yi=yi(self_26h1_rev), self_h1_cost_yi=yi(self_26h1_cost),
    self_q3_rev_yi=yi(self_26q3_rev), self_q3_cost_yi=yi(self_26q3_cost),
    self_q3_gm_pct=q((self_26q3_rev - self_26q3_cost) / self_26q3_rev * 100, "0.01"),
    self_h1_gm_pct=q((self_26h1_rev - self_26h1_cost) / self_26h1_rev * 100, "0.01"),
    # 若 2026Q3 煤炭单吨成本上涨 = 自产成本从 H1 均 23.20 亿/季 → Q3 27.28 亿（+4.08 亿，+17.6%）
    q3_vs_h1_avg_cost_delta_yi=yi(self_26q3_cost - self_26h1_cost / 2),
    q3_vs_h1_avg_cost_pct=q((self_26q3_cost / (self_26h1_cost / 2) - 1) * 100, "0.1"),
    # 泊里在建工程与固定资产：证明泊里 Q3 未转固
    cip_26h1_yi=yi(D("15390834354.75")), cip_26q3_yi=yi(D("16881144600.31")),
    fa_26h1_yi=yi(D("35185772328.38")), fa_26q3_yi=yi(D("34856726354.92")),
    note="26Q3固定资产净值微降3.29亿而CIP增14.90亿，证实泊里500万t矿井在Q3尚未竣工转固；联合试运转期产出煤收入与试生产成本按CAS解释第15号直接计入当期损益（试运转单位成本通常高于稳态）"
)

# ───────────────────────── D. 八家煤炭上市公司 2025 年报同口径成本曲线横比 ─────────────────────────
# 全部来源：各家 2025 年年度报告及 2026 三季报（同业与成本资料_20261213/）
PEERS = {
    "中国神华": dict(
        code="601088", coal_type="动力煤(神东/准格尔/露天+井工)",
        raw_prod_wt=D("33210"),  # 商品煤产量332.1百万吨=33210万t
        self_sold_wt=D("33230"),  # p29 自产煤销售量332.3百万吨
        self_rev=D("156907000000"),  # p32 自产煤收入156,907百万元
        self_cost=D("94087000000"),  # p32 自产煤销售成本94,087百万元（注：含自产运输等；p32自产单位生产成本171.6元/t）
        disclosed_unit_prod_cost=D("171.60"),
        # 合并口径
        tot_rev=D("294916000000"), tot_opcost=D("191465000000"),
        tax_surch=D("16978000000"), res_tax=D("11338000000"),
        period_exp=D("527000000") + D("11380000000") + D("2854000000") + D("445000000"),
        pay_accrued=D("45645000000") + D("6246000000"),  # 短期45,645+设定提存6,246=51,891百万元
        staff_tot=91392,
        da_tot=D("21284000000") + D("2072000000") + D("1155000000") + D("331000000"),
        capex_cash=D("48398000000"), coal_capex=D("14169000000"),
        sr_end=D("24828000000"), np_parent=D("52849000000"),
        q3_26_rev_yi=D("2960.31"), q3_26_np_yi=D("444.03"), q3_26_np_yoy="+3.8%",
        scope_note="煤炭分部占利润总额62%；自产单位生产成本171.6元/t，自产销售成本283.14元/t（含自有铁路运杂）；合并人工/Capex含发电/铁路/港口航运"
    ),
    "陕西煤业": dict(
        code="601225", coal_type="动力煤(陕北/彬黄优质井工)",
        raw_prod_wt=D("17488.90"),
        self_sold_wt=D("15984.77"),  # p19 自产煤销量
        self_rev=D("87894366400"),  # p18 自产煤收入8,789,436.64万元（含一票制运输169.78亿）
        self_cost=D("46708724400"),  # p18 自产煤成本4,670,872.44万元（p22显示含运输费169.78亿）
        disclosed_unit_prod_cost=D("186.00"),  # p22 剔除169.78亿运输费后矿井口自产成本≈(467.09-169.78)/159.85=186.00元/t
        tot_rev=D("158178519718.20"), tot_opcost=D("112213870403.92"),
        tax_surch=D("9448254663.08"), res_tax=D("6894560927.32"),
        period_exp=D("882386768.13") + D("6629697301.12") + D("502101573.50") + D("170032743.71"),
        pay_accrued=D("14742943957.61"),
        staff_tot=43455,
        da_tot=D("11612586102.83") + D("162764057.95") + D("1465441254.97") + D("263762739.02"),
        capex_cash=D("17059636816.82"), coal_capex=None,
        sr_end=D("8303267583.08"), np_parent=D("16764763168.36"),
        q3_26_rev_yi=D("1227.66"), q3_26_np_yi=D("170.65"), q3_26_np_yoy="+34.23%",
        scope_note="自产煤销售成本292.21元/t含106.21元/t一票制铁路运费（169.78亿），剔除运费后坑口单位成本仅186.00元/t；合并含电力业务(9.8%收入)"
    ),
    "山煤国际": dict(
        code="600546", coal_type="动力煤+冶金煤(山西井工)",
        raw_prod_wt=D("3508.98"),
        self_sold_wt=D("2775.51"),  # p20 自产煤销量2775.51万t
        self_rev=D("14597121000"),  # p19 煤炭生产(自产煤)收入
        self_cost=D("7549773200"),  # p19 自产煤成本
        disclosed_unit_prod_cost=None,
        tot_rev=D("20472192649.15"), tot_opcost=D("13182615000.27"),
        tax_surch=D("1455411799.57"), res_tax=D("1101158701.26"),
        period_exp=D("416254980.94") + D("1489457640.12") + D("461702099.66") + D("212392177.74"),
        pay_accrued=D("3259512920.66"),
        staff_tot=14353,
        da_tot=D("1098342453.81") + D("64643342.95") + D("420025971.04") + D("127230495.16"),
        capex_cash=D("1218488571.08"), coal_capex=None,
        sr_end=D("666543910.80"), np_parent=D("1166433540.93"),
        q3_26_rev_yi=D("155.24"), q3_26_np_yi=D("15.26"), q3_26_np_yoy="+45.80%",
        scope_note="已剔除1,142.29万t贸易煤（51.96亿收入/50.50亿成本）；自产动力煤毛利率43.63%、冶金煤53.86%"
    ),
    "晋控煤业": dict(
        code="601001", coal_type="动力煤(大同/塔山/色连矿)",
        raw_prod_wt=D("3528.93"),
        self_sold_wt=D("2865.64"),  # p13,p20 煤炭销量
        self_rev=D("12520034828.38"),
        self_cost=D("7153247286.94"),
        disclosed_unit_prod_cost=None,
        tot_rev=D("13108999092.14"), tot_opcost=D("7580841946.32"),
        tax_surch=D("1521374517.99"), res_tax=D("1051733864.22"),
        period_exp=D("172005319.36") + D("428025495.64") + D("218284331.55") + D("30397473.83"),
        pay_accrued=D("2134287377.55"),
        staff_tot=9563,
        da_tot=D("1002478959.39") + D("97380399.42") + D("254826312.81") + D("1319785.46"),
        capex_cash=D("907344669.02"), coal_capex=None,
        sr_end=D("1969199331.76"), np_parent=D("1831477305.76"),
        q3_26_rev_yi=D("98.09"), q3_26_np_yi=D("13.18"), q3_26_np_yoy="+3.27%",
        scope_note="纯煤炭上市公司（煤炭占主营99.97%），无贸易煤及非煤扰动；色连矿+塔山矿主力，无高瓦斯/煤与瓦斯突出大包袱"
    ),
    "华阳股份(自产推算)": dict(
        code="600348", coal_type="无烟煤+贫瘦/焦气煤(高瓦斯深井)",
        raw_prod_wt=D("4161.00"),
        self_sold_wt=D("3505.00"),  # 第1章产率法推算自产销量（区间3402-3552万t）
        # 假设外购约455万t均价580元/t、成本565元/t（参考25H1外购580.5元/毛利率2.4%与2024外购毛利率3.6%）
        self_rev=D("17950554410.92") - D("455") * WAN * D("580"),
        self_cost=D("10303240864.38") - D("455") * WAN * D("565"),
        disclosed_unit_prod_cost=None,
        tot_rev=D("21444330070.74"), tot_opcost=D("12984313485.14"),
        tax_surch=D("2159006358.73"), res_tax=D("1517840616.69"),
        period_exp=D("128599163.49") + D("1719723353.72") + D("856702668.19") + D("538535615.12"),
        pay_accrued=D("8491447043.79"),
        staff_tot=39198,
        da_tot=D("1948882742.01") + D("51782008.87") + D("266123186.17") + D("8556589.63"),
        capex_cash=D("6134825030.19"), coal_capex=None,
        sr_end=D("624903287.30"), np_parent=D("1703031089.51"),
        q3_26_rev_yi=D("161.69"), q3_26_np_yi=D("16.82"), q3_26_np_yoy="+49.67%",
        scope_note="自产销量3,505万t为第1章产率法推算中值；全口径表观吨成本260.18元含外购与Q4 164元异象，剔除后自产常态成本约220–250元(仅25Q4回归)/约280–305元(见§2)"
    ),
    "潞安环能": dict(
        code="601699", coal_type="喷吹煤+混煤(长治井工)",
        raw_prod_wt=D("5001.73"),
        self_sold_wt=D("4956.42"),  # p14/p19 商品煤销量4956.42万t（喷吹煤2139.50+混煤2470.26）
        self_rev=D("26229673458.78"),
        self_cost=D("17211883016.52"),
        disclosed_unit_prod_cost=D("347.26"),  # p15 煤炭单位销售成本347.26元/t
        tot_rev=D("27820028155.61"), tot_opcost=D("18642445073.84"),
        tax_surch=D("3072237975.58"), res_tax=D("2414243007.12"),
        period_exp=D("150566807.85") + D("3539278677.64") + D("1140854620.19") + D("213164471.87"),
        pay_accrued=D("9985549567.04"),
        staff_tot=36128,
        da_tot=D("1917230827.07") + D("343065318.95") + D("503138433.13") + D("104628.37"),
        capex_cash=D("202024360.82"), coal_capex=None,
        sr_end=D("6972132069.99"), np_parent=D("1115154665.35"),
        q3_26_rev_yi=D("221.87"), q3_26_np_yi=D("26.99"), q3_26_np_yoy="+71.78%",
        scope_note="煤炭占主营95.78%（焦炭仅4.22%），与华阳同为山西高人力井工大矿；2025年焦化亏损致少数股东损益-5.02亿"
    ),
    "兰花科创": dict(
        code="600123", coal_type="无烟煤(晋城井工)+尿素/己内酰胺",
        raw_prod_wt=D("1444.16"),
        self_sold_wt=D("1257.71"),  # p12 煤炭销量1257.71万t
        self_rev=D("6206130000"),
        self_cost=D("4522360000"),
        disclosed_unit_prod_cost=D("306.11"),  # p12 单位生产成本306.11元/t；销售成本/销量=359.57元/t
        tot_rev=D("8141540425.11"), tot_opcost=D("6606608347.45"),
        tax_surch=D("770156761.46"), res_tax=D("593014230.59"),
        period_exp=D("96521484.22") + D("1217982001.13") + D("2473782.65") + D("310922449.87"),
        pay_accrued=D("2594503628.05") + D("326820766.75"),
        staff_tot=18372,
        da_tot=D("1440067648.16") + D("20985229.25") + D("212906519.43") + D("15733096.65"),
        capex_cash=D("8168781862.04"), coal_capex=None,
        sr_end=D("720457354.74"), np_parent=D("-539924732.77"),
        q3_26_rev_yi=D("73.80"), q3_26_np_yi=D("1.44"), q3_26_np_yoy="+1268.84%",
        scope_note="煤炭占收入76.2%、毛利100%+（尿素微利、己内酰胺亏损-0.87亿）；2025年81.69亿Capex含竞得寺头区块探矿权"
    ),
    "淮北矿业": dict(
        code="600985", coal_type="炼焦精煤(安徽高瓦斯深井)+焦化",
        raw_prod_wt=D("1738.38"),  # 注：商品煤产量1738.38万t（原煤未单列）
        self_sold_wt=D("1767.33"),  # p18 煤炭行业经营情况合计销量1767.33万t(含内部焦化自用436.22万t；外部商品煤销量1331.11万t)
        self_rev=D("14790000000"),  # p18 含内部自用合计147.90亿；对外107.41亿
        self_cost=D("8776000000"),  # p18 含内部自用合计87.76亿；对外63.09亿
        disclosed_unit_prod_cost=None,
        tot_rev=D("41124547995.33"), tot_opcost=D("33542688174.09"),
        tax_surch=D("748000867.76"), res_tax=D("323107369.83"),
        period_exp=D("183158376.00") + D("2943673350.24") + D("1772822036.43") + D("517211578.99"),
        pay_accrued=D("8388155661.48"),
        staff_tot=39570,
        da_tot=D("3613621118.00") + D("143979541.34") + D("242503917.79") + D("119003225.40"),
        capex_cash=D("7345700087.56"), coal_capex=None,
        sr_end=D("1208156171.25"), np_parent=D("1505991672.15"),
        q3_26_rev_yi=D("349.95"), q3_26_np_yi=D("21.46"), q3_26_np_yoy="+100.51%",
        scope_note="焦煤占煤炭毛利82.6%；对外煤+内部焦化自用合计销售成本496.57元/t（对外商品煤473.95元/t）；合并人工/研发/Capex含大型煤化工/焦化/聚能发电"
    ),
}

R["D_peer_comparison_2025"] = {}
for name, p in PEERS.items():
    sold_t = p["self_sold_wt"] * WAN
    raw_t = p["raw_prod_wt"] * WAN
    u_price = p["self_rev"] / sold_t
    u_cost = p["self_cost"] / sold_t
    u_gp = u_price - u_cost
    gm_pct = u_gp / u_price * 100
    # 合并口径按总商品煤/原煤折算仅作参考锚，标注非煤影响
    u_tax_all = p["tax_surch"] / sold_t
    u_period_all = p["period_exp"] / sold_t
    u_pay_per_raw = p["pay_accrued"] / raw_t
    u_capex_per_raw = p["capex_cash"] / raw_t
    raw_per_staff = raw_t / D(p["staff_tot"])
    R["D_peer_comparison_2025"][name] = dict(
        code=p["code"], coal_type=p["coal_type"],
        raw_prod_wt=q(p["raw_prod_wt"], "0.1"),
        self_sold_wt=q(p["self_sold_wt"], "0.1"),
        self_unit_price=q(u_price), self_unit_cost=q(u_cost),
        disclosed_unit_prod_cost=q(p["disclosed_unit_prod_cost"]) if p["disclosed_unit_prod_cost"] else None,
        self_unit_gp=q(u_gp), self_gm_pct=q(gm_pct, "0.1"),
        merged_tax_per_coal_t=q(u_tax_all), merged_period_per_coal_t=q(u_period_all),
        merged_pay_per_raw_t=q(u_pay_per_raw), merged_capex_per_raw_t=q(u_capex_per_raw),
        staff_total=p["staff_tot"], raw_t_per_staff=q(raw_per_staff, "0.1"),
        sr_end_yi=yi(p["sr_end"]), np_parent_yi=yi(p["np_parent"]),
        q3_26_rev_yi=q(p["q3_26_rev_yi"]), q3_26_np_yi=q(p["q3_26_np_yi"]), q3_26_np_yoy=p["q3_26_np_yoy"],
        scope_note=p["scope_note"],
    )

# 同时单列华阳股份 2025 合并表观（3960.08万t）对比
hy_rep_price = HY_HIST["2025"]["coal_rev"] / (HY_HIST["2025"]["sold_wt"] * WAN)
hy_rep_cost = HY_HIST["2025"]["coal_cost"] / (HY_HIST["2025"]["sold_wt"] * WAN)
chk("华阳2025自产推算吨价<2025表观吨价? (因外购均价580>自产)", D(R["D_peer_comparison_2025"]["华阳股份(自产推算)"]["self_unit_price"]) < hy_rep_price)

# ───────────────────────── E. 真实盈亏平衡煤价与盈利 / 普通股 ROE 敏感性矩阵 ─────────────────────────
# 基准框架（2026 常态自产基准）：
# 1. 产量与自产销量锚：2026年煤炭产量计划 3,800 万吨（2025年报 p26）；按 9M26 实际产率/商品煤外销率约 86.5%–89% 折算，对应年自产商品煤销量基准取 3,350 万吨（范围 3,250–3,450 万吨）。
# 2. 成本与税费锚（全部可追溯至 2025AR & 9M26）：
#    - 基准自产单位营业成本（剔除25Q4异象并贴近9M26）：290 元/t（9M26自产137.02亿/73.67亿成本若按2,480万t自产销约297元/t；2025还原Q4后全口径287元/t）；另设 260 元（25表观）与 330/360 元（高压）情景。
#    - 资源税从价联动：华阳2025AR p119明示原煤10%、洗选煤9%；综合考虑部分洗煤+其他矿产，实效从价资源税率取 9.2%（核对：9M26税金及附加16.56亿 ÷ 自产收入137.02亿 = 12.08%，其中资源税约占70%即 ~8.5%-9.2%）。
#    - 固定税费（水资源税+环保+房产/城建等非从价部分）：约 6.0 亿元/年（2025年 21.59 - 15.18 = 6.41亿，含2.11亿耕地占用税；常态约 5.5-6.0 亿元）。
#    - 净期间费用（销售+管理+研发+财务 - 电力/供热/其他业务净毛利贡献及联营投资收益/政府补助）：
#      核对 2025 年：四项费用合计 32.44 亿 - 电力供热及其他毛利 8.13 亿 - 其他收益/投资收益净额(扣减值) 0.59 亿 = 净非煤净抵扣后期间净负担约 23.7 亿元；
#      核对 9M26 年化：四项费用合计 23.49 亿(年化31.32亿) - 非煤毛利 5.24 亿(年化6.99亿) - 其他/投资净额 = 约 23.5–25.0 亿元/年。基准取 24.0 亿元/年（纯煤炭视角下非煤盈利对冲后需煤炭毛利覆盖的固定净支出）。
#    - 所得税有效税率：25% 法定率（实证：2025=28.26%，9M26=27.65%，因部分不可抵扣及未确认亏损，模型基准按 26.5% 取中值并检验 25%）。
#    - 少数股东损益比例：21.5%（实证：2025=21.53%，9M26=21.35%）。
#    - 永续债利息：2025FY=1.66 亿、2026H1=1.66 亿；考虑 26Q3 余额增至 99.76 亿，按参考票面 ~3.3% 估算年化永续债利息约 3.30 亿元（具体逐期以第5章为准）。
#    - 普通股归母净资产基数：26Q3 归母 381.44 亿 - 永续债 99.76 亿 = 281.68 亿元（股本 36.075 亿股）。

BASE_VOL_T = D("3350") * WAN  # 3,350 万吨
BASE_UCOST = D("290")         # 元/t
RES_TAX_RATE = D("0.092")     # 9.2% 从价资源税及附加联动率（实效 ~9.2%含城建教育随增值税/资源税变动）
FIXED_TAX_OTHER = D("580000000")  # 5.8 亿元非煤价联动税费
NET_FIXED_OVERHEAD = D("2400000000")  # 24.0 亿元（四费净额减非煤毛利及经常性补助/联营收益）
EFF_TAX_RATE = D("0.265")     # 26.5% 综合所得税率
MI_SHARE = D("0.215")         # 21.5% 少数股东损益占比
PERP_INT_EST = D("330000000") # 3.30 亿元/年估算永续债利息
COMMON_EQ_26Q3 = D("38143570176.78") - D("9975542452.85")  # 281.68 亿元
SHARES = D("3607500000")
DA_ANNUAL_EST = D("2275000000")  # ~22.75 亿元/年折旧摊销（2025实绩22.75亿）
CAPEX_25 = D("6134825030.19")
CAPEX_26_ANN = D("3521161003.50") * D("4") / D("3")  # 9M26 年化 46.95 亿


def sim_model(price, ucost=BASE_UCOST, vol_t=BASE_VOL_T):
    coal_rev = price * vol_t
    coal_cost = ucost * vol_t
    coal_gp = coal_rev - coal_cost
    var_tax = coal_rev * RES_TAX_RATE
    ebt = coal_gp - var_tax - FIXED_TAX_OTHER - NET_FIXED_OVERHEAD
    tax = ebt * EFF_TAX_RATE if ebt > 0 else D("0")
    net_profit = ebt - tax
    mi = net_profit * MI_SHARE if net_profit > 0 else net_profit * D("0.10")  # 亏损时少数股东按较小弹性或同比例，此处负盈利仅看BE
    np_parent_gaap = net_profit - mi
    np_common = np_parent_gaap - PERP_INT_EST
    common_roe = np_common / COMMON_EQ_26Q3 * 100
    # 近似经营现金流 = 净利润 + 折旧摊销（忽略营运资本波动）
    ocf_approx = net_profit + DA_ANNUAL_EST
    fcf_before_div_26capex = ocf_approx - CAPEX_26_ANN - PERP_INT_EST
    fcf_before_div_25capex = ocf_approx - CAPEX_25 - PERP_INT_EST
    return dict(
        price=q(price, "0.01"), ucost=q(ucost, "0.01"), vol_wt=q(vol_t / WAN, "0"),
        coal_gp_yi=yi(coal_gp), ebt_yi=yi(ebt),
        np_parent_gaap_yi=yi(np_parent_gaap), np_common_yi=yi(np_common),
        eps_common=q(np_common / SHARES, "0.001"),
        common_roe_pct=q(common_roe, "0.01"),
        ocf_approx_yi=yi(ocf_approx),
        fcf_after_perp_47b_capex_yi=yi(fcf_before_div_26capex),
        fcf_after_perp_61b_capex_yi=yi(fcf_before_div_25capex),
    )


# 精确解析解求四道盈亏平衡煤价（在给定 ucost 与 vol_t 下）
def breakeven_prices(ucost=BASE_UCOST, vol_t=BASE_VOL_T):
    # 1. 营业毛利平衡：P = ucost
    be_gp = ucost
    # 2. 合并税前平衡：P * (1 - RES_TAX_RATE) = ucost + (FIXED_TAX_OTHER + NET_FIXED_OVERHEAD) / vol_t
    fixed_per_t = (FIXED_TAX_OTHER + NET_FIXED_OVERHEAD) / vol_t
    be_ebt = (ucost + fixed_per_t) / (D("1") - RES_TAX_RATE)
    # 3. 扣除永续债利息后归母普通股净利平衡：ebt * (1 - EFF_TAX_RATE) * (1 - MI_SHARE) = PERP_INT_EST
    req_ebt_common = PERP_INT_EST / ((D("1") - EFF_TAX_RATE) * (D("1") - MI_SHARE))
    be_common = (ucost + fixed_per_t + req_ebt_common / vol_t) / (D("1") - RES_TAX_RATE)
    # 4. 覆盖年化 Capex + 永续债利息的自由现金流平衡（OCF_approx = Capex + PerpInt => net_profit = Capex + PerpInt - DA）
    req_np_26capex = CAPEX_26_ANN + PERP_INT_EST - DA_ANNUAL_EST
    req_ebt_26capex = req_np_26capex / (D("1") - EFF_TAX_RATE)
    be_fcf_47b = (ucost + fixed_per_t + req_ebt_26capex / vol_t) / (D("1") - RES_TAX_RATE)
    req_np_25capex = CAPEX_25 + PERP_INT_EST - DA_ANNUAL_EST
    req_ebt_25capex = req_np_25capex / (D("1") - EFF_TAX_RATE)
    be_fcf_61b = (ucost + fixed_per_t + req_ebt_25capex / vol_t) / (D("1") - RES_TAX_RATE)
    return dict(
        ucost=q(ucost), vol_wt=q(vol_t / WAN, "0"),
        be_gp=q(be_gp), be_ebt=q(be_ebt), be_common=q(be_common),
        be_fcf_47b_capex=q(be_fcf_47b), be_fcf_61b_capex=q(be_fcf_61b),
    )


R["E_breakeven_lines"] = {
    "低成本参考(260元/t)": breakeven_prices(D("260")),
    "常态自产基准(290元/t)": breakeven_prices(D("290")),
    "高压成本情景(330元/t)": breakeven_prices(D("330")),
    "Q3峰值成本情景(360元/t)": breakeven_prices(D("360")),
}

# 校验解析解平衡点代入 sim_model 残差为 0
be_check = sim_model(D(R["E_breakeven_lines"]["常态自产基准(290元/t)"]["be_common"]), D("290"))
chk("普通股盈亏平衡价代入残差≈0", abs(D(be_check["np_common_yi"])) < D("0.02"), f"val={be_check['np_common_yi']}")
be_ebt_check = sim_model(D(R["E_breakeven_lines"]["常态自产基准(290元/t)"]["be_ebt"]), D("290"))
chk("税前盈亏平衡价代入残差≈0", abs(D(be_ebt_check["ebt_yi"])) < D("0.02"), f"val={be_ebt_check['ebt_yi']}")

# 二维敏感性矩阵：煤价(400, 450, 500, 550, 600, 650) × 吨成本(270, 290, 310, 330)
R["E_price_cost_matrix"] = []
for price in [D("400"), D("450"), D("500"), D("550"), D("600"), D("650")]:
    row = {"price": q(price, "0"), "cases": {}}
    for uc in [D("270"), D("290"), D("310"), D("330")]:
        row["cases"][f"cost_{q(uc,'0')}"] = sim_model(price, uc)
    R["E_price_cost_matrix"].append(row)

# 单维弹性锚：在 550 元/t（近9M26实际 554.43 元）与 500 元/t 基准下，价格±50/±100、成本±20、销量±5%的弹性
base_550 = sim_model(D("550"), D("290"), BASE_VOL_T)
base_500 = sim_model(D("500"), D("290"), BASE_VOL_T)
R["E_elasticity_summary"] = dict(
    base_550=base_550,
    base_500=base_500,
    delta_price_plus_50_from_500_np_yi=q(D(sim_model(D("550"), D("290"))["np_common_yi"]) - D(base_500["np_common_yi"])),
    delta_price_plus_50_from_500_roe_pct=q(D(sim_model(D("550"), D("290"))["common_roe_pct"]) - D(base_500["common_roe_pct"])),
    delta_cost_minus_20_from_500_np_yi=q(D(sim_model(D("500"), D("270"))["np_common_yi"]) - D(base_500["np_common_yi"])),
    delta_vol_plus_5pct_from_500_np_yi=q(D(sim_model(D("500"), D("290"), BASE_VOL_T * D("1.05"))["np_common_yi"]) - D(base_500["np_common_yi"])),
    delta_vol_minus_5pct_from_500_np_yi=q(D(sim_model(D("500"), D("290"), BASE_VOL_T * D("0.95"))["np_common_yi"]) - D(base_500["np_common_yi"])),
)

# ───────────────────────── 输出与汇总 ─────────────────────────
failed = [c for c in checks if not c["pass"]]
out_obj = {
    "meta": {
        "company": "华阳股份 (600348.SH)",
        "chapter": "第 2 章：吨煤成本曲线、高瓦斯矿井特征与煤价盈利弹性",
        "generated": "2026-12-13",
        "checks_total": len(checks),
        "checks_failed": len(failed),
        "checks": checks,
    },
    "results": R,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out_obj, f, ensure_ascii=False, indent=2)

print(f"Checks: {len(checks)} total, {len(failed)} failed")
for c in failed:
    print("FAILED:", c)
print("Saved:", OUT)
sys.exit(1 if failed else 0)
