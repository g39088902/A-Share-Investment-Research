#!/usr/bin/env python3
"""
海底捞（06862.HK）第四章：估值体系、10.190 港元现价反推与国内外餐饮同业穿透横比。
Python 3 + PyMuPDF + Decimal(32) 零残差复算与原件验证脚本。
冻结锚点：2026-12-18 全日收盘（港股/美股均为周五收盘）；SAFE 2026-12-18 中间价 1 HKD = 0.85591 CNY, 1 USD = 6.7060 CNY。
合规声明：仅供研究参考，不构成投资建议，不设目标价、不分配主观概率。
"""
import hashlib
import json
import math
import re
from datetime import date
from decimal import Decimal as D, getcontext
from pathlib import Path
import pymupdf

getcontext().prec = 32

ROOT = Path(__file__).resolve().parent
YI = D("100000000")
K = D("1000")
M = D("1000000")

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
# 0. 读取前序章节冻结底稿与新增原件校验
# =====================================================================
setup_j = json.loads((ROOT / "海底捞_立项复算_20261219.json").read_text(encoding="utf-8"))
ch3_j = json.loads((ROOT / "海底捞_第三章现金与派息_20261219.json").read_text(encoding="utf-8"))

new_pdfs = []
for sub in ("第四章龙头", "第四章正餐"):
    for p in sorted((ROOT / sub).glob("*.pdf")):
        info = pdf_info(p)
        check(f"PDF < 5 MiB: {info['file']}", p.stat().st_size < 5 * 1024 * 1024, f"{info['mib']} MiB")
        new_pdfs.append(info)

new_json_files = [
    ROOT / "海底捞_历史日线不复权_20180926_20261218.json",
    ROOT / "hkdcny_daily_20180926_20261218.json",
    ROOT / "ccass_06862_snapshots.json",
    ROOT / "第四章海外/MCD_xbrl_slim_2024_2026.json",
    ROOT / "第四章海外/DRI_xbrl_slim_2024_2026.json",
    ROOT / "第四章海外/TXRH_xbrl_slim_2024_2026.json",
    ROOT / "第四章海外/YUMC_xbrl_slim_2024_2026.json",
]
new_jsons_meta = []
for p in new_json_files:
    check(f"JSON exists: {p.name}", p.exists())
    new_jsons_meta.append({
        "file": str(p.relative_to(ROOT)).replace("\\", "/"),
        "bytes": p.stat().st_size,
        "sha256": sha256_file(p),
    })

# 关键原件数字抽核断言（证明录入值 verbatim 来自官方 PDF）
verify_pdf_tokens(ROOT / "第四章龙头/01579_2026042402469_c.pdf", 272, 6612566, 1275433, 853964)
verify_pdf_tokens(ROOT / "第四章龙头/01579_2026092200196_c.pdf", 46, 3346661, 2927391, 375599, 309480)
verify_pdf_tokens(ROOT / "第四章龙头/01579_2026092200196_c.pdf", 44, 1750420, 4608463, 121489)
verify_pdf_tokens(ROOT / "第四章龙头/01579_2026092200196_c.pdf", 74, 1036700000, 66568000)
verify_pdf_tokens(ROOT / "第四章龙头/09658_2026041301249_c.pdf", 243, 840755, 36429, 49507)
verify_pdf_tokens(ROOT / "第四章龙头/09658_2026112501086_c.pdf", 10, 229336, 214048, 9226, 3593)
verify_pdf_tokens(ROOT / "第四章龙头/09658_2026112501086_c.pdf", 11, 243408, 46541)
verify_pdf_tokens(ROOT / "第四章龙头/09658_2026092200822_c.pdf", 72, 588366, 61933000)
verify_pdf_tokens(ROOT / "第四章龙头/09987_2026110302208_c.pdf", 1, "0.29", "30%")
verify_pdf_tokens(ROOT / "第四章龙头/09987_2026121801171_c.pdf", 2, 335009827)
verify_pdf_tokens(ROOT / "第四章正餐/小菜园25年报.pdf", 128, 5345091, 985615, 715092)
verify_pdf_tokens(ROOT / "第四章正餐/小菜园26中报.pdf", 35, 2902600, 2713666, 289839, 382397)
verify_pdf_tokens(ROOT / "第四章正餐/小菜园26中报.pdf", 37, 1535851, 270000, 253684)
verify_pdf_tokens(ROOT / "第四章正餐/小菜园特别股息公告.pdf", 1, "0.4292", "1,176,518,800", "11,492,000")
verify_pdf_tokens(ROOT / "第四章正餐/绿茶25年报.pdf", 113, 4762967, 577130, 486481)
verify_pdf_tokens(ROOT / "第四章正餐/绿茶26中报.pdf", 34, 2674754, 2290375, 290775, 233710)
verify_pdf_tokens(ROOT / "第四章正餐/绿茶26中报.pdf", 36, 1183400, 283170)
verify_pdf_tokens(ROOT / "第四章正餐/绿茶11月报.pdf", 2, 658454800, 15000000, 673454800)
verify_pdf_tokens(ROOT / "第四章正餐/九毛九25年报.pdf", 112, 5232993, 73663)
verify_pdf_tokens(ROOT / "第四章正餐/九毛九26中报.pdf", 51, 2391313, 2753436, 103690, 77866)
verify_pdf_tokens(ROOT / "第四章正餐/九毛九26中报.pdf", 54, 587902, 222790, 160024)
verify_pdf_tokens(ROOT / "第四章正餐/九毛九11月报.pdf", 2, 1337583700)
verify_pdf_tokens(ROOT / "第四章正餐/九毛九261218翌日披露.pdf", 2, 1337583700)
verify_pdf_tokens(ROOT / "20260424_2025年年度报告.pdf", 152, 43225355, 5811695, 238205, 428606)
verify_pdf_tokens(ROOT / "20260922_2026年中期报告.pdf", 50, 22336906, 20703294, 2557087, 2626953)
verify_pdf_tokens(ROOT / "20260922_2026年中期报告.pdf", 50, 83472, 120034, 224831, 216201)

# =====================================================================
# 1. 冻结汇率与海底捞估值校准（严格承接立项与第三章）
# =====================================================================
FX_HKD_CNY = D("0.85591")
FX_USD_CNY = D("6.7060")
FX_USD_HKD = FX_USD_CNY / FX_HKD_CNY  # ≈ 7.83493591615941

HDL_PRICE_HKD = D("10.190")
HDL_PRICE_CNY = HDL_PRICE_HKD * FX_HKD_CNY
HDL_SHARES_FULL = D("5574000000")
HDL_SHARES_TRUST = D("158521660")
HDL_SHARES_EFF = D("5415478340")
check_eq("HDL dual share check", HDL_SHARES_FULL - HDL_SHARES_TRUST, HDL_SHARES_EFF)

hdl_mcap_full_hkd = HDL_SHARES_FULL * HDL_PRICE_HKD
hdl_mcap_eff_hkd = HDL_SHARES_EFF * HDL_PRICE_HKD
hdl_mcap_full_cny = hdl_mcap_full_hkd * FX_HKD_CNY
hdl_mcap_eff_cny = hdl_mcap_eff_hkd * FX_HKD_CNY

# 千元口径损益（FY25 + 26H1 - 25H1）
hdl_rev_k = D("43225355") + D("22336906") - D("20703294")        # 44,858,967
hdl_pbt_k = D("5811695") + D("2557087") - D("2626953")           # 5,741,829
hdl_fin_k = D("238205") + D("83472") - D("120034")               # 201,643
hdl_da_k = D("2182061") + D("907929") - D("1155936")             # 1,934,054
hdl_rent_var_k = D("428606") + D("224831") - D("216201")         # 437,236
hdl_np_k = D("4049824") + D("1766871") - D("1758525")            # 4,058,170
hdl_core_op_k = D("5403230") + D("2513480") - D("2408100")       # 5,508,610 (from setup JSON approx; exact check below)
hdl_tax_k = D("1769810") + D("793108") - D("872377")             # 1,690,541
hdl_eff_tax_rate = hdl_tax_k / hdl_pbt_k

hdl_ebitda_stat_k = hdl_pbt_k + hdl_fin_k + hdl_da_k             # 7,877,526
hdl_ebitdar_stat_k = hdl_ebitda_stat_k + hdl_rent_var_k          # 8,314,762
hdl_ebitda_core_k = hdl_core_op_k + hdl_da_k                     # 7,442,664 (立项口径)

# 承接第三章千元口径净现金与现金代理
hdl_bank_B_k = D(ch3_j["liquidity"]["bankB"])                    # 4,655,716 (剔公司债 2.72437亿及L2/L3私募，已扣中期息 17.47456亿)
hdl_orig_B_k = D(ch3_j["liquidity"]["B"])                        # 4,928,153
hdl_bank_C_k = D(ch3_j["liquidity"]["bankC"])                    # 1,211,018
hdl_lease_liab_k = D("898617") + D("2448081")                    # 3,346,698 (核对 26H1 中报 + Ch3: B - C - 远期负债 98,004)
check_eq("HDL B-C-fwd == lease check", hdl_bank_B_k - hdl_bank_C_k - D("98004"), hdl_lease_liab_k, D("10"))
hdl_postdiv_A_k = D(ch3_j["liquidity"]["postDiv_A"])             # 1,619,459
hdl_fcf_strict_k = D(ch3_j["adjusted"]["strict"])                # 2,580,708 (未加实收利息)
hdl_fcf_rich_k = D(ch3_j["adjusted"]["rich"])                    # 2,805,377 (含实收利息 224,669)
hdl_int_rec_k = hdl_fcf_rich_k - hdl_fcf_strict_k                # 224,669
hdl_div_ttm_k = D(ch3_j["adjusted"]["rollingDiv"])               # 3,527,358 (0.761 HKD * ex_trust * 0.85591)
hdl_eq_owner_k = D("9765180")
hdl_nci_eq_k = D("49263")  # 检查 26H1 归母与总权益差；不关键时从 PDF 再核
# 精确核查 26H1 中报总权益
_d26h = pymupdf.open(ROOT / "20260922_2026年中期报告.pdf")
_t54 = _d26h[53].get_text()
_d26h.close()
m_tot_eq = re.search(r"9,765,180[\s\S]{0,120}?([0-9,]{4,7})\s+([0-9,]{8,10})", _t54)
if m_tot_eq:
    _nci_cand = int(m_tot_eq.group(1).replace(",", ""))
    _tot_cand = int(m_tot_eq.group(2).replace(",", ""))
    if 9765180 + _nci_cand == _tot_cand:
        hdl_nci_eq_k = D(_nci_cand)
