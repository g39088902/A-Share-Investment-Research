"""美团补充第4章的条件试算。Python 3.10+，无外部依赖。金额均为人民币元。
直接运行重建同目录 JSON。所有预测和成本输入均为假设，来源和边界见正文。
"""
from pathlib import Path
import json
from math import ceil, isclose

OUT = Path(__file__).with_name("无人配送补充第4章_四层回报复算数据_20261216.json")
# 每站到柜的适配需求。午、晚、次峰、谷。全年停飞日和日内可用时长分开。
BANDS = [(1.5, .28), (2, .24), (5.5, .30), (7, .18)]
YEAR, LIFE, RATE, TAX = 365, 3, .10, .25
TOTAL, SPEED, DAILY, SYSTEM = 3000, 5, 150, 72000
VISITS, NEW_MARGIN = 2, 4.5
RD, START, WC, EXIT = 30000, 36000, 5000, 3000
COST = dict(energy_battery=.65, packaging=.35, loading=.55, intervention=.20,
            relay=0, claims=.15, fallback=.30)
V = sum(COST.values())
CRF = RATE / (1 - (1 + RATE)**-LIFE)


def route(k, demand, hours, cycle, first, repeat):
    # k 套并联，每套 2 架，站口能力按 12 单/小时。cycle 已含空返与交接。
    capacity = k * min(12, 2 * 60 / cycle)
    by_band = [min(demand * p, capacity * h * hours / 16) for h, p in BANDS]
    spare = capacity * BANDS[-1][0] * hours / 16 - by_band[-1]
    added = min(max(0, spare), first * (1 + VISITS * repeat))
    q = sum(by_band)
    return dict(by_band=by_band, shifted=q, added=added, limit=capacity * hours,
                idle_hours_per_plane=hours - (q + added) * cycle / (120 * k) if k else 0)


def pv(flows, rate=RATE):
    return sum(c / (1 + rate)**t for t, c in enumerate(flows))


def project(k=1, demand=200, hours=16, cycle=10, days=330, price=50000,
            labor=5, drag=None, discount=.10, first=0, repeat=0, extra=0,
            stations=3, system=SYSTEM, subsidy=0, variable=V, rate=RATE, transfer=0, ramp=1):
    """第1年一个改造点，第2年起最多三个。高自动化每点增配一套新建站。
    负项以正额列示，营运资金释放记负。税损只结转，期末账面残值处置。
    """
    assert k in (0, 1, 2) and 0 <= hours <= 16 and 0 <= days <= YEAR
    assert 1 <= stations <= 3 and demand * stations <= TOTAL and 0 <= repeat <= 1
    assert 0 <= transfer <= 1 and 0 <= ramp <= 1
    if drag is None:
        drag = [0, .005, .02][k]
    a = route(k, demand, hours, cycle, first, repeat)
    unit = (price + 10000) + (k - 1) * (2 * price + 20000) if k else 0
    n = stations if k else 0
    cohorts = {0: int(k > 0), 1: max(0, n-1)}
    # 期末先完成当年运营，再为次年扩建或更新。第6年全部处置。
    rows, loss, cumulative = [], 0, 0
    for t in range(7):
        active = sum(c for y, c in cohorts.items() if y < t)
        new_sites = cohorts.get(t, 0)
        renew = cohorts.get(t-LIFE, 0)
        scale = ramp if t == 1 else 1
        # 转自旧柜的单量原先也花同额变动费和折让，转单后两边抵销。
        shifted = active * a['shifted'] * (1 - transfer) * scale
        added = active * a['added'] * scale
        speed = SPEED * (1 - drag * active / 3 * scale * (1 - transfer))
        rider_hours = (TOTAL - shifted) / speed
        drag_cost = (rider_hours - (TOTAL - shifted) / SPEED) * SPEED * labor * days
        labor_saved = shifted * labor * days
        new_contrib = added * NEW_MARGIN * days
        direct = (shifted + added) * (variable + extra + discount) * days
        fixed = (active * k * DAILY * YEAR + system) if active else 0
        ebitda = labor_saved + new_contrib - direct - drag_cost - fixed
        dep = active * unit / LIFE
        economic = ebitda - active * unit * (rate / (1 - (1 + rate)**-LIFE))
        setup = (RD + START) if t == 0 and n else 0
        grant = subsidy * n if t == 2 else 0
        close = EXIT * n if t == 6 else 0
        salvage = cohorts[1] * unit / LIFE if t == 6 else 0
        taxable = ebitda - dep - setup + grant - close - loss
        loss, tax = max(0, -taxable), TAX * max(0, taxable)
        dwc = (new_sites - (n if t == 6 else 0)) * WC * k
        capex = (new_sites + renew) * unit
        fcf = ebitda + grant - setup - capex - dwc + salvage - close - tax
        cumulative += fcf / (1 + rate)**t
        rows.append(dict(year=t, active=active, shifted_day=shifted, new_day=added,
                         rider_speed=speed, rider_hours_open_day=rider_hours,
                         labor_saved=labor_saved, additional_margin=new_contrib, direct=direct,
                         rider_penalty=drag_cost, fixed_cash=fixed, ebitda=ebitda,
                         economic_annual=economic, depreciation=dep, tax_loss=loss, tax=tax,
                         setup=setup, build=unit * new_sites, replace=unit * renew, wc_change=dwc,
                         grant=grant, salvage=salvage, exit=close, fcf=fcf, cumulative_pv=cumulative))
    return dict(route=a, annual=rows, npv=cumulative)


