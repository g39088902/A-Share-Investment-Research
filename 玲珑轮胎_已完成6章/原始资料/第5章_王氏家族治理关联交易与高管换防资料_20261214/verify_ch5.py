"""
第5章：王氏家族治理、控股股东质押/增持博弈、9.19亿(审计9.23亿)关联交易与高管换防审计
独立 Python (pure decimal.Decimal) 零残差核验脚本
输出：../王氏家族治理关联交易与高管换防复算数据_20261214.json
"""
import json
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

D = Decimal
OUT_JSON = (
    Path(__file__).resolve().parent.parent
    / "王氏家族治理关联交易与高管换防复算数据_20261214.json"
)


def q(val: Decimal, fmt: str = "0.01") -> Decimal:
    return val.quantize(D(fmt), rounding=ROUND_HALF_UP)


def q4(val: Decimal) -> Decimal:
    return q(val, "0.0001")


def pct(num: Decimal, den: Decimal, fmt: str = "0.01") -> Decimal:
    return q(num * D("100") / den, fmt)


passed = 0
failed = 0
failures = []


def check(name: str, cond: bool, detail: str = "") -> None:
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
        failures.append(f"{name}: {detail}")


def check_close(name: str, a: Decimal, b: Decimal, tol: Decimal = D("0.01")) -> None:
    diff = abs(a - b)
    check(name, diff <= tol, f"{a} vs {b}, diff={diff} > tol={tol}")


# ==============================================================================
# 基础锚点（统一与第1-4章完全对齐）
# ==============================================================================
PRICE_ANCHOR = D("10.38")  # 2026-12-11 收盘价
SHARES_PRE_CANCEL = D("1473522713")
SHARES_CANCELLED_241015 = D("10020030")
SHARES_REG = D("1463502683")
TREASURY_SHARES_261130 = D("14403900")
TREASURY_AMOUNT_261130 = D("149989900")  # 元（不含费用）
TREASURY_MIN_PX = D("9.93")
TREASURY_MAX_PX = D("11.50")
SHARES_EX = SHARES_REG - TREASURY_SHARES_261130

check("A0_share_cancel", SHARES_PRE_CANCEL - SHARES_CANCELLED_241015 == SHARES_REG, "股本注销")
check("A0_shares_ex", SHARES_EX == D("1449098783"), "剔除回购股本")

TREASURY_AVG_PX = q4(TREASURY_AMOUNT_261130 / TREASURY_SHARES_261130)
check_close("A0_treasury_avg_px", TREASURY_AVG_PX, D("10.4131"), D("0.0001"))

MCAP_REG = q(SHARES_REG * PRICE_ANCHOR)
MCAP_EX = q(SHARES_EX * PRICE_ANCHOR)
check("A0_mcap_reg", MCAP_REG == D("15191157849.54"), f"{MCAP_REG}")
check("A0_mcap_ex", MCAP_EX == D("15041645367.54"), f"{MCAP_EX}")

# ==============================================================================
# MODULE A: 股权穿透、一致行动人演变、机构持仓迁徙与母集团资产负债剪刀差
# ==============================================================================
# A1. 控股股东及一致行动人截止 2026-11-16 持股
LL_GROUP_SHARES = D("614568422")
YINGCHENG_SHARES = D("201400000")
WANG_XICHENG_DIRECT = D("1125800")
FAMILY_TOTAL_SHARES = LL_GROUP_SHARES + YINGCHENG_SHARES + WANG_XICHENG_DIRECT
MINORITY_EX_TREASURY = SHARES_EX - FAMILY_TOTAL_SHARES

check("A1_family_total", FAMILY_TOTAL_SHARES == D("817094222"), f"{FAMILY_TOTAL_SHARES}")
check("A1_minority_ex_treasury", MINORITY_EX_TREASURY == D("632004561"), f"{MINORITY_EX_TREASURY}")

LL_GROUP_REG_PCT = pct(LL_GROUP_SHARES, SHARES_REG, "0.0001")
LL_GROUP_VOTING_PCT = pct(LL_GROUP_SHARES, SHARES_EX, "0.0001")
YINGCHENG_REG_PCT = pct(YINGCHENG_SHARES, SHARES_REG, "0.0001")
FAMILY_REG_PCT = pct(FAMILY_TOTAL_SHARES, SHARES_REG, "0.0001")
FAMILY_VOTING_PCT = pct(FAMILY_TOTAL_SHARES, SHARES_EX, "0.0001")
MINORITY_VOTING_PCT = pct(MINORITY_EX_TREASURY, SHARES_EX, "0.0001")

check_close("A1_ll_reg_pct", LL_GROUP_REG_PCT, D("41.9930"), D("0.0001"))
check_close("A1_ll_voting_pct", LL_GROUP_VOTING_PCT, D("42.4104"), D("0.0001"))
check_close("A1_family_reg_pct", FAMILY_REG_PCT, D("55.8314"), D("0.0001"))
check_close("A1_family_voting_pct", FAMILY_VOTING_PCT, D("56.3864"), D("0.0001"))
check_close("A1_voting_sum_100", FAMILY_VOTING_PCT + MINORITY_VOTING_PCT, D("100.0000"), D("0.0002"))

FAMILY_MV_261211 = q(FAMILY_TOTAL_SHARES * PRICE_ANCHOR)
check("A1_family_mv", FAMILY_MV_261211 == D("8481438024.36"), f"{FAMILY_MV_261211}")

# A2. 王氏家族上层股权穿透（2025年报 P75/P77 控制关系方框图）
group_equity = {
    "王希成": D("0.510000"),
    "王琳": D("0.241875"),      # 2025-06-19 换届时为 22.4%，2025AR 升至 24.1875%
    "王锋": D("0.195125"),
    "张光英": D("0.044250"),    # 王希成配偶
    "其他自然人(含张琦0.75%及冯宝春等)": D("0.008750"),
}
yingcheng_equity = {
    "王希成": D("0.51"),
    "王锋": D("0.30"),
    "王琳": D("0.19"),
}
check("A2_group_sum_1", sum(group_equity.values()) == D("1.000000"), "玲珑集团股权合计数")
check("A2_yingcheng_sum_1", sum(yingcheng_equity.values()) == D("1.00"), "英诚贸易股权合计数")

lookthrough_shares = {
    "王希成": (
        LL_GROUP_SHARES * group_equity["王希成"]
        + YINGCHENG_SHARES * yingcheng_equity["王希成"]
        + WANG_XICHENG_DIRECT
    ),
    "王琳": LL_GROUP_SHARES * group_equity["王琳"] + YINGCHENG_SHARES * yingcheng_equity["王琳"],
    "王锋": LL_GROUP_SHARES * group_equity["王锋"] + YINGCHENG_SHARES * yingcheng_equity["王锋"],
    "张光英": LL_GROUP_SHARES * group_equity["张光英"],
    "集团少数自然人股东(0.875%)": LL_GROUP_SHARES * group_equity["其他自然人(含张琦0.75%及冯宝春等)"],
}
check(
    "A2_lookthrough_closure",
    sum(lookthrough_shares.values()) == FAMILY_TOTAL_SHARES,
    f"{sum(lookthrough_shares.values())} vs {FAMILY_TOTAL_SHARES}",
)
WANG_CORE4_SHARES = (
    lookthrough_shares["王希成"]
    + lookthrough_shares["王琳"]
    + lookthrough_shares["王锋"]
    + lookthrough_shares["张光英"]
)
check_close("A2_wang_core4_reg_pct", pct(WANG_CORE4_SHARES, SHARES_REG, "0.0001"), D("55.4640"), D("0.0001"))

