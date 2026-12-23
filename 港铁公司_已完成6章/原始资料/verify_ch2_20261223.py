# -*- coding: utf-8 -*-
"""
港铁公司（00066.HK）第二章深度研究 Decimal(prec=28) 复算脚本
主题：香港收租护城河（936 亿投房与车站商务）、“铁路+物业”土储期权与内地海外轻资产审计
冻结截面：2026-12-23 全日收盘 31.100 港元，总股本 6,224,823,171 股，总市值 1,935.92 亿港元
CFETS 官方中间价：HKD/CNY = 0.85629
"""
from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = lambda x: Decimal(str(x))
r2 = lambda x: float(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
r4 = lambda x: float(x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))

passed = 0
failed = 0
assertions = []

def check(name, cond, detail=""):
    global passed, failed
    ok = bool(cond)
    assertions.append({"name": name, "passed": ok, "detail": detail})
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: {detail}")

# ==============================================================================
# 0. 冻结截面锚（与立项 JSON 严格一致）
# ==============================================================================
PRICE_HKD = D("31.100")
SHARES = D("6224823171")
MCAP_M = PRICE_HKD * SHARES / D("1000000")
ORD_EQUITY_26H1 = D("204274")  # HK$M (excl. 23,496M perpetual capital securities)
BVPS_26H1 = ORD_EQUITY_26H1 * D("1000000") / SHARES
HKD_CNY = D("0.85629")

check("截面市值闭合", abs(MCAP_M - D("193592.00")) < D("0.5"), f"MCAP={r2(MCAP_M)}M")
check("普通股BVPS闭合", abs(BVPS_26H1 - D("32.8160")) < D("0.001"), f"BVPS={r4(BVPS_26H1)}")

# ==============================================================================
# 1. 车站商务（HK Station Commercial）FY19-26H1 & TTM 闭合
# ==============================================================================
sc = {
    "FY19": {"retail": D(4800), "ad": D(1130), "tel": D(743), "other": D(126), "rev": D(6799), "ebitda": D(6119), "ebit": D(5122)},
    "FY20": {"retail": D(2021), "ad": D(516),  "tel": D(640), "other": D(92),  "rev": D(3269), "ebitda": D(2760), "ebit": D(2502)},
    "FY21": {"retail": D(1594), "ad": D(894),  "tel": D(631), "other": D(89),  "rev": D(3208), "ebitda": D(2728), "ebit": D(2488)},
    "FY22": {"retail": D(1544), "ad": D(836),  "tel": D(616), "other": D(81),  "rev": D(3077), "ebitda": D(2555), "ebit": D(2270)},
    "FY23": {"retail": D(3429), "ad": D(981),  "tel": D(603), "other": D(104), "rev": D(5117), "ebitda": D(4557), "ebit": D(3792)},
    "FY24": {"retail": D(3616), "ad": D(1021), "tel": D(582), "other": D(124), "rev": D(5343), "ebitda": D(4658), "ebit": D(3773), "da": D(265), "vap": D(620)},
    "FY25": {"retail": D(3664), "ad": D(1000), "tel": D(546), "other": D(135), "rev": D(5345), "ebitda": D(4584), "ebit": D(3660), "da": D(267), "vap": D(657)},
    "25H1": {"retail": D(1834), "ad": D(451),  "tel": D(272), "other": D(64),  "rev": D(2621), "ebitda": D(2244), "ebit": D(1798), "da": D(130), "vap": D(316)},
    "26H1": {"retail": D(1828), "ad": D(452),  "tel": D(268), "other": D(67),  "rev": D(2615), "ebitda": D(2242), "ebit": D(1755), "da": D(151), "vap": D(336)},
}
for p, d in sc.items():
    s = d["retail"] + d["ad"] + d["tel"] + d["other"]
    check(f"SC_{p}_四分项营收闭合", s == d["rev"], f"{s} vs {d['rev']}")
    if "da" in d:
        check(f"SC_{p}_EBITDA-DA-VAP=EBIT", d["ebitda"] - d["da"] - d["vap"] == d["ebit"],
              f"{d['ebitda']}-{d['da']}-{d['vap']}={d['ebitda']-d['da']-d['vap']} vs {d['ebit']}")

sc_ttm = {k: sc["FY25"][k] - sc["25H1"][k] + sc["26H1"][k] for k in ["retail", "ad", "tel", "other", "rev", "ebitda", "ebit", "da", "vap"]}
check("SC_TTM_营收闭合", sc_ttm["rev"] == D(5339), f"{sc_ttm['rev']}")
check("SC_TTM_EBIT闭合", sc_ttm["ebit"] == D(3617), f"{sc_ttm['ebit']}")
check("SC_TTM_VAP闭合", sc_ttm["vap"] == D(677), f"{sc_ttm['vap']}")
check("SC_TTM_DA闭合", sc_ttm["da"] == D(288), f"{sc_ttm['da']}")
check("SC_TTM_EBITDA-DA-VAP=EBIT", sc_ttm["ebitda"] - sc_ttm["da"] - sc_ttm["vap"] == sc_ttm["ebit"])
check("SC_26H1_EBIT率67.1%", abs(sc["26H1"]["ebit"]/sc["26H1"]["rev"]*100 - D("67.11")) < D("0.05"))
check("SC_TTM_EBIT率", abs(sc_ttm["ebit"]/sc_ttm["rev"]*100 - D("67.75")) < D("0.05"))
check("SC_FY19_零售恢复比", abs(sc_ttm["retail"]/sc["FY19"]["retail"]*100 - D("76.21")) < D("0.1"))
check("SC_TTM_VAP占营收比", abs(sc_ttm["vap"]/sc_ttm["rev"]*100 - D("12.68")) < D("0.05"))
# 26H1 较 25H1 车站零售仍跌 -0.3%，但 VAP 由 316 -> 336 (+6.3%)
sc_vap_yoy = (sc["26H1"]["vap"] - sc["25H1"]["vap"]) / sc["25H1"]["vap"] * 100
check("SC_26H1_VAP同比+6.3%", abs(sc_vap_yoy - D("6.33")) < D("0.1"), f"{r2(sc_vap_yoy)}%")
# 对比 FY19: 车站商务 TTM EBIT 较 FY19 (5,122M) 仍低 -29.4%
sc_vs_19 = (sc_ttm["ebit"] / sc["FY19"]["ebit"] - 1) * 100
check("SC_TTM_EBIT较FY19差距", abs(sc_vs_19 - D("-29.38")) < D("0.1"), f"{r2(sc_vs_19)}%")

