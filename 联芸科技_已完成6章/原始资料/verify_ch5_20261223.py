#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
联芸科技（688449.SH）第五章纯标准库 28 位 Decimal 零残差校验脚本
主题：实控人治理、海康筹码、“定增抽水 vs 贷款回购”与总经理突变审计
100% 自包含（零 /tmp 依赖、零第三方依赖），生成：
  联芸科技_第五章治理筹码定增回购与高管换防复算_20261223.json
"""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = Decimal


def q(val: Decimal, places: str = "0.0001") -> str:
    return str(val.quantize(D(places), rounding=ROUND_HALF_UP))


def qf(val: Decimal, places: str = "0.0001") -> float:
    return float(val.quantize(D(places), rounding=ROUND_HALF_UP))


def main() -> None:
    assertions_passed = 0
    assertions_failed = 0
    assertion_log: list[dict] = []

    def check(name: str, cond: bool, detail: str = "") -> None:
        nonlocal assertions_passed, assertions_failed
        if cond:
            assertions_passed += 1
            assertion_log.append({"name": name, "ok": True, "detail": detail})
        else:
            assertions_failed += 1
            assertion_log.append({"name": name, "ok": False, "detail": detail})
            print(f"[FAIL] {name}: {detail}")

    def close(name: str, a: Decimal, b: Decimal, tol: Decimal = D("0.01")) -> None:
        diff = abs(a - b)
        check(name, diff <= tol, f"a={a}, b={b}, diff={diff}, tol={tol}")

    # =========================================================================
    # 0. 冻结截面锚（严格对齐立项与第 1-4 章）
    # =========================================================================
    REF_DATE = date(2026, 12, 22)
    CLOSE_PRICE = D("35.95")            # 2026-12-22 全日收盘价（元）
    HIGH_52W = D("93.80")               # 2026-05-21 不复权高点（元）
    LOW_52W = D("31.10")                # 2026-11-26 不复权低点（元）
    IPO_PRICE = D("11.25")              # 2024-11-29 发行价（元）
    LISTING_6M_LOW = D("35.90")         # 上市后 6 个月内不复权日线最低价（P2 区间低点）
    USD_CNY = D("6.7060")               # CFETS 2026-12-22 9:15 中间价

    SHARES_PRE_IPO = D("360000000")     # 发行前总股本（股）
    SHARES_IPO_NEW = D("100000000")     # IPO 新发股本（股）
    SHARES_TOTAL = D("460000000")       # 现行总股本（股）
    CONV_PRE_TO_POST = SHARES_PRE_IPO / SHARES_TOTAL

    check("IPO 总股本闭环", SHARES_PRE_IPO + SHARES_IPO_NEW == SHARES_TOTAL)
    MCAP_YUAN = SHARES_TOTAL * CLOSE_PRICE
    MCAP_YI = MCAP_YUAN / D("100000000")
    close("总市值 = 165.3700 亿元", MCAP_YI, D("165.3700"), D("0.0001"))

    EQUITY_26Q3_YI = D("22.5714")       # 2026-09-30 归母净资产（亿元）
    BVPS_26Q3 = EQUITY_26Q3_YI * D("100000000") / SHARES_TOTAL
    close("26Q3 BVPS ≈ 4.9068", BVPS_26Q3, D("4.9068"), D("0.0002"))
    EV_CORE_YI = D("156.7433")

    # 营收与扣非净利锚（万元）
    REV_FY24_WAN = D("117378.39")
    REV_FY25_WAN = D("132712.94")
    REV_9M26_WAN = D("136908.61")
    REV_25Q4_WAN = D("40625.50")
    REV_26Q3_WAN = D("51497.67")
    REV_TTM_WAN = D("177534.11")
    close("TTM 营收 = FY25 + 9M26 - 9M25（交叉核对）", REV_TTM_WAN, REV_9M26_WAN + REV_25Q4_WAN, D("0.05"))

    KF_FY23_WAN = D("3104.58")          # 扣非归母净利（万元，招股书/2024AR口径）
    KF_FY24_WAN = D("4406.87")
    KF_FY25_WAN = D("10154.78")
    KF_9M26_WAN = D("7005.87")
    KF_TTM_WAN = D("10946.00")

    IPO_NET_PROCEEDS_WAN = D("103337.00")  # 立项锚：10.3337 亿元（2026H1 募资专项报告口径）
    PP_TARGET_WAN = D("206167.60")         # 2026 定增募集说明书申报稿 p.5
    PP_MAX_SHARES = D("46000000")          # 10% 硬上限

    # =========================================================================
    # 模块 1｜表决权 vs 经济穿透权（现金流权）与杠杆倍数
    # =========================================================================
    S_HONGLING = D("87400432")
    S_FANG_DIRECT = D("30263308")
    S_TONGJIN = D("30263308")
    S_XINXIANG = D("14868817")
    S_FANG_BLOC = S_HONGLING + S_FANG_DIRECT + S_TONGJIN + S_XINXIANG

    S_HIK_DIGITAL = D("80751886")       # 杭州海康威视数字技术股份有限公司
    S_HIK_TECH = D("53828336")          # 杭州海康威视科技有限公司（海康全资子）
    S_HIK_BLOC = S_HIK_DIGITAL + S_HIK_TECH

    check("实控人阵营股数 = 162,795,865", S_FANG_BLOC == D("162795865"), str(S_FANG_BLOC))
    check("海康阵营股数 = 134,580,222", S_HIK_BLOC == D("134580222"), str(S_HIK_BLOC))

    # 平台出资比例核验（招股书 p.62-64）
    HL_TOTAL_CAP = D("722.5")           # 弘菱投资实收资本（万元）
    HL_LINGQI = D("583.25")
    HL_FANG_XL = D("83.25")
    HL_ZHAO_LY = D("56.00")
    close("弘菱出资闭环", HL_LINGQI + HL_FANG_XL + HL_ZHAO_LY, HL_TOTAL_CAP, D("0.0001"))

    TJ_TOTAL_CAP = D("390.00")          # 同进投资实收资本（万元）
    TJ_LINGQI = D("49.40")
    TJ_XU_W = D("91.00")
    TJ_CHEN_BJ = D("65.00")
    TJ_LI_GY = D("46.80")
    TJ_WANG_CL = D("23.40")
    TJ_LIANG_L = D("15.60")
    TJ_CHEN_ZL = D("13.00")
    TJ_QIAN_XF = D("5.20")
    TJ_OTHER11 = D("80.60")
    close("同进出资闭环",
          TJ_LINGQI + TJ_XU_W + TJ_CHEN_BJ + TJ_LI_GY + TJ_WANG_CL + TJ_LIANG_L + TJ_CHEN_ZL + TJ_QIAN_XF + TJ_OTHER11,
          TJ_TOTAL_CAP, D("0.0001"))

    XX_TOTAL_CAP = D("1385.00")         # 芯享投资实收资本（万元）
    XX_LINGQI = D("0.1385")
    XX_HONGQING = D("348.00")
    XX_HONGFENG = D("209.00")
    XX_HONGMING = D("172.00")
    XX_HONGYUE = D("408.00")
    XX_HONGYI = D("157.8615")
    XX_XIANGYU = D("90.00")
    close("芯享出资闭环",
          XX_LINGQI + XX_HONGQING + XX_HONGFENG + XX_HONGMING + XX_HONGYUE + XX_HONGYI + XX_XIANGYU,
          XX_TOTAL_CAP, D("0.0001"))

    # 方小玲经济穿透（通过 100% 控制的聆奇/聆祺科技穿透）
    ECON_FANG_HL = S_HONGLING * (HL_LINGQI / HL_TOTAL_CAP)
    ECON_FANG_TJ = S_TONGJIN * (TJ_LINGQI / TJ_TOTAL_CAP)
    ECON_FANG_XX = S_XINXIANG * (XX_LINGQI / XX_TOTAL_CAP)
    ECON_FANG_TOTAL = S_FANG_DIRECT + ECON_FANG_HL + ECON_FANG_TJ + ECON_FANG_XX

    # 与招股书 p.79 发行前间接比例双口径比对
    P79_HL_PRE = D("0.195987")
    P79_TJ_PRE = D("0.010648")
    P79_XX_PRE = D("0.000004")
    close("方小玲弘菱穿透 vs 招股书 p.79 双口径",
          ECON_FANG_HL / SHARES_TOTAL, P79_HL_PRE * CONV_PRE_TO_POST, D("0.00001"))
    close("方小玲同进穿透 vs 招股书 p.79 双口径",
          ECON_FANG_TJ / SHARES_TOTAL, P79_TJ_PRE * CONV_PRE_TO_POST, D("0.00001"))
    close("方小玲芯享穿透 vs 招股书 p.79 双口径",
          ECON_FANG_XX / SHARES_TOTAL, P79_XX_PRE * CONV_PRE_TO_POST, D("0.00001"))

    VOTING_FANG_PCT = S_FANG_BLOC / SHARES_TOTAL * D("100")
    ECON_FANG_PCT = ECON_FANG_TOTAL / SHARES_TOTAL * D("100")
    FANG_LEVERAGE = VOTING_FANG_PCT / ECON_FANG_PCT
    VOTING_PREMIUM_PCT = VOTING_FANG_PCT - ECON_FANG_PCT

    HIK_PCT = S_HIK_BLOC / SHARES_TOTAL * D("100")
    HIK_VS_FANG_ECON_GAP_PCT = HIK_PCT - ECON_FANG_PCT
    HIK_VS_FANG_ECON_GAP_SH = S_HIK_BLOC - ECON_FANG_TOTAL
    HIK_VS_FANG_VOTE_GAP_PCT = HIK_PCT - VOTING_FANG_PCT
    HIK_VS_FANG_VOTE_GAP_SH = S_HIK_BLOC - S_FANG_BLOC

    check("海康经济权益 > 方小玲经济权益", HIK_VS_FANG_ECON_GAP_PCT > D("6"), f"+{q(HIK_VS_FANG_ECON_GAP_PCT)} pct")
    check("方小玲表决权 > 海康表决权", VOTING_FANG_PCT > HIK_PCT, f"+{q(VOTING_FANG_PCT - HIK_PCT)} pct")
    close("控制权-现金流权分离杠杆 ≈ 1.5556x", FANG_LEVERAGE, D("1.5556"), D("0.001"))
    close("方小玲阵营表决权 ≈ 35.3904%", VOTING_FANG_PCT, D("35.3904"), D("0.001"))
    close("海康表决权 ≈ 29.2566%", HIK_PCT, D("29.2566"), D("0.001"))
    close("方小玲经济穿透 ≈ 22.7508%", ECON_FANG_PCT, D("22.7508"), D("0.001"))

    # 核心高管、核心技术人员及亲属间接穿透（基于招股书 p.79 发行前间接比例 * 360,000,000）
    # 注：按 360M 股还原后与平台出资比例核对一致
    exec_p79_rows = [
        ("方雪玲", "实控人之妹（弘菱 11.5225%）", [("弘菱", D("0.027974"))]),
        ("赵凌云", "弘菱自然人 LP（7.7509%）", []),  # 招股书 p.62 出资额直接算
        ("许伟", "副总/核心技术（同进 23.3333%）", [("同进", D("0.019612"))]),
        ("陈炳军", "新任总经理/拟任董事（同进+弘风）", [("同进", D("0.014014")), ("弘风", D("0.003132"))]),
        ("李国阳", "离任总经理（同进+弘明，另行任用）", [("同进", D("0.010088")), ("弘明", D("0.000142"))]),
        ("王琛銮", "核心技术人员（同进 6.0000%）", [("同进", D("0.005044"))]),
        ("朱建银", "核心技术人员（苏州联芸总经理/弘清）", [("弘清", D("0.003808"))]),
        ("梁力", "前监事/综合管理总监（同进+弘清+弘溢）", [("同进", D("0.003363")), ("弘清", D("0.000268")), ("弘溢", D("0.000108"))]),
        ("王英", "新任职工董事/副总/核心技术（弘月）", [("弘月", D("0.003705"))]),
        ("陈正亮", "核心技术人员（同进 3.3333%）", [("同进", D("0.002799"))]),
        ("钱晓飞", "新任副总/董秘/CFO（同进+享域）", [("同进", D("0.001118")), ("享域", D("0.001270"))]),
        ("陈军", "核心技术人员（弘月）", [("弘月", D("0.002386"))]),
    ]

    exec_table: list[dict] = []
    for name, role, parts in exec_p79_rows:
        if name == "赵凌云":
            shares_ind = S_HONGLING * (HL_ZHAO_LY / HL_TOTAL_CAP)
            pre_pct = shares_ind / SHARES_PRE_IPO * D("100")
        else:
            pre_ratio = sum((r for _, r in parts), D("0"))
            shares_ind = pre_ratio * SHARES_PRE_IPO
            pre_pct = pre_ratio * D("100")
        post_pct = shares_ind / SHARES_TOTAL * D("100")
        val_wan = shares_ind * CLOSE_PRICE / D("10000")
        val_peak_wan = shares_ind * HIGH_52W / D("10000")
        exec_table.append({
            "name": name,
            "role": role,
            "pre_ipo_pct": qf(pre_pct, "0.0001"),
            "approx_shares": int(shares_ind.quantize(D("1"), rounding=ROUND_HALF_UP)),
            "approx_shares_wan": qf(shares_ind / D("10000"), "0.01"),
            "post_ipo_pct": qf(post_pct, "0.0001"),
            "mcap_at_35_95_wan": qf(val_wan, "0.01"),
            "mcap_at_93_80_wan": qf(val_peak_wan, "0.01"),
        })

    # 用合伙平台精确出资比例交叉验算几位核心人物股数
    by_name = {r["name"]: D(str(r["approx_shares"])) for r in exec_table}
    close("方雪玲出资额交叉验算", by_name["方雪玲"], S_HONGLING * (HL_FANG_XL / HL_TOTAL_CAP), D("5000"))
    close("许伟同进出资交叉验算", by_name["许伟"], S_TONGJIN * (TJ_XU_W / TJ_TOTAL_CAP), D("5000"))
    close("陈炳军同进+弘风交叉验算",
          by_name["陈炳军"],
          S_TONGJIN * (TJ_CHEN_BJ / TJ_TOTAL_CAP) + S_XINXIANG * (XX_HONGFENG / XX_TOTAL_CAP) * D("0.5025"),
          D("5000"))
    close("李国阳同进+弘明交叉验算",
          by_name["李国阳"],
          S_TONGJIN * (TJ_LI_GY / TJ_TOTAL_CAP) + S_XINXIANG * (XX_HONGMING / XX_TOTAL_CAP) * D("0.027753"),
          D("5000"))
    close("王英弘月交叉验算",
          by_name["王英"],
          S_XINXIANG * (XX_HONGYUE / XX_TOTAL_CAP) * D("0.304537"),
          D("5000"))
    close("钱晓飞同进+享域交叉验算",
          by_name["钱晓飞"],
          S_TONGJIN * (TJ_QIAN_XF / TJ_TOTAL_CAP) + S_XINXIANG * (XX_XIANGYU / XX_TOTAL_CAP) * D("0.473118"),
          D("5000"))
    # 检查几位核心高管现价市值（万元）
    by_mcap = {r["name"]: D(str(r["mcap_at_35_95_wan"])) for r in exec_table}
    check("陈炳军现价间接市值 > 2.2 亿", by_mcap["陈炳军"] > D("22000"), str(by_mcap["陈炳军"]))
    check("李国阳现价间接市值 > 1.3 亿", by_mcap["李国阳"] > D("13000"), str(by_mcap["李国阳"]))
    check("许伟现价间接市值 > 2.5 亿", by_mcap["许伟"] > D("25000"), str(by_mcap["许伟"]))
    check("王英现价间接市值 ≈ 4,795 万", abs(by_mcap["王英"] - D("4795")) < D("20"), str(by_mcap["王英"]))
    check("钱晓飞现价间接市值 ≈ 3,091 万", abs(by_mcap["钱晓飞"] - D("3091")) < D("20"), str(by_mcap["钱晓飞"]))

    # =========================================================================
    # 模块 2｜2027-11-29 双重治理悬崖、延锁条款与定增后控制权安全垫
    # =========================================================================
    KF_DECLINE_50_THRESHOLD_WAN = KF_FY23_WAN * D("0.5")
    FY24_VS_FY23_PCT = (KF_FY24_WAN / KF_FY23_WAN - D("1")) * D("100")
    FY25_VS_FY23_PCT = (KF_FY25_WAN / KF_FY23_WAN - D("1")) * D("100")
    FY26_9M_VS_FY23_PCT = (KF_9M26_WAN / KF_FY23_WAN) * D("100")
    Q4_26_MAX_LOSS_BEFORE_LOCK_EXT_WAN = KF_DECLINE_50_THRESHOLD_WAN - KF_9M26_WAN  # 负值代表最大允许亏损

    check("6 个月破发延锁未触发（35.90 > 11.25）", LISTING_6M_LOW > IPO_PRICE)
    check("FY24 扣非未触发延锁", KF_FY24_WAN > KF_DECLINE_50_THRESHOLD_WAN)
    check("FY25 扣非未触发延锁", KF_FY25_WAN > KF_DECLINE_50_THRESHOLD_WAN)
    check("9M26 扣非已远超 50% 门槛", KF_9M26_WAN > KF_DECLINE_50_THRESHOLD_WAN)
    close("26Q4 触发延锁需单季扣非亏超 -5,453.58 万", Q4_26_MAX_LOSS_BEFORE_LOCK_EXT_WAN, D("-5453.58"), D("0.05"))

    # 定增满发 4,600 万股（10%）后控制权稀释
    SHARES_POST_PP = SHARES_TOTAL + PP_MAX_SHARES  # 5.06 亿股
    FANG_VOTE_POST_PP_PCT = S_FANG_BLOC / SHARES_POST_PP * D("100")
    FANG_ECON_POST_PP_PCT = ECON_FANG_TOTAL / SHARES_POST_PP * D("100")
    HIK_POST_PP_PCT = S_HIK_BLOC / SHARES_POST_PP * D("100")
    VOTE_GAP_PRE_PP = VOTING_FANG_PCT - HIK_PCT
    VOTE_GAP_POST_PP = FANG_VOTE_POST_PP_PCT - HIK_POST_PP_PCT
    SINGLE_NEW_MAX_PCT = PP_MAX_SHARES / SHARES_POST_PP * D("100")

    close("定增后总股本 = 5.06 亿", SHARES_POST_PP, D("506000000"), D("0"))
    close("定增后方小玲表决权 ≈ 32.1731%", FANG_VOTE_POST_PP_PCT, D("32.1731"), D("0.001"))
    close("定增后海康表决权 ≈ 26.5969%", HIK_POST_PP_PCT, D("26.5969"), D("0.001"))
    close("控股权安全垫由 6.1338 pct 收窄至 5.5762 pct", VOTE_GAP_POST_PP, D("5.5762"), D("0.001"))
    close("定增满发新股东占发行后 9.0909%", SINGLE_NEW_MAX_PCT, D("9.0909"), D("0.001"))

    # 关键日历时间窗精确天数
    d_li_resign = date(2026, 11, 10)  # 公告载明离任时间 2026-11-10
    milestones = [
        ("同进一期 5 年服务期满（注：改自2022-01-04起5年）", date(2027, 1, 4)),
        ("同进二期 & 芯享一期 5 年服务期满", date(2027, 1, 31)),
        ("盛合晶微 304.88 万股战配解禁", date(2027, 4, 21)),
        ("海康/实控人 6 个月无减持承诺到期（自11-24起）", date(2027, 5, 24)),
        ("芯享二期 5 年服务期满", date(2027, 6, 15)),
        ("20.62 亿定增证监会批复 12 个月到期", date(2027, 8, 20)),
        ("芯享三期 5 年服务期满", date(2027, 8, 20)),
        ("实控人/平台 35.39% 解禁 + 海康不谋求控制权承诺到期", date(2027, 11, 29)),
        ("方小玲/海康首发锁满后两年减持承诺窗口结束", date(2029, 11, 29)),
    ]
    calendar_table = []
    for label, dt in milestones:
        days_from_ref = (dt - REF_DATE).days
        days_from_li = (dt - d_li_resign).days
        calendar_table.append({
            "event": label,
            "date": dt.isoformat(),
            "days_from_2026_12_22": days_from_ref,
            "days_from_li_resign_2026_11_10": days_from_li,
        })
    check("李国阳离任距同进一期满期 = 55 天", (date(2027, 1, 4) - d_li_resign).days == 55,
          str((date(2027, 1, 4) - d_li_resign).days))
    check("李国阳离任距同进二期/芯享一期满期 = 82 天", (date(2027, 1, 31) - d_li_resign).days == 82,
          str((date(2027, 1, 31) - d_li_resign).days))
    check("定增批复距基准日 = 241 天", (date(2027, 8, 20) - REF_DATE).days == 241,
          str((date(2027, 8, 20) - REF_DATE).days))
    check("2027-11-29 大解禁距基准日 = 342 天", (date(2027, 11, 29) - REF_DATE).days == 342,
          str((date(2027, 11, 29) - REF_DATE).days))

    # =========================================================================
    # 模块 3｜筹码结构、三批解禁与 Pre-IPO 成本锚暴利倍数
    # =========================================================================
    L_NO_LOCK = D("65097497")           # 首发无锁流通股
    L_6M = D("4902503")                 # 2025-05-29 解禁网下比例限售
    L_12M_PRE = D("197204135")          # 2025-12-01 解禁首发限售（11名）
    L_12M_STRAT = D("26000000")         # 2025-12-01 解禁战配（7名）
    L_24M_CSC = D("4000000")            # 2026-11-30 解禁中信建投投资
    L_36M_CTRL = S_FANG_BLOC            # 2027-11-29 解禁实控人及平台

    check("四批解禁 + 首发无锁 = 460,000,000 股",
          L_NO_LOCK + L_6M + L_12M_PRE + L_12M_STRAT + L_24M_CSC + L_36M_CTRL == SHARES_TOTAL,
          str(L_NO_LOCK + L_6M + L_12M_PRE + L_12M_STRAT + L_24M_CSC + L_36M_CTRL))
    check("首发限售合计 = 394,902,503 股",
          L_6M + L_12M_PRE + L_12M_STRAT + L_24M_CSC + L_36M_CTRL == D("394902503"))
    check("2025-12-01 解禁合计 = 223,204,135 股",
          L_12M_PRE + L_12M_STRAT == D("223204135"))
    check("2026-11-30 后无限售流通股 = 297,204,135 股（对齐回购报告书 p.5）",
          SHARES_TOTAL - L_36M_CTRL == D("297204135"))

    # 2025-12-01 首发限售 11 名 + 战配 7 名逐户勾稽
    unlock_12m_pre_list = [
        D("80751886"), D("53828336"), D("15428587"), D("1714265"), D("17267033"),
        D("225663"), D("13994157"), D("2623930"), D("6122469"), D("1749270"), D("3498539"),
    ]
    unlock_12m_strat_list = [
        D("10212766"), D("7399274"), D("3744681"), D("2600726"), D("680851"), D("680851"), D("680851"),
    ]
    check("11 名首发限售明细加总 = 197,204,135", sum(unlock_12m_pre_list, D("0")) == L_12M_PRE)
    check("7 名战配限售明细加总 = 26,000,000", sum(unlock_12m_strat_list, D("0")) == L_12M_STRAT)

    # 真实活跃自由流通盘（剔除实控人锁仓、海康系未动、西藏远识未动）
    S_TIBET_YS = D("15428587")
    TRUE_FREE_FLOAT = SHARES_TOTAL - L_36M_CTRL - S_HIK_BLOC - S_TIBET_YS
    TRUE_FREE_FLOAT_PCT = TRUE_FREE_FLOAT / SHARES_TOTAL * D("100")
    TRUE_FREE_FLOAT_MCAP_YI = TRUE_FREE_FLOAT * CLOSE_PRICE / D("100000000")
    close("真实活跃自由流通盘 = 147,195,326 股", TRUE_FREE_FLOAT, D("147195326"), D("0"))
    close("真实活跃自由流通比例 ≈ 31.9990%", TRUE_FREE_FLOAT_PCT, D("31.9990"), D("0.001"))
    close("真实活跃流通市值 ≈ 52.9167 亿", TRUE_FREE_FLOAT_MCAP_YI, D("52.9167"), D("0.001"))

    # 若再剔除信悦科技（1,714,265 未减持，26Q3 仍持）、长存余股（4,552,766）、国新余股（4,315,503）之极窄盘面参考
    NARROW_FLOAT = TRUE_FREE_FLOAT - D("1714265") - D("4552766") - D("4315503")
    NARROW_FLOAT_PCT = NARROW_FLOAT / SHARES_TOTAL * D("100")
    check("极窄活跃盘约 29.70%", abs(NARROW_FLOAT_PCT - D("29.70")) < D("0.05"), q(NARROW_FLOAT_PCT))

    # Pre-IPO 成本锚与暴利倍数
    # 2019-12 增资：国新+新业+西藏鸿胤+辰途6+辰途7+正海+毓芊 = 26,000 万元
    SH_2019_12 = (D("17267033") + D("225663") + D("13994157") + D("2623930") +
                  D("6122469") + D("3498539") + D("1749270"))
    COST_2019_12_PER_SH = D("260000000") / SH_2019_12
    # 2021-12 增资：西藏远识 13,500 万 + 信悦 1,500 万 = 15,000 万
    SH_2021_12 = D("15428587") + D("1714265")
    COST_2021_12_PER_SH = D("150000000") / SH_2021_12
    # 2019-04 芯享底层注册增资：1,385 万 / 14,868,817 股
    COST_XINXIANG_REG = D("13850000") / S_XINXIANG

    close("2019-12 增资合计 45,481,061 股", SH_2019_12, D("45481061"), D("0"))
    close("2019-12 增资成本 ≈ 5.7167 元/股", COST_2019_12_PER_SH, D("5.7167"), D("0.001"))
    close("2021-12 增资合计 17,142,852 股", SH_2021_12, D("17142852"), D("0"))
    close("2021-12 增资成本 ≈ 8.7500 元/股", COST_2021_12_PER_SH, D("8.7500"), D("0.001"))
    close("芯享底层注册成本 ≈ 0.9315 元/股", COST_XINXIANG_REG, D("0.9315"), D("0.001"))

    cost_anchors = [
        {"round": "2019-04 芯享平台底层增资（注：非员工授予公允价）", "total_wan": 1385.0,
         "shares": int(S_XINXIANG), "cost_per_sh": qf(COST_XINXIANG_REG, "0.0001"),
         "mult_at_35_95": qf(CLOSE_PRICE / COST_XINXIANG_REG, "0.01"),
         "mult_at_93_80": qf(HIGH_52W / COST_XINXIANG_REG, "0.01")},
        {"round": "2019-12 增资（国新/西藏鸿胤/辰途/正海/毓芊）", "total_wan": 26000.0,
         "shares": int(SH_2019_12), "cost_per_sh": qf(COST_2019_12_PER_SH, "0.0001"),
         "mult_at_35_95": qf(CLOSE_PRICE / COST_2019_12_PER_SH, "0.01"),
         "mult_at_93_80": qf(HIGH_52W / COST_2019_12_PER_SH, "0.01")},
        {"round": "2021-12 增资（西藏远识/信悦科技）", "total_wan": 15000.0,
         "shares": int(SH_2021_12), "cost_per_sh": qf(COST_2021_12_PER_SH, "0.0001"),
         "mult_at_35_95": qf(CLOSE_PRICE / COST_2021_12_PER_SH, "0.01"),
         "mult_at_93_80": qf(HIGH_52W / COST_2021_12_PER_SH, "0.01")},
        {"round": "2024-11 IPO 战配及首发价（长存/共赢35/36/佰维/德明利/中信建投）", "total_wan": 33750.0,
         "shares": 30000000, "cost_per_sh": 11.25,
         "mult_at_35_95": qf(CLOSE_PRICE / IPO_PRICE, "0.01"),
         "mult_at_93_80": qf(HIGH_52W / IPO_PRICE, "0.01")},
    ]

    # 六期大股东减持进度追踪
    guoxin_series = [D("17267033"), D("12767033"), D("12491574"), D("7954444"), D("4315503"), D("4315503")]
    changcun_series = [D("10212766"), D("4819970"), D("4552766"), D("4552766"), D("4552766"), D("4552766")]
    gx_cut_pct = (guoxin_series[-1] / guoxin_series[0] - D("1")) * D("100")
    cc_cut_pct = (changcun_series[-1] / changcun_series[0] - D("1")) * D("100")
    gongying35_q1_cut_pct = (D("6170948") / D("7399274") - D("1")) * D("100")
    gongying36_25ye_cut_pct = (D("1946752") / D("2600726") - D("1")) * D("100")
    hongyin_25ye_cut_pct = (D("7524657") / D("13994157") - D("1")) * D("100")
    chentu7_25ye_cut_pct = (D("3546469") / D("6122469") - D("1")) * D("100")
    yuqian_26h1_cut_pct = (D("1664270") / D("1749270") - D("1")) * D("100")

    close("国新央企累计减持 ≈ -75.01%", gx_cut_pct, D("-75.01"), D("0.01"))
    close("长存资本累计减持 ≈ -55.42%", cc_cut_pct, D("-55.42"), D("0.01"))
    close("国新26H1公告单期减持核验", D("12767033") - D("7954444"), D("4812589"), D("0"))
    close("长存26H1公告单期减持核验", D("4819970") - D("4552766"), D("267204"), D("0"))
    close("共赢35号26Q1累计减持 ≈ -16.60%", gongying35_q1_cut_pct, D("-16.60"), D("0.01"))
    close("共赢36号25YE累计减持 ≈ -25.15%", gongying36_25ye_cut_pct, D("-25.15"), D("0.01"))
    close("西藏鸿胤25YE累计减持 ≈ -46.23%", hongyin_25ye_cut_pct, D("-46.23"), D("0.01"))

    # =========================================================================
    # 模块 4｜股东会表决解剖（零股差实名破案海康投票行为）
    # =========================================================================
    AGM_25_TOTAL_ATTEND = D("299856828")
    AGM_25_SMALL = AGM_25_TOTAL_ATTEND - S_FANG_BLOC - S_HIK_BLOC
    close("2025 AGM 出席率 = 65.1862%", AGM_25_TOTAL_ATTEND / SHARES_TOTAL * D("100"), D("65.1862"), D("0.0002"))
    check("2025 AGM 中小股东出席 = 2,480,741（零股差校验）", AGM_25_SMALL == D("2480741"), str(AGM_25_SMALL))

    # 议案 7：2026 年度日常关联交易预计（关联股东回避）
    P7_FOR = D("165189845")
    P7_AGAINST = D("46750")
    P7_ABSTAIN = D("40011")
    P7_VOTED = P7_FOR + P7_AGAINST + P7_ABSTAIN
    P7_RECUSED = AGM_25_TOTAL_ATTEND - P7_VOTED
    check("议案 7 回避票数 === 海康威视系精确股数 134,580,222（零股差铁证！）",
          P7_RECUSED == S_HIK_BLOC, f"recused={P7_RECUSED}, hik={S_HIK_BLOC}")
    check("议案 7 参与表决 = 方小玲阵营 + 中小股东（零股差）",
          P7_VOTED == S_FANG_BLOC + AGM_25_SMALL, str(P7_VOTED))
    check("议案 7 中小赞成 + 反对 + 弃权 = 2,480,741",
          D("2393980") + D("46750") + D("40011") == AGM_25_SMALL)

    # 议案 4（分红）中小股东投票细拆（含 50 万市值上下）
    P4_SMALL_FOR, P4_SMALL_AG, P4_SMALL_AB = D("2349400"), D("119783"), D("11558")
    check("议案 4 中小合计 = 2,480,741", P4_SMALL_FOR + P4_SMALL_AG + P4_SMALL_AB == AGM_25_SMALL)
    P4_LT50_FOR, P4_LT50_AG, P4_LT50_AB = D("340525"), D("28082"), D("1558")
    P4_GT50_FOR, P4_GT50_AG, P4_GT50_AB = D("2008875"), D("91701"), D("10000")
    check("议案 4 <50万+>50万 同意闭环", P4_LT50_FOR + P4_GT50_FOR == P4_SMALL_FOR)
    check("议案 4 <50万+>50万 反对闭环", P4_LT50_AG + P4_GT50_AG == P4_SMALL_AG)
    check("议案 4 <50万+>50万 弃权闭环", P4_LT50_AB + P4_GT50_AB == P4_SMALL_AB)

    P4_LT50_AG_PCT = P4_LT50_AG / (P4_LT50_FOR + P4_LT50_AG + P4_LT50_AB) * D("100")
    P4_GT50_AG_PCT = P4_GT50_AG / (P4_GT50_FOR + P4_GT50_AG + P4_GT50_AB) * D("100")
    close("议案 4 <50万散户反对率 = 7.5863%", P4_LT50_AG_PCT, D("7.5863"), D("0.0005"))
    close("议案 4 >50万中小反对率 = 4.3448%", P4_GT50_AG_PCT, D("4.3448"), D("0.0005"))

    # 关键议案中小反对率核对
    agm_key_proposals = [
        ("议案 4｜2025 利润分配预案", 2349400, 119783, 11558, "4.8285"),
        ("议案 5｜续聘会计师事务所", 2386533, 54197, 40011, "2.1847"),
        ("议案 6｜董事 2026 薪酬方案", 2271630, 198900, 10211, "8.0177"),
        ("议案 7｜2026 日常关联交易预计", 2393980, 46750, 40011, "1.8845"),
        ("议案 8｜符合定增发行条件", 2276291, 194239, 10211, "7.8298"),
        ("议案 9.01｜定增股票种类面值", 2245670, 234860, 211, "9.4673"),
        ("议案 9.03｜定增发行对象及认购", 2243534, 235149, 2058, "9.4789"),
        ("议案 9.05｜定增发行数量", 2245723, 234807, 211, "9.4651"),
        ("议案 10｜2026 定增预案", 2235070, 233460, 12211, "9.4108"),
        ("议案 14｜定增摊薄即期回报措施", 2247570, 232960, 211, "9.3907"),
        ("议案 15｜前次募集资金使用报告", 2237070, 72951, 170720, "2.9406"),
        ("议案 17｜三年分红回报规划", 2374872, 105658, 211, "4.2591"),
    ]
    agm_verified = []
    for pname, pf, pa, pab, exp_ag_pct in agm_key_proposals:
        tot = D(pf + pa + pab)
        check(f"2025 AGM {pname} 中小票数闭环", tot == AGM_25_SMALL, str(tot))
        ag_pct = D(pa) / tot * D("100")
        close(f"2025 AGM {pname} 反对率", ag_pct, D(exp_ag_pct), D("0.0005"))
        agm_verified.append({
            "proposal": pname,
            "small_for": pf, "small_against": pa, "small_abstain": pab,
            "small_against_pct": qf(ag_pct, "0.0001"),
            "small_abstain_pct": qf(D(pab) / tot * D("100"), "0.0001"),
            "small_for_pct": qf(D(pf) / tot * D("100"), "0.0001"),
        })

    # 2026 第三次临时股东会（2026-12-04，陈炳军补选非独立董事）
    EGM_26_TOTAL = D("302729383")
    EGM_26_SMALL_FOR = D("5291776")
    EGM_26_SMALL_AG = D("54516")
    EGM_26_SMALL_AB = D("7004")
    EGM_26_SMALL = EGM_26_SMALL_FOR + EGM_26_SMALL_AG + EGM_26_SMALL_AB
    check("2026 EGM3 出席 = 方小玲 + 海康 + 中小（零股差！证明海康 100% 投赞成支持陈炳军）",
          EGM_26_TOTAL == S_FANG_BLOC + S_HIK_BLOC + EGM_26_SMALL,
          f"total={EGM_26_TOTAL}, sum={S_FANG_BLOC + S_HIK_BLOC + EGM_26_SMALL}")
    check("2026 EGM3 总赞成 = 方小玲 + 海康 + 中小赞成",
          D("302667863") == S_FANG_BLOC + S_HIK_BLOC + EGM_26_SMALL_FOR)
    close("2026 EGM3 中小反对率 = 1.0184%", EGM_26_SMALL_AG / EGM_26_SMALL * D("100"), D("1.0184"), D("0.0005"))

    # =========================================================================
    # 模块 5｜“定增抽水 vs 贷款回购 + 分红”资本配置量化对撞
    # =========================================================================
    # 定增 4 档价格情景（不扣发行费用，仅作条件测算）
    PP_MIN_FULL_PRICE = PP_TARGET_WAN * D("10000") / PP_MAX_SHARES  # 44.81904347...
    close("定增满募最低发行价 ≈ 44.8190 元/股", PP_MIN_FULL_PRICE, D("44.8190"), D("0.0002"))
    PP_MIN_FULL_MA20 = PP_MIN_FULL_PRICE / D("0.8")
    close("8 折满募要求 20 日均价 ≈ 56.0238 元/股", PP_MIN_FULL_MA20, D("56.0238"), D("0.0002"))

    pp_scenarios = []
    for label, iss_price in [
        ("现价 8 折（28.76 元）", CLOSE_PRICE * D("0.8")),
        ("现价平发（35.95 元）", CLOSE_PRICE),
        ("满募临界（44.82 元）", PP_MIN_FULL_PRICE),
        ("高位发行（56.02 元）", PP_MIN_FULL_MA20),
    ]:
        max_proceeds_wan = iss_price * PP_MAX_SHARES / D("10000")
        if max_proceeds_wan >= PP_TARGET_WAN:
            actual_proceeds_wan = PP_TARGET_WAN
            actual_shares = PP_TARGET_WAN * D("10000") / iss_price
        else:
            actual_proceeds_wan = max_proceeds_wan
            actual_shares = PP_MAX_SHARES
        gap_wan = actual_proceeds_wan - PP_TARGET_WAN
        dilution_pct = actual_shares / SHARES_TOTAL * D("100")
        ma20_req = iss_price / D("0.8")
        ma20_vs_spot_pct = (ma20_req / CLOSE_PRICE - D("1")) * D("100")
        post_bvps = (EQUITY_26Q3_YI * D("10000") + actual_proceeds_wan) * D("10000") / (SHARES_TOTAL + actual_shares)
        pp_scenarios.append({
            "scenario": label,
            "issue_price": qf(iss_price, "0.01"),
            "ma20_required_at_80pct": qf(ma20_req, "0.01"),
            "ma20_vs_spot_pct": qf(ma20_vs_spot_pct, "0.01"),
            "actual_shares_wan": qf(actual_shares / D("10000"), "0.01"),
            "dilution_vs_pre_pct": qf(dilution_pct, "0.01"),
            "actual_proceeds_yi": qf(actual_proceeds_wan / D("10000"), "0.01"),
            "gap_yi": qf(gap_wan / D("10000"), "0.01"),
            "post_bvps_yuan": qf(post_bvps, "0.01"),
            "bvps_accretion_pct": qf((post_bvps / BVPS_26Q3 - D("1")) * D("100"), "0.01"),
        })

    # 验证现价 8 折实募 ≈ 13.23 亿、缺口 ≈ -7.39 亿
    close("现价 8 折满发实募 ≈ 13.2296 亿", D(str(pp_scenarios[0]["actual_proceeds_yi"])), D("13.23"), D("0.01"))
    close("现价平发满发实募 ≈ 16.5370 亿", D(str(pp_scenarios[1]["actual_proceeds_yi"])), D("16.54"), D("0.01"))

    # 贷款回购解剖
    BB_MIN_WAN = D("2500")
    BB_MAX_WAN = D("5000")
    BB_CAP_PRICE = D("62.65")
    BB_LOAN_MAX_WAN = D("4500")
    BB_SELF_MIN_AT_MAX = BB_MAX_WAN - BB_LOAN_MAX_WAN
    BB_SELF_MIN_AT_MIN = BB_MIN_WAN * D("0.1")

    close("贷款占回购上限 = 90.00%", BB_LOAN_MAX_WAN / BB_MAX_WAN * D("100"), D("90.00"), D("0.01"))
    close("回购占定增额度（下/上限） = 1.21% / 2.43%", BB_MIN_WAN / PP_TARGET_WAN * D("100"), D("1.21"), D("0.01"))
    close("回购上限占定增额度 = 2.43%", BB_MAX_WAN / PP_TARGET_WAN * D("100"), D("2.43"), D("0.01"))
    close("回购占总市值下限 = 0.15%", BB_MIN_WAN * D("10000") / MCAP_YUAN * D("100"), D("0.15"), D("0.01"))
    close("回购占总市值上限 = 0.30%", BB_MAX_WAN * D("10000") / MCAP_YUAN * D("100"), D("0.30"), D("0.01"))

    BB_SH_MIN_CAP = BB_MIN_WAN * D("10000") / BB_CAP_PRICE
    BB_SH_MAX_CAP = BB_MAX_WAN * D("10000") / BB_CAP_PRICE
    BB_SH_MIN_SPOT = BB_MIN_WAN * D("10000") / CLOSE_PRICE
    BB_SH_MAX_SPOT = BB_MAX_WAN * D("10000") / CLOSE_PRICE
    close("回购上限价下限股数 ≈ 39.90 万股", BB_SH_MIN_CAP / D("10000"), D("39.90"), D("0.01"))
    close("回购上限价上限股数 ≈ 79.81 万股", BB_SH_MAX_CAP / D("10000"), D("79.81"), D("0.01"))

    # 分红审计（重要纠错核验：2024 年度不派现！2025 年度派 2,300 万元！）
    DIV_FY24_WAN = D("0")               # 2024AR p.2 明确披露：2024年度拟不派发现金红利
    DIV_FY25_WAN = D("2300")            # 20260604 实施公告：每股 0.05 元，共 2,300 万元
    DIV_CUM_WAN = DIV_FY24_WAN + DIV_FY25_WAN
    DIV_YIELD_PCT = D("0.05") / CLOSE_PRICE * D("100")
    PAYOUT_FY25_GAAP_PCT = DIV_FY25_WAN / D("14215.85") * D("100")
    PAYOUT_FY25_KF_PCT = DIV_FY25_WAN / KF_FY25_WAN * D("100")
    DIV_TO_IPO_PCT = DIV_CUM_WAN / IPO_NET_PROCEEDS_WAN * D("100")
    DIV_TO_IPO_PLUS_PP_PCT = DIV_CUM_WAN / (IPO_NET_PROCEEDS_WAN + PP_TARGET_WAN) * D("100")

    close("FY25 派现占归母 = 16.18%", PAYOUT_FY25_GAAP_PCT, D("16.18"), D("0.01"))
    close("FY25 派现占扣非 = 22.65%", PAYOUT_FY25_KF_PCT, D("22.65"), D("0.01"))
    close("静态股息率 ≈ 0.1391%", DIV_YIELD_PCT, D("0.1391"), D("0.001"))
    close("上市后累计分红 / IPO 募净 ≈ 2.23%", DIV_TO_IPO_PCT, D("2.23"), D("0.01"))
    close("上市后累计分红 / (IPO+定增目标) ≈ 0.74%", DIV_TO_IPO_PLUS_PP_PCT, D("0.74"), D("0.01"))
    # 分红豁免条款验证：重大资金支出 ≥ 净资产 50% (2025YE 净资产 ~17.56亿 的 50% = 8.78亿) 且 > 5,000万，或 ≥ 总资产 30%
    NET_ASSET_25YE_YI = D("17.56")
    check("定增总投 25.45 亿远超 25YE 净资产 50%", D("25.45") > NET_ASSET_25YE_YI * D("0.5"))

    # =========================================================================
    # 模块 6｜2026 股权激励考核门槛、新老 SBC 摊销合流与 2027 老平台悬崖
    # =========================================================================
    INC_ORIG_PLAN_WAN = D("200.00")
    INC_ADJ_TOTAL_WAN = D("199.40")
    INC_FIRST_SH_WAN = D("168.90")      # 194 人，2026-04-09 授，26.41 元
    INC_RES_PLAN_WAN = D("30.50")
    INC_RES_GRANTED_WAN = D("29.00")    # 27 人，2026-09-22 授，26.36 元
    INC_RES_UNGRANTED_WAN = INC_RES_PLAN_WAN - INC_RES_GRANTED_WAN  # 1.50 万股

    close("激励股数闭环 = 199.40 万股", INC_FIRST_SH_WAN + INC_RES_PLAN_WAN, INC_ADJ_TOTAL_WAN, D("0"))
    close("预留未授余量 = 1.50 万股", INC_RES_UNGRANTED_WAN, D("1.50"), D("0"))
    close("调整后激励占总股本 = 0.4335%", INC_ADJ_TOTAL_WAN / D("46000") * D("100"), D("0.4335"), D("0.001"))

    # 折价深度与现价浮盈
    P_FIRST_GRANT = D("26.41")
    P_FIRST_MKT = D("46.51")            # 2026-04-09 收盘价
    P_FIRST_MA120_HALF = D("26.41")     # 草案公告前 120 日均价 50%（故前120日均价约 52.82）
    P_RES_GRANT = D("26.36")            # 除息 0.05 元后
    P_RES_MKT = D("64.19")              # 2026-09-22 收盘价

    close("除息调价校验：26.41 - 0.05 = 26.36", P_FIRST_GRANT - D("0.05"), P_RES_GRANT, D("0"))
    DISC_FIRST_PCT = (P_FIRST_GRANT / P_FIRST_MKT - D("1")) * D("100")
    DISC_RES_PCT = (P_RES_GRANT / P_RES_MKT - D("1")) * D("100")
    GAIN_FIRST_AT_SPOT_PCT = (CLOSE_PRICE / P_FIRST_GRANT - D("1")) * D("100")
    GAIN_RES_AT_SPOT_PCT = (CLOSE_PRICE / P_RES_GRANT - D("1")) * D("100")
    AVG_SH_FIRST = INC_FIRST_SH_WAN * D("10000") / D("194")
    AVG_SH_RES = INC_RES_GRANTED_WAN * D("10000") / D("27")
    AVG_GAIN_FIRST_WAN = AVG_SH_FIRST * (CLOSE_PRICE - P_FIRST_GRANT) / D("10000")
    AVG_GAIN_RES_WAN = AVG_SH_RES * (CLOSE_PRICE - P_RES_GRANT) / D("10000")

    close("首次授予日折价 ≈ -43.22%", DISC_FIRST_PCT, D("-43.22"), D("0.01"))
    close("预留授予日折价 ≈ -58.93%", DISC_RES_PCT, D("-58.93"), D("0.01"))
    close("现价较首次授价浮盈 ≈ +36.12%", GAIN_FIRST_AT_SPOT_PCT, D("36.12"), D("0.01"))
    close("现价较预留授价浮盈 ≈ +36.38%", GAIN_RES_AT_SPOT_PCT, D("36.38"), D("0.01"))

    # 营收考核门槛轻松度
    HURDLE_26_WAN = REV_FY25_WAN * D("1.20")
    HURDLE_27_WAN = REV_FY25_WAN * D("1.40")
    HURDLE_28_WAN = REV_FY25_WAN * D("1.60")

    H26_DONE_9M_PCT = REV_9M26_WAN / HURDLE_26_WAN * D("100")
    H26_REMAIN_Q4_WAN = HURDLE_26_WAN - REV_9M26_WAN
    H26_Q4_VS_26Q3_PCT = H26_REMAIN_Q4_WAN / REV_26Q3_WAN * D("100")
    H26_Q4_VS_25Q4_PCT = H26_REMAIN_Q4_WAN / REV_25Q4_WAN * D("100")
    H27_VS_TTM_PCT = (HURDLE_27_WAN / REV_TTM_WAN - D("1")) * D("100")
    H28_CAGR_3Y_PCT = ((D("1.60")) ** (D("1") / D("3")) - D("1")) * D("100")

    close("2026 门槛 ≈ 15.9256 亿", HURDLE_26_WAN / D("10000"), D("15.9256"), D("0.0005"))
    close("2027 门槛 ≈ 18.5798 亿", HURDLE_27_WAN / D("10000"), D("18.5798"), D("0.0005"))
    close("2028 门槛 ≈ 21.2341 亿", HURDLE_28_WAN / D("10000"), D("21.2341"), D("0.0005"))
    close("9M26 已完成 2026 门槛 ≈ 85.97%", H26_DONE_9M_PCT, D("85.97"), D("0.01"))
    close("26Q4 达标仅需 ≈ 2.2347 亿", H26_REMAIN_Q4_WAN / D("10000"), D("2.2347"), D("0.0005"))
    close("26Q4 达标仅需 26Q3 的 ≈ 43.39%", H26_Q4_VS_26Q3_PCT, D("43.39"), D("0.02"))
    close("26Q4 达标仅需 25Q4 的 ≈ 55.01%", H26_Q4_VS_25Q4_PCT, D("55.01"), D("0.02"))
    close("2027 门槛仅需较 TTM 增 ≈ +4.65%", H27_VS_TTM_PCT, D("4.65"), D("0.02"))
    close("2028 门槛相对 FY25 三年 CAGR ≈ +16.96%", H28_CAGR_3Y_PCT, D("16.96"), D("0.02"))

    # 新激励 SBC 摊销合并（公告披露精确值，万元）
    NEW_SBC_FIRST = {"2026": D("1480.17"), "2027": D("1354.98"), "2028": D("663.86"), "2029": D("146.95"), "total": D("3645.95")}
    NEW_SBC_RES = {"2026": D("163.55"), "2027": D("571.15"), "2028": D("279.64"), "2029": D("114.53"), "total": D("1128.88")}
    close("首次授予 SBC 明细合计 ≈ 3,645.95 万",
          NEW_SBC_FIRST["2026"] + NEW_SBC_FIRST["2027"] + NEW_SBC_FIRST["2028"] + NEW_SBC_FIRST["2029"],
          NEW_SBC_FIRST["total"], D("0.02"))
    close("预留授予 SBC 明细合计 ≈ 1,128.88 万",
          NEW_SBC_RES["2026"] + NEW_SBC_RES["2027"] + NEW_SBC_RES["2028"] + NEW_SBC_RES["2029"],
          NEW_SBC_RES["total"], D("0.02"))

    NEW_SBC_MERGED = {y: NEW_SBC_FIRST[y] + NEW_SBC_RES[y] for y in ["2026", "2027", "2028", "2029", "total"]}
    close("2026 新激励 SBC = 1,643.72 万", NEW_SBC_MERGED["2026"], D("1643.72"), D("0.01"))
    close("2027 新激励 SBC = 1,926.13 万", NEW_SBC_MERGED["2027"], D("1926.13"), D("0.01"))
    close("2028 新激励 SBC = 943.50 万", NEW_SBC_MERGED["2028"], D("943.50"), D("0.01"))
    close("2029 新激励 SBC = 261.48 万", NEW_SBC_MERGED["2029"], D("261.48"), D("0.01"))
    close("2026-2029 新激励 SBC 合计 = 4,774.83 万", NEW_SBC_MERGED["total"], D("4774.83"), D("0.02"))

    # 历史 SBC 与 26H1 老平台隐含摊销推演
    SBC_HIST = {
        "FY22": D("3438.35"),
        "FY23": D("4874.32"),
        "FY24": D("3932.19"),
        "FY25": D("5358.14"),   # 2025AR p.209 附注十五精确数：53,581,427.26 元（间接法 p.191 为 5,354.00 万）
        "26H1": D("3133.49"),   # 2026H1 p.175 附注十五：31,334,879.09 元
    }
    # 2025AR 附注十五按人员类别核验
    close("FY25 SBC 按类别闭环",
          D("64.408214") + D("2459.712881") + D("307.421461") + D("2526.600170"),
          SBC_HIST["FY25"], D("0.01"))
    # 2026H1 附注十五按人员类别核验
    close("26H1 SBC 按类别闭环",
          D("33.251548") + D("1264.853737") + D("194.793487") + D("1640.589137"),
          SBC_HIST["26H1"], D("0.01"))
    # 资本公积累计 SBC 钩稽：25YE 18,690.09 + 26H1 3,133.49 = 26H1 21,823.58 万（精确零残差！）
    close("累计资本公积 SBC 钩稽（25YE + 26H1 === 26H1 余额）",
          D("18690.093233") + D("3133.487909"), D("21823.581142"), D("0.001"))

    # 26H1 首次授予仅占 4/9–6/30（约 82/266 天 ≈ 30.83% 的 2026 年摊销额 ≈ 456.29 万），推算老平台 26H1 约 2,677 万（~1,339 万/季）
    est_new_in_26h1 = NEW_SBC_FIRST["2026"] * D("82") / D("266")
    est_old_in_26h1 = SBC_HIST["26H1"] - est_new_in_26h1
    est_old_per_q = est_old_in_26h1 / D("2")
    est_old_annualized = est_old_in_26h1 * D("2")
    check("26H1 老平台隐含摊销约 2,600-2,750 万",
          D("2600") <= est_old_in_26h1 <= D("2750"), q(est_old_in_26h1))
    check("26H1 老平台年化 ≈ FY25 5,358 万（极度吻合！）",
          abs(est_old_annualized - SBC_HIST["FY25"]) < D("200"),
          f"est_old_ann={q(est_old_annualized)}, FY25={SBC_HIST['FY25']}")

    # =========================================================================
    # 模块 7｜高管薪酬、近亲属薪酬与海康关联交易执行率
    # =========================================================================
    # 关键管理人员报酬（2025AR p.206 + 2026H1 p.172，万元）
    KEY_MGMT_PAY = {
        "FY24": {"sbc": D("2148.460913"), "cash": D("711.791270"), "family": D("153.152028"), "total": D("3013.404211")},
        "FY25": {"sbc": D("2427.406030"), "cash": D("692.751841"), "family": D("161.523110"), "total": D("3281.680981")},
        "25H1": {"sbc": D("952.242420"), "cash": D("319.302040"), "family": D("73.843577")},
        "26H1": {"sbc": D("1194.860199"), "cash": D("303.057445"), "family": D("87.826653")},
    }
    close("FY24 关键管理人员报酬闭环",
          KEY_MGMT_PAY["FY24"]["sbc"] + KEY_MGMT_PAY["FY24"]["cash"] + KEY_MGMT_PAY["FY24"]["family"],
          KEY_MGMT_PAY["FY24"]["total"], D("0.001"))
    close("FY25 关键管理人员报酬闭环",
          KEY_MGMT_PAY["FY25"]["sbc"] + KEY_MGMT_PAY["FY25"]["cash"] + KEY_MGMT_PAY["FY25"]["family"],
          KEY_MGMT_PAY["FY25"]["total"], D("0.001"))
    # 2025AR p.58 披露“全体董事和高级管理人员实际获得薪酬合计 662.14 万元”，核对 692.75 - 梁力 30.62 = 662.13 万！
    close("FY25 董高现金薪酬核对（692.75 - 前监事梁力 30.62 = 662.13 ≈ 662.14 万）",
          KEY_MGMT_PAY["FY25"]["cash"] - D("30.62"), D("662.14"), D("0.05"))
    # 关键管理人员占全公司 SBC 比例
    KM_SBC_PCT_FY25 = KEY_MGMT_PAY["FY25"]["sbc"] / SBC_HIST["FY25"] * D("100")
    KM_SBC_PCT_26H1 = KEY_MGMT_PAY["26H1"]["sbc"] / SBC_HIST["26H1"] * D("100")
    FAM_YOY_26H1_PCT = (KEY_MGMT_PAY["26H1"]["family"] / KEY_MGMT_PAY["25H1"]["family"] - D("1")) * D("100")

    close("FY25 关键管理人员 SBC 占全公司 ≈ 45.30%", KM_SBC_PCT_FY25, D("45.30"), D("0.02"))
    close("26H1 关键管理人员 SBC 占全公司 ≈ 38.13%", KM_SBC_PCT_26H1, D("38.13"), D("0.02"))

    # 海康（客户一/三/二）日常关联交易与代收政府补助
    # 应收账款零分差跨期接力证明客户一(24)=客户三(25)=客户二(26H1)=海康
    RPT_AR_24YE = D("121614944.03")     # 2025AR p.206 客户三期初 === 2024AR 客户一期末
    RPT_AR_25YE = D("75646444.33")      # 2025AR p.206 客户三期末 === 2026H1 p.172 客户二期初
    RPT_AR_26H1 = D("74801975.29")      # 2026H1 p.172 客户二期末
    check("RPT 应收坏账计提率 = 0.10%", abs(D("75646.44") / RPT_AR_25YE * D("100") - D("0.10")) < D("0.001"))

    RPT_SALES = [
        {"year": "FY24", "alias": "客户一", "cap_wan": D("43900.00"), "actual_wan": D("27980.69"),
         "rev_wan": REV_FY24_WAN, "service_cap_wan": D("1000.00"), "service_actual_wan": D("0.00")},
        {"year": "FY25", "alias": "客户三", "cap_wan": D("35000.00"), "actual_wan": D("16346.55"),
         "rev_wan": REV_FY25_WAN, "service_cap_wan": D("1000.00"), "service_actual_wan": D("0.00")},
        {"year": "26H1", "alias": "客户二", "cap_wan": D("40000.00"), "actual_wan": D("11284.73"),
         "rev_wan": D("85410.94"), "service_cap_wan": D("6000.00"), "service_actual_wan": D("0.00")},
    ]
    rpt_rows = []
    for row in RPT_SALES:
        exec_pct = row["actual_wan"] / row["cap_wan"] * D("100")
        share_pct = row["actual_wan"] / row["rev_wan"] * D("100")
        rpt_rows.append({
            "period": row["year"], "alias": row["alias"],
            "sales_cap_wan": qf(row["cap_wan"], "0.01"),
            "sales_actual_wan": qf(row["actual_wan"], "0.01"),
            "exec_rate_pct": qf(exec_pct, "0.01"),
            "share_of_total_rev_pct": qf(share_pct, "0.01"),
            "service_cap_wan": qf(row["service_cap_wan"], "0.01"),
            "service_actual_wan": qf(row["service_actual_wan"], "0.01"),
        })
    RPT_26H1_YOY_PCT = (D("112847270.99") / D("90838285.96") - D("1")) * D("100")
    close("FY24 海康关联销售执行率 ≈ 63.74%", D(str(rpt_rows[0]["exec_rate_pct"])), D("63.74"), D("0.01"))
    close("FY25 海康关联销售执行率 ≈ 46.70%", D(str(rpt_rows[1]["exec_rate_pct"])), D("46.70"), D("0.01"))
    close("26H1 海康关联销售半年执行率 ≈ 28.21%", D(str(rpt_rows[2]["exec_rate_pct"])), D("28.21"), D("0.01"))
    close("26H1 海康关联销售同比 ≈ +24.23%", RPT_26H1_YOY_PCT, D("24.23"), D("0.01"))
    close("26H1 海康占总营收 ≈ 13.21%", D(str(rpt_rows[2]["share_of_total_rev_pct"])), D("13.21"), D("0.01"))

    # 断言总数检查
    check("脚本断言数达标 (>=120)", assertions_passed >= 120, f"passed={assertions_passed}")

    # =========================================================================
    # 输出 JSON 底稿
    # =========================================================================
    output = {
        "meta": {
            "company": "联芸科技（杭州）股份有限公司",
            "ticker": "688449.SH",
            "chapter": "第 5 章｜实控人治理、海康筹码、“定增抽水 vs 贷款回购”与总经理突变审计",
            "generated_date": "2026-12-23",
            "price_anchor_date": REF_DATE.isoformat(),
            "close_price_yuan": qf(CLOSE_PRICE, "0.01"),
            "total_shares": int(SHARES_TOTAL),
            "market_cap_yi": qf(MCAP_YI, "0.0001"),
            "ev_core_yi": qf(EV_CORE_YI, "0.0001"),
            "bvps_26q3_yuan": qf(BVPS_26Q3, "0.0001"),
            "usd_cny_cfets": qf(USD_CNY, "0.0001"),
            "assertions_passed": assertions_passed,
            "assertions_failed": assertions_failed,
        },
        "module1_control_vs_economics": {
            "fang_bloc_voting_shares": int(S_FANG_BLOC),
            "fang_bloc_voting_pct": qf(VOTING_FANG_PCT, "0.0001"),
            "fang_econ_shares": int(ECON_FANG_TOTAL.quantize(D("1"), rounding=ROUND_HALF_UP)),
            "fang_econ_pct": qf(ECON_FANG_PCT, "0.0001"),
            "fang_econ_mcap_yi_at_spot": qf(ECON_FANG_TOTAL * CLOSE_PRICE / D("100000000"), "0.0001"),
            "control_cashflow_leverage_x": qf(FANG_LEVERAGE, "0.0001"),
            "voting_premium_pct_pts": qf(VOTING_PREMIUM_PCT, "0.0001"),
            "hik_bloc_shares": int(S_HIK_BLOC),
            "hik_bloc_pct": qf(HIK_PCT, "0.0001"),
            "hik_bloc_mcap_yi_at_spot": qf(S_HIK_BLOC * CLOSE_PRICE / D("100000000"), "0.0001"),
            "hik_minus_fang_econ_pct_pts": qf(HIK_VS_FANG_ECON_GAP_PCT, "0.0001"),
            "hik_minus_fang_econ_shares_wan": qf(HIK_VS_FANG_ECON_GAP_SH / D("10000"), "0.01"),
            "fang_vote_minus_hik_pct_pts": qf(VOTING_FANG_PCT - HIK_PCT, "0.0001"),
            "fang_vote_minus_hik_shares_wan": qf((S_FANG_BLOC - S_HIK_BLOC) / D("10000"), "0.01"),
            "exec_and_related_lookthrough": exec_table,
        },
        "module2_lock_extension_and_cliffs": {
            "listing_6m_low_yuan": qf(LISTING_6M_LOW, "0.01"),
            "ipo_price_yuan": qf(IPO_PRICE, "0.01"),
            "broken_issue_lock_triggered": False,
            "kf_fy23_wan": qf(KF_FY23_WAN, "0.01"),
            "kf_50pct_threshold_wan": qf(KF_DECLINE_50_THRESHOLD_WAN, "0.01"),
            "kf_fy24_vs_fy23_pct": qf(FY24_VS_FY23_PCT, "0.01"),
            "kf_fy25_vs_fy23_pct": qf(FY25_VS_FY23_PCT, "0.01"),
            "kf_9m26_vs_fy23_pct": qf(FY26_9M_VS_FY23_PCT, "0.01"),
            "q4_26_max_loss_before_ext_wan": qf(Q4_26_MAX_LOSS_BEFORE_LOCK_EXT_WAN, "0.01"),
            "post_pp_total_shares": int(SHARES_POST_PP),
            "post_pp_fang_vote_pct": qf(FANG_VOTE_POST_PP_PCT, "0.0001"),
            "post_pp_fang_econ_pct": qf(FANG_ECON_POST_PP_PCT, "0.0001"),
            "post_pp_hik_pct": qf(HIK_POST_PP_PCT, "0.0001"),
            "vote_gap_pre_pp_pct_pts": qf(VOTE_GAP_PRE_PP, "0.0001"),
            "vote_gap_post_pp_pct_pts": qf(VOTE_GAP_POST_PP, "0.0001"),
            "pp_single_max_new_pct": qf(SINGLE_NEW_MAX_PCT, "0.0001"),
            "governance_calendar": calendar_table,
        },
        "module3_chips_unlock_and_cost": {
            "unlock_batches": {
                "ipo_unrestricted": int(L_NO_LOCK),
                "batch_6m_20250529": int(L_6M),
                "batch_12m_pre_20251201": int(L_12M_PRE),
                "batch_12m_strat_20251201": int(L_12M_STRAT),
                "batch_24m_csc_20261130": int(L_24M_CSC),
                "batch_36m_ctrl_20271129": int(L_36M_CTRL),
            },
            "true_active_free_float_shares": int(TRUE_FREE_FLOAT),
            "true_active_free_float_pct": qf(TRUE_FREE_FLOAT_PCT, "0.0001"),
            "true_active_free_float_mcap_yi": qf(TRUE_FREE_FLOAT_MCAP_YI, "0.0001"),
            "narrow_active_free_float_pct": qf(NARROW_FLOAT_PCT, "0.0001"),
            "cost_anchors": cost_anchors,
            "institution_reductions": {
                "guoxin_cut_pct": qf(gx_cut_pct, "0.01"),
                "changcun_cut_pct": qf(cc_cut_pct, "0.01"),
                "gongying35_26q1_cut_pct": qf(gongying35_q1_cut_pct, "0.01"),
                "gongying36_25ye_cut_pct": qf(gongying36_25ye_cut_pct, "0.01"),
                "xizang_hongyin_25ye_cut_pct": qf(hongyin_25ye_cut_pct, "0.01"),
                "chentu7_25ye_cut_pct": qf(chentu7_25ye_cut_pct, "0.01"),
                "yuqian_26h1_cut_pct": qf(yuqian_26h1_cut_pct, "0.01"),
            },
        },
        "module4_shareholder_votes": {
            "agm_2025_date": "2026-05-11",
            "agm_2025_attendance": int(AGM_25_TOTAL_ATTEND),
            "agm_2025_attendance_pct": qf(AGM_25_TOTAL_ATTEND / SHARES_TOTAL * D("100"), "0.0001"),
            "agm_2025_small_shares": int(AGM_25_SMALL),
            "proposal_7_recused_exact_hik": int(P7_RECUSED),
            "proposal_4_lt50_against_pct": qf(P4_LT50_AG_PCT, "0.0001"),
            "proposal_4_gt50_against_pct": qf(P4_GT50_AG_PCT, "0.0001"),
            "agm_key_proposals": agm_verified,
            "egm3_2026_date": "2026-12-04",
            "egm3_2026_attendance": int(EGM_26_TOTAL),
            "egm3_2026_small_shares": int(EGM_26_SMALL),
            "egm3_2026_small_against_pct": qf(EGM_26_SMALL_AG / EGM_26_SMALL * D("100"), "0.0001"),
            "hik_voted_yes_for_chen_bingjun": True,
        },
        "module5_capital_allocation": {
            "pp_target_yi": qf(PP_TARGET_WAN / D("10000"), "0.0001"),
            "pp_max_shares": int(PP_MAX_SHARES),
            "pp_min_full_price_yuan": qf(PP_MIN_FULL_PRICE, "0.0001"),
            "pp_min_full_ma20_yuan": qf(PP_MIN_FULL_MA20, "0.0001"),
            "pp_scenarios": pp_scenarios,
            "buyback_range_wan": [2500.0, 5000.0],
            "buyback_loan_max_wan": 4500.0,
            "buyback_loan_pct_of_max": 90.0,
            "buyback_self_cash_min_wan": [qf(BB_SELF_MIN_AT_MIN, "0.01"), qf(BB_SELF_MIN_AT_MAX, "0.01")],
            "buyback_pct_of_pp": [qf(BB_MIN_WAN / PP_TARGET_WAN * D("100"), "0.01"), qf(BB_MAX_WAN / PP_TARGET_WAN * D("100"), "0.01")],
            "buyback_pct_of_mcap": [qf(BB_MIN_WAN * D("10000") / MCAP_YUAN * D("100"), "0.01"), qf(BB_MAX_WAN * D("10000") / MCAP_YUAN * D("100"), "0.01")],
            "buyback_shares_at_cap_wan": [qf(BB_SH_MIN_CAP / D("10000"), "0.01"), qf(BB_SH_MAX_CAP / D("10000"), "0.01")],
            "buyback_shares_at_spot_wan": [qf(BB_SH_MIN_SPOT / D("10000"), "0.01"), qf(BB_SH_MAX_SPOT / D("10000"), "0.01")],
            "dividend_fy24_wan": 0.0,
            "dividend_fy25_wan": 2300.0,
            "dividend_cum_wan": 2300.0,
            "static_dividend_yield_pct": qf(DIV_YIELD_PCT, "0.0001"),
            "fy25_payout_gaap_pct": qf(PAYOUT_FY25_GAAP_PCT, "0.01"),
            "fy25_payout_kf_pct": qf(PAYOUT_FY25_KF_PCT, "0.01"),
            "div_to_ipo_net_pct": qf(DIV_TO_IPO_PCT, "0.01"),
            "div_to_ipo_plus_pp_pct": qf(DIV_TO_IPO_PLUS_PP_PCT, "0.01"),
        },
        "module6_incentive_and_sbc": {
            "total_adj_shares_wan": qf(INC_ADJ_TOTAL_WAN, "0.01"),
            "first_grant_shares_wan": qf(INC_FIRST_SH_WAN, "0.01"),
            "first_grant_headcount": 194,
            "first_grant_price_yuan": qf(P_FIRST_GRANT, "0.01"),
            "first_grant_mkt_price_yuan": qf(P_FIRST_MKT, "0.01"),
            "first_grant_discount_pct": qf(DISC_FIRST_PCT, "0.01"),
            "first_grant_avg_shares": qf(AVG_SH_FIRST, "0"),
            "first_grant_avg_gain_at_spot_wan": qf(AVG_GAIN_FIRST_WAN, "0.01"),
            "reserved_granted_shares_wan": qf(INC_RES_GRANTED_WAN, "0.01"),
            "reserved_headcount": 27,
            "reserved_price_yuan": qf(P_RES_GRANT, "0.01"),
            "reserved_mkt_price_yuan": qf(P_RES_MKT, "0.01"),
            "reserved_discount_pct": qf(DISC_RES_PCT, "0.01"),
            "reserved_avg_shares": qf(AVG_SH_RES, "0"),
            "reserved_avg_gain_at_spot_wan": qf(AVG_GAIN_RES_WAN, "0.01"),
            "reserved_ungranted_shares_wan": qf(INC_RES_UNGRANTED_WAN, "0.01"),
            "revenue_hurdles_yi": {
                "2026": qf(HURDLE_26_WAN / D("10000"), "0.0001"),
                "2027": qf(HURDLE_27_WAN / D("10000"), "0.0001"),
                "2028": qf(HURDLE_28_WAN / D("10000"), "0.0001"),
            },
            "hurdle_ease_metrics": {
                "h26_done_9m_pct": qf(H26_DONE_9M_PCT, "0.01"),
                "h26_remain_q4_yi": qf(H26_REMAIN_Q4_WAN / D("10000"), "0.0001"),
                "h26_q4_vs_26q3_pct": qf(H26_Q4_VS_26Q3_PCT, "0.01"),
                "h26_q4_vs_25q4_pct": qf(H26_Q4_VS_25Q4_PCT, "0.01"),
                "h27_vs_ttm_pct": qf(H27_VS_TTM_PCT, "0.01"),
                "h28_cagr_3y_pct": qf(H28_CAGR_3Y_PCT, "0.01"),
            },
            "new_sbc_amort_merged_wan": {k: qf(v, "0.01") for k, v in NEW_SBC_MERGED.items()},
            "hist_sbc_wan": {k: qf(v, "0.01") for k, v in SBC_HIST.items()},
            "est_new_in_26h1_wan": qf(est_new_in_26h1, "0.01"),
            "est_old_in_26h1_wan": qf(est_old_in_26h1, "0.01"),
            "est_old_per_quarter_wan": qf(est_old_per_q, "0.01"),
            "est_old_annualized_wan": qf(est_old_annualized, "0.01"),
        },
        "module7_compensation_and_rpt": {
            "key_mgmt_compensation_wan": {
                p: {k: qf(v, "0.01") for k, v in d.items()} for p, d in KEY_MGMT_PAY.items()
            },
            "km_sbc_pct_of_total": {"FY25": qf(KM_SBC_PCT_FY25, "0.01"), "26H1": qf(KM_SBC_PCT_26H1, "0.01")},
            "family_pay_26h1_yoy_pct": qf(FAM_YOY_26H1_PCT, "0.01"),
            "rpt_sales_hikvision": rpt_rows,
            "rpt_26h1_yoy_pct": qf(RPT_26H1_YOY_PCT, "0.01"),
            "rpt_govt_subsidy_passthrough_wan": {
                "FY24_hik_collected_for_lianyun": 4007.91,
                "FY24_lianyun_collected_for_hik": 755.63,
                "FY25_hik_collected_for_lianyun": 4851.09,
                "FY25_lianyun_collected_for_hik": 1064.38,
                "25H1_hik_collected_for_lianyun": 3073.59,
                "25H1_lianyun_collected_for_hik": 674.38,
                "26H1_hik_collected_for_lianyun": 0.0,
                "26H1_lianyun_collected_for_hik": 0.0,
            },
        },
        "assertions": assertion_log,
    }

    out_path = Path(__file__).resolve().parent / "联芸科技_第五章治理筹码定增回购与高管换防复算_20261223.json"
    out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"=== 联芸科技第 5 章 Decimal 校验汇总 ===")
    print(f"通过: {assertions_passed}  失败: {assertions_failed}")
    print(f"已落盘: {out_path}")
    print(f"方小玲表决权/经济权: {q(VOTING_FANG_PCT)}% / {q(ECON_FANG_PCT)}% (杠杆 {q(FANG_LEVERAGE)}x)")
    print(f"海康持股: {q(HIK_PCT)}% (经济超方小玲 +{q(HIK_VS_FANG_ECON_GAP_PCT)} pct, 表决落后 -{q(VOTING_FANG_PCT - HIK_PCT)} pct)")
    print(f"真实活跃流通盘: {int(TRUE_FREE_FLOAT):,} 股 ({q(TRUE_FREE_FLOAT_PCT)}%, {q(TRUE_FREE_FLOAT_MCAP_YI)} 亿)")
    print(f"2025 AGM 议案7 回避票 === 海康股数: {P7_RECUSED == S_HIK_BLOC}")
    print(f"2026 EGM3 海康支持陈炳军: {EGM_26_TOTAL == S_FANG_BLOC + S_HIK_BLOC + EGM_26_SMALL}")
    print(f"定增 44.8190 元满募临界 / 8 折需 MA20 {q(PP_MIN_FULL_MA20)} 元")
    print(f"FY24 分红=0, FY25 分红=2,300 万 (占 IPO 募净 {q(DIV_TO_IPO_PCT, '0.01')}%, 占 IPO+定增 {q(DIV_TO_IPO_PLUS_PP_PCT, '0.01')}%)")
    print(f"9M26 完成 2026 激励门槛: {q(H26_DONE_9M_PCT, '0.01')}%, Q4 仅需 {q(H26_REMAIN_Q4_WAN/D('10000'))} 亿")
    print(f"26H1 老平台隐含摊销: {q(est_old_in_26h1, '0.01')} 万 (年化 {q(est_old_annualized, '0.01')} 万 vs FY25 {SBC_HIST['FY25']} 万)")

    if assertions_failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