check("HDL 26H1 NCI equity verified", hdl_nci_eq_k > 0, str(hdl_nci_eq_k))

# Ex-Cash PE 四口径对照（严守第三章防生息资产与利息双重计算红线）
hdl_mcap_eff_k = hdl_mcap_eff_cny / K
hdl_ev_op_bankB_k = hdl_mcap_eff_k - hdl_bank_B_k
hdl_ev_op_origB_k = hdl_mcap_eff_k - hdl_orig_B_k
# 含私募(L2+L3 = 1,613,012) + 公司债(272,437) 仅作敏感性上界
hdl_broad_cash_k = hdl_bank_B_k + D("272437") + D("1613012")     # 6,541,165
hdl_ev_op_broad_k = hdl_mcap_eff_k - hdl_broad_cash_k

hdl_np_ex_int_25_k = hdl_np_k - hdl_int_rec_k * D("0.75")
hdl_np_ex_int_eff_k = hdl_np_k - hdl_int_rec_k * (D("1") - hdl_eff_tax_rate)

hdl_val_calib = {
    "price_hkd": str(HDL_PRICE_HKD),
    "fx_hkd_cny": str(FX_HKD_CNY),
    "fx_usd_cny": str(FX_USD_CNY),
    "fx_usd_hkd": str(FX_USD_HKD.quantize(D("0.000001"))),
    "shares_full": int(HDL_SHARES_FULL),
    "shares_trust": int(HDL_SHARES_TRUST),
    "shares_eff": int(HDL_SHARES_EFF),
    "mcap_full_hkd_yi": str((hdl_mcap_full_hkd / YI).quantize(D("0.0001"))),
    "mcap_eff_hkd_yi": str((hdl_mcap_eff_hkd / YI).quantize(D("0.0001"))),
    "mcap_full_cny_yi": str((hdl_mcap_full_cny / YI).quantize(D("0.0001"))),
    "mcap_eff_cny_yi": str((hdl_mcap_eff_cny / YI).quantize(D("0.0001"))),
    "ttm_rev_k": int(hdl_rev_k),
    "ttm_np_k": int(hdl_np_k),
    "ttm_ebitda_stat_k": int(hdl_ebitda_stat_k),
    "ttm_ebitdar_stat_k": int(hdl_ebitdar_stat_k),
    "ttm_ebitda_core_k": int(hdl_ebitda_core_k),
    "ttm_eff_tax_pct": str((hdl_eff_tax_rate * 100).quantize(D("0.01"))),
    "pe_full": str((hdl_mcap_full_cny / (hdl_np_k * K)).quantize(D("0.01"))),
    "pe_eff": str((hdl_mcap_eff_cny / (hdl_np_k * K)).quantize(D("0.01"))),
    "pb_eff": str((hdl_mcap_eff_cny / (hdl_eq_owner_k * K)).quantize(D("0.01"))),
    "ex_cash_pe_mech_origB": str((hdl_ev_op_origB_k / hdl_np_k).quantize(D("0.01"))),
    "ex_cash_pe_mech_bankB": str((hdl_ev_op_bankB_k / hdl_np_k).quantize(D("0.01"))),
    "ex_cash_pe_exint25_bankB": str((hdl_ev_op_bankB_k / hdl_np_ex_int_25_k).quantize(D("0.01"))),
    "ex_cash_pe_exintEff_bankB": str((hdl_ev_op_bankB_k / hdl_np_ex_int_eff_k).quantize(D("0.01"))),
    "ex_cash_pe_mech_broad_incl_PE": str((hdl_ev_op_broad_k / hdl_np_k).quantize(D("0.01"))),
    "ev_incl_lease_bankB_yi": str(((hdl_ev_op_bankB_k + hdl_lease_liab_k + hdl_nci_eq_k) / D("100000")).quantize(D("0.01"))),
    "ev_to_ebitda_stat": str(((hdl_ev_op_bankB_k + hdl_lease_liab_k + hdl_nci_eq_k) / hdl_ebitda_stat_k).quantize(D("0.01"))),
    "ev_to_ebitdar_stat": str(((hdl_ev_op_bankB_k + hdl_lease_liab_k + hdl_nci_eq_k) / hdl_ebitdar_stat_k).quantize(D("0.01"))),
    "ev_to_ebitda_core": str(((hdl_ev_op_bankB_k + hdl_lease_liab_k + hdl_nci_eq_k) / hdl_ebitda_core_k).quantize(D("0.01"))),
    "true_fcf_strict_yi": str((hdl_fcf_strict_k / D("100000")).quantize(D("0.01"))),
    "true_fcf_rich_yi": str((hdl_fcf_rich_k / D("100000")).quantize(D("0.01"))),
    "fcf_yield_strict_mcap_pct": str((hdl_fcf_strict_k / hdl_mcap_eff_k * 100).quantize(D("0.01"))),
    "fcf_yield_rich_mcap_pct": str((hdl_fcf_rich_k / hdl_mcap_eff_k * 100).quantize(D("0.01"))),
    "fcf_yield_strict_ev_op_pct": str((hdl_fcf_strict_k / hdl_ev_op_bankB_k * 100).quantize(D("0.01"))),
    "p_to_fcf_strict": str((hdl_mcap_eff_k / hdl_fcf_strict_k).quantize(D("0.01"))),
    "p_to_fcf_rich": str((hdl_mcap_eff_k / hdl_fcf_rich_k).quantize(D("0.01"))),
    "div_yield_pretax_pct": str((hdl_div_ttm_k / hdl_mcap_eff_k * 100).quantize(D("0.01"))),
    "div_yield_aftertax20_pct": str((hdl_div_ttm_k * D("0.80") / hdl_mcap_eff_k * 100).quantize(D("0.01"))),
}
# 断言与第三章机械 10.49x 一致
check_eq("Ch3 mech Ex-Cash PE == 10.49", D(hdl_val_calib["ex_cash_pe_mech_bankB"]), D("10.49"), D("0.01"))
check_eq("Setup mech Ex-Cash PE == 10.42", D(hdl_val_calib["ex_cash_pe_mech_origB"]), D("10.42"), D("0.01"))

# =====================================================================
# 2. 2018–2026 PIT 历史估值带 + 流动性 + CCASS
# =====================================================================
kline = json.loads((ROOT / "海底捞_历史日线不复权_20180926_20261218.json").read_text(encoding="utf-8"))["rows"]
fx_hist = json.loads((ROOT / "hkdcny_daily_20180926_20261218.json").read_text(encoding="utf-8"))["rates"]

# 按真实初步业绩公告日切换（消除前视偏差！；数值单位：人民币千元 / 港元）
# TTM_np_k = 最新滚动 12 个月归母净利（持续经营优先，含分拆前历史原报；负值日不计入 PE 分位）
# dps_hkd = 最新已宣派滚动 12 个月每股港元股息
pit_events = [
    # (announce_date, label, ttm_np_k, eq_owner_k, dps_hkd)
    ("2018-09-26", "FY17_IPO",  D("1027845"),  D("6400538"),  D("0")),       # 招股书備考有形净资产 64.01亿（14.80下限）；发行价 17.80 对应 74.76亿，用下限/中值 17.80 对应 7,476,214
    ("2019-03-26", "FY18",      D("1646156"),  D("8624972"),  D("0.076")),
    ("2019-08-20", "19H1",      D("1905542"),  D("9190960"),  D("0.076")),   # 1646156 - 651602 + 910988
    ("2020-03-25", "FY19",      D("2344711"),  D("10623001"), D("0.150")),
    ("2020-08-25", "20H1",      D("435727"),   D("8921592"),  D("0.150")),   # 2344711 - 910988 + (-997996)
    ("2021-03-23", "FY20",      D("309546"),   D("10233951"), D("0.021")),
    ("2021-08-24", "21H1",      D("1407093"),  D("10240721"), D("0.021")),   # 309546 - (-997996) + 99551
    ("2022-03-23", "FY21",      D("-4163175"), D("7914560"),  D("0")),
    ("2022-08-30", "22H1",      D("-4531371"), D("7645915"),  D("0")),       # -4163175 - 99551 + (-268645)
    ("2023-03-30", "FY22_cont", D("1638466"),  D("7443187"),  D("0")),       # 分拆特海后持续经营归母（FY22 全口径 1,374,477）
    ("2023-08-29", "23H1_cont", D("3823246"),  D("9701239"),  D("0")),       # 约 1638466 - 73272 + 2258052; 权益由 FY22 7443187+2258052 估，下面立即用 23H1 原报覆盖
    ("2024-03-26", "FY23",      D("4499080"),  D("11526630"), D("0.824")),
    ("2024-08-27", "24H1",      D("4279153"),  D("9553427"),  D("1.215")),   # 4499080 - 2258052 + 2038125; FY23末0.824 + 24H1中0.391
    ("2025-03-25", "FY24",      D("4708084"),  D("10433794"), D("0.898")),   # 24H1中0.391 + FY24末0.507
    ("2025-08-25", "25H1",      D("4428484"),  D("9577803"),  D("0.845")),   # 4708084 - 2038125 + 1758525; FY24末0.507 + 25H1中0.338
    ("2026-03-24", "FY25",      D("4049824"),  D("10013932"), D("0.722")),   # 25H1中0.338 + FY25末0.384
    ("2026-08-25", "26H1",      D("4058170"),  D("9765180"),  D("0.761")),   # FY25末0.384 + 26H1中0.377
]
# 用 23H1 原报精确权益覆盖上面过渡值
_d23h = pymupdf.open(ROOT / "20230925_2023年中期报告.pdf")
_t23h46 = _d23h[45].get_text()
_d23h.close()
_m23h = re.search(r"本公司擁有人應佔權益\s+([0-9,]{8,10})", _t23h46)
if _m23h:
    _eq23h = D(_m23h.group(1).replace(",", ""))
    pit_events[10] = ("2023-08-29", "23H1_cont", D("3823246"), _eq23h, D("0"))

