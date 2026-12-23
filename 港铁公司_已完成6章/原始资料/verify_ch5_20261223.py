# -*- coding: utf-8 -*-
"""
港铁公司（00066.HK）第五章 28 位 Decimal 复算与硬断言脚本
主题：74.45% 特区政府控股架构、第 14A 章豁免、双换防与“公用事业 vs 政府基建平台”治理审计
截面锚（冻结）：2026-12-23 全日收盘 31.100 港元；股本 6,224,823,171 股；市值 1,935.92 亿港元
CFETS 官方汇率（2026-12-23）：HKD/CNY = 0.85629, USD/CNY = 6.7081
"""
import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
ASSERT_RESULTS = []

def check(name, actual, expected, tol=D("0.01")):
    diff = abs(D(actual) - D(expected))
    ok = diff <= tol
    ASSERT_RESULTS.append({"name": name, "actual": str(actual), "expected": str(expected), "diff": str(diff), "ok": ok})
    if not ok:
        raise AssertionError(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}")

# ==============================================================================
# 0. 统一截面锚（与立项及第 1–4 章严格冻结对齐）
# ==============================================================================
PRICE_HKD = D("31.100")
SHARES_TOTAL = D("6224823171")
MCAP_HKD_M = PRICE_HKD * SHARES_TOTAL / D("1000000")  # 193,592.00M
check("市值精确核验(HK$M)", MCAP_HKD_M, D("193592.0006181"), D("0.01"))

HKD_CNY = D("0.85629")
USD_CNY = D("6.7081")
USD_HKD = USD_CNY / HKD_CNY

ORD_EQUITY_26H1_M = D("204274")    # 归母普通股权益（不含永续债 23,496M）
BVPS_26H1 = ORD_EQUITY_26H1_M * D("1000000") / SHARES_TOTAL
DEBT_26H1_M = D("170355")          # 26H1 总借款（短+长）
PERP_26H1_M = D("23496")           # 26H1 次级永续资本证券
DPS_ANNUAL = D("1.31")
TOTAL_DIV_ANNUAL_M = SHARES_TOTAL * DPS_ANNUAL / D("1000000")  # 8,154.52M

# ==============================================================================
# 1. 股权与公众持股闭合（2025YE / 2026-06-30 / 2026-11 月报表）
# ==============================================================================
FSI_SHARES = D("4634173932")
FSI_PCT = FSI_SHARES / SHARES_TOTAL * D("100")
check("FSI持股比例(%)", FSI_PCT, D("74.4467"), D("0.001"))

HKMA_EF_25YE_PCT = D("0.18")
HKMA_EF_26H1_PCT = D("0.16")
HKMA_EF_26H1_SHARES_EST = SHARES_TOTAL * HKMA_EF_26H1_PCT / D("100")
GOV_COMBINED_26H1_PCT = FSI_PCT + HKMA_EF_26H1_PCT
NON_GOV_PUBLIC_26H1_PCT = D("100") - GOV_COMBINED_26H1_PCT
FREE_FLOAT_EX_FSI_SHARES = SHARES_TOTAL - FSI_SHARES
FREE_FLOAT_EX_FSI_PCT = FREE_FLOAT_EX_FSI_SHARES / SHARES_TOTAL * D("100")
FREE_FLOAT_EX_FSI_MCAP_B = FREE_FLOAT_EX_FSI_SHARES * PRICE_HKD / D("1000000000")
REAL_PUBLIC_EX_GOV_EF_MCAP_B = SHARES_TOTAL * (NON_GOV_PUBLIC_26H1_PCT / D("100")) * PRICE_HKD / D("1000000000")
check("公众流通股数闭合", FSI_SHARES + FREE_FLOAT_EX_FSI_SHARES, SHARES_TOTAL, D("0"))

FSI_ANNUAL_CASH_DIV_M = FSI_SHARES * DPS_ANNUAL / D("1000000")
check("FSI年收现金股息精确校验(HK$M，对照AR2025 Note 48R=6,071)", FSI_ANNUAL_CASH_DIV_M, D("6070.7679"), D("0.5"))

UNVESTED_TRUST_2025AGM = D("11079475")
UNVESTED_TRUST_2026AGM = D("11445230")

