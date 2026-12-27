"""
中煤能源（601898.SH / 01898.HK）第二章深度研究：
煤化工周期与榆林二期大考、联营拆壳及梦想期权审计 — 28位 Decimal 自动化复算脚本

依据：
  1. 立项与第一章复算底账：《中煤能源_立项复算_20261226.json》、《中煤能源_第一章煤炭底盘权益穿透与减产破案复算_20261226.json》
  2. 中煤能源：2023/2024/2025 年报（CNINFO）、2025 年度及 2026 中期业绩公告（HKEXnews）、
     2026 半年报及三季报（CNINFO）、2024年12月–2026年11月主要生产经营数据公告
  3. 专项投资公告：《20230428_关于投资建设中煤榆林煤炭深加工基地项目的对外投资公告.pdf》（2023-018）
  4. 官方投关汇编：《2026_投资者关系活动记录单汇编.md》

输出：
  中煤能源/原始资料/中煤能源_第二章煤化工联营与梦想期权复算_20261226.json
"""

import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 28
D = Decimal

OUT_PATH = Path(__file__).with_name("中煤能源_第二章煤化工联营与梦想期权复算_20261226.json")
SETUP_JSON = Path(__file__).with_name("中煤能源_立项复算_20261226.json")
CH1_JSON = Path(__file__).with_name("中煤能源_第一章煤炭底盘权益穿透与减产破案复算_20261226.json")


def q(val, places=2):
    fmt = "1" if places == 0 else "0." + "0" * places
    return val.quantize(D(fmt), rounding=ROUND_HALF_UP)


def pct_chg(new, old):
    return (new - old) / old * D("100")


CHECKS = []


def check(name, actual, expected, tol=D("0.01")):
    diff = abs(actual - expected)
    ok = diff <= tol
    CHECKS.append({
        "name": name,
        "actual": str(actual),
        "expected": str(expected),
        "diff": str(diff),
        "tol": str(tol),
        "pass": ok,
    })
    return ok


