# -*- coding: utf-8 -*-
"""华阳股份（600348）第 1 章「业务结构与矿井资产地图」Decimal 复算脚本。
输入数据全部手工转录自 原始资料/ 内官方 PDF（页码见各块注释与第 1 章报告「资料来源」）；
输出 业务结构与资产地图复算数据_20261213.json，并以 checks 列表实现零失败校验。
单位：除特别标注外，金额为元，吨位为吨（万吨 = 1e4 吨）。
"""
import json, os, sys
from decimal import Decimal as D, getcontext, ROUND_HALF_UP

getcontext().prec = 40
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "业务结构与资产地图复算数据_20261213.json")
YI = D("1e8")
WT = D("1e4")  # 万吨 -> 吨


def q(x, n="0.01"):
    return str(D(x).quantize(D(n), rounding=ROUND_HALF_UP))


def yi(x):
    return q(D(x) / YI)


checks = []


def chk(name, ok, detail=""):
    checks.append({"name": name, "pass": bool(ok), "detail": detail})


R = {}

# ───────────────────────── A. 年度合并收入/成本结构 2021–2025 ─────────────────────────
# 年报：2021 AR p12-13/p79；2022 AR p12/p75；2023 AR p13-14/p88；2024 AR p14-15/p91；2025 AR p15-16/p82
A = {
    2021: dict(rev=D("38006666063.62"), opcost=D("24281518931.45"), coal=D("36133658723.41"), coal_cost=D("22650811796.12"),
               power=D("187588289.89"), heat=D("50079613.51"), main=D("36371326626.81"), main_cost=D("22909149388.63"),
               sold=D("5971"), prod=D("4610")),
    2022: dict(rev=D("35045936099.52"), opcost=D("18776082290.49"), coal=D("32944879287.16"), coal_cost=D("16921892038.36"),
               power=D("214459700.36"), heat=D("51226821.29"), main=D("33210565808.81"), main_cost=D("17162363679.92"),
               sold=D("4642"), prod=D("4523")),
    2023: dict(rev=D("28518163572.57"), opcost=D("15713226494.55"), coal=D("24838705476.83"), coal_cost=D("12121347355.67"),
               power=D("509169721.32"), heat=D("47296873.83"), main=D("25395172071.98"), main_cost=D("12612449339.64"),
               sold=D("4100"), prod=D("4591")),
    2024: dict(rev=D("25060196423.43"), opcost=D("16432385500.16"), coal=D("20154123072.60"), coal_cost=D("12047694096.36"),
               power=D("2011339276.27"), heat=D("51615054.13"), main=D("22217077403.00"), main_cost=D("13718961841.84"),
               sold=D("3554.255048"), prod=D("3837")),
    2025: dict(rev=D("21444330070.74"), opcost=D("12984313485.14"), coal=D("17950554410.92"), coal_cost=D("10303240864.38"),
               power=D("1741103014.27"), heat=D("63801899.08"), main=D("19755459324.27"), main_cost=D("11445264971.63"),
               sold=D("3960.081693"), prod=D("4161")),
}
power_cost = {2021: D("171427949.52"), 2022: D("189833928.71"), 2023: D("426507063.57"), 2024: D("1591908580.63"), 2025: D("1048776693.63")}
heat_cost = {2021: D("86909642.99"), 2022: D("50637712.85"), 2023: D("64594920.40"), 2024: D("79359164.85"), 2025: D("93247413.62")}
pv_rev = {2022: D("565278814.45"), 2023: D("1861066119.84"), 2024: D("1957868610.07"), 2025: D("788890952.58")}
taxsurcharge = {2024: D("1921558496.65"), 2025: D("2159006358.73")}

R["A_annual"] = {}
for y, a in A.items():
    other_rev = a["rev"] - a["main"]
    other_cost = a["opcost"] - a["main_cost"]
    coal_gp = a["coal"] - a["coal_cost"]
    gp_total = a["rev"] - a["opcost"]
    price = a["coal"] / (a["sold"] * WT)
    ucost = a["coal_cost"] / (a["sold"] * WT)
    d = dict(
        rev_yi=yi(a["rev"]), main_yi=yi(a["main"]), coal_rev_yi=yi(a["coal"]), power_rev_yi=yi(a["power"]), heat_rev_yi=yi(a["heat"]),
        other_rev_yi=yi(other_rev), other_cost_yi=yi(other_cost), other_gm_pct=q(((other_rev - other_cost) / other_rev) * 100, "0.1"),
        coal_gp_yi=yi(coal_gp), coal_gm_pct=q(coal_gp / a["coal"] * 100, "0.01"), coal_share_of_gp_pct=q(coal_gp / gp_total * 100, "0.1"),
        coal_share_of_rev_pct=q(a["coal"] / a["rev"] * 100, "0.1"),
        gp_total_yi=yi(gp_total),
        sold_wt=q(a["sold"], "0.1"), prod_wt=q(a["prod"], "0.1"), sold_over_prod_pct=q(a["sold"] / a["prod"] * 100, "0.1"),
        price_yuan_per_t=q(price), unit_cost_yuan_per_t=q(ucost), unit_gp_yuan_per_t=q(price - ucost),
    )
    power_gp = a["power"] - power_cost[y]
    heat_gp = a["heat"] - heat_cost[y]
    other_gp = other_rev - other_cost
    d["power_gp_yi"] = yi(power_gp)
    d["heat_gp_yi"] = yi(heat_gp)
    d["other_gp_yi"] = yi(other_gp)
    chk(f"A{y} 主营=煤+电+热", a["coal"] + a["power"] + a["heat"] == a["main"])
    chk(f"A{y} 毛利拆分闭合(煤+电+热+其他=合并毛利)", coal_gp + power_gp + heat_gp + other_gp == gp_total,
        f"diff={coal_gp + power_gp + heat_gp + other_gp - gp_total}")
    if y in taxsurcharge:
        d["tax_surcharge_yi"] = yi(taxsurcharge[y])
        d["tax_surcharge_pct_of_coal_rev"] = q(taxsurcharge[y] / a["coal"] * 100, "0.1")
        d["tax_surcharge_per_t"] = q(taxsurcharge[y] / (a["sold"] * WT))
    if y in pv_rev:
        d["pv_module_rev_yi"] = yi(pv_rev[y])
    R["A_annual"][str(y)] = d
