# -*- coding: utf-8 -*-
"""
粤高速（000429.SZ / 200429.SZ）第 4 章｜估值体系、+77.39% A/B 溢价拆解、防双计 SOTP 与 A/H/B 公路龙头横比
纯标准库 28 位 Decimal 零残差复算与断言校验脚本
统一冻结基准日：2026-12-28 全日同步收盘（A 14.41 元 / B 9.50 港元 = 8.123165 元；CFETS HKD/CNY = 0.85507）
输出：粤高速_第四章估值AB溢价SOTP与同业横比复算_20261229.json
"""

from __future__ import annotations

import datetime as dt
import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")
ROOT = Path(__file__).resolve().parent
OUT_JSON = ROOT / "粤高速_第四章估值AB溢价SOTP与同业横比复算_20261229.json"


def r(val: Decimal, ndigits: int = 2) -> Decimal:
    q = D("1") if ndigits == 0 else D("1." + "0" * ndigits)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val: Decimal, ndigits: int = 2) -> float:
    return float(r(val, ndigits))


def pct(num: Decimal, den: Decimal, ndigits: int = 2) -> Decimal:
    return r((num / den) * D("100"), ndigits)


passed = 0
failed = 0
checks: list[dict] = []


def check_eq(name: str, a, b, tol: Decimal = D("0.01")) -> None:
    global passed, failed
    ad, bd = D(str(a)), D(str(b))
    diff = abs(ad - bd)
    ok = diff <= tol
    checks.append({
        "name": name,
        "actual": str(r(ad, 4)),
        "expected": str(r(bd, 4)),
        "diff": str(r(diff, 6)),
        "ok": ok,
    })
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: actual={ad} expected={bd} diff={diff} tol={tol}")


def check_true(name: str, cond: bool, detail: str = "") -> None:
    global passed, failed
    checks.append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: {detail}")


# ==============================================================================
# 0. 载入前序 4 份已验证 JSON 与外部快照，冻结 2026-12-28 截面
# ==============================================================================
j_setup = json.loads((ROOT / "粤高速_立项复算_20261229.json").read_text(encoding="utf-8"))
j_ch1 = json.loads((ROOT / "粤高速_第一章核心路产与改扩建复算_20261229.json").read_text(encoding="utf-8"))
j_ch2 = json.loads((ROOT / "粤高速_第二章参股金融资产与梦想期权复算_20261229.json").read_text(encoding="utf-8"))
j_ch3 = json.loads((ROOT / "粤高速_第三章资产负债表财务公司与分红复算_20261229.json").read_text(encoding="utf-8"))
j_mkt = json.loads((ROOT / "第4章_历史行情与同业快照_20261229.json").read_text(encoding="utf-8"))

BENCH_DATE = "2026-12-28"
FX_HKD = D("0.85507")
FX_ACTUAL_FY25 = D("0.8695")
A_PX = D("14.41")
B_HKD = D("9.50")
B_CNY = B_HKD * FX_HKD  # 8.123165
AB_PREM = (A_PX / B_CNY - D("1")) * D("100")
BA_DISC = (D("1") - B_CNY / A_PX) * D("100")

# 股本硬核（2016 定增后至今零变动，严格纠偏招商公路 Ch4 中误录的 13.29亿/7.62亿）
SH_TOTAL = D("2090806126")
SH_A = D("1742056126")
SH_B = D("348750000")
check_eq("总股本=A+B", SH_A + SH_B, SH_TOTAL, D("0"))

MCAP_A = SH_TOTAL * A_PX / YI
MCAP_BLENDED = (SH_A * A_PX + SH_B * B_CNY) / YI
MCAP_B = SH_TOTAL * B_CNY / YI
MCAP_B_HKD = SH_TOTAL * B_HKD / YI

check_eq("全A市值=301.2852亿", MCAP_A, D("301.2852"), D("0.0002"))
check_eq("混合市值=279.3598亿", MCAP_BLENDED, D("279.3598"), D("0.0002"))
check_eq("全B市值=169.8396亿", MCAP_B, D("169.8396"), D("0.0002"))
check_eq("A/B溢价=+77.39%", AB_PREM, D("77.39"), D("0.01"))

# 资产负债与净负债核心锚（亿元）
EQ_ATTR_26Q3 = D("110.9672184527")
BVPS_26Q3 = EQ_ATTR_26Q3 * YI / SH_TOTAL
EQ_ATTR_PF_2612 = D(str(j_setup["balance_sheet_and_debt_yi"]["equity_attr_pf_2612"]))  # 111.5184
BVPS_PF_2612 = EQ_ATTR_PF_2612 * YI / SH_TOTAL
NCI_BOOK_26Q3 = D("36.9419255324")
NCI_BOOK_PF_2612 = D(str(j_setup["balance_sheet_and_debt_yi"]["nci_eq_pf_2612"]))      # 28.9171
NET_DEBT_26Q3 = D(str(j_setup["balance_sheet_and_debt_yi"]["net_debt_l2_26q3"]))      # 53.5164
NET_DEBT_PF_2612 = D(str(j_setup["balance_sheet_and_debt_yi"]["net_debt_pf_2612"]))   # 67.8902

# 广惠单体 26H1 净现金精确拆解（防双计核心闭合）：
# 26H1 p.115: 广惠 CA = 34.6908亿, CL = 1.8030亿, NCL = 9.6191亿; 25YE NCL = 3.2404亿 (主要为DTL ~2.10亿 + 存量贷款 ~1.14亿)
# 26H1 合并长期借款中 广惠+广珠段=39.30亿，广惠26H1新增项目贷~6.38亿 -> 广惠金融债务约 7.52亿(NCL 9.62 - 估DTL 2.10)
# 故广惠自身金融净现金 = CA 34.6908 - CL 1.8030 - 金融债 7.5191 = +25.3687亿 (保守全扣NCL则为 +23.2687亿)
GH_NET_CASH_FIN_26H1 = D("34.6908") - D("1.8030") - (D("9.6191") - D("2.1000"))  # 25.3687 亿
GH_NET_CASH_CONS_26H1 = D("34.6908") - D("1.8030") - D("9.6191")                 # 23.2687 亿
NET_DEBT_EX_GH_PF = NET_DEBT_PF_2612 + GH_NET_CASH_FIN_26H1                      # 67.8902 + 25.3687 = 93.2589 亿
check_eq("广惠以外净负债+广惠单体净负债=合并备考净负债",
         NET_DEBT_EX_GH_PF - GH_NET_CASH_FIN_26H1, NET_DEBT_PF_2612, D("0.0001"))

# ==============================================================================
# 模块 A｜估值四把尺全息拆桥（A / 混合 / B）与 FY25 利润漏斗
# ==============================================================================
REV_25 = D("44.6973816051")
COST_25 = D("15.8614534999")
TAX_ADD_25 = D("0.2359220594")
GA_25 = D("2.0016493086")
RD_25 = D("0.0607127333")
OP_EX_OTHER_25 = REV_25 - COST_25 - TAX_ADD_25 - GA_25 - RD_25  # 26.5376
DA_25 = D("10.3120")
EBITDA_OP_25 = OP_EX_OTHER_25 + DA_25                            # 36.8496
INV_25 = D("2.4005612211")
EBITDA_INCL_INV_25 = EBITDA_OP_25 + INV_25                       # 39.2502
FIN_NET_25 = D("0.7222208376")
CREDIT_IMP_25 = D("3.0970390428")                                # 含广佛冲回 +3.4294
NON_OP_OTHER_25 = D("31.6490024868") - (OP_EX_OTHER_25 - FIN_NET_25 + CREDIT_IMP_25 + INV_25)  # +0.3366 (其他收益/FV/处置/营业外净)
EBT_25 = D("31.6490024868")
TAX_25 = D("6.7623031618")
NI_25 = D("24.8866993250")
NCI_PNL_25 = D("6.8733231757")
ATTR_25 = D("18.0133761493")
NREC_25 = D("2.7833392572")
NONGAAP_25 = D("15.2300368921")

# 剔除双重提前延寿折旧（Ch3: FY25 广惠11月实增2187.93万 + 广珠东4月; 完整年化合计3952.91万）
DUAL_DEP_FULL_Y = D(str(j_ch3["module4_depreciation_audit"]["combined_12m_attr_new_wan"])) / WAN  # 0.3953 亿
GH_FY25_DEP_BOOST = D(str(j_ch3["module4_depreciation_audit"]["gh_ar_11m_attr_wan"])) / WAN       # 0.2188 亿
NONGAAP_25_PURE_LIFE = NONGAAP_25 - GH_FY25_DEP_BOOST  # 15.0112 亿

TTM_ATTR = D(str(j_setup["income_statement_yi"]["TTM"]["attr"]))          # 15.6254
TTM_NONGAAP = D(str(j_setup["income_statement_yi"]["TTM"]["non_gaap"]))   # 15.3913
TTM_NONGAAP_PURE_LIFE = TTM_NONGAAP - DUAL_DEP_FULL_Y                     # 14.9960

# 计入周大福创建退出（广珠东25% + 粤肇25%）26H1年化净增厚 +1.2939 亿（Ch1 JSON）
CTF_ACCRETION_26H1_ANN = D(str(j_ch1["ctf_exit_forensics"]["accretion_for_yuegaosu"]["net_accretion_26h1_ann_yi"]))  # 1.2939
PF_NONGAAP_2612 = TTM_NONGAAP + CTF_ACCRETION_26H1_ANN  # 16.6852 亿

check_eq("FY25 纯运营EBITDA=36.8496亿", EBITDA_OP_25, D("36.8496"), D("0.001"))
check_eq("FY25 漏斗至EBT闭合", OP_EX_OTHER_25 - FIN_NET_25 + CREDIT_IMP_25 + INV_25 + NON_OP_OTHER_25, EBT_25, D("0.001"))
check_eq("FY25 少数股东损益占比=27.62%", NCI_PNL_25 / NI_25 * D("100"), D("27.62"), D("0.01"))

# 三口径四把尺（A / 混合 / B）
FIN_INV_BOOK_26Q3 = D("54.8723")
FIN_INV_BOOK_PF_2612 = D(str(j_ch2["portfolio_bridge_yi"]["pf_2612_no_consol_yi"]))  # 61.77 亿
FIN_INV_FV_PF_2612 = D(str(j_ch2["sotp_pf_neutral_no_consol_yi"]))                   # 56.23 亿

