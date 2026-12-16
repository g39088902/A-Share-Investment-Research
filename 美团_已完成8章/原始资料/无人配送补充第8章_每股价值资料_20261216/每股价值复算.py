"""美团补充第8章，Python 3.10+ 标准库。单位为亿元、亿单、人民币元/单，股价为港元。"""
import json
import runpy
from pathlib import Path
from math import isclose

HERE = Path(__file__).resolve().parent
ch4 = runpy.run_path(str(HERE.parent / "无人配送补充第4章_四层回报模型_20261216.py"))
prior = json.loads((HERE.parent / "港股通估值与股东回报复算数据_20261204.json").read_text("utf8"))
scenarios = prior["module_d_sotp_and_cross_check"]["scenarios"]
A, B, FX, PRICE = 579152986, 5596360975, .85608, 70.45
SHARES = (A+B)/1e8
H = SHARES*FX
R, TAX = .10, .25
checks = []


def check(name, passed):
    if not passed:
        raise ValueError(name)
    checks.append(name)


def corporate():
    # 2026Q3 第21–22页，人民币千元。受限制现金仅用于计算未隔离的交易备付款。
    cash = (104143179+53384193-25091100-8660550-45544919-584002-5094234-2992730
            -(28927283+12647101-27156258))/1e5
    check("净现金", round(cash, 2) == 551.42)
    bridge = {}
    for key, case in scenarios.items():
        p, a = case["assumptions"], case["path_a"]
        net = 1-p["eff_tax_pct"]/100
        assets = round(cash, 2)-p["dingdong_cash_outflow_yi"]+a["revalued_eq_pool_yi"]
        op = net*sum(p[x+"_op_yi"]*p[x+("_ev_nopat_mult" if x!="unalloc" else "_mult")]
                     for x in ("ih","dl","unalloc"))+p["sbc_cost_yi"]*p["sbc_mult"]+p["ni_ev_yi"]
        b = ((p["ih_op_yi"]+p["dl_op_yi"]+p["unalloc_op_yi"]+p["ni_steady_op_path_b_yi"])
             *net+p["sbc_cost_yi"])*p["path_b_pe_mult"]
        for label, amount in (("path_a",op),("path_b",b)):
            check(key+label, abs(amount+assets-case[label]["total_equity_value_cny_yi"]) < .011)
        bridge[key] = dict(分部经营=op,整体经营=b,非经营=assets,分部每股=(op+assets)/H,整体每股=(b+assets)/H)
    base = bridge["base"]
    def margin(premium):
        return (((PRICE-premium)*H-base["非经营"])/11.5+68)/.875/3000+120/3000
    return dict(日期="2026-12-15",股本亿=SHARES,港元兑人民币=FX,港元收盘=PRICE,每港元权益=H,
                市值=PRICE*H,净现金=cash,估值=bridge,每股溢价反推核心利润率={p:margin(p) for p in (0,1,3,5)},
                已回购待销后每股=base["分部每股"]*SHARES/(SHARES-.029248),
                股权池下修两成=base["分部每股"]-.2*460.87/H,一百分点影响=30*.875*11.5/H)


def winddown():
    # 现金及受限、理财、投资、应收及存货、两类预付、固定资产、无形资产、递延所得税资产
    assets = [104143179+27156258,53384193+76995,28306102+14543557+24991866,
              3979063+5514878,1975441+29786701,45040278,30065195,4394079]
    check("资产合计",sum(assets)==373357785)
    out = {}
    for name,rates,fees,years in [
        ("急售",[1,.95,.30,.40,.10,.10,0,0],250,2),
        ("有序",[1,.99,.60,.75,.40,.35,.05,0],130,1)]:
        recovery = sum(x*y for x,y in zip(assets,rates))/1e5
        balance = recovery-2095.73353-fees
        out[name] = dict(回收率=rates,回收=recovery,额外费用=fees,年数=years,余额=balance,
                         每股=max(0,balance)/(1+R)**years/H)
    return out


