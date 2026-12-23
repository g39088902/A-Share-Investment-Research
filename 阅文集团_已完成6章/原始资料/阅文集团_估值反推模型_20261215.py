"""阅文第六章复算。Python 3.10+，运行后在同目录重建 JSON。只依赖标准库及前五章归档。"""
from pathlib import Path
from statistics import median
from math import ceil, isclose
import hashlib
import json

root = Path(__file__).resolve().parent
def read(part):
    return json.loads((root / f"阅文集团_{part}复算_20261215.json").read_text(encoding="utf-8"))

f, online, ip, cash, tx, init = map(read, ["利润与回款","在线阅读","IP改编","现金与回购","腾讯合作","立项"])
checks = []
def check(key, left, right):
    if not isclose(left, right, abs_tol=1e-7, rel_tol=1e-10):
        raise ValueError((key, left, right))
    checks.append(key)

out = {"截面":"2026-12-14，2026H1财务。金额亿元人民币，单价人民币，股数亿股，股价港元。预测全为条件测试。"}
sources = {
    "20260826_中文在线2026半年度报告.pdf":"https://static.cninfo.com.cn/finalpage/2026-08-26/1225504423.PDF",
    "20260827_掌阅科技2026半年度报告.pdf":"https://static.cninfo.com.cn/finalpage/2026-08-27/1225510832.PDF",
    "20260924_泡泡玛特2026中期报告.pdf":"https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0924/2026092400545_c.pdf",
}
sources.update({k:v['url'] for k,v in ip["原件"].items() if "华策" in k})
out["同行原件"] = {k:dict(url=v,sha256=hashlib.sha256((root/k).read_bytes()).hexdigest()) for k,v in sources.items()}
for name, v in ip["原件"].items():
    if "华策" in name:
        assert out["同行原件"][name]["sha256"] == v["sha256"]
peers = out['同行26H'] = {}
for k,values in {
    "掌阅pp12,148–149":[1783793670.53,613002054.27,1052090379.55,1108896945.96,-116528498.87],
    "中文在线pp21–22,142":[577936358.23,291390980.25,172961775.71,254151375.14,126801681.39],
    "阅文pp42,47,58":[3531388000,1739295000,698846000,1011398000,289373000]
}.items():
    rev,cost,ad,sales,ocf = values
    peers[k] = dict(收入成本推广销售费用经营净流入_元=values,推广占收=ad/rev,推广占毛利=ad/(rev-cost),销售费占收=sales/rev,毛利扣推广亿=(rev-cost-ad)/1e8)
peers["中文在线短剧及IP衍生品p22"] = dict(收入元=411260317.48,成本元=211311776.05,毛利率=1-211311776.05/411260317.48)
peers["华策pp41–42,45,49,115,138"] = dict(期初末应收收入销售收现经营净额元=[1474060170.58,1136698414.15,685497845.82,3150238193.93,-209694883.66],
    平均净应收天=(1474060170.58+1136698414.15)/2/685497845.82*181,影视预售增元=921792848.04-785439030.48,算力预收增元=424711233.99-101661786.60)
for k,x,y,c in [('泡泡玛特pp32,63,65',5472839,6101530,5207181),('阅文pp58,75',62112,85326,106799)]:
    peers[k] = dict(期初末存货成本千元=[x,y,c],天数=(x+y)/2/c*181)
check('实物天数',peers['阅文pp58,75']['天数'],ip['半年']['26H1']['实物净额周转天数'])

ttm = f["跨期结果"]["TTM"]
o = online["截至26H十二个月"]
raw = cash["输入"]
fx,price,issued = float(raw['每港元人民币']),float(raw['港元价格']),raw['发行']/1e8
cap = issued*fx*price
check('法定市值',cap,float(raw["市值"]))
post = cash["每股"]["截至14日"]
shares, stress = post["扣待注销"]/1e8, post["全行权"]/1e8
check('库存股',issued-shares,0.018)
cs = {k:float(cash["现金方案"][k]["截至14日"])/1e5 for k in ["中","仅普通","紧"]}
cs["含长存"]=cs["中"]+2212245/1e5
gates = {k:(cap-c)*.1 for k,c in cs.items()}
for k in ["中","紧","仅普通"]:
    check(k+'门槛',gates[k],float(cash["现金方案"][k]["门槛14日"]))
old = {k:float(v['零增长年现金流']['10%']) for k,v in init['认可比例'].items()}
out["行情"] = dict(单价=price,汇率=fx,法定股本=issued,扣待注销=shares,全行权=stress,法定市值=cap,经济市值=shares*price*fx,单列余额=cs,新门槛=gates,原门槛=old)
def da(k):
    return sum(k[t] for t in ["固折","摊销","使用权折旧"])
