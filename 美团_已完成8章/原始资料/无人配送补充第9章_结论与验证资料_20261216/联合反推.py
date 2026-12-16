"""美团补充第九章。Python 3.10+，标准库。利润率用百分数，金额为亿元或港元/股。"""
import json
import runpy
from math import isclose
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "无人配送补充第8章_每股价值资料_20261216"
m = runpy.run_path(str(BASE / "每股价值复算.py"))
archive = json.loads((BASE / "复算结果.json").read_text(encoding="utf-8"))
# 第八章保留 12 月 15 日截面。本章仅继承人民币现金流，按当日股数和汇率重折。
DAY, PRICE, FX, SHARES = "2026-12-16", 68.95, .85603, 6175513961 / 1e8
H = SHARES * FX
params = m["scenarios"]["base"]["assumptions"]
net = 1 - params["eff_tax_pct"] / 100
assets = m["corporate"]()["估值"]["base"]["非经营"]
pe = params["path_b_pe_mult"]
cost = -params["unalloc_op_yi"] - params["ni_steady_op_path_b_yi"]
sbc = -params["sbc_cost_yi"]
revenue = 3000
checks = []


def verify(label, left, right):
    if not isclose(left, right, rel_tol=1e-10, abs_tol=1e-8):
        raise ValueError((label, left, right))
    checks.append(label)


def equity(margin, multiple=pe, extra=0):
    return ((revenue * margin / 100 - cost - extra) * net - sbc) * multiple + assets


def required(pv, multiple=pe, extra=0, market_cap=PRICE * H):
    return (((market_cap - assets - pv) / multiple + sbc) / net + cost + extra) * 100 / revenue


def convert(path):
    path["每股"] = path["权益增量"] / H
    return path


def own(daily=138, keep=.60, **kwargs):
    return convert(m["rollout"]("跨城规模", daily=daily, keep=keep, **kwargs))


def buy(price=4.20):
    return convert(m["rollout"]("第三方主导", matched=True, price=price))


def main():
    c8 = archive["持续经营"]
    verify("上期每港元权益", m["H"], c8["每港元权益"])
    verify("上期市值", m["H"] * m["PRICE"], c8["市值"])
    verify("基准整体法", equity(15.8) / m["H"], c8["估值"]["base"]["整体每股"])
    verify("无增量反推", required(0, market_cap=c8["市值"]), c8["每股溢价反推核心利润率"]["0"] * 100)
    verify("同量外购", buy()["权益增量"] / m["H"], archive["敏感性"]["外包同量同年限"])
    verify("自建", own()["权益增量"] / m["H"], archive["拓展区"]["跨城规模"]["每股"])
    gap = (equity(15.8) - equity(14.8)) / H
    results = {}
    schedules = {}

    def add(label, path=None, multiple=pe, extra=0):
        pv = path["权益增量"] if path else 0
        target = required(pv, multiple, extra)
        verify(label + "价格回代", (equity(target, multiple, extra) + pv) / H, PRICE)
        if path:
            verify(label + "现金流", path["试点现值"] + sum(
                row["FCF"] / (1 + m["R"]) ** (row["年"] - 2026) for row in path["逐年"]), pv)
            schedules[label] = path
        results[label] = dict(倍数=multiple,主业增支=extra,项目权益=pv,项目每股=pv / H,
                              所需利润率百分数=target,可抵百分点=pv / H / gap * pe / multiple,
                              价差港元={str(a): (equity(a, multiple, extra) + pv) / H - PRICE
                                    for a in (15, 15.1, 15.2, 15.3, 15.4, 15.8)})

    add("主业单独")
    add("周转变慢108单留0.60", own(108))
    for d in (120, 138):
        for r in (0, .25, .6):
            add(f"自建{d}留{r:.2f}", own(d, r))
    add("外购同量", buy())
    add("竞争缩短至9年", own(138, .25, years=9))
    add("跨城且主业年增支10亿", own(), extra=10)
    add("跨城且主业10倍", own(), multiple=10)
    add("新需求突破", convert(m["rollout"]("需求突破")))

    # 各根单独求解。若一元全部留下仍不够，则保留空值。
    solve = m["threshold"]
    switches = {}
    for d in (120, 138):
        boundary = solve(lambda r: own(d, r)["每股"], buy()["每股"], 0, 1)
        verify(f"{d}单自建与外购", own(d, boundary)["每股"], buy()["每股"])
        switches[d] = dict(追平外购所需另留=boundary,支持股价所需另留={})
        for a in (15.1, 15.2, 15.3):
            need = PRICE - equity(a) / H
            v = None
            if own(d, 0)["每股"] >= need:
                v = 0
            elif own(d, 1)["每股"] >= need:
                v = solve(lambda r: own(d, r)["每股"], need, 0, 1)
                verify(f"{d}单{a}%支撑收盘", own(d, v)["每股"] + equity(a) / H, PRICE)
            switches[d]["支持股价所需另留"][str(a)] = v

    # 同样的外包合同和自建路径。只改自建产出，外包商承担设备利用率风险。
    cutoff = solve(lambda d: own(d)["每股"], buy()["每股"], 110, 150)
    verify("自建日单追平采购", own(cutoff)["每股"], buy()["每股"])
    base = dict(日线=DAY,收盘=PRICE,股本亿=SHARES,人民币每港元=FX,市值=PRICE*H,
                每港元权益=H,主业年收入=revenue,总部与新业务成本=cost,激励=sbc,税后比例=net,
                倍数=pe,非经营=assets,每百分点港元=gap,跨城路径=m["cases"]["跨城规模"],
                项目折现率=m["R"],现金税率=m["TAX"],外购报价=4.20,平台管理=0.10)
    target = PRICE - equity(15.3) / H
    station_days = {key: solve(lambda d: own(d)["每股"], value, 100, 160)
                    for key, value in [("项目保本", 0), ("主业15.3覆盖收盘", target), ("每股1港元", 1)]}
    for key, value in station_days.items():
        verify(key, own(value)["每股"], {"项目保本": 0, "主业15.3覆盖收盘": target, "每股1港元": 1}[key])
    data = dict(口径=base,留六角站均门槛=station_days,
                数量级示例非实测=dict(三季度披露门槛差对估计平台单量百分数=100000/92/84000000*100,
                               龙华每架须净替代={n:138.16*330/365*273*n/280000 for n in (12,15,26)}),
                情景=results,切换点=switches,留六角追平外购日单=cutoff,
                自建优势港元=own()["每股"]-buy()["每股"],
                自建优势折合主业百分点=(own()["每股"]-buy()["每股"])/gap,
                跨城所需等效站数=35.2e8/(138*330),
                不同主业利润率需要项目港元={str(a):PRICE-equity(a)/H for a in (15,15.1,15.2,15.3,15.4,15.8)},
                三季度核心利润率百分数=5704330/78282468*100,校验=checks,逐年=schedules)
    (HERE / "复算结果.json").write_text(json.dumps(data, ensure_ascii=False, indent=2,
                                              allow_nan=False) + "\n", encoding="utf-8")
    print(f"通过 {len(checks)} 项校验，已输出 {len(results)} 组情景。")


if __name__ == "__main__":
    main()
