"""美团补充第 5 章。仅用 Python 标准库，原表页码、假设和单位见同目录 README。"""
import json
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

PERIODS = ["25Q2", "25Q3", "26Q2", "26Q3"]
# 美团 H1 p.3/9/13，Q3 p.2/7/11/12/15。费用为正，未分配等损益为带符号数。人民币千元
M = [
    [23682754,38120795,2008882,1184589,64997020,39323708,25673312,21952182,3721130,-1881318,-1613462,226350,22168650,1387416],
    [23038435,40125800,2424463,1432010,67020708,47497379,19523329,33594339,-14071010,-1277909,-4410431,-19759350,33840668,1558306],
    [26781224,39630201,3592964,1526166,71530555,42761245,28769310,23101035,5668275,-1738915,-1238194,2691166,24723345,1918583],
    [28874193,43407462,4261206,1739607,78282468,47773760,30508708,24804378,5704330,-1311891,-1651817,2740622,27023213,1912063],
]
# 阿里 6 月季 PDF p.7/8/11、9 月季 p.9/10/13。人民币百万元
A = [
    [89199,31675,36725,28177,13036,198812,39988,2419,-3224,687,-419,-607,38844,3194,807,145,34988,53178,3545],
    [78855,25119,48126,27879,13450,193429,11336,4000,-3435,-994,-1221,-613,9073,2882,826,0,5365,66496,3325],
    [82547,28353,53295,27761,13906,205862,39749,5628,-13861,-3343,-163,-681,27329,2962,665,-8541,15161,47625,3304],
    [75033,23464,58757,25723,14260,197237,38851,8838,-10503,-3301,-623,-626,32636,2864,656,0,29116,41341,3427],
]
checks = {}

def check(name, actual, expected):
    if actual != expected:
        raise ValueError(f"{name} {actual} != {expected}")
    checks[name] = actual - expected

def rows(raw, names, unit):
    names = names.split()
    return {p: dict(zip(names, (D(v)/unit for v in x), strict=True))
            for p, x in zip(PERIODS, raw, strict=True)}

def ratio(n, d):
    return (100*n/d).quantize(D("0.0001"), rounding=ROUND_HALF_UP)

def acquisition(spend, incremental, orders, margin, cross_orders, cross_margin):
    """增量留存须为正。交叉订单按同一组每位增量留存者折算，已扣渠道替代。"""
    if incremental <= 0 or cross_margin <= 0:
        raise ValueError("增量留存和交叉订单贡献必须为正")
    cost = D(spend)/incremental
    direct = D(orders)*margin
    return dict(平台净增补贴元=spend, 增量留存人数=incremental, 每人补贴元=cost,
                每人配送贡献元=direct, 每人保本交叉单=max(0,cost-direct)/cross_margin,
                每人交叉单=cross_orders, 整组净贡献元=incremental*(direct+cross_orders*cross_margin)-spend)

def merchant(total, diverted, margin, difference, upkeep, crowd_out):
    """商家开第二个平台的月增量。贡献差按新渠道减旧渠道，金额为元。"""
    if not 0 <= diverted <= total or margin <= 0:
        raise ValueError("转移单量超出总单量或新增单贡献非正")
    net = total - diverted
    cost = upkeep + crowd_out - diverted * difference
    return dict(月订单=total, 转移单=diverted, 新增单=net, 单笔净贡献元=margin,
                转移单贡献差元=difference, 维护费元=upkeep, 挤出损失元=crowd_out,
                月增量利润元=net*margin-cost, 保本纯新增单数=max(D(0),D(cost)/margin))


