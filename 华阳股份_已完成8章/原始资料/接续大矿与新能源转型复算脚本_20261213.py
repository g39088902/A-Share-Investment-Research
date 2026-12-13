# -*- coding: utf-8 -*-
"""华阳股份（600348）第 4 章「三大接续大矿与新能源新材料转型（百亿 Capex 与 ROIC 检验）」Decimal 复算脚本。
全部基础数据转录自 原始资料/ 与 原始资料/矿井与转型资料_20261213/ 内官方 CNINFO PDF 原件。
输出 接续大矿与新能源转型复算数据_20261213.json，并以 checks 列表实现零失败校验。
单位：底表输入除特别标注外均为元，输出补充亿元（YI）与万元（WAN）。
"""
import json
import os
from decimal import Decimal as D, getcontext, ROUND_HALF_UP

getcontext().prec = 40
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "接续大矿与新能源转型复算数据_20261213.json")
YI = D("1e8")
WAN = D("1e4")


def q(x, n="0.01"):
    return str(D(x).quantize(D(n), rounding=ROUND_HALF_UP))


def yi(x, n="0.01"):
    return q(D(x) / YI, n)


def wan(x, n="0.01"):
    return q(D(x) / WAN, n)


def pct(x, n="0.01"):
    return q(D(x) * D("100"), n)


checks = []


def chk(name, ok, detail=""):
    checks.append({"name": name, "pass": bool(ok), "detail": detail})


R = {"meta": {"stock": "600348.SH", "name": "华阳股份", "chapter": "第4章", "as_of": "2026-12-13", "share_price_anchor_20261207": "7.88", "ordinary_equity_26q3": "28168027723.93"}}

# ───────────────────────── A. 全集团 Capex 与长期资产台账（2021–2026Q3） ─────────────────────────
# 现金流量表：购建固定资产、无形资产和其他长期资产支付的现金 + 支付其他与投资活动有关的现金（七元采矿权分期）
CF_CAPEX = {
    "2021": {"capex_cf": D("1671053594.17"), "qiyuan_right_cf": D("477037300.00"), "ocf": D("8463875829.39")},
    "2022": {"capex_cf": D("4553529631.15"), "qiyuan_right_cf": D("477037300.00"), "ocf": D("9969906146.33")},
    "2023": {"capex_cf": D("6590578673.38"), "qiyuan_right_cf": D("477037300.00"), "ocf": D("6938127855.88")},
    "2024": {"capex_cf": D("13369534292.17"), "qiyuan_right_cf": D("477037300.00"), "ocf": D("3487608140.68")},
    "2025": {"capex_cf": D("6134825030.19"), "qiyuan_right_cf": D("477037300.00"), "ocf": D("3179188892.75")},
    "2026H1": {"capex_cf": D("2245140076.25"), "qiyuan_right_cf": D("0"), "ocf": D("699033787.62")},
    "2026Q1_3": {"capex_cf": D("3521161003.50"), "qiyuan_right_cf": D("0"), "ocf": D("2784760875.74")},
}

cf_summary = {}
cum_capex_cf_21_26q3 = D("0")
cum_all_capex_21_26q3 = D("0")
cum_ocf_21_26q3 = D("0")
for k, v in CF_CAPEX.items():
    tot_capex = v["capex_cf"] + v["qiyuan_right_cf"]
    fcf_before_perp = v["ocf"] - tot_capex
    cf_summary[k] = {
        "capex_cf_yi": yi(v["capex_cf"]),
        "qiyuan_right_cf_yi": yi(v["qiyuan_right_cf"]),
        "broad_capex_yi": yi(tot_capex),
        "ocf_yi": yi(v["ocf"]),
        "fcf_broad_before_perp_yi": yi(fcf_before_perp),
    }
    if k != "2026H1":
        cum_capex_cf_21_26q3 += v["capex_cf"]
        cum_all_capex_21_26q3 += tot_capex
        cum_ocf_21_26q3 += v["ocf"]

# 资产负债表三大长期资产 + 长期应付款（2024末 / 2025末 / 2026H1 / 2026Q3）
BS_LTA = {
    "2024": dict(fa=D("30004221704.24"), cip=D("14292635461.43"), ia=D("13208613116.63"), dev=D("50000000.00"), onca=D("5031538754.58"), ltp=D("609770295.01"), ta=D("80971454001.07")),
    "2025": dict(fa=D("36055456268.32"), cip=D("13473674731.76"), ia=D("13210116133.91"), dev=D("50000000.00"), onca=D("5696742190.26"), ltp=D("583146403.59"), ta=D("87404875347.09")),
    "2026H1": dict(fa=D("35185772328.38"), cip=D("15390834354.75"), ia=D("13053115761.76"), dev=D("50000000.00"), onca=D("5883666120.28"), ltp=D("543557439.88"), ta=D("87877236437.36")),
    "2026Q3": dict(fa=D("34856726354.92"), cip=D("16881144600.31"), ia=D("12976402518.37"), dev=D("50000000.00"), onca=D("5896927937.42"), ltp=D("550039976.02"), ta=D("90239081967.68")),
}