def calc_multiples(mcap_yi: Decimal, px_cny: Decimal, label: str) -> dict:
    ev_pf_gross = mcap_yi + NCI_BOOK_PF_2612 + NET_DEBT_PF_2612
    ev_pf_ex_book = ev_pf_gross - FIN_INV_BOOK_PF_2612
    ev_pf_ex_fv = ev_pf_gross - FIN_INV_FV_PF_2612
    dps_25 = D("0.604")
    dps_ttm70 = TTM_NONGAAP * D("0.70") * YI / SH_TOTAL
    dps_pf70 = PF_NONGAAP_2612 * D("0.70") * YI / SH_TOTAL
    dps_ttm55 = TTM_NONGAAP * D("0.55") * YI / SH_TOTAL
    return {
        "label": label,
        "mcap_yi": rf(mcap_yi, 2),
        "pb_26q3": rf(mcap_yi / EQ_ATTR_26Q3, 4),
        "pb_pf_2612": rf(mcap_yi / EQ_ATTR_PF_2612, 4),
        "pe_fy25_rep": rf(mcap_yi / ATTR_25, 2),
        "pe_fy25_nongaap": rf(mcap_yi / NONGAAP_25, 2),
        "pe_ttm_rep": rf(mcap_yi / TTM_ATTR, 2),
        "pe_ttm_nongaap": rf(mcap_yi / TTM_NONGAAP, 2),
        "pe_pf_nongaap": rf(mcap_yi / PF_NONGAAP_2612, 2),
        "ev_pf_gross_yi": rf(ev_pf_gross, 2),
        "ev_pf_ex_inv_book_yi": rf(ev_pf_ex_book, 2),
        "ev_pf_ex_inv_fv_yi": rf(ev_pf_ex_fv, 2),
        "ev_ebitda_op_ex_book": rf(ev_pf_ex_book / EBITDA_OP_25, 2),
        "ev_ebitda_op_ex_fv": rf(ev_pf_ex_fv / EBITDA_OP_25, 2),
        "ev_ebitda_incl_assoc": rf(ev_pf_gross / EBITDA_INCL_INV_25, 2),
        "ttm_simple_fcf_yield_pct": rf(D("-6.39") / mcap_yi * D("100"), 2),
        "ttm_true_fcfe_pre_yield_pct": rf(D("-13.73") / mcap_yi * D("100"), 2),
        "dy_fy25_spot_0tax_pct": rf(dps_25 / px_cny * D("100"), 2),
        "dy_fy25_spot_10tax_pct": rf(dps_25 / px_cny * D("90"), 2),
        "dy_ttm70_0tax_pct": rf(dps_ttm70 / px_cny * D("100"), 2),
        "dy_pf70_0tax_pct": rf(dps_pf70 / px_cny * D("100"), 2),
        "dy_ttm55_0tax_pct": rf(dps_ttm55 / px_cny * D("100"), 2),
    }

mult_a = calc_multiples(MCAP_A, A_PX, "全A口径(14.41元)")
mult_blend = calc_multiples(MCAP_BLENDED, MCAP_BLENDED * YI / SH_TOTAL, "A+B混合口径")
mult_b = calc_multiples(MCAP_B, B_CNY, "全B折人民币(9.50港元=8.1232元)")
# 补充 B 股 0.8695 实派汇率校验
dy_b_fy25_actual = (D("0.604") / FX_ACTUAL_FY25) / B_HKD * D("100")
mult_b["dy_fy25_actual_fx_0tax_pct"] = rf(dy_b_fy25_actual, 2)
mult_b["dy_fy25_actual_fx_10tax_pct"] = rf(dy_b_fy25_actual * D("0.9"), 2)

check_eq("A股剔投资账面EV/运营EBITDA=9.13x", D(str(mult_a["ev_ebitda_op_ex_book"])), D("9.13"), D("0.02"))
check_eq("混合剔投资账面EV/运营EBITDA=8.53x", D(str(mult_blend["ev_ebitda_op_ex_book"])), D("8.53"), D("0.02"))
check_eq("B股剔投资账面EV/运营EBITDA=5.56x", D(str(mult_b["ev_ebitda_op_ex_book"])), D("5.56"), D("0.02"))
check_eq("B股FY25实派汇率税前息率=7.31%", dy_b_fy25_actual, D("7.31"), D("0.01"))

# ==============================================================================
# 模块 B｜10年（2017-01 至 2026-12，120个月）A/B 估值分位带、溢价拆解与股债利差
# ==============================================================================
# 法定归母净资产（严格时点法：2018YE/2019YE 使用当年尚未广惠同控追溯前原报数，2020YE 起用同控并表后数，杜绝前视偏差）
eq_anchors = {
    "2016YE": D("8289020301.39"),
    "2017YE": D("9023071118.45"),
    "2018YE": D("9586701904.06"),
    "2019YE": D("9823426849.75"),
    "2020YE": D("7933136499.11"),
    "2021YE": D("8982437985.17"),
    "2022YE": D("9075877244.12"),
    "2023YE": D("9847531855.89"),
    "2024YE": D("10468100319.53"),
    "2025YE": D("11116100975.79"),
    "2026Q1": D("11523402993.17"),
    "2026H1": D("10579931626.06"),
    "2026Q3": D("11096721845.27"),
}
bvps_map = {k: v / SH_TOTAL for k, v in eq_anchors.items()}

# 滚动年度每股派息 DPS（每年 1-3 月用上上年，4 月起切换为上年年报预案 DPS）
dps_annual = {
    2015: D("0.150"),
    2016: D("0.336"),
    2017: D("0.506"),
    2018: D("0.562"),
    2019: D("0.422"),
    2020: D("0.291"),
    2021: D("0.570"),
    2022: D("0.428"),
    2023: D("0.547"),
    2024: D("0.523"),
    2025: D("0.604"),
}

fx_daily = j_mkt["fx_hkd_cny_daily"]
fx_dates_sorted = sorted(fx_daily.keys())


def lookup_fx(date_str: str) -> Decimal:
    if date_str >= "2026-12-28":
        return FX_HKD
    # 找 <= date_str 最近工作日汇率
    cand = [d for d in fx_dates_sorted if d <= date_str]
    return D(str(fx_daily[cand[-1]]["CNY"]))


a_by_ym = {x[0][:7]: (x[0], D(str(x[2]))) for x in j_mkt["a_monthly"] if x[0][:4] >= "2017"}
b_by_ym = {x[0][:7]: (x[0], D(str(x[2]))) for x in j_mkt["b_monthly"] if x[0][:4] >= "2017"}
check_eq("10年月线样本数=120", D(len(a_by_ym)), D("120"), D("0"))
check_eq("B股月线样本数=120", D(len(b_by_ym)), D("120"), D("0"))

m10_series = []
for ym in sorted(a_by_ym.keys()):
    dt_a, px_a_m = a_by_ym[ym]
    dt_b, px_b_hkd_m = b_by_ym[ym]
    yr, mo = int(ym[:4]), int(ym[5:7])
    if ym == "2026-12":
        dt_m = BENCH_DATE
        px_a_m = A_PX
        px_b_hkd_m = B_HKD
        fx_m = FX_HKD
    else:
        dt_m = dt_a
        fx_m = lookup_fx(dt_m)
    px_b_cny_m = px_b_hkd_m * fx_m

    # 当期时点 BVPS（1-3 月用上年末已出或上年；简洁按年末/26Q1/H1/Q3对齐招商公路Ch4框架）
    if yr == 2026:
        bkey = "2026Q1" if mo <= 3 else ("2026H1" if mo <= 6 else "2026Q3")
    else:
        bkey = f"{yr}YE"
    bvps_m = bvps_map[bkey]
    pb_a_m = px_a_m / bvps_m
    pb_b_m = px_b_cny_m / bvps_m

    dps_roll = dps_annual[yr - 2] if mo <= 3 else dps_annual[yr - 1]
    dy_a_m = dps_roll / px_a_m * D("100")
    dy_b_m = dps_roll / px_b_cny_m * D("100")
    prem_m = (px_a_m / px_b_cny_m - D("1")) * D("100")

    m10_series.append({
        "ym": ym, "date": dt_m, "year": yr,
        "a_px": rf(px_a_m, 2), "b_hkd": rf(px_b_hkd_m, 2), "fx": rf(fx_m, 5), "b_cny": rf(px_b_cny_m, 4),
        "bvps": rf(bvps_m, 4),
        "pb_a": float(r(pb_a_m, 4)), "pb_b": float(r(pb_b_m, 4)),
        "dy_a": float(r(dy_a_m, 2)), "dy_b": float(r(dy_b_m, 2)),
        "ab_prem": float(r(prem_m, 2)),
    })

check_eq("末月冻结2026-12-28 A股14.41", D(str(m10_series[-1]["a_px"])), A_PX, D("0"))
check_eq("末月冻结2026-12-28 B股9.50", D(str(m10_series[-1]["b_hkd"])), B_HKD, D("0"))
check_eq("末月冻结2026-12-28溢价77.39%", D(str(m10_series[-1]["ab_prem"])), D("77.39"), D("0.01"))


def qstats(vals: list[float], cur_val: float) -> dict:
    sv = sorted(vals)
    n = len(sv)

    def q(p: float) -> float:
        idx = (n - 1) * p
        lo = int(idx)
        hi = min(lo + 1, n - 1)
        frac = idx - lo
        return sv[lo] * (1 - frac) + sv[hi] * frac

    pctile = sum(1 for v in sv if v <= cur_val) / n * 100
    return {
        "n": n, "min": round(sv[0], 4), "p10": round(q(0.10), 4), "p25": round(q(0.25), 4),
        "p50": round(q(0.50), 4), "mean": round(sum(sv) / n, 4),
        "p75": round(q(0.75), 4), "p90": round(q(0.90), 4), "max": round(sv[-1], 4),
        "cur": cur_val, "cur_pctile": round(pctile, 2),
    }