# ==============================================================================
# 2. 2022–2026 AGM 投票结果剔除 FSI 铁票拆壳（硬核校验：For > FSI）
# ==============================================================================
# 注：FSI 在 2022–2026 期间持股均为 4,634,173,932 股（经 AR2025 Note 48R 2024/2025 实付 6,071M 与 2022-2023 FSI 全收现金交叉核实；
# 2022/2023 两年若因小量差额有微调，另给敏感性备注）
agm_items = [
    # year, label, total_issued, abstained_rule17, fsi_shares, for_votes, against_votes, reported_against_pct
    (2022, "3(a) 重选主席欧阳伯权", 6193462514, 0, 4634173932, 5025194562, 141191813, "2.7329"),
    (2022, "6 续聘毕马威 KPMG", 6193462514, 0, 4634173932, 5093016151, 73320323, "1.4192"),
    (2022, "7 一般发行授权(10%)", 6193462514, 0, 4634173932, 5129487130, 36907011, "0.7144"),

    (2023, "3(a) 重选 Andrew Brandler", 6202060784, 0, 4634173932, 5177261525, 6293528, "0.1214"),
    (2023, "3(c) 重选陈阮德徽(超9年)", 6202060784, 0, 4634173932, 5170805379, 12728716, "0.2456"),
    (2023, "6 续聘毕马威 KPMG", 6202060784, 0, 4634173932, 5116344568, 67208982, "1.2966"),
    (2023, "7 一般发行授权(10%)", 6202060784, 0, 4634173932, 5149548539, 33980396, "0.6555"),

    (2024, "3(a) 重选财库局长许正宇", 6217197282, 0, 4634173932, 4638818566, 503891643, "9.7982"),
    (2024, "3(b) 重选许少伟", 6217197282, 0, 4634173932, 5130561326, 12147148, "0.2362"),
    (2024, "3(c) 重选黄冠文", 6217197282, 0, 4634173932, 5132049781, 10654844, "0.2072"),
    (2024, "5 续聘毕马威 KPMG", 6217197282, 0, 4634173932, 5076982101, 65691463, "1.2774"),
    (2024, "6 一般发行授权(10%)", 6217197282, 0, 4634173932, 5106070340, 36534014, "0.7104"),

    (2025, "3(a) 重选主席欧阳伯权", 6224823171, 11079475, 4634173932, 5018735458, 82120619, "1.6099"),
    (2025, "3(b) 重选 CEO 金泽培", 6224823171, 11079475, 4634173932, 5104584029, 181579, "0.0036"),
    (2025, "3(e) 重选吴永嘉", 6224823171, 11079475, 4634173932, 5023695964, 81047557, "1.5877"),
    (2025, "5 续聘毕马威 KPMG", 6224823171, 11079475, 4634173932, 5037251399, 67482382, "1.3220"),
    (2025, "6 一般发行授权(10%)", 6224823171, 11079475, 4634173932, 5068181067, 36557498, "0.7161"),

    (2026, "3(a) 重选 Andrew Brandler(满9年)", 6224823171, 11445230, 4634173932, 5014120062, 10238897, "0.2038"),
    (2026, "3(d) 重选黄慧群(Anna Wong)", 6224823171, 11445230, 4634173932, 4992133154, 32078107, "0.6385"),
    (2026, "3(e) 选举主席金泽培(零冷静期)", 6224823171, 11445230, 4634173932, 4944798770, 79458181, "1.5815"),
    (2026, "3(f) 选举 CEO 杨美珍", 6224823171, 11445230, 4634173932, 5024096682, 101479, "0.0020"),
    (2026, "4 选举新 INED 禤惠仪", 6224823171, 11445230, 4634173932, 5024050666, 112479, "0.0022"),
    (2026, "5 选举新 INED 黄奕鉴", 6224823171, 11445230, 4634173932, 5014592059, 9575162, "0.1906"),
    (2026, "6 续聘毕马威 KPMG", 6224823171, 11445230, 4634173932, 4937081534, 87077426, "1.7332"),
    (2026, "7 一般发行授权(10%)", 6224823171, 11445230, 4634173932, 4993627891, 30568769, "0.6084"),
    (2026, "8 回购授权(10%)", 6224823171, 11445230, 4634173932, 5023559304, 682116, "0.0136"),
    (2026, "9 5年以股代息授权(至2031)", 6224823171, 11445230, 4634173932, 5024175239, 58185, "0.0012"),
]

# 2016-2021 KPMG 历史反对票轨迹（独立校验）
kpmg_history = [
    (2016, 5877601236, 4917400614, 16375615, "0.3319"),
    (2017, 5909735065, 4867481675, 7926135, "0.1626"),
    (2018, 6009280302, 4860701170, 4932294, "0.1014"),
    (2019, 6141564589, 5095469210, 6120780, "0.1200"),
    (2020, 6159537911, 5115568811, 6176169, "0.1206"),
    (2021, 6183275373, 5127079826, 43133190, "0.8343"),
    (2022, 6193462514, 5093016151, 73320323, "1.4192"),
    (2023, 6202060784, 5116344568, 67208982, "1.2966"),
    (2024, 6217197282, 5076982101, 65691463, "1.2774"),
    (2025, 6224823171, 5037251399, 67482382, "1.3220"),
    (2026, 6224823171, 4937081534, 87077426, "1.7332"),
]

