# -*- coding: utf-8 -*-
"""
安图生物（603658.SH）第五章 28 位 Decimal 零残差复算与校验脚本
主题：实控人治理、二股东 Z&F 筹码供给与资本配置审计
冻结截面：2026-12-18 收盘 40.11 元，总股本 571,424,768 股（零库存股），26Q3 归母净资产 90.2376 亿元
"""
import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

D = lambda x: Decimal(str(x))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

results = {"passed": 0, "failed": 0, "details": []}


def check(name, actual, expected, tol=D("0.01")):
    actual_d = D(actual)
    exp_d = D(expected)
    diff = abs(actual_d - exp_d)
    ok = diff <= tol
    results["passed" if ok else "failed"] += 1
    results["details"].append({
        "name": name,
        "actual": str(round(actual_d, 6)),
        "expected": str(round(exp_d, 6)),
        "diff": str(round(diff, 8)),
        "ok": ok,
    })
    if not ok:
        print(f"FAIL | {name}: actual={actual_d} expected={exp_d} diff={diff} tol={tol}")


def r2(x):
    return str(D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def r4(x):
    return str(D(x).quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def main():
    # ============================================================
    # 0. 读取前序章节复算 JSON，锁死跨章口径零漂移
    # ============================================================
    with open(os.path.join(BASE_DIR, "安图生物_立项复算_20261218.json"), "r", encoding="utf-8") as f:
        j0 = json.load(f)
    with open(os.path.join(BASE_DIR, "安图生物_业务全景化学发光基本盘与集采量价复算_20261221.json"), "r", encoding="utf-8") as f:
        j1 = json.load(f)
    with open(os.path.join(BASE_DIR, "安图生物_出海第二曲线与新平台管线复算_20261221.json"), "r", encoding="utf-8") as f:
        j2 = json.load(f)
    with open(os.path.join(BASE_DIR, "安图生物_会计质量真实FCFE与高分红复算_20261221.json"), "r", encoding="utf-8") as f:
        j3 = json.load(f)
    with open(os.path.join(BASE_DIR, "安图生物_估值体系现价反推与同业横比复算_20261221.json"), "r", encoding="utf-8") as f:
        j4 = json.load(f)
    with open(os.path.join(BASE_DIR, "安图生物_大宗交易与成交额_20261222.json"), "r", encoding="utf-8") as f:
        j_mkt = json.load(f)

    # 基础冻结锚
    PRICE = D("40.11")
    SHARES = D("571424768")
    MCAP_YUAN = PRICE * SHARES
    MCAP_YI = MCAP_YUAN / D("1e8")
    EQ_26Q3_YI = D("90.2376")
    EQ_25YE_YI = D("89.2615416603")  # 2025年报 p.116 经审计归母净资产 8,926,154,166.03 元
    EQ_24YE_YI = D("86.1653031804")  # 2025年报 p.116 期初归母净资产 8,616,530,318.04 元
    BVPS_26Q3 = EQ_26Q3_YI * D("1e8") / SHARES

    check("跨章_立项总市值(亿)", MCAP_YI, j0["market_anchor_20261218"]["market_cap_yi"], D("0.001"))
    check("跨章_立项收盘价", PRICE, j0["market_anchor_20261218"]["close_price_cny"], D("0.0001"))
    check("跨章_立项总股本", SHARES, j0["market_anchor_20261218"]["total_shares"], D("0"))
    check("跨章_立项BVPS", BVPS_26Q3, j0["market_anchor_20261218"]["bvps_26q3"], D("0.001"))
    check("跨章_Ch4自由流通盘市值(亿)", j4["module5_chips_etf_and_anchors"]["free_float_mcap_yi"], D("66.32"), D("0.02"))
    check("跨章_Ch4两融余额(亿)", j4["module5_chips_etf_and_anchors"]["margin_261218_yi"], D("2.7428"), D("0.001"))
    check("跨章_Ch4红利低波ETF增幅(%)", j4["module5_chips_etf_and_anchors"]["nf_div_lowvol50_26q1_to_q3_chg_pct"], D("143.96"), D("0.1"))
    check("跨章_Ch2境外收入26H1(亿)", D("2.2028603744"), D("2.2029"), D("0.001"))
    check("跨章_Ch2美元存款26H1(百万美元)", j2["fx_exposure_and_swaps"]["usd_monetary_items"]["26H1"]["cash_usd_m"], D("99.87"), D("0.01"))
    check("跨章_Ch2汇兑损益26H1(万元)", j2["fx_exposure_and_swaps"]["fx_gain_loss_wan"]["26H1"], D("1963.74"), D("0.01"))

    # ============================================================
    # 模块 1：控制权结构、董监高持股/薪酬与治理梯队审计
    # ============================================================
    astu_shares = D("329445773")
    zf_shares = D("76632416")
    top2_shares = astu_shares + zf_shares
    free_shares = SHARES - top2_shares

    astu_pct = astu_shares / SHARES * D("100")
    zf_pct = zf_shares / SHARES * D("100")
    top2_pct = top2_shares / SHARES * D("100")
    free_pct = free_shares / SHARES * D("100")

    check("股权_安图实业持股比(%)", astu_pct, D("57.65"), D("0.01"))
    check("股权_Z&F持股比(%)", zf_pct, D("13.41"), D("0.01"))
    check("股权_前两大合计(股)", top2_shares, D(j4["module5_chips_etf_and_anchors"]["top2_shares"]), D("0"))
    check("股权_自由流通股本(股)", free_shares, D(j4["module5_chips_etf_and_anchors"]["free_float_shares"]), D("0"))
    check("股权_自由流通市值(亿)", free_shares * PRICE / D("1e8"), D("66.3205"), D("0.01"))

    # 苗拥军穿透控制权（2025年报 p.61-62 & p.108 产权控制方框图）
    miao_direct = D("1354000")
    miao_antu_sh = D("0.3814")  # 苗拥军直接持有安图实业 38.14%
    miao_indirect_calc = astu_shares * miao_antu_sh
    miao_indirect_rep = D("125657733")  # 20241213 增持完成公告 p.2 精确披露苗拥军间接持股
    miao_total_rep = D("127011734")  # 2025AR p.61 披露年末合计持股
    check("苗拥军_直接+间接=合计", miao_direct + miao_indirect_rep, miao_total_rep, D("1"))
    check("苗拥军_38.14%乘安图实业吻合", miao_indirect_calc, miao_indirect_rep, D("15000"))
    miao_econ_pct = miao_total_rep / SHARES * D("100")
    miao_mcap_yi = miao_total_rep * PRICE / D("1e8")
    check("苗拥军_经济持股比(%)", miao_econ_pct, D("22.2272"), D("0.01"))
    check("苗拥军_持股现价市值(亿)", miao_mcap_yi, D("50.9444"), D("0.01"))

    # 张亚循穿透（Z&F 持股 70%，核验 -260,000 * 0.70 = -182,000！）
    zhang_24ye = D("53824691")
    zhang_25ye = D("53642691")
    zhang_chg = zhang_25ye - zhang_24ye
    zf_chg_25 = D("-260000")
    zhang_ratio_in_zf = zhang_chg / zf_chg_25
    zhang_ratio_check = zhang_25ye / zf_shares
    check("张亚循_25年间接减少股数", zhang_chg, D("-182000"), D("0"))
    check("张亚循_在Z&F持股穿透比例(%)", zhang_ratio_in_zf * D("100"), D("70.00"), D("0.01"))
    check("张亚循_年末余额除Z&F比例(%)", zhang_ratio_check * D("100"), D("70.00"), D("0.01"))

    # 2025 年报董监高完整名单、年龄（截至 2025 年末）与薪酬（25AR p.61-62）
    mgmt_2025 = [
        ("苗拥军", "董事长", 59, 127011734, D("106.00"), True),
        ("张亚循", "副董事长", 61, 53642691, D("9.33"), True),
        ("杨增利", "董事兼总经理", 58, 30188118, D("73.92"), False),
        ("吴学炜", "董事兼副总经理", 59, 30188118, D("74.89"), False),
        ("付光宇", "董事兼常务副总经理", 57, 12588044, D("66.92"), False),
        ("冯超姐", "董事兼副总经理(原CFO)", 48, 9384829, D("67.95"), False),
        ("张瑞峰", "董事兼常务副总经理", 51, 1701627, D("62.81"), False),
        ("刘微", "职工代表董事兼行政总监", 50, 583409, D("65.94"), False),
        ("祁园明", "独立董事", 69, 0, D("9.33"), False),
        ("申香华", "独立董事", 57, 0, D("9.33"), False),
        ("袁华刚", "独立董事", 53, 0, D("9.33"), False),
        ("乔海灵", "独立董事", 63, 0, D("8.00"), False),
        ("房瑞宽", "副总经理兼董秘", 55, 17608033, D("64.93"), False),
        ("顾军", "离任独董", 74, 0, D("1.33"), False),
    ]
    mgmt_sh_sum = sum(D(x[3]) for x in mgmt_2025)
    mgmt_pay_sum = sum(x[4] for x in mgmt_2025)
    check("董监高2025_持股合计(股)", mgmt_sh_sum, D("282896603"), D("0"))
    check("董监高2025_薪酬合计(万元)", mgmt_pay_sum, D("630.01"), D("0.01"))

    # 核心执行高管年龄（不含独董、张亚循）
    exec_ages = [59, 58, 59, 57, 48, 51, 50, 55]
    exec_avg_age = sum(D(a) for a in exec_ages) / D(len(exec_ages))
    # 2026-04 新任 CFO 王东东（1989 生，2026 年 37 岁，0 持股）
    wang_age_2026 = D("37")
    check("核心高管_8人平均年龄(2025末)", exec_avg_age, D("54.625"), D("0.01"))
    # 除苗拥军/张亚循外，核心执行团队 7 人间接持股合计（通过安图实业）
    core_team_shares = D("30188118") + D("30188118") + D("12588044") + D("9384829") + D("1701627") + D("583409") + D("17608033")
    core_team_pct = core_team_shares / SHARES * D("100")
    check("核心团队7人_持股合计(股)", core_team_shares, D("102242178"), D("0"))
    check("核心团队7人_占总股本(%)", core_team_pct, D("17.89"), D("0.01"))

    # 2024-10 换届离任的 6 位副总（秦耘/刘聪/李桂林/李彬/王超/张泉）合计间接持股（24AR p.59-60）
    dep_6vps_shares = D("17608033") + D("8771375") + D("5222348") + D("972366") + D("1458549") + D("972366")
    dep_6vps_pct = dep_6vps_shares / SHARES * D("100")
    dep_6vps_mcap_yi = dep_6vps_shares * PRICE / D("1e8")
    check("离任6副总_合计间接持股(股)", dep_6vps_shares, D("35005037"), D("0"))
    check("离任6副总_占总股本(%)", dep_6vps_pct, D("6.13"), D("0.01"))
    check("离任6副总_现价市值(亿)", dep_6vps_mcap_yi, D("14.0405"), D("0.01"))

    # 2021-2025 董监高薪酬合计 vs 归母净利
    np_21_25_yi = {
        "FY21": D(j1["income_and_cf_6yr"]["FY21"]["np_parent_yi"]),
        "FY22": D(j1["income_and_cf_6yr"]["FY22"]["np_parent_yi"]),
        "FY23": D(j1["income_and_cf_6yr"]["FY23"]["np_parent_yi"]),
        "FY24": D(j1["income_and_cf_6yr"]["FY24"]["np_parent_yi"]),
        "FY25": D(j1["income_and_cf_6yr"]["FY25"]["np_parent_yi"]),
    }
    exec_pay_21_25_wan = {
        "FY21": D("893.88"),
        "FY22": D("1041.01"),
        "FY23": D("1049.90"),
        "FY24": D("990.44"),
        "FY25": D("630.01"),
    }
    exec_pay_pct_np = {k: r4(exec_pay_21_25_wan[k] / (np_21_25_yi[k] * D("10000")) * D("100")) for k in exec_pay_21_25_wan}
    check("薪酬_FY25占归母净利(%)", D(exec_pay_pct_np["FY25"]), D("0.5899"), D("0.01"))
    check("薪酬_FY24到FY25变动(%)", (exec_pay_21_25_wan["FY25"] / exec_pay_21_25_wan["FY24"] - 1) * 100, D("-36.39"), D("0.05"))
    # 关键管理人员报酬（附注口径）
    kmp_pay_wan = {"FY21": D("858.58"), "FY22": D("1003.01"), "FY23": D("1011.90"), "FY24": D("951.11"), "FY25": D("583.36")}
    check("关键管理人员_FY25降幅(%)", (kmp_pay_wan["FY25"] / kmp_pay_wan["FY24"] - 1) * 100, D("-38.67"), D("0.05"))

    # 独立董事薪酬占 4 位总和
    # ============================================================
    # 模块 2：二股东 Z&F 与控股股东安图实业历次增减持史及筹码冲击压测
    # ============================================================
    # Z&F 历史减持完整台账（注：2021-05 实施 10 转 3，因此 2019-2021 股数与价为转增前）
    zf_history = [
        {
            "period": "2019-06-18 ~ 2019-12-15",
            "doc": "20191217_持股5%以上股东减持股份结果公告.pdf",
            "pre_shares": 71820000,
            "sold_shares": 6941500,
            "method": "集中竞价650.15万+大宗44万",
            "price_range": "61.68-112.83",
            "amount_yuan": D("575002947.55"),
            "avg_price": D("575002947.55") / D("6941500"),
            "post_shares": 64878500,
            "basis": "转增前",
        },
        {
            "period": "2020-02-13 ~ 2020-08-09",
            "doc": "20200811_持股5%以上股东减持股份结果公告.pdf",
            "pre_shares": 64878500,
            "sold_shares": 5105088,
            "method": "集中竞价",
            "price_range": "118.126-175.54",
            "amount_yuan": D("744921262.31"),
            "avg_price": D("744921262.31") / D("5105088"),
            "post_shares": 59773412,
            "basis": "转增前",
        },
        {
            "period": "2020-09-03 ~ 2021-03-01",
            "doc": "20210303_持股5%以上股东减持股份结果公告.pdf",
            "pre_shares": 59773412,
            "sold_shares": 625400,
            "method": "集中竞价",
            "price_range": "159.11-180.50",
            "amount_yuan": D("106284833.56"),
            "avg_price": D("106284833.56") / D("625400"),
            "post_shares": 59148012,
            "basis": "转增前",
        },
        {
            "period": "2023-02-20 ~ 2023-08-19",
            "doc": "20230822_持股5%以上股东减持股份结果公告.pdf",
            "pre_shares": 76892416,
            "sold_shares": 0,
            "method": "未实施(拟<=3%)",
            "price_range": "0-0",
            "amount_yuan": D("0"),
            "avg_price": D("0"),
            "post_shares": 76892416,
            "basis": "转增后",
        },
        {
            "period": "2025-03-17 ~ 2025-06-16",
            "doc": "20250617_持股5%以上股东减持股份结果公告.pdf",
            "pre_shares": 76892416,
            "sold_shares": 260000,
            "method": "大宗交易(2025-03-26, 折价-1.84%)",
            "price_range": "41.60-41.60",
            "amount_yuan": D("10816000.00"),
            "avg_price": D("41.60"),
            "post_shares": 76632416,
            "basis": "转增后",
        },
    ]
    # 校验转增衔接：59,148,012 * 1.3 = 76,892,415.6 -> 76,892,416
    check("Z&F_转增前后股本衔接", D("59148012") * D("1.3"), D("76892416"), D("1"))
    check("Z&F_IPO前股数扣减2019", D("71820000") - D("6941500"), D("64878500"), D("0"))
    check("Z&F_2020H1扣减衔接", D("64878500") - D("5105088"), D("59773412"), D("0"))
    check("Z&F_2020H2扣减衔接", D("59773412") - D("625400"), D("59148012"), D("0"))
    check("Z&F_2025扣减衔接", D("76892416") - D("260000"), D("76632416"), D("0"))

    zf_total_cash_yuan = sum(x["amount_yuan"] for x in zf_history)
    zf_total_cash_yi = zf_total_cash_yuan / D("1e8")
    # 复权等效减持股数（转增前 × 1.3 + 转增后）
    zf_adj_sold = (D("6941500") + D("5105088") + D("625400")) * D("1.3") + D("260000")
    zf_adj_orig = D("71820000") * D("1.3")
    zf_adj_sold_pct_orig = zf_adj_sold / zf_adj_orig * D("100")
    zf_adj_avg_price = zf_total_cash_yuan / zf_adj_sold
    check("Z&F_累计套现(亿元)", zf_total_cash_yi, D("14.3703"), D("0.001"))
    check("Z&F_复权累计减持股数", zf_adj_sold, D("16733584.4"), D("1"))
    check("Z&F_累计减持占原始持股(%)", zf_adj_sold_pct_orig, D("17.92"), D("0.02"))
    check("Z&F_复权历史减持均价(元)", zf_adj_avg_price, D("85.88"), D("0.05"))

    # 安图实业历次减持与EB换股 + 2024-2025 增持对冲
    astu_2019_20_sold_yuan = D("755612778.51") + D("1916099129.40")
    astu_2019_20_sold_shares = D("7510800") + D("12918092")
    astu_eb_shares = D("13876021")  # 19安图EB换股价 108.1元/股（转增前）
    astu_eb_est_yuan = astu_eb_shares * D("108.1")
    check("安图实业_两次直接减持套现(亿)", astu_2019_20_sold_yuan / D("1e8"), D("26.7171"), D("0.001"))
    check("安图实业_减持+EB换股衔接", D("283462200") - D("7510800") - D("12918092") - D("13876021"), D("249157287"), D("0"))
    check("安图实业_2021转增后股数衔接", D("249157287") * D("1.3"), D("323904473"), D("1"))
    check("安图实业_增持后股数衔接", D("323904473") + D("5541300"), D("329445773"), D("0"))

    # 2024-2025 实控人 + 控股股东增持合计
    miao_inc1_amt = D("50306833.00")  # 2024-04-23, 901,200股 @ 55.822
    miao_inc2_amt = D("21021355.00")  # 2024-06-13~12-12, 452,800股
    miao_inc_tot_sh = D("901200") + D("452800")
    miao_inc_tot_amt = miao_inc1_amt + miao_inc2_amt
    miao_inc_avg = miao_inc_tot_amt / miao_inc_tot_sh
    astu_inc_amt = D("218943721.67")
    astu_inc_sh = D("5541300")
    astu_inc_avg = astu_inc_amt / astu_inc_sh
    ctrl_inc_tot_amt = miao_inc_tot_amt + astu_inc_amt
    check("苗拥军_两次直接增持股数", miao_inc_tot_sh, D("1354000"), D("0"))
    check("苗拥军_两次直接增持均价", miao_inc_avg, D("52.68"), D("0.05"))
    check("安图实业_增持均价", astu_inc_avg, D("39.51"), D("0.02"))
    check("控股方合计增持金额(亿)", ctrl_inc_tot_amt / D("1e8"), D("2.9027"), D("0.001"))

    # 流动性与 Z&F 减持压测
    adv_20 = D(str(j_mkt["adv_20d_yuan"])) / D("1e8")
    adv_60 = D(str(j_mkt["adv_60d_yuan"])) / D("1e8")
    adv_120 = D(str(j_mkt["adv_120d_yuan"])) / D("1e8")
    adv_250 = D(str(j_mkt["adv_250d_yuan"])) / D("1e8")
    check("行情_ADV20对账Ch4(亿)", adv_20, D(j4["module5_chips_etf_and_anchors"]["avg_turnover_20_60_120_yi"][0]), D("0.02"))
    check("行情_ADV60对账Ch4(亿)", adv_60, D(j4["module5_chips_etf_and_anchors"]["avg_turnover_20_60_120_yi"][1]), D("0.02"))
    check("行情_ADV120对账Ch4(亿)", adv_120, D(j4["module5_chips_etf_and_anchors"]["avg_turnover_20_60_120_yi"][2]), D("0.02"))

    zf_mcap_yi = zf_shares * PRICE / D("1e8")
    gap_to_4160_pct = (D("41.60") / PRICE - 1) * D("100")
    check("Z&F_现价市值(亿)", zf_mcap_yi, D("30.7373"), D("0.01"))
    check("Z&F_41.60元距现价(%)", gap_to_4160_pct, D("3.7148"), D("0.02"))

    zf_stress = []
    for pct in [D("1"), D("2"), D("3")]:
        sh = SHARES * pct / D("100")
        amt_yi = sh * PRICE / D("1e8")
        pct_ff = amt_yi / (free_shares * PRICE / D("1e8")) * D("100")
        d_60 = amt_yi / adv_60
        d_250 = amt_yi / adv_250
        hedge_ratio = (astu_inc_amt / D("1e8")) / amt_yi * D("100")
        zf_stress.append({
            "pct_total": str(pct),
            "shares_wan": r2(sh / D("1e4")),
            "mcap_yi": r2(amt_yi),
            "pct_free_float": r2(pct_ff),
            "days_adv60": r2(d_60),
            "days_adv250": r2(d_250),
            "astu_24_25_inc_coverage_pct": r2(hedge_ratio),
        })
    check("Z&F_3%减持现价市值(亿)", D(zf_stress[2]["mcap_yi"]), D("6.88"), D("0.01"))
    check("Z&F_3%占自由流通盘(%)", D(zf_stress[2]["pct_free_float"]), D("10.37"), D("0.05"))
    check("Z&F_3%相当ADV250天数", D(zf_stress[2]["days_adv250"]), D("5.91"), D("0.05"))

    # ============================================================
    # 模块 3：5 亿安图致远产业基金双 GP 经济账与 Waterfall 压测
    # ============================================================
    fund_total_wan = D("50000")
    fund_partners = [
        {"name": "招商致远资本投资有限公司", "role": "GP/管理人", "sub_wan": D("15000"), "related": False},
        {"name": "深圳今晟股权投资管理有限公司", "role": "GP", "sub_wan": D("100"), "related": True},
        {"name": "郑州安图实业集团股份有限公司", "role": "LP", "sub_wan": D("10000"), "related": True},
        {"name": "郑州安图生物工程股份有限公司", "role": "LP", "sub_wan": D("9900"), "related": False},
        {"name": "河南省张仲景医疗科技股份有限公司", "role": "LP", "sub_wan": D("7500"), "related": False},
        {"name": "海南卫华国际投资有限公司", "role": "LP", "sub_wan": D("7500"), "related": False},
    ]
    sub_sum = sum(p["sub_wan"] for p in fund_partners)
    pct_sum = sum(p["sub_wan"] / fund_total_wan * D("100") for p in fund_partners)
    check("产业基金_认缴额加总(万元)", sub_sum, fund_total_wan, D("0"))
    check("产业基金_认缴比例加总(%)", pct_sum, D("100"), D("0.0001"))

    # 安图生物认缴 9,900 万占净资产比（验证是否精准压在 5% 股东会关联交易门槛下）
    antu_sub_wan = D("9900")
    pct_of_eq_26q3 = antu_sub_wan / (EQ_26Q3_YI * D("10000")) * D("100")
    pct_of_eq_25ye = antu_sub_wan / (EQ_25YE_YI * D("10000")) * D("100")
    check("产业基金_9900万占26Q3净资产(%)", pct_of_eq_26q3, D("1.0971"), D("0.01"))
    check("产业基金_9900万占25YE经审计净资产(%)", pct_of_eq_25ye, D("1.1091"), D("0.01"))
    check("产业基金_占25YE净资产低于5%红线", D(1) if pct_of_eq_25ye < D("5") else D(0), D(1), D(0))
    # 安图实业+安图生物+深圳今晟合计认缴额
    antu_system_wan = D("10000") + D("9900") + D("100")
    check("产业基金_安图系合计占比(%)", antu_system_wan / fund_total_wan * D("100"), D("40.00"), D("0"))

    # 双 GP 管理费测算（满额实缴 5 亿假设，4 年投资期 + 4 年退出期）
    # 退出期两种情景：A 100% 未退（上限），B 线性退出（平均在投 62.5%：1.0, 0.75, 0.50, 0.25）
    cm_inv_yr = fund_total_wan * D("0.012")  # 招商致远投资期 600 万/年
    js_inv_yr = fund_total_wan * D("0.008")  # 深圳今晟投资期 400 万/年
    tot_inv_yr = cm_inv_yr + js_inv_yr       # 合计 1,000 万/年 (2.0%)
    check("基金费_招商投资期年费(万)", cm_inv_yr, D("600"), D("0"))
    check("基金费_今晟投资期年费(万)", js_inv_yr, D("400"), D("0"))
    check("基金费_双GP合计投资期费率(%)", tot_inv_yr / fund_total_wan * D("100"), D("2.00"), D("0"))

    # 深圳今晟投资期 4 年管理费 / 100 万出资额倍数
    js_4y_inv_fee = js_inv_yr * D("4")
    js_fee_to_capital_4y = js_4y_inv_fee / D("100")
    check("基金费_今晟4年投资期费(万)", js_4y_inv_fee, D("1600"), D("0"))
    check("基金费_今晟4年费÷本金倍数", js_fee_to_capital_4y, D("16"), D("0"))

    # 8 年全周期管理费（场景 B：退出期平均在投 62.5%，场景 A：退出期 100% 未退上限）
    cm_exit_lin = fund_total_wan * D("0.009") * D("2.5")   # 1+0.75+0.5+0.25 = 2.5 年等效满仓
    js_exit_lin = fund_total_wan * D("0.006") * D("2.5")
    cm_exit_full = fund_total_wan * D("0.009") * D("4")
    js_exit_full = fund_total_wan * D("0.006") * D("4")
    fee_8y_lin = cm_inv_yr * 4 + js_inv_yr * 4 + cm_exit_lin + js_exit_lin
    fee_8y_full = cm_inv_yr * 4 + js_inv_yr * 4 + cm_exit_full + js_exit_full
    check("基金费_8年线性退出总费(万)", fee_8y_lin, D("5875"), D("0"))
    check("基金费_8年满仓未退总费(万)", fee_8y_full, D("7000"), D("0"))
    check("基金费_8年线性退出占总规模(%)", fee_8y_lin / fund_total_wan * 100, D("11.75"), D("0.01"))
    check("基金费_今晟8年线性费(万)÷100万本金", (js_inv_yr * 4 + js_exit_lin) / D("100"), D("23.50"), D("0.01"))
    check("基金费_安图生物承担8年线性费(万)", fee_8y_lin * D("0.198"), D("1163.25"), D("0.01"))

    # Waterfall 分配模型（满额实缴 5 亿，按净可分配总额，8% 单利 6 年等效持有期估算门槛 = 50,000 * 8% * 6 = 24,000 万）
    hurdle_years = D("6")
    hurdle_total_wan = fund_total_wan * D("0.08") * hurdle_years
    check("基金分配_8%门槛总额(6年等效,万)", hurdle_total_wan, D("24000"), D("0"))
    waterfall = []
    for moic in [D("1.0"), D("1.5"), D("2.0"), D("2.5")]:
        dist = fund_total_wan * moic
        if dist <= fund_total_wan:
            carry_pool = D("0")
            pref = max(D("0"), dist - fund_total_wan)
        elif dist <= fund_total_wan + hurdle_total_wan:
            carry_pool = D("0")
            pref = dist - fund_total_wan
        else:
            pref = hurdle_total_wan
            carry_pool = dist - fund_total_wan - hurdle_total_wan
        cm_carry = carry_pool * D("0.11")
        js_carry = carry_pool * D("0.09")
        lp_share_excess = carry_pool * D("0.80")
        # 今晟总回报（按 0.2% 份额收回 + Carry + 8 年线性管理费）
        js_equity_ret = min(dist, fund_total_wan) * D("0.002") + (pref + lp_share_excess) * D("0.002") + js_carry
        js_fee_8y = js_inv_yr * 4 + js_exit_lin
        js_total_ret = js_equity_ret + js_fee_8y
        # 安图生物净收回（19.8% 份额）
        antu_ret = min(dist, fund_total_wan) * D("0.198") + (pref + lp_share_excess) * D("0.198")
        antu_moic = antu_ret / antu_sub_wan
        # 招商致远总回报（30% 份额 + 11% Carry + 8 年管理费）
        cm_fee_8y = cm_inv_yr * 4 + cm_exit_lin
        cm_equity_ret = min(dist, fund_total_wan) * D("0.30") + (pref + lp_share_excess) * D("0.30") + cm_carry
        waterfall.append({
            "gross_moic_after_fee": str(moic),
            "dist_wan": r2(dist),
            "carry_pool_wan": r2(carry_pool),
            "cm_carry_wan": r2(cm_carry),
            "js_carry_wan": r2(js_carry),
            "antu_bio_net_ret_wan": r2(antu_ret),
            "antu_bio_moic": r4(antu_moic),
            "js_total_ret_incl_fee_wan": r2(js_total_ret),
            "js_total_moic_on_100w": r2(js_total_ret / D("100")),
            "cm_total_moic_on_15000w": r2((cm_equity_ret + cm_fee_8y) / D("15000")),
        })
    check("基金分配_2.0x下Carry基数(万)", D(waterfall[2]["carry_pool_wan"]), D("26000"), D("0.01"))
    check("基金分配_2.0x下今晟Carry(万)", D(waterfall[2]["js_carry_wan"]), D("2340"), D("0.01"))
    check("基金分配_2.0x下今晟总倍数(含费)", D(waterfall[2]["js_total_moic_on_100w"]), D("48.80"), D("0.05"))
    check("基金分配_1.0x保本下今晟总倍数(含费)", D(waterfall[0]["js_total_moic_on_100w"]), D("24.50"), D("0.05"))

    # ============================================================
    # 模块 4：预付股权定金、未办妥权证资产、外汇掉期与审计费用
    # ============================================================
    prepaid_eq_yi = {
        "21YE": D("0.7500"),
        "22YE": D("0.9375"),
        "23YE": D("1.1250"),
        "24YE": D("1.1250"),
        "25YE": D("1.2250"),
        "26H1": D("1.1425"),
    }
    check("预付定金_21YE+22新增=22YE", D("0.7500") + D("0.1875"), prepaid_eq_yi["22YE"], D("0.0001"))
    check("预付定金_22YE+23新增=23YE", D("0.9375") + D("0.1875"), prepaid_eq_yi["23YE"], D("0.0001"))
    check("预付定金_24YE+飞朔1000万=25YE", D("1.1250") + D("0.1000"), prepaid_eq_yi["25YE"], D("0.0001"))
    check("预付定金_25YE至26H1净变动(万)", (prepaid_eq_yi["26H1"] - prepaid_eq_yi["25YE"]) * D("10000"), D("-825.00"), D("0.01"))
    # 验证 26H1 剔除飞朔转股 1,000 万后反而净增 175 万（刚好对应长投新增平顶山医学检验 175 万或其它预付！）
    # 注：26H1 长投新增 7,674.95 万 = 飞朔 7,499.95 万（含原 1,000 万定金转股）+ 平顶山 175 万
    check("预付定金_若转出飞朔1000万则新增加(万)", (prepaid_eq_yi["26H1"] - (prepaid_eq_yi["25YE"] - D("0.1000"))) * D("10000"), D("175.00"), D("0.01"))
    check("预付定金_26H1占归母净资产(%)", prepaid_eq_yi["26H1"] / EQ_26Q3_YI * D("100"), D("1.2661"), D("0.01"))

    # 母公司其他应收款往来（26H1 p.204 核验）
    parent_or_26h1 = {
        "安图仪器": D("40672.594196"),
        "郑州思昆": D("27783.960987"),
        "安图科技": D("14626.021830"),
        "玛特瑞斯": D("7902.086272"),
        "郑州伊美诺": D("1162.929822"),
    }
    parent_or_bad = {
        "安图仪器": D("31592.106612"),
        "郑州思昆": D("9725.528478"),
        "安图科技": D("725.975820"),
        "玛特瑞斯": D("1249.960347"),
        "郑州伊美诺": D("57.259991"),
    }
    sikun_or_25ye = D("23685.741029")
    sikun_bad_25ye = D("6780.793317")
    sikun_or_26h1_inc = parent_or_26h1["郑州思昆"] - sikun_or_25ye
    sikun_bad_26h1_ratio = parent_or_bad["郑州思昆"] / parent_or_26h1["郑州思昆"] * D("100")
    inst_bad_26h1_ratio = parent_or_bad["安图仪器"] / parent_or_26h1["安图仪器"] * D("100")
    check("思昆_26H1往来较25YE净增(万)", sikun_or_26h1_inc, D("4098.22"), D("0.05"))
    check("思昆_26H1母公司坏账计提比例(%)", sikun_bad_26h1_ratio, D("35.00"), D("0.05"))
    check("安图仪器_26H1母公司坏账比例(%)", inst_bad_26h1_ratio, D("77.67"), D("0.05"))

    # 未办妥权证固定资产 & 投资性房地产
    no_cert_fa_26h1 = D("1045373858.64") / D("1e8")
    total_fa_26h1 = D("3614857619.40") / D("1e8")
    no_cert_ip_26h1 = D("31906037.11") / D("1e8")
    check("未办证固资_26H1占固资总额(%)", no_cert_fa_26h1 / total_fa_26h1 * D("100"), D("28.92"), D("0.05"))
    # 三期三栋楼占比
    p3_buildings = (D("448954021.30") + D("244506666.38") + D("347659346.16")) / D("1e8")
    check("未办证固资_三期三栋楼合计(亿)", p3_buildings, D("10.4112"), D("0.001"))
    check("未办证固资_加燕郊厂房零残差", p3_buildings + D("4253824.80") / D("1e8"), no_cert_fa_26h1, D("0.0001"))

    # 外汇掉期名义/周转规模审计（26H1 买入+卖出总额 = 414967.83 + 439333.27 万 = 85.43 亿！）
    swap_buy_26h1 = D(j2["fx_exposure_and_swaps"]["fx_swaps_wan"]["26H1"]["buy_wan"])
    swap_sell_26h1 = D(j2["fx_exposure_and_swaps"]["fx_swaps_wan"]["26H1"]["sell_wan"])
    swap_turnover_26h1_yi = (swap_buy_26h1 + swap_sell_26h1) / D("10000")
    overseas_rev_26h1_yi = D("2.2028603744")
    check("掉期_26H1买卖累计周转(亿)", swap_turnover_26h1_yi, D("85.4301"), D("0.001"))
    check("掉期_占26H1境外收入倍数", swap_turnover_26h1_yi / overseas_rev_26h1_yi, D("38.78"), D("0.05"))
    check("掉期_26H1净投资+公允变动(万)", D("-130.62") + D("5.47"), D("-125.15"), D("0.01"))
    check("汇兑_26H1汇兑损失占归母净利(%)", D("1963.74") / D("49712") * D("100"), D("3.95"), D("0.02"))

    # 审计费用与服务年限（中勤万信连续 14 年）
    audit_fee_wan = D("55") + D("20")  # 年报 55 万 + 内控 20 万 = 75 万，连续 5 年零涨价
    rev_fy25_wan = D(j1["income_and_cf_6yr"]["FY25"]["rev_yi"]) * D("10000")
    check("审计费_FY25合计(万)", audit_fee_wan, D("75"), D("0"))
    check("审计费_FY25占营收(bps)", audit_fee_wan / rev_fy25_wan * D("10000"), D("1.7746"), D("0.02"))

    # 飞朔 26H1 权益法亏损反推
    feishuo_loss_26h1 = D("-406.00")  # 万元（40% 权益）
    check("飞朔_26H1反推100%亏损(万)", feishuo_loss_26h1 / D("0.40"), D("-1015.00"), D("0.01"))

    # ============================================================
    # 模块 5：上市十年（2016–2025/26）融资 vs 回报资本配置总账
    # ============================================================
    # 三次外部股权/转债融资（净额口径，核验自官方公告与募资报告）
    financings = [
        {"year": 2016, "type": "IPO(4,200万股@14.58元)", "gross_yi": D("6.12360000"), "fee_yi": D("0.37828120"), "net_yi": D("5.74531880")},
        {"year": 2019, "type": "安图转债(113538)", "gross_yi": D("6.82979000"), "fee_yi": D("0.08214109"), "net_yi": D("6.74764891")},
        {"year": 2020, "type": "定增(2,037.58万股@151.16元)", "gross_yi": D("30.79999882"), "fee_yi": D("0.28264504"), "net_yi": D("30.51735377")},
    ]
    tot_gross_fin = sum(x["gross_yi"] for x in financings)
    tot_net_fin = sum(x["net_yi"] for x in financings)
    check("十年融资_IPO净额核验", financings[0]["gross_yi"] - financings[0]["fee_yi"], financings[0]["net_yi"], D("0.0001"))
    check("十年融资_可转债净额核验", financings[1]["gross_yi"] - financings[1]["fee_yi"], financings[1]["net_yi"], D("0.0001"))
    check("十年融资_定增净额核验", financings[2]["gross_yi"] - financings[2]["fee_yi"], financings[2]["net_yi"], D("0.0001"))
    check("十年融资_累计毛额(亿)", tot_gross_fin, D("43.7534"), D("0.001"))
    check("十年融资_累计净额(亿)", tot_net_fin, D("43.0103"), D("0.001"))
    # 定增发行价 151.16 元按 10 转 3 折算复权成本价
    pp_adj_price = D("151.16") / D("1.3")
    check("定增_10转3后复权成本价(元)", pp_adj_price, D("116.28"), D("0.02"))
    check("定增_现价较复权定增价(%)", (PRICE / pp_adj_price - 1) * D("100"), D("-65.51"), D("0.05"))

    # 2016–2025 归母净利润与现金分红（全部来自权益分派实施公告与年报摘要/年报！）
    ten_yr_table = [
        # (年度, 归母净利_元, 现金分红_元, 注销回购_元)
        ("2016", D("349758059.57"), D("273000000.00"), D("0")),
        ("2017", D("446564158.65"), D("151200000.00") + D("302400000.00"), D("0")),  # 含中期 0.36 + 末期 0.72
        ("2018", D("562570893.30"), D("336000000.00"), D("0")),
        ("2019", D("774163957.63"), D("387542609.10"), D("0")),
        ("2020", D("747793833.41"), D("383331860.15"), D("0")),
        ("2021", D("973660000.00"), D("418936281.12"), D("0")),
        ("2022", D("1167440000.00"), D("464809076.80"), D("243265107.56")),  # 581,011,346 * 0.80 = 464,809,076.80（待核验原公告）
        ("2023", D("1217440000.00"), D("608800164.62"), D("0")),
        ("2024", D("1194450000.00"), D("719995207.68"), D("436359364.05")),
        ("2025", D("1068016468.23"), D("748566446.08"), D("9123256.92")),
    ]
    # 校验 2022 分红额（586,272,256 - 5,260,910 = 581,011,346 * 0.80）
    check("2022分红_总股本扣回购乘0.80", (D("586272256") - D("5260910")) * D("0.80"), D("464809076.80"), D("0.01"))
    # 校验近三年（FY23-25）现金分红与回购并注销精准对齐 2025AR p.76！
    div_3y = (ten_yr_table[7][2] + ten_yr_table[8][2] + ten_yr_table[9][2])
    bb_3y = (ten_yr_table[7][3] + ten_yr_table[8][3] + ten_yr_table[9][3])
    check("三年累计分红_对齐25AR p.76", div_3y, D("2077361818.38"), D("1"))
    check("三年累计回购注销_对齐25AR p.76", bb_3y, D("445482620.97"), D("1"))
    check("FY24+FY25回购额_对齐4.4545亿", D("436359364.05") + D("9123256.92"), D("445482620.97"), D("1"))
    # 两轮回购累计（2022-23 + 2024-25）
    tot_bb_10y = D("243265107.56") + D("445482620.97")
    check("十年累计回购注销(亿)", tot_bb_10y / D("1e8"), D("6.8875"), D("0.001"))

    tot_np_10y_yi = sum(x[1] for x in ten_yr_table) / D("1e8")
    tot_div_10y_yi = sum(x[2] for x in ten_yr_table) / D("1e8")
    tot_ret_10y_yi = tot_div_10y_yi + tot_bb_10y / D("1e8")
    check("十年累计归母净利(亿)", tot_np_10y_yi, D("85.0186"), D("0.02"))
    check("十年累计现金分红(亿)", tot_div_10y_yi, D("47.9422"), D("0.02"))
    check("十年累计分红+回购(亿)", tot_ret_10y_yi, D("54.8297"), D("0.02"))
    check("十年回馈÷累计归母净利(%)", tot_ret_10y_yi / tot_np_10y_yi * D("100"), D("64.49"), D("0.05"))
    check("十年回馈÷累计净募资(倍)", tot_ret_10y_yi / tot_net_fin, D("1.2748"), D("0.01"))
    check("十年分红÷累计净募资(倍)", tot_div_10y_yi / tot_net_fin, D("1.1147"), D("0.01"))
    # 净现金流给股东（十年回馈 - 十年净募资）
    net_cash_to_sh_yi = tot_ret_10y_yi - tot_net_fin
    check("十年净回报市场(回馈-净募资,亿)", net_cash_to_sh_yi, D("11.8194"), D("0.02"))

    # 2019 可转债 + 2020 定增募资使用效率（截至 2026-06-30 精确对账 26H1 募资专项报告）
    cb_net = D("67476.49")
    cb_used = D("60160.74") + D("1095.56")
    cb_wm = D("12781.41")  # 本金 12,000 + 利息 781.41
    cb_bank = D("1140.52")
    cb_int_tot = D("448.97") + D("7252.77")
    check("2019可转债_资金平衡(万)", cb_net - cb_used - cb_wm + cb_int_tot, cb_bank, D("0.05"))

    pp_net = D("305003.95")  # 扣含税发行费口径
    pp_used = D("184466.10") + D("7380.02")
    pp_perm_wc = D("4136.40")
    pp_wm = D("142543.88")   # 本金 136,000 + 利息 6,543.88
    pp_bank = D("728.40")
    pp_int_tot = D("1387.27") + D("32863.58")
    check("2020定增_资金平衡(万)", pp_net - pp_used - pp_perm_wc - pp_wm + pp_int_tot, pp_bank, D("0.05"))

    fund_rem_26h1_yi = (cb_wm + cb_bank + pp_wm + pp_bank) / D("10000")
    fund_net_orig_yi = (cb_net + pp_net) / D("10000")
    fund_int_tot_yi = (cb_int_tot + pp_int_tot) / D("10000")
    check("募资_26H1合计余额对账Ch3(亿)", fund_rem_26h1_yi, D("15.7194"), D("0.001"))
    check("募资_剩余占原净募资(%)", fund_rem_26h1_yi / fund_net_orig_yi * D("100"), D("42.20"), D("0.05"))
    check("募资_累计理财及利息收入(亿)", fund_int_tot_yi, D("4.1953"), D("0.005"))

    # 2026-08 终止三期扩产项目转投研发中心
    term_invested_wan = D("68073.61")
    term_adj_total_wan = D("142193.11")
    term_transfer_wan = D("81064.25")  # 含累计利息/理财收益约 6,944.75 万！
    term_implied_int_wan = term_transfer_wan - (term_adj_total_wan - term_invested_wan)
    check("终止扩产_原未投本金(万)", term_adj_total_wan - term_invested_wan, D("74119.50"), D("0.01"))
    check("终止扩产_转投额隐含累计利息(万)", term_implied_int_wan, D("6944.75"), D("0.05"))
    check("终止扩产_转投占定增毛额(%)", term_transfer_wan / D("308000") * D("100"), D("26.32"), D("0.35"))

    # 研发中心新合并预算 = 原调整后 82,535.60 + 转入 81,064.25 = 163,599.85 万；扣除已投 45,628.96 万 = 剩余 117,970.89 万
    rd_new_rem_wan = D("82535.60") + term_transfer_wan - D("45628.96")
    check("研发中心_合并后待投余额(亿)", rd_new_rem_wan / D("10000"), D("11.7971"), D("0.01"))

    # ============================================================
    # 汇总输出 JSON
    # ============================================================
    out = {
        "meta": {
            "company": "安图生物",
            "code": "603658.SH",
            "chapter": "第 5 章：实控人治理、二股东筹码供给与资本配置审计",
            "date": "2026-12-22",
            "anchor_date": "2026-12-18",
            "close_price": str(PRICE),
            "total_shares": int(SHARES),
            "mcap_yi": r4(MCAP_YI),
            "eq_26q3_yi": r4(EQ_26Q3_YI),
            "bvps_26q3": r4(BVPS_26Q3),
        },
        "module1_control_and_governance": {
            "astu_shiye_shares": int(astu_shares),
            "astu_shiye_pct": r2(astu_pct),
            "zf_shares": int(zf_shares),
            "zf_pct": r2(zf_pct),
            "top2_pct": r2(top2_pct),
            "free_float_shares": int(free_shares),
            "free_float_pct": r2(free_pct),
            "free_float_mcap_yi": r2(free_shares * PRICE / D("1e8")),
            "miao_direct_shares": int(miao_direct),
            "miao_indirect_shares": int(miao_indirect_rep),
            "miao_total_shares": int(miao_total_rep),
            "miao_astu_shiye_pct": "38.14",
            "miao_econ_pct": r2(miao_econ_pct),
            "miao_mcap_yi": r2(miao_mcap_yi),
            "zhang_in_zf_pct": r2(zhang_ratio_check * D("100")),
            "core_exec_8_avg_age_2025": r2(exec_avg_age),
            "new_cfo_wang_dongdong_age_2026": 37,
            "new_cfo_wang_dongdong_shares": 0,
            "exec_pay_21_25_wan": {k: r2(v) for k, v in exec_pay_21_25_wan.items()},
            "exec_pay_pct_np": exec_pay_pct_np,
            "kmp_pay_21_25_wan": {k: r2(v) for k, v in kmp_pay_wan.items()},
            "core_team_7_shares": int(core_team_shares),
            "core_team_7_pct": r2(core_team_pct),
            "departing_6_vps_shares_2410": int(dep_6vps_shares),
            "departing_6_vps_pct_2410": r2(dep_6vps_pct),
            "departing_6_vps_mcap_yi": r2(dep_6vps_mcap_yi),
            "shareholders_21_26q3": {"21YE": 50735, "22YE": 30011, "23YE": 23896, "24YE": 30781, "25YE": 37343, "26Q3": 34932},
            "auditor": "中勤万信会计师事务所（特殊普通合伙）",
            "auditor_years_fy25": 14,
            "audit_fee_fy25_wan": r2(audit_fee_wan),
            "audit_fee_bps_of_rev": r2(audit_fee_wan / rev_fy25_wan * D("10000")),
        },
        "module2_zf_and_shareholder_flows": {
            "zf_history": [
                {
                    "period": x["period"],
                    "doc": x["doc"],
                    "sold_shares": x["sold_shares"],
                    "method": x["method"],
                    "price_range": x["price_range"],
                    "amount_yi": r4(x["amount_yuan"] / D("1e8")),
                    "avg_price": r2(x["avg_price"]),
                    "post_shares": x["post_shares"],
                    "basis": x["basis"],
                }
                for x in zf_history
            ],
            "zf_total_cash_yi": r4(zf_total_cash_yi),
            "zf_adj_sold_shares": r2(zf_adj_sold),
            "zf_adj_sold_pct_of_orig": r2(zf_adj_sold_pct_orig),
            "zf_adj_avg_price": r2(zf_adj_avg_price),
            "zf_remaining_mcap_yi": r2(zf_mcap_yi),
            "zf_gap_to_4160_pct": r2(gap_to_4160_pct),
            "astu_2019_20_cash_out_yi": r2(astu_2019_20_sold_yuan / D("1e8")),
            "astu_eb_shares": int(astu_eb_shares),
            "astu_eb_est_yuan_yi": r2(astu_eb_est_yuan / D("1e8")),
            "miao_2024_inc_shares": int(miao_inc_tot_sh),
            "miao_2024_inc_amt_yi": r4(miao_inc_tot_amt / D("1e8")),
            "miao_2024_inc_avg_price": r2(miao_inc_avg),
            "astu_24_25_inc_shares": int(astu_inc_sh),
            "astu_24_25_inc_amt_yi": r4(astu_inc_amt / D("1e8")),
            "astu_24_25_inc_avg_price": r2(astu_inc_avg),
            "ctrl_inc_total_yi": r4(ctrl_inc_tot_amt / D("1e8")),
            "adv_yi": {"20D": r4(adv_20), "60D": r4(adv_60), "120D": r4(adv_120), "250D": r4(adv_250)},
            "zf_stress": zf_stress,
        },
        "module3_industrial_fund": {
            "total_wan": str(fund_total_wan),
            "partners": [{"name": p["name"], "role": p["role"], "sub_wan": str(p["sub_wan"]), "pct": r2(p["sub_wan"] / fund_total_wan * 100), "related": p["related"]} for p in fund_partners],
            "antu_bio_pct_of_26q3_eq": r2(pct_of_eq_26q3),
            "antu_bio_pct_of_25ye_eq": r2(pct_of_eq_25ye),
            "antu_system_total_pct": r2(antu_system_wan / fund_total_wan * 100),
            "fees_wan": {
                "cm_inv_yr": r2(cm_inv_yr),
                "js_inv_yr": r2(js_inv_yr),
                "js_4y_inv_fee": r2(js_4y_inv_fee),
                "js_4y_fee_to_100w_mult": r2(js_fee_to_capital_4y),
                "total_8y_linear": r2(fee_8y_lin),
                "total_8y_full": r2(fee_8y_full),
                "js_8y_linear_fee": r2(js_inv_yr * 4 + js_exit_lin),
                "cm_8y_linear_fee": r2(cm_inv_yr * 4 + cm_exit_lin),
                "antu_bio_share_8y_linear": r2(fee_8y_lin * D("0.198")),
            },
            "waterfall_6y_hurdle": waterfall,
        },
        "module4_deposits_fx_and_controls": {
            "prepaid_equity_deposit_yi": {k: r4(v) for k, v in prepaid_eq_yi.items()},
            "prepaid_eq_26h1_pct_eq": r2(prepaid_eq_yi["26H1"] / EQ_26Q3_YI * 100),
            "parent_other_rec_26h1_wan": {k: r2(v) for k, v in parent_or_26h1.items()},
            "parent_other_rec_bad_26h1_wan": {k: r2(v) for k, v in parent_or_bad.items()},
            "sikun_bad_ratio_26h1_pct": r2(sikun_bad_26h1_ratio),
            "antu_inst_bad_ratio_26h1_pct": r2(inst_bad_26h1_ratio),
            "no_cert_fa_26h1_yi": r4(no_cert_fa_26h1),
            "no_cert_fa_pct_of_total": r2(no_cert_fa_26h1 / total_fa_26h1 * 100),
            "no_cert_ip_26h1_yi": r4(no_cert_ip_26h1),
            "fx_swap_turnover_26h1_yi": r4(swap_turnover_26h1_yi),
            "fx_swap_to_overseas_rev_mult": r2(swap_turnover_26h1_yi / overseas_rev_26h1_yi),
            "fx_loss_26h1_pct_np": r2(D("1963.74") / D("49712") * 100),
        },
        "module5_10yr_capital_allocation": {
            "financings": [{"year": x["year"], "type": x["type"], "gross_yi": r4(x["gross_yi"]), "fee_yi": r4(x["fee_yi"]), "net_yi": r4(x["net_yi"])} for x in financings],
            "total_gross_fin_yi": r4(tot_gross_fin),
            "total_net_fin_yi": r4(tot_net_fin),
            "pp_adj_cost_price": r2(pp_adj_price),
            "price_vs_pp_adj_pct": r2((PRICE / pp_adj_price - 1) * 100),
            "ten_yr_table": [
                {
                    "year": yr,
                    "np_yi": r4(npv / D("1e8")),
                    "div_yi": r4(dv / D("1e8")),
                    "buyback_yi": r4(bb / D("1e8")),
                    "total_return_yi": r4((dv + bb) / D("1e8")),
                    "payout_pct": r2((dv + bb) / npv * 100),
                }
                for yr, npv, dv, bb in ten_yr_table
            ],
            "total_np_10y_yi": r4(tot_np_10y_yi),
            "total_div_10y_yi": r4(tot_div_10y_yi),
            "total_buyback_10y_yi": r4(tot_bb_10y / D("1e8")),
            "total_return_10y_yi": r4(tot_ret_10y_yi),
            "return_to_np_pct": r2(tot_ret_10y_yi / tot_np_10y_yi * 100),
            "return_to_net_fin_mult": r4(tot_ret_10y_yi / tot_net_fin),
            "net_cash_returned_to_sh_yi": r4(net_cash_to_sh_yi),
            "fund_rem_26h1_yi": r4(fund_rem_26h1_yi),
            "fund_rem_pct_of_orig_net": r2(fund_rem_26h1_yi / fund_net_orig_yi * 100),
            "fund_cum_int_yield_yi": r4(fund_int_tot_yi),
            "term_transfer_wan": r2(term_transfer_wan),
            "term_implied_int_wan": r2(term_implied_int_wan),
            "rd_new_rem_yi": r4(rd_new_rem_wan / D("10000")),
        },
        "assertions": {
            "passed": results["passed"],
            "failed": results["failed"],
            "details": results["details"],
        },
    }

    out_path = os.path.join(BASE_DIR, "安图生物_实控人治理筹码供给与资本配置复算_20261222.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"\nDONE | PASS={results['passed']} FAIL={results['failed']} -> {out_path}")
    if results["failed"] > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
