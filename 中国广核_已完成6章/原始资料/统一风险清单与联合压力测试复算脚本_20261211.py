# -*- coding: utf-8 -*-
"""
中国广核（003816.SZ / 01816.HK）第 6 章：统一风险清单 + 2026Q4–2030E(外推至 2032E) 联合电价/Capex 压力测试
全部运算使用 decimal.Decimal；输出 JSON 并内置 assertions（任何一项失败即 raise）。

结构：
  0) 锚点与第 2/3/5 章输入（直接读取第 2、3 章复算 JSON，避免手抄）
  1) 复现校验：用同一引擎零残差复现第 3 章情景 A / B / C 的负债率与分红（引擎正确性证明）
  2) 电价敏感度 S_t（亿元归母净利/每 1 分·kWh）按年构造：存量敞口 + 新机组次年起入市
  3) 基准归母净利路径（反推自第 3 章 ord_div/45%）与自下而上交叉校验
  4) 单因子冲击表 / 3×3 联合网格 / 极端叠加 / 70% 红线反解 / 同量纲对比
  5) 2026Q4 单季观察哨
"""
from decimal import Decimal as D, getcontext, ROUND_HALF_UP
import json, os, sys

getcontext().prec = 50
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "统一风险清单与联合压力测试复算数据_20261211.json")


def q(x, n=2):
    return str(D(x).quantize(D(1).scaleb(-n), rounding=ROUND_HALF_UP))


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


ch3 = load("资本开支财务质量债务滚续与真实FCFE复算数据_20261211.json")
ch2 = load("量价机制电价敏感性与度电成本复算数据_20261211.json")

# ---------------------------------------------------------------- 0 锚点
H_PX_CNY = D("2.8817")          # 01816.HK 3.385 HKD × 0.8513（2026-12-08）
SHARES = D("518.67")            # 强赎全转股后总股本（亿股）
PAYOUT = D("0.45")              # 第 3 章基准派息率
HK_TAX = D("0.20")              # 港股通个人 20% 红利税
R_INC = D("0.0230")             # 增量债务利率：1H26 毛利息 38.02×2 / 平均有息债务 3,303.26
LIAB_PF_Q3 = D("4072.16")       # 26Q3 强赎备考负债
FLOAT_BANK_26H1 = D("3324.65")  # 26H1 100% 浮动利率银行借款
RATE_CASH_PER_100BP = D("33.25")
RATE_NP_PER_100BP = D("13.77")
K_NP = RATE_NP_PER_100BP / RATE_CASH_PER_100BP
LEV_LINE = D("70")
HOLD_DIV = D("0.086") * D("518.67")   # 维持 FY25 DPS 0.086 元所需分红总额（亿元）
YEARS = [2027, 2028, 2029, 2030, 2031, 2032]

scn = ch3["projections_2026_2032"]


def path(key, field):
    return {r["year"]: D(r[field]) for r in scn[key]}


A = {f: path("scenario_A_approved_19_only", f) for f in
     ["cas_ocf_yi", "capex_yi", "l2_consolidated_fcf_yi", "l3_attr_fcfe_yi", "ord_div_paid_yi",
      "est_assets_yi", "est_liab_yi", "est_lev_pct"]}
B = {f: path("scenario_B_rolling_2_units_yr", f) for f in A}
C = {f: path("scenario_C_stress_capex_rate_tariff", f) for f in A}

EQ_A = {y: A["est_assets_yi"][y] - A["est_liab_yi"][y] for y in A["est_assets_yi"]}
# 基准归母净利（FY）：第 3 章 ord_div_paid[y+1] / 45%（FY25=97.65 为已核实际）
NP_A = {2025: D("97.65")}
for y in range(2026, 2032):
    NP_A[y] = A["ord_div_paid_yi"][y + 1] / PAYOUT

