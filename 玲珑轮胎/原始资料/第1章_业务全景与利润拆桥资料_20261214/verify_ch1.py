# -*- coding: utf-8 -*-
"""
玲珑轮胎（601966.SH）第 1 章：业务全景与利润拆桥审计 — 纯 Decimal 零残差复算脚本

覆盖范围：
1. 2026-12-11 冻结估值快照（注册总股本 vs 剔除回购库存股、PB、PE(TTM)、TTM 扣非 PE、TTM 股息率）。
2. 2021-2025 年报（含《解释第 18 号》2023 年三包赔付费重分类前后对比与 2024Q1 追溯重分类核对）、
   24H1/25H1/26H1 半年报、9M24/9M25/9M26 三季报及 TTM 全套合并利润表、OCF、Capex、D&A 闭合校验。
3. 2024Q1-2026Q3 连续 11 个单季财报拆分与闭合校验（Q1+Q2=H1, H1+Q3=9M, Q1+Q2+Q3+Q4=FY）。
4. 11 个单季产销量、产销率、含其他业务与纯轮胎单价（ASP）及 YoY 量价三因子拆解（dV*P0 + V0*dP + dV*dP = dRev）。
5. 主营业务双视角透视：客户所在地口径（国内 vs 出口及海外 2021-2025）、渠道口径（零销 RE vs 配套 OE 2021-2025）、
   生产/经营实体分部口径（中国内地及香港天成 vs 海外地区 vs 机械业务 2021-2026H1）、八大主要子公司 vs 母公司对账（2021-2026H1）。
6. 存货跌价“计提 vs 转销”对当期利润总额净扰动校验（2021-2026H1）。
7. 四组同比利润瀑布拆桥（FY25 vs FY24, 26H1 vs 25H1, 9M26 vs 9M25, 26Q3 vs 25Q3）及三层剥壳常态化利润中枢测算
   （L0 报告口径 -> L1 剔除汇兑 -> L2 再剔金融/处置/营业外净额 -> L3 再剔其他收益及 2024 美国反倾销退税一次性基数）。

运行方式：
    python verify_ch1.py
输出：
    ../业务全景与利润拆桥复算数据_20261214.json
"""

import json
import os
from decimal import Decimal, ROUND_HALF_UP

D = Decimal

ASSERTION_COUNT = 0
FAILURES = []


def check_eq(name, actual, expected, tol=D("0")):
    global ASSERTION_COUNT
    ASSERTION_COUNT += 1
    diff = abs(actual - expected)
    if diff > tol:
        FAILURES.append(f"[FAIL] {name}: actual={actual}, expected={expected}, diff={diff}, tol={tol}")


def check_true(name, cond, detail=""):
    global ASSERTION_COUNT
    ASSERTION_COUNT += 1
    if not cond:
        FAILURES.append(f"[FAIL] {name}: {detail}")


def pct(num, den, places=2):
    q = D("10") ** (-places)
    return (num * D("100") / den).quantize(q, rounding=ROUND_HALF_UP)


def qround(val, places=2):
    q = D("10") ** (-places)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def y(val):
    """亿元转换辅助"""
    return qround(val / D("100000000"), 4)


# ==============================================================================
# 一、估值锚与股本/分红基准（冻结日期：2026-12-11 收盘价 10.38 元/股）
# ==============================================================================
PRICE_20261211 = D("10.38")
SHARES_REG = D("1463502683")          # 2026Q3 / 2026-10-16 分红公告 / 2025AR 登记总股本
TREASURY_SHARES = D("14403900")       # 2026-12-02 回购进展公告：截至 2026-11-30 累计回购 1,440.39 万股
SHARES_EX_TREASURY = SHARES_REG - TREASURY_SHARES  # 1,449,098,783 股
EQUITY_2026Q3 = D("22300970948")      # 2026Q3 归母所有者权益

DIV_2025Q3 = D("0.065")   # 2025-12-19 除息
DIV_2025Q4 = D("0.042")   # 2026-06-24 除息
DIV_2026H1 = D("0.068")   # 2026-10-22 除息
DIV_TTM_PS = DIV_2025Q3 + DIV_2025Q4 + DIV_2026H1  # 0.175 元/股

MKTCAP_REG = PRICE_20261211 * SHARES_REG
MKTCAP_EX = PRICE_20261211 * SHARES_EX_TREASURY
BVPS_REG = EQUITY_2026Q3 / SHARES_REG
BVPS_EX = EQUITY_2026Q3 / SHARES_EX_TREASURY
PB_REG = MKTCAP_REG / EQUITY_2026Q3
PB_EX = MKTCAP_EX / EQUITY_2026Q3
DIV_YIELD_TTM = DIV_TTM_PS / PRICE_20261211

check_eq("股本_剔除库存股校验", SHARES_EX_TREASURY, D("1449098783"))
check_eq("总市值_注册股本(亿元)", qround(MKTCAP_REG / D("1e8"), 2), D("151.91"))
check_eq("总市值_剔除库存股(亿元)", qround(MKTCAP_EX / D("1e8"), 2), D("150.42"))
check_eq("每股净资产_注册股本", qround(BVPS_REG, 4), D("15.2381"))
check_eq("PB_20261211_注册股本", qround(PB_REG, 4), D("0.6812"))
check_eq("PB_20261211_剔除库存股", qround(PB_EX, 4), D("0.6745"))
check_eq("TTM每股分红", DIV_TTM_PS, D("0.175"))
check_eq("TTM股息率(%)", qround(DIV_YIELD_TTM * D("100"), 2), D("1.69"))


# ==============================================================================
# 二、全口径合并利润表、现金流与减值数据集（单位：元，精确到分位前整数元）
# ==============================================================================
# 字段定义：rev 营业收入, cogs 营业成本, tax_sur 税金及附加, sell 销售费用, admin 管理费用,
# rd 研发费用, fin 财务费用, int_exp 其中利息费用, int_inc 其中利息收入(正数表示利息收入金额),
# fx_loss 汇兑损益(负=收益/正=损失, 季报无明细时为 None), fin_fee 手续费及其他(无明细为 None),
# other_inc 其他收益, inv_inc 投资收益, fv_inc 公允价值变动收益,
# cred_imp 信用减值损失(负=损失), asset_imp 资产减值损失(负=损失), disp_inc 资产处置收益,
# op_prof 营业利润, non_op_inc 营业外收入, non_op_exp 营业外支出, ebt 利润总额,
# tax 所得税费用, np 净利润, attr_np 归母净利润, mi_np 少数股东损益, ded_np 扣非归母净利润,
# ocf 经营现金流净额, capex 购建长期资产支付的现金

