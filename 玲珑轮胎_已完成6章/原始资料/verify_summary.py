from pathlib import Path
import json
from decimal import Decimal as D, getcontext, ROUND_HALF_UP
getcontext().prec=48
getcontext().rounding=ROUND_HALF_UP
a=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"),parse_float=D)
def chapter(prefix):
    return read(next(a.glob(prefix+'*.json')))
def fmt(v):
    return str(v.quantize(D('0.01')))
checks=[]
def check(key,cond):
    if not cond:
        raise ValueError(key)
    checks.append(key)
quotes=read(a/'上交所收盘行情_20261214.json')
s1=chapter('业务全景')
s4=chapter('股东回报')['module_c_global_peer_comparison']['china_peers']
s6=chapter('统一风险')
h=s6['history']
check('第六章校验',s6['tests']['failed']==0 and s6['tests']['passed']==485)
peers={}
for code,shares,eq,np in [('601966',1463502683,D(h['equity']),D(h['ttm_np'])),('601058',3288100259,(D('22626385464.04')/10**8),(D('3522493083.51')-D('2871659933.69')+D('2712102333.87'))/10**8)]:
    q=quotes[code]
    x=s4[code+'.SH']
    check(code+'收盘日期及证券',q['date']==20261214 and q['snap'][:2]==[code,x['name']] and q['time']>=150000)
    check(code+'昨收与第4章一致',D(q['snap'][6])==D(x['price_local']))
    price=D(q['snap'][2])
    mv=price*shares/10**8
    ev=mv+D(x['net_debt_std_yi'])
    check(code+'股本',fmt(D(q['snap'][6])*shares/10**8)==x['mcap_rmb_yi'])
    check(code+'权益',fmt(D(q['snap'][6])*shares/10**8/eq)==x['pb'])
    check(code+'利润',fmt(D(q['snap'][6])*shares/10**8/np)==x['pe_ttm'])
    peers[code]=dict(price=price,shares=shares,eq=eq,np=np,mv=mv,pb=mv/eq,pe=mv/np,ev=ev,ev_over_ebitda=ev/D(x['ebitda_ttm_yi']))
ll=peers['601966']
pb=ll['pb']
valuation={}
for r,g in [(9,2),(8,0),(10,3)]:
    roe=(g+pb*(r-g))/100
    valuation[f'r={r}%,g={g}%']=dict(roe_pct=roe*100,profit=roe*ll['eq'],per_share=roe*ll['eq']*10**8/ll['shares'])
v=valuation['r=9%,g=2%']
check('反推恒等式',abs(v['profit']-(ll['eq']*D('.02')+ll['mv']*D('.07')))<D('1e-35'))
check('新旧股价差异',fmt(ll['mv']-D(h['mv']))=='1.32')
check('2029基准及2028乐观与现价的关系',D(s6['scenarios']['基准']['periods']['2029']['roe'])*100<v['roe_pct']<D(s6['scenarios']['乐观']['periods']['2028']['roe'])*100)
q3=s1['q11_series']['26Q3']
unit=dict(production_less_sales_10k=D(q3['prod_wt'])-D(q3['sales_wt']),gross_change_per_yuan=D(q3['sales_wt'])/10000)
for key in ('25Q3','26Q3'):
    q=s1['q11_series'][key]
    unit[key+'_gross_per_100']=D(q['gpm_pct'])
    unit[key+'_group_gross_per_tire_proxy']=D(q['rev_yi'])*D(q['gpm_pct'])*100/D(q['sales_wt'])
check('均价',fmt(D(q3['tire_rev_wan'])/D(q3['sales_wt']))==q3['asp_rmb'])
check('滚动自由现金上限',D(h['ttm_ocf'])-D(h['ttm_capex'])-D(h['ttm_interest'])==D(h['ttm_free_pre_lease_bills']))
tests={}
for label in ['悲观','基准','乐观']:
    p=s6['scenarios'][label]['periods']
    b=p['2027']
    available=D(b['fcfe'])-D(b['dividend'])-D(b['buyback'])
    check(label+'净债变化与结余',available==D(b['after_returns'])==D(p['2026Q4']['net_debt'])-D(b['net_debt']))
    tests[label]=dict(net_income=D(b['ni']),fcfe=D(b['fcfe']),after_returns=available,no_egypt=D(s6['no_egypt'][label]['2027']['fcfe']),roe_2029_pct=D(p['2029']['roe'])*100)
b=s6['scenarios']['基准']['periods']['2027']
cash=D(b['after_returns'])
days=cash*365/D(b['rev'])
check('回款天数',fmt(days)=='1.18')
stress={k:dict(profit=D(b['ni'])+D(t['2027']['ni']),after_returns=cash+D(t['2027']['fcfe'])) for k,t in s6['sensitivity'].items()}
check('原料冲击后仍有盈利而结余转负',stress['原料未传导涨幅+1pct']['profit']>0>stress['原料未传导涨幅+1pct']['after_returns'])
extra=dict(days=days,after_two_more_days=cash-D(b['rev'])*2/365,short_cover=D(h['cash'])/D(h['short']),annual_roll_gap_10pct=D(h['short'])/10,ev_over_annualized_ex_fx=ll['ev']/D('31.33'),wide_cash_yield_pct=D(h['ttm_free_pre_lease_bills'])/ll['mv']*100)
# 一次只改购建支出，其他经营、税费与融资条件不变。折旧仅作为敏感度参照。
p29=s6['scenarios']['基准']['periods']['2029']
extra['base_2029_cash_if_capex_equals_da']=D(p29['fcfe'])+D(p29['capex'])-D(p29['da'])
check('2029购建追平折旧摊销的静态余量',fmt(extra['base_2029_cash_if_capex_equals_da'])=='6.23')
data=dict(date='2026-12-14',units='金额为亿元，价格及每股数为元，股本为股。股价来自上交所，股本及同业沿用第4章，现金采用第6章更正。标准企业价值采用第4章保留两位小数的净债及少数权益调整。情景均为条件测算。',peers=peers,steady_state=valuation,unit=unit,scenarios_2027=tests,extra=extra,one_factor_2027=stress,tests=dict(passed=len(checks),failed=0,labels=checks))
(a/'总结估值与现金复算_20261214.json').write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
print(len(checks),'checks passed')
print({c:[fmt(t) for t in (p['mv'],p['pb'],p['pe'],p['ev_over_ebitda'])] for c,p in peers.items()})
print(valuation,unit,extra,stress['原料未传导涨幅+1pct'])