agm_parsed = []
for yr, lbl, tot_i, abst, fsi_s, f_v, a_v, rep_pct in agm_items:
    fv, av, fs = D(f_v), D(a_v), D(fsi_s)
    total_cast = fv + av
    assert fv > fs, f"For votes must exceed FSI shares for {yr} {lbl}"
    calc_against_pct = av / total_cast * D("100")
    check(f"AGM表观反对率 {yr} {lbl}", calc_against_pct, D(rep_pct), D("0.001"))
    non_gov_cast = total_cast - fs
    non_gov_against_pct = av / non_gov_cast * D("100")
    # 非政府出席投票率
    non_gov_eligible = D(tot_i) - D(abst) - fs
    non_gov_turnout = non_gov_cast / non_gov_eligible * D("100")
    agm_parsed.append({
        "year": yr,
        "resolution": lbl,
        "total_cast": int(total_cast),
        "for_votes": int(fv),
        "against_votes": int(av),
        "reported_against_pct": round(float(calc_against_pct), 4),
        "non_gov_cast": int(non_gov_cast),
        "non_gov_against_pct": round(float(non_gov_against_pct), 2),
        "non_gov_turnout_pct": round(float(non_gov_turnout), 2),
    })

# 校验 2024 许正宇真实反对率（震惊发现：>98%!!）
hui_2024 = [x for x in agm_parsed if x["year"] == 2024 and "许正宇" in x["resolution"]][0]
check("2024许正宇剔除FSI真实反对率(%)", D(hui_2024["non_gov_against_pct"]), D("99.09"), D("0.05"))
check("2026金泽培剔除FSI真实反对率(%)", D([x for x in agm_parsed if x["year"] == 2026 and "金泽培" in x["resolution"]][0]["non_gov_against_pct"]), D("20.37"), D("0.05"))
check("2026毕马威剔除FSI真实反对率(%)", D([x for x in agm_parsed if x["year"] == 2026 and "KPMG" in x["resolution"]][0]["non_gov_against_pct"]), D("22.33"), D("0.05"))
# 2026 AGM 含外汇基金剔除敏感性（0.16% ≈ 9.96M 股）
ef_26 = SHARES_TOTAL * D("0.0016")
kam_non_gov_ef = D("79458181") / (D("4944798770") + D("79458181") - FSI_SHARES - ef_26) * D("100")
kpmg_non_gov_ef = D("87077426") / (D("4937081534") + D("87077426") - FSI_SHARES - ef_26) * D("100")

# 2016-02-01 高铁特别股东大会（独立股东批准）
egm2016_total = D("5859049236")
egm2016_abstain = D("4469819394")
egm2016_indep = D("1389229842")
check("2016高铁GM股本闭合", egm2016_abstain + egm2016_indep, egm2016_total, D("0"))
egm2016_for = D("474412166")
egm2016_against = D("803902")
egm2016_turnout = (egm2016_for + egm2016_against) / egm2016_indep * D("100")
egm2016_for_pct = egm2016_for / (egm2016_for + egm2016_against) * D("100")
check("2016高铁GM赞成率(%)", egm2016_for_pct, D("99.8308"), D("0.001"))

# 2016-2017 特别股息 HK$4.40/股（两期各 HK$2.20）估算总派发与政府回流
spec_div_per_share = D("4.40")
spec_div_tranche1_m = D("5877601236") * D("2.20") / D("1000000") # 约 2016-07
spec_div_tranche2_m = D("5909735065") * D("2.20") / D("1000000") # 约 2017-07（不含同年 7 月同期末期以股代息前）
spec_div_total_est_m = spec_div_tranche1_m + spec_div_tranche2_m
# 2016-02 政府+FSI+EF 合计 76.29%
gov_2016_pct = egm2016_abstain / egm2016_total
spec_div_gov_est_m = spec_div_total_est_m * gov_2016_pct

# 11年 KPMG 反对票轨迹（2016–2026）
kpmg_series = []
for yr, tot_i, f_v, a_v, rep_pct in kpmg_history:
    fv, av = D(f_v), D(a_v)
    pct = av / (fv + av) * D("100")
    check(f"KPMG表观反对率 {yr}", pct, D(rep_pct), D("0.001"))
    kpmg_series.append({
        "year": yr, "issued": tot_i, "for": f_v, "against": a_v,
        "headline_against_pct": round(float(pct), 4),
        "non_gov_against_pct_if_fsi_fixed": round(float(av / (fv + av - FSI_SHARES) * D("100")), 2) if yr >= 2022 else None,
    })

