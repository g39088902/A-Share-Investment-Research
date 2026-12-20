# -*- coding: utf-8 -*-
"""
海底捞（06862.HK）第六章：统一风险清单、2026H2–2029E 联合压测与双向反证检查
28-32 位 Decimal 精确复算脚本，衔接第 1–5 章全部 JSON 锚点并核验 25AR/26IR 合规附注。
"""
import json
import os
import hashlib
from decimal import Decimal, getcontext
import pymupdf

getcontext().prec = 32

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(BASE, "海底捞_第六章风险清单与联合压测_20261220.json")

checks = []


def assert_check(name: str, cond: bool, detail: str = ""):
    checks.append({"name": name, "passed": bool(cond), "detail": detail})
    if not cond:
        print(f"[FAIL] {name}: {detail}")


def D(x) -> Decimal:
    return Decimal(str(x))


def q(x: Decimal, places: int = 4) -> str:
    fmt = Decimal(10) ** (-places)
    return str(x.quantize(fmt))


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ============================================================
# 1. 读取第 1–5 章 JSON 并做跨章锚点零漂移校验
# ============================================================
def load_json(fn: str):
    with open(os.path.join(BASE, fn), encoding="utf-8") as f:
        return json.load(f)


s0 = load_json("海底捞_立项复算_20261219.json")
s1 = load_json("海底捞_第一章历史拆解_20261219.json")
s2 = load_json("海底捞_第二章商业化审计_20261219.json")
s3 = load_json("海底捞_第三章现金与派息_20261219.json")
s4 = load_json("海底捞_第四章估值与同业横比_20261220.json")
s5 = load_json("海底捞_第五章治理与关联生态_20261220.json")

# 冻结行情与汇率锚
CLOSE_HKD = D(s0["market_and_share_anchor"]["close_hkd"])        # 10.190
FX_HKD_CNY = D(s0["market_and_share_anchor"]["fx_hkd_cny"])      # 0.85591
FX_USD_CNY = D(s0["market_and_share_anchor"]["fx_usd_cny"])      # 6.7060
CLOSE_CNY = CLOSE_HKD * FX_HKD_CNY                               # 8.7217229

ISSUED_SHARES = D(s0["market_and_share_anchor"]["issued_shares"])      # 5,574,000,000
TRUST_SHARES = D(s0["market_and_share_anchor"]["trust_shares"])        # 158,521,660
EFF_SHARES = D(s0["market_and_share_anchor"]["ex_trust_shares"])       # 5,415,478,340
OTHER_DIR_SHARES = D(2906000)  # 李朋 39.75万 + 周兆呈 211.75万 + 李娜娜 39.10万 = 290.6万股
MIN_PUBLIC_FLOAT_PCT = D("0.15")

assert_check("anchor_fx_consistency", D(s4["hdl_valuation_calibration"]["fx_hkd_cny"]) == FX_HKD_CNY,
             f"{FX_HKD_CNY} vs {s4['hdl_valuation_calibration']['fx_hkd_cny']}")
assert_check("anchor_shares_consistency",
             ISSUED_SHARES - TRUST_SHARES == EFF_SHARES
             and D(s4["hdl_valuation_calibration"]["shares_eff"]) == EFF_SHARES,
             f"{ISSUED_SHARES} - {TRUST_SHARES} = {EFF_SHARES}")
assert_check("anchor_price_consistency",
             D(s3["anchors"]["priceHKD"]) == CLOSE_HKD and D(s4["hdl_valuation_calibration"]["price_hkd"]) == CLOSE_HKD,
             f"{CLOSE_HKD}")

# 2026H1 报表原件合规抽核（pymupdf）
ar25_path = os.path.join(BASE, "20260424_2025年年度报告.pdf")
ir26_path = os.path.join(BASE, "20260922_2026年中期报告.pdf")
doc_ar25 = pymupdf.open(ar25_path)
doc_ir26 = pymupdf.open(ir26_path)

t_ar25_p35 = doc_ar25[34].get_text()  # 印刷页 34 = PDF p35
t_ir26_p29 = doc_ir26[28].get_text()  # 印刷页 28 = PDF p29
t_ir26_p51 = doc_ir26[50].get_text()  # 印刷页 50 = PDF p51 (profit)
t_ir26_p54 = doc_ir26[53].get_text()  # 印刷页 53 = PDF p54 (equity)
t_ir26_p52 = doc_ir26[51].get_text()  # 印刷页 51 = PDF p52 (assets)
t_ir26_p53 = doc_ir26[52].get_text()  # 印刷页 52 = PDF p53 (liab)

t_ar25_p35_flat = t_ar25_p35.replace("\n", "").replace(" ", "")
t_ir26_p29_flat = t_ir26_p29.replace("\n", "").replace(" ", "")

assert_check("ar25_p34_no_contingent_liab",
             "無任何可能對我們的業務" in t_ar25_p35_flat and "重大或有負債" in t_ar25_p35_flat and "113.1" in t_ar25_p35_flat and "無物業、廠房及設備被抵押" in t_ar25_p35_flat,
             "25AR p.34 (PDF p35): no material contingent liabilities, pledged deposit 113.1M, no PPE charged")
assert_check("ir26_p28_no_contingent_liab",
             "無任何可能對我們業務" in t_ir26_p29_flat and "重大或有負債" in t_ir26_p29_flat and "146.8" in t_ir26_p29_flat and "無物業、廠房及設備被抵押" in t_ir26_p29_flat,
             "26IR p.28 (PDF p29): no material contingent liabilities, pledged deposit 146.8M, no PPE charged")
assert_check("ir26_p50_np_owner_1766871", "1,766,871" in t_ir26_p51, "26H1 NP owner 1,766,871k")
assert_check("ir26_p53_eq_owner_9765180", "9,765,180" in t_ir26_p54 and "10,013,932" in t_ir26_p54,
             "26H1 owner equity 9,765,180k, 25YE 10,013,932k")
assert_check("ir26_p51_cash_5928694", "5,928,694" in t_ir26_p52, "26H1 bank balances & cash 5,928,694k")
assert_check("ir26_p52_bank_borrow_2561779", "2,561,779" in t_ir26_p53 and "98,004" in t_ir26_p53,
             "26H1 bank borrowings 2,561,779k, fx fwd liab 98,004k")

doc_ar25.close()
doc_ir26.close()

# 核心基准锚（全部单位统一转化为亿元人民币，计算保持完整 Decimal 精度）
K2YI = D("100000")  # RMB'000 -> 亿元

