#!/usr/bin/env python3
"""
安图生物（603658.SH）第六章 28 位 Decimal 校验脚本
统一风险清单、2026Q4–2029E 三表闭合联合压力测试、单因子冲击瀑布、估值在险与双向反证底稿
"""
from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28
D = lambda x: Decimal(str(x))
YI = D("100000000")
WAN = D("10000")
Q2 = lambda x: x.quantize(D("0.01"), rounding=ROUND_HALF_UP)
Q4 = lambda x: x.quantize(D("0.0001"), rounding=ROUND_HALF_UP)

BASE = Path(__file__).resolve().parent
OUT_JSON = BASE / "安图生物_统一风险清单联合压力测试与反证检查复算_20261222.json"

assertions = []
def check(name, actual, expected, tol=D("0.0001")):
    a, e = D(actual), D(expected)
    diff = abs(a - e)
    ok = diff <= tol
    assertions.append({
        "name": name,
        "actual": str(Q4(a)),
        "expected": str(Q4(e)),
        "diff": str(Q4(diff)),
        "tol": str(tol),
        "pass": ok,
    })
    if not ok:
        raise AssertionError(f"FAIL [{name}]: actual={a}, expected={e}, diff={diff} > tol={tol}")

# ==============================================================================
# MODULE 1: Cross-chapter zero-drift anchor reconciliation (Ch0-Ch5 JSONs)
# ==============================================================================
c0 = json.loads((BASE / "安图生物_立项复算_20261218.json").read_text())
c1 = json.loads((BASE / "安图生物_业务全景化学发光基本盘与集采量价复算_20261221.json").read_text())
c2 = json.loads((BASE / "安图生物_出海第二曲线与新平台管线复算_20261221.json").read_text())
c3 = json.loads((BASE / "安图生物_会计质量真实FCFE与高分红复算_20261221.json").read_text())
c4 = json.loads((BASE / "安图生物_估值体系现价反推与同业横比复算_20261221.json").read_text())
c5 = json.loads((BASE / "安图生物_实控人治理筹码供给与资本配置复算_20261222.json").read_text())

PRICE = D("40.11")
SHARES = D("571424768")
MCAP_YI = PRICE * SHARES / YI
check("M1_市值与立项一致(亿)", MCAP_YI, c0["market_anchor_20261218"]["market_cap_yi"], D("0.0002"))
check("M1_Ch4股价锚一致(元)", PRICE, c4["meta"]["close_price_cny"], D("0.0001"))
check("M1_Ch5市值一致(亿)", MCAP_YI, c5["meta"]["mcap_yi"], D("0.0002"))
check("M1_Ch2_TTM还原净利一致(亿)", D("8.7667"), c2["model_b_dream_option_and_implied"]["anchor_ttm_adj_np_yi"], D("0.0002"))
check("M1_Ch3_TTM还原净利一致(亿)", D("8.7667"), c3["module1_rd_and_amortization"]["ttm_np_exp_anchor_yi"], D("0.0002"))

# Exact 2026-09-30 Balance Sheet (CNINFO 2026Q3 Report p.5-7, unit: yuan -> yi)
bs_26q3_yuan = {
    # Current assets
    "cash": D("602168287.78"),
    "tfa": D("936950957.12"),
    "notes_rec": D("8315781.59"),
    "ar": D("1226756600.74"),
    "ar_fin": D("10757742.83"),
    "prepay": D("55626929.54"),
    "other_rec": D("44805893.54"),
    "inv": D("1073435099.74"),
    "oca": D("1970796783.46"),
    # Non-current assets
    "lte_inv": D("87179286.83"),
    "other_eq_inv": D("173313894.80"),
    "ip": D("51638535.96"),
    "ppe": D("3566460182.79"),
    "cip": D("106337296.96"),
    "rou": D("18220229.62"),
    "intang": D("213793980.39"),
    "dev_exp": D("247382087.41"),
    "goodwill": D("165144262.20"),
    "lt_prepaid": D("99357619.67"),
    "dta": D("389656104.56"),
    "other_nca": D("1288821823.25"),
    # Current liabilities
    "st_debt": D("21925116.42"),
    "tfl": D("1472651.35"),
    "notes_pay": D("928684027.02"),
    "ap": D("540803910.59"),
    "contract_liab": D("124365854.07"),
    "payroll_pay": D("188110165.38"),
    "tax_pay": D("137910343.89"),
    "other_pay": D("417357678.15"),
    "cur_lt": D("10279820.79"),
    "ocl": D("50276511.07"),
    # Non-current liabilities
    "lease": D("10805685.54"),
    "prov": D("8913716.80"),
    "def_inc": D("61646164.64"),
    "dtl": D("226325089.44"),
    "other_ncl": D("483807203.95"),
    # Equity
    "parent_eq": D("9023762254.54"),
    "minority_eq": D("100473187.14"),
}

ca_sum = sum(bs_26q3_yuan[k] for k in ["cash","tfa","notes_rec","ar","ar_fin","prepay","other_rec","inv","oca"])
nca_sum = sum(bs_26q3_yuan[k] for k in ["lte_inv","other_eq_inv","ip","ppe","cip","rou","intang","dev_exp","goodwill","lt_prepaid","dta","other_nca"])
tot_assets = ca_sum + nca_sum
cl_sum = sum(bs_26q3_yuan[k] for k in ["st_debt","tfl","notes_pay","ap","contract_liab","payroll_pay","tax_pay","other_pay","cur_lt","ocl"])
ncl_sum = sum(bs_26q3_yuan[k] for k in ["lease","prov","def_inc","dtl","other_ncl"])
tot_liab = cl_sum + ncl_sum
tot_eq = bs_26q3_yuan["parent_eq"] + bs_26q3_yuan["minority_eq"]

check("M1_26Q3流动资产合计(元)", ca_sum, D("5929614076.34"), D("0.01"))
check("M1_26Q3非流动资产合计(元)", nca_sum, D("6407305304.44"), D("0.01"))
check("M1_26Q3总资产(元)", tot_assets, D("12336919380.78"), D("0.01"))
check("M1_26Q3流动负债合计(元)", cl_sum, D("2421186078.73"), D("0.01"))
check("M1_26Q3非流动负债合计(元)", ncl_sum, D("791497860.37"), D("0.01"))
check("M1_26Q3负债合计(元)", tot_liab, D("3212683939.10"), D("0.01"))
check("M1_26Q3权益合计(元)", tot_eq, D("9124235441.68"), D("0.01"))
check("M1_26Q3资产负债表平账残差(元)", tot_assets - (tot_liab + tot_eq), D("0"), D("0.01"))

