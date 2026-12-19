#!/usr/bin/env python3
"""
奈雪的茶（02150.HK）非港股通轻量投研立项阶段 28 位 Decimal 零残差复算脚本。
基准截面：2026-12-18 全日收盘（0.715 港元/股；SAFE 港元中间价 0.85591；美元中间价 6.7060）。
核心隔离红线：
1. 双股本与库存股隔离（法定总股本 1,707,588,147 股 vs 剔除 80,420,000 库存股后 1,627,168,147 股）；
2. 分层现金与非现金排雷（严禁将 2.999 亿非流动可收回增值税、2.266 亿联营权益或 0.039 亿 L3 非上市股权混充现金）；
3. 外币敞口警示（26H1 19.80 亿定期存款 100% 美元计值，零外币对冲，26H1 OCI 汇兑亏损 -6,797.7 万元）；
4. IFRS 16 租赁付款穿透后的 True FCFE（扣除资本开支及融资项租赁负债本息付款）；
5. 两组条件敏感度矩阵（不设目标价、不赋主观概率）。
"""

import hashlib
import json
from decimal import Decimal, getcontext
from pathlib import Path
import pymupdf

getcontext().prec = 28

D = Decimal
K = D("1000")
YI = D("100000000")
WAN = D("10000")

RAW_DIR = Path(__file__).resolve().parent

assertions = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0.01")):
    diff = abs(lhs - rhs)
    ok = diff <= tol
    assertions.append({
        "name": name,
        "lhs": str(lhs),
        "rhs": str(rhs),
        "diff": str(diff),
        "tol": str(tol),
        "passed": ok,
    })
    assert ok, f"ASSERTION FAILED [{name}]: lhs={lhs} rhs={rhs} diff={diff} > tol={tol}"


def check_true(name: str, cond: bool, detail: str = ""):
    assertions.append({
        "name": name,
        "detail": detail,
        "passed": bool(cond),
    })
    assert cond, f"ASSERTION FAILED [{name}]: {detail}"


# =====================================================================
# 0. 20 份官方 HKEXnews PDF 元数据与 SHA-256 校验（单份均 < 5 MiB）
# =====================================================================
PDF_LIST = [
    ("20240429_2023年年度报告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0429/2024042902427_c.pdf"),
    ("20240426_持续关连交易_邦壹夏公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0426/2024042603936_c.pdf"),
    ("20240502_补充公告_与邦壹夏进行的持续关连交易.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0502/2024050202475_c.pdf"),
    ("20241018_2024年第三季度运营情况.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/1018/2024101800987_c.pdf"),
    ("20241112_自愿公告_业务运营情况更新.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/1112/2024111200363_c.pdf"),
    ("20250226_执行董事及首席运营官辞任.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0226/2025022600008_c.pdf"),
    ("20250307_盈利预警.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0307/2025030700675_c.pdf"),
    ("20250314_非执行董事辞任.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0314/2025031401342_c.pdf"),
    ("20250401_非执行董事辞任.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0401/2025040103163_c.pdf"),
    ("20250429_2024年年度报告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0429/2025042901442_c.pdf"),
    ("20250801_独立非执行董事及审核委员会主席变动.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0801/2025080100002_c.pdf"),
    ("20250827_2025年中期业绩公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0827/2025082701396_c.pdf"),
    ("20250929_2025年中期报告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0929/2025092900669_c.pdf"),
    ("20260326_2025年全年业绩公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0326/2026032601585_c.pdf"),
    ("20260429_2025年年度报告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0429/2026042903442_c.pdf"),
    ("20260624_AGM投票表决结果及采纳经修订章程细则.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0624/2026062401329_c.pdf"),
    ("20260826_2026年中期业绩公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0826/2026082601352_c.pdf"),
    ("20260929_2026年中期报告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0929/2026092900154_c.pdf"),
    ("20261203_2026年11月证券变动月报表.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1203/2026120300647_c.pdf"),
    ("20261210_翌日披露报表_最新回购.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1210/2026121001066_c.pdf"),
]

pdf_meta = []
for fname, url in PDF_LIST:
    p = RAW_DIR / fname
    check_true(f"PDF exists: {fname}", p.exists(), fname)
    raw = p.read_bytes()
    check_true(f"PDF < 5 MiB: {fname}", len(raw) < 5 * 1024 * 1024, f"{len(raw)} bytes")
    doc = pymupdf.open(p)
    pages = len(doc)
    chars = sum(len(pg.get_text()) for pg in doc)
    doc.close()
    pdf_meta.append({
        "file": fname,
        "url": url,
        "bytes": len(raw),
        "mib": str((D(len(raw)) / D(1048576)).quantize(D("0.01"))),
        "pages": pages,
        "chars": chars,
        "sha256": hashlib.sha256(raw).hexdigest(),
    })

# =====================================================================
# 1. 行情、汇率与双股本 / 库存股隔离锚（2026-12-18）
# =====================================================================
close_hkd = D("0.715")
prev_close_hkd = D("0.730")
fx_hkd_cny = D("0.85591")  # SAFE 2026-12-18: 100 HKD = 85.591 CNY
fx_usd_cny = D("6.7060")   # SAFE 2026-12-18: 100 USD = 670.60 CNY
close_cny = (close_hkd * fx_hkd_cny).quantize(D("0.0001"))

vol_20261218 = D("239000")
amt_20261218_hkd = D("171255")

high_52w_unadj = D("1.210")  # 2026-01-20
low_52w_unadj = D("0.580")   # 2026-06-26
drawdown_from_high_pct = ((close_hkd / high_52w_unadj - D("1")) * D("100")).quantize(D("0.01"))
rebound_from_low_pct = ((close_hkd / low_52w_unadj - D("1")) * D("100")).quantize(D("0.01"))

