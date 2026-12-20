"""06862.HK 第一章。运行 python verify_ch1_20261219.py（PyMuPDF）。
报告页码按印刷页。千元为默认金额单位，情景另用亿元。避免二进制浮点入模。
"""
from decimal import Decimal as D, getcontext
from pathlib import Path
import hashlib
import json
import re
import pymupdf

getcontext().prec = 28
ROOT = Path(__file__).resolve().parent
checks = {}


def check(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: {actual} != {expected}")
    checks[label] = actual


def pct(x, base):
    return D(x) * 100 / base


def clean(text):
    return re.sub(' +', ' ', re.sub('[A-Za-z]+', '', text).replace('\n', ' ')).strip()


def nums(line):
    return [int(x) for x in re.findall(r'\d+', line.replace(',', ''))]


def tenths(line):
    return [D(x) for x in re.findall(r'\b\d+\.\d\b', line)]


# 新增原件及压缩前校验信息，既有原件见立项清单。
sources = {
    "20180912_全球发售招股书.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2018/0912/ltn20180912020_c.pdf",
        "pages": 520,
        "characters": 488964,
        "source_bytes": 13097457,
        "archive_bytes": 13097457,
        "source_sha256": "ccc8881bfbb7db53d6c8f40ef1de41bf567ca5142682198145eec9c4e6658077",
        "archive_sha256": "ccc8881bfbb7db53d6c8f40ef1de41bf567ca5142682198145eec9c4e6658077"
    },
    "20190423_2018年年度报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2019/0423/ltn201904231110_c.pdf",
        "pages": 290,
        "characters": 548095,
        "source_bytes": 3974926,
        "archive_bytes": 3974926,
        "source_sha256": "b2bd879fef75aadc54c9f8c592cdaa50ef9410681357d16ee15b12c95faac99a",
        "archive_sha256": "b2bd879fef75aadc54c9f8c592cdaa50ef9410681357d16ee15b12c95faac99a"
    },
    "20190912_2019年中期报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2019/0912/ltn20190912232_c.pdf",
        "pages": 94,
        "characters": 161190,
        "source_bytes": 942100,
        "archive_bytes": 942100,
        "source_sha256": "b649b8bbf6fc8bf1e06308c265281cbb11220977ba04b706ba2b0a896ff8eb4b",
        "archive_sha256": "b649b8bbf6fc8bf1e06308c265281cbb11220977ba04b706ba2b0a896ff8eb4b"
    },
    "20200423_2019年年度报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2020/0423/2020042300581_c.pdf",
        "pages": 354,
        "characters": 656148,
        "source_bytes": 13749638,
        "archive_bytes": 13749638,
        "source_sha256": "847ecd64523d0b47d8a6acce51d45a5b1777bbd4a8bf42b40820485495d31b66",
        "archive_sha256": "847ecd64523d0b47d8a6acce51d45a5b1777bbd4a8bf42b40820485495d31b66"
    },
    "20200720_2019年报澄清公告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2020/0720/2020072000110_c.pdf",
        "pages": 2,
        "characters": 1177,
        "source_bytes": 154799,
        "archive_bytes": 154799,
        "source_sha256": "a2b6fdd7c4a4be8b2b2db34aa9e55c2cb5f04aa8238e0463e3fb0651fa6d7936",
        "archive_sha256": "a2b6fdd7c4a4be8b2b2db34aa9e55c2cb5f04aa8238e0463e3fb0651fa6d7936"
    },
    "20200915_2020年中期报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2020/0915/2020091500553_c.pdf",
        "pages": 86,
        "characters": 154222,
        "source_bytes": 7912506,
        "archive_bytes": 7912506,
        "source_sha256": "dbf4130920d89f6232b1d964c25c9eddec6e7baa1f89ec9fd85722d056097971",
        "archive_sha256": "dbf4130920d89f6232b1d964c25c9eddec6e7baa1f89ec9fd85722d056097971"
    },
    "20210426_2020年年度报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2021/0426/2021042601336_c.pdf",
        "pages": 362,
        "characters": 705819,
        "source_bytes": 3875282,
        "archive_bytes": 3875282,
        "source_sha256": "2ee63abb0ca7b08227402da3cf99bf00af55549a73401b5bbd455549c1672461",
        "archive_sha256": "2ee63abb0ca7b08227402da3cf99bf00af55549a73401b5bbd455549c1672461"
    },
    "20210923_2021年中期报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2021/0923/2021092301319_c.pdf",
        "pages": 94,
        "characters": 168555,
        "source_bytes": 8773599,
        "archive_bytes": 8773599,
        "source_sha256": "44ba91a408fbc46c57a75a0ce4e99c7cb9ea85dba9cbd38feb4fdb06178d994e",
        "archive_sha256": "44ba91a408fbc46c57a75a0ce4e99c7cb9ea85dba9cbd38feb4fdb06178d994e"
    },
    "20220426_2021年年度报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2022/0426/2022042601196_c.pdf",
        "pages": 374,
        "characters": 735124,
        "source_bytes": 10473429,
        "archive_bytes": 10473429,
        "source_sha256": "4663f2b236200b6d347405acaa28386ae9e40943b0dc66d4113303da83c9e81b",
        "archive_sha256": "4663f2b236200b6d347405acaa28386ae9e40943b0dc66d4113303da83c9e81b"
    },
    "20220922_2022年中期报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2022/0922/2022092200366_c.pdf",
        "pages": 86,
        "characters": 154466,
        "source_bytes": 3884359,
        "archive_bytes": 3884359,
        "source_sha256": "34f82c710a7173b0317bccc2d10cf3ec4f2d419cda87f360be51d4ee8d891b99",
        "archive_sha256": "34f82c710a7173b0317bccc2d10cf3ec4f2d419cda87f360be51d4ee8d891b99"
    },
    "20230426_2022年年度报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2023/0426/2023042602020_c.pdf",
        "pages": 402,
        "characters": 801460,
        "source_bytes": 4159272,
        "archive_bytes": 4159272,
        "source_sha256": "f5ee013ad56aef4146032dbb9993a1294b521218e306888501e28cdf4367b052",
        "archive_sha256": "f5ee013ad56aef4146032dbb9993a1294b521218e306888501e28cdf4367b052"
    },
    "20230925_2023年中期报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2023/0925/2023092500330_c.pdf",
        "pages": 94,
        "characters": 163889,
        "source_bytes": 3053832,
        "archive_bytes": 3053832,
        "source_sha256": "c511698b103597847e80b58a83816d4fcd09ea4f0db4325295915c1ed6447349",
        "archive_sha256": "c511698b103597847e80b58a83816d4fcd09ea4f0db4325295915c1ed6447349"
    },
    "20240425_2023年年度报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0425/2024042501639_c.pdf",
        "pages": 406,
        "characters": 807100,
        "source_bytes": 12554733,
        "archive_bytes": 6708482,
        "source_sha256": "1b2d96fdbee912f6cd9dac2c8a90b0fafd989cb9ceedbe89e9d85a6df0ef921f",
        "archive_sha256": "ad5191d3c7d0a36cc3ef77f6908c6d71f48903ea799e201fe698d58b570bcd8f"
    },
    "20240923_2024年中期报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0923/2024092300569_c.pdf",
        "pages": 94,
        "characters": 161640,
        "source_bytes": 4349624,
        "archive_bytes": 4349624,
        "source_sha256": "7c6fe1a5f4e49628f77542c0d107b84827089f32c43bfbe93b374cb9d9696236",
        "archive_sha256": "7c6fe1a5f4e49628f77542c0d107b84827089f32c43bfbe93b374cb9d9696236"
    },
    "20260424_2025年度环境社会及管治报告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0424/2026042403014_c.pdf",
        "pages": 108,
        "characters": 66213,
        "source_bytes": 24442741,
        "archive_bytes": 6627746,
        "source_sha256": "6c24ea8c331ba45071f65464656c5108dcb678b8a604a6c5ce8f1792756d0784",
        "archive_sha256": "b20002593668c2e92afcff40a8b020d334941df17daab68d7120a21410858a4e"
    },
    "20260825_颐海国际_2026年中期业绩公告.pdf": {
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0825/2026082500419_c.pdf",
        "pages": 33,
        "characters": 20481,
        "source_bytes": 434841,
        "archive_bytes": 434841,
        "source_sha256": "892730f0a866ae872c4cf552529e5827038fc719251203c5f5c162f5ecf7d609",
        "archive_sha256": "892730f0a866ae872c4cf552529e5827038fc719251203c5f5c162f5ecf7d609"
    }
}
for filename, meta in sources.items():
    path = ROOT / filename
    check(filename, hashlib.sha256(path.read_bytes()).hexdigest(), meta['archive_sha256'])