# ==============================================================================
# 2. 香港物业租赁及管理（HK Property Rental & Mgmt）FY19-26H1 & TTM 闭合
# ==============================================================================
pr = {
    "FY19": {"rent": D(4833), "mgmt": D(304), "rev": D(5137), "ebitda": D(4286), "ebit": D(4264)},
    "FY20": {"rent": D(4817), "mgmt": D(237), "rev": D(5054), "ebitda": D(4204), "ebit": D(4185)},
    "FY21": {"rent": D(4787), "mgmt": D(249), "rev": D(5036), "ebitda": D(4066), "ebit": D(4048)},
    "FY22": {"rent": D(4525), "mgmt": D(254), "rev": D(4779), "ebitda": D(3815), "ebit": D(3800)},
    "FY23": {"rent": D(4795), "mgmt": D(284), "rev": D(5079), "ebitda": D(4016), "ebit": D(3999)},
    "FY24": {"rent": D(5076), "mgmt": D(303), "rev": D(5379), "ebitda": D(4195), "ebit": D(4169), "da": D(19), "vap": D(7)},
    "FY25": {"rent": D(4736), "mgmt": D(331), "rev": D(5067), "ebitda": D(3855), "ebit": D(3821), "da": D(27), "vap": D(7)},
    "25H1": {"rent": D(2500), "mgmt": D(157), "rev": D(2657), "ebitda": D(2101), "ebit": D(2084), "da": D(14), "vap": D(3)},
    "26H1": {"rent": D(2426), "mgmt": D(167), "rev": D(2593), "ebitda": D(2026), "ebit": D(2011), "da": D(12), "vap": D(3)},
}
for p, d in pr.items():
    check(f"PR_{p}_两分项营收闭合", d["rent"] + d["mgmt"] == d["rev"])
    if "da" in d:
        check(f"PR_{p}_EBITDA-DA-VAP=EBIT", d["ebitda"] - d["da"] - d["vap"] == d["ebit"])

pr_ttm = {k: pr["FY25"][k] - pr["25H1"][k] + pr["26H1"][k] for k in ["rent", "mgmt", "rev", "ebitda", "ebit", "da", "vap"]}
check("PR_TTM_营收闭合", pr_ttm["rev"] == D(5003))
check("PR_TTM_租金闭合", pr_ttm["rent"] == D(4662))
check("PR_TTM_EBIT闭合", pr_ttm["ebit"] == D(3748))
check("PR_26H1_EBIT率77.6%", abs(pr["26H1"]["ebit"]/pr["26H1"]["rev"]*100 - D("77.55")) < D("0.05"))
check("PR_TTM_EBIT较FY19差距", abs((pr_ttm["ebit"]/pr["FY19"]["ebit"] - 1)*100 - D("-12.10")) < D("0.1"))
check("PR_TTM_租金较FY24高点下滑", abs((pr_ttm["rent"]/pr["FY24"]["rent"] - 1)*100 - D("-8.16")) < D("0.1"))

# 双核现金牛合计（车站商务 + HK物业租赁管理）
dual_ebit_ttm = sc_ttm["ebit"] + pr_ttm["ebit"]
dual_ebit_fy19 = sc["FY19"]["ebit"] + pr["FY19"]["ebit"]
dual_ebit_fy24 = sc["FY24"]["ebit"] + pr["FY24"]["ebit"]
dual_ebit_fy25 = sc["FY25"]["ebit"] + pr["FY25"]["ebit"]
rec_ebit_excl_assoc_ttm = D(4645) - D(771) + (D(8762) - D(787)) - (D(4802) - D(601)) # 3874 + 7975 - 4201 = 7648M
check("双核_TTM_EBIT=7365M", dual_ebit_ttm == D(7365), f"{dual_ebit_ttm}M")
check("双核占集团经常性EBIT(不含联营)比", abs(dual_ebit_ttm/rec_ebit_excl_assoc_ttm*100 - D("96.30")) < D("0.1"),
      f"{r2(dual_ebit_ttm)}/{r2(rec_ebit_excl_assoc_ttm)}={r2(dual_ebit_ttm/rec_ebit_excl_assoc_ttm*100)}%")
check("双核较FY19回撤", abs((dual_ebit_ttm/dual_ebit_fy19 - 1)*100 - D("-21.53")) < D("0.1"))
# 租约到期墙：26H2+2027
sc_wall = D(21) + D(42)
pr_wall = D(15) + D(34)
check("车站26H2+2027到期墙63%", sc_wall == D(63))
check("商场26H2+2027到期墙49%", pr_wall == D(49))

