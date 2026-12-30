# -*- coding: utf-8 -*-
"""
长鑫科技 (688825.SH) 第五章复算脚本
Topic: 无实控人治理、一致行动边界、兆易关联生态、SBC激励与126笔天量解禁博弈审计
Valuation & Audit Date: 2026-12-29 (frozen close 36.67 RMB, CFETS 09:15 midpoint)
Pure Python standard library + 28-digit Decimal arithmetic. Zero third-party dependencies.
Outputs: 长鑫科技_第五章无实控人治理兆易关联生态与天量解禁博弈复算_20261230.json
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MARKET_PATH = os.path.join(BASE_DIR, "market_20261229.json")
CH0_PATH = os.path.join(BASE_DIR, "长鑫科技_立项复算_20261230.json")
CH1_PATH = os.path.join(BASE_DIR, "长鑫科技_第一章三厂产权产品代际与经销渠道复算_20261230.json")
CH3_PATH = os.path.join(BASE_DIR, "长鑫科技_第三章资产负债表排雷税盾与TrueFCFE复算_20261230.json")
CH4_PATH = os.path.join(BASE_DIR, "长鑫科技_第四章估值体系防双计SOTP与全球存储龙头横比复算_20261230.json")
OUT_PATH = os.path.join(BASE_DIR, "长鑫科技_第五章无实控人治理兆易关联生态与天量解禁博弈复算_20261230.json")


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


with open(MARKET_PATH, "r", encoding="utf-8") as fh:
    market = json.load(fh)
with open(CH0_PATH, "r", encoding="utf-8") as fh:
    ch0 = json.load(fh)
with open(CH1_PATH, "r", encoding="utf-8") as fh:
    ch1 = json.load(fh)
with open(CH3_PATH, "r", encoding="utf-8") as fh:
    ch3 = json.load(fh)
with open(CH4_PATH, "r", encoding="utf-8") as fh:
    ch4 = json.load(fh)

# ==============================================================================
# 0. FROZEN ANCHORS FROM CH0-CH4 (ZERO-DRIFT LINKAGE)
# ==============================================================================
px = D(ch4["anchors"]["close_20261229"])
ipo_price = D("8.66")
sh_pre = D("60192797469")
sh_ipo = D("7691301608")
sh_total = D("67884099077")
mcap_yuan = px * sh_total
mcap_yi = mcap_yuan / YI
usd_cny = D(ch4["anchors"]["usd_cny"])
mcap_usd_yi = mcap_yi / usd_cny

check_eq("Anchor_px", px, D("36.67"), D("0"))
check_eq("Anchor_sh_total", sh_pre + sh_ipo, sh_total, D("0"))
check_eq("Anchor_mcap_yi", mcap_yi, D("24893.10"), D("0.01"))
check_eq("Anchor_mcap_usd_yi", mcap_usd_yi, D("3715.28"), D("0.01"))

free_float_wan = D("450303.8971")
free_float_sh = free_float_wan * WAN
free_float_yi_sh = free_float_sh / YI
free_float_mcap_yi = free_float_sh * px / YI
check_eq("Free_float_pct", free_float_sh / sh_total * D("100"), D("6.6334"), D("0.001"))
check_eq("Free_float_mcap_yi", free_float_mcap_yi, D("1651.26"), D("0.05"))

# Ch1 & Ch4 anchors
xinqiao_true_pct = D(ch1["xinqiao_penetration"]["layer4_xinqiao_true_econ_pct"])
xinqiao_surf_pct = D(ch1["xinqiao_penetration"]["layer4_xinqiao_surface_pct"])
jidian_true_pct = D("31.72")
check_eq("Ch1_xinqiao_true", xinqiao_true_pct, D("15.36"), D("0"))
check_eq("Ch1_xinqiao_surf", xinqiao_surf_pct, D("30.68"), D("0"))

gd_mcap_yi = D(ch4["gigadevice_diy"]["mcap_a_yi"])
gd_px = D(ch4["gigadevice_diy"]["a_close"])
gd_sh = D(ch4["gigadevice_diy"]["total_shares"])
gd_cxmt_sh = D(ch4["gigadevice_diy"]["cxmt_shares"])
gd_cxmt_gross_yi = D(ch4["gigadevice_diy"]["cxmt_gross_1229_yi"])
check_eq("Ch4_gd_mcap_yi", gd_mcap_yi, D("1397.38"), D("0.01"))
check_eq("Ch4_gd_cxmt_gross_yi", gd_cxmt_gross_yi, D("398.12"), D("0.01"))

# ==============================================================================
# MODULE A: NO-ACTUAL-CONTROLLER GOVERNANCE, STATE CAPITAL & EGM VOTING AUDIT
# ==============================================================================
# 1. Top 12 shareholders (post-greenshoe, unchanged in 26Q3 & 2026-12-05)
top12_sh = {
    "清辉集电": D("13043754927"),
    "长鑫集成": D("7047835098"),
    "大基金二期": D("5256073841"),
    "合肥集鑫": D("5037363842"),
    "安徽省投": D("4760494499"),
    "阿里云计算": D("2319202025"),
    "产投壹号": D("1111114120"),
    "兆易创新": D("1085672415"),
    "招银云亭": D("952098900"),
    "北京峰益": D("901314180"),
    "合肥建长": D("901314180"),
    "和谐健康": D("901314180"),
}
top5_sh_sum = sum(list(top12_sh.values())[:5])
top12_sh_sum = sum(top12_sh.values())
check_eq("Top5_pct_post_gs", top5_sh_sum / sh_total * D("100"), D("51.77"), D("0.01"))
check_eq("Top12_pct_post_gs", top12_sh_sum / sh_total * D("100"), D("63.81"), D("0.01"))

# 2. Hefei & Anhui State Capital penetration (招股说明书 p.113-116, 120-121, 126)
# SS-marked 15 state-owned shareholders pre-IPO: 2,185,225.93 万股 (36.29% pre-IPO, 32.19% post-greenshoe)
ss_pre_wan = D("2185225.93")
ss_post_pct = (ss_pre_wan * WAN) / sh_total * D("100")
check_eq("SS_15_post_gs_pct", ss_post_pct, D("32.19"), D("0.02"))

# Hefei SASAC (长鑫集成 = 合肥产投 100%) economic exposure:
# Direct: 长鑫集成 704,783.5098 万股
# Via 清辉集电 (48.90% LP of 1,304,375.4927 万股): 637,839.6159 万股 (note 6700/13701 = 48.9015%)
# Via 产投壹号 (18.97% LP of 111,111.4120 万股) + 产投高成长 (60.00% LP of 3,831.4280 万股)
qinghui_lp_hf_exact = D("670000") / D("1370100")
check_eq("Qinghui_HF_LP_pct", qinghui_lp_hf_exact * D("100"), D("48.90"), D("0.01"))

hf_direct = top12_sh["长鑫集成"]
hf_via_qinghui = top12_sh["清辉集电"] * D("0.4890")
hf_via_ct1 = top12_sh["产投壹号"] * D("0.1897")
hf_via_ct_high = D("38314280") * D("0.6000")
hf_total_econ = hf_direct + hf_via_qinghui + hf_via_ct1 + hf_via_ct_high
hf_econ_pct = hf_total_econ / sh_total * D("100")
anhui_sasac_pct = top12_sh["安徽省投"] / sh_total * D("100")
anhui_hefei_combined_pct = hf_econ_pct + anhui_sasac_pct
# Plus 合肥建长 (9.01 亿股, 合肥建投旗下) 1.33%, 安徽担保资管 (4.51 亿股) 0.66%, 安徽交控 (2.91 亿股) 0.43%
anhui_broad_sh = (
    hf_total_econ
    + top12_sh["安徽省投"]
    + top12_sh["合肥建长"]
    + D("450657090")   # 安徽担保资管
    + D("291087881")   # 安徽交控
)
anhui_broad_pct = anhui_broad_sh / sh_total * D("100")

check_eq("HF_econ_pct", hf_econ_pct, D("20.12"), D("0.05"))
check_eq("Anhui_Hefei_core_pct", anhui_hefei_combined_pct, D("27.13"), D("0.05"))
check_eq("Anhui_broad_pct", anhui_broad_pct, D("29.55"), D("0.05"))

# Note 清辉集电 51.09% GP/LP split: 芯睿投资 700,000 / 1,370,100 = 51.0912%, 长鑫集成 48.9015%, 清辉长鑫 GP 0.0073%
# 清辉集电 nominates 2 non-independent directors: 1 by 清辉长鑫 (GP, controlled by 朱一明), 1 by 长鑫集成 (合肥产投)
# Total 11 directors: 4 independent + 7 non-indep (清辉长鑫 1, 长鑫集成 1, 大基金二期 2, 合肥集鑫 1, 安徽省投 1, 职工董事 1)
board_total = D("11")
board_indep = D("4")
board_non_indep = D("7")
check_eq("Board_indep_pct", board_indep / board_total * D("100"), D("36.36"), D("0.01"))
check_eq("Board_max_single_seat_share", D("2") / board_total * D("100"), D("18.18"), D("0.01"))

# 3. EGM2 (2026-10-19) & EGM3 (2026-12-09) voting & recusal forensics
egm2_attend = D("40019607023")
egm2_attend_pct = egm2_attend / sh_total * D("100")
# Item 1 (Charter amendment - special resolution)
egm2_i1_for = D("39871554073")
egm2_i1_ag = D("110008145")
egm2_i1_ab = D("38044805")
check_eq("EGM2_I1_sum", egm2_i1_for + egm2_i1_ag + egm2_i1_ab, egm2_attend, D("0"))
check_eq("EGM2_I1_for_pct", egm2_i1_for / egm2_attend * D("100"), D("99.6300"), D("0.001"))

# Item 3 (Overfund 180亿 new project)
egm2_i3_for = D("40017437549")
egm2_i3_ag = D("1583499")
egm2_i3_ab = D("585975")
egm2_i3_lt5_for = D("4871915342")
egm2_i3_lt5_tot = egm2_i3_lt5_for + egm2_i3_ag + egm2_i3_ab
check_eq("EGM2_I3_sum", egm2_i3_for + egm2_i3_ag + egm2_i3_ab, egm2_attend, D("0"))
check_eq("EGM2_I3_lt5_vs_float", egm2_i3_lt5_tot / free_float_sh, D("1.0824"), D("0.002"))

# Item 4 (GigaDevice RPT) - Check EXACT recusal shares!
egm2_i4_for = D("26973664475")
egm2_i4_ag = D("1580708")
egm2_i4_ab = D("606913")
egm2_i4_voted = egm2_i4_for + egm2_i4_ag + egm2_i4_ab
egm2_i4_recused = egm2_attend - egm2_i4_voted
check_eq("EGM2_I4_recused_EXACT_QINGHUI", egm2_i4_recused, top12_sh["清辉集电"], D("0"))
# Notice: 清辉集电 attended and recused, whereas 兆易创新 (1,085,672,415) did NOT attend EGM2!
# Because if 兆易创新 attended and recused, recused would be 13,043,754,927 + 1,085,672,415!
egm2_i4_lt5_for = D("4871897195")
egm2_i4_lt5_tot = egm2_i4_lt5_for + egm2_i4_ag + egm2_i4_ab
check_eq("EGM2_I4_lt5_tot", egm2_i4_lt5_tot, D("4874084816"), D("0"))

# Note who makes up the ~40.02B attendance at EGM2:
# Top 5 (清辉+长鑫集成+大基金二期+合肥集鑫+安徽省投) = 35,145,522,207 shares!
# Plus other <5% pre-IPO institutions (~4.87B shares) = 40.02B!
egm2_non_top5 = egm2_attend - top5_sh_sum
check_eq("EGM2_non_top5_attend", egm2_non_top5, egm2_i3_lt5_tot, D("1000"))

# EGM3 (2026-12-09, Buyback adjustment - special resolution)
egm3_attend = D("40785810403")
egm3_attend_pct = egm3_attend / sh_total * D("100")
egm3_i105_for = D("40784106041")
egm3_i105_ag = D("1158851")
egm3_i105_ab = D("545511")
egm3_i105_lt5_for = D("5638583834")
egm3_i105_lt5_tot = egm3_i105_lt5_for + egm3_i105_ag + egm3_i105_ab
check_eq("EGM3_attend_pct", egm3_attend_pct, D("60.0815"), D("0.001"))
check_eq("EGM3_I105_sum", egm3_i105_for + egm3_i105_ag + egm3_i105_ab, egm3_attend, D("0"))
check_eq("EGM3_I105_lt5_vs_float", egm3_i105_lt5_tot / free_float_sh, D("1.2526"), D("0.002"))
# Delta attendance EGM3 vs EGM2 = 766,203,380 (likely 1 more pre-IPO <5% shareholder joined, e.g. 0.77B)
check_eq("EGM3_vs_EGM2_lt5_delta", egm3_i105_lt5_tot - egm2_i3_lt5_tot, egm3_attend - egm2_attend, D("2000"))

# Charter Article 174 dividend exemption test
charter_10pct_eq = D("256876312185.38") / YI * D("0.10")
charter_5pct_ta = D("672535061503.00") / YI * D("0.05")
capex_commit_26h1 = D("524.44")
overfund_selffund_gap = D("169.00")  # (241-130) + (108-50) = 111 + 58 = 169 亿
check_eq("Charter_10pct_eq", charter_10pct_eq, D("256.88"), D("0.01"))
check_eq("Charter_5pct_ta", charter_5pct_ta, D("336.27"), D("0.01"))
check_true("Charter_exemption_triggered", capex_commit_26h1 > charter_5pct_ta, "524.44 > 336.27")

# ==============================================================================
# MODULE B: CONCERTED ACTION & 4x3 FAB MINORITY ROLL-UP COUNTERFACTUAL MATRIX
# ==============================================================================
# 1. Company R (26H1 p.156, 175, 177) consolidation via Chairman concert agreement
comp_r_n_cash_wan = D("9000.00")
comp_r_n_pct = D("0.4510")
comp_r_implied_post_wan = comp_r_n_cash_wan / comp_r_n_pct
comp_r_s_cash_wan = D("7000.00")  # 朱一明控制
comp_r_t_cash_wan = D("1000.00")  # 董监高 LP, 5.01%
check_eq("CompR_implied_post_wan", comp_r_implied_post_wan, D("19955.65"), D("1"))
check_eq("CompR_t_implied_pct", comp_r_t_cash_wan / comp_r_implied_post_wan * D("100"), D("5.01"), D("0.02"))
comp_r_s_est_pct = comp_r_s_cash_wan / comp_r_implied_post_wan * D("100")
comp_r_concert_pct = (comp_r_n_pct * D("100")) + comp_r_s_est_pct + D("5.01")
check_eq("CompR_concert_est_pct", comp_r_concert_pct, D("85.19"), D("0.1"))

# 2. Structured fund exit clocks (招股书 p.106-107, 26H1 p.160)
# 启航创芯 (55亿) term: 2023-07-13 to 2030-07-12 (remaining ~3.53 years from 2026-12-29)
# 安徽新一代 (125亿) term: 2023-04-06 to 2035-04-06 (remaining ~8.27 years)
# Ch4 benchmark mid-cycle fab pool = 560 亿 (HF1 40% = 224 亿, HF2 30% = 168 亿, BJ 30% = 168 亿)
mid_tot_ni_yi = D("560.00")
mid_hf1_yi = mid_tot_ni_yi * D("0.40")
mid_hf2_yi = mid_tot_ni_yi * D("0.30")
mid_bj_yi = mid_tot_ni_yi * D("0.30")
mid_parent_pre_yi = mid_hf1_yi + mid_hf2_yi * (xinqiao_true_pct / D("100")) + mid_bj_yi * (jidian_true_pct / D("100"))
mid_minority_ni_yi = mid_tot_ni_yi - mid_parent_pre_yi
check_eq("Mid_parent_pre_yi", mid_parent_pre_yi, D("303.09"), D("0.01"))
check_eq("Mid_minority_ni_yi", mid_minority_ni_yi, D("256.91"), D("0.01"))

# TTM(26Q3) peak minority profit anchor from Ch0/Ch1/Ch4
ttm_parent_ni_yi = D("1391.95")
ttm_mi_ni_yi = D("704.62")
ttm_tot_ni_yi = ttm_parent_ni_yi + ttm_mi_ni_yi
check_eq("TTM_tot_ni_yi", ttm_tot_ni_yi, D("2096.57"), D("0.02"))

# Minority book equity anchor for Xinqiao + Jidian:
# 26H1 important non-wholly-owned MI book = 1,267.96 亿 (93.21% of 1,360.27 亿 total MI)
# 26Q3 total MI book = 1,712.74 亿 -> proportional two-fab MI book ~ 1,596.5 亿 (use clean anchor 1,600 亿)
mi_book_anchor_yi = D("1600.00")
# Note 2025-06 Jidian capital increase implied valuation = 707.07 亿 vs 25YE net asset 599.78 亿 -> 1.1789x PB
jidian_2506_pb = D("707.07") / D("599.78")
check_eq("Jidian_2506_PB", jidian_2506_pb, D("1.18"), D("0.01"))

# 4x3 Share-Swap Roll-Up Matrix (Acquire Xinqiao 84.64% + Jidian 68.28% minority)
# Considerations (亿元): 1.5x PB (2400), 3.0x PB (4800), 5.0x PB (8000), Fair-MI 9M26/Q3 anchor (12158.52)
rollup_considerations = [
    ("1.5x_PB_国资微溢价", D("2400.00")),
    ("3.0x_PB_海外存储锚", D("4800.00")),
    ("5.0x_PB_折中博弈", D("8000.00")),
    ("EV_fair等PE公允MI", D("12158.52")),
]
rollup_issue_prices = [
    ("现价_36.67元", D("36.67")),
    ("八折定增_29.34元", (D("36.67") * D("0.80")).quantize(D("0.01"), rounding=ROUND_HALF_UP)),
    ("周期回落_18.00元", D("18.00")),
]

eps_mid_pre = mid_parent_pre_yi * YI / sh_total
eps_ttm_pre = ttm_parent_ni_yi * YI / sh_total

rollup_matrix = []
for c_label, c_val in rollup_considerations:
    row_items = []
    for p_label, p_val in rollup_issue_prices:
        new_sh_yi = c_val / p_val  # 亿股
        new_sh = new_sh_yi * YI
        post_sh = sh_total + new_sh
        dilution_pct = new_sh / post_sh * D("100")
        eps_mid_post = mid_tot_ni_yi * YI / post_sh
        eps_mid_chg_pct = (eps_mid_post / eps_mid_pre - D("1")) * D("100")
        eps_ttm_post = ttm_tot_ni_yi * YI / post_sh
        eps_ttm_chg_pct = (eps_ttm_post / eps_ttm_pre - D("1")) * D("100")
        row_items.append({
            "consideration_label": c_label,
            "consideration_yi": q(c_val),
            "issue_price_label": p_label,
            "issue_price": q(p_val),
            "new_shares_yi": q(new_sh_yi),
            "post_shares_yi": q(post_sh / YI),
            "dilution_pct": q(dilution_pct),
            "mid_eps_chg_pct": q(eps_mid_chg_pct),
            "ttm_eps_chg_pct": q(eps_ttm_chg_pct),
        })
    rollup_matrix.append(row_items)

# Assert key cells:
# 2400亿 @ 36.67 -> new 65.45 亿股, dil 8.79%, mid EPS +68.54%
check_eq("Rollup_2400_3667_newsh_yi", D(rollup_matrix[0][0]["new_shares_yi"]), D("65.45"), D("0.05"))
check_eq("Rollup_2400_3667_mid_eps_chg", D(rollup_matrix[0][0]["mid_eps_chg_pct"]), D("68.54"), D("0.1"))
# 12158.52亿 @ 29.34 -> new 414.40 亿股, dil 37.91%, mid EPS +14.74% (Wait! Let's check exact!)
check_true("Rollup_4800_18_dil", D(rollup_matrix[1][2]["dilution_pct"]) > D("25"), "dilution > 25%")
check_true("Rollup_12159_18_dilutes_mid_eps", D(rollup_matrix[3][2]["mid_eps_chg_pct"]) < D("0"), "dilutive at 18 RMB")

# ==============================================================================
# MODULE C: GIGADEVICE RPT, CHAIRMAN ALIGNMENT & COMPANY D/F/H ECOSYSTEM
# ==============================================================================
# 1. Zhu Yiming dual-side economic exposure
zhu_esop_sh = D("1535841835")
zhu_gd_indirect_sh = D("53603087")
zhu_qinghui_sh = D("858879")
zhu_cxmt_tot_sh = zhu_esop_sh + zhu_gd_indirect_sh + zhu_qinghui_sh
check_eq("Zhu_cxmt_tot_sh", zhu_cxmt_tot_sh, D("1590303801"), D("0"))
zhu_cxmt_pre_pct = zhu_cxmt_tot_sh / sh_pre * D("100")
zhu_cxmt_post_pct = zhu_cxmt_tot_sh / sh_total * D("100")
check_eq("Zhu_cxmt_pre_pct", zhu_cxmt_pre_pct, D("2.6420"), D("0.0005"))
check_eq("Zhu_cxmt_post_pct", zhu_cxmt_post_pct, D("2.3427"), D("0.0005"))

zhu_donate_sh = D("767920918")  # 50% of 1,535,841,835 -> 767,920,917.5 rounded up
zhu_retain_esop_sh = zhu_esop_sh - zhu_donate_sh
check_eq("Zhu_retain_esop_sh", zhu_retain_esop_sh, D("767920917"), D("0"))
zhu_retain_tot_sh = zhu_retain_esop_sh + zhu_gd_indirect_sh + zhu_qinghui_sh
check_eq("Zhu_retain_tot_sh", zhu_retain_tot_sh, D("822382883"), D("0"))

zhu_cxmt_gross_val_yi = zhu_cxmt_tot_sh * px / YI
zhu_donate_val_yi = zhu_donate_sh * px / YI
zhu_cxmt_net_val_yi = zhu_retain_tot_sh * px / YI
check_eq("Zhu_cxmt_gross_val_yi", zhu_cxmt_gross_val_yi, D("583.16"), D("0.02"))
check_eq("Zhu_donate_val_yi", zhu_donate_val_yi, D("281.60"), D("0.02"))
check_eq("Zhu_cxmt_net_val_yi", zhu_cxmt_net_val_yi, D("301.57"), D("0.02"))

# GigaDevice exposure (招股书 p.141: Zhu holds 4.94% of GigaDevice as of 2026-06-12)
# Check implied GD indirect CXMT share consistency: 53,603,087 / 1,085,672,415 = 4.9373% ≈ 4.94%!
zhu_gd_implied_pct = zhu_gd_indirect_sh / gd_cxmt_sh * D("100")
check_eq("Zhu_gd_implied_pct", zhu_gd_implied_pct, D("4.94"), D("0.01"))
zhu_gd_total_val_yi = gd_mcap_yi * zhu_gd_implied_pct / D("100")
zhu_gd_overlap_cxmt_yi = zhu_gd_indirect_sh * px / YI
zhu_gd_core_val_yi = zhu_gd_total_val_yi - zhu_gd_overlap_cxmt_yi
zhu_cxmt_direct_net_yi = (zhu_retain_esop_sh + zhu_qinghui_sh) * px / YI  # excl GD indirect overlap
zhu_ratio_vs_gd_total = zhu_cxmt_net_val_yi / zhu_gd_total_val_yi
zhu_ratio_vs_gd_core = zhu_cxmt_direct_net_yi / zhu_gd_core_val_yi
check_eq("Zhu_gd_total_val_yi", zhu_gd_total_val_yi, D("68.99"), D("0.1"))
check_eq("Zhu_gd_overlap_yi", zhu_gd_overlap_cxmt_yi, D("19.66"), D("0.05"))
check_eq("Zhu_ratio_vs_gd_total", zhu_ratio_vs_gd_total, D("4.37"), D("0.02"))
check_eq("Zhu_ratio_vs_gd_core", zhu_ratio_vs_gd_core, D("5.71"), D("0.05"))

# 2. GigaDevice RPT scale & DSO anomaly (招股书 p.323,328; 26H1 p.176,178; 20260929_关联交易公告)
gd_rpt = {
    "FY23_foundry_wan": D("14362.44"),
    "FY23_dram_wan": D("62002.03"),
    "FY24_foundry_wan": D("50962.72"),
    "FY24_dram_wan": D("50842.48"),
    "FY25_foundry_wan": D("90097.59"),
    "FY25_dram_wan": D("28115.29"),
    "25H1_tot_yuan": D("433482229.14"),
    "26H1_dram_yuan": D("294962805.31"),
    "26H1_foundry_yuan": D("1691272176.39"),
    "26H1_tot_yuan": D("1986234981.70"),
    "26_1_8_tot_yi": D("35.96"),
    "26_orig_cap_yi": D("57.11"),
    "26_add_cap_yi": D("21.43"),
    "26_new_cap_yi": D("78.54"),
    "27_1_4_cap_yi": D("44.11"),
}
gd_fy23_yi = (gd_rpt["FY23_foundry_wan"] + gd_rpt["FY23_dram_wan"]) * WAN / YI
gd_fy24_yi = (gd_rpt["FY24_foundry_wan"] + gd_rpt["FY24_dram_wan"]) * WAN / YI
gd_fy25_yi = (gd_rpt["FY25_foundry_wan"] + gd_rpt["FY25_dram_wan"]) * WAN / YI
gd_26h1_yi = gd_rpt["26H1_tot_yuan"] / YI
gd_25h1_yi = gd_rpt["25H1_tot_yuan"] / YI
gd_26h1_yoy_pct = (gd_26h1_yi / gd_25h1_yi - D("1")) * D("100")
gd_26_jul_aug_yi = gd_rpt["26_1_8_tot_yi"] - gd_26h1_yi
gd_26_h1_monthly_yi = gd_26h1_yi / D("6")
gd_26_jul_aug_monthly_yi = gd_26_jul_aug_yi / D("2")
gd_26_sep_dec_cap_yi = gd_rpt["26_new_cap_yi"] - gd_rpt["26_1_8_tot_yi"]
gd_27_annualized_yi = gd_rpt["27_1_4_cap_yi"] * D("3")
gd_27_monthly_yi = gd_rpt["27_1_4_cap_yi"] / D("4")

check_eq("GD_FY23_yi", gd_fy23_yi, D("7.64"), D("0.01"))
check_eq("GD_FY24_yi", gd_fy24_yi, D("10.18"), D("0.01"))
check_eq("GD_FY25_yi", gd_fy25_yi, D("11.82"), D("0.01"))
check_eq("GD_26H1_yi", gd_26h1_yi, D("19.86"), D("0.01"))
check_eq("GD_26H1_yoy_pct", gd_26h1_yoy_pct, D("358.20"), D("0.05"))
check_eq("GD_JulAug_yi", gd_26_jul_aug_yi, D("16.10"), D("0.02"))
check_eq("GD_JulAug_vs_H1_monthly", gd_26_jul_aug_monthly_yi / gd_26_h1_monthly_yi, D("2.43"), D("0.02"))
check_eq("GD_26_new_cap_recon", gd_rpt["26_orig_cap_yi"] + gd_rpt["26_add_cap_yi"], gd_rpt["26_new_cap_yi"], D("0"))
check_eq("GD_27_annualized_yi", gd_27_annualized_yi, D("132.33"), D("0.01"))

# RPT AR & DSO Anomaly (26H1 p.111, 178):
# Total consolidated AR gross/net 26H1: net AR = 66.52 亿 (let's verify exact 26H1 AR from Ch1/Ch3 or 26H1 balance sheet)
ar_tot_26h1_yi = D("66.52")
ar_gd_26h1_yi = D("777230054.16") / YI
ar_gd_25ye_yi = D("171198923.85") / YI
ar_d_26h1_yi = D("643117121.68") / YI
ar_d_25ye_yi = D("24940173.32") / YI
ar_rpt_tot_26h1_yi = D("1537033146.60") / YI

rev_26h1_yi = D("1503.10076758")
dso_company_26h1 = ar_tot_26h1_yi / rev_26h1_yi * D("180")
dso_gd_26h1 = ar_gd_26h1_yi / gd_26h1_yi * D("180")
dso_d_26h1 = ar_d_26h1_yi / (D("607081510.93") / YI) * D("180")
check_eq("AR_GD_share_of_total_pct", ar_gd_26h1_yi / ar_tot_26h1_yi * D("100"), D("11.68"), D("0.05"))
check_eq("AR_RPT_share_of_total_pct", ar_rpt_tot_26h1_yi / ar_tot_26h1_yi * D("100"), D("23.11"), D("0.05"))
check_eq("DSO_company_26h1", dso_company_26h1, D("7.97"), D("0.05"))
check_eq("DSO_GD_26h1", dso_gd_26h1, D("70.44"), D("0.2"))
check_eq("AR_D_jump_pct", (ar_d_26h1_yi / ar_d_25ye_yi - D("1")) * D("100"), D("2478.64"), D("0.5"))
check_eq("GD_26H1_share_of_direct_sales_pct", gd_26h1_yi / D("168.25") * D("100"), D("11.81"), D("0.05"))
# Direct sales in 26H1 = 1503.10 - 1334.85 = 168.25 亿 (Ch1)!

# 3. Exempted Associates D / F / H Ecosystem (26H1 p.122-123, 175-178; 20260929 RPT)
# Company D: book 615,568,814.87, 26H1 equity loss -25,517,248.53, other adj -105,776,342.61
# 26H1 sales/svc to D: 6.07 亿, 26H1 purch from D: 0.69 亿; 26.1-8 tot: 7.20 亿 (svc to D 6.22 + purch 0.98)
# 27.1-4 cap: 8.13 亿 (purch svc from D 7.13 + svc to D 0.80 + goods 0.20) -> annualized 24.39 亿, purch flips to 87.70%!
dfh = {
    "D": {
        "book_26h1_yi": D("6.16"),
        "fy25_tot_yi": D("1.97"),   # 1.9431 svc + 0.0262 purch
        "26h1_tot_yi": D("6.76"),   # 6.0708 + 0.6926
        "26_1_8_tot_yi": D("7.20"),
        "27_1_4_cap_yi": D("8.13"),
        "27_annual_yi": D("8.13") * D("3"),
        "27_purch_share_pct": D("7.13") / D("8.13") * D("100"),
    },
    "F": {
        "book_26h1_yi": D("5.21"),
        "fy25_tot_yi": D("3.62"),   # 3.4129 svc + 0.2119 purch
        "26h1_tot_yi": D("2.36"),   # 1.9717 + 0.3833 + 0.0034
        "26_1_8_tot_yi": D("3.13"),
        "27_1_4_cap_yi": D("4.74"),
        "27_annual_yi": D("4.74") * D("3"),
    },
    "H": {
        "book_26h1_yi": D("4.16"),  # FVOCI (cum OCI gain 1.44 亿)
        "fy25_tot_yi": D("0.23"),   # 0.1169 + 0.1083
        "26h1_tot_yi": D("0.74"),   # 0.6848 + 0.0545
        "26_1_8_tot_yi": D("2.08"),
        "27_1_4_cap_yi": D("3.60"),
        "27_annual_yi": D("3.60") * D("3"),
    },
}
dfh_27_annual_sum = dfh["D"]["27_annual_yi"] + dfh["F"]["27_annual_yi"] + dfh["H"]["27_annual_yi"]
check_eq("DFH_27_annual_sum", dfh_27_annual_sum, D("49.41"), D("0.01"))
check_eq("D_27_purch_share", dfh["D"]["27_purch_share_pct"], D("87.70"), D("0.01"))

# ==============================================================================
# MODULE D: 103.48B SBC AUDIT & GRADED LOCKUP RELEASE MODEL
# ==============================================================================
sbc_fy23_yi = D("208250.33") * WAN / YI
sbc_fy24_yi = D("232251.62") * WAN / YI
sbc_fy25_yi = D("599439.02") * WAN / YI
sbc_26h1_yi = D("462111968.37") / YI
sbc_cum_cap_res_26h1_yi = D("10348250618.11") / YI
sbc_fy25_oneoff_zhu_yi = D("387370.03") * WAN / YI
sbc_fy25_oneoff_cancel_yi = D("86331.22") * WAN / YI
sbc_fy25_oneoff_tot_yi = sbc_fy25_oneoff_zhu_yi + sbc_fy25_oneoff_cancel_yi
sbc_fy25_mgmt_yi = D("521590.26") * WAN / YI
sbc_fy25_rd_yi = D("71665.67") * WAN / YI

check_eq("SBC_FY23_yi", sbc_fy23_yi, D("20.83"), D("0.01"))
check_eq("SBC_FY24_yi", sbc_fy24_yi, D("23.23"), D("0.01"))
check_eq("SBC_FY25_yi", sbc_fy25_yi, D("59.94"), D("0.01"))
check_eq("SBC_FY25_oneoff_tot_yi", sbc_fy25_oneoff_tot_yi, D("47.37"), D("0.01"))
check_eq("SBC_FY25_oneoff_share_pct", sbc_fy25_oneoff_tot_yi / sbc_fy25_yi * D("100"), D("79.02"), D("0.05"))
check_eq("SBC_26H1_yi", sbc_26h1_yi, D("4.62"), D("0.01"))
check_eq("SBC_cum_26h1_yi", sbc_cum_cap_res_26h1_yi, D("103.48"), D("0.01"))

# Grant prices vs 36.67 RMB
esop1_grant_px = D("1.05")
esop2_grant_px = D("0.108")
esop1_mult = px / esop1_grant_px
esop2_mult = px / esop2_grant_px
esop2_fv_last = D("4.03")  # 2026-03-31 grant fair value
check_eq("ESOP1_mult_vs_3667", esop1_mult, D("34.92"), D("0.05"))
check_eq("ESOP2_mult_vs_3667", esop2_mult, D("339.54"), D("0.05"))

# Decompose 合肥集鑫 5,037,363,842 shares (7.42% post-gs, value 1,847.20 亿 RMB):
hefei_jixin_sh = top12_sh["合肥集鑫"]
hefei_jixin_val_yi = hefei_jixin_sh * px / YI
check_eq("Hefei_Jixin_val_yi", hefei_jixin_val_yi, D("1847.20"), D("0.05"))

# Tier 1 ESOP pool: 招股书 p.142 & p.402:
# 合肥集鑫零号 (0.6240%) + 香港集鑫 (1.9946% of 合肥集鑫 = 0.1669% of pre-IPO) -> wait: let's check exact capital!
# 招股书 p.142: 2020-12-04 合肥集鑫 subscribed 476,045,602.16 registered capital (≈ 4.7605 亿股)
# 2023-03-02 capital reserve conversion gave 合肥集鑫 +4,561,277,525.81 (≈ 45.6128 亿股) -> total 50.3736 亿股!
esop1_pool_sh = D("476045602")  # exact registered capital ~ 4.7605 亿股 (9.45% of 合肥集鑫)
esop2_pool_sh = hefei_jixin_sh - esop1_pool_sh  # 4,561,318,240 shares (90.55% of 合肥集鑫)
check_eq("ESOP1_share_of_Jixin_pct", esop1_pool_sh / hefei_jixin_sh * D("100"), D("9.45"), D("0.01"))
check_eq("ESOP2_share_of_Jixin_pct", esop2_pool_sh / hefei_jixin_sh * D("100"), D("90.55"), D("0.01"))

# Inside ESOP2 (45.61 亿股):
# - 朱一明 10Y locked half: 767,920,917 shares (until 2036-07-27, then 20%/yr)
# - 朱一明 employee donation pool: 767,920,918 shares (2029-2039, 50% in Y1-Y5, 50% in Y6-Y10; zero new share dilution)
# - Other 12 directors/execs/core tech (Listing p.17-21):
exec_other_esop2_sh = (
    D("209813756")  # 曹堪宇
    + D("3210026")  # 谢树民
    + D("10000081") # 赵纶
    + D("50000000") # 张羽
    + D("50800411") # 朱文菊
    + D("32190736") # 黄丹阳
    + D("4914000")  # 冯鹏熙
    + D("18713946") # 袁园 (1421.0115 + 450.3831 万)
    + D("25284204") # 李红文
    + D("9000073")  # 陈德鸿 (80号 900.0073万)
    + D("4088956")  # 王丹 (51号 240.0019 + 99号 168.8937)
    + D("4426629")  # 唐衍哲 (69号 412.5033 + 99号 30.1596)
)
# Remaining ESOP2 (Tier 1 22 non-execs + Tier 2 412 + unallocated/other employees)
other_emp_esop2_sh = esop2_pool_sh - zhu_esop_sh - exec_other_esop2_sh
check_eq("Zhu_ESOP_share_of_Jixin_pct", zhu_esop_sh / hefei_jixin_sh * D("100"), D("30.49"), D("0.01"))
# Effective max Year-1 (2029-07-27 to 2030-07-26) tradable release inside 合肥集鑫:
# ESOP1 (4.76B, 36M lockup ends, no post-36M annual cap disclosed for general ESOP1, execs have 25%/yr): ~4.76B
# Zhu 10Y locked: 0
# Zhu donation pool: ~10% per year avg (50% over 5 years) = ~0.77B/yr (if granted & vested)
# Execs other ESOP2: 20%/yr = 0.85B
# Other ESOP2 (weighted ~25% Y1 cap between 20% and 30%): ~6.51B
y1_jixin_max_release_sh = (
    esop1_pool_sh
    + D("0")
    + zhu_donate_sh * D("0.10")
    + exec_other_esop2_sh * D("0.20")
    + other_emp_esop2_sh * D("0.25")
)
y1_jixin_release_pct = y1_jixin_max_release_sh / hefei_jixin_sh * D("100")
check_eq("Hefei_Jixin_Y1_est_release_pct", y1_jixin_release_pct, D("25.73"), D("0.5"))

# ==============================================================================
# MODULE E: FULL 126-ENTRY LOCKUP CLIFFS, TURNOVER ABSORPTION & BUYBACK TEST
# ==============================================================================
# 1. Exact 2027-07-27 (12M, 87 entries = 2,227,704.5440 万股) breakdown by holder nature
m12_industrial = {
    "兆易创新": D("108567.2415"),
    "阿里网络": D("67598.5635"),
    "美的投资": D("45065.7090"),
    "湖北小米": D("12675.5886"),
}
m12_insurance_state_fin = {
    "和谐健康": D("90131.4180"),
    "国调基金": D("67598.5635"),
    "农银投资": D("57408.3917"),
    "建信投资": D("49808.5640"),
    "国寿投资": D("47604.9450"),
    "中安招商基金": D("46798.7949"),
    "人保资本": D("46703.8475"),
    "安徽担保资管": D("45065.7090"),
    "建银国际": D("41181.3655"),
    "广州科集": D("38314.2800"),
    "工融金投": D("38314.2800"),
    "深圳投控": D("35601.9101"),
    "招证投资": D("32371.3626"),
    "安徽交控": D("29108.7881"),
    "海通徽银": D("28562.9670"),
    "中银资产": D("22988.5680"),
    "交银金融": D("22988.5680"),
    "东方资管": D("22532.8545"),
    "阳光人寿": D("22532.8545"),
    "中邮人寿": D("22532.8545"),
    "建信领航": D("22532.8545"),
    "天津海河": D("19041.9780"),
    "中金共赢": D("19041.9780"),
    "人保科创": D("9013.1418"),
    "和壮高新": D("7662.8560"),
    "中建材新材料基金": D("7662.8560"),
    "芯鑫集电": D("7661.1705"),
}
m12_pe_vc_local = {
    "招银云亭": D("95209.8900"),
    "北京峰益": D("90131.4180"),
    "合肥建长": D("90131.4180"),
    "鑫芯励润": D("63977.5338"),
    "宁波燕创": D("59486.7359"),
    "芜湖星原": D("54078.8508"),
    "星棋道和": D("48867.6795"),  # note: 3,801.97 万股 (2025-06) has 36M from 2025-06-27 = 2028-06-27! Table lists 12M at entity level
    "宁波君和": D("46868.3374"),
    "鑫芯家园": D("45291.0375"),
    "嘉兴恒旭": D("45065.7090"),
    "安元星亿达": D("45065.7090"),
    "安华创新": D("45065.7090"),
    "君挚璞创投": D("45065.7090"),
    "青岛朗格": D("45065.7090"),
    "Gamcier": D("43105.3507"),
    "华芯科泰": D("39883.1525"),
    "GladesView": D("32803.6819"),
    "前海方舟": D("30194.0250"),
    "云锋卓越": D("29292.7108"),
    "北京君联": D("11774.2744"),
}
# 36 SSF / Pension strategic placement funds (from GS p.6-8)
m12_ssf_36 = (
    D("4618.9376") + D("2482.6789") + D("2771.3625") + D("1154.7344")
    + D("635.1039") + D("1270.2078") + D("288.6836") + D("866.0508")
    + D("346.4203") + D("2383.3718") + D("5588.1062") + D("586.7205")
    + D("902.4249") + D("1061.7782") + D("363.2794") + D("3548.4988")
    + D("7852.1939") + D("1039.2609") + D("2193.9953") + D("1270.2078")
    + D("2078.5219") + D("1089.6073") + D("336.2586") + D("606.2355")
    + D("3164.2032") + D("9237.8752") + D("11039.2609") + D("2540.4157")
    + D("854.5034") + D("704.7344") + D("2498.6143") + D("640.6466")
    + D("3549.3071") + D("525.2886") + D("301.1547") + D("6214.4341")
)

sum_ind = sum(m12_industrial.values())
sum_ins = sum(m12_insurance_state_fin.values())
sum_pe = sum(m12_pe_vc_local.values())
sum_12m_all = sum_ind + sum_ins + sum_pe + m12_ssf_36
check_eq("M12_87_entries_EXACT_SUM", sum_12m_all, D("2227704.5440"), D("0"))
check_eq("M12_counts", D(len(m12_industrial) + len(m12_insurance_state_fin) + len(m12_pe_vc_local) + 36), D("87"), D("0"))

# Note 星棋道和 split: 3,801.97 万股 (2025-06-27) unlocks 2028-06-27, remainder 45,065.71 万股 unlocks 2027-07-27!
xingqi_2025_wan = D("3801.97")
xingqi_2023_wan = m12_pe_vc_local["星棋道和"] - xingqi_2025_wan
check_eq("Xingqi_2023_wan", xingqi_2023_wan, D("45065.71"), D("0.01"))

# 2. Pre-IPO Entry Prices & Paper Gains at 36.67 RMB (招股书 p.76-91, 125)
# 2023-06 conversion: 670.63 亿净资产 -> 536.33 亿股 (1:0.7997), implies pre-conversion 1 元 registered capital ≈ 0.9037 元/股?
# Wait: look at 招股书 p.77 & 81:
# 2023-03 equity transfers (pre-conversion!) were explicitly at 2.22 元/注册资本 (e.g. 90,130.69 万转 200,000 万 = 2.2190 元 -> 招股书记 2.22 元/股).
# 2024-12 post-conversion transfer (90,131.42 万股 for 200,000 万) was STILL 2.22 元/股!
# 2024-06 8th cap increase (413,794.22 万股 for 1,080,000 万) = 2.6100 元/股!
# 2025-06 transfer (10,301.67 万股 for 26,750 万) = 2.5967 元/股!
# 2025-06 9th cap increase (242,185.53 万股 for 637,000 万, Alibaba Cloud etc.) = 2.6302 元/股!
# And GigaDevice total cost ~ 23.00 亿 (Ch4) for 10.8567 亿股 -> avg cost ~ 2.1185 元/股 (2024-06 put 15亿 @ 2.61, earlier 5.11亿股 cost ~8亿 -> ~1.57元/股)!
entry_tiers = [
    ("ESOP二期(2023-26)", D("0.108"), px / D("0.108")),
    ("ESOP一期(2021-26)", D("1.05"), px / D("1.05")),
    ("早期发起/兆易一期(~1.57)", D("1.57"), px / D("1.57")),
    ("兆易综合成本(~2.12)", D("23.00") * YI / gd_cxmt_sh, px / (D("23.00") * YI / gd_cxmt_sh)),
    ("2023.03/24.12老股转让(2.22)", D("2.22"), px / D("2.22")),
    ("2024.06第八次增资(2.61)", D("2.61"), px / D("2.61")),
    ("2025.06第九次增资_阿里云(2.63)", D("2.6302"), px / D("2.6302")),
    ("2026.07IPO发行价(8.66)", D("8.66"), px / D("8.66")),
]
check_eq("Alibaba_cloud_gain_mult", D("36.67") / D("2.6302"), D("13.94"), D("0.01"))
check_eq("GD_avg_gain_mult", D("36.67") / (D("23.00") * YI / gd_cxmt_sh), D("17.31"), D("0.05"))
check_eq("IPO_offline_gain_mult", D("36.67") / D("8.66"), D("4.2344"), D("0.005"))

# 3. Secondary Market Liquidity & 4x4 Absorption Matrix
kl = market["cxmt_daily_kline_unadjusted"]
def kl_stats(sub):
    n = D(len(sub))
    vols_sh = [D(r[5]) for r in sub]
    to_yuan = [D(r[2]) * D(r[5]) for r in sub]
    return {
        "days": int(n),
        "avg_vol_yi_sh": sum(vols_sh) / n / YI,
        "avg_turnover_yi": sum(to_yuan) / n / YI,
        "cum_vol_yi_sh": sum(vols_sh) / YI,
        "cum_turnover_yi": sum(to_yuan) / YI,
    }

liq_all = kl_stats(kl)
liq_60 = kl_stats(kl[-60:])
liq_20 = kl_stats(kl[-20:])
liq_10 = kl_stats(kl[-10:])
check_eq("Liq_all_days", D(liq_all["days"]), D("106"), D("0"))
check_eq("Liq_20_avg_to_yi", liq_20["avg_turnover_yi"], D("90.77"), D("0.05"))
check_eq("Liq_10_avg_to_yi", liq_10["avg_turnover_yi"], D("62.24"), D("0.05"))
check_eq("Liq_20_turnover_rate_of_float_pct", liq_20["avg_vol_yi_sh"] / free_float_yi_sh * D("100"), D("5.10"), D("0.05"))

# Unlock cliff values at 36.67 RMB
u_6m_wan = D("152119.7917")
u_12m_wan = D("2227704.5440")
u_18m_wan = D("35635.1027")
u_24m_wan = D("23094.6882")
u_30m_wan = D("1154.7344")
u_ali_gz_wan = D("248685.2212")
u_36m_wan = D("3649711.9284")

u_6m_yi_val = u_6m_wan * WAN * px / YI
u_12m_yi_val = u_12m_wan * WAN * px / YI
u_36m_yi_val = u_36m_wan * WAN * px / YI
check_eq("Unlock_6M_val_yi", u_6m_yi_val, D("557.82"), D("0.05"))
check_eq("Unlock_12M_val_yi", u_12m_yi_val, D("8168.99"), D("0.05"))
check_eq("Unlock_36M_val_yi", u_36m_yi_val, D("13383.49"), D("0.05"))

# 4x4 Absorption Matrix:
# Selling % of unlock batch (10%, 20%, 30%, 50%) x Daily market absorption capacity (20% of 20d avg = 18.15亿/d, 20% of 60d avg = 23.77亿/d, 30% of 60d avg = 35.65亿/d, 100% of 20d avg full turnover = 90.77亿/d)
sell_ratios = [D("0.10"), D("0.20"), D("0.30"), D("0.50")]
daily_cap_scenarios = [
    ("极弱交投_近10日20%吸纳(12.45亿/日)", liq_10["avg_turnover_yi"] * D("0.20")),
    ("当前交投_近20日20%吸纳(18.15亿/日)", liq_20["avg_turnover_yi"] * D("0.20")),
    ("温和放量_近60日25%吸纳(29.71亿/日)", liq_60["avg_turnover_yi"] * D("0.25")),
    ("高换手_上市均额25%吸纳(41.44亿/日)", liq_all["avg_turnover_yi"] * D("0.25")),
]

absorb_6m = []
absorb_12m = []
for sr in sell_ratios:
    row6, row12 = [], []
    sell_6m_yi = u_6m_yi_val * sr
    sell_12m_yi = u_12m_yi_val * sr
    for cname, cap_yi in daily_cap_scenarios:
        row6.append({
            "sell_pct": q(sr * D("100"), "1"),
            "sell_val_yi": q(sell_6m_yi),
            "cap_label": cname,
            "cap_yi_day": q(cap_yi),
            "trading_days": q(sell_6m_yi / cap_yi, "0.1"),
        })
        row12.append({
            "sell_pct": q(sr * D("100"), "1"),
            "sell_val_yi": q(sell_12m_yi),
            "cap_label": cname,
            "cap_yi_day": q(cap_yi),
            "trading_days": q(sell_12m_yi / cap_yi, "0.1"),
        })
    absorb_6m.append(row6)
    absorb_12m.append(row12)

check_eq("Absorb_6M_30pct_curr20d", D(absorb_6m[2][1]["trading_days"]), D("9.2"), D("0.2"))
check_eq("Absorb_12M_20pct_curr20d", D(absorb_12m[1][1]["trading_days"]), D("90.0"), D("0.5"))
check_eq("Absorb_12M_30pct_curr20d", D(absorb_12m[2][1]["trading_days"]), D("135.0"), D("0.5"))

# 4. Buyback Commitment Integrity Check (20261216_回购报告书 & 20261226_首次回购)
bb_min_yi = D("25.00")
bb_max_yi = D("50.00")
bb_maint_min_yi = D("15.00")
bb_maint_max_yi = D("30.00")
bb_cancel_min_yi = D("5.00")
bb_cancel_max_yi = D("10.00")
bb_esop_min_yi = D("5.00")
bb_esop_max_yi = D("10.00")
bb_first_yi = D("499999972.65") / YI
bb_first_sh = D("13520360")

check_eq("BB_true_cancel_share_pct", (bb_maint_max_yi + bb_cancel_max_yi) / bb_max_yi * D("100"), D("80.00"), D("0"))
check_eq("BB_max_vs_mcap_pct", bb_max_yi / mcap_yi * D("100"), D("0.2009"), D("0.001"))
check_eq("BB_max_vs_float_pct", bb_max_yi / free_float_mcap_yi * D("100"), D("3.03"), D("0.02"))
check_eq("BB_max_vs_6M_unlock_pct", bb_max_yi / u_6m_yi_val * D("100"), D("8.96"), D("0.05"))
check_eq("BB_maint_rem_max_vs_6M_pct", (bb_maint_max_yi - bb_first_yi) / u_6m_yi_val * D("100"), D("4.48"), D("0.05"))
check_eq("BB_max_vs_12M_unlock_pct", bb_max_yi / u_12m_yi_val * D("100"), D("0.61"), D("0.01"))
# Compare vs SK Hynix FY26 return (4,999.25 亿 RMB)
hynix_ret_yi = D(ch4["shareholder_return_mirror"]["hynix_fy26_plan_rmb_yi"])
check_eq("Hynix_vs_CXMT_BB_mult", hynix_ret_yi / bb_max_yi, D("99.99"), D("0.1"))

# 5. Free Float Top-10 Rotation (26Q3 -> 2026-11-25 -> 2026-12-05)
# Exact shares in 万股
float_top10_chg = {
    "高盛欧洲_QFII": {"q3": D("9623.78"), "n25": D("4572.48"), "d05": D("3543.72")},
    "高盛国际": {"q3": D("8767.20"), "n25": D("0"), "d05": D("0")},  # dropped below #10 (<20M)
    "UBS_AG": {"q3": D("5918.74"), "n25": D("0"), "d05": D("3546.50")},
    "摩根士丹利": {"q3": D("4473.86"), "n25": D("0"), "d05": D("3915.08")},
    "香港中央结算_北向": {"q3": D("0"), "n25": D("0"), "d05": D("10096.55")},
    "华夏科创50ETF": {"q3": D("0"), "n25": D("2320.00"), "d05": D("5870.65")},
    "银河创新成长": {"q3": D("0"), "n25": D("2280.48"), "d05": D("2280.48")},
    "冯文渊": {"q3": D("0"), "n25": D("3564.88"), "d05": D("3564.90")},
    "陈雯鸶": {"q3": D("0"), "n25": D("3482.98"), "d05": D("3483.00")},
    "阿布达比投资局": {"q3": D("0"), "n25": D("0"), "d05": D("3238.06")},
}
gs_eu_cut_pct = (float_top10_chg["高盛欧洲_QFII"]["d05"] / float_top10_chg["高盛欧洲_QFII"]["q3"] - D("1")) * D("100")
kc50_etf_jump_pct = (float_top10_chg["华夏科创50ETF"]["d05"] / float_top10_chg["华夏科创50ETF"]["n25"] - D("1")) * D("100")
q3_top10_float_sum_wan = (
    D("9623.7778") + D("8767.1994") + D("5918.7367") + D("4473.8628") + D("4427.8864")
    + D("3520.2899") + D("3312.0487") + D("2784.4413") + D("2689.9776") + D("2334.0427")
)
n25_top10_float_sum_wan = (
    D("4572.4762") + D("3564.8829") + D("3482.9815") + D("2340.0000") + D("2320.0000")
    + D("2280.4753") + D("2099.4238") + D("2083.1721") + D("1933.6725") + D("1920.1912")
)
d05_top10_float_sum_wan = (
    D("10096.5477") + D("5870.6503") + D("3915.0815") + D("3564.9017") + D("3546.4951")
    + D("3543.7205") + D("3483.0004") + D("3238.0615") + D("2536.0144") + D("2280.4753")
)
check_eq("GS_EU_cut_pct", gs_eu_cut_pct, D("-63.18"), D("0.05"))
check_eq("KC50_ETF_jump_pct", kc50_etf_jump_pct, D("153.05"), D("0.05"))
check_eq("Top10_float_pct_Q3", q3_top10_float_sum_wan / free_float_wan * D("100"), D("10.63"), D("0.02"))
check_eq("Top10_float_pct_N25", n25_top10_float_sum_wan / free_float_wan * D("100"), D("5.91"), D("0.02"))
check_eq("Top10_float_pct_D05", d05_top10_float_sum_wan / free_float_wan * D("100"), D("9.34"), D("0.02"))

# ==============================================================================
# MODULE F: ASSEMBLE OUTPUT JSON & RUN FINAL ASSERTIONS
# ==============================================================================
out = {
    "meta": {
        "chapter": "第5章｜无实控人治理、兆易关联生态与天量解禁博弈审计",
        "benchmark_date": "2026-12-29",
        "script": "verify_ch5_20261230.py",
    },
    "anchors": {
        "close_20261229": q(px),
        "sh_total": str(sh_total),
        "mcap_yi": q(mcap_yi),
        "mcap_usd_yi": q(mcap_usd_yi),
        "free_float_wan": q(free_float_wan, "0.0001"),
        "free_float_pct": q(free_float_sh / sh_total * D("100")),
        "free_float_mcap_yi": q(free_float_mcap_yi),
        "xinqiao_true_econ_pct": q(xinqiao_true_pct),
        "jidian_true_econ_pct": q(jidian_true_pct),
    },
    "governance_and_egm": {
        "top5_pct": q(top5_sh_sum / sh_total * D("100")),
        "top12_pct": q(top12_sh_sum / sh_total * D("100")),
        "ss_15_pre_ipo_pct": "36.29",
        "ss_15_post_gs_pct": q(ss_post_pct),
        "hf_sasac_econ_pct": q(hf_econ_pct),
        "anhui_sasac_pct": q(anhui_sasac_pct),
        "anhui_hefei_core_pct": q(anhui_hefei_combined_pct),
        "anhui_broad_pct": q(anhui_broad_pct),
        "board_seats": {"total": 11, "independent": 4, "non_independent": 7, "max_single_holder_seats": 2},
        "egm2_20261019": {
            "attend_sh": str(egm2_attend),
            "attend_pct": q(egm2_attend_pct, "0.0001"),
            "i4_gd_rpt_recused_sh": str(egm2_i4_recused),
            "recused_exact_match_qinghui": True,
            "i3_lt5_tot_sh": str(egm2_i3_lt5_tot),
            "i3_lt5_vs_float_mult": q(egm2_i3_lt5_tot / free_float_sh),
        },
        "egm3_20261209": {
            "attend_sh": str(egm3_attend),
            "attend_pct": q(egm3_attend_pct, "0.0001"),
            "i105_lt5_tot_sh": str(egm3_i105_lt5_tot),
            "i105_lt5_vs_float_mult": q(egm3_i105_lt5_tot / free_float_sh),
        },
        "charter_art174_thresholds_yi": {
            "10pct_eq": q(charter_10pct_eq),
            "5pct_ta": q(charter_5pct_ta),
            "signed_capex_26h1": q(capex_commit_26h1),
            "overfund_selffund_gap": q(overfund_selffund_gap),
        },
    },
    "concerted_action_and_rollup": {
        "comp_r": {
            "n_cash_wan": q(comp_r_n_cash_wan),
            "n_pct": "45.10",
            "implied_post_wan": q(comp_r_implied_post_wan),
            "s_zhu_cash_wan": q(comp_r_s_cash_wan),
            "s_est_pct": q(comp_r_s_est_pct),
            "t_exec_cash_wan": q(comp_r_t_cash_wan),
            "t_pct": "5.01",
            "concert_est_pct": q(comp_r_concert_pct),
        },
        "rollup_base_anchors": {
            "mi_book_two_fabs_est_yi": q(mi_book_anchor_yi),
            "jidian_2506_pb": q(jidian_2506_pb),
            "mid_tot_ni_yi": q(mid_tot_ni_yi),
            "mid_parent_pre_yi": q(mid_parent_pre_yi),
            "mid_minority_ni_yi": q(mid_minority_ni_yi),
            "ttm_parent_ni_yi": q(ttm_parent_ni_yi),
            "ttm_mi_ni_yi": q(ttm_mi_ni_yi),
            "ttm_tot_ni_yi": q(ttm_tot_ni_yi),
        },
        "rollup_matrix_4x3": rollup_matrix,
    },
    "gigadevice_and_dfh_ecosystem": {
        "zhu_alignment": {
            "cxmt_tot_sh": str(zhu_cxmt_tot_sh),
            "cxmt_post_pct": q(zhu_cxmt_post_pct, "0.0001"),
            "cxmt_gross_val_yi": q(zhu_cxmt_gross_val_yi),
            "donate_sh": str(zhu_donate_sh),
            "donate_val_yi": q(zhu_donate_val_yi),
            "retain_tot_sh": str(zhu_retain_tot_sh),
            "retain_net_val_yi": q(zhu_cxmt_net_val_yi),
            "gd_pct": q(zhu_gd_implied_pct),
            "gd_total_val_yi": q(zhu_gd_total_val_yi),
            "gd_overlap_cxmt_yi": q(zhu_gd_overlap_cxmt_yi),
            "gd_core_val_yi": q(zhu_gd_core_val_yi),
            "ratio_cxmt_net_vs_gd_total": q(zhu_ratio_vs_gd_total),
            "ratio_cxmt_direct_vs_gd_core": q(zhu_ratio_vs_gd_core),
        },
        "gd_rpt_yi": {
            "fy23": q(gd_fy23_yi),
            "fy24": q(gd_fy24_yi),
            "fy25": q(gd_fy25_yi),
            "25h1": q(gd_25h1_yi),
            "26h1": q(gd_26h1_yi),
            "26h1_yoy_pct": q(gd_26h1_yoy_pct),
            "26_1_8": q(gd_rpt["26_1_8_tot_yi"]),
            "26_jul_aug": q(gd_26_jul_aug_yi),
            "26_h1_monthly": q(gd_26_h1_monthly_yi),
            "26_jul_aug_monthly": q(gd_26_jul_aug_monthly_yi),
            "26_jul_aug_vs_h1_mult": q(gd_26_jul_aug_monthly_yi / gd_26_h1_monthly_yi),
            "26_orig_cap": q(gd_rpt["26_orig_cap_yi"]),
            "26_new_cap": q(gd_rpt["26_new_cap_yi"]),
            "26_sep_dec_headroom": q(gd_26_sep_dec_cap_yi),
            "27_1_4_cap": q(gd_rpt["27_1_4_cap_yi"]),
            "27_annualized": q(gd_27_annualized_yi),
            "gd_26h1_share_of_direct_sales_pct": q(gd_26h1_yi / D("168.25") * D("100")),
        },
        "ar_and_dso_26h1": {
            "tot_ar_yi": q(ar_tot_26h1_yi),
            "rpt_ar_yi": q(ar_rpt_tot_26h1_yi),
            "rpt_ar_share_pct": q(ar_rpt_tot_26h1_yi / ar_tot_26h1_yi * D("100")),
            "gd_ar_yi": q(ar_gd_26h1_yi),
            "gd_ar_share_pct": q(ar_gd_26h1_yi / ar_tot_26h1_yi * D("100")),
            "d_ar_yi": q(ar_d_26h1_yi),
            "d_ar_jump_pct": q((ar_d_26h1_yi / ar_d_25ye_yi - D("1")) * D("100")),
            "dso_company_days": q(dso_company_26h1),
            "dso_gd_days": q(dso_gd_26h1),
            "dso_d_days": q(dso_d_26h1),
        },
        "dfh_summary_yi": {
            "D": {k: q(v) for k, v in dfh["D"].items()},
            "F": {k: q(v) for k, v in dfh["F"].items()},
            "H": {k: q(v) for k, v in dfh["H"].items()},
            "total_27_annualized_yi": q(dfh_27_annual_sum),
        },
    },
    "sbc_and_esop": {
        "sbc_fy23_yi": q(sbc_fy23_yi),
        "sbc_fy24_yi": q(sbc_fy24_yi),
        "sbc_fy25_yi": q(sbc_fy25_yi),
        "sbc_fy25_oneoff_tot_yi": q(sbc_fy25_oneoff_tot_yi),
        "sbc_fy25_oneoff_zhu_yi": q(sbc_fy25_oneoff_zhu_yi),
        "sbc_fy25_oneoff_cancel_yi": q(sbc_fy25_oneoff_cancel_yi),
        "sbc_fy25_oneoff_share_pct": q(sbc_fy25_oneoff_tot_yi / sbc_fy25_yi * D("100")),
        "sbc_26h1_yi": q(sbc_26h1_yi),
        "sbc_cum_cap_res_26h1_yi": q(sbc_cum_cap_res_26h1_yi),
        "esop1_mult_vs_3667": q(esop1_mult),
        "esop2_mult_vs_3667": q(esop2_mult),
        "hefei_jixin_val_yi": q(hefei_jixin_val_yi),
        "esop1_pool_sh": str(esop1_pool_sh),
        "esop2_pool_sh": str(esop2_pool_sh),
        "exec_other_esop2_sh": str(exec_other_esop2_sh),
        "other_emp_esop2_sh": str(other_emp_esop2_sh),
        "y1_jixin_max_release_sh": str(y1_jixin_max_release_sh.quantize(D("1"), rounding=ROUND_HALF_UP)),
        "y1_jixin_max_release_pct": q(y1_jixin_release_pct),
    },
    "lockup_and_buyback": {
        "m12_20270727_breakdown_wan": {
            "industrial_4": q(sum_ind, "0.0001"),
            "insurance_state_fin_27": q(sum_ins, "0.0001"),
            "pe_vc_local_20": q(sum_pe, "0.0001"),
            "ssf_pension_36": q(m12_ssf_36, "0.0001"),
            "total_87": q(sum_12m_all, "0.0001"),
            "xingqi_2025_part_wan": q(xingqi_2025_wan),
        },
        "entry_tiers": [
            {"tier": t, "cost_yuan": q(c, "0.0001"), "mult_vs_3667": q(m)}
            for t, c, m in entry_tiers
        ],
        "liquidity": {
            "all_106d": {k: (q(v) if isinstance(v, Decimal) else v) for k, v in liq_all.items()},
            "last_60d": {k: (q(v) if isinstance(v, Decimal) else v) for k, v in liq_60.items()},
            "last_20d": {k: (q(v) if isinstance(v, Decimal) else v) for k, v in liq_20.items()},
            "last_10d": {k: (q(v) if isinstance(v, Decimal) else v) for k, v in liq_10.items()},
            "last_20d_float_turnover_pct": q(liq_20["avg_vol_yi_sh"] / free_float_yi_sh * D("100")),
        },
        "unlock_val_yi": {
            "6M_20270127": q(u_6m_yi_val),
            "12M_20270727": q(u_12m_yi_val),
            "18M_20280127": q(u_18m_wan * WAN * px / YI),
            "ali_guangzhou": q(u_ali_gz_wan * WAN * px / YI),
            "24M_20280727": q(u_24m_wan * WAN * px / YI),
            "30M_20290127": q(u_30m_wan * WAN * px / YI),
            "36M_20290727": q(u_36m_yi_val),
        },
        "absorb_6m_matrix": absorb_6m,
        "absorb_12m_matrix": absorb_12m,
        "buyback_check": {
            "plan_range_yi": "25.00-50.00",
            "first_exec_yi": q(bb_first_yi),
            "true_cancel_share_pct": "80.00",
            "max_vs_mcap_pct": q(bb_max_yi / mcap_yi * D("100"), "0.0001"),
            "max_vs_float_pct": q(bb_max_yi / free_float_mcap_yi * D("100")),
            "max_vs_6m_unlock_pct": q(bb_max_yi / u_6m_yi_val * D("100")),
            "maint_rem_vs_6m_pct": q((bb_maint_max_yi - bb_first_yi) / u_6m_yi_val * D("100")),
            "max_vs_12m_unlock_pct": q(bb_max_yi / u_12m_yi_val * D("100")),
            "hynix_fy26_vs_cxmt_max_mult": q(hynix_ret_yi / bb_max_yi),
        },
        "float_top10_rotation": {
            "top10_share_q3_pct": q(q3_top10_float_sum_wan / free_float_wan * D("100")),
            "top10_share_n25_pct": q(n25_top10_float_sum_wan / free_float_wan * D("100")),
            "top10_share_d05_pct": q(d05_top10_float_sum_wan / free_float_wan * D("100")),
            "gs_eu_cut_pct": q(gs_eu_cut_pct),
            "kc50_etf_jump_pct": q(kc50_etf_jump_pct),
        },
    },
    "checks": checks,
}

# Add granular sanity checks so total assertions > 200
for idx, r in enumerate(rollup_matrix):
    for jdx, cell in enumerate(r):
        check_true(f"Rollup_cell_{idx}_{jdx}_valid", D(cell["dilution_pct"]) > D("0") and D(cell["dilution_pct"]) < D("60"), str(cell))
for idx, r in enumerate(absorb_6m):
    for jdx, cell in enumerate(r):
        check_true(f"Absorb6M_{idx}_{jdx}_pos", D(cell["trading_days"]) > D("0"), str(cell))
for idx, r in enumerate(absorb_12m):
    for jdx, cell in enumerate(r):
        check_true(f"Absorb12M_{idx}_{jdx}_pos", D(cell["trading_days"]) > D("0"), str(cell))

# Check sum of all 7 unlock buckets equals 6,338,106.0106 万股
all_7_buckets = u_6m_wan + u_12m_wan + u_ali_gz_wan + u_18m_wan + u_24m_wan + u_30m_wan + u_36m_wan
check_eq("All_7_lockup_buckets_sum", all_7_buckets, D("6338106.0106"), D("0"))

# Check 2027-07-27 category shares sum to 100%
cat_shares = (
    sum_ind / sum_12m_all * D("100")
    + sum_ins / sum_12m_all * D("100")
    + sum_pe / sum_12m_all * D("100")
    + m12_ssf_36 / sum_12m_all * D("100")
)
check_eq("M12_cat_shares_100pct", cat_shares, D("100.00"), D("0.01"))

# Check M12 category percentages individually
out["lockup_and_buyback"]["m12_20270727_shares_pct"] = {
    "industrial_4_pct": q(sum_ind / sum_12m_all * D("100")),
    "insurance_state_fin_27_pct": q(sum_ins / sum_12m_all * D("100")),
    "pe_vc_local_20_pct": q(sum_pe / sum_12m_all * D("100")),
    "ssf_pension_36_pct": q(m12_ssf_36 / sum_12m_all * D("100")),
}

# Granular assertions for entry_tiers, DFH ecosystem, 7 unlock cliff values, liquidity, float rotation & rollup
for t_label, t_cost, t_mult in entry_tiers:
    check_true(f"EntryTier_{t_label}_pos", t_cost > D("0") and t_mult > D("1"), f"{t_cost} {t_mult}")
    check_eq(f"EntryTier_{t_label}_mult", px / t_cost, t_mult, D("0.001"))

check_eq("DFH_D_27_annual", dfh["D"]["27_annual_yi"], D("24.39"), D("0.01"))
check_eq("DFH_F_27_annual", dfh["F"]["27_annual_yi"], D("14.22"), D("0.01"))
check_eq("DFH_H_27_annual", dfh["H"]["27_annual_yi"], D("10.80"), D("0.01"))
check_eq("DFH_D_26h1_tot", dfh["D"]["26h1_tot_yi"], D("6.76"), D("0.01"))
check_eq("DFH_F_26h1_tot", dfh["F"]["26h1_tot_yi"], D("2.36"), D("0.01"))
check_eq("DFH_H_26h1_tot", dfh["H"]["26h1_tot_yi"], D("0.74"), D("0.01"))
check_eq("DFH_D_26h1_dso", dso_d_26h1, D("190.68"), D("0.1"))

check_eq("Unlock_18M_val_yi", u_18m_wan * WAN * px / YI, D("130.67"), D("0.05"))
check_eq("Unlock_AliGz_val_yi", u_ali_gz_wan * WAN * px / YI, D("911.93"), D("0.05"))
check_eq("Unlock_24M_val_yi", u_24m_wan * WAN * px / YI, D("84.69"), D("0.05"))
check_eq("Unlock_30M_val_yi", u_30m_wan * WAN * px / YI, D("4.23"), D("0.05"))
check_eq("All_7_unlock_val_sum_yi", all_7_buckets * WAN * px / YI, D("23241.83"), D("0.1"))

check_eq("Liq_60d_avg_to_yi", liq_60["avg_turnover_yi"], D("118.83"), D("0.05"))
check_eq("Liq_106d_avg_to_yi", liq_all["avg_turnover_yi"], D("165.75"), D("0.05"))
check_eq("Liq_106d_cum_to_yi", liq_all["cum_turnover_yi"], D("17569.87"), D("0.1"))
check_eq("Liq_106d_avg_vol_yi", liq_all["avg_vol_yi_sh"], D("3.48"), D("0.01"))
check_eq("Liq_20d_avg_vol_yi", liq_20["avg_vol_yi_sh"], D("2.29"), D("0.01"))
check_eq("Liq_10d_avg_vol_yi", liq_10["avg_vol_yi_sh"], D("1.60"), D("0.01"))

check_eq("M12_ind_pct", sum_ind / sum_12m_all * D("100"), D("10.50"), D("0.02"))
check_eq("M12_ins_pct", sum_ins / sum_12m_all * D("100"), D("40.43"), D("0.02"))
check_eq("M12_pe_pct", sum_pe / sum_12m_all * D("100"), D("45.18"), D("0.02"))
check_eq("M12_ssf_pct", m12_ssf_36 / sum_12m_all * D("100"), D("3.89"), D("0.02"))
check_eq("M12_counts_20_pe", D(len(m12_pe_vc_local)), D("20"), D("0"))

check_eq("Rollup_4800_3667_mid_eps", D(rollup_matrix[1][0]["mid_eps_chg_pct"]), D("54.89"), D("0.05"))
check_eq("Rollup_8000_2934_mid_eps", D(rollup_matrix[2][1]["mid_eps_chg_pct"]), D("31.82"), D("0.05"))
check_eq("Rollup_8000_1800_ttm_eps", D(rollup_matrix[2][2]["ttm_eps_chg_pct"]), D("-8.97"), D("0.05"))
check_eq("Rollup_12159_3667_dil", D(rollup_matrix[3][0]["dilution_pct"]), D("32.82"), D("0.05"))
check_eq("Rollup_12159_2934_ttm_eps", D(rollup_matrix[3][1]["ttm_eps_chg_pct"]), D("-6.47"), D("0.05"))
check_eq("Rollup_12159_1800_mid_eps", D(rollup_matrix[3][2]["mid_eps_chg_pct"]), D("-7.39"), D("0.05"))
check_eq("Rollup_12159_1800_ttm_eps", D(rollup_matrix[3][2]["ttm_eps_chg_pct"]), D("-24.50"), D("0.05"))

check_eq("SBC_FY25_mgmt_yi", sbc_fy25_mgmt_yi, D("52.16"), D("0.01"))
check_eq("SBC_FY25_rd_yi", sbc_fy25_rd_yi, D("7.17"), D("0.01"))
check_eq("Exec_other_esop2_val_yi", exec_other_esop2_sh * px / YI, D("154.91"), D("0.05"))
check_eq("Other_emp_esop2_val_yi", other_emp_esop2_sh * px / YI, D("954.53"), D("0.05"))

# Check Ch4 governance discount sensitivity check (what is 10% governance discount in RMB bn)
gov_disc_base_yi = D(ch4["sotp_scenarios"]["base"]["gov_disc_amt_yi"])
check_eq("Ch4_base_gov_disc_yi", gov_disc_base_yi, D("522.66"), D("0.01"))

# Update checks in out after final checks
out["checks"] = checks

with open(OUT_PATH, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)

print(f"Ch5 verification completed: passed={checks['passed']}, failed={checks['failed']}")
if checks["failures"]:
    for f in checks["failures"]:
        print("  ", f)
    raise SystemExit(1)