# 各期管理层讨论，页序为同店、区域、员工。前三张表的客单/翻台在同店前一页。
loc = {
    '19H1': (14, 16, 22), '19FY': (20, 22, 28), '20H1': (15, 16, 23), '20FY': (22, 23, 29),
    '21H1': (16, 18, 24), '21FY': (24, 25, 31), '22H1': (15, 16, 23), '22FY': (26, 27, 34),
    '23H1': (16, 18, 24), '23FY': (24, 25, 32), '24H1': (18, 20, 28), '24FY': (27, 28, 36),
    '25H1': (19, 21, 29), '25FY': (26, 27, 35), '26H1': (20, 21, 29)
}
# 年报使用权资产附注的纯餐厅租约付款，按纯固定租约、含可变条款租约拆分。
rent = {19: (276,456976,339317), 20: (287,446471,320892), 21: (303,573180,453774),
        22: (332,587360,526292), 23: (348,514144,448191), 24: (211,524056,466335),
        25: (223,584702,551744)}
history = {}
for period, (a, b, e) in loc.items():
    year = int(period[:2])
    annual = period.endswith('FY')
    report = next(ROOT.glob(f'*_20{year}年{"年度" if annual else "中期"}报告.pdf'))
    with pymupdf.open(report) as doc:
        kpi, ss, geo, emp = [clean(doc[i].get_text()) for i in (a-1, a, b, e)]
        if annual:
            page, fixed, mixed = rent[year]
            rent_table = nums(clean(doc[page].get_text()))
            check(period+' rental inputs', fixed in rent_table and mixed in rent_table, True)
    worldwide = year < 22 or period == '22H1'
    area = ['一线','二线','三线及以下','中国大陆以外' if worldwide else '港澳台','合计']
    pairs = re.findall(r'(\d+) (\d+) [0-9.]+ *%', geo.replace(',','').split('積分計劃')[0])[::2]
    selected = pairs[:3] + pairs[-2:]
    counts, gross = [list(map(int, col)) for col in zip(*selected)]
    points, _, end, recognized = nums(geo.split('積分計劃')[1])[:4]
    if period not in ('25H1','25FY','26H1'):
        points = -points
    values = tenths(kpi.split('顧客人均消費')[-1])
    daily = tenths(ss.split('同店平均日')[-1])[:20]
    samples = [n for n in nums(ss.split('同店數量')[-1].split('(2)')[0]) if n > 3][:5]
    staff = int(re.search(r'([\d,]+) *名員工',emp)[1].replace(',',''))
    check(period+' store count', sum(counts[:4]), end)
    check(period+' geo total', counts[4], end)
    check(period+' gross', sum(gross[:4]), gross[4])
    check(period+' points', gross[4]+points, recognized)
    check(period+' sample count', sum(samples[:4]), samples[4])
    check(period+' table shape', len(daily), 20)
    geo_rows = {}
    for i, name in enumerate(area):
        j = [0,1,2,4,5][i] * 2
        y, z = daily[i*2:i*2+2]
        geo_rows[name] = dict(end=counts[i], sales_before_points_k=gross[i],
                              ticket=values[j], turns=values[j+12], ss_n=samples[i],
                              ss_daily_k=y, prior_ss_daily_k=z, ss_daily_yoy_pct=pct(y-z,z),
                              ss_turns=daily[i*2+10], prior_ss_turns=daily[i*2+11])
    start = 466 if year == 19 else 1349 if period == '22FY' else history[str(year-1)+'FY']['end']
    avg = D(start+end)/2
    # 同店日销配全店客单，桌均人数未披露，输出情景而非观测值。
    covers = daily[8]*1000/values[10]/daily[18]
    history[period] = dict(source=report.name, pages=[a-1,a,b,e], global_scope=worldwide,
                           start=start,end=end,mean_proxy=avg,staff=staff,group_staff_per_end=D(staff)/end,
                           points_k=points,revenue_k=recognized,period_wan_per_mean=recognized/avg/10,
                           table_proxy={str(q):covers/D(q) for q in ['2.5','3','3.5']},geo=geo_rows,
                           restaurant_rent_k=fixed+mixed if annual else None,
                           rent_page=page if annual else None,
                           rent_wan_per_mean=(fixed+mixed)/avg/10 if annual and year != 22 else None)