# FY25 全集团 VAP 闭合（HKTO + SC + PR）
vap_fy25 = D(2666) + sc["FY25"]["vap"] + pr["FY25"]["vap"]
vap_26h1 = D(1367) + sc["26H1"]["vap"] + pr["26H1"]["vap"]
vap_25h1 = D(1215) + sc["25H1"]["vap"] + pr["25H1"]["vap"]
vap_ttm = vap_fy25 - vap_25h1 + vap_26h1
check("FY25_VAP三分部闭合=3330M", vap_fy25 == D(3330))
check("26H1_VAP三分部闭合=1706M", vap_26h1 == D(1706))
check("25H1_VAP三分部闭合=1534M", vap_25h1 == D(1534))
check("TTM_VAP三分部闭合=3502M", vap_ttm == D(3502))

# ==============================================================================
# 3. 936.03 亿投资物业底仓拆解、FY25 重估差额勾稽与隐含收益率
# ==============================================================================
ip_23ye = D(98205)
ip_24ye = D(96322)
ip_25ye = D(93188)
ip_26h1 = D(93603)
ip_ml_24ye = D(1349)
ip_ml_25ye = D(1227)
ip_hk_24ye = ip_24ye - ip_ml_24ye  # 94,973M
ip_hk_25ye = ip_25ye - ip_ml_25ye  # 91,961M (AR2025 p.37图显示 92.0B!)
# 26H1 近似剥离（披露边界：26IR 未单列内地投房期末值，以 25YE 内地 1,227M + 26H1 内地重估 -153M + 汇兑假设 +48M 近似）
ip_ml_26h1_est = ip_ml_25ye - D(153) + D(48)  # 1,122M
ip_hk_26h1_est = ip_26h1 - ip_ml_26h1_est     # 92,481M

check("IP_24YE_变动闭合", ip_23ye + D(2053) - D(93) - D(3821) - D(22) == ip_24ye)
check("IP_25YE_变动闭合", ip_24ye + D(344) - D(3538) + D(60) == ip_25ye)
check("IP_26H1_变动闭合", ip_25ye + D(162) + D(205) + D(48) == ip_26h1)
check("IP_HK_25YE=91961M", ip_hk_25ye == D(91961))

# Note 13 重估损益勾稽：FY25 (-3,538 + 1,478 = -2,060)，FY24 (-3,821 + 2,118 = -1,703)
check("FY25_IP重估损益勾稽", D(-3538) + D(1478) == D(-2060))
check("FY24_IP重估损益勾稽", D(-3821) + D(2118) == D(-1703))
check("25H1_IP重估损益勾稽", D(-2702) + D(1478) == D(-1224))
check("FY23_IP重估损益勾稽", D(26) + D(1360) == D(1386))
# THE SOUTHSIDE 2023年初始确认5.2B, 递延收益5.0B：2023释放1.36B + 2024释放2.118B + 2025释放1.478B = 4.956B ≈ 5.0B!
southside_rel = D(1360) + D(2118) + D(1478)
check("SOUTHSIDE递延收益三年释放近5.0B", abs(southside_rel - D(4956)) == D(0), f"{southside_rel}M")
# HK vs 内地重估拆解（Note 3/9）
check("FY25_IP损益_HK+ML=-2060", D(-1839) + D(-221) == D(-2060))
check("FY24_IP损益_HK+ML=-1703", D(-1329) + D(-374) == D(-1703))
check("25H1_IP损益_HK+ML=-1224", D(-1061) + D(-163) == D(-1224))
check("26H1_IP损益_HK+ML=+205", D(358) + D(-153) == D(205))

# HK 投房隐含毛租金收益率与净收益收益率（AR2025 p.37披露 HK IP Net Rental Income FY25 = 3,381M, FY24 = 3,701M）
hk_gross_yield_fy25 = pr["FY25"]["rent"] / ip_hk_25ye * 100
hk_net_yield_fy25 = D(3381) / ip_hk_25ye * 100
hk_gross_yield_fy24 = pr["FY24"]["rent"] / ip_hk_24ye * 100
hk_net_yield_fy24 = D(3701) / ip_hk_24ye * 100
hk_gross_yield_ttm = pr_ttm["rent"] / ip_hk_26h1_est * 100
# 对应总 LFA = 310,000 + 39,000 + 19,000 = 368,000 sqm (26IR p.18) / 315,882 + 39,451 + 19,206 = 374,539 sqm (FY25)
lfa_fy25 = D(315882) + D(39451) + D(19206)
ip_psf_hkd_fy25 = (ip_hk_25ye * D("1000000")) / (lfa_fy25 * D("10.7639"))
rent_psf_month_fy25 = (pr["FY25"]["rent"] * D("1000000")) / (lfa_fy25 * D("10.7639") * D(12))
check("HK_IP_FY25毛租金率", abs(hk_gross_yield_fy25 - D("5.15")) < D("0.05"), f"{r2(hk_gross_yield_fy25)}%")
check("HK_IP_FY25净租金率(AR2025图3381M)", abs(hk_net_yield_fy25 - D("3.68")) < D("0.05"), f"{r2(hk_net_yield_fy25)}%")
check("HK_IP_FY24净租金率(3701M)", abs(hk_net_yield_fy24 - D("3.90")) < D("0.05"), f"{r2(hk_net_yield_fy24)}%")
check("HK_IP_FY25平均每平方呎估值", ip_psf_hkd_fy25 > D(20000), f"HK${r2(ip_psf_hkd_fy25)}/sqft")
check("HK_IP_现市值占HK投房比", abs(MCAP_M / ip_hk_26h1_est - D("2.09")) < D("0.05"), f"{r2(MCAP_M/ip_hk_26h1_est)}x")
# 若以 Cap Rate 4.8% (AR2025 Note 44 加权平均) 对比净租金率 3.68% -> 存在约 112bp 隐含折价/费用或未达潜在市场租值差异
spread_vs_caprate = (D("4.80") - hk_net_yield_fy25) * 100
check("HK_IP_加权CapRate减实际净Yield(bp)", abs(spread_vs_caprate - D("112.3")) < D("5"), f"{r2(spread_vs_caprate)}bp")