def pilot(transfer, extra, stop=False, rate=R, reuse=0):
    # 原址与推广区分离。共同基线用 extra 从真正替代的订单扣除。
    rows = ch4["project"](transfer=transfer, variable=2.2-extra, rate=rate)["annual"]
    flows = [row["fcf"] for row in rows]
    if stop:
        flows = [flows[0],rows[1]["ebitda"]+22000+reuse]
    return dict(元现金流=flows,万元现值=sum(v/(1+rate)**t for t,v in enumerate(flows))/1e4)


# 2030、2035 可覆盖存量，渗透，抢单/替代，新需求/替代，额外留存，含爬坡的经营年数
cases = {
    "区域混合": (4,12,.10,.20,.02,.03,.25,9),
    "跨城规模": (20,80,.15,.40,.05,.05,.60,15),
    "第三方主导": (30,100,.20,.50,.02,.02,0,12),
    "需求突破": (20,80,.15,.40,.10,.50,.60,20),
}
throughput = 138*330
fixed = (54750+72000/3)/throughput
drag = (3000-3*138)*(25/4.975-5)/(3*138)
K = 60000/throughput
OVERLAP = 39/300


def rollout(name, rate=R, years=None, scale=1, keep=None, overlap=OVERLAP, lag=0,
            price=4.2, tax=TAX, cost_factor=1, pilot_pv=None, net_shift=0, matched=False,
            daily=138, annual_rd=0):
    c0,c1,p0,p1,win,new,retained,life = cases["跨城规模" if matched else name]
    life = years or life
    external = name=="第三方主导"
    retained = retained if keep is None else keep
    # 自建的固定付现和少拼单已摊至每一笔，外购合同包干。新增两类均从履约前贡献起算。
    ratio = 138/daily
    cost = price+.10 if external else 2.30+fixed*ratio-retained
    penalty = (3000-3*daily)*(25/4.975-5)/(3*daily)
    save = 5-cost-penalty-overlap
    gain = 4.5-cost
    cap,wc,start,close = ((.12,.03,.05,.01) if external else
                          (K,5000/throughput,12000/throughput,3000/throughput))
    if not external:
        cap,wc,start,close = (x*ratio for x in (cap,wc,start,close))
    cap *= cost_factor
    # 2028年末付首批，2029年量为2030的一半。2030–35线性插值覆盖池与渗透率。
    def volume(t):
        if not 1 <= t <= life:
            return 0,0,0
        alpha = min(1,max(0,(t-2)/5))
        cover = scale*(c0+(c1-c0)*alpha)*(.5 if t==1 else 1)
        pen = p0+(p1-p0)*alpha
        return cover,pen,cover*pen
    active,loss,rows,additions = 0,0,[],{}
    for t in range(life+1):
        pool,pen,q = volume(t)
        year = 2028+lag+t
        total = q*(1+win+new)
        check(f"{name}{year}容量",isclose(active,total,abs_tol=1e-8))
        next_total = volume(t+1)[2]*(1+win+new)
        add = max(0,next_total-total)
        renew = additions.get(t-3,0) if t<life else 0
        additions[t] = add+renew
        # 各批设备满三年等额更新。末年按剩余账面一半处置，未计处置损失抵税。
        salvage = sum(additions.get(t-age,0)*cap*(3-age)/3*.5 for age in (1,2)) if t==life else 0
        shutdown = total*close if t==life else 0
        setup,dep,dwc = add*start,total*cap/3,(next_total-total)*wc
        rd = annual_rd if t else 0
        operating = q*(save+(win+new)*gain+net_shift)-rd
        taxable = operating-dep-setup-shutdown-loss
        loss,cash_tax = max(0,-taxable),max(0,taxable)*tax
        fcf = operating-setup-(add+renew)*cap-dwc-cash_tax+salvage-shutdown
        rows.append(dict(年=year,可覆盖=pool,渗透率=pen,替代=q,抢单=q*win,新需求=q*new,总量=total,
                         存量节约=q*save,抢单贡献=q*win*gain,新需贡献=q*new*gain,经营现金差=operating,
                         另增研发=rd,开办=setup,扩建=add*cap,更新=renew*cap,营运增量=dwc,折旧=dep,税损余额=loss,
                         现金税=cash_tax,回收=salvage,拆撤=shutdown,FCF=fcf,现值=fcf/(1+rate)**(year-2026)))
        active = next_total
    check(name+"营运释放",abs(sum(row["营运增量"] for row in rows))<1e-8)
    if pilot_pv is None:
        pilot_pv = pilot(0,-overlap,rate=rate)["万元现值"]/1e4
    value = sum(row["现值"] for row in rows)+pilot_pv
    return dict(存量留存=save,增量单均=gain,年数=life,试点现值=pilot_pv,权益增量=value,
                站均日单=daily,推广峰值资金占用=-min(sum(x["FCF"] for x in rows[:i]) for i in range(len(rows)+1)),
                每股=value/H,累计资本支出=sum(x["扩建"]+x["更新"] for x in rows),逐年=rows)