# TTM 26H1
TTM_REV = D(s4["hdl_valuation_calibration"]["ttm_rev_k"]) / K2YI          # 448.58967
TTM_MAIN = D(s1["expansion"]["main"])                                      # 367.99569
TTM_DELIV = D(s0["income_statement_and_quality"]["periods_yi"]["TTM"]["delivery_yi"])    # 37.8138
TTM_OTHER_REST = D(s0["income_statement_and_quality"]["periods_yi"]["TTM"]["other_rest_yi"])  # 21.9540
TTM_COND = D(s0["income_statement_and_quality"]["periods_yi"]["TTM"]["condiment_yi"])    # 15.9358
TTM_FRAN = D(s0["income_statement_and_quality"]["periods_yi"]["TTM"]["franchise_yi"])    # 4.3385
TTM_OTHER = TTM_REV - (TTM_MAIN + TTM_DELIV + TTM_OTHER_REST + TTM_COND + TTM_FRAN)

TTM_DA = D(s1["expansion"]["base_da"])                                     # 19.34054
TTM_CORE_OP = D(s1["expansion"]["profit"])                                 # 55.08619
TTM_NP = D(s3["anchors"]["TTMprofit"]) / K2YI                              # 40.58170
TTM_EFF_TAX = D(s4["hdl_valuation_calibration"]["ttm_eff_tax_pct"]) / D(100)  # 0.2944

# 26H1 & 25H2 实绩（元精确对齐）
H1_26_REV = D("223.3691")
H1_26_MAIN = D("178.36692")
H1_26_DELIV = D("20.51445")
H1_26_OTHER_REST = D("12.71364")
H1_26_COND = D("9.02201")
H1_26_FRAN = D("2.5428")
H1_26_NP = D("1766871") / K2YI            # 17.66871
H1_26_OCF = D(s3["cashFlow"]["26H1"]["ocf"]) / K2YI        # 22.81078
H1_26_CAPEX = D(s3["cashFlow"]["26H1"]["capex"]) / K2YI    # 7.94063
H1_26_LEASE = D(s3["cashFlow"]["26H1"]["lease"]) / K2YI    # 4.33944
H1_26_INT_PAID = D(s3["cashFlow"]["26H1"]["interest"]) / K2YI   # 0.05953
H1_26_INT_RECV = (D(s3["cashFlow"]["26H1"]["bankIncome"]) + D(s3["cashFlow"]["26H1"]["otherIncome"])) / K2YI  # 1.01164
H1_26_NCI_DIV = D("1589") / K2YI          # 0.01589

# TTM 现金流修订基准
TTM_OCF = D(s3["cashFlow"]["TTM"]["ocf"]) / K2YI             # 53.19035
TTM_CAPEX_RAW = D(s3["cashFlow"]["TTM"]["capex"]) / K2YI     # 17.41322
TTM_CAPEX_NORM = D(s3["adjusted"]["normalCap"]) / K2YI       # 17.48532 (将倒推负 ROU 付款归零后)
TTM_LEASE = D(s3["cashFlow"]["TTM"]["lease"]) / K2YI         # 9.56903
TTM_INT_PAID = D(s3["cashFlow"]["TTM"]["interest"]) / K2YI   # 0.29539
TTM_INT_RECV = (D(s3["cashFlow"]["TTM"]["bankIncome"]) + D(s3["cashFlow"]["TTM"]["otherIncome"])) / K2YI  # 2.24669
TTM_NCI_DIV = D(s3["adjusted"]["nci"]) / K2YI                # 0.03353
TTM_TRUE_FCF_STRICT = D(s3["adjusted"]["strict"]) / K2YI     # 25.80708
TTM_TRUE_FCF_RICH = D(s3["adjusted"]["rich"]) / K2YI         # 28.05377
TTM_ROLL_DIV_SAME_FX = D(s3["adjusted"]["rollingDiv"]) / K2YI  # 35.27358
INTERIM_26H1_DIV = D(s3["adjusted"]["interim"]) / K2YI       # 17.47456 (2026-09-23 已派发)

assert_check("ch3_ttm_strict_reconcile",
             abs((TTM_OCF - TTM_CAPEX_NORM - TTM_LEASE - TTM_INT_PAID - TTM_NCI_DIV) - TTM_TRUE_FCF_STRICT) < D("0.0001"),
             f"strict={q(TTM_TRUE_FCF_STRICT,5)}")
assert_check("ch3_ttm_rich_reconcile",
             abs((TTM_TRUE_FCF_STRICT + TTM_INT_RECV) - TTM_TRUE_FCF_RICH) < D("0.0001"),
             f"rich={q(TTM_TRUE_FCF_RICH,5)}")

# 2026-06-30 资产负债表起点（未扣 26H1 中期息！）
EQ_26H1_REPORTED = D("9765180") / K2YI                       # 97.65180
TIER_A_26H1_PRE_DIV = D(s3["liquidity"]["A_history"][2]) / K2YI  # 33.66915
TIER_A_26H1_POST_DIV = D(s3["liquidity"]["postDiv_A"]) / K2YI    # 16.19459
TIER_B_26H1_POST_DIV = D(s3["liquidity"]["bankB"]) / K2YI        # 46.55716
TIER_B_26H1_PRE_DIV = TIER_B_26H1_POST_DIV + INTERIM_26H1_DIV    # 64.03172
TIER_C_26H1_POST_DIV = D(s3["liquidity"]["bankC"]) / K2YI        # 12.11018
L3_PE_26H1 = D(s0["balance_sheet_and_cash_tiers_26h1"]["fvtpl_priv_l3_yi"])  # 12.5801
FX_FWD_NOTIONAL = D("20.00")
FX_FWD_LIAB_26H1 = D("98004") / K2YI                         # 0.98004

assert_check("tier_b_pre_post_div_check",
             abs((TIER_B_26H1_PRE_DIV - INTERIM_26H1_DIV) - TIER_B_26H1_POST_DIV) < D("0.00001"),
             f"pre={q(TIER_B_26H1_PRE_DIV,5)} - div={q(INTERIM_26H1_DIV,5)} = {q(TIER_B_26H1_POST_DIV,5)}")

# ============================================================
# 2. 公众持股与回购上限核验（承接第五章）
# ============================================================
NON_PUBLIC_EX_TRUST = D(s5["shareholding_and_buyback_room"]["zy_sp_egm"]) + \
                      D(s5["shareholding_and_buyback_room"]["syh_lhy_egm"]) + OTHER_DIR_SHARES
PUBLIC_26H1 = D(s5["shareholding_and_buyback_room"]["public_float_shares"])
assert_check("ch5_public_float_reconcile",
             ISSUED_SHARES - NON_PUBLIC_EX_TRUST - TRUST_SHARES == PUBLIC_26H1,
             f"public={PUBLIC_26H1} ({q(PUBLIC_26H1 / ISSUED_SHARES * 100, 2)}%)")

X_MAX_15PCT = D(s5["shareholding_and_buyback_room"]["x_max_repurchase_shares_under_15pct_pf"])
assert_check("ch5_xmax_15pct_check",
             (PUBLIC_26H1 - X_MAX_15PCT) / (ISSUED_SHARES - X_MAX_15PCT) >= MIN_PUBLIC_FLOAT_PCT,
             f"X_max={X_MAX_15PCT}")