# A3. 前十大非家族机构股东演变（2024YE -> 2025YE -> 2026H1 -> 2026Q3）
top10_inst = {
    "2024YE": {
        "香港中央结算(北向)": D("28078133"),
        "全国社保基金一零二组合": D("16855961"),
        "中证500ETF": D("10334077"),
        "基本养老保险基金八零八组合": D("9500583"),
        "中国人寿(005L)": D("9219430"),
        "博时成长领航混合": D("9181186"),
        "全国社保基金一零一组合": D("8326095"),
        "社保基金17052组合": D("8299617"),
    },
    "2025YE": {
        "全国社保基金四一三组合": D("13110000"),
        "香港中央结算(北向)": D("11370069"),
        "中证500ETF": D("10772177"),
        "中基兰德": D("5592303"),
        "工银瑞信创新动力": D("4980000"),
        "处厚新动能私募": D("4960000"),
        "新华养老通海稳进2号": D("4549999"),
        "中国人寿(005L)": D("3655112"),
    },
    "2026H1": {
        "全国社保基金四一三组合": D("13260000"),
        "香港中央结算(北向)": D("13230925"),
        "处厚新动能私募": D("4991300"),
        "华商润丰混合": D("4820685"),
        "中基兰德": D("4311400"),
        "工银瑞信创新动力": D("4080000"),
        "华银基金百瑞208(山东广电)": D("3263403"),
        "深圳天亿投资": D("3100000"),
    },
    "2026Q3": {
        "香港中央结算(北向)": D("16892445"),
        "全国社保基金四一三组合": D("13680000"),
        "处厚新动能私募": D("5052300"),
        "中基兰德": D("4311400"),
        "华银基金百瑞208(山东广电)": D("3263403"),
        "中证500ETF": D("3251086"),
        "深圳天亿投资": D("3100000"),
        "安联万泰36号": D("3039200"),
    },
}
top10_inst_sums = {k: sum(v.values()) for k, v in top10_inst.items()}
check("A3_24ye_top10_inst_sum", top10_inst_sums["2024YE"] == D("99795082"), f"{top10_inst_sums['2024YE']}")
check("A3_25ye_top10_inst_sum", top10_inst_sums["2025YE"] == D("58989660"), f"{top10_inst_sums['2025YE']}")
check("A3_26h1_top10_inst_sum", top10_inst_sums["2026H1"] == D("51057713"), f"{top10_inst_sums['2026H1']}")
check("A3_26q3_top10_inst_sum", top10_inst_sums["2026Q3"] == D("52589834"), f"{top10_inst_sums['2026Q3']}")
top10_inst_shrink_pct = pct(top10_inst_sums["2026Q3"] - top10_inst_sums["2024YE"], top10_inst_sums["2024YE"])
check_close("A3_top10_inst_shrink", top10_inst_shrink_pct, D("-47.30"), D("0.01"))

ss_24ye = (
    top10_inst["2024YE"]["全国社保基金一零二组合"]
    + top10_inst["2024YE"]["基本养老保险基金八零八组合"]
    + top10_inst["2024YE"]["全国社保基金一零一组合"]
    + top10_inst["2024YE"]["社保基金17052组合"]
)
ss_26q3 = top10_inst["2026Q3"]["全国社保基金四一三组合"]
check("A3_ss_24ye", ss_24ye == D("42982256"), f"{ss_24ye}")
check_close("A3_ss_drop_pct", pct(ss_26q3 - ss_24ye, ss_24ye), D("-68.17"), D("0.01"))

hk_24ye = top10_inst["2024YE"]["香港中央结算(北向)"]
hk_25ye = top10_inst["2025YE"]["香港中央结算(北向)"]
hk_26q3 = top10_inst["2026Q3"]["香港中央结算(北向)"]
check_close("A3_hk_24_25_drop", pct(hk_25ye - hk_24ye, hk_24ye), D("-59.51"), D("0.01"))
check_close("A3_hk_25_26q3_reb", pct(hk_26q3 - hk_25ye, hk_25ye), D("48.57"), D("0.01"))

# A4. 玲珑集团合并口径 vs 玲珑轮胎上市公司（非上市端“剪刀差”测算，单位：万元）
group_vs_tire = [
    {
        "period": "2022FY",
        "g_assets": D("4570982.01"), "g_equity": D("2139896.97"),
        "g_rev": D("1836869.27"), "g_np": D("-11861.16"),
        "t_assets": q(D("37382207095") / D("10000")), "t_liab": q(D("18134161695") / D("10000")),
        "t_rev": q(D("17005885671") / D("10000")), "t_np": q(D("291785824") / D("10000")),
    },
    {
        "period": "2023FY",
        "g_assets": D("5165663.03"), "g_equity": D("2318956.05"),
        "g_rev": D("2126535.14"), "g_np": D("118389.55"),
        "t_assets": q(D("43330344330") / D("10000")), "t_liab": q(D("22419370369") / D("10000")),
        "t_rev": q(D("20165274692") / D("10000")), "t_np": q(D("1390607144") / D("10000")),
    },
    {
        "period": "2024FY",
        "g_assets": D("5559753.88"), "g_equity": D("2401295.76"),
        "g_rev": D("2312485.79"), "g_np": D("150938.27"),
        "t_assets": q(D("47083203511") / D("10000")), "t_liab": q(D("25397323408") / D("10000")),
        "t_rev": q(D("22057938923") / D("10000")), "t_np": q(D("1752035423") / D("10000")),
    },
    {
        "period": "9M25",
        "g_assets": D("5643995.15"), "g_equity": D("2532615.51"),
        "g_rev": D("1894381.25"), "g_np": D("106765.53"),
        "t_assets": q(D("47672415027") / D("10000")), "t_liab": q(D("24397323915") / D("10000")),
        "t_rev": q(D("18160803036") / D("10000")),
        "t_np": q(D("1167314311") / D("10000")),  # 注：25Q3未单独披露合并总净利润，采用归母净利润作近似对比（同期少数股东损益仅数万元级）
    },
]
ex_np_cum = D("0")
for row in group_vs_tire:
    row["g_liab"] = row["g_assets"] - row["g_equity"]
    row["g_da_pct"] = pct(row["g_liab"], row["g_assets"])
    row["t_da_pct"] = pct(row["t_liab"], row["t_assets"])
    row["ex_assets"] = row["g_assets"] - row["t_assets"]
    row["ex_liab"] = row["g_liab"] - row["t_liab"]
    row["ex_da_pct"] = pct(row["ex_liab"], row["ex_assets"])
    row["ex_rev"] = row["g_rev"] - row["t_rev"]
    row["ex_np"] = row["g_np"] - row["t_np"]
    ex_np_cum += row["ex_np"]
    check(f"A4_ex_np_neg_{row['period']}", row["ex_np"] < D("0"), f"{row['ex_np']}")
    check(f"A4_ex_da_gt_72_{row['period']}", row["ex_da_pct"] > D("72"), f"{row['ex_da_pct']}")

check_close("A4_ex_assets_24", group_vs_tire[2]["ex_assets"], D("851433.53"), D("0.01"))
check_close("A4_ex_liab_9m25", group_vs_tire[3]["ex_liab"], D("671647.25"), D("0.01"))
check_close("A4_ex_da_9m25", group_vs_tire[3]["ex_da_pct"], D("76.61"), D("0.01"))
check_close("A4_ex_np_cum", ex_np_cum, D("-95942.08"), D("0.05"))


