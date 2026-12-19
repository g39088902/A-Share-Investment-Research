#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
奈雪的茶（02150.HK）第 2 章 28 位 Decimal 零残差复算脚本：
《“24 亿零债现金 vs 10 亿市值”家底穿透、IFRS 16 租赁负担与真实烧钱速率审计》

冻结基准截面：2026-12-18 全日收盘（0.715 港元；SAFE HKD/CNY=0.85591；USD/CNY=6.7060）
双股本：法定总股本 1,707,588,147 股；剔除未注销库存股 80,420,000 股后有效股本 1,627,168,147 股。

核心模块（7 大模块，严防重复扣减）：
1. 22YE–26H1 跨期综合资产负债表与分层现金池零残差闭合 + FY21 摘要总额对照
2. IPO 全球发售未动用所得款项软锁定轨迹（HK$4,842.4M -> HK$938.2M，2026-12 到期）
3. 开曼母公司（HoldCo）vs 境内主体资金墙、外币敞口与 4×4 美元利率 × USD/CNY 汇率双敏感性矩阵
4. 非现金资产排雷：增值税留抵（流动+非流动 3.45 亿）、乐乐茶等联营全生命周期减值、合约负债负浮存、受限资金与拨备
5. IFRS 16 租赁到期结构（25YE 未贴现 11.00 亿，1–2 年峰值 4.05 亿）、ROU vs 租约缺口与闭店三件套
6. 烟蒂股严苛清算折价模型（方法 1 会计极严全扣租约 vs 方法 2 中国商业实务解约，严防重复扣减）
7. FY22–26H1（含 24H2/25H2 倒算与 TTM）True FCFE、26H1 未单列收息破案、Tier B 现金桥接与校准版矩阵 B
"""

import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28

D = Decimal
K = D("1000")
YI = D("100000000")
M = D("1000000")

RAW_DIR = Path(__file__).resolve().parent
SETUP_JSON = RAW_DIR / "奈雪的茶_立项复算_20261219.json"
CH1_JSON = RAW_DIR / "奈雪的茶_单店模型与主业底盘复算_20261219.json"

assertions = []


def check(name: str, lhs: Decimal, rhs: Decimal, tol: Decimal = D("0")):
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


def q2(x: Decimal) -> str:
    return str(x.quantize(D("0.01")))


def q3(x: Decimal) -> str:
    return str(x.quantize(D("0.001")))


def q4(x: Decimal) -> str:
    return str(x.quantize(D("0.0001")))


def to_yi(k_val: Decimal) -> Decimal:
    return k_val / D("100000")


# =====================================================================
# 0. 冻结基准锚（与立项、第 1 章 JSON 交叉校验）
# =====================================================================
setup_data = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
ch1_data = json.loads(CH1_JSON.read_text(encoding="utf-8"))

close_hkd = D("0.715")
fx_hkd_cny = D("0.85591")
fx_usd_cny = D("6.7060")
close_cny = close_hkd * fx_hkd_cny
total_shares = D("1707588147")
treasury_shares = D("80420000")
ex_tr_shares = D("1627168147")
check("ex_tr_shares == total - treasury", total_shares - treasury_shares, ex_tr_shares)
mcap_ex_tr_hkd_yi = ex_tr_shares * close_hkd / YI
mcap_ex_tr_cny_k = ex_tr_shares * close_cny / K
mcap_full_cny_k = total_shares * close_cny / K
check("match setup close_hkd", close_hkd, D(setup_data["market_and_shares"]["close_hkd"]))
check("match setup fx_usd_cny", fx_usd_cny, D(setup_data["meta"]["fx_usd_cny"]))

# =====================================================================
# 1. 跨期资产负债表（22YE / 23YE / 24YE / 25YE / 26H1，千元）
# 来源：23AR p.112-113 / 24AR p.104-105 / 25AR p.106-107 / 26IR p.46-47
# =====================================================================
bs = {
    "22YE": {
        "ppe": D("1024087"), "rou": D("1273285"), "intangibles": D("290"),
        "associates": D("24292"), "dta": D("81464"), "rental_deposits_nc": D("163930"),
        "td_nc": D("0"), "other_nc_assets": D("402673"),  # 含非流动 CD 170,000
        "fvtpl": D("159597"), "inventories": D("126284"), "trade_other_rec": D("284901"),
        "prepayments": D("91561"), "other_curr_assets": D("100000"),  # 流动 CD 100,000
        "restricted_cash": D("995"), "td_c": D("1818846"), "cce": D("1387495"),
        "trade_other_pay": D("478514"), "contract_liab": D("217667"), "fvtpl_liab": D("3121"),
        "bank_loans": D("0"), "lease_c": D("472805"), "prov_c": D("1282"), "tax_c": D("29180"),
        "lease_nc": D("949493"), "prov_nc": D("20634"), "dtl": D("1420"),
        "equity_attr": D("4771731"), "nci": D("-6147"),
        "cd_c": D("100000"), "cd_nc": D("170000"),
    },
    "23YE": {
        "ppe": D("1419221"), "rou": D("1609188"), "intangibles": D("124"),
        "associates": D("537574"), "dta": D("88046"), "rental_deposits_nc": D("160196"),
        "td_nc": D("56662"), "other_nc_assets": D("607283"),  # 含非流动 CD 410,000 + 预付设备 21,702 + VAT 175,581
        "fvtpl": D("147675"), "inventories": D("147208"), "trade_other_rec": D("183227"),
        "prepayments": D("67135"), "other_curr_assets": D("0"),
        "restricted_cash": D("0"), "td_c": D("2072479"), "cce": D("444346"),
        "trade_other_pay": D("635762"), "contract_liab": D("257803"), "fvtpl_liab": D("0"),
        "bank_loans": D("0"), "lease_c": D("428842"), "prov_c": D("421"), "tax_c": D("28218"),
        "lease_nc": D("1341646"), "prov_nc": D("23320"), "dtl": D("2580"),
        "equity_attr": D("4824977"), "nci": D("-3205"),
        "cd_c": D("0"), "cd_nc": D("410000"),
    },
    "24YE": {
        "ppe": D("1136540"), "rou": D("1226362"), "intangibles": D("38"),
        "associates": D("258553"), "dta": D("29310"), "rental_deposits_nc": D("106364"),
        "td_nc": D("0"), "other_nc_assets": D("514628"),  # CD 240,000 + 预付设备 9,501 + VAT 265,127
        "fvtpl": D("38803"), "inventories": D("127627"), "trade_other_rec": D("204344"),
        "prepayments": D("67716"), "other_curr_assets": D("170000"),  # CD 170,000
        "restricted_cash": D("655"), "td_c": D("1705088"), "cce": D("579122"),
        "trade_other_pay": D("528517"), "contract_liab": D("222531"), "fvtpl_liab": D("0"),
        "bank_loans": D("50000"), "lease_c": D("323075"), "prov_c": D("1737"), "tax_c": D("26823"),
        "lease_nc": D("1075817"), "prov_nc": D("19455"), "dtl": D("1063"),
        "equity_attr": D("3928752"), "nci": D("-12620"),
        "cd_c": D("170000"), "cd_nc": D("240000"),
    },
    "25YE": {
        "ppe": D("831114"), "rou": D("871713"), "intangibles": D("44"),
        "associates": D("232920"), "dta": D("33382"), "rental_deposits_nc": D("109725"),
        "td_nc": D("0"), "other_nc_assets": D("272136"),  # 预付设备 2,551 + VAT 269,585
        "fvtpl": D("3905"), "inventories": D("115892"), "trade_other_rec": D("155212"),
        "prepayments": D("47687"), "other_curr_assets": D("240000"),  # CD 240,000
        "restricted_cash": D("10194"), "td_c": D("832540"), "cce": D("1585137"),
        "trade_other_pay": D("445274"), "contract_liab": D("197870"), "fvtpl_liab": D("0"),
        "bank_loans": D("0"), "lease_c": D("243731"), "prov_c": D("4158"), "tax_c": D("26911"),
        "lease_nc": D("784495"), "prov_nc": D("10856"), "dtl": D("308"),
        "equity_attr": D("3644999"), "nci": D("-17001"),
        "cd_c": D("240000"), "cd_nc": D("0"),
    },
    "26H1": {
        "ppe": D("758116"), "rou": D("698846"), "intangibles": D("17"),
        "associates": D("226613"), "dta": D("33066"), "rental_deposits_nc": D("108327"),
        "td_nc": D("0"), "other_nc_assets": D("300825"),  # 预付设备 808 + VAT 299,884 + 其他 133
        "fvtpl": D("103946"), "inventories": D("110981"), "trade_other_rec": D("139327"),
        "prepayments": D("25643"), "other_curr_assets": D("0"),
        "restricted_cash": D("9373"), "td_c": D("1979998"), "cce": D("423589"),
        "trade_other_pay": D("399405"), "contract_liab": D("181280"), "fvtpl_liab": D("0"),
        "bank_loans": D("0"), "lease_c": D("218473"), "prov_c": D("8552"), "tax_c": D("26934"),
        "lease_nc": D("614116"), "prov_nc": D("11798"), "dtl": D("308"),
        "equity_attr": D("3474888"), "nci": D("-17087"),
        "cd_c": D("0"), "cd_nc": D("0"),
    },
}

# 官方五年财务摘要总资产/总负债/总权益核对（25AR 印刷 p.10 / PDF p.11）
summary_5yr = {
    "22YE": (D("6939700"), D("2174116"), D("4765584")),
    "23YE": (D("7540364"), D("2718592"), D("4821772")),
    "24YE": (D("6165150"), D("2249018"), D("3916132")),
    "25YE": (D("5341601"), D("1713603"), D("3627998")),
}
fy21_summary = {"total_assets_k": D("7328446"), "total_liab_k": D("2385016"), "total_equity_k": D("4943430")}
check("FY21 summary A-L=E", fy21_summary["total_assets_k"] - fy21_summary["total_liab_k"], fy21_summary["total_equity_k"])

bs_metrics = {}
for p, row in bs.items():
    nca = sum(row[k] for k in ["ppe", "rou", "intangibles", "associates", "dta", "rental_deposits_nc", "td_nc", "other_nc_assets"])
    ca = sum(row[k] for k in ["fvtpl", "inventories", "trade_other_rec", "prepayments", "other_curr_assets", "restricted_cash", "td_c", "cce"])
    cl = sum(row[k] for k in ["trade_other_pay", "contract_liab", "fvtpl_liab", "bank_loans", "lease_c", "prov_c", "tax_c"])
    ncl = sum(row[k] for k in ["lease_nc", "prov_nc", "dtl"])
    ta = nca + ca
    tl = cl + ncl
    eq = row["equity_attr"] + row["nci"]
    check(f"{p} BS balance A-L==E", ta - tl, eq)
    if p in summary_5yr:
        check(f"{p} TA == 5yr summary", ta, summary_5yr[p][0])
        check(f"{p} TL == 5yr summary", tl, summary_5yr[p][1])
        check(f"{p} EQ == 5yr summary", eq, summary_5yr[p][2])

    tier_a = row["cce"] + row["td_c"] + row["td_nc"] + row["cd_c"] + row["cd_nc"] - row["bank_loans"]
    l2_struct = D("100041") if p == "26H1" else D("0")
    tier_b = tier_a + l2_struct
    lease_tot = row["lease_c"] + row["lease_nc"]
    ncav = ca - tl
    net_all_liab_b = tier_b - tl
    bs_metrics[p] = {
        "nca_k": str(nca), "ca_k": str(ca), "cl_k": str(cl), "ncl_k": str(ncl),
        "total_assets_k": str(ta), "total_liab_k": str(tl), "total_equity_k": str(eq),
        "tier_a_net_cash_k": str(tier_a), "tier_a_yi": q2(to_yi(tier_a)),
        "tier_b_net_cash_k": str(tier_b), "tier_b_yi": q2(to_yi(tier_b)),
        "lease_total_k": str(lease_tot), "lease_minus_rou_k": str(lease_tot - row["rou"]),
        "ncav_k": str(ncav), "ncav_yi": q2(to_yi(ncav)),
        "net_cash_after_all_liab_tier_b_k": str(net_all_liab_b),
        "current_ratio": q2(ca / cl),
    }

check("26H1 Tier A == 2,403,587 kRMB", D(bs_metrics["26H1"]["tier_a_net_cash_k"]), D("2403587"))
check("26H1 Tier B == 2,503,628 kRMB", D(bs_metrics["26H1"]["tier_b_net_cash_k"]), D("2503628"))
check("26H1 NCAV == 1,331,991 kRMB", D(bs_metrics["26H1"]["ncav_k"]), D("1331991"))
check("26H1 net_all_liab_b == 1,042,762 kRMB", D(bs_metrics["26H1"]["net_cash_after_all_liab_tier_b_k"]), D("1042762"))
check("26H1 match setup Tier A", D(bs_metrics["26H1"]["tier_a_net_cash_k"]), D(setup_data["balance_sheet_cash_k_rmb"]["broad_cash_26h1_tier_a"]))
check("26H1 match setup Tier B", D(bs_metrics["26H1"]["tier_b_net_cash_k"]), D(setup_data["balance_sheet_cash_k_rmb"]["broad_cash_26h1_tier_b"]))

# =====================================================================
# 2. IPO 全球发售所得款项净额与软锁定轨迹（24AR p.34 / 25AR p.35 / 26IR p.28）
# =====================================================================
ipo_net_hkd_m = D("4842.4")
ipo_buckets = [
    ("expand_teahouses", D("70.0"), D("3389.8"), D("2247.6"), D("1142.2"), D("2367.0"), D("1022.8"), D("2451.6"), D("938.2")),
    ("improve_operations_tech", D("10.0"), D("484.2"), D("484.2"), D("0"), D("484.2"), D("0"), D("484.2"), D("0")),
    ("supply_chain_distribution", D("10.0"), D("484.2"), D("484.2"), D("0"), D("484.2"), D("0"), D("484.2"), D("0")),
    ("working_capital_general", D("10.0"), D("484.2"), D("422.9"), D("61.3"), D("484.2"), D("0"), D("484.2"), D("0")),
]
# Note: 25AR printed 482.2 in "improve_operations_tech" actual use (likely typo vs 24AR/26IR 484.2) -> record transparently!
check("IPO sum allocated", sum(x[2] for x in ipo_buckets), ipo_net_hkd_m)
check("IPO 24YE unutilized sum", sum(x[4] for x in ipo_buckets), D("1203.5"))
check("IPO 25YE unutilized sum", sum(x[6] for x in ipo_buckets), D("1022.8"))
check("IPO 26H1 unutilized sum", sum(x[8] for x in ipo_buckets), D("938.2"))
check("IPO 26H1 used during period (1022.8-938.2)", D("1022.8") - D("938.2"), D("84.6"))
check("IPO 25FY used during period (1203.5-1022.8)", D("1203.5") - D("1022.8"), D("180.7"))

ipo_unutil_26h1_hkd_m = D("938.2")
ipo_unutil_26h1_cny_k = ipo_unutil_26h1_hkd_m * K * fx_hkd_cny
ipo_pct_of_tier_b = ipo_unutil_26h1_cny_k / D(bs_metrics["26H1"]["tier_b_net_cash_k"]) * D("100")
ipo_pct_of_mcap = ipo_unutil_26h1_hkd_m / (ex_tr_shares * close_hkd / M) * D("100")

# =====================================================================
# 3. 开曼母公司（HoldCo）vs 境内主体资金墙 + 外币/利率 4×4 双敏感性矩阵
# =====================================================================
holdco_bs = {
    "22YE": {"cce": D("697490"), "td_c": D("1818846"), "td_nc": D("0"), "fvtpl_nc": D("0"), "curr_liab": D("4818"), "other_rec": D("21008")},
    "23YE": {"cce": D("38232"), "td_c": D("1871979"), "td_nc": D("56662"), "fvtpl_nc": D("83793"), "curr_liab": D("1593"), "other_rec": D("48567")},
    "24YE": {"cce": D("387999"), "td_c": D("1705088"), "td_nc": D("0"), "fvtpl_nc": D("0"), "curr_liab": D("1439"), "other_rec": D("43029")},
    "25YE": {"cce": D("1310235"), "td_c": D("826917"), "td_nc": D("0"), "fvtpl_nc": D("0"), "curr_liab": D("1321"), "other_rec": D("14857")},
}
holdco_summary = {}
for p, h in holdco_bs.items():
    hc_cash = h["cce"] + h["td_c"] + h["td_nc"]
    grp_a = D(bs_metrics[p]["tier_a_net_cash_k"])
    grp_ccetd = bs[p]["cce"] + bs[p]["td_c"] + bs[p]["td_nc"]
    check_true(f"{p} HoldCo cash <= Group CCE+TD", hc_cash <= grp_ccetd, f"{hc_cash} <= {grp_ccetd}")
    holdco_summary[p] = {
        "holdco_cash_k": str(hc_cash),
        "holdco_cash_yi": q2(to_yi(hc_cash)),
        "holdco_share_of_ccetd_pct": q2(hc_cash / grp_ccetd * D("100")),
        "holdco_share_of_tier_a_pct": q2(hc_cash / grp_a * D("100")),
        "holdco_net_curr_assets_k": str(h["cce"] + h["td_c"] + h["other_rec"] - h["curr_liab"]),
        "non_holdco_ccetd_plus_cd_k": str(grp_a + bs[p]["bank_loans"] - hc_cash),
    }

# 25YE 境内 vs 境外现金及货币结构（Note 18a / Note 19 / Note 31）
# 25YE 合并 CCE = 1,585,137 (境内银行 768,756；RMB 258,268, USD 1,311,108, HKD 5,293, Others 10,468)
check("25YE CCE currency sum", D("258268") + D("1311108") + D("5293") + D("10468"), bs["25YE"]["cce"])
check("25YE TD currency sum", D("794606") + D("37934"), bs["25YE"]["td_c"])
# 推算：25YE 境外银行 CCE = 1,585,137 - 768,756 = 816,381；母公司 CCE 1,310,235 > 境外 816,381 -> 说明母公司部分美元现金存于中国内地银行离岸/外币账户！
prc_cce_25ye = D("768756")
prc_cce_26h1 = D("320550")
offshore_cce_25ye = bs["25YE"]["cce"] - prc_cce_25ye
offshore_cce_26h1 = bs["26H1"]["cce"] - prc_cce_26h1
check("25YE HoldCo cash - Group offshore CCE&TD", (D("1310235") + D("826917")) - (offshore_cce_25ye + bs["25YE"]["td_c"]), D("488231"))
# 26H1 境内银行 CCE 320,550 + 中行结构性存款 100,041 = 420,591（估算约 4.21 亿元境内现金，面对 14.61 亿元境内运营负债）
est_onshore_cash_26h1 = prc_cce_26h1 + D("100041")
onshore_coverage_all_liab = est_onshore_cash_26h1 / D(bs_metrics["26H1"]["total_liab_k"]) * D("100")
# 同时说明 25YE USD 计值 (CCE+TD) = 1,311,108 + 794,606 = 2,105,714 -> 占 (CCE+TD) 87.10% / 占 Tier A 79.23%
usd_ccetd_25ye = D("1311108") + D("794606")
usd_ccetd_25ye_pct = usd_ccetd_25ye / (bs["25YE"]["cce"] + bs["25YE"]["td_c"]) * D("100")
# 26H1 仅定期存款披露 100% USD = 1,979,998（占 Tier A 82.38%；另 26H1 境外 CCE 103,039 多为 USD/HKD）
usd_td_26h1 = bs["26H1"]["td_c"]
usd_td_26h1_in_usd_m = usd_td_26h1 * K / fx_usd_cny / M  # 按 6.7060 折算约 $295.26M

# 4×4 美元利率 × USD/CNY 汇率双敏感性矩阵（以 26H1 美元定期存款 1,979,998 千元 / ≈$295.26M 为核心暴露）
# 注：26H1 利息收入 44,051 千元（年化 88,102），若扣估算租赁押金息 ~4,366 千元（参照 FY25），银行现金及定存年化收益约 83,736 / 2,450M ≈ 3.42%
base_bank_int_ann_26h1 = D("44051") * D("2") - D("4366")
implied_yield_26h1 = base_bank_int_ann_26h1 / ((D("2403587") + D("2503628")) / D("2")) * D("100")
usd_rates = [D("0.045"), D("0.035"), D("0.025"), D("0.015")]
fx_scenarios = [D("7.00"), D("6.7060"), D("6.35"), D("6.17")]  # +4.4% / 基准 / -5.3% / -8.0%
# 若假设全口径美元敞口 = 26H1 定期存款 1,979.998M（下限锚）
usd_principal_m_cny = usd_td_26h1 / K  # 1,979.998 百万人民币
usd_principal_m_usd = usd_principal_m_cny / fx_usd_cny  # $295.26M（以基准日 6.7060 折锚）

fx_rate_matrix = {}
for r in usd_rates:
    row_dict = {}
    for fx in fx_scenarios:
        int_usd_m = usd_principal_m_usd * r
        int_cny_m = int_usd_m * fx
        fx_delta_cny_m = usd_principal_m_usd * (fx - fx_usd_cny)
        net_1yr_cny_m = int_cny_m + fx_delta_cny_m
        # HKD 投资者视角（HKD 锚定 USD，仅看美元利息）
        row_dict[str(fx)] = {
            "fx_chg_pct": q2((fx / fx_usd_cny - D("1")) * D("100")),
            "annual_int_cny_m": q2(int_cny_m),
            "oci_fx_delta_cny_m": q2(fx_delta_cny_m),
            "net_1yr_cny_m": q2(net_1yr_cny_m),
            "annual_int_usd_m": q2(int_usd_m),
        }
    fx_rate_matrix[f"{q2(r * D('100'))}%"] = row_dict

# 另检验 25AR 附注 28(c) 利率敏感度盲区：官方 100bp = 15,171 kRMB，实仅覆盖浮息工具 1,595,331 kRMB（未涵 1,980M 短期滚动美元定存）
official_100bp_25ye = D("15171")
actual_100bp_26h1_all_tier_a = D(bs_metrics["26H1"]["tier_a_net_cash_k"]) * D("0.01")
check("26H1 full Tier A 100bp impact == 24.04M", actual_100bp_26h1_all_tier_a, D("24035.87"), D("0.1"))
# 25AR 附注 28(d) P&L 货币风险盲区：官方仅报 USD 688k，因母公司功能货币为 USD，汇率变动绕过 P&L 计入 OCI（26H1 -67,977k，25YE -48,962k）
check("26H1 OCI FX / interest income", abs(D("-67977")) / D("44051"), D("1.5431"), D("0.001"))

# =====================================================================
# 4. 非现金资产排雷：增值税留抵、乐乐茶联营、合约负债、受限资金与拨备
# =====================================================================
vat_series = {
    "23YE": {"nc": D("175581"), "c": None},
    "24YE": {"nc": D("265127"), "c": D("49593")},
    "25YE": {"nc": D("269585"), "c": D("49099")},
    "26H1": {"nc": D("299884"), "c": D("44733")},
}
for p in ["24YE", "25YE", "26H1"]:
    vat_series[p]["total"] = vat_series[p]["nc"] + vat_series[p]["c"]
vat_26h1_tot = vat_series["26H1"]["total"]
vat_25ye_tot = vat_series["25YE"]["total"]
vat_26h1_chg = vat_26h1_tot - vat_25ye_tot
check("26H1 total VAT recoverable == 344,617 kRMB", vat_26h1_tot, D("344617"))
check("26H1 VAT increase vs 25YE", vat_26h1_chg, D("25933"))
vat_pct_of_attr_eq = vat_26h1_tot / bs["26H1"]["equity_attr"] * D("100")

# 联营公司（主体为上海茶田/乐乐茶 43.64%）全周期滚算（22YE -> 26H1）
# 22YE 24,292 + 23FY 投资 552,004 - 23FY 亏损 38,722 = 537,574（精确闭合 0.00 残差！）
check("23YE associates exact bridge", D("24292") + D("552004") - D("38722"), bs["23YE"]["associates"])
# 23YE 537,574 - 24FY 亏损 123,585 - 24FY 减值 155,437 = 258,552 (24YE 报 258,553，差 1k 取整！)
check("24YE associates bridge (1k rounding)", bs["23YE"]["associates"] - D("123585") - D("155437"), bs["24YE"]["associates"], D("1"))
# 24YE 258,553 - 25FY 亏损 6,854 - 25FY 减值 18,779 = 232,920（精确闭合 0.00 残差！）
check("25YE associates exact bridge", bs["24YE"]["associates"] - D("6854") - D("18779"), bs["25YE"]["associates"])
# 25YE 232,920 - 26H1 亏损 6,307 = 226,613（精确闭合 0.00 残差！）
check("26H1 associates exact bridge", bs["25YE"]["associates"] - D("6307"), bs["26H1"]["associates"])

assoc_cost_total = D("24292") + D("552004")  # 22YE 结余 + 23FY 新增（近似投入总额，未计 22FY 前少量微额亏损 1,288）
assoc_cost_gross = assoc_cost_total + D("1288")  # 含 22FY 亏损
assoc_cum_loss_23_26h1 = D("38722") + D("123585") + D("6854") + D("6307")
assoc_cum_imp_24_25 = D("155437") + D("18779")
assoc_drawdown_pct = (D("1") - bs["26H1"]["associates"] / assoc_cost_gross) * D("100")

# 合约负债（储值卡负浮存金）演进（22YE -> 26H1）
cl_prepaid_24ye = D("187965")
cl_prepaid_25ye = D("167646")
cl_26h1_drop = bs["26H1"]["contract_liab"] - bs["25YE"]["contract_liab"]
check("25YE contract liab breakdown sum", D("167646") + D("7090") + D("12164") + D("10970"), bs["25YE"]["contract_liab"])
check("24YE contract liab breakdown sum", D("187965") + D("7794") + D("12759") + D("14013"), bs["24YE"]["contract_liab"])

# 拨备（诉讼 + 复原成本）与受限资金
prov_24ye = bs["24YE"]["prov_c"] + bs["24YE"]["prov_nc"]
prov_25ye = bs["25YE"]["prov_c"] + bs["25YE"]["prov_nc"]
prov_26h1 = bs["26H1"]["prov_c"] + bs["26H1"]["prov_nc"]
check("25FY provisions bridge", prov_24ye + D("3204") + D("412") - D("9794"), prov_25ye)
check("24FY provisions bridge", D("23741") + D("5599") + D("1559") - D("9707"), prov_24ye)
check("26H1 provisions surge vs 25YE", prov_26h1 - prov_25ye, D("5336"))

# 受限存款演进（主因法律纠纷）
restricted_series = {"22YE": "995", "23YE": "0", "24YE": "655", "25H1": "6126", "25YE": "10194", "26H1": "9373"}
capital_commitments_26h1 = D("13159")  # 26IR Note 19

# =====================================================================
# 5. IFRS 16 租赁负债到期结构、现金流与闭店损益三件套
# =====================================================================
lease_mat_25ye_undisc = {
    "within_1y": D("261889"),
    "y1_to_y2": D("404526"),
    "y2_to_y5": D("422390"),
    "over_5y": D("11397"),
}
lease_mat_25ye_disc = {
    "within_1y": D("243731"),
    "y1_to_y2": D("383429"),
    "y2_to_y5": D("390630"),
    "over_5y": D("10436"),
}
check("25YE undiscounted lease sum", sum(lease_mat_25ye_undisc.values()), D("1100202"))
check("25YE discounted lease sum", sum(lease_mat_25ye_disc.values()), bs["25YE"]["lease_c"] + bs["25YE"]["lease_nc"])
lease_interest_gap_25ye = D("1100202") - D("1028226")  # 71,976 kRMB 隐含未来利息
# 25YE 租赁负债平均隐含利率（粗估 = FY25 租赁利息 / 期初期末均值）
avg_lease_25 = (D("1398892") + D("1028226")) / D("2")
implied_ibr_25 = D("38779") / avg_lease_25 * D("100")

# 26H1 租赁负债对账（Note 9a / BS）
lease_26h1_tot = bs["26H1"]["lease_c"] + bs["26H1"]["lease_nc"]
lease_rou_gap_26h1 = lease_26h1_tot - bs["26H1"]["rou"]  # 133,743 kRMB 负缺口！
check("26H1 lease - ROU gap", lease_rou_gap_26h1, D("133743"))

# Note 18(c) FY23-FY25 租约变动闭合校验
check("FY23 lease roll", D("1422298") - D("451645") + D("38") + D("64797") + D("806666") - D("71666"), D("1770488"))
check("FY24 lease roll", D("1770488") - D("418246") + D("67235") + D("350374") - D("370959"), D("1398892"))
check("FY25 lease roll", D("1398892") - D("289545") + D("38779") + D("126748") - D("246648"), D("1028226"))

# 租约押金总计（26H1 = 非流动 108,327 + 流动 17,782）
deposits_24ye = bs["24YE"]["rental_deposits_nc"] + D("69257")
deposits_25ye = bs["25YE"]["rental_deposits_nc"] + D("36663")
deposits_26h1 = bs["26H1"]["rental_deposits_nc"] + D("17782")
check("26H1 total rental deposits", deposits_26h1, D("126109"))

# 闭店损益三件套（24AR / 25AR Note 6e & 26IR Note 6d）
closure_items = {
    "FY24": {"ppe_disp_loss": D("85324"), "store_closure_loss": D("8826"), "rou_disp_gain": D("-44866")},
    "FY25": {"ppe_disp_loss": D("75618"), "store_closure_loss": D("4553"), "rou_disp_gain": D("-28784")},
    "25H1": {"ppe_disp_loss": D("26689"), "store_closure_loss": D("7838"), "rou_disp_gain": D("-12767")},
    "26H1": {"ppe_disp_loss": D("11395"), "store_closure_loss": D("6971"), "rou_disp_gain": D("-12725")},
}
for p, c in closure_items.items():
    c["net_closure_impact"] = str(c["ppe_disp_loss"] + c["store_closure_loss"] + c["rou_disp_gain"])
    for k in ["ppe_disp_loss", "store_closure_loss", "rou_disp_gain"]:
        c[k] = str(c[k])
check_true("26H1 store_closure_loss > FY25 full year", D(closure_items["26H1"]["store_closure_loss"]) > D(closure_items["FY25"]["store_closure_loss"]))

# 年度租赁总现金流出（Note 18d / 26IR Note 9a）
lease_cash_outflow = {
    "FY22": {"op": D("113024"), "fin": D("479129"), "tot": D("592153")},
    "FY23": {"op": D("175126"), "fin": D("451645"), "tot": D("626771")},
    "FY24": {"op": D("164357"), "fin": D("418246"), "tot": D("582603")},
    "FY25": {"op": D("139810"), "fin": D("289545"), "tot": D("429355")},
    "25H1": {"op": D("47959"), "fin": D("162571"), "tot": D("210530")},  # Note 9a 口径（仅门店租约可变+其他）
    "26H1": {"op": D("44945"), "fin": D("144612"), "tot": D("189557")},
}
for p, l in lease_cash_outflow.items():
    check(f"{p} lease cash outflow sum", l["op"] + l["fin"], l["tot"])

# =====================================================================
# 6. 烟蒂股严苛清算折价模型（26H1 截面，双方法交叉验证，严防重复扣减）
# =====================================================================
# 资产拆分（千元，确保加总严格等于 26H1 总资产 5,021,497 - 等等先校验 TA = NCA 2,125,810 + CA 2,792,857 = 4,918,667）
assets_26h1 = [
    ("CCE（现金及现金等价物）", D("423589"), D("1.00"), D("1.00"), D("1.00")),
    ("美元定期存款（未对冲 USD）", D("1979998"), D("0.92"), D("1.00"), D("1.00")),  # 保守档模拟人民币升值 8% 至 6.17
    ("中行 L2 结构性存款", D("100041"), D("0.98"), D("1.00"), D("1.00")),
    ("L3 非上市股权投资", D("3905"), D("0.00"), D("0.20"), D("0.50")),
    ("受限制银行存款（涉诉冻结）", D("9373"), D("0.00"), D("0.30"), D("0.60")),
    ("应收利息（附注 13）", D("24568"), D("0.95"), D("1.00"), D("1.00")),
    ("贸易及其他应收（除 VAT/利息/押金/退税）", D("49991"), D("0.50"), D("0.70"), D("0.85")),  # 43,445 + 6,546
    ("可退回所得税（附注 13）", D("2253"), D("0.50"), D("0.80"), D("1.00")),
    ("存货（原料/包材/瓶装）", D("110981"), D("0.20"), D("0.40"), D("0.60")),
    ("预付款项（流动）", D("25643"), D("0.00"), D("0.20"), D("0.40")),
    ("可收回进项增值税（流动+非流动）", D("344617"), D("0.00"), D("0.15"), D("0.35")),  # 44,733 + 299,884
    ("联营公司权益（乐乐茶等）", D("226613"), D("0.10"), D("0.30"), D("0.50")),
    ("物业及设备（装修/厨房设备）", D("758116"), D("0.00"), D("0.05"), D("0.15")),
    ("其他非流动预付设备及杂项", D("941"), D("0.00"), D("0.10"), D("0.30")),  # 808 + 133
    ("使用权资产（ROU）", D("698846"), D("0.00"), D("0.00"), D("0.00")),
    ("无形资产与递延税项资产（DTA）", D("33083"), D("0.00"), D("0.00"), D("0.00")),  # 17 + 33,066
]
rental_deposits_item = ("租赁押金（流动+非流动）", D("126109"))
sum_assets_excl_dep = sum(a[1] for a in assets_26h1)
check("26H1 liquidation asset breakdown == Total Assets", sum_assets_excl_dep + rental_deposits_item[1], D(bs_metrics["26H1"]["total_assets_k"]))

# 分项内部勾稽
check("Trade+Other rec excl VAT/int/dep/tax", D("43445") + D("6546"), D("49991"))
check("26H1 Note 13 total check", D("43445") + D("44733") + D("2253") + D("24568") + D("17782") + D("6546"), bs["26H1"]["trade_other_rec"])

# 额外清算费用假设（非表内，千元）
# 4,176 名全职员工法定经济补偿金估算（按平均月薪估算，保守 120M / 基准 90M / 乐观 60M）
severance_k = {"conservative": D("120000"), "base": D("90000"), "optimistic": D("60000")}
# 清算管理/律师/审计/拆除清理杂费（拨备已含部分复原成本，此处列增量费用）
winddown_fee_k = {"conservative": D("35000"), "base": D("25000"), "optimistic": D("15000")}

# 非租赁刚性负债（100% 刚性赔付）
non_lease_liab_k = D(bs_metrics["26H1"]["total_liab_k"]) - lease_26h1_tot
check("non_lease_liab == 628,277 kRMB", non_lease_liab_k, D("628277"))

scen_idx = {"conservative": 2, "base": 3, "optimistic": 4}

# 方法 1：会计极严法（扣光 100% 表内 14.61 亿全部负债，含全额 IFRS 16 租赁负债 8.33 亿；押金可回收 0% / 20% / 40%）
dep_rec_m1 = {"conservative": D("0.00"), "base": D("0.20"), "optimistic": D("0.40")}
# 方法 2：中国商业实务解约法（不重复扣多年剩余租金 8.33 亿，改为：没收 100% 押金 1.26 亿 + 额外提前解约违约金 = 租约负债 × 35%/20%/10%）
break_penalty_pct_m2 = {"conservative": D("0.35"), "base": D("0.20"), "optimistic": D("0.10")}

liq_results = {"method1_accounting_strict": {}, "method2_commercial_break": {}}
for scen, idx in scen_idx.items():
    gross_rec_excl_dep = sum(a[1] * a[idx] for a in assets_26h1)
    # 方法 1
    dep_rec = rental_deposits_item[1] * dep_rec_m1[scen]
    gross_m1 = gross_rec_excl_dep + dep_rec
    net_m1 = gross_m1 - D(bs_metrics["26H1"]["total_liab_k"]) - severance_k[scen] - winddown_fee_k[scen]
    ps_ex_tr_cny_m1 = net_m1 * K / ex_tr_shares
    ps_ex_tr_hkd_m1 = ps_ex_tr_cny_m1 / fx_hkd_cny
    ps_full_hkd_m1 = (net_m1 * K / total_shares) / fx_hkd_cny
    liq_results["method1_accounting_strict"][scen] = {
        "gross_recovery_k": q2(gross_m1),
        "gross_recovery_yi": q2(to_yi(gross_m1)),
        "total_liab_deduct_k": str(bs_metrics["26H1"]["total_liab_k"]),
        "severance_k": str(severance_k[scen]),
        "winddown_fee_k": str(winddown_fee_k[scen]),
        "net_liq_value_k": q2(net_m1),
        "net_liq_value_yi": q2(to_yi(net_m1)),
        "ps_ex_tr_cny": q4(ps_ex_tr_cny_m1),
        "ps_ex_tr_hkd": q3(ps_ex_tr_hkd_m1),
        "ps_full_hkd": q3(ps_full_hkd_m1),
        "vs_price_pct": q2((ps_ex_tr_hkd_m1 / close_hkd - D("1")) * D("100")),
    }
    # 方法 2（没收押金 100% -> 押金计入回收=0；额外赔付租约负债×35%/20%/10%，不再扣 8.33 亿表内租赁负债）
    penalty_m2 = lease_26h1_tot * break_penalty_pct_m2[scen]
    net_m2 = gross_rec_excl_dep - non_lease_liab_k - penalty_m2 - severance_k[scen] - winddown_fee_k[scen]
    ps_ex_tr_cny_m2 = net_m2 * K / ex_tr_shares
    ps_ex_tr_hkd_m2 = ps_ex_tr_cny_m2 / fx_hkd_cny
    ps_full_hkd_m2 = (net_m2 * K / total_shares) / fx_hkd_cny
    liq_results["method2_commercial_break"][scen] = {
        "gross_recovery_excl_dep_k": q2(gross_rec_excl_dep),
        "gross_recovery_yi": q2(to_yi(gross_rec_excl_dep)),
        "non_lease_liab_k": str(non_lease_liab_k),
        "deposit_forfeited_k": str(rental_deposits_item[1]),
        "extra_lease_penalty_pct": q2(break_penalty_pct_m2[scen] * D("100")),
        "extra_lease_penalty_k": q2(penalty_m2),
        "severance_k": str(severance_k[scen]),
        "winddown_fee_k": str(winddown_fee_k[scen]),
        "net_liq_value_k": q2(net_m2),
        "net_liq_value_yi": q2(to_yi(net_m2)),
        "ps_ex_tr_cny": q4(ps_ex_tr_cny_m2),
        "ps_ex_tr_hkd": q3(ps_ex_tr_hkd_m2),
        "ps_full_hkd": q3(ps_full_hkd_m2),
        "vs_price_pct": q2((ps_ex_tr_hkd_m2 / close_hkd - D("1")) * D("100")),
    }

# =====================================================================
# 7. FY22–26H1（含 24H2/25H2 倒算与 TTM）完整现金流 + 26H1 收息破案 + 现金桥接
# =====================================================================
cf = {
    "FY22": {"ocf": D("306628"), "capex": D("448316"), "lease_fin": D("479129"), "loan_int": D("0"), "td_int_cash": None},
    "FY23": {"ocf": D("828490"), "capex": D("540923"), "lease_fin": D("451645"), "loan_int": D("0"), "td_int_cash": None},
    "FY24": {"ocf": D("201606"), "capex": D("299703"), "lease_fin": D("418246"), "loan_int": D("69"), "td_int_cash": D("105084")},
    "24H1": {"ocf": D("103791"), "capex": D("217273"), "lease_fin": D("236804"), "loan_int": D("0"), "td_int_cash": None},
    "FY25": {"ocf": D("273629"), "capex": D("79359"), "lease_fin": D("289545"), "loan_int": D("701"), "td_int_cash": D("111794")},
    "25H1": {"ocf": D("138165"), "capex": D("6497"), "lease_fin": D("162571"), "loan_int": D("622"), "td_int_cash": None},
    "26H1": {"ocf": D("60696"), "capex": D("52465"), "lease_fin": D("144612"), "loan_int": D("0"), "td_int_cash": None},
}
# 倒算 24H2 / 25H2 / TTM
for k in ["ocf", "capex", "lease_fin", "loan_int"]:
    cf.setdefault("24H2", {})[k] = cf["FY24"][k] - cf["24H1"][k]
    cf.setdefault("25H2", {})[k] = cf["FY25"][k] - cf["25H1"][k]
    cf.setdefault("TTM", {})[k] = cf["FY25"][k] - cf["25H1"][k] + cf["26H1"][k]
cf["24H2"]["td_int_cash"] = None
cf["25H2"]["td_int_cash"] = None
cf["TTM"]["td_int_cash"] = None

fcfe_table = {}
for p in ["FY22", "FY23", "24H1", "24H2", "FY24", "25H1", "25H2", "FY25", "26H1", "TTM"]:
    row = cf[p]
    strict = row["ocf"] - row["capex"] - row["lease_fin"] - row["loan_int"]
    with_int = strict + row["td_int_cash"] if row["td_int_cash"] is not None else None
    fcfe_table[p] = {
        "ocf_k": str(row["ocf"]),
        "capex_k": str(row["capex"]),
        "lease_fin_k": str(row["lease_fin"]),
        "loan_int_k": str(row["loan_int"]),
        "strict_fcfe_k": str(strict),
        "strict_fcfe_yi": q2(to_yi(strict)),
        "td_int_cash_k": str(row["td_int_cash"]) if row["td_int_cash"] is not None else None,
        "fcfe_with_int_k": str(with_int) if with_int is not None else None,
        "fcfe_with_int_yi": q2(to_yi(with_int)) if with_int is not None else None,
    }

check("FY24+25 strict check vs setup", D(fcfe_table["26H1"]["strict_fcfe_k"]), D("-136381"))
check("TTM strict FCFE == setup -200,832 kRMB", D(fcfe_table["TTM"]["strict_fcfe_k"]), D(setup_data["true_fcfe"]["TTM_strict_k"]))

# 间接法营运资本变动（23AR/24AR/25AR Note 18b，千元）
wc_annual = {
    "FY22": {"inv": D("46329"), "rec_prep_dep": D("34602"), "pay_prov": D("-127336"), "cl": D("-387"), "restr": D("-613")},
    "FY23": {"inv": D("-21669"), "rec_prep_dep": D("-69900"), "pay_prov": D("148821"), "cl": D("40135"), "restr": D("995")},
    "FY24": {"inv": D("17723"), "rec_prep_dep": D("-67053"), "pay_prov": D("-22856"), "cl": D("-35273"), "restr": D("-655")},
    "FY25": {"inv": D("10316"), "rec_prep_dep": D("13012"), "pay_prov": D("-78000"), "cl": D("-24661"), "restr": D("-9538")},
}
for p, w in wc_annual.items():
    tot_wc = sum(w.values())
    w["total_wc_k"] = str(tot_wc)
    ocf_ex_wc = cf[p]["ocf"] - tot_wc
    w["ocf_ex_wc_k"] = str(ocf_ex_wc)
    w["ocf_ex_wc_yi"] = q2(to_yi(ocf_ex_wc))
    w["strict_fcfe_ex_wc_yi"] = q2(to_yi(ocf_ex_wc - cf[p]["capex"] - cf[p]["lease_fin"] - cf[p]["loan_int"]))
    for k in ["inv", "rec_prep_dep", "pay_prov", "cl", "restr"]:
        w[k] = str(w[k])

# 校验 25AR/24AR/23AR 经营所得现金 = OCF + tax_paid - tax_refund
check("FY22 ops cash", cf["FY22"]["ocf"] + D("1314") - D("1545"), D("306397"))
check("FY23 ops cash", cf["FY23"]["ocf"] + D("1485") - D("826"), D("829149"))
check("FY24 ops cash", cf["FY24"]["ocf"] + D("3134") - D("2299"), D("202441"))
check("FY25 ops cash", cf["FY25"]["ocf"] + D("1183") - D("5"), D("274807"))
check("25H1 ops cash", cf["25H1"]["ocf"] + D("484"), D("138649"))
check("26H1 ops cash", cf["26H1"]["ocf"] + D("3930"), D("64626"))

# 破案：26H1 隐含收息与 25YE -> 26H1 Tier B 现金零残差桥接（2,657,677 -> 2,503,628，净减 -154,049 kRMB）
tier_b_delta_26h1 = D(bs_metrics["26H1"]["tier_b_net_cash_k"]) - D(bs_metrics["25YE"]["tier_b_net_cash_k"])
check("26H1 Tier B delta", tier_b_delta_26h1, D("-154049"))

# 现金流口径：
cf_net_td_fa_26h1 = (D("281720") - D("120000")) + (D("1053481") - D("2233472"))
bs_chg_td_cd_l2_26h1 = (D("1979998") + D("100041")) - (D("832540") + D("240000"))
# 非本金变动（= 隐含利息/理财兑付现金流入 + 非 CCE 汇兑差额 + FVTPL 公允变动）
non_principal_td_fa_26h1 = cf_net_td_fa_26h1 + bs_chg_td_cd_l2_26h1
check("26H1 non_principal_td_fa == -10,772 kRMB", non_principal_td_fa_26h1, D("-10772"))

# 精确零残差桥接校验：
other_inv_26h1 = D("507") + D("237") - D("578")  # 出售PPE + 拨备净回收 - 利息税 = +166
repurchase_26h1 = D("-5511")
cce_fx_26h1 = D("-1551")
bridge_sum = D(fcfe_table["26H1"]["strict_fcfe_k"]) + other_inv_26h1 + repurchase_26h1 + cce_fx_26h1 + non_principal_td_fa_26h1
check("26H1 Tier B EXACT zero-residual bridge", bridge_sum, tier_b_delta_26h1)

# 归因拆解非本金变动 -10,772：
oci_fx_non_cce_est = D("-67977") - cce_fx_26h1  # -66,426 kRMB
fvtpl_fv_26h1 = D("41")
implied_interest_and_wmp_gain_26h1 = non_principal_td_fa_26h1 - oci_fx_non_cce_est - fvtpl_fv_26h1  # +55,613 kRMB
# 与 P&L 利息收入 (44,051) + 应收利息减少 (30,450-24,568=5,882) - 租约押金息估算 (~2,183) 对比：
pnl_plus_rec_int_gross = D("44051") + (D("30450") - D("24568"))  # 49,933 kRMB（含约 2M 押金非现金息）
pnl_plus_rec_int_net = pnl_plus_rec_int_gross - D("578")        # 49,355 kRMB（税后总利息参考）
# 残差 55,613 - 49,933 = +5,680（约等于到期 CD/理财累计利息跨期释放或境外银行汇率差异）
implied_fcfe_with_int_26h1 = D(fcfe_table["26H1"]["strict_fcfe_k"]) + (pnl_plus_rec_int_gross - D("2183")) - D("578")

# 校核 25H1 亦同样把 CD/定存利息打包进 Proceeds of FA/TD：
cf_net_td_fa_25h1 = (D("1383498") - D("1163076")) + D("33191")
bs_chg_td_cd_fvtpl_25h1 = (D("1604514") + D("340000") + D("3905")) - (D("1705088") + D("410000") + D("38803"))
non_principal_25h1 = cf_net_td_fa_25h1 + bs_chg_td_cd_fvtpl_25h1
check("25H1 bundled gain/FX == +48,141 kRMB", non_principal_25h1, D("48141"))

# 校准版矩阵 B（2026H2–2028E，2.5 年；起始 Tier B 25.04 亿元；加入 USD/CNY 汇率中性 vs 升值 -5.3% 对比锚）
start_tier_b_yi = to_yi(D(bs_metrics["26H1"]["tier_b_net_cash_k"]))
lease_static_yi = to_yi(lease_26h1_tot)
mcap_ex_tr_cny_yi = mcap_ex_tr_cny_k / D("100000")
fcf_cases = [D("0.5"), D("-0.5"), D("-1.75"), D("-3.0")]  # 含息扣租：修复 / 轻失血 / 26H1 含息年化锚 / 恶化失血
rep_cases = [D("0.0"), D("0.5"), D("1.0")]  # 年度回购（亿元）
matrix_b = {}
for fcf in fcf_cases:
    r_map = {}
    for rep in rep_cases:
        end_cash = start_tier_b_yi + (fcf - rep) * D("2.5")
        end_net_lease = end_cash - lease_static_yi
        mcap_to_cash = mcap_ex_tr_cny_yi / end_cash
        r_map[f"{rep}亿/年"] = {
            "end_cash_yi": q2(end_cash),
            "end_net_after_lease_yi": q2(end_net_lease),
            "mcap_to_end_cash": f"{q2(mcap_to_cash)}×",
        }
    matrix_b[f"{fcf}亿/年"] = r_map

# 额外：26H1 严格含息年化失血速率下的理论现金耗尽年限
ann_burn_with_int_26h1 = abs(implied_fcfe_with_int_26h1) * D("2")
ann_burn_strict_26h1 = abs(D(fcfe_table["26H1"]["strict_fcfe_k"])) * D("2")
runway_years_with_int = D(bs_metrics["26H1"]["tier_b_net_cash_k"]) / ann_burn_with_int_26h1
runway_years_strict = D(bs_metrics["26H1"]["tier_b_net_cash_k"]) / ann_burn_strict_26h1
# 扣光表内全部负债后净现金 1,042.76M 在 26H1 含息失血速率下的安全垫寿命：
net_pad_years_with_int = D(bs_metrics["26H1"]["net_cash_after_all_liab_tier_b_k"]) / ann_burn_with_int_26h1

# =====================================================================
# 汇总落盘 JSON
# =====================================================================
output = {
    "meta": {
        "company": "奈雪的茶控股有限公司 (02150.HK)",
        "chapter": "第 2 章：“24 亿零债现金 vs 10 亿市值”家底穿透、IFRS 16 租赁负担与真实烧钱速率审计",
        "as_of_market": "2026-12-18",
        "close_hkd": str(close_hkd),
        "fx_hkd_cny": str(fx_hkd_cny),
        "fx_usd_cny": str(fx_usd_cny),
        "total_shares": str(total_shares),
        "treasury_shares": str(treasury_shares),
        "ex_treasury_shares": str(ex_tr_shares),
        "mcap_ex_tr_hkd_yi": q4(mcap_ex_tr_hkd_yi),
        "mcap_ex_tr_cny_yi": q4(mcap_ex_tr_cny_yi),
    },
    "assertions_summary": {
        "total": len(assertions),
        "passed": sum(1 for a in assertions if a["passed"]),
        "failed": sum(1 for a in assertions if not a["passed"]),
    },
    "balance_sheet_multi_period": bs_metrics,
    "fy21_summary_totals": {k: str(v) for k, v in fy21_summary.items()},
    "ipo_proceeds": {
        "total_net_hkd_m": str(ipo_net_hkd_m),
        "unutilized_24ye_hkd_m": "1203.5",
        "unutilized_25ye_hkd_m": "1022.8",
        "unutilized_26h1_hkd_m": str(ipo_unutil_26h1_hkd_m),
        "unutilized_26h1_cny_yi": q2(to_yi(ipo_unutil_26h1_cny_k)),
        "pct_of_tier_b_cash": q2(ipo_pct_of_tier_b),
        "pct_of_ex_tr_mcap": q2(ipo_pct_of_mcap),
        "expected_full_use": "2026-12",
        "note_25ar_typo": "25AR p.35 printed HK$482.2M for tech actual use (vs HK$484.2M in 24AR/26IR), unutilized balance is 0 in all reports.",
    },
    "holdco_vs_onshore": {
        "holdco_series": holdco_summary,
        "prc_cce_25ye_k": str(prc_cce_25ye),
        "offshore_cce_25ye_k": str(offshore_cce_25ye),
        "prc_cce_26h1_k": str(prc_cce_26h1),
        "offshore_cce_26h1_k": str(offshore_cce_26h1),
        "est_onshore_cash_26h1_k": str(est_onshore_cash_26h1),
        "onshore_coverage_of_all_liab_pct": q2(onshore_coverage_all_liab),
        "usd_ccetd_25ye_k": str(usd_ccetd_25ye),
        "usd_ccetd_25ye_pct": q2(usd_ccetd_25ye_pct),
        "usd_td_26h1_k": str(usd_td_26h1),
        "usd_td_26h1_usd_m": q2(usd_td_26h1_in_usd_m),
    },
    "interest_fx_sensitivity_4x4": {
        "implied_bank_yield_26h1_pct": q2(implied_yield_26h1),
        "official_100bp_25ye_k": str(official_100bp_25ye),
        "actual_100bp_26h1_tier_a_k": q2(actual_100bp_26h1_all_tier_a),
        "matrix": fx_rate_matrix,
    },
    "non_cash_red_flags": {
        "vat_recoverable": {p: {k: str(v) for k, v in d.items()} for p, d in vat_series.items()},
        "vat_26h1_chg_k": str(vat_26h1_chg),
        "vat_pct_of_equity_attr": q2(vat_pct_of_attr_eq),
        "associates_lelecha": {
            "gross_cost_approx_k": str(assoc_cost_gross),
            "cum_equity_loss_23_26h1_k": str(assoc_cum_loss_23_26h1),
            "cum_impairment_24_25_k": str(assoc_cum_imp_24_25),
            "carrying_26h1_k": str(bs["26H1"]["associates"]),
            "value_destruction_pct": q2(assoc_drawdown_pct),
        },
        "contract_liabilities_26h1_drop_k": str(cl_26h1_drop),
        "provisions_total": {"24YE": str(prov_24ye), "25YE": str(prov_25ye), "26H1": str(prov_26h1)},
        "restricted_deposits_series": restricted_series,
        "capital_commitments_26h1_k": str(capital_commitments_26h1),
    },
    "leases_and_closures": {
        "lease_maturity_25ye_undiscounted_k": {k: str(v) for k, v in lease_mat_25ye_undisc.items()},
        "lease_maturity_25ye_discounted_k": {k: str(v) for k, v in lease_mat_25ye_disc.items()},
        "lease_interest_gap_25ye_k": str(lease_interest_gap_25ye),
        "implied_ibr_25_pct": q2(implied_ibr_25),
        "lease_minus_rou_26h1_k": str(lease_rou_gap_26h1),
        "rental_deposits_k": {"24YE": str(deposits_24ye), "25YE": str(deposits_25ye), "26H1": str(deposits_26h1)},
        "closure_items": closure_items,
        "lease_cash_outflow": {p: {k: str(v) for k, v in d.items()} for p, d in lease_cash_outflow.items()},
    },
    "liquidation_valuation_26h1": liq_results,
    "cash_flow_and_fcfe": {
        "fcfe_table": fcfe_table,
        "working_capital_annual": wc_annual,
        "tier_b_bridge_26h1": {
            "start_25ye_k": str(bs_metrics["25YE"]["tier_b_net_cash_k"]),
            "end_26h1_k": str(bs_metrics["26H1"]["tier_b_net_cash_k"]),
            "delta_k": str(tier_b_delta_26h1),
            "strict_fcfe_k": fcfe_table["26H1"]["strict_fcfe_k"],
            "other_inv_items_k": str(other_inv_26h1),
            "share_repurchase_k": str(repurchase_26h1),
            "cce_fx_k": str(cce_fx_26h1),
            "non_principal_td_fa_k": str(non_principal_td_fa_26h1),
            "implied_int_and_wmp_gain_k": str(implied_interest_and_wmp_gain_26h1),
            "pnl_plus_rec_int_gross_k": str(pnl_plus_rec_int_gross),
            "pnl_plus_rec_int_net_tax_k": str(pnl_plus_rec_int_net),
            "implied_fcfe_with_int_26h1_k": str(implied_fcfe_with_int_26h1),
            "implied_fcfe_with_int_26h1_yi": q2(to_yi(implied_fcfe_with_int_26h1)),
            "bridge_residual_k": "0",
        },
        "cash_runway": {
            "ann_burn_strict_yi": q2(to_yi(ann_burn_strict_26h1)),
            "ann_burn_with_int_yi": q2(to_yi(ann_burn_with_int_26h1)),
            "tier_b_years_strict": q2(runway_years_strict),
            "tier_b_years_with_int": q2(runway_years_with_int),
            "net_after_all_liab_years_with_int": q2(net_pad_years_with_int),
        },
        "matrix_b_2026h2_2028e": matrix_b,
    },
    "assertions": assertions,
}

out_path = RAW_DIR / "奈雪的茶_净现金家底与烧钱速率复算_20261219.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"PASSED {output['assertions_summary']['passed']} / {output['assertions_summary']['total']} assertions (failed={output['assertions_summary']['failed']})")
print("Wrote:", out_path)
print("--- KEY HIGHLIGHTS ---")
print("IPO unutil 26H1:", ipo_unutil_26h1_hkd_m, "HKD M =", q2(to_yi(ipo_unutil_26h1_cny_k)), "CNY yi =", q2(ipo_pct_of_tier_b), "% of Tier B")
print("HoldCo 25YE cash:", holdco_summary["25YE"]["holdco_cash_yi"], "yi (", holdco_summary["25YE"]["holdco_share_of_tier_a_pct"], "% of Tier A)")
print("Implied bank yield 26H1:", q2(implied_yield_26h1), "%")
print("26H1 VAT total:", vat_26h1_tot, "kRMB (", q2(vat_pct_of_attr_eq), "% of equity)")
print("Lelecha drawdown:", q2(assoc_drawdown_pct), "%")
print("Method 1 strict liquidation (HKD/sh ex-tr):", {k: v["ps_ex_tr_hkd"] for k, v in liq_results["method1_accounting_strict"].items()})
print("Method 2 commercial break (HKD/sh ex-tr):", {k: v["ps_ex_tr_hkd"] for k, v in liq_results["method2_commercial_break"].items()})
print("26H1 implied FCFE with int:", q2(to_yi(implied_fcfe_with_int_26h1)), "yi (annualized burn:", q2(to_yi(ann_burn_with_int_26h1)), "yi/yr)")
print("Tier B runway (with int / strict):", q2(runway_years_with_int), "/", q2(runway_years_strict), "years")