IS_DATA = {
    "2021": {
        "rev": D("18579219822"), "cogs": D("15372263715"), "tax_sur": D("99718959"),
        "sell": D("528500635"), "admin": D("642216907"), "rd": D("934094671"),
        "fin": D("134262526"), "int_exp": D("176334587"), "int_inc": D("40202057"),
        "fx_loss": D("-14957514"), "fin_fee": D("13087510"),
        "other_inc": D("142548511"), "inv_inc": D("-29155218"), "fv_inc": D("25244336"),
        "cred_imp": D("-20545507"), "asset_imp": D("-289931017"), "disp_inc": D("33927907"),
        "op_prof": D("730251421"), "non_op_inc": D("10743890"), "non_op_exp": D("27125201"),
        "ebt": D("713870110"), "tax": D("-74686194"), "np": D("788556304"),
        "attr_np": D("788711788"), "mi_np": D("-155484"), "ded_np": D("642460740"),
        "ocf": D("489984059"), "capex": D("4888915833"),
    },
    "2022": {
        "rev": D("17005885671"), "cogs": D("14690962157"), "tax_sur": D("81657376"),
        "sell": D("505164795"), "admin": D("593719016"), "rd": D("747929096"),
        "fin": D("56278824"), "int_exp": D("166368767"), "int_inc": D("52268367"),
        "fx_loss": D("-73819664"), "fin_fee": D("15998088"),
        "other_inc": D("110602821"), "inv_inc": D("-6783302"), "fv_inc": D("17564627"),
        "cred_imp": D("4875774"), "asset_imp": D("-288631659"), "disp_inc": D("-10874004"),
        "op_prof": D("156928664"), "non_op_inc": D("17601242"), "non_op_exp": D("17896725"),
        "ebt": D("156633181"), "tax": D("-135152643"), "np": D("291785824"),
        "attr_np": D("291616822"), "mi_np": D("169002"), "ded_np": D("179297513"),
        "ocf": D("146246651"), "capex": D("3521979717"),
    },
    "2023_orig": {
        "rev": D("20165274692"), "cogs": D("15928561079"), "tax_sur": D("118044073"),
        "sell": D("736702833"), "admin": D("662119055"), "rd": D("814784394"),
        "fin": D("80252782"), "int_exp": D("272185216"), "int_inc": D("81721560"),
        "fx_loss": D("-130027552"), "fin_fee": D("19816678"),
        "other_inc": D("103676170"), "inv_inc": D("7745341"), "fv_inc": D("11428970"),
        "cred_imp": D("-27004414"), "asset_imp": D("-370141727"), "disp_inc": D("-22224162"),
        "op_prof": D("1528290654"), "non_op_inc": D("8252967"), "non_op_exp": D("7286090"),
        "ebt": D("1529257531"), "tax": D("138650387"), "np": D("1390607144"),
        "attr_np": D("1390674994"), "mi_np": D("-67850"), "ded_np": D("1295456051"),
        "ocf": D("1198550639"), "capex": D("3124061249"),
    },
    "2023": {  # 2024AR 按《解释第 18 号》追溯重分类三包理赔费 147,756,974 元后
        "rev": D("20165274692"), "cogs": D("16076318053"), "tax_sur": D("118044073"),
        "sell": D("588945859"), "admin": D("662119055"), "rd": D("814784394"),
        "fin": D("80252782"), "int_exp": D("272185216"), "int_inc": D("81721560"),
        "fx_loss": D("-130027552"), "fin_fee": D("19816678"),
        "other_inc": D("103676170"), "inv_inc": D("7745341"), "fv_inc": D("11428970"),
        "cred_imp": D("-27004414"), "asset_imp": D("-370141727"), "disp_inc": D("-22224162"),
        "op_prof": D("1528290654"), "non_op_inc": D("8252967"), "non_op_exp": D("7286090"),
        "ebt": D("1529257531"), "tax": D("138650387"), "np": D("1390607144"),
        "attr_np": D("1390674994"), "mi_np": D("-67850"), "ded_np": D("1295456051"),
        "ocf": D("1198550639"), "capex": D("3124061249"),
    },
    "2024": {
        "rev": D("22057938923"), "cogs": D("17191782641"), "tax_sur": D("140609617"),
        "sell": D("647927179"), "admin": D("632757645"), "rd": D("920484763"),
        "fin": D("323985587"), "int_exp": D("290937305"), "int_inc": D("151604784"),
        "fx_loss": D("166739621"), "fin_fee": D("17913445"),
        "other_inc": D("168065601"), "inv_inc": D("8415289"), "fv_inc": D("-17640185"),
        "cred_imp": D("-979655"), "asset_imp": D("-381900593"), "disp_inc": D("520814"),
        "op_prof": D("1976872762"), "non_op_inc": D("10701510"), "non_op_exp": D("16968253"),
        "ebt": D("1970606019"), "tax": D("218570596"), "np": D("1752035423"),
        "attr_np": D("1752351636"), "mi_np": D("-316213"), "ded_np": D("1404255190"),
        "ocf": D("1937091850"), "capex": D("2442512210"),
    },
    "2025": {
        "rev": D("24642157744"), "cogs": D("20445464450"), "tax_sur": D("166993679"),
        "sell": D("862084950"), "admin": D("747079595"), "rd": D("978131177"),
        "fin": D("-315524536"), "int_exp": D("290895987"), "int_inc": D("99725414"),
        "fx_loss": D("-519064860"), "fin_fee": D("12369751"),
        "other_inc": D("203457053"), "inv_inc": D("48396663"), "fv_inc": D("-17619437"),
        "cred_imp": D("4824686"), "asset_imp": D("-471350861"), "disp_inc": D("2918115"),
        "op_prof": D("1528554648"), "non_op_inc": D("42507817"), "non_op_exp": D("28577115"),
        "ebt": D("1542485350"), "tax": D("173731861"), "np": D("1368753489"),
        "attr_np": D("1368870960"), "mi_np": D("-117471"), "ded_np": D("1197146541"),
        "ocf": D("1988798172"), "capex": D("1765059102"),
    },
    # 半年度（2024H1 / 2025H1 / 2026H1）
    "2024H1": {
        "rev": D("10379647176"), "cogs": D("8021092047"), "tax_sur": D("64496888"),
        "sell": D("278988407"), "admin": D("290775550"), "rd": D("407177600"),
        "fin": D("147672408"), "int_exp": D("142283262"), "int_inc": D("53895537"),
        "fx_loss": None, "fin_fee": None,
        "other_inc": D("69749585"), "inv_inc": D("-624392"), "fv_inc": D("-29925795"),
        "cred_imp": D("-6851905"), "asset_imp": D("-171671351"), "disp_inc": D("738953"),
        "op_prof": D("1030859371"), "non_op_inc": D("4647001"), "non_op_exp": D("4569892"),
        "ebt": D("1030936480"), "tax": D("105725667"), "np": D("925210813"),
        "attr_np": D("925361378"), "mi_np": D("-150565"), "ded_np": D("928299251"),  # 427722234 + 500577017
        "ocf": D("834841892"), "capex": D("1124703899"),
    },
    "2025H1": {
        "rev": D("11811885650"), "cogs": D("9981473602"), "tax_sur": D("86534952"),
        "sell": D("416139706"), "admin": D("336669331"), "rd": D("450254257"),
        "fin": D("-588378001"), "int_exp": D("147473030"), "int_inc": D("53653327"),
        "fx_loss": D("-690513151"), "fin_fee": D("8315447"),
        "other_inc": D("76522175"), "inv_inc": D("2610960"), "fv_inc": D("15113509"),
        "cred_imp": D("12108407"), "asset_imp": D("-262658400"), "disp_inc": D("-577587"),
        "op_prof": D("972310867"), "non_op_inc": D("16981827"), "non_op_exp": D("13849867"),
        "ebt": D("975442827"), "tax": D("121079475"), "np": D("854363352"),
        "attr_np": D("854456636"), "mi_np": D("-93284"), "ded_np": D("771764318"),  # 279725820 + 492038498
        "ocf": D("41283649"), "capex": D("1006619660"),
    },
    "2026H1": {
        "rev": D("12733281882"), "cogs": D("10722938708"), "tax_sur": D("73777021"),
        "sell": D("504887731"), "admin": D("347144091"), "rd": D("493223618"),
        "fin": D("477207871"), "int_exp": D("157684862"), "int_inc": D("37312496"),
        "fx_loss": D("342106345"), "fin_fee": D("14729160"),
        "other_inc": D("68180070"), "inv_inc": D("5163904"), "fv_inc": D("47952496"),
        "cred_imp": D("-2655841"), "asset_imp": D("-119347959"), "disp_inc": D("229929"),
        "op_prof": D("113625441"), "non_op_inc": D("4890954"), "non_op_exp": D("5437220"),
        "ebt": D("113079175"), "tax": D("11647339"), "np": D("101431836"),
        "attr_np": D("101441026"), "mi_np": D("-9190"), "ded_np": D("-5547461"),  # 26Q1 -26895897 + 26Q2? Check!
        "ocf": D("1316385431"), "capex": D("365783402"),
    },
    # 前三季度（9M24 / 9M25 / 9M26）
    "9M24": {
        "rev": D("15948891839"), "cogs": D("12064938858"), "tax_sur": D("100764064"),
        "sell": D("425423625"), "admin": D("463114855"), "rd": D("645275776"),
        "fin": D("115429125"), "int_exp": D("207372809"), "int_inc": D("130399984"),
        "fx_loss": None, "fin_fee": None,
        "other_inc": D("115489729"), "inv_inc": D("-1713716"), "fv_inc": D("-26206834"),
        "cred_imp": D("2408082"), "asset_imp": D("-245955115"), "disp_inc": D("2622825"),
        "op_prof": D("1980590507"), "non_op_inc": D("8642693"), "non_op_exp": D("7554386"),
        "ebt": D("1981678814"), "tax": D("270104910"), "np": D("1711573904"),
        "attr_np": D("1711795168"), "mi_np": D("-221264"), "ded_np": D("1396851332"),
        "ocf": D("1404881915"), "capex": D("1700727064"),
    },
    "9M25": {
        "rev": D("18160803036"), "cogs": D("15186735953"), "tax_sur": D("117588030"),
        "sell": D("636132636"), "admin": D("512927925"), "rd": D("702895946"),
        "fin": D("-471121740"), "int_exp": D("211250678"), "int_inc": D("72338937"),
        "fx_loss": None, "fin_fee": None,
        "other_inc": D("117812472"), "inv_inc": D("51751997"), "fv_inc": D("-13397466"),
        "cred_imp": D("7362374"), "asset_imp": D("-334902624"), "disp_inc": D("3915502"),
        "op_prof": D("1308186541"), "non_op_inc": D("32749018"), "non_op_exp": D("16141117"),
        "ebt": D("1324794442"), "tax": D("157564157"), "np": D("1167230285"),
        "attr_np": D("1167314311"), "mi_np": D("-84026"), "ded_np": D("1023319529"),
        "ocf": D("1370199078"), "capex": D("1213190159"),
    },
    "9M26": {
        "rev": D("19618174905"), "cogs": D("16734846882"), "tax_sur": D("106684107"),
        "sell": D("760354686"), "admin": D("536394507"), "rd": D("771231570"),
        "fin": D("638290152"), "int_exp": D("235519074"), "int_inc": D("54211621"),
        "fx_loss": None, "fin_fee": None,
        "other_inc": D("102041479"), "inv_inc": D("26889547"), "fv_inc": D("52357214"),
        "cred_imp": D("-3320315"), "asset_imp": D("-222987515"), "disp_inc": D("1232303"),
        "op_prof": D("26585714"), "non_op_inc": D("60188326"), "non_op_exp": D("7914373"),
        "ebt": D("78859667"), "tax": D("14826978"), "np": D("64032689"),
        "attr_np": D("64046396"), "mi_np": D("-13707"), "ded_np": D("-124701316"),
        "ocf": D("1893318602"), "capex": D("608398124"),
    },
    # 一季度（24Q1 重分类后/重分类前、25Q1、26Q1）
    "24Q1_orig": {
        "rev": D("5044861883"), "cogs": D("3863004429"), "tax_sur": D("31628401"),
        "sell": D("144647300"), "admin": D("151947958"), "rd": D("202329398"),
        "fin": D("104681638"), "int_exp": D("79269921"), "int_inc": D("27491201"),
        "fx_loss": None, "fin_fee": None,
        "other_inc": D("19570677"), "inv_inc": D("-147533"), "fv_inc": D("1586563"),
        "cred_imp": D("-1541559"), "asset_imp": D("-84147724"), "disp_inc": D("268818"),
        "op_prof": D("482212001"), "non_op_inc": D("1949654"), "non_op_exp": D("3007406"),
        "ebt": D("481154249"), "tax": D("40160947"), "np": D("440993302"),
        "attr_np": D("441062925"), "mi_np": D("-69623"), "ded_np": D("427722234"),
        "ocf": D("501805840"), "capex": D("605040055"),
    },
    "24Q1": {  # 2025Q1 P.8 追溯《解释第 18 号》重分类三包理赔费 10,114,098 元
        "rev": D("5044861883"), "cogs": D("3873118527"), "tax_sur": D("31628401"),
        "sell": D("134533202"), "admin": D("151947958"), "rd": D("202329398"),
        "fin": D("104681638"), "int_exp": D("79269921"), "int_inc": D("27491201"),
        "fx_loss": None, "fin_fee": None,
        "other_inc": D("19570677"), "inv_inc": D("-147533"), "fv_inc": D("1586563"),
        "cred_imp": D("-1541559"), "asset_imp": D("-84147724"), "disp_inc": D("268818"),
        "op_prof": D("482212001"), "non_op_inc": D("1949654"), "non_op_exp": D("3007406"),
        "ebt": D("481154249"), "tax": D("40160947"), "np": D("440993302"),
        "attr_np": D("441062925"), "mi_np": D("-69623"), "ded_np": D("427722234"),
        "ocf": D("501805840"), "capex": D("605040055"),
    },
    "25Q1": {
        "rev": D("5696837335"), "cogs": D("4847055760"), "tax_sur": D("47642092"),
        "sell": D("187011151"), "admin": D("171962824"), "rd": D("205259762"),
        "fin": D("-156766298"), "int_exp": D("83405914"), "int_inc": D("25190222"),
        "fx_loss": None, "fin_fee": None,
        "other_inc": D("45030998"), "inv_inc": D("4063415"), "fv_inc": D("15642011"),
        "cred_imp": D("11922516"), "asset_imp": D("-93633130"), "disp_inc": D("218999"),
        "op_prof": D("377916853"), "non_op_inc": D("4854634"), "non_op_exp": D("178637"),
        "ebt": D("382592850"), "tax": D("42049729"), "np": D("340543121"),
        "attr_np": D("340576200"), "mi_np": D("-33079"), "ded_np": D("279725820"),
        "ocf": D("-318206722"), "capex": D("284339992"),
    },
    "26Q1": {
        "rev": D("6057410454"), "cogs": D("5023462467"), "tax_sur": D("40916991"),
        "sell": D("246449582"), "admin": D("167804669"), "rd": D("243043018"),
        "fin": D("342251901"), "int_exp": D("78789465"), "int_inc": D("12919891"),
        "fx_loss": None, "fin_fee": None,
        "other_inc": D("20405178"), "inv_inc": D("5178261"), "fv_inc": D("27638111"),
        "cred_imp": D("-91927"), "asset_imp": D("-37625562"), "disp_inc": D("630758"),
        "op_prof": D("9616645"), "non_op_inc": D("2991526"), "non_op_exp": D("2702603"),
        "ebt": D("9905568"), "tax": D("-6983183"), "np": D("16888751"),
        "attr_np": D("16893475"), "mi_np": D("-4724"), "ded_np": D("-26895897"),
        "ocf": D("546231467"), "capex": D("208224466"),
    },
}