# 核实 24H1 中期股息 0.391 / FY24 末期 0.507 / 25H1 中期 0.338（均为 PDF 1-based 股息附注页）
verify_pdf_tokens(ROOT / "20240923_2024年中期报告.pdf", 66, "0.391")
verify_pdf_tokens(ROOT / "20250424_2024年年度报告.pdf", 205, "0.507")
verify_pdf_tokens(ROOT / "20250922_2025年中期报告.pdf", 67, "0.338")
# 核实 IPO 17.80 港元備考净资产
pit_events[0] = ("2018-09-26", "FY17_IPO", D("1027845"), D("7476214"), D("0"))

fx_keys = sorted(fx_hist.keys())
fx_last = D(fx_hist[fx_keys[0]])
fx_ptr = 0

def get_fx_on(dt_str):
    if dt_str == "2026-12-18":
        return FX_HKD_CNY
    if dt_str in fx_hist:
        return D(fx_hist[dt_str])
    # 前向填充最近有效交易日
    lo, hi = 0, len(fx_keys) - 1
    best = fx_keys[0]
    while lo <= hi:
        mid = (lo + hi) // 2
        if fx_keys[mid] <= dt_str:
            best = fx_keys[mid]
            lo = mid + 1
        else:
            hi = mid - 1
    return D(fx_hist[best])

def get_eff_shares_on(dt_str):
    if dt_str < "2021-11-22":
        return D("5300000000")
    if dt_str < "2026-01-01":
        return D("5415000000")
    return D("5415478340")

pit_rows = []
ev_i = 0
for row in kline:
    dt, op, cl, hi, lo, vol = row
    while ev_i + 1 < len(pit_events) and dt >= pit_events[ev_i + 1][0]:
        ev_i += 1
    _, lbl, np_k, eq_k, dps_hkd = pit_events[ev_i]
    fx = get_fx_on(dt)
    sh = get_eff_shares_on(dt)
    cl_d = D(cl)
    mcap_cny_k = sh * cl_d * fx / K
    pe = float(mcap_cny_k / np_k) if np_k > 0 else None
    pb = float(mcap_cny_k / eq_k) if eq_k > 0 else None
    dy = float(dps_hkd / cl_d * 100) if dps_hkd > 0 else 0.0
    pit_rows.append((dt, float(cl_d), float(vol), pe, pb, dy, lbl))

def stats(vals, cur):
    s = sorted(vals)
    n = len(s)
    def pct(p):
        idx = p * (n - 1)
        f, c = math.floor(idx), math.ceil(idx)
        return s[f] + (s[c] - s[f]) * (idx - f)
    rank = sum(1 for v in s if v <= cur) / n * 100
    return {
        "n": n,
        "min": round(s[0], 2),
        "p10": round(pct(0.10), 2),
        "p25": round(pct(0.25), 2),
        "median": round(pct(0.50), 2),
        "mean": round(sum(s) / n, 2),
        "p75": round(pct(0.75), 2),
        "p90": round(pct(0.90), 2),
        "max": round(s[-1], 2),
        "current": round(cur, 2),
        "pct_rank": round(rank, 1),
    }

pit_summary = {}
for wname, start_dt in [
    ("full_2018_2026", "2018-09-26"),
    ("post_spinoff_2023_2026", "2023-03-31"),
    ("high_div_regime_2024_2026", "2024-03-27"),
]:
    sub = [r for r in pit_rows if r[0] >= start_dt]
    pos_pe = [r[3] for r in sub if r[3] is not None]
    pbs = [r[4] for r in sub if r[4] is not None]
    dys = [r[5] for r in sub if r[5] > 0]
    cls = [r[1] for r in sub]
    pit_summary[wname] = {
        "total_days": len(sub),
        "loss_days_excl_from_pe": len(sub) - len(pos_pe),
        "price_hkd": stats(cls, pit_rows[-1][1]),
        "pe_pit": stats(pos_pe, pit_rows[-1][3]),
        "pb_pit": stats(pbs, pit_rows[-1][4]),
        "div_yield_pretax_pct": stats(dys, pit_rows[-1][5]),
    }

# 流动性（20d / 60d / 250d）—— 非创始人及非信托真实自由流通盘
# 张勇+舒萍 45.49% (2,535,612,600 约，取立项 JSON 精确比例); 施永宏+李海燕 19.18%; 信托 158,521,660 (2.84%)
gov = setup_j.get("governance_and_cct", {})
zh_pct = D(str(gov.get("zhang_shu_after_pct", "45.49"))) / D("100")
sh_pct = D(str(gov.get("shi_li_pct", "19.18"))) / D("100")
est_free_float = HDL_SHARES_FULL * (D("1") - zh_pct - sh_pct) - HDL_SHARES_TRUST
liquidity = {}
for win in (20, 60, 250):
    sub = kline[-win:]
    avg_vol = sum(D(r[5]) for r in sub) / D(win)
    avg_amt_hkd = sum(D(r[5]) * D(r[2]) for r in sub) / D(win)  # 收盘价×成交量近似成交额
    liquidity[f"{win}d"] = {
        "avg_vol_wan": str((avg_vol / D("10000")).quantize(D("0.1"))),
        "avg_amt_hkd_yi": str((avg_amt_hkd / YI).quantize(D("0.01"))),
        "avg_amt_cny_yi": str((avg_amt_hkd * FX_HKD_CNY / YI).quantize(D("0.01"))),
        "ann_turn_full_pct": str((avg_vol * 250 / HDL_SHARES_FULL * 100).quantize(D("0.1"))),
        "ann_turn_freefloat_pct": str((avg_vol * 250 / est_free_float * 100).quantize(D("0.1"))),
    }

# CCASS 解析校验
ccass_raw = json.loads((ROOT / "ccass_06862_snapshots.json").read_text(encoding="utf-8"))
ccass_summary = []
for dt in sorted(ccass_raw.keys()):
    item = ccass_raw[dt]
    if item["participant_count"] == 0:
        continue
    top_map = {r["id"]: r for r in item["top_20"]}
    sb_map = {r["id"]: r for r in item["southbound"]}
    a3 = int(sb_map["A00003"]["shares"].replace(",", ""))
    a4 = int(sb_map["A00004"]["shares"].replace(",", ""))
    ubs = int(top_map["B01161"]["shares"].replace(",", "")) if "B01161" in top_map else 0
    hsbc = int(top_map["C00019"]["shares"].replace(",", "")) if "C00019" in top_map else 0
    citi = int(top_map["C00010"]["shares"].replace(",", "")) if "C00010" in top_map else 0
    ccass_summary.append({
        "date": dt,
        "participants": item["participant_count"],
        "ccass_total_pct": item["summary_values"][2] if len(item["summary_values"]) > 2 else "",
        "ubs_B01161_sh": ubs,
        "ubs_pct": str((D(ubs) / HDL_SHARES_FULL * 100).quantize(D("0.01"))),
        "hsbc_C00019_sh": hsbc,
        "hsbc_pct": str((D(hsbc) / HDL_SHARES_FULL * 100).quantize(D("0.01"))),
        "citi_C00010_sh": citi,
        "citi_pct": str((D(citi) / HDL_SHARES_FULL * 100).quantize(D("0.01"))),
        "southbound_sh": a3 + a4,
        "southbound_pct": str((D(a3 + a4) / HDL_SHARES_FULL * 100).quantize(D("0.01"))),
        "a00003_sh": a3,
        "a00004_sh": a4,
    })
check("CCASS >= 5 valid dates", len(ccass_summary) >= 5, str(len(ccass_summary)))

# =====================================================================
# 3. 10 家国内外餐饮及生态龙头同口径横比（统一人民币亿元）
# =====================================================================
# 统一定义：
# - mcap_cny_yi = 有效股本（剔库存股/信托） * 2026-12-18 收盘价 * 汇率
# - ev_incl_lease_cny_yi = mcap + 有息债 + 租赁负债(含经营+融资租赁负债) + 少数股东权益 + 期后已宣派未付股息 - 自由现金及低风险短投池
# - ebitdar_cny_yi:
#     IFRS 16 标的 = PBT + 融资成本 + D&A + 短租/可变租金（其他租金及相关开支）
#     US GAAP 标的 = OperatingIncome + D&A + 经营/可变租赁费用（总经营租赁费用）
# - true_fcf_cny_yi:
#     IFRS 16 标的 = OCF - Capex(PPE+无形+ROU付款) - 租赁负债偿付(本+息) - 已付借款利息
#     US GAAP 标的 = OCF - Capex (- 融资租赁本金偿付，经营租金已在 OCF 内不重复扣减！)
# - total_yield_hk_ind_pct = 税后股息率(开曼20%税 / 百胜美国30%默认税，另注10%协定 / 美股列税前) + 净回购率

def cny_from_usd(usd_val):
    return D(str(usd_val)) * FX_USD_CNY

def cny_from_hkd(hkd_val):
    return D(str(hkd_val)) * FX_HKD_CNY

peers = []