def threshold(f,target,lo=-2,hi=6):
    check("解区间",f(lo)<target<f(hi))
    for _ in range(60):
        mid = (lo+hi)/2
        if f(mid)<target:
            lo=mid
        else:
            hi=mid
    check("门槛回代",abs(f(mid)-target)<1e-8)
    return mid


def run():
    check("股本", A+B==6175513961)
    main = corporate()
    liq = winddown()
    stop = pilot(.2,-OVERLAP,True)
    early = pilot(0,-OVERLAP)
    good = pilot(0,.60-OVERLAP)
    pilot0 = early["万元现值"]/1e4
    failed = stop["万元现值"]/1e4
    check("第4章复原", round(pilot(0,0)["万元现值"],2)==-.12)
    check("第7章复原", round(pilot(.2,.6)["万元现值"],2)==-1.38)
    pv2 = early["元现金流"][:3]
    pv2[-1] += 56000
    stop2 = sum(v/(1+R)**t for t,v in enumerate(pv2))/1e4
    trial = dict(试点退出=stop,原址六年=early,改善后六年=good,第二年末退出万元现值=stop2,
                 技术转用一万元后退出=pilot(.2,-OVERLAP,True,reuse=10000),
                 双分支试点保本率=-stop["万元现值"]/(good["万元现值"]-stop["万元现值"]),
                 原址保本所需另留=threshold(lambda e:pilot(0,e-OVERLAP)["万元现值"],0),
                 一年末扩建转单临界=threshold(lambda t:pilot(t,-OVERLAP,True)["万元现值"]-
                                        pilot(t,-OVERLAP)["万元现值"],0,0,.4))
    data = {n:rollout(n) for n in cases}
    cross = data["跨城规模"]
    def value(**kw):
        return rollout("跨城规模",**kw)["每股"]
    # 终年不再更新，退出有残值。每延一年均重新估计，而非套固定年金。
    terms = {t:value(years=t) for t in range(7,61)}
    reverse = {}
    for p in (1,3,5):
        factor = (p*H-pilot0)/(cross["权益增量"]-pilot0)
        check("同比例扩容回代",isclose(value(scale=factor),p))
        shift = threshold(lambda z:value(net_shift=z),p)
        reverse[p] = dict(所需权益=p*H,替代单=32*factor,总单=35.2*factor,所需覆盖=80*factor,
                          仅改存量每单留存=cross["存量留存"]+shift,
                          最早经营年数=next((t for t,v in terms.items() if v>=p),None),
                          两分支成功门槛=(p*H-failed)/(cross["权益增量"]-failed))
    # 维持相同订单路径，改变承运合同和接入投入。
    compare = rollout("第三方主导", matched=True)
    parity = threshold(lambda v:-rollout("第三方主导",matched=True,price=v)["每股"],
                       -cross["每股"],3,6)
    sensitivity = dict(折现率={r:value(rate=r) for r in (.08,.10,.12,.15)},
                       设备造价系数={k:value(cost_factor=k) for k in (.8,1,1.2)},
                       固定总量站均日单={k:value(daily=k) for k in (110.4,120,130,138,150)},
                       一港元所需日单=threshold(lambda x:value(daily=x),1,100,170),
                       推广保本日单=threshold(lambda x:value(daily=x),0,100,170),
                       一港元所需另留=threshold(lambda x:value(keep=x),1,0,1),
                       一港元容许年增研发=threshold(lambda x:-value(annual_rd=x),-1,0,10),
                       年增研发={k:value(annual_rd=k) for k in (1,3,5)},
                       基线重叠元={k:value(overlap=k) for k in (0,.13,.26)},
                       竞争追平={k:value(keep=k) for k in (0,.05,.15,.25,.6)},
                       外包同量同年限=compare["每股"],外包无差别报价=parity,
                       暂停两年同终点=value(lag=2,years=13),延后两年同寿命=value(lag=2),
                       更换税率=value(tax=.125),稀释后增量=cross["每股"]*SHARES/
                       (SHARES+(10465212+56988638+123514244)/1e8),经营年数=terms)
    # 用存量单的经营留存作横轴，新增单经济性不变。纵轴是稳态替代量。
    xs = [.40,.70,1.00,cross["存量留存"],1.60,2.00]
    grid = {q:[value(scale=q/32,net_shift=x-cross["存量留存"]) for x in xs]
            for q in (8,16,32,48,64,80)}
    check("图表中心",isclose(grid[32][3],cross["每股"]))
    check("资本与现金流",all(abs(sum(x["FCF"]/(1+R)**(x["年"]-2026)
                          for x in s["逐年"])+pilot0-s["权益增量"])<1e-8 for s in data.values()))
    out = dict(持续经营=main,退出清算=liq,先导试验=trial,
               情景参数顺序="2030与2035覆盖、两期渗透、抢单和新需求相对替代单比、额外留存、年数",
               条件假设=cases,推广站点=dict(单站年单=throughput,每单固定付现=fixed,少拼单=drag,单位年产能资本=K),
               拓展区=data,反推=reverse,敏感性=sensitivity,图横轴=xs,图数据=grid,检查次数=len(checks))
    (HERE/"复算结果.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    chart(grid,xs)
    print("校验通过",len(checks))


def chart(grid,xs):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="604" viewBox="0 0 960 604">',
           '<rect width="960" height="604" fill="#f8fafc"/>',
           '<g font-family="Microsoft YaHei, PingFang SC, sans-serif">']
    def label(x,y,s,size=18,color="#15344c",align="middle",weight=400):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{color}">{s}</text>')
    label(34,49,"每单多留多少，才能多值 1 港元？",30,align="start",weight=700)
    label(34,87,"格内为增量现值（港元/股）   ·   跨城履约 15 年   ·   折现率 10%   ·   新增订单随替代量同比例变化",17,align="start")
    label(550,137,"每笔存量订单的税前现金节约（元，扣更新投资前）",19,weight=600)
    label(95,150,"稳态替代量",17)
    label(95,175,"（亿单/年）",16)
    for i,x in enumerate(xs):
        label(245+i*124,176,f"{x:.3f}" if i==3 else f"{x:.2f}",18)
    for j,(q,values) in enumerate(grid.items()):
        y=193+j*53
        label(95,y+32,str(q),20,weight=600)
        for i,v in enumerate(values):
            color = ("#f6d5bd" if v<0 else "#e2edf2" if v<1 else "#9bd5c8" if v<3
                     else "#226962" if v<5 else "#123951")
            stroke = "#ca5b0d" if q==32 and i==3 else "none"
            svg.append(f'<rect x="{186+i*124}" y="{y}" width="118" height="47" rx="5" '
                       f'fill="{color}" stroke="{stroke}" stroke-width="3"/>')
            label(245+i*124,y+31,f"{v:.2f}",20,"white" if v>=3 else "#123951",weight=600)
    label(34,550,"橙框为跨城情景。底色分界为 0、1、3、5 港元，按未舍入值划分。",17,align="start")
    label(34,580,"横向仅调整存量单，纵向同步增加设备与营运资金。每格均重算逐年税费、更新与退出。",16,align="start")
    (HERE/"敏感性.svg").write_text("\n".join(svg+["</g></svg>"])+"\n",encoding="utf8")


if __name__=="__main__":
    run()