# 2025末 & 2026H1 在建工程全明细（来源：2025AR P149 & 2026H1 P107-108）
# category: mine_new(接续新矿), mine_old_rail(老矿技改与铁路), new_energy(新能源新材料), gas_power(煤层气电厂), misc(零星工程)
CIP_ITEMS = [
    ("新景矿525水平井巷技改", "mine_old_rail", D("144858793.51"), D("0"), D("198595925.83"), D("0")),
    ("新景矿420水平井巷技改", "mine_old_rail", D("0"), D("0"), D("0"), D("0")),  # 2025期初158,028,218.26，2025年内转固149,227,927.76+其他减少16,215,611.01清零
    ("阳泉热电2*660MW电厂项目", "gas_power", D("0"), D("0"), D("0"), D("0")),      # 2025期初5,386,493.09，2025年内转固124,035,864.97清零
    ("泊里500万吨技改工程", "mine_new", D("4343433810.29"), D("0"), D("4930258525.73"), D("0")),
    ("平舒风井工程", "mine_old_rail", D("471915497.36"), D("0"), D("471915497.36"), D("0")),
    ("一矿阎家庄分区工程", "mine_old_rail", D("1433733405.92"), D("0"), D("1444656019.03"), D("0")),
    ("钠离子电芯生产线", "new_energy", D("367275449.33"), D("0"), D("414308539.45"), D("0")),
    ("神堂嘴CNG项目工程", "gas_power", D("128972755.43"), D("0"), D("129158983.32"), D("0")),
    ("煤改气工程", "gas_power", D("46731733.99"), D("0"), D("46731733.99"), D("0")),
    ("翟下庄煤层气发电项目", "gas_power", D("1127091.48"), D("0"), D("1127091.48"), D("0")),
    ("甲醇项目工程", "gas_power", D("3718167.21"), D("3718167.21"), D("3718167.21"), D("3718167.21")),
    ("七元煤矿建设项目", "mine_new", D("1525953739.14"), D("0"), D("1671758489.75"), D("0")),
    ("平舒铁路专用线项目", "mine_old_rail", D("1089458821.47"), D("0"), D("1238623687.85"), D("0")),
    ("高效组件制造项目工程", "new_energy", D("428833050.04"), D("0"), D("435630536.22"), D("0")),
    ("纳米超纯碳项目", "new_energy", D("6611700.42"), D("0"), D("6320397.71"), D("0")),
    ("七元公司中心选煤厂", "mine_new", D("611938827.66"), D("0"), D("614438827.66"), D("0")),
    ("榆树坡通风立井项目", "mine_old_rail", D("11286735.80"), D("0"), D("15074193.75"), D("0")),
    ("千吨级高性能碳纤维一期", "new_energy", D("479539904.49"), D("0"), D("532370683.00"), D("0")),
    ("万吨级钠离子电池正负极材料生产线建设项目", "new_energy", D("316665582.28"), D("0"), D("320372700.38"), D("0")),
    ("平舒瓦斯发电厂烟气脱硝改造项目", "gas_power", D("5771570.62"), D("0"), D("5908363.07"), D("0")),
    ("零星工程", "misc", D("2066307748.09"), D("6741485.56"), D("2920325644.73"), D("6741485.56")),
]

# 注：2026H1 表期初合计为 13,484,134,384.53（同2025年末），但2026H1明细分项未再列“新景矿420水平（158,028,218.26）”和“阳泉热电2*660MW（5,386,493.09）”两行，二者期初合计 163,414,711.35，请看 2026H1 表期初数如何汇总
sum_25_gross = sum(x[2] for x in CIP_ITEMS)
sum_25_imp = sum(x[3] for x in CIP_ITEMS)
sum_25_net = sum_25_gross - sum_25_imp
chk("A1_2025末在建工程全明细账面原值闭合", sum_25_gross == D("13484134384.53"), f"calc={sum_25_gross}")
chk("A2_2025末在建工程全明细账面净值闭合", sum_25_net == BS_LTA["2025"]["cip"], f"calc={sum_25_net}")

sum_26h1_gross = sum(x[4] for x in CIP_ITEMS)
sum_26h1_imp = sum(x[5] for x in CIP_ITEMS)
sum_26h1_net = sum_26h1_gross - sum_26h1_imp
chk("A3_2026H1在建工程全明细账面原值闭合", sum_26h1_gross == D("15401294007.52"), f"calc={sum_26h1_gross}")
chk("A4_2026H1在建工程全明细账面净值闭合", sum_26h1_net == BS_LTA["2026H1"]["cip"], f"calc={sum_26h1_net}")

# 按板块汇总 2025末 & 2026H1 在建工程净值
cip_by_cat_25 = {}
cip_by_cat_26h1 = {}
for _, cat, g25, i25, g26, i26 in CIP_ITEMS:
    cip_by_cat_25[cat] = cip_by_cat_25.get(cat, D("0")) + (g25 - i25)
    cip_by_cat_26h1[cat] = cip_by_cat_26h1.get(cat, D("0")) + (g26 - i26)

# 重要在建工程表（2026H1 p108 7项）校验
CIP_MAJOR_26H1 = [
    ("新景矿525水平井巷技改", D("2000000000.00"), D("144858793.51"), D("53737132.32"), D("0"), D("198595925.83")),
    ("泊里500万吨技改工程", D("9042356999.34"), D("4343433810.29"), D("586824715.44"), D("0"), D("4930258525.73")),
    ("平舒风井工程", D("1455159200.00"), D("471915497.36"), D("0"), D("0"), D("471915497.36")),
    ("一矿阎家庄分区工程", D("1700000000.00"), D("1433733405.92"), D("10922613.11"), D("0"), D("1444656019.03")),
    ("七元煤矿建设项目", D("8281440300.00"), D("1525953739.14"), D("145804750.61"), D("0"), D("1671758489.75")),
    ("平舒铁路专用线项目", D("1954784800.00"), D("1089458821.47"), D("149164866.38"), D("0"), D("1238623687.85")),
    ("高效组件制造项目工程", D("1097060729.85"), D("428833050.04"), D("6797486.18"), D("0"), D("435630536.22")),
]
chk("A5_2026H1重要在建工程7项期初+本期增加=期末闭合",
    sum(x[2] for x in CIP_MAJOR_26H1) == D("9438187117.73") and
    sum(x[3] for x in CIP_MAJOR_26H1) == D("953251564.04") and
    sum(x[5] for x in CIP_MAJOR_26H1) == D("10391438681.77"),
    f"end={sum(x[5] for x in CIP_MAJOR_26H1)}")

# 无形资产 2026H1 期末账面价值闭合
IA_26H1 = dict(
    land=D("1267838778.78"),
    mining=D("4740790188.95"),
    exploration=D("6800000000.00"),
    software=D("51678162.72"),
    emission=D("95747846.31"),
    knowhow=D("97060785.00"),
)
chk("A6_2026H1无形资产分项净值闭合", sum(IA_26H1.values()) == BS_LTA["2026H1"]["ia"], f"calc={sum(IA_26H1.values())}")