# ==============================================================================
# 3. 2025 年董事局出席率与政府官委董事替任穿透（AR2025 CGR PDF p.89-90）
# ==============================================================================
# 注意：Board Meetings = RM(6) + SM(1) + PM(3) = 10 场
gov_neds_2025 = [
    # name, rm_self, sm_self, pm_self, rm_alt, sm_alt, pm_alt, comm_total, comm_self, comm_alt
    ("许正宇 (财库局长)", 2, 0, 0, 4, 1, 3, 10, 3, 6),   # RC 1/3 (alt 2), F&IC 2/7 (alt 4)
    ("陈美宝 (运流局长)", 4, 1, 1, 2, 0, 2, 6, 2, 4),    # NC 1/3 (alt 2), RC 1/3 (alt 2)
    ("刘俊杰 (发展局常秘)", 6, 1, 3, 0, 0, 0, 11, 4, 7),  # CWC 2/5 (alt 3), TAP 2/6 (alt 4)
    ("李颂恩 (运输署长)", 6, 1, 3, 0, 0, 0, 6, 5, 1),    # E&SRC 4/4, CWC? wait: E&SRC 4/4 (alt 1? note5 says 1 E&SRC, check table: 4/4 and 1/2)
]
# 修正李颂恩委员会明细：AR2025 PDF p.89 显示 A&RC 4/4，E&SRC 1/2（Note 5: alt attended 1 E&SRC）
gov_neds_2025[3] = ("李颂恩 (运输署长)", 6, 1, 3, 0, 0, 0, 6, 5, 1)

gov_att_summary = []
tot_bm_possible = 0; tot_bm_self = 0; tot_bm_alt = 0
tot_cm_possible = 0; tot_cm_self = 0; tot_cm_alt = 0
for name, rms, sms, pms, rma, sma, pma, ct, cs, ca in gov_neds_2025:
    bm_self = rms + sms + pms
    bm_alt = rma + sma + pma
    tot_bm_possible += 10; tot_bm_self += bm_self; tot_bm_alt += bm_alt
    tot_cm_possible += ct; tot_cm_self += cs; tot_cm_alt += ca
    gov_att_summary.append({
        "name": name,
        "board_self": f"{bm_self}/10",
        "board_self_pct": round(bm_self / 10 * 100, 1),
        "board_alt": f"{bm_alt}/10",
        "board_alt_pct": round(bm_alt / 10 * 100, 1),
        "board_combined_pct": round((bm_self + bm_alt) / 10 * 100, 1),
        "comm_self": f"{cs}/{ct}",
        "comm_self_pct": round(cs / ct * 100, 1),
        "comm_alt": f"{ca}/{ct}",
        "comm_alt_pct": round(ca / ct * 100, 1),
    })

gov_bm_self_rate = D(tot_bm_self) / D(tot_bm_possible) * D("100")
gov_bm_alt_rate = D(tot_bm_alt) / D(tot_bm_possible) * D("100")
gov_cm_self_rate = D(tot_cm_self) / D(tot_cm_possible) * D("100")
gov_cm_alt_rate = D(tot_cm_alt) / D(tot_cm_possible) * D("100")
check("政府4董事董事会亲自出席合计", tot_bm_self, 28, D("0"))
check("政府4董事董事会替任出席合计", tot_bm_alt, 12, D("0"))
check("政府4董事委员会亲自出席合计", tot_cm_self, 14, D("0"))
check("政府4董事委员会替任出席合计", tot_cm_alt, 18, D("0"))

# INED 董事会出席率对照（不含年中退任/新选调整按各自应出席计：Brandler 8/10, Bunny 10/10, Cheng 10/10, Hui 10/10, Ayesha 10/10, Sunny 10/10, Jimmy 10/10, Susanna 6/6, Carlson 7/10, Sandy 10/10, Adrian 8/10, Anna 10/10, Walter 4/4）
ined_self = 8+10+10+10+10+10+10+6+7+10+8+10+4
ined_poss = 10+10+10+10+10+10+10+6+10+10+10+10+4
ined_bm_self_rate = D(ined_self) / D(ined_poss) * D("100")
check("INED董事会应出席总数", ined_poss, 120, D("0"))
check("INED董事会亲自出席总数", ined_self, 113, D("0"))