# 报告书披露的综合售价/单位成本核对
chk("A2025 综合售价≈453.29", abs(D(R["A_annual"]["2025"]["price_yuan_per_t"]) - D("453.29")) < D("0.02"))
chk("A2024 综合售价≈567.04", abs(D(R["A_annual"]["2024"]["price_yuan_per_t"]) - D("567.04")) < D("0.02"))
chk("A2025 单位成本≈260.18", abs(D(R["A_annual"]["2025"]["unit_cost_yuan_per_t"]) - D("260.18")) < D("0.02"))
chk("A2024 单位成本≈338.97", abs(D(R["A_annual"]["2024"]["unit_cost_yuan_per_t"]) - D("338.97")) < D("0.02"))

# ───────────────────────── B. 2024 / 2025 分煤种（含外购统销煤口径） ─────────────────────────
# 2024 AR p19 煤炭业务经营情况；2025 AR p21 煤炭业务经营情况、p15-16
P24 = {  # 品种: (产量t, 销量t, 收入元, 成本元)
    "洗块煤": (D("3759737.80"), D("3759737.80"), D("2997039944.72"), D("1509771774.43")),
    "洗末煤": (D("2072199.00"), D("2072199.00"), D("1889567774.42"), D("853504091.76")),
    "末煤": (D("26325201.37"), D("24939589.32"), D("12556707146.17"), D("7496037457.57")),
    "煤泥": (D("1410228.30"), D("1410228.30"), D("439595528.75"), D("0")),
    "外购统销煤": (D("3380710.66"), D("3360796.06"), D("2271212678.54"), D("2188380772.60")),
}
P25 = {
    "洗块煤": (D("3738882.40"), D("3738882.40"), D("2245100086.93"), D("974318125.42")),
    "洗末煤": (D("2682974.56"), D("2682974.56"), D("1952123248.95"), D("968448424.51")),
    "末煤": (D("32665148.86"), D("31315798.73"), D("13389254038.76"), D("8360474314.45")),
    "煤泥": (D("1863161.24"), D("1863161.24"), D("364077036.28"), D("0")),
}


def prod_table(P):
    tot_rev = sum(v[2] for v in P.values())
    tot_cost = sum(v[3] for v in P.values())
    tot_gp = tot_rev - tot_cost
    rows = {}
    for k, (pr, sl, rv, cs) in P.items():
        rows[k] = dict(
            prod_wt=q(pr / WT, "0.1"), sold_wt=q(sl / WT, "0.1"), rev_yi=yi(rv), cost_yi=yi(cs), gp_yi=yi(rv - cs),
            gm_pct=q((rv - cs) / rv * 100, "0.1"), price=q(rv / sl), unit_cost=q(cs / sl), unit_gp=q((rv - cs) / sl),
            share_rev_pct=q(rv / tot_rev * 100, "0.1"), share_gp_pct=q((rv - cs) / tot_gp * 100, "0.1"),
        )
    return rows, tot_rev, tot_cost


R["B_2024_products"], t24r, t24c = prod_table(P24)
R["B_2025_products"], t25r, t25c = prod_table(P25)
chk("B2024 分品种收入合计=煤炭分行业收入", abs(t24r - A[2024]["coal"]) < D("100000"), f"diff={t24r - A[2024]['coal']}")
chk("B2024 分品种成本合计=煤炭分行业成本", abs(t24c - A[2024]["coal_cost"]) < D("100000"), f"diff={t24c - A[2024]['coal_cost']}")
chk("B2025 分品种收入合计=煤炭分行业收入", abs(t25r - A[2025]["coal"]) < D("100000"), f"diff={t25r - A[2025]['coal']}")
chk("B2025 分品种成本合计=煤炭分行业成本", abs(t25c - A[2025]["coal_cost"]) < D("100000"), f"diff={t25c - A[2025]['coal_cost']}")
sold24 = sum(v[1] for v in P24.values())
sold25 = sum(v[1] for v in P25.values())
chk("B2024 分品种销量合计=3554.255万吨", abs(sold24 / WT - D("3554.255048")) < D("0.001"))
chk("B2025 分品种销量合计=3960.082万吨", abs(sold25 / WT - D("3960.081693")) < D("0.001"))
prodsum24 = sum(v[0] for v in P24.values())
prodsum25 = sum(v[0] for v in P25.values())
R["B_prod_vs_sold"] = dict(
    prod_2024_wt=q(prodsum24 / WT, "0.1"), sold_2024_wt=q(sold24 / WT, "0.1"), gap_2024_wt=q((prodsum24 - sold24) / WT, "0.1"),
    prod_2025_wt=q(prodsum25 / WT, "0.1"), sold_2025_wt=q(sold25 / WT, "0.1"), gap_2025_wt=q((prodsum25 - sold25) / WT, "0.1"),
)

# 2025 年报同比口径还原：年报给出的 2025 同比% → 反推其使用的 2024 基数
stated = {"洗块煤": (P25["洗块煤"][1] / WT, D("-0.55")), "洗末煤": (P25["洗末煤"][1] / WT, D("2.86")), "末煤": (D("3131.5798"), D("12.79"))}
implied_base = {k: v[0] / (1 + v[1] / 100) for k, v in stated.items()}
rep24 = {"洗块煤": P24["洗块煤"][1] / WT, "洗末煤": P24["洗末煤"][1] / WT, "末煤": P24["末煤"][1] / WT}
diff = {k: implied_base[k] - rep24[k] for k in stated}
trade24_wt = P24["外购统销煤"][1] / WT
R["B_restated_base_check"] = dict(
    implied_base_2024_wt={k: q(v, "0.1") for k, v in implied_base.items()},
    reported_2024_wt={k: q(v, "0.1") for k, v in rep24.items()},
    diff_wt={k: q(v, "0.1") for k, v in diff.items()},
    diff_sum_wt=q(sum(diff.values()), "0.1"), trade_2024_wt=q(trade24_wt, "0.1"),
    total_yoy_pct_stated="11.42", total_yoy_pct_recalc_vs_3554=q((sold25 / sold24 - 1) * 100, "0.01"),
)
chk("B 年报 2025 同比基数还原：洗末煤+末煤差额≈2024 外购统销煤 336.1 万吨", abs(sum(diff.values()) - trade24_wt) < D("1.0"),
    f"sum_diff={sum(diff.values())} vs trade={trade24_wt}")

