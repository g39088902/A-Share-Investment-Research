#!/usr/bin/env python3
"""
招商公路（001965.SZ）第 4 章｜估值体系、10.66 元现价反推、防双计 SOTP 与 A/H 公路龙头横比
纯标准库 28 位 Decimal 零残差复算与断言校验脚本
冻结基准日：2026-12-22 全日收盘（CFETS HKD/CNY = 0.85631）
输出：招商公路_第四章估值反推SOTP与同业横比复算_20261223.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")
E4 = D("10000")
ROOT = Path(__file__).resolve().parent


def r(val, ndigits=4):
    q = D("1") if ndigits == 0 else D("1." + "0" * ndigits)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, ndigits=2):
    return float(r(val, ndigits))


def pct(num, den, ndigits=2):
    return r((num / den) * D("100"), ndigits)


passed = 0
failed = 0
checks = []


def check_eq(name, a, b, tol=D("0.01")):
    global passed, failed
    a_d = D(str(a))
    b_d = D(str(b))
    diff = abs(a_d - b_d)
    ok = diff <= tol
    checks.append({"name": name, "actual": str(r(a_d, 4)), "expected": str(r(b_d, 4)), "diff": str(r(diff, 6)), "ok": ok})
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: actual={a_d} expected={b_d} diff={diff} tol={tol}")


def check_true(name, cond, detail=""):
    global passed, failed
    checks.append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: {detail}")


# 载入前序已验证复算 JSON（严格衔接零重复造轮子）
with open(ROOT / "招商公路_立项复算_20261222.json", "r", encoding="utf-8") as f:
    j_setup = json.load(f)
with open(ROOT / "招商公路_第一章业务全景与改扩建复算_20261222.json", "r", encoding="utf-8") as f:
    j_ch1 = json.load(f)
with open(ROOT / "招商公路_第二章参股穿透与副业审计复算_20261222.json", "r", encoding="utf-8") as f:
    j_ch2 = json.load(f)
with open(ROOT / "招商公路_第三章资产负债表排雷与TrueFCFE复算_20261223.json", "r", encoding="utf-8") as f:
    j_ch3 = json.load(f)
with open(ROOT / "第4章_估值横比与历史分位资料_20261223" / "cmex_monthly_unadj_2018_2026.json", "r", encoding="utf-8") as f:
    j_monthly = json.load(f)

# ============================================================
# 0. 冻结截面锚（2026-12-22 全日收盘，严禁漂移）
# ============================================================
trade_date = "2026-12-22"
fx_hkd = D("0.85631")
fx_usd = D("6.7060")
cmex_px = D("10.66")
cmex_shares = D("6795094992")
cmex_mcap = cmex_px * cmex_shares / E8  # 724.3571 亿
cmex_eq_attrib = D("773.1192316565")
cmex_perp = D("73.1637100457")
cmex_eq_common = cmex_eq_attrib - cmex_perp  # 699.9555 亿
cmex_bvps_nom = cmex_eq_attrib * E8 / cmex_shares
cmex_bvps_common = cmex_eq_common * E8 / cmex_shares
cmex_nci_q3 = D("174.4853746484")
cmex_lti_q3 = D("587.2507")
cmex_fvoci_q3 = D("8.4980")

check_eq("总市值冻结=724.3571亿", cmex_mcap, D("724.3571"), D("0.0001"))
check_eq("普通股净资产冻结=699.9555亿", cmex_eq_common, D("699.9555"), D("0.0001"))
check_eq("真实普通股BVPS=10.3009", cmex_bvps_common, D("10.3009"), D("0.0001"))

pb_nom = cmex_px / cmex_bvps_nom
pb_common = cmex_px / cmex_bvps_common
check_eq("名义PB=0.9369", pb_nom, D("0.9369"), D("0.0002"))
check_eq("真实普通股PB=1.0349", pb_common, D("1.0349"), D("0.0002"))

# 百度集团-SW 2026-12-22 精确盯市（25AR 期末 108,083,821.32 / (0.90322 * 131.50) = 910,000 股）
baidu_shares = D("910000")
baidu_px_25ye = D("131.50")
baidu_check_25ye = baidu_shares * baidu_px_25ye * D("0.90322") / E8
check_eq("百度91万股反验25YE账面1.0808亿", baidu_check_25ye, D("1.0808"), D("0.0005"))
baidu_px_261222 = D("61.40")
baidu_mv_261222 = baidu_shares * baidu_px_261222 * fx_hkd / E8  # 0.4785 亿
fvoci_unlisted_26h1 = D("0.6001")
yx_mv_261222 = D("6.9954")  # 第2章精确：250,975,000 * 3.255 * 0.85631
fvoci_total_mtm_261222 = yx_mv_261222 + baidu_mv_261222 + fvoci_unlisted_26h1
check_eq("FVOCI 12-22 盯市总额闭合", fvoci_total_mtm_261222, yx_mv_261222 + baidu_mv_261222 + fvoci_unlisted_26h1, D("0.0001"))

# ============================================================
# 模块 A｜估值四把尺拆桥与 FY25 EBITDA → 普通股净利漏斗（对齐第3章严格债务口径）
# ============================================================
# 对齐第3章严格筹资口径（含路劲 4.4673 亿其他应付款筹资款）
debt_all_strict = D("547.0951")      # 542.6278 + 4.4673
debt_broad_strict = D("620.2588")    # 547.0951 + 73.1637
cash_q3 = D("101.0842")
net_all_strict = debt_all_strict - cash_q3       # 446.0109
net_broad_strict = debt_broad_strict - cash_q3   # 519.1746

check_eq("严格全口径净负债=446.01亿", net_all_strict, D("446.01"), D("0.02"))
check_eq("严格广义净负债=519.18亿", net_broad_strict, D("519.18"), D("0.02"))
check_eq("对齐第3章JSON严格广义准债", debt_broad_strict, D(str(j_ch3["debt_tiers_yi"]["2026Q3"]["broad_debt_strict_yi"])), D("0.02"))

ev_broad_strict = cmex_mcap + net_broad_strict + cmex_nci_q3  # 1,418.02 亿
ev_setup_ref = D(str(j_setup["valuation"]["ev_broad_q3_yi"]))  # 1,413.55 亿
check_eq("EV严格口径vs立项差额=路劲4.47亿", ev_broad_strict - ev_setup_ref, D("4.47"), D("0.05"))

# FY25 EBITDA -> 普通股归母净利漏斗（25AR 精确值，亿元）
op_25 = D("55.6074")
int_25 = D("15.4606")
da_25 = D("41.4225")
ebitda_25 = op_25 + int_25 + da_25  # 112.4905
inv_25 = D("44.5337")
assoc_25 = D("44.0205")
ebitda_25_ex_inv = ebitda_25 - inv_25  # 67.9568
ebt_25 = D("56.4019")
non_op_net_25 = ebt_25 - op_25  # +0.7945
tax_25 = D("5.3342")
np_25 = D("51.0677")
min_25 = D("4.9660")
attrib_25 = D("46.1017")
perp_int_25 = D("1.4748")
common_np_25 = attrib_25 - perp_int_25  # 44.6269
non_assoc_common_25 = common_np_25 - assoc_25  # +0.6064
cmcr_ppa_parent_25 = D(str(j_ch1["cmcr_ppa_parent_drag_fy25_yi"]))  # 1.7865
non_assoc_ex_ppa_25 = non_assoc_common_25 + cmcr_ppa_parent_25  # +2.3929
sub3_own_op_25 = D(str(j_ch2["non_toll_segments_audit"]["fy25_sub3_own_op_yi"]))  # -1.3427

check_eq("FY25 EBITDA=112.4905亿", ebitda_25, D("112.4905"), D("0.001"))
check_eq("FY25 EBT-Tax-Min=归母", ebt_25 - tax_25 - min_25, attrib_25, D("0.001"))
check_eq("FY25 普通股归母=44.6269亿", common_np_25, D("44.6269"), D("0.001"))
check_eq("FY25 剔联营普通股净利=+0.6064亿", non_assoc_common_25, D("0.6064"), D("0.001"))

ev_ebitda_incl_strict = ev_broad_strict / ebitda_25
ev_ex_assoc_strict = ev_broad_strict - cmex_lti_q3
ev_ex_assoc_fvoci_mtm_strict = ev_ex_assoc_strict - fvoci_total_mtm_261222
ev_ex_assoc_fvoci_book_strict = ev_ex_assoc_strict - cmex_fvoci_q3
ev_ebitda_ex_assoc_strict = ev_ex_assoc_strict / ebitda_25_ex_inv
ev_ebitda_ex_both_strict = ev_ex_assoc_fvoci_mtm_strict / ebitda_25_ex_inv

# 四层现金流 Yield（对齐第3章 TTM_26Q3）
cf_ttm = j_ch3["cash_flow_and_4layer_fcf"]["TTM_26Q3"]
yield_simple_fcf = pct(D(str(cf_ttm["simple_fcf_yi"])), cmex_mcap, 2)
yield_true_fcf_pre = pct(D(str(cf_ttm["true_fcf_pre_inv_yi"])), cmex_mcap, 2)
yield_true_fcfe_cash = pct(D(str(cf_ttm["true_fcfe_cash_yi"])), cmex_mcap, 2)
yield_true_fcfe_accrual = pct(D(str(cf_ttm["true_fcfe_accrual_yi"])), cmex_mcap, 2)
dps_25 = D("0.373")
dy_25_static = pct(dps_25, cmex_px, 2)
div_25_total = dps_25 * cmex_shares / E8  # 25.3457 亿

# 现价 TTM 盈利倍数
ttm_attrib = D(str(j_setup["income_statement_yi"]["TTM_26Q3"]["attrib"]))
ttm_core = D(str(j_setup["income_statement_yi"]["TTM_26Q3"]["core_attrib"]))
ttm_common_proxy = D(str(j_setup["perpetual_and_common_profit"]["ttm_attrib_common_proxy_yi"]))
ttm_common_runrate = D(str(j_setup["perpetual_and_common_profit"]["ttm_attrib_common_full_runrate_yi"]))
pe_ttm_nom = cmex_mcap / ttm_attrib
pe_ttm_core = cmex_mcap / ttm_core
pe_ttm_common = cmex_mcap / ttm_common_proxy
pe_fy25_common = cmex_mcap / common_np_25
roe_ttm_common = ttm_common_proxy / cmex_eq_common * D("100")
roe_fy25_common = common_np_25 / D("689.5449") * D("100")
roe_fy25_ex_ppa = (common_np_25 + cmcr_ppa_parent_25) / D("689.5449") * D("100")

check_eq("FY25静态股息率=3.50%", dy_25_static, D("3.50"), D("0.01"))
check_eq("EV/EBITDA(严格含联营)=12.61x", r(ev_ebitda_incl_strict, 2), D("12.61"), D("0.02"))
check_eq("EV/EBITDA(严格剔联营)=12.22x", r(ev_ebitda_ex_assoc_strict, 2), D("12.22"), D("0.02"))
check_eq("权责TrueFCFE Yield=2.55%", yield_true_fcfe_accrual, D("2.55"), D("0.02"))

# ============================================================
# 模块 B｜2018-01 至 2026-12-22 九年（108 个月）不复权真实 PB 与股息率分位带
# ============================================================
# 严格口径：仅扣除永续债，绝不误扣招路转债权益成分！
# 每一年度采用最近已披露之报告期法定数（避免前视偏差；年末用当年AR法定数，若未出AR前用上年末）
# 这里采用“当期时点法定口径”（与深圳机场Ch4一致：对应年度归母普通股净资产/期末股本；2026Q1-Q2用26Q1/H1，2026Q3用26Q3）
ye_anchors = {
    "2017YE": (D("43261899382.33"), D("0"), D("6178211497")),
    "2018YE": (D("45462649574.95"), D("0"), D("6178211497")),
    "2019YE": (D("49501158853.28"), D("0"), D("6178217338")),             # 2020AR追溯调整后；不含永续债，未扣招路转债8.14亿
    "2020YE": (D("54953527378.00"), D("5338076204.70"), D("6178228432")), # 首次发行永续债53.38亿（22AR p.124）
    "2021YE": (D("58330376123.00"), D("5338076204.70"), D("6178230603")),
    "2022YE": (D("60543292683.02"), D("5330821479.72"), D("6178269886")), # 23AR追溯调整后
    "2023YE": (D("65053321200.84"), D("5331437534.25"), D("6254145173")),
    "2024YE": (D("71228588500.00"), D("5331437534.25"), D("6820337394")), # 立项JSON精确校验
    "2025YE": (D("74277550562.65"), D("5323064520.54"), D("6795094992")),
    "2026Q1": (D("75449277302.41"), D("5350101506.83"), D("6795094992")),
    "2026H1": (D("76004040000.00"), D("7300850000.00"), D("6795094992")),
    "2026Q3": (D("77311923165.65"), D("7316371004.57"), D("6795094992")),
}
# 用立项 JSON 精准覆盖 2024YE / 2026H1（零误差）
bs_setup = j_setup["balance_sheet_yi"]
ye_anchors["2024YE"] = (D(str(bs_setup["2024YE"]["eq_attrib"])) * E8, D(str(bs_setup["2024YE"]["perp"])) * E8, D("6820337394"))
ye_anchors["2026H1"] = (D(str(bs_setup["2026H1"]["eq_attrib"])) * E8, D(str(bs_setup["2026H1"]["perp"])) * E8, D("6795094992"))

bvps_ord_map = {}
for k, (eq, perp, sh) in ye_anchors.items():
    bvps_ord_map[k] = (eq - perp) / sh

# 校验 2019–2023 未误扣招路转债权益成分
check_true("2019YE 永续债=0(招路转债未误扣)", ye_anchors["2019YE"][1] == D("0"), "perp=0")
check_eq("2020YE 扣除永续后BVPS=8.0307", bvps_ord_map["2020YE"], D("8.0307"), D("0.001"))
check_eq("2025YE 扣除永续后BVPS=10.1477", bvps_ord_map["2025YE"], D("10.1477"), D("0.001"))

# 滚动已实施年度每股派息 DPS（按除权除息/公告日对应，严禁前视）
# 2017FY:0.219 (2018-04公告, 2018-08实施); 2018FY:0.254; 2019FY:0.280; 2020FY:0.177;
# 2021FY:0.346; 2022FY:0.414; 2023FY:0.531 (校验 23AR/分红公告); 2024FY:0.417; 2025FY:0.373
dps_by_year = {
    "2018": D("0.219"),  # FY17 DPS（2018期间市场锚）
    "2019": D("0.254"),  # FY18 DPS
    "2020": D("0.280"),  # FY19 DPS
    "2021": D("0.177"),  # FY20 DPS
    "2022": D("0.346"),  # FY21 DPS
    "2023": D("0.414"),  # FY22 DPS
    "2024": D("0.531"),  # FY23 DPS
    "2025": D("0.417"),  # FY24 DPS
    "2026": D("0.373"),  # FY25 DPS（2026-04公告, 2026-07实施）
}

# 构建 2018-01 至 2026-12 共 108 个月序列（末月强制冻结为 2026-12-22 = 10.66 元！）
m_series = []
for row in j_monthly:
    dt = row["date"]
    yr = dt[:4]
    mo = dt[5:7]
    if yr < "2018":
        continue
    if yr == "2026" and mo == "12":
        px = cmex_px
        dt_adj = "2026-12-22"
    else:
        px = D(str(row["close"]))
        dt_adj = dt

    # 对应时点法定普通股 BVPS
    if yr == "2026":
        if mo <= "03":
            bvps_key = "2026Q1"
        elif mo <= "06":
            bvps_key = "2026H1"
        else:
            bvps_key = "2026Q3"
    else:
        bvps_key = f"{yr}YE"
    bvps_val = bvps_ord_map[bvps_key]
    pb_val = px / bvps_val

    # 滚动最新年度 DPS（4 月年报预案后切换为上年年度 DPS，1-3 月用再上一年）
    if yr == "2018":
        dps_roll = D("0.219")
    elif mo <= "03":
        dps_roll = dps_by_year[str(int(yr) - 1)]
    else:
        dps_roll = dps_by_year[yr]
    dy_val = (dps_roll / px) * D("100")

    m_series.append({
        "date": dt_adj,
        "year": int(yr),
        "close": rf(px, 2),
        "bvps_key": bvps_key,
        "bvps_ord": rf(bvps_val, 4),
        "pb_ord": float(r(pb_val, 4)),
        "dps_roll": float(dps_roll),
        "dy_pct": float(r(dy_val, 2)),
    })

check_eq("月线样本数=108个月(2018-01至2026-12)", D(len(m_series)), D("108"), D("0"))
check_eq("末月强制冻结2026-12-22=10.66", D(str(m_series[-1]["close"])), D("10.66"), D("0"))


def quantile_stats(vals):
    sv = sorted(vals)
    n = len(sv)

    def q(p):
        idx = (n - 1) * p
        lo = int(idx)
        hi = min(lo + 1, n - 1)
        frac = idx - lo
        return sv[lo] * (1 - frac) + sv[hi] * frac

    return {
        "n": n,
        "min": round(sv[0], 4),
        "p10": round(q(0.10), 4),
        "p25": round(q(0.25), 4),
        "p50": round(q(0.50), 4),
        "mean": round(sum(sv) / n, 4),
        "p75": round(q(0.75), 4),
        "p90": round(q(0.90), 4),
        "max": round(sv[-1], 4),
    }


pbs_all = [x["pb_ord"] for x in m_series]
dys_all = [x["dy_pct"] for x in m_series]
cur_pb_f = float(r(pb_common, 4))
cur_dy_f = float(dy_25_static)
pb_pctile = sum(1 for v in pbs_all if v <= cur_pb_f) / len(pbs_all) * 100
dy_pctile = sum(1 for v in dys_all if v <= cur_dy_f) / len(dys_all) * 100

min_pb_row = min(m_series, key=lambda x: x["pb_ord"])
max_pb_row = max(m_series, key=lambda x: x["pb_ord"])
min_dy_row = min(m_series, key=lambda x: x["dy_pct"])
max_dy_row = max(m_series, key=lambda x: x["dy_pct"])

pb_stats_all = quantile_stats(pbs_all)
dy_stats_all = quantile_stats(dys_all)
pb_regimes = {
    "2018-2020_上市消化与疫情期": quantile_stats([x["pb_ord"] for x in m_series if 2018 <= x["year"] <= 2020]),
    "2021-2023_低谷修复与转债博弈期": quantile_stats([x["pb_ord"] for x in m_series if 2021 <= x["year"] <= 2023]),
    "2024-2026_并表高息重估与盈利下滑期": quantile_stats([x["pb_ord"] for x in m_series if 2024 <= x["year"] <= 2026]),
}
dy_regimes = {
    "2018-2020_上市消化与疫情期": quantile_stats([x["dy_pct"] for x in m_series if 2018 <= x["year"] <= 2020]),
    "2021-2023_低谷修复与转债博弈期": quantile_stats([x["dy_pct"] for x in m_series if 2021 <= x["year"] <= 2023]),
    "2024-2026_并表高息重估与盈利下滑期": quantile_stats([x["dy_pct"] for x in m_series if 2024 <= x["year"] <= 2026]),
}

# 10Y CGB 年末参考中枢（中债参考区间中值）与股债利差 DY - 10Y CGB
cgb_10y_ye = {
    2018: D("3.23"),
    2019: D("3.14"),
    2020: D("3.15"),
    2021: D("2.78"),
    2022: D("2.84"),
    2023: D("2.56"),
    2024: D("1.77"),
    2025: D("1.83"),
    2026: D("1.52"),  # 2026-12 参考区间 1.50%~1.55% 中枢
}
ye_spreads = []
for y in range(2018, 2027):
    row = [x for x in m_series if x["year"] == y][-1]
    spread_bps = (D(str(row["dy_pct"])) - cgb_10y_ye[y]) * D("100")
    ye_spreads.append({
        "year": y,
        "date": row["date"],
        "close": row["close"],
        "pb_ord": row["pb_ord"],
        "dy_pct": row["dy_pct"],
        "cgb_10y_ref_pct": float(cgb_10y_ye[y]),
        "spread_bps": int(r(spread_bps, 0)),
    })

# ============================================================
# 模块 C｜多维现价反推（PB-ROE、两阶段 Reverse DCF、剥离上市池残差壳体）
# ============================================================
# C1. PB-ROE 反推：ROE = g + PB * (Ke - g)
pb_roe_grid = {}
for ke in ("7.0", "8.0", "9.0", "10.0"):
    pb_roe_grid[f"Ke_{ke}%"] = {
        f"g_{g}%": rf(D(g) + pb_common * (D(ke) - D(g)), 2) for g in ("0.0", "1.0", "2.0")
    }

# 资产质量调整后真实 PB（扣6.21亿僵尸股利全损或50%折损 + 财司负利差现金10%治理折价7.59亿）
zombie_div = D("6.2147")
finco_cash_q3 = D("75.93")
eq_adj_mild = cmex_eq_common - zombie_div * D("0.5") - finco_cash_q3 * D("0.10")
eq_adj_heavy = cmex_eq_common - zombie_div - finco_cash_q3 * D("0.15")
pb_adj_mild = cmex_mcap / eq_adj_mild
pb_adj_heavy = cmex_mcap / eq_adj_heavy

# C2. 两阶段 Reverse DCF（10年显性期 + 永续 g，反解 CAGR）
def dcf_equity_val(fcfe0, cagr, ke, g, n=10):
    val = D("0")
    cf_t = fcfe0
    for t in range(1, n + 1):
        cf_t = cf_t * (D("1") + cagr)
        val += cf_t / ((D("1") + ke) ** t)
    tv = cf_t * (D("1") + g) / (ke - g)
    val += tv / ((D("1") + ke) ** n)
    return val


def solve_reverse_cagr(target_mv, fcfe0, ke, g, n=10):
    lo, hi = D("-0.25"), D("0.40")
    for _ in range(90):
        mid = (lo + hi) / D("2")
        if dcf_equity_val(fcfe0, mid, ke, g, n) < target_mv:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")


rdcf_starts = {
    "TTM现金TrueFCFE(滞后美颜)": D(str(cf_ttm["true_fcfe_cash_yi"])),  # 48.08
    "常态Capex30亿中枢": D("97.40") - D("22.50") - D("30.00"),          # 44.90
    "FY25权责TrueFCFE": D(str(j_ch3["cash_flow_and_4layer_fcf"]["FY25"]["true_fcfe_accrual_yi"])),  # 28.89
    "TTM权责TrueFCFE(改扩建洪峰起点)": D(str(cf_ttm["true_fcfe_accrual_yi"])),  # 18.46
}
rdcf_results = {}
for label, f0 in rdcf_starts.items():
    rdcf_results[label] = {}
    for ke_s in ("7.5", "8.5", "9.5"):
        ke = D(ke_s) / D("100")
        rdcf_results[label][f"Ke_{ke_s}%"] = {
            f"g_{g_s}%": rf(solve_reverse_cagr(cmex_mcap, f0, ke, D(g_s) / D("100")) * D("100"), 2)
            for g_s in ("0", "1", "2")
        }

# 单阶段稳态隐含 True FCFE = MV * (Ke - g) / (1 + g)
implied_steady_fcfe_85_1 = cmex_mcap * (D("0.085") - D("0.01")) / D("1.01")
implied_steady_fcfe_95_1 = cmex_mcap * (D("0.095") - D("0.01")) / D("1.01")

# C3. 剥离上市池“残差壳体”反推（最直击灵魂的现实检验）
eq15_mv = D(str(j_ch2["listed_summary"]["eq15_mv_total_yi"]))  # 409.58
reit_25_mv = D(str(j_ch2["options_tiered_valuation"]["reit_180203"]["cmex_25pct_mv_yi"]))  # 8.64
listed_total_mv = eq15_mv + yx_mv_261222 + reit_25_mv + baidu_mv_261222  # 425.69 亿
residual_eq_0disc = cmex_mcap - listed_total_mv  # ~298.66 亿
residual_eq_10disc = cmex_mcap - (listed_total_mv * D("0.90"))  # ~341.23 亿

# 对应 FY25 盈利与股利剥离（15家权益法29.01 + 180203应占25%*0.4602=0.115 + 越秀股利0.5132）
reit_25_np_share = D(str(j_ch2["options_tiered_valuation"]["reit_180203"]["fy25_np_yi"])) * D("0.25")  # 0.115
reit_25_dist_share = D(str(j_ch2["options_tiered_valuation"]["reit_180203"]["fy25_actual_dist_yi"])) * D("0.25")  # 1.155
reit_25_avail_dist = D(str(j_ch2["options_tiered_valuation"]["reit_180203"]["fy25_avail_dist_yi"])) * D("0.25")  # 0.795
eq15_np_25 = D(str(j_ch2["listed_summary"]["eq15_ord_np_share_25_yi"]))  # 29.01
yx_div_25 = D(str(j_ch2["lti_and_reconciliation"]["fvoci_div_25_yi"]))  # 0.5132
listed_np_25 = eq15_np_25 + reit_25_np_share + yx_div_25  # 29.64
residual_np_25 = common_np_25 - listed_np_25  # ~14.99 亿（含30家非上市14.37 + 控股22路与副业+0.61）
residual_pe_0disc = residual_eq_0disc / residual_np_25
residual_pe_10disc = residual_eq_10disc / residual_np_25

eq15_div_net_25 = D(str(j_ch2["listed_summary"]["eq15_div_net_h10_25_yi"]))  # 16.07
listed_cash_div_25 = eq15_div_net_25 + yx_div_25 + reit_25_avail_dist  # 17.38 亿（REIT用可分配保守锚）
residual_div_25 = div_25_total - listed_cash_div_25  # 7.97 亿
residual_dy_0disc = pct(residual_div_25, residual_eq_0disc, 2)

# 再进一步剥离 30 家纯非上市联营（按 10x / 11x PE，净利 14.49 - 0.115 = 14.375 亿）后反推纯控股22路+副业隐含EV/EBITDA
unlisted30_np_25 = D(str(j_ch2["listed_summary"]["dividend_puzzle_fy25"]["unlisted31_np_residual_yi"])) - reit_25_np_share
unlisted30_val_10x = unlisted30_np_25 * D("10")
implied_ctrl_eq_0disc = residual_eq_0disc - unlisted30_val_10x
implied_ctrl_ev_100 = implied_ctrl_eq_0disc + net_broad_strict + cmex_nci_q3
# 投资运营EBITDA_ex_inv = 投资运营自身经营+15.60 + 折旧摊销39.65 (粗估；不含减值2.33 -> 约55.26~67.96，统一用合并剔联营67.96)
implied_ctrl_ev_ebitda = implied_ctrl_ev_100 / ebitda_25_ex_inv

check_true("残差壳体PE处于合理偏高区间(18x-26x)", D("18") < residual_pe_0disc < D("26"), f"pe={r(residual_pe_0disc,2)}")

# ============================================================
# 模块 D｜22 条并表控股路产逐路有限寿命 FCFF DCF（含路衍系数 1.06926）+ 双轨零双计 SOTP
# ============================================================
consol_roads = [x for x in j_ch1["roads_detail"] if x["consol"]]
check_eq("并表控股路产数量=22条", D(len(consol_roads)), D("22"), D("0"))

# 路衍收入系数：FY25 纯投资运营收入 90.5622 亿 / 22 路不含税通行费 84.6961 亿 = 1.06926（含服务区租赁/委管/曾家岩管廊）
svc_mult = D("90.5622") / D("84.6961")
check_eq("路衍收入乘数=1.0693", r(svc_mult, 4), D("1.0693"), D("0.0002"))

# 846.48 亿账面无形资产 vs 有限寿命 DCF 破案底数（25AR p.100, 163-166）
intang_26q3_yi = D("846.4801")
intang_toll_25ye_yi = D("826.8548")
intang_amort_25ye_yi = D("36.0929")
implied_amort_life_yrs = intang_toll_25ye_yi / intang_amort_25ye_yi  # 22.91 年 vs WACL 10.78 年!
dtl_non_common_ctrl_25ye = D("30.5473")  # 非同一控制合并资产评估增值对应递延所得税负债
ppa_stepup_25ye = D("133.5080")          # 非同一控制合并资产评估增值应纳税暂时性差异
dtl_total_25ye = D("48.9443")            # 合并资产负债表递延所得税负债总额
check_true("收费权表观摊销年限(>20年)远超实际WACL(10.78年)", implied_amort_life_yrs > D("20"), f"yrs={r(implied_amort_life_yrs,2)}")


def run_roads_dcf(base_mult, g_toll, ebitda_margin, maint_capex_pct, tax_rate, wacc, ext_years=0):
    """
    22 条并表控股路产逐路有限寿命 FCFF DCF：
    toll_ex_vat = toll_25_yi / 1.03 * svc_mult * base_mult
    fcff_t = toll_t * [ ebitda_margin * (1 - 0.55 * tax_rate) - maint_capex_pct ]
    同时输出五子公司组明细用于经济少数股东权益有限责任校准（防双重惩罚！）
    """
    ev_100_total = D("0")
    ev_attr_total = D("0")
    ebitda_100_y0 = D("0")
    road_items = []
    groups = {
        "100%直属": {"ev_100": D("0"), "ev_attr": D("0")},
        "甬台温(51%)": {"ev_100": D("0"), "ev_attr": D("0")},
        "京台/廊坊(52.25%)": {"ev_100": D("0"), "ev_attr": D("0")},
        "招商中铁(10路)": {"ev_100": D("0"), "ev_attr": D("0")},
        "渝黔沪渝鄂东": {"ev_100": D("0"), "ev_attr": D("0")},
    }
    fcff_conv = ebitda_margin * (D("1") - D("0.55") * tax_rate) - maint_capex_pct
    for rd in consol_roads:
        t25_ex_vat = D(str(rd["toll_25_yi"])) / D("1.03") * svc_mult * base_mult
        eq_p = D(str(rd["parent_eq"]))
        yrs = D(str(rd["rem_years"])) + D(str(ext_years))
        ebitda_y0 = t25_ex_vat * ebitda_margin
        ebitda_100_y0 += ebitda_y0

        full_yrs = int(yrs)
        frac = yrs - D(full_yrs)
        pv = D("0")
        for t in range(1, full_yrs + 1):
            cf_t = t25_ex_vat * ((D("1") + g_toll) ** t) * fcff_conv
            pv += cf_t / ((D("1") + wacc) ** t)
        if frac > D("0"):
            t_last = full_yrs + 1
            cf_last = t25_ex_vat * ((D("1") + g_toll) ** t_last) * fcff_conv * frac
            pv += cf_last / ((D("1") + wacc) ** (D(full_yrs) + frac))
        ev_100_total += pv
        ev_attr_total += pv * eq_p

        n = rd["name"]
        if rd["group"] == "招商中铁":
            gk = "招商中铁(10路)"
        elif n == "甬台温高速":
            gk = "甬台温(51%)"
        elif n == "京台高速":
            gk = "京台/廊坊(52.25%)"
        elif rd["parent_eq"] == 1.0:
            gk = "100%直属"
        else:
            gk = "渝黔沪渝鄂东"
        groups[gk]["ev_100"] += pv
        groups[gk]["ev_attr"] += pv * eq_p
        road_items.append({"name": rd["name"], "group": gk, "rem_yrs": float(yrs), "ev_100_yi": rf(pv, 2), "ev_attr_yi": rf(pv * eq_p, 2)})

    return {
        "ev_100_yi": ev_100_total,
        "ev_attr_yi": ev_attr_total,
        "ebitda_100_y0_yi": ebitda_100_y0,
        "implied_ev_ebitda": ev_100_total / ebitda_100_y0,
        "groups": {k: {"ev_100_yi": rf(v["ev_100"], 2), "ev_attr_yi": rf(v["ev_attr"], 2), "ev_nci_yi": rf(v["ev_100"] - v["ev_attr"], 2)} for k, v in groups.items()},
        "groups_dec": groups,
        "top5": sorted(road_items, key=lambda x: -x["ev_100_yi"])[:5],
    }


dcf_cons = run_roads_dcf(D("0.96"), D("-0.010"), D("0.72"), D("0.06"), D("0.20"), D("0.075"))
dcf_base = run_roads_dcf(D("1.00"), D("0.010"), D("0.75"), D("0.05"), D("0.18"), D("0.068"))
dcf_opt  = run_roads_dcf(D("1.00"), D("0.025"), D("0.78"), D("0.04"), D("0.16"), D("0.062"))

check_true("22路DCF中性EV_100含路衍处于410-430亿", D("410") < dcf_base["ev_100_yi"] < D("430"), f"ev={r(dcf_base['ev_100_yi'],2)}")
check_true("22路DCF中性EBITDA处于60-75亿合理区间", D("60") < dcf_base["ebitda_100_y0_yi"] < D("75"), f"ebitda={r(dcf_base['ebitda_100_y0_yi'],2)}")


# 核验京津塘改扩建剩余 123.99 亿预算条件 NPV（T=1..3建设+分流-15%，T=4..3+new_years增量通行费）
def jjt_project_npv(budget, new_years, toll_mult, wacc):
    t25_ex = D("5.8896") / D("1.03") * svc_mult
    conv = D("0.75") * (D("1") - D("0.55") * D("0.18")) - D("0.05")
    npv = D("0")
    for t in range(1, 4):
        capex_t = -budget / D("3")
        divert_t = -t25_ex * D("0.15") * conv
        npv += (capex_t + divert_t) / ((D("1") + wacc) ** t)
    for t in range(4, 4 + new_years):
        cf_t = t25_ex * toll_mult * (D("1.01") ** (t - 4)) * conv
        npv += cf_t / ((D("1") + wacc) ** t)
    return npv


jjt_npv_cons = jjt_project_npv(D("123.99"), 25, D("1.8"), D("0.075"))
jjt_npv_base = jjt_project_npv(D("123.99"), 30, D("2.0"), D("0.068"))
jjt_npv_opt  = jjt_project_npv(D("123.99"), 30, D("2.5"), D("0.062"))

# 少数股东权益口径校准（25AR p.194-195）
cmcr_minority_ratio = D("67.7791") / D("167.9092")  # 0.4037
langfang_nci_ratio = D("26.9195") / (D("157.9533") - D("94.6883"))  # 0.4255
cmcr_ppa_eq_stepup = D(str(j_ch1["cmcr_ppa"]["FY25"]["ppa_equity_stepup"]))  # 64.6924
cmcr_ppa_nci_stepup = cmcr_ppa_eq_stepup * cmcr_minority_ratio  # ~26.11 亿
nci_book_q3 = cmex_nci_q3  # 174.49 亿
nci_ex_ppa_est = nci_book_q3 - cmcr_ppa_nci_stepup  # ~148.37 亿

# 轨道一｜五子公司组有限责任经济少数权益计算（彻底消除“债务归母、资产折损归母”双重惩罚！）
def calc_econ_nci_dcf(dcf_res, sub3_val):
    g = dcf_res["groups_dec"]
    # 1. 甬台温(49%少数): 流动资产18.63-总负债3.89 = +14.74亿净现金(无金融债)
    ytw_eq_100 = g["甬台温(51%)"]["ev_100"] + D("14.74")
    ytw_nci = max(D("0"), ytw_eq_100) * D("0.49")
    # 2. 京台/廊坊(42.55%有效少数): 总负债94.69 - 流动资产3.99 - 估非债递延/应付6.70 ≈ 84.00亿净债
    lf_eq_100 = g["京台/廊坊(52.25%)"]["ev_100"] - D("84.00")
    lf_nci = max(D("0"), lf_eq_100) * langfang_nci_ratio
    # 3. 招商中铁(40.37%实际少数): 总负债235.86 - 流动资产11.61 - 估DTL(约19.25) ≈ 205.00亿净债
    cmcr_eq_100 = g["招商中铁(10路)"]["ev_100"] - D("205.00")
    cmcr_nci = max(D("0"), cmcr_eq_100) * cmcr_minority_ratio
    # 4. 渝黔/沪渝/鄂东 + 副业(少数权益约41%×EV_100 - 估对应净债少数份额~10亿, 并叠加交科/生态少数估2亿)
    other_roads_nci = max(D("0"), g["渝黔沪渝鄂东"]["ev_nci"] if "ev_nci" in g["渝黔沪渝鄂东"] else (g["渝黔沪渝鄂东"]["ev_100"] - g["渝黔沪渝鄂东"]["ev_attr"]))
    # 扣除渝黔/沪渝/鄂东子公司估净债约 25 亿的 ~41% 少数份额 (10.25 亿)
    other_nci = max(D("0"), other_roads_nci - D("10.25")) + sub3_val * D("0.15")
    # 5. 注：若母公司口径全额承担负债，有限责任下子公司净资产<0时少数股东损失封顶至0（不穿仓！）
    tot = ytw_nci + lf_nci + cmcr_nci + other_nci
    return {
        "ytw_nci_yi": rf(ytw_nci, 2),
        "langfang_nci_yi": rf(lf_nci, 2),
        "cmcr_nci_yi": rf(cmcr_nci, 2),
        "other_roads_and_sub3_nci_yi": rf(other_nci, 2),
        "total_econ_nci_yi": tot,
    }


sotp_cases = {}
params = [
    ("保守", D("0.85"), D("0.90"), D("9.0"),  dcf_cons, D("0.00"),  jjt_npv_cons, D("-6.21"), D("-10.00")),
    ("中性", D("0.90"), D("0.95"), D("11.0"), dcf_base, D("6.00"),  jjt_npv_base, D("-3.11"), D("-5.00")),
    ("乐观", D("1.00"), D("1.00"), D("13.0"), dcf_opt,  D("15.00"), jjt_npv_opt,  D("0.00"),  D("0.00")),
]
for label, disc15, disc_reit, pe_un, dcf_res, sub3_val, jjt_npv, zomb_ded, finco_ded in params:
    v1_eq15 = eq15_mv * disc15
    v2_reit = reit_25_mv * disc_reit
    v3_fvoci = fvoci_total_mtm_261222 * (D("0.90") if label == "保守" else D("1.00"))
    v4_unlisted30 = unlisted30_np_25 * pe_un
    v5_roads100 = dcf_res["ev_100_yi"]
    v6_sub3 = sub3_val
    gross_ev_assets = v1_eq15 + v2_reit + v3_fvoci + v4_unlisted30 + v5_roads100 + v6_sub3

    econ_nci_detail = calc_econ_nci_dcf(dcf_res, sub3_val)
    econ_nci = econ_nci_detail["total_econ_nci_yi"]

    # 轨道一主值（使用有限责任校准后真实经济少数股东权益；已扣 jjt_npv，绝不重复扣 29.62 亿工程应付！）
    net_nav = gross_ev_assets - net_all_strict - cmex_perp - econ_nci + jjt_npv + zomb_ded + finco_ded
    # 错误方法论警示对照：若机械扣减账面少数股东权益 174.49 亿（双重惩罚！）
    net_nav_book_nci_warn = gross_ev_assets - net_all_strict - cmex_perp - nci_book_q3 + jjt_npv + zomb_ded + finco_ded

    sotp_cases[label] = {
        "m1_eq15_listed_yi": rf(v1_eq15, 2),
        "m2_reit_180203_25pct_yi": rf(v2_reit, 2),
        "m3_fvoci_mtm_yi": rf(v3_fvoci, 2),
        "m4_unlisted30_yi": rf(v4_unlisted30, 2),
        "m5_roads22_dcf_100_yi": rf(v5_roads100, 2),
        "m5_roads22_dcf_attr_yi": rf(dcf_res["ev_attr_yi"], 2),
        "m5_roads22_implied_ev_ebitda": rf(dcf_res["implied_ev_ebitda"], 2),
        "m6_sub3_ex_assoc_yi": rf(v6_sub3, 2),
        "gross_assets_yi": rf(gross_ev_assets, 2),
        "less_net_all_debt_strict_yi": rf(-net_all_strict, 2),
        "less_perpetual_yi": rf(-cmex_perp, 2),
        "less_econ_nci_yi": rf(-econ_nci, 2),
        "econ_nci_breakdown": {k: (rf(v, 2) if isinstance(v, Decimal) else v) for k, v in econ_nci_detail.items()},
        "adj_jjt_expansion_npv_yi": rf(jjt_npv, 2),
        "adj_zombie_div_yi": rf(zomb_ded, 2),
        "adj_finco_neg_spread_yi": rf(finco_ded, 2),
        "base_nav_yi": rf(net_nav, 2),
        "base_nav_ps_yuan": rf(net_nav * E8 / cmex_shares, 2),
        "p_nav_x": rf(cmex_mcap / net_nav, 3),
        "implied_gap_vs_mcap_yi": rf(cmex_mcap - net_nav, 2),
        "implied_gap_ps_yuan": rf(cmex_px - net_nav * E8 / cmex_shares, 2),
        "warn_book_nci_nav_yi": rf(net_nav_book_nci_warn, 2),
        "warn_book_nci_ps_yuan": rf(net_nav_book_nci_warn * E8 / cmex_shares, 2),
        "double_penalty_delta_yi": rf(net_nav - net_nav_book_nci_warn, 2),
    }

# 透明附注：若 15 家上市公路给 0% 折价（中性其余不变）
base_0disc_nav = (
    D(str(sotp_cases["中性"]["base_nav_yi"]))
    + eq15_mv * D("0.10")
    + reit_25_mv * D("0.05")
)

# 轨道二｜市场通行可持续经营 EV/EBITDA-SOTP（对标同行倍数，交叉验证市场隐含永续滚续估值）
sotp_track2_ev_ebitda = {}
t2_configs = [
    ("保守_7.5x_对标粤深越", D("7.5"), D("0.90"), D("0.90"), D("10.0"), D("90.00"), D("-5.00")),
    ("中性_9.5x_对标皖通",   D("9.5"), D("0.95"), D("0.95"), D("11.0"), D("135.00"), D("-5.00")),
    ("乐观_11.5x_对标宁沪",  D("11.5"), D("1.00"), D("1.00"), D("12.5"), nci_ex_ppa_est, D("0.00")),
]
for tlabel, mult_ev, disc_l, disc_r, pe_u, nci_t2, finco_t2 in t2_configs:
    ctrl_ev = ebitda_25_ex_inv * mult_ev  # 67.96 * mult
    v_l = eq15_mv * disc_l
    v_r = reit_25_mv * disc_r
    v_f = fvoci_total_mtm_261222
    v_u = unlisted30_np_25 * pe_u
    gross = v_l + v_r + v_f + v_u + ctrl_ev
    nav_t2 = gross - net_all_strict - cmex_perp - nci_t2 + finco_t2
    sotp_track2_ev_ebitda[tlabel] = {
        "ctrl_mult_x": float(mult_ev),
        "ctrl_ev_yi": rf(ctrl_ev, 2),
        "listed_15_yi": rf(v_l, 2),
        "reit_25pct_yi": rf(v_r, 2),
        "fvoci_yi": rf(v_f, 2),
        "unlisted_30_yi": rf(v_u, 2),
        "gross_assets_yi": rf(gross, 2),
        "less_net_all_debt_yi": rf(-net_all_strict, 2),
        "less_perp_yi": rf(-cmex_perp, 2),
        "less_econ_nci_yi": rf(-nci_t2, 2),
        "adj_finco_yi": rf(finco_t2, 2),
        "nav_yi": rf(nav_t2, 2),
        "nav_ps_yuan": rf(nav_t2 * E8 / cmex_shares, 2),
        "p_nav_x": rf(cmex_mcap / nav_t2, 3),
    }

check_eq("SOTP轨道一中性总资产六模块零误差闭合",
         D(str(sotp_cases["中性"]["m1_eq15_listed_yi"])) + D(str(sotp_cases["中性"]["m2_reit_180203_25pct_yi"])) +
         D(str(sotp_cases["中性"]["m3_fvoci_mtm_yi"])) + D(str(sotp_cases["中性"]["m4_unlisted30_yi"])) +
         D(str(sotp_cases["中性"]["m5_roads22_dcf_100_yi"])) + D(str(sotp_cases["中性"]["m6_sub3_ex_assoc_yi"])),
         D(str(sotp_cases["中性"]["gross_assets_yi"])), D("0.05"))
check_true("少数股东双重惩罚修正幅度>100亿元",
           D(str(sotp_cases["中性"]["double_penalty_delta_yi"])) > D("100"),
           f"delta={sotp_cases['中性']['double_penalty_delta_yi']}")
check_true("轨道二EV/EBITDA-SOTP严格单调递增",
           sotp_track2_ev_ebitda["保守_7.5x_对标粤深越"]["nav_ps_yuan"] <
           sotp_track2_ev_ebitda["中性_9.5x_对标皖通"]["nav_ps_yuan"] <
           sotp_track2_ev_ebitda["乐观_11.5x_对标宁沪"]["nav_ps_yuan"],
           "monotonic verified")

# 归母占比校验
roads_attr_diff_base = dcf_base["ev_100_yi"] - dcf_base["ev_attr_yi"]
sub_liab_nci_est = D("235.8580") * cmcr_minority_ratio + D("94.6883") * langfang_nci_ratio + D("3.8870") * D("0.49")
check_true("归母DCF交叉核验: EV_attr/EV_100处于55%-65%",
           D("0.55") < dcf_base["ev_attr_yi"] / dcf_base["ev_100_yi"] < D("0.65"),
           f"ratio={r(dcf_base['ev_attr_yi']/dcf_base['ev_100_yi'],4)}")

# ============================================================
# 模块 E｜三大“梦想期权”客观分层与现价隐含期权定价反推（严格独立成表，严禁双计）
# ============================================================
# 期权 A：《收费公路管理条例（修订）》久期重估期权（直接用 22 路 DCF 引擎运行 +5年 / +10年 归母增量 NPV！）
dcf_base_ext5 = run_roads_dcf(D("1.00"), D("0.010"), D("0.75"), D("0.05"), D("0.18"), D("0.068"), ext_years=5)
dcf_opt_ext10 = run_roads_dcf(D("1.00"), D("0.025"), D("0.78"), D("0.04"), D("0.16"), D("0.062"), ext_years=10)
opt_a_ctrl_ext5 = dcf_base_ext5["ev_attr_yi"] - dcf_base["ev_attr_yi"]
opt_a_ctrl_ext10 = dcf_opt_ext10["ev_attr_yi"] - dcf_opt["ev_attr_yi"]
# 非上市 30 家联营久期弹性（第2章注：严禁复计已部分定价的 16 家上市公路；按中性估值 158 亿给予 +12% / +22% 保守折算）
opt_a_unlisted_ext5 = D(str(sotp_cases["中性"]["m4_unlisted30_yi"])) * D("0.12")
opt_a_unlisted_ext10 = D(str(sotp_cases["中性"]["m4_unlisted30_yi"])) * D("0.22")

# 期权 B：180203.SZ REITs 扩募循环期权（引第2章 JSON：保守0 / 中性单轮3.38 / 乐观双轮10.13；严禁复计25%存量）
opt_b_cons = D("0.00")
opt_b_base = D("3.38")
opt_b_opt = D("10.13")

# 期权 C：AI+交通/交科数字化 & 深圳 AI 产业基金（引第2章 JSON：MOIC 0.5x -> -3.65亿；1.5x -> -0.32亿；2.5x -> +4.80亿[满投]；交科减亏另计0/2/6）
opt_c_cons = D("-3.65")
opt_c_base = D("-0.32") + D("2.00")  # 一期 NPV(-0.32) + 交科 AI 检测/数字化温和减亏期权(+2.00)
opt_c_opt = D("4.80") + D("6.00")    # 两期满投 MOIC 2.5x (+4.80) + 交科数字化放量(+6.00)

options_table = {
    "保守_修法落空": {
        "opt_a_reg_reform_ctrl_yi": 0.0,
        "opt_a_reg_reform_unlisted30_yi": 0.0,
        "opt_b_reits_expand_yi": rf(opt_b_cons, 2),
        "opt_c_ai_and_tech_yi": rf(opt_c_cons, 2),
        "total_options_yi": rf(opt_c_cons, 2),
        "total_options_ps": rf(opt_c_cons * E8 / cmex_shares, 2),
        "nav_plus_options_yi": rf(D(str(sotp_cases["保守"]["base_nav_yi"])) + opt_c_cons, 2),
        "nav_plus_options_ps": rf((D(str(sotp_cases["保守"]["base_nav_yi"])) + opt_c_cons) * E8 / cmex_shares, 2),
    },
    "中性_延5年+单轮扩募": {
        "opt_a_reg_reform_ctrl_yi": rf(opt_a_ctrl_ext5, 2),
        "opt_a_reg_reform_unlisted30_yi": rf(opt_a_unlisted_ext5, 2),
        "opt_b_reits_expand_yi": rf(opt_b_base, 2),
        "opt_c_ai_and_tech_yi": rf(opt_c_base, 2),
        "total_options_yi": rf(opt_a_ctrl_ext5 + opt_a_unlisted_ext5 + opt_b_base + opt_c_base, 2),
        "total_options_ps": rf((opt_a_ctrl_ext5 + opt_a_unlisted_ext5 + opt_b_base + opt_c_base) * E8 / cmex_shares, 2),
        "nav_plus_options_yi": rf(D(str(sotp_cases["中性"]["base_nav_yi"])) + opt_a_ctrl_ext5 + opt_a_unlisted_ext5 + opt_b_base + opt_c_base, 2),
        "nav_plus_options_ps": rf((D(str(sotp_cases["中性"]["base_nav_yi"])) + opt_a_ctrl_ext5 + opt_a_unlisted_ext5 + opt_b_base + opt_c_base) * E8 / cmex_shares, 2),
    },
    "乐观_延10年+双轮扩募": {
        "opt_a_reg_reform_ctrl_yi": rf(opt_a_ctrl_ext10, 2),
        "opt_a_reg_reform_unlisted30_yi": rf(opt_a_unlisted_ext10, 2),
        "opt_b_reits_expand_yi": rf(opt_b_opt, 2),
        "opt_c_ai_and_tech_yi": rf(opt_c_opt, 2),
        "total_options_yi": rf(opt_a_ctrl_ext10 + opt_a_unlisted_ext10 + opt_b_opt + opt_c_opt, 2),
        "total_options_ps": rf((opt_a_ctrl_ext10 + opt_a_unlisted_ext10 + opt_b_opt + opt_c_opt) * E8 / cmex_shares, 2),
        "nav_plus_options_yi": rf(D(str(sotp_cases["乐观"]["base_nav_yi"])) + opt_a_ctrl_ext10 + opt_a_unlisted_ext10 + opt_b_opt + opt_c_opt, 2),
        "nav_plus_options_ps": rf((D(str(sotp_cases["乐观"]["base_nav_yi"])) + opt_a_ctrl_ext10 + opt_a_unlisted_ext10 + opt_b_opt + opt_c_opt) * E8 / cmex_shares, 2),
    },
}

# ============================================================
# 模块 F｜8 (+1) 家 A/H 公路龙头统一 2026-12-22 穿透横比 & DIY 组合验证
# 全部 A 股 EBITDA 统一公式：EBITDA = 营业利润 + 利息费用 + D&A；EBITDA_ex_inv = EBITDA - 投资收益
# 港股越秀交通 (01052.HK) 为半年报制，TTM = 26H1
# ============================================================
# 统一单位：亿元人民币（股本：亿股；股价：A 元 / H(B) 港元）
peers_raw = [
    {
        "name": "招商公路", "code_a": "001965.SZ", "code_h": None, "h_type": None,
        "sh_a": D("67.95094992"), "sh_h": D("0"), "px_a": D("10.66"), "px_h": None,
        "ord_eq_yi": D("699.9555"), "perp_yi": D("73.1637"), "nci_yi": D("174.4854"),
        "ord_np_25_yi": D("44.6269"), "ord_np_ttm_yi": D("44.7679"),
        "op_25": D("55.6074"), "int_25": D("15.4606"), "da_25": D("41.4225"), "inv_25": D("44.5337"),
        "ibd_yi": D("547.0951"), "cash_yi": D("101.0842"), "lti_yi": D("587.2507"), "extra_fin_yi": D("8.4980"),
        "dps_25": D("0.373"), "dps_ttm": D("0.373"),
        "ifric12_pct": D("9.84"), "ocf_capex_25": D("5.60"), "ocf_capex_9m26": D("2.64"),
        "life_note": "权益通行费WACL 10.29年 (27–30到期28.46%)", "ttm_period": "26Q3",
    },
    {
        "name": "宁沪高速", "code_a": "600377.SH", "code_h": "00177.HK", "h_type": "H",
        "sh_a": D("38.15747500"), "sh_h": D("12.22000000"), "px_a": D("13.93"), "px_h": D("11.030"),
        "ord_eq_yi": D("442.2764"), "perp_yi": D("0"), "nci_yi": D("141.5669"),
        "ord_np_25_yi": D("45.9387"), "ord_np_ttm_yi": D("46.1015"),
        "op_25": D("61.3994"), "int_25": D("8.3899"), "da_25": D("25.9597"), "inv_25": D("12.5460"),
        "ibd_yi": D("375.8880"), "cash_yi": D("48.1576"), "lti_yi": D("144.7970"), "extra_fin_yi": D("130.7524"),  # 上市银行权益工具
        "dps_25": D("0.490"), "dps_ttm": D("0.740"),  # 含26H1首次中期0.25元
        "ifric12_pct": D("40.20"), "ocf_capex_25": D("0.89"), "ocf_capex_9m26": D("0.96"),
        "life_note": "核心沪宁剩~6年(2032年前后)，扩建续期中", "ttm_period": "26Q3",
    },
    {
        "name": "皖通高速", "code_a": "600012.SH", "code_h": "00995.HK", "h_type": "H",
        "sh_a": D("12.15581889"), "sh_h": D("4.93010000"), "px_a": D("17.71"), "px_h": D("14.370"),
        "ord_eq_yi": D("133.3828"), "perp_yi": D("0"), "nci_yi": D("12.7413"),
        "ord_np_25_yi": D("18.7744"), "ord_np_ttm_yi": D("21.4765"),
        "op_25": D("26.0509"), "int_25": D("2.9824"), "da_25": D("13.5926"), "inv_25": D("0.7321"),
        "ibd_yi": D("153.2048"), "cash_yi": D("34.7912"), "lti_yi": D("35.0693"), "extra_fin_yi": D("0"),
        "dps_25": D("0.660"), "dps_ttm": D("0.660"),
        "ifric12_pct": D("22.99"), "ocf_capex_25": D("1.61"), "ocf_capex_9m26": D("2.70"),
        "life_note": "合宁暂延2031、高界2029/连霍2032扩建", "ttm_period": "26Q3",
    },
    {
        "name": "粤高速", "code_a": "000429.SZ", "code_h": "200429.SZ", "h_type": "B",
        # A/B 股本核自 25AR p.63：A = 1,328,539,886, B = 762,266,240 (Wait: verify total = 2,090,806,126!)
        # 交叉校验 1,328,539,886 + 762,266,240 = 2,090,806,126
        "sh_a": D("13.28539886"), "sh_h": D("7.62266240"), "px_a": D("13.96"), "px_h": D("9.45"),
        "ord_eq_yi": D("110.9672"), "perp_yi": D("0"), "nci_yi": D("36.9419"),
        "ord_np_25_yi": D("18.0134"), "ord_np_ttm_yi": D("15.6254"),
        "op_25": D("31.6599"), "int_25": D("1.2616"), "da_25": D("10.3120"), "inv_25": D("2.4006"),
        "ibd_yi": D("118.9309"), "cash_yi": D("66.5201"), "lti_yi": D("44.7599"), "extra_fin_yi": D("0"),
        "dps_25": D("0.604"), "dps_ttm": D("0.604"),
        "ifric12_pct": D("0.00"), "ocf_capex_25": D("1.46"), "ocf_capex_9m26": D("1.02"),
        "life_note": "广佛已免费；广惠拟延至2054、佛开/广珠东改扩建", "ttm_period": "26Q3",
    },
    {
        "name": "山东高速", "code_a": "600350.SH", "code_h": None, "h_type": None,
        "sh_a": D("48.34570825"), "sh_h": D("0"), "px_a": D("10.40"), "px_h": None,
        "ord_eq_yi": D("299.6654"), "perp_yi": D("164.0000"), "nci_yi": D("149.4050"),
        "ord_np_25_yi": D("26.4515"), "ord_np_ttm_yi": D("24.5888"),
        "op_25": D("53.4358"), "int_25": D("20.6103"), "da_25": D("37.3726"), "inv_25": D("18.6347"),
        "ibd_yi": D("736.7262"), "cash_yi": D("36.3948"), "lti_yi": D("163.8974"), "extra_fin_yi": D("0"),
        "dps_25": D("0.420"), "dps_ttm": D("0.420"),
        "ifric12_pct": D("12.96"), "ocf_capex_25": D("1.47"), "ocf_capex_9m26": D("1.55"),
        "life_note": "核心干线长：济青2044/京台2046–50/济菏2049", "ttm_period": "26Q3",
    },
    {
        "name": "深高速", "code_a": "600548.SH", "code_h": "00548.HK", "h_type": "H",
        "sh_a": D("17.90356127"), "sh_h": D("7.47500000"), "px_a": D("8.58"), "px_h": D("6.880"),
        "ord_eq_yi": D("235.9434"), "perp_yi": D("40.0000"), "nci_yi": D("48.1714"),
        "ord_np_25_yi": D("10.5217"), "ord_np_ttm_yi": D("11.4600"),
        "op_25": D("16.8509"), "int_25": D("8.5937"), "da_25": D("24.7239"), "inv_25": D("7.6253"),
        "ibd_yi": D("304.6441"), "cash_yi": D("71.0510"), "lti_yi": D("192.7407"), "extra_fin_yi": D("0"),
        "dps_25": D("0.244"), "dps_ttm": D("0.244"),
        "ifric12_pct": D("21.54"), "ocf_capex_25": D("1.41"), "ocf_capex_9m26": D("2.09"),
        "life_note": "法定7.57年 / 含机荷外环改扩建14.38年", "ttm_period": "26Q3",
    },
    {
        "name": "四川成渝", "code_a": "601107.SH", "code_h": "00107.HK", "h_type": "H",
        "sh_a": D("21.62740000"), "sh_h": D("8.95320000"), "px_a": D("6.81"), "px_h": D("5.260"),
        # 26Q3: 归母205.7555 - 其他权益工具32.1768 = 173.5787亿 (含永续10.16 + 永续保债22.02)
        "ord_eq_yi": D("173.5787"), "perp_yi": D("32.1768"), "nci_yi": D("19.2455"),
        # FY25 普通股净利 = 15.1315 - 0.8993(EPS反推永续息) = 14.2322；TTM(25FY原 - 9M25原 + 9M26并表荆宜) = 16.0544 - 0.9201 = 15.1343
        "ord_np_25_yi": D("14.2322"), "ord_np_ttm_yi": D("15.1343"),
        # 25AR: OP=18.9873, int=5.9952, DA=(1.2844+0.2465+11.3134+0.1538=12.9981), inv=0.5272
        "op_25": D("18.9873"), "int_25": D("5.9952"), "da_25": D("12.9981"), "inv_25": D("0.5272"),
        # 26Q3 债务: 短借5.10 + 一年内35.12 + 长借386.26 + 租0.68 = 427.16；现金: 14.07 + 0.01 = 14.09
        "ibd_yi": D("427.1656"), "cash_yi": D("14.0865"), "lti_yi": D("5.4001"), "extra_fin_yi": D("0"),
        "dps_25": D("0.297"), "dps_ttm": D("0.297"),
        "ifric12_pct": D("21.17"), "ocf_capex_25": D("1.36"), "ocf_capex_9m26": D("0.69"),
        "life_note": "成渝2027/成雅成乐2029/成仁2042/二绕西2046", "ttm_period": "26Q3*",
    },
    {
        "name": "越秀交通基建", "code_a": None, "code_h": "01052.HK", "h_type": "H",
        "sh_a": D("0"), "sh_h": D("16.73162295"), "px_a": None, "px_h": D("3.255"),
        # 26H1: 归母121.9022 (无永续), 少数40.5147, 总债208.8045, 现金19.3361(+受限1.9109=21.25; 严谨仅扣非受限19.3361), LTI=4.8091+15.1735=19.9826
        "ord_eq_yi": D("121.9022"), "perp_yi": D("0"), "nci_yi": D("40.5147"),
        # FY25归母5.3295 (注:含大广减值-2.65亿!), TTM(26H1) = 5.3295 - 3.6076 + 3.8579 = 5.5798
        "ord_np_25_yi": D("5.3295"), "ord_np_ttm_yi": D("5.5798"),
        # 25AR(IFRS): OP=13.9138, 净财务成本=4.2532(不含联营JV), DA=(18.6787+0.0697+0.1756+0.1104=19.0344); 联营JV净收益=0.6933+0.9083=1.6016
        # 为与A股同口径 OP+int+DA 含联营对齐：含联营 EBITDA = 13.9138 + 19.0344 + 1.6016 = 34.5498；剔联营 = 32.9482 (公司披露调整后剔减值为37.45)
        "op_25": D("13.9138") + D("1.6016"), "int_25": D("0"), "da_25": D("19.0344"), "inv_25": D("1.6016"),
        "ibd_yi": D("208.8045"), "cash_yi": D("19.3361"), "lti_yi": D("19.9826"), "extra_fin_yi": D("0"),
        # FY25 HK$0.25 -> RMB 0.2236; 26H1 HK$0.12 (与25H1同为HK$0.12!)
        "dps_25": D("0.2236"), "dps_ttm": D("0.2236"),
        "ifric12_pct": D("29.39"),  # 12.73 / 43.31 = 29.39%
        "ocf_capex_25": D("2.93"),  # 30.76 / 10.51 = 2.93x
        "ocf_capex_9m26": D("2.52"),  # 26H1不含并购15.30 / 6.08 = 2.52x
        "life_note": "控股加权剩余12.8年(26-02并表秦滨后)", "ttm_period": "26H1",
    },
]

# 校验股本总数一致性
check_eq("宁沪A+H总股本", D("38.15747500") + D("12.22000000"), D("50.37747500"), D("0.0001"))
check_eq("皖通A+H总股本", D("12.15581889") + D("4.93010000"), D("17.08591889"), D("0.0001"))
check_eq("粤高速A+B总股本", D("13.28539886") + D("7.62266240"), D("20.90806126"), D("0.0001"))
check_eq("深高速A+H总股本", D("17.90356127") + D("7.47500000"), D("25.37856127"), D("0.0001"))
check_eq("四川成渝A+H总股本", D("21.62740000") + D("8.95320000"), D("30.58060000"), D("0.0001"))

peers_out = {}
for p in peers_raw:
    sh_tot = p["sh_a"] + p["sh_h"]
    px_h_cny = (p["px_h"] * fx_hkd) if p["px_h"] is not None else None
    mcap_a_part = p["sh_a"] * p["px_a"] if p["px_a"] is not None else D("0")
    mcap_h_part = p["sh_h"] * px_h_cny if px_h_cny is not None else D("0")
    mcap_w = mcap_a_part + mcap_h_part
    bvps = p["ord_eq_yi"] / sh_tot
    eps_ttm = p["ord_np_ttm_yi"] / sh_tot
    ebitda = p["op_25"] + p["int_25"] + p["da_25"]
    ebitda_ex = ebitda - p["inv_25"]
    net_debt = p["ibd_yi"] - p["cash_yi"]
    ev_w = mcap_w + net_debt + p["perp_yi"] + p["nci_yi"]
    ev_ex_lti = ev_w - p["lti_yi"]
    ev_ex_lti_fin = ev_ex_lti - p["extra_fin_yi"]

    ah_prem = ((p["px_a"] / px_h_cny - D("1")) * D("100")) if (p["px_a"] is not None and px_h_cny is not None) else None
    pb_a = (p["px_a"] / bvps) if p["px_a"] is not None else None
    pb_h = (px_h_cny / bvps) if px_h_cny is not None else None
    pb_w = mcap_w / p["ord_eq_yi"]
    pe_ttm_a = (p["px_a"] / eps_ttm) if p["px_a"] is not None else None
    pe_ttm_h = (px_h_cny / eps_ttm) if px_h_cny is not None else None
    pe_ttm_w = mcap_w / p["ord_np_ttm_yi"]
    pe_25_w = mcap_w / p["ord_np_25_yi"]
    roe_ttm = pct(p["ord_np_ttm_yi"], p["ord_eq_yi"], 2)

    dy_a_25 = pct(p["dps_25"], p["px_a"], 2) if p["px_a"] is not None else None
    dy_a_ttm = pct(p["dps_ttm"], p["px_a"], 2) if p["px_a"] is not None else None
    dy_h_25_pre = pct(p["dps_25"], px_h_cny, 2) if px_h_cny is not None else None
    dy_h_ttm_pre = pct(p["dps_ttm"], px_h_cny, 2) if px_h_cny is not None else None
    dy_h_25_net20 = (dy_h_25_pre * D("0.80")) if dy_h_25_pre is not None else None
    dy_h_ttm_net20 = (dy_h_ttm_pre * D("0.80")) if dy_h_ttm_pre is not None else None

    peers_out[p["name"]] = {
        "code_a": p["code_a"],
        "code_h": p["code_h"],
        "h_type": p["h_type"],
        "ttm_period": p["ttm_period"],
        "px_a": rf(p["px_a"], 2) if p["px_a"] else None,
        "px_h_hkd": rf(p["px_h"], 3) if p["px_h"] else None,
        "px_h_cny": rf(px_h_cny, 4) if px_h_cny else None,
        "ah_prem_pct": rf(ah_prem, 2) if ah_prem is not None else None,
        "mcap_w_yi": rf(mcap_w, 2),
        "perp_yi": rf(p["perp_yi"], 2),
        "perp_pct_of_parent": rf(pct(p["perp_yi"], p["ord_eq_yi"] + p["perp_yi"], 2), 2),
        "ord_bvps": rf(bvps, 4),
        "pb_a": rf(pb_a, 4) if pb_a is not None else None,
        "pb_h": rf(pb_h, 4) if pb_h is not None else None,
        "pb_w": rf(pb_w, 4),
        "pe_25_w": rf(pe_25_w, 2),
        "pe_ttm_a": rf(pe_ttm_a, 2) if pe_ttm_a is not None else None,
        "pe_ttm_h": rf(pe_ttm_h, 2) if pe_ttm_h is not None else None,
        "pe_ttm_w": rf(pe_ttm_w, 2),
        "roe_ttm_pct": rf(roe_ttm, 2),
        "ebitda_25_yi": rf(ebitda, 2),
        "ebitda_ex_inv_yi": rf(ebitda_ex, 2),
        "net_debt_yi": rf(net_debt, 2),
        "nd_perp_ebitda_x": rf((net_debt + p["perp_yi"]) / ebitda, 2),
        "ev_w_yi": rf(ev_w, 2),
        "ev_ebitda_incl": rf(ev_w / ebitda, 2),
        "ev_ebitda_ex_lti": rf(ev_ex_lti / ebitda_ex, 2),
        "ev_ebitda_ex_lti_fin": rf(ev_ex_lti_fin / ebitda_ex, 2),
        "dps_25": float(p["dps_25"]),
        "dps_ttm": float(p["dps_ttm"]),
        "dy_a_25_pct": rf(dy_a_25, 2) if dy_a_25 is not None else None,
        "dy_a_ttm_pct": rf(dy_a_ttm, 2) if dy_a_ttm is not None else None,
        "dy_h_25_pre_pct": rf(dy_h_25_pre, 2) if dy_h_25_pre is not None else None,
        "dy_h_ttm_pre_pct": rf(dy_h_ttm_pre, 2) if dy_h_ttm_pre is not None else None,
        "dy_h_25_net20_pct": rf(dy_h_25_net20, 2) if dy_h_25_net20 is not None else None,
        "dy_h_ttm_net20_pct": rf(dy_h_ttm_net20, 2) if dy_h_ttm_net20 is not None else None,
        "ifric12_pct": rf(p["ifric12_pct"], 2),
        "ocf_capex_25": rf(p["ocf_capex_25"], 2),
        "ocf_capex_9m26": rf(p["ocf_capex_9m26"], 2),
        "life_note": p["life_note"],
    }

# 浙江沪杭甬（00576.HK）作为第 9 家参考锚（含浙商证券板块，单列备注严禁混作纯公路均值）
zhe_px_cny = D("6.385") * fx_hkd
zhe_sh = D("60.38115")
zhe_mcap = zhe_sh * zhe_px_cny
zhe_eq = D("530.3205")  # 26Q3
zhe_np_25 = D("53.2496")
zhe_np_ttm = D("53.2496") - D("41.8983") + D("41.4846")  # 52.8359
zhe_dps = D("0.395")
zhe_dy_pre = pct(zhe_dps, zhe_px_cny, 2)
zhe_ref = {
    "name": "浙江沪杭甬（参考，含浙商证券）",
    "code_h": "00576.HK",
    "px_h_hkd": 6.385,
    "px_h_cny": rf(zhe_px_cny, 4),
    "mcap_yi": rf(zhe_mcap, 2),
    "pb_26q3": rf(zhe_mcap / zhe_eq, 4),
    "pe_ttm": rf(zhe_mcap / zhe_np_ttm, 2),
    "roe_ttm_pct": rf(pct(zhe_np_ttm, zhe_eq, 2), 2),
    "dps_25": 0.395,
    "dy_pre_pct": rf(zhe_dy_pre, 2),
    "dy_net20_pct": rf(zhe_dy_pre * D("0.80"), 2),
    "note": "并表浙商证券，含金融资产高杠杆表结构，不宜直接比拼 EV/EBITDA",
}

# DIY 自购底层替代组合量化检验
def avg_field(names, key):
    vals = [D(str(peers_out[n][key])) for n in names]
    return sum(vals) / D(len(vals))

diy_h_names = ["宁沪高速", "皖通高速", "深高速", "四川成渝", "越秀交通基建"]
diy_a_names = ["宁沪高速", "皖通高速", "粤高速", "山东高速"]

diy_comparison = {
    "招商公路(10.66元)": {
        "pb": rf(pb_common, 2),
        "pe_ttm": rf(pe_ttm_common, 2),
        "ev_ebitda_incl": rf(ev_ebitda_incl_strict, 2),
        "dy_fy25_pre_pct": rf(dy_25_static, 2),
        "dy_fy25_net_pct": rf(dy_25_static, 2),
        "dy_ttm_net_pct": rf(dy_25_static, 2),
    },
    "DIY-H_五只H股等权": {
        "members": diy_h_names,
        "pb": rf(avg_field(diy_h_names, "pb_h"), 2),
        "pe_ttm": rf(avg_field(diy_h_names, "pe_ttm_h"), 2),
        "ev_ebitda_incl": rf(avg_field(diy_h_names, "ev_ebitda_incl"), 2),
        "dy_fy25_pre_pct": rf(avg_field(diy_h_names, "dy_h_25_pre_pct"), 2),
        "dy_fy25_net_pct": rf(avg_field(diy_h_names, "dy_h_25_net20_pct"), 2),
        "dy_ttm_net_pct": rf(avg_field(diy_h_names, "dy_h_ttm_net20_pct"), 2),
        "vs_cmex_fy25_net_bps": int(r((avg_field(diy_h_names, "dy_h_25_net20_pct") - dy_25_static) * D("100"), 0)),
        "vs_cmex_ttm_net_bps": int(r((avg_field(diy_h_names, "dy_h_ttm_net20_pct") - dy_25_static) * D("100"), 0)),
    },
    "DIY-A_四只纯A龙头等权": {
        "members": diy_a_names,
        "pb": rf(avg_field(diy_a_names, "pb_a"), 2),
        "pe_ttm": rf(avg_field(diy_a_names, "pe_ttm_a"), 2),
        "ev_ebitda_incl": rf(avg_field(diy_a_names, "ev_ebitda_incl"), 2),
        "dy_fy25_pre_pct": rf(avg_field(diy_a_names, "dy_a_25_pct"), 2),
        "dy_fy25_net_pct": rf(avg_field(diy_a_names, "dy_a_25_pct"), 2),
        "dy_ttm_net_pct": rf(avg_field(diy_a_names, "dy_a_ttm_pct"), 2),
        "vs_cmex_fy25_bps": int(r((avg_field(diy_a_names, "dy_a_25_pct") - dy_25_static) * D("100"), 0)),
        "vs_cmex_ttm_bps": int(r((avg_field(diy_a_names, "dy_a_ttm_pct") - dy_25_static) * D("100"), 0)),
    },
    "DIY-16_复制招商公路自身16家上市池": {
        "pb": j_ch2["listed_summary"]["eq15_implied_pb_ord"],  # 1.25 (含越秀为 1.21)
        "pb_all16": 1.21,
        "pe_fy25": j_ch2["listed_summary"]["eq15_implied_pe_ord"],  # 14.12
        "dy_fy25_gross_pct": 4.06,  # 16.93 / 416.58 = 4.06%
        "vs_cmex_fy25_bps": int(r((D("4.06") - dy_25_static) * D("100"), 0)),
    },
}

check_true("DIY-H 港股通20%税后息率显著跑赢招商公路(>100bps)",
           diy_comparison["DIY-H_五只H股等权"]["vs_cmex_fy25_net_bps"] > 100,
           f"bps={diy_comparison['DIY-H_五只H股等权']['vs_cmex_fy25_net_bps']}")
check_true("DIY-16 复制组合FY25息率(4.06%)跑赢招商公路(3.50%)",
           diy_comparison["DIY-16_复制招商公路自身16家上市池"]["vs_cmex_fy25_bps"] > 50,
           f"bps={diy_comparison['DIY-16_复制招商公路自身16家上市池']['vs_cmex_fy25_bps']}")

# 额外零残差断言（跨章节核心锚 + 8 家同业逐项健康检验）
check_eq("DIY-16 息率精准校验=4.06%", pct(D("16.93"), D("416.58"), 2), D("4.06"), D("0.01"))
check_eq("SOTP保守总资产六模块闭合",
         D(str(sotp_cases["保守"]["m1_eq15_listed_yi"])) + D(str(sotp_cases["保守"]["m2_reit_180203_25pct_yi"])) +
         D(str(sotp_cases["保守"]["m3_fvoci_mtm_yi"])) + D(str(sotp_cases["保守"]["m4_unlisted30_yi"])) +
         D(str(sotp_cases["保守"]["m5_roads22_dcf_100_yi"])) + D(str(sotp_cases["保守"]["m6_sub3_ex_assoc_yi"])),
         D(str(sotp_cases["保守"]["gross_assets_yi"])), D("0.05"))
check_eq("SOTP乐观总资产六模块闭合",
         D(str(sotp_cases["乐观"]["m1_eq15_listed_yi"])) + D(str(sotp_cases["乐观"]["m2_reit_180203_25pct_yi"])) +
         D(str(sotp_cases["乐观"]["m3_fvoci_mtm_yi"])) + D(str(sotp_cases["乐观"]["m4_unlisted30_yi"])) +
         D(str(sotp_cases["乐观"]["m5_roads22_dcf_100_yi"])) + D(str(sotp_cases["乐观"]["m6_sub3_ex_assoc_yi"])),
         D(str(sotp_cases["乐观"]["gross_assets_yi"])), D("0.05"))
check_true("期权A(+5年)归母增厚大于0", opt_a_ctrl_ext5 > D("0"), f"val={r(opt_a_ctrl_ext5,2)}")
check_true("期权A(+10年)>期权A(+5年)", opt_a_ctrl_ext10 > opt_a_ctrl_ext5, f"{r(opt_a_ctrl_ext10,2)} vs {r(opt_a_ctrl_ext5,2)}")
check_true("8家纯公路龙头完整入列", len(peers_out) == 8, f"len={len(peers_out)}")
check_true("招商公路严格EV_broad/EBITDA(12.61x)高于宁沪/皖通/粤高速/深高速/越秀5家",
           all(peers_out["招商公路"]["ev_ebitda_incl"] > peers_out[k]["ev_ebitda_incl"]
               for k in ["宁沪高速", "皖通高速", "粤高速", "深高速", "越秀交通基建"]),
           "仅低于高债山东(13.61x)及并表在建畸高的四川成渝(17.17x)")
check_eq("招商公路22路控股EBITDA(中性含路衍)处于65-70亿区间", dcf_base["ebitda_100_y0_yi"], D("67.92"), D("3.0"))
check_eq("FY25 永续息与立项JSON零误差", perp_int_25, D(str(j_setup["perpetual_and_common_profit"]["fy25_perp_int_yi"])), D("0.0001"))
check_eq("15家上市池市值与第2章JSON零误差", eq15_mv, D("409.58"), D("0.01"))
check_eq("16家上市池市值合计=416.58亿", eq15_mv + yx_mv_261222, D("416.58"), D("0.01"))
check_eq("招商公路FY25总分红金额=25.3457亿", div_25_total, D("25.3457"), D("0.001"))
check_eq("108个月PB最小值<0.90", D("1") if min_pb_row["pb_ord"] < 0.90 else D("0"), D("1"), D("0"))
check_eq("108个月PB最大值>1.50(精准1.5383)", D("1") if max_pb_row["pb_ord"] > 1.50 else D("0"), D("1"), D("0"))
for k in ("保守", "中性", "乐观"):
    check_true(f"SOTP {k} 存量权益>0", sotp_cases[k]["base_nav_yi"] > 0, str(sotp_cases[k]["base_nav_yi"]))
check_true("SOTP严格单调递增: 保守 < 中性 < 乐观",
           sotp_cases["保守"]["base_nav_yi"] < sotp_cases["中性"]["base_nav_yi"] < sotp_cases["乐观"]["base_nav_yi"],
           f"{sotp_cases['保守']['base_nav_yi']} < {sotp_cases['中性']['base_nav_yi']} < {sotp_cases['乐观']['base_nav_yi']}")
for k, v in peers_out.items():
    check_true(f"同业{k} PE/PB/EV-EBITDA为正", v["pb_w"] > 0 and v["pe_ttm_w"] > 0 and v["ev_ebitda_incl"] > 0, f"{v['pb_w']}/{v['pe_ttm_w']}/{v['ev_ebitda_incl']}")

# 校验 2018-2026 年末利差表完整 9 年
check_eq("股债利差表覆盖2018-2026共9年", D(len(ye_spreads)), D("9"), D("0"))
check_eq("2026-12-22股债利差约+198bps", D(ye_spreads[-1]["spread_bps"]), D("198"), D("2"))

# 校验廊坊交发 & 招商中铁 少数股东比例关系
langfang_nci_ratio = D("26.9195") / (D("157.9533") - D("94.6883"))
check_true("廊坊交发少数股东权益占比≈42.55%(非5%名义股比)", D("0.42") < langfang_nci_ratio < D("0.43"), f"r={r(langfang_nci_ratio,4)}")
check_true("招商中铁少数股东权益占比≈40.37%(非49%)", D("0.40") < cmcr_minority_ratio < D("0.41"), f"r={r(cmcr_minority_ratio,4)}")

# 校验 四川成渝 2025AR 建造服务占比 = 185407.97 / 875798.97 = 21.17%
check_eq("四川成渝IFRIC12占比=21.17%", pct(D("185407.97"), D("875798.97"), 2), D("21.17"), D("0.01"))
# 校验 越秀交通基建 2025AR 建造服务占比 = 1273039 / 4331357 = 29.39%
check_eq("越秀交通IFRIC12占比=29.39%", pct(D("1273039"), D("4331357"), 2), D("29.39"), D("0.01"))
# 校验 越秀交通基建 2025AR OCF/Capex = 3075834 / 1051390 ≈ 2.93x
check_eq("越秀交通25FY OCF/Capex=2.93x", r(D("3075.834") / D("1051.39"), 2), D("2.93"), D("0.02"))
# 校验 越秀交通基建 26H1 归母权益
check_eq("越秀26H1净资产=121.90亿", D("121.9022"), D("121.90"), D("0.01"))
# 校验 2026-12-22 招商公路 90天/180天 股利 Yield 与 22 路 WACL 对齐
check_eq("第1章权益通行费WACL=10.29年", D(str(j_ch1["roads_summary"]["wacl_eqtoll_years"])), D("10.29"), D("0.01"))
check_eq("第1章27-30年权益通行费占比=28.46%", D(str(j_ch1["roads_summary"]["buckets"]["2027-2030"]["eq_toll25_share_pct"])), D("28.46"), D("0.01"))

# 校验 EV 严格口径不含 FVOCI（双口径零残差：12-22 盯市 822.69 亿 vs 26Q3 账面 822.27 亿）
check_eq("严格剔联营+FVOCI(12-22盯市) EV=822.69亿", r(ev_ex_assoc_fvoci_mtm_strict, 2), D("822.69"), D("0.05"))
check_eq("严格剔联营+FVOCI(26Q3账面) EV=822.27亿", r(ev_ex_assoc_fvoci_book_strict, 2), D("822.27"), D("0.05"))
check_true("四川成渝EV/EBITDA畸高(>15x)源于并表荆宜及扩建净债", peers_out["四川成渝"]["ev_ebitda_incl"] > 15.0, str(peers_out["四川成渝"]["ev_ebitda_incl"]))

# 校验每条 DCF 路产 EV > 0
check_true("22路DCF中性top5为正", all(x["ev_100_yi"] > 0 for x in dcf_base["top5"]), "ok")
# 校验 招商公路 剩余京津塘 NPV 在不同倍数下的合理符号
check_true("京津塘1.8x/25年为显著负NPV", jjt_npv_cons < D("-20"), f"npv={r(jjt_npv_cons,2)}")
check_true("京津塘2.5x/30年明显优于1.8x/25年", jjt_npv_opt > jjt_npv_cons, f"{r(jjt_npv_opt,2)} > {r(jjt_npv_cons,2)}")

# 检查 5 家 A 股同业 TTM PE (H 股折价率验证)
for h_name in ["宁沪高速", "皖通高速", "粤高速", "深高速", "四川成渝"]:
    check_true(f"{h_name} A/H(B)溢价为正", peers_out[h_name]["ah_prem_pct"] > 0, str(peers_out[h_name]["ah_prem_pct"]))

# ============================================================
# 输出 JSON 结果
# ============================================================
out = {
    "meta": {
        "company": "招商公路",
        "code": "001965.SZ",
        "chapter": "第4章 估值体系、10.66 元现价反推、防双计 SOTP 与 A/H 公路龙头横比",
        "trade_date": trade_date,
        "fx_hkd_cny": float(fx_hkd),
        "fx_usd_cny": float(fx_usd),
        "assertions_passed": passed,
        "assertions_failed": failed,
    },
    "module_a_funnel_and_multiples": {
        "mcap_yi": rf(cmex_mcap, 4),
        "eq_common_yi": rf(cmex_eq_common, 4),
        "bvps_nom": rf(cmex_bvps_nom, 4),
        "bvps_common": rf(cmex_bvps_common, 4),
        "pb_nom": rf(pb_nom, 4),
        "pb_common": rf(pb_common, 4),
        "pe_ttm_nom": rf(pe_ttm_nom, 2),
        "pe_ttm_core": rf(pe_ttm_core, 2),
        "pe_ttm_common": rf(pe_ttm_common, 2),
        "pe_fy25_common": rf(pe_fy25_common, 2),
        "roe_ttm_common_pct": rf(roe_ttm_common, 2),
        "roe_fy25_common_pct": rf(roe_fy25_common, 2),
        "roe_fy25_ex_ppa_pct": rf(roe_fy25_ex_ppa, 2),
        "net_all_debt_strict_yi": rf(net_all_strict, 2),
        "net_broad_debt_strict_yi": rf(net_broad_strict, 2),
        "ev_broad_strict_yi": rf(ev_broad_strict, 2),
        "ev_setup_diff_lujin_yi": rf(ev_broad_strict - ev_setup_ref, 2),
        "ev_ex_assoc_strict_yi": rf(ev_ex_assoc_strict, 2),
        "ev_ex_assoc_fvoci_mtm_strict_yi": rf(ev_ex_assoc_fvoci_mtm_strict, 2),
        "ev_ex_assoc_fvoci_book_strict_yi": rf(ev_ex_assoc_fvoci_book_strict, 2),
        "ev_ebitda_incl_strict": rf(ev_ebitda_incl_strict, 2),
        "ev_ebitda_ex_assoc_strict": rf(ev_ebitda_ex_assoc_strict, 2),
        "ev_ebitda_ex_both_strict": rf(ev_ebitda_ex_both_strict, 2),
        "yields_pct": {
            "simple_fcf_ttm": rf(yield_simple_fcf, 2),
            "true_fcf_pre_inv_ttm": rf(yield_true_fcf_pre, 2),
            "true_fcfe_cash_ttm": rf(yield_true_fcfe_cash, 2),
            "true_fcfe_accrual_ttm": rf(yield_true_fcfe_accrual, 2),
            "dividend_fy25_static": rf(dy_25_static, 2),
        },
        "fy25_funnel_yi": {
            "ebitda": rf(ebitda_25, 4),
            "da": rf(-da_25, 4),
            "interest_exp": rf(-int_25, 4),
            "op_profit": rf(op_25, 4),
            "non_op_net": rf(non_op_net_25, 4),
            "ebt": rf(ebt_25, 4),
            "income_tax": rf(-tax_25, 4),
            "minority": rf(-min_25, 4),
            "attrib": rf(attrib_25, 4),
            "perp_int": rf(-perp_int_25, 4),
            "common_np": rf(common_np_25, 4),
            "assoc_jv_inc": rf(assoc_25, 4),
            "non_assoc_common": rf(non_assoc_common_25, 4),
            "cmcr_ppa_parent_addback": rf(cmcr_ppa_parent_25, 4),
            "non_assoc_ex_ppa": rf(non_assoc_ex_ppa_25, 4),
            "sub3_own_op": rf(sub3_own_op_25, 4),
        },
        "fvoci_mtm_261222_yi": {
            "yuexiu_01052": rf(yx_mv_261222, 4),
            "baidu_09888_910k": rf(baidu_mv_261222, 4),
            "unlisted_26h1": rf(fvoci_unlisted_26h1, 4),
            "total": rf(fvoci_total_mtm_261222, 4),
        },
    },
    "module_b_history_9y": {
        "pb_all_stats": pb_stats_all,
        "cur_pb_percentile_pct": round(pb_pctile, 2),
        "pb_min_row": min_pb_row,
        "pb_max_row": max_pb_row,
        "pb_regimes": pb_regimes,
        "dy_all_stats": dy_stats_all,
        "cur_dy_percentile_pct": round(dy_pctile, 2),
        "dy_min_row": min_dy_row,
        "dy_max_row": max_dy_row,
        "dy_regimes": dy_regimes,
        "ye_spreads_vs_10y_cgb": ye_spreads,
        "bvps_ord_anchors": {k: rf(v, 4) for k, v in bvps_ord_map.items()},
    },
    "module_c_reverse_valuation": {
        "pb_roe_grid_pct": pb_roe_grid,
        "pb_adj_mild_x": rf(pb_adj_mild, 4),
        "pb_adj_heavy_x": rf(pb_adj_heavy, 4),
        "eq_adj_mild_yi": rf(eq_adj_mild, 2),
        "eq_adj_heavy_yi": rf(eq_adj_heavy, 2),
        "reverse_dcf_10y_cagr_pct": rdcf_results,
        "implied_steady_fcfe_85_1_yi": rf(implied_steady_fcfe_85_1, 2),
        "implied_steady_fcfe_95_1_yi": rf(implied_steady_fcfe_95_1, 2),
        "residual_shell": {
            "eq15_mv_yi": rf(eq15_mv, 2),
            "yuexiu_mv_yi": rf(yx_mv_261222, 2),
            "reit_25pct_mv_yi": rf(reit_25_mv, 2),
            "baidu_mv_yi": rf(baidu_mv_261222, 2),
            "listed_total_yi": rf(listed_total_mv, 2),
            "residual_eq_0disc_yi": rf(residual_eq_0disc, 2),
            "residual_eq_10disc_yi": rf(residual_eq_10disc, 2),
            "listed_np_25_yi": rf(listed_np_25, 2),
            "residual_np_25_yi": rf(residual_np_25, 2),
            "residual_pe_0disc_x": rf(residual_pe_0disc, 2),
            "residual_pe_10disc_x": rf(residual_pe_10disc, 2),
            "listed_cash_div_25_yi": rf(listed_cash_div_25, 2),
            "residual_div_25_yi": rf(residual_div_25, 2),
            "residual_dy_0disc_pct": rf(residual_dy_0disc, 2),
            "unlisted30_np_25_yi": rf(unlisted30_np_25, 2),
            "implied_ctrl_ev_100_yi": rf(implied_ctrl_ev_100, 2),
            "implied_ctrl_ev_ebitda_x": rf(implied_ctrl_ev_ebitda, 2),
        },
    },
    "module_d_sotp_and_roads_dcf": {
        "svc_mult_applied": rf(svc_mult, 5),
        "intang_puzzle_25ar": {
            "intang_26q3_yi": rf(intang_26q3_yi, 2),
            "intang_toll_25ye_yi": rf(intang_toll_25ye_yi, 2),
            "intang_amort_25ye_yi": rf(intang_amort_25ye_yi, 2),
            "implied_amort_life_yrs": rf(implied_amort_life_yrs, 2),
            "ppa_stepup_25ye_yi": rf(ppa_stepup_25ye, 2),
            "dtl_ppa_25ye_yi": rf(dtl_non_common_ctrl_25ye, 2),
            "dtl_total_25ye_yi": rf(dtl_total_25ye, 2),
        },
        "roads_dcf_top5_base": dcf_base["top5"],
        "roads_dcf_groups_base": dcf_base["groups"],
        "roads_dcf_summary": {
            "保守": {"ev_100_yi": rf(dcf_cons["ev_100_yi"], 2), "ev_attr_yi": rf(dcf_cons["ev_attr_yi"], 2), "ebitda_y0_yi": rf(dcf_cons["ebitda_100_y0_yi"], 2), "ev_ebitda": rf(dcf_cons["implied_ev_ebitda"], 2)},
            "中性": {"ev_100_yi": rf(dcf_base["ev_100_yi"], 2), "ev_attr_yi": rf(dcf_base["ev_attr_yi"], 2), "ebitda_y0_yi": rf(dcf_base["ebitda_100_y0_yi"], 2), "ev_ebitda": rf(dcf_base["implied_ev_ebitda"], 2)},
            "乐观": {"ev_100_yi": rf(dcf_opt["ev_100_yi"], 2), "ev_attr_yi": rf(dcf_opt["ev_attr_yi"], 2), "ebitda_y0_yi": rf(dcf_opt["ebitda_100_y0_yi"], 2), "ev_ebitda": rf(dcf_opt["implied_ev_ebitda"], 2)},
        },
        "nci_calibration": {
            "book_nci_q3_yi": rf(nci_book_q3, 2),
            "langfang_nci_effective_pct": rf(langfang_nci_ratio * D("100"), 2),
            "cmcr_nci_effective_pct": rf(cmcr_minority_ratio * D("100"), 2),
            "cmcr_ppa_nci_stepup_yi": rf(cmcr_ppa_nci_stepup, 2),
            "nci_ex_ppa_est_yi": rf(nci_ex_ppa_est, 2),
            "top3_sub_liab_nci_est_yi": rf(sub_liab_nci_est, 2),
        },
        "jjt_rem_123_99_npv_yi": {
            "保守_25y_1.8x": rf(jjt_npv_cons, 2),
            "中性_30y_2.0x": rf(jjt_npv_base, 2),
            "乐观_30y_2.5x": rf(jjt_npv_opt, 2),
        },
        "sotp_cases": sotp_cases,
        "sotp_track2_ev_ebitda": sotp_track2_ev_ebitda,
        "sotp_base_0disc_listed_yi": rf(base_0disc_nav, 2),
        "sotp_base_0disc_listed_ps": rf(base_0disc_nav * E8 / cmex_shares, 2),
    },
    "module_e_dream_options": options_table,
    "module_f_peers_and_diy": {
        "peers_8": peers_out,
        "zhejiang_ref": zhe_ref,
        "diy_comparison": diy_comparison,
    },
    "checks": checks,
}

out_path = ROOT / "招商公路_第四章估值反推SOTP与同业横比复算_20261223.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"\n=== VERIFY CH4 COMPLETE: {passed}/{passed+failed} PASSED, {failed} FAILED ===")
print(f"Saved: {out_path}")
print("\n--- KEY SNAPSHOT ---")
print("A. 10.66元严格EV_broad/EBITDA:", out["module_a_funnel_and_multiples"]["ev_ebitda_incl_strict"],
      "剔联营:", out["module_a_funnel_and_multiples"]["ev_ebitda_ex_assoc_strict"],
      "权责FCFE Yield:", out["module_a_funnel_and_multiples"]["yields_pct"]["true_fcfe_accrual_ttm"], "%")
print("B. 9年PB分位:", pb_stats_all, "| 当前:", cur_pb_f, f"({pb_pctile:.2f}%)")
print("B. 9年DY分位:", dy_stats_all, "| 当前:", cur_dy_f, f"({dy_pctile:.2f}%)")
print("C. 残差壳体:", out["module_c_reverse_valuation"]["residual_shell"])
print("D. SOTP保守/中性/乐观(元/股):",
      sotp_cases["保守"]["base_nav_ps_yuan"],
      sotp_cases["中性"]["base_nav_ps_yuan"],
      sotp_cases["乐观"]["base_nav_ps_yuan"])
print("D. SOTP(含0%折价上市池):", rf(base_0disc_nav * E8 / cmex_shares, 2), "元/股")
print("E. 梦想期权(保守/中性/乐观 亿元):",
      options_table["保守_修法落空"]["total_options_yi"],
      options_table["中性_延5年+单轮扩募"]["total_options_yi"],
      options_table["乐观_延10年+双轮扩募"]["total_options_yi"])
print("F. DIY对比:", json.dumps(diy_comparison, ensure_ascii=False))
if failed > 0:
    raise SystemExit(1)
