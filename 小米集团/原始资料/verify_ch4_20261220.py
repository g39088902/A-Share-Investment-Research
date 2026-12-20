"""小米 互联网服务、月活与毛利。Python 3 + PyMuPDF，金额按人民币千元核验。"""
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
            triple = tuple(row[2] for row in rows)
            group[key] = tuple(row[-1] for row in rows)
            check(group[key][0] - group[key][1] == group[key][2], key + ' 集团毛利')
            check(triple[0] - triple[1] == triple[2], f"{date} {key} 互联网收入减销售成本")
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

# 日期、月活与业务摘要的 PDF 页序。全年公告中的月活是 12 月观察点。
sources = {
    "2023Q1": (20230524, 5, 5), "2023Q2": (20230829, 7, 7),
    "2023Q3": (20231120, 8, 8), "2023": (20240319, 6, 7),
    "2024Q1": (20240523, 4, 5), "2024Q2": (20240821, 7, 8),
    "2024Q3": (20241118, 6, 6), "2024": (20250318, 7, 7),
    "2025Q1": (20250527, 5, 6), "2025Q2": (20250819, 5, 6),
    "2025Q3": (20251118, 6, 6), "2025": (20260324, 7, 7),
    "2026Q1": (20260526, 5, 5), "2026Q2": (20260818, 5, 5),
    "2026Q3": (20261124, 5, 6),
}
points, ads, shares, notes = {}, {}, {}, {}
for key, (date, first, last) in sources.items():
    s = "".join(read(date, p).replace(" ", "") for p in range(first, last+1))
    month = 12 if len(key) == 4 else int(key[-1])*3
    label = "MIUI" if key.startswith("2023Q") else ""
    if not label:
        check("包括智能手機和平板產品" in read(date, 2).replace(" ", ""), key+" 终端范围")
    a = re.search(key[:4]+f"年{month}月，(?:我們的?)?全球"+label+r"月活躍用戶數(?:達到|為)([\d.]+)百萬", s)
    b = re.search("中國大陸"+label+r"月活躍用戶數[^。]*?([\d.]+)百萬", s)
    check(a and b and D(a[1]) > D(b[1]), key+" 月份、全球及内地月活")
    points[key] = (D(a[1]), D(b[1]))
    notes[key] = f"{date} p{first}" + (f"-{last}" if last != first else "")
    if label:
        continue
    ad = re.search(r"廣告業務[^。]*?收入[^。]*?人民幣(\d+)億元", s)
    check(ad and D(ad[1]) < yi(data[key][0]), key+" 广告约数低于总收入")
    ads[key] = D(ad[1])
    if key == "2025Q1":
        continue
    share = re.search(r"境外互聯網(?:服務)?收入(?:為人民幣[0-9]+億元，)?在整體互聯網(?:服務)?收入中(?:的)?佔比(?:為|達到)([\d.]+)%", s)
    overseas = re.search(r"境外互聯網服務收入[^。]*?人民幣(\d+)億元", s)
    shares[key] = D(share[1])
    check(abs(yi(data[key][0])*shares[key]/100 - D(overseas[1])) <= D(".5")+yi(data[key][0])*D(".0005"),
          key+" 境外占比与披露金额取整相容")
    if key == "2026Q1":
        change = re.search(r"佔比為[\d.]+%，同比提升([\d.]+)個百分點", s)
        shares["2025Q1"] = shares[key] - D(change[1])
        notes["2025Q1"] += " 占比反推自20260526 p5"
        check(fmt(yi(data["2025Q1"][0])*(100-shares["2025Q1"])/100, 0) == "64"
              and "中國大陸地區互聯網服務收入創歷史新高至人民幣64億元" in read(20250527, 6).replace(" ", ""),
              "2025Q1 境外占比反推与内地收入约数")

for key in sorted(data):
    year, suffix = key[:4], key[4:]
    ks = [year+"Q"+str(j) for j in (1, 2, 3)]
    if not suffix:
        ks.append(key)
    elif suffix.startswith("Q"):
        ks = [key]
    elif suffix == "H1":
        ks = ks[:2]
    rev, cost, gp = map(yi, data[key])
    if key not in ads:
        ads[key] = sum(ads[k] for k in ks)
        shares[key] = sum(shares[k]*yi(data[k][0]) for k in ks)/rev
    users, mainland = [sum(v)/len(ks) for v in zip(*(points[k] for k in ks))]
    overseas = rev*shares[key]/100
    metrics[key] = dict(
        期间=key, 月数=3*len(ks), 全球月活均值百万=users, 内地月活均值百万=mainland,
        末月全球百万=points[ks[-1]][0], 收入亿元=rev, 广告约亿元=ads[key],
        非广告约亿元=rev-ads[key], 境外占比约pct=shares[key], 境外约亿元=overseas,
        成本亿元=cost, 毛利亿元=gp, 毛利率pct=100*gp/rev, 期内每月活元=100*rev/users,
        月均每月活元=100*rev/users/(3*len(ks)), 每月活广告约元=100*ads[key]/users,
        每月活毛利元=100*gp/users, 境外每月活约元=100*overseas/(users-mainland),
        内地每月活约元=100*(rev-overseas)/mainland, 集团收入占比pct=100*rev/yi(group[key][0]),
        集团毛利占比pct=100*gp/yi(group[key][2]), 财务出处=refs[key],
        月活及业务出处=" + ".join(notes[k] for k in ks),
        广告口径="各季约数相加" if suffix in ("M9", "H1") else "公告约数",
        境外占比口径="收入加权" if suffix in ("M9", "H1") else "同比反推" if key=="2025Q1" else "公告",
        月活口径="前三季MIUI，12月手机及平板" if key=="2023" else "手机及平板")
    check(0 < overseas < rev and 0 < ads[key] < rev, key+" 两种收入分类分别在界内")


