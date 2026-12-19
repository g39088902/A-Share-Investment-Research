"""奈雪第4章。Python 3.10+ 标准库，金额人民币元、股数为股、每股港元。
假设输入集中在 SCENARIOS。以中报开始逐半年滚动，现金落到分，汇率保留 Decimal 精度。
"""
from decimal import Decimal as D, getcontext, ROUND_CEILING
from pathlib import Path
import csv
import hashlib
import json

getcontext().prec = 28
ROOT = Path(__file__).resolve().parent
M = D(10**6)
Y = 100*M
periods = ['26H2', '27H1', '27H2', '28H1', '28H2']
checks = []


def check(name, condition):
    if not condition:
        raise ValueError(name)
    checks.append(name)


def load(part):
    return json.loads(next(ROOT.glob(f'奈雪的茶_{part}*json')).read_text(encoding='utf-8-sig'))


def csv_rows(pattern):
    with next(ROOT.glob(pattern)).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def money(v):
    return v.quantize(D('0.01'))


setup, ch1, ch2, ch3 = map(load, ['立项', '单店', '净现金', '治理'])
for f in setup['pdf_files']:
    if f['file'].startswith(('20260929', '20261210')):
        check(f['file'], hashlib.sha256((ROOT/f['file']).read_bytes()).hexdigest() == f['sha256'])
rates = csv_rows('第4章_外汇局*.csv')
u0, u1 = (D(r['CNY_per_100_USD'])/100 for r in rates)
h = D(rates[1]['CNY_per_100_HKD'])/100
cross = u1/h
check('两期中间价', (u0,u1,h) == (D('6.8109'),D(setup['meta']['fx_usd_cny']),D(ch3['meta']['fx_CNY_per_HKD'])))
m = setup['market_and_shares']
price = D(m['close_hkd'])
issued, treasury, shares = map(int,(m['total_issued_shares'],m['treasury_shares_20261210'],m['ex_treasury_shares']))
cap = price*h*shares
spent = D(ch3['H2']['HKD'])*h
check('股本桥', issued-int(m['treasury_shares_20260630'])-ch3['H2']['shares']==shares==issued-treasury)
bs = ch2['balance_sheet_multi_period']['26H1']
cash0, lease, liab = (1000*D(bs[k]) for k in ('tier_b_net_cash_k','lease_total_k','total_liab_k'))
other = liab-lease
td, l2, cce = D(1979998000),D(100041000),D(423589000)
check('中报46–47、67页', td+l2+cce == cash0 and lease == 218473000+614116000 and liab == 834644000+626222000)
check('结构性存款', cash0-l2==1000*D(bs['tier_a_net_cash_k']))
prev = ch3['cases']['after_h2_buys']
cushion = cash0-spent-liab-cap
check('第三章余额与余量', cash0-spent==D(prev['cash_CNY']) and cushion==D(prev['cushion_CNY']))
fx0 = money(td*(u1/u0-1))
cf = ch2['cash_flow_and_fcfe']['tier_b_bridge_26h1']
strict, inclusive = [1000*D(cf[k]) for k in ('strict_fcfe_k','implied_fcfe_with_int_26h1_k')]
check('上半年现金流', strict == (60696-52465-144612)*1000 == ch3['cash_flow']['02150']['remaining']*1000)
liq = ch2['liquidation_valuation_26h1']
cost = D(155000000)
penalty = D('.35')
# 保守回收沿用第2章。显式折算取代8%折损，未来应收利息不另计。
recover = (D(49991+2253)*D('.5')+D(110981)*D('.2'))*1000
assoc = D(226613000)*D('.10')
old = cash0-td*D('.08')-l2*D('.02')+recover+assoc+24568000*D('.95')-cost-liab
for method, value in zip(['method1_accounting_strict','method2_commercial_break'],[old,old+lease*(1-penalty)]):
    check(method, value == D(liq[method]['conservative']['net_liq_value_k'])*1000)

