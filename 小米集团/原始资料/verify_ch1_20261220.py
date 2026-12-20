"""离线重建第一章，Python 3 + PyMuPDF。原表整数为人民币千元，CSV 金额为亿元。"""
import csv
import json
import re
from decimal import Decimal as D
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent
UNIT = 100000
# 公告日期，合并损益表页（+2、+3、+4 对应资产负债表与现金流量表），
# 存货附注页，分部存货页，按性质划分开支页，管理层现金流附注页，资本开支页，剔除后经营现金流（亿元）。
SOURCES = [
    (20240523,24,34,None,31,20,21,-74),
    (20240821,34,45,41,42,30,31,122),
    (20241118,33,44,40,41,29,30,96),
    (20250318,38,49,45,45,35,36,261),
    (20250527,32,42,38,39,29,30,22),
    (20250819,33,44,40,40,29,30,237),
    (20251118,33,44,40,41,29,30,22),
    (20260324,43,53,50,50,40,41,73),
    (20260526,30,40,36,37,27,28,-52),
    (20260818,30,41,37,37,27,28,112),
    (20261124,32,43,39,40,28,29,-277),
]
checks = []
def check(key, a, b):
    if a != b:
        raise ValueError((key, a, b))
    checks.append(key)

def read(date, suffix='业绩公告'):
    file, = ROOT.glob(f'{date}_*{suffix}.pdf')
    with pymupdf.open(file) as doc:
        return [''] + [p.get_text().replace('\u3000',' ') for p in doc]

def nums(text, label):
    # 略过附注编号，只取有千分位的金额。表格行列和单位另对照公告。
    tail = text.split(label,1)[1]
    return [int(v.replace(',','').replace('(','-').replace(')',''))
            for v in re.findall(r'\(?\d{1,3}(?:,\d{3})+\)?',tail)]

def balance(bs, inv, col):
    values = {k:nums(bs,l)[col] for k,l in zip(
        ['存货','应收及票据','预付及其他应收','应付','客户预收','其他应付及应计','现金'],
        ['\n 存貨','貿易應收款項及應收票據','預付款項及其他應收款項','貿易應付款項','客戶預付款','其他應付款項及應計費用','現金及現金等價物'])}
    notes = '之應收票據'
    values['另列票据'] = 0 if notes not in bs or (col==0 and bs.split(notes)[1].strip().startswith('—')) else nums(bs,notes)[col]
    for k,l in zip(['原材料','成品','在制','备件','其他存货','拨备'],['原材料','製成品','在製品','備品備件','其他','減：減']):
        values[k]=abs(nums(inv,l)[col])
    values['总存货']=sum(values[k] for k in ['原材料','成品','在制','备件','其他存货'])
    values['五项净额']=values['存货']+values['应收及票据']+values['预付及其他应收']-values['应付']-values['客户预收']
    return values

def amount(v):
    return round(float(D(v)/UNIT), 7)

def days(v):
    return round(v,5)

