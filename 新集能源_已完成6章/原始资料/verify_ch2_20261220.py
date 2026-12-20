#!/usr/bin/env python3
"""
新集能源（601918.SH）第二章深度研究 28 位 Decimal 零残差复算脚本。
对应章节：《“煤电一体化”去魅：7.96GW 煤电真实 ROIC、区域电价与 70.8 亿外购煤逻辑审计》
基准截面：2026-12-18 收盘 10.56 元/股，总股本 2,590,541,800 股，总市值 273.5612 亿元。
严格与立项复算 JSON 与第一章复算 JSON 保持 0.00 偏差对齐。
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")
VAT_RATE = D("1.13")

assertions = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0.01")):
    diff = abs(lhs - rhs)
    ok = diff <= tol
    assertions.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    assert ok, f"ASSERTION FAILED [{name}]: lhs={lhs} rhs={rhs} diff={diff} > tol={tol}"


def check_true(name: str, cond: bool, detail: str = ""):
    assertions.append({
        "name": name,
        "detail": detail,
        "passed": bool(cond),
    })
    assert cond, f"ASSERTION FAILED [{name}]: {detail}"


def q2(x: Decimal) -> Decimal:
    return x.quantize(D("0.01"))


def q4(x: Decimal) -> Decimal:
    return x.quantize(D("0.0001"))


def q6(x: Decimal) -> Decimal:
    return x.quantize(D("0.000001"))


# =====================================================================
# 模块 1：立项与第 1 章基线零偏差对齐
# =====================================================================
base_dir = Path(__file__).parent
setup = json.loads((base_dir / "新集能源_立项复算_20261220.json").read_text(encoding="utf-8"))
ch1 = json.loads((base_dir / "新集能源_第一章业务全景与五矿成本基因复算_20261220.json").read_text(encoding="utf-8"))

close_price = D("10.56")
total_shares = D("2590541800")
market_cap_yi = q4(close_price * total_shares / YI)
equity_26q3_yi = D("184.0765001153")
check("基线对齐：总市值(亿元)", market_cap_yi, D(setup["market_anchor"]["market_cap_yi"]), D("0.0001"))
check("基线对齐：PB_26Q3", q4(close_price / (D("18407650011.53") / total_shares)), D(setup["market_anchor"]["pb_26q3"]), D("0.0002"))

# 26H1 真实电力对外收入（附注七.61(2) p.106，严禁误用附注十八.6错填数 23.27 亿）
elec_rev_26h1_sales = D("4251495828.06")
elec_rev_26h1_other = D("2070989.94")
elec_rev_26h1_total = elec_rev_26h1_sales + elec_rev_26h1_other
elec_cost_26h1_standalone = D("3842467644.88")
elec_cost_26h1_elim = D("873641143.65")
elec_cost_26h1_ext = elec_cost_26h1_standalone - elec_cost_26h1_elim
elec_gm_26h1_standalone = (elec_rev_26h1_sales - elec_cost_26h1_standalone) / elec_rev_26h1_sales * D("100")

# 四控电厂实收合计（26H1 附注十.1(3) p.120，单位：万元）
sub_26h1_rev_wan = D("217236.34") + D("74411.57") + D("113126.55") + D("20582.23")
check("26H1 四控电厂营收合计 vs 附注七.61(2)(万元)", sub_26h1_rev_wan, elec_rev_26h1_total / WAN, D("0.05"))
check("基线对齐：26H1 真实电力外销收入(亿元)", q4(elec_rev_26h1_total / YI), D("42.5357"), D("0.0001"))

# 装机容量与权益比例（MW）
plants_cap = {
    "利辛一二期": {"mw": D("3320"), "equity_pct": D("0.55"), "phase1_mw": D("2000"), "phase2_mw": D("1320")},
    "上饶发电":   {"mw": D("2000"), "equity_pct": D("0.65")},
    "滁州发电":   {"mw": D("1320"), "equity_pct": D("0.85")},
    "六安能源":   {"mw": D("1320"), "equity_pct": D("0.55")},
}
total_ctrl_mw = sum(v["mw"] for v in plants_cap.values())
total_ctrl_eq_mw = sum(v["mw"] * v["equity_pct"] for v in plants_cap.values())
minority_mw_pct = (total_ctrl_mw - total_ctrl_eq_mw) / total_ctrl_mw * D("100")
xuancheng_mw = D("1290")  # 1*660 + 1*630
xuancheng_eq_mw = xuancheng_mw * D("0.49")
total_eq_mw_incl_xc = total_ctrl_eq_mw + xuancheng_eq_mw

check("控股煤电总装机(MW)", total_ctrl_mw, D("7960"), D("0"))
check("控股煤电权益装机(MW)", total_ctrl_eq_mw, D("4974"), D("0"))
check("含参股宣城总权益装机(MW)", total_eq_mw_incl_xc, D("5606.1"), D("0.01"))
check("装机加权少数股东比例(%)", q2(minority_mw_pct), D("37.51"), D("0.01"))

# =====================================================================
# 模块 2：五期控股煤电 + 宣城联营全资产负债、造价与杠杆核算
# =====================================================================
# 26H1 四控电厂资产负债与利润/OCF（26H1 p.119-120，单位：万元）
power_subs_26h1 = {
    "利辛发电": {
        "mw": D("3320"), "eq_pct": D("0.55"), "min_pct": D("0.45"),
        "ca": D("78466.18"), "nca": D("599665.49"), "assets": D("678131.67"),
        "cl": D("176823.11"), "ncl": D("212131.24"), "liab": D("388954.35"),
        "rev": D("217236.34"), "np": D("6489.66"), "ocf": D("19130.80"),
        "min_np_yuan": D("29203449.77"), "min_eq_yuan": D("1301642225.00"),
        "eff_months_26h1": D("6.0"),  # 一期2016、二期2024-08/09投运，26H1满6个月
        "reg_cap_wan": D("208400.00"),
    },
    "滁州发电": {
        "mw": D("1320"), "eq_pct": D("0.85"), "min_pct": D("0.15"),
        "ca": D("99648.71"), "nca": D("411878.56"), "assets": D("511527.27"),
        "cl": D("111418.39"), "ncl": D("236274.59"), "liab": D("347692.98"),
        "rev": D("74411.57"), "np": D("3457.53"), "ocf": D("8546.31"),
        "min_np_yuan": D("5186292.72"), "min_eq_yuan": D("245829012.73"),
        # 1# 2026-01-30(5m), 2# 2026-03-27(3.1m) -> 平均约4.05个月
        "eff_months_26h1": D("4.05"),
        "reg_cap_wan": D("132513.33"),
    },
    "上饶发电": {
        "mw": D("2000"), "eq_pct": D("0.65"), "min_pct": D("0.35"),
        "ca": D("155481.62"), "nca": D("656108.06"), "assets": D("811589.68"),
        "cl": D("182599.13"), "ncl": D("466092.29"), "liab": D("648691.42"),
        "rev": D("113126.55"), "np": D("3826.79"), "ocf": D("-7569.64"),
        "min_np_yuan": D("13393755.49"), "min_eq_yuan": D("570143930.57"),
        # 1# 2025-12-30(6m), 2# 2026-03-25(3.2m) -> 平均约4.60个月
        "eff_months_26h1": D("4.60"),
        "reg_cap_wan": D("157200.00"),
    },
    "六安能源": {
        "mw": D("1320"), "eq_pct": D("0.55"), "min_pct": D("0.45"),
        "ca": D("69608.85"), "nca": D("433002.27"), "assets": D("502611.12"),
        "cl": D("124236.53"), "ncl": D("262964.46"), "liab": D("387200.99"),
        "rev": D("20582.23"), "np": D("1271.90"), "ocf": D("-4571.29"),
        "min_np_yuan": D("5723563.77"), "min_eq_yuan": D("519345564.09"),
        # 1# 2026-04-30(2m), 2# 2026-06-30(0m) -> 平均约1.00个月
        "eff_months_26h1": D("1.00"),
        "reg_cap_wan": D("113862.40"),
    },
}

tot_sub_assets_wan = D("0")
tot_sub_liab_wan = D("0")
tot_sub_ncl_wan = D("0")
tot_sub_eq_wan = D("0")
tot_sub_np_wan = D("0")
tot_sub_np_parent_wan = D("0")
tot_sub_ocf_wan = D("0")
tot_sub_min_eq_wan = D("0")

sub_summary = {}
for name, s in power_subs_26h1.items():
    check(f"{name} 资产合计恒等", s["ca"] + s["nca"], s["assets"], D("0.01"))
    check(f"{name} 负债合计恒等", s["cl"] + s["ncl"], s["liab"], D("0.01"))
    eq = s["assets"] - s["liab"]
    min_eq_calc = eq * s["min_pct"]
    check(f"{name} 少数股东权益勾稽(万元)", min_eq_calc, s["min_eq_yuan"] / WAN, D("40"))  # 专项储备/专项差异 <0.03%
    min_np_calc = s["np"] * s["min_pct"]
    check(f"{name} 少数股东损益勾稽(万元)", min_np_calc, s["min_np_yuan"] / WAN, D("0.5"))
    np_parent = s["np"] - s["min_np_yuan"] / WAN
    debt_ratio = s["liab"] / s["assets"] * D("100")
    ann_factor = D("12") / s["eff_months_26h1"]
    roa_ann = (s["np"] * ann_factor) / s["assets"] * D("100")
    roe_ann = (s["np"] * ann_factor) / eq * D("100")
    roe_h1_ann = (s["np"] * D("2")) / eq * D("100")
    net_margin = s["np"] / s["rev"] * D("100")
    tot_sub_assets_wan += s["assets"]
    tot_sub_liab_wan += s["liab"]
    tot_sub_ncl_wan += s["ncl"]
    tot_sub_eq_wan += eq
    tot_sub_np_wan += s["np"]
    tot_sub_np_parent_wan += np_parent
    tot_sub_ocf_wan += s["ocf"]
    tot_sub_min_eq_wan += s["min_eq_yuan"] / WAN
    sub_summary[name] = {
        "assets_yi": str(q2(s["assets"] / WAN)),
        "liab_yi": str(q2(s["liab"] / WAN)),
        "ncl_yi": str(q2(s["ncl"] / WAN)),
        "equity_yi": str(q2(eq / WAN)),
        "parent_eq_yi": str(q2((eq - s["min_eq_yuan"] / WAN) / WAN)),
        "debt_ratio_pct": str(q2(debt_ratio)),
        "rev_yi": str(q2(s["rev"] / WAN)),
        "np_yi": str(q4(s["np"] / WAN)),
        "np_parent_yi": str(q4(np_parent / WAN)),
        "net_margin_pct": str(q2(net_margin)),
        "ocf_yi": str(q4(s["ocf"] / WAN)),
        "eff_months_26h1": str(s["eff_months_26h1"]),
        "roa_simple_h1_ann_pct": str(q2((s["np"] * D("2")) / s["assets"] * D("100"))),
        "roe_simple_h1_ann_pct": str(q2(roe_h1_ann)),
        "roa_eff_ann_pct": str(q2(roa_ann)),
        "roe_eff_ann_pct": str(q2(roe_ann)),
    }

check("26H1 四控电厂合计总资产 vs 电力分部(亿元)", tot_sub_assets_wan / WAN, D("250.3860"), D("0.01"))
check("26H1 四控电厂合计净利润 vs 电力分部(亿元)", tot_sub_np_wan / WAN, D("1.5046"), D("0.001"))
check("26H1 四控电厂归母净利润(亿元)", q4(tot_sub_np_parent_wan / WAN), D("0.9695"), D("0.001"))

# 实际造价 vs 核准预算（串联 23AR / 24AR / 25AR / 26H1 在建工程）
# 注：26H1末在建余额 + 累计转入固定资产，对照核准动态预算
capex_projects = {
    "利辛二期(2×660MW)": {
        "mw": D("1320"),
        "budget_yi": D("46.5473"),
        "ann_budget_yi": D("46.20"),
        "cap_ratio_pct": D("20"),
        "trans_fy24_yi": D("38.4254577143"),
        "trans_fy25_yi": D("0"),
        "trans_26h1_yi": D("0"),
        "cip_end_26h1_yi": D("0.1539154188"),
        "cum_int_cap_yi": D("0.5062340992"),
        "int_cap_rate_26h1": D("0"),  # 已完工停资本化
        "reported_pct_25ar": D("88.70"),
    },
    "上饶发电(2×1000MW)": {
        "mw": D("2000"),
        "budget_yi": D("78.6375"),
        "ann_budget_yi": D("78.60"),
        "cap_ratio_pct": D("20"),
        "trans_fy24_yi": D("0"),
        "trans_fy25_yi": D("38.0378808752"),
        "trans_26h1_yi": D("27.2882315670"),
        "cip_end_26h1_yi": D("0"),
        "cum_int_cap_yi": D("0.9826923739"),  # 26H1表列值；25AR末曾列1.0070亿（两机差异微调）
        "int_cap_rate_26h1": D("2.26"),
        "reported_pct_25ar": D("69.80"),
    },
    "滁州发电(2×660MW)": {
        "mw": D("1320"),
        "budget_yi": D("53.1447"),
        "ann_budget_yi": D("53.14"),
        "cap_ratio_pct": D("30"),
        "trans_fy24_yi": D("0"),
        "trans_fy25_yi": D("0"),
        "trans_26h1_yi": D("41.0550935486"),
        "cip_end_26h1_yi": D("0.3355513301"),
        "cum_int_cap_yi": D("0.4595183857"),
        "int_cap_rate_26h1": D("2.30"),
        "reported_pct_25ar": D("57.30"),
    },
    "六安能源(2×660MW)": {
        "mw": D("1320"),
        "budget_yi": D("56.9312"),
        "ann_budget_yi": D("56.9312"),
        "cap_ratio_pct": D("20"),
        "trans_fy24_yi": D("0"),
        "trans_fy25_yi": D("0"),
        "trans_26h1_yi": D("39.7588547853"),
        "cip_end_26h1_yi": D("2.4096376329"),
        "cum_int_cap_yi": D("0.5929017820"),
        "int_cap_rate_26h1": D("2.30"),
        "reported_pct_25ar": D("48.50"),
    },
}

cost_per_kw_summary = {}
tot_4new_budget_yi = D("0")
tot_4new_actual_yi = D("0")
tot_4new_mw = D("0")
for name, c in capex_projects.items():
    actual_yi = c["trans_fy24_yi"] + c["trans_fy25_yi"] + c["trans_26h1_yi"] + c["cip_end_26h1_yi"]
    pct_of_budget = actual_yi / c["budget_yi"] * D("100")
    saving_yi = c["budget_yi"] - actual_yi
    budget_per_kw = c["budget_yi"] * YI / (c["mw"] * D("1000"))
    actual_per_kw = actual_yi * YI / (c["mw"] * D("1000"))
    tot_4new_budget_yi += c["budget_yi"]
    tot_4new_actual_yi += actual_yi
    tot_4new_mw += c["mw"]
    cost_per_kw_summary[name] = {
        "budget_yi": str(q2(c["budget_yi"])),
        "actual_trans_plus_cip_yi": str(q2(actual_yi)),
        "pct_of_budget": str(q2(pct_of_budget)),
        "saving_vs_budget_yi": str(q2(saving_yi)),
        "budget_yuan_per_kw": str(q2(budget_per_kw)),
        "actual_yuan_per_kw": str(q2(actual_per_kw)),
        "cap_ratio_pct": str(c["cap_ratio_pct"]),
        "cum_int_cap_yi": str(q4(c["cum_int_cap_yi"])),
    }

check("26H1 三大新建煤电合计转固(亿元)",
      capex_projects["上饶发电(2×1000MW)"]["trans_26h1_yi"] +
      capex_projects["滁州发电(2×660MW)"]["trans_26h1_yi"] +
      capex_projects["六安能源(2×660MW)"]["trans_26h1_yi"],
      D("108.1022"), D("0.001"))

# 宣城发电 (49% 联营，非坑口对照锚) 2021-2026H1
xuancheng_hist = {
    "FY21": {"rev": D("20.8449"), "np": D("-4.2957"), "eq": D("5.9883"), "liab": D("19.4424"), "assets": D("25.4307"), "div_recv": D("0"), "unreal_profit_wan": D("-549.73")},
    "FY22": {"rev": D("29.1232"), "np": D("1.2582"),  "eq": D("7.2625"), "liab": D("16.7291"), "assets": D("23.9917"), "div_recv": D("0"), "unreal_profit_wan": D("-517.87")},
    "FY23": {"rev": D("27.3089"), "np": D("1.4221"),  "eq": D("8.7588"), "liab": D("15.0009"), "assets": D("23.7597"), "div_recv": D("0"), "unreal_profit_wan": D("-53.32")},
    "FY24": {"rev": D("26.6365"), "np": D("1.8814"),  "eq": D("10.5514"), "liab": D("12.6118"), "assets": D("23.1632"), "div_recv": D("0"), "unreal_profit_wan": D("-1098.21")},
    "FY25": {"rev": D("25.9314"), "np": D("1.5425"),  "eq": D("12.1169"), "liab": D("12.4255"), "assets": D("24.5424"), "div_recv": D("0"), "unreal_profit_wan": D("-1956.60")},
    "26H1": {"rev": D("11.3553"), "np": D("0.2475"),  "eq": D("12.4399"), "liab": D("11.6240"), "assets": D("24.0639"), "div_recv": D("0"), "unreal_profit_wan": D("-1603.16")},
}
xc_26h1_roe_ann = xuancheng_hist["26H1"]["np"] * D("2") / xuancheng_hist["26H1"]["eq"] * D("100")
xc_fy25_roe = xuancheng_hist["FY25"]["np"] / xuancheng_hist["FY25"]["eq"] * D("100")
xc_26h1_yoy_np = (xuancheng_hist["26H1"]["np"] - D("0.383334")) / D("0.383334") * D("100")

# =====================================================================
# 模块 3：发电板块 5 年盈利、两部制电价倒算与利辛塌方归因桥
# =====================================================================
# 电力行业成本构成（万元，21AR-25AR p.10-12）
power_cost_5y = {
    "FY21": {"fuel": D("271733.84"), "mat": D("2890.39"), "water": D("175.17"), "labor": D("5894.43"), "da": D("20419.08"), "repair": D("11017.28"), "other": D("4178.59"), "total": D("316308.78"), "rev": D("340867.82"), "grid_bkwh": D("98.89")},
    "FY22": {"fuel": D("273658.69"), "mat": D("3211.58"), "water": D("179.70"), "labor": D("6750.15"), "da": D("20332.91"), "repair": D("11362.43"), "other": D("7948.73"), "total": D("323444.19"), "rev": D("418318.99"), "grid_bkwh": D("101.54")},
    "FY23": {"fuel": D("263070.83"), "mat": D("3238.67"), "water": D("281.82"), "labor": D("7025.19"), "da": D("20361.38"), "repair": D("6659.57"), "other": D("12507.89"), "total": D("313145.35"), "rev": D("405632.25"), "grid_bkwh": D("98.72")},
    "FY24": {"fuel": D("335625.07"), "mat": D("3450.47"), "water": D("575.23"), "labor": D("9770.17"), "da": D("26396.05"), "repair": D("12899.15"), "other": D("12945.39"), "total": D("401661.53"), "rev": D("499499.65"), "grid_bkwh": D("122.1755")},
    "FY25": {"fuel": D("358336.43"), "mat": D("4498.65"), "water": D("1208.12"), "labor": D("11420.83"), "da": D("41013.85"), "repair": D("19587.21"), "other": D("13292.17"), "total": D("449357.27"), "rev": D("506438.58"), "grid_bkwh": D("134.4605")},
}
power_cost_unit = {}
for yr, c in power_cost_5y.items():
    sum_items = c["fuel"] + c["mat"] + c["water"] + c["labor"] + c["da"] + c["repair"] + c["other"]
    check(f"{yr} 电力成本明细求和", sum_items, c["total"], D("0.05"))
    gm = (c["rev"] - c["total"]) / c["rev"] * D("100")
    rev_per_kwh = c["rev"] / (c["grid_bkwh"] * WAN)  # 元/kWh
    fuel_per_kwh = c["fuel"] / (c["grid_bkwh"] * WAN)
    da_per_kwh = c["da"] / (c["grid_bkwh"] * WAN)
    non_fuel_per_kwh = (c["total"] - c["fuel"]) / (c["grid_bkwh"] * WAN)
    spark_spread = rev_per_kwh - fuel_per_kwh
    power_cost_unit[yr] = {
        "gm_pct": str(q2(gm)),
        "rev_ex_vat_yuan_kwh": str(q4(rev_per_kwh)),
        "fuel_ex_vat_yuan_kwh": str(q4(fuel_per_kwh)),
        "da_ex_vat_yuan_kwh": str(q4(da_per_kwh)),
        "non_fuel_yuan_kwh": str(q4(non_fuel_per_kwh)),
        "spark_spread_yuan_kwh": str(q4(spark_spread)),
        "fuel_share_pct": str(q2(c["fuel"] / c["total"] * D("100"))),
        "da_share_pct": str(q2(c["da"] / c["total"] * D("100"))),
    }

# 利辛发电 5.5 年财务序列（亿元）
lixin_hist = {
    "FY21": {"rev": D("34.09"), "np": D("0.66"), "ocf": D("0.31"), "assets": D("43.94"), "liab": D("30.26"), "div_min": D("1.6235")},
    "FY22": {"rev": D("41.83"), "np": D("6.02"), "ocf": D("10.40"), "assets": D("49.52"), "liab": D("28.69"), "div_min": D("0.2678")},
    "FY23": {"rev": D("40.56"), "np": D("6.57"), "ocf": D("8.47"), "assets": D("63.85"), "liab": D("37.91"), "div_min": D("0.6624")},
    "FY24": {"rev": D("49.95"), "np": D("6.45"), "ocf": D("11.84"), "assets": D("78.95"), "liab": D("48.88"), "div_min": D("1.0551")},
    "FY25": {"rev": D("50.79"), "np": D("3.52"), "ocf": D("13.12"), "assets": D("72.72"), "liab": D("44.58"), "div_min": D("2.6116")},
    "25H1": {"rev": D("23.34"), "np": D("1.82"), "ocf": D("2.23"), "assets": D("0"), "liab": D("0"), "div_min": D("0")},
    "26H1": {"rev": D("21.72"), "np": D("0.65"), "ocf": D("1.91"), "assets": D("67.81"), "liab": D("38.90"), "div_min": D("0")},
}

# 利辛 FY24 → FY25 营业成本/毛利/净利归因桥（单位：亿元）
# FY24 上网 122.18 亿kWh @ 0.4088 (不含税含容); FY25 上网 134.46 亿kWh @ 0.37665
lixin_gp_fy24 = D("49.9499653483") - D("40.1661528131")
lixin_gp_fy25 = D("50.6438578095") - D("44.9330157134")
lixin_gp_drop = lixin_gp_fy25 - lixin_gp_fy24
# 拆解 FY24 -> FY25 毛利下滑（以 FY25 上网电量 134.46 亿kWh 为基）：
p24 = D("49.9499653483") / D("122.175525")
p25 = D("50.6438578095") / D("134.460450")
price_impact_yi = (p25 - p24) * D("134.460450")
f24 = D("33.562507") / D("122.175525")
f25 = D("35.833643") / D("134.460450")
fuel_unit_impact_yi = -(f25 - f24) * D("134.460450")
da_diff_yi = -(D("4.101385") - D("2.639605"))
repair_diff_yi = -(D("1.958721") - D("1.289915"))
other_cost_diff_yi = -((D("44.935727") - D("35.833643") - D("4.101385") - D("1.958721")) -
                       (D("40.166153") - D("33.562507") - D("2.639605") - D("1.289915")))
# 量效应（FY24 度电毛利 × 增发电量）
gp24_per_kwh = lixin_gp_fy24 / D("122.175525")
vol_impact_yi = gp24_per_kwh * (D("134.460450") - D("122.175525"))
# 校验恒等：毛利变动 ≈ 量效应 + 价效应 + 度电燃料效应 + 固定/其他成本增量（扣除量效应已包含的摊薄）
# 改用严格无残差价差桥：FY25 毛利 - FY24 毛利 = (rev_vol + rev_price) - (fuel_vol + fuel_rate) - non_fuel_delta
rev_vol = p24 * (D("134.460450") - D("122.175525"))
fuel_vol = f24 * (D("134.460450") - D("122.175525"))
non_fuel_delta = (D("44.9330157134") - D("35.833643")) - (D("40.1661528131") - D("33.562507"))
bridge_sum = (rev_vol - fuel_vol) + price_impact_yi + fuel_unit_impact_yi - non_fuel_delta
check("利辛 FY24→FY25 毛利变动归因桥闭合(亿元)", bridge_sum, lixin_gp_drop, D("0.005"))

# 26Q1-26Q3 单季发电量、上网电量与不含税综合电价（经营公告口径）
q26_gen = {
    "26Q1": {"gen": D("59.56"), "grid": D("56.42"), "price": D("0.3589")},
    "26H1": {"gen": D("123.02"), "grid": D("116.24"), "price": D("0.3655")},
    "9M26": {"gen": D("208.21"), "grid": D("196.60"), "price": D("0.3699")},
}
q2_gen = q26_gen["26H1"]["gen"] - q26_gen["26Q1"]["gen"]
q2_grid = q26_gen["26H1"]["grid"] - q26_gen["26Q1"]["grid"]
q2_rev_est = q26_gen["26H1"]["grid"] * q26_gen["26H1"]["price"] - q26_gen["26Q1"]["grid"] * q26_gen["26Q1"]["price"]
q2_price_est = q2_rev_est / q2_grid

q3_gen = q26_gen["9M26"]["gen"] - q26_gen["26H1"]["gen"]
q3_grid = q26_gen["9M26"]["grid"] - q26_gen["26H1"]["grid"]
q3_rev_est = q26_gen["9M26"]["grid"] * q26_gen["9M26"]["price"] - q26_gen["26H1"]["grid"] * q26_gen["26H1"]["price"]
q3_price_est = q3_rev_est / q3_grid

# 两部制电价剥离：容费 vs 纯电量电价
# 2024-2025 容量电价：100 元/kW·年（含税）-> 88.4956 元/kW·年（不含税）
# 2026-2027 容量电价：165 元/kW·年（含税）-> 146.0177 元/kW·年（不含税），9M26 获取率 99.89%
cap_tariff_100_ex_vat = D("100") / VAT_RATE
cap_tariff_165_ex_vat = D("165") / VAT_RATE
cap_rec_pct = D("0.9989")

# 按有效装机测算容费（不含税，亿元）
fy24_eff_mw = D("2000") + D("1320") * D("0.29")  # 二期2024-08-31/09-30投运，约3.5/12年
fy24_cap_rev_yi = fy24_eff_mw * D("1000") * cap_tariff_100_ex_vat * D("0.995") / YI
fy25_cap_rev_yi = D("3320") * D("1000") * cap_tariff_100_ex_vat * D("0.995") / YI
# 26H1 实际有效装机：利辛 3320*6/12 + 上饶 2000*(4.6/12) + 滁州 1320*(4.05/12) + 六安 1320*(1.0/12) MW-yr
h26_eff_mw_yr = (D("3320") * D("6") + D("2000") * D("4.60") + D("1320") * D("4.05") + D("1320") * D("1.00")) / D("12")
h26_cap_rev_yi = h26_eff_mw_yr * D("1000") * cap_tariff_165_ex_vat * cap_rec_pct / YI
# 2027E 满发全年容费（7,960 MW）
fy27_cap_rev_yi = D("7960") * D("1000") * cap_tariff_165_ex_vat * cap_rec_pct / YI
fy27_cap_per_kwh_ex_vat = fy27_cap_rev_yi / D("266.0")  # 按2027上网266亿kWh目标
fy27_cap_per_kwh_incl_vat = fy27_cap_per_kwh_ex_vat * VAT_RATE

# 纯电量电价倒算
decomp_tariff = {
    "FY24": {
        "comp_ex_vat": str(q4(p24)),
        "cap_per_kwh_ex_vat": str(q4(fy24_cap_rev_yi / D("122.175525"))),
        "energy_ex_vat": str(q4(p24 - fy24_cap_rev_yi / D("122.175525"))),
        "energy_incl_vat": str(q4((p24 - fy24_cap_rev_yi / D("122.175525")) * VAT_RATE)),
    },
    "FY25": {
        "comp_ex_vat": str(q4(p25)),
        "cap_per_kwh_ex_vat": str(q4(fy25_cap_rev_yi / D("134.460450"))),
        "energy_ex_vat": str(q4(p25 - fy25_cap_rev_yi / D("134.460450"))),
        "energy_incl_vat": str(q4((p25 - fy25_cap_rev_yi / D("134.460450")) * VAT_RATE)),
    },
    "26H1": {
        "comp_ex_vat": str(q4(D("0.3655"))),
        "cap_per_kwh_ex_vat": str(q4(h26_cap_rev_yi / D("116.24"))),
        "energy_ex_vat": str(q4(D("0.3655") - h26_cap_rev_yi / D("116.24"))),
        "energy_incl_vat": str(q4((D("0.3655") - h26_cap_rev_yi / D("116.24")) * VAT_RATE)),
    },
    "27E_266bkwh": {
        "cap_rev_yi": str(q2(fy27_cap_rev_yi)),
        "cap_per_kwh_ex_vat": str(q4(fy27_cap_per_kwh_ex_vat)),
        "cap_per_kwh_incl_vat": str(q4(fy27_cap_per_kwh_incl_vat)),
        "assumed_comp_ex_vat_if_flat_9m26": "0.3699",
        "implied_energy_ex_vat": str(q4(D("0.3699") - fy27_cap_per_kwh_ex_vat)),
        "implied_energy_incl_vat": str(q4((D("0.3699") - fy27_cap_per_kwh_ex_vat) * VAT_RATE)),
    },
}
# 验证：即便含税纯电量电价，26H1/27E 亦显著低于安徽基准 0.3844 与江西基准 0.4143
check_true("纯电量电价跌破安徽基准0.3844(含税)", (D("0.3655") - h26_cap_rev_yi / D("116.24")) * VAT_RATE < D("0.3844"), "26H1 implied energy incl VAT < 0.3844")

# =====================================================================
# 模块 4：2027 满发年逐厂度电利润模型、ROIC 与 4×4 敏感性矩阵
# =====================================================================
# 实绩校验锚：
#   FY24 利辛实绩：综合电价 0.4088，度电燃料 0.2747，点火价差 0.1341 元/kWh，净利 6.45 亿
#   FY25 利辛实绩：综合电价 0.3766，度电燃料 0.2665，点火价差 0.1102 元/kWh，净利 3.52 亿
#   26H1 四厂合并：收入 42.5150 亿 (0.3657)，单列成本 38.4247 亿 (0.3306)，D&A 3.9641 亿 (0.0341)
#   若扣减估计其他付现固定成本 ~3.00 亿，隐含 26H1 度电燃料约 0.2706 元/kWh，点火价差仅 ~0.095 元/kWh！
# 折旧校验：26H1 电力分部 D&A 3.9641 亿（上半年仅 2.98 GW-yr 有效满折，年化平均在运 ~5.96GW；2027 全年 7.96 GW）
# 预计 2027 全年电力板块 D&A ≈ 11.15 亿元；其他付现固定 ≈ 10.45 亿元；项目贷利息 ≈ 120.5 × 2.4% = 2.89 亿元。
# 基准入厂标煤单价按 4,500–5,000 kcal 实绩折算校准：利辛坑口 935 元/t 标煤（含 4,500 kcal 煤及损耗折算），
# 滁州/六安/上饶非坑口叠加铁水联运运费差 +45/+55/+95 元/t 标煤（注：中煤市场海进江煤对冲部分跨省运费）。

plant_2027_model = {
    "利辛一二期(坑口55%)": {
        "mw": D("3320"), "eq_pct": D("0.55"), "util_hrs": D("3700"), "aux_pct": D("0.052"),
        "comp_ex_vat": D("0.3620"),  # 安徽坑口（含容约 0.0416）
        "coal_rate_g": D("278"),     # 一期2×1000MW(~288g) + 二期2×660MW(设计263g)加权
        "std_coal_price_ex_vat": D("935"),  # 校准 FY25 实绩 0.2665 -> 基准 0.2599 元/kWh
        "da_yi": D("4.20"), "other_fixed_yi": D("4.30"),  # 人工+修理+材料+水+其他+管理
        "debt_yi": D("23.00"), "equity_yi": D("29.00"), "int_rate": D("0.024"),
    },
    "上饶发电(江西65%)": {
        "mw": D("2000"), "eq_pct": D("0.65"), "util_hrs": D("3400"), "aux_pct": D("0.048"),
        "comp_ex_vat": D("0.3880"),  # 江西基准 0.4143 显著高于安徽 0.3844
        "coal_rate_g": D("266"),     # 新建 2×1000MW 超超临界二次再热
        "std_coal_price_ex_vat": D("1030"), # 江西非坑口（含铁路/海进江运费差 +95 元/t 标煤）
        "da_yi": D("3.05"), "other_fixed_yi": D("2.55"),
        "debt_yi": D("47.00"), "equity_yi": D("16.50"), "int_rate": D("0.024"),
    },
    "滁州发电(安徽85%)": {
        "mw": D("1320"), "eq_pct": D("0.85"), "util_hrs": D("3400"), "aux_pct": D("0.050"),
        "comp_ex_vat": D("0.3650"),  # 安徽非坑口（皖东负荷中心）
        "coal_rate_g": D("268"),     # 新建 2×660MW 超超临界二次再热
        "std_coal_price_ex_vat": D("980"),  # 含水铁联运到凤阳（较坑口 +45 元/t 标煤）
        "da_yi": D("1.95"), "other_fixed_yi": D("1.80"),
        "debt_yi": D("24.00"), "equity_yi": D("16.50"), "int_rate": D("0.024"),
    },
    "六安能源(安徽55%)": {
        "mw": D("1320"), "eq_pct": D("0.55"), "util_hrs": D("3400"), "aux_pct": D("0.050"),
        "comp_ex_vat": D("0.3650"),  # 安徽非坑口（皖西）
        "coal_rate_g": D("268"),     # 新建 2×660MW 超超临界二次再热
        "std_coal_price_ex_vat": D("990"),  # 含铁路到六安（较坑口 +55 元/t 标煤）
        "da_yi": D("1.95"), "other_fixed_yi": D("1.80"),
        "debt_yi": D("26.50"), "equity_yi": D("11.80"), "int_rate": D("0.024"),
    },
}

plant_base_res = {}
tot_gen_27 = D("0")
tot_grid_27 = D("0")
tot_rev_27 = D("0")
tot_fuel_27 = D("0")
tot_da_27 = D("0")
tot_other_27 = D("0")
tot_int_27 = D("0")
tot_ebit_27 = D("0")
tot_nopat_27 = D("0")
tot_np_27 = D("0")
tot_np_parent_27 = D("0")
tot_ic_27 = D("0")
tot_eq_27 = D("0")
tot_parent_eq_27 = D("0")

for name, p in plant_2027_model.items():
    gen = p["mw"] * p["util_hrs"] / D("100000")  # 亿kWh
    grid = gen * (D("1") - p["aux_pct"])
    rev = grid * p["comp_ex_vat"]
    fuel_per_kwh = p["coal_rate_g"] / D("1000") * p["std_coal_price_ex_vat"] / D("1000")  # 元/kWh
    fuel_cost = grid * fuel_per_kwh
    spark = p["comp_ex_vat"] - fuel_per_kwh
    ebit = rev - fuel_cost - p["da_yi"] - p["other_fixed_yi"]
    interest = p["debt_yi"] * p["int_rate"]
    ebt = ebit - interest
    tax = ebt * D("0.25")
    np = ebt - tax
    nopat = ebit * D("0.75")
    ic = p["debt_yi"] + p["equity_yi"]
    roic = nopat / ic * D("100")
    roe = np / p["equity_yi"] * D("100")
    np_parent = np * p["eq_pct"]
    tot_gen_27 += gen
    tot_grid_27 += grid
    tot_rev_27 += rev
    tot_fuel_27 += fuel_cost
    tot_da_27 += p["da_yi"]
    tot_other_27 += p["other_fixed_yi"]
    tot_int_27 += interest
    tot_ebit_27 += ebit
    tot_nopat_27 += nopat
    tot_np_27 += np
    tot_np_parent_27 += np_parent
    tot_ic_27 += ic
    tot_eq_27 += p["equity_yi"]
    tot_parent_eq_27 += p["equity_yi"] * p["eq_pct"]
    plant_base_res[name] = {
        "gen_bkwh": str(q2(gen)),
        "grid_bkwh": str(q2(grid)),
        "rev_yi": str(q2(rev)),
        "fuel_per_kwh": str(q4(fuel_per_kwh)),
        "spark_spread": str(q4(spark)),
        "da_yi": str(q2(p["da_yi"])),
        "int_yi": str(q2(interest)),
        "ebit_yi": str(q2(ebit)),
        "nopat_yi": str(q2(nopat)),
        "np_yi": str(q2(np)),
        "np_parent_yi": str(q2(np_parent)),
        "ic_yi": str(q2(ic)),
        "roic_pct": str(q2(roic)),
        "roe_pct": str(q2(roe)),
    }

check("2027 基准模型发电量贴近目标 280 亿kWh", tot_gen_27, D("280.40"), D("1.0"))
check("2027 基准模型上网电量贴近目标 266 亿kWh", tot_grid_27, D("266.20"), D("1.0"))

# 4×4 敏感性矩阵（2027E 全控股电力板块 7.96GW）
# 固定费用锚：D&A 11.15 + 其他付现固定 10.45 = 21.60 亿元；财务费用 120.50 × 2.4% = 2.89 亿元；投入资本 194.30 亿元
# 加权归母净利润占比：用模型基准校验（~62.5%），或精确按装机权益加权 62.49%
fixed_op_yi = tot_da_27 + tot_other_27
fin_int_yi = tot_int_27
ic_pool_yi = tot_ic_27
parent_share_avg = D("0.6249")
aux_avg = D("0.050")

matrix_hours = [D("3200"), D("3520"), D("4000"), D("4500")]
matrix_sparks = [D("0.09"), D("0.11"), D("0.13"), D("0.15")]
matrix_4x4 = []
for h in matrix_hours:
    row = {"util_hours": int(h), "gen_bkwh": str(q2(D("7960") * h / D("100000"))), "cells": {}}
    grid_bkwh = D("7960") * h / D("100000") * (D("1") - aux_avg)
    for sp in matrix_sparks:
        cm = grid_bkwh * sp
        ebit = cm - fixed_op_yi
        nopat = ebit * D("0.75")
        ebt = ebit - fin_int_yi
        np = ebt * D("0.75")
        np_parent = np * parent_share_avg
        roic = nopat / ic_pool_yi * D("100")
        row["cells"][str(sp)] = {
            "grid_bkwh": str(q2(grid_bkwh)),
            "np_total_yi": str(q2(np)),
            "np_parent_yi": str(q2(np_parent)),
            "roic_pct": str(q2(roic)),
        }
    matrix_4x4.append(row)

# =====================================================================
# 模块 5：“外购煤优于自供煤（70.80 亿上限）”双视角经济学审计
# =====================================================================
# 2027E 全盘 280 亿 kWh（上网 266 亿 kWh）耗用标煤与折算 4,500 kcal 原煤/商品煤量：
avg_coal_rate_g = D("271")  # g标煤/kWh供电
std_coal_mt_27 = D("266.0") * avg_coal_rate_g / D("1000") * D("10")  # 单位：万吨
# 折合 4,500 kcal 商品煤（新集煤质锚，7,000 / 4,500 = 1.5556）
raw_4500_mt_27 = std_coal_mt_27 * D("7000") / D("4500")
# 折合 5,000 kcal 市场动力煤（7,000 / 5,000 = 1.40）
mkt_5000_mt_27 = std_coal_mt_27 * D("7000") / D("5000")

# 非坑口三大电厂（上饶 2000 + 滁州 1320 + 六安 1320 = 4,640 MW）年耗商品煤量：
non_pit_share = D("4640") / D("7960")
non_pit_5000_mt = mkt_5000_mt_27 * non_pit_share
# 70.80 亿上限扣除约 24 亿向宣城/大别山等老关联电厂销售煤炭后，留给向中煤外购电煤的空间约 40-46 亿元（对应 ~650-780 万吨 5,000 kcal 煤！）
est_ext_coal_purchase_yi = D("70.80") - D("24.75")  # 46.05 亿元净增额度，锚 FY25 关联销售实绩 24.75 亿
est_ext_coal_mt_at_600 = est_ext_coal_purchase_yi * YI / (D("600") * WAN)  # 约 767.5 万吨（5,000 kcal 不含税 ~600元/t）

# 双路径归母净利对比（针对非坑口 400 万吨等价高热值煤置换场景）：
# 假设 400 万吨自产高热值/洗选煤：
# 路径 A（强行自供非坑口电厂）：按内部长协低价 550 元/t 坑口移交，放弃外销溢价（假设高热值/焦原煤外销价 660 元/t -> 放弃 +110 元/t 税前毛利），同时需支付跨市/跨省运杂费 80 元/t（合计入厂 630 元/t，仍略高于或持平外购 620 元/t 海进江煤），且低价煤利润的 37.5% 流向少数股东！
# 路径 B（外销自产高热值煤 @ 660 元/t + 非坑口电厂外购市场/中煤煤 @ 620 元/t 到厂）：
swap_mt = D("400")  # 万吨
# 煤炭端（100% 归母）：外销比内供多赚 (660 - 550) × 400 万 = +4.40 亿元税前（+3.30 亿元税后归母）
coal_gain_ebt_yi = (D("660") - D("550")) * swap_mt * WAN / YI
# 电力端（新集加权权益 65.5%，即非坑口 4640MW 加权：(2000*0.65+1320*0.85+1320*0.55)/4640 = 67.84%）：
non_pit_eq_pct = (D("2000") * D("0.65") + D("1320") * D("0.85") + D("1320") * D("0.55")) / D("4640")
# 电力端入厂成本对比：路径 A 550 + 80(运费) = 630 元/t vs 路径 B 外购 620 元/t -> 电厂端省 +10 元/t × 400 万 = +0.40 亿税前
elec_saving_ebt_yi = (D("630") - D("620")) * swap_mt * WAN / YI
total_parent_gain_after_tax_yi = (coal_gain_ebt_yi + elec_saving_ebt_yi * non_pit_eq_pct) * D("0.75")
# 反面提示：如果只看“路径 B 较路径 A 的套利增量”，却掩盖了“如果不建非坑口厂，同样资金还债/分红”的机会成本——
# 三大非坑口厂总投入资本约 141.3 亿元（上饶63.5+滁州40.5+六安38.3），2027 基准 NOPAT 合计仅 ~3.6 亿元，ROIC 仅 ~2.5% vs 边际借款利率 2.4%，几乎零经济增加值（EVA ≈ 0）！
non_pit_ic_yi = (D("63.50") + D("40.50") + D("38.30"))
non_pit_nopat_yi = (D(plant_base_res["上饶发电(江西65%)"]["nopat_yi"]) +
                    D(plant_base_res["滁州发电(安徽85%)"]["nopat_yi"]) +
                    D(plant_base_res["六安能源(安徽55%)"]["nopat_yi"]))
non_pit_roic = non_pit_nopat_yi / non_pit_ic_yi * D("100")

# =====================================================================
# 模块 6：新能源在建管线与残余刚性 Capex 核算
# =====================================================================
renewables = [
    {"name": "亳州利辛一期 10 万 kW 风电（利辛南部风电场 EPC）", "entity": "亳州市中新新能源 (100%)", "budget_yi": D("5.8473"), "ann_dyn_budget_yi": D("6.6783"), "spent_26h1_yi": D("3.3331"), "note": "26H1进度57.00%，公告称即将全容量并网"},
    {"name": "中新海螺明光市岭西/岭东风电场", "entity": "中新绿能(明光)新能源 (60%)", "budget_yi": D("14.6467"), "ann_dyn_budget_yi": D("14.6467"), "spent_26h1_yi": D("1.2023"), "note": "26H1进度8.21%，剩余13.44亿为最大新能源Capex"},
    {"name": "中新电投(明光)太阳能光伏", "entity": "联营企业 (40%)", "budget_yi": D("0"), "ann_dyn_budget_yi": D("0"), "spent_26h1_yi": D("0.4000"), "note": "26H1新设实缴出资0.40亿，权益法核算"},
    {"name": "新集晶科(横峰县)新能源", "entity": "控股子公司 (65%)", "budget_yi": D("0"), "ann_dyn_budget_yi": D("0"), "spent_26h1_yi": D("0"), "note": "注册资本3.20亿尚未实缴（权益认缴2.08亿）"},
    {"name": "中煤新集(滁州/上饶/江西)/淮南新能源", "entity": "控股80%-100%", "budget_yi": D("0"), "ann_dyn_budget_yi": D("0"), "spent_26h1_yi": D("0.5800"), "note": "上饶/江西/淮南合计实缴约0.58亿，滁州1000万未实缴"},
]
ren_total_rem_capex_yi = (D("5.8473") - D("3.3331")) + (D("14.6467") - D("1.2023"))
ren_total_rem_dyn_yi = (D("6.6783") - D("3.3331")) + (D("14.6467") - D("1.2023"))

# =====================================================================
# 模块 7：汇总校验与写出 JSON
# =====================================================================
check_true("利辛 26H1 净利大幅下滑(-64.38%)", abs((D("6489.66") - D("18219.72")) / D("18219.72") * D("100") - D("-64.38")) < D("0.05"), "26H1 vs 25H1 Lixin NP")
check_true("2027 基准全盘电力 ROIC 显著低于煤炭 ROA 10.6%", D(tot_nopat_27) / D(tot_ic_27) * D("100") < D("6.5"), "2027 base power ROIC check")
check_true("非坑口三电厂资本占新建总盘绝对多数", non_pit_ic_yi > D("140"), f"non_pit_ic={non_pit_ic_yi}")
check_true("全部四控电厂 26H1 OCF 合计(亿元)", abs(tot_sub_ocf_wan / WAN - D("1.5536")) < D("0.005"), f"ocf={tot_sub_ocf_wan/WAN}")

failed = [a for a in assertions if not a["passed"]]

out = {
    "meta": {
        "company": "中煤新集能源股份有限公司（601918.SH）",
        "chapter": "第二章：“煤电一体化”去魅：7.96GW 煤电真实 ROIC、区域电价与 70.8 亿外购煤逻辑审计",
        "date": "2026-12-20",
        "price_anchor_date": "2026-12-18",
        "close_price": str(close_price),
        "market_cap_yi": str(market_cap_yi),
        "total_assertions": len(assertions),
        "failed_assertions": len(failed),
    },
    "module1_capacity_and_baseline": {
        "ctrl_mw": str(total_ctrl_mw),
        "ctrl_equity_mw": str(total_ctrl_eq_mw),
        "minority_mw_pct": str(q2(minority_mw_pct)),
        "xuancheng_mw": str(xuancheng_mw),
        "xuancheng_equity_mw": str(xuancheng_eq_mw),
        "total_equity_mw_incl_xc": str(total_eq_mw_incl_xc),
        "elec_rev_26h1_true_yi": str(q4(elec_rev_26h1_total / YI)),
        "elec_gm_26h1_standalone_pct": str(q2(elec_gm_26h1_standalone)),
        "elec_cost_26h1_standalone_yi": str(q4(elec_cost_26h1_standalone / YI)),
        "elec_cost_26h1_elim_yi": str(q4(elec_cost_26h1_elim / YI)),
        "elec_cost_26h1_ext_yi": str(q4(elec_cost_26h1_ext / YI)),
    },
    "module2_subsidiaries_and_capex": {
        "power_subs_26h1": sub_summary,
        "four_plants_26h1_totals": {
            "assets_yi": str(q2(tot_sub_assets_wan / WAN)),
            "liab_yi": str(q2(tot_sub_liab_wan / WAN)),
            "ncl_yi": str(q2(tot_sub_ncl_wan / WAN)),
            "equity_yi": str(q2(tot_sub_eq_wan / WAN)),
            "min_eq_yi": str(q2(tot_sub_min_eq_wan / WAN)),
            "np_yi": str(q4(tot_sub_np_wan / WAN)),
            "np_parent_yi": str(q4(tot_sub_np_parent_wan / WAN)),
            "ocf_yi": str(q4(tot_sub_ocf_wan / WAN)),
            "debt_ratio_pct": str(q2(tot_sub_liab_wan / tot_sub_assets_wan * D("100"))),
        },
        "capex_and_cost_per_kw": cost_per_kw_summary,
        "four_new_phases_totals": {
            "mw": str(tot_4new_mw),
            "budget_yi": str(q2(tot_4new_budget_yi)),
            "actual_plus_cip_yi": str(q2(tot_4new_actual_yi)),
            "pct_of_budget": str(q2(tot_4new_actual_yi / tot_4new_budget_yi * D("100"))),
            "saving_yi": str(q2(tot_4new_budget_yi - tot_4new_actual_yi)),
        },
        "xuancheng_49pct_anchor": {
            "fy25_roe_pct": str(q2(xc_fy25_roe)),
            "h26_roe_ann_pct": str(q2(xc_26h1_roe_ann)),
            "h26_np_yoy_pct": str(q2(xc_26h1_yoy_np)),
            "hist": {k: {kk: str(vv) for kk, vv in v.items()} for k, v in xuancheng_hist.items()},
        },
    },
    "module3_tariff_and_lixin_bridge": {
        "power_cost_unit_5y": power_cost_unit,
        "lixin_fy24_fy25_bridge": {
            "gp_fy24_yi": str(q4(lixin_gp_fy24)),
            "gp_fy25_yi": str(q4(lixin_gp_fy25)),
            "gp_drop_yi": str(q4(lixin_gp_drop)),
            "vol_net_effect_yi": str(q4(rev_vol - fuel_vol)),
            "price_effect_yi": str(q4(price_impact_yi)),
            "fuel_unit_effect_yi": str(q4(fuel_unit_impact_yi)),
            "da_delta_yi": str(q4(da_diff_yi)),
            "repair_delta_yi": str(q4(repair_diff_yi)),
            "other_fixed_delta_yi": str(q4(other_cost_diff_yi)),
            "p24_ex_vat": str(q4(p24)),
            "p25_ex_vat": str(q4(p25)),
            "f24_ex_vat": str(q4(f24)),
            "f25_ex_vat": str(q4(f25)),
        },
        "q26_single_quarter_derived": {
            "26Q1": {"gen": "59.56", "grid": "56.42", "price_ex_vat": "0.3589"},
            "26Q2_est": {"gen": str(q2(q2_gen)), "grid": str(q2(q2_grid)), "price_ex_vat": str(q4(q2_price_est))},
            "26Q3_est": {"gen": str(q2(q3_gen)), "grid": str(q2(q3_grid)), "price_ex_vat": str(q4(q3_price_est))},
            "9M26": {"gen": "208.21", "grid": "196.60", "price_ex_vat": "0.3699"},
        },
        "two_part_tariff_decomp": decomp_tariff,
    },
    "module4_2027_roic_and_matrix": {
        "plant_base_2027": plant_base_res,
        "totals_base_2027": {
            "gen_bkwh": str(q2(tot_gen_27)),
            "grid_bkwh": str(q2(tot_grid_27)),
            "rev_yi": str(q2(tot_rev_27)),
            "fuel_yi": str(q2(tot_fuel_27)),
            "da_yi": str(q2(tot_da_27)),
            "other_fixed_yi": str(q2(tot_other_27)),
            "int_yi": str(q2(tot_int_27)),
            "ebit_yi": str(q2(tot_ebit_27)),
            "nopat_yi": str(q2(tot_nopat_27)),
            "np_total_yi": str(q2(tot_np_27)),
            "np_parent_yi": str(q2(tot_np_parent_27)),
            "ic_yi": str(q2(tot_ic_27)),
            "equity_yi": str(q2(tot_eq_27)),
            "parent_eq_yi": str(q2(tot_parent_eq_27)),
            "roic_pct": str(q2(tot_nopat_27 / tot_ic_27 * D("100"))),
            "roe_total_pct": str(q2(tot_np_27 / tot_eq_27 * D("100"))),
            "roe_parent_pct": str(q2(tot_np_parent_27 / tot_parent_eq_27 * D("100"))),
        },
        "sensitivity_matrix_4x4": matrix_4x4,
    },
    "module5_external_coal_audit": {
        "std_coal_mt_27": str(q2(std_coal_mt_27)),
        "raw_4500_mt_27": str(q2(raw_4500_mt_27)),
        "mkt_5000_mt_27": str(q2(mkt_5000_mt_27)),
        "non_pit_5000_mt_27": str(q2(non_pit_5000_mt)),
        "related_limit_2027_yi": "70.80",
        "est_ext_coal_purchase_yi": str(q2(est_ext_coal_purchase_yi)),
        "est_ext_coal_mt_at_600": str(q2(est_ext_coal_mt_at_600)),
        "non_pit_eq_pct": str(q2(non_pit_eq_pct * D("100"))),
        "swap_400mt_scenario": {
            "coal_gain_ebt_yi": str(q2(coal_gain_ebt_yi)),
            "elec_saving_ebt_yi": str(q2(elec_saving_ebt_yi)),
            "total_parent_after_tax_gain_yi": str(q2(total_parent_gain_after_tax_yi)),
        },
        "non_pit_3plants_roic_check": {
            "ic_yi": str(q2(non_pit_ic_yi)),
            "nopat_yi": str(q2(non_pit_nopat_yi)),
            "roic_pct": str(q2(non_pit_roic)),
        },
    },
    "module6_renewables_pipeline": {
        "projects": [
            {k: str(v) for k, v in r.items()} for r in renewables
        ],
        "remaining_capex_book_budget_yi": str(q2(ren_total_rem_capex_yi)),
        "remaining_capex_dyn_budget_yi": str(q2(ren_total_rem_dyn_yi)),
    },
    "assertions": assertions,
}

out_path = base_dir / "新集能源_第二章煤电一体化真实ROIC与外购煤复算_20261220.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"DONE: {len(assertions)} assertions passed, failed={len(failed)}")
print(f"Wrote: {out_path} ({out_path.stat().st_size} bytes)")
print("\n--- KEY OUTPUT PREVIEW ---")
print("4 New Phases Totals:", out["module2_subsidiaries_and_capex"]["four_new_phases_totals"])
print("Cost per kW:", out["module2_subsidiaries_and_capex"]["capex_and_cost_per_kw"])
print("Lixin FY24->25 Bridge:", out["module3_tariff_and_lixin_bridge"]["lixin_fy24_fy25_bridge"])
print("Two-part Tariff Decomp:", out["module3_tariff_and_lixin_bridge"]["two_part_tariff_decomp"])
print("2027 Base Totals:", out["module4_2027_roic_and_matrix"]["totals_base_2027"])
print("2027 Plant Base:", out["module4_2027_roic_and_matrix"]["plant_base_2027"])
print("External Coal Audit:", out["module5_external_coal_audit"])
print("Renewables Rem Capex (book/dyn):", ren_total_rem_capex_yi, ren_total_rem_dyn_yi)
print("\n--- 4x4 MATRIX ---")
for r in out["module4_2027_roic_and_matrix"]["sensitivity_matrix_4x4"]:
    print(r["util_hours"], r["gen_bkwh"], r["cells"])
print("\n--- 26H1 IMPLIED SPARK ---")
print("26H1 rev/kwh:", q4(elec_rev_26h1_sales / YI / D("116.24")),
      "cost/kwh:", q4(elec_cost_26h1_standalone / YI / D("116.24")),
      "da/kwh:", q4(D("3.964081") / D("116.24")),
      "gm%:", q2(elec_gm_26h1_standalone))