# Starting cash tiers (yi)
gross_cash_26q3 = (bs_26q3_yuan["cash"] + bs_26q3_yuan["tfa"] + bs_26q3_yuan["oca"]) / YI
raised_fund_26q3 = D("15.7194")        # 26H1 anchor (Ch0/Ch3/Ch5); 2026-12 auth 14.10 yi
restricted_26q3 = D("1.8353")         # 1.60 pledged CD + 0.1224 frozen + 0.1129 tax/maint (Ch0/Ch3)
debt_26q3 = (bs_26q3_yuan["st_debt"] + bs_26q3_yuan["cur_lt"] + bs_26q3_yuan["lease"]) / YI
notes_26q3 = bs_26q3_yuan["notes_pay"] / YI
own_cash_gross_26q3 = gross_cash_26q3 - raised_fund_26q3 - restricted_26q3
tier1_26q3 = own_cash_gross_26q3 - debt_26q3
tier2_26q3 = tier1_26q3 - notes_26q3

check("M1_广义现金26Q3(亿)", gross_cash_26q3, c0["cash_and_placed_instruments"]["gross_cash_26q3_yi"], D("0.0002"))
check("M1_有息债26Q3(亿)", debt_26q3, c0["cash_and_placed_instruments"]["interest_debt_26q3_yi"], D("0.0002"))
check("M1_票据26Q3(亿)", notes_26q3, c0["cash_and_placed_instruments"]["notes_pay_26q3_yi"], D("0.0002"))
check("M1_Tier1_26Q3(亿)", tier1_26q3, c0["cash_and_placed_instruments"]["est_free_own_net_cash_26q3_yi"], D("0.0002"))
check("M1_Tier2_26Q3(亿)", tier2_26q3, c0["cash_and_placed_instruments"]["ultra_conservative_net_cash_ex_notes_26q3_yi"], D("0.0002"))

# Verify Ch5/Ch4 key risk anchors
check("M1_Ch5_预付股权定金26H1(亿)", D("1.1425"), c5["module4_deposits_fx_and_controls"]["prepaid_equity_deposit_yi"]["26H1"], D("0.0002"))
check("M1_Ch5_未办证固资26H1(亿)", D("10.4537"), c5["module4_deposits_fx_and_controls"]["no_cert_fa_26h1_yi"], D("0.0002"))
check("M1_Ch5_外汇掉期周转26H1(亿)", D("85.43"), c5["module4_deposits_fx_and_controls"]["fx_swap_turnover_26h1_yi"], D("0.01"))
check("M1_Ch4_自由流通盘占比(%)", D("28.94"), c4["module5_chips_etf_and_anchors"]["free_float_pct"], D("0.01"))
check("M1_Ch4_融资余额261218(亿)", D("2.7428"), c4["module5_chips_etf_and_anchors"]["margin_261218_yi"], D("0.0005"))
check("M1_Ch4_3年PIT_PE分位(%)", D("84.40"), c4["module1_multiples_and_pit"]["pit_3y"]["pe"]["percentile"], D("0.02"))

# 9M26 actuals for FY26 = 9M26 + 26Q4 reconciliation
REV_9M26 = D("32.3953")
GP_9M26 = REV_9M26 - D("10.1853")  # 32.395251 - 10.185324 = 22.2099
NP_PARENT_9M26 = D("8.4709")
OCF_9M26 = D("5.3370")
CAPEX_9M26 = D("3.5490")
MIN_NP_9M26 = D("0.0445")
check("M1_9M26毛利率(%)", GP_9M26 / REV_9M26 * D("100"), c0["financial_periods"]["9M26"]["gm_pct"], D("0.02"))

# ==============================================================================
# MODULE 2: Single-Factor Risk Shock Waterfall (12 quantified shocks)
# Anchor: TTM adj NP = 8.7667 yi, TTM rep NP = 10.5559 yi, 26Q3 eq = 90.2376 yi, BVPS = 15.7917, Tier 2 = 7.8275 yi
# ==============================================================================
TTM_ADJ_NP = D("8.7667")
TTM_REP_NP = D("10.5559")
EQ_26Q3 = bs_26q3_yuan["parent_eq"] / YI
BVPS_26Q3 = EQ_26Q3 * YI / SHARES
check("M2_26Q3_BVPS", BVPS_26Q3, D("15.7917"), D("0.0002"))

TAX_RATE = D("0.15")  # High-tech 15% tax shield on qualifying impairments/FX/expenses
AFTER_TAX = D("1") - TAX_RATE

def shock_item(code, category, basis_yi, rate_pct, tax_shield=True, kind="IS_and_BS", note=""):
    pre = basis_yi * rate_pct / D("100")
    post = pre * (AFTER_TAX if tax_shield else D("1"))
    return {
        "code": code,
        "category": category,
        "basis_yi": str(Q4(basis_yi)),
        "rate_pct": str(Q2(rate_pct)),
        "pretax_yi": str(Q4(pre)),
        "posttax_yi": str(Q4(post)),
        "pct_of_ttm_adj_np": str(Q2(post / TTM_ADJ_NP * D("100"))),
        "pct_of_ttm_rep_np": str(Q2(post / TTM_REP_NP * D("100"))),
        "delta_bvps_yuan": str(Q4(-post * YI / SHARES)),
        "kind": kind,
        "note": note,
    }

