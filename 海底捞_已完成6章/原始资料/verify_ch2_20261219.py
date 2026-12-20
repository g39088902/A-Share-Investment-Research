"""海底捞第二章。python verify_ch2_20261219.py，依赖 PyMuPDF。
手录输入以印刷页定点核验，金额默认人民币千元。情景参数仅检验临界值。
"""
from decimal import Decimal as D, getcontext
from pathlib import Path
import hashlib
import json
import re
import pymupdf

getcontext().prec = 28
root = Path(__file__).resolve().parent
checks, sources, result = {}, {}, {}


def check(name, value, target):
    if value != target:
        raise ValueError(f"{name}: {value} != {target}")
    checks[name] = value


def pct(x, base):
    return D(x) * 100 / base


def verify(prefix, pages, offset=0, hkex_id=None):
    """默认 PDF 的第 2 页为印刷第 1 页。offset=-1 用于无封面公告。"""
    file, = root.glob(prefix + "*.pdf")
    meta = {"sha256": hashlib.sha256(file.read_bytes()).hexdigest(), "bytes": file.stat().st_size}
    if hkex_id:
        meta["url"] = f"https://www1.hkexnews.hk/listedco/listconews/sehk/2026/{hkex_id[4:8]}/{hkex_id}_c.pdf"
    with pymupdf.open(file) as doc:
        meta["pages"] = len(doc)
        meta["characters"] = sum(len(p.get_text()) for p in doc)
        meta["printed_pages"] = pages
        for pg, values in pages.items():
            text = re.sub(r"\s+", "", doc[pg + offset].get_text())
            for value in values:
                key = f"{file.stem} p{pg} {value}"
                token = f"{value:,}" if isinstance(value, int) else value
                check(key, token in text, True)
    sources[file.name] = meta


# 各行统一按前期、当期。费用与收入对照披露原件，不把年度合并项拆成平台费。
rev = {"自营": [18580166, 17836692], "外卖": [927620, 2051445],
       "其他餐厅": [596548, 1271364], "食材": [463724, 902201],
       "加盟": [90849, 254278], "其他": [44387, 20926]}
expense = {"业务发展": [191023, 198930], "外卖及其他平台": [155598, 585351],
           "仓储": [197914, 217453], "维护": [156839, 173766], "咨询": [153606, 141156],
           "银行": [70922, 69430], "其他行政": [160978, 123977]}
total, costs, core = [20703294, 22336906], [1086880, 1510063], [2408104, 2513490]
verify("20260922", {
    11: ["183家", "21個"], 14: ["外賣自建站"], 15: ["月度動態考核"], 16: ["審慎"],
    17: sum(rev.values(), total), 21: [17804260, 18570709], 22: ["0.8%"], 25: core,
    55: [43168, 184134], 56: [78990, 262035], 60: [19108056, 19176714],
    63: sum(expense.values(), costs) + ["流量獲取", "配送費"],
    69: [112149, 93027, 496232, 324264, 273764, 202457, 30537, 12760],
    70: [16826, 97198, 35498, 2762], 78: [89350, 47124, 136474, 57588, "轉讓租賃"]})
verify("20260424_2025年年", {
    17: ["207家", "45家", "79家"], 19: ["1,200個"], 23: [37543043, 40397616, 2657550,
    1520586, 1155098, 270420, 16706], 28: ["3.7%"], 202: ["特許權使用費", "管理服務"],
    205: [754231], 248: [149978, 136474], 249: [147774, 98948, 100609, 146113, 493120,
    347007, 23735, 122893, 99158], 281: ["西安焰請", "63.5"]})
verify("20250922", {62: [346621, 1086880]})
verify("20250424", {18: ["13家", "加盟餐廳3家"], 19: ["74家", "11個"]})
verify("20250825_2025年中期业", {3: ["126家", "70家", "41家", "加盟餐廳3家"]}, -1)
verify("20260825_2026年中期业", {3: ["99家", "14家", "轉加盟6家"]}, -1)
verify("20261120", {37: ["紅石榴"], 57: ["10%"], 70: ["2百萬元至人民幣15百萬元"]}, 1)
verify("20200423", {307: [204082], 309: [92602], 310: [9644]})
verify("20210426", {291: [30219]})
verify("20220426", {306: [62383]})
verify("20260824_绿茶", {2: [116166, 87540], 7: [650511, 524186], 23: ["平台服務費"]}, -1, "2026082401276")
verify("20261012_九", {2: ["5.1%", "-26.8%", "-11.4%"]}, -1, "2026101200770")
verify("20261103_百", {7: ["18.6%", "16.3%"], 8: ["15.3%", "11.0%"]}, 0, "2026110302190")

for i, period in enumerate(("25H1", "26H1")):
    check(period + "收入", sum(x[i] for x in rev.values()), total[i])
    check(period + "费用", sum(x[i] for x in expense.values()), costs[i])
    check(period + "餐厅", rev["自营"][i] + rev["其他餐厅"][i], [19176714, 19108056][i])