def main():
    setup = json.loads(SETUP_JSON.read_text(encoding="utf-8"))
    ch1 = json.loads(CH1_JSON.read_text(encoding="utf-8"))
    results = {
        "meta": {
            "company": "中国中煤能源股份有限公司 (601898.SH / 01898.HK)",
            "chapter": "Chapter 2: 煤化工周期与榆林二期大考、联营拆壳及梦想期权审计",
            "valuation_date": "2026-12-24",
            "precision": "Decimal 28 digits",
        }
    }

    # =========================================================================
    # 模块 1：立项与第 1 章锚定值校验
    # =========================================================================
    ms = setup["market_and_shares"]
    inc_ttm = setup["income_ttm_and_ifrs"]
    val_div = setup["valuation_and_dividends"]

    a_price = D(ms["a_close_20261224"])
    h_price_hkd = D(ms["h_close_20261224_hkd"])
    fx_hkd_cny = D(ms["fx_hkd_cny_cfets_20261224"])
    h_price_cny = D(ms["h_close_20261224_cny"])
    ah_premium_pct = D(ms["ah_premium_pct"])
    shares_tot = D(ms["shares_total"])
    mv_all_a_yi = D(ms["mv_all_a_yi"])
    mv_hybrid_yi = D(ms["mv_hybrid_yi"])
    mv_all_h_yi = D(ms["mv_all_h_cny_yi"])
    h_float_cny_yi = D(ms["h_public_float_cny_yi"])
    ttm_cas_np_p_yi = D(inc_ttm["ttm_cas_np_p_yi"])
    ttm_ifrs_np_p_yi = D(inc_ttm["ttm_ifrs_np_p_yi"])
    bvps_26q3 = D(val_div["bvps_26q3"])
    eq_26q3_yi = bvps_26q3 * shares_tot / D("100000000")

    check("M1_冻结A股收盘价", a_price, D("14.020"), D("0.001"))
    check("M1_冻结H股折人民币", h_price_cny, D("9.0336"), D("0.0001"))
    check("M1_冻结AH溢价(%)", ah_premium_pct, D("55.20"), D("0.01"))
    check("M1_全A口径市值(亿元)", mv_all_a_yi, D("1858.86"), D("0.01"))
    check("M1_混合口径市值(亿元)", mv_hybrid_yi, D("1654.09"), D("0.01"))
    check("M1_全H口径市值(亿元)", mv_all_h_yi, D("1197.73"), D("0.01"))
    check("M1_TTM_CAS归母净利(亿元)", ttm_cas_np_p_yi, D("181.50"), D("0.01"))
    check("M1_TTM_IFRS归母净利(亿元)", ttm_ifrs_np_p_yi, D("162.02"), D("0.01"))
    check("M1_26Q3归母净资产(亿元)", q(eq_26q3_yi, 2), D("1684.33"), D("0.02"))
    check("M1_Ch1延迟两矿权益常规增量(万吨)", D(ch1["module7_delayed_mines"]["combined_eq_regular_increment_wt"]), D("324.54"), D("0.01"))

    results["module1_anchors"] = {
        "a_price_cny": str(a_price),
        "h_price_hkd": str(h_price_hkd),
        "h_price_cny": str(h_price_cny),
        "ah_premium_pct": str(ah_premium_pct),
        "shares_total": str(shares_tot),
        "mv_all_a_yi": str(mv_all_a_yi),
        "mv_hybrid_yi": str(mv_hybrid_yi),
        "mv_all_h_yi": str(mv_all_h_yi),
        "h_float_cny_yi": str(h_float_cny_yi),
        "ttm_cas_np_p_yi": str(ttm_cas_np_p_yi),
        "ttm_ifrs_np_p_yi": str(ttm_ifrs_np_p_yi),
        "eq_26q3_yi": str(q(eq_26q3_yi, 2)),
        "bvps_26q3": str(bvps_26q3),
    }

    # =========================================================================
    # 模块 2：煤化工分部双轨拆壳（CAS vs IFRS、剔除联营真自营盈利）
    # =========================================================================
    # 分部收入、成本、毛利、EBT、联营收益、资产（CAS 千元，来源：23AR p.242, 24AR p.252, 25AR p.247-248, 26H1 p.205-206）
    chem_seg = {
        "FY22": {"rev": D("227.01"), "cost": D("196.73"), "gp": D("30.28")},
        "FY23": {
            "rev_tot": D("21393577"), "rev_ext": D("20343493"), "cost_main": D("18063723"),
            "cost_mda": D("180.99"), "gp_mda": D("32.95"),
            "ebt": D("3134631"), "tax": D("308569"), "np": D("2826062"),
            "assoc": D("-28546"), "assets": D("56536932"), "ltei": D("14697924"),
            "da": D("4975607"),  # 含当期其他摊销口径，MDA营业成本内折旧摊销为28.62亿
        },
        "FY24": {
            "rev_tot": D("20517993"), "rev_ext": D("19405870"), "cost_main": D("17377775"),
            "cost_mda": D("174.06"), "gp_mda": D("31.12"),
            "ifrs_cost": D("177.14"), "ifrs_tax_surcharge": D("2.91"), "ifrs_gp": D("28.04"),
            "ifrs_ebt": D("2902727"), "ifrs_assoc": D("997117"),
            "ebt": D("2908353"), "tax": D("336728"), "np": D("2571625"),
            "assoc": D("988733"), "assets": D("56083193"), "ltei": D("15174060"),
            "da": D("2927248"), "capex_noncurr_add": D("4027701"),
        },
        "FY25": {
            "rev_tot": D("18658201"), "rev_ext": D("17651911"), "cost_main": D("15930687"),
            "cost_mda": D("159.68"), "gp_mda": D("26.90"),
            "ifrs_cost": D("162.72"), "ifrs_tax_surcharge": D("2.63"), "ifrs_gp": D("23.86"),
            "ifrs_ebt": D("2347575"), "ifrs_assoc": D("823493"),
            "ebt": D("2582629"), "tax": D("269390"), "np": D("2313239"),
            "assoc": D("1023973"), "assets": D("63659107"), "ltei": D("15985087"),
            "da": D("2994563"), "capex_noncurr_add": D("9227495"),
        },
        "25H1": {
            "rev_tot": D("9360022"), "rev_ext": D("8847699"), "cost_main": D("7927950"),
            "cost_mda": D("79.44"), "gp_mda": D("14.16"),
            "ifrs_cost": D("80.65"), "ifrs_tax_surcharge": D("1.37"), "ifrs_gp": D("12.95"),
            "ifrs_ebt": D("1519677"), "ifrs_assoc": D("598901"),
            "ebt": D("1431442"), "tax": D("177179"), "np": D("1254263"),
            "assoc": D("527817"), "assets": D("63659107"), "ltei": D("15985087"),
        },
        "26H1": {
            "rev_tot": D("10430981"), "rev_ext": D("9901320"), "cost_main": D("8094845"),
            "cost_mda": D("81.37"), "gp_mda": D("22.94"),
            "ifrs_cost": D("82.40"), "ifrs_tax_surcharge": D("1.06"), "ifrs_gp": D("21.91"),
            "ifrs_ebt": D("2482332"), "ifrs_assoc": D("729851"),
            "ebt": D("2393915"), "tax": D("450214"), "np": D("1943701"),
            "assoc": D("645671"), "assets": D("56838767"), "ltei": D("16152939"),
            "da": D("1513412"), "capex_noncurr_add": D("4605820"),
        },
    }

    # 校验分部毛利率与成本明细闭合
    gm_22 = chem_seg["FY22"]["gp"] / chem_seg["FY22"]["rev"] * D("100")
    gm_23 = chem_seg["FY23"]["gp_mda"] / (chem_seg["FY23"]["rev_tot"] / D("100000")) * D("100")
    gm_24 = chem_seg["FY24"]["gp_mda"] / (chem_seg["FY24"]["rev_tot"] / D("100000")) * D("100")
    gm_25 = chem_seg["FY25"]["gp_mda"] / (chem_seg["FY25"]["rev_tot"] / D("100000")) * D("100")
    gm_25h1 = chem_seg["25H1"]["gp_mda"] / (chem_seg["25H1"]["rev_tot"] / D("100000")) * D("100")
    gm_26h1 = chem_seg["26H1"]["gp_mda"] / (chem_seg["26H1"]["rev_tot"] / D("100000")) * D("100")

    check("M2_FY22煤化工CAS毛利率(%)", q(gm_22, 2), D("13.34"))
    check("M2_FY23煤化工CAS毛利率(%)", q(gm_23, 2), D("15.40"))
    check("M2_FY24煤化工CAS毛利率(%)", q(gm_24, 2), D("15.17"))
    check("M2_FY25煤化工CAS毛利率(%)", q(gm_25, 2), D("14.42"))
    check("M2_25H1煤化工CAS毛利率(%)", q(gm_25h1, 2), D("15.13"))
    check("M2_26H1煤化工CAS毛利率(%)", q(gm_26h1, 2), D("21.99"))

    # IFRS 毛利率校验
    ifrs_gm_24 = chem_seg["FY24"]["ifrs_gp"] / (chem_seg["FY24"]["rev_tot"] / D("100000")) * D("100")
    ifrs_gm_25 = chem_seg["FY25"]["ifrs_gp"] / (chem_seg["FY25"]["rev_tot"] / D("100000")) * D("100")
    ifrs_gm_25h1 = chem_seg["25H1"]["ifrs_gp"] / (chem_seg["25H1"]["rev_tot"] / D("100000")) * D("100")
    ifrs_gm_26h1 = chem_seg["26H1"]["ifrs_gp"] / (chem_seg["26H1"]["rev_tot"] / D("100000")) * D("100")
    check("M2_FY24煤化工IFRS毛利率(%)", q(ifrs_gm_24, 2), D("13.67"))
    check("M2_FY25煤化工IFRS毛利率(%)", q(ifrs_gm_25, 2), D("12.79"))
    check("M2_25H1煤化工IFRS毛利率(%)", q(ifrs_gm_25h1, 2), D("13.84"))
    check("M2_26H1煤化工IFRS毛利率(%)", q(ifrs_gm_26h1, 2), D("21.00"))

    # 成本构成拆解与 26H1 维修费下降贡献
    cost_comp = {
        "FY22": [D("128.08"), D("11.69"), D("28.34"), D("9.95"), D("8.96"), D("9.71")],
        "FY23": [D("113.03"), D("13.95"), D("28.62"), D("6.11"), D("7.81"), D("11.47")],
        "FY24": [D("101.81"), D("12.53"), D("28.96"), D("10.82"), D("7.35"), D("12.59")],
        "FY25": [D("86.41"), D("13.39"), D("29.62"), D("11.21"), D("7.69"), D("11.36")],
        "25H1": [D("42.12"), D("5.80"), D("14.87"), D("6.09"), D("3.89"), D("6.67")],
        "26H1": [D("46.58"), D("6.15"), D("14.93"), D("3.08"), D("3.98"), D("6.65")],
    }
    for k, arr in cost_comp.items():
        tgt = chem_seg[k]["cost"] if k == "FY22" else chem_seg[k]["cost_mda"]
        check(f"M2_{k}煤化工成本分项加总校验", sum(arr), tgt, D("0.01"))

    chem_gp_inc_26h1 = chem_seg["26H1"]["gp_mda"] - chem_seg["25H1"]["gp_mda"]
    chem_maint_drop_26h1 = cost_comp["25H1"][3] - cost_comp["26H1"][3]
    chem_maint_share_pct = chem_maint_drop_26h1 / chem_gp_inc_26h1 * D("100")
    check("M2_26H1化工毛利同比增量(亿元)", chem_gp_inc_26h1, D("8.78"))
    check("M2_26H1化工维修费同比下降(亿元)", chem_maint_drop_26h1, D("3.01"))
    check("M2_26H1维修费下降占毛利增量(%)", q(chem_maint_share_pct, 2), D("34.28"))

    # 剥离联营后并表自营煤化工真实税前利润 & ROA
    ex_assoc = {}
    for p in ["FY23", "FY24", "FY25", "25H1", "26H1"]:
        d = chem_seg[p]
        ex_ebt_yi = (d["ebt"] - d["assoc"]) / D("100000")
        op_ast_yi = (d["assets"] - d["ltei"]) / D("100000")
        assoc_share_ebt = d["assoc"] / d["ebt"] * D("100")
        roa_pre = ex_ebt_yi / op_ast_yi * D("100")
        ex_assoc[p] = {
            "ebt_yi": str(q(d["ebt"] / D("100000"), 2)),
            "assoc_yi": str(q(d["assoc"] / D("100000"), 2)),
            "assoc_share_of_ebt_pct": str(q(assoc_share_ebt, 2)),
            "ex_assoc_ebt_yi": str(q(ex_ebt_yi, 2)),
            "op_assets_yi": str(q(op_ast_yi, 2)),
            "ex_assoc_pretax_roa_pct": str(q(roa_pre, 2)),
        }
    check("M2_FY23剥离联营自营化工EBT(亿元)", D(ex_assoc["FY23"]["ex_assoc_ebt_yi"]), D("31.63"))
    check("M2_FY24剥离联营自营化工EBT(亿元)", D(ex_assoc["FY24"]["ex_assoc_ebt_yi"]), D("19.20"))
    check("M2_FY25剥离联营自营化工EBT(亿元)", D(ex_assoc["FY25"]["ex_assoc_ebt_yi"]), D("15.59"))
    check("M2_FY25联营占煤化工EBT(%)", D(ex_assoc["FY25"]["assoc_share_of_ebt_pct"]), D("39.65"))
    check("M2_FY25联营占煤化工分部净利(%)", q(chem_seg["FY25"]["assoc"] / chem_seg["FY25"]["np"] * D("100"), 2), D("44.27"))
    check("M2_FY25并表自营化工税前ROA(%)", D(ex_assoc["FY25"]["ex_assoc_pretax_roa_pct"]), D("3.27"))
    check("M2_FY23至FY25自营化工EBT累计降幅(%)", q(pct_chg(D("1558656"), D("3163177")), 2), D("-50.72"))
    check("M2_26H1剥离联营自营化工EBT(亿元)", D(ex_assoc["26H1"]["ex_assoc_ebt_yi"]), D("17.48"))
    check("M2_26H1自营化工EBT同比增速(%)", q(pct_chg(D("1748244"), D("903625")), 2), D("93.47"))

    # 验证化工分部联营投资收益与中天合创+延长榆能+旭阳能源精确闭合
    check("M2_FY24化工联营收益三家精确闭合", D("984584") - D("10927") + D("15076"), chem_seg["FY24"]["assoc"], D("0"))
    check("M2_FY25化工联营收益三家精确闭合", D("1049181") - D("66767") + D("41559"), chem_seg["FY25"]["assoc"], D("0"))
    check("M2_26H1化工联营收益三家精确闭合", D("622436") - D("22") + D("23257"), chem_seg["26H1"]["assoc"], D("0"))
    check("M2_FY25_IFRS与CAS化工联营投收差(亿元)", q((chem_seg["FY25"]["ifrs_assoc"] - chem_seg["FY25"]["assoc"]) / D("100000"), 2), D("-2.00"))
    check("M2_26H1_IFRS与CAS化工联营投收差(亿元)", q((chem_seg["26H1"]["ifrs_assoc"] - chem_seg["26H1"]["assoc"]) / D("100000"), 2), D("0.84"))

    results["module2_segment_dual_track"] = {
        "ex_assoc_summary": ex_assoc,
        "chem_gp_inc_26h1_yi": str(chem_gp_inc_26h1),
        "chem_maint_drop_26h1_yi": str(chem_maint_drop_26h1),
        "chem_maint_share_pct": str(q(chem_maint_share_pct, 2)),
    }

    # =========================================================================
    # 模块 3：四大化工产品量价成本演进、`FY25` IFRS 0.35% 破案、`26Q3` 反推与 11 月跟踪
    # =========================================================================
    po_series = [
        ("FY22", D("146.9"), D("7401"), D("6884"), None),
        ("FY23", D("147.9"), D("6907"), D("6375"), None),
        ("FY24", D("151.7"), D("6991"), D("6238"), D("6413")),
        ("FY25", D("138.1"), D("6337"), D("6136"), D("6315")),
        ("25H1", D("66.0"), D("6681"), D("6431"), D("6643")),
        ("26H1", D("76.5"), D("7017"), D("5674"), D("5816")),
        ("9M25", D("98.4"), D("6547"), D("6275"), None),
        ("9M26", D("115.7"), D("7258"), D("5865"), None),
    ]
    po_dict = {}
    for yr, vol, asp, cas_c, ifrs_c in po_series:
        gp_cas = asp - cas_c
        gm_cas = gp_cas / asp * D("100")
        tot_gp_yi = vol * gp_cas / D("10000")
        rec = {
            "vol_wt": str(vol), "asp": str(asp), "cas_cost": str(cas_c),
            "cas_gp_t": str(gp_cas), "cas_gm_pct": str(q(gm_cas, 2)),
            "est_gp_yi": str(q(tot_gp_yi, 2)),
        }
        if ifrs_c is not None:
            gp_ifrs = asp - ifrs_c
            rec["ifrs_cost"] = str(ifrs_c)
            rec["ifrs_gp_t"] = str(gp_ifrs)
            rec["ifrs_gm_pct"] = str(q(gp_ifrs / asp * D("100"), 2))
        po_dict[yr] = rec

    avg_po_4y = (D("517") + D("532") + D("753") + D("201")) / D("4")
    check("M3_FY22_25四年聚烯烃CAS平均吨毛利(元/t)", avg_po_4y, D("500.75"))
    check("M3_FY25聚烯烃CAS吨毛利与毛利率", D(po_dict["FY25"]["cas_gp_t"]), D("201"))
    check("M3_FY25聚烯烃IFRS吨毛利(元/t)", D(po_dict["FY25"]["ifrs_gp_t"]), D("22"))
    check("M3_FY25聚烯烃IFRS毛利率(%)", D(po_dict["FY25"]["ifrs_gm_pct"]), D("0.35"))
    check("M3_25H1聚烯烃IFRS吨毛利(元/t)", D(po_dict["25H1"]["ifrs_gp_t"]), D("38"))
    check("M3_26H1聚烯烃CAS吨毛利与IFRS吨毛利", D(po_dict["26H1"]["cas_gp_t"]) - D(po_dict["26H1"]["ifrs_gp_t"]), D("142"))
    check("M3_9M26聚烯烃CAS吨毛利与9M25倍比", q(D("1393") / D("272"), 2), D("5.12"))
    check("M3_9M26聚烯烃CAS毛利率(%)", D(po_dict["9M26"]["cas_gm_pct"]), D("19.19"))

    # 26Q3 单季反推（聚烯烃、PE、PP、尿素、甲醇、硝铵）
    products_h1_9m = [
        ("聚烯烃", D("76.5"), D("7017"), D("5674"), D("115.7"), D("7258"), D("5865")),
        ("聚乙烯(PE)", D("40.2"), D("6807"), D("5642"), D("60.2"), D("7029"), D("5830")),
        ("聚丙烯(PP)", D("36.3"), D("7250"), D("5710"), D("55.5"), D("7506"), D("5903")),
        ("自产尿素", D("108.7"), D("1828"), D("1280"), D("155.3"), D("1823"), D("1323")),
        ("甲醇(含自用)", D("100.1"), D("1868"), D("1370"), D("152.0"), D("1963"), D("1402")),
        ("硝铵", D("22.8"), D("1902"), D("1893"), D("38.0"), D("1795"), D("1546")),
    ]
    q3_chem = {}
    for name, vh, ph, ch, v9, p9, c9 in products_h1_9m:
        vq = v9 - vh
        pq = (v9 * p9 - vh * ph) / vq
        cq = (v9 * c9 - vh * ch) / vq
        gp_q3 = pq - cq
        q3_chem[name] = {
            "26H1_gp_t": str(ph - ch),
            "9M26_gp_t": str(p9 - c9),
            "26Q3_vol_wt": str(vq),
            "26Q3_asp": str(q(pq, 2)),
            "26Q3_cost": str(q(cq, 2)),
            "26Q3_gp_t": str(q(gp_q3, 2)),
        }

    check("M3_26Q3聚烯烃单季销量(万吨)", D(q3_chem["聚烯烃"]["26Q3_vol_wt"]), D("39.2"))
    check("M3_26Q3聚烯烃单季均价(元/t)", D(q3_chem["聚烯烃"]["26Q3_asp"]), D("7728.32"))
    check("M3_26Q3聚烯烃单季成本(元/t)", D(q3_chem["聚烯烃"]["26Q3_cost"]), D("6237.74"))
    check("M3_26Q3聚烯烃成本较26H1环比涨幅(%)", q(pct_chg(D(q3_chem["聚烯烃"]["26Q3_cost"]), D("5674")), 2), D("9.94"))
    check("M3_26Q3聚烯烃单季吨毛利(元/t)", D(q3_chem["聚烯烃"]["26Q3_gp_t"]), D("1490.58"))
    check("M3_26Q3聚丙烯单季吨毛利(元/t)", D(q3_chem["聚丙烯(PP)"]["26Q3_gp_t"]), D("1722.10"), D("0.05"))
    check("M3_26Q3尿素单季吨毛利(元/t)", D(q3_chem["自产尿素"]["26Q3_gp_t"]), D("388.01"), D("0.05"))
    check("M3_26Q3尿素吨毛利较26H1跌幅(%)", q(pct_chg(D(q3_chem["自产尿素"]["26Q3_gp_t"]), D("548")), 2), D("-29.20"))
    check("M3_26Q3甲醇单季内部转移价与吨利", D(q3_chem["甲醇(含自用)"]["26Q3_gp_t"]), D("682.46"), D("0.05"))
    check("M3_26Q3硝铵单季吨毛利(元/t)", D(q3_chem["硝铵"]["26Q3_gp_t"]), D("609.00"), D("0.05"))

    # 甲醇自用占比（9M26 & 26H1 & FY25）
    check("M3_FY25甲醇内部自用占比(%)", q(D("175.1") / D("196.3") * D("100"), 2), D("89.20"))
    check("M3_26H1甲醇内部自用占比(%)", q(D("99.8") / D("100.1") * D("100"), 2), D("99.70"))
    check("M3_9M26甲醇内部自用占比(%)", q(D("151.5") / D("152.0") * D("100"), 2), D("99.67"))

    # 11M26 月报异动追踪（20261117 & 20261215 月报）
    pe_10m_p, pp_10m_p = D("66.1"), D("62.5")
    pe_11m_p, pp_11m_p = D("74.0"), D("70.9")
    po_10m_p = pe_10m_p + pp_10m_p
    po_11_p = (pe_11m_p - pe_10m_p) + (pp_11m_p - pp_10m_p)
    po_10_p = (pe_10m_p - D("59.3")) + (pp_10m_p - D("56.0"))
    po_11m_p = pe_11m_p + pp_11m_p
    po_11m_s = D("74.2") + D("69.5")
    po_11m_25_s = D("63.0") + D("60.3")
    check("M3_1至10月聚烯烃月均产量(万吨)", q(po_10m_p / D("10"), 2), D("12.86"))
    check("M3_11月聚烯烃单月产量(万吨)", po_11_p, D("16.3"))
    check("M3_11月聚烯烃单月环比增速(%)", q(pct_chg(po_11_p, po_10_p), 2), D("22.56"))
    check("M3_11月聚烯烃单月同比增速(%)", q(pct_chg(po_11_p, D("6.4") + D("6.3")), 2), D("28.35"))
    check("M3_11M26聚烯烃累计产量(万吨)", po_11m_p, D("144.9"))
    check("M3_11M26聚烯烃累计销量(万吨)与同比(%)", q(pct_chg(po_11m_s, po_11m_25_s), 2), D("16.55"))

    # 9M26 煤化工四品合计估计毛利反推（验证煤化工弹性主力来源）
    gp_po_9m26 = D("115.7") * (D("7258") - D("5865")) / D("10000")
    gp_ur_9m26 = D("155.3") * (D("1823") - D("1323")) / D("10000")
    gp_an_9m26 = D("38.0") * (D("1795") - D("1546")) / D("10000")
    gp_me_ext_9m26 = D("0.5") * (D("1659") - D("1402")) / D("10000")
    check("M3_9M26聚烯烃四品估计毛利中聚烯烃份额", q(gp_po_9m26 / (gp_po_9m26 + gp_ur_9m26 + gp_an_9m26 + gp_me_ext_9m26) * D("100"), 2), D("64.88"))

    # 补充高精度油价成本分位点验证（煤耗 4.5t/t 聚烯烃 + 非煤加工固定成本锚）
    # 以 9M26 聚烯烃 CAS 成本 5,865 元/t（26Q3 6,238）为锚，坑口煤价变动 +100 元/t -> CTO 成本 +450 元/t
    cto_cost_coal450 = D("5865")  # 对应 9M26 约 450 元/t 坑口煤价基准
    cto_cost_coal350 = cto_cost_coal450 - D("450")
    cto_cost_coal550 = cto_cost_coal450 + D("450")
    # Brent 油价 $50 / $65 / $80 / $95 下石脑油裂解聚烯烃参考成本区间（仅作条件分位对照）
    # 按经验线性：65美元约6,100元/t，每15美元波动约+900元/t
    naphtha_65 = D("6100")
    naphtha_80 = D("7000")
    check("M3_坑口煤价350至550区间CTO单位成本(元/t)", cto_cost_coal550 - cto_cost_coal350, D("900"))
    check("M3_65美元油价下CTO相对油头成本优势(元/t)", naphtha_65 - cto_cost_coal450, D("235"))
    check("M3_80美元油价下CTO相对油头成本优势(元/t)", naphtha_80 - cto_cost_coal450, D("1135"))
    check("M3_9M26甲醇内部转移毛利总额(亿元)", q(D("151.5") * (D("1964") - D("1402")) / D("10000"), 2), D("8.51"))
    check("M3_9M26尿素与硝铵估计毛利(亿元)", q(gp_ur_9m26 + gp_an_9m26, 2), D("8.71"))
    check("M3_9M26聚烯烃估计毛利总额(亿元)", q(gp_po_9m26, 2), D("16.12"))

    results["module3_chemical_products"] = {
        "po_series": po_dict,
        "fy22_25_avg_po_cas_gp": str(avg_po_4y),
        "q3_26_standalone": q3_chem,
        "nov26_po_prod_wt": str(po_11_p),
        "m11_26_po_prod_wt": str(po_11m_p),
        "m11_26_po_sales_wt": str(po_11m_s),
    }

    # =========================================================================
    # 模块 4：榆林二期（238.88 亿 / CIP 220.87 亿）、液态阳光、乌审旗与 Capex 轨迹
    # =========================================================================
    yl_gross_yi = D("238.881321")
    yl_capex_incl_tax = D("228.094016")
    yl_int_feas = D("10.107033")
    yl_wc_feas = D("0.680272")
    yl_eq_cap = D("71.664396")
    yl_debt_feas = D("167.216925")
    yl_cip_budget_yi = D("220.87477")
    yl_cip_26h1_yi = D("136.64226")
    yl_cip_25ye_yi = D("98.77719")
    yl_cip_add_26h1_yi = yl_cip_26h1_yi - yl_cip_25ye_yi
    yl_cip_rem_yi = yl_cip_budget_yi - yl_cip_26h1_yi
    yl_budget_diff_yi = yl_cip_budget_yi - yl_gross_yi

    check("M4_榆林二期立项总投资三项加总校验", yl_capex_incl_tax + yl_int_feas + yl_wc_feas, yl_gross_yi, D("0.0001"))
    check("M4_榆林二期资本金与贷款比例校验(30%/70%)", yl_eq_cap + yl_debt_feas, yl_gross_yi, D("0.0001"))
    check("M4_榆林二期CIP口径vs含税立项差额(亿元)", q(yl_budget_diff_yi, 2), D("-18.01"))
    check("M4_榆林二期26H1_CIP新增投入(亿元)", q(yl_cip_add_26h1_yi, 2), D("37.87"))
    check("M4_榆林二期26H1工程进度(%)", q(yl_cip_26h1_yi / yl_cip_budget_yi * D("100"), 2), D("61.86"))
    check("M4_榆林二期CIP剩余待投(亿元)", q(yl_cip_rem_yi, 2), D("84.23"))

    # 转固折旧与利息负担（220.87477 亿原值、残值 4%、15/16/18 年）
    yl_dep_15y = yl_cip_budget_yi * D("0.96") / D("15")
    yl_dep_16y = yl_cip_budget_yi * D("0.96") / D("16")
    yl_dep_18y = yl_cip_budget_yi * D("0.96") / D("18")
    yl_dep_16y_per_t = yl_dep_16y * D("10000") / D("90")
    # 贷款规模取 70% CIP（或140–167亿），利率按 26H1 实际资本化率 2.47%
    yl_debt_mid = D("153.8")  # (140 + 167.2) / 2 或按 70% * 220.87 = 154.61 亿
    yl_debt_cip_70 = yl_cip_budget_yi * D("0.70")
    yl_int_annual = yl_debt_cip_70 * D("0.0247")
    yl_int_per_t = yl_int_annual * D("10000") / D("90")
    check("M4_榆林二期16年基准年折旧(亿元)", q(yl_dep_16y, 2), D("13.25"))
    check("M4_榆林二期16年单吨折旧(90万吨满产_元/t)", q(yl_dep_16y_per_t, 0), D("1472"))
    check("M4_榆林二期15年-18年折旧区间(亿元)", q(yl_dep_15y - yl_dep_18y, 2), D("2.36"))
    check("M4_榆林二期70%CIP贷款年利息(2.47%_亿元)", q(yl_int_annual, 2), D("3.82"))

    # 榆林二期达产 4×4 条件净利矩阵（吨毛利 [200, 600, 1200, 1800] × 负荷 [50%, 75%, 100%, 110%]）
    # 口径：90万吨设计产能；期间费用+税金附加 = 300元/t；停止资本化年财务费用 = 3.80亿元；西部大开发税率 = 15%；陕西公司100%持股
    yl_margins = [D("200"), D("600"), D("1200"), D("1800")]
    yl_loads = [D("0.50"), D("0.75"), D("1.00"), D("1.10")]
    yl_matrix = {}
    for m in yl_margins:
        row = {}
        for ld in yl_loads:
            vol_wt = D("90") * ld
            # 注意：若低于100%负荷，固定折旧未完全摊薄；此处以"标准满产口径吨毛利已含1472元折旧，低负荷需补计未摊折旧"更严谨！
            # 设满产含折旧吨毛利 m 是在 90 万吨下测算：即现金贡献 = (m + 1472.50 - 300) * vol - 13.25亿 - 3.80亿
            # 验证：在 ld=1.00 时，EBT = 90*(m - 300)/10000 - 3.80
            dep_fixed = yl_dep_16y  # 13.2525 亿
            dep_per_t_std = dep_fixed * D("10000") / D("90")  # 1472.50
            ebitda_t = m + dep_per_t_std - D("300")
            ebt_yi = vol_wt * ebitda_t / D("10000") - dep_fixed - D("3.80")
            np_100 = ebt_yi * D("0.85")
            np_80 = np_100 * D("0.80")
            row[f"load_{int(ld*100)}pct"] = {
                "vol_wt": str(q(vol_wt, 1)),
                "ebt_yi": str(q(ebt_yi, 2)),
                "np_100pct_yi": str(q(np_100, 2)),
                "np_80pct_yi": str(q(np_80, 2)),
            }
        yl_matrix[f"gm_{m}"] = row

    # 盈亏平衡吨毛利（满产 90 万t）：90*(m - 300)/10000 - 3.80 = 0 => m = 300 + 38000/90 = 722.22 元/t
    yl_be_gm_100 = D("300") + D("3.80") * D("10000") / D("90")
    check("M4_榆林二期满产税前盈亏平衡CAS吨毛利(元/t)", q(yl_be_gm_100, 2), D("722.22"))
    check("M4_榆林二期矩阵_FY25微利200x满产归母净利(亿元)", D(yl_matrix["gm_200"]["load_100pct"]["np_100pct_yi"]), D("-4.00"))
    check("M4_榆林二期矩阵_均值600x满产税前利润(亿元)", D(yl_matrix["gm_600"]["load_100pct"]["ebt_yi"]), D("-1.10"))
    check("M4_榆林二期矩阵_高景气1200x满产归母净利(亿元)", D(yl_matrix["gm_1200"]["load_100pct"]["np_100pct_yi"]), D("3.66"))
    check("M4_榆林二期矩阵_超景气1800x满产归母净利(亿元)", D(yl_matrix["gm_1800"]["load_100pct"]["np_100pct_yi"]), D("8.25"), D("0.02"))

    # 液态阳光 & 乌审旗煤电
    ls_budget = D("44.74")
    ls_cum_25 = D("17.04")
    ls_rem_25 = ls_budget - ls_cum_25
    ls_cap_meoh_wt = D("10")
    ls_unit_inv = ls_budget * D("10000") / ls_cap_meoh_wt  # 44,740 元/t
    ls_cost_feas = D("3000")
    ls_gap_vs_9m26 = D("1963") - ls_cost_feas
    wsq_budget = D("57.62")
    wsq_cum_25 = D("18.16")
    wsq_rem_25 = wsq_budget - wsq_cum_25
    wsq_unit_kw = wsq_budget * D("100000000") / D("1320000")  # 元/kW

    check("M4_液态阳光单位甲醇投资(元/t)", q(ls_unit_inv, 0), D("44740"))
    check("M4_液态阳光vs传统甲醇售价倒挂(元/t)", ls_gap_vs_9m26, D("-1037"))
    check("M4_液态阳光25YE待投(亿元)", ls_rem_25, D("27.70"))
    check("M4_乌审旗煤电单位造价(元/kW)", q(wsq_unit_kw, 0), D("4365"))
    check("M4_乌审旗煤电25YE待投(亿元)", wsq_rem_25, D("39.46"))

    # FY23-26H1 Capex 结构轨迹（亿元）
    capex_hist = {
        "FY23": {"tot": D("157.57"), "coal": D("116.12"), "chem": D("18.56"), "power": D("13.62"), "new_en": D("5.10"), "equip": D("4.12"), "other": D("0.05")},
        "FY24": {"tot": D("152.94"), "coal": D("72.22"), "chem": D("45.84"), "power": D("11.32"), "new_en": D("18.10"), "equip": D("5.32"), "other": D("0.14")},
        "FY25": {"tot": D("199.21"), "coal": D("68.21"), "chem": D("91.91"), "power": D("15.23"), "new_en": D("15.39"), "equip": D("5.87"), "other": D("2.60")},
        "26Plan": {"tot": D("213.26"), "coal": D("72.41"), "chem": D("84.85"), "power": D("21.86"), "new_en": D("26.75"), "equip": D("6.65"), "other": D("0.74")},
        "26H1": {"tot": D("97.34"), "coal": D("19.94"), "chem": D("51.42"), "power": D("8.70"), "new_en": D("15.78"), "equip": D("1.25"), "other": D("0.25")},
    }
    for k, v in capex_hist.items():
        check(f"M4_{k}_Capex板块加总校验", v["coal"] + v["chem"] + v["power"] + v["new_en"] + v["equip"] + v["other"], v["tot"], D("0.01"))

    check("M4_FY23非煤Capex占比(%)", q((D("157.57") - D("116.12")) / D("157.57") * D("100"), 2), D("26.31"))
    check("M4_FY25非煤Capex占比(%)", q((D("199.21") - D("68.21")) / D("199.21") * D("100"), 2), D("65.76"))
    check("M4_26H1化工煤电新能源三大转型占比(%)", q((D("51.42") + D("8.70") + D("15.78")) / D("97.34") * D("100"), 2), D("77.97"))
    check("M4_26H1全部非煤Capex占比(%)", q((D("97.34") - D("19.94")) / D("97.34") * D("100"), 2), D("79.52"))

    results["module4_major_projects"] = {
        "yulin_ph2_cip_rem_yi": str(q(yl_cip_rem_yi, 2)),
        "yulin_ph2_dep_16y_yi": str(q(yl_dep_16y, 2)),
        "yulin_ph2_breakeven_gm_t": str(q(yl_be_gm_100, 2)),
        "yulin_ph2_matrix": yl_matrix,
        "liquid_sunshine_unit_inv_t": str(q(ls_unit_inv, 0)),
        "wushenqi_unit_kw": str(q(wsq_unit_kw, 0)),
    }

    # =========================================================================
    # 模块 5：非煤实业排雷——煤矿装备失速与电力冷暖分化
    # =========================================================================
    equip_seg = {
        "FY23": {"val": D("114.3"), "rev": D("121.83"), "rev_ext": D("101.63"), "gp": D("21.75"), "ebt": D("7.88"), "np": D("6.80")},
        "FY24": {"val": D("103.5"), "rev": D("111.50"), "rev_ext": D("90.57"), "gp": D("19.46"), "ebt": D("6.23"), "np": D("5.60")},
        "FY25": {"val": D("92.1"), "rev": D("93.94"), "rev_ext": D("72.71"), "gp": D("20.28"), "ebt": D("7.91"), "np": D("6.67")},
        "25H1": {"val": D("48.2"), "rev": D("47.67"), "rev_ext": D("39.34"), "gp": D("9.51"), "ebt": D("4.65"), "np": D("3.66")},
        "26H1": {"val": D("39.5"), "rev": D("39.60"), "rev_ext": D("34.17"), "gp": D("7.33"), "ebt": D("2.62"), "np": D("1.49")},
    }
    check("M5_FY25煤机内部销售占比(%)", q(D("21.23") / D("93.94") * D("100"), 2), D("22.60"))
    check("M5_26H1煤机内部销售占比(%)", q((D("39.60") - D("34.17")) / D("39.60") * D("100"), 2), D("13.71"))
    check("M5_26H1煤机EBT同比降幅(%)", q(pct_chg(D("262396"), D("464541")), 2), D("-43.52"))
    check("M5_26H1煤机净利同比降幅(%)", q(pct_chg(D("148553"), D("366166")), 2), D("-59.43"))
    check("M5_26H1煤机分部有效税率(%)", q(D("113843") / D("262396") * D("100"), 2), D("43.39"))
    check("M5_26H1煤机合同资产增长(%)与坏账率(%)", q(pct_chg(D("2977844"), D("2457022")), 2), D("21.20"))
    check("M5_26H1煤机合同资产减值率(%)", q(D("14092") / D("2991936") * D("100"), 2), D("0.47"))
    # 月报：9M26=56.0 (-22.3%), 10M=58.7 (10月=2.7, -64.0%), 11M=61.8 (11月=3.1, -52.3%, 11M=-28.2%)
    check("M5_10月与11月煤机产值增量检验", D("58.7") - D("56.0") + D("61.8") - D("58.7"), D("5.8"))
    check("M5_11M26煤机产值同比精准计算(%)", q(pct_chg(D("61.8"), D("86.1")), 2), D("-28.22"))

    # 电力与其他分部
    pwr_gen_24 = D("180.0") - D("46.4")
    pwr_ebt_24 = D("10.83") - D("7.25")
    pwr_gen_25h1 = D("86.2") - D("8.3")
    check("M5_FY24推算电力发电量(亿kWh)", pwr_gen_24, D("133.6"))
    check("M5_FY25发电量同比增速(%)", q(pct_chg(D("180.0"), pwr_gen_24), 2), D("34.73"))
    check("M5_FY25电力EBT同比增速(%)", q(pct_chg(D("10.83"), pwr_ebt_24), 2), D("202.51"))
    check("M5_26H1发电量同比增速(%)", q(pct_chg(D("86.2"), pwr_gen_25h1), 2), D("10.65"))
    check("M5_26H1其他分部参股联营投收骤降(%)", q(pct_chg(D("130796"), D("275850")), 2), D("-52.58"))

    results["module5_equip_and_power"] = {
        "equip_m11_26_val_yi": "61.8",
        "equip_m11_26_yoy_pct": "-28.22",
        "equip_26h1_np_yoy_pct": str(q(pct_chg(D("148553"), D("366166")), 2)),
        "equip_26h1_etr_pct": str(q(D("113843") / D("262396") * D("100"), 2)),
        "power_fy25_ebt_yi": "10.83",
        "power_26h1_ebt_yi": "5.49",
    }

    # =========================================================================
    # 模块 6：350.54 亿（26Q3 351.75 亿）长期股权投资全穿透拆壳与三表闭合
    # =========================================================================
    # 26H1 末全部 33 家长期股权投资按四大分部精确归集（千元，26H1 p.125 & p.205）
    ltei_26h1_pools = {
        "coal_pool": {
            "禾草沟煤业": D("1965928"), "华晋焦煤": D("5773455"), "平朔发展": D("921235"),
            "达海庙煤炭开发": D("700000"), "甘肃天大": D("181798"), "甘肃煤炭交易": D("5745"),
            "乌审旗特矿山": D("3443"),
        },
        "chem_pool": {
            "中天合创": D("12036052"), "延长榆能": D("2532944"), "旭阳能源": D("1583943"),
        },
        "equip_pool": {
            "西煤机": D("702851"), "石煤机": D("495594"), "抚煤机": D("214730"),
            "延安科技": D("3576"), "中煤智慧科技": D("4800"),
        },
        "other_pool": {
            "蒙冀铁路": D("2322245"), "舟山煤电": D("1369260"), "苏晋能源": D("787125"),
            "鄂州发电": D("649285"), "鄂尔多斯南部铁路": D("436658"), "京唐港": D("424453"),
            "中煤华能": D("300700"), "平朔路达": D("247969"), "华朔金石母基金": D("205980"),
            "中信码头": D("187563"), "呼准鄂铁路": D("166875"), "黄河供水": D("161646"),
            "新疆五彩湾": D("134069"), "平朔煤矸石": D("118841"), "中电神头": D("111204"),
            "大同路达": D("67258"), "华晋能源": D("49147"), "中煤智联": D("32643"),
            # 丰沛铁路 47,460 已全额减值，净额 0
        },
    }
    pool_sums = {k: sum(v.values()) for k, v in ltei_26h1_pools.items()}
    check("M6_26H1煤炭池长投分部精确闭合", pool_sums["coal_pool"], D("9551604"), D("0"))
    check("M6_26H1煤化池长投分部精确闭合", pool_sums["chem_pool"], D("16152939"), D("0"))
    check("M6_26H1煤机池长投分部精确闭合", pool_sums["equip_pool"], D("1421551"), D("0"))
    check("M6_26H1其他池长投分部精确闭合", pool_sums["other_pool"], D("7772921"), D("0"))
    tot_seg_ltei_26h1 = sum(pool_sums.values())
    eq_split_rights = D("155259")
    check("M6_26H1全部33家+股权分置流通权=报表总长投", tot_seg_ltei_26h1 + eq_split_rights, D("35054274"), D("0"))

    # 三表分红闭合（23AR/24AR/25AR/26H1/26Q3）
    div_reconcile = [
        ("FY23", D("2991763"), D("2654142"), D("2716222")),
        ("FY24", D("2556369"), D("1699467"), D("1702835")),
        ("FY25", D("2206351"), D("425246"), D("426379")),
        ("26H1", D("1211094"), D("862000"), D("812000")),
    ]
    div_summary = {}
    for p, inc, decl, cf in div_reconcile:
        decl_ratio = decl / inc * D("100")
        cf_ratio = cf / inc * D("100")
        gap = decl - cf
        div_summary[p] = {
            "inc_yi": str(q(inc / D("100000"), 2)),
            "decl_yi": str(q(decl / D("100000"), 2)),
            "cf_yi": str(q(cf / D("100000"), 2)),
            "decl_ratio_pct": str(q(decl_ratio, 2)),
            "cf_ratio_pct": str(q(cf_ratio, 2)),
            "decl_minus_cf_wan": str(q(gap / D("10"), 2)),
        }
    check("M6_FY23联营宣告分红率(%)", D(div_summary["FY23"]["decl_ratio_pct"]), D("88.71"))
    check("M6_FY24联营宣告分红率(%)", D(div_summary["FY24"]["decl_ratio_pct"]), D("66.48"))
    check("M6_FY25联营宣告分红率(%)", D(div_summary["FY25"]["decl_ratio_pct"]), D("19.27"))
    check("M6_26H1联营宣告分红率(%)", D(div_summary["26H1"]["decl_ratio_pct"]), D("71.18"))
    check("M6_26H1联营CF实收分红率(%)", D(div_summary["26H1"]["cf_ratio_pct"]), D("67.05"))
    # 绝杀闭合：26H1 宣告 862,000 千元 vs CF 实收 812,000 千元 = 精确差额 50,000 千元 = 26H1 p.199 应收禾草沟煤业股利 50,000 千元！
    check("M6_26H1宣告vs实收股利精确差额=禾草沟未收股利(千元)", D("862000") - D("812000"), D("50000"), D("0"))
    # 9M26 CF 实收 1,008,000 千元 -> 26Q3 单季实收 = 196,000 千元
    check("M6_26Q3单季实收联营股利(亿元)", q((D("1008000") - D("812000")) / D("100000"), 2), D("1.96"))

    # 核心三参股深度指标（中天合创、华晋焦煤、禾草沟煤业）
    # 中天合创 (38.75%): FY23->26H1 负债 250.27 -> 206.66 -> 172.85 -> 165.72 亿
    zthc_liab_drop = (D("25027158") - D("16572338")) / D("100000")
    zthc_dr_23 = D("25027158") / D("52287183") * D("100")
    zthc_dr_26h1 = D("16572338") / D("47633112") * D("100")
    zthc_div_gross_26h1 = D("562000") / D("0.3875") / D("100000")
    zthc_payout_26h1 = zthc_div_gross_26h1 / (D("1606286") / D("100000")) * D("100")
    check("M6_中天合创2年半降债规模(亿元)", q(zthc_liab_drop, 2), D("84.55"))
    check("M6_中天合创负债率由23YE降至26H1(%)", q(zthc_dr_26h1, 2), D("34.79"))
    check("M6_中天合创26H1净利同比增速(%)", q(pct_chg(D("1606286"), D("1303645")), 2), D("23.21"))
    check("M6_中天合创26H1反推全体派息(亿元)", q(zthc_div_gross_26h1, 2), D("14.50"))
    check("M6_中天合创26H1净利率(%)", q(D("1606286") / D("9158798") * D("100"), 2), D("17.54"))

    # 华晋焦煤 (49%):
    hjjm_payout_25 = D("191302") / (D("753367") * D("0.49")) * D("100")
    check("M6_华晋焦煤26H1净利同比增速(%)", q(pct_chg(D("455342"), D("328061")), 2), D("38.80"))
    check("M6_华晋焦煤FY25派现率(%)", q(hjjm_payout_25, 2), D("51.82"), D("0.8"))
    check("M6_华晋焦煤26H1净利率(%)", q(D("455342") / D("3024787") * D("100"), 2), D("15.05"))
    check("M6_华晋焦煤26H1资产负债率(%)", q(D("10148424") / D("24565073") * D("100"), 2), D("41.31"))

    # 禾草沟煤业 (50%):
    check("M6_禾草沟FY25营收与净利暴跌(%)", q(pct_chg(D("69881"), D("1044856")), 2), D("-93.31"))
    check("M6_禾草沟26H1净利同比增速(%)", q(pct_chg(D("264419"), D("66109")), 2), D("300.00"), D("0.05"))

    # 延长榆能 (15.83%) 连续亏损及 26H1 敞口：
    # 推算总亏：(-96993 - 10927 - 66767 - 22) / 0.1583
    yyn_cum_loss_attr = D("-96993") - D("10927") - D("66767") - D("22")
    yyn_cum_loss_tot = yyn_cum_loss_attr / D("0.1583") / D("100000")
    check("M6_延长榆能3年半归属中煤累计亏损(亿元)", q(yyn_cum_loss_attr / D("100000"), 2), D("-1.75"))
    check("M6_延长榆能3年半倒推单体累计亏损(亿元)", q(yyn_cum_loss_tot, 2), D("-11.04"))

    # 隐性风险敞口汇总（26H1 千元）
    guar_tot_26h1 = D("757466") + D("256400")
    sz_mgs_exp_26h1 = D("957257") + D("160345")  # 其他应收借款 + 应收账款
    sz_mgs_bad_26h1 = D("957") + D("146")
    fmj_div_rec_26h1 = D("221583")
    inv_commit_26h1 = D("4.81") + D("0.32") + D("8.00")
    check("M6_26H1对外参股担保合计(亿元)", q(guar_tot_26h1 / D("100000"), 2), D("10.14"))
    check("M6_26H1朔州煤矸石总敞口(亿元)", q(sz_mgs_exp_26h1 / D("100000"), 2), D("11.18"))
    check("M6_26H1朔州煤矸石综合坏账计提率(%)", q(sz_mgs_bad_26h1 / sz_mgs_exp_26h1 * D("100"), 2), D("0.10"))
    check("M6_26H1抚煤机超期应收股利占自身长投净值(%)", q(fmj_div_rec_26h1 / D("214730") * D("100"), 2), D("103.19"))
    check("M6_26H1剩余对外出资承诺合计(亿元)", inv_commit_26h1, D("13.13"))

    results["module6_associates_and_exposures"] = {
        "pool_sums_26h1_yi": {k: str(q(v / D("100000"), 2)) for k, v in pool_sums.items()},
        "div_reconcile": div_summary,
        "zthc_liab_drop_yi": str(q(zthc_liab_drop, 2)),
        "yyn_cum_loss_tot_yi": str(q(yyn_cum_loss_tot, 2)),
        "guar_tot_26h1_yi": str(q(guar_tot_26h1 / D("100000"), 2)),
        "sz_mgs_exp_26h1_yi": str(q(sz_mgs_exp_26h1 / D("100000"), 2)),
        "inv_commit_26h1_yi": str(inv_commit_26h1),
    }

    # =========================================================================
    # 模块 7：三大“梦想期权”防双计分层重估（保守 / 基准 / 乐观）
    # =========================================================================
    # 期权 1：五大工程收尾后 Capex 退坡与现金流释放（官方锚 150-200 亿 vs 213 亿）
    opt1 = {"cons": D("-50"), "base": D("60"), "opt": D("150")}
    # 期权 2：榆林二期 + 液态阳光 + 乌审旗煤电/新能源两个联营（扣减剩余未投 ~151 亿及已进BV之CIP的净超额NPV）
    # 精确检验剩余未投：榆林二期 84.23 + 液态阳光25YE 27.70 + 乌审旗25YE 39.46 = 151.39 亿元（注意液态/乌审旗26H1又继续投了一部分，实际未投略低于151亿）
    rem_capex_3proj = yl_cip_rem_yi + ls_rem_25 + wsq_rem_25
    check("M7_三大项目近似剩余Capex锚(亿元)", q(rem_capex_3proj, 2), D("151.39"))
    opt2 = {"cons": D("-60"), "base": D("20"), "opt": D("95")}
    # 期权 3：央企市值管理（分红率由 30%-35% 升至 45%-50% + H 股折价回购注销）
    # 精确测算：TTM 归母 181.50 亿，若分红率升至 50% -> 分红总额 90.75 亿，每股 0.6845 元
    div_50pct_yi = ttm_cas_np_p_yi * D("0.50")
    dps_50pct = div_50pct_yi * D("100000000") / shares_tot
    h_yield_pre_50 = dps_50pct / h_price_cny * D("100")
    h_yield_post20_50 = h_yield_pre_50 * D("0.80")
    # 若年用 30 亿按 H 股 9.0336 元回购注销：
    buyback_amt_yi = D("30")
    buyback_shares_yi = buyback_amt_yi / h_price_cny
    eps_accretion_pct = (shares_tot / (shares_tot - buyback_shares_yi * D("100000000")) - D("1")) * D("100")
    new_bvps_yi = (eq_26q3_yi - buyback_amt_yi) / (shares_tot / D("100000000") - buyback_shares_yi)
    bvps_accretion_pct = pct_chg(new_bvps_yi, bvps_26q3)
    h_float_absorb_pct = buyback_shares_yi / (D("2086380000") / D("100000000")) * D("100")
    check("M7_50%分红下H股税前股息率(%)", q(h_yield_pre_50, 2), D("7.58"))
    check("M7_50%分红下港股通20%税后股息率(%)", q(h_yield_post20_50, 2), D("6.06"))
    check("M7_30亿H股注销回购年购股数(亿股)", q(buyback_shares_yi, 2), D("3.32"))
    check("M7_30亿H股注销单年EPS增厚(%)", q(eps_accretion_pct, 2), D("2.57"))
    check("M7_30亿H股注销单年BVPS增厚(%)", q(bvps_accretion_pct, 2), D("0.74"))
    check("M7_30亿H股回购占H公共浮盘(%)", q(h_float_absorb_pct, 2), D("15.92"))
    opt3 = {"cons": D("0"), "base": D("60"), "opt": D("180")}

    tot_opt = {k: opt1[k] + opt2[k] + opt3[k] for k in ("cons", "base", "opt")}
    tot_opt_ps = {k: tot_opt[k] * D("100000000") / shares_tot for k in ("cons", "base", "opt")}
    check("M7_三大期权保守合计(亿元)", tot_opt["cons"], D("-110"))
    check("M7_三大期权基准合计(亿元)", tot_opt["base"], D("140"))
    check("M7_三大期权乐观合计(亿元)", tot_opt["opt"], D("425"))
    check("M7_三大期权每股范围(元/股)", q(tot_opt_ps["opt"], 2), D("3.21"))
    check("M7_三大期权基准占全A/全H市值(%)", q(tot_opt["base"] / mv_all_h_yi * D("100"), 2), D("11.69"))
    check("M7_三大期权乐观占全H市值(%)", q(tot_opt["opt"] / mv_all_h_yi * D("100"), 2), D("35.48"))

    results["module7_dream_options"] = {
        "opt1_capex_taper_yi": {k: str(v) for k, v in opt1.items()},
        "opt2_yulin_ls_wsq_yi": {k: str(v) for k, v in opt2.items()},
        "opt3_payout_buyback_yi": {k: str(v) for k, v in opt3.items()},
        "total_yi": {k: str(v) for k, v in tot_opt.items()},
        "total_per_share_cny": {k: str(q(v, 2)) for k, v in tot_opt_ps.items()},
        "h_50pct_div_yield_pre_pct": str(q(h_yield_pre_50, 2)),
        "h_50pct_div_yield_post20_pct": str(q(h_yield_post20_50, 2)),
        "h_30yi_buyback_eps_accretion_pct": str(q(eps_accretion_pct, 2)),
    }

    # =========================================================================
    # 模块 8：2027E–2028E 煤化工+联营综合盈利贡献接口（供第 4、6 章）
    # =========================================================================
    # 存量煤化工(145万t PO + 210万t 尿素 + 55万t 硝铵) + 榆林二期(27E 50%负荷=45万t / 28E 100%=90万t) + 联营池
    # 四档情景：低迷 / 稳态中枢 / 景气延续 / 高油价共振
    scenarios_27_28 = [
        ("S1_行业低迷(PO吨毛利200)", D("200"), D("350"), D("150"), D("15.0")),
        ("S2_四年均值(PO吨毛利600)", D("600"), D("450"), D("250"), D("21.0")),
        ("S3_偏强修复(PO吨毛利1200)", D("1200"), D("500"), D("300"), D("24.0")),
        ("S4_高油共振(PO吨毛利1600)", D("1600"), D("550"), D("350"), D("28.0")),
    ]
    chem_assoc_proj = {}
    for sname, po_gm, ur_gm, an_gm, assoc_ebt in scenarios_27_28:
        # 存量化工 EBT = (145*po_gm + 210*ur_gm + 55*an_gm)/10000 - 期间费用约7.0亿(含税金及管理研发财务)
        exist_gp = (D("145") * po_gm + D("210") * ur_gm + D("55") * an_gm) / D("10000")
        exist_ebt = exist_gp - D("7.00")
        # 榆林二期 27E (50%负荷) & 28E (100%负荷)
        yl_27_ebt = D("45") * (po_gm + D("1472.50") - D("300")) / D("10000") - D("13.2525") - D("3.80")
        yl_28_ebt = D("90") * (po_gm + D("1472.50") - D("300")) / D("10000") - D("13.2525") - D("3.80")
        tot_27_ebt = exist_ebt + yl_27_ebt + assoc_ebt
        tot_28_ebt = exist_ebt + yl_28_ebt + assoc_ebt
        chem_assoc_proj[sname] = {
            "exist_chem_ebt_yi": str(q(exist_ebt, 2)),
            "yl2_27e_ebt_yi": str(q(yl_27_ebt, 2)),
            "yl2_28e_ebt_yi": str(q(yl_28_ebt, 2)),
            "assoc_ebt_yi": str(q(assoc_ebt, 2)),
            "total_27e_ebt_yi": str(q(tot_27_ebt, 2)),
            "total_28e_ebt_yi": str(q(tot_28_ebt, 2)),
        }
    check("M8_低迷情景28E化工+联营合计EBT(亿元)", D(chem_assoc_proj["S1_行业低迷(PO吨毛利200)"]["total_28e_ebt_yi"]), D("14.38"), D("0.05"))
    check("M8_四年均值28E化工+联营合计EBT(亿元)", D(chem_assoc_proj["S2_四年均值(PO吨毛利600)"]["total_28e_ebt_yi"]), D("32.42"), D("0.05"))
    check("M8_偏强修复28E化工+联营合计EBT(亿元)", D(chem_assoc_proj["S3_偏强修复(PO吨毛利1200)"]["total_28e_ebt_yi"]), D("50.85"), D("0.05"))

    results["module8_27_28_projection"] = chem_assoc_proj

    # 汇总检查
    total_checks = len(CHECKS)
    failed = [c for c in CHECKS if not c["pass"]]
    results["checks"] = {
        "total": total_checks,
        "passed": total_checks - len(failed),
        "failed": len(failed),
        "failures": failed,
    }

    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Total checks: {total_checks} | Passed: {total_checks - len(failed)} | Failed: {len(failed)}")
    if failed:
        for f in failed:
            print("FAIL:", f)
        raise SystemExit(1)
    print(f"JSON written to: {OUT_PATH}")


if __name__ == "__main__":
    main()