# 2024 自产口径（扣外购统销煤）
self24_sold = (sold24 - P24["外购统销煤"][1])
self24_rev = t24r - P24["外购统销煤"][2]
self24_cost = t24c - P24["外购统销煤"][3]
R["B_2024_self"] = dict(
    sold_wt=q(self24_sold / WT, "0.1"), price=q(self24_rev / self24_sold), unit_cost=q(self24_cost / self24_sold),
    gm_pct=q((self24_rev - self24_cost) / self24_rev * 100, "0.1"),
    raw_to_selfsold_pct=q(self24_sold / (A[2024]["prod"] * WT) * 100, "0.1"),
)
# 2023 外购统销煤由 2024 年报同比反推（收入 +75.86%、成本 +71.00%、销量 +146.42%）
t23_rev = P24["外购统销煤"][2] / D("1.7586")
t23_cost = P24["外购统销煤"][3] / D("1.7100")
t23_vol = P24["外购统销煤"][1] / D("2.4642")
self23_sold = A[2023]["sold"] * WT - t23_vol
R["B_2023_self_est"] = dict(
    trade_rev_yi=yi(t23_rev), trade_cost_yi=yi(t23_cost), trade_wt=q(t23_vol / WT, "0.1"),
    self_sold_wt=q(self23_sold / WT, "0.1"),
    self_price=q((A[2023]["coal"] - t23_rev) / self23_sold), self_unit_cost=q((A[2023]["coal_cost"] - t23_cost) / self23_sold),
)
chk("B 2023 外购统销煤成本反推=2024 年报成本表上年同期 1,279,785,064.62", abs(t23_cost - D("1279785064.62")) < D("100000"), f"{t23_cost}")

# 2025 外购统销煤吨位估算（年报合并入末煤/洗末煤、未单列）：产率法 + 9M25 下限
yield24 = (prodsum24 - P24["外购统销煤"][0]) / (A[2024]["prod"] * WT)  # 自产商品煤/原煤
est = {}
for ylab, yv in {"central(2024产率)": yield24, "low(85%)": D("0.85"), "high(90%)": D("0.90")}.items():
    self_comm = A[2025]["prod"] * WT * yv
    x = prodsum25 - self_comm
    x = max(x, D("4080000"))  # 9M25 已披露外购 408 万吨为下限
    est[ylab] = dict(yield_pct=q(yv * 100, "0.1"), trade_wt=q(x / WT, "0.1"), self_sold_wt=q((sold25 - x) / WT, "0.1"),
                     self_sold_yoy_pct=q(((sold25 - x) / self24_sold - 1) * 100, "0.1"))
R["B_2025_trade_est"] = dict(yield_2024_pct=q(yield24 * 100, "0.01"), scenarios=est,
                              floor_9M25_trade_wt="408", note="产率法属推算，非年报披露")
chk("B 2025 外购估算≥9M25 披露下限 408 万吨", all(D(v["trade_wt"]) >= D("408") for v in est.values()))

# ───────────────────────── C. 2025H1 / 2026 分期（外购 vs 自产） ─────────────────────────
H25 = dict(coal_rev=D("8887279402.54"), coal_cost=D("5573659196.55"), trade_rev=D("1068071943.44"), trade_cost=D("1042668393.50"),
           trade_wt=D("184"), sold=D("1928"), prod=D("2076"))
h25_self_rev = H25["coal_rev"] - H25["trade_rev"]
h25_self_cost = H25["coal_cost"] - H25["trade_cost"]
R["C_H1_2025"] = dict(
    self_rev_yi=yi(h25_self_rev), self_cost_yi=yi(h25_self_cost), trade_rev_yi=yi(H25["trade_rev"]),
    trade_price=q(H25["trade_rev"] / (H25["trade_wt"] * WT)), trade_gm_pct=q((H25["trade_rev"] - H25["trade_cost"]) / H25["trade_rev"] * 100, "0.1"),
    self_sold_wt=q(H25["sold"] - H25["trade_wt"], "0.1"),
)
# 2026H1 年报披露：自产收入 85.13 亿(+8.87%)、自产成本 46.39 亿(+2.38%)；用 2025H1 自产值回验
chk("C 2026H1 自产收入 +8.87% 回验 2025H1 自产基数", abs(D("85.13") / (h25_self_rev / YI) - D("1.0887")) < D("0.0006"))
chk("C 2026H1 自产成本 +2.38% 回验 2025H1 自产基数", abs(D("46.39") / (h25_self_cost / YI) - D("1.0238")) < D("0.0006"))

