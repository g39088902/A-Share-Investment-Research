#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
广日股份（600894.SH）第 2 章：核心利润基石穿透 —— 日立电梯（中国）30%股权、地产下行周期与旧改/维保转型
Python Decimal 零残差复算与校验脚本
生成：../日立核心资产与行业周期复算数据_20261213.json
"""

from decimal import Decimal, ROUND_HALF_UP
import json
import os

D = Decimal
assert_count = 0
failed_assertions = 0


def check(cond: bool, msg: str):
    global assert_count, failed_assertions
    assert_count += 1
    if not cond:
        failed_assertions += 1
        raise AssertionError(f"ASSERTION FAILED: {msg}")


def q(val: Decimal, unit: str = "0.01") -> str:
    return str(val.quantize(D(unit), rounding=ROUND_HALF_UP))


def q4(val: Decimal) -> str:
    return str(val.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def pct(num: Decimal, den: Decimal, dp: str = "0.01") -> Decimal:
    return (num / den * D("100")).quantize(D(dp), rounding=ROUND_HALF_UP)


# ==============================================================================
# 0. 冻结截面估值锚（复用第 1 章 2026-12-11 收盘口径）
# ==============================================================================
anchor = {
    "close_date": "2026-12-11",
    "guangri": {
        "price": D("7.66"),
        "shares": D("847206229"),
        "mkt_cap_yi": D("64.8960"),
        "equity_parent_26q3_yi": D("87.5749"),
        "pb": D("0.7410"),
        "pe_ttm": D("11.23"),
        "ttm_dps": D("0.50"),
        "div_yield_pct": D("6.53"),
        "gross_net_cash_yi": D("34.6880"),
        "avail_net_cash_yi": D("33.1977"),
    },
    "smec": {
        "code": "600835.SH",
        "price": D("16.26"),
        "shares_post_cancel": D("1002284533"),  # 2026-10-20注销B股后总股本（2026Q3 P.4）
        "mkt_cap_yi": D("162.9715"),
        "equity_parent_26q3_yuan": D("14298021831.00"),
    },
    "canny": {
        "code": "002367.SZ",
        "price": D("5.01"),
        "shares_26q3": D("797745456"),
        "mkt_cap_yi": D("39.9670"),
        "equity_parent_26q3_yuan": D("3608444216.44"),
    },
}
check(
    q(anchor["smec"]["price"] * anchor["smec"]["shares_post_cancel"] / D("1e8"), "0.01") == "162.97",
    "SMEC mkt cap 162.97 yi",
)
check(
    q(anchor["canny"]["price"] * anchor["canny"]["shares_26q3"] / D("1e8"), "0.01") == "39.97",
    "Canny mkt cap 39.97 yi",
)

# ==============================================================================
# 1. 日立电梯（中国）2020-2026H1 全周期资产负债表、损益表与权益法钩稽
#    数据源：广日股份 2021-2025AR 附注"重要联营企业的主要财务信息" & "长期股权投资" & 2024H1/2025H1/2026H1
# ==============================================================================
hitachi_periods = {
    "2020": {
        "ca": D("30027534718.40"),
        "nca": D("2547824251.60"),
        "assets": D("32575358970.00"),
        "cl": D("20045326137.88"),
        "ncl": D("171747767.57"),
        "liab": D("20217073905.45"),
        "minority_eq": D("1449881929.10"),
        "parent_eq": D("10908403135.45"),
        "share_30pct": D("3272520940.64"),
        "unrealized_adj": D("-30594624.54"),
        "book_consol": D("3241926316.10"),
        "book_parent": D("3272520940.64"),
        "rev": D("22074257637.67"),
        "np": D("2394511617.12"),
        "eq_method_inc": None,  # 2020未在2021AR单列日立中国权益法损益（含恩华特-1.56万）
        "div_received_curr_yr": D("283622305.54"),  # 160,622,305.54(2019常规) + 123,000,000.00(特别分红)
        "div_regular_curr_yr": D("160622305.54"),
        "div_special_curr_yr": D("123000000.00"),
        "other_eq_chg": None,
        "other_unrealized_release": None,
    },
    "2021": {
        "ca": D("30589951344.70"),
        "nca": D("2656838991.08"),
        "assets": D("33246790335.78"),
        "cl": D("20544782383.21"),
        "ncl": D("252860176.69"),
        "liab": D("20797642559.90"),
        "minority_eq": D("1585339744.97"),
        "parent_eq": D("10863808030.91"),
        "share_30pct": D("3259142409.27"),
        "unrealized_adj": D("-23076209.62"),
        "book_consol": D("3236066199.65"),
        "book_parent": D("3259142409.27"),
        "rev": D("26965412708.76"),
        "np": D("2859919435.75"),
        "eq_method_inc": D("581603362.12"),
        "div_received_curr_yr": D("597142242.93"),  # 2021-06-17公告：2020年度分红
        "div_regular_curr_yr": D("597142242.93"),
        "div_special_curr_yr": D("0"),
        "other_eq_chg": D("2160349.44"),
        "other_unrealized_release": D("7518414.92"),
    },
    "2022": {
        "ca": D("30567531920.72"),
        "nca": D("2610602196.57"),
        "assets": D("33178134117.29"),
        "cl": D("19998675329.83"),
        "ncl": D("228925944.23"),
        "liab": D("20227601274.06"),
        "minority_eq": D("1576557482.85"),
        "parent_eq": D("11373975360.38"),
        "share_30pct": D("3412192608.12"),
        "unrealized_adj": D("-22471213.58"),
        "book_consol": D("3389721394.54"),
        "book_parent": D("3412192608.12"),
        "rev": D("25097763648.01"),
        "np": D("2797663849.21"),
        "eq_method_inc": D("616598128.96"),
        "div_received_curr_yr": D("470700000.00"),  # 2022-06-10公告：2021年度分红
        "div_regular_curr_yr": D("470700000.00"),
        "div_special_curr_yr": D("0"),
        "other_eq_chg": D("7152069.89"),
        "other_unrealized_release": D("604996.04"),
    },
    "2023": {
        "ca": D("31408563892.79"),
        "nca": D("3244604990.63"),
        "assets": D("34653168883.42"),
        "cl": D("22400879905.18"),
        "ncl": D("250360415.94"),
        "liab": D("22651240321.12"),
        "minority_eq": D("1716065662.73"),
        "parent_eq": D("10285862899.57"),
        "share_30pct": D("3085758869.88"),
        "unrealized_adj": D("-22886281.69"),
        "book_consol": D("3062872588.19"),
        "book_parent": D("3085758869.88"),
        "rev": D("27521995302.63"),
        "np": D("3476175290.43"),
        "eq_method_inc": D("777326031.85"),
        "div_received_curr_yr": D("1015995857.96"),  # 420M(2023-03-28未分配利润) + 595,995,857.96(2023-10-21 2022年度)
        "div_regular_curr_yr": D("595995857.96"),
        "div_special_curr_yr": D("420000000.00"),
        "other_eq_chg": D("-87763912.13"),  # 永大电梯同一控制/关联并购整合冲减资本公积
        "other_unrealized_release": D("-415068.11"),
    },
    "2024": {
        "ca": D("27585652722.15"),
        "nca": D("3120566332.64"),
        "assets": D("30706219054.79"),
        "cl": D("18066291211.87"),
        "ncl": D("191622935.65"),
        "liab": D("18257914147.52"),
        "minority_eq": D("1736430505.76"),
        "parent_eq": D("10711874401.51"),
        "share_30pct": D("3213562320.47"),
        "unrealized_adj": D("-20262065.31"),
        "book_consol": D("3193300255.16"),
        "book_parent": D("3213562320.47"),
        "rev": D("27562116333.36"),
        "np": D("3320414027.33"),
        "eq_method_inc": D("726331893.54"),
        "div_received_curr_yr": D("596264570.54"),  # 2024-06-26公告：2023年度分红
        "div_regular_curr_yr": D("596264570.54"),
        "div_special_curr_yr": D("0"),
        "other_eq_chg": D("-2263872.41"),
        "other_unrealized_release": D("2624216.38"),
    },
    "2025": {
        "ca": D("27101696236.01"),
        "nca": D("3107987804.79"),
        "assets": D("30209684040.80"),
        "cl": D("17817163214.24"),
        "ncl": D("194405509.27"),
        "liab": D("18011568723.51"),
        "minority_eq": D("1790253662.15"),
        "parent_eq": D("10407861655.14"),
        "share_30pct": D("3122358496.54"),
        "unrealized_adj": D("-16251975.96"),
        "book_consol": D("3106106520.58"),
        "book_parent": D("3122358496.54"),
        "rev": D("22530777499.49"),
        "np": D("2220918958.07"),
        "np_parent_disclosed": D("1749940000"),  # 2025AR P.27: 174,994万元
        "eq_method_inc": D("524981734.68"),
        "div_received_curr_yr": D("610637318.24"),  # 2025-06-26公告：2024年度分红
        "div_regular_curr_yr": D("610637318.24"),
        "div_special_curr_yr": D("0"),
        "other_eq_chg": D("-5548240.37"),
        "other_unrealized_release": D("4010089.35"),
    },
    "2024H1": {
        "ca": D("28687369574.82"),
        "nca": D("3203006460.45"),
        "assets": D("31890376035.27"),
        "cl": D("20752919747.77"),
        "ncl": D("325076117.31"),
        "liab": D("21077995865.08"),
        "minority_eq": D("1533490082.36"),
        "parent_eq": D("9278890087.83"),
        "share_30pct": D("2783667026.35"),
        "book_consol": D("2719746004.30"),
        "rev": D("11791140000"),  # 2024H1 P.19: 1,179,114万元
        "np": D("1188560596.60"),
        "eq_method_inc": D("250824094.78"),
        "div_received_curr_yr": D("596264570.54"),
    },
    "2025H1": {
        "ca": D("25978153197.34"),
        "nca": D("3181798556.84"),
        "assets": D("29159951754.18"),
        "cl": D("18278799710.37"),
        "ncl": D("280079171.99"),
        "liab": D("18558878882.36"),
        "minority_eq": D("1545340824.06"),
        "parent_eq": D("9055732047.76"),
        "share_30pct": D("2716719614.33"),
        "book_consol": D("2712649063.47"),
        "rev": D("9480430000"),  # 2025H1 P.17: 948,043万元
        "np": D("590167657.19"),
        "eq_method_inc": D("125843602.19"),
        "div_received_curr_yr": D("610637318.24"),
    },
    "2026H1": {
        "ca": D("25616712780.43"),
        "nca": D("3140572738.39"),
        "assets": D("28757285518.82"),
        "cl": D("17516335013.94"),
        "ncl": D("354314404.81"),
        "liab": D("17870649418.75"),
        "minority_eq": D("1579419984.11"),
        "parent_eq": D("9307216115.96"),
        "share_30pct": D("2792164834.79"),
        "unrealized_adj": D("-12273950.96"),  # 2025YE -16,251,975.96 + 释放3,978,025.00 = -12,273,950.96
        "book_consol": D("2778630901.33"),
        "book_parent": D("2790904852.29"),  # 2026H1 P.151
        "rev": D("9402460000"),  # 2026H1 P.18: 940,246万元
        "np": D("535107282.41"),
        "np_parent_disclosed": D("385610000"),  # 2026H1 P.18: 38,561万元
        "eq_method_inc": D("115682232.62"),
        "div_received_curr_yr": D("447135876.87"),  # 2026-06-24公告：2025年度分红
        "other_unrealized_release": D("3978025.00"),
    },
}

hitachi_summary = {}
prev_yr_book = None
prev_yr_parent = None
for k, d in hitachi_periods.items():
    check(d["ca"] + d["nca"] == d["assets"], f"{k} assets sum")
    check(d["cl"] + d["ncl"] == d["liab"], f"{k} liab sum")
    net_eq = d["assets"] - d["liab"]
    check(d["minority_eq"] + d["parent_eq"] == net_eq, f"{k} equity split")
    check(
        abs((d["parent_eq"] * D("0.30")) - d["share_30pct"]) <= D("0.02"),
        f"{k} 30% share (<=0.02 yuan rounding diff)",
    )
    if "unrealized_adj" in d:
        check(
            d["book_parent"] + d["unrealized_adj"] == d["book_consol"],
            f"{k} parent+unrealized==consol",
        )
    if k in ["2020", "2021", "2022", "2023", "2024", "2025"]:
        check(d["share_30pct"] == d["book_parent"], f"{k} 30%==parent")
    if k == "2026H1":
        # 验证母公司账面递推：期初 + 权益法损益 - 宣告股利 = 期末
        check(
            hitachi_periods["2025"]["book_parent"] + d["eq_method_inc"] - d["div_received_curr_yr"]
            == d["book_parent"],
            "2026H1 parent LT rollforward",
        )
        # 与 30% 归母净资产份额相差 1,259,982.50 元（对应日立中国 H1 直接权益增加 4,199,941.65 元的 30% 未在母公司账面反映）
        parent_gap = d["share_30pct"] - d["book_parent"]
        check(parent_gap == D("1259982.50"), "2026H1 parent vs 30% gap 1.26M")
        check(
            hitachi_periods["2025"]["book_consol"]
            + d["eq_method_inc"]
            - d["div_received_curr_yr"]
            + d["other_unrealized_release"]
            == d["book_consol"],
            "2026H1 consol LT rollforward",
        )

    # 校验连续年度账面滚动平衡
    if k in ["2021", "2022", "2023", "2024", "2025"]:
        prev = hitachi_periods[str(int(k) - 1)]
        check(
            prev["book_consol"]
            + d["eq_method_inc"]
            + d["other_eq_chg"]
            - d["div_received_curr_yr"]
            + d["other_unrealized_release"]
            == d["book_consol"],
            f"{k} consol LT rollforward",
        )
        check(
            prev["unrealized_adj"] + d["other_unrealized_release"] == d["unrealized_adj"],
            f"{k} unrealized rollforward",
        )

    derived_np_parent = (d["eq_method_inc"] / D("0.30")).quantize(D("0.01"), rounding=ROUND_HALF_UP) if d["eq_method_inc"] else None
    if derived_np_parent and "np_parent_disclosed" in d:
        diff_wan = abs(derived_np_parent - d["np_parent_disclosed"]) / D("10000")
        check(diff_wan < D("1"), f"{k} derived_np_parent matches disclosed 万元")

    derived_minority_np = (d["np"] - derived_np_parent) if derived_np_parent else None
    npm = pct(d["np"], d["rev"])
    parent_npm = pct(derived_np_parent, d["rev"]) if derived_np_parent else None
    debt_ratio = pct(d["liab"], d["assets"])
    minority_eq_ratio = pct(d["minority_eq"], net_eq)
    minority_np_ratio = pct(derived_minority_np, d["np"]) if derived_minority_np else None

    hitachi_summary[k] = {
        "assets_yi": q(d["assets"] / D("1e8")),
        "liab_yi": q(d["liab"] / D("1e8")),
        "net_eq_yi": q(net_eq / D("1e8")),
        "parent_eq_yi": q(d["parent_eq"] / D("1e8")),
        "minority_eq_yi": q(d["minority_eq"] / D("1e8")),
        "minority_eq_ratio_pct": str(minority_eq_ratio),
        "debt_ratio_pct": str(debt_ratio),
        "rev_yi": q(d["rev"] / D("1e8")),
        "np_yi": q(d["np"] / D("1e8")),
        "npm_pct": str(npm),
        "derived_np_parent_yi": q(derived_np_parent / D("1e8")) if derived_np_parent else None,
        "derived_np_parent_yuan": str(derived_np_parent) if derived_np_parent else None,
        "parent_npm_pct": str(parent_npm) if parent_npm else None,
        "derived_minority_np_yi": q(derived_minority_np / D("1e8")) if derived_minority_np else None,
        "minority_np_ratio_pct": str(minority_np_ratio) if minority_np_ratio else None,
        "eq_method_inc_yi": q(d["eq_method_inc"] / D("1e8")) if d["eq_method_inc"] else None,
        "book_consol_yi": q(d["book_consol"] / D("1e8")),
        "div_received_curr_yr_yi": q(d["div_received_curr_yr"] / D("1e8")),
    }

# 2025H2 推导与同比校验
hitachi_2025h2_rev = hitachi_periods["2025"]["rev"] - hitachi_periods["2025H1"]["rev"]
hitachi_2025h2_np = hitachi_periods["2025"]["np"] - hitachi_periods["2025H1"]["np"]
hitachi_2025h2_parent_np = (hitachi_periods["2025"]["eq_method_inc"] - hitachi_periods["2025H1"]["eq_method_inc"]) / D("0.30")
hitachi_2024h2_rev = hitachi_periods["2024"]["rev"] - hitachi_periods["2024H1"]["rev"]
hitachi_2024h2_np = hitachi_periods["2024"]["np"] - hitachi_periods["2024H1"]["np"]

check(q(hitachi_2025h2_np / D("1e8")) == "16.31", "2025H2 Hitachi NP 16.31 yi")
check(str(pct(hitachi_2025h2_np, hitachi_periods["2025"]["np"])) == "73.43", "2025H2 share 73.43%")

# 历年归母 ROE（期初期末平均归母净资产）
hitachi_roe = {}
for yr in ["2021", "2022", "2023", "2024", "2025"]:
    prev_yr = str(int(yr) - 1)
    avg_peq = (hitachi_periods[prev_yr]["parent_eq"] + hitachi_periods[yr]["parent_eq"]) / D("2")
    p_np = hitachi_periods[yr]["eq_method_inc"] / D("0.30")
    hitachi_roe[yr] = str(pct(p_np, avg_peq))
check(hitachi_roe["2025"] == "16.57", "Hitachi 2025 parent ROE 16.57%")

# 历年分红归属与现金转化率审计（次年实收常规分红 / 上年广日应占日立归母净利润）
payout_audit = {}
cum_eq_inc = D("0")
cum_div_all = D("0")
cum_div_reg = D("0")
for earning_yr, pay_yr in [("2020", "2021"), ("2021", "2022"), ("2022", "2023"), ("2023", "2024"), ("2024", "2025"), ("2025", "2026H1")]:
    reg_div = hitachi_periods[pay_yr]["div_received_curr_yr"]
    if pay_yr == "2023":
        reg_div = hitachi_periods[pay_yr]["div_regular_curr_yr"]
    eq_inc = hitachi_periods[earning_yr]["eq_method_inc"]
    if eq_inc:
        ratio = pct(reg_div, eq_inc)
    else:
        ratio = None
    payout_audit[f"FY{earning_yr}_paid_in_{pay_yr}"] = {
        "earning_eq_method_wan": q(eq_inc / D("10000")) if eq_inc else None,
        "regular_div_wan": q(reg_div / D("10000")),
        "special_div_in_pay_yr_wan": q(hitachi_periods[pay_yr].get("div_special_curr_yr", D("0")) / D("10000")),
        "regular_payout_ratio_pct": str(ratio) if ratio else None,
    }
for yr in ["2021", "2022", "2023", "2024", "2025", "2026H1"]:
    cum_eq_inc += hitachi_periods[yr]["eq_method_inc"]
    cum_div_all += hitachi_periods[yr]["div_received_curr_yr"]
check(q(cum_eq_inc / D("1e8")) == "33.43", "2021-2026H1 cum eq_inc 33.43 yi")
check(q(cum_div_all / D("1e8")) == "37.38", "2021-2026H1 cum div_all 37.38 yi")
cum_cash_conversion = pct(cum_div_all, cum_eq_inc)
check(str(cum_cash_conversion) == "111.83", "2021-2026H1 cash conversion 111.83%")
check(payout_audit["FY2024_paid_in_2025"]["regular_payout_ratio_pct"] == "84.07", "FY24 payout 84.07%")
check(payout_audit["FY2025_paid_in_2026H1"]["regular_payout_ratio_pct"] == "85.17", "FY25 payout 85.17%")

# ==============================================================================
# 2. 2024Q1-2026Q3 连续 11 季联营收益拆桥与 FY26E 日立分红条件测算
# ==============================================================================
# 来源：广日股份 2024Q1/24H1/24Q3/24AR, 2025Q1/25H1/25Q3/25AR, 2026Q1/26H1/26Q3 合并利润表
cum_assoc = {
    "2024Q1": D("34550417.14"),
    "2024H1": D("252826662.67"),
    "2024M9": D("477048565.86"),
    "2024FY": D("725907815.22"),
    "2025Q1": D("-11605388.66"),
    "2025H1": D("127182163.63"),
    "2025M9": D("232923671.30"),
    "2025FY": D("507964229.30"),
    "2026Q1": D("-23393063.04"),
    "2026H1": D("118818949.94"),
    "2026M9": D("261726703.53"),
}

q_assoc = {
    "2024Q1": cum_assoc["2024Q1"],
    "2024Q2": cum_assoc["2024H1"] - cum_assoc["2024Q1"],
    "2024Q3": cum_assoc["2024M9"] - cum_assoc["2024H1"],
    "2024Q4": cum_assoc["2024FY"] - cum_assoc["2024M9"],
    "2025Q1": cum_assoc["2025Q1"],
    "2025Q2": cum_assoc["2025H1"] - cum_assoc["2025Q1"],
    "2025Q3": cum_assoc["2025M9"] - cum_assoc["2025H1"],
    "2025Q4": cum_assoc["2025FY"] - cum_assoc["2025M9"],
    "2026Q1": cum_assoc["2026Q1"],
    "2026Q2": cum_assoc["2026H1"] - cum_assoc["2026Q1"],
    "2026Q3": cum_assoc["2026M9"] - cum_assoc["2026H1"],
}
check(q_assoc["2024Q1"] + q_assoc["2024Q2"] == cum_assoc["2024H1"], "2024H1 q sum")
check(cum_assoc["2024H1"] + q_assoc["2024Q3"] + q_assoc["2024Q4"] == cum_assoc["2024FY"], "2024FY q sum")
check(q_assoc["2025Q1"] + q_assoc["2025Q2"] == cum_assoc["2025H1"], "2025H1 q sum")
check(cum_assoc["2025H1"] + q_assoc["2025Q3"] + q_assoc["2025Q4"] == cum_assoc["2025FY"], "2025FY q sum")
check(q_assoc["2026Q1"] + q_assoc["2026Q2"] + q_assoc["2026Q3"] == cum_assoc["2026M9"], "2026M9 q sum")

# 2026Q3 单季联营收益同比增长
q3_26_yoy = pct(q_assoc["2026Q3"] - q_assoc["2025Q3"], q_assoc["2025Q3"])
m9_26_yoy = pct(cum_assoc["2026M9"] - cum_assoc["2025M9"], cum_assoc["2025M9"])
check(str(q3_26_yoy) == "35.15", "2026Q3 assoc income YoY +35.15%")
check(str(m9_26_yoy) == "12.37", "2026M9 assoc income YoY +12.37%")

# 分离其他联营合营基金：
# 2024H1: 总252,826,662.67 = 日立250,824,094.78 + 国发广日2,390,852.95 + 工控广日-388,285.06 (0.00残差)
check(
    D("250824094.78") + D("2390852.95") + D("-388285.06") == cum_assoc["2024H1"],
    "2024H1 assoc split exact",
)
# 2024FY: 总725,907,815.22 = 日立726,331,893.54 + 国发广日3,464,497.67 + 工控广日-3,888,575.99
check(
    D("726331893.54") + D("3464497.67") + D("-3888575.99") == cum_assoc["2024FY"],
    "2024FY assoc split exact",
)
# 2025H1: 总127,182,163.63 = 日立125,843,602.19 + 国发广日1,727,394.54 + 工控广日-388,833.10
check(
    D("125843602.19") + D("1727394.54") + D("-388833.10") == cum_assoc["2025H1"],
    "2025H1 assoc split exact",
)
# 2025FY: 总507,964,229.30 = 日立524,981,734.68 + 国发广日2,145,655.32 + 工控广日-19,054,543.09 + 电梯后市场基金-108,617.61
check(
    D("524981734.68") + D("2145655.32") + D("-19054543.09") + D("-108617.61") == cum_assoc["2025FY"],
    "2025FY assoc split exact",
)
# 2026H1: 总118,818,949.94 = 日立115,682,232.62 + 国发广日3,161,204.26 + 工控广日-8,979.32 + 电梯后市场基金-15,507.62
check(
    D("115682232.62") + D("3161204.26") + D("-8979.32") + D("-15507.62") == cum_assoc["2026H1"],
    "2026H1 assoc split exact",
)

# 推导日立中国半年利润归因：2024H2 vs 2025H2 日立权益收益
hitachi_eq_24h2 = D("726331893.54") - D("250824094.78")
hitachi_eq_25h2 = D("524981734.68") - D("125843602.19")
other_assoc_25h2 = (cum_assoc["2025FY"] - D("524981734.68")) - (cum_assoc["2025H1"] - D("125843602.19"))
check(q(hitachi_eq_25h2 / D("1e8")) == "3.99", "2025H2 Hitachi eq_inc 3.99 yi")
check(q(other_assoc_25h2 / D("1e4")) == "-1835.61", "2025H2 other assoc -1835.61 wan (工控广日亏损)")

# 条件测算：2026Q4 & FY26E 日立权益法收益与 2027-06 预期现金分红（假设其他联营26Q4温和0波动或按H1中性）
# 注意：2025Q3-Q4合并联营合计 = 507,964,229.30 - 127,182,163.63 = 380,782,065.67；
# 其中25H2其他联营亏 -18,356,066.52（主要是年底工控广日基金重估亏损），故25H2日立单半年实达 399,138,132.49 元（Q3+Q4平均约1.996亿/季，且已知26Q3单季合并联营已达1.429亿）。
# 设定三档 26Q4 合并联营/日立单季情景（以 26M9 日立推算约2.59亿为基座，假定26M9其他联营≈H1 +0.031亿）：
hitachi_26m9_est = cum_assoc["2026M9"] - (cum_assoc["2026H1"] - D("115682232.62"))  # 假设Q3其他基金微变 ≈ 258,590,000
fy26_hitachi_scenarios = {}
for name, q4_hitachi in [
    ("pessimistic_Q4_drop", D("180000000")),  # 若26Q4较25H2均值下滑，仅1.80亿 → 全年4.39亿
    ("base_Q4_flat_moderate", D("240000000")),  # 若26Q4达2.40亿（介于26Q3 1.43亿与25H2季均2.0亿之上）→ 全年4.99亿
    ("optimistic_Q4_rebound", D("290000000")),  # 若26Q4延续26Q3修复趋势至2.90亿（接近25Q4约2.93亿推算值）→ 全年5.49亿
]:
    fy26_eq = hitachi_26m9_est + q4_hitachi
    fy26_parent_np = fy26_eq / D("0.30")
    div_80 = fy26_eq * D("0.80")
    div_85 = fy26_eq * D("0.85")
    fy26_hitachi_scenarios[name] = {
        "q4_hitachi_eq_yi": q(q4_hitachi / D("1e8")),
        "fy26_hitachi_eq_yi": q(fy26_eq / D("1e8")),
        "fy26_hitachi_parent_np_yi": q(fy26_parent_np / D("1e8")),
        "div_2027_at_80pct_yi": q(div_80 / D("1e8")),
        "div_2027_at_85pct_yi": q(div_85 / D("1e8")),
        "div_2027_at_85pct_yoy_vs_2026_pct": str(pct(div_85 - hitachi_periods["2026H1"]["div_received_curr_yr"], hitachi_periods["2026H1"]["div_received_curr_yr"])),
    }

# ==============================================================================
# 3. 日立上海 & 日立天津 FVTPL 少数股权追踪（2020-2026H1）
# ==============================================================================
hitachi_fvtpl = {
    "2020": {"shanghai": D("132333600.00"), "tianjin": D("83325600.00")},
    "2021": {"shanghai": D("109230900.00"), "tianjin": D("69296600.00")},
    "2022": {"shanghai": D("94401000.00"), "tianjin": D("62997500.00")},
    "2023": {"shanghai": D("116819000.00"), "tianjin": D("56319800.00")},
    "2024": {"shanghai": D("116102500.00"), "tianjin": D("74013900.00")},
    "2025": {"shanghai": D("127434600.00"), "tianjin": D("57380800.00")},
    "2026H1": {"shanghai": D("108187300.00"), "tianjin": D("65970500.00")},
}
for yr, v in hitachi_fvtpl.items():
    v["total"] = v["shanghai"] + v["tianjin"]
check(q(hitachi_fvtpl["2026H1"]["total"] / D("1e8")) == "1.74", "26H1 Hitachi SH+TJ 1.74 yi")

# ==============================================================================
# 4. 行业周期与"新梯收缩 vs 两新旧改/维保"定量对冲模型
# ==============================================================================
nbs_macro = {
    "2021": {"elev_prod_wan": D("154.5")},
    "2022": {"elev_prod_wan": D("145.4")},
    "2023": {"elev_prod_wan": D("155.7")},
    "2024": {"elev_prod_wan": D("149.2"), "installed_base_samr_wan": D("1153.24")},
    "2025": {
        "elev_prod_wan": D("140.1"),
        "starts_wan_sqm": D("58770"),
        "starts_yoy_pct": D("-20.4"),
        "completions_wan_sqm": D("60348"),
        "completions_yoy_pct": D("-18.1"),
    },
    "2026_10M": {
        "starts_wan_sqm": D("37036"),
        "starts_yoy_pct": D("-24.4"),
        "completions_wan_sqm": D("25544"),
        "completions_yoy_pct": D("-26.6"),
    },
}
# 定量对冲测算：全国新梯需求下滑（例如年降 15-20 万台）vs 国债旧梯更新（10 / 15 / 20 万台）
# 结合 2025 广日整机及后市场均价 11.47 万/台（Ch1）、康力直梯均价估算（25.17亿 / 32,909台 = 7.65万/台，仅出厂设备不含安装），
# 老旧更新往往因井道适配、拆旧及高规格配置，单梯设备+工程价值量约 18-28 万元（扣除15万国债补贴后居民分摊约3-13万）；
# 但主机厂实收整机及工程毛利因行业价格内卷而被显著压缩（康力26H1直梯毛利率 -5.20 pct，广日整机及后市场 -3.07 pct）。
renovation_model = {}
for label, new_drop_units, reno_units in [
    ("2025_approx", D("150000"), D("100000")),
    ("2026_accelerated", D("200000"), D("180000")),
]:
    unit_hedge_pct = pct(reno_units, new_drop_units)
    renovation_model[label] = {
        "new_drop_units": str(new_drop_units),
        "renovation_units": str(reno_units),
        "unit_hedge_pct": str(unit_hedge_pct),
    }

# ==============================================================================
# 5. 合资双雄（日立中国 vs 上海三菱）及康力电梯 横向对标（2021-2026H1）
# ==============================================================================
smec_sub = {
    "2021": {
        "rev": D("23018932492.88"),
        "np": D("718630170.46"),
        "ocf": D("541187005.86"),
        "assets": D("25791379331.10"),
        "liab": D("21208181660.82"),
        "nci_div_48pct": D("461946240.00"),
    },
    "2022": {
        "rev": D("22016250291.41"),
        "np": D("1103361382.14"),
        "ocf": D("566308362.20"),
        "assets": D("25639913339.33"),
        "liab": D("20477919835.37"),
        "nci_div_48pct": D("209124480.00"),
    },
    "2023": {
        "rev": D("20527272529.43"),
        "np": D("1124738992.24"),
        "ocf": D("1030217216.25"),
        "assets": D("24731756800.89"),
        "liab": D("19347756822.11"),
        "nci_div_48pct": D("391428480.00"),
    },
    "2024": {
        "rev": D("19012352598.70"),
        "np": D("817253762.26"),
        "ocf": D("910066576.35"),
        "assets": D("22342609904.89"),
        "liab": D("17206594102.97"),
        "nci_div_48pct": D("480853440.00"),
    },
    "2025": {
        "rev": D("18008217458.99"),
        "np": D("724074570.58"),
        "ocf": D("808391118.05"),
        "assets": D("20511933550.88"),
        "liab": D("15051843178.38"),
        "nci_div_48pct": D("192000000.00"),
    },
    "2025H1": {
        "rev": D("8741916636.46"),
        "np": D("405800764.87"),
        "ocf": D("592192711.90"),
        "assets": D("21842270289.58"),
        "liab": D("16699652502.01"),
        "nci_div_48pct": D("192000000.00"),
    },
    "2026H1": {
        "rev": D("8753807370.39"),
        "np": D("405272769.84"),
        "ocf": D("387274947.70"),
        "assets": D("20298121450.40"),
        "liab": D("15127950901.71"),
        "nci_div_48pct": D("334128000.00"),
    },
}

jv_comparison = {}
for k, s in smec_sub.items():
    h = hitachi_periods[k]
    s_eq = s["assets"] - s["liab"]
    h_eq = h["assets"] - h["liab"]
    s_npm = pct(s["np"], s["rev"])
    h_npm = pct(h["np"], h["rev"])
    s_total_div = (s["nci_div_48pct"] / D("0.48")).quantize(D("0.01"), rounding=ROUND_HALF_UP)
    s_payout = pct(s_total_div, s["np"]) if k not in ["2025H1", "2026H1"] else None
    jv_comparison[k] = {
        "hitachi_rev_yi": q(h["rev"] / D("1e8")),
        "smec_rev_yi": q(s["rev"] / D("1e8")),
        "hitachi_vs_smec_rev_x": q(h["rev"] / s["rev"]),
        "hitachi_np_yi": q(h["np"] / D("1e8")),
        "smec_np_yi": q(s["np"] / D("1e8")),
        "hitachi_vs_smec_np_x": q(h["np"] / s["np"]),
        "hitachi_npm_pct": str(h_npm),
        "smec_npm_pct": str(s_npm),
        "npm_spread_pct_pt": q(h_npm - s_npm),
        "hitachi_debt_ratio_pct": str(pct(h["liab"], h["assets"])),
        "smec_debt_ratio_pct": str(pct(s["liab"], s["assets"])),
        "smec_total_div_yi": q(s_total_div / D("1e8")),
        "smec_payout_ratio_pct": str(s_payout) if s_payout else None,
    }

check(jv_comparison["2025"]["hitachi_vs_smec_np_x"] == "3.07", "2025 Hitachi NP = 3.07x SMEC")
check(jv_comparison["2026H1"]["hitachi_vs_smec_np_x"] == "1.32", "2026H1 Hitachi NP = 1.32x SMEC")
hitachi_26h1_rev_yoy = pct(hitachi_periods["2026H1"]["rev"] - hitachi_periods["2025H1"]["rev"], hitachi_periods["2025H1"]["rev"])
smec_26h1_rev_yoy = pct(smec_sub["2026H1"]["rev"] - smec_sub["2025H1"]["rev"], smec_sub["2025H1"]["rev"])
check(str(hitachi_26h1_rev_yoy) == "-0.82", "Hitachi 26H1 rev YoY -0.82%")
check(str(smec_26h1_rev_yoy) == "0.14", "SMEC 26H1 rev YoY +0.14%")

# 上海机电合并口径对比（2026Q3 净现金与联营收益）
smec_consol_26q3 = {
    "cash": D("13944047842.95"),
    "debt_short": D("14510000.00"),
    "debt_1y": D("25195587.19"),
    "debt_lease": D("35263809.04"),
}
smec_consol_26q3["gross_debt"] = smec_consol_26q3["debt_short"] + smec_consol_26q3["debt_1y"] + smec_consol_26q3["debt_lease"]
smec_consol_26q3["net_cash"] = smec_consol_26q3["cash"] - smec_consol_26q3["gross_debt"]
check(q(smec_consol_26q3["net_cash"] / D("1e8")) == "138.69", "SMEC 26Q3 net cash 138.69 yi")

# 康力电梯 2025-2026Q3 核心校验
canny = {
    "2025": {
        "rev": D("4447654456.62"),
        "np_parent": D("330179177.81"),
        "ded_np": D("259595075.43"),
        "main_gm_pct": D("28.33"),
        "elev_gm_pct": D("29.94"),
        "service_rev": D("634675295.93"),
        "service_gm_pct": D("30.53"),
        "elev_units_sold": D("32909"),
        "elev_rev": D("2517003920.05"),
    },
    "2026H1": {
        "rev": D("1841892762.16"),
        "rev_25h1": D("1858081123.24"),
        "main_gm_pct": D("24.35"),
        "main_gm_chg_pp": D("-4.81"),
        "elev_gm_pct": D("25.67"),
        "elev_gm_chg_pp": D("-5.20"),
        "service_rev": D("260989497.37"),
        "service_gm_pct": D("25.51"),
        "service_gm_chg_pp": D("-4.00"),
    },
    "2026M9": {
        "rev": D("2881139891.83"),
        "np_parent": D("117414893.23"),
        "ded_np": D("96344471.22"),
        "ocf": D("-44315685.27"),
        "q3_rev": D("1039247129.67"),
        "q3_np_parent": D("21465051.24"),
    },
}
check(
    q(canny["2025"]["elev_rev"] / canny["2025"]["elev_units_sold"] / D("10000")) == "7.65",
    "Canny 2025 elev ASP 7.65 wan/unit",
)
check(
    canny["2026H1"]["rev"] + canny["2026M9"]["q3_rev"] == canny["2026M9"]["rev"],
    "Canny 26H1+26Q3==9M26 rev",
)

# ==============================================================================
# 6. 汇总输出 JSON
# ==============================================================================
out_data = {
    "meta": {
        "company": "广日股份",
        "code": "600894.SH",
        "chapter": "第2章：核心利润基石穿透 —— 日立电梯（中国）30%股权、地产下行周期与旧改/维保转型",
        "generated_date": "2026-12-13",
        "total_assertions": assert_count,
        "failed_assertions": failed_assertions,
    },
    "valuation_anchor": {
        k: ({kk: str(vv) for kk, vv in v.items()} if isinstance(v, dict) else str(v))
        for k, v in anchor.items()
    },
    "hitachi_china_financials": hitachi_summary,
    "hitachi_half_year_bridge": {
        "2024H1_np_yi": q(hitachi_periods["2024H1"]["np"] / D("1e8")),
        "2024H2_np_yi": q(hitachi_2024h2_np / D("1e8")),
        "2025H1_np_yi": q(hitachi_periods["2025H1"]["np"] / D("1e8")),
        "2025H2_np_yi": q(hitachi_2025h2_np / D("1e8")),
        "2026H1_np_yi": q(hitachi_periods["2026H1"]["np"] / D("1e8")),
        "2025H1_np_yoy_pct": str(pct(hitachi_periods["2025H1"]["np"] - hitachi_periods["2024H1"]["np"], hitachi_periods["2024H1"]["np"])),
        "2026H1_np_yoy_pct": str(pct(hitachi_periods["2026H1"]["np"] - hitachi_periods["2025H1"]["np"], hitachi_periods["2025H1"]["np"])),
        "2025H2_np_share_of_fy_pct": str(pct(hitachi_2025h2_np, hitachi_periods["2025"]["np"])),
        "2025H1_rev_yoy_pct": str(pct(hitachi_periods["2025H1"]["rev"] - hitachi_periods["2024H1"]["rev"], hitachi_periods["2024H1"]["rev"])),
        "2026H1_rev_yoy_pct": str(hitachi_26h1_rev_yoy),
    },
    "hitachi_parent_roe_pct": hitachi_roe,
    "hitachi_payout_audit": payout_audit,
    "hitachi_cumulative_2021_2026H1": {
        "cum_eq_method_inc_yi": q(cum_eq_inc / D("1e8")),
        "cum_div_received_yi": q(cum_div_all / D("1e8")),
        "cash_conversion_pct": str(cum_cash_conversion),
    },
    "quarterly_assoc_income_wan": {k: q(v / D("10000")) for k, v in q_assoc.items()},
    "quarterly_assoc_yoy": {
        "2026Q3_yoy_pct": str(q3_26_yoy),
        "2026M9_yoy_pct": str(m9_26_yoy),
    },
    "fy26_hitachi_scenarios": fy26_hitachi_scenarios,
    "hitachi_shanghai_tianjin_fvtpl_wan": {
        yr: {kk: q(vv / D("10000")) for kk, vv in d.items()} for yr, d in hitachi_fvtpl.items()
    },
    "nbs_macro": {k: {kk: str(vv) for kk, vv in d.items()} for k, d in nbs_macro.items()},
    "renovation_hedge_model": renovation_model,
    "jv_comparison_hitachi_vs_smec": jv_comparison,
    "smec_26q3_net_cash_yi": q(smec_consol_26q3["net_cash"] / D("1e8")),
    "canny_benchmark": {
        "2025_elev_asp_wan": q(canny["2025"]["elev_rev"] / canny["2025"]["elev_units_sold"] / D("10000")),
        "2025_main_gm_pct": str(canny["2025"]["main_gm_pct"]),
        "2026H1_main_gm_pct": str(canny["2026H1"]["main_gm_pct"]),
        "2026M9_rev_yi": q(canny["2026M9"]["rev"] / D("1e8")),
        "2026M9_np_parent_yi": q(canny["2026M9"]["np_parent"] / D("1e8")),
        "2026Q3_np_parent_wan": q(canny["2026M9"]["q3_np_parent"] / D("10000")),
    },
}

out_path = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "日立核心资产与行业周期复算数据_20261213.json")
)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out_data, f, ensure_ascii=False, indent=2)

print(f"OK: {assert_count}/{assert_count} assertions passed (0 failed). Saved to {out_path}")