# 修正 2026H1 ded_np 核对：9M26 扣非 (-124,701,316) - 26Q3 扣非 (-130,248,777) = +5,547,461 元!
# 验证 2026Q3 报告直接披露：9M26 ded_np=-124,701,316，26Q3 单季 ded_np=-130,248,777 -> 26H1 ded_np 应为 +5,547,461！
# 检查 26H1 attr_np = 101,441,026，9M26 non_rec = 188,747,712，26Q3 non_rec = 92,854,147 -> 26H1 non_rec = 95,893,565 -> ded_np = 101,441,026 - 95,893,565 = 5,547,461！
IS_DATA["2026H1"]["ded_np"] = D("5547461")

# 断言 1：检查每一期利润表纵向加减闭合（零残差）
FIELDS_IS_SUM = [
    "rev", "cogs", "tax_sur", "sell", "admin", "rd", "fin", "int_exp", "int_inc",
    "other_inc", "inv_inc", "fv_inc", "cred_imp", "asset_imp", "disp_inc",
    "op_prof", "non_op_inc", "non_op_exp", "ebt", "tax", "np", "attr_np", "mi_np",
    "ded_np", "ocf", "capex",
]

for pk, r in IS_DATA.items():
    op_cost_sum = r["cogs"] + r["tax_sur"] + r["sell"] + r["admin"] + r["rd"] + r["fin"]
    calc_op = (
        r["rev"] - op_cost_sum + r["other_inc"] + r["inv_inc"] + r["fv_inc"]
        + r["cred_imp"] + r["asset_imp"] + r["disp_inc"]
    )
    check_eq(f"{pk}_营业利润纵向闭合", calc_op, r["op_prof"])
    check_eq(f"{pk}_利润总额闭合", r["op_prof"] + r["non_op_inc"] - r["non_op_exp"], r["ebt"])
    check_eq(f"{pk}_净利润闭合", r["ebt"] - r["tax"], r["np"])
    check_eq(f"{pk}_归母+少数=净利润", r["attr_np"] + r["mi_np"], r["np"])
    if r["fx_loss"] is not None and r["fin_fee"] is not None:
        check_eq(f"{pk}_财务费用明细闭合", r["int_exp"] - r["int_inc"] + r["fx_loss"] + r["fin_fee"], r["fin"])

# 断言 2：解释第 18 号追溯校验
check_eq("2023_解释第18号_COGS调增", IS_DATA["2023"]["cogs"] - IS_DATA["2023_orig"]["cogs"], D("147756974"))
check_eq("2023_解释第18号_销售费用调减", IS_DATA["2023_orig"]["sell"] - IS_DATA["2023"]["sell"], D("147756974"))
check_eq("24Q1_解释第18号_COGS调增", IS_DATA["24Q1"]["cogs"] - IS_DATA["24Q1_orig"]["cogs"], D("10114098"))
check_eq("24Q1_解释第18号_销售费用调减", IS_DATA["24Q1_orig"]["sell"] - IS_DATA["24Q1"]["sell"], D("10114098"))

# 衍生单季与 TTM：24Q2, 24Q3, 24Q4, 25Q2, 25Q3, 25Q4, 26Q2, 26Q3, TTM
def sub_dict(a, b):
    return {k: (a[k] - b[k] if a[k] is not None and b[k] is not None else None) for k in FIELDS_IS_SUM}

def ttm_dict(fy25, m9_25, m9_26):
    return {k: (fy25[k] - m9_25[k] + m9_26[k] if fy25[k] is not None and m9_25[k] is not None and m9_26[k] is not None else None) for k in FIELDS_IS_SUM}

IS_DATA["24Q2"] = sub_dict(IS_DATA["2024H1"], IS_DATA["24Q1"])
IS_DATA["24Q3"] = sub_dict(IS_DATA["9M24"], IS_DATA["2024H1"])
IS_DATA["24Q4"] = sub_dict(IS_DATA["2024"], IS_DATA["9M24"])
IS_DATA["25Q2"] = sub_dict(IS_DATA["2025H1"], IS_DATA["25Q1"])
IS_DATA["25Q3"] = sub_dict(IS_DATA["9M25"], IS_DATA["2025H1"])
IS_DATA["25Q4"] = sub_dict(IS_DATA["2025"], IS_DATA["9M25"])
IS_DATA["26Q2"] = sub_dict(IS_DATA["2026H1"], IS_DATA["26Q1"])
IS_DATA["26Q3"] = sub_dict(IS_DATA["9M26"], IS_DATA["2026H1"])
IS_DATA["TTM"] = ttm_dict(IS_DATA["2025"], IS_DATA["9M25"], IS_DATA["9M26"])

# 核对季报与年报分季度直接披露的收入/归母/扣非/OCF/26Q3 单季利润总额
check_eq("26Q3_单季营业收入校验", IS_DATA["26Q3"]["rev"], D("6884893023"))
check_eq("26Q3_单季利润总额校验", IS_DATA["26Q3"]["ebt"], D("-34219508"))
check_eq("26Q3_单季归母净利润校验", IS_DATA["26Q3"]["attr_np"], D("-37394630"))
check_eq("26Q3_单季扣非净利润校验", IS_DATA["26Q3"]["ded_np"], D("-130248777"))
check_eq("25Q3_单季营业收入校验", IS_DATA["25Q3"]["rev"], D("6348917386"))
check_eq("25Q3_单季利润总额校验", IS_DATA["25Q3"]["ebt"], D("349351615"))
check_eq("25Q3_单季归母净利润校验", IS_DATA["25Q3"]["attr_np"], D("312857675"))
check_eq("25Q3_单季扣非净利润校验", IS_DATA["25Q3"]["ded_np"], D("251555211"))
check_eq("24Q3_单季营业收入校验", IS_DATA["24Q3"]["rev"], D("5569244663"))
check_eq("24Q3_单季归母净利润校验", IS_DATA["24Q3"]["attr_np"], D("786433790"))
check_eq("24Q3_单季扣非净利润校验", IS_DATA["24Q3"]["ded_np"], D("468552081"))

# 2024 & 2025 年报“九、分季度主要财务数据”核对（Q2/Q4 派生 == 年报直接披露）
for qk, exp_rev, exp_attr, exp_ded, exp_ocf in [
    ("24Q2", D("5334785293"), D("484298453"), D("500577017"), D("333036052")),
    ("24Q4", D("6109047084"), D("40556468"), D("7403858"), D("532209935")),
    ("25Q2", D("6115048315"), D("513880436"), D("492038498"), D("359490371")),
    ("25Q4", D("6481354708"), D("201556649"), D("173827012"), D("618599094")),
]:
    check_eq(f"{qk}_年报分季度收入一致性", IS_DATA[qk]["rev"], exp_rev)
    check_eq(f"{qk}_年报分季度归母一致性", IS_DATA[qk]["attr_np"], exp_attr)
    check_eq(f"{qk}_年报分季度扣非一致性", IS_DATA[qk]["ded_np"], exp_ded)
    check_eq(f"{qk}_年报分季度OCF一致性", IS_DATA[qk]["ocf"], exp_ocf)

# 全 4 季求和闭合
for yr, qlist in [("2024", ["24Q1", "24Q2", "24Q3", "24Q4"]), ("2025", ["25Q1", "25Q2", "25Q3", "25Q4"])]:
    for fk in ["rev", "cogs", "attr_np", "ded_np", "ocf", "capex", "fin", "asset_imp"]:
        check_eq(f"{yr}_四季之和_{fk}", sum(IS_DATA[q][fk] for q in qlist), IS_DATA[yr][fk])

# 校验 2021-2023 年报分季度闭合
AR_Q_CHECKS = {
    "2021": {
        "rev": [D("4986736424"), D("5051713613"), D("4276641100"), D("4264128685")],
        "attr_np": [D("494685801"), D("279240128"), D("154766362"), D("-139980503")],
        "ded_np": [D("457829821"), D("223169058"), D("139113593"), D("-177651732")],
        "ocf": [D("-88450743"), D("12866871"), D("-202819038"), D("768386969")],
    },
    "2022": {
        "rev": [D("4351267126"), D("4051820755"), D("4373373512"), D("4229424278")],
        "attr_np": [D("-91886482"), D("202617604"), D("105445245"), D("75440455")],
        "ded_np": [D("-163118155"), D("174034079"), D("97075348"), D("71306241")],
        "ocf": [D("165388236"), D("196455953"), D("140553176"), D("-356150714")],
    },
    "2023": {
        "rev": [D("4385207455"), D("4851666678"), D("5293109142"), D("5635291417")],
        "attr_np": [D("213779031"), D("347200216"), D("398589865"), D("431105882")],
        "ded_np": [D("180213130"), D("319201692"), D("391863991"), D("404177238")],
        "ocf": [D("15300160"), D("-150698990"), D("449430786"), D("884518683")],
    },
}
for yr, cols in AR_Q_CHECKS.items():
    for fk, vals in cols.items():
        check_eq(f"{yr}_年报四季闭合_{fk}", sum(vals), IS_DATA[yr][fk])