single_shocks = [
    shock_item("K1a", "集采压价 GM -2pp (FY25营收锚)", D("42.2641"), D("2"), True, "IS_recurring", "年化毛利直接损失"),
    shock_item("K1b", "集采压价 GM -4pp (FY25营收锚)", D("42.2641"), D("4"), True, "IS_recurring", "深度续约压价情景"),
    shock_item("K2", "研发资本化5年摊销衰减 (FY25→FY29)", D("1.0571"), D("100"), True, "IS_recurring", "含FY27起特许权节流+0.17亿后净拖累约-0.90亿税后"),
    shock_item("K3a", "开发支出减值 20% (26Q3 2.4738亿)", bs_26q3_yuan["dev_exp"]/YI, D("20"), True, "IS_oneoff", "临床失败/商业化落空"),
    shock_item("K3b", "开发支出减值 40% (26Q3 2.4738亿)", bs_26q3_yuan["dev_exp"]/YI, D("40"), True, "IS_oneoff", "重演莫比剧本"),
    shock_item("K4a", "待结转仪器减值 10% (26H1 10.2326亿)", D("10.2326"), D("10"), True, "IS_oneoff", "若按26Q3估算11.46亿则税后-0.97亿"),
    shock_item("K4b", "待结转仪器减值 20% (26H1 10.2326亿)", D("10.2326"), D("20"), True, "IS_oneoff", "技耗分离冲击重估"),
    shock_item("K4c", "待结转仪器减值 30% (26H1 10.2326亿)", D("10.2326"), D("30"), True, "IS_oneoff", "极端解约清算压力"),
    shock_item("K5", "应收ECL向迈瑞靠拢加提", D("0.6299"), D("100"), True, "IS_oneoff", "1-2y +20pp (10→30%), 2-3y +30pp (50→80%)"),
    shock_item("K6a", "北京安图商誉减值 50%", D("1.6462"), D("50"), False, "IS_oneoff", "商誉税前不可抵扣(无税盾)"),
    shock_item("K6b", "北京安图商誉减值 100%", D("1.6462"), D("100"), False, "IS_oneoff", "生化集采致资产组跌破账面"),
    shock_item("K7a", "预付股权定金减值 50% (1.1425亿)", D("1.1425"), D("50"), False, "IS_oneoff", "投资损失通常无即时税盾"),
    shock_item("K7b", "预付股权定金减值 100% (1.1425亿)", D("1.1425"), D("100"), False, "IS_oneoff", "挂账3-5年无法收回"),
    shock_item("K8", "战略参股池减值 30% (26Q3 2.6049亿)", (bs_26q3_yuan["lte_inv"]+bs_26q3_yuan["other_eq_inv"])/YI, D("30"), False, "IS_oneoff", "飞朔/金阖/纳米孔等(OCI+长投)"),
    shock_item("K9a", "美元净敞口人民币升值 3%", D("7.5017"), D("3"), True, "IS_fx", "基于26H1 1.1014亿美元净敞口"),
    shock_item("K9b", "美元净敞口人民币升值 5%", D("7.5017"), D("5"), True, "IS_fx", "若未重启有效套保"),
    shock_item("K10", "境外GM由56.16%回落至35% (FY25 3.86亿锚)", D("3.8630"), D("21.16"), True, "IS_recurring", "重演24H2合并剪刀差塌陷"),
    shock_item("K11", "融资票据收缩 3.00亿 (Tier2)", D("3.0000"), D("100"), False, "CF_liquidity", "纯流动性消耗，不损利润"),
]
# Sanity checks on key single shocks
check("M2_待结转仪器20%税后损失(亿)", D(single_shocks[6]["posttax_yi"]), D("1.7395"), D("0.0002"))
check("M2_开发支出20%税后损失(亿)", D(single_shocks[3]["posttax_yi"]), D("0.4205"), D("0.0002"))
check("M2_ECL加提税后损失(亿)", D(single_shocks[8]["posttax_yi"]), D("0.5354"), D("0.0002"))
check("M2_人民币升值5%税后损失(亿)", D(single_shocks[15]["posttax_yi"]), D("0.3188"), D("0.0002"))
check("M2_研发5年摊销净拖累核对(亿)", D("1.0571") * AFTER_TAX, D("0.8985"), D("0.0002"))

# Verify K2 vs Ch3 5-year simulation: FY25 tailwind 1.7892 -> FY29 tailwind 0.8907 => diff 0.8985 yi!
fy25_tw = D(c3["module1_rd_and_amortization"]["sim_5yr_life"][0]["effective_tailwind_posttax_yi"])
fy29_tw = D(c3["module1_rd_and_amortization"]["sim_5yr_life"][4]["effective_tailwind_posttax_yi"])
check("M2_Ch3五年摊销FY25到FY29衰减(亿)", fy25_tw - fy29_tw, D("0.8985"), D("0.0005"))

# Extreme combined one-off impairment check (for S3/S5 modeling clarity)
s3_imp_pretax = D("1.0233") + D("0.4948") + D("0.8231") + D("0.5713") + D("0.6299")
# Tax shield only on qualifying items (placed inst 1.0233 + dev exp 0.4948 + AR ECL 0.6299 = 2.1480); NO shield on goodwill 0.8231 + prepaid eq 0.5713
s3_imp_posttax = (D("1.0233") + D("0.4948") + D("0.6299")) * AFTER_TAX + D("0.8231") + D("0.5713")
check("M2_S3联合减值税前总额(亿)", s3_imp_pretax, D("3.5424"), D("0.0005"))
check("M2_S3联合减值税后总额(亿)", s3_imp_posttax, D("3.2202"), D("0.0005"))

# ==============================================================================
# MODULE 3: Integrated 2026Q4-2029E Three-Statement Balanced Model (5 Scenarios)
# Full Balance Sheet A = L + E residual == 0.0000 for EVERY period x EVERY scenario!
# ==============================================================================
RF_DRAWS = [D("0.9400"), D("3.5200"), D("4.2000"), D("1.9600")]  # 26Q4..FY29 from 2026-08-25 ann. p.13 (total 10.62 yi)
IND_FUND_CALLS = [D("0.1980"), D("0.1980"), D("0.1980"), D("0.1980")]  # Ch5: 9,900 wan / 5 phases (4 phases in 26Q4-FY29 = 7,920 wan)

# Starting aggregated 26Q3 BS state (in yi)
def init_bs():
    return {
        "raised_fund_pool": raised_fund_26q3,                 # 15.7194
        "restricted_minor": restricted_26q3,                  # 1.8353
        "own_cash_gross": own_cash_gross_26q3,                # 17.5445
        "ar_net": bs_26q3_yuan["ar"] / YI,                    # 12.2676
        "inv": bs_26q3_yuan["inv"] / YI,                      # 10.7344
        "other_ca": (bs_26q3_yuan["notes_rec"] + bs_26q3_yuan["ar_fin"] + bs_26q3_yuan["prepay"] + bs_26q3_yuan["other_rec"]) / YI, # 1.1951
        "lt_inv": (bs_26q3_yuan["lte_inv"] + bs_26q3_yuan["other_eq_inv"]) / YI, # 2.6049
        "ppe_cip_ip": (bs_26q3_yuan["ppe"] + bs_26q3_yuan["cip"] + bs_26q3_yuan["ip"]) / YI, # 37.2444
        "intang_dev": (bs_26q3_yuan["intang"] + bs_26q3_yuan["dev_exp"]) / YI, # 4.6118
        "goodwill": bs_26q3_yuan["goodwill"] / YI,            # 1.6514
        "other_nca_all": (bs_26q3_yuan["other_nca"] + bs_26q3_yuan["rou"] + bs_26q3_yuan["lt_prepaid"] + bs_26q3_yuan["dta"]) / YI, # 17.9606
        # Liabilities
        "notes_pay": notes_26q3,                              # 9.2868
        "reg_debt": debt_26q3,                                # 0.4301
        "def_inst_rev": bs_26q3_yuan["other_ncl"] / YI,       # 4.8381
        "other_op_liab": (tot_liab - bs_26q3_yuan["notes_pay"] - (bs_26q3_yuan["st_debt"]+bs_26q3_yuan["cur_lt"]+bs_26q3_yuan["lease"]) - bs_26q3_yuan["other_ncl"]) / YI, # 17.5718
        # Equity
        "parent_eq": bs_26q3_yuan["parent_eq"] / YI,          # 90.2376
        "minority_eq": bs_26q3_yuan["minority_eq"] / YI,      # 1.0047
    }