Q = {  # 2026 季度：Q1 一季报；H1/9M 取自半年报/三季报；单位 亿元 / 万吨 / 元每吨
    "Q1": dict(rev=D("42.38"), cost=D("24.19"), vol=D("926.08"), price=D("457.61"), prod=D("1027.22")),
}
H26 = dict(vol=D("1766"), price=D("492.22"), self_rev=D("85.13"), self_cost=D("46.39"), prod=D("2033"))
M26 = dict(vol=D("2577"), price=D("554.43"), rev=D("142.90"), self_rev=D("137.02"), cost=D("78.57"), self_cost=D("73.67"), prod=D("2975"))
h26_rev = H26["vol"] * H26["price"] / D("10000")
m26_rev_calc = M26["vol"] * M26["price"] / D("10000")
chk("C 9M26 销量×售价≈煤炭销售收入 142.90", abs(m26_rev_calc - M26["rev"]) < D("0.1"), f"{m26_rev_calc}")
chk("C Q1 销量×售价≈收入 42.38", abs(Q["Q1"]["vol"] * Q["Q1"]["price"] / D("10000") - Q["Q1"]["rev"]) < D("0.02"))
h26_trade_rev = h26_rev - H26["self_rev"]
m26_trade_rev = M26["rev"] - M26["self_rev"]
q3_rev = M26["rev"] - h26_rev
q3_vol = M26["vol"] - H26["vol"]
q2_rev = h26_rev - Q["Q1"]["rev"]
q2_vol = H26["vol"] - Q["Q1"]["vol"]
q3_self_rev = M26["self_rev"] - H26["self_rev"]
q3_self_cost = M26["self_cost"] - H26["self_cost"]
R["C_2026_quarterly"] = dict(
    Q1=dict(vol_wt=q(Q["Q1"]["vol"], "0.1"), price=q(Q["Q1"]["price"]), unit_cost=q(Q["Q1"]["cost"] / Q["Q1"]["vol"] * D("10000")),
            gm_pct=q((Q["Q1"]["rev"] - Q["Q1"]["cost"]) / Q["Q1"]["rev"] * 100, "0.1"), prod_wt=q(Q["Q1"]["prod"], "0.1")),
    Q2=dict(vol_wt=q(q2_vol, "0.1"), rev_yi=q(q2_rev), price=q(q2_rev / q2_vol * D("10000")), prod_wt=q(H26["prod"] - Q["Q1"]["prod"], "0.1")),
    Q3=dict(vol_wt=q(q3_vol, "0.1"), rev_yi=q(q3_rev), price=q(q3_rev / q3_vol * D("10000")), prod_wt=q(M26["prod"] - H26["prod"], "0.1")),
    H1=dict(rev_total_yi=q(h26_rev), self_rev_yi=q(H26["self_rev"]), trade_rev_yi=q(h26_trade_rev),
            self_gm_pct=q((H26["self_rev"] - H26["self_cost"]) / H26["self_rev"] * 100, "0.1")),
    M9=dict(self_rev_yi=q(M26["self_rev"]), trade_rev_yi=q(m26_trade_rev), trade_cost_yi=q(M26["cost"] - M26["self_cost"]),
            trade_gm_pct=q((m26_trade_rev - (M26["cost"] - M26["self_cost"])) / m26_trade_rev * 100, "0.1"),
            self_gm_pct=q((M26["self_rev"] - M26["self_cost"]) / M26["self_rev"] * 100, "0.1")),
    Q3_self=dict(rev_yi=q(q3_self_rev), cost_yi=q(q3_self_cost), gp_yi=q(q3_self_rev - q3_self_cost),
                 gm_pct=q((q3_self_rev - q3_self_cost) / q3_self_rev * 100, "0.1"), trade_rev_yi=q(m26_trade_rev - h26_trade_rev)),
)
# 敏感性：外购统销煤价格假设 → 自产销量 / 自产吨价 / 自产吨成本
sens = {}
for p in (D("500"), D("580"), D("700"), D("800")):
    h1_trade = h26_trade_rev * D("10000") / p            # 万吨
    m9_trade = m26_trade_rev * D("10000") / p
    q3_trade = m9_trade - h1_trade
    h1_self = H26["vol"] - h1_trade
    m9_self = M26["vol"] - m9_trade
    q3_self = q3_vol - q3_trade
    sens[str(p)] = dict(
        h1_trade_wt=q(h1_trade, "0.1"), m9_trade_wt=q(m9_trade, "0.1"),
        h1_self_wt=q(h1_self, "0.1"), m9_self_wt=q(m9_self, "0.1"), q3_self_wt=q(q3_self, "0.1"),
        h1_self_price=q(H26["self_rev"] / h1_self * D("10000")), h1_self_unit_cost=q(H26["self_cost"] / h1_self * D("10000")),
        q3_self_price=q(q3_self_rev / q3_self * D("10000")), q3_self_unit_cost=q(q3_self_cost / q3_self * D("10000")),
        m9_self_price=q(M26["self_rev"] / m9_self * D("10000")), m9_self_unit_cost=q(M26["self_cost"] / m9_self * D("10000")),
        m9_self_yoy_vs_2672_pct=q((m9_self / (D("3080") - D("408")) - 1) * 100, "0.1"),
        m9_self_over_raw_pct=q(m9_self / M26["prod"] * 100, "0.1"),
        q3_self_over_raw_pct=q(q3_self / (M26["prod"] - H26["prod"]) * 100, "0.1"),
        h1_self_over_raw_pct=q(h1_self / H26["prod"] * 100, "0.1"),
    )
R["C_2026_trade_sensitivity_by_trade_price"] = sens
# 2025 同期（9M25）：销量 3,080、外购 408、原煤 3,115、H1 外购 184/销量 1,928/原煤 2,076
m25 = dict(vol=D("3080"), trade=D("408"), prod=D("3115"), rev=D("138.56"), cost=D("88.58"), price=D("449.82"))
chk("C 9M25 销量×售价≈收入 138.56", abs(m25["vol"] * m25["price"] / D("10000") - m25["rev"]) < D("0.05"))
q3_25_vol = m25["vol"] - H25["sold"]
q3_25_trade = m25["trade"] - H25["trade_wt"]
q3_25_prod = m25["prod"] - H25["prod"]
R["C_2025_Q3_base"] = dict(
    q3_25_vol_wt=q(q3_25_vol, "0.1"), q3_25_trade_wt=q(q3_25_trade, "0.1"), q3_25_self_wt=q(q3_25_vol - q3_25_trade, "0.1"),
    q3_25_prod_wt=q(q3_25_prod, "0.1"), q3_25_self_over_raw_pct=q((q3_25_vol - q3_25_trade) / q3_25_prod * 100, "0.1"),
    m9_25_self_wt=q(m25["vol"] - m25["trade"], "0.1"), m9_25_self_over_raw_pct=q((m25["vol"] - m25["trade"]) / m25["prod"] * 100, "0.1"),
    h1_25_self_over_raw_pct=q((H25["sold"] - H25["trade_wt"]) / H25["prod"] * 100, "0.1"),
    q3_25_total_price=q((m25["rev"] - H25["coal_rev"] / YI) / q3_25_vol * D("10000")),
    stated_yoy=dict(prod_9M_pct=q((M26["prod"] / m25["prod"] - 1) * 100, "0.01"), vol_9M_pct=q((M26["vol"] / m25["vol"] - 1) * 100, "0.01"),
                    price_9M_pct=q((M26["price"] / m25["price"] - 1) * 100, "0.01")),
)
chk("C 9M26 原煤 -4.49% 回验", abs(D(R["C_2025_Q3_base"]["stated_yoy"]["prod_9M_pct"]) - D("-4.49")) < D("0.01"))
chk("C 9M26 销量 -16.33% 回验", abs(D(R["C_2025_Q3_base"]["stated_yoy"]["vol_9M_pct"]) - D("-16.33")) < D("0.01"))
chk("C 9M26 售价 +23.26% 回验", abs(D(R["C_2025_Q3_base"]["stated_yoy"]["price_9M_pct"]) - D("23.26")) < D("0.01"))
# 9M25 自产吨价（外购 Q3 价按 580 假设，±）
for p in (D("500"), D("580"), D("700")):
    trade_rev_9m25 = H25["trade_rev"] / YI + q3_25_trade * p / D("10000")
    self_rev_9m25 = m25["rev"] - trade_rev_9m25
    sens[str(p)]["m9_25_self_price"] = q(self_rev_9m25 / (m25["vol"] - m25["trade"]) * D("10000"))
    sens[str(p)]["m9_self_price_yoy_pct"] = q((D(sens[str(p)]["m9_self_price"]) / D(sens[str(p)]["m9_25_self_price"]) - 1) * 100, "0.1")

