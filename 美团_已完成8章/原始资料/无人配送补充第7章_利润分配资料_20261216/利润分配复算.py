"""美团补充第7章。Python 3.10+，标准库。直接运行重建同目录 JSON。
分配均为压力测试。第4章模型只读调用，现值及成本保留其浮点数口径。
"""
import json
import runpy
from decimal import Decimal as D
from math import ceil, isclose
from pathlib import Path

HERE = Path(__file__).resolve().parent
ch4 = runpy.run_path(str(HERE.parent / "无人配送补充第4章_四层回报模型_20261216.py"))
project, solve = ch4["project"], ch4["solve"]
checks = []


def check(label, test):
    if not test:
        raise ValueError(label)
    checks.append(label)


def allocation():
    # 依次为消费者、商户、承运、设备系统、物业。均指净新增转移，单位元/单。
    cases = {"平台": "0.20 0.10 0 0.05 0.05", "共用": "0.25 0.10 0.30 0.05 0.05",
             "厂商": "0.20 0.10 0.05 0.45 0.05", "通用": "0.60 0.30 0.02 0.02 0.01"}
    result = {}
    for name, row in cases.items():
        parts = dict(zip(["用户", "商户", "承运", "设备系统", "场地"], map(D, row.split())))
        retained = 1 - sum(parts.values())
        parts["美团"] = retained
        check(name+"分配", sum(parts.values()) == 1 and min(parts.values()) >= 0)
        check(name+"目标余额", retained == D(dict(平台=".60", 共用=".25", 厂商=".15", 通用=".05")[name]))
        result[name] = dict(分配=parts, 再让利一角=retained-D(".10"))
    return result


def bridge(cases):
    # 同资本结构、同数量。每笔真正替代的单在第4章原有让利之后再节省1元，转出1-r。
    out = {}
    for share in [0, .20]:
        def npv(kept):
            return project(transfer=share, variable=ch4["V"] - kept)["npv"]

        threshold = solve(npv, -1, 2)
        check(f"{share}保本", abs(npv(threshold)) < 1e-5)
        values = {}
        for name, case in cases.items():
            kept = float(case["分配"]["美团"])
            value = npv(kept)
            alt = project(transfer=share, variable=ch4["V"]-1, extra=1-kept)["npv"]
            check(name+str(share)+"净额与毛额", isclose(value, alt, abs_tol=1e-5))
            values[name] = dict(六年税后净现值=value, 比原方案增加=value-npv(0))
        out[str(share)] = dict(原方案=npv(0), 最小新增留存=threshold, 场景=values)
    return out


def entry():
    base = project()
    row = base["annual"][2]
    q = row["shifted_day"] / row["active"]
    days, n = 330, row["active"]
    v = ch4["V"]
    annual = row["fixed_cash"] + base["annual"][0]["build"] * n * ch4["CRF"]
    fixed = annual / n / days
    penalty = row["rider_penalty"] / n / days / q
    own = v + fixed/q
    check("三站稳定年", isclose((5-own-penalty-.10)*q*n*days, row["economic_annual"]))
    check("每日有效单量", q == 138 and n == 3)
    spare = base["route"]["limit"] - q
    offpeak = 12 * ch4["BANDS"][-1][0] - base["route"]["by_band"][-1]
    check("低谷空位", offpeak == 48 and spare == 54)
    fee, premium, admin = 4.20, .10, .10
    upper = own - admin
    floor = fixed/(fee-v-premium)
    indifferent = fixed/(upper-v-premium)
    check("报价区间", fee < upper and indifferent < floor)
    check("整数保本", (ceil(floor)-1)*(fee-v-premium) < fixed <= ceil(floor)*(fee-v-premium))
    table = []
    for offered, peak in [(0, False), (24, False), (30, False), (30, True), (60, False)]:
        # 午峰已满。只有低谷有空位的单才计入，溢出单保留原履约方式。
        total = q + min(offpeak, offered) * (not peak)
        cost = v+premium+fixed/total
        check(f"订单容量{offered}/{peak}", total <= q+offpeak and (not peak or total == q))
        table.append(dict(可用时段="午峰" if peak else "谷", 外部申请=offered, 实际合计=total,
                          承运全成本=cost, 单均经济剩余=fee-cost, 年经济剩余三站=(fee-cost)*total*n*days))
    # 全部168笔的购买方原来都能避免同等自营成本，假定没有其他租约及新增让利。
    pooled_cost = v + premium + fixed/(q+30)
    saving = own - admin - pooled_cost
    split = []
    for bid in [fee, 4.30]:
        buyer, operator = upper-bid, bid-pooled_cost
        check(f"合同分配闭合{bid}", isclose(buyer+operator, saving) and min(buyer, operator)>0)
        split.append(dict(报价=bid, 每单共省=saving, 每单买方所得=buyer, 每单承运所得=operator,
                          每元买方所得=buyer/saving, 每元承运所得=operator/saving))
    return dict(自营成本=own, 单均骑手损失=penalty, 单均让利前节约=5-own-penalty,
                等成本买方合同反推=split,
                固定年成本=annual, 站均有效日固定额=fixed, 低谷空位=offpeak,
                承运全包报价=fee, 平台另付=admin, 承运增量变动费=premium,
                买方最高报价=upper, 买方单均节约=upper-fee, 报价下承运保本量=floor,
                最低日单整数=ceil(floor), 双方无损最低日单=indifferent, 压测=table,
                基础订单最多额外保底年费三站=(upper-fee)*q*n*days,
                固定成本增加一成保本量=ceil(1.1*floor))


def assistant(cases):
    # 100 笔原平台订单，交易保留、只接配送、流失三路互斥。净渠道费只收交易保留单。
    m, b, fee = D("1.20"), D(".30"), D(".20")
    out = {}
    for name, case in cases.items():
        r = case["分配"]["美团"]
        for trade, delivery, lost in [(100,0,0), (60,25,15)]:
            delta = trade*(r-fee) + delivery*(b-m) - lost*m
            check(name+str(trade)+"交易分流", trade+delivery+lost == 100 and
                  delta == trade*(m+r-fee)+delivery*b-100*m)
            out[name+str(trade)] = dict(增量每百笔=delta, 增量每原单=delta/100,
                                       保本净渠道费=r-(delivery*(m-b)+lost*m)/trade)
    return dict(原贡献=m, 纯配送净贡献=b, 净渠道费=fee, 测试=out)


def main():
    cases = allocation()
    equity = dict(发行后持股比例之和_百分数=D("6.8502")+2*D(".9169"),
                  基金按份额机械穿透_百分点=D(".9169")*(D(".4342")+D(".3780")),
                  银河通用占宇树2025关联销售比例=D("1818.78")/D("2018.57"))
    check("关联销售分项四舍五入", abs(D("1818.78")+D("27.13")+D("172.65")-D("2018.57")) <= D(".01"))
    check("发行后合计", equity["发行后持股比例之和_百分数"] == D("8.6840"))
    data = dict(日期="2026-12-16", 单位="人民币元，比例为小数或注明百分数。分配与运营输入均为假设",
                股权与交易=equity, 每新增一元=cases, 第四章增量测试=bridge(cases),
                竞争者进入=entry(), AI渠道=assistant(cases), 检查=checks)
    result = json.dumps(data, default=str, ensure_ascii=False, indent=2, allow_nan=False)
    (HERE / "复算结果.json").write_text(result+"\n", encoding="utf-8")
    print(len(checks), "checks passed")


if __name__ == "__main__":
    main()