# ---------------------------------------------------------------- 1 引擎
def engine(dnp_op, dcapex, drate_bp=D(0), r_inc=R_INC, extra_dnp=None, extra_dL3=None, tag=""):
    """
    dnp_op[y]  : 经营性冲击对归母净利/真实现金的税后影响（同值，负=恶化）
    dcapex[y]  : 相对情景 A 的 Capex 增量（亿元，正=更多支出）
    drate_bp   : 全部新增及存量浮动借款利率上行 bp（自 2027 起）
    extra_*    : 复现第 3 章用的直接 ΔNP / ΔL3 覆盖（不含增量利息）
    返回逐年结果。
    """
    cum_dliab = D(0); cum_deq = D(0); Dc = D(0); Do = D(0); prev_dnp = D(0)
    res = {}
    for y in YEARS:
        ddiv = PAYOUT * prev_dnp
        dop = dnp_op.get(y, D(0)) if dnp_op else D(0)
        dcx = dcapex.get(y, D(0)) if dcapex else D(0)
        # 利率冲击
        if drate_bp != 0:
            floating = FLOAT_BANK_26H1 + max(D(0), (A["est_liab_yi"][y - 1] - LIAB_PF_Q3) + Dc + Do)
            C_t = (drate_bp / D(100)) * RATE_CASH_PER_100BP * floating / FLOAT_BANK_26H1
        else:
            C_t = D(0)
        dnp_rate = -K_NP * C_t
        dL3_rate = -C_t
        # 增量债务利息（capex 相关资本化；经营性缺口费用化）
        ic = r_inc * (Dc + D("0.5") * dcx)
        need_o_pre = -(dop + dL3_rate) + ddiv
        io = r_inc * (Do + D("0.5") * need_o_pre)
        if extra_dnp is not None:   # 复现模式
            dnp_total = extra_dnp.get(y, D(0))
            dL3_total = extra_dL3.get(y, D(0))
        else:
            dnp_total = dop + dnp_rate - io
            dL3_total = dop + dL3_rate - dcx - ic - io
        Dc = Dc + dcx + ic
        Do = Do + need_o_pre + io
        dliab = -(dL3_total - ddiv)
        deq = dnp_total - ddiv
        cum_dliab += dliab; cum_deq += deq
        liab = A["est_liab_yi"][y] + cum_dliab
        eq = EQ_A[y] + cum_deq
        assets = liab + eq
        res[y] = dict(ddiv=ddiv, dnp_total=dnp_total, dL3_total=dL3_total, dliab=dliab, deq=deq,
                      cum_dliab=cum_dliab, cum_deq=cum_deq, liab=liab, eq=eq, assets=assets,
                      lev=liab / assets * 100, dcx=dcx, ic=ic, io=io, C_t=C_t, Dc=Dc, Do=Do)
        prev_dnp = dnp_total
    return res


# ---- 1.1 复现第 3 章情景 A/B/C
def replicate(S):
    dnp = {y: (S["ord_div_paid_yi"][y + 1] - A["ord_div_paid_yi"][y + 1]) / PAYOUT if y < 2032 else D(0)
           for y in YEARS}
    # 2032 的 ΔNP 无后续分红可反推，第 3 章情景 C 恒为 -25（按 2027–2031 恒定外推），对 2032 年负债率无影响（ΔNP 仅影响期末权益，已计入）
    if S is C:
        dnp[2032] = D("-25")
    dL3 = {y: S["l3_attr_fcfe_yi"][y] - A["l3_attr_fcfe_yi"][y] for y in YEARS}
    return engine({}, {}, extra_dnp=dnp, extra_dL3=dL3)


rep = {}
for name, S in (("A", A), ("B", B), ("C", C)):
    r = replicate(S)
    rows = []
    for y in YEARS:
        rows.append(dict(year=y, lev_model=q(r[y]["lev"]), lev_ch3=q(S["est_lev_pct"][y]),
                         liab_model=q(r[y]["liab"]), liab_ch3=q(S["est_liab_yi"][y]),
                         assets_model=q(r[y]["assets"]), assets_ch3=q(S["est_assets_yi"][y]),
                         div_model=q(A["ord_div_paid_yi"][y] + r[y]["ddiv"]), div_ch3=q(S["ord_div_paid_yi"][y])))
        assert abs(r[y]["lev"] - S["est_lev_pct"][y]) < D("0.006"), (name, y, r[y]["lev"], S["est_lev_pct"][y])
        assert abs(r[y]["liab"] - S["est_liab_yi"][y]) < D("0.02"), (name, y, "liab")
        assert abs(r[y]["assets"] - S["est_assets_yi"][y]) < D("0.02"), (name, y, "assets")
        assert abs(A["ord_div_paid_yi"][y] + r[y]["ddiv"] - S["ord_div_paid_yi"][y]) < D("0.02"), (name, y, "div")
    rep[name] = rows

# ---------------------------------------------------------------- 2 电价敏感度 S_t
VAT_FACTOR = lambda r, t, eq: (D(1) / D("1.13") + D("0.13") / D("1.13") * r) * (D(1) - t) * eq


def cit_rate(y, y0):
    k = y - y0
    if k < 0:
        return None
    if k <= 2:
        return D(0)
    if k <= 5:
        return D("0.125")
    return D("0.25")


UNITS = [  # name, 管理装机 MW, 权益比, 商运年, 参考年电量(亿kWh, None=按7500h)
    ("惠州1-2", 2404, D("0.82"), 2026, D("180")),
    ("苍南1", 1208, D("0.46"), 2026, D("90")),
    ("苍南2", 1208, D("0.46"), 2027, None),
    ("陆丰5", 1200, D("1.00"), 2027, None),
    ("陆丰6", 1200, D("1.00"), 2028, None),
    ("宁德5", 1210, D("0.51"), 2029, None),
    ("宁德6", 1210, D("0.51"), 2030, None),
    ("陆丰1-2", 2490, D("1.00"), 2030, None),
    ("惠州3", 1209, D("1.00"), 2030, None),
    ("苍南3", 1215, D("0.51"), 2030, None),
    ("惠州4", 1209, D("1.00"), 2031, None),
    ("招远1", 1214, D("1.00"), 2031, None),
    ("招远2", 1214, D("1.00"), 2032, None),
    ("苍南4", 1215, D("0.51"), 2032, None),
    ("台山3", 1200, D("1.00"), 2032, None),
]
S_EXIST = D(0)
for s in ch2["tariff_sensitivity_per_1fen_inc_vat"]["stations"]:
    S_EXIST += D(s["mkt_kwh_yi"]) * D(s["net_factor"]) * D("0.01")