dep = (da(f['年度调节逐项']['25A'])+da(f['中报估算']['26H']['调节'])-da(f['中报估算']['25H']['调节']))/1e5
capex = (ttm['固定支出']+ttm['无形支出'])/1e5
lease,interest = ttm['租赁本金']/1e5,ttm['付息']/1e5
bridge = dep-capex-lease-interest
years = ['23A','24A','25A']
wc6 = sum(sum(a.values())-a['应收'] for k,a in f['年度营运七项'].items() if k in years)/3e5
div = median(f['实报及派生流量'][k]['收股息'] for k in years)/1e5
loss = median(f['实报及派生流量'][k]['金融减值'] for k in years)/1e5
mix = ip['十项组合']
types = list(mix)
unit_cost = [(a['成本']/9-a['投流']) for a in mix.values()]
media = [a['投流'] for a in mix.values()]
assert types==['短剧','AI漫剧','长剧']
tax,nci = .20,.02
def owner(before):
    return before-max(0,before)*nci
# 长剧按合同份额等价单位。短剧和漫剧采用组合平均结算额，非披露的片均数据。
def project(q,p,m):
    return {k:dict(交付当量=n,单项净额万=u,净收入=n*u/1e4,成本含搁置=n*c/1e4,投流=n*b*m/1e4,投流后=n*(u-c-b*m)/1e4) for k,n,u,c,b in zip(types,q,p,unit_cost,media)}
def totals(proj):
    return [sum(v[t] for v in proj.values()) for t in ['净收入','成本含搁置','投流','投流后']]
