"""Python 3.10+，标准库。直接运行重建同目录复算结果。原始口径和页码见 README。"""
import json
from pathlib import Path
from math import isclose
from runpy import run_path

HERE = Path(__file__).resolve().parent
m = run_path(str(HERE.parent / "无人配送补充第4章_四层回报模型_20261216.py"))
project, pv, solve = (m[k] for k in ("project", "pv", "solve"))
out = {}

# M2，人民币千元、百万笔。按全部外卖交易摊，非每笔平台配送成本。
food = {}
for year, sales, cost, gross, orders in [(2018,38143083,32874886,5268197,6393.4),
                                         (2019,54843205,44610017,10233188,8722.1)]:
    assert sales - cost == gross
    food[year] = [x / 1000 / orders for x in (sales, cost, gross)]
ds, dc, dg = (b-a for a,b in zip(*food.values()))
assert isclose(ds-dc,dg)
out["外卖_每笔收入销售成本毛利_元"] = food
out["外卖_毛利增量中收入端占比"] = ds/dg
out["新业务分部减亏_亿元"] = (20166484-7273314)/100000

# M1、M2、A0。年末等额现金流，零残值。反推金额，不作公司预测。
assert 9443771 + 5888472 + 231736 == 15563979 == 2742501 + 12821478
def annuity(p, years, rate=.10):
    payment = p*rate/(1-(1+rate)**-years)
    assert isclose(sum(payment/(1+rate)**i for i in range(1,years+1)),p)
    return payment
out["摩拜"] = dict(商誉占比=12821478/15563979, 现金减现金等价物_亿元=(9443771-834532)/100000,
                 商标减值和两年重组费用_亿元=(1346000+358790+88612)/100000,
                 十年年回收额_亿元={p:annuity(p,10) for p in (155.63979,128.21478)})
assert 6032+3022 == 9054
out["阿里"] = dict(两项处置损失_亿元=(13123+8515)/100, 高鑫递延占比=3022/9054,
                增持年回收额_亿港元=annuity(280,10), 淘宝追加年回收额_亿元=annuity(10,3),
                即时零售收入增幅=78520/53588-1, 中国电商调整EBITA变动_亿元=(107509-193223)/100)
shares = 19469126956
for fy, issued, repurchased, end in [(2025,202166984,1197058232,18474235708),
                                     (2026,178872058,72733488,18580374278)]:
    assert shares+issued-repurchased==end
    out[f"阿里FY{fy}"] = dict(净变动股=end-shares, 净变动率=end/shares-1, 回购覆盖发行=repurchased/issued)
    shares=end
assert 122476748+53648880-59472656-12634604==104018368
a,b=579152986,2363647894
assert a+b==2942800880 and 10*a+b==8155177754
out["美团AGM"] = dict(参与占已发行=(a+b)/6174765962, 扣信托后=(a+b)/(6174765962-47339609),
                    A类投票权占该项有效票=10*a/(10*a+b), 发行反对占B=127348929/b,
                    发行反对占总票=127348929/(10*a+b), 审计反对占B=812517375/b,
                    审计反对占总票=812517375/(a+b))
attended,eligible=12527670899,18654102647
audit=8921932122+3589459490+16235336
issue=12229709872+283410555+14541271
assert audit<=attended and issue<=attended
out["阿里AGM"] = dict(出席占登记日已发行=attended/(eligible+518540135), 出席占合资格=attended/eligible,
                    代理约占出席=297000000*8/attended, 审计反对含弃权=3589459490/audit,
                    审计剔除代理静态反对率=3589459490/(audit-297000000*8), 发行反对含弃权=283410555/issue)

# 第一年末已完成经营但尚未付扩建款。三条路径共用第一年的投入与经营结果。
def decision(transfer, recovery):
    full, single = (project(transfer=transfer, stations=n) for n in (3,1))
    row=single["annual"][1]
    wc, close = m["WC"], m["EXIT"]
    assert full["annual"][0]==single["annual"][0]
    assert isclose(full["annual"][1]["fcf"]+2*(60000+wc),row["fcf"])
    stop = 40000*recovery + wc - close
    exits = [single["annual"][0]["fcf"],row["fcf"]+stop]
    values = {"退出":pv(exits),"只留一站":single["npv"],"扩到三站":full["npv"]}
    delta = (full["npv"]-values["退出"])*(1+m["RATE"])
    assert isclose(delta,pv([r["fcf"] for r in full["annual"][1:]])-row["fcf"]-stop,abs_tol=1e-7)
    return dict(年末退出净回收=stop, 立项时点净现值=values, 年末扩建相对退出=delta,
                年末最优选择=max(values,key=values.get))
cases = {}
for r in (0,.5,1):
    f=lambda t:decision(t,r)["年末扩建相对退出"]
    root=solve(f,0,.4)
    assert root is not None and abs(f(root))<1e-6
    cases[r] = dict(转单临界比例=root, 情景={t:decision(t,r) for t in (0,.1,.2)})
for t, target in [(0,-.12),(.2,-24)]:
    assert round(cases[.5]["情景"][t]["立项时点净现值"]["扩到三站"]/10000,2)==target
out["一年末决策_按账面回收率_元"]=cases
(HERE/"复算结果.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("通过。金额单位与口径见 README。")