# 其他非流动资产 2025末 & 2026H1 闭合
ONCA_25 = dict(equip_pre=D("12759088.77"), land_pre=D("162801440.00"), vat_credit=D("641144848.17"), qiyuan_right=D("4862648435.96"), xinyang_rent=D("16000000.00"), emission_pre=D("1388377.36"))
ONCA_26H1 = dict(equip_pre=D("145569914.68"), land_pre=D("162801440.00"), vat_credit=D("702297952.28"), qiyuan_right=D("4855608435.96"), xinyang_rent=D("16000000.00"), emission_pre=D("1388377.36"))
chk("A7_2025末其他非流动资产分项净值零残差闭合",
    sum(ONCA_25.values()) == BS_LTA["2025"]["onca"],
    f"calc={sum(ONCA_25.values())}")
chk("A8_2026H1其他非流动资产分项净值零残差闭合", sum(ONCA_26H1.values()) == BS_LTA["2026H1"]["onca"], f"calc={sum(ONCA_26H1.values())}")

R["module_A_capex_and_lta"] = {
    "cf_capex_series": cf_summary,
    "cum_2021_2026Q3": {
        "capex_cf_yi": yi(cum_capex_cf_21_26q3),
        "broad_capex_incl_qiyuan_yi": yi(cum_all_capex_21_26q3),
        "ocf_yi": yi(cum_ocf_21_26q3),
        "cum_fcf_before_perp_yi": yi(cum_ocf_21_26q3 - cum_all_capex_21_26q3),
    },
    "bs_long_term_assets": {
        k: {kk: yi(vv) for kk, vv in v.items()} for k, v in BS_LTA.items()
    },
    "cip_by_category": {
        cat: {
            "2025_yi": yi(cip_by_cat_25[cat]),
            "2026H1_yi": yi(cip_by_cat_26h1[cat]),
            "2026H1_share_pct": pct(cip_by_cat_26h1[cat] / BS_LTA["2026H1"]["cip"]),
        }
        for cat in ["mine_new", "mine_old_rail", "new_energy", "gas_power", "misc"]
    },
    "intangibles_26h1_yi": {k: yi(v) for k, v in IA_26H1.items()},
    "onca_26h1_yi": {k: yi(v) for k, v in ONCA_26H1.items()},
    "qiyuan_right_share_of_onca_pct": pct(ONCA_26H1["qiyuan_right"] / BS_LTA["2026H1"]["onca"]),
}

# ───────────────────────── B. 七元矿全周期账本与采矿权表外分期债务重算 ─────────────────────────
qiyuan_right_total = D("12520973000.00")        # 125.20973 亿元
qiyuan_pre_paid = D("2499000000.00")            # 24.99 亿元（探矿权阶段）
qiyuan_post_total = D("10021973000.00")         # 100.21973 亿元（30期）
qiyuan_first_10y_ann = D("200637300.00")        # 首期20.06373亿分10年（2021-2030）
qiyuan_29y_ann = D("276400000.00")              # 其余29期（2021-2049）
qiyuan_ann_21_30 = qiyuan_first_10y_ann + qiyuan_29y_ann  # 477,037,300.00 元/年
qiyuan_paid_21_25 = qiyuan_ann_21_30 * D("5")   # 5年已付 2,385,186,500.00
qiyuan_paid_cum_26h1_reported = D("4884186500.00")  # 2026H1 p115披露 488,418.65万元

chk("B1_七元采矿权总价=探矿期+转采后分期",
    qiyuan_pre_paid + qiyuan_post_total == qiyuan_right_total and
    qiyuan_first_10y_ann * D("10") + qiyuan_29y_ann * D("29") == qiyuan_post_total,
    f"total={qiyuan_right_total}")
chk("B2_七元2026H1累计已付=24.99亿+5年年付4.770373亿",
    qiyuan_pre_paid + qiyuan_paid_21_25 == qiyuan_paid_cum_26h1_reported,
    f"calc={qiyuan_pre_paid + qiyuan_paid_21_25}")

qiyuan_remaining_26_49 = qiyuan_right_total - qiyuan_paid_cum_26h1_reported  # 76.367865亿 (2026-2030: 5*4.770373; 2031-2049: 19*2.764)
chk("B3_七元剩余未付76.37亿=2026-2030(5年)+2031-2049(19年)",
    qiyuan_ann_21_30 * D("5") + qiyuan_29y_ann * D("19") == qiyuan_remaining_26_49,
    f"rem={qiyuan_remaining_26_49}")

# 2027年底过户情景（假设2026与2027两年按期再缴 2 * 4.770373 = 9.540746 亿，过户日剩余未付 2028-2049 共22期 = 3*4.770373 + 19*2.764 = 66.827119亿）
qiyuan_paid_by_end27 = qiyuan_paid_cum_26h1_reported + qiyuan_ann_21_30 * D("2")
qiyuan_rem_cash_at_end27 = qiyuan_right_total - qiyuan_paid_by_end27
rem_schedule_end27 = [qiyuan_ann_21_30] * 3 + [qiyuan_29y_ann] * 19  # 2028-2030 (3y), 2031-2049 (19y)
chk("B4_2027年底过户时点剩余22期名义未付总额闭合",
    sum(rem_schedule_end27) == qiyuan_rem_cash_at_end27,
    f"rem27={qiyuan_rem_cash_at_end27}")

pv_scenarios = {}
qiyuan_reserves_rec = D("1048000000")  # 可采储量 10.48 亿吨（2025年报第1章已核）
qiyuan_reserves_geo = D("2025000000")  # 地质储量 20.25 亿吨
for r_str in ["0.030", "0.035", "0.045"]:
    r = D(r_str)
    pv = sum(cf / ((D("1") + r) ** (i + 1)) for i, cf in enumerate(rem_schedule_end27))
    unrecognized_fin = qiyuan_rem_cash_at_end27 - pv
    tot_capitalized_ia = qiyuan_paid_by_end27 + pv
    yr1_fin_exp = pv * r
    amort_per_ton_rec = tot_capitalized_ia / qiyuan_reserves_rec
    yr1_amort_at_500 = amort_per_ton_rec * D("5000000")
    pv_scenarios[f"rate_{pct(r,'0.1')}pct"] = {
        "discount_rate_pct": pct(r, "0.1"),
        "pv_lt_payable_yi": yi(pv),
        "unrecognized_fin_charge_yi": yi(unrecognized_fin),
        "intangible_asset_initial_yi": yi(tot_capitalized_ia),
        "yr1_imputed_fin_exp_yi": yi(yr1_fin_exp),
        "amort_per_ton_recoverable_yuan": q(amort_per_ton_rec),
        "yr1_amort_at_5mt_yi": yi(yr1_amort_at_500),
        "yr1_total_pl_hit_at_5mt_yi": yi(yr1_fin_exp + yr1_amort_at_500),
    }