# ==============================================================================
# MODULE B: 三轮贷款增持（5.50 亿）与 1.586 亿股质押/解质押全链条闭环及压力测试
# ==============================================================================
SHARES_BEFORE_R1 = D("575367927")
buyins = [
    {
        "round": "第1轮(2024-08-09~2025-01-22)",
        "plan_low_wan": D("15000"), "plan_high_wan": D("20000"),
        "loan_cap_wan": D("20000"), "bank": "建行烟台分行",
        "shares": D("7981100"), "amount_yuan": D("150002400"),
        "end_shares": D("583349027"),
    },
    {
        "round": "第2轮(2025-05-07~2025-10-30)",
        "plan_low_wan": D("20000"), "plan_high_wan": D("30000"),
        "loan_cap_wan": D("27000"), "bank": "工行山东省分行(承诺<=90%)",
        "shares": D("13295095"), "amount_yuan": D("200000000"),
        "end_shares": D("596644122"),
    },
    {
        "round": "第3轮(2026-05-21~2026-11-16)",
        "plan_low_wan": D("18000"), "plan_high_wan": D("23000"),
        "loan_cap_wan": D("20700"), "bank": "中行山东省分行(1.8%,3年)",
        "shares": D("17924300"), "amount_yuan": D("199987900"),
        "end_shares": D("614568422"),
    },
]
cur_s = SHARES_BEFORE_R1
tot_buyin_shares = D("0")
tot_buyin_amt = D("0")
for b in buyins:
    cur_s += b["shares"]
    check(f"B1_end_shares_{b['round'][:3]}", cur_s == b["end_shares"], f"{cur_s} vs {b['end_shares']}")
    b["avg_px"] = q4(b["amount_yuan"] / b["shares"])
    b["mv_261211"] = q(b["shares"] * PRICE_ANCHOR)
    b["pnl_261211"] = b["mv_261211"] - b["amount_yuan"]
    b["pnl_pct"] = pct(b["pnl_261211"], b["amount_yuan"])
    tot_buyin_shares += b["shares"]
    tot_buyin_amt += b["amount_yuan"]

check("B1_zero_residual_final", cur_s == LL_GROUP_SHARES, f"{cur_s} vs {LL_GROUP_SHARES}")
check("B1_tot_buyin_shares", tot_buyin_shares == D("39200495"), f"{tot_buyin_shares}")
check("B1_tot_buyin_amt", tot_buyin_amt == D("549990300"), f"{tot_buyin_amt}")
check_close("B1_r1_avg_px", buyins[0]["avg_px"], D("18.7947"), D("0.0001"))
check_close("B1_r2_avg_px", buyins[1]["avg_px"], D("15.0431"), D("0.0001"))
check_close("B1_r3_avg_px", buyins[2]["avg_px"], D("11.1574"), D("0.0001"))

BUYIN_BLENDED_AVG = q4(tot_buyin_amt / tot_buyin_shares)
BUYIN_TOT_MV = q(tot_buyin_shares * PRICE_ANCHOR)
BUYIN_TOT_PNL = BUYIN_TOT_MV - tot_buyin_amt
BUYIN_TOT_PNL_PCT = pct(BUYIN_TOT_PNL, tot_buyin_amt)
check_close("B1_blended_avg", BUYIN_BLENDED_AVG, D("14.0302"), D("0.0001"))
check_close("B1_tot_pnl", BUYIN_TOT_PNL, D("-143089161.90"), D("0.01"))
check_close("B1_tot_pnl_pct", BUYIN_TOT_PNL_PCT, D("-26.02"), D("0.01"))

# B2. 2024-2026 质押与解质押逐笔台账零残差闭环
pledge_events = [
    {"date": "2024-01-02(展期)", "ann": "2024-01-03", "party": "国投证券(存量展期)", "delta": D("0"), "bal_after": D("64070000"), "close": D("19.15"), "note": "含30.38M国投证券展期至2025-01-08及另一笔33.69M"},
    {"date": "2024-01-10", "ann": "2024-01-12", "party": "云南国际信托(A)", "delta": D("41000000"), "bal_after": D("105070000"), "close": D("18.80"), "note": "补充流动资金"},
    {"date": "2024-06-12", "ann": "2024-06-14", "party": "云南国际信托(B)", "delta": D("34000000"), "bal_after": D("139070000"), "close": D("18.89"), "note": "补充流动资金"},
    {"date": "2024-06-18", "ann": "2024-06-20", "party": "国投证券(原33.69M)", "delta": D("-33690000"), "bal_after": D("105380000"), "close": D("19.35"), "note": "解除质押"},
    {"date": "2024-07-12", "ann": "2024-07-16", "party": "中原信托", "delta": D("32610000"), "bal_after": D("137990000"), "close": D("18.39"), "note": "补充流动资金"},
    {"date": "2024-07-17", "ann": "2024-07-19", "party": "国投证券(原30.38M)", "delta": D("-30380000"), "bal_after": D("107610000"), "close": D("17.51"), "note": "提前解除展期质押"},
    {"date": "2024-12-11", "ann": "2024-12-13", "party": "云南国际信托(C)", "delta": D("31600000"), "bal_after": D("139210000"), "close": D("19.15"), "note": "补充流动资金"},
    {"date": "2024-12-18", "ann": "2024-12-20", "party": "云南国际信托(D)", "delta": D("7500000"), "bal_after": D("146710000"), "close": D("18.94"), "note": "补充流动资金"},
    {"date": "2024-12-25", "ann": "2024-12-27", "party": "云南国际信托(A)", "delta": D("-41000000"), "bal_after": D("105710000"), "close": D("18.67"), "note": "2024年末余额105.71M闭环"},
    {"date": "2025-03-19", "ann": "2025-03-21", "party": "中信证券", "delta": D("38000000"), "bal_after": D("143710000"), "close": D("18.18"), "note": "原定2026-03-19到期"},
    {"date": "2025-06-27", "ann": "2025-07-01", "party": "云南国际信托(B)", "delta": D("-34000000"), "bal_after": D("109710000"), "close": D("14.66"), "note": "解除质押"},
    {"date": "2025-07-07", "ann": "2025-07-09", "party": "西藏信托(A)", "delta": D("47000000"), "bal_after": D("156710000"), "close": D("14.93"), "note": "置换存量融资"},
    {"date": "2025-07-23", "ann": "2025-08-02", "party": "中原信托(原32.61M)", "delta": D("-32610000"), "bal_after": D("124100000"), "close": D("15.37"), "note": "解除质押"},
    {"date": "2025-11-25", "ann": "2025-11-27", "party": "西藏信托(B:42.9M+10.0M)", "delta": D("52900000"), "bal_after": D("177000000"), "close": D("14.85"), "note": "置换存量债务/偿还债务"},
    {"date": "2025-11-28", "ann": "2025-12-02", "party": "云南国际信托(C)", "delta": D("-31600000"), "bal_after": D("145400000"), "close": D("14.80"), "note": "解除质押"},
    {"date": "2025-12-02", "ann": "2025-12-04", "party": "云南国际信托(D)", "delta": D("-7500000"), "bal_after": D("137900000"), "close": D("14.89"), "note": "2025年末余额137.90M闭环"},
    {"date": "2026-03-19(展期)", "ann": "2026-03-20", "party": "中信证券(38.0M展期)", "delta": D("0"), "bal_after": D("137900000"), "close": D("14.51"), "note": "展期至2027-03-19"},
    {"date": "2026-07-06", "ann": "2026-07-08", "party": "西藏信托(C)", "delta": D("49600000"), "bal_after": D("187500000"), "close": D("10.99"), "note": "置换存量债务"},
    {"date": "2026-07-09", "ann": "2026-07-11", "party": "西藏信托(A)", "delta": D("-47000000"), "bal_after": D("140500000"), "close": D("10.45"), "note": "解除2025-07-07批次"},
    {"date": "2026-10-21(解+质)", "ann": "2026-10-23", "party": "西藏信托(解B 52.9M/质D 71.0M)", "delta": D("18100000"), "bal_after": D("158600000"), "close": D("10.25"), "note": "净增+18.10M，截至2026-12-11余额"},
]
run_bal = D("64070000")
for ev in pledge_events:
    run_bal += ev["delta"]
    check(f"B2_pledge_bal_{ev['date']}", run_bal == ev["bal_after"], f"{run_bal} vs {ev['bal_after']}")

PLEDGED_CUR = D("158600000")
check("B2_pledge_24ye", pledge_events[8]["bal_after"] == D("105710000"), "24YE")
check("B2_pledge_25ye", pledge_events[15]["bal_after"] == D("137900000"), "25YE")
check("B2_pledge_cur", run_bal == PLEDGED_CUR, "26Q4 current")

