"""玲珑轮胎第六章。Python 3.10+，PyMuPDF。所有金额为亿元，利率及占比为小数。"""
from pathlib import Path
from decimal import Decimal as D, getcontext, ROUND_HALF_UP
import hashlib
import json
import re
import pymupdf as pdf

getcontext().prec = 48
getcontext().rounding = ROUND_HALF_UP
HERE = Path(__file__).resolve().parent
A = HERE.parent
OUT = A / '统一风险与联合压力测试复算数据_20261214.json'
Y = D('1e8')
Z = D(0)
checks, sources = [], {}


def check(name, a, b=True):
    if a != b:
        raise ValueError(f"{name}: {a} != {b}")
    checks.append(name)


def yi(s):
    return D(s) / Y


def round2(v):
    return v.quantize(D('0.01'))


def verify_pages(pattern, fields):
    file, = A.glob(pattern + '*.pdf')
    with pdf.open(file) as doc:
        size = sum(len(p.get_text()) for p in doc)
        sources[file.relative_to(A).as_posix()] = dict(
            pages=len(doc), chars=size, sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
            page_checks=fields)
        for page, vals in fields.items():
            body = ''.join(doc[page-1].get_text().split()).replace(',', '')
            for val in vals.split():
                check(f'{file.name} p{page} {val}', val in body)


def data(prefix):
    file, = A.glob(prefix + '*.json')
    return json.loads(file.read_text(encoding="utf-8-sig"), parse_float=D)


verify_pages('*2025年年度报告', {
    6:'24642157744 1368870960', 90:'1988798172 1765059102', 91:'652271535',
    180:'26554286', 181:'264309175'})
verify_pages('*2026年半年度报告', {
    14:'213429.59 17949.33 147777.89 -1503.00', 44:'12733281882 10722938708',
    113:'7638429986', 133:'2557280',
    135:'1711919810 336078300 49518843 39541673 1694196909',
    136:'312119585 14853229 1768568670 3626770 32533306 6715632 121958959 1527253246 25084173 275300610 158382921 140993254 52043710',
    159:'4211397868 953663429'})
verify_pages('*2026年第三季度报告', {
    1:'6884893023 64046396 -124701316 -130248777', 6:'6348608189 5094375471',
    7:'4813160834 46652015946', 8:'2654496794 6187053040 37327808 24342686711 22300970948 8358287 59999924 1463502683',
    9:'19618174905 18160803036 16734846882 235519074 54211621 222987515 3320315',
    10:'64046396 -616547799', 11:'1893318602 1370199078 608398124 1213190159 293388240 341645598',
    12:'2680933132 62358854 -149532570 -347732166 3028665298'})
verify_pages('*第三季度主要经营', {1:'2396.37 683193.56 4.40%', 2:'15.17%'})
verify_pages('第4*/*玲珑*2025年第二季度权益', {1:'160985295.13 2025/10/23'})
verify_pages('*第三季度权益', {1:'95127674.395'})
verify_pages('*第四季度权益', {1:'61467112.686'})
verify_pages('*半年度权益', {1:'2026/10/22', 2:'1456985583 0.068'})
verify_pages('*关于股份回购', {1:'14998.99 20000 30000'})
verify_pages('第2*/*埃及*可行', {
    74:'183459.63 169621.40 3000.13 10838.10 128421.72 55037.91',
    75:'117780.00', 76:'7116.92', 77:'130.45 2.34% 23526.72'})
verify_pages('第6*/*2650', {185:'40111000 40112010 240188DW', 186:'68788DW', 187:'27998999 Article3'})
one, two, three, four, five = map(data, ('业务','海外','成本','股东','王氏'))
debt = three['module_c_debt_liquidity_offshore_re']['consolidated_debt_history']['2026Q3']
fxpos = {k:yi(v['net_rmb']) for k,v in three['module_b_fx_and_hedge']['external_fx_net_26h1_rmb'].items()}
check('H1四币净头寸',fxpos,dict(
    USD=yi(1711919810+1694196909+3626770-121958959-275300610),
    EUR=yi(336078300+312119585+32533306-1768568670-1527253246-158382921),
    THB=yi(39541673+14853229+6715632-25084173-140993254), RSD=yi(49518843-52043710)))