# 先变用户，再变每月活收入。另算相反顺序、只取末月和按地区分别计算的结果。
bridges = {}
for key in ("2024", "2025", "2025M9", "2026M9", "2026H1", "2026Q1", "2026Q2", "2026Q3"):
    old = str(int(key[:4])-1)+key[4:]
    a, b = metrics[old], metrics[key]
    r, t = a["收入亿元"], b["收入亿元"]
    u, v = a["全球月活均值百万"], b["全球月活均值百万"]
    g, h = a["毛利亿元"], b["毛利亿元"]
    volume, unit = (v-u)*r/u, v*(t/v-r/u)
    rev, margin = (t-r)*g/r, t*(h/t-g/r)
    check(abs(volume+unit-(t-r)) < D("1e-20"), key+" 收入拆分")
    check(abs(rev+margin-(h-g)) < D("1e-20"), key+" 毛利拆分")
    cn, cn2 = a["内地月活均值百万"], b["内地月活均值百万"]
    area_volume = ((cn2-cn)*a["内地每月活约元"] + (v-u-cn2+cn)*a["境外每月活约元"])/100
    area_unit = (cn2*(b["内地每月活约元"]-a["内地每月活约元"])
                 + (v-cn2)*(b["境外每月活约元"]-a["境外每月活约元"]))/100
    check(abs(area_volume+area_unit-(t-r)) < D("1e-20"), key+" 地区拆分")
    out = dict(基期=old, 收入变动=t-r, 收入同比pct=100*(t/r-1), 毛利变动=h-g,
               毛利同比pct=100*(h/g-1), 成本变动=t-r-h+g, 毛利率变化百分点=100*(h/t-g/r),
               用户同比pct=100*(v/u-1), 每月活收入同比pct=100*(t*u/r/v-1),
               仅取末月时每月活收入同比pct=100*(t*a["末月全球百万"]/r/b["末月全球百万"]-1),
               用户贡献=volume, 每月活收入贡献=unit, 倒序用户贡献=(v-u)*t/v,
               地区内用户增长贡献合计=area_volume, 地区内每月活收入贡献合计=area_unit,
               收入变化对应毛利=rev, 毛利率变化对应毛利=margin, 广告近似增量=ads[key]-ads[old],
               非广告近似增量=t-r-ads[key]+ads[old], 境外近似增量=b["境外约亿元"]-a["境外约亿元"],
               维持基期毛利所需毛利率pct=100*g/t, 维持基期毛利所需收入=g*t/h)
    for field in ("内地每月活约元", "境外每月活约元", "每月活广告约元", "每月活毛利元"):
        out[field+"同比pct"] = 100*(b[field]/a[field]-1)
    bridges[key] = {k:fmt(x, 5) if isinstance(x,D) else x for k,x in out.items()}

with pymupdf.open(next(ROOT.glob("20260428_*英文版.pdf"))) as report:
    for page, phrases in {
        300: ("per-click", "per-impression", "per-download"),
        301: ("gross or net basis", "estimated user relationship periods", "factoring business"),
        335: ("selling and marketing expenses", "administrative expenses"),
        336: ("content fees to game developers", "bandwidth", "fintech costs"),
    }.items():
        body = " ".join(report[page-1].get_text().split())
        check(all(p in body for p in phrases), f"英文年报 p{page} 会计政策及分部附注关键词")
check("預裝收入佔比減少" in read(20261124, 13).replace(" ", ""), "2026Q3 预装收入占比")
check("效果廣告業務收入增加" in read(20261124, 10).replace(" ", ""), "2026Q3 效果广告")
with (ROOT/"小米集团_互联网服务与月活_20261220.csv").open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=metrics["2023"].keys())
    writer.writeheader()
    for row in metrics.values():
        writer.writerow({k:fmt(x,5) if isinstance(x,D) else x for k,x in row.items()})
summary = {
    "口径": "金额亿元，pct为百分数。用户取季末月份均值，地区收入按占比反推，广告为整亿元约数。分解使用取整前数据。",
    "观察月_全球与内地百万": {k:list(map(str,p)) for k,p in points.items()},
    "各期互联网_收入成本毛利千元": data, "集团_收入成本毛利千元": group,
    "同比拆分": bridges, "核查数": len(checks), "通过": checks,
}
(ROOT/"小米集团_第四章复算_20261220.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(len(metrics), "periods,", len(checks), "checks")