# 在手存续质押分笔结构（100% 闭环）
active_tranches = [
    {"tranche": "中信证券(2025-03-19质押/2026-03-19展期)", "shares": D("38000000"), "orig_px": D("18.18"), "ref_px": D("14.51"), "maturity": "2027-03-19"},
    {"tranche": "西藏信托-C(2026-07-06质押)", "shares": D("49600000"), "orig_px": D("10.99"), "ref_px": D("10.99"), "maturity": "2027-07-06"},
    {"tranche": "西藏信托-D(2026-10-21质押)", "shares": D("71000000"), "orig_px": D("10.25"), "ref_px": D("10.25"), "maturity": "2027-10-21"},
]
check("B2_active_tranches_sum", sum(t["shares"] for t in active_tranches) == PLEDGED_CUR, "存续质押分笔合计数")
TRUST_SHARES = D("49600000") + D("71000000")
check_close("B2_trust_share_of_pledge", pct(TRUST_SHARES, PLEDGED_CUR), D("76.04"), D("0.01"))
check_close("B2_citic_share_of_pledge", pct(D("38000000"), PLEDGED_CUR), D("23.96"), D("0.01"))
check_close("B2_pledge_of_ll", pct(PLEDGED_CUR, LL_GROUP_SHARES), D("25.81"), D("0.01"))
check_close("B2_pledge_of_family", pct(PLEDGED_CUR, FAMILY_TOTAL_SHARES), D("19.41"), D("0.01"))
check_close("B2_pledge_of_reg", pct(PLEDGED_CUR, SHARES_REG), D("10.84"), D("0.01"))

PLEDGE_MV_261211 = q(PLEDGED_CUR * PRICE_ANCHOR)
check("B2_pledge_mv", PLEDGE_MV_261211 == D("1646268000.00"), f"{PLEDGE_MV_261211}")

# 加权平均质押基准价（按最新合约/展期日基准价 vs 初始质押日基准价）
wavg_orig_px = q4(sum(t["shares"] * t["orig_px"] for t in active_tranches) / PLEDGED_CUR)
wavg_ref_px = q4(sum(t["shares"] * t["ref_px"] for t in active_tranches) / PLEDGED_CUR)
check_close("B2_wavg_orig_px", wavg_orig_px, D("12.3814"), D("0.0001"))
check_close("B2_wavg_ref_px", wavg_ref_px, D("11.5020"), D("0.0001"))
check_close("B2_citic_drop_from_orig", pct(PRICE_ANCHOR - D("18.18"), D("18.18")), D("-42.90"), D("0.01"))
check_close("B2_citic_drop_from_ext", pct(PRICE_ANCHOR - D("14.51"), D("14.51")), D("-28.46"), D("0.01"))

# B3. 条件压力测试（【条件测算】：LTV 30%/40%/50%，预警线 140%，平仓线 130%，按最新合约基准价 ref_px 测算）
stress_scenarios = {}
for ltv_label, ltv in [("LTV_30pct", D("0.30")), ("LTV_40pct", D("0.40")), ("LTV_50pct", D("0.50"))]:
    tot_principal = D("0")
    tr_res = []
    for t in active_tranches:
        prin = q(t["shares"] * t["ref_px"] * ltv)
        warn_px = q(t["ref_px"] * ltv * D("1.40"))
        liq_px = q(t["ref_px"] * ltv * D("1.30"))
        cur_cov_pct = pct(t["shares"] * PRICE_ANCHOR, prin)
        tr_res.append({
            "tranche": t["tranche"],
            "principal_yuan": str(prin),
            "warn_px": str(warn_px),
            "liq_px": str(liq_px),
            "cov_at_1038_pct": str(cur_cov_pct),
            "cushion_to_liq_pct": str(pct(PRICE_ANCHOR - liq_px, PRICE_ANCHOR)),
        })
        tot_principal += prin
    blended_warn = q(tot_principal * D("1.40") / PLEDGED_CUR)
    blended_liq = q(tot_principal * D("1.30") / PLEDGED_CUR)
    blended_cov = pct(PLEDGE_MV_261211, tot_principal)
    stress_scenarios[ltv_label] = {
        "tot_principal_yi": str(q(tot_principal / D("1e8"))),
        "blended_warn_px": str(blended_warn),
        "blended_liq_px": str(blended_liq),
        "blended_cov_at_1038_pct": str(blended_cov),
        "tranches": tr_res,
    }

check("B3_ltv40_prin_range", D("7.25") <= D(stress_scenarios["LTV_40pct"]["tot_principal_yi"]) <= D("7.35"), stress_scenarios["LTV_40pct"]["tot_principal_yi"])
check("B3_ltv50_citic_liq", stress_scenarios["LTV_50pct"]["tranches"][0]["liq_px"] == "9.43", stress_scenarios["LTV_50pct"]["tranches"][0]["liq_px"])
check("B3_ltv50_citic_warn", stress_scenarios["LTV_50pct"]["tranches"][0]["warn_px"] == "10.16", stress_scenarios["LTV_50pct"]["tranches"][0]["warn_px"])
check("B3_261030_low_below_citic_warn", D("9.81") < D("10.16"), "2026-10-30 盘中低点9.81已低于50%LTV展期预警线10.16")

# B4. 玲珑集团上市公司现金分红流入 vs 增持/质押融资利息支出（【条件测算】）
# DPS口径：2024全年 0.367元(Q1 0.091 + Q2 0.100 + Q3 0.162 + Q4 0.014)；2025全年 0.287元(Q1 0.070 + Q2 0.110 + Q3 0.065 + Q4 0.042)；TTM(25Q3+25Q4+26H1)=0.175元
TTM_DPS = D("0.065") + D("0.042") + D("0.068")
check("B4_ttm_dps", TTM_DPS == D("0.175"), f"{TTM_DPS}")
# 按各期末玲珑集团持股数近似计算年度分红：
LL_DIV_24_EST = q(D("579622827") * D("0.367"))
LL_DIV_25_EST = q(D("596644122") * D("0.287"))
LL_DIV_TTM_CUR = q(LL_GROUP_SHARES * TTM_DPS)  # 按最新 614.57M 股口径 TTM
check_close("B4_div_ttm_cur_yi", q(LL_DIV_TTM_CUR / D("1e8")), D("1.08"), D("0.01"))
# 条件假设：增持贷款合计按 4.8-5.0 亿且利率 2.0% 测算（第3轮明确1.8%），信托质押按 40% LTV(7.30亿) / 50% LTV(9.12亿) 及 6%-8% 年化成本测算
EST_BUYIN_INT_ANNUAL = q(D("490000000") * D("0.02"))  # ~980万元
EST_TRUST_INT_BASE = q(D(stress_scenarios["LTV_40pct"]["tot_principal_yi"]) * D("1e8") * D("0.07"))  # 40% LTV * 7% ~ 5108万元
EST_TRUST_INT_HIGH = q(D(stress_scenarios["LTV_50pct"]["tot_principal_yi"]) * D("1e8") * D("0.08"))  # 50% LTV * 8% ~ 7297万元
TOT_FIN_INT_BASE = EST_BUYIN_INT_ANNUAL + EST_TRUST_INT_BASE
TOT_FIN_INT_HIGH = EST_BUYIN_INT_ANNUAL + EST_TRUST_INT_HIGH
check("B4_int_covers_pct_base", pct(TOT_FIN_INT_BASE, LL_DIV_TTM_CUR) > D("55"), "利息占TTM分红超55%")
check("B4_int_covers_pct_high", pct(TOT_FIN_INT_HIGH, LL_DIV_TTM_CUR) > D("75"), "高息情景占TTM分红超75%")


