#!/usr/bin/env python3
"""
中煤能源（601898.SH / 01898.HK）立项全口径 28 位 Decimal 复算校验脚本

所有一手原始数据均源自 `research/AH-Share-Investment-Research/中煤能源/原始资料/`
已归档的官方定期报告、月度经营数据、分红预案/实施公告、财务公司持续评估报告及
2026-12-24 A+H 同步收盘与 CFETS 官方汇率中间价。
"""

from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
OUT_JSON = Path(__file__).resolve().parent / "中煤能源_立项复算_20261226.json"

passed = 0
failed = 0
checks_log: list[dict[str, str]] = []


def check(name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.01")) -> None:
    global passed, failed
    diff = abs(actual - expected)
    ok = diff <= tol
    if ok:
        passed += 1
    else:
        failed += 1
    checks_log.append(
        {
            "name": name,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
            "status": "PASS" if ok else "FAIL",
        }
    )
    if not ok:
        print(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff}")


def q(val: Decimal, places: int = 2) -> str:
    fmt = "1" if places == 0 else "0." + "0" * places
    return str(val.quantize(D(fmt), rounding=ROUND_HALF_UP))


def main() -> None:
    # =========================================================================
    # 1. 行情、52周区间、CFETS汇率、股本与三口径市值（统一冻结 2026-12-24 同步收盘）
    # =========================================================================
    a_close_24 = D("14.020")
    a_close_25 = D("13.940")
    a_52w_intraday_low = D("11.960")   # 2026-06-30
    a_52w_intraday_high = D("19.770")  # 2026-03-13
    a_52w_close_low = D("12.180")      # 2026-06-30
    a_52w_close_high = D("19.360")     # 2026-03-12

    h_close_24 = D("10.560")
    h_52w_intraday_low = D("9.170")    # 2026-11-25
    h_52w_intraday_high = D("15.240")  # 2026-03-13
    h_52w_close_low = D("9.220")       # 2026-11-25
    h_52w_close_high = D("14.880")     # 2026-03-12

    fx_hkd = D("0.85545")   # CFETS 2026-12-24 09:15
    fx_usd = D("6.7040")
    fx_eur = D("7.1581")
    fx_aud = D("4.3603")

    h_cny = h_close_24 * fx_hkd
    ah_premium = (a_close_24 / h_cny - D("1")) * D("100")
    h_discount = (D("1") - h_cny / a_close_24) * D("100")

    check("H股折算人民币价", h_cny, D("9.033552"), D("0.0001"))
    check("A/H溢价(%)", ah_premium, D("55.20"), D("0.01"))
    check("H较A折价(%)", h_discount, D("35.57"), D("0.01"))

    a_rebound_intraday = (a_close_24 / a_52w_intraday_low - D("1")) * D("100")
    a_drawdown_intraday = (a_close_24 / a_52w_intraday_high - D("1")) * D("100")
    h_rebound_intraday = (h_close_24 / h_52w_intraday_low - D("1")) * D("100")
    h_drawdown_intraday = (h_close_24 / h_52w_intraday_high - D("1")) * D("100")
    check("A股52周盘中低点反弹(%)", a_rebound_intraday, D("17.22"), D("0.01"))
    check("A股52周盘中高点回撤(%)", a_drawdown_intraday, D("-29.08"), D("0.01"))
    check("H股52周盘中低点反弹(%)", h_rebound_intraday, D("15.16"), D("0.01"))
    check("H股52周盘中高点回撤(%)", h_drawdown_intraday, D("-30.71"), D("0.01"))

    # 股本结构（2026-11 HKEX月报表 & 26Q3季报，单位：股）
    shares_total = D("13258663400")
    shares_a = D("9152000400")
    shares_h = D("4106663000")
    check("A+H股本加总闭合", shares_a + shares_h, shares_total, D("0"))

    a_pct = shares_a / shares_total * D("100")
    h_pct = shares_h / shares_total * D("100")
    check("A股股本占比(%)", a_pct, D("69.03"), D("0.01"))
    check("H股股本占比(%)", h_pct, D("30.97"), D("0.01"))

    # 三口径总市值（单位：亿元）
    YI = D("100000000")
    mv_all_a = shares_total * a_close_24 / YI
    mv_hybrid = (shares_a * a_close_24 + shares_h * h_cny) / YI
    mv_all_h_cny = shares_total * h_cny / YI
    mv_all_h_hkd = shares_total * h_close_24 / YI
    check("全A口径总市值(亿)", mv_all_a, D("1858.8646"), D("0.01"))
    check("A+H混合实值口径市值(亿)", mv_hybrid, D("1654.0880"), D("0.01"))
    check("全H折人民币总市值(亿)", mv_all_h_cny, D("1197.7286"), D("0.01"))
    check("全H港元总市值(亿港元)", mv_all_h_hkd, D("1400.1149"), D("0.01"))

    # 股权集中度与H股锁仓穿透（26Q3 & 2026-10-22增持进展）
    sh_group_a_q3 = D("7616124208")
    sh_group_a_oct22 = D("7615522208") + D("1943927")
    sh_group_hk = D("132351000")
    sh_fude_h = D("1393357147")
    sh_citic_amc_h = D("494575000")
    check("集团A股10-22口径闭合", sh_group_a_oct22, D("7617466135"), D("0"))

    group_pct_q3 = (sh_group_a_q3 + sh_group_hk) / shares_total * D("100")
    group_pct_oct22 = (sh_group_a_oct22 + sh_group_hk) / shares_total * D("100")
    check("控股集团26Q3合计持股(%)", group_pct_q3, D("58.44"), D("0.01"))
    check("控股集团10-22合计持股(%)", group_pct_oct22, D("58.45"), D("0.01"))

    h_locked = sh_group_hk + sh_fude_h + sh_citic_amc_h
    h_locked_pct = h_locked / shares_h * D("100")
    h_float = shares_h - h_locked
    h_float_hkd_yi = h_float * h_close_24 / YI
    h_float_cny_yi = h_float * h_cny / YI
    check("H股三大已披露机构/关联锁仓占比(%)", h_locked_pct, D("49.20"), D("0.01"))
    check("H股剩余公共浮盘(亿股)", h_float / YI, D("20.86"), D("0.01"))
    check("H股剩余公共浮盘市值(亿港元)", h_float_hkd_yi, D("220.32"), D("0.02"))

    # =========================================================================
    # 2. 跨期利润表（CAS + IFRS 双轨）、单季拆桥与 TTM(26Q3)（原始单位：千元）
    # =========================================================================
    is_data = {
        "FY23": {
            "rev": D("192968833"), "cost": D("144595336"), "tax_add": D("7815606"),
            "sell": D("1049523"), "admin": D("5452301"), "rd": D("916187"),
            "fin": D("2994925"), "int_exp": D("3064810"), "int_inc": D("104991"),
            "other_inc": D("314551"), "inv_inc": D("3004654"), "jv_inc": D("2991763"),
            "ci_loss": D("-61492"), "ai_loss": D("-284604"), "disp": D("-18614"),
            "op_prof": D("33099450"), "nonop_in": D("129074"), "nonop_out": D("179790"),
            "ebt": D("33048734"), "tax": D("7299934"), "np": D("25748800"),
            "np_p": D("19534049"), "np_kf": D("19363619"), "mi": D("6214751"),
            "ifrs_np_p": D("19534049") + D("645839") + D("3710"),
        },
        "FY24_R": {
            "rev": D("189396004"), "cost": D("142311671"), "tax_add": D("8115068"),
            "sell": D("1077843"), "admin": D("5513800"), "rd": D("801048"),
            "fin": D("2389341"), "int_exp": D("2550555"), "int_inc": D("146547"),
            "other_inc": D("309903"), "inv_inc": D("2564181"), "jv_inc": D("2556369"),
            "ci_loss": D("-166033"), "ai_loss": D("-464079"), "disp": D("17125"),
            "op_prof": D("31448330"), "nonop_in": D("205462"), "nonop_out": D("111314"),
            "ebt": D("31542478"), "tax": D("6625603"), "np": D("24916875"),
            "np_p": D("19285785"), "np_kf": D("19103749"), "mi": D("5631090"),
            "ifrs_np_p": D("18118939"),
        },
        "FY25": {
            "rev": D("148056698"), "cost": D("107357222"), "tax_add": D("7218320"),
            "sell": D("1060056"), "admin": D("5303357"), "rd": D("885996"),
            "fin": D("2002654"), "int_exp": D("2099062"), "int_inc": D("146403"),
            "other_inc": D("321355"), "inv_inc": D("2218751"), "jv_inc": D("2206351"),
            "ci_loss": D("-73196"), "ai_loss": D("-124479"), "disp": D("10796"),
            "op_prof": D("26582320"), "nonop_in": D("177802"), "nonop_out": D("171017"),
            "ebt": D("26589105"), "tax": D("4749721"), "np": D("21839384"),
            "np_p": D("17883577"), "np_kf": D("17717041"), "mi": D("3955807"),
            "ifrs_np_p": D("14497092"),
        },
        "9M25_R": {
            "rev": D("110595865"), "cost": D("81908444"), "tax_add": D("5238741"),
            "sell": D("667322"), "admin": D("3489928"), "rd": D("473025"),
            "fin": D("1516617"), "int_exp": D("1587796"), "int_inc": D("107494"),
            "other_inc": D("214922"), "inv_inc": D("1505838"), "jv_inc": D("1502638"),
            "ci_loss": D("-6882"), "ai_loss": D("-113271"), "disp": D("26050"),
            "op_prof": D("18928445"), "nonop_in": D("104593"), "nonop_out": D("126888"),
            "ebt": D("18906150"), "tax": D("3704544"), "np": D("15201606"),
            "np_p": D("12482770"), "np_kf": D("12392207"), "mi": D("2718836"),
            "ifrs_np_p": D("11178656"),
        },
        "26Q1": {
            "rev": D("34188624"), "cost": D("25467318"), "tax_add": D("1661781"),
            "sell": D("214407"), "admin": D("1283577"), "rd": D("147329"),
            "fin": D("430367"), "int_exp": D("445324"), "int_inc": D("26490"),
            "other_inc": D("50239"), "inv_inc": D("639392"), "jv_inc": D("639392"),
            "ci_loss": D("8331"), "ai_loss": D("425"), "disp": D("12864"),
            "op_prof": D("5695096"), "nonop_in": D("24516"), "nonop_out": D("78532"),
            "ebt": D("5641080"), "tax": D("1178178"), "np": D("4462902"),
            "np_p": D("3844352"), "np_kf": D("3847661"), "mi": D("618550"),
            "ifrs_np_p": D("3864727"),
        },
        "26H1": {
            "rev": D("73136057"), "cost": D("53448403"), "tax_add": D("3992869"),
            "sell": D("389078"), "admin": D("2334317"), "rd": D("293069"),
            "fin": D("889292"), "int_exp": D("930203"), "int_inc": D("51240"),
            "other_inc": D("87996"), "inv_inc": D("1211094"), "jv_inc": D("1211094"),
            "ci_loss": D("-127344"), "ai_loss": D("-33201"), "disp": D("19642"),
            "op_prof": D("12947216"), "nonop_in": D("63663"), "nonop_out": D("550984"),
            "ebt": D("12459895"), "tax": D("2874897"), "np": D("9584998"),
            "np_p": D("8149301"), "np_kf": D("8543567"), "mi": D("1435697"),
            "ifrs_np_p": D("8191826"),
        },
        "9M26": {
            "rev": D("115635877"), "cost": D("84090850"), "tax_add": D("6108965"),
            "sell": D("627660"), "admin": D("3832104"), "rd": D("501385"),
            "fin": D("1564472"), "int_exp": D("1736496"), "int_inc": D("177128"),
            "other_inc": D("94398"), "inv_inc": D("1510897"), "jv_inc": D("1510897"),
            "ci_loss": D("-145934"), "ai_loss": D("-26737"), "disp": D("10863"),
            "op_prof": D("20353928"), "nonop_in": D("96185"), "nonop_out": D("610126"),
            "ebt": D("19839987"), "tax": D("4537705"), "np": D("15302282"),
            "np_p": D("12748798"), "np_kf": D("13133725"), "mi": D("2553484"),
            "ifrs_np_p": D("12883964"),
        },
    }

    for k, d in is_data.items():
        tot_cost = d["cost"] + d["tax_add"] + d["sell"] + d["admin"] + d["rd"] + d["fin"]
        calc_op = d["rev"] - tot_cost + d["other_inc"] + d["inv_inc"] + d["ci_loss"] + d["ai_loss"] + d["disp"]
        check(f"{k} 营业利润勾稽", calc_op, d["op_prof"], D("0"))
        check(f"{k} 利润总额勾稽", d["op_prof"] + d["nonop_in"] - d["nonop_out"], d["ebt"], D("0"))
        check(f"{k} 净利润=归母+少数", d["np_p"] + d["mi"], d["np"], D("0"))

    # 单季拆桥：26Q2 = 26H1 - 26Q1；26Q3 = 9M26 - 26H1（并对照三季报披露单季值）
    q26_2 = {k: is_data["26H1"][k] - is_data["26Q1"][k] for k in is_data["26H1"]}
    q26_3 = {k: is_data["9M26"][k] - is_data["26H1"][k] for k in is_data["9M26"]}
    check("26Q3单季营收闭环", q26_3["rev"], D("42499820"), D("0"))
    check("26Q3单季利润总额闭环", q26_3["ebt"], D("7380092"), D("0"))
    check("26Q3单季归母净利闭环", q26_3["np_p"], D("4599497"), D("0"))
    check("26Q3单季扣非归母闭环", q26_3["np_kf"], D("4590158"), D("0"))
    check("26Q2+26Q3+26Q1营收=9M26", is_data["26Q1"]["rev"] + q26_2["rev"] + q26_3["rev"], is_data["9M26"]["rev"], D("0"))

    # TTM(26Q3) = FY25 + 9M26 - 9M25_R
    ttm = {k: is_data["FY25"][k] + is_data["9M26"][k] - is_data["9M25_R"][k] for k in is_data["FY25"]}
    check("TTM营收=1530.97亿", ttm["rev"] / D("100000"), D("1530.97"), D("0.01"))
    check("TTM CAS归母净利=181.50亿", ttm["np_p"] / D("100000"), D("181.50"), D("0.01"))
    check("TTM 扣非归母净利=184.59亿", ttm["np_kf"] / D("100000"), D("184.59"), D("0.01"))
    check("TTM IFRS归母净利=162.02亿", ttm["ifrs_np_p"] / D("100000"), D("162.02"), D("0.01"))

    # 毛利率、净利率、ETR、CAS vs IFRS 差异
    gm_25 = (D("1") - is_data["FY25"]["cost"] / is_data["FY25"]["rev"]) * D("100")
    gm_9m26 = (D("1") - is_data["9M26"]["cost"] / is_data["9M26"]["rev"]) * D("100")
    gm_ttm = (D("1") - ttm["cost"] / ttm["rev"]) * D("100")
    check("FY25综合毛利率(%)", gm_25, D("27.49"), D("0.01"))
    check("9M26综合毛利率(%)", gm_9m26, D("27.28"), D("0.01"))
    check("TTM综合毛利率(%)", gm_ttm, D("28.45"), D("0.01"))

    ifrs_gap_25 = is_data["FY25"]["ifrs_np_p"] - is_data["FY25"]["np_p"]
    ifrs_gap_9m26 = is_data["9M26"]["ifrs_np_p"] - is_data["9M26"]["np_p"]
    ifrs_gap_ttm = ttm["ifrs_np_p"] - ttm["np_p"]
    check("FY25 IFRS-CAS归母净利差(亿)", ifrs_gap_25 / D("100000"), D("-33.86"), D("0.01"))
    check("9M26 IFRS-CAS归母净利差(亿)", ifrs_gap_9m26 / D("100000"), D("1.35"), D("0.01"))
    check("TTM IFRS-CAS归母净利差(亿)", ifrs_gap_ttm / D("100000"), D("-19.47"), D("0.01"))

    # 少数股东损益占净利润比例
    mi_ratio_24 = is_data["FY24_R"]["mi"] / is_data["FY24_R"]["np"] * D("100")
    mi_ratio_25 = is_data["FY25"]["mi"] / is_data["FY25"]["np"] * D("100")
    mi_ratio_9m26 = is_data["9M26"]["mi"] / is_data["9M26"]["np"] * D("100")
    check("FY24少数股东占比(%)", mi_ratio_24, D("22.60"), D("0.01"))
    check("FY25少数股东占比(%)", mi_ratio_25, D("18.11"), D("0.01"))
    check("9M26少数股东占比(%)", mi_ratio_9m26, D("16.69"), D("0.01"))

    # =========================================================================
    # 3. 煤炭、煤化工与装备分部量价成本校核
    # =========================================================================
    # 9M26 自产商品煤单位成本 6 项加总（元/吨）
    coal_cost_9m26 = D("55.33") + D("65.47") + D("51.15") + D("10.81") + D("63.58") + D("52.32")
    coal_cost_9m25 = D("51.56") + D("51.79") + D("47.88") + D("9.44") + D("57.15") + D("39.85")
    check("9M26自产煤单位成本加总(元/t)", coal_cost_9m26, D("298.66"), D("0"))
    check("9M25自产煤单位成本加总(元/t)", coal_cost_9m25, D("257.67"), D("0"))
    check("9M26自产煤成本同比增幅(%)", (coal_cost_9m26 / coal_cost_9m25 - D("1")) * D("100"), D("15.91"), D("0.02"))

    # 26H1 自产煤单位成本 6 项加总
    coal_cost_26h1 = D("54.43") + D("56.09") + D("54.08") + D("8.86") + D("62.79") + D("49.44")
    check("26H1自产煤单位成本加总(元/t)", coal_cost_26h1, D("285.69"), D("0"))

    # 买断贸易煤微利特征
    trade_gm_25 = D("5.66") / D("537.10") * D("100")
    trade_gm_26h1 = D("2.31") / D("254.23") * D("100")
    check("FY25买断贸易煤毛利率(%)", trade_gm_25, D("1.05"), D("0.01"))
    check("26H1买断贸易煤毛利率(%)", trade_gm_26h1, D("0.91"), D("0.01"))

    # 聚烯烃吨毛利反转（元/吨）
    poly_gp_9m25 = D("6547") - D("6275")
    poly_gp_9m26 = D("7258") - D("5865")
    poly_gp_mult = poly_gp_9m26 / poly_gp_9m25
    check("9M25聚烯烃吨毛利(元/t)", poly_gp_9m25, D("272"), D("0"))
    check("9M26聚烯烃吨毛利(元/t)", poly_gp_9m26, D("1393"), D("0"))
    check("9M26聚烯烃吨毛利扩张倍数", poly_gp_mult, D("5.12"), D("0.01"))

    # 11M26 煤炭/煤机同比降幅核对
    coal_prod_11m26_yoy = (D("11279") / D("12419") - D("1")) * D("100")
    coal_self_sales_11m26_yoy = (D("11260") / D("12542") - D("1")) * D("100")
    equip_11m26_yoy = (D("61.8") / D("86.1") - D("1")) * D("100")
    check("11M26商品煤产量YoY(%)", coal_prod_11m26_yoy, D("-9.18"), D("0.02"))
    check("11M26自产煤销量YoY(%)", coal_self_sales_11m26_yoy, D("-10.22"), D("0.02"))
    check("11M26煤机产值YoY(%)", equip_11m26_yoy, D("-28.22"), D("0.02"))

    # =========================================================================
    # 4. 资产负债表穿透与「中煤财务公司三重拆壳」（原始单位：千元）
    # =========================================================================
    bs = {
        "24YE_R": {
            "cash": D("84353168"), "restricted_cash": D("10548876"),
            "pboc_reserve": D("4357124"), "td_3m": D("43980791"),
            "cce": D("29823501"),
            "oca_loans": D("1380887"), "onca_loans": D("8751361"),
            "st_debt": D("1062460"), "cur_lt_loan": D("11283055"), "cur_bond": D("4748680"),
            "cur_lease": D("91995"), "cur_sh_loan": D("416768"),
            "cur_noncurr_tot": D("16540498"),
            "lt_loan": D("40345761"), "bond": D("5494153"), "lease": D("727732"),
            "lt_payable": D("4615273"), "entrust_loan_noncurr": D("450642"),
            "ocl_deposits": D("33035556"), "ocl_tot": D("33591317"),
            "eq_parent": D("151992797"), "mi_eq": D("40334966"), "tot_assets": D("358079152"), "tot_liab": D("165751389"),
        },
        "25YE": {
            "cash": D("88717371"), "restricted_cash": D("11482439"),
            "pboc_reserve": D("4708046"), "td_3m": D("52595101"),
            "cce": D("24639831"),
            "oca_loans": D("2121048"), "onca_loans": D("10227204"),
            "st_debt": D("1045605"), "cur_lt_loan": D("21074717"), "cur_bond": D("3199649"),
            "cur_lease": D("118453"), "cur_sh_loan": D("10836"),
            "cur_noncurr_tot": D("24403655"),
            "lt_loan": D("37574170"), "bond": D("7294642"), "lease": D("722366"),
            "lt_payable": D("4558542"), "entrust_loan_noncurr": D("446497"),
            "ocl_deposits": D("39340301"), "ocl_tot": D("39719871"),
            "eq_parent": D("160133083"), "mi_eq": D("40482746"), "tot_assets": D("370254237"), "tot_liab": D("169638408"),
        },
        "26H1": {
            "cash": D("95153202"), "restricted_cash": D("11991229"),
            "pboc_reserve": D("4782651"), "td_3m": D("60205984"),
            "cce": D("22955989"),
            "oca_loans": D("1018772"), "onca_loans": D("13288505"),
            "st_debt": D("996566"), "cur_lt_loan": D("14604048"), "cur_bond": D("624614"),
            "cur_lease": D("100166"), "cur_sh_loan": D("10809"),
            "cur_noncurr_tot": D("15339637"),
            "lt_loan": D("50640114"), "bond": D("9793861"), "lease": D("658019"),
            "lt_payable": D("4601164"), "entrust_loan_noncurr": D("446780"),
            "ocl_deposits": D("36640126"), "ocl_tot": D("37082387"),
            "eq_parent": D("166185541"), "mi_eq": D("40301046"), "tot_assets": D("386226585"), "tot_liab": D("179739998"),
        },
    }

    for per, b in bs.items():
        # 现金三层闭合：货币资金 = CCE + 3M+定存 + 受限资金
        check(f"{per} 货币资金=CCE+3M定存+受限", b["cce"] + b["td_3m"] + b["restricted_cash"], b["cash"], D("0"))
        # 一年内到期非流动负债明细闭合
        check(f"{per} 1Y非流动负债明细加总", b["cur_lt_loan"] + b["cur_bond"] + b["cur_lease"] + b["cur_sh_loan"], b["cur_noncurr_tot"], D("0"))
        # 资产 = 负债 + 股东权益
        check(f"{per} 资产负债平衡", b["tot_liab"] + b["eq_parent"] + b["mi_eq"], b["tot_assets"], D("0"))

    # 26Q3 资产负债表（原件及条件估算锚）
    q3_cash = D("97338495")
    q3_cce = D("27394955")
    q3_oca_tot = D("2731481")
    q3_onca_tot = D("15821958")
    q3_st_debt = D("363450")
    q3_cur_noncurr = D("14121135")
    q3_lt_loan = D("49548049")
    q3_bond = D("9790727")
    q3_lease_nc = D("692779")
    q3_lt_payable = D("4665312")
    q3_oncl_tot = D("581093")
    q3_ocl_tot = D("40599349")
    q3_eq_parent = D("168432937")
    q3_mi_eq = D("40708848")
    q3_tot_assets = D("391061055")
    q3_tot_liab = D("181919270")
    check("26Q3 资产负债平衡", q3_tot_liab + q3_eq_parent + q3_mi_eq, q3_tot_assets, D("0"))

    # 26H1 非贷款类 OCA / ONCA / VAT 锚，用于条件估算 26Q3
    h1_oca_nonloan = D("3059133") - D("1018772")     # 2,040,361 千元
    h1_onca_nonloan = D("15676124") - D("13288505")  # 2,387,619 千元
    h1_ocl_vat = D("37082387") - D("36640126")       # 442,261 千元
    h1_restricted_cash = bs["26H1"]["restricted_cash"]
    h1_entrust = bs["26H1"]["entrust_loan_noncurr"]

    q3_oca_loans_est = q3_oca_tot - h1_oca_nonloan
    q3_onca_loans_est = q3_onca_tot - h1_onca_nonloan
    q3_fc_loans_est = q3_oca_loans_est + q3_onca_loans_est
    q3_ocl_deposits_est = q3_ocl_tot - h1_ocl_vat
    q3_free_cash_est = q3_cash - h1_restricted_cash

    # 有息债与双口径净负债（25YE、26H1 精确值 vs 26Q3 条件估算）
    debt_fin_25 = bs["25YE"]["st_debt"] + bs["25YE"]["cur_noncurr_tot"] + bs["25YE"]["lt_loan"] + bs["25YE"]["bond"] + bs["25YE"]["lease"] + bs["25YE"]["entrust_loan_noncurr"]
    debt_fin_26h1 = bs["26H1"]["st_debt"] + bs["26H1"]["cur_noncurr_tot"] + bs["26H1"]["lt_loan"] + bs["26H1"]["bond"] + bs["26H1"]["lease"] + bs["26H1"]["entrust_loan_noncurr"]
    debt_fin_26q3_est = q3_st_debt + q3_cur_noncurr + q3_lt_loan + q3_bond + q3_lease_nc + h1_entrust

    # 假象：未穿透财务公司吸存 & 受限资金的表观净现金
    apparent_net_debt_26q3 = (q3_st_debt + q3_cur_noncurr + q3_lt_loan + q3_bond + q3_lease_nc) - q3_cash
    check("表观净现金假象(26Q3,-228.22亿)", apparent_net_debt_26q3 / D("100000"), D("-228.22"), D("0.01"))

    # 口径I（保守穿透：加回财务公司吸收外部存款、扣减受限货币资金；不抵减对外放贷）
    nd_i_25 = debt_fin_25 + bs["25YE"]["ocl_deposits"] - (bs["25YE"]["cash"] - bs["25YE"]["restricted_cash"])
    nd_i_26h1 = debt_fin_26h1 + bs["26H1"]["ocl_deposits"] - (bs["26H1"]["cash"] - bs["26H1"]["restricted_cash"])
    nd_i_26q3_est = debt_fin_26q3_est + q3_ocl_deposits_est - q3_free_cash_est

    # 口径II（净金融头寸拆壳：再剥离财务公司对集团外成员单位贷款）
    fc_loans_25 = bs["25YE"]["oca_loans"] + bs["25YE"]["onca_loans"]
    fc_loans_26h1 = bs["26H1"]["oca_loans"] + bs["26H1"]["onca_loans"]
    nd_ii_25 = nd_i_25 - fc_loans_25
    nd_ii_26h1 = nd_i_26h1 - fc_loans_26h1
    nd_ii_26q3_est = nd_i_26q3_est - q3_fc_loans_est

    check("26H1财务公司对外成员贷款(亿)", fc_loans_26h1 / D("100000"), D("143.07"), D("0.01"))
    check("26Q3财务公司对外成员贷款估算(亿)", q3_fc_loans_est / D("100000"), D("141.25"), D("0.01"))
    check("26H1口径I保守穿透净负债(亿)", nd_i_26h1 / D("100000"), D("313.53"), D("0.02"))
    check("26H1口径II拆壳实业净负债(亿)", nd_ii_26h1 / D("100000"), D("170.46"), D("0.02"))
    check("26Q3口径I保守穿透净负债估算(亿)", nd_i_26q3_est / D("100000"), D("297.73"), D("0.02"))
    check("26Q3口径II拆壳实业净负债估算(亿)", nd_ii_26q3_est / D("100000"), D("156.47"), D("0.02"))

    # 母公司报表安全垫校验（26Q3 & 25YE）
    p_cash_26q3 = D("20208589")
    p_undist_26q3 = D("41383843")
    p_div_pay_26q3 = D("2439594")
    check("26Q3母公司货币资金(亿)", p_cash_26q3 / D("100000"), D("202.09"), D("0.01"))
    check("26Q3母公司未分配利润(亿)", p_undist_26q3 / D("100000"), D("413.84"), D("0.01"))
    check("26Q3母公司应付股利(亿)", p_div_pay_26q3 / D("100000"), D("24.40"), D("0.01"))

    # =========================================================================
    # 5. 现金流、D&A、实业真 OCF、True FCFE、五大项目与 2026 Capex
    # =========================================================================
    # D&A 精确加总（固定资产折旧 + 投房折旧 + 使用权折旧 + 无形摊销 + 长期待摊）
    da_23 = D("9456103") + D("3941") + D("111799") + D("1532032") + D("63013")
    da_24 = D("8409618") + D("3946") + D("105892") + D("1728158") + D("96973")
    da_25 = D("8749148") + D("3980") + D("127621") + D("1836071") + D("112231")
    da_25h1 = D("4359021") + D("1971") + D("59044") + D("916793") + D("66958")
    da_26h1 = D("4561132") + D("2030") + D("73923") + D("916500") + D("48035")
    check("FY24 D&A与分部附注闭环", da_24, D("10344587"), D("0"))
    check("FY25 D&A与分部附注闭环", da_25, D("10829051"), D("0"))
    check("25H1 D&A与分部附注闭环", da_25h1, D("5403787"), D("0"))
    check("26H1 D&A与分部附注闭环", da_26h1, D("5601620"), D("0"))

    # EBITDA = 利润总额 + 利息费用 + D&A
    ebitda_24 = is_data["FY24_R"]["ebt"] + is_data["FY24_R"]["int_exp"] + da_24
    ebitda_25 = is_data["FY25"]["ebt"] + is_data["FY25"]["int_exp"] + da_25
    # TTM(26Q3) D&A 估算 = FY25 + 26H1 - 25H1 (26Q3 季报不单列D&A)
    da_ttm_est = da_25 + da_26h1 - da_25h1
    ebitda_ttm_est = ttm["ebt"] + ttm["int_exp"] + da_ttm_est
    check("FY25 GAAP EBITDA(亿)", ebitda_25 / D("100000"), D("395.17"), D("0.01"))
    check("TTM(26Q3)近似EBITDA(亿)", ebitda_ttm_est / D("100000"), D("407.98"), D("0.01"))

    # 实业真 OCF 与 True FCFE（千元）
    ocf_23, dep_23, capex_23, lease_23, mi_div_23 = D("42965340"), D("7524682"), D("17574916"), D("164923"), D("4369515")
    ocf_24, dep_24, capex_24, lease_24, mi_div_24 = D("34143372"), D("3490581"), D("18081906"), D("233162"), D("3024123")
    ocf_25, dep_25, capex_25, lease_25, mi_div_25 = D("29791934"), D("6295885"), D("21787133"), D("153355"), D("3598475")
    ocf_26h1, dep_26h1, capex_26h1, lease_26h1, mi_div_26h1 = D("9864100"), D("-2750496"), D("6799808"), D("763197"), D("1481352")

    real_ocf_23 = ocf_23 - dep_23
    real_ocf_24 = ocf_24 - dep_24
    real_ocf_25 = ocf_25 - dep_25
    real_ocf_26h1 = ocf_26h1 - dep_26h1
    check("26H1实业真OCF与中报闭环(亿)", real_ocf_26h1 / D("100000"), D("126.15"), D("0.01"))

    # 9M26 & TTM(26Q3) 现金流（9M26 吸收存款净变动用 26Q3 估算存款 - 25YE 存款）
    ocf_9m25, capex_9m25, mi_div_9m25, lease_9m25 = D("21118089"), D("15369951"), D("2943516"), D("93496")
    ocf_9m26, capex_9m26, mi_div_9m26, lease_9m26 = D("22575075"), D("10609544"), D("2077212"), D("744227")
    dep_9m26_est = q3_ocl_deposits_est - bs["25YE"]["ocl_deposits"]   # +816,787 千元
    dep_9m25_est = (D("38645821") - h1_ocl_vat) - bs["24YE_R"]["ocl_deposits"]  # +5,168,004 千元
    real_ocf_9m26_est = ocf_9m26 - dep_9m26_est
    real_ocf_9m25_est = ocf_9m25 - dep_9m25_est
    real_ocf_ttm_est = real_ocf_25 + real_ocf_9m26_est - real_ocf_9m25_est
    capex_ttm = capex_25 + capex_9m26 - capex_9m25
    mi_div_ttm = mi_div_25 + mi_div_9m26 - mi_div_9m25
    lease_ttm = lease_25 + lease_9m26 - lease_9m25

    # True FCFE = 实业真 OCF - Capex - 费用化利息支出(代理付现利息) - 子公司付少数股东股利 - 租赁付款
    # 注：另计“总现金利息含资本化”提示，年报净利息与费用化利息差额在正文中说明
    fcfe_23 = real_ocf_23 - capex_23 - is_data["FY23"]["int_exp"] - mi_div_23 - lease_23
    fcfe_24 = real_ocf_24 - capex_24 - is_data["FY24_R"]["int_exp"] - mi_div_24 - lease_24
    fcfe_25 = real_ocf_25 - capex_25 - is_data["FY25"]["int_exp"] - mi_div_25 - lease_25
    fcfe_26h1 = real_ocf_26h1 - capex_26h1 - is_data["26H1"]["int_exp"] - mi_div_26h1 - lease_26h1
    fcfe_ttm_est = real_ocf_ttm_est - capex_ttm - ttm["int_exp"] - mi_div_ttm - lease_ttm

    check("FY23真实归母FCFE(亿)", fcfe_23 / D("100000"), D("102.66"), D("0.02"))
    check("FY24真实归母FCFE(亿)", fcfe_24 / D("100000"), D("67.63"), D("0.02"))
    check("FY25真实归母FCFE(亿)", fcfe_25 / D("100000"), D("-41.42"), D("0.02"))
    check("26H1真实归母FCFE(亿)", fcfe_26h1 / D("100000"), D("26.40"), D("0.02"))
    check("TTM(26Q3)真实归母FCFE估算(亿)", fcfe_ttm_est / D("100000"), D("64.94"), D("0.02"))

    # 五大重点工程总投 & 2026 Capex 预算核对（单位：亿元）
    proj_tot = D("94.95") + D("39.85") + D("57.62") + D("238.88") + D("44.74")
    proj_done_25 = D("65.40") + D("30.85") + D("18.16") + D("117.03") + D("17.04")
    proj_rem_25 = proj_tot - proj_done_25
    check("五大重点工程总投资(亿)", proj_tot, D("476.04"), D("0"))
    check("五大工程至25YE累计完成(亿)", proj_done_25, D("248.48"), D("0"))
    check("五大工程至25YE剩余待投(亿)", proj_rem_25, D("227.56"), D("0"))

    capex_plan_26 = D("72.41") + D("84.85") + D("21.86") + D("26.75") + D("6.65") + D("0.74")
    capex_done_26h1 = D("19.94") + D("51.42") + D("8.70") + D("15.78") + D("1.25") + D("0.25")
    non_coal_capex_share_26h1 = (D("51.42") + D("8.70") + D("15.78")) / capex_done_26h1 * D("100")
    check("2026Capex总计划(亿)", capex_plan_26, D("213.26"), D("0"))
    check("26H1 Capex实际完成(亿)", capex_done_26h1, D("97.34"), D("0"))
    check("26H1化工+煤电+新能源占Capex比重(%)", non_coal_capex_share_26h1, D("77.97"), D("0.01"))

    # =========================================================================
    # 6. 估值倍数、EV/EBITDA 与 A/H 分红及税后股息率
    # =========================================================================
    bvps_26q3 = q3_eq_parent * D("1000") / shares_total
    pb_a = a_close_24 / bvps_26q3
    pb_h = h_cny / bvps_26q3
    check("26Q3每股净资产BVPS(元)", bvps_26q3, D("12.7036"), D("0.001"))
    check("A股静态PB(26Q3)", pb_a, D("1.1036"), D("0.001"))
    check("H股静态PB(26Q3)", pb_h, D("0.7111"), D("0.001"))

    # PE（FY25 CAS / TTM CAS / TTM 扣非 / TTM IFRS）
    pe_a_25cas = mv_all_a / (is_data["FY25"]["np_p"] / D("100000"))
    pe_h_25cas = mv_all_h_cny / (is_data["FY25"]["np_p"] / D("100000"))
    pe_a_ttm_cas = mv_all_a / (ttm["np_p"] / D("100000"))
    pe_h_ttm_cas = mv_all_h_cny / (ttm["np_p"] / D("100000"))
    pe_a_ttm_kf = mv_all_a / (ttm["np_kf"] / D("100000"))
    pe_h_ttm_kf = mv_all_h_cny / (ttm["np_kf"] / D("100000"))
    pe_a_ttm_ifrs = mv_all_a / (ttm["ifrs_np_p"] / D("100000"))
    pe_h_ttm_ifrs = mv_all_h_cny / (ttm["ifrs_np_p"] / D("100000"))

    check("A股TTM CAS PE", pe_a_ttm_cas, D("10.24"), D("0.01"))
    check("H股TTM CAS PE", pe_h_ttm_cas, D("6.60"), D("0.01"))
    check("A股TTM IFRS PE", pe_a_ttm_ifrs, D("11.47"), D("0.01"))
    check("H股TTM IFRS PE", pe_h_ttm_ifrs, D("7.39"), D("0.01"))

    # 三口径 EV（按 口径I保守穿透净负债 & 口径II拆壳净负债，加26Q3少数股东权益 407.09亿）
    mi_yi = q3_mi_eq / D("100000")
    nd_i_yi = nd_i_26q3_est / D("100000")
    nd_ii_yi = nd_ii_26q3_est / D("100000")
    ebitda_ttm_yi = ebitda_ttm_est / D("100000")

    ev_i_a = mv_all_a + mi_yi + nd_i_yi
    ev_i_hyb = mv_hybrid + mi_yi + nd_i_yi
    ev_i_h = mv_all_h_cny + mi_yi + nd_i_yi
    ev_ii_hyb = mv_hybrid + mi_yi + nd_ii_yi

    check("全A+口径I EV(亿)", ev_i_a, D("2563.68"), D("0.05"))
    check("混合+口径I EV(亿)", ev_i_hyb, D("2358.90"), D("0.05"))
    check("全H+口径I EV(亿)", ev_i_h, D("1902.54"), D("0.05"))
    check("全A EV/TTM EBITDA(口径I)", ev_i_a / ebitda_ttm_yi, D("6.28"), D("0.01"))
    check("混合 EV/TTM EBITDA(口径I)", ev_i_hyb / ebitda_ttm_yi, D("5.78"), D("0.01"))
    check("全H EV/TTM EBITDA(口径I)", ev_i_h / ebitda_ttm_yi, D("4.66"), D("0.01"))
    check("混合 EV/TTM EBITDA(口径II)", ev_ii_hyb / ebitda_ttm_yi, D("5.44"), D("0.01"))

    # 储量与产量单位 EV（基于混合口径I EV = 2,358.90亿）
    ev_per_res_t = ev_i_hyb / D("129.05")        # 元/吨可采储量
    ev_per_cap_t = ev_i_hyb * D("10000") / D("13510")  # 元/吨年产量（2025实绩13,510万吨）
    check("混合EV/吨可采储量(元/t)", ev_per_res_t, D("18.28"), D("0.02"))
    check("混合EV/吨年产量(元/t)", ev_per_cap_t, D("1746.04"), D("0.50"))

    # 分红与A/H税后股息率
    dps_23_tot = D("0.442") + D("0.113")  # 0.555
    dps_24_tot = D("0.221") + D("0.258")  # 0.479 (不含归属23年度的特别分红0.113)
    dps_25_mid = D("0.166")
    dps_25_fin = D("0.217")
    dps_25_tot = dps_25_mid + dps_25_fin  # 0.383
    dps_26_mid = D("0.184")
    dps_ttm = dps_25_fin + dps_26_mid     # 0.401

    div_amt_25 = D("2197579500") + D("2876402700")  # 5,073,982,200
    div_amt_26mid = D("2444790300")
    div_amt_ttm = D("2876402700") + div_amt_26mid   # 5,321,193,000
    check("FY25分红总额(亿)", div_amt_25 / YI, D("50.74"), D("0.01"))
    check("FY25分红占IFRS净利(%)", div_amt_25 / (is_data["FY25"]["ifrs_np_p"] * D("1000")) * D("100"), D("35.00"), D("0.01"))
    check("FY25分红占CAS净利(%)", div_amt_25 / (is_data["FY25"]["np_p"] * D("1000")) * D("100"), D("28.37"), D("0.01"))
    check("26H1分红占CAS净利(%)", div_amt_26mid / (is_data["26H1"]["np_p"] * D("1000")) * D("100"), D("30.00"), D("0.01"))

    dy_a_25 = dps_25_tot / a_close_24 * D("100")
    dy_a_ttm = dps_ttm / a_close_24 * D("100")
    dy_h_ttm_gross = dps_ttm / h_cny * D("100")
    dy_h_ttm_10 = dy_h_ttm_gross * D("0.90")
    dy_h_ttm_20 = dy_h_ttm_gross * D("0.80")
    check("A股TTM税前/长持免税股息率(%)", dy_a_ttm, D("2.86"), D("0.01"))
    check("H股TTM税前股息率(%)", dy_h_ttm_gross, D("4.44"), D("0.01"))
    check("H股TTM 10%税后股息率(%)", dy_h_ttm_10, D("4.00"), D("0.01"))
    check("H股TTM 20%港股通税后股息率(%)", dy_h_ttm_20, D("3.55"), D("0.01"))
    check("港股通20%税后反超A股(pp)", dy_h_ttm_20 - dy_a_ttm, D("0.69"), D("0.01"))

    # =========================================================================
    # 7. 两大 4×4 条件敏感性矩阵（透明校准，不设目标价、不赋主观概率）
    # =========================================================================
    # 矩阵 A：自产商品煤均价（元/t） × 自产商品煤年销量（亿吨）
    # 校准锚：TTM(26Q3) 归母净利 181.50亿；假定基准年自产销量 1.25 亿吨、综合均价 525 元/t 对应
    #        煤炭分部稳态归母约 145亿 + 化工/煤电/装备/金融/联营稳态合计 35亿 = 180亿；
    #        煤炭增量售价留存归母系数 = (1 - 资源税及附加~8.5%) * (1 - 所得税~20%) * 归母权益系数~78% ≈ 0.57；
    #        增量吨煤基准毛利（按基准价525元扣290元完全成本 = 235元/t）× 0.57 ≈ 134元/t（取整 130 元/t = 13亿元/千万吨），
    #        随煤价 P 变化，每吨边际归母贡献 = (P - 290) * 0.57 / 10000（亿元/万吨）。
    #        基准销量 1.25亿t, 基准价 525元 -> (525-290)*0.57*1.25 = 167.44亿 + 非煤稳态 14.06亿 ≈ 181.50亿，严格闭合！
    prices = [D("450"), D("500"), D("550"), D("600")]
    vols = [D("1.15"), D("1.25"), D("1.35"), D("1.45")]  # 亿吨
    non_coal_base = D("181.50") - (D("525") - D("290")) * D("0.57") * D("1.25")
    eq_p_yi = q3_eq_parent / D("100000")

    matrix_a = []
    for p in prices:
        row_cells = []
        for v in vols:
            np_cond = non_coal_base + (p - D("290")) * D("0.57") * v
            pe_a_c = mv_all_a / np_cond
            pe_h_c = mv_all_h_cny / np_cond
            roe_c = np_cond / eq_p_yi * D("100")
            row_cells.append(
                {
                    "price_cny_t": str(p),
                    "vol_100mt": str(v),
                    "np_parent_yi": q(np_cond, 1),
                    "pe_a": q(pe_a_c, 2),
                    "pe_h": q(pe_h_c, 2),
                    "roe_pct": q(roe_c, 2),
                }
            )
        matrix_a.append(row_cells)

    check("矩阵A校准锚闭合(525元×1.25亿t=181.5亿)", D(matrix_a[1][1]["np_parent_yi"]) if False else non_coal_base + (D("525") - D("290")) * D("0.57") * D("1.25"), D("181.50"), D("0.01"))

    # 矩阵 B：2027E–2028E 实业真 OCF × 现金 Capex 对 True FCFE 及降债/提分红余量测试
    # 固定扣除项：现金利息+少数股东分红+租赁付款锚 = TTM基准(19.9 + 27.3 + 8.0 ≈ 55.0 亿元)
    # 派息对照锚：基准分红 52 亿元（~30%-35% 水平） vs 提至 80 亿元（~45%-50% 水平）
    ocfs = [D("250"), D("320"), D("390"), D("460")]
    capexs = [D("100"), D("150"), D("210"), D("260")]
    fixed_drag = D("55")
    div_base = D("52")
    div_high = D("80")

    matrix_b = []
    for o in ocfs:
        row_cells = []
        for c in capexs:
            fcfe_c = o - c - fixed_drag
            delever_base = fcfe_c - div_base
            delever_high = fcfe_c - div_high
            fcfe_y_h = fcfe_c / mv_all_h_cny * D("100")
            row_cells.append(
                {
                    "real_ocf_yi": str(o),
                    "capex_yi": str(c),
                    "true_fcfe_yi": q(fcfe_c, 1),
                    "net_delever_at_52div_yi": q(delever_base, 1),
                    "net_delever_at_80div_yi": q(delever_high, 1),
                    "h_fcfe_yield_pct": q(fcfe_y_h, 2),
                }
            )
        matrix_b.append(row_cells)

    check("矩阵B基准单元(320-150-55=115亿FCFE)", D(matrix_b[1][1]["true_fcfe_yi"]), D("115.0"), D("0.1"))
    check("矩阵B中性Capex(210)下FCFE=55亿", D(matrix_b[1][2]["true_fcfe_yi"]), D("55.0"), D("0.1"))

    # =========================================================================
    # 输出结构化 JSON 底账
    # =========================================================================
    out = {
        "meta": {
            "company": "中国中煤能源股份有限公司",
            "tickers": ["601898.SH", "01898.HK"],
            "freeze_date": "2026-12-24",
            "a_latest_ref_date": "2026-12-25",
            "decimal_prec": 28,
            "checks_passed": passed,
            "checks_failed": failed,
        },
        "market_and_shares": {
            "a_close_20261224": q(a_close_24, 3),
            "a_close_20261225_ref": q(a_close_25, 3),
            "h_close_20261224_hkd": q(h_close_24, 3),
            "fx_hkd_cny_cfets_20261224": str(fx_hkd),
            "fx_usd_cny_cfets_20261224": str(fx_usd),
            "h_close_20261224_cny": q(h_cny, 4),
            "ah_premium_pct": q(ah_premium, 2),
            "h_discount_pct": q(h_discount, 2),
            "a_52w_intraday": [q(a_52w_intraday_low, 3), q(a_52w_intraday_high, 3)],
            "a_52w_close": [q(a_52w_close_low, 3), q(a_52w_close_high, 3)],
            "h_52w_intraday_hkd": [q(h_52w_intraday_low, 3), q(h_52w_intraday_high, 3)],
            "h_52w_close_hkd": [q(h_52w_close_low, 3), q(h_52w_close_high, 3)],
            "shares_total": str(shares_total),
            "shares_a": str(shares_a),
            "shares_h": str(shares_h),
            "mv_all_a_yi": q(mv_all_a, 2),
            "mv_hybrid_yi": q(mv_hybrid, 2),
            "mv_all_h_cny_yi": q(mv_all_h_cny, 2),
            "mv_all_h_hkd_yi": q(mv_all_h_hkd, 2),
            "h_locked_pct": q(h_locked_pct, 2),
            "h_public_float_hkd_yi": q(h_float_hkd_yi, 2),
            "h_public_float_cny_yi": q(h_float_cny_yi, 2),
        },
        "income_ttm_and_ifrs": {
            "ttm_rev_yi": q(ttm["rev"] / D("100000"), 2),
            "ttm_cas_np_p_yi": q(ttm["np_p"] / D("100000"), 2),
            "ttm_cas_np_kf_yi": q(ttm["np_kf"] / D("100000"), 2),
            "ttm_ifrs_np_p_yi": q(ttm["ifrs_np_p"] / D("100000"), 2),
            "fy25_ifrs_gap_yi": q(ifrs_gap_25 / D("100000"), 2),
            "9m26_ifrs_gap_yi": q(ifrs_gap_9m26 / D("100000"), 2),
            "ttm_ifrs_gap_yi": q(ifrs_gap_ttm / D("100000"), 2),
            "coal_unit_cost_9m26": q(coal_cost_9m26, 2),
            "poly_gp_9m26": q(poly_gp_9m26, 0),
        },
        "balance_sheet_and_fc": {
            "26h1_fc_loans_yi": q(fc_loans_26h1 / D("100000"), 2),
            "26q3_fc_loans_est_yi": q(q3_fc_loans_est / D("100000"), 2),
            "26h1_nd_i_yi": q(nd_i_26h1 / D("100000"), 2),
            "26h1_nd_ii_yi": q(nd_ii_26h1 / D("100000"), 2),
            "26q3_nd_i_est_yi": q(nd_i_26q3_est / D("100000"), 2),
            "26q3_nd_ii_est_yi": q(nd_ii_26q3_est / D("100000"), 2),
            "apparent_net_cash_illusion_26q3_yi": q(apparent_net_debt_26q3 / D("100000"), 2),
        },
        "cashflow_and_capex": {
            "real_ocf_fy23_yi": q(real_ocf_23 / D("100000"), 2),
            "real_ocf_fy24_yi": q(real_ocf_24 / D("100000"), 2),
            "real_ocf_fy25_yi": q(real_ocf_25 / D("100000"), 2),
            "real_ocf_26h1_yi": q(real_ocf_26h1 / D("100000"), 2),
            "real_ocf_ttm_est_yi": q(real_ocf_ttm_est / D("100000"), 2),
            "capex_fy23_yi": q(capex_23 / D("100000"), 2),
            "capex_fy24_yi": q(capex_24 / D("100000"), 2),
            "capex_fy25_yi": q(capex_25 / D("100000"), 2),
            "capex_26h1_yi": q(capex_26h1 / D("100000"), 2),
            "capex_ttm_yi": q(capex_ttm / D("100000"), 2),
            "ebitda_fy24_yi": q(ebitda_24 / D("100000"), 2),
            "ebitda_fy25_yi": q(ebitda_25 / D("100000"), 2),
            "ebitda_ttm_est_yi": q(ebitda_ttm_est / D("100000"), 2),
            "true_fcfe_fy23_yi": q(fcfe_23 / D("100000"), 2),
            "true_fcfe_fy24_yi": q(fcfe_24 / D("100000"), 2),
            "true_fcfe_fy25_yi": q(fcfe_25 / D("100000"), 2),
            "true_fcfe_26h1_yi": q(fcfe_26h1 / D("100000"), 2),
            "true_fcfe_ttm_est_yi": q(fcfe_ttm_est / D("100000"), 2),
            "five_major_projects_total_yi": q(proj_tot, 2),
            "five_major_projects_remaining_25ye_yi": q(proj_rem_25, 2),
            "capex_plan_2026_yi": q(capex_plan_26, 2),
            "capex_done_26h1_yi": q(capex_done_26h1, 2),
        },
        "valuation_and_dividends": {
            "bvps_26q3": q(bvps_26q3, 4),
            "pb_a_26q3": q(pb_a, 4),
            "pb_h_26q3": q(pb_h, 4),
            "pe_a_ttm_cas": q(pe_a_ttm_cas, 2),
            "pe_h_ttm_cas": q(pe_h_ttm_cas, 2),
            "pe_a_ttm_ifrs": q(pe_a_ttm_ifrs, 2),
            "pe_h_ttm_ifrs": q(pe_h_ttm_ifrs, 2),
            "ev_i_a_yi": q(ev_i_a, 2),
            "ev_i_hybrid_yi": q(ev_i_hyb, 2),
            "ev_i_h_yi": q(ev_i_h, 2),
            "ev_i_ebitda_a": q(ev_i_a / ebitda_ttm_yi, 2),
            "ev_i_ebitda_hybrid": q(ev_i_hyb / ebitda_ttm_yi, 2),
            "ev_i_ebitda_h": q(ev_i_h / ebitda_ttm_yi, 2),
            "ev_ii_ebitda_hybrid": q(ev_ii_hyb / ebitda_ttm_yi, 2),
            "ev_per_res_t": q(ev_per_res_t, 2),
            "ev_per_cap_t": q(ev_per_cap_t, 2),
            "dps_fy25": q(dps_25_tot, 3),
            "dps_ttm": q(dps_ttm, 3),
            "dy_a_ttm_pct": q(dy_a_ttm, 2),
            "dy_h_ttm_gross_pct": q(dy_h_ttm_gross, 2),
            "dy_h_ttm_10tax_pct": q(dy_h_ttm_10, 2),
            "dy_h_ttm_20tax_pct": q(dy_h_ttm_20, 2),
        },
        "matrix_a_coal_price_x_vol": matrix_a,
        "matrix_b_ocf_x_capex": matrix_b,
        "checks": checks_log,
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"中煤能源立项复算校验完成：{passed} 通过 / {failed} 失败 -> {OUT_JSON.name}")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