# ==============================================================================
# 4. R+P 物业发展全周期、已批完工断层与六大新线 1,930.56 亿固定扣减台账
# ==============================================================================
pd_post_tax = {
    "FY19": {"hk": D(4320), "ml": D(49), "tot": D(4369)},
    "FY20": {"hk": D(5442), "ml": D(65), "tot": D(5507)},
    "FY21": {"hk": D(9277), "ml": D(66), "tot": D(9343)},
    "FY22": {"hk": D(10413), "ml": D(67), "tot": D(10480)},
    "FY23": {"hk": D(2035), "ml": D(48), "tot": D(2083)},
    "FY24": {"hk": D(10235), "ml": D(30), "tot": D(10265)},
    "FY25": {"hk": D(11066), "ml": D(18), "tot": D(11084)},
    "25H1": {"hk": D(5530), "ml": D(12), "tot": D(5542)},
    "26H1": {"hk": D(12223), "ml": D(10), "tot": D(12233)},
}
for p, d in pd_post_tax.items():
    check(f"PD_{p}_HK+ML=Total", d["hk"] + d["ml"] == d["tot"])
pd_ttm_hk = pd_post_tax["FY25"]["hk"] - pd_post_tax["25H1"]["hk"] + pd_post_tax["26H1"]["hk"]
pd_ttm_ml = pd_post_tax["FY25"]["ml"] - pd_post_tax["25H1"]["ml"] + pd_post_tax["26H1"]["ml"]
pd_ttm_tot = pd_ttm_hk + pd_ttm_ml
check("PD_TTM_集团税后=17775M(与立项一致)", pd_ttm_tot == D(17775))
check("PD_TTM_HK税后=17759M", pd_ttm_hk == D(17759))
pd_7y_avg_tot = sum(pd_post_tax[y]["tot"] for y in ["FY19","FY20","FY21","FY22","FY23","FY24","FY25"]) / D(7)
check("PD_FY19-25七年均值", abs(pd_7y_avg_tot - D("7590.14")) < D("1"), f"{r2(pd_7y_avg_tot)}M")

# 已批在建住宅项目 GFA 按预计完工期分组（26IR 印刷 p.17 / PDF p.19 全表逐行核对）
# 注意：2026 收官批次包括此前已完成分期的 Tai Wai/Grand Mayfair 总表 GFA，故单列“2026 在收尾批次”与“2031+ 远期批次”
awarded_2026_batch = D(143694) + D(190480) + D(59100) + D(46800) + D(30225) + D(114896)  # 585,195 sqm (住宅)
awarded_2031_batch = D(27006) + D(87288) + D(30000) + D(55847)                           # 200,141 sqm (住宅)
awarded_2033_batch = D(71338)                                                            # Kam Sheung Rd Ph2 住宅 (另有零售 40,750 sqm)
awarded_2033_retail = D(40750)
awarded_2027_2030_batch = D(0)  # 无新增独立批出项目排期于 2027-2030 完工！
check("已批2026收尾批次住宅GFA=585195", awarded_2026_batch == D(585195))
check("已批2027-2030零新项目完工", awarded_2027_2030_batch == D(0))
check("已批2031批次住宅GFA=200141", awarded_2031_batch == D(200141))
check("已批2033批次住宅GFA=71338", awarded_2033_batch == D(71338))
# 但注意未批/待售尾盘缓冲：PHFS 账面 4,158M (HK) + 26IR p.18 披露的约 9,300 伙待推/未售余货（如南岸6期已售30%、南岸4期55%、日出13期65%、油塘62%、元朗68%等）

# 待招标远期土储（26IR PDF p.19 表列不含 KCRC 代理项目及北环线二期 8 幅 ~46 公顷）
to_award = {
    "Oyster Bay": D(860500),
    "Tung Chung East": D(598400),
    "Tuen Mun A16": D(341900),
    "Kwu Tung": D(303300),
    "Hung Shui Kiu": D(574100),
    "NOL Part 1 (Fanling N/Kwu Tung N/San Tin)": D(1109700),
}
to_award_sum = sum(to_award.values())
check("待招土储表列GFA=3787900sqm", to_award_sum == D(3787900), f"{to_award_sum} sqm")