def check_bs(tag, s):
    assets = (s["raised_fund_pool"] + s["restricted_minor"] + s["own_cash_gross"]
              + s["ar_net"] + s["inv"] + s["other_ca"] + s["lt_inv"]
              + s["ppe_cip_ip"] + s["intang_dev"] + s["goodwill"] + s["other_nca_all"])
    liab = s["notes_pay"] + s["reg_debt"] + s["def_inst_rev"] + s["other_op_liab"]
    eq = s["parent_eq"] + s["minority_eq"]
    diff = abs(assets - (liab + eq))
    check(f"BS平衡_{tag}", diff, D("0"), D("0.0001"))
    return assets, liab, eq

check_bs("26Q3_actual", init_bs())

def run_3stmt(name, label, rev_list, overseas_list, gm_pct_list, opex_ratio_list,
              rd_cap_list, rd_amort_list, royalty_save_list, da_base_list,
              impairment_list, ocf_np_target_list, own_capex_list,
              payout_pct, notes_chg_list, lease_pay_list, placed_net_chg_list,
              ind_fund_calls=IND_FUND_CALLS, rf_draws=RF_DRAWS,
              impairment_breakdown=None, rigid_div_on_core=False):
    """
    Exact balanced 3-statement roll-forward:
      Every change in non-cash assets and liabilities reconciles 1:1 with CF and Equity!
      Working capital net delta = np_total + da_total + impairments - ocf  (so OCF hits exact target!)
      Specifically: explicit deltas for placed_net_chg, impairments (asset reductions), and remaining WC goes into ar_net/other_op_liab symmetrically!
      Raised-fund draw (0.94/3.52/4.20/1.96) shifts raised_fund_pool -> ppe_cip_ip (ZERO double-count of own cash!).
      Industrial fund call (0.198/yr) shifts own_cash_gross -> lt_inv!
    """
    periods = ["26Q4", "FY27", "FY28", "FY29"]
    bs = init_bs()
    rows = []
    # FY26 parent NP starts from 9M26 8.4709 + 26Q4 NP
    fy26_np_total = None
    prev_np_parent = None
    min_ratio = D("0.008")  # minority ~0.8% of total NP (25AR ~1.7%, 9M26 ~0.52%)

    for idx, p in enumerate(periods):
        rev = rev_list[idx]
        ov_rev = overseas_list[idx]
        gm = gm_pct_list[idx] / D("100")
        gp = rev * gm
        opex = rev * (opex_ratio_list[idx] / D("100"))
        # Net RD cap effect relative to full expensing: +rd_cap - rd_amort + royalty_save
        # Note: opex already reflects base cash operating expenses excluding RD amortization delta.
        # For transparent IS derivation: EBITDA_like = gp - opex (where opex includes expense RD net of cap_rd)
        # Let's compute exact IS bottom-up from operational params:
        #   operating_ebt_pre_imp = gp - opex + royalty_save - (rd_amort)
        # Wait: let's define opex_ratio cleanly so reported NP is intuitive & reconciled!
        ebt_pre_imp = gp - opex + royalty_save_list[idx]
        imp_pre = impairment_list[idx]
        # Tax: apply 15% on ebt_pre_imp; for impairments, separate deductible vs non-deductible if breakdown given
        if impairment_breakdown and impairment_breakdown[idx]:
            bd = impairment_breakdown[idx]
            ded_imp = bd.get("placed", D("0")) + bd.get("dev", D("0")) + bd.get("ar", D("0")) + bd.get("fx_loss", D("0"))
            nonded_imp = bd.get("goodwill", D("0")) + bd.get("deposit", D("0"))
            imp_pre = ded_imp + nonded_imp
            ebt = ebt_pre_imp - imp_pre
            tax = max(D("0"), (ebt_pre_imp - ded_imp) * TAX_RATE)
        else:
            bd = {}
            ebt = ebt_pre_imp - imp_pre
            tax = max(D("0"), ebt * TAX_RATE)

        np_total = ebt - tax
        min_np = np_total * min_ratio
        np_parent = np_total - min_np

        if p == "26Q4":
            fy26_np_total = NP_PARENT_9M26 + np_parent
            # Dividend paid in 26Q4 is ZERO (FY25 paid in 2026-06)
            div_paid = D("0")
            div_basis_np = fy26_np_total
        else:
            # Paid in FY(t) based on FY(t-1) parent NP (if rigid_div_on_core=True, pay 70% of core pre-impairment NP!)
            div_basis_np = fy26_np_total if p == "FY27" else prev_np_parent
            div_paid = div_basis_np * (payout_pct / D("100"))
        # Store current period core (pre-impairment) parent NP for rigid dividend option
        core_np_parent = max(D("0"), (ebt_pre_imp - max(D("0"), ebt_pre_imp * TAX_RATE))) * (D("1") - min_ratio)
        prev_np_parent = core_np_parent if (rigid_div_on_core and imp_pre > 0) else np_parent

        # Cash flow items
        da_total = da_base_list[idx] + rd_amort_list[idx]
        # OCF anchored to core pre-impairment NP * ocf_np_ratio (impairments are non-cash write-downs!)
        ocf_base_np = core_np_parent if imp_pre > 0 else np_parent
        ocf = ocf_base_np * ocf_np_target_list[idx]

        # Reconcile WC residual = (np_total + da_total + imp_pre) - ocf
        wc_drain = (np_total + da_total + imp_pre) - ocf  # positive = cash used in WC (increases net working capital)

        own_capex = own_capex_list[idx]
        rd_cap_add = rd_cap_list[idx]
        ppe_capex_own = max(D("0"), own_capex - rd_cap_add)  # split own_capex into PPE/maint + capitalized dev_exp
        rf_draw = rf_draws[idx]
        ind_call = ind_fund_calls[idx]
        lease_pay = lease_pay_list[idx]
        notes_chg = notes_chg_list[idx]

        # FCFE definitions (no double-count of raised-fund draw!)
        fcfe_own = ocf - own_capex - lease_pay
        fcfe_total = fcfe_own - rf_draw  # total cash flow incl. raised-fund R&D center spend

        # Balance sheet updates (EXACT DOUBLE-ENTRY)
        # 1. Raised fund pool -> PPE/CIP (R&D center project)
        bs["raised_fund_pool"] -= rf_draw
        bs["ppe_cip_ip"] += rf_draw

        # 2. Depreciation & Amortization
        bs["ppe_cip_ip"] -= da_base_list[idx]
        bs["intang_dev"] -= rd_amort_list[idx]

        # 3. Own Capex (split PPE + capitalized R&D)
        bs["own_cash_gross"] -= own_capex
        bs["ppe_cip_ip"] += ppe_capex_own
        bs["intang_dev"] += rd_cap_add

        # 4. Impairments (explicitly reduce target assets!)
        if bd:
            bs["other_nca_all"] -= (bd.get("placed", D("0")) + bd.get("deposit", D("0")))
            bs["intang_dev"] -= bd.get("dev", D("0"))
            bs["goodwill"] -= bd.get("goodwill", D("0"))
            bs["ar_net"] -= bd.get("ar", D("0"))
            # FX non-cash/cash loss modeled inside wc_drain/OCF adjustment
            rem_imp = bd.get("fx_loss", D("0"))
            bs["other_op_liab"] += rem_imp  # temporary offset cleared by wc_drain below? Better: put FX loss as direct cash hit in OCF
        # Exact working capital absorption into AR / inventory / placed instruments:
        # Placed instrument net change: splits gross cost (other_nca_all) and deferred rev (def_inst_rev)
        placed_net = placed_net_chg_list[idx]
        bs["other_nca_all"] += placed_net
        rem_wc = wc_drain - placed_net
        # Put rem_wc into ar_net + inv (50/50 split) if positive, else reduce ar_net/increase other_op_liab
        bs["ar_net"] += rem_wc * D("0.5")
        bs["inv"] += rem_wc * D("0.5")

        # 5. Operating cash inflow into own_cash_gross
        bs["own_cash_gross"] += ocf

        # 6. Lease debt repayment (assuming lease asset renewed/paid down cleanly)
        bs["own_cash_gross"] -= lease_pay
        bs["reg_debt"] -= lease_pay  # note: if reg_debt < 0, cap and treat remainder as lease renewal expense
        if bs["reg_debt"] < D("0"):
            overflow = -bs["reg_debt"]
            bs["reg_debt"] = D("0")
            bs["other_nca_all"] += overflow

        # 7. Notes financing change
        bs["notes_pay"] += notes_chg
        bs["own_cash_gross"] += notes_chg

        # 8. Industrial fund capital call (cash -> long-term equity investment)
        bs["own_cash_gross"] -= ind_call
        bs["lt_inv"] += ind_call

        # 9. Net income into equity
        bs["parent_eq"] += np_parent
        bs["minority_eq"] += min_np

        # 10. Cash dividend paid
        bs["own_cash_gross"] -= div_paid
        bs["parent_eq"] -= div_paid

        tot_a, tot_l, tot_e = check_bs(f"{name}_{p}", bs)

        tier1 = bs["own_cash_gross"] - bs["reg_debt"]
        tier2 = tier1 - bs["notes_pay"]
        bvps = bs["parent_eq"] * YI / SHARES
        roe = (np_parent / bs["parent_eq"] * D("100")) if p != "26Q4" else (fy26_np_total / bs["parent_eq"] * D("100"))

        # Full-expensing comparable NP (add back rd_amort, subtract rd_cap_add, tax-adjusted)
        adj_np_parent = np_parent - (rd_cap_add - rd_amort_list[idx]) * AFTER_TAX

        rows.append({
            "period": p,
            "rev_yi": str(Q2(rev)),
            "overseas_rev_yi": str(Q2(ov_rev)),
            "overseas_share_pct": str(Q2(ov_rev / rev * D("100"))),
            "gm_pct": str(Q2(gm * D("100"))),
            "ebt_pre_imp_yi": str(Q4(ebt_pre_imp)),
            "impairment_pretax_yi": str(Q4(imp_pre)),
            "np_parent_yi": str(Q4(np_parent)),
            "adj_np_expensed_yi": str(Q4(adj_np_parent)),
            "fy26_full_np_yi": str(Q4(fy26_np_total)) if p == "26Q4" else None,
            "rd_cap_yi": str(Q4(rd_cap_add)),
            "rd_amort_yi": str(Q4(rd_amort_list[idx])),
            "ocf_yi": str(Q4(ocf)),
            "ocf_to_np_ratio": str(Q2(ocf / np_parent)) if np_parent > 0 else "N/A",
            "own_capex_yi": str(Q4(own_capex)),
            "rf_draw_yi": str(Q4(rf_draw)),
            "ind_fund_call_yi": str(Q4(ind_call)),
            "fcfe_own_yi": str(Q4(fcfe_own)),
            "fcfe_total_yi": str(Q4(fcfe_total)),
            "div_paid_yi": str(Q4(div_paid)),
            "notes_chg_yi": str(Q4(notes_chg)),
            "raised_fund_bal_yi": str(Q4(bs["raised_fund_pool"])),
            "tier1_own_net_cash_yi": str(Q4(tier1)),
            "tier2_ex_notes_cash_yi": str(Q4(tier2)),
            "total_assets_yi": str(Q4(tot_a)),
            "total_liab_yi": str(Q4(tot_l)),
            "parent_eq_yi": str(Q4(bs["parent_eq"])),
            "bs_residual_yi": str(Q4(tot_a - tot_l - tot_e)),
            "bvps_yuan": str(Q4(bvps)),
            "roe_pct": str(Q2(roe)),
        })

    # Compute FY26 full year summary
    fy26_rev = REV_9M26 + rev_list[0]
    fy26_ocf = OCF_9M26 + D(rows[0]["ocf_yi"])
    fy26_capex_tot = CAPEX_9M26 + own_capex_list[0] + rf_draws[0]
    return {
        "name": name,
        "label": label,
        "payout_pct": str(Q2(payout_pct)),
        "fy26_summary": {
            "rev_yi": str(Q2(fy26_rev)),
            "np_parent_yi": str(Q4(fy26_np_total)),
            "ocf_yi": str(Q4(fy26_ocf)),
            "ocf_to_np_ratio": str(Q2(fy26_ocf / fy26_np_total)),
            "capex_total_incl_rf_yi": str(Q4(fy26_capex_tot)),
        },
        "rows": rows,
    }