def run():
    checks.clear()
    m = rows(M, "配送 商服 商品 其他 核心收入 销售成本 毛利 经营开支 核心经营利润 新业务损益 未分配 集团经营利润 集团营销 集团股权激励", 100000)
    a = rows(A, "客户管理 直营物流等 中国即时零售 国际电商 全球批发 电商收入 电商EBITA 云 AI应用 其他 未分摊 抵消 集团EBITA 非现金激励 摊销 减值及其他损益 集团经营利润 集团营销 集团股权激励", 100)
    for p in PERIODS:
        x, y = m[p], a[p]
        check(p+"美团收入", sum(x[k] for k in "配送 商服 商品 其他".split()), x["核心收入"])
        check(p+"美团毛利", x["核心收入"]-x["销售成本"], x["毛利"])
        check(p+"美团分部", x["毛利"]-x["经营开支"], x["核心经营利润"])
        check(p+"美团集团", x["核心经营利润"]+x["新业务损益"]+x["未分配"], x["集团经营利润"])
        check(p+"阿里收入", sum(y[k] for k in "客户管理 直营物流等 中国即时零售 国际电商 全球批发".split()), y["电商收入"])
        check(p+"阿里分部", sum(y[k] for k in "电商EBITA 云 AI应用 其他 未分摊 抵消".split()), y["集团EBITA"])
        check(p+"阿里集团", y["集团EBITA"]-y["非现金激励"]-y["摊销"]+y["减值及其他损益"], y["集团经营利润"])
        x["核心经营利润率%"] = ratio(x["核心经营利润"], x["核心收入"])
        y["电商EBITA率%"] = ratio(y["电商EBITA"], y["电商收入"])
    def delta(table, p, q):
        return {k:v-table[q][k] for k,v in table[p].items()}
    bridges = {}
    for name,p,q in [("同比","26Q3","25Q3"),("环比","26Q3","26Q2"),("上年环比","25Q3","25Q2")]:
        x,y = delta(m,p,q),delta(a,p,q)
        check(name+"美团利润变动",x["核心收入"]-x["销售成本"]-x["经营开支"],x["核心经营利润"])
        bridges[name] = dict(美团=x,阿里=y)
    x,y = bridges["同比"].values()
    seasonal = {k:bridges["环比"][label][k]-bridges["上年环比"][label][k]
                for label,k in [("美团","核心经营利润"),("阿里","电商EBITA")]}
    # 仅在公布的整数增速按最近整数取整、差额全由重分类解释时使用。
    reclass = {}
    for p,q in [("26Q2","25Q2"),("26Q3","25Q3")]:
        prev = a[q]["客户管理"]
        gap = [prev*(1+D(rate)/100)-a[p]["客户管理"] for rate in ("0.5","1","1.5")]
        decline = a[q]["集团营销"]-a[p]["集团营销"]
        reclass[p] = dict(冲减差额下中上=gap, 表观营销降幅亿元=decline,还原后降幅下中上=[decline-v for v in reversed(gap)])
    case = [acquisition(1200,n,20,2,c,5) for n in (10,20,30) for c in (0,2,4,8)]
    check("协同保本",case[6]["整组净贡献元"],0)
    check("不计协同保本",case[8]["整组净贡献元"],0)
    check("三方日单合计万",sum([8400,7500,1800]),17700)
    check("券分摊",7+4,11)
    check("2017份额合计",D("43.1")+D("48.8")+D("8.1"),100)
    shops = [merchant(200,100,5,0,cost,0) for cost in (600,300)]
    check("商户原维护费保本量",shops[0]["保本纯新增单数"],120)
    check("商户原维护费月利润",shops[0]["月增量利润元"],-100)
    check("商户降低维护费月利润",shops[1]["月增量利润元"],200)
    check("转移单少赚与高峰挤出",merchant(200,100,5,-1,300,100)["月增量利润元"],0)
    check("团购毛利管控组合",73*15,1095)
    orders = [D(z) for z in ("62.4","64.3","68.5")]
    check("美团餐饮外卖2018至2020订单份额变化",orders[-1]-orders[0],D("6.1"))
    return {
        "条件_商户经营第二平台_独立示例元每月":shops,
        "决定书_美团2018至2020餐饮外卖订单份额%":orders,
        "说明":"自然季，财报为人民币亿元，费用正列，损益带符号。变化为后减前，利润率差为百分点。来源及假设见 README。",
        "美团":m, "阿里重列":a, "变动":bridges, "两年三季度相对二季度变动之差_非因果":seasonal,
        "旧报表25Q3即时零售与重列差额":a["25Q3"]["中国即时零售"]-D("229.06"),
        "旧报表25Q3中国电商与重列电商EBITA差额":a["25Q3"]["电商EBITA"]-D("104.97"),
        "条件_同口径CMR同比约1%还原":reclass,
        "条件_其他业务改善占合计0到100%时对应配送或闪购利润改善区间":
            {"美团":[0,x["核心经营利润"]],"阿里":[0,y["电商EBITA"]]},
        "第三方与个案":{"2014团购份额%":[ratio(D(z),D("747.5")) for z in ("400.6","181.6")],
          "26Q3三家日单估计份额%":[ratio(D(z),17700) for z in (8400,7500,1800)],
          "便利店美团减淘宝_元与预计分钟":[D("47.8")-47,40-57],
          "平台承担券面%":ratio(D(4),11), "券面误作补贴的倍数":D(11)/4},
        "条件_每千名等规模实验组_增量配送20单每单2元_交叉每单5元":case,
        "条件_每100基期月活_同比多25人_可归因率与90天留存率及净新增":
            [[i,j,D(25)*i*j/10000] for i in (0,25,50,100) for j in (20,40,60)],
        "检查残差":checks,
    }

if __name__ == "__main__":
    result = run()
    Path(__file__).with_name("复算结果.json").write_text(
        json.dumps(result,ensure_ascii=False,indent=2,default=str)+"\n", encoding="utf-8")
    print(len(checks), "checks passed")