pledge = five['module_b_buyins_and_pledge_stress']['active_pledge_261211']
check('质押分项', sum(int(t['shares']) for t in pledge['tranches']), 158600000)
rpt = D(five['module_c_rpt_occupation_and_votes']['annual_rpt_purchases_21_25'][-1]['ar_wan'])/10000
check('经审计关联采购', rpt, D('9.229055'))
check('欧盟个别税率', D('24.01')+D('6.87'), next(x['combined_tr'] for x in two['eu_2026_2650_rates'] if x['taric']=='88DW'))
check('更正后收入',four['ch3_erratum']['official_9m26_rev_rmb'],'19618174905')
short0, debt0, cash0, book0 = map(yi,(7467657628,13692038476,2680933132,22300970948))
check('短债',yi(4813160834+2654496794),short0)
check('有息债',short0+yi(6187053040+37327808),debt0)
check('资产负债表',yi(24342686711+8358287)+book0,yi(46652015946))
check('现金表',yi(3028665298-347732166),cash0)
check('第3章净债',debt0-cash0,yi(debt['net_debt_unrestr']))
snap = one['valuation_snapshot_20261211']
mv = yi(snap['shares_reg'])*D(snap['price_rmb'])
pb = mv/book0
check('PB',pb.quantize(D('.0001')), D('0.6812'))
roe_req = D('.02')+pb*D('.07')
ttm_rev = yi(24642157744-18160803036+19618174905)
ttm_np = yi(1368870960-1167314311+64046396)
ttm_ocf = yi(1988798172-1370199078+1893318602)
ttm_cap = yi(1765059102-1213190159+608398124)
ttm_div = yi('160985295.13')+yi('95127674.395')+yi('61467112.686')
ttm_int = yi(652271535-341645598+293388240)-ttm_div
ttm_free = ttm_ocf-ttm_cap-ttm_int
for k,v in [('rev_yi',ttm_rev),('attr_np_yi',ttm_np),('capex_yi',ttm_cap),('ocf_yi',ttm_ocf)]:
    check('第1章TTM '+k,v.quantize(D('.0001')),D(one['period_summary_metrics']['TTM'][k]))
old = three['module_d_ocf_capex_fcfe']['fcfe_3tier_table']['TTM_26Q3']
check('现金购建差异',ttm_cap-yi(old['cash_capex']),yi(188689436))
nine_free = yi(1893318602-608398124-293388240)+yi('61467112.686')
half_div, buy_nov = yi(1456985583)*D('.068'),yi(149989900)
th0, rs0 = D('42.685918'),D('29.555578')
check('泰厂收入',two['llit_thailand_hist']['2026H1']['rev']/5000,th0)
check('塞厂收入',two['serbia_hist']['2026H1']['rev']/5000,rs0)
eg_cap, eg_wc, eg_loan, eg_da = map(D,('16.962140','1.083810','12.842172','.724737'))
check('埃及投资',eg_cap+eg_wc+D('.300013'),D('18.345963'))
check('资金来源',eg_loan+D('5.503791'),D('18.345963'))
other_rev = ttm_rev-th0-rs0
drag, tax, cm = map(D,('.124','.15','.28'))
# 将双厂净利转换为集团融资前的经营贡献代理。H1 只校准总毛利，不声称还原了分部利润表。
other_gm = (yi(12733281882-10722938708)*2-D('3.589866')/(1-tax)
            +D('.3006')-drag*(th0+rs0))/(yi(12733281882)*2-th0-rs0)
material = (1-other_gm)*D('.7392')
history = dict(assets=yi(46652015946), debt=debt0, cash=cash0, equity=book0, short=short0,
    mv=mv, pb=pb, implied_roe=roe_req, implied_np=roe_req*book0, ttm_rev=ttm_rev, ttm_np=ttm_np,
    ttm_ocf=ttm_ocf, ttm_capex=ttm_cap, ttm_div=ttm_div, ttm_interest=ttm_int,
    ttm_free_pre_lease_bills=ttm_free, old_minus_new=yi(old['exbill_cash_fcfe'])-ttm_free,
    ttm_yield=ttm_free/mv, nine_free_before_lease_bills=nine_free,
    q3_gm=1-yi(16734846882-10722938708)/yi(6884893023),
    q3_asp=D('683193.56')/D('2396.37'), nine_dso= D(5017374053+5094375471)*273/2/19618174905,
    q4_dividend=half_div, q4_buyback=buy_nov-yi(59999924), fxpos=fxpos, related=rpt,
    other_gm=other_gm, other_rev=other_rev, material_weight=material,
    fx_stress=(fxpos['EUR']-fxpos['USD'])*D('.05'), inventory_5pct=yi(6348608189)*D('.05'))