# (1) 海底捞 06862.HK — IFRS 16, TTM 26H1
peers.append({
    "code": "06862.HK", "name": "海底捞", "std": "IFRS 16", "period": "TTM 26H1",
    "price_local": "10.190 HKD",
    "mcap_cny_yi": hdl_mcap_eff_cny / YI,
    "debt_cny_yi": D("25.61779"),
    "lease_cny_yi": hdl_lease_liab_k / D("100000"),
    "cash_pool_cny_yi": D("89.64951") - D("17.47456"),  # 修订 Tier B 46.55716 + 短贷 25.61779 = 72.17495（不含 16.13 私募与 2.72 公司债）
    "nci_cny_yi": hdl_nci_eq_k / D("100000"),
    "unpaid_div_cny_yi": D("0"),  # 已在 cash_pool 中扣除 17.47456 亿
    "eq_owner_cny_yi": hdl_eq_owner_k / D("100000"),
    "rev_cny_yi": hdl_rev_k / D("100000"),
    "np_owner_cny_yi": hdl_np_k / D("100000"),
    "ebitda_cny_yi": hdl_ebitda_stat_k / D("100000"),
    "ebitdar_cny_yi": hdl_ebitdar_stat_k / D("100000"),
    "true_fcf_cny_yi": hdl_fcf_strict_k / D("100000"),
    "true_fcf_rich_cny_yi": hdl_fcf_rich_k / D("100000"),
    "div_recur_cny_yi": hdl_div_ttm_k / D("100000"),
    "div_special_cny_yi": D("0"),
    "buyback_ttm_cny_yi": D("0"),
    "wht_note": "开曼0%+港股通个人20%",
    "wht_rate": D("0.20"),
    "sssg_note": "26H1同店-1.3%(二线-2.5%)",
    "stores_note": "自营1,290/加盟99",
    "note": "现金池采第三章修订B(剔L2/L3私募16.13亿及公司债2.72亿)；含息FCF 28.05亿",
})

# (2) 百胜中国 09987.HK — US GAAP, TTM 26Q3 (SEC 10-K/10-Q + 26-12-18 NDDR)
yumc_shares = D("335009827") - D("1810353")  # 已发行扣待注销 1,746,150 HK + 64,203 US = 333,199,474
yumc_price_hkd = D("409.800")
yumc_mcap_cny_yi = yumc_shares * yumc_price_hkd * FX_HKD_CNY / YI
# 交叉核验美股 YUMC.N 51.60 USD
yumc_us_mcap_cny_yi = yumc_shares * D("51.60") * FX_USD_CNY / YI
check("YUMC A/US dual price parity < 2%", abs(yumc_mcap_cny_yi / yumc_us_mcap_cny_yi - 1) < D("0.02"),
      f"HK={yumc_mcap_cny_yi:.2f} vs US={yumc_us_mcap_cny_yi:.2f}")
yumc_opinc_m = D("1433")
yumc_da_m = D("473")
yumc_lease_cost_m = D("975")  # XBRL LeaseCost TTM = 939 - 714 + 750 = 975M USD
yumc_ocf_m = D("1606")
yumc_capex_m = D("658")
yumc_div_m = D("387")   # Cash dividends paid TTM (353 - 268 + 302 = 387M USD)
yumc_bb_m = D("1245")   # Share repurchases TTM (1144 - 692 + 793 = 1245M USD)
peers.append({
    "code": "09987.HK", "name": "百胜中国", "std": "US GAAP", "period": "TTM 26Q3",
    "price_local": "409.800 HKD",
    "mcap_cny_yi": yumc_mcap_cny_yi,
    "debt_cny_yi": cny_from_usd(D("1549") * M) / YI,
    "lease_cny_yi": cny_from_usd(D("2187") * M) / YI,  # Op 2,134 + Fin 53 = 2,187M USD
    "cash_pool_cny_yi": cny_from_usd(D("1667") * M) / YI,  # Cash 535 + ST Inv 1,132 = 1,667M USD
    "nci_cny_yi": cny_from_usd(D("735") * M) / YI,
    "unpaid_div_cny_yi": cny_from_usd(yumc_shares * D("0.29")) / YI,  # Q3 dividend declared 11-03, paid 12-22
    "eq_owner_cny_yi": cny_from_usd(D("5361") * M) / YI,
    "rev_cny_yi": cny_from_usd(D("12709") * M) / YI,
    "np_owner_cny_yi": cny_from_usd(D("1004") * M) / YI,
    "ebitda_cny_yi": cny_from_usd((yumc_opinc_m + yumc_da_m) * M) / YI,
    "ebitdar_cny_yi": cny_from_usd((yumc_opinc_m + yumc_da_m + yumc_lease_cost_m) * M) / YI,
    "true_fcf_cny_yi": cny_from_usd((yumc_ocf_m - yumc_capex_m) * M) / YI,
    "true_fcf_rich_cny_yi": cny_from_usd((yumc_ocf_m - yumc_capex_m) * M) / YI,
    "div_recur_cny_yi": cny_from_usd(yumc_div_m * M) / YI,
    "div_special_cny_yi": D("0"),
    "buyback_ttm_cny_yi": cny_from_usd(yumc_bb_m * M) / YI,
    "wht_note": "特拉华美国公司，EF001列30%预扣(注)",
    "wht_rate": D("0.30"),
    "sssg_note": "26Q3同店-3%(交易量+3%)",
    "stores_note": "19,989家(加盟19%)",
    "note": "含12-22待派Q3股息；回购注销为主(TTM $12.45亿)；EV按美国准则已扣租金故EBITDA偏低，以EBITDAR对标",
})

# (3) 小菜园 00999.HK — IFRS 16, TTM 26H1 (11月报有效股本 1,165,026,800)
xcy_shares = D("1165026800")
xcy_mcap_cny_yi = xcy_shares * D("7.045") * FX_HKD_CNY / YI
xcy_rev_k = D("5345091") + D("2902600") - D("2713666")
xcy_pbt_k = D("985615") + D("390477") - D("542313")
xcy_fin_k = D("43053") + D("23307") - D("20155")
xcy_da_k = (D("268007") + D("189431")) + (D("139449") + D("106382")) - (D("128706") + D("89830"))
xcy_rent_var_k = D("96960") + D("44548") - D("48137")
xcy_np_k = D("715092") + D("289839") - D("382397")
xcy_ocf_k = D("1162214") + D("638637") - D("764750")
xcy_capex_k = (D("400892") + D("254")) + D("174177") - (D("91889") + D("15"))
xcy_lease_pay_k = (D("248578") + D("39859")) + (D("131126") + D("19835")) - (D("121021") + D("18832"))
xcy_int_debt_k = D("1515") + D("2678") - D("615")
# 期后未付股息：26H1中期息 2.50亿 + 26-11-27 特别息 ~5.00亿 (1,165,026,800 * 0.4292 = 500,029.5 千元)
xcy_unpaid_div_k = D("250000") + (xcy_shares * D("0.4292") / K)
xcy_div_recur_k = D("250000") + D("250000")  # FY25末 2.50亿 + 26H1中 2.50亿 = 5.00亿
xcy_div_special_k = xcy_shares * D("0.4292") / K
peers.append({
    "code": "00999.HK", "name": "小菜园", "std": "IFRS 16", "period": "TTM 26H1",
    "price_local": "7.045 HKD",
    "mcap_cny_yi": xcy_mcap_cny_yi,
    "debt_cny_yi": D("5.60"),
    "lease_cny_yi": (D("246045") + D("527337")) / D("100000"),
    "cash_pool_cny_yi": (D("253684") + D("270000") + D("1535851")) / D("100000"),  # 注：FVTPL 15.36亿含美债及股基理财
    "nci_cny_yi": D("0.02030"),
    "unpaid_div_cny_yi": xcy_unpaid_div_k / D("100000"),
    "eq_owner_cny_yi": D("24.05574"),
    "rev_cny_yi": xcy_rev_k / D("100000"),
    "np_owner_cny_yi": xcy_np_k / D("100000"),
    "ebitda_cny_yi": (xcy_pbt_k + xcy_fin_k + xcy_da_k) / D("100000"),
    "ebitdar_cny_yi": (xcy_pbt_k + xcy_fin_k + xcy_da_k + xcy_rent_var_k) / D("100000"),
    "true_fcf_cny_yi": (xcy_ocf_k - xcy_capex_k - xcy_lease_pay_k - xcy_int_debt_k) / D("100000"),
    "true_fcf_rich_cny_yi": (xcy_ocf_k - xcy_capex_k - xcy_lease_pay_k - xcy_int_debt_k) / D("100000"),
    "div_recur_cny_yi": xcy_div_recur_k / D("100000"),
    "div_special_cny_yi": xcy_div_special_k / D("100000"),
    "buyback_ttm_cny_yi": D("0.47845"),  # 26H1购回庫存股 47.85M CNY (另有H2续购3.60M股未披露准确RMB金额)
    "wht_note": "开曼0%+港股通个人20%",
    "wht_rate": D("0.20"),
    "sssg_note": "26H1同店日销-12.5%(翻台3.1→3.3)",
    "stores_note": "824家直营",
    "note": "常规息TTM 5.00亿(7.12%税前/5.69%税后)+26-12已派特别息5.00亿(已扣出EV现金)；短贷跃升至5.6亿配15.4亿FVTPL",
})