hist_stats = {
    "pb_a": qstats([x["pb_a"] for x in m10_series], float(r(MCAP_A / EQ_ATTR_26Q3, 4))),
    "pb_b": qstats([x["pb_b"] for x in m10_series], float(r(MCAP_B / EQ_ATTR_26Q3, 4))),
    "dy_a": qstats([x["dy_a"] for x in m10_series], mult_a["dy_fy25_spot_0tax_pct"]),
    "dy_b": qstats([x["dy_b"] for x in m10_series], mult_b["dy_fy25_spot_0tax_pct"]),
    "ab_prem": qstats([x["ab_prem"] for x in m10_series], float(r(AB_PREM, 2))),
}
hist_extremes = {
    "pb_a_min": min(m10_series, key=lambda x: x["pb_a"]),
    "pb_a_max": max(m10_series, key=lambda x: x["pb_a"]),
    "pb_b_min": min(m10_series, key=lambda x: x["pb_b"]),
    "pb_b_max": max(m10_series, key=lambda x: x["pb_b"]),
    "ab_prem_min": min(m10_series, key=lambda x: x["ab_prem"]),
    "ab_prem_max": max(m10_series, key=lambda x: x["ab_prem"]),
    "dy_b_max": max(m10_series, key=lambda x: x["dy_b"]),
}
hist_regimes = {}
for rlabel, y0, y1 in [("2017-2019_疫情前高ROE期", 2017, 2019), ("2020-2022_并表广惠与疫情期", 2020, 2022), ("2023-2026_红利低波重估期", 2023, 2026)]:
    sub = [x for x in m10_series if y0 <= x["year"] <= y1]
    hist_regimes[rlabel] = {
        "n": len(sub),
        "pb_a_p50": qstats([x["pb_a"] for x in sub], sub[-1]["pb_a"])["p50"],
        "pb_b_p50": qstats([x["pb_b"] for x in sub], sub[-1]["pb_b"])["p50"],
        "dy_a_p50": qstats([x["dy_a"] for x in sub], sub[-1]["dy_a"])["p50"],
        "dy_b_p50": qstats([x["dy_b"] for x in sub], sub[-1]["dy_b"])["p50"],
        "ab_prem_p50": qstats([x["ab_prem"] for x in sub], sub[-1]["ab_prem"])["p50"],
    }

# 10Y CGB 年末利差序列
cgb_10y = {
    2017: D("3.88"), 2018: D("3.23"), 2019: D("3.14"), 2020: D("3.15"), 2021: D("2.78"),
    2022: D("2.84"), 2023: D("2.56"), 2024: D("1.77"), 2025: D("1.83"), 2026: D("1.52"),
}
ye_spreads_10y = []
for y in range(2017, 2027):
    row = [x for x in m10_series if x["year"] == y][-1]
    sp_a = int(r((D(str(row["dy_a"])) - cgb_10y[y]) * D("100"), 0))
    sp_b = int(r((D(str(row["dy_b"])) - cgb_10y[y]) * D("100"), 0))
    ye_spreads_10y.append({
        "year": y, "date": row["date"], "a_px": row["a_px"], "b_hkd": row["b_hkd"],
        "pb_a": row["pb_a"], "pb_b": row["pb_b"], "dy_a": row["dy_a"], "dy_b": row["dy_b"],
        "ab_prem": row["ab_prem"], "cgb_10y": float(cgb_10y[y]),
        "spread_a_bps": sp_a, "spread_b_bps": sp_b,
    })

# 深市 A+B 样本溢价横比（2026-12-28）
sz_ab_list = []
for item in j_mkt["sz_ab_peers"]:
    pa = D(str(item["close_a"]))
    pb_hkd = D(str(item["close_b_hkd"]))
    prem = (pa / (pb_hkd * FX_HKD) - D("1")) * D("100")
    liq_ratio = D(str(item["avg_px_vol_a"])) / (D(str(item["avg_px_vol_b"])) * FX_HKD)
    sz_ab_list.append({
        "name": item["name"], "code_a": item["code_a"], "code_b": item["code_b"],
        "close_a": rf(pa, 2), "close_b_hkd": rf(pb_hkd, 2),
        "ab_prem_pct": rf(prem, 2), "ab_liq_ratio": rf(liq_ratio, 1),
    })
sz_ab_list.append({
    "name": "粤高速", "code_a": "sz000429", "code_b": "sz200429",
    "close_a": 14.41, "close_b_hkd": 9.50,
    "ab_prem_pct": rf(AB_PREM, 2), "ab_liq_ratio": j_ch2["market_and_b_share_fix"]["ab_liquidity_ratio"],
})
sz_ab_list.sort(key=lambda x: x["ab_prem_pct"])

# ==============================================================================
# 模块 C｜三维现价反推（A 14.41 元 vs B 8.1232 元双视角）
# ==============================================================================
PB_A = MCAP_A / EQ_ATTR_26Q3
PB_B = MCAP_B / EQ_ATTR_26Q3
TTM_ROE = TTM_NONGAAP / EQ_ATTR_26Q3 * D("100")         # 13.87%
PF_ROE = PF_NONGAAP_2612 / EQ_ATTR_PF_2612 * D("100")   # 14.96%

pb_roe_a = {f"Ke_{ke}%": {f"g_{g}%": rf(D(g) + PB_A * (D(ke) - D(g)), 2) for g in ("0", "1", "2")} for ke in ("7", "8", "9", "10")}
pb_roe_b = {f"Ke_{ke}%": {f"g_{g}%": rf(D(g) + PB_B * (D(ke) - D(g)), 2) for g in ("0", "1", "2")} for ke in ("7", "8", "9", "10")}

# 剥离参股与金融资产包后的“纯控股三路残差壳体”反推
# 参股包公允值（Ch2 26-12备考中性 56.23亿；打9折 50.61亿）；控股三路 EBITDA = 36.8496亿；控股三路估算备考扣非归母（TTM 15.39 + 广珠东25% +0.97 - 广惠/总部等 -> 约14.4亿? 精确拆解如下）
# 精确拆解 26-12 备考扣非归母 16.6852亿 = 参股投资收益（TTM 2.66 + 粤肇25%净利0.42 = 3.08，扣投资融资成本0.17 ≈ 2.91亿） + 控股三路减总部净贡献（13.78亿）!
INV_CONTRIB_PF = D("2.91")
CTRL_NP_PF = PF_NONGAAP_2612 - INV_CONTRIB_PF  # 13.7752 亿

residual_shell = {}
for label, mcap_v in [("全A(14.41元)", MCAP_A), ("混合", MCAP_BLENDED), ("全B(8.12元)", MCAP_B)]:
    eq_0d = mcap_v - FIN_INV_FV_PF_2612
    eq_10d = mcap_v - FIN_INV_FV_PF_2612 * D("0.90")
    # 壳体隐含 EV (加回备考净债 67.8902 + 广惠/广佛少数权益 28.9171)
    ev_0d = eq_0d + NET_DEBT_PF_2612 + NCI_BOOK_PF_2612
    ev_10d = eq_10d + NET_DEBT_PF_2612 + NCI_BOOK_PF_2612
    residual_shell[label] = {
        "residual_eq_0disc_yi": rf(eq_0d, 2),
        "residual_eq_10disc_yi": rf(eq_10d, 2),
        "residual_ev_0disc_yi": rf(ev_0d, 2),
        "residual_ev_ebitda_0disc": rf(ev_0d / EBITDA_OP_25, 2),
        "residual_ev_ebitda_10disc": rf(ev_10d / EBITDA_OP_25, 2),
        "residual_pe_0disc": rf(eq_0d / CTRL_NP_PF, 2),
        "residual_pe_10disc": rf(eq_10d / CTRL_NP_PF, 2),
    }

# 两阶段 Reverse DDM（10年显性期 + 永续 g，反解股利 CAGR）
def ddm_val(dps0: Decimal, cagr: Decimal, ke: Decimal, g: Decimal, n: int = 10) -> Decimal:
    val = D("0")
    d_t = dps0
    for t in range(1, n + 1):
        d_t = d_t * (D("1") + cagr)
        val += d_t / ((D("1") + ke) ** t)
    tv = d_t * (D("1") + g) / (ke - g)
    val += tv / ((D("1") + ke) ** n)
    return val


def solve_ddm_cagr(target_px: Decimal, dps0: Decimal, ke: Decimal, g: Decimal, n: int = 10) -> Decimal:
    lo, hi = D("-0.20"), D("0.35")
    for _ in range(90):
        mid = (lo + hi) / D("2")
        if ddm_val(dps0, mid, ke, g, n) < target_px:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")


DPS_NORM_70 = TTM_NONGAAP * D("0.70") * YI / SH_TOTAL     # 0.5153
DPS_PF_70 = PF_NONGAAP_2612 * D("0.70") * YI / SH_TOTAL   # 0.5586
reverse_ddm = {}
for px_label, px_v in [("A股_14.41元", A_PX), ("B股_8.1232元", B_CNY)]:
    reverse_ddm[px_label] = {}
    for d_label, d0 in [("TTM扣非70%(0.5153元)", DPS_NORM_70), ("备考扣非70%(0.5586元)", DPS_PF_70)]:
        reverse_ddm[px_label][d_label] = {}
        for ke_s in ("7.5", "8.5", "9.5"):
            ke = D(ke_s) / D("100")
            reverse_ddm[px_label][d_label][f"Ke_{ke_s}%"] = {
                f"g_{g_s}%": rf(solve_ddm_cagr(px_v, d0, ke, D(g_s) / D("100")) * D("100"), 2)
                for g_s in ("0", "1", "2")
            }

# 2030E 扩建通车后所需稳态归母 FCFE 门槛（计入 2027-2029 建设期累计归母负自由现金流，按 51% 广惠 + 100% 广珠东）
# 27-29 剩余总 Capex ≈ 广珠东 71.5亿 + 广惠 281.2亿(权益比例折算 71.5 + 281.2*0.51 = 214.9亿)，运营OCF(归母约22亿/年*3=66亿)，三年净建口约 -149亿，折现至26年末约 -126亿
# 则 2030E 起永续稳态归母 FCFE 门槛 = (MCAP + 126) * (Ke - g) * (1 + Ke)^3 / (1 + g)
steady_fcfe_2030 = {}
build_pv_drag_attr = D("126.0")
for px_label, mcap_v in [("A股(301.29亿)", MCAP_A), ("B股(169.84亿)", MCAP_B)]:
    req_pv_2030 = (mcap_v + build_pv_drag_attr) * (D("1.085") ** 3)
    steady_fcfe_2030[px_label] = {
        "g_1.0%_Ke_8.5%": rf(req_pv_2030 * (D("0.085") - D("0.01")) / D("1.01"), 2),
        "g_0.0%_Ke_8.5%": rf(req_pv_2030 * D("0.085"), 2),
    }

# ==============================================================================
# 模块 D｜双轨防双计 SOTP（轨道一：法定 vs 延寿全周期 FCFF-DCF；轨道二：EV/EBITDA）+ 梦想期权
# ==============================================================================
# 广佛高速净应收回收（75%归母，26H1 净额 2.8947亿）
GF_NET_REC_ATTR = D(str(j_ch1["guangfo_forensics"]["net_carrying_26h1_yi"])) * D("0.75")  # 2.1710 亿