# 七元矿建与转固账本
qiyuan_mine_budget = D("8281440300.00")
qiyuan_24_transfer = D("231273342.46")
qiyuan_25_transfer = D("4338731339.81")
qiyuan_26h1_cip = D("1671758489.75")
qiyuan_wash_26h1_cip = D("614438827.66")
qiyuan_tot_cip_26h1 = qiyuan_26h1_cip + qiyuan_wash_26h1_cip
qiyuan_25_cap_int = D("123360777.00")
qiyuan_26h1_cap_int = D("48320657.71")

R["module_B_qiyuan"] = {
    "mining_right_total_yi": yi(qiyuan_right_total),
    "paid_cum_26h1_yi": yi(qiyuan_paid_cum_26h1_reported),
    "remaining_nominal_26h1_yi": yi(qiyuan_remaining_26_49),
    "paid_by_end27_yi": yi(qiyuan_paid_by_end27),
    "remaining_nominal_end27_yi": yi(qiyuan_rem_cash_at_end27),
    "end27_transfer_ltp_pv_scenarios": pv_scenarios,
    "mine_construction": {
        "budget_yi": yi(qiyuan_mine_budget),
        "transferred_2024_2025_yi": yi(qiyuan_24_transfer + qiyuan_25_transfer),
        "cip_mine_26h1_yi": yi(qiyuan_26h1_cip),
        "cip_washplant_26h1_yi": yi(qiyuan_wash_26h1_cip),
        "cip_total_26h1_yi": yi(qiyuan_tot_cip_26h1),
        "cap_interest_2025_yi": yi(qiyuan_25_cap_int),
        "cap_interest_2026h1_yi": yi(qiyuan_26h1_cap_int),
        "guaranteed_loans_26h1_yi": yi(D("2441152200")+D("710000000")+D("987220800")+D("219800000")+D("554631000")),
        "net_profit_2025_wan": "788.16",
        "net_profit_2026h1_wan": "-6593.99",
    },
}

# ───────────────────────── C. 泊里矿预算调增与转固双冲击测算 ─────────────────────────
poli_budget_25 = D("6945319636.00")
poli_budget_26h1 = D("9042356999.34")
poli_budget_delta = poli_budget_26h1 - poli_budget_25
poli_cip_25 = D("4343433810.29")
poli_cip_26h1 = D("4930258525.73")
poli_cum_inv_25 = D("5551000000.00")
poli_cum_inv_26h1 = D("6495000000.00")
poli_rem_budget_from_cip = poli_budget_26h1 - poli_cip_26h1
poli_rem_budget_from_cum = poli_budget_26h1 - poli_cum_inv_26h1
poli_cap_int_25 = D("34602410.71")
poli_cap_int_26h1 = D("31006233.62")  # 半年化 6,201万
poli_loans_26h1 = D("2355190000.00") + D("131000000.00")  # 国开行23.55亿 + 中行1.31亿 = 24.86亿
poli_parent_or_26h1 = D("981495843.98")
poli_parent_or_bad_debt_26h1 = D("616653783.97")
poli_equity_ratio = D("0.70")

chk("C1_泊里26H1进度比例验证(49.30/90.42=54.52%)",
    q(poli_cip_26h1 / poli_budget_26h1 * D("100"), "0.01") == "54.52",
    f"pct={pct(poli_cip_26h1 / poli_budget_26h1)}")
chk("C2_泊里预算半年暴增20.97亿(+30.19%)",
    yi(poli_budget_delta) == "20.97" and q(poli_budget_delta / poli_budget_25 * D("100")) == "30.19",
    f"delta={poli_budget_delta}")

# 2025年报实证转固结构拆分：全年在建转入67.79亿中，矿井建筑物51.16亿(75.46%)、房屋4.11亿(6.06%)、通用7.38亿(10.89%)、专用5.12亿(7.56%)
fa_tr_total_25 = D("6779177921.62")
fa_tr_shaft_25 = D("5115639208.98")
fa_tr_bld_25 = D("410928029.77")
fa_tr_gen_25 = D("738137992.10")
fa_tr_spec_25 = D("512439637.74")
fa_tr_trans_25 = D("2033053.03")
chk("C3_2025年报固定资产转固明细加总闭合",
    fa_tr_shaft_25 + fa_tr_bld_25 + fa_tr_gen_25 + fa_tr_spec_25 + fa_tr_trans_25 == fa_tr_total_25,
    f"sum={fa_tr_total_25}")

shaft_share_emp = fa_tr_shaft_25 / fa_tr_total_25       # ~75.46%
bld_share_emp = fa_tr_bld_25 / fa_tr_total_25           # ~6.06%
equip_share_emp = (fa_tr_gen_25 + fa_tr_spec_25 + fa_tr_trans_25) / fa_tr_total_25  # ~18.48%