total_issued_shares = D("1707588147")   # NDDR 2026-12-10
treasury_shares_20261210 = D("80420000")
ex_treasury_shares = D("1627168147")
check("total_issued - treasury == ex_treasury", total_issued_shares - treasury_shares_20261210, ex_treasury_shares, D("0"))

treasury_shares_20260630 = D("11586000")
treasury_shares_20261031 = D("64134500")
treasury_shares_20261130 = D("77069000")
treasury_add_since_26h1 = treasury_shares_20261210 - treasury_shares_20260630
check("treasury add since 26H1", treasury_add_since_26h1, D("68834000"), D("0"))
check("Nov treasury add", treasury_shares_20261130 - treasury_shares_20261031, D("12934500"), D("0"))
check("Dec 1-10 treasury add", treasury_shares_20261210 - treasury_shares_20261130, D("3351000"), D("0"))

treasury_pct = (treasury_shares_20261210 / total_issued_shares * D("100")).quantize(D("0.01"))

# AGM 2026-06-24 10% 回购授权使用率
agm_mandate_shares = D("169843964")
agm_repurchased_shares = D("71271500")
agm_mandate_used_pct = (agm_repurchased_shares / agm_mandate_shares * D("100")).quantize(D("0.01"))
agm_ex_treasury_at_date = (agm_repurchased_shares / D("0.041963")).quantize(D("1"))
agm_pct_check = (agm_repurchased_shares / D("1698439647") * D("100")).quantize(D("0.0001"))
check("AGM mandate rep pct check", agm_pct_check, D("4.1963"), D("0.0002"))

# 实控人与雇员信托持股（26IR p.30-32）
linxin_group_shares = D("977344414")
zhao_peng_options = D("441562")  # 220,781 * 2
zhao_peng_deemed_total = D("1007281120")
crystal_tide_shares = zhao_peng_deemed_total - linxin_group_shares - zhao_peng_options
check("crystal_tide > 0", crystal_tide_shares, D("29495144"), D("0"))

controlling_voting_shares = linxin_group_shares + crystal_tide_shares  # 不含未行权期权
linxin_pct_total = (linxin_group_shares / total_issued_shares * D("100")).quantize(D("0.01"))
linxin_pct_ex_tr = (linxin_group_shares / ex_treasury_shares * D("100")).quantize(D("0.01"))
ctrl_voting_pct_ex_tr = (controlling_voting_shares / ex_treasury_shares * D("100")).quantize(D("0.01"))
public_float_est_pct_ex_tr = (D("100") - ctrl_voting_pct_ex_tr).quantize(D("0.01"))
min_public_float_threshold = D("24.86")  # 2026-11 月报表披露

mcap_full_hkd_yi = (total_issued_shares * close_hkd / YI).quantize(D("0.0001"))
mcap_full_cny_yi = (total_issued_shares * close_hkd * fx_hkd_cny / YI).quantize(D("0.0001"))
mcap_ex_tr_hkd_yi = (ex_treasury_shares * close_hkd / YI).quantize(D("0.0001"))
mcap_ex_tr_cny_yi = (ex_treasury_shares * close_hkd * fx_hkd_cny / YI).quantize(D("0.0001"))

# 校验腾讯行情接口市值 = ex_treasury_shares * close_hkd
check("Tencent mcap == ex_treasury mcap HKD yi", mcap_ex_tr_hkd_yi, D("11.6343"), D("0.001"))