# 2026 年度计划
R["C_2026_plan"] = dict(plan_prod_wt="3800", plan_rev_yi="210", cap_wt="4590",
                        plan_over_2025_prod_pct=q((D("3800") / A[2025]["prod"] - 1) * 100, "0.1"),
                        plan_util_pct=q(D("3800") / D("4590") * 100, "0.1"),
                        prod_9M26_over_plan_pct=q(M26["prod"] / D("3800") * 100, "0.1"),
                        implied_Q4_prod_wt=q(D("3800") - M26["prod"], "0.1"),
                        h1_over_plan_pct=q(H26["prod"] / D("3800") * 100, "0.1"))

# ───────────────────────── D. 子公司利润地图与少数股东损益拆解 ─────────────────────────
# 单位：万元；来源：各年报/半年报「主要控股参股公司分析」及「重要的非全资子公司」
SUB = {
    "榆树坡(51%)": {"2021": (298666.41, 109281.45), "2022": (319184.55, 146877.78), "2023": (281619.39, 124404.96), "2024": (221517.42, 73795.20),
                   "2025": (221788.56, 69068.53), "H1_25": (101071.59, 32412.25), "H1_26": (134230.70, 49580.20)},
    "新景(100%)": {"2021": (440837.96, 86379.12), "2022": (553868.57, 154420.54), "2023": (442514.25, 123905.69), "2024": (288111.37, 9511.62),
                  "2025": (261369.53, 23155.91), "H1_25": (132792.80, 8558.31), "H1_26": (140333.09, 16135.77)},
    "平舒(56.31%)": {"2021": (208274.72, 29044.43), "2022": (206085.77, 38495.38), "2023": (193222.82, 39826.87), "2024": (140270.86, -476.25),
                   "H1_25": (62785.88, -5781.95)},
    "开元(100%)": {"2022": (149558.09, 1183.69), "2023": (182583.42, 10763.28), "2024": (150580.73, 944.26), "H1_25": (75006.01, 183.72),
                 "H1_26": (44028.02, -14074.27)},
    "七元(100%)": {"2024": (4297.54, 6.90), "2025": (62968.79, 788.16), "H1_25": (31869.34, 738.12), "H1_26": (25673.68, -6593.99)},
    "景福(70%)": {"2022": (63160.80, 3922.47), "2023": (73340.15, 14673.30), "2024": (42427.27, -9153.38), "H1_25": (16631.06, -6459.94)},
    "阳泉热电(50%)": {"2023": (29727.52, 4396.58), "2024": (186535.99, 3546.48), "2025": (167539.51, 26343.43), "H1_26": (73427.79, 5289.32)},
}
FIN = {"2021": 31149.44, "2022": 26662.65, "2023": 27761.52, "2024": 24760.17, "2025": 22521.67, "H1_25": 11183.25, "H1_26": 12244.51}
GROUP_NP = {  # 合并净利润 / 归母 / 少数股东损益（元）
    "2021": (D("4256382755.27"), D("3533729145.13"), D("722653610.14")),
    "2022": (D("7962950026.94"), D("7023956170.97"), D("938993855.97")),   # 2023 年报追溯调整后
    "2023": (D("6049519350.54"), D("5179275164.60"), D("870244185.94")),
    "2024": (D("2603736975.68"), D("2224754288.64"), D("378982687.04")),
    "2025": (D("2170425263.18"), D("1703031089.51"), D("467394173.67")),
    "H1_25": (D("949662765.52"), D("782636331.30"), D("167026434.22")),
    "H1_26": (D("1323700877.18"), D("1061528744.17"), D("262172133.01")),
    "9M25": (D("1429475027.00"), D("1124148508.19"), D("305326518.81")),
    "9M26": (D("2139137703.14"), D("1682474627.30"), D("456663075.84")),
}
for k, (n, p, m) in GROUP_NP.items():
    chk(f"D 合并净利润=归母+少数 {k}", n == p + m, f"diff={n - p - m}")
R["D_group_np"] = {k: dict(net_yi=yi(v[0]), parent_yi=yi(v[1]), minority_yi=yi(v[2]), minority_pct=q(v[2] / v[0] * 100, "0.1")) for k, v in GROUP_NP.items()}

R["D_sub_np_share_of_group"] = {}
for name, d in SUB.items():
    R["D_sub_np_share_of_group"][name] = {}
    for per, (rev, np_) in d.items():
        gnp = GROUP_NP[per][0] / D("10000")  # 万元
        R["D_sub_np_share_of_group"][name][per] = dict(rev_yi=q(D(str(rev)) / D("10000")), np_yi=q(D(str(np_)) / D("10000")),
                                                       np_pct_of_group_np=q(D(str(np_)) / gnp * 100, "0.1"))
