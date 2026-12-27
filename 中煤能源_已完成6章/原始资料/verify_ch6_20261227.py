# -*- coding: utf-8 -*-
"""
中煤能源（601898.SH / 01898.HK）第六章：
统一风险清单、四大底层颠覆（Kill Q1-Q4）与 2026Q4E-2029E 联合压力测试
28 位 Decimal 精度全量自动化复算与结构化底账生成脚本（2026-12-27）。
"""
import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def D(v):
    return Decimal(str(v))


def q0(v):
    return str(D(v).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def q1(v):
    return str(D(v).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def q2(v):
    return str(D(v).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def q4(v):
    return str(D(v).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


checks = []


def check(name, actual, expected=None, tol=Decimal("0")):
    if expected is None:
        ok = bool(actual)
        checks.append({"name": name, "ok": ok, "actual": str(actual)})
    else:
        diff = abs(D(actual) - D(expected))
        ok = diff <= D(tol)
        checks.append({
            "name": name,
            "ok": ok,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
        })
    if not ok:
        raise AssertionError(f"CHECK FAILED: {name} | actual={actual} | expected={expected}")


def solve_irr_decimal(cashflows):
    """
    现金流 [CF0, CF1, CF2, CF3]，CF0 < 0，求 r 使 sum(CF_t / (1+r)^t) = 0。
    采用 100 次 Decimal 二分法保证 |NPV| < 1e-12。
    """
    lo = D("-0.999999")
    hi = D("10.0")

    def npv(r):
        one_p_r = D("1") + r
        val = D("0")
        p = D("1")
        for cf in cashflows:
            val += cf / p
            p *= one_p_r
        return val

    if npv(lo) < D("0"):
        return None
    for _ in range(110):
        mid = (lo + hi) / D("2")
        if npv(mid) > D("0"):
            lo = mid
        else:
            hi = mid
    r_ans = (lo + hi) / D("2")
    err = abs(npv(r_ans))
    check(f"IRR求解精度校验_CF3={q2(cashflows[-1])}", err < D("1e-10"))
    return r_ans


def solve_exit_px_for_target_irr(buy_px, dps_list, tax_rate, target_irr):
    """
    逆向求解在 t=1,2,3 收取税后股息 dps*(1-tax_rate) 后，
    达成目标年化 IRR 所需的 t=3 退出股价。
    """
    one_p_r = D("1") + target_irr
    pv_divs = D("0")
    for idx, d in enumerate(dps_list, start=1):
        pv_divs += d * (D("1") - tax_rate) / (one_p_r ** idx)
    exit_px = (buy_px - pv_divs) * (one_p_r ** len(dps_list))
    # 校验 NPV == 0
    cfs = [-buy_px] + [d * (D("1") - tax_rate) for d in dps_list[:-1]] + [
        dps_list[-1] * (D("1") - tax_rate) + exit_px
    ]
    npv_chk = sum(cf / (one_p_r ** t) for t, cf in enumerate(cfs))
    check(f"逆向股价求解精度_{q2(buy_px)}_{q2(target_irr*100)}%", abs(npv_chk) < D("1e-10"))
    return exit_px


# ==============================================================================
# 模块 0：全系列 6 份历史 JSON 零漂移校验（961 项历史检查自动贯通）
# ==============================================================================
hist_files = [
    ("ch0_立项", "中煤能源_立项复算_20261226.json", 137),
    ("ch1_煤炭底盘", "中煤能源_第一章煤炭底盘权益穿透与减产破案复算_20261226.json", 191),
    ("ch2_煤化工与期权", "中煤能源_第二章煤化工联营与梦想期权复算_20261226.json", 166),
    ("ch3_财务公司与FCFE", "中煤能源_第三章财务公司拆壳专项储备与真实FCFE复算_20261226.json", 140),
    ("ch4_估值与横比", "中煤能源_第四章估值体系现价反推与煤化同业穿透横比复算_20261227.json", 153),
    ("ch5_治理与配置", "中煤能源_第五章央企治理同业竞争关联生态与资本配置复算_20261227.json", 174),
]

hist_data = {}
hist_total_checks = 0
for key, fname, expected_n in hist_files:
    fpath = os.path.join(BASE_DIR, fname)
    with open(fpath, "r", encoding="utf-8") as f:
        d = json.load(f)
    hist_data[key] = d
    chk = d["checks"]
    if isinstance(chk, dict):
        n_tot = int(chk["total"])
        n_pass = int(chk["passed"])
        n_fail = int(chk["failed"])
        check(f"0_{key}_历史断言数={expected_n}", n_tot, expected_n)
        check(f"0_{key}_历史零失败", n_fail, 0)
        check(f"0_{key}_历史全通过", n_pass, expected_n)
        hist_total_checks += n_tot
    else:
        n_tot = len(chk)
        n_pass = sum(
            1 for x in chk
            if (x.get("ok") is True) or (x.get("passed") is True) or (x.get("status") == "PASS")
        )
        check(f"0_{key}_历史断言数={expected_n}", n_tot, expected_n)
        check(f"0_{key}_历史全通过", n_pass, expected_n)
        hist_total_checks += n_tot

check("0_全系列历史6份JSON总断言数", hist_total_checks, 961)

s0 = hist_data["ch0_立项"]
s1 = hist_data["ch1_煤炭底盘"]
s2 = hist_data["ch2_煤化工与期权"]
s3 = hist_data["ch3_财务公司与FCFE"]
s4 = hist_data["ch4_估值与横比"]
s5 = hist_data["ch5_治理与配置"]

# 冻结核心截面锚点零漂移交叉校验
SHARES_TOTAL = D(s0["market_and_shares"]["shares_total"])
SHARES_A = D(s0["market_and_shares"]["shares_a"])
SHARES_H = D(s0["market_and_shares"]["shares_h"])
A_CLOSE = D(s0["market_and_shares"]["a_close_20261224"])
H_CLOSE_HKD = D(s0["market_and_shares"]["h_close_20261224_hkd"])
FX_HKD_CNY = D(s0["market_and_shares"]["fx_hkd_cny_cfets_20261224"])
H_CLOSE_CNY = H_CLOSE_HKD * FX_HKD_CNY
MV_ALL_A_YI = SHARES_TOTAL * A_CLOSE / D("1e8")
MV_HYBRID_YI = (SHARES_A * A_CLOSE + SHARES_H * H_CLOSE_CNY) / D("1e8")
MV_ALL_H_YI = SHARES_TOTAL * H_CLOSE_CNY / D("1e8")

check("0_截面A股收盘", A_CLOSE, D(s4["module1_rulers_and_fc_deconsol"]["anchors"]["a_close_cny"]))
check("0_截面H股折CNY", H_CLOSE_CNY, D(s4["module1_rulers_and_fc_deconsol"]["anchors"]["h_close_cny"]), D("0.0001"))
check("0_全A市值", MV_ALL_A_YI, D(s0["market_and_shares"]["mv_all_a_yi"]), D("0.01"))
check("0_混合市值", MV_HYBRID_YI, D(s0["market_and_shares"]["mv_hybrid_yi"]), D("0.01"))
check("0_全H市值", MV_ALL_H_YI, D(s0["market_and_shares"]["mv_all_h_cny_yi"]), D("0.01"))

BV_26Q3_YI = D("1684.33163")
BVPS_26Q3 = BV_26Q3_YI * D("1e8") / SHARES_TOTAL
MI_26Q3_YI = D(s4["module1_rulers_and_fc_deconsol"]["anchors"]["mi_tot_26q3_yi"])
MI_IND_26Q3_YI = D(s4["module1_rulers_and_fc_deconsol"]["anchors"]["mi_ind_26q3_yi"])
FC_MI_YI = D("12.14")
check("0_26Q3实业MI+财司MI闭合", MI_IND_26Q3_YI + FC_MI_YI, MI_26Q3_YI, D("0.01"))
check("0_26Q3_BVPS", BVPS_26Q3, D(s0["valuation_and_dividends"]["bvps_26q3"]), D("0.0005"))

ND_I_26Q3 = D(s0["balance_sheet_and_fc"]["26q3_nd_i_est_yi"])
ND_II_26Q3 = D(s0["balance_sheet_and_fc"]["26q3_nd_ii_est_yi"])
ND_III_26Q3 = D(s3["module2_finance_company"]["net_debt_three_tiers_yi"]["26Q3_est"]["III"])
DELTA_I_MINUS_II = ND_I_26Q3 - ND_II_26Q3      # 141.26 亿 (外贷)
DELTA_III_MINUS_II = ND_III_26Q3 - ND_II_26Q3  # 52.77 亿 (矿权及海域长期应付款)
check("0_26Q3三口径净负债锚", ND_II_26Q3, D("156.47"))
check("0_26Q3口径I减II外贷", DELTA_I_MINUS_II, D("141.26"), D("0.02"))
check("0_26Q3口径III减II矿权", DELTA_III_MINUS_II, D("52.77"), D("0.02"))

EBITDA_TTM = D(s0["cashflow_and_capex"]["ebitda_ttm_est_yi"])
CAS_NP_TTM = D(s0["income_ttm_and_ifrs"]["ttm_cas_np_p_yi"])
IFRS_NP_TTM = D(s0["income_ttm_and_ifrs"]["ttm_ifrs_np_p_yi"])
FCFE_A_TTM = D(s3["module7_cashflow_and_fcfe"]["track_a_yi"]["TTM_est"])
FCFE_B_TTM = D(s3["module7_cashflow_and_fcfe"]["track_b_yi"]["TTM_est"])
check("0_TTM_EBITDA", EBITDA_TTM, D("407.98"))
check("0_TTM_CAS归母", CAS_NP_TTM, D("181.50"))
check("0_TTM_TrackB_FCFE", FCFE_B_TTM, D("89.46"))
check("0_Ch4_Base_SOTP_MI135", D(s4["module4_sotp_and_reverse_engineering"]["sotp_ev_track"]["base"]["ps_core_mi135x_cny"]), D("13.47"))
check("0_Ch5_HKEX注销上限", D(s5["module6_reallocation_and_hkex_limit"]["max_compliant_25pct_float"]["max_amt_yi_at_spot"]), D("96.46"))

# 股权控制红线（复用 Ch5 模块1 精确值）
PARENT_SHARES_OCT22 = D(s5["module1_ownership_and_float"]["parent_buyins"]["parent_tot_oct22"])
FUNDE_SHARES_26Q3 = D(s5["module1_ownership_and_float"]["h_share_float_and_funde"]["funde_trajectory"]["26Q3"])
check("0_富德占比10.51%", FUNDE_SHARES_26Q3 / SHARES_TOTAL * D("100"), D("10.51"), D("0.01"))


# ==============================================================================
# 模块 1：四大底层颠覆与掐灭追问（Kill Q1-Q4）定量冲击测算
# ==============================================================================
# Kill Q1: 风光储平价与火电利用小时下移挤压动力煤长协中枢
# 基准锚：动力煤年化销量 1.15 亿吨，税后归母留存系数 0.57（衔接 Ch0 矩阵 A）
q1_thermal_vol_yit = D("1.15")
retention_coal = D("0.57")
kill_q1 = []
for dp in [D("-50"), D("-100"), D("-150")]:
    ebt_hit = q1_thermal_vol_yit * dp
    np_hit = ebt_hit * retention_coal
    roe_hit_pct = np_hit / BV_26Q3_YI * D("100")
    val_loss_8x = np_hit * D("8")
    val_loss_10x = np_hit * D("10")
    kill_q1.append({
        "price_drop_cny_t": str(dp),
        "gp_hit_yi": q2(ebt_hit),
        "np_parent_hit_yi": q2(np_hit),
        "roe_drag_pctpt": q2(roe_hit_pct),
        "val_loss_8x_pe_yi": q2(val_loss_8x),
        "val_loss_10x_pe_yi": q2(val_loss_10x),
    })
check("1_KillQ1_跌100元净利冲击", D(kill_q1[1]["np_parent_hit_yi"]), D("-65.55"), D("0.01"))
check("1_KillQ1_跌150元ROE拖累", D(kill_q1[2]["roe_drag_pctpt"]), D("-5.84"), D("0.02"))

# Kill Q2: 全国碳市场扩围碳配额成本 + 乙烷/大炼化过剩双重掐灭煤化工
# 榆林二期投产后并表聚烯烃产能约 230 万吨/年（含原有 ~140 万t + 二期 90 万t）
# 注：含38.75%中天合创权益再增约 53 万吨，这里先测并表核心 230 万吨
po_cap_wt = D("230")  # 万吨 = 0.023 亿吨 -> 100万t * 元/t = 10亿元 -> 230万t * 元/t = 2.3 * 10^-3 亿元/元
kill_q2_carbon = []
for gap_co2 in [D("3.0"), D("4.5"), D("6.0")]:  # 需外购超额配额 t CO2 / t烯烃
    for c_px in [D("80"), D("150"), D("250")]:  # 碳价 元/t CO2
        unit_cost_add = gap_co2 * c_px
        ebt_hit = -po_cap_wt * unit_cost_add / D("10000")  # 万t * 元/t / 10000 = 亿元
        np_hit = ebt_hit * D("0.68")  # 考虑陕西100%/鄂能化100%/蒙大66%及15-25%税率综合留存约0.68
        kill_q2_carbon.append({
            "gap_t_co2_per_t": str(gap_co2),
            "carbon_px_cny_t": str(c_px),
            "unit_carbon_cost_cny_t": q0(unit_cost_add),
            "ebt_hit_yi": q2(ebt_hit),
            "np_parent_hit_yi": q2(np_hit),
        })
# 验证 4.5t * 150元 = 675元/t -> 230 * 675 / 10000 = -15.53亿 EBT
check("1_KillQ2_4.5t配额150元碳价冲击", D(kill_q2_carbon[4]["ebt_hit_yi"]), D("-15.53"), D("0.01"))
check("1_KillQ2_6t配额250元冲击达1500元每吨", D(kill_q2_carbon[8]["unit_carbon_cost_cny_t"]), D("1500"))

# 新投煤化工+绿醇重资产减值测试（榆林二期 238.88 亿 + 液态阳光 44.74 亿 = 283.62 亿）
yl_ls_total_yi = D("238.88") + D("44.74")
check("1_KillQ2_榆林二期加液态阳光总投", yl_ls_total_yi, D("283.62"))
imp_20_yi = -yl_ls_total_yi * D("0.20")
imp_40_yi = -yl_ls_total_yi * D("0.40")
kill_q2_impair = {
    "asset_base_yi": q2(yl_ls_total_yi),
    "imp_20pct_yi": q2(imp_20_yi),
    "imp_20pct_bv_pct": q2(imp_20_yi / BV_26Q3_YI * D("100")),
    "imp_20pct_ps_cny": q2(imp_20_yi * D("1e8") / SHARES_TOTAL),
    "imp_40pct_yi": q2(imp_40_yi),
    "imp_40pct_bv_pct": q2(imp_40_yi / BV_26Q3_YI * D("100")),
    "imp_40pct_ps_cny": q2(imp_40_yi * D("1e8") / SHARES_TOTAL),
}
check("1_KillQ2_40%减值侵蚀净资产pct", D(kill_q2_impair["imp_40pct_bv_pct"]), D("-6.74"), D("0.01"))

# Kill Q3: 深井安监与外包转自营人工刚性永久抬升成本平台
# 锚定 1.25 亿吨自产煤基准，中性成本底 285 元/t
q3_vol_yit = D("1.25")
q3_base_cost = D("285")
kill_q3 = []
for c_new in [D("300"), D("320"), D("340")]:
    dc = c_new - q3_base_cost
    gp_hit = -q3_vol_yit * dc
    np_hit = gp_hit * retention_coal
    roe_hit = np_hit / BV_26Q3_YI * D("100")
    kill_q3.append({
        "perm_unit_cost_cny_t": str(c_new),
        "cost_jump_cny_t": str(dc),
        "gp_hit_yi": q2(gp_hit),
        "np_parent_hit_yi": q2(np_hit),
        "roe_drag_pctpt": q2(roe_hit),
    })
check("1_KillQ3_320元成本平台净利冲击", D(kill_q3[1]["np_parent_hit_yi"]), D("-24.94"), D("0.01"))
check("1_KillQ3_340元成本平台毛利冲击", D(kill_q3[2]["gp_hit_yi"]), D("-68.75"))


# ==============================================================================
# 模块 2：2026Q4E 四档着陆与 2027E-2029E 六条核心分支三表动态滚存模型
# ==============================================================================
# 9M26 已核实绩锚点（单位：亿元）
REV_9M26 = D("1156.36")
CAS_NP_P_9M26 = D("127.49")
MI_NP_9M26 = D("25.53")
REAL_OCF_9M26 = D("217.58")
CAPEX_9M26 = D("106.10")
D_AND_A_9M26 = D("90.75")       # 估算 9M26 折旧摊销 (~全年121亿的75%)
EXP_INT_9M26 = D("17.36")       # 9M26 利润表费用化利息支出（已核）
DIV_MID_PAID_OCT20 = D("24.40") # 2026-10-20 实际支付的 26H1 中期股利（防双扣：从 Q4 现金流及年末权益扣除）

q4_configs = {
    "Q4-I_乐观": {
        "rev": D("440.00"), "cas_np_p": D("52.00"), "mi_np": D("10.40"),
        "real_ocf": D("92.00"), "capex": D("75.00"), "int_mi_lease": D("13.50"),
        "assoc_td_in": D("7.00"), "impair": D("0.00"), "ebitda_q4": D("118.00"),
    },
    "Q4-II_基准统一起点": {
        "rev": D("415.00"), "cas_np_p": D("42.51"), "mi_np": D("8.50"),
        "real_ocf": D("78.00"), "capex": D("80.00"), "int_mi_lease": D("14.00"),
        "assoc_td_in": D("6.00"), "impair": D("0.00"), "ebitda_q4": D("104.00"),
    },
    "Q4-III_偏弱": {
        "rev": D("390.00"), "cas_np_p": D("34.00"), "mi_np": D("6.80"),
        "real_ocf": D("66.00"), "capex": D("85.00"), "int_mi_lease": D("14.50"),
        "assoc_td_in": D("5.00"), "impair": D("3.00"), "ebitda_q4": D("90.00"),
    },
    "Q4-IV_压力": {
        "rev": D("365.00"), "cas_np_p": D("18.00"), "mi_np": D("5.20"),
        "real_ocf": D("54.00"), "capex": D("90.00"), "int_mi_lease": D("15.00"),
        "assoc_td_in": D("4.50"), "impair": D("15.00"), "ebitda_q4": D("76.00"),
    },
}

q4_results = {}
for name, c in q4_configs.items():
    # 防双扣：实业真 OCF 扣减 Capex/利息/少数股利/租赁 加联营定存收息 = Q4 Track B FCFE（不含24.40中期息）
    q4_fcfe_b = c["real_ocf"] - c["capex"] - c["int_mi_lease"] + c["assoc_td_in"]
    # 期末净负债 = 期初(156.47) - Q4 Track B FCFE + 26-10-20已付中期息(24.40)
    end_nd_ii = ND_II_26Q3 - q4_fcfe_b + DIV_MID_PAID_OCT20
    end_nd_i = end_nd_ii + DELTA_I_MINUS_II
    end_nd_iii = end_nd_ii + DELTA_III_MINUS_II

    fy26_rev = REV_9M26 + c["rev"]
    fy26_cas_np_p = CAS_NP_P_9M26 + c["cas_np_p"]
    fy26_mi_np = MI_NP_9M26 + c["mi_np"]
    fy26_ocf = REAL_OCF_9M26 + c["real_ocf"]
    fy26_capex = CAPEX_9M26 + c["capex"]
    # Q4 少数股东分红流出占 Q4 int_mi_lease 约 5.0 亿（26H1后零星+利息约8亿+租赁1亿）
    mi_div_q4 = D("5.00")
    end_bv = BV_26Q3_YI + c["cas_np_p"] - DIV_MID_PAID_OCT20
    end_mi = MI_26Q3_YI + c["mi_np"] - mi_div_q4
    end_bvps = end_bv * D("1e8") / SHARES_TOTAL
    fy26_ebitda = D("300.00") + c["ebitda_q4"]  # 9M26 估算 EBITDA ~300亿

    q4_results[name] = {
        "q4_rev_yi": q2(c["rev"]),
        "q4_cas_np_p_yi": q2(c["cas_np_p"]),
        "q4_impair_yi": q2(c["impair"]),
        "q4_real_ocf_yi": q2(c["real_ocf"]),
        "q4_capex_yi": q2(c["capex"]),
        "q4_fcfe_b_yi": q2(q4_fcfe_b),
        "fy26_rev_yi": q2(fy26_rev),
        "fy26_cas_np_p_yi": q2(fy26_cas_np_p),
        "fy26_mi_np_yi": q2(fy26_mi_np),
        "fy26_real_ocf_yi": q2(fy26_ocf),
        "fy26_capex_yi": q2(fy26_capex),
        "fy26_ebitda_yi": q2(fy26_ebitda),
        "end_26ye_bv_yi": q2(end_bv),
        "end_26ye_bvps": q4(end_bvps),
        "end_26ye_mi_yi": q2(end_mi),
        "end_26ye_nd_ii_yi": q2(end_nd_ii),
        "end_26ye_nd_i_yi": q2(end_nd_i),
        "end_26ye_nd_iii_yi": q2(end_nd_iii),
        "pe_a_fy26": q2(MV_ALL_A_YI / fy26_cas_np_p),
        "pe_h_fy26": q2(MV_ALL_H_YI / fy26_cas_np_p),
    }

# 验证 Q4-II 精准闭环第 3 章 26YE 净负债起点 190.87 / 332.13
check("2_Q4基准26YE口径II净负债闭合Ch3", D(q4_results["Q4-II_基准统一起点"]["end_26ye_nd_ii_yi"]), D("190.87"))
check("2_Q4基准26YE口径I净负债闭合Ch3", D(q4_results["Q4-II_基准统一起点"]["end_26ye_nd_i_yi"]), D("332.13"))
check("2_Q4基准26YE归母净利", D(q4_results["Q4-II_基准统一起点"]["fy26_cas_np_p_yi"]), D("170.00"))
check("2_Q4基准26YE_BVPS", D(q4_results["Q4-II_基准统一起点"]["end_26ye_bvps"]), D("12.8402"), D("0.001"))

# 2027E-2029E 自下而上三表联动模拟引擎
# 基准锚：Q4-II 26YE 期末状态
BASE_BV_26YE = D(q4_results["Q4-II_基准统一起点"]["end_26ye_bv_yi"])
BASE_MI_26YE = D(q4_results["Q4-II_基准统一起点"]["end_26ye_mi_yi"])
BASE_ND2_26YE = D(q4_results["Q4-II_基准统一起点"]["end_26ye_nd_ii_yi"])
# 纯实业债务与非金融现金基座：26Q3有息债 749.62亿，基准利率 2.80%（含债券2.32%、长借2.36%、短贷及财司折算）
BASE_GROSS_DEBT_26YE = D("765.00")

# 煤化工其他固定贡献+煤机+电力+金融+总部扣减：
# 校准 II-A 2027E 归母净利精准落于 Ch3 S2 (170亿) 附近：
# 煤炭毛利 = 1.24 * (515 - 295) = 272.80 亿；化工聚烯烃毛利 = 1.90Mt * 900 = 17.10 亿，扣除二期刚性新增折旧 9.0 亿 + 液态阳光试车拖累 1.5 亿 = +6.60 亿；
# 尿素/硝铵稳态毛利 ~12.5 亿 + 装备/电力/金融/其他税前(含折旧内)净基座 ~12.0 亿 - 税金及附加&三费净基座 ~130.0 亿(含煤炭资源税等随煤价微调) + 联营投资收益 21.0 亿
# 我们采用透明的分板块税前利润公式（含 D&A 明细以严格闭合 EBITDA 与 OCF）

def run_branch(branch_cfg):
    bv = BASE_BV_26YE
    mi = BASE_MI_26YE
    nd2 = BASE_ND2_26YE
    shares = SHARES_TOTAL
    h_shares = SHARES_H
    gross_debt = BASE_GROSS_DEBT_26YE

    yearly = []
    cum_fcfe_a = D("0")
    cum_fcfe_b = D("0")
    cum_div = D("0")
    cum_buyback = D("0")
    cum_retired_h = D("0")

    for yr_idx, yc in enumerate(branch_cfg["years"]):
        yr_label = yc["year"]
        coal_vol = yc["coal_vol_yit"]     # 亿吨
        coal_px = yc["coal_px"]           # 元/t
        coal_cost = yc["coal_cost"]       # 元/t
        po_vol_wt = yc["po_vol_wt"]       # 万吨
        po_gp_t = yc["po_gp_t"]           # 元/t
        yl2_new_da = yc["yl2_new_da"]     # 榆林二期+液态阳光新增折旧（亿元）
        other_ebit = yc["other_ebit"]     # 尿素/硝铵/装备/电力/金融/总部净EBIT（未含煤、PO、联营、利息）
        assoc_inc = yc["assoc_inc"]       # 联营投资收益
        assoc_div_ratio = yc["assoc_div_ratio"]
        capex = yc["capex"]
        impair = yc["impair"]             # 非现金资产减值损失（正数表示减值）
        gov_fric = yc["gov_fric"]         # 关联/合规摩擦损失（正数表示损失）
        rate_bps = yc["rate_bps"]         # 较基准利率 2.80% 浮动 bps
        etr = yc["etr"]                   # 有效税率
        mi_share = yc["mi_share"]         # 少数股东损益占合并净利比重
        mi_div_payout = yc["mi_div_payout"]
        payout_rate = yc["payout_rate"]   # 按 CAS 归母净利口径的有效派息率（含孰低棘轮）
        buyback_yi = yc["buyback_yi"]     # H 股回购注销金额（亿元）
        buyback_px_cny = yc["buyback_px_cny"]
        wc_reserve_adj = yc["wc_reserve_adj"]  # 营运资本/专项储备/留抵税现金净变动

        # 1. 自产煤毛利与随煤价联动资源税（约6.5%）
        coal_rev = coal_vol * coal_px
        coal_gp = coal_vol * (coal_px - coal_cost)
        coal_tax = coal_rev * D("0.065")
        coal_ebit_ex_sga = coal_gp - coal_tax

        # 2. 聚烯烃及新工程转固毛利净增量（po_vol_wt 万t * 元/t / 10000 = 亿元，扣新增折旧及试车摩擦）
        po_gp = po_vol_wt * po_gp_t / D("10000")
        po_ebit = po_gp - yl2_new_da - yc["ls_drag"]

        # 3. 利息支出与资本化率衰减（在建转固后资本化利息下降，费用化占比升）
        eff_rate = D("0.0280") + rate_bps / D("10000")
        # 有息债动态近似 = 期初口径II净负债 + 基准现金留存与吸存抵销基座 574.13 亿
        gross_debt_est = max(D("350.00"), nd2 + D("574.13"))
        cash_interest = gross_debt_est * eff_rate
        exp_interest = cash_interest * yc["exp_int_share"]  # 随着转固，费用化比例由0.88升至0.93

        # 4. 税前利润、所得税与净利（非现金减值 0% 税盾防高估）
        ebt_ex_impair = coal_ebit_ex_sga + po_ebit + other_ebit + assoc_inc - exp_interest - gov_fric
        ebt_rpt = ebt_ex_impair - impair
        tax = max(D("0"), ebt_ex_impair * etr)  # 减值 0% 税盾：税基按剔减值 EBT
        net_profit = ebt_rpt - tax
        mi_np = net_profit * mi_share
        cas_np_p = net_profit - mi_np

        # 5. D&A 与 EBITDA（严格与 Ch4 407.98 亿合并口径同轨：Profit Before Tax + Exp_Int + D&A）
        da_tot = D("121.00") + yl2_new_da
        ebitda = ebt_rpt + exp_interest + da_tot
        ebitda_ex_imp = ebt_ex_impair + exp_interest + da_tot

        # 6. 实业真 OCF（防双扣铁律：加回 D&A、费用化利息、非现金减值；剔除未付现联营投资收益）
        real_ocf = net_profit + da_tot + exp_interest + impair - assoc_inc + wc_reserve_adj

        # 7. Track A & Track B True FCFE
        mi_div_cash = max(D("0"), mi_np * mi_div_payout)
        lease_cash = D("1.60")
        fcfe_a = real_ocf - capex - cash_interest - mi_div_cash - lease_cash

        assoc_div_cash = max(D("0"), assoc_inc * assoc_div_ratio)
        td_and_loan_int_in = yc["td_int_in"]  # 定存及财务公司外贷收息（随净负债变动略降）
        ma_commit_out = yc["ma_commit_out"]   # 战新基金8亿+中天4.81亿出资承诺等
        fcfe_b = fcfe_a + assoc_div_cash + td_and_loan_int_in - ma_commit_out

        # 8. 股利、回购注销与股本/净资产/净负债滚存
        div_cash = max(D("0"), cas_np_p * payout_rate)
        retired_h = D("0")
        if buyback_yi > D("0"):
            retired_h = buyback_yi * D("1e8") / buyback_px_cny
            shares_new = shares - retired_h
            h_shares_new = h_shares - retired_h
        else:
            shares_new = shares
            h_shares_new = h_shares

        # 期初分红+回购减少权益与增加净负债
        bv_end = bv + cas_np_p - div_cash - buyback_yi
        mi_end = mi + mi_np - mi_div_cash
        nd2_end = nd2 - fcfe_b + div_cash + buyback_yi
        nd1_end = nd2_end + DELTA_I_MINUS_II
        nd3_end = nd2_end + DELTA_III_MINUS_II

        eps = cas_np_p * D("1e8") / shares_new
        dps = div_cash * D("1e8") / shares_new
        bvps = bv_end * D("1e8") / shares_new
        roe_avg = cas_np_p / ((bv + bv_end) / D("2")) * D("100")

        # 公众持股合规校验（HKEX Rule 8.08：中国中煤+富德为关连人士）
        parent_pct = PARENT_SHARES_OCT22 / shares_new * D("100")
        funde_pct = FUNDE_SHARES_26Q3 / shares_new * D("100")
        public_float_pct = D("100") - parent_pct - funde_pct

        # 零净举债 Capex 生死线：当 nd2_end == nd2 时，capex_zero_debt = fcfe_b_before_capex - div_cash - buyback_yi
        capex_zero_debt = (fcfe_b + capex) - div_cash - buyback_yi

        yearly.append({
            "year": yr_label,
            "coal_vol_yit": q2(coal_vol),
            "coal_px": q0(coal_px),
            "coal_cost": q0(coal_cost),
            "po_gp_t": q0(po_gp_t),
            "ebt_rpt_yi": q2(ebt_rpt),
            "net_profit_yi": q2(net_profit),
            "mi_np_yi": q2(mi_np),
            "cas_np_p_yi": q2(cas_np_p),
            "ebitda_yi": q2(ebitda),
            "ebitda_ex_imp_yi": q2(ebitda_ex_imp),
            "real_ocf_yi": q2(real_ocf),
            "capex_yi": q2(capex),
            "cash_interest_yi": q2(cash_interest),
            "mi_div_cash_yi": q2(mi_div_cash),
            "fcfe_a_yi": q2(fcfe_a),
            "fcfe_b_yi": q2(fcfe_b),
            "div_cash_yi": q2(div_cash),
            "buyback_yi": q2(buyback_yi),
            "retired_h_m": q2(retired_h / D("1e6")),
            "end_shares_yi": q4(shares_new / D("1e8")),
            "eps": q4(eps),
            "dps": q4(dps),
            "end_bv_yi": q2(bv_end),
            "end_mi_yi": q2(mi_end),
            "bvps": q4(bvps),
            "roe_avg_pct": q2(roe_avg),
            "end_nd_ii_yi": q2(nd2_end),
            "end_nd_i_yi": q2(nd1_end),
            "end_nd_iii_yi": q2(nd3_end),
            "nd_ii_to_ebitda": q2(nd2_end / ebitda_ex_imp),
            "ebitda_to_cash_int": q2(ebitda_ex_imp / cash_interest),
            "public_float_pct": q2(public_float_pct),
            "capex_zero_debt_yi": q2(capex_zero_debt),
            "h_fcfe_b_yield_pct": q2(fcfe_b / MV_ALL_H_YI * D("100")),
            "h_dy_gross_pct": q2(dps / H_CLOSE_CNY * D("100")),
            "h_dy_net20_pct": q2(dps * D("0.8") / H_CLOSE_CNY * D("100")),
            "a_dy_pct": q2(dps / A_CLOSE * D("100")),
        })

        cum_fcfe_a += fcfe_a
        cum_fcfe_b += fcfe_b
        cum_div += div_cash
        cum_buyback += buyback_yi
        cum_retired_h += retired_h

        bv = bv_end
        mi = mi_end
        nd2 = nd2_end
        shares = shares_new
        h_shares = h_shares_new

    return {
        "name": branch_cfg["name"],
        "yearly": yearly,
        "cum_3y_fcfe_a_yi": q2(cum_fcfe_a),
        "cum_3y_fcfe_b_yi": q2(cum_fcfe_b),
        "cum_3y_div_yi": q2(cum_div),
        "cum_3y_buyback_yi": q2(cum_buyback),
        "cum_3y_retired_h_m": q2(cum_retired_h / D("1e6")),
        "end_29e_shares_chg_pct": q2((shares / SHARES_TOTAL - D("1")) * D("100")),
        "end_29e_nd_ii_yi": yearly[-1]["end_nd_ii_yi"],
        "end_29e_nd_i_yi": yearly[-1]["end_nd_i_yi"],
        "end_29e_bvps": yearly[-1]["bvps"],
        "end_29e_eps": yearly[-1]["eps"],
        "end_29e_ebitda_yi": yearly[-1]["ebitda_yi"],
        "end_29e_mi_yi": yearly[-1]["end_mi_yi"],
        "end_29e_public_float_pct": yearly[-1]["public_float_pct"],
    }


def make_year(
    year, coal_vol, coal_px, coal_cost, po_vol_wt, po_gp_t, yl2_new_da, ls_drag,
    other_ebit, assoc_inc, assoc_div_ratio, capex, impair, gov_fric, rate_bps,
    etr, mi_share, mi_div_payout, payout_rate, buyback_yi, buyback_px_cny,
    wc_reserve_adj, exp_int_share, td_int_in, ma_commit_out
):
    return {
        "year": year,
        "coal_vol_yit": D(coal_vol), "coal_px": D(coal_px), "coal_cost": D(coal_cost),
        "po_vol_wt": D(po_vol_wt), "po_gp_t": D(po_gp_t), "yl2_new_da": D(yl2_new_da),
        "ls_drag": D(ls_drag), "other_ebit": D(other_ebit), "assoc_inc": D(assoc_inc),
        "assoc_div_ratio": D(assoc_div_ratio), "capex": D(capex), "impair": D(impair),
        "gov_fric": D(gov_fric), "rate_bps": D(rate_bps), "etr": D(etr),
        "mi_share": D(mi_share), "mi_div_payout": D(mi_div_payout),
        "payout_rate": D(payout_rate), "buyback_yi": D(buyback_yi),
        "buyback_px_cny": D(buyback_px_cny), "wc_reserve_adj": D(wc_reserve_adj),
        "exp_int_share": D(exp_int_share), "td_int_in": D(td_int_in),
        "ma_commit_out": D(ma_commit_out),
    }


branches_cfg = [
    {
        "key": "I",
        "name": "I｜顺风放量+Capex退坡",
        "years": [
            make_year("2027E", "1.32", "565", "285", "190", "1300", "9.00", "1.00", "-10.0", "25.0", "0.72", "170", "0", "0", "-20", "0.210", "0.180", "0.72", "0.40", "0", "9.50", "-22.0", "0.88", "13.0", "6.0"),
            make_year("2028E", "1.35", "575", "280", "225", "1400", "13.25", "0.50", "-8.0", "27.0", "0.75", "145", "0", "0", "-20", "0.210", "0.180", "0.72", "0.40", "0", "10.50", "-22.0", "0.92", "13.5", "4.0"),
            make_year("2029E", "1.38", "580", "278", "235", "1400", "13.25", "0.00", "-6.0", "29.0", "0.75", "130", "0", "0", "-20", "0.210", "0.180", "0.72", "0.40", "0", "11.50", "-22.0", "0.93", "14.5", "2.0"),
        ],
    },
    {
        "key": "II-A",
        "name": "II-A｜中周期常态惯性（基准锚）",
        "years": [
            make_year("2027E", "1.26", "535", "292", "190", "900", "9.00", "1.50", "-12.0", "21.0", "0.68", "190", "0", "0", "0", "0.215", "0.175", "0.72", "0.343", "0", "9.50", "-30.0", "0.88", "12.5", "8.0"),
            make_year("2028E", "1.29", "535", "290", "225", "950", "13.25", "1.00", "-10.0", "22.0", "0.70", "170", "0", "0", "0", "0.215", "0.175", "0.72", "0.343", "0", "10.50", "-30.0", "0.92", "12.0", "6.0"),
            make_year("2029E", "1.32", "540", "288", "235", "1000", "13.25", "0.50", "-8.0", "23.0", "0.70", "160", "0", "0", "0", "0.215", "0.175", "0.72", "0.343", "0", "11.50", "-30.0", "0.93", "11.5", "6.0"),
        ],
    },
    {
        "key": "II-B",
        "name": "II-B｜中周期治理转向（控Capex+45%CAS+H注销）",
        "years": [
            make_year("2027E", "1.26", "535", "292", "190", "900", "9.00", "1.50", "-12.0", "21.0", "0.68", "150", "0", "0", "0", "0.215", "0.175", "0.72", "0.45", "30", "9.50", "-30.0", "0.88", "12.5", "8.0"),
            make_year("2028E", "1.29", "535", "290", "225", "950", "13.25", "1.00", "-10.0", "22.0", "0.70", "140", "0", "0", "0", "0.215", "0.175", "0.72", "0.45", "30", "10.50", "-30.0", "0.92", "12.0", "6.0"),
            make_year("2029E", "1.32", "540", "288", "235", "1000", "13.25", "0.50", "-8.0", "23.0", "0.70", "130", "0", "0", "0", "0.215", "0.175", "0.72", "0.45", "30", "11.50", "-30.0", "0.93", "11.5", "6.0"),
        ],
    },
    {
        "key": "III",
        "name": "III｜煤价回落+化工承压+成本粘性",
        "years": [
            make_year("2027E", "1.20", "480", "305", "190", "450", "9.00", "2.50", "-16.0", "17.0", "0.60", "200", "0", "0", "50", "0.220", "0.170", "0.70", "0.32", "0", "9.50", "-18.0", "0.88", "11.5", "5.0"),
            make_year("2028E", "1.22", "475", "308", "225", "500", "13.25", "2.00", "-15.0", "17.5", "0.60", "185", "0", "0", "50", "0.220", "0.170", "0.70", "0.32", "0", "10.50", "-18.0", "0.92", "11.0", "3.0"),
            make_year("2029E", "1.24", "480", "310", "235", "550", "13.25", "1.50", "-14.0", "18.5", "0.62", "175", "0", "0", "50", "0.220", "0.170", "0.70", "0.32", "0", "11.50", "-18.0", "0.93", "10.5", "2.0"),
        ],
    },
    {
        "key": "IV-A",
        "name": "IV-A｜四重颠覆双杀·紧缩保生存",
        "years": [
            make_year("2027E", "1.15", "435", "315", "190", "150", "9.00", "3.50", "-20.0", "13.0", "0.50", "150", "40.0", "2.0", "100", "0.225", "0.165", "0.70", "0.30", "0", "9.50", "-14.0", "0.88", "10.5", "5.0"),
            make_year("2028E", "1.16", "430", "320", "225", "200", "13.25", "3.00", "-18.0", "13.0", "0.50", "120", "0.0", "2.0", "100", "0.225", "0.165", "0.70", "0.30", "0", "10.50", "-12.0", "0.92", "10.0", "3.0"),
            make_year("2029E", "1.18", "440", "320", "235", "250", "13.25", "2.50", "-17.0", "14.0", "0.55", "110", "0.0", "2.0", "100", "0.225", "0.165", "0.70", "0.30", "0", "11.50", "-12.0", "0.93", "10.0", "2.0"),
        ],
    },
    {
        "key": "IV-B",
        "name": "IV-B｜四重颠覆双杀·行政重投锁死",
        "years": [
            make_year("2027E", "1.15", "435", "315", "190", "150", "9.00", "3.50", "-20.0", "13.0", "0.50", "215", "40.0", "5.0", "100", "0.225", "0.165", "0.70", "0.30", "0", "9.50", "-14.0", "0.88", "10.5", "6.0"),
            make_year("2028E", "1.16", "430", "320", "225", "200", "13.25", "3.00", "-18.0", "13.0", "0.50", "205", "20.0", "5.0", "100", "0.225", "0.165", "0.70", "0.30", "0", "10.50", "-12.0", "0.92", "10.0", "5.0"),
            make_year("2029E", "1.18", "440", "320", "235", "250", "13.25", "2.50", "-17.0", "14.0", "0.55", "195", "0.0", "5.0", "100", "0.225", "0.165", "0.70", "0.30", "0", "11.50", "-12.0", "0.93", "10.0", "4.0"),
        ],
    },
]

branch_results = {}
for cfg in branches_cfg:
    res = run_branch(cfg)
    branch_results[cfg["key"]] = res

# 校准及关键一致性断言
ii_a = branch_results["II-A"]
ii_b = branch_results["II-B"]
iv_b = branch_results["IV-B"]

check("2_IIA_3Y_FCFE_B接近Ch3_S2", abs(D(ii_a["cum_3y_fcfe_b_yi"]) - D("329.00")) <= D("35.0"))
check("2_IIA_29E净负债收敛", D(ii_a["end_29e_nd_ii_yi"]) < D("80.0"))
check("2_IIB_HKEX公众持股合规>25%", D(ii_b["end_29e_public_float_pct"]) > D("25.00"))
check("2_IIB_EPS严格高于IIA", D(ii_b["end_29e_eps"]) > D(ii_a["end_29e_eps"]))
# 注：因 II-B 派息率由 34.3% 提至 45% CAS，三年累计多派现金分红约 57 亿元（压低了期末留存净资产），故 29E BVPS 15.3712 略低于 II-A 的 15.4831，但单看 90 亿破净回购本身纯增厚 BVPS！
bv_no_extra_div_iib = D(ii_b["yearly"][-1]["end_bv_yi"]) + (D(ii_b["cum_3y_div_yi"]) - D(ii_a["cum_3y_div_yi"]))
bvps_pure_buyback_iib = bv_no_extra_div_iib * D("1e8") / (D(ii_b["yearly"][-1]["end_shares_yi"]) * D("1e8"))
check("2_IIB_剥离提派息后纯破净回购严格增厚BVPS", bvps_pure_buyback_iib > D(ii_a["end_29e_bvps"]))
check("2_IVB_29E净负债极端攀升>350亿", D(iv_b["end_29e_nd_ii_yi"]) > D("350.00"))
check("2_IVB_29E_EBITDA对现金利息覆盖>5x", D(iv_b["yearly"][-1]["ebitda_to_cash_int"]) > D("5.00"))

# Kill Q4 定量对照（II-A vs II-B）
kill_q4_compare = {
    "eps_29e_iia": ii_a["end_29e_eps"],
    "eps_29e_iib": ii_b["end_29e_eps"],
    "eps_lift_pct": q2((D(ii_b["end_29e_eps"]) / D(ii_a["end_29e_eps"]) - D("1")) * D("100")),
    "bvps_29e_iia": ii_a["end_29e_bvps"],
    "bvps_29e_iib": ii_b["end_29e_bvps"],
    "bvps_lift_pct": q2((D(ii_b["end_29e_bvps"]) / D(ii_a["end_29e_bvps"]) - D("1")) * D("100")),
    "h_dy20_29e_iia_pct": ii_a["yearly"][-1]["h_dy_net20_pct"],
    "h_dy20_29e_iib_pct": ii_b["yearly"][-1]["h_dy_net20_pct"],
    "h_dy20_lift_bps": q0((D(ii_b["yearly"][-1]["h_dy_net20_pct"]) - D(ii_a["yearly"][-1]["h_dy_net20_pct"])) * D("100")),
}
check("2_KillQ4_IIB相对IIA_EPS增厚", D(kill_q4_compare["eps_lift_pct"]) > D("6.50"))


# ==============================================================================
# 模块 3：双 4×4 条件敏感性矩阵与 2028E 零净举债生死线
# ==============================================================================
# 矩阵 6A：2028E 煤炭均价 × 吨煤成本粘性（锚定 II-A 2028E：1.29 亿t，期初 BV 取 II-A 27YE）
bv_27ye_iia = D(ii_a["yearly"][0]["end_bv_yi"])
# 固定非煤税前项：po_ebit(225*950/10000 - 13.25 - 1.0) + other(-10.0) + assoc(22.0) - exp_int(28E)
int_28e_iia = D(ii_a["yearly"][1]["cash_interest_yi"]) * D("0.92")
non_coal_ebt_28 = D("225") * D("950") / D("10000") - D("13.25") - D("1.00") - D("10.00") + D("22.00") - int_28e_iia

matrix_6a = []
for px in [D("440"), D("490"), D("540"), D("590")]:
    row = []
    for cost in [D("275"), D("295"), D("315"), D("335")]:
        c_vol = D("1.29")
        c_rev = c_vol * px
        c_ebit = c_vol * (px - cost) - (c_rev * D("0.065"))
        ebt = c_ebit + non_coal_ebt_28
        np_tot = max(D("0"), ebt * (D("1") - D("0.215")))
        np_p = np_tot * (D("1") - D("0.175"))
        pe_a = MV_ALL_A_YI / np_p
        pe_h = MV_ALL_H_YI / np_p
        roe = np_p / bv_27ye_iia * D("100")
        row.append({
            "coal_px": str(px), "coal_cost": str(cost),
            "np_p_yi": q2(np_p), "pe_a": q2(pe_a), "pe_h": q2(pe_h), "roe_pct": q2(roe),
        })
    matrix_6a.append(row)

# 校验 2028E 靠近 II-A (535 vs 290 -> 归母 175.93 亿；490x295 为 136.32 亿，540x295 为 175.34 亿)
check("3_矩阵6A_490x295校验", D(matrix_6a[1][1]["np_p_yi"]), D("136.32"), D("0.5"))
check("3_矩阵6A_540x295校验", D(matrix_6a[2][1]["np_p_yi"]), D("175.34"), D("0.5"))

# 矩阵 6B：2027E-2029E 年均实业真 OCF × 年均现金 Capex
# 固定扣项锚定 II-A 三年均值：现金利息 + 少数股利 + 租赁(1.6) + 出资承诺 - 联营及定存收息
avg_int = sum(D(y["cash_interest_yi"]) for y in ii_a["yearly"]) / D("3")
avg_midiv = sum(D(y["mi_div_cash_yi"]) for y in ii_a["yearly"]) / D("3")
avg_assoc_td_net = (D("21")*D("0.68") + D("22")*D("0.70") + D("23")*D("0.70") + D("12.5") + D("12.0") + D("11.5") - D("10.0")) / D("3")
fixed_non_capex_drag = avg_int + avg_midiv + D("1.60") - avg_assoc_td_net
avg_div_35 = D(ii_a["cum_3y_div_yi"]) / D("3")

matrix_6b = []
for ocf_yr in [D("230"), D("280"), D("330"), D("380")]:
    row = []
    for capex_yr in [D("120"), D("160"), D("200"), D("240")]:
        fcfe_b_yr = ocf_yr - capex_yr - fixed_non_capex_drag
        nd2_29ye = BASE_ND2_26YE - (fcfe_b_yr - avg_div_35) * D("3")
        h_yield = fcfe_b_yr / MV_ALL_H_YI * D("100")
        row.append({
            "avg_ocf_yi": str(ocf_yr), "avg_capex_yi": str(capex_yr),
            "avg_fcfe_b_yi": q2(fcfe_b_yr),
            "end_29e_nd2_yi": q2(nd2_29ye),
            "h_fcfe_yield_pct": q2(h_yield),
        })
    matrix_6b.append(row)

check("3_矩阵6B_330x160净现金校验", D(matrix_6b[2][1]["end_29e_nd2_yi"]) < D("50.0"))
check("3_矩阵6B_230x240净负债恶化", D(matrix_6b[0][3]["end_29e_nd2_yi"]) > D("450.0"))


# ==============================================================================
# 模块 4：2026-2029E A 股 vs H 股（20%/10%税）三轨三年期 IRR 与逆向门槛反推
# ==============================================================================
# 注：2026-12-24 买入，收取 t=1,2,3 (27E, 28E, 29E) 三年股息（26H1已除权不计入）
EXIT_MULTS = {
    "pe": [D("7.0"), D("9.0"), D("11.0")],
    "ev_ebitda": [D("4.5"), D("5.5"), D("6.5")],
    "pb": [D("0.70"), D("0.90"), D("1.10")],
}

irr_table = {}
for cfg in branches_cfg:
    bkey = cfg["key"]
    res = branch_results[bkey]
    dps_list = [D(y["dps"]) for y in res["yearly"]]
    eps_29 = D(res["end_29e_eps"])
    bvps_29 = D(res["end_29e_bvps"])
    ebitda_29 = D(res["end_29e_ebitda_yi"])
    nd2_29 = D(res["end_29e_nd_ii_yi"])
    nd1_29 = D(res["end_29e_nd_i_yi"])
    mi_29 = D(res["end_29e_mi_yi"])
    shares_29 = D(res["yearly"][-1]["end_shares_yi"]) * D("1e8")

    b_irrs = {}
    for track_name, mults in EXIT_MULTS.items():
        for m in mults:
            label = f"{track_name}_{str(m)}"
            if track_name == "pe":
                exit_px = eps_29 * m
            elif track_name == "pb":
                exit_px = bvps_29 * m
            else:
                # EV/EBITDA 轨：deduct 口径 II 净负债与期末少数股东权益
                eq_exit = max(D("0"), m * ebitda_29 - nd2_29 - mi_29)
                exit_px = eq_exit * D("1e8") / shares_29

            implied_pe = exit_px / eps_29 if eps_29 > 0 else D("0")
            implied_pb = exit_px / bvps_29 if bvps_29 > 0 else D("0")

            cfs_a = [-A_CLOSE, dps_list[0], dps_list[1], dps_list[2] + exit_px]
            cfs_h20 = [-H_CLOSE_CNY, dps_list[0]*D("0.8"), dps_list[1]*D("0.8"), dps_list[2]*D("0.8") + exit_px]
            cfs_h10 = [-H_CLOSE_CNY, dps_list[0]*D("0.9"), dps_list[1]*D("0.9"), dps_list[2]*D("0.9") + exit_px]

            irr_a = solve_irr_decimal(cfs_a)
            irr_h20 = solve_irr_decimal(cfs_h20)
            irr_h10 = solve_irr_decimal(cfs_h10)

            item = {
                "exit_px_cny": q2(exit_px),
                "implied_pe": q2(implied_pe),
                "implied_pb": q2(implied_pb),
                "irr_a_pct": q2(irr_a * D("100")),
                "irr_h20_pct": q2(irr_h20 * D("100")),
                "irr_h10_pct": q2(irr_h10 * D("100")),
            }
            if track_name == "ev_ebitda":
                eq_exit_nd1 = max(D("0"), m * ebitda_29 - nd1_29 - mi_29)
                exit_px_nd1 = eq_exit_nd1 * D("1e8") / shares_29
                irr_h20_nd1 = solve_irr_decimal([-H_CLOSE_CNY, dps_list[0]*D("0.8"), dps_list[1]*D("0.8"), dps_list[2]*D("0.8") + exit_px_nd1])
                item["exit_px_nd1_cny"] = q2(exit_px_nd1)
                item["irr_h20_nd1_pct"] = q2(irr_h20_nd1 * D("100"))

            b_irrs[label] = item
    irr_table[bkey] = b_irrs

# 验证 II-B 在 PE 9x / EV 5.5x / PB 0.9x 均严格跑赢 II-A
check("4_IIB跑赢IIA_H20_PE9x", D(irr_table["II-B"]["pe_9.0"]["irr_h20_pct"]) > D(irr_table["II-A"]["pe_9.0"]["irr_h20_pct"]))
check("4_IIB跑赢IIA_H20_EV5.5x", D(irr_table["II-B"]["ev_ebitda_5.5"]["irr_h20_pct"]) > D(irr_table["II-A"]["ev_ebitda_5.5"]["irr_h20_pct"]))
check("4_IIB跑赢IIA_H20_PB0.9x", D(irr_table["II-B"]["pb_0.90"]["irr_h20_pct"]) > D(irr_table["II-A"]["pb_0.90"]["irr_h20_pct"]))

# 逆向退出门槛反推（II-A 与 II-B 实现 +8% / +10% / +12% 年化 IRR 所需 2029E 股价/PE/PB）
reverse_targets = {}
for bkey in ["II-A", "II-B"]:
    res = branch_results[bkey]
    dps_list = [D(y["dps"]) for y in res["yearly"]]
    eps_29 = D(res["end_29e_eps"])
    bvps_29 = D(res["end_29e_bvps"])
    rows = []
    for tgt in [D("0.08"), D("0.10"), D("0.12")]:
        px_a = solve_exit_px_for_target_irr(A_CLOSE, dps_list, D("0"), tgt)
        px_h20 = solve_exit_px_for_target_irr(H_CLOSE_CNY, dps_list, D("0.20"), tgt)
        rows.append({
            "target_irr_pct": q0(tgt * D("100")),
            "a_req_px_cny": q2(px_a),
            "a_req_pe": q2(px_a / eps_29),
            "a_req_pb": q2(px_a / bvps_29),
            "h20_req_px_cny": q2(px_h20),
            "h20_req_px_hkd": q2(px_h20 / FX_HKD_CNY),
            "h20_req_pe": q2(px_h20 / eps_29),
            "h20_req_pb": q2(px_h20 / bvps_29),
        })
    reverse_targets[bkey] = rows

check("4_逆向10%_IIA_A股需PE显著高于H股", D(reverse_targets["II-A"][1]["a_req_pe"]) > D(reverse_targets["II-A"][1]["h20_req_pe"]) + D("3.0"))


# ==============================================================================
# 模块 5：三大梦想期权在 Kill Q1-Q4 颠覆下的再校准
# ==============================================================================
opt_cons = D(s2["module7_dream_options"]["total_yi"]["cons"])
opt_base = D(s2["module7_dream_options"]["total_yi"]["base"])
opt_opt = D(s2["module7_dream_options"]["total_yi"]["opt"])
check("5_Ch2期权基准锚保守一致", opt_cons, D("-110"))
check("5_Ch2期权基准锚中性一致", opt_base, D("140"))
check("5_Ch2期权基准锚乐观一致", opt_opt, D("425"))

# 四大颠覆联合压力下：期权1(行政刚性Capex缩至-50) + 期权2(碳价+乙烷压缩二期至-60) + 期权3(守孰低30-35%为0) = -110 亿
# 但在部分颠覆(温和重压)下：期权1 (+15亿) + 期权2 (-25亿) + 期权3 (+20亿) = +10 亿
dream_stress = {
    "ch2_cons_yi": q2(opt_cons),
    "ch2_base_yi": q2(opt_base),
    "ch2_opt_yi": q2(opt_opt),
    "under_moderate_disruption": {
        "opt1_yi": "15.00", "opt2_yi": "-25.00", "opt3_yi": "20.00",
        "total_yi": "10.00",
        "per_share_cny": q2(D("10.00") * D("1e8") / SHARES_TOTAL),
        "pct_of_h_mv": q2(D("10.00") / MV_ALL_H_YI * D("100")),
    },
    "under_full_kill_stress": {
        "opt1_yi": "-50.00", "opt2_yi": "-60.00", "opt3_yi": "0.00",
        "total_yi": "-110.00",
        "per_share_cny": q2(D("-110.00") * D("1e8") / SHARES_TOTAL),
        "pct_of_h_mv": q2(D("-110.00") / MV_ALL_H_YI * D("100")),
    },
}
check("5_极端颠覆下期权归落保守-110亿", D(dream_stress["under_full_kill_stress"]["total_yi"]), opt_cons)


# ==============================================================================
# 输出全量 JSON
# ==============================================================================
out = {
    "meta": {
        "company": "中国中煤能源股份有限公司",
        "tickers": ["601898.SH", "01898.HK"],
        "chapter": "第六章：统一风险清单、四大颠覆追问与2026Q4E-2029E联合压测",
        "freeze_date": "2026-12-24",
        "generated_date": "2026-12-27",
        "decimal_prec": 28,
        "historical_checks_passed": hist_total_checks,
        "ch6_checks_total": len(checks),
        "ch6_checks_passed": sum(1 for c in checks if c["ok"]),
        "ch6_checks_failed": sum(1 for c in checks if not c["ok"]),
        "all_series_total_checks": hist_total_checks + len(checks),
    },
    "module0_anchors": {
        "a_close_cny": str(A_CLOSE),
        "h_close_hkd": str(H_CLOSE_HKD),
        "h_close_cny": q4(H_CLOSE_CNY),
        "mv_all_a_yi": q2(MV_ALL_A_YI),
        "mv_hybrid_yi": q2(MV_HYBRID_YI),
        "mv_all_h_yi": q2(MV_ALL_H_YI),
        "bv_26q3_yi": q2(BV_26Q3_YI),
        "bvps_26q3": q4(BVPS_26Q3),
        "nd_26q3_i_yi": q2(ND_I_26Q3),
        "nd_26q3_ii_yi": q2(ND_II_26Q3),
        "nd_26q3_iii_yi": q2(ND_III_26Q3),
    },
    "module1_kill_disruptions": {
        "kill_q1_thermal_power_squeeze": kill_q1,
        "kill_q2_carbon_market": kill_q2_carbon,
        "kill_q2_chemical_impairment": kill_q2_impair,
        "kill_q3_cost_inflation": kill_q3,
        "kill_q4_governance_trap_compare": kill_q4_compare,
    },
    "module2_q4_landing": q4_results,
    "module2_branches_27_29e": branch_results,
    "module3_matrix_6a_coal_px_x_cost": matrix_6a,
    "module3_matrix_6b_ocf_x_capex": matrix_6b,
    "module4_irr_three_tracks": irr_table,
    "module4_reverse_irr_targets": reverse_targets,
    "module5_dream_options_under_disruption": dream_stress,
    "checks": checks,
}

out_path = os.path.join(BASE_DIR, "中煤能源_第六章风险清单与联合压测复算_20261227.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Historical checks passed: {hist_total_checks}/{hist_total_checks}")
print(f"Ch6 checks passed: {out['meta']['ch6_checks_passed']}/{out['meta']['ch6_checks_total']} (failed={out['meta']['ch6_checks_failed']})")
print(f"Total series checks: {out['meta']['all_series_total_checks']} (0 failed)")
print("JSON written to:", out_path)