# =====================================================================
# 2. FY23–26H1 & TTM 损益表与分部/分产品勾稽（单位：人民币千元）
# =====================================================================
pnl = {
    "FY23": {
        "revenue": D("5164056"),
        "other_income": D("186490"),
        "interest_income_total": D("132280"),  # 14,223 + 112,063 + 5,994
        "interest_term_deposits": D("112063"),
        "cost_materials": D("-1699442"),
        "staff_costs": D("-1403868"),
        "dep_rou": D("-411588"),
        "other_rentals": D("-306258"),
        "dep_other": D("-304439"),
        "advertising": D("-165804"),
        "delivery_fees": D("-392638"),
        "utilities": D("-143899"),
        "logistics": D("-140833"),
        "other_expenses": D("-261301"),
        "other_net_losses": D("-45912"),
        "finance_costs": D("-65873"),
        "share_associates": D("-38722"),
        "fv_fvtpl": D("36141"),
        "pbt": D("6110"),
        "tax": D("5056"),
        "net_profit": D("11166"),
        "net_profit_attr": D("13224"),
        "adj_net_profit": D("20912"),
        "oci_fx": D("30276"),  # 29,645 + 631
        "total_ci": D("41442"),
    },
    "FY24": {
        "revenue": D("4921201"),
        "other_income": D("157749"),
        "interest_income_total": D("121513"),  # 3,724 + 113,923 + 3,866
        "interest_term_deposits": D("113923"),
        "cost_materials": D("-1809010"),
        "staff_costs": D("-1434604"),
        "dep_rou": D("-413223"),
        "other_rentals": D("-274751"),
        "dep_other": D("-335503"),
        "advertising": D("-246017"),
        "delivery_fees": D("-345616"),
        "utilities": D("-154027"),
        "logistics": D("-152597"),
        "other_expenses": D("-496256"),
        "other_net_losses": D("-90370"),
        "finance_costs": D("-68863"),
        "share_associates": D("-123585"),
        "fv_fvtpl": D("-4289"),
        "pbt": D("-869761"),
        "tax": D("-56494"),
        "net_profit": D("-926255"),
        "net_profit_attr": D("-917287"),
        "adj_net_profit": D("-918687"),
        "oci_fx": D("33046"),  # 31,941 + 1,105
        "total_ci": D("-893209"),
        "impairment_ppe": D("106105"),
        "impairment_assoc": D("155437"),
    },
    "FY25": {
        "revenue": D("4331223"),
        "other_income": D("145358"),
        "interest_income_total": D("109108"),  # 11,745 + 92,997 + 4,366
        "interest_term_deposits": D("92997"),
        "cost_materials": D("-1470479"),
        "staff_costs": D("-1221590"),
        "dep_rou": D("-273478"),
        "other_rentals": D("-247163"),
        "dep_other": D("-268677"),
        "advertising": D("-198312"),
        "delivery_fees": D("-461711"),
        "utilities": D("-121767"),
        "logistics": D("-117773"),
        "other_expenses": D("-247784"),
        "other_net_losses": D("-43664"),
        "finance_costs": D("-40344"),
        "share_associates": D("-6854"),
        "fv_fvtpl": D("-4978"),
        "pbt": D("-247993"),
        "tax": D("4530"),
        "net_profit": D("-243463"),
        "net_profit_attr": D("-239082"),
        "adj_net_profit": D("-240510"),
        "oci_fx": D("-48962"),  # -49,295 + 333
        "total_ci": D("-292425"),
        "impairment_ppe": D("42970"),
        "impairment_assoc": D("18779"),
    },
    "25H1": {
        "revenue": D("2177632"),
        "other_income": D("89872"),
        "interest_income_total": D("56153"),
        "cost_materials": D("-743628"),
        "staff_costs": D("-648811"),
        "dep_rou": D("-145560"),
        "other_rentals": D("-112771"),
        "dep_other": D("-145204"),
        "advertising": D("-93969"),
        "delivery_fees": D("-200666"),
        "utilities": D("-58539"),
        "logistics": D("-58614"),
        "other_expenses": D("-116067"),
        "other_net_losses": D("-21854"),
        "finance_costs": D("-25768"),
        "share_associates": D("-8402"),
        "fv_fvtpl": D("0"),
        "pbt": D("-112349"),
        "tax": D("-6938"),
        "net_profit": D("-119287"),
        "net_profit_attr": D("-117077"),
        "adj_net_profit": D("-117876"),
        "oci_fx": D("-9867"),
        "total_ci": D("-129154"),
    },
    "26H1": {
        "revenue": D("1892498"),
        "other_income": D("45523"),
        "interest_income_total": D("44051"),
        "cost_materials": D("-637888"),
        "staff_costs": D("-541858"),
        "dep_rou": D("-116638"),
        "other_rentals": D("-98380"),
        "dep_other": D("-112179"),
        "advertising": D("-99780"),
        "delivery_fees": D("-196930"),
        "utilities": D("-50324"),
        "logistics": D("-57552"),
        "other_expenses": D("-93409"),
        "other_net_losses": D("-6448"),
        "finance_costs": D("-13856"),
        "share_associates": D("-6307"),
        "fv_fvtpl": D("41"),
        "pbt": D("-93487"),
        "tax": D("-4092"),
        "net_profit": D("-97579"),
        "net_profit_attr": D("-97493"),
        "adj_net_profit": D("-96709"),
        "oci_fx": D("-67977"),  # -69,807 + 1,830
        "total_ci": D("-165556"),
        "impairment_ppe": D("8634"),
    },
}

sum_keys = [
    "revenue", "other_income", "cost_materials", "staff_costs", "dep_rou",
    "other_rentals", "dep_other", "advertising", "delivery_fees", "utilities",
    "logistics", "other_expenses", "other_net_losses", "finance_costs",
    "share_associates", "fv_fvtpl",
]
for period, row in pnl.items():
    pbt_calc = sum(row[k] for k in sum_keys)
    check(f"{period} PBT exact sum", pbt_calc, row["pbt"], D("0"))
    check(f"{period} Net profit = PBT + tax", row["pbt"] + row["tax"], row["net_profit"], D("0"))
    check(f"{period} Total CI = NP + OCI", row["net_profit"] + row["oci_fx"], row["total_ci"], D("0"))

# FY23/FY24/FY25 Note 5 interest income check
check("FY23 interest sum", D("14223") + D("112063") + D("5994"), pnl["FY23"]["interest_income_total"], D("0"))
check("FY24 interest sum", D("3724") + D("113923") + D("3866"), pnl["FY24"]["interest_income_total"], D("0"))
check("FY25 interest sum", D("11745") + D("92997") + D("4366"), pnl["FY25"]["interest_income_total"], D("0"))

# TTM（FY25 - 25H1 + 26H1）vs Note 4 official TTM revenue 4,047,530
ttm_rev_calc = pnl["FY25"]["revenue"] - pnl["25H1"]["revenue"] + pnl["26H1"]["revenue"]
ttm_rev_note4 = D("4047530")
ttm_rev_diff = ttm_rev_note4 - ttm_rev_calc  # +1,441 kRMB (0.036% minor reclass/rounding)
check_true("TTM rev diff < 0.05%", abs(ttm_rev_diff) / ttm_rev_note4 < D("0.0005"), f"diff={ttm_rev_diff} kRMB")

ttm_np_attr = pnl["FY25"]["net_profit_attr"] - pnl["25H1"]["net_profit_attr"] + pnl["26H1"]["net_profit_attr"]
ttm_adj_np = pnl["FY25"]["adj_net_profit"] - pnl["25H1"]["adj_net_profit"] + pnl["26H1"]["adj_net_profit"]
ttm_delivery = -(pnl["FY25"]["delivery_fees"] - pnl["25H1"]["delivery_fees"] + pnl["26H1"]["delivery_fees"])
ttm_interest = pnl["FY25"]["interest_income_total"] - pnl["25H1"]["interest_income_total"] + pnl["26H1"]["interest_income_total"]
ttm_oci_fx = pnl["FY25"]["oci_fx"] - pnl["25H1"]["oci_fx"] + pnl["26H1"]["oci_fx"]

# 26H1 OCI 汇兑亏损 vs 利息收入倍数
fx_to_int_26h1 = (abs(pnl["26H1"]["oci_fx"]) / pnl["26H1"]["interest_income_total"]).quantize(D("0.01"))
check("26H1 OCI FX loss / interest income", fx_to_int_26h1, D("1.54"), D("0.01"))