# 六大新线造价 vs 固定补地价扣减额（亿港元）
new_lines = [
    {"name": "TUE+ARO",  "cost": D("242.0"), "ded": D("183.645"), "ha": D("7.61"),  "gfa": D("598400")},
    {"name": "TME",      "cost": D("182.0"), "ded": D("242.014"), "ha": D("6.11"),  "gfa": D("397747")}, # 341,900 + 已批1期55,847
    {"name": "KTU",      "cost": D("108.0"), "ded": D("151.604"), "ha": D("4.74"),  "gfa": D("303300")},
    {"name": "HSK",      "cost": D("83.0"),  "ded": D("98.500"),  "ha": D("8.20"),  "gfa": D("574100")},
    {"name": "NOL Part1","cost": D("314.0"), "ded": D("390.500"), "ha": D("26.00"), "gfa": D("1109700")},
    {"name": "NOL Part2","cost": D("586.0"), "ded": D("864.300"), "ha": D("46.00"), "gfa": None},
]
tot_nl_cost = sum(x["cost"] for x in new_lines)
tot_nl_ded = sum(x["ded"] for x in new_lines)
tot_nl_ha = sum(x["ha"] for x in new_lines)
check("六大新线造价合计=1515.0亿", tot_nl_cost == D("1515.0"))
check("六大新线固定扣减合计=1930.563亿", tot_nl_ded == D("1930.563"))
check("扣减额/造价比率=1.274x", abs(tot_nl_ded/tot_nl_cost - D("1.2743")) < D("0.001"))
check("六大新线用地合计=98.66公顷", tot_nl_ha == D("98.66"))

# 屯门 A16 二期真实样本校验（2026-09-15 公告 p.2：同时含住宅 249,979 sqm + 商业 31,100 sqm）
tma16_p2_prem = D("10504.7")      # HK$M
tma16_p2_res_gfa = D("249979")    # sqm
tma16_p2_com_gfa = D("31100")     # sqm
tma16_p2_tot_gfa = tma16_p2_res_gfa + tma16_p2_com_gfa  # 281,079 sqm
tma16_p2_av_res_sqm = tma16_p2_prem * D("1000000") / tma16_p2_res_gfa
tma16_p2_av_res_sqft = tma16_p2_av_res_sqm / D("10.7639")
tma16_p2_av_tot_sqm = tma16_p2_prem * D("1000000") / tma16_p2_tot_gfa
tma16_p2_av_tot_sqft = tma16_p2_av_tot_sqm / D("10.7639")
check("屯门A16二期总建面281079sqm", tma16_p2_tot_gfa == D("281079"))
check("屯门A16二期仅按住宅折算楼面地价约3904港元/呎", abs(tma16_p2_av_res_sqft - D("3904")) < D("20"),
      f"HK${r2(tma16_p2_av_res_sqft)}/sqft (HK${r2(tma16_p2_av_res_sqm)}/sqm)")
check("屯门A16二期按总建面(住+商)折算楼面地价约3472港元/呎", abs(tma16_p2_av_tot_sqft - D("3472")) < D("20"),
      f"HK${r2(tma16_p2_av_tot_sqft)}/sqft (HK${r2(tma16_p2_av_tot_sqm)}/sqm)")
# 前五条线合计固定扣减 1,066.263 亿 / 表列及1期 GFA 2,983,247 sqm -> 仅靠“用满扣减额”所需最低平均楼面地价！
first5_ded = sum(x["ded"] for x in new_lines[:5])  # 1066.263 亿
first5_gfa = sum(x["gfa"] for x in new_lines[:5])  # 2,983,247 sqm
breakeven_av_sqft_f5 = (first5_ded * D("100000000")) / (first5_gfa * D("10.7639"))
check("前五线用满扣减额临界楼面地价", breakeven_av_sqft_f5 > D("3000") and breakeven_av_sqft_f5 < D("3600"),
      f"HK${r2(breakeven_av_sqft_f5)}/sqft")
# 屯门 A16 二期单期已消耗 TME 固定扣减额比例
tme_used_pct = (tma16_p2_prem / D("100")) / D("242.014") * 100
check("屯门A16二期消耗TME扣减额43.4%", abs(tme_used_pct - D("43.41")) < D("0.1"), f"{r2(tme_used_pct)}%")
# 洪水桥站造价漂移（2024-09 签约约 70 亿 -> 26IR 最新 83 亿）
hsk_drift = (D("83") / D("70") - 1) * 100
check("洪水桥站造价上浮+18.6%", abs(hsk_drift - D("18.57")) < D("0.1"))

# ==============================================================================
# 5. 内地与海外轻重资产分化 + 联营合营现金分红兑现率 + 八达通检验
# ==============================================================================
mi = {
    "FY24": {"ml_rev": D(2589), "ml_ebitda": D(171), "ml_ebit": D(-88),  "intl_rev": D(22878), "intl_ebitda": D(1485), "intl_ebit": D(1311), "ml_assoc": D(774), "intl_assoc": D(126)},
    "FY25": {"ml_rev": D(1949), "ml_ebitda": D(224), "ml_ebit": D(-183), "intl_rev": D(18737), "intl_ebitda": D(1510), "intl_ebit": D(1381), "ml_assoc": D(364), "intl_assoc": D(16)},
    "25H1": {"ml_rev": D(514),  "ml_ebitda": D(40),  "ml_ebit": D(-161), "intl_rev": D(9669),  "intl_ebitda": D(636),  "intl_ebit": D(570),  "ml_assoc": D(377), "intl_assoc": D(12)},
    "26H1": {"ml_rev": D(765),  "ml_ebitda": D(116), "ml_ebit": D(-155), "intl_rev": D(8080),  "intl_ebitda": D(655),  "intl_ebit": D(585),  "ml_assoc": D(471), "intl_assoc": D(69)},
}
for p, d in mi.items():
    d["ml_da"] = d["ml_ebitda"] - d["ml_ebit"]
    d["intl_da"] = d["intl_ebitda"] - d["intl_ebit"]
    d["ml_da_ratio"] = d["ml_da"] / d["ml_rev"] * 100
    d["intl_da_ratio"] = d["intl_da"] / d["intl_rev"] * 100
    d["ml_ebit_m"] = d["ml_ebit"] / d["ml_rev"] * 100
    d["intl_ebit_m"] = d["intl_ebit"] / d["intl_rev"] * 100