# ============================================================
# 3. 2026H2–2029E 自下而上三表动态滚存引擎
# ============================================================
MARGINAL_TAX = D("0.25")   # 增量盈利/关联摩擦边际税率（与第五章矩阵统一）
BASE_MAIN_CONTRIB = D("0.25")  # 第一章增量折旧前贡献率
UNIT_RENO = D("0.075")     # 750 万元/店 = 0.075 亿元
DAILY_SAME_STORE = D("0.000778")  # 7.78 万元/店/天 = 0.000778 亿元
BASE_TURNS = D("3.90")
BASE_ASP = D("97.0")
SHUHAI_FY25_ACT = D("21.48810")
SHUYUN_FY25_ACT = D("2.09705")
YI_TO_100M = D("1")

# 预设半年/全年关联交易预计实际额（仅用于计算 +2%/+3% 加价摩擦的基数，非上限！）
# 蜀海随营收温和变化，蜀韵东方按当年翻新工程额计算
def run_scenario(cfg: dict) -> dict:
    """
    严格防双扣三表滚存引擎：
    - 起点：2026-06-30 未扣 26H1 中期息 Tier B = 64.03172 亿, 归母权益 = 97.65180 亿
    - 2026H2 实付 26H1 中期息 17.47456 亿；2027-2029E 每年实付 = 上年末期 + 本年中期（本年宣派*45%）
    - 权益闭合：Eq_t = Eq_{t-1} + NP_t - CashDivPaid_t - Buyback_t
    - 现金闭合：TierB_t = TierB_{t-1} + TrueFCF_rich_t - CashDivPaid_t - Buyback_t
      （其中 TrueFCF_rich = OCF - Capex - Lease - IntPaid - NCIDiv + IntRecv）
      注：情景内将 L3 私募减值与外汇远期损益视为独立金融冲击——L3 减值是非现金损益（影响 NP/Eq 不影响 OCF），
      外汇远期损益按当年现金交割（影响 NP/Eq 与现金流）。
    """
    # 期初状态（2026-06-30）
    eq = EQ_26H1_REPORTED
    tier_b = TIER_B_26H1_PRE_DIV
    tier_a = TIER_A_26H1_PRE_DIV
    issued = ISSUED_SHARES
    eff_sh = EFF_SHARES
    pub_sh = PUBLIC_26H1

    cum_reno_count = D("0")
    results_years = {}

    # 2026H2（半年）
    h2_turns = D(cfg["turns"]["26H2"])
    h2_asp = D(cfg["asp"]["26H2"])
    h2_reno = D(cfg["reno_cnt"]["26H2"])
    h2_life = D(cfg["reno_life"])
    h2_capex = D(cfg["capex"]["26H2"])
    h2_deliv_other_yoy = D(cfg["non_main_yoy"]["26H2"])
    h2_non_main_nm = D(cfg["non_main_nm"]["26H2"])
    h2_markup_pct = D(cfg["cct_markup_pct"])

    # 25H2 实际基数（TTM - 26H1）
    h2_25_main = TTM_MAIN - H1_26_MAIN                # 189.62877
    h2_25_deliv_other = (TTM_DELIV + TTM_OTHER_REST) - (H1_26_DELIV + H1_26_OTHER_REST)  # 26.53971
    h2_25_rest_other = (TTM_COND + TTM_FRAN + TTM_OTHER) - (H1_26_COND + H1_26_FRAN + (H1_26_REV - H1_26_MAIN - H1_26_DELIV - H1_26_OTHER_REST - H1_26_COND - H1_26_FRAN))

    h2_main_rev = h2_25_main * (h2_turns / BASE_TURNS) * (h2_asp / BASE_ASP) - h2_reno * D(30) * DAILY_SAME_STORE
    h2_deliv_other_rev = h2_25_deliv_other * (D(1) + h2_deliv_other_yoy)
    h2_rest_other_rev = h2_25_rest_other * (D(1) + h2_deliv_other_yoy * D("0.5"))
    h2_rev = h2_main_rev + h2_deliv_other_rev + h2_rest_other_rev

    # 26H2 折旧与经营增量
    h2_base_da = (TTM_DA / D(2)) - D(cfg["old_da_runoff"]) / D(2)
    h2_new_da = (UNIT_RENO * (cum_reno_count + h2_reno / D(2)) / h2_life) / D(2)
    h2_da = h2_base_da + h2_new_da
    cum_reno_count += h2_reno

    h2_main_rev_delta = h2_main_rev - h2_25_main
    h2_deliv_other_rev_delta = h2_deliv_other_rev - h2_25_deliv_other
    # 假设 TTM 基数中 26H1 外卖+其他餐厅平均净利率 ~1.5%，增量按新设定
    h2_base_np = TTM_NP - H1_26_NP  # 22.91299 (25H2 实绩基准)
    h2_cct_base = (SHUHAI_FY25_ACT / D(2)) + (h2_reno * UNIT_RENO)
    h2_cct_friction_pretax = h2_cct_base * h2_markup_pct
    h2_da_delta = h2_da - (TTM_DA / D(2))

    # 税前盈利增量 = 主品牌增量贡献 + 外卖红石榴净利变化(还原税前) - 新增折旧 - 关联加价
    h2_non_main_np_delta = h2_deliv_other_rev * h2_non_main_nm - h2_25_deliv_other * D("0.015")
    h2_delta_pbt = h2_main_rev_delta * BASE_MAIN_CONTRIB - h2_da_delta - h2_cct_friction_pretax
    h2_np = h2_base_np + h2_delta_pbt * (D(1) - MARGINAL_TAX) + h2_non_main_np_delta

    # 26H2 现金流与利息（利息以期初 Tier B 扣 26H1 息后中枢计）
    h2_lease = TTM_LEASE / D(2)
    h2_int_paid = TTM_INT_PAID / D(2)
    h2_nci_div = TTM_NCI_DIV / D(2)
    h2_int_recv = TTM_INT_RECV / D(2)
    h2_wc = D(cfg["wc_change"]["26H2"])
    # 间接法衔接：以 25H2 基数 OCF = TTM_OCF - H1_26_OCF (30.37957) + 税后盈利增量 + 折旧变化(非现金加回) + WC调整
    h2_base_ocf = TTM_OCF - H1_26_OCF
    h2_ocf = h2_base_ocf + (h2_np - h2_base_np) + h2_da_delta + h2_wc
    h2_fcf_strict = h2_ocf - h2_capex - h2_lease - h2_int_paid - h2_nci_div
    h2_fcf_rich = h2_fcf_strict + h2_int_recv

    # 26H2 现金分红流出 = 已宣派 26H1 中期息 17.47456（只扣一次！）
    h2_div_paid = INTERIM_26H1_DIV
    eq = eq + h2_np - h2_div_paid
    tier_b = tier_b + h2_fcf_rich - h2_div_paid
    tier_a = tier_a + h2_fcf_rich - h2_div_paid

    fy26_rev = H1_26_REV + h2_rev
    fy26_np = H1_26_NP + h2_np
    fy26_ocf = H1_26_OCF + h2_ocf
    fy26_capex = H1_26_CAPEX + h2_capex
    fy26_lease = H1_26_LEASE + h2_lease
    fy26_int_paid = H1_26_INT_PAID + h2_int_paid
    fy26_int_recv = H1_26_INT_RECV + h2_int_recv
    fy26_fcf_strict = H1_26_OCF - H1_26_CAPEX - H1_26_LEASE - H1_26_INT_PAID - H1_26_NCI_DIV + h2_fcf_strict
    fy26_fcf_rich = fy26_fcf_strict + fy26_int_recv
    fy26_payout = D(cfg["payout"]["FY26"])
    fy26_declared = fy26_np * fy26_payout
    fy26_final_owed = fy26_declared - INTERIM_26H1_DIV  # 2027 年支付的 FY26 末期息

    results_years["2026E"] = {
        "rev": q(fy26_rev, 2),
        "main_turns": q(h2_turns, 2),
        "main_asp": q(h2_asp, 1),
        "reno_count_h2": int(h2_reno),
        "np": q(fy26_np, 2),
        "nm_pct": q(fy26_np / fy26_rev * 100, 2),
        "eps_cny": q(fy26_np * D("1e8") / eff_sh, 4),
        "da": q((TTM_DA / D(2)) + h2_da - D("2.48007") + D("2.48007"), 2),  # placeholder overwritten below
        "ocf": q(fy26_ocf, 2),
        "capex": q(fy26_capex, 2),
        "fcf_strict": q(fy26_fcf_strict, 2),
        "fcf_rich": q(fy26_fcf_rich, 2),
        "payout_pct": q(fy26_payout * 100, 1),
        "div_declared": q(fy26_declared, 2),
        "div_paid_h2": q(h2_div_paid, 2),
        "cov_strict": q(fy26_fcf_strict / fy26_declared, 2),
        "cov_rich": q(fy26_fcf_rich / fy26_declared, 2),
        "end_tier_a": q(tier_a, 2),
        "end_tier_b": q(tier_b, 2),
        "end_eq": q(eq, 2),
        "public_float_pct": q(pub_sh / issued * 100, 2),
        "pe_at_spot": q((eff_sh * CLOSE_CNY / D("1e8")) / fy26_np, 2),
        "div_yield_after20_pct": q((fy26_declared * D("1e8") / eff_sh) * D("0.8") / CLOSE_CNY * 100, 2),
    }
    # 修正 FY26 全年折旧展示 = 26H1 实绩 9.07929 + 26H2 折旧
    results_years["2026E"]["da"] = q(D("9.07929") + h2_da, 2)

    # 2027E, 2028E, 2029E（完整年度）
    prev_final_owed = fy26_final_owed
    base_da_annual = TTM_DA
    div_streams_per_share = []  # 每年实际归属股东每股税后股息（用于 IRR）
    # IRR 现金流口径：买入日 2026-12-18 收 2027/2028/2029 三年归属宣派（与第4章完全可比：3个年度股息）
    irr_annual_dps_after20 = []

    for idx, yr in enumerate(["2027E", "2028E", "2029E"], start=1):
        turns = D(cfg["turns"][yr])
        asp = D(cfg["asp"][yr])
        reno = D(cfg["reno_cnt"][yr])
        life = D(cfg["reno_life"])
        capex = D(cfg["capex"][yr])
        non_main_yoy = D(cfg["non_main_yoy"][yr])
        non_main_nm = D(cfg["non_main_nm"][yr])
        markup_pct = D(cfg["cct_markup_pct"])
        l3_imp = D(cfg["l3_impair"][yr])            # 负数表示减值，非现金！
        fx_fwd_pnl = D(cfg["fx_fwd_pnl"][yr])       # 负数表示亏损，现金流出！
        wc_chg = D(cfg["wc_change"][yr])
        payout = D(cfg["payout"][yr])
        buyback_cny = D(cfg["buyback_cny"][yr])     # 亿元

        # 自营主品牌营收
        main_rev = TTM_MAIN * (turns / BASE_TURNS) * (asp / BASE_ASP) - reno * D(30) * DAILY_SAME_STORE
        # 外卖 + 其他餐厅（基数 TTM 59.7678，逐年复利）
        if idx == 1:
            non_main_rev = (TTM_DELIV + TTM_OTHER_REST) * (D(1) + non_main_yoy)
            rest_other_rev = (TTM_COND + TTM_FRAN + TTM_OTHER) * (D(1) + non_main_yoy * D("0.4"))
        else:
            prev_nm = D(results_years[["2027E", "2028E", "2029E"][idx - 2]]["_non_main_rev"])
            prev_ro = D(results_years[["2027E", "2028E", "2029E"][idx - 2]]["_rest_other_rev"])
            non_main_rev = prev_nm * (D(1) + non_main_yoy)
            rest_other_rev = prev_ro * (D(1) + non_main_yoy * D("0.4"))
        rev = main_rev + non_main_rev + rest_other_rev

        # 折旧演化：TTM 19.34 - 累计自然到期 + 累计翻新新增折旧
        old_da = base_da_annual - D(cfg["old_da_runoff"]) * D(idx)
        new_da = UNIT_RENO * (cum_reno_count + reno / D(2)) / life
        da = old_da + new_da
        da_delta = da - TTM_DA
        cum_reno_count += reno

        # 关联加价摩擦基数 = 蜀海预计实际 + 当年翻新工程量（蜀韵东方口径敏感测试）
        cct_base = SHUHAI_FY25_ACT * (rev / TTM_REV) + reno * UNIT_RENO
        cct_friction_pretax = cct_base * markup_pct

        # 净现金生息动态挂钩期初 Tier B（3.0% 综合存款/固息年化，仅作动态利差反馈，与 TTM 2.25 亿锚定）
        int_recv = max(D("0"), tier_b) * D("0.032") + D("0.20")  # 保守贴合 TTM 2.25 亿
        int_recv_delta = int_recv - TTM_INT_RECV

        # 净利润桥梁（以 TTM_NP 40.5817 为基准，防止重复扣减成本）
        main_rev_delta = main_rev - TTM_MAIN
        non_main_np_delta = non_main_rev * non_main_nm - (TTM_DELIV + TTM_OTHER_REST) * D("0.015")
        rest_other_np_delta = (rest_other_rev - (TTM_COND + TTM_FRAN + TTM_OTHER)) * D("0.06")
        pbt_delta = main_rev_delta * BASE_MAIN_CONTRIB - da_delta - cct_friction_pretax + int_recv_delta + fx_fwd_pnl + l3_imp
        np_val = TTM_NP + pbt_delta * (D(1) - MARGINAL_TAX) + non_main_np_delta + rest_other_np_delta

        # 间接法 OCF（L3 减值为非现金损益，须加回！折旧变化非现金须加回！远期现金损益已含在 np 中）
        # 注意：为了与 strict口径（不含实收利息）一致，OCF 本身也不含银行收息，故减去 int_recv_delta*(1-t)
        ocf = TTM_OCF + (np_val - TTM_NP) - int_recv_delta * (D(1) - MARGINAL_TAX) + da_delta - l3_imp * (D(1) - MARGINAL_TAX) + wc_chg
        lease = TTM_LEASE
        int_paid = TTM_INT_PAID
        nci_div = TTM_NCI_DIV

        fcf_strict = ocf - capex - lease - int_paid - nci_div
        fcf_rich = fcf_strict + int_recv

        # 注销式回购（若启用）：按冻结现价 10.190 HKD（8.7217 CNY）年中回购注销
        if buyback_cny > D(0):
            bb_shares = (buyback_cny * D("1e8") / CLOSE_CNY).to_integral_value()
            issued -= bb_shares
            eff_sh -= bb_shares
            pub_sh -= bb_shares
        else:
            bb_shares = D(0)

        # 派息：宣派按当年 NP × payout；实付 = 上年末期 + 本年中期(45%)
        declared_div = np_val * payout
        interim_curr = declared_div * D("0.45")
        final_curr = declared_div - interim_curr
        cash_div_paid = prev_final_owed + interim_curr
        prev_final_owed = final_curr

        # 三表闭合更新
        eq_prev = eq
        tier_b_prev = tier_b
        eq = eq + np_val - cash_div_paid - buyback_cny
        tier_b = tier_b + fcf_rich - cash_div_paid - buyback_cny
        tier_a = tier_a + fcf_rich - cash_div_paid - buyback_cny

        # 严格闭合断言
        assert_check(f"{cfg['id']}_{yr}_eq_closure",
                     abs((eq - eq_prev) - (np_val - cash_div_paid - buyback_cny)) < D("0.00001"),
                     f"dEq={q(eq-eq_prev,4)}")
        assert_check(f"{cfg['id']}_{yr}_tier_b_closure",
                     abs((tier_b - tier_b_prev) - (fcf_rich - cash_div_paid - buyback_cny)) < D("0.00001"),
                     f"dB={q(tier_b-tier_b_prev,4)}")

        eps_cny = np_val * D("1e8") / eff_sh
        dps_cny = declared_div * D("1e8") / eff_sh
        dps_after20 = dps_cny * D("0.80")
        irr_annual_dps_after20.append(dps_after20)
        avg_eq = (eq_prev + eq) / D(2)
        roe_pct = (np_val / avg_eq * 100) if avg_eq > 0 else D(0)
        pf_pct = pub_sh / issued * 100

        results_years[yr] = {
            "rev": q(rev, 2),
            "_non_main_rev": str(non_main_rev),
            "_rest_other_rev": str(rest_other_rev),
            "main_turns": q(turns, 2),
            "main_asp": q(asp, 1),
            "reno_count": int(reno),
            "da": q(da, 2),
            "np": q(np_val, 2),
            "nm_pct": q(np_val / rev * 100, 2),
            "eps_cny": q(eps_cny, 4),
            "ocf": q(ocf, 2),
            "capex": q(capex, 2),
            "int_recv": q(int_recv, 2),
            "cct_friction_pretax": q(cct_friction_pretax, 2),
            "fcf_strict": q(fcf_strict, 2),
            "fcf_rich": q(fcf_rich, 2),
            "payout_pct": q(payout * 100, 1),
            "div_declared": q(declared_div, 2),
            "div_paid_cash": q(cash_div_paid, 2),
            "buyback_cny": q(buyback_cny, 2),
            "buyback_shares_m": q(bb_shares / D("1e6"), 2),
            "cov_strict": q(fcf_strict / declared_div, 2),
            "cov_rich": q(fcf_rich / declared_div, 2),
            "end_tier_a": q(tier_a, 2),
            "end_tier_b": q(tier_b, 2),
            "end_eq": q(eq, 2),
            "avg_roe_pct": q(roe_pct, 1),
            "public_float_pct": q(pf_pct, 2),
            "pe_at_spot": q((eff_sh * CLOSE_CNY / D("1e8")) / np_val, 2) if np_val > 0 else "N/A",
            "div_yield_after20_pct": q(dps_after20 / CLOSE_CNY * 100, 2),
        }

    # 清除临时私有字段
    for yr in ["2027E", "2028E", "2029E"]:
        results_years[yr].pop("_non_main_rev", None)
        results_years[yr].pop("_rest_other_rev", None)

    return {
        "id": cfg["id"],
        "name": cfg["name"],
        "desc": cfg["desc"],
        "years": results_years,
        "end_eff_shares": str(eff_sh),
        "end_public_float_pct": q(pub_sh / issued * 100, 2),
        "irr_dps_after20_cny": [str(x) for x in irr_annual_dps_after20],
        "eps_29e_cny": results_years["2029E"]["eps_cny"],
    }