# 分业务线收入勾稽（26H1/25H1/FY25/FY24/FY23）
rev_lines = {
    "FY23": (D("4691501"), D("266619"), D("53498") + D("152438")),  # 含台蓋
    "FY24": (D("4158436"), D("293307"), D("469458")),
    "FY25": (D("3824341"), D("178846"), D("328036")),
    "25H1": (D("1912258"), D("107141"), D("158233")),
    "26H1": (D("1639092"), D("73335"), D("180071")),
}
for p_name, (store, rtd, oth) in rev_lines.items():
    check(f"{p_name} biz line sum", store + rtd + oth, pnl[p_name]["revenue"], D("0"))

# 直营门店渠道收入勾稽
channels = {
    "FY23": (D("680195"), D("2044667"), D("1966639")),
    "FY25": (D("357371"), D("1457682"), D("2009288")),
    "25H1": (D("201907"), D("789922"), D("920429")),
    "26H1": (D("126173"), D("596729"), D("916190")),
}
for p_name, (ctr, pkp, dlv) in channels.items():
    check(f"{p_name} channel sum", ctr + pkp + dlv, rev_lines[p_name][0], D("0"))

# 26H1 配送费 / 外卖订单收入
dlv_fee_ratio_26h1 = (abs(pnl["26H1"]["delivery_fees"]) / channels["26H1"][2] * D("100")).quantize(D("0.01"))
dlv_fee_ratio_25h1 = (abs(pnl["25H1"]["delivery_fees"]) / channels["25H1"][2] * D("100")).quantize(D("0.01"))
dlv_fee_ratio_fy25 = (abs(pnl["FY25"]["delivery_fees"]) / channels["FY25"][2] * D("100")).quantize(D("0.01"))

# 26H1 同比变动
rev_yoy_26h1 = ((pnl["26H1"]["revenue"] / pnl["25H1"]["revenue"] - D("1")) * D("100")).quantize(D("0.01"))
store_yoy_26h1 = ((rev_lines["26H1"][0] / rev_lines["25H1"][0] - D("1")) * D("100")).quantize(D("0.01"))
rtd_yoy_26h1 = ((rev_lines["26H1"][1] / rev_lines["25H1"][1] - D("1")) * D("100")).quantize(D("0.01"))
ctr_yoy_26h1 = ((channels["26H1"][0] / channels["25H1"][0] - D("1")) * D("100")).quantize(D("0.01"))
pkp_yoy_26h1 = ((channels["26H1"][1] / channels["25H1"][1] - D("1")) * D("100")).quantize(D("0.01"))
dlv_yoy_26h1 = ((channels["26H1"][2] / channels["25H1"][2] - D("1")) * D("100")).quantize(D("0.01"))
baking_yoy_26h1 = ((D("133228") / D("197122") - D("1")) * D("100")).quantize(D("0.01"))
check("26H1 total rev YoY == -13.1%", rev_yoy_26h1, D("-13.09"), D("0.02"))

# 活跃会员占比
mau_ratio_fy23 = (D("4.7") / D("80.5") * D("100")).quantize(D("0.01"))
mau_ratio_26h1 = (D("3.02") / D("125.7") * D("100")).quantize(D("0.01"))

# =====================================================================
# 3. 资产负债表分层现金池、NCAV 与非现金排雷（单位：人民币千元）
# =====================================================================
bs_26h1 = {
    "ppe": D("758116"),
    "rou": D("698846"),
    "intangibles": D("17"),
    "associates": D("226613"),
    "dta": D("33066"),
    "rental_deposits_nc": D("108327"),
    "other_nc_assets": D("300825"),  # 附注 10: 可收回增值税 299,884 + 预付设备 808 + 其他 133
    "vat_recoverable_nc": D("299884"),
    "fvtpl": D("103946"),           # 附注 11/18: 中行 L2 结构性存款 100,041 + L3 非上市股权 3,905
    "fvtpl_structured_l2": D("100041"),
    "fvtpl_unlisted_l3": D("3905"),
    "inventories": D("110981"),
    "trade_other_rec": D("139327"),
    "prepayments": D("25643"),
    "other_curr_assets": D("0"),
    "restricted_cash": D("9373"),
    "term_deposits_usd": D("1979998"),  # 附注 15: 100% USD!
    "cce": D("423589"),                 # 附注 14: 其中境内银行 320,550
    "cce_prc_mainland": D("320550"),
    "trade_other_pay": D("399405"),
    "contract_liab": D("181280"),
    "lease_curr": D("218473"),
    "lease_nc": D("614116"),
    "provisions_curr": D("8552"),
    "provisions_nc": D("11798"),
    "tax_curr": D("26934"),
    "dtl": D("308"),
    "bank_loans": D("0"),
    "equity_attr": D("3474888"),
    "nci": D("-17087"),
}

nca_sum = sum(bs_26h1[k] for k in ["ppe", "rou", "intangibles", "associates", "dta", "rental_deposits_nc", "other_nc_assets"])
ca_sum = sum(bs_26h1[k] for k in ["fvtpl", "inventories", "trade_other_rec", "prepayments", "other_curr_assets", "restricted_cash", "term_deposits_usd", "cce"])
cl_sum = sum(bs_26h1[k] for k in ["trade_other_pay", "contract_liab", "lease_curr", "provisions_curr", "tax_curr"])
ncl_sum = sum(bs_26h1[k] for k in ["lease_nc", "provisions_nc", "dtl"])
check("26H1 NCA sum", nca_sum, D("2125810"), D("0"))
check("26H1 CA sum", ca_sum, D("2792857"), D("0"))
check("26H1 CL sum", cl_sum, D("834644"), D("0"))
check("26H1 NCL sum", ncl_sum, D("626222"), D("0"))
check("26H1 BS balance == Equity total", nca_sum + ca_sum - cl_sum - ncl_sum, D("3457801"), D("0"))
check("26H1 Equity attr + NCI", bs_26h1["equity_attr"] + bs_26h1["nci"], D("3457801"), D("0"))
check("26H1 FVTPL split", bs_26h1["fvtpl_structured_l2"] + bs_26h1["fvtpl_unlisted_l3"], bs_26h1["fvtpl"], D("0"))