base = project([300,2400,24],[95,16,4000],1)
r0,c0,m0,z0 = totals(base)
left = o['IP及其他收入']/1e5-r0-3-1
left_gp = o['IP及其他毛利']/1e5-(r0-c0)-3*.38-.8
other_fee = (ttm['销售']+ttm['行政'])/1e5-m0
ad0,nonad,third = 1,o['两渠道余项']/1e5-1,o['第三方']/1e5
check('滚动收入',left+4+r0+ad0+nonad+third+o['阅读']/1e5,ttm['营收']/1e5)
check('滚动毛利',left_gp+1.94+r0-c0+o['在线毛利']/1e5,ttm['毛利']/1e5)
check('滚动两费后',left_gp+1.94+z0+o['在线毛利']/1e5-other_fee,ttm['两费后毛利']/1e5)
out['校准'] = dict(模拟分配=base,其他IP收入=left,其他IP毛利=left_gp,非项目两费=other_fee,折摊=dep,资本开支=capex,租赁本金=lease,利息=interest,净调整=bridge,六项营运均值=wc6,股息中位=div,信用损失中位=loss,现金税率=tax,正现金少数分流=nci,第三方=third,非广告余项=nonad)
# 每行按 26H2、27、28、29 排列，除交付量外的流量参数按年率，H2 乘半。
periods = ['26H2','27','28','29']
assumptions = {
 '承压':dict(付费万=[780,730,690,650],客单=[33,33,33,33],在线毛利率=[.51,.50,.49,.48],广告=[.9,.8,.75,.7],
    交付=[[160,1250,9],[320,2600,18],[330,2700,19],[340,2800,20]],单价万=[[88,15,3700],[85,14,3600],[83,14,3600],[82,14,3600]],
    投流倍=[1.15,1.25,1.30,1.35],自营=[3,3,2.9,2.8],授权=[1,.95,.9,.85],其他IP倍=[.98,.96,.94,.92],余费倍=[.99,.97,.94,.92],
    项目天=[145,165,180,180],其余天=[74,80,85,90],其他营运年额=-1,股息=1.5,信用损失=ttm['金融减值']/1e5,单列='紧'),
 '延续':dict(付费万=[820,800,780,760],客单=[34,34,34.5,35],在线毛利率=[.525,.525,.525,.525],广告=[1,1,1,1],
    交付=[[170,1400,13],[350,3000,24],[370,3200,24],[390,3400,24]],单价万=[[95,16,4000]]*4,
    投流倍=[1,1,1,1],自营=[3.2,3.4,3.6,3.8],授权=[1,1.1,1.2,1.3],其他IP倍=[1,1,1,1],余费倍=[1,1,1,1],
    项目天=[120]*4,其余天=[62]*4,其他营运年额=wc6,股息=div,信用损失=loss,单列='中'),
 '改善':dict(付费万=[850,880,920,950],客单=[34,35,35.5,36],在线毛利率=[.53,.54,.55,.56],广告=[1.1,1.2,1.3,1.4],
    交付=[[180,1450,14],[400,3400,26],[450,3900,28],[500,4500,30]],单价万=[[99,17,4100],[105,18,4200],[108,19,4300],[110,20,4400]],
    投流倍=[1,.98,.95,.95],自营=[3.4,4,4.7,5.5],授权=[1.1,1.3,1.6,2],其他IP倍=[1,1.02,1.04,1.06],余费倍=[1.01,1.04,1.07,1.10],
    项目天=[110,100,90,80],其余天=[59,55,52,50],其他营运年额=0,股息=ttm['收股息']/1e5,信用损失=.35,单列='含长存')
}
out['输入'] = assumptions
def make(case):
    a=assumptions[case]
    opening=f['余额']['26H']['应收']/1e5
    balance=cs[a['单列']]
    records=[]
    for i,period in enumerate(periods):
        h=.5 if not i else 1
        def at(key):
            return a[key][i]
        proj=project(at('交付'),at('单价万'),at('投流倍'))
        pr,pc,pm,z=totals(proj)
        paid=at('付费万')*at('客单')*12*h/1e4
        web=paid+(at('广告')+nonad+third)*h
        wg=web*at('在线毛利率')
        rest=at('其他IP倍')*h
        selfsale,lic=at('自营')*h,at('授权')*h
        ips=pr+selfsale+lic+left*rest
        ig=pr-pc+selfsale*.38+lic*.80+left_gp*rest
        rev,gp=ips+web,ig+wg
        fee=other_fee*at('余费倍')*h
        core=gp-pm-fee
        ebit=core-a['信用损失']*h
        paytax=max(0,ebit)*tax
        normal=ebit-paytax+(bridge+a['股息'])*h
        # 期末净应收由当期销售速度估计，锁定后只扣差额。按资产存量计，损失保留一次。
        par=pr/h*at('项目天')/365
        otherar=(rev-pr)/h*at('其余天')/365
        end=par+otherar
        release=opening-end
        wc=a['其他营运年额']*h
        before=normal+release+wc
        flow=owner(before)
        balance+=flow
        records.append(dict(期间=period,阅读=paid,广告=at('广告')*h,余项非广告=nonad*h,第三方=third*h,在线收入=web,在线毛利=wg,
            改编=proj,项目收入=pr,项目投流=pm,项目投流后=z,自营=selfsale,授权=lic,其他IP=left*rest,IP收入=ips,IP毛利=ig,
            收入=rev,毛利=gp,余费=fee,两费后=core,信用损失=a['信用损失']*h,税前=ebit,税=paytax,折摊减再投资租息=bridge*h,股息=a['股息']*h,
            期初应收=opening,项目应收=par,其他应收=otherar,期末应收=end,期末等价天=end*365*h/rev,应收释放=release,
            其他营运=wc,归母前正常=normal,少数分流=before-flow,归母现金=flow,正常归母=owner(normal),每股现金元=flow/shares,留存后余量=balance))
        label=case+period
        check(label+'经营',core,wg+z+selfsale*.38+lic*.8+left_gp*rest-fee)
        check(label+'应收',opening-end,release)
        check(label+'现金',flow,core-paytax+(dep-capex-lease-interest+a['股息']-a['信用损失'])*h+wc+opening-end-max(0,before)*nci)
        opening=end
    check(case+'现金累计',balance,cs[a['单列']]+sum(v['归母现金'] for v in records))
    check(case+'应收累计',sum(v['应收释放'] for v in records),15.50012-opening)
    return records
models=out['模型']={k:make(k) for k in assumptions}
def value(case,r=.10,g=0,c=None):
    rows=models[case]
    if c is None:
        c=cs[assumptions[case]['单列']]
    stub=17/365
    flows=[v['归母现金']/(1+r)**(i+stub) for i,v in enumerate(rows)]
    steady=rows[-1]['正常归母']
    tv=steady*(1+g)/(r-g)/(1+r)**(3+stub) if steady>0 else 0
    pv=c+sum(flows)+tv
    required=(shares*fx*price-c-sum(flows))*(1+r)**(3+stub)*(r-g)
    return dict(单列=c,明确期现值=flows,合计现值=sum(flows),终值现值=tv,终值占权益=tv/pv if pv>0 else None,
        净现值含现金=pv,每股港元=max(pv,0)/shares/fx,全行权港元=max(pv,0)/stress/fx,无终值港元=max(c+sum(flows),0)/shares/fx,
        反推2030现金=required,长稳态=steady)