# ==============================================================================
# MODULE C: 9.19亿/9.23亿关联交易审计、非经营性资金占用核查与中小股东反对票图谱
# ==============================================================================
# C1. 2021-2025 年度日常关联采购年报审计值 vs 年初公告初步核算值 + 占营业成本/归母净利比例
rpt_years = [
    {"year": "2021", "plan_wan": D("76112.00"), "prelim_wan": D("70893.97"), "ar_wan": D("70894.00"), "cogs_yuan": D("15372263715"), "attr_np_yuan": D("788711788")},
    {"year": "2022", "plan_wan": D("82158.00"), "prelim_wan": D("66008.58"), "ar_wan": D("66008.58"), "cogs_yuan": D("14690962157"), "attr_np_yuan": D("291616822")},
    {"year": "2023", "plan_wan": D("93024.00"), "prelim_wan": D("83862.55"), "ar_wan": D("83871.12"), "cogs_yuan": D("16076318053"), "attr_np_yuan": D("1390674994")},
    {"year": "2024", "plan_wan": D("107557.00"), "prelim_wan": D("87390.69"), "ar_wan": D("87463.72"), "cogs_yuan": D("17191782641"), "attr_np_yuan": D("1752351636")},
    {"year": "2025", "plan_wan": D("101125.20"), "prelim_wan": D("91939.15"), "ar_wan": D("92290.55"), "cogs_yuan": D("20445464450"), "attr_np_yuan": D("1368870960")},
]
for r in rpt_years:
    r["diff_wan"] = r["ar_wan"] - r["prelim_wan"]
    r["exec_rate_pct"] = pct(r["prelim_wan"], r["plan_wan"])
    r["pct_of_cogs"] = pct(r["ar_wan"] * D("10000"), r["cogs_yuan"])
    r["pct_of_np"] = pct(r["ar_wan"] * D("10000"), r["attr_np_yuan"])

check_close("C1_2025_ar_prelim_diff", rpt_years[4]["diff_wan"], D("351.40"), D("0.01"))
check_close("C1_2025_yoy_pct", pct(rpt_years[4]["ar_wan"] - rpt_years[3]["ar_wan"], rpt_years[3]["ar_wan"]), D("5.52"), D("0.01"))
check_close("C1_2025_rpt_cogs_pct", rpt_years[4]["pct_of_cogs"], D("4.51"), D("0.01"))
check_close("C1_2025_rpt_np_pct", rpt_years[4]["pct_of_np"], D("67.42"), D("0.01"))

# 2025AR Note XIV 附注汇总与第六节一致核验（元）
NOTE14_25_PURCHASE = D("922905504")
check_close("C1_25_note14_vs_sec6", q(NOTE14_25_PURCHASE / D("10000")), D("92290.55"), D("0.01"))

# 2026 计划 vs 2025 初步核算
RPT_2026_PLAN_WAN = D("99854.50")
check_close("C1_2026_plan_yoy_vs_25prelim", pct(RPT_2026_PLAN_WAN - D("91939.15"), D("91939.15")), D("8.61"), D("0.01"))
# 2025 初步核算前两大派系集中度：能源热电系 (49,384.54 + 4,822.28 = 54,206.82) 与 兴隆盛物流系 (29,012.25)
POWER_25_PRELIM = D("49384.54") + D("4822.28")
LOGISTICS_25_PRELIM = D("29012.25")
TOP2_RPT_25 = POWER_25_PRELIM + LOGISTICS_25_PRELIM
check("C1_25_power_sum", POWER_25_PRELIM == D("54206.82"), "能源系合计数")
check_close("C1_25_top2_share", pct(TOP2_RPT_25, D("91939.15")), D("90.52"), D("0.01"))

# C2. 2026H1 vs 2025H1 附注十四（半年报 P149-P155）关联交易剪刀差
H1_26_PURCHASE = D("486499280")
H1_25_PURCHASE = D("426523336")
H1_26_COGS = D("10722938708")
H1_25_COGS = D("9981473602")
H1_26_REV = D("12733281882")
H1_25_REV = D("11811885650")
H1_26_ATTR_NP = D("101441026")
H1_25_ATTR_NP = D("854456636")
H1_26_DED_NP = D("5547461")
H1_25_DED_NP = D("771764318")

check_close("C2_26h1_rpt_yoy", pct(H1_26_PURCHASE - H1_25_PURCHASE, H1_25_PURCHASE), D("14.06"), D("0.01"))
check_close("C2_26h1_rev_yoy", pct(H1_26_REV - H1_25_REV, H1_25_REV), D("7.80"), D("0.01"))
check_close("C2_26h1_np_yoy", pct(H1_26_ATTR_NP - H1_25_ATTR_NP, H1_25_ATTR_NP), D("-88.13"), D("0.01"))
check_close("C2_26h1_dednp_yoy", pct(H1_26_DED_NP - H1_25_DED_NP, H1_25_DED_NP), D("-99.28"), D("0.01"))
check_close("C2_26h1_rpt_cogs_pct", pct(H1_26_PURCHASE, H1_26_COGS), D("4.54"), D("0.01"))
check_close("C2_25h1_rpt_cogs_pct", pct(H1_25_PURCHASE, H1_25_COGS), D("4.27"), D("0.01"))
check_close("C2_26h1_rpt_vs_np_x", q(H1_26_PURCHASE / H1_26_ATTR_NP), D("4.80"), D("0.01"))
check_close("C2_26h1_rpt_vs_dednp_x", q(H1_26_PURCHASE / H1_26_DED_NP), D("87.70"), D("0.01"))

# C3. 关联应收/应付余额 & PwC 资金占用审计闭环
RPT_AR_24YE = D("16962740")
RPT_AR_25YE = D("12609487")
PWC_OP_AR_25YE = D("12417176")  # 普华永道资金占用专项报告期末余额
JINSHAN_PE_OTHER_AR = D("192311")  # 山东玲珑金山私募基金管理有限公司(关联自然人担任董事，不在控股股东附属企业口径)
check("C3_pwc_vs_note14_ar_closure", PWC_OP_AR_25YE + JINSHAN_PE_OTHER_AR == RPT_AR_25YE, "资金占用报告vs附注14精确核对")

RPT_AR_26H1 = D("21254252")
check_close("C3_26h1_ar_surge", pct(RPT_AR_26H1 - RPT_AR_25YE, RPT_AR_25YE), D("68.56"), D("0.01"))
RPT_AP_24YE = D("241393718")
RPT_AP_25YE = D("103601146")
RPT_AP_26H1 = D("105407431")
check_close("C3_25ye_ap_drop", pct(RPT_AP_25YE - RPT_AP_24YE, RPT_AP_24YE), D("-57.08"), D("0.01"))

# C4. 披露了单体财务数据的两家外部关联方对比（万元）
idida = [
    {"p": "2022", "assets": D("5007.35"), "na": D("1945.08"), "rev": D("10793.88"), "np": D("526.82")},
    {"p": "2023", "assets": D("6025.58"), "na": D("2246.56"), "rev": D("13265.77"), "np": D("775.62")},
    {"p": "2024", "assets": D("6323.85"), "na": D("2152.30"), "rev": D("13752.90"), "np": D("923.85")},
    {"p": "9M25", "assets": D("7799.14"), "na": D("3170.16"), "rev": D("9679.17"), "np": D("697.56")},
]
for x in idida:
    x["npm_pct"] = pct(x["np"], x["rev"])
    x["roe_pct"] = pct(x["np"], x["na"])
check_close("C4_idida_24_npm", idida[2]["npm_pct"], D("6.72"), D("0.01"))
check_close("C4_idida_24_roe", idida[2]["roe_pct"], D("42.92"), D("0.01"))
check_close("C4_idida_9m25_npm", idida[3]["npm_pct"], D("7.21"), D("0.01"))