total_liab_26h1 = cl_sum + ncl_sum
total_lease_26h1 = bs_26h1["lease_curr"] + bs_26h1["lease_nc"]

# 历史对比现金池（24YE / 25YE / 26H1，单位：千元）
broad_cash_24ye = D("579122") + D("1705088") + D("170000") + D("240000") - D("50000")  # CCE+TD+CD(C)+CD(NC)-BankLoan
broad_cash_25ye = D("1585137") + D("832540") + D("240000") + D("0") - D("0")          # CCE+TD+CD(C)
broad_cash_26h1_no_fvtpl = bs_26h1["cce"] + bs_26h1["term_deposits_usd"]              # CCE+TD (CD=0)
broad_cash_26h1_tier_b = broad_cash_26h1_no_fvtpl + bs_26h1["fvtpl_structured_l2"]    # +中行 L2 结构性存款

cash_burn_bs_25ye_to_26h1_no_fvtpl = broad_cash_26h1_no_fvtpl - broad_cash_25ye
cash_burn_bs_25ye_to_26h1_tier_b = broad_cash_26h1_tier_b - broad_cash_25ye

# 扣除全部表内负债（含租赁负债、应付款、储值卡合约负债、拨备、税）后的极保守现金垫
net_cash_after_lease_tier_a = broad_cash_26h1_no_fvtpl - total_lease_26h1
net_cash_after_lease_tier_b = broad_cash_26h1_tier_b - total_lease_26h1
net_cash_after_all_liab_tier_a = broad_cash_26h1_no_fvtpl - total_liab_26h1
net_cash_after_all_liab_tier_b = broad_cash_26h1_tier_b - total_liab_26h1
ncav_26h1 = ca_sum - total_liab_26h1  # 格雷厄姆 NCAV = 流动资产 - 全部负债

# 26H1 美元定期存款占 Tier A 比重
usd_td_pct_tier_a = (bs_26h1["term_deposits_usd"] / broad_cash_26h1_no_fvtpl * D("100")).quantize(D("0.01"))
# 25YE 美元 CCE+TD 占 25YE CCE+TD 比重
usd_pct_25ye_ccetd = ((D("1311108") + D("794606")) / (D("1585137") + D("832540")) * D("100")).quantize(D("0.01"))

# 26H1 估值倍数（以剔除库存股有效市值 9.9579 亿元 = 995,790 千元为主口径）
mcap_ex_tr_k = ex_treasury_shares * close_hkd * fx_hkd_cny / K
pb_ex_tr = (mcap_ex_tr_k / bs_26h1["equity_attr"]).quantize(D("0.001"))
p_cash_tier_a = (mcap_ex_tr_k / broad_cash_26h1_no_fvtpl).quantize(D("0.001"))
p_cash_tier_b = (mcap_ex_tr_k / broad_cash_26h1_tier_b).quantize(D("0.001"))
p_ncav = (mcap_ex_tr_k / ncav_26h1).quantize(D("0.001"))
p_net_all_liab_b = (mcap_ex_tr_k / net_cash_after_all_liab_tier_b).quantize(D("0.001"))
ev_ex_b_k = mcap_ex_tr_k - broad_cash_26h1_tier_b  # 负 EV!
ev_incl_lease_ex_b_k = mcap_ex_tr_k + total_lease_26h1 - broad_cash_26h1_tier_b  # 含租约仍为负 EV!
p_sales_ttm = (mcap_ex_tr_k / ttm_rev_note4).quantize(D("0.001"))

# 全股本对照
mcap_full_k = total_issued_shares * close_hkd * fx_hkd_cny / K
pb_full = (mcap_full_k / bs_26h1["equity_attr"]).quantize(D("0.001"))
p_ncav_full = (mcap_full_k / ncav_26h1).quantize(D("0.001"))

# 26H1 每股账面值与每股净现金（CNY & HKD，剔除库存股口径）
bvps_ex_tr_cny = (bs_26h1["equity_attr"] * K / ex_treasury_shares).quantize(D("0.0001"))
bvps_ex_tr_hkd = (bvps_ex_tr_cny / fx_hkd_cny).quantize(D("0.001"))
ncav_ps_hkd = (ncav_26h1 * K / ex_treasury_shares / fx_hkd_cny).quantize(D("0.001"))
tier_b_ps_hkd = (broad_cash_26h1_tier_b * K / ex_treasury_shares / fx_hkd_cny).quantize(D("0.001"))
net_all_liab_b_ps_hkd = (net_cash_after_all_liab_tier_b * K / ex_treasury_shares / fx_hkd_cny).quantize(D("0.001"))

# =====================================================================
# 4. 完整现金流与 IFRS 16 租赁付款后的 True FCFE（单位：千元）
# =====================================================================
cf = {
    "FY23": {
        "ocf": D("828490"),
        "capex_ppe": D("540923"),
        "lease_paid_fin": D("451645"),
        "loan_int_paid": D("0"),
        "td_interest_received": None,  # 23AR 未在投资活动单列定期存款收息
    },
    "FY24": {
        "ocf": D("201606"),
        "capex_ppe": D("299703"),
        "lease_paid_fin": D("418246"),
        "loan_int_paid": D("69"),
        "td_interest_received": D("105084"),
    },
    "FY25": {
        "ocf": D("273629"),
        "capex_ppe": D("79314") + D("45"),  # PPE + intangible
        "lease_paid_fin": D("289545"),
        "loan_int_paid": D("701"),  # 附注 6(a) 银行借款利息（未见融资项单列，保守按费用口径扣除）
        "td_interest_received": D("111794"),
    },
    "25H1": {
        "ocf": D("138165"),
        "capex_ppe": D("6497"),
        "lease_paid_fin": D("162571"),
        "loan_int_paid": D("622"),
        "td_interest_received": None,  # 25IR 投资活动未单列
    },
    "26H1": {
        "ocf": D("60696"),
        "capex_ppe": D("52465"),
        "lease_paid_fin": D("144612"),
        "loan_int_paid": D("0"),
        "td_interest_received": None,  # 26IR 投资活动未单列（可能并入定存赎回或应收利息，待第 2 章核）
    },
}