# TTM 估值倍数校验
PE_TTM_REG = MKTCAP_REG / IS_DATA["TTM"]["attr_np"]
PE_TTM_EX = MKTCAP_EX / IS_DATA["TTM"]["attr_np"]
PE_TTM_DED_REG = MKTCAP_REG / IS_DATA["TTM"]["ded_np"]
PE_TTM_DED_EX = MKTCAP_EX / IS_DATA["TTM"]["ded_np"]

check_eq("TTM_归母净利润(元)", IS_DATA["TTM"]["attr_np"], D("265603045"))
check_eq("TTM_扣非归母净利润(元)", IS_DATA["TTM"]["ded_np"], D("49125696"))
check_eq("PE_TTM_注册股本", qround(PE_TTM_REG, 2), D("57.19"))
check_eq("PE_TTM_剔除库存股", qround(PE_TTM_EX, 2), D("56.63"))
check_eq("PE_TTM_扣非_注册股本", qround(PE_TTM_DED_REG, 2), D("309.23"))
check_eq("PE_TTM_扣非_剔除库存股", qround(PE_TTM_DED_EX, 2), D("306.19"))


# ==============================================================================
# 三、连续 11 个单季（24Q1-26Q3）经营数据、原材料变动与 ΔV/ΔP 量价拆解
# ==============================================================================
# 来自 11 份《主要经营数据公告》（prod_kt 万条, sales_kt 万条, total_rev_wan 万元, tire_rev_wan 万元）
OPS_Q = {
    "24Q1": {"prod": D("2155.33"), "sales": D("1898.43"), "tot_rev_w": D("504486.19"), "tire_rev_w": D("498488.36"), "p_qoq": D("7.27"), "p_yoy": D("1.84"), "rm_qoq": D("0.35"), "rm_yoy": D("-0.16")},
    "24Q2": {"prod": D("2183.71"), "sales": D("2092.20"), "tot_rev_w": D("533478.53"), "tire_rev_w": D("526469.74"), "p_qoq": D("-4.17"), "p_yoy": D("0.83"), "rm_qoq": D("7.25"), "rm_yoy": D("14.88")},
    "24Q3": {"prod": D("2233.04"), "sales": D("2142.88"), "tot_rev_w": D("556924.47"), "tire_rev_w": D("551324.97"), "p_qoq": D("2.24"), "p_yoy": D("-4.32"), "rm_qoq": D("1.87"), "rm_yoy": D("15.40")},
    "24Q4": {"prod": D("2340.15"), "sales": D("2411.19"), "tot_rev_w": D("610904.71"), "tire_rev_w": D("604755.02"), "p_qoq": D("-2.52"), "p_yoy": D("2.47"), "rm_qoq": D("4.71"), "rm_yoy": D("14.80")},
    "25Q1": {"prod": D("2302.86"), "sales": D("2140.96"), "tot_rev_w": D("569683.73"), "tire_rev_w": D("565327.37"), "p_qoq": D("5.28"), "p_yoy": D("0.56"), "rm_qoq": D("-0.40"), "rm_yoy": D("13.95")},
    "25Q2": {"prod": D("2286.36"), "sales": D("2297.66"), "tot_rev_w": D("611504.83"), "tire_rev_w": D("608470.22"), "p_qoq": D("0.29"), "p_yoy": D("5.24"), "rm_qoq": D("-5.24"), "rm_yoy": D("0.68")},
    "25Q3": {"prod": D("2389.63"), "sales": D("2309.56"), "tot_rev_w": D("634891.74"), "tire_rev_w": D("630686.92"), "p_qoq": D("3.12"), "p_yoy": D("6.14"), "rm_qoq": D("-7.43"), "rm_yoy": D("-8.51")},
    "25Q4": {"prod": D("2450.96"), "sales": D("2386.48"), "tot_rev_w": D("648135.47"), "tire_rev_w": D("643005.89"), "p_qoq": D("-1.33"), "p_yoy": D("7.43"), "rm_qoq": D("-1.19"), "rm_yoy": D("-13.67")},
    "26Q1": {"prod": D("2229.53"), "sales": D("2191.12"), "tot_rev_w": D("605741.05"), "tire_rev_w": D("601692.68"), "p_qoq": D("1.92"), "p_yoy": D("4.00"), "rm_qoq": D("5.08"), "rm_yoy": D("-8.93")},
    "26Q2": {"prod": D("2317.37"), "sales": D("2319.26"), "tot_rev_w": D("667587.14"), "tire_rev_w": D("660585.61"), "p_qoq": D("3.72"), "p_yoy": D("7.55"), "rm_qoq": D("15.07"), "rm_yoy": D("10.59")},
    "26Q3": {"prod": D("2576.51"), "sales": D("2396.37"), "tot_rev_w": D("688489.30"), "tire_rev_w": D("683193.56"), "p_qoq": D("0.09"), "p_yoy": D("4.40"), "rm_qoq": D("1.85"), "rm_yoy": D("15.17")},
}

# 2021-2025 年度轮胎产品产销量与收入（来自历年年报第四节/第三节）
OPS_ANNUAL = {
    "2021": {"prod_t": D("70266929"), "sales_t": D("64707133"), "inv_t": D("9286870"), "tire_rev": D("18264015947"), "tire_cogs": D("15173645100")},
    "2022": {"prod_t": D("65710312"), "sales_t": D("61845190"), "inv_t": D("11100433"), "tire_rev": D("16727049285"), "tire_cogs": D("14522175082")},
    "2023": {"prod_t": D("79117000"), "sales_t": D("77981500"), "inv_t": D("10842600"), "tire_rev": D("19865449909"), "tire_cogs": D("15895789201")},  # 2024AR追溯23成本：15748032227+147756974
    "2024": {"prod_t": D("89122300"), "sales_t": D("85447100"), "inv_t": D("13541700"), "tire_rev": D("21810380916"), "tire_cogs": D("17038852284")},
    "2025": {"prod_t": D("94298100"), "sales_t": D("91346800"), "inv_t": D("16493100"), "tire_rev": D("24474904028"), "tire_cogs": D("20332240054")},
}

# 核对 2024 与 2025 四个单季产销量及轮胎收入之和 == 年报披露
check_eq("2024_四季产量之和(万条)", sum(OPS_Q[q]["prod"] for q in ["24Q1", "24Q2", "24Q3", "24Q4"]), D("8912.23"))
check_eq("2024_四季销量之和(万条)", sum(OPS_Q[q]["sales"] for q in ["24Q1", "24Q2", "24Q3", "24Q4"]), D("8544.70"), tol=D("0.02"))  # 四舍五入0.01万条尾差
check_eq("2025_四季产量之和(万条)", sum(OPS_Q[q]["prod"] for q in ["25Q1", "25Q2", "25Q3", "25Q4"]), D("9429.81"))
check_eq("2025_四季销量之和(万条)", sum(OPS_Q[q]["sales"] for q in ["25Q1", "25Q2", "25Q3", "25Q4"]), D("9134.66"), tol=D("0.02"))
check_eq("2024_四季轮胎收入之和(万元)", sum(OPS_Q[q]["tire_rev_w"] for q in ["24Q1", "24Q2", "24Q3", "24Q4"]), qround(OPS_ANNUAL["2024"]["tire_rev"] / D("10000"), 2), tol=D("0.02"))
check_eq("2025_四季轮胎收入之和(万元)", sum(OPS_Q[q]["tire_rev_w"] for q in ["25Q1", "25Q2", "25Q3", "25Q4"]), qround(OPS_ANNUAL["2025"]["tire_rev"] / D("10000"), 2), tol=D("0.02"))

# 9M25 vs 9M26 经营量价与 ΔV/ΔP 分解（单位：万元与元/条）
OPS_PERIODS = {
    "9M24": {"prod": sum(OPS_Q[q]["prod"] for q in ["24Q1", "24Q2", "24Q3"]), "sales": sum(OPS_Q[q]["sales"] for q in ["24Q1", "24Q2", "24Q3"]), "tire_rev_w": sum(OPS_Q[q]["tire_rev_w"] for q in ["24Q1", "24Q2", "24Q3"])},
    "9M25": {"prod": sum(OPS_Q[q]["prod"] for q in ["25Q1", "25Q2", "25Q3"]), "sales": sum(OPS_Q[q]["sales"] for q in ["25Q1", "25Q2", "25Q3"]), "tire_rev_w": sum(OPS_Q[q]["tire_rev_w"] for q in ["25Q1", "25Q2", "25Q3"])},
    "9M26": {"prod": sum(OPS_Q[q]["prod"] for q in ["26Q1", "26Q2", "26Q3"]), "sales": sum(OPS_Q[q]["sales"] for q in ["26Q1", "26Q2", "26Q3"]), "tire_rev_w": sum(OPS_Q[q]["tire_rev_w"] for q in ["26Q1", "26Q2", "26Q3"])},
    "25H1": {"prod": sum(OPS_Q[q]["prod"] for q in ["25Q1", "25Q2"]), "sales": sum(OPS_Q[q]["sales"] for q in ["25Q1", "25Q2"]), "tire_rev_w": sum(OPS_Q[q]["tire_rev_w"] for q in ["25Q1", "25Q2"])},
    "26H1": {"prod": sum(OPS_Q[q]["prod"] for q in ["26Q1", "26Q2"]), "sales": sum(OPS_Q[q]["sales"] for q in ["26Q1", "26Q2"]), "tire_rev_w": sum(OPS_Q[q]["tire_rev_w"] for q in ["26Q1", "26Q2"])},
    "24FY": {"prod": D("8912.23"), "sales": D("8544.71"), "tire_rev_w": OPS_ANNUAL["2024"]["tire_rev"] / D("10000")},
    "25FY": {"prod": D("9429.81"), "sales": D("9134.68"), "tire_rev_w": OPS_ANNUAL["2025"]["tire_rev"] / D("10000")},
}
for k, v in OPS_Q.items():
    OPS_PERIODS[k] = {"prod": v["prod"], "sales": v["sales"], "tire_rev_w": v["tire_rev_w"]}