raw, rows = {}, []
for i,(date,p,inv,seg,exp,m,cap,adj) in enumerate(SOURCES):
    year, q = 2024+i//4, 1+i%4
    key = f'{year}Q{q}'
    d = (91 if year==2024 else 90,91,92,92)[q-1]
    a = read(date)
    bs = a[p+2]+a[p+3]
    if i==0:
        prev = raw['2023Q4期末']=balance(bs,a[inv],1)
    if q==1:
        ytd = {}
    b = raw[key] = balance(bs,a[inv],0)
    check(key+' 存货形态',b['总存货']-b['拨备'],b['存货'])
    if seg:
        segs=nums(a[seg].replace(' ','').split('存貨資料')[1],'AIoT')
        b['手机AIoT'],b['创新']=segs[0],segs[2]
        check(key+' 分部存货',segs[0]+segs[2],b['存货'])
    for k,l in [('收入','\n收入\n'),('成本','\n銷售成本'),('毛利','\n毛利'),('税前利润','除所得稅前利潤'),('性质成本','已售存貨成本及許可費' if i<7 else '已耗用原材料及消耗品以及許可費'),('计提','存貨減值撥備')]:
        v = nums(a[exp] if k in ['性质成本','计提'] else a[p],l)
        val = abs(v[0]) if k=='成本' else v[0]
        b[k] = val - (ytd.get(k,0) if q==4 else 0)
        ytd[k] = ytd.get(k,0)+b[k]
        if q in (2,3):
            check(key+' '+k+'累计',ytd[k],abs(v[2]) if k=='成本' else v[2])
    if i>=7:
        change=nums(a[exp],'製成品及在製品存貨變動')[0]
        b['性质成本']+=change  # 2025年前三季已按合计数扣除
    check(key+' 毛利',b['收入']-b['成本'],b['毛利'])
    moved = nums(''.join(a[inv].split()),'存貨出售')
    if i==0:
        check('原报转出元',moved[0],953000)
        moved[0]=nums(''.join(read(20250527)[42].split()),'存貨出售')[1]
    b['转出']=moved[0]//1000-(ytd.get('转出',0) if q==4 else 0)
    ytd['转出']=ytd.get('转出',0)+b['转出']
    if q in (2,3):
        check(key+' 转出累计',ytd['转出'],moved[1]//1000)
    check(key+' 拨备',prev['拨备']+b['计提']-b['转出'],b['拨备'])
    cf=a[p+4]
    for k,l in [('经营现金流','經營活動'),('投资现金流','投資活動'),('融资现金流','融資活動'),('汇兑','匯率變動')]:
        cumul=nums(cf,l)[0]
        b[k]=cumul-ytd.get(k,0)
        ytd[k]=cumul
    check(key+' 现金变动',prev['现金']+sum(b[k] for k in ['经营现金流','投资现金流','融资现金流','汇兑']),b['现金'])
    foot=''.join(a[m].split()).split('與金融保理業務有關')[1].split('除金融保理業務借款')[0]
    check(key+' 金融调整',re.search(r'經營活動(所得|所用)現金淨額.*?人民幣(\d+)億元',foot).groups(),('所得' if adj>0 else '所用',str(abs(adj))))
    b['调整经营现金流']=adj*UNIT
    captext=a[cap].split('資本開支')[-1] if i==0 else a[cap].split('資本開支',1)[1].split('總計')[1]
    b['资本开支']=int(D(re.search(r'[\d,]+\.\d',captext)[0].replace(',',''))*1000)
    b['经营减开支']=b['经营现金流']-b['资本开支']
    b['金融差额']=b['经营现金流']-b['调整经营现金流']
    b['五项占用增加']=b['五项净额']-prev['五项净额']
    b['存货净增']=b['存货']-prev['存货']
    b['余额法余项']=b['经营现金流']-b['税前利润']+b['五项占用增加']
    row = {'季度':key,'天数':d,**{k:amount(v) for k,v in b.items()}}
    if q!=4:
        check(key+' 存货计提与附注',nums(''.join(a[inv].split()),'附註：(a)')[0],b['计提']*1000)
    for label,num,den in [('DIO','存货','成本'),('DSO','应收及票据','收入'),('DPO','应付','成本')]:
        row[label]=days((b[num]+prev[num])*d/(2*b[den]))
    row['CCC']=days(row['DIO']+row['DSO']-row['DPO'])
    row['毛利率%']=days(100*b['毛利']/b['收入'])
    row['拨备率%']=days(100*b['拨备']/b['总存货'])
    row['公告日']=date
    row['页码_损益_资产_负债_现金_存货_分部_费用_调整_开支']='/'.join(str(c or '-') for c in [p,p+2,p+3,p+4,inv,seg,exp,m,cap])
    if i==0:
        row['手机AIoT']=row['创新']=''
    rows.append(row)
    prev=b

# 扩展核对。脚注和管理层取整金额由人工核对方向，脚本核对原页和累计差额。
fy = read(20260428,'英文版')
hy = read(20260923,'英文版')
for title,page,values in [
    ('年报预付',fy[374],[4012838,3599583,33725967]),
    ('年报现金',fy[397],[26065762,24131971,6848003,5762582,11925370]),
    ('年报承诺',fy[401],[2519569]),
    ('中报预付',hy[95],[4536464,4012838,8716932,11277539,6099251,34167707]),
    ('中报承诺',hy[116],[1614868,746296,5704,862868]),
    ('其他应付',hy[114],[27866977,1780532,1600920,1520257]),
    ('三季度管理层口径',a[29],['存貨增加人民幣254億元','已付所得稅人民幣6億元']),
    ('三季度单季',a[28],['(23034.4)']),
    ('去年三季度',read(20251118)[30],['存貨增加人民幣99億元','已付所得稅人民幣7億元']),
    ('二季度',read(20260818)[27],['存貨增加人民幣95億元','已付所得稅人民幣27億元'])]:
    txt=''.join(page.split()).replace(',','')
    check(title,all(str(i) in txt for i in values),True)
segment,bridge={},{}
for i,sp,ar,ap,stock,tax in [(6,39,43,45,99,7),(9,36,41,42,95,27),(10,38,42,44,254,6)]:
    r=rows[i]
    key=r['季度']
    b,prev=raw[key],raw[rows[i-1]['季度']]
    src=read(r['公告日'])
    c=nums(src[sp],'銷售成本')
    check(key+' 分部成本',-c[4]-c[5],b['成本'])
    item=segment[key]={}
    for k,j in [('手机AIoT',4),('创新',5)]:
        item[k+'成本']=amount(-c[j])
        item[k+'周转天']=days((b[k]+prev[k])*r['天数']/(-2*c[j]))
    for page,name in [(ar,'应收'),(ap,'应付')]:
        buckets=nums(src[page],'三個月內')
        total=sum(buckets[:10:2])
        check(key+name+'账龄',total,buckets[10])
        item[name+'逾三个月']=amount(total-buckets[0])
        item[name+'逾六个月']=amount(total-buckets[0]-buckets[2])
    other=b['其他应付及应计']-prev['其他应付及应计']
    left=b['经营现金流']-b['税前利润']+(stock+tax)*UNIT
    bridge[key]={'税前利润':r['税前利润'],'库存现金影响约':-stock,'已付税约':-tax,
                 '其余净调整约':amount(left),'经营现金流':r['经营现金流'],
                 '库存占用减净增再减计提约':amount(stock*UNIT-b['存货净增']-b['计提']),
                 '其他应付及应计增加':amount(other),'六项余额法余项':amount(b['余额法余项']-other)}
    check(key+' 余额法',b['税前利润']-b['五项占用增加']+other+round(bridge[key]['六项余额法余项']*UNIT),b['经营现金流'])
check('经营现金单季差额千元',b['经营现金流']+23034400,-108)
check('性质成本新旧列报2025前三季',249315305-6689184,sum(raw['2025Q'+str(j)]['性质成本'] for j in (1,2,3)))
check('性质成本新旧列报2024全年',282601213-15586996,sum(raw['2024Q'+str(j)]['性质成本'] for j in (1,2,3,4)))
check('2025全年性质成本',330265207-8469003,sum(raw['2025Q'+str(j)]['性质成本'] for j in (1,2,3,4)))
check('2026前三季性质成本',215663081+7945829,sum(raw['2026Q'+str(j)]['性质成本'] for j in (1,2,3)))
check('2025资本开支千元',sum(raw['2025Q'+str(j)]['资本开支'] for j in (1,2,3,4)),18157000)
check('2024资本开支千元',sum(raw['2024Q'+str(j)]['资本开支'] for j in (1,2,3,4)),10480200)
check('2026H1调整',sum(r['调整经营现金流'] for r in rows[8:10]),60)
check('2025调整季度合计与年度相差1亿',sum(r['调整经营现金流'] for r in rows[4:8])-353,1)
ttm={k:round(sum(s[k] for s in rows[-4:]),5) for k in ['经营现金流','调整经营现金流','资本开支','经营减开支','存货净增','计提','五项占用增加']}
check('滚动经营现金流千元',round(ttm['经营现金流']*UNIT),34142377-33528360-20984274)
limits = {}
# 由平均余额公式反推，未使用四舍五入的天数。
old=raw['2025Q4']
for pct in (90,100,110):
    cost=old['成本']*pct/100
    end=(old['存货']+raw['2025Q3']['存货'])*pct/100-b['存货']
    limits[str(pct)+'%']={'成本':amount(cost),'期末库存上限':amount(end),'需去库存':amount(b['存货']-end),
                         '上季增量全回吐后天数':days((prev['存货']+b['存货'])*46/cost)}
stress={'Q4周转同比持平':limits,
        'Q4全年经营现金流打平需':-amount(ytd['经营现金流']),
        '按Q3成本每延长10天应付对应平均余额':round(r['成本']*10/92,5),
        '按去年同期拨备率补提':round(r['总存货']*raw['2025Q3']['拨备']/raw['2025Q3']['总存货']-r['拨备'],5),
        '原材料与成品每额外损失1%':round((r['原材料']+r['成品'])*0.01,5),
        '库存释放占当季净增比例_无损且无其他占用':{t:round(t*r['存货净增']/100,5) for t in (0,50,100)}}
stress['三季度假设没有新增库存占用_经营现金流']=round(r['经营现金流']+254,5)
stress['三季度假设没有新增库存占用_再扣开支']=round(r['经营减开支']+254,5)
stress['三季度假设没有新增库存占用_调整口径']=r['调整经营现金流']+254
stress['Q4成本等于去年时的上年末库存强度对应期末库存']=amount(old['存货'])
stress['Q4只恢复六月末库存时全年经营现金流可承受其他净流出']=round(amount(ytd['经营现金流'])+r['存货净增'],5)
stress['滚动经营减开支加回当季净增']=round(ttm['经营减开支']+r['存货净增'],5)
stress['滚动经营减开支加回全年净增']=round(ttm['经营减开支']+ttm['存货净增'],5)
stress['Q3累计差额减管理层表_千元']=b['经营现金流']+23034400
for j in [6,9]:
    oldrow=rows[j]
    keys=['税前利润','库存现金影响约','已付税约','其余净调整约','经营现金流']
    gap={k:round(bridge['2026Q3'][k]-bridge[oldrow['季度']][k],5) for k in keys}
    check('Q3对比'+oldrow['季度'],round(sum(gap[k] for k in keys[:4]),5),gap['经营现金流'])
    bridge['2026Q3减'+oldrow['季度']]=gap
stress['Q3同比现金流减少中库存占比%']=round(-15500/bridge['2026Q3减2025Q3']['经营现金流'],5)
nine_months={}
for start in (0,4,8):
    period=rows[start:start+3]
    fields=['税前利润','存货净增','五项占用增加','经营现金流','调整经营现金流','资本开支','经营减开支']
    nine_months[period[0]['季度'][:4]]={k:round(sum(s[k] for s in period),5) for k in fields}
out={'历年前三季_亿元':nine_months,'2023年末期初_千元':raw['2023Q4期末'],'分部与账龄_亿元或天':segment,'经营现金流_亿元':bridge,
     '滚动四季_亿元':ttm,'条件测算_亿元或天':stress,'校验数':len(checks),'通过':checks}
file=ROOT/'小米集团_季度营运资金_20261220.csv'
cols=list(dict.fromkeys(k for row in rows for k in row))
with file.open('w',encoding='utf-8-sig',newline='') as fp:
    writer=csv.DictWriter(fp,fieldnames=cols,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
(ROOT/'小米集团_第一章复算_20261220.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(f'{len(rows)} 个季度，{len(checks)} 项校验通过')

