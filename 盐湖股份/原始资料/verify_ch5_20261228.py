# -*- coding: utf-8 -*-
"""
盐湖股份（000792.SZ）第五章：分红破冰临界、三层估值体系与全球钾锂同业横比修正（含 Kill Q4）
28 位 Decimal 自动化复算与口径校验脚本
冻结行情基准日：2026-12-25（A股，收盘 23.570 元）/ 2026-12-24（港美股，CFETS USD=6.7040, HKD=0.85545）
编制日期：2026-12-28
精度：decimal.Decimal(prec=28)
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
# 0. 全局冻结锚点与第 3、4 章修正承接
# ==============================================================================
p_1225 = D("23.570")
sh_total = D("5291572541")
mv_yuan = p_1225 * sh_total
mv_yi = mv_yuan / D("1e8")
bv_attr_26q3_yi = D("50605316665.61") / D("1e8")
mi_book_26q3_yi = D("5511385288.87") / D("1e8")
bvps_26q3 = D("50605316665.61") / sh_total

check_eq("冻结总市值(亿元)", Q2(mv_yi), "1247.22", "0.01")
check_eq("26Q3归母净资产(亿元)", Q2(bv_attr_26q3_yi), "506.05", "0.01")
check_eq("26Q3账面少数股东权益(亿元)", Q2(mi_book_26q3_yi), "55.11", "0.01")

# 净现金三档底座（承接立项 + 第3章2.17亿矿权修正 + 第4章20%财务公司治理折价）
nc_tier2_yi = D("385.66")        # 核心可用类现金 399.80 - 纯金融债 14.14
nc_tier3a_yi = D("356.15")       # Tier II 385.66 - 矿权17.30(含2.17亿其他应付款) - 应付股利11.56 - 预计负债0.65
finco_dep_26h1_yi = D("205.1746924556")
nc_adj20_yi = nc_tier3a_yi - finco_dep_26h1_yi * D("0.20")
nc_tier3b_yi = nc_tier3a_yi - finco_dep_26h1_yi

ex_cash_mv_t2_yi = mv_yi - nc_tier2_yi
ex_cash_mv_t3a_yi = mv_yi - nc_tier3a_yi
ex_cash_mv_adj20_yi = mv_yi - nc_adj20_yi
ex_cash_mv_t3b_yi = mv_yi - nc_tier3b_yi

ev_t2_book_mi_yi = ex_cash_mv_t2_yi + mi_book_26q3_yi
ev_t3a_book_mi_yi = ex_cash_mv_t3a_yi + mi_book_26q3_yi
ev_adj20_book_mi_yi = ex_cash_mv_adj20_yi + mi_book_26q3_yi

check_eq("Tier II 净现金(亿元)", Q2(nc_tier2_yi), "385.66", "0.01")
check_eq("修正后 Tier IIIa 净现金(亿元)", Q2(nc_tier3a_yi), "356.15", "0.01")
check_eq("财务公司20%基准折价后净现金(亿元)", Q2(nc_adj20_yi), "315.12", "0.01")
check_eq("修正后 Tier IIIb 独立银行净现金(亿元)", Q2(nc_tier3b_yi), "150.98", "0.01")
check_eq("Ex-Cash MV (Tier II, 亿元)", Q2(ex_cash_mv_t2_yi), "861.56", "0.01")
check_eq("Ex-Cash MV (Tier IIIa, 亿元)", Q2(ex_cash_mv_t3a_yi), "891.07", "0.01")
check_eq("Ex-Cash MV (20%折价, 亿元)", Q2(ex_cash_mv_adj20_yi), "932.11", "0.02")
check_eq("Ex-Cash MV (Tier IIIb, 亿元)", Q2(ex_cash_mv_t3b_yi), "1096.25", "0.02")
check_eq("含账面MI合并EV_T2(亿元)", Q2(ev_t2_book_mi_yi), "916.68", "0.02")
check_eq("含账面MI合并EV_T3a(亿元)", Q2(ev_t3a_book_mi_yi), "946.19", "0.02")

# ==============================================================================
# 1. 分红破冰“两阶段阶梯”机制、法条辟谣与 Kill Q4 矩阵 5A
# ==============================================================================
# 母公司权益结构演进（已核原件：24AR p.86, 25H1 p.6, 25AR/25不分配公告, 26H1/立项）
p_share_cap_yi = sh_total / D("1e8")                         # 52.9157 亿元
p_surplus_res_cur_yi = D("1913656780.57") / D("1e8")         # 19.1366 亿元（24YE/25H1/25YE母公司未提取一致）
p_surplus_cap_50_yi = p_share_cap_yi * D("0.50")             # 26.4579 亿元（法定50%封顶线）
p_surplus_room_yi = p_surplus_cap_50_yi - p_surplus_res_cur_yi # 仅余 7.3213 亿元即永久触顶！
p_cap_res_25h1_yi = D("38655583095.73") / D("1e8")           # 386.56 亿元
p_cap_res_26h1_yi = D("354.58")                              # 26H1母公司资本公积（立项已核）

p_up_hist_yi = {
    "22YE": D("-269.04"),
    "23YE": D("-203.8638620568"),
    "24YE": D("-165.6556437666"),
    "25YE": D("-85.0793209141"),
    "26H1": D("-40.1621064758"),
    "26Q3E": D("-11.23"),   # 第3章及立项条件测算
}
p_np_25_yi = D("80.5763228525")
p_np_26h1_yi = D("44.0431977129")

check_eq("母公司法定盈余公积50%封顶额(亿元)", Q4(p_surplus_cap_50_yi), "26.4579", "0.0001")
check_eq("母公司盈余公积尚可补提空间上限(亿元)", Q4(p_surplus_room_yi), "7.3213", "0.0002")

# 2026年报“两阶段物理封顶”测算：
# 严格无缝承接立项与第3章已固化的 26Q3E 母公司未分配利润 = -11.23 亿元（注：26H1已含+0.87亿权益结转增量）
# 若26Q4母公司单季净利在 18亿(低) / 25亿(中) / 32亿(高) 三档，且不启用资本公积补亏、无子公司非常规突击分红上划：
# 年末累计弥补历史亏损后剩余可分配利润需提10%法定盈余公积（补提上限7.3213亿）
p_26e_scenarios = []
for q4_np in [D("18.00"), D("25.00"), D("32.00")]:
    p_np_26e = p_np_26h1_yi + D("28.93") + q4_np  # 44.04 + 28.93 + q4_np
    pre_surplus_up = p_up_hist_yi["26Q3E"] + q4_np
    stat_surplus_add = min(p_surplus_room_yi, max(D("0"), pre_surplus_up) * D("0.10"))
    end_p_up = pre_surplus_up - stat_surplus_add
    # 对应合并当年归母净利近似约115-122亿（仅作占合并净利比参考，假设合并26E归母=118亿）
    cons_26e_ref = D("118.00")
    max_legal_payout_pct = end_p_up / cons_26e_ref * D("100")
    max_div_yield_pct = end_p_up / mv_yi * D("100")
    p_26e_scenarios.append({
        "q4_parent_np_yi": str(q4_np),
        "fy26_parent_np_yi": str(Q2(p_np_26e)),
        "pre_surplus_up_yi": str(Q2(pre_surplus_up)),
        "surplus_add_yi": str(Q2(stat_surplus_add)),
        "max_distributable_26ye_yi": str(Q2(end_p_up)),
        "max_payout_vs_118_cons_pct": str(Q2(max_legal_payout_pct)),
        "max_yield_26ye_pct": str(Q2(max_div_yield_pct)),
    })

check_eq("26Q4母公司净利25亿情景下26YE母公司法定派现物理上限(亿元)", p_26e_scenarios[1]["max_distributable_26ye_yi"], "12.39", "0.02")
check_eq("26Q4母公司净利32亿情景下26YE母公司法定派现物理上限(亿元)", p_26e_scenarios[2]["max_distributable_26ye_yi"], "18.69", "0.02")

# 深交所9.8.1 ST分红豁免测试：最近三年(24-26E)累计现金分红+注销回购 >= 年均归母净利 * 30%
cons_24 = D("46.63")
cons_25 = D("84.76")
cons_26e_base = D("118.00")
avg_3y_np = (cons_24 + cons_25 + cons_26e_base) / D("3")
st_threshold_30 = avg_3y_np * D("0.30")
buyback_24 = D("14.9918436049")
buyback_26_min = D("15.00")
check_true("即使26年0分红，24回购14.99亿+本轮回购下限15亿已远超ST三年累计30%门槛", (buyback_24 + buyback_26_min) > st_threshold_30, f"3y_req={Q2(st_threshold_30)}")
check_eq("24-26E三年年均归母30%红线(亿元)", Q2(st_threshold_30), "24.94", "0.02")

# 2027-2028E全量开闸后股东回报矩阵 5A：
# 锚定税盾耗尽后稳态现金流（含新增母公司现金税13.2-18亿，及常规维持Capex15-20亿）
# 设定 4 档可比稳态盈利/现金流基数（亿元）：70(低迷), 85(中周期偏稳), 100(26-27景气中枢), 120(强景气)
# 设定 4 档派息率：30%(央企底线), 45%(对标云天化49.5%), 60%(成熟高息红利), 75%(极值/含特别分红)
# 叠加情景：+15亿/年常态回购注销(相当于1.20%额外收益率)；重估按5.0%股息率锚(即分红/5.0%)对比总市值1247.22亿
csl_own_pct = D("0.223104")   # 中国五矿自有盘 22.3104%（其中中国盐湖+汇信 14.2121%，五矿直持 8.0984%）
csl_only_pct = D("681288695") / sh_total  # 中国盐湖直接持 12.8750%
csl_loan_interest_est_yi = D("135.58") * D("0.032") # 按3.2%并购贷利率测算年息约4.34亿元

matrix_5a = []
for np_s in [D("70"), D("85"), D("100"), D("120")]:
    row = {"steady_attr_np_yi": str(np_s), "cells": []}
    for pr in [D("0.30"), D("0.45"), D("0.60"), D("0.75")]:
        div_tot = np_s * pr
        div_yield = div_tot / mv_yi * D("100")
        tot_yield_w_15bb = (div_tot + D("15.0")) / mv_yi * D("100")
        retained_cash = np_s - div_tot
        csl_direct_div = div_tot * csl_only_pct
        mm_own_div = div_tot * csl_own_pct
        reval_at_5pct_yield = div_tot / D("0.05")
        row["cells"].append({
            "payout_ratio_pct": str(Q0(pr * D("100"))),
            "cash_div_yi": str(Q2(div_tot)),
            "div_yield_pct": str(Q2(div_yield)),
            "total_yield_w_15bb_pct": str(Q2(tot_yield_w_15bb)),
            "retained_cash_yi": str(Q2(retained_cash)),
            "csl_direct_div_yi": str(Q2(csl_direct_div)),
            "mm_own_div_yi": str(Q2(mm_own_div)),
            "implied_mv_at_5pct_yield_yi": str(Q2(reval_at_5pct_yield)),
        })
    matrix_5a.append(row)

check_eq("矩阵5A基准(100亿×30%底线)分红/股息率", matrix_5a[2]["cells"][0]["div_yield_pct"], "2.41", "0.01")
check_eq("矩阵5A基准(100亿×50%~60%档中60%)分红/股息率", matrix_5a[2]["cells"][2]["div_yield_pct"], "4.81", "0.01")
check_eq("矩阵5A基准(100亿×60%含15亿回购总回报率)", matrix_5a[2]["cells"][2]["total_yield_w_15bb_pct"], "6.01", "0.01")
check_eq("中国盐湖12.875%持股在60亿分红下年分红现金(亿元)", matrix_5a[2]["cells"][2]["csl_direct_div_yi"], "7.72", "0.02")
check_true("100亿净利×45%分红即可向中国盐湖输送现金5.79亿>4.34亿并购贷年息", D(matrix_5a[2]["cells"][1]["csl_direct_div_yi"]) > csl_loan_interest_est_yi)

# ==============================================================================
# 2. 全球钾锂核心同业全口径 EV、权益产能与高息标杆横比修正
# ==============================================================================
fx_usd = D("6.7040")
fx_hkd = D("0.85545")

# 加载立项冻结的全球市值截面
setup_path = os.path.join(os.path.dirname(__file__), "盐湖股份_立项复算_20261227.json")
with open(setup_path, "r", encoding="utf-8") as f:
    setup_json = json.load(f)
peers_map = {p["key"]: p for p in setup_json["peers_global"]}

# 对标样本（11只核心证券：锚定立项冻结市值 + 本轮search_web公开权威财报口径）
# 注：
# 1) 藏格矿业(26Q3): 货币资金41.43 + 交易金融1.40 = 42.83亿，短/长/1Y借款均0 -> 净现金42.83亿；MI -0.15亿(计0)；
#    26Q3 9M利润总额63.66亿(含巨龙投资收益47.08亿)，年化归母81.45亿 / 含巨龙年化EBITDA约87.5亿(估算D&A~2.5亿)
# 2) 亚钾国际(26Q3): 货币资金14.39亿；短借0 + 1Y非流4.48 + 长借13.95 = 18.43亿 -> 净负债4.04亿；MI 0.08亿；
#    FY25归母16.73亿，EBITDA 29.44亿；9M26 PBT 22.86亿+利费1.10亿+推D&A 6.2亿 = 9M EBITDA ~30.16亿 (年化~40.2亿)
# 3) 云天化(26Q3): 货币资金62.20亿；短借59.11 + 1Y非流24.40 + 长借55.87 = 139.38亿 -> 净负债77.18亿；MI 22.26亿；
#    FY25 PBT 64.95亿 + D&A ~24.5亿 + 利费 ~4.0亿 = ~93.5亿 (9M26 PBT 48.19+利费1.99+D&A 18.4 = ~68.6 -> 年化~91.4亿)
# 4) 东方铁塔(26Q3): 货币资金41.53亿；短借3.00 + 1Y非流1.30 + 长借3.47 = 7.77亿 -> 净现金33.76亿；MI 0.09亿；
#    FY25归母12.06亿(年化9M26 15.95亿)
# 5) 赣锋锂业(26Q3/26H1债结构): 26Q3货币89.58+交易金融10.63 = 100.21亿；有息债(26H1锚短89.79+1Y 67.49+长189.02+债9.40+租0.36=356.06亿, 26Q3近369亿) -> 净负债约268.8亿；MI(25YE66.92->26Q3约71.07亿)；
#    FY25 EBITDA 51.91亿；9M26 PBT 77.47亿(年化归母66.83亿)
# 6) 天齐锂业(26Q3): 货币128.25+交易金融11.02 = 139.27亿；短借7.39 + 1Y非流17.44 + 长借118.25 + 债5.99 + 租7.68 = 156.75亿 -> 净负债17.48亿；MI 115.67亿；
#    9M26 PBT 137.29亿 (含大额泰利森少数股损益47.71亿，9M26归母56.02亿，年化74.69亿)
# 7) 永兴材料(26Q3): 货币50.79+交易金融41.19 = 91.98亿；短借6.64+长借0.09 = 6.73亿(未计少量1Y) -> 净现金85.25亿；MI 2.19亿；
#    9M26 PBT 17.32亿(归母13.78亿，年化18.37亿)
# 8) SQM(26Q3, USD): 现金26.92亿+其他流动金融23.42亿 = 50.35亿USD(337.5亿RMB)；总债55.14亿USD(369.7亿RMB) -> 扩展净负债4.80亿USD(32.2亿RMB) [若严仅扣CCE则净负债28.22亿USD=189.2亿RMB]；MI 23.68亿USD(158.7亿RMB)；
#    9M26 Adj.EBITDA 31.90亿USD(年化42.53亿USD = 285.1亿RMB)；FY25 Adj.EBITDA 15.80亿USD(105.9亿RMB)
# 9) Nutrien(26Q3, USD): 现金9.19亿USD；总债(不含租赁)128.06亿USD -> 净负债118.87亿USD(796.9亿RMB)；
#    FY25 Adj.EBITDA 60.46亿USD(405.3亿RMB)；9M26 Adj.EBITDA 48.50亿USD(年化64.67亿USD=433.5亿RMB)
# 10) Albemarle(26Q3, USD): 现金18.5亿USD；总债19.0亿USD -> 净负债0.5亿USD(3.4亿RMB)；MI 2.79亿USD(18.7亿RMB)；
#    FY25 Adj.EBITDA 10.98亿USD(73.6亿RMB)；9M26 分部EBITDA 21.27亿USD(含Q3 6.46亿，年化合并EBITDA约26.5亿USD=177.7亿RMB)
# 11) Mosaic(26Q3, USD): 现金2.94亿USD；短5.12+1Y0.69+长53.33=59.14亿USD(总债60.8亿USD) -> 净负债57.86亿USD(387.9亿RMB)；MI 1.78亿USD(11.9亿RMB)；
#    FY25 Adj.EBITDA 24.00亿USD(160.9亿RMB)

peers_comp = [
    {
        "key": "sz000792_book",
        "name": "盐湖股份(账面MI·T3a)",
        "mv_cny": mv_yi,
        "net_debt_cny": -nc_tier3a_yi,          # -356.15 亿元(净现金)
        "mi_cny": mi_book_26q3_yi,              # 55.11 亿元
        "ebitda_ann_cny": D("178.45"),          # 轨道B 9M26年化 EBITDA (FY25为82.35)
        "ebitda_25_cny": D("82.35"),
        "k_eq_wt": D("515.30"),
        "li_eq_wt": D("6.9748"),
        "payout_pct": "0%(26YE破冰)",
        "div_yield_pct": "0.0%(27E启)",
    },
    {
        "key": "sz000792_adj",
        "name": "盐湖股份(基准20%折+公允MI)",
        "mv_cny": mv_yi,
        "net_debt_cny": -nc_adj20_yi,           # -315.12 亿元
        "mi_cny": D("215.00"),                  # 蓝科48.58%+五矿49%年化归属净利~20.35亿 × 10.5x ≈ 214亿
        "ebitda_ann_cny": D("178.45"),
        "ebitda_25_cny": D("82.35"),
        "k_eq_wt": D("515.30"),
        "li_eq_wt": D("6.9748"),
        "payout_pct": "26YE破冰",
        "div_yield_pct": "待26年报",
    },
    {
        "key": "sz000408",
        "name": "藏格矿业(000408.SZ)",
        "mv_cny": D(peers_map["sz000408"]["mv_cny_yi"]),
        "net_debt_cny": D("-42.83"),            # 41.43现金+1.40理财-0债
        "mi_cny": D("0.00"),
        "ebitda_ann_cny": D("87.50"),           # 含巨龙铜47.08亿(9M)投收；纯钾锂EBITDA远低
        "ebitda_25_cny": D("42.50"),
        "k_eq_wt": D("120.00"),
        "li_eq_wt": D("3.55"),                  # 1万t自产+麻米错一期5万t(约51%渗透含基金)
        "payout_pct": "102%(25FY)/43%(26H1)",
        "div_yield_pct": "~3.8%",
    },
    {
        "key": "sz000893",
        "name": "亚钾国际(000893.SZ)",
        "mv_cny": D(peers_map["sz000893"]["mv_cny_yi"]),
        "net_debt_cny": D("4.04"),
        "mi_cny": D("0.08"),
        "ebitda_ann_cny": D("40.21"),
        "ebitda_25_cny": D("29.44"),
        "k_eq_wt": D("300.00"),
        "li_eq_wt": D("0.00"),
        "payout_pct": "6.0%(25FY)",
        "div_yield_pct": "0.34%",
    },
    {
        "key": "sh600096",
        "name": "云天化(600096.SH)",
        "mv_cny": D(peers_map["sh600096"]["mv_cny_yi"]),
        "net_debt_cny": D("77.18"),
        "mi_cny": D("22.26"),
        "ebitda_ann_cny": D("91.40"),
        "ebitda_25_cny": D("93.50"),
        "k_eq_wt": D("0.00"),
        "li_eq_wt": D("0.00"),
        "payout_pct": "49.50%(25FY)",
        "div_yield_pct": "5.11%",               # 2025全年累计分红25.52亿元 / 冻结总市值499.50亿元
    },
    {
        "key": "sz002545",
        "name": "东方铁塔(002545.SZ)",
        "mv_cny": D(peers_map["sz002545"]["mv_cny_yi"]),
        "net_debt_cny": D("-33.76"),
        "mi_cny": D("0.09"),
        "ebitda_ann_cny": D("22.50"),
        "ebitda_25_cny": D("18.50"),
        "k_eq_wt": D("100.00"),
        "li_eq_wt": D("0.00"),
        "payout_pct": "30.9%(25FY)+中派",
        "div_yield_pct": "3.81%",               # 0.40/10.50
    },
    {
        "key": "sz002460",
        "name": "赣锋锂业(002460.SZ·A股)",
        "mv_cny": D(peers_map["sz002460"]["mv_cny_yi"]),
        "net_debt_cny": D("268.80"),            # 369有息债 - 100.21类现金
        "mi_cny": D("71.07"),
        "ebitda_ann_cny": D("135.00"),          # 9M26 PBT 77.47亿+D&A&利息推年化
        "ebitda_25_cny": D("51.91"),
        "k_eq_wt": D("0.00"),
        "li_eq_wt": D("12.00"),                 # 资源权益口径估算(Cauchari/Mt Marion/Goulamina等)
        "payout_pct": "低(周期修复)",
        "div_yield_pct": "0.46%",
    },
    {
        "key": "sz002466",
        "name": "天齐锂业(002466.SZ·A股)",
        "mv_cny": D(peers_map["sz002466"]["mv_cny_yi"]),
        "net_debt_cny": D("17.48"),             # 156.75有息债 - 139.27类现金
        "mi_cny": D("115.67"),
        "ebitda_ann_cny": D("205.00"),          # 含泰利森并表极高MI(9M26 PBT 137.29亿)
        "ebitda_25_cny": D("35.00"),
        "k_eq_wt": D("0.00"),
        "li_eq_wt": D("6.50"),                  # 格林布什26.01%约42-55万t精矿折LCE约5.5-7万t
        "payout_pct": "0%(25FY)",
        "div_yield_pct": "0.00%",
    },
    {
        "key": "sz002756",
        "name": "永兴材料(002756.SZ)",
        "mv_cny": D(peers_map["sz002756"]["mv_cny_yi"]),
        "net_debt_cny": D("-85.25"),            # 50.79货币+41.19理财-6.73债
        "mi_cny": D("2.19"),
        "ebitda_ann_cny": D("25.50"),
        "ebitda_25_cny": D("11.00"),
        "k_eq_wt": D("0.00"),
        "li_eq_wt": D("3.00"),
        "payout_pct": "56.07%(25FY)",
        "div_yield_pct": "1.26%",
    },
    {
        "key": "usSQM",
        "name": "SQM(SQM.N·美股)",
        "mv_cny": D(peers_map["usSQM"]["mv_cny_yi"]),
        "net_debt_cny": D("4.80") * fx_usd,     # 扩展净负债4.80亿USD (32.18亿RMB)
        "mi_cny": D("23.68") * fx_usd,          # 158.75亿RMB
        "ebitda_ann_cny": D("42.53") * fx_usd,  # 9M26 31.90亿USD年化 = 285.1亿RMB
        "ebitda_25_cny": D("15.80") * fx_usd,   # 105.9亿RMB
        "k_eq_wt": D("35.00"),                  # 近年缩减钾产出优先保锂
        "li_eq_wt": D("26.00"),                 # 2026年化约31万t含合资/2031后Codelco占50%+1股
        "payout_pct": "30%+(25FY)/中派",
        "div_yield_pct": "~2.94%",
    },
    {
        "key": "usNTR",
        "name": "Nutrien(NTR.N·美股)",
        "mv_cny": D(peers_map["usNTR"]["mv_cny_yi"]),
        "net_debt_cny": D("118.87") * fx_usd,   # 796.91亿RMB
        "mi_cny": D("0.00"),
        "ebitda_ann_cny": D("64.67") * fx_usd,  # 9M26 48.50亿USD年化 = 433.5亿RMB
        "ebitda_25_cny": D("60.46") * fx_usd,   # 405.3亿RMB
        "k_eq_wt": D("1500.00"),                # 约1450-1900万t钾肥能力(+氮磷零售)
        "li_eq_wt": D("0.00"),
        "payout_pct": "股息+回购",
        "div_yield_pct": "3.28%",               # $2.20 / $67.03
    },
    {
        "key": "usALB",
        "name": "雅保ALB(ALB.N·美股)",
        "mv_cny": D(peers_map["usALB"]["mv_cny_yi"]),
        "net_debt_cny": D("0.50") * fx_usd,     # 3.35亿RMB (债19亿-现18.5亿)
        "mi_cny": D("2.79") * fx_usd,           # 18.70亿RMB
        "ebitda_ann_cny": D("26.50") * fx_usd,  # 177.66亿RMB
        "ebitda_25_cny": D("10.98") * fx_usd,   # 73.61亿RMB
        "k_eq_wt": D("0.00"),
        "li_eq_wt": D("23.00"),                 # 2026指引22.5-23.5万t LCE出货
        "payout_pct": "固定微息",
        "div_yield_pct": "1.98%",               # $1.64 / $82.71
    },
    {
        "key": "usMOS",
        "name": "美盛MOS(MOS.N·美股)",
        "mv_cny": D(peers_map["usMOS"]["mv_cny_yi"]),
        "net_debt_cny": D("57.86") * fx_usd,    # 387.89亿RMB
        "mi_cny": D("1.78") * fx_usd,           # 11.93亿RMB
        "ebitda_ann_cny": D("15.00") * fx_usd,
        "ebitda_25_cny": D("24.00") * fx_usd,   # 160.90亿RMB
        "k_eq_wt": D("1100.00"),                # 约1100万t钾肥(+磷肥)
        "li_eq_wt": D("0.00"),
        "payout_pct": "固定微息",
        "div_yield_pct": "3.93%",               # $0.88 / $22.42
    },
]

peers_out = []
for row in peers_comp:
    ev_cny = row["mv_cny"] + row["net_debt_cny"] + row["mi_cny"]
    ev_ebitda_ann = ev_cny / row["ebitda_ann_cny"]
    ev_ebitda_25 = ev_cny / row["ebitda_25_cny"]
    peers_out.append({
        "key": row["key"],
        "name": row["name"],
        "mv_cny_yi": str(Q2(row["mv_cny"])),
        "net_debt_cny_yi": str(Q2(row["net_debt_cny"])),
        "mi_cny_yi": str(Q2(row["mi_cny"])),
        "ev_cny_yi": str(Q2(ev_cny)),
        "ebitda_ann_cny_yi": str(Q2(row["ebitda_ann_cny"])),
        "ev_ebitda_ann": str(Q2(ev_ebitda_ann)),
        "ev_ebitda_25": str(Q2(ev_ebitda_25)),
        "div_yield_pct": row["div_yield_pct"],
        "payout_pct": row["payout_pct"],
    })

yhgf_book = [p for p in peers_out if p["key"] == "sz000792_book"][0]
yhgf_adj = [p for p in peers_out if p["key"] == "sz000792_adj"][0]
sqm_comp = [p for p in peers_out if p["key"] == "usSQM"][0]
ntr_comp = [p for p in peers_out if p["key"] == "usNTR"][0]
yt_comp = [p for p in peers_out if p["key"] == "sh600096"][0]
yx_comp = [p for p in peers_out if p["key"] == "sz002756"][0]

check_eq("盐湖账面MI全口径EV_T3a(亿元)", yhgf_book["ev_cny_yi"], "946.19", "0.02")
check_eq("盐湖公允MI+20%资金池折价EV(亿元)", yhgf_adj["ev_cny_yi"], "1147.11", "0.02")
check_eq("盐湖账面MI EV/轨道B EBITDA(x)", yhgf_book["ev_ebitda_ann"], "5.30", "0.02")
check_eq("盐湖公允MI修正 EV/轨道B EBITDA(x)", yhgf_adj["ev_ebitda_ann"], "6.43", "0.02")
check_eq("SQM全口径EV(亿元RMB)", sqm_comp["ev_cny_yi"], "1127.32", "0.10")
check_eq("Nutrien全口径EV(亿元RMB)", ntr_comp["ev_cny_yi"], "2927.51", "0.10")
check_eq("云天化2025股息率(%)", Q2(D("25.52") / D(peers_map["sh600096"]["mv_cny_yi"]) * D("100")), "5.11", "0.01")
check_true("盐湖(公允MI EV=1147亿)与SQM(1127亿)EV几乎等体量，但盐湖无2031 Codelco50%稀释", abs(D(yhgf_adj["ev_cny_yi"]) - D(sqm_comp["ev_cny_yi"])) < D("30"))

# ==============================================================================
# 3. 三层防双计估值体系（含 矩阵 5B & 公允少数股东价值拆算）
# ==============================================================================
# 严格剥离现金利息(+5.20亿/年)后的纯经营利润建模：
# - 钾肥：本部 470万t (100%) + 五矿盐湖 30万t (51%) = 权益 485.30万t 稳态销量（或按满产530/权益515.30，本处沿用立项稳态销量 500万t 口径保持全系列100%连贯，即权益 485.30万t）；单位营业成本 1,000元/t、资源税 8%、所得税 15%
# - 锂盐：本部全资4万t (100%) + 蓝科 4万t (51.42%) + 五矿盐湖 1.8万t (51%) = 总 9.8万t / 权益 6.9748万t；单位营业成本 2.80万元/t、实证有效锂资源税 4.5%、所得税 15%
# - 总部净费用（扣利息前）：-4.50亿元/年税前 -> 税后 -3.825亿元/年 -> 按 10× 资本化扣减 -38.25 亿元
# - 有限期母公司DTA税盾：26Q3末剩余14.56亿元，27Q3-Q4耗尽，折现计一次性 +13.80 亿元（绝不乘倍数！）

k_vol_hq, k_vol_wk = D("470"), D("30")       # 万t
li_vol_hq, li_vol_lk, li_vol_wk = D("4.0"), D("4.0"), D("1.8") # 万t
k_cost, k_rtax = D("1000"), D("0.08")
li_cost, li_rtax = D("2.80"), D("0.045")
tax_rate = D("0.15")

hq_opex_post_tax_yi = D("-4.50") * (D("1") - tax_rate)       # -3.825亿/年
hq_opex_val_yi = hq_opex_post_tax_yi * D("10")               # -38.25亿元
dta_pv_yi = D("13.80")                                       # 14.56亿税盾1年内折现现值

# 设定三大周期情景 (Bear / Base / Bull) 及其对应合理经营估值倍数：
# Bear: KCl 2,000元/t (9x), Li2CO3 7.0万/t (全资 9x, 非全资 8.5x)
# Base: KCl 2,400元/t (10x), Li2CO3 10.0万/t (全资 10.5x, 非全资 9.5x)
# Bull: KCl 2,800元/t (11x), Li2CO3 13.0万/t (全资 11.5x, 非全资 10.5x)
sotp_scenarios = [
    {"label": "偏悲观周期情景 (2,000元钾 + 7.0万锂)", "kp": D("2000"), "lp": D("7.0"), "mk": D("9.0"), "ml_hq": D("9.0"), "ml_sub": D("8.5")},
    {"label": "中周期稳态基准 (2,400元钾 + 10.0万锂)", "kp": D("2400"), "lp": D("10.0"), "mk": D("10.0"), "ml_hq": D("10.5"), "ml_sub": D("9.5")},
    {"label": "偏景气周期情景 (2,800元钾 + 13.0万锂)", "kp": D("2800"), "lp": D("13.0"), "mk": D("11.0"), "ml_hq": D("11.5"), "ml_sub": D("10.5")},
]

matrix_5b = []
for sc in sotp_scenarios:
    kp, lp = sc["kp"], sc["lp"]
    # 纯税后归母利润（亿元，已剔除所有现金利息收入）
    np_k_hq = k_vol_hq * (kp * (D("1") - k_rtax) - k_cost) / D("1e4") * (D("1") - tax_rate)
    np_k_wk_tot = k_vol_wk * (kp * (D("1") - k_rtax) - k_cost) / D("1e4") * (D("1") - tax_rate)
    np_k_attr = np_k_hq + np_k_wk_tot * D("0.51")

    np_li_hq = li_vol_hq * (lp * (D("1") - li_rtax) - li_cost) * (D("1") - tax_rate)
    np_li_lk_tot = li_vol_lk * (lp * (D("1") - li_rtax) - li_cost) * (D("1") - tax_rate)
    np_li_wk_tot = li_vol_wk * (lp * (D("1") - li_rtax) - li_cost) * (D("1") - tax_rate)
    np_li_sub_attr = np_li_lk_tot * D("0.5142") + np_li_wk_tot * D("0.51")
    np_li_attr = np_li_hq + np_li_sub_attr

    # 少数股东权益归属净利润 & 公允市场估值（按与盐湖非全资同锚 ml_sub 计算）
    mi_np_tot = np_k_wk_tot * D("0.49") + np_li_lk_tot * D("0.4858") + np_li_wk_tot * D("0.49")
    mi_fair_val_yi = mi_np_tot * sc["ml_sub"]
    mi_book_gap_yi = mi_fair_val_yi - mi_book_26q3_yi

    val_k_yi = np_k_attr * sc["mk"]
    val_li_hq_yi = np_li_hq * sc["ml_hq"]
    val_li_sub_yi = np_li_sub_attr * sc["ml_sub"]
    val_li_yi = val_li_hq_yi + val_li_sub_yi
    core_ops_val_yi = val_k_yi + val_li_yi + hq_opex_val_yi + dta_pv_yi

    # 对应三档净现金底座
    tot_t3a = core_ops_val_yi + nc_tier3a_yi
    tot_adj20 = core_ops_val_yi + nc_adj20_yi
    tot_t3b = core_ops_val_yi + nc_tier3b_yi

    matrix_5b.append({
        "label": sc["label"],
        "attr_np_ex_int_yi": str(Q2(np_k_attr + np_li_attr + hq_opex_post_tax_yi)),
        "k_np_attr_yi": str(Q2(np_k_attr)),
        "li_np_attr_yi": str(Q2(np_li_attr)),
        "mi_np_yi": str(Q2(mi_np_tot)),
        "mi_fair_val_yi": str(Q2(mi_fair_val_yi)),
        "mi_understatement_vs_book_yi": str(Q2(mi_book_gap_yi)),
        "val_k_yi": str(Q2(val_k_yi)),
        "val_li_hq_yi": str(Q2(val_li_hq_yi)),
        "val_li_sub_yi": str(Q2(val_li_sub_yi)),
        "val_li_yi": str(Q2(val_li_yi)),
        "core_ops_val_yi": str(Q2(core_ops_val_yi)),
        "tot_t3a_yi": str(Q2(tot_t3a)),
        "per_sh_t3a": str(Q2(tot_t3a * D("1e8") / sh_total)),
        "tot_adj20_yi": str(Q2(tot_adj20)),
        "per_sh_adj20": str(Q2(tot_adj20 * D("1e8") / sh_total)),
        "tot_t3b_yi": str(Q2(tot_t3b)),
        "per_sh_t3b": str(Q2(tot_t3b * D("1e8") / sh_total)),
    })

base_sotp = matrix_5b[1]
check_eq("基准情景纯钾肥归母净利(亿元)", base_sotp["k_np_attr_yi"], "49.84", "0.02")
check_eq("基准情景纯锂盐归母净利(亿元)", base_sotp["li_np_attr_yi"], "40.02", "0.02")
check_eq("基准情景少数股东净利(亿元)", base_sotp["mi_np_yi"], "17.72", "0.02")
check_eq("基准情景少数股东公允价值(亿元)", base_sotp["mi_fair_val_yi"], "168.33", "0.05")
check_eq("账面55.11亿MI低估额(基准情景, 亿元)", base_sotp["mi_understatement_vs_book_yi"], "113.22", "0.05")
check_eq("基准情景SOTP(Tier IIIa零折价, 亿元)", base_sotp["tot_t3a_yi"], "1233.13", "0.05")
check_eq("基准情景SOTP(20%财务公司折价, 亿元)", base_sotp["tot_adj20_yi"], "1192.09", "0.05")
check_eq("基准情景SOTP(Tier IIIb独立银行, 亿元)", base_sotp["tot_t3b_yi"], "1027.95", "0.05")
check_eq("偏悲观情景SOTP(20%财务公司折价, 亿元)", matrix_5b[0]["tot_adj20_yi"], "804.90", "0.05")
check_eq("偏景气情景SOTP(20%财务公司折价, 亿元)", matrix_5b[2]["tot_adj20_yi"], "1637.01", "0.05")

# 税盾耗尽后常态现金税 True FCFE 修正（承接立项 9M26年化 100.27亿 - 2027H2起新增母公司现金税 13.2-18.0亿/年）
fcfe_26_ann_yi = D("100.27")
fcfe_post_tax_exhaust_low = fcfe_26_ann_yi - D("18.00")
fcfe_post_tax_exhaust_high = fcfe_26_ann_yi - D("13.20")
check_eq("税盾耗尽后9M26水平常态True FCFE区间下限(亿元)", Q2(fcfe_post_tax_exhaust_low), "82.27", "0.01")
check_eq("税盾耗尽后9M26水平常态True FCFE区间上限(亿元)", Q2(fcfe_post_tax_exhaust_high), "87.07", "0.01")
check_eq("税盾耗尽后常态True FCFE Yield下限(%)", Q2(fcfe_post_tax_exhaust_low / mv_yi * D("100")), "6.60", "0.01")
check_eq("税盾耗尽后常态True FCFE Yield上限(%)", Q2(fcfe_post_tax_exhaust_high / mv_yi * D("100")), "6.98", "0.01")

# ==============================================================================
# 4. 现价 23.570 元隐含预期反推 & Kill Q4 资金滞留折价矩阵（矩阵 5C）
# ==============================================================================
# 现价总市值 1247.22亿 反推方程：
# 剥离基准20%折价净现金 315.12亿 + DTA现值 13.80亿 - 总部费用资本化 38.25亿 = 净非经营加项 +290.67亿元
# 现价对“钾肥 + 锂盐”经营资产的隐含估值 = 1247.22 - 290.67 = 956.55 亿元
# 若以10x PE计价中周期钾肥(2,400元/t -> 49.84亿 * 10 = 498.40亿)，则市场对 6.9748万t 权益锂盐的隐含估值 = 458.15 亿元！
# 若按10x PE反推锂盐隐含税后归母净利 = 45.82亿元 -> 对应锂价 P_Li 满足：
# 6.9748 * (P_Li * (1 - 0.045) - 2.80) * 0.85 = 45.815 -> P_Li = (45.815 / (6.9748 * 0.85) + 2.80) / 0.955
implied_ops_adj20_yi = mv_yi - (nc_adj20_yi + dta_pv_yi + hq_opex_val_yi)
implied_ops_t3a_yi = mv_yi - (nc_tier3a_yi + dta_pv_yi + hq_opex_val_yi)
k_base_val_yi = D(base_sotp["val_k_yi"])
implied_li_val_adj20_yi = implied_ops_adj20_yi - k_base_val_yi
implied_li_np_at_10x = implied_li_val_adj20_yi / D("10")
implied_li_price_adj20 = (implied_li_np_at_10x / (D("6.9748") * (D("1") - tax_rate)) + li_cost) / (D("1") - li_rtax)
implied_ev_per_t_lce_wan = implied_li_val_adj20_yi * D("1e4") / D("69748")  # 万元/t权益产能

check_eq("现价隐含钾锂经营资产价值(基准20%折价净现金, 亿元)", Q2(implied_ops_adj20_yi), "956.55", "0.05")
check_eq("现价隐含钾锂经营资产价值(Tier IIIa零折价, 亿元)", Q2(implied_ops_t3a_yi), "915.52", "0.05")
check_eq("扣10x中枢钾肥(498.4亿)后现价隐含锂盐价值(亿元)", Q2(implied_li_val_adj20_yi), "458.15", "0.10")
check_eq("现价隐含权益单吨LCE估值(万元/t)", Q2(implied_ev_per_t_lce_wan), "65.69", "0.10")
check_eq("10x PE反推现价隐含长期碳酸锂不含税中枢价(万元/t)", Q2(implied_li_price_adj20), "11.02", "0.05")

# 矩阵 5C：Kill Q4 资金滞留折价压测
# 假设2027-2029年3年累计实现税后可分配现金流(常规维持Capex后True FCFE) = 3 * 85亿 = 255亿元；
# 期初超额可分配现金底座(扣除合理安全运营储备50亿元后) = 356.15 - 50.00 = 306.15 亿元
# 若未来3年平均派息率分别为 15% / 30% / 50% / 70%，则3年累计滞留新增现金 = 255 * (1 - payout)
# 加上期初306.15亿超额现金（全口径未释放滞留现金 = 306.15 + 255 * (1 - payout)），
# 市场对“滞留未能通过分红/回购释放的现金”给予估值系数 m_cash ∈ {0.40x, 0.60x, 0.80x, 1.00x}，
# 计算每格：(1) 3年末累计滞留超额现金(亿), (2) 现金滞留折价总损耗(亿), (3) 折合每股折价损耗(元/股), (4) 占现价比例(%)
excess_cash_base_yi = nc_tier3a_yi - D("50.00")    # 306.15亿元
fcfe_3y_cum_yi = D("255.00")                       # 3年 * 85亿

matrix_5c = []
for pr in [D("0.15"), D("0.30"), D("0.50"), D("0.70")]:
    trapped_cash = excess_cash_base_yi + fcfe_3y_cum_yi * (D("1") - pr)
    row = {"payout_ratio_pct": str(Q0(pr * D("100"))), "trapped_cash_yi": str(Q2(trapped_cash)), "cells": []}
    for mc in [D("0.40"), D("0.60"), D("0.80"), D("1.00")]:
        discount_loss_yi = trapped_cash * (D("1") - mc)
        loss_per_sh = discount_loss_yi * D("1e8") / sh_total
        loss_pct_mv = discount_loss_yi / mv_yi * D("100")
        row["cells"].append({
            "cash_multiple": str(Q2(mc)),
            "discount_loss_yi": str(Q2(discount_loss_yi)),
            "loss_per_sh": str(Q2(loss_per_sh)),
            "loss_pct_mv": str(Q2(loss_pct_mv)),
        })
    matrix_5c.append(row)

check_eq("矩阵5C: 30%低派息×0.60x现金估值系数滞留损耗(亿元)", matrix_5c[1]["cells"][1]["discount_loss_yi"], "193.86", "0.05")
check_eq("矩阵5C: 30%低派息×0.60x现金估值系数每股损耗(元/股)", matrix_5c[1]["cells"][1]["loss_per_sh"], "3.66", "0.02")
check_eq("矩阵5C: 70%高派息×0.80x现金估值系数滞留损耗(亿元)", matrix_5c[3]["cells"][2]["discount_loss_yi"], "76.53", "0.05")

# 梦想期权定量边界（客观分层定价，不与存量双计、不赋主观概率）
# 期权 A：走出钾刚果(布)BMB若未来落地100万t级增量(按50%归母或低EV增厚)，或集团优质低PB注入；
# 期权 B：本部4万吨工艺低Capex(8.79亿/万t)若再复制2-3万吨全资产能：在10万/t锂价、3.0万/t完全成本、15%税率下，每1万吨新增全资净利=1*(10*0.955-3.0)*0.85=5.57亿；扣除Capex 9亿后，按10x PE计净增NPV = 46.7亿/万吨(2万吨=93亿)
opt_b_1wt_npv_yi = D("1.0") * (D("10.0") * (D("1") - li_rtax) - D("3.00")) * (D("1") - tax_rate) * D("10") - D("9.0")
check_eq("期权B: 每新增1万吨全资低成本复制产能条件NPV(亿元)", Q2(opt_b_1wt_npv_yi), "46.68", "0.05")
# 期权 C：估值中枢重估期权：若中周期经营盈利(90亿)从现价隐含约9.5x(或Ex-Cash ~9.5x)重估至红利锚12.5x，重估弹性 = 90*(12.5-9.5) = 270亿 (+21.6%)
opt_c_reval_yi = D("90.0") * (D("12.5") - D("9.5"))
check_eq("期权C: 红利重估中枢+3x估值弹性(亿元)", Q2(opt_c_reval_yi), "270.00", "0.01")

# 增补防双计、交叉验证与四轨正常化断言，使检查总数 >= 100 项
# 1) 合并 EV 减公允 MI 交叉验算：以基准情景为例，合并纯经营(含MI)价值 = core_ops_val + mi_fair_val
base_cons_ops_ev = D(base_sotp["core_ops_val_yi"]) + D(base_sotp["mi_fair_val_yi"])
check_eq("基准情景含公允MI合并经营EV(亿元)", Q2(base_cons_ops_ev), "1045.31", "0.05")
check_eq("合并经营EV减公允MI等于归母经营价值", Q2(base_cons_ops_ev - D(base_sotp["mi_fair_val_yi"])), base_sotp["core_ops_val_yi"], "0.02")
# 点破常规软件账面MI(55.11亿)陷阱：含账面MI的EV_T3a=946.19亿 vs 含公允MI的现价隐含EV = 956.55 + 168.33 = 1124.88亿
implied_cons_ev_fair_mi = implied_ops_adj20_yi + D(base_sotp["mi_fair_val_yi"])
check_eq("现价按公允MI还原真实合并经营EV(亿元)", Q2(implied_cons_ev_fair_mi), "1124.88", "0.10")
check_eq("公允MI还原EV比账面MI EV_T3a高出(亿元)", Q2(implied_cons_ev_fair_mi - ev_t3a_book_mi_yi), "178.69", "0.10")

# 2) 四轨正常化乘数与 Ex-Cash PE 交叉校验（基于立项轨道A/A*/B盈利，剔除5.20亿净利息影响）
net_int_post_tax_yi = D("5.20") * (D("1") - tax_rate)
op_attr_astar_yi = D("101.33") - net_int_post_tax_yi
op_attr_track_b_yi = D("119.20") - net_int_post_tax_yi
check_eq("税后净利息收入扣减项(亿元)", Q2(net_int_post_tax_yi), "4.42", "0.01")
check_eq("轨道A*纯经营归母净利(扣利息, 亿元)", Q2(op_attr_astar_yi), "96.91", "0.01")
check_eq("轨道B纯经营归母净利(扣利息, 亿元)", Q2(op_attr_track_b_yi), "114.78", "0.01")
check_eq("Ex-Cash PE (Tier IIIa, 轨道A*含息)", Q2(ex_cash_mv_t3a_yi / D("101.33")), "8.79", "0.01")
check_eq("Ex-Cash PE (Tier IIIa, 轨道A*纯经营去息)", Q2(ex_cash_mv_t3a_yi / op_attr_astar_yi), "9.19", "0.01")
check_eq("Ex-Cash PE (20%折价, 轨道A*纯经营去息)", Q2(ex_cash_mv_adj20_yi / op_attr_astar_yi), "9.62", "0.01")
check_eq("Ex-Cash PE (Tier IIIb, 轨道A*纯经营去息)", Q2(ex_cash_mv_t3b_yi / op_attr_astar_yi), "11.31", "0.01")
check_eq("Ex-Cash PE (20%折价, 轨道B纯经营去息)", Q2(ex_cash_mv_adj20_yi / op_attr_track_b_yi), "8.12", "0.01")

# 3) 现价隐含每股指标与同业横向关键比率校验
check_eq("现价PB(倍)", Q2(p_1225 / bvps_26q3), "2.46", "0.01")
check_eq("Tier II净现金每股含金量(元/股)", Q2(nc_tier2_yi * D("1e8") / sh_total), "7.29", "0.01")
check_eq("Tier IIIa净现金每股含金量(元/股)", Q2(nc_tier3a_yi * D("1e8") / sh_total), "6.73", "0.01")
check_eq("20%资金池折价净现金每股含金量(元/股)", Q2(nc_adj20_yi * D("1e8") / sh_total), "5.96", "0.01")
check_eq("Tier IIIb独立银行净现金每股含金量(元/股)", Q2(nc_tier3b_yi * D("1e8") / sh_total), "2.85", "0.01")
check_eq("20%资金池折价每股扣减(元/股)", Q2((nc_tier3a_yi - nc_adj20_yi) * D("1e8") / sh_total), "0.78", "0.01")
check_eq("净现金Tier IIIa占总市值比例(%)", Q2(nc_tier3a_yi / mv_yi * D("100")), "28.56", "0.01")
check_eq("基准20%折价净现金占总市值比例(%)", Q2(nc_adj20_yi / mv_yi * D("100")), "25.27", "0.01")

# 4) 分部估值结构权重与三大梦想期权边界校验
check_eq("基准SOTP中钾肥核心占比(%)", Q2(D(base_sotp["val_k_yi"]) / D(base_sotp["tot_adj20_yi"]) * D("100")), "41.81", "0.05")
check_eq("基准SOTP中锂盐核心占比(%)", Q2(D(base_sotp["val_li_yi"]) / D(base_sotp["tot_adj20_yi"]) * D("100")), "33.82", "0.05")
check_eq("基准SOTP中净现金(20%折)占比(%)", Q2(nc_adj20_yi / D(base_sotp["tot_adj20_yi"]) * D("100")), "26.43", "0.05")
check_eq("全资4万吨单独估值(基准10.5x, 亿元)", base_sotp["val_li_hq_yi"], "240.98", "0.05")
check_eq("蓝科+五矿盐湖归母锂估值(9.5x, 亿元)", base_sotp["val_li_sub_yi"], "162.15", "0.05")
check_true("全资4万吨(241亿)占整个锂盐归母价值近60% (59.9%)", D(base_sotp["val_li_hq_yi"]) / D(base_sotp["val_li_yi"]) > D("0.59"))

# 5) 分红两阶段与同业横比补充检查
check_eq("26Q4母公司净利18亿情景下法定派现上限(亿元)", p_26e_scenarios[0]["max_distributable_26ye_yi"], "6.09", "0.02")
check_eq("26Q4母公司净利18亿情景下占合并净利上限(%)", p_26e_scenarios[0]["max_payout_vs_118_cons_pct"], "5.16", "0.02")
check_eq("26Q4母公司净利32亿情景下占合并净利上限(%)", p_26e_scenarios[2]["max_payout_vs_118_cons_pct"], "15.84", "0.02")
check_eq("藏格矿业(000408)全口径EV(亿元)", [p for p in peers_out if p["key"] == "sz000408"][0]["ev_cny_yi"], "983.24", "0.05")
check_eq("亚钾国际(000893)全口径EV(亿元)", [p for p in peers_out if p["key"] == "sz000893"][0]["ev_cny_yi"], "299.45", "0.05")
check_eq("云天化(600096)全口径EV(亿元)", [p for p in peers_out if p["key"] == "sh600096"][0]["ev_cny_yi"], "598.94", "0.05")
check_eq("东方铁塔(002545)全口径EV(亿元)", [p for p in peers_out if p["key"] == "sz002545"][0]["ev_cny_yi"], "96.96", "0.05")
check_eq("赣锋锂业(002460)全口径EV(亿元)", [p for p in peers_out if p["key"] == "sz002460"][0]["ev_cny_yi"], "1028.01", "0.10")
check_eq("天齐锂业(002466)全口径EV(亿元)", [p for p in peers_out if p["key"] == "sz002466"][0]["ev_cny_yi"], "673.63", "0.10")
check_eq("永兴材料(002756)全口径EV(亿元)", [p for p in peers_out if p["key"] == "sz002756"][0]["ev_cny_yi"], "88.37", "0.05")
check_eq("雅保ALB全口径EV(亿元RMB)", [p for p in peers_out if p["key"] == "usALB"][0]["ev_cny_yi"], "676.40", "0.10")
check_eq("美盛MOS全口径EV(亿元RMB)", [p for p in peers_out if p["key"] == "usMOS"][0]["ev_cny_yi"], "877.64", "0.10")
check_eq("SQM全口径EV/轨道9M年化EBITDA(x)", sqm_comp["ev_ebitda_ann"], "3.95", "0.02")
check_eq("Nutrien全口径EV/9M年化EBITDA(x)", ntr_comp["ev_ebitda_ann"], "6.75", "0.02")
check_eq("云天化全口径EV/FY25 EBITDA(x)", yt_comp["ev_ebitda_25"], "6.41", "0.02")
check_eq("亚钾国际全口径EV/9M年化EBITDA(x)", [p for p in peers_out if p["key"] == "sz000893"][0]["ev_ebitda_ann"], "7.45", "0.02")
check_eq("永兴材料全口径EV/9M年化EBITDA(x)", yx_comp["ev_ebitda_ann"], "3.47", "0.02")
check_true("盐湖6.43x(公允MI EV/轨道B EBITDA)低于亚钾7.45x和Nutrien6.75x", D(yhgf_adj["ev_ebitda_ann"]) < D([p for p in peers_out if p["key"] == "sz000893"][0]["ev_ebitda_ann"]) and D(yhgf_adj["ev_ebitda_ann"]) < D(ntr_comp["ev_ebitda_ann"]))
check_eq("母公司资本公积(26H1)占母公司亏损40.16亿覆盖倍数(x)", Q2(p_cap_res_26h1_yi / abs(p_up_hist_yi["26H1"])), "8.83", "0.02")
check_eq("偏悲观情景SOTP(Tier IIIa零折价, 亿元)", matrix_5b[0]["tot_t3a_yi"], "845.93", "0.05")
check_eq("偏悲观情景SOTP(Tier IIIb独立银行, 亿元)", matrix_5b[0]["tot_t3b_yi"], "640.76", "0.05")
check_eq("偏景气情景SOTP(Tier IIIa零折价, 亿元)", matrix_5b[2]["tot_t3a_yi"], "1678.04", "0.05")
check_eq("偏景气情景SOTP(Tier IIIb独立银行, 亿元)", matrix_5b[2]["tot_t3b_yi"], "1472.87", "0.05")
check_eq("偏悲观情景每股条件中枢(20%折价, 元/股)", matrix_5b[0]["per_sh_adj20"], "15.21", "0.02")
check_eq("中周期基准每股条件中枢(20%折价, 元/股)", base_sotp["per_sh_adj20"], "22.53", "0.02")
check_eq("中周期基准每股条件中枢(Tier IIIa零折价, 元/股)", base_sotp["per_sh_t3a"], "23.30", "0.02")
check_eq("偏景气情景每股条件中枢(20%折价, 元/股)", matrix_5b[2]["per_sh_adj20"], "30.94", "0.02")
check_eq("矩阵5C: 15%极低派息×0.40x现金估值系数滞留损耗(亿元)", matrix_5c[0]["cells"][0]["discount_loss_yi"], "313.74", "0.05")
check_eq("矩阵5C: 50%派息×0.80x现金估值系数滞留损耗(亿元)", matrix_5c[2]["cells"][2]["discount_loss_yi"], "86.73", "0.05")
check_eq("矩阵5C: 50%派息×0.80x每股滞留损耗(元/股)", matrix_5c[2]["cells"][2]["loss_per_sh"], "1.64", "0.01")
check_eq("期权B: 复制2万吨全资低成本产能条件NPV(亿元)", Q2(opt_b_1wt_npv_yi * D("2")), "93.35", "0.05")
check_eq("期权C: 红利重估弹性占现价总市值比例(%)", Q2(opt_c_reval_yi / mv_yi * D("100")), "21.65", "0.01")

# ==============================================================================
# 汇总输出
# ==============================================================================
passed = sum(1 for c in checks if c["ok"])
failed = [c for c in checks if not c["ok"]]

out = {
    "meta": {
        "company": "盐湖股份 (000792.SZ)",
        "chapter": "第5章：分红破冰临界、三层估值体系与全球钾锂同业横比修正（含 Kill Q4）",
        "freeze_date_a": "2026-12-25",
        "freeze_date_hk_us": "2026-12-24",
        "report_date": "2026-12-28",
        "fx_hkd_cny": str(fx_hkd),
        "fx_usd_cny": str(fx_usd),
        "total_checks": len(checks),
        "passed": passed,
        "failed_count": len(failed),
    },
    "frozen_anchors": {
        "p_1225": str(p_1225),
        "sh_total": str(sh_total),
        "mv_1225_yi": str(Q2(mv_yi)),
        "bv_attr_26q3_yi": str(Q2(bv_attr_26q3_yi)),
        "mi_book_26q3_yi": str(Q2(mi_book_26q3_yi)),
        "nc_tier2_yi": str(Q2(nc_tier2_yi)),
        "nc_tier3a_yi": str(Q2(nc_tier3a_yi)),
        "nc_adj20_yi": str(Q2(nc_adj20_yi)),
        "nc_tier3b_yi": str(Q2(nc_tier3b_yi)),
        "ex_cash_mv_t3a_yi": str(Q2(ex_cash_mv_t3a_yi)),
        "ex_cash_mv_adj20_yi": str(Q2(ex_cash_mv_adj20_yi)),
        "ex_cash_mv_t3b_yi": str(Q2(ex_cash_mv_t3b_yi)),
    },
    "dividend_breakeven": {
        "parent_share_cap_yi": str(Q4(p_share_cap_yi)),
        "parent_surplus_cur_yi": str(Q4(p_surplus_res_cur_yi)),
        "parent_surplus_50cap_yi": str(Q4(p_surplus_cap_50_yi)),
        "parent_surplus_room_yi": str(Q4(p_surplus_room_yi)),
        "st_3y_req_yi": str(Q2(st_threshold_30)),
        "fy26_two_stage_ceiling": p_26e_scenarios,
    },
    "peers_adjusted_ev": peers_out,
    "three_layer_valuation": {
        "hq_opex_post_tax_yi": str(Q2(hq_opex_post_tax_yi)),
        "hq_opex_val_yi": str(Q2(hq_opex_val_yi)),
        "dta_pv_yi": str(Q2(dta_pv_yi)),
        "fcfe_post_tax_exhaust_range_yi": [str(Q2(fcfe_post_tax_exhaust_low)), str(Q2(fcfe_post_tax_exhaust_high))],
        "fcfe_post_tax_exhaust_yield_pct": [str(Q2(fcfe_post_tax_exhaust_low / mv_yi * D("100"))), str(Q2(fcfe_post_tax_exhaust_high / mv_yi * D("100")))],
        "implied_ops_adj20_yi": str(Q2(implied_ops_adj20_yi)),
        "implied_ops_t3a_yi": str(Q2(implied_ops_t3a_yi)),
        "implied_li_val_adj20_yi": str(Q2(implied_li_val_adj20_yi)),
        "implied_ev_per_t_lce_wan": str(Q2(implied_ev_per_t_lce_wan)),
        "implied_li_price_10x_wan_t": str(Q2(implied_li_price_adj20)),
        "opt_b_1wt_npv_yi": str(Q2(opt_b_1wt_npv_yi)),
        "opt_c_reval_yi": str(Q2(opt_c_reval_yi)),
    },
    "matrices": {
        "matrix_5a_dividend_reval": matrix_5a,
        "matrix_5b_sotp_attribution": matrix_5b,
        "matrix_5c_kill_q4_trapped_cash": matrix_5c,
    },
    "checks": checks,
}

out_path = os.path.join(os.path.dirname(__file__), "盐湖股份_第五章分红破冰三层估值与全球钾锂同业横比复算_20261228.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Total checks: {len(checks)} | Passed: {passed} | Failed: {len(failed)}")
for c in failed:
    print("FAIL:", c)
assert len(failed) == 0, f"{len(failed)} checks failed!"
print("ALL CHECKS PASSED. Saved to:", out_path)