# FY24 年报 p.32 的 FY23 比较列，按有符号原值逐项扣除。
adjust23 = dict(interest=326889,tax_deduction=427470,associate=53372,jv=-7509,
                transfer=0,fx=84633,fv=52365,bond=788,finance=-351430,tax=-1337673)
check('FY23 official core',4495399-sum(adjust23.values()),5246494)
# FY24 p.16、FY25 p.15 五年回顾。FY22 含终止经营，不能与当年持续经营收入相除。
core = {20:(28614255,1183286),21:(41111624,-3486834),22:(34740957,1822604),
        23:(41453348,5246494),24:(42754687,6229880),25:(43225355,5403233)}
core_pct = {y:pct(v,r) for y,(r,v) in core.items()}

# 26H1 业绩公告 p.6–12、16–17、21–22，中报 p.66、83。序列均按 25H1,26H1。
rev = dict(main=[18580166,17836692],delivery=[927620,2051445],other_dining=[596548,1271364],
           food=[463724,902201],franchise=[90849,254278],other=[44387,20926])
cost = dict(material=[8243496,9289237],labor=[6988012,7093266],rent=[216201,224831],
            utilities=[700581,728516],da=[1155936,907929],travel=[109649,126228],other=[1086880,1510063])
labor = dict(board=[64434,41308],pay_and_outsourcing=[5718357,5990961],pension=[645251,563154],
             welfare=[556110,496803],equity=[3860,1040])