# 实证直线折旧率（按2025AR计提额/期初期末平均原值）：房屋 ~3.01%、通用 ~4.08%、专用 ~6.01%（新设备按会计政策取房屋4.0%，设备8.0%）
# 测算泊里转固双冲击（50亿 / 70亿 / 85亿三种转固规模）及与满产/爬坡盈利对冲
poli_transfer_cases = {}
for tr_yi, label in [(D("5000000000"), "tr_50yi"), (D("7000000000"), "tr_70yi"), (D("8500000000"), "tr_85yi")]:
    # 实证结构法：75% 矿井建筑物(2.5元/吨原煤，按350万t=0.0875亿，按500万t=0.125亿) + 6% 房屋(4.0%直线) + 19% 设备(8.0%直线)
    dep_non_shaft = tr_yi * (D("0.06") * D("0.04") + D("0.19") * D("0.08"))  # = 1.76% of total transfer!
    # 参考对比：若市场误按全额5%直线法（不含产量法误区）：tr_yi * 0.05
    dep_naive_5pct = tr_yi * D("0.05")
    # 停止利息资本化：基准按26H1年化6,201万（50亿口径），70亿/85亿按新增贷款占资本化率2.82%外推至 0.90亿 / 1.15亿
    stop_cap_int = {D("5000000000"): D("62012467.24"), D("7000000000"): D("90000000"), D("8500000000"): D("115000000")}[tr_yi]
    poli_transfer_cases[label] = {
        "transfer_yi": yi(tr_yi),
        "dep_fixed_bld_equip_yi": yi(dep_non_shaft),
        "dep_shaft_at_350wt_yi": yi(D("3500000") * D("2.5")),
        "dep_shaft_at_500wt_yi": yi(D("5000000") * D("2.5")),
        "total_dep_at_500wt_yi": yi(dep_non_shaft + D("5000000") * D("2.5")),
        "naive_5pct_dep_trap_yi": yi(dep_naive_5pct),
        "stop_cap_interest_yi": yi(stop_cap_int),
        "total_fixed_drag_ex_shaft_yi": yi(dep_non_shaft + stop_cap_int),
    }

# 泊里盈利与盈亏平衡测算（以转固70亿基准：固定折旧+停息1.232+0.900=2.132亿；单吨可变+人工+井巷折旧+税费+三费）
# 参考第2章华阳常态自产含税费+三费结构（不含折旧）：
# 常态自产成本290元/t中含折旧约48元/t(19.49亿/4161万t≈46.8)，故付现+人工生产成本约242元/t；加上新矿2.5元/t井巷折旧；
# 资源税按售价8%（山西无烟/贫煤均值约8%含附加，第2章2025资源税16.7亿/179.5亿=9.3%），三费(管理+销售)新矿增量约25元/t
poli_ramp_matrix = {}
fixed_drag_base = D("7000000000") * (D("0.06") * D("0.04") + D("0.19") * D("0.08")) + D("90000000")  # 2.132亿（不含产量法井巷折旧2.5元/t与采矿权摊销）
# 加上泊里既有采矿权摊销或新增采矿权：按2.5元/t井巷折旧 + 245元/t现金生产成本(高智能化新矿略低于老矿250-260) + 15元/t期间增量费用 = 262.5元/t
# 另有随价税金及附加 ~ 售价 * 8.5%
for price_str in ["450", "510", "550", "600"]:
    P = D(price_str)
    # 边际贡献/吨 = P * (1 - 0.085) - 262.5 (假设商品煤产率88%，按商品煤销量口径)
    cm_per_ton = P * D("0.915") - D("262.5")
    bep_vol_wt = (fixed_drag_base / cm_per_ton) / WAN
    row = {"bep_sales_wt": q(bep_vol_wt, "0.1"), "cm_per_ton_yuan": q(cm_per_ton)}
    for vol_wt in ["200", "350", "450"]:  # 500万t原煤对应商品煤约440-450万t
        vol = D(vol_wt) * WAN
        ebt = vol * cm_per_ton - fixed_drag_base
        np = ebt * D("0.75") if ebt > 0 else ebt
        np_attr = np * poli_equity_ratio
        row[f"vol_{vol_wt}wt_ebt_yi"] = yi(ebt)
        row[f"vol_{vol_wt}wt_np_yi"] = yi(np)
        row[f"vol_{vol_wt}wt_attr_np_yi"] = yi(np_attr)
    poli_ramp_matrix[f"price_{price_str}"] = row

R["module_C_poli"] = {
    "budget_2025_yi": yi(poli_budget_25),
    "budget_2026h1_yi": yi(poli_budget_26h1),
    "budget_delta_yi": yi(poli_budget_delta),
    "budget_delta_pct": q(poli_budget_delta / poli_budget_25 * D("100")),
    "cum_invested_2025_yi": yi(poli_cum_inv_25),
    "cum_invested_26h1_yi": yi(poli_cum_inv_26h1),
    "cip_26h1_yi": yi(poli_cip_26h1),
    "remaining_budget_vs_cip_yi": yi(poli_rem_budget_from_cip),
    "remaining_budget_vs_cum_yi": yi(poli_rem_budget_from_cum),
    "empirical_2025_transfer_structure_pct": {
        "mining_shaft_2_5_per_ton": pct(shaft_share_emp),
        "buildings_straight": pct(bld_share_emp),
        "equipment_straight": pct(equip_share_emp),
    },
    "loans_26h1_yi": yi(poli_loans_26h1),
    "parent_other_receivable_yi": yi(poli_parent_or_26h1),
    "parent_bad_debt_provision_yi": yi(poli_parent_or_bad_debt_26h1),
    "parent_bad_debt_ratio_pct": pct(poli_parent_or_bad_debt_26h1 / poli_parent_or_26h1),
    "transfer_impact_cases": poli_transfer_cases,
    "ramp_profitability_matrix": poli_ramp_matrix,
}

# ───────────────────────── D. 于家庄矿与 2026Q4–2029E 刚性 Capex 瀑布预测 ─────────────────────────
yujiazhuang_price = D("6800000000.00")
yujiazhuang_cap_wt = D("5000000")  # 2026-05-26公告明确设计能力500万t/年，服务年限51年
# 对比三矿单吨投资基准（七元建矿82.81/500=1656元/t，含矿权(82.81+125.21)/500=4160元/t；泊里建矿90.42/500=1808元/t）
qiyuan_capex_per_t_ex_right = qiyuan_mine_budget / D("5000000")
qiyuan_capex_per_t_in_right = (qiyuan_mine_budget + qiyuan_right_total) / D("5000000")
poli_capex_per_t_ex_right = poli_budget_26h1 / D("5000000")

