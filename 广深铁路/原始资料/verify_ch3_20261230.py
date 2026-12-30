# -*- coding: utf-8 -*-
"""
广深铁路 (601333.SH / 00525.HK) 第三章复算与口径校验脚本
Chapter 3: 资产负债表实质、“非现金关联轧差”与信用/投资壳透视
Valuation & Audit Anchor Date: 2026-12-29
Pure Python stdlib + 28-digit Decimal arithmetic. Zero third-party dependencies.
Outputs: 广深铁路_第三章资产负债表与关联轧差复算_20261230.json
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
import json
import os

getcontext().prec = 28

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETUP_JSON_PATH = os.path.join(BASE_DIR, "广深铁路_立项复算_20261229.json")
OUT_PATH = os.path.join(BASE_DIR, "广深铁路_第三章资产负债表与关联轧差复算_20261230.json")


def D(x):
    return Decimal(str(x))


def qf(val, digits="0.0001"):
    return float(val.quantize(D(digits), rounding=ROUND_HALF_UP))


checks = {"passed": 0, "failed": 0, "failures": []}


def check_eq(name, actual, expected, tol=D("1e-4")):
    diff = abs(actual - expected)
    if diff <= tol:
        checks["passed"] += 1
    else:
        checks["failed"] += 1
        checks["failures"].append(
            f"EQ FAIL [{name}]: actual={actual}, expected={expected}, diff={diff}, tol={tol}"
        )


def check_true(name, cond, detail=""):
    if cond:
        checks["passed"] += 1
    else:
        checks["failed"] += 1
        checks["failures"].append(f"TRUE FAIL [{name}]: {detail}")


with open(SETUP_JSON_PATH, "r", encoding="utf-8") as fh:
    setup = json.load(fh)

# ==============================================================================
# 0. FROZEN VALUATION SECTION ANCHORS (2026-12-29, from setup JSON)
# ==============================================================================
A_PRICE = D(str(setup["market_and_shares"]["px_a"]))
H_PRICE_HKD = D(str(setup["market_and_shares"]["px_h_hkd"]))
HKD_CNY = D(str(setup["meta"]["cfets_hkd_cny"]))
H_PRICE_CNY = H_PRICE_HKD * HKD_CNY
TOTAL_SHARES = D(str(setup["market_and_shares"]["shares_post"]))
A_SHARES = D(str(setup["market_and_shares"]["shares_a_post"]))
H_SHARES = D(str(setup["market_and_shares"]["shares_h_post"]))

MCAP_FULL_A = A_PRICE * TOTAL_SHARES
MCAP_FULL_H = H_PRICE_CNY * TOTAL_SHARES
MCAP_MIXED = A_PRICE * A_SHARES + H_PRICE_CNY * H_SHARES
# Note: 26Q3 reported parent equity = 29,109,563,723; Oct-Nov 2026 buyback = 99,999,171 - 59,999,817 (already in Q3 treasury) = 39,999,354
PRO_FORMA_EQUITY_PARENT = D("29109563723") - (D("99999171") - D("59999817"))
TTM_REC_NP = D(str(setup["earnings_and_cash_flow"]["ttm_26Q3"]["rec_np_yi"])) * D("1e8")
TTM_OCF = D("3461509454") + D("1727689198") - D("2087253892")  # 3,101,944,760 exact
TTM_CAPEX = D("686146456") + D("818533656") - D("424998989")    # 1,079,681,123 exact
TTM_SIMPLE_FCF = TTM_OCF - TTM_CAPEX

check_eq("anchor_ttm_ocf_yi", TTM_OCF / D("1e8"), D(str(setup["earnings_and_cash_flow"]["ttm_26Q3"]["ocf_yi"])), D("1e-2"))
check_eq("anchor_ttm_capex_yi", TTM_CAPEX / D("1e8"), D(str(setup["earnings_and_cash_flow"]["ttm_26Q3"]["capex_yi"])), D("1e-2"))
check_eq("anchor_ttm_simple_fcf_yi", TTM_SIMPLE_FCF / D("1e8"), D(str(setup["earnings_and_cash_flow"]["ttm_26Q3"]["simple_fcf_yi"])), D("1e-2"))
check_eq("anchor_mcap_full_h_yi", MCAP_FULL_H / D("1e8"), D(str(setup["market_and_shares"]["mcap_all_h_cny_yi"])), D("1e-2"))
check_eq("anchor_mcap_mixed_yi", MCAP_MIXED / D("1e8"), D(str(setup["market_and_shares"]["mcap_ah_blend_yi"])), D("1e-2"))
check_eq("anchor_proforma_eq_yi", PRO_FORMA_EQUITY_PARENT / D("1e8"), D(str(setup["balance_sheet_and_net_cash_26Q3"]["pf_parent_equity_yi"])), D("1e-2"))

# ==============================================================================
# 1. CONSOLIDATED BALANCE SHEET MULTI-PERIOD SERIES (21YE - 26Q3)
#    All figures in exact RMB Yuan.
#    Sources: 2022AR, 2023AR, 2024AR, 2025AR, 2025H1, 2025Q3, 2026H1, 2026Q3.
# ==============================================================================
bs_series = {
    "21YE": {
        "cash": D("1559462301"),
        "notes_rec": D("0"),
        "ar_net": D("4396173803"),
        "prepay": D("3949426"),
        "other_rec_net": D("416525717"),
        "inventory": D("271583112"),
        "cur_assets": D("6735513535"),
        "lti": D("225337683"),
        "fvoci": D("463695717"),
        "fixed_assets": D("24008179306"),
        "cip": D("1588934669"),
        "rou_assets": D("1337240373"),
        "intangibles": D("1781123351"),
        "goodwill": D("281254606"),
        "dta": D("698396364"),
        "noncur_assets": D("30667908991"),
        "total_assets": D("37403422526"),
        "st_debt": D("0"),
        "ap": D("5589418347"),
        "notes_pay": D("300000000"),
        "contract_liab": D("112441522"),
        "emp_pay": D("509406312"),
        "tax_pay": D("77883113"),
        "other_pay_total": D("1384216163"),
        "div_pay": D("13746254"),
        "cur_noncur_liab": D("63248985"),
        "cur_liab": D("8040168473"),
        "lt_debt": D("0"),
        "lease_liab_lt": D("1320834843"),
        "lease_liab_total": D("1384083828"),
        "def_inc": D("781562772"),
        "dtl": D("56419835"),
        "other_ncl": D("0"),
        "noncur_liab": D("2158817450"),
        "total_liab": D("10198985923"),
        "equity_parent": D("27241949775"),
        "minority_eq": D("-37513172"),
        "total_equity": D("27204436603"),
        "treasury": D("0"),
    },
    "22YE": {
        "cash": D("1299635304"),
        "notes_rec": D("0"),
        "ar_net": D("4656294455"),
        "prepay": D("10502966"),
        "other_rec_net": D("462248225"),
        "inventory": D("262644616"),
        "cur_assets": D("6969323012"),
        "lti": D("274600900"),
        "fvoci": D("463695717"),
        "fixed_assets": D("23428848276"),
        "cip": D("1112581598"),
        "rou_assets": D("1320993962"),
        "intangibles": D("1727127529"),
        "goodwill": D("281254606"),
        "dta": D("1284105677"),
        "noncur_assets": D("30072052815"),
        "total_assets": D("37041375827"),
        "st_debt": D("700530444"),
        "ap": D("5078928112"),
        "notes_pay": D("500000000"),
        "contract_liab": D("172866403"),
        "emp_pay": D("691517112"),
        "tax_pay": D("43272050"),
        "other_pay_total": D("1512434037"),
        "div_pay": D("13745766"),
        "cur_noncur_liab": D("85236233"),
        "cur_liab": D("8887431858"),
        "lt_debt": D("775000000"),
        "lease_liab_lt": D("1324230525"),
        "lease_liab_total": D("1388728841"),
        "def_inc": D("747585393"),
        "dtl": D("53927111"),
        "other_ncl": D("0"),
        "noncur_liab": D("2900743029"),
        "total_liab": D("11788174887"),
        "equity_parent": D("25289695971"),
        "minority_eq": D("-36495031"),
        "total_equity": D("25253200940"),
        "treasury": D("0"),
    },
    "23YE": {
        "cash": D("1482463336"),
        "notes_rec": D("0"),
        "ar_net": D("6239551856"),
        "prepay": D("22693639"),
        "other_rec_net": D("632761629"),
        "inventory": D("289526749"),
        "cur_assets": D("8798279200"),
        "lti": D("298743058"),
        "fvoci": D("462695717"),
        "fixed_assets": D("22785584687"),
        "cip": D("561177814"),
        "rou_assets": D("1304747553"),
        "intangibles": D("1690250686"),
        "goodwill": D("281254606"),
        "dta": D("883835180"),
        "noncur_assets": D("28436667766"),
        "total_assets": D("37234946966"),
        "st_debt": D("700385000"),
        "ap": D("4913237216"),
        "notes_pay": D("200000000"),
        "contract_liab": D("228525571"),
        "emp_pay": D("408683620"),
        "tax_pay": D("90622733"),
        "other_pay_total": D("1373640812"),
        "div_pay": D("13744301"),
        "cur_noncur_liab": D("76105907"),
        "cur_liab": D("8022240767"),
        "lt_debt": D("780000000"),
        "lease_liab_lt": D("1326891951"),
        "lease_liab_total": D("1392431052"),
        "def_inc": D("702384062"),
        "dtl": D("51434387"),
        "other_ncl": D("0"),
        "noncur_liab": D("2860710400"),
        "total_liab": D("10882951167"),
        "equity_parent": D("26389885558"),
        "minority_eq": D("-37889759"),
        "total_equity": D("26351995799"),
        "treasury": D("0"),
    },
    "24YE": {
        "cash": D("1934900900"),
        "notes_rec": D("192750000"),
        "ar_net": D("5940313417"),
        "prepay": D("37261405"),
        "other_rec_net": D("957959832"),
        "inventory": D("328302221"),
        "cur_assets": D("9654398179"),
        "lti": D("326702449"),
        "fvoci": D("478375517"),
        "fixed_assets": D("21978835338"),
        "cip": D("415115695"),
        "rou_assets": D("1288501143"),
        "intangibles": D("1635464141"),
        "goodwill": D("281254606"),
        "dta": D("465724288"),
        "noncur_assets": D("26912857550"),
        "total_assets": D("36567255729"),
        "st_debt": D("300176917"),
        "ap": D("2650474072"),
        "notes_pay": D("0"),
        "contract_liab": D("322663026"),
        "emp_pay": D("404444410"),
        "tax_pay": D("105456864"),
        "other_pay_total": D("3014436331"),
        "div_pay": D("12881200"),
        "cur_noncur_liab": D("66779309"),
        "cur_liab": D("6878481257"),
        "lt_debt": D("500000000"),
        "lease_liab_lt": D("1328652169"),
        "lease_liab_total": D("1395156478"),
        "def_inc": D("741960624"),
        "dtl": D("48941663"),
        "other_ncl": D("0"),
        "noncur_liab": D("2619554456"),
        "total_liab": D("9498035713"),
        "equity_parent": D("27109235057"),
        "minority_eq": D("-40015041"),
        "total_equity": D("27069220016"),
        "treasury": D("0"),
    },
    "25H1": {
        "cash": D("2929764113"),
        "notes_rec": D("0"),
        "ar_net": D("6566952961"),
        "prepay": D("67496781"),
        "other_rec_net": D("348242334"),
        "inventory": D("390150961"),
        "cur_assets": D("10434324764"),
        "lti": D("339787974"),
        "fvoci": D("478375517"),
        "fixed_assets": D("21339884830"),
        "cip": D("575885778"),
        "rou_assets": D("1280415957"),
        "intangibles": D("1609069094"),
        "goodwill": D("281254606"),
        "dta": D("341851743"),
        "noncur_assets": D("26314455194"),
        "total_assets": D("36748779958"),
        "st_debt": D("0"),
        "ap": D("2157549215"),
        "notes_pay": D("0"),
        "contract_liab": D("394429758"),
        "emp_pay": D("417241320"),
        "tax_pay": D("203367635"),
        "other_pay_total": D("3376204441"),
        "div_pay": D("508726159"),
        "cur_noncur_liab": D("267141132"),
        "cur_liab": D("6825730766"),
        "lt_debt": D("0"),
        "lease_liab_lt": D("1329064539"),
        "lease_liab_total": D("1396045671"),
        "def_inc": D("728346671"),
        "dtl": D("47695301"),
        "other_ncl": D("0"),
        "noncur_liab": D("2105106511"),
        "total_liab": D("8930837277"),
        "equity_parent": D("27858121832"),
        "minority_eq": D("-40179151"),
        "total_equity": D("27817942681"),
        "treasury": D("0"),
    },
    "25Q3": {
        "cash": D("2860434844"),
        "notes_rec": D("0"),
        "ar_net": D("6651879823"),
        "prepay": D("83232487"),
        "other_rec_net": D("703462725"),
        "inventory": D("459443524"),
        "cur_assets": D("10905391264"),
        "lti": D("346965540"),
        "fvoci": D("478375517"),
        "fixed_assets": D("21190308644"),
        "cip": D("509435454"),
        "rou_assets": D("1276411384"),
        "intangibles": D("1595871571"),
        "goodwill": D("281254606"),
        "dta": D("353081234"),
        "noncur_assets": D("26071992505"),
        "total_assets": D("36977383769"),
        "st_debt": D("0"),
        "ap": D("2334286526"),
        "notes_pay": D("0"),
        "contract_liab": D("513849933"),
        "emp_pay": D("439288399"),
        "tax_pay": D("258216135"),
        "other_pay_total": D("2859581369"),
        "div_pay": None,
        "cur_noncur_liab": D("267358595"),
        "cur_liab": D("6689085981"),
        "lt_debt": D("0"),
        "lease_liab_lt": D("1329279800"),
        "lease_liab_total": None,
        "def_inc": D("768377774"),
        "dtl": D("47072120"),
        "other_ncl": D("0"),
        "noncur_liab": D("2144729694"),
        "total_liab": D("8833815675"),
        "equity_parent": D("28184342425"),
        "minority_eq": D("-40774331"),
        "total_equity": D("28143568094"),
        "treasury": D("0"),
    },
    "25YE": {
        "cash": D("4145063110"),
        "notes_rec": D("0"),
        "ar_net": D("5043734142"),
        "prepay": D("84343064"),
        "other_rec_net": D("982618598"),  # incl div_rec 2,728,699
        "inventory": D("328991863"),
        "cur_assets": D("10794578252"),
        "lti": D("347596462"),
        "fvoci": D("704611354"),
        "fixed_assets": D("20933682077"),
        "cip": D("713771784"),
        "rou_assets": D("1272406811"),
        "intangibles": D("1582674048"),
        "goodwill": D("281254606"),
        "dta": D("264254980"),
        "noncur_assets": D("26147796084"),
        "total_assets": D("36942374336"),
        "st_debt": D("0"),
        "ap": D("2366519456"),
        "notes_pay": D("0"),
        "contract_liab": D("410880463"),
        "emp_pay": D("367943629"),
        "tax_pay": D("110763835"),
        "other_pay_total": D("3096971983"),
        "div_pay": D("12881464"),
        "cur_noncur_liab": D("67547170"),
        "cur_liab": D("6428862364"),
        "lt_debt": D("0"),
        "lease_liab_lt": D("1329501212"),
        "lease_liab_total": D("1397048382"),
        "def_inc": D("710620944"),
        "dtl": D("46448939"),
        "other_ncl": D("175971219"),
        "noncur_liab": D("2262542314"),
        "total_liab": D("8691404678"),
        "equity_parent": D("28292805210"),
        "minority_eq": D("-41835552"),
        "total_equity": D("28250969658"),
        "treasury": D("0"),
    },
    "26H1": {
        "cash": D("4732402913"),
        "notes_rec": D("0"),
        "ar_net": D("5736715782"),
        "prepay": D("82506836"),
        "other_rec_net": D("464981510"),  # incl div_rec 10,027,585
        "inventory": D("360036383"),
        "cur_assets": D("11458748998"),
        "lti": D("350163077"),
        "fvoci": D("704611354"),
        "fixed_assets": D("20630149917"),
        "cip": D("516862935"),
        "rou_assets": D("1264397665"),
        "intangibles": D("1556279002"),
        "goodwill": D("281254606"),
        "dta": D("272779702"),
        "noncur_assets": D("25780587588"),
        "total_assets": D("37239336586"),
        "st_debt": D("0"),
        "ap": D("1803741649"),
        "notes_pay": D("0"),
        "contract_liab": D("480370133"),
        "emp_pay": D("419340981"),
        "tax_pay": D("345235923"),
        "other_pay_total": D("2942418391"),
        "div_pay": D("378362585"),
        "cur_noncur_liab": D("68113208"),
        "cur_liab": D("6076608789"),
        "lt_debt": D("0"),
        "lease_liab_lt": D("1329393290"),
        "lease_liab_total": D("1397506498"),
        "def_inc": D("695958353"),
        "dtl": D("45202577"),
        "other_ncl": D("173114158"),
        "noncur_liab": D("2243668378"),
        "total_liab": D("8320277167"),
        "equity_parent": D("28961128932"),
        "minority_eq": D("-42069513"),
        "total_equity": D("28919059419"),
        "treasury": D("0"),
    },
    "26Q3": {
        "cash": D("4571706531"),
        "notes_rec": D("0"),
        "ar_net": D("6190923302"),
        "prepay": D("21238526"),
        "other_rec_net": D("384894417"),
        "inventory": D("526027516"),
        "cur_assets": D("11807305018"),
        "lti": D("353734681"),
        "fvoci": D("704611354"),
        "fixed_assets": D("19676880645"),
        "cip": D("1341614976"),
        "rou_assets": D("1260393092"),
        "intangibles": D("1543110536"),
        "goodwill": D("281254606"),
        "dta": D("273017304"),
        "noncur_assets": D("25661917811"),
        "total_assets": D("37469222829"),
        "st_debt": D("0"),
        "ap": D("2347887352"),
        "notes_pay": D("0"),
        "contract_liab": D("642337388"),
        "emp_pay": D("440605065"),
        "tax_pay": D("219231686"),
        "other_pay_total": D("2427074433"),
        "div_pay": None,
        "cur_noncur_liab": D("68396226"),
        "cur_liab": D("6167202857"),
        "lt_debt": D("0"),
        "lease_liab_lt": D("1329343626"),
        "lease_liab_total": D("68396226") + D("1329343626"),
        "def_inc": D("688655294"),
        "dtl": D("45825758"),
        "other_ncl": D("171685628"),
        "noncur_liab": D("2235510306"),
        "total_liab": D("8402713163"),
        "equity_parent": D("29109563723"),
        "minority_eq": D("-43054057"),
        "total_equity": D("29066509666"),
        "treasury": D("59999817"),
    },
}

# Verify balance sheet identities for all 9 snapshots
bs_metrics = {}
bank_debt_map = {
    "21YE": D("0"),
    "22YE": D("700530444") + D("775000000") + D("20737917"),
    "23YE": D("700385000") + D("780000000") + D("10566806"),
    "24YE": D("300176917") + D("500000000") + D("275000"),
    "25H1": D("200160000"),
    "25Q3": D("200160000"),  # note: 267,358,595 cur_noncur_liab includes 200M LT debt due Jan 2026
    "25YE": D("0"),
    "26H1": D("0"),
    "26Q3": D("0"),
}

for p, row in bs_series.items():
    check_eq(f"{p}_assets_sum", row["cur_assets"] + row["noncur_assets"], row["total_assets"], D("1"))
    check_eq(f"{p}_liab_sum", row["cur_liab"] + row["noncur_liab"], row["total_liab"], D("1"))
    check_eq(f"{p}_eq_sum", row["equity_parent"] + row["minority_eq"], row["total_equity"], D("1"))
    check_eq(f"{p}_bs_balance", row["total_liab"] + row["total_equity"], row["total_assets"], D("1"))

    debt = bank_debt_map[p]
    if p == "25Q3":
        # 25H1 had 200.16M LT debt due Jan 2026; 9M25 CF repaid 600M (vs 6M25 CF 600M), so 200M still due at 25Q3
        lease_tot = row["cur_noncur_liab"] - D("200160000") + row["lease_liab_lt"]
    else:
        lease_tot = row["lease_liab_total"]

    bs_metrics[p] = {
        "cash_yi": qf(row["cash"] / D("1e8")),
        "bank_debt_yi": qf(debt / D("1e8")),
        "lease_total_yi": qf(lease_tot / D("1e8")),
        "net_cash_tier1_yi": qf((row["cash"] - debt) / D("1e8")),
        "net_cash_tier2_yi": qf((row["cash"] - debt - lease_tot) / D("1e8")),
        "ar_net_yi": qf(row["ar_net"] / D("1e8")),
        "other_rec_net_yi": qf(row["other_rec_net"] / D("1e8")),
        "liab_asset_ratio_pct": qf(row["total_liab"] / row["total_assets"] * 100, "0.01"),
        "current_ratio": qf(row["cur_assets"] / row["cur_liab"], "0.001"),
        "equity_parent_yi": qf(row["equity_parent"] / D("1e8")),
    }

check_eq("25YE_liab_ratio", D(str(bs_metrics["25YE"]["liab_asset_ratio_pct"])), D("23.53"), D("0.01"))
check_eq("22YE_liab_ratio", D(str(bs_metrics["22YE"]["liab_asset_ratio_pct"])), D("31.82"), D("0.01"))
check_eq("21YE_liab_ratio", D(str(bs_metrics["21YE"]["liab_asset_ratio_pct"])), D("27.27"), D("0.01"))

# Pro-forma Tier 1 / Tier 2 / Tier 3 net cash at 26Q3 (anchor 2026-12-29)
q3_cash = bs_series["26Q3"]["cash"]
q3_lease = bs_series["26Q3"]["lease_liab_total"]
buyback_cash_gap = D(str(setup["balance_sheet_and_net_cash_26Q3"]["buyback_cash_topup_wan"])) * D("1e4")
union_party_custody_26h1 = D("32960521")
zengcheng_minority_div_pay = D("12875501")
guangtie_fy25_div = D("2629451300") * D("0.09")  # 236,650,617

# Setup Tier 3 deducted Guangtie 236.65M as cash outflow; Ch3 proves it nets non-cash against AR!
tier3_setup_conservative = q3_cash - q3_lease - guangtie_fy25_div - zengcheng_minority_div_pay - buyback_cash_gap - union_party_custody_26h1
tier3_ch3_economic = q3_cash - q3_lease - zengcheng_minority_div_pay - buyback_cash_gap - union_party_custody_26h1
tier3_ch3_excl_lease = q3_cash - zengcheng_minority_div_pay - buyback_cash_gap - union_party_custody_26h1

check_eq("tier3_setup_match", tier3_setup_conservative / D("1e8"), D(str(setup["balance_sheet_and_net_cash_26Q3"]["net_cash_t3_yi"])), D("0.02"))
check_true("tier3_ch3_gt_31", tier3_ch3_economic / D("1e8") > D("31.2"))
check_eq("buyback_cash_gap_exact_match", D("99999171") - D("95435530"), D("4563641"), D("1"))

# ==============================================================================
# 2. UNCERTIFICATED HEAVY ASSETS & GOODWILL HEADROOM SHRINKAGE
# ==============================================================================
# Intangible land use rights without certificates
land_net_25ye = D("1582384515")
land_nocert_acq_25ye = D("24768445")
land_nocert_gs4_25ye = D("1022137723")
land_nocert_25ye = land_nocert_acq_25ye + land_nocert_gs4_25ye
land_nocert_pct_25ye = land_nocert_25ye / land_net_25ye * 100

land_net_26h1 = D("1556194941")
land_nocert_acq_26h1 = D("24146912")
land_nocert_gs4_26h1 = D("1008325051")
land_nocert_26h1 = land_nocert_acq_26h1 + land_nocert_gs4_26h1
land_nocert_pct_26h1 = land_nocert_26h1 / land_net_26h1 * 100

# Buildings without certificates (25YE & 26H1)
bldg_net_25ye = D("4406545819")
bldg_nocert_25ye = D("847448412") + D("39310914") + D("340410644")
bldg_nocert_pct_25ye = bldg_nocert_25ye / bldg_net_25ye * 100

bldg_net_26h1 = D("4282562842")
bldg_nocert_26h1 = D("828194877") + D("38433085") + D("333741085")
bldg_nocert_pct_26h1 = bldg_nocert_26h1 / bldg_net_26h1 * 100

check_eq("land_nocert_pct_26h1", land_nocert_pct_26h1, D("66.3450"), D("0.01"))
check_eq("bldg_nocert_pct_26h1", bldg_nocert_pct_26h1, D("28.0292"), D("0.01"))

# Goodwill impairment headroom (22YE - 25YE)
goodwill_carrying = D("281254606")
gw_tests = {
    "22YE": {"recoverable": D("27870732365"), "carrying_cgu": None, "rev_g": "8%-22%", "term_g": "3%", "pretax_wacc": "11%"},
    "23YE": {"recoverable": D("30880766291"), "carrying_cgu": None, "rev_g": "6%-7%", "term_g": "3%", "pretax_wacc": "11%"},
    "24YE": {"recoverable": D("28796283091"), "carrying_cgu": D("25600319227"), "rev_g": "3.3%", "term_g": "0%", "pretax_wacc": "10.5%"},
    "25YE": {"recoverable": D("26644497250"), "carrying_cgu": D("24784803237"), "rev_g": "4.6%", "term_g": "0%", "pretax_wacc": "9.4%"},
}
gw_24_headroom = gw_tests["24YE"]["recoverable"] - gw_tests["24YE"]["carrying_cgu"]
gw_24_pct = gw_24_headroom / gw_tests["24YE"]["carrying_cgu"] * 100
gw_25_headroom = gw_tests["25YE"]["recoverable"] - gw_tests["25YE"]["carrying_cgu"]
gw_25_pct = gw_25_headroom / gw_tests["25YE"]["carrying_cgu"] * 100

check_eq("gw_24_headroom_pct", gw_24_pct, D("12.4841"), D("0.01"))
check_eq("gw_25_headroom_pct", gw_25_pct, D("7.5034"), D("0.01"))

# ==============================================================================
# 3. ACCOUNTS RECEIVABLE AGING, ECL PORTFOLIOS & SINGLE-DEBTOR DSO
# ==============================================================================
ar_aging = {
    "21YE": {"u1y": D("3655942695"), "1_2y": D("762257582"), "2_3y": D("1724675"), "o3y": D("0"), "total": D("4419924952"), "bad": D("23751149"), "ecl": D("0")},
    "22YE": {"u1y": D("3122286341"), "1_2y": D("1497790495"), "2_3y": D("64653367"), "o3y": D("0"), "total": D("4684730203"), "bad": D("28435748"), "ecl": D("4684599")},
    "23YE": {"u1y": D("4823398941"), "1_2y": D("1295753160"), "2_3y": D("125069066"), "o3y": D("29153367"), "total": D("6273374534"), "bad": D("33822678"), "ecl": D("5386930")},
    "24YE": {"u1y": D("4320065745"), "1_2y": D("1383946168"), "2_3y": D("158406598"), "o3y": D("124728569"), "total": D("5987147080"), "bad": D("46833663"), "ecl": D("13010985")},
    "25H1": {"u1y": D("4160668364"), "1_2y": D("1454223810"), "2_3y": D("756271892"), "o3y": D("242622558"), "total": D("6613786624"), "bad": D("46833663"), "ecl": D("0")},
    "25YE": {"u1y": D("3631541687"), "1_2y": D("1118722163"), "2_3y": D("203490755"), "o3y": D("210045724"), "total": D("5163800329"), "bad": D("120066187"), "ecl": D("73232524")},
    "26H1": {"u1y": D("3650950264"), "1_2y": D("1271988387"), "2_3y": D("530107176"), "o3y": D("403736142"), "total": D("5856781969"), "bad": D("120066187"), "ecl": D("0")},
}

ar_aging_out = {}
for k, v in ar_aging.items():
    check_eq(f"{k}_ar_aging_sum", v["u1y"] + v["1_2y"] + v["2_3y"] + v["o3y"], v["total"], D("1"))
    if k in bs_series:
        check_eq(f"{k}_ar_net_match", v["total"] - v["bad"], bs_series[k]["ar_net"], D("1"))
    over_1y = v["1_2y"] + v["2_3y"] + v["o3y"]
    ar_aging_out[k] = {
        "total_yi": qf(v["total"] / D("1e8")),
        "u1y_yi": qf(v["u1y"] / D("1e8")),
        "1_2y_yi": qf(v["1_2y"] / D("1e8")),
        "2_3y_yi": qf(v["2_3y"] / D("1e8")),
        "o3y_yi": qf(v["o3y"] / D("1e8")),
        "over_1y_yi": qf(over_1y / D("1e8")),
        "over_1y_pct": qf(over_1y / v["total"] * 100, "0.01"),
        "o3y_pct": qf(v["o3y"] / v["total"] * 100, "0.01"),
        "bad_yi": qf(v["bad"] / D("1e8")),
        "bad_rate_pct": qf(v["bad"] / v["total"] * 100, "0.01"),
        "ecl_wan": qf(v["ecl"] / D("1e4"), "0.01"),
    }

check_eq("26H1_over1y_yi", D(str(ar_aging_out["26H1"]["over_1y_yi"])), D("22.0583"), D("0.01"))
check_eq("26H1_2_3y_yoy_vs_25YE", (ar_aging["26H1"]["2_3y"] / ar_aging["25YE"]["2_3y"] - 1) * 100, D("160.5067"), D("0.05"))
check_eq("26H1_o3y_yoy_vs_25YE", (ar_aging["26H1"]["o3y"] / ar_aging["25YE"]["o3y"] - 1) * 100, D("92.2135"), D("0.05"))

# AR Portfolio breakdown (P1: China Railway clearing, P2: Entrusted & comprehensive, P3: Non-entrusted & non-CR)
ar_portfolios = {
    "21YE": {"p1": D("121287017"), "p1_b": D("0"), "p2": D("4145616807"), "p2_b": D("20690726"), "p3": D("153021128"), "p3_b": D("3060423")},
    "22YE": {"p1": D("230613262"), "p1_b": D("0"), "p2": D("4273060768"), "p2_b": D("24814625"), "p3": D("181056173"), "p3_b": D("3621123")},
    "23YE": {"p1": D("269407292"), "p1_b": D("0"), "p2": D("5784728754"), "p2_b": D("31688008"), "p3": D("219238488"), "p3_b": D("2134670")},
    "24YE": {"p1": D("187670219"), "p1_b": D("0"), "p2": D("5690020419"), "p2_b": D("44698993"), "p3": D("109456442"), "p3_b": D("2134670")},
    "25H1": {"p1": D("561851302"), "p1_b": D("0"), "p2": D("5636977037"), "p2_b": D("44698993"), "p3": D("414958285"), "p3_b": D("2134670")},
    "25YE": {"p1": D("621490367"), "p1_b": D("0"), "p2": D("4396396415"), "p2_b": D("117931517"), "p3": D("145913547"), "p3_b": D("2134670")},
    "26H1": {"p1": D("375431209"), "p1_b": D("0"), "p2": D("5296241269"), "p2_b": D("117931517"), "p3": D("185109491"), "p3_b": D("2134670")},
}
for k, v in ar_portfolios.items():
    check_eq(f"{k}_p_sum", v["p1"] + v["p2"] + v["p3"], ar_aging[k]["total"], D("1"))
    check_eq(f"{k}_pb_sum", v["p1_b"] + v["p2_b"] + v["p3_b"], ar_aging[k]["bad"], D("1"))

# 2025 RPT Fund Occupation & AR DSO by debtor (from 20260331_2025年度关联方资金占用专项说明.pdf, unit: 万元)
# Note: 2025RPT_Occ figures in 万元 match 2025AR p.125-126 to rounding!
ar_debtor_turnover_25 = {
    "国铁集团": {"open": D("189490000"), "add": D("20352910000"), "repay": D("19918840000"), "end": D("623560000"), "26h1_end": D("375431209")},
    "广铁集团本部": {"open": D("1758040000"), "add": D("5550890000"), "repay": D("6773300000"), "end": D("535630000"), "26h1_end": D("771395864")},
    "广东铁路有限公司": {"open": D("2220180000"), "add": D("1132760000"), "repay": D("1272480000"), "end": D("2080460000"), "26h1_end": D("2115948125")},
    "厦深铁路": {"open": D("59820000"), "add": D("659780000"), "repay": D("614010000"), "end": D("105590000"), "26h1_end": D("125375880")},
    "广铁其他附属公司(含东北/深铁)": {"open": D("1134430000"), "add": D("2213220000"), "repay": D("2132470000"), "end": D("1215180000"), "26h1_end": D("1402880994")},
    "国铁附属公司": {"open": D("386600000"), "add": D("2015020000"), "repay": D("2091140000"), "end": D("310480000"), "26h1_end": D("625079949")},
}
dso_out = {}
for name, d in ar_debtor_turnover_25.items():
    check_eq(f"occ_flow_{name}", d["open"] + d["add"] - d["repay"], d["end"], D("10000"))
    avg_bal = (d["open"] + d["end"]) / 2
    dso = avg_bal / d["add"] * D("365")
    dso_out[name] = {
        "open_yi": qf(d["open"] / D("1e8")),
        "add_yi": qf(d["add"] / D("1e8")),
        "repay_yi": qf(d["repay"] / D("1e8")),
        "end_25ye_yi": qf(d["end"] / D("1e8")),
        "end_26h1_yi": qf(d["26h1_end"] / D("1e8")),
        "dso_days_25": qf(dso, "0.1"),
        "share_26h1_ar_pct": qf(d["26h1_end"] / ar_aging["26H1"]["total"] * 100, "0.01"),
    }

check_true("dso_guangdong_railway_gt_650", D(str(dso_out["广东铁路有限公司"]["dso_days_25"])) > D("650"))
check_true("dso_cr_lt_10", D(str(dso_out["国铁集团"]["dso_days_25"])) < D("10"))
check_eq("guangdong_railway_26h1_share", D(str(dso_out["广东铁路有限公司"]["share_26h1_ar_pct"])), D("36.13"), D("0.02"))

# Non-related top debtor: Guangzhou Nansha Port Railway
nansha_25ye = D("201011791")
nansha_bad_25ye = D("18299629")
nansha_26h1 = D("224504591")
nansha_bad_26h1 = D("18299629")
check_eq("nansha_bad_rate_25ye", nansha_bad_25ye / nansha_25ye * 100, D("9.1038"), D("0.01"))
check_eq("nansha_bad_rate_26h1", nansha_bad_26h1 / nansha_26h1 * 100, D("8.1511"), D("0.01"))

# ==============================================================================
# 4. OTHER RECEIVABLES & PASS-THROUGH ENGINEERING CONTRACTION
# ==============================================================================
or_breakdown = {
    "22YE": {"eng": D("279071370"), "tianhe": D("128902764"), "other": D("55554696"), "gross": D("463528830"), "bad": D("1280605")},
    "23YE": {"eng": D("445186668"), "tianhe": D("128902764"), "other": D("59891856"), "gross": D("633981288"), "bad": D("1219659")},
    "24YE": {"eng": D("798811680"), "tianhe": D("128902764"), "other": D("31465047"), "gross": D("959179491"), "bad": D("1219659")},
    "25YE": {"eng": D("795692994"), "tianhe": D("128902764"), "other": D("56513800"), "gross": D("981109558"), "bad": D("1219659")},
    "26H1": {"eng": D("301934454"), "tianhe": D("128902764"), "other": D("25336366"), "gross": D("456173584"), "bad": D("1219659")},
}
for k, v in or_breakdown.items():
    check_eq(f"{k}_or_sum", v["eng"] + v["tianhe"] + v["other"], v["gross"], D("1"))
# Check pass-through engineering liability mirror (25YE -> 26H1)
eng_ar_drop_26h1 = or_breakdown["25YE"]["eng"] - or_breakdown["26H1"]["eng"]
eng_other_pay_drop_26h1 = D("1272906409") - D("895740156")
eng_ap_drop_26h1 = D("551053888") - D("279884651")
check_eq("eng_ar_drop_yi", eng_ar_drop_26h1 / D("1e8"), D("4.9376"), D("0.01"))
check_eq("eng_pay_drop_yi", (eng_other_pay_drop_26h1 + eng_ap_drop_26h1) / D("1e8"), D("6.4834"), D("0.01"))

tianhe_amt = D("128902764")
tianhe_26h1_share = tianhe_amt / or_breakdown["26H1"]["gross"] * 100
check_eq("tianhe_26h1_share", tianhe_26h1_share, D("28.2574"), D("0.01"))

# ==============================================================================
# 5. RELATED-PARTY NET EXPOSURE MATRIX & NON-CASH NETTING ACCOUNTING PROOF
# ==============================================================================
# Note: 24YE uses 2025AR comparative figures for consistency (minor 24AR->25AR reclassification on contract liab/other payables)
rpt_balances = {
    "24YE": {
        "gt_ar_gross": D("1758038027"),
        "gt_sub_ar_gross": D("2220177018") + D("59816659") + D("12597146") + D("1121825329"),
        "assoc_ar_gross": D("0"),
        "gt_group_ar_bad": D("42084821"),
        "gt_or_gross": D("3909424"),
        "gt_sub_or_gross": D("30223912") + D("26501172") + D("40625593") + D("168441193"),
        "assoc_or_gross": D("303722"),
        "gt_group_or_bad": D("396186"),
        "gt_prepay": D("294059"),
        "gt_sub_prepay": D("32830826"),
        "gt_sub_onca": D("9749297"),
        "gt_ap": D("112498695"),
        "gt_sub_ap": D("1113885328"),  # 1303850648 - 112498695 - 77466625
        "assoc_ap": D("77466625"),
        "gt_cl": D("2862525"),
        "gt_sub_cl": D("15598586"),
        "assoc_cl": D("68200"),
        "gt_op": D("186338459"),
        "gt_sub_op": D("668191341"),  # 920030499 - 186338459 - 65500699
        "assoc_op": D("65500699"),
        "gt_lease_liab": D("1395067264"),
        "gt_sub_oncl": D("0"),
        # China Railway (国铁集团及附属)
        "cr_ar_gross": D("189491419") + D("386597444"),
        "cr_ar_bad": D("0"),
        "cr_or_gross": D("531817082"),
        "cr_or_bad": D("677157"),
        "cr_prepay": D("0"),
        "cr_ap": D("81043848"),
        "cr_op": D("99079163"),
    },
    "25YE": {
        "gt_ar_gross": D("535633919"),
        "gt_sub_ar_gross": D("2080462501") + D("105590997") + D("19095033") + D("7431086") + D("1188651810"),
        "assoc_ar_gross": D("2025830"),
        "gt_group_ar_bad": D("97548245"),
        "gt_or_gross": D("27758800"),
        "gt_sub_or_gross": D("27499588") + D("24152303") + D("58651064") + D("211427294"),
        "assoc_or_gross": D("228931"),
        "gt_group_or_bad": D("500181"),
        "gt_prepay": D("15569863"),
        "gt_sub_prepay": D("63108053"),
        "gt_sub_onca": D("6586662"),
        "gt_ap": D("154794717"),
        "gt_sub_ap": D("713031112"),  # 911907425 - 154794717 - 44081596
        "assoc_ap": D("44081596"),
        "gt_cl": D("339623"),
        "gt_sub_cl": D("42724026"),
        "assoc_cl": D("58200"),
        "gt_op": D("54714936"),
        "gt_sub_op": D("680805334"),  # 764865390 - 54714936 - 29345120
        "assoc_op": D("29345120"),
        "gt_lease_liab": D("1397048382"),
        "gt_sub_oncl": D("175971219"),
        "cr_ar_gross": D("623563900") + D("310477154"),
        "cr_ar_bad": D("1917747"),
        "cr_or_gross": D("478629496"),
        "cr_or_bad": D("685004"),
        "cr_prepay": D("7440"),
        "cr_ap": D("74751293"),
        "cr_op": D("112313587"),
    },
    "26H1": {
        "gt_ar_gross": D("771395864"),
        "gt_sub_ar_gross": D("2115948125") + D("125375880") + D("16454224") + D("14519396") + D("1371907374"),
        "assoc_ar_gross": D("3142277"),
        "gt_group_ar_bad": D("97548245"),
        "gt_or_gross": D("1937844"),
        "gt_sub_or_gross": D("10938780") + D("18977370") + D("1996") + D("146564942"),
        "assoc_or_gross": D("3071312"),
        "gt_group_or_bad": D("500181"),
        "gt_prepay": D("5771786"),
        "gt_sub_prepay": D("71442117"),
        "gt_sub_onca": D("162681818"),
        "gt_ap": D("165540748"),
        "gt_sub_ap": D("539167978"),  # 716504873 - 165540748 - 11796147
        "assoc_ap": D("11796147"),
        "gt_cl": D("241171"),
        "gt_sub_cl": D("31966543"),
        "assoc_cl": D("58200"),
        "gt_op": D("88738988"),
        "gt_sub_op": D("565477647"),  # 680730221 - 88738988 - 26513586
        "assoc_op": D("26513586"),
        "gt_lease_liab": D("1397506498"),
        "gt_sub_oncl": D("173114158"),
        "cr_ar_gross": D("375431209") + D("625079949"),
        "cr_ar_bad": D("1917747"),
        "cr_or_gross": D("129923788"),
        "cr_or_bad": D("685004"),
        "cr_prepay": D("0"),
        "cr_ap": D("85920078"),
        "cr_op": D("104048355"),
    },
}

# Validate subtotals against 2025AR p.125-126 & 2026H1 p.99-100
check_eq("24_gt_ar_tot", rpt_balances["24YE"]["gt_ar_gross"] + rpt_balances["24YE"]["gt_sub_ar_gross"] + rpt_balances["24YE"]["assoc_ar_gross"], D("5172454179"), D("1"))
check_eq("25_gt_ar_tot", rpt_balances["25YE"]["gt_ar_gross"] + rpt_balances["25YE"]["gt_sub_ar_gross"] + rpt_balances["25YE"]["assoc_ar_gross"], D("3938891176"), D("1"))
check_eq("26_gt_ar_tot", rpt_balances["26H1"]["gt_ar_gross"] + rpt_balances["26H1"]["gt_sub_ar_gross"] + rpt_balances["26H1"]["assoc_ar_gross"], D("4418743140"), D("1"))
check_eq("24_gt_or_tot", rpt_balances["24YE"]["gt_or_gross"] + rpt_balances["24YE"]["gt_sub_or_gross"] + rpt_balances["24YE"]["assoc_or_gross"], D("270005016"), D("1"))
check_eq("25_gt_or_tot", rpt_balances["25YE"]["gt_or_gross"] + rpt_balances["25YE"]["gt_sub_or_gross"] + rpt_balances["25YE"]["assoc_or_gross"], D("349717980"), D("1"))
check_eq("26_gt_or_tot", rpt_balances["26H1"]["gt_or_gross"] + rpt_balances["26H1"]["gt_sub_or_gross"] + rpt_balances["26H1"]["assoc_or_gross"], D("181492244"), D("1"))
check_eq("24_gt_ap_tot", rpt_balances["24YE"]["gt_ap"] + rpt_balances["24YE"]["gt_sub_ap"] + rpt_balances["24YE"]["assoc_ap"], D("1303850648"), D("1"))
check_eq("25_gt_ap_tot", rpt_balances["25YE"]["gt_ap"] + rpt_balances["25YE"]["gt_sub_ap"] + rpt_balances["25YE"]["assoc_ap"], D("911907425"), D("1"))
check_eq("26_gt_ap_tot", rpt_balances["26H1"]["gt_ap"] + rpt_balances["26H1"]["gt_sub_ap"] + rpt_balances["26H1"]["assoc_ap"], D("716504873"), D("1"))
check_eq("24_gt_op_tot", rpt_balances["24YE"]["gt_op"] + rpt_balances["24YE"]["gt_sub_op"] + rpt_balances["24YE"]["assoc_op"], D("920030499"), D("1"))
check_eq("25_gt_op_tot", rpt_balances["25YE"]["gt_op"] + rpt_balances["25YE"]["gt_sub_op"] + rpt_balances["25YE"]["assoc_op"], D("764865390"), D("1"))
check_eq("26_gt_op_tot", rpt_balances["26H1"]["gt_op"] + rpt_balances["26H1"]["gt_sub_op"] + rpt_balances["26H1"]["assoc_op"], D("680730221"), D("1"))
check_eq("25_cr_ar_tot", rpt_balances["25YE"]["cr_ar_gross"], D("934041054"), D("1"))
check_eq("26_cr_ar_tot", rpt_balances["26H1"]["cr_ar_gross"], D("1000511158"), D("1"))

rpt_net_out = {}
for p, r in rpt_balances.items():
    gt_assets_net = (
        r["gt_ar_gross"] + r["gt_sub_ar_gross"] + r["assoc_ar_gross"] - r["gt_group_ar_bad"]
        + r["gt_or_gross"] + r["gt_sub_or_gross"] + r["assoc_or_gross"] - r["gt_group_or_bad"]
        + r["gt_prepay"] + r["gt_sub_prepay"] + r["gt_sub_onca"]
    )
    gt_op_liab = (
        r["gt_ap"] + r["gt_sub_ap"] + r["assoc_ap"]
        + r["gt_cl"] + r["gt_sub_cl"] + r["assoc_cl"]
        + r["gt_op"] + r["gt_sub_op"] + r["assoc_op"]
    )
    gt_div_pay = guangtie_fy25_div if p == "26H1" else D("0")
    gt_all_liab = gt_op_liab + r["gt_lease_liab"] + r["gt_sub_oncl"] + gt_div_pay
    gt_net_op = gt_assets_net - gt_op_liab
    gt_net_all = gt_assets_net - gt_all_liab

    cr_assets_net = r["cr_ar_gross"] - r["cr_ar_bad"] + r["cr_or_gross"] - r["cr_or_bad"] + r["cr_prepay"]
    cr_liab = r["cr_ap"] + r["cr_op"]
    cr_net = cr_assets_net - cr_liab

    rpt_net_out[p] = {
        "gt_assets_net_yi": qf(gt_assets_net / D("1e8")),
        "gt_op_liab_yi": qf(gt_op_liab / D("1e8")),
        "gt_lease_yi": qf(r["gt_lease_liab"] / D("1e8")),
        "gt_oncl_yi": qf(r["gt_sub_oncl"] / D("1e8")),
        "gt_div_pay_yi": qf(gt_div_pay / D("1e8")),
        "gt_all_liab_yi": qf(gt_all_liab / D("1e8")),
        "gt_net_op_yi": qf(gt_net_op / D("1e8")),
        "gt_net_all_yi": qf(gt_net_all / D("1e8")),
        "cr_assets_net_yi": qf(cr_assets_net / D("1e8")),
        "cr_liab_yi": qf(cr_liab / D("1e8")),
        "cr_net_yi": qf(cr_net / D("1e8")),
        "total_rpt_net_all_yi": qf((gt_net_all + cr_net) / D("1e8")),
    }

check_true("gt_net_all_always_positive_gt_10yi", D(str(rpt_net_out["26H1"]["gt_net_all_yi"])) > D("10"))
check_true("total_rpt_net_all_26h1_gt_20yi", D(str(rpt_net_out["26H1"]["total_rpt_net_all_yi"])) > D("20"))

# Non-cash netting & True FCFE reconciliation (FY23 - FY26E)
# 1) FY25 Indirect CF exact proof:
fy25_ind_lines = [
    D("1425438506"), D("73232524"), D("6888374"), D("1905794862"), D("16084567"),
    D("53937460"), D("134393"), D("-373313067"), D("5049870"), D("74409167"),
    D("-27991995"), D("201469308"), D("-2492724"), D("-5601267"),
    D("933539255"), D("-825069779"),
]
check_eq("fy25_indirect_ocf", sum(fy25_ind_lines), D("3461509454"), D("1"))

# 2) FY24-26H1 Non-cash netting figures:
netting_history = {
    "FY23": {"lease_cash": D("64411934"), "lease_noncash": D("0"), "div_noncash": D("0"), "total_noncash": D("0")},
    "FY24": {"lease_cash": D("270052"), "lease_noncash": D("65283019"), "div_noncash": D("184052000"), "total_noncash": D("249335019")},
    "FY25": {"lease_cash": D("78015"), "lease_noncash": D("66424859"), "div_noncash": D("182392564"), "total_noncash": D("248817423")},
    "26H1": {"lease_cash": D("0"), "lease_noncash": D("33773585"), "div_noncash": D("1457"), "total_noncash": D("33775042")},
}
for k, v in netting_history.items():
    check_eq(f"{k}_noncash_sum", v["lease_noncash"] + v["div_noncash"], v["total_noncash"], D("1"))

# True FCFE correction on TTM(26Q3) & FY25:
# Remember: Net cash delta = OCF + ICF + FCF.
# When lease (L_nc) and Guangtie dividend (D_nc) are settled by Cr AR / Dr Lease or DivPay:
# - Reported OCF is ALREADY reduced by (L_nc + D_nc)!
# - Reported FCF cash outflow is ALSO reduced by (L_nc + D_nc)!
# Therefore:
# - Cash-basis True FCFE (after ALL lease rent, before equity dividends, before minority div):
#   Does NOT deduct L_nc a second time! Instead, to restore pre-dividend FCFE, we ADD BACK D_nc (if settled in the period)!
#   Wait: let's check both views cleanly for TTM(26Q3):
#   * Setup conservative TTM True FCFE = 31.024 - 10.797 - 0.6755 - 0.0147 = 19.537亿 (double-counted 0.6755亿 non-cash lease AND left 1.82-2.37亿 dividend netting inside OCF suppression!)
#   * Corrected Cash-Basis True FCFE (no double-deduction of lease, no dividend add-back): 31.024 - 10.797 - 0.0147 = 20.213亿!
#   * Economic True FCFE (also adding back Guangtie FY25 dividend 2.3665亿 settled in 26Q3; or FY24 1.8239亿 for FY25):
#     Let's compute exact figures for FY24, FY25, and TTM(26Q3)!
fy24_ocf = D("2710300274")
fy24_capex = D("1294830513")
fy24_min_div = D("490001")
fy24_fcf_simple = fy24_ocf - fy24_capex
fy24_true_fcfe_nodbl = fy24_fcf_simple - fy24_min_div  # lease already in OCF via netting
fy24_true_fcfe_econ = fy24_true_fcfe_nodbl + netting_history["FY24"]["div_noncash"]

fy25_ocf = D("3461509454")
fy25_capex = D("686146456")
fy25_min_div = D("1469999")
fy25_fcf_simple = fy25_ocf - fy25_capex
fy25_true_fcfe_nodbl = fy25_fcf_simple - fy25_min_div
fy25_true_fcfe_econ = fy25_true_fcfe_nodbl + netting_history["FY25"]["div_noncash"]

ttm_min_div = D("1469999")
ttm_true_fcfe_setup = TTM_SIMPLE_FCF - D("67547170") - ttm_min_div
ttm_true_fcfe_nodbl = TTM_SIMPLE_FCF - ttm_min_div
ttm_true_fcfe_econ = ttm_true_fcfe_nodbl + guangtie_fy25_div  # if Guangtie 2.3665亿 netted in 26Q3 (which reduced 26Q3 Other Payables by 515.34M)

check_eq("setup_ttm_true_fcfe_match", ttm_true_fcfe_setup / D("1e8"), D(str(setup["earnings_and_cash_flow"]["ttm_26Q3"]["true_fcfe_est_yi"])), D("0.02"))
check_eq("ttm_nodbl_gt_setup", (ttm_true_fcfe_nodbl - ttm_true_fcfe_setup), D("67547170"), D("1"))
check_eq("ttm_econ_gt_nodbl", (ttm_true_fcfe_econ - ttm_true_fcfe_nodbl), guangtie_fy25_div, D("1"))

# Verify 26Q3 Other Payables drop vs H-share + Guangtie dividend
op_drop_25q3 = D("3376204441") - D("2859581369")
op_drop_26q3 = D("2942418391") - D("2427074433")
h_div_fy25 = D("1431300000") * D("0.09")  # 128,817,000
a_non_gt_div_fy25 = D("637518330") - guangtie_fy25_div - h_div_fy25  # 272,050,713!
check_eq("26h1_cash_div_exact", a_non_gt_div_fy25, D("272050713"), D("1"))
check_eq("26h1_ending_div_pay_reconcile", guangtie_fy25_div + h_div_fy25 + D("19467") + zengcheng_minority_div_pay, D("378362585"), D("1"))

# ==============================================================================
# 6. NEGATIVE-AMORTIZATION LEASE LIABILITY & 2026-12-31 RENEWAL CLIFF
# ==============================================================================
lease_history = {
    "21YE": {"open": None, "interest": None, "cash_pay": None, "noncash_pay": None, "end": D("1384083828")},
    "22YE": {"open": D("1384083828"), "interest": None, "cash_pay": D("63257852"), "noncash_pay": D("0"), "end": D("1388728841")},
    "23YE": {"open": D("1388728841"), "interest": D("68114145"), "cash_pay": D("64411934"), "noncash_pay": D("0"), "end": D("1392431052")},
    "24YE": {"open": D("1392431052"), "interest": D("68278497"), "cash_pay": D("270052"), "noncash_pay": D("65283019"), "end": D("1395156478")},
    "25YE": {"open": D("1395156478"), "interest": D("68394778"), "cash_pay": D("78015"), "noncash_pay": D("66424859"), "end": D("1397048382")},
    "26H1": {"open": D("1397048382"), "interest": D("34231701"), "cash_pay": D("0"), "noncash_pay": D("33773585"), "end": D("1397506498")},
}
lease_out = {}
for k, v in lease_history.items():
    if v["open"] is not None and v["interest"] is not None:
        tot_pay = v["cash_pay"] + v["noncash_pay"]
        check_eq(f"{k}_lease_roll", v["open"] + v["interest"] - tot_pay, v["end"], D("5"))
        implied_rate = (v["interest"] * (2 if k == "26H1" else 1)) / v["open"] * 100
        neg_amort = v["interest"] - tot_pay
        lease_out[k] = {
            "open_yi": qf(v["open"] / D("1e8")),
            "interest_wan": qf(v["interest"] / D("1e4"), "0.01"),
            "tot_pay_wan": qf(tot_pay / D("1e4"), "0.01"),
            "neg_amort_wan": qf(neg_amort / D("1e4"), "0.01"),
            "implied_rate_pct": qf(implied_rate, "0.001"),
            "end_yi": qf(v["end"] / D("1e8")),
        }
        check_true(f"{k}_neg_amort_positive", neg_amort > 0)
        check_true(f"{k}_implied_rate_near_490", D("4.85") <= implied_rate <= D("4.95"))

check_eq("lease_4y_neg_amort_total", lease_history["26H1"]["end"] - lease_history["21YE"]["end"], D("13422670"), D("5"))

# Undiscounted lease maturity at 26H1: 68.095M (1y), 69.225M (1-2y), 209.895M (2-5y), 5285.00M (>5y) = 5632.215M
undisc_26h1 = D("68095000") + D("69225000") + D("209895000") + D("5285000000")
check_eq("26h1_undisc_lease", undisc_26h1, D("5632215000"), D("1"))
# Contractual cap under 2004-11-15 agreement (effective 2007-01-01, 20 years -> expires 2026-12-31): 74,000,000/yr
cap_2004 = D("74000000")
headroom_to_cap = cap_2004 - D("68095000")
check_eq("lease_cap_headroom_wan", headroom_to_cap / D("1e4"), D("590.5"), D("0.1"))

# ==============================================================================
# 7. INVESTMENT SHELLS & LEGACY ENTITIES PENETRATION
# ==============================================================================
# (a) FVOCI: SCGC (深创投 1.4%), China Railway Express (中铁快运 0.41%), Huangpu Yuehua
scgc_cost = D("118717400")
scgc_fv_20_23 = D("361305320")  # 118,717,400 + 242,587,920
scgc_fv_24 = D("471452920")
scgc_fv_25_26h1 = D("697688757")
scgc_gain_25 = scgc_fv_25_26h1 - scgc_cost  # 578,971,357
scgc_implied_total_val = scgc_fv_25_26h1 / D("0.014")
scgc_deferred_tax_25 = scgc_gain_25 * D("0.25")
scgc_after_tax_book = scgc_fv_25_26h1 - scgc_deferred_tax_25
check_eq("scgc_gain_exact", scgc_gain_25, D("578971357"), D("1"))

cre_cost = D("99672518")
cre_fv_25 = D("5204718")
cre_loss = cre_cost - cre_fv_25  # 94,467,800
check_eq("cre_loss_exact", cre_loss, D("94467800"), D("1"))
check_eq("fvoci_net_gain_25ye", scgc_gain_25 - cre_loss, D("484503557"), D("1"))
check_eq("fvoci_dtl_25ye", (scgc_gain_25 - cre_loss) * D("0.25"), D("121125889.25"), D("1"))

scgc_dividends = {
    "FY20": D("7735270"),
    "FY22": D("13120616"),
    "FY23": D("16285487"),
    "FY24": D("9438022"),
    "FY25": D("8401674"),
    "26H1": D("10754143"),
}

# (b) Associates: Guangzhou Tiecheng (49%) & Shentu (24.42%)
tiecheng_26h1_nav = D("346006877")
tiecheng_26h1_book = tiecheng_26h1_nav * D("0.49")  # 169,543,369.73 -> 169,543,370
tiecheng_gz_east_rebuild = D("2132000000") * D("0.49")  # 1,044,680,000
check_eq("tiecheng_book_exact", tiecheng_26h1_book, D("169543370"), D("1"))
check_eq("tiecheng_rebuild_multiple", tiecheng_gz_east_rebuild / D("169543370"), D("6.1617"), D("0.01"))

shentu_26h1_assets = D("4669181278")
shentu_26h1_liab = D("3929542837")
shentu_26h1_nav = D("739638441")
shentu_26h1_lev = shentu_26h1_liab / shentu_26h1_assets * 100
shentu_26h1_npm = D("23185432") / D("1043863862") * 100
shentu_25_npm = D("48004574") / D("2195032121") * 100
check_eq("shentu_lev_26h1", shentu_26h1_lev, D("84.1591"), D("0.01"))
check_eq("shentu_npm_26h1", shentu_26h1_npm, D("2.2211"), D("0.01"))

# (c) Zengcheng Lihua (44.72% consolidated zombie)
zclh_26h1_assets = D("245260000")
zclh_26h1_nav = D("-173280000")
zclh_26h1_intang_apprec = D("180810309")
zclh_26h1_dtl = D("45202577")
check_eq("zclh_dtl_25pct", zclh_26h1_intang_apprec * D("0.25"), zclh_26h1_dtl, D("1"))

# Shell valuation summary (after-tax / haircutted realizable range, excluding Tiecheng to avoid double-counting with Ch4)
shell_book_total = D("704611354") + D("353734681") + tianhe_amt - D("173114158")  # FVOCI + LTI + Tianhe - Easement NCL? Wait: keep each line separate!
scgc_low = scgc_after_tax_book * D("0.60")   # 40% illiquidity/long-hold discount on after-tax FV
scgc_high = scgc_after_tax_book * D("0.85")  # 15% discount
shentu_low = D("180619707") * D("0.30")
shentu_high = D("180619707") * D("0.60")
other_fvoci_val = D("5204718") + D("1717879")
# Note: Tiecheng 1.695亿 kept at book floor here (upside ~10.45亿 gross / net to be modeled in Ch4 GZ East rebuild)
shell_ex_tiecheng_book = scgc_fv_25_26h1 + other_fvoci_val + D("180619707")
shell_ex_tiecheng_low = scgc_low + D("0") + shentu_low
shell_ex_tiecheng_high = scgc_high + other_fvoci_val + shentu_high

# ==============================================================================
# 8. TWO 4x4 SENSITIVITY MATRICES [CONDITIONAL CALCULATIONS]
# ==============================================================================
# Matrix 3A: Credit Impairment Stress Test
# Rows: Over-1y AR (22.0583 yi at 26H1) incremental write-down rate: 2%, 5%, 10%, 15%
# Cols: Tianhe land receivable (1.2890 yi) write-down rate: 0%, 25%, 50%, 100%
# Tax shield = 27.5% steady ETR (actually impairment may be non-deductible until tax approval! Let's check: 2025AR p.101 has 未报批的资产处置损失; for ECL, tax law only deducts actual write-offs, creating DTA at 25% -> 25% tax shield on statutory rate! Using 25% statutory DTA shield is more accurate than 27.5% ETR, or let's verify: DTA is measured at 25%! Yes! Let's use 25% DTA shield and note it explicitly.)
over_1y_26h1 = ar_aging["26H1"]["1_2y"] + ar_aging["26H1"]["2_3y"] + ar_aging["26H1"]["o3y"]
ar_imp_rates = [D("0.02"), D("0.05"), D("0.10"), D("0.15")]
tianhe_imp_rates = [D("0.00"), D("0.25"), D("0.50"), D("1.00")]

matrix_3a = {}
for ar_r in ar_imp_rates:
    row_dict = {}
    for th_r in tianhe_imp_rates:
        pretax_hit = over_1y_26h1 * ar_r + tianhe_amt * th_r
        aftertax_hit = pretax_hit * D("0.75")  # 25% statutory DTA offset
        ttm_erosion_pct = aftertax_hit / TTM_REC_NP * 100
        row_dict[f"tianhe_{int(th_r*100)}pct"] = {
            "pretax_hit_yi": qf(pretax_hit / D("1e8"), "0.001"),
            "aftertax_hit_yi": qf(aftertax_hit / D("1e8"), "0.001"),
            "ttm_erosion_pct": qf(ttm_erosion_pct, "0.1"),
        }
    matrix_3a[f"ar_over1y_{int(ar_r*100)}pct"] = row_dict

check_eq("m3a_10_50_pretax", D(str(matrix_3a["ar_over1y_10pct"]["tianhe_50pct"]["pretax_hit_yi"])), D("2.850"), D("0.01"))

# Matrix 3B: Balance Sheet & Lease Renewal Re-anchoring Matrix
# Rows: Guangtie land lease renewal rent hike at 2026-12-31 expiry: 0%, +25%, +50%, +100%
#   Base rent ~6,810万/yr; perpetual PV incremental liability = delta_rent / 4.90% (post-tax equity impact? Lease liability + ROU or pure NPV burden = delta_rent / 4.90%!)
#   Wait: if lease renews on same ROU/Lease framework, incremental PV of lease obligation = delta_rent / 0.049 (if perpetual) or 20-year PV factor at 4.90% = (1 - 1.049^-20)/0.049 = 12.567x! Wait: in current BS, >5y obligation implies ~80-year horizon so PV is close to rent/4.90% (~13.98亿)! Let's check exact base: 6,810万 / 4.90% = 13.90亿 (matches 13.98亿!). So delta_rent / 0.049 = exact incremental lease liability!
# Cols: Net non-core shell & receivable adjustments (亿元): -5.0, 0.0, +5.0, +10.0
#   (e.g., -5.0亿 = heavy AR/Tianhe/Shentu write-down; +5.0亿 = SCGC after-tax + Tiecheng partial; +10.0亿 = Tiecheng GZ East rebuild + SCGC)
rent_hikes = [D("0.00"), D("0.25"), D("0.50"), D("1.00")]
shell_adjs_yi = [D("-5.0"), D("0.0"), D("5.0"), D("10.0")]
base_rent = D("68095000")
disc_rate = D("0.049")

matrix_3b = {}
for rh in rent_hikes:
    delta_lease_pv = (base_rent * rh) / disc_rate
    adj_lease_total = q3_lease + delta_lease_pv
    # Tier 2 net cash after adjusted lease
    adj_net_cash = q3_cash - adj_lease_total
    row_dict = {}
    for adj_yi in shell_adjs_yi:
        adj_eq = PRO_FORMA_EQUITY_PARENT + adj_yi * D("1e8") - delta_lease_pv
        a_pb = MCAP_FULL_A / adj_eq
        h_pb = MCAP_FULL_H / adj_eq
        # H implied core business EV / TTM rec NP: (Full H MCap - (Cash - Adj Lease + SCGC_aftertax_mid + adj_yi?))
        # Simpler & super clean: H-share Adjusted EV = Full H MCap - (q3_cash - adj_lease_total) - max(0, adj_yi)
        # Wait: let's define H_adj_EV = Full_H_MCap - (q3_cash - adj_lease_total) - (adj_yi * 1e8 if adj_yi > 0 else 0)
        # Actually, better: H_adj_EV = Full_H_MCap - (q3_cash - adj_lease_total); wait if shell_adj changes NAV, show:
        # Adjusted Equity (yi) | A-share Adj PB | H-share Adj PB | H-share Adj EV/TTM Rec NP
        h_adj_ev = MCAP_FULL_H - adj_net_cash - (adj_yi * D("1e8") if adj_yi > 0 else D("0"))
        h_ev_np = h_adj_ev / TTM_REC_NP
        row_dict[f"shell_{adj_yi:+.1f}yi"] = {
            "delta_lease_pv_yi": qf(delta_lease_pv / D("1e8"), "0.01"),
            "adj_equity_yi": qf(adj_eq / D("1e8"), "0.01"),
            "a_adj_pb": qf(a_pb, "0.0001"),
            "h_adj_pb": qf(h_pb, "0.0001"),
            "h_adj_ev_np": qf(h_ev_np, "0.01"),
        }
    matrix_3b[f"rent_hike_{int(rh*100)}pct"] = row_dict

check_eq("m3b_base_a_pb", D(str(matrix_3b["rent_hike_0pct"]["shell_+0.0yi"]["a_adj_pb"])), D("0.7859"), D("0.001"))
check_eq("m3b_base_h_pb", D(str(matrix_3b["rent_hike_0pct"]["shell_+0.0yi"]["h_adj_pb"])), D("0.4457"), D("0.001"))

# Monotonicity assertions for Matrix 3A and Matrix 3B (16 + 16 = 32 cells)
for r_idx, ar_r in enumerate(ar_imp_rates):
    rk = f"ar_over1y_{int(ar_r*100)}pct"
    for c_idx, th_r in enumerate(tianhe_imp_rates):
        ck = f"tianhe_{int(th_r*100)}pct"
        cell = matrix_3a[rk][ck]
        check_true(f"m3a_nonneg_{rk}_{ck}", cell["pretax_hit_yi"] > 0 and cell["aftertax_hit_yi"] > 0)
        if c_idx > 0:
            prev_ck = f"tianhe_{int(tianhe_imp_rates[c_idx-1]*100)}pct"
            check_true(f"m3a_col_mono_{rk}_{ck}", cell["pretax_hit_yi"] > matrix_3a[rk][prev_ck]["pretax_hit_yi"])
        if r_idx > 0:
            prev_rk = f"ar_over1y_{int(ar_imp_rates[r_idx-1]*100)}pct"
            check_true(f"m3a_row_mono_{rk}_{ck}", cell["pretax_hit_yi"] > matrix_3a[prev_rk][ck]["pretax_hit_yi"])

for r_idx, rh in enumerate(rent_hikes):
    rk = f"rent_hike_{int(rh*100)}pct"
    for c_idx, adj_yi in enumerate(shell_adjs_yi):
        ck = f"shell_{adj_yi:+.1f}yi"
        cell = matrix_3b[rk][ck]
        check_true(f"m3b_valid_pb_{rk}_{ck}", cell["a_adj_pb"] > cell["h_adj_pb"] > 0)
        if c_idx > 0:
            prev_ck = f"shell_{shell_adjs_yi[c_idx-1]:+.1f}yi"
            check_true(f"m3b_col_mono_{rk}_{ck}", cell["adj_equity_yi"] > matrix_3b[rk][prev_ck]["adj_equity_yi"])
        if r_idx > 0:
            prev_rk = f"rent_hike_{int(rent_hikes[r_idx-1]*100)}pct"
            check_true(f"m3b_row_mono_{rk}_{ck}", cell["adj_equity_yi"] < matrix_3b[prev_rk][ck]["adj_equity_yi"])

# ==============================================================================
# 9. EXPORT JSON & ASSERT SUMMARY
# ==============================================================================
result = {
    "meta": {
        "company": "广深铁路 (601333.SH / 00525.HK)",
        "chapter": "第3章：资产负债表实质、“非现金关联轧差”与信用/投资壳透视",
        "valuation_anchor_date": "2026-12-29",
        "report_date": "2026-12-30",
        "checks": checks,
    },
    "bs_metrics_21ye_26q3": bs_metrics,
    "pro_forma_net_cash_26q3": {
        "cash_yi": qf(q3_cash / D("1e8")),
        "bank_debt_yi": 0.0,
        "lease_total_yi": qf(q3_lease / D("1e8")),
        "tier1_yi": qf(q3_cash / D("1e8")),
        "tier2_yi": qf((q3_cash - q3_lease) / D("1e8")),
        "tier3_setup_conservative_yi": qf(tier3_setup_conservative / D("1e8")),
        "tier3_ch3_economic_yi": qf(tier3_ch3_economic / D("1e8")),
        "tier3_ch3_excl_lease_yi": qf(tier3_ch3_excl_lease / D("1e8")),
        "guangtie_fy25_div_yi": qf(guangtie_fy25_div / D("1e8")),
        "union_party_custody_yi": qf(union_party_custody_26h1 / D("1e8")),
        "zengcheng_minority_div_yi": qf(zengcheng_minority_div_pay / D("1e8")),
        "buyback_cash_gap_wan": qf(buyback_cash_gap / D("1e4"), "0.01"),
    },
    "heavy_assets_and_goodwill": {
        "land_nocert_25ye_yi": qf(land_nocert_25ye / D("1e8")),
        "land_nocert_pct_25ye": qf(land_nocert_pct_25ye, "0.01"),
        "land_nocert_26h1_yi": qf(land_nocert_26h1 / D("1e8")),
        "land_nocert_pct_26h1": qf(land_nocert_pct_26h1, "0.01"),
        "bldg_nocert_25ye_yi": qf(bldg_nocert_25ye / D("1e8")),
        "bldg_nocert_pct_25ye": qf(bldg_nocert_pct_25ye, "0.01"),
        "bldg_nocert_26h1_yi": qf(bldg_nocert_26h1 / D("1e8")),
        "bldg_nocert_pct_26h1": qf(bldg_nocert_pct_26h1, "0.01"),
        "goodwill_yi": qf(goodwill_carrying / D("1e8")),
        "gw_24_headroom_yi": qf(gw_24_headroom / D("1e8")),
        "gw_24_headroom_pct": qf(gw_24_pct, "0.01"),
        "gw_25_headroom_yi": qf(gw_25_headroom / D("1e8")),
        "gw_25_headroom_pct": qf(gw_25_pct, "0.01"),
    },
    "ar_aging_21ye_26h1": ar_aging_out,
    "ar_portfolios_21ye_26h1": {
        k: {
            "p1_yi": qf(v["p1"] / D("1e8")),
            "p2_yi": qf(v["p2"] / D("1e8")),
            "p2_bad_pct": qf(v["p2_b"] / v["p2"] * 100, "0.01"),
            "p3_yi": qf(v["p3"] / D("1e8")),
            "p3_bad_pct": qf(v["p3_b"] / v["p3"] * 100, "0.01"),
        }
        for k, v in ar_portfolios.items()
    },
    "ar_debtor_dso_25": dso_out,
    "nansha_port_ar": {
        "bal_25ye_yi": qf(nansha_25ye / D("1e8")),
        "bad_rate_25ye_pct": qf(nansha_bad_25ye / nansha_25ye * 100, "0.01"),
        "bal_26h1_yi": qf(nansha_26h1 / D("1e8")),
        "bad_rate_26h1_pct": qf(nansha_bad_26h1 / nansha_26h1 * 100, "0.01"),
    },
    "other_receivables": {
        "breakdown_22_26h1": {
            k: {
                "eng_yi": qf(v["eng"] / D("1e8")),
                "tianhe_yi": qf(v["tianhe"] / D("1e8")),
                "other_yi": qf(v["other"] / D("1e8")),
                "gross_yi": qf(v["gross"] / D("1e8")),
                "bad_wan": qf(v["bad"] / D("1e4"), "0.01"),
            }
            for k, v in or_breakdown.items()
        },
        "tianhe_26h1_share_pct": qf(tianhe_26h1_share, "0.01"),
        "eng_ar_drop_26h1_yi": qf(eng_ar_drop_26h1 / D("1e8")),
        "eng_pay_drop_26h1_yi": qf((eng_other_pay_drop_26h1 + eng_ap_drop_26h1) / D("1e8")),
    },
    "rpt_net_exposure": rpt_net_out,
    "noncash_netting_and_fcfe": {
        "history": {
            k: {
                "lease_cash_wan": qf(v["lease_cash"] / D("1e4"), "0.01"),
                "lease_noncash_wan": qf(v["lease_noncash"] / D("1e4"), "0.01"),
                "div_noncash_wan": qf(v["div_noncash"] / D("1e4"), "0.01"),
                "total_noncash_yi": qf(v["total_noncash"] / D("1e8")),
            }
            for k, v in netting_history.items()
        },
        "fy24_true_fcfe_nodbl_yi": qf(fy24_true_fcfe_nodbl / D("1e8")),
        "fy24_true_fcfe_econ_yi": qf(fy24_true_fcfe_econ / D("1e8")),
        "fy25_true_fcfe_nodbl_yi": qf(fy25_true_fcfe_nodbl / D("1e8")),
        "fy25_true_fcfe_econ_yi": qf(fy25_true_fcfe_econ / D("1e8")),
        "ttm_true_fcfe_setup_yi": qf(ttm_true_fcfe_setup / D("1e8")),
        "ttm_true_fcfe_nodbl_yi": qf(ttm_true_fcfe_nodbl / D("1e8")),
        "ttm_true_fcfe_econ_yi": qf(ttm_true_fcfe_econ / D("1e8")),
        "ttm_nodbl_yield_h_pct": qf(ttm_true_fcfe_nodbl / MCAP_FULL_H * 100, "0.01"),
        "ttm_econ_yield_h_pct": qf(ttm_true_fcfe_econ / MCAP_FULL_H * 100, "0.01"),
        "ttm_nodbl_yield_mixed_pct": qf(ttm_true_fcfe_nodbl / MCAP_MIXED * 100, "0.01"),
        "ttm_econ_yield_mixed_pct": qf(ttm_true_fcfe_econ / MCAP_MIXED * 100, "0.01"),
    },
    "lease_negative_amortization": {
        "history": lease_out,
        "undisc_26h1_yi": qf(undisc_26h1 / D("1e8")),
        "cap_2004_wan": qf(cap_2004 / D("1e4"), "0.01"),
        "headroom_to_cap_wan": qf(headroom_to_cap / D("1e4"), "0.01"),
    },
    "investment_shells": {
        "scgc_cost_yi": qf(scgc_cost / D("1e8")),
        "scgc_fv_25_26h1_yi": qf(scgc_fv_25_26h1 / D("1e8")),
        "scgc_gain_yi": qf(scgc_gain_25 / D("1e8")),
        "scgc_after_tax_book_yi": qf(scgc_after_tax_book / D("1e8")),
        "scgc_implied_total_val_yi": qf(scgc_implied_total_val / D("1e8"), "0.01"),
        "scgc_dividends_wan": {k: qf(v / D("1e4"), "0.01") for k, v in scgc_dividends.items()},
        "cre_loss_yi": qf(cre_loss / D("1e8")),
        "tiecheng_book_yi": qf(tiecheng_26h1_book / D("1e8")),
        "tiecheng_rebuild_49pct_yi": qf(tiecheng_gz_east_rebuild / D("1e8")),
        "shentu_book_yi": qf(D("180619707") / D("1e8")),
        "shentu_lev_pct": qf(shentu_26h1_lev, "0.01"),
        "shentu_npm_26h1_pct": qf(shentu_26h1_npm, "0.01"),
        "zclh_intang_apprec_yi": qf(zclh_26h1_intang_apprec / D("1e8")),
        "shell_ex_tiecheng_book_yi": qf(shell_ex_tiecheng_book / D("1e8")),
        "shell_ex_tiecheng_realizable_low_yi": qf(shell_ex_tiecheng_low / D("1e8")),
        "shell_ex_tiecheng_realizable_high_yi": qf(shell_ex_tiecheng_high / D("1e8")),
    },
    "matrix_3a_credit_impairment": matrix_3a,
    "matrix_3b_bs_reanchor": matrix_3b,
}

with open(OUT_PATH, "w", encoding="utf-8") as fh:
    json.dump(result, fh, ensure_ascii=False, indent=2)

print(f"Checks passed: {checks['passed']}, failed: {checks['failed']}")
if checks["failed"] > 0:
    for f in checks["failures"]:
        print(" ", f)
    raise SystemExit(1)
print(f"Successfully wrote {OUT_PATH}")