check("25H1旧分类", sum(x[0] for x in list(expense.values())[:2]), 346621)
dr = {k: b-a for k, (a, b) in rev.items()}
de = {k: b-a for k, (a, b) in expense.items()}
dp = de["外卖及其他平台"]
check("平台增量", dp, 429753)
check("其余六项", sum(de.values())-dp, -6570)
check("25H2合并项", 754231-346621, 407610)
platform = expense["外卖及其他平台"]
take = rev["外卖"]
hurdle = D(core[0])/total[0]
result["bridge"] = dict(revenue=rev, expense=expense, delta_rev=dr, delta_cost=de,
    growth_share_pct=pct(dr["外卖"]+dr["其他餐厅"], sum(dr.values())),
    core_margin_pct=[pct(k, v) for k, v in zip(core, total)],
    incremental_core_pct=pct(core[1]-core[0], sum(dr.values())),
    shortfall=sum(dr.values())*hurdle-(core[1]-core[0]),
    other_expense_delta_pct=pct(sum(de.values()), dr["外卖"]),
    platform_delta_pct=pct(dp, dr["外卖"]), platform_overall_pct=[pct(p, t) for p,t in zip(platform,take)],
    tea_pct=[pct(87540,524186),pct(116166,650511),pct(116166-87540,650511-524186)],
    max_nonplatform_pct=100-100*hurdle-pct(dp, dr["外卖"]),
    split={a: dict(platform_pct=pct(dp*D(a),dr["外卖"]), other_platform=dp*(1-D(a)))
           for a in ("0.6","0.8","1")})
# 情景：收入已扣折扣与销售税。变量含食材包装及计件人工，不再另扣平台配送。
ue = []
for price in (20, 25, 30):
    for fee in (20, 28, 38):
        contribution = D(price)*(100-45-10-fee)/100
        unit = contribution-D(1500)/400
        ue.append(dict(price=price, platform_pct=fee, contribution=contribution,
                       daily_breakeven=1500/contribution, at400=unit, margin_pct=pct(unit,price),
                       solo_orders_10k=D(take[1])*D(".81")/price/10))
        check(f"UE {price}/{fee}", unit*400+1500, contribution*400)
result["UE"] = ue
result["solo_scenario"] = dict(sales=D(take[1])*D(".81"), profit_3pct=D(take[1])*D(".03"),
    platform_at_400_to_match_pct=45-100*hurdle-pct(D(1500)/400,25))
result["ingredients"] = {m: D(m)*dr["食材"] for m in ["0","0.05","0.10"]}

brand = []
for period, sales, start, end, days in [
    ("25H1",596548,74,126,181), ("25H2",1520586-596548,126,207,184), ("26H1",1271364,207,183,181)]:
    avg = D(start+end)/2
    brand.append(dict(period=period, sales=sales, avg=avg, daily=sales/avg/days))
d0,d1,d2 = [b["daily"] for b in brand]
check("其他餐厅半年", brand[0]["sales"]+brand[1]["sales"],1520586)
check("优鼎优商誉",30219+62383,92602)
result["brand"] = dict(series=brand, store_yoy=pct(183-126,126), daily_yoy=pct(d2-d0,d0),
    daily_half=pct(d2-d1,d1), offset_mix_pct=pct(d2-d0,d2), flat_daily_stores=1271364/d0/181,
    volume=596548*D(".95"), residual=dr["其他餐厅"]-596548*D(".95"),
    yanqing_share=pct(70,126), stores_per_month_to100=D(100-14)/13, incremental_capex_wan=(100-14)*1500)
# 业绩会及媒体样本仅用于构造压力测试。单位万元，360 天。
models = {}
for turn in ("3.5","3.9","4.7"):
    sales = 100*D(turn)*3*110*360/10000
    models[turn] = dict(sales=sales, required_pct=pct(500,sales), payback_10pct=15000/sales)
result["dapaidang"] = models
result["sushi_daily_customers"] = {str(cap): D(cap)*10000/3/360/85/D(".10") for cap in (300,600,900)}

check("FY24出售净值",122893-99158,23735)
check("FY25出售净值",147774+98948-100609,146113)
check("FY25出售收益",493120-146113,347007)
flow = []
for period, start, new, moved, end, income, gain, cash in [
    ("FY24",0,3,10,13,16706,99158,122893),
    ("25H1",13,3,25,41,90849,184134,262035),
    ("25H2",41,18,20,79,270420-90849,347007-184134,493120-262035),
    ("26H1",79,14,6,99,254278,43168,78990)]:
    check(period+"加盟",start+new+moved,end)
    flow.append(dict(period=period,new=new,moved=moved,end=end,income=income,gain=gain,cash=cash,
                     per_average_store_wan=D(income)/5/(start+end)))
check("FY25转入",flow[1]["moved"]+flow[2]["moved"],45)
check("FY25新开",flow[1]["new"]+flow[2]["new"],21)
result["franchise"] = dict(series=flow, cash_per_store_wan=[D(493120)/450,D(78990)/60],
    income_per_avg_store_yoy=pct(flow[-1]["per_average_store_wan"],flow[1]["per_average_store_wan"])-100,
    post_sale_net_proxy=78990-43168, gain_decline_pct=pct(43168,184134)-100,
    pace_to200_300=[D(k-99)/3 for k in (200,300)])