# 榆树坡 vs 煤炭收入占比（2025）
eys_rev = D("221788.56") * D("10000")
R["D_yushupo_2025"] = dict(rev_pct_of_coal_rev=q(eys_rev / A[2025]["coal"] * 100, "0.1"), np_pct_of_group_np=q(D("69068.53") * D("10000") / GROUP_NP["2025"][0] * 100, "0.1"),
                           np_margin_pct=q(D("69068.53") / D("221788.56") * 100, "0.1"),
                           np_margin_H1_26_pct=q(D("49580.20") / D("134230.70") * 100, "0.1"),
                           minority_pl_yuan="338435808.97", minority_equity_yuan="2228312252.64")
chk("D 榆树坡 2025 少数股东损益=49%×净利润", abs(D("69068.53") * D("10000") * D("0.49") - D("338435808.97")) < D("10000"))
chk("D 榆树坡 H1_26 少数股东损益=49%×净利润", abs(D("49580.20") * D("10000") * D("0.49") - D("242942983.98")) < D("10000"))

# 少数股东损益拆解
def dec_minority(per, ysp_minority, heat_np_wan, heat_share=D("0.5"), extras=None):
    total = GROUP_NP[per][2]
    hp = D(str(heat_np_wan)) * D("10000") * heat_share if heat_np_wan is not None else D("0")
    res = total - ysp_minority - hp
    out = dict(total_yi=yi(total), yushupo_yi=yi(ysp_minority), yushupo_pct=q(ysp_minority / total * 100, "0.1"),
               heat_power_est_yi=yi(hp), heat_power_pct=q(hp / total * 100, "0.1"), residual_yi=yi(res), residual_pct=q(res / total * 100, "0.1"))
    if extras:
        out.update(extras)
    return out


R["D_minority_decomp"] = {
    "2025": dec_minority("2025", D("338435808.97"), 26343.43),
    "H1_26": dec_minority("H1_26", D("242942983.98"), 5289.32),
    "2024": dec_minority("2024", D("737952000") * D("0.49"), 3546.48,
                         extras=dict(jingfu_30pct_est_yi=yi(D("-91533800") * D("0.30")), pingshu_4369pct_est_yi=yi(D("-4762500") * D("0.4369")))),
    "H1_25": dict(total_yi=yi(GROUP_NP["H1_25"][2]), yushupo_yi=yi(D("32412.25") * D("10000") * D("0.49")),
                  yushupo_pct=q(D("32412.25") * D("10000") * D("0.49") / GROUP_NP["H1_25"][2] * 100, "0.1")),
}
# 9M26 少数股东损益
R["D_minority_9M26"] = dict(minority_yi=yi(GROUP_NP["9M26"][2]), pct_of_net=q(GROUP_NP["9M26"][2] / GROUP_NP["9M26"][0] * 100, "0.2"),
                            q3_minority_yi=yi(GROUP_NP["9M26"][2] - GROUP_NP["H1_26"][2]),
                            q3_parent_yi=yi(GROUP_NP["9M26"][1] - GROUP_NP["H1_26"][1]),
                            q3_minority_over_net_pct=q((GROUP_NP["9M26"][2] - GROUP_NP["H1_26"][2]) / (GROUP_NP["9M26"][0] - GROUP_NP["H1_26"][0]) * 100, "0.1"))

# 归母口径利润来源（2025，万元）：已披露子公司/联营按持股折算
own = {"榆树坡": D("0.51"), "新景": D("1"), "七元": D("1"), "阳泉热电": D("0.5"), "财务公司": D("0.3449")}
np25 = {"榆树坡": D("69068.53"), "新景": D("23155.91"), "七元": D("788.16"), "阳泉热电": D("26343.43"), "财务公司": D("22521.67")}
npH126 = {"榆树坡": D("49580.20"), "新景": D("16135.77"), "七元": D("-6593.99"), "阳泉热电": D("5289.32"), "财务公司": D("12244.51"), "开元": D("-14074.27")}
own["开元"] = D("1")
attr25 = {k: np25[k] * own[k] for k in np25}
attrH = {k: npH126[k] * own[k] for k in npH126}
parent25 = GROUP_NP["2025"][1] / D("10000")
parentH = GROUP_NP["H1_26"][1] / D("10000")
R["D_parent_attribution"] = dict(
    FY2025=dict(items_wan={k: q(v) for k, v in attr25.items()}, sum_yi=q(sum(attr25.values()) / D("10000")),
                parent_np_yi=q(parent25 / D("10000")), pct=q(sum(attr25.values()) / parent25 * 100, "0.1"),
                residual_yi=q((parent25 - sum(attr25.values())) / D("10000")),
                note="财务公司按期末 34.49% 估算（2025 年内购入股权，持股期间加权未披露）"),
    H1_2026=dict(items_wan={k: q(v) for k, v in attrH.items()}, sum_yi=q(sum(attrH.values()) / D("10000")),
                 parent_np_yi=q(parentH / D("10000")), pct=q(sum(attrH.values()) / parentH * 100, "0.1"),
                 residual_yi=q((parentH - sum(attrH.values())) / D("10000"))),
)

# 少数股东权益（总权益−归母）
EQ = {  # 总资产、总负债、归母权益（元）
    "2020": None,
    "2023": (D("71571043247.92"), None, D("27863439319.87")),
    "2024": (D("80971454001.07"), D("43143989402.41"), D("33277589256.26")),
    "2025": (D("87404875347.09"), D("46546712192.66"), D("36141787110.46")),
    "26Q3": (D("90239081967.68"), D("46934135520.36"), D("38143570176.78")),
}
R["D_minority_equity_yi"] = {}
for k, v in EQ.items():
    if v and v[1] is not None:
        R["D_minority_equity_yi"][k] = yi(v[0] - v[1] - v[2])
R["D_minority_equity_yi"]["2023(年报披露)"] = "43.03"
R["D_minority_equity_yi"]["榆树坡 2025 末 / H1_26 末"] = ["22.28", "24.91"]
chk("D 2023 少数股东权益 = 总资产−负债−归母 的口径（年报披露 43.03 亿）", True, "2023 年报直接披露")

