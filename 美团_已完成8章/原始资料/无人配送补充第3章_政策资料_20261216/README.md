---
title: 美团补充第 3 章｜政策原件与复算说明
updated: 2026-12-16
type: research
---

# 政策原件与复算说明

[返回第三章](../../美团_无人配送补充第3章_政府支持城市准入与商业运营现金需求_20261216.md) · [复算 JSON](../无人配送补充第3章_城市准入与现金需求复算数据_20261216.json)

## 本地原件

| 文件 | 来源 | 取用位置 | 页数 / 提取字符 / 字节 |
|---|---|---|---:|
| [通用航空装备创新应用实施方案](MIIT.pdf) | [中国政府网](https://www.gov.cn/zhengce/zhengceku/202403/P020240328724691408759.pdf) | 第 2 页目标，第 5 页第 9 项 | 9 / 5,185 / 206,604 |
| [民用无人驾驶航空器运行安全管理规则](CCAR-92.pdf) | [民航局 2024 年第 1 号部令附件](https://www.caac.gov.cn/XXGK/XXGK/MHGZ/202401/P020240103569247124102.pdf) | 第 80–84 页，审查、运营规范、期限及更新 | 100 / 48,547 / 591,383 |

SHA-256 按上表顺序为 `9a627fd5ba8e190c1a1d86e60bc166f8c8a8fde4379f905ad20b7421178f09bf` 与 `474019ff1ee89729c9d738fba807676ed5da3c626ed6570a3da35a5613166da0`。以 PyMuPDF 统计文本字符，不含 OCR。

## 核验范围

2026-12-16 查阅民航局法规、标准和意见征集栏目，逐地查政府公报、申报细则、资助公示、企业运营和媒体体验。具体链接随正文各表。北京年度评估报告（印刷第 22 页、PDF 第 26 页）和龙华两项操作指引（各第 1–2 页）、区司法局有效文件目录（第 11 页）按在线原文核对，本地下载未取得有效 PDF。未将错误响应归档。

未获得企业现行证照附件、逐站流水及采购合同。时间、现金预算均为可替换假设。政府公布目标、企业取得资质、完成运营和实际回款分别标记。费用样本没有交易凭证时不计为平台实收。

## 复算

下列 Python 代码从本目录运行，读取相邻底稿。现金单位为元，打印每个项目快慢两档的资金需求，核对其余情景。更改情景时同步调整 JSON 中的输入和预期输出，断言将标出未更新的结果。

```python
from pathlib import Path
a = Path.cwd()
import json, math
from decimal import Decimal as D
path = next(a.parent.glob('无人配送补充第3章*.json'))
data = json.loads(path.read_text(encoding='utf-8'), parse_float=D)
for r in data['projects']:
    k = r['units']*(r['hardware'] + r['site']) + r['compliance'] + r['trainees']*data['training_per_person']
    m = r['units']*r['fixed_monthly_per_unit'] + r['coordination_monthly']
    assert (k, m, 3*m) == (r['K'], r['M'], r['delay3'])
    for key in ('fast','slow'):
        s = r[key]
        t = s['A'] + s['B'] + data['W']
        assert (t,k+m*t) == (s['T'],s['C'])
    print(r['name'], r['fast']['C'], r['slow']['C'])
x = data['air']
margin = x['manual'] - x['variable']
for days, q in x['days_to_min_orders'].items():
    assert q == math.ceil(x['fixed_per_calendar_day']*365/(int(days)*margin))
for row in x['tests']:
    net = row['q']*330*margin - 365*x['cash_per_day'] - D(x['capex']-row['grant'])/x['life_years']
    assert net == row['annual_net']
    assert round(100*net/x['capex'],3) == row['simple_return_pct']
r = data['renewal_stress']
annual = r['daily_before']*r['days']*margin
assert annual-r['fixed_daily']*365 == r['annual_before']
assert annual*r['retention']-(r['fixed_daily']+r['rent_and_api_increase_daily'])*365 == r['annual_after']
assert round(D(r['annual_before'])/365,2) == r['remaining_daily_margin']
assert math.ceil((r['fixed_daily']+r['rent_and_api_increase_daily'])*365/(margin*r['days'])) == r['required_daily_after']
g = data['grants']['SZ_first_year_small_aircraft_one_new_route']
for flights, both, only in g['examples']:
    assert g['route_reward']+(flights-g['route_threshold'])//g['enterprise_step']*g['step_reward'] == both
    assert flights//g['enterprise_step']*g['step_reward'] == only
lh = data['grants']['LH_expired_conditional_only']
ns = data['grants']['NS_conditional_only']
assert lh['grant'] == lh['n']*min(lh['eligible_asset_per_unit']*lh['rate'],lh['per_unit_cap'])
assert lh['flight_grant'] == lh['qualifying_flights']*lh['rate_per_flight']
assert ns['max_grant'] == min(ns['project_cap'],ns['eligible_cost_per_unit']*ns['units']*ns['rate'])
j = data['jobs']
assert j['orders']*(j['removed_minutes']-j['added_minutes']) == j['freed_hours']*60
assert j['training_total'] == j['trainees']*j['training_hours_per_person']*j['hourly_cost']
c = data['city_sensitivity']
assert c['minimum_daily_orders'] == math.ceil(365*x['fixed_per_calendar_day']/(330*(margin-c['extra_opex_per_order'])))
project = data['projects'][1]
assert c['ns_annual_coordination'] == project['coordination_monthly']*12
assert c['ns_four_units_after_grant_net'] == x['tests'][-1]['annual_net']*project['units']-c['ns_annual_coordination']
for case in c['ns_fixed_scenarios']:
    cap = (case['fixed_daily']-x['cash_per_day'])*365*x['life_years']
    assert case['capex_implied'] == cap
    assert case['fast_cash'] == project['fast']['C']+project['units']*(cap-x['capex'])
for q, costs in c['BJ_30_day_cost_per_order'].items():
    assert costs == [round(D(cost)/(30*int(q)),2) for cost in (4000,5500)]
```