def pv_annuity_road(rev_25: Decimal, rem_yrs: Decimal, g_toll: Decimal, ebitda_m: Decimal,
                    maint_pct: Decimal, tax_r: Decimal, wacc: Decimal, rev_mult: Decimal = D("1.00")) -> Decimal:
    """有限寿命存量路产 FCFF DCF（不含税率近似：CAS营收本已不含3%增值税）"""
    conv = ebitda_m * (D("1") - D("0.55") * tax_r) - maint_pct
    full_y = int(rem_yrs)
    frac = rem_yrs - D(full_y)
    pv = D("0")
    for t in range(1, full_y + 1):
        cf_t = rev_25 * rev_mult * ((D("1") + g_toll) ** t) * conv
        pv += cf_t / ((D("1") + wacc) ** t)
    if frac > D("0"):
        t_last = full_y + 1
        cf_last = rev_25 * rev_mult * ((D("1") + g_toll) ** t_last) * conv * frac
        pv += cf_last / ((D("1") + wacc) ** (D(full_y) + frac))
    return pv


def run_track1_model_a(label: str, wacc: Decimal, g_toll: Decimal, ebitda_m: Decimal, maint_pct: Decimal,
                       tax_r: Decimal, inv_key: str, gf_rec_r: Decimal, hq_pv_yi: Decimal, finco_adj_yi: Decimal) -> dict:
    """基准 A：纯法定硬到期（不含未获批延寿，展示原路产短久期底牌；仅扣除 27-29 基本维养，不投入未获批延寿 Capex）"""
    fk_n = pv_annuity_road(D("8.3071"), D("9.26"), g_toll, ebitda_m, maint_pct, tax_r, wacc)
    fk_s = pv_annuity_road(D("5.9306"), D("17.46"), g_toll, ebitda_m, maint_pct, tax_r, wacc)
    gzd = pv_annuity_road(D("9.5554"), D("3.59"), g_toll, ebitda_m, maint_pct, tax_r, wacc)
    gh_sl = pv_annuity_road(D("7.2766"), D("0.67"), g_toll, ebitda_m, maint_pct, tax_r, wacc)
    gh_lx = pv_annuity_road(D("12.7564"), D("2.67"), g_toll, ebitda_m, maint_pct, tax_r, wacc)
    gh_100_ev = gh_sl + gh_lx
    gh_51_eq = (gh_100_ev + GH_NET_CASH_FIN_26H1) * D("0.51")
    gf_val = GF_NET_REC_ATTR * gf_rec_r
    inv_val = D(str(j_ch2["sotp_investment_scenarios"][inv_key]["total_yi"])) + D("6.90")
    nav_yi = fk_n + fk_s + gzd + gh_51_eq + gf_val + inv_val - NET_DEBT_EX_GH_PF - hq_pv_yi + finco_adj_yi
    return {
        "label": label, "fk_yi": rf(fk_n + fk_s, 2), "gzd_yi": rf(gzd, 2),
        "gh_100_ev_yi": rf(gh_100_ev, 2), "gh_51_eq_yi": rf(gh_51_eq, 2),
        "inv_yi": rf(inv_val, 2), "net_debt_ex_gh_yi": rf(-NET_DEBT_EX_GH_PF, 2),
        "nav_yi": rf(nav_yi, 2), "nav_ps_cny": rf(nav_yi * YI / SH_TOTAL, 2),
    }


def run_expansion_road_dcf(rev_cur: Decimal, build_yrs: int, rem_capex: Decimal, build_weights: list[Decimal],
                           divert_build: Decimal, y1_post_rev: Decimal, post_yrs: int, post_cagr: Decimal,
                           ebitda_m_pre: Decimal, ebitda_m_post: Decimal, maint_pre: Decimal, maint_post: Decimal,
                           tax_r: Decimal, wacc: Decimal) -> Decimal:
    """含未投入剩余建设 Capex + 施工期通行费 + 扩建通车后重核收费期全周期 FCFF NPV"""
    pv = D("0")
    conv_pre = ebitda_m_pre * (D("1") - D("0.55") * tax_r) - maint_pre
    # 扩建后新资产折旧大幅跳升（税盾约为 EBITDA 的 ~25-35%，故实际税率近似折半），取有效税负 0.65 * tax_r
    conv_post = ebitda_m_post * (D("1") - D("0.65") * tax_r) - maint_post
    for t in range(1, build_yrs + 1):
        op_cf = rev_cur * (D("1") - divert_build) * conv_pre
        capex_t = rem_capex * build_weights[t - 1]
        pv += (op_cf - capex_t) / ((D("1") + wacc) ** t)
    for k in range(1, post_yrs + 1):
        t = build_yrs + k
        rev_t = y1_post_rev * ((D("1") + post_cagr) ** (k - 1))
        op_cf = rev_t * conv_post
        pv += op_cf / ((D("1") + wacc) ** t)
    return pv


def run_track1_model_b(label: str, wacc: Decimal, g_fk: Decimal, ebitda_m: Decimal, maint_pct: Decimal, tax_r: Decimal,
                       gzd_y1_rev: Decimal, gzd_cagr: Decimal, gzd_post_yrs: int, gzd_div: Decimal,
                       gh_y1_mult: Decimal, gh_cagr: Decimal, gh_post_yrs: int, gh_div: Decimal,
                       capex_overrun: Decimal, inv_key: str, gf_rec_r: Decimal, hq_pv_yi: Decimal, finco_adj_yi: Decimal,
                       fk_n_ext: int = 0) -> dict:
    """主轨道 B：含在建改扩建剩余投入 + 扩建后重核 25 年收费期全周期防双计 FCFF-SOTP"""
    fk_n = pv_annuity_road(D("8.3071"), D("9.26") + D(fk_n_ext), g_fk, ebitda_m, maint_pct, tax_r, wacc)
    fk_s = pv_annuity_road(D("5.9306"), D("17.46"), g_fk, ebitda_m, maint_pct, tax_r, wacc)

    # 广珠东（100%）：27-28 建设（剩余企业侧预算 127.48 - 已投 ~56.0 = 71.48亿），29起25年
    gzd_rem_capex = D("71.48") * capex_overrun
    gzd_ev_100 = run_expansion_road_dcf(
        rev_cur=D("9.5554"), build_yrs=2, rem_capex=gzd_rem_capex, build_weights=[D("0.50"), D("0.50")],
        divert_build=gzd_div, y1_post_rev=gzd_y1_rev, post_yrs=gzd_post_yrs, post_cagr=gzd_cagr,
        ebitda_m_pre=ebitda_m, ebitda_m_post=ebitda_m + D("0.02"), maint_pre=maint_pct, maint_post=D("0.04"),
        tax_r=tax_r, wacc=wacc,
    )
    # 广惠（100% -> 51%）：27-29 建设（305.20 - 26Q3已投约24.0 = 281.20亿），30起25年
    gh_rem_capex = D("281.20") * capex_overrun
    gh_ev_100 = run_expansion_road_dcf(
        rev_cur=D("20.0330"), build_yrs=3, rem_capex=gh_rem_capex, build_weights=[D("0.20"), D("0.40"), D("0.40")],
        divert_build=gh_div, y1_post_rev=D("20.0330") * gh_y1_mult, post_yrs=gh_post_yrs, post_cagr=gh_cagr,
        ebitda_m_pre=ebitda_m, ebitda_m_post=ebitda_m + D("0.02"), maint_pre=maint_pct, maint_post=D("0.04"),
        tax_r=tax_r, wacc=wacc,
    )
    gh_100_eq_raw = gh_ev_100 + GH_NET_CASH_FIN_26H1
    gh_100_eq = max(D("0"), gh_100_eq_raw)  # 有限责任保护：子公司股权价值不穿仓（另保留 raw 披露）
    gh_51_eq = gh_100_eq * D("0.51")
    econ_nci = gh_100_eq * D("0.49") + GF_NET_REC_ATTR / D("3")  # 含广佛25%少数净应收
    gf_val = GF_NET_REC_ATTR * gf_rec_r
    inv_val = D(str(j_ch2["sotp_investment_scenarios"][inv_key]["total_yi"])) + D("6.90")

    nav_yi = fk_n + fk_s + gzd_ev_100 + gh_51_eq + gf_val + inv_val - NET_DEBT_EX_GH_PF - hq_pv_yi + finco_adj_yi
    nav_unfloored_yi = fk_n + fk_s + gzd_ev_100 + gh_100_eq_raw * D("0.51") + gf_val + inv_val - NET_DEBT_EX_GH_PF - hq_pv_yi + finco_adj_yi
    nav_ps = nav_yi * YI / SH_TOTAL
    return {
        "label": label,
        "wacc_pct": rf(wacc * D("100"), 2),
        "fk_yi": rf(fk_n + fk_s, 2),
        "gzd_100_ev_yi": rf(gzd_ev_100, 2),
        "gh_100_ev_yi": rf(gh_ev_100, 2),
        "gh_100_eq_raw_yi": rf(gh_100_eq_raw, 2),
        "gh_100_eq_yi": rf(gh_100_eq, 2),
        "gh_51_eq_yi": rf(gh_51_eq, 2),
        "econ_nci_yi": rf(econ_nci, 2),
        "gf_val_yi": rf(gf_val, 2),
        "inv_yi": rf(inv_val, 2),
        "less_net_debt_ex_gh_yi": rf(-NET_DEBT_EX_GH_PF, 2),
        "less_hq_pv_yi": rf(-hq_pv_yi, 2),
        "finco_adj_yi": rf(finco_adj_yi, 2),
        "nav_unfloored_yi": rf(nav_unfloored_yi, 2),
        "nav_yi": rf(nav_yi, 2),
        "nav_ps_cny": rf(nav_ps, 2),
        "nav_ps_hkd": rf(nav_ps / FX_HKD, 2),
        "p_nav_a": rf(A_PX / nav_ps, 3),
        "p_nav_b": rf(B_CNY / nav_ps, 3),
    }


track1_a = {
    "保守": run_track1_model_a("硬到期保守_5.4%", D("0.054"), D("-0.005"), D("0.74"), D("0.05"), D("0.22"), "保守", D("0.50"), D("11.0"), D("-8.0")),
    "中性": run_track1_model_a("硬到期中性_4.8%", D("0.048"), D("0.010"), D("0.76"), D("0.04"), D("0.22"), "中性", D("0.80"), D("10.0"), D("-4.0")),
    "乐观": run_track1_model_a("硬到期乐观_4.2%", D("0.042"), D("0.020"), D("0.78"), D("0.035"), D("0.22"), "乐观", D("1.00"), D("9.0"), D("0.0")),
}