da = dict(ppe=[784924,534726],rou=[362517,364498],amort=[8495,8705])
# 同店为本次公告样本，按区域表积分前口径作差。
same = [[2727973,2744363],[6135166,5978131],[7007055,6928019],[700872,698348]]
total = [20703294,22336906]
op = [2408104,2513490]
net = [1754576,1763979]
noncore = [[140381,19217,184134,48505,110737,-164091,-120034,-872377],
           [105172,20435,43168,18317,28416,-88439,-83472,-793108]]
other_income_ex_interest = [290252-140381,259794-105172]
asset = [-15797-3896+71648,-53045-826-43515]
residual = [-16247-1946+21932,71-4466+3813]
for i, period in enumerate(['25H1','26H1']):
    check(period+' income',sum(x[i] for x in rev.values()),total[i])
    check(period+' main tie',rev['main'][i],history[period]['revenue_k'])
    check(period+' depreciation',sum(x[i] for x in da.values()),cost['da'][i])
    check(period+' staff cost',sum(x[i] for x in labor.values()),cost['labor'][i])
    check(period+' sample rounding k',sum(x[i] for x in same)-[16571065,16348861][i],[1,0][i])
    check(period+' official core',net[i]-sum(noncore[i]),op[i])
    check(period+' operating bridge',total[i]-sum(x[i] for x in cost.values())+
          other_income_ex_interest[i]+asset[i]+residual[i],op[i])

def delta(pair):
    return pair[1]-pair[0]


def rates(pair):
    a,b = [pct(v,t) for v,t in zip(pair,total)]
    return dict(amounts_k=pair,delta_k=delta(pair),yoy_pct=pct(delta(pair),pair[0]),
                prior_pct=a,current_pct=b,change_pp=b-a,rate_effect_k=D(pair[1])-D(pair[0])*total[1]/total[0])


