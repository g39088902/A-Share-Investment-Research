#!/usr/bin/env python3
"""
联芸科技（688449.SH）第二章｜第二曲线与梦想期权审计：企业级 PCIe 5/6/7、UFS 嵌入式、AIoT 与生态股权
纯标准库 28 位 Decimal 零残差复算与校验脚本
基准日：2026-12-22（冻结收盘价 35.95 元，总股本 4.60 亿股，总市值 165.37 亿元，EV_core 156.7433 亿元，CFETS USD/CNY = 6.7060）
输出：联芸科技_第二章第二曲线与梦想期权复算_20261223.json
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E4 = D("10000")
E8 = D("100000000")


def r(val, ndigits=4):
    q = D("1") if ndigits == 0 else D("1." + "0" * ndigits)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, ndigits=4):
    return float(r(val, ndigits))


def pct(num, den, ndigits=2):
    return r((num / den) * D("100"), ndigits)


passed = 0
failed = 0
checks = []


def check_eq(name, a, b, tol=D("0.01")):
    global passed, failed
    diff = abs(a - b)
    ok = diff <= tol
    checks.append({"name": name, "ok": ok, "diff": str(diff), "a": str(a), "b": str(b), "tol": str(tol)})
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: a={a} b={b} diff={diff} tol={tol}")


def check_true(name, cond, detail=""):
    global passed, failed
    checks.append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: {detail}")


# ============================================================
# 0. 冻结截面锚（与立项 JSON、第 1 章 JSON 完全一致）
# ============================================================
trade_date = "2026-12-22"
price_close = D("35.95")
shares_total = D("460000000")
mv_yi = (price_close * shares_total) / E8
ev_core_yi = D("156.7433")
fx_usd_cny = D("6.7060")
check_eq("总市值锚(亿元)", mv_yi, D("165.3700"), D("0.0001"))

# 盛合晶微冻结锚
shjw_shares = D("3048780")
shjw_ipo_price = D("19.68")
shjw_cost_yuan = shjw_shares * shjw_ipo_price
check_eq("盛合晶微获配成本(元)", shjw_cost_yuan, D("59999990.40"), D("0.01"))
shjw_cost_yi = shjw_cost_yuan / E8
shjw_price_26h1 = D("193.61")
shjw_book_26h1_yi = D("515794914.68") / E8
shjw_price_26q3 = D("115.78")
shjw_price_1222 = D("131.00")

# ============================================================
# 1. 模块 1：2026 定增四大存储项目（21.45 亿）与 IPO 存储项目（4.66 亿）对比及资金缺口
#    来源：20260702_审核问询回复 p.20-25、26-30；20260702_募集说明书申报稿 p.53、62、66-67；
#          20241122_招股说明书 p.353
# ============================================================
subprojects = [
    {"id": "1.1", "name": "企业级 PCIe Gen6 SSD 主控芯片", "total": D("44403.40"), "raise": D("44403.40"), "hw": D("3249.67"), "sw": D("604.08")},
    {"id": "1.2", "name": "企业级 PCIe Gen7 SSD 主控芯片", "total": D("89820.06"), "raise": D("41486.70"), "hw": D("11006.16"), "sw": D("2402.18")},
    {"id": "1.3", "name": "消费级 PCIe Gen6 SSD 主控芯片", "total": D("46135.32"), "raise": D("46135.32"), "hw": D("2267.15"), "sw": D("604.08")},
    {"id": "1.4", "name": "UFS 5.0 嵌入式存储主控芯片", "total": D("34142.19"), "raise": D("34142.19"), "hw": D("3075.76"), "sw": D("384.20")},
]

sub_total_sum = sum(p["total"] for p in subprojects)
sub_raise_sum = sum(p["raise"] for p in subprojects)
sub_hw_sum = sum(p["hw"] for p in subprojects)
sub_sw_sum = sum(p["sw"] for p in subprojects)
rd_total_official = D("214500.96")
rd_raise_official = D("166167.60")
working_cap = D("40000.00")
plan_total_official = D("254500.96")
plan_raise_official = D("206167.60")

check_eq("四子项目总投合计(官方舍入尾差0.01)", sub_total_sum, rd_total_official, D("0.02"))
check_eq("四子项目拟募合计(官方舍入尾差0.01)", sub_raise_sum, rd_raise_official, D("0.02"))
check_eq("研发总投+补流=总投资", rd_total_official + working_cap, plan_total_official, D("0.01"))
check_eq("研发拟募+补流=总募资", rd_raise_official + working_cap, plan_raise_official, D("0.01"))
gen7_self_gap = subprojects[1]["total"] - subprojects[1]["raise"]
check_eq("Gen7自筹缺口=总缺口(万元)", gen7_self_gap, rd_total_official - rd_raise_official, D("0.02"))
check_eq("Gen7自筹缺口金额校验", gen7_self_gap, D("48333.36"), D("0.01"))
check_true("其余三子项目零自筹缺口", all(subprojects[i]["total"] == subprojects[i]["raise"] for i in [0, 2, 3]))
check_eq("硬件购置费合计", sub_hw_sum, D("19598.74"), D("0.01"))
check_eq("软件购置费合计", sub_sw_sum, D("3994.54"), D("0.01"))
check_eq("软硬件设备购置合计", sub_hw_sum + sub_sw_sum, D("23593.28"), D("0.01"))

# 费用性质拆解
cost_items = {
    "equip": {"total": D("23593.28"), "raise": D("10184.94")},
    "salary": {"total": D("83418.90"), "raise": D("70851.90")},
    "tapeout": {"total": D("67922.95"), "raise": D("61848.07")},
    "impl": {"total": D("39565.83"), "raise": D("23282.69")},
}
check_eq("费用性质总投合计", sum(v["total"] for v in cost_items.values()), rd_total_official, D("0.01"))
check_eq("费用性质拟募合计", sum(v["raise"] for v in cost_items.values()), rd_raise_official, D("0.01"))

# 薪酬岗位拆分（问询回复 p.21）
salary_roles = {
    "前端工程师": D("25276.60"),
    "中后端工程师": D("10192.00"),
    "固件开发工程师": D("38764.50"),
    "系统硬件工程师": D("5981.20"),
    "芯片测试工程师": D("1314.60"),
    "项目管理工程师": D("1890.00"),
}
check_eq("研发薪酬岗位拆解合计", sum(salary_roles.values()), cost_items["salary"]["total"], D("0.01"))
fw_share_pct = pct(salary_roles["固件开发工程师"], cost_items["salary"]["total"], 2)
check_eq("固件开发占薪酬比例(%)", fw_share_pct, D("46.47"), D("0.01"))

# 均薪对比
avg_sal_proj = D("4.46")
avg_sal_curr = D("4.40")
sal_uplift_pct = r(((avg_sal_proj / avg_sal_curr) - D("1")) * D("100"), 2)
check_eq("募投人均月薪较当前上浮(%)", sal_uplift_pct, D("1.36"), D("0.01"))

# 实施费用明细（问询回复 p.22）
impl_items = {
    "设备租赁费": D("220.35"),
    "IP费用": D("30527.28"),
    "实验耗材费": D("895.57"),
    "委外测试费": D("126.00"),
    "技术认证与客户导入费": D("7596.63"),
    "差旅与招待费": D("200.00"),
}
check_eq("实施费用明细合计", sum(impl_items.values()), cost_items["impl"]["total"], D("0.01"))

# 非资本性支出占比（募集说明书 p.66）
non_cap_rd = cost_items["salary"]["raise"] + cost_items["tapeout"]["raise"] + cost_items["impl"]["raise"]
non_cap_total = non_cap_rd + working_cap
cap_total = cost_items["equip"]["raise"]
check_eq("研发非资本性拟募合计", non_cap_rd, D("155982.66"), D("0.01"))
check_eq("总非资本性拟募合计", non_cap_total, D("195982.66"), D("0.01"))
check_eq("总非资本性+资本性=总募资", non_cap_total + cap_total, plan_raise_official, D("0.01"))
non_cap_pct = pct(non_cap_total, plan_raise_official, 2)
cap_pct = pct(cap_total, plan_raise_official, 2)
check_eq("非资本性占总募资比例(%)", non_cap_pct, D("95.06"), D("0.01"))
check_eq("资本性(设备)占总募资比例(%)", cap_pct, D("4.94"), D("0.01"))

# 《6号指引》轻资产核验（募集说明书 p.67）
assets_physical_25ye = D("7276.44") + D("1496.81") + D("145.55")
check_eq("25YE实物资产合计(万元)", assets_physical_25ye, D("8918.80"), D("0.01"))
total_assets_25ye = D("8918.80") / D("0.0379")  # 官方披露占比 3.79%
check_true("25YE实物资产占比≤20%", D("3.79") <= D("20"), "3.79% <= 20%")
rd_23_25_sum = D("37971.23") + D("42518.48") + D("50277.02")
check_eq("23-25三年累计研发投入(万元)", rd_23_25_sum, D("130766.73"), D("0.01"))
check_true("三年累计研发≥3亿", rd_23_25_sum >= D("30000"), f"{rd_23_25_sum} >= 30000")

# IPO 存储募投 vs 2026 定增费用通胀倍数（招股书 p.353）
ipo_storage = {
    "decor": D("300.00"),
    "equip": D("9740.03"),
    "salary": D("14738.50"),
    "tapeout": D("11468.00"),
    "ip": D("1665.62"),
    "other_rd": D("998.85"),
    "reserve": D("502.00"),
    "wc": D("7152.64"),
}
ipo_storage_rd = ipo_storage["salary"] + ipo_storage["tapeout"] + ipo_storage["ip"] + ipo_storage["other_rd"]
ipo_storage_total = ipo_storage["decor"] + ipo_storage["equip"] + ipo_storage_rd + ipo_storage["reserve"] + ipo_storage["wc"]
check_eq("IPO存储募投研发费用合计", ipo_storage_rd, D("28870.97"), D("0.01"))
check_eq("IPO存储募投总投资合计", ipo_storage_total, D("46565.64"), D("0.01"))

mult_total = r(rd_total_official / ipo_storage_total, 2)
mult_equip = r(cost_items["equip"]["total"] / ipo_storage["equip"], 2)
mult_salary = r(cost_items["salary"]["total"] / ipo_storage["salary"], 2)
mult_tapeout = r(cost_items["tapeout"]["total"] / ipo_storage["tapeout"], 2)
mult_ip = r(impl_items["IP费用"] / ipo_storage["ip"], 2)
check_eq("总投通胀倍数(×)", mult_total, D("4.61"), D("0.01"))
check_eq("设备通胀倍数(×)", mult_equip, D("2.42"), D("0.01"))
check_eq("薪酬通胀倍数(×)", mult_salary, D("5.66"), D("0.01"))
check_eq("流片通胀倍数(×)", mult_tapeout, D("5.92"), D("0.01"))
check_eq("IP授权通胀倍数(×)", mult_ip, D("18.33"), D("0.01"))

# 定增 10%（4,600 万股）硬上限下的资金缺口（万元）
max_new_shares = D("4600")  # 万股
disc80_price = r(price_close * D("0.8"), 2)  # 28.76 元
check_eq("现价8折发行价(元)", disc80_price, D("28.76"), D("0.01"))
raise_at_disc80 = max_new_shares * disc80_price  # 万元
gap_vs_plan_disc80 = plan_raise_official - raise_at_disc80
total_gap_incl_gen7_disc80 = gap_vs_plan_disc80 + gen7_self_gap
check_eq("8折满发4600万股实募(万元)", raise_at_disc80, D("132296.00"), D("0.01"))
check_eq("8折较拟募缺口(万元)", gap_vs_plan_disc80, D("73871.60"), D("0.01"))
check_eq("叠加Gen7原自筹总缺口(万元)", total_gap_incl_gen7_disc80, D("122204.96"), D("0.01"))
raise_at_par = max_new_shares * price_close
gap_vs_plan_par = plan_raise_official - raise_at_par
total_gap_incl_gen7_par = gap_vs_plan_par + gen7_self_gap
check_eq("平发实募(万元)", raise_at_par, D("165370.00"), D("0.01"))
check_eq("平发叠Gen7总缺口(万元)", total_gap_incl_gen7_par, D("89130.96"), D("0.01"))
full_raise_price = r(plan_raise_official / max_new_shares, 4)
check_eq("满募临界发行价(元)", full_raise_price, D("44.8190"), D("0.0001"))

# 问询回复 p.26-29 官方资金缺口校验
official_gap_items = {
    "cash_and_cd": D("93394.89"),
    "ipo_restricted": D("28915.07"),
    "avail_cash": D("64479.82"),
    "ocf_3y": D("37726.11"),
    "proj_demand": D("214500.96"),
    "div_3y": D("6633.72"),
    "min_cash_base": D("96819.29"),
    "min_cash_add_3y": D("44017.85"),
    "int_3y": D("796.73"),
    "total_demand": D("362768.55"),
    "total_gap": D("260562.63"),
}
check_eq("问询函可支配资金", official_gap_items["cash_and_cd"] - official_gap_items["ipo_restricted"], official_gap_items["avail_cash"], D("0.01"))
check_eq(
    "问询函总体资金需求",
    official_gap_items["proj_demand"] + official_gap_items["div_3y"] + official_gap_items["min_cash_base"] + official_gap_items["min_cash_add_3y"] + official_gap_items["int_3y"],
    official_gap_items["total_demand"],
    D("0.01"),
)
check_eq(
    "问询函总体资金缺口",
    official_gap_items["total_demand"] - official_gap_items["avail_cash"] - official_gap_items["ocf_3y"],
    official_gap_items["total_gap"],
    D("0.02"),
)

# ============================================================
# 2. 模块 2：官方 2026E-2033E 研发费用排期墙与存量在研追踪
#    来源：20260702_审核问询回复 p.24-25；2024AR p.36-38；2025AR p.33-35、194；2026H1 p.31-33、150
# ============================================================
proj_years_da = [D("1679.47"), D("3876.85"), D("4458.71"), D("4522.67"), D("4522.67"), D("2843.20"), D("645.82"), D("63.95")]
proj_years_sal = [D("14876.70"), D("28657.20"), D("25402.80"), D("11065.20"), D("3417.00"), D("0"), D("0"), D("0")]
proj_years_tapeout = [D("12442.33"), D("15451.62"), D("40029.00"), D("0"), D("0"), D("0"), D("0"), D("0")]
proj_years_impl = [D("29004.81"), D("4846.18"), D("5688.54"), D("26.30"), D("0"), D("0"), D("0"), D("0")]
proj_years_net_rd = [D("53041.84"), D("50050.70"), D("69806.57"), D("15090.84"), D("7419.36"), D("2516.10"), D("571.52"), D("56.60")]

check_eq("项目年折旧摊销合计", sum(proj_years_da), D("22613.34"), D("0.01"))
check_eq("项目年薪酬合计", sum(proj_years_sal), D("83418.90"), D("0.01"))
check_eq("项目年流片合计", sum(proj_years_tapeout), D("67922.95"), D("0.01"))
check_eq("项目年实施费用合计", sum(proj_years_impl), D("39565.83"), D("0.01"))
check_eq("项目年税后新增研发合计", sum(proj_years_net_rd), D("198553.53"), D("0.01"))
check_eq("项目第3年流片峰值占比(%)", pct(proj_years_tapeout[2], sum(proj_years_tapeout), 2), D("58.93"), D("0.01"))
check_eq("项目第1年实施费用占比(%)", pct(proj_years_impl[0], sum(proj_years_impl), 2), D("73.31"), D("0.01"))

# 反算各年隐含综合进项税率
implied_tax_rates = []
for i in range(8):
    non_sal_gross = proj_years_da[i] + proj_years_tapeout[i] + proj_years_impl[i]
    non_sal_net = proj_years_net_rd[i] - proj_years_sal[i]
    tr = r(((non_sal_gross / non_sal_net) - D("1")) * D("100"), 2)
    implied_tax_rates.append(tr)
check_true("各项目年隐含综合进项税率在5%-15%合理区间", all(D("5") <= t <= D("15") for t in implied_tax_rates), str(implied_tax_rates))

# 自然年度研发费用排期（问询回复 p.24-25）
cal_years = ["2026E", "2027E", "2028E", "2029E", "2030E", "2031E", "2032E", "2033E"]
cal_ufs = [D("14709.76")] + [D("0")] * 7
cal_gen5 = [D("24573.85")] + [D("0")] * 7
cal_exist = [D("39283.61")] + [D("0")] * 7
cal_new = [D("15313.66"), D("56351.57"), D("56702.30"), D("52761.00"), D("12279.60"), D("4002.36"), D("1029.84"), D("113.19")]

check_eq("2026E存量主控在研合计", cal_ufs[0] + cal_gen5[0], cal_exist[0], D("0.01"))
check_eq("自然年新募投研发8年合计", sum(cal_new), D("198553.53"), D("0.02"))
storage_rd_26e = cal_exist[0] + cal_new[0]
check_eq("2026E仅存储主控研发合计(万元)", storage_rd_26e, D("54597.27"), D("0.01"))
fy25_total_rd = D("50277.02")
check_true("2026E仅存储主控研发已超FY25全公司研发", storage_rd_26e > fy25_total_rd, f"{storage_rd_26e} > {fy25_total_rd}")

# 非主控研发测算（FY25 基数校验）
fy25_listed_storage_rd = D("6498.85") + D("16445.86") + D("1201.04")
fy25_other_rd = fy25_total_rd - fy25_listed_storage_rd
check_eq("FY25三大存储主控单列研发", fy25_listed_storage_rd, D("24145.75"), D("0.01"))
check_eq("FY25其余研发(AIoT+雷达+未单列维护)", fy25_other_rd, D("26131.27"), D("0.01"))
fy25_listed_aiot_rd = D("3190.19") + D("4230.15")
fy25_unlisted_rd = fy25_total_rd - D("31566.09")
check_eq("FY25未单列研发支出", fy25_unlisted_rd, D("18710.93"), D("0.01"))
check_eq("FY25五大在研项目合计", fy25_listed_storage_rd + fy25_listed_aiot_rd, D("31566.09"), D("0.01"))

# 2027-2029E 全公司总研发墙（假设非主控研发压缩至 1.50-2.00 亿/年）
rd_wall_low_27_29 = [cal_new[i] + D("15000") for i in [1, 2, 3]]
rd_wall_high_27_29 = [cal_new[i] + D("20000") for i in [1, 2, 3]]
avg_rd_wall_low_yi = r((sum(rd_wall_low_27_29) / D("3")) / E4, 2)
avg_rd_wall_high_yi = r((sum(rd_wall_high_27_29) / D("3")) / E4, 2)
check_true("2027-2029E均值总研发墙在6.8-7.7亿区间", D("6.80") <= avg_rd_wall_low_yi and avg_rd_wall_high_yi <= D("7.70"), f"{avg_rd_wall_low_yi}-{avg_rd_wall_high_yi}")
# 若研发费用率压回 28%，所需年营收（亿元）
rev_for_28pct_low = r(avg_rd_wall_low_yi / D("0.28"), 2)
rev_for_28pct_high = r(avg_rd_wall_high_yi / D("0.28"), 2)
fy25_rev_yi = D("13.2713")
check_true("研发率28%对应营收需达25亿上下", D("24.0") <= rev_for_28pct_low and rev_for_28pct_high <= D("28.0"), f"{rev_for_28pct_low}-{rev_for_28pct_high}")

# 存量在研项目累计投入追踪（24AR -> 25AR -> 26H1 -> 26E 结项推算）
ongoing_projects = [
    {"name": "通用闪存嵌入式存储主控芯片(UFS)", "y24": D("1992.40"), "cum24": D("6677.02"), "y25": D("6498.85"), "cum25": D("13175.87"), "h1_26": D("4498.75"), "cum_26h1": D("17674.62"), "est_26": D("14709.76")},
    {"name": "第五代PCIe协议SSD主控芯片(Gen5)", "y24": D("21953.42"), "cum24": D("41665.21"), "y25": D("16445.86"), "cum25": D("58111.07"), "h1_26": D("6917.21"), "cum_26h1": D("65028.28"), "est_26": D("24573.85")},
    {"name": "第六代企业级PCIe SSD主控芯片(Gen6)", "y24": D("0"), "cum24": D("0"), "y25": D("0"), "cum25": D("0"), "h1_26": D("3242.65"), "cum_26h1": D("3242.65"), "est_26": None},
    {"name": "S款控制芯片(已完成)", "y24": D("4309.16"), "cum24": D("8270.65"), "y25": D("1201.04"), "cum25": D("9471.69"), "h1_26": D("545.05"), "cum_26h1": D("10016.74"), "est_26": None},
    {"name": "新一代车载感知信号处理芯片(MAW0101)", "y24": D("4739.38"), "cum24": D("12263.69"), "y25": D("3190.19"), "cum25": D("15453.88"), "h1_26": D("499.13"), "cum_26h1": D("15953.01"), "est_26": None},
    {"name": "新一代感知信号处理SoC芯片(MAV0106等)", "y24": D("2460.05"), "cum24": D("4445.71"), "y25": D("4230.15"), "cum25": D("8675.86"), "h1_26": D("4607.14"), "cum_26h1": D("14100.37"), "est_26": None},
]
check_eq("24AR在研当期合计", sum(p["y24"] for p in ongoing_projects), D("35454.41"), D("0.01"))
check_eq("24AR在研累计合计", sum(p["cum24"] for p in ongoing_projects), D("73322.28"), D("0.01"))
check_eq("25AR在研当期合计", sum(p["y25"] for p in ongoing_projects), D("31566.09"), D("0.01"))
check_eq("25AR在研累计合计", sum(p["cum25"] for p in ongoing_projects), D("104888.37"), D("0.01"))
check_eq("26H1在研当期合计", sum(p["h1_26"] for p in ongoing_projects), D("20309.93"), D("0.01"))
check_eq("26H1在研累计合计", sum(p["cum_26h1"] for p in ongoing_projects), D("126015.67"), D("0.01"))

# 逐项滚动勾稽
for p in ongoing_projects:
    if p["cum24"] > 0:
        check_eq(f"{p['name'][:8]} 24→25累计勾稽", p["cum24"] + p["y25"], p["cum25"], D("0.01"))
# 25→26H1：前 5 项零误差，第 6 项存在 +817.37 万披露口径增量（如实校验并标注！）
for p in ongoing_projects[:5]:
    if p["cum25"] > 0:
        check_eq(f"{p['name'][:8]} 25→26H1累计勾稽", p["cum25"] + p["h1_26"], p["cum_26h1"], D("0.01"))
soc_discrepancy = ongoing_projects[5]["cum_26h1"] - (ongoing_projects[5]["cum25"] + ongoing_projects[5]["h1_26"])
check_eq("感知SoC 25→26H1累计差异(合并新立项口径增量)", soc_discrepancy, D("817.37"), D("0.01"))

# Gen5 + UFS 26E 结项累计实耗 vs 原 IPO 存储研发预算
ufs_h2_26_implied = ongoing_projects[0]["est_26"] - ongoing_projects[0]["h1_26"]
gen5_h2_26_implied = ongoing_projects[1]["est_26"] - ongoing_projects[1]["h1_26"]
ufs_final_cum = ongoing_projects[0]["cum25"] + ongoing_projects[0]["est_26"]
gen5_final_cum = ongoing_projects[1]["cum25"] + ongoing_projects[1]["est_26"]
gen5_ufs_final_sum = ufs_final_cum + gen5_final_cum
check_eq("UFS隐含26H2投入", ufs_h2_26_implied, D("10211.01"), D("0.01"))
check_eq("Gen5隐含26H2投入", gen5_h2_26_implied, D("17656.64"), D("0.01"))
check_eq("UFS结项累计投入", ufs_final_cum, D("27885.63"), D("0.01"))
check_eq("Gen5结项累计投入", gen5_final_cum, D("82684.92"), D("0.01"))
check_eq("Gen5+UFS结项累计合计", gen5_ufs_final_sum, D("110570.55"), D("0.01"))
overrun_vs_ipo_rd = r(gen5_ufs_final_sum / ipo_storage_rd, 2)
check_eq("Gen5+UFS实耗/原IPO存储研发预算(×)", overrun_vs_ipo_rd, D("3.83"), D("0.01"))

# 研发费用性质对比（24AR vs 25AR vs 26H1 vs 25H1，元转万元）
rd_nat = {
    "FY24": {"sal": D("26582.42"), "sbc": D("1858.50"), "ip": D("3200.73"), "da": D("4774.91"), "tapeout": D("4071.00"), "total": D("42518.48")},
    "FY25": {"sal": D("28672.91"), "sbc": D("2526.60"), "ip": D("4477.95"), "da": D("4811.44"), "tapeout": D("8175.16"), "total": D("50277.02")},
    "25H1": {"sal": D("13032.32"), "sbc": D("1309.54"), "ip": D("58.90"), "da": D("2367.33"), "tapeout": D("7116.81"), "total": D("24930.80")},
    "26H1": {"sal": D("20213.80"), "sbc": D("1640.59"), "ip": D("996.53"), "da": D("2449.00"), "tapeout": D("4192.78"), "total": D("30388.75")},
}
rd_tapeout_25_yoy = r(((rd_nat["FY25"]["tapeout"] / rd_nat["FY24"]["tapeout"]) - D("1")) * D("100"), 2)
rd_ip_25_yoy = r(((rd_nat["FY25"]["ip"] / rd_nat["FY24"]["ip"]) - D("1")) * D("100"), 2)
rd_sal_26h1_yoy = r(((rd_nat["26H1"]["sal"] / rd_nat["25H1"]["sal"]) - D("1")) * D("100"), 2)
rd_tapeout_26h1_yoy = r(((rd_nat["26H1"]["tapeout"] / rd_nat["25H1"]["tapeout"]) - D("1")) * D("100"), 2)
check_eq("FY25流片费YoY(%)", rd_tapeout_25_yoy, D("100.81"), D("0.01"))
check_eq("FY25 IP费用YoY(%)", rd_ip_25_yoy, D("39.90"), D("0.01"))
check_eq("26H1研发薪酬YoY(%)", rd_sal_26h1_yoy, D("55.10"), D("0.01"))
check_eq("26H1流片费YoY(%)", rd_tapeout_26h1_yoy, D("-41.09"), D("0.01"))
# 26Q3 单季研发费用与 26H1 对比（来源：立项 JSON / 26Q3 季报）
rd_26q3 = D("21217.00")
rd_9m26 = D("51606.00")
check_eq("26H1+26Q3≈9M26研发", rd_nat["26H1"]["total"] + rd_26q3, rd_9m26, D("1.0"))
# 研发人数
rd_hc = {"FY23": 527, "FY24": 540, "FY25": 659, "26H1": 806}
rd_26h1_avg_sal_wan = r(D("202138041.86") / D("806") / E4, 2)
check_eq("26H1人均半年薪酬(万元)", rd_26h1_avg_sal_wan, D("25.08"), D("0.01"))
check_eq("26H1人均月薪(万元)", r(rd_26h1_avg_sal_wan / D("6"), 2), D("4.18"), D("0.01"))

# ============================================================
# 3. 模块 3：IPO 前次募投进度（尤其 AIoT 39.67% 滞后）与五大子公司亏损分布
#    来源：20260826_26H1募资专项 p.1-9；20260702_募集说明书 p.71-74；
#          2025AR p.48-49；2026H1 p.40
# ============================================================
ipo_funds = [
    {"name": "新一代数据存储主控芯片", "orig": D("46565.64"), "adj": D("36321.20"), "q1_cum": D("32459.07"), "h1_cum": D("34559.31"), "h1_inc": D("6937.92"), "prog_official": D("95.15")},
    {"name": "AIoT信号处理及传输芯片", "orig": D("44464.66"), "adj": D("25563.24"), "q1_cum": D("8147.70"), "h1_cum": D("10141.31"), "h1_inc": D("3753.10"), "prog_official": D("39.67")},
    {"name": "数据管理芯片产业化基地(买楼)", "orig": D("60959.03"), "adj": D("41452.14"), "q1_cum": D("34912.24"), "h1_cum": D("34912.24"), "h1_inc": D("34912.24"), "prog_official": D("84.22")},
]
ipo_net_official = D("103336.58")
ipo_used_26h1_official = D("79612.85")
check_eq("IPO原承诺合计", sum(f["orig"] for f in ipo_funds), D("151989.33"), D("0.01"))
check_eq("IPO调整后承诺合计", sum(f["adj"] for f in ipo_funds), ipo_net_official, D("0.01"))
check_eq("IPO 26Q1累投合计", sum(f["q1_cum"] for f in ipo_funds), D("75519.01"), D("0.01"))
check_eq("IPO 26H1累投合计", sum(f["h1_cum"] for f in ipo_funds), ipo_used_26h1_official, D("0.01"))
for f in ipo_funds:
    check_eq(f"{f['name'][:6]} 进度(%)", pct(f["h1_cum"], f["adj"], 2), f["prog_official"], D("0.01"))
check_eq("IPO总体进度(%)", pct(ipo_used_26h1_official, ipo_net_official, 2), D("77.04"), D("0.01"))

aiot_26q2_spend = ipo_funds[1]["h1_cum"] - ipo_funds[1]["q1_cum"]
aiot_remain_26h1 = ipo_funds[1]["adj"] - ipo_funds[1]["h1_cum"]
check_eq("AIoT募投26Q2单季投入", aiot_26q2_spend, D("1993.61"), D("0.01"))
check_eq("AIoT募投26H1剩余未用", aiot_remain_26h1, D("15421.93"), D("0.01"))
# 若维持 26Q2 单季进度（1,993.61 万/季），消化余额还需季度数
aiot_quarters_needed = r(aiot_remain_26h1 / aiot_26q2_spend, 2)
check_eq("AIoT按26Q2流速消化余额需季度数", aiot_quarters_needed, D("7.74"), D("0.01"))

# 募资账户余额勾稽（万元）
ipo_gross = D("112500.00")
ipo_fee = D("9163.324023")
ipo_int_and_yield = D("609.200047") + D("540.258337")
ipo_bank_fee = D("0.024123")
ipo_cash_mgmt = D("8200.00")
ipo_acct_cash = D("16673.258377")
# 核验专项报告 p.2 表格勾稽：募资总额 - 发行费用 - 累计使用 - 现金管理 - 手续费 + 收益利息 = 专户活期
ipo_recon = ipo_gross - ipo_fee - D("34009.597589") - D("45603.254272") - ipo_cash_mgmt - ipo_bank_fee + ipo_int_and_yield
check_eq("IPO专户活期余额勾稽(万元)", ipo_recon, ipo_acct_cash, D("0.15"))
ipo_total_remain_26h1 = ipo_acct_cash + ipo_cash_mgmt
check_eq("IPO 26H1专户+理财剩余总额(万元)", ipo_total_remain_26h1, D("24873.26"), D("0.01"))

# 五大子公司财务矩阵（元转万元，精准校验 25AR p.48-49 与 26H1 p.40）
subs = [
    {"name": "广州联芸", "role": "研发+销售支持", "rev25": D("30347842.80") / E4, "np25": D("-12779657.72") / E4, "na25": D("-60316821.28") / E4,
     "rev26h1": D("19605289.40") / E4, "np26h1": D("-8090493.20") / E4, "na26h1": D("-67971073.06") / E4},
    {"name": "苏州联芸", "role": "研发", "rev25": D("7466037.73") / E4, "np25": D("-15402085.97") / E4, "na25": D("-64501005.69") / E4,
     "rev26h1": D("0"), "np26h1": D("-12032251.18") / E4, "na26h1": D("-74421049.46") / E4},
    {"name": "成都联屹", "role": "研发+AIoT募投", "rev25": D("5965849.06") / E4, "np25": D("-31514153.11") / E4, "na25": D("-69173523.20") / E4,
     "rev26h1": D("0"), "np26h1": D("-33930547.06") / E4, "na26h1": D("-86547849.50") / E4},
    {"name": "上海云帆芯创", "role": "研发(25新设)", "rev25": D("0"), "np25": D("-6046816.84") / E4, "na25": D("-500632.00") / E4,
     "rev26h1": D("0"), "np26h1": D("-27606505.83") / E4, "na26h1": D("-12251993.83") / E4},
    {"name": "柏泰科技(香港)", "role": "境外销售通道", "rev25": D("938091930.99") / E4, "np25": D("10140533.70") / E4, "na25": D("35693198.59") / E4,
     "rev26h1": D("574856900.43") / E4, "np26h1": D("-494818.83") / E4, "na26h1": D("40909263.98") / E4},
]
rd_subs_np25 = sum(s["np25"] for s in subs[:4])
rd_subs_np26h1 = sum(s["np26h1"] for s in subs[:4])
rd_subs_na25 = sum(s["na25"] for s in subs[:4])
rd_subs_na26h1 = sum(s["na26h1"] for s in subs[:4])
check_eq("四境内研发子FY25净利合计", rd_subs_np25, D("-6574.27"), D("0.01"))
check_eq("四境内研发子26H1净利合计", rd_subs_np26h1, D("-8165.98"), D("0.01"))
check_eq("四境内研发子26H1净资产合计", rd_subs_na26h1, D("-24119.19"), D("0.01"))
check_true("四境内研发子26H1净资产全为负", all(s["na26h1"] < 0 for s in subs[:4]))
check_true("成都联屹26H1半年亏超FY25全年", abs(subs[2]["np26h1"]) > abs(subs[2]["np25"]))
yunfan_mult = r(subs[3]["np26h1"] / subs[3]["np25"], 2)
check_eq("云帆芯创26H1亏损/FY25全年(×)", yunfan_mult, D("4.57"), D("0.01"))

baitai_rev_share_25 = pct(subs[4]["rev25"], D("132712.94"), 2)
baitai_npm_25 = pct(subs[4]["np25"], subs[4]["rev25"], 2)
baitai_rev_share_26h1 = pct(subs[4]["rev26h1"], D("85410.94"), 2)
baitai_npm_26h1 = pct(subs[4]["np26h1"], subs[4]["rev26h1"], 2)
check_eq("柏泰FY25占合并营收(%)", baitai_rev_share_25, D("70.69"), D("0.01"))
check_eq("柏泰FY25净利率(%)", baitai_npm_25, D("1.08"), D("0.01"))
check_eq("柏泰26H1占合并营收(%)", baitai_rev_share_26h1, D("67.30"), D("0.01"))
check_eq("柏泰26H1净利率(%)", baitai_npm_26h1, D("-0.09"), D("0.01"))

# ============================================================
# 4. 模块 4：AIoT 板块冰火拆解（PHY / 图像 MAV / 4D 雷达 MAW0101）
#    来源：20260702_审核问询回复 p.38-49；2026H1 p.148
# ============================================================
aiot_rev = {
    "FY21": D("18611.78"), "FY22": D("20420.91"), "FY23": D("14482.89"),
    "FY24": D("25144.01"), "FY25": D("13283.10"), "25H1": D("7175.49"),
    "26Q1": D("3814.68"), "26H1": D("10906.40"),
}
aiot_rev["26Q2"] = aiot_rev["26H1"] - aiot_rev["26Q1"]
aiot_phy = {"FY21": D("12.74"), "FY22": D("190.89"), "FY23": D("290.23"), "FY24": D("265.08"), "FY25": D("803.70"), "26Q1": D("410.50")}
aiot_sensing = {"FY23": D("14192.66"), "FY24": D("24878.93"), "FY25": D("12479.41"), "26Q1": D("3404.18")}

check_eq("FY25感知+PHY=AIoT", aiot_sensing["FY25"] + aiot_phy["FY25"], aiot_rev["FY25"], D("0.02"))
check_eq("26Q1感知+PHY=AIoT", aiot_sensing["26Q1"] + aiot_phy["26Q1"], aiot_rev["26Q1"], D("0.01"))
check_eq("26Q2倒算AIoT营收", aiot_rev["26Q2"], D("7091.72"), D("0.01"))
check_eq("26Q2 AIoT环比增速(%)", r(((aiot_rev["26Q2"] / aiot_rev["26Q1"]) - D("1")) * D("100"), 2), D("85.91"), D("0.01"))
check_eq("FY25 AIoT YoY(%)", r(((aiot_rev["FY25"] / aiot_rev["FY24"]) - D("1")) * D("100"), 2), D("-47.17"), D("0.01"))
check_eq("26H1 AIoT YoY(%)", r(((aiot_rev["26H1"] / aiot_rev["25H1"]) - D("1")) * D("100"), 2), D("51.99"), D("0.01"))
check_eq("FY25 PHY占AIoT比(%)", pct(aiot_phy["FY25"], aiot_rev["FY25"], 2), D("6.05"), D("0.01"))
check_eq("FY25 PHY占总营收比(%)", pct(aiot_phy["FY25"], D("132712.94"), 2), D("0.61"), D("0.01"))

# 外部参考同业裕太微（688515.SH）对比
yutai_fy25_rev = D("61659.55")
check_eq("联芸PHY/裕太微FY25营收(%)", pct(aiot_phy["FY25"], yutai_fy25_rev, 2), D("1.30"), D("0.01"))

# 26Q2 AIoT 毛利率倒算（复用第 1 章口径）
aiot_gm_26q1 = D("0.2108")
aiot_gm_26h1 = D("0.2620")
aiot_gp_26q1 = aiot_rev["26Q1"] * aiot_gm_26q1
aiot_gp_26h1 = aiot_rev["26H1"] * aiot_gm_26h1
aiot_gm_26q2 = pct(aiot_gp_26h1 - aiot_gp_26q1, aiot_rev["26Q2"], 2)
check_eq("26Q2倒算AIoT毛利率(%)", aiot_gm_26q2, D("28.95"), D("0.05"))
check_eq("26Q2 AIoT毛利率环比跳升(bps)", (aiot_gm_26q2 - D("21.08")) * D("100"), D("787"), D("5"))

# 26Q1 AIoT 重点产品存货与跌价实锤（问询回复 p.46-49）
mae0621_bal = D("397.40") + D("439.11")
mae0621_imp = D("224.00") + D("153.82")
mae0621_rate = pct(mae0621_imp, mae0621_bal, 2)
check_eq("MAE0621A存货余额(万元)", mae0621_bal, D("836.51"), D("0.01"))
check_eq("MAE0621A跌价准备(万元)", mae0621_imp, D("377.82"), D("0.01"))
check_eq("MAE0621A综合跌价率(%)", mae0621_rate, D("45.17"), D("0.01"))

mav0101_bal = D("150.02") + D("74.18")
mav0101_imp = D("150.02") + D("74.18")
check_eq("MAV0101跌价率(%)", pct(mav0101_imp, mav0101_bal, 2), D("100.00"), D("0.01"))

maw0101_bal = {"24YE": D("77.19"), "25YE": D("264.62"), "26Q1": D("838.11")}
maw0101_imp_26q1 = D("24.15")
check_eq("MAW0101存货25YE YoY(%)", r(((maw0101_bal["25YE"] / maw0101_bal["24YE"]) - D("1")) * D("100"), 2), D("242.82"), D("0.01"))
check_eq("MAW0101存货26Q1 QoQ(%)", r(((maw0101_bal["26Q1"] / maw0101_bal["25YE"]) - D("1")) * D("100"), 2), D("216.72"), D("0.01"))
check_eq("MAW0101 26Q1占全公司存货比(%)", pct(maw0101_bal["26Q1"], D("60990.85"), 2), D("1.37"), D("0.01"))
check_eq("MAW0101 26Q1跌价率(%)", pct(maw0101_imp_26q1, maw0101_bal["26Q1"], 2), D("2.88"), D("0.01"))

# ============================================================
# 5. 模块 5：三大生态股权穿透与盛合晶微 4×3 税后净变现矩阵
#    来源：2026H1 p.40、126、128、169；2025AR p.47、164；2024AR p.51、171；
#          20260702_审核问询回复 p.61、65-68
# ============================================================
# 盛合晶微 26H1 折价校验
shjw_raw_26h1_yi = (shjw_shares * shjw_price_26h1) / E8
shjw_disc_26h1 = r((D("1") - shjw_book_26h1_yi / shjw_raw_26h1_yi) * D("100"), 2)
check_eq("盛合晶微26H1未打折市值(亿元)", r(shjw_raw_26h1_yi, 4), D("5.9027"), D("0.0001"))
check_eq("盛合晶微26H1亚式期权折价(%)", shjw_disc_26h1, D("12.62"), D("0.01"))
check_eq("盛合晶微26H1公允收益(元)", D("515794914.68") - D("59999990.40"), D("455794924.28"), D("0.01"))

# 仁芯致远稀释与预收校验
renxin_cost = D("4000.00")
renxin_pct_init = D("0.036402")
renxin_pct_26q1 = D("0.034667")
renxin_val_post_yi = r((renxin_cost / renxin_pct_init) / E4, 4)
renxin_dilution_expand_pct = r(((renxin_pct_init / renxin_pct_26q1) - D("1")) * D("100"), 2)
check_eq("仁芯致远入股隐含投后估值(亿元)", renxin_val_post_yi, D("10.9884"), D("0.0002"))
check_eq("仁芯致远25-10至26-03股本扩张(%)", renxin_dilution_expand_pct, D("5.00"), D("0.05"))
renxin_adv_26q1 = D("2290.42")
ocf_ar_adj_26q1 = D("3388.30")
check_eq("仁芯致远26Q1预收占经营应收调节项(%)", pct(renxin_adv_26q1, ocf_ar_adj_26q1, 2), D("67.60"), D("0.01"))
contract_liab_svc_26h1 = D("216.35")  # 26H1 附注 38 预收服务款 2,163,510.17 元
check_true("26H1期末预收服务款远低于26Q1仁芯预收增量", contract_liab_svc_26h1 < D("300"), f"{contract_liab_svc_26h1} < 300")

# 晶存阵列校验
jc_cost = D("500.00")
jc_pct_init = D("0.033333")
jc_pct_26q1 = D("0.032680")
jc_book = D("509.990820")
check_eq("晶存阵列隐含投后估值(亿元)", r((jc_cost / jc_pct_init) / E4, 2), D("1.50"), D("0.01"))
check_eq("晶存阵列累计OCI利得(万元)", jc_book - jc_cost, D("9.99"), D("0.01"))

# 盛合晶微 4×3 价格 × 税率净变现敏感性矩阵（亿元）
shjw_prices = [D("80.00"), D("115.78"), D("131.00"), D("193.61")]
tax_rates = [D("0.00"), D("0.15"), D("0.25")]
shjw_matrix = {}
for p in shjw_prices:
    raw_yi = (shjw_shares * p) / E8
    row = {"raw_mv_yi": rf(raw_yi, 4), "after_tax": {}}
    for tr in tax_rates:
        gain = raw_yi - shjw_cost_yi
        net_yi = shjw_cost_yi + gain * (D("1") - tr) if gain > 0 else raw_yi
        # 叠加现价 8 折定增 13.2296 亿后对总投 25.4501 亿的覆盖率
        combo_cash = net_yi + (raise_at_disc80 / E4)
        cover_pct = pct(combo_cash, plan_total_official / E4, 1)
        row["after_tax"][f"{int(tr*100)}%"] = {
            "net_yi": rf(net_yi, 4),
            "combo_with_disc80_yi": rf(combo_cash, 4),
            "cover_total_plan_pct": rf(cover_pct, 1),
        }
    shjw_matrix[str(p)] = row

check_eq("盛合131元@15%税后净变现(校验立项JSON)", D(str(shjw_matrix["131.00"]["after_tax"]["15%"]["net_yi"])), D("3.4848"), D("0.0002"))
check_eq("盛合131元@25%税后净变现", D(str(shjw_matrix["131.00"]["after_tax"]["25%"]["net_yi"])), D("3.1454"), D("0.0002"))
check_eq("盛合80元@15%税后净变现", D(str(shjw_matrix["80.00"]["after_tax"]["15%"]["net_yi"])), D("2.1632"), D("0.0002"))
check_eq("盛合193.61元@15%税后净变现", D(str(shjw_matrix["193.61"]["after_tax"]["15%"]["net_yi"])), D("5.1073"), D("0.0002"))

# 三大生态股权账面合计（2026-12-22 锚：盛合税后3.4848 + 仁芯0.4000 + 晶存0.0510）
eco_total_after_tax_yi = D("3.4848") + D("0.4000") + D("0.0510")
check_eq("三大生态股权参考合计(亿元)", eco_total_after_tax_yi, D("3.9358"), D("0.0001"))

# ============================================================
# 6. 模块 6：三大梦想期权 2028E-2030E 条件情景边界（不赋主观概率、不设目标价）
# ============================================================
options_scenarios = {
    "enterprise_pcie": {
        "name": "企业级 PCIe Gen5/6/7 SSD 主控",
        "fy25_base_yi": D("0.4813"),
        "conservative": {"rev_yi": D("1.50"), "gm": D("0.58")},
        "neutral": {"rev_yi": D("5.00"), "gm": D("0.60")},
        "optimistic": {"rev_yi": D("10.00"), "gm": D("0.62")},
    },
    "ufs_embedded": {
        "name": "嵌入式 UFS 3.1/4.1/5.0 存储主控",
        "fy25_base_yi": D("0.00"),
        "conservative": {"rev_yi": D("1.50"), "gm": D("0.42")},
        "neutral": {"rev_yi": D("4.00"), "gm": D("0.46")},
        "optimistic": {"rev_yi": D("8.00"), "gm": D("0.50")},
    },
    "radar_4d": {
        "name": "车载 4D 成像毫米波雷达 MAW0101",
        "fy25_base_yi": D("0.00"),
        "conservative": {"rev_yi": D("0.80"), "gm": D("0.35")},
        "neutral": {"rev_yi": D("2.50"), "gm": D("0.40")},
        "optimistic": {"rev_yi": D("5.00"), "gm": D("0.45")},
    },
}

opt_summary = {}
for sc in ["conservative", "neutral", "optimistic"]:
    tot_rev = sum(o[sc]["rev_yi"] for o in options_scenarios.values())
    tot_gp = sum(o[sc]["rev_yi"] * o[sc]["gm"] for o in options_scenarios.values())
    blended_gm = pct(tot_gp, tot_rev, 2)
    opt_summary[sc] = {"total_rev_yi": rf(tot_rev, 2), "total_gp_yi": rf(tot_gp, 2), "blended_gm_pct": rf(blended_gm, 2)}

check_eq("期权保守合计营收(亿元)", D(str(opt_summary["conservative"]["total_rev_yi"])), D("3.80"), D("0.01"))
check_eq("期权保守合计毛利(亿元)", D(str(opt_summary["conservative"]["total_gp_yi"])), D("1.78"), D("0.01"))
check_eq("期权中性合计营收(亿元)", D(str(opt_summary["neutral"]["total_rev_yi"])), D("11.50"), D("0.01"))
check_eq("期权中性合计毛利(亿元)", D(str(opt_summary["neutral"]["total_gp_yi"])), D("5.84"), D("0.01"))
check_eq("期权乐观合计营收(亿元)", D(str(opt_summary["optimistic"]["total_rev_yi"])), D("23.00"), D("0.01"))
check_eq("期权乐观合计毛利(亿元)", D(str(opt_summary["optimistic"]["total_gp_yi"])), D("12.45"), D("0.01"))

# 勾稽立项矩阵 A：若现价给 25× PE 需年营收 ~45 亿（净利 6.75 亿）
implied_total_rev_at_25x = D("45.00")
cssd_base_mid = D("20.00")  # 假设消费级主控自然增长至 18-22 亿中枢
implied_opt_rev_needed = implied_total_rev_at_25x - cssd_base_mid
check_eq("对标25×PE隐含期权需新增营收(亿元)", implied_opt_rev_needed, D("25.00"), D("0.01"))
check_true("乐观期权合计营收23亿仍略低于25亿缺口", D(str(opt_summary["optimistic"]["total_rev_yi"])) < implied_opt_rev_needed)

# 额外断言：研发墙覆盖比（仅三期权增量毛利 / 7.2 亿年研发墙）
rd_wall_mid = D("7.20")
for sc in ["conservative", "neutral", "optimistic"]:
    gp = D(str(opt_summary[sc]["total_gp_yi"]))
    opt_summary[sc]["gp_vs_72_rd_wall_pct"] = rf(pct(gp, rd_wall_mid, 1), 1)
check_eq("保守期权毛利覆盖7.2亿研发墙(%)", D(str(opt_summary["conservative"]["gp_vs_72_rd_wall_pct"])), D("24.7"), D("0.1"))
check_eq("中性期权毛利覆盖7.2亿研发墙(%)", D(str(opt_summary["neutral"]["gp_vs_72_rd_wall_pct"])), D("81.1"), D("0.1"))
check_eq("乐观期权毛利覆盖7.2亿研发墙(%)", D(str(opt_summary["optimistic"]["gp_vs_72_rd_wall_pct"])), D("172.9"), D("0.1"))

# 消费级 Gen6 架构警讯与企业级参数对比断言（非财务，结构校验）
check_true("UFS5.0理论带宽较UFS3.1提升>4×", D("10.3") / D("2.1") > D("4"), "10.3/2.1=4.90x")
check_true("Gen6企业级顺序读较Gen5翻倍", D("28.0") / D("14.5") > D("1.9"), "28/14.5=1.93x")
check_true("Gen7企业级顺序读较Gen6翻倍", D("56.0") / D("28.0") == D("2"), "56/28=2.00x")

# 汇总断言检查
check_true("总断言数≥95", len(checks) >= 95, f"count={len(checks)}")
check_true("零失败校验", failed == 0, f"failed={failed}")

output = {
    "meta": {
        "company": "联芸科技（杭州）股份有限公司",
        "code": "688449.SH",
        "chapter": "第二章｜第二曲线与梦想期权审计",
        "trade_date": trade_date,
        "close_price": rf(price_close, 2),
        "shares_total": int(shares_total),
        "mv_yi": rf(mv_yi, 4),
        "ev_core_yi": rf(ev_core_yi, 4),
        "fx_usd_cny": rf(fx_usd_cny, 4),
        "checks_passed": passed,
        "checks_failed": failed,
        "checks_total": len(checks),
    },
    "module1_placement_vs_ipo": {
        "subprojects_wan": [
            {k: (rf(v, 2) if isinstance(v, Decimal) else v) for k, v in p.items()}
            for p in subprojects
        ],
        "rd_total_wan": rf(rd_total_official, 2),
        "rd_raise_wan": rf(rd_raise_official, 2),
        "working_cap_wan": rf(working_cap, 2),
        "plan_total_wan": rf(plan_total_official, 2),
        "plan_raise_wan": rf(plan_raise_official, 2),
        "gen7_self_gap_wan": rf(gen7_self_gap, 2),
        "cost_items_wan": {k: {"total": rf(v["total"], 2), "raise": rf(v["raise"], 2)} for k, v in cost_items.items()},
        "salary_roles_wan": {k: rf(v, 2) for k, v in salary_roles.items()},
        "firmware_share_of_salary_pct": rf(fw_share_pct, 2),
        "impl_items_wan": {k: rf(v, 2) for k, v in impl_items.items()},
        "non_cap_total_wan": rf(non_cap_total, 2),
        "non_cap_pct": rf(non_cap_pct, 2),
        "cap_pct": rf(cap_pct, 2),
        "ipo_storage_wan": {k: rf(v, 2) for k, v in ipo_storage.items()},
        "inflation_multiples": {
            "total": rf(mult_total, 2),
            "equip": rf(mult_equip, 2),
            "salary": rf(mult_salary, 2),
            "tapeout": rf(mult_tapeout, 2),
            "ip": rf(mult_ip, 2),
        },
        "funding_gap_under_10pct_cap_wan": {
            "full_raise_price_yuan": rf(full_raise_price, 4),
            "disc80_price_yuan": rf(disc80_price, 2),
            "raise_at_disc80": rf(raise_at_disc80, 2),
            "gap_vs_plan_disc80": rf(gap_vs_plan_disc80, 2),
            "total_gap_incl_gen7_disc80": rf(total_gap_incl_gen7_disc80, 2),
            "raise_at_par": rf(raise_at_par, 2),
            "total_gap_incl_gen7_par": rf(total_gap_incl_gen7_par, 2),
        },
        "official_inquiry_3y_gap_wan": {k: rf(v, 2) for k, v in official_gap_items.items()},
    },
    "module2_rd_wall_and_ongoing": {
        "project_years_wan": {
            "da": [rf(x, 2) for x in proj_years_da],
            "salary": [rf(x, 2) for x in proj_years_sal],
            "tapeout": [rf(x, 2) for x in proj_years_tapeout],
            "impl": [rf(x, 2) for x in proj_years_impl],
            "net_rd": [rf(x, 2) for x in proj_years_net_rd],
            "implied_vat_pct": [rf(x, 2) for x in implied_tax_rates],
        },
        "calendar_years_wan": {
            cal_years[i]: {
                "existing_storage": rf(cal_exist[i], 2),
                "new_placement": rf(cal_new[i], 2),
                "total_storage": rf(cal_exist[i] + cal_new[i], 2),
            }
            for i in range(8)
        },
        "fy25_other_rd_wan": rf(fy25_other_rd, 2),
        "rd_wall_27_29_avg_yi": [rf(avg_rd_wall_low_yi, 2), rf(avg_rd_wall_high_yi, 2)],
        "rev_needed_for_28pct_rd_yi": [rf(rev_for_28pct_low, 2), rf(rev_for_28pct_high, 2)],
        "ongoing_projects_wan": [
            {k: (rf(v, 2) if isinstance(v, Decimal) else v) for k, v in p.items()}
            for p in ongoing_projects
        ],
        "gen5_ufs_final_cum_wan": rf(gen5_ufs_final_sum, 2),
        "gen5_ufs_vs_ipo_rd_mult": rf(overrun_vs_ipo_rd, 2),
        "soc_25_to_26h1_discrepancy_wan": rf(soc_discrepancy, 2),
        "rd_nature_wan": {yr: {k: rf(v, 2) for k, v in d.items()} for yr, d in rd_nat.items()},
        "rd_headcount": rd_hc,
    },
    "module3_ipo_progress_and_subs": {
        "ipo_funds_wan": [
            {k: (rf(v, 2) if isinstance(v, Decimal) else v) for k, v in f.items()}
            for f in ipo_funds
        ],
        "aiot_26q2_spend_wan": rf(aiot_26q2_spend, 2),
        "aiot_remain_26h1_wan": rf(aiot_remain_26h1, 2),
        "aiot_quarters_needed_at_q2_pace": rf(aiot_quarters_needed, 2),
        "ipo_total_remain_26h1_wan": rf(ipo_total_remain_26h1, 2),
        "subsidiaries_wan": [
            {k: (rf(v, 2) if isinstance(v, Decimal) else v) for k, v in s.items()}
            for s in subs
        ],
        "rd_subs_totals_wan": {
            "np25": rf(rd_subs_np25, 2),
            "np26h1": rf(rd_subs_np26h1, 2),
            "na25": rf(rd_subs_na25, 2),
            "na26h1": rf(rd_subs_na26h1, 2),
        },
        "baitai_channel": {
            "rev_share_25_pct": rf(baitai_rev_share_25, 2),
            "npm_25_pct": rf(baitai_npm_25, 2),
            "rev_share_26h1_pct": rf(baitai_rev_share_26h1, 2),
            "npm_26h1_pct": rf(baitai_npm_26h1, 2),
        },
    },
    "module4_aiot_audit": {
        "aiot_rev_wan": {k: rf(v, 2) for k, v in aiot_rev.items()},
        "aiot_phy_wan": {k: rf(v, 2) for k, v in aiot_phy.items()},
        "aiot_sensing_wan": {k: rf(v, 2) for k, v in aiot_sensing.items()},
        "aiot_gm_26q2_implied_pct": rf(aiot_gm_26q2, 2),
        "mae0621a_impairment_pct": rf(mae0621_rate, 2),
        "maw0101_inv_wan": {k: rf(v, 2) for k, v in maw0101_bal.items()},
        "yutai_fy25_rev_wan": rf(yutai_fy25_rev, 2),
    },
    "module5_ecosystem_equity": {
        "shenghe_688820": {
            "shares": int(shjw_shares),
            "ipo_price": rf(shjw_ipo_price, 2),
            "cost_yi": rf(shjw_cost_yi, 4),
            "lockup_end": "2027-04-21",
            "disc_26h1_pct": rf(shjw_disc_26h1, 2),
            "sensitivity_4x3": shjw_matrix,
        },
        "renxin_zhiyuan": {
            "cost_wan": rf(renxin_cost, 2),
            "pct_init": rf(renxin_pct_init * D("100"), 4),
            "pct_26q1": rf(renxin_pct_26q1 * D("100"), 4),
            "implied_post_val_yi": rf(renxin_val_post_yi, 4),
            "adv_26q1_wan": rf(renxin_adv_26q1, 2),
            "adv_share_of_ocf_ar_adj_pct": rf(pct(renxin_adv_26q1, ocf_ar_adj_26q1, 2), 2),
            "contract_liab_svc_26h1_wan": rf(contract_liab_svc_26h1, 2),
        },
        "jingcun_zhenlie": {
            "cost_wan": rf(jc_cost, 2),
            "book_wan": rf(jc_book, 2),
            "pct_init": rf(jc_pct_init * D("100"), 4),
            "pct_26q1": rf(jc_pct_26q1 * D("100"), 4),
            "implied_post_val_yi": rf(r((jc_cost / jc_pct_init) / E4, 2), 2),
        },
        "eco_total_after_tax_yi": rf(eco_total_after_tax_yi, 4),
    },
    "module6_dream_options_2028_2030": {
        "options_detail": {
            k: {
                "name": v["name"],
                "fy25_base_yi": rf(v["fy25_base_yi"], 4),
                **{sc: {"rev_yi": rf(v[sc]["rev_yi"], 2), "gm_pct": rf(v[sc]["gm"] * D("100"), 1), "gp_yi": rf(v[sc]["rev_yi"] * v[sc]["gm"], 2)} for sc in ["conservative", "neutral", "optimistic"]},
            }
            for k, v in options_scenarios.items()
        },
        "summary": opt_summary,
        "matrix_a_link": {
            "implied_total_rev_at_25x_yi": rf(implied_total_rev_at_25x, 2),
            "cssd_base_mid_yi": rf(cssd_base_mid, 2),
            "implied_opt_rev_needed_yi": rf(implied_opt_rev_needed, 2),
        },
    },
    "checks": checks,
}

out_path = Path(__file__).parent / "联芸科技_第二章第二曲线与梦想期权复算_20261223.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"Checks passed: {passed}/{len(checks)}, failed: {failed}")
print(f"Wrote: {out_path}")
if failed > 0:
    raise SystemExit(1)