out['估值']={k:{str(r):value(k,r) for r in [.08,.1,.12]} for k in assumptions}
out['固定中档']={k:value(k,c=cs['中']) for k in assumptions}
out['终值敏感度']={k:{str(g):value(k,g=g) for g in [-.02,0,.02]} for k in ['延续','改善']}
# 压力情景下另测买满，12月14日之后的所有成交假定按20.60，费用略。
spend=(int(raw['计划港元'])-post['港元'])/1e8
out['承压用足'] = dict(余款港元亿=spend,扣款后股数=shares-int(spend*1e8/price)/1e8,现金成本=spend*fx,
    逐期留存=[x['留存后余量']-spend*fx for x in models['承压']])
out['反推']={}
for case in ['延续','改善']:
    a=assumptions[case]
    v=models[case][-1]
    marginal=a['客单'][-1]*12/1e4*a['在线毛利率'][-1]*(1-tax)*(1-nci)
    out['反推'][case]={}
    for k,target in {**gates,**{'立项'+j:n for j,n in old.items()}}.items():
        gap=target-v['正常归母']
        users=a['付费万'][-1]+gap/marginal
        proj=v['项目投流后']+gap/(1-tax)/(1-nci)
        end=v['期初应收']+v['归母前正常']+v['其他营运']-target/(1-nci)
        pdays=(end-v['其他应收'])*365/v['项目收入']
        days=end*365/v['收入']
        check(case+k+'人数反代',v['正常归母']+(users-a['付费万'][-1])*marginal,target)
        check(case+k+'项目反代',v['正常归母']+(proj-v['项目投流后'])*(1-tax)*(1-nci),target)
        check(case+k+'账期反代',owner(v['归母前正常']+v['其他营运']+v['期初应收']-pdays*v['项目收入']/365-v['其他应收']),target)
        out['反推'][case][k]=dict(年门槛=target,稳态付费万=users,稳态投流后=proj,稳态贡献率=proj/v['项目收入'],
            额外每项100万=ceil(max(0,proj-v['项目投流后'])*100),当年末应收上限=end,集团天=days,项目天_负数无解=pdays)
hist=out['历史']={}
for k,b in f['年度桥'].items():
    x=f['实报及派生流量'][k]
    y=online['报告期'][k]
    ar=f['余额'][k]['应收']
    proxy=(x['FCF']-x['付息']+x['收股息'])/1e5
    hist[k]=dict(付费万=y['MPU']*100,客单=y['ARPU'],期末应收天=ar*365/x['营收'],两费后=x['两费后毛利']/1e5,
        IP及其他毛利=y['IP及其他毛利']/1e5,合并代理=proxy,扣营运变动与股酬=proxy-(b['营运变动']+x['股份酬金'])/1e5)
# 独立分部校验。历史毛利率中位，费用按收入分摊，稳态零增长。
h=[online['报告期'][k] for k in years]
wgm=median(z['在线毛利']/z['在线收入'] for z in h)
igm=median(z['IP及其他毛利']/z['IP及其他收入'] for z in h)
burden=median((x['销售']+x['行政'])/x['营收'] for x in [f['实报及派生流量'][k] for k in years])
out['分部校验']={}
for k in ['延续','改善']:
    v=models[k][-1]
    # 按收入分摊两费、信用损失、折摊减再投资租息，股息另列。
    def part(rev,gm):
        return (rev*(gm-burden)-assumptions[k]['信用损失']*rev/v['收入'])*(1-tax)+bridge*rev/v['收入']
    w=part(v['在线收入'],wgm)
    i=part(v['IP收入'],igm)
    check(k+'分部税前为正',min(w,i)>=0,1)
    def sop(r):
        pieces=[w*(1-nci)/.10,i*(1-nci)/r,assumptions[k]['股息']*(1-nci)/.10]
        s=value(k,c=cs['中'])
        pv=cs['中']+s['合计现值']+sum(pieces)/1.1**(3+17/365)
        return dict(期末分部值=pieces,每股港元=pv/shares/fx)
    out['分部校验'][k]=dict(在线毛利率=wgm,IP毛利率=igm,两费率=burden,全10=sop(.1),IP12=sop(.12))
v=models['改善'][-1]
best=value('改善',c=cs['中'])
extra=shares*fx*price-best['净现值含现金']
k=(1-tax)*(1-nci)
s=out['敏感度'] = dict(改善中档补现金=extra,改善中档2030补流量=best['反推2030现金']-best['长稳态'],
    需单列现金=cs['中']+extra,需计长存比例=extra/22.12245,全部长存改善缓冲=best['长稳态']-value('改善')['反推2030现金'],
    改善少付费100万=36*12*.01*.56*k,改善少毛利1点=v['收入']*.01*k,改善项目投流贵10=v['项目投流']*.1*k,
    改善回款慢30天一次=v['项目收入']*30/365*(1-nci),改善少股息=(assumptions['改善']['股息']-div)*(1-nci),
    同系晚30天一次=tx['期间']['数据']['26六月TTM'][1]/1e5*30/365,
    九月广告流量减10=tx['敏感度']['新安排流量减10%']/1e5,九月流量单价各减10=tx['敏感度']['流量及每次收益各减10%']/1e5,
    九月推广贵10=tx['框架']['推广付'][3]/1e5*.1,
    紧档耗用=cs['紧']-models['承压'][-1]['留存后余量'])
