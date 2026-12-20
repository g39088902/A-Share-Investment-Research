"""海底捞第三章。Python 3 + PyMuPDF。金额默认为人民币千元，现金支出按正数录入。"""
from decimal import Decimal as D, getcontext
from pathlib import Path
import hashlib
import json
import re
import pymupdf

getcontext().prec = 32
root = Path(__file__).resolve().parent
sources, checks, docs = {}, [], {}
Y = D(100000)


def verify(label, left, right):
    if left != right:
        raise ValueError(f"{label}: {left} != {right}")
    checks.append(label)


def page(code, number, *items):
    """核对印刷页的数字或词组。表头、符号与列序由人工核读。"""
    if code not in docs:
        f, = root.glob('20' + code + '*.pdf')
        docs[code] = pymupdf.open(f)
        sources[code] = dict(file=f.name, sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                             pages=len(docs[code]), evidence={})
    offset = 2 if code == '261120' else 0 if code in ('260114', '260825_2026年中期股息') else 1
    s = docs[code][number + offset - 1].get_text()
    for x in items:
        token = f'{abs(x):,}' if isinstance(x, int) else x
        hit = (re.search(r'(?<![0-9,])' + re.escape(token) + r'(?![0-9,])', s)
               if isinstance(x, int) else token in ''.join(s.split()))
        verify(f"{code} p.{number} {token}", bool(hit), True)
    sources[code]['evidence'].setdefault(number, []).extend(items)


# 日期代号取文件名前缀。原表空白或破折号记零。
fields = 'ocf ppe intangible land lease interest bankIncome otherIncome paid'.split()
rows = [
    ('FY21', '220426', 230, [3806125,4429589,39718,0,969890,210191,9402,5185,92781]),
    ('FY22', '230426', 249, [6152295,825055,22406,0,1067553,205391,105275,562,0]),
    ('FY23', '240425', 284, [9000350,452410,8168,170154,880634,87793,205605,11681,553798]),
    ('FY24', '250424', 148, [7634465,1299048,10131,0,891815,55331,237598,74594,6071486]),
    ('FY25', '260424_2025年年度', 158, [5664189,1672555,14282,61538,1023766,50097,151272,40529,4133303]),
    ('25H1', '260922', 55, [2626232,726367,6001,68748,500807,26511,62737,5559,2530324]),
    ('26H1', '260922', 55, [2281078,777565,11227,5271,433944,5953,47369,53795,1804354])
]
a, h, c = rows[4][1], '260922', '261120'
cf = {}
for period, code, p, data in rows:
    for j, v in enumerate(data):
        if v:
            page(code, p + [int(code==h),1,1,1,2,2,1,1,2][j], v)
    cf[period] = dict(zip(fields, map(D, data)))
page('230426', 318, 456396000,29947000)
page('230426', 251, 650025)
page(a,251,3997522,1023766,186028,840283,493561,3506506,49280,301183)
page(a,222,1227343,1017894,9644,120834,11152,114927,61538)
page(a,223,1096865,63325,430910,584702,17928)
page(h,65,76369,91179,126547)
page(h,66,62531,2686,90000000,'5%')
verify('FY25 租赁负债',3997522-1023766+186028+840283-493561,3506506)
verify('FY25 融资表与借款及利息',400000-98000-50097,301183-49280)
verify('FY25 租赁总付现',1096865+120834+9644,1227343)
verify('FY24 租赁总付现',891815+11152+114927,1017894)
verify('FY25 固定付款待解释差额',1096865-1023766-61538,11561)
for key in fields:
    cf.setdefault('25H2', {})[key] = cf['FY25'][key] - cf['25H1'][key]
    cf.setdefault('TTM', {})[key] = cf['25H2'][key] + cf['26H1'][key]
for period, r in cf.items():
    r['capex'] = r['ppe'] + r['intangible'] + r['land']
    r['strict'] = r['ocf'] - r['capex'] - r['lease'] - r['interest']
    r['plusInterest'] = r['strict'] + r['bankIncome'] + r['otherIncome']
    if period in ['25H2','TTM']:
        for k in ('capex','strict','plusInterest'):
            verify(period+k,r[k],cf['FY25'][k]-cf['25H1'][k]+(cf['26H1'][k] if period=='TTM' else 0))
t = cf['TTM']
for p, amounts in [(69,[660417,1874815]),(75,[242155,359303,1225761,1414251]),(79,[748174,648017])]:
    page(h,p,*amounts)
page('250922',68,680287)
page('250922',76,110963)
page(a,240,359303,157043)
page(a,218,1383163,1874815)
ppe = {}
for k, additions, start, end in [('FY25',1874815,157043,359303),('25H1',680287,157043,110963),
                                  ('26H1',660417,359303,242155),('TTM',1874815-680287+660417,110963,242155)]:
    verify(k+' 装修应付桥',additions+start-end,cf[k]['ppe'])
    ppe[k] = dict(additions=additions,start=start,end=end,paid=cf[k]['ppe'])