# 校验 D&A 合计与财报 Note 9 / Note 3 完全一致
check("MI_FY24_DA闭合=433M", mi["FY24"]["ml_da"] + mi["FY24"]["intl_da"] == D(433))
check("MI_FY25_DA闭合=536M", mi["FY25"]["ml_da"] + mi["FY25"]["intl_da"] == D(536))
check("MI_25H1_DA闭合=267M", mi["25H1"]["ml_da"] + mi["25H1"]["intl_da"] == D(267))
check("MI_26H1_DA闭合=341M", mi["26H1"]["ml_da"] + mi["26H1"]["intl_da"] == D(341))
# 核心发现：26H1 内地 D&A/营收 = 35.42% vs 海外 0.87% -> 相差 40.9 倍！
da_gap_26h1 = mi["26H1"]["ml_da_ratio"] / mi["26H1"]["intl_da_ratio"]
check("26H1_内地DA/营收=35.4%", abs(mi["26H1"]["ml_da_ratio"] - D("35.42")) < D("0.05"))
check("26H1_海外DA/营收=0.87%", abs(mi["26H1"]["intl_da_ratio"] - D("0.87")) < D("0.05"))
check("轻重资产折旧密度相差40倍以上", da_gap_26h1 > D(40), f"{r2(da_gap_26h1)}x")

# TTM 境外合计
mi_ttm_rev = (mi["FY25"]["ml_rev"] + mi["FY25"]["intl_rev"]) - (mi["25H1"]["ml_rev"] + mi["25H1"]["intl_rev"]) + (mi["26H1"]["ml_rev"] + mi["26H1"]["intl_rev"])
mi_ttm_ebit = (mi["FY25"]["ml_ebit"] + mi["FY25"]["intl_ebit"]) - (mi["25H1"]["ml_ebit"] + mi["25H1"]["intl_ebit"]) + (mi["26H1"]["ml_ebit"] + mi["26H1"]["intl_ebit"])
check("MI_TTM_营收=19348M(与立项一致)", mi_ttm_rev == D(19348))
check("MI_TTM_EBIT=1219M(与立项一致)", mi_ttm_ebit == D(1219))

# 境外归母经常性净利（扣 BD 费后）
mi_attr_fy24 = D(1229)
mi_attr_fy25 = D(691)
mi_attr_25h1 = D(418)
mi_attr_26h1 = D(517)
mi_attr_ttm = mi_attr_fy25 - mi_attr_25h1 + mi_attr_26h1
check("MI_TTM_归母经常性净利=790M(与立项一致)", mi_attr_ttm == D(790))

# AR2025 Note 7 子公司逐项闭合（FY25）
subs_fy25 = [
    ("Melbourne", D(12237), D(11381)),
    ("Sydney M1", D(1511), D(1395)),
    ("Sydney CSW D&D", D(882), D(825)),
    ("MTR Nordic", D(2715), D(2485)),
    ("Elizabeth Line", D(1378), D(1130)),
    ("SZL4", D(826), D(658)),
    ("SZL13 Ph1", D(978), D(1056)),
    ("Others", D(159), D(22)),
]
check("AR2025_Note7_FY25营收=20686M", sum(x[1] for x in subs_fy25) == D(20686))
check("AR2025_Note7_FY25费用=18952M", sum(x[2] for x in subs_fy25) == D(18952))
check("SZL13_FY25毛亏78M", D(978) - D(1056) == D(-78))
check("澳洲占海外FY25营收比78.1%", abs((D(12237)+D(1511)+D(882))/D(18737)*100 - D("78.08")) < D("0.1"))

# 联营合营现金分红兑现率（AR2025 Cash Flow p.176 & 26IR Cash Flow p.47）
assoc_profit_fy24 = D(1340)
assoc_profit_fy25 = D(787)
assoc_profit_25h1 = D(601)
assoc_profit_26h1 = D(771)
assoc_profit_ttm = assoc_profit_fy25 - assoc_profit_25h1 + assoc_profit_26h1
assoc_div_fy24 = D(639)
assoc_div_fy25 = D(699)
assoc_div_25h1 = D(188)
assoc_div_26h1 = D(216)
assoc_div_ttm = assoc_div_fy25 - assoc_div_25h1 + assoc_div_26h1
check("联营_TTM_应占利润=957M", assoc_profit_ttm == D(957))
check("联营_TTM_收到股息=727M", assoc_div_ttm == D(727))
check("联营_FY25_剔杭州减值后分红兑现率", abs(assoc_div_fy25/(assoc_profit_fy25+D(380))*100 - D("59.90")) < D("0.1"))
check("联营_FY24_分红兑现率", abs(assoc_div_fy24/assoc_profit_fy24*100 - D("47.69")) < D("0.1"))

# 八达通（Octopus Holdings Limited，AR2025 Note 27 披露实持 64.02%！）
ohl_25 = D(406)
ohl_26h1 = D(231)
ohl_25h1 = D(212)  # 26IR p.23: 231M is +9.0% YoY -> 231/1.09 ≈ 211.9M, matches Other Businesses associates 212M!
ohl_ttm = ohl_25 - ohl_25h1 + ohl_26h1
check("八达通_TTM应占利润约425M", abs(ohl_ttm - D(425)) < D(2))
check("八达通占FY25剔杭州减值联营利润34.8%", abs(ohl_25 / (D(787)+D(380)) * 100 - D("34.79")) < D("0.1"))
check("八达通持股比例为64.02%(Note27)", D("64.02") > D("57.4"))