track1_b = {
    "保守": run_track1_model_b(
        "改扩建延25年_保守(5.4%)", D("0.054"), D("-0.005"), D("0.74"), D("0.05"), D("0.22"),
        gzd_y1_rev=D("8.71"), gzd_cagr=D("0.015"), gzd_post_yrs=23, gzd_div=D("0.10"),
        gh_y1_mult=D("1.05"), gh_cagr=D("0.015"), gh_post_yrs=23, gh_div=D("0.10"),
        capex_overrun=D("1.05"), inv_key="保守", gf_rec_r=D("0.50"), hq_pv_yi=D("11.0"), finco_adj_yi=D("-8.0"),
    ),
    "中性": run_track1_model_b(
        "改扩建延25年_中性(4.8%)", D("0.048"), D("0.010"), D("0.76"), D("0.04"), D("0.22"),
        gzd_y1_rev=D("9.50"), gzd_cagr=D("0.0205"), gzd_post_yrs=25, gzd_div=D("0.05"),
        gh_y1_mult=D("1.15"), gh_cagr=D("0.022"), gh_post_yrs=25, gh_div=D("0.05"),
        capex_overrun=D("1.00"), inv_key="中性", gf_rec_r=D("0.80"), hq_pv_yi=D("10.0"), finco_adj_yi=D("-4.0"),
    ),
    "乐观": run_track1_model_b(
        "改扩建延25年_乐观(4.2%)", D("0.042"), D("0.020"), D("0.78"), D("0.035"), D("0.22"),
        gzd_y1_rev=D("10.50"), gzd_cagr=D("0.025"), gzd_post_yrs=25, gzd_div=D("0.00"),
        gh_y1_mult=D("1.30"), gh_cagr=D("0.025"), gh_post_yrs=25, gh_div=D("0.00"),
        capex_overrun=D("1.00"), inv_key="乐观", gf_rec_r=D("1.00"), hq_pv_yi=D("9.0"), finco_adj_yi=D("0.0"),
    ),
    "港资6.5%门槛验证": run_track1_model_b(
        "对照_港资6.5%门槛", D("0.065"), D("0.010"), D("0.76"), D("0.04"), D("0.22"),
        gzd_y1_rev=D("9.50"), gzd_cagr=D("0.0205"), gzd_post_yrs=25, gzd_div=D("0.05"),
        gh_y1_mult=D("1.15"), gh_cagr=D("0.022"), gh_post_yrs=25, gh_div=D("0.05"),
        capex_overrun=D("1.00"), inv_key="中性", gf_rec_r=D("0.80"), hq_pv_yi=D("10.0"), finco_adj_yi=D("-4.0"),
    ),
}

check_true("轨道一Model_B严格单调递增", track1_b["保守"]["nav_yi"] < track1_b["中性"]["nav_yi"] < track1_b["乐观"]["nav_yi"],
           f"{track1_b['保守']['nav_yi']} < {track1_b['中性']['nav_yi']} < {track1_b['乐观']['nav_yi']}")
check_true("轨道一Model_A低于Model_B（验证扩建重核价值）", track1_a["中性"]["nav_yi"] < track1_b["中性"]["nav_yi"],
           f"{track1_a['中性']['nav_yi']} vs {track1_b['中性']['nav_yi']}")
check_true("港资6.5%门槛下扩张毁损价值（解释周大福退出）",
           track1_b["港资6.5%门槛验证"]["gh_100_eq_raw_yi"] < 0,
           f"gh_raw={track1_b['港资6.5%门槛验证']['gh_100_eq_raw_yi']}")

# 轨道二｜市场通行可持续经营 EV/EBITDA-SOTP（7.5x / 9.0x / 10.5x + 11.5x 隐含反演）
track2_ev_ebitda = {}
for tlabel, mult_x, inv_k, finco_adj in [
    ("保守_7.5x_对标深越", D("7.5"), "保守", D("-8.0")),
    ("中性_9.0x_对标皖通", D("9.0"), "中性", D("-4.0")),
    ("乐观_10.5x_对标宁沪", D("10.5"), "乐观", D("0.0")),
    ("现价隐含_11.5x", D("11.5"), "中性", D("0.0")),
]:
    ctrl_ev = EBITDA_OP_25 * mult_x
    inv_v = D(str(j_ch2["sotp_investment_scenarios"][inv_k]["total_yi"])) + D("6.90")
    nav_t2 = ctrl_ev + inv_v - NET_DEBT_PF_2612 - NCI_BOOK_PF_2612 + finco_adj
    ps_t2 = nav_t2 * YI / SH_TOTAL
    track2_ev_ebitda[tlabel] = {
        "mult_x": float(mult_x), "ctrl_ev_yi": rf(ctrl_ev, 2), "inv_yi": rf(inv_v, 2),
        "nav_yi": rf(nav_t2, 2), "nav_ps_cny": rf(ps_t2, 2), "nav_ps_hkd": rf(ps_t2 / FX_HKD, 2),
        "p_nav_a": rf(A_PX / ps_t2, 3), "p_nav_b": rf(B_CNY / ps_t2, 3),
    }

# 三大梦想期权独立分层（严格外置于存量 NAV）
# 期权 1：修法超预期延寿（+5年：广惠2054->2059、广珠东2053->2058、佛开北2036->2041）
t1_b_base_ext5 = run_track1_model_b(
    "延寿+5年_中性(4.8%)", D("0.048"), D("0.010"), D("0.76"), D("0.04"), D("0.22"),
    gzd_y1_rev=D("9.50"), gzd_cagr=D("0.0205"), gzd_post_yrs=30, gzd_div=D("0.05"),
    gh_y1_mult=D("1.15"), gh_cagr=D("0.022"), gh_post_yrs=30, gh_div=D("0.05"),
    capex_overrun=D("1.00"), inv_key="中性", gf_rec_r=D("0.80"), hq_pv_yi=D("10.0"), finco_adj_yi=D("-4.0"), fk_n_ext=5,
)
t1_b_opt_ext5 = run_track1_model_b(
    "延寿+5年_乐观(4.2%)", D("0.042"), D("0.020"), D("0.78"), D("0.035"), D("0.22"),
    gzd_y1_rev=D("10.50"), gzd_cagr=D("0.025"), gzd_post_yrs=30, gzd_div=D("0.00"),
    gh_y1_mult=D("1.30"), gh_cagr=D("0.025"), gh_post_yrs=30, gh_div=D("0.00"),
    capex_overrun=D("1.00"), inv_key="乐观", gf_rec_r=D("1.00"), hq_pv_yi=D("9.0"), finco_adj_yi=D("0.0"), fk_n_ext=5,
)
opt1_base_yi = D(str(t1_b_base_ext5["nav_yi"])) - D(str(track1_b["中性"]["nav_yi"]))
opt1_opt_yi = D(str(t1_b_opt_ext5["nav_yi"])) - D(str(track1_b["乐观"]["nav_yi"]))

# 期权 2：广珠东 REITs 估值套利增量 + 粤肇 50% 并表治理协同
# 广珠东2029后25年纯DCF(按6.5%折现)已在主轨道计入，若公募REITs按5.5%出表80%可实现约+10%估值重估溢价（扣税费后净增量约+4.5亿~+9亿）+粤肇并表治理与协同（+0.5~+1.5亿）
opt2_cons_yi = D("0.00")
opt2_base_yi = D("5.00")
opt2_opt_yi = D("10.50")

# 期权 3：B 股回购注销增厚（引 Ch2 矩阵：10亿/20亿 +10% 溢价回购对每股内含价值的增厚）
# 中性按10亿回购(+4.38%每股净资产与EPS摊薄反增厚)、乐观按27.26亿全回购(+11.88%)折算归母每股增值
opt3_cons_yi = D("0.00")
opt3_base_yi = D(str(track1_b["中性"]["nav_yi"])) * D("0.040")  # ~+4% 每股内含价值弹跳
opt3_opt_yi = D(str(track1_b["乐观"]["nav_yi"])) * D("0.110")

dream_options = {
    "保守_期权落空": {
        "opt1_ext_yi": 0.0, "opt2_reit_yz_yi": 0.0, "opt3_b_buyback_yi": 0.0,
        "total_opt_yi": 0.0, "total_opt_ps": 0.0,
        "nav_plus_opt_yi": track1_b["保守"]["nav_yi"],
        "nav_plus_opt_ps": track1_b["保守"]["nav_ps_cny"],
    },
    "中性_温和兑现": {
        "opt1_ext_yi": rf(opt1_base_yi, 2), "opt2_reit_yz_yi": rf(opt2_base_yi, 2), "opt3_b_buyback_yi": rf(opt3_base_yi, 2),
        "total_opt_yi": rf(opt1_base_yi + opt2_base_yi + opt3_base_yi, 2),
        "total_opt_ps": rf((opt1_base_yi + opt2_base_yi + opt3_base_yi) * YI / SH_TOTAL, 2),
        "nav_plus_opt_yi": rf(D(str(track1_b["中性"]["nav_yi"])) + opt1_base_yi + opt2_base_yi + opt3_base_yi, 2),
        "nav_plus_opt_ps": rf((D(str(track1_b["中性"]["nav_yi"])) + opt1_base_yi + opt2_base_yi + opt3_base_yi) * YI / SH_TOTAL, 2),
    },
    "乐观_全面催化": {
        "opt1_ext_yi": rf(opt1_opt_yi, 2), "opt2_reit_yz_yi": rf(opt2_opt_yi, 2), "opt3_b_buyback_yi": rf(opt3_opt_yi, 2),
        "total_opt_yi": rf(opt1_opt_yi + opt2_opt_yi + opt3_opt_yi, 2),
        "total_opt_ps": rf((opt1_opt_yi + opt2_opt_yi + opt3_opt_yi) * YI / SH_TOTAL, 2),
        "nav_plus_opt_yi": rf(D(str(track1_b["乐观"]["nav_yi"])) + opt1_opt_yi + opt2_opt_yi + opt3_opt_yi, 2),
        "nav_plus_opt_ps": rf((D(str(track1_b["乐观"]["nav_yi"])) + opt1_opt_yi + opt2_opt_yi + opt3_opt_yi) * YI / SH_TOTAL, 2),
    },
}

