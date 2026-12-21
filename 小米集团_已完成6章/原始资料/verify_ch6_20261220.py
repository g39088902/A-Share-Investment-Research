"""小米第六章。Python 3 + PyMuPDF，离线读取公告和第 1–5 章 CSV。"""
import csv
import json
import re
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
checks, segments, sources, income, metrics, bridges = [], {}, {}, {}, {}, {}
business = ["智能手机", "IoT与生活消费产品", "互联网服务", "其他相关业务", "创新业务", "集团"]
keys = ["2023", "2024", "2025", "2025M9", "2026M9", "2025Q3", "2026Q3"]


def check(ok, label):
    if not ok:
        raise ValueError(label)
    checks.append(label)


def page(date, p):
    with pymupdf.open(next(ROOT.glob(f"{date}_*业绩公告.pdf"))) as doc:
        return " ".join(doc[p-1].get_text().split())


def numbers(s):
    return [0 if x == "—" else int(x.replace(",", "").replace("(", "-").replace(")", ""))
            for x in re.findall(r"\(?\d[\d,]*\)?|—", s)]


def fmt(x, digits=2):
    return str(D(x).quantize(D(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def yi(n):
    return D(n) / 100000


def previous(k):
    return str(int(k[:4])-1) + k[4:]


def load(name):
    with next(ROOT.glob(f"小米集团_{name}_*.csv")).open(encoding="utf-8-sig") as f:
        return {row.get("期间", row.get("季度")): row for row in csv.DictReader(f)}


# 原分部表、重列及其后对照列。成本保留负号。
for date, pages, periods in [
    (20240319, [37], "2023 2022"), (20250318, [44], "2024 2023"),
    (20260324, [49], "2025 2024"),
    (20251118, [39, 40], "2025Q3 2024Q3 2025M9 2024M9"),
    (20261124, [38, 39], "2026Q3 2025Q3 2026M9 2025M9")
]:
    found = []
    for p in pages:
        parts = re.split(r"截至(\d{4})年(12月31日止年度|9月30日止[三九]個月)", page(date, p))
        for year, term, s in zip(parts[1::3], parts[2::3], parts[3::3]):
            if "分部收入" not in s:
                continue
            k = year + {"12月31日止年度": "", "9月30日止三個月": "Q3", "9月30日止九個月": "M9"}[term]
            found.append(k)
            head = s.split("分部收入")[0].replace(" ", "")
            old = date == 20240319
            check("智能手機IoT與生活消費產品互聯網服務其他" in head and
                  head.count("人民幣千元") == (5 if old else 7), f"{date} {k} 表头与单位")
            match = re.search(r"分部收入 (.*?) 銷售成本 (.*?) 毛利\S* ([\d,() —]+)", s)
            rows = []
            for label, line in zip(["收入", "销售成本", "毛利"], match.groups()):
                r = numbers(line)
                if old:
                    r.insert(4, 0)
                else:
                    check(len(r) == 7 and sum(r[:4]) == r[4], f"{date} {k} {label} 手机×AIoT小计")
                    r.pop(4)
                check(len(r) == 6 and sum(r[:5]) == r[5], f"{date} {k} {label} 集团合计")
                rows.append(r)
            table = list(zip(*rows))
            for name, (rev, cost, gp) in zip(business, table):
                check(rev + cost == gp, f"{date} {k} {name} 收入减成本")
            if k in segments:
                check(segments[k] == table, k + " 重列或跨公告逐项核对")
            segments[k], sources[k] = table, f"{date} p{p}"
    check(found == periods.split(), f"{date} 期间顺序")

# 损益表按项目名取数，避开附注号。
names = ["收入", "销售成本", "毛利", "研发", "销售推广", "行政", "金融工具公允价值变动",
         "权益法", "其他收入", "其他净收益", "经营利润", "财务收入", "财务成本", "税前",
         "所得税", "期间利润", "归母", "非控股"]
labels = ["收入", "銷售成本", "毛利", "研發開支", "銷售及推廣開支", "行政開支",
          "公允價值變動", r"分佔按權益法\S*", "其他收入", r"其他\S*淨額", "經營利潤",
          "財務收入", "財務成本", "除所得稅前利潤", "所得稅費用", r"(?:年度|年內|期間)利潤",
          "本公司擁有人", "非控股權益"]
for date, p, periods in [(20250318, 38, "2024 2023"), (20260324, 43, "2025 2024"),
                         (20261124, 32, "2026Q3 2025Q3 2026M9 2025M9")]:
    s = page(date, p)
    cols = periods.split()
    check("合併損益表" in s and s.count("人民幣千元") == len(cols) and
          " ".join(k[:4]+"年" for k in cols) in s, f"{date} 损益表期间和单位")
    matrix = []
    for label in labels:
        values = numbers(re.search(label + r" ([\d,() ]+)", s)[1])
        # 首列可能带附注号，最后一行则紧跟下一行的归属合计。
        matrix.append(values[:len(cols)] if label == "非控股權益" else values[-len(cols):])
    for k, values in zip(cols, zip(*matrix)):
        a = list(values)
        check(tuple(a[:3]) == segments[k][-1], k+" 分部与合并损益表")
        check(sum(a[2:10]) == a[10] and sum(a[10:13]) == a[13], k+" 经营与税前")
        check(sum(a[13:15]) == a[15] == sum(a[16:18]), k+" 税后与归属")
        if k in income:
            check(a == income[k], k+" 损益表跨年")
        income[k] = a

phone, iot, net, ev, cash = map(load, ["智能手机量价与毛利", "家电与智能设备", "互联网服务与月活",
                                      "汽车交付与创新业务", "季度营运资金"])
for k, (date, p) in zip(keys, [(20240319, 5), (20250318, 5), (20260324, 6), (20251118, 5),
                                 (20261124, 5), (20251118, 5), (20261124, 5)]):
    s = page(date, p).replace(" ", "")
    multi = re.search(r"擁有五件及以上連接至我們AIoT平台的設備（(.*?)）用戶數達到([\d.]+)百萬", s)
    check(multi and ("筆記本" in multi[1]) == (date != 20261124), k+" 多设备定义")
    for i, data in [(0, phone), (1, iot), (2, net), (4, ev)]:
        if i == 4 and k == "2023":
            continue
        for j, field in [(0, "收入亿元"), (2, "毛利亿元")]:
            val = data[k][("分部" if i == 4 else "") + field]
            check(D(val) == D(fmt(yi(segments[k][i][j]), 2 if i == 1 else 5)), k+business[i]+field+" 与前章")
    metrics[k] = [phone[k]["出货万部"], fmt(D(multi[2])*100, 0), fmt(net[k]["全球月活均值百万"], 3),
                  fmt(100*D(segments[k][3][2])/segments[k][3][0]), ev.get(k, {}).get("交付辆数", ""), ""]

ocf = numbers(re.search(r"經營活動\S*現金淨額 ([\d,() ]+)", page(20261124, 36))[1])
for k, n in zip(["2026M9", "2025M9"], ocf):
    check(sum(D(cash[k[:4]+f"Q{q}"]["经营现金流"]) for q in range(1, 4)) == yi(n), k+" 经营现金流")
check(len(ocf) == 2, "现金流量表列数")

# 先变总收入，再换收入权重，最后换各业务毛利率。2024 新增业务没有上年毛利率，分开列示。
for k in keys:
    a, b = segments[previous(k)], segments[k]
    rev0, _, gp0 = a[-1]
    rev1, _, gp1 = b[-1]
    delta = [y[2]-x[2] for x, y in zip(a, b)]
    check(sum(delta[:5]) == delta[5], k+" 毛利增量")
    if k not in ("2023", "2024"):
        scale = (rev1-rev0)*D(gp0)/rev0
        at_old = [D(y[0])*x[2]/x[0] for x, y in zip(a[:5], b[:5])]
        mix = sum(at_old)-gp0-scale
        rate = [y[2]-v for y, v in zip(b, at_old)]
        check(abs(scale+mix+sum(rate)-delta[-1]) < D("1e-12"), k+" 规模、结构与毛利率")
        bridges[k] = {"规模": yi(scale), "结构": yi(mix), "毛利率": yi(sum(rate)),
                      "分项毛利率影响": dict(zip(business[:5], map(yi, rate))), "毛利增量": yi(delta[-1])}

before, after = segments["2025M9"], segments["2026M9"]
shares = {
    "上年同期": D(before[2][2])*100/before[-1][2],
    "只换互联网毛利": D(after[2][2])*100/before[-1][2],
    "再换集团毛利": D(after[2][2])*100/after[-1][2],
}

with (ROOT / "小米集团_业务结构与毛利贡献_20261220.csv").open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["期间", "业务", "收入亿元", "成本亿元", "毛利亿元", "收入占比pct", "毛利占比pct",
                     "毛利率pct", "同比收入增减亿元", "同比毛利增减亿元", "指标", "数值", "分部来源", "同比基期来源"])
    for k in keys:
        total = segments[k][-1]
        for i, name in enumerate(business):
            if k == "2023" and i == 4:
                continue
            r, c, g = segments[k][i]
            base = segments[previous(k)][i]
            metric = ["手机出货万部", "期末五件及以上设备用户万", "全球平均月活百万", "毛利率pct",
                      "汽车交付辆", ""][i]
            writer.writerow([k, name, yi(r), yi(-c), yi(g), fmt(D(r)*100/total[0], 5), fmt(D(g)*100/total[2], 5),
                             fmt(D(g)*100/r, 5), yi(r-base[0]), yi(g-base[2]), metric, metrics[k][i],
                             sources[k], sources[previous(k)]])

result = {
    "说明": "分部千元依次为收入、负成本、毛利，2022及2023创新占位零仅供加总。金额拆分用亿元，先规模后结构再毛利率。",
    "分部来源": sources,
    "分部千元": {k: dict(zip(business, rows)) for k, rows in segments.items()},
    "损益亿元": {k: dict(zip(names, map(yi, a)), 毛利减三费=yi(sum(a[2:6]))) for k, a in income.items()},
    "经营现金流亿元": dict(zip(["2026M9", "2025M9"], map(yi, ocf))),
    "同比毛利拆分亿元": bridges, "前三季互联网毛利占比pct": shares,
    "核查数": len(checks), "通过": checks
}
(ROOT / "小米集团_第六章复算_20261220.json").write_text(
    json.dumps(result, default=str, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(f"{len(checks)} checks passed")