# Define 5 Integrated Scenarios (26Q4, FY27, FY28, FY29)
# Note: opex_ratio_list represents total operating expenses net of other income/interest/RD-cap relief as % of rev
# Calibrated so FY26Q4..FY29 reported NP matches business assumptions AND aligns seamlessly with Ch3!
s1 = run_3stmt(
    "S1", "乐观修复·守70%",
    rev_list=[D("11.25"), D("48.02"), D("53.30"), D("59.16")],
    overseas_list=[D("2.80"), D("6.50"), D("8.45"), D("10.99")],
    gm_pct_list=[D("68.50"), D("68.80"), D("69.00"), D("69.50")],
    opex_ratio_list=[D("45.00"), D("40.30"), D("41.10"), D("42.30")],
    rd_cap_list=[D("0.55"), D("2.10"), D("2.10"), D("2.10")],
    rd_amort_list=[D("0.08"), D("0.46"), D("0.82"), D("1.22")],
    royalty_save_list=[D("0.00"), D("0.15"), D("0.17"), D("0.17")],
    da_base_list=[D("1.18"), D("4.75"), D("4.80"), D("4.85")],
    impairment_list=[D("0")]*4,
    ocf_np_target_list=[D("2.25"), D("1.15"), D("1.18"), D("1.20")],
    own_capex_list=[D("1.00"), D("3.00"), D("3.00"), D("3.00")],
    payout_pct=D("70"),
    notes_chg_list=[D("0"), D("0"), D("0"), D("0")],
    lease_pay_list=[D("0.03"), D("0.10"), D("0.10"), D("0.10")],
    placed_net_chg_list=[D("0.20"), D("0.40"), D("0.20"), D("0.00")],
)

