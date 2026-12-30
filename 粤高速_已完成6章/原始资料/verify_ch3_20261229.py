# -*- coding: utf-8 -*-
"""
粤高速（000429.SZ / 200429.SZ）第 3 章复算与勾稽脚本
主题：资产负债表排雷、财务公司红线、折旧估计变更与 70% 分红可持续性审计
基准日期：2026-12-28 同步收盘（A 14.41 元 / B 9.50 港元 = 8.123165 元，HKD/CNY = 0.85507）
精度标准：28 位 Decimal 精确计算，0 失败断言核验，严格咬合立项/第1章/第2章锚点
依赖：纯 Python 标准库
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "粤高速_第三章资产负债表财务公司与分红复算_20261229.json"


def r(val, places=2):
    q = D("1") if places == 0 else D("1." + "0" * places)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, places=2):
    return float(r(val, places))


checks_passed = []
checks_failed = []


def check_eq(name, calc, reported, tol=D("0.02")):
    diff = abs(calc - reported)
    ok = diff <= tol
    rec = {
        "check": name,
        "calc": str(r(calc, 6)),
        "reported": str(r(reported, 6)),
        "diff": str(diff),
        "tol": str(tol),
        "ok": ok,
    }
    if ok:
        checks_passed.append(rec)
    else:
        checks_failed.append(rec)
    return ok


def check_true(name, cond, detail=""):
    rec = {"check": name, "ok": bool(cond), "detail": detail}
    if cond:
        checks_passed.append(rec)
    else:
        checks_failed.append(rec)
    return bool(cond)


YI = D("100000000")
WAN = D("10000")

# ==============================================================================
# 0. 冻结市场与核心锚点（与立项 / Ch1 / Ch2 完全一致）
# ==============================================================================
A_PRICE = D("14.41")
B_PRICE_HKD = D("9.50")
HKD_CNY = D("0.85507")
B_PRICE_CNY = B_PRICE_HKD * HKD_CNY
TOTAL_SHARES = D("2090806126")
A_SHARES = D("1742056126")
B_SHARES = D("348750000")

# 实付汇率（2026-06-18 公布 FY25 B股分红折算汇率）
B_DIV_FX_FY25 = D("0.8695")

# 核心利润与 EBITDA 锚点（来自 verify_setup）
FY25_ATTR = D("1801337614.93")
FY25_NONGAAP = D("1523003700.00")
GUANGFO_NREC_AFTER_TAX = D("278333914.93")  # 3.4294亿冲回税后归母约+2.7833亿（FY25非经总计=2.7833亿）
TTM_ATTR = D("1562544606.65")
TTM_NONGAAP = D("1539129372.00")
FY25_EBITDA_OP = D("3684960000.00")  # 立项锁定 36.8496 亿元

# ==============================================================================
# 模块 1：资产负债表三层拆壳与“双层现金锁仓”体检
# ==============================================================================
# 1.1 合并 vs 母公司单体 vs 子公司（24YE / 25YE / 26H1 / 26Q3）
BS_SHELL = {
    "24YE": dict(
        consol_cash=D("4289826663.22"),
        consol_cce=D("4259653084.58"),
        consol_restrict=D("1221200.00"),
        consol_accrued_int=D("28952378.64"),
        parent_cash=D("1827026427.48"),
        parent_cce=D("1825805227.48"),
        consol_debt_reg=D("1017246515.19") + D("6728264750.00") + D("2730189.11"),
        parent_debt_reg=D("931134209.98") + D("5172549750.00") + D("2730189.11"),
        consol_assets=D("22441664114.93"),
        consol_liab=D("9245774081.95"),
        consol_eq_attr=D("10468100319.53"),
        consol_nci=D("2727789713.45"),
        parent_assets=D("17101432712.88"),
        parent_liab=D("6680979834.92"),
        parent_eq=D("10420452877.96"),
        parent_undist=D("5484377888.80"),
        parent_div_pay=D("32714825.12"),
        commit_capex=D("6254265422.40"),
    ),
    "25YE": dict(
        consol_cash=D("6545379942.11"),
        consol_cce=D("6492074956.46"),
        consol_restrict=D("198100.00"),
        consol_accrued_int=D("53106885.65"),
        parent_cash=D("2848640571.65"),
        parent_cce=D("2840617625.73"),
        consol_debt_reg=D("259163958.03") + D("293845219.93") + D("10036331513.04"),
        parent_debt_reg=D("259163958.03") + D("163323684.94") + D("6722974013.04"),
        gankang_loan=D("45451750.00"),
        consol_assets=D("26790914410.82"),
        consol_liab=D("12587167111.22"),
        consol_eq_attr=D("11116100975.79"),
        consol_nci=D("3087646323.81"),
        parent_assets=D("18911839144.97"),
        parent_liab=D("7831398732.26"),
        parent_eq=D("11080440412.71"),
        parent_undist=D("6070064069.27"),
        parent_div_pay=D("36080113.26"),
        commit_capex=D("10008513552.19"),
    ),
    "26H1": dict(
        consol_cash=D("6826993852.87"),
        consol_cce=D("6767340090.41"),
        consol_restrict=D("198100.00"),
        consol_accrued_int=D("59455662.46"),
        parent_cash=D("2920003561.62"),
        parent_cce=D("2910922084.46"),
        consol_debt_reg=D("109064472.15") + D("557257337.47") + D("10324394453.80") + D("8199367.53"),
        parent_debt_reg=D("109064472.15") + D("455470626.19") + D("6394126328.80") + D("8349313.19"),
        gankang_loan=D("46040000.00"),
        consol_assets=D("28427504783.26"),
        consol_liab=D("14352765887.49"),
        consol_eq_attr=D("10579931626.06"),
        consol_nci=D("3494807269.71"),
        parent_assets=D("18972599475.71"),
        parent_liab=D("9001970469.59"),
        parent_eq=D("9970629006.12"),
        parent_undist=D("5365139789.31"),
        parent_div_pay=D("1298919244.64"),  # 含尚未支付的FY25股利12.6285亿!
        commit_capex=D("20041380850.13"),
    ),
}

# 校验 24YE/25YE/26H1 合并与母公司现金恒等、CCE 恒等、资产=负债+权益
for k, d in BS_SHELL.items():
    check_eq(f"{k} 合并CCE+受限+应计息=货币资金", d["consol_cce"] + d["consol_restrict"] + d["consol_accrued_int"], d["consol_cash"], D("1.00"))
    check_eq(f"{k} 母公司资产=负债+权益", d["parent_liab"] + d["parent_eq"], d["parent_assets"], D("0.01"))
    d["sub_cash"] = d["consol_cash"] - d["parent_cash"]
    d["sub_debt_reg"] = d["consol_debt_reg"] - d["parent_debt_reg"]
    d["consol_net_debt_reg"] = d["consol_debt_reg"] - d["consol_cash"]
    d["parent_net_debt_reg"] = d["parent_debt_reg"] - d["parent_cash"]
    d["sub_net_debt_reg"] = d["sub_debt_reg"] - d["sub_cash"]
    d["parent_cash_share_pct"] = d["parent_cash"] / d["consol_cash"] * D("100")
    d["sub_cash_share_pct"] = d["sub_cash"] / d["consol_cash"] * D("100")
    d["parent_debt_share_pct"] = d["parent_debt_reg"] / d["consol_debt_reg"] * D("100")
    d["parent_nd_share_pct"] = d["parent_net_debt_reg"] / d["consol_net_debt_reg"] * D("100")

# 断言验证“双层锁仓”与“母公司承担绝大部分净负债”
check_eq("26H1 母公司货币资金占合并(%)", BS_SHELL["26H1"]["parent_cash_share_pct"], D("42.77"), D("0.01"))
check_eq("26H1 子公司货币资金占合并(%)", BS_SHELL["26H1"]["sub_cash_share_pct"], D("57.23"), D("0.01"))
check_eq("26H1 母公司常规有息债占合并(%)", BS_SHELL["26H1"]["parent_debt_share_pct"], D("63.34"), D("0.01"))
check_eq("26H1 母公司净负债(亿元)", BS_SHELL["26H1"]["parent_net_debt_reg"] / YI, D("40.47"), D("0.01"))
check_eq("26H1 子公司净负债(亿元)", BS_SHELL["26H1"]["sub_net_debt_reg"] / YI, D("1.25"), D("0.01"))
check_eq("26H1 母公司净负债占合并净负债(%)", BS_SHELL["26H1"]["parent_nd_share_pct"], D("97.01"), D("0.05"))
check_eq("资本性承诺18个月增幅(%)", (BS_SHELL["26H1"]["commit_capex"] / BS_SHELL["24YE"]["commit_capex"] - D("1")) * D("100"), D("220.44"), D("0.05"))

# 26Q3 合并静态 + 26-12 备考净负债（咬合立项脚本）
CASH_26Q3 = D("6652010210.19")
CCE_26Q3 = D("6587488118.25")
DEBT_REG_26Q3 = D("100058611.02") + D("478456645.09") + D("11309085078.80") + D("5491148.60")
DEBT_ALL_26Q3 = DEBT_REG_26Q3 + D("46040000.00")
NET_DEBT_L1_26Q3 = DEBT_REG_26Q3 - CASH_26Q3
NET_DEBT_L2_26Q3 = DEBT_ALL_26Q3 - CCE_26Q3

ACQ_TOTAL = D("747368195.00") + D("690000000.00")  # 14.37368195亿
MTN_26_001 = D("400000000.00")
CASH_OUT_NET = ACQ_TOTAL - MTN_26_001  # 10.37368195亿
CASH_PF_2612 = CCE_26Q3 - CASH_OUT_NET
DEBT_ALL_PF_2612 = DEBT_ALL_26Q3 + MTN_26_001
NET_DEBT_PF_2612 = DEBT_ALL_PF_2612 - CASH_PF_2612

check_eq("26Q3 常规有息债(亿元)", DEBT_REG_26Q3 / YI, D("118.9309"), D("0.001"))
check_eq("26Q3 L2净负债(亿元)", NET_DEBT_L2_26Q3 / YI, D("53.5164"), D("0.001"))
check_eq("26-12 备考净负债(亿元)", NET_DEBT_PF_2612 / YI, D("67.8901"), D("0.001"))
check_eq("26-12 备考净负债 vs 24YE L1增幅(%)", (NET_DEBT_PF_2612 / BS_SHELL["24YE"]["consol_net_debt_reg"] - D("1")) * D("100"), D("96.30"), D("0.10"))

# 1.2 重要非全资子公司拆壳（广惠 51%、广珠段 75%->100%）
SUBS_26H1 = {
    "广惠高速": dict(
        nci_pct=D("0.49"), ca=D("3469076650.28"), nca=D("3612217425.41"),
        cl=D("180296998.51"), ncl=D("961911755.51"),
        rev=D("950442448.76"), ni=D("548444115.38"), ocf=D("688898372.40"),
        nci_div_decl_fy25=D("492905338.02"), nci_div_decl_26h1=D("98000000.00"),
        nci_eq_26h1=D("2609146252.63"),
    ),
    "广珠段": dict(
        nci_pct=D("0.25"), ca=D("758307753.85"), nca=D("7061571745.88"),
        cl=D("421688391.14"), ncl=D("4188255562.00"),
        rev=D("455856845.06"), ni=D("204787568.07"), ocf=D("309226688.93"),
        nci_div_decl_fy25=D("206445369.19"), nci_div_decl_26h1=D("22631805.09"),
        nci_eq_26h1=D("802483886.65"),
    ),
}
for name, s in SUBS_26H1.items():
    s["assets"] = s["ca"] + s["nca"]
    s["liab"] = s["cl"] + s["ncl"]
    s["net_assets"] = s["assets"] - s["liab"]

# 校验 26H1 少数股东权益变动（穿透：广惠少数股东增资滞后于母公司，产生5.90亿实缴节奏剪刀差！）
# 广惠24YE少数股东权益 20.6243亿 = 净资产 42.0905亿 × 49%（0误差）；
# FY25 母公司注资4.4625亿而49%少数股东仅实缴1.6625亿（滞后2.6250亿），26H1母公司再注资5.5710亿而少数股东实缴2.0755亿（滞后3.2770亿），
# 累计母公司提前垫付实缴导致子公司单表净资产×49%比合并报表中按实缴确认的少数股东权益高出3.0101亿元！
GH_NCI_24YE = D("2062432322.82")
GH_NCI_25YE = D("2230860936.09")
GH_NCI_INJ_FY25 = D("166250000.00")
GH_NCI_INJ_26H1 = D("207547700.00")
check_eq("广惠25YE少数股东权益=24YE+损益-股利+1.6625亿实缴", GH_NCI_24YE + D("495083951.29") - SUBS_26H1["广惠高速"]["nci_div_decl_fy25"] + GH_NCI_INJ_FY25, GH_NCI_25YE, D("1.00"))
check_eq("广惠26H1少数股东权益=25YE+损益-股利+2.0755亿实缴", GH_NCI_25YE + D("268737616.54") - SUBS_26H1["广惠高速"]["nci_div_decl_26h1"] + GH_NCI_INJ_26H1, SUBS_26H1["广惠高速"]["nci_eq_26h1"], D("1.00"))
check_eq("广珠段26H1少数股东权益=净资产×25%", SUBS_26H1["广珠段"]["net_assets"] * SUBS_26H1["广珠段"]["nci_pct"], SUBS_26H1["广珠段"]["nci_eq_26h1"], D("1.00"))
# 验证广惠“母公司先注资、少数股东后实缴”累计剪刀差：FY25+26H1母公司实缴10.0335亿（对应49%应缴9.6400亿）vs 少数股东实缴3.7380亿 -> 少缴5.9020亿，其中5.9020*0.51=3.0100亿正好等于账面差额！
GH_PARENT_INJ_SUM = D("446250000.00") + D("557101800.00")
GH_NCI_INJ_SUM = GH_NCI_INJ_FY25 + GH_NCI_INJ_26H1
GH_NCI_LAG = GH_PARENT_INJ_SUM / D("0.51") * D("0.49") - GH_NCI_INJ_SUM
check_eq("广惠少数股东增资滞后额×51%=净资产49%与账面少数权益差额", GH_NCI_LAG * D("0.51"), SUBS_26H1["广惠高速"]["net_assets"] * D("0.49") - SUBS_26H1["广惠高速"]["nci_eq_26h1"], D("10.00"))

# 广惠流动性盈余（CA - CL）vs 广珠段（已高负债且现金被25年181%分红抽薄）
GH_NET_CA_26H1 = SUBS_26H1["广惠高速"]["ca"] - SUBS_26H1["广惠高速"]["cl"]
GZD_NET_CA_26H1 = SUBS_26H1["广珠段"]["ca"] - SUBS_26H1["广珠段"]["cl"]
check_eq("广惠26H1流动资产(亿元)", SUBS_26H1["广惠高速"]["ca"] / YI, D("34.69"), D("0.01"))
check_eq("广惠26H1流动净额CA-CL(亿元)", GH_NET_CA_26H1 / YI, D("32.89"), D("0.01"))
check_eq("广珠段26H1流动净额CA-CL(亿元)", GZD_NET_CA_26H1 / YI, D("3.37"), D("0.01"))
# 广惠+广珠段26H1非流动负债合计 vs 合并非流动借款（103.24+0.08=103.33亿），说明母公司承担了大部分长期债务(63.94亿)！
SUBS_NCL_SUM = SUBS_26H1["广惠高速"]["ncl"] + SUBS_26H1["广珠段"]["ncl"]
check_eq("广惠+广珠段26H1非流动负债(亿元)", SUBS_NCL_SUM / YI, D("51.50"), D("0.01"))

# 在建工程+预付工程款(其他非流动资产) vs 固定资产(26Q3)
PPE_26Q3 = D("7511598171.08")
CIP_PLUS_OTHER_NCA_26Q3 = D("6954022406.94") + D("1273439032.72")
INTANG_26Q3 = D("160028753.39")
ASSETS_26Q3 = D("28803568726.46")
check_eq("26Q3 在建+其他非流(亿元)", CIP_PLUS_OTHER_NCA_26Q3 / YI, D("82.27"), D("0.01"))
check_true("26Q3 在建+其他非流已反超固定资产", CIP_PLUS_OTHER_NCA_26Q3 > PPE_26Q3, f"{r(CIP_PLUS_OTHER_NCA_26Q3/YI)} > {r(PPE_26Q3/YI)}")
check_eq("26Q3 无形资产占总资产(%)", INTANG_26Q3 / ASSETS_26Q3 * D("100"), D("0.56"), D("0.01"))

# ==============================================================================
# 模块 2：债务期限墙、融资成本曲线、资本化利息与转固后“利息悬崖”
# ==============================================================================
# 2.1 26H1 未折现到期结构（26H1 p.120）及 26-12 增量债务弹药
DEBT_MATURITY_26H1 = {
    "loans_within_1y": D("655937554.65"),   # 短期1.0906 + 一年内到期长期5.4687 = 6.5594亿
    "loans_over_1y": D("10324394453.80"),
    "lease_within_1y": D("10384254.97"),
    "lease_over_1y": D("8199367.53"),
}
check_eq("26H1 长短期借款1年内+1年以上=账面", DEBT_MATURITY_26H1["loans_within_1y"] + DEBT_MATURITY_26H1["loans_over_1y"], D("10980332008.45"), D("0.01"))
SHORT_SHARE_26H1 = (DEBT_MATURITY_26H1["loans_within_1y"] + DEBT_MATURITY_26H1["lease_within_1y"]) / BS_SHELL["26H1"]["consol_debt_reg"] * D("100")
SHORT_SHARE_26Q3 = (D("100058611.02") + D("478456645.09")) / DEBT_REG_26Q3 * D("100")
check_eq("26H1 1年内到期占常规有息债(%)", SHORT_SHARE_26H1, D("6.06"), D("0.02"))
check_eq("26Q3 1年内到期占常规有息债(%)", SHORT_SHARE_26Q3, D("4.86"), D("0.02"))

# 债券工具注册与剩余额度（26-12）
MTN_REG_TOTAL = D("3500000000.00")  # 中市协注〔2025〕MTN1235号，2025-12-17起2年有效
MTN_USED = D("400000000.00")        # 26粤高速MTN001(并购) 1.65% 3年期 2026-12-07划入
MTN_REMAIN = MTN_REG_TOTAL - MTN_USED
CP_REG_PLAN = D("1300000000.00")    # 2026-12-18 股东会批准拟申请注册短融<=13亿
BOND_AMMO_REMAIN = MTN_REMAIN + CP_REG_PLAN
check_eq("26-12 剩余低息债券可发额度(亿元)", BOND_AMMO_REMAIN / YI, D("44.00"), D("0.01"))

# 2.2 FY23-26H1 利息费用化 vs 资本化与有效负债成本
INT_SERIES = {
    "FY23": dict(exp=D("214338558.69"), cap=D("49366247.95"), avg_debt=(D("7732220432.20") + D("6096544829.87")) / D("2")),  # 近似用23YE/24YE均值作参考? 用23AR期末69.67亿代理，更精准用总利息/平均债
    "FY24": dict(exp=D("176538813.65"), cap=D("62320634.79"), avg_debt=(D("7732220432.20") + BS_SHELL["24YE"]["consol_debt_reg"]) / D("2")),
    "FY25": dict(exp=D("126160548.68"), cap=D("80867712.84"), avg_debt=(BS_SHELL["24YE"]["consol_debt_reg"] + BS_SHELL["25YE"]["consol_debt_reg"]) / D("2")),
    "25H1": dict(exp=D("59844326.44"), cap=D("38773554.46")),
    "26H1": dict(exp=D("79733812.23"), cap=D("51321265.83"), avg_debt=(BS_SHELL["25YE"]["consol_debt_reg"] + BS_SHELL["26H1"]["consol_debt_reg"]) / D("2")),
}
for k, v in INT_SERIES.items():
    v["total_int"] = v["exp"] + v["cap"]
    v["cap_ratio_pct"] = v["cap"] / v["total_int"] * D("100")
    if "avg_debt" in v:
        ann_factor = D("2") if k == "26H1" else D("1")
        v["eff_cost_pct"] = v["total_int"] * ann_factor / v["avg_debt"] * D("100")

check_eq("FY23 资本化占比(%)", INT_SERIES["FY23"]["cap_ratio_pct"], D("18.72"), D("0.02"))
check_eq("FY24 资本化占比(%)", INT_SERIES["FY24"]["cap_ratio_pct"], D("26.09"), D("0.02"))
check_eq("FY25 资本化占比(%)", INT_SERIES["FY25"]["cap_ratio_pct"], D("39.06"), D("0.02"))
check_eq("26H1 资本化占比(%)", INT_SERIES["26H1"]["cap_ratio_pct"], D("39.16"), D("0.02"))
check_eq("FY25 含资本化综合债务成本(%)", INT_SERIES["FY25"]["eff_cost_pct"], D("2.26"), D("0.05"))
check_eq("26H1 年化综合债务成本(%)", INT_SERIES["26H1"]["eff_cost_pct"], D("2.43"), D("0.05"))

# 2.3 2029-2030 改扩建全面转固后“利息费用化悬崖”情景矩阵
# 并表工程总投 442.56 亿（广惠 305.20亿 @ 51% + 广珠东 137.36亿 @ 100%全资，含政府代建部分；扣除广珠东已到账政府补助约9.88亿及26H1前已发生债务后测算稳态新增债务）
# 按资本金35%/债务65%理论顶格项目债规模：广惠 305.20*0.65 = 198.38亿；广珠东净企业侧按127.48亿*0.65 = 82.86亿（或全口径137.36*0.65=89.28亿），取 281.24 亿 ~ 287.66 亿转固停止资本化增量债；另计及目前已借在账约50亿在建债，净增量约235亿
CLIFF_DEBT_SCENARIOS = []
# 总项目债按 260 亿（扣政府代建与已有基数净稳态） vs 287.66 亿（442.56*65%全额转固）
for label, gh_debt_yi, gzd_debt_yi in [
    ("扣政府补助后净项目债(广惠198.4+广珠东82.9=281.2亿)", D("198.38"), D("82.86")),
    ("概算全额65%项目债(广惠198.4+广珠东89.3=287.7亿)", D("198.38"), D("89.28")),
]:
    row = {"scenario": label, "rates": []}
    for rate in [D("0.018"), D("0.022"), D("0.025"), D("0.0294")]:
        gross_int_yi = (gh_debt_yi + gzd_debt_yi) * rate
        # 税盾25%，归母股比：广惠 51%，广珠东全资后 100%
        attr_after_tax_yi = (gh_debt_yi * rate * D("0.51") + gzd_debt_yi * rate * D("1.00")) * D("0.75")
        # 对比 26H1 年化费用化利息 1.59 亿（税后归母约 0.85-1.0 亿）及 26H1 年化资本化利息 1.03 亿
        row["rates"].append({
            "rate_pct": rf(rate * D("100"), 2),
            "gross_annual_int_yi": rf(gross_int_yi, 2),
            "attr_after_tax_int_yi": rf(attr_after_tax_yi, 2),
        })
    CLIFF_DEBT_SCENARIOS.append(row)

check_eq("2.5%利率下442.56亿全额项目债税前年化利息(亿元)", D("287.66") * D("0.025"), D("7.19"), D("0.02"))
check_eq("2.5%利率下归母税后年化利息负担(亿元)", (D("198.38") * D("0.51") + D("89.28")) * D("0.025") * D("0.75"), D("3.57"), D("0.02"))

# ==============================================================================
# 模块 3：广东省交通集团财务有限公司专项审计（红线、双轨利差、26Q1脉冲与监管）
# ==============================================================================
FIN_CO_LIMIT_DEP = D("3500000000.00")
FIN_CO_LIMIT_LOAN_OLD = D("6000000000.00")
FIN_CO_LIMIT_LOAN_NEW = D("7000000000.00")  # 2026-11 续签议案提升至 70 亿

# 3.1 存贷款与双轨利息核验（收付实现制 来自专项审核报告 vs 权责发生制 来自年报附注）
FIN_CO_TX = {
    "FY24": dict(
        dep_beg_incl_int=D("2678148207.34"),
        dep_end_incl_int=D("2790781035.35"),
        dep_end_prin=D("2761828656.71"),  # 24AR p.127 存放财务公司款项本金
        dep_in=D("13198507183.08"),
        dep_out=D("13085874355.07"),
        dep_int_cash_received=D("16099543.98"),   # 2024 专项审核
        dep_int_accrual=D("28914447.25"),         # 24AR p.181
        loan_beg=D("406329174.99"),
        loan_end=D("852608361.15"),
        loan_int_cash_paid=D("17012984.75"),      # 2024 专项审核
        loan_int_exp_accrual=D("11415261.10"),    # 24AR p.181
        loan_int_cap_accrual=D("5597723.65"),     # 24AR p.182
    ),
    "FY25": dict(
        dep_beg_incl_int=D("2790781035.35"),
        dep_end_incl_int=D("3043619530.43"),
        dep_end_prin=D("2992067907.37"),  # 25AR p.117
        dep_in=D("12208947506.22"),
        dep_out=D("11956109011.14"),
        dep_int_cash_received=D("22143511.42"),   # 2025 专项审核（仓外核查）
        dep_int_accrual=D("44742755.84"),         # 25AR p.169
        loan_beg=D("852608361.15"),
        loan_end=D("893626358.13"),
        loan_int_cash_paid=D("16608941.64"),      # 2025 专项审核（仓外核查）
        loan_int_exp_accrual=D("10488063.60"),    # 25AR p.169
        loan_int_cap_accrual=D("8761042.09"),     # 25AR p.170
    ),
    "26H1": dict(
        dep_beg_incl_int=D("3043619530.43"),
        dep_end_incl_int=D("3515811100.00"),      # 26H1 p.22/128: 351,581.11万元
        dep_end_prin=D("3457938565.49"),          # 26H1 p.76: 345,793.85万元
        dep_accrued_int_end=D("57872600.00"),     # 26H1 p.22/128: 5,787.26万元
        dep_in=D("7388528700.00"),
        dep_out=D("6916337100.00"),
        dep_int_accrual=D("72101251.81"),         # 26H1 p.124（含26Q1广惠定期集中结息）
        loan_beg=D("893626358.13"),
        loan_end=D("1390881600.00"),              # 26H1 p.23/128: 139,088.16万元
        loan_int_exp_accrual=D("8453176.35"),     # 26H1 p.124
        loan_int_cap_accrual=D("6004227.46"),     # 26H1 p.124
    ),
}

# 校验专项审核流水期初+增加-减少=期末，且 FY24 贷款实付=权责费用+资本化（零误差！）
check_eq("FY24 财务公司存款流水闭合", FIN_CO_TX["FY24"]["dep_beg_incl_int"] + FIN_CO_TX["FY24"]["dep_in"] - FIN_CO_TX["FY24"]["dep_out"], FIN_CO_TX["FY24"]["dep_end_incl_int"], D("1.00"))
check_eq("FY25 财务公司存款流水闭合", FIN_CO_TX["FY25"]["dep_beg_incl_int"] + FIN_CO_TX["FY25"]["dep_in"] - FIN_CO_TX["FY25"]["dep_out"], FIN_CO_TX["FY25"]["dep_end_incl_int"], D("1.00"))
check_eq("FY24 财务公司贷款实付=权责(费用+资本化)", FIN_CO_TX["FY24"]["loan_int_exp_accrual"] + FIN_CO_TX["FY24"]["loan_int_cap_accrual"], FIN_CO_TX["FY24"]["loan_int_cash_paid"], D("1.00"))
check_eq("26H1 财务公司存款含息=本金+暂估息", FIN_CO_TX["26H1"]["dep_end_prin"] + FIN_CO_TX["26H1"]["dep_accrued_int_end"], FIN_CO_TX["26H1"]["dep_end_incl_int"], D("1000.00"))

for k, f in FIN_CO_TX.items():
    avg_dep = (f["dep_beg_incl_int"] + f["dep_end_incl_int"]) / D("2")
    avg_loan = (f["loan_beg"] + f["loan_end"]) / D("2")
    ann = D("2") if k == "26H1" else D("1")
    f["avg_dep_yi"] = rf(avg_dep / YI, 2)
    f["avg_loan_yi"] = rf(avg_loan / YI, 2)
    f["dep_yield_accrual_pct"] = rf(f["dep_int_accrual"] * ann / avg_dep * D("100"), 2)
    if "dep_int_cash_received" in f:
        f["dep_yield_cash_pct"] = rf(f["dep_int_cash_received"] / avg_dep * D("100"), 2)
    loan_tot_accrual = f["loan_int_exp_accrual"] + f["loan_int_cap_accrual"]
    f["loan_cost_accrual_pct"] = rf(loan_tot_accrual * ann / avg_loan * D("100"), 2)
    f["cap_ratio_to_35yi_prin_pct"] = rf(f["dep_end_prin"] / FIN_CO_LIMIT_DEP * D("100"), 2)
    f["cap_ratio_to_35yi_incl_int_pct"] = rf(f["dep_end_incl_int"] / FIN_CO_LIMIT_DEP * D("100"), 2)

check_eq("26H1 财务公司存款本金占35亿上限(%)", D(str(FIN_CO_TX["26H1"]["cap_ratio_to_35yi_prin_pct"])), D("98.80"), D("0.01"))
check_eq("26H1 财务公司存款含息占35亿上限(%)", D(str(FIN_CO_TX["26H1"]["cap_ratio_to_35yi_incl_int_pct"])), D("100.45"), D("0.01"))
check_true("26H1 含暂估利息已突破35亿上限", FIN_CO_TX["26H1"]["dep_end_incl_int"] > FIN_CO_LIMIT_DEP, "超1581.11万元")

# 26Q1/Q2/Q3 单季利息收入拆桥（验证 26Q1 一次性结息脉冲）
INT_INC_26Q1 = D("66306372.63")
INT_INC_26H1 = D("75917760.85")
INT_INC_9M26 = D("86220988.21")
INT_INC_26Q2 = INT_INC_26H1 - INT_INC_26Q1
INT_INC_26Q3 = INT_INC_9M26 - INT_INC_26H1
check_eq("26Q2 单季利息收入(万元)", INT_INC_26Q2 / WAN, D("961.14"), D("0.05"))
check_eq("26Q3 单季利息收入(万元)", INT_INC_26Q3 / WAN, D("1030.32"), D("0.05"))
check_eq("26Q1 占26H1合并利息收入(%)", INT_INC_26Q1 / INT_INC_26H1 * D("100"), D("87.34"), D("0.05"))

# 财务公司贷款半年增速 & 相对 26MTN001 (1.65%) 利差
FIN_CO_LOAN_H1_GROWTH = (FIN_CO_TX["26H1"]["loan_end"] / FIN_CO_TX["26H1"]["loan_beg"] - D("1")) * D("100")
check_eq("26H1 向财务公司借款半年增幅(%)", FIN_CO_LOAN_H1_GROWTH, D("55.64"), D("0.05"))
FIN_CO_LOAN_RATE_26H1 = D(str(FIN_CO_TX["26H1"]["loan_cost_accrual_pct"]))
SPREAD_VS_MTN_BPS = (FIN_CO_LOAN_RATE_26H1 - D("1.65")) * D("100")
check_true("财务公司26H1年化贷款利率显著高于1.65%中票", SPREAD_VS_MTN_BPS > D("50"), f"+{SPREAD_VS_MTN_BPS} bps")

# 财务公司监管指标纵向对比（24YE vs 26H1）
FIN_CO_SHARE_DEP_24YE = D("276182.87") / D("2522081.07") * D("100")
FIN_CO_SHARE_DEP_26H1 = D("345793.86") / D("2836201.07") * D("100")
check_eq("粤高速存款占财务公司总吸收存款 24YE(%)", FIN_CO_SHARE_DEP_24YE, D("10.95"), D("0.02"))
check_eq("粤高速存款占财务公司总吸收存款 26H1(%)", FIN_CO_SHARE_DEP_26H1, D("12.19"), D("0.02"))

# 集团“高存低贷（宽现金+重借债）”年化负利差漏损（按26H1日均资金66.86亿*资金收益率 vs 108亿负债*2.43%局部匹配）
# 按26H1 34.58亿财务公司存款若与13.91亿财务公司借款内部对冲，或全集团维持约50亿非必需闲置冗余资金的净利差摩擦（按0.80%~1.20%净利差测算）
NEG_CARRY_30YI = D("30.00") * (D("0.0243") - D("0.0130"))  # 约0.34亿/年
NEG_CARRY_50YI = D("50.00") * (D("0.0243") - D("0.0130"))  # 约0.57亿/年

# ==============================================================================
# 模块 4：双重提前延长折旧审计（预估 vs 年报审定）与回拨压测
# ==============================================================================
# 4.1 广惠三座互通立交（2025-02-01 起延至 2054-08，11个月）
GH_EST_ANN_DEP_CUT = D("54780000.00")
GH_EST_ANN_ATTR = D("20950000.00")
GH_AR_DEP_CUT_11M = D("57204626.27")     # 25AR p.116 审定
GH_AR_TAX_ADD_11M = D("14304091.07")
GH_AR_NCI_ADD_11M = D("21021262.25")
GH_AR_ATTR_ADD_11M = D("21879272.95")    # 勾稽: (5720.46 - 1430.41) * 0.51 = 2187.93万!
check_eq("25AR 广惠会计估计变更归母+少数=税后净利", GH_AR_ATTR_ADD_11M + GH_AR_NCI_ADD_11M, GH_AR_DEP_CUT_11M - GH_AR_TAX_ADD_11M, D("1.00"))

GH_AR_DEP_CUT_12M = GH_AR_DEP_CUT_11M * D("12") / D("11")
GH_AR_ATTR_ADD_12M = GH_AR_ATTR_ADD_11M * D("12") / D("11")

# 4.2 广珠东 14.77 km 预转固及旧路延至 2052-12-31（2024-09 起，4个月）
GZD_AR_DEP_CUT_4M = D("6541409.40")      # 24AR p.60, 127
GZD_AR_TAX_ADD_4M = D("1321125.89")
GZD_AR_NCI_ADD_4M = D("1305070.88")
GZD_AR_ATTR_ADD_4M = D("3915212.63")
check_eq("24AR 广珠东估计变更归母+少数=税后净利", GZD_AR_ATTR_ADD_4M + GZD_AR_NCI_ADD_4M, GZD_AR_DEP_CUT_4M - GZD_AR_TAX_ADD_4M, D("1.00"))

GZD_AR_DEP_CUT_12M = GZD_AR_DEP_CUT_4M * D("3")
GZD_AR_ATTR_ADD_12M_75 = GZD_AR_ATTR_ADD_4M * D("3")
GZD_AR_ATTR_ADD_12M_100 = (GZD_AR_ATTR_ADD_4M + GZD_AR_NCI_ADD_4M) * D("3")  # 广珠东全资后归母100%

COMBINED_EST_DEP_CUT_12M = GH_AR_DEP_CUT_12M + GZD_AR_DEP_CUT_12M
COMBINED_EST_ATTR_12M_OLD = GH_AR_ATTR_ADD_12M + GZD_AR_ATTR_ADD_12M_75
COMBINED_EST_ATTR_12M_NEW = GH_AR_ATTR_ADD_12M + GZD_AR_ATTR_ADD_12M_100
check_eq("双重折旧变更合计年化减折旧(万元)", COMBINED_EST_DEP_CUT_12M / WAN, D("8202.93"), D("1.00"))
check_eq("双重折旧变更年化增厚归母(全资广珠东后, 万元)", COMBINED_EST_ATTR_12M_NEW / WAN, D("3952.91"), D("0.05"))
check_eq("占TTM扣非归母(%)", COMBINED_EST_ATTR_12M_NEW / TTM_NONGAAP * D("100"), D("2.57"), D("0.05"))

# 4.3 广惠/广珠东“延寿批文不及预期”折旧回拨压测（按剩余年限压缩倍数近似）
# 广惠三座立交：2025-02 时原按2029-08(4.5年)提折旧，延至2054-08(29.5年)，故年度折旧由约7,124万降至1,149万（年报实际减折旧6,240.5万）
# 若未来最终批复仅延长至 2049-08（24.5年）或 2044-08（19.5年），剩余折旧额将按剩余期压缩反跳；另若 2027-08/2029-08 过渡期未获批被迫补提，冲击更大
CLAWBACK_SCENARIOS = []
# 广惠立交原剩余4.5年总折旧池估算 = 6,531万 * (12/11) * 4.5 ≈ 3.206亿；按29.5年摊仅0.109亿/年（年报实际仅提~0.088亿/年）
# 加广珠东旧路（26H1账面净值17.56亿，延至2052-12为26.5年，平均年折旧约0.66亿 vs 若缩短至2042-12为16.5年则年折旧1.06亿，+0.40亿/年）
GZD_NBV_26H1 = D("1756000000.00")
for label, gh_end_yr, gzd_end_yr in [
    ("情景1｜批复缩水5年（广惠2049 / 广珠东2047）", D("2049.67"), D("2048.00")),
    ("情景2｜批复缩水10年（广惠2044 / 广珠东2042）", D("2044.67"), D("2043.00")),
    ("情景3｜极端未延寿回拨原期（广惠2029 / 广珠东2030）", D("2029.67"), D("2030.58")),
]:
    # 相对基线（2026.5基准：广惠2054.67即28.17年；广珠东2053.00即26.5年）
    gh_ratio = (D("2054.67") - D("2026.50")) / (gh_end_yr - D("2026.50"))
    gh_extra_dep = D("11490000.00") * (gh_ratio - D("1"))
    gzd_ratio = (D("2053.00") - D("2026.50")) / (gzd_end_yr - D("2026.50"))
    gzd_extra_dep = (GZD_NBV_26H1 / D("26.50")) * (gzd_ratio - D("1"))
    tot_extra_dep = gh_extra_dep + gzd_extra_dep
    attr_hit = (gh_extra_dep * D("0.51") + gzd_extra_dep * D("1.00")) * D("0.75")
    CLAWBACK_SCENARIOS.append({
        "scenario": label,
        "gh_extra_dep_wan": rf(gh_extra_dep / WAN, 0),
        "gzd_extra_dep_wan": rf(gzd_extra_dep / WAN, 0),
        "total_extra_dep_yi": rf(tot_extra_dep / YI, 2),
        "attr_np_hit_yi": rf(-attr_hit / YI, 2),
        "pct_of_ttm_nongaap": rf(-attr_hit / TTM_NONGAAP * D("100"), 1),
    })

# ==============================================================================
# 模块 5：母公司单体现金流拆壳、26H2 急跌桥与 2027-2029 分红可持续性 4×4 矩阵
# ==============================================================================
# 5.1 母公司单体现金池收支拆解（FY24 / FY25 / 26H1）
DIV_FY23_PAID = D("1143670950.92")
DIV_FY24_PAID = D("1093491603.90")
DIV_FY25_PAID = D("1262846900.10")

PARENT_CF = {
    "FY24": dict(
        ocf=D("1032782461.62"),
        inv_in=D("1021995400.00"),  # 分红收现10.2092 + 处置0.0107
        capex=D("260396069.30"),
        inv_pay=D("186350000.00"),
        div_int_paid=D("1357397095.53"),  # 含23年度分红11.4367亿 -> 实付利息约2.1373亿
        lease_other=D("12058626.61"),
        borrow=D("10955084.00"),
        repay=D("922119384.00"),
        other_fin_in=D("40092886.12"),
        net_cce_chg=D("-637083340.03"),
        end_cce=D("1825805227.48"),
    ),
    "FY25": dict(
        ocf=D("1114604684.33"),
        inv_in=D("1308888331.58"),  # 分红收现13.0885 + 处置0.0003
        capex=D("136365868.37"),
        inv_pay=D("1118575000.00"),  # 广珠6.1688 + 广惠4.4625 + 粤肇等0.5545
        other_inv_out=D("726068.90"),  # 25AR p.84 支付其他与投资活动有关的现金（归还投标保证金等）
        div_int_paid=D("1253343662.71"),  # 含24年度分红10.9349亿 -> 实付利息约1.5985亿
        lease_other=D("11547193.39"),
        borrow=D("3235700000.00"),
        repay=D("2124231668.48"),
        other_fin_in=D("0"),
        net_cce_chg=D("1014812398.25"),
        end_cce=D("2840617625.73"),
    ),
    "26H1": dict(
        ocf=D("678418425.81"),
        inv_in=D("286133027.07"),   # 分红收现2.8573 + 处置0.0040
        capex=D("49720229.26"),
        inv_pay=D("557101800.00"),  # 广惠资本金注资5.5710亿
        div_int_paid=D("87887608.78"),  # H1未派股利，纯实付利息8,789万
        lease_other=D("5727171.87"),
        borrow=D("0"),
        repay=D("193810184.24"),
        other_fin_in=D("0"),
        net_cce_chg=D("70304458.73"),
        end_cce=D("2910922084.46"),
    ),
}

for yr, p in PARENT_CF.items():
    p["inflow_pool"] = p["ocf"] + p["inv_in"]
    p["outflow_non_debt"] = p["capex"] + p["inv_pay"] + p.get("other_inv_out", D("0")) + p["div_int_paid"] + p["lease_other"]
    p["organic_surplus"] = p["inflow_pool"] - p["outflow_non_debt"]
    p["net_debt_raised"] = p["borrow"] - p["repay"] + p["other_fin_in"]
    # 核验现金恒等式（FY24含-458.8万汇兑损益，FY25含+40.88万汇兑损益）
    fx = D("-4587996.33") if yr == "FY24" else (D("408844.19") if yr == "FY25" else D("0"))
    check_eq(f"母公司 {yr} 现金流恒等式", p["organic_surplus"] + p["net_debt_raised"] + fx, p["net_cce_chg"], D("1.00"))

check_eq("母公司 FY24 有机盈余(亿元)", PARENT_CF["FY24"]["organic_surplus"] / YI, D("2.39"), D("0.01"))
check_eq("母公司 FY25 有机盈余已转负(亿元)", PARENT_CF["FY25"]["organic_surplus"] / YI, D("-0.97"), D("0.01"))
check_eq("母公司 FY25 净增借款(亿元)", PARENT_CF["FY25"]["net_debt_raised"] / YI, D("11.11"), D("0.01"))
check_true("母公司 26H1 若扣应付12.63亿股利后实际盈余约-10亿", (PARENT_CF["26H1"]["organic_surplus"] - DIV_FY25_PAID) / YI < D("-9.5"), "")

# 5.2 母公司 26H1 未分配利润覆盖年限（排除会计账面约束）
PARENT_UNDIST_26H1 = BS_SHELL["26H1"]["parent_undist"]  # 53.65 亿（注：已于6月18日股东会批准计提12.63亿应付股利！）
# 校验：25YE母公司未分配利润 60.70亿 + 26H1母公司净利 5.58亿 - 25年度分红 12.63亿 = 53.65亿！（0误差）
check_eq("母公司 26H1 未分配利润已扣完FY25分红", BS_SHELL["25YE"]["parent_undist"] + D("557922620.14") - DIV_FY25_PAID, PARENT_UNDIST_26H1, D("1.00"))
check_true("母公司可分配利润覆盖超4.5年TTM派息", PARENT_UNDIST_26H1 / (TTM_NONGAAP * D("0.70")) > D("4.5"), f"{r(PARENT_UNDIST_26H1 / (TTM_NONGAAP * D('0.70')), 2)}x")

# 5.3 26H2 母公司现金桥接测算（解释为何 2026-12 急批 13 亿短融并首融 4 亿中票）
# 26H1期末母公司CCE = 29.11亿；26H2大额流出：8月实付FY25分红 12.63亿 + 11-12月收购14.37亿（若未发4亿中票前全现金压力，发4亿中票后现金出10.37亿）+ H2广惠注资代理 ~5.5亿 + H2实付利息 ~0.9亿；
# 26H2正常流入：佛开H2 OCF ~5.5亿 + 下半年子公司/联营分红上缴（光大未收到? 26H1已收2.86亿，其余联营/广惠在H1或H2，H2估算约4~6亿，含广珠段8.26*0.75部分已于H1或25年结算）
# 从 25AR 母公司全年分红收现13.09亿 - 25H1 5.29亿 = 25H2 实收 7.80亿作代理；26H2按保守7.0亿计（不含再融资）
BRIDGE_26H2 = {
    "beg_parent_cce_26h1": D("29.11"),
    "h2_parent_ocf_est": D("5.00"),
    "h2_parent_div_in_est": D("6.50"),
    "h2_fy25_div_paid": D("-12.63"),
    "h2_acq_gross_out": D("-14.37"),
    "h2_gh_inject_est": D("-5.50"),
    "h2_int_capex_est": D("-1.40"),
    "mtn_26_001_in": D("4.00"),
}
PRE_FIN_END_26YE = (
    BRIDGE_26H2["beg_parent_cce_26h1"] + BRIDGE_26H2["h2_parent_ocf_est"]
    + BRIDGE_26H2["h2_parent_div_in_est"] + BRIDGE_26H2["h2_fy25_div_paid"]
    + BRIDGE_26H2["h2_acq_gross_out"] + BRIDGE_26H2["h2_gh_inject_est"] + BRIDGE_26H2["h2_int_capex_est"]
)
POST_MTN_END_26YE = PRE_FIN_END_26YE + BRIDGE_26H2["mtn_26_001_in"]
check_eq("26H2 发债前母公司期末现金估算(亿元)", PRE_FIN_END_26YE, D("6.71"), D("0.01"))
check_eq("26H2 发4亿MTN后母公司期末现金估算(亿元)", POST_MTN_END_26YE, D("10.71"), D("0.01"))

# 5.4 2027E-2029E（3年建设主峰期）母公司年度现金池平衡与四档派息率（70%/55%/50%/40%）4×4 矩阵
# 母公司稳态年造血池分析：
#   佛开单体OCF ~11.0亿 + 广惠分红上缴(年均~5.2亿*0.51≈2.6-5.0亿，取归母分红约5.0亿) + 广珠东100%分红/上缴(施工期扣除自身借款付息后可上缴0~3亿，或留存建改扩建) + 参股分红上缴(~1.8亿)
#   总母公司年流入池（OCF + 分红上缴）区间测试：18亿（重施工留存） / 21亿（基准） / 24亿（常规） / 27亿（子公司高归集）
# 母公司年硬性非分红支出：
#   母公司年 Capex (~1.0亿) + 母公司现有债年实付息 (~1.8-2.5亿，随增债走高取均值2.2亿) + 对广惠/广珠东/粤肇资本金年均注资
#   注：广惠总出资54.48亿，已投约10亿(25年4.46+26H1 5.57)，剩余约44.45亿分3.5年年均~12.7亿；广珠东剩余未实缴资本金10.11亿+粤肇1.95亿；合计年均注资~15~22亿！
#   因此“母公司非分红固定扣减（Capex+母公司利息+租赁+年均资本金注资）”测试4档：14亿 / 18亿 / 22亿 / 26亿
# 母公司派息基数：按 TTM 扣非 15.39 亿（及收购增厚后约 16.7 亿，此处先用保守锚 16.00 亿测算各档派息额）：
#   70% = 11.20 亿/年；55% = 8.80 亿/年；50% = 8.00 亿/年；40% = 6.40 亿/年
#   注意：70% vs 50% 每年仅差 3.20 亿（3年合计仅 9.60 亿）！
DIV_BASE_27_29 = D("16.00")
PAYOUT_TIERS = [
    ("70%", D("0.70")),
    ("55%", D("0.55")),
    ("50%", D("0.50")),
    ("40%", D("0.40")),
]
PARENT_IN_POOLS = [D("18.0"), D("21.0"), D("24.0"), D("27.0")]
PARENT_OUT_EX_DIV = [D("14.0"), D("18.0"), D("22.0"), D("26.0")]

MATRIX_PARENT_POOL = []
for pin in PARENT_IN_POOLS:
    row = []
    for pout in PARENT_OUT_EX_DIV:
        surplus_pre_div = pin - pout
        cell = {
            "parent_in_yi": rf(pin, 1),
            "parent_out_ex_div_yi": rf(pout, 1),
            "surplus_pre_div_yi": rf(surplus_pre_div, 2),
            "tiers": {},
        }
        for label, ratio in PAYOUT_TIERS:
            div_amt = DIV_BASE_27_29 * ratio
            annual_gap = div_amt - surplus_pre_div  # >0 表示年度母公司需新增举债额
            cum_3y_debt = annual_gap * D("3")
            # 并表端备考净债（按26-12备考67.89亿起点，加母公司3年分红+注资所对应的合并净债增幅；
            # 注：由于母公司向并表子公司注资在合并层不增加合并净债，合并净债3年增幅主要取决于合并层面 Capex 洪峰，此处记录母公司单体需借债净额及 44亿债券额度覆盖度）
            cell["tiers"][label] = {
                "div_annual_yi": rf(div_amt, 2),
                "annual_debt_need_yi": rf(annual_gap, 2),
                "cum_3y_debt_need_yi": rf(cum_3y_debt, 2),
            }
        row.append(cell)
    MATRIX_PARENT_POOL.append(row)

# 校验 70% vs 50% 3年省现仅 9.60 亿元
SAVE_70_TO_50_3Y = (D("0.70") - D("0.50")) * DIV_BASE_27_29 * D("3")
check_eq("70%降息至50%三年合计仅省现金(亿元)", SAVE_70_TO_50_3Y, D("9.60"), D("0.01"))
# 校验基准格（流入21亿、非分红流出18亿、70%派息）：年缺口 8.20亿、3年累借 24.60亿 < 44亿剩余低息债券额度！
check_eq("基准格(入21/出18)70%派息3年母公司累借(亿元)", D(str(MATRIX_PARENT_POOL[1][1]["tiers"]["70%"]["cum_3y_debt_need_yi"])), D("24.60"), D("0.01"))
check_true("基准格3年母公司累借低于44亿低息债弹药", D("24.60") < BOND_AMMO_REMAIN / YI, "24.60亿 < 44.00亿")

# 5.5 合并口径“净负债 / EBITDA”安全边界（联动立项矩阵 B 净负债轨迹）
# 26-12备考净负债67.89亿 / FY25运营EBITDA 36.85亿 = 1.84x；若3年后合并净债升至 197亿（60亿Capex）或 257亿（80亿Capex，立项矩阵B基准），
# 对应净负债/EBITDA（按扩建中及通车前静态EBITDA ~37亿，以及通车后~48亿）测算：
ND_EBITDA_PF2612 = NET_DEBT_PF_2612 / FY25_EBITDA_OP
ND_EBITDA_257_STATIC = D("257.17") / D("36.85")
ND_EBITDA_257_POST = D("257.17") / D("48.00")
check_eq("26-12 备考净负债/运营EBITDA(x)", ND_EBITDA_PF2612, D("1.84"), D("0.02"))
check_eq("高峰期257亿净负债/静态EBITDA(x)", ND_EBITDA_257_STATIC, D("6.98"), D("0.05"))
check_eq("通车后257亿净负债/扩容EBITDA(x)", ND_EBITDA_257_POST, D("5.36"), D("0.05"))

# ==============================================================================
# 模块 6：FY26 派息自然回落、三年分红核误及 A/B 股各档股息率矩阵
# ==============================================================================
# 6.1 纠偏 2025 年度利润分配预案公告中“三年累计分红 49.97 亿”笔误
DIV_3Y_TRUE = DIV_FY25_PAID + DIV_FY24_PAID + DIV_FY23_PAID
ATTR_3Y_SUM = FY25_ATTR + D("1562122219.95") + D("1633811033.68")
check_eq("FY23-FY25真实三年累计现金分红(亿元)", DIV_3Y_TRUE / YI, D("35.00"), D("0.01"))
check_eq("FY23-FY25三年累计归母净利(亿元, 即公告误填值)", ATTR_3Y_SUM / YI, D("49.97"), D("0.01"))
check_eq("FY23-FY25三年平均归母净利(亿元)", ATTR_3Y_SUM / D("3") / YI, D("16.66"), D("0.01"))
check_true("公司实际三年分红率(70.0%)远超章程30%底线", DIV_3Y_TRUE / ATTR_3Y_SUM > D("0.69"), f"{r(DIV_3Y_TRUE/ATTR_3Y_SUM*D('100'), 2)}%")

# 6.2 FY26E 天然派息回落情景（剔除广佛冲回+2.7833亿）
# 情景一：按 TTM 扣非 15.39 亿（未含广珠东12月并表增量）× 70%
# 情景二：按 FY25 扣非 15.23 亿 + 微增至 15.50 亿 × 70%
# 情景三：若维持绝对额不降（0.604元 = 12.63亿），需将派息率抬高至 ~82%！
FY26_DIV_SCENARIOS = []
for name, np_yi, payout in [
    ("FY25 实际基数（含广佛冲回）", D("18.0134"), D("0.7011")),
    ("FY26E 保守（TTM扣非 15.39亿 × 70%）", D("15.3913"), D("0.70")),
    ("FY26E 中性（15.60亿 × 70%）", D("15.6000"), D("0.70")),
    ("FY26E 若硬保0.604元不降（反推派息率）", D("15.3913"), DIV_FY25_PAID / TTM_NONGAAP),
    ("FY27E-29E 若启动重大支出降息至 55%（16.0亿锚）", D("16.0000"), D("0.55")),
    ("FY27E-29E 若降息至 50%（16.0亿锚）", D("16.0000"), D("0.50")),
    ("FY27E-29E 若触及章程成熟+大支出底线 40%（16.0亿锚）", D("16.0000"), D("0.40")),
]:
    total_div = np_yi * YI * payout
    dps_cny = total_div / TOTAL_SHARES
    y_a_tax0 = dps_cny / A_PRICE * D("100")
    y_a_tax10 = y_a_tax0 * D("0.90")
    y_b_spot_tax0 = dps_cny / B_PRICE_CNY * D("100")
    y_b_actual_fx_tax0 = (dps_cny / B_DIV_FX_FY25) / B_PRICE_HKD * D("100")
    y_b_spot_tax10 = y_b_spot_tax0 * D("0.90")
    FY26_DIV_SCENARIOS.append({
        "scenario": name,
        "np_yi": rf(np_yi, 2),
        "payout_pct": rf(payout * D("100"), 2),
        "total_div_yi": rf(total_div / YI, 2),
        "dps_cny": rf(dps_cny, 4),
        "dps_chg_vs_fy25_pct": rf((dps_cny / D("0.604") - D("1")) * D("100"), 2),
        "yield_a_tax0_pct": rf(y_a_tax0, 2),
        "yield_a_tax10_pct": rf(y_a_tax10, 2),
        "yield_b_spot_tax0_pct": rf(y_b_spot_tax0, 2),
        "yield_b_fx8695_tax0_pct": rf(y_b_actual_fx_tax0, 2),
        "yield_b_spot_tax10_pct": rf(y_b_spot_tax10, 2),
    })

check_eq("TTM扣非70%每股派息(元)", D(str(FY26_DIV_SCENARIOS[1]["dps_cny"])), D("0.5153"), D("0.001"))
check_eq("TTM扣非70%较FY25派息回落(%)", D(str(FY26_DIV_SCENARIOS[1]["dps_chg_vs_fy25_pct"])), D("-14.69"), D("0.10"))
check_eq("TTM扣非70% A股息率(%)", D(str(FY26_DIV_SCENARIOS[1]["yield_a_tax0_pct"])), D("3.58"), D("0.01"))
check_eq("TTM扣非70% B股现汇息率(%)", D(str(FY26_DIV_SCENARIOS[1]["yield_b_spot_tax0_pct"])), D("6.34"), D("0.01"))
check_eq("若降息至40% A股息率(%)", D(str(FY26_DIV_SCENARIOS[6]["yield_a_tax0_pct"])), D("2.12"), D("0.02"))
check_eq("若降息至40% B股现汇息率(%)", D(str(FY26_DIV_SCENARIOS[6]["yield_b_spot_tax0_pct"])), D("3.77"), D("0.02"))

# ==============================================================================
# 汇总输出与断言校验
# ==============================================================================
out = {
    "meta": {
        "benchmark_date": "2026-12-28",
        "chapter": "Chapter 3 - Balance Sheet, Finance Co., Depreciation & Dividend Sustainability",
        "total_checks": len(checks_passed) + len(checks_failed),
        "passed_checks": len(checks_passed),
        "failed_checks_count": len(checks_failed),
    },
    "module1_bs_shell_yi": {
        k: {
            "consol_cash_yi": rf(d["consol_cash"] / YI, 2),
            "parent_cash_yi": rf(d["parent_cash"] / YI, 2),
            "sub_cash_yi": rf(d["sub_cash"] / YI, 2),
            "parent_cash_share_pct": rf(d["parent_cash_share_pct"], 2),
            "consol_debt_reg_yi": rf(d["consol_debt_reg"] / YI, 2),
            "parent_debt_reg_yi": rf(d["parent_debt_reg"] / YI, 2),
            "sub_debt_reg_yi": rf(d["sub_debt_reg"] / YI, 2),
            "parent_debt_share_pct": rf(d["parent_debt_share_pct"], 2),
            "consol_net_debt_reg_yi": rf(d["consol_net_debt_reg"] / YI, 2),
            "parent_net_debt_reg_yi": rf(d["parent_net_debt_reg"] / YI, 2),
            "sub_net_debt_reg_yi": rf(d["sub_net_debt_reg"] / YI, 2),
            "parent_nd_share_pct": rf(d["parent_nd_share_pct"], 2),
            "parent_undist_yi": rf(d["parent_undist"] / YI, 2),
            "commit_capex_yi": rf(d["commit_capex"] / YI, 2),
        }
        for k, d in BS_SHELL.items()
    },
    "module1_subs_26h1_yi": {
        name: {
            "assets_yi": rf(s["assets"] / YI, 2),
            "ca_yi": rf(s["ca"] / YI, 2),
            "cl_yi": rf(s["cl"] / YI, 2),
            "ncl_yi": rf(s["ncl"] / YI, 2),
            "net_ca_yi": rf((s["ca"] - s["cl"]) / YI, 2),
            "net_assets_yi": rf(s["net_assets"] / YI, 2),
            "nci_div_decl_fy25_yi": rf(s["nci_div_decl_fy25"] / YI, 2),
            "nci_div_decl_26h1_yi": rf(s["nci_div_decl_26h1"] / YI, 2),
        }
        for name, s in SUBS_26H1.items()
    },
    "module2_debt_and_interest_cliff": {
        "short_share_26h1_pct": rf(SHORT_SHARE_26H1, 2),
        "short_share_26q3_pct": rf(SHORT_SHARE_26Q3, 2),
        "bond_ammo_remain_yi": rf(BOND_AMMO_REMAIN / YI, 2),
        "int_series": {
            k: {
                "exp_yi": rf(v["exp"] / YI, 4),
                "cap_yi": rf(v["cap"] / YI, 4),
                "total_int_yi": rf(v["total_int"] / YI, 4),
                "cap_ratio_pct": rf(v["cap_ratio_pct"], 2),
                "eff_cost_pct": rf(v["eff_cost_pct"], 2) if "eff_cost_pct" in v else None,
            }
            for k, v in INT_SERIES.items()
        },
        "cliff_scenarios": CLIFF_DEBT_SCENARIOS,
    },
    "module3_finance_co_audit": {
        "tx_summary": {
            k: {
                "dep_end_prin_yi": rf(v["dep_end_prin"] / YI, 2),
                "dep_end_incl_int_yi": rf(v["dep_end_incl_int"] / YI, 2),
                "avg_dep_yi": v["avg_dep_yi"],
                "dep_int_accrual_wan": rf(v["dep_int_accrual"] / WAN, 2),
                "dep_int_cash_wan": rf(v["dep_int_cash_received"] / WAN, 2) if "dep_int_cash_received" in v else None,
                "dep_yield_accrual_pct": v["dep_yield_accrual_pct"],
                "dep_yield_cash_pct": v.get("dep_yield_cash_pct"),
                "loan_end_yi": rf(v["loan_end"] / YI, 2),
                "avg_loan_yi": v["avg_loan_yi"],
                "loan_int_tot_accrual_wan": rf((v["loan_int_exp_accrual"] + v["loan_int_cap_accrual"]) / WAN, 2),
                "loan_cost_accrual_pct": v["loan_cost_accrual_pct"],
                "cap_ratio_prin_pct": v["cap_ratio_to_35yi_prin_pct"],
                "cap_ratio_incl_int_pct": v["cap_ratio_to_35yi_incl_int_pct"],
            }
            for k, v in FIN_CO_TX.items()
        },
        "q_int_income_26_wan": {
            "26Q1": rf(INT_INC_26Q1 / WAN, 2),
            "26Q2": rf(INT_INC_26Q2 / WAN, 2),
            "26Q3": rf(INT_INC_26Q3 / WAN, 2),
        },
        "neg_carry_friction_yi": {"at_30yi_idle": rf(NEG_CARRY_30YI, 2), "at_50yi_idle": rf(NEG_CARRY_50YI, 2)},
        "fin_co_reg_metrics": {
            "2024YE": {"assets_yi": 283.37, "reg_cap_yi": 20.0, "car_pct": 16.39, "inv_ratio_pct": 59.47, "ygs_dep_share_pct": rf(FIN_CO_SHARE_DEP_24YE, 2), "ygs_loan_share_pct": 5.47},
            "2026H1": {"assets_yi": 327.49, "reg_cap_yi": 30.0, "car_pct": 20.27, "inv_ratio_pct": 49.04, "ygs_dep_share_pct": rf(FIN_CO_SHARE_DEP_26H1, 2)},
        },
    },
    "module4_depreciation_audit": {
        "gh_est_ann_dep_cut_wan": rf(GH_EST_ANN_DEP_CUT / WAN, 2),
        "gh_est_ann_attr_wan": rf(GH_EST_ANN_ATTR / WAN, 2),
        "gh_ar_11m_dep_cut_wan": rf(GH_AR_DEP_CUT_11M / WAN, 2),
        "gh_ar_11m_attr_wan": rf(GH_AR_ATTR_ADD_11M / WAN, 2),
        "gh_ar_12m_dep_cut_wan": rf(GH_AR_DEP_CUT_12M / WAN, 2),
        "gh_ar_12m_attr_wan": rf(GH_AR_ATTR_ADD_12M / WAN, 2),
        "gzd_ar_4m_dep_cut_wan": rf(GZD_AR_DEP_CUT_4M / WAN, 2),
        "gzd_ar_4m_attr_wan": rf(GZD_AR_ATTR_ADD_4M / WAN, 2),
        "gzd_ar_12m_dep_cut_wan": rf(GZD_AR_DEP_CUT_12M / WAN, 2),
        "gzd_ar_12m_attr_100_wan": rf(GZD_AR_ATTR_ADD_12M_100 / WAN, 2),
        "combined_12m_dep_cut_wan": rf(COMBINED_EST_DEP_CUT_12M / WAN, 2),
        "combined_12m_attr_new_wan": rf(COMBINED_EST_ATTR_12M_NEW / WAN, 2),
        "clawback_scenarios": CLAWBACK_SCENARIOS,
    },
    "module5_parent_pool_and_dividend_matrix": {
        "parent_cf_yi": {
            yr: {
                "ocf_yi": rf(p["ocf"] / YI, 2),
                "inv_in_yi": rf(p["inv_in"] / YI, 2),
                "inflow_pool_yi": rf(p["inflow_pool"] / YI, 2),
                "capex_yi": rf(p["capex"] / YI, 2),
                "inv_pay_yi": rf(p["inv_pay"] / YI, 2),
                "div_int_paid_yi": rf(p["div_int_paid"] / YI, 2),
                "organic_surplus_yi": rf(p["organic_surplus"] / YI, 2),
                "net_debt_raised_yi": rf(p["net_debt_raised"] / YI, 2),
                "end_cce_yi": rf(p["end_cce"] / YI, 2),
            }
            for yr, p in PARENT_CF.items()
        },
        "bridge_26h2_yi": {k: rf(v, 2) for k, v in BRIDGE_26H2.items()} | {
            "pre_fin_end_26ye_yi": rf(PRE_FIN_END_26YE, 2),
            "post_mtn_end_26ye_yi": rf(POST_MTN_END_26YE, 2),
        },
        "matrix_parent_pool_4x4": MATRIX_PARENT_POOL,
        "nd_ebitda_anchors": {
            "pf_2612_x": rf(ND_EBITDA_PF2612, 2),
            "peak_257_static_x": rf(ND_EBITDA_257_STATIC, 2),
            "peak_257_post_x": rf(ND_EBITDA_257_POST, 2),
        },
    },
    "module6_dividend_reset_and_yields": {
        "div_3y_true_yi": rf(DIV_3Y_TRUE / YI, 2),
        "attr_3y_sum_yi": rf(ATTR_3Y_SUM / YI, 2),
        "scenarios": FY26_DIV_SCENARIOS,
    },
    "failed_checks": checks_failed,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"=== 粤高速第 3 章 28位 Decimal 复算校验结果 ===")
print(f"通过: {len(checks_passed)} 项 | 失败: {len(checks_failed)} 项")
if checks_failed:
    for item in checks_failed:
        print("FAIL:", item)
    raise SystemExit(1)
print(f"已输出结构化校验底账: {OUT_JSON}")