# 每行依次为 26Q4、27、28、29。百分数以百分数输入，金额为当期亿元。
fields = 'volume mat_gap th_util th_margin rs_native eu_loss capture fx_pair hedge oci wc legacy_cap egypt_pct rate egypt_rate roll short_pct extra_inv project egypt_load'.split()
params = {
'悲观': [
'100 6 76 5 54 80 10 2 0 -2 2 3 0 2.5 5.5 90 56 1 0 0',
'99 5 72 4 52 85 15 5 0 -4 9 12 65 3.3 5.5 85 60 2 3.8 0',
'100 4 72 5 52 85 20 4 0 -3 8 12 35 3.6 5.5 85 63 1 .7 0',
'102 3 75 6 54 80 25 3 0 -2 6 12 0 3.6 5.5 90 63 0 0 25'],
'基准': [
'102 4 80 7 59 55 25 1 0 -1 1 2.5 0 2.3 4 97 55 .5 0 0',
'104 1 81 8 61 60 55 2 20 -1 5 10 50 2.5 4 95 54 0 1 0',
'107 0 83 9 64 60 70 1 30 -.5 5 10 50 2.5 4 95 53 0 0 0',
'110 -1 84 10 67 60 75 0 40 0 5 10 0 2.5 4 95 52 0 0 60'],
'乐观': [
'103 1 83 10 62 45 45 0 10 0 0 2 0 2.2 2.34 100 54 0 0 0',
'107 -3 88 13 73 70 85 -2 60 1 3 8 40 2.2 2.34 100 50 0 0 0',
'112 -4 90 14 78 75 90 -1 70 1 4 8 60 2.2 2.34 100 48 0 0 0',
'117 -4 90 15 80 80 95 0 70 0 4 8 0 2.2 2.34 100 45 0 0 90']}
params = {s:[dict(zip(fields,map(D,line.split()),strict=True)) for line in rows] for s,rows in params.items()}
# 失单池采用国内直发估算 41.78 亿 × 输欧份额假设。泰国不直接适用对华税率。
eu_pct = dict(悲观=D('.40'),基准=D('.30'),乐观=D('.30'))
buy = dict(悲观=D('2'),基准=D('2.5'),乐观=D('3'))
cash_floor, cash_max = D(22), D(30)


def m(v):
    return v.quantize(D('1e-10'))  # 亿元到分