wc = {}
for period, before, movements, gross, tax in [
    ('25H1',3539434,[159129,354534,-19428,-34823,-212851,-36948,-7274,-1488,-73825],3666460,1040228),
    ('26H1',3514838,[-92258,163987,-7578,5511,-242298,-273338,-219,-28307,170457],3210795,929717),
    ('FY25',7591365,[-16263,43133,-23023,-4754,114299,-150944,-16901,-42633,-18691],7475588,1811399)]:
    src, pn = (a,158) if period=='FY25' else (h,55)
    page(src,pn,before,*movements)
    page(src,158 if src==a else 56,gross,tax)
    verify(period+' 经营所得',before+sum(movements),gross)
    verify(period+' 税后',gross-tax,cf[period]['ocf'])
    wc[period] = dict(before=before, **dict(zip('inventory receivable deposits dueFrom tradePay otherPay provisions contracts dueTo'.split(),movements)),change=sum(movements),tax=tax)
wc['TTM'] = {k:wc['FY25'][k]-wc['25H1'][k]+wc['26H1'][k] for k in wc['FY25']}
verify('TTM OCF',wc['TTM']['before']+wc['TTM']['change']-wc['TTM']['tax'],t['ocf'])
page(h,31,5574000000)
page(h,37,158521660)
page(h,50,1766871,1758525)
page(a,152,4049824,4708084)
page(a,215,1934312,1666754,4061454,2525361,2922)
page(h,67,1815816,2079544000,2041635000,1589000,1158000)
page('260825_2026年中期股息',1,'0.377','2026年9月23日')
price, fx, shares, net = D('10.190'), D('0.85591'), D(5574000000-158521660), D(4049824-1758525+1766871)
for dps, amount in [('.384',2079544),('.377',2041635)]:
    verify('股息千港元'+dps,round(shares*D(dps)/1000),amount)
div = round(4121179*fx)
interim = round(2041635*fx)
nci = 2922-1158+1589
page('250424',142,4499080)
payout = {}
for k, np, declared in [('FY23',4499080,4061454),('FY24',4708084,1934312+2525361),('FY25',4049824,1666754+1815816),('26H1',1766871,interim),('TTM',net,div)]:
    payout[k]=dict(profit=np,dividend=declared,payout=D(declared)/np,
                   coverage=[cf[k][f]/declared for f in ('strict','plusInterest')])
page(a,72,'股息政策')
page(a,92,'106.7')
page(a,283,285688,1216034,1118952,2028881,2846428,301433,3147861)
page(a,284,2779060,1638242,50207,4315212,54825,106708,40544)
page(a,208,1296623000,91000000)
page(h,71,1240641000,1077277000)
verify('母公司储备',2779060+1638242-50207-4315212+54825,106708)
verify('母公司净流动负债',3147861-301433,2846428)
wall = {str(rate):dict(grossForInterim=interim/(1-rate),afterTax=1800000*(1-rate),gap=interim-1800000*(1-rate)) for rate in map(D,['.05','.10'])}
verify('分派税基',90000/D('.05'),1800000)

# 资产与流动性，独立列出公司债、保本产品、已质押存款
page(h,51,5928694,144753,2044,10775998,1493412,411711,126638,6602348)
page(h,52,2561779,898994,2447700,98004,8816002,1959996,399183,2028881)
page(h,53,9765180)
page(h,57,4943958,984736,3950920,25873,2561972,400000,2029267,2060458,51088)
page(h,56,798291,1891696,2000000,2157697,2200000,301518,72000,78990,19531,9045,3365,1798813,186836)
page(h,72,1538269,722047,503442,272437,3036195,316614,2719581,'4.65%','6.30%','公司債券')
page(h,73,1613012,272499,12917,6695,1905123,'保本性質')
page(h,76,498896,2062883,100000000,'0.62%','1.70%')
page(h,77,98004,121152,2000000000,4000000000,'經濟對沖')
page(a,238,7474820,6602348)
page(a,251,97549,2073175)
page('260114',1,285480000)
verify('现金等价物',4943958+984736,5928694)
verify('三表现金',3950920+2281078+798291-2060458-25873,4943958)
verify('融资净额',2561972-400000-2029267-433944-5953-1804354+51088,-2060458)
verify('短贷',498896+2062883,2561779)
verify('摊余',1538269+722047+503442+272437,3036195)
verify('期限',316614+2719581,3036195)
verify('公允',1613012+272499+12917+6695,1493412+411711)
verify('广义池',5928694+3036195+1905123,10870012)
verify('流动净资产',10775998-8816002,1959996)
A = 5928694-2561779
B = A + 3036195 + 272499 - interim
C = B - 898994 - 2447700 - 98004
liquidity = dict(A_history=[7474820-97549-2073175,6602348-399183-2028881,A],
                 postDiv_A=A-interim, cashOnly=4943958-2561779-interim,
                 current=A+316614-interim, B=B, C=C, bankB=B-272437, bankC=C-272437,
                 netCurrentAfter=1959996-interim, netChangeDebt=2561972-400000-2029267,
                 discountNet=498896-100000,
                 carry=[D(1497926)*r for r in (D('.0295'),D('.0568'))],
                 adjustedPE=[(price*fx*shares/1000-b)/net for b in (B,B-272437)])