fcfe_out = {}
for p_name, row in cf.items():
    strict = row["ocf"] - row["capex_ppe"] - row["lease_paid_fin"] - row["loan_int_paid"]
    with_int = (strict + row["td_interest_received"]) if row["td_interest_received"] is not None else None
    fcfe_out[p_name] = {
        "strict_k": str(strict),
        "strict_yi": str((strict / D("100000")).quantize(D("0.01"))),
        "with_td_int_k": str(with_int) if with_int is not None else None,
        "with_td_int_yi": str((with_int / D("100000")).quantize(D("0.01"))) if with_int is not None else None,
    }

# TTM True FCFE（严格口径 = FY25 - 25H1 + 26H1）
ttm_ocf = cf["FY25"]["ocf"] - cf["25H1"]["ocf"] + cf["26H1"]["ocf"]
ttm_capex = cf["FY25"]["capex_ppe"] - cf["25H1"]["capex_ppe"] + cf["26H1"]["capex_ppe"]
ttm_lease_fin = cf["FY25"]["lease_paid_fin"] - cf["25H1"]["lease_paid_fin"] + cf["26H1"]["lease_paid_fin"]
ttm_loan_int = cf["FY25"]["loan_int_paid"] - cf["25H1"]["loan_int_paid"] + cf["26H1"]["loan_int_paid"]
ttm_fcfe_strict = ttm_ocf - ttm_capex - ttm_lease_fin - ttm_loan_int
check_true("TTM strict FCFE negative", ttm_fcfe_strict < D("0"), f"{ttm_fcfe_strict} kRMB")
check("26H1 strict FCFE == -136,381 kRMB", D(fcfe_out["26H1"]["strict_k"]), D("-136381"), D("0"))

# 26H1 剔除定期存款与理财划转后的表内净现金消耗校验（核验 26H1 现金流量表）
# 26H1 CCE 净变 -1,159,997 + 定存净增 (2,233,472 - 1,053,481 = +1,179,991) + 金融资产净赎回 (-120,000 + 281,720 -> 净收回 161,720，含大额存单到期与结构性存款申购)
# 因此若剔除回购 5,511 与 FX -1,551，近似经营+投资(不含定存/理财)+租赁 = OCF 60,696 - Capex 52,465 + 出售PPE 507 + 拨备 237 - 利息税 578 - 租赁 144,612 = -136,215 kRMB
cf_26h1_true_cash_delta = (
    D("60696") - D("52465") + D("507") + D("237") - D("578") - D("144612")
)
check("26H1 true operating+capex+lease cash delta", cf_26h1_true_cash_delta, D("-136215"), D("0"))

# =====================================================================
# 5. 两组条件敏感度矩阵（仅作条件测算，不设目标价、不赋主观概率）
# =====================================================================
# 矩阵 A：直营单店年化盈亏平衡矩阵
# 固定锚：直营门店数 1,315 家（26H1 期末），年营业天数 365 天，
# 另假设非直营毛利/加盟贡献 + 政府补助 ≈ 1.4 亿元/年，而总部员工(26H1 1.386亿×2=2.77亿) + 其他行政/差旅/服务费(~1.2亿) + 广告(非门店~1.0亿) + 常规减值折旧差额 合计需覆盖 ~5.0 亿元/年（即条件净总部负担锚 3.6 亿元/年，第 1 章细拆校准）。
stores_a = D("1315")
days_yr = D("365")
hq_net_burden_yi = D("3.60")
daily_sales_grid = [D("6.0"), D("7.0"), D("8.0"), D("9.0")]  # 千元/店/天
opm_grid = [D("0.06"), D("0.10"), D("0.14"), D("0.18")]

matrix_a = []
for ds in daily_sales_grid:
    row_cells = []
    annual_store_rev_yi = (stores_a * ds * days_yr / D("100000")).quantize(D("0.01"))
    for opm in opm_grid:
        store_op_yi = (annual_store_rev_yi * opm).quantize(D("0.01"))
        net_before_int_yi = (store_op_yi - hq_net_burden_yi).quantize(D("0.01"))
        row_cells.append({
            "daily_sales_k": str(ds),
            "store_opm_pct": str((opm * D("100")).quantize(D("0"))),
            "annual_store_rev_yi": str(annual_store_rev_yi),
            "store_op_yi": str(store_op_yi),
            "implied_group_op_yi": str(net_before_int_yi),
        })
    matrix_a.append(row_cells)

# 矩阵 B：2026H2–2028E（2.5 年）现金跑道与剩余净现金垫压力矩阵
# 起始现金锚：2026-06-30 Tier B 现金池 25.036 亿元（CCE 4.236 + 美元定存 19.800 + 中行 L2 结构性存款 1.000）
# 基准市值锚：9.958 亿元（剔除库存股口径）
start_cash_b_yi = (broad_cash_26h1_tier_b / D("100000")).quantize(D("0.001"))
mcap_anchor_yi = (mcap_ex_tr_cny_yi).quantize(D("0.001"))
burn_grid = [D("0.5"), D("-1.0"), D("-2.5"), D("-4.0")]  # 年度真实自由现金流（含收息、扣租赁/Capex，不含回购与汇兑）
buyback_grid = [D("0.0"), D("0.5"), D("1.0")]             # 年度回购现金支出（亿元）
years = D("2.5")