regions = {}
for j,name in enumerate(area[:4]):
    g = [history[k]['geo'][name]['sales_before_points_k'] for k in ['25H1','26H1']]
    regions[name] = dict(gross_k=g,same_k=same[j],gross_change=delta(g),
                         same_change=delta(same[j]),outside_change=delta(g)-delta(same[j]))
check('regional bridge',sum(x['gross_change'] for x in regions.values())+32432-9457,delta(rev['main']))
check('own roll',1304+24-6-32,1290)
check('franchise roll',79+14+6,99)
pre_da = delta(op)+delta(cost['da'])
check('pre DA',pre_da,-142621)
check('pre DA ex asset swings',pre_da-delta(asset),6720)
check('group PPE 26H1',15590341-11729580-353737,3507024)
check('PPE movement',3511284+660417-534726-53045-46504+19525+273764-202457-743868+
      580485+59926-30537+12760,3507024)
check('leasehold improvements 25FY',11236599-9344782-290574,1601243)
check('FY25 closing stores',history['25FY']['end'],1304)
# ESG p.97 与 FY23 p.258。后两列是按职能拆分中的店长与总部。
staff_rows = {23:[153747,89233,64514,149551,1325,2871],
              24:[137178,80337,56841,133194,1276,2708],
              25:[125620,64624,60996,120559,1086,3975]}
for year,(n,full,part,store,mgr,hq) in staff_rows.items():
    check(str(year)+' by type',full+part,n)
    check(str(year)+' by function',store+mgr+hq,n)
    check(str(year)+' employee tie',n,history[str(year)+'FY']['staff'])
openings = [98,200,308,544,421]
check('2017-21 global openings',sum(openings),1571)
# 以26H1末TTM为静态基准，单位亿元。对老资产到期另做情景，不把关联上限当作支出。
sales = D(43225355+delta(total))/100000
profit = D(5403233+delta(op))/100000
main = D(37543043+delta(rev['main']))/100000
base_da = D(2182061+delta(cost['da']))/100000
base_turns = D('3.9')
unit = D('0.075')
margin = D('.25')
scenarios = {}
for name, counts, life in [('分散',[30,60,90],10),('中档',[60,120,180],7),('集中',[90,180,270],5)]:
    rows = []
    for i, count in enumerate(counts):
        extra = (sum(counts[:i])+D(count)/2)*unit/life
        check(name+str(i)+' capex roll',sum(counts[:i+1])*unit,extra*life+count*unit/2)
        closed = D(count)*30*77800/100000000
        def impact(turns, cm=margin, ticket=D(97), saving=D(0), inflation=D(0)):
            inc = main*(D(turns)/base_turns*ticket/97-1)-closed
            p = profit-extra+cm*inc+(saving-inflation)*sales
            return dict(revenue_delta=inc,core=p,core_margin_pct=pct(p,sales+inc),core_delta=p-profit)
        rows.append(dict(year=2027+i,count=count,life=life,capex=count*unit,incremental_da=extra,
                         flat_base_da=base_da+extra,annual_runoff_1yi=base_da+extra-i-1,
                         lost_sales=closed,break_even_turns=base_turns*(1+(extra/margin+closed)/main),
                         break_even_saving_pp=pct(extra+closed*margin,sales),
                         scenarios={v:impact(v) for v in ['3.7','3.9','4.1','4.2']},
                         high_volume_cm15=impact('4.2',D('.15')),high_volume_cm35=impact('4.2',D('.35')),
                         saving50bp=impact('3.9',saving=D('.005')),
                         downside=impact('3.7',ticket=D(95),inflation=D('.01'))))
    scenarios[name]=rows