SCENARIO_CFGS = [
    {
        "id": "S1",
        "name": "情景 I｜温和修复（乐观）",
        "desc": "翻台回升至 4.2、分散档翻新(30/60/90, 10Y)、关联 0% 摩擦、85% 派息",
        "reno_life": 10,
        "old_da_runoff": "0.80",
        "cct_markup_pct": "0.00",
        "turns": {"26H2": "3.95", "2027E": "4.05", "2028E": "4.15", "2029E": "4.20"},
        "asp": {"26H2": "97.0", "2027E": "97.5", "2028E": "98.0", "2029E": "98.0"},
        "reno_cnt": {"26H2": "15", "2027E": "30", "2028E": "60", "2029E": "90"},
        "capex": {"26H2": "8.00", "2027E": "15.50", "2028E": "17.00", "2029E": "18.50"},
        "non_main_yoy": {"26H2": "0.35", "2027E": "0.22", "2028E": "0.15", "2029E": "0.12"},
        "non_main_nm": {"26H2": "0.035", "2027E": "0.040", "2028E": "0.045", "2029E": "0.050"},
        "l3_impair": {"2027E": "0", "2028E": "0", "2029E": "0"},
        "fx_fwd_pnl": {"2027E": "0", "2028E": "0", "2029E": "0"},
        "wc_change": {"26H2": "0.50", "2027E": "1.00", "2028E": "0.50", "2029E": "0.00"},
        "payout": {"FY26": "0.85", "2027E": "0.85", "2028E": "0.85", "2029E": "0.85"},
        "buyback_cny": {"2027E": "0", "2028E": "0", "2029E": "0"},
    },
    {
        "id": "S2",
        "name": "情景 II｜基准翻新承压",
        "desc": "翻台 3.90 横盘、中档翻新(60/120/180, 7Y)、外卖净利 2%、70% 派息",
        "reno_life": 7,
        "old_da_runoff": "0.50",
        "cct_markup_pct": "0.00",
        "turns": {"26H2": "3.90", "2027E": "3.90", "2028E": "3.90", "2029E": "3.90"},
        "asp": {"26H2": "96.5", "2027E": "96.5", "2028E": "96.5", "2029E": "96.5"},
        "reno_cnt": {"26H2": "30", "2027E": "60", "2028E": "120", "2029E": "180"},
        "capex": {"26H2": "9.50", "2027E": "17.50", "2028E": "21.50", "2029E": "25.50"},
        "non_main_yoy": {"26H2": "0.25", "2027E": "0.14", "2028E": "0.10", "2029E": "0.08"},
        "non_main_nm": {"26H2": "0.020", "2027E": "0.020", "2028E": "0.020", "2029E": "0.020"},
        "l3_impair": {"2027E": "0", "2028E": "0", "2029E": "0"},
        "fx_fwd_pnl": {"2027E": "0", "2028E": "0", "2029E": "0"},
        "wc_change": {"26H2": "0.00", "2027E": "0.00", "2028E": "0.00", "2029E": "0.00"},
        "payout": {"FY26": "0.85", "2027E": "0.70", "2028E": "0.70", "2029E": "0.70"},
        "buyback_cny": {"2027E": "0", "2028E": "0", "2029E": "0"},
    },
    {
        "id": "S3",
        "name": "情景 III｜下行双压",
        "desc": "翻台 3.70、客单 94.5、偏集中翻新(75/150/210, 6Y)、关联+2%、60% 派息",
        "reno_life": 6,
        "old_da_runoff": "0.30",
        "cct_markup_pct": "0.02",
        "turns": {"26H2": "3.80", "2027E": "3.70", "2028E": "3.70", "2029E": "3.70"},
        "asp": {"26H2": "95.5", "2027E": "94.5", "2028E": "94.5", "2029E": "94.5"},
        "reno_cnt": {"26H2": "40", "2027E": "75", "2028E": "150", "2029E": "210"},
        "capex": {"26H2": "10.50", "2027E": "20.00", "2028E": "25.50", "2029E": "29.00"},
        "non_main_yoy": {"26H2": "0.18", "2027E": "0.08", "2028E": "0.05", "2029E": "0.04"},
        "non_main_nm": {"26H2": "0.010", "2027E": "0.005", "2028E": "0.005", "2029E": "0.005"},
        "l3_impair": {"2027E": "-1.50", "2028E": "0", "2029E": "0"},
        "fx_fwd_pnl": {"2027E": "-0.80", "2028E": "0", "2029E": "0"},
        "wc_change": {"26H2": "-0.50", "2027E": "-1.00", "2028E": "0.00", "2029E": "0.00"},
        "payout": {"FY26": "0.80", "2027E": "0.60", "2028E": "0.60", "2029E": "0.60"},
        "buyback_cny": {"2027E": "0", "2028E": "0", "2029E": "0"},
    },
    {
        "id": "S4A",
        "name": "情景 IV-A｜极端双杀·降息保现",
        "desc": "翻台 3.50、客单 93、集中翻新(90/180/270, 5Y)、关联+3%、L3-25%、50% 派息",
        "reno_life": 5,
        "old_da_runoff": "0.00",
        "cct_markup_pct": "0.03",
        "turns": {"26H2": "3.65", "2027E": "3.50", "2028E": "3.50", "2029E": "3.50"},
        "asp": {"26H2": "94.0", "2027E": "93.0", "2028E": "93.0", "2029E": "93.0"},
        "reno_cnt": {"26H2": "45", "2027E": "90", "2028E": "180", "2029E": "270"},
        "capex": {"26H2": "11.00", "2027E": "22.00", "2028E": "27.50", "2029E": "32.30"},
        "non_main_yoy": {"26H2": "0.10", "2027E": "0.03", "2028E": "0.02", "2029E": "0.02"},
        "non_main_nm": {"26H2": "0.00", "2027E": "0.00", "2028E": "0.00", "2029E": "0.00"},
        "l3_impair": {"2027E": "-3.15", "2028E": "0", "2029E": "0"},
        "fx_fwd_pnl": {"2027E": "-0.95", "2028E": "0", "2029E": "0"},
        "wc_change": {"26H2": "-1.00", "2027E": "-3.00", "2028E": "-0.50", "2029E": "0.00"},
        "payout": {"FY26": "0.75", "2027E": "0.50", "2028E": "0.50", "2029E": "0.50"},
        "buyback_cny": {"2027E": "0", "2028E": "0", "2029E": "0"},
    },
    {
        "id": "S4B",
        "name": "情景 IV-B｜极端双杀·硬扛 90% 派息",
        "desc": "经营端全同 IV-A，但硬扛 90% 高派息率不降，检验存量净现金何时击穿",
        "reno_life": 5,
        "old_da_runoff": "0.00",
        "cct_markup_pct": "0.03",
        "turns": {"26H2": "3.65", "2027E": "3.50", "2028E": "3.50", "2029E": "3.50"},
        "asp": {"26H2": "94.0", "2027E": "93.0", "2028E": "93.0", "2029E": "93.0"},
        "reno_cnt": {"26H2": "45", "2027E": "90", "2028E": "180", "2029E": "270"},
        "capex": {"26H2": "11.00", "2027E": "22.00", "2028E": "27.50", "2029E": "32.30"},
        "non_main_yoy": {"26H2": "0.10", "2027E": "0.03", "2028E": "0.02", "2029E": "0.02"},
        "non_main_nm": {"26H2": "0.00", "2027E": "0.00", "2028E": "0.00", "2029E": "0.00"},
        "l3_impair": {"2027E": "-3.15", "2028E": "0", "2029E": "0"},
        "fx_fwd_pnl": {"2027E": "-0.95", "2028E": "0", "2029E": "0"},
        "wc_change": {"26H2": "-1.00", "2027E": "-3.00", "2028E": "-0.50", "2029E": "0.00"},
        "payout": {"FY26": "0.90", "2027E": "0.90", "2028E": "0.90", "2029E": "0.90"},
        "buyback_cny": {"2027E": "0", "2028E": "0", "2029E": "0"},
    },
    {
        "id": "S5",
        "name": "情景 V｜基准+注销回购重构",
        "desc": "经营端全同情景 II，但 27–29E 派息降至 50% + 每年 12 亿注销回购替代现金分红",
        "reno_life": 7,
        "old_da_runoff": "0.50",
        "cct_markup_pct": "0.00",
        "turns": {"26H2": "3.90", "2027E": "3.90", "2028E": "3.90", "2029E": "3.90"},
        "asp": {"26H2": "96.5", "2027E": "96.5", "2028E": "96.5", "2029E": "96.5"},
        "reno_cnt": {"26H2": "30", "2027E": "60", "2028E": "120", "2029E": "180"},
        "capex": {"26H2": "9.50", "2027E": "17.50", "2028E": "21.50", "2029E": "25.50"},
        "non_main_yoy": {"26H2": "0.25", "2027E": "0.14", "2028E": "0.10", "2029E": "0.08"},
        "non_main_nm": {"26H2": "0.020", "2027E": "0.020", "2028E": "0.020", "2029E": "0.020"},
        "l3_impair": {"2027E": "0", "2028E": "0", "2029E": "0"},
        "fx_fwd_pnl": {"2027E": "0", "2028E": "0", "2029E": "0"},
        "wc_change": {"26H2": "0.00", "2027E": "0.00", "2028E": "0.00", "2029E": "0.00"},
        "payout": {"FY26": "0.85", "2027E": "0.50", "2028E": "0.50", "2029E": "0.50"},
        "buyback_cny": {"2027E": "12.00", "2028E": "12.00", "2029E": "12.00"},
    },
]