# ==============================================================================
# 4. KPMG 审计费与非审计费占比（AR2025 Note 10B, PDF p.198）
# ==============================================================================
audit_2025 = D("24")
other_audit_2025 = D("7")
tax_2025 = D("4")
other_nonaudit_2025 = D("1")
total_kpmg_2025 = audit_2025 + other_audit_2025 + tax_2025 + other_nonaudit_2025
check("KPMG 2025总酬金闭合", total_kpmg_2025, D("36"), D("0"))
nonaudit_strict_2025_pct = (tax_2025 + other_nonaudit_2025) / total_kpmg_2025 * D("100")
nonaudit_broad_2025_pct = (other_audit_2025 + tax_2025 + other_nonaudit_2025) / total_kpmg_2025 * D("100")

audit_2024 = D("24")
total_kpmg_2024 = D("24") + D("6") + D("2") + D("5")
check("KPMG 2024总酬金闭合", total_kpmg_2024, D("37"), D("0"))
nonaudit_broad_2024_pct = (D("6") + D("2") + D("5")) / total_kpmg_2024 * D("100")

# 高管与董事总薪酬结构（AR2025 p.116 / Note 11A）
rem_2025_fees = D("10.5")
rem_2025_base = D("67.4")
rem_2025_var = D("37.3")
rem_2025_ret = D("7.9")
rem_2025_sb = D("23.4")
rem_2025_tot = rem_2025_fees + rem_2025_base + rem_2025_var + rem_2025_ret + rem_2025_sb
check("2025董监高薪酬闭合", rem_2025_tot, D("146.5"), D("0"))
ed_2025_tot = rem_2025_tot - rem_2025_fees  # 136.0M
check("2025执行总监总薪酬(含股权)", ed_2025_tot, D("136.0"), D("0"))
ed_2025_fixed_pct = (rem_2025_base + rem_2025_ret) / ed_2025_tot * D("100")
ed_2025_var_cash_pct = rem_2025_var / ed_2025_tot * D("100")
ed_2025_share_pct = rem_2025_sb / ed_2025_tot * D("100")

# 金泽培 2025 CEO 总酬 vs 2024 对比 + 转任主席袍金断崖
kam_2025_total_incl_sb = D("26.2") + D("8.6")  # 34.8M
kam_2024_total_incl_sb = D("19.5") + D("9.6")  # 29.1M
kam_chair_2026_fee = D("1.76")
yeung_2026_base = D("8.16")
yeung_2026_bonus_shares = D("120000")
yeung_2026_bonus_shares_val_m = yeung_2026_bonus_shares * PRICE_HKD / D("1000000")

# ==============================================================================
# 5. 十年以股代息与股本扩张复盘（2016–2025）
# ==============================================================================
# 历次 AGM 确认的总已发行股本：
# 2016-02 GM: 5,859,049,236 | 2016 AGM: 5,877,601,236 | 2017 AGM: 5,909,735,065
# 2018 AGM: 6,009,280,302 | 2019 AGM: 6,141,564,589 | 2020 AGM: 6,159,537,911
# 2021 AGM: 6,183,275,373 | 2022 AGM: 6,193,462,514 | 2023 AGM: 6,202,060,784
# 2024 AGM: 6,217,197,282 | 2025 AGM: 6,224,823,171 | 2026 AGM: 6,224,823,171
sh_2016_gm = D("5859049236")
sh_2026_agm = D("6224823171")
total_dil_10yr_shares = sh_2026_agm - sh_2016_gm
total_dil_10yr_pct = total_dil_10yr_shares / sh_2016_gm * D("100")
# 其中 2016-02 -> 2019 AGM（集中发生 HK$4.40 特别息与 FSI 以股代息对冲时期）
sh_2019_agm = D("6141564589")
dil_2016_2019_shares = sh_2019_agm - sh_2016_gm
dil_2016_2019_share_of_total = dil_2016_2019_shares / total_dil_10yr_shares * D("100")
# 其中 2019 AGM -> 2026 AGM（后期常规小额以股代息）
dil_2019_2026_shares = sh_2026_agm - sh_2019_agm
dil_2019_2026_pct = dil_2019_2026_shares / sh_2019_agm * D("100")
# FSI 股数对比：2016-02 FSI+Gov+EF = 4,469,819,394 -> 2025YE FSI(4,634,173,932)+EF(est 0.18%*6.225B=11.2M) = ~4,645.4M
ef_25ye_est = SHARES_TOTAL * D("0.0018")
gov_ef_delta_10yr = (FSI_SHARES + ef_25ye_est) - egm2016_abstain
check("10年总增发股数闭合", dil_2016_2019_shares + dil_2019_2026_shares, total_dil_10yr_shares, D("0"))

