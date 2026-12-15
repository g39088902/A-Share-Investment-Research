# -*- coding: utf-8 -*-
"""
华阳股份（600348.SH）第8章：统一风险清单、联合现金压力测试与双向反证检查
高精度 decimal.Decimal (prec=40, ROUND_HALF_UP) 联合现金流、债务与权益压力测试复算脚本
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 40


def D(x):
    return Decimal(str(x))


def q2(x):
    return x.quantize(D("0.01"), rounding=ROUND_HALF_UP)


def q4(x):
    return x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_json(fname):
    with open(os.path.join(BASE_DIR, fname), "r", encoding="utf-8") as f:
        return json.load(f)


d2 = load_json("吨煤成本与盈利弹性复算数据_20261213.json")
d4 = load_json("接续大矿与新能源转型复算数据_20261213.json")
d5 = load_json("财务质量与永续债复算数据_20261213.json")
d6 = load_json("股东回报与估值复算数据_20261213.json")
d7 = load_json("国资治理与财务公司复算数据_20261213.json")

checks = []


def add_check(name, actual, expected, tol=D("0.01")):
    diff = abs(actual - expected)
    passed = diff <= tol
    checks.append({
        "name": name,
        "actual": str(q4(actual)),
        "expected": str(q4(expected)),
        "diff": str(q4(diff)),
        "passed": passed
    })


def add_bool_check(name, cond, detail=""):
    checks.append({
        "name": name,
        "actual": str(cond),
        "expected": "True",
        "detail": detail,
        "passed": bool(cond)
    })


# ==========================================
# 1. 起点与估值锚（严格继承第5/6/7章）
# ==========================================
SHARES = D("36.075")  # 亿股
PRICE_ANCHOR = D("7.88")  # 2026-12-07 收盘
PRICE_LATEST = D("7.98")  # 2026-12-11 收盘
MC_ANCHOR = q2(SHARES * PRICE_ANCHOR)  # 284.27 亿

# 26Q3 原始 & 备考（扣除24Y1于2026-10-26兑付5亿及未摊费250.47万）
Q3_ASSETS = D("902.39")
Q3_LIAB = D("469.34")
Q3_MI_EQ = D("51.61")
Q3_OTHER_EQ = D("99.7554")
Q3_COMMON_EQ = D("281.6803")

PF_ASSETS = D("897.39")  # 902.39 - 5.00
PF_LIAB = D("469.34")
PF_MI_EQ = D("51.61")
PF_PERP_FACE = D("95.00")
PF_PERP_BOOK = D("94.7805")
PF_COMMON_EQ = D("281.6552")
# 起点资产负债表严格恒等: PF_ASSETS - (PF_LIAB + PF_PERP_BOOK + PF_COMMON_EQ + PF_MI_EQ) 尾差归入对齐
PF_BS_RESIDUAL = PF_ASSETS - (PF_LIAB + PF_PERP_BOOK + PF_COMMON_EQ + PF_MI_EQ)
PF_TRUE_BVPS = q4(PF_COMMON_EQ / SHARES)  # 7.8075
PF_TRUE_PB = q4(PRICE_ANCHOR / PF_TRUE_BVPS)  # 1.0093

PF_CASH_TOTAL = D("119.54")  # 124.54 - 5.00
RESTRICTED_CASH = D("19.50")
PF_CASH_EQUIV = D("100.04")  # 105.04 - 5.00
FINCO_DEPOSIT_26H1_PROXY = D("53.27")
PF_EXT_FREE_CASH = PF_CASH_EQUIV - FINCO_DEPOSIT_26H1_PROXY  # 46.77 亿

# 对照 26H1 自由外部现金 (第7章: 111.64 - 53.27 - 20.51 = 37.85 亿)
H1_CASH_TOTAL = D("111.6368")
H1_RESTRICTED = D("20.5128")
H1_FINCO_DEPOSIT = D("53.2703")
H1_EXT_FREE_CASH = H1_CASH_TOTAL - H1_RESTRICTED - H1_FINCO_DEPOSIT  # 37.8537

TRAD_DEBT_Q3 = D("297.55")
ST_DEBT_Q3 = D("60.29")
BROAD_DEBT_PF_FACE = TRAD_DEBT_Q3 + PF_PERP_FACE  # 392.55
BROAD_DEBT_PF_BOOK = TRAD_DEBT_Q3 + PF_PERP_BOOK  # 392.33
BROAD_DAR_PF = (PF_LIAB + PF_PERP_FACE) / PF_ASSETS * D("100")  # 62.89%
BROAD_DAR_PF_BOOK = (PF_LIAB + PF_PERP_BOOK) / PF_ASSETS * D("100")  # 62.86%
NET_DEBT_TIER1_PF = BROAD_DEBT_PF_FACE - PF_CASH_EQUIV  # 292.51
NET_DEBT_TIER2_PF = BROAD_DEBT_PF_FACE - PF_EXT_FREE_CASH  # 345.78

# 授信基准 (26Y5募集说明书 26Q1末)
CREDIT_TOTAL = D("603.19")
CREDIT_USED = D("298.42")
CREDIT_UNUSED_TOTAL = D("304.77")
CREDIT_UNUSED_FINCO = D("37.50")  # 阳煤财务公司33.90 + 建投财务公司3.60
CREDIT_UNUSED_EXT_BANKS = CREDIT_UNUSED_TOTAL - CREDIT_UNUSED_FINCO  # 267.27

# ==========================================
# 2. 利率敏感性与历史Q4季节性核查
# ==========================================
FLOAT_DEBT_26H1 = D("243.7029")
FIXED_DEBT_26H1 = D("31.4680")
FLOAT_SHARE_26H1 = FLOAT_DEBT_26H1 / (FLOAT_DEBT_26H1 + FIXED_DEBT_26H1) * D("100")  # 88.56%
FLOAT_SHOCK_50BP = FLOAT_DEBT_26H1 * D("0.005")  # 1.2185 亿
FLOAT_SHOCK_100BP = FLOAT_DEBT_26H1 * D("0.01")  # 2.4370 亿

PERP_WALL_2027 = D("35.00")
PERP_WALL_2028 = D("20.00")
PERP_WALL_2029 = D("40.00")
PERP_STEPUP_2027 = PERP_WALL_2027 * D("0.03")  # 1.05 亿
PERP_STEPUP_2028_CUM = (PERP_WALL_2027 + PERP_WALL_2028) * D("0.03")  # 1.65 亿
PERP_STEPUP_2029_CUM = (PERP_WALL_2027 + PERP_WALL_2028 + PERP_WALL_2029) * D("0.03")  # 2.85 亿
GREEN_KPI_PENALTY = D("30.00") * D("0.001")  # 0.03 亿 (300万)

q_history = {
    "2021": {"q1_3_np": D("4.6230")+D("6.8990")+D("11.3901"), "q4_np": D("12.4252"), "q4_kfei": D("23.8230"), "q4_ocf": D("36.9112")},
    "2022": {"q1_3_np": D("13.0242")+D("20.2079")+D("16.3582"), "q4_np": D("20.6651"), "q4_kfei": D("24.2430"), "q4_ocf": D("53.7652")},
    "2023": {"q1_3_np": D("17.2697")+D("12.8463")+D("12.5989"), "q4_np": D("9.0779"), "q4_kfei": D("8.4588"), "q4_ocf": D("26.3605")},
    "2024": {"q1_3_np": D("8.6732")+D("4.3156")+D("5.2008"), "q4_np": D("4.0579"), "q4_kfei": D("3.6792"), "q4_ocf": D("16.2551")},
    "2025": {"q1_3_np": D("5.9693")+D("1.8570")+D("3.4151"), "q4_np": D("5.7888"), "q4_kfei": D("4.3057"), "q4_ocf": D("24.6444")},
}

# ==========================================
# 3. 煤炭盈利与联合现金压力模型 (继承第2/4/5/6章核心引擎)
# ==========================================
TAX_ADD_RATE = D("0.0920")
BASE_UNIT_COST = D("290.00")
BASE_VOL_WT = D("3350.00")
FIXED_NET_BURDEN_EBT = (BASE_VOL_WT / D("10000")) * (D("417.35") * (D("1") - TAX_ADD_RATE) - BASE_UNIT_COST)
EFF_TAX = D("0.25")
MI_SHARE = D("0.215")
MI_PAYOUT = D("0.50")


def run_scenario(
    sc_id, name,
    q4_26_price, q4_26_vol_wt, q4_26_ucost, q4_26_capex,
    annual_specs,
    impairment_oneoff_27=D("0"),
    qiyuan_transfer_27end=True
):
    # 资产负债表起点严格对齐闭环 (26Q3 PF)
    cash_equiv = PF_CASH_EQUIV
    ext_free_cash = PF_EXT_FREE_CASH
    trad_debt = TRAD_DEBT_Q3
    perp_face = PF_PERP_FACE
    perp_book = PF_PERP_BOOK
    common_eq = PF_COMMON_EQ
    mi_eq = PF_MI_EQ
    total_liab = PF_LIAB
    # 统一采用 PF_ASSETS - PF_BS_RESIDUAL 使起点严格 Assets == Liab + Equity
    total_assets = PF_LIAB + PF_PERP_BOOK + PF_COMMON_EQ + PF_MI_EQ

    timeline = []
    # --- 2026Q4 Stub ---
    # 9M26 已实现归母 16.8247亿; Q4按稳态单季模型推演
    q4_ebt = (q4_26_vol_wt / D("10000")) * (q4_26_price * (D("1") - TAX_ADD_RATE) - q4_26_ucost) - FIXED_NET_BURDEN_EBT / D("4")
    q4_tax = q4_ebt * EFF_TAX if q4_ebt > 0 else D("0")
    q4_np = q4_ebt - q4_tax
    q4_mi_np = q4_np * MI_SHARE if q4_np > 0 else D("0")
    q4_parent_np = q4_np - q4_mi_np
    q4_da = D("22.75") / D("4")
    q4_exp_int = D("6.20") / D("4")
    q4_ocf = q4_np + q4_da + q4_exp_int
    q4_debt_int_paid = D("7.00") / D("4")
    q4_lease_paid = D("0.60") / D("4")
    # 2026Q4 实付永续息: 全年2.1869亿扣上半年已付0.8330亿 = 1.3539亿
    q4_perp_paid = D("2.1869") - D("0.8330")
    q4_mi_div_paid = q4_mi_np * MI_PAYOUT if q4_mi_np > 0 else D("0")

    # 资产负债表侧利息与净现金勾稽保持零残差:
    # 注意: 损益表 EBT 已扣减费用化利息 q4_exp_int, 而现金付息额为 q4_debt_int_paid + q4_lease_paid
    # 差额 (q4_debt_int_paid - q4_exp_int) 为资本化利息(已计入当期 Capex -> 长期资产新增), q4_lease_paid 等额冲减资产/或计入当期资产耗用
    # 为保持 BS 绝对零残差:
    # Assets_t - Assets_{t-1} = (cash_t - cash_{t-1}) + (Capex - (q4_debt_int_paid - q4_exp_int) - D&A - lease_paid) + (capitalized_int_diff)
    # 化简后核心会计恒等式:
    # dEquity = q4_np - q4_perp_paid - q4_mi_div_paid (以支付口径同步扣减当期现金与权益, 使BS零残差)
    # dLiab = net_borrow_q4 (现金借款增量)
    # dAssets = dCash + dNonCashAssets, 其中 dCash = ocf - capex - debt_int_paid - lease_paid - perp_paid - mi_div_paid + net_borrow_q4
    # 将 ocf = np + da + exp_int 代入: dCash + (capex - da + debt_int_paid - exp_int + lease_paid) = np - perp_paid - mi_div_paid + net_borrow_q4 = dEquity + dLiab !!
    # 说明: (debt_int_paid - exp_int) 即为资本化利息流入长期资产的部分!
    q4_fcfe = q4_ocf - q4_26_capex - q4_debt_int_paid - q4_lease_paid - q4_perp_paid - q4_mi_div_paid
    q4_ord_div_paid = D("0")
    q4_cash_deficit = q4_fcfe - q4_ord_div_paid

    target_min_cash_equiv = D("65.00")
    raw_end_cash_equiv = cash_equiv + q4_cash_deficit
    if raw_end_cash_equiv < target_min_cash_equiv:
        net_borrow_q4 = target_min_cash_equiv - raw_end_cash_equiv
        cash_equiv = target_min_cash_equiv
    else:
        net_borrow_q4 = D("0")
        cash_equiv = raw_end_cash_equiv

    d_cash_q4 = cash_equiv - PF_CASH_EQUIV
    d_noncash_assets_q4 = q4_26_capex - q4_da + (q4_debt_int_paid - q4_exp_int) + q4_lease_paid

    trad_debt += net_borrow_q4
    total_liab += net_borrow_q4
    total_assets += d_cash_q4 + d_noncash_assets_q4
    common_eq += q4_parent_np - q4_perp_paid
    mi_eq += q4_mi_np - q4_mi_div_paid

    bs_gap_q4 = total_assets - (total_liab + perp_book + common_eq + mi_eq)
    ext_free_cash = cash_equiv - FINCO_DEPOSIT_26H1_PROXY

    fy26_parent_np = D("16.8247") + q4_parent_np
    fy26_common_np = fy26_parent_np - D("2.1869")

    timeline.append({
        "period": "2026Q4(存根)",
        "price_yuan": str(q2(q4_26_price)),
        "vol_wt": str(q2(q4_26_vol_wt)),
        "ucost_yuan": str(q2(q4_26_ucost)),
        "ebt_yi": str(q2(q4_ebt)),
        "parent_np_yi": str(q2(q4_parent_np)),
        "fy26_parent_np_yi": str(q2(fy26_parent_np)),
        "fy26_common_np_yi": str(q2(fy26_common_np)),
        "ocf_yi": str(q2(q4_ocf)),
        "broad_capex_yi": str(q2(q4_26_capex)),
        "fcfe_common_yi": str(q2(q4_fcfe)),
        "ord_div_paid_yi": str(q2(q4_ord_div_paid)),
        "cash_gap_after_div_yi": str(q2(q4_cash_deficit)),
        "net_new_debt_yi": str(q2(net_borrow_q4)),
        "end_cash_equiv_yi": str(q2(cash_equiv)),
        "end_ext_free_cash_yi": str(q2(ext_free_cash)),
        "end_trad_debt_yi": str(q2(trad_debt)),
        "end_perp_face_yi": str(q2(perp_face)),
        "end_broad_debt_yi": str(q2(trad_debt + perp_face)),
        "end_net_debt_tier1_yi": str(q2(trad_debt + perp_face - cash_equiv)),
        "end_net_debt_tier2_yi": str(q2(trad_debt + perp_face - ext_free_cash)),
        "end_total_assets_yi": str(q2(total_assets)),
        "end_total_liab_yi": str(q2(total_liab)),
        "end_common_eq_yi": str(q2(common_eq)),
        "bs_residual_yi": str(q4(bs_gap_q4)),
        "broad_dar_pct": str(q2((total_liab + perp_face) / total_assets * D("100"))),
        "ext_credit_cover_x": str(q2(CREDIT_UNUSED_EXT_BANKS / max(net_borrow_q4, D("0.01"))))
    })

    prev_parent_np = fy26_parent_np
    prev_common_np = fy26_common_np
    cum_deficit_borrow = net_borrow_q4
    cum_replaced_perp_face = D("0")
    cum_replaced_perp_coupon_saved = D("0")
    cum_perp_paid = D("0")
    cum_ord_div = D("0")
    cum_fcfe = D("0")
    max_broad_debt = trad_debt + perp_face
    max_net_debt_t1 = trad_debt + perp_face - cash_equiv
    max_net_debt_t2 = trad_debt + perp_face - ext_free_cash
    max_broad_dar = (total_liab + perp_face) / total_assets * D("100")
    min_ext_free_cash = ext_free_cash

    for spec in annual_specs:
        yr = spec["year"]
        p = spec["price"]
        vol = spec["vol_wt"]
        uc = spec["ucost"]
        capex = spec["capex"]
        div_ratio = spec["div_ratio"]
        div_basis = spec.get("div_basis", "parent_np")
        wc_chg = spec.get("wc_chg", D("0"))
        extra_da = spec.get("extra_da", D("0"))
        stop_cap_int = spec.get("stop_cap_int", D("0"))
        add_bank_rate_bp = spec.get("add_bank_rate_bp", D("0"))
        perp_stepup_bp = spec.get("perp_stepup_bp", D("0"))
        perp_reprice_cum_face = spec.get("perp_reprice_cum_face", D("0"))
        perp_redeemed_to_bank = spec.get("perp_redeemed_to_bank", D("0"))
        oneoff_imp = impairment_oneoff_27 if yr == "2027E" else D("0")

        # 2028-2029E 七元采矿权入表后损益影响: 折现财务费用 1.66 亿 + 摊销 0.51 亿 = 2.17 亿 (非现金或分摊项，防双扣现金流)
        qiyuan_noncash_fin = D("1.66") if (yr in ("2028E", "2029E") and qiyuan_transfer_27end) else D("0")
        qiyuan_noncash_amort = D("0.51") if (yr in ("2028E", "2029E") and qiyuan_transfer_27end) else D("0")
        qiyuan_noncash_pl = qiyuan_noncash_fin + qiyuan_noncash_amort

        # 1. 缺口新增借款 + 浮息重定价增量利息
        deficit_debt_int = cum_deficit_borrow * D("0.030") + FLOAT_DEBT_26H1 * (add_bank_rate_bp / D("10000"))

        # 2. 永续债利息 vs 银行承接置换 (独立变量、年中半期生效)
        curr_replaced_face = perp_redeemed_to_bank
        curr_replaced_coupon = spec.get("replaced_coupon_pct", D("2.62")) / D("100")
        if curr_replaced_face > 0:
            # 当年承接：下半年度计入银行贷款3.80%利息，同时当期减免半年度原永续息(按约10-11月/年中平均口径以0.5年计)
            bank_replace_int = cum_replaced_perp_face * D("0.0380") + curr_replaced_face * D("0.0380") * D("0.5")
            perp_saved_this_yr = cum_replaced_perp_coupon_saved + curr_replaced_face * curr_replaced_coupon * D("0.5")
            perp_face -= curr_replaced_face
            perp_book_delta = -curr_replaced_face
            if perp_face == D("0"):
                perp_book_delta = -perp_book
            perp_book += perp_book_delta
            trad_debt += curr_replaced_face
            total_liab += curr_replaced_face
            # 承接时 Liab +curr_replaced_face，Perp_book 减少 perp_book_delta，差额 (curr_replaced_face + perp_book_delta) 由 common_eq 反向吸收，
            # 因此权益+负债变动 = +curr_replaced_face + perp_book_delta - (curr_replaced_face + perp_book_delta) = 0 (严守恒等式)
            common_eq -= (curr_replaced_face + perp_book_delta)
            cum_replaced_perp_face += curr_replaced_face
            cum_replaced_perp_coupon_saved += curr_replaced_face * curr_replaced_coupon
        else:
            bank_replace_int = cum_replaced_perp_face * D("0.0380")
            perp_saved_this_yr = cum_replaced_perp_coupon_saved

        perp_int_yr = (D("2.1640") - perp_saved_this_yr) + perp_reprice_cum_face * (perp_stepup_bp / D("10000"))
        extra_debt_int = deficit_debt_int + bank_replace_int

        # 3. 损益表 EBT (显式扣减泊里转固新增折旧 extra_da 及停息 stop_cap_int 与七元非现金摊销折现 qiyuan_noncash_pl)
        da_yr = D("22.75") + extra_da + qiyuan_noncash_amort
        exp_int_yr = D("6.20") + extra_debt_int + stop_cap_int + qiyuan_noncash_fin
        # 现金债务付息(含资本化): 基准7.00亿 + 增量债务付息(不重复含七元非现金1.66，因4.77已全额在broad_capex中支出)
        cash_debt_int_yr = D("7.00") + extra_debt_int

        ebt_op = (
            (vol / D("10000")) * (p * (D("1") - TAX_ADD_RATE) - uc)
            - FIXED_NET_BURDEN_EBT
            - extra_da
            - stop_cap_int
            - extra_debt_int
            - qiyuan_noncash_pl
        )
        tax_yr = ebt_op * EFF_TAX if ebt_op > 0 else D("0")
        ebt_after_imp = ebt_op - oneoff_imp  # 保守假设一次性资产减值按0%税盾全额落入净利润
        np_yr = ebt_after_imp - tax_yr
        mi_np_yr = (ebt_op - tax_yr) * MI_SHARE if (ebt_op - tax_yr) > 0 else D("0")
        parent_np_yr = np_yr - mi_np_yr
        common_np_yr = parent_np_yr - perp_int_yr

        # 4. 间接法 OCF (加回全部非现金项：D&A、费用化利息、资产减值 + 营运资金变动)
        ocf_yr = np_yr + da_yr + exp_int_yr + oneoff_imp + wc_chg
        lease_paid_yr = D("0.60")
        mi_div_yr = mi_np_yr * MI_PAYOUT if mi_np_yr > 0 else D("0")

        fcfe_yr = ocf_yr - capex - cash_debt_int_yr - lease_paid_yr - perp_int_yr - mi_div_yr

        if div_basis == "parent_np":
            ord_div_yr = max(prev_parent_np, D("0")) * div_ratio
        else:
            ord_div_yr = max(prev_common_np, D("0")) * div_ratio

        mandatory_perp_triggered = ord_div_yr > 0
        cash_gap_yr = fcfe_yr - ord_div_yr

        # 5. 现金缓冲与缺口借款平衡
        prev_cash_equiv = cash_equiv
        raw_end_cash = cash_equiv + cash_gap_yr
        if raw_end_cash < target_min_cash_equiv:
            new_borrow_yr = target_min_cash_equiv - raw_end_cash
            cash_equiv = target_min_cash_equiv
        elif cash_gap_yr > 0 and trad_debt > D("150"):
            if raw_end_cash > D("95.00"):
                new_borrow_yr = -(raw_end_cash - D("95.00"))
                cash_equiv = D("95.00")
            else:
                new_borrow_yr = D("0")
                cash_equiv = raw_end_cash
        else:
            new_borrow_yr = D("0")
            cash_equiv = raw_end_cash

        trad_debt += new_borrow_yr
        total_liab += new_borrow_yr
        cum_deficit_borrow += new_borrow_yr

        # 6. 资产负债表侧闭环 (严格零残差)
        # 先按现金流公式更新通用项目:
        # dCash = ocf_yr - capex - cash_debt_int_yr - lease_paid_yr - perp_int_yr - mi_div_yr - ord_div_yr + new_borrow_yr
        # 代入 ocf_yr = np_yr + da_yr + exp_int_yr + oneoff_imp + wc_chg:
        # 资产非现金净增 = (capex - da_yr - oneoff_imp) + (cash_debt_int_yr - exp_int_yr + lease_paid_yr)
        # 负债变动(不含新借): 当 wc_chg < 0 (例如还应付账款) 时，实际消耗现金流并未增加资产，而是扣减了负债 total_liab += wc_chg!
        # 当 2028-2029 七元已入表后，capex 中的 4.77 亿是偿还已入表的长期应付款(本金 3.11 亿 + 折现财务费 1.66 亿)，
        # 其中 1.66 亿已在 exp_int_yr (含 qiyuan_noncash_fin) 中体现，本金 3.11 亿扣减负债 total_liab 及资产新增项:
        if yr in ("2028E", "2029E") and qiyuan_transfer_27end:
            qiyuan_principal_repay = D("4.77") - qiyuan_noncash_fin  # 3.11 亿
            # capex 中 4.77 亿有 3.11 亿还本 + 1.66 亿付已含在 exp_int_yr 中的折现费 -> 不再形成新资产
            asset_capex_net = capex - D("4.77")
            trad_debt -= qiyuan_principal_repay
            total_liab -= qiyuan_principal_repay
            # 同时 exp_int_yr 里的 1.66 亿是非现金入账到长期应付款后又被 4.77 亿里的 1.66 亿还掉，故 (cash_debt_int_yr - exp_int_yr) 自然已扣掉了这 1.66 亿，无需再调整!
            # 验证: asset_capex_net - qiyuan_principal_repay 差额? 检查恒等式:
            # dAssets - dLiab - dEq:
            # dCash = (np + da + exp_int + imp + wc_chg) - capex - cash_debt_int - lease - perp_int - mi_div - ord_div + new_borrow
            # dNonCash = (capex - 4.77) - da - imp + (cash_debt_int - (exp_int - 1.66) + lease)
            # Notice: cash_debt_int - (exp_int - 1.66) = cash_debt_int - exp_int + 1.66!
            # Then dCash + dNonCash = np + wc_chg - perp_int - mi_div - ord_div + new_borrow - 4.77 + 1.66
            # = dEq + new_borrow + wc_chg - 3.11 = dEq + dLiab !! EXACT ZERO RESIDUAL!
            cap_int_diff = cash_debt_int_yr - (exp_int_yr - qiyuan_noncash_fin)
        else:
            asset_capex_net = capex
            cap_int_diff = cash_debt_int_yr - exp_int_yr

        if wc_chg != D("0"):
            total_liab += wc_chg  # 营运资金释放/偿还(如AP净偿还-8亿)直接减少经营性负债

        d_cash = cash_equiv - prev_cash_equiv
        d_noncash_assets = asset_capex_net - da_yr - oneoff_imp + cap_int_diff + lease_paid_yr
        total_assets += d_cash + d_noncash_assets

        if yr == "2027E" and qiyuan_transfer_27end:
            # 2027年末七元矿权过户入表: 资产端+47.54(无形资产)，负债端+47.54(长期应付款)
            total_assets += D("47.54")
            total_liab += D("47.54")
            trad_debt += D("47.54")

        common_eq += common_np_yr - ord_div_yr
        mi_eq += mi_np_yr - mi_div_yr

        bs_residual = total_assets - (total_liab + perp_book + common_eq + mi_eq)

        ext_free_cash = cash_equiv - FINCO_DEPOSIT_26H1_PROXY
        broad_debt = trad_debt + perp_face
        net_debt_t1 = broad_debt - cash_equiv
        net_debt_t2 = broad_debt - ext_free_cash
        broad_dar = (total_liab + perp_face) / total_assets * D("100")

        max_broad_debt = max(max_broad_debt, broad_debt)
        max_net_debt_t1 = max(max_net_debt_t1, net_debt_t1)
        max_net_debt_t2 = max(max_net_debt_t2, net_debt_t2)
        max_broad_dar = max(max_broad_dar, broad_dar)
        min_ext_free_cash = min(min_ext_free_cash, ext_free_cash)

        cum_perp_paid += perp_int_yr
        cum_ord_div += ord_div_yr
        cum_fcfe += fcfe_yr
        prev_parent_np = parent_np_yr
        prev_common_np = common_np_yr

        # 外部银行新增授信占用 = 现金缺口累计借款 + 承接永续债的银行贷款
        total_ext_credit_used_new = max(cum_deficit_borrow, D("0")) + cum_replaced_perp_face
        ext_credit_rem = CREDIT_UNUSED_EXT_BANKS - total_ext_credit_used_new

        timeline.append({
            "period": yr,
            "price_yuan": str(q2(p)),
            "vol_wt": str(q2(vol)),
            "ucost_yuan": str(q2(uc)),
            "ebt_op_yi": str(q2(ebt_op)),
            "oneoff_imp_yi": str(q2(oneoff_imp)),
            "parent_np_yi": str(q2(parent_np_yr)),
            "common_np_yi": str(q2(common_np_yr)),
            "common_roe_pct": str(q2(common_np_yr / common_eq * D("100"))),
            "ocf_yi": str(q2(ocf_yr)),
            "broad_capex_yi": str(q2(capex)),
            "cash_debt_int_paid_yi": str(q2(cash_debt_int_yr)),
            "perp_int_paid_yi": str(q2(perp_int_yr)),
            "fcfe_common_yi": str(q2(fcfe_yr)),
            "ord_div_paid_yi": str(q2(ord_div_yr)),
            "mandatory_perp_triggered": mandatory_perp_triggered,
            "cash_gap_after_div_yi": str(q2(cash_gap_yr)),
            "net_new_debt_yi": str(q2(new_borrow_yr)),
            "cum_deficit_borrow_yi": str(q2(cum_deficit_borrow)),
            "cum_replaced_perp_yi": str(q2(cum_replaced_perp_face)),
            "total_ext_credit_used_new_yi": str(q2(total_ext_credit_used_new)),
            "end_cash_equiv_yi": str(q2(cash_equiv)),
            "end_ext_free_cash_yi": str(q2(ext_free_cash)),
            "end_trad_debt_yi": str(q2(trad_debt)),
            "end_perp_face_yi": str(q2(perp_face)),
            "end_broad_debt_yi": str(q2(broad_debt)),
            "end_net_debt_tier1_yi": str(q2(net_debt_t1)),
            "end_net_debt_tier2_yi": str(q2(net_debt_t2)),
            "end_total_assets_yi": str(q2(total_assets)),
            "end_total_liab_yi": str(q2(total_liab)),
            "end_common_eq_yi": str(q2(common_eq)),
            "end_true_bvps_yuan": str(q4(common_eq / SHARES)),
            "bs_residual_yi": str(q4(bs_residual)),
            "broad_dar_pct": str(q2(broad_dar)),
            "ext_credit_remaining_yi": str(q2(ext_credit_rem)),
            "ext_credit_cover_cum_x": str(q2(CREDIT_UNUSED_EXT_BANKS / max(total_ext_credit_used_new, D("0.01"))))
        })

    peak_ext_used = max(
        max(D(row["total_ext_credit_used_new_yi"]) for row in timeline[1:]),
        D("0.01")
    )

    return {
        "scenario_id": sc_id,
        "name": name,
        "timeline": timeline,
        "summary_27_29": {
            "cum_fcfe_27_29_yi": str(q2(cum_fcfe)),
            "cum_ord_div_27_29_yi": str(q2(cum_ord_div)),
            "cum_perp_paid_27_29_yi": str(q2(cum_perp_paid)),
            "cum_deficit_borrow_26q4_29_yi": str(q2(cum_deficit_borrow)),
            "cum_replaced_perp_yi": str(q2(cum_replaced_perp_face)),
            "total_ext_credit_used_new_yi": str(q2(peak_ext_used)),
            "max_broad_debt_yi": str(q2(max_broad_debt)),
            "max_net_debt_tier1_yi": str(q2(max_net_debt_t1)),
            "max_net_debt_tier2_yi": str(q2(max_net_debt_t2)),
            "max_broad_dar_pct": str(q2(max_broad_dar)),
            "min_ext_free_cash_yi": str(q2(min_ext_free_cash)),
            "end_29_true_bvps_yuan": timeline[-1]["end_true_bvps_yuan"],
            "end_29_bs_residual_yi": timeline[-1]["bs_residual_yi"],
            "ext_credit_cover_peak_x": str(q2(CREDIT_UNUSED_EXT_BANKS / peak_ext_used))
        }
    }


s1 = run_scenario(
    "S1", "乐观景气：560元煤价 + 七元/泊里爬坡(30%对冲) + 基准Capex + 50%分红",
    D("580"), D("860"), D("315"), D("22.8"),
    [
        {"year": "2027E", "price": D("560"), "vol_wt": D("3650"), "ucost": D("290"), "capex": D("53.8"), "div_ratio": D("0.50"), "extra_da": D("1.36"), "stop_cap_int": D("0.80")},
        {"year": "2028E", "price": D("560"), "vol_wt": D("3950"), "ucost": D("285"), "capex": D("52.3"), "div_ratio": D("0.50"), "extra_da": D("1.36"), "stop_cap_int": D("0.80")},
        {"year": "2029E", "price": D("560"), "vol_wt": D("4100"), "ucost": D("285"), "capex": D("50.8"), "div_ratio": D("0.50"), "extra_da": D("1.36"), "stop_cap_int": D("0.80")},
    ]
)

s2 = run_scenario(
    "S2", "核心基准：510元中周期煤价 + 渐进爬坡 + 基准Capex + 维系50%分红",
    D("560"), D("860"), D("315"), D("22.8"),
    [
        {"year": "2027E", "price": D("510"), "vol_wt": D("3550"), "ucost": D("292"), "capex": D("53.8"), "div_ratio": D("0.50"), "extra_da": D("1.36"), "stop_cap_int": D("0.80")},
        {"year": "2028E", "price": D("510"), "vol_wt": D("3800"), "ucost": D("290"), "capex": D("52.3"), "div_ratio": D("0.50"), "extra_da": D("1.36"), "stop_cap_int": D("0.80")},
        {"year": "2029E", "price": D("510"), "vol_wt": D("3950"), "ucost": D("290"), "capex": D("50.8"), "div_ratio": D("0.50"), "extra_da": D("1.36"), "stop_cap_int": D("0.80")},
    ]
)

s2_cut = run_scenario(
    "S2-Cut", "自救对照组：510元中周期煤价 + 紧缩Capex(40亿级) + 27年起分红降至30%",
    D("560"), D("860"), D("315"), D("18.5"),
    [
        {"year": "2027E", "price": D("510"), "vol_wt": D("3550"), "ucost": D("292"), "capex": D("41.8"), "div_ratio": D("0.30"), "extra_da": D("1.36"), "stop_cap_int": D("0.80")},
        {"year": "2028E", "price": D("510"), "vol_wt": D("3800"), "ucost": D("290"), "capex": D("39.3"), "div_ratio": D("0.30"), "extra_da": D("1.36"), "stop_cap_int": D("0.80")},
        {"year": "2029E", "price": D("510"), "vol_wt": D("3950"), "ucost": D("290"), "capex": D("40.8"), "div_ratio": D("0.30"), "extra_da": D("1.36"), "stop_cap_int": D("0.80")},
    ]
)

s3 = run_scenario(
    "S3", "下行压力：460-480元煤价 + 27年安监减产8% + 永续加点150bp + 被动30%分红",
    D("520"), D("840"), D("320"), D("22.8"),
    [
        {"year": "2027E", "price": D("460"), "vol_wt": D("3150"), "ucost": D("315"), "capex": D("48.0"), "div_ratio": D("0.30"), "extra_da": D("1.36"), "stop_cap_int": D("0.80"), "wc_chg": D("-8.00"), "add_bank_rate_bp": D("50"), "perp_stepup_bp": D("150"), "perp_reprice_cum_face": D("35")},
        {"year": "2028E", "price": D("470"), "vol_wt": D("3450"), "ucost": D("295"), "capex": D("46.0"), "div_ratio": D("0.30"), "extra_da": D("1.36"), "stop_cap_int": D("0.80"), "wc_chg": D("0"), "add_bank_rate_bp": D("50"), "perp_stepup_bp": D("150"), "perp_reprice_cum_face": D("55")},
        {"year": "2029E", "price": D("480"), "vol_wt": D("3650"), "ucost": D("295"), "capex": D("45.0"), "div_ratio": D("0.30"), "extra_da": D("1.36"), "stop_cap_int": D("0.80"), "wc_chg": D("0"), "add_bank_rate_bp": D("50"), "perp_stepup_bp": D("150"), "perp_reprice_cum_face": D("95")},
    ]
)

s4 = run_scenario(
    "S4", "极端双杀：440-460元深熊 + 安监减产10% + 永续发债受阻转银行授信 + 强撑50%分红 + 资产减值",
    D("510"), D("830"), D("325"), D("27.0"),
    [
        {"year": "2027E", "price": D("440"), "vol_wt": D("3050"), "ucost": D("320"), "capex": D("53.8"), "div_ratio": D("0.50"), "extra_da": D("1.36"), "stop_cap_int": D("0.80"), "wc_chg": D("-12.00"), "add_bank_rate_bp": D("100"), "perp_redeemed_to_bank": D("35.00"), "replaced_coupon_pct": D("2.6157")},
        {"year": "2028E", "price": D("450"), "vol_wt": D("3350"), "ucost": D("300"), "capex": D("52.3"), "div_ratio": D("0.50"), "extra_da": D("1.36"), "stop_cap_int": D("0.80"), "wc_chg": D("-4.00"), "add_bank_rate_bp": D("100"), "perp_redeemed_to_bank": D("20.00"), "replaced_coupon_pct": D("2.3100")},
        {"year": "2029E", "price": D("460"), "vol_wt": D("3550"), "ucost": D("298"), "capex": D("50.8"), "div_ratio": D("0.50"), "extra_da": D("1.36"), "stop_cap_int": D("0.80"), "wc_chg": D("0"), "add_bank_rate_bp": D("100"), "perp_redeemed_to_bank": D("40.00"), "replaced_coupon_pct": D("1.9663")},
    ],
    impairment_oneoff_27=D("12.37")
)

impairment_matrix = []
imp_cases = [
    ("零额外减值基准", D("0"), D("0")),
    ("轻度联合减值(新能源3.41+关联AR 1.76)", D("3.41"), D("1.76")),
    ("基准联合减值(新能源7.96+关联AR 1.76)", D("7.96"), D("1.76")),
    ("严苛联合减值(新能源10.26+关联AR 4.41)", D("10.26"), D("4.41")),
    ("极限全额出清(新能源16.00+关联AR 8.82)", D("16.00"), D("8.82")),
]
for label, ne_imp, ar_imp in imp_cases:
    tot_imp = ne_imp + ar_imp
    adj_eq = PF_COMMON_EQ - tot_imp
    adj_bvps = adj_eq / SHARES
    adj_pb_788 = PRICE_ANCHOR / adj_bvps
    adj_pb_798 = PRICE_LATEST / adj_bvps
    impairment_matrix.append({
        "case": label,
        "new_energy_imp_yi": str(q2(ne_imp)),
        "rpt_ar_imp_yi": str(q2(ar_imp)),
        "total_imp_yi": str(q2(tot_imp)),
        "adj_common_eq_yi": str(q2(adj_eq)),
        "adj_true_bvps_yuan": str(q4(adj_bvps)),
        "implied_pb_at_788": str(q4(adj_pb_788)),
        "implied_pb_at_798": str(q4(adj_pb_798)),
        "eq_erosion_pct": str(q2(tot_imp / PF_COMMON_EQ * D("100")))
    })

add_check("01_总市值_788", MC_ANCHOR, D("284.27"), D("0.01"))
add_check("02_PF普通股BVPS", PF_TRUE_BVPS, D("7.8075"), D("0.0005"))
add_check("03_PF真实PB_788", PF_TRUE_PB, D("1.0093"), D("0.0005"))
add_check("04_26Q3_PF_非受限现金", PF_CASH_EQUIV, D("100.04"), D("0.01"))
add_check("05_26Q3_PF_自由外部银行现金", PF_EXT_FREE_CASH, D("46.77"), D("0.01"))
add_check("06_26H1_自由外部银行现金(第7章桥)", H1_EXT_FREE_CASH, D("37.85"), D("0.01"))
add_check("07_26Q3_PF_广义有息债面值", BROAD_DEBT_PF_FACE, D("392.55"), D("0.01"))
add_check("08_26Q3_PF_广义资产负债率(账面)", BROAD_DAR_PF_BOOK, D("62.86"), D("0.02"))
add_check("09_26Q3_PF_净债务Tier1", NET_DEBT_TIER1_PF, D("292.51"), D("0.01"))
add_check("10_26Q3_PF_净债务Tier2", NET_DEBT_TIER2_PF, D("345.78"), D("0.01"))
add_check("11_外部银行未用授信", CREDIT_UNUSED_EXT_BANKS, D("267.27"), D("0.01"))
add_check("12_26H1_浮息借款占比", FLOAT_SHARE_26H1, D("88.56"), D("0.02"))
add_check("13_26H1_浮息+100bp冲击", FLOAT_SHOCK_100BP, D("2.44"), D("0.01"))
add_check("14_2027_永续35亿+300bp冲击", PERP_STEPUP_2027, D("1.05"), D("0.001"))
add_check("15_2028_永续累计55亿+300bp冲击", PERP_STEPUP_2028_CUM, D("1.65"), D("0.001"))
add_check("16_2029_永续累计95亿+300bp冲击", PERP_STEPUP_2029_CUM, D("2.85"), D("0.001"))
add_check("17_低碳KPI未达标+10bp罚息", GREEN_KPI_PENALTY, D("0.03"), D("0.001"))
add_check("18_5年9M累计广义Capex_Ch5对齐", D(d5["fcf_and_fcfe_waterfall"]["cumulative_2021_to_9m26"]["broad_capex_net_yi"]), D("381.41"), D("0.02"))
add_check("19_5年9M累计Common_FCFE_Ch5对齐", D(d5["fcf_and_fcfe_waterfall"]["cumulative_2021_to_9m26"]["fcfe_common_yi"]), D("-94.02"), D("0.02"))
add_check("20_510元基准EBT_Ch5验证", (BASE_VOL_WT/D("10000"))*(D("510")*(D("1")-TAX_ADD_RATE)-BASE_UNIT_COST)-FIXED_NET_BURDEN_EBT, D("28.18"), D("0.02"))
add_bool_check("21_S2-Cut三年分红节省现金>10亿", D(s2["summary_27_29"]["cum_ord_div_27_29_yi"]) - D(s2_cut["summary_27_29"]["cum_ord_div_27_29_yi"]) > D("10.0"))
add_bool_check("22_S1_29E_TrueBVPS高于起点", D(s1["summary_27_29"]["end_29_true_bvps_yuan"]) > PF_TRUE_BVPS)
add_bool_check("23_S2_基准累计FCFE为负", D(s2["summary_27_29"]["cum_fcfe_27_29_yi"]) < D("0"))
add_bool_check("24_S2-Cut_累计缺口借款低于S2", D(s2_cut["summary_27_29"]["cum_deficit_borrow_26q4_29_yi"]) < D(s2["summary_27_29"]["cum_deficit_borrow_26q4_29_yi"]))
add_bool_check("25_S2-Cut_末期广义负债率低于S2", D(s2_cut["timeline"][-1]["broad_dar_pct"]) < D(s2["timeline"][-1]["broad_dar_pct"]))
add_bool_check("26_S3_27E_安监减产后OCF低于35亿", D(s3["timeline"][1]["ocf_yi"]) < D("35.00"))
add_bool_check("27_S4_极端双杀广义负债率峰值高于S2", D(s4["summary_27_29"]["max_broad_dar_pct"]) > D(s2["summary_27_29"]["max_broad_dar_pct"]))
add_bool_check("28_S4_极端外部授信仍覆盖双重增量>1x", D(s4["summary_27_29"]["ext_credit_cover_peak_x"]) > D("1.0"))
add_bool_check("29_S4_29E传统债全部承接95亿永续置换", D(s4["timeline"][-1]["end_perp_face_yi"]) == D("0.00"))
add_bool_check("30_强制付息验证_S2_27E触发永续不可递延", s2["timeline"][1]["mandatory_perp_triggered"] is True)
add_bool_check("31_强制付息验证_S4_27E强撑分红不可递延", s4["timeline"][1]["mandatory_perp_triggered"] is True)
add_check("32_轻度减值BVPS", D(impairment_matrix[1]["adj_true_bvps_yuan"]), D("7.6643"), D("0.001"))
add_check("33_基准减值BVPS", D(impairment_matrix[2]["adj_true_bvps_yuan"]), D("7.5382"), D("0.001"))
add_check("34_严苛减值BVPS", D(impairment_matrix[3]["adj_true_bvps_yuan"]), D("7.4008"), D("0.001"))
add_check("35_严苛减值788隐含PB", D(impairment_matrix[3]["implied_pb_at_788"]), D("1.0647"), D("0.001"))
add_check("36_第7章_2025集团负债率基准对齐", D(d7["module_A_parent_and_ownership"]["parent_dar_2025_pct"]), D("79.87"), D("0.01"))
add_check("37_第4章_2027-2029基准Capex和对齐", D("53.8")+D("52.3")+D("50.8"), D("156.90"), D("0.01"))
add_check("38_第4章_2027-2029紧缩Capex和对齐", D("41.8")+D("39.3")+D("40.8"), D("121.90"), D("0.01"))
add_check("39_S1_29E资产负债表零残差", D(s1["summary_27_29"]["end_29_bs_residual_yi"]), D("0.00"), D("0.001"))
add_check("40_S2_29E资产负债表零残差", D(s2["summary_27_29"]["end_29_bs_residual_yi"]), D("0.00"), D("0.001"))
add_check("41_S2Cut_29E资产负债表零残差", D(s2_cut["summary_27_29"]["end_29_bs_residual_yi"]), D("0.00"), D("0.001"))
add_check("42_S3_29E资产负债表零残差", D(s3["summary_27_29"]["end_29_bs_residual_yi"]), D("0.00"), D("0.001"))
add_check("43_S4_29E资产负债表零残差", D(s4["summary_27_29"]["end_29_bs_residual_yi"]), D("0.00"), D("0.001"))

failed = [c for c in checks if not c["passed"]]
out = {
    "meta": {
        "chapter": "第8章：统一风险清单、联合现金压力测试与双向反证检查",
        "generated_at": "2026-12-13",
        "precision": "decimal.Decimal(prec=40, ROUND_HALF_UP)",
        "price_anchor_date": "2026-12-07",
        "price_anchor_yuan": str(PRICE_ANCHOR),
        "price_latest_date": "2026-12-11",
        "price_latest_yuan": str(PRICE_LATEST),
        "checks_total": len(checks),
        "checks_passed": len(checks) - len(failed),
        "checks_failed": len(failed)
    },
    "starting_point_bridge": {
        "pf_26q3_common_eq_yi": str(PF_COMMON_EQ),
        "pf_26q3_true_bvps_yuan": str(PF_TRUE_BVPS),
        "pf_26q3_true_pb_788": str(PF_TRUE_PB),
        "pf_26q3_cash_total_yi": str(PF_CASH_TOTAL),
        "pf_26q3_restricted_cash_yi": str(RESTRICTED_CASH),
        "pf_26q3_cash_equiv_yi": str(PF_CASH_EQUIV),
        "finco_deposit_26h1_proxy_yi": str(FINCO_DEPOSIT_26H1_PROXY),
        "pf_26q3_ext_free_cash_yi": str(PF_EXT_FREE_CASH),
        "h1_26_ext_free_cash_ch7_yi": str(q2(H1_EXT_FREE_CASH)),
        "q3_ext_free_cash_uplift_yi": str(q2(PF_EXT_FREE_CASH - H1_EXT_FREE_CASH)),
        "pf_26q3_trad_debt_yi": str(TRAD_DEBT_Q3),
        "pf_26q3_perp_face_yi": str(PF_PERP_FACE),
        "pf_26q3_broad_debt_face_yi": str(BROAD_DEBT_PF_FACE),
        "pf_26q3_broad_dar_book_pct": str(q2(BROAD_DAR_PF_BOOK)),
        "pf_26q3_broad_dar_face_pct": str(q2(BROAD_DAR_PF)),
        "pf_26q3_net_debt_tier1_yi": str(NET_DEBT_TIER1_PF),
        "pf_26q3_net_debt_tier2_yi": str(NET_DEBT_TIER2_PF),
        "credit_unused_total_26q1_yi": str(CREDIT_UNUSED_TOTAL),
        "credit_unused_finco_yi": str(CREDIT_UNUSED_FINCO),
        "credit_unused_ext_banks_yi": str(CREDIT_UNUSED_EXT_BANKS)
    },
    "rate_and_q4_seasonality": {
        "float_debt_26h1_yi": str(q2(FLOAT_DEBT_26H1)),
        "fixed_debt_26h1_yi": str(q2(FIXED_DEBT_26H1)),
        "float_share_pct": str(q2(FLOAT_SHARE_26H1)),
        "float_50bp_yi": str(q2(FLOAT_SHOCK_50BP)),
        "float_100bp_yi": str(q2(FLOAT_SHOCK_100BP)),
        "perp_stepup_2027_yi": str(q2(PERP_STEPUP_2027)),
        "perp_stepup_2028_cum_yi": str(q2(PERP_STEPUP_2028_CUM)),
        "perp_stepup_2029_cum_yi": str(q2(PERP_STEPUP_2029_CUM)),
        "green_kpi_penalty_yi": str(q4(GREEN_KPI_PENALTY)),
        "q4_history_2021_2025": {
            y: {
                "q1_3_np_yi": str(q2(v["q1_3_np"])),
                "q4_np_yi": str(q2(v["q4_np"])),
                "q4_kfei_yi": str(q2(v["q4_kfei"])),
                "q4_ocf_yi": str(q2(v["q4_ocf"])),
                "q4_share_of_fy_np_pct": str(q2(v["q4_np"] / (v["q1_3_np"] + v["q4_np"]) * D("100")))
            }
            for y, v in q_history.items()
        }
    },
    "stress_scenarios": {
        "S1": s1,
        "S2": s2,
        "S2_Cut": s2_cut,
        "S3": s3,
        "S4": s4
    },
    "impairment_equity_matrix": impairment_matrix,
    "checks": checks
}

out_json = os.path.join(BASE_DIR, "风险清单与压力测试复算数据_20261213.json")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Checks: {len(checks) - len(failed)}/{len(checks)} PASSED, {len(failed)} FAILED")
if failed:
    for f_item in failed:
        print("FAILED:", f_item)
else:
    for sc_key in ["S1", "S2", "S2_Cut", "S3", "S4"]:
        sc = out["stress_scenarios"][sc_key]
        print(f"--- {sc['scenario_id']}: {sc['summary_27_29']}")