S_ALL = D("11.16")


def vol(u):
    return u[4] if u[4] is not None else D(u[1]) * D("0.075")


def S_new(y, units=UNITS):
    tot = D(0)
    for u in units:
        if u[3] <= y - 1:
            tot += vol(u) * D("0.01") * VAT_FACTOR(D("0.5"), cit_rate(y, u[3]), u[2])
    return tot


S_HIGH = {y: S_EXIST + S_new(y) for y in YEARS}
S_LOW = {y: S_EXIST for y in YEARS}
S_ALLUP = {y: S_ALL + sum((vol(u) * D("0.01") * VAT_FACTOR(D("0.5"), cit_rate(y, u[3]), u[2])
                           for u in UNITS if 2027 <= u[3] <= y - 1), D(0)) for y in YEARS}

# ---------------------------------------------------------------- 3 自下而上交叉校验
FRAC26 = {"惠州1": D("256") / D("365"), "苍南1": D("247") / D("365"), "惠州2": D("151") / D("365")}


def mwyr(y):
    tot = D(0)
    if y == 2026:
        tot += D(1202) * D("0.82") * FRAC26["惠州1"] + D(1208) * D("0.46") * FRAC26["苍南1"] + \
               D(1202) * D("0.82") * FRAC26["惠州2"]
        return tot
    for u in UNITS:
        mw = D(u[1]) * u[2]
        if u[3] < y:
            tot += mw
        elif u[3] == y:
            tot += mw * D("0.5")
    return tot


BU = {}
for y in range(2026, 2033):
    m = mwyr(y) - mwyr(2026)
    kwh = m * D(7750) / D(100000)         # 亿 kWh
    BU[y] = dict(delta_mw_yr=m, kwh_yi=kwh, lo=kwh * D("0.080"), hi=kwh * D("0.095"))
BASE_INC = {y: NP_A[y] - NP_A[2026] for y in range(2026, 2033) if y in NP_A}
for y in BASE_INC:
    BU[y]["base_inc"] = BASE_INC[y]
    BU[y]["gap_vs_hi"] = BASE_INC[y] - BU[y]["hi"]
    BU[y]["gap_vs_mid"] = BASE_INC[y] - (BU[y]["lo"] + BU[y]["hi"]) / 2

# 校准冲击：把基准增量压回自下而上"上沿"（若基准高于上沿）
dnp_model = {y: -max(D(0), BU[y]["gap_vs_hi"]) for y in YEARS if y in BU and "gap_vs_hi" in BU[y]}

# ---------------------------------------------------------------- 4 冲击构造
def tariff_shock(dp, S=S_HIGH, years=YEARS):
    return {y: S[y] * D(dp) for y in years}


CAPEX_L = {y: -D("0.05") * A["capex_yi"][y] for y in YEARS}
CAPEX_M = {y: D(0) for y in YEARS}
CAPEX_H = {y: C["capex_yi"][y] - A["capex_yi"][y] for y in YEARS}          # 第 3 章 C 的 Capex 路径
CAPEX_B = {y: B["capex_yi"][y] - A["capex_yi"][y] for y in YEARS}          # 第 3 章 B（续批）
CAPEX_1PCT = {y: D("0.01") * A["capex_yi"][y] for y in YEARS}

# 单因子参数（均为条件测算，来源见报告）
TS_1Y = D("15.92")                              # 第 5 章：台山单台 EPR 停运 1 年扣归母
VAT_ERO = {2027: D("-2.5"), 2028: D("-5.0"), 2029: D("-7.5"), 2030: D("-10.0"), 2031: D("-10.0"), 2032: D("-10.0")}  # 第 2 章 8–10 亿累计上沿
FUEL_10 = D("96.57") * D("0.10") * (D(1) - D("0.17")) * D("0.5539")            # 核燃料成本 +10% 全传导上限
# 2030 批次延迟 1 年：2030 年半年贡献 → 0；2031 年由全年降为半年
batch30 = [u for u in UNITS if u[3] == 2030]
batch30_mw_eq = sum(D(u[1]) * u[2] for u in batch30)
margin_mid = D("0.0875")
delay_np = {2030: -batch30_mw_eq * D("0.5") * D(7750) / D(100000) * margin_mid,
            2031: -batch30_mw_eq * D("0.5") * D(7750) / D(100000) * margin_mid}