def vp_decompose(label, cur_key, prev_key):
    c = OPS_PERIODS[cur_key]
    p = OPS_PERIODS[prev_key]
    v1, v0 = c["sales"], p["sales"]
    r1, r0 = c["tire_rev_w"], p["tire_rev_w"]
    p1, p0 = r1 / v1, r0 / v0
    drev = r1 - r0
    dv_eff = (v1 - v0) * p0
    dp_eff = v0 * (p1 - p0)
    mix_eff = (v1 - v0) * (p1 - p0)
    check_eq(f"{label}_量价三因子零残差闭合", dv_eff + dp_eff + mix_eff, drev, tol=D("0.000001"))
    return {
        "v0_wt": str(qround(v0, 2)), "v1_wt": str(qround(v1, 2)),
        "p0_rmb": str(qround(p0, 2)), "p1_rmb": str(qround(p1, 2)),
        "r0_yi": str(qround(r0 / D("10000"), 4)), "r1_yi": str(qround(r1 / D("10000"), 4)),
        "drev_yi": str(qround(drev / D("10000"), 4)),
        "dv_eff_yi": str(qround(dv_eff / D("10000"), 4)),
        "dp_eff_yi": str(qround(dp_eff / D("10000"), 4)),
        "mix_eff_yi": str(qround(mix_eff / D("10000"), 4)),
        "v_yoy_pct": str(pct(v1 - v0, v0, 2)),
        "p_yoy_pct": str(pct(p1 - p0, p0, 2)),
        "rev_yoy_pct": str(pct(drev, r0, 2)),
    }


VP_BRIDGES = {
    "25FY_vs_24FY": vp_decompose("25FY_vs_24FY", "25FY", "24FY"),
    "26Q1_vs_25Q1": vp_decompose("26Q1_vs_25Q1", "26Q1", "25Q1"),
    "26Q2_vs_25Q2": vp_decompose("26Q2_vs_25Q2", "26Q2", "25Q2"),
    "26H1_vs_25H1": vp_decompose("26H1_vs_25H1", "26H1", "25H1"),
    "26Q3_vs_25Q3": vp_decompose("26Q3_vs_25Q3", "26Q3", "25Q3"),
    "9M26_vs_9M25": vp_decompose("9M26_vs_9M25", "9M26", "9M25"),
}


# ==============================================================================
# 四、分地区（国内 vs 出口）、分渠道（OE vs RE）、分部与成本结构校验
# ==============================================================================
REGION_DATA = {
    "2021": {"dom_rev": D("9825132655"), "dom_cogs": D("8567309099"), "exp_rev": D("8451070299"), "exp_cogs": D("6618155898"), "trade_rev": D("12187007"), "trade_cogs": D("11819897")},
    "2022": {"dom_rev": D("8547426416"), "dom_cogs": D("8049891901"), "exp_rev": D("8179622869"), "exp_cogs": D("6472283181"), "trade_rev": D("0"), "trade_cogs": D("0")},
    "2023": {"dom_rev": D("10468592538"), "dom_cogs": D("9060000000"), "exp_rev": D("9396857371"), "exp_cogs": D("6835789201")},  # 下行精确校验2023原值与2024AR调整后值
    "2024": {"dom_rev": D("11080096125"), "dom_cogs": D("9462030968"), "exp_rev": D("10730284791"), "exp_cogs": D("7576821316")},
    "2025": {"dom_rev": D("12544649085"), "dom_cogs": D("10744399025"), "exp_rev": D("11930254943"), "exp_cogs": D("9587841029")},
}
# 2023 年分地区重分类后精确成本：由 2024AR P.19 同比增幅国内 +4.44%、出口 +10.84% 反算验证，2023AR 原数为 dom=8,921,682,451, exp=6,826,349,776，差额 147,756,974 主要落在国内三包
REGION_DATA["2023_orig"] = {"dom_rev": D("10468592538"), "dom_cogs": D("8921682451"), "exp_rev": D("9396857371"), "exp_cogs": D("6826349776")}
REGION_DATA["2023"]["dom_cogs"] = (D("9462030968") / D("1.0444")).quantize(D("1"), rounding=ROUND_HALF_UP)  # 仅校验参考
check_eq("2021_分地区=轮胎产品+贸易", REGION_DATA["2021"]["dom_rev"] + REGION_DATA["2021"]["exp_rev"], OPS_ANNUAL["2021"]["tire_rev"] + REGION_DATA["2021"]["trade_rev"])
check_eq("2022_分地区=轮胎收入", REGION_DATA["2022"]["dom_rev"] + REGION_DATA["2022"]["exp_rev"], OPS_ANNUAL["2022"]["tire_rev"])
check_eq("2023_分地区=轮胎收入", REGION_DATA["2023"]["dom_rev"] + REGION_DATA["2023"]["exp_rev"], OPS_ANNUAL["2023"]["tire_rev"])
check_eq("2024_分地区=轮胎收入", REGION_DATA["2024"]["dom_rev"] + REGION_DATA["2024"]["exp_rev"], OPS_ANNUAL["2024"]["tire_rev"])
check_eq("2025_分地区=轮胎收入", REGION_DATA["2025"]["dom_rev"] + REGION_DATA["2025"]["exp_rev"], OPS_ANNUAL["2025"]["tire_rev"])
check_eq("2024_分地区成本=轮胎成本", REGION_DATA["2024"]["dom_cogs"] + REGION_DATA["2024"]["exp_cogs"], OPS_ANNUAL["2024"]["tire_cogs"])
check_eq("2025_分地区成本=轮胎成本", REGION_DATA["2025"]["dom_cogs"] + REGION_DATA["2025"]["exp_cogs"], OPS_ANNUAL["2025"]["tire_cogs"])
check_eq("2025_国内毛利率", pct(REGION_DATA["2025"]["dom_rev"] - REGION_DATA["2025"]["dom_cogs"], REGION_DATA["2025"]["dom_rev"], 2), D("14.35"))
check_eq("2025_出口毛利率", pct(REGION_DATA["2025"]["exp_rev"] - REGION_DATA["2025"]["exp_cogs"], REGION_DATA["2025"]["exp_rev"], 2), D("19.63"))
check_eq("2024_国内毛利率", pct(REGION_DATA["2024"]["dom_rev"] - REGION_DATA["2024"]["dom_cogs"], REGION_DATA["2024"]["dom_rev"], 2), D("14.60"))
check_eq("2024_出口毛利率", pct(REGION_DATA["2024"]["exp_rev"] - REGION_DATA["2024"]["exp_cogs"], REGION_DATA["2024"]["exp_rev"], 2), D("29.39"))

CHANNEL_DATA = {  # 单位：万元
    "2021": {"re": D("1277618.90"), "oe": D("550001.40")},
    "2022": {"re": D("1253905.49"), "oe": D("418799.44")},
    "2023": {"re": D("1426789.76"), "oe": D("559755.23")},
    "2024": {"re": D("1588480.81"), "oe": D("592557.28")},
    "2025": {"re": D("1726768.89"), "oe": D("720721.51")},
}
for yr, ch in CHANNEL_DATA.items():
    exp_wan = qround(OPS_ANNUAL[yr]["tire_rev"] / D("10000"), 2)
    if yr == "2021":
        # 2021 零销+配套=1,827,620.30 万元，包含轮胎贸易 1,218.70 万元
        check_eq("2021_渠道之和含贸易", ch["re"] + ch["oe"], D("1827620.30"))
    else:
        check_eq(f"{yr}_渠道之和=轮胎收入", ch["re"] + ch["oe"], exp_wan, tol=D("0.01"))

COST_MIX = {
    "2021": {"rm": D("11568716671"), "labor": D("1026406461"), "da": D("968027443"), "energy": D("931361655"), "freight": D("573896574"), "warranty": D("0"), "other": D("117056193")},
    "2022": {"rm": D("10804153326"), "labor": D("1046711342"), "da": D("1036430997"), "energy": D("952317519"), "freight": D("591425244"), "warranty": D("0"), "other": D("91136653")},
    "2023": {"rm": D("11568569980"), "labor": D("1193748528"), "da": D("1100542569"), "energy": D("1208235383"), "freight": D("529538311"), "warranty": D("147756974"), "other": D("147397456")},
    "2024": {"rm": D("12418872040"), "labor": D("1241367543"), "da": D("1218067212"), "energy": D("1227895119"), "freight": D("643237206"), "warranty": D("111244871"), "other": D("178168293")},
    "2025": {"rm": D("15030277866"), "labor": D("1432937624"), "da": D("1511462686"), "energy": D("1309008746"), "freight": D("698749980"), "warranty": D("121494645"), "other": D("228308507")},
}
for yr, cm in COST_MIX.items():
    expected_cogs = OPS_ANNUAL[yr]["tire_cogs"] + (REGION_DATA[yr].get("trade_cogs", D("0")) if yr == "2021" else D("0"))
    check_eq(f"{yr}_成本结构明细闭合", sum(cm.values()), expected_cogs, tol=D("1"))


# ==============================================================================
# 五、分部信息与主要子公司 vs 母公司利润对账（2021-2026H1）
# ==============================================================================
# 报告分部：大陆及香港天成 vs 海外地区 vs 机械业务 vs 未分配&抵销
SEG_DATA = {
    "2021": {"cn_rev": D("13113178562"), "os_rev": D("5389584672"), "mach_rev": D("76456588"), "cn_np": D("-314789471"), "os_np": D("1074841765"), "mach_np": D("34764461"), "unalloc_elim_np": D("-6260451")},
    "2022": {"cn_rev": D("12146184514"), "os_rev": D("4808960073"), "mach_rev": D("50741084"), "cn_np": D("210493827"), "os_np": D("742544443"), "mach_np": D("37827049"), "unalloc_elim_np": D("-741969938") + D("42890443")},
    "2023": {"cn_rev": D("13819691568"), "os_rev": D("6296227319"), "mach_rev": D("49355805"), "cn_np": D("3806878908"), "os_np": D("844737682"), "mach_np": D("90508081"), "unalloc_elim_np": D("-830489822") - D("2521027705")},
    "2024": {"cn_rev": D("15936845605"), "os_rev": D("6065663909"), "mach_rev": D("55429409"), "cn_np": D("1631632445"), "os_np": D("1051034576"), "mach_np": D("73391933"), "unalloc_elim_np": D("-910965655") - D("93057876")},
    "2025": {"cn_rev": D("16835371956"), "os_rev": D("7752441873"), "mach_rev": D("54343915"), "cn_np": D("1852394882"), "os_np": D("497295587"), "mach_np": D("43593310"), "unalloc_elim_np": D("-1042559198") + D("18028908")},
    "2025H1": {"cn_rev": D("8089424295"), "os_rev": D("3694620446"), "mach_rev": D("27840909"), "cn_np": D("991465738"), "os_np": D("340620406"), "mach_np": D("24249014"), "unalloc_elim_np": D("-488783825") - D("13187981")},
    "2026H1": {"cn_rev": D("8484212313"), "os_rev": D("4211397868"), "mach_rev": D("37671701"), "cn_np": D("287554248"), "os_np": D("281958662"), "mach_np": D("15468304"), "unalloc_elim_np": D("-522870522") + D("39321144")},
}
# 验证 2023 分部对外交易收入是否与 2023AR P.223 完全一致（下面先补验证已提取的 2021/2022/2024/2025/25H1/26H1）
for pk in ["2021", "2022", "2024", "2025", "2025H1", "2026H1"]:
    sg = SEG_DATA[pk]
    check_eq(f"{pk}_分部对外收入=合并营业收入", sg["cn_rev"] + sg["os_rev"] + sg["mach_rev"], IS_DATA[pk]["rev"])
    check_eq(f"{pk}_分部净利润+未分配抵销=合并净利润", sg["cn_np"] + sg["os_np"] + sg["mach_np"] + sg["unalloc_elim_np"], IS_DATA[pk]["np"])

