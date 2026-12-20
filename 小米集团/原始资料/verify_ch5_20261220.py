"""小米 整车交付与创新业务分部。Python 3 + PyMuPDF，金额按人民币千元核验。"""
import csv
import json
import re
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
checks, data, refs, group, metrics = [], {}, {}, {}, {}


def check(condition, label):
    if not condition:
        raise ValueError(label)
    checks.append(label)


def read(date, page):
    with pymupdf.open(next(ROOT.glob(f"{date}_*业绩公告.pdf"))) as doc:
        return " ".join(doc[page-1].get_text().split())


def fmt(x, digits=2):
    return str(D(x).quantize(D(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def yi(n):
    return D(n) / 100000


# 从期间表头定位列次。以较晚公告的可比列交叉核对，收入、成本绝对值、毛利。
ends = {"12月31日止年度": "", "3月31日止三個月": "Q1", "6月30日止三個月": "Q2",
        "9月30日止三個月": "Q3", "6月30日止六個月": "H1", "9月30日止九個月": "M9"}
tables = [
    (20250318, [44], "2024 2023"),
    (20260324, [49], "2025 2024"),
    (20250527, [38], "2025Q1 2024Q1"),
    (20250819, [39], "2025Q2 2024Q2 2025H1 2024H1"),
    (20251118, [39, 40], "2025Q3 2024Q3 2025M9 2024M9"),
    (20260526, [36], "2026Q1 2025Q1"),
    (20260818, [36], "2026Q2 2025Q2 2026H1 2025H1"),
    (20261124, [38, 39], "2026Q3 2025Q3 2026M9 2025M9"),
]
for date, pages, expected in tables:
    seen = []
    for page in pages:
        parts = re.split(r"截至(\d{4}年\d+月\d+日止(?:年度|[三六九]個月))", read(date, page))
        for header, block in zip(parts[1::2], parts[2::2]):
            if "分部收入" not in block:
                continue
            key = header[:4] + ends[header[5:]]
            seen.append(key)
            head = block.split("分部收入")[0].replace(" ", "")
            check("智能手機IoT與生活消費產品互聯網服務" in head and "人民幣千元" in head,
                  f"{date} p{page} {key} 列序与单位")
            match = re.search(r"分部收入 (.*?) 銷售成本 (.*?) 毛利\S* ([\d,() ]+)", block)
            rows = [[int(v.replace(",", "")) for v in re.findall(r"[\d,]+", line)]
                    for line in match.groups()]
            if key == '2023':
                continue
            check("汽車" in head and all(len(row) == 7 for row in rows), key + " 创新业务列")
            triple = tuple(row[-2] for row in rows)
            check(all(row[-3] + row[-2] == row[-1] for row in rows), key + " 两分部合计")
            group[key] = tuple(row[-1] for row in rows)
            check(group[key][0] - group[key][1] == group[key][2], key + ' 集团毛利')
            check(triple[0] - triple[1] == triple[2], f"{date} {key} 分部收入减销售成本")
            if key in data:
                check(data[key] == triple, key + " 跨公告一致")
            data[key] = triple
            refs[key] = f"{date} p{page}"
    check(seen == expected.split(), f"{date} 报表期间")


def combine(a, b, sign=1):
    return tuple(x + sign*y for x, y in zip(data[a], data[b]))


for year in ("2024", "2025", "2026"):
    check(combine(year+"Q1", year+"Q2") == data[year+"H1"], year+" 半年加总")
    check(combine(year+"H1", year+"Q3") == data[year+"M9"], year+" 前三季加总")

for y in ("2024", "2025"):
    data[y+"Q4"] = combine(y, y+"M9", -1)
    refs[y+"Q4"] = refs[y] + " − " + refs[y+"M9"]

# 日期、业务摘要页、交付与ASP页、开支页、交付辆数、汽车收入、其他收入、ASP元、开支、披露经营损益。
# 整亿元数字仅作为约数，2024 年不拿经调整净亏损填经营损益。
inputs = {
    "2024Q2": (20240821, 8, 13, 16, 27307, 62, 2, 228644, 29, None),
    "2024Q3": (20241118, 6, 11, 14, 39790, 95, 2, 238650, 33, None),
    "2024Q4": (20250318, 7, 19, 22, 69697, 163, 3, 234322, 44, None),
    "2024":   (20250318, 7, 12, 15, 136854, 321, 7, 234479, 132, None),
    "2025Q1": (20250527, 6, 11, 14, 75869, 181, 5, 238301, 48, -5),
    "2025Q2": (20250819, 6, 11, 15, 81302, 206, 6, 253662, 59, -3),
    "2025Q3": (20251118, 6, 11, 15, 108796, 283, 7, 260053, 67, 7),
    "2025Q4": (20260324, 8, 21, 25, 145115, 363, 10, 249846, 74, 11),
    "2025":   (20260324, 7, 13, 16, 411082, 1033, 28, 251171, 248, 9),
    "2026Q1": (20260526, 6, 10, 14, 80856, 190, 9, 235116, 71, -31),
    "2026Q2": (20260818, 6, 18, 14, 104199, 239, 10, 229312, 74, -26),
    "2026Q3": (20261124, 6, 10, 14, 100975, 227, 12, None, 80, -34),
}
obs = {}
for k, (date, intro, detail, exp, n, car, other, asp, op, result) in inputs.items():
    a, b, c = [read(date, p).replace(" ", "") for p in (intro, detail, exp)]
    check(re.search(fr"汽車收入為?人民幣{car:,}億元，其他相關業務收入為?人民幣{other}億元", a), k+" 整车与其他")
    check(f"{n:,}輛" in a+b, k+" 交付")
    if asp:
        check(f"每輛人民幣{asp:,}元" in b and abs(D(asp*n)/10**8-car) < D(".5"), k+" ASP与收入")
    check(re.search(fr"分部經營開支.{{0,83}}?人民幣{op}億元", c), k+" 分部开支")
    if result is not None:
        label = "收益" if result > 0 else "虧損"
        check(re.search(fr"經營{label}\d*為人民幣{abs(result)}億元", a), k+" 经营损益")
    obs[k] = (n, car, other, asp, op, result, f"{date} p{intro}/{detail}/{exp}")

check("已交付67,157輛" in read(20241118, 2).replace(" ", ""), "2024前三季交付")
early = 67157 - obs["2024Q2"][0] - obs["2024Q3"][0]
check(early == 60 and 67157 + obs["2024Q4"][0] == obs["2024"][0], "2024年60辆差额")
check("18.4百萬元" in read(20250527, 11), "2024Q1整车收入比较数")
check(sum(obs["2025Q"+str(i)][0] for i in range(1,5)) == obs["2025"][0], "2025全年交付")

with pymupdf.open(next(ROOT.glob("20260923_*英文版.pdf"))) as doc:
    half = ["".join(doc[i-1].get_text().split()) for i in (15, 21, 25)]
for y,n,car,other,asp,op,result in [
        ("2025",157171,387,11,246247,107,None), ("2026",185055,429,19,231848,145,-57)]:
    check(all(v in half[1] for v in (f"{n:,}units", f"RMB{asp:,}perunit",
          f"RMB{car/10}billion",f"RMB{other/10}billion")), y+" 中报交付、均价与收入")
    check(f"RMB{op/10}billion" in half[2], y+" 中报开支")
    check(n == obs[y+"Q1"][0]+obs[y+"Q2"][0], y+" 半年交付合计")
    check(abs(n*asp/1e8-car) < .5, y+" 半年ASP")
    obs[y+"H1"] = (n,car,other,asp,op,result,"20260923 EN p15/21/25")
    q = obs[y+"Q3"]
    obs[y+"M9"] = (n+q[0],car+q[1],other+q[2],None,op+q[4],None,"H1 + Q3")
check("lossfromoperations9" in half[0] and "RMB5.7billion" in half[0], "2026半年经营亏损")

capex = {}
for date,page,periods in [
    (20240821,31,"2024Q2 2024Q1"), (20241118,30,"2024Q3 2024Q2"),
    (20250318,36,"2024Q4 2024Q3 2024"), (20250527,30,"2025Q1 2024Q4"),
    (20250819,30,"2025Q2 2025Q1"), (20251118,30,"2025Q3 2025Q2"),
    (20260324,41,"2025Q4 2025Q3 2025 2024"), (20260526,28,"2026Q1 2025Q4"),
    (20260818,28,"2026Q2 2026Q1"), (20261124,29,"2026Q3 2026Q2")]:
    page_text = read(date,page)
    match = re.search(r"資本開支 手機×AIoT ([\d., ]+) \S*創新業務 ([\d., ]+) 總計 ([\d., ]+)",page_text)
    check(match and "人民幣百萬元" in page_text, f"{date} 资本开支表及单位")
    cols = [[D(x.replace(",",""))/100 for x in line.split()] for line in match.groups()]
    check(all(len(x)==len(periods.split()) for x in cols), f"{date} 开支列数")
    for k,(mobile,ev,total) in zip(periods.split(),zip(*cols)):
        check(mobile+ev==total and capex.get(k,ev)==ev, k+" 资本开支合计与比较数")
        capex[k] = ev
for y in ("2024","2025","2026"):
    capex[y+"H1"] = capex[y+"Q1"] + capex[y+"Q2"]
    capex[y+"M9"] = capex[y+"H1"] + capex[y+"Q3"]
    if y in capex:
        check(capex[y+"M9"]+capex[y+"Q4"]==capex[y], y+" 资本开支季度加总")

rows = {}
for k in sorted(obs, key=lambda x:(x[:4],["Q1","Q2","H1","Q3","M9","Q4",""].index(x[4:]))):
    n,car,other,asp,op,result,source = obs[k]
    rev,cost,gp = map(yi,data[k])
    bound = 2 if k.endswith("M9") else 1
    check(abs(rev-car-other) <= bound, k+" 分项取整差")
    if result is not None:
        check(abs(gp-op-result) <= 1, k+" 经营损益取整差")
    rows[k] = {
        "期间":k, "交付辆数":n, "整车收入约亿元":car, "每辆确认收入约万元":fmt(D(car)*10000/n,4),
        "公告ASP元":asp, "其他相关收入约亿元":other, "分部收入亿元":rev, "分部成本亿元":cost,
        "分部毛利亿元":gp, "分部毛利率pct":fmt(100*gp/rev,4), "分部开支约亿元":op,
        "毛利减开支估算亿元":fmt(gp-op), "披露经营损益约亿元":result, "毛利覆盖开支pct":fmt(100*gp/op),
        "分部资本开支亿元":capex[k], "分部表来源":refs[k], "经营指标来源":source}
    print(k,n,car,fmt(D(car)*10000/n),rev,gp,fmt(100*gp/rev),op,fmt(gp-op),result)

def bridge(old,new):
    a,b = obs[old],obs[new]
    r0,_,g0 = map(yi,data[old])
    r1,_,g1 = map(yi,data[new])
    volume = D(b[0]-a[0])*a[1]/a[0]
    price = b[1]-a[1]-volume
    scale = (r1-r0)*g0/r0
    margin = r1*(g1/r1-g0/r0)
    expense = b[4]-a[4]
    delta = g1-g0-expense
    check(abs(scale+margin-expense-delta)<D("1e-20"), old+"→"+new+" 损益拆分")
    return dict(交付增量=b[0]-a[0],交付增幅pct=fmt(100*D(b[0]-a[0])/a[0]),
                每辆收入增幅pct=fmt(100*(D(b[1])*a[0]/a[1]/b[0]-1)),
                整车收入变化=b[1]-a[1],数量影响=fmt(volume),每辆收入影响=fmt(price),
                分部收入变化=fmt(r1-r0),毛利率变化百分点=fmt((g1/r1-g0/r0)*100),
                收入变化对毛利影响=fmt(scale),毛利率变化对毛利影响=fmt(margin),
                毛利变化=fmt(g1-g0),开支变化约=expense,经营损益变化约=fmt(delta),
                新增毛利覆盖新增开支pct=fmt(100*(g1-g0)/expense) if g1>g0 and expense>0 else None)

for start,end in [("2024","2025"),("2025M9","2026M9"),("2025H1","2026H1"),
                  ("2025Q3","2026Q3"),("2025Q4","2026Q1"),("2026Q1","2026Q2"),
                  ("2026Q2","2026Q3"),("2026Q1","2026Q3"),("2025Q2","2025Q3")]:
    metrics[start+"→"+end] = bridge(start,end)
    print(start,end,*metrics[start+"→"+end].values())

# 仅固定分部开支、其他收入与平均每辆收入，避免将分部毛利分摊至每辆车。
n,car,other,_,op,_,_ = obs["2026Q3"]
r,_,g = map(yi,data["2026Q3"])
m = g/r
test_rev = D(150000)*car/n+other
sensitivity = dict(分部收入不变所需毛利率pct=fmt(100*op/r),毛利率不变所需收入=fmt(op/m),
                   维持上年同季毛利率及本季收入的经营损益=fmt(r*D(data["2025Q3"][2])/data["2025Q3"][0]-op),
                   恢复上年同季收入及毛利率后的经营损益=fmt(yi(data["2025Q3"][2])-op),
                   假设交付辆数=150000,分部收入约=fmt(test_rev),毛利率不变时经营损益约=fmt(test_rev*m-op),
                   所需毛利率pct=fmt(100*op/test_rev))
print(sensitivity)
with (ROOT/"小米集团_汽车交付与创新业务_20261220.csv").open("w",encoding="utf-8-sig",newline="") as f:
    writer = csv.DictWriter(f, fieldnames=next(iter(rows.values())).keys())
    writer.writeheader()
    writer.writerows(rows.values())
out = {"说明":"人民币亿元，ASP为元。整车收入与开支使用公告约数，M9为半年加三季度。正数为收益或增加。表内每辆确认收入按整车收入除交付量。每辆收入影响含产品组合等，分部毛利变化先固定上期毛利率。网页证据另见正文。",
       "2024交付差额_辆":early,"分期":rows,"变动拆分":metrics,"三季度条件测算":sensitivity,
       "核查数":len(checks),"核查":checks}
(ROOT/"小米集团_第五章复算_20261220.json").write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str)+"\n",encoding="utf-8")
print(len(rows),"periods,",len(checks),"checks passed")