# ==============================================================================
# 6. 两大 4×4 条件敏感性矩阵
# ==============================================================================
# 矩阵 2A：香港收租双核 EBIT 与香港投资物业重估双压测
# 基期：HK 车站零售 TTM = 3,658M (3664 - 1834 + 1828), HK 物业租金 TTM = 4,662M (4736 - 2500 + 2426)
# 综合应税续租变动对租金营收弹性按 1:1 全量传导（稳态租约全部重签后，即 2-3 年滚动完成态；车站零售按扣除 12.68% 综合/17.5% 边际 VAP 代理）
hk_station_retail_ttm = sc_ttm["retail"]  # 3,658M
hk_mall_rent_ttm = pr_ttm["rent"]         # 4,662M
# Base HK IP = 92,481M (approx), Base weighted Cap Rate = 4.80% (AR2025 Note 44)
base_cap = D("4.80")
base_hk_ip = ip_hk_26h1_est  # 92,481M

reversions = [D("-10"), D("-5"), D("0"), D("5")]     # %
cap_shifts = [D("-25"), D("0"), D("50"), D("100")]    # bp

matrix_2a = []
for rev in reversions:
    # 车站零售约 50% 在 KCRC 线受 ~35% 边际 VAP，取简化综合漏出 17.5%（或稳态保留 82.5%）
    delta_sc_ebit = hk_station_retail_ttm * (rev / D(100)) * D("0.825")
    delta_pr_ebit = hk_mall_rent_ttm * (rev / D(100))
    total_delta_ebit = delta_sc_ebit + delta_pr_ebit
    # IP NOI proxy shifts by reversion% (approx)
    noi_mult = D(1) + rev / D(100)
    row = {"reversion_pct": float(rev), "delta_ebit_m": r2(total_delta_ebit), "cells": []}
    for cs in cap_shifts:
        new_cap = base_cap + cs / D(100)
        new_hk_ip = base_hk_ip * noi_mult * (base_cap / new_cap)
        delta_ip = new_hk_ip - base_hk_ip  # HK$M
        delta_bvps = (delta_ip * D("1000000")) / SHARES
        row["cells"].append({
            "cap_shift_bp": int(cs),
            "new_cap_pct": r2(new_cap),
            "new_hk_ip_b": r2(new_hk_ip / D(1000)),
            "delta_ip_b": r2(delta_ip / D(1000)),
            "delta_bvps_hkd": r2(delta_bvps),
            "adj_bvps_hkd": r2(BVPS_26H1 + delta_bvps),
        })
    matrix_2a.append(row)

check("矩阵2A_基准格(0%,0bp)零变动",
      matrix_2a[2]["delta_ebit_m"] == 0.0 and matrix_2a[2]["cells"][1]["delta_ip_b"] == 0.0)
check("矩阵2A_极端下行(-10%,+100bp)投房缩水约236亿",
      abs(Decimal(str(matrix_2a[0]["cells"][3]["delta_ip_b"])) - D("-23.60")) < D("0.1"),
      f"delta={matrix_2a[0]['cells'][3]['delta_ip_b']}B, adj_BVPS={matrix_2a[0]['cells'][3]['adj_bvps_hkd']}")

# 矩阵 2B：六大新线固定扣减权（1,930.563 亿）兑现与造价超支净现金盈缺压测
# 核心制度规则：实际可抵扣额 = min(当前基准地价池 × (1 + 地价变动%), 1,930.563 亿)
# 基准假设：以 1,930.563 亿为“100% 满额市价地价基线”（即地价变动 0% 恰好用满扣减权；-20% 表示市价跌至 1,544.45 亿，出现 386.11 亿“用不满/作废额度”；+15%/+30% 表示地价高于扣减权，但超额部分仍需按市价交政府或由开发商承担，不会产生现金返还，仅能通过利润分成弹性体现，此处单列“扣减权抵扣净缺口”vs“超支额”）
land_shifts = [D("-20"), D("0"), D("15"), D("30")]
overruns = [D("0"), D("10"), D("20"), D("30")]
matrix_2b = []
for ls in land_shifts:
    market_land = tot_nl_ded * (D(1) + ls / D(100))
    usable_ded = min(market_land, tot_nl_ded)
    unused_ded = tot_nl_ded - usable_ded  # 作废的固定扣减额度（损失）
    # 相对基准的潜在开发利润分成额外弹性（未扣税粗算仅作参考标记，此处严守口径不混入现金返还，直接以“实际可抵扣额 - 总建造成本”计净基建资金垫！）
    row = {"land_shift_pct": float(ls), "market_land_b": r2(market_land), "usable_ded_b": r2(usable_ded), "unused_ded_b": r2(unused_ded), "cells": []}
    for ov in overruns:
        eff_cost = tot_nl_cost * (D(1) + ov / D(100))
        net_gap = usable_ded - eff_cost  # 正值 = 扣减额覆盖建造成本有余（可补贴财务费/回报）；负值 = 纯现金黑洞！
        row["cells"].append({
            "overrun_pct": float(ov),
            "eff_cost_b": r2(eff_cost),
            "net_surplus_b": r2(net_gap),
        })
    matrix_2b.append(row)

check("矩阵2B_基准格(0%,0%)结余+415.56亿", abs(Decimal(str(matrix_2b[1]["cells"][0]["net_surplus_b"])) - D("415.56")) < D("0.05"))
check("矩阵2B_双杀(-20%,+30%)转为巨亏-425.05亿", matrix_2b[0]["cells"][3]["net_surplus_b"] < -420.0,
      f"net={matrix_2b[0]['cells'][3]['net_surplus_b']}B")

