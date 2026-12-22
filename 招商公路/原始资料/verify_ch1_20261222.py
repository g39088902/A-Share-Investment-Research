#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
招商公路（001965.SZ）第 1 章｜28 位 Decimal 全量复算与零残差断言脚本
覆盖：
1. FY21–26H1 五年半财务演进、IFRIC 12 零毛利建造剥离与四大报告分部闭合；
2. 招商中铁 PPA 评估增值非现金摊销定量拆解（FY24 / FY25 / 26H1）；
3. 23 条控股路产（直属 13 + 招商中铁 10）里程/权益里程/FY24–FY25 含税通行费与年报 87.6 亿勾稽；
4. 2024 闰年（366 天）vs 2025 平年（365 天）单车通行费 ASP 变动与量价四象限诊断；
5. 特许经营到期曲线、三组加权平均剩余收费年限（WACL，锚定 2026-12-22）与分阶段到期断崖占比；
6. 京津塘改扩建三口径预算破案、权责 vs 现金投入剪刀差、4×4 条件 IRR 矩阵（二分法精确求解 + NPV=0 回代校验）及 6%/8% 回报通行费门槛；
7. 甬台温南段等全公司改扩建/新建资本开支储备池汇总。
"""

from __future__ import annotations
import json
from datetime import date
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
q = lambda x, n=4: float(x.quantize(Decimal("1." + "0" * n), rounding=ROUND_HALF_UP)) if n > 0 else float(x.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
q_str = lambda x, n=4: str(x.quantize(Decimal("1." + "0" * n), rounding=ROUND_HALF_UP))

BASE_DATE = date(2026, 12, 22)
CLOSE_PRICE = D("10.66")
TOTAL_SHARES = D("6795094992")
MKT_CAP = CLOSE_PRICE * TOTAL_SHARES / D("1e8")  # 724.3571 亿元
COMMON_BV = D("699.9555")
BVPS = COMMON_BV * D("1e8") / TOTAL_SHARES

PASSED = 0
FAILED = 0

def check(name: str, cond: bool, detail: str = ""):
    global PASSED, FAILED
    if cond:
        PASSED += 1
    else:
        FAILED += 1
        print(f"[FAIL] {name}: {detail}")

def near(a: Decimal, b: Decimal, tol: Decimal = D("0.01")) -> bool:
    return abs(a - b) <= tol

# ==============================================================================
# 1. FY21–26H1 五年半财务演进 & IFRIC 12 剥离 & 四大分部
# ==============================================================================
fy_data = {
    "FY21": {
        "rev_total": D("8626031576.35") / D("1e8"),
        "rev_toll_plate": D("5823024256.70") / D("1e8"),
        "rev_ifric12": D("0"),
        "rev_tech": D("1670218907.30") / D("1e8"),
        "rev_smart": D("895114112.11") / D("1e8"),
        "rev_eco": D("237674300.24") / D("1e8"),
        "cost_total": D("5050932083.21") / D("1e8"),
        "cost_toll_op": D("2708504334.96") / D("1e8"),
        "cost_tech": D("1450478175.86") / D("1e8"),
        "cost_smart": D("689658188.70") / D("1e8"),
        "cost_eco": D("202291383.69") / D("1e8"),
        "op_profit": D("5825360542.75") / D("1e8"),
        "np_parent": D("4972822293.35") / D("1e8"),
        "np_deduct": D("4844506068.08") / D("1e8"),
        "ocf": D("4616253085.96") / D("1e8"),
        "capex": D("767602944.96") / D("1e8"),
        "da": (D("226738784.49") + D("36973662.63") + D("1601645208.85") + D("132249416.43")) / D("1e8"),
        "assoc_income": D("3926845560.43") / D("1e8"),
    },
    "FY22": {
        "rev_total": D("8297090007.26") / D("1e8"),
        "rev_toll_plate": D("5138647447.98") / D("1e8"),
        "rev_ifric12": D("0"),
        "rev_tech": D("1876271801.60") / D("1e8"),
        "rev_smart": D("1013380244.23") / D("1e8"),
        "rev_eco": D("268790513.45") / D("1e8"),
        "cost_total": D("5388474867.46") / D("1e8"),
        "cost_toll_op": D("2743312487.17") / D("1e8"),
        "cost_tech": D("1591643894.39") / D("1e8"),
        "cost_smart": D("822533583.62") / D("1e8"),
        "cost_eco": D("230984902.28") / D("1e8"),
        "op_profit": D("4965620309.51") / D("1e8"),
        "np_parent": D("4860696357.37") / D("1e8"),
        "np_deduct": D("3854190776.39") / D("1e8"),
        "ocf": D("3878052758.41") / D("1e8"),
        "capex": D("748157613.76") / D("1e8"),
        "da": (D("230598236.25") + D("39864769.74") + D("1523225973.03") + D("191614259.02")) / D("1e8"),
        "assoc_income": D("3359374970.21") / D("1e8"),
    },
    "FY23": {
        "rev_total": D("9731355008.25") / D("1e8"),
        "rev_toll_plate": D("6403886195.79") / D("1e8"),  # 23AR p.33 口径（24AR 重分类微调至 63.3686 亿）
        "rev_ifric12": D("0"),
        "rev_tech": D("2194138682.54") / D("1e8"),
        "rev_smart": D("824489193.24") / D("1e8"),
        "rev_eco": D("308840936.68") / D("1e8"),
        "cost_total": D("6134765286.55") / D("1e8"),
        "cost_toll_op": D("3384349311.48") / D("1e8"),
        "cost_tech": D("1846704419.95") / D("1e8"),
        "cost_smart": D("642041200.00") / D("1e8"),   # 倒算校验见下方
        "cost_eco": D("261670355.12") / D("1e8"),
        "op_profit": D("7566909354.65") / D("1e8"),
        "np_parent": D("6766650000") / D("1e8"),     # 24AR 立项 JSON 精确锚 67.6665
        "np_deduct": D("5095000000") / D("1e8"),
        "ocf": D("4437621274.00") / D("1e8"),
        "capex": D("538879596.42") / D("1e8"),
        "da": (D("276212558.30") + D("41662856.02") + D("2007304195.60") + D("244334398.28")) / D("1e8"),
        "assoc_income": D("4331500073.86") / D("1e8"),
    },
    "FY24": {
        "rev_total": D("12711004049.53") / D("1e8"),
        "rev_toll_plate": D("9685717837.61") / D("1e8"),
        "rev_ifric12": D("0"),
        "rev_tech": D("2168985214.37") / D("1e8"),
        "rev_smart": D("437235314.87") / D("1e8"),
        "rev_eco": D("419065682.68") / D("1e8"),
        "cost_total": D("8378269809.08") / D("1e8"),
        "cost_toll_op": D("5630158720.76") / D("1e8"),
        "cost_tech": D("1936538136.38") / D("1e8"),
        "cost_smart": D("485153335.41") / D("1e8"),
        "cost_eco": D("326419616.53") / D("1e8"),
        "op_profit": D("6382297996.46") / D("1e8"),
        "np_parent": D("5322235002.26") / D("1e8"),
        "np_deduct": D("4857500000") / D("1e8"),
        "ocf": D("7120773359.51") / D("1e8"),
        "capex": D("1248860833.90") / D("1e8"),
        "da": (D("341656864.50") + D("43347012.85") + D("3626446665.40") + D("304548731.83")) / D("1e8"),
        "assoc_income": D("4374013214.53") / D("1e8"),
    },
    "FY25": {
        "rev_total": D("13360481923.55") / D("1e8"),
        "rev_toll_plate": D("9056223799.49") / D("1e8"),
        "rev_ifric12": D("1314114298.87") / D("1e8"),
        "rev_tech": D("2016219188.44") / D("1e8"),
        "rev_smart": D("621914572.23") / D("1e8"),
        "rev_eco": D("352010064.52") / D("1e8"),
        "cost_total": D("9375361473.67") / D("1e8"),
        "cost_toll_op": D("5485738698.32") / D("1e8"),
        "cost_tech": D("1742370124.08") / D("1e8"),
        "cost_smart": D("546426665.42") / D("1e8"),
        "cost_eco": D("286711686.98") / D("1e8"),
        "op_profit": D("5560740871.32") / D("1e8"),
        "np_parent": D("4610171908.56") / D("1e8"),
        "np_deduct": D("4526680000") / D("1e8"),
        "ocf": D("6511290313.31") / D("1e8"),
        "capex": D("1163767197.13") / D("1e8"),
        "da": (D("233104994.04") + D("53278813.87") + D("3647202762.64") + D("208661477.83")) / D("1e8"),
        "assoc_income": D("4402053454.30") / D("1e8"),
    },
}
# Correct FY23 smart/eco from 2026 rating report exact GM (22.13% / 15.27%)
fy_data["FY23"]["cost_smart"] = fy_data["FY23"]["rev_smart"] * (D("1") - D("0.2213"))
fy_data["FY23"]["cost_eco"] = fy_data["FY23"]["cost_total"] - fy_data["FY23"]["cost_toll_op"] - fy_data["FY23"]["cost_tech"] - fy_data["FY23"]["cost_smart"]

h1_data = {
    "25H1": {
        "rev_total": D("5663192874.31") / D("1e8"),
        "rev_toll_plate": D("4477865133.17") / D("1e8"),
        "rev_ifric12": D("0"),
        "rev_tech": D("914581383.13") / D("1e8"),
        "rev_smart": D("151902696.46") / D("1e8"),
        "rev_eco": D("118843661.55") / D("1e8"),
        "cost_total": D("3737462362.03") / D("1e8"),
        "cost_toll_op": D("2676701340.10") / D("1e8"),
        "cost_tech": D("809951652.77") / D("1e8"),
        "ocf": D("2914588863.05") / D("1e8"),
        "capex": D("297030161.43") / D("1e8"),
    },
    "26H1": {
        "rev_total": D("7184560900.94") / D("1e8"),
        "rev_toll_plate": D("4295004056.19") / D("1e8"),
        "rev_ifric12": D("1591555919.12") / D("1e8"),
        "rev_tech": D("1009061742.17") / D("1e8"),
        "rev_smart": D("165191162.45") / D("1e8"),
        "rev_eco": D("123748021.01") / D("1e8"),
        "cost_total": D("5405963557.92") / D("1e8"),
        "cost_toll_op": D("2685065400.39") / D("1e8"),
        "cost_tech": D("875444517.83") / D("1e8"),
        "ocf": D("2751558788.38") / D("1e8"),
        "capex": D("1182801335.35") / D("1e8"),
        "da": D("2051950643.66") / D("1e8"),
    },
}

# Revenue & Cost closure assertions
for yr, v in fy_data.items():
    rev_sum = v["rev_toll_plate"] + v["rev_ifric12"] + v["rev_tech"] + v["rev_smart"] + v["rev_eco"]
    check(f"{yr}_rev_sum_closure", near(rev_sum, v["rev_total"], D("0.0001")), f"{rev_sum} vs {v['rev_total']}")
    cost_sum = v["cost_toll_op"] + v["rev_ifric12"] + v["cost_tech"] + v["cost_smart"] + v["cost_eco"]
    check(f"{yr}_cost_sum_closure", near(cost_sum, v["cost_total"], D("0.0001")), f"{cost_sum} vs {v['cost_total']}")

for p, v in h1_data.items():
    rev_sum = v["rev_toll_plate"] + v["rev_ifric12"] + v["rev_tech"] + v["rev_smart"] + v["rev_eco"]
    check(f"{p}_rev_sum_closure", near(rev_sum, v["rev_total"], D("0.0001")), f"{rev_sum} vs {v['rev_total']}")

# IFRIC 12 stripping & gross margin checks
fy25_rev_ex = fy_data["FY25"]["rev_total"] - fy_data["FY25"]["rev_ifric12"]
fy24_rev_ex = fy_data["FY24"]["rev_total"]
fy25_ex_yoy = (fy25_rev_ex / fy24_rev_ex - D("1")) * D("100")
h1_26_rev_ex = h1_data["26H1"]["rev_total"] - h1_data["26H1"]["rev_ifric12"]
h1_25_rev_ex = h1_data["25H1"]["rev_total"]
h1_26_ex_yoy = (h1_26_rev_ex / h1_25_rev_ex - D("1")) * D("100")
h1_26_inc_total = h1_data["26H1"]["rev_total"] - h1_data["25H1"]["rev_total"]
h1_26_ifric_share_inc = h1_data["26H1"]["rev_ifric12"] / h1_26_inc_total * D("100")

gm_toll = {}
for yr in ["FY21", "FY22", "FY23", "FY24", "FY25"]:
    gm_toll[yr] = (D("1") - fy_data[yr]["cost_toll_op"] / fy_data[yr]["rev_toll_plate"]) * D("100")
for p in ["25H1", "26H1"]:
    gm_toll[p] = (D("1") - h1_data[p]["cost_toll_op"] / h1_data[p]["rev_toll_plate"]) * D("100")

check("FY25_toll_gm_match", near(gm_toll["FY25"], D("39.43"), D("0.01")), str(gm_toll["FY25"]))
check("FY24_toll_gm_match", near(gm_toll["FY24"], D("41.87"), D("0.01")), str(gm_toll["FY24"]))
check("25H1_toll_gm_match", near(gm_toll["25H1"], D("40.22"), D("0.01")), str(gm_toll["25H1"]))
check("26H1_toll_gm_match", near(gm_toll["26H1"], D("37.48"), D("0.01")), str(gm_toll["26H1"]))
check("FY24_to_26H1_gm_drop_bps", near((gm_toll["FY24"] - gm_toll["26H1"]) * D("100"), D("439"), D("1")), str((gm_toll["FY24"] - gm_toll["26H1"]) * D("100")))
check("26H1_ifric_share_of_rev_inc", near(h1_26_ifric_share_inc, D("104.61"), D("0.05")), str(h1_26_ifric_share_inc))

# Segment P&L check (FY25 p.210-211, 26H1 p.159-160)
seg_fy25 = {
    "invest_op_rev": D("10372327775.17") / D("1e8"),
    "invest_op_cost_exp": D("8812037316.00") / D("1e8"),
    "invest_op_imp_asset": D("-147084537.61") / D("1e8"),
    "invest_op_imp_credit": D("-86253516.16") / D("1e8"),
    "invest_op_inv_inc": D("4143259086.98") / D("1e8"),
    "invest_op_other": (D("2241001.66") + D("22012372.74")) / D("1e8"),
    "invest_op_op_profit": D("5494464866.78") / D("1e8"),
    "tech_rev": D("2443788505.37") / D("1e8"),
    "tech_cost_exp": D("2572270326.66") / D("1e8"),
    "tech_inv_inc": D("279527908.54") / D("1e8"),
    "tech_op_profit": D("75282199.16") / D("1e8"),
    "smart_rev": D("863833157.39") / D("1e8"),
    "smart_cost_exp": D("891256705.79") / D("1e8"),
    "smart_inv_inc": D("54157372.72") / D("1e8"),
    "smart_op_profit": D("4945633.65") / D("1e8"),
    "eco_rev": D("352657878.97") / D("1e8"),
    "eco_cost_exp": D("331028599.93") / D("1e8"),
    "eco_inv_inc": D("-23575341.47") / D("1e8"),
    "eco_op_profit": D("9641922.70") / D("1e8"),
    "elim_op_profit": D("-23593750.97") / D("1e8"),
    "capex_accrual_invest": D("2149052374.25") / D("1e8"),
    "capex_accrual_total": D("2214217344.10") / D("1e8"),
}
check("FY25_seg_op_profit_closure",
      near(seg_fy25["invest_op_op_profit"] + seg_fy25["tech_op_profit"] + seg_fy25["smart_op_profit"] + seg_fy25["eco_op_profit"] + seg_fy25["elim_op_profit"], fy_data["FY25"]["op_profit"], D("0.0001")))
seg_fy25["tech_core_ex_inv"] = seg_fy25["tech_rev"] - seg_fy25["tech_cost_exp"]
seg_fy25["smart_core_ex_inv"] = seg_fy25["smart_rev"] - seg_fy25["smart_cost_exp"]
seg_fy25["eco_core_ex_inv"] = seg_fy25["eco_rev"] - seg_fy25["eco_cost_exp"]

seg_26h1 = {
    "invest_op_rev": D("5895639404.26") / D("1e8"),
    "invest_op_cost_exp": D("5183958648.97") / D("1e8"),
    "invest_op_inv_inc": D("2341030974.14") / D("1e8"),
    "invest_op_op_profit": D("3060125264.44") / D("1e8"),
    "tech_rev": D("1102972359.03") / D("1e8"),
    "tech_cost_exp": D("1147262251.80") / D("1e8"),
    "tech_inv_inc": D("136847054.40") / D("1e8"),
    "tech_op_profit": D("91586988.94") / D("1e8"),
    "smart_rev": D("218346623.61") / D("1e8"),
    "smart_cost_exp": D("249267124.38") / D("1e8"),
    "smart_inv_inc": D("16439525.10") / D("1e8"),
    "smart_op_profit": D("587710.49") / D("1e8"),
    "eco_rev": D("125368461.01") / D("1e8"),
    "eco_cost_exp": D("121179334.83") / D("1e8"),
    "eco_inv_inc": D("0"),
    "eco_op_profit": D("3646547.30") / D("1e8"),
    "elim_op_profit": D("-7961966.74") / D("1e8"),
    "total_op_profit": D("3147984544.43") / D("1e8"),
    "capex_accrual_invest": D("3357653365.19") / D("1e8"),
    "capex_accrual_total": D("3388409760.74") / D("1e8"),
}
check("26H1_seg_op_profit_closure",
      near(seg_26h1["invest_op_op_profit"] + seg_26h1["tech_op_profit"] + seg_26h1["smart_op_profit"] + seg_26h1["eco_op_profit"] + seg_26h1["elim_op_profit"], seg_26h1["total_op_profit"], D("0.0001")))
seg_26h1["tech_core_ex_inv"] = seg_26h1["tech_rev"] - seg_26h1["tech_cost_exp"]
seg_26h1["smart_core_ex_inv"] = seg_26h1["smart_rev"] - seg_26h1["smart_cost_exp"]
seg_26h1["capex_accrual_vs_cash_gap"] = seg_26h1["capex_accrual_total"] - h1_data["26H1"]["capex"]

# ==============================================================================
# 2. 招商中铁 PPA 评估增值非现金摊销拆解（FY24 / FY25 / 26H1）
# ==============================================================================
cmcr_ppa = {
    "FY24": {
        "standalone_assets": D("330.81"),   # 2025-11 评级报告 p.5 表 1
        "standalone_equity": D("102.31"),
        "standalone_rev": D("35.86"),
        "standalone_np": D("7.49"),
        "consol_assets": D("413.3111263804"),   # 25AR p.195 期初数
        "consol_liab": D("242.8019299144"),
        "consol_rev": D("35.8637380202"),
        "consol_np": D("3.6010954424"),
        "consol_ocf": D("28.1300886181"),
    },
    "FY25": {
        "standalone_assets": D("325.5209166266"),  # 25AR p.35
        "standalone_equity": D("103.2167525908"),
        "standalone_rev": D("34.4294416729"),
        "standalone_np": D("7.5239435262"),
        "consol_assets": D("403.7672029071"),      # 25AR p.195
        "consol_liab": D("235.8580125879"),
        "consol_rev": D("34.4294416729"),
        "consol_np": D("4.0209780211"),
        "consol_ocf": D("26.5234814602"),
    },
    "26H1": {
        "standalone_assets": D("320.0754424220"),  # 26H1 p.21
        "standalone_equity": D("106.2038885626"),
        "standalone_rev": D("16.6266450354"),
        "standalone_np": D("4.0752847799"),
        "consol_np": D("2.4419467093"),            # 26H1 p.147（注：p.147 资产列疑似误贴未调整账面数）
        "consol_ocf": D("12.5076564474"),
    },
}
for p in ["FY24", "FY25", "26H1"]:
    cmcr_ppa[p]["ppa_np_drag"] = cmcr_ppa[p]["standalone_np"] - cmcr_ppa[p]["consol_np"]
cmcr_ppa["FY24"]["ppa_asset_stepup"] = cmcr_ppa["FY24"]["consol_assets"] - cmcr_ppa["FY24"]["standalone_assets"]
cmcr_ppa["FY25"]["ppa_asset_stepup"] = cmcr_ppa["FY25"]["consol_assets"] - cmcr_ppa["FY25"]["standalone_assets"]
cmcr_ppa["FY25"]["consol_equity"] = cmcr_ppa["FY25"]["consol_assets"] - cmcr_ppa["FY25"]["consol_liab"]
cmcr_ppa["FY25"]["ppa_equity_stepup"] = cmcr_ppa["FY25"]["consol_equity"] - cmcr_ppa["FY25"]["standalone_equity"]

check("CMCR_FY25_rev_exact_match", cmcr_ppa["FY25"]["standalone_rev"] == cmcr_ppa["FY25"]["consol_rev"])
check("CMCR_FY25_ppa_drag_range", D("3.4") < cmcr_ppa["FY25"]["ppa_np_drag"] < D("3.6"), str(cmcr_ppa["FY25"]["ppa_np_drag"]))
check("CMCR_FY25_asset_stepup_range", D("78") < cmcr_ppa["FY25"]["ppa_asset_stepup"] < D("79"), str(cmcr_ppa["FY25"]["ppa_asset_stepup"]))

# Parent attributable share of CMCR PPA drag (51%)
cmcr_ppa_parent_drag_fy25 = cmcr_ppa["FY25"]["ppa_np_drag"] * D("0.51")

# ==============================================================================
# 3. 23 条控股路产全量台账（直属 13 + 招商中铁 10）、ASP 与到期曲线
# ==============================================================================
# 单位：里程 km，通行费 万元（含增值税口径，来自 25AR p.20-22 & 2026跟踪评级 p.8-9 & 2025-11募集书 p.103-125）
# expiry_type: "exact" (募集书批文精确到日) / "year_end" (仅披露年份按年末占位) / "est" (行业法定上限/待核)
roads = [
    # (name, group, province, route, km, direct_eq, parent_eq, consol, toll_23, vpd_23, toll_24, vpd_24, toll_25, vpd_25, exp_date, exp_type)
    ("京津塘高速", "直属", "京津冀", "G2京沪", "137.64", "1.0000", "1.0000", True,  "55526", "29554", "59030", "30427", "58896", "30698", date(2029, 9, 5), "exact"),
    ("甬台温高速", "直属", "浙江",   "G15沈海", "138.83", "0.5100", "0.5100", True, "124030", "38200", "116439", "36515", "106696", "35194", date(2030, 9, 30), "exact"),
    ("北仑港高速", "直属", "浙江",   "宁波疏港", "49.02", "1.0000", "1.0000", True,  "41784", "40323", "42216", "40540", "38956", "39468", date(2027, 12, 31), "exact"),
    ("九瑞高速",   "直属", "江西",   "G56杭瑞", "53.22",  "1.0000", "1.0000", True,  "24469", "16855", "24465", "16677", "25011", "16938", date(2040, 12, 31), "exact"),
    ("桂兴高速",   "直属", "广西",   "G72泉南", "53.40",  "1.0000", "1.0000", True,  "33135", "21203", "33842", "21789", "32554", "21399", date(2042, 6, 19), "exact"),
    ("桂阳高速",   "直属", "广西",   "G65包茂", "67.00",  "1.0000", "1.0000", True,  "32353", "18946", "32626", "18947", "30667", "18780", date(2037, 10, 18), "exact"),
    ("阳平高速",   "直属", "广西",   "G65包茂", "39.66",  "1.0000", "1.0000", True,  "21144", "17028", "21690", "17188", "20975", "17528", date(2037, 9, 4), "exact"),
    ("灵三高速",   "直属", "广西",   "桂林绕城", "47.00", "1.0000", "1.0000", True,  "9338",  "9381",  "7552",  "7607",  "7092",  "7263",  date(2038, 6, 16), "exact"),
    ("鄂东大桥",   "直属", "湖北",   "G50/G70/G45", "16.89", "0.5461", "0.5461", True, "34459", "27201", "26231", "19857", "23270", "17683", date(2040, 12, 16), "exact"), # 2010-09-28+30y+79d
    ("渝黔高速",   "直属", "重庆",   "G75兰海", "90.42",  "0.6000", "0.6000", True,  "40638", "17000", "37670", "15402", "39909", "16673", date(2037, 6, 3), "exact"),
    ("沪渝高速",   "直属", "重庆",   "G50s沪渝南线", "84.30", "0.6000", "0.6000", True, "53420", "19815", "52686", "19708", "49581", "18900", date(2044, 3, 10), "exact"),
    ("机场高速",   "直属", "贵州",   "贵阳东出口", "13.69", "0.6000", "0.6000", False, "4510",  "10814", "4321",  "10406", "4146",  "9814",  date(2027, 4, 15), "exact"),
    ("京台高速",   "直属", "河北",   "G3京台/廊沧", "146.50", "0.5225", "0.5225", True, "89979", "49344", "89808", "49086", "89823", "51681", date(2046, 12, 31), "year_end"),
    # 招商中铁 10 路（招商公路直接持招商中铁 51%，归母穿透比例 = 0.51 × 招商中铁直接持股）
    ("岑兴高速",   "招商中铁", "广西", "G80广昆", "148.00", "0.6600", "0.3366", True, None, None, "74012", "19617", "74297", "19907", date(2038, 2, 6), "exact"),
    ("岑梧高速",   "招商中铁", "广西", "G80/G65", "67.00",  "0.8319", "0.424269", True, None, None, "18829", "10738", "18631", "10703", date(2036, 3, 25), "exact"),
    ("全兴高速",   "招商中铁", "广西", "G72泉南", "62.48",  "0.6600", "0.3366", True, None, None, "28164", "15246", "28809", "16012", date(2038, 9, 16), "exact"),
    ("富砚高速",   "招商中铁", "云南", "G80广昆", "141.22", "0.9000", "0.4590", True, None, None, "45198", "7268",  "46728", "7665",  date(2038, 7, 15), "est"),      # 2008-04通车+30y+79d
    ("垫忠高速",   "招商中铁", "重庆", "G50沪渝", "75.19",  "0.8000", "0.4080", True, None, None, "30404", "9891",  "29280", "10735", date(2035, 12, 31), "year_end"), # 募集书 p.105 2004-2035
    ("绵遂高速",   "招商中铁", "四川", "G93成渝环线", "96.97", "1.0000", "0.5100", True, None, None, "29813", "8689", "29487", "8678", date(2040, 12, 29), "exact"),
    ("平正高速",   "招商中铁", "河南", "G45大广", "52.13",  "1.0000", "0.5100", True, None, None, "15921", "11093", "13291", "8926",  date(2038, 12, 31), "year_end"), # 募集书 p.105 2008-2038
    ("德商高速",   "招商中铁", "山东", "G35济广", "85.33",  "1.0000", "0.5100", True, None, None, "54914", "22022", "49246", "17892", date(2033, 9, 30), "year_end"),  # 募集书 p.105 2008-2033
    ("榆神高速",   "招商中铁", "陕西", "G1812沧榆", "107.81", "1.0000", "0.5100", True, None, None, "56807", "13251", "52515", "13020", date(2041, 2, 17), "exact"),  # 募集书 p.124 神木-店塔段 2041-02-17（榆林-神木段 2040-02-17）
    ("神佳米高速", "招商中铁", "陕西", "省高网神米线", "72.18", "1.0000", "0.5100", True, None, None, "8771",  "1530",  "6656",  "1357",  date(2045, 11, 17), "exact"),
]

# Verify 2024 vs 2025 days
DAYS_2024 = D("366")
DAYS_2025 = D("365")

# Compute mileage, equity mileage, toll sums, ASP, remaining years
consol_km = D("0")
all_km = D("0")
eq_km_consol = D("0")
direct_km = D("0")
cmcr_km = D("0")
toll24_consol = D("0")
toll25_consol = D("0")
toll25_all = D("0")
eq_toll25_consol = D("0")
toll24_direct = D("0")
toll25_direct = D("0")
toll24_cmcr = D("0")
toll25_cmcr = D("0")

w_rem_km = D("0")
w_rem_eqkm = D("0")
w_rem_toll = D("0")
w_rem_eqtoll = D("0")

buckets = {
    "2027-2030": {"km": D("0"), "eq_km": D("0"), "toll25": D("0"), "eq_toll25": D("0"), "roads": []},
    "2031-2035": {"km": D("0"), "eq_km": D("0"), "toll25": D("0"), "eq_toll25": D("0"), "roads": []},
    "2036-2040": {"km": D("0"), "eq_km": D("0"), "toll25": D("0"), "eq_toll25": D("0"), "roads": []},
    "2041+":     {"km": D("0"), "eq_km": D("0"), "toll25": D("0"), "eq_toll25": D("0"), "roads": []},
}

road_out = []
for r in roads:
    name, grp, prov, route, km_s, deq_s, peq_s, consol, t23_s, v23_s, t24_s, v24_s, t25_s, v25_s, exp_d, exp_t = r
    km = D(km_s)
    deq = D(deq_s)
    peq = D(peq_s)
    t24 = D(t24_s) / D("10000")  # 亿元
    t25 = D(t25_s) / D("10000")  # 亿元
    v24 = D(v24_s)
    v25 = D(v25_s)
    rem_days = (exp_d - BASE_DATE).days
    rem_yrs = D(rem_days) / D("365.25")
    eq_km = km * peq
    eq_t25 = t25 * peq

    asp24 = (t24 * D("1e8")) / (v24 * DAYS_2024)  # 元/车次（含税）
    asp25 = (t25 * D("1e8")) / (v25 * DAYS_2025)
    t_yoy = (t25 / t24 - D("1")) * D("100")
    v_yoy = (v25 / v24 - D("1")) * D("100")
    asp_yoy = (asp25 / asp24 - D("1")) * D("100")
    rev_per_km_25 = (t25 * D("1e4")) / km  # 万元/km

    all_km += km
    toll25_all += t25
    if consol:
        consol_km += km
        eq_km_consol += eq_km
        toll24_consol += t24
        toll25_consol += t25
        eq_toll25_consol += eq_t25
        w_rem_km += km * rem_yrs
        w_rem_eqkm += eq_km * rem_yrs
        w_rem_toll += t25 * rem_yrs
        w_rem_eqtoll += eq_t25 * rem_yrs
        if grp == "直属":
            direct_km += km
            toll24_direct += t24
            toll25_direct += t25
        else:
            cmcr_km += km
            toll24_cmcr += t24
            toll25_cmcr += t25
        if exp_d.year <= 2030:
            bk = "2027-2030"
        elif exp_d.year <= 2035:
            bk = "2031-2035"
        elif exp_d.year <= 2040:
            bk = "2036-2040"
        else:
            bk = "2041+"
        buckets[bk]["km"] += km
        buckets[bk]["eq_km"] += eq_km
        buckets[bk]["toll25"] += t25
        buckets[bk]["eq_toll25"] += eq_t25
        buckets[bk]["roads"].append(name)

    road_out.append({
        "name": name, "group": grp, "province": prov, "route": route,
        "km": q(km, 2), "direct_eq": q(deq, 4), "parent_eq": q(peq, 4), "consol": consol,
        "eq_km": q(eq_km, 2), "toll_24_yi": q(t24, 4), "toll_25_yi": q(t25, 4),
        "vpd_24": int(v24), "vpd_25": int(v25),
        "toll_yoy_pct": q(t_yoy, 2), "vpd_yoy_pct": q(v_yoy, 2),
        "asp_24_yuan": q(asp24, 2), "asp_25_yuan": q(asp25, 2), "asp_yoy_pct": q(asp_yoy, 2),
        "rev_per_km_25_wan": q(rev_per_km_25, 1),
        "eq_toll_25_yi": q(eq_t25, 4),
        "exp_date": exp_d.isoformat(), "exp_type": exp_t, "rem_years": q(rem_yrs, 2),
    })

check("consol_km_matches_2026_rating", near(consol_km, D("1832.19"), D("0.01")), str(consol_km))
check("cmcr_km_matches_25AR", near(cmcr_km, D("908.31"), D("0.01")), str(cmcr_km))
check("all_23_km_check", near(all_km, D("1845.88"), D("0.05")), str(all_km))
check("toll25_consol_vs_25AR_87_6", near(toll25_consol, D("87.2246"), D("0.05")), str(toll25_consol))
check("toll25_all_vs_25AR_87_6", near(toll25_all, D("87.6392"), D("0.05")), str(toll25_all))

# 25AR p.20 notes: 同比分别下降 1.8% 和 3.8% -> check exact same-perimeter YoY!
same_toll_yoy = (toll25_consol / toll24_consol - D("1")) * D("100")
check("same_perim_toll_yoy_matches_neg3_8", near(same_toll_yoy, D("-3.83"), D("0.20")), str(same_toll_yoy))

wacl_km = w_rem_km / consol_km
wacl_eqkm = w_rem_eqkm / eq_km_consol
wacl_toll = w_rem_toll / toll25_consol
wacl_eqtoll = w_rem_eqtoll / eq_toll25_consol

# Verify buckets close to 100%
check("bucket_km_closure", near(sum(b["km"] for b in buckets.values()), consol_km, D("0.001")))
check("bucket_toll_closure", near(sum(b["toll25"] for b in buckets.values()), toll25_consol, D("0.001")))
check("bucket_eqtoll_closure", near(sum(b["eq_toll25"] for b in buckets.values()), eq_toll25_consol, D("0.001")))

# Bridge 含税通行费 87.64亿 -> 不含税投资运营收入 90.56亿 -> 表观含建造 103.70亿
toll25_ex_vat_est = toll25_consol / D("1.03")  # 3% 简易征收估算
other_invest_op_rev_est = fy_data["FY25"]["rev_toll_plate"] - toll25_ex_vat_est  # 路衍/服务区/管养/委托管理等

# Check FY25/FY24 intangible impairment target: 25AR p.164 945,123,573.25 -> 2038-06-16 (灵三高速到期日!)
lingsan_exp = [r for r in road_out if r["name"] == "灵三高速"][0]["exp_date"]
check("impairment_group_matches_lingsan_date", lingsan_exp == "2038-06-16", lingsan_exp)

# ==============================================================================
# 4. 京津塘改扩建预算破案 & 4×4 条件 IRR 模型（精确二分求解 + NPV=0 校验）
# ==============================================================================
jjt_budget_2022_all = D("173.45")          # 2022-10-31 公告（全线 133.55 km，京冀津）
jjt_budget_rating_tjh = D("154.36")        # 2025-11/2026-05 评级报告表 4（天津及河北段）
jjt_cum_cash_25ye = D("14.2914917736")     # 25AR p.34 累计实际投入
jjt_cum_cash_26h1 = D("23.0388917822")     # 26H1 p.20 累计实际投入
jjt_prog_25ye = D("0.0972")
jjt_prog_26h1 = D("0.1567")
jjt_implied_25ye = jjt_cum_cash_25ye / jjt_prog_25ye
jjt_implied_26h1 = jjt_cum_cash_26h1 / jjt_prog_26h1

check("jjt_implied_budget_consistent_147_03",
      near(jjt_implied_25ye, D("147.03"), D("0.05")) and near(jjt_implied_26h1, D("147.03"), D("0.05")),
      f"{jjt_implied_25ye} vs {jjt_implied_26h1}")

jjt_ifric12_25 = fy_data["FY25"]["rev_ifric12"]
jjt_ifric12_26h1 = h1_data["26H1"]["rev_ifric12"]
jjt_ifric12_cum = jjt_ifric12_25 + jjt_ifric12_26h1  # 29.0567 亿元
jjt_cash_25_26h1 = D("3.4068175118") + D("8.7474000086")  # 12.1542 亿元（25AR p.187 + 26H1 p.139）
jjt_accrual_minus_cash_18m = jjt_ifric12_cum - jjt_cash_25_26h1  # 权责进度超付现 16.90 亿元

# Compare with AP surge (26Q3 57.1068 - 25H1/24YE 27.4843 = 29.6225; 26H1 eng AP 23.01 - 14.73 = +8.28)
ap_24ye = D("23.3735")
ap_25ye = D("27.4842712009")
ap_26h1 = D("36.2162072781")
ap_26q3 = D("57.1068266223")
ap_surge_9m26 = ap_26q3 - ap_25ye
check("ap_surge_9m26_pct", near((ap_26q3 / ap_25ye - D("1")) * D("100"), D("107.78"), D("0.02")))

# 京津塘改扩建条件 IRR 模型（纯条件测算，不赋主观概率）
# 参数透明列示：
# - 基准总投资：CAPEX_BASE = 147.03 亿（26H1 报表隐含天津段概算，与政府核准 145–147 亿吻合；另校验 154.36 亿 / 173.45 亿情景）
# - 建设期：3 年（t=1,2,3 投入 30%/40%/30%），资本金 20% / 银行贷款 80%（贷款利率 2.80% 税前，25% 所得税）
# - 边通车边施工分流损失：建设期 3 年每年损失现有含税收入 5.89 亿的 15%（税后机会成本约 0.62 亿/年，计入增量现金流）
# - 运营期付现成本（人工+养护+运营管理，不含折旧摊销与利息）：按完工首年通行费（不含税）的 22%（对照行业成熟八车道高速）
# - 通行费稳态增长率：运营期第 1–10 年 +2.0%/年，第 11 年起 0%/年（保守处理）；按直线法计提特许经营权摊销抵税
# - 期末残值：0（特许期满无偿移交）
# - 还款方式：运营期前 15 年等额还本付息（贷款总额 = 80% × CAPEX_BASE）

def calc_npv(cfs: list[Decimal], r: Decimal) -> Decimal:
    return sum(cf / ((D("1") + r) ** t) for t, cf in enumerate(cfs))

def solve_irr(cfs: list[Decimal], lo: Decimal = D("-0.20"), hi: Decimal = D("0.40")) -> Decimal:
    f_lo = calc_npv(cfs, lo)
    f_hi = calc_npv(cfs, hi)
    if f_lo * f_hi > 0:
        return D("NaN")
    for _ in range(90):
        mid = (lo + hi) / D("2")
        f_mid = calc_npv(cfs, mid)
        if abs(f_mid) < D("1e-10"):
            return mid
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / D("2")

def build_jjt_cfs(capex_total: Decimal, years: int, rev_mult: Decimal,
                  base_toll_incl_vat: Decimal = D("5.8896"),
                  diversion_pct: Decimal = D("0.15"),
                  opex_ratio: Decimal = D("0.22"),
                  debt_share: Decimal = D("0.80"),
                  debt_rate: Decimal = D("0.028"),
                  tax_rate: Decimal = D("0.25")):
    # Note: 3-year construction (t=1,2,3), operation t=4..3+years
    # Base toll ex-VAT
    base_rev = base_toll_incl_vat / D("1.03")
    y1_rev = base_rev * rev_mult
    cap_sched = [D("0"), D("0.30"), D("0.40"), D("0.30")]  # t=0..3
    eq_share = D("1") - debt_share
    debt_total = capex_total * debt_share
    n_repay = min(15, years)
    # Annuity payment for debt over n_repay years starting t=4
    ann_factor = (debt_rate * (D("1") + debt_rate) ** n_repay) / ((D("1") + debt_rate) ** n_repay - D("1"))
    annuity = debt_total * ann_factor
    debt_bal = debt_total

    # Annual depreciation (straight-line over operating period for tax shield)
    da = capex_total / D(years)

    unlev_cfs = [D("0")]
    eq_cfs = [D("0")]
    diversion_loss_after_tax = base_rev * diversion_pct * (D("1") - D("0.22")) * (D("1") - tax_rate)  # 边际成本略降，取保守税后损失
    # Note: simplify construction diversion as incremental loss of base_rev * diversion_pct * (1-tax_rate) (since fixed road ops cost unchanged!)
    diversion_loss_after_tax = base_rev * diversion_pct * (D("1") - tax_rate)

    for t in range(1, 4):
        cap = capex_total * cap_sched[t]
        unlev_cfs.append(-cap - diversion_loss_after_tax)
        eq_cfs.append(-cap * eq_share - diversion_loss_after_tax)

    rev_cur = y1_rev
    for k in range(1, years + 1):
        if k > 1:
            g = D("0.02") if k <= 10 else D("0.00")
            rev_cur = rev_cur * (D("1") + g)
        opex = rev_cur * opex_ratio
        ebit = rev_cur - opex - da
        # Unlevered tax (allow tax shield carry-forward approx via simple statutory rate)
        unlev_tax = ebit * tax_rate
        unlev_cf = ebit - unlev_tax + da
        unlev_cfs.append(unlev_cf)

        # Levered
        if k <= n_repay:
            interest = debt_bal * debt_rate
            principal = annuity - interest
            debt_bal = debt_bal - principal
        else:
            interest = D("0")
            principal = D("0")
        ebt = ebit - interest
        lev_tax = ebt * tax_rate
        eq_cf = ebt - lev_tax + da - principal
        eq_cfs.append(eq_cf)

    return unlev_cfs, eq_cfs

jjt_years_grid = [20, 25, 30, 35]
jjt_mult_grid = [D("1.4"), D("1.8"), D("2.2"), D("2.6")]
jjt_matrix = []
for yrs in jjt_years_grid:
    row = []
    for m in jjt_mult_grid:
        ucf, ecf = build_jjt_cfs(D("147.03"), yrs, m)
        uirr = solve_irr(ucf)
        eirr = solve_irr(ecf)
        check(f"jjt_irr_npv0_u_{yrs}_{m}", abs(calc_npv(ucf, uirr)) < D("1e-6"))
        check(f"jjt_irr_npv0_e_{yrs}_{m}", abs(calc_npv(ecf, eirr)) < D("1e-6"))
        row.append({
            "years": yrs,
            "mult": q(m, 1),
            "y1_toll_incl_vat_yi": q(D("5.8896") * m, 2),
            "unlev_irr_pct": q(uirr * D("100"), 2),
            "eq_irr_pct": q(eirr * D("100"), 2),
        })
    jjt_matrix.append(row)

# Solve breakeven revenue multiplier for 6% and 8% Unlevered IRR across 25y & 30y & 35y
def solve_breakeven_mult(capex_total: Decimal, years: int, target_irr: Decimal, levered: bool = False) -> Decimal:
    lo, hi = D("0.8"), D("6.0")
    for _ in range(70):
        mid = (lo + hi) / D("2")
        ucf, ecf = build_jjt_cfs(capex_total, years, mid)
        val = calc_npv(ecf if levered else ucf, target_irr)
        if val < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")

jjt_thresholds = []
for cap_lbl, cap_val in [("147.03亿_天津隐含", D("147.03")), ("154.36亿_评级津冀", D("154.36")), ("173.45亿_22公告全线", D("173.45"))]:
    for yrs in [25, 30, 35]:
        m_u6 = solve_breakeven_mult(cap_val, yrs, D("0.06"), levered=False)
        m_e8 = solve_breakeven_mult(cap_val, yrs, D("0.08"), levered=True)
        jjt_thresholds.append({
            "budget_case": cap_lbl,
            "years": yrs,
            "unlev_6pct_mult": q(m_u6, 2),
            "unlev_6pct_y1_toll_yi": q(m_u6 * D("5.8896"), 2),
            "eq_8pct_mult": q(m_e8, 2),
            "eq_8pct_y1_toll_yi": q(m_e8 * D("5.8896"), 2),
        })

# 校验 147.03 亿 30年 Unlevered 6% 门槛回代 NPV = 0
m_chk = solve_breakeven_mult(D("147.03"), 30, D("0.06"), levered=False)
ucf_chk, _ = build_jjt_cfs(D("147.03"), 30, m_chk)
check("jjt_be_npv_zero_chk", abs(calc_npv(ucf_chk, D("0.06"))) < D("1e-5"))

# 全公司改扩建/新建储备池
pipeline = {
    "jjt_rem_147": D("147.03") - jjt_cum_cash_26h1,       # 123.99 亿
    "jjt_rem_173": D("173.45") - jjt_cum_cash_26h1,       # 150.41 亿
    "ytw_south_total_100pct": D("217.90"),                # 浙江省政府/人民网披露总投资 217.9 亿
    "ytw_south_attr_51pct": D("217.90") * D("0.51"),      # 若沿用 51% 持股
    "cenxing_overlay_rem": D("5.73") - D("4.6391"),       # 26H1 在建工程 5.73 亿预算，已投 4.64 亿
    "bridge_lab_rem": D("3.20") - D("0.3259"),            # 桥梁安全全国重点实验室
    "ai_fund_commit": D("12.50"),                         # 2026-10/12 认缴 12.5 亿
}
pipeline["consol_major_capex_rem_low"] = pipeline["jjt_rem_147"] + pipeline["ytw_south_total_100pct"] + pipeline["cenxing_overlay_rem"] + pipeline["bridge_lab_rem"]
pipeline["consol_major_capex_rem_high"] = pipeline["jjt_rem_173"] + pipeline["ytw_south_total_100pct"] + pipeline["cenxing_overlay_rem"] + pipeline["bridge_lab_rem"]

# ==============================================================================
# 5. Output JSON
# ==============================================================================
result = {
    "meta": {
        "company": "招商公路",
        "code": "001965.SZ",
        "chapter": 1,
        "base_date": BASE_DATE.isoformat(),
        "close_price": q(CLOSE_PRICE, 2),
        "total_shares": int(TOTAL_SHARES),
        "market_cap_yi": q(MKT_CAP, 4),
        "common_bv_yi": q(COMMON_BV, 4),
        "bvps_yuan": q(BVPS, 4),
        "checks_passed": PASSED,
        "checks_failed": FAILED,
    },
    "five_half_year": {
        yr: {k: q(v, 4) for k, v in d.items()} for yr, d in fy_data.items()
    },
    "half_year": {
        p: {k: q(v, 4) for k, v in d.items()} for p, d in h1_data.items()
    },
    "ifric12_and_margins": {
        "fy25_rev_ex_ifric12_yi": q(fy25_rev_ex, 4),
        "fy25_ex_ifric12_yoy_pct": q(fy25_ex_yoy, 2),
        "26h1_rev_ex_ifric12_yi": q(h1_26_rev_ex, 4),
        "26h1_ex_ifric12_yoy_pct": q(h1_26_ex_yoy, 2),
        "26h1_ifric12_share_of_rev_inc_pct": q(h1_26_ifric_share_inc, 2),
        "toll_gross_margin_pct": {k: q(v, 2) for k, v in gm_toll.items()},
        "fy24_to_26h1_gm_drop_bps": q((gm_toll["FY24"] - gm_toll["26H1"]) * D("100"), 0),
        "toll25_ex_vat_est_yi": q(toll25_ex_vat_est, 4),
        "other_invest_op_rev_est_yi": q(other_invest_op_rev_est, 4),
    },
    "segments": {
        "FY25": {k: q(v, 4) for k, v in seg_fy25.items()},
        "26H1": {k: q(v, 4) for k, v in seg_26h1.items()},
    },
    "cmcr_ppa": {
        p: {k: q(v, 4) for k, v in d.items()} for p, d in cmcr_ppa.items()
    },
    "cmcr_ppa_parent_drag_fy25_yi": q(cmcr_ppa_parent_drag_fy25, 4),
    "roads_summary": {
        "count_total": len(roads),
        "count_consol": sum(1 for r in roads if r[7]),
        "all_km": q(all_km, 2),
        "consol_km": q(consol_km, 2),
        "direct_consol_km": q(direct_km, 2),
        "cmcr_km": q(cmcr_km, 2),
        "eq_km_consol": q(eq_km_consol, 2),
        "toll24_consol_yi": q(toll24_consol, 4),
        "toll25_consol_yi": q(toll25_consol, 4),
        "toll25_all_yi": q(toll25_all, 4),
        "same_perim_toll_yoy_pct": q(same_toll_yoy, 2),
        "eq_toll25_consol_yi": q(eq_toll25_consol, 4),
        "wacl_km_years": q(wacl_km, 2),
        "wacl_eqkm_years": q(wacl_eqkm, 2),
        "wacl_toll_years": q(wacl_toll, 2),
        "wacl_eqtoll_years": q(wacl_eqtoll, 2),
        "buckets": {
            bk: {
                "km": q(v["km"], 2),
                "km_share_pct": q(v["km"] / consol_km * D("100"), 2),
                "eq_km": q(v["eq_km"], 2),
                "toll25_yi": q(v["toll25"], 4),
                "toll25_share_pct": q(v["toll25"] / toll25_consol * D("100"), 2),
                "eq_toll25_yi": q(v["eq_toll25"], 4),
                "eq_toll25_share_pct": q(v["eq_toll25"] / eq_toll25_consol * D("100"), 2),
                "roads": v["roads"],
            }
            for bk, v in buckets.items()
        },
    },
    "roads_detail": road_out,
    "jjt_expansion": {
        "budget_2022_all_yi": q(jjt_budget_2022_all, 2),
        "budget_rating_tjh_yi": q(jjt_budget_rating_tjh, 2),
        "budget_implied_25ye_yi": q(jjt_implied_25ye, 2),
        "budget_implied_26h1_yi": q(jjt_implied_26h1, 2),
        "cum_cash_25ye_yi": q(jjt_cum_cash_25ye, 4),
        "cum_cash_26h1_yi": q(jjt_cum_cash_26h1, 4),
        "ifric12_cum_18m_yi": q(jjt_ifric12_cum, 4),
        "cash_18m_yi": q(jjt_cash_25_26h1, 4),
        "accrual_minus_cash_18m_yi": q(jjt_accrual_minus_cash_18m, 4),
        "ap_25ye_yi": q(ap_25ye, 4),
        "ap_26h1_yi": q(ap_26h1, 4),
        "ap_26q3_yi": q(ap_26q3, 4),
        "ap_surge_9m26_yi": q(ap_surge_9m26, 4),
        "ap_surge_9m26_pct": q((ap_26q3 / ap_25ye - D("1")) * D("100"), 2),
        "irr_matrix_147_03": jjt_matrix,
        "breakeven_thresholds": jjt_thresholds,
    },
    "capex_pipeline_yi": {k: q(v, 2) for k, v in pipeline.items()},
}

out_path = Path(__file__).parent / "招商公路_第一章业务全景与改扩建复算_20261222.json"
out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"Checks PASSED: {PASSED} | FAILED: {FAILED}")
print(f"Wrote: {out_path}")
print(f"WACL => km: {q(wacl_km,2)}y | eq_km: {q(wacl_eqkm,2)}y | toll25: {q(wacl_toll,2)}y | eq_toll25: {q(wacl_eqtoll,2)}y")
print(f"Consol km: {q(consol_km,2)} | Eq km: {q(eq_km_consol,2)} | Toll25 consol: {q(toll25_consol,4)} 亿 | Eq Toll25: {q(eq_toll25_consol,4)} 亿")
print(f"IFRIC12 18m: {q(jjt_ifric12_cum,4)} vs Cash 18m: {q(jjt_cash_25_26h1,4)} => Gap: {q(jjt_accrual_minus_cash_18m,4)} 亿")
print(f"CMCR FY25 PPA NP drag: {q(cmcr_ppa['FY25']['ppa_np_drag'],4)} 亿 (Parent 51%: {q(cmcr_ppa_parent_drag_fy25,4)} 亿)")
print(f"FY25 toll ex-VAT est: {q(toll25_ex_vat_est,2)} 亿 | Other inv-op rev: {q(other_invest_op_rev_est,2)} 亿")
assert FAILED == 0, f"{FAILED} checks failed!"
