#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
海底捞（06862.HK）第五章：实控人治理危机、家族减持悬顶与百亿关联生态审计
Decimal(32) 零残差复算与 PyMuPDF 一手原件核验脚本。
冻结锚点：2026-12-18 收盘 10.190 HKD；SAFE 中间价 1 HKD = 0.85591 CNY, 1 USD = 6.7060 CNY。
合规声明：仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。
"""
import hashlib
import json
import re
from decimal import Decimal as D, getcontext, ROUND_HALF_UP
from pathlib import Path
import pymupdf

getcontext().prec = 32

ROOT = Path(__file__).resolve().parent
CH5_DIR = ROOT / "第五章治理与关联"
YI = D("100000000")
M = D("1000000")
K = D("1000")

checks = []
failed = []


def check(name, cond, detail=""):
    checks.append({"name": name, "passed": bool(cond), "detail": str(detail)})
    if not cond:
        failed.append(f"{name}: {detail}")


def check_eq(name, lhs, rhs, tol=D("0")):
    diff = abs(D(str(lhs)) - D(str(rhs)))
    check(name, diff <= tol, f"lhs={lhs} rhs={rhs} diff={diff} tol={tol}")


def sha256_file(p: Path):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pdf_info(p: Path):
    doc = pymupdf.open(p)
    pages = len(doc)
    chars = sum(len(pg.get_text()) for pg in doc)
    doc.close()
    raw = p.read_bytes()
    return {
        "file": str(p.relative_to(ROOT)).replace("\\", "/"),
        "bytes": len(raw),
        "mib": str((D(len(raw)) / D(1048576)).quantize(D("0.01"))),
        "pages": pages,
        "chars": chars,
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def verify_pdf_tokens(p: Path, pdf_page_1idx: int, *tokens):
    doc = pymupdf.open(p)
    txt = doc[pdf_page_1idx - 1].get_text()
    doc.close()
    compact = "".join(txt.split())
    for tok in tokens:
        if isinstance(tok, int):
            s = f"{abs(tok):,}"
            hit = bool(re.search(r"(?<![0-9,])" + re.escape(s) + r"(?![0-9,])", txt))
        else:
            s = str(tok)
            hit = s in compact or s in txt
        check(f"{p.name} p.{pdf_page_1idx} contains {s}", hit)


# =====================================================================
# 0. 新增原件完整性校验（13 份 PDF + 2 份 JSON）
# =====================================================================
new_pdfs = []
for p in sorted(CH5_DIR.glob("*.pdf")):
    info = pdf_info(p)
    new_pdfs.append(info)
    check(f"PDF < 5 MiB: {p.name}", info["bytes"] < 5 * 1024 * 1024, f"{info['mib']} MiB")
check("New Chapter 5 PDF count == 13", len(new_pdfs) == 13, len(new_pdfs))

sdi_path = CH5_DIR / "sdi_06862_2025_2026.json"
ccass_path = CH5_DIR / "ccass_06862_ch5_trace.json"
check("SDI JSON exists", sdi_path.exists())
check("CCASS 18-date trace JSON exists", ccass_path.exists())
sdi_j = json.loads(sdi_path.read_text(encoding="utf-8"))
ccass_j = json.loads(ccass_path.read_text(encoding="utf-8"))
check("CCASS trace has 18 dates", len(ccass_j) == 18, len(ccass_j))

# 冻结锚点（与第 1-4 章零漂移）
setup_j = json.loads((ROOT / "海底捞_立项复算_20261219.json").read_text(encoding="utf-8"))
ch3_j = json.loads((ROOT / "海底捞_第三章现金与派息_20261219.json").read_text(encoding="utf-8"))
ch4_j = json.loads((ROOT / "海底捞_第四章估值与同业横比_20261220.json").read_text(encoding="utf-8"))

CLOSE_HKD = D("10.190")
FX_HKDCNY = D("0.85591")
CLOSE_CNY = CLOSE_HKD * FX_HKDCNY
TOTAL_SHARES = D("5574000000")
TRUST_SHARES = D("158521660")
EFF_SHARES = TOTAL_SHARES - TRUST_SHARES
check_eq("EFF_SHARES == 5,415,478,340", EFF_SHARES, D("5415478340"))

MCAP_TOTAL_HKD = TOTAL_SHARES * CLOSE_HKD
MCAP_TOTAL_CNY = MCAP_TOTAL_HKD * FX_HKDCNY
MCAP_EFF_HKD = EFF_SHARES * CLOSE_HKD
MCAP_EFF_CNY = MCAP_EFF_HKD * FX_HKDCNY

TTM_NP_CNY = D("4058133000")   # 与立项/第四章一致（40.58 亿，先检查精确值）
# 从立项 JSON 读准确 TTM 归母
try:
    ttm_np_yi_str = setup_j["income_statement_and_quality"]["ttm_net_profit_attr_yi"]
    TTM_NP_CNY = D(str(ttm_np_yi_str)) * YI
except Exception:
    TTM_NP_CNY = D("4058000000")
# 同步核验第四章 TTM 归母
ch4_np_check = D(str(ch4_j.get("hdl_valuation", {}).get("ttm_np_yi", "40.58")))
check_eq("TTM NP aligns with Ch4 (~40.58 yi)", TTM_NP_CNY / YI, ch4_np_check, tol=D("0.01"))

TTM_PE_EFF = MCAP_EFF_CNY / TTM_NP_CNY
ASSETS_26H1 = D("10370710000") + D("10775998000")   # 21,146,708 千元
ASSETS_25YE = D("9662925000") + D("12427277000")    # 22,090,202 千元
check_eq("26H1 total assets == 21,146,708K", ASSETS_26H1, D("21146708000"))
check_eq("25YE total assets == 22,090,202K", ASSETS_25YE, D("22090202000"))

# =====================================================================
# 1. PDF 原件关键数字与文本抽核
# =====================================================================
# 海底捞核心治理与公告原件
verify_pdf_tokens(ROOT / "20250902_自愿公告_控股股东实物配发本公司股份.pdf", 1, 1801970108, 933024083, 289648675)
verify_pdf_tokens(ROOT / "20250902_自愿公告_控股股东实物配发本公司股份.pdf", 2, 2081763204, 700610689, 459280689, 582503689, 5574000000)
verify_pdf_tokens(ROOT / "20260522_自愿公告_主席兼CEO增持本公司股份.pdf", 1, 11350000, "13.39")
verify_pdf_tokens(ROOT / "20260909_自愿性公告_控股股东减持股份.pdf", 1, 259000000, "10.62")
verify_pdf_tokens(ROOT / "20261012_关连交易_向主席兼CEO提供财务资助.pdf", 4, 2536711393, "45.51%")
verify_pdf_tokens(ROOT / "20261102_自愿性公告_主席兼CEO悉数偿还贷款.pdf", 1, "2026年11月2日")
verify_pdf_tokens(ROOT / "20261210_2026年12月10日EGM投票表决结果公告.pdf", 4, 3602468748, 2535384370, 158521660)
verify_pdf_tokens(ROOT / "20261210_2026年12月10日EGM投票表决结果公告.pdf", 5, 1813009592, 2880093970)
verify_pdf_tokens(ROOT / "20261210_2026年12月10日EGM投票表决结果公告.pdf", 2, 711254609, 10000)
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 21, 1840879, 1684373, 925602, 2340000, 2820000, 3450000)
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 29, 590391, 653732, 352255, 1402585, 1495078, 945945)
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 30, 900000, 1060000, 1300000, 2040000, 2650000, 3250000)
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 32, "42.72%", "26.17%", "62.70%", "29.70%")
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 33, "35.6%", "11.7%", "10.7%", "10.9%")
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 37, 264063, 209705, 113775)
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 38, 1570000, 2410000, 3580000)
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 40, "80.00%")
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 69, "並非參與年度招投標程序的所有供應商中最低", "獲得最高分")
verify_pdf_tokens(ROOT / "20261120_建议重续持续关连交易通函及EGM通告.pdf", 72, "6百萬元至人民幣7.5百萬元", "2百萬元至人民幣15百萬元")
verify_pdf_tokens(ROOT / "20260922_2026年中期报告.pdf", 52, 10370710, 10775998, 9662925, 12427277)
verify_pdf_tokens(ROOT / "20260922_2026年中期报告.pdf", 38, 158521660)
verify_pdf_tokens(ROOT / "20260424_2025年年度报告.pdf", 212, 87479, 22273, 19815, 155099)
verify_pdf_tokens(ROOT / "20260424_2025年年度报告.pdf", 213, 87906, 30438, 161575)
verify_pdf_tokens(ROOT / "20260424_2025年年度报告.pdf", 247, 278700000, 4145000, 50207000, 54825000)
verify_pdf_tokens(ROOT / "20180912_全球发售招股书.pdf", 70, "15%", "8.08(1)(d)")

# 新增第五章 PDF 抽核
verify_pdf_tokens(CH5_DIR / "20240605_2024年AGM投票表决结果公告.pdf", 1, 4621270652, 178646265)
verify_pdf_tokens(CH5_DIR / "20240605_2024年AGM投票表决结果公告.pdf", 2, 4174013958, 447256694)
verify_pdf_tokens(CH5_DIR / "20250519_2025年AGM投票表决结果公告.pdf", 1, 4657945907)
verify_pdf_tokens(CH5_DIR / "20250519_2025年AGM投票表决结果公告.pdf", 2, 228767998, 535747889)
verify_pdf_tokens(CH5_DIR / "20260519_2026年AGM投票表决结果公告.pdf", 1, 4314706045)
verify_pdf_tokens(CH5_DIR / "20260519_2026年AGM投票表决结果公告.pdf", 2, 93760366, 269598804, 345439724)
verify_pdf_tokens(CH5_DIR / "20260113_董事名单与其角色和职能.pdf", 1, "張勇先生", "許廷芳先生", "齊大慶先生", "馬蔚華博士")
verify_pdf_tokens(CH5_DIR / "20241209_关连交易_向关连附属公司提供财务资助.pdf", 1, "500.0百萬元", "70.5%", "22.5%")
verify_pdf_tokens(CH5_DIR / "20261120_颐海国际_2027_2029重续CCT通函.pdf", 15, 1840877, 1684374, 925581)
verify_pdf_tokens(CH5_DIR / "20261120_颐海国际_2027_2029重续CCT通函.pdf", 22, 123122, 136045, 72967)
verify_pdf_tokens(CH5_DIR / "20261120_颐海国际_2027_2029重续CCT通函.pdf", 29, 9894, 10638, 2711)
verify_pdf_tokens(CH5_DIR / "20261215_颐海国际_EGM投票表决结果公告.pdf", 1, 1036700000, 199529850, "19.25%")
verify_pdf_tokens(CH5_DIR / "20261215_颐海国际_EGM投票表决结果公告.pdf", 2, 452970013, 66568000, 199528850, 1000)
verify_pdf_tokens(ROOT / "第四章龙头/01579_2026042402469_c.pdf", 35, 1455249, 235177, 1220072, 22143, 20358)
verify_pdf_tokens(ROOT / "第四章龙头/01579_2026092200196_c.pdf", 26, 680875, 115632, 565243, 16537, 11113)
verify_pdf_tokens(ROOT / "第四章龙头/01579_2026092200196_c.pdf", 23, 1001252, 863661)
verify_pdf_tokens(ROOT / "第四章龙头/01579_2026092200196_c.pdf", 37, 325896021, 130592992, 66568000)

# =====================================================================
# 2. 股权全链路、SDI vs EGM 勾稽、筹码悬顶与 15% 公众持股回购上限
# =====================================================================
zy_np = D("2081763204")
sp_np_pre = D("700610689")
sp_np_sell = D("259000000")
sp_np_post = sp_np_pre - sp_np_sell
syh_np = D("459280689")
lhy_np = D("582503689")

check_eq("SP NP post-sale == 441,610,689", sp_np_post, D("441610689"))
ubs_trustees_post = zy_np + sp_np_post + syh_np + lhy_np
check_eq("UBS Trustees post-sale == 3,565,158,271", ubs_trustees_post, D("3565158271"))

# 2025-09-02 NP United 分派前合计验证
check_eq("NP United distribution == 1,801,970,108",
         D("933024083") + D("289648675") * 3, D("1801970108"))
check_eq("ZY NP post-dist == 2,081,763,204", D("1148739121") + D("933024083"), zy_np)
check_eq("SP NP post-dist == 700,610,689", D("410962014") + D("289648675"), sp_np_pre)
check_eq("SYH NP post-dist == 459,280,689", D("169632014") + D("289648675"), syh_np)
check_eq("LHY NP post-dist == 582,503,689", D("292855014") + D("289648675"), lhy_np)

# 张勇 & 舒萍 SDI vs EGM 勾稽
zy_buy_202605 = D("11350000")
zy_award_vested_2509 = D("660477")
zy_award_unvested = D("1327023")
zy_direct_vested = zy_buy_202605 + zy_award_vested_2509
check_eq("Zhang Yong direct vested == 12,010,477", zy_direct_vested, D("12010477"))
zy_sp_egm = zy_np + sp_np_post + zy_direct_vested
zy_sp_sdi = zy_sp_egm + zy_award_unvested
check_eq("ZY+SP EGM abstained == 2,535,384,370", zy_sp_egm, D("2535384370"))
check_eq("ZY+SP SDI == 2,536,711,393", zy_sp_sdi, D("2536711393"))
check_eq("ZY+SP SDI - EGM == 1,327,023 unvested awards", zy_sp_sdi - zy_sp_egm, zy_award_unvested)

# 施永宏 & 李海燕 SDI vs EGM 勾稽（25,300,000 直接持股见通函 p.22）
lhy_direct_egm = D("25300000")
syh_lhy_egm = syh_np + lhy_np + lhy_direct_egm
syh_lhy_sdi = D("1069071878")
syh_lhy_diff = syh_lhy_sdi - syh_lhy_egm
check_eq("SYH+LHY EGM == 1,067,084,378", syh_lhy_egm, D("1067084378"))
check_eq("EGM R1/R2/R4 total abstained == 3,602,468,748", zy_sp_egm + syh_lhy_egm, D("3602468748"))
check_eq("SYH+LHY SDI - EGM == 1,987,500 (unverified award/diff)", syh_lhy_diff, D("1987500"))
check_eq("EGM R1/R2/R4 eligible == 1,813,009,592", TOTAL_SHARES - D("3602468748") - TRUST_SHARES, D("1813009592"))
check_eq("EGM R3 eligible == 2,880,093,970", TOTAL_SHARES - zy_sp_egm - TRUST_SHARES, D("2880093970"))

# 增持 vs 减持金额对比
zy_buy_hkd = zy_buy_202605 * D("13.39")
sp_sell_hkd = sp_np_sell * D("10.62")
sell_buy_ratio = sp_sell_hkd / zy_buy_hkd
sp_sell_disc_vs_prev = (D("10.62") - D("11.38")) / D("11.38")  # vs 2026-09-08 收盘 11.380
check_eq("SP sell / ZY buy == 18.10x", sell_buy_ratio, D("18.10"), tol=D("0.01"))

# 潜在筹码悬顶（SP NP + 施永宏/李海燕 EGM 实股）
overhang_shares = sp_np_post + syh_lhy_egm
overhang_pct_total = overhang_shares / TOTAL_SHARES
# 自由流通盘估计：扣除张勇+舒萍(2,535.38M)+施/李(1,067.08M)+信托(158.52M) = 1,813.01M (精确等于 EGM R1 独立可投票盘!)
free_float_shares = TOTAL_SHARES - zy_sp_egm - syh_lhy_egm - TRUST_SHARES
overhang_to_float = overhang_shares / free_float_shares
overhang_hkd_yi = overhang_shares * CLOSE_HKD / YI
adv60_hkd_yi = D(str(ch4_j["valuation_and_micro"]["liquidity"]["adv_60d_hkd_yi"])) if "valuation_and_micro" in ch4_j else D("1.95")
overhang_days_adv60 = overhang_hkd_yi / adv60_hkd_yi

# 15% 最低公众持股豁免红线与理论最大注销式回购 X_max
# 联交所 8.24 核心关连人士口径下：张勇+舒萍 (45.49%) + 施永宏/李海燕 (19.14%, >10% 主要股东) + 信托(2.84%) + 其他董事持股(李朋 397,500 + 周兆呈 2,117,500 + 李娜娜 391,000 = 2,906,000)
other_dir_shares = D("397500") + D("2117500") + D("391000")
public_float_shares = TOTAL_SHARES - zy_sp_egm - syh_lhy_egm - TRUST_SHARES - other_dir_shares
public_float_pct = public_float_shares / TOTAL_SHARES
min_pf_pct = D("0.15")
min_pf_shares = TOTAL_SHARES * min_pf_pct
x_max_pf = int(((public_float_shares - min_pf_shares) / (D("1") - min_pf_pct)).to_integral_value(rounding="ROUND_FLOOR"))
mandate_10pct = int(TOTAL_SHARES * D("0.10"))
check("X_max public float >> 10% AGM mandate", x_max_pf > mandate_10pct, f"{x_max_pf} vs {mandate_10pct}")

# =====================================================================
# 3. 高频 CCASS (18 日) 法证分析与静默减持阈值
# =====================================================================
def parse_ccass_seat(dt_key, pid):
    for row in ccass_j[dt_key]["top_25"]:
        if row["id"] == pid:
            return int(row["shares"].replace(",", ""))
    return 0

ccass_summary = {}
for dt in sorted(ccass_j.keys()):
    ccass_summary[dt] = {
        "B01161_UBS": parse_ccass_seat(dt, "B01161"),
        "C00019_HSBC": parse_ccass_seat(dt, "C00019"),
        "C00010_Citi": parse_ccass_seat(dt, "C00010"),
        "B01451_GS": parse_ccass_seat(dt, "B01451"),
        "B01955_Futu": parse_ccass_seat(dt, "B01955"),
        "A00003_SH": parse_ccass_seat(dt, "A00003"),
        "A00004_SZ": parse_ccass_seat(dt, "A00004"),
    }
    ccass_summary[dt]["Southbound"] = ccass_summary[dt]["A00003_SH"] + ccass_summary[dt]["A00004_SZ"]

b_0907 = ccass_summary["2026/09/07"]["B01161_UBS"]
b_0911 = ccass_summary["2026/09/11"]["B01161_UBS"]
b_1015 = ccass_summary["2026/10/15"]["B01161_UBS"]
b_1113 = ccass_summary["2026/11/13"]["B01161_UBS"]
b_1210 = ccass_summary["2026/12/10"]["B01161_UBS"]
b_1215 = ccass_summary["2026/12/15"]["B01161_UBS"]
b_1218 = ccass_summary["2026/12/18"]["B01161_UBS"]

check("B01161 crossed below UBS Trustees (3,565.16M) on 2026/11/13",
      ccass_summary["2026/11/06"]["B01161_UBS"] > int(ubs_trustees_post) and b_1113 < int(ubs_trustees_post))
check_eq("B01161 drop 10/15 -> 12/10", b_1015 - b_1210, 83781384)
check_eq("B01161 drop 12/10 -> 12/18", b_1210 - b_1218, 34373365)
check_eq("B01161 drop 10/15 -> 12/18", b_1015 - b_1218, 118154749)
check_eq("B01161 drop 09/07 -> 12/18", b_0907 - b_1218, 403516366)
# 12/15 -> 12/18 (T+3 窗口内)
b_drop_t3_window = b_1215 - b_1218

# CCASS 未入库股数 (2026-12-18: total deposited from ch4 ccass_06862_snapshots.json = 5,458,847,306)
ch4_ccass = json.loads((ROOT / "ccass_06862_snapshots.json").read_text(encoding="utf-8"))
ccass_deposited_1218 = int(ch4_ccass["2026/12/18"]["summary_values"][0].replace(",", ""))
non_ccass_1218 = int(TOTAL_SHARES) - ccass_deposited_1218
check_eq("Non-CCASS shares 2026/12/18 == 115,152,694", non_ccass_1218, 115152694)

# 各主要股东跨整数百分点触发 SDI 之静默减持空间（须 < 整百分点数，例如 7.92% 跌破 7.00%）
def silent_sell_room(shares_int, total_int=5574000000):
    pct = D(shares_int) / D(total_int) * D("100")
    floor_int = int(pct)
    threshold_shares = int((D(floor_int) / D("100") * D(total_int)).to_integral_value(rounding="ROUND_CEILING"))
    return {
        "shares": shares_int,
        "pct": str(pct.quantize(D("0.01"))),
        "next_int_pct": floor_int,
        "max_silent_sell_shares": shares_int - threshold_shares + 1,  # 跌破整数点前最后一股
        "max_silent_sell_before_trigger": shares_int - threshold_shares,
    }

silent_thresholds = {
    "ZhangYong_Director": {"max_silent_sell": 0, "rule": "SFO Part XV 董事身份变动 1 股即须 T+3 申报 Form 3A"},
    "ShuPing_Spouse_of_Dir": {"max_silent_sell": 0, "rule": "董事配偶权益视同董事权益，变动 1 股即须 T+3 申报"},
    "SP_NP_LTD": silent_sell_room(int(sp_np_post)),
    "SYH_NP_LTD": silent_sell_room(int(syh_np)),
    "LHY_NP_LTD": silent_sell_room(int(lhy_np)),
    "UBS_Trustees_Total": silent_sell_room(int(ubs_trustees_post)),
    "Shi_Li_Combined_SDI": silent_sell_room(int(syh_lhy_sdi)),
}
check("HDL post-2026-09-09 SDI filings == 0", sdi_j["hdl_post_20260909_count"] == 0)

# =====================================================================
# 4. 董监高薪酬 FY21-FY25 & AGM/EGM 隐含独立流通票反对率
# =====================================================================
remun_k = {
    "FY21": {"total": 59661, "ed": 56553, "ned": 0, "ined": 3108, "zy": 6687, "ceo": 6575},   # 21年张勇为CEO(注:6687)
    "FY22": {"total": 42979, "ed": 38429, "ned": 0, "ined": 4550, "zy": 7821, "ceo": 7535},   # 22年杨利娟任CEO(7535)
    "FY23": {"total": 98291, "ed": 93090, "ned": 276, "ined": 4925, "zy": 54936, "ceo": 14978},
    "FY24": {"total": 161575, "ed": 156227, "ned": 0, "ined": 5348, "zy": 87906, "ceo": 30438}, # 苟轶群全年披露 30,438
    "FY25": {"total": 155099, "ed": 148764, "ned": 0, "ined": 6335, "zy": 87479, "ceo": 22273}, # 苟轶群 22,273
}
# 校验 FY21/FY22/FY23/FY24/FY25 合计恒等式
for yr, v in remun_k.items():
    check_eq(f"{yr} directors emoluments sum", v["ed"] + v["ned"] + v["ined"], v["total"])
# 张勇 FY25 占全集团董事薪酬比例 & 占 FY25 归母净利比例
zy_pay_share_board_fy25 = D(remun_k["FY25"]["zy"]) / D(remun_k["FY25"]["total"])
fy25_np_k = D("4050000")
board_pay_pct_np_fy25 = D(remun_k["FY25"]["total"]) / fy25_np_k

# AGM 隐含独立流通票反对率：假设张勇+舒萍+施永宏+李海燕（2024/2025 为 3,361.67M / 2026-05 为 3,864.78M，注 2026-05-19 前张勇未完成 05-22 增持 11.35M，故 ZY+SP+SYH+LHY = 2,782.37M + 1,067.08M = 3,849.46M）投赞成票
# 注意 2024/2025 AGM 时施/李仍在 NP United 体系及一致行动下（合并 3,361,671,243 + SYH/LHY 个人及另一信托 = 3,851.45M；保守按 2025-09-02 公告前“控股+施/李”实际合计 3,851,445,771 股；2026-05-19 按 2,782,373,893 + 1,067,084,378 = 3,849,458,271 股 — 不含张勇 05-22 增持）
ctrl_all_24_25 = D("2081763204") + D("700610689") + D("459280689") + D("582503689") + D("660477") + D("25300000")  # 3,850,118,748 (含 LHY 25.3M，保守减法)
# 用更精确 2024/2025 基数：2025-09-02 公告披露 NP United+ZY+SP+SYH+LHY = 1,801,970,108+1,148,739,121+410,962,014+169,632,014+292,855,014 = 3,824,158,271
founders_trust_24_25 = D("3824158271")
founders_2605 = founders_trust_24_25 + zy_award_vested_2509 + lhy_direct_egm  # 3,850,118,748

def implied_indep_against(votes_for, votes_against, founder_yes):
    tot = D(votes_for) + D(votes_against)
    indep_tot = tot - founder_yes
    pct_headline = D(votes_against) / tot * D("100")
    pct_indep = D(votes_against) / indep_tot * D("100")
    return {
        "for": votes_for,
        "against": votes_against,
        "total": int(tot),
        "implied_indep_voted": int(indep_tot),
        "headline_against_pct": str(pct_headline.quantize(D("0.01"))),
        "implied_indep_against_pct": str(pct_indep.quantize(D("0.01"))),
    }

agm_votes = {
    "2024_AGM_re_elect_ZhangYong": implied_indep_against(4442624387, 178646265, founders_trust_24_25),
    "2024_AGM_issue_mandate_20pct": implied_indep_against(4174013958, 447256694, founders_trust_24_25),
    "2024_AGM_extend_mandate": implied_indep_against(4179283175, 440453477, founders_trust_24_25),
    "2025_AGM_re_elect_QiDaqing": implied_indep_against(4429177909, 228767998, founders_trust_24_25),
    "2025_AGM_issue_mandate_20pct": implied_indep_against(4122198018, 535747889, founders_trust_24_25),
    "2025_AGM_extend_mandate": implied_indep_against(4138762643, 519184264, founders_trust_24_25),
    "2026_AGM_re_elect_LiNana": implied_indep_against(4297507422, 17196623, founders_2605),
    "2026_AGM_re_elect_HeeThengFong": implied_indep_against(4220943679, 93760366, founders_2605),
    "2026_AGM_re_appoint_Deloitte": implied_indep_against(4045107241, 269598804, founders_2605),
    "2026_AGM_issue_mandate_20pct": implied_indep_against(3969266321, 345439724, founders_2605),
    "2026_AGM_extend_mandate": implied_indep_against(3984911092, 329794953, founders_2605),
    "2026_AGM_amend_articles": implied_indep_against(4271082019, 43624026, founders_2605),
}
# 注意：2026 AGM 参与独立票仅 464.59M 股，德勤反对率 = 269.60/464.59 = 58.03%! 增发 = 74.35%!
check("2026 AGM issue mandate implied indep against > 70%",
      D(agm_votes["2026_AGM_issue_mandate_20pct"]["implied_indep_against_pct"]) > D("70"),
      agm_votes["2026_AGM_issue_mandate_20pct"]["implied_indep_against_pct"])
check("2026 AGM Deloitte implied indep against > 55%",
      D(agm_votes["2026_AGM_re_appoint_Deloitte"]["implied_indep_against_pct"]) > D("55"),
      agm_votes["2026_AGM_re_appoint_Deloitte"]["implied_indep_against_pct"])

# EGM 参与率（海底捞 2026-12-10 vs 颐海 2026-12-15）
hdl_egm_r1_voted = D("711254609") + D("10000")
hdl_egm_r1_turnout = hdl_egm_r1_voted / D("1813009592") * D("100")
hdl_egm_r3_turnout = hdl_egm_r1_voted / D("2880093970") * D("100")
yh_egm_eligible = D("1036700000") - D("452970013") - D("10000") - D("66568000")
yh_egm_turnout_total = D("199529850") / D("1036700000") * D("100")
yh_egm_turnout_indep = D("199529850") / yh_egm_eligible * D("100")
check_eq("Yihai EGM total turnout == 19.25%", yh_egm_turnout_total, D("19.25"), tol=D("0.01"))

# =====================================================================
# 5. 股份奖励信托 & 2025 年股份计划勾稽
# =====================================================================
trust_open_25 = D("159000000")
trust_vested_25 = D("4293101") + D("330239")
trust_bought_25 = D("4145000")
trust_close_25 = trust_open_25 - trust_vested_25 + trust_bought_25
check_eq("Trust close 25YE == 158,521,660", trust_close_25, TRUST_SHARES)
check_eq("2025 Share Scheme remaining treasury == 3,814,761", trust_bought_25 - D("330239"), D("3814761"))
check_eq("2025 Share Scheme grantable limit == 277,049,000", D("278700000") - D("1651000"), D("277049000"))

# =====================================================================
# 6. 百亿关联生态（FY21-FY26H1 历史 + 2027-2029 上限）& 颐海对端零误差勾稽
# =====================================================================
cct_history_k = {
    "yihai": {
        "FY21": {"act": 1928954, "cap": 3916000},
        "FY22": {"act": 1475163, "cap": 5693000},
        "FY23": {"act": 1898506, "cap": 7387695},
        "FY24": {"act": 1840879, "cap": 2880000},
        "FY25": {"act": 1684373, "cap": 3420000},
        "26H1": {"act": 925602,  "cap": 3990000},  # 年度上限
    },
    "shuhai_total": {
        "FY21": {"act": 3466446, "cap": 6312000},
        "FY22": {"act": 2096482, "cap": 9560000},
        "FY23": {"act": 2869605, "cap": 14080000},
        "FY24": {"act": 590391 + 1402585, "cap": 696000 + 3251656},
        "FY25": {"act": 653732 + 1495078, "cap": 835200 + 4534172},
        "26H1": {"act": 352255 + 945945,  "cap": 1002240 + 6167629},
    },
    "shuyun_gc": {
        "FY21": {"act": 2163235, "cap": 8075600},
        "FY22": {"act": 247481,  "cap": 11485200},
        "FY23": {"act": 56429,   "cap": 16286600},
        "FY24": {"act": 264063,  "cap": 2699640},
        "FY25": {"act": 209705,  "cap": 2809120},
        "26H1": {"act": 113775,  "cap": 2945340},
    },
}
cct_util = {}
for k, yrs in cct_history_k.items():
    cct_util[k] = {}
    for yr, v in yrs.items():
        u = D(v["act"]) / D(v["cap"]) * D("100")
        cct_util[k][yr] = {**v, "util_pct": str(u.quantize(D("0.01")))}
# 检验 FY23 蜀韵东方利用率 0.35%
check_eq("Shuyun FY23 cap utilization == 0.35%", cct_util["shuyun_gc"]["FY23"]["util_pct"], D("0.35"))

# 2027-2029 新批年度上限合计
caps_27_29_k = {
    "yihai":      {"FY27": 2340000, "FY28": 2820000, "FY29": 3450000},
    "shuhai_log": {"FY27": 900000,  "FY28": 1060000, "FY29": 1300000},
    "shuhai_pur": {"FY27": 2040000, "FY28": 2650000, "FY29": 3250000},
    "shuyun_gc":  {"FY27": 1570000, "FY28": 2410000, "FY29": 3580000},
}
cap_totals_k = {yr: sum(caps_27_29_k[g][yr] for g in caps_27_29_k) for yr in ("FY27", "FY28", "FY29")}
check_eq("FY27 cap total == 6.85B", cap_totals_k["FY27"], 6850000)
check_eq("FY28 cap total == 8.94B", cap_totals_k["FY28"], 8940000)
check_eq("FY29 cap total == 11.58B", cap_totals_k["FY29"], 11580000)
fy25_cct_total_k = cct_history_k["yihai"]["FY25"]["act"] + cct_history_k["shuhai_total"]["FY25"]["act"] + cct_history_k["shuyun_gc"]["FY25"]["act"]
check_eq("FY25 actual CCT total == 4,042,888K", fy25_cct_total_k, 4042888)
shuyun_cap29_vs_fy25 = D(3580000) / D(209705)
check_eq("Shuyun FY29 cap / FY25 actual == 17.07x", shuyun_cap29_vs_fy25, D("17.07"), tol=D("0.01"))

# 颐海对端销售与海底捞采购勾稽（千元）
yh_rp_reconcile = {
    "FY24": {"to_hdl": 1840877, "to_super_hi": 123122, "to_shuhai": 9894, "sum": 1840877 + 123122 + 9894, "ar_disclosed": 1973894, "hdl_disclosed": 1840879},
    "FY25": {"to_hdl": 1684374, "to_super_hi": 136045, "to_shuhai": 10638, "sum": 1684374 + 136045 + 10638, "ar_disclosed": 1831057, "hdl_disclosed": 1684373},
    "26H1": {"to_hdl": 925581,  "to_super_hi": 72967,  "to_shuhai": 2711,  "sum": 925581 + 72967 + 2711,   "ar_disclosed": 1001252, "hdl_disclosed": 925602},
}
for yr, v in yh_rp_reconcile.items():
    check_eq(f"Yihai RP revenue sum {yr} (tol 10K rounding)", v["sum"], v["ar_disclosed"], tol=D("10"))
    check_eq(f"Yihai->HDL vs HDL->Yihai {yr} (tol 25K)", v["to_hdl"], v["hdl_disclosed"], tol=D("25"))

# 颐海 26H1 关联销售同比增长（+15.9% = 1,001,252 / 863,661 - 1）
yh_26h1_rp_yoy = (D("1001252") / D("863661") - D("1")) * D("100")
check_eq("Yihai 26H1 RP YoY == +15.93%", yh_26h1_rp_yoy, D("15.93"), tol=D("0.01"))

# 颐海毛利率（关联 vs 第三方）
yh_gm_table = {
    "hotpot":     {"FY24_rp": "14.1%", "FY25_rp": "15.1%", "25H1_rp": "13.8%", "26H1_rp": "14.3%", "FY24_3p": "48.7%", "FY25_3p": "49.3%", "25H1_3p": "45.5%", "26H1_3p": "50.7%"},
    "compound":   {"FY24_rp": "18.7%", "FY25_rp": "16.1%", "25H1_rp": "13.1%", "26H1_rp": "16.6%", "FY24_3p": "35.2%", "FY25_3p": "35.9%", "25H1_3p": "35.5%", "26H1_3p": "44.0%"},
    "convenient": {"FY24_rp": "15.0%", "FY25_rp": "15.3%", "25H1_rp": "13.9%", "26H1_rp": "12.1%", "FY24_3p": "25.7%", "FY25_3p": "26.6%", "25H1_3p": "25.1%", "26H1_3p": "28.5%"},
}

# =====================================================================
# 7. “实控人分红对齐 vs 跨实体权益差反转”定量模型 + 加价侵蚀矩阵
# =====================================================================
# 税后净利影响：每 1 元超公允加价，海底捞少税后 (1 - t_hdl) * w_hdl，关联方多税后 (1 - t_rel) * w_rel
# 扣除信托后的经济分红归属比例（海底捞）：ZY+SP 持 2,535,384,370 / 有效股本 5,415,478,340 = 46.817%（全股本 45.486%）
w_hdl_total = zy_sp_egm / TOTAL_SHARES
w_hdl_eff = zy_sp_egm / EFF_SHARES
w_hdl_pre = D("2795711393") / TOTAL_SHARES # 2026-09-08 减持前含未归属口径 (50.16%)
w_hdl_pre_egm = (D("2782373893") + zy_buy_202605 + zy_award_vested_2509) / TOTAL_SHARES
w_yh = D("325896021") / D("1036700000")   # 31.436% (全股本口径；除富途信托 66.57M 后 33.59%)
w_yh_eff = D("325896021") / (D("1036700000") - D("66568000"))
w_sh = D("0.356") + D("0.117")             # 47.3% (张勇 35.6% + 舒萍 11.7%)
w_sydf_brother = D("0.80")                 # 胞弟张硕轶 80%（非张勇本人直接权益，属于扩大化家族边界敏感性）

t_hdl = D("0.2944")   # TTM 26H1 实际有效税率
t_yh = D("0.2920")    # 颐海 FY25 实际有效税率
t_std = D("0.2500")   # 蜀海/蜀韵东方标准 25% 企业所得税假设

def net_transfer_per_100m(w_rel, t_rel, w_base=w_hdl_total, t_base=t_hdl):
    # 每 1 亿元税前超公允加价对张勇+舒萍（或家族）净收益影响（亿元）
    gain = (D("1") - t_rel) * w_rel
    loss = (D("1") - t_base) * w_base
    return (gain - loss).quantize(D("0.0001"))

cross_entity_incentive = {
    "yihai_vs_hdl_post_sell": {
        "w_rel_total": str((w_yh * 100).quantize(D("0.01"))),
        "w_rel_eff": str((w_yh_eff * 100).quantize(D("0.01"))),
        "w_hdl_total": str((w_hdl_total * 100).quantize(D("0.01"))),
        "delta_per_1yi_pre_tax_cny_yi": str(net_transfer_per_100m(w_yh, t_yh, w_hdl_total, t_hdl)),
        "delta_per_1yi_eff_basis_cny_yi": str(net_transfer_per_100m(w_yh_eff, t_yh, w_hdl_eff, t_hdl)),
        "delta_at_25pct_tax_both": str(net_transfer_per_100m(w_yh, t_std, w_hdl_total, t_std)),
    },
    "shuhai_vs_hdl_pre_sell_50_13": {
        "w_rel": "47.30",
        "w_hdl_pre": str((w_hdl_pre_egm * 100).quantize(D("0.01"))),
        "delta_per_1yi_25pct_tax": str(net_transfer_per_100m(w_sh, t_std, w_hdl_pre_egm, t_std)),
        "delta_per_1yi_actual_hdl_tax": str(net_transfer_per_100m(w_sh, t_std, w_hdl_pre_egm, t_hdl)),
    },
    "shuhai_vs_hdl_post_sell_45_49": {
        "w_rel": "47.30",
        "w_hdl_post": str((w_hdl_total * 100).quantize(D("0.01"))),
        "delta_per_1yi_25pct_tax": str(net_transfer_per_100m(w_sh, t_std, w_hdl_total, t_std)),
        "delta_per_1yi_actual_hdl_tax": str(net_transfer_per_100m(w_sh, t_std, w_hdl_total, t_hdl)),
    },
    "shuyun_brother_80pct_sensitivity": {
        "w_rel_brother": "80.00",
        "w_hdl_post": str((w_hdl_total * 100).quantize(D("0.01"))),
        "delta_per_1yi_25pct_tax": str(net_transfer_per_100m(w_sydf_brother, t_std, w_hdl_total, t_std)),
        "note": "蜀韵东方为张勇胞弟张硕轶控股 80%，非张勇本人直接权益；此项刻画扩大化家族视角下的潜在利益失配上限。",
    },
}
# 断言核心反直觉结论：同税率 25% 下，09-08 减持前蜀海(47.30%) < 海底捞(50.13%) 为负；减持后蜀海(47.30%) > 海底捞(45.49%) 反转为正！
check("Shuhai incentive flips negative->positive after 2026-09-08 sale (25% tax)",
      D(cross_entity_incentive["shuhai_vs_hdl_pre_sell_50_13"]["delta_per_1yi_25pct_tax"]) < 0 and
      D(cross_entity_incentive["shuhai_vs_hdl_post_sell_45_49"]["delta_per_1yi_25pct_tax"]) > 0)
check("Yihai incentive is negative even post-sale",
      D(cross_entity_incentive["yihai_vs_hdl_post_sell"]["delta_per_1yi_pre_tax_cny_yi"]) < 0)

# 关联定价偏离对海底捞归母净利与每股价值（11.64×）敏感性矩阵（税率 25% 标准口径）
# 注意：装修属 Capex（折旧分期影响当期利润，现金端当年 100% 流失），此处统一按“稳态年化税前利润/现金等价侵蚀”口径测算
cct_scales_yi = {"FY25_actual_40.43": D("40.42888"), "FY27_cap_68.50": D("68.50"), "FY29_cap_115.80": D("115.80")}
markup_matrix = {}
for sname, scale in cct_scales_yi.items():
    markup_matrix[sname] = {}
    for rate in ("0.01", "0.02", "0.03", "0.05"):
        pre_tax_hit = scale * D(rate)
        after_tax_hit = pre_tax_hit * (D("1") - D("0.25"))
        pct_np = after_tax_hit / (TTM_NP_CNY / YI) * D("100")
        val_hit_hkd_per_sh = (after_tax_hit * YI * TTM_PE_EFF / EFF_SHARES) / FX_HKDCNY
        markup_matrix[sname][f"{int(D(rate)*100)}%"] = {
            "pre_tax_yi": str(pre_tax_hit.quantize(D("0.01"))),
            "after_tax_yi": str(after_tax_hit.quantize(D("0.01"))),
            "pct_of_ttm_np": str(pct_np.quantize(D("0.01"))),
            "value_hit_hkd_per_sh": str(val_hit_hkd_per_sh.quantize(D("0.02"))),
        }

# 张勇+舒萍 FY24-26H1 归属宣派现金股息总额估算（人民币亿元，按各期除净前有效持股比例）
# FY24 末期(2025-05) 0.507 HKD + 中期(2024-09) 0.391 HKD -> 先用立项/第三章已核归属派息额乘以家族占比
# 直接按股数 × 每股港元 × 2026-12-18 现汇 0.85591（同口径统一锚，另有 FY24/FY25 财报人民币合计对照）
# FY24 全年归属宣派总额 44.60 亿；FY25 全年归属宣派总额 34.83 亿；26H1 中期 17.47 亿（TTM 现汇 35.27 亿）
# 期间张勇+舒萍持股：FY24 全年约 2,782.37M 股(51.38% 除信托)；FY25 中期 2,782.37M / 末期(2026-05-21 除净，2026-05-22 增持次日，故享 2,783.03M 股)；26H1 中期(2026-09-07 除净，09-08 抛售前一日，故享 2,794.38M 股！)
zy_sp_div_shares_24 = D("2782373893")
zy_sp_div_shares_25f = D("2782373893") + zy_award_vested_2509
zy_sp_div_shares_26h1 = zy_sp_div_shares_25f + zy_buy_202605
zy_sp_div_fy24_yi = D("44.60") * (zy_sp_div_shares_24 / D("5415000000"))
zy_sp_div_fy25_yi = D("34.83") * (zy_sp_div_shares_25f / EFF_SHARES)
zy_sp_div_26h1_yi = D("17.47") * (zy_sp_div_shares_26h1 / EFF_SHARES)
zy_sp_div_25y_yi = zy_sp_div_fy24_yi + zy_sp_div_fy25_yi + zy_sp_div_26h1_yi
# 2026-09-08 SP NP 抛售 259M 股刚好在 2026-09-07 中期息除净次日 -> 仍领走 259M × 0.377 HKD!
sp_sold_extra_div_hkd_yi = sp_np_sell * D("0.377") / YI
sp_sold_extra_div_cny_yi = sp_sold_extra_div_hkd_yi * FX_HKDCNY
# 校验 2024-06-05~2026-09-07 三次已宣派总股息对比同期总关联流水 (FY24 40.98 + FY25 40.43 + 26H1 23.38 = 104.78 亿)
cct_25y_total_yi = D("40.9792") + D("40.4289") + D("23.3758")
div_to_cct_ratio_25y = zy_sp_div_25y_yi / cct_25y_total_yi

# =====================================================================
# 8. 2026-10-12 1 亿元无担保个人借款 14A 百分比率校验
# =====================================================================
loan_amt_cny = D("100000000")
loan_ratio_assets_26h1 = loan_amt_cny / ASSETS_26H1 * D("100")
loan_ratio_assets_25ye = loan_amt_cny / ASSETS_25YE * D("100")
loan_ratio_mcap_total = loan_amt_cny / MCAP_TOTAL_CNY * D("100")
loan_ratio_rev_fy25 = loan_amt_cny / (D("43225000000")) * D("100")
# 14A 0.1% 阈值 ~ 2,115万；5% 阈值 ~ 10.57 亿；0.1% < max ratio < 5% -> 仅公告豁免独立股东批准
check("100M loan asset ratio in (0.1%, 5%)", D("0.1") < loan_ratio_assets_26h1 < D("5"))
check("100M loan mcap ratio in (0.1%, 5%)", D("0.1") < loan_ratio_mcap_total < D("5"))
# 西安焰请 5.22 亿元累计贷款融资对照
yanqing_loan = D("522000000")
yanqing_ratio_assets_25ye = yanqing_loan / ASSETS_25YE * D("100")
check("Yanqing 522M loan asset ratio in (0.1%, 5%)", D("0.1") < yanqing_ratio_assets_25ye < D("5"))

# 30 天利息估算（假设 1M HIBOR 2.0% / 3.0% / 4.0%，仅作条件示例）
loan_30d_interest_examples = {
    f"HIBOR_{r}%": str((loan_amt_cny * (D(r) / D("100") + D("0.006")) * D("30") / D("365") / D("10000")).quantize(D("0.01")))
    for r in ("2.0", "3.0", "4.0")
}

# =====================================================================
# 输出 JSON 底稿
# =====================================================================
out = {
    "meta": {
        "chapter": "第五章｜实控人治理危机、家族减持悬顶与百亿关联生态审计",
        "stock": "06862.HK 海底捞国际控股有限公司",
        "date": "2026-12-20",
        "valuation_anchor_date": "2026-12-18",
        "close_hkd": str(CLOSE_HKD),
        "fx_hkdcny": str(FX_HKDCNY),
        "close_cny": str(CLOSE_CNY.quantize(D("0.0001"))),
        "total_shares": int(TOTAL_SHARES),
        "trust_shares": int(TRUST_SHARES),
        "eff_shares": int(EFF_SHARES),
        "mcap_total_hkd_yi": str((MCAP_TOTAL_HKD / YI).quantize(D("0.01"))),
        "mcap_total_cny_yi": str((MCAP_TOTAL_CNY / YI).quantize(D("0.01"))),
        "mcap_eff_hkd_yi": str((MCAP_EFF_HKD / YI).quantize(D("0.01"))),
        "mcap_eff_cny_yi": str((MCAP_EFF_CNY / YI).quantize(D("0.01"))),
        "ttm_np_cny_yi": str((TTM_NP_CNY / YI).quantize(D("0.01"))),
        "ttm_pe_eff": str(TTM_PE_EFF.quantize(D("0.01"))),
        "disclaimer": "仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "new_sources_pdfs": new_pdfs,
    "shareholding_and_buyback_room": {
        "zy_np": int(zy_np),
        "sp_np_pre": int(sp_np_pre),
        "sp_np_sell": int(sp_np_sell),
        "sp_np_post": int(sp_np_post),
        "syh_np": int(syh_np),
        "lhy_np": int(lhy_np),
        "ubs_trustees_post": int(ubs_trustees_post),
        "zy_sp_egm": int(zy_sp_egm),
        "zy_sp_sdi": int(zy_sp_sdi),
        "zy_sp_diff_unvested": int(zy_award_unvested),
        "syh_lhy_egm": int(syh_lhy_egm),
        "syh_lhy_sdi": int(syh_lhy_sdi),
        "syh_lhy_diff_pending": int(syh_lhy_diff),
        "zy_buy_202605_hkd_yi": str((zy_buy_hkd / YI).quantize(D("0.02"))),
        "sp_sell_202609_hkd_yi": str((sp_sell_hkd / YI).quantize(D("0.02"))),
        "sell_to_buy_ratio": str(sell_buy_ratio.quantize(D("0.01"))),
        "sp_sell_disc_vs_20260908_close_pct": str((sp_sell_disc_vs_prev * 100).quantize(D("0.01"))),
        "sp_sold_extra_div_captured_hkd_yi": str(sp_sold_extra_div_hkd_yi.quantize(D("0.03"))),
        "sp_sold_extra_div_captured_cny_yi": str(sp_sold_extra_div_cny_yi.quantize(D("0.03"))),
        "overhang_shares": int(overhang_shares),
        "overhang_pct_total": str((overhang_pct_total * 100).quantize(D("0.01"))),
        "overhang_pct_of_free_float": str((overhang_to_float * 100).quantize(D("0.01"))),
        "overhang_hkd_yi": str(overhang_hkd_yi.quantize(D("0.01"))),
        "overhang_days_at_adv60": str(overhang_days_adv60.quantize(D("0.1"))),
        "public_float_shares": int(public_float_shares),
        "public_float_pct": str((public_float_pct * 100).quantize(D("0.01"))),
        "min_public_float_waiver_pct": "15.00",
        "x_max_repurchase_shares_under_15pct_pf": x_max_pf,
        "x_max_repurchase_hkd_yi": str((D(x_max_pf) * CLOSE_HKD / YI).quantize(D("0.01"))),
        "agm_10pct_mandate_shares": mandate_10pct,
        "agm_10pct_mandate_hkd_yi": str((D(mandate_10pct) * CLOSE_HKD / YI).quantize(D("0.01"))),
    },
    "ccass_and_sdi_forensics": {
        "hdl_sdi_2025_2026_count": len(sdi_j["hdl_sdi_records"]),
        "hdl_sdi_post_20260909_count": sdi_j["hdl_post_20260909_count"],
        "non_ccass_shares_20261218": non_ccass_1218,
        "b01161_key_deltas": {
            "20260907_to_20260911": b_0907 - b_0911,
            "20261015_to_20261210_pre_egm": b_1015 - b_1210,
            "20261210_to_20261218_post_egm": b_1210 - b_1218,
            "20261215_to_20261218_t3_window": b_drop_t3_window,
            "20261015_to_20261218_total": b_1015 - b_1218,
            "20260907_to_20261218_total": b_0907 - b_1218,
        },
        "silent_sell_thresholds": silent_thresholds,
        "series_18_dates": ccass_summary,
    },
    "board_remuneration_and_voting": {
        "directors_emoluments_rmb_k": remun_k,
        "fy25_zy_share_of_board_pct": str((zy_pay_share_board_fy25 * 100).quantize(D("0.01"))),
        "fy25_board_total_pct_of_fy25_np": str((board_pay_pct_np_fy25 * 100).quantize(D("0.01"))),
        "agm_votes_implied_indep_against": agm_votes,
        "egm_turnout": {
            "hdl_20261210_r1_r2_r4_eligible": 1813009592,
            "hdl_20261210_r3_eligible": 2880093970,
            "hdl_20261210_voted_total": int(hdl_egm_r1_voted),
            "hdl_20261210_r1_turnout_pct": str(hdl_egm_r1_turnout.quantize(D("0.01"))),
            "hdl_20261210_r3_turnout_pct": str(hdl_egm_r3_turnout.quantize(D("0.01"))),
            "yh_20261215_total_shares": 1036700000,
            "yh_20261215_indep_eligible": int(yh_egm_eligible),
            "yh_20261215_voted": 199529850,
            "yh_20261215_turnout_total_pct": str(yh_egm_turnout_total.quantize(D("0.01"))),
            "yh_20261215_turnout_indep_pct": str(yh_egm_turnout_indep.quantize(D("0.01"))),
        },
    },
    "share_schemes_2025": {
        "trust_open_2025": int(trust_open_25),
        "trust_vested_2025": int(trust_vested_25),
        "trust_bought_202509": int(trust_bought_25),
        "trust_bought_202509_rmb_k": 50207,
        "trust_bought_202509_hkd_k": 54890,
        "trust_close_2025_and_26h1": int(trust_close_25),
        "sbp_expense_fy24_k": 1368,
        "sbp_expense_fy25_k": 54825,
        "sbp_expense_26h1_k": 1040,
        "scheme_2025_limit": 278700000,
        "scheme_2025_remaining_grantable": 277049000,
    },
    "cct_ecosystem_and_yihai_cross_check": {
        "history_and_utilization_rmb_k": cct_util,
        "proposed_caps_2027_2029_rmb_k": caps_27_29_k,
        "proposed_cap_totals_rmb_k": cap_totals_k,
        "fy25_actual_total_rmb_k": fy25_cct_total_k,
        "shuyun_fy29_cap_over_fy25_actual_x": str(shuyun_cap29_vs_fy25.quantize(D("0.01"))),
        "yihai_rp_reconciliation_rmb_k": yh_rp_reconcile,
        "yihai_26h1_rp_yoy_pct": str(yh_26h1_rp_yoy.quantize(D("0.01"))),
        "yihai_gm_comparison": yh_gm_table,
    },
    "incentive_alignment_and_markup_sensitivity": {
        "cross_entity_incentive_per_1yi": cross_entity_incentive,
        "markup_erosion_matrix": markup_matrix,
        "zy_sp_dividends_fy24_26h1_cny_yi": {
            "FY24": str(zy_sp_div_fy24_yi.quantize(D("0.01"))),
            "FY25": str(zy_sp_div_fy25_yi.quantize(D("0.01"))),
            "26H1": str(zy_sp_div_26h1_yi.quantize(D("0.01"))),
            "sum_25y": str(zy_sp_div_25y_yi.quantize(D("0.01"))),
            "cct_actual_25y_sum": str(cct_25y_total_yi.quantize(D("0.01"))),
            "div_to_cct_ratio_25y": str(div_to_cct_ratio_25y.quantize(D("0.02"))),
        },
    },
    "connected_loans_14a": {
        "assets_26h1_rmb_k": int(ASSETS_26H1 / K),
        "assets_25ye_rmb_k": int(ASSETS_25YE / K),
        "zy_100m_loan_20261012": {
            "amount_cny_yi": "1.00",
            "asset_ratio_26h1_pct": str(loan_ratio_assets_26h1.quantize(D("0.02"))),
            "asset_ratio_25ye_pct": str(loan_ratio_assets_25ye.quantize(D("0.02"))),
            "mcap_ratio_total_pct": str(loan_ratio_mcap_total.quantize(D("0.02"))),
            "rev_ratio_fy25_pct": str(loan_ratio_rev_fy25.quantize(D("0.02"))),
            "interest_30d_rmb_wan_examples": loan_30d_interest_examples,
        },
        "xian_yanqing_522m_loan_2024": {
            "amount_cny_yi": "5.22",
            "hdl_stake_pct": "70.5%",
            "exec_directors_personal_stake_pct": "22.5%",
            "asset_ratio_25ye_pct": str(yanqing_ratio_assets_25ye.quantize(D("0.02"))),
        },
    },
    "summary": {
        "total_checks": len(checks),
        "passed": len(checks) - len(failed),
        "failed": len(failed),
        "failed_details": failed,
    },
}

out_path = ROOT / "海底捞_第五章治理与关联生态_20261220.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Checks: {len(checks)} | Passed: {len(checks)-len(failed)} | Failed: {len(failed)}")
if failed:
    for f in failed:
        print("FAIL:", f)
    raise SystemExit(1)
print("Saved:", out_path)