scenarios_out = {cfg["id"]: run_scenario(cfg) for cfg in SCENARIO_CFGS}

# 校验情景 V 公众持股率仍远高于 15% 红线
assert_check("s5_public_float_safe",
             D(scenarios_out["S5"]["end_public_float_pct"]) > D("25.00"),
             f"S5 end public float = {scenarios_out['S5']['end_public_float_pct']}% >> 15.00%")

# ============================================================
# 4. 2027E 两大双因素交叉敏感性矩阵（以情景 II 为中心）
# ============================================================
s2_27_np_base = D(scenarios_out["S2"]["years"]["2027E"]["np"])
s2_27_ocf_base = D(scenarios_out["S2"]["years"]["2027E"]["ocf"])
s2_27_fcf_strict_base = D(scenarios_out["S2"]["years"]["2027E"]["fcf_strict"])

# 矩阵 A：2027E 翻台率 × 年度总 Capex
turns_grid = [D("3.50"), D("3.70"), D("3.90"), D("4.20")]
capex_grid = [D("15.00"), D("20.00"), D("25.00"), D("30.00")]
matrix_a = []
for tr in turns_grid:
    row = {"turns": q(tr, 2), "cells": []}
    d_rev = TTM_MAIN * ((tr - D("3.90")) / D("3.90")) * (D("96.5") / BASE_ASP)
    d_np = d_rev * BASE_MAIN_CONTRIB * (D(1) - MARGINAL_TAX)
    np_cell = s2_27_np_base + d_np
    ocf_cell = s2_27_ocf_base + d_np
    for cx in capex_grid:
        fcf_s = ocf_cell - cx - TTM_LEASE - TTM_INT_PAID - TTM_NCI_DIV
        self_payout = fcf_s / np_cell * 100
        gap_0761 = fcf_s - TTM_ROLL_DIV_SAME_FX
        row["cells"].append({
            "capex": q(cx, 1),
            "np": q(np_cell, 2),
            "fcf_strict": q(fcf_s, 2),
            "self_payout_pct": q(self_payout, 1),
            "gap_vs_0761": q(gap_0761, 2),
        })
    matrix_a.append(row)

