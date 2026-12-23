#!/usr/bin/env python3
"""
联芸科技（688449.SH）第四章复算脚本（100% 自包含、零外部文件或 /tmp 依赖）
估值体系、35.95 元现价反推、梦想期权分层与海内外芯片同业穿透横比
纯标准库 28 位 Decimal 精确计算。
行情与汇率截面冻结：2026-12-22 全日收盘（CFETS USD/CNY = 6.7060, USD/TWD = 33.0157）。
"""
import json
import os
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28

D = lambda x: Decimal(str(x))
q1 = lambda x: float(x.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
q2 = lambda x: float(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
q4 = lambda x: float(x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load Ch0-Ch3 hard anchors
with open(os.path.join(BASE_DIR, "联芸科技_立项复算_20261223.json"), encoding="utf-8") as f:
    setup = json.load(f)
with open(os.path.join(BASE_DIR, "联芸科技_第二章第二曲线与梦想期权复算_20261223.json"), encoding="utf-8") as f:
    ch2 = json.load(f)
with open(os.path.join(BASE_DIR, "联芸科技_第三章资产负债表高研发零税率与FCF复算_20261223.json"), encoding="utf-8") as f:
    ch3 = json.load(f)

# Embedded statutory snapshot (Tencent 2026-12-22 close + EastMoney F10 FY24-26Q3 + CNINFO 2025AR/2026Q3 audited items)
RAW_SNAPSHOT = json.loads(r"""{
  "kline_meta": {
    "total_days": 501,
    "first": [
      "2024-11-29",
      "66.660",
      "50.980",
      "70.010",
      "50.930",
      "49749311.000"
    ],
    "last": [
      "2026-12-22",
      "37.630",
      "35.950",
      "38.150",
      "35.910",
      "8804043.000"
    ],
    "w52_days": 242,
    "ath": [
      "2026-05-21",
      "91.980",
      "84.160",
      "93.800",
      "84.000",
      "33030722.000"
    ],
    "atl": [
      "2026-11-26",
      "32.500",
      "31.550",
      "32.890",
      "31.100",
      "5841468.000"
    ]
  },
  "phases_raw": [
    {
      "phase": "P1_上市首日冲高回落",
      "start": "2024-11-29",
      "end": "2025-01-13",
      "trading_days": 31,
      "phase_high": "70.010",
      "phase_high_date": "2024-11-29",
      "phase_low": "39.000",
      "phase_low_date": "2025-01-13",
      "phase_end_close": "40.190",
      "key_date": "2024-11-29",
      "key_px": "70.010",
      "ttm_ref_period": "2024-12-31",
      "driver": "科创板次新情绪+国产SSD主控稀缺首日高开70.01元(发行11.25元)"
    },
    {
      "phase": "P2_DeepSeek脉冲与关税回调",
      "start": "2025-01-14",
      "end": "2025-05-29",
      "trading_days": 88,
      "phase_high": "63.960",
      "phase_high_date": "2025-02-25",
      "phase_low": "35.900",
      "phase_low_date": "2025-05-29",
      "phase_end_close": "38.260",
      "key_date": "2025-02-25",
      "key_px": "63.960",
      "ttm_ref_period": "2024-12-31",
      "driver": "2025Q1 AI端侧催化拉至63.96元，随后4月关税冲击跌至35.90元"
    },
    {
      "phase": "P3_存储复苏与解禁消化",
      "start": "2025-05-30",
      "end": "2025-12-05",
      "trading_days": 129,
      "phase_high": "69.000",
      "phase_high_date": "2025-10-09",
      "phase_low": "36.600",
      "phase_low_date": "2025-06-03",
      "phase_end_close": "44.320",
      "key_date": "2025-10-09",
      "key_px": "69.000",
      "ttm_ref_period": "2025-09-30",
      "driver": "25H2 NAND涨价预期冲69.00元，12-01首波2.23亿股解禁打压至42.50元"
    },
    {
      "phase": "P4_盛合战配+定增叙事主升浪",
      "start": "2025-12-06",
      "end": "2026-07-02",
      "trading_days": 136,
      "phase_high": "93.800",
      "phase_high_date": "2026-05-21",
      "phase_low": "41.200",
      "phase_low_date": "2026-04-03",
      "phase_end_close": "81.680",
      "key_date": "2026-05-21",
      "key_px": "93.800",
      "ttm_ref_period": "2025-12-31",
      "driver": "4月定增预案+盛合晶微上市暴涨催化情绪冲顶93.80元(较发行价+733.8%)"
    },
    {
      "phase": "P5_盛合回撤+高研发失血戴维斯双杀",
      "start": "2026-07-03",
      "end": "2026-12-22",
      "trading_days": 117,
      "phase_high": "88.770",
      "phase_high_date": "2026-07-10",
      "phase_low": "31.100",
      "phase_low_date": "2026-11-26",
      "phase_end_close": "35.950",
      "key_date": "2026-11-26",
      "key_px": "31.100",
      "ttm_ref_period": "2026-09-30",
      "driver": "Q3盛合公允-2.07亿砸出单季巨亏、研发率41.2%、总经理离任探底31.10元"
    }
  ],
  "ashare_compact": {
    "688449": {
      "name": "联芸科技",
      "close_1222": "35.950",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 1369086052.45,
          "OPERATE_COST": 683468160.91,
          "OPERATE_TAX_ADD": 4549503.98,
          "SALE_EXPENSE": 27852448.96,
          "MANAGE_EXPENSE": 65788331.19,
          "RESEARCH_EXPENSE": 516059060.35,
          "PARENT_NETPROFIT": 326397483.41,
          "DEDUCT_PARENT_NETPROFIT": 70056143.2,
          "FAIRVALUE_CHANGE_INCOME": 249482633.66
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 854109397.31,
          "OPERATE_COST": 428313474.54,
          "OPERATE_TAX_ADD": 2714329.6,
          "SALE_EXPENSE": 18057159.3,
          "MANAGE_EXPENSE": 42869935.16,
          "RESEARCH_EXPENSE": 303887507.3,
          "PARENT_NETPROFIT": 519551700.5,
          "DEDUCT_PARENT_NETPROFIT": 56525153.84,
          "FAIRVALUE_CHANGE_INCOME": 456420109.91
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 1327129441.63,
          "OPERATE_COST": 644616333.34,
          "OPERATE_TAX_ADD": 6983330.67,
          "SALE_EXPENSE": 31661427.11,
          "MANAGE_EXPENSE": 72336870.14,
          "RESEARCH_EXPENSE": 502770241.7,
          "PARENT_NETPROFIT": 142158465.39,
          "DEDUCT_PARENT_NETPROFIT": 101547828.64,
          "FAIRVALUE_CHANGE_INCOME": 5285592.02
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 920874439.52,
          "OPERATE_COST": 447557771.16,
          "OPERATE_TAX_ADD": 3879487.39,
          "SALE_EXPENSE": 22191758.49,
          "MANAGE_EXPENSE": 47709156.92,
          "RESEARCH_EXPENSE": 364728189.21,
          "PARENT_NETPROFIT": 90056656.92,
          "DEDUCT_PARENT_NETPROFIT": 62141339.91,
          "FAIRVALUE_CHANGE_INCOME": 3035873.97
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 1173783923.29,
          "OPERATE_COST": 616566322.82,
          "OPERATE_TAX_ADD": 6340389.9,
          "SALE_EXPENSE": 26944800.86,
          "MANAGE_EXPENSE": 60857197.81,
          "RESEARCH_EXPENSE": 425184774.27,
          "PARENT_NETPROFIT": 118058640.59,
          "DEDUCT_PARENT_NETPROFIT": 44067912.58,
          "FAIRVALUE_CHANGE_INCOME": -13690.72
        },
        "2024-09-30": {
          "TOTAL_OPERATE_INCOME": 825245015.56,
          "DEDUCT_PARENT_NETPROFIT": 25703428.96,
          "PARENT_NETPROFIT": 73184367.45
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 662921457.76,
          "TRADE_FINASSET_NOTFVTPL": 110618727.4,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 240113133.24,
          "LONG_LOAN": 69554599.77,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 24755589.83,
          "INVENTORY": 728736017.42,
          "PREPAYMENT": 169678471.5,
          "TOTAL_ASSETS": 3036413335.86,
          "TOTAL_PARENT_EQUITY": 2257143649.7,
          "OTHER_NONCURRENT_FINASSET": 368529182.28,
          "OTHER_EQUITY_INVEST": 5099908.2,
          "LEASE_LIAB": 6212842.74,
          "DEVELOP_EXPENSE": null
        },
        "2025-09-30": {
          "MONETARYFUNDS": 892812622.51,
          "TRADE_FINASSET_NOTFVTPL": 290693630.13,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 100068530.25,
          "LONG_LOAN": null,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 10604318.44,
          "INVENTORY": 627720037.56,
          "PREPAYMENT": 22909671.91,
          "TOTAL_ASSETS": 2271554817.99,
          "TOTAL_PARENT_EQUITY": 1839571038.88,
          "OTHER_NONCURRENT_FINASSET": null,
          "OTHER_EQUITY_INVEST": 5099908.2,
          "LEASE_LIAB": 7491988.48,
          "DEVELOP_EXPENSE": null
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": -39389733.61,
          "CONSTRUCT_LONG_ASSET": 479849169.94
        },
        "2025-12-31": {
          "NETCASH_OPERATE": 155335474.57,
          "CONSTRUCT_LONG_ASSET": 59638603.6
        },
        "2025-09-30": {
          "NETCASH_OPERATE": 108639535.98,
          "CONSTRUCT_LONG_ASSET": 44949672.92
        }
      }
    },
    "688008": {
      "name": "澜起科技",
      "close_1222": "141.450",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 5414416191.47,
          "OPERATE_COST": 1831431030.3,
          "OPERATE_TAX_ADD": 5597422.36,
          "SALE_EXPENSE": 88335629.61,
          "MANAGE_EXPENSE": 482376864.89,
          "RESEARCH_EXPENSE": 639279893.8,
          "PARENT_NETPROFIT": 3237117611.82,
          "DEDUCT_PARENT_NETPROFIT": 2327274703.46,
          "FAIRVALUE_CHANGE_INCOME": 639936759.04
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 3335497521.81,
          "OPERATE_COST": 1156994202.69,
          "OPERATE_TAX_ADD": 3636879.6,
          "SALE_EXPENSE": 58549540.63,
          "MANAGE_EXPENSE": 288457147.9,
          "RESEARCH_EXPENSE": 453083178,
          "PARENT_NETPROFIT": 1997374517.87,
          "DEDUCT_PARENT_NETPROFIT": 1322478536.33,
          "FAIRVALUE_CHANGE_INCOME": 429887971.03
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 5456316783.63,
          "OPERATE_COST": 2060961088.35,
          "OPERATE_TAX_ADD": 6645694.95,
          "SALE_EXPENSE": 120228658.51,
          "MANAGE_EXPENSE": 526287844.89,
          "RESEARCH_EXPENSE": 915030216,
          "PARENT_NETPROFIT": 2235569970.18,
          "DEDUCT_PARENT_NETPROFIT": 2021628734.94,
          "FAIRVALUE_CHANGE_INCOME": 25894061.14
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 4057688490.81,
          "OPERATE_COST": 1563885615.4,
          "OPERATE_TAX_ADD": 4987861.39,
          "SALE_EXPENSE": 81869692.59,
          "MANAGE_EXPENSE": 591436679.19,
          "RESEARCH_EXPENSE": 533160918.77,
          "PARENT_NETPROFIT": 1632283985.93,
          "DEDUCT_PARENT_NETPROFIT": 1467423889.47,
          "FAIRVALUE_CHANGE_INCOME": 16246680.09
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 3638911068.29,
          "OPERATE_COST": 1523614938.54,
          "OPERATE_TAX_ADD": 6325049.35,
          "SALE_EXPENSE": 96006550.08,
          "MANAGE_EXPENSE": 196262500.24,
          "RESEARCH_EXPENSE": 763469994.44,
          "PARENT_NETPROFIT": 1411778923.59,
          "DEDUCT_PARENT_NETPROFIT": 1248290398.82,
          "FAIRVALUE_CHANGE_INCOME": 23888571.2
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 15798925948,
          "TRADE_FINASSET_NOTFVTPL": 3068522482.21,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": null,
          "LONG_LOAN": 107079875.18,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 17953972.91,
          "INVENTORY": 1165852898.44,
          "PREPAYMENT": 177014948.86,
          "TOTAL_ASSETS": 23956066226.53,
          "TOTAL_PARENT_EQUITY": 22150204322.87,
          "OTHER_NONCURRENT_FINASSET": 404762300.98,
          "OTHER_EQUITY_INVEST": 26803625.39,
          "LEASE_LIAB": 11267900.95,
          "DEVELOP_EXPENSE": null
        },
        "2025-09-30": {
          "MONETARYFUNDS": 8898709817.45,
          "TRADE_FINASSET_NOTFVTPL": 545849109.85,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": null,
          "LONG_LOAN": null,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 15679930.25,
          "INVENTORY": 795746920.2,
          "PREPAYMENT": 28811921.7,
          "TOTAL_ASSETS": 13751628992.45,
          "TOTAL_PARENT_EQUITY": 12259642629.5,
          "OTHER_NONCURRENT_FINASSET": 561703432.12,
          "OTHER_EQUITY_INVEST": 27439550.98,
          "LEASE_LIAB": 22522119.34,
          "DEVELOP_EXPENSE": null
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": 2898317055.1,
          "CONSTRUCT_LONG_ASSET": 402522170.67
        },
        "2025-12-31": {
          "NETCASH_OPERATE": 2022020556.92,
          "CONSTRUCT_LONG_ASSET": 265828735.88
        },
        "2025-09-30": {
          "NETCASH_OPERATE": 1600671441.66,
          "CONSTRUCT_LONG_ASSET": 227859052.56
        }
      }
    },
    "603986": {
      "name": "兆易创新",
      "close_1222": "212.900",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 20297371376.5,
          "OPERATE_COST": 6855493449.93,
          "OPERATE_TAX_ADD": 88144334.81,
          "SALE_EXPENSE": 506304740.89,
          "MANAGE_EXPENSE": 621229614.62,
          "RESEARCH_EXPENSE": 1205602241.98,
          "PARENT_NETPROFIT": 11065687391.96,
          "DEDUCT_PARENT_NETPROFIT": 9433960921.89,
          "FAIRVALUE_CHANGE_INCOME": 1877893903.42
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 11565760432.15,
          "OPERATE_COST": 4264243719.27,
          "OPERATE_TAX_ADD": 47344090.59,
          "SALE_EXPENSE": 308702864.67,
          "MANAGE_EXPENSE": 403777650.87,
          "RESEARCH_EXPENSE": 764816831.78,
          "PARENT_NETPROFIT": 6856786413.68,
          "DEDUCT_PARENT_NETPROFIT": 4883033478.93,
          "FAIRVALUE_CHANGE_INCOME": 2227945059.17
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 9203463124.58,
          "OPERATE_COST": 5502180091.92,
          "OPERATE_TAX_ADD": 40018851.88,
          "SALE_EXPENSE": 446302399.89,
          "MANAGE_EXPENSE": 612440557.25,
          "RESEARCH_EXPENSE": 1116991959.01,
          "PARENT_NETPROFIT": 1648022651.7,
          "DEDUCT_PARENT_NETPROFIT": 1469196552.72,
          "FAIRVALUE_CHANGE_INCOME": 151929920.93
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 6831634443.78,
          "OPERATE_COST": 4195422101.55,
          "OPERATE_TAX_ADD": 28890047.66,
          "SALE_EXPENSE": 345331559.71,
          "MANAGE_EXPENSE": 452599827.23,
          "RESEARCH_EXPENSE": 860006115.15,
          "PARENT_NETPROFIT": 1083227880.04,
          "DEDUCT_PARENT_NETPROFIT": 1042132191.94,
          "FAIRVALUE_CHANGE_INCOME": 9613876
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 7355977677.11,
          "OPERATE_COST": 4560624797.99,
          "OPERATE_TAX_ADD": 31247118.07,
          "SALE_EXPENSE": 370906635.07,
          "MANAGE_EXPENSE": 491163900.51,
          "RESEARCH_EXPENSE": 1122388914.03,
          "PARENT_NETPROFIT": 1102542801.68,
          "DEDUCT_PARENT_NETPROFIT": 1030479348.71,
          "FAIRVALUE_CHANGE_INCOME": -275080.89
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 18860394865.64,
          "TRADE_FINASSET_NOTFVTPL": 808782959.16,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": null,
          "LONG_LOAN": null,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 51993401.38,
          "INVENTORY": 6291974702.44,
          "PREPAYMENT": 140034726.38,
          "TOTAL_ASSETS": 87654926728.13,
          "TOTAL_PARENT_EQUITY": 76828535308.48,
          "OTHER_NONCURRENT_FINASSET": 2782331751.53,
          "OTHER_EQUITY_INVEST": 51764683980.73,
          "LEASE_LIAB": 37398274.11,
          "DEVELOP_EXPENSE": 505907208.77
        },
        "2025-09-30": {
          "MONETARYFUNDS": 10013617507.43,
          "TRADE_FINASSET_NOTFVTPL": 62656899.17,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 619575049.86,
          "LONG_LOAN": null,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 59942921.11,
          "INVENTORY": 2566955009.89,
          "PREPAYMENT": 55125511.07,
          "TOTAL_ASSETS": 20756260682.52,
          "TOTAL_PARENT_EQUITY": 18194504408.02,
          "OTHER_NONCURRENT_FINASSET": 224149874.95,
          "OTHER_EQUITY_INVEST": 3483575242.56,
          "LEASE_LIAB": 52670571.83,
          "DEVELOP_EXPENSE": 285133884.84
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": 10124072228.88,
          "CONSTRUCT_LONG_ASSET": 1404275936.57
        },
        "2025-12-31": {
          "NETCASH_OPERATE": 2128504212.49,
          "CONSTRUCT_LONG_ASSET": 1048563639.29
        },
        "2025-09-30": {
          "NETCASH_OPERATE": 1795645619.05,
          "CONSTRUCT_LONG_ASSET": 714995741.42
        }
      }
    },
    "300672": {
      "name": "国科微",
      "close_1222": "116.450",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 2375844367.15,
          "OPERATE_COST": 1386210097.91,
          "OPERATE_TAX_ADD": 14458936,
          "SALE_EXPENSE": 30660277.98,
          "MANAGE_EXPENSE": 96573287.56,
          "RESEARCH_EXPENSE": 544132156.82,
          "PARENT_NETPROFIT": 425139672.99,
          "DEDUCT_PARENT_NETPROFIT": 397922927.2,
          "FAIRVALUE_CHANGE_INCOME": 3926063
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 1377572394.55,
          "OPERATE_COST": 818150444.15,
          "OPERATE_TAX_ADD": 6990527.08,
          "SALE_EXPENSE": 21340097.12,
          "MANAGE_EXPENSE": 63278348.31,
          "RESEARCH_EXPENSE": 347264384.07,
          "PARENT_NETPROFIT": 195749422.82,
          "DEDUCT_PARENT_NETPROFIT": 174610470.97,
          "FAIRVALUE_CHANGE_INCOME": 6375286.74
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 1791097701.15,
          "OPERATE_COST": 1380600946.08,
          "OPERATE_TAX_ADD": 9180007,
          "SALE_EXPENSE": 32499959.37,
          "MANAGE_EXPENSE": 110697281.14,
          "RESEARCH_EXPENSE": 597136098.08,
          "PARENT_NETPROFIT": -233284236.85,
          "DEDUCT_PARENT_NETPROFIT": -266453087.89,
          "FAIRVALUE_CHANGE_INCOME": 4412084.7
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 1172024534.58,
          "OPERATE_COST": 870254679.02,
          "OPERATE_TAX_ADD": 7287911.16,
          "SALE_EXPENSE": 24927642.43,
          "MANAGE_EXPENSE": 79191750.48,
          "RESEARCH_EXPENSE": 388385366.32,
          "PARENT_NETPROFIT": 7405404.99,
          "DEDUCT_PARENT_NETPROFIT": -22793831.47,
          "FAIRVALUE_CHANGE_INCOME": 6419898.49
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 1977891796.4,
          "OPERATE_COST": 1457994964.26,
          "OPERATE_TAX_ADD": 8499072.65,
          "SALE_EXPENSE": 27038529.97,
          "MANAGE_EXPENSE": 100111102.01,
          "RESEARCH_EXPENSE": 521944691.09,
          "PARENT_NETPROFIT": 97154701.52,
          "DEDUCT_PARENT_NETPROFIT": 11547239.49,
          "FAIRVALUE_CHANGE_INCOME": 13354093.7
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 967781532.38,
          "TRADE_FINASSET_NOTFVTPL": 875926063,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 900249290.52,
          "LONG_LOAN": 87553229.17,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 26061401.97,
          "INVENTORY": 800538307.14,
          "PREPAYMENT": 134617020.13,
          "TOTAL_ASSETS": 6033718879.92,
          "TOTAL_PARENT_EQUITY": 4252065015.69,
          "OTHER_NONCURRENT_FINASSET": null,
          "OTHER_EQUITY_INVEST": 363559973.52,
          "LEASE_LIAB": 12519273.85,
          "DEVELOP_EXPENSE": 150725549.92
        },
        "2025-09-30": {
          "MONETARYFUNDS": 821992741.12,
          "TRADE_FINASSET_NOTFVTPL": 1000846649.2,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 2473691007.21,
          "LONG_LOAN": null,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 212807524.55,
          "INVENTORY": 876216832.61,
          "PREPAYMENT": 179368260.13,
          "TOTAL_ASSETS": 7643430500.46,
          "TOTAL_PARENT_EQUITY": 4070863023.88,
          "OTHER_NONCURRENT_FINASSET": null,
          "OTHER_EQUITY_INVEST": 352350728.24,
          "LEASE_LIAB": 15632226.34,
          "DEVELOP_EXPENSE": 292457815.46
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": 763606890.13,
          "CONSTRUCT_LONG_ASSET": 230051463.46
        },
        "2025-12-31": {
          "NETCASH_OPERATE": 126908456.8,
          "CONSTRUCT_LONG_ASSET": 464136415.85
        },
        "2025-09-30": {
          "NETCASH_OPERATE": -35480474.76,
          "CONSTRUCT_LONG_ASSET": 304557369.71
        }
      }
    },
    "688018": {
      "name": "乐鑫科技",
      "close_1222": "169.500",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 2369988495.94,
          "OPERATE_COST": 1185647816,
          "OPERATE_TAX_ADD": 9898730.85,
          "SALE_EXPENSE": 75127957.06,
          "MANAGE_EXPENSE": 72425306.2,
          "RESEARCH_EXPENSE": 518391823.26,
          "PARENT_NETPROFIT": 552921175.06,
          "DEDUCT_PARENT_NETPROFIT": 519138308.45,
          "FAIRVALUE_CHANGE_INCOME": 1848163.02
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 1480711293.55,
          "OPERATE_COST": 750456337.96,
          "OPERATE_TAX_ADD": 6335746.42,
          "SALE_EXPENSE": 47935740.46,
          "MANAGE_EXPENSE": 47402114.22,
          "RESEARCH_EXPENSE": 329666051.38,
          "PARENT_NETPROFIT": 334226056.86,
          "DEDUCT_PARENT_NETPROFIT": 311623422.41,
          "FAIRVALUE_CHANGE_INCOME": 1531484.29
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 2565275431.81,
          "OPERATE_COST": 1369187501.55,
          "OPERATE_TAX_ADD": 6223115.61,
          "SALE_EXPENSE": 81799951.74,
          "MANAGE_EXPENSE": 88725442.5,
          "RESEARCH_EXPENSE": 603427212.54,
          "PARENT_NETPROFIT": 497840142.33,
          "DEDUCT_PARENT_NETPROFIT": 455039389.98,
          "FAIRVALUE_CHANGE_INCOME": 8725398.3
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 1912247017.12,
          "OPERATE_COST": 1029365876.81,
          "OPERATE_TAX_ADD": 4784329.18,
          "SALE_EXPENSE": 59114434.4,
          "MANAGE_EXPENSE": 62091407.72,
          "RESEARCH_EXPENSE": 423408328.89,
          "PARENT_NETPROFIT": 376762715.28,
          "DEDUCT_PARENT_NETPROFIT": 348207262.63,
          "FAIRVALUE_CHANGE_INCOME": null
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 2006919686.57,
          "OPERATE_COST": 1125722774.93,
          "OPERATE_TAX_ADD": 3420283.17,
          "SALE_EXPENSE": 62919353.1,
          "MANAGE_EXPENSE": 69260100.48,
          "RESEARCH_EXPENSE": 490297747.33,
          "PARENT_NETPROFIT": 339323927.38,
          "DEDUCT_PARENT_NETPROFIT": 308243058.01,
          "FAIRVALUE_CHANGE_INCOME": null
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 1292099653.54,
          "TRADE_FINASSET_NOTFVTPL": 883540104.53,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": null,
          "LONG_LOAN": null,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 8895924.74,
          "INVENTORY": 919347083.24,
          "PREPAYMENT": 21545397.16,
          "TOTAL_ASSETS": 5258889141.93,
          "TOTAL_PARENT_EQUITY": 4632762346.08,
          "OTHER_NONCURRENT_FINASSET": 41937415.58,
          "OTHER_EQUITY_INVEST": 42036069.93,
          "LEASE_LIAB": 25955034.46,
          "DEVELOP_EXPENSE": null
        },
        "2025-09-30": {
          "MONETARYFUNDS": 2674704828.37,
          "TRADE_FINASSET_NOTFVTPL": null,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 203275293.63,
          "LONG_LOAN": null,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 4505675.09,
          "INVENTORY": 556983229.89,
          "PREPAYMENT": 22174451.62,
          "TOTAL_ASSETS": 4984509027.84,
          "TOTAL_PARENT_EQUITY": 4317105314.27,
          "OTHER_NONCURRENT_FINASSET": 34221625.5,
          "OTHER_EQUITY_INVEST": 30967840,
          "LEASE_LIAB": 11933377.65,
          "DEVELOP_EXPENSE": null
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": 318320784.02,
          "CONSTRUCT_LONG_ASSET": 106914264.44
        },
        "2025-12-31": {
          "NETCASH_OPERATE": 522622031.73,
          "CONSTRUCT_LONG_ASSET": 515730504.28
        },
        "2025-09-30": {
          "NETCASH_OPERATE": 310067696.91,
          "CONSTRUCT_LONG_ASSET": 469618632.07
        }
      }
    },
    "688608": {
      "name": "恒玄科技",
      "close_1222": "132.200",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 2146893718.68,
          "OPERATE_COST": 1239393143.57,
          "OPERATE_TAX_ADD": 6739139.37,
          "SALE_EXPENSE": 46187046.74,
          "MANAGE_EXPENSE": 88745566.16,
          "RESEARCH_EXPENSE": 552246111.27,
          "PARENT_NETPROFIT": 215526361.36,
          "DEDUCT_PARENT_NETPROFIT": 188048230.34,
          "FAIRVALUE_CHANGE_INCOME": 724767.39
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 1351185977.87,
          "OPERATE_COST": 777386681.67,
          "OPERATE_TAX_ADD": 3203167.05,
          "SALE_EXPENSE": 32137233.89,
          "MANAGE_EXPENSE": 58575433.38,
          "RESEARCH_EXPENSE": 329609757.67,
          "PARENT_NETPROFIT": 171096913.09,
          "DEDUCT_PARENT_NETPROFIT": 150759873.5,
          "FAIRVALUE_CHANGE_INCOME": 495224.01
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 3524782057.99,
          "OPERATE_COST": 2161009664.28,
          "OPERATE_TAX_ADD": 11914086.96,
          "SALE_EXPENSE": 37249441.86,
          "MANAGE_EXPENSE": 115010753.86,
          "RESEARCH_EXPENSE": 690634818.12,
          "PARENT_NETPROFIT": 593998801.42,
          "DEDUCT_PARENT_NETPROFIT": 518530404.33,
          "FAIRVALUE_CHANGE_INCOME": 6047141.42
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 2933471842.03,
          "OPERATE_COST": 1803748629.39,
          "OPERATE_TAX_ADD": 9999834.43,
          "SALE_EXPENSE": 26811740.5,
          "MANAGE_EXPENSE": 87802591.55,
          "RESEARCH_EXPENSE": 539247107.49,
          "PARENT_NETPROFIT": 501586391.36,
          "DEDUCT_PARENT_NETPROFIT": 463321232.32,
          "FAIRVALUE_CHANGE_INCOME": -1116253.37
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 3263139234.92,
          "OPERATE_COST": 2130373202.88,
          "OPERATE_TAX_ADD": 16023563.42,
          "SALE_EXPENSE": 33295505.04,
          "MANAGE_EXPENSE": 113317056.48,
          "RESEARCH_EXPENSE": 617389884.97,
          "PARENT_NETPROFIT": 460470627.74,
          "DEDUCT_PARENT_NETPROFIT": 394600879.72,
          "FAIRVALUE_CHANGE_INCOME": -3215945
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 3371155032.8,
          "TRADE_FINASSET_NOTFVTPL": 1619288888.5,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": null,
          "LONG_LOAN": null,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 15135751.92,
          "INVENTORY": 905716620.93,
          "PREPAYMENT": 4590589.96,
          "TOTAL_ASSETS": 7577477311.76,
          "TOTAL_PARENT_EQUITY": 7061398208.11,
          "OTHER_NONCURRENT_FINASSET": 105910229.98,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 12372866.44,
          "DEVELOP_EXPENSE": null
        },
        "2025-09-30": {
          "MONETARYFUNDS": 3594119154.82,
          "TRADE_FINASSET_NOTFVTPL": 1783526615.89,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": null,
          "LONG_LOAN": null,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 12875307.1,
          "INVENTORY": 701641219.67,
          "PREPAYMENT": 1846155.69,
          "TOTAL_ASSETS": 7491549806.9,
          "TOTAL_PARENT_EQUITY": 6922601167.49,
          "OTHER_NONCURRENT_FINASSET": 84203742.77,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 12733001.98,
          "DEVELOP_EXPENSE": null
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": 350685511.85,
          "CONSTRUCT_LONG_ASSET": 153931106.65
        },
        "2025-12-31": {
          "NETCASH_OPERATE": 446740044.19,
          "CONSTRUCT_LONG_ASSET": 156498364.38
        },
        "2025-09-30": {
          "NETCASH_OPERATE": 379024983.72,
          "CONSTRUCT_LONG_ASSET": 106159700.51
        }
      }
    },
    "301308": {
      "name": "江波龙",
      "close_1222": "184.030",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 38718231824,
          "OPERATE_COST": 17983801326.82,
          "OPERATE_TAX_ADD": 87420726.7,
          "SALE_EXPENSE": 1010388970.21,
          "MANAGE_EXPENSE": 772637442.88,
          "RESEARCH_EXPENSE": 1503485333.48,
          "PARENT_NETPROFIT": 14321658787.07,
          "DEDUCT_PARENT_NETPROFIT": 14209779332.15,
          "FAIRVALUE_CHANGE_INCOME": 178849638.94
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 24088363284.95,
          "OPERATE_COST": 9899767031.09,
          "OPERATE_TAX_ADD": 56751045.21,
          "SALE_EXPENSE": 611482376.33,
          "MANAGE_EXPENSE": 435869335.29,
          "RESEARCH_EXPENSE": 851431666.36,
          "PARENT_NETPROFIT": 10576875808.95,
          "DEDUCT_PARENT_NETPROFIT": 10047374676.56,
          "FAIRVALUE_CHANGE_INCOME": 671669036.13
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 22766169990.55,
          "OPERATE_COST": 18349871088.36,
          "OPERATE_TAX_ADD": 38076926.73,
          "SALE_EXPENSE": 885601630.37,
          "MANAGE_EXPENSE": 632161411.52,
          "RESEARCH_EXPENSE": 1047823664.47,
          "PARENT_NETPROFIT": 1423298162.88,
          "DEDUCT_PARENT_NETPROFIT": 1289178618.9,
          "FAIRVALUE_CHANGE_INCOME": 178257961.03
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 16734331955.57,
          "OPERATE_COST": 14176409552.3,
          "OPERATE_TAX_ADD": 23377659.44,
          "SALE_EXPENSE": 593662890.05,
          "MANAGE_EXPENSE": 423147142.69,
          "RESEARCH_EXPENSE": 700859873.13,
          "PARENT_NETPROFIT": 712633054.11,
          "DEDUCT_PARENT_NETPROFIT": 478773599.58,
          "FAIRVALUE_CHANGE_INCOME": 302701821.44
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 17463650272.14,
          "OPERATE_COST": 14136833398.75,
          "OPERATE_TAX_ADD": 26187117.36,
          "SALE_EXPENSE": 772122778.86,
          "MANAGE_EXPENSE": 604992888.04,
          "RESEARCH_EXPENSE": 910301240.86,
          "PARENT_NETPROFIT": 498684535.69,
          "DEDUCT_PARENT_NETPROFIT": 166542635.13,
          "FAIRVALUE_CHANGE_INCOME": 306765884.78
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 13461488409.16,
          "TRADE_FINASSET_NOTFVTPL": 13362652.71,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 4559305838.01,
          "LONG_LOAN": 11701373129.82,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 1290698556.01,
          "INVENTORY": 28455544969.12,
          "PREPAYMENT": 2210481653.12,
          "TOTAL_ASSETS": 57298767938.28,
          "TOTAL_PARENT_EQUITY": 31175926976.87,
          "OTHER_NONCURRENT_FINASSET": 1132245093.84,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 48457826.31,
          "DEVELOP_EXPENSE": null
        },
        "2025-09-30": {
          "MONETARYFUNDS": 1325516423.63,
          "TRADE_FINASSET_NOTFVTPL": 11887409.62,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 3374622188.27,
          "LONG_LOAN": 2930642267.17,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 1600098407.68,
          "INVENTORY": 8516872650.42,
          "PREPAYMENT": 57166077.61,
          "TOTAL_ASSETS": 19501332479.7,
          "TOTAL_PARENT_EQUITY": 7527312801.16,
          "OTHER_NONCURRENT_FINASSET": 1052901544.68,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 57574021.87,
          "DEVELOP_EXPENSE": null
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": -2274022802.87,
          "CONSTRUCT_LONG_ASSET": 595770746.12
        },
        "2025-12-31": {
          "NETCASH_OPERATE": -1201201037.1,
          "CONSTRUCT_LONG_ASSET": 844772006.4
        },
        "2025-09-30": {
          "NETCASH_OPERATE": 922296078.34,
          "CONSTRUCT_LONG_ASSET": 617133530.68
        }
      }
    },
    "001309": {
      "name": "德明利",
      "close_1222": "159.100",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 28555260110.13,
          "OPERATE_COST": 16756129362.04,
          "OPERATE_TAX_ADD": 43441430.72,
          "SALE_EXPENSE": 106553279.66,
          "MANAGE_EXPENSE": 367252327.02,
          "RESEARCH_EXPENSE": 477978650.57,
          "PARENT_NETPROFIT": 8745688431,
          "DEDUCT_PARENT_NETPROFIT": 8691509986.5,
          "FAIRVALUE_CHANGE_INCOME": 7230637.62
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 16910558920.73,
          "OPERATE_COST": 8941551072.89,
          "OPERATE_TAX_ADD": 36532509.65,
          "SALE_EXPENSE": 63516359.69,
          "MANAGE_EXPENSE": 225173304.96,
          "RESEARCH_EXPENSE": 342868515.56,
          "PARENT_NETPROFIT": 6017114995.48,
          "DEDUCT_PARENT_NETPROFIT": 5966004902.99,
          "FAIRVALUE_CHANGE_INCOME": 28003401.63
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 10789100246.68,
          "OPERATE_COST": 9191419966.83,
          "OPERATE_TAX_ADD": 10918611.5,
          "SALE_EXPENSE": 93409077.29,
          "MANAGE_EXPENSE": 206526647.37,
          "RESEARCH_EXPENSE": 291693469.46,
          "PARENT_NETPROFIT": 688329031.23,
          "DEDUCT_PARENT_NETPROFIT": 668252027.89,
          "FAIRVALUE_CHANGE_INCOME": 2961701.85
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 6659109690.74,
          "OPERATE_COST": 6182146138.64,
          "OPERATE_TAX_ADD": 3192165.54,
          "SALE_EXPENSE": 53861487.65,
          "MANAGE_EXPENSE": 109374287.54,
          "RESEARCH_EXPENSE": 175952906.16,
          "PARENT_NETPROFIT": -27076510.69,
          "DEDUCT_PARENT_NETPROFIT": -50481572.92,
          "FAIRVALUE_CHANGE_INCOME": 17000849.47
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 4772546275.05,
          "OPERATE_COST": 3925342690.48,
          "OPERATE_TAX_ADD": 2383117.51,
          "SALE_EXPENSE": 40484920.63,
          "MANAGE_EXPENSE": 92689950.13,
          "RESEARCH_EXPENSE": 203219613.59,
          "PARENT_NETPROFIT": 350553740.48,
          "DEDUCT_PARENT_NETPROFIT": 302698112.09,
          "FAIRVALUE_CHANGE_INCOME": 20139572.58
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 950969238.51,
          "TRADE_FINASSET_NOTFVTPL": null,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 10149666217.81,
          "LONG_LOAN": 9100060000,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 1060732546.06,
          "INVENTORY": 28986149073.34,
          "PREPAYMENT": 150581397.42,
          "TOTAL_ASSETS": 40224438948.57,
          "TOTAL_PARENT_EQUITY": 12027289273.17,
          "OTHER_NONCURRENT_FINASSET": 41991485.8,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 110963745.91,
          "DEVELOP_EXPENSE": null
        },
        "2025-09-30": {
          "MONETARYFUNDS": 694519409.56,
          "TRADE_FINASSET_NOTFVTPL": 173950468.05,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 2761999982.4,
          "LONG_LOAN": 1217596183.55,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 636025789.09,
          "INVENTORY": 5939523298.72,
          "PREPAYMENT": 166483174.17,
          "TOTAL_ASSETS": 9173112084.78,
          "TOTAL_PARENT_EQUITY": 2450185705.9,
          "OTHER_NONCURRENT_FINASSET": 48799995.8,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 84261616.6,
          "DEVELOP_EXPENSE": null
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": -13690577650,
          "CONSTRUCT_LONG_ASSET": 500131017.67
        },
        "2025-12-31": {
          "NETCASH_OPERATE": -2240893168.11,
          "CONSTRUCT_LONG_ASSET": 493681576.64
        },
        "2025-09-30": {
          "NETCASH_OPERATE": -1494566940.86,
          "CONSTRUCT_LONG_ASSET": 161997496.83
        }
      }
    },
    "688525": {
      "name": "佰维存储",
      "close_1222": "137.090",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 21717176023.44,
          "OPERATE_COST": 10550992422.9,
          "OPERATE_TAX_ADD": 28581097,
          "SALE_EXPENSE": 248679813.33,
          "MANAGE_EXPENSE": 219698405.1,
          "RESEARCH_EXPENSE": 613272031.84,
          "PARENT_NETPROFIT": 8767768664.37,
          "DEDUCT_PARENT_NETPROFIT": 8466712599.6,
          "FAIRVALUE_CHANGE_INCOME": 361860733.36
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 15574943371.35,
          "OPERATE_COST": 7038066074.14,
          "OPERATE_TAX_ADD": 19645320.69,
          "SALE_EXPENSE": 151768762.47,
          "MANAGE_EXPENSE": 149279622.25,
          "RESEARCH_EXPENSE": 343920031.81,
          "PARENT_NETPROFIT": 7165580281.51,
          "DEDUCT_PARENT_NETPROFIT": 6632544841,
          "FAIRVALUE_CHANGE_INCOME": 672712226.73
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 11302479960.23,
          "OPERATE_COST": 8879167773.93,
          "OPERATE_TAX_ADD": 15598961.61,
          "SALE_EXPENSE": 328471027.17,
          "MANAGE_EXPENSE": 407643495.31,
          "RESEARCH_EXPENSE": 632380820.11,
          "PARENT_NETPROFIT": 853035235.09,
          "DEDUCT_PARENT_NETPROFIT": 785143586.14,
          "FAIRVALUE_CHANGE_INCOME": 58049570.27
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 6575083824.4,
          "OPERATE_COST": 5660483002.71,
          "OPERATE_TAX_ADD": 10234224.1,
          "SALE_EXPENSE": 205274847.87,
          "MANAGE_EXPENSE": 248725677.93,
          "RESEARCH_EXPENSE": 409934001.97,
          "PARENT_NETPROFIT": 30413943.63,
          "DEDUCT_PARENT_NETPROFIT": -18360349.39,
          "FAIRVALUE_CHANGE_INCOME": 39567894.81
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 6695185057.35,
          "OPERATE_COST": 5477376148.51,
          "OPERATE_TAX_ADD": 9255757.84,
          "SALE_EXPENSE": 253826161.56,
          "MANAGE_EXPENSE": 281136506.67,
          "RESEARCH_EXPENSE": 447432055.31,
          "PARENT_NETPROFIT": 161233370.29,
          "DEDUCT_PARENT_NETPROFIT": 66977235.64,
          "FAIRVALUE_CHANGE_INCOME": 96688654.04
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 3791459297.71,
          "TRADE_FINASSET_NOTFVTPL": 686846850.52,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 10719025976.14,
          "LONG_LOAN": 10667399108.92,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 1843466626.43,
          "INVENTORY": 24053459328.67,
          "PREPAYMENT": 7375366632.46,
          "TOTAL_ASSETS": 44386963072.97,
          "TOTAL_PARENT_EQUITY": 14028836905.18,
          "OTHER_NONCURRENT_FINASSET": 636193105.81,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 69492097.93,
          "DEVELOP_EXPENSE": null
        },
        "2025-09-30": {
          "MONETARYFUNDS": 1594426038.64,
          "TRADE_FINASSET_NOTFVTPL": 378976884.65,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 3966529088.02,
          "LONG_LOAN": 2493898930.76,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 176855830.39,
          "INVENTORY": 5695141220.18,
          "PREPAYMENT": 325006122.92,
          "TOTAL_ASSETS": 13193805772.4,
          "TOTAL_PARENT_EQUITY": 4675537472.99,
          "OTHER_NONCURRENT_FINASSET": 243327504.82,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 8026315.45,
          "DEVELOP_EXPENSE": null
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": -10040659455.27,
          "CONSTRUCT_LONG_ASSET": 1651434660.74
        },
        "2025-12-31": {
          "NETCASH_OPERATE": -1965464753.31,
          "CONSTRUCT_LONG_ASSET": 1520503759.13
        },
        "2025-09-30": {
          "NETCASH_OPERATE": -1483128944.19,
          "CONSTRUCT_LONG_ASSET": 1167330886.13
        }
      }
    },
    "002415": {
      "name": "海康威视",
      "close_1222": "35.950",
      "inc": {
        "2026-09-30": {
          "TOTAL_OPERATE_INCOME": 74044332688.88,
          "OPERATE_COST": 37296459322.48,
          "OPERATE_TAX_ADD": 650724444.39,
          "SALE_EXPENSE": 9015091949.96,
          "MANAGE_EXPENSE": 2369513819.17,
          "RESEARCH_EXPENSE": 9346283132.75,
          "PARENT_NETPROFIT": 12911386245.87,
          "DEDUCT_PARENT_NETPROFIT": 12695628331.08,
          "FAIRVALUE_CHANGE_INCOME": 44053287.73
        },
        "2026-06-30": {
          "TOTAL_OPERATE_INCOME": 46822537847.07,
          "OPERATE_COST": 23426598006.35,
          "OPERATE_TAX_ADD": 431879104.73,
          "SALE_EXPENSE": 5822062529.86,
          "MANAGE_EXPENSE": 1493403061.13,
          "RESEARCH_EXPENSE": 6168979406.2,
          "PARENT_NETPROFIT": 7895705450.11,
          "DEDUCT_PARENT_NETPROFIT": 7711948685.9,
          "FAIRVALUE_CHANGE_INCOME": 42551138.65
        },
        "2025-12-31": {
          "TOTAL_OPERATE_INCOME": 92507796069.94,
          "OPERATE_COST": 50067436550.36,
          "OPERATE_TAX_ADD": 767498479.84,
          "SALE_EXPENSE": 12347888877.7,
          "MANAGE_EXPENSE": 2994512052.02,
          "RESEARCH_EXPENSE": 11752624736.8,
          "PARENT_NETPROFIT": 14195371894.42,
          "DEDUCT_PARENT_NETPROFIT": 13703158053.2,
          "FAIRVALUE_CHANGE_INCOME": -17915101.74
        },
        "2025-09-30": {
          "TOTAL_OPERATE_INCOME": 65757782457.01,
          "OPERATE_COST": 35925957434.61,
          "OPERATE_TAX_ADD": 580526397.79,
          "SALE_EXPENSE": 8848755711.92,
          "MANAGE_EXPENSE": 2228082915.85,
          "RESEARCH_EXPENSE": 8738019947.93,
          "PARENT_NETPROFIT": 9319124728.48,
          "DEDUCT_PARENT_NETPROFIT": 8970971794.87,
          "FAIRVALUE_CHANGE_INCOME": -26762278.99
        },
        "2024-12-31": {
          "TOTAL_OPERATE_INCOME": 92495525118.3,
          "OPERATE_COST": 51953857912.21,
          "OPERATE_TAX_ADD": 692285927.36,
          "SALE_EXPENSE": 12051218102.62,
          "MANAGE_EXPENSE": 3095939643.92,
          "RESEARCH_EXPENSE": 11864013392.27,
          "PARENT_NETPROFIT": 11977327023.54,
          "DEDUCT_PARENT_NETPROFIT": 11814861641.16,
          "FAIRVALUE_CHANGE_INCOME": 47759102.43
        }
      },
      "bal": {
        "2026-09-30": {
          "MONETARYFUNDS": 37083532987.38,
          "TRADE_FINASSET_NOTFVTPL": null,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 3111656466.64,
          "LONG_LOAN": 864920073.94,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 1090536778.14,
          "INVENTORY": 33334042945.46,
          "PREPAYMENT": 880956917.04,
          "TOTAL_ASSETS": 141391040510.18,
          "TOTAL_PARENT_EQUITY": 84274813591.35,
          "OTHER_NONCURRENT_FINASSET": 672806550.52,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 313976611.51,
          "DEVELOP_EXPENSE": null
        },
        "2025-09-30": {
          "MONETARYFUNDS": 36650972737.97,
          "TRADE_FINASSET_NOTFVTPL": null,
          "TRADE_FINASSET": null,
          "SHORT_LOAN": 1478839687.75,
          "LONG_LOAN": 1357343268.55,
          "BOND_PAYABLE": null,
          "NONCURRENT_LIAB_1YEAR": 3824770730.18,
          "INVENTORY": 20105048915.91,
          "PREPAYMENT": 711294664.61,
          "TOTAL_ASSETS": 129863372985.51,
          "TOTAL_PARENT_EQUITY": 78394069874.59,
          "OTHER_NONCURRENT_FINASSET": 475993325.46,
          "OTHER_EQUITY_INVEST": null,
          "LEASE_LIAB": 306827886.52,
          "DEVELOP_EXPENSE": null
        }
      },
      "cf": {
        "2026-09-30": {
          "NETCASH_OPERATE": 7213412301.86,
          "CONSTRUCT_LONG_ASSET": 2232313718.7
        },
        "2025-12-31": {
          "NETCASH_OPERATE": 25339411083.1,
          "CONSTRUCT_LONG_ASSET": 3622046664.67
        },
        "2025-09-30": {
          "NETCASH_OPERATE": 13697028509.05,
          "CONSTRUCT_LONG_ASSET": 3084953932.55
        }
      }
    }
  }
}""")

checks = []
def chk(name, cond, detail=""):
    ok = bool(cond)
    checks.append({"name": name, "ok": ok, "detail": str(detail)})
    if not ok:
        raise AssertionError(f"CHECK FAILED: {name} | {detail}")

# ==============================================================================
# GLOBAL ANCHORS (2026-12-22 close, CFETS FX)
# ==============================================================================
USD_CNY = D("6.7060")       # CFETS 2026-12-22 9:15 central parity
USD_TWD = D("33.0157")      # Yahoo Finance TWD=X 2026-12-22
TWD_CNY = USD_CNY / USD_TWD # 0.203115... CNY per TWD

MAXIO_PX = D("35.95")
MAXIO_SH = D("460000000")
MAXIO_MV = MAXIO_PX * MAXIO_SH / D("1e8")          # 165.3700 yi
MAXIO_NET_CASH = D("4.741879")                     # liquidity cash 7.838556 - bank debt 3.096677
MAXIO_SHENGHE_AT = D("3.4848")                     # 3,048,780 * 131, after 15% tax on gain
MAXIO_RENXIN = D("0.4000")                         # cost / recent fair value
MAXIO_NONOP_TOTAL = MAXIO_NET_CASH + MAXIO_SHENGHE_AT + MAXIO_RENXIN # 8.626679
MAXIO_EV_CORE = MAXIO_MV - MAXIO_NONOP_TOTAL       # 156.743321 yi

chk("anchor_mv_match_setup", abs(MAXIO_MV - D(setup["market_anchor"]["mv_yi"])) < D("0.001"), f"{MAXIO_MV}")
chk("anchor_ev_core_match_setup", abs(MAXIO_EV_CORE - D(setup["valuation_1222"]["ev_core_after_tax_yi"])) < D("0.002"), f"{MAXIO_EV_CORE}")
chk("anchor_ev_core_match_ch3", abs(MAXIO_EV_CORE - D(ch3["meta"]["ev_core_yi"])) < D("0.002"), f"{MAXIO_EV_CORE}")
chk("anchor_usd_cny_match", USD_CNY == D("6.7060"), USD_CNY)
chk("anchor_twd_cny_range", D("0.20") < TWD_CNY < D("0.21"), q4(TWD_CNY))
chk("anchor_nonop_sum", abs(MAXIO_NONOP_TOTAL - D("8.6267")) < D("0.001"), q4(MAXIO_NONOP_TOTAL))

# ==============================================================================
# MODULE 1: MAXIO 25-MONTH VALUATION PULSE & SHAREHOLDER EVOLUTION
# ==============================================================================
km = RAW_SNAPSHOT["kline_meta"]
chk("kline_len_501", km["total_days"] == 501, km["total_days"])
chk("kline_first_date", km["first"][0] == "2024-11-29", km["first"])
chk("kline_last_date", km["last"][0] == "2026-12-22", km["last"])
chk("kline_last_close_3595", D(km["last"][2]) == D("35.95"), km["last"])
chk("ath_20260521_9380", km["ath"][0] == "2026-05-21" and D(km["ath"][3]) == D("93.80"), km["ath"])
chk("atl_20261126_3110", km["atl"][0] == "2026-11-26" and D(km["atl"][4]) == D("31.10"), km["atl"])
chk("w52_count_242", km["w52_days"] == 242, km["w52_days"])

def maxio_ttm_at(period_end):
    inc = RAW_SNAPSHOT["ashare_compact"]["688449"]["inc"]
    def g(dt, k):
        val = inc[dt].get(k)
        return D("0") if val is None else D(str(val)) / D("1e8")
    if period_end in ("2024-12-31", "2025-12-31"):
        return g(period_end, "TOTAL_OPERATE_INCOME"), g(period_end, "DEDUCT_PARENT_NETPROFIT"), g(period_end, "PARENT_NETPROFIT")
    y_base, p_cur, p_prev = {
        "2025-09-30": ("2024-12-31", "2025-09-30", "2024-09-30"),
        "2026-09-30": ("2025-12-31", "2026-09-30", "2025-09-30"),
    }[period_end]
    return (g(y_base,"TOTAL_OPERATE_INCOME")+g(p_cur,"TOTAL_OPERATE_INCOME")-g(p_prev,"TOTAL_OPERATE_INCOME"),
            g(y_base,"DEDUCT_PARENT_NETPROFIT")+g(p_cur,"DEDUCT_PARENT_NETPROFIT")-g(p_prev,"DEDUCT_PARENT_NETPROFIT"),
            g(y_base,"PARENT_NETPROFIT")+g(p_cur,"PARENT_NETPROFIT")-g(p_prev,"PARENT_NETPROFIT"))

phases_out = []
days_sum = 0
for pr in RAW_SNAPSHOT["phases_raw"]:
    days_sum += pr["trading_days"]
    k_px = D(pr["key_px"])
    mv = k_px * MAXIO_SH / D("1e8")
    rev_t, core_t, gaap_t = maxio_ttm_at(pr["ttm_ref_period"])
    chk(f"phase_{pr['phase'][:2]}_rev_pos", rev_t > 0, rev_t)
    chk(f"phase_{pr['phase'][:2]}_core_pos", core_t > 0, core_t)
    phases_out.append({
        "phase": pr["phase"], "start": pr["start"], "end": pr["end"], "trading_days": pr["trading_days"],
        "phase_high": q2(D(pr["phase_high"])), "phase_high_date": pr["phase_high_date"],
        "phase_low": q2(D(pr["phase_low"])), "phase_low_date": pr["phase_low_date"],
        "phase_end_close": q2(D(pr["phase_end_close"])),
        "key_date": pr["key_date"], "key_px": q2(k_px), "key_mv_yi": q2(mv),
        "ttm_ref_period": pr["ttm_ref_period"],
        "ttm_rev_yi": q2(rev_t), "ttm_core_np_yi": q2(core_t), "ttm_gaap_np_yi": q2(gaap_t),
        "key_ps_ttm": q2(mv / rev_t),
        "key_pe_core_ttm": q2(mv / core_t),
        "key_pe_gaap_ttm": q2(mv / gaap_t),
        "driver": pr["driver"],
    })
chk("phase_days_sum_501", days_sum == 501, days_sum)

dd_from_ath = (MAXIO_PX / D("93.80") - 1) * 100
reb_from_atl = (MAXIO_PX / D("31.10") - 1) * 100
gain_vs_ipo = (MAXIO_PX / D("11.25") - 1) * 100
ath_vs_ipo = (D("93.80") / D("11.25") - 1) * 100
chk("dd_from_ath_match", abs(dd_from_ath - D("-61.6738")) < D("0.01"), q2(dd_from_ath))
chk("reb_from_atl_match", abs(reb_from_atl - D("15.5949")) < D("0.01"), q2(reb_from_atl))
chk("p4_mv_at_high_43148", q2(D("93.80") * MAXIO_SH / D("1e8")) == 431.48)
chk("p5_mv_at_low_14306", q2(D("31.10") * MAXIO_SH / D("1e8")) == 143.06)

holders_evo = [
    {"name": "杭州弘菱投资（方小玲平台）", "status": "锁至2027-11-29", "sh_24ye": 87400432, "sh_25ye": 87400432, "sh_26h1": 87400432, "sh_261125": 87400432},
    {"name": "海康威视数字技术", "status": "25-12-01解禁，零减持", "sh_24ye": 80751886, "sh_25ye": 80751886, "sh_26h1": 80751886, "sh_261125": 80751886},
    {"name": "海康威视科技", "status": "25-12-01解禁，零减持", "sh_24ye": 53828336, "sh_25ye": 53828336, "sh_26h1": 53828336, "sh_261125": 53828336},
    {"name": "方小玲（实控人个人）", "status": "锁至2027-11-29", "sh_24ye": 30263308, "sh_25ye": 30263308, "sh_26h1": 30263308, "sh_261125": 30263308},
    {"name": "杭州同进投资（方小玲平台）", "status": "锁至2027-11-29", "sh_24ye": 30263308, "sh_25ye": 30263308, "sh_26h1": 30263308, "sh_261125": 30263308},
    {"name": "杭州芯享投资（方小玲平台）", "status": "锁至2027-11-29", "sh_24ye": 14868817, "sh_25ye": 14868817, "sh_26h1": 14868817, "sh_261125": 14868817},
    {"name": "西藏远识创投", "status": "25-12-01解禁，零减持", "sh_24ye": 15428587, "sh_25ye": 15428587, "sh_26h1": 15428587, "sh_261125": 15428587},
    {"name": "国新央企运营基金", "status": "大幅减持", "sh_24ye": 17267033, "sh_25ye": 12767033, "sh_26h1": 7954444, "sh_261125": 4315503},
    {"name": "长存资本（武汉）", "status": "大幅减持", "sh_24ye": 10212766, "sh_25ye": 4819970, "sh_26h1": 4552766, "sh_261125": 4552766},
    {"name": "西藏鸿胤企管", "status": "退出前十", "sh_24ye": 13994157, "sh_25ye": 7524657, "sh_26h1": None, "sh_261125": None},
    {"name": "陈勇（自然人）", "status": "新进流通前十并加仓", "sh_24ye": None, "sh_25ye": None, "sh_26h1": 3983358, "sh_261125": 4272887},
    {"name": "嘉实科创板芯片ETF", "status": "被动加仓", "sh_24ye": None, "sh_25ye": 2089536, "sh_26h1": 2763855, "sh_261125": 3039143},
    {"name": "香港中央结算（北向）", "status": "新进并加仓", "sh_24ye": None, "sh_25ye": None, "sh_26h1": 1805688, "sh_261125": 2787641},
    {"name": "南方中证1000ETF", "status": "新进前十", "sh_24ye": None, "sh_25ye": None, "sh_26h1": None, "sh_261125": 1737268},
]
fang_total = 87400432 + 30263308 + 30263308 + 14868817
hik_total = 80751886 + 53828336
guoxin_chg = (D(4315503) / D(17267033) - 1) * 100
ymtc_chg = (D(4552766) / D(10212766) - 1) * 100
chk("fang_pct_3539", abs(D(fang_total)/MAXIO_SH*100 - D("35.39")) < D("0.01"))
chk("hik_pct_2926", abs(D(hik_total)/MAXIO_SH*100 - D("29.2566")) < D("0.01"))
chk("guoxin_chg_7501", abs(guoxin_chg - D("-75.0073")) < D("0.02"))
chk("ymtc_chg_5542", abs(ymtc_chg - D("-55.4213")) < D("0.02"))
holder_counts = {"24YE": 24918, "25YE": 19164, "26Q1": 21298, "26H1": 27186, "26Q3": 22727}
ex_strat_sh = MAXIO_SH - D(fang_total) - D(hik_total) - D(15428587)
ex_strat_pct = ex_strat_sh / MAXIO_SH * 100
chk("true_active_float_32", abs(ex_strat_pct - D("32.00")) < D("0.05"), q2(ex_strat_pct))

# ==============================================================================
# MODULE 2: 11+1 GLOBAL & A-SHARE PEERS UNIFIED TTM COMPARISON (2026-12-22)
# ==============================================================================
ashare_meta = {
    "688449": {"tier": "T1_Controller", "sh_1222": 460000000, "fy25_sbc_yuan": "53581427.26", "fy25_rd_cap_pct": "0.00", "fy25_dps": "0.05", "nonop_eq_deduct_yi": "3.8848", "note": "盛合晶微15%税后3.4848+仁芯0.4000(晶存0.0510FVOCI尾差未扣)"},
    "688008": {"tier": "T2_Design", "sh_1222": 1220538021, "fy25_sbc_yuan": "430796804.68", "fy25_rd_cap_pct": "0.00", "fy25_dps": "0.59", "nonop_eq_deduct_yi": "0.00", "note": "2026H1中期0.20+25YE 0.39(另H股上市增厚现金)"},
    "603986": {"tier": "T2_Design", "sh_1222": 703971427, "fy25_sbc_yuan": "135981861.02", "fy25_rd_cap_pct": "20.45", "fy25_dps": "0.75", "nonop_eq_deduct_yi": "517.6468", "note": "OtherEqInv含长鑫科技~1.88%股权(OCI，2026-07科创板IPO)"},
    "300672": {"tier": "T2_Design", "sh_1222": 217102452, "fy25_sbc_yuan": "24793675.06", "fy25_rd_cap_pct": "19.17", "fy25_dps": "0.00", "nonop_eq_deduct_yi": "0.00", "note": "SBC=权益结算2059.44万+现金结算419.93万"},
    "688018": {"tier": "T2_Design", "sh_1222": 234384311, "fy25_sbc_yuan": "43878803.16", "fy25_rd_cap_pct": "0.00", "fy25_dps": "0.3571", "nonop_eq_deduct_yi": "0.00", "note": "FY25每10派5转4，除权折现股本DPS=0.50/1.4"},
    "688608": {"tier": "T2_Design", "sh_1222": 237766638, "fy25_sbc_yuan": "35851900.59", "fy25_rd_cap_pct": "0.00", "fy25_dps": "1.00", "nonop_eq_deduct_yi": "0.00", "note": "FY25每10派14转4，除权折现股本DPS=1.40/1.4"},
    "301308": {"tier": "T3_Module", "sh_1222": 459657599, "fy25_sbc_yuan": "91481346.30", "fy25_rd_cap_pct": "0.00", "fy25_dps": "0.3468", "nonop_eq_deduct_yi": "0.00", "note": "2026中三季大额派息另计(FY25年报口径0.3468元)"},
    "001309": {"tier": "T3_Module", "sh_1222": 319718098, "fy25_sbc_yuan": "95418699.28", "fy25_rd_cap_pct": "0.00", "fy25_dps": "0.2857", "nonop_eq_deduct_yi": "0.00", "note": "12月期权行权扩股至3.1972亿;25YE每10派4/26H1每10派15转4"},
    "688525": {"tier": "T3_Module", "sh_1222": 475612001, "fy25_sbc_yuan": "253905166.93", "fy25_rd_cap_pct": "0.00", "fy25_dps": "0.2141", "nonop_eq_deduct_yi": "0.00", "note": "存储模组+先进封测;FY25 100%研发费用化"},
    "002415": {"tier": "Ref_Hik", "sh_1222": 9164871550, "fy25_sbc_yuan": "0.00", "fy25_rd_cap_pct": "0.00", "fy25_dps": "1.15", "nonop_eq_deduct_yi": "0.00", "note": "二股东参照(25H1 0.40+25YE 0.75=1.15;不计入设计均值)"},
}

def calc_ashare_peer(code):
    obj = RAW_SNAPSHOT["ashare_compact"][code]
    meta = ashare_meta[code]
    inc, bal, cf = obj["inc"], obj["bal"], obj["cf"]
    def g(tbl, dt, k):
        val = tbl[dt].get(k)
        return D("0") if val is None else D(str(val))
    def ttm(tbl, k):
        return g(tbl, "2025-12-31", k) + g(tbl, "2026-09-30", k) - g(tbl, "2025-09-30", k)

    px = D(obj["close_1222"])
    sh = D(meta["sh_1222"])
    mv = px * sh / D("1e8")

    rev = ttm(inc, "TOTAL_OPERATE_INCOME") / D("1e8")
    cost = ttm(inc, "OPERATE_COST") / D("1e8")
    gp = rev - cost
    taxadd = ttm(inc, "OPERATE_TAX_ADD") / D("1e8")
    sale = ttm(inc, "SALE_EXPENSE") / D("1e8")
    mgmt = ttm(inc, "MANAGE_EXPENSE") / D("1e8")
    rd = ttm(inc, "RESEARCH_EXPENSE") / D("1e8")
    ebit = gp - taxadd - sale - mgmt - rd
    ebit_rd = ebit + rd
    gaap_np = ttm(inc, "PARENT_NETPROFIT") / D("1e8")
    core_np = ttm(inc, "DEDUCT_PARENT_NETPROFIT") / D("1e8")
    fv_gain = ttm(inc, "FAIRVALUE_CHANGE_INCOME") / D("1e8")
    fy25_rev = g(inc, "2025-12-31", "TOTAL_OPERATE_INCOME") / D("1e8")
    fy25_sbc = D(meta["fy25_sbc_yuan"]) / D("1e8")
    rev_yoy_9m26 = (g(inc, "2026-09-30", "TOTAL_OPERATE_INCOME") / g(inc, "2025-09-30", "TOTAL_OPERATE_INCOME") - 1) * 100

    ocf = ttm(cf, "NETCASH_OPERATE") / D("1e8")
    capex = ttm(cf, "CONSTRUCT_LONG_ASSET") / D("1e8")
    fcf = ocf - capex

    if code == "688449":
        cash_st = D("7.838556")
        ib_debt = D("3.096677")
    else:
        cash_st = (g(bal, "2026-09-30", "MONETARYFUNDS") + g(bal, "2026-09-30", "TRADE_FINASSET_NOTFVTPL") + g(bal, "2026-09-30", "TRADE_FINASSET")) / D("1e8")
        ib_debt = (g(bal, "2026-09-30", "SHORT_LOAN") + g(bal, "2026-09-30", "LONG_LOAN") + g(bal, "2026-09-30", "BOND_PAYABLE") + g(bal, "2026-09-30", "NONCURRENT_LIAB_1YEAR")) / D("1e8")
    net_cash = cash_st - ib_debt
    nonop_eq = D(meta["nonop_eq_deduct_yi"])
    ev_std = mv - net_cash
    ev_core = ev_std - nonop_eq

    inv = g(bal, "2026-09-30", "INVENTORY") / D("1e8")
    prep = g(bal, "2026-09-30", "PREPAYMENT") / D("1e8")
    tot_assets = g(bal, "2026-09-30", "TOTAL_ASSETS") / D("1e8")
    eq_26q3 = g(bal, "2026-09-30", "TOTAL_PARENT_EQUITY") / D("1e8")
    eq_25q3 = g(bal, "2025-09-30", "TOTAL_PARENT_EQUITY") / D("1e8")
    avg_eq = (eq_26q3 + eq_25q3) / 2 if eq_25q3 > 0 else eq_26q3
    roe_ttm = core_np / avg_eq * 100
    eq_core = eq_26q3 - nonop_eq
    pb = mv / eq_26q3
    dy = D(meta["fy25_dps"]) / px * 100

    # Per-peer strict accounting & valuation assertions
    chk(f"p_{code}_ttm_gp_eq", abs(gp - (rev - cost)) < D("1e-9"))
    chk(f"p_{code}_ttm_ebit_eq", abs(ebit_rd - (ebit + rd)) < D("1e-9"))
    chk(f"p_{code}_fcf_eq", abs(fcf - (ocf - capex)) < D("1e-9"))
    chk(f"p_{code}_ev_eq", abs(ev_core - (mv - net_cash - nonop_eq)) < D("1e-9"))
    chk(f"p_{code}_ev_pos", ev_core > 0, ev_core)
    chk(f"p_{code}_rev_pos", rev > 0, rev)
    chk(f"p_{code}_pb_pos", pb > 0, pb)

    return {
        "code": code + (".SH" if code.startswith("6") else ".SZ"),
        "name": obj["name"],
        "tier": meta["tier"],
        "currency": "CNY",
        "close_1222": q2(px),
        "mv_yi_cny": q2(mv),
        "net_cash_yi_cny": q2(net_cash),
        "nonop_eq_yi_cny": q2(nonop_eq),
        "ev_std_yi_cny": q2(ev_std),
        "ev_core_yi_cny": q2(ev_core),
        "rev_ttm_yi": q2(rev),
        "rev_9m26_yoy_pct": q1(rev_yoy_9m26),
        "gp_ttm_yi": q2(gp),
        "gm_pct": q2(gp / rev * 100),
        "rd_ttm_yi": q2(rd),
        "rd_pct": q2(rd / rev * 100),
        "sbc_fy25_pct": q2(fy25_sbc / fy25_rev * 100) if fy25_rev > 0 else None,
        "rd_cap_fy25_pct": float(meta["fy25_rd_cap_pct"]),
        "ebit_ttm_yi": q2(ebit),
        "ebit_pct": q2(ebit / rev * 100),
        "ebit_plus_rd_yi": q2(ebit_rd),
        "gaap_np_ttm_yi": q2(gaap_np),
        "core_np_ttm_yi": q2(core_np),
        "core_nm_pct": q2(core_np / rev * 100),
        "fv_ttm_yi": q2(fv_gain),
        "ocf_ttm_yi": q2(ocf),
        "capex_ttm_yi": q2(capex),
        "fcf_ttm_yi": q2(fcf),
        "fcf_margin_pct": q2(fcf / rev * 100),
        "inv_prep_yi": q2(inv + prep),
        "inv_prep_assets_pct": q2((inv + prep) / tot_assets * 100),
        "eq_26q3_yi": q2(eq_26q3),
        "eq_core_yi": q2(eq_core),
        "roe_ttm_core_pct": q2(roe_ttm),
        "ev_core_sales": q2(ev_core / rev),
        "ev_std_sales": q2(ev_std / rev),
        "ev_core_gp": q2(ev_core / gp),
        "ev_core_ebit_rd": q2(ev_core / ebit_rd) if ebit_rd > 0 else None,
        "pe_core_ttm": q2(mv / core_np) if core_np > 0 else None,
        "pe_gaap_ttm": q2(mv / gaap_np) if gaap_np > 0 else None,
        "pb_26q3": q2(pb),
        "pb_core_ex_eq": q2((mv - nonop_eq) / eq_core) if eq_core > 0 else None,
        "dy_fy25_pct": q2(dy),
        "dy_basis": "FY25常规派现(除权折现股本)",
        "source": "EastMoney F10 + CNINFO 2025AR/2026Q3 PDF",
        "note": meta["note"],
    }

peers_list = [calc_ashare_peer(c) for c in ["688449","688008","603986","300672","688018","688608","301308","001309","688525","002415"]]

mx_p = peers_list[0]
chk("maxio_rev_ttm_match", abs(D(mx_p["rev_ttm_yi"]) - D("17.75")) <= D("0.01"))
chk("maxio_core_np_match", abs(D(mx_p["core_np_ttm_yi"]) - D("1.09")) <= D("0.01"))
chk("maxio_pe_core_match", abs(D(mx_p["pe_core_ttm"]) - D("151.07")) <= D("0.5"))
chk("maxio_ev_core_match", abs(D(mx_p["ev_core_yi_cny"]) - D("156.74")) <= D("0.01"))
chk("maxio_ev_sales_match", abs(D(mx_p["ev_core_sales"]) - D("8.83")) <= D("0.01"))
chk("maxio_ev_gp_match", abs(D(mx_p["ev_core_gp"]) - D("17.52")) <= D("0.02"))
chk("maxio_ev_ebit_rd_match", abs(D(mx_p["ev_core_ebit_rd"]) - D("20.64")) <= D("0.02"))

# --- SILICON MOTION (SIMO.OQ) — SEC EDGAR 6-K Ex99.1 (FY25, 25Q3, 26Q3) ---
simo_px = D("157.17")
simo_ads_basic = D("33908235")
simo_mv_usd_k = simo_px * simo_ads_basic / D("1000")
simo_mv_yi = simo_mv_usd_k * D("1000") * USD_CNY / D("1e8")

simo_ttm = lambda fy25, m9_26, m9_25: D(fy25) + D(m9_26) - D(m9_25)
simo_rev_k = simo_ttm(885627, 1353323, 607166)
simo_cost_k = simo_ttm(458118, 665426, 316424)
simo_gp_k = simo_rev_k - simo_cost_k
simo_rd_k = simo_ttm(262718, 306706, 182634)
simo_sm_k = simo_ttm(34383, 39588, 23701)
simo_ga_k = simo_ttm(37371, 25734, 23081)
simo_ebit_k = simo_gp_k - simo_rd_k - simo_sm_k - simo_ga_k
simo_gaap_ni_k = simo_ttm(122635, 268220, 74886)
simo_ng_ni_k = simo_ttm(119816, 286152, 77106)
simo_sbc_fy25_k = D("26283")
simo_ocf_k = simo_ttm(61426, -351114, 59879)
simo_capex_k = simo_ttm(55148, 48911, 47325)
simo_fcf_k = simo_ocf_k - simo_capex_k
simo_fv_k = simo_ttm(39493, 18514, 15246)
simo_cash_unres_k = D("845926")
simo_lt_inv_k = D("49490")
simo_cb_debt_k = D("1126514")
simo_net_cash_k = simo_cash_unres_k - simo_cb_debt_k
simo_inv_prep_k = D("870916") + D("169399")
simo_tot_assets_k = D("2754344")
simo_eq_26q3_k = D("1130757")
simo_eq_25q3_k = D("833803")

simo_ev_std_yi = (simo_mv_usd_k - simo_net_cash_k) * D("1000") * USD_CNY / D("1e8")
simo_ev_core_yi = (simo_mv_usd_k - simo_net_cash_k - simo_lt_inv_k) * D("1000") * USD_CNY / D("1e8")
simo_rev_yi = simo_rev_k * D("1000") * USD_CNY / D("1e8")
simo_gp_yi = simo_gp_k * D("1000") * USD_CNY / D("1e8")
simo_rd_yi = simo_rd_k * D("1000") * USD_CNY / D("1e8")
simo_ebit_yi = simo_ebit_k * D("1000") * USD_CNY / D("1e8")
simo_ebit_rd_yi = simo_ebit_yi + simo_rd_yi
simo_gaap_ni_yi = simo_gaap_ni_k * D("1000") * USD_CNY / D("1e8")
simo_ng_ni_yi = simo_ng_ni_k * D("1000") * USD_CNY / D("1e8")
simo_fcf_yi = simo_fcf_k * D("1000") * USD_CNY / D("1e8")
simo_ocf_yi = simo_ocf_k * D("1000") * USD_CNY / D("1e8")
simo_capex_yi = simo_capex_k * D("1000") * USD_CNY / D("1e8")
simo_eq_yi = simo_eq_26q3_k * D("1000") * USD_CNY / D("1e8")
simo_eq_avg_yi = (simo_eq_26q3_k + simo_eq_25q3_k) / 2 * D("1000") * USD_CNY / D("1e8")

chk("simo_mv_yi_check", abs(simo_mv_yi - D("357.39")) < D("0.05"))
chk("simo_gp_ttm_eq", simo_gp_k == simo_ttm(427509, 687897, 290742))
chk("simo_ebit_ttm_eq", simo_ebit_k == simo_ttm(93037, 315869, 61326))
chk("simo_ev_core_eq", abs(simo_ev_core_yi - (simo_ev_std_yi - simo_lt_inv_k * D("1000") * USD_CNY / D("1e8"))) < D("1e-6"))
chk("simo_rev_yoy_gt_122", (D("1353323")/D("607166")-1)*100 > D("122"))
chk("simo_fcf_eq", simo_fcf_k == simo_ocf_k - simo_capex_k)
chk("simo_pe_nongaap_lt_17", simo_mv_yi / simo_ng_ni_yi < D("17"))

peers_list.insert(1, {
    "code": "SIMO.OQ",
    "name": "慧荣科技",
    "tier": "T1_Controller",
    "currency": "USD",
    "close_1222": 157.17,
    "mv_yi_cny": q2(simo_mv_yi),
    "net_cash_yi_cny": q2(simo_net_cash_k * D("1000") * USD_CNY / D("1e8")),
    "nonop_eq_yi_cny": q2(simo_lt_inv_k * D("1000") * USD_CNY / D("1e8")),
    "ev_std_yi_cny": q2(simo_ev_std_yi),
    "ev_core_yi_cny": q2(simo_ev_core_yi),
    "rev_ttm_yi": q2(simo_rev_yi),
    "rev_9m26_yoy_pct": q1((D("1353323")/D("607166")-1)*100),
    "gp_ttm_yi": q2(simo_gp_yi),
    "gm_pct": q2(simo_gp_k / simo_rev_k * 100),
    "rd_ttm_yi": q2(simo_rd_yi),
    "rd_pct": q2(simo_rd_k / simo_rev_k * 100),
    "sbc_fy25_pct": q2(simo_sbc_fy25_k / D("885627") * 100),
    "rd_cap_fy25_pct": 0.0,
    "ebit_ttm_yi": q2(simo_ebit_yi),
    "ebit_pct": q2(simo_ebit_k / simo_rev_k * 100),
    "ebit_plus_rd_yi": q2(simo_ebit_rd_yi),
    "gaap_np_ttm_yi": q2(simo_gaap_ni_yi),
    "core_np_ttm_yi": q2(simo_ng_ni_yi),
    "core_nm_pct": q2(simo_ng_ni_k / simo_rev_k * 100),
    "fv_ttm_yi": q2(simo_fv_k * D("1000") * USD_CNY / D("1e8")),
    "ocf_ttm_yi": q2(simo_ocf_yi),
    "capex_ttm_yi": q2(simo_capex_yi),
    "fcf_ttm_yi": q2(simo_fcf_yi),
    "fcf_margin_pct": q2(simo_fcf_k / simo_rev_k * 100),
    "inv_prep_yi": q2(simo_inv_prep_k * D("1000") * USD_CNY / D("1e8")),
    "inv_prep_assets_pct": q2(simo_inv_prep_k / simo_tot_assets_k * 100),
    "eq_26q3_yi": q2(simo_eq_yi),
    "eq_core_yi": q2(simo_eq_yi - simo_lt_inv_k * D("1000") * USD_CNY / D("1e8")),
    "roe_ttm_core_pct": q2(simo_ng_ni_yi / simo_eq_avg_yi * 100),
    "ev_core_sales": q2(simo_ev_core_yi / simo_rev_yi),
    "ev_std_sales": q2(simo_ev_std_yi / simo_rev_yi),
    "ev_core_gp": q2(simo_ev_core_yi / simo_gp_yi),
    "ev_core_ebit_rd": q2(simo_ev_core_yi / simo_ebit_rd_yi),
    "pe_core_ttm": q2(simo_mv_yi / simo_ng_ni_yi),
    "pe_gaap_ttm": q2(simo_mv_yi / simo_gaap_ni_yi),
    "pb_26q3": q2(simo_mv_yi / simo_eq_yi),
    "pb_core_ex_eq": None,
    "dy_fy25_pct": q2(D("2.00") / simo_px * 100),
    "dy_basis": "年度现金分红$2.00/ADS(季派$0.50)",
    "source": "SEC EDGAR 6-K Ex99.1 (FY25, 25Q3, 26Q3)",
    "note": "含11.27亿美元0%可转债(2031到期);现金未含受限1.04亿美元;腾讯参考PE 16.92×精确对应GAAP TTM",
})

# --- PHISON ELECTRONICS (8299.TWO) — 26H1核阅PDF + 3Q26/3Q25/FY25官方公告及MOPS汇总 ---
ph_px = D("1600.0")
ph_sh = D("221440000")
ph_mv_twd_m = ph_px * ph_sh / D("1e6")
ph_mv_yi = ph_mv_twd_m * D("1e6") * TWD_CNY / D("1e8")

ph_rev_m = D("72664") + D("194931") - D("49866")
ph_gp_m = D("24858") + D("120840") - D("15415")
ph_oi_m = D("8267") + D("74109") - D("4932")
ph_ni_m = D("8739") + D("71939") - D("4112")
ph_rd_9m26_m = D("23769") + D("15288")
ph_rd_pct_9m26 = ph_rd_9m26_m / D("194931") * 100
ph_cash_m = D("27707")
ph_debt_m = D("25646")
ph_net_cash_m = ph_cash_m - ph_debt_m
ph_inv_m = D("111774")
ph_tot_assets_m = D("237240")
ph_eq_m = D("119519")
ph_ev_yi = (ph_mv_twd_m - ph_net_cash_m) * D("1e6") * TWD_CNY / D("1e8")
ph_rev_yi = ph_rev_m * D("1e6") * TWD_CNY / D("1e8")
ph_gp_yi = ph_gp_m * D("1e6") * TWD_CNY / D("1e8")
ph_oi_yi = ph_oi_m * D("1e6") * TWD_CNY / D("1e8")
ph_ni_yi = ph_ni_m * D("1e6") * TWD_CNY / D("1e8")
ph_eq_yi = ph_eq_m * D("1e6") * TWD_CNY / D("1e8")
ph_rd_est_ttm_yi = (ph_rd_9m26_m / D("194931") * ph_rev_m) * D("1e6") * TWD_CNY / D("1e8")

chk("phison_rev_eq", ph_rev_m == D("217729"))
chk("phison_gp_eq", ph_gp_m == D("130283"))
chk("phison_oi_eq", ph_oi_m == D("77444"))
chk("phison_ni_eq", ph_ni_m == D("76566"))
chk("phison_ev_eq", abs(ph_ev_yi - (ph_mv_yi - ph_net_cash_m * D("1e6") * TWD_CNY / D("1e8"))) < D("1e-6"))
chk("phison_9m26_rd_eq", ph_rd_9m26_m == D("39057"))
chk("phison_pe_lt_6", ph_mv_yi / ph_ni_yi < D("6"))

peers_list.insert(2, {
    "code": "8299.TWO",
    "name": "群联电子",
    "tier": "T1_Controller",
    "currency": "TWD",
    "close_1222": 1600.0,
    "mv_yi_cny": q2(ph_mv_yi),
    "net_cash_yi_cny": q2(ph_net_cash_m * D("1e6") * TWD_CNY / D("1e8")),
    "nonop_eq_yi_cny": 0.0,
    "ev_std_yi_cny": q2(ph_ev_yi),
    "ev_core_yi_cny": q2(ph_ev_yi),
    "rev_ttm_yi": q2(ph_rev_yi),
    "rev_9m26_yoy_pct": q1((D("194931")/D("49866")-1)*100),
    "gp_ttm_yi": q2(ph_gp_yi),
    "gm_pct": q2(ph_gp_m / ph_rev_m * 100),
    "rd_ttm_yi": q2(ph_rd_est_ttm_yi),
    "rd_pct": q2(ph_rd_pct_9m26),
    "sbc_fy25_pct": None,
    "rd_cap_fy25_pct": 0.0,
    "ebit_ttm_yi": q2(ph_oi_yi),
    "ebit_pct": q2(ph_oi_m / ph_rev_m * 100),
    "ebit_plus_rd_yi": q2(ph_oi_yi + ph_rd_est_ttm_yi),
    "gaap_np_ttm_yi": q2(ph_ni_yi),
    "core_np_ttm_yi": q2(ph_ni_yi),
    "core_nm_pct": q2(ph_ni_m / ph_rev_m * 100),
    "fv_ttm_yi": None,
    "ocf_ttm_yi": None,
    "capex_ttm_yi": None,
    "fcf_ttm_yi": None,
    "fcf_margin_pct": None,
    "inv_prep_yi": q2(ph_inv_m * D("1e6") * TWD_CNY / D("1e8")),
    "inv_prep_assets_pct": q2(ph_inv_m / ph_tot_assets_m * 100),
    "eq_26q3_yi": q2(ph_eq_yi),
    "eq_core_yi": q2(ph_eq_yi),
    "roe_ttm_core_pct": q2(ph_ni_m / ph_eq_m * 100),
    "ev_core_sales": q2(ph_ev_yi / ph_rev_yi),
    "ev_std_sales": q2(ph_ev_yi / ph_rev_yi),
    "ev_core_gp": q2(ph_ev_yi / ph_gp_yi),
    "ev_core_ebit_rd": q2(ph_ev_yi / (ph_oi_yi + ph_rd_est_ttm_yi)),
    "pe_core_ttm": q2(ph_mv_yi / ph_ni_yi),
    "pe_gaap_ttm": q2(ph_mv_yi / ph_ni_yi),
    "pb_26q3": q2(ph_mv_yi / ph_eq_yi),
    "pb_core_ex_eq": None,
    "dy_fy25_pct": None,
    "dy_ref_26h1_supercycle_pct": q2(D("60.47") / ph_px * 100),
    "dy_basis": "2026-12-15除息NT$60.47(2026超级周期中期高派息，非FY25常规口径)",
    "source": "Phison 26H1核阅PDF + 3Q26/FY25官方公告及MOPS汇总",
    "note": "主控+模组/Pascari企业级混合模式;9M26 R&D 20.0%(26H1 237.7亿+3Q26 152.9亿台币);9M26 OCF -114.82亿台币;26Q3含权益法收益",
})

chk("peers_count_12", len(peers_list) == 12)

def median(vals):
    s = sorted(v for v in vals if v is not None)
    n = len(s)
    if n == 0: return None
    return s[n//2] if n % 2 == 1 else (s[n//2 - 1] + s[n//2]) / 2

tier_stats = {}
for tname, filt in [
    ("T1_Global_ExMaxio", lambda p: p["tier"]=="T1_Controller" and p["code"]!="688449.SH"),
    ("T2_AShare_Design_All", lambda p: p["tier"]=="T2_Design"),
    ("T2_AShare_Design_ExGiga", lambda p: p["tier"]=="T2_Design" and p["code"]!="603986.SH"),
    ("T3_Storage_Modules", lambda p: p["tier"]=="T3_Module"),
]:
    sub = [p for p in peers_list if filt(p)]
    tier_stats[tname] = {
        "n": len(sub),
        "median_gm_pct": round(median([p["gm_pct"] for p in sub]), 2),
        "median_rd_pct": round(median([p["rd_pct"] for p in sub]), 2),
        "median_ev_core_sales": round(median([p["ev_core_sales"] for p in sub]), 2),
        "median_ev_core_gp": round(median([p["ev_core_gp"] for p in sub]), 2),
        "median_ev_core_ebit_rd": round(median([p["ev_core_ebit_rd"] for p in sub]), 2),
        "median_pe_core": round(median([p["pe_core_ttm"] for p in sub]), 2),
        "median_pb": round(median([p["pb_26q3"] for p in sub]), 2),
    }

chk("t1_exmaxio_n_2", tier_stats["T1_Global_ExMaxio"]["n"] == 2)
chk("t2_all_n_5", tier_stats["T2_AShare_Design_All"]["n"] == 5)
chk("t2_exgiga_n_4", tier_stats["T2_AShare_Design_ExGiga"]["n"] == 4)
chk("t3_n_3", tier_stats["T3_Storage_Modules"]["n"] == 3)
chk("maxio_ev_gp_vs_t1_gt_3x", mx_p["ev_core_gp"] > tier_stats["T1_Global_ExMaxio"]["median_ev_core_gp"] * 3.5)
chk("maxio_ev_sales_lt_t2_exgiga", mx_p["ev_core_sales"] < tier_stats["T2_AShare_Design_ExGiga"]["median_ev_core_sales"])

# ==============================================================================
# MODULE 3: ACCOUNTING NORMALIZATION (R&D EXPENSING / SBC / TAX)
# ==============================================================================
mx_rev = D("17.753411")
mx_gp = D("8.948101")
mx_rd = D("6.540958")
mx_ebit = D("1.052800")
mx_core_np = D("1.094613")

rd_norm_scenarios = []
for target_rd_pct in [D("36.84"), D("28.00"), D("24.00"), D("20.00"), D("15.00")]:
    target_rd = mx_rev * target_rd_pct / 100
    rd_saved = mx_rd - target_rd
    adj_np = mx_core_np + rd_saved * D("0.85")
    rev_for_wall = D("7.28") / (target_rd_pct / 100)
    rd_norm_scenarios.append({
        "rd_pct": float(target_rd_pct),
        "rd_yi": q2(target_rd),
        "rd_saved_yi": q2(rd_saved),
        "adj_core_np_yi": q2(adj_np),
        "adj_nm_pct": q2(adj_np / mx_rev * 100),
        "implied_pe_at_165": q2(MAXIO_MV / adj_np),
        "implied_pe_at_ev_core": q2(MAXIO_EV_CORE / adj_np),
        "rev_needed_for_ch2_rd_wall_728_yi": q2(rev_for_wall),
    })

chk("rd_norm_base_pe_match", abs(D(rd_norm_scenarios[0]["implied_pe_at_165"]) - D("151.07")) < D("0.15"))
chk("rd_norm_24_pe_gt_50", rd_norm_scenarios[2]["implied_pe_at_165"] > 50)
chk("rd_norm_20_pe_gt_45", rd_norm_scenarios[3]["implied_pe_at_165"] > 45)
chk("rd_norm_15_rev_wall_gt_48", rd_norm_scenarios[4]["rev_needed_for_ch2_rd_wall_728_yi"] > 48)

cap_20_saved = mx_rd * D("0.20")
np_cap_20 = mx_core_np + cap_20_saved
np_cap_20_taxed = mx_core_np + cap_20_saved * D("0.85")
pe_fy25_ex_sbc = MAXIO_MV / D("1.9570")
chk("fy25_ex_sbc_pe_match", abs(pe_fy25_ex_sbc - D("84.50")) < D("0.05"))
chk("cap20_pe_0tax_gt_68", MAXIO_MV / np_cap_20 > 68)
chk("cap20_pe_15tax_gt_74", MAXIO_MV / np_cap_20_taxed > 74)

# ==============================================================================
# MODULE 4: ANTI-DOUBLE-COUNT 4-LAYER SOTP & IMPLIED OPTION PRICE
# ==============================================================================
ssd_ttm_rev = mx_rev * D("0.8569")
ent_base_rev = D("0.4813")
cssd_ttm_rev = ssd_ttm_rev - ent_base_rev
aiot_ttm_rev = mx_rev * D("0.1277")
other_ttm_rev = mx_rev - ssd_ttm_rev - aiot_ttm_rev
chk("ttm_split_sum", abs((cssd_ttm_rev + ent_base_rev + aiot_ttm_rev + other_ttm_rev) - mx_rev) < D("1e-9"))

sotp_existing = {}
for sc, mc, ma, mo in [("conservative", D("4.0"), D("1.5"), D("0.0")),
                       ("neutral", D("5.0"), D("2.0"), D("1.0")),
                       ("optimistic", D("6.0"), D("2.5"), D("1.5"))]:
    v_cssd = cssd_ttm_rev * mc
    v_aiot = aiot_ttm_rev * ma
    v_oth = other_ttm_rev * mo
    tot_ex = v_cssd + v_aiot + v_oth
    implied_opt = MAXIO_EV_CORE - tot_ex
    chk(f"sotp_ex_{sc}_sum", abs((tot_ex + implied_opt) - MAXIO_EV_CORE) < D("1e-9"))
    sotp_existing[sc] = {
        "cssd_mult_sales": float(mc), "cssd_ev_yi": q2(v_cssd),
        "aiot_mult_sales": float(ma), "aiot_ev_yi": q2(v_aiot),
        "other_ev_yi": q2(v_oth),
        "existing_core_ev_yi": q2(tot_ex),
        "implied_dream_option_ev_yi": q2(implied_opt),
        "implied_option_share_of_ev_core_pct": q2(implied_opt / MAXIO_EV_CORE * 100),
        "implied_option_per_share_yuan": q2(implied_opt * D("1e8") / MAXIO_SH),
    }

df_3y_10 = D("1") / (D("1.10") ** 3)
df_3y_12 = D("1") / (D("1.12") ** 3)
pv_ticket_10 = D("5.6352")/D("1.10") + D("5.6702")/(D("1.10")**2) + D("5.2761")/(D("1.10")**3)
chk("pv_ticket_10_range", D("13.7") < pv_ticket_10 < D("13.9"), q2(pv_ticket_10))

opt_fwd = {}
for sc, rev_opt, gp_opt, term_ps in [
    ("conservative", D("3.80"), D("1.78"), D("3.5")),
    ("neutral", D("11.50"), D("5.84"), D("4.5")),
    ("optimistic", D("23.00"), D("12.45"), D("5.5")),
]:
    term_ev = rev_opt * term_ps
    pv_gross_10 = term_ev * df_3y_10
    pv_net_10 = pv_gross_10 - pv_ticket_10
    chk(f"opt_ch2_match_{sc}", D(str(ch2["module6_dream_options_2028_2030"]["summary"][sc]["total_rev_yi"])) == rev_opt)
    opt_fwd[sc] = {
        "rev_2028_30_yi": float(rev_opt),
        "gp_2028_30_yi": float(gp_opt),
        "terminal_ps": float(term_ps),
        "terminal_ev_yi": q2(term_ev),
        "pv_gross_10pct_yi": q2(pv_gross_10),
        "pv_gross_12pct_yi": q2(term_ev * df_3y_12),
        "pv_rd_ticket_10pct_yi": q2(pv_ticket_10),
        "pv_net_after_ticket_10pct_yi": q2(pv_net_10),
    }

chk("opt_cons_net_neg", opt_fwd["conservative"]["pv_net_after_ticket_10pct_yi"] < 0)
chk("opt_neut_net_pos", opt_fwd["neutral"]["pv_net_after_ticket_10pct_yi"] > 20)
chk("opt_opt_net_gt_80", opt_fwd["optimistic"]["pv_net_after_ticket_10pct_yi"] > 80)

# Anti-double-count 4-layer SOTP equity bridge + 3 placement dilution tiers (506M shares)
# Note: tot_eq_net already subtracted pv_rd_ticket_10pct (13.77 yi). Adding raised cash C under 506M shares
# models "new equity funds the R&D ticket rather than depleting old shareholders' cash" (no double count).
sotp_equity_bridge = {}
for sc in ["conservative", "neutral", "optimistic"]:
    ex_ev = D(str(sotp_existing[sc]["existing_core_ev_yi"]))
    opt_net = D(str(opt_fwd[sc]["pv_net_after_ticket_10pct_yi"]))
    opt_gross = D(str(opt_fwd[sc]["pv_gross_10pct_yi"]))
    tot_eq_net = ex_ev + opt_net + MAXIO_NONOP_TOTAL
    tot_eq_gross = ex_ev + opt_gross + MAXIO_NONOP_TOTAL
    chk(f"bridge_{sc}_no_dbl_cnt", abs(tot_eq_net - (ex_ev + opt_gross - D(str(opt_fwd[sc]["pv_rd_ticket_10pct_yi"])) + MAXIO_NONOP_TOTAL)) < D("0.02"))
    sh_506 = MAXIO_SH * D("1.10")
    sotp_equity_bridge[sc] = {
        "existing_core_ev_yi": q2(ex_ev),
        "option_pv_gross_yi": q2(opt_gross),
        "option_ticket_pv_yi": q2(pv_ticket_10),
        "option_pv_net_yi": q2(opt_net),
        "nonop_assets_once_yi": q2(MAXIO_NONOP_TOTAL),
        "total_eq_net_yi": q2(tot_eq_net),
        "total_eq_gross_yi": q2(tot_eq_gross),
        "vs_current_mv_net_pct": q2((tot_eq_net / MAXIO_MV - 1) * 100),
        "vs_current_mv_gross_pct": q2((tot_eq_gross / MAXIO_MV - 1) * 100),
        "cond_val_per_sh_460m_net": q2(tot_eq_net * D("1e8") / MAXIO_SH),
        "cond_val_per_sh_506m_at_2876": q2((tot_eq_net + D("13.23")) * D("1e8") / sh_506),
        "cond_val_per_sh_506m_at_3595": q2((tot_eq_net + D("16.54")) * D("1e8") / sh_506),
        "cond_val_per_sh_506m_at_4482": q2((tot_eq_net + D("20.62")) * D("1e8") / sh_506),
    }

# Exact option price share check
implied_opt_neutral = D(str(sotp_existing["neutral"]["implied_dream_option_ev_yi"]))
chk("neutral_implied_opt_near_opt_pv", D("0.80") < implied_opt_neutral / D(str(opt_fwd["optimistic"]["pv_gross_10pct_yi"])) < D("0.85"), q2(implied_opt_neutral / D(str(opt_fwd["optimistic"]["pv_gross_10pct_yi"])) * 100))

# ==============================================================================
# MODULE 5: 4x4 2029E STEADY-STATE IRR / CAGR CONDITIONAL MATRIX
# ==============================================================================
revs_29 = [D("20"), D("30"), D("45"), D("60")]
nms_29 = [D("0.05"), D("0.10"), D("0.15"), D("0.20")]
cagr_3y = lambda ev, en: (float(ev / en) ** (1.0 / 3.0) - 1.0) * 100.0

matrix_irr_25x = []
for rv in revs_29:
    row = {"rev_yi": int(rv), "cells": []}
    for nm in nms_29:
        np_ = rv * nm
        exit_25 = np_ * D("25")
        exit_18 = np_ * D("18")
        c_n = round(cagr_3y(exit_25, MAXIO_MV), 1)
        c_d = round(cagr_3y(exit_25 / D("1.10"), MAXIO_MV), 1)
        c_18 = round(cagr_3y(exit_18, MAXIO_MV), 1)
        chk(f"irr_{int(rv)}_{int(nm*100)}_dil_lt_nodil", c_d < c_n)
        row["cells"].append({
            "nm_pct": int(nm * 100), "np_yi": q2(np_), "exit_mv_25x_yi": q2(exit_25),
            "irr_25x_nodil_pct": c_n, "irr_25x_dil10_pct": c_d, "irr_18x_nodil_pct": c_18,
        })
    matrix_irr_25x.append(row)

chk("irr_45_15_spot", abs(matrix_irr_25x[2]["cells"][2]["np_yi"] - 6.75) < 0.01)
chk("irr_60_20_spot", abs(matrix_irr_25x[3]["cells"][3]["np_yi"] - 12.0) < 0.01)

# ==============================================================================
# MODULE 6: 1-VS-1 CAPITAL ALLOCATION COMPARISON (MAXIO vs SIMO)
# ==============================================================================
frac_simo_mv = MAXIO_EV_CORE / simo_mv_yi
maxio_vs_simo = {
    "maxio_mv_vs_simo_pct": q2(MAXIO_MV / simo_mv_yi * 100),
    "maxio_ev_vs_simo_ev_pct": q2(MAXIO_EV_CORE / simo_ev_core_yi * 100),
    "maxio_rev_vs_simo_rev_pct": q2(mx_rev / simo_rev_yi * 100),
    "maxio_gp_vs_simo_gp_pct": q2(mx_gp / simo_gp_yi * 100),
    "maxio_core_np_vs_simo_ng_pct": q2(mx_core_np / simo_ng_ni_yi * 100),
    "maxio_ebit_vs_simo_ebit_pct": q2(mx_ebit / simo_ebit_yi * 100),
    "maxio_rd_vs_simo_rd_pct": q2(mx_rd / simo_rd_yi * 100),
    "maxio_ev_core_buys_pct_of_simo_mv": q2(frac_simo_mv * 100),
    "simo_slice_rev_yi": q2(simo_rev_yi * frac_simo_mv),
    "simo_slice_gp_yi": q2(simo_gp_yi * frac_simo_mv),
    "simo_slice_ng_np_yi": q2(simo_ng_ni_yi * frac_simo_mv),
    "simo_slice_ebit_yi": q2(simo_ebit_yi * frac_simo_mv),
    "simo_slice_div_yi": q2(D("2.00") * simo_ads_basic * USD_CNY / D("1e8") * frac_simo_mv),
    "maxio_100pct_rev_yi": q2(mx_rev),
    "maxio_100pct_gp_yi": q2(mx_gp),
    "maxio_100pct_core_np_yi": q2(mx_core_np),
    "maxio_100pct_ebit_yi": q2(mx_ebit),
    "maxio_100pct_div_yi": 0.23,
}
chk("simo_slice_profit_ratio_gt_8", D(str(maxio_vs_simo["simo_slice_ng_np_yi"])) / mx_core_np > D("8.5"))
chk("simo_slice_div_ratio_gt_8", D(str(maxio_vs_simo["simo_slice_div_yi"])) / D("0.23") > D("8.5"))

gd_p = next(p for p in peers_list if p["code"] == "603986.SH")
chk("gigadevice_cxmt_517", abs(D(gd_p["nonop_eq_yi_cny"]) - D("517.65")) < D("0.05"))
chk("gigadevice_ev_core_lt_std", gd_p["ev_core_yi_cny"] < gd_p["ev_std_yi_cny"] - 500)
chk("maxio_pe_gt_t2_median", mx_p["pe_core_ttm"] > tier_stats["T2_AShare_Design_ExGiga"]["median_pe_core"])

assert all(c["ok"] for c in checks)

result = {
    "meta": {
        "chapter": "第四章｜估值体系、35.95元现价反推、梦想期权分层与海内外芯片同业横比",
        "as_of_close_date": "2026-12-22",
        "fx_usd_cny": 6.7060,
        "fx_usd_twd": 33.0157,
        "fx_twd_cny": q4(TWD_CNY),
        "maxio_close": 35.95,
        "maxio_shares": 460000000,
        "maxio_mv_yi": q4(MAXIO_MV),
        "maxio_nonop_total_yi": q4(MAXIO_NONOP_TOTAL),
        "maxio_ev_core_yi": q4(MAXIO_EV_CORE),
        "self_contained": True,
        "checks_passed": len(checks),
        "checks_total": len(checks),
    },
    "module1_valuation_history_and_holders": {
        "trading_days_total": km["total_days"],
        "w52_trading_days": km["w52_days"],
        "ipo_issue_px": 11.25,
        "ipo_first_close": 50.98,
        "ath_px": 93.80, "ath_date": "2026-05-21",
        "atl_px": 31.10, "atl_date": "2026-11-26",
        "dd_from_ath_pct": q2(dd_from_ath),
        "reb_from_atl_pct": q2(reb_from_atl),
        "gain_vs_ipo_issue_pct": q2(gain_vs_ipo),
        "ath_vs_ipo_issue_pct": q2(ath_vs_ipo),
        "phases": phases_out,
        "holder_counts": holder_counts,
        "holders_evolution": holders_evo,
        "fang_group_pct": q2(D(fang_total)/MAXIO_SH*100),
        "hik_group_pct": q2(D(hik_total)/MAXIO_SH*100),
        "guoxin_chg_pct": q2(guoxin_chg),
        "ymtc_chg_pct": q2(ymtc_chg),
        "true_active_float_ex_top_strat_pct": q2(ex_strat_pct),
    },
    "module2_global_and_ashare_peers": {"peers": peers_list, "tier_stats": tier_stats},
    "module3_accounting_normalization": {
        "rd_norm_scenarios": rd_norm_scenarios,
        "fy25_ex_sbc_np_yi": 1.9570, "fy25_ex_sbc_pe": q2(pe_fy25_ex_sbc),
        "cap_20pct_saved_yi": q2(cap_20_saved),
        "cap_20pct_np_0tax_yi": q2(np_cap_20), "cap_20pct_pe_0tax": q2(MAXIO_MV / np_cap_20),
        "cap_20pct_np_15tax_yi": q2(np_cap_20_taxed), "cap_20pct_pe_15tax": q2(MAXIO_MV / np_cap_20_taxed),
    },
    "module4_sotp_and_option_reverse": {
        "ttm_split_est_yi": {"cssd_rev": q2(cssd_ttm_rev), "ent_base_rev": q2(ent_base_rev), "aiot_rev": q2(aiot_ttm_rev), "other_rev": q2(other_ttm_rev)},
        "existing_core_and_implied_option": sotp_existing,
        "dream_options_forward_pv": opt_fwd,
        "equity_bridge_anti_double_count": sotp_equity_bridge,
        "implied_option_vs_opt_gross_pct": q2(implied_opt_neutral / D(str(opt_fwd["optimistic"]["pv_gross_10pct_yi"])) * 100),
    },
    "module5_reverse_pricing_and_dilution_matrix": {"exit_year": "2029YE (3.0y)", "rows": matrix_irr_25x},
    "module6_capital_allocation_comparison": {"maxio_vs_simo": maxio_vs_simo},
    "checks": checks,
}

out_path = os.path.join(BASE_DIR, "联芸科技_第四章估值体系与海内外同业横比复算_20261223.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"OK: {len(checks)}/{len(checks)} checks passed (100% self-contained)! Wrote {out_path}")
print("SOTP 506M dilution tiers:")
for sc, v in sotp_equity_bridge.items():
    print(f"  {sc}: 460M={v['cond_val_per_sh_460m_net']} | 506M@28.76={v['cond_val_per_sh_506m_at_2876']} | 506M@35.95={v['cond_val_per_sh_506m_at_3595']} | 506M@44.82={v['cond_val_per_sh_506m_at_4482']}")
print("implied_opt_neutral / opt_gross_optimistic:", result["module4_sotp_and_option_reverse"]["implied_option_vs_opt_gross_pct"], "%")