def simulate(s, change=None, audit=False, build=True):
    change = change or {}
    project_loan = eg_loan if build else Z
    quarters, periods = {}, {}
    cash, book, bank, egypt = cash0, book0, debt0, Z
    prev_np, short, min_cover = Z, short0, D(10)
    for i, orig in enumerate(params[s]):
        year = str(2026+i)
        name = year if i else '2026Q4'
        p = orig.copy()
        if i:
            for k, v in change.items():
                if k in p:
                    p[k] += v
        if not build:
            p['egypt_pct'] = p['egypt_load'] = Z
        count = 4 if i else 1
        beg_book, beg_debt, beg_cash = book, bank+egypt, cash
        # 年初短债按季等额到期，单列埃及投产后的本金。期内到期的租赁假设等额续租。
        due = (short-(project_loan/10 if i==3 else 0))/4
        th_rev = th0*p['th_util']/D('80.96')/4
        th_net = th_rev*p['th_margin']/100
        loss = D('41.78')*eu_pct[s]*p['eu_loss']/100*(D(27)/365 if not i else D('.25'))
        ceiling = rs0/D('.60')/4
        rs_base = ceiling*p['rs_native']/100
        transfer = min(ceiling-rs_base,loss*p['capture']/100)
        rs_rev = rs_base+transfer
        rs_op = (rs_rev-rs0/4)*cm-D('.3006')/4
        rs_net = rs_op-tax*max(rs_op,Z)
        rest = other_rev*p['volume']/400
        rest_gm = other_gm-material*p['mat_gap']/100
        eg_rev = D('11.778')*p['egypt_load']/400
        eg_op = eg_rev*D('.20')-(eg_da/4 if build and i==3 else Z)
        rev = rest-loss+th_rev+rs_rev+eg_rev
        # 失去的原单按 8% 净贡献反推税前影响。只给实际承接量增计塞厂贡献。
        op = rest*(rest_gm-drag)-loss*D('.08')/(1-tax)+th_net/(1-tax)+rs_op+eg_op
        gp = op+drag*rev
        fx = (fxpos['EUR']-fxpos['USD'])*p['fx_pair']/100*(1-p['hedge']/100)/count
        rows = []
        for q in ([4] if not i else range(1,5)):
            key = year+'Q'+str(q)
            draw = m(eg_loan*p['egypt_pct']/400)
            eg_pay = project_loan/40 if i==3 else Z
            cap_int = m((egypt+draw/2)*p['egypt_rate']/400) if i in (1,2) else Z
            interest = m(bank*p['rate']/400+(egypt*p['egypt_rate']/400 if i==3 else Z))
            impair = (p['project']+p['extra_inv']) if q==4 else Z
            pretax = m(op+fx)-interest-impair
            taxes = m(max(Z,pretax)*tax)
            ni = pretax-taxes
            da = m(yi(953663429)/2+(eg_da/4 if build and i==3 else Z))
            provision = m(rev*D('.012'))+impair
            wc = p['wc']/count+(eg_wc if build and i==3 and q==1 else Z)
            ocf = ni+da+provision+interest-wc
            capex = p['legacy_cap']/count+m(eg_cap*p['egypt_pct']/400)
            lease = D('.05')
            free = ocf-capex-interest-cap_int-lease
            div = m(half_div) if not i else (m(max(Z,prev_np*D('.30')-(half_div if i==1 else Z))) if q==2 else Z)
            bb = buy_nov-yi(59999924) if not i else (buy[s]-buy_nov if i==1 and q==2 else Z)
            rolled = m(due*p['roll']/100)
            leakage = m(due)-rolled
            available = cash+free-div-bb+draw-eg_pay-leakage
            need = max(Z,cash_floor-available)
            sweep = max(Z,available-cash_max)
            end_cash = available+need-sweep
            end_bank = bank-leakage+need-sweep
            end_eg = egypt+draw-eg_pay
            end_debt = end_bank+end_eg
            end_book = book+ni+p['oci']/count-div-bb
            end_short = m(end_bank*p['short_pct']/100)+project_loan/40*max(0,min(4,(i-2)*4+q))
            cover = end_cash/end_short
            gearing = (end_debt-end_cash)/end_book
            min_cover = min(min_cover,cover)
            if audit:
                def test(label,x,y=True):
                    check(s+key+label,x,y)
                test('现金',end_cash-cash,free-div-bb+end_debt-bank-egypt)
                test('净债',end_debt-end_cash-(bank+egypt-cash),div+bb-free)
                test('归母权益',end_book-book,pretax-taxes+p['oci']/count-div-bb)
                test('FCFE',free,ni+da+provision-wc-capex-cap_int-lease)
                test('经营利润',m(gp-drag*rev+fx),pretax+interest+impair)
                test('承接边界',Z<=transfer<=loss and rs_rev<=ceiling and th_rev<=th0*100/D('80.96')/4)
                test('现金边界',cash_floor<=end_cash<=cash_max and end_debt>=end_short>0)
                test('续贷',leakage+rolled,m(due))
            r = dict(rev=m(rev), gp=m(gp), gm=gp/rev, th_rev=m(th_rev), th_net=m(th_net),
                     rs_rev=m(rs_rev), rs_net=m(rs_net), rs_margin=rs_net/rs_rev, rs_util=rs_rev/ceiling,
                     lost=m(loss), diverted=m(transfer), eu_op=m(transfer*cm-loss*D('.08')/(1-tax)),
                     egypt_rev=m(eg_rev), egypt_op=m(eg_op), fx=m(fx), pretax=pretax, tax=taxes,
                     ni=ni, da=da, impairment=impair, provision=provision, wc=wc, ocf=ocf, capex=capex,
                     int_paid=interest, capitalized_interest=cap_int, lease=lease, fcfe=free,
                     dividend=div, buyback=bb, oci=p['oci']/count, due=m(due), rolled=rolled,
                     egypt_draw=draw, egypt_paid=eg_pay, pre_funding_cash=available, new_required=need,
                     sweep=sweep, cash=end_cash, debt=end_debt, short=end_short, cover=cover,
                     net_debt=end_debt-end_cash, equity=end_book, gearing=gearing)
            quarters[key] = r
            rows.append(r)
            bank, egypt, cash, short, book = end_bank, end_eg, end_cash, end_short, end_book
        flows = list(r)[:list(r).index('cash')]
        total = {k:sum(t[k] for t in rows) for k in flows}
        total.update({k:r[k] for k in list(r)[len(flows):]})
        total.update(gm=gp/rev, rs_util=rs_rev/ceiling, rs_margin=rs_net/rs_rev,
                     min_pre_cash=min(t['pre_funding_cash'] for t in rows),
                     min_cover=min(t['cover'] for t in rows))
        del total['pre_funding_cash']
        prev_np = total['ni']+(yi(64046396) if not i else Z)
        total['fy_np'] = prev_np
        total['roe'] = prev_np*2/((beg_book if i else yi(23099979925))+book)
        total['fy_free_proxy'] = total['fcfe']+(nine_free if not i else Z)
        if audit:
            check(s+name+'年内净债桥',total['net_debt']-(beg_debt-beg_cash),
                  total['dividend']+total['buyback']-total['fcfe'])
        periods[name] = total
    if audit:
        check(s+'埃及本金',egypt,eg_loan*D('.90'))
        check(s+'建设投资',sum(t['capex'] for t in periods.values())-sum(t['legacy_cap'] for t in params[s]),eg_cap)
        check(s+'回购上限',sum(t['buyback'] for t in periods.values())+yi(59999924),buy[s])
    return dict(periods=periods,quarters=quarters, min_cover=min_cover)