def solve(f, low, high):
    lo = f(low)
    if lo * f(high) > 0:
        return None
    for _ in range(60):
        mid = (low + high) / 2
        if lo * f(mid) <= 0:
            high = mid
        else:
            low = mid
    return (low + high) / 2


def stats(result):
    rows = result['annual']
    flows = [r['fcf'] for r in rows]
    # 对本章现金流另验根的唯一性。仅在回收后不再转负时确认回收。
    irr = None
    if min(flows) < 0 < max(flows):
        # x=1/(1+r)>0。乘 (1+x)^m 不改正根，系数仅变号一次即证唯一。
        poly = flows[:]
        for _ in range(50):
            nz = [a for a in poly if a]
            if sum(a*b < 0 for a,b in zip(nz, nz[1:])) == 1:
                break
            poly = [a+b for a,b in zip(poly+[0], [0]+poly)]
        else:
            raise ValueError('需单独检查多重 IRR')
        irr = solve(lambda r: pv(flows, r), -.95, 10)
        if irr is None or abs(pv(flows, irr)) > 1e-5:
            raise ValueError('IRR 未收敛')
    pvs = [r['cumulative_pv'] for r in rows]
    payback = next((t for t in range(1, 7) if min(pvs[t:]) >= 0), None) if flows[0] else None
    return dict(result, irr=irr, discounted_payback_year_end=payback)


def npv(**kw):
    return project(**kw)['npv']


def table(x, xs, y, ys, **fixed):
    return dict(rows=x, row_values=xs, cols=y, col_values=ys, fixed=fixed,
                npv_yuan=[[npv(**{x: a, y: b}, **fixed) for b in ys] for a in xs])