verify('Tier C 分解',C,10870012-1613012-12917-6695-2561779-interim-3346694-98004)
page(a,255,3847418,3248073,370577,995,31749,870873)
page(a,256,25846,17205,34920)
page(a,262,3878308,4000000,300000,3700000)
page(a,244,3600000000,4000000000)
page(a,237,1940)
page(a,158,124272)
page(h,55,88439,164091)
page('250922',55,259215,68748)
verify('25H1 远期重列',301518-259215,2200000-2157697)
forward = dict(fy25_net={'USD':3847418-3248073,'HKD':370577-995,'CNY':31749-870873},
               loss18m=124272+88439,lossTTM=124272-164091+88439,settled26H1=2000000-1891696,
               unallocated=88439-((2000000-1891696)+98004-121152),
               pnlProxy={str(x):-(2000000-98004)*D(x)/100 for x in [-5,1,3,5,10]})
page(h,81,1258007,355005,1225434,38513)
page(h,82,11352,22310,1089)
page('230426',380,671817,8172,5455,658190,398458,19512)
page('240425',386,310015,542711,46452,13590,365356,550000,218227,32313,729442)
page(a,267,303594,63849,1096885,779832,749140,97938,1225434)
funds = {'FY21':[671817,0,-8172,-5455,0,658190],'FY22':[310015,542711,-46452,-13590,-96,365356],
         'FY23':[550000,218227,32313,0,0,729442],'FY24':[303594,0,63849,0,0,1096885],
         'FY25':[779832,749140,97938,-81,0,1225434],'26H1':[11352,0,22310,-1089,0,1258007]}
opening=0
for k,(buy,sell,gain,translation,distribution,end) in funds.items():
    verify(k+' L3',opening+buy-sell+gain+translation+distribution,end)
    opening=end
verify('L3 比较差',398458-365356,19512+13590)
verify('基金',1258007+355005,1613012)
totals = [sum(col) for col in list(zip(*funds.values()))[:5]]
fundRisk = {str(x):[D(1258007)*x/100,D(1258007)*x/100/net,D(1258007)*x/100/9765180] for x in [10,25,50,100]}
# 保留原滚动列，同时剔除倒推的负数付款并扣非控股股息，分别看有息、无息
adjustment = min(cf['25H2']['land'],0)
strict = t['strict'] + adjustment - nci
rich = t['plusInterest'] + adjustment - nci
verify('25H2 付款差',adjustment,-7210)
verify('归母代理含息',rich,strict+t['bankIncome']+t['otherIncome'])
page(a,159,493120,40000,13385,31046,8303)
page(h,56,262035,40000,16750,14684,1058)
extras = dict(associate=40000-40000+72000,transfer=493120-262035+78990,disposal=13385-16750+19531,
              deposits=8303-31046-1058+14684+3365-9045,knownForward=1891696-2000000)
bridge = dict(rollingDiv=div,interim=interim,mixed=interim+1815816,nci=nci,strict=strict,rich=rich,
              gaps=[div-strict,div-rich],maxPayout=[strict/net,rich/net],coverage=[strict/div,rich/div],
              possibleDps=[x*1000/shares/fx for x in (strict,rich)],
              yield20=[x*1000/shares/fx/price*D('.8') for x in (strict,rich)],
              wcNeutral=[x-wc['TTM']['change'] for x in (strict,rich)],
              noSupplierFloat=rich-wc['TTM']['change']-131192,
              extras=extras,extended=rich+sum(extras.values()),cashPaid=t['paid']-nci)
page(c,35,264063,209705,113775)
page(c,36,1570000,2410000,3580000)
page(c,37,'全面翻新')
page(c,68,2699640,2809120,2945340)
page(c,70,'7.5百萬元','15百萬元')
page(c,71,'並不代表')
page(h,11,'新開自營餐廳24家')
page(a,17,'年內新開79家')
caps = [1570000,2410000,3580000]
construction = dict(util=[D(x)/y for x,y in zip([264063,209705,113775],[2699640,2809120,2945340])],
                    vs26=[D(x)/2945340-1 for x in caps],vs25actual=D(caps[-1])/209705,
                    newMainRange={str(x):[x*6000,x*7500] for x in (79,24)})
