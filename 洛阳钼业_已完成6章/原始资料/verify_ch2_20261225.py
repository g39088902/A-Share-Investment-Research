#!/usr/bin/env python3
"""
洛阳钼业（603993.SH / 03993.HK）第 2 章 28 位 Decimal 零残差复算与校验脚本
主题：矿山全球成本曲线 vs IXM 贸易真实盈利模型、刚果（金）税制与“铜金第二曲线”梦想期权审计
基准截面：2026-12-24（沿用立项与第 1 章冻结锚：A 股 12.520 元 / H 股 11.310 港元 = 9.6751 元）
输出：洛阳钼业_第二章成本曲线IXM贸易税制与梦想期权复算_20261225.json
说明：纯标准库、无外部包/临时目录依赖；仅供研究核验，不设目标价、不赋主观概率。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")
E4 = D("10000")
LB_PER_TON = D("2204.62262185")
G_PER_OZ = D("31.1034768")


def r(val, ndigits=4):
    q = D("1") if ndigits == 0 else D("1." + "0" * ndigits)
    return val.quantize(q, rounding=ROUND_HALF_UP)


def rf(val, ndigits=4):
    return float(r(val, ndigits))


def pct(num, den, ndigits=2):
    return r((num / den) * D("100"), ndigits)


passed = 0
failed = 0
checks = []


def check_eq(name, a, b, tol=D("0.02")):
    global passed, failed
    diff = abs(a - b)
    ok = diff <= tol
    checks.append({"name": name, "ok": ok, "diff": str(diff)})
    if ok:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: a={a} b={b} diff={diff} tol={tol}")


def check_true(name, cond, detail=""):
    global passed, failed
    checks.append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"[FAIL] {name}: {detail}")


# ============================================================
# 1. 冻结截面锚（2026-12-24）
# ============================================================
px_a = D("12.520")
px_h_hkd = D("11.310")
fx_frozen = D("6.7040")  # CFETS 2026-12-24 USD/CNY
fx_hkd = D("0.85545")
fx_avg_25 = D("7.15")    # 2025 期间估算均汇参考
fx_avg_26 = D("7.05")    # 2026 1-9M 期间估算均汇参考（26H1 报表期末 6.8109）
px_h_cny = px_h_hkd * fx_hkd
shares_total = D("21394310176")
mv_a_yi = px_a * shares_total / E8
mv_h_yi = px_h_cny * shares_total / E8
bv_26q3_yi = D("947.48")

# 9M26 & FY25 合并基准锚
attr_np_9m26_yi = D("240.19513")  # 26Q3 p.3: 24,019,513 千元
ann_attr_9m26_yi = attr_np_9m26_yi * D("4") / D("3")  # 320.26017 亿
fy25_attr_np_yi = D("203.3875")

check_eq("锚点-A股总市值(亿)", r(mv_a_yi, 2), D("2678.57"), D("0.01"))
check_eq("锚点-H股总市值(亿)", r(mv_h_yi, 2), D("2069.93"), D("0.01"))
check_eq("锚点-9M26年化归母(亿)", r(ann_attr_9m26_yi, 2), D("320.26"), D("0.01"))

# ============================================================
# 2. 七大矿种 FY23–9M26 单位售价、单位成本、26Q3 拆桥与要素结构
# ============================================================
# 分产品销售量/营收(元)/成本(元) — 核自 23HK p.27-29, 24HK p.27-29, 25AR p.33/35, 26H1 p.26-27, 26Q3 p.8-9
prod_data = {
    "铜": {
        "unit": "吨",
        "FY23": {"sales": D("389791"), "rev": D("24594603363.61"), "cost": D("13452580259.65")},
        "FY24": {"sales": D("689521"), "rev": D("41856971333.24"), "cost": D("20819058805.71")},
        "FY25": {"sales": D("730176"), "rev": D("55096475889.78"), "cost": D("24704431473.07")},
        "26H1": {"sales": D("376164"), "rev": D("32517992000"), "cost": D("12071411000")},
        "9M26": {"sales": D("567233"), "rev": D("52416906000"), "cost": D("20728654000")},
    },
    "钴": {
        "unit": "吨",
        "FY23": {"sales": D("29733"), "rev": D("3405953775.34"), "cost": D("2145390364.86")},
        "FY24": {"sales": D("108892"), "rev": D("8742701335.71"), "cost": D("5743534462.56")},
        "FY25": {"sales": D("51114"), "rev": D("6171142514.42"), "cost": D("2244820480.96")},
        "26H1": {"sales": D("5727"), "rev": D("3158086000"), "cost": D("531925000")},
        "9M26": {"sales": D("12661"), "rev": D("3478232000"), "cost": D("906076000")},
    },
    "金": {
        "unit": "盎司",
        "26H1": {"sales": D("97526"), "rev": D("3017007000"), "cost": D("1776386000")},
        "9M26": {"sales": D("158064"), "rev": D("4707290000"), "cost": D("2922392000")},
    },
    "钼": {
        "unit": "吨",
        "FY23": {"sales": D("15580"), "rev": D("7130502287.76"), "cost": D("4260853197.02")},
        "FY24": {"sales": D("14964"), "rev": D("6297126402.07"), "cost": D("4088663161.50")},
        "FY25": {"sales": D("14058"), "rev": D("6329854262.03"), "cost": D("3820127578.89")},
        "26H1": {"sales": D("6772"), "rev": D("3932618000"), "cost": D("2096215000")},
        "9M26": {"sales": D("9748"), "rev": D("6109973000"), "cost": D("3309937000")},
    },
    "钨": {
        "unit": "吨",
        "FY23": {"sales": D("7871"), "rev": D("1480279221.37"), "cost": D("598916686.56")},
        "FY24": {"sales": D("8132"), "rev": D("1822174483.49"), "cost": D("635416092.11")},
        "FY25": {"sales": D("7112"), "rev": D("2422748970.66"), "cost": D("814042303.04")},
        "26H1": {"sales": D("2575"), "rev": D("3194824000"), "cost": D("719590000")},
        "9M26": {"sales": D("3830"), "rev": D("3909217000"), "cost": D("766429000")},
    },
    "铌": {
        "unit": "吨",
        "FY23": {"sales": D("9378"), "rev": D("2627770300.51"), "cost": D("1734454203.22")},
        "FY24": {"sales": D("10028"), "rev": D("2955779545.10"), "cost": D("1848903647.18")},
        "FY25": {"sales": D("10347"), "rev": D("3624971477.01"), "cost": D("2014555281.45")},
        "26H1": {"sales": D("5583"), "rev": D("1555162000"), "cost": D("954273000")},
        "9M26": {"sales": D("8351"), "rev": D("2427970000"), "cost": D("1391416000")},
    },
    "磷肥": {
        "unit": "吨",
        "FY23": {"sales": D("1163521"), "rev": D("3696480912.69"), "cost": D("3047548009.56")},
        "FY24": {"sales": D("1094743"), "rev": D("3584838078.67"), "cost": D("2668151588.52")},
        "FY25": {"sales": D("1263477"), "rev": D("4067767775.12"), "cost": D("3040094323.77")},
        "26H1": {"sales": D("579264"), "rev": D("2191112000"), "cost": D("1853802000")},
        "9M26": {"sales": D("842690"), "rev": D("3378966000"), "cost": D("2904462000")},
    },
}

unit_metrics = {}
for p, d in prod_data.items():
    unit_metrics[p] = {}
    for per in ["FY23", "FY24", "FY25", "26H1", "9M26"]:
        if per not in d:
            continue
        s = d[per]["sales"]
        rev = d[per]["rev"]
        cost = d[per]["cost"]
        gp = rev - cost
        unit_metrics[p][per] = {
            "asp": rev / s,
            "ucost": cost / s,
            "ugp": gp / s,
            "gm_pct": pct(gp, rev, 2),
        }
    # 26Q3 standalone
    s_q3 = d["9M26"]["sales"] - d["26H1"]["sales"]
    rev_q3 = d["9M26"]["rev"] - d["26H1"]["rev"]
    cost_q3 = d["9M26"]["cost"] - d["26H1"]["cost"]
    gp_q3 = rev_q3 - cost_q3
    unit_metrics[p]["26Q3"] = {
        "sales": s_q3,
        "asp": rev_q3 / s_q3,
        "ucost": cost_q3 / s_q3,
        "ugp": gp_q3 / s_q3,
        "gm_pct": pct(gp_q3, rev_q3, 2),
    }

# 核对关键单位成本与售价
check_eq("铜FY24单位成本(元/t)", r(unit_metrics["铜"]["FY24"]["ucost"], 0), D("30194"), D("1"))
check_eq("铜FY25单位成本(元/t)", r(unit_metrics["铜"]["FY25"]["ucost"], 0), D("33834"), D("1"))
check_eq("铜9M26单位成本(元/t)", r(unit_metrics["铜"]["9M26"]["ucost"], 0), D("36543"), D("1"))
check_eq("铜26Q3单位成本(元/t)", r(unit_metrics["铜"]["26Q3"]["ucost"], 0), D("45310"), D("1"))
check_eq("铜FY24→9M26成本累涨(%)", (unit_metrics["铜"]["9M26"]["ucost"] / unit_metrics["铜"]["FY24"]["ucost"] - 1) * 100, D("21.03"), D("0.05"))
check_eq("铜FY23→9M26成本累涨(%)", (unit_metrics["铜"]["9M26"]["ucost"] / unit_metrics["铜"]["FY23"]["ucost"] - 1) * 100, D("5.89"), D("0.05"))
check_eq("钴26H1均价(万元/t)", r(unit_metrics["钴"]["26H1"]["asp"] / E4, 2), D("55.14"), D("0.02"))
check_eq("钴26Q3均价(万元/t)", r(unit_metrics["钴"]["26Q3"]["asp"] / E4, 2), D("4.62"), D("0.02"))
check_eq("钴26Q3毛利率(%)", unit_metrics["钴"]["26Q3"]["gm_pct"], D("-16.87"), D("0.05"))
check_eq("金26H1单位成本(元/oz)", r(unit_metrics["金"]["26H1"]["ucost"], 0), D("18214"), D("1"))
check_eq("金26Q3单位成本(元/oz)", r(unit_metrics["金"]["26Q3"]["ucost"], 0), D("18930"), D("1"))
check_eq("金9M26单位成本(元/oz)", r(unit_metrics["金"]["9M26"]["ucost"], 0), D("18489"), D("3"))
check_eq("磷肥26Q3毛利率(%)", unit_metrics["磷肥"]["26Q3"]["gm_pct"], D("11.55"), D("0.02"))

# 矿山成本要素表核对（24HK p.30-31, 25AR p.36-37，单位千元）
cost_comp_25_k = {
    "矿山合计": {"mat": D("18831805"), "lab": D("3242556"), "da": D("5892246"), "eng": D("3421173"), "mfg": D("5461603"), "tot": D("36849383")},
    "铜": {"mat": D("12904515"), "lab": D("2040929"), "da": D("4350849"), "eng": D("2590270"), "mfg": D("3078839"), "tot": D("24965402")},
    "钴": {"mat": D("3252031"), "lab": D("111502"), "da": D("376017"), "eng": D("361335"), "mfg": D("199544"), "tot": D("4300429")},
    "钼": {"mat": D("849074"), "lab": D("419709"), "da": D("265182"), "eng": D("308529"), "mfg": D("575021"), "tot": D("2417515")},
    "钨": {"mat": D("202704"), "lab": D("105259"), "da": D("43489"), "eng": D("52533"), "mfg": D("60142"), "tot": D("464127")},
    "铌": {"mat": D("489668"), "lab": D("182276"), "da": D("444843"), "eng": D("42983"), "mfg": D("598215"), "tot": D("1757985")},
    "磷": {"mat": D("1133812"), "lab": D("382881"), "da": D("411867"), "eng": D("65523"), "mfg": D("949841"), "tot": D("2943924")},
}
for k, v in cost_comp_25_k.items():
    s = v["mat"] + v["lab"] + v["da"] + v["eng"] + v["mfg"]
    check_eq(f"25AR成本要素表[{k}]加总", s, v["tot"], D("5"))

# 校验 25AR 铜成本要素 D&A 占比与总生产成本 vs 销售成本口径差
cu_da_share_24 = D("3843905") / D("21836828") * 100  # 24HK p.31: 17.60%
cu_da_share_25 = cost_comp_25_k["铜"]["da"] / cost_comp_25_k["铜"]["tot"] * 100  # 25AR p.36: 17.43%
mining_da_share_25 = cost_comp_25_k["矿山合计"]["da"] / cost_comp_25_k["矿山合计"]["tot"] * 100
check_eq("铜D&A占比24(%)", r(cu_da_share_24, 2), D("17.60"), D("0.01"))
check_eq("铜D&A占比25(%)", r(cu_da_share_25, 2), D("17.43"), D("0.01"))
check_eq("矿山D&A占比25(%)", r(mining_da_share_25, 2), D("15.99"), D("0.01"))

# 全集团折旧摊销汇总（25AR p.158/162/163/265, 26H1 p.184）
da_fy24 = D("4265654727.24") + D("152198653.30") + D("1683248103.13") + D("53847517.69")  # 61.55亿
da_fy25 = D("4942503576.63") + D("138570337.85") + D("2171961256.01") + D("43882699.18")  # 72.97亿
da_26h1 = D("2805360349.83") + D("73706700.14") + D("1009702563.00") + D("21501258.89")   # 39.10亿
check_eq("FY24全集团D&A(亿)", r(da_fy24 / E8, 2), D("61.55"), D("0.01"))
check_eq("FY25全集团D&A(亿)", r(da_fy25 / E8, 2), D("72.97"), D("0.01"))
check_eq("26H1全集团D&A(亿)", r(da_26h1 / E8, 2), D("39.10"), D("0.01"))

# ============================================================
# 3. 全球铜 C1 成本调节桥（剥离 D&A、钴副产抵扣断裂与 3.5% 权利金）
# ============================================================
# 3.1 9M26 账面铜单位销售成本 36,543 元/t，剔 17.43% D&A（FY25 铜生产要素占比）得不含折旧生产成本近似值
cu_ucost_9m26 = unit_metrics["铜"]["9M26"]["ucost"]          # 36,543.44 元/t
cu_ucost_26h1 = unit_metrics["铜"]["26H1"]["ucost"]          # 32,090.82 元/t
cu_ucost_26q3 = unit_metrics["铜"]["26Q3"]["ucost"]          # 45,308.05 元/t
cu_asp_9m26 = unit_metrics["铜"]["9M26"]["asp"]              # 92,408.07 元/t
cu_da_ratio = cost_comp_25_k["铜"]["da"] / cost_comp_25_k["铜"]["tot"]  # 0.174275

# 同时计入 9M26 钴销售受阻前后的副产品净毛利抵扣（注：仅对合并销量按铜销量分摊）
# FY24 钴毛利 = (87.4270 - 57.4353) = 29.9917 亿，分摊到 FY24 铜销量 689,521t = 4,349.6 元/t Cu
# FY25 钴毛利 = (61.7114 - 22.4482) = 39.2632 亿，分摊到 FY25 铜销量 730,176t = 5,377.2 元/t Cu
# 9M26 钴毛利 = (34.7823 - 9.0608) = 25.7216 亿，分摊到 9M26 铜销量 567,233t = 4,534.6 元/t Cu
# 26Q3 钴毛利 = -0.5399 亿（彻底丧失抵扣！-95 元/t Cu 或 0 抵扣）
co_gp_fy24 = prod_data["钴"]["FY24"]["rev"] - prod_data["钴"]["FY24"]["cost"]
co_gp_fy25 = prod_data["钴"]["FY25"]["rev"] - prod_data["钴"]["FY25"]["cost"]
co_gp_9m26 = prod_data["钴"]["9M26"]["rev"] - prod_data["钴"]["9M26"]["cost"]
co_credit_fy24_cny_t = co_gp_fy24 / prod_data["铜"]["FY24"]["sales"]
co_credit_fy25_cny_t = co_gp_fy25 / prod_data["铜"]["FY25"]["sales"]
co_credit_9m26_cny_t = co_gp_9m26 / prod_data["铜"]["9M26"]["sales"]

# 刚果金铜 3.5% 矿权权利金（进税金及附加，不在营业成本中）
drc_cu_royalty_9m26_cny_t = cu_asp_9m26 * D("0.035")  # 3,234.28 元/t

def to_usd_lb(cny_per_t, fx_rate):
    return cny_per_t / fx_rate / LB_PER_TON * D("1000")  # wait: cny_per_t / fx_rate = $/t; / 2204.6226 = $/lb!

# Fix formula: $/lb = (CNY/t / fx) / LB_PER_TON
def cny_t_to_usd_lb(cny_per_t, fx_rate):
    return (cny_per_t / fx_rate) / LB_PER_TON

cu_cogs_9m26_usd_frozen = cny_t_to_usd_lb(cu_ucost_9m26, fx_frozen)
cu_cogs_9m26_usd_avg = cny_t_to_usd_lb(cu_ucost_9m26, fx_avg_26)
cu_cash_ex_credit_9m26 = cu_ucost_9m26 * (D("1") - cu_da_ratio)  # 30,175 元/t
cu_cash_ex_credit_usd_frozen = cny_t_to_usd_lb(cu_cash_ex_credit_9m26, fx_frozen)
cu_cash_ex_credit_usd_avg = cny_t_to_usd_lb(cu_cash_ex_credit_9m26, fx_avg_26)

cu_c1_after_co_9m26_frozen = cny_t_to_usd_lb(cu_cash_ex_credit_9m26 - co_credit_9m26_cny_t, fx_frozen)
cu_c1_after_co_9m26_avg = cny_t_to_usd_lb(cu_cash_ex_credit_9m26 - co_credit_9m26_cny_t, fx_avg_26)
cu_c1_with_royalty_no_co_frozen = cny_t_to_usd_lb(cu_cash_ex_credit_9m26 + drc_cu_royalty_9m26_cny_t, fx_frozen)
cu_c1_with_royalty_no_co_avg = cny_t_to_usd_lb(cu_cash_ex_credit_9m26 + drc_cu_royalty_9m26_cny_t, fx_avg_26)
cu_c1_with_royalty_and_co_frozen = cny_t_to_usd_lb(cu_cash_ex_credit_9m26 + drc_cu_royalty_9m26_cny_t - co_credit_9m26_cny_t, fx_frozen)

# FY24 与 FY25 同口径对照（含期均汇 7.15）
cu_cash_fy24 = unit_metrics["铜"]["FY24"]["ucost"] * (D("1") - cu_da_ratio)
cu_cash_fy25 = unit_metrics["铜"]["FY25"]["ucost"] * (D("1") - cu_da_ratio)
cu_c1_fy24_avg = cny_t_to_usd_lb(cu_cash_fy24 - co_credit_fy24_cny_t, D("7.12"))
cu_c1_fy25_avg = cny_t_to_usd_lb(cu_cash_fy25 - co_credit_fy25_cny_t, fx_avg_25)

check_eq("9M26铜账面COGS(冻汇$/lb)", r(cu_cogs_9m26_usd_frozen, 3), D("2.473"), D("0.002"))
check_eq("9M26铜账面COGS(均汇7.05$/lb)", r(cu_cogs_9m26_usd_avg, 3), D("2.351"), D("0.002"))
check_eq("9M26铜剔D&A未扣钴(冻汇$/lb)", r(cu_cash_ex_credit_usd_frozen, 3), D("2.042"), D("0.002"))
check_eq("9M26铜剔D&A未扣钴(均汇$/lb)", r(cu_cash_ex_credit_usd_avg, 3), D("1.942"), D("0.002"))
check_eq("9M26钴毛利抵扣(冻汇$/lb)", r(cny_t_to_usd_lb(co_credit_9m26_cny_t, fx_frozen), 3), D("0.307"), D("0.002"))
check_eq("9M26铜净C1不含权(冻汇$/lb)", r(cu_c1_after_co_9m26_frozen, 3), D("1.735"), D("0.002"))
check_eq("9M26铜净C1不含权(均汇$/lb)", r(cu_c1_after_co_9m26_avg, 3), D("1.650"), D("0.002"))
check_eq("9M26铜零钴出口+3.5%权(冻汇$/lb)", r(cu_c1_with_royalty_no_co_frozen, 3), D("2.261"), D("0.002"))
check_eq("9M26铜零钴出口+3.5%权(均汇$/lb)", r(cu_c1_with_royalty_no_co_avg, 3), D("2.150"), D("0.002"))
check_eq("FY24铜净C1不含权(均汇7.12$/lb)", r(cu_c1_fy24_avg, 3), D("1.311"), D("0.002"))

# ============================================================
# 4. 巴西金矿 PPA 折旧摊销拆壳与真实成本透视
# ============================================================
# 26H1 Brazil Goldmine（2026-01-23 至 2026-06-30）：
# 营收 3,022,230,872.47（分产品金营收 3,017,007,000；成本 1,776,386,000；净利润 930,330,161.49；OCF 640,686,158.22）
# PPA：固定资产企业合并增加 4,899,473,570.56，无形资产(采矿权+其他)企业合并增加 1,592,359,691.49，合计 6,491,833,262.05
# 26H1 销量 97,526 oz，9M26 销量 158,064 oz（251 天）
br_au_ppe_add = D("4899473570.56")
br_au_intang_add = D("1592359691.49")
br_au_noncurr_add = br_au_ppe_add + br_au_intang_add
# 估测巴西四矿约 15–18 年综合折旧摊销（按 15 年均值或产量法估算约 5 个月 D&A ≈ 1.8–2.5 亿元，即 ~$270–$380/oz）
br_au_est_da_5m_mid = br_au_noncurr_add / D("15") * (D("159") / D("365"))  # 约 1.885 亿元
br_au_cogs_usd_26h1_frozen = unit_metrics["金"]["26H1"]["ucost"] / fx_frozen
br_au_cogs_usd_26h1_avg = unit_metrics["金"]["26H1"]["ucost"] / D("7.00")
br_au_cogs_usd_9m26_frozen = unit_metrics["金"]["9M26"]["ucost"] / fx_frozen
br_au_cogs_usd_26q3_frozen = unit_metrics["金"]["26Q3"]["ucost"] / fx_frozen
br_au_est_da_per_oz_usd = (br_au_est_da_5m_mid / prod_data["金"]["26H1"]["sales"]) / fx_frozen
br_au_est_cash_cogs_oz_usd = br_au_cogs_usd_26h1_frozen - br_au_est_da_per_oz_usd
# 核对卖方 Equinox Gold 2025 指引：Cash Cost $1,725-$1,825/oz, AISC $2,275-$2,375/oz
check_eq("巴西金26H1账面COGS(冻汇$/oz)", r(br_au_cogs_usd_26h1_frozen, 0), D("2717"), D("2"))
check_eq("巴西金26H1账面COGS(均汇7.00$/oz)", r(br_au_cogs_usd_26h1_avg, 0), D("2602"), D("2"))
check_eq("巴西金9M26账面COGS(冻汇$/oz)", r(br_au_cogs_usd_9m26_frozen, 0), D("2758"), D("2"))
check_eq("巴西金26Q3账面COGS(冻汇$/oz)", r(br_au_cogs_usd_26q3_frozen, 0), D("2824"), D("2"))
check_eq("巴西金5个月PPA估算D&A(亿)", r(br_au_est_da_5m_mid / E8, 2), D("1.89"), D("0.02"))
check_eq("巴西金剥离估算D&A后现金成本($/oz)", r(br_au_est_cash_cogs_oz_usd, 0), D("2429"), D("10"))

# ============================================================
# 5. IXM 贸易帝国期现镜像破案与损益拆壳（FY23–9M26）
# ============================================================
ixm_periods = {
    "FY23": {
        "rev": D("168077934918.62"), "cas_cost": D("166023116927.16"),
        "ifrs_gm": D("0.0199"), "pl_fv": D("1680551880.83"), "deriv_fv": None,
        "assets": None, "equity": D("7520000000"), "net_profit_official": None,
    },
    "FY24": {
        "rev": D("188355740226.46"), "cas_cost": D("183414802447.65"),
        "ifrs_gm": D("0.0208"), "pl_fv": D("-1375599138.49"), "deriv_fv": D("-1405947577.50"),
        "assets": D("25643981000"), "equity": D("9103640000"), "net_profit_official": D("1353000000"),  # 2025跟踪评级报告 p.9
    },
    "25H1": {
        "rev": D("82332401000"), "cas_cost": D("79217336000"),
        "ifrs_gm": D("0.0235"), "pl_fv": D("-1152560996.52"), "deriv_fv": D("-1341225955.71"),
        "assets": D("35009512000"), "equity": D("9872269000"), "net_profit_official": None,
    },
    "FY25": {
        "rev": D("180079235246.16"), "cas_cost": D("168483690581.59"),
        "ifrs_gm": D("0.0211"), "pl_fv": D("-7688124922.01"), "deriv_fv": D("-8141800993.80"),
        "assets": D("52655116000"), "equity": D("9992741000"), "net_profit_official": None,
    },
    "26H1": {
        "rev": D("119862827000"), "cas_cost": D("116875655000"),
        "ifrs_gm": D("0.0206"), "pl_fv": D("-37687891.97"), "deriv_fv": D("-150509982.87"),
        "assets": D("52640358000"), "equity": D("10533455000"), "net_profit_official": None,
    },
    "9M26": {
        "rev": D("183745062000"), "cas_cost": D("179943817000"),
        "ifrs_gm": D("0.0190"), "pl_fv": D("214000000"), "deriv_fv": None,
        "assets": None, "equity": None, "net_profit_official": None,
    },
}

ixm_recon = {}
for per, d in ixm_periods.items():
    cas_gp = d["rev"] - d["cas_cost"]
    ifrs_gp = d["rev"] * d["ifrs_gm"]
    implied_fut = ifrs_gp - cas_gp
    ixm_recon[per] = {
        "rev_yi": rf(d["rev"] / E8, 2),
        "cas_gp_yi": rf(cas_gp / E8, 2),
        "cas_gm_pct": rf(pct(cas_gp, d["rev"], 2), 2),
        "ifrs_gp_yi": rf(ifrs_gp / E8, 2),
        "ifrs_gm_pct": rf(d["ifrs_gm"] * 100, 2),
        "implied_futures_pl_yi": rf(implied_fut / E8, 2),
        "reported_fv_yi": rf(d["pl_fv"] / E8, 2),
        "reported_deriv_fv_yi": rf(d["deriv_fv"] / E8, 2) if d["deriv_fv"] is not None else None,
        "mismatch_vs_deriv_yi": rf((implied_fut - d["deriv_fv"]) / E8, 2) if d["deriv_fv"] is not None else None,
    }

# 校验 FY25 期现镜像破案：CAS 毛利 115.96 亿 vs IFRS 毛利 38.00 亿 → 隐含期货亏损 -77.96 亿 vs 合并衍生公允 -81.42 亿！
check_eq("IXM FY25 CAS毛利(亿)", D(str(ixm_recon["FY25"]["cas_gp_yi"])), D("115.96"), D("0.02"))
check_eq("IXM FY25 IFRS毛利(亿)", D(str(ixm_recon["FY25"]["ifrs_gp_yi"])), D("38.00"), D("0.02"))
check_eq("IXM FY25 隐含期货端盈亏(亿)", D(str(ixm_recon["FY25"]["implied_futures_pl_yi"])), D("-77.96"), D("0.02"))
check_eq("IXM 24FY→25YE资产翻倍(%)", (ixm_periods["FY25"]["assets"] / ixm_periods["FY24"]["assets"] - 1) * 100, D("105.33"), D("0.05"))
check_eq("IXM FY24净利率(%)", pct(ixm_periods["FY24"]["net_profit_official"], ixm_periods["FY24"]["rev"], 2), D("0.72"), D("0.01"))
check_eq("IXM FY24期末ROE(%)", pct(ixm_periods["FY24"]["net_profit_official"], ixm_periods["FY24"]["equity"], 2), D("14.86"), D("0.02"))
check_eq("IXM 9M26 IFRS毛利(亿)", D(str(ixm_recon["9M26"]["ifrs_gp_yi"])), D("34.91"), D("0.02"))

# IXM 底向上净利拆桥估算（锚定 FY24 已核 13.53 亿归母净利与 IFRS 毛利 39.18 亿 -> 费用+财务+税约 25.65 亿）
# FY24: IFRS 毛利 39.18 亿 − 归母净利 13.53 亿 = 运营费用/物流仓储/贸易融资利息/14.7%税 共 25.65 亿（转化率 34.53%）
ixm_fy24_conv = D("13.53") / D(str(ixm_recon["FY24"]["ifrs_gp_yi"]))
ixm_fy25_est_low = D(str(ixm_recon["FY25"]["ifrs_gp_yi"])) * D("0.30")
ixm_fy25_est_high = D(str(ixm_recon["FY25"]["ifrs_gp_yi"])) * D("0.36")
ixm_9m26_ann_ifrs_gp = D(str(ixm_recon["9M26"]["ifrs_gp_yi"])) * D("4") / D("3")
ixm_26e_est_low = ixm_9m26_ann_ifrs_gp * D("0.28")
ixm_26e_est_high = ixm_9m26_ann_ifrs_gp * D("0.35")
check_eq("IXM FY24 IFRS毛利转净利留存率(%)", ixm_fy24_conv * 100, D("34.53"), D("0.10"))

# ============================================================
# 6. 刚果（金）高税制、ISPE 超额利润税冲击与 TFM $8 亿和解双轨拆解
# ============================================================
tax_hist = {
    "FY23": {"ebt": D("132.08"), "levy": D("30.84"), "royalty_in_levy": None, "cit": D("46.77")},
    "FY24": {"ebt": D("251.24"), "levy": D("41.35"), "royalty_in_levy": D("36.74"), "cit": D("96.65")},
    "25H1": {"ebt": D("149.03"), "levy": D("18.52"), "royalty_in_levy": D("16.36"), "cit": D("50.60")},
    "FY25": {"ebt": D("351.61"), "levy": D("33.66"), "royalty_in_levy": D("28.94"), "cit": D("111.34")},
    "26H1": {"ebt": D("257.05"), "levy": D("24.57"), "royalty_in_levy": D("21.20"), "cit": D("72.55")},
    "9M26": {"ebt": D("387.10"), "levy": D("38.54"), "royalty_in_levy": None, "cit": D("110.18")},
    "TTM_26Q3": {"ebt": D("498.03"), "levy": D("46.12"), "royalty_in_levy": None, "cit": D("145.73")},
}
for per, v in tax_hist.items():
    v["etr_pct"] = pct(v["cit"], v["ebt"], 2)
    if v["royalty_in_levy"] is not None:
        v["royalty_share_pct"] = pct(v["royalty_in_levy"], v["levy"], 2)

check_eq("FY24 ETR(%)", tax_hist["FY24"]["etr_pct"], D("38.47"), D("0.02"))
check_eq("FY25 ETR(%)", tax_hist["FY25"]["etr_pct"], D("31.67"), D("0.02"))
check_eq("26H1 ETR(%)", tax_hist["26H1"]["etr_pct"], D("28.22"), D("0.02"))
check_eq("9M26 ETR(%)", tax_hist["9M26"]["etr_pct"], D("28.46"), D("0.02"))
check_eq("26H1 资源税及权利金占税金及附加(%)", tax_hist["26H1"]["royalty_share_pct"], D("86.28"), D("0.10"))

# 所得税调节表拆解（25AR p.182, 26H1 p.180）
# FY25: 351.61亿 * 15% = 52.74亿; 他国税率差 +49.51亿; 不可抵扣 +14.09亿 -> 合计 111.34亿
# 26H1: 257.05亿 * 15% = 38.56亿; 他国税率差 +31.21亿; 不可抵扣 +5.18亿 -> 合计 72.55亿
check_eq("FY25他国税率差拉高ETR(pctpt)", pct(D("49.5140"), D("351.6139"), 2), D("14.08"), D("0.02"))
check_eq("26H1他国税率差拉高ETR(pctpt)", pct(D("31.2072"), D("257.0480"), 2), D("12.14"), D("0.02"))

# 刚果(金) ISPE 超额利润税尾部冲击测算
# 锚定刚果(金)年化矿山税前毛利基数（26H1 刚果金毛利 230.73 亿，扣折旧管理权利金后稳态年化 EBT 约 320–360 亿元；取中性 340 亿元，洛钼穿透权益 77.05%）
drc_ebt_ann = D("340.0")
drc_eq_w = D("0.7705")
ispe_scenarios = {}
for label, eff_cit in [("基准30%(未触发/已对冲)", D("0.30")), ("轻度触发35%", D("0.35")), ("中度触发40%", D("0.40")), ("严厉触发45%", D("0.45"))]:
    delta_rate = eff_cit - D("0.30")
    tax_hit = drc_ebt_ann * delta_rate
    attr_hit = tax_hit * drc_eq_w
    ispe_scenarios[label] = {
        "eff_cit_pct": rf(eff_cit * 100, 1),
        "add_tax_yi": rf(tax_hit, 2),
        "attr_np_hit_yi": rf(attr_hit, 2),
        "pct_of_9m26_ann_pct": rf(pct(attr_hit, ann_attr_9m26_yi, 2), 2),
    }
check_eq("ISPE中度40%归母年冲击(亿)", D(str(ispe_scenarios["中度触发40%"]["attr_np_hit_yi"])), D("26.20"), D("0.02"))

# TFM $8 亿和解协议余额追踪（24YE -> 25YE -> 26H1，25AR p.174, 26H1 p.165/170）
# 26H1 长期权益金应付款 9.50 亿 + 一年内到期其他负债 7.44 亿 = 16.94 亿；25YE = 16.32 + 7.39 = 23.71 亿；26H1 支付现金 6.92 亿（25FY 8.66 亿）
tfm_roy_25ye = D("16.3163") + D("7.3903")
tfm_roy_26h1 = D("9.4972") + D("7.4442")
check_eq("TFM和解应付25YE总额(亿)", r(tfm_roy_25ye, 2), D("23.71"), D("0.02"))
check_eq("TFM和解应付26H1总额(亿)", r(tfm_roy_26h1, 2), D("16.94"), D("0.02"))

# ============================================================
# 7. 非对称三重漏损模型、七矿种敏感性与升级版 4×4 铜 × 钴矩阵
# ============================================================
# 边际留存系数 R = (1 - 矿口税/权利金) * (1 - 边际CIT) * (1 - 少数股东分流)
retention = {
    "铜_中周期": {"roy": D("0.035"), "cit": D("0.30"), "mi": D("0.2295")},      # 77.05% 加权权益
    "铜_高位压力": {"roy": D("0.035"), "cit": D("0.35"), "mi": D("0.2295")},    # 高位含5% ISPE风险缓冲
    "钴_全档": {"roy": D("0.10"), "cit": D("0.30"), "mi": D("0.2550")},         # 偏重 KFM 71.25%
    "金_巴西": {"roy": D("0.015"), "cit": D("0.1525"), "mi": D("0.00")},        # 1.5% CFEM, 15.25% SUDAM/SUDENE
    "钨_国内": {"roy": D("0.088"), "cit": D("0.15"), "mi": D("0.00")},          # 6.5%资源税 + 2.3%出让收益, 15%高新
    "钼_国内": {"roy": D("0.103"), "cit": D("0.15"), "mi": D("0.10")},          # 8%资源税 + 2.3%出让收益, 含联营上房沟稀释
    "铌_巴西": {"roy": D("0.020"), "cit": D("0.34"), "mi": D("0.00")},          # 巴西法定 34% CIT
    "磷肥_巴西": {"roy": D("0.020"), "cit": D("0.34"), "mi": D("0.00")},
}
for k, v in retention.items():
    v["R"] = (D("1") - v["roy"]) * (D("1") - v["cit"]) * (D("1") - v["mi"])

check_eq("铜中周期归母留存系数R", r(retention["铜_中周期"]["R"], 4), D("0.5205"), D("0.0002"))
check_eq("铜高位压力归母留存系数R", r(retention["铜_高位压力"]["R"], 4), D("0.4833"), D("0.0002"))
check_eq("钴全档归母留存系数R", r(retention["钴_全档"]["R"], 4), D("0.4694"), D("0.0002"))
check_eq("巴西金归母留存系数R", r(retention["金_巴西"]["R"], 4), D("0.8348"), D("0.0002"))
check_eq("钨国内归母留存系数R", r(retention["钨_国内"]["R"], 4), D("0.7752"), D("0.0002"))

# 七矿种价格 ±10% 敏感性（锚定 9M26 年化销售量与实现均价，金按 251 天折算全年）
ann_vols = {
    "铜": prod_data["铜"]["9M26"]["sales"] * D("4") / D("3"),                   # 756,311 吨
    "钴": prod_data["钴"]["9M26"]["sales"] * D("4") / D("3"),                   # 16,881 吨（低销基数）
    "金": prod_data["金"]["9M26"]["sales"] * D("365") / D("251"),               # 229,854 oz
    "钼": prod_data["钼"]["9M26"]["sales"] * D("4") / D("3"),                   # 12,997 吨
    "钨": prod_data["钨"]["9M26"]["sales"] * D("4") / D("3"),                   # 5,107 吨
    "铌": prod_data["铌"]["9M26"]["sales"] * D("4") / D("3"),                   # 11,135 吨
    "磷肥": prod_data["磷肥"]["9M26"]["sales"] * D("4") / D("3"),               # 1,123,587 吨
}
sens_table = []
for m, rk_up, rk_dn in [
    ("铜", "铜_高位压力", "铜_中周期"),
    ("钨", "钨_国内", "钨_国内"),
    ("钼", "钼_国内", "钼_国内"),
    ("金", "金_巴西", "金_巴西"),
    ("磷肥", "磷肥_巴西", "磷肥_巴西"),
    ("铌", "铌_巴西", "铌_巴西"),
    ("钴", "钴_全档", "钴_全档"),
]:
    asp = unit_metrics[m]["9M26"]["asp"]
    rev_ann = ann_vols[m] * asp / E8
    drev_10 = rev_ann * D("0.10")
    up_np = drev_10 * retention[rk_up]["R"]
    dn_np = drev_10 * retention[rk_dn]["R"]
    sens_table.append({
        "metal": m,
        "ann_vol": rf(ann_vols[m], 0),
        "asp": rf(asp, 2),
        "ann_rev_yi": rf(rev_ann, 2),
        "up_10pct_yi": rf(up_np, 2),
        "dn_10pct_yi": rf(-dn_np, 2),
        "pct_of_ann_attr_up": rf(pct(up_np, ann_attr_9m26_yi, 2), 2),
        "pct_of_ann_attr_dn": rf(pct(-dn_np, ann_attr_9m26_yi, 2), 2),
    })

check_eq("铜+10%归母弹性(亿)", D(str(sens_table[0]["up_10pct_yi"])), D("33.78"), D("0.05"))
check_eq("铜-10%归母弹性(亿)", D(str(sens_table[0]["dn_10pct_yi"])), D("-36.38"), D("0.05"))
check_eq("金±10%归母弹性(亿)", D(str(sens_table[3]["up_10pct_yi"])), D("5.71"), D("0.05"))

# 铜、金年化单位成本 +10% 通胀压测（仅扣 CIT 与 MI，不涉及矿口从价权利金）
cu_cost_10pct = (ann_vols["铜"] * cu_ucost_9m26 / E8) * D("0.10") * (D("1") - D("0.30")) * (D("1") - D("0.2295"))
au_cost_10pct = (ann_vols["金"] * unit_metrics["金"]["9M26"]["ucost"] / E8) * D("0.10") * (D("1") - D("0.1525"))
tot_cost_10pct_hit = cu_cost_10pct + au_cost_10pct
check_eq("铜金成本+10%归母侵蚀(亿)", r(tot_cost_10pct_hit, 2), D("18.51"), D("0.05"))

# 升级版非对称 4×4 盈利矩阵（铜实现价 × 钴有效年外销量）
# 校准锚：9M26 年化归母 320.26 亿；铜年化销量 75.6311 万吨，9M26 均价 92,408 元/吨；钴年化销量 1.6881 万吨
# 分段拐点设在 75,000 元/吨：>75k 按 R=0.4833（含 ISPE 风险缓冲），<=75k 按 R=0.5205；钴增销稳态单吨归母净利按 10.0 万元/吨（与立项口径对齐且考虑近 14% MI+税+权）
p_cu_anchor = unit_metrics["铜"]["9M26"]["asp"]
cu_kink = D("75000")
v_co_anchor = ann_vols["钴"] / E4  # 1.6881 万吨
co_net_per_wt = D("1.0")            # 每万吨钴增销对应 10 亿元归母净利（= 10 万元/吨）

def cu_delta_np(p_cu):
    if p_cu <= p_cu_anchor:
        if p_cu >= cu_kink:
            return (p_cu - p_cu_anchor) * ann_vols["铜"] / E8 * retention["铜_高位压力"]["R"]
        else:
            part_hi = (cu_kink - p_cu_anchor) * ann_vols["铜"] / E8 * retention["铜_高位压力"]["R"]
            part_mid = (p_cu - cu_kink) * ann_vols["铜"] / E8 * retention["铜_中周期"]["R"]
            return part_hi + part_mid
    else:
        return (p_cu - p_cu_anchor) * ann_vols["铜"] / E8 * retention["铜_高位压力"]["R"]

cu_grid = [D("60000"), D("70000"), D("80000"), D("90000")]
co_grid_wt = [D("0"), D("1.6881"), D("3.12"), D("6.00")]  # 0吨(重封) / 1.69万(9M26) / 3.12万(配额) / 6.00万(放开去库)

matrix_4x4 = []
for p_cu in cu_grid:
    row = {"p_cu": int(p_cu), "cells": {}}
    d_cu = cu_delta_np(p_cu)
    for v_co in co_grid_wt:
        d_co = (v_co - v_co_anchor) * co_net_per_wt * D("10")  # Wait: 1 万吨 * 10 万元/吨 = 10 亿元！
        # Fix: v_co_wt is in 万吨, 10 万元/吨 = 10 亿元 / 万吨!
        d_co = (v_co - v_co_anchor) * D("10")
        np_val = ann_attr_9m26_yi + d_cu + d_co
        pe_a = mv_a_yi / np_val
        pe_h = mv_h_yi / np_val
        roe = np_val / bv_26q3_yi * D("100")
        row["cells"][str(v_co)] = {
            "attr_np_yi": rf(np_val, 1),
            "pe_a": rf(pe_a, 2),
            "pe_h": rf(pe_h, 2),
            "roe_pct": rf(roe, 2),
        }
    matrix_4x4.append(row)

# 核对矩阵锚点：70k / 3.12 万吨（配额全兑现）、60k / 0 吨（周期底+全面封关）
# 注：非对称矩阵引入了“高位 ISPE 风险缓冲(0.4833)→中周期恢复(0.5205)”的削峰填谷效应，因此相比立项静态 0.56 在下行区多留存约 +3~+7 亿元
check_eq("矩阵[70k, 3.12万t]归母(亿)", D(str(matrix_4x4[1]["cells"]["3.12"]["attr_np_yi"])), D("251.3"), D("0.2"))
check_eq("矩阵[60k, 0万t]归母(亿)", D(str(matrix_4x4[0]["cells"]["0"]["attr_np_yi"])), D("180.7"), D("0.2"))
check_eq("矩阵[60k, 0万t]H股PE", D(str(matrix_4x4[0]["cells"]["0"]["pe_h"])), D("11.45"), D("0.02"))
check_eq("矩阵[80k, 3.12万t]H股PE", D(str(matrix_4x4[2]["cells"]["3.12"]["pe_h"])), D("7.12"), D("0.05"))

# 巴西四金矿高成本单列敏感性（229,854 oz 年化，底层含非 PPA 现金+维持约 $2,350/oz vs 含 PPA 账面 $2,758/oz）
br_au_sens = {}
for au_usd in [D("2500"), D("3000"), D("3500"), D("4440")]:
    rev_yi = ann_vols["金"] * au_usd * fx_frozen / E8
    # 账面 COGS 按 9M26 18,489 元/oz 静态不变，另计 1.5% CFEM 及 15.25% CIT，并扣约 2.5 亿财务/管费
    cogs_yi = ann_vols["金"] * unit_metrics["金"]["9M26"]["ucost"] / E8
    ebt_yi = rev_yi * (D("1") - D("0.015")) - cogs_yi - D("2.50")
    np_yi = ebt_yi * (D("1") - D("0.1525")) if ebt_yi > 0 else ebt_yi
    br_au_sens[str(au_usd)] = {"rev_yi": rf(rev_yi, 2), "ebt_yi": rf(ebt_yi, 2), "np_yi": rf(np_yi, 2)}

check_true("巴西金矿在$3000/oz接近盈亏线", D("-2.0") <= D(str(br_au_sens["3000"]["np_yi"])) <= D("4.0"))
check_true("巴西金矿在$2500/oz显著亏损", D(str(br_au_sens["2500"]["np_yi"])) < D("-5.0"))

# ============================================================
# 8. 三大“铜金第二曲线 + 钴库房”梦想期权客观分层估值（防双计）
# ============================================================
# 8.1 期权1：刚果（金）铜增量（KFM 二期 +10 万t，71.25% 权益；景气档另计 TFM 远期扩产 +10 万t，80% 权益）
# KFM 二期：总投 $10.84 亿（72.39 亿），余投 $3.98 亿（26.68 亿），2027 投产
# 含折旧全成本（硫化矿转向）：保守 3.90 / 中性 3.60 / 景气 3.40 万元/t
kfm2_capex_tot_yi = D("10.84") * fx_frozen
kfm2_rem_capex_yi = (D("10.84") - D("6.86")) * fx_frozen
kfm2_cases = {}
for sc, p_cu, ucost, tfm_add in [
    ("保守", D("65000"), D("39000"), D("0")),
    ("中性", D("75000"), D("36000"), D("0")),
    ("景气", D("85000"), D("34000"), D("100000")),
]:
    rev_kfm = D("100000") * p_cu / E8
    ebt_kfm = rev_kfm * (D("1") - D("0.035")) - D("100000") * ucost / E8
    np_kfm_100 = ebt_kfm * (D("1") - D("0.30"))
    roic_kfm = np_kfm_100 / kfm2_capex_tot_yi * D("100")
    attr_kfm = np_kfm_100 * D("0.7125")
    pv_kfm = attr_kfm * D("11.0") * D("0.85")
    attr_tfm = D("0")
    pv_tfm = D("0")
    if tfm_add > 0:
        rev_tfm = tfm_add * p_cu / E8
        ebt_tfm = rev_tfm * (D("1") - D("0.035")) - tfm_add * D("36000") / E8
        attr_tfm = ebt_tfm * (D("1") - D("0.35")) * D("0.80")
        pv_tfm = attr_tfm * D("11.0") * D("0.55")
    kfm2_cases[sc] = {
        "attr_kfm_yi": rf(attr_kfm, 2),
        "roic_kfm_pct": rf(roic_kfm, 2),
        "pv_kfm_yi": rf(pv_kfm, 1),
        "attr_tfm_yi": rf(attr_tfm, 2),
        "pv_tfm_yi": rf(pv_tfm, 1),
        "tot_attr_yi": rf(attr_kfm + attr_tfm, 2),
        "tot_pv_yi": rf(pv_kfm + pv_tfm, 1),
    }

check_eq("期权1-KFM二期中性归母(亿)", D(str(kfm2_cases["中性"]["attr_kfm_yi"])), D("18.14"), D("0.05"))
check_eq("期权1-KFM二期中性ROIC(%)", D(str(kfm2_cases["中性"]["roic_kfm_pct"])), D("35.04"), D("0.10"))
check_eq("期权1-KFM二期中性现值(亿)", D(str(kfm2_cases["中性"]["pv_kfm_yi"])), D("169.6"), D("0.5"))

# 8.2 期权2：厄瓜多尔奥丁矿业（Cangrejos，100% 权益，2029 拟投产；绝不重复计入已在产巴西金矿！）
# 锚定 2023 PFS：年产金 37.1 万 oz + 铜 4,100 万 lb (1.86 万吨)；2026-04 开采协议总投 $17 亿（重估全投 = 已付净现金 35.62 亿 + 后续 $17 亿 ≈ 149.59 亿元）
# 扣除 Wheaton 4.4% 流净漏损：4.4% * (1 - 18%) = 3.608% 黄金毛收入损失
# 厄瓜多尔法定抽成：5% NSR + 15% 利润分享 + 25% CIT（对税后利润分享基数，合并综合所得税约 1 - (1-0.15)*(1-0.25) = 36.25%）
odin_capex_rem_yi = D("17.0") * fx_frozen
odin_tot_capital_yi = D("35.62") + odin_capex_rem_yi  # 149.59 亿元（含已付28.43+7.19回购流）
odin_au_oz = D("371000")
odin_cu_lb = D("41000000")
odin_wheaton_leak = D("0.044") * (D("1") - D("0.18"))  # 3.608%
odin_cases = {}
for sc, au_usd, cu_usd_lb, aisc_net_usd in [
    ("保守", D("2800"), D("3.75"), D("1250")),
    ("中性", D("3500"), D("4.25"), D("1100")),
    ("景气", D("4200"), D("4.75"), D("950")),
]:
    # 注意：PFS AISC 已是净铜副产品抵减后；但因铜价与 AISC 挂钩，直接以“毛金+毛铜收入 − 含折旧全口径现金与维持成本 − 金属流 − NSR − 36.25% 利润分享与税”更透明
    # 重估全成本（不含铜副产，按 AISC + 含折旧 ~$300/oz + 铜抵减加回约 $420/oz）-> 或直接采用：总收入 = 金 + 铜；净成本 = aisc_net_usd * oz + 铜收入(还原) + 折旧摊销(~$350/oz)
    # 简便无重复口径：税前矿山经营现金流(含铜副产净额) = (au_usd * (1 - wheaton_leak - 0.05) - aisc_net_usd - D("250")) * odin_au_oz
    # 再加上铜价超基准($3.75)的额外副产增收 (cu_usd_lb - 3.75) * odin_cu_lb * (1 - 0.05)
    au_rev_usd = au_usd * odin_au_oz
    cu_bonus_usd = (cu_usd_lb - D("3.75")) * odin_cu_lb * D("0.95")
    wheaton_cost_usd = au_rev_usd * odin_wheaton_leak
    nsr_usd = (au_rev_usd * D("0.05")) + (D("3.75") * odin_cu_lb * D("0.05"))
    # 全口径成本（在原 PFS AISC $671 基础上已重估至 $1,250 / $1,100 / $950，另加新增重估 Capex 折旧 $350/oz）
    all_cost_usd = (aisc_net_usd + D("350")) * odin_au_oz
    ebt_usd = au_rev_usd - wheaton_cost_usd - nsr_usd - all_cost_usd + cu_bonus_usd
    np_usd = ebt_usd * (D("1") - D("0.3625"))
    np_yi = np_usd * fx_frozen / E8
    roic_odin = np_yi / odin_tot_capital_yi * D("100")
    pv_odin = np_yi * D("11.0") * D("0.55")
    odin_cases[sc] = {
        "ebt_yi": rf(ebt_usd * fx_frozen / E8, 2),
        "attr_np_yi": rf(np_yi, 2),
        "roic_pct": rf(roic_odin, 2),
        "pv_yi": rf(pv_odin, 1),
    }

check_eq("期权2-奥丁中性归母(亿)", D(str(odin_cases["中性"]["attr_np_yi"])), D("28.23"), D("0.10"))
check_eq("期权2-奥丁中性ROIC(%)", D(str(odin_cases["中性"]["roic_pct"])), D("18.87"), D("0.10"))
check_eq("期权2-奥丁中性现值(亿)", D(str(odin_cases["中性"]["pv_yi"])), D("170.8"), D("0.5"))

# 8.3 期权3：195,852 吨滞销钴库房一次性变现（直接取自第 1 章 4×4 矩阵，严禁乘 PE！）
# 保守: 25% @ $15/lb = 23.7 亿；中性: 50% @ $20-25/lb 均值为 (75.5+103.7)/2 = 89.6 亿；景气: 100% @ $25/lb = 207.3 亿
co_wh_cases = {
    "保守": {"gross_yi": D("23.7"), "disc": D("0.65")},
    "中性": {"gross_yi": D("89.6"), "disc": D("0.65")},
    "景气": {"gross_yi": D("207.3"), "disc": D("0.65")},
}
for sc, v in co_wh_cases.items():
    v["pv_yi"] = rf(v["gross_yi"] * v["disc"], 1)

# 汇总三大梦想期权条件现值（严防双计：KFM二期 + 奥丁 + 钴库房一次性现值）
opt_summary = {}
for sc in ["保守", "中性", "景气"]:
    tot_pv = D(str(kfm2_cases[sc]["tot_pv_yi"])) + D(str(odin_cases[sc]["pv_yi"])) + D(str(co_wh_cases[sc]["pv_yi"]))
    tot_steady_np = D(str(kfm2_cases[sc]["tot_attr_yi"])) + D(str(odin_cases[sc]["attr_np_yi"]))
    opt_summary[sc] = {
        "steady_recurring_np_yi": rf(tot_steady_np, 2),
        "kfm_tfm_pv_yi": kfm2_cases[sc]["tot_pv_yi"],
        "odin_pv_yi": odin_cases[sc]["pv_yi"],
        "cobalt_wh_pv_yi": co_wh_cases[sc]["pv_yi"],
        "total_pv_yi": rf(tot_pv, 1),
        "pct_h_mv": rf(pct(tot_pv, mv_h_yi, 2), 2),
        "pct_a_mv": rf(pct(tot_pv, mv_a_yi, 2), 2),
    }

check_eq("三大期权汇总[保守]现值(亿)", D(str(opt_summary["保守"]["total_pv_yi"])), D("216.0"), D("0.5"))
check_eq("三大期权汇总[中性]现值(亿)", D(str(opt_summary["中性"]["total_pv_yi"])), D("398.6"), D("0.5"))
check_eq("三大期权汇总[景气]现值(亿)", D(str(opt_summary["景气"]["total_pv_yi"])), D("755.1"), D("0.5"))
check_eq("三大期权[中性]占H股市值(%)", D(str(opt_summary["中性"]["pct_h_mv"])), D("19.26"), D("0.05"))

# ============================================================
# 输出结果与断言检验
# ============================================================
print(f"Total checks: {passed + failed}, Passed: {passed}, Failed: {failed}")
if failed > 0:
    raise SystemExit(1)

out = {
    "meta": {
        "company": "洛阳栾川钼业集团股份有限公司",
        "codes": ["603993.SH", "03993.HK"],
        "chapter": "第2章｜矿山全球成本曲线 vs IXM 贸易真实盈利模型、刚果金税制与“铜金第二曲线”梦想期权审计",
        "trade_date_frozen": "2026-12-24",
        "report_date": "2026-12-25",
        "checks_passed": passed,
        "checks_failed": failed,
        "checks_total": passed + failed,
        "disclaimer": "仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "anchor": {
        "px_a_cny": float(px_a),
        "px_h_hkd": float(px_h_hkd),
        "fx_usd_cny_frozen": float(fx_frozen),
        "mv_a_yi": rf(mv_a_yi, 2),
        "mv_h_yi": rf(mv_h_yi, 2),
        "bv_26q3_yi": float(bv_26q3_yi),
        "ann_attr_9m26_yi": rf(ann_attr_9m26_yi, 2),
    },
    "unit_metrics": {
        p: {
            per: {
                k: rf(v, 2) if k != "gm_pct" else float(v)
                for k, v in d.items()
            }
            for per, d in pdict.items()
        }
        for p, pdict in unit_metrics.items()
    },
    "cost_components_fy25_k": {
        k: {kk: int(vv) for kk, vv in d.items()} for k, d in cost_comp_25_k.items()
    },
    "da_group_yi": {
        "FY24": rf(da_fy24 / E8, 2),
        "FY25": rf(da_fy25 / E8, 2),
        "26H1": rf(da_26h1 / E8, 2),
        "cu_da_share_fy24_pct": rf(cu_da_share_24, 2),
        "cu_da_share_fy25_pct": rf(cu_da_share_25, 2),
    },
    "copper_c1_bridge": {
        "cogs_9m26_cny_t": rf(cu_ucost_9m26, 2),
        "cogs_9m26_usd_lb_frozen": rf(cu_cogs_9m26_usd_frozen, 3),
        "cogs_9m26_usd_lb_avg705": rf(cu_cogs_9m26_usd_avg, 3),
        "cash_ex_credit_usd_lb_frozen": rf(cu_cash_ex_credit_usd_frozen, 3),
        "cash_ex_credit_usd_lb_avg705": rf(cu_cash_ex_credit_usd_avg, 3),
        "co_credit_9m26_usd_lb_frozen": rf(cny_t_to_usd_lb(co_credit_9m26_cny_t, fx_frozen), 3),
        "c1_after_co_9m26_usd_lb_frozen": rf(cu_c1_after_co_9m26_frozen, 3),
        "c1_after_co_9m26_usd_lb_avg705": rf(cu_c1_after_co_9m26_avg, 3),
        "c1_zero_co_plus_royalty_frozen": rf(cu_c1_with_royalty_no_co_frozen, 3),
        "c1_zero_co_plus_royalty_avg705": rf(cu_c1_with_royalty_no_co_avg, 3),
        "c1_with_co_plus_royalty_frozen": rf(cu_c1_with_royalty_and_co_frozen, 3),
        "c1_fy24_avg712": rf(cu_c1_fy24_avg, 3),
        "c1_fy25_avg715": rf(cu_c1_fy25_avg, 3),
    },
    "brazil_gold_shell": {
        "ppa_noncurr_add_yi": rf(br_au_noncurr_add / E8, 2),
        "cogs_26h1_usd_oz_frozen": rf(br_au_cogs_usd_26h1_frozen, 1),
        "cogs_26h1_usd_oz_avg700": rf(br_au_cogs_usd_26h1_avg, 1),
        "cogs_9m26_usd_oz_frozen": rf(br_au_cogs_usd_9m26_frozen, 1),
        "cogs_26q3_usd_oz_frozen": rf(br_au_cogs_usd_26q3_frozen, 1),
        "est_5m_ppa_da_yi": rf(br_au_est_da_5m_mid / E8, 2),
        "est_5m_ppa_da_usd_oz": rf(br_au_est_da_per_oz_usd, 1),
        "est_cash_cogs_usd_oz_frozen": rf(br_au_est_cash_cogs_oz_usd, 1),
        "gold_price_sensitivity": br_au_sens,
    },
    "ixm_mirror": {
        "reconciliation": ixm_recon,
        "fy24_ifrs_to_np_conv_pct": rf(ixm_fy24_conv * 100, 2),
        "fy25_np_est_range_yi": [rf(ixm_fy25_est_low, 1), rf(ixm_fy25_est_high, 1)],
        "fy26e_np_est_range_yi": [rf(ixm_26e_est_low, 1), rf(ixm_26e_est_high, 1)],
    },
    "tax_and_ispe": {
        "tax_history": {
            per: {k: float(v) if v is not None else None for k, v in d.items()}
            for per, d in tax_hist.items()
        },
        "ispe_scenarios": ispe_scenarios,
        "tfm_settlement_25ye_yi": rf(tfm_roy_25ye, 2),
        "tfm_settlement_26h1_yi": rf(tfm_roy_26h1, 2),
    },
    "retention_coefficients": {
        k: {kk: rf(vv, 4) for kk, vv in d.items()} for k, d in retention.items()
    },
    "sensitivity_10pct": sens_table,
    "cost_inflation_10pct_hit_yi": rf(tot_cost_10pct_hit, 2),
    "matrix_4x4": matrix_4x4,
    "dream_options": {
        "kfm_tfm_copper": kfm2_cases,
        "odin_cangrejos": odin_cases,
        "cobalt_warehouse": {
            k: {"gross_yi": float(v["gross_yi"]), "disc": float(v["disc"]), "pv_yi": v["pv_yi"]}
            for k, v in co_wh_cases.items()
        },
        "summary": opt_summary,
    },
    "checks": checks,
}

out_path = Path(__file__).resolve().parent / "洛阳钼业_第二章成本曲线IXM贸易税制与梦想期权复算_20261225.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("Saved JSON:", out_path)