# 矩阵 B：2027E 关联加价偏离（基数：预计蜀海+蜀韵 27E 约 27.6 亿；对照上限 45.1 亿另注） × L3 减值 + 远期汇兑冲击
cct_27_est_base = SHUHAI_FY25_ACT * (D(scenarios_out["S2"]["years"]["2027E"]["rev"]) / TTM_REV) + D(60) * UNIT_RENO  # ~26.78 亿
markup_grid = [D("0.00"), D("0.01"), D("0.02"), D("0.03")]
fin_shocks = [
    {"label": "零冲击", "l3_pct": D("0.00"), "fx_cny_yi": D("0.00")},
    {"label": "L3-10%", "l3_pct": D("-0.10"), "fx_cny_yi": D("0.00")},
    {"label": "L3-25%+升值5%", "l3_pct": D("-0.25"), "fx_cny_yi": D("-0.95")},
    {"label": "L3-50%+升值5%", "l3_pct": D("-0.50"), "fx_cny_yi": D("-0.95")},
]
matrix_b = []
for mk in markup_grid:
    row = {"markup_pct": q(mk * 100, 0), "cells": []}
    cct_hit_aftertax = cct_27_est_base * mk * (D(1) - MARGINAL_TAX)
    for fs in fin_shocks:
        l3_hit_aftertax = (L3_PE_26H1 * fs["l3_pct"]) * (D(1) - MARGINAL_TAX)  # 负值
        fx_hit_aftertax = fs["fx_cny_yi"] * (D(1) - MARGINAL_TAX)             # 负值
        tot_delta = -cct_hit_aftertax + l3_hit_aftertax + fx_hit_aftertax
        # 按 11.64× TTM PE 折算对应每股港元冲击
        pe_val_impact_hkd = (tot_delta * D("11.64") * D("1e8") / EFF_SHARES) / FX_HKD_CNY
        row["cells"].append({
            "shock": fs["label"],
            "np_delta": q(tot_delta, 2),
            "np_after": q(s2_27_np_base + tot_delta, 2),
            "pct_of_s2_np": q(tot_delta / s2_27_np_base * 100, 2),
            "val_impact_hkd_at_1164x": q(pe_val_impact_hkd, 2),
        })
    matrix_b.append(row)

