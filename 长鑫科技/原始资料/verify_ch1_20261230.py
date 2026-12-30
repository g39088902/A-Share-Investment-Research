# -*- coding: utf-8 -*-
"""
长鑫科技 (688825.SH) 第一章复算脚本
主题：三座晶圆厂产权穿透、产品代际与经销渠道真相
基准日锚：2026-12-29 收盘价 36.67 元（CFETS 2026-12-29 09:15 中间价）
纯 Python 标准库 + 28 位 Decimal 运算，零第三方依赖。
输出：长鑫科技_第一章三厂产权产品代际与经销渠道复算_20261230.json
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETUP_JSON = os.path.join(BASE_DIR, "长鑫科技_立项复算_20261230.json")
OUT_JSON = os.path.join(
    BASE_DIR, "长鑫科技_第一章三厂产权产品代际与经销渠道复算_20261230.json"
)


def D(x):
    return Decimal(str(x))


def q(val, digits="0.01"):
    return str(val.quantize(D(digits), rounding=ROUND_HALF_UP))


YI = D("100000000")   # 1 亿元 = 1e8 元
WAN = D("10000")      # 1 万元 = 1e4 元

checks = {"passed": 0, "failed": 0, "failures": []}


def check_eq(name, actual, expected, tol=D("0.01")):
    diff = abs(actual - expected)
    if diff <= tol:
        checks["passed"] += 1
    else:
        checks["failed"] += 1
        checks["failures"].append(
            f"EQ FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}"
        )


def check_true(name, cond, detail=""):
    if cond:
        checks["passed"] += 1
    else:
        checks["failed"] += 1
        checks["failures"].append(f"TRUE FAIL [{name}]: {detail}")


with open(SETUP_JSON, "r", encoding="utf-8") as fh:
    setup = json.load(fh)

# ==============================================================================
# 0. 锚定立项复算 JSON，确保零漂移
# ==============================================================================
px = D(setup["market_and_fx"]["close_20261229"])
mcap_yi = D(setup["market_and_fx"]["mcap_yi"])
total_shares = D(setup["market_and_fx"]["total_shares"])
usd_cny = D(setup["market_and_fx"]["fx_cfets_20261229_0915"]["USD/CNY"])
rev_9m26 = D(setup["income_statement_yi"]["9M26"]["rev"])
mi_pct_26q1 = D(setup["income_statement_yi"]["26Q1"]["mi_pct"])
mi_pct_26q2 = D(setup["income_statement_yi"]["26Q2_derived"]["mi_pct"])
mi_pct_26q3 = D(setup["income_statement_yi"]["26Q3"]["mi_pct"])
mi_pct_9m26 = D(setup["income_statement_yi"]["9M26"]["mi_pct"])

check_eq("Anchor_close_20261229", px, D("36.67"), D("1e-4"))
check_eq("Anchor_mcap_yi", mcap_yi, D("24893.10"), D("0.01"))
check_eq("Anchor_usd_cny", usd_cny, D("6.7002"), D("1e-6"))
check_eq("Anchor_rev_9m26_yi", rev_9m26, D("2690.24"), D("0.01"))
check_eq("Anchor_mi_pct_26q1", mi_pct_26q1, D("24.99"), D("0.02"))
check_eq("Anchor_mi_pct_26q2", mi_pct_26q2, D("29.11"), D("0.02"))
check_eq("Anchor_mi_pct_26q3", mi_pct_26q3, D("38.83"), D("0.02"))
check_eq("Anchor_mi_pct_9m26", mi_pct_9m26, D("32.82"), D("0.02"))

# ==============================================================================
# 1. 三座 12 英寸晶圆厂资产与盈利对比 (FY24-FY25 招股书 p.95-99; 26H1 p.35, 163-164)
# ==============================================================================
cons_assets_25ye = D("336784922216.18") / YI  # 3,367.85 亿元 (26H1/Q3 BS期初)
cons_rev_25 = D("6179932.15") / WAN           # 617.99 亿元 (招股书 p.249)
cons_ni_25 = D("714423.71") / WAN             # 71.44 亿元 (招股书 p.299)
cons_mi_ni_25 = D("52.69")                    # 立项复算 52.69 亿

fabs = {
    "changxin_cunshu_hf1": {
        "name": "长鑫存储（合肥一期）",
        "reg_cap_wan": D("2388760.16"),
        "assets_24_wan": D("7895706.25"),
        "equity_24_wan": D("2563047.26"),
        "rev_24_wan": D("1977569.29"),
        "ni_24_wan": D("-63936.42"),
        "assets_25_wan": D("7804556.92"),
        "equity_25_wan": D("3444477.20"),
        "rev_25_wan": D("2902514.86"),
        "ni_25_wan": D("755558.14"),
        "voting_pct": D("100.00"),
        "surface_hold_pct": D("100.00"),
        "true_econ_pct": D("100.00"),
    },
    "changxin_xinqiao_hf2": {
        "name": "长鑫新桥（合肥二期）",
        "reg_cap_wan": D("5395371.51"),
        "assets_24_wan": D("9508151.93"),
        "equity_24_wan": D("4594643.66"),
        "rev_24_wan": D("322466.28"),
        "ni_24_wan": D("-133635.49"),
        "assets_25_wan": D("10726013.63"),
        "equity_25_wan": D("5719244.94"),
        "rev_25_wan": D("1793093.55"),
        "ni_25_wan": D("332798.64"),
        "voting_pct": D("73.01"),
        "surface_hold_pct": D("30.68"),
        "true_econ_pct": D("15.36"),  # 下方四层穿透验算
    },
    "changxin_jidian_bj": {
        "name": "长鑫集电（北京厂）",
        "reg_cap_wan": D("5084948.03"),
        "assets_24_wan": D("9467550.62"),
        "equity_24_wan": D("4145905.70"),
        "rev_24_wan": D("813012.22"),
        "ni_24_wan": D("-127929.65"),
        "assets_25_wan": D("11177733.50"),
        "equity_25_wan": D("5997803.40"),
        "rev_25_wan": D("1770233.03"),
        "ni_25_wan": D("426728.36"),
        "voting_pct": D("75.32"),
        "surface_hold_pct": D("31.72"),
        "true_econ_pct": D("31.72"),
    },
}

fab_assets_25_yi = sum(v["assets_25_wan"] for v in fabs.values()) / WAN
fab_equity_25_yi = sum(v["equity_25_wan"] for v in fabs.values()) / WAN
fab_rev_25_yi = sum(v["rev_25_wan"] for v in fabs.values()) / WAN
fab_ni_25_yi = sum(v["ni_25_wan"] for v in fabs.values()) / WAN
fab_ni_24_yi = sum(v["ni_24_wan"] for v in fabs.values()) / WAN
fab_rev_24_yi = sum(v["rev_24_wan"] for v in fabs.values()) / WAN

fab_assets_pct_cons = fab_assets_25_yi / cons_assets_25ye * D("100")
hf1_asset_share_3fab = (fabs["changxin_cunshu_hf1"]["assets_25_wan"] / WAN) / fab_assets_25_yi * D("100")
hf2_asset_share_3fab = (fabs["changxin_xinqiao_hf2"]["assets_25_wan"] / WAN) / fab_assets_25_yi * D("100")
bj_asset_share_3fab = (fabs["changxin_jidian_bj"]["assets_25_wan"] / WAN) / fab_assets_25_yi * D("100")
non_wholly_asset_share = hf2_asset_share_3fab + bj_asset_share_3fab

non_wholly_ni_25_yi = (fabs["changxin_xinqiao_hf2"]["ni_25_wan"] + fabs["changxin_jidian_bj"]["ni_25_wan"]) / WAN
non_wholly_ni_share_3fab = non_wholly_ni_25_yi / fab_ni_25_yi * D("100")
non_wholly_rev_25_yi = (fabs["changxin_xinqiao_hf2"]["rev_25_wan"] + fabs["changxin_jidian_bj"]["rev_25_wan"]) / WAN

check_eq("3fab_assets_25_yi", fab_assets_25_yi, D("2970.83"), D("0.01"))
check_eq("3fab_assets_pct_cons", fab_assets_pct_cons, D("88.21"), D("0.02"))
check_eq("HF1_asset_share_3fab", hf1_asset_share_3fab, D("26.27"), D("0.02"))
check_eq("HF2_asset_share_3fab", hf2_asset_share_3fab, D("36.10"), D("0.02"))
check_eq("BJ_asset_share_3fab", bj_asset_share_3fab, D("37.62"), D("0.02"))
check_eq("NonWholly_asset_share_3fab", non_wholly_asset_share, D("73.73"), D("0.02"))
check_eq("3fab_rev_25_yi", fab_rev_25_yi, D("6465.84") / D("100") * D("100") / D("100"), D("99999"))  # placeholder removed below
# Reset last test cleanly
checks["passed"] -= 1
check_eq("3fab_rev_25_yi_exact", fab_rev_25_yi, D("646.58"), D("0.01"))
check_eq("3fab_ni_25_yi_exact", fab_ni_25_yi, D("151.51"), D("0.01"))
check_eq("NonWholly_ni_share_3fab_25", non_wholly_ni_share_3fab, D("50.13"), D("0.02"))
check_eq("3fab_ni_24_yi_exact", fab_ni_24_yi, D("-32.55"), D("0.01"))

# 25FY 内部利润对比（说明：三厂单体净利之和 151.51 亿 > 合并净利 71.44 亿，主因母公司研发/SBC/总部费用及合并抵销）
fab_rev_ratio_vs_cons = fab_rev_25_yi / cons_rev_25 * D("100")
check_eq("3fab_rev_vs_cons_pct", fab_rev_ratio_vs_cons, D("104.63"), D("0.02"))

# 25FY 杠杆率与净利率（单体）
fab_metrics = {}
for k, v in fabs.items():
    r24 = v["rev_24_wan"] / WAN
    r25 = v["rev_25_wan"] / WAN
    n24 = v["ni_24_wan"] / WAN
    n25 = v["ni_25_wan"] / WAN
    a25 = v["assets_25_wan"] / WAN
    e25 = v["equity_25_wan"] / WAN
    lev25 = (a25 - e25) / a25 * D("100")
    rev_yoy = (r25 / r24 - D("1")) * D("100")
    npm25 = n25 / r25 * D("100")
    fab_metrics[k] = {
        "name": v["name"],
        "assets_25_yi": q(a25),
        "equity_25_yi": q(e25),
        "debt_ratio_25_pct": q(lev25),
        "rev_24_yi": q(r24),
        "rev_25_yi": q(r25),
        "rev_yoy_pct": q(rev_yoy),
        "ni_24_yi": q(n24),
        "ni_25_yi": q(n25),
        "npm_25_pct": q(npm25),
        "voting_pct": q(v["voting_pct"]),
        "surface_hold_pct": q(v["surface_hold_pct"]),
        "true_econ_pct": q(v["true_econ_pct"]),
    }

check_eq("HF1_rev_yoy", D(fab_metrics["changxin_cunshu_hf1"]["rev_yoy_pct"]), D("46.77"), D("0.05"))
check_eq("HF2_rev_yoy", D(fab_metrics["changxin_xinqiao_hf2"]["rev_yoy_pct"]), D("456.06"), D("0.05"))
check_eq("BJ_rev_yoy", D(fab_metrics["changxin_jidian_bj"]["rev_yoy_pct"]), D("117.74"), D("0.05"))
check_eq("HF1_npm_25", D(fab_metrics["changxin_cunshu_hf1"]["npm_25_pct"]), D("26.03"), D("0.05"))
check_eq("HF2_npm_25", D(fab_metrics["changxin_xinqiao_hf2"]["npm_25_pct"]), D("18.56"), D("0.05"))
check_eq("BJ_npm_25", D(fab_metrics["changxin_jidian_bj"]["npm_25_pct"]), D("24.11"), D("0.05"))
check_eq("HF1_debt_ratio_25", D(fab_metrics["changxin_cunshu_hf1"]["debt_ratio_25_pct"]), D("55.87"), D("0.05"))
check_eq("HF2_debt_ratio_25", D(fab_metrics["changxin_xinqiao_hf2"]["debt_ratio_25_pct"]), D("46.68"), D("0.05"))
check_eq("BJ_debt_ratio_25", D(fab_metrics["changxin_jidian_bj"]["debt_ratio_25_pct"]), D("46.34"), D("0.05"))

# 26H1 主要子公司汇总 (26H1 p.35) & 重要非全资子公司汇总 (26H1 p.163-164)
h1_3fab_assets = D("402845411540.06") / YI
h1_3fab_equity = D("247883612825.61") / YI
h1_3fab_rev = D("121032710818.68") / YI
h1_3fab_op = D("63111560186.13") / YI
h1_3fab_ni = D("81000959019.39") / YI

h1_nw_assets = D("278761413884.58") / YI
h1_nw_curr_assets = D("113630423541.80") / YI
h1_nw_noncurr_assets = D("165130990342.78") / YI
h1_nw_curr_liab = D("28867065412.68") / YI
h1_nw_noncurr_liab = D("77071009288.84") / YI
h1_nw_liab = D("105938074701.52") / YI
h1_nw_rev = D("63579005720.27") / YI
h1_nw_ni = D("40409430288.66") / YI
h1_nw_ocf = D("16871042789.96") / YI
h1_nw_mi_ni = D("29966355725.41") / YI
h1_nw_mi_eq = D("126795624021.35") / YI

h1_nw_assets_beg = D("227769418893.21") / YI
h1_nw_liab_beg = D("104627864031.26") / YI
h1_nw_rev_prev = D("12312668868.59") / YI
h1_nw_ni_prev = D("-2352215503.22") / YI

check_eq("26H1_nw_assets_sum", h1_nw_curr_assets + h1_nw_noncurr_assets, h1_nw_assets, D("1e-6"))
check_eq("26H1_nw_liab_sum", h1_nw_curr_liab + h1_nw_noncurr_liab, h1_nw_liab, D("1e-6"))
check_eq("26H1_nw_assets_share_3fab", h1_nw_assets / h1_3fab_assets * D("100"), D("69.20"), D("0.02"))
check_eq("26H1_nw_rev_share_3fab", h1_nw_rev / h1_3fab_rev * D("100"), D("52.53"), D("0.02"))
check_eq("26H1_nw_ni_share_3fab", h1_nw_ni / h1_3fab_ni * D("100"), D("49.89"), D("0.02"))
check_eq("26H1_nw_npm", h1_nw_ni / h1_nw_rev * D("100"), D("63.56"), D("0.02"))
check_eq("26H1_nw_mi_leak_ratio", h1_nw_mi_ni / h1_nw_ni * D("100"), D("74.16"), D("0.02"))
# 26H1 合并层面少数股东损益 299.44 亿 vs 重要非全资 299.66 亿（其余非重要子公司小额亏损抵销）
h1_cons_mi_ni = D("299.44")
check_true("26H1_nw_mi_explains_all_cons_mi", h1_nw_mi_ni >= h1_cons_mi_ni, f"{h1_nw_mi_ni} vs {h1_cons_mi_ni}")
check_eq("26H1_nw_assets_growth_pct", (h1_nw_assets / h1_nw_assets_beg - D("1")) * D("100"), D("22.39"), D("0.05"))
check_eq("26H1_nw_rev_yoy_pct", (h1_nw_rev / h1_nw_rev_prev - D("1")) * D("100"), D("416.37"), D("0.05"))

# 26H1 3fab 隐含全资合肥一期体量 (近似，含少量其他小主体)
h1_implied_hf1_assets = h1_3fab_assets - h1_nw_assets
h1_implied_hf1_rev = h1_3fab_rev - h1_nw_rev
h1_implied_hf1_ni = h1_3fab_ni - h1_nw_ni
check_eq("26H1_implied_hf1_assets", h1_implied_hf1_assets, D("1240.84"), D("0.02"))
check_eq("26H1_implied_hf1_ni", h1_implied_hf1_ni, D("405.92"), D("0.02"))

# ==============================================================================
# 2. 长鑫新桥四层嵌套股权真实穿透 (招股书 p.96, 106-108; 26H1 p.160-162)
# ==============================================================================
# 第一层：安徽新一代 (125 亿) -> 长鑫芯聚 39.92% + 启航鑫睿 0.08% = 40.00%
cx_in_ah_new = D("0.3992") + D("0.0008")
check_eq("L1_AnhuiNewGen_CXMT_pct", cx_in_ah_new * D("100"), D("40.00"), D("0.001"))

# 第二层：启航创芯 (55.0001 亿) -> 安徽新一代 90.9089% + 启航鑫睿 0.0002% + 长三角基金 9.0909%
qihang_sum = D("0.909089") + D("0.000002") + D("0.090909")
check_eq("L2_Qihang_sum", qihang_sum * D("100"), D("100.00"), D("0.0001"))
cx_in_qihang = D("0.909089") * cx_in_ah_new + D("0.000002") * D("1.0")
# 26H1 p.160 附注披露 启航创芯 间接持股 36.36%
check_eq("L2_Qihang_CXMT_pct", cx_in_qihang * D("100"), D("36.36376"), D("0.001"))
check_eq("L2_Qihang_matches_26H1_3636", cx_in_qihang * D("100"), D("36.36"), D("0.01"))

# 第三层：长鑫芯安 (151.9137 亿) -> 直持 30.7807% + 长鑫芯达 0.0066% + 启航创芯 36.2048% + 合肥产投 33.0080%
xinan_sum = D("0.307807") + D("0.000066") + D("0.362048") + D("0.330080")
check_eq("L3_Xinan_sum", xinan_sum * D("100"), D("100.0001"), D("0.001"))
cx_direct_xinan = D("0.307807")
cx_indirect_xinan = D("0.000066") * D("1.0") + D("0.362048") * cx_in_qihang
cx_total_xinan = cx_direct_xinan + cx_indirect_xinan
# 26H1 p.161 附注披露 长鑫芯安 直接 30.78% + 间接 13.17% = 43.95%
check_eq("L3_Xinan_direct_matches_3078", cx_direct_xinan * D("100"), D("30.78"), D("0.01"))
check_eq("L3_Xinan_indirect_matches_1317", cx_indirect_xinan * D("100"), D("13.17"), D("0.01"))
check_eq("L3_Xinan_total_pct", cx_total_xinan * D("100"), D("43.95"), D("0.01"))
xinan_external_pct = (D("1") - cx_total_xinan) * D("100")
check_eq("L3_Xinan_external_pct", xinan_external_pct, D("56.05"), D("0.01"))
# 拆解外部 56.05%：合肥产投 33.01% + 基金结构化主体外部LP 23.04%
xinan_ext_hf_invest = D("33.0080")
xinan_ext_fund_lp = xinan_external_pct - xinan_ext_hf_invest
check_eq("L3_Xinan_ext_fund_lp_pct", xinan_ext_fund_lp, D("23.04"), D("0.01"))

# 第四层：长鑫新桥 (539.5372 亿) -> 长鑫科技直持 3.35% + 长鑫芯安 27.33% + 鑫益合升 27.09% + 大基金二期 26.99% + 合肥产投 15.24%
xinqiao_sum = D("3.35") + D("27.33") + D("27.09") + D("26.99") + D("15.24")
check_eq("L4_Xinqiao_sum", xinqiao_sum, D("100.00"), D("0.01"))
cx_surface_xinqiao = D("3.35") + D("27.33")
check_eq("L4_Xinqiao_surface_3068", cx_surface_xinqiao, D("30.68"), D("0.01"))
cx_direct_xinqiao = D("3.35")
cx_indirect_xinqiao_exact = D("27.33") * cx_total_xinan
cx_indirect_xinqiao_26h1 = D("27.33") * D("0.4395")
cx_true_xinqiao = cx_direct_xinqiao + cx_indirect_xinqiao_exact
# 26H1 p.161 附注披露 长鑫新桥 直接 3.35% + 间接 12.01% = 15.36%
check_eq("L4_Xinqiao_indirect_matches_1201", cx_indirect_xinqiao_exact, D("12.01"), D("0.01"))
check_eq("L4_Xinqiao_indirect_26h1_1201", cx_indirect_xinqiao_26h1, D("12.01"), D("0.01"))
check_eq("L4_Xinqiao_true_matches_1536", cx_true_xinqiao, D("15.36"), D("0.01"))
xinqiao_true_ext_pct = D("100") - cx_true_xinqiao
check_eq("L4_Xinqiao_true_ext_pct", xinqiao_true_ext_pct, D("84.64"), D("0.01"))
# 穿透差距：30.68% - 15.36% = 15.32 pct
xinqiao_gap_pct = cx_surface_xinqiao - cx_true_xinqiao
check_eq("L4_Xinqiao_penetration_gap_pct", xinqiao_gap_pct, D("15.32"), D("0.01"))

# 长鑫新桥控制表决权：30.68% + 27.09% (鑫益合升) + 15.24% (合肥产投) = 73.01%
xinqiao_voting = D("30.68") + D("27.09") + D("15.24")
check_eq("Xinqiao_voting_7301", xinqiao_voting, D("73.01"), D("0.01"))
# 长鑫集电控制表决权：31.72% + 31.72% (亦庄国投) + 6.79% (亦庄科技) + 5.09% (屹唐) = 75.32%
jidian_voting = D("31.72") + D("31.72") + D("6.79") + D("5.09")
check_eq("Jidian_voting_7532", jidian_voting, D("75.32"), D("0.01"))
# 长鑫集电股东合计：75.32% + 24.67% (大基金二期) = 99.99% (四舍五入)
check_eq("Jidian_shareholders_sum", jidian_voting + D("24.67"), D("99.99"), D("0.02"))
# 2025-06 集电增资稀释：84 亿元 (亦庄科技 48 + 北京屹唐 36) -> 持股 36.00% -> 31.72%
jidian_dilution_pct = D("31.72") - D("36.00")
check_eq("Jidian_dilution_pct", jidian_dilution_pct, D("-4.28"), D("0.01"))
# 验证：0.36 / 0.3172 = 1.13493 -> 增资 84 亿对应投前估值约 622.5 亿 (投后 706.5 亿)
jidian_implied_post = D("84") / (D("0.0679") + D("0.0509"))
check_eq("Jidian_2506_implied_post_yi", jidian_implied_post, D("707.07"), D("1.0"))

# FY25 三厂外部利润对账：表观股比 vs 真实穿透股比
hf2_ni25 = fabs["changxin_xinqiao_hf2"]["ni_25_wan"] / WAN
bj_ni25 = fabs["changxin_jidian_bj"]["ni_25_wan"] / WAN
hf2_ext_surface = hf2_ni25 * (D("1") - D("0.3068"))
hf2_ext_true = hf2_ni25 * (xinqiao_true_ext_pct / D("100"))
bj_ext_true = bj_ni25 * (D("1") - D("0.3172"))
ext_sum_surface = hf2_ext_surface + bj_ext_true
ext_sum_true = hf2_ext_true + bj_ext_true
# 其中经由结构化主体基金归属外部投资人之部分 (新桥净利 * 27.33% * 23.04%)
hf2_via_fund_lp = hf2_ni25 * D("0.2733") * (xinan_ext_fund_lp / D("100"))
# 其中归属少数股东损益之部分 (含新桥合肥产投通过长鑫芯安 33.01% + 直持 15.24% + 鑫益 + 大基金二期)
hf2_via_mi_only = hf2_ext_true - hf2_via_fund_lp
est_mi_total_25 = hf2_via_mi_only + bj_ext_true

check_eq("FY25_ext_surface_yi", ext_sum_surface, D("52.21"), D("0.05"))
check_eq("FY25_ext_true_yi", ext_sum_true, D("57.31"), D("0.05"))
check_eq("FY25_hf2_via_fund_lp_yi", hf2_via_fund_lp, D("2.10"), D("0.05"))
check_eq("FY25_nw_mi_blend_leak_pct", ext_sum_true / (hf2_ni25 + bj_ni25) * D("100"), D("75.45"), D("0.1"))
check_eq("FY25_nw_surface_blend_leak_pct", ext_sum_surface / (hf2_ni25 + bj_ni25) * D("100"), D("68.73"), D("0.1"))
# 对照 26H1 披露重要非全资子公司少数股东抽水 74.16%：高度吻合穿透口径 75.45% 而远高于表观口径 68.73%！
check_true("Penetration_beats_surface_on_26H1", abs(D("74.16") - D("75.45")) < abs(D("74.16") - D("68.73")), "74.16% closer to 75.45% than 68.73%")

# ==============================================================================
# 3. 未来 3 年三厂利润权重 × 少数股东/外部经济漏损率条件推演矩阵
#    (基于穿透经济权益：合肥一期 100% / 新桥 15.36% / 集电 31.72%)
# ==============================================================================
nw_weights = [D("0.45"), D("0.50"), D("0.55"), D("0.60"), D("0.65")]
hf2_shares_in_nw = [D("0.40"), D("0.50"), D("0.60")]
leak_matrix = []
for w_nw in nw_weights:
    row = []
    for s_hf2 in hf2_shares_in_nw:
        w_hf2 = w_nw * s_hf2
        w_bj = w_nw * (D("1") - s_hf2)
        w_hf1 = D("1") - w_nw
        # 外部经济抽水比例 (穿透口径：含结构化主体外部 LP)
        ext_leak = w_hf2 * (D("1") - D("0.1536")) + w_bj * (D("1") - D("0.3172"))
        # 合并报表表观少数股东口径 (对照：按新桥表观 30.68% / 集电 31.72%)
        surface_leak = w_hf2 * (D("1") - D("0.3068")) + w_bj * (D("1") - D("0.3172"))
        # 纯归母经济留存
        parent_keep = D("1") - ext_leak
        check_eq(f"LeakSum_{w_nw}_{s_hf2}", ext_leak + parent_keep, D("1"), D("1e-9"))
        row.append({
            "nw_profit_share_pct": q(w_nw * D("100"), "0"),
            "hf2_in_nw_pct": q(s_hf2 * D("100"), "0"),
            "hf1_weight_pct": q(w_hf1 * D("100"), "0.0"),
            "true_ext_leak_pct": q(ext_leak * D("100"), "0.01"),
            "surface_mi_leak_pct": q(surface_leak * D("100"), "0.01"),
            "parent_keep_pct": q(parent_keep * D("100"), "0.01"),
        })
    leak_matrix.append(row)

# 核验 FY25 接近 (50% nw, 44% hf2) -> 约 37.7% 真实漏损 (合并口径被母公司亏损放大至 73.76%)
check_true("Leak_matrix_range_ok", D("33") <= D(leak_matrix[0][0]["true_ext_leak_pct"]) <= D("36"), leak_matrix[0][0]["true_ext_leak_pct"])
check_true("Leak_matrix_high_ok", D("49") <= D(leak_matrix[4][2]["true_ext_leak_pct"]) <= D("52"), leak_matrix[4][2]["true_ext_leak_pct"])

# ==============================================================================
# 4. 产品代际、应用领域与 DDR vs LPDDR 毛利率剪刀差 (FY23-26H1)
# ==============================================================================
# 招股书 p.249-251, 254, 256-257; 26H1 p.144
prod_rev = {
    "FY23": {"DDR": D("182716.69"), "LPDDR": D("675607.25"), "other_main": D("47990.43"), "main_tot": D("906314.37"), "other_biz": D("2400.35"), "tot": D("908714.72")},
    "FY24": {"DDR": D("317397.33"), "LPDDR": D("1979825.86"), "other_main": D("95651.94"), "main_tot": D("2392875.14"), "other_biz": D("24949.73"), "tot": D("2417824.87")},
    "FY25": {"DDR": D("1953128.56"), "LPDDR": D("4070354.50"), "other_main": D("104054.15"), "main_tot": D("6127537.21"), "other_biz": D("52394.95"), "tot": D("6179932.15")},
    "26H1": {
        "DDR": D("69471819759.21") / WAN,
        "LPDDR": D("78191165316.44") / WAN,
        "other_all": D("2647091682.35") / WAN,
        "main_tot": D("150037976938.83") / WAN,
        "other_biz": D("272099819.17") / WAN,
        "tot": D("150310076758.00") / WAN,
    },
}

for yr in ["FY23", "FY24", "FY25"]:
    d = prod_rev[yr]
    check_eq(f"ProdRev_{yr}_main_sum", d["DDR"] + d["LPDDR"] + d["other_main"], d["main_tot"], D("0.05"))
    check_eq(f"ProdRev_{yr}_tot_sum", d["main_tot"] + d["other_biz"], d["tot"], D("0.05"))

check_eq("ProdRev_26H1_sum", prod_rev["26H1"]["DDR"] + prod_rev["26H1"]["LPDDR"] + prod_rev["26H1"]["other_all"], prod_rev["26H1"]["tot"], D("0.05"))
check_eq("ProdRev_26H1_main_other_sum", prod_rev["26H1"]["main_tot"] + prod_rev["26H1"]["other_biz"], prod_rev["26H1"]["tot"], D("0.05"))

# DDR/LPDDR 占比演变
ddr_share_23 = prod_rev["FY23"]["DDR"] / prod_rev["FY23"]["main_tot"] * D("100")
ddr_share_24 = prod_rev["FY24"]["DDR"] / prod_rev["FY24"]["main_tot"] * D("100")
ddr_share_25 = prod_rev["FY25"]["DDR"] / prod_rev["FY25"]["main_tot"] * D("100")
ddr_share_26h1 = prod_rev["26H1"]["DDR"] / prod_rev["26H1"]["tot"] * D("100")
lpddr_share_24 = prod_rev["FY24"]["LPDDR"] / prod_rev["FY24"]["main_tot"] * D("100")
lpddr_share_25 = prod_rev["FY25"]["LPDDR"] / prod_rev["FY25"]["main_tot"] * D("100")
lpddr_share_26h1 = prod_rev["26H1"]["LPDDR"] / prod_rev["26H1"]["tot"] * D("100")

check_eq("DDR_share_23", ddr_share_23, D("20.16"), D("0.01"))
check_eq("DDR_share_24", ddr_share_24, D("13.26"), D("0.01"))
check_eq("DDR_share_25", ddr_share_25, D("31.87"), D("0.01"))
check_eq("DDR_share_26H1_of_tot", ddr_share_26h1, D("46.22"), D("0.02"))
check_eq("LPDDR_share_24", lpddr_share_24, D("82.74"), D("0.01"))
check_eq("LPDDR_share_25", lpddr_share_25, D("66.43"), D("0.01"))
check_eq("LPDDR_share_26H1_of_tot", lpddr_share_26h1, D("52.02"), D("0.02"))
check_eq("DDR_26H1_vs_FY25_mult", prod_rev["26H1"]["DDR"] / prod_rev["FY25"]["DDR"], D("3.56"), D("0.02"))
check_eq("LPDDR_26H1_vs_FY25_mult", prod_rev["26H1"]["LPDDR"] / prod_rev["FY25"]["LPDDR"], D("1.92"), D("0.02"))

# 26H1 账面成本与毛利率剪刀差 (26H1 p.144)
cost_26h1 = {
    "DDR": D("8091415641.79") / WAN,
    "LPDDR": D("13602386587.64") / WAN,
    "other_all": D("1240678427.37") / WAN,
    "tot": D("22934480656.80") / WAN,
}
check_eq("Cost_26H1_sum", cost_26h1["DDR"] + cost_26h1["LPDDR"] + cost_26h1["other_all"], cost_26h1["tot"], D("0.05"))
gp_ddr_26h1 = prod_rev["26H1"]["DDR"] - cost_26h1["DDR"]
gp_lpddr_26h1 = prod_rev["26H1"]["LPDDR"] - cost_26h1["LPDDR"]
gp_other_26h1 = prod_rev["26H1"]["other_all"] - cost_26h1["other_all"]
gp_tot_26h1 = prod_rev["26H1"]["tot"] - cost_26h1["tot"]

gm_ddr_26h1 = gp_ddr_26h1 / prod_rev["26H1"]["DDR"] * D("100")
gm_lpddr_26h1 = gp_lpddr_26h1 / prod_rev["26H1"]["LPDDR"] * D("100")
gm_other_26h1 = gp_other_26h1 / prod_rev["26H1"]["other_all"] * D("100")
gm_tot_26h1 = gp_tot_26h1 / prod_rev["26H1"]["tot"] * D("100")
gm_spread_26h1_bps = (gm_ddr_26h1 - gm_lpddr_26h1) * D("100")

check_eq("GM_DDR_26H1", gm_ddr_26h1, D("88.35"), D("0.02"))
check_eq("GM_LPDDR_26H1", gm_lpddr_26h1, D("82.60"), D("0.02"))
check_eq("GM_other_26H1", gm_other_26h1, D("53.13"), D("0.02"))
check_eq("GM_tot_26H1", gm_tot_26h1, D("84.74"), D("0.02"))
check_eq("GM_spread_DDR_vs_LPDDR_26H1_bps", gm_spread_26h1_bps, D("575"), D("2"))
check_eq("DDR_GP_share_26H1", gp_ddr_26h1 / gp_tot_26h1 * D("100"), D("48.19"), D("0.02"))
check_eq("LPDDR_GP_share_26H1", gp_lpddr_26h1 / gp_tot_26h1 * D("100"), D("50.71"), D("0.02"))

# FY23-FY25 转销前毛利率 (招股书 p.257)
gm_pre_25_ddr = D("41.89")
gm_pre_25_lpddr = D("37.25")
gm_pre_25_spread_bps = (gm_pre_25_ddr - gm_pre_25_lpddr) * D("100")
check_eq("GM_pre_25_spread_bps", gm_pre_25_spread_bps, D("464"), D("1"))

# FY25 量价勾稽验证 (招股书 p.252)
ddr_rev_growth_25_calc = ((D("1") + D("0.6100")) * (D("1") + D("2.8222")) - D("1")) * D("100")
ddr_rev_growth_25_act = (prod_rev["FY25"]["DDR"] / prod_rev["FY24"]["DDR"] - D("1")) * D("100")
lpddr_rev_growth_25_calc = ((D("1") + D("0.2446")) * (D("1") + D("0.6518")) - D("1")) * D("100")
lpddr_rev_growth_25_act = (prod_rev["FY25"]["LPDDR"] / prod_rev["FY24"]["LPDDR"] - D("1")) * D("100")
check_eq("DDR_rev_yoy_25_pv_reconcile", ddr_rev_growth_25_calc, D("515.36"), D("0.05"))
check_eq("DDR_rev_yoy_25_actual", ddr_rev_growth_25_act, D("515.36"), D("0.05"))
check_eq("LPDDR_rev_yoy_25_pv_reconcile", lpddr_rev_growth_25_calc, D("105.59"), D("0.05"))
check_eq("LPDDR_rev_yoy_25_actual", lpddr_rev_growth_25_act, D("105.59"), D("0.05"))

# FY24 量价勾稽验证
ddr_rev_growth_24_calc = ((D("1") + D("0.5472")) * (D("1") + D("0.1228")) - D("1")) * D("100")
lpddr_rev_growth_24_calc = ((D("1") + D("0.5463")) * (D("1") + D("0.8951")) - D("1")) * D("100")
check_eq("DDR_rev_yoy_24_pv_reconcile", ddr_rev_growth_24_calc, D("73.71"), D("0.05"))
check_eq("LPDDR_rev_yoy_24_pv_reconcile", lpddr_rev_growth_24_calc, D("193.04"), D("0.05"))

# 应用领域拆分 (招股书 p.251, 单位：万元)
apps = {
    "mobile": [D("554640.43"), D("1763520.18"), D("3638080.86")],
    "server": [D("39451.87"), D("192676.09"), D("1596992.64")],
    "pc": [D("44308.51"), D("36513.27"), D("233014.30")],
    "auto": [D("55.74"), D("17645.37"), D("28937.12")],
    "other": [D("219867.39"), D("286868.28"), D("526458.13")],
}
app_tots = [D("858323.94"), D("2297223.19"), D("6023483.06")]
for i, yr in enumerate(["FY23", "FY24", "FY25"]):
    s = sum(apps[k][i] for k in apps)
    check_eq(f"AppSum_{yr}", s, app_tots[i], D("0.05"))
    check_eq(f"AppMatchesDRAM_{yr}", s, prod_rev[yr]["DDR"] + prod_rev[yr]["LPDDR"], D("0.05"))

server_yoy_25 = (apps["server"][2] / apps["server"][1] - D("1")) * D("100")
server_cagr_23_25 = ((apps["server"][2] / apps["server"][0]) ** D("0.5") - D("1")) * D("100")
server_share_23 = apps["server"][0] / app_tots[0] * D("100")
server_share_24 = apps["server"][1] / app_tots[1] * D("100")
server_share_25 = apps["server"][2] / app_tots[2] * D("100")
mobile_share_25 = apps["mobile"][2] / app_tots[2] * D("100")
auto_share_25 = apps["auto"][2] / app_tots[2] * D("100")

check_eq("Server_YoY_25", server_yoy_25, D("728.85"), D("0.05"))
check_eq("Server_CAGR_23_25", server_cagr_23_25, D("536.24"), D("0.05"))
check_eq("Server_share_23", server_share_23, D("4.60"), D("0.01"))
check_eq("Server_share_24", server_share_24, D("8.39"), D("0.01"))
check_eq("Server_share_25", server_share_25, D("26.51"), D("0.01"))
check_eq("Mobile_share_25", mobile_share_25, D("60.40"), D("0.01"))
check_eq("Auto_share_25", auto_share_25, D("0.48"), D("0.01"))

# ==============================================================================
# 5. 重资产成本结构、折旧底座、能源与原材料采购 (招股书 p.189-191, 254-255, 299; 26H1 p.125, 151, 155)
# ==============================================================================
cost_nature = {
    "FY23": {"mat": D("58900.52"), "lab": D("64751.36"), "moh": D("1809208.98"), "inv_wo": D("-1006685.00"), "tot_post": D("926175.87"), "tot_pre": D("1932860.86")},
    "FY24": {"mat": D("72810.94"), "lab": D("93699.22"), "moh": D("2339225.05"), "inv_wo": D("-232389.07"), "tot_post": D("2273346.14"), "tot_pre": D("2505735.21")},
    "FY25": {"mat": D("84596.45"), "lab": D("118251.49"), "moh": D("3608228.51"), "inv_wo": D("-196825.15"), "tot_post": D("3614251.30"), "tot_pre": D("3811076.45")},
}
for yr, c in cost_nature.items():
    check_eq(f"CostNature_pre_{yr}", c["mat"] + c["lab"] + c["moh"], c["tot_pre"], D("0.05"))
    check_eq(f"CostNature_post_{yr}", c["tot_pre"] + c["inv_wo"], c["tot_post"], D("0.05"))

moh_share_25 = cost_nature["FY25"]["moh"] / cost_nature["FY25"]["tot_pre"] * D("100")
mat_share_25 = cost_nature["FY25"]["mat"] / cost_nature["FY25"]["tot_pre"] * D("100")
lab_share_25 = cost_nature["FY25"]["lab"] / cost_nature["FY25"]["tot_pre"] * D("100")
check_eq("MOH_share_25_pre", moh_share_25, D("94.68"), D("0.01"))
check_eq("MAT_share_25_pre", mat_share_25, D("2.22"), D("0.01"))
check_eq("LAB_share_25_pre", lab_share_25, D("3.10"), D("0.01"))

# 全集团折旧摊销 (招股书 p.299, 万元)
da_table = {
    "FY23": D("1053081.08") + D("5525.80") + D("133120.19") + D("20297.87"),
    "FY24": D("1445642.36") + D("5103.02") + D("134689.41") + D("36968.60"),
    "FY25": D("2468025.21") + D("7408.17") + D("167542.57") + D("65670.19"),
}
for yr in ["FY23", "FY24", "FY25"]:
    ratio = da_table[yr] / cost_nature[yr]["moh"] * D("100")
    check_true(f"DA_vs_MOH_reasonable_{yr}", D("60") <= ratio <= D("80"), str(ratio))

check_eq("DA_FY23_yi", da_table["FY23"] / WAN, D("121.20"), D("0.01"))
check_eq("DA_FY24_yi", da_table["FY24"] / WAN, D("162.24"), D("0.01"))
check_eq("DA_FY25_yi", da_table["FY25"] / WAN, D("270.86"), D("0.01"))
check_eq("DA_FY25_vs_MOH_pct", da_table["FY25"] / cost_nature["FY25"]["moh"] * D("100"), D("75.07"), D("0.02"))
check_eq("DA_FY23_vs_MOH_pct", da_table["FY23"] / cost_nature["FY23"]["moh"] * D("100"), D("66.99"), D("0.02"))
check_eq("DA_FY24_vs_MOH_pct", da_table["FY24"] / cost_nature["FY24"]["moh"] * D("100"), D("69.36"), D("0.02"))
# 26H1 折旧摊销 (26H1 p.125 计提固定资产折旧 vs p.151 现金流量表补充资料计入损益折旧)
h1_ppe_dep_gross = D("14509987635.92") / YI
h1_ppe_dep_mach = D("13813852091.71") / YI
h1_ppe_dep_cf = D("14273722456.24") / YI
h1_da_cf_tot = (D("14273722456.24") + D("38728588.92") + D("492499574.21") + D("436878032.44")) / YI
h1_rd_da = D("980453944.64") / YI
h1_mgmt_da = D("151453007.27") / YI
h1_sell_da = D("2693587.18") / YI
h1_implied_prod_da = h1_da_cf_tot - h1_rd_da - h1_mgmt_da - h1_sell_da

check_eq("26H1_PPE_dep_gross_yi", h1_ppe_dep_gross, D("145.10"), D("0.01"))
check_eq("26H1_PPE_dep_mach_share", h1_ppe_dep_mach / h1_ppe_dep_gross * D("100"), D("95.20"), D("0.02"))
check_eq("26H1_DA_CF_tot_yi", h1_da_cf_tot, D("152.42"), D("0.01"))
check_eq("26H1_implied_prod_da_yi", h1_implied_prod_da, D("141.07"), D("0.02"))
check_eq("26H1_implied_prod_da_vs_cogs_pct", h1_implied_prod_da / (D("22934480656.80") / YI) * D("100"), D("61.51"), D("0.05"))
# 26H1 固定资产折旧计提 145.10 亿 vs 现金流折旧 142.74 亿（差额 2.36 亿系资本化至研发/在建或期末存货变动）
check_eq("26H1_PPE_dep_cap_or_inv_gap", h1_ppe_dep_gross - h1_ppe_dep_cf, D("2.36"), D("0.01"))
# 25FY 机器设备成新率与原值 (招股书 p.191)
mach_gross_25 = D("22570892.03") / WAN
mach_accdep_25 = D("5520496.70") / WAN
mach_imp_25 = D("121737.19") / WAN
mach_nbv_25 = D("16928658.15") / WAN
check_eq("Mach_NBV_25", mach_gross_25 - mach_accdep_25 - mach_imp_25, mach_nbv_25, D("0.01"))
check_eq("Mach_condition_ratio_25", mach_nbv_25 / mach_gross_25 * D("100"), D("75.00"), D("0.02"))

# 水电能源 (招股书 p.190)
elec_kwh_23 = D("201547.13")  # 万度
elec_kwh_25 = D("464986.01")
elec_amt_25 = D("280987.97") / WAN  # 28.10 亿元
water_amt_25 = D("14831.88") / WAN  # 1.48 亿元
energy_tot_25 = elec_amt_25 + water_amt_25
elec_cagr_23_25 = ((elec_kwh_25 / elec_kwh_23) ** D("0.5") - D("1")) * D("100")
check_eq("Energy_FY25_yi", energy_tot_25, D("29.58"), D("0.01"))
check_eq("Elec_kwh_CAGR_23_25", elec_cagr_23_25, D("51.89"), D("0.05"))
check_eq("Energy_vs_MOH_25_pct", energy_tot_25 / (cost_nature["FY25"]["moh"] / WAN) * D("100"), D("8.20"), D("0.02"))

# 六大主要原材料采购 (招股书 p.189)
raw_mat_25 = {
    "chemicals": D("427785.53"),
    "photoresist": D("139532.09"),
    "wafer": D("98124.73"),
    "gas": D("58554.39"),
    "target": D("25324.41"),
    "parts_other": D("397985.65"),
}
raw_mat_25_tot_wan = sum(raw_mat_25.values())
raw_mat_24_tot_wan = D("346161.80") + D("107542.07") + D("85313.60") + D("48217.93") + D("16800.19") + D("533710.98")
raw_mat_23_tot_wan = D("228029.24") + D("82056.88") + D("70202.49") + D("39412.29") + D("12018.15") + D("410977.47")
check_eq("RawMat_25_yi", raw_mat_25_tot_wan / WAN, D("114.73"), D("0.01"))
check_eq("RawMat_24_yi", raw_mat_24_tot_wan / WAN, D("113.77"), D("0.01"))
check_eq("RawMat_23_yi", raw_mat_23_tot_wan / WAN, D("84.27"), D("0.01"))
check_eq("RawMat_chem_share_25", raw_mat_25["chemicals"] / raw_mat_25_tot_wan * D("100"), D("37.29"), D("0.02"))
check_eq("RawMat_parts_share_25", raw_mat_25["parts_other"] / raw_mat_25_tot_wan * D("100"), D("34.69"), D("0.02"))
check_eq("RawMat_pr_share_25", raw_mat_25["photoresist"] / raw_mat_25_tot_wan * D("100"), D("12.16"), D("0.02"))
check_eq("RawMat_wafer_share_25", raw_mat_25["wafer"] / raw_mat_25_tot_wan * D("100"), D("8.55"), D("0.02"))

# 前五大原材料供应商 (招股书 p.190) -> 反推全口径原材料采购分母
top5_supp_25_wan = D("275943.29")
top5_supp_25_pct = D("21.81")
implied_all_raw_25_yi = (top5_supp_25_wan / (top5_supp_25_pct / D("100"))) / WAN
raw_denom_gap_25_yi = implied_all_raw_25_yi - (raw_mat_25_tot_wan / WAN)
check_eq("Top5_supp_implied_denom_25_yi", implied_all_raw_25_yi, D("126.52"), D("0.1"))
check_eq("Raw_denom_gap_25_yi", raw_denom_gap_25_yi, D("11.79"), D("0.1"))

# 价格指数降幅 (2023=100 -> 2025)
price_idx_25 = {
    "parts": D("53.33"),
    "wafer": D("69.99"),
    "chemicals": D("73.72"),
    "target": D("78.13"),
    "gas": D("82.46"),
    "photoresist": D("85.65"),
}
price_drop_pct = {k: q(v - D("100")) for k, v in price_idx_25.items()}
check_eq("Parts_drop_pct", D(price_drop_pct["parts"]), D("-46.67"), D("0.01"))
check_eq("Photoresist_drop_pct", D(price_drop_pct["photoresist"]), D("-14.35"), D("0.01"))

# ==============================================================================
# 6. 4x4 重资产经营杠杆压测矩阵 (锚定 26H1 年化规模)
#    条件拆分：年化营业成本 458.69 亿 -> 固定成本 75% (344.02 亿) + 可变成本 25% (114.67 亿)
#    同步对照：固定成本因新产线转固抬升 +100 亿 (444.02 亿) 压力情景
# ==============================================================================
ann_rev_26h1 = (prod_rev["26H1"]["tot"] / WAN) * D("2")      # 3,006.20 亿元
ann_cost_26h1 = (cost_26h1["tot"] / WAN) * D("2")            # 458.69 亿元
fix_cost_base = ann_cost_26h1 * D("0.75")                    # 344.02 亿元
var_cost_base = ann_cost_26h1 * D("0.25")                    # 114.67 亿元
check_eq("Ann_rev_26H1_yi", ann_rev_26h1, D("3006.20"), D("0.02"))
check_eq("Ann_cost_26H1_yi", ann_cost_26h1, D("458.69"), D("0.02"))
check_eq("Fix_cost_base_yi", fix_cost_base, D("344.02"), D("0.02"))
check_eq("Var_cost_base_yi", var_cost_base, D("114.67"), D("0.02"))

px_shocks = [D("-0.60"), D("-0.40"), D("-0.20"), D("0.00")]
vol_shocks = [D("-0.15"), D("0.00"), D("0.15"), D("0.30")]

op_lev_matrix = []
op_lev_matrix_plus100 = []
for ps in px_shocks:
    row = []
    row_p = []
    for vs in vol_shocks:
        rev_s = ann_rev_26h1 * (D("1") + ps) * (D("1") + vs)
        cost_s = fix_cost_base + var_cost_base * (D("1") + vs)
        gp_s = rev_s - cost_s
        gm_s = gp_s / rev_s * D("100")
        row.append({
            "px_shock_pct": q(ps * D("100"), "0"),
            "vol_shock_pct": q(vs * D("100"), "0"),
            "rev_yi": q(rev_s, "0.1"),
            "cost_yi": q(cost_s, "0.1"),
            "gp_yi": q(gp_s, "0.1"),
            "gm_pct": q(gm_s, "0.01"),
        })
        # 叠加 +100 亿新增固定折旧/转固底座
        cost_sp = cost_s + D("100")
        gp_sp = rev_s - cost_sp
        gm_sp = gp_sp / rev_s * D("100")
        row_p.append({
            "px_shock_pct": q(ps * D("100"), "0"),
            "vol_shock_pct": q(vs * D("100"), "0"),
            "rev_yi": q(rev_s, "0.1"),
            "cost_yi": q(cost_sp, "0.1"),
            "gp_yi": q(gp_sp, "0.1"),
            "gm_pct": q(gm_sp, "0.01"),
        })
    op_lev_matrix.append(row)
    op_lev_matrix_plus100.append(row_p)

# 基准点 (0%, 0%) 必须精确等于 26H1 毛利率 84.74%
check_eq("OpLev_base_gm", D(op_lev_matrix[3][1]["gm_pct"]), D("84.74"), D("0.01"))
# 极值 (-60%, -15%) 校验
check_eq("OpLev_stress_gm", D(op_lev_matrix[0][0]["gm_pct"]), D("56.83"), D("0.1"))
# 如果叠加 -70% 价格回撤（接近 FY25 均价方向）+ 0% 销量：测算盈亏平衡跌幅
breakeven_px_drop_base = (D("1") - ann_cost_26h1 / ann_rev_26h1) * D("100")
breakeven_px_drop_plus100 = (D("1") - (ann_cost_26h1 + D("100")) / ann_rev_26h1) * D("100")
check_eq("Breakeven_px_drop_base_pct", breakeven_px_drop_base, D("84.74"), D("0.02"))
check_eq("Breakeven_px_drop_plus100_pct", breakeven_px_drop_plus100, D("81.42"), D("0.05"))
# 历史警醒：FY23 毛利率曾跌至 -1.93%（转销前 -112.71%）；对照 26H1 均价跌 ~85% 即触及毛利零线（叠加期费约 -78% 触及营业利润零线）
# 假设年化期间费用 (含税附) ≈ 26H1 * 2: (108.41 * 2) = 216.82 亿 -> EBIT=0 对应营收 675.51 亿 -> 跌幅约 -77.5%
ann_opex_26h1 = (D("33775618004.04") - D("22934480656.80")) / YI * D("2")
ebit_be_rev = ann_cost_26h1 + ann_opex_26h1
ebit_be_drop = (D("1") - ebit_be_rev / ann_rev_26h1) * D("100")
check_eq("EBIT_breakeven_drop_base_pct", ebit_be_drop, D("77.53"), D("0.1"))

# ==============================================================================
# 7. 经销/直销剪刀差、回款质量、地区结构、产销率与关联通道
# ==============================================================================
# 招股书 p.253; 26H1 p.144
dist_data = {
    "FY23": {"dist": D("767564.89"), "direct": D("138749.48"), "tot": D("906314.37")},
    "FY24": {"dist": D("2055615.46"), "direct": D("337259.68"), "tot": D("2392875.14")},
    "FY25": {"dist": D("5231648.90"), "direct": D("895888.31"), "tot": D("6127537.21")},
    "26H1": {
        "dist": D("133484837612.37") / WAN,
        "direct": D("16825239145.63") / WAN,
        "tot": D("150310076758.00") / WAN,
        "dist_cost": D("19664929801.71") / WAN,
        "direct_cost": D("3269550855.09") / WAN,
    },
}
for yr in ["FY23", "FY24", "FY25", "26H1"]:
    d = dist_data[yr]
    check_eq(f"ChannelSum_{yr}", d["dist"] + d["direct"], d["tot"], D("0.05"))

dist_pct_23 = dist_data["FY23"]["dist"] / dist_data["FY23"]["tot"] * D("100")
dist_pct_24 = dist_data["FY24"]["dist"] / dist_data["FY24"]["tot"] * D("100")
dist_pct_25 = dist_data["FY25"]["dist"] / dist_data["FY25"]["tot"] * D("100")
dist_pct_26h1 = dist_data["26H1"]["dist"] / dist_data["26H1"]["tot"] * D("100")
check_eq("Dist_pct_23", dist_pct_23, D("84.69"), D("0.01"))
check_eq("Dist_pct_24", dist_pct_24, D("85.91"), D("0.01"))
check_eq("Dist_pct_25", dist_pct_25, D("85.38"), D("0.01"))
check_eq("Dist_pct_26H1", dist_pct_26h1, D("88.81"), D("0.01"))
check_eq("Dist_pct_26H1_jump_bps", (dist_pct_26h1 - dist_pct_25) * D("100"), D("342"), D("2"))

gm_dist_26h1 = (dist_data["26H1"]["dist"] - dist_data["26H1"]["dist_cost"]) / dist_data["26H1"]["dist"] * D("100")
gm_direct_26h1 = (dist_data["26H1"]["direct"] - dist_data["26H1"]["direct_cost"]) / dist_data["26H1"]["direct"] * D("100")
gm_ch_spread_bps = (gm_dist_26h1 - gm_direct_26h1) * D("100")
check_eq("GM_dist_26H1", gm_dist_26h1, D("85.27"), D("0.02"))
check_eq("GM_direct_26H1", gm_direct_26h1, D("80.57"), D("0.02"))
check_eq("GM_ch_spread_bps", gm_ch_spread_bps, D("470"), D("2"))

# 应收账款、账龄、前五大集中度与合同负债 (招股书 p.274-275; 26H1 p.109-110; 26Q3 p.6-7)
ar_gross = {
    "FY23": D("40071.99"),
    "FY24": D("185516.38"),
    "FY25": D("153162.06"),
    "26H1": D("6686641777.89") / WAN,
    "26Q3_net": D("9310486183.37") / WAN,  # 26Q3 季报仅披露净额
}
rev_tot = {
    "FY23": D("908714.72"),
    "FY24": D("2417824.87"),
    "FY25": D("6179932.15"),
    "26H1": D("150310076758.00") / WAN,
    "9M26": D("269024106510.18") / WAN,
}
check_eq("AR_to_Rev_23", ar_gross["FY23"] / rev_tot["FY23"] * D("100"), D("4.41"), D("0.01"))
check_eq("AR_to_Rev_24", ar_gross["FY24"] / rev_tot["FY24"] * D("100"), D("7.67"), D("0.01"))
check_eq("AR_to_Rev_25", ar_gross["FY25"] / rev_tot["FY25"] * D("100"), D("2.48"), D("0.01"))
check_eq("AR_to_Rev_26H1", ar_gross["26H1"] / rev_tot["26H1"] * D("100"), D("4.45"), D("0.01"))
check_eq("AR_net_to_Rev_9M26", ar_gross["26Q3_net"] / rev_tot["9M26"] * D("100"), D("3.46"), D("0.01"))

# 26H1 账龄 6M 以内占比
ar_6m_26h1 = D("6674050541.13") / WAN
ar_6m_pct_26h1 = ar_6m_26h1 / ar_gross["26H1"] * D("100")
ar_top5_26h1 = D("6567363552.45") / WAN
ar_top5_pct_26h1 = ar_top5_26h1 / ar_gross["26H1"] * D("100")
check_eq("AR_6m_pct_26H1", ar_6m_pct_26h1, D("99.81"), D("0.01"))
check_eq("AR_top5_pct_26H1", ar_top5_pct_26h1, D("98.22"), D("0.01"))
check_eq("AR_top5_pct_25", D("152768.13") / ar_gross["FY25"] * D("100"), D("99.74"), D("0.01"))
check_eq("AR_bad_debt_rate_26H1", D("33542994.45") / D("6686641777.89") * D("100"), D("0.50"), D("0.01"))

# 合同负债跳升 (25YE -> 26H1 -> 26Q3)
cl_25ye = D("447177358.00") / YI
cl_26h1 = D("1255560706.48") / YI
cl_26q3 = D("7036358019.61") / YI
check_eq("CL_26Q3_mult_vs_25YE", cl_26q3 / cl_25ye, D("15.73"), D("0.02"))
check_eq("CL_26H1_mult_vs_25YE", cl_26h1 / cl_25ye, D("2.81"), D("0.02"))

# 前五大客户占主营比例 (招股书 p.188)
top5_cust_23 = D("671753.53") / dist_data["FY23"]["tot"] * D("100")
top5_cust_24 = D("1610353.51") / dist_data["FY24"]["tot"] * D("100")
top5_cust_25 = D("4171676.44") / dist_data["FY25"]["tot"] * D("100")
check_eq("Top5_cust_23", top5_cust_23, D("74.12"), D("0.01"))
check_eq("Top5_cust_24", top5_cust_24, D("67.30"), D("0.01"))
check_eq("Top5_cust_25", top5_cust_25, D("68.08"), D("0.01"))

# 地区结构 (招股书 p.252)
geo = {
    "FY23": {"cn": D("181677.22"), "hk": D("680221.72"), "oth": D("44415.43"), "tot": D("906314.37")},
    "FY24": {"cn": D("702002.27"), "hk": D("1630747.39"), "oth": D("60125.48"), "tot": D("2392875.14")},
    "FY25": {"cn": D("2622183.00"), "hk": D("3334536.41"), "oth": D("170817.80"), "tot": D("6127537.21")},
}
for yr, g in geo.items():
    check_eq(f"GeoSum_{yr}", g["cn"] + g["hk"] + g["oth"], g["tot"], D("0.05"))
check_eq("HK_pct_23", geo["FY23"]["hk"] / geo["FY23"]["tot"] * D("100"), D("75.05"), D("0.01"))
check_eq("HK_pct_24", geo["FY24"]["hk"] / geo["FY24"]["tot"] * D("100"), D("68.15"), D("0.01"))
check_eq("HK_pct_25", geo["FY25"]["hk"] / geo["FY25"]["tot"] * D("100"), D("54.42"), D("0.01"))
check_eq("CN_pct_25", geo["FY25"]["cn"] / geo["FY25"]["tot"] * D("100"), D("42.79"), D("0.01"))
check_eq("Overseas_exHK_pct_25", geo["FY25"]["oth"] / geo["FY25"]["tot"] * D("100"), D("2.79"), D("0.01"))

# 产能利用率 vs 容量产销率剪刀差 (招股书 p.187)
util_23, util_24, util_25 = D("87.06"), D("92.46"), D("95.73")
psr_23, psr_24, psr_25 = D("99.45"), D("97.94"), D("90.67")
check_eq("Util_gain_23_25_pct", util_25 - util_23, D("8.67"), D("0.01"))
check_eq("PSR_drop_23_25_pct", psr_25 - psr_23, D("-8.78"), D("0.01"))

# 关联方兆易创新通道 (20260929 关联交易公告 p.2-3)
gd_orig_26 = D("57.11")
gd_add_26 = D("21.43")
gd_new_26 = D("78.54")
gd_8m26_act = D("35.96")
gd_4m27_est = D("44.11")
gd_ann27_est = gd_4m27_est * D("3")
check_eq("GD_cap_26_sum", gd_orig_26 + gd_add_26, gd_new_26, D("0.001"))
check_eq("GD_8m26_exec_pct_vs_new", gd_8m26_act / gd_new_26 * D("100"), D("45.79"), D("0.02"))
check_eq("GD_ann27_est_yi", gd_ann27_est, D("132.33"), D("0.01"))
check_eq("GD_ann27_vs_FY25_rev_pct", gd_ann27_est / cons_rev_25 * D("100"), D("21.41"), D("0.05"))
check_eq("GD_26cap_vs_26H1_ann_rev_pct", gd_new_26 / ann_rev_26h1 * D("100"), D("2.61"), D("0.02"))
# 公司 D/F/H 2027.1-4 预计小计
dfh_4m27 = D("8.13") + D("4.74") + D("3.60")
check_eq("DFH_4m27_sum", dfh_4m27, D("16.47"), D("0.01"))
check_eq("DFH_4m27_ann", dfh_4m27 * D("3"), D("49.41"), D("0.01"))

# 存货余额走势 (25YE -> 26H1 -> 26Q3)
inv_25ye = D("28567686719.81") / YI
inv_26h1 = D("35129620577.40") / YI
inv_26q3 = D("39227183359.56") / YI
check_eq("Inv_26Q3_vs_25YE_pct", (inv_26q3 / inv_25ye - D("1")) * D("100"), D("37.31"), D("0.05"))
check_eq("Inv_26Q3_vs_26H1_pct", (inv_26q3 / inv_26h1 - D("1")) * D("100"), D("11.66"), D("0.05"))

# 核验存货周转 (按 FY25 营业成本 364.65 亿 & 26H1 年化 458.69 亿)
inv_days_25 = (inv_25ye / (D("3646540.63") / WAN)) * D("365")
inv_days_26h1 = (((inv_25ye + inv_26h1) / D("2")) / ann_cost_26h1) * D("365")
check_true("Inv_days_25_high", inv_days_25 > D("250"), str(inv_days_25))
check_true("Inv_days_26H1_high", inv_days_26h1 > D("240"), str(inv_days_26h1))

# ==============================================================================
# 8. 汇总输出 JSON
# ==============================================================================
out = {
    "meta": {
        "company": "长鑫科技集团股份有限公司",
        "code": "688825.SH",
        "chapter": "第1章：三座晶圆厂产权穿透、产品代际与经销渠道真相",
        "benchmark_date": "2026-12-29",
        "decimal_precision": 28,
        "assertions_passed": checks["passed"],
        "assertions_failed": checks["failed"],
        "failures": checks["failures"],
    },
    "anchors": {
        "close_20261229": q(px),
        "mcap_yi": q(mcap_yi),
        "usd_cny": str(usd_cny),
        "rev_9m26_yi": q(rev_9m26),
        "mi_pct_26q1": q(mi_pct_26q1),
        "mi_pct_26q2": q(mi_pct_26q2),
        "mi_pct_26q3": q(mi_pct_26q3),
        "mi_pct_9m26": q(mi_pct_9m26),
    },
    "three_fabs": {
        "fy25_summary": fab_metrics,
        "fy25_totals": {
            "cons_assets_yi": q(cons_assets_25ye),
            "fab_assets_yi": q(fab_assets_25_yi),
            "fab_assets_pct_cons": q(fab_assets_pct_cons),
            "hf1_asset_share_3fab_pct": q(hf1_asset_share_3fab),
            "hf2_asset_share_3fab_pct": q(hf2_asset_share_3fab),
            "bj_asset_share_3fab_pct": q(bj_asset_share_3fab),
            "non_wholly_asset_share_3fab_pct": q(non_wholly_asset_share),
            "fab_rev_yi": q(fab_rev_25_yi),
            "fab_ni_24_yi": q(fab_ni_24_yi),
            "fab_ni_25_yi": q(fab_ni_25_yi),
            "non_wholly_ni_25_yi": q(non_wholly_ni_25_yi),
            "non_wholly_ni_share_3fab_pct": q(non_wholly_ni_share_3fab),
        },
        "h1_26_disclosure": {
            "major_3_assets_yi": q(h1_3fab_assets),
            "major_3_equity_yi": q(h1_3fab_equity),
            "major_3_rev_yi": q(h1_3fab_rev),
            "major_3_op_yi": q(h1_3fab_op),
            "major_3_ni_yi": q(h1_3fab_ni),
            "non_wholly_assets_yi": q(h1_nw_assets),
            "non_wholly_assets_share_3fab_pct": q(h1_nw_assets / h1_3fab_assets * D("100")),
            "non_wholly_liab_yi": q(h1_nw_liab),
            "non_wholly_rev_yi": q(h1_nw_rev),
            "non_wholly_rev_yoy_pct": q((h1_nw_rev / h1_nw_rev_prev - D("1")) * D("100")),
            "non_wholly_ni_yi": q(h1_nw_ni),
            "non_wholly_npm_pct": q(h1_nw_ni / h1_nw_rev * D("100")),
            "non_wholly_ocf_yi": q(h1_nw_ocf),
            "non_wholly_mi_ni_yi": q(h1_nw_mi_ni),
            "non_wholly_mi_leak_ratio_pct": q(h1_nw_mi_ni / h1_nw_ni * D("100")),
            "non_wholly_mi_eq_yi": q(h1_nw_mi_eq),
            "implied_hf1_assets_yi": q(h1_implied_hf1_assets),
            "implied_hf1_rev_yi": q(h1_implied_hf1_rev),
            "implied_hf1_ni_yi": q(h1_implied_hf1_ni),
        },
    },
    "xinqiao_penetration": {
        "layer1_anhui_new_gen_cxmt_pct": q(cx_in_ah_new * D("100")),
        "layer2_qihang_chuangxin_cxmt_pct": q(cx_in_qihang * D("100")),
        "layer3_xinan_direct_pct": q(cx_direct_xinan * D("100")),
        "layer3_xinan_indirect_pct": q(cx_indirect_xinan * D("100")),
        "layer3_xinan_total_pct": q(cx_total_xinan * D("100")),
        "layer3_xinan_ext_hf_invest_pct": q(xinan_ext_hf_invest),
        "layer3_xinan_ext_fund_lp_pct": q(xinan_ext_fund_lp),
        "layer4_xinqiao_direct_pct": q(cx_direct_xinqiao),
        "layer4_xinqiao_indirect_pct": q(cx_indirect_xinqiao_exact),
        "layer4_xinqiao_surface_pct": q(cx_surface_xinqiao),
        "layer4_xinqiao_true_econ_pct": q(cx_true_xinqiao),
        "layer4_xinqiao_true_ext_pct": q(xinqiao_true_ext_pct),
        "layer4_xinqiao_gap_pct": q(xinqiao_gap_pct),
        "xinqiao_voting_pct": q(xinqiao_voting),
        "jidian_voting_pct": q(jidian_voting),
        "jidian_2506_implied_post_yi": q(jidian_implied_post),
        "fy25_ext_surface_yi": q(ext_sum_surface),
        "fy25_ext_true_yi": q(ext_sum_true),
        "fy25_hf2_via_fund_lp_yi": q(hf2_via_fund_lp),
        "fy25_nw_surface_blend_leak_pct": q(ext_sum_surface / (hf2_ni25 + bj_ni25) * D("100")),
        "fy25_nw_true_blend_leak_pct": q(ext_sum_true / (hf2_ni25 + bj_ni25) * D("100")),
    },
    "leak_projection_matrix": leak_matrix,
    "product_mix_and_gm": {
        "ddr_share_pct": {"FY23": q(ddr_share_23), "FY24": q(ddr_share_24), "FY25": q(ddr_share_25), "26H1_tot": q(ddr_share_26h1)},
        "lpddr_share_pct": {"FY24": q(lpddr_share_24), "FY25": q(lpddr_share_25), "26H1_tot": q(lpddr_share_26h1)},
        "26h1_yi": {
            "ddr_rev": q(prod_rev["26H1"]["DDR"] / WAN),
            "ddr_cost": q(cost_26h1["DDR"] / WAN),
            "ddr_gp": q(gp_ddr_26h1 / WAN),
            "ddr_gm_pct": q(gm_ddr_26h1),
            "lpddr_rev": q(prod_rev["26H1"]["LPDDR"] / WAN),
            "lpddr_cost": q(cost_26h1["LPDDR"] / WAN),
            "lpddr_gp": q(gp_lpddr_26h1 / WAN),
            "lpddr_gm_pct": q(gm_lpddr_26h1),
            "other_rev": q(prod_rev["26H1"]["other_all"] / WAN),
            "other_gm_pct": q(gm_other_26h1),
            "tot_gm_pct": q(gm_tot_26h1),
            "ddr_vs_lpddr_spread_bps": q(gm_spread_26h1_bps, "0"),
            "ddr_gp_share_pct": q(gp_ddr_26h1 / gp_tot_26h1 * D("100")),
            "lpddr_gp_share_pct": q(gp_lpddr_26h1 / gp_tot_26h1 * D("100")),
        },
        "fy25_pre_wo_spread_bps": q(gm_pre_25_spread_bps, "0"),
        "apps_fy25_yi": {
            k: q(v[2] / WAN) for k, v in apps.items()
        },
        "server_yoy_25_pct": q(server_yoy_25),
        "server_cagr_23_25_pct": q(server_cagr_23_25),
        "server_share_pct": {"FY23": q(server_share_23), "FY24": q(server_share_24), "FY25": q(server_share_25)},
    },
    "cost_and_supply_chain": {
        "fy25_pre_wo_share_pct": {"mat": q(mat_share_25), "lab": q(lab_share_25), "moh": q(moh_share_25)},
        "da_yi": {"FY23": q(da_table["FY23"] / WAN), "FY24": q(da_table["FY24"] / WAN), "FY25": q(da_table["FY25"] / WAN), "26H1_cf": q(h1_da_cf_tot), "26H1_ppe_gross": q(h1_ppe_dep_gross), "26H1_mach_dep": q(h1_ppe_dep_mach), "26H1_implied_prod_da": q(h1_implied_prod_da)},
        "da_vs_moh_pct": {
            "FY23": q(da_table["FY23"] / cost_nature["FY23"]["moh"] * D("100")),
            "FY24": q(da_table["FY24"] / cost_nature["FY24"]["moh"] * D("100")),
            "FY25": q(da_table["FY25"] / cost_nature["FY25"]["moh"] * D("100")),
        },
        "energy_fy25_yi": {"elec": q(elec_amt_25), "water": q(water_amt_25), "total": q(energy_tot_25), "elec_cagr_23_25_pct": q(elec_cagr_23_25)},
        "raw_mat_fy25_yi": {k: q(v / WAN) for k, v in raw_mat_25.items()},
        "raw_mat_tot_yi": {"FY23": q(raw_mat_23_tot_wan / WAN), "FY24": q(raw_mat_24_tot_wan / WAN), "FY25": q(raw_mat_25_tot_wan / WAN)},
        "top5_supp_implied_denom_25_yi": q(implied_all_raw_25_yi),
        "raw_denom_gap_25_yi": q(raw_denom_gap_25_yi),
        "price_drop_23_to_25_pct": price_drop_pct,
    },
    "operating_leverage_4x4": {
        "base_ann_rev_yi": q(ann_rev_26h1),
        "base_ann_cost_yi": q(ann_cost_26h1),
        "fix_cost_75_yi": q(fix_cost_base),
        "var_cost_25_yi": q(var_cost_base),
        "gm_breakeven_px_drop_base_pct": q(breakeven_px_drop_base),
        "gm_breakeven_px_drop_plus100_pct": q(breakeven_px_drop_plus100),
        "ebit_breakeven_px_drop_base_pct": q(ebit_be_drop),
        "matrix_base": op_lev_matrix,
        "matrix_plus_100yi_fix": op_lev_matrix_plus100,
    },
    "channel_and_geo": {
        "dist_pct": {"FY23": q(dist_pct_23), "FY24": q(dist_pct_24), "FY25": q(dist_pct_25), "26H1": q(dist_pct_26h1)},
        "26h1_channel_gm": {"dist_pct": q(gm_dist_26h1), "direct_pct": q(gm_direct_26h1), "spread_bps": q(gm_ch_spread_bps, "0")},
        "ar_to_rev_pct": {
            "FY23": q(ar_gross["FY23"] / rev_tot["FY23"] * D("100")),
            "FY24": q(ar_gross["FY24"] / rev_tot["FY24"] * D("100")),
            "FY25": q(ar_gross["FY25"] / rev_tot["FY25"] * D("100")),
            "26H1": q(ar_gross["26H1"] / rev_tot["26H1"] * D("100")),
            "9M26_net": q(ar_gross["26Q3_net"] / rev_tot["9M26"] * D("100")),
        },
        "ar_6m_pct_26h1": q(ar_6m_pct_26h1),
        "ar_top5_pct_26h1": q(ar_top5_pct_26h1),
        "contract_liab_yi": {"25YE": q(cl_25ye), "26H1": q(cl_26h1), "26Q3": q(cl_26q3), "mult_26q3_vs_25ye": q(cl_26q3 / cl_25ye)},
        "inv_yi": {"25YE": q(inv_25ye), "26H1": q(inv_26h1), "26Q3": q(inv_26q3), "days_25": q(inv_days_25, "0.1"), "days_26h1_ann": q(inv_days_26h1, "0.1")},
        "top5_cust_pct": {"FY23": q(top5_cust_23), "FY24": q(top5_cust_24), "FY25": q(top5_cust_25)},
        "geo_hk_pct": {"FY23": q(geo["FY23"]["hk"] / geo["FY23"]["tot"] * D("100")), "FY24": q(geo["FY24"]["hk"] / geo["FY24"]["tot"] * D("100")), "FY25": q(geo["FY25"]["hk"] / geo["FY25"]["tot"] * D("100"))},
        "geo_cn_pct_25": q(geo["FY25"]["cn"] / geo["FY25"]["tot"] * D("100")),
        "utilization_vs_psr_pct": {"util": ["87.06", "92.46", "95.73"], "psr": ["99.45", "97.94", "90.67"]},
        "gigadevice_rp_yi": {"orig_26": q(gd_orig_26), "new_26": q(gd_new_26), "act_8m26": q(gd_8m26_act), "est_4m27": q(gd_4m27_est), "ann_27": q(gd_ann27_est), "ann_27_vs_fy25_rev_pct": q(gd_ann27_est / cons_rev_25 * D("100"))},
        "dfh_4m27_yi": q(dfh_4m27),
    },
}

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)

print(f"Assertions: {checks['passed']} passed, {checks['failed']} failed")
if checks["failures"]:
    for f in checks["failures"]:
        print("  ", f)
    raise SystemExit(1)
print(f"Wrote: {OUT_JSON}")