# 以当期收入权重正交拆分材料成本率；仅作求解边界。
share_loss = pct(rev['main'][0],total[0])-pct(rev['main'][1],total[1])
material_pp = rates(cost['material'])['change_pp']
thresholds = {str(gap):material_pp-share_loss*gap/100 for gap in (5,10,15,20)}
payback = {str(m):D(750)/(D('7.78')*360*m/100) for m in (8,12,16)}
# 颐海国际公告 p.20，按未舍入的销售额/吨数拆分关联合计。
yh_volume = D(758152)*(52968-46054)/46054
yh_price_mix = D(809500)-758152-yh_volume
check('Yihai price-volume',yh_volume+yh_price_mix,D(51348))
check('Yihai gross profit',565243+115632,680875)
visits = [D(18570709)/D('97.9'),D(17804260)/97]
ticket_effect = -D('.9')*visits[1]
volume_effect = delta(visits)*D('97.9')
check('gross price-volume k',round(ticket_effect+volume_effect,8),D(-766449))
ss_decline = 16571065-16348861
check('sample vs outside and loyalty',-ss_decline-544245+22975,delta(rev['main']))
half_rent = [(D(500807)+53817)/10/history['25H1']['mean_proxy'],
             (D(433944)+62531)/10/history['26H1']['mean_proxy']]
check('FY24 to FY25 roles',-12635-190+1267,-11558)
check('FY24 to FY25 contracts',-15713+4155,-11558)
check('26H1 headcount',113325-125620,-12295)
check('FY25 roll',1355+79-45-85,1304)
check('25FY leasehold depreciation cut',1538660-1148709,389951)
check('26H1 PPE depreciation cut',784924-534726,250198)
check('equity holders',1763979+2892,1766871)
check('TTM D&A',base_da,D('19.34054'))
check('TTM revenue',sales,D('448.58967'))
extra_analysis = dict(visit_proxy_thousand=visits,volume_k=volume_effect,ticket_k=ticket_effect,
        same_yoy_pct=pct(-ss_decline,16571065),tier2_share_pct=pct(556329,766449),
        blended_lease_wan_per_mean=half_rent,yihai_volume_k=yh_volume,yihai_price_mix_k=yh_price_mix,
        food_shock_pp_per_10pct_weight=pct(D('0.1')*D('0.1')*9289237,22336906),
        renewal_uplift_pct={str(y):pct(750,D('7.78')*360*margin*y) for y in (5,10)},
        contributing_margin_threshold_2029={k:pct(rows[2]['incremental_da'],rows[2]['scenarios']['4.2']['revenue_delta']) for k,rows in scenarios.items()})
outputs = dict(extra_analysis=extra_analysis,
    units='金额默认人民币千元。情景为亿元。比率标注 pct 或 pp。单店指标为代理值。',
    new_sources=sources,periods=history,
    group_core=dict(revenue_and_core_k=core,margin_pct=core_pct,adjustments23=adjust23,
                    note='FY22五年回顾含终止经营；FY23据FY24年报p.32。'),
    staff_total_full_part_store_manager_hq=staff_rows,
    bridge=dict(order=['25H1','26H1'],revenue={k:rates(v) for k,v in rev.items()},
                costs={k:rates(v) for k,v in cost.items()},labor=labor,da=da,
                related_hr_k=[45830,154874],related_food_k=[762539,980101],
                related_condiments_k=[764388,889649],regions=regions,
                ss_reported_k=[16571065,16348861],region_sum_minus_reported_k=[1,0],
                total=rates(total),net=net,noncore=noncore,op=rates(op),
                other_income_ex_interest=other_income_ex_interest,asset=asset,residual=residual,
                pre_da_delta=pre_da,pre_da_ex_asset_delta=pre_da-delta(asset),
                material_break_even_gap_pp=material_pp*100/share_loss,material_residual_pp=thresholds),
    expansion=dict(global_openings_2017_2021=openings,payback_years_by_cash_margin=payback,
                   sales=sales,profit=profit,main=main,base_da=base_da,unit=unit,margin=margin,
                   shutdown_days=30,scenario=scenarios),
    check_count=len(checks),checks=checks)
out = ROOT/'海底捞_第一章历史拆解_20261219.json'
out.write_text(json.dumps(outputs,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8',newline='\n')
print(f'{len(checks)} checks passed: {out.name}')
