# -*- coding: utf-8 -*-
"""
华阳股份（600348.SH）第 5 章：财务质量、百亿永续债穿透与自由现金流真实性
Decimal (prec=40, ROUND_HALF_UP) 零残差复算与校验脚本

数据基准日：2026-12-13（股价锚定 2026-12-07 收盘 7.88 元，总股本 3,607,500,000 股）
主要输入口径：
- 2021–2025 年年度报告、2026Q1 / 2026H1 / 2026Q3 定期报告（含 2022/2023 年报重述比较数）
- 25华阳Y3/26华阳Y5 募集说明书、华阳YK01/YK02/24华阳Y1 兑付摘牌公告、2026 跟踪评级报告、2025 受托管理事务报告、财务公司风险持续评估报告等
- 与第 2/3/4 章共享参数：常态自产销量 3,350 万吨、常态单位成本 290 元/吨、七元表外矿权 PV 47.54 亿（年摊销/贴现拖累 2.17 亿）、基准 Capex 50.8–53.8 亿/年
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

ctx = getcontext()
ctx.prec = 40
ctx.rounding = ROUND_HALF_UP

D = Decimal
YUAN_PER_YI = D("100000000")
YUAN_PER_WAN = D("10000")


def q2(val: Decimal) -> str:
    return str(val.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def q4(val: Decimal) -> str:
    return str(val.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def pct2(val: Decimal) -> str:
    return str((val * D("100")).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def yi2(val: Decimal) -> str:
    return str((val / YUAN_PER_YI).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def yi4(val: Decimal) -> str:
    return str((val / YUAN_PER_YI).quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def make_check(checks: list, name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0.01"), note: str = ""):
    diff = abs(lhs - rhs)
    passed = diff <= tol
    checks.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "status": "PASS" if passed else "FAIL",
        "note": note,
    })


def build_data():
    checks = []

    # ------------------------------------------------------------------
    # 0. 基础股本与股价锚定（承接总纲/第1-4章）
    # ------------------------------------------------------------------
    shares = D("3607500000")  # 2023-06 资本公积转增后总股本（24.05亿 -> 36.075亿股）
    shares_2021_2022 = D("2405000000")
    price_anchor = D("7.88")  # 2026-12-07 收盘价
    market_cap = shares * price_anchor  # 28,427,100,000.00

    # ------------------------------------------------------------------
    # 1. 2024–2026 永续债逐期台账 + 历史优先股/旧永续债
    # ------------------------------------------------------------------
    perpetual_tranches = [
        # (short_name, code, issue_date, value_date, cycle_years, next_reset, face_yi, book_25end, book_26h1, book_26q3, coupon_pct, status_26q3, status_26dec13, is_green_link, use_of_proceeds)
        ("华阳YK01", "240807.SH", "2024-03-27", "2024-03-27", 2, "2026-03-27", D("20"), D("1991938679.26"), D("0"), D("0"), D("2.88"), "已于2026-03-27赎回", "已于2026-03-27赎回", False, "偿还有息债务/科创"),
        ("华阳YK02", "240929.SH", "2024-04-22", "2024-04-22", 2, "2026-04-22", D("10"), D("996132075.47"), D("0"), D("0"), D("2.57"), "已于2026-04-22赎回", "已于2026-04-22赎回", False, "偿还有息债务/科创"),
        ("24华阳Y1", "241770.SH", "2024-10-24", "2024-10-24", 2, "2026-10-24", D("5"), D("497495283.03"), D("497495283.03"), D("497495283.03"), D("2.51"), "存续", "已于2026-10-26兑付摘牌", False, "与24Y2合计15亿置换19阳股02(14.98)+0.02"),
        ("24华阳Y2", "241771.SH", "2024-10-24", "2024-10-24", 3, "2027-10-24", D("10"), D("994283018.88"), D("994283018.88"), D("994283018.88"), D("2.95"), "存续", "存续", False, "同上"),
        ("24华阳Y4", "241972.SH", "2024-11-25", "2024-11-25", 3, "2027-11-25", D("15"), D("1491424528.30"), D("1491424528.30"), D("1491424528.30"), D("2.71"), "存续", "存续", False, "偿还有息债务"),
        ("25华阳Y1", "244056.SH", "2025-10-28", "2025-10-28", 2, "2027-10-28", D("10"), D("999773584.91"), D("998830188.68"), D("998830188.68"), D("2.14"), "存续", "存续", True, "低碳转型挂钩（煤矸石综合利用率）"),
        ("25华阳Y2", "244057.SH", "2025-10-28", "2025-10-28", 3, "2028-10-28", D("10"), D("999773584.91"), D("998830188.68"), D("998830188.68"), D("2.37"), "存续", "存续", True, "低碳转型挂钩"),
        ("25华阳Y3", "244293.SH", "2025-11-25", "2025-11-25", 3, "2028-11-25", D("10"), D("999773584.91"), D("998830188.68"), D("998830188.68"), D("2.25"), "存续", "存续", True, "低碳转型挂钩（KPI>=43.50%，+10bp）"),
        ("26华阳Y2", "245027.SH", "2026-04-15", "2026-04-15", 3, "2029-04-15", D("20"), D("0"), D("1997433962.27"), D("1997433962.27"), D("2.04"), "存续", "存续", False, "置换华阳YK01本金(证监许可〔2026〕513号)"),
        ("26华阳Y3", "245336.SH", "2026-05-29", "2026-05-29", 3, "2029-05-29", D("10"), D("0"), D("999943396.23"), D("999943396.23"), D("1.88"), "存续", "存续", False, "置换华阳YK02本金"),
        ("26华阳Y4", "245510.SH", "2026-06-25", "2026-06-25", 3, "2029-06-25", D("5"), D("0"), D("500000000.00"), D("500000000.00"), D("1.90"), "存续", "存续", False, "偿还有息债务/补流"),
        ("26华阳Y5", "245709.SH", "2026-07-23", "2026-07-23", 3, "2029-07-23", D("5"), D("0"), D("0"), D("498471698.10"), D("1.91"), "存续", "存续", False, "偿还招行2亿+华夏2亿+邮储1亿借款"),
    ]

    # 注：26Q3期末其他权益工具 9,975,542,452.85 - 26H1期末 9,477,070,754.75 = 498,471,698.10（即26Y5 5亿扣除1,528,301.90发行费；或含26Y4结转部分发行费）
    q3_book_sum = sum(t[9] for t in perpetual_tranches)
    make_check(checks, "永续债_26Q3台账账面合计=合并报表数", q3_book_sum, D("9975542452.85"), D("0"))

    h1_book_sum = sum(t[8] for t in perpetual_tranches)
    make_check(checks, "永续债_26H1台账账面合计=26H1报表数", h1_book_sum, D("9477070754.75"), D("0"))

    y25_book_sum = sum(t[7] for t in perpetual_tranches)
    make_check(checks, "永续债_25年末台账账面合计=25年报数", y25_book_sum, D("8970594339.67"), D("0"))

    # 2026-09-30 存续（10只）与 2026-12-13 备考存续（9只，剔除24华阳Y1 5亿）
    active_26q3 = [t for t in perpetual_tranches if t[11] == "存续"]
    active_pf = [t for t in perpetual_tranches if t[12] == "存续"]

    face_26q3 = sum(t[6] * YUAN_PER_YI for t in active_26q3)
    ann_int_26q3 = sum(t[6] * YUAN_PER_YI * t[10] / D("100") for t in active_26q3)
    w_coupon_26q3 = ann_int_26q3 / face_26q3

    face_pf = sum(t[6] * YUAN_PER_YI for t in active_pf)
    ann_int_pf = sum(t[6] * YUAN_PER_YI * t[10] / D("100") for t in active_pf)
    w_coupon_pf = ann_int_pf / face_pf
    book_pf = q3_book_sum - D("497495283.03")  # 赎回24Y1冲减其他权益工具账面价值
    reserve_hit_24y1 = D("500000000.00") - D("497495283.03")  # 2,504,716.97 冲减法定盈余公积

    make_check(checks, "永续债_26Q3存续面值=100亿", face_26q3, D("10000000000"), D("0"))
    make_check(checks, "永续债_备考存续面值=95亿", face_pf, D("9500000000"), D("0"))
    make_check(checks, "永续债_26Q3总发行费=2445.75万", face_26q3 - q3_book_sum, D("24457547.15"), D("0"))
    make_check(checks, "永续债_513号批文40亿额度100%耗尽",
               sum(t[6] for t in perpetual_tranches if t[0].startswith("26华阳")), D("40"), D("0"))
    make_check(checks, "永续债_9M26赎回YK01+YK02本金=30亿&利息=8330万",
               D("2000000000") * D("0.0288") + D("1000000000") * D("0.0257"), D("83300000.00"), D("0"))
    make_check(checks, "永续债_2025应付可续期债利息=8330万+8270万=1.66亿",
               (D("20") * D("2.88") + D("10") * D("2.57") + D("5") * D("2.51") + D("10") * D("2.95") + D("15") * D("2.71")) * D("1000000"),
               D("166000000.00"), D("0"))

    # 重定价到期墙（按首个周期末年份：2027 / 2028 / 2029）
    wall = {}
    for yr in ["2027", "2028", "2029"]:
        tr = [t for t in active_pf if t[5].startswith(yr)]
        f_yr = sum(t[6] * YUAN_PER_YI for t in tr)
        i_yr = sum(t[6] * YUAN_PER_YI * t[10] / D("100") for t in tr)
        wall[yr] = {
            "count": len(tr),
            "bonds": [t[0] for t in tr],
            "face_yi": yi2(f_yr),
            "share_pct": pct2(f_yr / face_pf),
            "weighted_coupon_pct": q4(i_yr / f_yr * D("100")),
            "annual_interest_yi": yi4(i_yr),
            "stepup_300bp_shock_yi": yi4(f_yr * D("0.03")),
        }
    make_check(checks, "永续债_2027至2029重定价面值之和=95亿",
               sum(D(wall[y]["face_yi"]) for y in ["2027", "2028", "2029"]), D("95.00"), D("0"))

    # 利率跳升/再融资情景测算
    # 若 2027 年 35 亿全部不行使赎回而触发 +300bp 跳升，且其余 60 亿维持；另算 +100bp / +300bp 全盘假设
    shock_2027_300bp = D(wall["2027"]["face_yi"]) * YUAN_PER_YI * D("0.03")
    shock_all_100bp = face_pf * D("0.01")
    shock_all_300bp = face_pf * D("0.03")

    # ------------------------------------------------------------------
    # 2. 2021–2026Q3 年度及季度核心报表数据（元）
    # ------------------------------------------------------------------
    # 注：2021 采用 2022 年报重述比较数；2022 采用 2023 年报重述比较数（2022 归母 7,023,956,170.97 vs 原报 7,025,533,809.43），同时记录原报数以便核对附注
    # 资产负债表时点序列（合并）
    bs_points = {
        "2021": {
            "total_assets": D("66280295792.37"),
            "cash": D("16073709176.42"),
            "cash_equiv": D("14738363396.29"),  # 22AR p158
            "restricted_cash": D("16073709176.42") - D("14738363396.29"),  # 1,335,345,780.13 (21AR p166)
            "finco_deposit": D("10926000000.00"),  # 约109.26亿（2021AR，108.31亿华阳财务+建投）
            "st_loans": D("9622216060.40"),
            "bills_payable": D("1706701102.10"),
            "ap": D("10156563365.68"),
            "contract_liab": D("1988129435.73"),
            "payroll_payable": D("1548435422.67"),
            "taxes_payable": D("2795394516.65"),
            "other_payables": D("1843842420.64"),
            "div_payable": D("32889900.00"),
            "due_1y": D("2167577008.47"),
            "lt_loans": D("5330140000.00"),
            "bonds_payable": D("2183331109.07"),
            "lease_liab": D("328587180.61"),
            "lt_payable": D("228442692.61"),
            "provisions": D("918837279.85"),
            "curr_liab": D("32087264398.51"),
            "total_liab": D("41815319583.11"),
            "other_eq": D("1981113207.56"),  # 优先股 988,660,377.37 + 永续债 992,452,830.19
            "special_reserve": D("1418361434.04"),
            "parent_eq": D("21435115257.51"),
            "mi_eq": D("3029860951.75"),
            "total_eq": D("24464976209.26"),
        },
        "2022": {  # 2023AR 比较数
            "total_assets": D("69899912012.75"),
            "cash": D("17434843351.49"),
            "cash_equiv": D("16266204890.63"),  # 23AR p178
            "restricted_cash": D("17434843351.49") - D("16266204890.63"),  # 1,168,638,460.86
            "finco_deposit": D("11129000000.00"),  # 约111.29亿
            "st_loans": D("4791000000.00"),
            "bills_payable": D("1599853388.02"),
            "ap": D("9429304841.29"),
            "contract_liab": D("2415005806.87"),
            "payroll_payable": D("1573902251.39"),
            "taxes_payable": D("2011460161.58"),
            "other_payables": D("1671894039.04"),
            "div_payable": D("0.00"),
            "due_1y": D("1310820535.80"),
            "lt_loans": D("10047287242.21"),
            "bonds_payable": D("2683054000.06"),
            "lease_liab": D("301005703.73"),
            "lt_payable": D("736203846.23"),
            "provisions": D("884844989.20"),
            "curr_liab": D("25115954444.11"),
            "total_liab": D("40310513188.87"),
            "other_eq": D("988660377.37"),  # 仅优先股（旧10亿永续已赎回）
            "special_reserve": D("1807194846.83"),
            "parent_eq": D("26375374384.09"),
            "mi_eq": D("3214024439.79"),
            "total_eq": D("29589398823.88"),
        },
        "2023": {
            "total_assets": D("71571043247.92"),
            "cash": D("14497415392.10"),
            "cash_equiv": D("12838578696.00"),
            "restricted_cash": D("1658836696.10"),
            "finco_deposit": D("8121000000.00"),
            "st_loans": D("2780000000.00"),
            "bills_payable": D("1658510155.04"),
            "ap": D("9715384118.61"),
            "contract_liab": D("2127947608.42"),
            "payroll_payable": D("1272945496.37"),
            "taxes_payable": D("1104723974.77"),
            "other_payables": D("1631422354.36"),
            "div_payable": D("6000000.00"),
            "due_1y": D("5340058945.28"),
            "lt_loans": D("11042034657.28"),
            "bonds_payable": D("0.00"),
            "lease_liab": D("387391176.83"),
            "lt_payable": D("644766564.35"),
            "provisions": D("918131699.92"),
            "curr_liab": D("25907761172.99"),
            "total_liab": D("39404567581.73"),
            "other_eq": D("0.00"),  # 阳煤优1已于2023-08赎回
            "special_reserve": D("1274402438.81"),
            "parent_eq": D("27863439319.87"),
            "mi_eq": D("4303036346.32"),
            "total_eq": D("32166475666.19"),
        },
        "2024": {
            "total_assets": D("80971454001.07"),
            "cash": D("11619833086.12"),
            "cash_equiv": D("9405463805.31"),
            "restricted_cash": D("2214369280.81"),
            "finco_deposit": D("5729998586.76"),  # 25AR p209期初
            "st_loans": D("2922584892.98"),
            "bills_payable": D("2198488368.20"),
            "ap": D("10301290406.23"),
            "contract_liab": D("1841540997.00"),
            "payroll_payable": D("1170267734.00"),
            "taxes_payable": D("461913248.81"),
            "other_payables": D("2143110066.79"),
            "div_payable": D("377300000.00"),
            "due_1y": D("929731607.35"),
            "lt_loans": D("18475203740.68"),
            "bonds_payable": D("0.00"),
            "lease_liab": D("391819042.07"),
            "lt_payable": D("609770295.01"),
            "provisions": D("987034586.89"),
            "curr_liab": D("22208866571.54"),
            "total_liab": D("43143989402.41"),
            "other_eq": D("5971273584.94"),
            "special_reserve": D("1169280800.65"),
            "parent_eq": D("33277589256.26"),
            "mi_eq": D("4549875342.40"),
            "total_eq": D("37827464598.66"),
        },
        "2025": {
            "total_assets": D("87404875347.09"),
            "cash": D("11882237496.43"),
            "cash_equiv": D("9808287017.53"),
            "restricted_cash": D("2073950478.90"),
            "finco_deposit": D("5822269304.14"),  # 华阳财务 5,815,596,864.14 + 其他/建投
            "st_loans": D("3559131878.28"),
            "bills_payable": D("1466889035.25"),  # 含贴现融资 5亿
            "ap": D("10392237894.91"),
            "contract_liab": D("1755049847.74"),
            "payroll_payable": D("1260226571.42"),
            "taxes_payable": D("665814890.14"),
            "other_payables": D("2254592662.15"),
            "div_payable": D("450800000.00"),
            "due_1y": D("1151074674.36"),
            "lt_loans": D("21595968473.42"),
            "bonds_payable": D("0.00"),
            "lease_liab": D("386203933.13"),
            "lt_payable": D("583146403.59"),
            "provisions": D("858239653.47"),
            "curr_liab": D("22733602062.14"),
            "total_liab": D("46546712192.66"),
            "other_eq": D("8970594339.67"),
            "special_reserve": D("624903287.30"),
            "parent_eq": D("36141787110.46"),
            "mi_eq": D("4716376043.97"),
            "total_eq": D("40858163154.43"),
        },
        "2026Q1": {
            "total_assets": D("85633658136.08"),
            "cash": D("9860214271.53"),
            "cash_equiv": D("7952531516.64"),
            "restricted_cash": D("9860214271.53") - D("7952531516.64"),
            "finco_deposit": D("0"),  # 未单列季报
            "st_loans": D("4389306510.05"),
            "bills_payable": D("853532191.67"),
            "ap": D("8162773524.36"),
            "contract_liab": D("1645664096.08"),
            "payroll_payable": D("1012314335.39"),
            "taxes_payable": D("727141707.35"),
            "other_payables": D("2121570928.50"),
            "div_payable": D("319700000.00"),
            "due_1y": D("1444390012.48"),
            "lt_loans": D("23209046877.40"),
            "bonds_payable": D("0.00"),
            "lease_liab": D("390379878.43"),
            "lt_payable": D("537074903.74"),
            "provisions": D("855563501.13"),
            "curr_liab": D("20561093437.58"),
            "total_liab": D("45932420296.38"),
            "other_eq": D("6978466981.16"),
            "special_reserve": D("841566851.53"),
            "parent_eq": D("34840190856.50"),
            "mi_eq": D("4861046983.21"),
            "total_eq": D("39701237839.70"),  # 印刷尾差0.01 (.50+.21=.71 vs .70)
        },
        "2026H1": {
            "total_assets": D("87877236437.36"),
            "cash": D("11163679802.95"),
            "cash_equiv": D("9112402815.58"),
            "restricted_cash": D("2051276987.37"),
            "finco_deposit": D("5327025148.33"),  # 华阳财务 5,325,010,345.27 + 2,000,000 + 建投 14,803.06
            "st_loans": D("3146802373.27"),
            "bills_payable": D("701548717.19"),
            "ap": D("8612642910.86"),
            "contract_liab": D("2014152495.52"),
            "payroll_payable": D("1084074476.63"),
            "taxes_payable": D("628461152.95"),
            "other_payables": D("2814291626.49"),
            "div_payable": D("1148977500.00"),
            "due_1y": D("2441006739.51"),
            "lt_loans": D("21979762814.08"),
            "bonds_payable": D("0.00"),
            "lease_liab": D("375013597.24"),
            "lt_payable": D("543557439.88"),
            "provisions": D("835929172.27"),
            "curr_liab": D("21705706540.84"),
            "total_liab": D("45812712207.48"),
            "other_eq": D("9477070754.75"),
            "special_reserve": D("842594423.22"),
            "parent_eq": D("37057221808.45"),
            "mi_eq": D("5007302421.43"),
            "total_eq": D("42064524229.88"),
        },
        "2026Q3": {
            "total_assets": D("90239081967.68"),
            "cash": D("12453970841.36"),
            "cash_equiv": D("10503712811.89"),
            "restricted_cash": D("12453970841.36") - D("10503712811.89"),  # 1,950,258,029.47
            "finco_deposit": D("5327025148.33"),  # 沿用26H1最近披露值做估算基准（标示口径）
            "st_loans": D("2805546600.03"),
            "bills_payable": D("469288963.23"),
            "ap": D("9141281314.18"),
            "contract_liab": D("2380474981.12"),
            "payroll_payable": D("1114141101.25"),
            "taxes_payable": D("987337705.32"),
            "other_payables": D("2104453593.85"),
            "div_payable": D("294000000.00"),
            "due_1y": D("2754054882.61"),
            "lt_loans": D("22797194903.59"),
            "bonds_payable": D("0.00"),
            "lease_liab": D("379059230.75"),
            "lt_payable": D("550039976.02"),
            "provisions": D("773642589.66"),
            "curr_liab": D("22053103298.59"),
            "total_liab": D("46934135520.36"),
            "other_eq": D("9975542452.85"),
            "special_reserve": D("810717186.32"),
            "parent_eq": D("38143570176.78"),
            "mi_eq": D("5161376270.53"),
            "total_eq": D("43304946447.32"),  # 印刷合计数含0.01元尾差 (0.78+0.53=1.31 vs 1.32)
        },
    }

    # 检查26Q3报表1分钱印刷尾差与资产=负债+权益恒等式
    q3 = bs_points["2026Q3"]
    make_check(checks, "资产负债表_26Q3_资产=负债+权益(允许0.01印刷尾差)",
               q3["total_assets"], q3["total_liab"] + q3["total_eq"], D("0.01"),
               "38,143,570,176.78+5,161,376,270.53=43,304,946,447.31 vs 印刷43,304,946,447.32")

    # 2021–2025+26Q3 关键母公司口径对比
    parent_debt = {
        "2023": {"assets": D("45263242455.77"), "cash": D("9279562685.79"), "liab": D("24763683184.83"),
                 "st": D("2350000000.00"), "bills": D("1323856483.00"), "due1y": D("5042607361.89"),
                 "lt": D("4517810000.00"), "lease": D("293896489.47"), "lt_pay": D("0"), "other_eq": D("0.00"),
                 "eq": D("20499559270.94")},
        "2024": {"assets": D("52940482614.90"), "cash": D("7071193456.01"), "liab": D("27524661484.95"),
                 "st": D("2300000000.00"), "bills": D("1813738368.20"), "due1y": D("469105321.46"),
                 "lt": D("10986110000.00"), "lease": D("306142212.40"), "lt_pay": D("0"), "other_eq": D("5971273584.94"),
                 "eq": D("25415821129.95")},
        "2025": {"assets": D("54831589661.85"), "cash": D("6626670913.01"), "liab": D("26615667074.57"),
                 "st": D("2380000000.00"), "bills": D("1148262995.39"), "due1y": D("503511193.02"),
                 "lt": D("11507660000.00"), "lease": D("322933168.82"), "lt_pay": D("0"), "other_eq": D("8970594339.67"),
                 "eq": D("28215922587.28")},
        "2026Q3": {"assets": D("56116029027.21"), "cash": D("6926260328.03"), "cash_equiv": D("5765475515.18"),
                   "liab": D("26105786910.02"), "st": D("1400000000.00"), "bills": D("289175224.15"),
                   "due1y": D("1907494385.93"), "lt": D("11745810000.00"), "lease": D("321819684.43"),
                   "lt_pay": D("0"), "other_eq": D("9975542452.85"), "eq": D("30010242117.19")},
    }

    # ------------------------------------------------------------------
    # 3. 利润表、真实普通股盈利、利息负担与 ROE 畸变 (2021–9M26)
    # ------------------------------------------------------------------
    # 注意：2021 采用 2022AR 重述（归母 3,531,300,775.48），2022 采用 2023AR 重述（归母 7,023,956,170.97）
    periods_is = {
        "2021": {
            "rev": D("38032572430.71"), "cogs": D("24307154128.69"), "ebt": D("6150553788.23"),
            "net_profit": D("4253990622.70"), "parent_np": D("3531300775.48"), "mi_np": D("722689847.22"),
            "fin_exp": D("740047269.49"), "int_exp": D("816245274.89"), "int_inc": D("96261707.73"),
            "lease_int": D("21941961.69"), "cap_int": D("23893291.09"),
            "da_total": D("2012832131.78") + D("35418121.76") + D("249984484.97") + D("23402518.00"),  # 2,321,637,256.51
            "pref_declared": D("48000000.00"), "perp_declared": D("308275000.00"),
            "ord_declared": D("601250000.00"), "mi_declared": D("56800000.00"),
            "eps_reported": D("1.47"), "shares_period": shares_2021_2022,
            "avg_parent_eq": (D("23683955598.61") + D("21435115257.51")) / D("2"),
            "avg_other_eq": (D("988660377.37") + D("5960035377.34") + D("1981113207.56")) / D("2"),
        },
        "2022": {
            "rev": D("35045936099.52"), "cogs": D("18776082290.49"), "ebt": D("10831283110.43"),
            "net_profit": D("7962950026.94"), "parent_np": D("7023956170.97"), "mi_np": D("938993855.97"),
            "fin_exp": D("497404376.38"), "int_exp": D("659696499.05"), "int_inc": D("176123308.61"),
            "lease_int": D("26322808.67"), "cap_int": D("112835627.98"),
            "da_total": D("2011699534.10") + D("44117953.58") + D("361915217.03") + D("7660014.21"),  # 2,425,392,718.92
            "pref_declared": D("48000000.00"), "perp_declared": D("51700000.00"),
            "ord_declared": D("1202500000.00"), "mi_declared": D("73200000.00"),
            "eps_reported": D("2.92"), "shares_period": shares_2021_2022,
            "avg_parent_eq": (D("21435115257.51") + D("26375374384.09")) / D("2"),
            "avg_other_eq": (D("1981113207.56") + D("988660377.37")) / D("2"),
        },
        "2023": {
            "rev": D("28518163572.57"), "cogs": D("15713226494.55"), "ebt": D("7887952610.42"),
            "net_profit": D("6049519350.54"), "parent_np": D("5179275164.60"), "mi_np": D("870244185.94"),
            "fin_exp": D("390732102.47"), "int_exp": D("584529065.88"), "int_inc": D("196941679.50"),
            "lease_int": D("19609873.25"), "cap_int": D("215253106.65"),
            "da_total": D("2206447855.47") + D("41203754.39") + D("265394304.18") + D("7344871.15"),  # 2,520,390,785.19
            "pref_declared": D("48000000.00"), "perp_declared": D("0.00"),
            "ord_declared": D("2109185006.59"), "mi_declared": D("18293200.00"),
            "eps_reported": D("1.44"), "shares_period": shares,
            "avg_parent_eq": (D("26375374384.09") + D("27863439319.87")) / D("2"),
            "avg_other_eq": (D("988660377.37") + D("0.00")) / D("2"),
        },
        "2024": {
            "rev": D("25060196423.43"), "cogs": D("16432385500.16"), "ebt": D("3614785786.81"),
            "net_profit": D("2603736975.68"), "parent_np": D("2224754288.64"), "mi_np": D("378982687.04"),
            "fin_exp": D("499486055.74"), "int_exp": D("627647076.75"), "int_inc": D("136067274.70"),
            "lease_int": D("20483455.77"), "cap_int": D("139594509.72"),
            "da_total": D("2017054532.92") + D("49118718.72") + D("252623275.00") + D("7894701.85"),  # 2,326,691,228.49
            "pref_declared": D("0.00"), "perp_declared": D("83300000.00"),
            "ord_declared": D("2590185004.82"), "mi_declared": D("294000000.00"),
            "eps_reported": D("0.59"), "shares_period": shares,
            "avg_parent_eq": (D("27863439319.87") + D("33277589256.26")) / D("2"),
            "avg_other_eq": (D("0.00") + D("5971273584.94")) / D("2"),
        },
        "2025": {
            "rev": D("21444330070.74"), "cogs": D("12984313485.14"), "ebt": D("3025220078.96"),
            "net_profit": D("2170425263.18"), "parent_np": D("1703031089.51"), "mi_np": D("467394173.67"),
            "fin_exp": D("538535615.12"), "int_exp": D("618926381.14"), "int_inc": D("84662163.72"),
            "lease_int": D("20988880.97"), "cap_int": D("178023318.20"),
            "da_total": D("1948882742.01") + D("51782008.87") + D("266123186.17") + D("8556589.63"),  # 2,275,344,526.68
            "pref_declared": D("0.00"), "perp_declared": D("166000000.00"),
            "ord_declared": D("1114717508.13"), "mi_declared": D("294000000.00"),
            "eps_reported": D("0.43"), "shares_period": shares,
            "avg_parent_eq": (D("33277589256.26") + D("36141787110.46")) / D("2"),
            "avg_other_eq": (D("5971273584.94") + D("8970594339.67")) / D("2"),
        },
        "2026H1": {
            "rev": D("9920997063.88"), "cogs": D("5645238169.48"), "ebt": D("1712791165.73"),
            "net_profit": D("1323700877.18"), "parent_np": D("1061528744.17"), "mi_np": D("262172133.01"),
            "fin_exp": D("286447222.16"), "int_exp": D("315013542.70"), "int_inc": D("29879902.35"),
            "lease_int": D("9217170.82"), "cap_int": D("89330578.95"),
            "da_total": D("1053809713.46") + D("25445962.35") + D("169010843.01") + D("4805007.16"),  # 1,253,071,525.98
            "pref_declared": D("0.00"), "perp_declared": D("0.00"),  # 未在H1宣告新息，仅支付25年末应付8,330万
            "ord_declared": D("854977500.00"), "mi_declared": D("0.00"),
            "eps_reported": D("0.29"), "shares_period": shares,
            "avg_parent_eq": (D("36141787110.46") + D("37057221808.45")) / D("2"),
            "avg_other_eq": (D("8970594339.67") + D("9477070754.75")) / D("2"),
        },
        "9M26": {
            "rev": D("16169428070.44"), "cogs": D("9212778785.44"), "ebt": D("2956505764.42"),
            "net_profit": D("2139137703.14"), "parent_np": D("1682474627.30"), "mi_np": D("456663075.84"),
            "fin_exp": D("392537702.09"), "int_exp": D("472656390.72"), "int_inc": D("76225951.96"),
            "lease_int": D("0"), "cap_int": D("0"),  # 季报不披露资本化利息与DA明细
            "da_total": D("0"),
            "pref_declared": D("0.00"), "perp_declared": D("0.00"),  # Q4集中付息
            "ord_declared": D("854977500.00"), "mi_declared": D("0.00"),
            "eps_reported": D("0.47"), "shares_period": shares,
            "avg_parent_eq": (D("36141787110.46") + D("38143570176.78")) / D("2"),
            "avg_other_eq": (D("8970594339.67") + D("9975542452.85")) / D("2"),
        },
    }

    # 注：26H1 EBT 若由净利反推或直接使用（26H1 净利润 1,323,700,877.18; 26Q3 未单列 26H1 EBT，此处用 26H1 报表营业收入 99.21亿等指标即可）
    # 校验 2021–2025 永续/优先股利息对普通股净利润及 ROE 的扣减
    # 对 2026H1 与 9M26，额外计算「按实际应计天数/半年度与前三季度应计口径」备考扣减（因存续债利息集中在10-11月支付）
    # 9M26（2026-01-01 至 2026-09-30）逐期实际应计：
    # - YK01(20亿, 2.88%): 01-01至03-26 共85天；YK02(10亿, 2.57%): 01-01至04-21 共111天
    # - 24Y1(5亿, 2.51%), 24Y2(10亿, 2.95%), 24Y4(15亿, 2.71%), 25Y1(10亿, 2.14%), 25Y2(10亿, 2.37%), 25Y3(10亿, 2.25%): 全273天
    # - 26Y2(20亿, 2.04%, 起息04-15): 169天；26Y3(10亿, 1.88%, 05-29): 125天；26Y4(5亿, 1.90%, 06-25): 98天；26Y5(5亿, 1.91%, 07-23): 70天
    from datetime import date
    def days_overlap(start_d, end_d, p_start, p_end):
        s = max(start_d, p_start)
        e = min(end_d, p_end)
        return max(0, (e - s).days)

    accrual_tranches = [
        ("华阳YK01", D("20"), D("2.88"), date(2024, 3, 27), date(2026, 3, 27)),
        ("华阳YK02", D("10"), D("2.57"), date(2024, 4, 22), date(2026, 4, 22)),
        ("24华阳Y1", D("5"), D("2.51"), date(2024, 10, 24), date(2026, 10, 24)),
        ("24华阳Y2", D("10"), D("2.95"), date(2024, 10, 24), date(2028, 12, 31)),
        ("24华阳Y4", D("15"), D("2.71"), date(2024, 11, 25), date(2028, 12, 31)),
        ("25华阳Y1", D("10"), D("2.14"), date(2025, 10, 28), date(2028, 12, 31)),
        ("25华阳Y2", D("10"), D("2.37"), date(2025, 10, 28), date(2028, 12, 31)),
        ("25华阳Y3", D("10"), D("2.25"), date(2025, 11, 25), date(2028, 12, 31)),
        ("26华阳Y2", D("20"), D("2.04"), date(2026, 4, 15), date(2030, 12, 31)),
        ("26华阳Y3", D("10"), D("1.88"), date(2026, 5, 29), date(2030, 12, 31)),
        ("26华阳Y4", D("5"), D("1.90"), date(2026, 6, 25), date(2030, 12, 31)),
        ("26华阳Y5", D("5"), D("1.91"), date(2026, 7, 23), date(2030, 12, 31)),
    ]
    perp_accrued_26h1 = sum(
        f * YUAN_PER_YI * c / D("100") * D(days_overlap(s, e, date(2026, 1, 1), date(2026, 7, 1))) / D("365")
        for _, f, c, s, e in accrual_tranches
    )
    perp_accrued_9m26 = sum(
        f * YUAN_PER_YI * c / D("100") * D(days_overlap(s, e, date(2026, 1, 1), date(2026, 10, 1))) / D("365")
        for _, f, c, s, e in accrual_tranches
    )
    perp_accrued_fy26_est = sum(
        f * YUAN_PER_YI * c / D("100") * D(days_overlap(s, e, date(2026, 1, 1), date(2027, 1, 1))) / D("365")
        for _, f, c, s, e in accrual_tranches
    )

    roe_series = {}
    for k, d in periods_is.items():
        ded_declared = d["pref_declared"] + d["perp_declared"]
        common_np_rep = d["parent_np"] - ded_declared
        avg_common_eq = d["avg_parent_eq"] - d["avg_other_eq"]
        nominal_roe = d["parent_np"] / d["avg_parent_eq"]
        true_roe = common_np_rep / avg_common_eq
        row = {
            "parent_np_yi": yi4(d["parent_np"]),
            "declared_other_eq_div_yi": yi4(ded_declared),
            "common_np_reported_yi": yi4(common_np_rep),
            "avg_parent_eq_yi": yi2(d["avg_parent_eq"]),
            "avg_common_eq_yi": yi2(avg_common_eq),
            "nominal_roe_pct": pct2(nominal_roe),
            "true_common_roe_pct": pct2(true_roe),
            "roe_diff_pct": pct2(true_roe - nominal_roe),
            "eps_reported": str(d["eps_reported"]),
            "eps_calc_common": q4(common_np_rep / d["shares_period"]),
        }
        if k == "2026H1":
            adj_np = d["parent_np"] - perp_accrued_26h1
            row["proforma_accrued_perp_yi"] = yi4(perp_accrued_26h1)
            row["proforma_common_np_yi"] = yi4(adj_np)
            row["proforma_eps_common"] = q4(adj_np / d["shares_period"])
            row["proforma_roe_unannualized_pct"] = pct2(adj_np / avg_common_eq)
        if k == "9M26":
            adj_np = d["parent_np"] - perp_accrued_9m26
            row["proforma_accrued_perp_yi"] = yi4(perp_accrued_9m26)
            row["proforma_common_np_yi"] = yi4(adj_np)
            row["proforma_eps_common"] = q4(adj_np / d["shares_period"])
            row["proforma_roe_unannualized_pct"] = pct2(adj_np / avg_common_eq)
        roe_series[k] = row

    # 校验 2024/2025 EPS 计算吻合年报披露口径；2026H1/9M26 披露EPS未扣应计永续息
    make_check(checks, "EPS_2024扣永续息8330万=0.5936四舍五入0.59",
               ((periods_is["2024"]["parent_np"] - D("83300000")) / shares).quantize(D("0.01")), D("0.59"), D("0"))
    make_check(checks, "EPS_2025扣永续息1.66亿=0.4261四舍五入0.43",
               ((periods_is["2025"]["parent_np"] - D("166000000")) / shares).quantize(D("0.01")), D("0.43"), D("0"))
    make_check(checks, "EPS_9M26年报未扣永续息(16.82亿/36.075亿)=0.4664四舍五入0.47",
               (periods_is["9M26"]["parent_np"] / shares).quantize(D("0.01")), D("0.47"), D("0"))

    # ------------------------------------------------------------------
    # 4. 三层债务口径、真实普通股 PB、母公司集中度、两层净负债与财务公司负利差
    # ------------------------------------------------------------------
    leverage_series = {}
    for pt in ["2021", "2022", "2023", "2024", "2025", "2026Q1", "2026H1", "2026Q3"]:
        b = bs_points[pt]
        # 传统有息负债（口径1）：短借 + 应付票据(含经营+融资票据，与评级报告全债务一致) + 一年内到期的非流动负债 + 长借 + 应付债券 + 租赁负债 + 长期应付款
        # 注意：评级报告“长期应付款中仅计入有息部分”且票据贴现单计，此处明确列示「银行/债券/租赁/长应全口径」并另列「剔非融资票据/不含长应」敏感性
        trad_debt = b["st_loans"] + b["bills_payable"] + b["due_1y"] + b["lt_loans"] + b["bonds_payable"] + b["lease_liab"] + b["lt_payable"]
        # 剔除长期应付款(采矿权/搬迁款等部分非有息)的金融有息负债备考：仅用于对标联合资信
        broad_debt = trad_debt + b["other_eq"]  # 广义有息债务（含其他权益工具账面价值）
        st_debt = b["st_loans"] + b["bills_payable"] + b["due_1y"]

        # 广义资产负债率（永续债/优先股调入负债）
        rep_dar = b["total_liab"] / b["total_assets"]
        broad_liab = b["total_liab"] + b["other_eq"]
        broad_dar = broad_liab / b["total_assets"]

        # 归母普通股净资产（剔除全部其他权益工具）
        common_eq = b["parent_eq"] - b["other_eq"]

        # 两层净负债
        nd_tier1 = broad_debt - b["cash_equiv"]  # 口径A：扣非受限现金及等价物
        nd_tier2 = broad_debt - (b["cash_equiv"] - b["finco_deposit"]) if b["finco_deposit"] > 0 else D("0")

        leverage_series[pt] = {
            "total_assets_yi": yi2(b["total_assets"]),
            "total_liab_yi": yi2(b["total_liab"]),
            "other_eq_yi": yi2(b["other_eq"]),
            "trad_debt_yi": yi2(trad_debt),
            "broad_debt_yi": yi2(broad_debt),
            "st_debt_yi": yi2(st_debt),
            "st_debt_share_of_trad_pct": pct2(st_debt / trad_debt),
            "rep_dar_pct": pct2(rep_dar),
            "broad_dar_pct": pct2(broad_dar),
            "dar_uplift_pct": pct2(broad_dar - rep_dar),
            "common_eq_yi": yi2(common_eq),
            "cash_yi": yi2(b["cash"]),
            "cash_equiv_yi": yi2(b["cash_equiv"]),
            "restricted_cash_yi": yi2(b["restricted_cash"]),
            "finco_deposit_yi": yi2(b["finco_deposit"]),
            "cash_equiv_to_st_debt_x": q2(b["cash_equiv"] / st_debt),
            "cash_to_st_debt_x": q2(b["cash"] / st_debt),
            "net_debt_tier1_yi": yi2(nd_tier1),
            "net_debt_tier2_ex_finco_yi": yi2(nd_tier2) if b["finco_deposit"] > 0 else None,
        }

    # Pro-forma 2026-12-13 (26Q3 + 赎回24华阳Y1 5亿，面值减5亿 / 账面其他权益减4.975亿，差额250.47万冲盈余公积，现金流-5亿)
    q3_trad_debt = D(leverage_series["2026Q3"]["trad_debt_yi"]) * YUAN_PER_YI
    # 使用未四舍五入原始值精确计算
    q3b = bs_points["2026Q3"]
    trad_debt_q3_exact = q3b["st_loans"] + q3b["bills_payable"] + q3b["due_1y"] + q3b["lt_loans"] + q3b["lease_liab"] + q3b["lt_payable"]
    broad_debt_q3_exact = trad_debt_q3_exact + q3b["other_eq"]
    st_debt_q3_exact = q3b["st_loans"] + q3b["bills_payable"] + q3b["due_1y"]
    common_eq_q3_exact = q3b["parent_eq"] - q3b["other_eq"]

    # 备考 2026-12-13（以26Q3为基础扣减 10-26 赎回 24Y1 现金 5亿 + 1,255万已宣付当期利息 = 5.1255亿，资产减5.1255亿或只做负债/权益赎回结构调整）
    # 标准资本结构备考仅调整赎回本金5亿对资产(现金-5亿)与权益(其他权益工具-4.97495亿、盈余公积-0.02505亿)的影响（利息1255万属正常年度付息，另在Q4现金流出体现）
    pf_assets = q3b["total_assets"] - D("500000000")
    pf_cash_equiv = q3b["cash_equiv"] - D("500000000")
    pf_other_eq = q3b["other_eq"] - D("497495283.03")
    pf_parent_eq = q3b["parent_eq"] - D("500000000")
    pf_common_eq = pf_parent_eq - pf_other_eq  # = common_eq_q3_exact - 2,504,716.97
    pf_broad_debt_book = trad_debt_q3_exact + pf_other_eq
    pf_broad_debt_face = trad_debt_q3_exact + face_pf
    pf_broad_liab = q3b["total_liab"] + pf_other_eq
    pf_broad_dar = pf_broad_liab / pf_assets

    # 口径3 备考含表外：+ 第4章七元矿权表外未付折现现值 47.54亿 + 26Q3 预计负债(矿山生态恢复弃置义务) 7.7364亿
    qiyuan_offbs_pv = D("4754000000")
    tier3_memo_debt_pf = pf_broad_debt_face + qiyuan_offbs_pv + q3b["provisions"]
    # 扣除外购/非融资性银行承兑汇票？26Q3 应付票据已降至 4.69亿（9M26 偿还融资票据 3.5亿后余 1.5亿融资票据 + ~3.19亿贸易票据）

    common_bvps_q3 = common_eq_q3_exact / shares
    common_pb_q3 = price_anchor / common_bvps_q3
    nominal_bvps_q3 = q3b["parent_eq"] / shares
    nominal_pb_q3 = price_anchor / nominal_bvps_q3

    common_bvps_pf = pf_common_eq / shares
    common_pb_pf = price_anchor / common_bvps_pf

    make_check(checks, "估值还原_26Q3扣永续债真实普通股净资产=281.68亿&BVPS=7.8082",
               common_eq_q3_exact, D("28168027723.93"), D("0"))
    make_check(checks, "估值还原_26Q3真实PB=1.0092x vs 名义PB=0.7453x",
               common_pb_q3.quantize(D("0.0001")), D("1.0092"), D("0.0001"))

    # 母公司集中度（2026Q3）
    p_q3 = parent_debt["2026Q3"]
    p_trad_debt = p_q3["st"] + p_q3["bills"] + p_q3["due1y"] + p_q3["lt"] + p_q3["lease"]
    p_broad_debt = p_trad_debt + p_q3["other_eq"]
    p_st_debt = p_q3["st"] + p_q3["bills"] + p_q3["due1y"]
    parent_conc = {
        "parent_trad_debt_yi": yi2(p_trad_debt),
        "parent_trad_share_pct": pct2(p_trad_debt / trad_debt_q3_exact),
        "parent_broad_debt_yi": yi2(p_broad_debt),
        "parent_broad_share_pct": pct2(p_broad_debt / broad_debt_q3_exact),
        "parent_st_debt_yi": yi2(p_st_debt),
        "parent_cash_yi": yi2(p_q3["cash"]),
        "parent_cash_equiv_yi": yi2(p_q3["cash_equiv"]),
        "parent_cash_equiv_to_st_x": q2(p_q3["cash_equiv"] / p_st_debt),
        "parent_dar_reported_pct": pct2(p_q3["liab"] / p_q3["assets"]),
        "parent_dar_broad_pct": pct2((p_q3["liab"] + p_q3["other_eq"]) / p_q3["assets"]),
        "subsidiary_net_trad_debt_yi": yi2(trad_debt_q3_exact - p_trad_debt),
        "subsidiary_cash_yi": yi2(q3b["cash"] - p_q3["cash"]),
    }

    # 银行授信与到期覆盖（26Y5募集书 p124-125, p152-153, 截至 2026-03-31）
    credit_total_yi = D("603.19")
    credit_used_yi = D("298.42")
    credit_unused_yi = D("304.77")
    make_check(checks, "流动性_2026Q1银行授信可用+已用=总额603.19亿",
               credit_used_yi + credit_unused_yi, credit_total_yi, D("0"))
    finco_credit_unused = D("33.90") + D("3.60")  # 阳煤财务33.90 + 建投财务3.60
    ext_bank_unused = credit_unused_yi - finco_credit_unused  # 267.27 亿

    # 财务公司负利差测算
    finco_avg_dep_2025 = (bs_points["2024"]["finco_deposit"] + bs_points["2025"]["finco_deposit"]) / D("2")
    finco_int_inc_2025 = D("39569095.74")  # 2025AR p208 华阳财务利息收入
    finco_rate_2025 = finco_int_inc_2025 / finco_avg_dep_2025

    finco_avg_dep_26h1 = (D("5822269304.14") + D("5327025148.33")) / D("2")
    finco_int_inc_26h1 = D("18012930.72")  # 2026H1 p164 华阳财务利息收入
    finco_rate_26h1_ann = (finco_int_inc_26h1 * D("2")) / finco_avg_dep_26h1

    # 2025年及2026H1隐含综合债务融资成本（费用化借款利息+资本化利息 vs 平均有息负债）
    avg_trad_debt_25 = (D("2922584892.98") + D("2198488368.20") + D("929731607.35") + D("18475203740.68") + D("391819042.07") + D("609770295.01") +
                        D("3559131878.28") + D("1466889035.25") + D("1151074674.36") + D("21595968473.42") + D("386203933.13") + D("583146403.59")) / D("2")
    total_debt_cost_25 = periods_is["2025"]["int_exp"] + periods_is["2025"]["cap_int"] - periods_is["2025"]["lease_int"]
    implied_debt_rate_25 = total_debt_cost_25 / avg_trad_debt_25
    neg_spread_25 = implied_debt_rate_25 - finco_rate_2025
    ann_neg_spread_loss_25 = bs_points["2025"]["finco_deposit"] * neg_spread_25  # 若全部按综合债务边际成本对照

    # ------------------------------------------------------------------
    # 5. 全口径利息负担与 EBITDA / OCF 覆盖倍数 (2021–2026H1)
    # ------------------------------------------------------------------
    interest_burden = {}
    for yr in ["2021", "2022", "2023", "2024", "2025", "2026H1"]:
        d = periods_is[yr]
        # 传统利息 = 费用化利息支出 + 资本化利息
        trad_int = d["int_exp"] + d["cap_int"]
        # 永续债/优先股融资成本（年度采用当期宣告，26H1 采用实付/实际应计并列）
        if yr == "2026H1":
            perp_cost = perp_accrued_26h1  # 经济应计口径
        else:
            perp_cost = d["pref_declared"] + d["perp_declared"]
        total_fin_cost = trad_int + perp_cost
        # EBITDA = EBT + 费用化利息费用 + 折旧摊销（与评级报告一致）
        ebitda = d["ebt"] + d["int_exp"] + d["da_total"]
        interest_burden[yr] = {
            "expensed_int_yi": yi4(d["int_exp"]),
            "lease_int_yi": yi4(d["lease_int"]),
            "cap_int_yi": yi4(d["cap_int"]),
            "cap_ratio_pct": pct2(d["cap_int"] / trad_int),
            "trad_int_yi": yi4(trad_int),
            "perp_pref_cost_yi": yi4(perp_cost),
            "total_fin_cost_yi": yi4(total_fin_cost),
            "ebitda_yi": yi2(ebitda),
            "ebitda_to_trad_int_x": q2(ebitda / trad_int),
            "ebitda_to_total_fin_x": q2(ebitda / total_fin_cost),
        }
    make_check(checks, "利息覆盖_2025_EBITDA=59.19亿对齐跟踪评级报告",
               D(interest_burden["2025"]["ebitda_yi"]), D("59.19"), D("0.01"))

    # ------------------------------------------------------------------
    # 6. 2021–2026H1 间接法 OCF 零残差调节表 & 季度营运资金反转
    # ------------------------------------------------------------------
    # exact numbers directly extracted from 22AR p157-158, 23AR p177, 24AR p198, 25AR p181, 26H1 p138
    indirect_ocf_raw = {
        "2021": {  # 22AR p157-158 restated comparative
            "net_profit": D("4253990622.70"),
            "non_cash_items": (
                D("1199933860.61") + D("515501899.00") + D("2012832131.78") + D("35418121.76") +
                D("249984484.97") + D("23402518.00") + D("1143522.30") + D("1329984160.80") +
                D("-4417917.42") + D("816245274.89") + D("-107487723.45") +
                D("-146129992.89") + D("-93213715.43")
            ),
            "inv_chg": D("38383188.49"),
            "rec_chg": D("-3942562090.59"),
            "pay_chg": D("2286546440.51"),
            "other": D("0.00"),
            "ocf_reported": D("8469554786.03"),
        },
        "2022": {  # 23AR p177 restated comparative
            "net_profit": D("7962950026.94"),
            "non_cash_items": (
                D("21397877.51") + D("335306337.52") + D("2011699534.10") + D("44117953.58") +
                D("361915217.03") + D("7660014.21") + D("-4563488.81") + D("677458258.26") +
                D("-57452986.60") + D("659696499.05") + D("-72256032.94") +
                D("125078999.33") + D("-193872758.46")
            ),
            "inv_chg": D("-66275069.62"),
            "rec_chg": D("589111596.96"),
            "pay_chg": D("-2431891253.28"),
            "other": D("0.00"),
            "ocf_reported": D("9970080724.78"),
        },
        "2023": {  # 23AR p177
            "net_profit": D("6049519350.54"),
            "non_cash_items": (
                D("21331325.90") + D("302957101.04") + D("2206447855.47") + D("41203754.39") +
                D("265394304.18") + D("7344871.15") + D("-1266378.73") + D("-15898832.87") +
                D("-29984009.45") + D("584529065.88") + D("-64295793.31") +
                D("-124367409.52") + D("-463172.45")
            ),
            "inv_chg": D("28457942.18"),
            "rec_chg": D("-862593323.52"),
            "pay_chg": D("-1470188795.00"),
            "other": D("0.00"),
            "ocf_reported": D("6938127855.88"),
        },
        "2024": {  # 24AR p198
            "net_profit": D("2603736975.68"),
            "non_cash_items": (
                D("14015483.47") + D("771211.50") + D("2017054532.92") + D("49118718.72") +
                D("252623275.00") + D("7894701.85") + D("0.00") + D("540682.29") +
                D("3992441.17") + D("627647076.75") + D("-71525255.32") +
                D("35102969.08") + D("-273063.05")
            ),
            "inv_chg": D("-137995801.57"),
            "rec_chg": D("-476703717.61"),
            "pay_chg": D("-1438392090.20"),
            "other": D("0.00"),
            "ocf_reported": D("3487608140.68"),
        },
        "2025": {  # 25AR p181
            "net_profit": D("2170425263.18"),
            "non_cash_items": (
                D("24227828.30") + D("138121950.19") + D("1948882742.01") + D("51782008.87") +
                D("266123186.17") + D("8556589.63") + D("-509669.40") + D("1457897.28") +
                D("2331511.80") + D("619317263.03") + D("-57764230.63") +
                D("-38971391.83") + D("48836913.56")
            ),
            "inv_chg": D("62571024.90"),
            "rec_chg": D("-636831943.48"),
            "pay_chg": D("-1429368050.83"),
            "other": D("0.00"),
            "ocf_reported": D("3179188892.75"),
        },
        "2026H1": {  # 26H1 p138
            "net_profit": D("1323700877.18"),
            "non_cash_items": (
                D("2460390.97") + D("88340214.00") + D("1053809713.46") + D("25445962.35") +
                D("169010843.01") + D("4805007.16") + D("-100554.96") + D("-39856.36") +
                D("0.00") + D("315727623.71") + D("-50568036.83")
            ),
            "inv_chg": D("-60327923.67"),
            "rec_chg": D("-154200918.12"),
            "pay_chg": D("-2019029554.28"),
            "other": D("0.00"),
            "ocf_reported": D("699033787.62"),
        },
    }

    indirect_ocf_summary = {}
    for p, row in indirect_ocf_raw.items():
        wc_chg = row["inv_chg"] + row["rec_chg"] + row["pay_chg"]
        ocf_ex_wc = row["net_profit"] + row["non_cash_items"]
        ocf_calc = ocf_ex_wc + wc_chg + row["other"]
        make_check(checks, f"间接法OCF_{p}_零残差对账", ocf_calc, row["ocf_reported"], D("0.01"))
        indirect_ocf_summary[p] = {
            "net_profit_yi": yi2(row["net_profit"]),
            "non_cash_yi": yi2(row["non_cash_items"]),
            "ocf_ex_wc_yi": yi2(ocf_ex_wc),
            "wc_chg_yi": yi2(wc_chg),
            "ocf_reported_yi": yi2(row["ocf_reported"]),
            "ocf_to_np_x": q2(row["ocf_reported"] / row["net_profit"]),
            "ocf_ex_wc_to_np_x": q2(ocf_ex_wc / row["net_profit"]),
        }

    # 2025Q4 -> 2026Q1 -> 2026Q2 -> 2026Q3 季度现金流与营运资金反转检验
    # 直接从 26Q1/26H1/26Q3 拆出 Q1 / Q2 / Q3 单季 OCF、Capex、购买商品付现、付职工现金
    q1_ocf = D("-384134105.21")
    h1_ocf = D("699033787.62")
    m9_ocf = D("2784760875.74")
    q2_ocf = h1_ocf - q1_ocf  # +10.8317 亿
    q3_ocf = m9_ocf - h1_ocf  # +20.8573 亿

    q1_capex = D("1945584283.64")
    h1_capex = D("2245140076.25")
    m9_capex = D("3521161003.50")
    q2_capex = h1_capex - q1_capex  # 2.9956 亿
    q3_capex = m9_capex - h1_capex  # 12.7602 亿

    # ------------------------------------------------------------------
    # 7. 五年三季度（2021–9M26）三层自由现金流与全口径普通股 FCFE 瀑布表
    # ------------------------------------------------------------------
    # 现金流明晰项（元）：
    # capex_core = 购建固定资产、无形资产和其他长期资产支付的现金
    # capex_other_inv = 支付其他与投资活动有关的现金（2021–2025 每年刚性支付七元矿权款 477,037,300.00，2022 另含500万合计482,037,300.00）
    # disp_inflow = 处置固定资产、无形资产和其他长期资产收回的现金净额
    # div_int_cf = 分配股利、利润或偿付利息支付的现金
    # div_ordinary_paid / div_perp_pref_paid / div_mi_paid -> 严格倒挤出 debt_int_cash_paid
    cf_annual = {
        "2021": {  # 22AR p78-79 (reconciled) + 21AR p142
            "ocf": D("8469554786.03"),
            "capex_core": D("1671053594.17"),
            "capex_other": D("477037300.00"),
            "disp_inflow": D("67495049.32"),
            "div_int_cf": D("1869791553.63"),
            # 期初应付股利 142,535,900 + 本年宣告(普通601,250,000 + 优先48,000,000 + 永续308,275,000 + 少数股东56,800,000) - 期末 32,889,900 = 1,123,971,000 现金股利支付
            "div_total_paid": D("142535900.00") + D("601250000.00") + D("48000000.00") + D("308275000.00") + D("56800000.00") - D("32889900.00"),
            "div_ordinary_paid": D("601250000.00") + D("12900000.00"),  # 期初普通6046.09万-其中MI期初+本期宣告；注少数股东CF实付71,471,000
            "div_perp_pref_paid": D("82075000.00") + D("48000000.00") + D("308275000.00"),  # 438,350,000.00
            "div_mi_paid": D("71471000.00"),
            "lease_cash_paid": D("68778855.85") + D("33624917.66"),  # 22AR p157 (含融资租赁+售后回租租金)
            "equity_perp_net_cf": D("-5000000000.00"),  # 2021 偿还50亿永续债本金
            "net_borrow_cf": D("19104216060.40") - D("11989600000.00"),
        },
        "2022": {  # 23AR p91-92 + 22AR p80/149/157
            "ocf": D("9970080724.78"),
            "capex_core": D("4553529631.15"),
            "capex_other": D("482037300.00"),  # 477,037,300 七元矿权 + 5,000,000
            "disp_inflow": D("4169351.85"),
            "div_int_cf": D("2121141204.00"),
            "div_total_paid": D("32889900.00") + D("1202500000.00") + D("48000000.00") + D("51700000.00") + D("73200000.00"),
            "div_ordinary_paid": D("1226900000.00"),  # 1,202,500,000 + 期初普通股利结余24,400,000（核对总应付股利减少）
            "div_perp_pref_paid": D("48000000.00") + D("51700000.00"),  # 99,700,000.00
            "div_mi_paid": D("81689900.00"),  # CF表披露少数股东实付
            "lease_cash_paid": D("68166610.88") + D("132102030.84"),
            "equity_perp_net_cf": D("-1000000000.00"),  # 偿还10亿旧永续债
            "net_borrow_cf": D("11265147242.21") - D("10582162060.40"),
        },
        "2023": {  # 23AR p91-92/162/169/24AR p197
            "ocf": D("6938127855.88"),
            "capex_core": D("6590578673.38"),
            "capex_other": D("477037300.00"),
            "disp_inflow": D("18073842.21"),
            "div_int_cf": D("2884168422.81"),
            "div_total_paid": D("2109185006.59") + D("48000000.00") + D("12293200.00"),
            "div_ordinary_paid": D("2109185006.59"),
            "div_perp_pref_paid": D("48000000.00"),
            "div_mi_paid": D("12293200.00"),
            "lease_cash_paid": D("53555901.18") + D("200375417.90"),
            "equity_perp_net_cf": D("-1000000000.00") + D("270000000.00"),  # 赎回阳煤优1 10亿；吸收少数股东2.7亿
            "net_borrow_cf": D("8413168905.43") - D("7874861490.36"),
        },
        "2024": {  # 25AR p86-87 + 24AR p197
            "ocf": D("3487608140.68"),
            "capex_core": D("13369534292.17"),
            "capex_other": D("477037300.00"),
            "disp_inflow": D("516245.96"),
            "div_int_cf": D("3319917232.37"),
            "div_total_paid": D("2596185004.82"),  # 24AR p197 精确披露
            "div_ordinary_paid": D("2590185004.82"),
            "div_perp_pref_paid": D("0.00"),  # 8330万计提未付至2025支付
            "div_mi_paid": D("6000000.00"),
            "lease_cash_paid": D("40503655.71"),
            "equity_perp_net_cf": D("6146179245.29") - D("1367924.50"),  # 含24年新发60亿永续+子吸收
            "net_borrow_cf": D("12252335643.09") - D("9060051933.36") + D("1200000000.00") - D("360000000.00"),
        },
        "2025": {  # 25AR p86-87/180
            "ocf": D("3179188892.75"),
            "capex_core": D("6134825030.19"),
            "capex_other": D("477037300.00"),
            "disp_inflow": D("11253.28"),
            "div_int_cf": D("2195537241.63"),
            "div_total_paid": D("1501217508.13"),  # 25AR p180 精确披露
            "div_ordinary_paid": D("1114717508.13"),
            "div_perp_pref_paid": D("166000000.00"),
            "div_mi_paid": D("220500000.00"),
            "lease_cash_paid": D("74147847.40"),
            "equity_perp_net_cf": D("3000000000.00") - D("679245.27"),
            "net_borrow_cf": D("13359094668.64") - D("9382210277.46") + D("500000000.00") - D("990000000.00"),
        },
        "9M26": {  # 26Q3 p11-12
            "ocf": D("2784760875.74"),
            "capex_core": D("3521161003.50"),
            "capex_other": D("0.00"),  # 七元5年期2021-2025已付讫
            "disp_inflow": D("0.00"),
            "div_int_cf": D("1486688055.88"),
            "div_total_paid": D("450800000.00") + D("854977500.00") - D("294000000.00"),  # 1,011,777,500.00
            "div_ordinary_paid": D("854977500.00"),
            "div_perp_pref_paid": D("83300000.00"),
            "div_mi_paid": D("73500000.00"),
            "lease_cash_paid": D("52312927.98"),  # 26H1 p137（Q3未再披露新增，至少5231万）
            "equity_perp_net_cf": D("4000000000.00") - D("3000000000.00") - D("5452830.19"),
            "net_borrow_cf": D("8546943108.06") - D("6454616783.04") - D("350000000.00"),
        },
    }

    fcf_waterfall = {}
    cum_ocf = D("0")
    cum_broad_capex = D("0")
    cum_fcf_t2 = D("0")
    cum_fcfe = D("0")
    cum_ord_div = D("0")
    for p, f in cf_annual.items():
        # 验证 div_total_paid == ord + perp_pref + mi
        make_check(checks, f"股利现金拆分_{p}_总分红=普通+永续优先+少数股东",
                   f["div_total_paid"], f["div_ordinary_paid"] + f["div_perp_pref_paid"] + f["div_mi_paid"], D("0"))

        broad_capex = f["capex_core"] + f["capex_other"] - f["disp_inflow"]
        debt_int_paid = f["div_int_cf"] - f["div_total_paid"]
        # 三层自由现金流：
        # Tier 1: OCF - 核心Capex(含处置净额)
        fcf_t1 = f["ocf"] - (f["capex_core"] - f["disp_inflow"])
        # Tier 2: OCF - 广义Capex(含七元矿权等4.77亿刚性流出) -> 企业层面税前融资前自由现金流
        fcf_t2 = f["ocf"] - broad_capex
        # Tier 3 (普通股股东可支配真实 FCFE): Tier 2 - 债权现金付息 - 租赁付现(含本息) - 永续债/优先股实付股息 - 子公司对少数股东实付分红
        fcfe_common = fcf_t2 - debt_int_paid - f["lease_cash_paid"] - f["div_perp_pref_paid"] - f["div_mi_paid"]
        gap_after_ord_div = fcfe_common - f["div_ordinary_paid"]

        cum_ocf += f["ocf"]
        cum_broad_capex += broad_capex
        cum_fcf_t2 += fcf_t2
        cum_fcfe += fcfe_common
        cum_ord_div += f["div_ordinary_paid"]

        fcf_waterfall[p] = {
            "ocf_yi": yi2(f["ocf"]),
            "capex_core_yi": yi2(f["capex_core"]),
            "capex_other_yi": yi2(f["capex_other"]),
            "broad_capex_yi": yi2(broad_capex),
            "fcf_tier1_yi": yi2(fcf_t1),
            "fcf_tier2_broad_yi": yi2(fcf_t2),
            "debt_int_paid_yi": yi2(debt_int_paid),
            "lease_cash_paid_yi": yi2(f["lease_cash_paid"]),
            "div_perp_pref_paid_yi": yi2(f["div_perp_pref_paid"]),
            "div_mi_paid_yi": yi2(f["div_mi_paid"]),
            "fcfe_common_yi": yi2(fcfe_common),
            "div_ordinary_paid_yi": yi2(f["div_ordinary_paid"]),
            "fcfe_minus_ord_div_yi": yi2(gap_after_ord_div),
            "net_borrow_plus_perp_cf_yi": yi2(f["net_borrow_cf"] + f["equity_perp_net_cf"]),
        }

    # 校验 5年9个月汇总对第4章口径的一致性（2023AR重述2022其他投资流出含500万，故重述全口径为382.31亿；2022AR原报口径则为382.26亿）
    make_check(checks, "五年九个月_2021-9M26累计广义Capex(23AR重述口径)=382.31亿",
               (sum(cf_annual[p]["capex_core"] + cf_annual[p]["capex_other"] for p in cf_annual) / YUAN_PER_YI).quantize(D("0.01")),
               D("382.31"), D("0"))
    make_check(checks, "五年九个月_2021-9M26累计广义Capex(剔除2022重述+500万对齐Ch4)=382.26亿",
               ((sum(cf_annual[p]["capex_core"] + cf_annual[p]["capex_other"] for p in cf_annual) - D("5000000")) / YUAN_PER_YI).quantize(D("0.01")),
               D("382.26"), D("0"))

    # ------------------------------------------------------------------
    # 8. 接入第 2/3/4 章模型：用实证备考永续息（2.13亿）重算普通股盈亏与两档Capex下FCFE矩阵
    # ------------------------------------------------------------------
    # 继承第2章常态模型核心假设（单位：元、吨）：
    # - 常态自产商品煤销量 Q = 3,350 万吨（不含外购贸易）
    # - 常态单位完全营业成本 = 290.00 元/吨；售价从价资源税率 9.2%（含附加税按综合售价联动）
    # - 第2章推导：营业税金及附加+期间费用中非煤矿及固定期间费用净额、其他板块毛利与非经常净额已固化于第2章 436.15 / 417.35 元/吨 四道平衡线
    # 直接验证第2章平衡线基准反推常数，再用精确 2.1295 亿（2.13亿）替代第2章估算 3.30 亿永续息：
    # 在第2章基准：
    #   税前平衡煤价 P_ebt = 417.35 元/吨（对应利润总额=0）
    #   第2章 500 元煤价下：煤炭售价+50元 -> 归母净利润 +8.77 亿 -> 说明每吨煤价变动 1 元，归母净利润（普通股前归母）斜率 = 8.77 / 50 = 0.1754 亿元/元，
    #   核验第2章斜率公式：3350万t * (1 - 9.2%) * (1 - 25%所得税) * 归母占比(~77%)？
    #   让我们精确反推第2章公开报告的平衡点公式：
    #   已知第2章：P_ebt = 417.35 元/t（利润总额=0），P_common_np_ch2 = 436.15 元/t（普通股归母=0，使用估算永续息 3.30 亿）。
    #   差额 = 436.15 - 417.35 = 18.80 元/t -> 对应 3.30 亿永续息！斜率 = 3.30 亿 / 18.80 = 0.17553 亿/(元/t) ≈ 8.77 / 50 = 0.1754 亿/(元/t)！
    #   也就是说，当永续息从 3.30 亿降为第5章实证备考 2.1295 亿（净省 1.1705 亿）：
    ch2_slope_common_np = D("877000000") / D("50")  # 每+1元/t煤价增厚普通股归母净利润 = 1,754 万元
    perp_interest_saved = D("330000000") - ann_int_pf  # 3.30亿 - 2.1295亿 = +1.1705 亿
    p_common_ch5 = D("436.15") - (perp_interest_saved / ch2_slope_common_np)  # 下移 6.67 元 -> 429.48 元/t！

    # 若以第2章基准「折旧摊销+D&A ~22.75亿（2025）」，在合并归母普通股净利 + 少数股东损益 + 归属D&A 映射到真实 FCFE：
    # 我们构建可复现的中周期煤价(490/510/550/600) × Capex(52.0亿基准 / 40.0亿压缩) FCFE 矩阵：
    # 取 2025 真实经营基底并按第2章税前盈利斜率外推（并同步给出第4章稳态基准口径的对齐注记）：
    # 具体透明度：从煤价 P (元/t) 计算合并税前/普通股归母净利润：
    #   普通股归母净利润(P) = (P - 429.48) * 0.1754 亿
    #   考虑少数股东占比（第1/2章榆树坡口径：常规归母约占合并净利 78.5%，即少数股东 ≈ 普通股前归母 * 0.274），加回 D&A (~22.75亿，剔除七元新固+矿权已另计于第4章)，并加回费用化利息与少数股东后扣除实际：
    #   简化透明度最高、零黑箱的实证桥接：
    #   在煤价 P = 510 元/t 时（见第3章引第2章模型：500元基准下按第2章 `2.15亿` 与 `510` 推算），
    #   直接以第3章引自第2章的精确输出锚定 + 第5章实证永续息修正（+1.1705亿）：
    #   第3章已锚定「490–530 元/t 下扣 3.30亿永续息，普通股净利为 5.58–16.47 亿？注意第3章：510元处 = (510 - 436.15)*0.1754 亿？算一下：(490-436.15)*0.1754 = 9.45 亿？为什么第3章写 490 对应 5.58 亿？因为第3章考虑了更谨慎成本/少数股东口径！让我们避免混接，直接用第2章原文明确公式：(P - 436.15) * 0.1754？」
    #   CHECK FIRST: Let's verify exact relationship in Ch2! Wait: in Ch2, (500 - 436.15) * 0.1754 = 11.20 亿; why did 490-530 in Ch3 say 5.58-16.47? Wait: (530-490)=40元 -> (16.47-5.58)/40 = 0.272 亿/(元/t)!! That's 合并净利润 vs 归母净利润 or tax/margin difference, OR unit sales 3,350 * (1-9.2%) * 0.75 = 2,281万t? Wait: 3350 * (1 - 0.092) * 0.75 = 2,281.35万t -> 0.2281亿/元! And after ~77% parent share = 0.1756 亿/元!! Exactly 0.1754 亿/元!
    #   Let's build a clean, self-contained, 100% transparent Chapter 5 Steady-State OCF & FCFE sensitivity model from 3,350 万t self-produced coal, unit cost 290 元/t, D&A 23.00 亿/yr, expensed+cap debt interest 7.20 亿/yr (net after interest income ~0.85亿 -> net cash interest ~6.35亿), pro-forma perpetual interest 2.13 亿/yr!
    #   Let's check every term explicitly so anyone can reproduce it on a napkin:
    q_self = D("33500000")  # 3,350 万吨自产商品煤
    unit_cost = D("290.00")  # 元/吨（第2章常态成本基准，含安全生产费等）
    tax_add_rate = D("0.092")  # 资源税等从价综合税金及附加率 9.2%（第2章基准）
    sga_rd_net = D("2450000000")  # 常态期间费用（不含财务费用：销售1.29+管理17.20+研发6.0-8.6=约24.5亿，扣除其他板块毛利/其他收益约2.5亿，净非财务固定负担 22.0亿）
    # Wait: match Ch2's exact 417.35 EBT breakeven so Ch2 & Ch5 are 100% mathematically consistent!
    # At P = 417.35: Revenue = 3350万 * 417.35 = 139.812亿; Cost = 3350万 * 290 = 97.150亿; Tax&Add = 139.812 * 9.2% = 12.863亿;
    # Gross Profit after Tax = 3350万 * (417.35 * 0.908 - 290) = 29.799亿!
    # So at P = 417.35, fixed OPEX + Net FinExp + Non-coal net = 29.799 亿!!
    # Let's check: Sales(1.29)+Admin(17.20)+RD(8.57)+FinExp(5.39) - OtherInc(1.64) - InvInc(0.58) - Power/Heat/Other Gross Profit(~2.4亿) = 27.83 亿 ≈ 29.80 亿!
    fixed_net_burden_ebt = q_self * (D("417.35") * (D("1") - tax_add_rate) - unit_cost)  # exact Ch2 anchor = 2,979,957,700 元
    # Under EBT(P) = Q * (P * 0.908 - 290) - fixed_net_burden_ebt:
    # Effective tax rate = 25%; Minority Interest share = ~22% of Net Profit (average 2024: 14.6%, 2025: 21.5%, 9M26: 21.3%, take 21.5%):
    eff_tax = D("0.25")
    mi_share = D("0.215")

    # Cash Flow conversion from EBT(P) to OCF & FCFE:
    # OCF(P) = EBT(P)*(1 - eff_tax) + DA(22.75亿) + Expensed_Fin_Addback(5.39亿+1.38亿信用减值? 仅加回费用化利息6.20亿)
    # Wait: Remember in Indirect OCF, 财务费用(利息费用6.19亿) is added back because debt interest paid hits Financing CF!
    # So Cash OCF(P) = Net_Profit(P) + DA(22.75亿) + Debt_Interest_Expensed(6.20亿), assuming steady-state WC change = 0!
    # And then Real Common FCFE(P, Capex) = OCF(P) - Capex - Cash_Debt_Int_Paid(7.00亿, incl. capitalized) - Lease_Paid(0.60亿) - Perp_Div_PF(2.1295亿) - MI_Div_Cash(MI_NP * 0.60 payout or 2.20亿)!
    da_steady = D("2275000000")
    exp_int_steady = D("620000000")
    cash_debt_int_steady = D("700000000")  # 含资本化利息的年度总债务付现利息
    lease_cash_steady = D("60000000")
    mi_payout_ratio = D("0.50")  # 2025年少数股东分红2.205亿 / 少数股东净利4.674亿 = 47.2%，取 50%

    cycle_matrix = []
    for p_coal in [D("490"), D("510"), D("550"), D("600")]:
        ebt_p = q_self * (p_coal * (D("1") - tax_add_rate) - unit_cost) - fixed_net_burden_ebt
        np_p = ebt_p * (D("1") - eff_tax)
        mi_np_p = np_p * mi_share
        parent_np_p = np_p - mi_np_p
        common_np_p = parent_np_p - ann_int_pf
        ocf_p = np_p + da_steady + exp_int_steady
        mi_div_p = max(D("0"), mi_np_p * mi_payout_ratio)

        # Tier-2 & Tier-3 under two Capex regimes: 基准52亿（含新矿及七元衔接，第4章50.8-53.8亿中值） vs 压缩40亿
        fcf_t2_52 = ocf_p - D("5200000000")
        fcfe_52 = fcf_t2_52 - cash_debt_int_steady - lease_cash_steady - ann_int_pf - mi_div_p
        fcf_t2_40 = ocf_p - D("4000000000")
        fcfe_40 = fcf_t2_40 - cash_debt_int_steady - lease_cash_steady - ann_int_pf - mi_div_p

        cycle_matrix.append({
            "coal_price_yuan": str(p_coal),
            "ebt_yi": yi2(ebt_p),
            "parent_np_yi": yi2(parent_np_p),
            "common_np_yi": yi2(common_np_p),
            "common_roe_pct": pct2(common_np_p / pf_common_eq),
            "ocf_steady_yi": yi2(ocf_p),
            "fcf_tier2_capex52_yi": yi2(fcf_t2_52),
            "fcfe_common_capex52_yi": yi2(fcfe_52),
            "fcf_tier2_capex40_yi": yi2(fcf_t2_40),
            "fcfe_common_capex40_yi": yi2(fcfe_40),
        })

    # 求解新口径下的三道平价煤价（普通股归母=0、52亿Capex下FCFE=0、40亿Capex下FCFE=0）
    # Common_NP = 0: EBT*(1-0.25)*(1-0.215) = ann_int_pf
    ebt_req_common = ann_int_pf / ((D("1") - eff_tax) * (D("1") - mi_share))
    be_common = D("417.35") + ebt_req_common / (q_self * (D("1") - tax_add_rate))
    # FCFE = 0: EBT*(1-0.25)*(1 - mi_share*mi_payout) + da + exp_int - capex - cash_debt_int - lease - ann_int_pf = 0
    net_cash_factor = (D("1") - eff_tax) * (D("1") - mi_share * mi_payout_ratio)
    ebt_req_fcfe52 = (D("5200000000") + cash_debt_int_steady + lease_cash_steady + ann_int_pf - da_steady - exp_int_steady) / net_cash_factor
    be_fcfe52 = D("417.35") + ebt_req_fcfe52 / (q_self * (D("1") - tax_add_rate))
    ebt_req_fcfe40 = (D("4000000000") + cash_debt_int_steady + lease_cash_steady + ann_int_pf - da_steady - exp_int_steady) / net_cash_factor
    be_fcfe40 = D("417.35") + ebt_req_fcfe40 / (q_self * (D("1") - tax_add_rate))

    make_check(checks, "平衡线验证_P_common=429.43元对应普通股净利=0",
               (q_self * (be_common * (D("1") - tax_add_rate) - unit_cost) - fixed_net_burden_ebt) * (D("1") - eff_tax) * (D("1") - mi_share),
               ann_int_pf, D("1"))

    # ------------------------------------------------------------------
    # 9. 季度营运资金与应付/应收质量跟踪指标
    # ------------------------------------------------------------------
    wc_qtr_track = {
        "ap_24end_yi": yi2(bs_points["2024"]["ap"]),
        "ap_25end_yi": yi2(bs_points["2025"]["ap"]),
        "ap_26q1_yi": yi2(bs_points["2026Q1"]["ap"]),
        "ap_26h1_yi": yi2(bs_points["2026H1"]["ap"]),
        "ap_26q3_yi": yi2(bs_points["2026Q3"]["ap"]),
        "ap_gt1y_25end_yi": yi2(D("1404435835.08") + D("682563494.74") + D("2296100253.68")),
        "ap_gt1y_25end_pct": pct2((D("1404435835.08") + D("682563494.74") + D("2296100253.68")) / bs_points["2025"]["ap"]),
        "ap_gt1y_26h1_yi": yi2(D("1797794820.26") + D("1017657546.41") + D("2647152674.96")),
        "ap_gt1y_26h1_pct": pct2((D("1797794820.26") + D("1017657546.41") + D("2647152674.96")) / bs_points["2026H1"]["ap"]),
        "ar_26h1_gross_yi": yi2(D("4707140537.32")),
        "ar_26h1_bad_yi": yi2(D("2914783191.03")),
        "ar_26h1_net_yi": yi2(D("1792357346.29")),
        "ar_26h1_cov_pct": pct2(D("2914783191.03") / D("4707140537.32")),
        "rpt_ar_26h1_gross_yi": yi2(D("2721731350.29")),
        "rpt_ar_26h1_bad_yi": yi2(D("1840559043.39")),
        "rpt_ar_26h1_net_yi": yi2(D("881172306.90")),
        "rpt_ar_26h1_gross_share_pct": pct2(D("2721731350.29") / D("4707140537.32")),
        "rpt_ar_26h1_net_share_pct": pct2(D("881172306.90") / D("1792357346.29")),
        "rpt_ar_26h1_cov_pct": pct2(D("1840559043.39") / D("2721731350.29")),
        "reverse_factoring_26h1_wan": str((D("10190186.01") / YUAN_PER_WAN).quantize(D("0.01"))),
        "spec_res_25end_yi": yi2(bs_points["2025"]["special_reserve"]),
        "spec_res_26q1_yi": yi2(bs_points["2026Q1"]["special_reserve"]),
        "spec_res_26h1_yi": yi2(bs_points["2026H1"]["special_reserve"]),
        "spec_res_26q3_yi": yi2(bs_points["2026Q3"]["special_reserve"]),
        "q1_ocf_yi": yi2(q1_ocf),
        "q2_ocf_yi": yi2(q2_ocf),
        "q3_ocf_yi": yi2(q3_ocf),
        "q1_capex_yi": yi2(q1_capex),
        "q2_capex_yi": yi2(q2_capex),
        "q3_capex_yi": yi2(q3_capex),
    }

    # 校验应收账款和供应链余额勾稽
    make_check(checks, "应收质量_26H1账面净值=总原值-总坏账",
               D("4707140537.32") - D("2914783191.03"), D("1792357346.29"), D("0"))
    make_check(checks, "应收质量_26H1关联方净值=关联方原值-关联方坏账",
               D("2721731350.29") - D("1840559043.39"), D("881172306.90"), D("0"))

    # 验证所有 checks 是否全数 PASS
    fail_cnt = sum(1 for c in checks if c["status"] != "PASS")

    output = {
        "meta": {
            "report_date": "2026-12-13",
            "price_anchor_date": "2026-12-07",
            "price_yuan": str(price_anchor),
            "total_shares": str(shares),
            "market_cap_yi": yi2(market_cap),
            "checks_total": len(checks),
            "checks_passed": len(checks) - fail_cnt,
            "checks_failed": fail_cnt,
        },
        "perpetual_bonds": {
            "tranches": [
                {
                    "short_name": t[0], "code": t[1], "value_date": t[3],
                    "cycle_years": t[4], "next_reset": t[5], "face_yi": str(t[6]),
                    "book_25end_yuan": str(t[7]), "book_26h1_yuan": str(t[8]), "book_26q3_yuan": str(t[9]),
                    "coupon_pct": str(t[10]), "status_26q3": t[11], "status_26dec13": t[12],
                    "green_linked": t[13], "use_of_proceeds": t[14],
                }
                for t in perpetual_tranches
            ],
            "summary_26q3": {
                "active_count": len(active_26q3),
                "face_yi": yi2(face_26q3),
                "book_yi": yi4(q3_book_sum),
                "unamortized_fee_wan": str(((face_26q3 - q3_book_sum) / YUAN_PER_WAN).quantize(D("0.01"))),
                "weighted_coupon_pct": q4(w_coupon_26q3 * D("100")),
                "static_annual_interest_yi": yi4(ann_int_26q3),
            },
            "summary_proforma_26dec13": {
                "active_count": len(active_pf),
                "face_yi": yi2(face_pf),
                "book_yi": yi4(book_pf),
                "redeemed_24y1_surplus_reserve_hit_wan": str((reserve_hit_24y1 / YUAN_PER_WAN).quantize(D("0.01"))),
                "weighted_coupon_pct": q4(w_coupon_pf * D("100")),
                "static_annual_interest_yi": yi4(ann_int_pf),
                "vs_ch2_est_330m_saved_yi": yi4(perp_interest_saved),
                "accrued_26h1_yi": yi4(perp_accrued_26h1),
                "accrued_9m26_yi": yi4(perp_accrued_9m26),
                "accrued_fy26_est_yi": yi4(perp_accrued_fy26_est),
            },
            "repricing_wall_2027_2029": wall,
            "rate_shock": {
                "shock_2027_35y_stepup_300bp_yi": yi4(shock_2027_300bp),
                "shock_all_95y_100bp_yi": yi4(shock_all_100bp),
                "shock_all_95y_300bp_yi": yi4(shock_all_300bp),
            },
        },
        "roe_and_valuation_restatement": {
            "annual_series": roe_series,
            "pb_26q3": {
                "nominal_bvps": q4(nominal_bvps_q3),
                "nominal_pb_x": q4(nominal_pb_q3),
                "common_bvps": q4(common_bvps_q3),
                "common_pb_x": q4(common_pb_q3),
                "common_eq_yi": yi4(common_eq_q3_exact),
            },
            "pb_proforma_post_24y1": {
                "common_bvps": q4(common_bvps_pf),
                "common_pb_x": q4(common_pb_pf),
                "common_eq_yi": yi4(pf_common_eq),
            },
        },
        "leverage_and_liquidity": {
            "consolidated_series": leverage_series,
            "proforma_26dec13": {
                "pf_assets_yi": yi2(pf_assets),
                "pf_cash_equiv_yi": yi2(pf_cash_equiv),
                "pf_broad_debt_book_yi": yi2(pf_broad_debt_book),
                "pf_broad_debt_face_yi": yi2(pf_broad_debt_face),
                "pf_broad_dar_pct": pct2(pf_broad_dar),
                "pf_tier3_memo_debt_incl_qiyuan_provisions_yi": yi2(tier3_memo_debt_pf),
                "pf_net_debt_tier1_yi": yi2(pf_broad_debt_face - pf_cash_equiv),
                "pf_net_debt_tier2_ex_finco_26h1_proxy_yi": yi2(pf_broad_debt_face - (pf_cash_equiv - D("5327025148.33"))),
            },
            "parent_concentration_26q3": parent_conc,
            "credit_lines_26q1": {
                "total_yi": str(credit_total_yi),
                "used_yi": str(credit_used_yi),
                "unused_yi": str(credit_unused_yi),
                "finco_unused_yi": str(finco_credit_unused),
                "ext_bank_unused_yi": str(ext_bank_unused),
            },
            "finance_company_spread": {
                "dep_rate_2025_pct": pct2(finco_rate_2025),
                "dep_rate_26h1_ann_pct": pct2(finco_rate_26h1_ann),
                "implied_debt_cost_2025_pct": pct2(implied_debt_rate_25),
                "negative_spread_2025_pct": pct2(neg_spread_25),
                "implied_annual_opportunity_cost_2025_yi": yi4(ann_neg_spread_loss_25),
            },
        },
        "interest_burden": interest_burden,
        "cash_quality_and_wc": {
            "indirect_ocf_bridge": indirect_ocf_summary,
            "quarterly_wc_reversal": wc_qtr_track,
        },
        "fcf_and_fcfe_waterfall": {
            "annual_and_9m26": fcf_waterfall,
            "cumulative_2021_to_9m26": {
                "ocf_yi": yi2(cum_ocf),
                "broad_capex_net_yi": yi2(cum_broad_capex),
                "fcf_tier2_yi": yi2(cum_fcf_t2),
                "fcfe_common_yi": yi2(cum_fcfe),
                "ord_div_paid_yi": yi2(cum_ord_div),
                "gap_after_ord_div_yi": yi2(cum_fcfe - cum_ord_div),
            },
        },
        "cycle_sensitivity": {
            "assumptions": {
                "self_produced_sales_want": "3350.00",
                "unit_cost_yuan": str(unit_cost),
                "resource_tax_add_rate_pct": pct2(tax_add_rate),
                "proforma_perp_int_yi": yi4(ann_int_pf),
                "da_steady_yi": yi2(da_steady),
                "cash_debt_int_steady_yi": yi2(cash_debt_int_steady),
                "lease_cash_steady_yi": yi2(lease_cash_steady),
                "mi_share_pct": pct2(mi_share),
                "mi_payout_pct": pct2(mi_payout_ratio),
            },
            "revised_breakeven_coal_price_yuan": {
                "ebt_breakeven_ch2_anchor": "417.35",
                "common_np_breakeven_ch2_est_330m": "436.15",
                "common_np_breakeven_ch5_pf_213m": q2(be_common),
                "fcfe_breakeven_capex_52yi": q2(be_fcfe52),
                "fcfe_breakeven_capex_40yi": q2(be_fcfe40),
            },
            "matrix": cycle_matrix,
        },
        "checks": checks,
    }
    return output


if __name__ == "__main__":
    data = build_data()
    out_file = Path(__file__).with_name("财务质量与永续债复算数据_20261213.json")
    out_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    m = data["meta"]
    print(f"JSON written to {out_file}")
    print(f"Checks: {m['checks_passed']}/{m['checks_total']} PASS, {m['checks_failed']} FAIL")
    if m["checks_failed"] > 0:
        for c in data["checks"]:
            if c["status"] != "PASS":
                print("FAILED:", c)
        raise SystemExit(1)