matrix_b = []
for fcf_yr in burn_grid:
    row_cells = []
    for bb_yr in buyback_grid:
        end_cash_yi = (start_cash_b_yi + (fcf_yr - bb_yr) * years).quantize(D("0.01"))
        mcap_to_end_cash = (mcap_anchor_yi / end_cash_yi).quantize(D("0.01")) if end_cash_yi > 0 else None
        end_net_after_lease_yi = (end_cash_yi - total_lease_26h1 / D("100000")).quantize(D("0.01"))
        row_cells.append({
            "annual_fcf_yi": str(fcf_yr),
            "annual_buyback_yi": str(bb_yr),
            "end_cash_2028_yi": str(end_cash_yi),
            "end_cash_ex_lease_yi": str(end_net_after_lease_yi),
            "mcap_over_end_cash": str(mcap_to_end_cash) if mcap_to_end_cash is not None else "N/A",
        })
    matrix_b.append(row_cells)

# =====================================================================
# 6. 落盘 JSON
# =====================================================================
check_true("No prior failed assertions", all(a["passed"] for a in assertions), "checked before finalize")
passed_cnt = sum(1 for a in assertions if a["passed"])
failed_cnt = len(assertions) - passed_cnt

result = {
    "meta": {
        "company": "奈雪的茶控股有限公司",
        "ticker": "02150.HK",
        "stock_connect": False,
        "stock_connect_removed_date": "2025-03-10",
        "valuation_date": "2026-12-18",
        "fx_source": "SAFE 2026-12-18 中间价",
        "fx_hkd_cny": str(fx_hkd_cny),
        "fx_usd_cny": str(fx_usd_cny),
        "pdf_count": len(pdf_meta),
        "pdf_total_mib": str((sum(D(m["bytes"]) for m in pdf_meta) / D(1048576)).quantize(D("0.01"))),
        "assertions_total": len(assertions),
        "assertions_passed": passed_cnt,
        "assertions_failed": failed_cnt,
    },
    "market_and_shares": {
        "close_hkd": str(close_hkd),
        "prev_close_hkd": str(prev_close_hkd),
        "close_cny": str(close_cny),
        "volume_20261218": str(vol_20261218),
        "turnover_20261218_hkd": str(amt_20261218_hkd),
        "high_52w_unadj_hkd": str(high_52w_unadj),
        "low_52w_unadj_hkd": str(low_52w_unadj),
        "drawdown_from_high_pct": str(drawdown_from_high_pct),
        "rebound_from_low_pct": str(rebound_from_low_pct),
        "total_issued_shares": str(total_issued_shares),
        "treasury_shares_20260630": str(treasury_shares_20260630),
        "treasury_shares_20261031": str(treasury_shares_20261031),
        "treasury_shares_20261130": str(treasury_shares_20261130),
        "treasury_shares_20261210": str(treasury_shares_20261210),
        "treasury_pct_of_total": str(treasury_pct),
        "ex_treasury_shares": str(ex_treasury_shares),
        "mcap_full_hkd_yi": str(mcap_full_hkd_yi),
        "mcap_full_cny_yi": str(mcap_full_cny_yi),
        "mcap_ex_tr_hkd_yi": str(mcap_ex_tr_hkd_yi),
        "mcap_ex_tr_cny_yi": str(mcap_ex_tr_cny_yi),
        "agm_mandate_shares": str(agm_mandate_shares),
        "agm_repurchased_shares": str(agm_repurchased_shares),
        "agm_mandate_used_pct": str(agm_mandate_used_pct),
        "linxin_group_shares": str(linxin_group_shares),
        "crystal_tide_shares": str(crystal_tide_shares),
        "zhao_peng_options": str(zhao_peng_options),
        "linxin_pct_total": str(linxin_pct_total),
        "linxin_pct_ex_tr": str(linxin_pct_ex_tr),
        "ctrl_voting_pct_ex_tr": str(ctrl_voting_pct_ex_tr),
        "public_float_est_pct_ex_tr": str(public_float_est_pct_ex_tr),
        "min_public_float_threshold_pct": str(min_public_float_threshold),
    },
    "pnl_highlights_k_rmb": {
        "ttm_rev_note4": str(ttm_rev_note4),
        "ttm_rev_calc": str(ttm_rev_calc),
        "ttm_rev_diff": str(ttm_rev_diff),
        "ttm_np_attr": str(ttm_np_attr),
        "ttm_adj_np": str(ttm_adj_np),
        "ttm_delivery_fees": str(ttm_delivery),
        "ttm_interest_income": str(ttm_interest),
        "ttm_oci_fx": str(ttm_oci_fx),
        "rev_yoy_26h1_pct": str(rev_yoy_26h1),
        "store_yoy_26h1_pct": str(store_yoy_26h1),
        "rtd_yoy_26h1_pct": str(rtd_yoy_26h1),
        "counter_yoy_26h1_pct": str(ctr_yoy_26h1),
        "pickup_yoy_26h1_pct": str(pkp_yoy_26h1),
        "delivery_yoy_26h1_pct": str(dlv_yoy_26h1),
        "baking_yoy_26h1_pct": str(baking_yoy_26h1),
        "dlv_fee_ratio_fy25_pct": str(dlv_fee_ratio_fy25),
        "dlv_fee_ratio_25h1_pct": str(dlv_fee_ratio_25h1),
        "dlv_fee_ratio_26h1_pct": str(dlv_fee_ratio_26h1),
        "fx_to_interest_26h1_ratio": str(fx_to_int_26h1),
        "mau_ratio_fy23_pct": str(mau_ratio_fy23),
        "mau_ratio_26h1_pct": str(mau_ratio_26h1),
    },
    "balance_sheet_cash_k_rmb": {
        "broad_cash_24ye_net_of_loan": str(broad_cash_24ye),
        "broad_cash_25ye": str(broad_cash_25ye),
        "broad_cash_26h1_tier_a": str(broad_cash_26h1_no_fvtpl),
        "broad_cash_26h1_tier_b": str(broad_cash_26h1_tier_b),
        "cash_burn_25ye_to_26h1_tier_a": str(cash_burn_bs_25ye_to_26h1_no_fvtpl),
        "cash_burn_25ye_to_26h1_tier_b": str(cash_burn_bs_25ye_to_26h1_tier_b),
        "total_lease_26h1": str(total_lease_26h1),
        "total_liab_26h1": str(total_liab_26h1),
        "net_cash_after_lease_tier_a": str(net_cash_after_lease_tier_a),
        "net_cash_after_lease_tier_b": str(net_cash_after_lease_tier_b),
        "net_cash_after_all_liab_tier_a": str(net_cash_after_all_liab_tier_a),
        "net_cash_after_all_liab_tier_b": str(net_cash_after_all_liab_tier_b),
        "ncav_26h1": str(ncav_26h1),
        "usd_td_pct_of_tier_a_26h1": str(usd_td_pct_tier_a),
        "usd_pct_of_ccetd_25ye": str(usd_pct_25ye_ccetd),
        "non_cash_vat_recoverable_nc": str(bs_26h1["vat_recoverable_nc"]),
        "associates_carrying_26h1": str(bs_26h1["associates"]),
        "fvtpl_unlisted_l3_26h1": str(bs_26h1["fvtpl_unlisted_l3"]),
        "restricted_cash_26h1": str(bs_26h1["restricted_cash"]),
    },
    "valuation_multiples": {
        "pb_ex_tr": str(pb_ex_tr),
        "pb_full": str(pb_full),
        "p_cash_tier_a": str(p_cash_tier_a),
        "p_cash_tier_b": str(p_cash_tier_b),
        "p_ncav_ex_tr": str(p_ncav),
        "p_ncav_full": str(p_ncav_full),
        "p_net_cash_all_liab_tier_b": str(p_net_all_liab_b),
        "ev_ex_tier_b_k_rmb": str(ev_ex_b_k.quantize(D("1"))),
        "ev_incl_lease_ex_tier_b_k_rmb": str(ev_incl_lease_ex_b_k.quantize(D("1"))),
        "p_sales_ttm": str(p_sales_ttm),
        "bvps_ex_tr_cny": str(bvps_ex_tr_cny),
        "bvps_ex_tr_hkd": str(bvps_ex_tr_hkd),
        "ncav_ps_ex_tr_hkd": str(ncav_ps_hkd),
        "tier_b_cash_ps_ex_tr_hkd": str(tier_b_ps_hkd),
        "net_all_liab_tier_b_ps_hkd": str(net_all_liab_b_ps_hkd),
    },
    "true_fcfe": {
        **fcfe_out,
        "TTM_strict_k": str(ttm_fcfe_strict),
        "TTM_strict_yi": str((ttm_fcfe_strict / D("100000")).quantize(D("0.01"))),
        "cf_26h1_true_cash_delta_k": str(cf_26h1_true_cash_delta),
    },
    "matrix_a_store_breakeven": matrix_a,
    "matrix_b_cash_runway_2028e": matrix_b,
    "pdf_files": pdf_meta,
    "assertions": assertions,
}