scenarios = {s:simulate(s,audit=True) for s in params}
sensitivity = {}
base = scenarios['基准']['periods']
for label, change in {
        '原料未传导涨幅+1pct':dict(mat_gap=D(1)),
        '塞厂本地利用率-10pct':dict(rs_native=D(-10)),
        '承接率-20pct':dict(capture=D(-20)),
        '泰厂净利率-3pct':dict(th_margin=D(-3)),
        '美元再跌欧元再涨各3pct':dict(fx_pair=D(3)),
        '存量利率+100bp':dict(rate=D(1)),
        '续贷率-10pct':dict(roll=D(-10)),
        '每年多占用5亿':dict(wc=D(5)),
        '埃及利率+150bp':dict(egypt_rate=D('1.5'))}.items():
    run = simulate('基准', change)['periods']
    sensitivity[label] = {y:{k:run[y][k]-base[y][k] for k in ('ni','fcfe','debt','net_debt','new_required','cover')}
                          for y in ('2027','2028','2029')}
check('首年增占资金的现金影响', sensitivity['每年多占用5亿']['2027']['fcfe'],D(-5))
check('原料敏感度方向',sensitivity['原料未传导涨幅+1pct']['2027']['ni']<0)
check('转单敏感度方向',sensitivity['承接率-20pct']['2027']['ni']<0)
# 固定利息和现金占用，各季等幅移动毛利率，按季检验税后结果。
thresholds = {}
for year,r in base.items():
    if year=='2026Q4':
        continue
    yr_rows = [v for k,v in scenarios['基准']['quarters'].items() if k.startswith(year)]
    def net(gm):
        taxable = [v['pretax']+(gm-r['gm'])*v['rev'] for v in yr_rows]
        # 保持各季实算到分的税费尾差，连续求解边际税额变化。
        return r['ni']+sum(t-v['pretax']-tax*(max(t,Z)-max(v['pretax'],Z))
                           for t,v in zip(taxable,yr_rows))
    def gm_for(target):
        lo,hi = Z,D(1)
        for _ in range(90):
            mid = (lo+hi)/2
            if net(mid)>target:
                hi = mid
            else:
                lo = mid
        check(year+'税后门槛'+str(target),m(net(mid)),m(target))
        return mid
    free_zero_ni = r['ni']-r['fcfe']
    thresholds[year] = dict(gm_zero_profit=gm_for(Z),gm_zero_free=gm_for(free_zero_ni),
        gm_free_after_returns=gm_for(free_zero_ni+r['dividend']+r['buyback']),
        gm_implied=gm_for(roe_req*book0), wc_extra_room=r['fcfe']-r['dividend']-r['buyback'],
        wc_days_room=(r['fcfe']-r['dividend']-r['buyback'])*365/r['rev'])
    check(year+'原点归母',m(net(r['gm'])),r['ni'])