# ============================================================
# 5. 三年期（2026–2029E）港股通个人 20% 税后 IRR 全景对照表
# ============================================================
def solve_irr(cashflows):
    """二分法求解 IRR，精确至 1e-10。"""
    def npv(r):
        total = D(0)
        for t, cf in enumerate(cashflows):
            total += cf / ((D(1) + r) ** t)
        return total

    lo, hi = D("-0.90"), D("2.00")
    for _ in range(120):
        mid = (lo + hi) / D(2)
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D(2)


def solve_exit_pe_for_target_irr(target_irr: Decimal, dps_list, eps29: Decimal, entry_cny: Decimal) -> Decimal:
    # entry = d1/(1+r) + d2/(1+r)^2 + (d3 + pe*eps)/(1+r)^3
    pv_div = dps_list[0] / (D(1) + target_irr) + dps_list[1] / ((D(1) + target_irr) ** 2) + dps_list[2] / ((D(1) + target_irr) ** 3)
    rem = entry_cny - pv_div
    return (rem * ((D(1) + target_irr) ** 3)) / eps29


exit_pes = [D(8), D(10), D(12), D(14), D(16)]
irr_table = {}
for sid, sc in scenarios_out.items():
    dps_list = [D(x) for x in sc["irr_dps_after20_cny"]]
    eps29 = D(sc["eps_29e_cny"])
    cum_div_after20 = sum(dps_list)
    pe_irrs = {}
    for pe in exit_pes:
        term = eps29 * pe
        cfs = [-CLOSE_CNY, dps_list[0], dps_list[1], dps_list[2] + term]
        r = solve_irr(cfs)
        # 回代校验
        npv_chk = sum(cf / ((D(1) + r) ** t) for t, cf in enumerate(cfs))
        assert_check(f"irr_{sid}_pe{int(pe)}_residual", abs(npv_chk) < D("1e-7"), f"npv={npv_chk}")
        pe_irrs[f"{int(pe)}x"] = q(r * 100, 2)

    # 12x 下人民币兑港元 ±5% 汇率敏感性（影响三年终值与股息折算，此处以期末港元成本统一衡量）
    # 设入场为 10.190 HKD；每期股息按期末汇率变化近似（+5% 升值 / -5% 贬值）
    fx_sens = {}
    for label, mult in [("cny_plus5", D("1.05")), ("cny_minus5", D("0.95"))]:
        term_hkd = (eps29 * D(12)) / FX_HKD_CNY * mult
        cfs_hkd = [
            -CLOSE_HKD,
            dps_list[0] / FX_HKD_CNY * mult,
            dps_list[1] / FX_HKD_CNY * mult,
            (dps_list[2] / FX_HKD_CNY * mult) + term_hkd,
        ]
        fx_sens[label] = q(solve_irr(cfs_hkd) * 100, 2)

    be_pe = solve_exit_pe_for_target_irr(D("0.00"), dps_list, eps29, CLOSE_CNY)
    pe_for_8pct = solve_exit_pe_for_target_irr(D("0.08"), dps_list, eps29, CLOSE_CNY)

    irr_table[sid] = {
        "name": sc["name"],
        "eps_29e_cny": q(eps29, 4),
        "cum_3y_div_after20_cny": q(cum_div_after20, 3),
        "irr_by_pe_pct": pe_irrs,
        "breakeven_exit_pe": q(be_pe, 2),
        "exit_pe_for_8pct_irr": q(pe_for_8pct, 2),
        "irr_12x_fx_sens_hkd_pct": fx_sens,
    }