kelintaier = [
    {"p": "2022", "assets": D("36899.76"), "na": D("13736.33"), "rev": D("3532.98"), "np": D("-2233.26")},
    {"p": "2023", "assets": D("37620.80"), "na": D("9796.32"), "rev": D("8243.93"), "np": D("-3518.78")},
    {"p": "2024", "assets": D("37501.44"), "na": D("7453.70"), "rev": D("9462.44"), "np": D("-3359.37")},
    {"p": "9M25", "assets": D("36825.34"), "na": D("6423.81"), "rev": D("8426.60"), "np": D("-1066.32")},
]
kelin_cum_loss = sum(x["np"] for x in kelintaier)
check_close("C4_kelin_cum_loss", kelin_cum_loss, D("-10177.73"), D("0.01"))
check_close("C4_kelin_na_shrink", pct(kelintaier[3]["na"] - kelintaier[0]["na"], kelintaier[0]["na"]), D("-53.24"), D("0.01"))
check_close("C4_kelin_da_9m25", pct(kelintaier[3]["assets"] - kelintaier[3]["na"], kelintaier[3]["assets"]), D("82.56"), D("0.01"))

# C5. 2025-2026 股东会 5%以下中小股东反对票图谱
agm_minority_votes = [
    {"date": "2025-02-11", "meeting": "2025临1", "item": "2024执行及2025关联交易计划", "for": D("83072271"), "against": D("1488871"), "abstain": D("188204"), "rep_opp_pct": D("1.7567")},
    {"date": "2025-05-15", "meeting": "2024年股", "item": "24Q4/25Q1分红及授权", "for": D("72180228"), "against": D("4605095"), "abstain": D("682903"), "rep_opp_pct": D("5.9444")},
    {"date": "2025-05-15", "meeting": "2024年股", "item": "2025银行授信及担保额度", "for": D("60908786"), "against": D("15832737"), "abstain": D("726703"), "rep_opp_pct": D("20.4377")},
    {"date": "2025-11-12", "meeting": "2025临3", "item": "续聘普华永道为2025审计数师", "for": D("9564649"), "against": D("4160564"), "abstain": D("414249"), "rep_opp_pct": D("29.4251")},
    {"date": "2025-11-12", "meeting": "2025临3", "item": "与控股股东签关联框架协议", "for": D("11984253"), "against": D("1813854"), "abstain": D("341355"), "rep_opp_pct": D("12.8283")},
    {"date": "2026-02-09", "meeting": "2026临1", "item": "2025执行及2026关联交易计划", "for": D("12082415"), "against": D("3009713"), "abstain": D("158949"), "rep_opp_pct": D("19.7344")},
    {"date": "2026-05-19", "meeting": "2025年股", "item": "25Q4分红方案及授权", "for": D("26212324"), "against": D("4385531"), "abstain": D("278605"), "rep_opp_pct": D("14.2034")},
    {"date": "2026-05-19", "meeting": "2025年股", "item": "2025高管薪酬考核及2026计划", "for": D("24665141"), "against": D("5779831"), "abstain": D("431488"), "rep_opp_pct": D("18.7192")},
    {"date": "2026-05-19", "meeting": "2025年股", "item": "2026银行授信及担保额度", "for": D("19168496"), "against": D("11252686"), "abstain": D("455278"), "rep_opp_pct": D("36.4442")},
    {"date": "2026-05-19", "meeting": "2025年股", "item": "2026商品期货及外汇套保", "for": D("25954951"), "against": D("4502431"), "abstain": D("419078"), "rep_opp_pct": D("14.5820")},
    {"date": "2026-05-19", "meeting": "2025年股", "item": "董事高管薪酬与考核管理制度", "for": D("25019705"), "against": D("5525931"), "abstain": D("330824"), "rep_opp_pct": D("17.8969")},
    {"date": "2026-05-19", "meeting": "2025年股", "item": "为董监高购买责任保险", "for": D("24720688"), "against": D("5620254"), "abstain": D("535518"), "rep_opp_pct": D("18.2023")},
    {"date": "2026-05-27", "meeting": "2026临2", "item": "回购股份用途(1.01)", "for": D("34236077"), "against": D("2482810"), "abstain": D("148905"), "rep_opp_pct": D("6.7343")},
    {"date": "2026-05-27", "meeting": "2026临2", "item": "终止陕西铜川项目", "for": D("33748679"), "against": D("2657635"), "abstain": D("461478"), "rep_opp_pct": D("7.2085")},
    {"date": "2026-06-12", "meeting": "2026临3", "item": "终止境外巴西项目", "for": D("32800898"), "against": D("1984170"), "abstain": D("718800"), "rep_opp_pct": D("5.5886")},
    {"date": "2026-10-12", "meeting": "2026临4", "item": "变更会计师事务所为德勤华永", "for": D("19844916"), "against": D("2328894"), "abstain": D("361451"), "rep_opp_pct": D("10.3344")},
]
for v in agm_minority_votes:
    tot_v = v["for"] + v["against"] + v["abstain"]
    calc_opp = pct(v["against"], tot_v, "0.0001")
    check_close(f"C5_vote_{v['date']}_{v['item'][:6]}", calc_opp, v["rep_opp_pct"], D("0.0002"))

check_close(
    "C5_credit_opp_surge_pp",
    D("36.4442") - D("20.4377"),
    D("16.0065"),
    D("0.0001"),
)
check_close(
    "C5_rpt_opp_surge_pp",
    D("19.7344") - D("1.7567"),
    D("17.9777"),
    D("0.0001"),
)
check_close(
    "C5_auditor_opp_drop_pp",
    D("10.3344") - D("29.4251"),
    D("-19.0907"),
    D("0.0001"),
)


# ==============================================================================
# MODULE D: 董事会席位、审计师换聘费用、高管薪酬业绩背离、零股权激励与 CFO 空窗期
# ==============================================================================
# D1. 2025年7月换届后的第六届董事会席位构成（共11名）
BOARD_TOTAL = D("11")
BOARD_GROUP_AFFIL = D("6")   # 王锋(集团董事)、王琳(集团总裁/党委书记/董事)、张琦(集团副总裁/董事)、孙松涛(集团董事)、冯宝春(集团监事)、李伟(集团监事)
BOARD_INDEP = D("4")         # 潘爱玲、甘俊英、张宏、关忠良
BOARD_EMP = D("1")           # 张卫卫(至2026-01-22) -> 王少艺(合规部总监, 2026-01-22起)
check("D1_board_sum", BOARD_GROUP_AFFIL + BOARD_INDEP + BOARD_EMP == BOARD_TOTAL, "董事会11席闭环")
check_close("D1_group_affil_pct", pct(BOARD_GROUP_AFFIL, BOARD_TOTAL), D("54.55"), D("0.01"))
check_close("D1_indep_pct", pct(BOARD_INDEP, BOARD_TOTAL), D("36.36"), D("0.01"))

# 专门委员会独立董事占比
committees = [
    {"name": "审计委员会", "total": D("3"), "indep": D("3"), "chair": "潘爱玲(独立董事)"},
    {"name": "提名委员会", "total": D("4"), "indep": D("3"), "chair": "张宏(独立董事)"},
    {"name": "薪酬与考核委员会", "total": D("4"), "indep": D("3"), "chair": "关忠良(独立董事)"},
    {"name": "战略决策委员会", "total": D("5"), "indep": D("2"), "chair": "王锋(董事长)"},
    {"name": "可持续发展委员会", "total": D("5"), "indep": D("0"), "chair": "王锋(董事长)"},
    {"name": "合规管理委员会", "total": D("4"), "indep": D("0"), "chair": "王锋(董事长)"},
]
for c in committees:
    c["indep_pct"] = pct(c["indep"], c["total"])
check("D1_audit_100_indep", committees[0]["indep_pct"] == D("100.00"), "审计委员会100%独董")
check("D1_compliance_0_indep", committees[5]["indep_pct"] == D("0.00"), "合规管理委员会0独董")