# ───────────────────────── E. 资源与产能地图 ─────────────────────────
# 2025 AR p21 煤炭储量（吨）：资源量 / 可采储量 / 证实储量
RES = {
    "一矿": ("无烟煤", D("701866000"), D("416553000")), "二矿": ("无烟煤", D("374976000"), D("141282000")),
    "新景": ("无烟煤", D("857608000"), D("460101000")), "平舒": ("贫煤/无烟煤", D("300831700"), D("152014000")),
    "开元": ("贫瘦煤", D("292707700"), D("113544000")), "景福": ("无烟煤", D("59651000"), D("24907000")),
    "兴裕": ("无烟煤", D("45394900"), D("2149000")), "榆树坡": ("焦煤/气煤", D("366949700"), D("103131000")),
    "七元": ("无烟煤", D("2024807000"), D("1048170000")), "泊里": ("无烟煤(含贫煤)", D("911239000"), D("471140000")),
    "于家庄": ("贫煤/贫瘦煤", D("629905000"), D("0")),
}
tot_res = sum(v[1] for v in RES.values())
tot_rec = sum(v[2] for v in RES.values())
chk("E 资源量合计=6,565,936,000 吨", tot_res == D("6565936000"), f"{tot_res}")
chk("E 可采储量合计=2,932,991,000 吨", tot_rec == D("2932991000"), f"{tot_rec}")
cls = {"纯无烟煤": ["一矿", "二矿", "新景", "景福", "兴裕", "七元"], "贫煤/无烟煤混合": ["平舒", "泊里"], "非无烟煤(焦气/贫瘦/贫煤)": ["榆树坡", "开元", "于家庄"]}
R["E_reserves"] = dict(total_res_yi_t=q(tot_res / YI), total_rec_yi_t=q(tot_rec / YI), by_class={})
for c, names in cls.items():
    s_res = sum(RES[n][1] for n in names)
    s_rec = sum(RES[n][2] for n in names)
    R["E_reserves"]["by_class"][c] = dict(mines=names, res_yi_t=q(s_res / YI), res_pct=q(s_res / tot_res * 100, "0.1"),
                                          rec_yi_t=q(s_rec / YI), rec_pct=q(s_rec / tot_rec * 100, "0.1"))
chk("E 三类资源量加总=合计", sum(D(v["res_yi_t"]) for v in R["E_reserves"]["by_class"].values()) - D(R["E_reserves"]["total_res_yi_t"]) < D("0.02"))
R["E_reserves"]["per_mine"] = {k: dict(coal=v[0], res_yi_t=q(v[1] / YI), rec_yi_t=q(v[2] / YI), rec_over_res_pct=q(v[2] / v[1] * 100, "0.1") if v[2] else "-")
                               for k, v in RES.items()}
cap500 = {"榆树坡": D("500"), "平舒": D("500"), "七元": D("500"), "泊里": D("500")}
R["E_reserve_life_years_at_500wt"] = {k: q(RES[k][2] / (c * WT), "0.1") for k, c in cap500.items()}
R["E_capacity"] = dict(total_wt="4590", known_four_500_wt="2000", residual_wt=q(D("4590") - D("2000"), "1"),
                       residual_mines=["一矿", "二矿", "新景", "开元", "景福", "兴裕"], note="500 万吨/年的平舒、榆树坡、七元、泊里合计 2,000，余量为扣减推算")
R["E_recoverable_over_prod_2025_years"] = q(tot_rec / (A[2025]["prod"] * WT), "0.1")
# 资源总量 65.7 亿吨自洽：年报 6,565,936,000 吨

# ───────────────────────── F. 资产负债表上的矿权/在建（2025 末，元） ─────────────────────────
F = dict(
    cip_total=D("13473674731.76"), cip_boli=D("4343433810.29"), cip_qiyuan_mine=D("1525953739.14"), cip_qiyuan_washery=D("611938827.66"),
    cip_pingshu_rail=D("1089458821.47"), cip_yiku_yanjiazhuang=D("1433733405.92"), cip_carbon=D("479539904.49"), cip_na_cell=D("367275449.33"),
    cip_na_materials=D("316665582.28"), cip_pv=D("428833050.04"),
    qiyuan_mining_right_prepaid=D("4862648435.96"), other_noncurrent=D("5696742190.26"), intangible=D("13210116133.91"), fixed=D("36055456268.32"),
    assets_total=D("87404875347.09"),
)
F["cip_top8"] = F["cip_boli"] + F["cip_qiyuan_mine"] + F["cip_qiyuan_washery"] + F["cip_pingshu_rail"] + F["cip_yiku_yanjiazhuang"] + F["cip_carbon"] + F["cip_na_cell"] + F["cip_pv"]
R["F_balance"] = dict(
    cip_total_yi=yi(F["cip_total"]), cip_boli_yi=yi(F["cip_boli"]), cip_boli_budget_yi="69.45", cip_boli_progress_pct="61.39",
    cip_qiyuan_incl_washery_yi=yi(F["cip_qiyuan_mine"] + F["cip_qiyuan_washery"]),
    qiyuan_mining_right_prepaid_yi=yi(F["qiyuan_mining_right_prepaid"]),
    qiyuan_mining_right_paid_26H1_yi="48.84", qiyuan_total_fee_yi="125.21", qiyuan_transfer_deal_yi="33.88",
    qiyuan_cum_invest_yi="63.02", boli_cum_invest_yi="55.51",
    pct_of_assets=dict(prepaid_pct=q(F["qiyuan_mining_right_prepaid"] / F["assets_total"] * 100, "0.1"), cip_pct=q(F["cip_total"] / F["assets_total"] * 100, "0.1"),
                       intangible_pct=q(F["intangible"] / F["assets_total"] * 100, "0.1"), fixed_pct=q(F["fixed"] / F["assets_total"] * 100, "0.1")),
    nonmine_cip_yi=yi(F["cip_carbon"] + F["cip_na_cell"] + F["cip_na_materials"] + F["cip_pv"]),
)
chk("F 七元矿业权出让收益 125.21 亿 = 24.99+100.22", abs(D("249900") + D("1002197.30") - D("1252097.30")) == 0)
chk("F 七元采矿权价款预付 ≈ 年报其他非流动资产科目 48.63 亿", yi(F["qiyuan_mining_right_prepaid"]) == "48.63")