budget30 = D("413.84") + D("380.58") / 2 + D("383.00") / 2 + D("383.50") / 2   # 陆丰一期+惠州3+宁德6+苍南3 预算
delay_cap = {2030: budget30 * R_INC}                                           # 延迟一年多资本化的利息（现金）

SHOCKS = {}
def run(name, dnp=None, dcx=None, bp=0):
    r = engine(dnp or {}, dcx or {}, D(bp))
    SHOCKS[name] = r
    return r


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = out.get(k, D(0)) + v
    return out


# ---- 基线（零冲击）
base = run("base")
for y in YEARS:
    assert abs(base[y]["lev"] - A["est_lev_pct"][y]) < D("0.006")

# ---- 单因子
single_defs = {
    "R1a 电价 -1分(自2027)": dict(dnp=tariff_shock(-1)),
    "R1b 电价 -2分(自2027)": dict(dnp=tariff_shock(-2)),
    "R1c 电价 +2分(自2027)": dict(dnp=tariff_shock(2)),
    "R1d 电价 -2分·全电量上界": dict(dnp=tariff_shock(-2, S_ALLUP)),
    "R1e 电价 -2分·仅存量敞口": dict(dnp=tariff_shock(-2, S_LOW)),
    "R2a 造价 +10%(按A路径放大)": dict(dcx={y: D("0.10") * A["capex_yi"][y] for y in YEARS}),
    "R2b 2030批次延迟1年": dict(dnp=delay_np, dcx=delay_cap),
    "R3a 续批2台/年(第3章B)": dict(dcx=CAPEX_B),
    "R4 退税退坡上沿+台山式半年大修(2028)": dict(dnp=merge(VAT_ERO, {2028: -D("6.63")})),
    "R5 核燃料成本+10%(全传导上限)": dict(dnp={y: -FUEL_10 for y in YEARS}),
    "R6a 台山单台EPR全年停运(2028)": dict(dnp={2028: -TS_1Y}),
    "R7a 利率+100bp(自2027)": dict(bp=100),
    "R7b 利率+90bp(同第3章C)": dict(bp=90),
    "M0 基准校准：回落至自下而上上沿": dict(dnp=dnp_model),
}
single = {}
for k, v in single_defs.items():
    r = run(k, v.get("dnp"), v.get("dcx"), v.get("bp", 0))
    single[k] = r


def np_path(r):
    # FY(y) 归母净利 = NP_A[y] + 当年 dnp_total
    return {y: NP_A[y] + r[y]["dnp_total"] for y in YEARS if y in NP_A}


def div_path(r):
    return {y: A["ord_div_paid_yi"][y] + r[y]["ddiv"] for y in YEARS}


def l3_path(r):
    return {y: A["l3_attr_fcfe_yi"][y] + r[y]["dL3_total"] for y in YEARS}


def hk_post_yield_bp(dps):
    return dps * (D(1) - HK_TAX) / H_PX_CNY * D(10000)


def summarize(r):
    npp, dvp, l3p = np_path(r), div_path(r), l3_path(r)
    peak_y = max(YEARS, key=lambda y: r[y]["lev"])
    turn = next((y for y in YEARS if l3p[y] >= 0), None)
    cover = next((y for y in YEARS if l3p[y] >= dvp[y]), None)
    ext_2730 = sum((dvp[y] - l3p[y] for y in range(2027, 2031)), D(0))
    return dict(
        np={y: q(npp[y]) for y in YEARS if y in npp},
        div_paid={y: q(dvp[y]) for y in YEARS},
        dps={y: q(dvp[y] / SHARES, 4) for y in YEARS},
        hk_post_yield_pct={y: q(hk_post_yield_bp(dvp[y] / SHARES) / D(100), 2) for y in YEARS},
        l3={y: q(l3p[y]) for y in YEARS},
        lev={y: q(r[y]["lev"]) for y in YEARS},
        peak_lev=q(r[peak_y]["lev"]), peak_year=peak_y,
        breach70=[y for y in YEARS if r[y]["lev"] >= LEV_LINE],
        l3_turn_year=turn, l3_cover_div_year=cover,
        ext_funding_2027_2030=q(ext_2730),
        cum_l3_2027_2030=q(sum((l3p[y] for y in range(2027, 2031)), D(0))),
        cum_np_2027_2030=q(sum((npp[y] for y in range(2027, 2031)), D(0))),
        min_dps_paid_2028_2032=q(min(dvp[y] / SHARES for y in range(2028, 2032)), 4),
        payout_needed_to_hold_dps_0086=q(max(HOLD_DIV / npp[y] for y in range(2027, 2031)) * 100, 1),
    )


