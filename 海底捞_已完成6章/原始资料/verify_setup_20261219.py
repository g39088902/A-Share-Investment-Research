#!/usr/bin/env python3
"""
海底捞（06862.HK）港股通视角立项阶段 28 位 Decimal 零残差复算脚本。
基准截面：2026-12-18 全日收盘（10.190 港元/股；SAFE 港元中间价 0.85591；美元中间价 6.7060）。
严格执行双股本隔离（法定 5,574,000,000 股 vs 除股份奖励信托 5,415,478,340 股）、
港股通开曼企业个人 20% 红利税、三层净现金分层（严禁将 L3 私募基金与非流动金融资产混充活钱）、
IFRS 16 租赁偿付后真实归母 FCFE 与治理/CCT 上限校验。
"""

import hashlib
import json
from decimal import Decimal, getcontext
from pathlib import Path
import pymupdf

getcontext().prec = 28

D = Decimal
YI = D("100000000")
WAN = D("10000")
K = D("1000")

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
# 0. 23 份官方 PDF 元数据与 SHA-256 校验（< 5 MiB）
# =====================================================================
PDF_LIST = [
    ("20240304_自愿公告_引入加盟特许经营模式业务更新.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0304/2024030401724_c.pdf"),
    ("20240621_执行董事及首席执行官变更公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0621/2024062101390_c.pdf"),
    ("20250424_2024年年度报告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0424/2025042400829_c.pdf"),
    ("20250825_2025年中期业绩及中期股息公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0825/2025082501077_c.pdf"),
    ("20250902_自愿公告_控股股东实物配发本公司股份.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0902/2025090201599_c.pdf"),
    ("20250922_2025年中期报告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0922/2025092200399_c.pdf"),
    ("20260113_执行董事及首席执行官变更公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0113/2026011300560_c.pdf"),
    ("20260114_到期赎回600百万美元2026票据公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0114/2026011400797_c.pdf"),
    ("20260324_2025年全年业绩公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0324/2026032400913_c.pdf"),
    ("20260324_2025年末期股息公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0324/2026032400953_c.pdf"),
    ("20260410_自愿公告_主席兼CEO拟增持股份.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0410/2026041000189_c.pdf"),
    ("20260424_2025年年度报告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0424/2026042401135_c.pdf"),
    ("20260522_自愿公告_主席兼CEO增持本公司股份.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0522/2026052201151_c.pdf"),
    ("20260825_2026年中期业绩及中期股息公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0825/2026082501120_c.pdf"),
    ("20260825_2026年中期股息公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0825/2026082501144_c.pdf"),
    ("20260909_自愿性公告_控股股东减持股份.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0909/2026090900517_c.pdf"),
    ("20260922_2026年中期报告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0922/2026092200357_c.pdf"),
    ("20261012_关连交易_向主席兼CEO提供财务资助.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1012/2026101200894_c.pdf"),
    ("20261026_重续持续关连交易公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1026/2026102601272_c.pdf"),
    ("20261102_自愿性公告_主席兼CEO悉数偿还贷款.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1102/2026110203380_c.pdf"),
    ("20261120_建议重续持续关连交易通函及EGM通告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1120/2026112000275_c.pdf"),
    ("20261203_2026年11月证券变动月报表.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1203/2026120301303_c.pdf"),
    ("20261210_2026年12月10日EGM投票表决结果公告.pdf", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1210/2026121001338_c.pdf"),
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
# 1. 市场、汇率与双股本隔离锚（2026-12-18）
# =====================================================================
close_hkd = D("10.190")
prev_close_hkd = D("10.020")
fx_hkd_cny = D("0.85591")  # SAFE 2026-12-18: 100 HKD = 85.591 CNY
fx_usd_cny = D("6.7060")   # SAFE 2026-12-18: 100 USD = 670.60 CNY
close_cny = (close_hkd * fx_hkd_cny).quantize(D("0.0001"))

high_52w_unadj = D("17.860")  # 2026-02-26
low_52w_unadj = D("8.925")    # 2026-10-13
drawdown_from_high_pct = ((close_hkd / high_52w_unadj - D("1")) * D("100")).quantize(D("0.01"))
rebound_from_low_pct = ((close_hkd / low_52w_unadj - D("1")) * D("100")).quantize(D("0.01"))

issued_shares = D("5574000000")
trust_shares = D("158521660")
ex_trust_shares = D("5415478340")
check("issued - trust == ex_trust", issued_shares - trust_shares, ex_trust_shares, D("0"))

mcap_full_hkd_yi = (issued_shares * close_hkd / YI).quantize(D("0.0001"))
mcap_full_cny_yi = (issued_shares * close_hkd * fx_hkd_cny / YI).quantize(D("0.0001"))
mcap_extrust_hkd_yi = (ex_trust_shares * close_hkd / YI).quantize(D("0.0001"))
mcap_extrust_cny_yi = (ex_trust_shares * close_hkd * fx_hkd_cny / YI).quantize(D("0.0001"))
trust_pct = (trust_shares / issued_shares * D("100")).quantize(D("0.01"))

# =====================================================================
# 2. 损益表（单位：人民币千元）、收入拆解、核心经营利润对账与 TTM 桥接
# =====================================================================
rev_seg = {
    "FY23": {"hdl_rest": D("39266603"), "delivery": D("1041475"), "other_rest": D("346176"), "condiment": D("788651"), "franchise": D("0"), "others": D("10443"), "total": D("41453348")},
    "FY24": {"hdl_rest": D("40397616"), "delivery": D("1253869"), "other_rest": D("483335"), "condiment": D("575140"), "franchise": D("16706"), "others": D("28021"), "total": D("42754687")},
    "FY25": {"hdl_rest": D("37543043"), "delivery": D("2657550"), "other_rest": D("1520586"), "condiment": D("1155098"), "franchise": D("270420"), "others": D("78658"), "total": D("43225355")},
    "25H1": {"hdl_rest": D("18580166"), "delivery": D("927620"), "other_rest": D("596548"), "condiment": D("463724"), "franchise": D("90849"), "others": D("44387"), "total": D("20703294")},
    "26H1": {"hdl_rest": D("17836692"), "delivery": D("2051445"), "other_rest": D("1271364"), "condiment": D("902201"), "franchise": D("254278"), "others": D("20926"), "total": D("22336906")},
}
for per, d in rev_seg.items():
    s = d["hdl_rest"] + d["delivery"] + d["other_rest"] + d["condiment"] + d["franchise"] + d["others"]
    check(f"{per} 收入六项加总 == 总收入", s, d["total"], D("0"))

# 校验与附注合并“餐厅经营”口径一致
check("25H1 hdl_rest + other_rest == 附注餐厅经营", rev_seg["25H1"]["hdl_rest"] + rev_seg["25H1"]["other_rest"], D("19176714"), D("0"))
check("26H1 hdl_rest + other_rest == 附注餐厅经营", rev_seg["26H1"]["hdl_rest"] + rev_seg["26H1"]["other_rest"], D("19108056"), D("0"))
check("FY24 hdl_rest + other_rest == 附注餐厅经营", rev_seg["FY24"]["hdl_rest"] + rev_seg["FY24"]["other_rest"], D("40880951"), D("0"))
check("FY25 hdl_rest + other_rest == 附注餐厅经营", rev_seg["FY25"]["hdl_rest"] + rev_seg["FY25"]["other_rest"], D("39063629"), D("0"))

pl = {
    "FY23": {
        "rev": D("41453348"), "other_inc": D("940781"), "raw_mat": D("-16946214"),
        "staff": D("-13039844"), "rent": D("-361903"), "util": D("-1374307"),
        "da": D("-2945399"), "travel": D("-204302"), "other_exp": D("-1611015"),
        "assoc": D("53372"), "jv": D("-7509"), "other_gl": D("227494"),
        "fin_cost": D("-351430"), "ebt": D("5833072"), "tax": D("-1337673"),
        "np": D("4495399"), "np_owner": D("4499080"), "nci": D("-3681"),
    },
    "FY24": {
        "rev": D("42754687"), "other_inc": D("635651"), "raw_mat": D("-16211077"),
        "staff": D("-14113263"), "rent": D("-425543"), "util": D("-1465696"),
        "da": D("-2558496"), "travel": D("-257408"), "other_exp": D("-1864070"),
        "assoc": D("56897"), "jv": D("-5122"), "other_gl": D("352173"),
        "fin_cost": D("-274678"), "ebt": D("6624055"), "tax": D("-1923777"),
        "np": D("4700278"), "np_owner": D("4708084"), "nci": D("-7806"),
    },
    "FY25": {
        "rev": D("43225355"), "other_inc": D("580505"), "raw_mat": D("-17526186"),
        "staff": D("-14072970"), "rent": D("-428606"), "util": D("-1475499"),
        "da": D("-2182061"), "travel": D("-289372"), "other_exp": D("-2270102"),
        "assoc": D("49348"), "jv": D("0"), "other_gl": D("439488"),
        "fin_cost": D("-238205"), "ebt": D("5811695"), "tax": D("-1769810"),
        "np": D("4041885"), "np_owner": D("4049824"), "nci": D("-7939"),
    },
    "25H1": {
        "rev": D("20703294"), "other_inc": D("290252"), "raw_mat": D("-8243496"),
        "staff": D("-6988012"), "rent": D("-216201"), "util": D("-700581"),
        "da": D("-1155936"), "travel": D("-109649"), "other_exp": D("-1086880"),
        "assoc": D("19217"), "jv": D("0"), "other_gl": D("234979"),
        "fin_cost": D("-120034"), "ebt": D("2626953"), "tax": D("-872377"),
        "np": D("1754576"), "np_owner": D("1758525"), "nci": D("-3949"),
    },
    "26H1": {
        "rev": D("22336906"), "other_inc": D("259794"), "raw_mat": D("-9289237"),
        "staff": D("-7093266"), "rent": D("-224831"), "util": D("-728516"),
        "da": D("-907929"), "travel": D("-126228"), "other_exp": D("-1510063"),
        "assoc": D("20435"), "jv": D("0"), "other_gl": D("-96506"),
        "fin_cost": D("-83472"), "ebt": D("2557087"), "tax": D("-793108"),
        "np": D("1763979"), "np_owner": D("1766871"), "nci": D("-2892"),
    },
}

for per, d in pl.items():
    ebt_calc = (
        d["rev"] + d["other_inc"] + d["raw_mat"] + d["staff"] + d["rent"]
        + d["util"] + d["da"] + d["travel"] + d["other_exp"]
        + d["assoc"] + d["jv"] + d["other_gl"] + d["fin_cost"]
    )
    check(f"{per} 损益表 EBT 勾稽", ebt_calc, d["ebt"], D("0"))
    check(f"{per} 损益表 NP 勾稽", d["ebt"] + d["tax"], d["np"], D("0"))
    check(f"{per} 归母+少数股东 == NP", d["np_owner"] + d["nci"], d["np"], D("0"))

# 官方核心经营利润对账（Non-IFRS）
core_op_recon = {
    "FY24": {"np": D("4700278"), "deduct": D("382926") + D("56897") + D("-5122") + D("99158") + D("-63708") + D("194297") + D("0") + D("4405") + D("-274678") + D("-1923777"), "official": D("6229880")},
    "FY25": {"np": D("4041885"), "deduct": D("270683") + D("49348") + D("0") + D("347007") + D("11600") + D("92301") + D("-124272") + D("0") + D("-238205") + D("-1769810"), "official": D("5403233")},
    "25H1": {"np": D("1754576"), "deduct": D("140381") + D("19217") + D("0") + D("184134") + D("48505") + D("110737") + D("-164091") + D("-120034") + D("-872377"), "official": D("2408104")},
    "26H1": {"np": D("1763979"), "deduct": D("105172") + D("20435") + D("43168") + D("18317") + D("28416") + D("-88439") + D("-83472") + D("-793108"), "official": D("2513490")},
}
for per, c in core_op_recon.items():
    check(f"{per} 核心经营利润官方对账", c["np"] - c["deduct"], c["official"], D("0"))

# TTM (FY25 - 25H1 + 26H1)
ttm_pl = {k: pl["FY25"][k] - pl["25H1"][k] + pl["26H1"][k] for k in pl["FY25"]}
ttm_core_op = core_op_recon["FY25"]["official"] - core_op_recon["25H1"]["official"] + core_op_recon["26H1"]["official"]
ttm_rev_seg = {k: rev_seg["FY25"][k] - rev_seg["25H1"][k] + rev_seg["26H1"][k] for k in rev_seg["FY25"]}

# 26H1 盈利质量与“折旧到期托底”分解
raw_pct_25h1 = (-pl["25H1"]["raw_mat"] / pl["25H1"]["rev"] * D("100"))
raw_pct_26h1 = (-pl["26H1"]["raw_mat"] / pl["26H1"]["rev"] * D("100"))
staff_pct_25h1 = (-pl["25H1"]["staff"] / pl["25H1"]["rev"] * D("100"))
staff_pct_26h1 = (-pl["26H1"]["staff"] / pl["26H1"]["rev"] * D("100"))
other_pct_25h1 = (-pl["25H1"]["other_exp"] / pl["25H1"]["rev"] * D("100"))
other_pct_26h1 = (-pl["26H1"]["other_exp"] / pl["26H1"]["rev"] * D("100"))
da_pct_25h1 = (-pl["25H1"]["da"] / pl["25H1"]["rev"] * D("100"))
da_pct_26h1 = (-pl["26H1"]["da"] / pl["26H1"]["rev"] * D("100"))

da_saving_26h1_k = (-pl["25H1"]["da"]) - (-pl["26H1"]["da"])  # positive saving
ppe_depr_25h1_k = D("784924")
ppe_depr_26h1_k = D("534726")
ppe_depr_yoy_pct = ((ppe_depr_26h1_k / ppe_depr_25h1_k - D("1")) * D("100")).quantize(D("0.01"))
core_op_yoy_26h1_k = core_op_recon["26H1"]["official"] - core_op_recon["25H1"]["official"]
core_op_ex_da_saving_delta_k = core_op_yoy_26h1_k - da_saving_26h1_k  # negative => Core OP ex D&A drop actually declined!
check_true("26H1 D&A saving > Core OP YoY gain", da_saving_26h1_k > core_op_yoy_26h1_k,
           f"da_saving={da_saving_26h1_k} > core_op_yoy={core_op_yoy_26h1_k}")

# 26H1 EBITDA (approx CoreOP + D&A)
ebitda_fy24_k = core_op_recon["FY24"]["official"] + (-pl["FY24"]["da"])
ebitda_fy25_k = core_op_recon["FY25"]["official"] + (-pl["FY25"]["da"])
ebitda_ttm_k = ttm_core_op + (-ttm_pl["da"])

# 净利率与核心经营利润率
def pct_str(num, den):
    return str((num / den * D("100")).quantize(D("0.01")))

# =====================================================================
# 3. 资产负债表分层现金池、债务、租赁负债与三层净现金（单位：人民币千元）
# =====================================================================
bs = {
    "24YE": {
        "cash_and_bank": D("7474820"),
        "td_over_3m": D("1067940"),
        "cce": D("6406880"),
        "restr_cur": D("371676"),
        "restr_ncur": D("2172"),
        "ofa_cur": D("964975"),
        "ofa_ncur": D("1981265"),
        "fvtpl_cur": D("1139998"),
        "fvtpl_ncur": D("17227"),
        "fvtoci": D("323929"),
        "bank_borrow": D("97549"),
        "bonds_cur": D("45308"),
        "bonds_ncur": D("2027867"),
        "lease_cur": D("888821"),
        "lease_ncur": D("3108701"),
        "fvtpl_liab": D("0"),
        "equity_owner": D("10433794"),
        "equity_total": D("10417496"),
    },
    "25YE": {
        "cash_and_bank": D("6602348"),
        "td_over_3m": D("2651428"),
        "cce": D("3950920"),
        "restr_cur": D("110996"),
        "restr_ncur": D("2125"),
        "ofa_cur": D("1397641"),
        "ofa_ncur": D("2142022"),
        "fvtpl_cur": D("1228803"),
        "fvtpl_ncur": D("57451"),
        "fvtoci": D("182671"),
        "bank_borrow": D("399183"),
        "bonds_cur": D("2028881"),
        "bonds_ncur": D("0"),
        "lease_cur": D("856802"),
        "lease_ncur": D("2649704"),
        "fvtpl_liab": D("121152"),
        "equity_owner": D("10013932"),
        "equity_total": D("10005135"),
    },
    "26H1": {
        "cash_and_bank": D("5928694"),
        "td_over_3m": D("984736"),
        "cce": D("4943958"),
        "restr_cur": D("144753"),
        "restr_ncur": D("2044"),
        "ofa_cur": D("316614"),
        "ofa_ncur": D("2719581"),
        "ofa_cd": D("1538269"),
        "ofa_notes": D("722047"),
        "ofa_struct": D("503442"),
        "ofa_debt": D("272437"),
        "fvtpl_cur": D("1493412"),
        "fvtpl_ncur": D("411711"),
        "fvtpl_priv_l3": D("1258007"),
        "fvtpl_priv_l2": D("355005"),
        "fvtpl_bank_fp": D("272499"),
        "fvtpl_unquoted": D("12917"),
        "fvtpl_quoted": D("6695"),
        "fvtoci": D("126638"),
        "bank_borrow": D("2561779"),
        "bonds_cur": D("0"),
        "bonds_ncur": D("0"),
        "lease_cur": D("898994"),
        "lease_ncur": D("2447700"),
        "fvtpl_liab": D("98004"),
        "equity_owner": D("9765180"),
        "equity_total": D("9773262"),
    },
}

# 断言附注勾稽
for per in ["24YE", "25YE", "26H1"]:
    check(f"{per} CCE + >3M 定存 == 银行结余及现金", bs[per]["cce"] + bs[per]["td_over_3m"], bs[per]["cash_and_bank"], D("0"))

b26 = bs["26H1"]
check("26H1 其他金融资产明细 == 流动+非流动", b26["ofa_cd"] + b26["ofa_notes"] + b26["ofa_struct"] + b26["ofa_debt"], b26["ofa_cur"] + b26["ofa_ncur"], D("0"))
check("26H1 FVTPL 明细 == 流动+非流动", b26["fvtpl_priv_l3"] + b26["fvtpl_priv_l2"] + b26["fvtpl_bank_fp"] + b26["fvtpl_unquoted"] + b26["fvtpl_quoted"], b26["fvtpl_cur"] + b26["fvtpl_ncur"], D("0"))
check("26H1 金融与现金池总额 == 108.70 亿", b26["cash_and_bank"] + b26["ofa_cur"] + b26["ofa_ncur"] + b26["fvtpl_cur"] + b26["fvtpl_ncur"], D("10870012"), D("0"))

# 26H1 期后宣派中期股息（尚未在 26H1 资产负债表计提负债）
interim_div_26h1_hkd_k = D("2041635")
interim_div_26h1_cny_k = (interim_div_26h1_hkd_k * fx_hkd_cny).quantize(D("1"))

# 三层净现金（严格不含 12.58 亿 L3 私募基金与 0.13 亿无报价股权）
lease_total_26h1_k = b26["lease_cur"] + b26["lease_ncur"]
tier_a_pure_net_cash_26h1_k = b26["cash_and_bank"] - b26["bank_borrow"]  # 纯无受限银行结余 - 银行借款（不含长期债券，因债券已于 26-01 清零）
tier_b_bank_net_cash_ex_div_k = (b26["cash_and_bank"] + b26["ofa_cur"] + b26["ofa_ncur"] + b26["fvtpl_bank_fp"]) - b26["bank_borrow"] - interim_div_26h1_cny_k
tier_c_net_cash_incl_lease_fwd_k = tier_b_bank_net_cash_ex_div_k - lease_total_26h1_k - b26["fvtpl_liab"]
# 极端即时流动口（仅计 CCE + >3M 定存 + 流动其他金融资产，扣银行借款 + 期后中期股息）
tier_a_current_ex_div_k = (b26["cash_and_bank"] + b26["ofa_cur"]) - b26["bank_borrow"] - interim_div_26h1_cny_k

# 对比 24YE、25YE 的 Tier A 纯现金净额（扣银行借款+长期债券）
tier_a_24ye_k = bs["24YE"]["cash_and_bank"] - bs["24YE"]["bank_borrow"] - bs["24YE"]["bonds_cur"] - bs["24YE"]["bonds_ncur"]
tier_a_25ye_k = bs["25YE"]["cash_and_bank"] - bs["25YE"]["bank_borrow"] - bs["25YE"]["bonds_cur"] - bs["25YE"]["bonds_ncur"]

# =====================================================================
# 4. 现金流闭环、True FCFE 与 ~95% 派息覆盖检验（单位：人民币千元）
# =====================================================================
cf = {
    "FY23": {"ocf": D("9000350"), "ppe": D("452410"), "intang": D("8168"), "rou_pay": D("170154"), "lease_repay": D("880634"), "int_paid": D("87793"), "int_rec": D("205605") + D("11681"), "div_paid": D("553798")},
    "FY24": {"ocf": D("7634465"), "ppe": D("1299048"), "intang": D("10131"), "rou_pay": D("0"), "lease_repay": D("891815"), "int_paid": D("55331"), "int_rec": D("237598") + D("74594"), "div_paid": D("6071486")},
    "FY25": {"ocf": D("5664189"), "ppe": D("1672555"), "intang": D("14282"), "rou_pay": D("61538"), "lease_repay": D("1023766"), "int_paid": D("50097"), "int_rec": D("151272") + D("40529"), "div_paid": D("4133303")},
    "25H1": {"ocf": D("2626232"), "ppe": D("726367"), "intang": D("6001"), "rou_pay": D("68748"), "lease_repay": D("500807"), "int_paid": D("26511"), "int_rec": D("62737") + D("5559"), "div_paid": D("2530324")},
    "26H1": {"ocf": D("2281078"), "ppe": D("777565"), "intang": D("11227"), "rou_pay": D("5271"), "lease_repay": D("433944"), "int_paid": D("5953"), "int_rec": D("47369") + D("53795"), "div_paid": D("1804354")},
}
cf["TTM"] = {k: cf["FY25"][k] - cf["25H1"][k] + cf["26H1"][k] for k in cf["FY25"]}

fcfe_summary = {}
for per, c in cf.items():
    capex = c["ppe"] + c["intang"] + c["rou_pay"]
    fcfe_strict = c["ocf"] - capex - c["lease_repay"] - c["int_paid"]
    fcfe_with_int = fcfe_strict + c["int_rec"]
    fcfe_summary[per] = {
        "ocf_yi": str((c["ocf"] * K / YI).quantize(D("0.01"))),
        "capex_yi": str((capex * K / YI).quantize(D("0.01"))),
        "lease_repay_yi": str((c["lease_repay"] * K / YI).quantize(D("0.01"))),
        "int_paid_yi": str((c["int_paid"] * K / YI).quantize(D("0.01"))),
        "int_rec_yi": str((c["int_rec"] * K / YI).quantize(D("0.01"))),
        "true_fcfe_strict_yi": str((fcfe_strict * K / YI).quantize(D("0.01"))),
        "true_fcfe_with_int_yi": str((fcfe_with_int * K / YI).quantize(D("0.01"))),
        "div_paid_yi": str((c["div_paid"] * K / YI).quantize(D("0.01"))),
    }

# 归属年度宣派股息验证（除信托有效股本 5,415,478,340 股）
dps_fy24_mid_hkd = D("0.391")
dps_fy24_fin_hkd = D("0.507")
dps_fy25_mid_hkd = D("0.338")
dps_fy25_fin_hkd = D("0.384")
dps_26h1_mid_hkd = D("0.377")

ex_trust_24_shares = D("5415000000")  # 2024年末至2025中期信托持 159,000,000 股
check("FY24 末期股息 == 2,745,405 千港元 (5,415M股)", (ex_trust_24_shares * dps_fy24_fin_hkd / K).quantize(D("1")), D("2745405"), D("1"))
check("FY25 中期股息 == 1,830,270 千港元 (5,415M股)", (ex_trust_24_shares * dps_fy25_mid_hkd / K).quantize(D("1")), D("1830270"), D("1"))
check("FY25 末期股息 == 2,079,544 千港元 (5,415.48M股)", (ex_trust_shares * dps_fy25_fin_hkd / K).quantize(D("1")), D("2079544"), D("1"))
check("26H1 中期股息 == 2,041,635 千港元 (5,415.48M股)", (ex_trust_shares * dps_26h1_mid_hkd / K).quantize(D("1")), D("2041635"), D("1"))

# 归属年度宣派股息人民币总额（已核宣派公告日汇率折算数 + 26H1 按 12-18 中间价估）
div_decl_fy24_cny_k = D("1934312") + D("2525361")  # 24H1 + 24FY末期 (附注9) = 4,459,673K RMB
div_decl_fy25_cny_k = D("1666754") + D("1815816")  # 25H1 + 25FY末期 (26IR附注9) = 3,482,570K RMB
div_decl_26h1_cny_k = interim_div_26h1_cny_k       # 26H1 中期按 12-18 汇率折 1,747,456K RMB
div_decl_ttm_cny_k = D("1815816") + interim_div_26h1_cny_k  # 25FY末期 + 26H1中期 = 3,563,272K RMB

# 按 2026-12-18 汇率现值口径计算 TTM 宣派港元总值折人民币
dps_ttm_hkd = dps_fy25_fin_hkd + dps_26h1_mid_hkd
dps_fy25_hkd = dps_fy25_mid_hkd + dps_fy25_fin_hkd
div_ttm_hkd_k = D("2079544") + D("2041635")
div_ttm_at_spot_cny_k = (div_ttm_hkd_k * fx_hkd_cny).quantize(D("1"))

payout_fy24_pct = (div_decl_fy24_cny_k / pl["FY24"]["np_owner"] * D("100")).quantize(D("0.01"))
payout_fy25_pct = (div_decl_fy25_cny_k / pl["FY25"]["np_owner"] * D("100")).quantize(D("0.01"))
payout_26h1_pct = (div_decl_26h1_cny_k / pl["26H1"]["np_owner"] * D("100")).quantize(D("0.01"))
payout_ttm_pct = (div_decl_ttm_cny_k / ttm_pl["np_owner"] * D("100")).quantize(D("0.01"))

div_yield_ttm_gross = (dps_ttm_hkd / close_hkd * D("100")).quantize(D("0.01"))
div_yield_ttm_net20 = (dps_ttm_hkd * D("0.80") / close_hkd * D("100")).quantize(D("0.01"))
div_yield_fy25_gross = (dps_fy25_hkd / close_hkd * D("100")).quantize(D("0.01"))
div_yield_fy25_net20 = (dps_fy25_hkd * D("0.80") / close_hkd * D("100")).quantize(D("0.01"))

check("TTM 税前股息率 == 7.47%", div_yield_ttm_gross, D("7.47"), D("0.01"))
check("TTM 港股通20%税后股息率 == 5.97%", div_yield_ttm_net20, D("5.97"), D("0.01"))

# =====================================================================
# 5. 治理股权变迁与 2027-2029 CCT 上限断言
# =====================================================================
# 2025-09-02 NP United 实物分派
np_zy = D("933024083")
np_sp = D("289648675")
np_syh = D("289648675")
np_lhy = D("289648675")
check("NP United 分派总数 == 1,801,970,108", np_zy + np_sp + np_syh + np_lhy, D("1801970108"), D("0"))

post_dist_zy = D("2081763204")
post_dist_sp = D("700610689")
post_dist_syh = D("459280689")
post_dist_lhy = D("582503689")
post_dist_other = D("1749841729")
check("实物分派后总股本闭合", post_dist_zy + post_dist_sp + post_dist_syh + post_dist_lhy + post_dist_other, issued_shares, D("0"))

# 2026-05-22 张勇增持 & 2026-09-08 舒萍大宗减持
zy_buy_shares = D("11350000")
zy_buy_price = D("13.39")
zy_buy_hkd_yi = (zy_buy_shares * zy_buy_price / YI).quantize(D("0.0001"))
zy_post_buy = D("2093773681")
check("张勇增持前 + 增持 == 增持后", D("2082423681") + zy_buy_shares, zy_post_buy, D("0"))

sp_sell_shares = D("259000000")
sp_sell_price = D("10.62")
sp_sell_hkd_yi = (sp_sell_shares * sp_sell_price / YI).quantize(D("0.0001"))
ctrl_post_sell = zy_post_buy + post_dist_sp - sp_sell_shares
check("舒萍减持后控股集团 == 2,535,384,370", ctrl_post_sell, D("2535384370"), D("0"))
ctrl_post_sell_pct = (ctrl_post_sell / issued_shares * D("100")).quantize(D("0.01"))
check("控股集团减持后占比 == 45.49%", ctrl_post_sell_pct, D("45.49"), D("0.01"))
sell_to_buy_ratio = (sp_sell_hkd_yi / zy_buy_hkd_yi).quantize(D("0.01"))

# 2024-2026H1 历史 CCT 及 2027-2029 上限（千元）
cct = {
    "yihai": {"FY24": D("1840879"), "FY25": D("1684373"), "26H1": D("925602"), "cap27": D("2340000"), "cap28": D("2820000"), "cap29": D("3450000")},
    "shuhai_log": {"FY24": D("590391"), "FY25": D("653732"), "26H1": D("352255"), "cap27": D("900000"), "cap28": D("1060000"), "cap29": D("1300000")},
    "shuhai_food": {"FY24": D("1402585"), "FY25": D("1495078"), "26H1": D("945945"), "cap27": D("2040000"), "cap28": D("2650000"), "cap29": D("3250000")},
    "shuyun": {"FY24": D("264063"), "FY25": D("209705"), "26H1": D("113775"), "cap27": D("1570000"), "cap28": D("2410000"), "cap29": D("3580000")},
}
cct_tot = {k: sum(cct[x][k] for x in cct) for k in ["FY24", "FY25", "26H1", "cap27", "cap28", "cap29"]}
check("2027 三大 CCT 上限合计 == 68.50 亿", cct_tot["cap27"], D("6850000"), D("0"))
check("2028 三大 CCT 上限合计 == 89.40 亿", cct_tot["cap28"], D("8940000"), D("0"))
check("2029 三大 CCT 上限合计 == 115.80 亿", cct_tot["cap29"], D("11580000"), D("0"))

# 蜀海合计校验
check("FY25 蜀海合计 == 2,148,810 千元", cct["shuhai_log"]["FY25"] + cct["shuhai_food"]["FY25"], D("2148810"), D("0"))
check("2027 蜀海合计上限 == 29.40 亿", cct["shuhai_log"]["cap27"] + cct["shuhai_food"]["cap27"], D("2940000"), D("0"))
check("2029 蜀海合计上限 == 45.50 亿", cct["shuhai_log"]["cap29"] + cct["shuhai_food"]["cap29"], D("4550000"), D("0"))

# =====================================================================
# 6. 估值基准与两组条件反推矩阵（不设目标价、不赋概率）
# =====================================================================
eq_26h1_k = b26["equity_owner"]
bvps_full_cny = (eq_26h1_k * K / issued_shares).quantize(D("0.0001"))
bvps_extrust_cny = (eq_26h1_k * K / ex_trust_shares).quantize(D("0.0001"))
pb_full = (close_cny / bvps_full_cny).quantize(D("0.0001"))
pb_extrust = (close_cny / bvps_extrust_cny).quantize(D("0.0001"))

# 估值倍数（双口径）
np_ttm_cny_yi = ttm_pl["np_owner"] * K / YI
np_fy25_cny_yi = pl["FY25"]["np_owner"] * K / YI
pe_ttm_full = (mcap_full_cny_yi / np_ttm_cny_yi).quantize(D("0.01"))
pe_ttm_extrust = (mcap_extrust_cny_yi / np_ttm_cny_yi).quantize(D("0.01"))
pe_fy25_full = (mcap_full_cny_yi / np_fy25_cny_yi).quantize(D("0.01"))
pe_fy25_extrust = (mcap_extrust_cny_yi / np_fy25_cny_yi).quantize(D("0.01"))

# Ex-Cash PE 与 EV/CoreOP（扣除 Tier B 银行类净现金，已扣期后中期股息）
tier_b_yi = tier_b_bank_net_cash_ex_div_k * K / YI
tier_a_yi = tier_a_pure_net_cash_26h1_k * K / YI
ev_ex_tier_b_full_yi = mcap_full_cny_yi - tier_b_yi
ev_ex_tier_b_extrust_yi = mcap_extrust_cny_yi - tier_b_yi
pe_ex_tier_b_full = (ev_ex_tier_b_full_yi / np_ttm_cny_yi).quantize(D("0.01"))
pe_ex_tier_b_extrust = (ev_ex_tier_b_extrust_yi / np_ttm_cny_yi).quantize(D("0.01"))
ev_to_core_op_ttm = (ev_ex_tier_b_extrust_yi / (ttm_core_op * K / YI)).quantize(D("0.01"))
# 含租赁负债 EV/EBITDA（除信托）
ev_incl_lease_extrust_yi = ev_ex_tier_b_extrust_yi + (lease_total_26h1_k * K / YI)
ev_to_ebitda_ttm = (ev_incl_lease_extrust_yi / (ebitda_ttm_k * K / YI)).quantize(D("0.01"))

# 矩阵 A：10.190 港元现价隐含常态盈利反推（常态营收 × 归母净利率）
matrix_a = []
for rev_yi_s in ["400", "440", "480", "520"]:
    row = {"rev_yi": rev_yi_s, "cells": {}}
    for nm_s in ["0.065", "0.080", "0.095", "0.110"]:
        np_yi = D(rev_yi_s) * D(nm_s)
        pe_f = (mcap_full_cny_yi / np_yi).quantize(D("0.01"))
        pe_e = (mcap_extrust_cny_yi / np_yi).quantize(D("0.01"))
        pe_ex_e = (ev_ex_tier_b_extrust_yi / np_yi).quantize(D("0.01"))
        row["cells"][f"nm_{str((D(nm_s)*100).quantize(D('0.1')))}pct"] = {
            "np_yi": str(np_yi.quantize(D("0.01"))),
            "pe_full": str(pe_f),
            "pe_extrust": str(pe_e),
            "ex_cash_pe_extrust": str(pe_ex_e),
        }
    matrix_a.append(row)

# 矩阵 B：TTM 级高派息（按 2026-12-18 汇率折算 41.21 亿港元 = 35.27 亿元）自给覆盖压力矩阵
# 统一扣减年度租赁偿付及借款利息锚 9.50 亿元（对照 TTM 租赁偿付 9.57 亿 + 利息 0.30 亿 ≈ 9.86 亿，取中性整数 9.50 亿）
lease_and_int_anchor_yi = D("9.50")
div_target_yi = (div_ttm_at_spot_cny_k * K / YI).quantize(D("0.01"))
matrix_b = []
for ocf_s in ["45", "55", "65", "75"]:
    row = {"ocf_yi": ocf_s, "cells": {}}
    for capex_s in ["12", "18", "25", "32"]:
        fcfe_yi = D(ocf_s) - D(capex_s) - lease_and_int_anchor_yi
        cov = (fcfe_yi / div_target_yi).quantize(D("0.01"))
        surplus = (fcfe_yi - div_target_yi).quantize(D("0.01"))
        row["cells"][f"capex_{capex_s}"] = {
            "fcfe_yi": str(fcfe_yi.quantize(D("0.01"))),
            "div_coverage": str(cov),
            "surplus_yi": str(surplus),
        }
    matrix_b.append(row)

# 输出 JSON
out = {
    "meta": {
        "company": "海底捞国际控股有限公司",
        "code": "06862.HK",
        "perspective": "港股通（开曼注册非中资居民企业，内地个人红利税 20%）",
        "setup_date": "2026-12-19",
        "market_date": "2026-12-18",
        "precision": "Decimal(28)",
        "disclaimer": "仅供基本面、财务与治理研究参考，不构成任何投资建议，不设目标价、不分配主观概率。",
    },
    "market_and_share_anchor": {
        "close_hkd": str(close_hkd),
        "prev_close_hkd": str(prev_close_hkd),
        "fx_hkd_cny": str(fx_hkd_cny),
        "fx_usd_cny": str(fx_usd_cny),
        "close_cny": str(close_cny),
        "high_52w_unadj_hkd": str(high_52w_unadj),
        "high_52w_date": "2026-02-26",
        "low_52w_unadj_hkd": str(low_52w_unadj),
        "low_52w_date": "2026-10-13",
        "drawdown_from_high_pct": str(drawdown_from_high_pct),
        "rebound_from_low_pct": str(rebound_from_low_pct),
        "issued_shares": str(int(issued_shares)),
        "trust_shares": str(int(trust_shares)),
        "trust_pct": str(trust_pct),
        "ex_trust_shares": str(int(ex_trust_shares)),
        "mcap_full_hkd_yi": str(mcap_full_hkd_yi),
        "mcap_full_cny_yi": str(mcap_full_cny_yi),
        "mcap_extrust_hkd_yi": str(mcap_extrust_hkd_yi),
        "mcap_extrust_cny_yi": str(mcap_extrust_cny_yi),
        "min_public_float_pct": "15.00",
    },
    "income_statement_and_quality": {
        "periods_yi": {
            per: {
                "rev_yi": str((d["rev"] * K / YI).quantize(D("0.0001"))),
                "hdl_rest_yi": str((rev_seg[per]["hdl_rest"] * K / YI).quantize(D("0.0001"))) if per in rev_seg else str((ttm_rev_seg["hdl_rest"] * K / YI).quantize(D("0.0001"))),
                "delivery_yi": str((rev_seg[per]["delivery"] * K / YI).quantize(D("0.0001"))) if per in rev_seg else str((ttm_rev_seg["delivery"] * K / YI).quantize(D("0.0001"))),
                "other_rest_yi": str((rev_seg[per]["other_rest"] * K / YI).quantize(D("0.0001"))) if per in rev_seg else str((ttm_rev_seg["other_rest"] * K / YI).quantize(D("0.0001"))),
                "condiment_yi": str((rev_seg[per]["condiment"] * K / YI).quantize(D("0.0001"))) if per in rev_seg else str((ttm_rev_seg["condiment"] * K / YI).quantize(D("0.0001"))),
                "franchise_yi": str((rev_seg[per]["franchise"] * K / YI).quantize(D("0.0001"))) if per in rev_seg else str((ttm_rev_seg["franchise"] * K / YI).quantize(D("0.0001"))),
                "raw_mat_pct": pct_str(-d["raw_mat"], d["rev"]),
                "staff_pct": pct_str(-d["staff"], d["rev"]),
                "rent_pct": pct_str(-d["rent"], d["rev"]),
                "util_pct": pct_str(-d["util"], d["rev"]),
                "da_yi": str((-d["da"] * K / YI).quantize(D("0.0001"))),
                "da_pct": pct_str(-d["da"], d["rev"]),
                "other_exp_pct": pct_str(-d["other_exp"], d["rev"]),
                "core_op_yi": str((core_op_recon[per]["official"] * K / YI).quantize(D("0.0001"))) if per in core_op_recon else (str((ttm_core_op * K / YI).quantize(D("0.0001"))) if per == "TTM" else None),
                "core_op_margin_pct": pct_str(core_op_recon[per]["official"], d["rev"]) if per in core_op_recon else (pct_str(ttm_core_op, d["rev"]) if per == "TTM" else None),
                "np_owner_yi": str((d["np_owner"] * K / YI).quantize(D("0.0001"))),
                "net_margin_pct": pct_str(d["np_owner"], d["rev"]),
            }
            for per, d in list(pl.items()) + [("TTM", ttm_pl)]
        },
        "h1_26_da_bridge": {
            "raw_mat_pct_delta_pct": str((raw_pct_26h1 - raw_pct_25h1).quantize(D("0.01"))),
            "staff_pct_delta_pct": str((staff_pct_26h1 - staff_pct_25h1).quantize(D("0.01"))),
            "other_exp_pct_delta_pct": str((other_pct_26h1 - other_pct_25h1).quantize(D("0.01"))),
            "da_pct_delta_pct": str((da_pct_26h1 - da_pct_25h1).quantize(D("0.01"))),
            "da_saving_26h1_yi": str((da_saving_26h1_k * K / YI).quantize(D("0.0001"))),
            "ppe_depr_yoy_pct": str(ppe_depr_yoy_pct),
            "core_op_yoy_26h1_yi": str((core_op_yoy_26h1_k * K / YI).quantize(D("0.0001"))),
            "core_op_ex_da_saving_delta_yi": str((core_op_ex_da_saving_delta_k * K / YI).quantize(D("0.0001"))),
            "rev_yoy_26h1_pct": str(((pl["26H1"]["rev"] / pl["25H1"]["rev"] - D("1")) * D("100")).quantize(D("0.01"))),
            "hdl_rest_yoy_26h1_pct": str(((rev_seg["26H1"]["hdl_rest"] / rev_seg["25H1"]["hdl_rest"] - D("1")) * D("100")).quantize(D("0.01"))),
            "delivery_yoy_26h1_pct": str(((rev_seg["26H1"]["delivery"] / rev_seg["25H1"]["delivery"] - D("1")) * D("100")).quantize(D("0.01"))),
            "other_rest_yoy_26h1_pct": str(((rev_seg["26H1"]["other_rest"] / rev_seg["25H1"]["other_rest"] - D("1")) * D("100")).quantize(D("0.01"))),
            "other_exp_yoy_26h1_pct": str((((-pl["26H1"]["other_exp"]) / (-pl["25H1"]["other_exp"]) - D("1")) * D("100")).quantize(D("0.01"))),
            "da_yoy_26h1_pct": str((((-pl["26H1"]["da"]) / (-pl["25H1"]["da"]) - D("1")) * D("100")).quantize(D("0.01"))),
        },
        "ebitda_approx_yi": {
            "FY24": str((ebitda_fy24_k * K / YI).quantize(D("0.0001"))),
            "FY25": str((ebitda_fy25_k * K / YI).quantize(D("0.0001"))),
            "TTM": str((ebitda_ttm_k * K / YI).quantize(D("0.0001"))),
        },
    },
    "balance_sheet_and_cash_tiers_26h1": {
        "cash_and_bank_yi": str((b26["cash_and_bank"] * K / YI).quantize(D("0.0001"))),
        "cce_yi": str((b26["cce"] * K / YI).quantize(D("0.0001"))),
        "td_over_3m_yi": str((b26["td_over_3m"] * K / YI).quantize(D("0.0001"))),
        "restr_total_yi": str(((b26["restr_cur"] + b26["restr_ncur"]) * K / YI).quantize(D("0.0001"))),
        "ofa_total_yi": str(((b26["ofa_cur"] + b26["ofa_ncur"]) * K / YI).quantize(D("0.0001"))),
        "ofa_ncur_yi": str((b26["ofa_ncur"] * K / YI).quantize(D("0.0001"))),
        "fvtpl_total_yi": str(((b26["fvtpl_cur"] + b26["fvtpl_ncur"]) * K / YI).quantize(D("0.0001"))),
        "fvtpl_priv_l3_yi": str((b26["fvtpl_priv_l3"] * K / YI).quantize(D("0.0001"))),
        "fvtpl_bank_fp_yi": str((b26["fvtpl_bank_fp"] * K / YI).quantize(D("0.0001"))),
        "gross_cash_and_fin_pool_yi": str(((b26["cash_and_bank"] + b26["ofa_cur"] + b26["ofa_ncur"] + b26["fvtpl_cur"] + b26["fvtpl_ncur"]) * K / YI).quantize(D("0.0001"))),
        "bank_borrow_yi": str((b26["bank_borrow"] * K / YI).quantize(D("0.0001"))),
        "lease_liab_total_yi": str((lease_total_26h1_k * K / YI).quantize(D("0.0001"))),
        "fx_forward_liab_yi": str((b26["fvtpl_liab"] * K / YI).quantize(D("0.0001"))),
        "subsequent_interim_div_cny_yi": str((interim_div_26h1_cny_k * K / YI).quantize(D("0.0001"))),
        "tier_a_24ye_pure_net_cash_yi": str((tier_a_24ye_k * K / YI).quantize(D("0.0001"))),
        "tier_a_25ye_pure_net_cash_yi": str((tier_a_25ye_k * K / YI).quantize(D("0.0001"))),
        "tier_a_26h1_pure_net_cash_yi": str((tier_a_pure_net_cash_26h1_k * K / YI).quantize(D("0.0001"))),
        "tier_a_current_ex_div_yi": str((tier_a_current_ex_div_k * K / YI).quantize(D("0.0001"))),
        "tier_b_bank_net_cash_ex_div_yi": str((tier_b_bank_net_cash_ex_div_k * K / YI).quantize(D("0.0001"))),
        "tier_c_net_cash_incl_lease_fwd_yi": str((tier_c_net_cash_incl_lease_fwd_k * K / YI).quantize(D("0.0001"))),
    },
    "cash_flow_and_dividends": {
        "cf_summary_yi": fcfe_summary,
        "declared_dividends": {
            "FY24_cny_yi": str((div_decl_fy24_cny_k * K / YI).quantize(D("0.0001"))),
            "FY25_cny_yi": str((div_decl_fy25_cny_k * K / YI).quantize(D("0.0001"))),
            "26H1_cny_yi_est_spot": str((div_decl_26h1_cny_k * K / YI).quantize(D("0.0001"))),
            "TTM_cny_yi_mixed": str((div_decl_ttm_cny_k * K / YI).quantize(D("0.0001"))),
            "TTM_hkd_yi": str((div_ttm_hkd_k * K / YI).quantize(D("0.0001"))),
            "TTM_at_spot_cny_yi": str(div_target_yi),
            "payout_fy24_pct": str(payout_fy24_pct),
            "payout_fy25_pct": str(payout_fy25_pct),
            "payout_26h1_pct": str(payout_26h1_pct),
            "payout_ttm_pct": str(payout_ttm_pct),
            "dps_fy25_hkd": str(dps_fy25_hkd),
            "dps_ttm_hkd": str(dps_ttm_hkd),
            "yield_fy25_gross_pct": str(div_yield_fy25_gross),
            "yield_fy25_net20_pct": str(div_yield_fy25_net20),
            "yield_ttm_gross_pct": str(div_yield_ttm_gross),
            "yield_ttm_net20_pct": str(div_yield_ttm_net20),
        },
    },
    "governance_and_cct": {
        "zy_buy_202605_hkd_yi": str(zy_buy_hkd_yi),
        "sp_sell_202609_hkd_yi": str(sp_sell_hkd_yi),
        "sell_to_buy_ratio": str(sell_to_buy_ratio),
        "ctrl_post_sell_shares": str(int(ctrl_post_sell)),
        "ctrl_post_sell_pct": str(ctrl_post_sell_pct),
        "cct_totals_yi": {k: str((v * K / YI).quantize(D("0.0001"))) for k, v in cct_tot.items()},
        "cct_detail_yi": {
            name: {k: str((v * K / YI).quantize(D("0.0001"))) for k, v in d.items()}
            for name, d in cct.items()
        },
    },
    "valuation_and_matrices": {
        "bvps_full_cny": str(bvps_full_cny),
        "bvps_extrust_cny": str(bvps_extrust_cny),
        "pb_full": str(pb_full),
        "pb_extrust": str(pb_extrust),
        "pe_ttm_full": str(pe_ttm_full),
        "pe_ttm_extrust": str(pe_ttm_extrust),
        "pe_fy25_full": str(pe_fy25_full),
        "pe_fy25_extrust": str(pe_fy25_extrust),
        "ev_ex_tier_b_full_yi": str(ev_ex_tier_b_full_yi.quantize(D("0.0001"))),
        "ev_ex_tier_b_extrust_yi": str(ev_ex_tier_b_extrust_yi.quantize(D("0.0001"))),
        "pe_ex_tier_b_full": str(pe_ex_tier_b_full),
        "pe_ex_tier_b_extrust": str(pe_ex_tier_b_extrust),
        "ev_to_core_op_ttm_extrust": str(ev_to_core_op_ttm),
        "ev_incl_lease_extrust_yi": str(ev_incl_lease_extrust_yi.quantize(D("0.0001"))),
        "ev_to_ebitda_ttm_extrust": str(ev_to_ebitda_ttm),
        "matrix_a_rev_x_nm": matrix_a,
        "matrix_b_div_coverage": {
            "div_target_at_spot_yi": str(div_target_yi),
            "lease_and_int_anchor_yi": str(lease_and_int_anchor_yi),
            "rows": matrix_b,
        },
    },
    "raw_pdfs": pdf_meta,
    "assertions": {
        "total": len(assertions),
        "failed": sum(1 for a in assertions if not a["passed"]),
        "items": assertions,
    },
}

out_path = RAW_DIR / "海底捞_立项复算_20261219.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"VERIFICATION OK: {out['assertions']['total']}/{out['assertions']['total']} assertions passed, failed={out['assertions']['failed']}")
print(json.dumps({
    "market": out["market_and_share_anchor"],
    "h1_bridge": out["income_statement_and_quality"]["h1_26_da_bridge"],
    "cash_tiers": out["balance_sheet_and_cash_tiers_26h1"],
    "divs": out["cash_flow_and_dividends"]["declared_dividends"],
    "fcfe": out["cash_flow_and_dividends"]["cf_summary_yi"],
    "val": {k: out["valuation_and_matrices"][k] for k in ["bvps_full_cny", "bvps_extrust_cny", "pb_full", "pb_extrust", "pe_ttm_full", "pe_ttm_extrust", "pe_fy25_full", "pe_fy25_extrust", "pe_ex_tier_b_full", "pe_ex_tier_b_extrust", "ev_to_core_op_ttm_extrust", "ev_to_ebitda_ttm_extrust"]},
    "gov": {"zy_buy": out["governance_and_cct"]["zy_buy_202605_hkd_yi"], "sp_sell": out["governance_and_cct"]["sp_sell_202609_hkd_yi"], "ratio": out["governance_and_cct"]["sell_to_buy_ratio"]},
}, ensure_ascii=False, indent=2))