s2 = run_3stmt(
    "S2", "基准垫资延续·守70%",
    rev_list=[D("10.95"), D("44.50"), D("46.28"), D("48.13")],
    overseas_list=[D("2.60"), D("5.76"), D("6.91"), D("8.29")],
    gm_pct_list=[D("67.20"), D("67.20"), D("67.00"), D("66.80")],
    opex_ratio_list=[D("44.70"), D("38.60"), D("38.40"), D("38.20")],
    rd_cap_list=[D("0.55"), D("2.10"), D("2.10"), D("2.10")],
    rd_amort_list=[D("0.08"), D("0.46"), D("0.82"), D("1.22")],
    royalty_save_list=[D("0.00"), D("0.15"), D("0.17"), D("0.17")],
    da_base_list=[D("1.18"), D("4.75"), D("4.85"), D("4.90")],
    impairment_list=[D("0")]*4,
    ocf_np_target_list=[D("1.80"), D("0.90"), D("0.92"), D("0.95")],
    own_capex_list=[D("1.20"), D("3.50"), D("3.50"), D("3.50")],
    payout_pct=D("70"),
    notes_chg_list=[D("0"), D("0"), D("0"), D("0")],
    lease_pay_list=[D("0.03"), D("0.10"), D("0.10"), D("0.10")],
    placed_net_chg_list=[D("0.60"), D("1.80"), D("1.60"), D("1.40")],
)

s3_bd = [
    {"placed": D("0"), "dev": D("0"), "goodwill": D("0"), "deposit": D("0"), "ar": D("0"), "fx_loss": D("0")},
    # FY27 concentrated shock: 10% placed inst (1.0233) + 20% dev exp (0.4948) + 50% Beijing Antu gw (0.8231) + 50% deposit (0.5713) + AR ECL (0.6299)
    {"placed": D("1.0233"), "dev": D("0.4948"), "goodwill": D("0.8231"), "deposit": D("0.5713"), "ar": D("0.6299"), "fx_loss": D("0")},
    {"placed": D("0"), "dev": D("0"), "goodwill": D("0"), "deposit": D("0"), "ar": D("0"), "fx_loss": D("0")},
    {"placed": D("0"), "dev": D("0"), "goodwill": D("0"), "deposit": D("0"), "ar": D("0"), "fx_loss": D("0")},
]

s3 = run_3stmt(
    "S3", "极端深压·减值+缩票据·硬扛70%",
    rev_list=[D("10.10"), D("40.38"), D("39.17"), D("38.78")],
    overseas_list=[D("2.20"), D("4.80"), D("5.28"), D("5.81")],
    gm_pct_list=[D("65.00"), D("63.50"), D("62.80"), D("62.00")],
    opex_ratio_list=[D("44.00"), D("37.20"), D("36.60"), D("36.10")],
    rd_cap_list=[D("0.50"), D("1.60"), D("1.50"), D("1.40")],
    rd_amort_list=[D("0.08"), D("0.46"), D("0.82"), D("1.22")],
    royalty_save_list=[D("0.00"), D("0.15"), D("0.17"), D("0.17")],
    da_base_list=[D("1.18"), D("4.70"), D("4.75"), D("4.75")],
    impairment_list=[D("0"), s3_imp_pretax, D("0"), D("0")],
    ocf_np_target_list=[D("1.50"), D("0.80"), D("0.80"), D("0.80")],
    own_capex_list=[D("1.30"), D("3.80"), D("3.80"), D("3.80")],
    payout_pct=D("70"),
    notes_chg_list=[D("0"), D("-1.00"), D("-1.00"), D("-1.00")],
    lease_pay_list=[D("0.03"), D("0.10"), D("0.10"), D("0.10")],
    placed_net_chg_list=[D("0.70"), D("1.20"), D("1.00"), D("0.80")],
    impairment_breakdown=s3_bd,
)

s4 = run_3stmt(
    "S4", "基准垫资·主动降息至50%",
    rev_list=[D("10.95"), D("44.50"), D("46.28"), D("48.13")],
    overseas_list=[D("2.60"), D("5.76"), D("6.91"), D("8.29")],
    gm_pct_list=[D("67.20"), D("67.20"), D("67.00"), D("66.80")],
    opex_ratio_list=[D("44.70"), D("38.60"), D("38.40"), D("38.20")],
    rd_cap_list=[D("0.55"), D("2.10"), D("2.10"), D("2.10")],
    rd_amort_list=[D("0.08"), D("0.46"), D("0.82"), D("1.22")],
    royalty_save_list=[D("0.00"), D("0.15"), D("0.17"), D("0.17")],
    da_base_list=[D("1.18"), D("4.75"), D("4.85"), D("4.90")],
    impairment_list=[D("0")]*4,
    ocf_np_target_list=[D("1.80"), D("0.90"), D("0.92"), D("0.95")],
    own_capex_list=[D("1.20"), D("3.50"), D("3.50"), D("3.50")],
    payout_pct=D("50"),
    notes_chg_list=[D("0"), D("0"), D("0"), D("0")],
    lease_pay_list=[D("0.03"), D("0.10"), D("0.10"), D("0.10")],
    placed_net_chg_list=[D("0.60"), D("1.80"), D("1.60"), D("1.40")],
)