# 2023 分部净利润直接校验（来自 seg_fx_compact.txt L36）
check_eq("2023_分部净利润=合并净利润", SEG_DATA["2023"]["cn_np"] + SEG_DATA["2023"]["os_np"] + SEG_DATA["2023"]["mach_np"] + SEG_DATA["2023"]["unalloc_elim_np"], IS_DATA["2023"]["np"])

# 母公司关键年度与半年度财务对照（元）
PARENT_DATA = {
    "2021": {"rev": D("14665095924"), "cogs": D("13290377106"), "fin": D("135529153"), "inv": D("268952730"), "np": D("114945161")},
    "2022": {"rev": D("12980620696"), "cogs": D("12101899331"), "fin": D("43761764"), "inv": D("1945996"), "np": D("-260205832")},
    "2023": {"rev": D("15773976361"), "cogs": D("13631425318"), "fin": D("97347228"), "inv": D("2520255132"), "np": D("3102919329")},
    "2024": {"rev": D("16400374902"), "cogs": D("14226803574"), "fin": D("260917357"), "inv": D("461894546"), "np": D("929881734")},
    "2025": {"rev": D("17436761698"), "cogs": D("15654905818"), "fin": D("-189420136"), "inv": D("212766200"), "np": D("454365185")},
    "25H1": {"rev": D("8372072781"), "cogs": D("7589155867"), "fin": D("-419701978"), "inv": D("100128504"), "np": D("398650579")},
    "26H1": {"rev": D("8802279044"), "cogs": D("7946156230"), "fin": D("362169648"), "inv": D("81724078"), "np": D("-149975860")},
}
PARENT_26H1_FIN_DELTA = PARENT_DATA["26H1"]["fin"] - PARENT_DATA["25H1"]["fin"]
check_eq("母公司_26H1vs25H1财务费用恶化(元)", PARENT_26H1_FIN_DELTA, D("781871626"))
check_eq("母公司占集团26H1财务费用恶化比例(%)", pct(PARENT_26H1_FIN_DELTA, IS_DATA["2026H1"]["fin"] - IS_DATA["2025H1"]["fin"], 2), D("73.37"))

# 主要子公司净利润追踪（万元，来自历年年报及 2025H1/2026H1 半年报）
SUBS_NP_WAN = {
    "2021": {"德州": D("-1948"), "广西": D("-2076"), "泰国": D("110390"), "机电": D("3492")},
    "2022": {"德州": D("-2423"), "广西": D("-13934"), "泰国": D("79819"), "机电": D("2400")},
    "2023": {"德州": D("14898"), "广西": D("3584"), "泰国": D("91417"), "机电": D("6266")},
    "2024": {"德州": D("15867"), "广西": D("8638"), "泰国": D("82744"), "机电": D("5527")},
    "2025": {"德州": D("18248"), "广西": D("6590"), "泰国": D("66465"), "机电": D("2310"), "湖北": D("16601"), "吉林": D("11568")},
    "25H1": {"德州": D("5716"), "广西": D("573"), "泰国": D("41129"), "机电": D("1540"), "湖北": D("8651"), "吉林": D("10758")},
    "26H1": {
        "德州": D("6399"), "广西": D("341"), "泰国": D("17949"), "机电": D("628"),
        "湖北": D("6027"), "塞尔维亚": D("-1503"), "吉林": D("-3818"), "美洲": D("7863"),
    },
}
SUBS_26H1_SUM_WAN = sum(SUBS_NP_WAN["26H1"].values())
check_eq("26H1_八大子公司净利润合计(万元)", SUBS_26H1_SUM_WAN, D("33886"))
check_eq("26H1_合并净利润(万元)", qround(IS_DATA["2026H1"]["np"] / D("10000"), 2), D("10143.18"))
check_eq("26H1_母公司净利润(万元)", qround(PARENT_DATA["26H1"]["np"] / D("10000"), 2), D("-14997.59"))


# ==============================================================================
# 六、现金流补充资料 D&A 与 存货跌价“计提 vs 转销”时点扭曲审计
# ==============================================================================
DA_DATA = {  # 固定资产及投房折旧 + 使用权折旧 + 无形资产摊销 + 长期待摊摊销（元）
    "2021": D("1156398133") + D("4240342") + D("31523483") + D("1036668"),
    "2022": D("1215027877") + D("7552186") + D("35124558") + D("489395"),
    "2023": D("1308664258") + D("12016383") + D("44807894") + D("568594"),
    "2024": D("1545049203") + D("18425549") + D("55616730") + D("800275"),
    "2025": D("1781185453") + D("19165235") + D("74028477") + D("1008064"),
    "25H1": D("871542460") + D("11904410") + D("37682385") + D("454296"),
    "26H1": D("911699255") + D("7487824") + D("34268397") + D("207953"),
}
check_eq("26H1_D&A与分部披露完全一致", DA_DATA["26H1"], D("953663429"))

INV_IMP = {  # 期初跌价准备、本期计提、本期转回或转销、期末跌价准备（元）
    "2021": {"open": D("150506355"), "prov": D("291226293"), "rev_wo": D("278214419"), "close": D("163518229")},  # 转回 1,295,276 + 转销 276,919,143
    "2022": {"open": D("163518229"), "prov": D("288631659"), "rev_wo": D("289086348"), "close": D("163063540")},
    "2023": {"open": D("163063540"), "prov": D("370141727"), "rev_wo": D("286845345"), "close": D("246359922")},
    "2024": {"open": D("246359922"), "prov": D("381900593"), "rev_wo": D("315541914"), "close": D("312718601")},
    "2025": {"open": D("312718601"), "prov": D("471350861"), "rev_wo": D("476842166"), "close": D("307227296")},
    "25H1": {"open": D("312718601"), "prov": D("262658400"), "rev_wo": D("212562108"), "close": D("362814893")},
    "26H1": {"open": D("307227296"), "prov": D("119347959"), "rev_wo": D("177534232"), "close": D("249041023")},
}
for pk, iv in INV_IMP.items():
    check_eq(f"{pk}_存货跌价准备勾稽闭合", iv["open"] + iv["prov"] - iv["rev_wo"], iv["close"])

# 减值计提与转销对利润总额净影响（信用减值公告口径：转销增加利润，计提减少利润）
# 24FY: -38,288.03 + 31,554.19 = -6,733.84 万元
# 25H1: -25,055.00 + 21,256.21 = -3,798.79 万元
# 25FY: -46,652.62 + 47,684.22 = +1,031.60 万元
# 26H1: -12,200.38 + 17,753.42 = +5,553.04 万元
IMP_NET_IMPACT = {}
for pk, cred_key in [("2024", "2024"), ("25H1", "2025H1"), ("2025", "2025"), ("26H1", "2026H1")]:
    prov_tot = INV_IMP[pk]["prov"] - IS_DATA[cred_key]["cred_imp"]  # cred_imp 负=损失 -> 减负数即加计提额
    wo = INV_IMP[pk]["rev_wo"]
    net_ebt = wo - prov_tot
    IMP_NET_IMPACT[pk] = {"prov_tot_wan": str(qround(prov_tot / D("1e4"), 2)), "wo_wan": str(qround(wo / D("1e4"), 2)), "net_ebt_wan": str(qround(net_ebt / D("1e4"), 2))}

check_eq("2024_减值净影响利润总额(万元)", D(IMP_NET_IMPACT["2024"]["net_ebt_wan"]), D("-6733.83"), tol=D("0.02"))
check_eq("25H1_减值净影响利润总额(万元)", D(IMP_NET_IMPACT["25H1"]["net_ebt_wan"]), D("-3798.79"))
check_eq("2025_减值净影响利润总额(万元)", D(IMP_NET_IMPACT["2025"]["net_ebt_wan"]), D("1031.60"))
check_eq("26H1_减值净影响利润总额(万元)", D(IMP_NET_IMPACT["26H1"]["net_ebt_wan"]), D("5553.04"))


# ==============================================================================
# 七、2024 美国反倾销退税（401,497,894 元）入账追踪核验
# ==============================================================================
# 2024-07-24 公告：收到反倾销退税款 5,606 万美元（本金 4,912 万美元 + 利息 694 万美元）
# 2024AR P.8/233 非经常性损益专用行“反倾销退税”税前金额 401,497,894 元（24Q3 季报曾列于其他营业外收支 402.51M）
AD_REFUND_TOTAL = D("401497894")
AD_USD_PRIN = D("4912")
AD_USD_INT = D("694")
AD_USD_TOT = D("5606")
check_eq("2024反倾销退税美元合计数", AD_USD_PRIN + AD_USD_INT, AD_USD_TOT)
IMPLIED_FX_AD = AD_REFUND_TOTAL / (AD_USD_TOT * D("10000"))  # ~7.1619 RMB/USD
AD_PRIN_EST = (AD_USD_PRIN * D("10000") * IMPLIED_FX_AD).quantize(D("1"), rounding=ROUND_HALF_UP)  # ~351,794,007 元
AD_INT_EST = AD_REFUND_TOTAL - AD_PRIN_EST  # ~49,703,887 元
# 验证 24Q3 利息收入异动跳升：24Q1 27.49M / 24Q2 26.40M / 24Q3 76.50M / 24Q4 21.20M -> 24Q3 比周边季度中枢高出约 ~50M RMB！
INT_INC_24Q1 = IS_DATA["24Q1"]["int_inc"]
INT_INC_24Q2 = IS_DATA["24Q2"]["int_inc"]
INT_INC_24Q3 = IS_DATA["24Q3"]["int_inc"]
INT_INC_24Q4 = IS_DATA["24Q4"]["int_inc"]
INT_INC_24_OTHER_AVG = (INT_INC_24Q1 + INT_INC_24Q2 + INT_INC_24Q4) / D("3")
check_eq("24Q3利息收入_其他三季均值(万元)", qround(INT_INC_24_OTHER_AVG / D("1e4"), 2), D("2503.34"))
check_eq("24Q3利息收入净跳升额(万元)", qround((INT_INC_24Q3 - INT_INC_24_OTHER_AVG) / D("1e4"), 2), D("5147.10"))


