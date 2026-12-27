# -*- coding: utf-8 -*-
"""
盐湖股份（000792.SZ）立项投研计划自动化复算与口径校验脚本
冻结行情基准日：2026-12-25（纯A股，与纯内地标的一致；附12-24收盘对比及12-24港美股同业）
编制日期：2026-12-27
精度：decimal.Decimal(prec=28)
数据来源：巨潮资讯网（CNINFO）深交所官方披露公告及定期报告原件、公开市场行情快照
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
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
# 1. 行情基准日（2026-12-25）、股本注销演进、控股边界与回购测算
# ==============================================================================
p_1225 = D("23.570")
p_1224 = D("23.630")
p_52w_low = D("20.840")      # 2026-11-20 盘中低点
p_52w_high = D("41.600")     # 2026-04-30 盘中高点
p_close_low = D("21.040")    # 2026-11-20 收盘低点
p_close_high = D("40.400")   # 2026-05-06 收盘高点

drawdown_pct = (p_1225 / p_52w_high - D("1")) * D("100")
rebound_pct = (p_1225 / p_52w_low - D("1")) * D("100")
check_eq("自52周高点回撤(%)", Q2(drawdown_pct), "-43.34", "0.01")
check_eq("自52周低点反弹(%)", Q2(rebound_pct), "13.10", "0.01")

# 股本注销校验（2025-01-06注销完成）
sh_pre = D("5432876672")
sh_cancel_bb = D("64679497")     # 2022-2023回购，耗资1,499,184,360.49元（17.23-25.13元/股）
sh_cancel_bk = D("76624634")     # 破产企业财产处置专用账户注销
sh_cancel_tot = sh_cancel_bb + sh_cancel_bk
sh_total = D("5291572541")
check_eq("2025-01-06累计注销股数", sh_cancel_tot, "141304131", "0")
check_eq("注销后最新总股本", sh_pre - sh_cancel_tot, sh_total, "0")
check_eq("注销占原股本比例(%)", Q2(sh_cancel_tot / sh_pre * D("100")), "2.60", "0.01")
bb_23_cost = D("1499184360.49")
bb_23_avg = bb_23_cost / sh_cancel_bb
check_eq("2022-23回购均价(元/股)", Q2(bb_23_avg), "23.18", "0.01")

# 总市值（亿元）
mv_yuan = sh_total * p_1225
mv_yi = mv_yuan / D("1e8")
mv_1224_yi = sh_total * p_1224 / D("1e8")
check_eq("2026-12-25总市值(亿元)", Q2(mv_yi), "1247.22", "0.01")
check_eq("2026-12-24总市值(亿元)", Q2(mv_1224_yi), "1250.40", "0.01")

# 股权结构与控股一致行动人29.99%卡线（2026-12-03回购登记日，临股登记）
sh_csl = D("681288695")       # 中国盐湖工业集团 12.87%（53%五矿 + 29.5047%青海国投 + 17.4953%青海国资委）
sh_minmetals = D("428531081") # 中国五矿集团 8.10%（含2025-05-20至08-06增持248,093,348股）
sh_icbc = D("406276871")      # 工银金融资产投资 7.68%（2025-01-09签署一致行动协议）
sh_huixin = D("70751800")     # 青海汇信 1.34%（中国盐湖全资子公司）
sh_ctrl_bloc = sh_csl + sh_minmetals + sh_icbc + sh_huixin
ctrl_pct = sh_ctrl_bloc / sh_total * D("100")
check_eq("控股一致行动人合计股数", sh_ctrl_bloc, "1586848447", "0")
check_eq("控股一致行动人持股比例(%)", Q4(ctrl_pct), "29.9882", "0.0001")
check_eq("控股比例(两位小数%)", Q2(ctrl_pct), "29.99", "0.01")

# 距离30%要约收购触发红线的空间
sh_30pct_line = sh_total * D("0.30")
headroom_30pct = sh_30pct_line - sh_ctrl_bloc
check_true("距30%要约触发红线不足100万股", D("0") < headroom_30pct < D("1000000"), f"余量={Q2(headroom_30pct)}股")

# 中国盐湖股权加总校验
check_eq("中国盐湖集团股东出资占比之和(%)", D("53.0000") + D("29.5047") + D("17.4953"), "100.0000", "0")

# 其他前十大股东变动（2026-12-03 vs 2026-09-30）
sh_sinochem = D("311220951")  # 中国中化股份 5.88%（2026-02-11过户自中化集团）
sh_hkscc_1203 = D("187321502")# 香港中央结算 3.54%（26Q3: 226,994,429; 26Q4单季前两月减持39.67M股）
sh_hkscc_0930 = D("226994429")
hkscc_chg = (sh_hkscc_1203 - sh_hkscc_0930) / sh_hkscc_0930 * D("100")
check_eq("北水10-12月减持比例(%)", Q2(hkscc_chg), "-17.48", "0.01")

sh_shaancoal_0930 = D("146578731")
sh_shaancoal_25ye = D("266216928")  # Wait: from 26Q1 top 10 (~5.03% = 266.22M)
check_eq("陕西煤业2026-04-09减持后占比(%)", Q4((D("266216928") - D("1638397")) / sh_total * D("100")), "4.9999", "0.0002")

# 2026-12-23 回购方案（15-20亿元，上限33.66元/股，注销）
bb_min_yi = D("15")
bb_max_yi = D("20")
bb_cap = D("33.66")
bb_sh_min_at_cap = bb_min_yi * D("1e8") / bb_cap
bb_sh_max_at_cap = bb_max_yi * D("1e8") / bb_cap
check_eq("上限33.66元对应15亿回购股数(万股)", Q2(bb_sh_min_at_cap / D("1e4")), "4456.33", "0.01")
check_eq("上限33.66元对应20亿回购股数(万股)", Q2(bb_sh_max_at_cap / D("1e4")), "5941.77", "0.01")
check_eq("上限回购占总股本比例下限(%)", Q2(bb_sh_min_at_cap / sh_total * D("100")), "0.84", "0.01")
check_eq("上限回购占总股本比例上限(%)", Q2(bb_sh_max_at_cap / sh_total * D("100")), "1.12", "0.01")

bb_sh_min_at_px = bb_min_yi * D("1e8") / p_1225
bb_sh_max_at_px = bb_max_yi * D("1e8") / p_1225
check_eq("现价23.57元对应15亿回购股数(万股)", Q2(bb_sh_min_at_px / D("1e4")), "6364.02", "0.01")
check_eq("现价23.57元对应20亿回购股数(万股)", Q2(bb_sh_max_at_px / D("1e4")), "8485.36", "0.01")
check_eq("现价回购占总股本下限(%)", Q2(bb_sh_min_at_px / sh_total * D("100")), "1.20", "0.01")
check_eq("现价回购占总股本上限(%)", Q2(bb_sh_max_at_px / sh_total * D("100")), "1.60", "0.01")
# 注销若大股东不减持，20亿@现价后控股比例将被动突破30%
ctrl_post_bb20_px = sh_ctrl_bloc / (sh_total - bb_sh_max_at_px) * D("100")
check_true("20亿全额@现价注销将推升控股比例至>30%触发要约豁免/边界核查", ctrl_post_bb20_px > D("30"), f"post_ctrl={Q2(ctrl_post_bb20_px)}%")

# ==============================================================================
# 2. 多期利润表（元）与四轨估值穿透（彻底拆穿 25Q4 DTA 一次性抵免失真）
# ==============================================================================
# 严格按官方原件分位录入（单位：元）
pnl_raw = {
    "FY23": {
        "rev": D("21578504361.18"), "cost": D("9484417497.98"), "tax_surch": D("1239469266.10"),
        "sales": D("143809088.80"), "admin": D("751939258.24"), "rd": D("131106432.74"),
        "fin": D("-181785870.71"), "int_exp": D("215380413.54"), "int_inc": D("397639030.07"),
        "inv": D("79739691.13"), "pbt": D("10646651087.34"), "tax": D("1280810813.28"),
        "net": D("9365840274.06"), "attr": D("7913614646.24"), "mi": D("1452225627.82"),
    },
    "FY24": {
        "rev": D("15134119500.89"), "cost": D("7285881897.03"), "tax_surch": D("1269366585.81"),
        "sales": D("140480573.16"), "admin": D("1045459223.54"), "rd": D("188933177.83"),
        "fin": D("-148225180.31"), "int_exp": D("134804465.53"), "int_inc": D("283682057.21"),
        "inv": D("301233987.02"), "pbt": D("5757273120.79"), "tax": D("843314352.90"),
        "net": D("4913958767.89"), "attr": D("4663116528.38"), "mi": D("250842239.51"),
    },
    "FY25_orig": {
        "rev": D("15501243782.06"), "cost": D("6532978193.36"), "tax_surch": D("984451023.51"),
        "sales": D("142177947.40"), "admin": D("954822761.06"), "rd": D("87227011.56"),
        "fin": D("-211737505.69"), "int_exp": D("20083429.94"), "int_inc": D("232137623.34"),
        "inv": D("226266479.84"), "pbt": D("7192441673.84"), "tax": D("-1754129666.34"),
        "net": D("8946571340.18"), "attr": D("8475535262.69"), "mi": D("471036077.49"),
    },
    "9M25_orig": {
        "rev": D("11110592457.36"), "cost": D("4535207060.96"), "tax_surch": D("702045130.11"),
        "sales": D("70895726.45"), "admin": D("500838610.38"), "rd": D("46262589.22"),
        "fin": D("-149015815.19"), "int_exp": D("7992359.30"), "int_inc": D("157440646.36"),
        "inv": D("175499418.52"), "pbt": D("5626552413.97"), "tax": D("790535776.90"),
        "net": D("4836016637.07"), "attr": D("4502770625.75"), "mi": D("333246011.32"),
        "deduct": D("4494028356.19"),
    },
    "9M25_rest": {
        "rev": D("11987704842.38"), "cost": D("4794111728.88"), "tax_surch": D("738831131.22"),
        "sales": D("78442910.91"), "admin": D("552132837.38"), "rd": D("79902949.01"),
        "fin": D("-173247135.36"), "int_exp": D("8102493.09"), "int_inc": D("192433902.27"),
        "inv": D("175499418.52"), "pbt": D("6051271488.79"), "tax": D("822353378.08"),
        "net": D("5228918110.71"), "attr": D("4703150377.31"), "mi": D("525767733.40"),
        "deduct": D("4658224922.49"),
    },
    "26H1_rest": {
        "rev": D("13052166200.79"), "cost": D("3734868640.64"), "tax_surch": D("830018877.62"),
        "sales": D("32149983.95"), "admin": D("334936442.63"), "rd": D("55419476.28"),
        "fin": D("-149187067.35"), "int_exp": D("10755513.66"), "int_inc": D("160688115.44"),
        "inv": D("257186201.97"), "pbt": D("8451538040.62"), "tax": D("1201407924.89"),
        "net": D("7250130115.73"), "attr": D("6168537120.45"), "mi": D("1081592995.28"),
    },
    "9M26_rest": {
        "rev": D("18985163342.45"), "cost": D("5194414282.66"), "tax_surch": D("1193803187.88"),
        "sales": D("48647429.77"), "admin": D("513028659.16"), "rd": D("104650235.60"),
        "fin": D("-236836515.31"), "int_exp": D("14357545.28"), "int_inc": D("252381117.49"),
        "inv": D("278747681.59"), "pbt": D("12426485304.48"), "tax": D("1959942590.97"),
        "net": D("10466542713.51"), "attr": D("8940273911.78"), "mi": D("1526268801.73"),
        "deduct": D("8774496395.75"),
    },
}

# 基本勾稽：净利润 = 归母 + 少数股东；PBT - 税 = 净利润
for k, r in pnl_raw.items():
    check_eq(f"{k}_PBT减税等于净利", r["pbt"] - r["tax"], r["net"], "0.02")
    check_eq(f"{k}_净利等于归母加少数", r["attr"] + r["mi"], r["net"], "0.02")

# 派生 25Q4(原) 与 26Q3单季
q4_25_orig = {f: pnl_raw["FY25_orig"][f] - pnl_raw["9M25_orig"][f] for f in pnl_raw["FY25_orig"]}
q3_26 = {f: pnl_raw["9M26_rest"][f] - pnl_raw["26H1_rest"][f] for f in pnl_raw["26H1_rest"]}

check_eq("26Q3单季营收核对三季报P2(亿元)", Q2(q3_26["rev"] / D("1e8")), "59.33", "0.01")
check_eq("26Q3单季营收与P2元级严格一致", q3_26["rev"], "5932997141.66", "0")
check_eq("26Q3单季归母净利与P2元级严格一致", q3_26["attr"], "2771736791.33", "0")
check_eq("25Q4(原)营收(亿元)", Q2(q4_25_orig["rev"] / D("1e8")), "43.91", "0.01")
check_eq("25Q4(原)PBT(亿元)", Q2(q4_25_orig["pbt"] / D("1e8")), "15.66", "0.01")
check_eq("25Q4(原)所得税费用(亿元)", Q2(q4_25_orig["tax"] / D("1e8")), "-25.45", "0.01")
check_eq("25Q4(原)归母净利(亿元)", Q2(q4_25_orig["attr"] / D("1e8")), "39.73", "0.01")
check_eq("25Q4(原)表观净利率(%)", Q2(q4_25_orig["net"] / q4_25_orig["rev"] * D("100")), "93.62", "0.01")
check_eq("25Q4(原)表观归母净利率(%)", Q2(q4_25_orig["attr"] / q4_25_orig["rev"] * D("100")), "90.48", "0.01")

# 25AR P.158 DTA确认验证
dta_credit_25ar = D("2896510995.01")  # 使用前期未确认递延所得税资产的可抵扣亏损影响
check_eq("FY25按15%法定税率应计税额(亿元)", Q2(pnl_raw["FY25_orig"]["pbt"] * D("0.15") / D("1e8")), "10.79", "0.01")
check_eq("FY25 DTA一次性亏损确认(亿元)", Q2(dta_credit_25ar / D("1e8")), "28.97", "0.01")

# 递延所得税资产9M26回冲校验
dta_25ye_rest = D("2788140565.91")
dta_26h1 = D("2088204384.18")
dta_26q3 = D("1586027951.36")
check_eq("9M26合并DTA较年初降幅(%)", Q2((dta_26q3 / dta_25ye_rest - D("1")) * D("100")), "-43.12", "0.01")
parent_dta_25ye = D("2666495366.19")
parent_dta_26h1 = D("1966991634.31")
parent_dta_drop_h1 = parent_dta_25ye - parent_dta_26h1
parent_dta_drop_9m = D("1210000000")   # 26Q3 P.6披露转回12.10亿元
parent_dta_drop_q3 = parent_dta_drop_9m - parent_dta_drop_h1
check_eq("26H1母公司DTA转回(亿元)", Q2(parent_dta_drop_h1 / D("1e8")), "7.00", "0.01")
check_eq("26Q3单季母公司DTA转回推算(亿元)", Q2(parent_dta_drop_q3 / D("1e8")), "5.10", "0.01")

# 四轨 TTM 估值复算
# 轨道A：法定拼接TTM（FY25原 - 9M25原 + 9M26重述）
ttm_a_rev = pnl_raw["FY25_orig"]["rev"] - pnl_raw["9M25_orig"]["rev"] + pnl_raw["9M26_rest"]["rev"]
ttm_a_pbt = pnl_raw["FY25_orig"]["pbt"] - pnl_raw["9M25_orig"]["pbt"] + pnl_raw["9M26_rest"]["pbt"]
ttm_a_tax = pnl_raw["FY25_orig"]["tax"] - pnl_raw["9M25_orig"]["tax"] + pnl_raw["9M26_rest"]["tax"]
ttm_a_net = pnl_raw["FY25_orig"]["net"] - pnl_raw["9M25_orig"]["net"] + pnl_raw["9M26_rest"]["net"]
ttm_a_attr = pnl_raw["FY25_orig"]["attr"] - pnl_raw["9M25_orig"]["attr"] + pnl_raw["9M26_rest"]["attr"]
pe_track_a = mv_yuan / ttm_a_attr
check_eq("轨道A法定TTM营收(亿元)", Q2(ttm_a_rev / D("1e8")), "233.76", "0.01")
check_eq("轨道A法定TTM PBT(亿元)", Q2(ttm_a_pbt / D("1e8")), "139.92", "0.01")
check_eq("轨道A法定TTM归母净利(亿元)", Q2(ttm_a_attr / D("1e8")), "129.13", "0.01")
check_eq("轨道A法定TTM PE(倍)", Q2(pe_track_a), "9.66", "0.01")

# 轨道A*：剥离25Q4一次性DTA税务抵免的可比TTM
# 子口径1：将25Q4税率正常化为15%高新税率，扣除(25Q4正态税 - 25Q4实报负税)
q4_norm_tax_15 = q4_25_orig["pbt"] * D("0.15")
q4_tax_windfall = q4_norm_tax_15 - q4_25_orig["tax"]
ttm_astar_15_attr = ttm_a_attr - q4_tax_windfall
pe_track_astar_15 = mv_yuan / ttm_astar_15_attr
check_eq("25Q4按15%税率正常化税务虚增额(亿元)", Q2(q4_tax_windfall / D("1e8")), "27.80", "0.01")
check_eq("轨道A*正常化15%税率TTM归母(亿元)", Q2(ttm_astar_15_attr / D("1e8")), "101.33", "0.01")
check_eq("轨道A*正常化15%税率TTM PE(倍)", Q2(pe_track_astar_15), "12.31", "0.01")

# 子口径2：精准剔除25AR P.158披露的-28.97亿未确认亏损抵免
ttm_astar_exact_attr = ttm_a_attr - dta_credit_25ar
pe_track_astar_exact = mv_yuan / ttm_astar_exact_attr
check_eq("轨道A*精准剔除28.97亿DTA抵免TTM归母(亿元)", Q2(ttm_astar_exact_attr / D("1e8")), "100.17", "0.01")
check_eq("轨道A*精准剔除DTA抵免PE(倍)", Q2(pe_track_astar_exact), "12.45", "0.01")

# 轨道B：并表五矿盐湖+4万吨达产后 9M26重述年化 (x 4/3)
ann_b_rev = pnl_raw["9M26_rest"]["rev"] * D("4") / D("3")
ann_b_pbt = pnl_raw["9M26_rest"]["pbt"] * D("4") / D("3")
ann_b_net = pnl_raw["9M26_rest"]["net"] * D("4") / D("3")
ann_b_attr = pnl_raw["9M26_rest"]["attr"] * D("4") / D("3")
ann_b_ded = pnl_raw["9M26_rest"]["deduct"] * D("4") / D("3")
ann_b_mi = pnl_raw["9M26_rest"]["mi"] * D("4") / D("3")
pe_track_b = mv_yuan / ann_b_attr
pe_track_b_ded = mv_yuan / ann_b_ded
check_eq("轨道B 9M26年化营收(亿元)", Q2(ann_b_rev / D("1e8")), "253.14", "0.01")
check_eq("轨道B 9M26年化PBT(亿元)", Q2(ann_b_pbt / D("1e8")), "165.69", "0.01")
check_eq("轨道B 9M26年化归母(亿元)", Q2(ann_b_attr / D("1e8")), "119.20", "0.01")
check_eq("轨道B 9M26年化扣非(亿元)", Q2(ann_b_ded / D("1e8")), "116.99", "0.01")
check_eq("轨道B 年化归母PE(倍)", Q2(pe_track_b), "10.46", "0.01")
check_eq("轨道B 年化扣非PE(倍)", Q2(pe_track_b_ded), "10.66", "0.01")

# 盈利质量指标：毛利率、ETR、少数股东漏损比例
gm_23 = (pnl_raw["FY23"]["rev"] - pnl_raw["FY23"]["cost"]) / pnl_raw["FY23"]["rev"] * D("100")
gm_24 = (pnl_raw["FY24"]["rev"] - pnl_raw["FY24"]["cost"]) / pnl_raw["FY24"]["rev"] * D("100")
gm_25 = (pnl_raw["FY25_orig"]["rev"] - pnl_raw["FY25_orig"]["cost"]) / pnl_raw["FY25_orig"]["rev"] * D("100")
gm_26h1 = (pnl_raw["26H1_rest"]["rev"] - pnl_raw["26H1_rest"]["cost"]) / pnl_raw["26H1_rest"]["rev"] * D("100")
gm_9m26 = (pnl_raw["9M26_rest"]["rev"] - pnl_raw["9M26_rest"]["cost"]) / pnl_raw["9M26_rest"]["rev"] * D("100")
gm_26q3 = (q3_26["rev"] - q3_26["cost"]) / q3_26["rev"] * D("100")

mi_pct_23 = pnl_raw["FY23"]["mi"] / pnl_raw["FY23"]["net"] * D("100")
mi_pct_24 = pnl_raw["FY24"]["mi"] / pnl_raw["FY24"]["net"] * D("100")
mi_pct_25 = pnl_raw["FY25_orig"]["mi"] / pnl_raw["FY25_orig"]["net"] * D("100")
mi_pct_26h1 = pnl_raw["26H1_rest"]["mi"] / pnl_raw["26H1_rest"]["net"] * D("100")
mi_pct_9m26 = pnl_raw["9M26_rest"]["mi"] / pnl_raw["9M26_rest"]["net"] * D("100")
mi_pct_26q3 = q3_26["mi"] / q3_26["net"] * D("100")

check_eq("FY23综合毛利率(%)", Q2(gm_23), "56.05", "0.01")
check_eq("FY25综合毛利率(%)", Q2(gm_25), "57.86", "0.01")
check_eq("9M26综合毛利率(%)", Q2(gm_9m26), "72.64", "0.01")
check_eq("26Q3单季毛利率(%)", Q2(gm_26q3), "75.39", "0.02")
check_eq("FY25少数股东损益占比(%)", Q2(mi_pct_25), "5.26", "0.01")
check_eq("9M26少数股东损益占比(%)", Q2(mi_pct_9m26), "14.58", "0.01")
check_eq("9M26少数股东损益同比增速(%)", Q2((pnl_raw["9M26_rest"]["mi"] / pnl_raw["9M25_rest"]["mi"] - D("1")) * D("100")), "190.29", "0.01")

# D&A 与 EBITDA 复算（单位：元 -> 亿元）
da_23 = D("690870381.83") + D("10994623.19") + D("72665784.65") + D("6897733.47")
da_24 = D("743591226.54") + D("11055711.40") + D("71982937.09") + D("6607102.31")
da_25 = D("786907544.52") + D("11499016.35") + D("219084756.37") + D("5131534.51")
da_26h1 = D("578382321.20") + D("4753915.58") + D("42793238.48") + D("2588753.70")
da_26h1_ann = da_26h1 * D("2")

# EBITDA = PBT + 利息费用(利润表/附注) + D&A
ebitda_23 = pnl_raw["FY23"]["pbt"] + pnl_raw["FY23"]["int_exp"] + da_23
ebitda_24 = pnl_raw["FY24"]["pbt"] + pnl_raw["FY24"]["int_exp"] + da_24
ebitda_25 = pnl_raw["FY25_orig"]["pbt"] + pnl_raw["FY25_orig"]["int_exp"] + da_25
ebitda_26h1 = pnl_raw["26H1_rest"]["pbt"] + pnl_raw["26H1_rest"]["int_exp"] + da_26h1
ebitda_26h1_ann = ebitda_26h1 * D("2")
ebitda_track_b = ann_b_pbt + (pnl_raw["9M26_rest"]["int_exp"] * D("4") / D("3")) + da_26h1_ann

check_eq("FY23 D&A(亿元)", Q2(da_23 / D("1e8")), "7.81", "0.01")
check_eq("FY24 D&A(亿元)", Q2(da_24 / D("1e8")), "8.33", "0.01")
check_eq("FY25 D&A(亿元)", Q2(da_25 / D("1e8")), "10.23", "0.01")
check_eq("26H1 D&A(亿元)", Q2(da_26h1 / D("1e8")), "6.29", "0.01")
check_eq("26H1年化D&A(亿元)", Q2(da_26h1_ann / D("1e8")), "12.57", "0.01")
check_eq("FY25 EBITDA(亿元)", Q2(ebitda_25 / D("1e8")), "82.35", "0.01")
check_eq("26H1年化EBITDA(亿元)", Q2(ebitda_26h1_ann / D("1e8")), "181.82", "0.01")
check_eq("轨道B 9M26年化EBITDA(亿元)", Q2(ebitda_track_b / D("1e8")), "178.45", "0.01")

# ==============================================================================
# 3. 分产品量价成本、4万吨全资王牌与权益产能渗透
# ==============================================================================
# 氯化钾（万吨 / 元）与碳酸锂（吨 / 元）
# 注：2023-2025年报主营业务分产品“钾产品”含氢氧化钾/碳酸钾深加工，“纯氯化钾”按行业披露附注单列
seg_data = {
    "FY23": {
        "k_prod_wt": D("492.60"), "k_sales_wt": D("560.00"),
        "potash_rev": D("14617709095.50"), "potash_cost": D("7115423820.01"),
        "li_prod_t": D("36062.23"), "li_sales_t": D("37599.23"),
        "li_rev": D("6360630417.65"), "li_cost": D("1752353345.21"),
    },
    "FY24": {
        "k_prod_wt": D("496.00"), "k_sales_wt": D("467.28"),
        "potash_rev": D("11712707325.80"), "potash_cost": D("5465151457.81"),
        "kcl_only_rev": D("10088894645.55"),
        "li_prod_t": D("40002.00"), "li_sales_t": D("41552.00"),
        "li_rev": D("3074668149.69"), "li_cost": D("1516457266.06"),
    },
    "FY25": {
        "k_prod_wt": D("490.02"), "k_sales_wt": D("381.47"),
        "potash_rev": D("12029974941.34"), "potash_cost": D("4726052147.60"),
        "kcl_only_rev": D("10257837467.57"),
        "li_prod_t": D("46543.00"), "li_sales_t": D("45564.00"),
        "li_rev": D("2912357179.09"), "li_cost": D("1396963724.32"),
    },
    "26H1": {
        "k_prod_wt": D("168.17"), "k_sales_wt": D("224.74"),
        "potash_rev": D("7137325157.33"), "potash_cost": D("2669915188.59"),
        "li_prod_t": D("49400"), "li_sales_t": D("39100"),  # 26H1 P.19披露约数：4.94万吨 / 3.91万吨
        "li_rev": D("5601493180.25"), "li_cost": D("926427554.59"),
    },
}

kcl_asp_24 = seg_data["FY24"]["kcl_only_rev"] / (seg_data["FY24"]["k_sales_wt"] * D("1e4"))
kcl_asp_25 = seg_data["FY25"]["kcl_only_rev"] / (seg_data["FY25"]["k_sales_wt"] * D("1e4"))
li_asp_23 = seg_data["FY23"]["li_rev"] / seg_data["FY23"]["li_sales_t"]
li_cost_23 = seg_data["FY23"]["li_cost"] / seg_data["FY23"]["li_sales_t"]
li_asp_24 = seg_data["FY24"]["li_rev"] / seg_data["FY24"]["li_sales_t"]
li_cost_24 = seg_data["FY24"]["li_cost"] / seg_data["FY24"]["li_sales_t"]
li_asp_25 = seg_data["FY25"]["li_rev"] / seg_data["FY25"]["li_sales_t"]
li_cost_25 = seg_data["FY25"]["li_cost"] / seg_data["FY25"]["li_sales_t"]
li_asp_26h1 = seg_data["26H1"]["li_rev"] / seg_data["26H1"]["li_sales_t"]
li_cost_26h1 = seg_data["26H1"]["li_cost"] / seg_data["26H1"]["li_sales_t"]
li_gm_26h1 = (seg_data["26H1"]["li_rev"] - seg_data["26H1"]["li_cost"]) / seg_data["26H1"]["li_rev"] * D("100")
potash_gm_26h1 = (seg_data["26H1"]["potash_rev"] - seg_data["26H1"]["potash_cost"]) / seg_data["26H1"]["potash_rev"] * D("100")

check_eq("FY24纯氯化钾不含税均价(元/吨)", Q2(kcl_asp_24), "2159.07", "0.02")
check_eq("FY25纯氯化钾不含税均价(元/吨)", Q2(kcl_asp_25), "2689.03", "0.02")
check_eq("FY25碳酸锂不含税均价(万元/吨)", Q2(li_asp_25 / D("1e4")), "6.39", "0.01")
check_eq("FY25碳酸锂单位成本(万元/吨)", Q2(li_cost_25 / D("1e4")), "3.07", "0.01")
check_eq("26H1碳酸锂隐含不含税均价(万元/吨)", Q2(li_asp_26h1 / D("1e4")), "14.33", "0.01")
check_eq("26H1碳酸锂隐含单位成本(万元/吨)", Q2(li_cost_26h1 / D("1e4")), "2.37", "0.01")
check_eq("26H1锂产品毛利率(%)", Q2(li_gm_26h1), "83.46", "0.01")
check_eq("26H1钾产品毛利率(%)", Q2(potash_gm_26h1), "62.59", "0.01")

# 9M26 锂板块利润总额反超钾肥
rev_9m26_k = D("84.09")
pbt_9m26_k = D("49.93")
rev_9m26_li = D("88.81")
pbt_9m26_li = D("70.43")
check_true("9M26锂盐利润总额首超钾肥(+20.50亿)", pbt_9m26_li - pbt_9m26_k == D("20.50"), f"差额={pbt_9m26_li - pbt_9m26_k}")
check_eq("9M26锂盐占钾+锂利润总额比重(%)", Q2(pbt_9m26_li / (pbt_9m26_k + pbt_9m26_li) * D("100")), "58.52", "0.01")

# 权益产能穿透（碳酸锂9.8万吨 vs 氯化钾530万吨）
cap_li_hq = D("4.0")             # 4万吨一体化全资 100%
cap_li_lanke = D("4.0")          # 蓝科锂业 51.42%
cap_li_wk = D("1.8")             # 五矿盐湖（1.5万Li2CO3+0.2万Li3PO4+0.1万LiOH）51%
eq_li_hq = cap_li_hq * D("1.00")
eq_li_lanke = cap_li_lanke * D("0.5142")
eq_li_wk = cap_li_wk * D("0.51")
cap_li_total = cap_li_hq + cap_li_lanke + cap_li_wk
eq_li_total = eq_li_hq + eq_li_lanke + eq_li_wk
eq_li_ratio = eq_li_total / cap_li_total * D("100")
check_eq("碳酸锂合并总产能(万吨)", cap_li_total, "9.8", "0")
check_eq("碳酸锂权益产能(万吨)", Q4(eq_li_total), "6.9748", "0.0001")
check_eq("碳酸锂加权权益比例(%)", Q2(eq_li_ratio), "71.17", "0.01")

cap_k_hq = D("500")
cap_k_wk = D("30")
cap_k_total = cap_k_hq + cap_k_wk
eq_k_total = cap_k_hq * D("1.00") + cap_k_wk * D("0.51")
eq_k_ratio = eq_k_total / cap_k_total * D("100")
check_eq("氯化钾合并总产能(万吨)", cap_k_total, "530", "0")
check_eq("氯化钾权益产能(万吨)", Q2(eq_k_total), "515.30", "0.01")
check_eq("氯化钾加权权益比例(%)", Q2(eq_k_ratio), "97.23", "0.01")

# 4万吨全资项目超预期与节资核算
capex_40k_budget = D("60.83")
capex_40k_actual = D("3517586472.68") / D("1e8")
capex_40k_save_pct = (capex_40k_actual / capex_40k_budget - D("1")) * D("100")
prof_40k_est = D("1268260000.00") / D("1e8")
prof_40k_act = D("1835697905.17") / D("1e8")
prof_40k_beat = (prof_40k_act / prof_40k_est - D("1")) * D("100")
check_eq("4万吨项目实际投资较预算节省(%)", Q2(capex_40k_save_pct), "-42.17", "0.01")
check_eq("4万吨项目26H1实现收益超预期(%)", Q2(prof_40k_beat), "44.74", "0.01")
check_eq("4万吨银团贴息后净利率(%)", D("2.24") - D("1.50"), "0.74", "0")

# ==============================================================================
# 4. 三层净现金与双口径估值桥（26Q3时点 + 26H1附注明细锚定）
# ==============================================================================
# 26Q3 资产负债表项目（元）
cash_26q3 = D("34528352719.89")       # 货币资金（含定期存款）
cce_26q3 = D("22643672918.42")        # 现金及现金等价物余额（26Q3 CF末）
oca_26q3 = D("4313768662.14")         # 其他流动资产
onca_26q3 = D("1483138280.09")        # 其他非流动资产
st_debt_26q3 = D("0")                 # 短期借款已清零
ncl_1y_26q3 = D("1278526490.68")      # 一年内到期的非流动负债
lt_debt_26q3 = D("215900031.00")      # 长期借款
lease_26q3 = D("98680970.71")         # 租赁负债
lt_pay_26q3 = D("1334229062.31")      # 长期应付款（采矿权出让收益+钾镁盐矿价款非流动部分）
div_pay_26q3 = D("1155600796.82")     # 应付股利（少数股东/并表前原股东应付股利）
prov_26q3 = D("65045337.10")          # 预计负债
eq_attr_26q3 = D("50605316665.61")    # 归母净资产
mi_eq_26q3 = D("5511385288.87")       # 少数股东权益（账面）

# 锚定26H1附注拆除非金融项：
# 1) 1Y非流动负债中采矿权部分每年固定为179,305,512.00元（25YE及26H1均为179,305,512.00；
#    2026-09-30已按期缴付2026年1.22亿，故LT_PAYABLES精准下降121,939,200.00，2027-09-30下期滚动进1Y，1Y采矿权仍为179,305,512.00）
lt_pay_26h1 = D("1456168262.31")
check_eq("26Q3长期应付款降额严格等于9-30采矿权年付", lt_pay_26h1 - lt_pay_26q3, "121939200.00", "0.01")
mining_1y = D("179305512.00")
mining_total_26q3 = mining_1y + (lt_pay_26q3 - D("104446.31"))  # 扣除三供一业10.44万元专项应付款
check_eq("26Q3末采矿权价款总负债(亿元)", Q2(mining_total_26q3 / D("1e8")), "15.13", "0.01")

# 26Q3 纯金融有息债务（扣除1Y非流动负债中的采矿权1.79亿）
fin_debt_26q3 = st_debt_26q3 + (ncl_1y_26q3 - mining_1y) + lt_debt_26q3 + lease_26q3
check_eq("26Q3纯金融有息债务(亿元)", Q2(fin_debt_26q3 / D("1e8")), "14.14", "0.01")

# 2) 其他流动资产中的大额存单及利息：
# 26H1附注：其他流动资产3,397,742,405.32 = 1Y内大额存单及利息3,211,342,563.88 + 税费留抵等186,399,841.44
oca_non_ncd_h1 = D("3397742405.32") - D("3211342563.88")
check_eq("26H1其他流动资产中非存单税费项(亿元)", Q2(oca_non_ncd_h1 / D("1e8")), "1.86", "0.01")
oca_ncd_26q3_est = oca_26q3 - oca_non_ncd_h1   # 按26H1非存单税费项固定扣除估算26Q3 <1Y大额存单
# 3) 其他非流动资产中的>1Y定存：
# 26H1附注：其他非流动资产1,474,276,113.70 = 定期存款及利息1,458,880,440.15 + 预付长期资产15,395,673.55
onca_non_td_h1 = D("1474276113.70") - D("1458880440.15")
onca_td_26q3_est = onca_26q3 - onca_non_td_h1
# 4) 货币资金中严格非定存受限保证金/冻结款（26H1为143,354,472.21；注意26H1定期存款9,999,228,337.37虽列受限仅因定期属性，仍属自有现金）
restricted_margin_h1 = D("143354472.21")

# Tier I：狭义货币资金 - 纯金融有息债务
nc_tier1 = cash_26q3 - fin_debt_26q3
# Tier II：核心可用类现金（含<1Y存单、>1Y定存，扣非定存受限保证金，减纯金融有息债）
quasi_cash_tier2 = cash_26q3 + oca_ncd_26q3_est + onca_td_26q3_est - restricted_margin_h1
nc_tier2 = quasi_cash_tier2 - fin_debt_26q3
# Tier IIIa：广义负债修正（扣采矿权价款+应付少数股东股利+预计负债）
broad_liab_add = mining_total_26q3 + div_pay_26q3 + prov_26q3
nc_tier3a = nc_tier2 - broad_liab_add
# Tier IIIb：财务公司治理折价视角（进一步剔除存放于0%持股五矿财务公司的205.17亿存款，测算完全独立银行净现金）
finco_dep_26h1 = D("20517469245.56")
nc_tier3b_ex_finco = nc_tier3a - finco_dep_26h1

check_eq("Tier I 狭义净现金(亿元)", Q2(nc_tier1 / D("1e8")), "331.15", "0.01")
check_eq("Tier II 广义类现金总额(亿元)", Q2(quasi_cash_tier2 / D("1e8")), "399.80", "0.01")
check_eq("Tier II 核心可用净现金(亿元)", Q2(nc_tier2 / D("1e8")), "385.67", "0.01")
check_eq("Tier IIIa 扣广义负债后净现金(亿元)", Q2(nc_tier3a / D("1e8")), "358.32", "0.01")
check_eq("Tier IIIb 剔除五矿财务公司205亿存款后独立净现金(亿元)", Q2(nc_tier3b_ex_finco / D("1e8")), "153.15", "0.01")

# 双口径估值桥：Ex-Cash MV (股东视角) vs 合并EV (含少数股东权益55.11亿)
ex_cash_mv_t2 = mv_yuan - nc_tier2
ev_t1 = mv_yuan + mi_eq_26q3 - nc_tier1
ev_t2 = mv_yuan + mi_eq_26q3 - nc_tier2
ev_t3a = mv_yuan + mi_eq_26q3 - nc_tier3a
check_eq("Ex-Cash市值(扣Tier II净现金, 亿元)", Q2(ex_cash_mv_t2 / D("1e8")), "861.56", "0.01")
check_eq("合并EV_Tier1(含少数股东, 亿元)", Q2(ev_t1 / D("1e8")), "971.19", "0.01")
check_eq("合并EV_Tier2(含少数股东, 亿元)", Q2(ev_t2 / D("1e8")), "916.67", "0.01")
check_eq("合并EV_Tier3a(含少数股东, 亿元)", Q2(ev_t3a / D("1e8")), "944.01", "0.01")
check_eq("Tier II净现金占总市值比例(%)", Q2(nc_tier2 / mv_yuan * D("100")), "30.92", "0.01")

# PB 与 Ex-Cash 估值倍数
bvps_26q3 = eq_attr_26q3 / sh_total
pb_1225 = p_1225 / bvps_26q3
ex_cash_pe_a = ex_cash_mv_t2 / ttm_a_attr
ex_cash_pe_astar = ex_cash_mv_t2 / ttm_astar_15_attr
ex_cash_pe_b = ex_cash_mv_t2 / ann_b_attr
ev_ebitda_t2_b = ev_t2 / ebitda_track_b
ev_ebitda_t2_25 = ev_t2 / ebitda_25
check_eq("26Q3归母BVPS(元/股)", Q4(bvps_26q3), "9.5634", "0.0001")
check_eq("现价PB(倍)", Q2(pb_1225), "2.46", "0.01")
check_eq("扣Tier II净现金 Ex-Cash PE (轨道A*, 倍)", Q2(ex_cash_pe_astar), "8.50", "0.01")
check_eq("扣Tier II净现金 Ex-Cash PE (轨道B, 倍)", Q2(ex_cash_pe_b), "7.23", "0.01")
check_eq("合并EV_T2 / 轨道B年化EBITDA(倍)", Q2(ev_ebitda_t2_b), "5.14", "0.01")
check_eq("合并EV_T2 / FY25 EBITDA(倍)", Q2(ev_ebitda_t2_25), "11.13", "0.01")

# ==============================================================================
# 5. 五矿盐湖51%并购、财务公司集中度、金属镁中试与科创基金治理审计
# ==============================================================================
wk_eq_24ye = D("6690194200")
wk_eq_2508 = D("2153680000")
wk_liab_24ye = D("842520800")
wk_liab_2508 = D("2976785300")
wk_eq_parent_2501 = D("1995876400")
wk_val_asset_100 = D("9029730000")
wk_val_inc_100 = D("8874768800")
wk_price_51 = D("4605162300")
check_eq("五矿盐湖51%交易作价精确等于资产基础法51%", wk_val_asset_100 * D("0.51"), wk_price_51, "0")
wk_pb_2508 = wk_val_asset_100 / wk_eq_2508
wk_uplift_2501 = (wk_val_asset_100 / wk_eq_parent_2501 - D("1")) * D("100")
wk_commit_26 = D("668416800")
wk_commit_27 = D("691662500")
wk_commit_28 = D("744975000")
wk_pe_26e = wk_val_asset_100 / wk_commit_26
check_eq("五矿盐湖收购PB(相对2025-08-31净资产)", Q2(wk_pb_2508), "4.19", "0.01")
check_eq("五矿盐湖评估较2025-01-31母公司净资产增值率(%)", Q2(wk_uplift_2501), "352.42", "0.01")
check_eq("五矿盐湖对应2026E承诺净利PE(倍)", Q2(wk_pe_26e), "13.51", "0.01")
# 资本公积冲减核对（25YE重述资本公积403.42亿 - 26H1 356.42亿 ≈ 47.01亿，按交易对价与合并净资产差冲减47.21亿）
cap_res_drop_h1 = D("40342340987.79") - D("35641507731.72")
check_eq("26H1合并资本公积净降额(亿元)", Q2(cap_res_drop_h1 / D("1e8")), "47.01", "0.01")

# 中国盐湖集团体内外盈利差（20260826关联公告披露中国盐湖26H1净利70.31亿 vs 盐湖股份72.50亿）
csl_np_26h1 = D("7031183700")
yhgf_np_26h1 = pnl_raw["26H1_rest"]["net"]
csl_ex_yhgf_26h1 = csl_np_26h1 - yhgf_np_26h1
check_eq("中国盐湖集团26H1合并净利减盐湖股份差额(亿元)", Q2(csl_ex_yhgf_26h1 / D("1e8")), "-2.19", "0.01")

# 五矿财务公司26H1量化审计
cash_26h1 = D("32271117704.25")
finco_share_of_cash = finco_dep_26h1 / cash_26h1 * D("100")
finco_liab = D("66557000000")
finco_eq = D("6116000000")
finco_dep_share_liab = finco_dep_26h1 / finco_liab * D("100")
finco_int_26h1 = D("113119275.06")
finco_avg_dep = D("19262000000")  # 均值估算参考：日均/期初期末均值（26H1期初180.07亿? 验算yield: 1.1312*2/192.62 = 1.17%）
finco_ann_yield = finco_int_26h1 * D("2") / finco_avg_dep * D("100")
finco_ann_yield_end = finco_int_26h1 * D("2") / finco_dep_26h1 * D("100")
check_eq("26H1五矿财务公司存款占货币资金比例(%)", Q2(finco_share_of_cash), "63.58", "0.01")
check_eq("26H1盐湖存款占五矿财务公司总负债比例(%)", Q2(finco_dep_share_liab), "30.83", "0.01")
check_eq("26H1财务公司存款年化收益率(按均额, %)", Q2(finco_ann_yield), "1.17", "0.01")
check_eq("26H1财务公司存款年化收益率(按期末, %)", Q2(finco_ann_yield_end), "1.10", "0.01")
check_true("财务公司对股东中国五矿贷款55亿超过47.175亿出资额", D("5500000000") > D("4717500000"))

# 股东大会中小股东反对率演进
agm24_finco_opp = D("178019694") / (D("813089481") + D("178019694") + D("20631767")) * D("100")
agm25_finco_opp = D("135654899") / (D("506809458") + D("135654899") + D("1567412")) * D("100")
check_eq("2024AGM财务公司协议中小反对率(%)", Q4(agm24_finco_opp), "17.5954", "0.0001")
check_eq("2025AGM财务公司补充协议中小反对率(%)", Q4(agm25_finco_opp), "21.0634", "0.0001")
check_true("财务公司反对率同比抬头(+3.47pct)", agm25_finco_opp > agm24_finco_opp)

# 金属镁中试 & 五矿科创基金
mg_cash_pool = D("40250")   # 万元
mg_yhgf_cash = D("29037")   # 万元
mg_yhgf_self = D("977")     # 万元
mg_yhgf_tot = mg_yhgf_cash + mg_yhgf_self
check_eq("金属镁中试盐湖现金占现金池比例(%)", Q2(mg_yhgf_cash / mg_cash_pool * D("100")), "72.14", "0.01")
check_eq("金属镁中试盐湖总出资(亿元)", Q2(mg_yhgf_tot / D("1e4")), "3.00", "0.01")
check_eq("五矿科创基金盐湖认缴占比(%)", Q4(D("2") / D("30") * D("100")), "6.6667", "0.0001")

# ==============================================================================
# 6. 母公司未分配利润转正与首次分红临界推算
# ==============================================================================
p_up_24ye = D("-16565564376.66")
p_up_25ye = D("-8507932091.41")
p_up_26h1 = D("-4016210647.58")
p_np_25 = D("8057632285.25")
p_np_26h1 = D("4404319771.29")
check_eq("母公司25YE未分配利润收窄校验(亿元)", Q2((p_up_25ye - p_up_24ye) / D("1e8")), "80.58", "0.01")
check_eq("母公司26H1未分配利润收窄(亿元)", Q2((p_up_26h1 - p_up_25ye) / D("1e8")), "44.92", "0.01")

# 按26Q3单季母公司DTA转回5.10亿（9M转回12.10亿 - H1转回7.00亿），按15%高新税率推算26Q3母公司税前利润及净利
# 注：当企业用完过往可抵扣亏损时，应纳税所得额 * 15% = 转回DTA（假设无重大永久差异）
p_pbt_q3_est = parent_dta_drop_q3 / D("0.15")
p_np_q3_est = p_pbt_q3_est * D("0.85")
p_up_26q3_est = p_up_26h1 + p_np_q3_est
check_eq("推算26Q3母公司税前利润(亿元)", Q2(p_pbt_q3_est / D("1e8")), "34.03", "0.01")
check_eq("推算26Q3母公司净利润(亿元)", Q2(p_np_q3_est / D("1e8")), "28.93", "0.01")
check_eq("推算26Q3末母公司未分配利润余额(亿元)", Q2(p_up_26q3_est / D("1e8")), "-11.23", "0.01")
# 26Q4只要母公司实现净利 > 11.23亿（对应合并Q4 PBT约15-20亿即可，4万吨+本部钾肥轻松达标），2026年末即满足法定分红双正前提！

# ==============================================================================
# 7. 现金流与 True FCFE 桥（单位：元 -> 亿元）
# ==============================================================================
cf_data = {
    "FY23": {
        "ocf": D("12104618721.68"), "capex": D("942971036.86"),
        "div_int_paid": D("1703120364.44"), "mi_div": D("1449890800.28"),
        "lease_paid": D("18492114.21"), "mining_paid": D("255578398.67"),
    },
    "FY24": {
        "ocf": D("7819152860.43"), "capex": D("1221806223.10"),
        "div_int_paid": D("601225305.84"), "mi_div": D("14981133.88"),
        "lease_paid": D("12112056.14"), "mining_paid": D("87719789.73"),
    },
    "FY25_orig": {
        "ocf": D("10160860737.41"), "capex": D("1641483902.99"),
        "div_int_paid": D("575836803.41"), "mi_div": D("563524765.82"),
        "lease_paid": D("11869563.25"), "mining_paid": D("57366312.00"),
    },
    "9M25_orig": {
        "ocf": D("8859232596.02"), "capex": D("1311139604.68"),
        "div_int_paid": D("544034192.82"),
        "other_fin_out": D("3523796.01"),
    },
    "26H1_rest": {
        "ocf": D("6282200914.52"), "capex": D("630315492.54"),
        "div_int_paid": D("1113074567.98"),  # 含应付股利现金减少1,103,044,202.52（即全额为控股子公司少数/原股东分红+约1003万付息）
        "other_fin_out": D("4718202872.90"), # = 46.05亿收购 + 1.09亿偿贷 + 0.04亿付息 + 22万租赁
        "ma_cash": D("4605162300.00"),
    },
    "9M26_rest": {
        "ocf": D("9838871997.66"), "capex": D("1072320589.01"),
        "div_int_paid": D("1119923786.55"),
        "other_fin_out": D("4840253489.14"),
        "ma_cash": D("4605162300.00"),
        "mining_paid_q3": D("121939200.00"),
    },
}

# 校验 26H1 -> 9M26 其他筹资流出增量精确对应9月30日采矿权年付
other_fin_q3_inc = cf_data["9M26_rest"]["other_fin_out"] - cf_data["26H1_rest"]["other_fin_out"]
check_eq("26Q3单季其他筹资流出≈1.22亿(含9-30采矿权1.2194亿)", Q2(other_fin_q3_inc / D("1e8")), "1.22", "0.01")

# 各期常态 True FCFE = OCF - Capex - 少数股东分红及付息(div_int_paid，因母公司对A股0分红) - 采矿权/租赁常规支付(excl. 46.05亿收购与一次性还贷)
fcfe_23 = cf_data["FY23"]["ocf"] - cf_data["FY23"]["capex"] - cf_data["FY23"]["div_int_paid"] - cf_data["FY23"]["lease_paid"] - cf_data["FY23"]["mining_paid"]
fcfe_24 = cf_data["FY24"]["ocf"] - cf_data["FY24"]["capex"] - cf_data["FY24"]["div_int_paid"] - cf_data["FY24"]["lease_paid"] - cf_data["FY24"]["mining_paid"]
fcfe_25 = cf_data["FY25_orig"]["ocf"] - cf_data["FY25_orig"]["capex"] - cf_data["FY25_orig"]["div_int_paid"] - cf_data["FY25_orig"]["lease_paid"] - cf_data["FY25_orig"]["mining_paid"]
# 26H1 剔除46.05亿并购与1.09亿还贷的常态True FCFE（另行扣409.7万付息+21.9万租赁）
fcfe_26h1 = cf_data["26H1_rest"]["ocf"] - cf_data["26H1_rest"]["capex"] - cf_data["26H1_rest"]["div_int_paid"] - D("4097489.85") - D("219199.34")
# 9M26 常态True FCFE（扣除46.05亿收购与1.09亿还贷，保留1.22亿采矿权与付息/租赁）
fcfe_9m26 = cf_data["9M26_rest"]["ocf"] - cf_data["9M26_rest"]["capex"] - cf_data["9M26_rest"]["div_int_paid"] - (cf_data["9M26_rest"]["other_fin_out"] - cf_data["9M26_rest"]["ma_cash"] - D("108723883.71"))
# TTM (FY25orig - 9M25orig + 9M26rest) 常态True FCFE
ttm_ocf = cf_data["FY25_orig"]["ocf"] - cf_data["9M25_orig"]["ocf"] + cf_data["9M26_rest"]["ocf"]
ttm_capex = cf_data["FY25_orig"]["capex"] - cf_data["9M25_orig"]["capex"] + cf_data["9M26_rest"]["capex"]
ttm_fcf = ttm_ocf - ttm_capex
ttm_div_int = cf_data["FY25_orig"]["div_int_paid"] - cf_data["9M25_orig"]["div_int_paid"] + cf_data["9M26_rest"]["div_int_paid"]
ttm_mining_lease = (cf_data["FY25_orig"]["lease_paid"] + cf_data["FY25_orig"]["mining_paid"]) - cf_data["9M25_orig"]["other_fin_out"] + (cf_data["9M26_rest"]["other_fin_out"] - cf_data["9M26_rest"]["ma_cash"] - D("108723883.71"))
fcfe_ttm_routine = ttm_fcf - ttm_div_int - ttm_mining_lease
fcfe_9m26_ann = fcfe_9m26 * D("4") / D("3")

check_eq("FY23 常态True FCFE(亿元)", Q2(fcfe_23 / D("1e8")), "91.84", "0.01")
check_eq("FY24 常态True FCFE(亿元)", Q2(fcfe_24 / D("1e8")), "58.96", "0.01")
check_eq("FY25 常态True FCFE(亿元)", Q2(fcfe_25 / D("1e8")), "78.74", "0.01")
check_eq("26H1 常态True FCFE(亿元)", Q2(fcfe_26h1 / D("1e8")), "45.34", "0.01")
check_eq("9M26 常态True FCFE(亿元)", Q2(fcfe_9m26 / D("1e8")), "75.20", "0.01")
check_eq("TTM 法定拼接OCF(亿元)", Q2(ttm_ocf / D("1e8")), "111.40", "0.01")
check_eq("TTM 法定拼接Capex(亿元)", Q2(ttm_capex / D("1e8")), "14.03", "0.01")
check_eq("TTM 常态True FCFE(亿元)", Q2(fcfe_ttm_routine / D("1e8")), "83.94", "0.01")
check_eq("9M26年化常态True FCFE(亿元)", Q2(fcfe_9m26_ann / D("1e8")), "100.27", "0.01")
check_eq("现价对应9M26年化True FCFE Yield(%)", Q2(fcfe_9m26_ann / mv_yuan * D("100")), "8.04", "0.01")

# ==============================================================================
# 8. 两大 4×4 条件敏感性矩阵 [条件测算]
# ==============================================================================
# 矩阵 A：氯化钾不含税均价 × 碳酸锂不含税均价（按2026年达产并表后稳态权益结构建模）
# 参数锚定（严格区分全资 vs 控股少数股东权益比例）：
# - 氯化钾稳态销量 500 万吨：本部 470 万吨 (100%归母) + 五矿盐湖 30 万吨 (51%归母)，含税外不含税单位营业成本 1,000 元/吨，资源税率 8%
# - 碳酸锂稳态销量 9.8 万吨：本部全资4万吨 4.0 万吨 (100%归母) + 蓝科 4.0 万吨 (51.42%归母) + 五矿盐湖 1.8 万吨 (51%归母)
#   实证参考：26H1碳酸锂隐含单位营业成本 2.37 万元/吨，考虑卤水折旧与副产分摊保守取 2.80 万元/吨；综合锂资源税按 5.0% 测算（9M26全集团税金及附加/钾锂收入=6.9%）
# - 其他业务毛利 + 其他净收益 - 期间费用(销/管/研，不含净利息) 净额约 -4.5 亿元/年（参考9M26销管研年化约8.9亿，部分计入分部成本外，其他杂项及政府补助正贡献约+4.4亿）
# - 净利息与理财收益：按 Tier II 净现金 ~385.7 亿 × 1.35% 保守年化收益率 = +5.20 亿元/年
# - 所得税率：15%（西部大开发+高新）
k_prices = [D("2000"), D("2400"), D("2800"), D("3200")]        # 元/吨
li_prices = [D("6.0"), D("9.0"), D("12.0"), D("15.0")]        # 万元/吨

k_cost_unit = D("1000")        # 元/吨
li_cost_unit = D("2.80")       # 万元/吨
k_res_tax = D("0.08")
li_res_tax = D("0.05")
hq_net_other_yi = D("-4.50")   # 期间净费用（不含净利息）
net_int_yi = D("5.20")
tax_rate = D("0.15")

matrix_a = []
for kp in k_prices:
    row = {"kcl_price_yuan_t": str(kp), "cells": []}
    for lp in li_prices:
        # 单位税后贡献（未计总部净费用与利息，分主体计算以便精确抠除少数股东）：
        # 本部 KCl 470万t (亿元)
        ebt_k_hq = D("470") * (kp * (D("1") - k_res_tax) - k_cost_unit) / D("1e4")
        # 五矿盐湖 KCl 30万t (亿元)
        ebt_k_wk = D("30") * (kp * (D("1") - k_res_tax) - k_cost_unit) / D("1e4")
        # 本部 4万t Li2CO3 (亿元)
        ebt_li_hq = D("4.0") * (lp * (D("1") - li_res_tax) - li_cost_unit)
        # 蓝科 4万t Li2CO3 (亿元)
        ebt_li_lk = D("4.0") * (lp * (D("1") - li_res_tax) - li_cost_unit)
        # 五矿盐湖 1.8万t Li2CO3 (亿元)
        ebt_li_wk = D("1.8") * (lp * (D("1") - li_res_tax) - li_cost_unit)

        attr_pbt = (ebt_k_hq + ebt_li_hq + hq_net_other_yi + net_int_yi) \
                   + (ebt_k_wk + ebt_li_wk) * D("0.51") \
                   + ebt_li_lk * D("0.5142")
        attr_np = attr_pbt * (D("1") - tax_rate)
        impl_pe = mv_yi / attr_np
        ex_cash_pe = (ex_cash_mv_t2 / D("1e8")) / attr_np
        impl_roe = attr_np / (eq_attr_26q3 / D("1e8")) * D("100")
        row["cells"].append({
            "li_price_wan_t": str(lp),
            "attr_np_yi": str(Q2(attr_np)),
            "implied_pe": str(Q2(impl_pe)),
            "ex_cash_pe": str(Q2(ex_cash_pe)),
            "implied_roe_pct": str(Q2(impl_roe)),
        })
    matrix_a.append(row)

# 矩阵 A 锚定校验：中间档 KCl=2400, Li=12.0 应显著高于周期底 KCl=2000, Li=6.0
a_low = D(matrix_a[0]["cells"][0]["attr_np_yi"])
a_mid = D(matrix_a[1]["cells"][2]["attr_np_yi"])
a_high = D(matrix_a[3]["cells"][3]["attr_np_yi"])
check_true("矩阵A中枢场景(2400元/t钾+12万元/t锂)显著盈利且高于9M26年化低成本边际", a_mid > a_low and a_high > a_mid, f"low={a_low}, mid={a_mid}, high={a_high}")
check_eq("矩阵A低谷场景(2000钾+6万锂)条件归母净利(亿元)", Q2(a_low), "52.44", "0.02")
check_eq("矩阵A中枢场景(2400钾+12万锂)条件归母净利(亿元)", Q2(a_mid), "101.41", "0.02")
check_eq("矩阵A高景气(3200钾+15万锂)条件归母净利(亿元)", Q2(a_high), "148.67", "0.02")

# 矩阵 B：稳态合并 OCF × 年度 Capex及整合/出海/中试支出
# 每档固定刚性现金漏损：少数股东稳态分红约 12.0 亿元（按蓝科+五矿盐湖合计盈利~25亿、50%分红口径）+ 采矿权年付 1.79 亿元 + 利息/租赁约 0.30 亿元 = 14.09 亿元
ocf_scenarios = [D("80"), D("110"), D("140"), D("170")]      # 亿元
capex_scenarios = [D("15"), D("35"), D("60"), D("90")]        # 亿元
fixed_leak_yi = D("14.09")

matrix_b = []
for ocf_s in ocf_scenarios:
    row = {"steady_ocf_yi": str(ocf_s), "cells": []}
    for cx_s in capex_scenarios:
        true_fcfe_s = ocf_s - cx_s - fixed_leak_yi
        fcfe_yield_s = true_fcfe_s / mv_yi * D("100")
        payout_50_yi = max(D("0"), true_fcfe_s * D("0.50"))
        payout_yield_s = payout_50_yi / mv_yi * D("100")
        nc_chg_s = true_fcfe_s - payout_50_yi
        row["cells"].append({
            "capex_and_ma_yi": str(cx_s),
            "true_fcfe_yi": str(Q2(true_fcfe_s)),
            "fcfe_yield_pct": str(Q2(fcfe_yield_s)),
            "payout_50_yi": str(Q2(payout_50_yi)),
            "total_yield_at_50_pct": str(Q2(payout_yield_s)),
            "net_cash_chg_yi": str(Q2(nc_chg_s)),
        })
    matrix_b.append(row)

check_eq("矩阵B常态基准(OCF140-Capex15) True FCFE(亿元)", matrix_b[2]["cells"][0]["true_fcfe_yi"], "110.91", "0.02")
check_eq("矩阵B高扩产吞现(OCF110-Capex90) True FCFE(亿元)", matrix_b[1]["cells"][3]["true_fcfe_yi"], "5.91", "0.02")
check_eq("矩阵B严寒高开支(OCF80-Capex90)净现金年变动(亿元)", matrix_b[0]["cells"][3]["net_cash_chg_yi"], "-24.09", "0.02")

# ==============================================================================
# 9. 全球钾锂同业横比（2026-12-25 A股 / 2026-12-24 港美股 + CFETS汇率）
# ==============================================================================
fx_hkd_cny = D("0.85545")
fx_usd_cny = D("6.7040")

quotes_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quotes_000792.json")
with open(quotes_path, "r", encoding="utf-8") as f:
    q_raw = json.load(f)["quotes"]

peers = []
for key, item in q_raw.items():
    mv_orig = D(item["mv"])
    if key.startswith("hk"):
        ccy = "HKD"
        mv_cny = mv_orig * fx_hkd_cny
    elif key.startswith("us"):
        ccy = "USD"
        mv_cny = mv_orig * fx_usd_cny
    else:
        ccy = "CNY"
        mv_cny = mv_orig
    peers.append({
        "key": key,
        "name": item["name"],
        "code": item["code"],
        "ccy": ccy,
        "price": item["price"],
        "date": item["date"],
        "mv_orig_yi": str(Q2(mv_orig)),
        "mv_cny_yi": str(Q2(mv_cny)),
        "quote_pe": item["pe"],
        "quote_pb_or_desc": item["pb"],
    })

check_true("同业对标表共覆盖20只证券代码", len(peers) == 20, f"count={len(peers)}")
sqm_row = [p for p in peers if p["key"] == "usSQM"][0]
ntr_row = [p for p in peers if p["key"] == "usNTR"][0]
alb_row = [p for p in peers if p["key"] == "usALB"][0]
zangge_row = [p for p in peers if p["key"] == "sz000408"][0]
check_eq("SQM折人民币市值(亿元)", sqm_row["mv_cny_yi"], "936.39", "0.05")
check_eq("Nutrien折人民币市值(亿元)", ntr_row["mv_cny_yi"], "2130.60", "0.05")
check_eq("雅保ALB折人民币市值(亿元)", alb_row["mv_cny_yi"], "654.35", "0.05")
check_true("盐湖股份市值(1247亿)>藏格矿业(1026亿)且>SQM(936亿)", mv_yi > D(zangge_row["mv_cny_yi"]) > D(sqm_row["mv_cny_yi"]))

# ==============================================================================
# 汇总输出校验结果
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = [c for c in checks if not c["ok"]]

out = {
    "meta": {
        "company": "盐湖股份 (000792.SZ)",
        "freeze_date_a": "2026-12-25",
        "freeze_date_hk_us": "2026-12-24",
        "report_date": "2026-12-27",
        "fx_hkd_cny": str(fx_hkd_cny),
        "fx_usd_cny": str(fx_usd_cny),
        "total_checks": len(checks),
        "passed": passed,
        "failed_count": len(failed),
    },
    "market_and_buyback": {
        "close_1225": str(p_1225),
        "close_1224": str(p_1224),
        "52w_intraday_low": str(p_52w_low),
        "52w_intraday_high": str(p_52w_high),
        "drawdown_from_high_pct": str(Q2(drawdown_pct)),
        "rebound_from_low_pct": str(Q2(rebound_pct)),
        "total_shares": str(sh_total),
        "mv_1225_yi": str(Q2(mv_yi)),
        "ctrl_bloc_shares": str(sh_ctrl_bloc),
        "ctrl_bloc_pct": str(Q4(ctrl_pct)),
        "headroom_to_30pct_shares": str(Q2(headroom_30pct)),
        "buyback_15_20_at_cap_wan_sh": [str(Q2(bb_sh_min_at_cap / D("1e4"))), str(Q2(bb_sh_max_at_cap / D("1e4")))],
        "buyback_15_20_at_px_wan_sh": [str(Q2(bb_sh_min_at_px / D("1e4"))), str(Q2(bb_sh_max_at_px / D("1e4")))],
        "buyback_15_20_at_px_pct": [str(Q2(bb_sh_min_at_px / sh_total * D("100"))), str(Q2(bb_sh_max_at_px / sh_total * D("100")))],
    },
    "pnl_and_four_tracks": {
        "fy23_attr_yi": str(Q2(pnl_raw["FY23"]["attr"] / D("1e8"))),
        "fy24_attr_yi": str(Q2(pnl_raw["FY24"]["attr"] / D("1e8"))),
        "fy25_orig_attr_yi": str(Q2(pnl_raw["FY25_orig"]["attr"] / D("1e8"))),
        "25q4_orig_attr_yi": str(Q2(q4_25_orig["attr"] / D("1e8"))),
        "25q4_orig_tax_yi": str(Q2(q4_25_orig["tax"] / D("1e8"))),
        "9m26_attr_yi": str(Q2(pnl_raw["9M26_rest"]["attr"] / D("1e8"))),
        "26q3_attr_yi": str(Q2(q3_26["attr"] / D("1e8"))),
        "track_a_ttm_attr_yi": str(Q2(ttm_a_attr / D("1e8"))),
        "track_a_pe": str(Q2(pe_track_a)),
        "track_astar_15_attr_yi": str(Q2(ttm_astar_15_attr / D("1e8"))),
        "track_astar_15_pe": str(Q2(pe_track_astar_15)),
        "track_astar_exact_attr_yi": str(Q2(ttm_astar_exact_attr / D("1e8"))),
        "track_astar_exact_pe": str(Q2(pe_track_astar_exact)),
        "track_b_ann_attr_yi": str(Q2(ann_b_attr / D("1e8"))),
        "track_b_pe": str(Q2(pe_track_b)),
        "track_b_ded_pe": str(Q2(pe_track_b_ded)),
        "ebitda_fy25_yi": str(Q2(ebitda_25 / D("1e8"))),
        "ebitda_26h1_ann_yi": str(Q2(ebitda_26h1_ann / D("1e8"))),
        "ebitda_track_b_yi": str(Q2(ebitda_track_b / D("1e8"))),
        "minority_pct_fy25": str(Q2(mi_pct_25)),
        "minority_pct_9m26": str(Q2(mi_pct_9m26)),
    },
    "segments_and_equity_capacity": {
        "kcl_total_cap_wt": str(cap_k_total),
        "kcl_equity_cap_wt": str(Q2(eq_k_total)),
        "kcl_equity_ratio_pct": str(Q2(eq_k_ratio)),
        "li_total_cap_wt": str(cap_li_total),
        "li_equity_cap_wt": str(Q4(eq_li_total)),
        "li_equity_ratio_pct": str(Q2(eq_li_ratio)),
        "li_26h1_implied_asp_wan_t": str(Q2(li_asp_26h1 / D("1e4"))),
        "li_26h1_implied_cost_wan_t": str(Q2(li_cost_26h1 / D("1e4"))),
        "40kt_actual_capex_yi": str(Q2(capex_40k_actual)),
        "40kt_26h1_profit_yi": str(Q2(prof_40k_act)),
    },
    "net_cash_and_ev_bridge": {
        "cash_26q3_yi": str(Q2(cash_26q3 / D("1e8"))),
        "fin_debt_26q3_yi": str(Q2(fin_debt_26q3 / D("1e8"))),
        "quasi_cash_t2_yi": str(Q2(quasi_cash_tier2 / D("1e8"))),
        "nc_tier1_yi": str(Q2(nc_tier1 / D("1e8"))),
        "nc_tier2_yi": str(Q2(nc_tier2 / D("1e8"))),
        "nc_tier3a_yi": str(Q2(nc_tier3a / D("1e8"))),
        "nc_tier3b_ex_finco_yi": str(Q2(nc_tier3b_ex_finco / D("1e8"))),
        "ex_cash_mv_t2_yi": str(Q2(ex_cash_mv_t2 / D("1e8"))),
        "mi_book_26q3_yi": str(Q2(mi_eq_26q3 / D("1e8"))),
        "ev_tier1_yi": str(Q2(ev_t1 / D("1e8"))),
        "ev_tier2_yi": str(Q2(ev_t2 / D("1e8"))),
        "ev_tier3a_yi": str(Q2(ev_t3a / D("1e8"))),
        "bvps_26q3": str(Q4(bvps_26q3)),
        "pb_1225": str(Q2(pb_1225)),
        "ex_cash_pe_astar": str(Q2(ex_cash_pe_astar)),
        "ex_cash_pe_track_b": str(Q2(ex_cash_pe_b)),
        "ev_ebitda_t2_track_b": str(Q2(ev_ebitda_t2_b)),
    },
    "governance_and_parent_breakeven": {
        "wk_price_51_yi": str(Q2(wk_price_51 / D("1e8"))),
        "wk_pb_2508": str(Q2(wk_pb_2508)),
        "wk_pe_26e": str(Q2(wk_pe_26e)),
        "csl_ex_yhgf_26h1_yi": str(Q2(csl_ex_yhgf_26h1 / D("1e8"))),
        "finco_dep_share_cash_pct": str(Q2(finco_share_of_cash)),
        "finco_dep_share_liab_pct": str(Q2(finco_dep_share_liab)),
        "finco_ann_yield_avg_pct": str(Q2(finco_ann_yield)),
        "agm24_finco_opp_pct": str(Q4(agm24_finco_opp)),
        "agm25_finco_opp_pct": str(Q4(agm25_finco_opp)),
        "parent_up_26h1_yi": str(Q2(p_up_26h1 / D("1e8"))),
        "parent_up_26q3_est_yi": str(Q2(p_up_26q3_est / D("1e8"))),
    },
    "cashflow_and_fcfe": {
        "fcfe_fy23_yi": str(Q2(fcfe_23 / D("1e8"))),
        "fcfe_fy24_yi": str(Q2(fcfe_24 / D("1e8"))),
        "fcfe_fy25_yi": str(Q2(fcfe_25 / D("1e8"))),
        "fcfe_26h1_yi": str(Q2(fcfe_26h1 / D("1e8"))),
        "fcfe_9m26_yi": str(Q2(fcfe_9m26 / D("1e8"))),
        "fcfe_ttm_routine_yi": str(Q2(fcfe_ttm_routine / D("1e8"))),
        "fcfe_9m26_ann_yi": str(Q2(fcfe_9m26_ann / D("1e8"))),
        "fcfe_yield_9m26_ann_pct": str(Q2(fcfe_9m26_ann / mv_yuan * D("100"))),
    },
    "matrices": {
        "matrix_a_kcl_x_li2co3": matrix_a,
        "matrix_b_ocf_x_capex": matrix_b,
    },
    "peers_global": peers,
    "checks": checks,
}

out_path = os.path.join(os.path.dirname(__file__), "盐湖股份_立项复算_20261227.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Total checks: {len(checks)} | Passed: {passed} | Failed: {len(failed)}")
for c in failed:
    print("FAIL:", c)
assert len(failed) == 0, f"{len(failed)} checks failed!"
print("ALL CHECKS PASSED. Saved to:", out_path)