def delta_vs_base(r):
    b = SHOCKS["base"]
    npb, dvb, l3b = np_path(b), div_path(b), l3_path(r if False else b)
    npr, dvr, l3r = np_path(r), div_path(r), l3_path(r)
    peak_b = max(b[y]["lev"] for y in YEARS)
    peak_r = max(r[y]["lev"] for y in YEARS)
    d_np_cum = sum((npr[y] - npb[y] for y in range(2027, 2031)), D(0))
    d_l3_cum = sum((l3r[y] - l3b[y] for y in range(2027, 2031)), D(0))
    d_dps_2031 = (dvr[2031] - dvb[2031]) / SHARES
    d_dps_2030 = (dvr[2030] - dvb[2030]) / SHARES
    worst = min(((dvr[y] - dvb[y]) / SHARES, y) for y in range(2028, 2032))
    worst_bp = hk_post_yield_bp(worst[0])
    return dict(
        worst_year_dps_bp=q(worst_bp, 1), worst_year=worst[1],
        d_np_2030=q(npr[2030] - npb[2030]), d_np_cum_2027_2030=q(d_np_cum),
        d_l3_cum_2027_2030=q(d_l3_cum), d_lev_2030_pp=q(r[2030]["lev"] - b[2030]["lev"]),
        d_peak_lev_pp=q(peak_r - peak_b),
        peak_lev=q(peak_r),
        d_dps_paid2031=q(d_dps_2031, 4), d_hk_post_bp_paid2031=q(hk_post_yield_bp(d_dps_2031), 1),
        d_dps_paid2030=q(d_dps_2030, 4), d_hk_post_bp_paid2030=q(hk_post_yield_bp(d_dps_2030), 1),
    )


single_out = {k: delta_vs_base(r) for k, r in single.items()}

# ---- 3×3 联合网格
TARIFFS = {"-2分": D("-2"), "0": D(0), "+2分": D("2")}
CAPEXS = {"低(A×95%)": CAPEX_L, "基准(第3章A)": CAPEX_M, "高(第3章C路径)": CAPEX_H}
grid = {}
for tn, tv in TARIFFS.items():
    for cn, cv in CAPEXS.items():
        r = run(f"grid|{tn}|{cn}", tariff_shock(tv), cv)
        s = summarize(r)
        s.update(delta_vs_base(r))
        grid[f"{tn}|{cn}"] = s

# ---- 极端叠加 & 绿灯
extreme_dnp = merge(tariff_shock(-2), {2028: -TS_1Y}, VAT_ERO, {y: -FUEL_10 for y in YEARS})
rx = run("extreme", extreme_dnp, CAPEX_H, 90)
extreme = summarize(rx); extreme.update(delta_vs_base(rx))
rg = run("green", merge(tariff_shock(2)), CAPEX_L, -50)
green = summarize(rg); green.update(delta_vs_base(rg))
# 仅复现第 3 章 C（引擎自身 R 的比较基线）
ch3C = dict(lev={y: q(C["est_lev_pct"][y]) for y in YEARS},
            l3={y: q(C["l3_attr_fcfe_yi"][y]) for y in YEARS})

# ---- 70% 红线反解（二分法）
def bisect(fn, lo, hi, it=60):
    lo, hi = D(lo), D(hi)
    for _ in range(it):
        mid = (lo + hi) / 2
        if fn(mid):
            hi = mid
        else:
            lo = mid
    return hi


def peak_of(r):
    return max(r[y]["lev"] for y in YEARS)


def run_silent(dnp=None, dcx=None, bp=0):
    return engine(dnp or {}, dcx or {}, D(bp))


thr = {}
# 仅电价（所有年份持续下行 x 分）
x = bisect(lambda m: peak_of(run_silent(tariff_shock(-m))) >= LEV_LINE, 0, 80)
thr["tariff_only_fen"] = q(x)
x_low = bisect(lambda m: peak_of(run_silent(tariff_shock(-m, S_LOW))) >= LEV_LINE, 0, 200)
thr["tariff_only_fen_low_exposure"] = q(x_low)
# 仅 Capex（A 路径整体放大 k）
k = bisect(lambda m: peak_of(run_silent(None, {y: m * A["capex_yi"][y] for y in YEARS})) >= LEV_LINE, 0, 3)
thr["capex_only_scale"] = q(k * 100, 1)
# 仅利率
bpx = bisect(lambda m: peak_of(run_silent(None, None, m)) >= LEV_LINE, 0, 2000)
thr["rate_only_bp"] = q(bpx, 0)
# -2 分 + 造价放大 k
k2 = bisect(lambda m: peak_of(run_silent(tariff_shock(-2), {y: m * A["capex_yi"][y] for y in YEARS})) >= LEV_LINE, 0, 3)
thr["tariff_minus2_plus_capex_scale"] = q(k2 * 100, 1)
# -2 分 + 利率 +bp
b2 = bisect(lambda m: peak_of(run_silent(tariff_shock(-2), None, m)) >= LEV_LINE, 0, 2000)
thr["tariff_minus2_plus_rate_bp"] = q(b2, 0)
# DPS 维持线：45% 派息率下，使 FY27–FY30 任一年 DPS < 0.086 所需的持续电价降幅
def min_np(r):
    return min(NP_A[y] + r[y]['dnp_total'] for y in range(2027, 2031))