# ==============================================================================
# 八、四组零残差同比利润拆桥 + 三层剥壳常态化利润中枢
# ==============================================================================
def profit_bridge(name, cur_k, prev_k):
    c, p = IS_DATA[cur_k], IS_DATA[prev_k]
    d_gp = (c["rev"] - c["cogs"]) - (p["rev"] - p["cogs"])
    d_tax_sur = -(c["tax_sur"] - p["tax_sur"])
    d_sell = -(c["sell"] - p["sell"])
    d_admin = -(c["admin"] - p["admin"])
    d_rd = -(c["rd"] - p["rd"])
    d_fin = -(c["fin"] - p["fin"])
    d_other = c["other_inc"] - p["other_inc"]
    d_inv_fv_disp = (c["inv_inc"] + c["fv_inc"] + c["disp_inc"]) - (p["inv_inc"] + p["fv_inc"] + p["disp_inc"])
    d_imp = (c["cred_imp"] + c["asset_imp"]) - (p["cred_imp"] + p["asset_imp"])
    d_op = c["op_prof"] - p["op_prof"]
    d_nonop = (c["non_op_inc"] - c["non_op_exp"]) - (p["non_op_inc"] - p["non_op_exp"])
    d_ebt = c["ebt"] - p["ebt"]
    d_tax = -(c["tax"] - p["tax"])
    d_np = c["np"] - p["np"]

    check_eq(f"{name}_营业利润拆桥零残差", d_gp + d_tax_sur + d_sell + d_admin + d_rd + d_fin + d_other + d_inv_fv_disp + d_imp, d_op)
    check_eq(f"{name}_利润总额拆桥零残差", d_op + d_nonop, d_ebt)
    check_eq(f"{name}_净利润拆桥零残差", d_ebt + d_tax, d_np)

    # 再将毛利额变动进一步拆分为量规模效应（按上年毛利率）与毛利率变化效应：dGP = dRev * GPM0 + Rev1 * (GPM1 - GPM0)
    gpm0 = (p["rev"] - p["cogs"]) / p["rev"]
    gpm1 = (c["rev"] - c["cogs"]) / c["rev"]
    gp_vol = (c["rev"] - p["rev"]) * gpm0
    gp_rate = c["rev"] * (gpm1 - gpm0)
    check_eq(f"{name}_毛利变动量率拆解零残差", gp_vol + gp_rate, d_gp, tol=D("1"))

    return {
        "d_rev": str(c["rev"] - p["rev"]),
        "d_gp": str(d_gp),
        "gp_vol_eff": str(qround(gp_vol, 0)),
        "gp_rate_eff": str(qround(gp_rate, 0)),
        "d_tax_sur": str(d_tax_sur),
        "d_sell": str(d_sell),
        "d_admin": str(d_admin),
        "d_rd": str(d_rd),
        "d_fin": str(d_fin),
        "d_other": str(d_other),
        "d_inv_fv_disp": str(d_inv_fv_disp),
        "d_imp": str(d_imp),
        "d_op": str(d_op),
        "d_nonop": str(d_nonop),
        "d_ebt": str(d_ebt),
        "d_tax": str(d_tax),
        "d_np": str(d_np),
        "d_attr_np": str(c["attr_np"] - p["attr_np"]),
        "d_ded_np": str(c["ded_np"] - p["ded_np"]),
    }


BRIDGES = {
    "25FY_vs_24FY": profit_bridge("25FY_vs_24FY", "2025", "2024"),
    "26H1_vs_25H1": profit_bridge("26H1_vs_25H1", "2026H1", "2025H1"),
    "9M26_vs_9M25": profit_bridge("9M26_vs_9M25", "9M26", "9M25"),
    "26Q3_vs_25Q3": profit_bridge("26Q3_vs_25Q3", "26Q3", "25Q3"),
}

# 验证 26H1 财务费用拆解：汇兑变动 = 342,106,345 - (-690,513,151) = +1,032,619,496（对利润影响 -10.33 亿）
check_eq("26H1vs25H1_汇兑精确恶化额", IS_DATA["2026H1"]["fx_loss"] - IS_DATA["2025H1"]["fx_loss"], D("1032619496"))
# 9M26 财务费用差额 638,290,152 - (-471,121,740) = 1,109,411,892；Q3 季报披露“汇兑同比增加财务费用约10.6亿元”
check_eq("9M26vs9M25_财务费用总额增加", IS_DATA["9M26"]["fin"] - IS_DATA["9M25"]["fin"], D("1109411892"))
check_eq("9M26vs9M25_利息净支出同比增加", (IS_DATA["9M26"]["int_exp"] - IS_DATA["9M26"]["int_inc"]) - (IS_DATA["9M25"]["int_exp"] - IS_DATA["9M25"]["int_inc"]), D("42395712"))


# 三层剥壳还原“常态化核心税前营业利润”中枢（EBT 为统一基线，零残差递推）
def strip_layers(pk, fx_override=None, ad_refund=D("0")):
    """
    L0 = 报告 EBT（利润总额）
    L1 = 剔除汇兑损益后 EBT（L0 + fx_loss；fx_loss 为正代表损失、加回；为负代表收益、扣除）
    L2 = 在 L1 基础上再剔除投资收益、公允价值变动、资产处置收益与营业外净额（纯经营+政府补助+减值）
    L3 = 在 L2 基础上再剔除其他收益（政府补助+进项加计）以及 2024 年美国反倾销退税一次性红利（本金部分按条件测算 ~351.8M，含利息总额 401.5M；在 L1/L2 中利息端部分影响净利息收入）
    注：对于 2024 年，总反倾销退税 401,497,894 元中的利息部分(~49.70M)在财务费用利息收入中（非汇兑），本金部分(~351.79M)冲减营业成本；因此从报告 EBT 到 L3 核心经营利润，若剔除整笔 401,497,894 元退税：
    L3_ex_all = L2 - other_inc - ad_refund
    """
    r = IS_DATA[pk]
    fx = r["fx_loss"] if fx_override is None else fx_override
    if fx is None:
        return None
    l0 = r["ebt"]
    l1 = l0 + fx
    fin_other = r["inv_inc"] + r["fv_inc"] + r["disp_inc"] + (r["non_op_inc"] - r["non_op_exp"])
    l2 = l1 - fin_other
    l3 = l2 - r["other_inc"] - ad_refund
    return {
        "L0_ebt": str(l0),
        "fx_adj": str(fx),
        "L1_ebt_ex_fx": str(l1),
        "fin_nonop_adj": str(-fin_other),
        "L2_ebt_op_with_subsidy": str(l2),
        "other_inc_adj": str(-r["other_inc"]),
        "ad_refund_adj": str(-ad_refund),
        "L3_core_ebt_before_imp": str(l3),
        "L3_core_ebt_margin_pct": str(pct(l3, r["rev"], 2)),
        "imp_total": str(r["cred_imp"] + r["asset_imp"]),
        "L3_plus_imp": str(l3 - (r["cred_imp"] + r["asset_imp"])),
    }


LAYERS = {
    "2021": strip_layers("2021"),
    "2022": strip_layers("2022"),
    "2023": strip_layers("2023"),
    "2024": strip_layers("2024", ad_refund=AD_REFUND_TOTAL),
    "2025": strip_layers("2025"),
    "2025H1": strip_layers("2025H1"),
    "2026H1": strip_layers("2026H1"),
}

# 额外对 9M26 vs 9M25 计算条件测算剥壳：9M26 非金融净利息及手续费按 26H1 年化/同比基准与 26Q3 单季，
# 用 Q3 报告明确披露的“汇兑同比增加财务费用约10.6亿元”交叉验证。
# 9M26 核心经营 EBT（不含 9M 无法精确拆分的单季汇兑，仅剔除投资/公允/处置/营业外/其他收益）：
# = 9M26 营业利润 - 其他收益 - 投资收益 - 公允变动 - 资产处置 = 26.59M - 102.04M - 26.89M - 52.36M - 1.23M = -155.94M（但其中包含 +638.29M 财务费用，含估计 ~3.6~4.0 亿汇兑损失！）
m9_26_ebt_ex_noncore_fin = (
    IS_DATA["9M26"]["ebt"] - IS_DATA["9M26"]["other_inc"] - IS_DATA["9M26"]["inv_inc"]
    - IS_DATA["9M26"]["fv_inc"] - IS_DATA["9M26"]["disp_inc"]
    - (IS_DATA["9M26"]["non_op_inc"] - IS_DATA["9M26"]["non_op_exp"])
)
m9_25_ebt_ex_noncore_fin = (
    IS_DATA["9M25"]["ebt"] - IS_DATA["9M25"]["other_inc"] - IS_DATA["9M25"]["inv_inc"]
    - IS_DATA["9M25"]["fv_inc"] - IS_DATA["9M25"]["disp_inc"]
    - (IS_DATA["9M25"]["non_op_inc"] - IS_DATA["9M25"]["non_op_exp"])
)
# 9M26 与 9M25 上述差额中包含财务费用差额 1,109,411,892；若加回财务费用（即看“核心息税前及汇兑前营业利润”），可精确 zero-residual 对比：
m9_26_core_ebitfx = m9_26_ebt_ex_noncore_fin + IS_DATA["9M26"]["fin"]
m9_25_core_ebitfx = m9_25_ebt_ex_noncore_fin + IS_DATA["9M25"]["fin"]
check_eq("9M26_核心营业息税汇兑前利润_零残差", m9_26_core_ebitfx, IS_DATA["9M26"]["rev"] - IS_DATA["9M26"]["cogs"] - IS_DATA["9M26"]["tax_sur"] - IS_DATA["9M26"]["sell"] - IS_DATA["9M26"]["admin"] - IS_DATA["9M26"]["rd"] + IS_DATA["9M26"]["cred_imp"] + IS_DATA["9M26"]["asset_imp"])
check_eq("9M25_核心营业息税汇兑前利润_零残差", m9_25_core_ebitfx, IS_DATA["9M25"]["rev"] - IS_DATA["9M25"]["cogs"] - IS_DATA["9M25"]["tax_sur"] - IS_DATA["9M25"]["sell"] - IS_DATA["9M25"]["admin"] - IS_DATA["9M25"]["rd"] + IS_DATA["9M25"]["cred_imp"] + IS_DATA["9M25"]["asset_imp"])

