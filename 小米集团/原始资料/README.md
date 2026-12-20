---
title: 小米集团（01810.HK / 81810.HK）原始资料清单
updated: 2026-12-20
type: raw-index
tags: [research, 小米集团, 01810.HK, 81810.HK, 港股通, raw]
related: [../README.md]
---

# 小米集团（01810.HK / 81810.HK）原始资料清单

## 立项底稿

- [2026-12-18 收盘截面](market_20261218.json)保留腾讯行情中小米、联想、海尔、比亚迪与理想的港元收盘价及时间，以及中国外汇交易中心当日港元中间价。行情链接会滚动，以快照日期为准。
- [复算脚本](verify_setup_20261220.py)使用 Python 3、PyMuPDF 与 Decimal。在本目录运行 `python verify_setup_20261220.py` 重建[立项复算 JSON](小米集团_立项复算_20261220.json)。核对指定页数字与 21 项等式，另列单季经营现金流差异。页内数字存在性检查不能替代表头和口径核对。
- [投研计划](../小米集团_投研计划_20261220.md)列有页码、二手交付数据及使用限制。最近披露股本以 12 月 11 日报表为准。

## 港交所原件

按 01810 检索，取 2025-01-01 至 2026-12-20 披露中的 16 份，合计 13.14 MiB。页数及提取字符数为读取规模参考，年报和中报部分字体提取异常，相关金额优先核对同期业绩公告及原表。

| 披露日 | 本地原件 | 官方来源 | 页数 | 字符数 |
|---|---|---|---:|---:|
| 20250318 | [2024年全年业绩公告](20250318_2024年全年业绩公告.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0318/2025031801046_c.pdf) | 54 | 42,442 |
| 20250331 | [完成配售及认购新股份](20250331_完成配售及认购新股份.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0331/2025033100528_c.pdf) | 3 | 2,243 |
| 20251118 | [2025年第三季度业绩公告](20251118_2025年第三季度业绩公告.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/1118/2025111800683_c.pdf) | 48 | 36,999 |
| 20260324 | [2025年全年业绩公告](20260324_2025年全年业绩公告.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0324/2026032400609_c.pdf) | 59 | 44,364 |
| 20260428 | [2025年度报告](20260428_2025年度报告.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0428/2026042800527_c.pdf) | 415 | 294,649 |
| 20260526 | [2026年第一季度业绩公告](20260526_2026年第一季度业绩公告.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0526/2026052600771_c.pdf) | 44 | 33,332 |
| 20260818 | [2026年第二季度业绩公告](20260818_2026年第二季度业绩公告.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0818/2026081801015_c.pdf) | 46 | 38,168 |
| 20260923 | [2026年中期报告](20260923_2026年中期报告.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0923/2026092300297_c.pdf) | 127 | 86,679 |
| 20261124 | [2026年第三季度业绩公告](20261124_2026年第三季度业绩公告.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1124/2026112400539_c.pdf) | 47 | 37,500 |
| 20261125 | [股份奖励及小米香港购股权](20261125_股份奖励及小米香港购股权.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1125/2026112501216_c.pdf) | 8 | 4,790 |
| 20261201 | [翌日披露报表](20261201_翌日披露报表.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1201/2026120102965_c.pdf) | 8 | 4,728 |
| 20261202 | [翌日披露报表](20261202_翌日披露报表.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1202/2026120201503_c.pdf) | 8 | 4,800 |
| 20261203 | [翌日披露报表](20261203_翌日披露报表.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1203/2026120301898_c.pdf) | 8 | 4,936 |
| 20261204 | [11月证券变动月报表](20261204_11月证券变动月报表.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1204/2026120401851_c.pdf) | 11 | 5,494 |
| 20261210 | [翌日披露报表](20261210_翌日披露报表.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1210/2026121001164_c.pdf) | 8 | 5,397 |
| 20261211 | [翌日披露报表](20261211_翌日披露报表.pdf) | [港交所](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1211/2026121101094_c.pdf) | 8 | 5,088 |

[返回小米集团投研目录](../README.md)