thr['tariff_dps_floor_fen'] = q(bisect(lambda m: min_np(run_silent(tariff_shock(-m))) * PAYOUT < HOLD_DIV, 0, 40))
thr['tariff_dps_floor_fen_low_exposure'] = q(bisect(lambda m: min_np(run_silent(tariff_shock(-m, S_LOW))) * PAYOUT < HOLD_DIV, 0, 40))

# 静态闭式：2028 年末距 70% 缓冲
head = {}
for y in (2028, 2029, 2030):
    Ay, Ly = A["est_assets_yi"][y], A["est_liab_yi"][y]
    head[y] = dict(
        cash_drain_x=q(D("0.7") * Ay - Ly),                         # 纯现金缺口（权益同减）
        debt_funded_assets_x=q((D("0.7") * Ay - Ly) / D("0.3")),    # 债务融资新增资产
    )
thr["static_headroom_by_year"] = head

# ---- 同量纲对比（取 2030 派发 DPS 与 2031 派发 DPS）
unit_cmp = {k: single_out[k] for k in
            ["R1a 电价 -1分(自2027)", "R7a 利率+100bp(自2027)", "R6a 台山单台EPR全年停运(2028)",
             "R5 核燃料成本+10%(全传导上限)", "R2a 造价 +10%(按A路径放大)"]}
r1pct = run("capex+1%", None, CAPEX_1PCT)
unit_cmp["R2c 造价 +1%"] = delta_vs_base(r1pct)

# ---- 2026Q4 单季观察哨
q4 = dict(
    np_fy26e=q(NP_A[2026]), np_9m26="96.03", np_q4_implied=q(NP_A[2026] - D("96.03")),
    ocf_fy26e=q(A["cas_ocf_yi"][2026]), ocf_9m26="265.67", ocf_q4_implied=q(A["cas_ocf_yi"][2026] - D("265.67")),
    capex_fy26e=q(A["capex_yi"][2026]), capex_9m26="377.23", capex_q4_implied=q(A["capex_yi"][2026] - D("377.23")),
    l3_fy26e=q(A["l3_attr_fcfe_yi"][2026]), l3_9m26="-257.56",
    l3_q4_implied=q(A["l3_attr_fcfe_yi"][2026] + D("257.56")),
    liab_fy26e=q(A["est_liab_yi"][2026]), liab_q3_pf=q(LIAB_PF_Q3),
    lev_fy26e=q(A["est_lev_pct"][2026]), lev_q3_pf="67.27", lev_q3_reported="68.08",
)
q4["liab_bridge_residual"] = q(A["est_liab_yi"][2026] - LIAB_PF_Q3 + A["l3_attr_fcfe_yi"][2026] + D("257.56"))

# ---- 港股通口径基准路径
hk_base = {y: dict(div=q(A["ord_div_paid_yi"][y]), dps=q(A["ord_div_paid_yi"][y] / SHARES, 4),
                   post_yield_pct=q(hk_post_yield_bp(A["ord_div_paid_yi"][y] / SHARES) / D(100), 2))
           for y in range(2026, 2033)}
hk_fx = dict(
    fx_plus5=q(D("0.0239") / D("1.05") * D(100), 2),   # 注：ch2 已核，此处仅复核方向
    static_post_yield=q(D("0.086") * (D(1) - HK_TAX) / H_PX_CNY * D(100), 2),
    fx_plus5_yield=q(D("0.086") * (D(1) - HK_TAX) / (H_PX_CNY * D("1.05")) * D(100), 2),
    fx_minus5_yield=q(D("0.086") * (D(1) - HK_TAX) / (H_PX_CNY * D("0.95")) * D(100), 2),
    px_1211_hkd="3.340", fx_1211="0.8526",
    static_post_yield_1211=q(D("0.086") * (D(1) - HK_TAX) / (D("3.340") * D("0.8526")) * D(100), 2),
)

# ---- 造价超支投产后（2031+）稳态传导：折旧(1/40)+费用化利息(2.30%)，税率取 20%，归母比例取 82.77%
OVERRUN_ABS = D("0.10") * D("2492.15")
ss_pre = OVERRUN_ABS * (D(1) / D(40) + R_INC)
ss_np = ss_pre * (D(1) - D("0.20")) * D("0.8277")
overrun_ss = dict(overrun_abs_yi=q(OVERRUN_ABS), ss_pretax_yi=q(ss_pre), ss_attr_np_yi=q(ss_np),
                  ss_dps=q(ss_np * PAYOUT / SHARES, 4),
                  ss_post_yield_bp=q(hk_post_yield_bp(ss_np * PAYOUT / SHARES), 1))

# ---- 现价(2.8817 元)对应的压力情景 PE / 税后息率（同一 NP 的两种读法，不可相加）
def pe_row(r, label):
    npp = np_path(r)
    return dict(label=label,
                pe={y: q(H_PX_CNY / (npp[y] / SHARES), 1) for y in (2027, 2028, 2030)},
                eps={y: q(npp[y] / SHARES, 4) for y in (2027, 2028, 2030)})


