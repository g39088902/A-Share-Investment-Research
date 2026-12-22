#!/usr/bin/env python3
"""
国泰航空（00293.HK）第一章：业务全景地图、多品牌分部拆壳与中东红利真相
28 位 Decimal 复算与勾稽验证脚本

截面锚（严格沿用立项复算 JSON 国泰航空_立项复算_20261222.json）：
  - 估值基准日：2026-12-21 全日收盘（腾讯接口）
  - 国泰航空 00293.HK：14.590 港元（总股本 6,081,128,038 股）
  - SAFE 官方中间价：HKD/CNY = 0.85630, USD/CNY = 6.7083
  - 中国国航 H：3.600 港元 / A：6.290 元；国货航 001391.SZ：3.720 元（总股本 12,208,881,225 股）
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
RAW_DIR = Path(__file__).resolve().parent
OUT_JSON = RAW_DIR / "国泰航空_第一章业务与拆壳复算_20261222.json"
SETUP_JSON = RAW_DIR / "国泰航空_立项复算_20261222.json"

CHECKS = []


def check(name: str, cond: bool, detail: str = ""):
    CHECKS.append({"name": name, "passed": bool(cond), "detail": detail})
    if not cond:
        print(f"[FAIL] {name}: {detail}")


def q(val: Decimal, places: str = "0.01") -> str:
    return str(val.quantize(D(places), rounding=ROUND_HALF_UP))


def main():
    setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))

    # ============================================================
    # 0. 冻结截面锚（与立项 JSON 衔接校验）
    # ============================================================
    hkd_cny = D("0.85630")
    usd_cny = D("6.7083")
    close_cx = D("14.590")
    shares_cx = D("6081128038")
    mcap_cx_hkdm = (close_cx * shares_cx) / D("1e6")
    check("anchor_hkd_cny", str(hkd_cny) == setup["meta"]["fx_safe_20261221"]["HKD_CNY"])
    check("anchor_close_cx", str(close_cx) == setup["market_and_shares"]["close_hkd"])
    check("anchor_shares_cx", str(shares_cx) == setup["market_and_shares"]["shares_total"])
    check("anchor_mcap_cx", q(mcap_cx_hkdm / D("100")) == setup["market_and_shares"]["mcap_hkdb"], q(mcap_cx_hkdm / D("100")))

    # ============================================================
    # 1. 收入三线与周期结构（FY23-FY25 / 25H1 / 26H1 / TTM，百万港元）
    # ============================================================
    # 来源：2024FY ann p.2/23-24, 2025AR p.33/35, 2025H1 ann, 2026IR p.2/23-24/27/33
    rev_lines = {
        "FY24": {"pax": D("68589"), "cargo": D("27417"), "other": D("8365"), "total": D("104371")},
        "FY25": {"pax": D("78848"), "cargo": D("27572"), "other": D("10346"), "total": D("116766")},
        "25H1": {"pax": D("37212"), "cargo": D("12761"), "other": D("4336"), "total": D("54309")},
        "26H1": {"pax": D("47342"), "cargo": D("15702"), "other": D("5017"), "total": D("68061")},
    }
    rev_lines["TTM"] = {
        k: rev_lines["FY25"][k] - rev_lines["25H1"][k] + rev_lines["26H1"][k]
        for k in ["pax", "cargo", "other", "total"]
    }
    for p, row in rev_lines.items():
        s = row["pax"] + row["cargo"] + row["other"]
        check(f"rev_sum_{p}", s == row["total"], f"{s} vs {row['total']}")

    check("rev_ttm_vs_setup", str(rev_lines["TTM"]["total"]) == setup["income_statement_hkdm"]["revenue"]["TTM"])
    check("rev_fy25_vs_setup", str(rev_lines["FY25"]["total"]) == setup["income_statement_hkdm"]["revenue"]["FY25"])
    check("rev_26h1_vs_setup", str(rev_lines["26H1"]["total"]) == setup["income_statement_hkdm"]["revenue"]["26H1"])

    rev_fy23_total = D("94485")
    check("rev_fy23_vs_setup", str(rev_fy23_total) == setup["income_statement_hkdm"]["revenue"]["FY23"])

    # 本部三线收入（2025AR p.33, 2026IR p.4/6/9/23）
    comp_rev_lines = {
        "FY24": {"pax": D("62595"), "cargo": D("24000"), "other": D("8142"), "total": D("94737")},
        "FY25": {"pax": D("72454"), "cargo": D("24279"), "other": D("10262"), "total": D("106995")},
        "25H1": {"pax": D("34208"), "cargo": D("11145"), "other": D("4365"), "total": D("49718")},
        "26H1": {"pax": D("43203"), "cargo": D("13806"), "other": D("5040"), "total": D("62049")},
    }
    # 校验 26H1 本部 pax + HKE pax = 集团 pax（43203 + 4139 = 47342）
    check("pax_26h1_comp_plus_hke", comp_rev_lines["26H1"]["pax"] + D("4139") == rev_lines["26H1"]["pax"])
    check("pax_25h1_comp_plus_hke", comp_rev_lines["25H1"]["pax"] + D("3004") == rev_lines["25H1"]["pax"])
    check("pax_fy25_comp_plus_hke", comp_rev_lines["FY25"]["pax"] + D("6394") == rev_lines["FY25"]["pax"])
    check("pax_fy24_comp_plus_hke", comp_rev_lines["FY24"]["pax"] + D("5994") == rev_lines["FY24"]["pax"])
    for p, row in comp_rev_lines.items():
        check(f"comp_rev_sum_{p}", row["pax"] + row["cargo"] + row["other"] == row["total"])

    # 剔除 HAECO ITM 8.78 亿港元后的 FY25 / TTM 经常性收入与 Core EBITDA
    haeco_itm = D("878")
    rev_fy25_ex_haeco = rev_lines["FY25"]["total"] - haeco_itm
    rev_ttm_ex_haeco = rev_lines["TTM"]["total"] - haeco_itm
    ebitda_ttm_incl = D("14742") + D("11785")
    ebitda_ttm_ex_haeco = ebitda_ttm_incl - haeco_itm
    check("ebitda_ttm_incl_setup", str(ebitda_ttm_incl) == setup["income_statement_hkdm"]["ebitda_core_ttm_incl_haeco"])
    check("ebitda_ttm_ex_setup", str(ebitda_ttm_ex_haeco) == setup["income_statement_hkdm"]["ebitda_core_ttm_ex_haeco"])

    rev_summary = {}
    for p in ["FY24", "FY25", "25H1", "26H1", "TTM"]:
        t = rev_lines[p]["total"]
        rev_summary[p] = {
            "pax_hkdm": str(rev_lines[p]["pax"]),
            "pax_pct": q(rev_lines[p]["pax"] / t * 100),
            "cargo_hkdm": str(rev_lines[p]["cargo"]),
            "cargo_pct": q(rev_lines[p]["cargo"] / t * 100),
            "other_hkdm": str(rev_lines[p]["other"]),
            "other_pct": q(rev_lines[p]["other"] / t * 100),
            "total_hkdm": str(t),
        }

    # ============================================================
    # 2. 五大报告分部拆壳矩阵（FY23-FY25 / 25H1 / 26H1 / TTM，百万港元）
    # ============================================================
    # Note: FY25 起改按 EBIT 考核，FY23/24 另披露分部税后净利（2024FY ann p.23-24）
    segments = {
        "FY23": {
            "ext_rev": {"company": D("84687"), "hke": D("5603"), "ahk": D("3447"), "svc": D("748")},
            "inter_rev": {"company": D("653"), "hke": D("0"), "ahk": D("7"), "svc": D("3110")},
            "ebit_core": {"company": D("11588"), "hke": D("850"), "ahk": D("924"), "svc": D("-363")},
            "da": {"company": D("10931"), "hke": D("745"), "ahk": D("6"), "svc": D("642")},
            "npat_attr": {"company": D("11341"), "hke": D("433"), "ahk": D("778"), "svc": D("-1201"), "assoc": D("-1562")},
            "assoc_ebit": D("-1534"),
            "non_rec": D("1929") + D("197"),
            "net_fin": D("-2733"),
            "tax": D("-1068"),
            "nci": D("-1"),
            "npat_total": D("9789"),
        },
        "FY24": {
            "ext_rev": {"company": D("93551"), "hke": D("6325"), "ahk": D("3375"), "svc": D("1120")},
            "inter_rev": {"company": D("1186"), "hke": D("0"), "ahk": D("11"), "svc": D("3977")},
            "ebit_core": {"company": D("12166"), "hke": D("-204"), "ahk": D("957"), "svc": D("258")},
            # Note: 2024FY ann p.23 D&A total 12,059 (comp 10,721); 2025AR p.89 restated comp 10,727 / total 12,065 (diff 6M)
            "da": {"company": D("10727"), "hke": D("700"), "ahk": D("5"), "svc": D("633")},
            "npat_attr": {"company": D("9799"), "hke": D("-400"), "ahk": D("807"), "svc": D("-606"), "assoc": D("288")},
            "assoc_ebit": D("331"),
            "non_rec": D("578") + D("173"),
            "net_fin": D("-3056"),
            "tax": D("-1315"),
            "nci": D("0"),
            "npat_total": D("9888"),
        },
        "FY25": {
            "ext_rev": {"company": D("105631"), "hke": D("6778"), "ahk": D("3222"), "svc": D("1135")},
            "inter_rev": {"company": D("1364"), "hke": D("0"), "ahk": D("17"), "svc": D("4822")},
            "ebit_core": {"company": D("13781"), "hke": D("-996"), "ahk": D("954"), "svc": D("334")},
            "da": {"company": D("10177"), "hke": D("742"), "ahk": D("2"), "svc": D("649")},
            "assoc_ebit": D("529"),
            "non_rec": D("10") + D("375"),
            "net_fin": D("-2677"),
            "tax": D("-1482"),
            "nci": D("0"),
            "npat_total": D("10828"),
        },
        "25H1": {
            "ext_rev": {"company": D("48986"), "hke": D("3171"), "ahk": D("1595"), "svc": D("557")},
            "inter_rev": {"company": D("732"), "hke": D("0"), "ahk": D("5"), "svc": D("2288")},
            "ebit_core": {"company": D("5842"), "hke": D("-524"), "ahk": D("474"), "svc": D("134")},
            "assoc_ebit": D("-128"),
            "non_rec": D("0"),
            "net_fin": D("-1477"),
            "tax": D("-670"),
            "nci": D("0"),
            "npat_total": D("3651"),
        },
        "26H1": {
            "ext_rev": {"company": D("61267"), "hke": D("4367"), "ahk": D("1865"), "svc": D("562")},
            "inter_rev": {"company": D("782"), "hke": D("0"), "ahk": D("5"), "svc": D("2622")},
            "ebit_core": {"company": D("6024"), "hke": D("-73"), "ahk": D("481"), "svc": D("163")},
            "assoc_ebit": D("440"),
            "non_rec": D("1432") + D("-479"),
            "net_fin": D("-1088"),
            "tax": D("-656"),
            "nci": D("-1"),
            "npat_total": D("6243"),
        },
    }

    seg_out = {}
    for p, s in segments.items():
        ext_sum = sum(s["ext_rev"].values())
        inter_sum = sum(s["inter_rev"].values())
        ebit_sum = sum(s["ebit_core"].values())
        pbt_calc = ebit_sum + s["non_rec"] + s["assoc_ebit"] + s["net_fin"]
        pat_calc = pbt_calc + s["tax"] + s["nci"]
        check(f"seg_npat_bridge_{p}", pat_calc == s["npat_total"], f"{pat_calc} vs {s['npat_total']}")
        if p == "FY23":
            check("seg_ext_rev_FY23", ext_sum == rev_fy23_total)
            check("seg_npat_attr_sum_FY23", sum(s["npat_attr"].values()) == s["npat_total"])
        else:
            check(f"seg_ext_rev_{p}", ext_sum == rev_lines[p]["total"])
        if p == "FY24":
            check("seg_npat_attr_sum_FY24", sum(s["npat_attr"].values()) == s["npat_total"])
        # Setup JSON cross-check
        for k in ["company", "hke", "ahk", "svc"]:
            check(f"seg_ebit_{p}_{k}_vs_setup", str(s["ebit_core"][k]) == setup["income_statement_hkdm"]["segment_ebit_before_nr"][p][k])

        # Compute segment EBIT margin (on total segment revenue = ext + inter)
        margins = {}
        ebitdas = {}
        for k in ["company", "hke", "ahk", "svc"]:
            seg_rev = s["ext_rev"][k] + s["inter_rev"][k]
            margins[k] = q(s["ebit_core"][k] / seg_rev * 100)
            if "da" in s:
                ebitdas[k] = str(s["ebit_core"][k] + s["da"][k])
        if "da" in s:
            check(f"seg_da_sum_{p}", sum(s["da"].values()) == (D("12324") if p == "FY23" else D("12065") if p == "FY24" else D("11570")))

        seg_out[p] = {
            "ext_rev_total": str(ext_sum),
            "inter_rev_total": str(inter_sum),
            "ebit_core_total": str(ebit_sum),
            "ebit_core_by_seg": {k: str(v) for k, v in s["ebit_core"].items()},
            "ebit_margin_on_seg_rev_pct": margins,
            "ebitda_core_by_seg": ebitdas if ebitdas else None,
            "svc_inter_rev_share_pct": q(s["inter_rev"]["svc"] / (s["ext_rev"]["svc"] + s["inter_rev"]["svc"]) * 100),
            "assoc_ebit": str(s["assoc_ebit"]),
            "npat_total": str(s["npat_total"]),
        }

    # TTM segment EBIT (FY25 - 25H1 + 26H1)
    ttm_seg_ebit = {
        k: segments["FY25"]["ebit_core"][k] - segments["25H1"]["ebit_core"][k] + segments["26H1"]["ebit_core"][k]
        for k in ["company", "hke", "ahk", "svc"]
    }
    ttm_seg_ext_rev = {
        k: segments["FY25"]["ext_rev"][k] - segments["25H1"]["ext_rev"][k] + segments["26H1"]["ext_rev"][k]
        for k in ["company", "hke", "ahk", "svc"]
    }
    ttm_seg_inter_rev = {
        k: segments["FY25"]["inter_rev"][k] - segments["25H1"]["inter_rev"][k] + segments["26H1"]["inter_rev"][k]
        for k in ["company", "hke", "ahk", "svc"]
    }
    check("ttm_seg_ebit_sum", sum(ttm_seg_ebit.values()) == D("14742"))
    check("ttm_seg_ext_rev_sum", sum(ttm_seg_ext_rev.values()) == rev_lines["TTM"]["total"])
    seg_out["TTM"] = {
        "ext_rev_by_seg": {k: str(v) for k, v in ttm_seg_ext_rev.items()},
        "inter_rev_by_seg": {k: str(v) for k, v in ttm_seg_inter_rev.items()},
        "ebit_core_by_seg": {k: str(v) for k, v in ttm_seg_ebit.items()},
        "ebit_core_total": str(sum(ttm_seg_ebit.values())),
        "ebit_margin_on_seg_rev_pct": {
            k: q(ttm_seg_ebit[k] / (ttm_seg_ext_rev[k] + ttm_seg_inter_rev[k]) * 100)
            for k in ["company", "hke", "ahk", "svc"]
        },
        "ebit_share_pct": {
            k: q(ttm_seg_ebit[k] / sum(ttm_seg_ebit.values()) * 100)
            for k in ["company", "hke", "ahk", "svc"]
        },
        "ext_rev_share_pct": {
            k: q(ttm_seg_ext_rev[k] / rev_lines["TTM"]["total"] * 100)
            for k in ["company", "hke", "ahk", "svc"]
        },
    }

    # ============================================================
    # 3. 运营量价校验：本部客/货、HK Express、Air Hong Kong 与 11M26
    # ============================================================
    cx_pax = {
        "FY24": {"ask": D("111789"), "rpk": D("93016"), "plf": D("83.2"), "yield_c": D("67.3"), "pax_k": D("22827")},
        "FY25": {"ask": D("140681"), "rpk": D("119875"), "plf": D("85.2"), "yield_c": D("60.4"), "pax_k": D("28871")},
        "25H1": {"ask": D("66792"), "rpk": D("56651"), "plf": D("84.8"), "yield_c": D("60.4"), "pax_k": D("13627")},
        "26H1": {"ask": D("74662"), "rpk": D("65334"), "plf": D("87.5"), "yield_c": D("66.1"), "pax_k": D("16006")},
        "11M26": {"ask": D("138115.224"), "rpk": D("120132.728"), "plf": D("87.0"), "pax_k": D("29328.019")},
    }
    for p, row in cx_pax.items():
        plf_calc = row["rpk"] / row["ask"] * 100
        check(f"cx_plf_{p}", abs(plf_calc - row["plf"]) <= D("0.1"), f"{q(plf_calc)} vs {row['plf']}")
        if "yield_c" in row:
            rev_est = row["rpk"] * row["yield_c"] / 100
            check(f"cx_pax_rev_yield_{p}", abs(rev_est - comp_rev_lines[p]["pax"]) / comp_rev_lines[p]["pax"] < D("0.005"),
                  f"{q(rev_est)} vs {comp_rev_lines[p]['pax']}")

    cx_cargo = {
        "FY24": {"aftk": D("14193"), "rftk": D("8503"), "clf": D("59.9"), "yield": D("2.82"), "tonnes_k": D("1532")},
        "FY25": {"aftk": D("15373"), "rftk": D("9037"), "clf": D("58.8"), "yield": D("2.69"), "tonnes_k": D("1677")},
        "25H1": {"aftk": D("7336"), "rftk": D("4302"), "clf": D("58.6"), "yield": D("2.59"), "tonnes_k": D("801")},
        "26H1": {"aftk": D("7626"), "rftk": D("4514"), "clf": D("59.2"), "yield": D("3.06"), "tonnes_k": D("869")},
        "11M26": {"aftk": D("14377.091"), "rftk": D("8564.498"), "clf": D("59.6"), "tonnes_k": D("1643.973")},
    }
    for p, row in cx_cargo.items():
        clf_calc = row["rftk"] / row["aftk"] * 100
        check(f"cx_clf_{p}", abs(clf_calc - row["clf"]) <= D("0.1"), f"{q(clf_calc)} vs {row['clf']}")
        if "yield" in row:
            rev_est = row["rftk"] * row["yield"]
            check(f"cx_cargo_rev_yield_{p}", abs(rev_est - comp_rev_lines[p]["cargo"]) / comp_rev_lines[p]["cargo"] < D("0.006"),
                  f"{q(rev_est)} vs {comp_rev_lines[p]['cargo']}")

    hke_ops = {
        "FY24": {"ask": D("13764"), "rpk": D("11481"), "plf": D("83.4"), "yield_c": D("52.2"), "pax_k": D("6100"), "pax_rev": D("5994"), "tot_rev": D("6325"), "fuel": D("1621"), "maint": D("746"), "staff": D("1138"), "lp_route": D("1179"), "da_rent": D("1049")+D("146"), "ebit": D("-204"), "opex": D("6529")},
        "FY25": {"ask": D("18157"), "rpk": D("14446"), "plf": D("79.6"), "yield_c": D("44.2"), "pax_k": D("7912"), "pax_rev": D("6394"), "tot_rev": D("6778"), "fuel": D("1948"), "maint": D("971"), "staff": D("1373"), "lp_route": D("1629"), "da_rent": D("1175")+D("35"), "ebit": D("-996"), "opex": D("7774")},
        "25H1": {"ask": D("8810"), "rpk": D("6947"), "plf": D("78.9"), "yield_c": D("43.2"), "pax_k": D("3791"), "pax_rev": D("3004"), "tot_rev": D("3171"), "fuel": D("921"), "maint": D("427"), "staff": D("641"), "lp_route": D("780"), "da_rent": D("599")+D("18"), "ebit": D("-524"), "opex": D("3695")},
        "26H1": {"ask": D("9426"), "rpk": D("7623"), "plf": D("80.9"), "yield_c": D("54.3"), "pax_k": D("4163"), "pax_rev": D("4139"), "tot_rev": D("4367"), "fuel": D("1394"), "maint": D("520"), "staff": D("758"), "lp_route": D("838"), "da_rent": D("582")+D("19"), "ebit": D("-73"), "opex": D("4440")},
    }
    hke_metrics = {}
    for p, r in hke_ops.items():
        check(f"hke_plf_{p}", abs(r["rpk"] / r["ask"] * 100 - r["plf"]) <= D("0.1"))
        check(f"hke_ebit_{p}", r["tot_rev"] - r["opex"] == r["ebit"])
        cask_with_fuel = r["opex"] / r["ask"] * 100  # HK cents/ASK
        cask_ex_fuel = (r["opex"] - r["fuel"]) / r["ask"] * 100
        rask = r["pax_rev"] / r["ask"] * 100
        tot_rask = r["tot_rev"] / r["ask"] * 100
        ancillary_per_pax = (r["tot_rev"] - r["pax_rev"]) * D("1000") / r["pax_k"]  # HK$/pax
        hke_metrics[p] = {
            "rask_pax_hkc": q(rask, "0.1"),
            "rask_total_hkc": q(tot_rask, "0.1"),
            "cask_with_fuel_hkc": q(cask_with_fuel, "0.1"),
            "cask_ex_fuel_hkc": q(cask_ex_fuel, "0.1"),
            "spread_tot_hkc": q(tot_rask - cask_with_fuel, "0.1"),
            "fuel_pct_of_opex": q(r["fuel"] / r["opex"] * 100),
            "maint_pct_of_opex": q(r["maint"] / r["opex"] * 100),
            "ancillary_other_rev_hkdm": str(r["tot_rev"] - r["pax_rev"]),
            "ancillary_other_per_pax_hkd": q(ancillary_per_pax, "0.1"),
        }
    check("hke_11m26_plf", abs(D("14034.294") / D("17540.254") * 100 - D("80.0")) <= D("0.1"))
    check("hke_nov26_plf", abs(D("1260.570") / D("1456.689") * 100 - D("86.5")) <= D("0.1"))

    # ============================================================
    # 4. 区域客运（2026IR p.6, 2025FY ann p.8）与销售源地收入（Note 3(b)）
    # ============================================================
    regions_26h1 = [
        {"name": "Americas", "ask26": D("22485"), "ask25": D("19888"), "lf26": D("91.2"), "lf25": D("88.4"), "yield_yoy_pct": D("6.1")},
        {"name": "Southeast Asia & Oceania", "ask26": D("19171"), "ask25": D("17492"), "lf26": D("84.2"), "lf25": D("82.5"), "yield_yoy_pct": D("12.5")},
        {"name": "Europe", "ask26": D("14318"), "ask25": D("12055"), "lf26": D("90.2"), "lf25": D("88.5"), "yield_yoy_pct": D("15.4")},
        {"name": "North Asia", "ask26": D("13574"), "ask25": D("12479"), "lf26": D("83.3"), "lf25": D("78.5"), "yield_yoy_pct": D("5.7")},
        {"name": "South Asia, ME & Africa", "ask26": D("5114"), "ask25": D("4878"), "lf26": D("87.4"), "lf25": D("85.7"), "yield_yoy_pct": D("10.0")},
    ]
    check("reg_ask26_sum", sum(r["ask26"] for r in regions_26h1) == cx_pax["26H1"]["ask"])
    check("reg_ask25_sum", sum(r["ask25"] for r in regions_26h1) == cx_pax["25H1"]["ask"])
    reg_out = []
    for r in regions_26h1:
        rpk26 = r["ask26"] * r["lf26"] / 100
        rpk25 = r["ask25"] * r["lf25"] / 100
        reg_out.append({
            "name": r["name"],
            "ask26_m": str(r["ask26"]),
            "ask26_share_pct": q(r["ask26"] / cx_pax["26H1"]["ask"] * 100),
            "ask_yoy_pct": q((r["ask26"] / r["ask25"] - 1) * 100, "0.1"),
            "lf26_pct": str(r["lf26"]),
            "lf_diff_pt": str(r["lf26"] - r["lf25"]),
            "yield_yoy_pct": str(r["yield_yoy_pct"]),
            "rpk26_est_m": q(rpk26, "1"),
            "rpk_yoy_est_pct": q((rpk26 / rpk25 - 1) * 100, "0.1"),
        })

    # 销售源地收入（Note 3(b) / 1(b), 2024FY ann p.25, 2025AR p.90, 2026IR p.34）
    geo_rev = {
        "FY23": {"cn_hk_tw": D("57435"), "jp_kr": D("3841"), "sea_oce": D("5758")+D("4310"), "americas": D("12458"), "europe": D("8248"), "samea": D("2435")},
        "FY24": {"cn_hk_tw": D("61442"), "jp_kr": D("4253"), "sea_oce": D("6820")+D("5419"), "americas": D("14615"), "europe": D("8247"), "samea": D("3575")},
        "FY25": {"cn_hk_tw": D("65846"), "jp_kr": D("4912"), "sea_oce": D("14648"), "americas": D("16011"), "europe": D("10620"), "samea": D("4729")},
        "25H1": {"cn_hk_tw": D("30078"), "jp_kr": D("2151"), "sea_oce": D("7024"), "americas": D("7934"), "europe": D("4852"), "samea": D("2270")},
        "26H1": {"cn_hk_tw": D("35494"), "jp_kr": D("2937"), "sea_oce": D("9906"), "americas": D("9720"), "europe": D("7042"), "samea": D("2962")},
    }
    check("geo_sum_FY23", sum(geo_rev["FY23"].values()) == rev_fy23_total)
    for p in ["FY24", "FY25", "25H1", "26H1"]:
        check(f"geo_sum_{p}", sum(geo_rev[p].values()) == rev_lines[p]["total"])

    geo_yoy_26h1 = {
        k: q((geo_rev["26H1"][k] / geo_rev["25H1"][k] - 1) * 100, "0.1")
        for k in geo_rev["26H1"]
    }
    geo_share_26h1 = {
        k: q(geo_rev["26H1"][k] / rev_lines["26H1"]["total"] * 100, "0.1")
        for k in geo_rev["26H1"]
    }

    # ============================================================
    # 5. “中东红利与 AI 货运脉冲”条件敏感性拆解（香港利得税 16.5%）
    # ============================================================
    tax_rate = D("0.165")
    # 底座：TTM 经常性归母净利 11,204M，纯主业经常性归母 10,166M（与立项 JSON 严丝合缝）
    base_underlying_ttm = D(setup["income_statement_hkdm"]["underlying_profit"]["TTM"])
    base_ex_assoc_ttm = D(setup["income_statement_hkdm"]["underlying_ex_assoc_ttm"])
    base_pax_ttm = rev_lines["TTM"]["pax"]        # 88,978M
    base_cargo_ttm = rev_lines["TTM"]["cargo"]    # 30,513M
    base_fuel_ttm = D(setup["income_statement_hkdm"]["fuel_net"]["TTM"])  # 39,914M
    check("base_pax_cargo_sum_setup", str(base_pax_ttm + base_cargo_ttm) == setup["income_statement_hkdm"]["pass_cargo_rev_ttm"])

    # 情景 A1：26H1 脉冲回吐测算（仅看 26H1 本部客运 43,203M 与货运 13,806M）
    # 估算 26H1 中东/欧洲/东南亚及澳三区客运超额 Yield（若假设相对于 FY25 正常水平或 25H1 +2%~3% 内生增速回吐）
    # 为严谨起见，仅列示严格的条件矩阵，不预设主观概率
    cx_pax_26h1 = comp_rev_lines["26H1"]["pax"]    # 43,203M
    cx_cargo_26h1 = comp_rev_lines["26H1"]["cargo"] # 13,806M
    cx_underlying_26h1 = D("4530")  # 本部税后非经常前净利 (2026IR p.24)
    # 纯客运 Yield -X%（假设成本不变，税率 16.5%）对半年收入与净利冲击
    pulse_26h1_pax = {
        f"-{x}%": {
            "rev_drop_hkdm": q(cx_pax_26h1 * D(x) / 100, "0.1"),
            "npat_drop_hkdm": q(cx_pax_26h1 * D(x) / 100 * (1 - tax_rate), "0.1"),
        }
        for x in [4, 6, 8, 10]
    }
    pulse_26h1_cargo = {
        f"-{x}%": {
            "rev_drop_hkdm": q(cx_cargo_26h1 * D(x) / 100, "0.1"),
            "npat_drop_hkdm": q(cx_cargo_26h1 * D(x) / 100 * (1 - tax_rate), "0.1"),
        }
        for x in [5, 10, 15]
    }
    # 情景 A2：以 26H1 欧/亚太澳/南亚中东三区 RPK 占比代理欧洲+澳新中转溢价回吐
    # 26H1 五大区 RPK 近似加总校验
    rpk_tot_est = sum(r["ask26"] * r["lf26"] / 100 for r in regions_26h1)
    check("reg_rpk26_est_vs_actual", abs(rpk_tot_est - cx_pax["26H1"]["rpk"]) / cx_pax["26H1"]["rpk"] < D("0.002"))
    # 若仅计算高溢价地区（Europe + SEA&Oceania）的 Yield 回到 25H1 水平（即分别吐出 15.4% 和 12.5%）
    # 假设按 RPK 权重均匀分配（仅作条件代理，实际各区 Yield 有别，报告内须注明限制）
    eu_rpk = D("14318") * D("0.902")
    seao_rpk = D("19171") * D("0.842")
    samea_rpk = D("5114") * D("0.874")
    # Yield 回到 25H1 基数：Δrev = - rev_i * (1 - 1/(1+g))
    eu_share_proxy = eu_rpk / rpk_tot_est
    seao_share_proxy = seao_rpk / rpk_tot_est
    samea_share_proxy = samea_rpk / rpk_tot_est
    eu_giveback_rev = cx_pax_26h1 * eu_share_proxy * (1 - D("1") / D("1.154"))
    seao_giveback_rev = cx_pax_26h1 * seao_share_proxy * (1 - D("1") / D("1.125"))
    samea_giveback_rev = cx_pax_26h1 * samea_share_proxy * (1 - D("1") / D("1.100"))
    total_3reg_giveback_rev = eu_giveback_rev + seao_giveback_rev + samea_giveback_rev
    total_3reg_giveback_npat = total_3reg_giveback_rev * (1 - tax_rate)

    # 情景 B：TTM 基准「客货综合 Yield × 燃料/附加费同步缓释」对照（校验与立项矩阵 A 逻辑一致）
    # 26H1 净航油 23,224M vs 25H1 14,654M（+8,570M），26H1 油价涨 +53.2%、耗油 +9.0%
    # 同步对比：若 Yield 回到 25H1 水平且油价同步回落 -15%/-25%（按 45% 综合缓冲）
    # 亦测算无油价缓释下 TTM 客运/货运 Yield 回吐
    ttm_pulse_matrix = {}
    for pax_chg in [D("-0.04"), D("-0.06"), D("-0.08"), D("-0.10")]:
        for cargo_chg in [D("-0.05"), D("-0.10"), D("-0.15")]:
            d_rev = base_pax_ttm * pax_chg + base_cargo_ttm * cargo_chg
            npat_new = base_underlying_ttm + d_rev * (1 - tax_rate)
            pe_new = mcap_cx_hkdm / npat_new if npat_new > 0 else None
            ttm_pulse_matrix[f"pax{int(pax_chg*100)}_cargo{int(cargo_chg*100)}"] = {
                "rev_delta_hkdm": q(d_rev, "0.1"),
                "npat_underlying_hkdm": q(npat_new, "0.1"),
                "implied_pe": q(pe_new, "0.01") if pe_new else "loss",
            }
    # 核对立项矩阵 A 中 (oil=0%, yield=-8%) = 32.22 亿港元
    check_mat_a_0_m8 = base_underlying_ttm + (base_pax_ttm + base_cargo_ttm) * D("-0.08") * (1 - tax_rate)
    check("matrix_a_consistency_0_m8", abs(check_mat_a_0_m8 - D("3222")) < D("2"), q(check_mat_a_0_m8))

    # ============================================================
    # 6. Asia Miles / 忠诚度计划合约负债浮存金（2025AR Note 18 p.115）
    # ============================================================
    cl_24 = {"pax_surcharge": D("12762"), "loyalty": D("5768"), "cargo": D("32"), "total": D("18562"), "non_curr": D("197"), "curr": D("18365")}
    cl_25 = {"pax_surcharge": D("14747"), "loyalty": D("7007"), "cargo": D("41"), "total": D("21795"), "non_curr": D("145"), "curr": D("21650")}
    check("cl_24_sum", cl_24["pax_surcharge"] + cl_24["loyalty"] + cl_24["cargo"] == cl_24["total"])
    check("cl_24_curr_nc", cl_24["curr"] + cl_24["non_curr"] == cl_24["total"])
    check("cl_25_sum", cl_25["pax_surcharge"] + cl_25["loyalty"] + cl_25["cargo"] == cl_25["total"])
    check("cl_25_curr_nc", cl_25["curr"] + cl_25["non_curr"] == cl_25["total"])
    loyalty_flow = {
        "FY24": {"open": D("4839"), "deferred_added": D("3928"), "recognised": D("2999"), "close": D("5768")},
        "FY25": {"open": D("5768"), "deferred_added": D("4768"), "recognised": D("3529"), "close": D("7007")},
    }
    for y, lf in loyalty_flow.items():
        check(f"loyalty_rollforward_{y}", lf["open"] + lf["deferred_added"] - lf["recognised"] == lf["close"])

    # 2026H1 合约负债总额（2026IR p.29）
    cl_26h1_curr = D("25524")
    cl_26h1_nc = D("127")
    cl_26h1_total = cl_26h1_curr + cl_26h1_nc
    check("cl_26h1_curr_vs_setup", str(cl_26h1_curr) == setup["balance_sheet_hkdm"]["26H1"]["contract_c"])

    # ============================================================
    # 7. 双上市联营彻底穿透与 26H2 滞后入表联合精算
    # ============================================================
    # 国货航 (001391.SZ) 股权与业绩（CNINFO 2025AR 摘要 / 2026Q1 / 2026H1 摘要 / 2026Q3）
    acc_total_shares = D("12208881225")
    acc_cathay_cargo_shares = D("1308823530")
    acc_langxing_shares = D("1256470588")
    acc_cathay_group_shares = acc_cathay_cargo_shares + acc_langxing_shares
    acc_pct_direct = acc_cathay_cargo_shares / acc_total_shares * 100
    acc_pct_langxing = acc_langxing_shares / acc_total_shares * 100
    acc_pct_total = acc_cathay_group_shares / acc_total_shares * 100
    check("acc_pct_direct_1072", q(acc_pct_direct) == "10.72", q(acc_pct_direct))
    check("acc_pct_langxing_1029", q(acc_pct_langxing) == "10.29", q(acc_pct_langxing))
    check("acc_pct_total_2101", q(acc_pct_total) == "21.01", q(acc_pct_total))

    # 盯市价值校验（2026-12-21 收盘：国货航 3.720 元，国航 H 3.600 港元）
    acc_price_cny = D("3.720")
    acc_mcap_cnyb = acc_price_cny * acc_total_shares / D("1e9")
    acc_cathay_mv_cnyb = acc_price_cny * acc_cathay_group_shares / D("1e9")
    acc_cathay_mv_hkdm = acc_cathay_mv_cnyb * D("1000") / hkd_cny
    acc_book_26h1_hkdm = D("6462")  # 2026IR Note 11 p.38: listed in Chinese Mainland
    acc_direct_mv_hkdm = (acc_price_cny * acc_cathay_cargo_shares / D("1e6")) / hkd_cny
    check("acc_mcap_cnyb_setup", q(acc_mcap_cnyb * D("10")) == "454.17", q(acc_mcap_cnyb * D("10")))

    ac_shares_held = D("2633725455")  # 近似 2,634M (2026IR p.17)
    ac_price_h_hkd = D("3.600")
    ac_mv_hkdm_261221 = D("2634") * ac_price_h_hkd  # 与 2026IR p.17 2,634M 口径一致
    ac_book_26h1_hkdm = D("12043")  # 2026IR p.17: HK$12,043M (含商誉 2,398M)
    ac_impairment_gap_hkdm = ac_mv_hkdm_261221 - ac_book_26h1_hkdm
    check("ac_mv_261221_vs_setup", abs(ac_mv_hkdm_261221 / D("100") - D("94.81")) < D("0.05"), q(ac_mv_hkdm_261221 / D("100")))

    # 国货航 2025 分红勾稽：0.87 元/10 股，股权登记日 2026-07（公告 2026-06-24）
    acc_div_per_share = D("0.087")
    acc_div_total_cny = acc_total_shares * acc_div_per_share
    acc_div_cathay_gross_cny = acc_cathay_group_shares * acc_div_per_share
    acc_div_cathay_gross_hkdm = (acc_div_cathay_gross_cny / D("1e6")) / hkd_cny
    acc_div_rec_26h1_hkdm = D("256")  # 2026IR p.17: HK$256 million dividend receivable
    # 对比税前折算与 26H1 应收股利 256M（可能扣减 10% 预提税或使用 26H1 期末即期汇率）
    check("acc_div_gross_vs_rec", abs(acc_div_cathay_gross_hkdm - acc_div_rec_26h1_hkdm) < D("15"),
          f"gross_hkdm={q(acc_div_cathay_gross_hkdm)} vs 26H1_rec={acc_div_rec_26h1_hkdm}")

    # 国货航 2024-2026Q3 季度净利润（人民币元）
    acc_npat = {
        "FY23": D("1153435927"),
        "FY24": D("1953257457"),
        "FY25": D("2584694178"),
        "25Q1": D("578823319"),
        "25Q2": D("661353790"),
        "25Q3": D("595776727"),
        "25Q4": D("748740342"),
        "26Q1": D("472054517"),
        "26H1": D("917695978"),
        "26Q3": D("554023464"),
        "26_9M": D("1471719442"),
    }
    check("acc_fy25_q_sum", acc_npat["25Q1"] + acc_npat["25Q2"] + acc_npat["25Q3"] + acc_npat["25Q4"] == acc_npat["FY25"])
    acc_npat["26Q2"] = acc_npat["26H1"] - acc_npat["26Q1"]
    check("acc_26_9m_sum", acc_npat["26H1"] + acc_npat["26Q3"] == acc_npat["26_9M"])

    # 中国国航 2026Q1-Q3 归母净利润（CNINFO 2026Q1/2026H1/2026Q3，人民币千元）
    ac_npat_k = {
        "26Q1": D("1714097"),
        "26H1": D("-2285887"),
        "26Q3": D("270596"),
        "26_9M": D("-2015291"),
    }
    ac_npat_k["26Q2"] = ac_npat_k["26H1"] - ac_npat_k["26Q1"]
    check("ac_26_9m_sum", ac_npat_k["26H1"] + ac_npat_k["26Q3"] == ac_npat_k["26_9M"])
    check("ac_26q2_exact", ac_npat_k["26Q2"] == D("-3999984"))

    # 26H2 滞后 3 个月入表联合测算（计入国航 & 国货航 2026-04-01 至 2026-09-30 业绩，即 26Q2 + 26Q3）
    ac_pct = D("0.1285")
    # 国航 26Q2（发生于 6 月定增完成前后，按最新 12.85% 测算；亦列示 26Q2 定增前约 15.09% 参照）
    ac_lag_26q2_hkdm = (ac_npat_k["26Q2"] / D("1000")) * ac_pct / hkd_cny
    ac_lag_26q3_hkdm = (ac_npat_k["26Q3"] / D("1000")) * ac_pct / hkd_cny
    ac_lag_26h2_hkdm = ac_lag_26q2_hkdm + ac_lag_26q3_hkdm

    acc_lag_26q2_hkdm = (acc_npat["26Q2"] / D("1e6")) * (acc_cathay_group_shares / acc_total_shares) / hkd_cny
    acc_lag_26q3_hkdm = (acc_npat["26Q3"] / D("1e6")) * (acc_cathay_group_shares / acc_total_shares) / hkd_cny
    acc_lag_26h2_hkdm = acc_lag_26q2_hkdm + acc_lag_26q3_hkdm

    combined_lag_26h2_hkdm = ac_lag_26h2_hkdm + acc_lag_26h2_hkdm
    acc_offset_pct = acc_lag_26h2_hkdm / (-ac_lag_26h2_hkdm) * 100

    check("ac_lag_26q2_vs_setup", abs(ac_lag_26q2_hkdm - D(setup["income_statement_hkdm"]["air_china_26q2_lag_hkdm"])) < D("0.5"),
          q(ac_lag_26q2_hkdm))

    # ============================================================
    # 8. 机队规模、机型占比与加权平均机龄（2025AR p.4 & 2026IR p.3）
    # ============================================================
    fleet_25ye = {
        "company_pax": 159, "company_frt": 20, "company_total": 179, "company_age": D("12.8"),
        "hke_total": 44, "hke_age": D("7.3"),
        "ahk_total": 14, "ahk_age": D("13.6"),
        "grand_total": 237, "grand_age": D("11.8"),
        "owned": 152, "fin_lease": 31, "op_lease": 54,
        "orders": 103, "rights": 89,
    }
    fleet_26h1 = {
        "company_pax": 159, "company_frt": 20, "company_total": 179, "company_age": D("13.3"),
        "hke_total": 42, "hke_age": D("7.7"),
        "ahk_total": 14, "ahk_age": D("14.1"),
        "grand_total": 235, "grand_age": D("12.3"),
        "owned": 153, "fin_lease": 30, "op_lease": D("52"),
        "orders": 105,
    }
    check("fleet_25ye_sum", fleet_25ye["company_total"] + fleet_25ye["hke_total"] + fleet_25ye["ahk_total"] == fleet_25ye["grand_total"])
    check("fleet_25ye_own_sum", fleet_25ye["owned"] + fleet_25ye["fin_lease"] + fleet_25ye["op_lease"] == fleet_25ye["grand_total"])
    check("fleet_26h1_sum", fleet_26h1["company_total"] + fleet_26h1["hke_total"] + fleet_26h1["ahk_total"] == fleet_26h1["grand_total"])
    check("fleet_26h1_own_sum", fleet_26h1["owned"] + fleet_26h1["fin_lease"] + int(fleet_26h1["op_lease"]) == fleet_26h1["grand_total"])

    # 校验 26H1 加权平均机龄
    w_age_26h1 = (D("179") * D("13.3") + D("42") * D("7.7") + D("14") * D("14.1")) / D("235")
    check("fleet_26h1_weighted_age", abs(w_age_26h1 - D("12.3")) <= D("0.1"), q(w_age_26h1))
    w_age_25ye = (D("179") * D("12.8") + D("44") * D("7.3") + D("14") * D("13.6")) / D("237")
    check("fleet_25ye_weighted_age", abs(w_age_25ye - D("11.8")) <= D("0.1"), q(w_age_25ye))

    # 26H1 宽体机 / 窄体机 / 全货机（含华民）占比
    widebody_pax_26h1 = 43 + 30 + 18 + 17 + 35  # A330-300 + A350-900 + A350-1000 + 777-300 + 777-300ER = 143
    narrowbody_pax_26h1 = 16 + 42               # 本部 A321neo 16 + HKE 42 = 58
    freighters_26h1 = 6 + 14 + 4 + 10           # 本部 20 + AHK 14 = 34
    check("fleet_26h1_type_sum", widebody_pax_26h1 + narrowbody_pax_26h1 + freighters_26h1 == 235)

    # ============================================================
    # 9. 汇总落盘 JSON
    # ============================================================
    passed = sum(1 for c in CHECKS if c["passed"])
    failed = sum(1 for c in CHECKS if not c["passed"])

    out = {
        "meta": {
            "company": "国泰航空有限公司 (Cathay Pacific Airways Limited)",
            "ticker": "00293.HK",
            "chapter": "第1章：业务全景地图、多品牌分部拆壳与中东红利真相",
            "updated": "2026-12-22",
            "valuation_date": "2026-12-21",
            "fx_safe_20261221": {"HKD_CNY": str(hkd_cny), "USD_CNY": str(usd_cny)},
            "mcap_cx_hkdm": q(mcap_cx_hkdm),
            "checks_passed": passed,
            "checks_failed": failed,
            "checks_total": len(CHECKS),
        },
        "revenue_mix_hkdm": rev_summary,
        "revenue_ex_haeco_hkdm": {
            "FY25": str(rev_fy25_ex_haeco),
            "TTM": str(rev_ttm_ex_haeco),
            "ebitda_ttm_incl_haeco": str(ebitda_ttm_incl),
            "ebitda_ttm_ex_haeco": str(ebitda_ttm_ex_haeco),
        },
        "company_revenue_lines_hkdm": {p: {k: str(v) for k, v in r.items()} for p, r in comp_rev_lines.items()},
        "segments_hkdm": seg_out,
        "hke_unit_metrics": hke_metrics,
        "regions_26h1_pax": reg_out,
        "geo_revenue_by_origin_hkdm": {
            p: {k: str(v) for k, v in d.items()} for p, d in geo_rev.items()
        },
        "geo_26h1_yoy_pct": geo_yoy_26h1,
        "geo_26h1_share_pct": geo_share_26h1,
        "pulse_sensitivity": {
            "tax_rate_hk": str(tax_rate),
            "h1_26_pax_yield_drop": pulse_26h1_pax,
            "h1_26_cargo_yield_drop": pulse_26h1_cargo,
            "h1_26_3reg_yield_back_to_25h1_proxy": {
                "eu_share_rpk_pct": q(eu_share_proxy * 100),
                "seao_share_rpk_pct": q(seao_share_proxy * 100),
                "samea_share_rpk_pct": q(samea_share_proxy * 100),
                "eu_rev_drop_hkdm": q(eu_giveback_rev, "0.1"),
                "seao_rev_drop_hkdm": q(seao_giveback_rev, "0.1"),
                "samea_rev_drop_hkdm": q(samea_giveback_rev, "0.1"),
                "total_3reg_rev_drop_hkdm": q(total_3reg_giveback_rev, "0.1"),
                "total_3reg_npat_drop_hkdm": q(total_3reg_giveback_npat, "0.1"),
                "pct_of_26h1_company_underlying_npat": q(total_3reg_giveback_npat / cx_underlying_26h1 * 100, "0.1"),
            },
            "ttm_pax_cargo_yield_matrix_no_oil_relief": ttm_pulse_matrix,
        },
        "loyalty_contract_liabilities_hkdm": {
            "FY24": {k: str(v) for k, v in cl_24.items()} | {"loyalty_share_pct": q(cl_24["loyalty"] / cl_24["total"] * 100)},
            "FY25": {k: str(v) for k, v in cl_25.items()} | {"loyalty_share_pct": q(cl_25["loyalty"] / cl_25["total"] * 100)},
            "26H1_total": str(cl_26h1_total),
            "26H1_current": str(cl_26h1_curr),
            "26H1_non_current": str(cl_26h1_nc),
            "rollforward": {
                y: {k: str(v) for k, v in lf.items()} | {
                    "net_cash_float_add_hkdm": str(lf["deferred_added"] - lf["recognised"]),
                    "redemption_to_issuance_pct": q(lf["recognised"] / lf["deferred_added"] * 100),
                }
                for y, lf in loyalty_flow.items()
            },
        },
        "associates_penetration": {
            "air_china_cargo": {
                "ticker": "001391.SZ",
                "total_shares": str(acc_total_shares),
                "cathay_cargo_direct_shares": str(acc_cathay_cargo_shares),
                "cathay_cargo_direct_pct": q(acc_pct_direct),
                "langxing_shares": str(acc_langxing_shares),
                "langxing_pct": q(acc_pct_langxing),
                "cathay_group_total_shares": str(acc_cathay_group_shares),
                "cathay_group_total_pct": q(acc_pct_total),
                "price_cny_20261221": str(acc_price_cny),
                "mcap_rmb_yi": q(acc_mcap_cnyb * D("10")),
                "cathay_2101_mv_hkdm": q(acc_cathay_mv_hkdm),
                "cathay_1072_direct_mv_hkdm": q(acc_direct_mv_hkdm),
                "cathay_book_26h1_hkdm": str(acc_book_26h1_hkdm),
                "mv_vs_book_2101_hkdm": q(acc_cathay_mv_hkdm - acc_book_26h1_hkdm),
                "fy25_div_total_cny_m": q(acc_div_total_cny / D("1e6")),
                "fy25_div_cathay_gross_cny_m": q(acc_div_cathay_gross_cny / D("1e6")),
                "fy25_div_cathay_gross_hkdm": q(acc_div_cathay_gross_hkdm),
                "div_receivable_26h1_hkdm": str(acc_div_rec_26h1_hkdm),
                "npat_cny_m": {k: q(v / D("1e6")) for k, v in acc_npat.items()},
            },
            "air_china": {
                "ticker": "00753.HK / 601111.SH",
                "shares_held_m": "2634",
                "pct_26h1": "12.85",
                "price_h_20261221": str(ac_price_h_hkd),
                "mv_20261221_hkdm": q(ac_mv_hkdm_261221),
                "book_26h1_hkdm": str(ac_book_26h1_hkdm),
                "impairment_gap_hkdm": q(ac_impairment_gap_hkdm),
                "npat_cny_m": {k: q(v / D("1000")) for k, v in ac_npat_k.items()},
            },
            "h2_26_lag_combined_hkdm": {
                "air_china_26q2_lag_hkdm": q(ac_lag_26q2_hkdm),
                "air_china_26q3_lag_hkdm": q(ac_lag_26q3_hkdm),
                "air_china_26h2_lag_total_hkdm": q(ac_lag_26h2_hkdm),
                "acc_26q2_lag_hkdm": q(acc_lag_26q2_hkdm),
                "acc_26q3_lag_hkdm": q(acc_lag_26q3_hkdm),
                "acc_26h2_lag_total_hkdm": q(acc_lag_26h2_hkdm),
                "combined_26h2_lag_net_hkdm": q(combined_lag_26h2_hkdm),
                "acc_offset_ratio_pct": q(acc_offset_pct, "0.1"),
            },
        },
        "fleet_26h1": {
            "grand_total": 235,
            "weighted_avg_age_yrs": q(w_age_26h1, "0.1"),
            "widebody_pax": widebody_pax_26h1,
            "widebody_pax_pct": q(D(widebody_pax_26h1) / D(235) * 100, "0.1"),
            "narrowbody_pax": narrowbody_pax_26h1,
            "narrowbody_pax_pct": q(D(narrowbody_pax_26h1) / D(235) * 100, "0.1"),
            "freighters_incl_ahk": freighters_26h1,
            "freighters_pct": q(D(freighters_26h1) / D(235) * 100, "0.1"),
            "company_total": 179,
            "company_age_yrs": "13.3",
            "hke_total": 42,
            "hke_age_yrs": "7.7",
            "ahk_total": 14,
            "ahk_age_yrs": "14.1",
            "orders_26h1_pre_nov": 105,
            "nov_26_new_a330neo": 11,
            "orders_pro_forma_incl_nov26": 116,
        },
        "checks": CHECKS,
    }

    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE: {passed}/{len(CHECKS)} checks passed, {failed} failed -> {OUT_JSON}")
    # Print key headline numbers for verification
    print("\n--- KEY HEADLINES ---")
    print("TTM Rev:", rev_lines["TTM"]["total"], "pax:", rev_lines["TTM"]["pax"], "cargo:", rev_lines["TTM"]["cargo"], "other:", rev_lines["TTM"]["other"])
    print("TTM Seg EBIT:", {k: str(v) for k, v in ttm_seg_ebit.items()}, "total:", sum(ttm_seg_ebit.values()))
    print("HKE unit metrics:", json.dumps(hke_metrics, indent=2))
    print("3-reg 26H1 giveback rev/npat:", q(total_3reg_giveback_rev, "0.1"), "/", q(total_3reg_giveback_npat, "0.1"), f"({q(total_3reg_giveback_npat/cx_underlying_26h1*100, '0.1')}% of Co 26H1 underlying)")
    print("26H2 lag combined:", json.dumps(out["associates_penetration"]["h2_26_lag_combined_hkdm"], indent=2))
    print("ACC 21.01% MV HK$M:", q(acc_cathay_mv_hkdm), "vs book 6,462 | diff:", q(acc_cathay_mv_hkdm - acc_book_26h1_hkdm))
    print("ACC 2025 div gross HK$M:", q(acc_div_cathay_gross_hkdm), "vs 26H1 receivable 256")
    print("AC MV HK$M:", q(ac_mv_hkdm_261221), "vs book 12,043 | diff:", q(ac_impairment_gap_hkdm))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