out_path = RAW_DIR / "奈雪的茶_立项复算_20261219.json"
out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"OK: {passed_cnt}/{len(assertions)} assertions passed, failed={failed_cnt}")
print(f"Saved: {out_path.name}")
print(f"mcap_ex_tr: {mcap_ex_tr_hkd_yi} HKD yi / {mcap_ex_tr_cny_yi} CNY yi | mcap_full: {mcap_full_hkd_yi} HKD yi")
print(f"PB={pb_ex_tr}x | P/Cash(A)={p_cash_tier_a}x | P/Cash(B)={p_cash_tier_b}x | P/NCAV={p_ncav}x | P/S(TTM)={p_sales_ttm}x")
print(f"Tier A={broad_cash_26h1_no_fvtpl} | Tier B={broad_cash_26h1_tier_b} | NCAV={ncav_26h1} | Net after ALL liab (B)={net_cash_after_all_liab_tier_b}")
print(f"EV ex B={ev_ex_b_k.quantize(D('1'))} kRMB | EV+lease ex B={ev_incl_lease_ex_b_k.quantize(D('1'))} kRMB")
print(f"BVPS={bvps_ex_tr_hkd} HKD | Tier B/sh={tier_b_ps_hkd} HKD | NCAV/sh={ncav_ps_hkd} HKD | NetAllLiab(B)/sh={net_all_liab_b_ps_hkd} HKD")
print(f"True FCFE strict (yi): FY23={fcfe_out['FY23']['strict_yi']} FY24={fcfe_out['FY24']['strict_yi']} FY25={fcfe_out['FY25']['strict_yi']} 25H1={fcfe_out['25H1']['strict_yi']} 26H1={fcfe_out['26H1']['strict_yi']} TTM={(ttm_fcfe_strict/D('100000')).quantize(D('0.01'))}")
print(f"Public float est (ex treasury): {public_float_est_pct_ex_tr}% vs min threshold {min_public_float_threshold}%")
print(f"26H1 dlv fee/dlv rev={dlv_fee_ratio_26h1}% | 25H1={dlv_fee_ratio_25h1}% | FY25={dlv_fee_ratio_fy25}%")
print(f"Burn 25YE->26H1: Tier A={cash_burn_bs_25ye_to_26h1_no_fvtpl} kRMB | Tier B={cash_burn_bs_25ye_to_26h1_tier_b} kRMB")