pool = {}
for period, opening, added, back, ending, balance in [
    ("FY25",149978,496232-324264+97198,112149-93027+16826,136474,246722),
    ("26H1",136474,30537-12760+2762,273764-202457+35498,0,50208)]:
    residual = opening+added-back-ending
    check(period+"持售流出",residual,balance)
    pool[period] = dict(opening=opening, added=added, back=back, ending=ending, residual=residual,
                        back_pct=pct(back,opening+added))
result["held_for_sale"] = pool
rates = {}
for period, old, new, f0, f1, growth in [
    ("FY25",40397616,37543043,16706,270420,"-0.037"),
    ("26H1",18580166,17836692,90849,254278,"0.008"),
    ("26H1_pre_points",18570709,17804260,90849,254278,"0.008")]:
    factor = 1+D(growth)
    r = (f1-factor*f0)/(factor*old-new)
    check(period+"系统销售",round((new+f1/r)/(old+f0/r),10),factor)
    rates[period] = dict(combined_pct=r*100, conditional_system_franchise=f1/r)
result["rate_hypothesis"] = rates
# 万元，税后无杠杆现金差额。转让时现金减假定处置税，终值差为零。
cash0 = (D(493120)-D(".25")*347007)/450
npv = []
for years in (5,8,10):
    for rate in ("0.08","0.10","0.12"):
        annuity = (1-(1+D(rate))**(-years))/D(rate)
        gap = cash0/annuity
        check(f"出售临界 {years}/{rate}",round(cash0-gap*annuity,10),0)
        npv.append(dict(years=years,rate=rate,PVAF=annuity,cash0=cash0,break_even_gap=gap,
                        value_at_gap={str(x): cash0-x*annuity for x in (100,150,200,250)}))
result["sell_vs_keep_wan"] = npv
result["buyer_wan"] = {str(cap):{str(m):D(cap)*100/3000/m for m in (5,8,10)}
                       for cap in (1200,1500,1800)}
result["scenarios"] = dict(annual_supply_wan={str(bp):D(3000)*bp/10000 for bp in (0,50,100)},
    lost_annual_cash_example=300-150, capex_for_86_wan=86*1500,
    delivery_profit_sensitivity={str(m):D(take[1])*m/100 for m in (0,3,6)},
    combined_margin_sensitivity={str(m):D(take[1]+rev["其他餐厅"][1])*m/100 for m in (1,5,10)})
# 下列数字仅为二手报道口径，不属于 PDF 核验值。品牌归类与合并范围一致才可以相减。
result["secondary"] = dict(
    source="https://www.foodinc.com.cn/2026/08/26/%E4%BB%8A%E5%A4%A9%EF%BC%8C%E6%B5%B7%E5%BA%95%E6%8D%9E%E9%AB%98%E5%B1%82%E8%AF%B4%EF%BC%9A%E7%BA%A2%E7%9F%B3%E6%A6%B4%E8%AE%A1%E5%88%92%E5%BA%97%E6%95%B0%E5%87%8F%E8%87%B3183/",
    rounded_venture=[350000,810000], share_pct=pct(810000,1271364),
    delta_share_pct=pct(460000,674816), residual=[596548-350000,1271364-810000],
    daily_proxy=[D(350000)/100/181,D(810000)/195/181],
    daily_growth_pct=pct(810000*100,350000*195)-100,
    required_monthly_pct=pct(500,500*12), required_halfyear_pct=pct(500,500*2))
check("创业品牌假设下分拆",460000+461364-246548,dr["其他餐厅"])
result["tests"] = dict(
    h2_25_delivery=2657550-927620, h2_25_combined_pct=pct(407610,2657550-927620),
    delivery_growth_h2_pct=pct(2051445,2657550-927620)-100,
    h2_26_for_double=2657550*2-2051445, growth_needed_pct=pct(2657550*2-2051445,2657550-927620)-100,
    platform_volume=dr["外卖"]*D(platform[0])/take[0],
    platform_mix=dp-dr["外卖"]*D(platform[0])/take[0],
    annual_royalty_proxy_wan=3000*rates["26H1"]["combined_pct"]/100,
    cash_before_fees_pct=rates["26H1"]["combined_pct"]+10,
    net_liability_if_aligned=50208-78990+43168, h1_margin_trigger=pct(105386,1798641))
check("平台增量重构",result["tests"]["platform_volume"]+result["tests"]["platform_mix"],dp)
out = dict(as_of="2026-12-19", units="人民币千元；单笔元；门店投资与现金流万元；pct 为百分数",
           sources=sources, results=result, passed=len(checks), failed=0, checks=checks)
(root/"海底捞_第二章商业化审计_20261219.json").write_text(
    json.dumps(out,ensure_ascii=False,indent=2,default=str)+"\n",encoding="utf-8")
print(f"{len(checks)} checks passed")