# D2. 2021-2026 审计费用（万元）：普华永道中天(第12-16年) -> 德勤华永(2026)
audit_fees = [
    {"year": "2021", "firm": "普华永道中天", "tenure": D("12"), "fin": D("249"), "ic": D("60")},
    {"year": "2022", "firm": "普华永道中天", "tenure": D("13"), "fin": D("249"), "ic": D("60")},
    {"year": "2023", "firm": "普华永道中天", "tenure": D("14"), "fin": D("286"), "ic": D("60")},
    {"year": "2024", "firm": "普华永道中天", "tenure": D("15"), "fin": D("251"), "ic": D("60")},
    {"year": "2025", "firm": "普华永道中天", "tenure": D("16"), "fin": D("204"), "ic": D("60")},
    {"year": "2026", "firm": "德勤华永", "tenure": D("1"), "fin": D("228"), "ic": D("60")},
]
for af in audit_fees:
    af["total"] = af["fin"] + af["ic"]
check("D2_fee_2025", audit_fees[4]["total"] == D("264"), "25FY总审计费264万")
check("D2_fee_2026", audit_fees[5]["total"] == D("288"), "26FY德勤报价288万")
check_close("D2_fee_25_drop", pct(D("264") - D("311"), D("311")), D("-15.11"), D("0.01"))
check_close("D2_fee_26_jump", pct(D("288") - D("264"), D("264")), D("9.09"), D("0.01"))
check_close("D2_fin_fee_26_jump", pct(D("228") - D("204"), D("204")), D("11.76"), D("0.01"))

# D3. 高管薪酬（附注14关键管理人员报酬 & 2025AR 逐人明细）与业绩背离
comp_series = [
    {"period": "2021FY", "comp_wan": D("631.34"), "attr_np_wan": q(D("788711788") / D("10000"))},
    {"period": "2022FY", "comp_wan": D("653.39"), "attr_np_wan": q(D("291616822") / D("10000"))},
    {"period": "2023FY", "comp_wan": D("1049.91"), "attr_np_wan": q(D("1390674994") / D("10000"))},
    {"period": "2024FY", "comp_wan": D("1201.62"), "attr_np_wan": q(D("1752351636") / D("10000"))},
    {"period": "2025FY", "comp_wan": D("1197.93"), "attr_np_wan": q(D("1368870960") / D("10000"))},
    {"period": "2025H1", "comp_wan": D("452.92"), "attr_np_wan": q(D("854456636") / D("10000"))},
    {"period": "2026H1", "comp_wan": D("637.39"), "attr_np_wan": q(D("101441026") / D("10000"))},
]
for c in comp_series:
    c["comp_pct_of_np"] = pct(c["comp_wan"], c["attr_np_wan"])

check_close("D3_25_comp_vs_21_pct", pct(D("1197.93") - D("631.34"), D("631.34")), D("89.74"), D("0.01"))
check_close("D3_25_comp_yoy", pct(D("1197.93") - D("1201.62"), D("1201.62")), D("-0.31"), D("0.01"))
check_close("D3_25_np_yoy", pct(D("136887.10") - D("175235.16"), D("175235.16")), D("-21.88"), D("0.01"))
check_close("D3_26h1_comp_yoy", pct(D("637.39") - D("452.92"), D("452.92")), D("40.73"), D("0.01"))
check_close("D3_26h1_comp_pct_np", pct(D("637.39"), q(D("101441026") / D("10000"))), D("6.28"), D("0.01"))
check_close("D3_26h1_comp_vs_dednp", pct(D("637.39"), q(D("5547461") / D("10000"))), D("114.90"), D("0.01"))

# 2025AR P42-43 逐人税前薪酬与 P49 实发/递延闭环
exec_25_details = [
    ("王锋(董事长/前总裁)", D("262.23"), D("0")),
    ("王琳(副董事长)", D("0"), D("0")),
    ("潘爱玲(独立董事)", D("12.71"), D("0")),
    ("甘俊英(独立董事)", D("8.15"), D("0")),
    ("张宏(独立董事)", D("6.09"), D("0")),
    ("关忠良(独立董事)", D("6.09"), D("0")),
    ("张琦(董事)", D("0"), D("0")),
    ("孙松涛(董事/副总裁/董秘)", D("89.96"), D("88500")),
    ("冯宝春(董事/副总裁)", D("114.18"), D("87500")),
    ("李伟(董事/副总裁)", D("66.39"), D("129500")),
    ("张卫卫(前职工董事/现任副总裁)", D("26.49"), D("15000")),
    ("吕晓燕(前副总裁/财务总监)", D("224.91"), D("92441")),
    ("李建星(副总裁)", D("108.86"), D("0")),
    ("郭昆涛(副总裁)", D("92.34"), D("0")),
    ("徐永超(副总裁)", D("85.15"), D("40300")),
    ("魏胜(前副总裁/离任)", D("81.12"), D("0")),
    ("刘惠荣(前独立董事)", D("6.63"), D("0")),
    ("温德成(前独立董事)", D("6.63"), D("0")),
    ("王立江(2026-01起副总裁)", D("0"), D("134500")),
]
SUM_EXEC_COMP = sum(x[1] for x in exec_25_details)
SUM_EXEC_SHARES = sum(x[2] for x in exec_25_details)
COMP_PAID_CASH = D("836.98")
COMP_DEFERRED = D("360.95")

check("D3_25_indiv_sum", SUM_EXEC_COMP == D("1197.93"), f"{SUM_EXEC_COMP}")
check("D3_25_paid_plus_def", COMP_PAID_CASH + COMP_DEFERRED == D("1197.93"), "实发+递延精确等于总薪酬")
check_close("D3_25_deferred_pct", pct(COMP_DEFERRED, D("1197.93")), D("30.13"), D("0.01"))
check("D3_exec_shares_sum", SUM_EXEC_SHARES == D("587741"), f"{SUM_EXEC_SHARES}")
check_close("D3_exec_shares_reg_pct", pct(SUM_EXEC_SHARES, SHARES_REG, "0.0001"), D("0.0402"), D("0.0001"))

LV_MV_261211 = q(D("92441") * PRICE_ANCHOR)
check("D3_lv_mv", LV_MV_261211 == D("959537.58"), f"{LV_MV_261211}")

# D4. 2019/2020 股权激励及 2022 冲回 + CFO 空窗期计算
SBP_2021_EXP = D("83132251")
SBP_2022_REV = D("-23267096")
SBP_2021_CAPRES = D("176462936")
SBP_2022_CAPRES = D("153195840")
check("D4_sbp_capres_bridge", SBP_2021_CAPRES + SBP_2022_REV == SBP_2022_CAPRES, "2022股份支付冲回与资本公积精确勾稽")

CFO_RESIGN_DATE = date(2026, 11, 5)
ANCHOR_CHECK_DATE = date(2026, 12, 14)
CFO_VACANCY_DAYS = (ANCHOR_CHECK_DATE - CFO_RESIGN_DATE).days
check("D4_cfo_vacancy_days", CFO_VACANCY_DAYS == 39, f"{CFO_VACANCY_DAYS}")


