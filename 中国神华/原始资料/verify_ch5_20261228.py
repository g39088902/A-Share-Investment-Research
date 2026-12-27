# -*- coding: utf-8 -*-
"""
中国神华（601088.SH / 01088.HK）第 5 章全量程序化复算脚本
央企治理与资本配置大考：一年三连发股复盘、高管换血、关联框架与 65% vs 75% 分红审计

冻结基准日：2026-12-24 同步收盘（A 51.370 CNY / H 42.100 HKD / CFETS HKD/CNY=0.85545）
精度标准：Python 标准库 Decimal(28) ROUND_HALF_UP
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext
from datetime import date

getcontext().prec = 28

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SH_RAW = os.path.join(BASE_DIR, "中国神华", "原始资料")
HIST_JSON = os.path.join(SH_RAW, "同业与历史资料_20261227", "中国神华_行情截面与11年历史月线_20261224.json")
OUT_JSON = os.path.join(SH_RAW, "中国神华_第五章央企治理三连发股与分红可持续性复算_20261228.json")


def D(val):
    if isinstance(val, Decimal):
        return val
    return Decimal(str(val))


def q2(val):
    return D(val).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def q3(val):
    return D(val).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)


def q4(val):
    return D(val).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


assertions = []


def check(name, calc, expected, tol=Decimal("0.02")):
    c_d = D(calc)
    e_d = D(expected)
    diff = abs(c_d - e_d)
    ok = diff <= D(tol)
    assertions.append({
        "name": name,
        "calc": str(c_d),
        "expected": str(e_d),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    return ok


def check_true(name, cond, detail=""):
    assertions.append({
        "name": name,
        "calc": str(cond),
        "expected": "True",
        "diff": "0" if cond else "FAIL",
        "tol": "exact",
        "passed": bool(cond),
        "detail": detail,
    })
    return bool(cond)


# ==============================================================================
# 基础冻结锚（100% 对齐立项 / 第 1-4 章 JSON）
# ==============================================================================
PRICE_A = D("51.370")
PRICE_H_HKD = D("42.100")
FX_HKD_CNY = D("0.85545")
PRICE_H_CNY = PRICE_H_HKD * FX_HKD_CNY  # 36.014445
AH_PREM_PCT = (PRICE_A / PRICE_H_CNY - D("1")) * D("100")

SHARES_ORIG_A = D("16491037955")
SHARES_ORIG_H = D("3377482000")
SHARES_ORIG_TOT = SHARES_ORIG_A + SHARES_ORIG_H  # 19868519955

NEW_A_ASSET = D("1363248446")     # 2026-03-16 @ 29.40元
NEW_A_SUPP = D("457665903")       # 2026-04-07 @ 43.70元
NEW_H_PLACE = D("177000000")      # 2026-12-01 @ HK$38.10

SHARES_A = SHARES_ORIG_A + NEW_A_ASSET + NEW_A_SUPP  # 18311952304
SHARES_H = SHARES_ORIG_H + NEW_H_PLACE               # 3554482000
SHARES_TOT = SHARES_A + SHARES_H                     # 21866434304

NEG_DIRECT_ORIG = D("13812709196")
NEG_CAP_INDIRECT = D("11593528")
NEG_ORIG_TOT = NEG_DIRECT_ORIG + NEG_CAP_INDIRECT    # 13824302724
NEG_NEW_TOT = NEG_ORIG_TOT + NEW_A_ASSET             # 15187551170

BV_PF_YI = D("4503.23")
BVPS_PF = BV_PF_YI * D("1e8") / SHARES_TOT           # 20.594254...
CAS_TTM_B_YI = D("592.04")
FCFE_NORM_B_YI = D("456.37")
FCFE_TTM_B_YI = D("469.12")
DPS_TTM = D("2.01")

# ==============================================================================
# 模块 1：三连发股（+10.06%）与控股股东增持定价不对称、H 股配售负套利与回购悖论
# ==============================================================================
# 1.1 四阶段股本与股权结构演进
stages = []
s0_tot = SHARES_ORIG_TOT
s1_tot = SHARES_ORIG_TOT + NEW_A_ASSET
s2_tot = s1_tot + NEW_A_SUPP
s3_tot = s2_tot + NEW_H_PLACE

check("股本Stage1(亿股)", q4(s1_tot / D("1e8")), D("212.3177"), Decimal("0.0001"))
check("股本Stage2(亿股)", q4(s2_tot / D("1e8")), D("216.8943"), Decimal("0.0001"))
check("股本Stage3(亿股)", q4(s3_tot / D("1e8")), D("218.6643"), Decimal("0.0001"))

cum_dilute_pct = (s3_tot / s0_tot - D("1")) * D("100")
check("9个月累计扩股比例(%)", q2(cum_dilute_pct), D("10.06"), Decimal("0.01"))

neg_pct_0 = NEG_ORIG_TOT / s0_tot * D("100")
neg_pct_1 = NEG_NEW_TOT / s1_tot * D("100")
neg_pct_2 = NEG_NEW_TOT / s2_tot * D("100")
neg_pct_3 = NEG_NEW_TOT / s3_tot * D("100")
check("控股股东原持股(%)", q2(neg_pct_0), D("69.58"), Decimal("0.01"))
check("控股股东对价发股后(%)", q2(neg_pct_1), D("71.53"), Decimal("0.01"))
check("控股股东配套定增后(%)", q2(neg_pct_2), D("70.02"), Decimal("0.01"))
check("控股股东H配售后(%)", q2(neg_pct_3), D("69.46"), Decimal("0.01"))

h_pct_0 = SHARES_ORIG_H / s0_tot * D("100")
h_pct_1 = SHARES_ORIG_H / s1_tot * D("100")
h_pct_2 = SHARES_ORIG_H / s2_tot * D("100")
h_pct_3 = SHARES_H / s3_tot * D("100")
check("H股占比原(%)", q2(h_pct_0), D("17.00"), Decimal("0.01"))
check("H股占比对价后(%)", q2(h_pct_1), D("15.91"), Decimal("0.01"))
check("H股占比配套后(%)", q2(h_pct_2), D("15.57"), Decimal("0.01"))
check("H股占比配售后(%)", q2(h_pct_3), D("16.26"), Decimal("0.01"))

stages = [
    {
        "stage": "T0_重组前基准(2025年末)",
        "total_shares": str(s0_tot),
        "a_shares": str(SHARES_ORIG_A),
        "h_shares": str(SHARES_ORIG_H),
        "neg_pct": str(q2(neg_pct_0)),
        "a_public_pct": str(q2((SHARES_ORIG_A - NEG_ORIG_TOT) / s0_tot * D("100"))),
        "h_float_pct": str(q2(h_pct_0)),
    },
    {
        "stage": "T1_2026-03-16对价发股(13.63亿A@29.40)",
        "total_shares": str(s1_tot),
        "a_shares": str(SHARES_ORIG_A + NEW_A_ASSET),
        "h_shares": str(SHARES_ORIG_H),
        "neg_pct": str(q2(neg_pct_1)),
        "a_public_pct": str(q2((SHARES_ORIG_A - NEG_ORIG_TOT) / s1_tot * D("100"))),
        "h_float_pct": str(q2(h_pct_1)),
    },
    {
        "stage": "T2_2026-04-07配套定增(4.58亿A@43.70)",
        "total_shares": str(s2_tot),
        "a_shares": str(SHARES_A),
        "h_shares": str(SHARES_ORIG_H),
        "neg_pct": str(q2(neg_pct_2)),
        "a_public_pct": str(q2((SHARES_A - NEG_NEW_TOT) / s2_tot * D("100"))),
        "h_float_pct": str(q2(h_pct_2)),
    },
    {
        "stage": "T3_2026-12-01H股配售(1.77亿H@HK$38.10)",
        "total_shares": str(s3_tot),
        "a_shares": str(SHARES_A),
        "h_shares": str(SHARES_H),
        "neg_pct": str(q2(neg_pct_3)),
        "a_public_pct": str(q2((SHARES_A - NEG_NEW_TOT) / s3_tot * D("100"))),
        "h_float_pct": str(q2(h_pct_3)),
    },
]

# 1.2 13 名配套定增机构完整核验 + 四方入场成本及截至 2026-12-24 含息总回报
placees_a = [
    ("太平资产管理(代太平人寿传统)", "94956525", "4149600142.50"),
    ("中国人寿资产管理有限公司", "91533180", "3999999966.00"),
    ("易方达基金管理有限公司", "61556064", "2689999996.80"),
    ("财通基金管理有限公司", "41647597", "1819999988.90"),
    ("诺德基金管理有限公司", "28384439", "1240399984.30"),
    ("中国国有企业混合所有制改革基金", "22883295", "999999991.50"),
    ("中国中信金融资产管理股份有限公司", "22883295", "999999991.50"),
    ("UBS AG", "20823798", "909999972.60"),
    ("国调二期协同发展基金股份有限公司", "18306636", "799999993.20"),
    ("国泰基金管理有限公司", "14416475", "629999957.50"),
    ("纳爱斯浙江投资有限公司", "13729977", "599999994.90"),
    ("北京光曜动能股权投资基金有限公司", "13272311", "579999990.70"),
    ("钟革", "13272311", "579999990.70"),
]
sum_p_shares = sum(D(x[1]) for x in placees_a)
sum_p_amt = sum(D(x[2]) for x in placees_a)
check("配套定增13家合计股数", sum_p_shares, NEW_A_SUPP, Decimal("0"))
check("配套定增13家合计金额(元)", sum_p_amt, D("19999999961.10"), Decimal("0.01"))
supp_fee = D("32075471.63") + D("431760.28")  # 32507231.91
supp_net = sum_p_amt - supp_fee
supp_fee_rate_pct = supp_fee / sum_p_amt * D("100")
check("配套定增净额(亿元)", q2(supp_net / D("1e8")), D("199.67"), Decimal("0.01"))
check("配套定增费率(%)", q3(supp_fee_rate_pct), D("0.163"), Decimal("0.001"))

# 保险 + 国家级混改/国调基金占比
ins_soes_amt = sum(D(placees_a[i][2]) for i in [0, 1, 5, 6, 8])  # 太平+国寿+混改+中信金融资产+国调二期
ins_soes_pct = ins_soes_amt / sum_p_amt * D("100")
check("保险与国资战略基金认购占比(%)", q2(ins_soes_pct), D("54.75"), Decimal("0.01"))

# 四方成本与回报对比
# ① 资本控股增持 (2023-10-20 ~ 2024-10-18)
cap_add_shares = D("11593528")
cap_add_amt = D("365279000")  # 36,527.90 万元
cap_avg_cost = cap_add_amt / cap_add_shares  # 31.5071...
check("资本控股增持均价(元)", q2(cap_avg_cost), D("31.51"), Decimal("0.01"))
# 至 2026-12-24 含 24末2.26 + 25中0.98 + 25末1.03 + 26中0.98 = 5.25 元累计税前股息
cap_cum_div = D("2.26") + D("0.98") + D("1.03") + D("0.98")
cap_tot_ret_pct = (PRICE_A + cap_cum_div - cap_avg_cost) / cap_avg_cost * D("100")

# ② 国家能源集团重组对价发股 (2026-03-16 @ 29.40元，由30.38元扣除25中0.98)
neg_issue_price = D("29.40")
neg_issue_amt = NEW_A_ASSET * neg_issue_price  # 40079504312.40 元
check("对价发股原价扣0.98元", D("30.38") - D("0.98"), neg_issue_price, Decimal("0"))
# 36个月限售期；已分25末1.03 + 26中0.98 = 2.01 元（合计收回现金股息 27.40 亿）
neg_div_rec_yi = NEW_A_ASSET * DPS_TTM / D("1e8")
neg_tot_ret_pct = (PRICE_A + DPS_TTM - neg_issue_price) / neg_issue_price * D("100")
neg_paper_gain_yi = NEW_A_ASSET * (PRICE_A - neg_issue_price) / D("1e8")
check("对价股浮盈(亿元)", q2(neg_paper_gain_yi), D("299.51"), Decimal("0.01"))
check("对价股已收25末+26中股息(亿元)", q2(neg_div_rec_yi), D("27.40"), Decimal("0.01"))

# ③ 13家配套定增机构 (2026-04-07 @ 43.70元)
supp_price = D("43.70")
supp_vs_neg_prem_pct = (supp_price / neg_issue_price - D("1")) * D("100")
check("配套定增价较集团对价溢价(%)", q2(supp_vs_neg_prem_pct), D("48.64"), Decimal("0.01"))
supp_div_rec_yi = NEW_A_SUPP * DPS_TTM / D("1e8")
supp_tot_ret_pct = (PRICE_A + DPS_TTM - supp_price) / supp_price * D("100")
supp_unloc_close_a = D("47.490")  # 2026-10-08 解禁日收盘

# ④ H股闪电配售 (2026-12-01 @ HK$38.10)
h_place_price_hkd = D("38.10")
h_place_gross_hkd = NEW_H_PLACE * h_place_price_hkd / D("1e8")  # 67.4370 亿HKD
h_place_net_hkd = D("67.2637")
h_place_fee_hkd = h_place_gross_hkd - h_place_net_hkd
h_place_fee_rate_pct = h_place_fee_hkd / h_place_gross_hkd * D("100")
h_place_net_price_hkd = h_place_net_hkd * D("1e8") / NEW_H_PLACE
check("H配售毛额(亿HKD)", q4(h_place_gross_hkd), D("67.4370"), Decimal("0.0001"))
check("H配售费用(亿HKD)", q4(h_place_fee_hkd), D("0.1733"), Decimal("0.0001"))
check("H配售费率(%)", q3(h_place_fee_rate_pct), D("0.257"), Decimal("0.001"))
check("H净配售价(HKD)", q2(h_place_net_price_hkd), D("38.00"), Decimal("0.01"))

h_place_price_cny = h_place_price_hkd * FX_HKD_CNY  # 32.592645
h_place_net_price_cny = h_place_net_price_hkd * FX_HKD_CNY  # 32.5089...
h_place_net_cny_yi = h_place_net_hkd * FX_HKD_CNY  # 57.5407... -> 立项冻结 57.54 亿
check("H配售净募人民币(亿)", q2(h_place_net_cny_yi), D("57.54"), Decimal("0.01"))

# 较 11-26 签署日 H股收盘 41.28 / 5日均价 41.34 / 同日 A股收盘 53.000 折价率
h_1126_close = D("41.280")
h_1126_5d = D("41.34")
a_1126_close = D("53.000")
disc_vs_h1126 = (D("1") - h_place_price_hkd / h_1126_close) * D("100")
disc_vs_h5d = (D("1") - h_place_price_hkd / h_1126_5d) * D("100")
disc_vs_a1126 = (D("1") - h_place_price_cny / a_1126_close) * D("100")
check("H配售较11-26收盘折价(%)", q2(disc_vs_h1126), D("7.70"), Decimal("0.01"))
check("H配售较5日均价折价(%)", q2(disc_vs_h5d), D("7.84"), Decimal("0.02"))  # 公告写约7.85%
check("H配售折人民币较同日A股折价(%)", q2(disc_vs_a1126), D("38.50"), Decimal("0.01"))
h_place_ret_pct = (PRICE_H_HKD - h_place_price_hkd) / h_place_price_hkd * D("100")
check("H配售至12-24浮盈(%)", q2(h_place_ret_pct), D("10.50"), Decimal("0.01"))

# 1.3 H 股配售“资本成本倒挂”负套利精确测算
# 用途：90% 还境内债 (~51.79 亿人民币 / 60.5373 亿HKD)、8% 交税、2% 管费
h_use_debt_hkd = h_place_net_hkd * D("0.90")
h_use_debt_cny = h_place_net_cny_yi * D("0.90")
# 股权永续分红成本（不可税前抵扣）：以 2.01 元 DPS / 净配售价人民币 32.51 元
eq_cost_pct = DPS_TTM / h_place_net_price_cny * D("100")
# 境内银行短期借款典型利率 2.10%（母公司 26H1 短借 2.08%-2.11%），按 9M26 有效税率 21.63%（或法定 25%）计算税后债务成本
etr_9m26 = D("150.54") / D("696.09")  # 21.6265%
debt_rate_pretax = D("0.0210")
debt_cost_aftertax_etr = debt_rate_pretax * (D("1") - etr_9m26) * D("100")
debt_cost_aftertax_25 = debt_rate_pretax * (D("1") - D("0.25")) * D("100")

# 年现金流净负套利：新增每年永久流出的现金股息 (1.77亿股 * 2.01元) - 还债省下的税后利息 (57.54亿全额或90%按2.10%*(1-21.63%))
inc_div_yi = NEW_H_PLACE * DPS_TTM / D("1e8")  # 3.5577 亿
saved_int_pretax_full_yi = h_place_net_cny_yi * debt_rate_pretax  # 1.2083 亿
saved_int_aftertax_full_yi = saved_int_pretax_full_yi * (D("1") - etr_9m26)  # 0.9470 亿
saved_int_aftertax_90_yi = h_use_debt_cny * debt_rate_pretax * (D("1") - etr_9m26)  # 0.8523 亿
net_cash_drag_full_yi = inc_div_yi - saved_int_aftertax_full_yi  # 2.6107 亿/年
net_cash_drag_90_yi = inc_div_yi - saved_int_aftertax_90_yi      # 2.7054 亿/年

check("H配售永续股息融资成本(%)", q2(eq_cost_pct), D("6.18"), Decimal("0.01"))
check("H配售年新增股息流出(亿元)", q2(inc_div_yi), D("3.56"), Decimal("0.01"))
check("H配售年净现金流负套利(全额还债口径,亿元)", q2(net_cash_drag_full_yi), D("2.61"), Decimal("0.01"))

# 1.4 剩余 H 股一般授权悬顶 + 2020 vs 2021-2026 回购悖论
mandate_total = SHARES_ORIG_H * D("0.20")  # 675,496,400
mandate_used_pct = NEW_H_PLACE / mandate_total * D("100")
mandate_rem = mandate_total - NEW_H_PLACE  # 498,496,400
check("H股一般授权上限(股)", mandate_total, D("675496400"), Decimal("0"))
check("H股一般授权已消耗(%)", q2(mandate_used_pct), D("26.20"), Decimal("0.01"))
check("H股一般授权剩余额度(股)", mandate_rem, D("498496400"), Decimal("0"))
rem_dilute_tot_pct = mandate_rem / SHARES_TOT * D("100")
rem_dilute_h_pct = mandate_rem / SHARES_H * D("100")

# 90 天禁售期：2026-12-01 + 90 天 = 2027-03-01
lockup_end = date(2026, 12, 1).toordinal() + 90
lockup_end_str = date.fromordinal(lockup_end).isoformat()
check_true("H股配售90天禁售到期日", lockup_end_str == "2027-03-01", lockup_end_str)

# 2020 回购注销 21,100,500 H 股 vs 2026 配售 177,000,000 H 股
bb_2020 = D("21100500")
place_vs_bb_x = NEW_H_PLACE / bb_2020
check("2026H股配售是2020唯一回购的倍数", q2(place_vs_bb_x), D("8.39"), Decimal("0.01"))
bb_10pct_shares = SHARES_H * D("0.10")  # 355,448,200 股
bb_10pct_cny_yi = bb_10pct_shares * PRICE_H_CNY / D("1e8")
check("当前10%H股回购授权对应人民币(亿元)", q2(bb_10pct_cny_yi), D("128.01"), Decimal("0.02"))

# ==============================================================================
# 模块 2：股东会表决裂痕图谱（2024 AGM – 2026 EGM 4 全部 6 场会议）
# ==============================================================================
# 核对 2025 AGM H 股出席率跃升倍数
h_att_24agm = D("343261089") / SHARES_ORIG_H * D("100")     # 10.1632%
h_att_25agm = D("1566967302") / SHARES_ORIG_H * D("100")    # 46.3945%
h_att_jump_x = h_att_25agm / h_att_24agm
check("2024AGM H股出席率(%)", q2(h_att_24agm), D("10.16"), Decimal("0.01"))
check("2025AGM H股出席率(%)", q2(h_att_25agm), D("46.39"), Decimal("0.01"))
check("H股出席率跃升倍数", q2(h_att_jump_x), D("4.56"), Decimal("0.01"))

# 2026 EGM 1 H 股出席率
h_att_26egm1 = D("1998396255") / SHARES_ORIG_H * D("100")   # 59.1682%
check("2026EGM1 H股出席率(%)", q2(h_att_26egm1), D("59.17"), Decimal("0.01"))

# 控制权投票权重边界：2025 AGM 议案 12（发股授权特别决议，2/3=66.67%门槛）
tot_att_25agm = D("18452005317")
h_opp_25agm_12 = D("419418923")
a_opp_25agm_12 = D("42642884")
h_share_of_tot_att_25agm = D("1566967302") / tot_att_25agm * D("100")  # 8.49%
# 哪怕 100% H股全体 35.54 亿股全部投反对票，占总股本仅 16.26%，在集团 69.46% 赞成下仍远低于 33.33% 否决线
max_h_veto_pct = SHARES_H / SHARES_TOT * D("100")
check("2025AGM出席H股占总出席票比例(%)", q2(h_share_of_tot_att_25agm), D("8.49"), Decimal("0.01"))

# 但在单独 H 股类别股东会上（如 H 股回购特别决议），只需 H 股内部 1/3+1 即可否决！
# 而在关联交易回避表决时，A 股出席独立股东 1,709,080,373 vs H 股 1,566,967,302，H 股占比高达 47.83%！
a_indep_25agm = D("1707920986") + D("939885") + D("219502")  # 1,709,080,373
tot_indep_25agm = a_indep_25agm + D("1566967302")           # 3,276,047,675
h_indep_weight_pct = D("1566967302") / tot_indep_25agm * D("100")
check("关联交易回避表决时H股独立股东投票权重(%)", q2(h_indep_weight_pct), D("47.83"), Decimal("0.01"))

meetings_summary = [
    {
        "meeting": "2024 年度股东周年大会 (2025-06-20)",
        "total_turnout_pct": "73.54",
        "h_shares_voted": "343261089",
        "h_turnout_pct_of_h": str(q2(h_att_24agm)),
        "key_friction": "H股对2024财报反对3.55%（A股<5%反对0.61%）；H股回购授权100%赞成",
    },
    {
        "meeting": "2026 年第一次临时股东会 (2026-01-23)",
        "total_turnout_pct": "87.99",
        "h_shares_voted": "1998396255",
        "h_turnout_pct_of_h": str(q2(h_att_26egm1)),
        "key_friction": "重组整体方案(控股股东回避)：H股反对12.60%（2.50亿股），合并反对7.53%，A股<5%反对1.50%",
    },
    {
        "meeting": "2025 年度股东会 (2026-06-26)",
        "total_turnout_pct": "85.07",
        "h_shares_voted": "1566967302",
        "h_turnout_pct_of_h": str(q2(h_att_25agm)),
        "key_friction": "三大反对峰：一般性发股授权H反对26.77%（4.19亿股）；高管薪酬试行H反对25.85%；财务公司27-29协议H反对22.17%（合并反对11.69%）；回购H股H反对仅0.02%",
    },
    {
        "meeting": "2026 年第二次临时股东会 (2026-07-23)",
        "total_turnout_pct": "73.66",
        "h_shares_voted": "599142469",
        "h_turnout_pct_of_h": str(q2(D("599142469") / D("3377482000") * D("100"))),
        "key_friction": "改聘安永为2026审计师（替代毕马威）：H反对0.00%、A<5%反对0.62%；2026董事薪酬H反对0.25%",
    },
    {
        "meeting": "2026 年第三次临时股东会 (2026-09-23)",
        "total_turnout_pct": "73.59",
        "h_shares_voted": "651307034",
        "h_turnout_pct_of_h": str(q2(D("651307034") / D("3377482000") * D("100"))),
        "key_friction": "2026中期分红（0.98元）H反对0.0014%；换届两位六年满期独董（叶礼德/张梦娇替袁国强/陈汉文）A<5%得票93.7%/93.6%",
    },
    {
        "meeting": "2026 年第四次临时股东会 (2026-12-22)",
        "total_turnout_pct": "73.45",
        "h_shares_voted": "689105777",
        "h_turnout_pct_of_h": str(q2(D("689105777") / SHARES_H * D("100"))),
        "key_friction": "300亿发债注册授权（200亿债务工具+100亿公司债）：H反对0.00%、总赞成99.98%",
    },
]

# ==============================================================================
# 模块 3：高管换血、“20 个月无董事长”与薪酬对齐度量化
# ==============================================================================
vacant_days = (date(2026, 11, 26) - date(2025, 3, 24)).days
vacant_months = D(vacant_days) / D("30.4375")
check("董事长空缺天数(2025-03-24至2026-11-26)", vacant_days, 612, 0)
check("董事长空缺约月数", q1 := q2(vacant_months), D("20.11"), Decimal("0.05"))

# 2023-2025 董监高在上市公司领薪总额（万元）及占归母净利万分比
# 2023: 在任 928.13 + 任期激励 (63.28+77.45=140.73) + 离任黄清(48.60+36.35=84.95) = 1153.81 万元
pay_2023_wan = D("928.13") + D("63.28") + D("77.45") + D("48.60") + D("36.35")
# 2024: 在任 750.58 + 任期激励 (23.21+67.31=90.52) + 离任 (161.86+24.15=186.01) = 1027.11 万元
pay_2024_wan = D("750.58") + D("23.21") + D("67.31") + D("161.86") + D("24.15")
# 2025: 在任 687.64 + 离任 156.50 = 844.14 万元（25AR P57-58 未另单列任期激励或尚未兑现）
pay_2025_wan = D("687.64") + D("156.50")

check("2023董监高税前报酬合计(万元)", pay_2023_wan, D("1153.81"), Decimal("0.01"))
check("2024董监高税前报酬合计(万元)", pay_2024_wan, D("1027.11"), Decimal("0.01"))
check("2025董监高税前报酬合计(万元)", pay_2025_wan, D("844.14"), Decimal("0.01"))

pay_pct_np_23_bp = (pay_2023_wan / D("10000")) / D("596.94") * D("10000")  # 万分比 bps
pay_pct_np_24_bp = (pay_2024_wan / D("10000")) / D("586.71") * D("10000")
pay_pct_np_25_bp = (pay_2025_wan / D("10000")) / D("528.49") * D("10000")
check("2025高管总薪酬占归母净利万分比(bp)", q2(pay_pct_np_25_bp), D("1.60"), Decimal("0.01"))

# ==============================================================================
# 模块 4：同业竞争遗留与 2027–2029 日常关联交易框架校验
# ==============================================================================
# 4.1 预重组剥离资产（重组定稿 P26）
pre_carve_bv_yi = D("154.273036")
pre_carve_np_yi = D("-8.892417")

# 4.2 煤炭互供 2027-2029 上限桥接核验（公告1 P4-P5）
# 本集团向集团售煤：27-29 旧神华口径预计 855/863/871 + 并购资产外售(扣除对神华177) 422/452/459 - 177?
# Wait: 公告1 P5 原文："2025年，并购资产共向国家能源集团（不含本集团及并购资产）销售煤炭390亿元...向国家能源集团（不含本集团）销售煤炭约422亿元、452亿元、459亿元。2025年，本集团向彼时为本公司关联方的并购资产共销售煤炭177亿元，自2026年4月起该等煤炭销售将不再构成关联交易。综上，预计2027年至2029年本集团每年向国家能源集团销售煤炭金额分别约为1,100亿元、1,138亿元、1,153亿元，预留15%的缓冲空间，建议...上限分别为1,265亿元、1,310亿元、1,330亿元。"
coal_rpt_base_27 = D("855") + D("422") - D("177")  # 1100
coal_rpt_base_28 = D("863") + D("452") - D("177")  # 1138
coal_rpt_base_29 = D("871") + D("459") - D("177")  # 1153
check("2027关联售煤预计基数(亿元)", coal_rpt_base_27, D("1100"), Decimal("0"))
check("2028关联售煤预计基数(亿元)", coal_rpt_base_28, D("1138"), Decimal("0"))
check("2029关联售煤预计基数(亿元)", coal_rpt_base_29, D("1153"), Decimal("0"))
check("2027关联售煤上限(1100*1.15)", coal_rpt_base_27 * D("1.15"), D("1265"), Decimal("0"))

rev_ann_b_yi = D("3947.08")
coal_rpt_25_share_orig_pct = D("758.84") / D("2949.16") * D("100")  # 25.73%
coal_rpt_27_cap_share_pct = D("1265") / rev_ann_b_yi * D("100")
coal_rpt_29_cap_share_pct = D("1330") / rev_ann_b_yi * D("100")
check("2025向集团售煤占旧神华营收(%)", q2(coal_rpt_25_share_orig_pct), D("25.73"), Decimal("0.01"))
check("2027关联售煤上限占新神华年化营收(%)", q2(coal_rpt_27_cap_share_pct), D("32.05"), Decimal("0.01"))
check("2029关联售煤上限占新神华年化营收(%)", q2(coal_rpt_29_cap_share_pct), D("33.70"), Decimal("0.01"))

# 4.3 商业保理三连跳（50 -> 100 -> 150 亿）与国能保理财务指标（公告3 P4-P5）
fact_cap_25 = D("50.00")
fact_cap_26 = D("100.00")
fact_cap_27_29 = D("150.00")
check("保理上限25至27扩额倍数", fact_cap_27_29 / fact_cap_25, D("3.0"), Decimal("0"))
fact_lev_25 = D("620.19") / D("695.86") * D("100")   # 89.13%
fact_roe_25 = D("2.12") / D("75.67") * D("100")      # 2.80%
fact_sh_share_of_asset_pct = D("96.27") / D("632.20") * D("100")  # 26H1神华保理融资/国能保理26Q1资产
check("国能保理25年末负债率(%)", q1 := q2(fact_lev_25), D("89.13"), Decimal("0.02"))
check("国能保理25年ROE(%)", q2(fact_roe_25), D("2.80"), Decimal("0.01"))

# 4.4 财务公司上限压降
fc_25ye_rest = D("811.51")
fc_26h1 = D("702.00")
fc_cap_old = D("750.00")
fc_cap_new = D("700.00")
check("25YE重述财务公司存款超旧上限(亿)", fc_25ye_rest - fc_cap_old, D("61.51"), Decimal("0"))
check("26H1财务公司存款超27新上限(亿)", fc_26h1 - fc_cap_new, D("2.00"), Decimal("0"))

# ==============================================================================
# 模块 5：2015–2026H1 11 年分红全史与 FY25 79.1% 幻觉拆桥
# ==============================================================================
# 历年原报告当期披露口径（严格按当年利润分配基准原件，非后来重述数）：
# (year, cas_np_yi, ifrs_np_yi, reg_dps, spec_dps, div_shares_yi, reg_div_tot_yi, spec_div_tot_yi)
div_history_raw = [
    ("2015",  "161.44", "176.49", "0.32", "0.00", "198.89620455",  "63.65",  "0.00"),
    ("2016",  "227.12", "249.10", "0.46", "2.51", "198.89620455",  "91.49", "499.23"),
    ("2017",  "450.37", "477.95", "0.91", "0.00", "198.89620455", "181.00",  "0.00"),
    ("2018",  "438.67", "441.37", "0.88", "0.00", "198.89620455", "175.03",  "0.00"),
    ("2019",  "432.50", "417.07", "1.26", "0.00", "198.89620455", "250.61",  "0.00"),  # IFRS 低于 CAS
    ("2020",  "391.70", "358.49", "1.81", "0.00", "198.68519955", "359.62",  "0.00"),  # IFRS 低于 CAS，回购注销后基数
    ("2021",  "502.69", "516.07", "2.54", "0.00", "198.68519955", "504.66",  "0.00"),
    ("2022",  "696.26", "729.03", "2.55", "0.00", "198.68519955", "506.65",  "0.00"),
    ("2023",  "596.94", "646.25", "2.26", "0.00", "198.68519955", "449.03",  "0.00"),
    ("2024",  "586.71", "624.21", "2.26", "0.00", "198.68519955", "449.03",  "0.00"),
    ("2025",  "528.49", "542.18", "2.01", "0.00", "207.78977130*", "418.11", "0.00"),  # 中期198.685亿股*0.98 + 末期216.894亿股*1.03
]

div_history = []
sum_cas_15_25 = D("0")
sum_ifrs_15_25 = D("0")
sum_reg_div_15_25 = D("0")
sum_all_div_15_25 = D("0")

for yr, cas_s, ifrs_s, rdps_s, sdps_s, sh_s, rtot_s, stot_s in div_history_raw:
    cas = D(cas_s); ifrs = D(ifrs_s)
    lower_anchor = min(cas, ifrs)
    anchor_type = "IFRS" if ifrs < cas else "CAS"
    rdot = D(rtot_s); stot = D(stot_s); tot = rdot + stot
    p_cas = rdot / cas * D("100")
    p_ifrs = rdot / ifrs * D("100")
    p_lower = rdot / lower_anchor * D("100")
    sum_cas_15_25 += cas
    sum_ifrs_15_25 += ifrs
    sum_reg_div_15_25 += rdot
    sum_all_div_15_25 += tot
    div_history.append({
        "year": yr,
        "cas_np_yi": cas_s,
        "ifrs_np_yi": ifrs_s,
        "lower_anchor_type": anchor_type,
        "lower_anchor_yi": str(lower_anchor),
        "reg_dps": rdps_s,
        "spec_dps": sdps_s,
        "reg_div_tot_yi": rtot_s,
        "spec_div_tot_yi": stot_s,
        "all_div_tot_yi": str(tot),
        "payout_cas_pct": str(q2(p_cas)),
        "payout_ifrs_pct": str(q2(p_ifrs)),
        "payout_lower_pct": str(q2(p_lower)),
    })

# 检验 2020 年 IFRS 派息率 >100% (359.62/358.49=100.32%) 与 2015-2025 累计分红
check("2020年IFRS派息率(%)", D(div_history[5]["payout_ifrs_pct"]), D("100.32"), Decimal("0.05"))
check("2015-2025常规分红累计(亿元)", sum_reg_div_15_25, D("3448.88"), Decimal("0.01"))
check("2015-2025含特别分红累计(亿元)", sum_all_div_15_25, D("3948.11"), Decimal("0.01"))
avg_reg_payout_cas_15_25 = sum_reg_div_15_25 / sum_cas_15_25 * D("100")
avg_all_payout_cas_15_25 = sum_all_div_15_25 / sum_cas_15_25 * D("100")
check("11年常规分红占CAS净利均值(%)", q2(avg_reg_payout_cas_15_25), D("68.80"), Decimal("0.02"))
check("11年全部分红占CAS净利均值(%)", q2(avg_all_payout_cas_15_25), D("78.76"), Decimal("0.02"))

# 5.2 FY25 79.1% 派息率“分子扩张幻觉”精确拆桥
fy25_cas_np = D("528.49")
fy25_ifrs_np = D("542.18")
fy25_mid_exact = SHARES_ORIG_TOT * D("0.98") / D("1e8")          # 194.711495559 亿
fy25_fin_exact = s2_tot * D("1.03") / D("1e8")                   # 223.4011733312 亿
fy25_tot_exact = fy25_mid_exact + fy25_fin_exact                 # 418.1126688902 亿
check("25中期分红精确值(亿元)", q2(fy25_mid_exact), D("194.71"), Decimal("0.01"))
check("25末期分红精确值(亿元)", q2(fy25_fin_exact), D("223.40"), Decimal("0.01"))
check("25全年分红精确值(亿元)", q2(fy25_tot_exact), D("418.11"), Decimal("0.01"))

fy25_payout_headline = fy25_tot_exact / fy25_cas_np * D("100")   # 79.11%
# 新增 18.2091 亿 A 股分走 2025 末期股息（1.03 元/股）
fy25_new_a_shares = NEW_A_ASSET + NEW_A_SUPP                    # 1,820,914,349 股
fy25_new_a_div_yi = fy25_new_a_shares * D("1.03") / D("1e8")     # 18.7554 亿
fy25_neg_new_div_yi = NEW_A_ASSET * D("1.03") / D("1e8")         # 14.0415 亿
fy25_supp_new_div_yi = NEW_A_SUPP * D("1.03") / D("1e8")         # 4.7140 亿
check("25末期新增A股分走现金(亿元)", q4(fy25_new_a_div_yi), D("18.7554"), Decimal("0.0001"))
check("其中集团对价股分走(亿元)", q4(fy25_neg_new_div_yi), D("14.0415"), Decimal("0.0001"))
check("其中13家定增机构分走(亿元)", q4(fy25_supp_new_div_yi), D("4.7140"), Decimal("0.0001"))

# 按原股本同口径派息率
fy25_orig_base_div_yi = SHARES_ORIG_TOT * D("2.01") / D("1e8")   # 399.3573 亿
fy25_orig_payout_pct = fy25_orig_base_div_yi / fy25_cas_np * D("100")  # 75.56%
fy25_illusion_pp = fy25_payout_headline - fy25_orig_payout_pct   # +3.55 pp
dps_24_to_25_chg_pct = (D("2.01") / D("2.26") - D("1")) * D("100")
check("FY25原股本同口径派息率(%)", q2(fy25_orig_payout_pct), D("75.56"), Decimal("0.01"))
check("FY25表观派息率虚高幅度(pp)", q2(fy25_illusion_pp), D("3.55"), Decimal("0.01"))
check("FY25每股股息同比变动(%)", q2(dps_24_to_25_chg_pct), D("-11.06"), Decimal("0.01"))

# 2026H1 中期分红校验
h1_26_cas_np = D("287.15")
h1_26_ifrs_np = D("310.54")
h1_26_div_exact = s2_tot * D("0.98") / D("1e8")                  # 212.5564561792 亿
check("2026中期分红精确值(亿元)", q2(h1_26_div_exact), D("212.56"), Decimal("0.01"))
check("2026中期CAS派息率(%)", q2(h1_26_div_exact / h1_26_cas_np * D("100")), D("74.02"), Decimal("0.02"))
check("2026中期IFRS派息率(%)", q2(h1_26_div_exact / h1_26_ifrs_np * D("100")), D("68.45"), Decimal("0.02"))

# 12-01 H 股配售后全股本摊薄下，维持每股 2.01 元所需现金（亿元）
maint_201_cash_yi = SHARES_TOT * D("2.01") / D("1e8")
check("全扩股后维持2.01元DPS需现金(亿元)", q2(maint_201_cash_yi), D("439.52"), Decimal("0.01"))

# ==============================================================================
# 模块 6：两大 4×4 条件敏感性矩阵（无主观概率、无目标价）
# ==============================================================================
# 矩阵 A：2026E–2028E 分红能力与现金盈缺矩阵（以 218.6643 亿股 & 常态校准 True FCFE 456.37 亿为锚）
np_grid = [D("500.00"), D("550.00"), D("592.04"), D("650.00")]
payout_grid = [D("0.65"), D("0.70"), D("0.75"), D("0.79")]

matrix_a = []
for np_v in np_grid:
    row = {"cas_np_yi": str(np_v), "cells": []}
    for po in payout_grid:
        div_tot = np_v * po
        dps = div_tot * D("1e8") / SHARES_TOT
        dy_a = dps / PRICE_A * D("100")
        dy_h_gross = dps / PRICE_H_CNY * D("100")
        dy_h_net20 = dy_h_gross * D("0.80")
        fcfe_surplus = FCFE_NORM_B_YI - div_tot
        row["cells"].append({
            "payout_pct": str(q2(po * D("100"))),
            "div_tot_yi": str(q2(div_tot)),
            "dps_cny": str(q3(dps)),
            "dy_a_taxfree_pct": str(q2(dy_a)),
            "dy_h_net20_pct": str(q2(dy_h_net20)),
            "fcfe_surplus_yi": str(q2(fcfe_surplus)),
        })
    matrix_a.append(row)

# 锚定核心格校验：592.04 * 65% = 384.83亿 (1.760元, +71.54亿盈余)；592.04 * 75% = 444.03亿 (2.031元, +12.34亿盈余)
check("矩阵A_基准65%分红(亿)", D(matrix_a[2]["cells"][0]["div_tot_yi"]), D("384.83"), Decimal("0.01"))
check("矩阵A_基准75%分红(亿)", D(matrix_a[2]["cells"][2]["div_tot_yi"]), D("444.03"), Decimal("0.01"))
check("矩阵A_基准75%相对FCFE盈余(亿)", D(matrix_a[2]["cells"][2]["fcfe_surplus_yi"]), D("12.34"), Decimal("0.02"))

# 矩阵 B：“分红降档 × 市场要求股息率重定价”双杀传导矩阵
# 基准新神华 CAS EPS = 592.04 亿 / 218.6643 亿股 = 2.7075 元/股；BVPS = 20.5943 元
eps_b = CAS_TTM_B_YI * D("1e8") / SHARES_TOT
check("新神华基准EPS(元)", q4(eps_b), D("2.7075"), Decimal("0.0001"))

payout_b_grid = [D("0.75"), D("0.70"), D("0.65"), D("0.60")]
req_dy_a_grid = [D("0.0391"), D("0.0450"), D("0.0500"), D("0.0550")]
req_dy_h_grid = [D("0.0558"), D("0.0625"), D("0.0700"), D("0.0775")]  # 税前：对应20%税后 4.46% / 5.00% / 5.60% / 6.20%

matrix_b_a = []
matrix_b_h = []
for po in payout_b_grid:
    dps_cond = eps_b * po
    row_a = {"payout_pct": str(q2(po * D("100"))), "dps_cny": str(q3(dps_cond)), "cells": []}
    row_h = {"payout_pct": str(q2(po * D("100"))), "dps_cny": str(q3(dps_cond)), "cells": []}
    for dy_a in req_dy_a_grid:
        p_a_cond = dps_cond / dy_a
        pb_a_cond = p_a_cond / BVPS_PF
        chg_a = (p_a_cond / PRICE_A - D("1")) * D("100")
        row_a["cells"].append({
            "req_dy_a_pct": str(q2(dy_a * D("100"))),
            "implied_price_cny": str(q2(p_a_cond)),
            "implied_pb": str(q2(pb_a_cond)),
            "chg_vs_curr_pct": str(q2(chg_a)),
        })
    for dy_h in req_dy_h_grid:
        p_h_cny_cond = dps_cond / dy_h
        p_h_hkd_cond = p_h_cny_cond / FX_HKD_CNY
        pb_h_cond = p_h_cny_cond / BVPS_PF
        chg_h = (p_h_hkd_cond / PRICE_H_HKD - D("1")) * D("100")
        row_h["cells"].append({
            "req_dy_h_gross_pct": str(q2(dy_h * D("100"))),
            "req_dy_h_net20_pct": str(q2(dy_h * D("80"))),
            "implied_price_hkd": str(q2(p_h_hkd_cond)),
            "implied_pb": str(q2(pb_h_cond)),
            "chg_vs_curr_pct": str(q2(chg_h)),
        })
    matrix_b_a.append(row_a)
    matrix_b_h.append(row_h)

# 检验基准格：若分红率由 75% 降档至 65%（DPS 1.760元）且 A 股要求股息率回升至 5 年 P25 的 5.50%，条件隐含 A 股价 32.00 元（PB 1.55x，-37.71%）
check("矩阵B_A股65%×5.50%隐含价(元)", D(matrix_b_a[2]["cells"][3]["implied_price_cny"]), D("32.00"), Decimal("0.05"))
check("矩阵B_H股65%×7.00%隐含价(港元)", D(matrix_b_h[2]["cells"][2]["implied_price_hkd"]), D("29.39"), Decimal("0.05"))

# 额外核对 2026 关键日期行情
with open(HIST_JSON, "r", encoding="utf-8") as f:
    hdata = json.load(f)
a_map = {r[0]: r for r in hdata["sh601088_daily_2026"]}
h_map = {r[0]: r for r in hdata["hk01088_daily_2026"]}
key_dates = ["2026-03-16", "2026-04-07", "2026-10-08", "2026-11-26", "2026-11-27", "2026-12-01", "2026-12-04", "2026-12-24"]
event_prices = {}
for dt in key_dates:
    event_prices[dt] = {
        "a_close": a_map[dt][2] if dt in a_map else None,
        "h_close": h_map[dt][2] if dt in h_map else None,
        "h_low": h_map[dt][4] if dt in h_map else None,
    }
check("11-26前夜A股收52周高点", D(event_prices["2026-11-26"]["a_close"]), D("53.000"), Decimal("0.001"))
check("11-26前夜H股收盘", D(event_prices["2026-11-26"]["h_close"]), D("41.280"), Decimal("0.001"))
check("12-04H股盘中低点", D(event_prices["2026-12-04"]["h_low"]), D("38.220"), Decimal("0.001"))

passed = sum(1 for a in assertions if a["passed"])
failed = len(assertions) - passed

out_payload = {
    "meta": {
        "company": "中国神华（601088.SH / 01088.HK）",
        "chapter": "第5章：央企治理、三连发股复盘、高管换血与分红可持续性审计",
        "benchmark_date": "2026-12-24",
        "precision": "Decimal(28) ROUND_HALF_UP",
        "total_assertions": len(assertions),
        "passed": passed,
        "failed": failed,
    },
    "module1_equity_placements_and_buyback": {
        "cum_dilution_pct": str(q2(cum_dilute_pct)),
        "stages": stages,
        "a_supp_fee_yuan": str(q2(supp_fee)),
        "a_supp_net_yi": str(q2(supp_net / D("1e8"))),
        "a_supp_fee_rate_pct": str(q3(supp_fee_rate_pct)),
        "a_supp_ins_soes_pct": str(q2(ins_soes_pct)),
        "four_party_entry_comparison": [
            {
                "party": "控股股东资本控股(23-10~24-10增持)",
                "price_cny": str(q2(cap_avg_cost)),
                "shares_wan": str(q2(cap_add_shares / D("1e4"))),
                "amt_yi": str(q2(cap_add_amt / D("1e8"))),
                "lockup": "无增持锁定(已履行完毕)",
                "cum_div_cny": str(cap_cum_div),
                "tot_return_to_261224_pct": str(q2(cap_tot_ret_pct)),
            },
            {
                "party": "控股股东国家能源集团(26-03对价A股)",
                "price_cny": str(neg_issue_price),
                "shares_wan": str(q2(NEW_A_ASSET / D("1e4"))),
                "amt_yi": str(q2(neg_issue_amt / D("1e8"))),
                "lockup": "36个月(2029-03-16到期)",
                "cum_div_cny": str(DPS_TTM),
                "tot_return_to_261224_pct": str(q2(neg_tot_ret_pct)),
                "paper_gain_yi": str(q2(neg_paper_gain_yi)),
                "div_received_yi": str(q2(neg_div_rec_yi)),
            },
            {
                "party": "13家机构投资者(26-04配套定增A股)",
                "price_cny": str(supp_price),
                "shares_wan": str(q2(NEW_A_SUPP / D("1e4"))),
                "amt_yi": str(q2(sum_p_amt / D("1e8"))),
                "lockup": "6个月(2026-10-08已解禁)",
                "cum_div_cny": str(DPS_TTM),
                "tot_return_to_261224_pct": str(q2(supp_tot_ret_pct)),
                "div_received_yi": str(q2(supp_div_rec_yi)),
            },
            {
                "party": "独立第三方承配人(26-12-01配售H股)",
                "price_hkd": str(h_place_price_hkd),
                "price_cny": str(q4(h_place_price_cny)),
                "shares_wan": str(q2(NEW_H_PLACE / D("1e4"))),
                "amt_hkd_yi": str(q2(h_place_gross_hkd)),
                "amt_cny_yi": str(q2(h_place_net_cny_yi)),
                "lockup": "无股票禁售(公司发行禁售90天至2027-03-01)",
                "cum_div_cny": "0.00",
                "tot_return_to_261224_pct": str(q2(h_place_ret_pct)),
            },
        ],
        "h_placement_negative_arbitrage": {
            "net_price_hkd": str(q2(h_place_net_price_hkd)),
            "net_price_cny": str(q2(h_place_net_price_cny)),
            "fee_hkd_wan": str(q2(h_place_fee_hkd * D("1e4"))),
            "fee_rate_pct": str(q3(h_place_fee_rate_pct)),
            "disc_vs_1126_h_pct": str(q2(disc_vs_h1126)),
            "disc_vs_5d_h_pct": str(q2(disc_vs_h5d)),
            "disc_vs_1126_a_pct": str(q2(disc_vs_a1126)),
            "eq_div_cost_pct": str(q2(eq_cost_pct)),
            "debt_rate_pretax_pct": str(q2(debt_rate_pretax * D("100"))),
            "debt_cost_aftertax_etr_pct": str(q2(debt_cost_aftertax_etr)),
            "debt_cost_aftertax_25_pct": str(q2(debt_cost_aftertax_25)),
            "inc_annual_div_yi": str(q2(inc_div_yi)),
            "saved_aftertax_int_full_yi": str(q2(saved_int_aftertax_full_yi)),
            "saved_aftertax_int_90_yi": str(q2(saved_int_aftertax_90_yi)),
            "net_annual_cash_drag_full_yi": str(q2(net_cash_drag_full_yi)),
            "net_annual_cash_drag_90_yi": str(q2(net_cash_drag_90_yi)),
        },
        "mandate_and_buyback_paradox": {
            "h_mandate_total_shares": str(mandate_total),
            "h_mandate_used_pct": str(q2(mandate_used_pct)),
            "h_mandate_rem_shares": str(mandate_rem),
            "rem_dilute_tot_pct": str(q2(rem_dilute_tot_pct)),
            "rem_dilute_h_pct": str(q2(rem_dilute_h_pct)),
            "lockup_end_date": lockup_end_str,
            "buyback_2020_shares": str(bb_2020),
            "h_place_vs_2020_bb_x": str(q2(place_vs_bb_x)),
            "curr_10pct_h_bb_cny_yi": str(q2(bb_10pct_cny_yi)),
        },
        "event_prices": event_prices,
    },
    "module2_agm_egm_voting": {
        "h_att_24agm_pct": str(q2(h_att_24agm)),
        "h_att_25agm_pct": str(q2(h_att_25agm)),
        "h_att_jump_x": str(q2(h_att_jump_x)),
        "h_att_26egm1_pct": str(q2(h_att_26egm1)),
        "h_share_of_tot_att_25agm_pct": str(q2(h_share_of_tot_att_25agm)),
        "h_indep_weight_rpt_25agm_pct": str(q2(h_indep_weight_pct)),
        "max_h_pct_of_total": str(q2(max_h_veto_pct)),
        "meetings_summary": meetings_summary,
    },
    "module3_executives_and_compensation": {
        "chairman_vacant_days": vacant_days,
        "chairman_vacant_months": str(vacant_months.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)),
        "comp_history": [
            {"year": "2023", "total_wan": str(pay_2023_wan), "cas_np_yi": "596.94", "bp_of_np": str(q2(pay_pct_np_23_bp))},
            {"year": "2024", "total_wan": str(pay_2024_wan), "cas_np_yi": "586.71", "bp_of_np": str(q2(pay_pct_np_24_bp))},
            {"year": "2025", "total_wan": str(pay_2025_wan), "cas_np_yi": "528.49", "bp_of_np": str(q2(pay_pct_np_25_bp))},
        ],
    },
    "module4_non_competition_and_rpt": {
        "pre_restruct_carveout_bv_yi": str(q2(pre_carve_bv_yi)),
        "pre_restruct_carveout_np_yi": str(q2(pre_carve_np_yi)),
        "coal_rpt_25_share_orig_pct": str(q2(coal_rpt_25_share_orig_pct)),
        "coal_rpt_27_cap_share_new_pct": str(q2(coal_rpt_27_cap_share_pct)),
        "coal_rpt_29_cap_share_new_pct": str(q2(coal_rpt_29_cap_share_pct)),
        "factoring_cap_jump_x": str(q2(fact_cap_27_29 / fact_cap_25)),
        "factoring_co_25_lev_pct": str(q2(fact_lev_25)),
        "factoring_co_25_roe_pct": str(q2(fact_roe_25)),
        "shenhua_fact_share_of_co_asset_pct": str(q2(fact_sh_share_of_asset_pct)),
        "fc_25ye_rest_over_old_cap_yi": str(q2(fc_25ye_rest - fc_cap_old)),
        "fc_26h1_over_new_cap_yi": str(q2(fc_26h1 - fc_cap_new)),
    },
    "module5_dividend_history_and_fy25_illusion": {
        "div_history": div_history,
        "sum_cas_15_25_yi": str(sum_cas_15_25),
        "sum_ifrs_15_25_yi": str(sum_ifrs_15_25),
        "sum_reg_div_15_25_yi": str(sum_reg_div_15_25),
        "sum_all_div_15_25_yi": str(sum_all_div_15_25),
        "avg_reg_payout_cas_15_25_pct": str(q2(avg_reg_payout_cas_15_25)),
        "avg_all_payout_cas_15_25_pct": str(q2(avg_all_payout_cas_15_25)),
        "fy25_breakdown": {
            "mid_exact_yi": str(q2(fy25_mid_exact)),
            "fin_exact_yi": str(q2(fy25_fin_exact)),
            "tot_exact_yi": str(q2(fy25_tot_exact)),
            "headline_payout_cas_pct": str(q2(fy25_payout_headline)),
            "new_a_shares_div_yi": str(q2(fy25_new_a_div_yi)),
            "neg_new_shares_div_yi": str(q2(fy25_neg_new_div_yi)),
            "supp_new_shares_div_yi": str(q2(fy25_supp_new_div_yi)),
            "orig_base_div_yi": str(q2(fy25_orig_base_div_yi)),
            "orig_base_payout_cas_pct": str(q2(fy25_orig_payout_pct)),
            "illusion_gap_pp": str(q2(fy25_illusion_pp)),
            "dps_yoy_chg_pct": str(q2(dps_24_to_25_chg_pct)),
        },
        "h1_26_div_yi": str(q2(h1_26_div_exact)),
        "h1_26_payout_cas_pct": str(q2(h1_26_div_exact / h1_26_cas_np * D("100"))),
        "h1_26_payout_ifrs_pct": str(q2(h1_26_div_exact / h1_26_ifrs_np * D("100"))),
        "maint_201_dps_cash_after_h_place_yi": str(q2(maint_201_cash_yi)),
    },
    "module6_sensitivity_matrices": {
        "matrix_a_dividend_vs_fcfe": matrix_a,
        "matrix_b_double_kill_a": matrix_b_a,
        "matrix_b_double_kill_h": matrix_b_h,
    },
    "assertions": assertions,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out_payload, f, ensure_ascii=False, indent=2)

print(f"Total assertions: {len(assertions)}, Passed: {passed}, Failed: {failed}")
for a in assertions:
    if not a["passed"]:
        print("FAIL:", a)
