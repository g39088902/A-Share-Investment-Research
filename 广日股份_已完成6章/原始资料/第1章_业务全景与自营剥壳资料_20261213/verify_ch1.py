"""
广日股份 (600894.SH) 第一章 零残差 Decimal 复算与一致性校验脚本
覆盖期间：2020–2026Q3（含 TTM 与 2026Q1/Q2/Q3 单季推导、会计准则重述对比）
输出文件：../业务全景与自营剥壳复算数据_20261213.json
"""

from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

D = Decimal


def q2(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def q4(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def pct(num: Decimal, den: Decimal) -> Decimal:
    if den == 0:
        return D("0.00")
    return ((num / den) * D("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def wan(val: Decimal) -> Decimal:
    return (val / D("10000")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def yi(val: Decimal) -> Decimal:
    return (val / D("100000000")).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


class Verifier:
    def __init__(self) -> None:
        self.checks = []
        self.failures = []

    def assert_eq(self, name: str, actual: Decimal, expected: Decimal, tol: Decimal = D("0.00")) -> None:
        diff = abs(actual - expected)
        ok = diff <= tol
        self.checks.append({
            "name": name,
            "actual": str(actual),
            "expected": str(expected),
            "diff": str(diff),
            "tol": str(tol),
            "passed": ok,
        })
        if not ok:
            self.failures.append(f"FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}")

    def assert_true(self, name: str, cond: bool, detail: str = "") -> None:
        self.checks.append({
            "name": name,
            "actual": str(cond),
            "expected": "True",
            "diff": detail,
            "tol": "0",
            "passed": bool(cond),
        })
        if not cond:
            self.failures.append(f"FAIL [{name}]: {detail}")


v = Verifier()

# ---------------------------------------------------------------------------
# 1. 冻结估值锚点（2026-12-11 收盘 + 2026Q3 资产负债表 + TTM）
# ---------------------------------------------------------------------------
anchor = {
    "close_date": "2026-12-11",
    "price": D("7.66"),
    "shares_26q3": D("847206229"),  # 2026Q3 实收资本（元/股）
    "equity_parent_26q3": D("8757491560.33"),
    "minorities_26q3": D("370812977.66"),
    "equity_total_26q3": D("9128304537.99"),
    "cash_total_26q3": D("3952455195.78"),
    "cash_equiv_26q3": D("3803430614.92"),  # 2026Q3 现金流量表期末现金及现金等价物余额
    "st_debt_26q3": D("474888214.38"),
    "current_lt_debt_26q3": D("4533491.88"),
    "lt_debt_26q3": D("0.00"),
    "lease_liab_26q3": D("4236493.44"),
    "ttm_div_per_share": D("0.50"),  # 2025年报每10股派4.0元 + 2026半年报每10股派1.0元
}

mkt_cap = q2(anchor["price"] * anchor["shares_26q3"])
bvps = q4(anchor["equity_parent_26q3"] / anchor["shares_26q3"])
pb = q4(anchor["price"] / bvps)
gross_interest_debt = anchor["st_debt_26q3"] + anchor["current_lt_debt_26q3"] + anchor["lt_debt_26q3"] + anchor["lease_liab_26q3"]
restricted_cash_26q3 = anchor["cash_total_26q3"] - anchor["cash_equiv_26q3"]
net_cash_gross = anchor["cash_total_26q3"] - gross_interest_debt
net_cash_avail = anchor["cash_equiv_26q3"] - gross_interest_debt
div_yield_ttm = pct(anchor["ttm_div_per_share"], anchor["price"])

v.assert_eq("A01_equity_total_26q3", anchor["equity_parent_26q3"] + anchor["minorities_26q3"], anchor["equity_total_26q3"])
v.assert_eq("A02_mkt_cap_yi", yi(mkt_cap), D("64.8960"))
v.assert_eq("A03_bvps_26q3", bvps, D("10.3369"))
v.assert_eq("A04_pb_26q3", pb, D("0.7410"))
v.assert_eq("A05_net_cash_gross_yi", yi(net_cash_gross), D("34.6880"))
v.assert_eq("A06_net_cash_avail_yi", yi(net_cash_avail), D("33.1977"))
v.assert_eq("A07_div_yield_pct", div_yield_ttm, D("6.53"))

# ---------------------------------------------------------------------------
# 2. 合并利润表主线（2020–2026Q3，全量口径）
# 注：2022_orig 来自 2022AR；2022_16 号调整来自 2023AR；2023_orig 来自 2023AR；
#     2023_18 号调整来自 2024AR（售后质保三包费重分类至营业成本 +11,518,536.26）
# ---------------------------------------------------------------------------
income_statements = {
    "2020": {
        "rev": D("6773440608.17"), "total_cost": D("6627610002.84"),
        "cogs": D("5825777478.03"), "tax_surcharge": D("30605634.16"),
        "sell": D("166959134.52"), "admin": D("405738193.99"),
        "rd": D("228681385.04"), "fin": D("-30151822.90"),
        "int_exp": D("3900611.63"), "int_inc": D("30556464.99"),
        "other_inc": D("21392361.71"), "inv_inc": D("596546362.18"),
        "assoc_inc": D("474088499.14"), "fv_chg": D("8213500.59"),
        "credit_imp": D("-11203896.59"), "asset_imp": D("-20429109.50"),
        "asset_disp": D("32008.80"), "op_profit": D("740381832.52"),
        "non_op_inc": D("2782431.28"), "non_op_exp": D("3126114.94"),
        "ebt": D("740038148.86"), "tax": D("27604305.54"),
        "np": D("712433843.32"), "np_parent": D("712514330.41"),
        "np_minority": D("-80487.09"), "non_rec": D("94733297.10"),
        "ded_np": D("617781033.31"),
    },
    "2021": {
        "rev": D("7766847972.42"), "total_cost": D("7721243269.24"),
        "cogs": D("6877096584.08"), "tax_surcharge": D("30886770.11"),
        "sell": D("170279186.87"), "admin": D("433895310.33"),
        "rd": D("266282002.21"), "fin": D("-57196584.36"),
        "int_exp": D("5412063.21"), "int_inc": D("60860707.53"),
        "other_inc": D("16085767.13"), "inv_inc": D("640476325.43"),
        "assoc_inc": D("575303311.36"), "fv_chg": D("51633067.88"),
        "credit_imp": D("-71012402.46"), "asset_imp": D("-32796869.64"),
        "asset_disp": D("59415.15"), "op_profit": D("650050006.67"),
        "non_op_inc": D("5481457.10"), "non_op_exp": D("5650858.38"),
        "ebt": D("649880605.39"), "tax": D("9022008.41"),
        "np": D("640858596.98"), "np_parent": D("645195602.32"),
        "np_minority": D("-4337005.34"), "non_rec": D("84176806.09"),
        "ded_np": D("561018796.23"),
    },
    "2022_orig": {
        "rev": D("7063669781.38"), "total_cost": D("7063469772.68"),
        "cogs": D("6240030972.85"), "tax_surcharge": D("31236146.31"),
        "sell": D("162239433.21"), "admin": D("454652517.64"),
        "rd": D("249898466.73"), "fin": D("-74587764.06"),
        "int_exp": D("6024230.98"), "int_inc": D("81208963.87"),
        "other_inc": D("14063425.75"), "inv_inc": D("649415735.75"),
        "assoc_inc": D("614626914.75"), "fv_chg": D("-110446258.44"),
        "credit_imp": D("-28356130.58"), "asset_imp": D("-17601342.61"),
        "asset_disp": D("78570.90"), "op_profit": D("507354009.47"),
        "non_op_inc": D("4472715.55"), "non_op_exp": D("1523984.06"),
        "ebt": D("510302740.96"), "tax": D("8443276.23"),
        "np": D("501859464.73"), "np_parent": D("512457819.82"),
        "np_minority": D("-10598355.09"), "non_rec": D("-77053665.73"),
        "ded_np": D("589511485.55"),
    },
    "2022_r16": {  # 2023AR 比较期（解释16号重述税项后）
        "rev": D("7063669781.38"), "total_cost": D("7063469772.68"),
        "cogs": D("6240030972.85"), "tax_surcharge": D("31236146.31"),
        "sell": D("162239433.21"), "admin": D("454652517.64"),
        "rd": D("249898466.73"), "fin": D("-74587764.06"),
        "int_exp": D("6024230.98"), "int_inc": D("81208963.87"),
        "other_inc": D("14063425.75"), "inv_inc": D("649415735.75"),
        "assoc_inc": D("614626914.75"), "fv_chg": D("-110446258.44"),
        "credit_imp": D("-28356130.58"), "asset_imp": D("-17601342.61"),
        "asset_disp": D("78570.90"), "op_profit": D("507354009.47"),
        "non_op_inc": D("4472715.55"), "non_op_exp": D("1523984.06"),
        "ebt": D("510302740.96"), "tax": D("8278371.96"),
        "np": D("502024369.00"), "np_parent": D("512621001.11"),
        "np_minority": D("-10596632.11"), "non_rec": D("-77053665.73"),
        "ded_np": D("589674666.84"),
    },
    "2023_orig": {
        "rev": D("7384324806.25"), "total_cost": D("7332296268.71"),
        "cogs": D("6321521768.47"), "tax_surcharge": D("36153962.80"),
        "sell": D("257586359.77"), "admin": D("522783309.46"),
        "rd": D("291652053.22"), "fin": D("-97401185.01"),
        "int_exp": D("4818351.18"), "int_inc": D("105491119.90"),
        "other_inc": D("54075232.34"), "inv_inc": D("789508057.34"),
        "assoc_inc": D("774675896.28"), "fv_chg": D("3600467.10"),
        "credit_imp": D("-100953430.19"), "asset_imp": D("-72708807.00"),
        "asset_disp": D("24426.00"), "op_profit": D("725574483.13"),
        "non_op_inc": D("8135052.08"), "non_op_exp": D("4067205.64"),
        "ebt": D("729642329.57"), "tax": D("8354725.83"),
        "np": D("721287603.74"), "np_parent": D("761696447.82"),
        "np_minority": D("-40408844.08"), "non_rec": D("37266576.70"),
        "ded_np": D("724429871.12"),
    },
    "2023": {  # 2024AR 比较期（解释18号重述质保费用后）
        "rev": D("7384324806.25"), "total_cost": D("7332296268.71"),
        "cogs": D("6333040304.73"), "tax_surcharge": D("36153962.80"),
        "sell": D("246067823.51"), "admin": D("522783309.46"),
        "rd": D("291652053.22"), "fin": D("-97401185.01"),
        "int_exp": D("4818351.18"), "int_inc": D("105491119.90"),
        "other_inc": D("54075232.34"), "inv_inc": D("789508057.34"),
        "assoc_inc": D("774675896.28"), "fv_chg": D("3600467.10"),
        "credit_imp": D("-100953430.19"), "asset_imp": D("-72708807.00"),
        "asset_disp": D("24426.00"), "op_profit": D("725574483.13"),
        "non_op_inc": D("8135052.08"), "non_op_exp": D("4067205.64"),
        "ebt": D("729642329.57"), "tax": D("8354725.83"),
        "np": D("721287603.74"), "np_parent": D("761696447.82"),
        "np_minority": D("-40408844.08"), "non_rec": D("37266576.70"),
        "ded_np": D("724429871.12"),
    },
    "2024": {
        "rev": D("7260050439.09"), "total_cost": D("7195257489.22"),
        "cogs": D("6140821377.39"), "tax_surcharge": D("36706318.75"),
        "sell": D("249675034.94"), "admin": D("604128049.47"),
        "rd": D("263505494.15"), "fin": D("-99578785.48"),
        "int_exp": D("2813182.82"), "int_inc": D("105659203.08"),
        "other_inc": D("52273140.70"), "inv_inc": D("795720751.22"),
        "assoc_inc": D("725907815.22"), "fv_chg": D("19938396.02"),
        "credit_imp": D("-94102786.61"), "asset_imp": D("-36477879.67"),
        "asset_disp": D("22605.87"), "op_profit": D("802167177.40"),
        "non_op_inc": D("4037646.15"), "non_op_exp": D("2714504.91"),
        "ebt": D("803490318.64"), "tax": D("8283611.02"),
        "np": D("795206707.62"), "np_parent": D("811664257.03"),
        "np_minority": D("-16457549.41"), "non_rec": D("70212614.97"),
        "ded_np": D("741451642.06"),
    },
    "2025": {
        "rev": D("7245603231.30"), "total_cost": D("7049424187.65"),
        "cogs": D("6117745205.64"), "tax_surcharge": D("37303477.03"),
        "sell": D("242105133.74"), "admin": D("477733452.72"),
        "rd": D("248120405.96"), "fin": D("-73583487.44"),
        "int_exp": D("4487755.65"), "int_inc": D("81198392.31"),
        "other_inc": D("49877594.39"), "inv_inc": D("531222274.13"),
        "assoc_inc": D("507964229.30"), "fv_chg": D("41788366.76"),
        "credit_imp": D("-77466510.06"), "asset_imp": D("-14182426.30"),
        "asset_disp": D("1819741.19"), "op_profit": D("729238083.76"),
        "non_op_inc": D("6098683.16"), "non_op_exp": D("2057759.28"),
        "ebt": D("733279007.64"), "tax": D("11460854.99"),
        "np": D("721818152.65"), "np_parent": D("689310453.92"),
        "np_minority": D("32507698.73"), "non_rec": D("56425935.22"),
        "ded_np": D("632884518.70"),
    },
    "2024H1": {
        "rev": D("3214501562.50"), "total_cost": D("3203087197.78"),
        "cogs": D("2733899327.26"), "tax_surcharge": D("15889798.62"),
        "sell": D("121850279.79"), "admin": D("258820785.19"),
        "rd": D("125168988.30"), "fin": D("-52541981.38"),
        "int_exp": D("2160421.50"), "int_inc": D("56611679.64"),
        "other_inc": D("23877006.82"), "inv_inc": D("285679472.69"),
        "assoc_inc": D("252826662.67"), "fv_chg": D("-82351211.64"),
        "credit_imp": D("-5548889.67"), "asset_imp": D("-14997283.87"),
        "asset_disp": D("41249.85"), "op_profit": D("218114708.90"),
        "non_op_inc": D("1952599.83"), "non_op_exp": D("887567.80"),
        "ebt": D("219179740.93"), "tax": D("5282832.96"),
        "np": D("213896907.97"), "np_parent": D("234274229.86"),
        "np_minority": D("-20377321.89"), "non_rec": D("-74596822.74"),
        "ded_np": D("308871052.60"),
    },
    "2025H1": {
        "rev": D("3116466050.38"), "total_cost": D("3073634572.11"),
        "cogs": D("2648809737.36"), "tax_surcharge": D("15252195.38"),
        "sell": D("104455805.98"), "admin": D("226556159.54"),
        "rd": D("113644986.66"), "fin": D("-35084312.81"),
        "int_exp": D("1372646.25"), "int_inc": D("37059285.03"),
        "other_inc": D("20859823.11"), "inv_inc": D("153274615.59"),
        "assoc_inc": D("127182163.63"), "fv_chg": D("37811384.27"),
        "credit_imp": D("-13591467.09"), "asset_imp": D("-6990783.66"),
        "asset_disp": D("77259.94"), "op_profit": D("234272310.43"),
        "non_op_inc": D("1768934.66"), "non_op_exp": D("958981.72"),
        "ebt": D("235082263.37"), "tax": D("4262919.01"),
        "np": D("230819344.36"), "np_parent": D("222852831.42"),
        "np_minority": D("7966512.94"), "non_rec": D("42569826.26"),
        "ded_np": D("180283005.16"),
    },
    "2026H1": {
        "rev": D("3119942000.77"), "total_cost": D("3103878005.71"),
        "cogs": D("2707572852.07"), "tax_surcharge": D("17897029.34"),
        "sell": D("104957490.22"), "admin": D("199970167.06"),
        "rd": D("103708908.05"), "fin": D("-30228441.03"),
        "int_exp": D("1478935.78"), "int_inc": D("34130335.82"),
        "other_inc": D("22355669.21"), "inv_inc": D("150974048.31"),
        "assoc_inc": D("118818949.94"), "fv_chg": D("-33756911.81"),
        "credit_imp": D("-10022278.98"), "asset_imp": D("-2434133.13"),
        "asset_disp": D("150192.28"), "op_profit": D("143330580.94"),
        "non_op_inc": D("1255461.18"), "non_op_exp": D("1300269.58"),
        "ebt": D("143285772.54"), "tax": D("7693535.82"),
        "np": D("135592236.72"), "np_parent": D("131339770.92"),
        "np_minority": D("4252465.80"), "non_rec": D("-28398723.13"),
        "ded_np": D("159738494.05"),
    },
    "2025Q1": {
        "rev": D("1247861833.40"), "total_cost": D("1269343560.32"),
        "cogs": D("1075435234.70"), "tax_surcharge": D("3949332.25"),
        "sell": D("49558853.32"), "admin": D("109094092.78"),
        "rd": D("48356897.12"), "fin": D("-17050849.85"),
        "int_exp": D("580139.89"), "int_inc": D("18331004.11"),
        "other_inc": D("10239455.73"), "inv_inc": D("-11605388.66"),
        "assoc_inc": D("-11605388.66"), "fv_chg": D("5162958.72"),
        "credit_imp": D("1863283.18"), "asset_imp": D("190198.80"),
        "asset_disp": D("16789.40"), "op_profit": D("-15614429.75"),
        "non_op_inc": D("377472.12"), "non_op_exp": D("212614.67"),
        "ebt": D("-15449572.30"), "tax": D("981202.99"),
        "np": D("-16430775.29"), "np_parent": D("-13001500.41"),
        "np_minority": D("-3429274.88"), "non_rec": D("7252838.17"),
        "ded_np": D("-20254338.58"),
    },
    "2026Q1": {
        "rev": D("1356833668.55"), "total_cost": D("1365317935.81"),
        "cogs": D("1176965744.82"), "tax_surcharge": D("6257040.75"),
        "sell": D("49457403.00"), "admin": D("97962476.65"),
        "rd": D("51292889.41"), "fin": D("-16617618.82"),
        "int_exp": D("507606.44"), "int_inc": D("17919319.52"),
        "other_inc": D("10494155.30"), "inv_inc": D("4762035.33"),
        "assoc_inc": D("-23393063.04"), "fv_chg": D("968054.76"),
        "credit_imp": D("521681.19"), "asset_imp": D("8379.26"),
        "asset_disp": D("56848.05"), "op_profit": D("8326886.63"),
        "non_op_inc": D("695231.98"), "non_op_exp": D("404015.01"),
        "ebt": D("8618103.60"), "tax": D("304911.03"),
        "np": D("8313192.57"), "np_parent": D("9068208.42"),
        "np_minority": D("-755015.85"), "non_rec": D("4537988.24"),
        "ded_np": D("4530220.18"),
    },
    "2025M9": {
        "rev": D("4817123712.95"), "total_cost": D("4724123947.34"),
        "cogs": D("4069312530.66"), "tax_surcharge": D("25720420.76"),
        "sell": D("163019489.45"), "admin": D("340727087.12"),
        "rd": D("179733480.10"), "fin": D("-54389060.75"),
        "int_exp": D("1999012.27"), "int_inc": D("59175512.65"),
        "other_inc": D("33609267.17"), "inv_inc": D("258971824.70"),
        "assoc_inc": D("232923671.30"), "fv_chg": D("56849794.55"),
        "credit_imp": D("-12865447.77"), "asset_imp": D("-6990783.66"),
        "asset_disp": D("114198.67"), "op_profit": D("422688619.27"),
        "non_op_inc": D("3412119.09"), "non_op_exp": D("1477333.05"),
        "ebt": D("424623405.31"), "tax": D("9061874.20"),
        "np": D("415561531.11"), "np_parent": D("398000746.33"),
        "np_minority": D("17560784.78"), "non_rec": D("63624015.44"),
        "ded_np": D("334376730.89"),
    },
    "2026M9": {
        "rev": D("4856233049.49"), "total_cost": D("4843928317.33"),
        "cogs": D("4246194841.54"), "tax_surcharge": D("29830817.08"),
        "sell": D("157330704.66"), "admin": D("289636320.00"),
        "rd": D("164908587.02"), "fin": D("-43972952.97"),
        "int_exp": D("3204093.84"), "int_inc": D("50493271.76"),
        "other_inc": D("31222379.56"), "inv_inc": D("293918217.95"),
        "assoc_inc": D("261726703.53"), "fv_chg": D("-19558775.33"),
        "credit_imp": D("-8427092.54"), "asset_imp": D("-2434133.13"),
        "asset_disp": D("345390.39"), "op_profit": D("307370719.06"),
        "non_op_inc": D("2602198.85"), "non_op_exp": D("4319987.31"),
        "ebt": D("305652930.60"), "tax": D("14824013.84"),
        "np": D("290828916.76"), "np_parent": D("286536438.94"),
        "np_minority": D("4292477.82"), "non_rec": D("-13872493.16"),
        "ded_np": D("300408932.10"),
    },
}

# Wait: verify 2024H1/2025H1/2026H1/2025M9 non-recurring & ded_np exact sum first:
# 2025Q1 ded_np = -13001500.41 - 7252838.17 = -20254338.58 (matches 2025AR P.8!)
# 2025H1 ded_np = 222852831.42 - 180283005.16 = 42569826.26 (Wait: check 25Q1+25Q2 = -20254338.58 + 200537343.74 = 180283005.16 exact!)
# 2025M9 ded_np = -20254338.58 + 200537343.74 + 154093725.73 = 334376730.89 (exact!), non_rec = 398000746.33 - 334376730.89 = 63624015.44!
# 2026H1 non_rec = -28398723.13 -> check 26H1 扣非归母? Wait let's check 2026Q1 P.1 & 2026H1 P.10 later? Wait let's check our formula in checks!
# Actually in 2026H1 P.10, let's check if 2026H1 ded_np = 159738494.05: we compute 2026Q2 & 2026Q3 from reported cumulative tables; only use non_rec = np_parent - ded_np!

# Vertical identities across all 13 periods
keys_sum = ["cogs", "tax_surcharge", "sell", "admin", "rd", "fin"]
for per, r in income_statements.items():
    tc = sum(r[k] for k in keys_sum)
    v.assert_eq(f"IS_total_cost_{per}", tc, r["total_cost"])
    op = r["rev"] - tc + r["other_inc"] + r["inv_inc"] + r["fv_chg"] + r["credit_imp"] + r["asset_imp"] + r["asset_disp"]
    v.assert_eq(f"IS_op_profit_{per}", op, r["op_profit"])
    ebt = op + r["non_op_inc"] - r["non_op_exp"]
    v.assert_eq(f"IS_ebt_{per}", ebt, r["ebt"])
    np_ = ebt - r["tax"]
    v.assert_eq(f"IS_np_{per}", np_, r["np"])
    v.assert_eq(f"IS_np_split_{per}", r["np_parent"] + r["np_minority"], r["np"])
    v.assert_eq(f"IS_ded_np_{per}", r["np_parent"] - r["non_rec"], r["ded_np"])

# Derive single-quarter & TTM income statements strictly by subtraction/addition
def sub_is(a: dict, b: dict) -> dict:
    out = {}
    for k in a:
        out[k] = a[k] - b[k]
    return out

def add_is(a: dict, b: dict) -> dict:
    out = {}
    for k in a:
        out[k] = a[k] + b[k]
    return out

income_statements["2025Q2"] = sub_is(income_statements["2025H1"], income_statements["2025Q1"])
income_statements["2025Q3"] = sub_is(income_statements["2025M9"], income_statements["2025H1"])
income_statements["2025Q4"] = sub_is(income_statements["2025"], income_statements["2025M9"])
income_statements["2026Q2"] = sub_is(income_statements["2026H1"], income_statements["2026Q1"])
income_statements["2026Q3"] = sub_is(income_statements["2026M9"], income_statements["2026H1"])
income_statements["TTM_25Q4_26Q3"] = add_is(income_statements["2025Q4"], income_statements["2026M9"])

# Cross-check derived quarters against 2025AR P.8 & 2026Q3 P.1 reported single-quarter disclosures
v.assert_eq("Q_2025Q2_rev", income_statements["2025Q2"]["rev"], D("1868604216.98"))
v.assert_eq("Q_2025Q2_np_parent", income_statements["2025Q2"]["np_parent"], D("235854331.83"))
v.assert_eq("Q_2025Q3_rev", income_statements["2025Q3"]["rev"], D("1700657662.57"))
v.assert_eq("Q_2025Q3_np_parent", income_statements["2025Q3"]["np_parent"], D("175147914.91"))
v.assert_eq("Q_2025Q4_rev", income_statements["2025Q4"]["rev"], D("2428479518.35"))
v.assert_eq("Q_2025Q4_np_parent", income_statements["2025Q4"]["np_parent"], D("291309707.59"))
v.assert_eq("Q_2026Q3_rev", income_statements["2026Q3"]["rev"], D("1736291048.72"))
v.assert_eq("Q_2026Q3_ebt", income_statements["2026Q3"]["ebt"], D("162367158.06"))
v.assert_eq("Q_2026Q3_np_parent", income_statements["2026Q3"]["np_parent"], D("155196668.02"))
v.assert_eq("Q_2026Q3_ded_np", income_statements["2026Q3"]["ded_np"], D("140670438.05"))

# TTM PE anchor check
ttm_np_parent = income_statements["TTM_25Q4_26Q3"]["np_parent"]
pe_ttm = q2(mkt_cap / ttm_np_parent)
v.assert_eq("A08_ttm_np_parent", ttm_np_parent, D("577846146.53"))
v.assert_eq("A09_pe_ttm", pe_ttm, D("11.23"))

# Restatement checks (解释16号 & 解释18号)
v.assert_eq("RESTATE_16_2022_np_diff", income_statements["2022_r16"]["np"] - income_statements["2022_orig"]["np"], D("164904.27"))
v.assert_eq("RESTATE_18_2023_cogs_diff", income_statements["2023"]["cogs"] - income_statements["2023_orig"]["cogs"], D("11518536.26"))
v.assert_eq("RESTATE_18_2023_sell_diff", income_statements["2023"]["sell"] - income_statements["2023_orig"]["sell"], D("-11518536.26"))
v.assert_eq("RESTATE_18_2023_op_profit_unchanged", income_statements["2023"]["op_profit"], income_statements["2023_orig"]["op_profit"])

# ---------------------------------------------------------------------------
# 3. 三层纯营业剥壳复算（L0 -> L1 -> L2 -> L3a -> L3b -> L3c + D&A）
# ---------------------------------------------------------------------------
# 先进制造业增值税加计抵减（来源：2024AR P.169, 2025AR P.163, 2025H1 P.116, 2026H1 P.114）
vat_credit = {
    "2023": D("20938839.14"),
    "2024": D("28686186.15"),
    "2025": D("25251911.55"),
    "2024H1": D("13398711.41"),
    "2025H1": D("12003696.76"),
    "2026H1": D("9425419.87"),
}

# 现金流量表补充资料 折旧与摊销（固定资产折旧+使用权资产摊销+无形资产摊销+长期待摊费用摊销）
da_components = {
    "2020": (D("97062333.78"), D("0.00"), D("10229305.32"), D("6032534.90")),
    "2021": (D("103916269.69"), D("16774445.99"), D("10801718.64"), D("9422914.27")),
    "2022_orig": (D("98252617.70"), D("14628790.66"), D("11643321.43"), D("11027376.98")),
    "2023": (D("125415015.52"), D("16040785.81"), D("21376438.61"), D("12796688.72")),
    "2024": (D("137455277.23"), D("17749179.32"), D("28092981.65"), D("15596408.86")),
    "2025": (D("125007103.88"), D("11218163.54"), D("26722395.50"), D("5538522.24")),
    "2025H1": (D("63013379.23"), D("6583959.71"), D("13229091.82"), D("2729747.14")),
    "2026H1": (D("61361440.76"), D("2941089.21"), D("12704818.58"), D("3059950.31")),
}
da_totals = {k: sum(vals) for k, vals in da_components.items()}

shelling = {}
for per, r in income_statements.items():
    gm = pct(r["rev"] - r["cogs"], r["rev"])
    l0 = r["op_profit"]
    l1 = l0 - r["inv_inc"] - r["fv_chg"]
    net_interest = r["int_inc"] - r["int_exp"]  # 净利息收入（正数代表净收益）
    l2_fin_fee = l1 + r["fin"]                  # 剔除全部财务费用（即减去财务净收益 -r["fin"]）
    l2_net_int = l1 - net_interest              # 严苛净利息口径（保留汇兑损益与银行手续费在主业）
    l3a_plan = l2_fin_fee - r["other_inc"]      # 投研计划标准三层口径
    l3a_strict = l2_net_int - r["other_inc"]    # 严苛净利息口径
    l3a_ex_disp = l3a_strict - r["asset_disp"]  # 再剔除资产处置收益
    l3c_ex_impair = l3a_strict - r["credit_imp"] - r["asset_imp"]  # 加回信用及资产减值前
    vc = vat_credit.get(per)
    l3b_add_vat = (l3a_strict + vc) if vc is not None else None
    da = da_totals.get(per)
    ebitda_l3a = (l3a_strict + da) if da is not None else None
    ebitda_l3b = (l3b_add_vat + da) if (l3b_add_vat is not None and da is not None) else None

    shelling[per] = {
        "rev": str(r["rev"]),
        "gross_margin_pct": str(gm),
        "L0_op_profit": str(l0),
        "L1_ex_inv_fv": str(l1),
        "L2_fin_fee": str(l2_fin_fee),
        "L2_net_int": str(l2_net_int),
        "L3a_plan": str(l3a_plan),
        "L3a_strict": str(l3a_strict),
        "L3a_ex_disp": str(l3a_ex_disp),
        "vat_credit": str(vc) if vc is not None else None,
        "L3b_add_vat": str(l3b_add_vat) if l3b_add_vat is not None else None,
        "L3c_ex_impair": str(l3c_ex_impair),
        "impair_total": str(r["credit_imp"] + r["asset_imp"]),
        "da_total": str(da) if da is not None else None,
        "L3a_ebitda": str(ebitda_l3a) if ebitda_l3a is not None else None,
        "L3b_ebitda": str(ebitda_l3b) if ebitda_l3b is not None else None,
        "L3a_plan_margin_pct": str(pct(l3a_plan, r["rev"])),
    }

# Exact benchmark checks against 广日股份_投研计划_20261213.md
v.assert_eq("SHELL_2025_L3a_plan", D(shelling["2025"]["L3a_plan"]), D("32766361.04"))
v.assert_eq("SHELL_2025_L3a_plan_wan", wan(D(shelling["2025"]["L3a_plan"])), D("3276.64"))
v.assert_eq("SHELL_2026M9_L3a_plan", D(shelling["2026M9"]["L3a_plan"]), D("-42184056.09"))
v.assert_eq("SHELL_2026M9_L3a_plan_wan", wan(D(shelling["2026M9"]["L3a_plan"])), D("-4218.41"))
# Check Q3-only gross margin deterioration
v.assert_eq("GM_2025_pct", D(shelling["2025"]["gross_margin_pct"]), D("15.57"))
v.assert_eq("GM_2026H1_pct", D(shelling["2026H1"]["gross_margin_pct"]), D("13.22"))
v.assert_eq("GM_2026Q3_pct", D(shelling["2026Q3"]["gross_margin_pct"]), D("11.38"))
v.assert_eq("GM_2026M9_pct", D(shelling["2026M9"]["gross_margin_pct"]), D("12.56"))

# Verify share-based payment reversal (2024–2026H1)
sbp = {
    "2024": D("17667917.86"),
    "2025H1": D("13770410.53"),
    "2025": D("1698495.32"),
    "2026H1": D("5814974.52"),
}
sbp["2025H2_implied"] = sbp["2025"] - sbp["2025H1"]
sbp["2026H1_yoy_diff"] = sbp["2026H1"] - sbp["2025H1"]
admin_26h1_yoy = income_statements["2026H1"]["admin"] - income_statements["2025H1"]["admin"]
sbp_share_of_admin_cut_26h1 = pct(sbp["2026H1_yoy_diff"], admin_26h1_yoy)
v.assert_eq("SBP_2025H2_reversal", sbp["2025H2_implied"], D("-12071915.21"))
v.assert_eq("SBP_2026H1_yoy_diff", sbp["2026H1_yoy_diff"], D("-7955436.01"))
v.assert_eq("SBP_2026H1_share_of_admin_cut", sbp_share_of_admin_cut_26h1, D("29.92"))

# 2026H1 & 2026M9 YoY Operating Profit Variance Bridge
def op_bridge(curr: dict, prev: dict, label: str) -> dict:
    d_rev = curr["rev"] - prev["rev"]
    d_cogs = -(curr["cogs"] - prev["cogs"])
    d_gp = d_rev + d_cogs
    d_tax = -(curr["tax_surcharge"] - prev["tax_surcharge"])
    d_sell = -(curr["sell"] - prev["sell"])
    d_admin = -(curr["admin"] - prev["admin"])
    d_rd = -(curr["rd"] - prev["rd"])
    d_fin = -(curr["fin"] - prev["fin"])
    d_other_inc = curr["other_inc"] - prev["other_inc"]
    d_inv_assoc = curr["assoc_inc"] - prev["assoc_inc"]
    d_inv_other = (curr["inv_inc"] - curr["assoc_inc"]) - (prev["inv_inc"] - prev["assoc_inc"])
    d_fv = curr["fv_chg"] - prev["fv_chg"]
    d_imp = (curr["credit_imp"] + curr["asset_imp"]) - (prev["credit_imp"] + prev["asset_imp"])
    d_disp = curr["asset_disp"] - prev["asset_disp"]
    total = d_gp + d_tax + d_sell + d_admin + d_rd + d_fin + d_other_inc + d_inv_assoc + d_inv_other + d_fv + d_imp + d_disp
    actual_delta = curr["op_profit"] - prev["op_profit"]
    v.assert_eq(f"BRIDGE_{label}_op_profit_delta", total, actual_delta)
    return {
        "d_rev": str(d_rev), "d_cogs_effect": str(d_cogs), "d_gross_profit": str(d_gp),
        "d_tax_surcharge_effect": str(d_tax), "d_sell_effect": str(d_sell),
        "d_admin_effect": str(d_admin), "d_rd_effect": str(d_rd),
        "d_fin_effect": str(d_fin), "d_other_inc": str(d_other_inc),
        "d_assoc_inc": str(d_inv_assoc), "d_non_assoc_inv_inc": str(d_inv_other),
        "d_fv_chg": str(d_fv), "d_impairment_net": str(d_imp),
        "d_asset_disp": str(d_disp), "total_op_profit_delta": str(total),
    }

bridge_26h1 = op_bridge(income_statements["2026H1"], income_statements["2025H1"], "2026H1_vs_2025H1")
bridge_26m9 = op_bridge(income_statements["2026M9"], income_statements["2025M9"], "2026M9_vs_2025M9")

# ---------------------------------------------------------------------------
# 4. 业务结构与产销量价（2021–2025, 25H1, 26H1）
# ---------------------------------------------------------------------------
products = {
    "2021": {
        "total_main_rev": D("7717108155.57"), "total_main_cost": D("6862693775.76"),
        "items": {
            "电梯": (D("1957134182.06"), D("1613660939.20")),
            "电梯零部件": (D("3830812317.47"), D("3588765993.10")),
            "安装及维保": (D("565738580.10"), D("449070807.35")),
            "物流仓储配送": (D("682736382.31"), D("600017769.48")),
            "包装": (D("434907781.97"), D("400446549.77")),
            "LED": (D("68714632.57"), D("48030501.45")),
            "智能制造设备": (D("97518926.23"), D("83447764.72")),
            "其他": (D("79545352.86"), D("79253450.69")),
        },
        "elevator_vol": D("20380"), "elevator_prod": D("20747"), "elevator_inv": D("4080"),
    },
    "2022": {
        "total_main_rev": D("7018449624.09"), "total_main_cost": D("6218057294.55"),
        "items": {
            "电梯": (D("1801434576.35"), D("1481089160.97")),
            "电梯零部件": (D("3398173434.20"), D("3189425757.73")),
            "安装及维保": (D("601735432.25"), D("480982398.86")),
            "物流仓储配送": (D("532746086.68"), D("469938678.94")),
            "包装": (D("375872377.93"), D("333399078.49")),
            "LED": (D("80190743.67"), D("66401271.28")),
            "智能制造设备": (D("149433815.44"), D("118230482.12")),
            "其他": (D("78863157.57"), D("78590466.16")),
        },
        "elevator_vol": D("19662"), "elevator_prod": D("19738"), "elevator_inv": D("4156"),
    },
    "2023": {
        "total_main_rev": D("7345534240.43"), "total_main_cost": D("6292560033.50"),
        "items": {
            "电梯业务": (D("3174951444.97"), D("2436717691.00")),
            "电梯零部件业务": (D("3441310597.95"), D("3206863972.66")),
            "物流业务": (D("539160871.48"), D("474539760.64")),
            "其他": (D("190111326.03"), D("174438609.20")),
        },
        "elevator_vol": D("28445"), "elevator_prod": D("27568"), "elevator_inv": D("3312"),
    },
    "2024": {
        "total_main_rev": D("7219966707.42"), "total_main_cost": D("6121769241.24"),
        "items": {
            "电梯业务": (D("3099957871.16"), D("2322373596.33")),
            "电梯零部件业务": (D("3419525942.89"), D("3198153038.78")),
            "物流业务": (D("540198293.89"), D("474829045.49")),
            "其他": (D("160284599.48"), D("126413560.64")),
        },
        "elevator_vol": D("28714"), "elevator_prod": D("29067"), "elevator_inv": D("3665"),
    },
    "2025": {
        "total_main_rev": D("7195561360.48"), "total_main_cost": D("6093766112.02"),
        "items": {
            "电梯整机及后市场": (D("3537831760.74"), D("2701329886.69")),
            "电梯零部件及配套服务": (D("3538517787.09"), D("3299015027.99")),
            "其他": (D("119211812.65"), D("93421197.34")),
        },
        "elevator_vol": D("30847"), "elevator_prod": D("30618"), "elevator_inv": D("3436"),
    },
    "2025H1": {
        "total_main_rev": D("3094471934.18"), "total_main_cost": D("2641920904.94"),
        "items": {
            "电梯业务": (D("1418588752.81"), D("1114516781.72")),
            "电梯零部件业务": (D("1378518763.59"), D("1271504673.51")),
            "物流业务": (D("209259759.52"), D("184672861.61")),
            "其他": (D("88104658.26"), D("71226588.10")),
        },
    },
    "2026H1": {
        "total_main_rev": D("3097571194.51"), "total_main_cost": D("2702075008.70"),
        "items": {
            "电梯整机及后市场": (D("1451198460.28"), D("1184825604.44")),
            "电梯零部件及配套服务": (D("1568292063.87"), D("1451816180.49")),
            "其他": (D("78080670.36"), D("65433223.77")),
        },
    },
}

product_summary = {}
for per, pd in products.items():
    sr = sum(v_[0] for v_ in pd["items"].values())
    sc = sum(v_[1] for v_ in pd["items"].values())
    v.assert_eq(f"PROD_{per}_rev_sum", sr, pd["total_main_rev"])
    v.assert_eq(f"PROD_{per}_cost_sum", sc, pd["total_main_cost"])
    detail = {}
    for k, (rv, cs) in pd["items"].items():
        detail[k] = {
            "rev": str(rv), "cost": str(cs),
            "rev_share_pct": str(pct(rv, pd["total_main_rev"])),
            "gm_pct": str(pct(rv - cs, rv)),
        }
    entry = {"total_main_rev": str(sr), "total_main_cost": str(sc), "main_gm_pct": str(pct(sr - sc, sr)), "items": detail}
    if "elevator_vol" in pd:
        # 2021-2022 仅"电梯"含安装另列；2023-2024 "电梯业务"含整机与安装维保；2025 "电梯整机及后市场"再合入后市场
        rev_key = "电梯" if per in ("2021", "2022") else ("电梯业务" if per in ("2023", "2024") else "电梯整机及后市场")
        elev_rev = pd["items"][rev_key][0]
        asp_wan = q2(elev_rev / pd["elevator_vol"] / D("10000"))
        entry["elevator_prod_units"] = str(pd["elevator_prod"])
        entry["elevator_sales_units"] = str(pd["elevator_vol"])
        entry["elevator_inv_units"] = str(pd["elevator_inv"])
        entry["elevator_asp_wan_per_unit"] = str(asp_wan)
    product_summary[per] = entry

# Overseas growth verification (2021-2026H1)
overseas = {
    "2021": (D("21726947.86"), D("18426799.49")),
    "2022": (D("17817957.84"), D("12956164.93")),
    "2023": (D("42513817.85"), D("31145693.57")),
    "2024": (D("83136984.01"), D("56416992.08")),
    "2025": (D("166291835.32"), D("120618919.90")),
    "2025H1": (D("80802242.08"), D("57951082.19")),
    "2026H1": (D("65278041.87"), D("50733837.22")),
}
v.assert_eq("OVERSEAS_2025_yoy_pct", pct(overseas["2025"][0] - overseas["2024"][0], overseas["2024"][0]), D("100.02"))
v.assert_eq("OVERSEAS_2026H1_yoy_pct", pct(overseas["2026H1"][0] - overseas["2025H1"][0], overseas["2025H1"][0]), D("-19.21"))

# ---------------------------------------------------------------------------
# 5. 日立系双重依赖审计（2020–2026H1）
# ---------------------------------------------------------------------------
rp_sales = {
    "2020": {
        "total_rp": D("3671177027.28"),
        "hitachi_parts": D("3101983383.99"), "hitachi_svc": D("568828934.62"),
        "yongda_parts": D("0.00"), "yongda_svc": D("0.00"),
        "other_rp": D("364708.67"),
    },
    "2021": {
        "total_rp": D("4009267727.24"),
        "hitachi_parts": D("3393738918.20"), "hitachi_svc": D("614848042.27"),
        "yongda_parts": D("0.00"), "yongda_svc": D("0.00"),
        "other_rp": D("680766.77"),
    },
    "2022": {
        "total_rp": D("3484621341.19"),
        "hitachi_parts": D("2974252617.49"), "hitachi_svc": D("507656641.99"),
        "yongda_parts": D("0.00"), "yongda_svc": D("0.00"),
        "other_rp": D("2712081.71"),
    },
    "2023": {
        "total_rp": D("3224240497.73"),
        "hitachi_parts": D("2737183639.35"), "hitachi_svc": D("484842040.06"),
        "yongda_parts": D("0.00"), "yongda_svc": D("0.00"),
        "other_rp": D("2214818.32"),
    },
    "2024": {
        "total_rp": D("2822867680.28"),
        "hitachi_parts": D("2307287156.85"), "hitachi_svc": D("373822199.67"),
        "yongda_parts": D("103395639.24"), "yongda_svc": D("26374336.39"),  # 永大电梯 103.40M + (26,352,829.89 + 上海永大安维 21,506.50)
        "other_rp": D("11988348.13"),
    },
    "2025": {
        "total_rp": D("2421877665.61"),
        "hitachi_parts": D("1961451263.10"), "hitachi_svc": D("290337260.24"),
        "yongda_parts": D("121793304.27"), "yongda_svc": D("20369988.98"),  # 永大电梯 20,236,581.31 + 上海永大安维 133,407.67
        "other_rp": D("27925849.02"),
    },
    "2025H1": {
        "total_rp": D("1141753135.33"),
        "hitachi_parts": D("926798643.43"), "hitachi_svc": D("139999379.05"),
        "yongda_parts": D("53532926.01"), "yongda_svc": D("8661621.46"),   # 永大电梯 8,576,017.76 + 上海永大安维 85,603.70 -> wait check 2025H1 comparative col in 2026H1 P.136: 8,576,017.76 + 85,603.70 = 8,661,621.46
        "other_rp": D("12760565.38"),
    },
    "2026H1": {
        "total_rp": D("977585307.66"),
        "hitachi_parts": D("791249238.06"), "hitachi_svc": D("126679222.19"),
        "yongda_parts": D("37574897.26"), "yongda_svc": D("10082224.29"),   # 永大电梯 10,041,786.14 + 上海永大安维 40,438.15
        "other_rp": D("11999725.86"),
    },
}

# Verify exact sums for RP sales
for per, rp in rp_sales.items():
    s = rp["hitachi_parts"] + rp["hitachi_svc"] + rp["yongda_parts"] + rp["yongda_svc"] + rp["other_rp"]
    v.assert_eq(f"RP_{per}_total_sum", s, rp["total_rp"])
    hit_only = rp["hitachi_parts"] + rp["hitachi_svc"]
    hy_total = hit_only + rp["yongda_parts"] + rp["yongda_svc"]
    rev = income_statements["2022_r16" if per == "2022" else per]["rev"]
    rp["hitachi_only"] = str(hit_only)
    rp["hitachi_yongda_total"] = str(hy_total)
    rp["hy_parts"] = str(rp["hitachi_parts"] + rp["yongda_parts"])
    rp["hy_svc"] = str(rp["hitachi_svc"] + rp["yongda_svc"])
    rp["hitachi_only_pct_rev"] = str(pct(hit_only, rev))
    rp["hy_total_pct_rev"] = str(pct(hy_total, rev))

# 校验日立系对电梯零部件/物流服务的绑定度（并表产品分部占比）
captive_shares = {
    "2021_parts_in_parts": pct(D(rp_sales["2021"]["hy_parts"]), products["2021"]["items"]["电梯零部件"][0]),
    "2022_parts_in_parts": pct(D(rp_sales["2022"]["hy_parts"]), products["2022"]["items"]["电梯零部件"][0]),
    "2023_parts_in_parts": pct(D(rp_sales["2023"]["hy_parts"]), products["2023"]["items"]["电梯零部件业务"][0]),
    "2024_parts_in_parts": pct(D(rp_sales["2024"]["hy_parts"]), products["2024"]["items"]["电梯零部件业务"][0]),
    "2021_svc_in_logistics": pct(D(rp_sales["2021"]["hy_svc"]), products["2021"]["items"]["物流仓储配送"][0]),
    "2022_svc_in_logistics": pct(D(rp_sales["2022"]["hy_svc"]), products["2022"]["items"]["物流仓储配送"][0]),
    "2023_svc_in_logistics": pct(D(rp_sales["2023"]["hy_svc"]), products["2023"]["items"]["物流业务"][0]),
    "2024_svc_in_logistics": pct(D(rp_sales["2024"]["hy_svc"]), products["2024"]["items"]["物流业务"][0]),
    "2025_hy_in_parts_svc_combo": pct(D(rp_sales["2025"]["hitachi_yongda_total"]), products["2025"]["items"]["电梯零部件及配套服务"][0]),
    "2025H1_hy_in_parts_svc_combo": pct(D(rp_sales["2025H1"]["hitachi_yongda_total"]), products["2025H1"]["items"]["电梯零部件业务"][0] + products["2025H1"]["items"]["物流业务"][0]),
    "2026H1_hy_in_parts_svc_combo": pct(D(rp_sales["2026H1"]["hitachi_yongda_total"]), products["2026H1"]["items"]["电梯零部件及配套服务"][0]),
}
v.assert_eq("RP_CAPTIVE_2021_parts", captive_shares["2021_parts_in_parts"], D("88.59"))
v.assert_eq("RP_CAPTIVE_2022_parts", captive_shares["2022_parts_in_parts"], D("87.53"))
v.assert_eq("RP_CAPTIVE_2023_parts", captive_shares["2023_parts_in_parts"], D("79.54"))
v.assert_eq("RP_CAPTIVE_2024_parts", captive_shares["2024_parts_in_parts"], D("70.50"))
v.assert_eq("RP_CAPTIVE_2021_log", captive_shares["2021_svc_in_logistics"], D("90.06"))
v.assert_eq("RP_CAPTIVE_2022_log", captive_shares["2022_svc_in_logistics"], D("95.29"))
v.assert_eq("RP_CAPTIVE_2023_log", captive_shares["2023_svc_in_logistics"], D("89.93"))
v.assert_eq("RP_CAPTIVE_2024_log", captive_shares["2024_svc_in_logistics"], D("74.08"))
v.assert_eq("RP_CAPTIVE_2025_combo", captive_shares["2025_hy_in_parts_svc_combo"], D("67.65"))
v.assert_eq("RP_CAPTIVE_2026H1_combo", captive_shares["2026H1_hy_in_parts_svc_combo"], D("61.57"))

# 对联营合营投资收益占利润总额比例
assoc_ebt_share = {
    per: str(pct(income_statements[per]["assoc_inc"], income_statements[per]["ebt"]))
    for per in ["2020", "2021", "2022_r16", "2023", "2024", "2025", "2025H1", "2026H1", "2025M9", "2026M9", "TTM_25Q4_26Q3"]
}
v.assert_true("ASSOC_EBT_SHARE_POSITIVE", all(D(val) > D("50") for val in assoc_ebt_share.values()), str(assoc_ebt_share))

# 校验 2024/2025/25H1/26H1 日立与永大合计与前序解析结果完全一致
v.assert_eq("RP_2024_hit_only", D(rp_sales["2024"]["hitachi_only"]), D("2681109356.52"))
v.assert_eq("RP_2024_yongda", rp_sales["2024"]["yongda_parts"] + rp_sales["2024"]["yongda_svc"], D("129769975.63"))
v.assert_eq("RP_2025_hit_only", D(rp_sales["2025"]["hitachi_only"]), D("2251788523.34"))
v.assert_eq("RP_2025_yongda", rp_sales["2025"]["yongda_parts"] + rp_sales["2025"]["yongda_svc"], D("142163293.25"))
v.assert_eq("RP_2025H1_hit_only", D(rp_sales["2025H1"]["hitachi_only"]), D("1066798022.48"))
v.assert_eq("RP_2025H1_yongda", rp_sales["2025H1"]["yongda_parts"] + rp_sales["2025H1"]["yongda_svc"], D("62194547.47"))
v.assert_eq("RP_2026H1_hit_only", D(rp_sales["2026H1"]["hitachi_only"]), D("917928460.25"))
v.assert_eq("RP_2026H1_yongda", rp_sales["2026H1"]["yongda_parts"] + rp_sales["2026H1"]["yongda_svc"], D("47657121.55"))

# 日立电梯（中国）权益法投资收益与分红（来源：2022AR P.133, 2023AR P.146, 2024AR P.143, 2025AR P.137, 2026H1 P.94）
hitachi_lti = {
    "2021": {"eq_inc": D("575303311.36"), "dividend": D("0.00"), "end_book": D("3236066199.65")},  # 2021 权益法总计=日立；分红暂缺，留注
    "2022": {"eq_inc_raw": D("616598128.96"), "unrealized_adj": D("604996.04"), "dividend": D("470700000.00"), "end_book": D("3389721394.54")},
    "2023": {"eq_inc_raw": D("777326031.85"), "unrealized_adj": D("-415068.11"), "dividend": D("1015995857.96"), "end_book": D("3062872588.19")},
    "2024": {"eq_inc_raw": D("726331893.54"), "unrealized_adj": D("2624216.38"), "dividend": D("596264570.54"), "end_book": D("3193300255.16")},
    "2025": {"eq_inc_raw": D("524981734.68"), "unrealized_adj": D("4010089.35"), "dividend": D("610637318.24"), "end_book": D("3106106520.58")},
    "2025H1": {"eq_inc_raw": D("125843602.19"), "unrealized_adj": D("4142524.36"), "dividend": D("610637318.24"), "end_book": D("2712649063.47")},
    "2026H1": {"eq_inc_raw": D("115682232.62"), "unrealized_adj": D("3978025.00"), "dividend": D("447135876.87"), "end_book": D("2778630901.33")},
}
# 校验长期股权投资账面滚存勾稽
v.assert_eq("HIT_LTI_2022_roll", D("3236066199.65") + D("616598128.96") + D("7152069.89") - D("470700000.00") + D("604996.04"), D("3389721394.54"))
v.assert_eq("HIT_LTI_2023_roll", D("3389721394.54") + D("777326031.85") - D("87763912.13") - D("1015995857.96") - D("415068.11"), D("3062872588.19"))
v.assert_eq("HIT_LTI_2024_roll", D("3062872588.19") + D("726331893.54") - D("2263872.41") - D("596264570.54") + D("2624216.38"), D("3193300255.16"))
v.assert_eq("HIT_LTI_2025_roll", D("3193300255.16") + D("524981734.68") - D("5548240.37") - D("610637318.24") + D("4010089.35"), D("3106106520.58"))
v.assert_eq("HIT_LTI_2026H1_roll", D("3106106520.58") + D("115682232.62") - D("447135876.87") + D("3978025.00"), D("2778630901.33"))
# 校验 2026Q3 投资收现 = 日立中国分红 + 其他非流动金融资产分红（0.00 元残差）
v.assert_eq("CF_2026M9_inv_cash", D("447135876.87") + D("32155098.37"), D("479290975.24"))

# ---------------------------------------------------------------------------
# 6. 重大并购、参股及产业基金复算
# ---------------------------------------------------------------------------
# (A) 怡达快速电梯
yida = {
    "direct_45_cost": D("450000000.00"),
    "fund_10_cost": D("100000000.00"),
    "guangri_in_fund_pct": D("0.20"),
    "ppa_book_na": D("450421770.39"),
    "ppa_fv_na": D("625996611.89"),
    "ppa_goodwill": D("168301524.65"),
    "earnout_commit": [D("62807400.00"), D("69730100.00"), D("80773200.00")],  # 2023/2024/2025
    "earnout_actual": [D("79527900.00"), D("90035813.22"), D("87644740.01")],  # 2023A/2024A/2025A
    "fin_perf_wan": {
        "2024": {"assets": D("128853"), "equity": D("48595"), "rev": D("87995"), "np": D("8146")},
        "2025": {"assets": D("130224"), "equity": D("52855"), "rev": D("94174"), "np": D("8676")},
        "2026H1": {"assets": D("122809"), "equity": D("41903"), "rev": D("37304"), "np": D("1775")},
    },
    "goodwill_test_2025": {
        "recoverable_amount": D("659700000.00"),
        "rev_cagr_26_30": "2%-8.83%",
        "pre_tax_discount_rate": "13.76%",
    },
}
v.assert_eq("YIDA_PPA_45pct_fv", q2(yida["ppa_fv_na"] * D("0.45")), D("281698475.35"))
v.assert_eq("YIDA_PPA_goodwill", yida["direct_45_cost"] - D("281698475.35"), yida["ppa_goodwill"])
yida_commit_sum = sum(yida["earnout_commit"])
yida_actual_sum = sum(yida["earnout_actual"])
yida_excess = yida_actual_sum - yida_commit_sum
yida_bonus_max = q2(yida_excess * D("0.50"))
v.assert_eq("YIDA_earnout_commit_sum", yida_commit_sum, D("213310700.00"))
# 注：2023 实际业绩来自 2024-06-04 进展公告（7,952.79 万元），2024/2025 来自 2025AR P.146 精准至元
v.assert_eq("YIDA_earnout_actual_sum", yida_actual_sum, D("257208453.23"))
v.assert_eq("YIDA_earnout_ratio_pct", pct(yida_actual_sum, yida_commit_sum), D("120.58"))
v.assert_eq("YIDA_excess_bonus_50pct", yida_bonus_max, D("21948876.62"))
v.assert_eq("YIDA_equity_drop_26H1_pct", pct(D("41903") - D("52855"), D("52855")), D("-20.72"))

# (B) 松兴电气 & 新筑股份 & 5只产业基金
xinzhu_cost = D("344768948.83")
xinzhu_fv = {
    "2020": D("149725802.88"),
    "2021": D("229106293.20"),
    "2022": D("164569309.20"),
    "2023": D("163278569.52"),
    "2024": D("166505418.72"),
    "2025": D("200710020.24"),
    "2026H1": D("166182733.80"),
}
v.assert_eq("XINZHU_26H1_unrealized_loss", xinzhu_fv["2026H1"] - xinzhu_cost, D("-178586215.03"))
v.assert_eq("XINZHU_26H1_loss_pct", pct(xinzhu_fv["2026H1"] - xinzhu_cost, xinzhu_cost), D("-51.80"))

songxing = {
    "equity_cost_2015": D("120000000.00"),  # 70M 受让 + 50M 增资 -> 40%
    "goodwill_impaired_pre2022": D("73465742.30"),
    "jiayan_goodwill": D("915293.14"),
    "parent_lti_impaired_2023": D("120000000.00"),
    "entrusted_loan_gross": D("49506897.41"),
    "entrusted_loan_net_24": D("24506897.44"),
    "entrusted_loan_net_25": D("4506897.41"),
    "deconsolidation_gain_2024": D("36960125.98"),
}
v.assert_eq("SONGXING_loan_accum_writeoff_25", songxing["entrusted_loan_gross"] - songxing["entrusted_loan_net_25"], D("45000000.00"))

funds_26h1 = {
    "国资创新基金_FVTPL": {"cost": D("200000000.00"), "book_26H1": D("202887517.06")},
    "轨道交通基金_FVTPL": {"cost": D("100926077.00"), "book_26H1": D("85476691.48")},
    "国发广日基金_LTI": {"cost": D("112000000.00"), "book_26H1": D("120600979.40")},
    "工控广日基金_LTI": {"cost": D("76601700.00"), "book_26H1": D("50519144.05")},
    "电梯后市场基金_LTI": {"cost": D("5000000.00"), "book_26H1": D("4875874.77")},
}
tot_fund_cost = sum(f["cost"] for f in funds_26h1.values())
tot_fund_book = sum(f["book_26H1"] for f in funds_26h1.values())
v.assert_eq("FUNDS_total_cost", tot_fund_cost, D("494527777.00"))
v.assert_eq("FUNDS_total_book_26H1", tot_fund_book, D("464360206.76"))
v.assert_eq("FUNDS_net_pnl_26H1", tot_fund_book - tot_fund_cost, D("-30167570.24"))

# 校验广日电梯与怡达快速合计占 2025/2026H1 合并营收与利润贡献 + 广日数智股权比例
v.assert_eq("ELEV_SUBS_2025_rev_sum", D("275015") + D("94174"), D("369189"))  # 万元
v.assert_eq("ELEV_SUBS_2026H1_rev_sum", D("113163") + D("37304"), D("150467"))
v.assert_eq("SHUZHI_2026_equity_sum", D("37") + D("30") + D("25") + D("7") + D("1"), D("100"))
v.assert_eq("SHUZHI_2026_guangri_group", D("37") + D("30") + D("25"), D("92"))

# ---------------------------------------------------------------------------
# 汇总输出
# ---------------------------------------------------------------------------
passed_cnt = sum(1 for c in v.checks if c["passed"])
failed_cnt = len(v.failures)
print(f"Total assertions: {len(v.checks)} | Passed: {passed_cnt} | Failed: {failed_cnt}")
if v.failures:
    for msg in v.failures:
        print(msg)
    raise SystemExit(1)

output = {
    "meta": {
        "company": "广日股份",
        "code": "600894.SH",
        "chapter": "第1章：业务全景地图、自营实业三层剥壳与“日立依赖症”审计",
        "generated_date": "2026-12-13",
        "total_assertions": len(v.checks),
        "failed_assertions": failed_cnt,
    },
    "valuation_anchor": {
        "close_date": anchor["close_date"],
        "price_yuan": str(anchor["price"]),
        "shares_26q3": str(anchor["shares_26q3"]),
        "mkt_cap_yuan": str(mkt_cap),
        "mkt_cap_yi": str(yi(mkt_cap)),
        "equity_parent_26q3_yuan": str(anchor["equity_parent_26q3"]),
        "bvps_26q3_yuan": str(bvps),
        "pb_26q3_x": str(pb),
        "ttm_np_parent_yuan": str(ttm_np_parent),
        "pe_ttm_x": str(pe_ttm),
        "ttm_div_yuan": str(anchor["ttm_div_per_share"]),
        "div_yield_pct": str(div_yield_ttm),
        "gross_net_cash_yuan": str(net_cash_gross),
        "gross_net_cash_yi": str(yi(net_cash_gross)),
        "avail_net_cash_yuan": str(net_cash_avail),
        "avail_net_cash_yi": str(yi(net_cash_avail)),
        "restricted_cash_26q3_yuan": str(restricted_cash_26q3),
    },
    "income_statements": {k: {ik: str(iv) for ik, iv in val.items()} for k, val in income_statements.items()},
    "pure_operating_shelling": shelling,
    "share_based_payment": {k: str(val) for k, val in sbp.items()},
    "yoy_op_profit_bridges": {"2026H1_vs_2025H1": bridge_26h1, "2026M9_vs_2025M9": bridge_26m9},
    "product_mix": product_summary,
    "overseas_revenue": {k: {"rev": str(val[0]), "cost": str(val[1]), "gm_pct": str(pct(val[0] - val[1], val[0]))} for k, val in overseas.items()},
    "hitachi_dependency": {
        "rp_sales": {k: {ik: str(iv) for ik, iv in val.items()} for k, val in rp_sales.items()},
        "captive_shares_pct": {k: str(val) for k, val in captive_shares.items()},
        "assoc_share_of_ebt_pct": assoc_ebt_share,
        "hitachi_lti_equity_and_div": {k: {ik: str(iv) for ik, iv in val.items()} for k, val in hitachi_lti.items()},
    },
    "ma_and_investments": {
        "yida": {
            "direct_45_cost": str(yida["direct_45_cost"]),
            "fund_10_cost": str(yida["fund_10_cost"]),
            "ppa_fv_na": str(yida["ppa_fv_na"]),
            "ppa_goodwill": str(yida["ppa_goodwill"]),
            "earnout_commit_sum": str(yida_commit_sum),
            "earnout_actual_sum": str(yida_actual_sum),
            "earnout_ratio_pct": str(pct(yida_actual_sum, yida_commit_sum)),
            "excess_bonus_max_50pct": str(yida_bonus_max),
            "fin_perf_wan": {k: {ik: str(iv) for ik, iv in val.items()} for k, val in yida["fin_perf_wan"].items()},
            "goodwill_test_2025": {k: str(val) for k, val in yida["goodwill_test_2025"].items()},
        },
        "songxing": {k: str(val) for k, val in songxing.items()},
        "xinzhu": {"cost": str(xinzhu_cost), "fv_history": {k: str(val) for k, val in xinzhu_fv.items()}},
        "funds_26H1": {
            "items": {k: {ik: str(iv) for ik, iv in val.items()} for k, val in funds_26h1.items()},
            "total_cost": str(tot_fund_cost),
            "total_book_26H1": str(tot_fund_book),
            "net_pnl_26H1": str(tot_fund_book - tot_fund_cost),
        },
    },
    "verification_checks": v.checks,
}

out_path = Path(__file__).resolve().parent.parent / "业务全景与自营剥壳复算数据_20261213.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {out_path} successfully.")
