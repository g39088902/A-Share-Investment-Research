# -*- coding: utf-8 -*-
"""
盐湖股份（000792.SZ）第 4 章：央企治理结构、五矿财务公司资金池与资本配置博弈（含 Kill Q2–Q3）
28 位 Decimal 精度自动化复算与口径校验脚本
编制日期：2026-12-27
冻结估值截面（承接立项与第 1–3 章底账，含第 3 章 Tier IIIa 修正）：
  2026-12-25 收盘价 23.570 元；总股本 5,291,572,541 股；总市值 1,247.22 亿；
  Tier II 净现金 385.66 亿；Ex-Cash MV 861.56 亿；合并 EV_T2 916.67 亿；
  第 3 章修正后全口径采矿权负债 17.30 亿 -> Tier IIIa 净现金 356.15 亿；
  剔除五矿财务公司 205.17 亿存款后 Tier IIIb 独立银行净现金 150.98 亿；
  CFETS 汇率（2026-12-24）：USD/CNY = 6.7040，HKD/CNY = 0.85545。
数据来源：巨潮资讯网（CNINFO）深交所官方披露公告及定期报告原件（2023AR–2026-12）。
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
# 0. 承接立项与第 1–3 章冻结截面及 Tier IIIa/IIIb 修正底账
# ==============================================================================
p_1225 = D("23.570")
total_shares = D("5291572541")
mv_yuan = p_1225 * total_shares
mv_1225_yi = Q2(mv_yuan / D("1e8"))
nc_tier2_yi = D("385.66")
ex_cash_mv_yi = Q2(mv_1225_yi - nc_tier2_yi)
mi_book_yi = D("55.11")
ev_t2_yi = Q2(ex_cash_mv_yi + mi_book_yi)

# 第 3 章查实其他应付款挂账 2.17 亿矿业权出让收益，修正 Tier IIIa 与 Tier IIIb
nc_tier3a_setup_yi = D("358.32")
mining_ap_other_yi = D("2.17")
nc_tier3a_rev_yi = D("356.15")
finco_dep_26h1 = D("20517469245.56")
finco_dep_26h1_yi = Q2(finco_dep_26h1 / D("1e8"))
nc_tier3b_setup_yi = D("153.15")
nc_tier3b_rev_yi = Q2(nc_tier3a_rev_yi - finco_dep_26h1 / D("1e8"))
fcfe_9m26_ann_yi = D("100.27")

check_eq("冻结总市值(亿元)", mv_1225_yi, "1247.22", "0.01")
check_eq("冻结Ex-Cash MV(亿元)", ex_cash_mv_yi, "861.56", "0.01")
check_eq("冻结合并EV_T2(亿元)", ev_t2_yi, "916.67", "0.01")
check_eq("第3章修正后Tier IIIa净现金(亿元)", nc_tier3a_rev_yi, nc_tier3a_setup_yi - mining_ap_other_yi, "0.01")
check_eq("26H1五矿财务公司存款(亿元)", finco_dep_26h1_yi, "205.17", "0.01")
check_eq("第3章修正后Tier IIIb独立银行净现金(亿元)", nc_tier3b_rev_yi, "150.98", "0.01")

# ==============================================================================
# 1. 控股股权“双锁困境”与一致行动人/前十大股东变动校验
# ==============================================================================
sh_csl = D("681288695")       # 中国盐湖工业集团（直接）
sh_minmetals = D("428531081") # 中国五矿（直接，含2025增持248,093,348股）
sh_huixin = D("70751800")     # 青海汇信（中国盐湖100%全资子）
sh_icbc = D("406276871")      # 工银金融资产投资（一致行动人）

sh_mm_own = sh_csl + sh_minmetals + sh_huixin
sh_bloc = sh_mm_own + sh_icbc
pct_csl = sh_csl / total_shares * D("100")
pct_mm = sh_minmetals / total_shares * D("100")
pct_hx = sh_huixin / total_shares * D("100")
pct_icbc = sh_icbc / total_shares * D("100")
pct_mm_own = sh_mm_own / total_shares * D("100")
pct_bloc = sh_bloc / total_shares * D("100")

# 25% 一致行动自动解除线缺口 & 30% 全面要约触发线剩余空间
gap_to_25_shares = total_shares * D("0.25") - sh_mm_own
gap_to_25_pct = D("25") - pct_mm_own
headroom_to_30_shares = total_shares * D("0.30") - sh_bloc
headroom_to_30_pct = D("30") - pct_bloc

check_eq("五矿系自有合计持股数(股)", sh_mm_own, "1180571576", "0")
check_eq("五矿系自有合计持股比例(%)", Q4(pct_mm_own), "22.3104", "0.0001")
check_eq("五矿系距25%一致行动解除线缺口(万股)", Q2(gap_to_25_shares / D("1e4")), "14232.16", "0.01")
check_eq("五矿系距25%一致行动解除线缺口(pct)", Q4(gap_to_25_pct), "2.6896", "0.0001")
check_eq("控股一致行动阵营合计持股(股)", sh_bloc, "1586848447", "0")
check_eq("控股一致行动阵营持股比例(%)", Q4(pct_bloc), "29.9882", "0.0001")
check_eq("距30%全面要约线剩余股数(万股)", Q2(headroom_to_30_shares / D("1e4")), "62.33", "0.01")
check_eq("距30%全面要约线剩余比例(pct)", Q4(headroom_to_30_pct), "0.0118", "0.0001")

# 中国盐湖受让青海国投+芜湖信泽青总成本（20241231详式权益变动报告书 p.17, 19）
# 青海国投 630,548,292股 @ 19.9007元 = 12,548,360,239.36元；芜湖信泽青 50,740,403股同价折算约10.0977亿，合计681,288,695股
qhit_shares = D("630548292")
qhit_cost = D("12548360239.36")
wuhu_shares = D("50740403")
csl_acq_px = qhit_cost / qhit_shares
wuhu_cost_est = wuhu_shares * csl_acq_px
csl_total_acq_cost = qhit_cost + wuhu_cost_est
check_eq("中国盐湖协议受让加权每股作价(元/股)", Q4(csl_acq_px), "19.9007", "0.0001")
check_eq("中国盐湖受让681.29M股总对价测算(亿元)", Q2(csl_total_acq_cost / D("1e8")), "135.58", "0.01")
check_eq("现价较中国盐湖受让价浮盈比例(%)", Q2((p_1225 / csl_acq_px - D("1")) * D("100")), "18.44", "0.01")

# 股东结构动态变化（26Q1 -> 26Q3 -> 26-12-03）
hkscc_q1 = D("194933807")
hkscc_q3 = D("226994429")
hkscc_1203 = D("187321502")
shaanxi_q1 = D("266216924")
shaanxi_0409 = D("264578527")
shaanxi_1203 = D("146578731")
check_eq("北水10-12月减持比例(%)", Q2((hkscc_1203 / hkscc_q3 - D("1")) * D("100")), "-17.48", "0.01")
check_eq("陕西煤业04-09压线持股(%)", Q6 if False else Q4(shaanxi_0409 / total_shares * D("100")), "5.0000", "0.0001")
check_eq("陕西煤业年内较26Q1累计减持比例(%)", Q2((shaanxi_1203 / shaanxi_q1 - D("1")) * D("100")), "-44.94", "0.01")

# ==============================================================================
# 2. 中国盐湖“体外亏损”真相、青海汇信反转与五矿盐湖并购条款穿透
# ==============================================================================
# 中国盐湖 vs 盐湖股份 FY25 & 26H1（20260826关联公告 p.4；25AR；26H1）
csl_eq_25 = D("70570770100")
csl_rev_25 = D("21051426800")
csl_np_25 = D("5860813300")
yhgf_rev_25 = D("15501243782.06")
yhgf_np_25 = D("8946571340.18")
csl_ex_yhgf_25 = csl_np_25 - yhgf_np_25

csl_eq_26h1 = D("77618150600")
csl_rev_26h1 = D("16878695000")
csl_np_26h1 = D("7031183700")
yhgf_rev_26h1 = D("13052166200.79")
yhgf_np_26h1 = D("7250130115.73")
csl_ex_yhgf_26h1 = csl_np_26h1 - yhgf_np_26h1

# 青海汇信财务数据（20260826关联公告 p.5）
hx_eq_25 = D("-1786522600")
hx_rev_25 = D("7175372800")
hx_np_25 = D("448957500")
hx_eq_26h1 = D("-1253115100")
hx_rev_26h1 = D("4687138000")
hx_np_26h1 = D("512639100")
hx_eq_chg_h1 = hx_eq_26h1 - hx_eq_25

check_eq("中国盐湖25FY净利减盐湖股份差额(亿元)", Q2(csl_ex_yhgf_25 / D("1e8")), "-30.86", "0.01")
check_eq("中国盐湖26H1净利减盐湖股份差额(亿元)", Q2(csl_ex_yhgf_26h1 / D("1e8")), "-2.19", "0.01")
check_eq("青海汇信26H1净资产修复额(亿元)", Q2(hx_eq_chg_h1 / D("1e8")), "5.33", "0.01")
check_eq("青海汇信26H1净利率(%)", Q2(hx_np_26h1 / hx_rev_26h1 * D("100")), "10.94", "0.01")

# 五矿盐湖 51% 收购不对称业绩补偿与并购前分红（20251231公告 p.5–10）
wk_eq_24ye = D("6690194200")
wk_eq_2508 = D("2153680000")
wk_eq_drop = wk_eq_24ye - wk_eq_2508
wk_val_100 = D("9029730000")
wk_price_51 = D("4605162300")
wk_pb_2508 = wk_val_100 / wk_eq_2508
wk_commit_26 = D("668416800")
wk_commit_27 = D("691662500")
wk_commit_28 = D("744975000")
wk_commit_3yr = wk_commit_26 + wk_commit_27 + wk_commit_28
wk_max_comp_zero = wk_commit_3yr * D("0.51")   # 极端假设三年净利全归零，按1:1利润差额*51%最大补偿额
wk_max_comp_share = wk_max_comp_zero / wk_price_51 * D("100")
wk_np_26h1 = D("689000000")   # 26H1实绩6.89亿（26H1附注及立项底账）
wk_26h1_vs_yr_commit = wk_np_26h1 / wk_commit_26 * D("100")

check_eq("五矿盐湖并购前净资产削薄额(亿元)", Q2(wk_eq_drop / D("1e8")), "45.37", "0.01")
check_eq("五矿盐湖收购PB(相对25年8月末)", Q2(wk_pb_2508), "4.19", "0.01")
check_eq("五矿盐湖3年累计承诺净利(亿元)", Q2(wk_commit_3yr / D("1e8")), "21.05", "0.01")
check_eq("五矿盐湖极端归零1:1最大现金补偿(亿元)", Q2(wk_max_comp_zero / D("1e8")), "10.74", "0.01")
check_eq("极端最大补偿占交易对价比例(%)", Q2(wk_max_comp_share), "23.31", "0.01")
check_eq("五矿盐湖26H1实际净利完成全年承诺(%)", Q2(wk_26h1_vs_yr_commit), "103.08", "0.01")

# 2026H1关联资金往来汇总表（单位：万元）
rpt_h1_open = D("14848.33")
rpt_h1_add = D("21430.17")
rpt_h1_repay = D("25993.29")
rpt_h1_close = D("10285.21")
check_eq("26H1控股关联经营往来余额闭合(万元)", rpt_h1_open + rpt_h1_add - rpt_h1_repay, rpt_h1_close, "0.01")
check_eq("26H1控股关联经营往来压降幅度(%)", Q2((rpt_h1_close / rpt_h1_open - D("1")) * D("100")), "-30.73", "0.01")
telimei_qh_26h1 = D("12180.42")
telimei_ah_26h1 = D("7456.20")
check_eq("特立镁体系内部往来余额合计(亿元)", Q2((telimei_qh_26h1 + telimei_ah_26h1) / D("1e4")), "1.96", "0.01")

# ==============================================================================
# 3. 五矿集团财务公司 4 期纵贯审计 & 矩阵 4A
# ==============================================================================
fc_periods = [
    {"p": "24YE", "assets": D("502.04"), "liab": D("440.96"), "eq": D("61.08"), "dar": D("87.83"),
     "rev": D("4.99"), "np": D("2.94"), "car": D("18.37"), "liq": D("54.20"), "ldr": D("56.36"),
     "inv_cap": D("42.31"), "yhgf_dep": D("0.00"), "yhgf_bill": D("0.00"),
     "sh_cap": D("32.375"), "sh_loan": D("78.00")},
    {"p": "25H1", "assets": D("503.01"), "liab": D("441.10"), "eq": D("61.90"), "dar": D("87.69"),
     "rev": D("2.03"), "np": D("0.83"), "car": D("18.77"), "liq": D("60.25"), "ldr": D("52.15"),
     "inv_cap": D("67.62"), "yhgf_dep": D("80.02"), "yhgf_bill": D("5.59"),
     "sh_cap": D("32.375"), "sh_loan": D("69.00")},
    {"p": "25YE", "assets": D("624.16"), "liab": D("564.02"), "eq": D("60.13"), "dar": D("90.37"),
     "rev": D("4.49"), "np": D("1.70"), "car": D("15.69"), "liq": D("46.98"), "ldr": D("49.60"),
     "inv_cap": D("67.73"), "yhgf_dep": D("180.06"), "yhgf_bill": D("7.65"),
     "sh_cap": D("47.175"), "sh_loan": D("45.00")},
    {"p": "26H1", "assets": D("726.73"), "liab": D("665.57"), "eq": D("61.16"), "dar": D("91.58"),
     "rev": D("2.67"), "np": D("0.98"), "car": D("13.95"), "liq": D("39.53"), "ldr": D("48.71"),
     "inv_cap": D("65.85"), "yhgf_dep": D("205.17"), "yhgf_bill": D("21.04"),
     "sh_cap": D("47.175"), "sh_loan": D("55.00")},
]

# 校验盐湖存款对财务公司增量资产与负债的支撑比
fc_asset_gain = fc_periods[3]["assets"] - fc_periods[0]["assets"]
fc_liab_gain = fc_periods[3]["liab"] - fc_periods[0]["liab"]
yhgf_dep_share_liab_26h1 = fc_periods[3]["yhgf_dep"] / fc_periods[3]["liab"] * D("100")
yhgf_dep_share_asset_gain = fc_periods[3]["yhgf_dep"] / fc_asset_gain * D("100")
yhgf_dep_share_liab_gain = fc_periods[3]["yhgf_dep"] / fc_liab_gain * D("100")
sh_loan_to_cap_24 = fc_periods[0]["sh_loan"] / fc_periods[0]["sh_cap"] * D("100")
sh_loan_to_cap_26h1 = fc_periods[3]["sh_loan"] / fc_periods[3]["sh_cap"] * D("100")

check_eq("24YE-26H1财务公司总资产增量(亿元)", Q2(fc_asset_gain), "224.69", "0.01")
check_eq("26H1盐湖存款占财务公司总负债(%)", Q2(yhgf_dep_share_liab_26h1), "30.83", "0.01")
check_eq("26H1盐湖存款占财务公司24YE以来总资产增量(%)", Q2(yhgf_dep_share_asset_gain), "91.31", "0.01")
check_eq("26H1盐湖存款占财务公司24YE以来总负债增量(%)", Q2(yhgf_dep_share_liab_gain), "91.34", "0.01")
check_eq("24YE五矿股份贷款占其出资额(%)", Q2(sh_loan_to_cap_24), "240.93", "0.01")
check_eq("26H1五矿股份贷款占其出资额(%)", Q2(sh_loan_to_cap_26h1), "116.59", "0.01")

# 存款收益率估算检验（25YE 0.90亿；26H1 1.1312亿）
finco_int_26h1 = D("113119275.06")
finco_avg_26h1 = (D("180.06") + D("205.17")) / D("2") * D("1e8")  # 期初期末均值 192.615亿
finco_yield_avg_26h1 = finco_int_26h1 * D("2") / finco_avg_26h1 * D("100")
finco_yield_end_26h1 = finco_int_26h1 * D("2") / finco_dep_26h1 * D("100")
check_eq("26H1财务公司期初期末均额(亿元)", Q2(finco_avg_26h1 / D("1e8")), "192.62", "0.01")
check_eq("26H1财务公司存款年化收益率(按均额%)", Q2(finco_yield_avg_26h1), "1.17", "0.01")
check_eq("26H1财务公司存款年化收益率(按期末%)", Q2(finco_yield_end_26h1), "1.10", "0.01")

# 矩阵 4A-1：财务公司存款规模 × 利差损失 -> 年化税后归母利润漏损 & 10× 资本化折价
m4a_deps = [D("150"), D("205.17"), D("230"), D("280")]
m4a_bps = [D("50"), D("100"), D("150"), D("200")]
matrix_4a_spread = []
for dep in m4a_deps:
    row = {"deposit_yi": str(dep), "cells": []}
    for bps in m4a_bps:
        after_tax_drag_yi = dep * (bps / D("10000")) * D("0.85")
        cap_drag_10x_yi = after_tax_drag_yi * D("10")
        per_share_drag = cap_drag_10x_yi * D("1e8") / total_shares
        row["cells"].append({
            "spread_bps": str(bps),
            "after_tax_drag_yi": str(Q2(after_tax_drag_yi)),
            "cap_drag_10x_yi": str(Q2(cap_drag_10x_yi)),
            "per_share_drag_yuan": str(Q2(per_share_drag)),
        })
    matrix_4a_spread.append(row)

# 验算矩阵4A典型格：205.17亿 × 100bps -> 税后 1.74亿，10×折价 17.44亿（0.33元/股）
check_eq("矩阵4A_205.17亿_100bps税后漏损(亿)", matrix_4a_spread[1]["cells"][1]["after_tax_drag_yi"], "1.74", "0.01")
check_eq("矩阵4A_205.17亿_100bps_10x折价(亿)", matrix_4a_spread[1]["cells"][1]["cap_drag_10x_yi"], "17.44", "0.01")
check_eq("矩阵4A_230亿_150bps税后漏损(亿)", matrix_4a_spread[2]["cells"][2]["after_tax_drag_yi"], "2.93", "0.01")

# 矩阵 4A-2：财务公司 205.17 亿存量资金池直接估值折扣敏感性（锚定 Tier IIIa = 356.15 亿）
haircut_pcts = [D("0"), D("10"), D("20"), D("30"), D("50"), D("100")]
matrix_4a_haircut = []
for h in haircut_pcts:
    hc_yi = D("205.17") * h / D("100")
    adj_nc_yi = nc_tier3a_rev_yi - hc_yi
    per_sh_hc = hc_yi * D("1e8") / total_shares
    pct_mv_hc = hc_yi / mv_1225_yi * D("100")
    matrix_4a_haircut.append({
        "haircut_pct": str(h),
        "haircut_yi": str(Q2(hc_yi)),
        "adj_nc_t3a_yi": str(Q2(adj_nc_yi)),
        "per_share_impact_yuan": str(Q2(per_sh_hc)),
        "pct_of_mv": str(Q2(pct_mv_hc)),
    })

check_eq("矩阵4A折扣20%_折减额(亿)", matrix_4a_haircut[2]["haircut_yi"], "41.03", "0.01")
check_eq("矩阵4A折扣30%_调整后净现金(亿)", matrix_4a_haircut[3]["adj_nc_t3a_yi"], "294.60", "0.01")
check_eq("矩阵4A折扣100%等于TierIIIb(亿)", matrix_4a_haircut[5]["adj_nc_t3a_yi"], "150.98", "0.01")

# ==============================================================================
# 4. 八场股东大会中小股东投票精准反叛时间轴校验
# ==============================================================================
votes_raw = [
    # (日期, 会议, 议案, 同意, 反对, 弃权, 公告披露反对率%)
    ("2024-05-08", "2023年度股东大会", "2023年度拟不进行利润分配", D("787227288"), D("1488300"), D("19050"), "0.1887"),
    ("2024-05-08", "2023年度股东大会", "修订《关联交易管理办法》", D("723110801"), D("65609837"), D("14000"), "8.3184"),
    ("2025-04-24", "2024年度股东大会", "2024年度拟不进行利润分配", D("867130664"), D("119771746"), D("24838532"), "11.8382"),
    ("2025-04-24", "2024年度股东大会", "签署《五矿财务公司金融服务协议》", D("813089481"), D("178019694"), D("20631767"), "17.5954"),
    ("2025-08-29", "2025第二次临时股东会", "修订《公司章程》", D("212959362"), D("85784838"), D("74933198"), "22.9569"),
    ("2025-08-29", "2025第二次临时股东会", "制定《总部利润分配管理办法》", D("357971667"), D("15094231"), D("611500"), "4.0394"),
    ("2025-08-29", "2025第二次临时股东会", "增加2025年日常关联交易额度", D("330308146"), D("42335452"), D("1033800"), "11.3294"),
    ("2025-12-31", "2025第三次临时股东会", "补选第九届非独立董事", D("413645835"), D("2181294"), D("361309"), "0.5241"),
    ("2026-01-17", "2026第一次临时股东会", "现金收购五矿盐湖51%股权", D("581671236"), D("1403901"), D("122300"), "0.2407"),
    ("2026-05-23", "2025年度股东会", "2025年度拟不进行利润分配", D("622262568"), D("18582239"), D("3186962"), "2.8853"),
    ("2026-05-23", "2025年度股东会", "补充五矿财务公司协议(提额至230亿)", D("506809458"), D("135654899"), D("1567412"), "21.0634"),
    ("2026-09-11", "2026第二次临时股东会", "选举第九届非独立董事", D("332239244"), D("36878201"), D("405316"), "9.9800"),
    ("2026-09-11", "2026第二次临时股东会", "修订《关联交易管理办法》", D("232516567"), D("134908289"), D("2097905"), "36.5088"),
    ("2026-12-12", "2026第三次临时股东会", "回购股份目的(15-20亿注销)", D("409590476"), D("1940190"), D("152177"), "0.4713"),
]

votes_parsed = []
for dt, mtg, prop, y, n, a, exp_opp in votes_raw:
    tot = y + n + a
    agree_pct = y / tot * D("100")
    opp_pct = n / tot * D("100")
    not_for_pct = (n + a) / tot * D("100")
    check_eq(f"股东会[{dt}_{prop[:8]}]反对率(%)", Q4(opp_pct), exp_opp, "0.0001")
    votes_parsed.append({
        "date": dt, "meeting": mtg, "proposal": prop,
        "minority_total_shares": str(tot),
        "agree_pct": str(Q4(agree_pct)),
        "oppose_pct": str(Q4(opp_pct)),
        "not_for_pct": str(Q4(not_for_pct)),
    })

check_eq("2026二临修订关联交易办法中小不赞成率(%)", votes_parsed[12]["not_for_pct"], "37.0765", "0.0001")
check_eq("2025二临修订章程中小不赞成率(%)", votes_parsed[4]["not_for_pct"], "43.0098", "0.0001")

# ==============================================================================
# 5. 资本配置博弈Ⅰ：回购注销与 29.99%/25% 双红线矩阵 4B
# ==============================================================================
# 上轮（2025-01-06完成）回购注销 64,679,497 股（1,499,184,360.49 元）+ 破产专户 76,624,634 股
prev_buyback_amt = D("1499184360.49")
prev_buyback_sh = D("64679497")
prev_bankrupt_sh = D("76624634")
prev_total_cancel = prev_buyback_sh + prev_bankrupt_sh
check_eq("2025-01注销总股数(股)", prev_total_cancel, "141304131", "0")
check_eq("2025-01回购注销成交均价(元/股)", Q2(prev_buyback_amt / prev_buyback_sh), "23.18", "0.01")

# 本轮（2026-12-23回购报告书）：15–20亿元，上限33.66元/股
cap_px = D("33.66")
check_eq("本轮15亿按上限33.66元回购股数(股)", Q0(D("15e8") / cap_px), "44563280", "1")
check_eq("本轮20亿按上限33.66元回购股数(股)", Q0(D("20e8") / cap_px), "59417706", "1")
check_eq("本轮15-20亿占TierII净现金比例下限(%)", Q2(D("15") / nc_tier2_yi * D("100")), "3.89", "0.01")
check_eq("本轮15-20亿占TierII净现金比例上限(%)", Q2(D("20") / nc_tier2_yi * D("100")), "5.19", "0.01")

# 矩阵 4B：回购规模 × 均价情景 -> 股本缩减、EPS 增厚与控制权比例变动
m4b_amts = [D("15"), D("17.5"), D("20"), D("50")]   # 亿元（50亿为假设大额回购压测）
m4b_pxs = [D("21.00"), D("23.57"), D("28.00"), D("33.66")]
matrix_4b_buyback = []
for amt in m4b_amts:
    row = {"buyback_yi": str(amt), "cells": []}
    for px in m4b_pxs:
        sh_rep = amt * D("1e8") / px
        new_tot = total_shares - sh_rep
        shrink_pct = sh_rep / total_shares * D("100")
        eps_acc_pct = (total_shares / new_tot - D("1")) * D("100")
        new_bloc_pct = sh_bloc / new_tot * D("100")
        new_own_pct = sh_mm_own / new_tot * D("100")
        row["cells"].append({
            "avg_px": str(px),
            "rep_wan_shares": str(Q2(sh_rep / D("1e4"))),
            "shrink_pct": str(Q2(shrink_pct)),
            "eps_accretion_pct": str(Q2(eps_acc_pct)),
            "post_bloc_pct": str(Q4(new_bloc_pct)),
            "breach_30pct": bool(new_bloc_pct > D("30")),
            "post_mm_own_pct": str(Q4(new_own_pct)),
            "reach_25pct": bool(new_own_pct >= D("25")),
        })
    matrix_4b_buyback.append(row)

# 关键格校验
check_eq("矩阵4B_15亿_33.66元被动一致行动持股(%)", matrix_4b_buyback[0]["cells"][3]["post_bloc_pct"], "30.2429", "0.0001")
check_eq("矩阵4B_20亿_23.57元回购股数(万股)", matrix_4b_buyback[2]["cells"][1]["rep_wan_shares"], "8485.36", "0.01")
check_eq("矩阵4B_20亿_23.57元缩股比例(%)", matrix_4b_buyback[2]["cells"][1]["shrink_pct"], "1.60", "0.01")
check_eq("矩阵4B_20亿_23.57元被动一致行动持股(%)", matrix_4b_buyback[2]["cells"][1]["post_bloc_pct"], "30.4770", "0.0001")
check_eq("矩阵4B_20亿_23.57元五矿系自有持股(%)", matrix_4b_buyback[2]["cells"][1]["post_mm_own_pct"], "22.6741", "0.0001")
check_eq("矩阵4B_50亿_23.57元被动一致行动持股(%)", matrix_4b_buyback[3]["cells"][1]["post_bloc_pct"], "31.2406", "0.0001")
check_true("15-20亿回购在全部价格区间均触发一致行动阵营被动越30%红线",
           all(c["breach_30pct"] for r in matrix_4b_buyback[:3] for c in r["cells"]))
check_true("即使假设50亿回购，五矿系自有持股仍不足25%一致行动解除线",
           all(not c["reach_25pct"] for r in matrix_4b_buyback for c in r["cells"]))

# ==============================================================================
# 6. 资本配置博弈Ⅱ：金属镁中试、五矿科创基金与 Kill Q3 压测（矩阵 4C）
# ==============================================================================
mg_total_cap = D("49807")      # 万元
mg_cash_pool = D("40250")      # 万元（34,991基建 + 5,259试验运行）
mg_self_pool = D("9557")       # 万元（人工差旅）
mg_yhgf_cash = D("29037")      # 万元
mg_csl_cash = D("5824")        # 万元
mg_hx_cash = D("5389")         # 万元
mg_yhgf_self = D("977")        # 万元
mg_yhgf_all = mg_yhgf_cash + mg_yhgf_self

eq_25_orig_yi = D("449.59")    # 25AR经审计归母净资产（44,958,726,465.24元）
eq_25_rest_yi = D("462.75")    # 26H1/Q3重述期初归母净资产

check_eq("金属镁中试总投资闭合(万元)", mg_cash_pool + mg_self_pool, mg_total_cap, "0")
check_eq("金属镁中试现金池闭合(万元)", mg_yhgf_cash + mg_csl_cash + mg_hx_cash, mg_cash_pool, "0")
check_eq("盐湖占现金池出资比例(%)", Q2(mg_yhgf_cash / mg_cash_pool * D("100")), "72.14", "0.01")
check_eq("盐湖总出资占全项目总投入比例(%)", Q2(mg_yhgf_all / mg_total_cap * D("100")), "60.26", "0.01")
check_eq("金属镁中试关联交易占25YE原归母净资产(%)", Q2(mg_yhgf_all / D("1e4") / eq_25_orig_yi * D("100")), "0.67", "0.01")
check_eq("金属镁中试关联交易占25YE重述归母净资产(%)", Q2(mg_yhgf_all / D("1e4") / eq_25_rest_yi * D("100")), "0.65", "0.01")

# 五矿科创基金（20261215公告）：30亿规模，盐湖2亿(6.6667%)，五矿系(不含盐湖)18亿(60%)
fund_total_yi = D("30")
fund_yhgf_yi = D("2")
fund_mm_ex_yhgf_yi = D("18")
fund_guoxin_yi = D("9")
fund_dc_yi = D("1")
check_eq("五矿科创基金出资结构闭合(亿元)",
         fund_yhgf_yi + fund_mm_ex_yhgf_yi + fund_guoxin_yi + fund_dc_yi, fund_total_yi, "0")
check_eq("盐湖占科创基金25YE原归母净资产比例(%)", Q2(fund_yhgf_yi / eq_25_orig_yi * D("100")), "0.44", "0.01")
# 管理费估算（8年投资期*1.6% + 5年退出期*1.0%，按认缴/实缴基准上限测算；1年延长期0%）
fund_fee_rate_cum = D("8") * D("0.016") + D("5") * D("0.010")
fund_fee_yhgf_max_wan = fund_yhgf_yi * D("1e4") * fund_fee_rate_cum
fund_fee_total_max_yi = fund_total_yi * fund_fee_rate_cum
check_eq("科创基金13年累计基准管理费率上限(%)", Q2(fund_fee_rate_cum * D("100")), "17.80", "0.01")
check_eq("盐湖2亿对应13年管理费上限(万元)", Q2(fund_fee_yhgf_max_wan), "3560.00", "0.01")
check_eq("30亿基金总盘子13年管理费上限(亿元)", Q2(fund_fee_total_max_yi), "5.34", "0.01")
# 两者合计仅占 Tier II 净现金比例
mag_plus_fund_yi = mg_yhgf_all / D("1e4") + fund_yhgf_yi
check_eq("中试+科创基金合计占TierII净现金比例(%)", Q2(mag_plus_fund_yi / nc_tier2_yi * D("100")), "1.30", "0.01")

# 矩阵 4C：金属镁后续产业化升级规模 × 资本回报情景（锚定 WACC = 8.0%）
# NPV 计算：全额报废 -> -100% Capex；持续运营情景按 NPV = Capex * (ROIC / 8% - 1)
m4c_capex = [D("3.00"), D("30"), D("80"), D("150")]
m4c_roics = [
    ("全额沉没报废", None, D("-1.00")),
    ("低效微利(ROIC 2%)", D("0.02"), D("-0.75")),
    ("低于资本成本(ROIC 5%)", D("0.05"), D("-0.375")),
    ("达标商业化(ROIC 12%)", D("0.12"), D("0.50")),
]
matrix_4c_magnesium = []
for cap in m4c_capex:
    pct_t3b = cap / nc_tier3b_rev_yi * D("100")
    yrs_fcfe = cap / fcfe_9m26_ann_yi
    row = {
        "capex_yi": str(cap),
        "pct_of_tier3b_nc": str(Q2(pct_t3b)),
        "years_of_ann_fcfe": str(Q2(yrs_fcfe)),
        "cells": [],
    }
    for label, roic, mult in m4c_roics:
        if roic is not None:
            calc_mult = roic / D("0.08") - D("1")
            check_eq(f"矩阵4C_{label}乘数校验", calc_mult, mult, "0")
        npv_yi = cap * mult
        per_sh_npv = npv_yi * D("1e8") / total_shares
        row["cells"].append({
            "scenario": label,
            "npv_yi": str(Q2(npv_yi)),
            "per_share_yuan": str(Q2(per_sh_npv)),
        })
    matrix_4c_magnesium.append(row)

check_eq("矩阵4C_3亿全额报废每股影响(元/股)", matrix_4c_magnesium[0]["cells"][0]["per_share_yuan"], "-0.06", "0.01")
check_eq("矩阵4C_80亿占独立净现金比例(%)", matrix_4c_magnesium[2]["pct_of_tier3b_nc"], "52.99", "0.01")
check_eq("矩阵4C_80亿低效ROIC2%NPV毁灭(亿元)", matrix_4c_magnesium[2]["cells"][1]["npv_yi"], "-60.00", "0.01")
check_eq("矩阵4C_150亿占独立净现金比例(%)", matrix_4c_magnesium[3]["pct_of_tier3b_nc"], "99.35", "0.01")
check_eq("矩阵4C_150亿占用年化TrueFCFE(年)", matrix_4c_magnesium[3]["years_of_ann_fcfe"], "1.50", "0.01")
check_eq("矩阵4C_150亿全额沉没每股毁灭(元/股)", matrix_4c_magnesium[3]["cells"][0]["per_share_yuan"], "-2.83", "0.01")

# ==============================================================================
# 7. 汇总输出 JSON 与断言统计
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = [c for c in checks if not c["ok"]]
print(f"Total checks: {len(checks)}, Passed: {passed}, Failed: {len(failed)}")
if failed:
    for f in failed:
        print("FAILED:", f)
    raise SystemExit(1)

out_obj = {
    "meta": {
        "company": "盐湖股份 (000792.SZ)",
        "chapter": "第4章：央企治理结构、五矿财务公司资金池与资本配置博弈（含 Kill Q2–Q3）",
        "freeze_date_a": "2026-12-25",
        "freeze_date_hk_us": "2026-12-24",
        "report_date": "2026-12-27",
        "fx_hkd_cny": "0.85545",
        "fx_usd_cny": "6.7040",
        "total_checks": len(checks),
        "passed": passed,
        "failed_count": len(failed),
    },
    "frozen_baseline": {
        "close_1225": str(p_1225),
        "mv_1225_yi": str(mv_1225_yi),
        "nc_tier2_yi": str(nc_tier2_yi),
        "nc_tier3a_rev_yi": str(nc_tier3a_rev_yi),
        "nc_tier3b_rev_yi": str(nc_tier3b_rev_yi),
        "ex_cash_mv_yi": str(ex_cash_mv_yi),
        "ev_t2_yi": str(ev_t2_yi),
    },
    "control_and_double_lock": {
        "mm_own_shares": str(sh_mm_own),
        "mm_own_pct": str(Q4(pct_mm_own)),
        "gap_to_25pct_wan_shares": str(Q2(gap_to_25_shares / D("1e4"))),
        "gap_to_25pct_pct": str(Q4(gap_to_25_pct)),
        "bloc_shares": str(sh_bloc),
        "bloc_pct": str(Q4(pct_bloc)),
        "headroom_to_30pct_wan_shares": str(Q2(headroom_to_30_shares / D("1e4"))),
        "headroom_to_30pct_pct": str(Q4(headroom_to_30_pct)),
        "csl_acq_px": str(Q4(csl_acq_px)),
        "csl_total_acq_cost_yi": str(Q2(csl_total_acq_cost / D("1e8"))),
        "hkscc_q3_to_1203_pct": str(Q2((hkscc_1203 / hkscc_q3 - D("1")) * D("100"))),
        "shaanxi_q1_to_1203_pct": str(Q2((shaanxi_1203 / shaanxi_q1 - D("1")) * D("100"))),
    },
    "outside_assets_and_wk_salt_lake": {
        "csl_ex_yhgf_25_yi": str(Q2(csl_ex_yhgf_25 / D("1e8"))),
        "csl_ex_yhgf_26h1_yi": str(Q2(csl_ex_yhgf_26h1 / D("1e8"))),
        "hx_eq_25_yi": str(Q2(hx_eq_25 / D("1e8"))),
        "hx_eq_26h1_yi": str(Q2(hx_eq_26h1 / D("1e8"))),
        "hx_np_25_yi": str(Q2(hx_np_25 / D("1e8"))),
        "hx_np_26h1_yi": str(Q2(hx_np_26h1 / D("1e8"))),
        "wk_eq_drop_yi": str(Q2(wk_eq_drop / D("1e8"))),
        "wk_pb_2508": str(Q2(wk_pb_2508)),
        "wk_max_comp_zero_yi": str(Q2(wk_max_comp_zero / D("1e8"))),
        "wk_max_comp_share_pct": str(Q2(wk_max_comp_share)),
        "wk_26h1_vs_yr_commit_pct": str(Q2(wk_26h1_vs_yr_commit)),
        "rpt_h1_close_wan": str(rpt_h1_close),
        "rpt_h1_drop_pct": str(Q2((rpt_h1_close / rpt_h1_open - D("1")) * D("100"))),
    },
    "finance_company_audit": {
        "periods": [{k: str(v) for k, v in row.items()} for row in fc_periods],
        "yhgf_dep_share_liab_26h1_pct": str(Q2(yhgf_dep_share_liab_26h1)),
        "yhgf_dep_share_asset_gain_pct": str(Q2(yhgf_dep_share_asset_gain)),
        "finco_yield_avg_26h1_pct": str(Q2(finco_yield_avg_26h1)),
        "finco_yield_end_26h1_pct": str(Q2(finco_yield_end_26h1)),
        "sh_loan_to_cap_26h1_pct": str(Q2(sh_loan_to_cap_26h1)),
    },
    "minority_voting_timeline": votes_parsed,
    "capital_allocation": {
        "prev_buyback_avg_px": str(Q2(prev_buyback_amt / prev_buyback_sh)),
        "mg_yhgf_cash_pct": str(Q2(mg_yhgf_cash / mg_cash_pool * D("100"))),
        "mg_yhgf_tot_pct": str(Q2(mg_yhgf_all / mg_total_cap * D("100"))),
        "fund_yhgf_fee_max_wan": str(Q2(fund_fee_yhgf_max_wan)),
        "mag_plus_fund_pct_tier2_nc": str(Q2(mag_plus_fund_yi / nc_tier2_yi * D("100"))),
    },
    "matrices": {
        "matrix_4a_spread_leakage": matrix_4a_spread,
        "matrix_4a_haircut": matrix_4a_haircut,
        "matrix_4b_buyback": matrix_4b_buyback,
        "matrix_4c_magnesium_capex": matrix_4c_magnesium,
    },
    "checks": checks,
}

out_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "盐湖股份_第四章央企治理财务公司与资本配置博弈复算_20261227.json",
)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out_obj, f, ensure_ascii=False, indent=2)
print("Saved JSON:", out_path)
