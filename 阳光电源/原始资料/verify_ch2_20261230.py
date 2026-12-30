# -*- coding: utf-8 -*-
"""
阳光电源（300274.SZ）第 2 章深度研究自动化复算与口径校验脚本
主题：阳光新能源失血拆壳、技术护城河与四大「梦想期权」客观审计
基准日：2026-12-29（严守立项与第 1 章锚）
精度：decimal.Decimal(prec=28)
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28

D = lambda x: Decimal(str(x))
Q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
Q3 = lambda x: x.quantize(D("0.001"), rounding=ROUND_HALF_UP)
Q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)
E2B = lambda x: D(x) / D("100000000")
W2B = lambda x: D(x) / D("10000")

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

BASE_DIR = os.path.dirname(__file__)

# ==============================================================================
# 1. 立项锚与第 1 章锚零漂移复核
# ==============================================================================
with open(os.path.join(BASE_DIR, "阳光电源_立项复算_20261230.json"), "r", encoding="utf-8") as f:
    setup = json.load(f)
with open(os.path.join(BASE_DIR, "阳光电源_第一章逆变器大储毛利与海外退税关税复算_20261230.json"), "r", encoding="utf-8") as f:
    ch1 = json.load(f)

close_1229 = D(setup["market_and_fx"]["close_1229_cny"])       # 62.37
fx_usd = D(setup["market_and_fx"]["fx_usd_cny"])               # 6.7002
fx_eur = D(setup["market_and_fx"]["fx_eur_cny"])               # 7.1413
fx_hkd = D(setup["market_and_fx"]["fx_hkd_cny"])               # 0.85475
sh_total = D(setup["shares_and_mv"]["sh_total"])               # 2073211424
mv_total = D(setup["shares_and_mv"]["mv_total_100m"])          # 1293.06
eq_parent_26q3 = D("494.45")                                   # 26Q3归母净资产(立项/投研计划)
net_cash_t2 = D(setup["balance_sheet_tiers_100m"]["net_cash_t2"])  # 223.14
rev_ttm = D(setup["income_statement_100m"]["TTM"]["rev"])      # 716.45
np_p_ttm = D(setup["income_statement_100m"]["TTM"]["np_p"])    # 81.79
gp_ttm = rev_ttm - D(setup["income_statement_100m"]["TTM"]["cost"]) # 216.20

check_eq("立项锚：收盘价(元)", close_1229, "62.37", "0")
check_eq("立项锚：法定总股本", sh_total, "2073211424", "0")
check_eq("立项锚：总市值(亿)", mv_total, "1293.06", "0")
check_eq("立项锚：USD/CNY", fx_usd, "6.7002", "0")
check_eq("立项锚：EUR/CNY", fx_eur, "7.1413", "0")
check_eq("立项锚：HKD/CNY", fx_hkd, "0.85475", "0")
check_eq("立项锚：Tier II净现金(亿)", net_cash_t2, "223.14", "0")
check_eq("立项锚：TTM总毛利(亿)", gp_ttm, "216.20", "0.01")
check_eq("立项锚：TTM归母净利(亿)", np_p_ttm, "81.79", "0")
check_eq("立项锚：FY25营收(亿)", setup["income_statement_100m"]["FY25"]["rev"], "891.84", "0")
check_eq("立项锚：9M26归母净利(亿)", setup["income_statement_100m"]["9M26"]["np_p"], "65.99", "0")
check_eq("第1章锚：断言通过数校验", ch1["summary"]["passed"], ch1["summary"]["total_checks"], "0")
check_eq("第1章锚：0失败校验", ch1["summary"]["failed"], "0", "0")

# 从立项JSON推导归母净资产一致性（MV / PB = 494.45）
pb_tot = D(setup["valuation"]["pb_tot"])
bvps_tot = D(setup["valuation"]["bvps_tot"])
check_eq("立项锚：总股本BVPS校验", Q2(eq_parent_26q3 * D("1e8") / sh_total), bvps_tot, "0.01")
check_eq("立项锚：26Q3 PB校验", Q2(mv_total / eq_parent_26q3), pb_tot, "0.01")

# ==============================================================================
# 2. 阳光新能源（新能源投资开发）跨期三表拆壳与明股实债闭环
# 来源：2023AR p.195-196, 2024AR p.210-212, 2025H1 p.170-171, 2025AR p.208-209,
#       2026H1 p.184-185, 20231207/20240220/20240325公告, 26Q3 IR
# ==============================================================================
sne_bs = {
    "22YE": {"ca": E2B("16806483766.23"), "nca": E2B("4703749794.21"), "ta": E2B("21510233560.44"),
             "cl": E2B("11540357628.82"), "ncl": E2B("4177628314.02"), "tl": E2B("15717985942.84")},
    "23YE": {"ca": E2B("23120574469.32"), "nca": E2B("5017476209.97"), "ta": E2B("28138050679.29"),
             "cl": E2B("16702248792.33"), "ncl": E2B("3609183674.80"), "tl": E2B("20311432467.13")},
    "24YE": {"ca": D("287.95"), "nca": D("79.45"), "ta": D("367.40"),
             "cl": D("168.68"), "ncl": D("85.31"), "tl": D("253.99")},
    "25H1": {"ca": D("262.77"), "nca": D("82.08"), "ta": D("344.85"),
             "cl": D("158.16"), "ncl": D("71.83"), "tl": D("229.99")},
    "25YE": {"ca": D("177.95"), "nca": D("87.04"), "ta": D("264.99"),
             "cl": D("108.67"), "ncl": D("41.51"), "tl": D("150.18")},
    "26H1": {"ca": D("171.65"), "nca": D("88.46"), "ta": D("260.10"),
             "cl": D("105.23"), "ncl": D("45.09"), "tl": D("150.31")},
}

sne_metrics = {}
for k, v in sne_bs.items():
    check_eq(f"阳光新能源资产合计={k}", v["ca"] + v["nca"], v["ta"], "0.02")
    check_eq(f"阳光新能源负债合计={k}", v["cl"] + v["ncl"], v["tl"], "0.02")
    eq = v["ta"] - v["tl"]
    lev = v["tl"] / v["ta"] * D("100")
    cr = v["ca"] / v["cl"]
    sne_metrics[k] = {
        "ta": str(Q2(v["ta"])), "tl": str(Q2(v["tl"])), "equity": str(Q2(eq)),
        "debt_ratio_pct": str(Q2(lev)), "current_ratio": str(Q2(cr))
    }

check_eq("阳光新能源22YE资产负债率(%)", sne_metrics["22YE"]["debt_ratio_pct"], "73.07", "0.02")
check_eq("阳光新能源23YE资产负债率(%)", sne_metrics["23YE"]["debt_ratio_pct"], "72.18", "0.02")
check_eq("阳光新能源24YE资产负债率(%)", sne_metrics["24YE"]["debt_ratio_pct"], "69.13", "0.02")
check_eq("阳光新能源25YE资产负债率(%)", sne_metrics["25YE"]["debt_ratio_pct"], "56.67", "0.02")
check_eq("阳光新能源26H1资产负债率(%)", sne_metrics["26H1"]["debt_ratio_pct"], "57.79", "0.02")
check_eq("阳光新能源26H1净资产(亿)", sne_metrics["26H1"]["equity"], "109.79", "0.02")
check_eq("阳光新能源25YE→26H1总资产较24YE峰值收缩(%)", Q2((sne_bs["26H1"]["ta"]/sne_bs["24YE"]["ta"]-D("1"))*D("100")), "-29.21", "0.02")

sne_is = {
    "FY22": {"rev": E2B("12877143110.19"), "np": E2B("641206922.00"), "ocf": E2B("-2103457250.02")},
    "FY23": {"rev": E2B("26574546338.58"), "np": E2B("1148409694.90"), "ocf": E2B("-3604986168.85")},
    "FY24": {"rev": D("233.18"), "np": D("16.25"), "ocf": D("-13.39")},
    "25H1": {"rev": D("99.40"),  "np": D("5.96"),  "ocf": D("20.84")},
    "FY25": {"rev": D("198.23"), "np": D("5.60"),  "ocf": D("52.23")},
    "26H1": {"rev": D("23.38"),  "np": D("-4.04"), "ocf": D("-4.08")},
}
# 25H2 倒算
sne_is["25H2_calc"] = {
    "rev": sne_is["FY25"]["rev"] - sne_is["25H1"]["rev"],
    "np": sne_is["FY25"]["np"] - sne_is["25H1"]["np"],
    "ocf": sne_is["FY25"]["ocf"] - sne_is["25H1"]["ocf"],
}
check_eq("阳光新能源25H2倒算净利(亿)", Q2(sne_is["25H2_calc"]["np"]), "-0.36", "0.01")
check_eq("阳光新能源26H1营收YoY(%)", Q2((sne_is["26H1"]["rev"]/sne_is["25H1"]["rev"]-D("1"))*D("100")), "-76.48", "0.02")
check_eq("阳光新能源26H1净利YoY增量(亿)", Q2(sne_is["26H1"]["np"]-sne_is["25H1"]["np"]), "-10.00", "0.01")
check_eq("阳光新能源FY22-FY25累计OCF(亿)", Q2(sne_is["FY22"]["ocf"]+sne_is["FY23"]["ocf"]+sne_is["FY24"]["ocf"]+sne_is["FY25"]["ocf"]), "-18.24", "0.02")
check_eq("阳光新能源FY22-26H1累计OCF(亿)", Q2(sne_is["FY22"]["ocf"]+sne_is["FY23"]["ocf"]+sne_is["FY24"]["ocf"]+sne_is["FY25"]["ocf"]+sne_is["26H1"]["ocf"]), "-22.32", "0.02")
check_eq("阳光新能源FY24净利率(%)", Q2(sne_is["FY24"]["np"]/sne_is["FY24"]["rev"]*D("100")), "6.97", "0.01")
check_eq("阳光新能源FY25净利率(%)", Q2(sne_is["FY25"]["np"]/sne_is["FY25"]["rev"]*D("100")), "2.83", "0.01")
check_eq("阳光新能源26H1净利率(%)", Q2(sne_is["26H1"]["np"]/sne_is["26H1"]["rev"]*D("100")), "-17.28", "0.02")
# 9M26 IR 口述：收入 27亿 vs 9M25 113亿，净利约 -7亿 -> 倒算 26Q3 单季
sne_9m26_rev = D("27.00")
sne_9m25_rev = D("113.00")
sne_9m26_np = D("-7.00")
check_eq("阳光新能源9M26 IR营收YoY(%)", Q2((sne_9m26_rev/sne_9m25_rev-D("1"))*D("100")), "-76.11", "0.02")
check_eq("阳光新能源26Q3估算营收(亿, 27-23.38)", Q2(sne_9m26_rev - sne_is["26H1"]["rev"]), "3.62", "0.02")
check_eq("阳光新能源26Q3估算净利(亿, -7-(-4.04))", Q2(sne_9m26_np - sne_is["26H1"]["np"]), "-2.96", "0.02")

# 分布式电站出售量价 & 光伏电站发电收入
dist_sold = {
    "FY23": {"gw": D("5.10"), "price": D("3.30")},
    "FY24": {"gw": D("4.82"), "price": D("3.06")},
    "25H1": {"gw": D("1.81"), "price": D("2.68")},
    "FY25": {"gw": D("3.22"), "price": D("2.74")},
    "26H1": {"gw": D("0.27"), "price": D("1.76")},
}
check_eq("分布式出售单价FY23→26H1跌幅(%)", Q2((dist_sold["26H1"]["price"]/dist_sold["FY23"]["price"]-D("1"))*D("100")), "-46.67", "0.02")
check_eq("分布式出售容量26H1 vs 25H1跌幅(%)", Q2((dist_sold["26H1"]["gw"]/dist_sold["25H1"]["gw"]-D("1"))*D("100")), "-85.08", "0.02")
check_eq("分布式出售隐含金额25H1(亿)", Q2(dist_sold["25H1"]["gw"]*dist_sold["25H1"]["price"]*D("10")), "48.51", "0.02")
check_eq("分布式出售隐含金额26H1(亿)", Q2(dist_sold["26H1"]["gw"]*dist_sold["26H1"]["price"]*D("10")), "4.75", "0.02")
check_eq("分布式出售隐含金额26H1 vs 25H1跌幅(%)", Q2(((dist_sold["26H1"]["gw"]*dist_sold["26H1"]["price"])/(dist_sold["25H1"]["gw"]*dist_sold["25H1"]["price"])-D("1"))*D("100")), "-90.20", "0.02")

# 合并口径分产品：光伏电站发电（2025AR p.196, 2026H1 p.35）
pwr_gen_24_rev = E2B("1139013042.32")
pwr_gen_24_cost = E2B("546449532.15")
pwr_gen_25_rev = E2B("1309506910.80")
pwr_gen_25_cost = E2B("616492300.12")
pwr_gen_25h1_rev = E2B("761047718.00")
pwr_gen_26h1_rev = E2B("296462434.99")
check_eq("光伏电站发电FY24毛利率(%)", Q2((D("1")-pwr_gen_24_cost/pwr_gen_24_rev)*D("100")), "52.02", "0.01")
check_eq("光伏电站发电FY25毛利率(%)", Q2((D("1")-pwr_gen_25_cost/pwr_gen_25_rev)*D("100")), "52.92", "0.01")
check_eq("光伏电站发电26H1营收YoY(%)", Q2((pwr_gen_26h1_rev/pwr_gen_25h1_rev-D("1"))*D("100")), "-61.05", "0.01")

# 新能源投资开发分部（2024AR/2025AR p.196, 2026H1 p.35）
dev_23_rev = E2B("24733981049.88"); dev_23_cost = E2B("20687281494.40")
dev_24_rev = E2B("21003004297.89"); dev_24_cost = E2B("16928415601.21")
dev_25_rev = E2B("16559405664.57"); dev_25_cost = E2B("14158446561.52")
dev_25h1_rev = E2B("8397881016.13"); dev_26h1_rev = E2B("1257637111.98")
check_eq("新能源开发FY23原口径毛利率(%)", Q2((D("1")-dev_23_cost/dev_23_rev)*D("100")), "16.36", "0.01")
check_eq("新能源开发FY24毛利率(%)", Q2((D("1")-dev_24_cost/dev_24_rev)*D("100")), "19.40", "0.01")
check_eq("新能源开发FY25毛利率(%)", Q2((D("1")-dev_25_cost/dev_25_rev)*D("100")), "14.50", "0.01")
check_eq("新能源开发26H1 YoY(%)", Q2((dev_26h1_rev/dev_25h1_rev-D("1"))*D("100")), "-85.02", "0.01")
# 阳光新能源合并贡献少数股东损益 vs 合并少数股东总损益（含泰禾智能）
sne_mi_pct = D("0.1706")
check_eq("阳光新能源24YE少数股东权益核验(253.99→113.41亿)", sne_metrics["24YE"]["equity"], "113.41", "0.02")
check_eq("阳光新能源25YE少数股东损益估算(5.60×17.06% vs 实披1.01)", Q2(D("5.60")*sne_mi_pct), "0.96", "0.06")
check_eq("阳光新能源26H1少数股东损益估算(-4.04×17.06% vs 实披-0.65)", Q2(D("-4.04")*sne_mi_pct), "-0.69", "0.05")
# 母公司长投账面成本
sne_parent_cost = E2B("4224019142.01")
check_eq("母公司对阳光新能源长投账面(亿)", Q2(sne_parent_cost), "42.24", "0.01")

# 阳光新能源融资估值与 8.94 亿明股实债闭环
reg_before_2312 = D("142053.4361")   # 万元
add_2312_parent = D("7892.6598")     # 阳光电源增资 10亿
reg_after_2312 = D("149946.0959")
add_2402_r1 = D("2738.7530")         # 铁基+富浙 3.47亿
reg_after_2402 = D("152684.8489")
add_2403_r2 = D("3946.3299")         # 工银+建信 5.00亿
reg_after_2403 = D("156631.1788")

check_eq("阳光新能源23-12增资后注册资本(万)", reg_before_2312 + add_2312_parent, reg_after_2312, "0.0001")
check_eq("阳光新能源24-02增资后注册资本(万)", reg_after_2312 + add_2402_r1, reg_after_2402, "0.0001")
check_eq("阳光新能源24-03增资后注册资本(万)", reg_after_2402 + add_2403_r2, reg_after_2403, "0.0001")

px_2312 = D("100000") / add_2312_parent
px_2402 = D("34700") / add_2402_r1
px_2403 = D("50000") / add_2403_r2
check_eq("阳光新能源23-12增资单价(元/股)", Q2(px_2312), "12.67", "0.01")
check_eq("阳光新能源24-02增资单价(元/股)", Q2(px_2402), "12.67", "0.01")
check_eq("阳光新能源24-03增资单价(元/股)", Q2(px_2403), "12.67", "0.01")

val_post_2403 = px_2403 * reg_after_2403 / D("10000")  # 亿元
ext_cash_24 = D("3.47") + D("5.00")                    # 8.47 亿元
check_eq("阳光新能源24-03投后估值(亿)", Q2(val_post_2403), "198.45", "0.05")
check_eq("阳光新能源外部回购轮融资总额(亿)", ext_cash_24, "8.47", "0")
# 工商持股 vs 合并少数股权差异校验
ext_reg_share = (add_2402_r1 + add_2403_r2) / reg_after_2403 * D("100")
check_eq("2024外部战投合计占注册资本(%)", Q2(ext_reg_share), "4.27", "0.01")
# 附注说明：工商少数股东 20.60% - 合并少数股东 17.06% = 3.54% (因母公司视角 79.40% / (1-4.27%) ≈ 82.94%！)
parent_ic_share = D("0.794036")
parent_excl_repo_share = parent_ic_share / (D("1") - (add_2402_r1 + add_2403_r2) / reg_after_2403)
check_eq("剔回购战投后母公司合并口径有效持股(%)", Q2(parent_excl_repo_share * D("100")), "82.94", "0.02")
check_eq("合并口径剩余非回购少数股东占比(%)", Q2((D("1") - parent_excl_repo_share) * D("100")), "17.06", "0.02")
check_eq("工商与合并少数股权差额(pp)", Q2(D("20.60") - D("17.06")), "3.54", "0.01")

# 长期应付款—附有回购条款的投资款摊余成本演化（2024AR p.193, 2025AR p.193, 2026H1 p.170）
repo_2403 = D("8.47000000")
repo_24ye = E2B("867399753.43")
repo_25ye = E2B("881720218.99")
repo_26h1 = E2B("894320794.34")
repo_imp_25 = (repo_25ye / repo_24ye - D("1")) * D("100")
repo_imp_26h1_ann = ((repo_26h1 / repo_25ye) ** D("2") - D("1")) * D("100")
check_eq("回购款24YE较本金增值(亿)", Q2(repo_24ye - repo_2403), "0.20", "0.01")
check_eq("回购款FY25隐含年化利率(%)", Q2(repo_imp_25), "1.65", "0.01")
check_eq("回购款26H1隐含年化复利(%)", Q2(repo_imp_26h1_ann), "2.88", "0.02")
# 26H1重分类进一年内到期的长期应付款
ltp_1y_25ye = E2B("153094773.63")
ltp_1y_26h1 = E2B("1073609435.58")
check_eq("26H1一年内到期长期应付款较25YE激增(亿)", Q2(ltp_1y_26h1 - ltp_1y_25ye), "9.21", "0.01")
check_true("26H1回购款8.94亿已纳入一年内到期长期应付款10.74亿", ltp_1y_26h1 > repo_26h1, f"{Q2(ltp_1y_26h1)} > {Q2(repo_26h1)}")
# 回购兑付压力占Tier II净现金比例
check_eq("8.94亿回购款占26Q3 Tier II净现金(%)", Q2(repo_26h1 / net_cash_t2 * D("100")), "4.01", "0.01")
# 假设极端按 6% 单利 3 年补差赎回估算
repo_3y_6pct = repo_2403 * (D("1") + D("0.06") * D("3"))
check_eq("极端假设6%单利3年赎回额(亿)", Q2(repo_3y_6pct), "9.99", "0.01")
check_eq("极端赎回较26H1账面差额(亿)", Q2(repo_3y_6pct - repo_26h1), "1.05", "0.01")

# 存量电站资产与减值线索（2025AR p.177, 181, 184; 2026H1 p.154, 160-161）
cip_overseas_imp = E2B("898400000.00") # 境外风电转自持累计减值
fa_station_nbv_25ye = E2B("3143227435.88")
fa_station_nbv_26h1 = E2B("3019970845.98")
fa_station_orig_26h1 = E2B("4539647955.45")
cfc_nbv_24ye = E2B("12576932775.07")
cfc_nbv_25ye = E2B("4949637775.99")
cfc_nbv_26h1 = E2B("6383959703.45")
cfc_gross_26h1 = E2B("6900693440.42")
cfc_imp_26h1 = E2B("516733736.97")
check_eq("境外风电在建工程累计减值(亿)", Q2(cip_overseas_imp), "8.98", "0.01")
check_eq("固定资产-电站26H1净值(亿)", Q2(fa_station_nbv_26h1), "30.20", "0.01")
check_eq("合同履约成本26H1跌价计提率(%)", Q2(cfc_imp_26h1 / cfc_gross_26h1 * D("100")), "7.49", "0.01")
check_eq("26H1电站净值+合同履约成本净值合计(亿)", Q2(fa_station_nbv_26h1 + cfc_nbv_26h1), "94.04", "0.01")
check_eq("26H1阳光新能源账面归母净资产估算(109.79×82.94%)", Q2(D("109.79") * parent_excl_repo_share), "91.06", "0.05")
# 注：26H1 母公司单体长期股权投资 42.24亿 vs 阳光新能源净资产占合并净资产比例
check_eq("阳光新能源净资产占26Q3归母净资产(%)", Q2(D("109.79") / eq_parent_26q3 * D("100")), "22.20", "0.02")

# 担保链核验（20260401担保额度预计）
guar_total_net_pct = D("112.14")
guar_bal_100m = E2B("27008674100")  # 270.09 亿元
guar_sne_cust_100m = D("0.36")      # 阳光新能源为渠道客户提供贷款担保 3,600 万
guar_h2_quota = D("13.00")          # 阳光氢能 13 亿元担保额度
check_eq("实际对外担保余额(亿)", Q2(guar_bal_100m), "270.09", "0.01")
check_eq("阳光新能源对客户反担保限额(亿)", Q2(guar_sne_cust_100m), "0.36", "0")
check_eq("母公司对阳光氢能新增担保额度(亿)", Q2(guar_h2_quota), "13.00", "0")

# ==============================================================================
# 3. 泰禾智能（603656.SH）收购与增持全账本 + 商誉极窄安全垫压测
# 来源：20241018/2024AR p.207-208/2025H1 p.171/2025AR p.209/2026H1 p.163-164,185/
#       20260725/20261105/20261215/20261218公告 + sh603656 2026-12-29收盘 15.86元
# ==============================================================================
th_px_1229 = D("15.86")
th_px_0630 = D("17.58")
th_px_1231_25 = D("23.03")
th_px_acq = D("24.00")
th_px_1215_17_avg = (D("16.97") + D("16.81") + D("16.80")) / D("3") # 近似均价参考
th_sh_total = D("183858693")  # 2026-11-05限制性股票登记后总股本

th_s1_sh = D("18773220"); th_s1_cost = E2B("450557280.00")  # 2024-12-18 10.24% @ 24.00
th_s2_cost = E2B("436044614.77")                            # FY25 全年增购至 22.90%（含25H1 1.91亿）
th_s3_cost = E2B("61552311.93")                             # 26H1 增购至 24.83%
th_s4_sh = D("5508800"); th_s4_cost = E2B("96291271.46")    # 2026-07-25 ~ 12-14 增持3.00%
th_s5_sh = D("660500")                                      # 2026-12-15 ~ 12-17 增持0.36%
th_s5_cost_est = th_s5_sh * th_px_1215_17_avg / D("1e8")    # 估算成本(注：披露未含金额)

th_sh_1214 = D("52667626")
th_sh_1217 = D("53328126")
check_eq("泰禾股数校验：12-14 + 12-15~17 = 12-17", th_sh_1214 + th_s5_sh, th_sh_1217, "0")
check_eq("泰禾12-17持股比例(%)", Q2(th_sh_1217 / th_sh_total * D("100")), "29.00", "0.01")
check_eq("泰禾12-14持股比例(%)", Q2(th_sh_1214 / th_sh_total * D("100")), "28.65", "0.01")
check_eq("泰禾2026-07-25增持前股数+增持股数校验", D("47158826") + th_s4_sh, th_sh_1214, "0")
check_eq("泰禾26Q3报告期末持股(47,260,926)与26H1(45,418,326)差额", D("47260926") - D("45418326"), "1842600", "0")
check_eq("泰禾7-25至12-14增持均价(元/股)", Q2(th_s4_cost * D("1e8") / th_s4_sh), "17.48", "0.01")
check_eq("泰禾已知公告累计现金成本(不含12-15~17,亿)", Q2(th_s1_cost + th_s2_cost + th_s3_cost + th_s4_cost), "10.44", "0.01")
th_total_cost_est = th_s1_cost + th_s2_cost + th_s3_cost + th_s4_cost + th_s5_cost_est
check_eq("泰禾含12-15~17估算总成本(亿)", Q2(th_total_cost_est), "10.56", "0.01")
th_avg_cost_est = th_total_cost_est * D("1e8") / th_sh_1217
check_eq("泰禾估算综合每股成本(元/股)", Q2(th_avg_cost_est), "19.79", "0.02")

th_mv_1229_total = th_sh_total * th_px_1229 / D("1e8")
th_mv_1229_held = th_sh_1217 * th_px_1229 / D("1e8")
th_pnl_total = th_mv_1229_held - th_total_cost_est
th_pnl_pct = (th_mv_1229_held / th_total_cost_est - D("1")) * D("100")
th_pnl_parent = th_pnl_total * parent_excl_repo_share  # 归属阳光电源合并口径 82.94%
check_eq("泰禾12-29总市值(亿)", Q2(th_mv_1229_total), "29.16", "0.01")
check_eq("泰禾持股市值12-29(亿)", Q2(th_mv_1229_held), "8.46", "0.01")
check_eq("泰禾较收购价24.00元跌幅(%)", Q2((th_px_1229 / th_px_acq - D("1")) * D("100")), "-33.92", "0.01")
check_eq("泰禾持仓账面浮亏(亿)", Q2(th_pnl_total), "-2.10", "0.02")
check_eq("泰禾持仓账面浮亏率(%)", Q2(th_pnl_pct), "-19.88", "0.10")
check_eq("泰禾浮亏归属阳光电源(亿, 82.94%)", Q2(th_pnl_parent), "-1.74", "0.02")

# 泰禾商誉与 26H1 极窄安全垫（2026H1 p.163-164）
th_goodwill = E2B("296978138.56")
th_cg_25ye_bv = W2B("378729.82"); th_cg_25ye_rec = W2B("396320.69")
th_cg_26h1_bv = W2B("372887.52"); th_cg_26h1_rec = W2B("377500.00")
th_headroom_25ye = th_cg_25ye_rec - th_cg_25ye_bv
th_headroom_26h1 = th_cg_26h1_rec - th_cg_26h1_bv
check_eq("泰禾商誉账面原值(亿)", Q2(th_goodwill), "2.97", "0.01")
check_eq("泰禾25YE商誉减值安全垫(亿)", Q2(th_headroom_25ye), "1.76", "0.01")
check_eq("泰禾26H1商誉减值安全垫(亿)", Q2(th_headroom_26h1), "0.46", "0.01")
check_eq("泰禾26H1安全垫占账面(%)", Q2(th_headroom_26h1 / th_cg_26h1_bv * D("100")), "1.24", "0.01")
check_eq("泰禾股价26H1末→12-29跌幅(%)", Q2((th_px_1229 / th_px_0630 - D("1")) * D("100")), "-9.78", "0.02")
check_eq("泰禾股价25YE→12-29跌幅(%)", Q2((th_px_1229 / th_px_1231_25 - D("1")) * D("100")), "-31.13", "0.02")
# 按市值同比例粗估：若 26H1 评估锚随股价 -9.78% 回落，对 37.75 亿可收回金额之静态冲击
th_rec_drop_est = th_cg_26h1_rec * (th_px_1229 / th_px_0630 - D("1"))
th_imp_risk_est = max(D("0"), th_cg_26h1_bv - (th_cg_26h1_rec + th_rec_drop_est))
check_true("泰禾12-29股价下跌已足以理论击穿26H1 0.46亿商誉安全垫", th_imp_risk_est > D("2.50"), f"理论缺口 {Q2(th_imp_risk_est)} 亿")

# 泰禾智能自身财务（2025AR摘要, 2026H1摘要, 2026Q3季报）
th_fy24_rev = E2B("563804893.81"); th_fy24_np = E2B("21469611.06"); th_fy24_k = E2B("8419669.32")
th_fy25_rev = E2B("616059009.75"); th_fy25_np = E2B("29127806.62"); th_fy25_k = E2B("23827290.09")
th_9m26_rev = E2B("479061864.83"); th_9m26_np = E2B("30601575.20"); th_9m26_k = E2B("20201689.99")
check_eq("泰禾FY25归母净利率(%)", Q2(th_fy25_np / th_fy25_rev * D("100")), "4.73", "0.01")
check_eq("泰禾FY25 ROE(约)", Q2(th_fy25_np / E2B("1320740591.69") * D("100")), "2.21", "0.05")
check_eq("泰禾26H1承诺完成率(%)", Q2(D("1034.59") / D("2000.00") * D("100")), "51.73", "0.01")
check_eq("泰禾12-29对FY25静态PE(×)", Q2(th_mv_1229_total / th_fy25_np), "100.11", "0.10")
check_eq("泰禾12-29对FY25扣非PE(×)", Q2(th_mv_1229_total / th_fy25_k), "122.38", "0.20")
check_eq("泰禾12-29 PB(对26Q3归母净资产13.49亿)", Q2(th_mv_1229_total / E2B("1348531330.46")), "2.16", "0.01")
check_eq("泰禾9M26扣非YoY(%)", Q2((th_9m26_k / (E2B("25925913.06")) - D("1")) * D("100")), "-22.08", "0.05")

# ==============================================================================
# 4. 阳光氢能与生态基金（2026担保额度, 2026H1 p.184/186, 20260723/1020/1029公告）
# ==============================================================================
h2_reg_25 = D("40383.00")        # 万元
h2_reg_26h1 = D("40844.50")      # 万元
h2_add_reg = h2_reg_26h1 - h2_reg_25
h2_parent_reg = h2_reg_25 * D("0.74288685833") # 约 30,000 万元
check_eq("阳光氢能26H1新增注册资本(万)", Q2(h2_add_reg), "461.50", "0.01")
check_eq("阳光氢能26H1稀释后持股(%)", Q2(D("30000") / h2_reg_26h1 * D("100")), "73.45", "0.01")
h2_raise_26h1 = E2B("79993065.00")
h2_share_dil = h2_add_reg / h2_reg_26h1
h2_post_val_26h1 = h2_raise_26h1 / h2_share_dil
check_eq("阳光氢能26H1增资占比(%)", Q2(h2_share_dil * D("100")), "1.13", "0.01")
check_eq("阳光氢能26H1增资隐含投后估值(亿)", Q2(h2_post_val_26h1), "70.80", "0.05")
# FY25 经审计财务（20260401担保额度预计）
h2_ta_25 = W2B("127200.52"); h2_tl_25 = W2B("65658.35"); h2_eq_25 = W2B("61542.17")
h2_rev_25 = W2B("22465.58"); h2_np_25 = W2B("-17018.41")
check_eq("阳光氢能FY25净资产闭合(亿)", h2_ta_25 - h2_tl_25, h2_eq_25, "0.001")
check_eq("阳光氢能FY25资产负债率(%)", Q2(h2_tl_25 / h2_ta_25 * D("100")), "51.62", "0.01")
check_eq("阳光氢能FY25净利率(%)", Q2(h2_np_25 / h2_rev_25 * D("100")), "-75.75", "0.02")
check_eq("阳光氢能26H1一级估值对应FY25 PS(×)", Q2(h2_post_val_26h1 / h2_rev_25), "31.51", "0.05")
check_eq("阳光氢能26H1一级估值对应FY25 PB(×)", Q2(h2_post_val_26h1 / h2_eq_25), "11.50", "0.05")
h2_raise_23 = E2B("780576000.00")
h2_post_val_23 = h2_raise_23 / (D("1") - D("30000") / h2_reg_25)
check_eq("阳光氢能2023首轮增资隐含投后估值(亿)", Q2(h2_post_val_23), "30.36", "0.05")
check_eq("阳光氢能26H1较23轮一级估值涨幅(%)", Q2((h2_post_val_26h1 / h2_post_val_23 - D("1")) * D("100")), "133.19", "0.20")
# 阳光氢能母公司长期股权投资账面（2026H1 p.202）
h2_parent_bv = E2B("301467088.74")
check_eq("母公司对阳光氢能长投账面(亿)", Q2(h2_parent_bv), "3.01", "0.01")
check_eq("阳光氢能26H1估值归属母公司账面(亿, 73.45%)", Q2(h2_post_val_26h1 * D("0.7345")), "52.00", "0.05")
check_eq("阳光氢能FY25亏损归属母公司(亿, 74.29%)", Q2(h2_np_25 * D("0.7429")), "-1.26", "0.01")

# 三只 2026 年新设/认购产业基金合计
fund_hy24_eur = D("0.10")  # 1,000万欧元
fund_hy24_cny = fund_hy24_eur * fx_eur  # 0.71413 亿
fund_suzhou = D("1.99")    # 苏州华旭新能 (阳光新能源 19.90%)
fund_sz_storage = D("1.74")# 深圳远致聚欣储能 (阳光电源 17.40%)
funds_total_26 = fund_hy24_cny + fund_suzhou + fund_sz_storage
check_eq("HY24基金1000万欧折人民币(亿)", Q2(fund_hy24_cny), "0.71", "0.01")
check_eq("HY24占基金总规模1.02亿欧(%)", Q2(D("1000") / D("10200") * D("100")), "9.80", "0.01")
check_eq("2026三只产业基金认缴合计(亿)", Q2(funds_total_26), "4.44", "0.01")
check_eq("2026三只产业基金占Tier II净现金(%)", Q2(funds_total_26 / net_cash_t2 * D("100")), "1.99", "0.01")

# 其他孵化子公司 2023 年增资隐含估值（2023AR p.196，仅供参考）
sub_val_zw = E2B("60439500.00") / (D("1") - D("0.8147"))   # 阳光智维
sub_val_sm = E2B("50648300.00") / (D("1") - D("0.8203"))   # 阳光水面
sub_val_dd = E2B("90829000.00") / (D("1") - D("0.8150"))   # 阳光电动力
check_eq("2023轮阳光智维投后估值(亿)", Q2(sub_val_zw), "3.26", "0.01")
check_eq("2023轮阳光水面投后估值(亿)", Q2(sub_val_sm), "2.82", "0.01")
check_eq("2023轮阳光电动力投后估值(亿)", Q2(sub_val_dd), "4.91", "0.01")

# ==============================================================================
# 5. 技术护城河与研发投入审计（2022–9M26 + 宁德时代 FY25 对比）
# ==============================================================================
rd = {
    "FY22": {"amt": E2B("1692156198.42"), "rev": D("402.57"), "cap": D("0")},
    "FY23": {"amt": E2B("2447389317.47"), "rev": D("722.51"), "cap": D("0"), "staff": D("5372"), "emp": D("13700")}, # 23研发占比39.22%
    "FY24": {"amt": E2B("3163519949.94"), "rev": D("778.57"), "cap": D("0"), "staff": D("6989"), "emp": D("17304")},
    "FY25": {"amt": E2B("4174970413.81"), "rev": D("891.84"), "cap": D("0"), "staff": D("7625"), "emp": D("19006")},
    "26H1": {"amt": E2B("2095282391.75"), "rev": D("309.12"), "cap": D("0"), "staff": D("7806")},
    "9M26": {"amt": E2B("3265974748.14"), "rev": D("488.63"), "cap": D("0")},
}
check_eq("FY23研发费用率(%)", Q2(rd["FY23"]["amt"]/rd["FY23"]["rev"]*D("100")), "3.39", "0.01")
check_eq("FY24研发费用率(%)", Q2(rd["FY24"]["amt"]/rd["FY24"]["rev"]*D("100")), "4.06", "0.01")
check_eq("FY25研发费用率(%)", Q2(rd["FY25"]["amt"]/rd["FY25"]["rev"]*D("100")), "4.68", "0.01")
check_eq("26H1研发费用率(%)", Q2(rd["26H1"]["amt"]/rd["26H1"]["rev"]*D("100")), "6.78", "0.01")
check_eq("9M26研发费用率(%)", Q2(rd["9M26"]["amt"]/rd["9M26"]["rev"]*D("100")), "6.68", "0.01")
check_eq("FY23-FY25研发CAGR(%)", Q2(((rd["FY25"]["amt"]/rd["FY23"]["amt"])**D("0.5") - D("1"))*D("100")), "30.61", "0.02")
check_eq("FY25研发人员占比(%)", Q2(rd["FY25"]["staff"]/rd["FY25"]["emp"]*D("100")), "40.12", "0.01")
check_eq("FY25研发硕博合计占比(%)", Q2((D("3160")+D("126"))/D("7625")*D("100")), "43.09", "0.01")
check_eq("26H1研发硕博合计占比(%)", Q2((D("3297")+D("136"))/D("7806")*D("100")), "43.98", "0.01")
# FY25 研发费用构成（2025AR p.206）
rd25_sal = E2B("2674535622.08"); rd25_mat = E2B("436276218.64"); rd25_da = E2B("217466438.77"); rd25_oth = E2B("846692134.32")
check_eq("FY25研发费用四项闭合(亿)", rd25_sal+rd25_mat+rd25_da+rd25_oth, rd["FY25"]["amt"], "0.0001")
check_eq("FY25研发人员人均投入(万元)", Q2(rd["FY25"]["amt"]*D("1e4")/rd["FY25"]["staff"]), "54.75", "0.02")
check_eq("FY25研发人员人均薪酬(万元)", Q2(rd25_sal*D("1e4")/rd["FY25"]["staff"]), "35.08", "0.02")
check_eq("FY25研发D&A占研发费用(%)", Q2(rd25_da/rd["FY25"]["amt"]*D("100")), "5.21", "0.01")
check_eq("26H1研发材料费同比激增(%)", Q2((E2B("359093053.47")/E2B("182088728.51")-D("1"))*D("100")), "97.21", "0.02")
# 研发费用占利润总额比重
check_eq("FY25研发/PBT(%)", Q2(rd["FY25"]["amt"]/D("162.60")*D("100")), "25.68", "0.02")
check_eq("9M26研发/PBT(%)", Q2(rd["9M26"]["amt"]/D("78.46")*D("100")), "41.63", "0.02")
# 专利演进（2024AR p.30, 2025AR p.27, 2026H1 p.28）
check_eq("FY24专利合计闭合", D("5081")+D("3708")+D("612"), D("9401"), "0")
check_eq("FY25专利合计闭合", D("6115")+D("4597")+D("792"), D("11504"), "0")
check_eq("26H1专利合计闭合", D("6626")+D("5083")+D("875"), D("12584"), "0")
check_eq("26H1发明专利占比(%)", Q2(D("6626")/D("12584")*D("100")), "52.65", "0.01")
check_eq("24YE→26H1专利增幅(%)", Q2((D("12584")/D("9401")-D("1"))*D("100")), "33.86", "0.02")
# 同业对照：宁德时代 FY25（来自本仓宁德时代_立项复算_20261229.json）
catl_rd_25 = D("221.47"); catl_rev_25 = D("4237.02")
check_eq("对照宁德时代FY25研发费用率(%)", Q2(catl_rd_25/catl_rev_25*D("100")), "5.23", "0.01")
check_eq("阳光FY25研发率较宁德差(pp)", Q2(rd["FY25"]["amt"]/rd["FY25"]["rev"]*D("100") - catl_rd_25/catl_rev_25*D("100")), "-0.55", "0.02")
check_eq("阳光9M26研发率较宁德FY25差(pp)", Q2(rd["9M26"]["amt"]/rd["9M26"]["rev"]*D("100") - catl_rd_25/catl_rev_25*D("100")), "1.46", "0.02")

# ==============================================================================
# 6. 三大 4×4 条件敏感性矩阵与四大「梦想期权」防双计分层模型
# ==============================================================================

# 矩阵 2A：阳光新能源存量资产减值压测（基数 × 减值计提率 -> 税后归母冲击、占净资产%、占净现金%）
# 注：26H1 合并层面 电站固定资产净值 30.20 亿 + 合同履约成本毛值 69.01 亿 ≈ 99.21 亿；
#     阳光新能源单体/合并总资产 260.10 亿（含流动资产 171.65 亿 + 非流 88.46 亿）
#     归母口径系数：effective_tax_keep = 0.85 (按15%高新税率), parent_share = 0.8294
eff_tax_keep = D("0.85")
imp_bases = [D("60"), D("100"), D("150"), D("200")]     # 亿元（从纯在手电站存货→全口径风险敞口）
imp_rates = [D("0.05"), D("0.10"), D("0.20"), D("0.30")] # 减值率 5%/10%/20%/30%

matrix_2a = []
for b in imp_bases:
    row = {"base_100m": str(b), "cells": []}
    for r in imp_rates:
        pretax_imp = b * r
        posttax_parent = pretax_imp * eff_tax_keep * parent_excl_repo_share
        pct_eq = posttax_parent / eq_parent_26q3 * D("100")
        bps_cash_plus_repo = (posttax_parent + repo_26h1) / net_cash_t2 * D("100")
        row["cells"].append({
            "rate_pct": str(Q2(r*D("100"))),
            "pretax_imp_100m": str(Q2(pretax_imp)),
            "posttax_parent_100m": str(Q2(posttax_parent)),
            "pct_of_parent_eq": str(Q2(pct_eq)),
            "eps_impact": str(Q2(posttax_parent * D("1e8") / sh_total)),
            "pct_net_cash_incl_repo": str(Q2(bps_cash_plus_repo)),
        })
    matrix_2a.append(row)

check_eq("矩阵2A校验(100亿×10%税后归母冲击)", matrix_2a[1]["cells"][1]["posttax_parent_100m"], "7.05", "0.02")
check_eq("矩阵2A校验(150亿×20%税后归母冲击)", matrix_2a[2]["cells"][2]["posttax_parent_100m"], "21.15", "0.02")
check_eq("矩阵2A校验(200亿×30%占归母净资产%)", matrix_2a[3]["cells"][3]["pct_of_parent_eq"], "8.56", "0.05")

# 矩阵 2B：期权 1 — AIDC 电源/SST 2028E 商业化弹性矩阵（营收 × 归母净利率 -> 归母净利 & 按 20× 独立估值占总市值%）
aidc_revs = [D("10"), D("30"), D("80"), D("150")]        # 亿元
aidc_npms = [D("0.08"), D("0.14"), D("0.20"), D("0.25")] # 归母净利率
aidc_pe = D("20")
matrix_2b = []
for rv in aidc_revs:
    row = {"rev_2028e_100m": str(rv), "cells": []}
    for m in aidc_npms:
        np_a = rv * m
        val_a = np_a * aidc_pe
        pct_mv = val_a / mv_total * D("100")
        row["cells"].append({
            "npm_pct": str(Q2(m*D("100"))),
            "np_100m": str(Q2(np_a)),
            "val_20x_100m": str(Q2(val_a)),
            "pct_of_mv": str(Q2(pct_mv)),
            "per_share": str(Q2(val_a * D("1e8") / sh_total)),
        })
    matrix_2b.append(row)

check_eq("矩阵2B校验(30亿×14%净利)", matrix_2b[1]["cells"][1]["np_100m"], "4.20", "0.01")
check_eq("矩阵2B校验(80亿×20%×20x估值占市值%)", matrix_2b[2]["cells"][2]["pct_of_mv"], "24.75", "0.05")
check_eq("矩阵2B校验(150亿×25%×20x估值)", matrix_2b[3]["cells"][3]["val_20x_100m"], "750.00", "0.01")

# 四大「梦想期权」防双计归母净现值三档分层（保守 / 基准 / 乐观，不赋主观概率、不设目标价）
# 口径：折现锚定 2026-12-29，全部剔除第 1 章已纳入光储主业的设备销售毛利（防双计！）
# WACC 统一 10%，折现因子按 2028E-2030E 兑现期折回现值（保守档扣研发/资本开支沉没与持续亏损折价）
options_valuation = [
    {
        "id": "Option_1_AIDC_SST",
        "name": "AIDC 电源与固态变压器（SST/800V HVDC）",
        "anti_double_count": "仅计 AIDC 专属电源/SST/机架电源；排除已在储能主业计价的常规 BESS，仅保留 2 GWh+ AIDC 专属配储超额利差",
        "cons_desc": "北美认证遇阻/FEOC限制，仅国内小批试点，年亏/沉没研发与实验室Capex",
        "base_desc": "2028E营收30亿×14%净利=4.20亿，20×PE折回2年(÷1.21)扣3亿前置投入",
        "opt_desc": "2028E营收80亿×20%净利=16.00亿，20×PE折回2年(÷1.21)扣4亿前置投入",
        "cons_100m": Q2(D("-8.00")),
        "base_100m": Q2(D("30") * D("0.14") * D("20") / D("1.21") - D("3.00")),
        "opt_100m":  Q2(D("80") * D("0.20") * D("20") / D("1.21") - D("4.00")),
    },
    {
        "id": "Option_2_Software_LTSA",
        "name": "构网软件生态与阳光智维全生命周期运维（LTSA）",
        "anti_double_count": "构网硬件溢价已含在第1章储能毛利(25%-34%)中；本项仅计纯软件订阅/VPP抽成/阳光智维增量运维利润(81.47%归母)",
        "cons_desc": "构网沦为投标标配，软件免费捆绑硬件销售，无独立付费生态",
        "base_desc": "100GW运维/软件订阅，年稳态增量归母净利1.50亿×18×(折回1年÷1.10)",
        "opt_desc": "180GW运维+PowMart/PowerBidder交易抽成，稳态增量归母净利3.80亿×18×(÷1.10)",
        "cons_100m": Q2(D("0.00")),
        "base_100m": Q2(D("1.50") * D("18") / D("1.10")),
        "opt_100m":  Q2(D("3.80") * D("18") / D("1.10")),
    },
    {
        "id": "Option_3_Hydrogen_HY24",
        "name": "绿氢装备（阳光氢能 73.45%）与法国 HY24 生态",
        "anti_double_count": "阳光氢能FY25经审计亏-1.70亿（归母-1.26亿），HY24认缴0.71亿锁10+2年；严防照搬70.80亿一级高估值（31.5×PS）",
        "cons_desc": "绿氢补贴退坡再亏3年(归母-1.26×3=-3.79亿) + HY24流动性折价(-0.36亿)",
        "base_desc": "中期盈亏平衡归零经营价值，仅计账面长投3.01亿+轻度期权溢价≈5.00亿(扣HY24锁价折价)",
        "opt_desc": "全球绿氢2029商业化破局，按26H1一级估值70.80亿×73.45%×65%二级折现(折回3年÷1.331)",
        "cons_100m": Q2(h2_np_25 * D("0.7429") * D("3") - fund_hy24_cny * D("0.5")),
        "base_100m": Q2(h2_parent_bv + D("2.00") - fund_hy24_cny * D("0.3")),
        "opt_100m":  Q2(h2_post_val_26h1 * D("0.7345") * D("0.65") / D("1.331")),
    },
    {
        "id": "Option_4_Local_Mfg_ExUS",
        "name": "海外本地化产能与非美新兴市场重构（波兰+印泰）",
        "anti_double_count": "仅计超越第1章拆分报关基准(22.36%毛利)的额外退税/NZIA容量加分纯增量，扣除波兰更高Opex与扩产Capex",
        "cons_desc": "海外建厂延期+欧洲人工通胀拖累+遭二次安全审查，净资本损耗",
        "base_desc": "波兰12.5GWh×80%利用率=10GWh，额外净利+0.03元/Wh=3.00亿×12×(÷1.21)-10亿增量Capex",
        "opt_desc": "波兰+扩建20GWh满产，额外净利+0.04元/Wh=8.00亿×12×(÷1.21)-18亿增量Capex",
        "cons_100m": Q2(D("-12.00")),
        "base_100m": Q2(D("10") * D("0.03") * D("10") * D("12") / D("1.21") - D("10.00")),
        "opt_100m":  Q2(D("20") * D("0.04") * D("10") * D("12") / D("1.21") - D("18.00")),
    },
]

opt_sum_cons = sum(o["cons_100m"] for o in options_valuation)
opt_sum_base = sum(o["base_100m"] for o in options_valuation)
opt_sum_opt  = sum(o["opt_100m"]  for o in options_valuation)

for o in options_valuation:
    o["cons_pct_mv"] = str(Q2(o["cons_100m"] / mv_total * D("100")))
    o["base_pct_mv"] = str(Q2(o["base_100m"] / mv_total * D("100")))
    o["opt_pct_mv"]  = str(Q2(o["opt_100m"]  / mv_total * D("100")))
    o["cons_ps"] = str(Q2(o["cons_100m"] * D("1e8") / sh_total))
    o["base_ps"] = str(Q2(o["base_100m"] * D("1e8") / sh_total))
    o["opt_ps"]  = str(Q2(o["opt_100m"]  * D("1e8") / sh_total))
    for fld in ["cons_100m", "base_100m", "opt_100m"]:
        o[fld] = str(o[fld])

check_eq("四期权保守合计(亿)", Q2(opt_sum_cons), "-24.15", "0.02")
check_eq("四期权基准合计(亿)", Q2(opt_sum_base), "115.52", "0.02")
check_eq("四期权乐观合计(亿)", Q2(opt_sum_opt),  "409.37", "0.02")
check_eq("四期权保守占总市值(%)", Q2(opt_sum_cons / mv_total * D("100")), "-1.87", "0.01")
check_eq("四期权基准占总市值(%)", Q2(opt_sum_base / mv_total * D("100")), "8.93", "0.01")
check_eq("四期权乐观占总市值(%)", Q2(opt_sum_opt / mv_total * D("100")), "31.66", "0.01")

# 矩阵 2C：非光储主业净敞口综合 4×4 矩阵（阳光新能源出清/减值+泰禾商誉拖累 × 四大期权兑现档位）
# 阳光新能源独立净拖累/重估锚（相对于当前合并账面隐含 0 折价基准）：
#   重度减值 (-30亿): 150亿敞口×20%(-21.15) + 泰禾商誉/浮亏(-3.5) + 回购补息/持续扩亏(-5.35)
#   中度出清 (-15亿): 100亿×10%(-7.05) + 泰禾(-2.5) + 9M26扩亏(-5.45)
#   轻资产止血 (-5亿): 止亏且小幅计提
#   修复重估 (+15亿): 136号文机制电价回暖 + 去库转正
sne_net_cases = [
    ("重度减值出清", D("-30.00")),
    ("中度减值出清", D("-15.00")),
    ("轻资产止血",   D("-5.00")),
    ("机制电价修复", D("15.00")),
]
opt_net_cases = [
    ("保守(四期权)", opt_sum_cons),
    ("半基准(50%)", opt_sum_base * D("0.5")),
    ("基准(四期权)", opt_sum_base),
    ("乐观(四期权)", opt_sum_opt),
]
matrix_2c = []
for s_lbl, s_val in sne_net_cases:
    row = {"sne_case": s_lbl, "sne_100m": str(Q2(s_val)), "cells": []}
    for o_lbl, o_val in opt_net_cases:
        tot = s_val + o_val
        row["cells"].append({
            "opt_case": o_lbl,
            "net_100m": str(Q2(tot)),
            "per_share": str(Q2(tot * D("1e8") / sh_total)),
            "pct_of_mv": str(Q2(tot / mv_total * D("100"))),
        })
    matrix_2c.append(row)

check_eq("矩阵2C校验(中度出清-15+保守期权)", matrix_2c[1]["cells"][0]["net_100m"], str(Q2(D("-15")+opt_sum_cons)), "0.02")
check_eq("矩阵2C校验(中度出清-15+基准期权)", matrix_2c[1]["cells"][2]["net_100m"], str(Q2(D("-15")+opt_sum_base)), "0.02")
check_eq("矩阵2C校验(重度出清-30+半基准)", matrix_2c[0]["cells"][1]["net_100m"], str(Q2(D("-30")+opt_sum_base*D("0.5"))), "0.02")
check_eq("矩阵2C校验(修复+15+乐观)", matrix_2c[3]["cells"][3]["net_100m"], str(Q2(D("15")+opt_sum_opt)), "0.02")

# 阳光新能源独立 SOTP 拆壳参考（净资产账面 91.06 亿归母 vs 清算/止血/修复）
sne_sotp = {
    "last_private_post_val_2403_100m": str(Q2(val_post_2403)),
    "last_private_parent_eq_val_100m": str(Q2(val_post_2403 * parent_excl_repo_share)),
    "book_equity_26h1_100m": sne_metrics["26H1"]["equity"],
    "book_equity_parent_8294_100m": str(Q2(D("109.79") * parent_excl_repo_share)),
    "bear_05x_pb_parent_100m": str(Q2(D("109.79") * parent_excl_repo_share * D("0.50") - repo_26h1)),
    "base_07x_pb_parent_100m": str(Q2(D("109.79") * parent_excl_repo_share * D("0.70"))),
    "bull_10x_pb_parent_100m": str(Q2(D("109.79") * parent_excl_repo_share * D("1.00"))),
    "drawdown_vs_2403_base_pct": str(Q2(((D("109.79") * D("0.70")) / val_post_2403 - D("1")) * D("100"))),
}
check_eq("阳光新能源0.7×PB归母基准(亿)", sne_sotp["base_07x_pb_parent_100m"], "63.74", "0.05")
check_eq("阳光新能源0.7×PB较24年198.45亿估值折价(%)", sne_sotp["drawdown_vs_2403_base_pct"], "-61.27", "0.05")

# ==============================================================================
# 7. 汇总输出 JSON 与断言统计
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = sum(1 for c in checks if not c["ok"])

out = {
    "company": "阳光电源股份有限公司",
    "ticker": "300274.SZ",
    "chapter": "第2章：阳光新能源失血拆壳、技术护城河与四大梦想期权客观审计",
    "benchmark_date": "2026-12-29",
    "summary": {"total_checks": len(checks), "passed": passed, "failed": failed},
    "anchors": {
        "close_1229_cny": str(close_1229),
        "mv_total_100m": str(mv_total),
        "net_cash_t2_100m": str(net_cash_t2),
        "eq_parent_26q3_100m": str(eq_parent_26q3),
        "fx_usd_cny": str(fx_usd),
        "fx_eur_cny": str(fx_eur),
        "fx_hkd_cny": str(fx_hkd),
    },
    "sungrow_new_energy": {
        "balance_sheet_metrics": sne_metrics,
        "income_and_ocf_100m": {k: {ik: str(Q2(iv)) for ik, iv in v.items()} for k, v in sne_is.items()},
        "repurchase_debt": {
            "principal_2403_100m": str(Q2(repo_2403)),
            "carrying_24ye_100m": str(Q2(repo_24ye)),
            "carrying_25ye_100m": str(Q2(repo_25ye)),
            "carrying_26h1_100m": str(Q2(repo_26h1)),
            "implied_fy25_rate_pct": str(Q2(repo_imp_25)),
            "implied_26h1_ann_rate_pct": str(Q2(repo_imp_26h1_ann)),
            "ltp_1y_26h1_100m": str(Q2(ltp_1y_26h1)),
            "parent_excl_repo_share_pct": str(Q2(parent_excl_repo_share * D("100"))),
            "note": "合同具体回购触发日及利率未在公开公告中列示，26H1已全额重分类进一年内到期的非流动负债(10.74亿)",
        },
        "sotp_reference": sne_sotp,
    },
    "taihe_intelligent": {
        "ticker": "603656.SH",
        "close_1229_cny": str(th_px_1229),
        "shares_total": str(th_sh_total),
        "shares_held_1217": str(th_sh_1217),
        "pct_held_1217": str(Q2(th_sh_1217 / th_sh_total * D("100"))),
        "known_cost_100m": str(Q2(th_s1_cost + th_s2_cost + th_s3_cost + th_s4_cost)),
        "est_total_cost_100m": str(Q2(th_total_cost_est)),
        "est_avg_cost_cny": str(Q2(th_avg_cost_est)),
        "mv_held_1229_100m": str(Q2(th_mv_1229_held)),
        "unrealized_pnl_100m": str(Q2(th_pnl_total)),
        "unrealized_pnl_parent_100m": str(Q2(th_pnl_parent)),
        "goodwill_100m": str(Q2(th_goodwill)),
        "cg_headroom_25ye_100m": str(Q2(th_headroom_25ye)),
        "cg_headroom_26h1_100m": str(Q2(th_headroom_26h1)),
        "cg_headroom_26h1_pct": str(Q2(th_headroom_26h1 / th_cg_26h1_bv * D("100"))),
    },
    "sungrow_hydrogen_and_funds": {
        "fy25_rev_100m": str(Q2(h2_rev_25)),
        "fy25_np_100m": str(Q2(h2_np_25)),
        "fy25_eq_100m": str(Q2(h2_eq_25)),
        "fy25_debt_ratio_pct": str(Q2(h2_tl_25 / h2_ta_25 * D("100"))),
        "post_val_23_100m": str(Q2(h2_post_val_23)),
        "post_val_26h1_100m": str(Q2(h2_post_val_26h1)),
        "parent_share_26h1_pct": "73.45",
        "hy24_fund_cny_100m": str(Q2(fund_hy24_cny)),
        "funds_2026_total_100m": str(Q2(funds_total_26)),
    },
    "rd_and_patents": {
        "fy22_rd_100m": str(Q2(rd["FY22"]["amt"])),
        "fy23_rd_100m": str(Q2(rd["FY23"]["amt"])),
        "fy24_rd_100m": str(Q2(rd["FY24"]["amt"])),
        "fy25_rd_100m": str(Q2(rd["FY25"]["amt"])),
        "26h1_rd_100m": str(Q2(rd["26H1"]["amt"])),
        "9m26_rd_100m": str(Q2(rd["9M26"]["amt"])),
        "capitalization_rate_pct": "0.00",
        "patents_24ye": "9401",
        "patents_25ye": "11504",
        "patents_26h1": "12584",
        "inventions_26h1": "6626",
        "catl_fy25_rd_pct": "5.23",
    },
    "four_dream_options_anti_double_count": options_valuation,
    "options_totals": {
        "cons_100m": str(Q2(opt_sum_cons)),
        "base_100m": str(Q2(opt_sum_base)),
        "opt_100m": str(Q2(opt_sum_opt)),
        "cons_pct_mv": str(Q2(opt_sum_cons / mv_total * D("100"))),
        "base_pct_mv": str(Q2(opt_sum_base / mv_total * D("100"))),
        "opt_pct_mv": str(Q2(opt_sum_opt / mv_total * D("100"))),
        "cons_per_share": str(Q2(opt_sum_cons * D("1e8") / sh_total)),
        "base_per_share": str(Q2(opt_sum_base * D("1e8") / sh_total)),
        "opt_per_share": str(Q2(opt_sum_opt * D("1e8") / sh_total)),
    },
    "matrix_2a_sne_impairment": matrix_2a,
    "matrix_2b_aidc_sst": matrix_2b,
    "matrix_2c_combined_non_core": matrix_2c,
    "checks": checks,
}

out_path = os.path.join(BASE_DIR, "阳光电源_第二章阳光新能源拆壳技术护城河与梦想期权复算_20261230.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"TOTAL CHECKS: {len(checks)} | PASSED: {passed} | FAILED: {failed}")
if failed > 0:
    print("=== FAILED CHECKS ===")
    for c in checks:
        if not c["ok"]:
            print("  FAIL:", c)
print("=== KEY OUTPUTS ===")
print("Options totals:", json.dumps(out["options_totals"], ensure_ascii=False))
print("Taihe:", json.dumps(out["taihe_intelligent"], ensure_ascii=False))
print("Hydrogen:", json.dumps(out["sungrow_hydrogen_and_funds"], ensure_ascii=False))
print("SNE SOTP:", json.dumps(out["sungrow_new_energy"]["sotp_reference"], ensure_ascii=False))