def run():
    base = {name: stats(project(i)) for i, name in enumerate(('manual', 'mixed', 'high'))}
    varied = dict(single=dict(stations=1), without_drag=dict(drag=0),
                  new_bundle_cost=dict(price=110000), cycle15=dict(cycle=15),
                  old_orders=dict(transfer=.2), first_year_half=dict(ramp=.5),
                  grant_y2=dict(subsidy=20000), tighter=dict(discount=.09),
                  one_more_day=dict(days=331), one_more_candidate=dict(demand=201),
                  relay_no_savings=dict(extra=2.7), no_new_discount25=dict(discount=.25),
                  n2=dict(stations=2), sink_system=dict(system=0),
                  v_low=dict(variable=V-.3+.14), v_high=dict(variable=V-.3+.71),
                  high_no_drag=dict(k=2, drag=0), short_days=dict(days=300),
                  thin=dict(demand=16), full_relay=dict(extra=1), optimized=dict(labor=4.5),
                  old_and_ramp=dict(transfer=.2, ramp=.5), extra_demand=dict(first=6, repeat=.5))
    stress = {name: dict(changes=kw, result=stats(project(**kw))) for name, kw in varied.items()}
    roots = {}
    for key, low, high in [('demand', 16, 500), ('labor', 3, 10), ('discount', 0, 1),
                           ('price', 0, 150000), ('drag', 0, .05), ('days', 200, 365),
                           ('system', 0, 120000), ('hours', 0, 16), ('variable', 1, 4)]:
        roots[key] = solve(lambda a: npv(**{key: a}), low, high)
    roots['repeat_at_025'] = solve(lambda r: npv(first=6, repeat=r, discount=.25), 0, 1)
    roots['high_demand'] = solve(lambda a: npv(k=2, demand=a), 200, 1000)
    roots['demand_transfer20'] = solve(lambda a: npv(transfer=.2, demand=a), 200, 1000)
    roots['shifted'] = route(1, roots['demand'], 16, 10, 0, 0)['shifted']
    roots['daily_high'] = route(2, roots['high_demand'], 16, 10, 0, 0)['shifted']
    matrices = [
        table('demand', [100, 160, 200, 210, 240, 300], 'labor', [4, 4.5, 5, 5.5, 6]),
        table('hours', [8, 10, 12, 14, 16], 'price', [20000, 35000, 50000, 65000, 100000]),
        table('discount', [0, .1, .2, .25, .3, .4], 'repeat', [0, .25, .50, .75, 1], first=6)]
    unit = dict(crf=CRF, legacy=260*365/(330*2.8),
                local=(DAILY*YEAR+60000*CRF)/(330*2.7),
                shared=(DAILY*YEAR+60000*CRF+SYSTEM/3)/(330*2.7),
                new=(DAILY*YEAR+120000*CRF)/(330*2.7),
                double=(2*DAILY*YEAR+180000*CRF+SYSTEM/3)/(330*2.7))
    unit['plane_equivalent'] = unit['local']/2
    unit['district_daily_costs'] = [(TOTAL - v['route']['shifted']*3) * SPEED * 5 /
                                   v['annual'][2]['rider_speed'] for v in base.values()]
    unit['district_year_costs'] = [TOTAL*5*YEAR-v['annual'][2]['economic_annual']
                                   for v in base.values()]
    unit['local_annual'] = 138*330*2.7-DAILY*YEAR-60000*CRF
    unit['required_route_per_hour'] = roots['shifted']/16
    unit['drag_limit'] = solve(lambda x: project(drag=x)['annual'][2]['economic_annual'], 0, .1)
    unit['annual_cushion'] = base['mixed']['annual'][2]['economic_annual'] / (414 * 330)
    # 架次口径，假设活跃点数和可飞比例，非点位实测值。
    flights = {n: dict(flights_per_calendar_day=280000/(273*n),
                       paid_per_flight_required=roots['shifted']*(330/365)*273*n/280000)
               for n in (12, 15, 26)}
    other = dict(guangzhou={q: 5-.8-.1-(120000+84000*CRF)/(330*q) for q in (60, 120, 180)},
                 van_daily=150+8000/30/10, van_threshold=ceil((150+8000/30/10)/(5-1.5)),
                 microfreight_trips=ceil((150+8000/30/10)/(90-25)),
                 old_site_before=(120*330*2.7-DAILY*YEAR-120000*CRF),
                 old_site_after=((120-3*138*.2/12)*330*2.7-DAILY*YEAR-120000*CRF))
    inputs = dict(days=330, calendar=YEAR, life=LIFE, rate=RATE, tax=TAX, total_existing=TOTAL,
                  speed=SPEED, labor=5, per_kit_fixed=DAILY, system=SYSTEM, costs=COST,
                  upkeep_years=[3,4], pilot_rd=RD, compliance_training=START, wc_per_kit=WC,
                  exit_per_site=EXIT, site_hardware=50000, site_setup=10000, discount=.1,
                  demand=200, bands=BANDS, hours=16, cycle=10, planes_per_kit=2, port_per_hour=12,
                  drag=[0,.005,.02], additional_pre_delivery=NEW_MARGIN, repeat_orders=VISITS)
    checks = []

    def check(label, actual, expected):
        if not isclose(actual, expected, abs_tol=1e-6, rel_tol=1e-11):
            raise ValueError((label, actual, expected))
        checks.append(label)

    check('variable components', V, 2.2)
    check('bands hours', sum(h for h, p in BANDS), 16)
    check('bands share', sum(p for h, p in BANDS), 1)
    check('ch3', ceil(unit['legacy']), 103)
    for i, (name, c) in enumerate(base.items()):
        check(name+' output', c['route']['shifted'], [0,138,180][i])
        cash = [r['fcf'] for r in c['annual']]
        check(name+' pv', pv(cash), c['npv'])
        if i:
            check(name+' irr', pv(cash, c['irr']), 0)
        check(name+' wc', sum(r['wc_change'] for r in c['annual']), 0)
        check(name+' assets', sum(r['build']+r['replace']-r['depreciation']-r['salvage']
                                   for r in c['annual']), 0)
        for r in c['annual']:
            label = name + str(r['year'])
            check(label+' demand', r['rider_hours_open_day']*r['rider_speed']+r['shifted_day'], TOTAL)
            check(label+' wage', (600-r['rider_hours_open_day'])*25*330,
                  r['labor_saved']-r['rider_penalty'])
            check(label+' cash', r['economic_annual'] + r['active']*[0,60000,180000][i]*CRF
                  -r['tax']-r['setup']-r['build']-r['replace']-r['wc_change']+r['salvage']-r['exit'],
                  r['fcf'])
    for key in ('demand','labor','discount','price','drag','days','system','variable'):
        check('root '+key, npv(**{key: roots[key]}), 0)
    check('repeat root', npv(discount=.25, first=6, repeat=roots['repeat_at_025']), 0)
    check('high root', npv(k=2, demand=roots['high_demand']), 0)
    check('transfer root', npv(transfer=.2, demand=roots['demand_transfer20']), 0)
    check('grid A', matrices[0]['npv_yuan'][2][2], base['mixed']['npv'])
    check('grid B', matrices[1]['npv_yuan'][4][2], base['mixed']['npv'])
    check('grid C', matrices[2]['npv_yuan'][1][2], stress['extra_demand']['result']['npv'])
    check('no saving', stress['relay_no_savings']['result']['annual'][2]['labor_saved'],
          stress['relay_no_savings']['result']['annual'][2]['direct'])
    check('transfer original', stress['old_orders']['result']['annual'][2]['shifted_day'], 414*.8)
    check('retention', stress['extra_demand']['result']['annual'][2]['new_day'], 36)
    check('15 min cycle', stress['cycle15']['result']['route']['shifted'], 108)
    check('no output on closure', project(hours=0)['route']['shifted'], 0)
    result = dict(date='2026-12-16', units='人民币元，年末现金流，单/可飞日。除报道架次与点位外，经营和资本参数均为条件假设。',
                  sources=['https://www.sz.gov.cn/cn/xxgk/zfxxgj/gqdt/content/post_12976422.html',
                           'https://www.szlhq.gov.cn/bmdt/content/post_13052165.html',
                           'https://www.meituan.com/news/NN230322000052122',
                           'https://huacheng.gz-cmc.com/pages/2025/12/25/SF14880232981a3930aa3741a4bc3fdd.html',
                           'https://www.haizhu.gov.cn/hzdt/ztlm/dkjj/hhr/cjhx/content/post_10678783.html'],
                  inputs=inputs, cases=base, breakeven=unit, thresholds=roots, matrices=matrices,
                  longhua_flight_test=flights, comparisons=other, stress=stress,
                  verification=dict(passed=len(checks), labels=checks))
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)+'\n',
                   encoding='utf-8')
    print(OUT.name, len(checks), 'checks passed')


if __name__ == '__main__':
    run()