# 于家庄建矿投资三档情景（参考七元82.81亿、泊里90.42亿）
yjz_build_cases = {
    "low_75yi": {"build_yi": "75.00", "total_incl_right_yi": yi(D("7500000000") + yujiazhuang_price), "per_ton_ex_right_yuan": q(D("7500000000") / yujiazhuang_cap_wt), "per_ton_in_right_yuan": q((D("7500000000") + yujiazhuang_price) / yujiazhuang_cap_wt)},
    "base_85yi": {"build_yi": "85.00", "total_incl_right_yi": yi(D("8500000000") + yujiazhuang_price), "per_ton_ex_right_yuan": q(D("8500000000") / yujiazhuang_cap_wt), "per_ton_in_right_yuan": q((D("8500000000") + yujiazhuang_price) / yujiazhuang_cap_wt)},
    "high_95yi": {"build_yi": "95.00", "total_incl_right_yi": yi(D("9500000000") + yujiazhuang_price), "per_ton_ex_right_yuan": q(D("9500000000") / yujiazhuang_cap_wt), "per_ton_in_right_yuan": q((D("9500000000") + yujiazhuang_price) / yujiazhuang_cap_wt)},
}

# 2026Q4–2029E 年度全集团广义现金 Capex 瀑布预测（单位：亿元；包含七元矿权分期 4.77亿/年）
# 构成：1) 维持+老矿技改+零星；2) 七元矿尾款+选煤厂+采矿权年付4.77亿；3) 泊里剩余尾款；4) 于家庄建矿支出；5) 新能源新材料收尾
CAPEX_WATERFALL = {
    "tight_控投降速": {
        "2026Q4": dict(maint=D("6.0"), qiyuan=D("7.0"), poli=D("4.5"), yjz=D("0.5"), new_en=D("0.5")),   # 合计18.5，全年35.2+18.5=53.7亿
        "2027E":  dict(maint=D("18.0"), qiyuan=D("8.8"), poli=D("10.0"), yjz=D("4.0"), new_en=D("1.0")), # 合计41.8亿
        "2028E":  dict(maint=D("17.0"), qiyuan=D("5.8"), poli=D("4.0"), yjz=D("12.0"), new_en=D("0.5")), # 合计39.3亿
        "2029E":  dict(maint=D("16.0"), qiyuan=D("4.8"), poli=D("1.5"), yjz=D("18.0"), new_en=D("0.5")), # 合计40.8亿
    },
    "base_正常接续": {
        "2026Q4": dict(maint=D("7.5"), qiyuan=D("7.8"), poli=D("5.5"), yjz=D("1.0"), new_en=D("1.0")),   # 合计22.8，全年35.2+22.8=58.0亿
        "2027E":  dict(maint=D("21.0"), qiyuan=D("10.8"), poli=D("12.0"), yjz=D("8.0"), new_en=D("2.0")), # 合计53.8亿
        "2028E":  dict(maint=D("20.0"), qiyuan=D("6.8"), poli=D("6.0"), yjz=D("18.0"), new_en=D("1.5")), # 合计52.3亿
        "2029E":  dict(maint=D("19.0"), qiyuan=D("4.8"), poli=D("2.0"), yjz=D("24.0"), new_en=D("1.0")), # 合计50.8亿
    },
    "expansion_加速建设": {
        "2026Q4": dict(maint=D("9.0"), qiyuan=D("8.5"), poli=D("6.5"), yjz=D("1.5"), new_en=D("1.5")),   # 合计27.0，全年35.2+27.0=62.2亿
        "2027E":  dict(maint=D("23.0"), qiyuan=D("12.0"), poli=D("14.0"), yjz=D("14.0"), new_en=D("3.0")),# 合计66.0亿
        "2028E":  dict(maint=D("22.0"), qiyuan=D("7.8"), poli=D("7.0"), yjz=D("24.0"), new_en=D("3.0")), # 合计63.8亿
        "2029E":  dict(maint=D("21.0"), qiyuan=D("4.8"), poli=D("2.0"), yjz=D("28.0"), new_en=D("2.0")), # 合计57.8亿
    },
}

waterfall_out = {}
for scen, yrs in CAPEX_WATERFALL.items():
    waterfall_out[scen] = {}
    tot_27_29 = D("0")
    for yr, parts in yrs.items():
        s = sum(parts.values())
        waterfall_out[scen][yr] = {**{k: str(v) for k, v in parts.items()}, "total_yi": str(s)}
        if yr in ("2027E", "2028E", "2029E"):
            tot_27_29 += s
    waterfall_out[scen]["sum_2027_2029_yi"] = str(tot_27_29)
    waterfall_out[scen]["avg_annual_2027_2029_yi"] = q(tot_27_29 / D("3"))

R["module_D_yujiazhuang_and_waterfall"] = {
    "yujiazhuang_cap_wt": "500",
    "yujiazhuang_service_years": "51",
    "yujiazhuang_right_paid_yi": yi(yujiazhuang_price),
    "unit_capex_benchmarks_yuan_per_ton": {
        "qiyuan_ex_right": q(qiyuan_capex_per_t_ex_right),
        "qiyuan_in_right": q(qiyuan_capex_per_t_in_right),
        "poli_ex_right": q(poli_capex_per_t_ex_right),
    },
    "yujiazhuang_build_scenarios": yjz_build_cases,
    "capex_waterfall_2026Q4_2029E_yi": waterfall_out,
}

# ───────────────────────── E. 新能源新材料第二曲线审计、潜在减值与弹性测算 ─────────────────────────
# 账面敞口（2026H1口径）：在建工程 5项 + 开发支出 1项 + 专有技术净值 1项 + 联营长投 3项
ne_cip_26h1 = {
    "华阳碳材_碳纤维一期": D("532370683.00"),
    "华钠芯能_钠电电芯产线": D("414308539.45"),
    "华储光电_高效光伏组件": D("435630536.22"),
    "华钠管理_万吨级钠电材料厂房": D("320372700.38"),
    "纳米超纯碳项目": D("6320397.71"),
}
ne_cip_sum = sum(ne_cip_26h1.values())  # 17.09亿元
ne_dev_exp_26h1 = D("50000000.00")     # 碳纤维一期开发支出
ne_knowhow_26h1 = D("97060785.00")     # 专有技术净值（原值100,988,100）
ne_lti_26h1 = {
    "奇峰聚能_49pct飞轮储能": D("42963045.36"),
    "华钠碳能_30pct钠电负极": D("34102415.23"),
    "华钠铜能_30pct钠电正极": D("58839341.70"),
}
ne_lti_sum = sum(ne_lti_26h1.values())  # 1.3590亿元
ne_other_rent_deposit = D("16000000.00")  # 新阳能源厂房租购意向金
ne_total_book_exposure = ne_cip_sum + ne_dev_exp_26h1 + ne_knowhow_26h1 + ne_lti_sum + ne_other_rent_deposit