# ==============================================================================
# 6. 两大 4×4 条件矩阵（不设目标价、不分配主观概率）
# ==============================================================================
# 矩阵 A：六大新线造价超支率 (0%/10%/20%/30%，基数 1,515.0 亿港元) × 政府额外缓释/分担比例 (0%/25%/50%/75%)
NEW_LINES_BASE_B = D("1515.0")  # TUE 242 + TME 182 + KTU 108 + HSK 83 + NOL1 314 + NOL2 586 = 1,515 亿
check("六大新线总造价基数闭合(亿)", D("242")+D("182")+D("108")+D("83")+D("314")+D("586"), NEW_LINES_BASE_B, D("0"))

# 注意：超支金额在 10%/20%/30% 下分别为 151.5/303.0/454.5 亿港元（不是 1,515 亿！）——上面 gross_ov_b = 1515 * 0.1 = 151.5 亿，
# 错误出现在 eq_hit_pct 分母单位：ORD_EQUITY_26H1_M=204,274 (百万) = 2,042.74 亿，gross_ov_b 应为 151.5 亿 -> 151,500 / 204,274 = 74.17%！
# 等等！1,515 亿的 10% 是 151.5 亿，除以 2,042.74 亿 = 7.42%！！上面代码误写了 *1000（多了10倍！）。立即修正为 *100（1 亿 = 100 百万）！
overrun_rates = [D("0"), D("0.10"), D("0.20"), D("0.30")]
relief_shares = [D("0"), D("0.25"), D("0.50"), D("0.75")]
matrix_a = []
for ov in overrun_rates:
    gross_ov_b = NEW_LINES_BASE_B * ov  # 亿港元
    row = {"overrun_pct": int(ov * 100), "gross_overrun_hkd_b": float(gross_ov_b), "cells": []}
    for rel in relief_shares:
        net_mtr_b = gross_ov_b * (D("1") - rel)           # 亿港元
        net_mtr_m = net_mtr_b * D("100")                  # 百万港元 (1亿 = 100百万!)
        eq_hit_pct = net_mtr_m / ORD_EQUITY_26H1_M * D("100")
        per_share_hit = net_mtr_b * D("100000000") / SHARES_TOTAL  # 1亿 = 10^8!
        l3_new_pct = (D("72964") + net_mtr_m) / (ORD_EQUITY_26H1_M - net_mtr_m) * D("100")
        row["cells"].append({
            "gov_relief_pct": int(rel * 100),
            "mtr_net_overrun_b": round(float(net_mtr_b), 2),
            "ord_equity_hit_pct": round(float(eq_hit_pct), 2),
            "per_share_hit_hkd": round(float(per_share_hit), 2),
            "pro_forma_l3_gearing_pct": round(float(l3_new_pct), 2),
        })
    matrix_a.append(row)

# 矩阵 B：政府 AA+/Aa3 主权背书利差红利 (30/60/90/120bp × 1,703.55 亿总债) vs 年化治理折损/政策摩擦 (5/15/25/35 亿/年)
# 注意单位换算：1 亿 = 100 百万 (10^8)，此前 /1000 与 *1000/*10^9 多了 10 倍，此处严格改为 1 亿 = 100 百万 / 10^8 港元！
DISC_RATE = D("0.08")
MULT_PERP = D("1") / DISC_RATE  # 12.5x
spread_bps = [D("30"), D("60"), D("90"), D("120")]
frictions_b = [D("5"), D("15"), D("25"), D("35")]
matrix_b = []
for bp in spread_bps:
    annual_saving_b = (DEBT_26H1_M * (bp / D("10000"))) / D("100")  # 百万 -> 亿港元/年
    row = {"spread_saved_bp": int(bp), "annual_interest_saving_b": round(float(annual_saving_b), 2), "cells": []}
    for fr in frictions_b:
        net_annual_b = annual_saving_b - fr                          # 亿港元/年
        pv_net_b = net_annual_b * MULT_PERP                          # 亿港元
        mcap_pct = (pv_net_b * D("100")) / MCAP_HKD_M * D("100")     # %
        per_share = (pv_net_b * D("100000000")) / SHARES_TOTAL       # HK$/股
        row["cells"].append({
            "annual_friction_b": int(fr),
            "net_annual_b": round(float(net_annual_b), 2),
            "pv_net_b": round(float(pv_net_b), 2),
            "pct_of_mcap": round(float(mcap_pct), 2),
            "per_share_hkd": round(float(per_share), 2),
        })
    matrix_b.append(row)