base = 500000 + 60*6750 + 60*5000
pre = t['ocf']-t['lease']-t['interest']-nci
interest = rich-strict
verify('可用现金桥',pre-(t['capex']-adjustment),strict)
scenarios={}
for group,stores in {'分散':[30,60,90],'中档':[60,120,180],'集中':[90,180,270]}.items():
    scenarios[group]=[]
    for year,count,cap in zip([2027,2028,2029],stores,caps):
        spend=base+count*7500
        left=pre-spend
        scenarios[group].append(dict(year=year,stores=count,reno=count*7500,cap=cap,total=spend,
                                     strict=left,rich=left+interest,maxRatio=left/net,
                                     short90=net*D('.9')-left,short65=net*D('.65')-left))
        verify(group+str(year),left+spend+t['lease']+t['interest']+nci,t['ocf'])
limits = {}
for k,target in [('60%',net*D('.6')),('65%',net*D('.65')),('70%',net*D('.7')),('90%',net*D('.9')),('0.761HKD',div),('35亿',3500000)]:
    limits[k] = dict(target=target,capMax=[pre-target,pre+interest-target],
                     needOCF=[target+x*Y+t['lease']+t['interest']+nci for x in (15,22,25,30)],
                     needH2=[target-(cf['26H1'][f]-1589) for f in ('strict','plusInterest')])
    verify(k+' 目标反推',pre-limits[k]['capMax'][0],target)
grid = {str(x):[pre-x*Y,pre-x*Y+interest,(pre-x*Y)/net,(pre-x*Y+interest)/net] for x in (15,22,25,30)}
page(a,206,124272)
page(a,207,207190)
page(h,64,88439,18317)
page(h,27,'21.9','22.3')
page(h,28,'34.9','38.6')
page(h,16,'搬遷與煥新')
page(a,159,753749)
verify('TTM 供应商付款时差',t['ppe']+131192,ppe['TTM']['additions'])
verify('TTM 付款口径',bridge['cashPaid']+nci,t['paid'])
verify('应付剔除装修后变动',1907016-2297502-(242155-359303),-273338)
page(h,75,1907016,2297502)
verify('25H2 远期净损益',124272-164091,-39819)
verify('股息汇率口径差',bridge['mixed']-div,35914)
verify('18个月衍生损益',forward['loss18m'],212711)
verify('新增与付现变动',660417-680287+359303-242155-157043+110963,777565-726367)
bridge.update(normalCap=t['capex']-adjustment, afterLeaseGap=[x-11561 for x in (strict,rich)],
              noLeaseExcess=[x-11561-131192 for x in (strict,rich)],
              needOCFcurrent=[t['ocf']+div-x for x in (strict,rich)],
              afterKnownForward=[x-108304 for x in (strict,rich)],
              maxFinalHKD=[(x-interim)*1000/shares/fx for x in (strict,rich)],
              h2prior=[cf['25H2'][f]+adjustment-(2922-1158) for f in ('strict','plusInterest')])
bridge['pureReno25'] = pre-base-25*Y
bridge['payoutEffect10Stores'] = 75000/net
bridge['unfunded60OCFwithInterest25'] = limits['60%']['needOCF'][2]-interest
verify('中档翻新末年',scenarios['中档'][2]['total'],2555000)
verify('中档未加息自给',scenarios['中档'][2]['strict'],1774240)
verify('60%含息经营现金门槛',bridge['unfunded60OCFwithInterest25'],5700028)
out = dict(unit='CNY thousands unless ratios, HKD/share, counts or original PDF evidence',sources=sources,
           anchors=dict(priceHKD=price,cnyPerHKD=fx,shares=shares,TTMprofit=net),cashFlow=cf,workingCapital=wc,
           ppe=ppe,declared=payout,wall=wall,liquidity=liquidity,forward=forward,
           L3=dict(fields='bought redeemed gain fx distribution closing',rows=funds,flowTotals=totals,
                   redemptionsToPurchases=D(totals[1])/totals[0],stress_loss_profit_equity=fundRisk),
           adjusted=bridge,construction=construction,assumedBase=base,scenarios=scenarios,
           grid_strict_rich_strictRatio_richRatio=grid,limits_OCF_at_15_22_25_30=limits,
           passed=len(checks),failed=0,checks=checks)
for doc in docs.values():
    doc.close()
(root/'海底捞_第三章现金与派息_20261219.json').write_text(
    json.dumps(out,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
print(f"{len(checks)} checks passed, {len(sources)} PDFs")