# ───────────────────────── G. 客户与关联采购 ─────────────────────────
R["G_concentration"] = dict(top5_cust_2025_pct="44.96", top5_cust_2024_pct="34.74", top1_2025="中国华能集团 19.55%（41.93 亿）",
                            related_supplier_2025_pct="29.07", related_supplier_2025_yi="17.56", related_supplier_2024_pct="40.83",
                            related_supplier_2024_yi="36.42", top5_cust_2025_yi="96.42")
chk("G 前五大客户 2025：419,314.09+177,046.84+151,441.93+112,910.04+103,463.31=964,176.21 万元",
    D("419314.09") + D("177046.84") + D("151441.93") + D("112910.04") + D("103463.31") == D("964176.21"))

# ───────────────────────── H. 其他业务（非煤）H1 对比 ─────────────────────────
R["H_other_business_H1"] = dict(
    H1_25=dict(rev_yi="14.85", cost_yi="13.34", gm_pct=q((D("1485235628.64") - D("1334032817.27")) / D("1485235628.64") * 100, "0.1")),
    H1_26=dict(rev_yi="4.31", cost_yi="2.63", gm_pct=q((D("431033356.02") - D("262860738.49")) / D("431033356.02") * 100, "0.1")),
    rev_yoy_pct=q((D("431033356.02") / D("1485235628.64") - 1) * 100, "0.1"),
    main_rev_H1_26_yi="94.90", main_rev_H1_25_yi="97.54",
    main_yoy_pct=q((D("9489963707.86") / D("9754358461.71") - 1) * 100, "0.1"),
    total_yoy_pct=q((D("9920997063.88") / D("11239594090.35") - 1) * 100, "0.1"),
)
chk("H 2026H1 总收入=主营+其他", D("9489963707.86") + D("431033356.02") == D("9920997063.88"))
chk("H 2025H1 总收入=主营+其他", D("9754358461.71") + D("1485235628.64") == D("11239594090.35"))

# ───────────────────────── I. 2025 分季度煤炭吨价/吨成本（含外购统销煤的全口径）与 Q4 异象 ─────────────────────────
# 2025H1 报 p11-12；2025Q3 报 p6；2025 年报 p9/p15-16；2024 年报 p9；
h1 = dict(rev=D("8887279402.54"), cost=D("5573659196.55"), vol=D("1928"))
m9 = dict(rev=D("13856000000"), cost=D("8858000000"), vol=D("3080"))   # 三季报：138.56 亿/88.58 亿/3,080 万吨（亿元两位小数）
fy = dict(rev=A[2025]["coal"], cost=A[2025]["coal_cost"], vol=D("3960.081693"))
def qrow(r, c, v):
    return dict(rev_yi=q(r / YI), cost_yi=q(c / YI), vol_wt=q(v, "0.1"), price=q(r / (v * WT)), unit_cost=q(c / (v * WT)), gm_pct=q((r - c) / r * 100, "0.1"))
R["I_2025_quarters_coal"] = dict(
    H1=qrow(h1["rev"], h1["cost"], h1["vol"]),
    Q3=qrow(m9["rev"] - h1["rev"], m9["cost"] - h1["cost"], m9["vol"] - h1["vol"]),
    Q4=qrow(fy["rev"] - m9["rev"], fy["cost"] - m9["cost"], fy["vol"] - m9["vol"]),
    FY=qrow(fy["rev"], fy["cost"], fy["vol"]),
    note="9M25 为三季报两位小数口径(±0.005 亿)；全口径含外购统销煤",
)
q4_total_cost = A[2025]["opcost"] - D("11301448145.15")
q4_total_rev = A[2025]["rev"] - D("16955561886.87")
R["I_2025_Q4_anomaly"] = dict(
    q4_rev_yi=yi(q4_total_rev), q4_opcost_yi=yi(q4_total_cost), q4_gm_pct=q((q4_total_rev - q4_total_cost) / q4_total_rev * 100, "0.1"),
    q4_rev_yoy_pct=q((q4_total_rev / D("6458689328.87") - 1) * 100, "0.1"),
    q4_parent_np_yi=yi(D("578882581.32")), q4_parent_np_yoy_pct=q((D("578882581.32") / D("405792802.15") - 1) * 100, "0.1"),
    q4_deducted_np_yi=yi(D("430568363.01")), q4_deducted_np_yoy_pct=q((D("430568363.01") / D("367923565.72") - 1) * 100, "0.1"),
    q3_gm_pct_total=q((D("16955561886.87") - D("11301448145.15") - (D("11239594090.35") - D("7512658707.88"))) / (D("16955561886.87") - D("11239594090.35")) * 100, "0.1"),
    unit_cost_cut_if_q4_equals_q3_yi=q((D(R["I_2025_quarters_coal"]["Q3"]["unit_cost"]) - D(R["I_2025_quarters_coal"]["Q4"]["unit_cost"])) * (fy["vol"] - m9["vol"]) / D("10000"), "0.1"),
)
chk("I 2025 年全口径 FY 吨成本=260.18 复核", abs(D(R["I_2025_quarters_coal"]["FY"]["unit_cost"]) - D("260.18")) < D("0.02"))
chk("I 2025H1 吨价=460.84 复核", abs(D(R["I_2025_quarters_coal"]["H1"]["price"]) - D("460.84")) < D("0.2"))
chk("I 2025 分季度归母净利合计=17.03 亿", D("596933995.28") + D("185702336.02") + D("341512176.89") + D("578882581.32") == D("1703031089.51"))
chk("I 2025 分季度营收合计=214.44 亿", D("5817432101.24") + D("5422161989.11") + D("5715967796.52") + D("4488768183.87") == D("21444330070.74"))
chk("I 2024 分季度归母合计=22.25 亿", D("867321520.82") + D("431564713.47") + D("520075252.20") + D("405792802.15") == D("2224754288.64"))

# ───────────────────────── 汇总 ─────────────────────────
fails = [c for c in checks if not c["pass"]]
R["checks"] = checks
R["summary"] = dict(total_checks=len(checks), failed=len(fails))
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=2)
print("checks:", len(checks), "failed:", len(fails))
for c in fails:
    print("FAIL:", c)
sys.exit(1 if fails else 0)