chk("E1_新能源在建工程5项合计=17.09亿元", ne_cip_sum == D("1709002856.76"), f"sum={ne_cip_sum}")
chk("E2_新能源账面总敞口(不含已转固厂房设备)=20.08亿元", ne_total_book_exposure == D("2007968444.05"), f"tot={ne_total_book_exposure}")

# 2025 联营体亏算反推（2025AR p143）：
assoc_losses_25 = {
    "华钠碳能_30pct": {"share": D("0.30"), "attr_loss": D("-3794967.21")},
    "华钠铜能_30pct": {"share": D("0.30"), "attr_loss": D("-5089824.73")},
    "奇峰聚能_49pct": {"share": D("0.49"), "attr_loss": D("-664932.97")},
}
assoc_out = {}
tot_implied_standalone_loss = D("0")
tot_attr_loss = D("0")
for name, d in assoc_losses_25.items():
    imp_np = d["attr_loss"] / d["share"]
    tot_implied_standalone_loss += imp_np
    tot_attr_loss += d["attr_loss"]
    assoc_out[name] = {
        "attr_loss_wan": wan(d["attr_loss"]),
        "implied_standalone_loss_wan": wan(imp_np),
    }

# 担保公告披露的真实单体业绩与光伏/新阳财务
guar_disclosed = {
    "华钠芯能_2024": {"rev_wan": "7182", "np_wan": "11", "net_margin_pct": q(D("11") / D("7182") * D("100"))},
    "华钠芯能_2025M1": {"rev_wan": "384", "np_wan": "4", "net_margin_pct": q(D("4") / D("384") * D("100"))},
    "华钠管理_2024": {"rev_wan": "0", "np_wan": "0", "assets_wan": "33950", "liab_wan": "29651"},
    "华储光电_2022": {"rev_wan": "48829.36", "np_wan": "-3966.93", "net_margin_pct": q(D("-3966.93") / D("48829.36") * D("100"))},
    "华储光电_2023Q1": {"rev_wan": "23045.61", "np_wan": "409.05"},
    "新阳能源_2023": {"rev_wan": "115668.83", "np_wan": "-747.51"},
    "新阳能源_2024": {"rev_wan": "110786.52", "np_wan": "-555.90"},
    "光伏组件业务_2022_2025收入_亿": {"2022": "5.65", "2023": "18.61", "2024": "19.58", "2025": "7.89", "2025_yoy_pct": q((D("7.89")-D("19.58"))/D("19.58")*D("100"))},
}

# 潜在资产减值压力测试（普通股净资产基数 281.68亿 = 28,168,027,723.93元）
ord_eq_26q3 = D("28168027723.93")
# 重点风险资产池：华储光电在建4.36亿 + 华钠管理厂房3.20亿 + 华钠芯能4.14亿 + 钠电联营长投0.93亿 + 奇峰0.43亿 + 碳纤维开发支出与专有技术1.47亿
# 按3档减值比例对“停滞光伏+高风险新材料敞口（17.09亿在建+2.99亿其他=20.08亿，其中光伏4.36亿+钠电等15.72亿）”做敏感性测试
impairment_stress = {}
pv_cip = D("435630536.22") + D("16000000.00")  # 光伏组件在建+新阳意向金 = 4.52亿
# 考虑华阳碳材仅40%归母，其他均100%归母
attr_book_exposure = (ne_total_book_exposure - (D("532370683.00") + D("50000000.00") + D("97060785.00")) * D("0.60"))
for case_name, pv_pct, other_pct in [
    ("mild_光伏半折_其余10pct", D("0.50"), D("0.10")),
    ("base_光伏全损_钠电30pct", D("1.00"), D("0.30")),
    ("severe_全板50pct_光伏全损", D("1.00"), D("0.50")),
]:
    other_attr = attr_book_exposure - pv_cip
    loss_attr = pv_cip * pv_pct + other_attr * other_pct
    impairment_stress[case_name] = {
        "attr_impairment_yi": yi(loss_attr),
        "pct_of_ord_equity": pct(loss_attr / ord_eq_26q3),
        "bvps_hit_yuan": q(loss_attr / D("3607500000")),
    }

# T1000 碳纤维（200吨/年，华阳股份40%权益）盈利天花板测算
carbon_ceiling = {}
for price_wan_per_t in ["80", "100", "120"]:
    rev_yi = D("200") * D(price_wan_per_t) * WAN / YI
    sub_dict = {"price_wan_t": price_wan_per_t, "full_load_rev_yi": q(rev_yi)}
    for nm_pct in ["10", "20", "30"]:
        np_tot = rev_yi * (D(nm_pct) / D("100"))
        np_attr = np_tot * D("0.40")
        sub_dict[f"nm_{nm_pct}pct_attr_np_wan"] = q(np_attr * WAN)
        sub_dict[f"nm_{nm_pct}pct_eps_yuan"] = q(np_attr * YI / D("3607500000"), "0.0001")
    carbon_ceiling[f"p_{price_wan_per_t}w"] = sub_dict

# 研发费用拆解与人员结构（2025AR p18 & p175, 2026H1 p133）
rd_2025 = D("856702668.19")
rd_2025_pay = D("529659616.00")
rd_2026h1 = D("371962489.07")
rd_2026h1_pay = D("255258093.91")
rd_2026q1_3 = D("630568481.58")
rd_staff_tot = D("3891")
rd_staff_low_edu = D("1233") + D("752")  # 专科1233 + 高中及以下752 = 1985

chk("E3_2025研发人员学历合计=3891", D("2") + D("196") + D("1708") + D("1233") + D("752") == rd_staff_tot)

