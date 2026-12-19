"""奈雪第3章。Python 3.10+，离线运行。金额除注明外为人民币千元，股数为股。"""
from pathlib import Path
from decimal import Decimal as D, getcontext
from statistics import median
import csv
import hashlib
import json

getcontext().prec = 28
ROOT = Path(__file__).resolve().parent
SRC = ROOT / '第3章_治理回购与同业横比资料_20261219'
FX = D('0.85591')
checks = []


def check(label, actual, expected=True):
    if actual != expected:
        raise ValueError(f'{label}: {actual} != {expected}')
    checks.append(label)


def load_csv(name):
    with (SRC / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def chapter(name):
    return json.loads((ROOT / f'奈雪的茶_{name}_20261219.json').read_text('utf8'))


def pct(x, y):
    return D(x) * 100 / y


setup = chapter('立项复算')['market_and_shares']
pnl = chapter('单店模型与主业底盘复算')['pnl_k_rmb']['26H1']
bs = chapter('净现金家底与烧钱速率复算')['balance_sheet_multi_period']['26H1']
manifest = json.loads((SRC / '来源清单.json').read_text('utf8'))
for name, meta in manifest.items():
    payload = (SRC / name).read_bytes()
    if name.endswith('.csv'):  # Git 在 Windows 检出时可能自动转换换行。
        payload = payload.replace(b'\r\n', b'\n')
    check('文件校验 ' + name, hashlib.sha256(payload).hexdigest(), meta['sha256'])

quotes = load_csv('行情截面与奈雪日线.csv')
last = {r['code']: r for r in quotes}
volume = {r['date']: D(r['volume']) for r in quotes if r['code'] == '02150'}
price = D(setup['close_hkd'])
rows = load_csv('2026回购逐日明细.csv')
nx = [r for r in rows if r['code'] == '02150']
jj = [r for r in rows if r['code'] == '09922']
gm = [r for r in rows if r['code'] == '01364']


def aggregate(a):
    q = sum(int(r['shares']) for r in a)
    v = sum((D(r['total_HKD']) for r in a), D(0))
    return dict(days=len(a), shares=q, HKD=v, mean=v/q if q else None,
                low=min((D(r['low_HKD']) for r in a), default=None),
                high=max((D(r['high_HKD']) for r in a), default=None))


check('交易日去重', len(set((r['code'], r['date']) for r in rows)), len(rows))
check('三家公司回购日数', list(map(len, [nx, jj, gm])), [77, 114, 3])
check('成交金额均在披露区间', all(D(r['low_HKD'])*int(r['shares']) <= D(r['total_HKD'])
                            <= D(r['high_HKD'])*int(r['shares']) for r in rows))
check('奈雪成交价及数量与行情无冲突', all(
    D(s['low']) <= D(r['low_HKD']) <= D(r['high_HKD']) <= D(s['high'])
    and D(r['shares']) <= D(s['volume']) for r in nx
    for s in [next(s for s in quotes if s['code']=='02150' and s['date']==r['date'])]))
check('拟注销分类', all(int(r['cancel']) == (0 if r in nx else int(r['shares'])) for r in rows))
diffs = {r['date']: int(r['shares'])-int(r['treasury_reported'])-int(r['cancel'])
         for r in rows if int(r['shares']) != int(r['treasury_reported'])+int(r['cancel'])}
check('保留原表分栏差异', diffs, {'2026-06-12':18500, '2026-07-16':198000})
issued, treasury = 1707588147, 2577500
monthly = {}
for r in nx:
    end = treasury + int(r['shares'])
    check('奈雪首页股本 ' + r['date'], [int(r[k]) for k in
          ('opening_ex_treasury','opening_treasury','closing_ex_treasury','closing_treasury')],
          [issued-treasury, treasury, issued-end, end])
    treasury = end
for m, balance in enumerate([11586000,23266500,26541500,51651500,64134500,77069000,80420000],6):
    month = f'2026-{m:02}'
    a = [r for r in nx if r['date'].startswith(month)]
    monthly[month] = dict(**aggregate(a), end_treasury=balance)
    check(month+' 期末库存', int(a[-1]['closing_treasury']), balance)
check('中报6月总价', monthly['2026-06']['HKD'], 6322555)
h2 = aggregate([r for r in nx if r['date']>'2026-06-30'])
agm = aggregate([r for r in nx if r['date']>'2026-06-24'])
ytd = aggregate(nx)
check('旧授权', ytd['shares']-agm['shares']+2577500, 9148500)
check('新授权', agm['shares'], int(setup['agm_repurchased_shares']))
check('H2', h2['shares'], treasury-11586000)
check('库存成本分期', ytd['HKD'], monthly['2026-06']['HKD']+h2['HKD'])
j1 = aggregate([r for r in jj if r['date']<'2026-07'])
check('九毛九H1数量', j1['shares'], 57763000)
check('九毛九H1总价对千元取整表', round(j1['HKD'],-3), 107955000)
check('九毛九待注销', aggregate(jj)['shares']-53085000, 11452000)
check('九毛九新授权', aggregate([r for r in jj if r['date']>'2026-06-05'])['shares'],13182000)
check('古茗注销', 2378185860-aggregate(gm)['shares'],2338897460)
all_cost = 4882840 + ytd['HKD']
rate = {r['date']:pct(r['shares'], volume[r['date']]) for r in nx}
adv = sum(list(volume.values())[-20:])/20
out = issued-treasury
limit = (issued-9148500)//10
left = limit-agm['shares']
check('有效股本',out,int(setup['ex_treasury_shares']))
check('回购上限',limit,int(setup['agm_mandate_shares']))
check('未使用',left,98572464)
voting, forth = 977344414+29495144,79568968
check('权益与票权',voting+2*220781,1007281120)
check('计划池',forth+29495144,109064112)
governance = dict(votes=voting, AGM_participation=pct(1031146380+715000,issued-9148500),
    mandate_used=pct(agm['shares'],limit), left=left, left_cost_HKD=left*price,
    left_cost_CNY=left*price*FX, trading_days_at_full_ADV20=left/adv,
    non_block_shares=out-voting, scheme_10pct_proxy=D(out-voting)/10,
    illustrative_external_HKD={p:(out-voting)*D(p) for p in ['0.50','0.715','0.80']},
    tiantu_change=85051515-169252016, pag_change=66301345-90622345,
    CCT_cap_used_pct=[pct(26147,36000),pct(16052,44000),pct(6644,55000)],
    CCT_growth_pct=[pct(16052-26147,26147),pct(6644-7193,7193)],
    CCT_sales_pct=[pct(26147,4921201),pct(16052,4331223),pct(6644,1892498)])
liquidity = dict(adv20=adv, buy_day_volume=sum(volume[d] for d in rate),
    weighted_pct=pct(ytd['shares'],sum(volume[d] for d in rate)),
    interval_pct=pct(ytd['shares'],sum(v for d,v in volume.items() if min(rate)<=d<=max(rate))),
    median_pct=median(rate.values()), above_half=sum(x>50 for x in rate.values()),
    peak_day=max(rate,key=rate.get), peak_pct=max(rate.values()))
# 6月末现金已经扣除6月回购。结算时点、费用和汇率差异均不另作估计。
cash = D(bs['tier_b_net_cash_k'])*1000
liab = D(bs['total_liab_k'])*1000
lease = D(bs['lease_total_k'])*1000
now = cash-h2['HKD']*FX
check('分层现金',cash,D(bs['tier_a_net_cash_k'])*1000+100041000)
governance.update(left_cost_pct=pct(left*price*FX,now), h2_cost_CNY=cash-now,
                  inventory_cost_HKD=all_cost, inventory_mean_HKD=all_cost/treasury,
                  inventory_price_gap_HKD=treasury*price-all_cost)
def scenario(q,c):
    return dict(shares=q, cash_CNY=c, cash_ps=c/q/FX, after_lease_ps=(c-lease)/q/FX,
        all_liab_ps=(c-liab)/q/FX, cushion_CNY=c-liab-q*price*FX,
        votes_pct=pct(voting,q), residual_pct=pct(q-voting,q),
        residual_ex_forth_pct=pct(q-voting-forth,q),
        float_buffer_pct=pct(q-voting,q)-D('24.86'))

cases={'June':scenario(issued-11586000,cash),'static_mixed':scenario(out,cash),
       'after_h2_buys':scenario(out,now),'cancel':scenario(out,now),
       'finish':scenario(out-left,now-left*price*FX)}
for p in ['0','0.50','0.715','1.00']:
    cases['reissue_'+p]=scenario(issued,now+treasury*D(p)*FX)
current = cases['after_h2_buys']
check('注销无二次增厚',current,cases['cancel'])
for k in ['finish','reissue_0.715']:
    check(k+'同价总余量守恒',cases[k]['cushion_CNY'],current['cushion_CNY'])
for v in cases.values():
    for field in ['cash_ps','all_liab_ps','after_lease_ps']:
        v[field+'_vs_now_pct']=pct(v[field]-current[field],current[field])

# 同业输入，见资料目录中对应年度/中期业绩公告及股本、股息表。
fields = ('FY25 H125 H126 parent_profit noncurrent current short_liab long_liab parent_equity '
          'nci cash short_deposit restricted debt lease_short lease_long franchise stores').split()
data = {
 '02150':[4331223,2177632,1892498,-97493,2125810,2792857,834644,626222,3474888,-17087,423589,1979998,9373,0,218473,614116,370,1685],
 '09922':[5232993,2753436,2391313,75804,3573965,1979066,1461320,1017480,3074483,-252,587902,222790,160024,525160+104169,432049,838766,33,606],
 '00520':[3788705,1942383,1493047,-35990,1286297,1323710,1744051,439194,428084,-1322,256516,0,468855,660304,125494,390062,None,761],
 '02097':[33559923,14874809,15215804,2296314,8437958,24436660,5350335,460956,26730991,332336,6027942,5798695,11488,0,94076,133674,63951,63987],
 '01364':[12913774,5662904,7470015,1570785,2521120,12963662,8993818,177352,6300005,13607,3295409,0,6525460,5639736,41296,50711,None,14351],
 '02589':[4465644,1818461,2589445,321225,601405,2675270,1022610,98445,2155620,0,1381627,22025,0,18600,35322,92584,13120,13155],
 '02555':[5395068,2499550,2654769,336324,1279732,3390364,659302,81718,3892063,37013,2964278,0,0,0,37944,29640,8778,8863]}
# 股本按股份类别合计，扣库存及已购待销。股息按2026年除净，港元税前。
capital = {
 '02150':([issued],treasury,[], '0.715'), '09922':([1337583700],11452000,['0.02'],'0.925'),
 '00520':([1086174481],0,[],'0.229'), '02097':([150883058,228735742],0,['3.08304'],'191.5'),
 '01364':([2338897460],0,['0.25','0.25'],'23.82'),
 '02589':([94682718,10520302],0,[D('11.50131')/10,D('23.093248')/10],'53.85'),
 '02555':([1477634250],0,['0.206193','0.175226'],'3.86')}

peers={}
for code, values in data.items():
    x=dict(zip(fields,values,strict=True))
    classes,deduct,divs,p=capital[code]
    shares=sum(classes)-deduct
    px=D(p)
    if code=='02555':
        check('停牌前收盘',D(last[code]['close']),D('4.035'))
        check('除息参考两位小数',round(D('4.035')-D('0.175226'),2),px)
        check('停牌前交易日',last[code]['date'],'2026-10-12')
    else:
        check(code+'基准日',last[code]['date'],'2026-12-18')
        check(code+'收盘',D(last[code]['close']),px)
    mkt=px*shares*FX/1000
    total=x['short_liab']+x['long_liab']
    ncav=x['current']-total
    check(code+'资产负债',x['noncurrent']+ncav,x['parent_equity']+x['nci'])
    free=x['cash']+x['short_deposit']
    net=free-x['debt']
    after=net-x['lease_short']-x['lease_long']
    sales=x['FY25']-x['H125']+x['H126']
    check(code+'TTM收入为正',sales>0)
    buy=aggregate([r for r in rows if r['code']==code])
    dps=sum(map(D,divs),D(0))
    bb=pct(buy['HKD'],px*shares)
    dy=pct(dps,px)
    ev=mkt-net
    peers[code]=dict(inputs=x, classes=classes, deduct=deduct, shares=shares, HKD=px,
        market_HKD_k=px*shares/1000, market_CNY_k=mkt, reported_market_HKD_k=px*sum(classes)/1000,
        TTM=sales, H1_growth_pct=pct(x['H126']-x['H125'],x['H125']),
        H1_margin_pct=pct(x['parent_profit'],x['H126']),cash_k=free,net_k=net,after_lease_k=after,
        NCAV=ncav,PB=mkt/x['parent_equity'],PCash=mkt/free,PNCAV=mkt/ncav if ncav>0 else None,
        EV_S=ev/sales,EV_lease_S=(mkt-after)/sales,EV_with_nci_S=(ev+x['nci'])/sales,
        net_pct=pct(net,mkt),after_lease_pct=pct(after,mkt),
        franchise_pct=pct(x['franchise'],x['stores']) if x['franchise'] is not None else None,
        buy=buy,dividends_HKD=divs,DPS=dps,buy_pct=bb,div_pct=dy,combined_pct=bb+dy)
check('第一章归母',int(pnl['net_profit_attr']),data['02150'][3])
check('第一章收入',int(pnl['revenue']),data['02150'][2])
check('第二章现金',int(bs['tier_a_net_cash_k']),peers['02150']['cash_k'])
check('第二章NCAV',int(bs['ncav_k']),peers['02150']['NCAV'])
check('蜜雪定存加受限',5798695+11488,5810183)
check('古茗经营收入',5969286+1493455+7274,peers['01364']['inputs']['H126'])
check('茶百道加盟',8608+669-499,8778)
check('蜜雪加盟',59785+5455-1289,63951)
check('九毛九门店',573+33,606)
check('沪上阿姨门店',13120+35,13155)
check('呷哺运营门店',644+98+1+15+3,761)
check('古茗门店',13554+1318-521,14351)
check('奈雪门店',1315+370,1685)
bridge = dict(
    h2_gross_ps_change_pct=pct(current['cash_ps']-cases['June']['cash_ps'],cases['June']['cash_ps']),
    h2_gain_CNY=current['cushion_CNY']-cases['June']['cushion_CNY'],
    H2_cash_only_NCAV_CNY=D(bs['ncav_k'])*1000-(cash-now),
    adjusted_A_all_liab_ps=(now-liab-100041000)/out/FX,
    adjusted_A_cushion_CNY=current['cushion_CNY']-100041000,
    liquidity_loss_limit_pct=pct(current['cushion_CNY'],now),
    H2_average_spread_HKD=price-h2['mean'],
    finish_pct_of_June=pct(left*price*FX,cash), turnover_at_20pct=left/adv/D('0.2'),
    float_buffer_finish_no_forth=cases['finish']['residual_ex_forth_pct']-D('24.86'),
    AGM_approval_pct=pct(1031146380,1031146380+715000),
    CB_actual_after_buyback_HKD=1960000000*D('1.01')-692928152,
    threshold_HKD=55000000, below_threshold_HKD=55000000-ytd['HKD'])
check('回购增量等于折价乘股数',bridge['h2_gain_CNY'],(price*h2['shares']-h2['HKD'])*FX)
check('现金分层之差',cash-D(bs['tier_a_net_cash_k'])*1000,100041000)
check('库存原件分类差总计',sum(diffs.values()),216500)
check('追加授权总股本',cases['finish']['shares'],issued-9148500-limit)
check('支付前后NCAV减现金差相同',bridge['H2_cash_only_NCAV_CNY']-now,D(bs['ncav_k'])*1000-cash)
check('奈雪H2日期归属',h2['days'],63)
check('成交日分母',len(volume),141)
other = dict(gm_with_pledge_net_k=peers['01364']['net_k']+6525460,
    gm_private_pct=pct(692928152,aggregate(gm)['HKD']),
    gm_onmarket_yield=pct(105875128,2338897460*D('23.82')),
    gm_initial_conversion_shares=D(1960000000)/D('23.54'),
    chabaidao_last_close_less_dps=D('4.035')-D('0.175226'),
    xbx_with_pledge_net_k=peers['00520']['net_k']+468855,
    xbx_with_pledge_less_shareholder_k=peers['00520']['net_k']+468855-89000,
    nx_PCash_B=peers['02150']['market_CNY_k']*1000/cash,
    nx_EV_B_k=peers['02150']['market_CNY_k']-cash/1000)
# 现金流量表直接取数，未加列于投资活动的收息，不含并购、处置、借款流入。
flow={}
for c,ocf,cap,rent,interest in [('02150',60696,52465,144612,0),
        ('09922',471428,153190+4533,199813+35145,6742),
        ('00520',124389,67450+4986+196,179853,5197)]:
    flow[c]=dict(OCF=ocf,capex=cap,lease=rent,interest=interest,
                 remaining=ocf-cap-rent-interest)
check('九毛九H1现金分配超过经营结余',95665+24477>flow['09922']['remaining'])
check('奈雪H1扣租现金流',flow['02150']['remaining'],-136381)
result=dict(meta={'asof':'2026-12-18','fx_CNY_per_HKD':FX,'precision':28,
    'units':'财务报表千元，股数为股，交易对价为港元，情景现金为人民币元，每股为港元，pct为百分数',
    'caveat':'02555停牌参考价。已知两处分栏差异保持原数，以首页库存变动复核。'},
    monthly=monthly, source_discrepancies=diffs, ytd=ytd, AGM=agm, H2=h2, liquidity=liquidity,
    governance=governance,bridge=bridge,cases=cases,peers=peers,other=other,cash_flow=flow,
    assertions_summary=dict(total=len(checks),passed=len(checks),failed=0),assertions=checks)
(ROOT/'奈雪的茶_治理回购与同业横比复算_20261219.json').write_text(
    json.dumps(result,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf8')
print(result['assertions_summary'])