no_egypt = {s:simulate(s,build=False)['periods'] for s in params}
for s in params:
    check(s+'不建厂对照',no_egypt[s]['2026Q4'],scenarios[s]['periods']['2026Q4'])
    check(s+'不建厂无项目提款',sum(t['egypt_draw'] for t in no_egypt[s].values()),Z)
history['capture_breakeven'] = D('.08')/(1-tax)/cm
history['cash_hit_10pct_unrolled'] = short0/10
history['new_fy25_free_pre_lease'] = yi(1988798172-1765059102-652271535+379047209)
history['fy25_full'] = history['new_fy25_free_pre_lease']-yi(26554286+264309175)
history['fy25_non_cash_bill'] = yi(264309175)
history['rate100bp'] = debt0/100
history['div_cover_debt'] = cash0/short0
history['nine_gm'] = 1-yi(16734846882)/yi(19618174905)
history['rs_break_even'] = D('.60')*(1+D('.3006')/(cm*rs0))
history['fx_thb_rsd_5pct'] = (fxpos['THB']+fxpos['RSD'])*D('.05')
history['rpt_5pct'] = rpt*D('.05')
history['q3_asp_minus_cost_yoy_pp'] = D('4.40')-D('15.17')
history['q3_net_gearing'] = (debt0-cash0)/book0
history['q3_nine_dio'] = D(5471814965+6348608189)*273/2/16734846882
history['q3_gross_1pt'] = yi(6884893023)/100
history['q3_per_tire_yuan'] = D('2396.37')/10000
history['royalty_tax_5pct'] = yi(7638429986)*D('.05')
history['gross_loan_interest_delta'] = eg_loan*D('.01')
history['fy25_free_ex_lease_with_bills'] = history['new_fy25_free_pre_lease']-yi(264309175)
for s,run in scenarios.items():
    for key,v in run['quarters'].items():
        v['signals'] = dict(
            gm='红' if v['gm']<D('.15') else '绿' if v['gm']>=D('.18') else '黄',
            cover='红' if v['cover']<D('.30') or v['new_required']>0 else '绿' if v['cover']>=D('.50') else '黄',
            debt='红' if v['debt']>=160 else '绿' if v['debt']<debt0 else '黄',
            serbia='红' if v['rs_net']<=0 else '绿' if v['rs_util']>=D('.85') else '黄')
    for year,v in run['periods'].items():
        v['after_returns'] = v['fcfe']-v['dividend']-v['buyback']
        v['egypt_net_debt_delta'] = v['net_debt']-no_egypt[s][year]['net_debt']
        v['unbudgeted_bill_stress'] = v['after_returns']-yi(264309175)*(D('.25') if year=='2026Q4' else 1)
check('基准27新增票据压力转负',base['2027']['unbudgeted_bill_stress']<0)
check('利率上行压低FCFE',sensitivity['存量利率+100bp']['2027']['fcfe']<0)
check('现金反事实27',no_egypt['基准']['2027']['fcfe']>base['2027']['fcfe'])
check('组间2027净债顺序',scenarios['悲观']['periods']['2027']['net_debt']>base['2027']['net_debt']>scenarios['乐观']['periods']['2027']['net_debt'])
check('2027分配覆盖门槛',thresholds['2027']['gm_free_after_returns']>thresholds['2027']['gm_zero_free'])
check('2027预期门槛',thresholds['2027']['gm_implied']>thresholds['2027']['gm_free_after_returns'])
out = dict(as_of='2026-12-14',price_as_of='2026-12-11',units='CNY 1e8. Input percentages 0-100, output ratios decimal.',
    sources=sources, history=history, inputs=params, eu_share=eu_pct, repurchase_total=buy,
    scenarios=scenarios, sensitivity=sensitivity, thresholds=thresholds, no_egypt=no_egypt,
    tests=dict(passed=len(checks),failed=0,labels=checks))
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
print(len(checks),'checks passed')
for s,run in scenarios.items():
    print(s)
    for yr,r in run['periods'].items():
        print(yr,*[round2(r[k]*(100 if k in ('gm','gearing','roe') else 1)) for k in
            'rev gm ni fy_np roe ocf capex fcfe debt cash net_debt gearing cover new_required'.split()])

