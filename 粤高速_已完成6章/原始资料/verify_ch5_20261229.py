# -*- coding: utf-8 -*-
"""
粤高速（000429.SZ / 200429.SZ）第 5 章复算与勾稽脚本
主题：广东国资治理、红利低波 ETF 抱团筹码与财务公司 30.97% B 股反对票审计
基准日期：2026-12-28 同步收盘（A 14.41 元 / B 9.50 港元 = 8.123165 元，HKD/CNY = 0.85507）
精度标准：28 位 Decimal 精确计算，0 失败断言核验，严格咬合立项/第1-4章锚点
依赖：纯 Python 标准库
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "粤高速_第五章治理ETF筹码与财务公司投票复算_20261229.json"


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


# ==============================================================================
# 零、冻结基准锚（与立项及第1-4章完全一致）
# ==============================================================================
px_a = D("14.41")
px_b_hkd = D("9.50")
hkd_cny = D("0.85507")
px_b_cny = px_b_hkd * hkd_cny  # 8.123165
ab_prem_pct = (px_a / px_b_cny - D("1")) * D("100")
check_eq("A/B溢价率(%)", ab_prem_pct, D("77.39"), D("0.01"))

total_shares = D("2090806126")
a_shares = D("1742056126")
b_shares = D("348750000")
check_eq("A+B总股本恒等", a_shares + b_shares, total_shares, D("0"))

# 2026年日均成交额（复用第2/4章已核底账）
a_avg_amt_wan = D("10629.32")
b_avg_amt_hkd_wan = D("560.44")
b_avg_amt_cny_wan = D("479.22")
ab_liq_ratio = a_avg_amt_wan / b_avg_amt_cny_wan
check_eq("2026年A/B日均成交倍差", ab_liq_ratio, D("22.18"), D("0.02"))

# 折算2026-12-28股价下的A股日均成交股数（万股）
a_avg_vol_wan_at_spot = a_avg_amt_wan / px_a  # 737.635 万股/日
a_avg_amt_yi = a_avg_amt_wan / D("10000")  # 1.062932 亿元/日

# ==============================================================================
# 模块一：股本锁仓、双国资与真实自由流通盘拆解（2026Q3 最新截面）
# ==============================================================================
# 省交通集团及其一致行动人（2026Q3）
gd_jt_a_26q3 = D("513500770")  # 26Q3较26H1(513,485,480)微增+15,290股（限售股同步+15,290）
gd_jt_a_rest_26q3 = D("410121028")
gd_jt_a_unrest = D("103379742")
check_eq("省交通集团26Q3有限售+无限售=总数", gd_jt_a_rest_26q3 + gd_jt_a_unrest, gd_jt_a_26q3, D("0"))

gd_gljs_a = D("466325020")  # 广东省公路建设有限公司（无限售）
gd_gs_a = D("52937491")  # 广东省高速公路有限公司
gd_gs_a_rest = D("19582228")
gd_gs_a_unrest = D("33355263")
check_eq("省高速26Q3有限售+无限售=总数", gd_gs_a_rest + gd_gs_a_unrest, gd_gs_a, D("0"))

xinyue_b = D("13201086")  # 新粤有限公司（B股无限售）

ctrl_a_shares = gd_jt_a_26q3 + gd_gljs_a + gd_gs_a  # 1,032,763,281
ctrl_total_shares = ctrl_a_shares + xinyue_b  # 1,045,964,367
ctrl_a_pct_tot = ctrl_a_shares / total_shares * D("100")
ctrl_tot_pct = ctrl_total_shares / total_shares * D("100")
check_eq("省交通集团A股占总股本(%)", ctrl_a_pct_tot, D("49.40"), D("0.01"))
check_eq("省交通集团含新粤B股实际表决权(%)", ctrl_tot_pct, D("50.03"), D("0.01"))

# 二股东山东通汇资本
sdth_a = D("202429927")
sdth_pct = sdth_a / total_shares * D("100")
check_eq("山东通汇占总股本(%)", sdth_pct, D("9.68"), D("0.01"))

# 两大战略国资锁仓
dual_soe_tot = ctrl_total_shares + sdth_a  # 1,248,394,294
dual_soe_pct = dual_soe_tot / total_shares * D("100")
dual_soe_a = ctrl_a_shares + sdth_a  # 1,235,193,208
dual_soe_a_pct = dual_soe_a / a_shares * D("100")

# 其余历史未解禁限售股（26H1有限售总438,726,220 = 410,105,738 + 19,582,228 + 2,130,510其余国有法人 + 6,907,744其他内资）
other_rest_a = D("438726220") - D("410105738") - D("19582228")  # 9,038,254
check_eq("其他历史限售股(其余国有法人+其他内资)", other_rest_a, D("9038254"), D("0"))
a_rest_total_26q3_est = gd_jt_a_rest_26q3 + gd_gs_a_rest + other_rest_a  # 438,741,510

# 真实公众自由流通盘（剔除省交通系、山东通汇、其余历史限售股）
a_public_float = a_shares - dual_soe_a - other_rest_a  # 497,824,664 股
b_public_float = b_shares - xinyue_b  # 335,548,914 股（与第2章一致）
tot_public_float = a_public_float + b_public_float  # 833,373,578 股

check_eq("B股真实公众自由流通盘(股)", b_public_float, D("335548914"), D("0"))
check_eq("A股真实公众自由流通盘占A股(%)", a_public_float / a_shares * D("100"), D("28.58"), D("0.01"))
check_eq("A股真实公众自由流通盘占总股本(%)", a_public_float / total_shares * D("100"), D("23.81"), D("0.01"))

a_public_float_mcap_yi = a_public_float * px_a / D("100000000")  # 71.7365 亿元
b_public_float_mcap_hkd_yi = b_public_float * px_b_hkd / D("100000000")  # 31.8771 亿港元
b_public_float_mcap_cny_yi = b_public_float * px_b_cny / D("100000000")  # 27.2572 亿元
check_eq("B股公众自由流通市值(亿港元)", b_public_float_mcap_hkd_yi, D("31.88"), D("0.01"))
check_eq("B股公众自由流通市值(亿元人民币)", b_public_float_mcap_cny_yi, D("27.26"), D("0.01"))

# 26Q3前十大非战略机构筹码锁仓（含26Q1/26H1演进）
htbr_25 = D("36631729")
htbr_26q1 = D("42564029")
htbr_26h1 = D("49907329")
htbr_26q3 = D("45741229")

efd_25_est = D("17807747") - D("11223300")  # 26H1报变动+11,223,300股 -> 期初6,584,447股
efd_26h1 = D("17807747")
efd_26q3 = D("17803947")

cpic_24 = D("37812274")
cpic_25 = D("37812274")
cpic_26q1 = D("38312274")
cpic_26q3 = D("38312274")

zszq_25 = D("12759087")
zszq_26q3 = D("20809787")
dfzq_25 = D("16353348")
dfzq_26q3 = D("16354248")
hkscc_23 = D("32996515")
hkscc_24 = D("15632849")
hkscc_26q1 = D("13001793")
hkscc_26q3 = D("15435151")

etf_pair_26q3 = htbr_26q3 + efd_26q3  # 63,545,176 股
etf_plus_cpic_26q3 = etf_pair_26q3 + cpic_26q3  # 101,857,450 股
top10_inst_a_26q3 = etf_plus_cpic_26q3 + zszq_26q3 + dfzq_26q3 + hkscc_26q3  # 154,456,636 股

etf_pair_pct_tot = etf_pair_26q3 / total_shares * D("100")
etf_pair_pct_afloat = etf_pair_26q3 / a_public_float * D("100")
etf_cpic_pct_afloat = etf_plus_cpic_26q3 / a_public_float * D("100")
top10_inst_pct_afloat = top10_inst_a_26q3 / a_public_float * D("100")

check_eq("两只红利低波ETF占总股本(%)", etf_pair_pct_tot, D("3.04"), D("0.01"))
check_eq("两只红利低波ETF占A股真实自由流通盘(%)", etf_pair_pct_afloat, D("12.76"), D("0.02"))
check_eq("两只ETF+太保占A股真实自由流通盘(%)", etf_cpic_pct_afloat, D("20.46"), D("0.02"))
check_eq("前十大活跃机构合计占A股自由流通盘(%)", top10_inst_pct_afloat, D("31.03"), D("0.02"))

# 股东户数演变
holders = {
    "2022YE": 47593,
    "2023YE": 48738,
    "2024YE": 53703,
    "2025YE": 57026,
    "2026Q1": 53905,
    "2026H1": 49286,
    "2026Q3": 62157,
}
holders_26q3_vs_26h1_pct = (D(holders["2026Q3"]) / D(holders["2026H1"]) - D("1")) * D("100")
check_eq("26Q3股东户数环比增幅(%)", holders_26q3_vs_26h1_pct, D("26.11"), D("0.01"))

module1_ownership = {
    "total_shares": int(total_shares),
    "a_shares": int(a_shares),
    "b_shares": int(b_shares),
    "gd_jt_a_26q3": int(gd_jt_a_26q3),
    "gd_gljs_a": int(gd_gljs_a),
    "gd_gs_a": int(gd_gs_a),
    "ctrl_a_shares": int(ctrl_a_shares),
    "xinyue_b_shares": int(xinyue_b),
    "ctrl_total_shares": int(ctrl_total_shares),
    "ctrl_total_pct": rf(ctrl_tot_pct, 4),
    "sdth_a_shares": int(sdth_a),
    "sdth_pct": rf(sdth_pct, 4),
    "dual_soe_total_pct": rf(dual_soe_pct, 4),
    "dual_soe_a_pct": rf(dual_soe_a_pct, 4),
    "other_rest_a": int(other_rest_a),
    "a_public_float": int(a_public_float),
    "a_public_float_pct_of_a": rf(a_public_float / a_shares * D("100"), 2),
    "a_public_float_pct_of_tot": rf(a_public_float / total_shares * D("100"), 2),
    "a_public_float_mcap_yi": rf(a_public_float_mcap_yi, 2),
    "b_public_float": int(b_public_float),
    "b_public_float_mcap_hkd_yi": rf(b_public_float_mcap_hkd_yi, 2),
    "b_public_float_mcap_cny_yi": rf(b_public_float_mcap_cny_yi, 2),
    "etf_pair_26q3_shares": int(etf_pair_26q3),
    "etf_pair_mcap_yi": rf(etf_pair_26q3 * px_a / D("100000000"), 2),
    "etf_pair_pct_tot": rf(etf_pair_pct_tot, 2),
    "etf_pair_pct_afloat": rf(etf_pair_pct_afloat, 2),
    "etf_plus_cpic_26q3_shares": int(etf_plus_cpic_26q3),
    "etf_cpic_pct_afloat": rf(etf_cpic_pct_afloat, 2),
    "top10_inst_a_26q3_shares": int(top10_inst_a_26q3),
    "top10_inst_pct_afloat": rf(top10_inst_pct_afloat, 2),
    "holders_series": holders,
    "holders_26q3_vs_26h1_pct": rf(holders_26q3_vs_26h1_pct, 2),
}

# ==============================================================================
# 模块二：2026-11-28 股东会分层投票破案 + 2017–2026 六轮财务公司议案纵向审计
# ==============================================================================
# 2026-11-28 第二次临时股东会出席情况
egm2_tot_att = D("1312808065")
egm2_a_att = D("1288703798")
egm2_b_att = D("24104267")
check_eq("26-11-28出席A+B=总体", egm2_a_att + egm2_b_att, egm2_tot_att, D("0"))

# 议案1：收购广珠段25%+粤肇25%（14.37亿元，非关联交易）
p1_tot_for, p1_tot_ag, p1_tot_ab = D("1312772965"), D("25700"), D("9400")
p1_a_for, p1_a_ag, p1_a_ab = D("1288670598"), D("23800"), D("9400")
p1_b_for, p1_b_ag, p1_b_ab = D("24102367"), D("1900"), D("0")
p1_sm_for, p1_sm_ag, p1_sm_ab = D("130516304"), D("25700"), D("9400")
p1_sm_tot = p1_sm_for + p1_sm_ag + p1_sm_ab  # 130,551,404
check_eq("议案1A+B=总体", p1_a_for + p1_b_for, p1_tot_for, D("0"))

# 议案2：续签财务公司《金融服务协议》（存款35亿/信贷70亿，关联交易）
p2_tot_for, p2_tot_ag, p2_tot_ab = D("267064668"), D("12967972"), D("11200")
p2_a_for, p2_a_ag, p2_a_ab = D("250425799"), D("5502574"), D("11200")
p2_b_for, p2_b_ag, p2_b_ab = D("16638869"), D("7465398"), D("0")
p2_sm_for, p2_sm_ag, p2_sm_ab = D("64634741"), D("12967972"), D("11200")

p2_tot_valid = p2_tot_for + p2_tot_ag + p2_tot_ab  # 280,043,840
p2_a_valid = p2_a_for + p2_a_ag + p2_a_ab  # 255,939,573
p2_b_valid = p2_b_for + p2_b_ag + p2_b_ab  # 24,104,267
p2_sm_valid = p2_sm_for + p2_sm_ag + p2_sm_ab  # 77,613,913

check_eq("议案2A+B=总体有效票", p2_a_valid + p2_b_valid, p2_tot_valid, D("0"))
check_eq("议案2B股有效票=B股出席票(B股回避为0)", p2_b_valid, egm2_b_att, D("0"))

# 精准到单股数学破案！
recusal_a_shares = egm2_a_att - p2_a_valid  # 1,032,764,225
recusal_diff_vs_ctrl_a = recusal_a_shares - ctrl_a_shares  # +944股
sm_diff_p1_vs_p2 = p1_sm_tot - p2_sm_valid  # 52,937,491 股（精确等于广东省高速公路有限公司持股！）
non_sm_p2_valid = p2_tot_valid - p2_sm_valid  # 202,429,927 股（精确等于山东通汇资本持股！）
non_sm_p2_for = p2_tot_for - p2_sm_for  # 202,429,927 股（山东通汇100%投赞成！）

check_eq("议案1与议案2中小股数差=省高速持股(52,937,491)", sm_diff_p1_vs_p2, gd_gs_a, D("0"))
check_eq("议案2总有效票-中小有效票=山东通汇(202,429,927)", non_sm_p2_valid, sdth_a, D("0"))
check_eq("议案2总赞成票-中小赞成票=山东通汇100%赞成", non_sm_p2_for, sdth_a, D("0"))
check_eq("A股回避票1,032,764,225与控股A股差仅944股", recusal_diff_vs_ctrl_a, D("944"), D("0"))

# 拆出纯A股中小股东（剔除山东通汇）
p2_a_pure_sm_valid = p2_a_valid - sdth_a  # 53,509,646
p2_a_pure_sm_for = p2_a_for - sdth_a  # 47,995,872
check_eq("A股纯中小+B股=披露中小股东总数", p2_a_pure_sm_valid + p2_b_valid, p2_sm_valid, D("0"))

p2_a_pure_sm_ag_pct = p2_a_ag / p2_a_pure_sm_valid * D("100")  # 10.2833%
p2_b_ag_pct = p2_b_ag / p2_b_valid * D("100")  # 30.9713%
p2_sm_ag_pct = p2_sm_ag / p2_sm_valid * D("100")  # 16.7083%
sdth_share_of_p2_valid = sdth_a / p2_tot_valid * D("100")  # 72.2851%
sdth_share_of_p2_for = sdth_a / p2_tot_for * D("100")  # 75.7981%

# 议案1纯A股中小反对率（对比倍数）
p1_a_pure_sm_valid = p1_a_valid = p1_sm_tot - p1_b_for - p1_b_ag  # 106,447,137 (含省高速52.94M，纯A股中小于p1=sm_tot - B = 106,447,137)
p1_a_sm_ag_pct = p1_a_ag / p1_a_pure_sm_valid * D("100")  # 0.0224%
p1_b_ag_pct = p1_b_ag / egm2_b_att * D("100")  # 0.0079%
a_opp_jump_x = p2_a_pure_sm_ag_pct / p1_a_sm_ag_pct
b_opp_jump_x = p2_b_ag_pct / p1_b_ag_pct

check_eq("议案2 A股纯中小反对率(%)", p2_a_pure_sm_ag_pct, D("10.28"), D("0.01"))
check_eq("议案2 B股反对率(%)", p2_b_ag_pct, D("30.97"), D("0.01"))
check_eq("议案2 中小整体反对率(%)", p2_sm_ag_pct, D("16.71"), D("0.01"))
check_eq("山东通汇占议案2非关联有效票(%)", sdth_share_of_p2_valid, D("72.29"), D("0.01"))

# B股新粤有限公司(13,201,086股)出席与否边界检验
b_ex_xinyue_att = egm2_b_att - xinyue_b  # 10,903,181
b_opp_if_xinyue_voted_for = p2_b_ag / b_ex_xinyue_att * D("100")  # 68.47%
check_eq("边界情景B_假设新粤出席投赞成则独立B股反对率(%)", b_opp_if_xinyue_voted_for, D("68.47"), D("0.01"))

# 2017–2026 六轮财务公司关联交易投票纵向比较
fin_rounds = [
    {
        "date": "2017-12-05",
        "event": "首签协议",
        "dep_cap_yi": 10,
        "loan_cap_yi": 20,
        "tot_for": 347435051, "tot_ag": 28917523, "tot_ab": 0,
        "a_for": 334400595, "a_ag": 90000, "a_ab": 0,
        "b_for": 13034456, "b_ag": 28827523, "b_ab": 0,
        "sm_for": None, "sm_ag": None, "sm_ab": None,
        "shandong_shares": 202429149,  # 2017年山高持有约2.024亿股（按总股本9.68%），未单列中小
        "note": "未披露中小表决栏；按A股出席减回避推算非关联A股反对率0.027%"
    },
    {
        "date": "2020-11-26",
        "event": "第一次续签",
        "dep_cap_yi": 10,
        "loan_cap_yi": 20,
        "tot_for": 326782715, "tot_ag": 24968833, "tot_ab": 0,
        "a_for": 304483229, "a_ag": 26000, "a_ab": 0,
        "b_for": 22299486, "b_ag": 24942833, "b_ab": 0,
        "sm_for": None, "sm_ag": None, "sm_ab": None,
        "shandong_shares": 202429149,
        "note": "未披露中小表决栏；B股出席4,724万股中反对52.80%"
    },
    {
        "date": "2021-02-04",
        "event": "补充协议(广惠并表)",
        "dep_cap_yi": 30,
        "loan_cap_yi": 40,
        "tot_for": 319845074, "tot_ag": 20261648, "tot_ab": 0,
        "a_for": 304522129, "a_ag": 48100, "a_ab": 0,
        "b_for": 15322945, "b_ag": 20213548, "b_ab": 0,
        "sm_for": 117415925, "sm_ag": 20261648, "sm_ab": 0,
        "shandong_shares": 202429149,
        "note": "存贷限额由10/20亿提至30/40亿；中小反对14.72%，B股反对56.88%"
    },
    {
        "date": "2023-12-06",
        "event": "第二次续签",
        "dep_cap_yi": 30,
        "loan_cap_yi": 60,
        "tot_for": 312309238, "tot_ag": 19546495, "tot_ab": 1100,
        "a_for": 294743481, "a_ag": 3566293, "a_ab": 1100,
        "b_for": 17565757, "b_ag": 15980202, "b_ab": 0,
        "sm_for": 101165393, "sm_ag": 19546495, "sm_ab": 1100,
        "shandong_shares": 211143845,
        "note": "存款利率由上浮20%/30%改基准+20BP；A股纯中小反对跃升至4.09%（356.6万/8,717万）"
    },
    {
        "date": "2024-12-13",
        "event": "补充协议(存款提至35亿)",
        "dep_cap_yi": 35,
        "loan_cap_yi": 60,
        "tot_for": 223513717, "tot_ag": 20108606, "tot_ab": 144841,
        "a_for": 207900744, "a_ag": 11377718, "a_ab": 52341,
        "b_for": 15612973, "b_ag": 8730888, "b_ab": 92500,
        "sm_for": 21083790, "sm_ag": 20108606, "sm_ab": 144841,
        "shandong_shares": 202429927,
        "note": "单议题临时股东会！山高投资投赞成票占总有效83.07%；A股纯中小反对高达67.32%，整体中小反对48.65%差点翻盘"
    },
    {
        "date": "2026-11-28",
        "event": "第三次续签",
        "dep_cap_yi": 35,
        "loan_cap_yi": 70,
        "tot_for": 267064668, "tot_ag": 12967972, "tot_ab": 11200,
        "a_for": 250425799, "a_ag": 5502574, "a_ab": 11200,
        "b_for": 16638869, "b_ag": 7465398, "b_ab": 0,
        "sm_for": 64634741, "sm_ag": 12967972, "sm_ab": 11200,
        "shandong_shares": 202429927,
        "note": "删去+20BP及融资成本承诺；与广珠东收购捆绑召开致A股出席增加，纯中小反对10.28%，B股反对30.97%"
    },
]

fin_rounds_computed = []
for row in fin_rounds:
    tot_v = D(row["tot_for"] + row["tot_ag"] + row["tot_ab"])
    a_v = D(row["a_for"] + row["a_ag"] + row["a_ab"])
    b_v = D(row["b_for"] + row["b_ag"] + row["b_ab"])
    tot_ag_pct = D(row["tot_ag"]) / tot_v * D("100")
    b_ag_pct = D(row["b_ag"]) / b_v * D("100")
    a_nonrel_ag_pct = D(row["a_ag"]) / a_v * D("100")
    if row["sm_for"] is not None:
        sm_v = D(row["sm_for"] + row["sm_ag"] + row["sm_ab"])
        sm_ag_pct = D(row["sm_ag"]) / sm_v * D("100")
        pure_a_sm_v = sm_v - b_v
        pure_a_sm_ag_pct = D(row["a_ag"]) / pure_a_sm_v * D("100")
        shandong_in_valid = (tot_v - sm_v)
    else:
        sm_ag_pct = None
        pure_a_sm_v = a_v - D(row["shandong_shares"])
        pure_a_sm_ag_pct = D(row["a_ag"]) / pure_a_sm_v * D("100")
        shandong_in_valid = D(row["shandong_shares"])
    fin_rounds_computed.append({
        "date": row["date"],
        "event": row["event"],
        "dep_cap_yi": row["dep_cap_yi"],
        "loan_cap_yi": row["loan_cap_yi"],
        "tot_valid": int(tot_v),
        "a_valid": int(a_v),
        "b_valid": int(b_v),
        "tot_ag_pct": rf(tot_ag_pct, 2),
        "a_nonrel_ag_pct": rf(a_nonrel_ag_pct, 3),
        "a_pure_sm_ag_pct": rf(pure_a_sm_ag_pct, 2),
        "b_ag_pct": rf(b_ag_pct, 2),
        "sm_ag_pct": rf(sm_ag_pct, 2) if sm_ag_pct is not None else None,
        "shandong_share_of_valid_pct": rf(shandong_in_valid / tot_v * D("100"), 2),
        "note": row["note"],
    })

# 验证2024-12-13和2023-12-06关键数
check_eq("2024-12-13中小反对率(%)", D(str(fin_rounds_computed[4]["sm_ag_pct"])), D("48.65"), D("0.01"))
check_eq("2024-12-13 A股纯中小反对率(%)", D(str(fin_rounds_computed[4]["a_pure_sm_ag_pct"])), D("67.32"), D("0.02"))
check_eq("2024-12-13 B股反对率(%)", D(str(fin_rounds_computed[4]["b_ag_pct"])), D("35.73"), D("0.01"))
check_eq("2023-12-06 B股反对率(%)", D(str(fin_rounds_computed[3]["b_ag_pct"])), D("47.64"), D("0.01"))
check_eq("2017-12-05 B股反对率(%)", D(str(fin_rounds_computed[0]["b_ag_pct"])), D("68.86"), D("0.01"))

# 2026-10-10 第十一届董事会换届B股对独董投票分化
# 出席 B股 24,327,428
egm1_b_att = D("24327428")
egm1_b_non_ind_votes = D("23110990")
egm1_b_ind_local_votes = D("23101190")  # 尤德卫/张仁寿/刘衡
egm1_b_ind_nat_votes = D("24141073")  # 虞明远 (陆振波 24,140,873)
egm1_b_ind_diff = egm1_b_ind_nat_votes - egm1_b_ind_local_votes  # 1,039,883 股
check_eq("26-10-10 B股对部委与本地独董差额(股)", egm1_b_ind_diff, D("1039883"), D("0"))
check_eq("虞明远B股得票率(%)", egm1_b_ind_nat_votes / egm1_b_att * D("100"), D("99.2340"), D("0.001"))
check_eq("本地三独董B股得票率(%)", egm1_b_ind_local_votes / egm1_b_att * D("100"), D("94.9594"), D("0.001"))

module2_voting = {
    "egm2_20261128": {
        "tot_att": int(egm2_tot_att),
        "a_att": int(egm2_a_att),
        "b_att": int(egm2_b_att),
        "p1_a_sm_ag_pct": rf(p1_a_sm_ag_pct, 4),
        "p1_b_ag_pct": rf(p1_b_ag_pct, 4),
        "p2_recusal_a_shares": int(recusal_a_shares),
        "p2_recusal_diff_vs_26q3_ctrl_a": int(recusal_diff_vs_ctrl_a),
        "p2_b_recusal_shares": 0,
        "p2_a_pure_sm_valid": int(p2_a_pure_sm_valid),
        "p2_a_pure_sm_for": int(p2_a_pure_sm_for),
        "p2_a_pure_sm_ag": int(p2_a_ag),
        "p2_a_pure_sm_ag_pct": rf(p2_a_pure_sm_ag_pct, 2),
        "p2_b_ag_pct": rf(p2_b_ag_pct, 2),
        "p2_sm_ag_pct": rf(p2_sm_ag_pct, 2),
        "a_opp_jump_multiple_p2_vs_p1": rf(a_opp_jump_x, 1),
        "b_opp_jump_multiple_p2_vs_p1": rf(b_opp_jump_x, 1),
        "sdth_share_of_p2_valid_pct": rf(sdth_share_of_p2_valid, 2),
        "sdth_share_of_p2_for_pct": rf(sdth_share_of_p2_for, 2),
        "b_opp_boundary_if_xinyue_voted_for_pct": rf(b_opp_if_xinyue_voted_for, 2),
    },
    "finance_co_6rounds": fin_rounds_computed,
    "egm1_20261010_b_ind_diff": {
        "b_att": int(egm1_b_att),
        "local_ind_votes": int(egm1_b_ind_local_votes),
        "national_ind_votes_yu": int(egm1_b_ind_nat_votes),
        "diff_shares": int(egm1_b_ind_diff),
        "diff_pct": rf(egm1_b_ind_diff / egm1_b_att * D("100"), 2),
    },
}

# ==============================================================================
# 模块三：山东高速系（山高投资 -> 山东通汇 9.68%）持股演变与定价账
# ==============================================================================
sd_22 = D("211069245")
sd_23 = D("211143845")
sd_24_cut = D("8713918")
sd_24 = D("202429927")
check_eq("山高投资2024减持闭环", sd_23 - sd_24_cut, sd_24, D("0"))

sdth_xfer_px = D("12.03")
sdth_xfer_total_yuan = D("2435232021.81")
check_eq("山东通汇受让总价=202,429,927*12.03", sd_24 * sdth_xfer_px, sdth_xfer_total_yuan, D("0.01"))

# 2026-12-28 账面浮盈（不含2025年度分红0.604元/股，若含则另列）
sdth_spot_mv_yi = sd_24 * px_a / D("100000000")
sdth_cost_yi = sdth_xfer_total_yuan / D("100000000")
sdth_gain_ex_div_yi = sdth_spot_mv_yi - sdth_cost_yi
sdth_gain_ex_div_pct = (px_a / sdth_xfer_px - D("1")) * D("100")
sdth_fy25_div_yi = sd_24 * D("0.604") / D("100000000")
sdth_gain_incl_div_pct = (px_a + D("0.604") - sdth_xfer_px) / sdth_xfer_px * D("100")

check_eq("山东通汇浮盈(不含分红,%)", sdth_gain_ex_div_pct, D("19.78"), D("0.01"))
check_eq("山东通汇含FY25分红浮盈(%)", sdth_gain_incl_div_pct, D("24.80"), D("0.01"))

module3_shandong = {
    "sd_2022_shares": int(sd_22),
    "sd_2023_shares": int(sd_23),
    "sd_2024_net_sell_shares": int(sd_24_cut),
    "sd_2024_to_2026q3_shares": int(sd_24),
    "xfer_price_cny": float(sdth_xfer_px),
    "xfer_total_yi": rf(sdth_cost_yi, 4),
    "spot_mv_261228_yi": rf(sdth_spot_mv_yi, 2),
    "gain_ex_div_yi": rf(sdth_gain_ex_div_yi, 2),
    "gain_ex_div_pct": rf(sdth_gain_ex_div_pct, 2),
    "fy25_div_received_yi": rf(sdth_fy25_div_yi, 2),
    "gain_incl_fy25_div_pct": rf(sdth_gain_incl_div_pct, 2),
    "lockup_start": "2025-12-23",
    "lockup_end": "2026-06-23",
}

# ==============================================================================
# 模块四：董监高薪酬激励、员工成本与第十一届董事会权力结构
# ==============================================================================
# 薪酬（万元）
exec_pay_22 = D("703.39")
exec_pay_23 = D("718.92")
exec_pay_24 = D("686.83")
exec_pay_25 = D("526.82")  # 25AR p.40 董监高税前合计 (关键管理人员报酬附注为528.66万，差异1.84万系统计口径)
attr_np_25 = D("180134")  # 18.0134亿元 = 180,134万元
nongaap_np_25 = D("152300")

exec_pay_pct_attr_25 = exec_pay_25 / attr_np_25 * D("100")
exec_pay_pct_nongaap_25 = exec_pay_25 / nongaap_np_25 * D("100")
check_eq("FY25董监高薪酬占归母净利(%)", exec_pay_pct_attr_25, D("0.292"), D("0.002"))

# 员工总数与全员薪酬总额（元）
emp_23, wage_23 = D("3006"), D("530232863.49")
emp_24, wage_24 = D("2994"), D("536090979.92")
emp_25, wage_25 = D("3029"), D("551609205.03")
per_emp_23_wan = wage_23 / emp_23 / D("10000")
per_emp_24_wan = wage_24 / emp_24 / D("10000")
per_emp_25_wan = wage_25 / emp_25 / D("10000")
check_eq("FY25人均人工总成本(万元)", per_emp_25_wan, D("18.21"), D("0.01"))

# 15名董事构成（第十一届）
board_total = 15
board_gd_exec_shareholder = 8  # 苗德山、程锐、陆明、朱其俊（高管/内部）+ 钟南恩、邬贵军、姚学昌、曾志军（省交通集团/省公路建设/省高速）
board_worker = 1  # 左江（亦为副总经理，省交通集团内部体系成长）
board_shandong = 1  # 王璟蕾（山东通汇副总经理）
board_ind = 5  # 尤德卫、张仁寿、刘衡（广东本地3）+ 虞明远、陆振波（部委/江苏2）
check_eq("第十一届董事会15席加总", D(board_gd_exec_shareholder + board_worker + board_shandong + board_ind), D(board_total), D("0"))

# 关联方在建/营业成本采购（2024 & 2025）
baoli_capex_24 = D("49340.31")  # 万元
baoli_capex_25 = D("34408.18")
rpt_capex_tot_24 = D("53393.24")
rpt_capex_tot_25 = D("42471.50")
baoli_share_rpt_capex_25 = baoli_capex_25 / rpt_capex_tot_25 * D("100")
check_eq("2025保利长大占关联在建工程采购(%)", baoli_share_rpt_capex_25, D("81.01"), D("0.02"))

module4_gov_pay = {
    "exec_pay_wan": {"FY22": 703.39, "FY23": 718.92, "FY24": 686.83, "FY25": 526.82},
    "exec_pay_25_pct_attr_np": rf(exec_pay_pct_attr_25, 3),
    "exec_pay_25_pct_nongaap_np": rf(exec_pay_pct_nongaap_25, 3),
    "emp_total": {"FY23": 3006, "FY24": 2994, "FY25": 3029},
    "emp_parent_vs_sub_25": {"parent": 109, "subs": 2920},
    "per_emp_cost_wan": {"FY23": rf(per_emp_23_wan, 2), "FY24": rf(per_emp_24_wan, 2), "FY25": rf(per_emp_25_wan, 2)},
    "board_15_seats": {
        "gd_system_inside_and_shareholder": board_gd_exec_shareholder,
        "worker_director_exec": board_worker,
        "shandong_tonghui": board_shandong,
        "independent_directors": board_ind,
        "ind_local_gd": 3,
        "ind_external_ministry_or_js": 2,
    },
    "baoli_changda_capex_share_25_pct": rf(baoli_share_rpt_capex_25, 2),
}

# ==============================================================================
# 模块五：中证红利低波指数 (H30269) 3 年滚动股息率与被动调仓/险资抛压矩阵
# ==============================================================================
# 历史已宣派 DPS（元/股）
dps_23 = D("0.547")
dps_24 = D("0.523")
dps_25 = D("0.604")
avg_dps_23_25 = (dps_23 + dps_24 + dps_25) / D("3")  # 0.558 元
check_eq("23-25三年平均DPS(元)", avg_dps_23_25, D("0.558"), D("0.0001"))

# 基于 TTM 扣非 (15.3913亿 -> 每股 0.73614元) 与 26-12 备考扣非 (16.6852亿 -> 每股 0.79803元) 测算
# 使用第3章基准锚：保守年利 15.3913 亿（FY26E）与 16.00 亿（FY27E，反映广珠东/粤肇全年度增厚但受改扩建施工分流）
eps_26e_anchor = D("15.3913") * D("100000000") / total_shares  # 0.736142 元
eps_27e_anchor = D("16.0000") * D("100000000") / total_shares  # 0.765255 元

payout_opts = [D("0.70"), D("0.60"), D("0.55"), D("0.50")]
price_opts = [D("11.50"), D("13.00"), D("14.41"), D("16.00")]

# 矩阵 A：在 2027-12 调样节点（对应 24/25/26E 三年均值，此处以 26E = eps_26e_anchor * payout）与 2028-12 调样节点（25/26E/27E 三年均值）下的 3 年滚动平均股息率
matrix_a_3y_dy = []
for po in payout_opts:
    dps_26e = eps_26e_anchor * po
    dps_27e = eps_27e_anchor * po
    avg_24_26 = (dps_24 + dps_25 + dps_26e) / D("3")
    avg_25_27 = (dps_25 + dps_26e + dps_27e) / D("3")
    row_obj = {
        "payout_pct": int(po * 100),
        "dps_26e": rf(dps_26e, 4),
        "dps_27e": rf(dps_27e, 4),
        "avg_dps_24_26": rf(avg_24_26, 4),
        "avg_dps_25_27": rf(avg_25_27, 4),
        "cells": [],
    }
    for px in price_opts:
        dy_26_dec = avg_dps_23_25 / px * D("100")
        dy_27_dec = avg_24_26 / px * D("100")
        dy_28_dec = avg_25_27 / px * D("100")
        row_obj["cells"].append({
            "price": float(px),
            "dy_3y_26dec_pct": rf(dy_26_dec, 2),
            "dy_3y_27dec_pct": rf(dy_27_dec, 2),
            "dy_3y_28dec_pct": rf(dy_28_dec, 2),
        })
    matrix_a_3y_dy.append(row_obj)

# 校验几个锚定单元：14.41元 & 70%派息
# 26-12 3y avg dy = 0.558 / 14.41 = 3.87%
# 27-12 3y avg dy (70% -> dps_26e=0.5153) = (0.523+0.604+0.5153)/3 / 14.41 = 0.5474 / 14.41 = 3.80%
# 28-12 3y avg dy (55% -> dps_26e=0.4049, dps_27e=0.4209) = (0.604+0.4049+0.4209)/3 / 14.41 = 0.4766 / 14.41 = 3.31%
check_eq("矩阵A_26-12三年平均股息率@14.41", D(str(matrix_a_3y_dy[0]["cells"][2]["dy_3y_26dec_pct"])), D("3.87"), D("0.01"))
check_eq("矩阵A_27-12三年平均股息率@14.41_70%", D(str(matrix_a_3y_dy[0]["cells"][2]["dy_3y_27dec_pct"])), D("3.80"), D("0.01"))
check_eq("矩阵A_28-12三年平均股息率@14.41_55%", D(str(matrix_a_3y_dy[2]["cells"][2]["dy_3y_28dec_pct"])), D("3.31"), D("0.01"))

# 矩阵 B：被动调仓 & 险资抢跑抛压冲击矩阵（按 2026 日均成交额 1.0629 亿元 / 737.63 万股@14.41元，15% 市场参与率下日可吸纳 ~110.65 万股）
inst_buckets = [
    ("两只前十大红利低波ETF(26Q3实核)", etf_pair_26q3),  # 6,354.52 万股
    ("推算全市场红利低波/红利指数(1.3x)", etf_pair_26q3 * D("1.3")),  # 8,260.87 万股
    ("两只ETF+太保寿险红利型(实核)", etf_plus_cpic_26q3),  # 10,185.75 万股
    ("全指数1.3x+太保+招商/东方自营", etf_pair_26q3 * D("1.3") + cpic_26q3 + zszq_26q3 + dfzq_26q3),  # 15,808.50 万股
]
cut_ratios = [D("0.25"), D("0.50"), D("0.75"), D("1.00")]

matrix_b_flow = []
for b_name, b_sh in inst_buckets:
    b_row = {"bucket": b_name, "base_shares_wan": rf(b_sh / D("10000"), 2), "cells": []}
    for cr in cut_ratios:
        sell_sh = b_sh * cr
        sell_amt_yi = sell_sh * px_a / D("100000000")
        pct_a_float = sell_sh / a_public_float * D("100")
        days_100pct_adt = sell_amt_yi / a_avg_amt_yi
        days_15pct_part = days_100pct_adt / D("0.15")
        b_row["cells"].append({
            "cut_pct": int(cr * 100),
            "sell_shares_wan": rf(sell_sh / D("10000"), 2),
            "sell_amt_yi": rf(sell_amt_yi, 2),
            "pct_of_a_public_float": rf(pct_a_float, 2),
            "equiv_adt_days": rf(days_100pct_adt, 1),
            "digest_days_at_15pct_part": rf(days_15pct_part, 1),
        })
    matrix_b_flow.append(b_row)

# 校验：两只ETF 100% 调出 = 6354.52万股 = 9.16亿元 = 8.6个全市场日均成交 = 57.4天(按15%参与率)
check_eq("矩阵B_两只ETF全清市值(亿元)", D(str(matrix_b_flow[0]["cells"][3]["sell_amt_yi"])), D("9.16"), D("0.01"))
check_eq("矩阵B_两只ETF+太保全清占A自由流通盘(%)", D(str(matrix_b_flow[2]["cells"][3]["pct_of_a_public_float"])), D("20.46"), D("0.02"))
check_eq("矩阵B_两只ETF+太保50%减持@15%参与率消化天数", D(str(matrix_b_flow[2]["cells"][1]["digest_days_at_15pct_part"])), D("46.0"), D("0.5"))

# 2026-12-14 H30269 新规“可投资权重上限”验算
# 可投资权重上限 = min(10%, 8 × 总市值占比, 4 × 近3月日均成交额占比)
# 注：A股自由流通市值与总市值约301亿 vs 中证全指红利低波50只总盘（通常数万亿计），但此处验证粤高速自身成交/市值结构比：
# 日均换手率（相对总市值301.29亿）= 1.0629 / 301.29 = 0.3528%/日（即年化换手率约85%），相对A股自由流通市值(71.74亿)日均换手率=1.482%
a_daily_turnover_on_tot_pct = a_avg_amt_yi / (total_shares * px_a / D("100000000")) * D("100")
a_daily_turnover_on_float_pct = a_avg_amt_yi / a_public_float_mcap_yi * D("100")
check_eq("A股总市值口径日均换手率(%)", a_daily_turnover_on_tot_pct, D("0.35"), D("0.01"))
check_eq("A股自由流通盘口径日均换手率(%)", a_daily_turnover_on_float_pct, D("1.48"), D("0.01"))

module5_etf = {
    "avg_dps_23_25": float(avg_dps_23_25),
    "a_avg_daily_amt_yi": rf(a_avg_amt_yi, 4),
    "a_avg_daily_vol_wan_at_1441": rf(a_avg_vol_wan_at_spot, 2),
    "a_daily_turnover_on_tot_pct": rf(a_daily_turnover_on_tot_pct, 4),
    "a_daily_turnover_on_float_pct": rf(a_daily_turnover_on_float_pct, 4),
    "matrix_a_3y_rolling_dy": matrix_a_3y_dy,
    "matrix_b_flow_impact": matrix_b_flow,
}

# ==============================================================================
# 模块六：2008 年度非居民企业 B 股补税悬案
# ==============================================================================
b_tax_collected = D("359952.03")
b_tax_uncollected = D("301563.42")
b_tax_total = b_tax_collected + b_tax_uncollected  # 661,515.45 元
b_tax_recovery_pct = b_tax_collected / b_tax_total * D("100")
check_eq("2008年度B股非居民企业补税总额(元)", b_tax_total, D("661515.45"), D("0.01"))
check_eq("2008年度B股补税追缴率(%)", b_tax_recovery_pct, D("54.41"), D("0.01"))

module6_legacy_b_tax = {
    "collected_cny": float(b_tax_collected),
    "uncollected_cny": float(b_tax_uncollected),
    "total_due_cny": float(b_tax_total),
    "recovery_pct": rf(b_tax_recovery_pct, 2),
    "years_elapsed": 18,
    "notices_count": 14,
}

# 检查汇总
check_true("全脚本断言数>=35", len(checks_passed) >= 35, f"count={len(checks_passed)}")
check_true("0失败断言", len(checks_failed) == 0, f"failed={len(checks_failed)}")

result = {
    "meta": {
        "chapter": "第5章｜广东国资治理、红利低波ETF抱团筹码与财务公司30.97%B股反对票审计",
        "freeze_date": "2026-12-28",
        "a_price_cny": float(px_a),
        "b_price_hkd": float(px_b_hkd),
        "hkd_cny": str(hkd_cny),
        "b_price_cny": rf(px_b_cny, 4),
        "ab_prem_pct": rf(ab_prem_pct, 2),
        "checks_passed": len(checks_passed),
        "checks_failed": len(checks_failed),
    },
    "module1_ownership": module1_ownership,
    "module2_voting": module2_voting,
    "module3_shandong": module3_shandong,
    "module4_gov_pay": module4_gov_pay,
    "module5_etf": module5_etf,
    "module6_legacy_b_tax": module6_legacy_b_tax,
    "checks": checks_passed,
    "failed_checks": checks_failed,
}

OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE: {len(checks_passed)} passed, {len(checks_failed)} failed -> {OUT_JSON}")
if checks_failed:
    for fc in checks_failed:
        print("FAIL:", fc)
    raise SystemExit(1)