# ==============================================================================
# 组装输出 JSON（所有 Decimal 序列化为字符串保证绝对精度）
# ==============================================================================
def dec_to_str(obj):
    if isinstance(obj, Decimal):
        return str(obj)
    if isinstance(obj, dict):
        return {k: dec_to_str(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [dec_to_str(v) for v in obj]
    return obj


output_data = {
    "meta": {
        "script": "verify_ch5.py",
        "chapter": "第5章：王氏家族治理、控股股东质押/增持博弈、关联交易与高管换防审计",
        "anchor_date": "2026-12-11",
        "audit_date": "2026-12-14",
        "price_rmb": PRICE_ANCHOR,
        "shares_reg": SHARES_REG,
        "treasury_shares_261130": TREASURY_SHARES_261130,
        "shares_ex_treasury": SHARES_EX,
        "mcap_reg_rmb": MCAP_REG,
        "mcap_ex_rmb": MCAP_EX,
        "assertions_total": passed + failed,
        "assertions_passed": passed,
        "assertions_failed": failed,
    },
    "module_a_ownership_and_group": {
        "controlling_group_261116": {
            "linglong_group_shares": LL_GROUP_SHARES,
            "linglong_group_reg_pct": LL_GROUP_REG_PCT,
            "linglong_group_voting_pct": LL_GROUP_VOTING_PCT,
            "yingcheng_shares": YINGCHENG_SHARES,
            "yingcheng_reg_pct": YINGCHENG_REG_PCT,
            "wang_xicheng_direct": WANG_XICHENG_DIRECT,
            "family_total_shares": FAMILY_TOTAL_SHARES,
            "family_reg_pct": FAMILY_REG_PCT,
            "family_voting_pct": FAMILY_VOTING_PCT,
            "family_mv_261211_rmb": FAMILY_MV_261211,
            "minority_ex_treasury_shares": MINORITY_EX_TREASURY,
            "minority_voting_pct": MINORITY_VOTING_PCT,
        },
        "wang_family_lookthrough": {
            "group_equity": group_equity,
            "yingcheng_equity": yingcheng_equity,
            "effective_shares": {k: q(v) for k, v in lookthrough_shares.items()},
            "effective_reg_pct": {k: pct(v, SHARES_REG, "0.0001") for k, v in lookthrough_shares.items()},
            "core4_reg_pct": pct(WANG_CORE4_SHARES, SHARES_REG, "0.0001"),
        },
        "top10_institutional_shares": {
            "details": top10_inst,
            "totals": top10_inst_sums,
            "top10_inst_reg_pct": {k: pct(v, SHARES_REG) for k, v in top10_inst_sums.items()},
            "shrink_24ye_to_26q3_pct": top10_inst_shrink_pct,
            "social_security_24ye": ss_24ye,
            "social_security_26q3": ss_26q3,
        },
        "group_vs_tire_ex_listed_wan": group_vs_tire,
        "ex_listed_cum_np_22_9m25_wan": ex_np_cum,
    },
    "module_b_buyins_and_pledge_stress": {
        "buyins": buyins,
        "buyins_summary": {
            "shares_before_r1": SHARES_BEFORE_R1,
            "total_added_shares": tot_buyin_shares,
            "shares_after_r3": cur_s,
            "total_amount_rmb": tot_buyin_amt,
            "blended_avg_px": BUYIN_BLENDED_AVG,
            "mv_261211_rmb": BUYIN_TOT_MV,
            "unrealized_pnl_rmb": BUYIN_TOT_PNL,
            "unrealized_pnl_pct": BUYIN_TOT_PNL_PCT,
        },
        "pledge_events": pledge_events,
        "active_pledge_261211": {
            "pledged_shares": PLEDGED_CUR,
            "pct_of_linglong_group": pct(PLEDGED_CUR, LL_GROUP_SHARES),
            "pct_of_family": pct(PLEDGED_CUR, FAMILY_TOTAL_SHARES),
            "pct_of_reg": pct(PLEDGED_CUR, SHARES_REG),
            "mv_261211_rmb": PLEDGE_MV_261211,
            "trust_shares": TRUST_SHARES,
            "trust_share_of_pledged_pct": pct(TRUST_SHARES, PLEDGED_CUR),
            "wavg_orig_px": wavg_orig_px,
            "wavg_ref_px": wavg_ref_px,
            "tranches": active_tranches,
        },
        "conditional_stress_scenarios": stress_scenarios,
        "dividend_vs_debt_service_estimate": {
            "ttm_dps": TTM_DPS,
            "ll_div_24_est_rmb": LL_DIV_24_EST,
            "ll_div_25_est_rmb": LL_DIV_25_EST,
            "ll_div_ttm_cur_rmb": LL_DIV_TTM_CUR,
            "est_buyin_int_annual_rmb": EST_BUYIN_INT_ANNUAL,
            "est_trust_int_base_rmb": EST_TRUST_INT_BASE,
            "est_trust_int_high_rmb": EST_TRUST_INT_HIGH,
            "tot_fin_int_base_rmb": TOT_FIN_INT_BASE,
            "tot_fin_int_high_rmb": TOT_FIN_INT_HIGH,
            "base_int_to_ttm_div_pct": pct(TOT_FIN_INT_BASE, LL_DIV_TTM_CUR),
            "high_int_to_ttm_div_pct": pct(TOT_FIN_INT_HIGH, LL_DIV_TTM_CUR),
        },
    },
    "module_c_rpt_occupation_and_votes": {
        "annual_rpt_purchases_21_25": rpt_years,
        "rpt_2026_plan_wan": RPT_2026_PLAN_WAN,
        "rpt_2025_prelim_top2_pct": pct(TOP2_RPT_25, D("91939.15")),
        "h1_2026_vs_2025_note14": {
            "h1_26_purchase_rmb": H1_26_PURCHASE,
            "h1_25_purchase_rmb": H1_25_PURCHASE,
            "yoy_pct": pct(H1_26_PURCHASE - H1_25_PURCHASE, H1_25_PURCHASE),
            "h1_26_cogs_pct": pct(H1_26_PURCHASE, H1_26_COGS),
            "h1_25_cogs_pct": pct(H1_25_PURCHASE, H1_25_COGS),
            "h1_26_to_attr_np_x": q(H1_26_PURCHASE / H1_26_ATTR_NP),
            "h1_26_to_ded_np_x": q(H1_26_PURCHASE / H1_26_DED_NP),
        },
        "ar_ap_and_pwc_occupation": {
            "ar_24ye_rmb": RPT_AR_24YE,
            "ar_25ye_rmb": RPT_AR_25YE,
            "pwc_op_ar_25ye_rmb": PWC_OP_AR_25YE,
            "jinshan_pe_other_ar_rmb": JINSHAN_PE_OTHER_AR,
            "ar_26h1_rmb": RPT_AR_26H1,
            "ar_26h1_vs_25ye_pct": pct(RPT_AR_26H1 - RPT_AR_25YE, RPT_AR_25YE),
            "ap_24ye_rmb": RPT_AP_24YE,
            "ap_25ye_rmb": RPT_AP_25YE,
            "ap_26h1_rmb": RPT_AP_26H1,
        },
        "counterparties_financials": {
            "idida_wan": idida,
            "kelintaier_wan": kelintaier,
            "kelintaier_cum_loss_wan": kelin_cum_loss,
        },
        "agm_minority_votes": agm_minority_votes,
    },
    "module_d_board_auditor_and_exec": {
        "board_composition": {
            "total": BOARD_TOTAL,
            "group_affiliated": BOARD_GROUP_AFFIL,
            "independent": BOARD_INDEP,
            "employee_director": BOARD_EMP,
            "committees": committees,
        },
        "audit_fees_21_26_wan": audit_fees,
        "exec_comp_series_wan": comp_series,
        "exec_25_split": {
            "total_wan": SUM_EXEC_COMP,
            "paid_cash_wan": COMP_PAID_CASH,
            "deferred_wan": COMP_DEFERRED,
            "deferred_pct": pct(COMP_DEFERRED, SUM_EXEC_COMP),
            "exec_shares_total": SUM_EXEC_SHARES,
            "lv_xiaoyan_shares": D("92441"),
            "lv_xiaoyan_mv_261211_rmb": LV_MV_261211,
            "cfo_vacancy_days_to_261214": CFO_VACANCY_DAYS,
        },
        "sbp_21_22": {
            "exp_2021_rmb": SBP_2021_EXP,
            "rev_2022_rmb": SBP_2022_REV,
            "cap_res_2021_rmb": SBP_2021_CAPRES,
            "cap_res_2022_rmb": SBP_2022_CAPRES,
        },
    },
}

OUT_JSON.write_text(json.dumps(dec_to_str(output_data), ensure_ascii=False, indent=2), encoding="utf-8")

print(f"=== verify_ch5.py COMPLETED ===")
print(f"Assertions passed: {passed}, failed: {failed}, total: {passed + failed}")
if failures:
    for f_msg in failures:
        print("FAIL:", f_msg)
    raise SystemExit(1)
print("ALL PASSED (0 failed) ->", OUT_JSON)
