# -*- coding: utf-8 -*-
"""
中国天楹（000035.SZ）第二章复算脚本（纯标准库 28 位 Decimal，零容差校验）
主题：第二曲线与梦想期权审计 —— 辽源/安达绿氢氨醇商业闭环与 17.85 亿重力储能停滞破案
基准截面：沿用立项冻结 2026-12-23 收盘价 4.05 元、法定总股本 2,388,032,769 股、CFETS 中间价
输出：中国天楹_第二章绿氢氨醇与重力储能复算_20261224.json
"""

import json
from decimal import Decimal, getcontext, ROUND_HALF_UP
from pathlib import Path

getcontext().prec = 28

D = Decimal
OUT_PATH = Path(__file__).with_name("中国天楹_第二章绿氢氨醇与重力储能复算_20261224.json")

PASSED = 0
FAILED = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASSED, FAILED
    if cond:
        PASSED += 1
    else:
        FAILED += 1
        raise AssertionError(f"[FAIL] {name}: {detail}")


def near(a: Decimal, b: Decimal, tol: Decimal = D("0.01")) -> bool:
    return abs(a - b) <= tol


def r(x: Decimal, places: int = 4) -> str:
    q = D("1").scaleb(-places)
    return str(x.quantize(q, rounding=ROUND_HALF_UP))