# 硬断言校验单位换算无误（1,703.55亿 × 100bp = 17.0355亿/年；1,515亿 × 10% = 151.5亿 ÷ 62.24823亿股 = HK$2.43/股）
check("单位断言：1,515亿×10%每股冲击(HK$)", D("151.5") * D("100000000") / SHARES_TOTAL, D("2.4338"), D("0.01"))
check("单位断言：1,703.55亿×60bp年省息(亿)", DEBT_26H1_M * D("0.006") / D("100"), D("10.2213"), D("0.01"))
check("单位断言：Matrix B 60bp vs 15亿摩擦净年值(亿)", D(matrix_b[1]["cells"][1]["net_annual_b"]), D("-4.78"), D("0.01"))
check("单位断言：Matrix A +20%超支/0%缓释每股(HK$)", D(matrix_a[2]["cells"][0]["per_share_hit_hkd"]), D("4.87"), D("0.01"))

# 汇总 JSON 输出
output = {
    "meta": {
        "chapter": 5,
        "title": "港铁公司第五章｜74.45% 特区政府控股架构、第 14A 章豁免、双换防与治理审计",
        "snapshot_date": "2026-12-23",
        "price_hkd": float(PRICE_HKD),
        "shares_total": int(SHARES_TOTAL),
        "market_cap_hkd_m": round(float(MCAP_HKD_M), 2),
        "hkd_cny": float(HKD_CNY),
        "usd_hkd": round(float(USD_HKD), 4),
        "assertions_passed": len(ASSERT_RESULTS),
        "assertions_failed": sum(1 for r in ASSERT_RESULTS if not r["ok"]),
    },
    "ownership_anchor": {
        "fsi_shares": int(FSI_SHARES),
        "fsi_pct": round(float(FSI_PCT), 4),
        "hkma_ef_25ye_pct": float(HKMA_EF_25YE_PCT),
        "hkma_ef_26h1_pct": float(HKMA_EF_26H1_PCT),
        "hkma_ef_26h1_est_shares": int(HKMA_EF_26H1_SHARES_EST),
        "gov_combined_26h1_pct": round(float(GOV_COMBINED_26H1_PCT), 4),
        "non_gov_public_26h1_pct": round(float(NON_GOV_PUBLIC_26H1_PCT), 4),
        "free_float_ex_fsi_mcap_b": round(float(FREE_FLOAT_EX_FSI_MCAP_B), 2),
        "real_public_ex_gov_ef_mcap_b": round(float(REAL_PUBLIC_EX_GOV_EF_MCAP_B), 2),
        "fsi_annual_cash_div_m": round(float(FSI_ANNUAL_CASH_DIV_M), 2),
        "unvested_trust_2025agm": int(UNVESTED_TRUST_2025AGM),
        "unvested_trust_2026agm": int(UNVESTED_TRUST_2026AGM),
    },
    "agm_2022_2026_parsed": agm_parsed,
    "agm_2026_ef_adjusted_sensitivity": {
        "jacob_kam_non_gov_ex_ef_pct": round(float(kam_non_gov_ef), 2),
        "kpmg_non_gov_ex_ef_pct": round(float(kpmg_non_gov_ef), 2),
    },
    "kpmg_11yr_against_history": kpmg_series,
    "egm_2016_xrl_special_div": {
        "total_issued": int(egm2016_total),
        "abstained_fsi_gov_ef": int(egm2016_abstain),
        "abstained_pct": round(float(gov_2016_pct * D("100")), 2),
        "independent_eligible": int(egm2016_indep),
        "for_votes": int(egm2016_for),
        "against_votes": int(egm2016_against),
        "turnout_pct": round(float(egm2016_turnout), 2),
        "for_pct": round(float(egm2016_for_pct), 4),
        "spec_div_per_share_hkd": float(spec_div_per_share),
        "spec_div_total_est_m": round(float(spec_div_total_est_m), 1),
        "spec_div_gov_flowback_est_m": round(float(spec_div_gov_est_m), 1),
    },
    "board_attendance_2025": {
        "gov_neds": gov_att_summary,
        "gov_board_self_rate_pct": round(float(gov_bm_self_rate), 1),
        "gov_board_alt_rate_pct": round(float(gov_bm_alt_rate), 1),
        "gov_comm_self_rate_pct": round(float(gov_cm_self_rate), 1),
        "gov_comm_alt_rate_pct": round(float(gov_cm_alt_rate), 1),
        "ined_board_self_rate_pct": round(float(ined_bm_self_rate), 1),
        "ined_board_self_fraction": f"{ined_self}/{ined_poss}",
    },
    "kpmg_fees_and_exec_rem_2025": {
        "kpmg_2025_total_m": float(total_kpmg_2025),
        "kpmg_2025_audit_m": float(audit_2025),
        "kpmg_2025_other_audit_related_m": float(other_audit_2025),
        "kpmg_2025_tax_m": float(tax_2025),
        "kpmg_2025_other_nonaudit_m": float(other_nonaudit_2025),
        "kpmg_2025_nonaudit_strict_pct": round(float(nonaudit_strict_2025_pct), 2),
        "kpmg_2025_nonaudit_broad_pct": round(float(nonaudit_broad_2025_pct), 2),
        "kpmg_2024_total_m": float(total_kpmg_2024),
        "kpmg_2024_nonaudit_broad_pct": round(float(nonaudit_broad_2024_pct), 2),
        "ed_2025_total_incl_sb_m": float(ed_2025_tot),
        "ed_2025_fixed_pct": round(float(ed_2025_fixed_pct), 2),
        "ed_2025_var_cash_pct": round(float(ed_2025_var_cash_pct), 2),
        "ed_2025_share_based_pct": round(float(ed_2025_share_pct), 2),
        "kam_2025_total_incl_sb_m": float(kam_2025_total_incl_sb),
        "kam_2024_total_incl_sb_m": float(kam_2024_total_incl_sb),
        "kam_2026_chair_fee_m": float(kam_chair_2026_fee),
        "yeung_2026_base_m": float(yeung_2026_base),
        "yeung_2026_contract_end_shares": int(yeung_2026_bonus_shares),
        "yeung_2026_contract_end_shares_val_m": round(float(yeung_2026_bonus_shares_val_m), 2),
    },
    "scrip_history_2016_2026": {
        "total_dil_10yr_shares": int(total_dil_10yr_shares),
        "total_dil_10yr_pct": round(float(total_dil_10yr_pct), 2),
        "dil_2016_2019_shares": int(dil_2016_2019_shares),
        "dil_2016_2019_share_of_total_pct": round(float(dil_2016_2019_share_of_total), 2),
        "dil_2019_2026_shares": int(dil_2019_2026_shares),
        "dil_2019_2026_pct": round(float(dil_2019_2026_pct), 2),
        "gov_ef_delta_10yr_est_shares": int(gov_ef_delta_10yr),
    },
    "matrix_a_overrun_vs_relief": matrix_a,
    "matrix_b_sovereign_benefit_vs_friction": matrix_b,
    "assertions": ASSERT_RESULTS,
}