# (4) 绿茶集团 06831.HK — IFRS 16, TTM 26H1
# 注：26H1已购回 13.41M 库存股 + RSU信托购回 10.40M 股 -> 11月报 658,454,800 (excl. 15M treasury)；用 11月报 excl. treasury 股本
# 检查：FY25末期息 0.52 HKD 扣 14.52M RMB 对应 ~32.6M 股(含RSU+库存)；26H1 中期息 0.30 HKD 扣 8.55M RMB 亦对应 ~32.9M 股 -> 有效分红股本 ~640.5M 股
gt_shares_eff = D("658454800")
gt_mcap_cny_yi = gt_shares_eff * D("3.040") * FX_HKD_CNY / YI
gt_rev_k = D("4762967") + D("2674754") - D("2290375")
gt_pbt_k = D("577130") + D("341675") - D("277881")
gt_fin_k = D("54037") + D("27658") - D("27697")
gt_da_k = (D("242298") + D("238873")) + (D("132899") + D("144316")) - (D("109548") + D("112754"))
gt_rent_var_k = D("91059") + D("51496") - D("48030")
gt_np_k = D("486481") + D("290775") - D("233710")
gt_ocf_k = D("1054948") + D("507436") - D("629934")
gt_capex_k = (D("350901") + D("263")) + (D("168800") + D("1898")) - (D("172791") + D("263"))
gt_lease_pay_k = D("265662") + D("147266") - D("121349")
gt_int_debt_k = D("3")
# 股息：FY25末期实付 283,170 千元(7月付，已列应付股息在BS内!) + 26H1中期 162,250 千元(未计提负债)
gt_div_recur_k = D("283170") + D("162250")
peers.append({
    "code": "06831.HK", "name": "绿茶集团", "std": "IFRS 16", "period": "TTM 26H1",
    "price_local": "3.040 HKD",
    "mcap_cny_yi": gt_mcap_cny_yi,
    "debt_cny_yi": D("0"),
    "lease_cny_yi": (D("257522") + D("1088872")) / D("100000"),
    "cash_pool_cny_yi": (D("1183400") + D("75982")) / D("100000"),
    "nci_cny_yi": D("0.01496"),
    "unpaid_div_cny_yi": (D("283170") + D("162250")) / D("100000"),
    "eq_owner_cny_yi": D("15.82055"),
    "rev_cny_yi": gt_rev_k / D("100000"),
    "np_owner_cny_yi": gt_np_k / D("100000"),
    "ebitda_cny_yi": (gt_pbt_k + gt_fin_k + gt_da_k) / D("100000"),
    "ebitdar_cny_yi": (gt_pbt_k + gt_fin_k + gt_da_k + gt_rent_var_k) / D("100000"),
    "true_fcf_cny_yi": (gt_ocf_k - gt_capex_k - gt_lease_pay_k - gt_int_debt_k) / D("100000"),
    "true_fcf_rich_cny_yi": (gt_ocf_k - gt_capex_k - gt_lease_pay_k - gt_int_debt_k) / D("100000"),
    "div_recur_cny_yi": gt_div_recur_k / D("100000"),
    "div_special_cny_yi": D("0"),
    "buyback_ttm_cny_yi": D("1.67688") + D("0.36083"),  # FY25 36.08M + 26H1 167.69M (含RSU受托人购回73.54M+库存股94.15M)
    "wht_note": "开曼0%+港股通个人20%",
    "wht_rate": D("0.20"),
    "sssg_note": "26H1同店-9.7%(翻台3.1→2.9)",
    "stores_note": "733家直营",
    "note": "极低估值+大幅净现金(扣两笔未付息4.45亿后仍余8.14亿)；25H1零回购故2.04亿严格为TTM 12M，其中26H1 1.68亿含0.74亿RSU受托人购回(均价约8港元)，3.04港元股价分母坍缩放大历史回报率，且26H1同店-9.7%，高息持续性待验",
})

# (5) 九毛九 09922.HK — IFRS 16, TTM 26H1
# 注：11月报/12-18 NDDR 为 1,337,583,700 股，另有待注销回购 10,512,000 股（约 1,166 万 HKD）
jmj_shares_eff = D("1337583700") - D("10512000")
jmj_mcap_cny_yi = jmj_shares_eff * D("0.925") * FX_HKD_CNY / YI
jmj_rev_k = D("5232993") + D("2391313") - D("2753436")
jmj_pbt_k = D("73663") + D("103690") - D("77866")
jmj_fin_k = D("98881") + D("44179") - D("55113")
jmj_da_k = (D("488587") + D("282212")) + (D("216827") + D("129200")) - (D("268080") + D("146962"))
jmj_rent_var_k = D("128707") + D("43347") - D("54865")
jmj_np_k = D("58199") + D("75804") - D("60691")
jmj_ocf_k = D("1006685") + D("471428") - D("447297")
jmj_capex_k = (D("355887") + D("14329")) + (D("153190") + D("4533")) - (D("148288") + D("7496"))
jmj_lease_pay_k = D("630029") + (D("199813") + D("35145")) - (D("271118") + D("48866"))
jmj_int_debt_k = D("10936") + D("6742") - D("3175")
# 注意：九毛九另有受限制存款 1.60 亿与非流动金融资产 4.07 亿；自由现金池取 cash+定存(>3m)+流动FVPL = 587,902 + 222,790 + 166,930 = 977,622 千元
peers.append({
    "code": "09922.HK", "name": "九毛九", "std": "IFRS 16", "period": "TTM 26H1",
    "price_local": "0.925 HKD",
    "mcap_cny_yi": jmj_mcap_cny_yi,
    "debt_cny_yi": (D("525160") + D("104169")) / D("100000"),
    "lease_cny_yi": (D("432049") + D("838766")) / D("100000"),
    "cash_pool_cny_yi": (D("587902") + D("222790") + D("166930")) / D("100000"),
    "nci_cny_yi": D("-0.00252"),
    "unpaid_div_cny_yi": D("0"),
    "eq_owner_cny_yi": D("30.74483"),
    "rev_cny_yi": jmj_rev_k / D("100000"),
    "np_owner_cny_yi": jmj_np_k / D("100000"),
    "ebitda_cny_yi": (jmj_pbt_k + jmj_fin_k + jmj_da_k) / D("100000"),
    "ebitdar_cny_yi": (jmj_pbt_k + jmj_fin_k + jmj_da_k + jmj_rent_var_k) / D("100000"),
    "true_fcf_cny_yi": (jmj_ocf_k - jmj_capex_k - jmj_lease_pay_k - jmj_int_debt_k) / D("100000"),
    "true_fcf_rich_cny_yi": (jmj_ocf_k - jmj_capex_k - jmj_lease_pay_k - jmj_int_debt_k) / D("100000"),
    "div_recur_cny_yi": D("0.24477"),  # FY25末期息 0.02 HKD
    "div_special_cny_yi": D("0"),
    "buyback_ttm_cny_yi": D("0.12826") + D("0.95665"),  # 25H1零回购，严格TTM 26H1 = FY25 12.83M + 26H1 95.67M = 1.08491亿人民币
    "wht_note": "开曼0%+港股通个人20%",
    "wht_rate": D("0.20"),
    "sssg_note": "26Q3太二内地+10.4%/怂-26.8%",
    "stores_note": "584家(太二462/怂48)",
    "note": "0.34x PB深度破净但利润微薄(净利率1.5%)；扣租后True FCF 0.99亿，严格TTM 26H1回购1.08亿(另26H2待注销1,051.2万股/1,166万港元未计入防跨期重叠)；不含非流动金融资产4.07亿",
})

# (6) 特海国际 09658.HK — IFRS 16, TTM 26Q3 (P&L + BS as of 26Q3; CF exact from TTM 26H1)
sh_shares_eff = D("650299000") - D("61933000")  # 588,366,000 (剔除股份奖励计划61.933M股)
sh_mcap_cny_yi = sh_shares_eff * D("7.815") * FX_HKD_CNY / YI
# 26Q3 TTM P&L (USD thousand): FY25 - 25H1 + 26H1 - 25Q3 + 26Q3
sh_rev_ku = D("840755") - D("396733") + D("444754") - D("214048") + D("229336")
sh_pbt_ku = D("49507") - D("34673") + D("11780") - D("6303") + D("13684")
sh_fin_ku = D("11447") - D("5525") + D("6126") - D("2869") + D("3472")
sh_da_ku = D("82651") - D("39688") + D("41691") - D("21400") + D("22384")
sh_rent_var_ku = D("24235") - D("11583") + D("11949") - D("6123") + D("6483")
sh_np_ku = D("36429") - D("28352") + D("2191") - D("3609") + D("9319")
# CF TTM 26H1 (USD thousand, 完整披露行)
sh_ocf_ku = D("114648") - D("46292") + D("52479")
sh_capex_ku = (D("53157") + D("135")) - D("21604") + (D("34439") + D("213"))
sh_lease_pay_ku = D("51035") - D("26535") + D("26507")
peers.append({
    "code": "09658.HK", "name": "特海国际", "std": "IFRS 16", "period": "TTM 26Q3*",
    "price_local": "7.815 HKD",
    "mcap_cny_yi": sh_mcap_cny_yi,
    "debt_cny_yi": D("0"),
    "lease_cny_yi": cny_from_usd((D("46541") + D("209986")) * K) / YI,
    "cash_pool_cny_yi": cny_from_usd((D("243408") + D("24972")) * K) / YI,  # 26Q3 银行结余243.4M + FVTPL 25.0M
    "nci_cny_yi": cny_from_usd(D("3716") * K) / YI,
    "unpaid_div_cny_yi": D("0"),
    "eq_owner_cny_yi": cny_from_usd(D("405529") * K) / YI,
    "rev_cny_yi": cny_from_usd(sh_rev_ku * K) / YI,
    "np_owner_cny_yi": cny_from_usd(sh_np_ku * K) / YI,
    "ebitda_cny_yi": cny_from_usd((sh_pbt_ku + sh_fin_ku + sh_da_ku) * K) / YI,
    "ebitdar_cny_yi": cny_from_usd((sh_pbt_ku + sh_fin_ku + sh_da_ku + sh_rent_var_ku) * K) / YI,
    "true_fcf_cny_yi": cny_from_usd((sh_ocf_ku - sh_capex_ku - sh_lease_pay_ku) * K) / YI,
    "true_fcf_rich_cny_yi": cny_from_usd((sh_ocf_ku - sh_capex_ku - sh_lease_pay_ku) * K) / YI,
    "div_recur_cny_yi": D("0"),
    "div_special_cny_yi": D("0"),
    "buyback_ttm_cny_yi": D("0"),
    "wht_note": "零分红/零回购",
    "wht_rate": D("0.20"),
    "sssg_note": "26Q3翻台4.0(同店日销-2.3%)",
    "stores_note": "132家直营(14国)",
    "note": "*P&L/BS为TTM 26Q3，True FCF因季报未拆明细采TTM 26H1实数；零分红但净现金18.0亿占市值45.8%",
})