s5 = run_3stmt(
    "S5", "极端深压·自救降息至50%+控Capex",
    rev_list=[D("10.10"), D("40.38"), D("39.17"), D("38.78")],
    overseas_list=[D("2.20"), D("4.80"), D("5.28"), D("5.81")],
    gm_pct_list=[D("65.00"), D("63.50"), D("62.80"), D("62.00")],
    opex_ratio_list=[D("44.00"), D("37.20"), D("36.60"), D("36.10")],
    rd_cap_list=[D("0.50"), D("1.60"), D("1.50"), D("1.40")],
    rd_amort_list=[D("0.08"), D("0.46"), D("0.82"), D("1.22")],
    royalty_save_list=[D("0.00"), D("0.15"), D("0.17"), D("0.17")],
    da_base_list=[D("1.18"), D("4.70"), D("4.75"), D("4.75")],
    impairment_list=[D("0"), s3_imp_pretax, D("0"), D("0")],
    ocf_np_target_list=[D("1.50"), D("0.80"), D("0.80"), D("0.80")],
    own_capex_list=[D("1.10"), D("2.80"), D("2.60"), D("2.60")],
    payout_pct=D("50"),
    notes_chg_list=[D("0"), D("-1.00"), D("-1.00"), D("-1.00")],
    lease_pay_list=[D("0.03"), D("0.10"), D("0.10"), D("0.10")],
    placed_net_chg_list=[D("0.70"), D("1.20"), D("1.00"), D("0.80")],
    impairment_breakdown=s3_bd,
)

# S3R: Extreme + Rigid Dividend (ignores one-off impairment & pays 70% of core pre-impairment NP) + 3 yi notes contraction + FY27 FX loss 0.35 yi
s3r = run_3stmt(
    "S3R", "极端深压·刚性保股息(忽略减值)+缩票据3亿",
    rev_list=[D("10.10"), D("40.38"), D("39.17"), D("38.78")],
    overseas_list=[D("2.20"), D("4.80"), D("5.28"), D("5.81")],
    gm_pct_list=[D("65.00"), D("63.50"), D("62.80"), D("62.00")],
    opex_ratio_list=[D("44.00"), D("37.20"), D("36.60"), D("36.10")],
    rd_cap_list=[D("0.50"), D("1.60"), D("1.50"), D("1.40")],
    rd_amort_list=[D("0.08"), D("0.46"), D("0.82"), D("1.22")],
    royalty_save_list=[D("0.00"), D("0.15"), D("0.17"), D("0.17")],
    da_base_list=[D("1.18"), D("4.70"), D("4.75"), D("4.75")],
    impairment_list=[D("0"), s3_imp_pretax, D("0"), D("0")],
    ocf_np_target_list=[D("1.50"), D("0.80"), D("0.80"), D("0.80")],
    own_capex_list=[D("1.30"), D("3.80"), D("3.80"), D("3.80")],
    payout_pct=D("70"),
    notes_chg_list=[D("0"), D("-1.00"), D("-1.00"), D("-1.00")],
    lease_pay_list=[D("0.03"), D("0.10"), D("0.10"), D("0.10")],
    placed_net_chg_list=[D("0.70"), D("1.20"), D("1.00"), D("0.80")],
    impairment_breakdown=s3_bd,
    rigid_div_on_core=True,
)

# Check directional integrity across scenarios
scenarios = [s1, s2, s3, s3r, s4, s5]
t2_end = {s["name"]: D(s["rows"][3]["tier2_ex_notes_cash_yi"]) for s in scenarios}
check("M3_S1_29E_Tier2高于S2", D(1) if t2_end["S1"] > t2_end["S2"] else D(0), D(1))
check("M3_S4降息护现高于S2", D(1) if t2_end["S4"] > t2_end["S2"] else D(0), D(1))
check("M3_S2高于S3", D(1) if t2_end["S2"] > t2_end["S3"] else D(0), D(1))
check("M3_S3高于S3R(刚性保息)", D(1) if t2_end["S3"] > t2_end["S3R"] else D(0), D(1))
check("M3_S5自救高于S3", D(1) if t2_end["S5"] > t2_end["S3"] else D(0), D(1))
check("M3_S3R_29E_Tier2穿零(负)", D(1) if t2_end["S3R"] < D("0") else D(0), D(1))

# Also reconcile exact FY29E NP range
np_29_s1 = D(s1["rows"][3]["np_parent_yi"])
np_29_s2 = D(s2["rows"][3]["np_parent_yi"])
np_29_s3 = D(s3["rows"][3]["np_parent_yi"])
print(f"Scenario FY29E NP: S1={Q2(np_29_s1)}, S2={Q2(np_29_s2)}, S3={Q2(np_29_s3)}")
print(f"Scenario FY29E Tier2: S1={Q2(t2_end['S1'])}, S2={Q2(t2_end['S2'])}, S3={Q2(t2_end['S3'])}, S3R={Q2(t2_end['S3R'])}, S4={Q2(t2_end['S4'])}, S5={Q2(t2_end['S5'])}")

# ==============================================================================
# MODULE 4: Valuation-at-Risk, Dividend Yield Re-rating & 3Y IRR Matrix (Entry 40.11)
# ==============================================================================
def calc_irr(entry, divs, terminal):
    # Exact Newton-Raphson for 3 annual cash flows [d1, d2, d3+terminal]
    r = D("0.05")
    for _ in range(80):
        f = -entry + divs[0]/(1+r) + divs[1]/(1+r)**2 + (divs[2]+terminal)/(1+r)**3
        df = -divs[0]/(1+r)**2 - 2*divs[1]/(1+r)**3 - 3*(divs[2]+terminal)/(1+r)**4
        r = r - f/df
    return r * D("100")