# 日销千元，第三方占比%，年含息现金流亿元，终点USD/CNY，美元净息率%，新增回购股数，库存处理
SCENARIOS = {
    '止血修复': ('7.8','45','0.5','6.70','3.4',20000000,'注销'),
    '温和磨底': ('7.3','50','-1','6.70','3',10000000,'留存'),
    '持续失血': ('6.8','57','-2.5','6.30','2',0,'留存'),
    '极端清算': ('6.4','62','-4','6.00','1.5',0,'零对价转让'),
}
kpi = ch1['channel_metrics']['26H1']
unit = ch1['unit_econ_100_rmb']
margin = D(unit['in_store_pickup']['contribution_before_store_fixed'])/100
gap = D(unit['cm_gap_base_pct'])/100
p3 = D(kpi['p3_pct_direct'])/100
ds0 = D(ch1['store_kpis']['26H1']['reported_daily_sales_k'])
scale = ch1['store_network_mix']['26H1']['total']*365*1000
base_cm = scale*ds0*(margin-p3*gap)
# 原始行情扣除第三章已识别的回购股数，仅表示成交构成
market = [r for r in csv_rows('第3章*/行情*.csv') if r['code']=='02150'][-20:]
buy = {r['date']:int(r['shares']) for r in csv_rows('第3章*/2026*.csv') if r['code']=='02150'}
adv = sum(D(r['volume']) for r in market)/len(market)
netadv = adv-D(sum(buy.get(r['date'],0) for r in market))/len(market)
check('20日成交量', len(market)==20 and adv==D(ch3['liquidity']['adv20']) and market[-1]['date']==ch3['meta']['asof'])
check('成交与价格', D(market[-1]['close'])==price and 0<netadv<=adv)
days = {str(v): (M/(D('.1')*v)).to_integral_value(rounding=ROUND_CEILING)
        for v in [adv,netadv,D(market[-1]['volume'])]}

def run(name, annual=None, verify=False, no_other_change=False):
    ds, mix, fcf, end, rate = map(D, SCENARIOS[name][:5])
    extra, action = SCENARIOS[name][5:]
    annual = fcf*Y if annual is None else annual
    cm = scale*ds*(margin-mix/100*gap)-base_cm
    held, total, n = treasury, issued, shares
    deposit, liquid, usd = td, cce, u0
    history = {}
    fx_total = rep_total = interest_total = D(0)
    for i, t in enumerate(periods):
        u = u1+(end-u1)*i/4
        hk = h*u/u1
        fx = money(deposit*(u/usd-1))
        deposit += fx
        usd = u
        # 本期先按重估后的定存计息，期末弥补活期不足。利息仅作FCFE拆解。
        interest = money(deposit*rate/200)
        if no_other_change:
            annual = 2*money(strict+cm/2+interest)
        rep = money(spent) if not i else D(0)
        if i==1:
            rep = money(extra*price*hk)
            n -= extra
            held += extra
            if action=='注销':
                total -= held
                held = 0
            elif action=='零对价转让':
                n += held
                held = 0
        liquid += annual/2-rep
        draw = max(-liquid,D(0))
        liquid += draw
        deposit -= draw
        cash = liquid+deposit+l2
        fx_total += fx
        rep_total += rep
        interest_total += interest
        net = cash-lease
        all_net = cash-liab
        mark = price*hk*n
        usable = cash-l2*D('.02')+recover+(0 if name=='极端清算' else assoc)-cost-other
        strict_nav = usable-lease
        exit_nav = usable-lease*penalty
        divisor = n*hk
        if verify:
            check(name+t+' 现金桥', cash == cash0+annual*(i+1)/2+fx_total-rep_total)
            check(name+t+' 资金池', min(deposit, liquid, draw)>=0 and (not draw or liquid==0))
            check(name+t+' 股本', total-held==n and extra<=int(m['agm_mandate_shares'])-ch3['AGM']['shares'])
            check(name+t+' 解约差额', exit_nav-strict_nav == lease*(1-penalty))
            check(name+t+' 覆盖', net-other==all_net and net>0 and mark>0)
        history[t] = dict(usd_cny=u,hkd_cny=hk,fx=fx,repurchase=rep,issued=total,treasury=held,shares=n,
            annual_fcfe=annual,fcfe=annual/2,interest_included=interest,td_draw=draw,td_end=deposit,cce_end=liquid,
            cumulative_fcfe=cash-cash0-fx_total+rep_total,
            tier_b=cash,after_lease=net,after_all=all_net,mark=mark,frozen_to_cash=cap/cash,
            frozen_to_net=cap/net,matched_to_net=mark/net,after_all_ps=all_net/divisor,
            strict_nav=strict_nav,exit_nav=exit_nav,strict_ps=max(0,strict_nav)/divisor,
            exit_ps=max(0,exit_nav)/divisor,lease_break_even=(usable-mark)/lease,
            strict_margin=strict_nav-mark,exit_margin=exit_nav-mark)
    if not verify:
        return history['28H2']
    residual = annual-2*strict-cm-interest_total/D('2.5')
    check(name+' 经营反推', money(2*strict+cm+interest_total/D('2.5')+residual)==annual)
    sensitivity = {}
    for factor in map(D, ('.75','1','1.25')):
        shift = lease*(1-factor)
        sensitivity[str(factor)] = dict(after_lease=net+shift,strict_ps=max(0,strict_nav+shift)/divisor,
            exit_ps=max(0,exit_nav+shift*penalty)/divisor)
    return dict(daily_k=ds,third_pct=mix,annual_fcfe=annual,usd_end=end,interest_pct=rate,
                extra_shares=extra,action=action,cm_delta=cm,annual_interest=interest_total/D('2.5'),
                other_change_required=residual,fx_total=fx_total,rep_total=rep_total,periods=history,
                lease_sensitivity=sensitivity)