pe_table = [pe_row(SHOCKS["base"], "第3章基准(0分·A)"),
            pe_row(SHOCKS["grid|-2分|基准(第3章A)"], "-2分·A"),
            pe_row(SHOCKS["grid|-2分|高(第3章C路径)"], "-2分·高Capex"),
            pe_row(SHOCKS["extreme"], "极端叠加"),
            pe_row(SHOCKS["green"], "绿灯组合")]

# ---- 存量核心 FCFE 对普通股分红的覆盖（以 FY25 存量核心 162.92 亿为静态锚，仅扣存量冲击；不计新机组运营现金，偏保守）
CORE_FY25 = D("162.92")
core_shock_2028 = (S_EXIST * D(2)) + TS_1Y + abs(VAT_ERO[2028]) + FUEL_10 + D("0.009") * FLOAT_BANK_26H1
core = dict(core_fy25=str(CORE_FY25), shocks_2028=q(core_shock_2028), core_after_2028=q(CORE_FY25 - core_shock_2028),
            div_paid_2029_extreme=q(div_path(SHOCKS["extreme"])[2029]),
            cover_x=q((CORE_FY25 - core_shock_2028) / div_path(SHOCKS["extreme"])[2029], 2),
            cover_vs_fy25_declared_x=q((CORE_FY25 - core_shock_2028) / D("43.43"), 2))

# ---- 尾部示意：阳江 6 台（61.72% 权益）同基地停运半年；参数沿用第 2/5 章（含税 0.4153 → 不含税；可变成本 0.0526+0.0239；CIT 25%）
YJ_KWH = D("498.76") / D(2)
YJ_MARGIN = D("0.4153") / D("1.13") - (D("0.0526") + D("0.0239"))
yj_np = YJ_KWH * YJ_MARGIN * (D(1) - D("0.25")) * D("0.6172")
yj = dict(half_year_kwh_yi=q(YJ_KWH), margin_per_kwh=q(YJ_MARGIN, 4), attr_np_loss_yi=q(yj_np),
          post_yield_bp=q(hk_post_yield_bp(yj_np * D("0.4447") / SHARES), 1))
thr_extra = dict(capex_only_extra_cum_2027_2030_yi=q(k * sum((A["capex_yi"][y] for y in range(2027, 2031)), D(0))),
                 a_capex_sum_2027_2030=q(sum((A["capex_yi"][y] for y in range(2027, 2031)), D(0))))

# ---------------------------------------------------------------- 5 断言（复核口径）
assert abs(S_EXIST - D("4.84")) < D("0.01"), S_EXIST
assert abs(NP_A[2026] - D("118")) < D("0.001") and abs(NP_A[2031] - D("215")) < D("0.001")
# 引擎一致性：-2 分 + 0 与 -2 分 -> 单调
assert single["R1b 电价 -2分(自2027)"][2030]["lev"] > base[2030]["lev"]
assert single["R1c 电价 +2分(自2027)"][2030]["lev"] < base[2030]["lev"]
# 对称性（一阶）
d_minus = base[2030]["lev"] - single["R1c 电价 +2分(自2027)"][2030]["lev"]
d_plus = single["R1b 电价 -2分(自2027)"][2030]["lev"] - base[2030]["lev"]
assert abs(d_minus - d_plus) / d_plus < D("0.15")
# 第 3 章 B 在不计增量利息时被引擎复现（replicate 已断言），这里量化补计利息后的差异
b_with_int = run_silent(None, CAPEX_B)
b_no_int = engine({}, CAPEX_B, r_inc=D(0))
b_int_gap = {y: q(b_with_int[y]["dL3_total"] - b_no_int[y]["dL3_total"]) for y in YEARS}
assert all(abs(b_no_int[y]["lev"] - B["est_lev_pct"][y]) < D("0.006") for y in YEARS), "B 路径 Capex-only 复现失败"
assert all(abs(b_no_int[y]["dL3_total"] - (B["l3_attr_fcfe_yi"][y] - A["l3_attr_fcfe_yi"][y])) < D("0.02") for y in YEARS)

# ---------------------------------------------------------------- 6 命名校验清单（写入 JSON，失败即 raise）
CHECKS = []


def chk(name, cond):
    CHECKS.append((name, bool(cond)))


for nm, rows in rep.items():
    for r_ in rows:
        y_ = r_["year"]
        chk(f"复现第3章情景{nm} {y_} 负债率", abs(D(r_["lev_model"]) - D(r_["lev_ch3"])) <= D("0.01"))
        chk(f"复现第3章情景{nm} {y_} 负债", abs(D(r_["liab_model"]) - D(r_["liab_ch3"])) <= D("0.02"))
        chk(f"复现第3章情景{nm} {y_} 资产", abs(D(r_["assets_model"]) - D(r_["assets_ch3"])) <= D("0.02"))
        chk(f"复现第3章情景{nm} {y_} 分红", abs(D(r_["div_model"]) - D(r_["div_ch3"])) <= D("0.02"))