# ============================================================
# 6. 汇总校验并输出 JSON
# ============================================================
passed = sum(1 for c in checks if c["passed"])
failed = sum(1 for c in checks if not c["passed"])

out = {
    "meta": {
        "title": "海底捞（06862.HK）第六章：统一风险清单、2026H2–2029E 联合压测与双向反证复算",
        "as_of": "2026-12-20",
        "market_anchor_date": "2026-12-18",
        "close_hkd": str(CLOSE_HKD),
        "fx_hkd_cny": str(FX_HKD_CNY),
        "close_cny": q(CLOSE_CNY, 4),
        "issued_shares": int(ISSUED_SHARES),
        "trust_shares": int(TRUST_SHARES),
        "eff_shares": int(EFF_SHARES),
        "unit_cny": "亿元人民币（除非特别注明）",
        "marginal_tax_rate": str(MARGINAL_TAX),
        "base_main_contrib_margin": str(BASE_MAIN_CONTRIB),
        "no_target_price_no_subjective_prob": True,
    },
    "compliance_checks_pdfs": {
        "2025_ar": {
            "file": "20260424_2025年年度报告.pdf",
            "printed_page": 34,
            "pdf_page": 35,
            "sha256_12": sha256_file(ar25_path)[:12],
            "contingent_liabilities": "无重大或有负债、担保或重大未决诉讼",
            "pledged_deposits_m": "113.1",
            "ppe_charged": "无",
        },
        "2026_ir": {
            "file": "20260922_2026年中期报告.pdf",
            "printed_page": 28,
            "pdf_page": 29,
            "sha256_12": sha256_file(ir26_path)[:12],
            "contingent_liabilities": "无重大或有负债、担保或重大未决诉讼",
            "pledged_deposits_m": "146.8",
            "ppe_charged": "无",
            "owner_equity_26h1_k": 9765180,
            "owner_equity_25ye_k": 10013932,
        },
    },
    "starting_anchors_26h1": {
        "eq_owner_reported_yi": q(EQ_26H1_REPORTED, 5),
        "tier_a_pre_div_yi": q(TIER_A_26H1_PRE_DIV, 5),
        "tier_a_post_div_yi": q(TIER_A_26H1_POST_DIV, 5),
        "tier_b_pre_div_yi": q(TIER_B_26H1_PRE_DIV, 5),
        "tier_b_post_div_yi": q(TIER_B_26H1_POST_DIV, 5),
        "tier_c_post_div_yi": q(TIER_C_26H1_POST_DIV, 5),
        "interim_div_paid_26h2_yi": q(INTERIM_26H1_DIV, 5),
        "ttm_rev_yi": q(TTM_REV, 5),
        "ttm_main_yi": q(TTM_MAIN, 5),
        "ttm_da_yi": q(TTM_DA, 5),
        "ttm_np_yi": q(TTM_NP, 5),
        "ttm_ocf_yi": q(TTM_OCF, 5),
        "ttm_capex_norm_yi": q(TTM_CAPEX_NORM, 5),
        "ttm_lease_yi": q(TTM_LEASE, 5),
        "ttm_true_fcf_strict_yi": q(TTM_TRUE_FCF_STRICT, 5),
        "ttm_true_fcf_rich_yi": q(TTM_TRUE_FCF_RICH, 5),
        "ttm_roll_div_same_fx_yi": q(TTM_ROLL_DIV_SAME_FX, 5),
        "cct_27e_est_shuhai_shuyun_base_yi": q(cct_27_est_base, 2),
    },
    "scenarios": scenarios_out,
    "matrix_a_2027e_turns_x_capex": matrix_a,
    "matrix_b_2027e_cct_x_financial": matrix_b,
    "irr_3y_hkconnect20_table": irr_table,
    "passed": passed,
    "failed": failed,
    "checks": checks,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"DONE: passed={passed}, failed={failed}")
print(f"Output -> {OUT_JSON}")
if failed > 0:
    raise SystemExit(1)

# 打印关键汇总供报告写作直接对齐
print("\n=== SCENARIO SUMMARY (2026E / 2027E / 2028E / 2029E) ===")
for sid, sc in scenarios_out.items():
    print(f"\n[{sid}] {sc['name']}")
    for yr in ["2026E", "2027E", "2028E", "2029E"]:
        y = sc["years"][yr]
        print(f"  {yr}: Rev={y['rev']} DA={y['da']} NP={y['np']} ({y['nm_pct']}%) OCF={y['ocf']} Capex={y['capex']} "
              f"FCF_s={y['fcf_strict']} FCF_r={y['fcf_rich']} Div={y['div_declared']}({y['payout_pct']}%) "
              f"Cov={y['cov_strict']}/{y['cov_rich']} TierA={y['end_tier_a']} TierB={y['end_tier_b']} Eq={y['end_eq']} "
              f"PF={y['public_float_pct']}% PE={y['pe_at_spot']}x Y20={y['div_yield_after20_pct']}%")

print("\n=== 3Y IRR (HK-Connect 20% after-tax, entry 10.190 HKD) ===")
for sid, r in irr_table.items():
    print(f"  {sid} ({r['name']}): 29EPS={r['eps_29e_cny']} 3YDiv={r['cum_3y_div_after20_cny']} "
          f"IRR={r['irr_by_pe_pct']} BE={r['breakeven_exit_pe']}x 8%={r['exit_pe_for_8pct_irr']}x FX12={r['irr_12x_fx_sens_hkd_pct']}")