out_path = Path(__file__).parent / "港铁公司_第五章政府控股14A豁免与治理审计复算_20261223.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"OK! {len(ASSERT_RESULTS)}/{len(ASSERT_RESULTS)} assertions PASSED, 0 FAILED.")
print(f"Saved: {out_path}")
print("\n--- KEY HIGHLIGHTS ---")
print(f"FSI: {FSI_SHARES} ({FSI_PCT:.4f}%) | Annual cash div to FSI: HK${FSI_ANNUAL_CASH_DIV_M:.2f}M")
print(f"Gov 4 NEDs 2025 Board self: {gov_bm_self_rate:.1f}%, alt: {gov_bm_alt_rate:.1f}% vs INED self: {ined_bm_self_rate:.1f}%")
print(f"Gov 4 NEDs 2025 Comm self: {gov_cm_self_rate:.1f}%, alt: {gov_cm_alt_rate:.1f}%")
print(f"2024 Hui (SFST) non-gov against: {hui_2024['non_gov_against_pct']}% (headline 9.7982%)")
print(f"2026 Kam non-gov against: 20.37% (ex EF: {kam_non_gov_ef:.2f}%) | KPMG: 22.33% (ex EF: {kpmg_non_gov_ef:.2f}%)")
print(f"KPMG 2025 fees: {total_kpmg_2025}M (audit 24, other audit-rel 7, tax 4, other 1) | strict non-audit {nonaudit_strict_2025_pct:.2f}%, broad {nonaudit_broad_2025_pct:.2f}%")
print(f"2016 XRL GM turnout: {egm2016_turnout:.2f}%, for: {egm2016_for_pct:.4f}% | Special div est HK${spec_div_total_est_m:.1f}M, Gov flowback ~HK${spec_div_gov_est_m:.1f}M")
print(f"10yr share dilution 2016-02->2026: +{total_dil_10yr_shares:,.0f} (+{total_dil_10yr_pct:.2f}%), 77.2% occurred in 2016-2019!")
print(f"2016-2019 share of 10yr dilution: {dil_2016_2019_share_of_total:.2f}%")
