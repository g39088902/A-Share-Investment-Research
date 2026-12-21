"""小米 IoT 与生活消费产品。Python 3 + PyMuPDF，金额按人民币千元核验。"""
import csv
import json
import re
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
checks, data, refs, volumes, volume_refs = [], {}, {}, {}, {}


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
    return fmt(n / D(100000))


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
            triple = tuple(row[1] for row in rows)
            check(triple[0] - triple[1] == triple[2], f"{date} {key} IoT 收入减销售成本")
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
    if year != "2026":
        data[year+"H2"] = combine(year, year+"H1", -1)
        refs[year+"H2"] = refs[year]+" − "+refs[year+"H1"]

# 原文“超/突破”只保留严格下界。没有完整三个季度时不以两季替代九个月。
for key, date, p in [
    ("2023", 20240319, 6), ("2024", 20250318, 6), ("2025", 20260324, 6),
    ("2024Q1", 20240523, 4), ("2024Q2", 20240821, 7), ("2024Q3", 20241118, 5),
    ("2025Q1", 20250527, 5), ("2025Q2", 20250819, 5),
]:
    s = read(date, p).replace(" ", "")
    hits = re.findall(r"(空調|冰箱|洗衣機)產品出貨量(?:超過?|突破)([\d.]+)(百萬|萬)台?(?=，)", s)
    check([h[0] for h in hits] == ["空調", "冰箱", "洗衣機"], key+" 品类、下界与单位")
    volumes[key] = [int(D(num)*(100 if unit == "百萬" else 1)) for _, num, unit in hits]
    volume_refs[key] = f"{date} p{p}"
for key, count in [("2024H1", 2), ("2024M9", 3), ("2025H1", 2)]:
    ks = [key[:4]+"Q"+str(i+1) for i in range(count)]
    volumes[key] = list(map(sum, zip(*(volumes[k] for k in ks))))
    volume_refs[key] = " + ".join(volume_refs[k] for k in ks)

# 保留实际披露的统计范围，不能用用户数推算家庭数。
users = {}
for key, date in [("2025Q3", 20251118), ("2026Q1", 20260526),
                  ("2026Q2", 20260818), ("2026Q3", 20261124)]:
    s = read(date, 5).replace(" ", "")
    devices = re.search(r"IoT設備數（不包括(.*?)）[^；]*?([\d,]+\.\d)百萬", s)
    multi = re.search(r"五件及以上.*?（不包括(.*?)）用戶數.*?([\d.]+)百萬", s)
    app = re.search(r"米家APP的月活躍用戶數.*?(?:至|達到)([\d.]+)百萬", s)
    check(devices[1] == multi[1] and ("筆記本" in devices[1]) == (date < 20260818),
          key+" 设备及五件用户排除范围")
    users[key] = dict(原件=f"{date} p5", 排除项=devices[1], 联网设备=devices[2].replace(",", ""),
                      五件及以上用户=multi[2], 米家月活=app[1])


def bridge(old, new):
    r0, _, g0 = map(D, data[old])
    r1, _, g1 = map(D, data[new])
    m0, m1 = g0/r0, g1/r1
    scale, margin = (r1-r0)*m0, r1*(m1-m0)
    check(abs(scale+margin-(g1-g0)) < D("1e-16"), old+" → "+new+" 毛利变化勾稽")
    return dict(收入增减=yi(r1-r0), 收入变化百分比=fmt(100*(r1/r0-1)),
                毛利增减=yi(g1-g0), 毛利变化百分比=fmt(100*(g1/g0-1)),
                毛利率变化百分点=fmt(100*(m1-m0)), 收入影响=yi(scale), 毛利率影响=yi(margin),
                先算毛利率时的收入影响=yi((r1-r0)*m1),
                先算毛利率时的毛利率影响=yi(r0*(m1-m0)),
                收入影响占毛利变化百分比=fmt(scale/(g1-g0)*100))


pairs = [("2023", "2024"), ("2024", "2025"), ("2024H1", "2025H1"), ("2024H2", "2025H2"),
         ("2024M9", "2026M9")] + [("2025"+q, "2026"+q) for q in ["Q1", "Q2", "H1", "Q3", "M9"]]
bridges = {a+" → "+b: bridge(a, b) for a, b in pairs}
lost = lambda period: data["2025"+period][2]-data["2026"+period][2]
check(lost("H1")+lost("Q3") == lost("M9"), "毛利减少额加总")
derived = dict(上半年占前三季毛利减少百分比=fmt(D(100)*lost("H1")/lost("M9")),
               三季度平上年毛利所需毛利率百分比=fmt(D(100)*data["2025Q3"][2]/data["2026Q3"][0]),
               三季度平上年毛利所需收入亿元=yi(D(data["2025Q3"][2])*data["2026Q3"][0]/data["2026Q3"][2]))

# 外部观察值为人工录入，网址与口径见正文。只计算相对指数，不推算绝对市场份额。
market = {"行业": "-21", "小米（米家）": "-34.15", "美的": "-25.45"}
relative = {k: fmt(100*(100+D(v))/(100+D(market["行业"]))) for k, v in market.items()}
tablet = [260, 280, 230]
out = dict(单位="原数为人民币千元，拆分和增减金额为亿元。百分比、百分点分列。",
           分部原数_收入成本毛利=data, 公告日及页码=refs, 家电出货严格下界_万台_空冰洗=volumes,
           出货来源=volume_refs, 设备及用户_百万=users, 毛利拆分=bridges, 复算=derived,
           外部手录=dict(奥维空调前三季全渠道销额同比百分比=market, 份额相对上年同期为100=relative,
                         Omdia全球平板分季万台=tablet, 前三季万台=sum(tablet)),
           核验项数=len(checks), 核验=checks)
(ROOT/"小米集团_第三章复算_20261220.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
with (ROOT/"小米集团_家电与智能设备_20261220.csv").open("w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)
    writer.writerow(["期间", "收入亿元", "成本亿元", "毛利亿元", "毛利率%",
                     "空调超万台", "冰箱超万台", "洗衣机超万台", "全球平板约万台_Omdia",
                     "财务公告及页码", "空冰洗公告及页码"])
    tabs = dict(zip(["2026Q1", "2026Q2", "2026Q3"], tablet))
    tabs["2026M9"] = sum(tablet)
    for k in sorted(data):
        r, c, g = data[k]
        writer.writerow([k, yi(r), yi(c), yi(g), fmt(100*D(g)/r), *volumes.get(k, [""]*3),
                         tabs.get(k, ""), refs[k], volume_refs.get(k, "")])
print(f"{len(checks)} checks passed, {len(data)} periods")