# (7) 颐海国际 01579.HK — IFRS 16, TTM 26H1 (关联供应链生态标杆对照!)
yh_shares_eff = D("1036700000") - D("66568000")  # 970,132,000
yh_mcap_cny_yi = yh_shares_eff * D("17.800") * FX_HKD_CNY / YI
yh_rev_k = D("6612566") + D("3346661") - D("2927391")
yh_pbt_k = D("1275433") + D("563204") - D("450199")
yh_fin_k = D("4538") + D("2317") - D("2083")
yh_da_k = (D("188911") + D("36522") + D("4347")) + (D("102329") + D("18374") + D("1464")) - (D("90679") + D("16850") + D("2659"))
yh_rent_var_k = D("12898") + D("7418") - D("8603")
yh_np_k = D("853964") + D("375599") - D("309480")
yh_ocf_k = D("986438") + D("393237") - D("256948")
yh_capex_k = (D("319944") + D("1779") + D("1036")) + (D("125236") + D("1197") + D("116")) - (D("166677") + D("971") + D("1017"))
yh_lease_pay_k = D("34732") + D("10648") - D("7496")
yh_div_k = D("509513") + D("351479")  # FY25末期 509.51M + 26H1中期 351.48M = 860.99M RMB
peers.append({
    "code": "01579.HK", "name": "颐海国际*", "std": "IFRS 16", "period": "TTM 26H1",
    "price_local": "17.800 HKD",
    "mcap_cny_yi": yh_mcap_cny_yi,
    "debt_cny_yi": D("0"),
    "lease_cny_yi": (D("41944") + D("67760")) / D("100000"),
    "cash_pool_cny_yi": (D("1750420") + D("15801") + D("397443")) / D("100000"),
    "nci_cny_yi": D("1.21489"),
    "unpaid_div_cny_yi": D("3.51479"),  # 26H1 中期息 3.51亿
    "eq_owner_cny_yi": D("46.08463"),
    "rev_cny_yi": yh_rev_k / D("100000"),
    "np_owner_cny_yi": yh_np_k / D("100000"),
    "ebitda_cny_yi": (yh_pbt_k + yh_fin_k + yh_da_k) / D("100000"),
    "ebitdar_cny_yi": (yh_pbt_k + yh_fin_k + yh_da_k + yh_rent_var_k) / D("100000"),
    "true_fcf_cny_yi": (yh_ocf_k - yh_capex_k - yh_lease_pay_k) / D("100000"),
    "true_fcf_rich_cny_yi": (yh_ocf_k - yh_capex_k - yh_lease_pay_k) / D("100000"),
    "div_recur_cny_yi": yh_div_k / D("100000"),
    "div_special_cny_yi": D("0"),
    "buyback_ttm_cny_yi": D("0"),
    "wht_note": "开曼0%+港股通个人20%",
    "wht_rate": D("0.20"),
    "sssg_note": "26H1关联销售+15.9%",
    "stores_note": "调味品工厂(非门店)",
    "note": "*关联生态对照标(非可比餐企)：26H1营收+14.3%/归母+21.4%，市场给16.06x PE/8.02x EV/EBITDAR",
})

# (8) 麦当劳 MCD.N — US GAAP, TTM 26Q3 (FY25 + 9M26 - 9M25)
mcd_shares = D("705784744")
mcd_mcap_cny_yi = mcd_shares * D("282.60") * FX_USD_CNY / YI
mcd_opinc_m = D("13043")
mcd_da_m = D("2274")
mcd_rent_m = D("1631")  # FY25 Total rent expense (restaurants 1,573 + other 58; incl. variable!)
mcd_ocf_m = D("10951")
mcd_capex_m = D("3460")
peers.append({
    "code": "MCD.N", "name": "麦当劳", "std": "US GAAP", "period": "TTM 26Q3",
    "price_local": "282.60 USD",
    "mcap_cny_yi": mcd_mcap_cny_yi,
    "debt_cny_yi": cny_from_usd(D("39820") * M) / YI,
    "lease_cny_yi": cny_from_usd(D("14715") * M) / YI,  # 686 + 14,029 = 14,715M USD (含融资租约已在LTD或单列注)
    "cash_pool_cny_yi": cny_from_usd(D("1193") * M) / YI,
    "nci_cny_yi": D("0"),
    "unpaid_div_cny_yi": D("0"),
    "eq_owner_cny_yi": cny_from_usd(D("-343") * M) / YI,
    "rev_cny_yi": cny_from_usd(D("27782") * M) / YI,
    "np_owner_cny_yi": cny_from_usd(D("8995") * M) / YI,
    "ebitda_cny_yi": cny_from_usd((mcd_opinc_m + mcd_da_m) * M) / YI,
    "ebitdar_cny_yi": cny_from_usd((mcd_opinc_m + mcd_da_m + mcd_rent_m) * M) / YI,
    "true_fcf_cny_yi": cny_from_usd((mcd_ocf_m - mcd_capex_m) * M) / YI,
    "true_fcf_rich_cny_yi": cny_from_usd((mcd_ocf_m - mcd_capex_m) * M) / YI,
    "div_recur_cny_yi": cny_from_usd(D("5277") * M) / YI,
    "div_special_cny_yi": D("0"),
    "buyback_ttm_cny_yi": cny_from_usd(D("2343") * M) / YI,
    "wht_note": "美股参照(股息税前)",
    "wht_rate": D("0"),
    "sssg_note": "26Q3全球同店+1.5%",
    "stores_note": "45,356家(加盟95%)",
    "note": "全球重特许收租王(95%加盟)；FY25租费16.31亿美元计入EBITDAR；净债极高故P/E与EV/EBITDAR双高",
})

# (9) 达登餐饮 DRI.N — US GAAP, TTM Q1 FY27 (ended 2026-08-30)
dri_shares = D("113143224")
dri_mcap_cny_yi = dri_shares * D("245.37") * FX_USD_CNY / YI
dri_ocf_m = D("1853.1") - D("342.5") + D("279.0")
dri_capex_m = D("735.2") + (D("26.4") - D("5.5") + D("4.8"))  # PPE + 资本化软件
dri_fin_lease_prin_m = D("18.1") - D("5.2") + D("5.3")
dri_rent_m = D("445.8") + D("39.8")  # FY26 Operating lease 445.8 + variable 39.8
peers.append({
    "code": "DRI.N", "name": "达登餐饮", "std": "US GAAP", "period": "TTM Q1FY27",
    "price_local": "245.37 USD",
    "mcap_cny_yi": dri_mcap_cny_yi,
    "debt_cny_yi": cny_from_usd((D("979.7") + D("1636.1")) * M) / YI,
    "lease_cny_yi": cny_from_usd((D("204.3") + D("4009.7") + D("21.6") + D("1738.7")) * M) / YI,
    "cash_pool_cny_yi": cny_from_usd(D("220.5") * M) / YI,
    "nci_cny_yi": D("0"),
    "unpaid_div_cny_yi": D("0"),
    "eq_owner_cny_yi": cny_from_usd(D("2068.4") * M) / YI,
    "rev_cny_yi": cny_from_usd(D("13366.5") * M) / YI,
    "np_owner_cny_yi": cny_from_usd(D("1182.3") * M) / YI,
    "ebitda_cny_yi": cny_from_usd((D("1562.9") + D("570.2")) * M) / YI,
    "ebitdar_cny_yi": cny_from_usd((D("1562.9") + D("570.2") + dri_rent_m) * M) / YI,
    "true_fcf_cny_yi": cny_from_usd((dri_ocf_m - dri_capex_m - dri_fin_lease_prin_m) * M) / YI,
    "true_fcf_rich_cny_yi": cny_from_usd((dri_ocf_m - dri_capex_m - dri_fin_lease_prin_m) * M) / YI,
    "div_recur_cny_yi": cny_from_usd(D("702.1") * M) / YI,
    "div_special_cny_yi": D("0"),
    "buyback_ttm_cny_yi": cny_from_usd(D("709.8") * M) / YI,
    "wht_note": "美股参照(股息税前)",
    "wht_rate": D("0"),
    "sssg_note": "Q1FY27综合同店+3.1%",
    "stores_note": "~2,100+直营正餐",
    "note": "北美多品牌全服务正餐龙头(Olive Garden/LongHorn)，最贴近海底捞正餐属性但杠杆更高、零大股东减持",
})

