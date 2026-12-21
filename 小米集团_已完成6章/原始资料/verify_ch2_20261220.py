"""从港交所公告复原智能手机口径。Python 3 + PyMuPDF，金额先按人民币千元核验。"""
import csv
import json
import re
from decimal import Decimal as D
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
# 披露日、量价页、分部表页、当期与可比期（分部表按当期在前，量价正文相反）
sources = [
    ("20250318", 11, [44], ["2024", "2023"]),
    ("20260324", 12, [49], ["2025", "2024"]),
    ("20260526", 10, [36], ["2026Q1", "2025Q1"]),
    ("20260818", 10, [36], ["2026Q2", "2025Q2", "2026H1", "2025H1"]),
    ("20261124", 10, [38, 39], ["2026Q3", "2025Q3", "2026M9", "2025M9"]),
]
money, units, asp, refs, services = {}, {}, {}, {}, {}
checks = []


def check(ok, label):
    if not ok:
        raise ValueError(label)
    checks.append(label)


def extract(doc, page):
    return " ".join(doc[page-1].get_text().split())


def numbers(row):
    return [int(v.replace(",", "")) for v in re.findall(r"[\d,]+", row)]


end = {"": "12月31日止年度", "Q1": "3月31日止三個月", "Q2": "6月30日止三個月",
       "Q3": "9月30日止三個月", "H1": "6月30日止六個月", "M9": "9月30日止九個月"}
for date, price_page, pages, periods in sources:
    with pymupdf.open(next(ROOT.glob(date + "*业绩公告.pdf"))) as doc:
        body = extract(doc, price_page).replace(" ", "")
        volumes = re.findall(r"([\d.]+)百萬部", body)
        prices = re.findall(r"每部人民幣([\d,.]+)元", body)
        check(len(volumes) == len(prices) == 2, date + " 两期量价")
        for key, q, price in zip(periods[:2][::-1], volumes, prices):
            pair = D(q)*100, D(price.replace(",", ""))
            if key in units:
                check(pair == (units[key], asp[key]), key + " 跨公告量价")
            units[key], asp[key] = pair
        found = []
        for page in pages:
            table = extract(doc, page)
            parts = re.split(r"截至(\d{4}年\d+月\d+日止(?:年度|[三六九]個月))", table)
            for hdr, block in zip(parts[1::2], parts[2::2]):
                if "分部收入" not in block:
                    continue
                key = periods[len(found)]
                found.append(key)
                check(hdr == key[:4]+"年"+end[key[4:]] and
                      block.index("智能手機") < block.index("IoT與生活"), key+" 期间和列序")
                match = re.search(r"分部收入 (.*?) 銷售成本 (.*?) 毛利\S* ([\d,() ]+)", block)
                sales, cost, gp = map(numbers, match.groups())
                triple = sales[0], cost[0], gp[0]
                check(triple[0]-triple[1] == triple[2], key+" 收入减成本")
                if key in money:
                    check(triple == money[key], key+" 跨公告金额")
                money[key] = triple
                refs[key] = f"{date} p.{page}"
                if key.endswith("Q3"):
                    check(sales[2]-cost[2] == gp[2] and "互聯網服務" in block, key+" 互联网毛利")
                    services[key] = {"收入千元": sales[2], "毛利千元": gp[2]}
        check(found == periods, date+" 表数")
        for key in periods[:2]:
            # 公告量取至 0.1 百万部，ASP 取至 0.1 元。允许两者同时取整。
            q, price = units[key], asp[key]
            check((q-5)*(price-D(".05")) <= money[key][0]/D(10) <= (q+5)*(price+D(".05")),
                  key+" 披露量价与收入取整相容")

for year in ("2025", "2026"):
    for suffix, count in (("H1", 2), ("M9", 3)):
        key = year+suffix
        keys = [year+"Q"+str(i) for i in range(1, count+1)]
        check(tuple(map(sum, zip(*(money[k] for k in keys)))) == money[key], key+" 各季收入成本毛利加总")
        units[key] = sum(units[k] for k in keys)
        asp[key] = money[key][0]/D(10)/units[key]

def unit(key, col=2):
    return money[key][col]/D(10)/units[key]


def fmt(x, digits=2):
    return f"{x:.{digits}f}"


def bridge(a, b):
    volume = (units[b]-units[a])*unit(a)/10000
    gain = (unit(b)-unit(a))*units[b]/10000
    delta = D(money[b][2]-money[a][2])/100000
    check(abs(volume+gain-delta) < D("1e-18"), b+" 毛利变动勾稽")
    # 另换分解顺序，显示交互项分配的影响
    reverse = (units[b]-units[a])*unit(b)/10000
    return {"基期": a, "毛利变化亿元": fmt(delta, 5), "出货贡献亿元": fmt(volume, 5),
            "单机贡献亿元": fmt(gain, 5), "改用当期单机毛利的出货贡献亿元": fmt(reverse, 5),
            "单机确认收入变化元": fmt(unit(b, 0)-unit(a, 0)),
            "单机销售成本变化元": fmt(unit(b, 1)-unit(a, 1)),
            "单机毛利变化元": fmt(unit(b)-unit(a)),
            "保持基期毛利所需单机毛利元": fmt(money[a][2]/D(10)/units[b]),
            "保持基期毛利所需出货万部": fmt(money[a][2]/D(10)/unit(b))}


bridges = {b: bridge(a, b) for a, b in [("2023", "2024"), ("2024", "2025")] +
           [("2025"+s, "2026"+s) for s in ("Q1", "Q2", "Q3", "H1", "M9")]}
with (ROOT/"小米集团_智能手机量价与毛利_20261220.csv").open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["期间", "出货万部", "ASP元", "ASP来源", "收入亿元", "成本亿元", "毛利亿元",
                     "毛利率%", "单机确认收入元", "单机成本元", "单机毛利元", "金额出处"])
    for key in sorted(money):
        sales, cost, gp = money[key]
        writer.writerow([key, int(units[key]), fmt(asp[key]), "收入除各季出货合计" if key.endswith(("M9","H1")) else "公告",
                         *(fmt(D(v)/100000, 5) for v in money[key]), fmt(D(gp)*100/sales),
                         *(fmt(unit(key, i)) for i in range(3)), refs[key]])
out = {"口径": "M9 为前三季。量先变，单机毛利后变。出货为披露约数，场景单独成立。",
       "公告_量价页_分部页_期间": sources, "收入_正列成本_毛利_千元": money,
       "同比拆分": bridges, "互联网服务": services, "校验": checks}
(ROOT/"小米集团_第二章复算_20261220.json").write_text(json.dumps(out, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(f"{len(checks)} checks passed")