for y_ in YEARS:
    chk(f"零冲击基线=第3章A {y_}", abs(base[y_]["lev"] - A["est_lev_pct"][y_]) < D("0.006"))
    chk(f"第3章B(Capex-only,无增量利息)复现 {y_}", abs(b_no_int[y_]["lev"] - B["est_lev_pct"][y_]) < D("0.006"))
chk("S_exist≈第2章4.84", abs(S_EXIST - D("4.84")) < D("0.01"))
chk("FY26E反推=118.00", NP_A[2026] == D("118"))
chk("FY31E反推=215.00", NP_A[2031] == D("215"))
cum_l3_26_30 = A["l3_attr_fcfe_yi"][2026] + sum((A["l3_attr_fcfe_yi"][y_] for y_ in range(2027, 2031)), D(0))
chk("2026–2030累计L3=第4章-926.90", cum_l3_26_30 == D("-926.90"))
chk("2026Q4桥接残差=7.00(转债强赎后负债口径)", q4["liab_bridge_residual"] == "7.00")
chk("电价对称性一阶(±2分)", abs(d_minus - d_plus) / d_plus < D("0.15"))
for cn in CAPEXS:
    pk = [D(grid[f"{tn}|{cn}"]["peak_lev"]) for tn in TARIFFS]      # -2, 0, +2
    chk(f"网格单调(Capex={cn})：电价越低峰值杠杆越高", pk[0] >= pk[1] >= pk[2])
for tn in TARIFFS:
    pk = [D(grid[f"{tn}|{cn}"]["peak_lev"]) for cn in CAPEXS]      # 低,基准,高
    chk(f"网格单调(电价={tn})：Capex越高峰值杠杆越高", pk[0] <= pk[1] <= pk[2])
chk("3x3网格无任一格≥70%", all(not grid[k_]["breach70"] for k_ in grid))
chk("极端叠加破70%", len(extreme["breach70"]) > 0)
chk("极端叠加杠杆≥第3章C(同向更重)", all(D(extreme["lev"][y_]) >= C["est_lev_pct"][y_] for y_ in YEARS))
chk("绿灯组合峰值杠杆<基准", D(green["peak_lev"]) < D(summarize(base)["peak_lev"]))
chk("自下而上上沿2027≈基准(差<1亿)", abs(BU[2027]["gap_vs_hi"]) < D(1))
chk("利率+100bp 2027年现金成本≈33.25×(3399/3325)", abs(single["R7a 利率+100bp(自2027)"][2027]["C_t"] - D("33.25") * (D("3324.65") + (D("4147") - LIAB_PF_Q3)) / D("3324.65")) < D("0.01"))
chk("第3章C的+90bp 2027年现金≈30(第3章口径)", abs(single["R7b 利率+90bp(同第3章C)"][2027]["C_t"] - D(30)) < D("1.0"))
failed = [n_ for n_, ok in CHECKS if not ok]
assert not failed, failed

result = dict(
    as_of="2026-12-11", price_anchor="2026-12-08",
    anchors=dict(h_px_cny=str(H_PX_CNY), shares_yi=str(SHARES), payout=str(PAYOUT), r_inc=str(R_INC),
                 k_np_per_cash_interest=q(K_NP, 4), float_bank_26h1=str(FLOAT_BANK_26H1)),
    replicate_ch3=rep,
    np_base_fy={y: q(NP_A[y]) for y in range(2025, 2032)},
    S_exposure=dict(S_exist=q(S_EXIST, 4),
                    S_high={y: q(S_HIGH[y], 3) for y in YEARS},
                    S_low={y: q(S_LOW[y], 3) for y in YEARS},
                    S_all_upper={y: q(S_ALLUP[y], 3) for y in YEARS}),
    bottom_up={y: {k: q(v, 2) for k, v in BU[y].items()} for y in BU},
    single_factor={k: v for k, v in single_out.items()},
    single_factor_paths={k: summarize(single[k]) for k in single},
    grid=grid, extreme=extreme, green=green, ch3C_reference=ch3C,
    thresholds=thr, unit_compare=unit_cmp,
    ch3_B_missing_incremental_interest_dL3=b_int_gap,
    base_summary=summarize(base), hk_base=hk_base, hk_fx=hk_fx, q4_sentinel=q4,
    delay_batch30=dict(mw_eq=q(batch30_mw_eq), np2030=q(delay_np[2030]), cap_interest=q(delay_cap[2030]),
                       budget=q(budget30)),
    fuel10_np=q(FUEL_10), overrun_steady_state=overrun_ss, pe_table=pe_table, core_cover=core, checks=dict(total=len(CHECKS), passed=len(CHECKS) - len(failed), failed=failed), yangjiang_tail=yj, thr_extra=thr_extra,
)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1, default=str)
print("OK ->", OUT)
if len(sys.argv) > 1 and sys.argv[1] == "show":
    print(json.dumps(result, ensure_ascii=False, indent=1, default=str))