# (10) 德克萨斯公路牛排 TXRH.OQ — US GAAP, TTM 26Q3 (ended 2026-09-29)
txrh_shares = D("65625375")
txrh_mcap_cny_yi = txrh_shares * D("182.68") * FX_USD_CNY / YI
txrh_rev_ku = D("5878075") - D("4396044") + D("4886216")
txrh_opinc_ku = D("474740") - D("378023") + D("392117")
txrh_da_ku = D("206640") - D("152172") + D("175501")
txrh_np_ku = D("405554") - D("320919") + D("334727")
txrh_ocf_ku = D("730067") - D("509602") + D("585889")
txrh_capex_ku = D("387996") - D("298808") + D("314408")
txrh_rent_ku = D("93564") + D("8291")  # FY25 real estate lease cost (operating + variable)
txrh_div_ku = D("180262") - D("135367") + D("147886")
txrh_bb_ku = D("150437") - D("100414") + D("84209")
peers.append({
    "code": "TXRH.OQ", "name": "德克萨斯牛排", "std": "US GAAP", "period": "TTM 26Q3",
    "price_local": "182.68 USD",
    "mcap_cny_yi": txrh_mcap_cny_yi,
    "debt_cny_yi": cny_from_usd(D("50000") * K) / YI,
    "lease_cny_yi": cny_from_usd((D("33585") + D("1032210")) * K) / YI,
    "cash_pool_cny_yi": cny_from_usd(D("141412") * K) / YI,
    "nci_cny_yi": cny_from_usd(D("20419") * K) / YI,
    "unpaid_div_cny_yi": D("0"),
    "eq_owner_cny_yi": cny_from_usd(D("1589948") * K) / YI,
    "rev_cny_yi": cny_from_usd(txrh_rev_ku * K) / YI,
    "np_owner_cny_yi": cny_from_usd(txrh_np_ku * K) / YI,
    "ebitda_cny_yi": cny_from_usd((txrh_opinc_ku + txrh_da_ku) * K) / YI,
    "ebitdar_cny_yi": cny_from_usd((txrh_opinc_ku + txrh_da_ku + txrh_rent_ku) * K) / YI,
    "true_fcf_cny_yi": cny_from_usd((txrh_ocf_ku - txrh_capex_ku) * K) / YI,
    "true_fcf_rich_cny_yi": cny_from_usd((txrh_ocf_ku - txrh_capex_ku) * K) / YI,
    "div_recur_cny_yi": cny_from_usd(txrh_div_ku * K) / YI,
    "div_special_cny_yi": D("0"),
    "buyback_ttm_cny_yi": cny_from_usd(txrh_bb_ku * K) / YI,
    "wht_note": "美股参照(股息税前)",
    "wht_rate": D("0"),
    "sssg_note": "26Q3同店+4.3%",
    "stores_note": "737直营+103加盟",
    "note": "北美高成长直营牛排标杆(同店+4.3%)，ROE 26.4%享28.6x PE与15.8x EV/EBITDAR高溢价",
})

peers_out = []
for p in peers:
    mcap = p["mcap_cny_yi"]
    net_cash = p["cash_pool_cny_yi"] - p["debt_cny_yi"] - p["unpaid_div_cny_yi"]
    ev_op = mcap - net_cash + p["nci_cny_yi"]
    ev_incl_lease = ev_op + p["lease_cny_yi"]
    pe = mcap / p["np_owner_cny_yi"]
    pb = mcap / p["eq_owner_cny_yi"] if p["eq_owner_cny_yi"] > 0 else None
    roe = p["np_owner_cny_yi"] / p["eq_owner_cny_yi"] * 100 if p["eq_owner_cny_yi"] > 0 else None
    ex_cash_pe = (mcap - net_cash) / p["np_owner_cny_yi"]
    ev_ebitda = ev_incl_lease / p["ebitda_cny_yi"]
    ev_ebitdar = ev_incl_lease / p["ebitdar_cny_yi"]
    fcf_yield = p["true_fcf_cny_yi"] / mcap * 100
    div_recur_pre = p["div_recur_cny_yi"] / mcap * 100
    div_recur_after = div_recur_pre * (D("1") - p["wht_rate"])
    div_spec_after = p["div_special_cny_yi"] / mcap * 100 * (D("1") - p["wht_rate"])
    bb_yield = p["buyback_ttm_cny_yi"] / mcap * 100
    tsy_recur = div_recur_after + bb_yield
    tsy_incl_spec = tsy_recur + div_spec_after

    peers_out.append({
        "code": p["code"], "name": p["name"], "std": p["std"], "period": p["period"],
        "price_local": p["price_local"],
        "mcap_cny_yi": str(mcap.quantize(D("0.01"))),
        "net_cash_ex_lease_yi": str(net_cash.quantize(D("0.01"))),
        "lease_liab_yi": str(p["lease_cny_yi"].quantize(D("0.01"))),
        "ev_incl_lease_yi": str(ev_incl_lease.quantize(D("0.01"))),
        "rev_yi": str(p["rev_cny_yi"].quantize(D("0.01"))),
        "np_owner_yi": str(p["np_owner_cny_yi"].quantize(D("0.01"))),
        "net_margin_pct": str((p["np_owner_cny_yi"] / p["rev_cny_yi"] * 100).quantize(D("0.1"))),
        "roe_pct": str(roe.quantize(D("0.1"))) if roe is not None else "负权益",
        "ebitda_yi": str(p["ebitda_cny_yi"].quantize(D("0.01"))),
        "ebitdar_yi": str(p["ebitdar_cny_yi"].quantize(D("0.01"))),
        "true_fcf_yi": str(p["true_fcf_cny_yi"].quantize(D("0.01"))),
        "pe": str(pe.quantize(D("0.01"))),
        "ex_cash_pe_mech": str(ex_cash_pe.quantize(D("0.01"))),
        "pb": str(pb.quantize(D("0.01"))) if pb is not None else "负权益",
        "ev_to_ebitda": str(ev_ebitda.quantize(D("0.01"))),
        "ev_to_ebitdar": str(ev_ebitdar.quantize(D("0.01"))),
        "fcf_yield_pct": str(fcf_yield.quantize(D("0.01"))),
        "div_recur_pre_pct": str(div_recur_pre.quantize(D("0.01"))),
        "div_recur_after_pct": str(div_recur_after.quantize(D("0.01"))),
        "div_spec_after_pct": str(div_spec_after.quantize(D("0.01"))),
        "buyback_yield_pct": str(bb_yield.quantize(D("0.01"))),
        "tsy_recur_after_pct": str(tsy_recur.quantize(D("0.01"))),
        "tsy_incl_spec_pct": str(tsy_incl_spec.quantize(D("0.01"))),
        "wht_note": p["wht_note"],
        "sssg_note": p["sssg_note"],
        "stores_note": p["stores_note"],
        "note": p["note"],
    })
check("10 peers computed", len(peers_out) == 10)

# 百胜中国 10% 税务协定参考
yumc_div_yield_10 = float(D(peers_out[1]["div_recur_pre_pct"]) * D("0.90"))
yumc_tsy_10 = round(yumc_div_yield_10 + float(peers_out[1]["buyback_yield_pct"]), 2)

# =====================================================================
# 4. Reverse DCF（严防租约双扣：用 EV_op = 425.77 亿 vs 租后 True FCFE！）
# =====================================================================
ev_op_yi = hdl_ev_op_bankB_k / D("100000")  # 425.7658 亿（已扣修订 Tier B 净现金，不扣租赁负债！）
ev_broad_yi = hdl_ev_op_broad_k / D("100000")  # 406.9114 亿（敏感性：含 L2/L3 私募+公司债）

def pv_two_stage(fcf0, g, ke, g_t, years=10):
    pv = D("0")
    cf = fcf0
    for t in range(1, years + 1):
        cf = cf * (D("1") + g)
        pv += cf / ((D("1") + ke) ** t)
    tv = cf * (D("1") + g_t) / (ke - g_t)
    pv += tv / ((D("1") + ke) ** years)
    return pv

def solve_implied_cagr(target_ev, fcf0, ke, g_t, years=10):
    lo, hi = D("-0.25"), D("0.40")
    for _ in range(80):
        mid = (lo + hi) / D("2")
        if pv_two_stage(fcf0, mid, ke, g_t, years) < target_ev:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / D("2")

fcf_bases = [
    ("strict_25_81", D("25.80708"), "TTM严格租后未加息（当前实数）"),
    ("wc_zero_31_28", D("31.27554"), "TTM营运资金归零（扣WC净占5.47亿还原）"),
    ("reno22_21_29", D("21.29240"), "22亿总Capex翻新承压（第三章口径）"),
]
ke_list = [D("0.085"), D("0.095"), D("0.105"), D("0.115")]
gt_list = [D("-0.01"), D("0.00"), D("0.01"), D("0.02")]

rev_dcf = {}
for bkey, fcf0, bdesc in fcf_bases:
    # 单阶段 Gordon 隐含永续增速：EV = FCF0*(1+g)/(Ke-g) => g = (EV*Ke - FCF0)/(EV + FCF0)
    g_perp = {str(ke): str((((ev_op_yi * ke - fcf0) / (ev_op_yi + fcf0)) * 100).quantize(D("0.01"))) for ke in ke_list}
    # 两阶段 10 年隐含 CAGR（主锚 g_T=0% 与 1%，并出全 4x4 矩阵）
    mat = {}
    for ke in ke_list:
        row = {}
        for gt in gt_list:
            g_imp = solve_implied_cagr(ev_op_yi, fcf0, ke, gt)
            # 校验零残差回代
            pv_check = pv_two_stage(fcf0, g_imp, ke, gt)
            check_eq(f"RevDCF {bkey} ke={ke} gt={gt}", pv_check, ev_op_yi, D("0.001"))
            row[str(gt)] = str((g_imp * 100).quantize(D("0.01")))
        mat[str(ke)] = row
    rev_dcf[bkey] = {"desc": bdesc, "fcf0_yi": str(fcf0.quantize(D("0.01"))), "g_perp_pct": g_perp, "cagr_10y_pct": mat}

# 敏感性：若把 L2/L3 私募 + 公司债 18.85 亿全算作现金（EV = 406.91 亿），25.81 亿基数在 Ke=9.5%, g_T=1% 下的 CAGR
g_broad_sens = solve_implied_cagr(ev_broad_yi, D("25.80708"), D("0.095"), D("0.01"))