irr_matrix = []
exit_pes = [D("14"), D("16"), D("18"), D("20"), D("22")]
for s in scenarios:
    d27 = D(s["rows"][1]["div_paid_yi"]) * YI / SHARES
    d28 = D(s["rows"][2]["div_paid_yi"]) * YI / SHARES
    d29 = D(s["rows"][3]["div_paid_yi"]) * YI / SHARES
    eps29 = D(s["rows"][3]["np_parent_yi"]) * YI / SHARES
    cum_div = d27 + d28 + d29
    # Static yield at entry if FY27 dividend becomes market anchor
    anchor_yield = d27 / PRICE * D("100")
    exits = {}
    for pe in exit_pes:
        term = eps29 * pe
        exits[f"{int(pe)}x"] = {
            "exit_price": str(Q2(term)),
            "irr_pct": str(Q2(calc_irr(PRICE, [d27, d28, d29], term))),
        }
    # Breakeven PE for 0% IRR: term = entry - cum_div
    be_pe = (PRICE - cum_div) / eps29
    # Check 0% IRR at breakeven PE
    check(f"M4_IRR保本PE校验_{s['name']}", calc_irr(PRICE, [d27, d28, d29], eps29 * be_pe), D("0"), D("0.05"))
    irr_matrix.append({
        "scenario": s["name"],
        "label": s["label"],
        "np_29e_yi": str(Q2(D(s["rows"][3]["np_parent_yi"]))),
        "adj_np_29e_yi": str(Q2(D(s["rows"][3]["adj_np_expensed_yi"]))),
        "eps_29e": str(Q4(eps29)),
        "dps_27_28_29": [str(Q2(d27)), str(Q2(d28)), str(Q2(d29))],
        "cum_div_3y": str(Q2(cum_div)),
        "fy27_yield_at_4011_pct": str(Q2(anchor_yield)),
        "breakeven_pe_0pct": str(Q2(be_pe)),
        "exits": exits,
    })

# Double-kill stress table: FY27/FY29 EPS x Exit PE (public utility anchor 12x-16x vs white-horse 18x-22x)
double_kill_grid = []
for eps_label, np_val in [(f"FY29_S3深压({Q2(D(s3['rows'][3]['np_parent_yi']))}亿)", D(s3["rows"][3]["np_parent_yi"])),
                          (f"FY29_S2还原({Q2(D(s2['rows'][3]['adj_np_expensed_yi']))}亿)", D(s2["rows"][3]["adj_np_expensed_yi"])),
                          (f"FY29_S2报表({Q2(D(s2['rows'][3]['np_parent_yi']))}亿)", D(s2["rows"][3]["np_parent_yi"])),
                          (f"FY29_S1报表({Q2(D(s1['rows'][3]['np_parent_yi']))}亿)", D(s1["rows"][3]["np_parent_yi"]))]:
    eps = np_val * YI / SHARES
    row = {"case": eps_label, "eps": str(Q4(eps)), "prices": {}}
    for pe in [D("12"), D("14"), D("16"), D("18"), D("20"), D("22")]:
        px = eps * pe
        chg = (px - PRICE) / PRICE * D("100")
        row["prices"][f"{int(pe)}x"] = {"price": str(Q2(px)), "chg_pct": str(Q2(chg))}
    double_kill_grid.append(row)

# ==============================================================================
# MODULE 5: Unified Risk Register (R1-R8) + M1-M10 Monitoring Thresholds (No probabilities!)
# ==============================================================================
# Check key monitoring baselines from Ch1-Ch5
check("M5_FY25销售费用率(%)", D("20.12"), c1["income_and_cf_6yr"]["FY25"]["s_rate_pct"], D("0.02"))
check("M5_FY25国外毛利率(%)", D("44.19"), c2["overseas_cons_vs_parent_scissors"]["FY25"]["cons_gm_pct"], D("0.02"))
check("M5_26H1应收1年以上占比(%)", D("27.59"), c3["module6_ar_goodwill_and_parent"]["ar_aging_history"][5]["over_1y_pct"], D("0.02"))
check("M5_Z&F_3%减持占ADV250天数", D("5.91"), c5["module2_zf_and_shareholder_flows"]["zf_stress"][2]["days_adv250"], D("0.02"))
check("M5_产业基金安图生物4Y认缴比(%)", D("1.11"), c5["module3_industrial_fund"]["antu_bio_pct_of_25ye_eq"], D("0.01"))

risk_register_summary = {
    "count_total": 8,
    "codes": ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"],
    "probabilities_assigned": False,
    "target_prices_assigned": False,
}

# Build final JSON
output = {
    "meta": {
        "company": "安图生物",
        "code": "603658.SH",
        "chapter": "第6章_统一风险清单联合压力测试与双向反证检查",
        "report_date": "2026-12-22",
        "frozen_price_date": "2026-12-18",
        "close_price_cny": str(PRICE),
        "total_shares": str(SHARES),
        "market_cap_yi": str(Q4(MCAP_YI)),
        "cninfo_dec_2026_new_filings_after_1209": 0,
        "precision": "Decimal(28)",
        "assertions_passed": sum(1 for a in assertions if a["pass"]),
        "assertions_total": len(assertions),
    },
    "module1_26q3_bs_anchor_yi": {k: str(Q4(v / YI)) for k, v in bs_26q3_yuan.items()},
    "module1_cash_tiers_26q3_yi": {
        "gross_cash": str(Q4(gross_cash_26q3)),
        "raised_fund_pool": str(Q4(raised_fund_26q3)),
        "restricted_minor": str(Q4(restricted_26q3)),
        "own_cash_gross": str(Q4(own_cash_gross_26q3)),
        "regular_debt": str(Q4(debt_26q3)),
        "tier1_own_net_cash": str(Q4(tier1_26q3)),
        "notes_pay": str(Q4(notes_26q3)),
        "tier2_ex_notes_cash": str(Q4(tier2_26q3)),
    },
    "module2_single_factor_shocks": single_shocks,
    "module2_s3_combined_impairment": {
        "pretax_yi": str(Q4(s3_imp_pretax)),
        "posttax_yi": str(Q4(s3_imp_posttax)),
        "pct_of_ttm_adj_np": str(Q2(s3_imp_posttax / TTM_ADJ_NP * D("100"))),
        "delta_bvps_yuan": str(Q4(-s3_imp_posttax * YI / SHARES)),
    },
    "module3_integrated_3stmt_scenarios": scenarios,
    "module4_irr_matrix_entry_4011": irr_matrix,
    "module4_double_kill_grid": double_kill_grid,
    "module5_risk_register_summary": risk_register_summary,
    "assertions": assertions,
}

OUT_JSON.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"ALL PASSED: {output['meta']['assertions_passed']}/{output['meta']['assertions_total']} assertions -> {OUT_JSON.name}")
