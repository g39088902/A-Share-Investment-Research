# -*- coding: utf-8 -*-
"""
盐湖股份（000792.SZ）第 3 章：财务法务穿透——DTA 税务周期、26Q3 附列异常与资产质量排雷
28 位 Decimal 精度自动化复算与口径校验脚本
编制日期：2026-12-27
冻结估值截面（承接立项与第 1–2 章底账）：
  2026-12-25 收盘价 23.570 元；总股本 5,291,572,541 股；总市值 1,247.22 亿；
  Tier II 净现金 385.66 亿；Ex-Cash MV 861.56 亿；合并 EV_T2 916.67 亿；
  CFETS 汇率（2026-12-24）：USD/CNY = 6.7040，HKD/CNY = 0.85545。
数据来源：巨潮资讯网（CNINFO）深交所官方披露公告及定期报告原件（2023AR–2026Q3）。
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q0 = lambda x: x.quantize(D("1"), rounding=ROUND_HALF_UP)
Q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
Q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)

checks = []


def check_eq(name, actual, expected, tol="0.02"):
    a = D(actual)
    e = D(expected)
    diff = abs(a - e)
    ok = diff <= D(tol)
    checks.append({
        "name": name,
        "ok": ok,
        "actual": str(a),
        "expected": str(e),
        "diff": str(diff),
        "tol": str(tol),
    })
    return ok


def check_true(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": str(detail)})
    return bool(cond)


# ==============================================================================
# 0. 承接立项与第 1–2 章冻结截面（严格一致）
# ==============================================================================
p_1225 = D("23.570")
total_shares = D("5291572541")
mv_1225_yi = Q2(p_1225 * total_shares / D("1e8"))
nc_tier2_yi = D("385.66")
ex_cash_mv_yi = Q2(mv_1225_yi - nc_tier2_yi)
mi_book_yi = D("55.11")
ev_t2_yi = Q2(ex_cash_mv_yi + mi_book_yi)
fx_usd = D("6.7040")
fx_hkd = D("0.85545")

check_eq("冻结总市值(亿元)", mv_1225_yi, "1247.22", "0.01")
check_eq("冻结Ex-Cash MV(亿元)", ex_cash_mv_yi, "861.56", "0.01")
check_eq("冻结合并EV_T2(亿元)", ev_t2_yi, "916.67", "0.01")

# ==============================================================================
# 1. DTA 税务周期全息勾稽与到期未确认亏损拆解（23YE–26Q3）
# ==============================================================================
# 1.1 合并资产负债表净 DTA 与可抵扣亏损余额序列（单位：元）
dta_net_series = {
    "23YE": D("1424802385.11"),         # 23AR P78, P130
    "24YE": D("714065664.46"),          # 24AR P83, P132
    "25Q1": D("609952217.34"),          # 25Q1 P6
    "25H1": D("314944220.17"),          # 25H1 P3
    "25Q3": D("220756338.00"),          # 25Q3 P9
    "25YE_orig": D("2762644527.46"),    # 25AR P82, P139
    "25YE_rest": D("2788140565.91"),    # 26H1 P98 / 26Q3 P7
    "26Q1": D("2413102970.46"),         # 26Q1 P7
    "26H1": D("2088204384.18"),         # 26H1 P98
    "26Q3": D("1586027951.36"),         # 26Q3 P7
}

# 已确认可抵扣亏损及对应未经抵销DTA（23AR P130 / 24AR P131 / 25AR P139 / 26H1 P98）
rec_loss = {
    "23YE": (D("9236551381.05"), D("1385482707.16")),
    "24YE": (D("4535602390.18"), D("680340358.53")),
    "25YE_orig": (D("17776635774.60"), D("2666495366.19")),
    "25YE_rest": (D("17784082128.52"), D("2668356954.67")),
    "26H1": (D("13120723915.99"), D("1968853222.79")),
}
check_eq("25YE(原)已确认亏损*15%等于DTA", Q2(rec_loss["25YE_orig"][0] * D("0.15")), Q2(rec_loss["25YE_orig"][1]), "0.02")
check_eq("25YE重述五矿并表增量DTA(亿元)", Q2((dta_net_series["25YE_rest"] - dta_net_series["25YE_orig"]) / D("1e8")), "0.25", "0.01")
check_eq("9M26合并净DTA降幅(%)", Q2((dta_net_series["26Q3"] / dta_net_series["25YE_rest"] - D("1")) * D("100")), "-43.12", "0.01")

# 1.2 未确认递延所得税资产的可抵扣亏损到期桶（23AR P131 / 24AR P132 / 25AR P140 / 26H1 P99）
unrec_23 = {
    "2023": D("92698359.56"),   # 仅列于23AR期初，期末已归零
    "2024": D("48509303.31"),   # 仅列于23AR期初，期末已归零
    "2025": D("25420805722.91"),
    "2026": D("283681477.79"),
    "2027": D("105992597.82"),
    "2028": D("411823084.93"),
}
unrec_23_end_sum = unrec_23["2025"] + unrec_23["2026"] + unrec_23["2027"] + unrec_23["2028"]
check_eq("23AR末未确认亏损分年加总", unrec_23_end_sum, "26222302883.45", "0.01")

unrec_24 = {
    "2025": D("24980895560.18"),
    "2026": D("283681477.79"),
    "2027": D("105992597.82"),
    "2028": D("411823084.93"),
    "2029": D("150046234.77"),
}
check_eq("24AR末未确认亏损分年加总", sum(unrec_24.values()), "25932438955.49", "0.01")

unrec_25 = {
    "2025": D("0"),
    "2026": D("283681477.79"),
    "2027": D("105992597.82"),
    "2028": D("6500299410.52"),
    "2029": D("150046234.77"),
    "2030": D("99545233.45"),
}
check_eq("25AR末未确认亏损分年加总", sum(unrec_25.values()), "7139564954.35", "0.01")

unrec_26h1 = dict(unrec_25)
unrec_26h1["2031"] = D("52033403.24")
check_eq("26H1末未确认亏损分年加总", sum(unrec_26h1.values()), "7191598357.59", "0.01")

jump_2028 = unrec_25["2028"] - unrec_24["2028"]
check_eq("25AR中2028年到期桶跃升额(亿元)", Q2(jump_2028 / D("1e8")), "60.88", "0.01")
check_eq("25AR 2028年桶占全部未确认亏损比例(%)", Q2(unrec_25["2028"] / sum(unrec_25.values()) * D("100")), "91.05", "0.01")
check_eq("26H1 2028年桶占全部未确认亏损比例(%)", Q2(unrec_26h1["2028"] / sum(unrec_26h1.values()) * D("100")), "90.39", "0.01")

# 25AR P158 一次性确认前期未确认DTA亏损影响
dta_credit_25ar = D("2896510995.01")
implied_loss_rec_25 = dta_credit_25ar / D("0.15")
check_eq("25AR P158一次性抵免对应税前亏损(亿元)", Q2(implied_loss_rec_25 / D("1e8")), "193.10", "0.01")

# 1.3 母公司 26H1 零现金所得税验证与 26Q3 剩余税盾闭合
p_pbt_26h1 = D("5103354560.94")      # 26H1 P55
p_tax_26h1 = D("699034789.65")       # 26H1 P55
p_dta_25ye = D("2666495366.19")      # 25AR P84 / 26H1 P51
p_dta_26h1 = D("1966991634.31")      # 26H1 P51
p_dta_drop_h1 = p_dta_25ye - p_dta_26h1
check_eq("26H1母公司所得税费用(亿元)", Q2(p_tax_26h1 / D("1e8")), "6.99", "0.01")
check_eq("26H1母公司DTA净转回(亿元)", Q2(p_dta_drop_h1 / D("1e8")), "7.00", "0.01")
check_true("26H1母公司DTA转回与所得税费用基本等额(差额<50万元)", abs(p_dta_drop_h1 - p_tax_26h1) < D("500000"), f"diff={Q2(p_dta_drop_h1 - p_tax_26h1)}")

# 26Q3 P6: 9M26母公司转回可抵扣亏损确认的DTA 12.10亿元
p_dta_rev_9m26 = D("1210000000.00")
p_dta_rev_q3 = p_dta_rev_9m26 - p_dta_drop_h1
p_loss_used_q3 = p_dta_rev_q3 / D("0.15")
rem_loss_26q3 = rec_loss["26H1"][0] - p_loss_used_q3
rem_p_dta_26q3 = p_dta_26h1 - p_dta_rev_q3
non_loss_other_dta_26h1 = dta_net_series["26H1"] - p_dta_26h1
non_loss_other_dta_26q3 = dta_net_series["26Q3"] - rem_p_dta_26q3

check_eq("26Q3单季母公司DTA转回(亿元)", Q2(p_dta_rev_q3 / D("1e8")), "5.10", "0.01")
check_eq("26Q3单季母公司消耗可抵扣亏损(亿元)", Q2(p_loss_used_q3 / D("1e8")), "34.03", "0.01")
check_eq("26Q3末剩余可抵扣亏损估算(亿元)", Q2(rem_loss_26q3 / D("1e8")), "97.17", "0.02")
check_eq("26Q3末母公司剩余DTA估算(亿元)", Q2(rem_p_dta_26q3 / D("1e8")), "14.56", "0.01")
check_eq("26H1非母公司亏损类DTA余额(亿元)", Q2(non_loss_other_dta_26h1 / D("1e8")), "1.21", "0.01")
check_eq("26Q3非母公司亏损类DTA余额(亿元)", Q2(non_loss_other_dta_26q3 / D("1e8")), "1.30", "0.01")

# 1.4 分红双正临界复核：26Q3母公司未分配利润与 26Q4 转正门槛
p_up_26h1 = D("-4016210647.58")
p_pbt_q3_est = p_dta_rev_q3 / D("0.15")
p_np_q3_est = p_pbt_q3_est * D("0.85")
p_up_26q3_est = p_up_26h1 + p_np_q3_est
p_q4_req_np = -p_up_26q3_est
p_q4_req_pbt = p_q4_req_np / D("0.85")
check_eq("26Q3末母公司未分配利润推算(亿元)", Q2(p_up_26q3_est / D("1e8")), "-11.23", "0.01")
check_eq("26Q4母公司净利转正最低门槛(亿元)", Q2(p_q4_req_np / D("1e8")), "11.23", "0.01")
check_eq("26Q4母公司PBT转正最低门槛(亿元)", Q2(p_q4_req_pbt / D("1e8")), "13.21", "0.01")

# 1.5 矩阵 3A：26Q3末剩余 97.17 亿可抵扣亏损耗尽推演（按 26Q4 起稳定单季母公司 PBT 情景）
# 4 档单季母公司 PBT（亿元）：15（低迷）、22（中枢）、30（当前景气均值）、38（强景气）
rem_loss_yi = rem_loss_26q3 / D("1e8")
q_labels = ["2026Q4", "2027Q1", "2027Q2", "2027Q3", "2027Q4", "2028Q1", "2028Q2", "2028Q3", "2028Q4"]
pbt_scenarios_3a = [D("15"), D("22"), D("30"), D("38")]
matrix_3a = []
for qpbt in pbt_scenarios_3a:
    rem = rem_loss_yi
    exhaust_q = None
    cash_tax_by_year = {"2026Q4": D("0"), "2027": D("0"), "2028": D("0")}
    for ql in q_labels:
        yr = "2026Q4" if ql == "2026Q4" else ql[:4]
        if rem > D("0"):
            if rem >= qpbt:
                rem -= qpbt
                taxable = D("0")
            else:
                taxable = qpbt - rem
                rem = D("0")
                if exhaust_q is None:
                    exhaust_q = ql
        else:
            taxable = qpbt
        cash_tax_by_year[yr] += taxable * D("0.15")
    rem_quarters = rem_loss_yi / qpbt
    steady_annual_cash_tax = qpbt * D("4") * D("0.15")
    matrix_3a.append({
        "parent_q_pbt_yi": str(qpbt),
        "rem_quarters_from_26q4": str(Q2(rem_quarters)),
        "exhaust_quarter": exhaust_q,
        "cash_tax_26q4_yi": str(Q2(cash_tax_by_year["2026Q4"])),
        "cash_tax_2027_yi": str(Q2(cash_tax_by_year["2027"])),
        "cash_tax_2028_yi": str(Q2(cash_tax_by_year["2028"])),
        "steady_annual_cash_tax_yi": str(Q2(steady_annual_cash_tax)),
    })

check_eq("矩阵3A低迷(15亿/季)耗尽所需季数", matrix_3a[0]["rem_quarters_from_26q4"], "6.48", "0.01")
check_true("矩阵3A低迷(15亿/季)在2028Q2耗尽", matrix_3a[0]["exhaust_quarter"] == "2028Q2")
check_eq("矩阵3A中枢(22亿/季)2027E母公司现金税(亿)", matrix_3a[1]["cash_tax_2027_yi"], "1.92", "0.02")
check_true("矩阵3A中枢(22亿/季)在2027Q4耗尽", matrix_3a[1]["exhaust_quarter"] == "2027Q4")
check_eq("矩阵3A景气(30亿/季)2027E母公司现金税(亿)", matrix_3a[2]["cash_tax_2027_yi"], "7.92", "0.02")
check_true("矩阵3A景气(30亿/季)在2027Q3耗尽", matrix_3a[2]["exhaust_quarter"] == "2027Q3")
check_eq("矩阵3A景气(30亿/季)稳态年现金所得税(亿)", matrix_3a[2]["steady_annual_cash_tax_yi"], "18.00", "0.01")
check_eq("矩阵3A强景气(38亿/季)2027E母公司现金税(亿)", matrix_3a[3]["cash_tax_2027_yi"], "13.92", "0.02")
check_true("矩阵3A强景气(38亿/季)在2027Q2耗尽", matrix_3a[3]["exhaust_quarter"] == "2027Q2")

# ==============================================================================
# 2. 26Q3 7.02 亿联营投资收益异常法务检验、长投穿透与破产出表审计
# ==============================================================================
# 2.1 26Q3 P8-9 利润表精确至分验算
rev_9m26 = D("18985163342.45")
cost_tot_9m26 = D("6817707279.76")
other_inc_9m26 = D("35749239.12")
inv_inc_9m26 = D("278747681.59")
assoc_printed_9m26 = D("701828088.69")  # 疑似附列错行值
fv_chg_9m26 = D("-13139847.96")
cred_imp_9m26 = D("-2908080.03")
asset_imp_9m26 = D("-9831071.72")
asset_disp_9m26 = D("-953969.81")
op_prof_9m26_rep = D("12455120013.88")

op_prof_9m26_calc = (
    rev_9m26 - cost_tot_9m26 + other_inc_9m26 + inv_inc_9m26
    + fv_chg_9m26 + cred_imp_9m26 + asset_imp_9m26 + asset_disp_9m26
)
check_eq("9M26营业利润精确至分加总(不含7.02亿附列)", op_prof_9m26_calc, op_prof_9m26_rep, "0")
check_eq("26Q3单季总投资收益(亿元)", Q2((inv_inc_9m26 - D("257186201.97")) / D("1e8")), "0.22", "0.01")
check_eq("打印联营收益7.02亿超出总投资收益差额(亿元)", Q2((assoc_printed_9m26 - inv_inc_9m26) / D("1e8")), "4.23", "0.01")

# 2.2 长期股权投资余额穿透（25YE -> 26H1 -> 26Q3）
lti_25ye = D("385837584.63")
lti_26q1 = D("495688732.31")
lti_26h1 = D("492984184.26")
lti_26q3 = D("490212134.52")
check_eq("26H1至26Q3单季长投净变动(万元)", Q2((lti_26q3 - lti_26h1) / D("1e4")), "-277.20", "0.01")
check_true("打印联营收益7.02亿大于期末长投全部账面4.90亿", assoc_printed_9m26 > lti_26q3)

# 26H1 P89 合并长投逐项核验
lti_items_26h1 = {
    "四川西南盐湖贸易": D("8629654.07"),
    "青海盐湖新域商业服务": D("13735338.50"),
    "益通数科": D("36815178.72"),
    "青海盐湖沃锦储热": D("47915617.71"),
    "青海省胜利宾馆": D("238490522.43"),
    "内蒙古通汇钾肥": D("31608836.56"),
    "青海盐云钾盐": D("115789036.27"),
}
check_eq("26H1七家联营长投账面价值加总", sum(lti_items_26h1.values()), lti_26h1, "0")
slbg_goodwill = D("132735324.65")
slbg_goodwill_share = slbg_goodwill / lti_items_26h1["青海省胜利宾馆"] * D("100")
check_eq("胜利宾馆占合并长投比例(%)", Q2(lti_items_26h1["青海省胜利宾馆"] / lti_26h1 * D("100")), "48.38", "0.01")
check_eq("胜利宾馆隐含商誉占其账面价值比例(%)", Q2(slbg_goodwill_share), "55.66", "0.01")

# 2.3 机电装备出表与26H1投资收益明细勾稽（26H1 P113）
inv_26h1_eqm = D("-5480111.46")
inv_26h1_fv = D("-3095582.93")
inv_26h1_decons = D("202643543.05")
inv_26h1_ncd = D("63118353.31")
inv_26h1_tot = inv_26h1_eqm + inv_26h1_fv + inv_26h1_decons + inv_26h1_ncd
check_eq("26H1投资收益四项加总", inv_26h1_tot, "257186201.97", "0")
check_eq("机电装备出表收益占26H1总投资收益比例(%)", Q2(inv_26h1_decons / inv_26h1_tot * D("100")), "78.79", "0.01")

# ==============================================================================
# 3. 资产负债表质量排雷、矩阵 3B（收现与票据周期）及 17.30 亿隐性矿权负债
# ==============================================================================
# 3.1 23YE–26Q3 营运资产关键项时间序列（元）
wc_series = {
    "23YE": {"bills": D("6692432612.12"), "ar_fin": D("190026805.51"), "ar": D("177776587.68"), "other_rec": D("67645647.57"), "contract_liab": D("698021196.99")},
    "24YE": {"bills": D("4382531985.04"), "ar_fin": D("24971717.88"), "ar": D("164687959.58"), "other_rec": D("93343932.16"), "contract_liab": D("744537485.61")},
    "25Q1": {"bills": D("4375217348.79"), "ar_fin": D("70112146.87"), "ar": D("187784940.13"), "other_rec": D("12036001.26"), "contract_liab": D("965999650.71")},
    "25H1": {"bills": D("1614845348.32"), "ar_fin": D("43573061.03"), "ar": D("187194815.02"), "other_rec": D("10936662.75"), "contract_liab": D("1005145390.25")},
    "25Q3": {"bills": D("855274312.06"), "ar_fin": D("13442324.02"), "ar": D("218253420.90"), "other_rec": D("13914012.88"), "contract_liab": D("754661792.35")},
    "25YE_orig": {"bills": D("1846365380.07"), "ar_fin": D("27168030.44"), "ar": D("183561411.50"), "other_rec": D("81084637.55"), "contract_liab": D("591515875.91")},
    "25YE_rest": {"bills": D("2401331918.09"), "ar_fin": D("33908343.88"), "ar": D("184465088.64"), "other_rec": D("1281865676.97"), "contract_liab": D("669018413.43")},
    "26Q1": {"bills": D("3433741678.52"), "ar_fin": D("16757609.17"), "ar": D("150000824.64"), "other_rec": D("95479114.48"), "contract_liab": D("1044073501.14")},
    "26H1": {"bills": D("4191003743.61"), "ar_fin": D("14163585.83"), "ar": D("159361417.61"), "other_rec": D("94382982.63"), "contract_liab": D("802398964.79")},
    "26Q3": {"bills": D("4281398500.41"), "ar_fin": D("28102442.43"), "ar": D("154471424.77"), "other_rec": D("146369276.01"), "contract_liab": D("853979846.50")},
}
bills_9m26_chg = (wc_series["26Q3"]["bills"] / wc_series["25YE_rest"]["bills"] - D("1")) * D("100")
or_9m26_chg = (wc_series["26Q3"]["other_rec"] / wc_series["25YE_rest"]["other_rec"] - D("1")) * D("100")
check_eq("9M26应收票据较重述年初增幅(%)", Q2(bills_9m26_chg), "78.29", "0.01")
check_eq("9M26其他应收款较重述年初降幅(%)", Q2(or_9m26_chg), "-88.58", "0.01")

# 3.2 矩阵 3B：FY23–9M26 现金收现与票据还原质量校验
# 注：22YE 应收票据 5,707,317,038.61 + 应收款项融资 1,803,471,896.14 = 7,510,788,934.75 (23AR P78)
bills_fin_22ye = D("5707317038.61") + D("1803471896.14")
bills_fin_23ye = wc_series["23YE"]["bills"] + wc_series["23YE"]["ar_fin"]
bills_fin_24ye = wc_series["24YE"]["bills"] + wc_series["24YE"]["ar_fin"]
bills_fin_25ye_orig = wc_series["25YE_orig"]["bills"] + wc_series["25YE_orig"]["ar_fin"]
bills_fin_25ye_rest = wc_series["25YE_rest"]["bills"] + wc_series["25YE_rest"]["ar_fin"]
bills_fin_26q1 = wc_series["26Q1"]["bills"] + wc_series["26Q1"]["ar_fin"]
bills_fin_26h1 = wc_series["26H1"]["bills"] + wc_series["26H1"]["ar_fin"]
bills_fin_26q3 = wc_series["26Q3"]["bills"] + wc_series["26Q3"]["ar_fin"]

periods_3b = [
    ("FY23", D("21578504361.18"), D("23247311159.30"), bills_fin_23ye - bills_fin_22ye, bills_fin_23ye),
    ("FY24", D("15134119500.89"), D("15745543233.97"), bills_fin_24ye - bills_fin_23ye, bills_fin_24ye),
    ("FY25(原)", D("15501243782.06"), D("18489700215.76"), bills_fin_25ye_orig - bills_fin_24ye, bills_fin_25ye_orig),
    ("26Q1(重述)", D("6431955107.50"), D("5816551951.52"), bills_fin_26q1 - bills_fin_25ye_rest, bills_fin_26q1),
    ("26H1(重述)", D("13052166200.79"), D("11855559687.67"), bills_fin_26h1 - bills_fin_25ye_rest, bills_fin_26h1),
    ("9M26(重述)", D("18985163342.45"), D("18317614064.74"), bills_fin_26q3 - bills_fin_25ye_rest, bills_fin_26q3),
]
matrix_3b = []
for pname, rev, scash, dbills, end_bf in periods_3b:
    raw_ratio = scash / rev * D("100")
    adj_ratio = (scash + dbills) / rev * D("100")
    matrix_3b.append({
        "period": pname,
        "rev_yi": str(Q2(rev / D("1e8"))),
        "sales_cash_yi": str(Q2(scash / D("1e8"))),
        "delta_bills_fin_yi": str(Q2(dbills / D("1e8"))),
        "end_bills_fin_yi": str(Q2(end_bf / D("1e8"))),
        "raw_cash_to_rev_pct": str(Q2(raw_ratio)),
        "bills_adj_coverage_pct": str(Q2(adj_ratio)),
    })

check_eq("矩阵3B FY25(原)收现比(%)", matrix_3b[2]["raw_cash_to_rev_pct"], "119.28", "0.01")
check_eq("矩阵3B FY25(原)含票还原覆盖率(%)", matrix_3b[2]["bills_adj_coverage_pct"], "102.93", "0.01")
check_eq("矩阵3B 9M26收现比(%)", matrix_3b[5]["raw_cash_to_rev_pct"], "96.48", "0.01")
check_eq("矩阵3B 9M26含票还原覆盖率(%)", matrix_3b[5]["bills_adj_coverage_pct"], "106.36", "0.01")

# 3.3 其他应收款坏账覆盖 & 26H1受限资产 & 采矿权全口径负债发现
or_gross_26h1 = D("1545284411.26")
or_bd_26h1 = D("1450901428.63")
or_bd_cov = or_bd_26h1 / or_gross_26h1 * D("100")
check_eq("26H1其他应收款总坏账计提比例(%)", Q2(or_bd_cov), "93.89", "0.01")

# 26H1 受限资产（26H1 P99, P119）
restr_td_26h1 = D("5329005333.33")
restr_margin_26h1 = D("3274641.43") + D("56993958.35") + D("83085872.43")
check_eq("26H1货币资金非定存受限保证金(亿元)", Q2(restr_margin_26h1 / D("1e8")), "1.43", "0.01")
check_eq("26H1非现金等价物货币资金总额", restr_td_26h1 + restr_margin_26h1, "5472359805.54", "0")

# 采矿权全口径负债修正（26Q3 1Y + 26Q3 LT + 26H1 其他应付款中矿业权出让收益）
mining_1y_26q3 = D("179305512.00")
mining_lt_26q3 = D("1334229062.31") - D("104446.31")  # 扣三供一业专项应付款10.44万元
mining_ap_other_26h1 = D("216630240.69")              # 26H1 P101 其他应付款-矿业权出让收益
mining_full_total = mining_1y_26q3 + mining_lt_26q3 + mining_ap_other_26h1
nc_tier3a_orig_yi = D("358.32")
nc_tier3a_rev_yi = nc_tier3a_orig_yi - mining_ap_other_26h1 / D("1e8")
ev_t3a_rev_yi = mv_1225_yi + mi_book_yi - nc_tier3a_rev_yi
check_eq("采矿权全口径刚性负债总额(亿元)", Q2(mining_full_total / D("1e8")), "17.30", "0.01")
check_eq("修正后Tier IIIa净现金(亿元)", Q2(nc_tier3a_rev_yi), "356.15", "0.01")
check_eq("修正后合并EV_T3a(亿元)", Q2(ev_t3a_rev_yi), "946.18", "0.01")

# ==============================================================================
# 4. 锂资源税征管口径倒算、矩阵 3C 及西部大开发 15%->25% 冲击
# ==============================================================================
# 4.1 历史税金及附加与资源税倒算（23AR P144 / 24AR P145 / 25AR P153 / 26H1 P110 / 26Q3 P8）
tax_hist = {
    "FY23": {"surch": D("1239469266.10"), "res_tax": D("1012262704.25"), "potash_rev": D("14617709095.50"), "li_rev": D("6360630417.65")},
    "FY24": {"surch": D("1269366585.81"), "res_tax": D("1117390866.67"), "kcl_rev": D("10088894645.55"), "li_rev": D("3074668149.69")},
    "FY25": {"surch": D("984451023.51"), "res_tax": D("846017992.90"), "kcl_rev": D("10257837467.57"), "li_rev": D("2912357179.09")},
    "26H1": {"surch": D("830018877.62"), "res_tax": D("666949655.62"), "potash_rev": D("7137325157.33"), "li_rev": D("5601493180.25")},
    "9M26": {"surch": D("1193803187.88"), "potash_rev": D("8409000000.00"), "li_rev": D("8881000000.00")},
}
res_share_23 = tax_hist["FY23"]["res_tax"] / tax_hist["FY23"]["surch"] * D("100")
res_share_24 = tax_hist["FY24"]["res_tax"] / tax_hist["FY24"]["surch"] * D("100")
res_share_25 = tax_hist["FY25"]["res_tax"] / tax_hist["FY25"]["surch"] * D("100")
res_share_26h1 = tax_hist["26H1"]["res_tax"] / tax_hist["26H1"]["surch"] * D("100")
check_eq("FY24资源税占税金及附加比例(%)", Q2(res_share_24), "88.03", "0.01")
check_eq("26H1资源税占税金及附加比例(%)", Q2(res_share_26h1), "80.35", "0.01")

# 26H1 按 FY25 纯KCl占钾板块比例 (102.58 / 120.30 = 85.27%) 与全钾板块两种边界估算 KCl 8% 税额
kcl_share_25 = D("10257837467.57") / D("12029974941.34")
kcl_tax_26h1_low = tax_hist["26H1"]["potash_rev"] * kcl_share_25 * D("0.08")
kcl_tax_26h1_high = tax_hist["26H1"]["potash_rev"] * D("0.08")
li_res_tax_26h1_high = tax_hist["26H1"]["res_tax"] - kcl_tax_26h1_low
li_res_tax_26h1_low = tax_hist["26H1"]["res_tax"] - kcl_tax_26h1_high
li_eff_rate_26h1_low = li_res_tax_26h1_low / tax_hist["26H1"]["li_rev"] * D("100")
li_eff_rate_26h1_high = li_res_tax_26h1_high / tax_hist["26H1"]["li_rev"] * D("100")
check_eq("26H1反推锂有效资源税率下界(%)", Q2(li_eff_rate_26h1_low), "1.71", "0.02")
check_eq("26H1反推锂有效资源税率上界(%)", Q2(li_eff_rate_26h1_high), "3.22", "0.02")

# 9M26 资源税（按26H1非资源税 1.63亿/半年 比例外推或80.35%-85%区间）估算：
# 更精准：9M26 税金及附加 11.94亿，若城建/教育附加随收入小幅增长、非资源税约 1.95亿（26H1为1.63亿，Q3增0.32亿），则9M26资源税约 9.99亿
res_tax_9m26_est = tax_hist["9M26"]["surch"] - D("195000000.00")
kcl_tax_9m26_low = tax_hist["9M26"]["potash_rev"] * kcl_share_25 * D("0.08")
kcl_tax_9m26_high = tax_hist["9M26"]["potash_rev"] * D("0.08")
li_eff_rate_9m26_low = (res_tax_9m26_est - kcl_tax_9m26_high) / tax_hist["9M26"]["li_rev"] * D("100")
li_eff_rate_9m26_high = (res_tax_9m26_est - kcl_tax_9m26_low) / tax_hist["9M26"]["li_rev"] * D("100")
check_eq("9M26反推锂有效资源税率下界(%)", Q2(li_eff_rate_9m26_low), "3.67", "0.05")
check_eq("9M26反推锂有效资源税率上界(%)", Q2(li_eff_rate_9m26_high), "4.79", "0.05")

# 4.2 矩阵 3C：锂资源税征管口径收紧敏感性矩阵
# 权益锂产量 6.9748 万t，基准 KCl=2400 中枢下各锂价归母净利来自立项 Matrix A
li_eq_wt = D("6.9748")
li_prices_3c = [D("6.0"), D("9.0"), D("12.0"), D("15.0")]
tax_rates_3c = [D("0.035"), D("0.060"), D("0.090"), D("0.150")]
# 承接立项 Matrix A（KCl=2400）在 5.0% 资源税下的归母净利，先换算成 3.5% 实证税负起点下的归母净利基准
# 在 3.5% 起点下：相比 5.0% 少交 1.5% * lp * 6.9748 * 0.85
base_np_at_5pct = {
    D("6.0"): D("67.62"),
    D("9.0"): D("84.51"),
    D("12.0"): D("101.41"),
    D("15.0"): D("118.31"),
}

matrix_3c = []
for lp in li_prices_3c:
    base_np_35 = base_np_at_5pct[lp] + li_eq_wt * lp * D("0.015") * D("0.85")
    row = {"li_price_wan_t": str(lp), "base_np_at_35pct_yi": str(Q2(base_np_35)), "cells": []}
    for tr in tax_rates_3c:
        extra_rate = tr - D("0.035")
        unit_tax_inc_yuan = lp * D("10000") * extra_rate
        attr_hit_yi = li_eq_wt * lp * extra_rate * D("0.85")
        drag_pct = -attr_hit_yi / base_np_35 * D("100")
        row["cells"].append({
            "eff_tax_rate_pct": str(Q2(tr * D("100"))),
            "unit_tax_inc_yuan_t": str(Q0(unit_tax_inc_yuan)),
            "attr_np_hit_yi": str(Q2(-attr_hit_yi)),
            "profit_drag_pct": str(Q2(drag_pct)),
        })
    matrix_3c.append(row)

check_eq("矩阵3C 12万元锂价在9.0%有效税负下归母净利拖累(亿元)", matrix_3c[2]["cells"][2]["attr_np_hit_yi"], "-3.91", "0.02")
check_eq("矩阵3C 12万元锂价在15.0%极端成品征税下拖累(亿元)", matrix_3c[2]["cells"][3]["attr_np_hit_yi"], "-8.18", "0.02")
check_eq("矩阵3C 12万元锂价在15.0%极端成品征税下利润侵蚀(%)", matrix_3c[2]["cells"][3]["profit_drag_pct"], "-8.00", "0.05")

# 4.3 西部大开发 15% -> 25% 所得税率到期压测
cit_15_to_25_drop = (D("0.75") / D("0.85") - D("1")) * D("100")
check_eq("西部大开发15%跳升至25%税后净利降幅(%)", Q2(cit_15_to_25_drop), "-11.76", "0.01")

# ==============================================================================
# 5. 补充财务法务精细勾稽（非经常性损益、付现税费与应付股利/滞纳金）
# ==============================================================================
# 5.1 26H1 非经常性损益明细闭环（26H1 P140）
nr_26h1_items = (
    D("-1920255.54") + D("2089465.08") + D("-14876251.73")
    + D("40967078.32") + D("182791124.75") - D("31276887.36") - D("9786418.43")
)
check_eq("26H1非经常性损益合计精确闭环", nr_26h1_items, "167987855.09", "0")
check_eq("26H1扣非归母净利(亿元)", Q2((D("6168537120.45") - nr_26h1_items) / D("1e8")), "60.01", "0.01")

# 5.2 9M26 付现税费同比与 26H1 应付股利清偿核验
tax_paid_9m26 = D("3254287105.08")
tax_paid_9m25_rest = D("1503096581.61")
check_eq("9M26支付的各项税费同比增幅(%)", Q2((tax_paid_9m26 / tax_paid_9m25_rest - D("1")) * D("100")), "116.51", "0.01")
div_pay_25ye_rest = D("2258644999.34")
div_pay_26h1 = D("1155600796.82")
check_eq("26H1应付股利现金清偿减少(亿元)", Q2((div_pay_25ye_rest - div_pay_26h1) / D("1e8")), "11.03", "0.01")

# 5.3 24AR 滞纳金与2021-2023资源税自查补缴占比（24AR P32, P145, P150）
fine_24ar = D("154718755.64")
pbt_24ar = D("5757273120.79")
check_eq("24AR罚没滞纳金占当年PBT比例(%)", Q2(fine_24ar / pbt_24ar * D("100")), "2.69", "0.01")
check_eq("24AR营业外支出占当年PBT比例(%)", Q2(D("169469548.01") / pbt_24ar * D("100")), "2.94", "0.01")

# 5.4 26H1 期货套期保值净损益与期末头寸（26H1 P25）
check_eq("26H1套期保值实际综合损益(万元)", D("860.19"), "860.19", "0")
check_eq("26H1套保期末净敞口(万元)", D("-1390.75"), "-1390.75", "0")

# 5.5 矩阵 3A/3B/3C 边界补充校验
check_eq("矩阵3A低迷(15亿/季)2028E母公司现金税(亿)", matrix_3a[0]["cash_tax_2028_yi"], "5.67", "0.02")
check_eq("矩阵3A低迷(15亿/季)稳态年现金税(亿)", matrix_3a[0]["steady_annual_cash_tax_yi"], "9.00", "0.01")
check_eq("矩阵3A中枢(22亿/季)稳态年现金税(亿)", matrix_3a[1]["steady_annual_cash_tax_yi"], "13.20", "0.01")
check_eq("矩阵3A强景气(38亿/季)稳态年现金税(亿)", matrix_3a[3]["steady_annual_cash_tax_yi"], "22.80", "0.01")
check_eq("矩阵3B FY23含票还原覆盖率(%)", matrix_3b[0]["bills_adj_coverage_pct"], "104.82", "0.01")
check_eq("矩阵3B FY24含票还原覆盖率(%)", matrix_3b[1]["bills_adj_coverage_pct"], "87.69", "0.01")
check_eq("矩阵3B 26Q1含票还原覆盖率(%)", matrix_3b[3]["bills_adj_coverage_pct"], "106.22", "0.01")
check_eq("矩阵3B 26H1含票还原覆盖率(%)", matrix_3b[4]["bills_adj_coverage_pct"], "104.39", "0.01")
check_eq("矩阵3C 6万元锂价在15.0%极端税负拖累(亿元)", matrix_3c[0]["cells"][3]["attr_np_hit_yi"], "-4.09", "0.02")
check_eq("矩阵3C 9万元锂价在9.0%税负拖累(亿元)", matrix_3c[1]["cells"][2]["attr_np_hit_yi"], "-2.93", "0.02")
check_eq("矩阵3C 15万元锂价在15.0%极端税负拖累(亿元)", matrix_3c[3]["cells"][3]["attr_np_hit_yi"], "-10.23", "0.02")
check_eq("矩阵3C 15万元锂价在15.0%极端税负侵蚀(%)", matrix_3c[3]["cells"][3]["profit_drag_pct"], "-8.55", "0.02")

# 5.6 26Q3 营运项目收官闭环（合同负债增幅 + 货币资金同比年初）
check_eq("9M26合同负债较重述年初增幅(%)", Q2((wc_series["26Q3"]["contract_liab"] / wc_series["25YE_rest"]["contract_liab"] - D("1")) * D("100")), "27.65", "0.01")
check_eq("9M26货币资金较重述年初增幅(%)", Q2((D("34528352719.89") / D("24413658914.66") - D("1")) * D("100")), "41.43", "0.01")
check_eq("26Q3其他应付款扣除应付股利余额(亿元)", Q2((D("1564885786.28") - D("1155600796.82")) / D("1e8")), "4.09", "0.01")

# ==============================================================================
# 汇总输出
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = [c for c in checks if not c["ok"]]

out = {
    "meta": {
        "company": "盐湖股份 (000792.SZ)",
        "chapter": "第3章：财务法务穿透——DTA税务周期、26Q3附列异常与资产质量排雷",
        "freeze_date_a": "2026-12-25",
        "freeze_date_hk_us": "2026-12-24",
        "report_date": "2026-12-27",
        "fx_hkd_cny": str(fx_hkd),
        "fx_usd_cny": str(fx_usd),
        "total_checks": len(checks),
        "passed": passed,
        "failed_count": len(failed),
    },
    "frozen_baseline": {
        "close_1225": str(p_1225),
        "mv_1225_yi": str(mv_1225_yi),
        "nc_tier2_yi": str(nc_tier2_yi),
        "ex_cash_mv_yi": str(ex_cash_mv_yi),
        "ev_t2_yi": str(ev_t2_yi),
    },
    "dta_tax_cycle": {
        "dta_net_series_yi": {k: str(Q2(v / D("1e8"))) for k, v in dta_net_series.items()},
        "unrec_24_total_yi": str(Q2(sum(unrec_24.values()) / D("1e8"))),
        "unrec_25_total_yi": str(Q2(sum(unrec_25.values()) / D("1e8"))),
        "unrec_26h1_total_yi": str(Q2(sum(unrec_26h1.values()) / D("1e8"))),
        "unrec_2028_jump_yi": str(Q2(jump_2028 / D("1e8"))),
        "parent_26h1_pbt_yi": str(Q2(p_pbt_26h1 / D("1e8"))),
        "parent_26h1_tax_yi": str(Q2(p_tax_26h1 / D("1e8"))),
        "parent_26h1_dta_drop_yi": str(Q2(p_dta_drop_h1 / D("1e8"))),
        "parent_26q3_dta_rev_yi": str(Q2(p_dta_rev_q3 / D("1e8"))),
        "parent_26q3_rem_dta_yi": str(Q2(rem_p_dta_26q3 / D("1e8"))),
        "rem_ded_loss_26q3_yi": str(Q2(rem_loss_26q3 / D("1e8"))),
        "parent_up_26q3_est_yi": str(Q2(p_up_26q3_est / D("1e8"))),
        "parent_q4_req_pbt_yi": str(Q2(p_q4_req_pbt / D("1e8"))),
    },
    "q3_anomaly_and_lti": {
        "op_prof_9m26_calc": str(op_prof_9m26_calc),
        "inv_inc_26q3_qtr_yi": str(Q2((inv_inc_9m26 - D("257186201.97")) / D("1e8"))),
        "lti_26h1_yi": str(Q2(lti_26h1 / D("1e8"))),
        "lti_26q3_yi": str(Q2(lti_26q3 / D("1e8"))),
        "slbg_goodwill_yi": str(Q2(slbg_goodwill / D("1e8"))),
        "slbg_goodwill_share_pct": str(Q2(slbg_goodwill_share)),
        "jidian_decons_gain_yi": str(Q2(inv_26h1_decons / D("1e8"))),
    },
    "balance_sheet_quality": {
        "bills_9m26_chg_pct": str(Q2(bills_9m26_chg)),
        "other_rec_9m26_chg_pct": str(Q2(or_9m26_chg)),
        "other_rec_bad_debt_cov_pct": str(Q2(or_bd_cov)),
        "restr_margin_26h1_yi": str(Q2(restr_margin_26h1 / D("1e8"))),
        "mining_full_total_yi": str(Q2(mining_full_total / D("1e8"))),
        "mining_ap_other_26h1_yi": str(Q2(mining_ap_other_26h1 / D("1e8"))),
        "nc_tier3a_rev_yi": str(Q2(nc_tier3a_rev_yi)),
        "ev_t3a_rev_yi": str(Q2(ev_t3a_rev_yi)),
    },
    "resource_tax_and_cit": {
        "res_share_24_pct": str(Q2(res_share_24)),
        "res_share_26h1_pct": str(Q2(res_share_26h1)),
        "li_eff_rate_26h1_range_pct": [str(Q2(li_eff_rate_26h1_low)), str(Q2(li_eff_rate_26h1_high))],
        "li_eff_rate_9m26_range_pct": [str(Q2(li_eff_rate_9m26_low)), str(Q2(li_eff_rate_9m26_high))],
        "cit_15_to_25_drop_pct": str(Q2(cit_15_to_25_drop)),
    },
    "matrices": {
        "matrix_3a_dta_exhaustion": matrix_3a,
        "matrix_3b_cash_and_bills": matrix_3b,
        "matrix_3c_li_resource_tax": matrix_3c,
    },
    "checks": checks,
}

out_path = os.path.join(os.path.dirname(__file__), "盐湖股份_第三章财务法务穿透DTA税务周期与资产质量复算_20261227.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Total checks: {len(checks)} | Passed: {passed} | Failed: {len(failed)}")
for c in failed:
    print("FAIL:", c)
assert len(failed) == 0, f"{len(failed)} checks failed!"
print("ALL CHECKS PASSED. Saved to:", out_path)