R["module_E_new_energy"] = {
    "book_exposure_26h1_yi": {
        **{k: yi(v) for k, v in ne_cip_26h1.items()},
        "cip_subtotal_yi": yi(ne_cip_sum),
        "dev_exp_carbon_yi": yi(ne_dev_exp_26h1),
        "knowhow_net_yi": yi(ne_knowhow_26h1),
        "lti_assoc_subtotal_yi": yi(ne_lti_sum),
        "xinyang_rent_deposit_yi": yi(ne_other_rent_deposit),
        "total_book_exposure_yi": yi(ne_total_book_exposure),
        "attr_book_exposure_yi": yi(attr_book_exposure),
    },
    "assoc_implied_losses_2025": {
        **assoc_out,
        "total_attr_loss_wan": wan(tot_attr_loss),
        "total_implied_standalone_loss_wan": wan(tot_implied_standalone_loss),
    },
    "guarantee_disclosed_financials": guar_disclosed,
    "impairment_stress_vs_ord_equity": impairment_stress,
    "carbon_fiber_200t_ceiling": carbon_ceiling,
    "rd_and_subsidy": {
        "rd_2025_yi": yi(rd_2025),
        "rd_2025_pay_share_pct": pct(rd_2025_pay / rd_2025),
        "rd_2026h1_yi": yi(rd_2026h1),
        "rd_2026h1_pay_share_pct": pct(rd_2026h1_pay / rd_2026h1),
        "rd_2026q1_3_yi": yi(rd_2026q1_3),
        "rd_staff_total": int(rd_staff_tot),
        "rd_staff_associate_and_below_pct": pct(rd_staff_low_edu / rd_staff_tot),
        "gov_subsidy_2025_yi": yi(D("133477390.32") + D("26713933.43")),
        "gov_subsidy_2026h1_yi": yi(D("18072868.34") + D("13036628.33")),
        "deferred_income_2026h1_yi": yi(D("323789910.07")),
    },
}

# ───────────────────────── F. 三大接续大矿统一口径税后 ROIC 与回收期矩阵 ─────────────────────────
# 每矿均按设计能力500万t/年原煤 → 商品煤产率88%（440万t/年销量）测算稳态满产 ROIC
# 投资分母：
#   七元：不含矿权(矿井82.81+选煤厂6.14=88.95亿)；全口径含矿权(88.95 + 125.21 = 214.16亿，注：矿权分期实际现值略低约190亿，此处列现值等效口径约190亿与名义214亿两档)
#   泊里：90.42亿（不含前期可能未含入的矿权，26H1预算口径）
#   于家庄：建矿85亿基准 + 探矿权68亿 = 153亿（另列不含矿权85亿对照历史沉没）
# 单位成本（全口径稳态含折旧）：假设高智能化大矿满产后现金成本240-250元/t + 折旧30元/t(按实证结构法+设备直线折旧) = 275元/t（不含采矿权摊销）；
# 若含采矿权摊销（七元12元/t，于家庄11元/t），另在全口径计入。
MINES_ROIC_CFG = [
    ("七元_不含矿权", D("8895000000"), D("0")),
    ("七元_全口径含矿权(名义)", D("21416000000"), D("12")),
    ("泊里_90.42亿概算", D("9042357000"), D("3")),
    ("于家庄_不含已付探矿权", D("8500000000"), D("0")),
    ("于家庄_全口径含68亿探矿权", D("15300000000"), D("11")),
]

sales_vol_steady = D("4400000")  # 500万t * 88% 商品煤产率
roic_matrix = {}
for m_name, cap_inv, right_amort_t in MINES_ROIC_CFG:
    roic_matrix[m_name] = {"invested_capital_yi": yi(cap_inv)}
    for price_str in ["450", "510", "550", "600"]:
        P = D(price_str)
        # 税前单吨营业利润 = P * (1 - 0.085资源税附加) - 275(生产+设备井巷折旧+三费) - right_amort_t
        unit_ebit = P * D("0.915") - D("275") - right_amort_t
        ebit = sales_vol_steady * unit_ebit
        nopat = ebit * D("0.75") if ebit > 0 else ebit
        roic = nopat / cap_inv
        # 含折旧回流的简化回收期（加回设备及矿权折旧约1.4-2.0亿）
        dep_addback = sales_vol_steady * (D("30") + right_amort_t)
        ocf_project = nopat + dep_addback
        payback = cap_inv / ocf_project if ocf_project > 0 else D("999")
        roic_matrix[m_name][f"p_{price_str}"] = {
            "nopat_yi": yi(nopat),
            "roic_pct": pct(roic),
            "project_ocf_yi": yi(ocf_project),
            "payback_years": q(payback, "0.1"),
        }

R["module_F_roic_matrix"] = {
    "assumptions": {
        "nameplate_raw_coal_wt": "500",
        "yield_pct": "88.0",
        "steady_sales_wt": "440",
        "unit_cost_ex_right_amort_yuan_t": "275",
        "tax_surcharge_rate_pct": "8.5",
        "corp_tax_rate_pct": "25.0",
        "hy_debt_cost_benchmark_pct": "2.70-3.20",
    },
    "mines": roic_matrix,
}

# 额外核验：确保ROIC逻辑单调性（同矿随煤价上升ROIC上升，全口径<不含矿权）
chk("F1_七元不含矿权ROIC在510元高于450元且低于全口径回收期",
    D(roic_matrix["七元_不含矿权"]["p_510"]["roic_pct"]) > D(roic_matrix["七元_不含矿权"]["p_450"]["roic_pct"]) and
    D(roic_matrix["七元_全口径含矿权(名义)"]["p_510"]["roic_pct"]) < D(roic_matrix["七元_不含矿权"]["p_510"]["roic_pct"]))
chk("F2_于家庄全口径在510元中周期ROIC校验",
    D(roic_matrix["于家庄_全口径含68亿探矿权"]["p_510"]["roic_pct"]) < D(roic_matrix["泊里_90.42亿概算"]["p_510"]["roic_pct"]))

passed = sum(1 for c in checks if c["pass"])
failed = sum(1 for c in checks if not c["pass"])
R["checks"] = {"total": len(checks), "passed": passed, "failed": failed, "items": checks}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=2)

print(f"Checks: {passed}/{len(checks)} passed, {failed} failed")
for c in checks:
    status = "PASS" if c["pass"] else "FAIL"
    print(f"  [{status}] {c['name']} {c['detail']}")
print("Saved:", OUT)