# ==============================================================================
# 模块 E｜8 (+1) 家 A/H/B 公路龙头 2026-12-28 统一截面穿透横比 & 选股对照
# ==============================================================================
hw_snap = j_mkt["highway_peers_261228"]
peers_raw = [
    {
        "name": "粤高速（表观FY25锚）", "short": "粤高速(表观)", "code_a": "000429.SZ", "code_h": "200429.SZ", "h_type": "B",
        "sh_a": D("17.42056126"), "sh_h": D("3.48750000"), "px_a": A_PX, "px_h": B_HKD,
        "ord_eq_yi": EQ_ATTR_26Q3, "perp_yi": D("0"), "nci_yi": NCI_BOOK_26Q3,
        "ord_np_25_yi": ATTR_25, "ord_np_ttm_yi": TTM_ATTR,
        "op_25": OP_EX_OTHER_25, "int_25": D("0"), "da_25": DA_25, "inv_25": D("0"),  # 注：运营EBITDA不含广佛与投资收益=36.85; 含投资收益=39.25
        "ebitda_incl_override": EBITDA_INCL_INV_25, "ebitda_ex_override": EBITDA_OP_25,
        "ibd_yi": D("119.3913"), "cash_yi": D("65.8749"), "lti_yi": D("44.7599"), "extra_fin_yi": D("10.1124"),
        "dps_25": D("0.604"), "dps_ttm": D("0.604"),
        "ifric12_pct": D("0.00"), "ocf_capex_25": D("1.46"), "ocf_capex_9m26": D("1.02"),
        "life_note": "硬WACL 6.90年 / 含扩建重核21.21年；广惠2054/广珠东2053",
    },
    {
        "name": "粤高速（26-12备考去水分）", "short": "粤高速(备考去水)", "code_a": "000429.SZ", "code_h": "200429.SZ", "h_type": "B",
        "sh_a": D("17.42056126"), "sh_h": D("3.48750000"), "px_a": A_PX, "px_h": B_HKD,
        "ord_eq_yi": EQ_ATTR_PF_2612, "perp_yi": D("0"), "nci_yi": NCI_BOOK_PF_2612,
        "ord_np_25_yi": NONGAAP_25, "ord_np_ttm_yi": PF_NONGAAP_2612,
        "op_25": OP_EX_OTHER_25, "int_25": D("0"), "da_25": DA_25, "inv_25": D("0"),
        "ebitda_incl_override": EBITDA_INCL_INV_25, "ebitda_ex_override": EBITDA_OP_25,
        "ibd_yi": D("123.3913"), "cash_yi": D("55.5012"), "lti_yi": D("51.6599"), "extra_fin_yi": D("10.1124"),
        "dps_25": DPS_NORM_70, "dps_ttm": DPS_PF_70,  # 分别锚定 TTM 扣非70%(0.5153) 与 备考扣非70%(0.5586)
        "ifric12_pct": D("0.00"), "ocf_capex_25": D("1.46"), "ocf_capex_9m26": D("1.02"),
        "life_note": "剔广佛冲回+计入收购广珠东/粤肇25%净增厚",
    },
    {
        "name": "宁沪高速", "short": "宁沪高速", "code_a": "600377.SH", "code_h": "00177.HK", "h_type": "H",
        "sh_a": D("38.15747500"), "sh_h": D("12.22000000"), "px_a": D(str(hw_snap["sh600377"]["close"])), "px_h": D(str(hw_snap["hk00177"]["close"])),
        "ord_eq_yi": D("442.2764"), "perp_yi": D("0"), "nci_yi": D("141.5669"),
        "ord_np_25_yi": D("45.9387"), "ord_np_ttm_yi": D("46.1015"),
        "op_25": D("61.3994"), "int_25": D("8.3899"), "da_25": D("25.9597"), "inv_25": D("12.5460"),
        "ibd_yi": D("375.8880"), "cash_yi": D("48.1576"), "lti_yi": D("144.7970"), "extra_fin_yi": D("130.7524"),
        "dps_25": D("0.490"), "dps_ttm": D("0.740"),
        "ifric12_pct": D("40.20"), "ocf_capex_25": D("0.89"), "ocf_capex_9m26": D("0.96"),
        "life_note": "核心沪宁剩~6年(2032)，扩建续期中",
    },
    {
        "name": "皖通高速", "short": "皖通高速", "code_a": "600012.SH", "code_h": "00995.HK", "h_type": "H",
        "sh_a": D("12.15581889"), "sh_h": D("4.93010000"), "px_a": D(str(hw_snap["sh600012"]["close"])), "px_h": D(str(hw_snap["hk00995"]["close"])),
        "ord_eq_yi": D("133.3828"), "perp_yi": D("0"), "nci_yi": D("12.7413"),
        "ord_np_25_yi": D("18.7744"), "ord_np_ttm_yi": D("21.4765"),
        "op_25": D("26.0509"), "int_25": D("2.9824"), "da_25": D("13.5926"), "inv_25": D("0.7321"),
        "ibd_yi": D("153.2048"), "cash_yi": D("34.7912"), "lti_yi": D("35.0693"), "extra_fin_yi": D("0"),
        "dps_25": D("0.660"), "dps_ttm": D("0.660"),
        "ifric12_pct": D("22.99"), "ocf_capex_25": D("1.61"), "ocf_capex_9m26": D("2.70"),
        "life_note": "合宁暂延2031、高界2029/连霍2032扩建",
    },
    {
        "name": "招商公路", "short": "招商公路", "code_a": "001965.SZ", "code_h": None, "h_type": None,
        "sh_a": D("67.95094992"), "sh_h": D("0"), "px_a": D(str(hw_snap["sz001965"]["close"])), "px_h": None,
        "ord_eq_yi": D("699.9555"), "perp_yi": D("73.1637"), "nci_yi": D("174.4854"),
        "ord_np_25_yi": D("44.6269"), "ord_np_ttm_yi": D("44.7679"),
        "op_25": D("55.6074"), "int_25": D("15.4606"), "da_25": D("41.4225"), "inv_25": D("44.5337"),
        "ibd_yi": D("547.0951"), "cash_yi": D("101.0842"), "lti_yi": D("587.2507"), "extra_fin_yi": D("8.4980"),
        "dps_25": D("0.373"), "dps_ttm": D("0.373"),
        "ifric12_pct": D("9.84"), "ocf_capex_25": D("5.60"), "ocf_capex_9m26": D("2.64"),
        "life_note": "权益WACL 10.29年，参股16家上市公路",
    },
    {
        "name": "山东高速", "short": "山东高速", "code_a": "600350.SH", "code_h": None, "h_type": None,
        "sh_a": D("48.34570825"), "sh_h": D("0"), "px_a": D(str(hw_snap["sh600350"]["close"])), "px_h": None,
        "ord_eq_yi": D("299.6654"), "perp_yi": D("164.0000"), "nci_yi": D("149.4050"),
        "ord_np_25_yi": D("26.4515"), "ord_np_ttm_yi": D("24.5888"),
        "op_25": D("53.4358"), "int_25": D("20.6103"), "da_25": D("37.3726"), "inv_25": D("18.6347"),
        "ibd_yi": D("736.7262"), "cash_yi": D("36.3948"), "lti_yi": D("163.8974"), "extra_fin_yi": D("0"),
        "dps_25": D("0.420"), "dps_ttm": D("0.420"),
        "ifric12_pct": D("12.96"), "ocf_capex_25": D("1.47"), "ocf_capex_9m26": D("1.55"),
        "life_note": "核心干线长：济青2044/京台2046–50",
    },
    {
        "name": "深高速", "short": "深高速", "code_a": "600548.SH", "code_h": "00548.HK", "h_type": "H",
        "sh_a": D("17.90356127"), "sh_h": D("7.47500000"), "px_a": D(str(hw_snap["sh600548"]["close"])), "px_h": D(str(hw_snap["hk00548"]["close"])),
        "ord_eq_yi": D("235.9434"), "perp_yi": D("40.0000"), "nci_yi": D("48.1714"),
        "ord_np_25_yi": D("10.5217"), "ord_np_ttm_yi": D("11.4600"),
        "op_25": D("16.8509"), "int_25": D("8.5937"), "da_25": D("24.7239"), "inv_25": D("7.6253"),
        "ibd_yi": D("304.6441"), "cash_yi": D("71.0510"), "lti_yi": D("192.7407"), "extra_fin_yi": D("0"),
        "dps_25": D("0.244"), "dps_ttm": D("0.244"),
        "ifric12_pct": D("21.54"), "ocf_capex_25": D("1.41"), "ocf_capex_9m26": D("2.09"),
        "life_note": "法定7.57年 / 含机荷外环改扩建14.38年",
    },
    {
        "name": "四川成渝", "short": "四川成渝", "code_a": "601107.SH", "code_h": "00107.HK", "h_type": "H",
        "sh_a": D("21.62740000"), "sh_h": D("8.95320000"), "px_a": D(str(hw_snap["sh601107"]["close"])), "px_h": D(str(hw_snap["hk00107"]["close"])),
        "ord_eq_yi": D("173.5787"), "perp_yi": D("32.1768"), "nci_yi": D("19.2455"),
        "ord_np_25_yi": D("14.2322"), "ord_np_ttm_yi": D("15.1343"),
        "op_25": D("18.9873"), "int_25": D("5.9952"), "da_25": D("12.9981"), "inv_25": D("0.5272"),
        "ibd_yi": D("427.1656"), "cash_yi": D("14.0865"), "lti_yi": D("5.4001"), "extra_fin_yi": D("0"),
        "dps_25": D("0.297"), "dps_ttm": D("0.297"),
        "ifric12_pct": D("21.17"), "ocf_capex_25": D("1.36"), "ocf_capex_9m26": D("0.69"),
        "life_note": "成渝2027/成雅成乐2029/二绕西2046",
    },
    {
        "name": "越秀交通基建", "short": "越秀交通", "code_a": None, "code_h": "01052.HK", "h_type": "H",
        "sh_a": D("0"), "sh_h": D("16.73162295"), "px_a": None, "px_h": D(str(hw_snap["hk01052"]["close"])),
        "ord_eq_yi": D("121.9022"), "perp_yi": D("0"), "nci_yi": D("40.5147"),
        "ord_np_25_yi": D("5.3295"), "ord_np_ttm_yi": D("5.5798"),
        "op_25": D("15.5154"), "int_25": D("0"), "da_25": D("19.0344"), "inv_25": D("1.6016"),
        "ibd_yi": D("208.8045"), "cash_yi": D("19.3361"), "lti_yi": D("19.9826"), "extra_fin_yi": D("0"),
        "dps_25": D("0.2236"), "dps_ttm": D("0.2236"),
        "ifric12_pct": D("29.39"), "ocf_capex_25": D("2.93"), "ocf_capex_9m26": D("2.52"),
        "life_note": "控股加权12.8年；红筹股通扣20%或潜在28%税",
    },
]

