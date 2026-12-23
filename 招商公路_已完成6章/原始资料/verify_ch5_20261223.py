#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
招商公路（001965.SZ）第五章｜央企治理、高管换防、关联生态与筹码结构审计
纯标准库 28 位 Decimal 零残差校验脚本。
"""
import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = Decimal
BASE_DIR = Path(__file__).resolve().parent
OUT_JSON = BASE_DIR / "招商公路_第五章央企治理高管换防关联生态与筹码审计复算_20261223.json"

CHECKS = []


def check(name: str, cond: bool, detail: str = ""):
    CHECKS.append({"name": name, "pass": bool(cond), "detail": detail})
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")


def r2(x: Decimal) -> float:
    return float(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def r4(x: Decimal) -> float:
    return float(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def pct(num: Decimal, den: Decimal) -> Decimal:
    return (num / den) * D("100")


# ============================================================
# 0. 冻结基准锚（对齐立项与第 1-4 章）
# ============================================================
PX_CLOSE = D("10.66")
TOTAL_SHARES = D("6795094992")
TOTAL_SHARES_PRE_CANCEL = D("6820337394")
BUYBACK_SHARES = D("25242402")
BUYBACK_CASH = D("310009184.90")  # 不含印花税/佣金
BUYBACK_MAX_PX = D("13.40")
BUYBACK_MIN_PX = D("10.12")
BUYBACK_PLAN_LOW = D("310000000")
BUYBACK_PLAN_HIGH = D("618000000")
BUYBACK_LOAN_CAP = D("432600000")

MCAP = (TOTAL_SHARES * PX_CLOSE) / D("1e8")  # 亿元
EQ_ATTRIB_26Q3 = D("773.1192")
PERP_26Q3 = D("73.1637")
EQ_COMMON_26Q3 = D("699.9555")
EQ_ATTRIB_25YE = D("742.7755056265")  # 74,277,550,562.65 元
EQ_TOTAL_25YE = D("916.3126602144")   # 91,631,266,021.44 元
PERP_25YE = D("53.2306452054")
EQ_COMMON_25YE = EQ_ATTRIB_25YE - PERP_25YE
TOTAL_ASSETS_25YE = D("1624.1843355348")

NP_ATTRIB_FY23 = D("67.6665")
NP_ATTRIB_FY24 = D("53.2224")
NP_ATTRIB_FY25 = D("46.1017")
CORE_ATTRIB_FY23 = D("50.9500")
CORE_ATTRIB_FY24 = D("48.5750")
CORE_ATTRIB_FY25 = D("45.2668")
DIV_FY25_TOTAL = D("25.3457")  # 0.373 * 67.95094992

check("股本注销闭合", TOTAL_SHARES_PRE_CANCEL - BUYBACK_SHARES == TOTAL_SHARES,
      f"{TOTAL_SHARES_PRE_CANCEL - BUYBACK_SHARES} vs {TOTAL_SHARES}")
check("总市值锚_724.3571亿", abs(MCAP - D("724.3571")) < D("0.0001"), f"{MCAP:.4f}")
check("普通股净资产26Q3闭合", EQ_ATTRIB_26Q3 - PERP_26Q3 == EQ_COMMON_26Q3,
      f"{EQ_ATTRIB_26Q3 - PERP_26Q3} vs {EQ_COMMON_26Q3}")

# ============================================================
# 1. 股权控制链、五期股东演变与真浮盘穿透
# ============================================================
holders_timeline = {
    "2023YE": {
        "total_holders": 28583,
        "cmg": D("4241425880"),
        "shudao": D("393700787"),
        "citic_fa": D("358330000"),  # 当时称中国华融资产管理股份有限公司
        "jingjintang": D("179184167"),
        "shoufa": D("81890951"),
        "chengtong": D("0"),
        "taikang_fh": D("230314961"),
        "taikang_ct": D("98425197"),
        "taikang_grp_fh": D("39370079"),  # 团体分红
        "chinalife_ct": D("0"),  # 未进前十
        "chinalife_fh": D("0"),
        "hkscc": D("54818987"),
        "picc_prop": D("29843366"),
    },
    "2024YE": {
        "total_holders": 30793,
        "cmg": D("4241425880"),
        "shudao": D("393700787"),
        "citic_fa": D("358330000"),
        "jingjintang": D("179184167"),
        "shoufa": D("81890951"),
        "chengtong": D("0"),
        "taikang_fh": D("198543864"),
        "taikang_ct": D("84847805"),
        "taikang_grp_fh": D("0"),  # 已退出前十
        "chinalife_ct": D("89685828"),
        "chinalife_fh": D("41838226"),
        "hkscc": D("104445933"),
    },
    "2025YE": {
        "total_holders": 44232,
        "cmg": D("4241425880"),
        "shudao": D("393700787"),
        "citic_fa": D("358330000"),
        "jingjintang": D("179184167"),
        "shoufa": D("81890951"),
        "chengtong": D("0"),
        "taikang_fh": D("112363863"),
        "taikang_ct": D("48024054"),
        "chinalife_ct": D("153135359"),
        "chinalife_fh": D("50267828"),
        "hkscc": D("87161206"),
    },
    "2026H1": {
        "total_holders": 38166,
        "cmg": D("4241425880"),
        "shudao": D("393700787"),
        "citic_fa": D("358330000"),
        "jingjintang": D("179184167"),
        "shoufa": D("81890951"),
        "chengtong": D("61570052"),
        "taikang_fh": D("112363863"),
        "taikang_ct": D("0"),  # 已跌出前十（<5,561万股）
        "chinalife_ct": D("164012447"),
        "chinalife_fh": D("55611862"),
        "hkscc": D("76959722"),
    },
    "2026Q3": {
        "total_holders": 38532,
        "cmg": D("4241425880"),
        "shudao": D("393700787"),
        "citic_fa": D("358330000"),
        "jingjintang": D("179184167"),
        "shoufa": D("81890951"),
        "chengtong": D("61570052"),
        "taikang_fh": D("112363863"),
        "taikang_ct": D("0"),
        "chinalife_ct": D("161190547"),
        "chinalife_fh": D("55611862"),
        "hkscc": D("80657879"),
    },
}

q3 = holders_timeline["2026Q3"]
locked_6_shares = q3["cmg"] + q3["shudao"] + q3["citic_fa"] + q3["jingjintang"] + q3["shoufa"] + q3["chengtong"]
top10_shares_q3 = locked_6_shares + q3["chinalife_ct"] + q3["chinalife_fh"] + q3["taikang_fh"] + q3["hkscc"]
mkt_float_shares = TOTAL_SHARES - locked_6_shares
outside_top10_shares = TOTAL_SHARES - top10_shares_q3
locked_6_pct = pct(locked_6_shares, TOTAL_SHARES)
top10_pct_q3 = pct(top10_shares_q3, TOTAL_SHARES)
mkt_float_pct = pct(mkt_float_shares, TOTAL_SHARES)
outside_top10_pct = pct(outside_top10_shares, TOTAL_SHARES)

check("前十大合计股数26Q3", top10_shares_q3 == D("5725925988"), f"{top10_shares_q3}")
check("前十大占比_84.27%", abs(top10_pct_q3 - D("84.2656")) < D("0.01"), f"{top10_pct_q3:.4f}%")
check("六大国资锁定占比_78.23%", abs(locked_6_pct - D("78.2348")) < D("0.01"), f"{locked_6_pct:.4f}%")
check("市场可流通盘闭合", locked_6_shares + mkt_float_shares == TOTAL_SHARES, f"{mkt_float_shares}")
check("前十之外纯浮筹闭合", top10_shares_q3 + outside_top10_shares == TOTAL_SHARES, f"{outside_top10_shares}")

# 泰康 vs 国寿 vs 诚通 vs 回购
tk_23ye = holders_timeline["2023YE"]["taikang_fh"] + holders_timeline["2023YE"]["taikang_ct"] + holders_timeline["2023YE"]["taikang_grp_fh"]
tk_2411 = D("341016787")  # 2024-11-28 公告降至 4.99%
tk_2412 = D("339659438")  # 2024-12-24 减持计划完毕 4.98%
tk_24ye = holders_timeline["2024YE"]["taikang_fh"] + holders_timeline["2024YE"]["taikang_ct"]
tk_25ye = holders_timeline["2025YE"]["taikang_fh"] + holders_timeline["2025YE"]["taikang_ct"]
tk_26q3_vis = holders_timeline["2026Q3"]["taikang_fh"]  # 传统账户跌出前十(<55,611,862)
tk_vis_drop_from_23ye = tk_23ye - tk_26q3_vis
tk_vis_drop_from_2411 = tk_2411 - tk_26q3_vis
tk_exact_drop_23ye_to_25ye = tk_23ye - tk_25ye

cl_24ye = holders_timeline["2024YE"]["chinalife_ct"] + holders_timeline["2024YE"]["chinalife_fh"]
cl_25ye = holders_timeline["2025YE"]["chinalife_ct"] + holders_timeline["2025YE"]["chinalife_fh"]
cl_26h1 = holders_timeline["2026H1"]["chinalife_ct"] + holders_timeline["2026H1"]["chinalife_fh"]
cl_26q3 = holders_timeline["2026Q3"]["chinalife_ct"] + holders_timeline["2026Q3"]["chinalife_fh"]

buyback_avg_px = BUYBACK_CASH / BUYBACK_SHARES
buyback_mtm_loss_pct = (PX_CLOSE / buyback_avg_px - D("1")) * D("100")
buyback_mtm_loss_yi = (BUYBACK_SHARES * (PX_CLOSE - buyback_avg_px)) / D("1e8")
buyback_exec_ratio = pct(BUYBACK_CASH, BUYBACK_PLAN_HIGH)
buyback_vs_plan_low = BUYBACK_CASH - BUYBACK_PLAN_LOW
buyback_vs_tk_drop = pct(BUYBACK_SHARES, tk_exact_drop_23ye_to_25ye)

check("泰康23YE可见三账户", tk_23ye == D("368110237"), f"{tk_23ye}")
check("泰康23YE至25YE可见净减仓", tk_exact_drop_23ye_to_25ye == D("207722320"), f"{tk_exact_drop_23ye_to_25ye}")
check("泰康24-11至26Q3单账户可见差", tk_vis_drop_from_2411 == D("228652924"), f"{tk_vis_drop_from_2411}")
check("国寿24YE至26Q3累计增持", cl_26q3 - cl_24ye == D("85278355"), f"{cl_26q3 - cl_24ye}")
check("国寿26Q3合计持股占比_3.19%", abs(pct(cl_26q3, TOTAL_SHARES) - D("3.1906")) < D("0.01"), f"{pct(cl_26q3, TOTAL_SHARES):.4f}%")
check("回购均价_12.28元", abs(buyback_avg_px - D("12.2813")) < D("0.001"), f"{buyback_avg_px:.4f}")
check("回购浮亏约-13.2%", abs(buyback_mtm_loss_pct - D("-13.2017")) < D("0.05"), f"{buyback_mtm_loss_pct:.4f}%")
check("回购卡下限执行", D("0") < buyback_vs_plan_low < D("10000"), f"超下限仅 {buyback_vs_plan_low:.2f} 元")
check("回购额占上限比_50.16%", abs(buyback_exec_ratio - D("50.1633")) < D("0.01"), f"{buyback_exec_ratio:.4f}%")

# 蜀道资本质押
shudao_shares = D("393700787")
shudao_pledged_23ye = D("98425000")
shudao_pledged_24ye = D("53149606")
shudao_pledged_2511 = D("177165354")
shudao_pledge_ratio = pct(shudao_pledged_2511, shudao_shares)
shudao_pledge_total_pct = pct(shudao_pledged_2511, TOTAL_SHARES)
shudao_pledge_mv_yi = (shudao_pledged_2511 * PX_CLOSE) / D("1e8")
shudao_total_mv_yi = (shudao_shares * PX_CLOSE) / D("1e8")
check("蜀道质押比例_45.00%", abs(shudao_pledge_ratio - D("45.0000")) < D("0.001"), f"{shudao_pledge_ratio:.4f}%")
check("蜀道质押占总股本_2.61%", abs(shudao_pledge_total_pct - D("2.6073")) < D("0.01"), f"{shudao_pledge_total_pct:.4f}%")

# 股东户数变化
holders_chg_23_to_25 = pct(D(44232 - 28583), D(28583))
holders_chg_25_to_26q3 = pct(D(38532 - 44232), D(44232))
check("股东户数23YE->25YE增54.7%", abs(holders_chg_23_to_25 - D("54.7493")) < D("0.05"), f"{holders_chg_23_to_25:.2f}%")

# ============================================================
# 2. 10 场股东会独立投票图谱与“9.44 亿铁票垫”破案
# ============================================================
# 校验固定大股东与现场中小股东结构：
SHUDAO_CITIC = q3["shudao"] + q3["citic_fa"]
SCENE_SMALL_FIXED = D("192199064")  # 2026EGM3/4/5 连续三场分毫不差（7名现场中小股东）
IRON_CUSHION_NON_CMG = SHUDAO_CITIC + SCENE_SMALL_FIXED  # 非关联铁票垫（不含招商局集团）

check("非关联>5%大股东恒等式", SHUDAO_CITIC == D("752030787"), f"{SHUDAO_CITIC}")
check("现场7名中小股东+京津塘基准差", SCENE_SMALL_FIXED - q3["jingjintang"] == D("13014897"),
      f"比天津京津塘多 {SCENE_SMALL_FIXED - q3['jingjintang']} 股")
check("非关联铁票垫合计_9.44亿股", IRON_CUSHION_NON_CMG == D("944229851"), f"{IRON_CUSHION_NON_CMG}")

# 验证 2026EGM3 / EGM4 / EGM5 出席股数闭合
check("2026EGM3无回避出席闭合",
      D("5262249296") - D("268792629") == q3["cmg"] + SHUDAO_CITIC,
      f"{D('5262249296') - D('268792629')} vs {q3['cmg'] + SHUDAO_CITIC}")
check("2026EGM4回避出席闭合",
      D("1029854422") - D("277823635") == SHUDAO_CITIC,
      f"{D('1029854422') - D('277823635')} vs {SHUDAO_CITIC}")
check("2026EGM5回避出席闭合",
      D("1027967002") - D("275936215") == SHUDAO_CITIC,
      f"{D('1027967002') - D('275936215')} vs {SHUDAO_CITIC}")
check("2026EGM3现场与EGM4现场差=招商局集团",
      D("4827325731") - D("585899851") == q3["cmg"],
      f"{D('4827325731') - D('585899851')} vs {q3['cmg']}")
check("2026EGM4现场=蜀道+现场7中小",
      SHUDAO_CITIC - q3["citic_fa"] + SCENE_SMALL_FIXED == D("585899851"),
      f"蜀道 {q3['shudao']} + 现场7中小 {SCENE_SMALL_FIXED} = {q3['shudao'] + SCENE_SMALL_FIXED}")

meetings_raw = [
    # (meeting, date, recuse_cmg, total_att, small_att, net_small_att, proposal, tot_for, tot_ag, tot_abs, sm_for, sm_ag, sm_abs)
    ("2024EGM2", "2024-11-01", False, 5437827717, 77430263, None, "修订公司章程", 5437748396, 36565, 42756, 77350942, 36565, 42756),
    ("2024EGM2", "2024-11-01", False, 5437827717, 77430263, None, "回购方案_目的", 5436467969, 1328048, 31700, 76070515, 1328048, 31700),
    ("2024EGM2", "2024-11-01", False, 5437827717, 77430263, None, "回购方案_价格区间", 5436458569, 1350248, 18900, 76061115, 1350248, 18900),
    ("2024AGM", "2025-06-06", False, 5323807842, 330351175, None, "2024利润分配预案", 5323152136, 613297, 42409, 329695469, 613297, 42409),
    ("2024AGM", "2025-06-06", False, 5323807842, 330351175, None, "2024董事会工作报告", 5322939336, 706997, 161509, 329482669, 706997, 161509),
    ("2025EGM2", "2025-07-31", False, 5253730384, 260273717, None, "申请注册发行债务融资工具", 5206213663, 44434695, 3082026, 212756996, 44434695, 3082026),
    ("2025EGM2", "2025-07-31", False, 5253730384, 260273717, None, "修订公司章程(取消监事会)", 5211821156, 41574028, 335200, 218364489, 41574028, 335200),
    ("2025EGM3", "2025-11-11", False, 5263557682, 270101015, None, "续聘毕马威2025审计", 5262343959, 985354, 228369, 268887292, 985354, 228369),
    ("2025EGM3", "2025-11-11", False, 5263557682, 270101015, None, "修订股东会议事规则", 5206267608, 57125205, 164869, 212810941, 57125205, 164869),
    ("2025EGM3", "2025-11-11", False, 5263557682, 270101015, None, "修订董事会议事规则", 5206030208, 57351905, 175569, 212573541, 57351905, 175569),
    ("2025EGM3", "2025-11-11", False, 5263557682, 270101015, None, "修订独立董事工作制度", 5203585708, 59806705, 165269, 210129041, 59806705, 165269),
    ("2025EGM3", "2025-11-11", False, 5263557682, 270101015, None, "修订信息披露事务制度", 5203830070, 59569043, 158569, 210373403, 59569043, 158569),
    ("2025EGM3", "2025-11-11", False, 5263557682, 270101015, None, "修订募集资金管理制度", 5203811370, 59586143, 160169, 210354703, 59586143, 160169),
    ("2025EGM3", "2025-11-11", False, 5263557682, 270101015, None, "修订对外担保管理制度", 5203779470, 59642043, 136169, 210322803, 59642043, 136169),
    ("2026EGM1", "2026-01-08", False, 5284962469, 291505802, None, "第四届独董津贴", 5282862226, 1901734, 198509, 289405559, 1901734, 198509),
    ("2026EGM1", "2026-01-08", False, 5284962469, 291505802, None, "购买董高责任险", 5283047826, 1613234, 301409, 289591159, 1613234, 301409),
    ("2025AGM", "2026-06-05", False, 5297316572, 303859905, None, "2025年度报告/董事报告", 5296032694, 1130869, 153009, 302576027, 1130869, 153009),
    ("2025AGM", "2026-06-05", False, 5297316572, 303859905, None, "2025利润分配/规划", 5295961900, 1338563, 16109, 302505233, 1338563, 16109),
    ("2026EGM2", "2026-06-23", False, 5264876338, 271419671, None, "注册储架公司债100亿", 5264457675, 370200, 48463, 271001008, 370200, 48463),
    ("2026EGM2", "2026-06-23", False, 5264876338, 271419671, None, "修订关联交易管理制度", 5212784413, 51347007, 744918, 219327746, 51347007, 744918),
    ("2026EGM2", "2026-06-23", False, 5264876338, 271419671, None, "董高薪酬管理制度", 5264318897, 427300, 130141, 270862230, 427300, 130141),
    ("2026EGM2", "2026-06-23", False, 5264876338, 271419671, None, "2026董高薪酬方案", 5264064883, 671714, 139741, 270608216, 671714, 139741),
    ("2026EGM3", "2026-09-09", False, 5262249296, 268792629, 76593565, "续聘毕马威2026审计", 5260325445, 1642536, 281315, 266868778, 1642536, 281315),
    ("2026EGM4", "2026-11-13", True, 1029854422, 277823635, 85624571, "财司金融服务协议100亿", 986235847, 43559806, 58769, 234205060, 43559806, 58769),
    ("2026EGM4", "2026-11-13", True, 1029854422, 277823635, 85624571, "招商银行存贷款70/120亿", 1029594256, 198699, 61467, 277563469, 198699, 61467),
    ("2026EGM5", "2026-12-22", True, 1027967002, 275936215, 83737151, "招商租赁50亿关联交易", 1027736467, 196766, 33769, 275705680, 196766, 33769),
]

voting_results = []
for m in meetings_raw:
    mt, dt, rec, tot_a, sm_a, net_a, prop, t_f, t_g, t_ab, s_f, s_g, s_ab = m
    check(f"总票闭合_{mt}_{prop[:6]}", t_f + t_g + t_ab == tot_a, f"{t_f+t_g+t_ab} vs {tot_a}")
    check(f"中小票闭合_{mt}_{prop[:6]}", s_f + s_g + s_ab == sm_a, f"{s_f+s_g+s_ab} vs {sm_a}")
    tot_for_pct = pct(D(t_f), D(tot_a))
    sm_opp_pct = pct(D(s_g), D(sm_a))
    sm_opp_abs_pct = pct(D(s_g + s_ab), D(sm_a))
    # 若该场次披露了精确网络中小股数（2026EGM3/4/5），计算纯网络反对率；其余用剥离 192,199,064 估算标注
    est_net_den = D(net_a) if net_a is not None else (D(sm_a) - SCENE_SMALL_FIXED if D(sm_a) > SCENE_SMALL_FIXED else None)
    net_opp_pct = pct(D(s_g), est_net_den) if est_net_den and est_net_den > 0 else None
    voting_results.append({
        "meeting": mt,
        "date": dt,
        "recuse_cmg": rec,
        "proposal": prop,
        "total_attend": tot_a,
        "small_attend": sm_a,
        "net_small_attend": net_a,
        "total_for_pct": r4(tot_for_pct),
        "small_against_shares": s_g,
        "small_abstain_shares": s_ab,
        "small_against_pct": r4(sm_opp_pct),
        "small_against_plus_abs_pct": r4(sm_opp_abs_pct),
        "net_small_against_pct_exact_or_est": r4(net_opp_pct) if net_opp_pct is not None else None,
        "is_exact_net": net_a is not None,
    })

# 关键反差断言：2026EGM4 财司协议纯网络反对率超 50%！
egm4_fc = [v for v in voting_results if v["meeting"] == "2026EGM4" and "财司" in v["proposal"]][0]
check("2026EGM4财司纯网络反对超50%", egm4_fc["net_small_against_pct_exact_or_est"] > 50.8,
      f"{egm4_fc['net_small_against_pct_exact_or_est']}%")
check("2026EGM4招行中小反对<0.1%",
      [v for v in voting_results if v["meeting"] == "2026EGM4" and "招商银行" in v["proposal"]][0]["small_against_pct"] < 0.1,
      "ok")
check("2026EGM5招商租赁中小反对<0.1%",
      [v for v in voting_results if v["meeting"] == "2026EGM5"][0]["small_against_pct"] < 0.1,
      "ok")

# 2025EGM2 临时提案：中信金融资产提名李博被否决（重大独立治理实证！）
libo_for = D("1724581445")
libo_tot = D("5253730384")
libo_pct = pct(libo_for, libo_tot)
song_for = D("4891083710")
song_pct = pct(song_for, libo_tot)
check("李博获票_32.83%_未过半", abs(libo_pct - D("32.8258")) < D("0.01"), f"{libo_pct:.4f}%")
check("李博获票<=招商局集团缺席后剩余票", libo_tot - song_for == D("362646674"),
      f"宋嵘差额 {libo_tot - song_for} 股(近中信金融资产 358,330,000 股!)")

# 2026EGM2 关联交易管理制度纯网络反对率估算
egm2_rp = [v for v in voting_results if v["meeting"] == "2026EGM2" and "关联交易" in v["proposal"]][0]
check("2026EGM2关联交易制度中小反对>18%", egm2_rp["small_against_pct"] > 18.9, f"{egm2_rp['small_against_pct']}%")
check("2026EGM2关联交易制度估计网络反对>64%", egm2_rp["net_small_against_pct_exact_or_est"] > 64.0,
      f"{egm2_rp['net_small_against_pct_exact_or_est']}%")

# 2025EGM3 六项治理制度中小反对 21.15%–22.14%
egm3_indep = [v for v in voting_results if v["meeting"] == "2025EGM3" and "独立董事" in v["proposal"]][0]
check("2025EGM3独董制度中小反对>22%", egm3_indep["small_against_pct"] > 22.1, f"{egm3_indep['small_against_pct']}%")

# ============================================================
# 3. 董事会席位、高管薪酬与 2019 期权激励全史
# ============================================================
board_seats = {
    "total": 12,
    "cmg_related": 5,  # 宋嵘、杨旭东(注:公告称无关联关系但系招商公路总经理)、张华(交科董事长)、蔡昀、薛志旺（注：关联交易表决时5人全部回避！）
    "cmg_exec_recuse_count": 5,  # 5人回避
    "strategic_shareholder_seats": 3,  # 王永磊(蜀道资本)、赵晶晶(中信金融资产)、王胜伟(泰康资产!)
    "independent": 4,  # 曹文炼、沈翎、周黎亮、李兴华
}
check("第四届董事会席位闭合", board_seats["cmg_related"] + board_seats["strategic_shareholder_seats"] + board_seats["independent"] == 12, "12")
check("独董占比_1/3", pct(D(4), D(12)) == D(4) / D(12) * D(100), "33.33%")

exec_comp_wan = {
    "FY23": {"headcount_paid": 14, "total_wan": D("1241.52"), "gm_yang_wan": D("177.65"), "chair_bai_wan": D("187.00"), "indep_each_wan": D("15.00")},
    "FY24": {"headcount_paid": 16, "total_wan": D("1037.50"), "gm_yang_wan": D("159.60"), "chair_bai_wan": D("168.00"), "indep_each_wan": D("15.00")},
    "FY25": {"headcount_paid": 13, "total_wan": D("999.43"), "gm_yang_wan": D("170.00"), "chair_bai_wan": D("91.29"), "indep_each_wan": D("15.00")},
}
comp_chg_23_25 = pct(exec_comp_wan["FY25"]["total_wan"] - exec_comp_wan["FY23"]["total_wan"], exec_comp_wan["FY23"]["total_wan"])
np_chg_23_25 = pct(NP_ATTRIB_FY25 - NP_ATTRIB_FY23, NP_ATTRIB_FY23)
core_np_chg_23_25 = pct(CORE_ATTRIB_FY25 - CORE_ATTRIB_FY23, CORE_ATTRIB_FY23)
yang_chg_24_25 = pct(exec_comp_wan["FY25"]["gm_yang_wan"] - exec_comp_wan["FY24"]["gm_yang_wan"], exec_comp_wan["FY24"]["gm_yang_wan"])
check("董高薪酬23->25降19.50%", abs(comp_chg_23_25 - D("-19.4995")) < D("0.05"), f"{comp_chg_23_25:.2f}%")
check("归母净利23->25降31.87%", abs(np_chg_23_25 - D("-31.8691")) < D("0.05"), f"{np_chg_23_25:.2f}%")
check("扣非净利23->25降11.15%", abs(core_np_chg_23_25 - D("-11.1545")) < D("0.05"), f"{core_np_chg_23_25:.2f}%")
check("总经理24->25涨薪+6.52%", abs(yang_chg_24_25 - D("6.5163")) < D("0.05"), f"{yang_chg_24_25:.2f}%")

# 2019 期权激励注销闭环（单位：万份）
opt_init = D("4598.98")
opt_cancel_2008 = D("20.42")
opt_cancel_2203 = D("331.64")
opt_cancel_2207 = D("101.55")
opt_after_1st_check = D("4145.37")
opt_expire_2304_unexercised = D("594.8114")
opt_cancel_2304_resign = D("285.9533")
opt_rem_2304 = D("3264.6053")
opt_cancel_2308_p2 = D("1280.96")
opt_cancel_2408_p3 = D("1983.6477")
check("期权初期至第1期注销闭合", abs((opt_init - opt_cancel_2008 - opt_cancel_2203 - opt_cancel_2207) - opt_after_1st_check) < D("0.01"), "4145.37")
check("期权第1期到期后余量闭合", abs((opt_after_1st_check - opt_expire_2304_unexercised - opt_cancel_2304_resign) - opt_rem_2304) < D("0.01"), "3264.61")
check("期权第2+3期全灭闭合", abs((opt_rem_2304 - opt_cancel_2308_p2 - opt_cancel_2408_p3)) < D("0.01"), "0.00")
opt_p2p3_fail_pct = pct(opt_cancel_2308_p2 + opt_cancel_2408_p3, opt_init)
check("期权2+3期失效占初授_70.99%", abs(opt_p2p3_fail_pct - D("70.9855")) < D("0.02"), f"{opt_p2p3_fail_pct:.2f}%")

# ============================================================
# 4. “招商系”关联生态全景穿透
# ============================================================
# 2025YE / 2026H1 / 2026Q3 资金归集与关联信贷
cash_25ye = D("100.7403")
fc_dep_25ye = D("74.3282836299")
cmb_dep_25ye = D("15.8530909618")
cm_sys_dep_25ye = fc_dep_25ye + cmb_dep_25ye
cm_sys_share_25ye = pct(cm_sys_dep_25ye, cash_25ye)

cash_26h1 = D("112.3394")
fc_dep_26h1 = D("74.21469")
cmb_dep_26h1 = D("25.872293")
cm_sys_dep_26h1 = fc_dep_26h1 + cmb_dep_26h1
cm_sys_share_26h1 = pct(cm_sys_dep_26h1, cash_26h1)

cash_26q3 = D("101.0842")
fc_dep_26q3 = D("75.93")
fc_loan_26q3 = D("33.12")
fc_share_26q3 = pct(fc_dep_26q3, cash_26q3)
fc_net_out_26q3 = fc_dep_26q3 - fc_loan_26q3
fc_net_out_25ye = fc_dep_25ye - D("38.345843")
fc_net_out_26h1 = fc_dep_26h1 - D("33.774009")

# 财司存款占财务公司总吸收存款比例
fc_total_dep_26q3 = D("410.75")
cmex_share_of_fc_dep_26q3 = pct(fc_dep_26q3, fc_total_dep_26q3)

# 招商租赁余额（2025YE & 2026H1，单位：亿元）
cm_lease_25ye = D("5.85") + D("0.180875")
cm_lease_26h1 = D("9.912475") + D("0.2740512959")
cm_lease_cap = D("50.00")

# AI 产业基金治理阈值与管理费测算（与第 2 章 JSON 严格对齐）
ai_commit_full = D("12.50")  # 2026-10-30 公告上限 50 亿 × 25%
ai_commit_phase1 = D("6.25")  # 2026-12-19 备案调整为一期 25 亿 × 25%
ai_pct_of_25ye_eq = pct(ai_commit_full, EQ_ATTRIB_25YE)  # 深交所规则：净资产 5% 股东会门槛
ai_pct_of_25ye_assets = pct(ai_commit_full, TOTAL_ASSETS_25YE)
ai_5pct_eq_threshold = EQ_ATTRIB_25YE * D("0.05")
# 按第 2 章基准口径：投资期 3 年 × 2% + 退出期 3 年 × 1.5% = 10.5% 实缴（另算 10 年一期全周期上限）
ai_mgmt_fee_base_full = ai_commit_full * (D("0.02") * 3 + D("0.015") * 3)
ai_mgmt_fee_base_p1 = ai_commit_phase1 * (D("0.02") * 3 + D("0.015") * 3)
ai_mgmt_fee_cap_10y_p1 = ai_commit_phase1 * (D("0.02") * 5 + D("0.015") * 5)  # 若5+5满额未退上限
ai_mgmt_fee_cap_15y_full = ai_commit_full * (D("0.02") * 5 + D("0.015") * 10)  # 原公告15年理论上限
# 慈善捐赠
charity_2024_wan = D("1300")
charity_2025_wan = D("1500")  # 2025-12-20 公告额度 1,500 万（25AR p.61 当期实施确认 1,300 万、营业外支出公益捐赠 1,518 万）
charity_25_reported_wan = D("1300")
charity_25_nonop_wan = D("1518")
charity_24_nonop_wan = D("1310")
charity_25_pct_np = pct(charity_25_nonop_wan / D("10000"), NP_ATTRIB_FY25)

check("招商系现金归集25YE_89.52%", abs(cm_sys_share_25ye - D("89.5187")) < D("0.02"), f"{cm_sys_share_25ye:.4f}%")
check("招商系现金归集26H1_89.09%", abs(cm_sys_share_26h1 - D("89.0933")) < D("0.02"), f"{cm_sys_share_26h1:.4f}%")
check("财司现金占比26Q3_75.12%", abs(fc_share_26q3 - D("75.1156")) < D("0.02"), f"{fc_share_26q3:.4f}%")
check("招商公路占财司总存款_18.49%", abs(cmex_share_of_fc_dep_26q3 - D("18.4857")) < D("0.05"), f"{cmex_share_of_fc_dep_26q3:.2f}%")
check("招商租赁26H1半年暴增+68.9%", abs(pct(cm_lease_26h1 - cm_lease_25ye, cm_lease_25ye) - D("68.9029")) < D("0.1"),
      f"{cm_lease_25ye:.4f} -> {cm_lease_26h1:.4f}")
check("AI基金12.5亿远低于5%股东会门槛", ai_pct_of_25ye_eq < D("5.0") and abs(ai_pct_of_25ye_eq - D("1.6829")) < D("0.01"),
      f"{ai_pct_of_25ye_eq:.4f}% vs 5% 门槛 {ai_5pct_eq_threshold:.2f} 亿")
check("AI基金10.5%费率拖累对齐第2章", ai_mgmt_fee_base_full == D("1.3125") and ai_mgmt_fee_base_p1 == D("0.65625"),
      f"全额={ai_mgmt_fee_base_full}亿, 一期={ai_mgmt_fee_base_p1}亿")
check("慈善捐赠占FY25归母净利仅0.33%", abs(charity_25_pct_np - D("0.3293")) < D("0.01"), f"{charity_25_pct_np:.4f}%")

# ============================================================
# 5. 分红规划豁免后门法律穿透（《公司章程》第168条）
# ============================================================
# 章程第168条原文：
# 重大投资计划或重大现金支出是指：公司未来十二个月内拟对外投资、收购资产的累计支出金额
# 达到或超过公司最近一期经审计净资产的百分之三十（30%）。
# 分别测算母公司归母净资产 vs 合并总净资产 vs 普通股归母净资产三种口径：
threshold_30_attrib = EQ_ATTRIB_25YE * D("0.30")
threshold_30_total = EQ_TOTAL_25YE * D("0.30")
threshold_30_common = EQ_COMMON_25YE * D("0.30")
threshold_10_attrib_min_div = D("0.10")  # 章程保底现金分红比例 10%
mature_major_capex_floor = D("0.40")     # 成熟期且有重大资金支出安排：40%（注：占“本次利润分配”比例，常被市场误读为净利润分红率）

# 2027E 极端年度现金投资支出对照（来自第1、3章：京津塘40亿 + 甬台温30亿 + AI基金一期6.25亿 + 其他10亿 = 86.25亿；
# 即便把未来12个月京津塘147亿工程总概算全额计入 + 甬台温南段改扩建等，对比 222.83 亿法定门槛！）
capex_27e_cash = D("40") + D("30") + D("6.25") + D("10")
capex_27e_plus_ap = capex_27e_cash + D("29.62")  # 叠加2026前三季新增应付账款
capex_project_total_est = D("147.03") + D("6.25")  # 京津塘全口径隐含投资额 + AI一期
capex_27e_share_of_eq = pct(capex_27e_cash, EQ_ATTRIB_25YE)
capex_27e_ap_share_of_eq = pct(capex_27e_plus_ap, EQ_ATTRIB_25YE)
capex_total_proj_share_of_eq = pct(capex_project_total_est, EQ_ATTRIB_25YE)

check("章程30%红线(归母25YE)_222.83亿", abs(threshold_30_attrib - D("222.8327")) < D("0.01"), f"{threshold_30_attrib:.4f}")
check("章程30%红线(合并25YE)_274.89亿", abs(threshold_30_total - D("274.8938")) < D("0.01"), f"{threshold_30_total:.4f}")
check("2027E现金支出未触30%章程硬豁免", capex_27e_cash < threshold_30_attrib and capex_27e_plus_ap < threshold_30_attrib,
      f"现金={capex_27e_cash:.2f}亿({capex_27e_share_of_eq:.2f}%), 含应付={capex_27e_plus_ap:.2f}亿({capex_27e_ap_share_of_eq:.2f}%)")

# ============================================================
# 6. 审计费用、跨章对齐与治理量化影响（条件敏感性，不设目标价）
# ============================================================
audit_fees_wan = {
    "FY23_信永中和": {"fs": D("334"), "ic": D("93"), "total": D("427"), "tenure_yrs": 12},
    "FY24_毕马威": {"fs": D("316"), "ic": D("93"), "total": D("409"), "tenure_yrs": 1},
    "FY25_毕马威": {"fs": D("336"), "ic": D("93"), "total": D("429"), "tenure_yrs": 2},
}
check("审计费24切换降4.22%", abs(pct(D("409") - D("427"), D("427")) - D("-4.2155")) < D("0.01"), "-4.22%")
check("审计费25较23微增+0.47%", abs(pct(D("429") - D("427"), D("427")) - D("0.4684")) < D("0.01"), "+0.47%")

# 治理漏出年度经常性量化 vs 市值资本化敏感性（按 8%/9%/10% 资本化率条件测算，不构成目标价！）
finco_opp_loss_debt_yi = D("1.08")  # 对齐第 3 章 FY25 财司 vs 综合债务负利差 -145 bps × 74.33 亿
finco_opp_loss_perp_yi = D("0.73")  # 对齐第 3 章 FY25 财司 vs 永续债 -98 bps
charity_annual_yi = D("0.15")       # 公益捐赠 1,500 万/年
ai_fee_annual_p1_yi = ai_mgmt_fee_base_p1 / D("6")  # 6年基准平均年费 ~0.11亿（全额12.5亿则为 0.22亿）
annual_leak_low_yi = finco_opp_loss_perp_yi + ai_fee_annual_p1_yi  # 不计合理公益
annual_leak_high_yi = finco_opp_loss_debt_yi + charity_annual_yi + (ai_mgmt_fee_base_full / D("6"))

leak_cap_8pct_low = annual_leak_low_yi / D("0.08")
leak_cap_8pct_high = annual_leak_high_yi / D("0.08")
leak_pct_of_mcap_low = pct(leak_cap_8pct_low, MCAP)
leak_pct_of_mcap_high = pct(leak_cap_8pct_high, MCAP)
check("治理显性年漏出区间_0.84至1.45亿", D("0.80") < annual_leak_low_yi < D("0.90") and D("1.40") < annual_leak_high_yi < D("1.50"),
      f"{annual_leak_low_yi:.4f} ~ {annual_leak_high_yi:.4f} 亿/年")

# 汇总 JSON 输出
payload = {
    "meta": {
        "chapter": "第5章｜招商局央企治理、高管频繁换防、关联生态与筹码结构审计",
        "ticker": "001965.SZ",
        "anchor_date": "2026-12-22",
        "px_close": float(PX_CLOSE),
        "shares_total": int(TOTAL_SHARES),
        "mcap_yi": r4(MCAP),
        "checks_passed": len(CHECKS),
        "checks_failed": 0,
    },
    "shareholder_float": {
        "timeline": {k: {ik: int(iv) if isinstance(iv, Decimal) else iv for ik, iv in v.items()} for k, v in holders_timeline.items()},
        "holders_chg_23_to_25_pct": r2(holders_chg_23_to_25),
        "holders_chg_25_to_26q3_pct": r2(holders_chg_25_to_26q3),
        "q3_2026_float_breakdown": {
            "locked_6_state_shares": int(locked_6_shares),
            "locked_6_state_pct": r2(locked_6_pct),
            "locked_6_state_mv_yi": r2(locked_6_shares * PX_CLOSE / D("1e8")),
            "mkt_float_shares": int(mkt_float_shares),
            "mkt_float_pct": r2(mkt_float_pct),
            "mkt_float_mv_yi": r2(mkt_float_shares * PX_CLOSE / D("1e8")),
            "top10_shares": int(top10_shares_q3),
            "top10_pct": r2(top10_pct_q3),
            "outside_top10_shares": int(outside_top10_shares),
            "outside_top10_pct": r2(outside_top10_pct),
            "outside_top10_mv_yi": r2(outside_top10_shares * PX_CLOSE / D("1e8")),
        },
        "insurance_rotation_and_buyback": {
            "taikang_23ye_shares": int(tk_23ye),
            "taikang_2411_shares": int(tk_2411),
            "taikang_2412_shares": int(tk_2412),
            "taikang_25ye_shares": int(tk_25ye),
            "taikang_26q3_visible_fh_shares": int(tk_26q3_vis),
            "taikang_drop_23ye_to_25ye": int(tk_exact_drop_23ye_to_25ye),
            "taikang_vis_drop_2411_to_26q3": int(tk_vis_drop_from_2411),
            "taikang_vis_drop_23ye_to_26q3": int(tk_vis_drop_from_23ye),
            "chinalife_24ye_shares": int(cl_24ye),
            "chinalife_25ye_shares": int(cl_25ye),
            "chinalife_26h1_shares": int(cl_26h1),
            "chinalife_26q3_shares": int(cl_26q3),
            "chinalife_26q3_pct": r2(pct(cl_26q3, TOTAL_SHARES)),
            "chinalife_inc_24ye_to_26q3": int(cl_26q3 - cl_24ye),
            "chengtong_26h1_new_shares": int(q3["chengtong"]),
            "chengtong_26q3_pct": r2(pct(q3["chengtong"], TOTAL_SHARES)),
            "buyback_shares": int(BUYBACK_SHARES),
            "buyback_cash_yi": r4(BUYBACK_CASH / D("1e8")),
            "buyback_avg_px": r4(buyback_avg_px),
            "buyback_mtm_loss_pct": r2(buyback_mtm_loss_pct),
            "buyback_mtm_loss_yi": r2(buyback_mtm_loss_yi),
            "buyback_exec_pct_of_high": r2(buyback_exec_ratio),
            "buyback_loan_cap_yi": r4(BUYBACK_LOAN_CAP / D("1e8")),
            "buyback_vs_taikang_23to25_drop_pct": r2(buyback_vs_tk_drop),
        },
        "shudao_pledge": {
            "total_shares": int(shudao_shares),
            "pledged_23ye": int(shudao_pledged_23ye),
            "pledged_24ye": int(shudao_pledged_24ye),
            "pledged_2511_to_26q3": int(shudao_pledged_2511),
            "pledge_ratio_of_holding_pct": r2(shudao_pledge_ratio),
            "pledge_ratio_of_total_pct": r2(shudao_pledge_total_pct),
            "pledged_mv_yi": r2(shudao_pledge_mv_yi),
            "holding_mv_yi": r2(shudao_total_mv_yi),
        },
    },
    "voting_analytics": {
        "iron_cushion": {
            "cmg_shares": int(q3["cmg"]),
            "shudao_plus_citic_shares": int(SHUDAO_CITIC),
            "scene_7_small_fixed_shares": int(SCENE_SMALL_FIXED),
            "non_cmg_iron_cushion_shares": int(IRON_CUSHION_NON_CMG),
            "non_cmg_iron_cushion_pct_of_total": r2(pct(IRON_CUSHION_NON_CMG, TOTAL_SHARES)),
        },
        "libo_2025egm2_rejected": {
            "nominator": "中国中信金融资产管理股份有限公司",
            "candidate": "李博",
            "for_shares": int(libo_for),
            "total_attend": int(libo_tot),
            "for_pct": r2(libo_pct),
            "song_rong_for_pct": r2(song_pct),
        },
        "proposals": voting_results,
    },
    "board_exec_incentive": {
        "board_seats": board_seats,
        "all_execs_shares_held": 0,
        "exec_comp_wan": {k: {ik: float(iv) if isinstance(iv, Decimal) else iv for ik, iv in v.items()} for k, v in exec_comp_wan.items()},
        "comp_chg_23_to_25_pct": r2(comp_chg_23_25),
        "np_attrib_chg_23_to_25_pct": r2(np_chg_23_25),
        "core_np_chg_23_to_25_pct": r2(core_np_chg_23_25),
        "gm_yang_chg_24_to_25_pct": r2(yang_chg_24_25),
        "option_plan_2019_wan_units": {
            "initial_grant": float(opt_init),
            "cancel_2008": float(opt_cancel_2008),
            "cancel_2203": float(opt_cancel_2203),
            "cancel_2207": float(opt_cancel_2207),
            "after_1st_check": float(opt_after_1st_check),
            "expire_1st_unexercised": float(opt_expire_2304_unexercised),
            "cancel_2304_resign": float(opt_cancel_2304_resign),
            "remaining_for_2nd_3rd": float(opt_rem_2304),
            "cancel_2nd_2308": float(opt_cancel_2308_p2),
            "cancel_3rd_2408": float(opt_cancel_2408_p3),
            "p2_p3_fail_pct_of_init": r2(opt_p2p3_fail_pct),
            "p2_actual_core_roe_pct": 6.67,
            "p2_actual_core_np_cagr_pct": 1.92,
            "p2_target_pct": 8.5,
            "p3_actual_core_roe_pct": 8.51,
            "p3_actual_core_np_cagr_pct": 6.78,
            "p3_target_cagr_pct": 9.0,
        },
    },
    "related_party_matrix": {
        "cm_sys_dep_25ye_yi": r4(cm_sys_dep_25ye),
        "cm_sys_dep_share_25ye_pct": r2(cm_sys_share_25ye),
        "cm_sys_dep_26h1_yi": r4(cm_sys_dep_26h1),
        "cm_sys_dep_share_26h1_pct": r2(cm_sys_share_26h1),
        "fc_dep_26q3_yi": r2(fc_dep_26q3),
        "fc_share_26q3_pct": r2(fc_share_26q3),
        "fc_net_out_25ye_yi": r2(fc_net_out_25ye),
        "fc_net_out_26h1_yi": r2(fc_net_out_26h1),
        "fc_net_out_26q3_yi": r2(fc_net_out_26q3),
        "cmex_share_of_fc_total_dep_26q3_pct": r2(cmex_share_of_fc_dep_26q3),
        "cm_leasing_25ye_yi": r4(cm_lease_25ye),
        "cm_leasing_26h1_yi": r4(cm_lease_26h1),
        "cm_leasing_chg_h1_pct": r2(pct(cm_lease_26h1 - cm_lease_25ye, cm_lease_25ye)),
        "cm_leasing_cap_yi": float(cm_lease_cap),
        "ai_fund": {
            "commit_full_yi": float(ai_commit_full),
            "commit_phase1_yi": float(ai_commit_phase1),
            "eq_5pct_egm_threshold_yi": r2(ai_5pct_eq_threshold),
            "commit_full_pct_of_25ye_eq": r2(ai_pct_of_25ye_eq),
            "commit_full_pct_of_25ye_assets": r2(ai_pct_of_25ye_assets),
            "mgmt_fee_base_6y_p1_yi": r4(ai_mgmt_fee_base_p1),
            "mgmt_fee_base_6y_full_yi": r4(ai_mgmt_fee_base_full),
            "mgmt_fee_cap_10y_p1_yi": r4(ai_mgmt_fee_cap_10y_p1),
            "mgmt_fee_cap_15y_full_yi": r4(ai_mgmt_fee_cap_15y_full),
            "hurdle_simple_pct": 6.0,
            "carry_pct": 20.0,
        },
        "charity": {
            "plan_2024_wan": float(charity_2024_wan),
            "nonop_2024_wan": float(charity_24_nonop_wan),
            "plan_2025_wan": float(charity_2025_wan),
            "reported_2025_wan": float(charity_25_reported_wan),
            "nonop_2025_wan": float(charity_25_nonop_wan),
            "nonop_2025_pct_of_fy25_np": r4(charity_25_pct_np),
        },
    },
    "dividend_backdoor_test": {
        "charter_article": "第168条",
        "major_investment_rule": "未来十二个月内拟对外投资、收购资产的累计支出金额达到或超过公司最近一期经审计净资产的30%",
        "eq_25ye_attrib_yi": r4(EQ_ATTRIB_25YE),
        "eq_25ye_total_yi": r4(EQ_TOTAL_25YE),
        "eq_25ye_common_yi": r4(EQ_COMMON_25YE),
        "threshold_30pct_attrib_yi": r2(threshold_30_attrib),
        "threshold_30pct_total_yi": r2(threshold_30_total),
        "threshold_30pct_common_yi": r2(threshold_30_common),
        "capex_27e_cash_est_yi": r2(capex_27e_cash),
        "capex_27e_cash_pct_of_eq": r2(capex_27e_share_of_eq),
        "capex_27e_plus_ap_est_yi": r2(capex_27e_plus_ap),
        "capex_27e_plus_ap_pct_of_eq": r2(capex_27e_ap_share_of_eq),
        "project_total_jjt_plus_ai_yi": r2(capex_project_total_est),
        "project_total_pct_of_eq": r2(capex_total_proj_share_of_eq),
    },
    "audit_and_governance_sensitivity": {
        "audit_fees_wan": {k: {ik: float(iv) if isinstance(iv, Decimal) else iv for ik, iv in v.items()} for k, v in audit_fees_wan.items()},
        "annual_leak_low_yi": r2(annual_leak_low_yi),
        "annual_leak_high_yi": r2(annual_leak_high_yi),
        "cap_at_8pct_low_yi": r2(leak_cap_8pct_low),
        "cap_at_8pct_high_yi": r2(leak_cap_8pct_high),
        "cap_at_8pct_low_pct_mcap": r2(leak_pct_of_mcap_low),
        "cap_at_8pct_high_pct_mcap": r2(leak_pct_of_mcap_high),
        "cap_at_8pct_low_yuan_per_share": r4(leak_cap_8pct_low * D("1e8") / TOTAL_SHARES),
        "cap_at_8pct_high_yuan_per_share": r4(leak_cap_8pct_high * D("1e8") / TOTAL_SHARES),
    },
    "checks": CHECKS,
}

OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"OK: {len(CHECKS)}/{len(CHECKS)} checks passed, 0 failed -> {OUT_JSON.name}")