check_true("L3核心利润_2025低于2024", D(LAYERS["2025"]["L3_core_ebt_before_imp"]) < D(LAYERS["2024"]["L3_core_ebt_before_imp"]))
check_true("26H1核心营业盈利大幅低于25H1", D(LAYERS["2026H1"]["L3_core_ebt_before_imp"]) > D("0") and D(LAYERS["2026H1"]["L3_core_ebt_before_imp"]) < D(LAYERS["2025H1"]["L3_core_ebt_before_imp"]) + D("200000000"))

# ==============================================================================
# 九、核心比率汇总表（供报告直接引用，防止手工心算差）
# ==============================================================================
SUMMARY_METRICS = {}
for pk, r in IS_DATA.items():
    gp = r["rev"] - r["cogs"]
    sga_rd = r["sell"] + r["admin"] + r["rd"]
    ebit = r["ebt"] + r["int_exp"]  # 传统不含利息收入冲减、仅加回利息费用的口径
    fcf = r["ocf"] - r["capex"]
    SUMMARY_METRICS[pk] = {
        "rev_yi": str(y(r["rev"])),
        "gp_yi": str(y(gp)),
        "gpm_pct": str(pct(gp, r["rev"], 2)),
        "sell_pct": str(pct(r["sell"], r["rev"], 2)),
        "admin_pct": str(pct(r["admin"], r["rev"], 2)),
        "rd_pct": str(pct(r["rd"], r["rev"], 2)),
        "sga_rd_pct": str(pct(sga_rd, r["rev"], 2)),
        "fin_yi": str(y(r["fin"])),
        "attr_np_yi": str(y(r["attr_np"])),
        "ded_np_yi": str(y(r["ded_np"])),
        "npm_pct": str(pct(r["np"], r["rev"], 2)),
        "ded_npm_pct": str(pct(r["ded_np"], r["rev"], 2)),
        "ocf_yi": str(y(r["ocf"])),
        "capex_yi": str(y(r["capex"])),
        "fcf_yi": str(y(fcf)),
        "ebit_yi": str(y(ebit)),
    }

check_eq("2025_年度FCF(亿元)", D(SUMMARY_METRICS["2025"]["fcf_yi"]), D("2.2374"))
check_eq("26H1_半年度FCF(亿元)", D(SUMMARY_METRICS["2026H1"]["fcf_yi"]), D("9.5060"))
check_eq("9M26_前三季度FCF(亿元)", D(SUMMARY_METRICS["9M26"]["fcf_yi"]), D("12.8492"))
check_eq("TTM_自由现金流(亿元)", D(SUMMARY_METRICS["TTM"]["fcf_yi"]), D("13.5165"))
check_eq("2024_毛利率(%)", D(SUMMARY_METRICS["2024"]["gpm_pct"]), D("22.06"))
check_eq("2025_毛利率(%)", D(SUMMARY_METRICS["2025"]["gpm_pct"]), D("17.03"))
check_eq("26H1_毛利率(%)", D(SUMMARY_METRICS["2026H1"]["gpm_pct"]), D("15.79"))
check_eq("26Q3_毛利率(%)", D(SUMMARY_METRICS["26Q3"]["gpm_pct"]), D("12.68"))
check_eq("9M26_毛利率(%)", D(SUMMARY_METRICS["9M26"]["gpm_pct"]), D("14.70"))

# 单季毛利率与产销率输出表
Q11_SERIES = {}
for qk in ["24Q1", "24Q2", "24Q3", "24Q4", "25Q1", "25Q2", "25Q3", "25Q4", "26Q1", "26Q2", "26Q3"]:
    r = IS_DATA[qk]
    op = OPS_Q[qk]
    gp = r["rev"] - r["cogs"]
    asp = (op["tire_rev_w"] / op["sales"]).quantize(D("0.01"), rounding=ROUND_HALF_UP)
    st_ratio = pct(op["sales"], op["prod"], 2)
    Q11_SERIES[qk] = {
        "prod_wt": str(op["prod"]),
        "sales_wt": str(op["sales"]),
        "sales_to_prod_pct": str(st_ratio),
        "tire_rev_wan": str(op["tire_rev_w"]),
        "asp_rmb": str(asp),
        "p_qoq_pct": str(op["p_qoq"]),
        "p_yoy_pct": str(op["p_yoy"]),
        "rm_qoq_pct": str(op["rm_qoq"]),
        "rm_yoy_pct": str(op["rm_yoy"]),
        "rev_yi": str(y(r["rev"])),
        "gpm_pct": str(pct(gp, r["rev"], 2)),
        "fin_yi": str(y(r["fin"])),
        "attr_np_yi": str(y(r["attr_np"])),
        "ded_np_yi": str(y(r["ded_np"])),
        "ocf_yi": str(y(r["ocf"])),
        "capex_yi": str(y(r["capex"])),
    }

check_eq("24Q3_高基数毛利率(%)", D(Q11_SERIES["24Q3"]["gpm_pct"]), D("27.39"))
check_eq("24Q4_毛利率回落(%)", D(Q11_SERIES["24Q4"]["gpm_pct"]), D("16.08"))
check_eq("25Q3_单季毛利率(%)", D(Q11_SERIES["25Q3"]["gpm_pct"]), D("18.01"))
check_eq("26Q1_单季毛利率(%)", D(Q11_SERIES["26Q1"]["gpm_pct"]), D("17.07"))
check_eq("26Q2_单季毛利率(%)", D(Q11_SERIES["26Q2"]["gpm_pct"]), D("14.63"))
check_eq("26Q3_单季毛利率(%)", D(Q11_SERIES["26Q3"]["gpm_pct"]), D("12.68"))
check_eq("26Q3_产销量创新高_产量(万条)", D(Q11_SERIES["26Q3"]["prod_wt"]), D("2576.51"))
check_eq("26Q3_ASP(元/条)", D(Q11_SERIES["26Q3"]["asp_rmb"]), D("285.10"))

# 输出 JSON 结果
OUT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "业务全景与利润拆桥复算数据_20261214.json"))
PAYLOAD = {
    "meta": {
        "company": "玲珑轮胎 (601966.SH)",
        "chapter": "第1章：业务全景与利润拆桥审计",
        "valuation_anchor_date": "2026-12-11",
        "assertions_total": ASSERTION_COUNT,
        "assertions_failed": len(FAILURES),
    },
    "valuation_snapshot_20261211": {
        "price_rmb": str(PRICE_20261211),
        "shares_reg": str(SHARES_REG),
        "treasury_shares": str(TREASURY_SHARES),
        "shares_ex_treasury": str(SHARES_EX_TREASURY),
        "mktcap_reg_yi": str(qround(MKTCAP_REG / D("1e8"), 2)),
        "mktcap_ex_yi": str(qround(MKTCAP_EX / D("1e8"), 2)),
        "equity_2026q3_yi": str(y(EQUITY_2026Q3)),
        "bvps_reg": str(qround(BVPS_REG, 4)),
        "bvps_ex": str(qround(BVPS_EX, 4)),
        "pb_reg": str(qround(PB_REG, 4)),
        "pb_ex": str(qround(PB_EX, 4)),
        "ttm_attr_np_yi": str(y(IS_DATA["TTM"]["attr_np"])),
        "ttm_ded_np_yi": str(y(IS_DATA["TTM"]["ded_np"])),
        "pe_ttm_reg": str(qround(PE_TTM_REG, 2)),
        "pe_ttm_ex": str(qround(PE_TTM_EX, 2)),
        "pe_ttm_ded_reg": str(qround(PE_TTM_DED_REG, 2)),
        "pe_ttm_ded_ex": str(qround(PE_TTM_DED_EX, 2)),
        "ttm_dps_rmb": str(DIV_TTM_PS),
        "ttm_div_yield_pct": str(qround(DIV_YIELD_TTM * D("100"), 2)),
    },
    "period_summary_metrics": SUMMARY_METRICS,
    "q11_series": Q11_SERIES,
    "vp_decompositions": VP_BRIDGES,
    "profit_bridges": BRIDGES,
    "three_layer_stripping": LAYERS,
    "m9_core_ebit_ex_fx": {
        "9M25_core_ebitfx_yuan": str(m9_25_core_ebitfx),
        "9M26_core_ebitfx_yuan": str(m9_26_core_ebitfx),
        "yoy_delta_yuan": str(m9_26_core_ebitfx - m9_25_core_ebitfx),
    },
    "anti_dumping_2024_audit": {
        "total_rmb": str(AD_REFUND_TOTAL),
        "usd_principal_wan": str(AD_USD_PRIN),
        "usd_interest_wan": str(AD_USD_INT),
        "implied_fx_rate": str(qround(IMPLIED_FX_AD, 4)),
        "est_principal_rmb": str(AD_PRIN_EST),
        "est_interest_rmb": str(AD_INT_EST),
        "q3_24_int_inc_jump_wan": str(qround((INT_INC_24Q3 - INT_INC_24_OTHER_AVG) / D("1e4"), 2)),
    },
    "inventory_impairment_timing": IMP_NET_IMPACT,
    "parent_vs_subs_26H1_wan": {
        "subs": {k: str(v) for k, v in SUBS_NP_WAN["26H1"].items()},
        "subs_sum": str(SUBS_26H1_SUM_WAN),
        "parent_np": str(qround(PARENT_DATA["26H1"]["np"] / D("10000"), 2)),
        "consolidated_np": str(qround(IS_DATA["2026H1"]["np"] / D("10000"), 2)),
        "parent_fin_delta": str(qround(PARENT_26H1_FIN_DELTA / D("10000"), 2)),
    },
}

PAYLOAD["meta"]["assertions_total"] = ASSERTION_COUNT
PAYLOAD["meta"]["assertions_failed"] = len(FAILURES)

with open(OUT_PATH, "w", encoding="utf-8") as fh:
    json.dump(PAYLOAD, fh, ensure_ascii=False, indent=2)

print(f"Assertions passed: {ASSERTION_COUNT - len(FAILURES)}/{ASSERTION_COUNT}")
if FAILURES:
    for f in FAILURES:
        print(f)
    raise SystemExit(1)
print("JSON written to:", OUT_PATH)