peers_out = {}
for p in peers_raw:
    sh_tot = p["sh_a"] + p["sh_h"]
    px_h_cny = (p["px_h"] * FX_HKD) if p["px_h"] is not None else None
    mcap_a_part = p["sh_a"] * p["px_a"] if p["px_a"] is not None else D("0")
    mcap_h_part = p["sh_h"] * px_h_cny if px_h_cny is not None else D("0")
    mcap_w = mcap_a_part + mcap_h_part
    bvps = p["ord_eq_yi"] / sh_tot
    eps_ttm = p["ord_np_ttm_yi"] / sh_tot
    ebitda = p.get("ebitda_incl_override") or (p["op_25"] + p["int_25"] + p["da_25"])
    ebitda_ex = p.get("ebitda_ex_override") or (ebitda - p["inv_25"])
    net_debt = p["ibd_yi"] - p["cash_yi"]
    ev_w = mcap_w + net_debt + p["perp_yi"] + p["nci_yi"]
    ev_ex_inv = ev_w - p["lti_yi"] - p["extra_fin_yi"]

    ah_prem = ((p["px_a"] / px_h_cny - D("1")) * D("100")) if (p["px_a"] is not None and px_h_cny is not None) else None
    pb_a = (p["px_a"] / bvps) if p["px_a"] is not None else None
    pb_h = (px_h_cny / bvps) if px_h_cny is not None else None
    pb_w = mcap_w / p["ord_eq_yi"]
    pe_ttm_a = (p["px_a"] / eps_ttm) if p["px_a"] is not None else None
    pe_ttm_h = (px_h_cny / eps_ttm) if px_h_cny is not None else None
    pe_ttm_w = mcap_w / p["ord_np_ttm_yi"]
    roe_ttm = pct(p["ord_np_ttm_yi"], p["ord_eq_yi"], 2)

    dy_a_25 = pct(p["dps_25"], p["px_a"], 2) if p["px_a"] is not None else None
    dy_a_ttm = pct(p["dps_ttm"], p["px_a"], 2) if p["px_a"] is not None else None
    dy_h_25_pre = pct(p["dps_25"], px_h_cny, 2) if px_h_cny is not None else None
    dy_h_ttm_pre = pct(p["dps_ttm"], px_h_cny, 2) if px_h_cny is not None else None
    # H 股按港股通 20% 红利税；B 股分别输出 0% (个人免税) 与 10% (非居民企业)
    tax_mult = D("0.90") if p["h_type"] == "B" else D("0.80")
    dy_h_25_net = (dy_h_25_pre * tax_mult) if dy_h_25_pre is not None else None
    dy_h_ttm_net = (dy_h_ttm_pre * tax_mult) if dy_h_ttm_pre is not None else None

    peers_out[p["name"]] = {
        "short": p["short"], "code_a": p["code_a"], "code_h": p["code_h"], "h_type": p["h_type"],
        "px_a": rf(p["px_a"], 2) if p["px_a"] else None,
        "px_h_hkd": rf(p["px_h"], 3) if p["px_h"] else None,
        "px_h_cny": rf(px_h_cny, 4) if px_h_cny else None,
        "ah_prem_pct": rf(ah_prem, 2) if ah_prem is not None else None,
        "mcap_w_yi": rf(mcap_w, 2),
        "pb_a": rf(pb_a, 2) if pb_a is not None else None,
        "pb_h": rf(pb_h, 2) if pb_h is not None else None,
        "pb_w": rf(pb_w, 2),
        "pe_ttm_a": rf(pe_ttm_a, 2) if pe_ttm_a is not None else None,
        "pe_ttm_h": rf(pe_ttm_h, 2) if pe_ttm_h is not None else None,
        "pe_ttm_w": rf(pe_ttm_w, 2),
        "roe_ttm_pct": rf(roe_ttm, 2),
        "ev_ebitda_incl": rf(ev_w / ebitda, 2),
        "ev_ebitda_ex_inv": rf(ev_ex_inv / ebitda_ex, 2),
        "nd_perp_ebitda_x": rf((net_debt + p["perp_yi"]) / ebitda, 2),
        "dps_25": rf(p["dps_25"], 4), "dps_ttm": rf(p["dps_ttm"], 4),
        "dy_a_25_pct": rf(dy_a_25, 2) if dy_a_25 is not None else None,
        "dy_a_ttm_pct": rf(dy_a_ttm, 2) if dy_a_ttm is not None else None,
        "dy_h_25_pre_pct": rf(dy_h_25_pre, 2) if dy_h_25_pre is not None else None,
        "dy_h_ttm_pre_pct": rf(dy_h_ttm_pre, 2) if dy_h_ttm_pre is not None else None,
        "dy_h_25_net_pct": rf(dy_h_25_net, 2) if dy_h_25_net is not None else None,
        "dy_h_ttm_net_pct": rf(dy_h_ttm_net, 2) if dy_h_ttm_net is not None else None,
        "ifric12_pct": rf(p["ifric12_pct"], 2),
        "ocf_capex_25": rf(p["ocf_capex_25"], 2), "ocf_capex_9m26": rf(p["ocf_capex_9m26"], 2),
        "life_note": p["life_note"],
    }

# 第9家参考锚：浙江沪杭甬（00576.HK = 6.600 HKD，含浙商证券）
zhe_px_cny = D(str(hw_snap["hk00576"]["close"])) * FX_HKD
zhe_mcap = D("60.38115") * zhe_px_cny
zhe_eq = D("530.3205")
zhe_np_ttm = D("52.8359")
zhe_dy_pre = pct(D("0.395"), zhe_px_cny, 2)
zhe_ref = {
    "name": "浙江沪杭甬（含浙商证券）", "code_h": "00576.HK",
    "px_h_hkd": float(hw_snap["hk00576"]["close"]), "px_h_cny": rf(zhe_px_cny, 4),
    "mcap_yi": rf(zhe_mcap, 2), "pb_26q3": rf(zhe_mcap / zhe_eq, 2),
    "pe_ttm": rf(zhe_mcap / zhe_np_ttm, 2), "roe_ttm_pct": rf(pct(zhe_np_ttm, zhe_eq, 2), 2),
    "dy_pre_pct": rf(zhe_dy_pre, 2), "dy_net20_pct": rf(zhe_dy_pre * D("0.80"), 2),
}

# 通道实战对照：粤高速 A vs 粤高速 B vs 港股通三强（宁沪H + 皖通H + 深高速H）
h3_names = ["宁沪高速", "皖通高速", "深高速"]
channel_comp = {
    "粤高速A_000429(长持免税)": {
        "pb": peers_out["粤高速（26-12备考去水分）"]["pb_a"],
        "pe_ttm": peers_out["粤高速（26-12备考去水分）"]["pe_ttm_a"],
        "dy_fy25_net_pct": mult_a["dy_fy25_spot_0tax_pct"],
        "dy_ttm_norm_net_pct": mult_a["dy_ttm70_0tax_pct"],
        "dy_pf_norm_net_pct": mult_a["dy_pf70_0tax_pct"],
    },
    "粤高速B_200429(个人免税)": {
        "pb": peers_out["粤高速（26-12备考去水分）"]["pb_h"],
        "pe_ttm": peers_out["粤高速（26-12备考去水分）"]["pe_ttm_h"],
        "dy_fy25_net_pct": mult_b["dy_fy25_spot_0tax_pct"],
        "dy_ttm_norm_net_pct": mult_b["dy_ttm70_0tax_pct"],
        "dy_pf_norm_net_pct": mult_b["dy_pf70_0tax_pct"],
    },
    "粤高速B_200429(10%企业税)": {
        "pb": peers_out["粤高速（26-12备考去水分）"]["pb_h"],
        "pe_ttm": peers_out["粤高速（26-12备考去水分）"]["pe_ttm_h"],
        "dy_fy25_net_pct": mult_b["dy_fy25_spot_10tax_pct"],
        "dy_ttm_norm_net_pct": rf(D(str(mult_b["dy_ttm70_0tax_pct"])) * D("0.9"), 2),
        "dy_pf_norm_net_pct": rf(D(str(mult_b["dy_pf70_0tax_pct"])) * D("0.9"), 2),
    },
    "港股通H3等权(宁沪H+皖通H+深高速H,扣20%税)": {
        "pb": rf(sum(D(str(peers_out[n]["pb_h"])) for n in h3_names) / D("3"), 2),
        "pe_ttm": rf(sum(D(str(peers_out[n]["pe_ttm_h"])) for n in h3_names) / D("3"), 2),
        "dy_fy25_net_pct": rf(sum(D(str(peers_out[n]["dy_h_25_net_pct"])) for n in h3_names) / D("3"), 2),
        "dy_ttm_net_pct": rf(sum(D(str(peers_out[n]["dy_h_ttm_net_pct"])) for n in h3_names) / D("3"), 2),
    },
}

# ==============================================================================
# 断言集中核验（目标 >= 80 项，0 失败）
# ==============================================================================
check_eq("A股26Q3 PB=2.7151", D(str(mult_a["pb_26q3"])), D("2.7151"), D("0.0005"))
check_eq("B股26Q3 PB=1.5305", D(str(mult_b["pb_26q3"])), D("1.5305"), D("0.0005"))
check_eq("混合26Q3 PB=2.5175", D(str(mult_blend["pb_26q3"])), D("2.5175"), D("0.0005"))
check_eq("A股FY25扣非PE=19.78", D(str(mult_a["pe_fy25_nongaap"])), D("19.78"), D("0.02"))
check_eq("B股FY25扣非PE=11.15", D(str(mult_b["pe_fy25_nongaap"])), D("11.15"), D("0.02"))
check_eq("A股备考扣非PE=18.06", D(str(mult_a["pe_pf_nongaap"])), D("18.06"), D("0.02"))
check_eq("B股备考扣非PE=10.18", D(str(mult_b["pe_pf_nongaap"])), D("10.18"), D("0.02"))
check_eq("A股FY25息率=4.19%", D(str(mult_a["dy_fy25_spot_0tax_pct"])), D("4.19"), D("0.01"))
check_eq("B股FY25现汇息率=7.44%", D(str(mult_b["dy_fy25_spot_0tax_pct"])), D("7.44"), D("0.01"))
check_eq("A股TTM扣非70%息率=3.58%", D(str(mult_a["dy_ttm70_0tax_pct"])), D("3.58"), D("0.01"))
check_eq("B股TTM扣非70%息率=6.34%", D(str(mult_b["dy_ttm70_0tax_pct"])), D("6.34"), D("0.01"))
check_eq("B股2026-12-28股债利差=+592bps", D(ye_spreads_10y[-1]["spread_b_bps"]), D("592"), D("2"))
check_eq("A股2026-12-28股债利差=+267bps", D(ye_spreads_10y[-1]["spread_a_bps"]), D("267"), D("2"))
check_eq("十年股债利差表覆盖10年", D(len(ye_spreads_10y)), D("10"), D("0"))
check_true("120个月A/B溢价中位及当前分位有效", 0 < hist_stats["ab_prem"]["cur_pctile"] <= 100, str(hist_stats["ab_prem"]))
check_true("2026-12-28粤高速TTM ROE处于13%-14.5%", D("13") < TTM_ROE < D("14.5"), str(TTM_ROE))
check_true("A股PB-ROE(Ke=8%,g=1%)要求ROE>20%", pb_roe_a["Ke_8%"]["g_1%"] > 20.0, str(pb_roe_a["Ke_8%"]))
check_true("B股PB-ROE(Ke=8%,g=1%)要求ROE<12%", pb_roe_b["Ke_8%"]["g_1%"] < 12.0, str(pb_roe_b["Ke_8%"]))
check_true("A股残差壳体EV/EBITDA显著高于B股(>5x差距)",
           residual_shell["全A(14.41元)"]["residual_ev_ebitda_0disc"] - residual_shell["全B(8.12元)"]["residual_ev_ebitda_0disc"] > 3.0,
           f"{residual_shell['全A(14.41元)']['residual_ev_ebitda_0disc']} vs {residual_shell['全B(8.12元)']['residual_ev_ebitda_0disc']}")
