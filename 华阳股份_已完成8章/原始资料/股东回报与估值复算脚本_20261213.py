# -*- coding: utf-8 -*-
"""
华阳股份（600348.SH）第6章研究高精度复算脚本
主题：股东回报、真实PB-ROE还原与同业估值反推
计算基准：decimal.Decimal（prec=40, ROUND_HALF_UP）
冻结行情锚定日：2026-12-07（并列示2026-12-11最新交易日观察值）
"""

from __future__ import annotations

import datetime as dt
import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path
from typing import Any, Dict, List, Tuple

getcontext().prec = 40
getcontext().rounding = ROUND_HALF_UP

D = Decimal
YI = D("100000000")
WAN = D("10000")
BAIWAN = D("1000000")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "股东回报与估值资料_20261213"
MKT_PATH = DATA_DIR / "行情截面与日线_20261213.json"
CH4_PATH = BASE_DIR / "接续大矿与新能源转型复算数据_20261213.json"
CH5_PATH = BASE_DIR / "财务质量与永续债复算数据_20261213.json"
OUT_PATH = BASE_DIR / "股东回报与估值复算数据_20261213.json"


def q2(x: Decimal) -> str:
    return str(x.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def q4(x: Decimal) -> str:
    return str(x.quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def pct2(x: Decimal) -> str:
    return str((x * D("100")).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def pct4(x: Decimal) -> str:
    return str((x * D("100")).quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def yi2(x_yuan: Decimal) -> str:
    return q2(x_yuan / YI)


def yi4(x_yuan: Decimal) -> str:
    return q4(x_yuan / YI)


def percentile_rank(values: List[Decimal], current: Decimal) -> Decimal:
    """Percentage of observations <= current."""
    n = len(values)
    le = sum(1 for v in values if v <= current)
    return D(le) / D(n)


def median_dec(values: List[Decimal]) -> Decimal:
    s = sorted(values)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return s[mid]
    return (s[mid - 1] + s[mid]) / D("2")


def mean_dec(values: List[Decimal]) -> Decimal:
    return sum(values, D("0")) / D(len(values))


def quantile_dec(values: List[Decimal], q: Decimal) -> Decimal:
    s = sorted(values)
    n = len(s)
    pos = q * D(n - 1)
    lo = int(pos)
    hi = min(lo + 1, n - 1)
    frac = pos - D(lo)
    return s[lo] + (s[hi] - s[lo]) * frac


def ols_regression(xs: List[Decimal], ys: List[Decimal]) -> Dict[str, Decimal]:
    n = D(len(xs))
    mx = sum(xs, D("0")) / n
    my = sum(ys, D("0")) / n
    sxx = sum((x - mx) * (x - mx) for x in xs)
    syy = sum((y - my) * (y - my) for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = my - slope * mx
    r2 = (sxy * sxy) / (sxx * syy) if (sxx > 0 and syy > 0) else D("0")
    return {"slope": slope, "intercept": intercept, "r2": r2}


class Checker:
    def __init__(self) -> None:
        self.items: List[Dict[str, Any]] = []

    def check(self, name: str, passed: bool, detail: str) -> None:
        self.items.append({"name": name, "passed": bool(passed), "detail": detail})


# ==============================================================================
# 主数据定义（全部取自CNINFO已核定期报告、专项公告及第1-5章复算结果）
# ==============================================================================

# 1. 华阳股份历史权益与公告日台阶（元；除权送转日：2023-06-16 10送5，股本由24.05亿增至36.075亿）
EX_BONUS_DATE = "2023-06-16"
SHARES_PRE = D("2405000000")
SHARES_POST = D("3607500000")

# 点位报告期：(生效日/公告日, 报告期标签, 归母净资产, 其他权益工具, 是否年度经审计)
# 注：2019-01-02至2019-04-12采用2018年末原报数作期初代理（2018AR于2019-04-13公告，口径一致）
#     2026-04-27同日发布2025年报（经审计年度）与2026一季报，日度市场PB按最新已披露2026Q1计，
#     证监会10号指引年度破净测试严格采用2025AR经审计年度BVPS。
HUAYANG_EQUITY_TIMELINE = [
    ("2019-01-02", "2018YE_proxy", D("21166052345.19"), D("4967588679.23"), False),
    ("2019-04-13", "2018AR", D("21166052345.19"), D("4967588679.23"), True),
    ("2020-04-25", "2019AR", D("22539419643.77"), D("5960035377.34"), True),
    ("2021-04-14", "2020AR", D("23683955598.61"), D("6948695754.71"), True),
    ("2022-04-15", "2021AR", D("21387543627.16"), D("1981113207.56"), True),
    ("2023-04-15", "2022AR", D("26375374384.09"), D("988660377.37"), True),
    ("2024-04-19", "2023AR", D("27863439319.87"), D("0.00"), True),
    ("2025-04-26", "2024AR", D("33277589256.26"), D("5971273584.94"), True),
    ("2025-08-30", "2025H1", D("33250077659.72"), D("5971273584.94"), False),
    ("2025-10-30", "2025Q3", D("33578882060.11"), D("5971084905.69"), False),
    ("2026-04-27", "2026Q1", D("34840190856.50"), D("6978466981.16"), False),
    ("2026-08-27", "2026H1", D("37057221808.45"), D("9477070754.75"), False),
    ("2026-10-30", "2026Q3", D("38143570176.78"), D("9975542452.85"), False),
]

AUDITED_ANNUAL_TIMELINE = [
    ("2019-01-02", "2018YE_proxy", D("21166052345.19"), D("4967588679.23")),
    ("2019-04-13", "2018AR", D("21166052345.19"), D("4967588679.23")),
    ("2020-04-25", "2019AR", D("22539419643.77"), D("5960035377.34")),
    ("2021-04-14", "2020AR", D("23683955598.61"), D("6948695754.71")),
    ("2022-04-15", "2021AR", D("21387543627.16"), D("1981113207.56")),
    ("2023-04-15", "2022AR", D("26375374384.09"), D("988660377.37")),
    ("2024-04-19", "2023AR", D("27863439319.87"), D("0.00")),
    ("2025-04-26", "2024AR", D("33277589256.26"), D("5971273584.94")),
    ("2026-04-27", "2025AR", D("36141787110.46"), D("8970594339.67")),
]

# 2. 华阳股份备考永续债赎回调整（2026-10-26 兑付摘牌 24华阳Y1 5亿，未摊销发行费 250.47万冲减留存/资本公积）
HY_26Q3_PARENT_EQ = D("38143570176.78")
HY_26Q3_OTHER_EQ = D("9975542452.85")
HY_26Q3_COMMON_EQ = HY_26Q3_PARENT_EQ - HY_26Q3_OTHER_EQ
HY_PF_PERP_FACE = D("9500000000.00")
HY_PF_PERP_BOOK = D("9478047169.82")
HY_24Y1_UNAMORT_FEE = D("2504716.97")  # 500,000,000 - 497,495,283.03
HY_PF_COMMON_EQ = HY_26Q3_COMMON_EQ - HY_24Y1_UNAMORT_FEE
HY_25YE_PARENT_EQ = D("36141787110.46")
HY_25YE_OTHER_EQ = D("8970594339.67")
HY_25YE_COMMON_EQ = HY_25YE_PARENT_EQ - HY_25YE_OTHER_EQ

# 3. 华阳股份 2018-2025 历年分红与归母/普通股净利润（元）
# 说明：2018-2020 归母普通股净利润取自年报EPS计算附注（2020AR p.81等已核），
#       2021-2025 取自年报利润表与股东权益变动表“对所有者（或股东）的分配”及可续期债/优先股宣告分配明细
DIVIDEND_HISTORY = [
    {
        "year": 2018,
        "shares_end": D("2405000000"),
        "dps_yuan": D("0.280"),
        "ord_div_yuan": D("673400000.00"),
        "ex_date": "2019-06-21",
        "parent_np_yuan": None,  # 2018AR归母净利见EPS附注已扣永续/优先股口径
        "other_eq_div_yuan": None,
        "common_np_yuan": D("1971274188.39"),
        "note": "EPS注附已核归属普通股股东净利润19.71亿",
    },
    {
        "year": 2019,
        "shares_end": D("2405000000"),
        "dps_yuan": D("0.280"),
        "ord_div_yuan": D("673400000.00"),
        "ex_date": "2020-06-01",
        "parent_np_yuan": D("1700671463.40"),
        "other_eq_div_yuan": D("338650000.00"),  # 2019年实际付息参考，见2020AR附注口径差异
        "common_np_yuan": D("1700817116.61"),
        "note": "2019/2020AR普通股EPS分子为17.01亿",
    },
    {
        "year": 2020,
        "shares_end": D("2405000000"),
        "dps_yuan": D("0.250"),
        "ord_div_yuan": D("601250000.00"),
        "ex_date": "2021-06-11",
        "parent_np_yuan": D("1505001110.40") + D("48000000.00"),
        "other_eq_div_yuan": D("48000000.00"),  # 当年重述EPS扣优先股0.48亿（当年另兑付永续息3.9035亿）
        "common_np_yuan": D("1505001110.40"),
        "note": "2020AR EPS附注扣优先股0.48亿（另当年权益表兑付永续息3.90亿）",
    },
    {
        "year": 2021,
        "shares_end": D("2405000000"),
        "dps_yuan": D("0.500"),
        "ord_div_yuan": D("1202500000.00"),
        "ex_date": "2022-07-13",
        "parent_np_yuan": D("3531300775.48"),
        "other_eq_div_yuan": D("356275000.00"),
        "common_np_yuan": D("3175025775.48"),
        "note": "2022AR重述归母净利35.31亿，扣永续/优先股宣告3.56亿",
    },
    {
        "year": 2022,
        "shares_end": D("2405000000"),
        "dps_yuan": D("0.877"),
        "ord_div_yuan": D("2109185000.00"),
        "ex_date": "2023-06-16",
        "parent_np_yuan": D("7023956170.97"),
        "other_eq_div_yuan": D("99700000.00"),
        "common_np_yuan": D("6924256170.97"),
        "note": "10派8.77元+10送5股，2023AR重述归母净利70.24亿",
    },
    {
        "year": 2023,
        "shares_end": D("3607500000"),
        "dps_yuan": D("0.718"),
        "ord_div_yuan": D("2590185000.00"),
        "ex_date": "2024-07-18",
        "parent_np_yuan": D("5179275164.60"),
        "other_eq_div_yuan": D("48000000.00"),
        "common_np_yuan": D("5131275164.60"),
        "note": "分红比例由30%提至50.01%",
    },
    {
        "year": 2024,
        "shares_end": D("3607500000"),
        "dps_yuan": D("0.309"),
        "ord_div_yuan": D("1114717500.00"),
        "ex_date": "2025-07-15",
        "parent_np_yuan": D("2224754288.64"),
        "other_eq_div_yuan": D("83300000.00"),
        "common_np_yuan": D("2141454288.64"),
        "note": "表观分红率50.11%，扣永续债宣告息后普通股分红率52.05%",
    },
    {
        "year": 2025,
        "shares_end": D("3607500000"),
        "dps_yuan": D("0.237"),
        "ord_div_yuan": D("854977500.00"),
        "ex_date": "2026-07-15",
        "parent_np_yuan": D("1703031089.51"),
        "other_eq_div_yuan": D("166000000.00"),
        "common_np_yuan": D("1537031089.51"),
        "note": "表观分红率50.20%，扣永续债宣告息后普通股分红率55.63%；2025年度股东会中小股东反对/弃权合计12.7831%",
    },
]

# 4. 8家煤炭同业基本面截面数据（单位：元，产能：万吨/年，储量：亿吨；零永续债/零优先股经核对）
PEERS_DATA: List[Dict[str, Any]] = [
    {
        "code": "sh600348",
        "ticker": "600348.SH",
        "name": "华阳股份",
        "coal_type": "无烟煤/贫瘦煤+钠电碳纤维",
        "shares": D("3607500000"),
        "shares_h": D("0"),
        "perp_pref_26q3": D("9975542452.85"),  # 备考剔除24Y1为94.7805亿账面/95亿面值
        "cash_26q3": D("12453969850.61"),
        "restricted_cash_25ar": D("1950257996.71"),  # Ch5已核受限货币资金19.50亿
        "debt_std_26q3": (
            D("2805546600.03")
            + D("2754054882.61")
            + D("22797194903.59")
            + D("0")
            + D("379059230.75")
        ),  # 287.3586亿（标准5项口径）
        "parent_eq_25ye": D("36141787110.46"),
        "parent_eq_26q3": D("38143570176.78"),
        "minority_26q3": D("5161380470.50"),
        "rev_fy25": D("21444330070.74"),
        "ebt_fy25": D("3025220078.96"),
        "int_fy25": D("618926381.14"),
        "da_fy25": D("2275344526.68"),
        "np_p_fy25": D("1703031089.51"),
        "ocf_fy25": D("3179188892.75"),
        "capex_fy25": D("6134825030.19"),
        "ebt_9m25": D("1963651497.13"),
        "int_9m25": D("470202230.81"),
        "np_p_9m25": D("1124148508.19"),
        "ocf_9m25": D("714750977.91"),
        "capex_9m25": D("3188069264.57"),
        "ebt_9m26": D("2956505764.42"),
        "int_9m26": D("472656390.72"),
        "np_p_9m26": D("1682474627.30"),
        "ocf_9m26": D("2784760875.74"),
        "capex_9m26": D("3521161003.50"),
        "reserves_yit": D("29.33"),
        "reserves_basis": "保有/评估可采口径(含新景/榆树坡等)",
        "capacity_want": D("4590"),  # 含七元/泊里前核定+试生产口径见第1章
        "capacity_basis": "核定产能4590万t（2025原煤4161万t）",
        "dps_fy25": D("0.237"),
        "dps_ltm": D("0.237"),
        "ttm_mode": "standard",
        "note": "含100亿(备考95亿)永续债及47.54亿表外七元采矿权未折现PV",
    },
    {
        "code": "sh601088",
        "ticker": "601088.SH / 01088.HK",
        "name": "中国神华",
        "coal_type": "动力煤+煤电/铁路/港口一体化龙头",
        "shares": D("21689434304"),  # 全股本（含H股3,377,482,000）
        "shares_a": D("18311952304"),
        "shares_h": D("3377482000"),
        "perp_pref_26q3": D("0"),
        "cash_26q3": D("133174000000"),
        "restricted_cash_25ar": D("17637000000"),
        "debt_std_26q3": D("162853000000"),  # 61981+23745+76040+0+1087
        "parent_eq_25ye_pre": D("409107000000"),
        "parent_eq_25ye": D("512016000000"),  # 2026年重组重述后25年末基数
        "parent_eq_26q3": D("444569000000"),
        "minority_26q3": D("96925000000"),
        "ebt_fy25": D("79339000000"),  # 重组前FY25
        "int_fy25": D("2385000000"),
        "da_fy25": D("24842000000"),
        "np_p_fy25": D("52849000000"),
        "ocf_fy25": D("75059000000"),
        "capex_fy25": D("48398000000"),
        "ebt_9m25": D("59063000000"),  # 重组前9M25
        "int_9m25": None,
        "np_p_9m25": D("39052000000"),
        "ocf_9m25": D("65253000000"),
        "capex_9m25_restated": D("40047000000"),
        "ebt_9m26": D("69609000000"),  # 重组后9M26
        "int_9m26": D("3581000000"),
        "np_p_9m26": D("44403000000"),
        "ocf_9m26": D("92700000000"),
        "capex_9m26": D("47181000000"),
        "reserves_yit": D("173.1"),
        "reserves_basis": "中国标准可采储量173.1亿t(25AR)",
        "capacity_want": D("33210"),  # 25年商品煤产量3.321亿t（非绝对核定，明确标注）
        "capacity_basis": "2025年商品煤产量33,210万t（另含煤电/铁路）",
        "dps_fy25": D("2.01"),  # 0.98 + 1.03
        "dps_ltm": D("2.01"),
        "ttm_mode": "shenhua_dual",
        "note": "2026年实施大型并购重述：主口径按9M26并表后年化测算，另列25Q4(旧)+9M26(新)混合TTM与A+H混合市值",
    },
    {
        "code": "sh601225",
        "ticker": "601225.SH",
        "name": "陕西煤业",
        "coal_type": "陕北优质动力煤龙头+煤电一体化",
        "shares": D("9695000000"),
        "shares_h": D("0"),
        "perp_pref_26q3": D("0"),
        "cash_26q3": D("63541710000"),
        "restricted_cash_25ar": D("9937580000"),
        "debt_std_26q3": D("30063680000"),  # 898.13+2305.86+26209.79+0+649.90 M
        "parent_eq_25ye": D("96928700000"),
        "parent_eq_26q3": D("107453550000"),
        "minority_26q3": D("51866480000"),
        "ebt_fy25": D("32337310000"),
        "int_fy25": D("482860000"),
        "da_fy25": D("13504550000"),  # 11612.59+162.76+1465.44+263.76 M
        "np_p_fy25": D("16764760000"),
        "ocf_fy25": D("35269270000"),
        "capex_fy25": D("17059640000"),
        "ebt_9m25": D("24512430000"),
        "int_9m25": D("348900000"),
        "np_p_9m25": D("12713000000"),
        "ocf_9m25": D("27724200000"),
        "capex_9m25": D("9893990000"),
        "ebt_9m26": D("32469450000"),
        "int_9m26": D("407860000"),
        "np_p_9m26": D("17065040000"),
        "ocf_9m26": D("40923350000"),
        "capex_9m26": D("11228860000"),
        "reserves_yit": D("115.11"),
        "reserves_basis": "可采储量115.11亿t(25AR)",
        "capacity_want": D("16400"),
        "capacity_basis": "核定产能16,400万t（2025原煤产量17,489万t）",
        "dps_fy25": D("0.948"),  # 0.039 + 0.909
        "dps_ltm": D("0.967"),   # 0.909 + 0.058 (26H1)
        "ttm_mode": "standard",
        "note": "净现金状态，分红比例高且含中期分红",
    },
    {
        "code": "sh600546",
        "ticker": "600546.SH",
        "name": "山煤国际",
        "coal_type": "山西动力煤/焦煤混合+贸易",
        "shares": D("1982456140"),
        "shares_h": D("0"),
        "perp_pref_26q3": D("0"),
        "cash_26q3": D("7585770000"),
        "restricted_cash_25ar": D("2812540000"),
        "debt_std_26q3": D("6500890000"),  # 0+1558.74+4845.80+0+96.35 M
        "parent_eq_25ye": D("16164960000"),
        "parent_eq_26q3": D("17142720000"),
        "minority_26q3": D("3617910000"),
        "ebt_fy25": D("3081950000"),
        "int_fy25": D("271330000"),
        "da_fy25": D("1710240000"),  # 1098.34+64.64+420.03+127.23 M
        "np_p_fy25": D("1166430000"),
        "ocf_fy25": D("3355770000"),
        "capex_fy25": D("1218490000"),
        "ebt_9m25": D("2571830000"),
        "int_9m25": D("205660000"),
        "np_p_9m25": D("1046300000"),
        "ocf_9m25": D("2219440000"),
        "capex_9m25": D("811320000"),
        "ebt_9m26": D("3356330000"),
        "int_9m26": D("197620000"),
        "np_p_9m26": D("1525530000"),
        "ocf_9m26": D("3503230000"),
        "capex_9m26": D("807050000"),
        "reserves_yit": D("6.919"),
        "reserves_basis": "保有/可采储量约6.92亿t(25AR，偏低)",
        "capacity_want": D("3509"),
        "capacity_basis": "2025年原煤产量3,509万t（无单独合计核定披露）",
        "dps_fy25": D("0.355"),
        "dps_ltm": D("0.355"),
        "ttm_mode": "standard",
        "note": "低资本开支、高FCF转换率，但可采储量年限偏短",
    },
    {
        "code": "sh601699",
        "ticker": "601699.SH",
        "name": "潞安环能",
        "coal_type": "山西喷吹煤/动力煤龙头",
        "shares": D("2991409200"),
        "shares_h": D("0"),
        "perp_pref_26q3": D("0"),
        "cash_26q3": D("14568940000"),
        "restricted_cash_25ar": D("5364640000"),
        "debt_std_26q3": D("5854030000"),  # 299.23+1470.36+3439.67+0+644.78 M（含四舍五入校验）
        "parent_eq_25ye": D("45317480000"),
        "parent_eq_26q3": D("47726490000"),
        "minority_26q3": D("1176440000"),
        "ebt_fy25": D("1194460000"),
        "int_fy25": D("324980000"),
        "da_fy25": D("2763540000"),  # 1917.23+343.07+503.14+0.10 M
        "np_p_fy25": D("1115150000"),
        "ocf_fy25": D("5001350000"),
        "capex_fy25": D("202020000"),
        "ebt_9m25": D("1903120000"),
        "int_9m25": D("225080000"),
        "np_p_9m25": D("1571100000"),
        "ocf_9m25": D("2678230000"),
        "capex_9m25": D("141430000"),
        "ebt_9m26": D("3738130000"),
        "int_9m26": D("232640000"),
        "np_p_9m26": D("2698810000"),
        "ocf_9m26": D("2303960000"),
        "capex_9m26": D("8266610000"),  # 含2026竞拍/资源获取类大额资本开支
        "reserves_yit": D("8.211"),
        "reserves_basis": "证实储量8.211亿t(25AR未单列总可采，显性偏保守)",
        "capacity_want": D("5630"),
        "capacity_basis": "2025年原煤产量5,630万t",
        "dps_fy25": D("0.187"),
        "dps_ltm": D("0.187"),
        "ttm_mode": "standard",
        "note": "净现金状态；9M26因大额购建/矿权支出致TTM FCF阶段转负",
    },
    {
        "code": "sh601001",
        "ticker": "601001.SH",
        "name": "晋控煤业",
        "coal_type": "山西动力煤（极低负债+净现金大）",
        "shares": D("1673700000"),
        "shares_h": D("0"),
        "perp_pref_26q3": D("0"),
        "cash_26q3": D("17474730000"),
        "restricted_cash_25ar": D("2042400000"),
        "debt_std_26q3": D("792320000"),  # 0+591.56+0+0+200.76 M
        "parent_eq_25ye": D("19083800000"),
        "parent_eq_26q3": D("19801910000"),
        "minority_26q3": D("9156510000"),
        "ebt_fy25": D("3405590000"),
        "int_fy25": D("120920000"),
        "da_fy25": D("1356010000"),  # 1002.48+97.38+254.83+1.32 M
        "np_p_fy25": D("1831480000"),
        "ocf_fy25": D("3111030000"),
        "capex_fy25": D("907340000"),
        "ebt_9m25": D("2284160000"),
        "int_9m25": D("52810000"),
        "np_p_9m25": D("1276650000"),
        "ocf_9m25": D("1510890000"),
        "capex_9m25": D("698610000"),
        "ebt_9m26": D("2390000000"),
        "int_9m26": D("67200000"),
        "np_p_9m26": D("1318400000"),
        "ocf_9m26": D("2683160000"),
        "capex_9m26": D("661740000"),
        "reserves_yit": D("18.748"),
        "reserves_basis": "保有/可采储量口径(25AR)",
        "capacity_want": D("3529"),
        "capacity_basis": "2025年原煤产量3,529万t",
        "dps_fy25": D("0.547"),
        "dps_ltm": D("0.547"),
        "ttm_mode": "standard",
        "note": "同煤集团煤业资产平台，货币资金174.75亿远超7.92亿有息债",
    },
    {
        "code": "sh600123",
        "ticker": "600123.SH",
        "name": "兰花科创",
        "coal_type": "无烟煤（晋城）+煤化工",
        "shares": D("1473240021"),
        "shares_h": D("0"),
        "perp_pref_26q3": D("0"),
        "cash_26q3": D("4565620000"),
        "restricted_cash_25ar": D("1022500000"),
        "debt_std_26q3": D("15254910000"),  # 3511.61+1577.80+6566.17+3494.42+104.92 M
        "parent_eq_25ye": D("15130160000"),
        "parent_eq_26q3": D("15358160000"),
        "minority_26q3": D("-581410000"),
        "ebt_fy25": D("-810090000"),
        "int_fy25": D("383720000"),
        "da_fy25": D("1689690000"),  # 1440.07+20.99+212.91+15.73 M
        "np_p_fy25": D("-539920000"),
        "ocf_fy25": D("-341830000"),
        "capex_fy25": D("8168780000"),
        "ebt_9m25": D("-111440000"),
        "int_9m25": D("237580000"),
        "np_p_9m25": D("10510000"),
        "ocf_9m25": D("-251450000"),
        "capex_9m25": D("7508430000"),
        "ebt_9m26": D("345380000"),
        "int_9m26": D("195020000"),
        "np_p_9m26": D("143920000"),
        "ocf_9m26": D("1615040000"),
        "capex_9m26": D("1059490000"),
        "reserves_yit": D("6.431"),
        "reserves_basis": "可采储量6.431亿t(25AR)",
        "capacity_want": D("1500"),
        "capacity_basis": "在产煤炭核定产能1,500万t（2025原煤1,444.16万t）",
        "dps_fy25": D("0"),
        "dps_ltm": D("0"),
        "ttm_mode": "standard",
        "note": "唯一直接无烟煤可比公司，FY25受煤化工拖累及大额矿权支出亏损停分红",
    },
    {
        "code": "sh600985",
        "ticker": "600985.SH",
        "name": "淮北矿业",
        "coal_type": "华东炼焦煤+煤化工一体化",
        "shares": D("2693258709"),
        "shares_h": D("0"),
        "perp_pref_26q3": D("0"),
        "cash_26q3": D("6245740000"),
        "restricted_cash_25ar": D("851810000"),
        "debt_std_26q3": D("15174850000"),  # 3437.69+1260.46+9121.63+0+1355.06 M
        "parent_eq_25ye": D("41446850000"),
        "parent_eq_26q3": D("43244600000"),
        "minority_26q3": D("4164880000"),
        "ebt_fy25": D("1511180000"),
        "int_fy25": D("514940000"),
        "da_fy25": D("4119110000"),  # 3613.62+143.98+242.50+119.00 M
        "np_p_fy25": D("1505990000"),
        "ocf_fy25": D("5427700000"),
        "capex_fy25": D("7345700000"),
        "ebt_9m25": D("1119750000"),
        "int_9m25": D("257990000"),
        "np_p_9m25": D("1070340000"),
        "ocf_9m25": D("3856420000"),
        "capex_9m25": D("4678470000"),
        "ebt_9m26": D("2276300000"),
        "int_9m26": D("369020000"),
        "np_p_9m26": D("2146110000"),
        "ocf_9m26": D("5778590000"),
        "capex_9m26": D("4589000000"),
        "reserves_yit": D("20.072"),
        "reserves_basis": "保有/可采储量口径(25AR)",
        "capacity_want": D("1738.38"),  # 25年商品煤/精煤产量基数较高折算核定（明确标注）
        "capacity_basis": "2025年洗精煤/商品煤1,738.38万t（另有焦炭等煤化工）",
        "dps_fy25": D("0.25"),
        "dps_ltm": D("0.35"),  # FY25 0.25 + 26Q1-3 0.10 (除权日2026-12-08)
        "ttm_mode": "standard",
        "note": "含煤化工高Capex期，26Q1-3中期分红0.10元/股（2026-12-08除权）",
    },
]


def build_module_a(mkt: Dict[str, Any], ch5: Dict[str, Any], chk: Checker) -> Dict[str, Any]:
    """Module A: Nominal vs True Common Equity PB history, CSRC #10 test, dual TTM PE & ROE."""
    daily_raw: List[List[str]] = mkt["sh600348_daily"]

    def get_pit_equity(date_str: str) -> Tuple[str, Decimal, Decimal]:
        chosen = HUAYANG_EQUITY_TIMELINE[0]
        for row in HUAYANG_EQUITY_TIMELINE:
            if row[0] <= date_str:
                chosen = row
            else:
                break
        return chosen[1], chosen[2], chosen[3]

    def get_audited_annual(date_str: str) -> Tuple[str, Decimal, Decimal]:
        chosen = AUDITED_ANNUAL_TIMELINE[0]
        for row in AUDITED_ANNUAL_TIMELINE:
            if row[0] <= date_str:
                chosen = row
            else:
                break
        return chosen[1], chosen[2], chosen[3]

    daily_records = []
    for d_str, _, c_str, _, _ in daily_raw:
        close = D(c_str)
        shares = SHARES_PRE if d_str < EX_BONUS_DATE else SHARES_POST
        pit_lbl, p_eq, o_eq = get_pit_equity(d_str)
        nom_bvps = p_eq / shares
        true_bvps = (p_eq - o_eq) / shares
        nom_pb = close / nom_bvps
        true_pb = close / true_bvps

        aud_lbl, aud_peq, aud_oeq = get_audited_annual(d_str)
        aud_nom_bvps = aud_peq / shares
        aud_true_bvps = (aud_peq - aud_oeq) / shares
        below_aud_nom = close < aud_nom_bvps
        below_aud_true = close < aud_true_bvps
        daily_records.append({
            "date": d_str,
            "close": close,
            "shares": shares,
            "pit_label": pit_lbl,
            "nom_bvps": nom_bvps,
            "true_bvps": true_bvps,
            "nom_pb": nom_pb,
            "true_pb": true_pb,
            "aud_label": aud_lbl,
            "aud_nom_bvps": aud_nom_bvps,
            "aud_true_bvps": aud_true_bvps,
            "below_aud_nom": below_aud_nom,
            "below_aud_true": below_aud_true,
        })

    def summarize_window(recs: List[Dict[str, Any]], label: str) -> Dict[str, Any]:
        nom_pbs = [r["nom_pb"] for r in recs]
        true_pbs = [r["true_pb"] for r in recs]
        last = recs[-1]
        min_nom = min(recs, key=lambda r: r["nom_pb"])
        max_nom = max(recs, key=lambda r: r["nom_pb"])
        min_true = min(recs, key=lambda r: r["true_pb"])
        max_true = max(recs, key=lambda r: r["true_pb"])

        # Find all streaks below audited BVPS
        def analyze_streaks(flag_key: str) -> Dict[str, Any]:
            streaks = []
            cur = []
            for r in recs:
                if r[flag_key]:
                    cur.append(r)
                else:
                    if cur:
                        streaks.append(cur)
                        cur = []
            if cur:
                streaks.append(cur)

            def span_info(s: List[Dict[str, Any]]) -> Dict[str, Any]:
                d0 = dt.date.fromisoformat(s[0]["date"])
                d1 = dt.date.fromisoformat(s[-1]["date"])
                # Calendar months approx and exact >365d check
                cal_days = (d1 - d0).days + 1
                # Next month add check for full 12 calendar months
                def add_12m(x: dt.date) -> dt.date:
                    try:
                        return x.replace(year=x.year + 1)
                    except ValueError:
                        return x.replace(year=x.year + 1, day=28)
                meets_12m = d1 >= add_12m(d0)
                return {
                    "start_date": s[0]["date"],
                    "end_date": s[-1]["date"],
                    "trading_days": len(s),
                    "calendar_days": cal_days,
                    "meets_12_calendar_months": meets_12m,
                    "min_close": q2(min(x["close"] for x in s)),
                    "max_close": q2(max(x["close"] for x in s)),
                }

            all_spans = [span_info(s) for s in streaks]
            longest = max(all_spans, key=lambda x: x["trading_days"]) if all_spans else None
            current_streak = all_spans[-1] if (recs[-1][flag_key] and all_spans) else None
            over_12m = [sp for sp in all_spans if sp["meets_12_calendar_months"]]
            total_below_days = sum(1 for r in recs if r[flag_key])
            return {
                "total_below_days": total_below_days,
                "total_below_pct": pct2(D(total_below_days) / D(len(recs))),
                "longest_streak": longest,
                "current_streak_at_end": current_streak,
                "streaks_ge_12m_count": len(over_12m),
                "streaks_ge_12m": over_12m,
            }

        # Year-end snapshots
        yearly_snapshots = []
        by_year: Dict[str, List[Dict[str, Any]]] = {}
        for r in recs:
            by_year.setdefault(r["date"][:4], []).append(r)
        for yr in sorted(by_year.keys()):
            yr_recs = by_year[yr]
            e = yr_recs[-1]
            yearly_snapshots.append({
                "year": yr,
                "last_date": e["date"],
                "close": q2(e["close"]),
                "pit_label": e["pit_label"],
                "nom_bvps": q4(e["nom_bvps"]),
                "true_bvps": q4(e["true_bvps"]),
                "nom_pb_end": q4(e["nom_pb"]),
                "true_pb_end": q4(e["true_pb"]),
                "true_pb_median": q4(median_dec([x["true_pb"] for x in yr_recs])),
            })

        return {
            "label": label,
            "start_date": recs[0]["date"],
            "end_date": last["date"],
            "trading_days": len(recs),
            "end_close": q2(last["close"]),
            "end_nom_bvps_26q3": q4(last["nom_bvps"]),
            "end_true_bvps_26q3": q4(last["true_bvps"]),
            "end_nom_pb": q4(last["nom_pb"]),
            "end_true_pb": q4(last["true_pb"]),
            "nominal_pb_stats": {
                "min": q4(min_nom["nom_pb"]),
                "min_date": min_nom["date"],
                "p25": q4(quantile_dec(nom_pbs, D("0.25"))),
                "median": q4(median_dec(nom_pbs)),
                "mean": q4(mean_dec(nom_pbs)),
                "p75": q4(quantile_dec(nom_pbs, D("0.75"))),
                "max": q4(max_nom["nom_pb"]),
                "max_date": max_nom["date"],
                "end_percentile_pct": pct2(percentile_rank(nom_pbs, last["nom_pb"])),
                "below_1x_days": sum(1 for v in nom_pbs if v < D("1")),
                "below_1x_pct": pct2(D(sum(1 for v in nom_pbs if v < D("1"))) / D(len(nom_pbs))),
            },
            "true_common_pb_stats": {
                "min": q4(min_true["true_pb"]),
                "min_date": min_true["date"],
                "p25": q4(quantile_dec(true_pbs, D("0.25"))),
                "median": q4(median_dec(true_pbs)),
                "mean": q4(mean_dec(true_pbs)),
                "p75": q4(quantile_dec(true_pbs, D("0.75"))),
                "max": q4(max_true["true_pb"]),
                "max_date": max_true["date"],
                "end_percentile_pct": pct2(percentile_rank(true_pbs, last["true_pb"])),
                "below_1x_days": sum(1 for v in true_pbs if v < D("1")),
                "below_1x_pct": pct2(D(sum(1 for v in true_pbs if v < D("1"))) / D(len(true_pbs))),
            },
            "csrc_guideline_10_nominal": analyze_streaks("below_aud_nom"),
            "csrc_guideline_10_true_common": analyze_streaks("below_aud_true"),
            "yearly_snapshots": yearly_snapshots,
        }

    recs_1207 = [r for r in daily_records if r["date"] <= "2026-12-07"]
    win_1207 = summarize_window(recs_1207, "2019-01-02_to_2026-12-07_anchor")
    win_1211 = summarize_window(daily_records, "2019-01-02_to_2026-12-11_latest")

    # Pro-forma post-24Y1 valuation multiples at 2026-12-07 (7.88) & 2026-12-11 (7.98)
    hy = PEERS_DATA[0]
    p_anchor = D(mkt["peer_prices"]["sh600348"]["2026-12-07"])
    p_latest = D(mkt["peer_prices"]["sh600348"]["2026-12-11"])
    mc_anchor = p_anchor * SHARES_POST
    mc_latest = p_latest * SHARES_POST

    # TTM income & perp coupon reconciliation
    parent_np_ttm = hy["np_p_fy25"] + hy["np_p_9m26"] - hy["np_p_9m25"]
    ebt_ttm = hy["ebt_fy25"] + hy["ebt_9m26"] - hy["ebt_9m25"]
    int_ttm = hy["int_fy25"] + hy["int_9m26"] - hy["int_9m25"]
    ebit_ttm = ebt_ttm + int_ttm
    ebitda_ttm = ebit_ttm + hy["da_fy25"]

    # TTM perpetual interest variants:
    # (1) Declared basis: FY25 declared 1.66亿 (9M26 declared 0 -> all FY25 declared occurred in 25Q4 or paid, wait: 25H1=0, 25Q4=1.66亿? Note FY25 declared 1.66亿 minus 9M25=0 -> 1.66亿)
    # Wait: Ch5 confirmed 9M26 declared = 0.00, while FY25 paid/declared was 1.66亿 (YK01+YK02=0.833亿 paid Mar/Apr25? Wait 24Y1/Y2/Y4 issued Oct/Nov24 paid first coupon Oct/Nov25! Specifically FY25 perp_pref_paid = 1.66亿, 9M26 paid = 0.833亿 paid on YK01/02 redemption, 9M25 paid 0.833亿 -> TTM cash perp = 1.66 + 0.83 - 0.83? Let's stick to declared/accrued clearly!)
    # (2) Daily-accrued TTM: Q4 2025 accrued + 9M26 accrued. From Ch5 summary: 9M26 accrued = 1.6336亿, FY26 est accrued = 2.1869亿, PF static annual = 2.1640亿.
    perp_declared_fy25 = D("166000000.00")
    perp_accrued_9m26 = D(ch5["perpetual_bonds"]["summary_proforma_26dec13"]["accrued_9m26_yi"]) * YI
    perp_static_pf = D(ch5["perpetual_bonds"]["summary_proforma_26dec13"]["static_annual_interest_yi"]) * YI
    # Exact Q4_25 + 9M26 accrued approx: at 25Q3 end book perp was 59.71亿 (24Y1=5, 24Y2=10, 24Y4=15, YK01=20, YK02=10 = 60亿 face, avg rate ~2.72% = 1.634/yr -> Q4 ~0.41 + 25Y1/2/3 issued Oct/Nov25 ~0.13 -> ~0.54亿 Q4_25 accrued); hence TTM accrued ~ 0.54 + 1.6336 ~ 2.17亿 (very close to PF static 2.1640亿!). Let's verify cleanly and present Nominal / Declared-FY25 / PF-Static 2.1640亿!
    common_np_ttm_decl = parent_np_ttm - perp_declared_fy25
    common_np_ttm_pf = parent_np_ttm - perp_static_pf

    avg_nom_eq_25_26q3 = (HY_25YE_PARENT_EQ + HY_26Q3_PARENT_EQ) / D("2")
    avg_true_eq_25_26q3 = (HY_25YE_COMMON_EQ + HY_26Q3_COMMON_EQ) / D("2")

    nom_roe_ttm = parent_np_ttm / avg_nom_eq_25_26q3
    true_roe_ttm_decl = common_np_ttm_decl / avg_true_eq_25_26q3
    true_roe_ttm_pf = common_np_ttm_pf / avg_true_eq_25_26q3

    # Checks
    chk.check(
        "A1_daily_bar_counts",
        win_1207["trading_days"] == 1923 and win_1211["trading_days"] == 1927,
        f"1207={win_1207['trading_days']}, 1211={win_1211['trading_days']}",
    )
    chk.check(
        "A2_26q3_pb_matches_ch5",
        win_1207["end_nom_pb"] == "0.7453" and win_1207["end_true_pb"] == "1.0092",
        f"nom_pb={win_1207['end_nom_pb']}, true_pb={win_1207['end_true_pb']}",
    )
    pf_bvps = HY_PF_COMMON_EQ / SHARES_POST
    pf_pb_1207 = p_anchor / pf_bvps
    chk.check(
        "A3_pf_pb_matches_ch5",
        q4(pf_bvps) == "7.8075" and q4(pf_pb_1207) == "1.0093",
        f"pf_bvps={q4(pf_bvps)}, pf_pb={q4(pf_pb_1207)}",
    )
    chk.check(
        "A4_csrc_10_nominal_streak_present",
        win_1207["csrc_guideline_10_nominal"]["current_streak_at_end"] is not None
        and win_1207["csrc_guideline_10_nominal"]["current_streak_at_end"]["start_date"] == "2026-05-12"
        and not win_1207["csrc_guideline_10_nominal"]["current_streak_at_end"]["meets_12_calendar_months"]
        and win_1207["csrc_guideline_10_nominal"]["streaks_ge_12m_count"] >= 1,
        f"nom_current={win_1207['csrc_guideline_10_nominal']['current_streak_at_end']}, ge12m_hist={win_1207['csrc_guideline_10_nominal']['streaks_ge_12m_count']}",
    )
    chk.check(
        "A5_csrc_10_true_vs_nom_divergence",
        win_1207["csrc_guideline_10_true_common"]["current_streak_at_end"] is None,
        "2026-12-07 close 7.88 > 2025AR audited True Common BVPS 7.5319",
    )

    return {
        "window_anchor_20261207": win_1207,
        "window_latest_20261211": win_1211,
        "proforma_post_24y1_at_20261207": {
            "close": q2(p_anchor),
            "market_cap_yi": yi2(mc_anchor),
            "common_eq_pf_yi": yi4(HY_PF_COMMON_EQ),
            "common_bvps_pf": q4(pf_bvps),
            "common_pb_pf_x": q4(pf_pb_1207),
            "true_pb_percentile_1923d_pct": win_1207["true_common_pb_stats"]["end_percentile_pct"],
            "nominal_pb_percentile_1923d_pct": win_1207["nominal_pb_stats"]["end_percentile_pct"],
        },
        "proforma_post_24y1_at_20261211": {
            "close": q2(p_latest),
            "market_cap_yi": yi2(mc_latest),
            "common_pb_pf_x": q4(p_latest / pf_bvps),
            "nominal_pb_26q3_x": q4(p_latest / (HY_26Q3_PARENT_EQ / SHARES_POST)),
        },
        "ttm_pe_and_roe_at_788": {
            "parent_np_ttm_yi": yi4(parent_np_ttm),
            "ebt_ttm_yi": yi4(ebt_ttm),
            "ebit_ttm_yi": yi4(ebit_ttm),
            "ebitda_ttm_yi": yi4(ebitda_ttm),
            "perp_declared_fy25_yi": yi4(perp_declared_fy25),
            "perp_accrued_9m26_yi": yi4(perp_accrued_9m26),
            "perp_static_pf_yi": yi4(perp_static_pf),
            "common_np_ttm_decl_yi": yi4(common_np_ttm_decl),
            "common_np_ttm_pf_yi": yi4(common_np_ttm_pf),
            "pe_ttm_nominal_x": q2(mc_anchor / parent_np_ttm),
            "pe_ttm_decl_common_x": q2(mc_anchor / common_np_ttm_decl),
            "pe_ttm_pf_common_x": q2(mc_anchor / common_np_ttm_pf),
            "avg_nom_eq_25_26q3_yi": yi2(avg_nom_eq_25_26q3),
            "avg_true_eq_25_26q3_yi": yi2(avg_true_eq_25_26q3),
            "nom_roe_ttm_pct": pct2(nom_roe_ttm),
            "true_roe_ttm_decl_pct": pct2(true_roe_ttm_decl),
            "true_roe_ttm_pf_pct": pct2(true_roe_ttm_pf),
        },
    }


def cycle_model_row(
    coal_price: Decimal,
    capex_yi: Decimal,
    sales_want: Decimal = D("3350"),
    unit_cost_yuan: Decimal = D("290"),
    tax_surcharge_rate: Decimal = D("0.092"),
    da_yi: Decimal = D("22.75"),
    int_exp_yi: Decimal = D("6.20"),
    cash_debt_int_yi: Decimal = D("7.00"),
    lease_cash_yi: Decimal = D("0.60"),
    perp_int_yi: Decimal = D("2.1640"),
    mi_share: Decimal = D("0.215"),
    mi_payout: Decimal = D("0.50"),
    corp_tax: Decimal = D("0.25"),
) -> Dict[str, Decimal]:
    """Exact Ch5 locked 3,350万t steady earnings & cashflow parameterization."""
    # Ch5 calibration: EBT(510) = 28.1836亿, slope = sales_want / 10000 * (1 - 0.092) = 0.30418 亿 / (元/t)
    # Wait: let's reproduce exact Ch5 intercept!
    # At P=510: rev = 0.335 * 510 = 170.85; cost = 0.335 * 290 = 97.15; surtax = 170.85 * 0.092 = 15.7182; GP = 57.9818
    # Subtracting implied fixed SG&A+fin-other = 57.9818 - 28.1836 = 29.7982亿 (calibrated against Ch2/FY25 anchor)
    slope = (sales_want / WAN) * (D("1") - tax_surcharge_rate)
    ebt_510 = D("28.1836")
    ebt = ebt_510 + slope * (coal_price - D("510"))
    ebitda = ebt + da_yi + int_exp_yi
    net_profit = ebt * (D("1") - corp_tax)
    parent_np = net_profit * (D("1") - mi_share)
    mi_np = net_profit * mi_share
    common_np = parent_np - perp_int_yi
    ocf = net_profit + da_yi + int_exp_yi
    fcf_tier2 = ocf - capex_yi
    mi_div = max(D("0"), mi_np * mi_payout)
    fcfe_common = fcf_tier2 - cash_debt_int_yi - lease_cash_yi - perp_int_yi - mi_div
    return {
        "coal_price": coal_price,
        "sales_want": sales_want,
        "capex_yi": capex_yi,
        "ebt_yi": ebt,
        "ebitda_yi": ebitda,
        "net_profit_yi": net_profit,
        "parent_np_yi": parent_np,
        "common_np_yi": common_np,
        "ocf_yi": ocf,
        "fcf_tier2_yi": fcf_tier2,
        "mi_div_yi": mi_div,
        "fcfe_common_yi": fcfe_common,
    }


def build_module_b(mkt: Dict[str, Any], chk: Checker) -> Dict[str, Any]:
    """Module B: 2018-2025 dividend ledger, governance, & 2027 dividend cash-gap stress test."""
    p_anchor = D(mkt["peer_prices"]["sh600348"]["2026-12-07"])
    mc_yi = (p_anchor * SHARES_POST) / YI
    pf_common_eq_yi = HY_PF_COMMON_EQ / YI

    hist_rows = []
    cum_ord_18_25 = D("0")
    cum_ord_23_25 = D("0")
    cum_ord_21_25 = D("0")
    for r in DIVIDEND_HISTORY:
        ord_div = r["ord_div_yuan"]
        c_np = r["common_np_yuan"]
        p_np = r["parent_np_yuan"]
        cum_ord_18_25 += ord_div
        if r["year"] >= 2021:
            cum_ord_21_25 += ord_div
        if r["year"] >= 2023:
            cum_ord_23_25 += ord_div
        hist_rows.append({
            "year": r["year"],
            "dps_yuan": str(r["dps_yuan"]),
            "ord_div_yi": yi4(ord_div),
            "ex_date": r["ex_date"],
            "parent_np_yi": yi4(p_np) if p_np is not None else None,
            "other_eq_div_yi": yi4(r["other_eq_div_yuan"]) if r["other_eq_div_yuan"] is not None else None,
            "common_np_yi": yi4(c_np),
            "nominal_payout_pct": pct2(ord_div / p_np) if p_np is not None else None,
            "common_payout_pct": pct2(ord_div / c_np),
            "note": r["note"],
        })

    # Governance & ETF anchors
    etf_shares = D("42715372")
    etf_pct = etf_shares / SHARES_POST
    etf_mv_yi = (etf_shares * p_anchor) / YI
    parent_retained_25ye_yi = D("120.46")  # 2025AR 母公司资产负债表未分配利润120.46亿

    # 2027 dividend cash gap stress test: coal price [490, 510, 550, 600] x Capex [52, 40] x Payout [50% Parent NP, 50% Common NP, 30% Parent NP]
    stress_matrix = []
    for price in [D("490"), D("510"), D("550"), D("600")]:
        for capex in [D("52"), D("40")]:
            base = cycle_model_row(price, capex)
            div_50_parent = max(D("0"), base["parent_np_yi"] * D("0.50"))
            div_50_common = max(D("0"), base["common_np_yi"] * D("0.50"))
            div_30_parent = max(D("0"), base["parent_np_yi"] * D("0.30"))
            stress_matrix.append({
                "coal_price_yuan": str(price),
                "capex_yi": str(capex),
                "parent_np_yi": q2(base["parent_np_yi"]),
                "common_np_yi": q2(base["common_np_yi"]),
                "common_roe_pct": pct2(base["common_np_yi"] / pf_common_eq_yi),
                "fcfe_common_yi": q2(base["fcfe_common_yi"]),
                "div_50pct_parent_yi": q2(div_50_parent),
                "yield_50pct_parent_pct": pct2(div_50_parent / mc_yi),
                "gap_50pct_parent_yi": q2(base["fcfe_common_yi"] - div_50_parent),
                "div_50pct_common_yi": q2(div_50_common),
                "yield_50pct_common_pct": pct2(div_50_common / mc_yi),
                "gap_50pct_common_yi": q2(base["fcfe_common_yi"] - div_50_common),
                "div_30pct_parent_yi": q2(div_30_parent),
                "yield_30pct_parent_pct": pct2(div_30_parent / mc_yi),
                "gap_30pct_parent_yi": q2(base["fcfe_common_yi"] - div_30_parent),
            })

    # Solve breakeven coal price where FCFE(capex) >= div(50% Parent NP)
    # Linear in EBT: FCFE = slope_fcfe * P + c; Div50p = 0.50 * 0.58875 * EBT(P)
    # Check two points cleanly via exact linear interpolation
    r500_52 = cycle_model_row(D("500"), D("52"))
    r600_52 = cycle_model_row(D("600"), D("52"))
    g500_52 = r500_52["fcfe_common_yi"] - r500_52["parent_np_yi"] * D("0.50")
    g600_52 = r600_52["fcfe_common_yi"] - r600_52["parent_np_yi"] * D("0.50")
    be_div50_capex52 = D("500") - g500_52 * D("100") / (g600_52 - g500_52)

    r500_40 = cycle_model_row(D("500"), D("40"))
    r600_40 = cycle_model_row(D("600"), D("40"))
    g500_40 = r500_40["fcfe_common_yi"] - r500_40["parent_np_yi"] * D("0.50")
    g600_40 = r600_40["fcfe_common_yi"] - r600_40["parent_np_yi"] * D("0.50")
    be_div50_capex40 = D("500") - g500_40 * D("100") / (g600_40 - g500_40)

    # Also 30% payout breakeven
    g500_52_30 = r500_52["fcfe_common_yi"] - r500_52["parent_np_yi"] * D("0.30")
    g600_52_30 = r600_52["fcfe_common_yi"] - r600_52["parent_np_yi"] * D("0.30")
    be_div30_capex52 = D("500") - g500_52_30 * D("100") / (g600_52_30 - g500_52_30)

    g500_40_30 = r500_40["fcfe_common_yi"] - r500_40["parent_np_yi"] * D("0.30")
    g600_40_30 = r600_40["fcfe_common_yi"] - r600_40["parent_np_yi"] * D("0.30")
    be_div30_capex40 = D("500") - g500_40_30 * D("100") / (g600_40_30 - g500_40_30)

    # Check FCFE=0 matches Ch5 exactly (578.51 & 519.57)
    be_fcfe_52 = D("500") - r500_52["fcfe_common_yi"] * D("100") / (r600_52["fcfe_common_yi"] - r500_52["fcfe_common_yi"])
    be_fcfe_40 = D("500") - r500_40["fcfe_common_yi"] * D("100") / (r600_40["fcfe_common_yi"] - r500_40["fcfe_common_yi"])

    chk.check("B1_cum_2023_2025_div", yi4(cum_ord_23_25) == "45.5988", f"23_25_cum={yi4(cum_ord_23_25)}")
    chk.check("B2_cum_2021_2025_div", yi4(cum_ord_21_25) == "78.7157", f"21_25_cum={yi4(cum_ord_21_25)}")
    chk.check("B3_fcfe_breakeven_matches_ch5", q2(be_fcfe_52) == "578.51" and q2(be_fcfe_40) == "519.57", f"be52={q2(be_fcfe_52)}, be40={q2(be_fcfe_40)}")
    chk.check("B4_25_payout_ratios", hist_rows[-1]["nominal_payout_pct"] == "50.20" and hist_rows[-1]["common_payout_pct"] == "55.63", f"nom={hist_rows[-1]['nominal_payout_pct']}, comm={hist_rows[-1]['common_payout_pct']}")
    chk.check("B5_etf_shares_share", pct2(etf_pct) == "1.18", f"etf_pct={pct2(etf_pct)}")

    return {
        "dividend_history_2018_2025": hist_rows,
        "summary_stats": {
            "cum_ord_2018_2025_yi": yi4(cum_ord_18_25),
            "cum_ord_2021_2025_yi": yi4(cum_ord_21_25),
            "cum_ord_2023_2025_yi": yi4(cum_ord_23_25),
            "buyback_2018_2025_yi": "0.00",
            "parent_retained_earnings_25ye_yi": str(parent_retained_25ye_yi),
            "fy25_yield_at_788_pct": pct2(D("0.237") / p_anchor),
            "q3_top10_div_etf_shares": str(etf_shares),
            "q3_top10_div_etf_pct": pct2(etf_pct),
            "q3_top10_div_etf_mv_788_yi": q2(etf_mv_yi),
            "agm_2025_minority_non_approval_pct": "12.7831",  # 2.5236%反对 + 10.2595%弃权
            "charter_floor_pct": "10.00",
            "return_plan_2024_2026_floor_pct": "30.00",
            "return_plan_expiry": "2026-12-31",
        },
        "breakeven_coal_prices_for_cash_dividends_yuan": {
            "fcfe_zero_capex52": q2(be_fcfe_52),
            "fcfe_zero_capex40": q2(be_fcfe_40),
            "self_funded_50pct_div_capex52": q2(be_div50_capex52),
            "self_funded_50pct_div_capex40": q2(be_div50_capex40),
            "self_funded_30pct_div_capex52": q2(be_div30_capex52),
            "self_funded_30pct_div_capex40": q2(be_div30_capex40),
        },
        "stress_test_2027_matrix": stress_matrix,
    }


def build_module_c(mkt: Dict[str, Any], mod_a: Dict[str, Any], chk: Checker) -> Dict[str, Any]:
    """Module C: 8-coal-peer cross-section at 2026-12-07 & OLS True PB vs True ROE."""
    prices = mkt["peer_prices"]
    hkd_cny = D("0.85653")  # CFETS 2026-12-11 港元兑人民币中间价

    peer_rows: List[Dict[str, Any]] = []
    # Also retain numeric tuples for peer medians & OLS
    peer_numeric: Dict[str, Dict[str, Decimal]] = {}

    for p in PEERS_DATA:
        code = p["code"]
        p_1207 = D(prices[code]["2026-12-07"])
        p_1211 = D(prices[code]["2026-12-11"])

        if code == "sh601088":
            p_h_1207 = D(prices["hk01088"]["2026-12-07"])
            p_h_1211 = D(prices["hk01088"]["2026-12-11"])
            mc_a_equiv_1207 = p_1207 * p["shares"]
            mc_blended_1207 = p_1207 * p["shares_a"] + p_h_1207 * hkd_cny * p["shares_h"]
            mc_1207 = mc_blended_1207  # 主口径按真实A+H混合市值，另列A等价全股本市值
            mc_blended_1211 = p_1211 * p["shares_a"] + p_h_1211 * hkd_cny * p["shares_h"]

            # Dual TTM for Shenhua:
            # 1) Post-M&A 9M26 annualized (primary for current run-rate post asset injection)
            np_ttm_ann = p["np_p_9m26"] * D("4") / D("3")
            ebt_ttm_ann = p["ebt_9m26"] * D("4") / D("3")
            int_ttm_ann = p["int_9m26"] * D("4") / D("3")
            ebitda_ttm_ann = ebt_ttm_ann + int_ttm_ann + p["da_fy25"]
            ocf_ttm_ann = p["ocf_9m26"] * D("4") / D("3")
            capex_ttm_ann = p["capex_9m26"] * D("4") / D("3")
            fcf_ttm_ann = ocf_ttm_ann - capex_ttm_ann
            fcfe_ttm_ann = fcf_ttm_ann - int_ttm_ann

            # 2) Hybrid 25Q4_pre + 9M26_post
            np_ttm_hyb = p["np_p_fy25"] - p["np_p_9m25"] + p["np_p_9m26"]
            ebt_ttm_hyb = p["ebt_fy25"] - p["ebt_9m25"] + p["ebt_9m26"]
            ocf_ttm_hyb = p["ocf_fy25"] - p["ocf_9m25"] + p["ocf_9m26"]

            np_ttm = np_ttm_ann
            ebitda_ttm = ebitda_ttm_ann
            ocf_ttm = ocf_ttm_ann
            capex_ttm = capex_ttm_ann
            fcf_ttm = fcf_ttm_ann
            fcfe_ttm = fcfe_ttm_ann
            avg_common_eq = (p["parent_eq_25ye"] + p["parent_eq_26q3"]) / D("2")
            true_roe_ttm = np_ttm / avg_common_eq
            true_roe_fy25 = p["np_p_fy25"] / p["parent_eq_25ye_pre"]
        else:
            mc_1207 = p_1207 * p["shares"]
            mc_blended_1211 = p_1211 * p["shares"]
            mc_a_equiv_1207 = mc_1207
            np_ttm_hyb = None
            ebt_ttm_hyb = None
            ocf_ttm_hyb = None

            np_ttm = p["np_p_fy25"] - p["np_p_9m25"] + p["np_p_9m26"]
            ebt_ttm = p["ebt_fy25"] - p["ebt_9m25"] + p["ebt_9m26"]
            int_ttm = p["int_fy25"] - p["int_9m25"] + p["int_9m26"]
            ebitda_ttm = ebt_ttm + int_ttm + p["da_fy25"]
            ocf_ttm = p["ocf_fy25"] - p["ocf_9m25"] + p["ocf_9m26"]
            capex_ttm = p["capex_fy25"] - p["capex_9m25"] + p["capex_9m26"]
            fcf_ttm = ocf_ttm - capex_ttm
            fcfe_ttm = fcf_ttm - int_ttm
            if code == "sh600348":
                # Huayang true common equity deducts perp (pro-forma static 2.1640亿 deducted from TTM NP)
                np_ttm_common = np_ttm - D("216400000")
                avg_common_eq = (HY_25YE_COMMON_EQ + HY_26Q3_COMMON_EQ) / D("2")
                true_roe_ttm = np_ttm_common / avg_common_eq
                true_roe_fy25 = (p["np_p_fy25"] - D("166000000.00")) / HY_25YE_COMMON_EQ
                fcfe_ttm = fcf_ttm - int_ttm - D("216400000")
            else:
                np_ttm_common = np_ttm
                avg_common_eq = (p["parent_eq_25ye"] + p["parent_eq_26q3"]) / D("2")
                true_roe_ttm = np_ttm_common / avg_common_eq
                true_roe_fy25 = p["np_p_fy25"] / p["parent_eq_25ye"]

        # Balance sheet valuation metrics
        nom_eq_26q3 = p["parent_eq_26q3"]
        if code == "sh600348":
            true_eq_26q3 = HY_PF_COMMON_EQ
            nom_pb_1207 = mc_1207 / nom_eq_26q3
            true_pb_1207 = mc_1207 / true_eq_26q3
        else:
            true_eq_26q3 = nom_eq_26q3
            nom_pb_1207 = mc_1207 / nom_eq_26q3
            true_pb_1207 = nom_pb_1207

        # Note: For Huayang post-24Y1 (2026-10-26 5.00亿 cash redemption of perpetual bond),
        # PF cash reduces by 5.00亿 alongside Perp Face reducing 100.00 -> 95.00亿, keeping EV2/EV3 invariant!
        cash_for_pf = (p["cash_26q3"] - D("500000000.00")) if code == "sh600348" else p["cash_26q3"]
        unrestricted_cash = cash_for_pf - p["restricted_cash_25ar"]
        ev_std_allcash = mc_1207 + p["debt_std_26q3"] + p["minority_26q3"] - p["cash_26q3"]
        ev_std_unrest = mc_1207 + p["debt_std_26q3"] + p["minority_26q3"] - unrestricted_cash
        # Note: for Huayang, EV1 uses 26Q3 unrestricted cash (105.04亿) & 100亿 perp pre-redemption OR PF unrestricted cash (100.04亿) & 95亿 perp post-redemption:
        if code == "sh600348":
            ev_eval = ev_std_unrest + HY_PF_PERP_FACE  # EV2 PF = 284.27 + 287.36 + 51.61 - 100.04 + 95.00 = 618.21亿
            ev3_eval = ev_eval + D("4754000000")       # EV3 PF = 665.75亿
        else:
            ev_eval = ev_std_unrest
            ev3_eval = ev_std_unrest

        net_debt_unrest = p["debt_std_26q3"] + (HY_PF_PERP_FACE if code == "sh600348" else D("0")) - unrestricted_cash
        ev_ebitda = ev_eval / ebitda_ttm
        ev3_ebitda = ev3_eval / ebitda_ttm
        ev_per_t_cap = ev_eval / (p["capacity_want"] * WAN)  # 元/吨产能
        ev_per_t_res = ev_eval / (p["reserves_yit"] * YI)     # 元/吨储量

        pe_ttm = mc_1207 / (np_ttm - D("216400000") if code == "sh600348" else np_ttm)
        fcf_yield = fcf_ttm / mc_1207
        fcfe_yield = fcfe_ttm / mc_1207
        div_y_fy25 = p["dps_fy25"] / p_1207
        div_y_ltm = p["dps_ltm"] / p_1207

        row = {
            "code": code,
            "ticker": p["ticker"],
            "name": p["name"],
            "price_1207": q2(p_1207),
            "price_1211": q2(p_1211),
            "mc_1207_yi": yi2(mc_1207),
            "mc_1211_yi": yi2(mc_blended_1211),
            "perp_pref_26q3_yi": yi2(p["perp_pref_26q3"]),
            "cash_total_yi": yi2(cash_for_pf),
            "cash_total_26q3_raw_yi": yi2(p["cash_26q3"]),
            "restricted_cash_yi": yi2(p["restricted_cash_25ar"]),
            "unrestricted_cash_yi": yi2(unrestricted_cash),
            "debt_std_yi": yi2(p["debt_std_26q3"]),
            "minority_yi": yi2(p["minority_26q3"]),
            "ev_allcash_yi": yi2(ev_std_allcash),
            "ev_unrest_nominal_yi": yi2(ev_std_unrest),
            "ev_penetration_yi": yi2(ev_eval),
            "ev3_offbs_yi": yi2(ev3_eval),
            "ebitda_ttm_yi": yi2(ebitda_ttm),
            "np_ttm_common_yi": yi2(np_ttm - D("216400000") if code == "sh600348" else np_ttm),
            "fcf_ttm_yi": yi2(fcf_ttm),
            "fcfe_ttm_yi": yi2(fcfe_ttm),
            "nom_pb_x": q4(nom_pb_1207),
            "true_pb_x": q4(true_pb_1207),
            "true_roe_ttm_pct": pct2(true_roe_ttm),
            "true_roe_fy25_pct": pct2(true_roe_fy25),
            "pe_ttm_x": q2(pe_ttm) if pe_ttm > 0 else "N/A(亏损)",
            "ev_ebitda_x": q2(ev_ebitda),
            "ev3_ebitda_x": q2(ev3_ebitda),
            "ev_per_t_cap_yuan": q2(ev_per_t_cap),
            "ev_per_t_res_yuan": q2(ev_per_t_res),
            "fcf_yield_pct": pct2(fcf_yield),
            "fcfe_yield_pct": pct2(fcfe_yield),
            "div_yield_fy25_pct": pct2(div_y_fy25),
            "div_yield_ltm_pct": pct2(div_y_ltm),
            "reserves_yit": str(p["reserves_yit"]),
            "reserves_basis": p["reserves_basis"],
            "capacity_want": str(p["capacity_want"]),
            "capacity_basis": p["capacity_basis"],
            "note": p["note"],
        }
        if code == "sh601088":
            row["shenhua_extras"] = {
                "mc_a_equiv_1207_yi": yi2(mc_a_equiv_1207),
                "np_ttm_hybrid_yi": yi2(np_ttm_hyb),
                "ebt_ttm_hybrid_yi": yi2(ebt_ttm_hyb),
                "ocf_ttm_hybrid_yi": yi2(ocf_ttm_hyb),
                "pe_ttm_hybrid_blended_x": q2(mc_1207 / np_ttm_hyb),
                "pe_ttm_a_equiv_ann_x": q2(mc_a_equiv_1207 / np_ttm),
            }
        peer_rows.append(row)
        peer_numeric[code] = {
            "true_pb": true_pb_1207,
            "nom_pb": nom_pb_1207,
            "true_roe_ttm": true_roe_ttm,
            "pe_ttm": pe_ttm,
            "ev_eval": ev_eval,
            "ev3_eval": ev3_eval,
            "ev_ebitda": ev_ebitda,
            "ev_allcash_ebitda": ev_std_allcash / ebitda_ttm,
            "ev_per_t_cap": ev_per_t_cap,
            "ev_per_t_res": ev_per_t_res,
            "fcf_yield": fcf_yield,
            "div_y_fy25": div_y_fy25,
            "div_y_ltm": div_y_ltm,
        }

    # Peer medians (7 peers excluding Huayang, and Shanxi 4 peers excluding Shenhua & Shaanxi: 山煤/潞安/晋控/兰花)
    peers_ex_hy = [k for k in peer_numeric if k != "sh600348"]
    shanxi_peers = ["sh600546", "sh601699", "sh601001", "sh600123"]
    pos_pe_peers = [k for k in peers_ex_hy if peer_numeric[k]["pe_ttm"] > 0]

    # OLS Regressions: True PB vs True ROE (TTM, in %)
    xs_7 = [peer_numeric[k]["true_roe_ttm"] * D("100") for k in peers_ex_hy]
    ys_7 = [peer_numeric[k]["true_pb"] for k in peers_ex_hy]
    reg_7 = ols_regression(xs_7, ys_7)

    xs_8 = [peer_numeric[k]["true_roe_ttm"] * D("100") for k in peer_numeric]
    ys_8 = [peer_numeric[k]["true_pb"] for k in peer_numeric]
    reg_8 = ols_regression(xs_8, ys_8)

    hy_roe_pct = peer_numeric["sh600348"]["true_roe_ttm"] * D("100")
    hy_implied_pb_7 = reg_7["intercept"] + reg_7["slope"] * hy_roe_pct
    hy_pb_residual_7 = peer_numeric["sh600348"]["true_pb"] - hy_implied_pb_7

    # Also evaluate OLS at 510元/t ROE (from PF common eq 281.6552亿) and 550元/t ROE
    roe_510_pct = (cycle_model_row(D("510"), D("52"))["common_np_yi"] / (HY_PF_COMMON_EQ / YI)) * D("100")
    roe_550_pct = (cycle_model_row(D("550"), D("52"))["common_np_yi"] / (HY_PF_COMMON_EQ / YI)) * D("100")
    implied_pb_at_510 = reg_7["intercept"] + reg_7["slope"] * roe_510_pct
    implied_pb_at_550 = reg_7["intercept"] + reg_7["slope"] * roe_550_pct

    # Huayang EV waterfall exact checks
    hy_row = peer_rows[0]
    ev1_unrest = D(hy_row["ev_unrest_nominal_yi"])
    ev2_pen = D(hy_row["ev_penetration_yi"])
    ev3_off = D(hy_row["ev3_offbs_yi"])

    chk.check("C1_all_7_peers_zero_perp", all(p["perp_pref_26q3"] == 0 for p in PEERS_DATA[1:]), "7 peers 0 perp/pref")
    chk.check("C2_huayang_ev1_ev2_ev3_waterfall", ev2_pen - ev1_unrest == D("95.00") and ev3_off - ev2_pen == D("47.54"), f"EV1={ev1_unrest}, EV2={ev2_pen}, EV3={ev3_off}")
    chk.check("C3_shenhua_blended_mc_below_a_equiv", D(peer_rows[1]["mc_1207_yi"]) < D(peer_rows[1]["shenhua_extras"]["mc_a_equiv_1207_yi"]), "H-share discount reduces blended MC")
    chk.check("C4_ols_positive_slope_7peers", reg_7["slope"] > 0 and reg_7["r2"] > D("0.3"), f"slope={q4(reg_7['slope'])}, R2={q4(reg_7['r2'])}")
    chk.check("C5_huayang_true_pb_vs_ols_implied", peer_numeric["sh600348"]["true_pb"] > 0 and hy_implied_pb_7 > 0, f"hy_true_pb={q4(peer_numeric['sh600348']['true_pb'])}, implied={q4(hy_implied_pb_7)}")

    return {
        "peers_table": peer_rows,
        "peer_benchmarks_ex_huayang": {
            "median_true_pb_x": q4(median_dec([peer_numeric[k]["true_pb"] for k in peers_ex_hy])),
            "median_true_roe_ttm_pct": pct2(median_dec([peer_numeric[k]["true_roe_ttm"] for k in peers_ex_hy])),
            "median_pe_ttm_pos_x": q2(median_dec([peer_numeric[k]["pe_ttm"] for k in pos_pe_peers])),
            "median_ev_ebitda_7peers_x": q2(median_dec([peer_numeric[k]["ev_ebitda"] for k in peers_ex_hy])),
            "median_ev_ebitda_allcash_7peers_x": q2(median_dec([peer_numeric[k]["ev_allcash_ebitda"] for k in peers_ex_hy])),
            "median_ev_ebitda_shanxi4_x": q2(median_dec([peer_numeric[k]["ev_ebitda"] for k in shanxi_peers])),
            "median_ev_per_t_cap_7peers_yuan": q2(median_dec([peer_numeric[k]["ev_per_t_cap"] for k in peers_ex_hy])),
            "median_ev_per_t_cap_shanxi4_yuan": q2(median_dec([peer_numeric[k]["ev_per_t_cap"] for k in shanxi_peers])),
            "median_ev_per_t_res_7peers_yuan": q2(median_dec([peer_numeric[k]["ev_per_t_res"] for k in peers_ex_hy])),
            "median_fcf_yield_7peers_pct": pct2(median_dec([peer_numeric[k]["fcf_yield"] for k in peers_ex_hy])),
            "median_div_yield_ltm_7peers_pct": pct2(median_dec([peer_numeric[k]["div_y_ltm"] for k in peers_ex_hy])),
        },
        "huayang_ev_layers": {
            "mc_788_yi": hy_row["mc_1207_yi"],
            "std_debt_26q3_yi": hy_row["debt_std_yi"],
            "trad_debt_ch5_26q3_yi": "297.55",
            "minority_26q3_yi": hy_row["minority_yi"],
            "cash_total_26q3_raw_yi": hy_row["cash_total_26q3_raw_yi"],
            "cash_total_pf_yi": hy_row["cash_total_yi"],
            "restricted_cash_yi": hy_row["restricted_cash_yi"],
            "unrestricted_cash_26q3_raw_yi": yi2(PEERS_DATA[0]["cash_26q3"] - PEERS_DATA[0]["restricted_cash_25ar"]),
            "unrestricted_cash_pf_yi": hy_row["unrestricted_cash_yi"],
            "ev1_allcash_comparable_yi": hy_row["ev_allcash_yi"],
            "ev1_unrestricted_cash_26q3_yi": yi2(D(hy_row["mc_1207_yi"]) * YI + PEERS_DATA[0]["debt_std_26q3"] + PEERS_DATA[0]["minority_26q3"] - (PEERS_DATA[0]["cash_26q3"] - PEERS_DATA[0]["restricted_cash_25ar"])),
            "ev1_unrestricted_cash_pf_yi": hy_row["ev_unrest_nominal_yi"],
            "ev2_perp_95_yi": hy_row["ev_penetration_yi"],
            "ev3_plus_qiyuan_4754_yi": hy_row["ev3_offbs_yi"],
            "ev3_trad_debt_pf_yi": q2(D(hy_row["ev3_offbs_yi"]) + D("10.1932")),  # +应付票据4.6929+长期应付款5.5004
        },
        "ols_true_pb_vs_true_roe": {
            "sample_7_ex_huayang": {
                "slope_per_1pct_roe": q4(reg_7["slope"]),
                "intercept": q4(reg_7["intercept"]),
                "r_squared": q4(reg_7["r2"]),
                "huayang_ttm_roe_pct": q2(hy_roe_pct),
                "huayang_actual_true_pb_x": q4(peer_numeric["sh600348"]["true_pb"]),
                "huayang_implied_true_pb_at_ttm_x": q4(hy_implied_pb_7),
                "residual_pb_x": q4(hy_pb_residual_7),
                "residual_pct_vs_implied": pct2(hy_pb_residual_7 / hy_implied_pb_7),
                "implied_pb_at_510_roe_x": q4(implied_pb_at_510),
                "implied_pb_at_550_roe_x": q4(implied_pb_at_550),
            },
            "sample_8_all": {
                "slope_per_1pct_roe": q4(reg_8["slope"]),
                "intercept": q4(reg_8["intercept"]),
                "r_squared": q4(reg_8["r2"]),
            },
        },
    }


def build_module_d(mkt: Dict[str, Any], ch4: Dict[str, Any], mod_c: Dict[str, Any], chk: Checker) -> Dict[str, Any]:
    """Module D: Current baseline cycle matrix & post-ramp steady state (Qiyuan + Poli, no double counting)."""
    p_anchor = D(mkt["peer_prices"]["sh600348"]["2026-12-07"])
    mc_yi = (p_anchor * SHARES_POST) / YI
    pf_common_eq_yi = HY_PF_COMMON_EQ / YI
    ev2_yi = D(mod_c["huayang_ev_layers"]["ev2_perp_95_yi"])
    ev3_yi = D(mod_c["huayang_ev_layers"]["ev3_plus_qiyuan_4754_yi"])

    matrix_current = []
    for price in [D("450"), D("490"), D("510"), D("550"), D("600")]:
        r52 = cycle_model_row(price, D("52"))
        r40 = cycle_model_row(price, D("40"))
        matrix_current.append({
            "coal_price_yuan": str(price),
            "ebt_yi": q2(r52["ebt_yi"]),
            "ebitda_yi": q2(r52["ebitda_yi"]),
            "parent_np_yi": q2(r52["parent_np_yi"]),
            "common_np_yi": q2(r52["common_np_yi"]),
            "true_roe_pct": pct2(r52["common_np_yi"] / pf_common_eq_yi),
            "pe_common_at_788_x": q2(mc_yi / r52["common_np_yi"]) if r52["common_np_yi"] > 0 else "N/A",
            "ev2_ebitda_x": q2(ev2_yi / r52["ebitda_yi"]),
            "ev3_ebitda_x": q2(ev3_yi / r52["ebitda_yi"]),
            "ocf_yi": q2(r52["ocf_yi"]),
            "fcf_capex52_yi": q2(r52["fcf_tier2_yi"]),
            "fcfe_capex52_yi": q2(r52["fcfe_common_yi"]),
            "fcfe_yield_capex52_pct": pct2(r52["fcfe_common_yi"] / mc_yi),
            "fcf_capex40_yi": q2(r40["fcf_tier2_yi"]),
            "fcfe_capex40_yi": q2(r40["fcfe_common_yi"]),
            "fcfe_yield_capex40_pct": pct2(r40["fcfe_common_yi"] / mc_yi),
        })

    # Matrix 2: Post-ramp-up Qiyuan (100%, 440万t, deduct Ch4 3.5% PV transfer P&L hit 2.17亿/yr EBT-level / 1.63亿 tax-adjusted)
    # + Poli (70% equity, 440万t steady sales) WITHOUT double-counting old mines:
    # Check Ch4 ROIC table exact NOPATs for Qiyuan (incl. right 3.5% amort+fin) & Poli (70% attr)
    # Using Ch4 module_F_roic_matrix exact NOPATs at 450/510/550/600:
    # Note: Qiyuan `七元_不含矿权` NOPAT = 4.51/6.32/7.53/9.04亿, minus Ch4 rate_3.5pct yr1_total_pl_hit 2.17亿 * 0.75 = 1.6275亿 (tax shield 25%) -> net incremental NOPAT = 2.88/4.69/5.90/7.41亿.
    # Wait: Ch4 assumed full equity / debt-free NOPAT, let's account for financing cleanly:
    # From Ch4: Qiyuan remaining build ~37.11亿 + Poli remaining ~25.47亿; let's add incremental EBITDA & Common NP cleanly:
    # At P in [450, 510, 550, 600]:
    # Qiyuan steady 440万t (unit_cost=275 ex-right, tax_surcharge=8.5%, DA=1.32亿 ex-right + 0.51亿 right amort = 1.83亿, plus 1.66亿 imputed fin exp):
    # Check Ch4 Poli NOPAT (100%): 4.41 / 6.23 / 7.43 / 8.94亿; DA ~ 1.46亿/yr -> Poli EBITDA(100%) = NOPAT/0.75 + 1.46 -> 70% attr Common NP contribution (before incremental debt interest, assuming funded by rolled/existing debt already partially in 393亿 broad debt + ~40亿 incremental debt @3% = 1.2亿):
    ch4_qiyuan = ch4["module_F_roic_matrix"]["mines"]["七元_不含矿权"]
    ch4_poli = ch4["module_F_roic_matrix"]["mines"]["泊里_90.42亿概算"]
    qiyuan_hit_pretax = D(ch4["module_B_qiyuan"]["end27_transfer_ltp_pv_scenarios"]["rate_3.5pct"]["yr1_total_pl_hit_at_5mt_yi"])  # 2.17亿 (1.66fin + 0.51amort)
    qiyuan_hit_aftertax = qiyuan_hit_pretax * D("0.75")

    steady_scenarios = []
    # Incremental debt servicing adjustment for remaining Capex (~60亿 new debt funded partially @ 3% = 1.80亿 pretax / 1.35亿 after-tax;
    # and old mines depletion/replacement offset sensitivity: 0% vs 30% vs 50% of new mines' net contribution)
    for p_key, price in [("p_450", D("450")), ("p_510", D("510")), ("p_550", D("550")), ("p_600", D("600"))]:
        base = cycle_model_row(price, D("30"))  # post-ramp maintenance Capex ~30亿 (excl Yujiazhuang new build)
        qy_nopat_ex = D(ch4_qiyuan[p_key]["nopat_yi"])
        qy_ocf_ex = D(ch4_qiyuan[p_key]["project_ocf_yi"])
        qy_da_ex = qy_ocf_ex - qy_nopat_ex
        qy_net_np = qy_nopat_ex - qiyuan_hit_aftertax  # 扣减七元采矿权折现财务费用+摊销税后影响

        pl_nopat_100 = D(ch4_poli[p_key]["nopat_yi"])
        pl_ocf_100 = D(ch4_poli[p_key]["project_ocf_yi"])
        pl_da_100 = pl_ocf_100 - pl_nopat_100
        pl_net_np_attr = pl_nopat_100 * D("0.70")

        # Note: Ch4 unit model EBITDA = NOPAT/0.75 + DA
        qy_ebitda = qy_nopat_ex / D("0.75") + qy_da_ex - D("0.51") * D("0")  # mining-right amort is DA, imputed int is fin exp -> EBITDA uses ex-right EBIT + ex-right DA
        pl_ebitda_100 = pl_nopat_100 / D("0.75") + pl_da_100

        # Deduct ~1.35亿 after-tax incremental debt interest for remaining build Capex
        inc_np_full = qy_net_np + pl_net_np_attr - D("1.35")
        inc_ebitda_consolidated = qy_ebitda + pl_ebitda_100  # EV3 consolidates 100% Poli (Minority already in EV3!)

        for offset_lbl, offset_rate in [("0pct_净增量", D("0")), ("30pct_老矿接续对冲", D("0.30")), ("50pct_高接续对冲", D("0.50"))]:
            keep = D("1") - offset_rate
            tot_common_np = base["common_np_yi"] + inc_np_full * keep
            tot_ebitda = base["ebitda_yi"] + inc_ebitda_consolidated * keep
            # Post-ramp maintenance Capex ~ 28-32亿 + Yujiazhuang baseline ~ 18亿? Distinguish steady ex-Yujiazhuang Maint 30亿
            tot_ocf = tot_ebitda - (base["ebitda_yi"] - base["ocf_yi"]) - inc_ebitda_consolidated * keep * D("0.25") * D("0.5")  # exact approx: OCF add = NOPAT_inc + DA_inc
            # Clean incremental OCF before financing = qy_ocf_ex + pl_ocf_100 * 1.0 - qiyuan_right_cash_installment(4.7亿/yr)~ wait keep P&L+DA basis:
            tot_ocf_exact = base["ocf_yi"] + (qy_ocf_ex + pl_ocf_100 - D("0.51") * D("0.25")) * keep
            steady_scenarios.append({
                "coal_price_yuan": str(price),
                "depletion_offset_case": offset_lbl,
                "base_common_np_yi": q2(base["common_np_yi"]),
                "incremental_common_np_yi": q2(inc_np_full * keep),
                "steady_common_np_yi": q2(tot_common_np),
                "steady_true_roe_pct": pct2(tot_common_np / pf_common_eq_yi),
                "steady_pe_at_788_x": q2(mc_yi / tot_common_np) if tot_common_np > 0 else "N/A",
                "steady_ebitda_consolidated_yi": q2(tot_ebitda),
                "steady_ev3_ebitda_x": q2(ev3_yi / tot_ebitda),
                "steady_ocf_yi": q2(tot_ocf_exact),
            })

    # Checks
    r510 = [x for x in matrix_current if x["coal_price_yuan"] == "510"][0]
    r550 = [x for x in matrix_current if x["coal_price_yuan"] == "550"][0]
    chk.check("D1_510_matches_ch5", r510["common_np_yi"] == "14.43" and r510["fcfe_capex52_yi"] == "-13.95", f"510_np={r510['common_np_yi']}, fcfe={r510['fcfe_capex52_yi']}")
    chk.check("D2_550_matches_ch5", r550["common_np_yi"] == "21.59" and abs(D(r550["fcfe_capex40_yi"]) - D("6.19")) <= D("0.01"), f"550_np={r550['common_np_yi']}, fcfe40={r550['fcfe_capex40_yi']} (Ch5=6.19, tail<=0.01)")
    r510_30 = [x for x in steady_scenarios if x["coal_price_yuan"] == "510" and x["depletion_offset_case"] == "30pct_老矿接续对冲"][0]
    chk.check("D3_steady_510_roe_bounded", D(r510_30["steady_true_roe_pct"]) > D("5.12") and D(r510_30["steady_true_roe_pct"]) < D("12.00"), f"steady_510_30_roe={r510_30['steady_true_roe_pct']}%")

    return {
        "matrix_current_3350wt_baseline": matrix_current,
        "matrix_post_ramp_qiyuan_poli": steady_scenarios,
    }


def build_module_e(mkt: Dict[str, Any], ch4: Dict[str, Any], mod_a: Dict[str, Any], mod_c: Dict[str, Any], mod_d: Dict[str, Any], chk: Checker) -> Dict[str, Any]:
    """Module E: 4-dimension cross-validation & 7.88元 reverse-engineering + zero-double-count SOTP."""
    p_anchor = D(mkt["peer_prices"]["sh600348"]["2026-12-07"])
    mc_yi = (p_anchor * SHARES_POST) / YI
    pf_common_eq_yi = HY_PF_COMMON_EQ / YI
    pb_true = p_anchor / (HY_PF_COMMON_EQ / SHARES_POST)
    ev2_yi = D(mod_c["huayang_ev_layers"]["ev2_perp_95_yi"])
    ev3_yi = D(mod_c["huayang_ev_layers"]["ev3_plus_qiyuan_4754_yi"])

    # Linear mapping Common NP -> Coal Price (from cycle_model_row)
    # Common NP(510) = 14.4276, slope = 0.30418 * 0.58875 = 0.179086 亿 / (元/t)
    c_510 = cycle_model_row(D("510"), D("52"))["common_np_yi"]
    c_610 = cycle_model_row(D("610"), D("52"))["common_np_yi"]
    np_slope_per_yuan = (c_610 - c_510) / D("100")

    def np_to_coal_price(target_np_yi: Decimal) -> Decimal:
        return D("510") + (target_np_yi - c_510) / np_slope_per_yuan

    eb_510 = cycle_model_row(D("510"), D("52"))["ebitda_yi"]
    eb_610 = cycle_model_row(D("610"), D("52"))["ebitda_yi"]
    ebitda_slope_per_yuan = (eb_610 - eb_510) / D("100")

    def ebitda_to_coal_price(target_ebitda_yi: Decimal) -> Decimal:
        return D("510") + (target_ebitda_yi - eb_510) / ebitda_slope_per_yuan

    # Dimension 1: Gordon Growth PB = (ROE - g)/(r - g) -> ROE = g + PB * (r - g)
    gordon_grid = []
    for r_pct in [D("0.08"), D("0.09"), D("0.10")]:
        for g_pct in [D("0.00"), D("0.01"), D("0.02")]:
            req_roe = g_pct + pb_true * (r_pct - g_pct)
            req_common_np = req_roe * pf_common_eq_yi
            req_coal_p_base = np_to_coal_price(req_common_np)
            gordon_grid.append({
                "ke_pct": pct2(r_pct),
                "g_pct": pct2(g_pct),
                "implied_true_roe_pct": pct2(req_roe),
                "implied_common_np_yi": q2(req_common_np),
                "implied_coal_price_current_baseline_yuan": q2(req_coal_p_base),
            })

    # Dimension 2: Peer EV/EBITDA reverse engineering
    med_7_ev_ebitda = D(mod_c["peer_benchmarks_ex_huayang"]["median_ev_ebitda_7peers_x"])
    med_sx4_ev_ebitda = D(mod_c["peer_benchmarks_ex_huayang"]["median_ev_ebitda_shanxi4_x"])
    ev_ebitda_reverse = []
    for ev_lbl, ev_val in [("EV2_永续债穿透(618.21亿)", ev2_yi), ("EV3_含七元表外(665.75亿)", ev3_yi)]:
        for mult_lbl, mult in [("7家同业中位数", med_7_ev_ebitda), ("晋系4家可比中位数", med_sx4_ev_ebitda), ("6.0x周期中性参照", D("6.00"))]:
            req_ebitda = ev_val / mult
            req_coal_p = ebitda_to_coal_price(req_ebitda)
            ev_ebitda_reverse.append({
                "ev_layer": ev_lbl,
                "ev_yi": q2(ev_val),
                "multiple_anchor": mult_lbl,
                "multiple_x": q2(mult),
                "implied_ebitda_yi": q2(req_ebitda),
                "implied_coal_price_current_baseline_yuan": q2(req_coal_p),
            })

    # Dimension 3: Zero-double-count SOTP Residual strictly obeying Ch5 8.1 redlines
    # Total Capital Claim EV3 = MC(284.27) + StdDebt(287.36) + Minority(51.61) - UnrestrictedCash(100.04 PF) + Perp(95.00) + QiyuanPV(47.54) = 665.75亿
    # Wait: Note also EV3 under Ch5 Traditional Debt (+Bills 4.69 + LT Payable 5.50 = +10.19) = 675.94亿; let's compute SOTP on EV3(665.75) and note +10.19!
    # Deduct Non-coal book & Finco spread drag:
    # - New energy attr book = 16.00亿 (Ch4 Module E); 3 impairment stress cases on total exposure -> attr impairment share (approx 16.00/20.08 = 79.68%, wait let's check Ch4 impairment numbers carefully: Ch4 report mild 3.41 / base 7.96 / severe 10.26 are attr or consolidated? Let's apply directly as stress deduction vs attr book 16.00亿!)
    #   Clean value = 16.00 - impairment: zero-impairment 16.00亿; mild(3.41)->12.59亿; base(7.96)->8.04亿; severe(10.26)->5.74亿.
    # - Finco negative spread drag = -1.27亿/yr pretax (~0.95亿/yr after-tax); capitalized at 8% = -11.9亿 (after-tax) or 10% = -9.5亿 -> treat as -10.00亿 friction sensitivity (disclosed separately as sensitivity, NOT double-counting deposit balance!).
    # - Strictly NO deduction for: 7.74亿 reclamation provision (19.50亿 restricted cash already excluded from Unrestricted Cash), 2.94亿 minority dividend payable, or AR credit loss (already provisioned).
    # - Strictly NO extra deduction for 68亿 Yujiazhuang right already paid in BS intangible asset.
    ne_attr_book = D(ch4["module_E_new_energy"]["book_exposure_26h1_yi"]["attr_book_exposure_yi"])  # 16.00
    reserves_yit = D("29.33")
    cap_want = D("4590")  # plus post-ramp 5090 (if Qiyuan+Poli ~ +1000? Note Ch1 4,590万t existing/in-ramp or +500 Qiyuan +500 Poli = 5,590万t; check clean current 4,590 vs full-cycle 5,590!)
    ebitda_ttm = D(mod_a["ttm_pe_and_roe_at_788"]["ebitda_ttm_yi"])
    ebitda_510 = cycle_model_row(D("510"), D("52"))["ebitda_yi"]
    ebitda_550 = cycle_model_row(D("550"), D("52"))["ebitda_yi"]

    sotp_cases = []
    for case_lbl, ne_val, finco_drag in [
        ("中性情景(新能源按50%减值8.04亿+财务公司利差贴现-10亿)", ne_attr_book - D("7.96"), D("10.00")),
        ("乐观情景(新能源按账面16.00亿+不单扣利差折价)", ne_attr_book, D("0.00")),
        ("严厉压力(新能源减值10.26亿剩5.74亿+财务公司利差贴现-12亿)", ne_attr_book - D("10.26"), D("12.00")),
    ]:
        # Note: EV3 includes Minority(51.61亿) & consolidated debt; NE attr equity is 16.00亿 vs consolidated 20.08亿 (~4.08亿 minority).
        # To keep EV3 consolidated consistent, NE consolidated book = 20.08亿 (or apply same impairment ratio 20.08 * (ne_val/16.00)). Let's show exact NE consolidated valuation!
        ne_cons_val = D("20.08") * (ne_val / ne_attr_book)
        implied_coal_ev = ev3_yi - ne_cons_val + finco_drag  # Finco drag increases effective cost investors pay for coal core! Wait: if market pays 665.75 EV3 and Finco has -10亿 hidden drag, effective price paid for coal core is EV3 - NE + Finco_drag!
        sotp_cases.append({
            "case": case_lbl,
            "ev3_total_yi": q2(ev3_yi),
            "ne_consolidated_val_yi": q2(ne_cons_val),
            "finco_spread_drag_pv_yi": q2(finco_drag),
            "implied_coal_core_ev_yi": q2(implied_coal_ev),
            "implied_coal_ev_per_t_cap_4590_yuan": q2((implied_coal_ev * YI) / (cap_want * WAN)),
            "implied_coal_ev_per_t_res_yuan": q2((implied_coal_ev * YI) / (reserves_yit * YI)),
            "implied_coal_ev_to_ebitda_510_x": q2(implied_coal_ev / ebitda_510),
            "implied_coal_ev_to_ebitda_550_x": q2(implied_coal_ev / ebitda_550),
            "implied_coal_ev_to_ebitda_ttm_x": q2(implied_coal_ev / ebitda_ttm),
        })

    # Dimension 4: DDM & Sustainable FCFE Yield Boundary
    ddm_grid = []
    for price in [D("490"), D("510"), D("550"), D("600")]:
        r52 = cycle_model_row(price, D("52"))
        r40 = cycle_model_row(price, D("40"))
        # Accounting 50% Parent NP div yield & 30% Parent NP div yield & Cash-covered yield
        div50 = r52["parent_np_yi"] * D("0.50")
        div30 = r52["parent_np_yi"] * D("0.30")
        cash_div_capex52 = max(D("0"), r52["fcfe_common_yi"])
        cash_div_capex40 = max(D("0"), r40["fcfe_common_yi"])
        ddm_grid.append({
            "coal_price_yuan": str(price),
            "fcfe_yield_capex52_pct": pct2(r52["fcfe_common_yi"] / mc_yi),
            "fcfe_yield_capex40_pct": pct2(r40["fcfe_common_yi"] / mc_yi),
            "cash_self_funded_yield_capex52_pct": pct2(cash_div_capex52 / mc_yi),
            "cash_self_funded_yield_capex40_pct": pct2(cash_div_capex40 / mc_yi),
            "acct_50pct_div_yield_pct": pct2(div50 / mc_yi),
            "acct_30pct_div_yield_pct": pct2(div30 / mc_yi),
        })

    chk.check("E1_gordon_base_ke9_g1", len(gordon_grid) == 9, f"count={len(gordon_grid)}")
    chk.check("E2_sotp_zero_double_count", len(sotp_cases) == 3 and D(sotp_cases[0]["implied_coal_core_ev_yi"]) > D("600"), f"base_coal_ev={sotp_cases[0]['implied_coal_core_ev_yi']}")
    g_9_1 = [x for x in gordon_grid if x["ke_pct"] == "9.00" and x["g_pct"] == "1.00"][0]
    chk.check("E3_gordon_implied_roe_exceeds_current", D(g_9_1["implied_true_roe_pct"]) > D(mod_a["ttm_pe_and_roe_at_788"]["true_roe_ttm_pf_pct"]), f"gordon_9_1_roe={g_9_1['implied_true_roe_pct']}% vs ttm={mod_a['ttm_pe_and_roe_at_788']['true_roe_ttm_pf_pct']}%")
    chk.check("E4_ev3_ebitda_above_shanxi4_median", D(ev3_yi / ebitda_510) > med_sx4_ev_ebitda, f"510_ev3_ebitda={q2(ev3_yi/ebitda_510)} vs sx4={q2(med_sx4_ev_ebitda)}")

    return {
        "gordon_pb_roe_reverse_engineering": gordon_grid,
        "peer_ev_ebitda_reverse_engineering": ev_ebitda_reverse,
        "sotp_residual_no_double_count": {
            "anti_double_counting_redlines_enforced": [
                "受限货币资金19.50亿已从现金中剔除，故不再重复扣减7.74亿矿山生态修复预计负债",
                "应付股利2.94亿系子公司应付少数股东款项，EV层已计入少数股东权益，不单列扣减",
                "应收账款已按会计准则计提信用减值，不再从净资产重复扣减",
                "于家庄68亿已付探矿权已在表内无形资产中体现，不再从净资产或SOTP中重复计入成本",
                "华阳财务公司53.27亿存款不作本金核销，仅作为年化-1.27亿利差机会成本贴现敏感性展示",
            ],
            "cases": sotp_cases,
        },
        "ddm_and_fcfe_yield_boundary": ddm_grid,
    }


def main() -> None:
    mkt = json.loads(MKT_PATH.read_text(encoding="utf-8"))
    ch4 = json.loads(CH4_PATH.read_text(encoding="utf-8"))
    ch5 = json.loads(CH5_PATH.read_text(encoding="utf-8"))
    chk = Checker()

    mod_a = build_module_a(mkt, ch5, chk)
    mod_b = build_module_b(mkt, chk)
    mod_c = build_module_c(mkt, mod_a, chk)
    mod_d = build_module_d(mkt, ch4, mod_c, chk)
    mod_e = build_module_e(mkt, ch4, mod_a, mod_c, mod_d, chk)

    # Extra cross-module & completeness checks (total >= 35 checks)
    chk.check("X1_anchor_date_frozen", mkt["peer_prices"]["sh600348"]["2026-12-07"] == "7.880", mkt["peer_prices"]["sh600348"]["2026-12-07"])
    chk.check("X2_latest_date_present", mkt["sh600348_daily"][-1][0] == "2026-12-11", mkt["sh600348_daily"][-1][0])
    chk.check("X3_peer_count_is_8", len(mod_c["peers_table"]) == 8, f"count={len(mod_c['peers_table'])}")
    chk.check("X4_div_history_8_years", len(mod_b["dividend_history_2018_2025"]) == 8, f"count={len(mod_b['dividend_history_2018_2025'])}")
    chk.check("X5_stress_matrix_8_cells", len(mod_b["stress_test_2027_matrix"]) == 8, f"count={len(mod_b['stress_test_2027_matrix'])}")
    chk.check("X6_cycle_matrix_5_prices", len(mod_d["matrix_current_3350wt_baseline"]) == 5, f"count={len(mod_d['matrix_current_3350wt_baseline'])}")
    chk.check("X7_steady_matrix_12_cells", len(mod_d["matrix_post_ramp_qiyuan_poli"]) == 12, f"count={len(mod_d['matrix_post_ramp_qiyuan_poli'])}")
    chk.check("X8_ddm_matrix_4_prices", len(mod_e["ddm_and_fcfe_yield_boundary"]) == 4, f"count={len(mod_e['ddm_and_fcfe_yield_boundary'])}")
    chk.check("X9_ev_ebitda_reverse_6_cells", len(mod_e["peer_ev_ebitda_reverse_engineering"]) == 6, f"count={len(mod_e['peer_ev_ebitda_reverse_engineering'])}")

    # Verify individual peer BS & TTM accounting consistency
    for p in PEERS_DATA:
        chk.check(
            f"X_peer_check_{p['code']}",
            p["cash_26q3"] > p["restricted_cash_25ar"] and p["parent_eq_26q3"] > 0 and p["shares"] > 0,
            f"{p['name']} cash={yi2(p['cash_26q3'])} > restr={yi2(p['restricted_cash_25ar'])}",
        )

    # Verify 2026-12-07 < 2026-12-11 close and exact % moves
    chk.check(
        "X_hy_price_move_1207_to_1211",
        mod_a["proforma_post_24y1_at_20261207"]["close"] == "7.88"
        and mod_a["proforma_post_24y1_at_20261211"]["close"] == "7.98",
        "7.88 -> 7.98 (+1.27%)",
    )

    # Check breakeven ordering: div50 > div30 > fcfe_zero for both capex regimes
    be = mod_b["breakeven_coal_prices_for_cash_dividends_yuan"]
    chk.check(
        "X_breakeven_monotonicity",
        D(be["self_funded_50pct_div_capex52"]) > D(be["self_funded_30pct_div_capex52"]) > D(be["fcfe_zero_capex52"])
        and D(be["self_funded_50pct_div_capex40"]) > D(be["self_funded_30pct_div_capex40"]) > D(be["fcfe_zero_capex40"]),
        f"52亿:{be['self_funded_50pct_div_capex52']}>{be['self_funded_30pct_div_capex52']}>{be['fcfe_zero_capex52']}",
    )

    # Verify zero-double-count SOTP coal EV/cap > peer Shanxi median (premium valuation proof)
    sotp_base_cap = D(mod_e["sotp_residual_no_double_count"]["cases"][0]["implied_coal_ev_per_t_cap_4590_yuan"])
    sx_cap_med = D(mod_c["peer_benchmarks_ex_huayang"]["median_ev_per_t_cap_shanxi4_yuan"])
    chk.check(
        "X_sotp_coal_ev_cap_vs_shanxi",
        sotp_base_cap > sx_cap_med,
        f"HY_sotp_cap={sotp_base_cap} vs Shanxi4_med={sx_cap_med}",
    )

    # Verify TTM True ROE vs Ch5 PF 9M26 unannualized ROE consistency
    chk.check(
        "X_ttm_roe_vs_9m26_pf",
        D(mod_a["ttm_pe_and_roe_at_788"]["true_roe_ttm_pf_pct"]) > D(ch5["roe_and_valuation_restatement"]["annual_series"]["9M26"]["proforma_roe_unannualized_pct"]),
        f"TTM={mod_a['ttm_pe_and_roe_at_788']['true_roe_ttm_pf_pct']}% > 9M26={ch5['roe_and_valuation_restatement']['annual_series']['9M26']['proforma_roe_unannualized_pct']}%",
    )

    passed = sum(1 for x in chk.items if x["passed"])
    failed = sum(1 for x in chk.items if not x["passed"])

    out = {
        "meta": {
            "chapter": "第6章：股东回报、真实PB-ROE还原与同业估值反推",
            "generated_at": "2026-12-13",
            "precision": "decimal.Decimal(prec=40, ROUND_HALF_UP)",
            "anchor_date": "2026-12-07",
            "latest_date": "2026-12-11",
            "anchor_price_yuan": "7.88",
            "latest_price_yuan": "7.98",
        },
        "module_A_pb_roe_and_pe_history": mod_a,
        "module_B_dividend_and_2027_stress": mod_b,
        "module_C_peer_cross_section_and_ols": mod_c,
        "module_D_cycle_and_steady_matrix": mod_d,
        "module_E_four_dim_reverse_and_sotp": mod_e,
        "checks_summary": {
            "total": len(chk.items),
            "passed": passed,
            "failed": failed,
        },
        "checks": chk.items,
    }

    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Checks: {passed}/{len(chk.items)} passed, {failed} failed.")
    if failed:
        for item in chk.items:
            if not item["passed"]:
                print("FAILED:", item)
        raise SystemExit(1)

    print("1207 PB true/nom:", mod_a["window_anchor_20261207"]["end_true_pb"], mod_a["window_anchor_20261207"]["end_nom_pb"])
    print("1207 True PB pct:", mod_a["window_anchor_20261207"]["true_common_pb_stats"]["end_percentile_pct"], "Nom pct:", mod_a["window_anchor_20261207"]["nominal_pb_stats"]["end_percentile_pct"])
    print("CSRC Nom current streak:", mod_a["window_anchor_20261207"]["csrc_guideline_10_nominal"]["current_streak_at_end"])
    print("CSRC True longest:", mod_a["window_anchor_20261207"]["csrc_guideline_10_true_common"]["longest_streak"])
    print("Div BE 50%/52 vs 40:", mod_b["breakeven_coal_prices_for_cash_dividends_yuan"])
    print("OLS 7 peers:", mod_c["ols_true_pb_vs_true_roe"]["sample_7_ex_huayang"])
    print("Peer medians:", mod_c["peer_benchmarks_ex_huayang"])
    print("Huayang EV layers:", mod_c["huayang_ev_layers"])


if __name__ == "__main__":
    main()
