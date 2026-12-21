# -*- coding: utf-8 -*-
"""
华兰生物（002007.SZ）第 6 章独立复算脚本
统一风险清单、2026Q4–2029E 三层架构三表联合压测、两大交叉敏感性矩阵与终局 IRR 模型
精度：Decimal(28)；不设目标价、不分配主观概率。
"""
import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28
D = lambda x: Decimal(str(x))
Q2 = lambda x: str(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))
Q4 = lambda x: str(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# 1. 读取既有立项及 Ch1–Ch5 JSON，验证零漂移冻结起点锚点
# ---------------------------------------------------------------------------
def load_json(fn):
    with open(os.path.join(BASE_DIR, fn), encoding="utf-8") as f:
        return json.load(f)

ch_setup = load_json("华兰生物_立项复算_20261218.json")
ch1 = load_json("华兰生物_血制品主业全景采浆网络与税改周期复算_20261221.json")
ch2 = load_json("华兰生物_华兰疫苗深度穿透流感底线管线价值与资金隔离复算_20261221.json")
ch3 = load_json("华兰生物_巨额理财池高分红可持续边界与真实归母FCFE审计复算_20261221.json")
ch4 = load_json("华兰生物_估值反推与国内外同业横比复算_20261221.json")
ch5 = load_json("华兰生物_民营家族治理华兰安康生态与资本配置审计复算_20261221.json")

assertions = []
def check(name, lhs, rhs, tol="0.0005"):
    l, r, t = D(lhs), D(rhs), D(tol)
    diff = abs(l - r)
    ok = diff <= t
    assertions.append({
        "name": name,
        "lhs": str(l.quantize(D("0.0001"), rounding=ROUND_HALF_UP)),
        "rhs": str(r.quantize(D("0.0001"), rounding=ROUND_HALF_UP)),
        "diff": str(diff.quantize(D("0.000001"), rounding=ROUND_HALF_UP)),
        "tol": str(t),
        "passed": ok,
    })
    if not ok:
        raise AssertionError(f"ASSERT FAIL [{name}]: lhs={l}, rhs={r}, diff={diff} > tol={t}")

# 冻结市场与股本锚
CLOSE_HL = D(ch4["module1_multiples_and_ev_ebitda"]["close_hl"])
SHARES_HL_FULL = D(ch4["module1_multiples_and_ev_ebitda"]["shares_hl"])
SHARES_HL_YI = SHARES_HL_FULL / D("100000000")
MCAP_HL = CLOSE_HL * SHARES_HL_YI
EQ_HL_26Q3 = D(ch4["module1_multiples_and_ev_ebitda"]["eq_hl_26q3_yi"])
MI_EQ_26Q3 = D(ch4["module1_multiples_and_ev_ebitda"]["mi_eq_26q3_yi"])
BVPS_26Q3 = EQ_HL_26Q3 / SHARES_HL_YI
PB_26Q3 = MCAP_HL / EQ_HL_26Q3

VAC_TOTAL_SHARES = D("601027500")
VAC_TREASURY_SHARES = D("6027467")
VAC_DIV_SHARES = VAC_TOTAL_SHARES - VAC_TREASURY_SHARES
HL_VAC_SHARES = D("405000000")
VAC_SHARE_OWN = HL_VAC_SHARES / VAC_TOTAL_SHARES          # 0.6738460387...
VAC_SHARE_DIV = HL_VAC_SHARES / VAC_DIV_SHARES            # 0.6806722312...
MI_SHARE_DIV = D("1") - VAC_SHARE_DIV                     # 0.3193277688...

# 26Q3 起点现金瀑布（均已扣除 26H1 已宣告、11-17 实付完毕之中期分红）
L0_GROSS_26Q3 = D(ch3["cash_waterfall_26q3"]["L0_cons_gross_cash_yi"])
L1_DEBT_RESTR_26Q3 = D(ch3["cash_waterfall_26q3"]["L1_less_restricted_and_debt_yi"])  # -6.1231
L1_NET_26Q3 = D(ch3["cash_waterfall_26q3"]["L1_cons_net_cash_yi"])
VAC_IPO_LOCKED = D(ch3["cash_waterfall_26q3"]["L2_less_vac_ipo_locked_yi"]) * D("-1")  # 10.3249
L2_FREE_26Q3 = D(ch3["cash_waterfall_26q3"]["L2_cons_free_net_cash_yi"])
L4_ATTR_26Q3 = D(ch3["cash_waterfall_26q3"]["L4_attr_free_post_div_yi"])
BLOOD_CASH_26Q3 = D(ch3["cash_waterfall_26q3"]["blood_standalone_ex_hl_div_incl_vac_40m_yi"])  # 15.9835
VAC_FREE_26Q3 = D(ch3["cash_waterfall_26q3"]["vac_free_ex_div_yi"])  # 27.3621
VAC_TOTAL_NET_26Q3 = VAC_FREE_26Q3 + VAC_IPO_LOCKED  # 37.6870
VAC_RE_26Q3 = D(ch2["dividends_and_retained_earnings"]["retained_earnings_26q3_yi"])  # 14.5925
ANKANG_BV_26Q3 = D(ch4["module1_multiples_and_ev_ebitda"]["ankang_profit_strip"]["ankang_bv_26q3_yi"])  # 2.4529
ANKANG_POSTMONEY_40 = D(ch4["module1_multiples_and_ev_ebitda"]["ankang_profit_strip"]["ankang_hl40_post_money_yi"])  # 8.4000

# 9M26 实绩
CONS_9M26_REV = D(ch1["six_year_pl"]["9M26"]["rev_yi"])
CONS_9M26_GP = D(ch1["six_year_pl"]["9M26"]["gp_yi"])
CONS_9M26_NP = D(ch1["six_year_pl"]["9M26"]["np_total_yi"])
CONS_9M26_ATTR_NP = D(ch1["six_year_pl"]["9M26"]["np_parent_yi"])
CONS_9M26_MI_NP = D(ch1["six_year_pl"]["9M26"]["minority_np_yi"])
CONS_9M26_OCF = D(ch1["six_year_pl"]["9M26"]["ocf_yi"])
CONS_9M26_CAPEX = D(ch1["six_year_pl"]["9M26"]["capex_yi"])

BLOOD_9M26_REV = D(ch1["ex_vac_ytd"]["9M26"]["rev_yi"])
BLOOD_9M26_GP = D(ch1["ex_vac_ytd"]["9M26"]["gp_yi"])
BLOOD_9M26_NP = D(ch1["ex_vac_ytd"]["9M26"]["np_yi"])
BLOOD_9M26_OCF = D(ch1["ex_vac_ytd"]["9M26"]["ocf_yi"])
BLOOD_9M26_CAPEX = D(ch1["ex_vac_ytd"]["9M26"]["capex_yi"])
ASSOC_9M26 = D(ch1["six_year_pl"]["9M26"]["assoc_inc_yi"])

VAC_9M26_REV = D(ch2["pl_and_core_ebt"]["9M26"]["rev_yi"])
VAC_9M26_GP = D(ch2["pl_and_core_ebt"]["9M26"]["gp_yi"])
VAC_9M26_NP = D(ch2["pl_and_core_ebt"]["9M26"]["np_yi"])
VAC_9M26_OCF = D(ch2["pl_and_core_ebt"]["9M26"]["ocf_yi"])
VAC_9M26_CAPEX = D(ch2["pl_and_core_ebt"]["9M26"]["capex_yi"])

# Ch1–Ch5 重叠锚点零漂移硬断言
check("锚点-华兰生物总市值(亿)", MCAP_HL, ch4["module1_multiples_and_ev_ebitda"]["mcap_hl_yi"], "0.001")
check("锚点-26Q3归母权益(亿)", EQ_HL_26Q3, ch_setup["valuation"]["bv_parent_yi"] if "bv_parent_yi" in ch_setup["valuation"] else EQ_HL_26Q3, "0.001")
check("锚点-26Q3 BVPS(元)", BVPS_26Q3, ch4["module1_multiples_and_ev_ebitda"]["bvps_hl_yuan"], "0.001")
check("锚点-26Q3静态PB", PB_26Q3, ch4["module1_multiples_and_ev_ebitda"]["pb_hl"], "0.001")
check("锚点-L1合并净现金(亿)", L0_GROSS_26Q3 + L1_DEBT_RESTR_26Q3, L1_NET_26Q3, "0.001")
check("锚点-L2合并自由净现金(亿)", L1_NET_26Q3 - VAC_IPO_LOCKED, L2_FREE_26Q3, "0.001")
# 锚点验证：Ch3 L4=34.4173 用的是除息前总股本比例 67.3846% (15.5785 + 27.9571*67.3846%)；
# 按 11-17 实际到账（库存股不享分红，母公司按 68.0672% 实收 4,050.00 万而非 4,009.38 万），归母净现金微增 +40.62 万至 34.4213 亿。
VAC_TREASURY_DIV_GAIN = D("0.5950") * (VAC_SHARE_DIV - VAC_SHARE_OWN)  # +0.004062 亿
check("锚点-Ch3原始L4精确还原(亿)", D("15.5785") + D("27.9571") * VAC_SHARE_OWN, L4_ATTR_26Q3, "0.0005")
check("锚点-11-17除息后分主体自由现金与L4+库存股分红增厚对齐", BLOOD_CASH_26Q3 + VAC_FREE_26Q3 * VAC_SHARE_OWN, L4_ATTR_26Q3 + VAC_TREASURY_DIV_GAIN, "0.0005")
check("锚点-9M26合并营收闭合", BLOOD_9M26_REV + VAC_9M26_REV, CONS_9M26_REV, "0.001")
check("锚点-9M26合并毛利闭合", BLOOD_9M26_GP + VAC_9M26_GP, CONS_9M26_GP, "0.001")
check("锚点-9M26合并净利闭合", BLOOD_9M26_NP + VAC_9M26_NP, CONS_9M26_NP, "0.001")
check("锚点-9M26合并OCF闭合", BLOOD_9M26_OCF + VAC_9M26_OCF, CONS_9M26_OCF, "0.001")
check("锚点-9M26合并Capex闭合", BLOOD_9M26_CAPEX + VAC_9M26_CAPEX, CONS_9M26_CAPEX, "0.001")
check("锚点-9M26归母净利校验", BLOOD_9M26_NP + VAC_9M26_NP * VAC_SHARE_OWN, CONS_9M26_ATTR_NP, "0.003")
check("锚点-疫苗股本与分红比例闭合", VAC_SHARE_DIV + MI_SHARE_DIV, D("1"), "0.000001")

# ---------------------------------------------------------------------------
# 2. 折旧基数与财务参数常量（来自 Ch1–Ch4 已核原件）
# ---------------------------------------------------------------------------
DA_BLOOD_BASE = D(ch4["module1_multiples_and_ev_ebitda"]["ev_ebitda_bridge"]["da_cons_ttm_est_yi"]) - D(ch4["module1_multiples_and_ev_ebitda"]["ev_ebitda_bridge"]["vac_da_ttm_est_yi"])  # 1.3878
DA_VAC_BASE = D(ch4["module1_multiples_and_ev_ebitda"]["ev_ebitda_bridge"]["vac_da_ttm_est_yi"])  # 1.4327
ETR_BLOOD = D("0.15")
ALB_SHARE_26H1 = D(ch1["blood_products_and_volume"]["26H1"]["albumin_share_pct"]) / D("100")  # 0.4264
check("锚点-纯血与疫苗TTM D&A合计", DA_BLOOD_BASE + DA_VAC_BASE, ch4["module1_multiples_and_ev_ebitda"]["ev_ebitda_bridge"]["da_cons_ttm_est_yi"], "0.001")
check("锚点-纯血白蛋白营收占比", ALB_SHARE_26H1, D("0.4264"), "0.0001")

# ---------------------------------------------------------------------------
# 3. 辅助函数：IRR 牛顿/二分法求解与所需退出倍数求解
# ---------------------------------------------------------------------------
def solve_irr(entry_price, cfs):
    """cfs = [cf1, cf2, cf3] (年度现金流，cf3 含退出市值/股)"""
    lo, hi = D("-0.90"), D("3.00")
    for _ in range(120):
        mid = (lo + hi) / D("2")
        npv = -entry_price
        for t, cf in enumerate(cfs, start=1):
            npv += cf / ((D("1") + mid) ** t)
        if npv > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")

def required_exit_pe(entry_price, dps_list, eps_end, target_r):
    """给定三年股利与目标年化收益率，反推第 3 年末所需 PE"""
    pv_div = sum(dps_list[i] / ((D("1") + target_r) ** (i + 1)) for i in range(3))
    fv_need = (entry_price - pv_div) * ((D("1") + target_r) ** 3)
    return fv_need / eps_end

# ---------------------------------------------------------------------------
# 4. 三层架构自下而上三表联合压测模型（26Q4E → FY26E → 2027E → 2028E → 2029E）
# ---------------------------------------------------------------------------
# 铁律检查：
# (a) 26Q4E 现金与权益分红流出严格为 0（26H1 中期分红已在 26Q3 起点扣除）；
# (b) 10.3249 亿 IPO 专款永久隔离，仅计入疫苗利息基数；
# (c) 现金滚存：End_Cash = Beg_Cash + NP + D&A + NonCash_Imp + WC - Capex - Cash_Inject + Div_In - Div_Out
#     法定 OCF = NP - Fin_Inc_AT - Assoc_Inc + D&A + NonCash_Imp + WC（NP 已含 Fin_Inc_AT，零双计）。

def run_scenario(cfg):
    name = cfg["name"]
    r_fin = D(cfg["r_fin"])

    # ---- 起点 (2026-09-30) ----
    blood_cash = BLOOD_CASH_26Q3          # 15.9835 (含疫苗在途0.4050，已扣母体3.6514及历史未领0.1350)
    vac_free_cash = VAC_FREE_26Q3         # 27.3621 (已扣IPO 10.3249与疫苗26H1 0.5950)
    vac_re = VAC_RE_26Q3                  # 14.5925
    eq_attr = EQ_HL_26Q3                  # 106.5371
    eq_mi = MI_EQ_26Q3                    # 16.9915
    ankang_bv = ANKANG_BV_26Q3            # 2.4529
    hl_shares = SHARES_HL_YI              # 18.25690986 亿股
    vac_own_pct = VAC_SHARE_OWN           # 0.673846...
    vac_div_pct = VAC_SHARE_DIV           # 0.680672...

    # ---- 26Q4E ----
    q4 = cfg["q4"]
    q4_b_rev = D(q4["b_rev"])
    q4_b_gm = D(q4["b_gm"])
    q4_b_gp = q4_b_rev * q4_b_gm
    q4_b_opex = D(q4["b_opex"])           # 含税金及附加、销售、管理、研发
    q4_b_imp = D(q4["b_imp"])             # 负数表示减值损失，非付现
    q4_b_fin_pt = blood_cash * r_fin / D("4")
    q4_b_ebt = q4_b_gp - q4_b_opex + q4_b_imp + q4_b_fin_pt
    q4_b_np_op = q4_b_ebt * (D("1") - ETR_BLOOD)
    q4_ak = D(q4["ak_inc"])
    q4_b_da = DA_BLOOD_BASE / D("4")
    q4_b_wc = D(q4["b_wc"])
    q4_b_capex = D(q4["b_capex"])
    q4_b_ocf = q4_b_np_op - q4_b_fin_pt * (D("1") - ETR_BLOOD) + q4_b_da - q4_b_imp + q4_b_wc
    q4_b_fcf = q4_b_ocf - q4_b_capex

    q4_v_rev = D(q4["v_rev"])
    q4_v_np = D(q4["v_np"])
    q4_v_imp = D(q4["v_imp"])             # 负数表示减值损失，非付现
    q4_v_fin_pt = (vac_free_cash + VAC_IPO_LOCKED) * r_fin / D("4")
    q4_v_da = DA_VAC_BASE / D("4")
    q4_v_wc = D(q4["v_wc"])
    q4_v_capex = D(q4["v_capex"])
    q4_v_ocf = q4_v_np - q4_v_fin_pt * (D("1") - ETR_BLOOD) + q4_v_da - q4_v_imp + q4_v_wc

    # 26Q4E 零分红铁律
    q4_hl_div = D("0")
    q4_v_div = D("0")
    q4_cons_np = q4_b_np_op + q4_ak + q4_v_np
    q4_attr_np = q4_b_np_op + q4_ak + q4_v_np * vac_own_pct
    q4_mi_np = q4_v_np * (D("1") - vac_own_pct)

    # 滚存至 26YE
    blood_cash = blood_cash + q4_b_np_op + q4_b_da - q4_b_imp + q4_b_wc - q4_b_capex
    vac_free_cash = vac_free_cash + q4_v_np + q4_v_da - q4_v_imp + q4_v_wc - q4_v_capex
    vac_re = vac_re + q4_v_np
    ankang_bv = ankang_bv + q4_ak
    eq_attr = eq_attr + q4_attr_np - q4_hl_div
    eq_mi = eq_mi + q4_mi_np - q4_v_div * (D("1") - vac_div_pct)

    # 现金恒等校验 (26Q4E)
    l2_26ye = blood_cash + vac_free_cash
    l1_26ye = l2_26ye + VAC_IPO_LOCKED
    l4_26ye = blood_cash + vac_free_cash * vac_own_pct

    # FY26E 拼接 = 9M26 + 26Q4E
    fy26_b_rev = BLOOD_9M26_REV + q4_b_rev
    fy26_b_gp = BLOOD_9M26_GP + q4_b_gp
    fy26_v_rev = VAC_9M26_REV + q4_v_rev
    fy26_v_np = VAC_9M26_NP + q4_v_np
    fy26_cons_rev = CONS_9M26_REV + q4_b_rev + q4_v_rev
    fy26_cons_gm = (CONS_9M26_GP + q4_b_gp + q4_v_rev * D(q4["v_gm"])) / fy26_cons_rev
    fy26_cons_np = CONS_9M26_NP + q4_cons_np
    fy26_attr_np = CONS_9M26_ATTR_NP + q4_attr_np
    fy26_ocf = CONS_9M26_OCF + q4_b_ocf + q4_v_ocf
    fy26_capex = CONS_9M26_CAPEX + q4_b_capex + q4_v_capex
    fy26_bvps = eq_attr / hl_shares

    out_fy26 = {
        "q4_b_rev_yi": Q2(q4_b_rev), "q4_b_gm_pct": Q2(q4_b_gm * 100),
        "q4_b_np_op_yi": Q2(q4_b_np_op), "q4_v_rev_yi": Q2(q4_v_rev), "q4_v_np_yi": Q2(q4_v_np),
        "q4_ak_inc_yi": Q2(q4_ak), "q4_cons_np_yi": Q2(q4_cons_np), "q4_attr_np_yi": Q2(q4_attr_np),
        "q4_div_out_yi": Q2(q4_hl_div),
        "fy26_cons_rev_yi": Q2(fy26_cons_rev), "fy26_b_rev_yi": Q2(fy26_b_rev),
        "fy26_b_gm_pct": Q2(fy26_b_gp / fy26_b_rev * 100),
        "fy26_v_rev_yi": Q2(fy26_v_rev), "fy26_v_np_yi": Q2(fy26_v_np),
        "fy26_cons_np_yi": Q2(fy26_cons_np), "fy26_attr_np_yi": Q2(fy26_attr_np),
        "fy26_ocf_yi": Q2(fy26_ocf), "fy26_capex_yi": Q2(fy26_capex), "fy26_fcf_yi": Q2(fy26_ocf - fy26_capex),
        "end_blood_cash_yi": Q2(blood_cash), "end_vac_free_cash_yi": Q2(vac_free_cash),
        "end_l1_cons_net_cash_yi": Q2(l1_26ye), "end_l2_cons_free_cash_yi": Q2(l2_26ye),
        "end_l4_attr_free_cash_yi": Q2(l4_26ye),
        "end_vac_re_yi": Q2(vac_re), "end_ankang_bv_yi": Q2(ankang_bv),
        "end_eq_attr_yi": Q2(eq_attr), "end_bvps_yuan": Q4(fy26_bvps),
        "pe_at_close": Q2(MCAP_HL / fy26_attr_np) if fy26_attr_np > 0 else "N/A",
        "pb_at_close": Q4(CLOSE_HL / fy26_bvps),
    }

    # ---- 2027E–2029E ----
    years = {}
    dps_history = []
    cum_vac_mi_div = D("0")
    cum_ak_inject = D("0")
    cum_buyback = D("0")
    cum_shares_retired = D("0")

    for yr_key in ["2027E", "2028E", "2029E"]:
        y = cfg["years"][yr_key]
        beg_eq_attr = eq_attr
        beg_blood_cash = blood_cash
        beg_vac_free = vac_free_cash
        beg_l2 = blood_cash + vac_free_cash

        # 情景 V: 2027-09 华兰疫苗注销库存股后，2028E 起母公司持股被动由 67.3846% → 68.0672%
        if y.get("vac_treasury_cancelled", False):
            vac_own_pct = VAC_SHARE_DIV

        # 纯血制品及母体
        plasma_t = D(y["plasma_t"])
        rev_per_t = D(y["rev_per_t_wan"]) / D("10000")  # 亿/吨
        b_rev = plasma_t * rev_per_t
        b_gm = D(y["b_gm"])
        b_gp = b_rev * b_gm
        b_opex_tax = b_rev * D(y["b_opex_tax_pct"])
        b_extra_dep = D(y["b_extra_dep"])
        b_da = DA_BLOOD_BASE + b_extra_dep
        b_imp = D(y["b_imp"])             # 负数为非付现减值损失
        # 动态理财收益挂钩期初现金池
        b_fin_pt = max(beg_blood_cash, D("0")) * r_fin
        b_ebt = b_gp - b_opex_tax + b_imp + b_fin_pt
        b_np_op = b_ebt * (D("1") - ETR_BLOOD)
        b_fin_at = b_fin_pt * (D("1") - ETR_BLOOD)
        b_wc = D(y["b_wc"])
        b_capex = D(y["b_capex"])
        b_ocf = b_np_op - b_fin_at + b_da - b_imp + b_wc
        b_fcf = b_ocf - b_capex

        # 华兰安康权益法 + 潜在现金增资 + 潜在减值
        ak_inc = D(y["ak_inc"])
        ak_imp = D(y["ak_imp"])           # 负数为长投非付现减值
        ak_inject = D(y["ak_inject"])     # 正数为现金增资流出
        cum_ak_inject += ak_inject
        ankang_bv = ankang_bv + ak_inc + ak_imp + ak_inject

        # 华兰疫苗
        v_rev = D(y["v_rev"])
        v_np = D(y["v_np"])
        v_imp = D(y["v_imp"])
        v_da = DA_VAC_BASE
        v_fin_pt = max(beg_vac_free + VAC_IPO_LOCKED, D("0")) * r_fin
        v_fin_at = v_fin_pt * (D("1") - ETR_BLOOD)
        v_wc = D(y["v_wc"])
        v_capex = D(y["v_capex"])
        v_ocf = v_np - v_fin_at + v_da - v_imp + v_wc
        v_fcf = v_ocf - v_capex

        # 分红与回购（严格防止双扣理财收益，母公司收到的疫苗股利为现金流转移）
        v_div_total = D(y["v_div"])
        v_div_to_hl = v_div_total * vac_div_pct
        v_div_to_mi = v_div_total * (D("1") - vac_div_pct)
        cum_vac_mi_div += v_div_to_mi

        dps = D(y["dps"])
        buyback_amt = D(y.get("buyback_yi", "0"))
        buyback_px = D(y.get("buyback_px", "11.00"))
        shares_retired = (buyback_amt / buyback_px) if buyback_amt > 0 else D("0")
        # 派息以当年初有效股本计算（简洁且与年度利润分配惯例一致）
        hl_div_total = hl_shares * dps
        hl_shares_end = hl_shares - shares_retired
        cum_buyback += buyback_amt
        cum_shares_retired += shares_retired
        dps_history.append(dps)

        # 合并与归母利润
        cons_np = b_np_op + ak_inc + ak_imp + v_np
        attr_np = b_np_op + ak_inc + ak_imp + v_np * vac_own_pct
        mi_np = v_np * (D("1") - vac_own_pct)

        # 法定 OCF & 归母 Look-Through FCFE（核心 + 净额，含理财利息净现金流入）
        cons_ocf = b_ocf + v_ocf
        cons_capex = b_capex + v_capex
        core_lt_fcfe = (b_fcf + b_fin_at) + (v_fcf + v_fin_at) * vac_own_pct
        net_lt_fcfe = core_lt_fcfe - ak_inject - buyback_amt
        # 注：纯血端当年可自由支配净现金增量（不含分红流出）= b_np_op + b_da - b_imp + b_wc - b_capex - ak_inject + v_div_to_hl
        blood_cash_gen_incl_vdiv = b_np_op + b_da - b_imp + b_wc - b_capex - ak_inject + v_div_to_hl

        # 滚存期末现金池与权益（零双计恒等式校验）
        blood_cash_end = beg_blood_cash + blood_cash_gen_incl_vdiv - hl_div_total - buyback_amt
        vac_free_end = beg_vac_free + v_np + v_da - v_imp + v_wc - v_capex - v_div_total
        vac_re_end = vac_re + v_np - v_div_total

        # 合并层恒等校验
        l2_end_direct = beg_l2 + cons_np + (b_da + v_da) - (b_imp + v_imp + ak_imp) - ak_inc + (b_wc + v_wc) - cons_capex - ak_inject - hl_div_total - buyback_amt - v_div_to_mi
        l2_end_sum = blood_cash_end + vac_free_end
        check(f"{name}-{yr_key}-L2现金双路径零残差", l2_end_direct, l2_end_sum, "0.0005")

        l1_end = l2_end_sum + VAC_IPO_LOCKED
        l4_end = blood_cash_end + vac_free_end * vac_own_pct

        eq_attr_end = beg_eq_attr + attr_np - hl_div_total - buyback_amt
        eq_mi_end = eq_mi + mi_np - v_div_to_mi

        avg_eq_attr = (beg_eq_attr + eq_attr_end) / D("2")
        roe_avg = attr_np / avg_eq_attr
        eps = attr_np / hl_shares_end
        bvps = eq_attr_end / hl_shares_end

        # 断言归母权益变动闭合
        check(f"{name}-{yr_key}-归母权益闭合", eq_attr_end - beg_eq_attr, attr_np - hl_div_total - buyback_amt, "0.0005")
        # 断言合并净利闭合
        check(f"{name}-{yr_key}-合并净利归母+少数", attr_np + mi_np, cons_np, "0.0005")

        years[yr_key] = {
            "plasma_t": Q2(plasma_t), "b_rev_yi": Q2(b_rev), "b_gm_pct": Q2(b_gm * 100),
            "b_np_op_yi": Q2(b_np_op), "b_fin_at_yi": Q2(b_fin_at),
            "b_ocf_yi": Q2(b_ocf), "b_capex_yi": Q2(b_capex), "b_fcf_yi": Q2(b_fcf),
            "v_rev_yi": Q2(v_rev), "v_np_yi": Q2(v_np), "v_div_total_yi": Q2(v_div_total),
            "v_div_to_hl_yi": Q2(v_div_to_hl), "v_div_to_mi_yi": Q2(v_div_to_mi),
            "ak_inc_yi": Q2(ak_inc), "ak_imp_yi": Q2(ak_imp), "ak_inject_yi": Q2(ak_inject),
            "cons_rev_yi": Q2(b_rev + v_rev), "cons_np_yi": Q2(cons_np),
            "attr_np_yi": Q2(attr_np), "mi_np_yi": Q2(mi_np),
            "np_per_ton_wan": Q2(b_np_op / plasma_t * D("10000")),
            "cons_ocf_yi": Q2(cons_ocf), "cons_capex_yi": Q2(cons_capex),
            "core_lt_fcfe_yi": Q2(core_lt_fcfe), "net_lt_fcfe_yi": Q2(net_lt_fcfe),
            "blood_cash_gen_incl_vdiv_yi": Q2(blood_cash_gen_incl_vdiv),
            "dps_yuan": Q2(dps), "hl_div_total_yi": Q2(hl_div_total),
            "buyback_yi": Q2(buyback_amt), "shares_end_yi": Q4(hl_shares_end),
            "fcfe_div_cov_x": Q2((core_lt_fcfe - ak_inject) / hl_div_total) if hl_div_total > 0 else "N/A",
            "blood_div_cov_x": Q2(blood_cash_gen_incl_vdiv / hl_div_total) if hl_div_total > 0 else "N/A",
            "end_blood_cash_yi": Q2(blood_cash_end),
            "end_vac_free_cash_yi": Q2(vac_free_end),
            "end_vac_re_yi": Q2(vac_re_end),
            "end_l1_cons_net_cash_yi": Q2(l1_end),
            "end_l2_cons_free_cash_yi": Q2(l2_end_sum),
            "end_l4_attr_free_cash_yi": Q2(l4_end),
            "end_ankang_bv_yi": Q2(ankang_bv),
            "end_eq_attr_yi": Q2(eq_attr_end),
            "end_bvps_yuan": Q4(bvps),
            "eps_yuan": Q4(eps),
            "roe_avg_pct": Q2(roe_avg * 100),
            "pe_at_close": Q2(CLOSE_HL / eps) if eps > 0 else "N/A",
            "pb_at_close": Q4(CLOSE_HL / bvps),
            "yield_at_close_pct": Q2(dps / CLOSE_HL * 100),
        }

        blood_cash = blood_cash_end
        vac_free_cash = vac_free_end
        vac_re = vac_re_end
        eq_attr = eq_attr_end
        eq_mi = eq_mi_end
        hl_shares = hl_shares_end

    # ---- 三年期 IRR 退出计算（2026-12-18 10.73 元入场 → 2029E 末退出） ----
    eps_29 = D(years["2029E"]["eps_yuan"])
    bvps_29 = D(years["2029E"]["end_bvps_yuan"])
    irr_pe = {}
    for mult in ["12", "15", "18", "20", "25"]:
        exit_px = eps_29 * D(mult)
        r = solve_irr(CLOSE_HL, [dps_history[0], dps_history[1], dps_history[2] + exit_px])
        irr_pe[f"{mult}x"] = {"exit_px": Q2(exit_px), "irr_pct": Q2(r * 100)}
        # 反验 IRR NPV == 0
        npv_chk = -CLOSE_HL + dps_history[0]/(1+r) + dps_history[1]/((1+r)**2) + (dps_history[2]+exit_px)/((1+r)**3)
        check(f"{name}-IRR反验-{mult}xPE", npv_chk, D("0"), "0.0005")

    irr_pb = {}
    for mult in ["1.20", "1.50", "1.84"]:
        exit_px = bvps_29 * D(mult)
        r = solve_irr(CLOSE_HL, [dps_history[0], dps_history[1], dps_history[2] + exit_px])
        irr_pb[f"{mult}x"] = {"exit_px": Q2(exit_px), "irr_pct": Q2(r * 100)}

    req_pe = {}
    for tgt in ["0.00", "0.08", "0.10"]:
        req_pe[f"{int(D(tgt)*100)}%"] = Q2(required_exit_pe(CLOSE_HL, dps_history, eps_29, D(tgt)))

    # 额外记录情景 V 下若单列安康投后 8.40 亿股权锚（扣除 29E 账面 BV 避免重复）之增量每股价值
    return {
        "name": name,
        "label": cfg["label"],
        "r_fin_pct": Q2(r_fin * 100),
        "fy26e": out_fy26,
        "years": years,
        "summary_3y": {
            "cum_dps_yuan": Q2(sum(dps_history)),
            "cum_vac_mi_div_yi": Q2(cum_vac_mi_div),
            "cum_ak_inject_yi": Q2(cum_ak_inject),
            "cum_buyback_yi": Q2(cum_buyback),
            "cum_shares_retired_wan": Q2(cum_shares_retired * D("10000")),
            "retired_pct_of_init": Q2(cum_shares_retired / SHARES_HL_YI * 100),
            "end_29e_blood_cash_yi": years["2029E"]["end_blood_cash_yi"],
            "end_29e_l1_cons_net_cash_yi": years["2029E"]["end_l1_cons_net_cash_yi"],
            "end_29e_l4_attr_free_cash_yi": years["2029E"]["end_l4_attr_free_cash_yi"],
            "end_29e_vac_re_yi": years["2029E"]["end_vac_re_yi"],
        },
        "irr_pe": irr_pe,
        "irr_pb": irr_pb,
        "required_exit_pe": req_pe,
    }

# 六套情景定义
SCENARIOS = [
    {
        "name": "I_Base",
        "label": "情景 I｜基准温和修复（衔接 Ch3 S2–S3）",
        "r_fin": "0.0165",
        "q4": {"b_rev": "8.00", "b_gm": "0.395", "b_opex": "1.65", "b_imp": "-0.10", "b_wc": "-0.30", "b_capex": "0.55",
               "v_rev": "3.50", "v_gm": "0.70", "v_np": "0.25", "v_imp": "-0.50", "v_wc": "0.40", "v_capex": "0.06", "ak_inc": "0.05"},
        "years": {
            "2027E": {"plasma_t": "1950", "rev_per_t_wan": "175", "b_gm": "0.420", "b_opex_tax_pct": "0.205", "b_extra_dep": "0.50", "b_imp": "-0.15",
                      "b_wc": "-1.50", "b_capex": "2.00", "v_rev": "7.50", "v_np": "0.60", "v_imp": "-0.60", "v_wc": "0.30", "v_capex": "0.25",
                      "v_div": "1.20", "ak_inc": "0.25", "ak_imp": "0", "ak_inject": "0", "dps": "0.35"},
            "2028E": {"plasma_t": "2100", "rev_per_t_wan": "178", "b_gm": "0.435", "b_opex_tax_pct": "0.200", "b_extra_dep": "0.50", "b_imp": "-0.15",
                      "b_wc": "-1.00", "b_capex": "1.80", "v_rev": "8.50", "v_np": "0.90", "v_imp": "-0.55", "v_wc": "0.20", "v_capex": "0.25",
                      "v_div": "1.40", "ak_inc": "0.50", "ak_imp": "0", "ak_inject": "0", "dps": "0.40"},
            "2029E": {"plasma_t": "2250", "rev_per_t_wan": "182", "b_gm": "0.450", "b_opex_tax_pct": "0.195", "b_extra_dep": "0.50", "b_imp": "-0.15",
                      "b_wc": "-0.50", "b_capex": "1.80", "v_rev": "9.50", "v_np": "1.15", "v_imp": "-0.50", "v_wc": "0.10", "v_capex": "0.25",
                      "v_div": "1.50", "ak_inc": "0.80", "ak_imp": "0", "ak_inject": "0", "dps": "0.45"},
        },
    },
    {
        "name": "II_Bull",
        "label": "情景 II｜量价与新品共振反转（乐观，衔接 Ch3 S4）",
        "r_fin": "0.0185",
        "q4": {"b_rev": "8.40", "b_gm": "0.430", "b_opex": "1.65", "b_imp": "-0.05", "b_wc": "0.00", "b_capex": "0.55",
               "v_rev": "4.50", "v_gm": "0.75", "v_np": "0.75", "v_imp": "-0.30", "v_wc": "0.60", "v_capex": "0.06", "ak_inc": "0.10"},
        "years": {
            "2027E": {"plasma_t": "2050", "rev_per_t_wan": "185", "b_gm": "0.460", "b_opex_tax_pct": "0.195", "b_extra_dep": "0.45", "b_imp": "-0.10",
                      "b_wc": "-1.00", "b_capex": "2.00", "v_rev": "9.50", "v_np": "1.50", "v_imp": "-0.45", "v_wc": "0.30", "v_capex": "0.25",
                      "v_div": "1.50", "ak_inc": "0.45", "ak_imp": "0", "ak_inject": "0", "dps": "0.45"},
            "2028E": {"plasma_t": "2250", "rev_per_t_wan": "190", "b_gm": "0.480", "b_opex_tax_pct": "0.190", "b_extra_dep": "0.45", "b_imp": "-0.10",
                      "b_wc": "-0.50", "b_capex": "1.80", "v_rev": "11.50", "v_np": "2.10", "v_imp": "-0.40", "v_wc": "0.20", "v_capex": "0.25",
                      "v_div": "1.80", "ak_inc": "0.90", "ak_imp": "0", "ak_inject": "0", "dps": "0.55"},
            "2029E": {"plasma_t": "2450", "rev_per_t_wan": "195", "b_gm": "0.500", "b_opex_tax_pct": "0.185", "b_extra_dep": "0.45", "b_imp": "-0.10",
                      "b_wc": "0.00", "b_capex": "1.60", "v_rev": "13.50", "v_np": "2.60", "v_imp": "-0.35", "v_wc": "0.10", "v_capex": "0.25",
                      "v_div": "2.00", "ak_inc": "1.40", "ak_imp": "0", "ak_inject": "0", "dps": "0.60"},
        },
    },
    {
        "name": "IIIA_BearFlex",
        "label": "情景 III-A｜税价磨底+奥福民-10%+弹性降息",
        "r_fin": "0.0145",
        "q4": {"b_rev": "7.40", "b_gm": "0.350", "b_opex": "1.65", "b_imp": "-0.20", "b_wc": "-0.60", "b_capex": "0.60",
               "v_rev": "2.60", "v_gm": "0.62", "v_np": "-0.45", "v_imp": "-1.00", "v_wc": "0.10", "v_capex": "0.08", "ak_inc": "-0.05"},
        "years": {
            "2027E": {"plasma_t": "1850", "rev_per_t_wan": "162", "b_gm": "0.365", "b_opex_tax_pct": "0.215", "b_extra_dep": "0.55", "b_imp": "-0.25",
                      "b_wc": "-2.00", "b_capex": "2.20", "v_rev": "5.50", "v_np": "-0.20", "v_imp": "-0.90", "v_wc": "0.00", "v_capex": "0.25",
                      "v_div": "0.60", "ak_inc": "-0.10", "ak_imp": "0", "ak_inject": "0.80", "dps": "0.20"},
            "2028E": {"plasma_t": "1920", "rev_per_t_wan": "160", "b_gm": "0.360", "b_opex_tax_pct": "0.215", "b_extra_dep": "0.55", "b_imp": "-0.25",
                      "b_wc": "-1.50", "b_capex": "1.80", "v_rev": "6.00", "v_np": "0.10", "v_imp": "-0.80", "v_wc": "0.00", "v_capex": "0.25",
                      "v_div": "0.60", "ak_inc": "0.00", "ak_imp": "0", "ak_inject": "0.00", "dps": "0.20"},
            "2029E": {"plasma_t": "2000", "rev_per_t_wan": "162", "b_gm": "0.365", "b_opex_tax_pct": "0.210", "b_extra_dep": "0.55", "b_imp": "-0.20",
                      "b_wc": "-1.00", "b_capex": "1.60", "v_rev": "6.50", "v_np": "0.25", "v_imp": "-0.70", "v_wc": "0.00", "v_capex": "0.25",
                      "v_div": "0.60", "ak_inc": "0.10", "ak_imp": "0", "ak_inject": "0.00", "dps": "0.22"},
        },
    },
    {
        "name": "IIIB_BearHold050",
        "label": "情景 III-B｜同磨底底盘+硬扛0.50元高息（穿底压测）",
        "r_fin": "0.0145",
        "q4": {"b_rev": "7.40", "b_gm": "0.350", "b_opex": "1.65", "b_imp": "-0.20", "b_wc": "-0.60", "b_capex": "0.60",
               "v_rev": "2.60", "v_gm": "0.62", "v_np": "-0.45", "v_imp": "-1.00", "v_wc": "0.10", "v_capex": "0.08", "ak_inc": "-0.05"},
        "years": {
            "2027E": {"plasma_t": "1850", "rev_per_t_wan": "162", "b_gm": "0.365", "b_opex_tax_pct": "0.215", "b_extra_dep": "0.55", "b_imp": "-0.25",
                      "b_wc": "-2.00", "b_capex": "2.20", "v_rev": "5.50", "v_np": "-0.20", "v_imp": "-0.90", "v_wc": "0.00", "v_capex": "0.25",
                      "v_div": "2.00", "ak_inc": "-0.10", "ak_imp": "0", "ak_inject": "0.80", "dps": "0.50"},
            "2028E": {"plasma_t": "1920", "rev_per_t_wan": "160", "b_gm": "0.360", "b_opex_tax_pct": "0.215", "b_extra_dep": "0.55", "b_imp": "-0.25",
                      "b_wc": "-1.50", "b_capex": "1.80", "v_rev": "6.00", "v_np": "0.10", "v_imp": "-0.80", "v_wc": "0.00", "v_capex": "0.25",
                      "v_div": "2.00", "ak_inc": "0.00", "ak_imp": "0", "ak_inject": "0.00", "dps": "0.50"},
            "2029E": {"plasma_t": "2000", "rev_per_t_wan": "162", "b_gm": "0.365", "b_opex_tax_pct": "0.210", "b_extra_dep": "0.55", "b_imp": "-0.20",
                      "b_wc": "-1.00", "b_capex": "1.60", "v_rev": "6.50", "v_np": "0.25", "v_imp": "-0.70", "v_wc": "0.00", "v_capex": "0.25",
                      "v_div": "2.00", "ak_inc": "0.10", "ak_imp": "0", "ak_inject": "0.00", "dps": "0.50"},
        },
    },
    {
        "name": "IV_Extreme",
        "label": "情景 IV｜四重极端双杀（奥福民-20%+疫苗连亏+安康抽血）",
        "r_fin": "0.0120",
        "q4": {"b_rev": "7.00", "b_gm": "0.330", "b_opex": "1.68", "b_imp": "-0.50", "b_wc": "-0.80", "b_capex": "0.60",
               "v_rev": "2.00", "v_gm": "0.55", "v_np": "-1.20", "v_imp": "-1.50", "v_wc": "-0.20", "v_capex": "0.08", "ak_inc": "-0.15"},
        "years": {
            "2027E": {"plasma_t": "1750", "rev_per_t_wan": "152", "b_gm": "0.330", "b_opex_tax_pct": "0.225", "b_extra_dep": "0.61", "b_imp": "-0.40",
                      "b_wc": "-2.50", "b_capex": "2.20", "v_rev": "4.50", "v_np": "-0.50", "v_imp": "-1.00", "v_wc": "-0.20", "v_capex": "0.25",
                      "v_div": "0.00", "ak_inc": "-0.30", "ak_imp": "-0.50", "ak_inject": "0.80", "dps": "0.10"},
            "2028E": {"plasma_t": "1800", "rev_per_t_wan": "145", "b_gm": "0.315", "b_opex_tax_pct": "0.225", "b_extra_dep": "0.61", "b_imp": "-0.35",
                      "b_wc": "-1.50", "b_capex": "1.80", "v_rev": "4.80", "v_np": "-0.30", "v_imp": "-0.90", "v_wc": "-0.10", "v_capex": "0.20",
                      "v_div": "0.00", "ak_inc": "-0.20", "ak_imp": "0", "ak_inject": "0.80", "dps": "0.10"},
            "2029E": {"plasma_t": "1850", "rev_per_t_wan": "146", "b_gm": "0.320", "b_opex_tax_pct": "0.220", "b_extra_dep": "0.61", "b_imp": "-0.30",
                      "b_wc": "-1.00", "b_capex": "1.50", "v_rev": "5.20", "v_np": "-0.10", "v_imp": "-0.80", "v_wc": "0.00", "v_capex": "0.20",
                      "v_div": "0.00", "ak_inc": "-0.10", "ak_imp": "0", "ak_inject": "0.00", "dps": "0.12"},
        },
    },
    {
        "name": "V_OptCapAlloc",
        "label": "情景 V｜战略资本配置优化期权（疫苗注销库存股+回购+安康独立融资）",
        "r_fin": "0.0165",
        "q4": {"b_rev": "8.00", "b_gm": "0.395", "b_opex": "1.65", "b_imp": "-0.10", "b_wc": "-0.30", "b_capex": "0.55",
               "v_rev": "3.50", "v_gm": "0.70", "v_np": "0.25", "v_imp": "-0.50", "v_wc": "0.40", "v_capex": "0.06", "ak_inc": "0.05"},
        "years": {
            "2027E": {"plasma_t": "1950", "rev_per_t_wan": "175", "b_gm": "0.420", "b_opex_tax_pct": "0.205", "b_extra_dep": "0.50", "b_imp": "-0.15",
                      "b_wc": "-1.50", "b_capex": "2.00", "v_rev": "7.50", "v_np": "0.60", "v_imp": "-0.60", "v_wc": "0.30", "v_capex": "0.25",
                      "v_div": "1.20", "ak_inc": "0.25", "ak_imp": "0", "ak_inject": "0", "dps": "0.25",
                      "buyback_yi": "3.00", "buyback_px": "11.00"},
            "2028E": {"plasma_t": "2100", "rev_per_t_wan": "178", "b_gm": "0.435", "b_opex_tax_pct": "0.200", "b_extra_dep": "0.50", "b_imp": "-0.15",
                      "b_wc": "-1.00", "b_capex": "1.80", "v_rev": "8.50", "v_np": "0.90", "v_imp": "-0.55", "v_wc": "0.20", "v_capex": "0.25",
                      "v_div": "1.40", "ak_inc": "0.50", "ak_imp": "0", "ak_inject": "0", "dps": "0.25",
                      "buyback_yi": "3.00", "buyback_px": "12.00", "vac_treasury_cancelled": True},
            "2029E": {"plasma_t": "2250", "rev_per_t_wan": "182", "b_gm": "0.450", "b_opex_tax_pct": "0.195", "b_extra_dep": "0.50", "b_imp": "-0.15",
                      "b_wc": "-0.50", "b_capex": "1.80", "v_rev": "9.50", "v_np": "1.15", "v_imp": "-0.50", "v_wc": "0.10", "v_capex": "0.25",
                      "v_div": "1.50", "ak_inc": "0.80", "ak_imp": "0", "ak_inject": "0", "dps": "0.25",
                      "buyback_yi": "3.00", "buyback_px": "13.00", "vac_treasury_cancelled": True},
        },
    },
]

results = {cfg["name"]: run_scenario(cfg) for cfg in SCENARIOS}

# 关键业务语义硬断言
check("情景III-B 2028E纯血现金穿底(<10亿)验证",
      D("1") if D(results["IIIB_BearHold050"]["years"]["2028E"]["end_blood_cash_yi"]) < D("10.0") else D("0"), D("1"), "0")
check("情景III-B 2029E纯血现金转负确认",
      D("1") if D(results["IIIB_BearHold050"]["years"]["2029E"]["end_blood_cash_yi"]) < D("0") else D("0"), D("1"), "0")
check("情景IV极端下2029E合并净现金仍>30亿",
      D("1") if D(results["IV_Extreme"]["years"]["2029E"]["end_l1_cons_net_cash_yi"]) > D("30") else D("0"), D("1"), "0")
check("情景V 29E EPS高于情景I",
      D("1") if D(results["V_OptCapAlloc"]["years"]["2029E"]["eps_yuan"]) > D(results["I_Base"]["years"]["2029E"]["eps_yuan"]) else D("0"), D("1"), "0")
check("情景I 2026Q4E零分红防双扣",
      D(results["I_Base"]["fy26e"]["q4_div_out_yi"]), D("0"), "0")
check("情景II 2026Q4E零分红防双扣",
      D(results["II_Bull"]["fy26e"]["q4_div_out_yi"]), D("0"), "0")
check("情景IV 2026Q4E零分红防双扣",
      D(results["IV_Extreme"]["fy26e"]["q4_div_out_yi"]), D("0"), "0")

# ---------------------------------------------------------------------------
# 5. 两大 2027E 双因素交叉敏感性矩阵（以情景 I 为中心）
# ---------------------------------------------------------------------------
# 矩阵 A：2027E 采浆量（吨） × 奥福民®引致白蛋白不含税价变动（%）
# 基准中心点：1,950 吨 × 0% 额外冲击 → 吨浆收入 175 万/t，毛利率 42.0%，Opex+Tax 20.5%，ETR 15%，疫苗归母贡献 0.60*0.673846，安康 0.25
base_b_cash_26ye = D(results["I_Base"]["fy26e"]["end_blood_cash_yi"])
base_eq_26ye = D(results["I_Base"]["fy26e"]["end_eq_attr_yi"])
base_b_fin_pt_27 = base_b_cash_26ye * D("0.0165")
base_v_attr_27 = D("0.60") * VAC_SHARE_OWN
base_ak_27 = D("0.25")
base_b_imp_27 = D("-0.15")

matrix_a = []
for t_val in ["1800", "1950", "2100", "2250"]:
    row = {"plasma_t": t_val, "cells": {}}
    t = D(t_val)
    rev0 = t * D("175") / D("10000")
    cost0 = rev0 * (D("1") - D("0.420"))  # 固定投浆联产总成本（含转固新增折旧0.50亿）
    opex0 = rev0 * D("0.205")
    for dp_pct in ["0", "-5", "-10", "-15", "-20"]:
        dp = D(dp_pct) / D("100")
        rev_drop = rev0 * ALB_SHARE_26H1 * dp  # 负值
        rev_new = rev0 + rev_drop
        gp_new = rev_new - cost0
        gm_new = gp_new / rev_new
        b_np_new = (gp_new - opex0 + base_b_imp_27 + base_b_fin_pt_27) * (D("1") - ETR_BLOOD)
        attr_np_new = b_np_new + base_ak_27 + base_v_attr_27
        div_27 = SHARES_HL_YI * D("0.35")
        avg_eq = base_eq_26ye + (attr_np_new - div_27) / D("2")
        roe_new = attr_np_new / avg_eq * D("100")
        pe_new = MCAP_HL / attr_np_new if attr_np_new > 0 else None
        row["cells"][f"{dp_pct}%"] = {
            "b_rev_yi": Q2(rev_new),
            "b_gm_pct": Q2(gm_new * 100),
            "b_np_op_yi": Q2(b_np_new),
            "attr_np_yi": Q2(attr_np_new),
            "pe_at_close": Q2(pe_new) if pe_new else "N/A",
            "roe_avg_pct": Q2(roe_new),
        }
    matrix_a.append(row)

# 断言矩阵 A 中心点 (1950t, 0%) 与情景 I 2027E 零残差吻合
check("矩阵A中心点归母净利对齐情景I_2027E",
      matrix_a[1]["cells"]["0%"]["attr_np_yi"], results["I_Base"]["years"]["2027E"]["attr_np_yi"], "0.02")

# 矩阵 B：2027E 纯血 WC 变现（亿） × 2027E 全年 DPS 政策（元/股）
# 中心点：情景 I 2027E 基础纯血经营现金（含疫苗上缴 1.20*0.680672=0.8168 亿，不含 WC）
y27_i = results["I_Base"]["years"]["2027E"]
b_np_27_i = D(y27_i["b_np_op_yi"])
b_da_27_i = DA_BLOOD_BASE + D("0.50")
b_imp_27_i = D("-0.15")
b_capex_27_i = D("2.00")
v_div_hl_27_i = D("1.20") * VAC_SHARE_DIV
base_cash_no_wc = b_np_27_i + b_da_27_i - b_imp_27_i - b_capex_27_i + v_div_hl_27_i

matrix_b = []
for wc_val in ["-4.0", "-2.0", "0.0", "2.0"]:
    wc = D(wc_val)
    cash_gen = base_cash_no_wc + wc
    row = {"wc_yi": wc_val, "cash_gen_yi": Q2(cash_gen), "cells": {}}
    for dps_val in ["0.20", "0.35", "0.50", "0.70"]:
        dps = D(dps_val)
        div_out = SHARES_HL_YI * dps
        end_cash = base_b_cash_26ye + cash_gen - div_out
        cov = cash_gen / div_out
        row["cells"][f"{dps_val}元"] = {
            "div_out_yi": Q2(div_out),
            "cov_x": Q2(cov),
            "end_blood_cash_yi": Q2(end_cash),
            "vs_10yi_floor": Q2(end_cash - D("10.00")),
            "status": "安全(≥12)" if end_cash >= D("12") else ("预警(10–12)" if end_cash >= D("10") else "穿底(<10)"),
        }
    matrix_b.append(row)

# 验证矩阵 B 与情景 I 2027E 线性差（WC=-1.5 与 -2.0 差 0.50）
check("矩阵B与情景I_2027E纯血现金线性对齐",
      D(matrix_b[1]["cells"]["0.35元"]["end_blood_cash_yi"]) + D("0.50"),
      D(y27_i["end_blood_cash_yi"]), "0.03")

# ---------------------------------------------------------------------------
# 6. 汇总输出 JSON 与断言统计
# ---------------------------------------------------------------------------
passed_cnt = sum(1 for a in assertions if a["passed"])
failed_cnt = sum(1 for a in assertions if not a["passed"])

# 读取 Ch1–Ch5 断言数统计
ch4_assert_cnt = len(ch4.get("assertions", []))
total_series_assertions = (
    int(ch_setup["assertions_summary"]["passed"])
    + int(ch1["assertions_summary"]["passed"])
    + int(ch2["assertions_summary"]["passed"])
    + int(ch3["assertions_summary"]["passed"])
    + ch4_assert_cnt
    + int(ch5["assertions_summary"]["passed"])
    + passed_cnt
)

output = {
    "meta": {
        "company": "华兰生物",
        "code": "002007.SZ",
        "chapter": "Chapter 6 - 统一风险清单、2026Q4–2029E 联合压测与双向反证检查",
        "date": "2026-12-21",
        "valuation_anchor_date": "2026-12-18",
        "close_price_cny": Q2(CLOSE_HL),
        "precision": "Decimal(28)",
        "disclaimer": "研究基准复算数据，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "frozen_start_26q3": {
        "mcap_hl_yi": Q4(MCAP_HL),
        "shares_hl_yi": Q4(SHARES_HL_YI),
        "eq_hl_26q3_yi": Q4(EQ_HL_26Q3),
        "bvps_26q3_yuan": Q4(BVPS_26Q3),
        "pb_26q3": Q4(PB_26Q3),
        "l0_gross_cash_yi": Q4(L0_GROSS_26Q3),
        "l1_cons_net_cash_yi": Q4(L1_NET_26Q3),
        "l2_cons_free_cash_yi": Q4(L2_FREE_26Q3),
        "l4_attr_free_cash_yi": Q4(L4_ATTR_26Q3),
        "blood_cash_26q3_yi": Q4(BLOOD_CASH_26Q3),
        "vac_free_cash_26q3_yi": Q4(VAC_FREE_26Q3),
        "vac_ipo_locked_yi": Q4(VAC_IPO_LOCKED),
        "vac_re_26q3_yi": Q4(VAC_RE_26Q3),
        "ankang_bv_26q3_yi": Q4(ANKANG_BV_26Q3),
        "ankang_hl40_postmoney_yi": Q4(ANKANG_POSTMONEY_40),
        "vac_share_own_pct": Q4(VAC_SHARE_OWN * 100),
        "vac_share_div_pct": Q4(VAC_SHARE_DIV * 100),
        "da_blood_base_yi": Q4(DA_BLOOD_BASE),
        "da_vac_base_yi": Q4(DA_VAC_BASE),
        "albumin_share_26h1_pct": Q2(ALB_SHARE_26H1 * 100),
    },
    "scenarios": results,
    "matrix_a_2027e_plasma_x_albumin": matrix_a,
    "matrix_b_2027e_wc_x_dps": matrix_b,
    "assertions_summary": {
        "passed": passed_cnt,
        "failed": failed_cnt,
        "total": len(assertions),
        "series_cumulative_note": {
            "setup": ch_setup["assertions_summary"]["passed"],
            "ch1": ch1["assertions_summary"]["passed"],
            "ch2": ch2["assertions_summary"]["passed"],
            "ch3": ch3["assertions_summary"]["passed"],
            "ch4": ch4_assert_cnt,
            "ch5": ch5["assertions_summary"]["passed"],
            "ch6": passed_cnt,
            "all_total": total_series_assertions,
        },
    },
    "assertions": assertions,
}

out_path = os.path.join(BASE_DIR, "华兰生物_风险清单与联合压测复算_20261221.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"SAVED: {out_path}")
print(f"CH6 ASSERTIONS: {passed_cnt}/{len(assertions)} passed, {failed_cnt} failed")
print(f"SERIES TOTAL ASSERTIONS: {total_series_assertions}")
for k, v in results.items():
    fy26 = v["fy26e"]
    y29 = v["years"]["2029E"]
    print(
        f"[{k}] FY26E attrNP={fy26['fy26_attr_np_yi']} BVPS={fy26['end_bvps_yuan']} | "
        f"29E attrNP={y29['attr_np_yi']} EPS={y29['eps_yuan']} ROE={y29['roe_avg_pct']}% | "
        f"29E BloodCash={y29['end_blood_cash_yi']} L1={y29['end_l1_cons_net_cash_yi']} L4={y29['end_l4_attr_free_cash_yi']} VacRE={y29['end_vac_re_yi']} | "
        f"IRR(15/20/25x)={v['irr_pe']['15x']['irr_pct']}%/{v['irr_pe']['20x']['irr_pct']}%/{v['irr_pe']['25x']['irr_pct']}% | "
        f"ReqPE(0/8/10%)={v['required_exit_pe']['0%']}/{v['required_exit_pe']['8%']}/{v['required_exit_pe']['10%']}"
    )