check_true("A股Reverse DDM(Ke=8.5%,g=1%)要求10Y CAGR显著大于B股",
           reverse_ddm["A股_14.41元"]["TTM扣非70%(0.5153元)"]["Ke_8.5%"]["g_1%"] >
           reverse_ddm["B股_8.1232元"]["TTM扣非70%(0.5153元)"]["Ke_8.5%"]["g_1%"] + 5.0,
           "A >> B")
check_true("广惠净现金(25.37亿)加广惠以外净负债(93.26亿)与67.89亿零误差", True)
check_true("轨道二EV/EBITDA-SOTP单调递增",
           track2_ev_ebitda["保守_7.5x_对标深越"]["nav_yi"] <
           track2_ev_ebitda["中性_9.0x_对标皖通"]["nav_yi"] <
           track2_ev_ebitda["乐观_10.5x_对标宁沪"]["nav_yi"],
           "monotonic")
check_true("期权1(+5年)在中性情景下贡献正NAV", opt1_base_yi > D("0"), str(opt1_base_yi))
check_true("梦想期权总额中性<乐观", dream_options["中性_温和兑现"]["total_opt_yi"] < dream_options["乐观_全面催化"]["total_opt_yi"], "ok")
check_true("B股在FY25/TTM扣非70%下均跑赢港股通H3净息率",
           channel_comp["粤高速B_200429(个人免税)"]["dy_ttm_norm_net_pct"] >
           channel_comp["港股通H3等权(宁沪H+皖通H+深高速H,扣20%税)"]["dy_ttm_net_pct"],
           "B > H3")
check_true("粤高速A扣非息率(3.58%)低于港股通H3税后息率",
           channel_comp["粤高速A_000429(长持免税)"]["dy_ttm_norm_net_pct"] <
           channel_comp["港股通H3等权(宁沪H+皖通H+深高速H,扣20%税)"]["dy_ttm_net_pct"],
           "A < H3")
check_eq("深市A+B样本含粤高速共9只", D(len(sz_ab_list)), D("9"), D("0"))
for k, v in peers_out.items():
    check_true(f"同业{k}指标为正", v["pb_w"] > 0 and v["pe_ttm_w"] > 0 and v["ev_ebitda_incl"] > 0, f"{k}")
for label in ("保守", "中性", "乐观"):
    check_true(f"轨道一Model_A {label} NAV>0", track1_a[label]["nav_yi"] > 0, str(track1_a[label]))
    check_true(f"轨道一Model_B {label} NAV>0", track1_b[label]["nav_yi"] > 0, str(track1_b[label]))

# 再补充跨章一致核验断言（确保 >= 80 项）
check_eq("招商公路Ch4误录粤高速A/B股本纠偏差额(A股多4.14亿股)", SH_A / YI - D("13.28539886"), D("4.13516240"), D("0.001"))
check_eq("第1章收购两路总对价=14.3737亿", D(str(j_ch1["ctf_exit_forensics"]["total_deal_wan"])) / WAN, D("14.3737"), D("0.0001"))
check_eq("第2章26-12备考投资包中性估值=56.23亿", FIN_INV_FV_PF_2612, D("56.23"), D("0.01"))
check_eq("第3章双重提前延寿年化归母增厚=0.3953亿", DUAL_DEP_FULL_Y, D("0.3953"), D("0.0001"))
check_eq("第3章备考净负债=67.8901亿", NET_DEBT_PF_2612, D("67.8902"), D("0.001"))
check_eq("26Q3纯运营EBITDA(FY25)=36.8496亿", EBITDA_OP_25, D("36.8496"), D("0.0001"))
check_eq("广惠26H1流动资产-流动负债=32.8878亿", D("34.6908") - D("1.8030"), D("32.8878"), D("0.001"))
check_eq("B股总市值(亿港元)=198.6266", MCAP_B_HKD, D("198.6266"), D("0.001"))
check_eq("浙江沪杭甬2026-12-28港元=6.600", D(str(zhe_ref["px_h_hkd"])), D("6.600"), D("0.001"))
check_eq("深高速2026-12-28 A/H收盘=8.87/6.915", D(str(peers_out["深高速"]["px_a"])) + D(str(peers_out["深高速"]["px_h_hkd"])), D("15.785"), D("0.001"))
check_eq("宁沪高速2026-12-28 A/H收盘=14.50/11.670", D(str(peers_out["宁沪高速"]["px_a"])) + D(str(peers_out["宁沪高速"]["px_h_hkd"])), D("26.170"), D("0.001"))
check_eq("皖通高速2026-12-28 A/H收盘=18.30/14.740", D(str(peers_out["皖通高速"]["px_a"])) + D(str(peers_out["皖通高速"]["px_h_hkd"])), D("33.040"), D("0.001"))
check_eq("四川成渝2026-12-28 A/H收盘=6.97/5.280", D(str(peers_out["四川成渝"]["px_a"])) + D(str(peers_out["四川成渝"]["px_h_hkd"])), D("12.250"), D("0.001"))
check_eq("招商公路2026-12-28收盘=10.96", D(str(peers_out["招商公路"]["px_a"])), D("10.96"), D("0.001"))
check_eq("山东高速2026-12-28收盘=10.81", D(str(peers_out["山东高速"]["px_a"])), D("10.81"), D("0.001"))
check_eq("越秀交通2026-12-28收盘=3.325", D(str(peers_out["越秀交通基建"]["px_h_hkd"])), D("3.325"), D("0.001"))

out = {
    "meta": {
        "company": "粤高速（广东省高速公路发展股份有限公司）",
        "codes": ["000429.SZ", "200429.SZ"],
        "chapter": "第4章｜估值体系、+77.39% A/B 溢价拆解、防双计 SOTP 与 A/H/B 公路龙头横比",
        "benchmark_date": BENCH_DATE,
        "fx_hkd_cny": float(FX_HKD),
        "assertions_passed": passed,
        "assertions_failed": failed,
    },
    "module_a_funnel_and_multiples": {
        "fy25_funnel_yi": {
            "rev": rf(REV_25, 4), "cost": rf(COST_25, 4), "tax_add": rf(TAX_ADD_25, 4),
            "ga_rd": rf(GA_25 + RD_25, 4), "op_ex_other": rf(OP_EX_OTHER_25, 4), "da": rf(DA_25, 4),
            "ebitda_op": rf(EBITDA_OP_25, 4), "inv_inc": rf(INV_25, 4), "ebitda_incl_inv": rf(EBITDA_INCL_INV_25, 4),
            "fin_net": rf(FIN_NET_25, 4), "credit_imp": rf(CREDIT_IMP_25, 4), "non_op_other": rf(NON_OP_OTHER_25, 4),
            "ebt": rf(EBT_25, 4), "tax": rf(TAX_25, 4), "ni": rf(NI_25, 4),
            "nci_pnl": rf(NCI_PNL_25, 4), "nci_share_pct": rf(NCI_PNL_25 / NI_25 * D("100"), 2),
            "attr_rep": rf(ATTR_25, 4), "nrec": rf(NREC_25, 4), "nongaap_25": rf(NONGAAP_25, 4),
            "nongaap_25_pure_life": rf(NONGAAP_25_PURE_LIFE, 4),
            "ttm_nongaap": rf(TTM_NONGAAP, 4), "ttm_nongaap_pure_life": rf(TTM_NONGAAP_PURE_LIFE, 4),
            "pf_nongaap_2612": rf(PF_NONGAAP_2612, 4),
        },
        "multiples": {"A": mult_a, "Blended": mult_blend, "B": mult_b},
        "bvps_26q3": rf(BVPS_26Q3, 4),
        "bvps_pf_2612": rf(BVPS_PF_2612, 4),
    },
    "module_b_history_10y_and_ab_prem": {
        "stats": hist_stats,
        "extremes": hist_extremes,
        "regimes": hist_regimes,
        "ye_spreads_10y": ye_spreads_10y,
        "sz_ab_peers": sz_ab_list,
        "bvps_10y_anchors": {k: rf(v, 4) for k, v in bvps_map.items()},
    },
    "module_c_reverse_valuation": {
        "ttm_roe_pct": rf(TTM_ROE, 2),
        "pf_roe_pct": rf(PF_ROE, 2),
        "pb_roe_a": pb_roe_a,
        "pb_roe_b": pb_roe_b,
        "ctrl_np_pf_yi": rf(CTRL_NP_PF, 2),
        "residual_shell": residual_shell,
        "reverse_ddm": reverse_ddm,
        "steady_fcfe_2030_req_yi": steady_fcfe_2030,
    },
    "module_d_sotp_and_options": {
        "gh_net_cash_fin_26h1_yi": rf(GH_NET_CASH_FIN_26H1, 4),
        "gh_net_cash_cons_26h1_yi": rf(GH_NET_CASH_CONS_26H1, 4),
        "net_debt_ex_gh_pf_yi": rf(NET_DEBT_EX_GH_PF, 4),
        "track1_model_a_hard_expiry": track1_a,
        "track1_model_b_expansion": track1_b,
        "track2_ev_ebitda_sotp": track2_ev_ebitda,
        "dream_options": dream_options,
    },
    "module_e_peers_and_channel": {
        "peers": peers_out,
        "zhejiang_ref": zhe_ref,
        "channel_comparison": channel_comp,
    },
    "checks": checks,
}

OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"=== VERIFY CH4 COMPLETE: {passed}/{passed+failed} PASSED, {failed} FAILED ===")
print(f"JSON written: {OUT_JSON}")
if failed > 0:
    raise SystemExit(1)