def boundary(name, metric):
    # 求固定情景下覆盖0.715港元所需的最低年FCFE，精度100元。
    lo, hi = -5*Y, 3*Y
    check(name+metric+' 夹逼区间',run(name,lo)[metric]<0<=run(name,hi)[metric])
    while hi-lo>100:
        mid = money((hi+lo)/2)
        if run(name,mid)[metric]>=0:
            hi=mid
        else:
            lo=mid
    check(name+metric+' 反代',run(name,lo)[metric]<0<=run(name,hi)[metric])
    return [lo, hi]


results = {}
for name in SCENARIOS:
    result = run(name,verify=True)
    result['fcfe_boundaries'] = {k:boundary(name,k) for k in ['strict_margin','exit_margin']}
    alt = run(name,no_other_change=True)
    check(name+' 无额外改善资金池', alt['td_end']>=0 and alt['cce_end']>=0)
    result['no_other_change_28YE'] = alt
    results[name] = result
reference = run('温和磨底',2*inclusive)
check('年化失血复算',reference['cumulative_fcfe']==5*inclusive)
out = dict(meta=dict(asof=ch3['meta']['asof'],precision=28,unit='人民币元，股，港元/股。pct 为百分数，其他比率为倍数。',
                     note='期末滚动存款。回购按分取整。为条件测算，不构成投资建议。'),
           starting=dict(safe=rates,cross=cross,cap=cap,shares=shares,tier_b=cash0,lease=lease,other=other,
             spent=spent,cushion=cushion,fx_proxy=fx0,after_fx_gap=cushion+fx0,after_fx_ps=(cash0-spent+fx0-liab)/shares/h,
             usd_breakeven_fixed_cap=u0*(1-cushion/td),h1_fcfe=inclusive,h2_for_flat=-inclusive,
             h2_for_red=-2*Y-inclusive,h2_for_static_cover=-cushion-fx0,annual_100bp=td/100,
             mix_10pp_cost=scale*ds0*gap/10,day_500_loss=scale*D('.5')*(margin-p3*gap),
             recover=recover,assoc=assoc,cost=cost,old_strict=old,adv=adv,netadv=netadv,exit_days=days),
           annualized_h1_under_mild_28YE=reference,scenarios=results,
           assertions_summary=dict(total=len(checks),passed=len(checks),failed=0),assertions=checks)
(ROOT/'奈雪的茶_四情景现金与清算压测复算_20261219.json').write_text(
    json.dumps(out,default=str,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(out['assertions_summary'])