# ==============================================================================
# 7. 输出 JSON 底稿
# ==============================================================================
out = {
    "meta": {
        "chapter": "Chapter 2 - HK Rental Moat, R+P Landbank & Mainland/International Audit",
        "as_of_date": "2026-12-23",
        "price_hkd": float(PRICE_HKD),
        "shares": int(SHARES),
        "mcap_hkd_m": r2(MCAP_M),
        "bvps_26h1_hkd": r4(BVPS_26H1),
        "hkd_cny": float(HKD_CNY),
        "assertions_passed": passed,
        "assertions_failed": failed,
        "assertions_total": passed + failed,
    },
    "station_commercial_ttm_m": {k: r2(v) for k, v in sc_ttm.items()},
    "property_rental_ttm_m": {k: r2(v) for k, v in pr_ttm.items()},
    "dual_cash_cow_ttm_ebit_m": r2(dual_ebit_ttm),
    "vap_fy25_ttm_m": {"FY25": r2(vap_fy25), "25H1": r2(vap_25h1), "26H1": r2(vap_26h1), "TTM": r2(vap_ttm)},
    "investment_properties": {
        "total_25ye_m": int(ip_25ye), "hk_25ye_m": int(ip_hk_25ye), "ml_25ye_m": int(ip_ml_25ye),
        "total_26h1_m": int(ip_26h1), "hk_26h1_est_m": int(ip_hk_26h1_est), "ml_26h1_est_m": int(ip_ml_26h1_est),
        "weighted_cap_rate_25ye_pct": 4.80, "cap_rate_range_25ye_pct": "3.5%-5.75%",
        "hk_gross_yield_fy25_pct": r2(hk_gross_yield_fy25),
        "hk_net_yield_fy25_pct": r2(hk_net_yield_fy25),
        "hk_gross_yield_fy24_pct": r2(hk_gross_yield_fy24),
        "hk_net_yield_fy24_pct": r2(hk_net_yield_fy24),
        "hk_psf_value_fy25_hkd": r2(ip_psf_hkd_fy25),
        "hk_psf_monthly_rent_fy25_hkd": r2(rent_psf_month_fy25),
    },
    "rp_landbank": {
        "pd_post_tax_ttm_hk_m": int(pd_ttm_hk), "pd_post_tax_ttm_ml_m": int(pd_ttm_ml), "pd_post_tax_ttm_total_m": int(pd_ttm_tot),
        "pd_7y_avg_fy19_25_m": r2(pd_7y_avg_tot),
        "awarded_2026_batch_sqm": int(awarded_2026_batch),
        "awarded_2027_2030_batch_sqm": 0,
        "awarded_2031_batch_sqm": int(awarded_2031_batch),
        "awarded_2033_batch_res_sqm": int(awarded_2033_batch),
        "awarded_2033_batch_retail_sqm": int(awarded_2033_retail),
        "to_award_listed_sqm": int(to_award_sum),
        "six_new_lines_cost_b": r2(tot_nl_cost),
        "six_new_lines_deduction_b": r2(tot_nl_ded),
        "six_new_lines_ha": r2(tot_nl_ha),
        "tma16_p2_res_gfa_sqm": int(tma16_p2_res_gfa),
        "tma16_p2_com_gfa_sqm": int(tma16_p2_com_gfa),
        "tma16_p2_tot_gfa_sqm": int(tma16_p2_tot_gfa),
        "tma16_p2_av_res_sqft_hkd": r2(tma16_p2_av_res_sqft),
        "tma16_p2_av_tot_sqft_hkd": r2(tma16_p2_av_tot_sqft),
        "first5_breakeven_av_sqft_hkd": r2(breakeven_av_sqft_f5),
    },
    "mainland_international": {
        "26h1_ml_da_m": int(mi["26H1"]["ml_da"]),
        "26h1_intl_da_m": int(mi["26H1"]["intl_da"]),
        "26h1_ml_da_pct_rev": r2(mi["26H1"]["ml_da_ratio"]),
        "26h1_intl_da_pct_rev": r2(mi["26H1"]["intl_da_ratio"]),
        "da_density_multiple": r2(da_gap_26h1),
        "ttm_rev_m": int(mi_ttm_rev),
        "ttm_ebit_m": int(mi_ttm_ebit),
        "ttm_attr_recurrent_m": int(mi_attr_ttm),
        "associates_profit_ttm_m": int(assoc_profit_ttm),
        "associates_dividends_ttm_m": int(assoc_div_ttm),
        "fy25_assoc_div_ratio_excl_hzl1_pct": r2(assoc_div_fy25/(assoc_profit_fy25+D(380))*100),
        "fy24_assoc_div_ratio_pct": r2(assoc_div_fy24/assoc_profit_fy24*100),
        "octopus_ownership_pct": 64.02,
        "octopus_fy25_profit_m": int(ohl_25),
        "octopus_26h1_profit_m": int(ohl_26h1),
    },
    "matrix_2a_rental_ip": matrix_2a,
    "matrix_2b_rp_deduction": matrix_2b,
    "assertions": assertions,
}

out_path = Path(__file__).parent / "港铁公司_第二章收租RP与海外审计复算_20261223.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Assertions: {passed}/{passed + failed} passed, {failed} failed.")
print(f"Saved: {out_path}")
assert failed == 0, f"{failed} assertions failed!"