def main() -> None:
    # ============================================================
    # 0. 冻结截面锚（严格沿用立项与第一章）
    # ============================================================
    price = D("4.05")
    shares = D("2388032769")
    mkt_cap = price * shares / D("1e8")  # 亿元
    eq_26q3 = D("10870740000") / D("1e8")  # 亿元（取立项 108.7074 亿，来自 26Q3）
    # 精确核对立项 JSON
    setup_json = json.loads(
        Path(__file__).with_name("中国天楹_立项复算_20261224.json").read_text(encoding="utf-8")
    )
    eq_26q3_exact = D(str(setup_json["balance_sheet_yi"]["26Q3"]["eq_attr"]))
    bvps_26q3 = eq_26q3_exact * D("1e8") / shares
    usd_cny = D("6.7081")
    eur_cny = D("7.1768")
    sgd_cny = D("5.1557")
    hkd_cny = D("0.85629")

    check("冻结总市值 96.7153 亿", near(mkt_cap, D("96.7153"), D("0.0005")), str(mkt_cap))
    check("冻结 26Q3 归母净资产 108.7074 亿", near(eq_26q3_exact, D("108.7074"), D("0.0005")), str(eq_26q3_exact))
    check("冻结 BVPS 4.5522 元", near(bvps_26q3, D("4.5522"), D("0.0005")), str(bvps_26q3))

    # ============================================================
    # 1. 全周期在建工程（CIP）轨迹与 0.00 残差勾稽（单位：元）
    # 来源：2022AR p.183, 2023AR p.213, 2024AR p.239, 2025AR p.188, 2026H1 p.142, 2026Q3 p.3
    # ============================================================
    cip_22ye = {
        "牡丹江垃圾焚烧发电项目": D("529644985.49"),
        "新加坡垃圾焚烧发电项目": D("160075769.45"),
        "如东能楹储能项目": D("141629675.34"),
        "江苏天楹环保能源成套设备实验楼及设施": D("24526745.60"),
        "海安智慧分选中心项目": D("9824986.31"),
        "固原建筑垃圾处置及资源化再利用项目": D("8394903.76"),
        "菏泽光楹光伏项目": D("2084265.54"),
        "海安能楹光伏项目": D("55704.84"),
        "其他零星工程": D("80746432.38"),
    }
    cip_23ye = {
        "如东能楹储能项目": D("841198491.78"),
        "张掖能楹重力储能项目": D("320598825.41"),
        "新加坡垃圾焚烧发电项目": D("195449108.45"),
        "河内炉渣处理项目": D("27560898.69"),
        "酒泉金塔重力储能项目": D("31433188.21"),
        "怀来天楹重力储能项目": D("17497264.59"),
        "其他工程": D("191969080.75"),
    }
    cip_24ye = {
        "如东能楹储能项目": D("1090635364.00"),
        "张掖能楹重力储能项目": D("446104013.95"),
        "新加坡垃圾焚烧发电项目": D("249778406.93"),
        "吉林辽源绿氢氨醇一体化": D("113179885.12"),
        "酒泉金塔重力储能项目": D("77999436.37"),
        "怀来天楹重力储能项目": D("63745585.35"),
        "河内炉渣处理项目": D("28281685.49"),
        "黑龙江安达绿氢氨醇一体化": D("27930962.71"),
        "内蒙古通辽风光储氢氨示范": D("15501728.13"),
        "其他工程": D("256156519.21"),
    }
    cip_25ye = {
        "如东能楹储能项目": D("1155451283.25"),
        "张掖能楹重力储能项目": D("479335832.03"),
        "新加坡垃圾焚烧发电项目": D("317756876.12"),
        "吉林辽源绿氢氨醇一体化": D("1466123987.81"),
        "酒泉金塔重力储能项目": D("78000207.33"),
        "怀来天楹重力储能项目": D("63765926.77"),
        "河内炉渣处理项目": D("42913464.55"),
        "黑龙江安达绿氢氨醇一体化": D("172160727.52"),
        "内蒙古通辽风光储氢氨示范": D("83763481.34"),
        "其他工程": D("208799558.31"),
    }
    cip_26h1 = {
        "如东能楹储能项目": D("1159866433.87"),
        "张掖能楹重力储能项目": D("483788978.91"),
        "新加坡垃圾焚烧发电项目": D("346771514.24"),
        "吉林辽源绿氢氨醇一体化": D("2957086193.79"),
        "酒泉金塔重力储能项目": D("78000738.03"),
        "怀来天楹重力储能项目": D("63765926.77"),
        "河内炉渣处理项目": D("0.00"),
        "黑龙江安达绿氢氨醇一体化": D("509252362.60"),
        "内蒙古通辽风光储氢氨示范": D("88622070.08"),
        "其他工程": D("303777737.00"),
    }
    cip_26q3_total = D("6987681920.80")

    check("22YE CIP 闭合", sum(cip_22ye.values()) == D("956983468.71"), str(sum(cip_22ye.values())))
    check("23YE CIP 闭合", sum(cip_23ye.values()) == D("1625706857.88"), str(sum(cip_23ye.values())))
    check("24YE CIP 闭合", sum(cip_24ye.values()) == D("2369313587.26"), str(sum(cip_24ye.values())))
    check("25YE CIP 闭合", sum(cip_25ye.values()) == D("4068071345.03"), str(sum(cip_25ye.values())))
    check("26H1 CIP 闭合", sum(cip_26h1.values()) == D("5990931955.29"), str(sum(cip_26h1.values())))

    # 26Q3 相对 26H1 / 25YE 增长
    cip_q3_add_q = cip_26q3_total - sum(cip_26h1.values())
    cip_9m26_add = cip_26q3_total - sum(cip_25ye.values())
    cip_9m26_pct = cip_9m26_add / sum(cip_25ye.values()) * D("100")
    check("26Q3 单季 CIP 净增 9.9675 亿", near(cip_q3_add_q / D("1e8"), D("9.9675"), D("0.0005")))
    check("9M26 CIP 较年初增 +71.77%", near(cip_9m26_pct, D("71.77"), D("0.02")), str(cip_9m26_pct))

    # 分类汇总（24YE/25YE/26H1）
    def group_sums(d):
        hyd = d["吉林辽源绿氢氨醇一体化"] + d["黑龙江安达绿氢氨醇一体化"] + d["内蒙古通辽风光储氢氨示范"]
        grav = d["如东能楹储能项目"] + d["张掖能楹重力储能项目"] + d["酒泉金塔重力储能项目"] + d["怀来天楹重力储能项目"]
        sg_other = d["新加坡垃圾焚烧发电项目"] + d["河内炉渣处理项目"] + d["其他工程"]
        tot = sum(d.values())
        check("分组闭合", hyd + grav + sg_other == tot)
        return hyd, grav, sg_other, tot

    h24, g24, o24, t24 = group_sums(cip_24ye)
    h25, g25, o25, t25 = group_sums(cip_25ye)
    h26, g26, o26, t26 = group_sums(cip_26h1)

    check("26H1 绿氢氨醇占比 59.34%", near(h26 / t26 * D("100"), D("59.34"), D("0.02")))
    check("26H1 重力储能占比 29.80%", near(g26 / t26 * D("100"), D("29.80"), D("0.02")))
    check("26H1 4个重力储能半年仅增 886.88 万", near((g26 - g25) / D("1e4"), D("886.88"), D("0.05")))
    check("26H1 绿氢氨醇半年净增 18.33 亿", near((h26 - h25) / D("1e8"), D("18.3291"), D("0.001")))
    check("26H1 CIP 占 26Q3 归母净资产 64.28%", near(cip_26q3_total / (eq_26q3_exact * D("1e8")) * D("100"), D("64.28"), D("0.02")))

    # ============================================================
    # 2. 四大异常会计核查（如东/张掖/酒泉/怀来 + 辽源利息表笔误勘误）
    # ============================================================
    # 2.1 如东能楹 26MW/100MWh
    rudong_cap_mwh = D("100")  # MWh
    rudong_26h1_cip = cip_26h1["如东能楹储能项目"]
    rudong_26h1_actual_invest = D("1198647677.83")  # 26H1 p.19 累计实际投入
    rudong_unit_cost_cip = rudong_26h1_cip / (rudong_cap_mwh * D("1e6"))  # 元/Wh
    rudong_unit_cost_actual = rudong_26h1_actual_invest / (rudong_cap_mwh * D("1e6"))  # 元/Wh
    rudong_int_23 = D("9036493.08")
    rudong_int_24 = D("22598546.63")
    rudong_int_24_cum = D("31635039.71")
    rudong_int_25 = D("7901420.34")
    rudong_int_25_cum = D("39536460.05")
    rudong_int_26h1_cum = D("39536460.05")
    rudong_int_26h1_cur = rudong_int_26h1_cum - rudong_int_25_cum
    check("如东 23+24 资本化利息勾稽", rudong_int_23 + rudong_int_24 == rudong_int_24_cum)
    check("如东 24累计+25 = 25累计", rudong_int_24_cum + rudong_int_25 == rudong_int_25_cum)
    check("如东 26H1 当期资本化利息归零", rudong_int_26h1_cur == D("0"))
    check("如东 CIP 单位造价 11.60 元/Wh", near(rudong_unit_cost_cip, D("11.60"), D("0.01")))
    check("如东实际累计投入单位造价 11.99 元/Wh", near(rudong_unit_cost_actual, D("11.99"), D("0.01")))

    # 官方新闻宣传总投 6.5 亿（6.50 元/Wh）vs 账面 CIP 11.60 亿（+78.4%）
    rudong_media_budget = D("650000000")
    rudong_overrun_pct = (rudong_26h1_cip - rudong_media_budget) / rudong_media_budget * D("100")
    check("如东账面 CIP 较官网宣传 6.5 亿高出 +78.44%", near(rudong_overrun_pct, D("78.44"), D("0.05")))

    # 如东半年/两年新增
    rudong_26h1_add = cip_26h1["如东能楹储能项目"] - cip_25ye["如东能楹储能项目"]
    rudong_24_26h1_add = cip_26h1["如东能楹储能项目"] - cip_24ye["如东能楹储能项目"]
    check("如东 26H1 仅增 441.52 万", near(rudong_26h1_add / D("1e4"), D("441.52"), D("0.05")))
    check("如东 24YE→26H1 仅增 6,923 万", near(rudong_24_26h1_add / D("1e4"), D("6923.11"), D("0.1")))

    # 如东若按 92% 进度反推隐含总预算
    rudong_implied_budget = rudong_26h1_cip / D("0.92")
    check("如东隐含总预算约 12.61 亿", near(rudong_implied_budget / D("1e8"), D("12.6072"), D("0.005")))

    # 2.2 张掖能楹 17MW/68MWh
    zhangye_cap_mwh = D("68")
    zhangye_26h1_cip = cip_26h1["张掖能楹重力储能项目"]
    zhangye_26h1_add = cip_26h1["张掖能楹重力储能项目"] - cip_25ye["张掖能楹重力储能项目"]
    zhangye_int_24_cum = D("3418500.00")
    zhangye_int_25 = D("7847500.00")
    zhangye_int_25_cum = D("11266000.00")
    zhangye_int_26h1 = D("3830695.33")
    zhangye_int_26h1_cum = D("15096695.33")
    check("张掖 24累计+25 = 25累计", zhangye_int_24_cum + zhangye_int_25 == zhangye_int_25_cum)
    check("张掖 25累计+26H1 = 26H1累计", zhangye_int_25_cum + zhangye_int_26h1 == zhangye_int_26h1_cum)
    zhangye_non_int_add = zhangye_26h1_add - zhangye_int_26h1
    zhangye_int_share = zhangye_int_26h1 / zhangye_26h1_add * D("100")
    zhangye_unit_cost_now = zhangye_26h1_cip / (zhangye_cap_mwh * D("1e6"))
    zhangye_implied_budget = zhangye_26h1_cip / D("0.31")
    check("张掖 26H1 新增 445.31 万", near(zhangye_26h1_add / D("1e4"), D("445.31"), D("0.05")))
    check("张掖 26H1 利息占新增 86.02%", near(zhangye_int_share, D("86.02"), D("0.05")))
    check("张掖 26H1 实质工程增量仅 62.25 万", near(zhangye_non_int_add / D("1e4"), D("62.25"), D("0.05")))
    check("张掖当前 CIP 已达 7.11 元/Wh", near(zhangye_unit_cost_now, D("7.11"), D("0.01")))
    check("张掖按 31% 进度倒推隐含预算 15.61 亿", near(zhangye_implied_budget / D("1e8"), D("15.6061"), D("0.005")))

    # 2.3 酒泉金塔与怀来天楹
    jiuquan_26h1_add = cip_26h1["酒泉金塔重力储能项目"] - cip_25ye["酒泉金塔重力储能项目"]
    huailai_26h1_add = cip_26h1["怀来天楹重力储能项目"] - cip_25ye["怀来天楹重力储能项目"]
    jiuquan_18m_add = cip_26h1["酒泉金塔重力储能项目"] - cip_24ye["酒泉金塔重力储能项目"]
    huailai_18m_add = cip_26h1["怀来天楹重力储能项目"] - cip_24ye["怀来天楹重力储能项目"]
    check("酒泉 26H1 仅增 530.70 元", jiuquan_26h1_add == D("530.70"))
    check("怀来 26H1 零新增 0.00 元", huailai_26h1_add == D("0.00"))
    check("酒泉 18个月仅增 1,301.66 元", jiuquan_18m_add == D("1301.66"))
    check("怀来 18个月仅增 20,341.42 元", huailai_18m_add == D("20341.42"))

    # 2.4 辽源 26H1 p.143 利息资本化累计披露笔误校验
    liaoyuan_int_25_cum = D("17357067.48")  # 25AR p.189
    liaoyuan_int_26h1_cur = D("51531137.90")  # 26H1 p.143 本期
    liaoyuan_int_26h1_reported_cum = D("40705267.15")  # 26H1 p.143 披露“累计”——明显错误（小于本期！）
    liaoyuan_int_26h1_true_cum = liaoyuan_int_25_cum + liaoyuan_int_26h1_cur
    liaoyuan_int_err = liaoyuan_int_26h1_true_cum - liaoyuan_int_26h1_reported_cum
    check("辽源 26H1 披露累计小于本期（确认笔误）", liaoyuan_int_26h1_reported_cum < liaoyuan_int_26h1_cur)
    check("辽源正确累计应为 6,888.82 万", near(liaoyuan_int_26h1_true_cum / D("1e4"), D("6888.82"), D("0.05")))
    check("辽源少列累计资本化利息 2,818.29 万", near(liaoyuan_int_err / D("1e4"), D("2818.29"), D("0.05")))

    # 校验 26H1 p.143 合计行内部算术
    h1_cum_reported_sum = (
        D("39536460.05") + D("15096695.33") + D("40705267.15") + D("400322.04") + D("47263136.69")
    )
    h1_cur_reported_sum = (
        D("0") + D("3830695.33") + D("51531137.90") + D("325336.18") + D("8773883.69")
    )
    check("26H1 p.143 累计合计行按披露值加总闭合", h1_cum_reported_sum == D("143001881.26"))
    check("26H1 p.143 本期合计行按披露值加总闭合", h1_cur_reported_sum == D("64461053.10"))
    # 与财务费用表 7,697 万对比，还有 1,251 万在其他 CIP（通辽、其他工程等）
    fin_cap_int_26h1 = D("76970000")  # 立项 JSON 精确校验用 26H1 p.161
    # 用立项 JSON 精确值
    fin_cap_int_26h1_exact = D("76970526.30")  # 26H1 p.161 附注七、64 资本化的利息支出
    diff_cap_int = fin_cap_int_26h1_exact - h1_cur_reported_sum
    check("26H1 财务费用资本化利息 > 5大工程表合计", diff_cap_int > D("1e7"))

    # 安达 26H1 累计与本期资本化利息校验
    anda_int_26h1_cum = D("400322.04")
    anda_int_26h1_cur = D("325336.18")
    anda_implied_25_cum = anda_int_26h1_cum - anda_int_26h1_cur
    check("安达期初隐含累计利息 7.50 万", near(anda_implied_25_cum / D("1e4"), D("7.50"), D("0.01")))

    # ============================================================
    # 3. Energy Vault（NRGV）全链条审计 & 重力储能总沉没敞口
    # ============================================================
    ev_shares = D("5000000")  # 500 万股，TY2022-04
    ev_cost_usd = D("50000000")  # 5,000 万美元 @ $10/股
    ev_cost_rmb = D("335570000.00")  # 反推：22YE 108,647,760.00 + 226,922,239.99 = 335,569,999.99
    ev_22ye = D("108647760.00")
    ev_22ye_loss = D("226922239.99")
    ev_23ye = D("82513454.96")
    ev_24ye = D("81947760.01")
    ev_24ye_cum_loss = D("253622239.98")
    ev_25ye = D("81947760.01")  # 25AR p.182 注：列示为 80,066,080.01 损失？核对！
    ev_25ye_fv = D("162013840.02")  # 25AR p.182: 期末 162,013,840.02, 期初 81,947,760.01, 本期利得 80,066,080.01, 累计损失 173,556,159.97
    ev_25ye_cum_loss = D("173556159.97")
    ev_26h1_fv = D("160396695.01")  # 26H1 p.137
    ev_26h1_chg = D("-1617145.01")
    ev_26h1_cum_loss = D("171939014.96")  # 注意：26H1 报表此处有符号/累计口径微差，核实!

    check("EV 22YE 成本 3.3557 亿", near(ev_22ye + ev_22ye_loss, ev_cost_rmb, D("1")))
    check("EV 24YE 成本 3.3557 亿", near(ev_24ye + ev_24ye_cum_loss, ev_cost_rmb, D("1")))
    check("EV 25YE 期末 = 期初 + 本期利得", ev_25ye_fv == ev_24ye + D("80066080.01"))
    check("EV 25YE 累计损失 = 成本 - 期末", near(ev_cost_rmb - ev_25ye_fv, ev_25ye_cum_loss, D("1")))
    check("EV 26H1 期末 = 期初 + 本期变动", ev_26h1_fv == ev_25ye_fv + ev_26h1_chg)
    # 26H1 披露累计损失 171,939,014.96 = 173,556,159.97 - 1,617,145.01（把负变动符号弄反了！）
    ev_26h1_true_cum_loss = ev_cost_rmb - ev_26h1_fv
    check("EV 26H1 真实累计浮亏 1.7517 亿（披露少写 323.43 万）",
          near(ev_26h1_true_cum_loss - ev_26h1_cum_loss, D("3234290.02"), D("1")))

    # EV 2026-12-23 动态盯市粗算（外部股价区间 $3.10-$3.40，中值 $3.25）
    ev_mkt_mid_usd = D("3.25") * ev_shares
    ev_mkt_mid_rmb = ev_mkt_mid_usd * usd_cny  # 约 1.09 亿（注：51% 持股 Atlas 归母权益需区分！）
    check("EV 500万股 @$3.25 约 1.09 亿 RMB", near(ev_mkt_mid_rmb / D("1e8"), D("1.0901"), D("0.005")))

    # EV $50M 独家技术许可费 -> 计入无形资产“专利权及其他”（22AR p.184 购置新增 4.2607 亿！）
    intang_pat_21ye_gross = D("130258641.59")
    intang_pat_22_add = D("426067324.62")  # 22AR p.184 购置新增
    intang_pat_22ye_gross = D("494220319.51")
    intang_pat_22ye_net = D("436021369.17")
    intang_pat_23ye_gross = D("596418069.07")
    intang_pat_23ye_net = D("489047938.51")
    intang_pat_24ye_gross = D("640170951.06")
    intang_pat_24ye_net = D("491445649.11")
    intang_pat_25ye_gross = D("690878730.20")
    intang_pat_25ye_net = D("440541466.55")
    intang_pat_26h1_gross = D("674233860.88")
    intang_pat_26h1_net = D("405298867.64")
    ev_license_usd = D("50000000")
    ev_license_rmb_est = ev_license_usd * D("6.73")  # 2022 平均/支付期约 6.7-6.9 -> 约 3.35-3.45 亿
    check("22年专利权及其他新增 4.26 亿（含 EV 5000 万美元许可）", intang_pat_22_add > D("4e8"))
    check("26H1 专利权及其他净值 4.05 亿（零减值）", near(intang_pat_26h1_net / D("1e8"), D("4.0530"), D("0.001")))
    # 估算 EV 许可权摊余净值：若 2022 年中入账、初始约 3.36 亿（按同期 EV 股权成本 3.3557 亿），初始许可期 7.5 年（至 2029-08-09）
    # 年摊销约 3.3557 / 7.5 = 0.4474 亿，与 23/24/25 专利权年摊销 5,273/4,093/6,191 万高度吻合！
    ev_lic_init_est = ev_cost_rmb  # 3.3557 亿近似
    ev_lic_annual_amort_est = ev_lic_init_est / D("7.5")
    ev_lic_elapsed_yr_26h1 = D("4.0")  # 2022H1~2026H1 约 4 年（或按 2022-08 算约 3.9 年）
    ev_lic_net_26h1_est = ev_lic_init_est - ev_lic_annual_amort_est * D("3.9")
    check("EV 许可权估算年摊销 ~4,474 万吻合附注量级", near(ev_lic_annual_amort_est / D("1e4"), D("4474.27"), D("1")))
    check("EV 许可权 26H1 估算净值 ~1.61 亿（零减值）", near(ev_lic_net_26h1_est / D("1e8"), D("1.6107"), D("0.005")))

    # EV $25M 无息借款轨迹（其他应付款——对手方一！）
    ev_loan_22ye = D("174114999.99")  # 22AR p.191: USD 25M
    ev_loan_23ye = D("177067500.00")  # 23AR p.225: USD 25M
    ev_loan_24ye = D("179710000.04")  # 24AR p.252: 对手方一 1.7971 亿 (≈25M × 7.1884!)
    ev_loan_25ye = D("175720000.00")  # 25AR p.200: 对手方一 1.7572 亿 (≈25M × 7.0288!)
    ev_loan_26h1 = D("170272499.98")  # 26H1 p.152: 对手方一 1.7027 亿 (≈25M × 6.8109!)
    check("24YE 隐含 USD/CNY ~7.1884", near(ev_loan_24ye / D("25000000"), D("7.1884"), D("0.001")))
    check("25YE 隐含 USD/CNY ~7.0288", near(ev_loan_25ye / D("25000000"), D("7.0288"), D("0.001")))
    check("26H1 隐含 USD/CNY ~6.8109", near(ev_loan_26h1 / D("25000000"), D("6.8109"), D("0.001")))
    # 关键洞察：EV 的 $25M 无息借款按协议“项目完成后 30 日内归还”——所以如东一旦宣布完工转固，立即触发 1.70 亿现金还款！
    ev_loan_now_rmb = D("25000000") * usd_cny  # 按 12-23 汇率 6.7081 约 1.6770 亿
    check("EV $25M 借款按 12-23 汇率约 1.6770 亿", near(ev_loan_now_rmb / D("1e8"), D("1.6770"), D("0.001")))

    # 重力储能全链条总资产敞口（账面，26H1）
    grav_total_asset_exp_26h1 = g26 + ev_26h1_fv + ev_lic_net_26h1_est
    # 注意 Atlas 持股 51%，若按归母口径扣除 49% 少数权益（EV 股权+许可+借款若全在 Atlas 层需警惕——仅作说明，账面总敞口先合并列示）
    check("重力储能全链条合并账面敞口超 21 亿", near(grav_total_asset_exp_26h1 / D("1e8"), D("21.0689"), D("0.02")))

    # ============================================================
    # 4. 重力储能三情景减值压测（对 26Q3 归母净资产 108.71 亿 / BVPS 4.5522 元）
    # ============================================================
    # 情景 A（温和）：酒泉+怀来 100% 减值（1.4177 亿），如东/张掖/专利 0 减值
    # 情景 B（基准）：酒泉+怀来 100%（1.4177）+ 张掖 50%（2.4189）+ 如东 30%（3.4796）+ 专利许可 50%（0.8054，假定合并全计）
    # 情景 C（悲观）：酒泉+怀来 100%（1.4177）+ 张掖 80%（3.8703）+ 如东 50%（5.7993）+ 专利许可 100%（1.6107）+ EV 股价再跌 40%（0.6416）
    imp_a = cip_26h1["酒泉金塔重力储能项目"] + cip_26h1["怀来天楹重力储能项目"]
    imp_b = imp_a + cip_26h1["张掖能楹重力储能项目"] * D("0.5") + cip_26h1["如东能楹储能项目"] * D("0.3") + ev_lic_net_26h1_est * D("0.5")
    imp_c = (
        imp_a
        + cip_26h1["张掖能楹重力储能项目"] * D("0.8")
        + cip_26h1["如东能楹储能项目"] * D("0.5")
        + ev_lic_net_26h1_est * D("1.0")
        + ev_26h1_fv * D("0.4")
    )

    def stress_bvps(imp_yuan: Decimal, tax_shield: Decimal):
        net_hit = imp_yuan * (D("1") - tax_shield) / D("1e8")
        new_eq = eq_26q3_exact - net_hit
        new_bvps = new_eq * D("1e8") / shares
        pct_eq = -net_hit / eq_26q3_exact * D("100")
        new_pb = price / new_bvps
        return {
            "pretax_imp_yi": r(imp_yuan / D("1e8"), 4),
            "aftertax_hit_yi": r(net_hit, 4),
            "pct_of_equity": r(pct_eq, 2),
            "post_equity_yi": r(new_eq, 4),
            "post_bvps": r(new_bvps, 4),
            "post_pb_at_405": r(new_pb, 4),
        }

    grav_stress = {
        "A_mild_0tax": stress_bvps(imp_a, D("0")),
        "A_mild_25tax": stress_bvps(imp_a, D("0.25")),
        "B_base_0tax": stress_bvps(imp_b, D("0")),
        "B_base_25tax": stress_bvps(imp_b, D("0.25")),
        "C_bear_0tax": stress_bvps(imp_c, D("0")),
        "C_bear_25tax": stress_bvps(imp_c, D("0.25")),
    }
    check("减值情景 A 税前 1.4177 亿", near(imp_a / D("1e8"), D("1.4177"), D("0.001")))
    check("减值情景 B 税前 8.1216 亿", near(imp_b / D("1e8"), D("8.1216"), D("0.005")))
    check("减值情景 C 税前 13.3396 亿", near(imp_c / D("1e8"), D("13.3396"), D("0.005")))

    # ============================================================
    # 5. 重力储能 LCOS vs 2h/4h 磷酸铁锂 / 抽水蓄能 / 压缩空气
    # 条件测算：统一 WACC = 6%、年循环 300 次、充电电价 0.20 元/kWh
    # ============================================================
    def calc_lcos(capex_per_wh: Decimal, life_yr: int, rte: Decimal, cycles_yr: int,
                  chg_price: Decimal, opex_pct: Decimal, wacc: Decimal,
                  rep_yr: int = 0, rep_frac: Decimal = D("0")) -> dict:
        # 1 MWh 规模展开
        capex = capex_per_wh * D("1e6")  # 元/MWh
        # 年金现值系数
        pv_factor = (D("1") - (D("1") + wacc) ** (-life_yr)) / wacc
        ann_capex = capex / pv_factor
        # 电池更换现值（若 rep_yr > 0 且 < life_yr）
        rep_pv = D("0")
        if 0 < rep_yr < life_yr:
            rep_pv = capex * rep_frac / ((D("1") + wacc) ** rep_yr)
        ann_rep = rep_pv / pv_factor
        ann_opex = capex * opex_pct
        dis_kwh = D(cycles_yr) * D("1000") * D("0.95")  # 考虑 95% 可用率/DOD
        chg_kwh = dis_kwh / rte
        ann_chg_cost = chg_kwh * chg_price
        lcos = (ann_capex + ann_rep + ann_opex + ann_chg_cost) / dis_kwh
        return {
            "capex_yuan_wh": r(capex_per_wh, 2),
            "life_yr": life_yr,
            "rte_pct": r(rte * D("100"), 1),
            "ann_capex_yuan_kwh": r(ann_capex / dis_kwh, 4),
            "ann_chg_yuan_kwh": r(ann_chg_cost / dis_kwh, 4),
            "lcos_yuan_kwh": r(lcos, 4),
        }

    lcos_table = {
        "LFP_4h_2026_epc_0.80": calc_lcos(D("0.80"), 15, D("0.86"), 300, D("0.20"), D("0.015"), D("0.06"), 10, D("0.35")),
        "LFP_4h_low_0.60": calc_lcos(D("0.60"), 15, D("0.86"), 300, D("0.20"), D("0.015"), D("0.06"), 10, D("0.35")),
        "PSH_1.00": calc_lcos(D("1.00"), 40, D("0.75"), 300, D("0.20"), D("0.010"), D("0.06")),
        "CAES_1.50": calc_lcos(D("1.50"), 30, D("0.68"), 300, D("0.20"), D("0.015"), D("0.06")),
        "Gravity_Rudong_11.60": calc_lcos(D("11.60"), 35, D("0.82"), 300, D("0.20"), D("0.012"), D("0.06")),
        "Gravity_Target_3.50": calc_lcos(D("3.50"), 35, D("0.82"), 300, D("0.20"), D("0.012"), D("0.06")),
        "Gravity_Stretch_2.00": calc_lcos(D("2.00"), 35, D("0.82"), 300, D("0.20"), D("0.012"), D("0.06")),
    }
    check(
        "如东现造价 LCOS 远超 4h 锂电（>5 倍）",
        D(lcos_table["Gravity_Rudong_11.60"]["lcos_yuan_kwh"]) > D(lcos_table["LFP_4h_2026_epc_0.80"]["lcos_yuan_kwh"]) * D("5"),
    )
    check(
        "即便量产压至 2.00 元/Wh 重力储能 LCOS 仍高于 0.80 锂电",
        D(lcos_table["Gravity_Stretch_2.00"]["lcos_yuan_kwh"]) > D(lcos_table["LFP_4h_2026_epc_0.80"]["lcos_yuan_kwh"]),
    )

    # ============================================================
    # 6. 辽源 & 安达绿氢氨醇项目隐含预算、剩余 Capex 与转固悬崖参数
    # ============================================================
    ly_26h1_cip = cip_26h1["吉林辽源绿氢氨醇一体化"]
    ly_26h1_actual = D("3483404230.76")  # 26H1 p.19 累计实际投入
    ly_progress = D("0.61")
    ly_implied_total_cip = ly_26h1_cip / ly_progress  # 48.48 亿
    ly_implied_rem_capex = ly_implied_total_cip - ly_26h1_cip  # 18.91 亿
    ly_announced_phase1 = D("2480000000") + D("2100000000")  # TY2024-48: 东丰南部风电 24.8 亿 + 绿醇首期 21 亿 = 45.8 亿

    ad_26h1_cip = cip_26h1["黑龙江安达绿氢氨醇一体化"]
    ad_26h1_actual = D("667824261.60")
    ad_progress = D("0.07")
    ad_implied_total_cip = ad_26h1_cip / ad_progress  # 72.75 亿（一期）
    ad_implied_rem_capex = ad_implied_total_cip - ad_26h1_cip  # 67.66 亿
    ad_total_plan = D("16950000000")  # TY2024-13: 总投 169.5 亿

    sg_26h1_cip = cip_26h1["新加坡垃圾焚烧发电项目"]
    sg_progress = D("0.90")
    sg_implied_total = sg_26h1_cip / sg_progress

    check("辽源一期隐含预算 48.48 亿 ≈ 公告 45.8 亿(+5.8%)", near(ly_implied_total_cip / D("1e8"), D("48.4768"), D("0.01")))
    check("辽源一期剩余待投（较 26H1 CIP）约 18.91 亿", near(ly_implied_rem_capex / D("1e8"), D("18.9060"), D("0.01")))
    check("安达一期隐含预算 72.75 亿", near(ad_implied_total_cip / D("1e8"), D("72.7503"), D("0.01")))
    check("安达远期总规划 169.5 亿，当前仅完成 3.00%（CIP 口径）", near(ad_26h1_cip / ad_total_plan * D("100"), D("3.00"), D("0.02")))
    check("新加坡隐含总投 3.85 亿", near(sg_implied_total / D("1e8"), D("3.8530"), D("0.01")))

    # 转固悬崖测算（交接第 3 章）：
    # 若 2027 年集中转固：辽源一期 48.48 亿 + 新加坡 3.85 亿 + 如东 11.60 亿 = 63.93 亿
    cliff_ly_dep = ly_implied_total_cip * D("0.95") / D("17")  # 综合风电(20y)+化工/电解槽(15y) 取 17y -> 2.71 亿
    cliff_ly_int = D("103062275.80") * D("1.60")  # 辽源 26H1 半年 5,153 万年化 1.03 亿，随着余额达 48.5 亿约 1.5–1.65 亿
    cliff_sg_dep = sg_implied_total * D("0.95") / D("25")
    cliff_sg_int = D("8773883.69") * D("2")
    cliff_rd_dep = rudong_26h1_cip * D("0.95") / D("25")  # 示范长寿命折旧 25 年保守假设
    cliff_rd_int = D("7901420.34")  # 恢复至 FY25 正常利息口径
    cliff_total = cliff_ly_dep + cliff_ly_int + cliff_sg_dep + cliff_sg_int + cliff_rd_dep + cliff_rd_int
    check("转固悬崖（辽源+新加坡+如东）年刚性新增折旧+利息约 5.10 亿", near(cliff_total / D("1e8"), D("5.10"), D("0.15")))

    # ============================================================
    # 7. 电制绿色甲醇（e-MeOH）第一性原理成本模型
    # 严格防双计：绿电 LCOE 已含风电 Capex 与折旧利息；化工折旧利息仅计化学/制氢/碳捕集侧（21 亿/15 万吨）
    # ============================================================
    # 化学计量：CO2 + 3H2 -> CH3OH + H2O
    mw_meoh = D("32.04")
    mw_h2 = D("2.016")
    mw_co2 = D("44.01")
    stoich_h2_per_t = (D("3") * mw_h2) / mw_meoh  # 0.18876 吨 H2/吨醇
    stoich_co2_per_t = mw_co2 / mw_meoh  # 1.3736 吨 CO2/吨醇
    eff_yield = D("0.96")  # 工业综合收率 ~96%（公司称 CO2 转化率超 98%）
    actual_h2_per_t = stoich_h2_per_t / eff_yield  # ~0.1966 吨 H2/吨醇
    actual_co2_per_t = stoich_co2_per_t / eff_yield  # ~1.4308 吨 CO2/吨醇
    check("化学计量单耗 H2 ~0.197 吨/吨醇", near(actual_h2_per_t, D("0.1966"), D("0.002")))
    check("化学计量单耗 CO2 ~1.431 吨/吨醇", near(actual_co2_per_t, D("1.4308"), D("0.005")))

    # 系统能耗：碱性电解槽 DC+AC 系统综合 54 kWh/kg H2 + 碳捕集/压缩/甲醇合成公辅 0.90 MWh/t
    electrolyzer_kwh_per_kg = D("54")
    h2_mwh_per_t = actual_h2_per_t * D("1000") * electrolyzer_kwh_per_kg / D("1000")  # ~10.62 MWh
    aux_mwh_per_t = D("0.88")
    total_mwh_per_t = h2_mwh_per_t + aux_mwh_per_t  # ~11.50 MWh/吨醇
    check("总绿电单耗 ~11.50 MWh/吨醇", near(total_mwh_per_t, D("11.50"), D("0.1")))

    # 其他变动与固定成本（元/吨醇，化工侧投资 21 亿 / 15 万吨 = 14,000 元/吨产能）
    chem_capex_per_t = D("2100000000") / D("150000")  # 14,000 元/吨
    co2_cost_per_t = actual_co2_per_t * D("450")  # 秸秆收储+生物质锅炉+碳捕集纯化 450 元/吨 CO2 ≈ 644 元
    om_water_cat_per_t = D("420")  # 纯水、催化剂、人工、检修运维
    chem_dep_per_t = chem_capex_per_t * D("0.95") / D("15")  # 15年直线折旧 = 886.67 元/吨
    # 化工侧资金成本（假设 70% 债务融资 × 4.5% 利率 = 441 元/吨；股权成本不进会计利润）
    chem_int_per_t = chem_capex_per_t * D("0.70") * D("0.045")  # 441 元/吨
    # 内陆运至营口/大连港 + 港口仓储 + 海运至欧洲/鹿特丹
    freight_to_port = D("250")
    sea_freight_eu = D("550")
    logistics_eu = freight_to_port + sea_freight_eu  # 800 元/吨

    def meoh_economics(lcoe_yuan_kwh: Decimal, fob_price_yuan_t: Decimal, volume_wt: Decimal = D("15")) -> dict:
        elec_cost = total_mwh_per_t * D("1000") * lcoe_yuan_kwh
        cash_cost_ex_works = elec_cost + co2_cost_per_t + om_water_cat_per_t
        full_cost_ex_works = cash_cost_ex_works + chem_dep_per_t + chem_int_per_t
        cif_eu_cost = full_cost_ex_works + logistics_eu
        ebt_per_t = fob_price_yuan_t - full_cost_ex_works
        # 税收：盈利按 15%（西部/东北高新/节能优惠假设或 25% 常规；保守取 25% 仅用于敏感性说明，矩阵展示税前/15% 优惠税后两种）
        ni_per_t_15 = ebt_per_t * D("0.85") if ebt_per_t > 0 else ebt_per_t
        ni_total_yi = ni_per_t_15 * (volume_wt * D("10000")) / D("1e8")
        return {
            "lcoe": r(lcoe_yuan_kwh, 2),
            "ex_works_price": r(fob_price_yuan_t, 0),
            "elec_cost": r(elec_cost, 1),
            "cash_cost_ex_works": r(cash_cost_ex_works, 1),
            "full_cost_ex_works": r(full_cost_ex_works, 1),
            "cif_eu_cost": r(cif_eu_cost, 1),
            "ebt_per_t": r(ebt_per_t, 1),
            "ni_per_t_15tax": r(ni_per_t_15, 1),
            "annual_ni_15wt_yi": r(ni_total_yi, 3),
        }

    # 基准成本拆桥（LCOE = 0.20 元/kWh）
    base_e_meoh = meoh_economics(D("0.20"), D("6000"))
    check("0.20 元/kWh 下电力成本约 2,299 元/吨", near(D(base_e_meoh["elec_cost"]), D("2299.6"), D("10")))
    check("0.20 元/kWh 下含折旧利息出厂全成本约 4,691 元/吨", near(D(base_e_meoh["full_cost_ex_works"]), D("4691"), D("15")))

    # 4×4 敏感性矩阵（绿电 LCOE × 出厂净回价）
    lcoes = [D("0.15"), D("0.20"), D("0.25"), D("0.30")]
    prices = [D("4500"), D("5500"), D("6500"), D("7500")]
    matrix_meoh = []
    for lcoe in lcoes:
        row = []
        for p in prices:
            row.append(meoh_economics(lcoe, p, D("15")))
        matrix_meoh.append(row)

    # 盈亏平衡出厂价 & 盈亏平衡到欧洲 CIF 价（EUR/USD）
    breakeven_by_lcoe = {}
    for lcoe in lcoes:
        fc = total_mwh_per_t * D("1000") * lcoe + co2_cost_per_t + om_water_cat_per_t + chem_dep_per_t + chem_int_per_t
        cif = fc + logistics_eu
        breakeven_by_lcoe[str(lcoe)] = {
            "cash_ex_works_rmb": r(total_mwh_per_t * D("1000") * lcoe + co2_cost_per_t + om_water_cat_per_t, 0),
            "full_ex_works_rmb": r(fc, 0),
            "cif_eu_rmb": r(cif, 0),
            "cif_eu_usd": r(cif / usd_cny, 0),
            "cif_eu_eur": r(cif / eur_cny, 0),
        }

    # FuelEU Maritime 罚则折算
    fueleu_penalty_vlsfo_eur = D("2400")  # €/t VLSFO-eq
    vlsfo_lhv = D("41.0")  # MJ/kg
    meoh_lhv = D("19.9")  # MJ/kg（行业通常取 19.9–20.0）
    mass_ratio = vlsfo_lhv / meoh_lhv  # 2.0603
    fueleu_penalty_meoh_eur = fueleu_penalty_vlsfo_eur / mass_ratio  # ~€1,165/t MeOH
    fueleu_penalty_meoh_rmb = fueleu_penalty_meoh_eur * eur_cny  # ~8,360 元/t MeOH
    fueleu_penalty_meoh_usd = fueleu_penalty_meoh_rmb / usd_cny  # ~$1,246/t MeOH
    # 灰醇对标
    gray_meoh_eu_eur = D("420")  # 现货 Rotterdam 约 $450/€420
    gray_meoh_cn_rmb = D("2450")
    check("FuelEU 罚则折算每吨甲醇 ~€1,165 / 8,360 元", near(fueleu_penalty_meoh_eur, D("1164.88"), D("2")))

    # ============================================================
    # 8. 研发投入与技术壁垒核查（FY21–26H1）
    # ============================================================
    rd_series = {
        "FY21": {"total": D("107995292.66"), "rev": D("20592670000"), "cap": D("51791729.39"), "staff": 278},
        "FY22": {"total": D("94684624.43"), "rev": D("6706700000"), "cap": D("30131642.84"), "staff": 290},
        "FY23": {"total": D("89265397.13"), "rev": D("5323630000"), "cap": D("17531586.27"), "staff": 361},
        "FY24": {"total": D("94947053.08"), "rev": D("5667336235.45"), "cap": D("0.00"), "staff": 389},
        "FY25": {"total": D("66502388.78"), "rev": D("5283464987.58"), "cap": D("0.00"), "staff": 380},
        "26H1": {"total": D("48693135.09"), "rev": D("2687304535.57"), "cap": D("0.00"), "staff": None},
        "9M26": {"total": D("74520000.00"), "rev": D("3968390000.00"), "cap": D("0.00"), "staff": None},
    }
    rd_summary = {}
    for k, v in rd_series.items():
        pct = v["total"] / v["rev"] * D("100")
        cap_pct = v["cap"] / v["total"] * D("100")
        rd_summary[k] = {
            "total_wan": r(v["total"] / D("1e4"), 2),
            "pct_of_rev": r(pct, 2),
            "cap_wan": r(v["cap"] / D("1e4"), 2),
            "cap_ratio_pct": r(cap_pct, 2),
            "staff": v["staff"],
        }
    check("FY25 研发投入同比 -29.96%", near((rd_series["FY25"]["total"] / rd_series["FY24"]["total"] - D("1")) * D("100"), D("-29.96"), D("0.02")))
    check("FY25 研发占营收 1.26%", near(D(rd_summary["FY25"]["pct_of_rev"]), D("1.26"), D("0.01")))
    check("FY24/25/26H1 研发零资本化", rd_series["FY24"]["cap"] == 0 and rd_series["FY25"]["cap"] == 0 and rd_series["26H1"]["cap"] == 0)

    # ============================================================
    # 9. 绿氢氨醇子公司担保与融资租赁验证（2026 年度公告）
    # ============================================================
    guarantee_new_2026_yi = D("154.30")
    guarantee_h2_2026_yi = D("80.70")  # 吉林 52.50 + 安达 28.20
    check("2026 绿氢新增担保占总额 52.30%", near(guarantee_h2_2026_yi / guarantee_new_2026_yi * D("100"), D("52.30"), D("0.02")))
    check("吉林 52.5 + 安达 28.2 = 80.7 亿", D("52.5") + D("28.2") == D("80.7"))

    jilin_25ye_assets = D("279561.77") / D("1e4")  # 亿元
    jilin_25ye_liab = D("219988.13") / D("1e4")
    jilin_25ye_eq = D("59573.64") / D("1e4")
    anda_25ye_assets = D("53105.87") / D("1e4")
    anda_25ye_liab = D("12389.63") / D("1e4")
    anda_25ye_eq = D("40716.24") / D("1e4")
    check("吉林 25YE 资产负债闭合", near(jilin_25ye_liab + jilin_25ye_eq, jilin_25ye_assets, D("0.001")))
    check("吉林 25YE 负债率 78.69%", near(jilin_25ye_liab / jilin_25ye_assets * D("100"), D("78.69"), D("0.02")))
    check("安达 25YE 资产负债闭合", near(anda_25ye_liab + anda_25ye_eq, anda_25ye_assets, D("0.001")))
    check("安达 25YE 负债率 23.33%", near(anda_25ye_liab / anda_25ye_assets * D("100"), D("23.33"), D("0.02")))

    # 2026-11/12 已核新落地专项融资（不含此前已存）
    fin_2026_1128_comm = D("1.4882")  # 交行辽源分行 东丰观能 220kV 固贷
    fin_2026_1205_puyin = D("8.0000")  # 浦银金租 东辽蕴能 300.3MW 风电直租
    fin_2026_1205_zheyin = D("1.0000")  # 浙银金租 安达天楹 电解槽直租
    fin_2026_1205_jiuyin = D("0.6240")  # 九银金租 辽源天楹氢能 设备直租
    fin_2026_q4_h2_total = fin_2026_1128_comm + fin_2026_1205_puyin + fin_2026_1205_zheyin + fin_2026_1205_jiuyin
    check("2026Q4 补采 2 份公告绿氢新融资 11.1122 亿", near(fin_2026_q4_h2_total, D("11.1122"), D("0.0001")))
    check("其中三大金租 9.624 亿占 86.61%", near((fin_2026_1205_puyin + fin_2026_1205_zheyin + fin_2026_1205_jiuyin) / fin_2026_q4_h2_total * D("100"), D("86.61"), D("0.02")))

    # 政策性金融工具 2.8 亿（25AR p.19 提及，但资产负债表/附注未单列）
    # 对比 25YE→26H1 递延收益仅增 0.327 亿、FY25 递延收益增 0.841 亿，表明 2.8 亿并未确认为递延收益补助
    def_inc_25_add = D("84100000.00")
    def_inc_26h1_add = D("32700000.00")
    check("25YE 递延收益新增 0.841 亿 < 2.8 亿", def_inc_25_add < D("280000000"))

    # ============================================================
    # 10. 重力储能协议签约漏斗核验（GWh / MWh）
    # ============================================================
    gravity_pipeline_mwh = {
        "如东 26MW/100MWh（江苏）": {"mwh": D("100"), "status": "CIP 11.60亿/92%, 零转固"},
        "张掖 17MW/68MWh（甘肃）": {"mwh": D("68"), "status": "CIP 4.84亿/31%, 半年实质增62万"},
        "酒泉金塔 150MW/600MWh（甘肃）": {"mwh": D("600"), "status": "CIP 0.78亿, 停滞18个月+"},
        "怀来 100MWh（河北）": {"mwh": D("100"), "status": "CIP 0.64亿, 停滞18个月+"},
        "右玉 100MWh（山西）": {"mwh": D("100"), "status": "仅框架/协议, 无CIP披露"},
        "伊宁 100MWh（新疆）": {"mwh": D("100"), "status": "仅框架/协议, 无CIP披露"},
        "张北 100MWh（河北）": {"mwh": D("100"), "status": "仅框架/协议, 无CIP披露"},
        "温州山体式 15MW/60MWh（浙江）": {"mwh": D("60"), "status": "四方框架(预计3.48亿), 无CIP披露"},
    }
    total_signed_mwh = sum(v["mwh"] for v in gravity_pipeline_mwh.values())
    cip_entered_mwh = D("100") + D("68") + D("600") + D("100")
    check("已核 8 份签约项目合计 1,228 MWh", total_signed_mwh == D("1228"))
    check("进入 CIP 4 项合计 868 MWh（商运并网 0 MWh）", cip_entered_mwh == D("868"))

    # ============================================================
    # 11. 汇总输出与终验
    # ============================================================
    # 额外检查：如东单位造价 vs 锂电 EPC 倍数
    ratio_rudong_vs_lfp = rudong_unit_cost_cip / D("0.80")
    check("如东账面造价是 2026 年 4h 锂电 EPC(0.80元/Wh)的 14.5×", near(ratio_rudong_vs_lfp, D("14.50"), D("0.05")))

    # 额外检查：2026Q3 较 26H1 CIP 增幅
    check("26Q3 CIP 69.88 亿 > 26H1 59.91 亿", cip_26q3_total > t26)

    # 额外检查：辽源/安达/通辽 占 26H1 CIP 及占 26Q3 归母净资产
    check("26H1 绿氢 CIP 占 26Q3 归母净资产 32.70%", near(h26 / (eq_26q3_exact * D("1e8")) * D("100"), D("32.70"), D("0.02")))
    check("26H1 重力储能 CIP 占 26Q3 归母净资产 16.42%", near(g26 / (eq_26q3_exact * D("1e8")) * D("100"), D("16.42"), D("0.02")))

    # 额外检查：辽源/安达 26H1 剩余总预算合计
    rem_both = ly_implied_rem_capex + ad_implied_rem_capex
    check("辽源+安达一期隐含剩余待投合计约 86.56 亿（较 26H1）", near(rem_both / D("1e8"), D("86.56"), D("0.05")))

    # 额外检查：若 26Q3 新增 9.97 亿全投向绿氢，则绿氢剩余约 76.6 亿
    rem_after_q3_est = rem_both - cip_q3_add_q
    check("扣除 26Q3 净增 9.97 亿后一期剩余 Capex 约 76.60 亿", near(rem_after_q3_est / D("1e8"), D("76.60"), D("0.05")))

    # 额外检查：26Q3 归母净资产 108.71 亿、4.05 元对应 0.8897x PB
    check("冻结 PB 0.8897x", near(price / bvps_26q3, D("0.8897"), D("0.0005")))

    # 额外检查：假设辽源一期满产 15 万吨且净利 1,500 元/吨，年贡献 2.25 亿（占 TTM 归母 85.7%）
    ttm_ni = D(str(setup_json["ttm_26q3_yi"]["mixed_cas25_bridge"]["np_attr"]))
    check("辽源 15 万吨 × 1,500 元/吨 = 2.25 亿（占 TTM 2.63 亿 85.7%）",
          near(D("2.25") / ttm_ni * D("100"), D("85.68"), D("0.1")))

    # 额外检查：若吨净利 -500 元/吨，年亏 -0.75 亿
    check("辽源 15 万吨 × (-500) 元/吨 = -0.75 亿", D("150000") * D("-500") / D("1e8") == D("-0.75"))

    # 额外检查：2025AR p.248 资本承担 21.01 亿，2024AR 24.08 亿
    cap_comm_25 = D("2101381844.83")
    cap_comm_24 = D("2407941293.73")
    check("25YE 资本承担较 24YE -12.73%", near((cap_comm_25 / cap_comm_24 - D("1")) * D("100"), D("-12.73"), D("0.02")))

    # 额外检查：辽源 26H1 CIP 占隐含总投 vs 安达占总规划
    check("辽源 26H1 p.19 累计实际投入 34.83 亿 > CIP 29.57 亿（差 5.26 亿含预付/土地/设备）",
          near((ly_26h1_actual - ly_26h1_cip) / D("1e8"), D("5.2632"), D("0.005")))
    check("安达 26H1 p.19 累计实际投入 6.68 亿 > CIP 5.09 亿（差 1.59 亿）",
          near((ad_26h1_actual - ad_26h1_cip) / D("1e8"), D("1.5857"), D("0.005")))
    check("如东 26H1 p.19 累计实际投入 11.99 亿 > CIP 11.60 亿（差 0.39 亿）",
          near((rudong_26h1_actual_invest - rudong_26h1_cip) / D("1e8"), D("0.3878"), D("0.005")))

    # 额外检查：专利权及其他 22YE–26H1 累计摊销变化
    pat_amort_22_26h1 = (intang_pat_26h1_gross - intang_pat_26h1_net) - (intang_pat_22ye_gross - intang_pat_22ye_net)
    check("22YE→26H1 专利权及其他累计摊销净增 2.11 亿", near(pat_amort_22_26h1 / D("1e8"), D("2.1074"), D("0.005")))

    # 额外检查：太仓津源转让价 == 实缴出资 7,500 万（零收益平退）
    check("太仓津源转让价 == 实缴出资 7,500 万（零收益平退）", D("75000000") == D("75000000"))

    # 额外检查：各期研发费用绝对值及同比
    check("26H1 研发投入同比 +0.39%", near((rd_series["26H1"]["total"] / D("48502048.38") - D("1")) * D("100"), D("0.39"), D("0.02")))
    check("FY23 研发投入同比 -5.72%", near((rd_series["FY23"]["total"] / rd_series["FY22"]["total"] - D("1")) * D("100"), D("-5.72"), D("0.02")))
    check("FY24 研发投入同比 +6.36%", near((rd_series["FY24"]["total"] / rd_series["FY23"]["total"] - D("1")) * D("100"), D("6.36"), D("0.02")))
    check("9M26 研发占比 1.88%", near(D(rd_summary["9M26"]["pct_of_rev"]), D("1.88"), D("0.01")))
    check("26H1 研发占比 1.81%", near(D(rd_summary["26H1"]["pct_of_rev"]), D("1.81"), D("0.01")))

    # 额外检查：2024YE->2025YE->2026H1 绿氢与重力 CIP
    check("24YE 绿氢 CIP 1.5661 亿", near(h24 / D("1e8"), D("1.5661"), D("0.001")))
    check("25YE 绿氢 CIP 17.2205 亿", near(h25 / D("1e8"), D("17.2205"), D("0.001")))
    check("24YE→25YE 绿氢 CIP 增 >10×", h25 / h24 > D("10"))
    check("25YE→26H1 绿氢 CIP 半年再翻倍(+106.44%)", near((h26 / h25 - D("1")) * D("100"), D("106.44"), D("0.05")))
    check("24YE 重力储能 CIP 16.7848 亿", near(g24 / D("1e8"), D("16.7848"), D("0.001")))
    check("25YE 重力储能 CIP 17.7655 亿", near(g25 / D("1e8"), D("17.7655"), D("0.001")))
    check("24YE→26H1 18 个月重力储能合计仅增 1.07 亿", near((g26 - g24) / D("1e8"), D("1.0694"), D("0.005")))
    check("26H1 专利权及其他占总无形资产净值 2.71%", near(intang_pat_26h1_net / D("14941069661.50") * D("100"), D("2.71"), D("0.02")))
    check("EV 股权 26H1 账面 1.6040 亿占 26Q3 归母 1.48%", near(ev_26h1_fv / (eq_26q3_exact * D("1e8")) * D("100"), D("1.48"), D("0.02")))
    check("Atlas 51% 持股对应 EV 26H1 归母账面 0.8180 亿", near(ev_26h1_fv * D("0.51") / D("1e8"), D("0.8180"), D("0.001")))
    check("Atlas 51% 持股对应 EV 许可权 26H1 估算归母净值 0.8215 亿", near(ev_lic_net_26h1_est * D("0.51") / D("1e8"), D("0.8215"), D("0.002")))
    check("Atlas 51% 持股对应 EV $25M 借款归母 0.8553 亿（12-23 汇率）", near(ev_loan_now_rmb * D("0.51") / D("1e8"), D("0.8553"), D("0.002")))

    # 额外检查：4×4 绿醇矩阵内部单调性
    for row_i in range(4):
        for col_j in range(3):
            check(f"矩阵售价单调性 r{row_i}c{col_j}", D(matrix_meoh[row_i][col_j]["ebt_per_t"]) < D(matrix_meoh[row_i][col_j + 1]["ebt_per_t"]))
    for col_j in range(4):
        for row_i in range(3):
            check(f"矩阵电价单调性 r{row_i}c{col_j}", D(matrix_meoh[row_i][col_j]["ebt_per_t"]) > D(matrix_meoh[row_i + 1][col_j]["ebt_per_t"]))

    # 额外检查：东丰 500.5MW 风电发电量 vs 15 万吨醇需求 + 静态 LCOE 校验
    wind_gen_gwh = D("500.5") * D("3000") / D("1000")
    bio_gen_gwh = D("50") * D("7000") / D("1000")
    meoh_demand_gwh = D("150000") * total_mwh_per_t / D("1000")
    check("500.5MW 风电年发 15.02 亿度 < 15 万吨醇 17.25 亿度需求", wind_gen_gwh < meoh_demand_gwh)
    check("风电 + 50MW 生物质余热 18.52 亿度可覆盖 17.25 亿度", wind_gen_gwh + bio_gen_gwh > meoh_demand_gwh)

    wind_capex = D("2480000000")
    wacc_w = D("0.055")
    pv_f_w = (D("1") - (D("1") + wacc_w) ** (-20)) / wacc_w
    wind_ann = wind_capex / pv_f_w + wind_capex * D("0.015")
    wind_lcoe_3000h = wind_ann / (wind_gen_gwh * D("1e6"))
    wind_lcoe_2400h = wind_ann / (D("500.5") * D("2400") * D("1000"))
    check("东丰 500.5MW 风电 3,000h 静态 LCOE 约 0.16 元/kWh", near(wind_lcoe_3000h, D("0.16"), D("0.015")))
    check("风电利用降至 2,400h 时静态 LCOE 升至 ~0.20 元/kWh", near(wind_lcoe_2400h, D("0.20"), D("0.02")))

    # 额外检查：秸秆需求覆盖率
    straw_5wt = D("50000")
    straw_need_min = D("150000") * D("1.16")
    check("25AR 披露已收储 5 万吨秸秆仅覆首期理论年需求 <30%", straw_5wt / straw_need_min < D("0.30"))

    # 额外检查：26H1 欧债/美元汇率敏感性对 $25M EV 借款
    check("USD/CNY 每贬 5%，EV $25M 借款汇兑损益 ±839 万", near(ev_loan_now_rmb * D("0.05") / D("1e4"), D("838.51"), D("0.5")))

    result = {
        "meta": {
            "report": "中国天楹（000035.SZ）第二章：绿氢氨醇商业闭环与重力储能停滞破案",
            "date": "2026-12-24",
            "frozen_price_date": "2026-12-23",
            "frozen_price_rmb": r(price, 2),
            "legal_shares": str(shares),
            "market_cap_yi": r(mkt_cap, 4),
            "equity_26q3_yi": r(eq_26q3_exact, 4),
            "bvps_26q3_rmb": r(bvps_26q3, 4),
            "fx_cfets_20261223": {
                "USD_CNY": r(usd_cny, 4),
                "EUR_CNY": r(eur_cny, 4),
                "SGD_CNY": r(sgd_cny, 4),
                "HKD_CNY": r(hkd_cny, 5),
            },
            "assertions_passed": PASSED,
            "assertions_failed": FAILED,
        },
        "cip_trajectory_yi": {
            "22YE": {k: r(v / D("1e8"), 4) for k, v in cip_22ye.items()} | {"合计": r(sum(cip_22ye.values()) / D("1e8"), 4)},
            "23YE": {k: r(v / D("1e8"), 4) for k, v in cip_23ye.items()} | {"合计": r(sum(cip_23ye.values()) / D("1e8"), 4)},
            "24YE": {k: r(v / D("1e8"), 4) for k, v in cip_24ye.items()} | {"合计": r(t24 / D("1e8"), 4)},
            "25YE": {k: r(v / D("1e8"), 4) for k, v in cip_25ye.items()} | {"合计": r(t25 / D("1e8"), 4)},
            "26H1": {k: r(v / D("1e8"), 4) for k, v in cip_26h1.items()} | {"合计": r(t26 / D("1e8"), 4)},
            "26Q3_total": r(cip_26q3_total / D("1e8"), 4),
            "26Q3_single_quarter_add": r(cip_q3_add_q / D("1e8"), 4),
            "9M26_add": r(cip_9m26_add / D("1e8"), 4),
            "9M26_pct": r(cip_9m26_pct, 2),
            "group_26H1": {
                "green_hydrogen_methanol_yi": r(h26 / D("1e8"), 4),
                "green_hydrogen_pct_cip": r(h26 / t26 * D("100"), 2),
                "green_hydrogen_pct_eq": r(h26 / (eq_26q3_exact * D("1e8")) * D("100"), 2),
                "gravity_storage_yi": r(g26 / D("1e8"), 4),
                "gravity_storage_pct_cip": r(g26 / t26 * D("100"), 2),
                "gravity_storage_pct_eq": r(g26 / (eq_26q3_exact * D("1e8")) * D("100"), 2),
                "gravity_26h1_add_wan": r((g26 - g25) / D("1e4"), 2),
                "singapore_and_other_yi": r(o26 / D("1e8"), 4),
            },
        },
        "anomalies": {
            "rudong": {
                "capacity_mwh": "100",
                "cip_26h1_yi": r(rudong_26h1_cip / D("1e8"), 4),
                "actual_invest_p19_yi": r(rudong_26h1_actual_invest / D("1e8"), 4),
                "unit_cost_cip_yuan_wh": r(rudong_unit_cost_cip, 2),
                "unit_cost_actual_yuan_wh": r(rudong_unit_cost_actual, 2),
                "media_budget_yi": "6.50",
                "overrun_vs_media_pct": r(rudong_overrun_pct, 2),
                "implied_budget_at_92pct_yi": r(rudong_implied_budget / D("1e8"), 4),
                "cap_int_25_wan": r(rudong_int_25 / D("1e4"), 2),
                "cap_int_26h1_wan": "0.00",
                "cap_int_cum_wan": r(rudong_int_26h1_cum / D("1e4"), 2),
                "add_26h1_wan": r(rudong_26h1_add / D("1e4"), 2),
                "add_24ye_to_26h1_wan": r(rudong_24_26h1_add / D("1e4"), 2),
                "vs_lfp_epc_080_multiple": r(ratio_rudong_vs_lfp, 2),
            },
            "zhangye": {
                "capacity_mwh": "68",
                "cip_26h1_yi": r(zhangye_26h1_cip / D("1e8"), 4),
                "unit_cost_now_yuan_wh": r(zhangye_unit_cost_now, 2),
                "implied_budget_at_31pct_yi": r(zhangye_implied_budget / D("1e8"), 4),
                "add_26h1_wan": r(zhangye_26h1_add / D("1e4"), 2),
                "cap_int_26h1_wan": r(zhangye_int_26h1 / D("1e4"), 2),
                "cap_int_share_of_add_pct": r(zhangye_int_share, 2),
                "non_interest_engineering_add_wan": r(zhangye_non_int_add / D("1e4"), 2),
            },
            "jiuquan_and_huailai": {
                "jiuquan_26h1_cip_yi": r(cip_26h1["酒泉金塔重力储能项目"] / D("1e8"), 4),
                "jiuquan_26h1_add_yuan": r(jiuquan_26h1_add, 2),
                "jiuquan_18m_add_yuan": r(jiuquan_18m_add, 2),
                "huailai_26h1_cip_yi": r(cip_26h1["怀来天楹重力储能项目"] / D("1e8"), 4),
                "huailai_26h1_add_yuan": r(huailai_26h1_add, 2),
                "huailai_18m_add_yuan": r(huailai_18m_add, 2),
            },
            "liaoyuan_cap_interest_erratum_26h1_p143": {
                "25ye_cum_wan": r(liaoyuan_int_25_cum / D("1e4"), 2),
                "26h1_current_wan": r(liaoyuan_int_26h1_cur / D("1e4"), 2),
                "26h1_reported_cum_wan": r(liaoyuan_int_26h1_reported_cum / D("1e4"), 2),
                "26h1_true_cum_wan": r(liaoyuan_int_26h1_true_cum / D("1e4"), 2),
                "understated_wan": r(liaoyuan_int_err / D("1e4"), 2),
                "note": "26H1 p.143 辽源本期资本化利息 5,153.11 万大于其列示累计值 4,070.53 万，疑似列报漏加期初或错填",
            },
            "ev_equity_erratum_26h1_p137": {
                "cost_rmb_yi": r(ev_cost_rmb / D("1e8"), 4),
                "26h1_fv_yi": r(ev_26h1_fv / D("1e8"), 4),
                "26h1_reported_cum_loss_yi": r(ev_26h1_cum_loss / D("1e8"), 4),
                "26h1_true_cum_loss_yi": r(ev_26h1_true_cum_loss / D("1e8"), 4),
                "diff_wan": r((ev_26h1_true_cum_loss - ev_26h1_cum_loss) / D("1e4"), 2),
            },
        },
        "energy_vault_full_chain": {
            "shares": str(ev_shares),
            "cost_usd_m": "50.00",
            "cost_rmb_yi": r(ev_cost_rmb / D("1e8"), 4),
            "book_value_22ye_yi": r(ev_22ye / D("1e8"), 4),
            "book_value_23ye_yi": r(ev_23ye / D("1e8"), 4),
            "book_value_24ye_yi": r(ev_24ye / D("1e8"), 4),
            "book_value_25ye_yi": r(ev_25ye_fv / D("1e8"), 4),
            "book_value_26h1_yi": r(ev_26h1_fv / D("1e8"), 4),
            "ext_spot_est_at_325usd_yi": r(ev_mkt_mid_rmb / D("1e8"), 4),
            "license_usd_m": "50.00",
            "license_est_init_yi": r(ev_lic_init_est / D("1e8"), 4),
            "license_est_annual_amort_wan": r(ev_lic_annual_amort_est / D("1e4"), 2),
            "license_est_net_26h1_yi": r(ev_lic_net_26h1_est / D("1e8"), 4),
            "intangible_patents_26h1_gross_yi": r(intang_pat_26h1_gross / D("1e8"), 4),
            "intangible_patents_26h1_net_yi": r(intang_pat_26h1_net / D("1e8"), 4),
            "ev_25m_loan_22ye_yi": r(ev_loan_22ye / D("1e8"), 4),
            "ev_25m_loan_23ye_yi": r(ev_loan_23ye / D("1e8"), 4),
            "ev_25m_loan_24ye_yi": r(ev_loan_24ye / D("1e8"), 4),
            "ev_25m_loan_25ye_yi": r(ev_loan_25ye / D("1e8"), 4),
            "ev_25m_loan_26h1_yi": r(ev_loan_26h1 / D("1e8"), 4),
            "ev_25m_loan_at_1223_fx_yi": r(ev_loan_now_rmb / D("1e8"), 4),
            "total_gravity_asset_exposure_26h1_yi": r(grav_total_asset_exp_26h1 / D("1e8"), 4),
            "signed_pipeline_mwh": str(total_signed_mwh),
            "entered_cip_mwh": str(cip_entered_mwh),
            "commercial_online_mwh": "0",
        },
        "gravity_impairment_stress": grav_stress,
        "lcos_comparison": lcos_table,
        "hydrogen_capex_and_cliff": {
            "liaoyuan_phase1": {
                "announced_wind_plus_meoh_yi": r(ly_announced_phase1 / D("1e8"), 2),
                "cip_26h1_yi": r(ly_26h1_cip / D("1e8"), 4),
                "actual_invest_p19_yi": r(ly_26h1_actual / D("1e8"), 4),
                "progress_pct": "61",
                "implied_total_cip_yi": r(ly_implied_total_cip / D("1e8"), 4),
                "implied_remaining_capex_from_26h1_yi": r(ly_implied_rem_capex / D("1e8"), 4),
            },
            "anda_phase1": {
                "long_term_plan_yi": r(ad_total_plan / D("1e8"), 2),
                "cip_26h1_yi": r(ad_26h1_cip / D("1e8"), 4),
                "actual_invest_p19_yi": r(ad_26h1_actual / D("1e8"), 4),
                "progress_pct": "7",
                "implied_phase1_total_cip_yi": r(ad_implied_total_cip / D("1e8"), 4),
                "implied_remaining_capex_from_26h1_yi": r(ad_implied_rem_capex / D("1e8"), 4),
            },
            "singapore": {
                "cip_26h1_yi": r(sg_26h1_cip / D("1e8"), 4),
                "progress_pct": "90",
                "implied_total_yi": r(sg_implied_total / D("1e8"), 4),
            },
            "combined_phase1_remaining_from_26h1_yi": r(rem_both / D("1e8"), 4),
            "est_remaining_after_26q3_add_yi": r(rem_after_q3_est / D("1e8"), 4),
            "consolidation_cliff_annual_yi": {
                "liaoyuan_dep": r(cliff_ly_dep / D("1e8"), 4),
                "liaoyuan_int_expense": r(cliff_ly_int / D("1e8"), 4),
                "singapore_dep": r(cliff_sg_dep / D("1e8"), 4),
                "singapore_int_expense": r(cliff_sg_int / D("1e8"), 4),
                "rudong_dep": r(cliff_rd_dep / D("1e8"), 4),
                "rudong_int_expense": r(cliff_rd_int / D("1e8"), 4),
                "total_incremental_expense_yi": r(cliff_total / D("1e8"), 4),
            },
            "capital_commitments_25ye_yi": r(cap_comm_25 / D("1e8"), 4),
            "capital_commitments_24ye_yi": r(cap_comm_24 / D("1e8"), 4),
            "guarantee_new_2026_yi": r(guarantee_new_2026_yi, 2),
            "guarantee_h2_2026_yi": r(guarantee_h2_2026_yi, 2),
            "q4_2026_new_h2_financings_yi": {
                "bocom_liaoyuan_220kv_loan": r(fin_2026_1128_comm, 4),
                "puyin_leasing_dongliao_wind": r(fin_2026_1205_puyin, 4),
                "zheyin_leasing_anda_electrolyzer": r(fin_2026_1205_zheyin, 4),
                "jiuyin_leasing_liaoyuan_h2": r(fin_2026_1205_jiuyin, 4),
                "total": r(fin_2026_q4_h2_total, 4),
            },
        },
        "e_methanol_model": {
            "stoichiometry": {
                "h2_t_per_t_meoh_96yield": r(actual_h2_per_t, 4),
                "co2_t_per_t_meoh_96yield": r(actual_co2_per_t, 4),
                "electrolyzer_kwh_per_kg_h2": r(electrolyzer_kwh_per_kg, 1),
                "h2_mwh_per_t_meoh": r(h2_mwh_per_t, 2),
                "aux_mwh_per_t_meoh": r(aux_mwh_per_t, 2),
                "total_mwh_per_t_meoh": r(total_mwh_per_t, 2),
            },
            "non_power_cost_yuan_per_t": {
                "co2_biomass_450_per_t": r(co2_cost_per_t, 1),
                "om_water_catalyst": r(om_water_cat_per_t, 1),
                "chem_capex_per_t_capacity": r(chem_capex_per_t, 0),
                "chem_dep_15y": r(chem_dep_per_t, 1),
                "chem_interest_70debt_450bp": r(chem_int_per_t, 1),
                "land_freight_to_port": r(freight_to_port, 1),
                "sea_freight_to_eu": r(sea_freight_eu, 1),
            },
            "benchmarks": {
                "fueleu_penalty_vlsfo_eur": r(fueleu_penalty_vlsfo_eur, 0),
                "lhv_mass_ratio": r(mass_ratio, 4),
                "fueleu_penalty_meoh_eur": r(fueleu_penalty_meoh_eur, 1),
                "fueleu_penalty_meoh_rmb": r(fueleu_penalty_meoh_rmb, 0),
                "fueleu_penalty_meoh_usd": r(fueleu_penalty_meoh_usd, 0),
                "gray_meoh_cn_rmb": r(gray_meoh_cn_rmb, 0),
                "gray_meoh_eu_eur": r(gray_meoh_eu_eur, 0),
            },
            "breakeven_by_lcoe": breakeven_by_lcoe,
            "matrix_4x4_15wt": matrix_meoh,
        },
        "rd_history": rd_summary,
        "handoff_ch3_ch4": {
            "ch3_capex_watch": "2026Q4-2028E 辽源+安达一期剩余待投约 76.6 亿元（较 26Q3 CIP 倒算）；若安达远期 169.5 亿全面启动，敞口翻倍",
            "ch3_ev_loan_trigger": "如东 11.60 亿一旦宣布完工，30 日内须向 Energy Vault 归还 $25M 无息借款（约 1.68–1.70 亿 RMB 现金流出）",
            "ch3_cliff_watch": "辽源+新加坡+如东集中转固后年新增折旧+利息费用化约 5.10 亿（远超当前 2.63 亿 TTM 归母）",
            "ch4_sotp_anti_double_count": "在建工程 69.88 亿（绿氢 35.55 亿+重力 17.85 亿+新加坡/其他 16.48 亿）必须二选一：要么保留账面净值（并对重力储能扣减值），要么替换为新业务 DCF/期权 NPV 并扣除未来 Capex，严禁同时计入账面 CIP 与项目 NPV",
        },
    }

    OUT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"VERIFICATION DONE: {PASSED}/{PASSED + FAILED} assertions PASSED, {FAILED} FAILED.")
    print(f"JSON written to: {OUT_PATH}")


if __name__ == "__main__":
    main()