check('腾讯交叉',s['九月推广贵10']+s['九月流量单价各减10'],tx['敏感度']['合并前两项及单价冲击']/1e5)
for case in ['延续','改善']:
    v=models[case][-1]
    a=assumptions[case]
    s[case+'单项保本万']=[c+b*a['投流倍'][-1] for c,b in zip(unit_cost,media)]
    s[case+'改普通档后投流后']=totals(project(a['交付'][-1],[z['普通'] for z in mix.values()],a['投流倍'][-1]))[-1]
    # 仅终局变化，预测期不回写
    s[case+'股息归零终局每股']=(value(case)['净现值含现金']-a['股息']*(1-nci)/.1/1.1**(3+17/365))/shares/fx
    s[case+'中档费用率回归TTM每股']=(value(case,c=cs['中'])['净现值含现金']-
        (v['收入']*(ttm['销售']+ttm['行政'])/ttm['营收']-v['余费']-v['项目投流'])*k/.1/1.1**(3+17/365))/shares/fx
    for scenario in [value(case),value(case,c=cs['中'])]:
        check(case+'反推2030'+str(scenario['单列']),scenario['单列']+scenario['合计现值']+scenario['反推2030现金']/.1/1.1**(3+17/365),shares*price*fx)
# 只改一个假设的交叉检验。分部毛利中位数不等于项目结算中位数。
for case in ['延续','改善']:
    v=models[case][-1]
    core=v['两费后']
    c=cs['中']
    basepv=value(case,c=c)['净现值含现金']
    rate=(v['项目投流']+v['余费'])/v['收入']
    long=cs['含长存']-c
    test=s[case+'单项变化'] = dict(两费率=rate,两费率滚动=(ttm['销售']+ttm['行政'])/ttm['营收'],
        现金不计=value(case,c=0)['每股港元'],只计普通=value(case,c=cs['仅普通'])['每股港元'],
        长存两年后回收九成=value(case,c=c+long*.9/1.1**2)['每股港元'],
        现金上划损失一成=value(case,c=c*.9)['每股港元'],终局项目全收现当年=owner(v['归母前正常']+v['其他营运']+v['期初应收']-v['其他应收']))
    test['两费率上限']=rate+(value(case,c=c)['长稳态']-value(case,c=c)['反推2030现金'])/k/v['收入']
    test['仅改终局IP毛利至五期中位港元']=(basepv+(median(x['分部毛利率'] for x in ip['半年'].values())*v['IP收入']-v['IP毛利'])*k/.1/1.1**(3+17/365))/shares/fx
    # 恢复已披露同期收入与毛利，再核对 26H2 接入后的全年。
    actual=f['实报及派生流量']['26H']
    test['26全年收入毛利两费后']=[actual[x]/1e5+models[case][0][y] for x,y in [('营收','收入'),('毛利','毛利'),('两费后毛利','两费后')]]
    check(case+'费用率阈值',basepv+(rate-test['两费率上限'])*v['收入']*k/.1/1.1**(3+17/365),shares*price*fx)
for case in assumptions:
    for rate,r in out['估值'][case].items():
        check(case+rate+'现值',r['净现值含现金'],r['单列']+sum(r['明确期现值'])+r['终值现值'])
v=models['承压'][-1]
s['承压2029可回收余额测试']=[0,v['留存后余量'],v['留存后余量']+cs['含长存']-cs['仅普通']]
s['改善2029每类减少最高单项后']={n:t['投流后']-(mix[n]['成功']-unit_cost[i]-media[i]*.95)/1e4 for i,(n,t) in enumerate(models['改善'][-1]['改编'].items())}
out['核对通过数']=len(checks)
out['核对']=checks
def clean(x):
    if isinstance(x,dict):
        return {k:clean(v) for k,v in x.items()}
    if isinstance(x,list):
        return [clean(v) for v in x]
    return round(x,10) if isinstance(x,float) else x
dest=root/'阅文集团_估值反推复算_20261215.json'
dest.write_text(json.dumps(clean(out),ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(dest,len(checks))