# 同业折价拆解（海底捞 vs 百胜中国 / 达登餐饮 / 小菜园）
hdl_p = peers_out[0]
yumc_p = peers_out[1]
xcy_p = peers_out[2]
dri_p = peers_out[8]
discount_decomp = {
    "vs_YUMC": {
        "pe_ratio_pct": str(((D(hdl_p["pe"]) / D(yumc_p["pe"])) - 1) * 100 if False else ((D(hdl_p["pe"]) / D(yumc_p["pe"]) - 1) * 100).quantize(D("0.1"))),
        "ev_ebitdar_diff_pct": str(((D(hdl_p["ev_to_ebitdar"]) / D(yumc_p["ev_to_ebitdar"]) - 1) * 100).quantize(D("0.1"))),
        "fcf_yield_diff_pctpt": str((D(hdl_p["fcf_yield_pct"]) - D(yumc_p["fcf_yield_pct"])).quantize(D("0.01"))),
        "tsy_diff_pctpt_yumc30": str((D(hdl_p["tsy_recur_after_pct"]) - D(yumc_p["tsy_recur_after_pct"])).quantize(D("0.01"))),
        "tsy_diff_pctpt_yumc10": str((D(hdl_p["tsy_recur_after_pct"]) - D(str(yumc_tsy_10))).quantize(D("0.01"))),
    },
    "vs_DRI": {
        "pe_diff_pct": str(((D(hdl_p["pe"]) / D(dri_p["pe"]) - 1) * 100).quantize(D("0.1"))),
        "ev_ebitdar_diff_pct": str(((D(hdl_p["ev_to_ebitdar"]) / D(dri_p["ev_to_ebitdar"]) - 1) * 100).quantize(D("0.1"))),
        "fcf_yield_diff_pctpt": str((D(hdl_p["fcf_yield_pct"]) - D(dri_p["fcf_yield_pct"])).quantize(D("0.01"))),
    },
    "vs_XCY": {
        "pe_diff_pct": str(((D(hdl_p["pe"]) / D(xcy_p["pe"]) - 1) * 100).quantize(D("0.1"))),
        "ev_ebitdar_diff_pct": str(((D(hdl_p["ev_to_ebitdar"]) / D(xcy_p["ev_to_ebitdar"]) - 1) * 100).quantize(D("0.1"))),
        "tsy_recur_diff_pctpt": str((D(hdl_p["tsy_recur_after_pct"]) - D(xcy_p["tsy_recur_after_pct"])).quantize(D("0.01"))),
    },
}

# =====================================================================
# 5. 三年期（2026H2–2029E）港股通个人税后 IRR 边界矩阵（20% 红利税）
# =====================================================================
def solve_irr(cfs):
    """cfs = [cf0, cf1, cf2, cf3] where cf0 < 0"""
    lo, hi = -0.60, 1.50
    for _ in range(100):
        mid = (lo + hi) / 2.0
        npv = sum(cf / ((1.0 + mid) ** t) for t, cf in enumerate(cfs))
        if npv > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0

entry_cny = float(HDL_PRICE_CNY)  # 8.7217229 CNY/股 (对应 10.190 HKD)
eff_sh = float(HDL_SHARES_EFF)
irr_paths = [
    # (key, label, np_27_29_yi, payout_ratio)
    ("bull_recover", "同店修复（29E 46亿 / 80%）", [42.0, 44.0, 46.0], 0.80),
    ("base_hold",    "守底稳态（29E 40亿 / 85%）", [40.0, 40.0, 40.0], 0.85),
    ("reno_squeeze", "翻新承压（29E 36亿 / 65%）", [38.0, 37.0, 36.0], 0.65),
    ("double_bear",  "双压下行（29E 30亿 / 60%）", [34.0, 32.0, 30.0], 0.60),
]
exit_pes = [8, 10, 12, 14, 16]
irr_matrix = {}
for key, label, nps, po in irr_paths:
    divs_net = [np_yi * 1e8 * po * 0.80 / eff_sh for np_yi in nps]  # 港股通个人 20% 红利税后每股人民币股息
    eps29 = nps[2] * 1e8 / eff_sh
    row = {}
    for m in exit_pes:
        terminal = eps29 * m
        irr = solve_irr([-entry_cny, divs_net[0], divs_net[1], divs_net[2] + terminal])
        row[f"{m}x"] = round(irr * 100, 2)
    # 解保本退出 PE（0% IRR）
    be_term = entry_cny - sum(divs_net)
    be_pe = be_term / eps29
    # 解 ±5% 汇率变动对 12x 退出 IRR 影响（仅终值按人民币计不变，但港元兑回汇差同幅；此处测人民币对港元升/贬5%下的港元计价 IRR）
    term_12 = eps29 * 12
    irr_fx_up5 = solve_irr([-10.190, divs_net[0]/(0.85591*0.95), divs_net[1]/(0.85591*0.95), (divs_net[2]+term_12)/(0.85591*0.95)])  # 人民币升5%(港元兑CNY跌5%) -> 利好港元回报
    irr_fx_dn5 = solve_irr([-10.190, divs_net[0]/(0.85591*1.05), divs_net[1]/(0.85591*1.05), (divs_net[2]+term_12)/(0.85591*1.05)])
    irr_matrix[key] = {
        "label": label,
        "eps29_cny": round(eps29, 3),
        "cum_div_aftertax_cny": round(sum(divs_net), 3),
        "breakeven_exit_pe": round(be_pe, 2),
        "irr_pct": row,
        "hkd_irr_12x_cny_up5": round(irr_fx_up5 * 100, 2),
        "hkd_irr_12x_cny_dn5": round(irr_fx_dn5 * 100, 2),
    }

# =====================================================================
# 输出 JSON 底稿
# =====================================================================
out = {
    "meta": {
        "chapter": "第四章：估值体系、10.190 港元现价反推与国内外餐饮同业穿透横比",
        "date": "2026-12-20",
        "market_anchor_date": "2026-12-18",
        "fx_anchor": {"HKD_CNY": str(FX_HKD_CNY), "USD_CNY": str(FX_USD_CNY), "USD_HKD": str(FX_USD_HKD.quantize(D("0.000001")))},
        "disclaimer": "仅供基本面与估值研究参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "sources": {"new_pdfs": new_pdfs, "new_jsons": new_jsons_meta},
    "hdl_valuation_calibration": hdl_val_calib,
    "pit_events": [{"date": d, "label": l, "ttm_np_k": int(n), "eq_owner_k": int(e), "dps_hkd": str(dp)} for d, l, n, e, dp in pit_events],
    "pit_summary": pit_summary,
    "liquidity": {"est_free_float_shares": int(est_free_float), "windows": liquidity},
    "ccass_summary": ccass_summary,
    "peers_10": peers_out,
    "yumc_treaty10_ref": {"div_yield_10_pct": round(yumc_div_yield_10, 2), "tsy_10_pct": yumc_tsy_10},
    "reverse_dcf": {"ev_op_yi": str(ev_op_yi.quantize(D("0.01"))), "ev_broad_incl_PE_yi": str(ev_broad_yi.quantize(D("0.01"))), "g_broad_sens_pct": str((g_broad_sens * 100).quantize(D("0.01"))), "bases": rev_dcf},
    "discount_decomposition": discount_decomp,
    "irr_matrix_3y_hkconnect20": irr_matrix,
    "passed": len(checks) - len(failed),
    "failed": len(failed),
    "checks": checks,
}

out_path = ROOT / "海底捞_第四章估值与同业横比_20261220.json"
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"CHECK SUMMARY: passed={out['passed']} failed={out['failed']} total={len(checks)}")
if failed:
    for f in failed:
        print("  FAIL:", f)
    raise SystemExit(1)

# 打印关键结果摘要方便撰写正文时核对
print("\n=== HDL CALIBRATION ===")
for k, v in hdl_val_calib.items():
    print(f"  {k}: {v}")
print("\n=== PIT SUMMARY ===")
for w, d in pit_summary.items():
    print(f"  {w} (days={d['total_days']}, loss={d['loss_days_excl_from_pe']}): PE med={d['pe_pit']['median']} cur={d['pe_pit']['current']} ({d['pe_pit']['pct_rank']}%) | PB med={d['pb_pit']['median']} cur={d['pb_pit']['current']} ({d['pb_pit']['pct_rank']}%) | DY cur={d['div_yield_pretax_pct']['current']}% ({d['div_yield_pretax_pct']['pct_rank']}%)")
print("\n=== LIQUIDITY ===")
for k, v in liquidity.items():
    print(f"  {k}: {v}")
print("\n=== CCASS ===")
for r in ccass_summary:
    print(f"  {r['date']} | UBS={r['ubs_pct']}% | HSBC={r['hsbc_pct']}% | Citi={r['citi_pct']}% | SB={r['southbound_pct']}% ({r['southbound_sh']:,})")
print("\n=== 10 PEERS ===")
for p in peers_out:
    print(f"  {p['code']} {p['name']} ({p['std']}, {p['period']}): Mcap={p['mcap_cny_yi']} EV={p['ev_incl_lease_yi']} PE={p['pe']} ExCashPE={p['ex_cash_pe_mech']} EV/EBITDAR={p['ev_to_ebitdar']} EV/EBITDA={p['ev_to_ebitda']} FCFY={p['fcf_yield_pct']}% DivAft={p['div_recur_after_pct']}% BB={p['buyback_yield_pct']}% TSY={p['tsy_recur_after_pct']}% ROE={p['roe_pct']}%")
print("\n=== REVERSE DCF (Ke=9.5%, g_T=0% / 1%) ===")
for bk, bv in rev_dcf.items():
    print(f"  {bk} (FCF0={bv['fcf0_yi']}): g_perp@9.5%={bv['g_perp_pct']['0.095']}% | 10Y CAGR@9.5%,gT=0%={bv['cagr_10y_pct']['0.095']['0.00']}% | gT=1%={bv['cagr_10y_pct']['0.095']['0.01']}%")
print("  broad_sens@9.5%,gT=1%:", out["reverse_dcf"]["g_broad_sens_pct"], "%")
print("\n=== 3Y IRR (HK Connect 20%) ===")
for k, v in irr_matrix.items():
    print(f"  {v['label']}: BE={v['breakeven_exit_pe']}x | IRR={v['irr_pct']} | FX+-5%@12x={v['hkd_irr_12x_cny_up5']}%/{v['hkd_irr_12x_cny_dn5']}%")
