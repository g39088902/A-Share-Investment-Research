#!/usr/bin/env python3
"""
紫金矿业（601899.SH / 02899.HK）第 1 章 28 位 Decimal 零残差复算与校验脚本
基准日：2026-12-24（沿用立项冻结锚：A股 25.06 元 / H股 24.980 港元 = 21.3691 元）
输出：紫金矿业_第一章资源地图卡莫阿与嵌套拆壳复算_20261224.json
说明：纯标准库、无外部临时目录依赖，仅作研究核验，不构成投资建议，不设目标价、不分配主观概率。
"""

from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 28

D = Decimal
E8 = D("100000000")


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
# 0. 立项冻结锚（2026-12-24，与立项复算 JSON 完全一致）
# ============================================================
px_a = D("25.06")
px_h_hkd = D("24.980")
fx_usd = D("6.7040")
fx_hkd = D("0.85545")
fx_cad = D("4.6675")
px_h_cny = px_h_hkd * fx_hkd
shares_issued = D("26590798241")
mv_a_yi = (px_a * shares_issued) / E8
mv_h_yi = (px_h_cny * shares_issued) / E8
check_eq("A股市值冻结锚(亿)", mv_a_yi, D("6663.65"), D("0.05"))
check_eq("H股市值冻结锚(亿CNY)", mv_h_yi, D("5682.23"), D("0.05"))
check_eq("A/H溢价冻结锚(%)", (px_a / px_h_cny - D("1")) * D("100"), D("17.27"), D("0.02"))

# ============================================================
# 1. 合并分部剥壳与冶炼噪音隔离（HK25 p.24-25 & 26H1 p.244-245）
# ============================================================
seg_24 = {
    "mining_ext": D("74089365354") / E8, "mining_tot": D("95360053889") / E8, "mining_prof": D("35841914043") / E8,
    "ref_ext": D("181141823725") / E8, "ref_tot": D("201367589325") / E8, "ref_prof": D("14123607724") / E8,
    "trade_ext": D("29386475085") / E8, "trade_prof": D("119286342") / E8,
    "other_ext": D("19022292989") / E8, "other_prof": D("657450246") / E8,
    "total_rev": D("303639957153") / E8, "total_prof": D("50742258355") / E8,
}
seg_25 = {
    "mining_ext": D("109977556345") / E8, "mining_tot": D("138271672956") / E8, "mining_prof": D("61421712461") / E8,
    "ref_ext": D("165858644874") / E8, "ref_tot": D("189683879295") / E8, "ref_prof": D("19784371291") / E8,
    "trade_ext": D("29212610830") / E8, "trade_prof": D("370899556") / E8,
    "other_ext": D("44030270803") / E8, "other_prof": D("755051570") / E8,
    "total_rev": D("349079082852") / E8, "total_prof": D("82332034878") / E8,
}
seg_26h1 = {
    "mining_ext": D("79029777523") / E8, "mining_tot": D("96597377604") / E8, "mining_prof": D("46095597239") / E8,
    "ref_ext": D("82516018235") / E8, "ref_tot": D("102275242265") / E8, "ref_prof": D("1462572839") / E8,
    "trade_ext": D("16890105904") / E8, "trade_prof": D("206461211") / E8,
    "other_ext": D("15742556968") / E8, "other_prof": D("2048061727") / E8,
    "elim": D("-92369105115") / E8,
    "total_rev": D("194178458630") / E8, "total_prof": D("49812693016") / E8,
}
seg_25h1 = {
    "mining_ext": D("48079448338") / E8, "mining_prof": D("24823258919") / E8,
    "ref_ext": D("92689745190") / E8, "ref_prof": D("799669931") / E8,
    "trade_ext": D("13454543310") / E8, "trade_prof": D("166409409") / E8,
    "other_ext": D("13487116393") / E8, "other_prof": D("2855703491") / E8,
    "total_rev": D("167710853231") / E8, "total_prof": D("28645041750") / E8,
}

check_eq("FY24分部对外收入闭合", seg_24["mining_ext"]+seg_24["ref_ext"]+seg_24["trade_ext"]+seg_24["other_ext"], seg_24["total_rev"], D("0.0001"))
check_eq("FY24分部利润闭合", seg_24["mining_prof"]+seg_24["ref_prof"]+seg_24["trade_prof"]+seg_24["other_prof"], seg_24["total_prof"], D("0.0001"))
check_eq("FY25分部对外收入闭合", seg_25["mining_ext"]+seg_25["ref_ext"]+seg_25["trade_ext"]+seg_25["other_ext"], seg_25["total_rev"], D("0.0001"))
check_eq("FY25分部利润闭合", seg_25["mining_prof"]+seg_25["ref_prof"]+seg_25["trade_prof"]+seg_25["other_prof"], seg_25["total_prof"], D("0.0001"))
check_eq("26H1分部对外收入闭合", seg_26h1["mining_ext"]+seg_26h1["ref_ext"]+seg_26h1["trade_ext"]+seg_26h1["other_ext"], seg_26h1["total_rev"], D("0.0001"))
check_eq("26H1分部利润闭合(=合并净利润)", seg_26h1["mining_prof"]+seg_26h1["ref_prof"]+seg_26h1["trade_prof"]+seg_26h1["other_prof"], seg_26h1["total_prof"], D("0.0001"))
check_eq("25H1分部对外收入闭合", seg_25h1["mining_ext"]+seg_25h1["ref_ext"]+seg_25h1["trade_ext"]+seg_25h1["other_ext"], seg_25h1["total_rev"], D("0.0001"))
check_eq("25H1分部利润闭合", seg_25h1["mining_prof"]+seg_25h1["ref_prof"]+seg_25h1["trade_prof"]+seg_25h1["other_prof"], seg_25h1["total_prof"], D("0.0001"))

check_eq("FY25矿产品+冶炼分部利润占比(%)", pct(seg_25["mining_prof"]+seg_25["ref_prof"], seg_25["total_prof"]), D("98.63"), D("0.02"))
check_eq("26H1矿产品分部利润占合并净利(%)", pct(seg_26h1["mining_prof"], seg_26h1["total_prof"]), D("92.54"), D("0.02"))
check_eq("26H1冶炼分部利润占合并净利(%)", pct(seg_26h1["ref_prof"], seg_26h1["total_prof"]), D("2.94"), D("0.02"))
check_eq("26H1矿山分部对外收入占比(%)", pct(seg_26h1["mining_ext"], seg_26h1["total_rev"]), D("40.70"), D("0.02"))
check_eq("26H1矿山分部利润YoY(%)", (seg_26h1["mining_prof"]/seg_25h1["mining_prof"] - D("1"))*D("100"), D("85.70"), D("0.05"))
check_eq("26H1贸易分部对外利润率(%)", pct(seg_26h1["trade_prof"], seg_26h1["trade_ext"]), D("1.22"), D("0.02"))
check_eq("26H1冶炼分部对外利润率(%)", pct(seg_26h1["ref_prof"], seg_26h1["ref_ext"]), D("1.77"), D("0.02"))

prods_9m26 = [
    ("金锭(矿山)", D("40663"), D("995.77"), D("356.96"), D("1000"), D("64.15")),
    ("金精矿(矿山)", D("26130"), D("903.25"), D("207.60"), D("1000"), D("77.02")),
    ("铜精矿(矿山)", D("547769"), D("84545"), D("25075"), D("1"), D("70.34")),
    ("电积铜(矿山)", D("69930"), D("91828"), D("37904"), D("1"), D("58.72")),
    ("电解铜(矿山)", D("87208"), D("92327"), D("38870"), D("1"), D("57.90")),
    ("矿山产锌", D("254468"), D("18392"), D("9941"), D("1"), D("45.95")),
    ("矿山产银", D("342961"), D("12.81"), D("2.34"), D("1000"), D("81.75")),
    ("锂盐(矿山)", D("33602"), D("127719"), D("48416"), D("1"), D("62.09")),
    ("锂精矿(矿山)", D("29455"), D("69107"), D("15202"), D("1"), D("78.00")),
]
mining_rev_9m26 = D("0")
mining_gp_9m26 = D("0")
prod_out = []
for name, vol, px, cost, mult, gm_rep in prods_9m26:
    rev_yi = (vol * mult * px) / E8
    cost_yi = (vol * mult * cost) / E8
    gp_yi = rev_yi - cost_yi
    gm_calc = pct(gp_yi, rev_yi)
    check_eq(f"9M26_{name}_毛利率校验", gm_calc, gm_rep, D("0.10"))
    mining_rev_9m26 += rev_yi
    mining_gp_9m26 += gp_yi
    prod_out.append({"name": name, "rev_yi": rf(rev_yi, 2), "cost_yi": rf(cost_yi, 2), "gp_yi": rf(gp_yi, 2), "gm_pct": rf(gm_calc, 2)})

smelt_cu_rev = D("496567") * D("92687") / E8
smelt_cu_gp = D("496567") * (D("92687") - D("91794")) / E8
smelt_zn_rev = D("257763") * D("21880") / E8
smelt_zn_gp = D("257763") * (D("21880") - D("22932")) / E8
check_eq("9M26冶炼铜毛利率校验", pct(smelt_cu_gp, smelt_cu_rev), D("0.96"), D("0.02"))
check_eq("9M26冶炼锌毛利率校验", pct(smelt_zn_gp, smelt_zn_rev), D("-4.81"), D("0.02"))
check_eq("9M26九大矿产品合计毛利率(%)", pct(mining_gp_9m26, mining_rev_9m26), D("68.38"), D("2.50"))

mix_26h1 = {"金": (D("41.2"), D("41.7")), "铜": (D("32.6"), D("33.8")), "锂": (D("2.2"), D("3.4")), "锌铅": (D("3.0"), D("1.7")), "白银": (D("2.0"), D("3.9")), "钼钨铁钴硫等": (D("19.0"), D("15.5"))}
check_eq("26H1各矿种营收占比合计=100%", sum(v[0] for v in mix_26h1.values()), D("100.0"), D("0.1"))
check_eq("26H1各矿种毛利占比合计=100%", sum(v[1] for v in mix_26h1.values()), D("100.0"), D("0.1"))
check_eq("26H1金+铜毛利合计(%)", mix_26h1["金"][1] + mix_26h1["铜"][1], D("75.5"), D("0.1"))

mix_fy25 = {"金": (D("44.43"), D("40.89")), "铜": (D("27.62"), D("34.49")), "锌铅": (D("3.33"), D("1.81")), "银钼钨铁硫及其他(含锂)": (D("24.62"), D("22.81"))}
check_eq("FY25各矿种营收占比合计=100%", sum(v[0] for v in mix_fy25.values()), D("100.0"), D("0.01"))
check_eq("FY25各矿种毛利占比合计=100%", sum(v[1] for v in mix_fy25.values()), D("100.0"), D("0.01"))

# ============================================================
# 2. 五大矿种保有资源储量与巨龙 2026-12-24 新增备案更新
# ============================================================
res_25 = [
    ("铜(Mt)", D("56.6129"), D("109.6762"), D("44.6302"), D("86.2116"), D("52")),
    ("金(t)", D("1996.25"), D("4610.48"), D("1637.91"), D("3848.06"), D("43")),
    ("锂LCE(Mt)", D("7.9675"), D("18.8258"), D("5.5920"), D("15.1136"), D("42")),
    ("银(t)", D("3231.37"), D("31939.76"), D("2015.77"), D("21903.16"), D("10")),
    ("钼(Mt)", D("2.6638"), D("4.9858"), D("1.6352"), D("3.0586"), D("53")),
    ("锌(Mt)", D("6.9051"), D("11.2169"), D("6.2501"), D("9.6455"), D("62")),
    ("铅(Mt)", D("0.9166"), D("1.3462"), D("0.8935"), D("1.3059"), D("68")),
]
for name, rsv, rsc, a_rsv, a_rsc, rep_ratio in res_25:
    check_eq(f"25YE_{name}_储资比", pct(rsv, rsc, 0), rep_ratio, D("1"))
    check_true(f"25YE_{name}_权益<=总", a_rsc <= rsc and a_rsv <= rsv, f"{a_rsc}/{rsc}")

jl_cu_rsc_24 = D("405.31") + D("1450.93") + D("731.80")
jl_cu_rsc_26 = D("779.55") + D("1682.62") + D("706.20")
jl_cu_rsv_24 = D("394.16") + D("1141.57")
jl_cu_rsv_26 = D("756.66") + D("1327.69")
check_eq("巨龙24铜资源分项闭合(万吨)", jl_cu_rsc_24, D("2588.04"), D("0.02"))
check_eq("巨龙26铜资源分项闭合(万吨)", jl_cu_rsc_26, D("3168.36"), D("0.02"))
check_eq("巨龙铜资源增量(万吨)", D("3168.36") - D("2588.04"), D("580.32"), D("0.01"))
check_eq("巨龙铜资源增幅(%)", (D("3168.36")/D("2588.04")-D("1"))*D("100"), D("22.42"), D("0.02"))
check_eq("巨龙24铜储量分项闭合(万吨)", jl_cu_rsv_24, D("1535.73"), D("0.02"))
check_eq("巨龙26铜储量分项闭合(万吨)", jl_cu_rsv_26, D("2084.34"), D("0.02"))
check_eq("巨龙铜储量增量(万吨)", D("2084.34") - D("1535.73"), D("548.62"), D("0.02"))
check_eq("巨龙铜储量增幅(%)", (D("2084.34")/D("1535.73")-D("1"))*D("100"), D("35.72"), D("0.02"))
jl_attr_add_rsc_wt = D("580.32") * D("0.5816")
jl_attr_add_rsv_wt = D("548.62") * D("0.5816")
check_eq("巨龙铜平均品位26资源量", D("3168.36")/D("1166189")*D("100"), D("0.2717"), D("0.002"))
check_eq("巨龙铜平均品位26储量", D("2084.34")/D("690354")*D("100"), D("0.3019"), D("0.002"))

pf_cu_rsc_mt = D("109.68") + D("5.80") + D("2.75") + D("0.59")
pf_au_rsc_t = D("4610.48") + D("107.40") + D("583.00")
check_eq("备考总铜资源量(Mt,未扣26耗用)", pf_cu_rsc_mt, D("118.82"), D("0.05"))
check_eq("备考总金资源量(t,未扣26耗用)", pf_au_rsc_t, D("5300.88"), D("0.10"))

# ============================================================
# 3. 核心矿山资产地图、静态寿命与地缘集中度（HK25 p.39-56 & 26H1 p.9-11）
# ============================================================
cu_mines_fy25 = [
    ("巨龙铜业(巨龙+知不拉)", "中国-西藏", D("0.5816"), D("193820"), D("107801"), D("19445426")),
    ("卡莫阿-卡库拉(权益)", "刚果(金)", D("0.4420"), D("172583"), D("172583"), D("17078861") * D("0.4420")),
    ("塞紫矿(丘卡卢-佩吉)", "塞尔维亚", D("1.00"), D("172307"), D("172307"), D("12914935")),
    ("塞紫铜(博尔4矿)", "塞尔维亚", D("0.63"), D("123286"), D("77670"), D("6369176")),
    ("科卢韦齐铜(钴)矿", "刚果(金)", D("0.67"), D("118019"), D("79073"), D("593783")),
    ("多宝山-铜山铜矿", "中国-黑龙江", D("1.00"), D("112018"), D("112018"), D("2891191")),
    ("紫金山铜金矿", "中国-福建", D("1.00"), D("85741"), D("85741"), D("513191")),
    ("玉龙铜业(权益)", "中国-西藏", D("0.22"), D("34094"), D("34094"), D("0")),
    ("阿舍勒铜矿", "中国-新疆", D("0.51"), D("31672"), D("16153"), D("228562")),
    ("碧沙铜(锌)矿", "厄立特里亚", D("0.55"), D("23013"), D("12657"), D("403000")),
    ("珲春紫金", "中国-吉林", D("1.00"), D("6558"), D("6558"), D("0")),
    ("其他铜矿合计", "其他", D("0.7419"), D("12015"), D("8914"), D("0")),
]
cu_tot_sum = sum(x[3] for x in cu_mines_fy25)
cu_attr_sum = sum(x[4] for x in cu_mines_fy25)
check_eq("FY25铜产量总计闭合(t)", cu_tot_sum, D("1085126"), D("1"))
check_eq("FY25铜权益产量闭合(t)", cu_attr_sum, D("885569"), D("1"))

cu_mines_26h1 = [
    ("巨龙铜业", "中国", D("0.5816"), D("134024"), D("77954")),
    ("塞紫矿", "塞尔维亚", D("1.00"), D("85155"), D("85155")),
    ("塞紫铜", "塞尔维亚", D("0.63"), D("59321"), D("37372")),
    ("科卢韦齐", "刚果(金)", D("0.67"), D("58938"), D("39489")),
    ("卡莫阿(权益)", "刚果(金)", D("0.4419"), D("54375"), D("54375")),
    ("多宝山", "中国", D("1.00"), D("52562"), D("52562")),
    ("紫金山", "中国", D("1.00"), D("44605"), D("44605")),
    ("其他矿山", "其他/中国", D("0.7557"), D("45427"), D("34327")),
]
check_eq("26H1铜产量闭合(t)", sum(x[3] for x in cu_mines_26h1), D("534407"), D("1"))
check_eq("26H1铜权益产量闭合(t)", sum(x[4] for x in cu_mines_26h1), D("425839"), D("1"))
check_eq("26H1巨龙铜业权益核算", D("134024") * D("0.5816"), D("77954"), D("10"))
check_eq("26H1塞紫铜权益核算", D("59321") * D("0.63"), D("37372"), D("1"))
check_eq("26H1科卢韦齐权益核算", D("58938") * D("0.67"), D("39489"), D("1"))

cu_geo_attr = {}
for name, region, stk, tot, attr, rsv in cu_mines_fy25:
    ctry = region.split("-")[0]
    cu_geo_attr[ctry] = cu_geo_attr.get(ctry, D("0")) + attr
cu_geo_pct = {k: rf(pct(v, cu_attr_sum), 2) for k, v in cu_geo_attr.items()}
check_eq("FY25权益铜国别占比合计=100%", sum(D(str(v)) for v in cu_geo_pct.values()), D("100.00"), D("0.05"))
check_eq("FY25海外权益铜占比(%)", pct(cu_attr_sum - cu_geo_attr["中国"], cu_attr_sum), D("59.08"), D("0.10"))

static_lom_cu = {}
for name, region, stk, tot, attr, rsv in cu_mines_fy25:
    if rsv > 0 and tot > 0:
        static_lom_cu[name] = rf(rsv / tot, 1)

au_mines_fy25 = [
    ("武里蒂卡", "南美", "哥伦比亚", D("8808"), D("5830")),
    ("罗斯贝尔", "南美", "苏里南", D("8276"), D("7462")),
    ("诺顿金田", "大洋洲", "澳大利亚", D("7861"), D("7572")),
    ("陇南紫金", "中国", "中国", D("7408"), D("6239")),
    ("泽拉夫尚", "中亚", "塔吉克斯坦", D("6084"), D("4101")),
    ("山西紫金", "中国", "中国", D("5513"), D("5513")),
    ("塞紫矿", "欧洲", "塞尔维亚", D("5177"), D("5177")),
    ("阿基姆*", "非洲", "加纳", D("5088"), D("4325")),
    ("奥罗拉", "南美", "圭亚那", D("4525"), D("4329")),
    ("塞紫铜", "欧洲", "塞尔维亚", D("3940"), D("2482")),
    ("招金矿业(权益)", "中国", "中国", D("3513"), D("3513")),
    ("左岸金矿(奥同克)", "中亚", "吉尔吉斯斯坦", D("3550"), D("2058")),
    ("多宝山", "中国", "中国", D("2878"), D("2878")),
    ("贵州紫金", "中国", "中国", D("2791"), D("1563")),
    ("波格拉(权益)", "大洋洲", "巴新", D("2754"), D("2754")),
    ("新疆紫金黄金", "中国", "中国", D("1973"), D("1381")),
    ("洛阳坤宇", "中国", "中国", D("1488"), D("1042")),
    ("珲春紫金", "中国", "中国", D("1452"), D("1452")),
    ("阿瑞那", "南美", "秘鲁", D("1320"), D("1320")),
    ("瑞果多*", "中亚", "哈萨克斯坦", D("1236"), D("1050")),
    ("其他金矿", "其他", "其他", D("3909"), D("3103")),
]
au_tot_sum = sum(x[3] for x in au_mines_fy25)
au_attr_sum = sum(x[4] for x in au_mines_fy25)
check_eq("FY25金产量闭合(kg)", au_tot_sum, D("89544"), D("1"))
check_eq("FY25金权益产量闭合(kg)", au_attr_sum, D("75144"), D("1"))

au_region_attr = {}
for _, reg, _, _, attr in au_mines_fy25:
    au_region_attr[reg] = au_region_attr.get(reg, D("0")) + attr
au_reg_pct = {k: rf(pct(v, au_attr_sum), 2) for k, v in au_region_attr.items()}
check_eq("FY25权益金大洲占比合计=100%", sum(D(str(v)) for v in au_reg_pct.values()), D("100.00"), D("0.05"))
check_eq("FY25海外权益金(不含其他)占比(%)", pct(au_attr_sum - au_region_attr["中国"] - au_region_attr["其他"], au_attr_sum), D("64.45"), D("0.10"))

au_26h1 = [
    ("武里蒂卡", D("4207"), D("2481")), ("阿基姆", D("3985"), D("3387")), ("陇南紫金", D("3797"), D("3198")),
    ("罗斯贝尔", D("3796"), D("3066")), ("诺顿金田", D("3793"), D("3224")), ("瑞果多", D("3290"), D("2796")),
    ("泽拉夫尚", D("2974"), D("1770")), ("山西紫金", D("2583"), D("2583")), ("塞紫矿", D("2502"), D("2502")),
    ("奥罗拉", D("2214"), D("1882")), ("其他", D("13561"), D("10543")),
]
check_eq("26H1金产量闭合(kg)", sum(x[1] for x in au_26h1), D("46702"), D("1"))
check_eq("26H1金权益产量闭合(kg)", sum(x[2] for x in au_26h1), D("37432"), D("1"))

li_26h1 = [
    ("拉果措盐湖", D("0.63"), D("9065"), D("5711")),
    ("3Q盐湖", D("1.00"), D("9236"), D("9236")),
    ("湘源硬岩", D("1.00"), D("14516"), D("14516")),
    ("马诺诺锂矿", D("0.549"), D("5379"), D("2953")),
    ("藏格矿业", D("0.262"), D("5400"), D("1415")),
]
check_eq("26H1锂产量闭合(t)", sum(x[2] for x in li_26h1), D("43596"), D("1"))
check_eq("26H1锂权益产量闭合(t)", sum(x[3] for x in li_26h1), D("33831"), D("1"))
check_eq("26H1拉果措权益校验", D("9065")*D("0.63"), D("5711"), D("1"))
check_eq("26H1马诺诺权益校验", D("5379")*D("0.549"), D("2953"), D("1"))
check_eq("26H1藏格锂权益校验", D("5400")*D("0.262"), D("1415"), D("1"))

check_eq("26H1矿产锌闭合(t)", D("65374")+D("34280")+D("39593")+D("37675"), D("176922"), D("0"))
check_eq("26H1矿产铅闭合(t)", D("10593")+D("0")+D("3274")+D("7769"), D("21636"), D("0"))
check_eq("26H1矿产银闭合(kg)", D("80345")+D("21153")+D("20634")+D("19533")+D("16730")+D("70828"), D("229223"), D("0"))
check_eq("26H1矿产钼闭合(t)", D("4711")+D("1071")+D("520"), D("6302"), D("0"))

pf_26_au_ann = D("70.130") * D("4") / D("3") + D("12.75")
pf_26_au_consol_actual_est = D("70.130") * D("4") / D("3") + D("2.8")
check_eq("备考含赤峰全年金量(t)", pf_26_au_ann, D("106.26"), D("0.05"))
check_true("含赤峰全年化>2026金105t指引", pf_26_au_ann > D("105"), str(pf_26_au_ann))

# ============================================================
# 4. 三大交叉持股穿透与防双计精确勾稽
# ============================================================
jl_direct = D("0.5010")
zangge_stake_by_zijin_2505 = D("0.2618")
zangge_stake_by_zijin_26h1 = D("0.2620")
jl_by_zangge = D("0.3078")
jl_indirect_2505 = zangge_stake_by_zijin_2505 * jl_by_zangge
jl_indirect_26h1 = zangge_stake_by_zijin_26h1 * jl_by_zangge
jl_total_2505 = jl_direct + jl_indirect_2505
jl_total_26h1 = jl_direct + jl_indirect_26h1
check_eq("巨龙穿透(25-05藏格26.18%)%", jl_total_2505 * D("100"), D("58.1582"), D("0.005"))
check_eq("巨龙穿透(26H1藏格26.20%)%", jl_total_26h1 * D("100"), D("58.1644"), D("0.005"))
check_eq("巨龙穿透官方58.16%零偏差", r(jl_total_26h1 * D("100"), 2), D("58.16"), D("0.01"))

zg_9m26_npa = D("6109350713.86") / E8
zg_9m26_jl_inv = D("47.08")
zg_9m26_jl_np = D("153.98")
zg_9m26_jl_rev = D("249.58")
zg_9m26_jl_div_ytd_q3 = D("46.17")
zg_261217_jl_div = D("15.39")
check_eq("藏格9M26巨龙投资收益占归母(%)", pct(zg_9m26_jl_inv, zg_9m26_npa), D("77.06"), D("0.02"))
check_eq("巨龙9M26按30.78%权益法理论收益(亿)", zg_9m26_jl_np * D("0.3078"), D("47.395"), D("0.40"))
check_eq("藏格全年收到巨龙分红闭合(亿)", zg_9m26_jl_div_ytd_q3 + zg_261217_jl_div, D("61.56"), D("0.01"))
check_eq("藏格26Q3应收巨龙股利与12-17实收一致(亿)", D("1539000000") / E8, zg_261217_jl_div, D("0.001"))
zg_ex_jl_9m26 = zg_9m26_npa - zg_9m26_jl_inv
check_eq("藏格9M26剔巨龙自有净利估算(亿)", zg_ex_jl_9m26, D("14.01"), D("0.02"))
check_eq("藏格9M26剔巨龙后紫金份额(亿)", zg_ex_jl_9m26 * zangge_stake_by_zijin_26h1, D("3.67"), D("0.02"))
check_eq("巨龙26H1净利润与藏格/紫金少数验证", D("3669310888") / E8 / D("0.4184"), D("87.70"), D("0.05"))

km_direct = D("0.495") * D("0.80")
ivn_stake_zijin = D("0.1222")
km_indirect = ivn_stake_zijin * D("0.3960")
km_total_calc = km_direct + km_indirect
check_eq("卡莫阿直接权益=39.60%", km_direct * D("100"), D("39.60"), D("0.001"))
check_eq("卡莫阿穿透合计(12.22% IVN)%", km_total_calc * D("100"), D("44.44"), D("0.01"))
ivn_implied_26h1 = (D("0.4419") - km_direct) / D("0.3960")
check_eq("26H1卡莫阿44.19%反推IVN持股(%)", ivn_implied_26h1 * D("100"), D("11.59"), D("0.05"))
check_eq("25-05公告44.45%反推IVN持股(%)", ((D("0.4445") - km_direct) / D("0.3960")) * D("100"), D("12.25"), D("0.05"))
check_eq("25YE年报44.20%反推IVN持股(%)", ((D("0.4420") - km_direct) / D("0.3960")) * D("100"), D("11.62"), D("0.05"))

hy_direct = D("0.30")
zhaojin_stake = D("0.1820")
hy_by_zhaojin = D("0.70")
hy_indirect = zhaojin_stake * hy_by_zhaojin
hy_total = hy_direct + hy_indirect
check_eq("海域金矿(瑞海)紫金穿透总权益(%)", hy_total * D("100"), D("42.74"), D("0.001"))
check_eq("紫金持招金股比核验(%)", pct(D("644805741"), D("3542393000"), 2), D("18.20"), D("0.01"))
check_eq("紫金26H1瑞银矿业账面长投(亿)", D("4096036969") / E8, D("40.96"), D("0.01"))
check_eq("紫金26H1招金矿业账面长投(亿)", D("5387085059") / E8, D("53.87"), D("0.01"))
check_eq("瑞海借款30%担保校验(元)", D("2899539948") * D("0.30"), D("869861984"), D("1"))

lk_total_shares_q3 = D("1412293803")
lk_zijin_q3 = D("459759039")
check_eq("龙净定增前股本+新发=Q3股本", D("1270046293") + D("142247510"), lk_total_shares_q3, D("0"))
check_eq("龙净定增后紫金集团持股(%)", pct(lk_zijin_q3, lk_total_shares_q3, 2), D("32.55"), D("0.01"))
check_eq("龙净定增紫金认购额(亿)", D("142247510") * D("14.06") / E8, D("20.00"), D("0.01"))
check_eq("龙净定增后紫金直接(含增持)差额(股)", lk_zijin_q3 - (D("410012086") + D("44956403")), D("4790550"), D("0"))

# ============================================================
# 5. 少数股东损益与派现拆壳闭合 + 赤峰并表 Pro-forma 漏损
# ============================================================
mi_26h1 = [
    ("巨龙铜业", D("0.4184"), D("3669310888") / E8, D("1529600000") / E8, D("14916457347") / E8),
    ("紫金黄金国际", D("0.1500"), D("2955737446") / E8, D("1126106429") / E8, D("13242091742") / E8),
    ("塞紫铜", D("0.3700"), D("933561126") / E8, D("0"), D("5865300639") / E8),
    ("龙净环保(26H1)", D("0.7500"), D("463417404") / E8, D("362395402") / E8, D("9565524669") / E8),
    ("藏格矿业(剔巨龙)", D("0.7380"), D("373059777") / E8, D("1733023628") / E8, D("9113112584") / E8),
    ("其他非全资子公司", D("0"), D("2247799132") / E8, D("1415295644") / E8, D("14518178825") / E8),
]
mi_pnl_sum = sum(x[2] for x in mi_26h1)
mi_div_sum = sum(x[3] for x in mi_26h1)
mi_eq_sum = sum(x[4] for x in mi_26h1)
check_eq("26H1少数股东损益闭合(亿)", mi_pnl_sum, D("106.4289"), D("0.001"))
check_eq("26H1附注少数股东派现闭合(亿)", mi_div_sum, D("61.6642"), D("0.001"))
check_eq("26H1少数股东权益闭合(亿)", mi_eq_sum, D("672.2067"), D("0.001"))
check_eq("26H1巨龙+紫金黄金国际占少数损益(%)", pct(mi_26h1[0][2]+mi_26h1[1][2], mi_pnl_sum), D("62.25"), D("0.05"))
check_eq("26H1巨龙少数派现与股比校验", D("1529600000") / D("0.4184") / E8, D("36.56"), D("0.05"))

np_9m26 = D("735.1076")
mi_9m26 = D("159.8509")
npa_9m26 = D("575.2567")
check_eq("9M26合并净利=归母+少数(亿)", npa_9m26 + mi_9m26, np_9m26, D("0.001"))
check_eq("9M26少数占比(%)", pct(mi_9m26, np_9m26), D("21.75"), D("0.01"))
check_eq("9M26少数YoY(%)", (D("15985088689")/D("7837539007") - D("1"))*D("100"), D("103.96"), D("0.02"))

cf_9m26_np = D("2285461365.11") / E8 + D("524550296.02") / E8
cf_9m26_npa = D("2285461365.11") / E8
cf_9m26_mi_own = D("524550296.02") / E8
cf_stake = D("0.2585")
cf_new_mi_for_zijin = cf_9m26_mi_own + cf_9m26_npa * (D("1") - cf_stake)
cf_new_npa_for_zijin = cf_9m26_npa * cf_stake
pf_9m26_np = np_9m26 + cf_9m26_np
pf_9m26_mi = mi_9m26 + cf_new_mi_for_zijin
pf_9m26_npa = npa_9m26 + cf_new_npa_for_zijin
check_eq("赤峰9M26并表Pro-forma净利闭合", pf_9m26_npa + pf_9m26_mi, pf_9m26_np, D("0.001"))
pf_mi_share = pct(pf_9m26_mi, pf_9m26_np)
check_eq("赤峰并表Pro-forma少数股东占比(%)", pf_mi_share, D("23.87"), D("0.05"))
check_eq("赤峰新增净利中被少数股东分流占比(%)", pct(cf_new_mi_for_zijin, cf_9m26_np), D("78.97"), D("0.05"))

lk_9m26_npa = D("943054026.20") / E8
lk_mi_save_9m = lk_9m26_npa * (D("0.3255") - D("0.2500"))
check_eq("龙净定增至32.55%降低9M少数漏损(亿)", lk_mi_save_9m, D("0.71"), D("0.01"))

# ============================================================
# 6. 卡莫阿-卡库拉（Kamoa-Kakula）矿震淹井破案与复产弹性
# ============================================================
km_h125_np = D("1881947757") / E8
km_h126_np = D("483585906") / E8
km_h125_rev = D("13269388680") / E8
km_h126_rev = D("11996290963") / E8
km_h125_fin = D("722961691") / E8
km_h126_fin = D("1310567050") / E8
km_h125_tax = D("2042069862") / E8
km_h126_tax = D("1527455279") / E8
check_eq("卡莫阿26H1营收YoY(%)", (km_h126_rev/km_h125_rev - D("1"))*D("100"), D("-9.59"), D("0.05"))
check_eq("卡莫阿26H1净利润YoY(%)", (km_h126_np/km_h125_np - D("1"))*D("100"), D("-74.30"), D("0.05"))
check_eq("卡莫阿26H1财务费用YoY(%)", (km_h126_fin/km_h125_fin - D("1"))*D("100"), D("81.28"), D("0.05"))
check_eq("卡莫阿26H1有效税率ETR(%)", pct(km_h126_tax, km_h126_np + km_h126_tax), D("75.95"), D("0.05"))
check_eq("卡莫阿26H1净利率(%)", pct(km_h126_np, km_h126_rev), D("4.03"), D("0.05"))
check_eq("卡莫阿25H1净利率(%)", pct(km_h125_np, km_h125_rev), D("14.18"), D("0.05"))
check_eq("紫金26H1卡莫阿权益法收益核验(亿)", (km_h126_np - D("58957032")/E8) * D("0.495") - D("0.34"), D("1.76"), D("0.05"))
check_eq("卡莫阿26H1现金同比降幅(亿)", (D("881881622") - D("2166304275")) / E8, D("-12.84"), D("0.01"))
check_eq("卡莫阿26H1现金降幅(%)", (D("881881622")/D("2166304275") - D("1"))*D("100"), D("-59.29"), D("0.05"))
check_eq("卡莫阿26H1流动比率(x)", D("11641145227")/D("15191317763"), D("0.77"), D("0.01"))

km_9m25_t = D("140614")
km_9m26_t = D("84509")
check_eq("卡莫阿9M26权益铜同比变动(t)", km_9m26_t - km_9m25_t, D("-56105"), D("0"))
check_eq("卡莫阿9M26权益铜同比(%)", (km_9m26_t/km_9m25_t - D("1"))*D("100"), D("-39.90"), D("0.02"))
km_9m26_100pct = km_9m26_t / D("0.4419")
check_eq("9M26反推卡莫阿100%产量(万吨)", km_9m26_100pct / D("10000"), D("19.12"), D("0.05"))
check_eq("Ivanhoe Q3 vs Q2环比(%)", (D("76401")/D("64328") - D("1"))*D("100"), D("18.77"), D("0.02"))

km_matrix = []
for out_wt in [D("30"), D("35"), D("45"), D("55")]:
    attr_wt = out_wt * D("0.4419")
    delta_vs_fy24_wt = (out_wt - D("43.7")) * D("0.4419")
    row = {"output_100pct_wt": float(out_wt), "zijin_attr_wt": rf(attr_wt, 2), "delta_vs_fy24_attr_wt": rf(delta_vs_fy24_wt, 2), "np_scenarios_yi": {}}
    for label, margin_wan_per_t in [("FY24锚/高税0.9万/t", D("0.9")), ("常态+冶炼1.5万/t", D("1.5")), ("高铜价+硫酸2.2万/t", D("2.2"))]:
        row["np_scenarios_yi"][label] = rf(attr_wt * margin_wan_per_t, 2)
    km_matrix.append(row)

km_fy24_margin_wan = D("17.2") / (D("43.7") * D("0.4445"))
check_eq("FY24卡莫阿实际单吨归母净利(万/t)", km_fy24_margin_wan, D("0.89"), D("0.02"))

# ============================================================
# 7. 四大控股上市平台 + 招金联营 拆壳与防双计接口总表
# ============================================================
zgi_rev_usd_m = D("3987.102")
zgi_gp_usd_m = D("2329.992")
zgi_np_usd_m = D("1656.828")
zgi_npa_usd_m = D("1450.530")
zgi_mi_usd_m = D("206.298")
zgi_cash_usd_m = D("3868.973")
zgi_debt_usd_m = D("343.335") + D("86.691")
zgi_lease_usd_m = D("27.320") + D("53.286")
zgi_net_cash_usd_m = zgi_cash_usd_m - zgi_debt_usd_m - zgi_lease_usd_m
check_eq("ZGI 26H1毛利闭合(USD M)", zgi_rev_usd_m - D("1657.110"), zgi_gp_usd_m, D("0.01"))
check_eq("ZGI 26H1净利闭合(USD M)", zgi_npa_usd_m + zgi_mi_usd_m, zgi_np_usd_m, D("0.01"))
check_eq("ZGI 26H1有息债(不含租赁,USD M)", zgi_debt_usd_m, D("430.026"), D("0.01"))
check_eq("ZGI 26H1净现金(含租赁,USD M)", zgi_net_cash_usd_m, D("3358.341"), D("0.01"))
check_eq("ZGI 26H1毛利率(%)", pct(zgi_gp_usd_m, zgi_rev_usd_m), D("58.44"), D("0.02"))
check_eq("ZGI 26H1净利润率(%)", pct(zgi_np_usd_m, zgi_rev_usd_m), D("41.55"), D("0.02"))
check_eq("ZGI 26H1矿产金合计校验(t)", D("4.2")+D("3.8")+D("3.8")+D("1.8")+D("2.2")+D("2.9")+D("4.0")+D("3.3")+D("1.3"), D("27.3"), D("0.01"))
check_eq("ZGI 26H1折CNY净现金(亿)", zgi_net_cash_usd_m * fx_usd / D("100"), D("225.14"), D("0.05"))
check_eq("ZGI 26H1折CNY归母净利(亿)", zgi_npa_usd_m * fx_usd / D("100"), D("97.24"), D("0.05"))
check_eq("ZGI 26H1市值(亿CNY) & 归母85%(亿CNY)", D("3057.83") * fx_hkd * D("0.85"), D("2223.45"), D("0.50"))
zgi_capex_plan_usd_m = D("910") + D("100") + D("690") + D("700") + D("570") + D("200") + D("10")
check_eq("ZGI在建/规划扩建总投资(USD M)", zgi_capex_plan_usd_m, D("3180"), D("0"))

zg_cash_q3 = D("4143393911.20") / E8 + D("140000000.00") / E8
zg_ib_q3 = D("0") + D("14714101.92") / E8
zg_net_cash_q3 = zg_cash_q3 - zg_ib_q3
check_eq("藏格26Q3净现金(含理财扣租赁,亿)", zg_net_cash_q3, D("42.69"), D("0.02"))
check_eq("藏格26Q3零有息银行债", zg_ib_q3, D("0.15"), D("0.01"))
check_eq("藏格26Q3负债率(%)", pct(D("1467991203.86"), D("19510604420.79")), D("7.52"), D("0.02"))
check_eq("麻米错一期试产净利率(%)", pct(D("1.37"), D("2.31")), D("59.31"), D("0.05"))

cf_cash_q3 = D("4536444291.58") / E8 + D("1634253988.31") / E8
cf_debt_q3 = (D("476801456.72") + D("147881319.30") + D("0") + D("122432439.50")) / E8
cf_net_cash_pre = cf_cash_q3 - cf_debt_q3
cf_net_cash_pf = cf_net_cash_pre + D("82.52")
check_eq("赤峰26Q3交割前净现金(亿)", cf_net_cash_pre, D("54.24"), D("0.05"))
check_eq("赤峰交割后备考净现金(亿)", cf_net_cash_pf, D("136.76"), D("0.05"))
check_eq("赤峰26Q3负债率(%)", pct(D("7479847650.77"), D("25838122198.20")), D("28.95"), D("0.02"))
check_eq("赤峰A股浮亏(%)", (D("33.59") / D("41.36") - D("1")) * D("100"), D("-18.79"), D("0.02"))
check_eq("赤峰H股较定增价(30.19 HKD)浮盈亏(%)", (D("29.980") / D("30.19") - D("1")) * D("100"), D("-0.70"), D("0.02"))
cf_buy_a_cost = D("241925746") * D("41.36") / E8
cf_buy_a_mv = D("241925746") * D("33.59") / E8
cf_buy_h_cost = D("310902731") * D("30.19") * D("0.87915") / E8
cf_buy_h_mv = D("310902731") * D("29.980") * fx_hkd / E8
check_eq("赤峰A股受让浮亏额(亿)", cf_buy_a_mv - cf_buy_a_cost, D("-18.80"), D("0.02"))
check_eq("赤峰H股定增人民币浮亏(含汇率,亿)", cf_buy_h_mv - cf_buy_h_cost, D("-2.78"), D("0.05"))
check_eq("赤峰一揽子收购账面浮亏合计(亿)", (cf_buy_a_mv + cf_buy_h_mv) - (cf_buy_a_cost + cf_buy_h_cost), D("-21.58"), D("0.08"))

lk_cash_q3 = D("1739085044.13") / E8 + D("122085912.03") / E8
lk_debt_q3 = (D("290169061.64") + D("318797359.40") + D("2499593923.50") + D("55150601.08")) / E8
lk_net_debt_q3 = lk_debt_q3 - lk_cash_q3
check_eq("龙净26Q3有息债(含租赁,亿)", lk_debt_q3, D("31.64"), D("0.02"))
check_eq("龙净26Q3净负债(亿)", lk_net_debt_q3, D("13.03"), D("0.02"))
check_eq("龙净26Q3负债率(%)", pct(D("17424127900.60"), D("30854447058.56")), D("56.47"), D("0.02"))

zj_rev_h1 = D("9021699") / D("100000")
zj_npa_h1 = D("1578089") / D("100000")
zj_perp_h1 = D("5393402") / D("100000")
zj_cash_h1 = (D("4608753") + D("873000") + D("3457")) / D("100000")
zj_debt_h1 = (D("8115250") + D("1999400") + D("4426190") + D("3998733") + D("46750")) / D("100000")
zj_net_debt_h1 = zj_debt_h1 - zj_cash_h1
check_eq("招金26H1营收(亿)", zj_rev_h1, D("90.22"), D("0.01"))
check_eq("招金26H1归母净利(亿)", zj_npa_h1, D("15.78"), D("0.01"))
check_eq("招金26H1永续债(亿)", zj_perp_h1, D("53.93"), D("0.01"))
check_eq("招金26H1有息债(含租赁,亿)", zj_debt_h1, D("185.86"), D("0.02"))
check_eq("招金26H1净负债(含永续前,亿)", zj_net_debt_h1, D("131.01"), D("0.02"))

mv_zgi_attr = D("3057.83") * fx_hkd * D("0.85")
mv_zg_attr = D("1014.15") * D("0.2620")
mv_cf_attr = D("742.78") * D("0.2585")
mv_lk_attr_old = D("221.02") * D("0.2500")
mv_lk_attr_new = D("221.02") * D("0.3255")
mv_zj_attr = D("575.99") * fx_hkd * D("0.1820")
gross_sum_new = mv_zgi_attr + mv_zg_attr + mv_cf_attr + mv_lk_attr_new + mv_zj_attr
check_eq("五平台名义归母市值(按龙净32.55%修正,亿)", gross_sum_new, D("2842.80"), D("1.00"))
check_eq("五平台名义归母占A股市值(%)", pct(gross_sum_new, mv_a_yi), D("42.66"), D("0.05"))
check_eq("五平台名义归母占H股市值(%)", pct(gross_sum_new, mv_h_yi), D("50.03"), D("0.05"))
check_true("龙净持股更新提示(+7.55pct,+16.69亿)", (mv_lk_attr_new - mv_lk_attr_old) > D("16"), f"{mv_lk_attr_new - mv_lk_attr_old}")
check_eq("藏格市值中按净利占比粗测巨龙重叠带(亿)", mv_zg_attr * D("0.7706"), D("204.76"), D("0.50"))

zgi_attr_h1_cny = zgi_npa_usd_m * fx_usd / D("100") * D("0.85")
lk_attr_h1_cny = D("5.57") * D("0.25")
zg_ex_jl_h1_tot = (D("373059777") / E8) / D("0.7380")
zg_ex_jl_h1_attr = zg_ex_jl_h1_tot * D("0.2620")
check_eq("26H1藏格剔巨龙后总净利反推(亿)", zg_ex_jl_h1_tot, D("5.055"), D("0.01"))
check_eq("26H1藏格剔巨龙后归母净利(亿)", zg_ex_jl_h1_attr, D("1.324"), D("0.01"))
check_eq("26H1 ZGI归母紫金贡献(亿CNY)", zgi_attr_h1_cny, D("82.65"), D("0.05"))
zijin_core_unlisted_npa_h1 = D("391.70") - zgi_attr_h1_cny - zg_ex_jl_h1_attr - lk_attr_h1_cny
check_eq("26H1非上市铜金锂旗舰归母净利(亿)", zijin_core_unlisted_npa_h1, D("306.33"), D("0.10"))
check_eq("26H1非上市旗舰占归母净利(%)", pct(zijin_core_unlisted_npa_h1, D("391.70")), D("78.21"), D("0.05"))

parent_cash_q3 = D("6119465016") / E8
consol_cash_q3 = D("903.92")
check_eq("26Q3母公司现金占合并现金(%)", pct(parent_cash_q3, consol_cash_q3), D("6.77"), D("0.02"))
check_eq("26Q3母公司资产负债率(%)", pct(D("1063.30"), D("1532.17")), D("69.40"), D("0.02"))

overseas_12_h1 = [
    ("吉劳/塔罗金矿", "塔吉克斯坦", D("303766"), D("349607")),
    ("诺顿金田", "澳大利亚", D("865665"), D("396497")),
    ("左岸金矿", "吉尔吉斯斯坦", D("190705"), D("177907")),
    ("科卢韦齐铜(钴)矿", "刚果(金)", D("774533"), D("573119")),
    ("博尔铜矿(塞紫铜)", "塞尔维亚", D("3023031"), D("934451")),
    ("丘卡卢-佩吉(塞紫矿)", "塞尔维亚", D("1268926"), D("981253")),
    ("碧沙铜(锌)矿", "厄立特里亚", D("582749"), D("209189")),
    ("奥罗拉金矿", "圭亚那", D("530569"), D("230313")),
    ("瑞果多金矿", "哈萨克斯坦", D("337821"), D("337195")),
    ("罗斯贝尔金矿", "苏里南", D("773037"), D("393739")),
    ("阿基姆金矿", "加纳", D("818670"), D("402703")),
    ("阿瑞那铜金矿", "秘鲁", D("307110"), D("100542")),
]
ov12_assets_yi = sum(x[2] for x in overseas_12_h1) / D("10000")
ov12_rev_yi = sum(x[3] for x in overseas_12_h1) / D("10000")
check_eq("26H1十二座在产境外矿山总资产(亿)", ov12_assets_yi, D("977.66"), D("0.05"))
check_eq("26H1十二座在产境外矿山营收(亿)", ov12_rev_yi, D("508.65"), D("0.05"))
check_eq("塞尔维亚双矿占12境外矿山资产(%)", pct((D("3023031")+D("1268926"))/D("10000"), ov12_assets_yi), D("43.90"), D("0.05"))
check_eq("塞尔维亚双矿占12境外矿山营收(%)", pct((D("934451")+D("981253"))/D("10000"), ov12_rev_yi), D("37.66"), D("0.05"))

capex_4 = [
    ("马诺诺锂矿", D("14.05") * fx_usd, D("65.65")),
    ("巨龙二期扩建", D("174.60"), D("147.26")),
    ("朱诺铜矿", D("83.93"), D("65.20")),
    ("沙坪沟钼矿", D("70.96"), D("16.82")),
    ("紫金铜业阴极铜改造", D("9.87"), D("3.32")),
]
rem_capex_tot = sum(b - c for _, b, c in capex_4)
check_eq("五大重大工程预算合计(亿CNY)", sum(b for _, b, _ in capex_4), D("433.55"), D("0.05"))
check_eq("五大重大工程已投合计(亿CNY)", sum(c for _, _, c in capex_4), D("298.25"), D("0.05"))
check_eq("五大重大工程剩余待投(亿CNY)", rem_capex_tot, D("135.30"), D("0.05"))

output = {
    "meta": {
        "company": "紫金矿业集团股份有限公司",
        "codes": {"A": "601899.SH", "H": "02899.HK"},
        "chapter": "第 1 章｜全球资源资产地图、五大矿种权益穿透、卡莫阿破案与嵌套上市平台拆壳审计",
        "trade_date": "2026-12-24",
        "precision": "Decimal 28 digits",
        "checks_passed": passed,
        "checks_failed": failed,
        "note": "仅供研究核验参考，不构成投资建议，不设目标价、不分配主观概率。",
    },
    "segments": {
        "FY24": {k: rf(v, 2) for k, v in seg_24.items()},
        "FY25": {k: rf(v, 2) for k, v in seg_25.items()},
        "26H1": {k: rf(v, 2) for k, v in seg_26h1.items()},
        "25H1": {k: rf(v, 2) for k, v in seg_25h1.items()},
        "mining_products_9m26_pre_elim": prod_out,
        "smelt_cu_9m26": {"rev_yi": rf(smelt_cu_rev, 2), "gp_yi": rf(smelt_cu_gp, 2), "gm_pct": rf(pct(smelt_cu_gp, smelt_cu_rev), 2)},
        "smelt_zn_9m26": {"rev_yi": rf(smelt_zn_rev, 2), "gp_yi": rf(smelt_zn_gp, 2), "gm_pct": rf(pct(smelt_zn_gp, smelt_zn_rev), 2)},
        "note_seg_basis": "HK25 分部利润合计 823.32 亿接近利润总额(807.53 亿)，26H1 分部利润合计 498.13 亿恰等于合并净利润，跨期口径不一致，禁止直接横向对比。",
    },
    "geo_concentration_fy25_attr": {
        "copper_attr_pct_by_country": cu_geo_pct,
        "copper_static_lom_years": static_lom_cu,
        "gold_attr_pct_by_region": au_reg_pct,
        "overseas_12_mines_26h1_assets_yi": rf(ov12_assets_yi, 2),
        "overseas_12_mines_26h1_rev_yi": rf(ov12_rev_yi, 2),
        "major_5_projects_remaining_capex_yi": rf(rem_capex_tot, 2),
    },
    "reserves_and_proforma": {
        "julong_20261224_add_cu_rsc_wt": 580.32,
        "julong_20261224_add_cu_rsv_wt": 548.62,
        "julong_attr_add_rsc_wt_5816": rf(jl_attr_add_rsc_wt, 2),
        "julong_attr_add_rsv_wt_5816": rf(jl_attr_add_rsv_wt, 2),
        "pf_total_cu_rsc_mt_pre_depl": rf(pf_cu_rsc_mt, 2),
        "pf_total_au_rsc_t_pre_depl": rf(pf_au_rsc_t, 2),
        "pf_2026_au_annual_incl_chifeng_t": rf(pf_26_au_ann, 2),
        "pf_2026_au_consol_est_incl_chifeng_q4_t": rf(pf_26_au_consol_actual_est, 2),
    },
    "cross_holdings": {
        "julong": {
            "zijin_direct_pct": 50.10,
            "zangge_stake_in_julong_pct": 30.78,
            "zijin_stake_in_zangge_26h1_pct": 26.20,
            "zijin_indirect_via_zangge_pct": rf(jl_indirect_26h1 * D("100"), 4),
            "zijin_total_effective_pct": rf(jl_total_26h1 * D("100"), 2),
            "zangge_9m26_julong_inv_yi": 47.08,
            "zangge_9m26_julong_share_of_npa_pct": rf(pct(zg_9m26_jl_inv, zg_9m26_npa), 2),
            "zangge_fy26_julong_div_cash_ytd_dec19_yi": 61.56,
        },
        "kamoa": {
            "zijin_direct_kamoa_holding_pct": 49.50,
            "zijin_direct_effective_pct": 39.60,
            "ivn_stake_202603_chifeng_doc_pct": 12.22,
            "ivn_implied_26h1_pct": rf(ivn_implied_26h1 * D("100"), 2),
            "zijin_effective_25_05_pct": 44.45,
            "zijin_effective_25ye_pct": 44.20,
            "zijin_effective_26h1_pct": 44.19,
            "note": "2025-09 卡塔尔投资局(QIA)增发稀释及期权/股份微变，26H1反推IVN约11.59%(待2026年报确认精确股数)。",
        },
        "haiyu_ruihai": {
            "zijin_direct_ruiyin_pct": 30.00,
            "zhaojin_stake_by_zijin_pct": 18.20,
            "zhaojin_stake_in_ruiyin_pct": 70.00,
            "zijin_indirect_via_zhaojin_pct": rf(hy_indirect * D("100"), 2),
            "zijin_total_effective_pct": rf(hy_total * D("100"), 2),
            "ruihai_loan_guarantee_30pct_yi": 8.70,
        },
    },
    "minority_interest": {
        "26h1_breakdown_yi": [{"name": x[0], "mi_pct": rf(x[1]*D("100"), 2), "pnl_yi": rf(x[2], 2), "div_yi": rf(x[3], 2), "eq_yi": rf(x[4], 2)} for x in mi_26h1],
        "9m26_mi_pnl_yi": rf(mi_9m26, 2),
        "9m26_mi_share_pct": rf(pct(mi_9m26, np_9m26), 2),
        "9m26_mi_div_cf_yi": 119.03,
        "pf_9m26_incl_chifeng_np_yi": rf(pf_9m26_np, 2),
        "pf_9m26_incl_chifeng_mi_yi": rf(pf_9m26_mi, 2),
        "pf_9m26_incl_chifeng_npa_yi": rf(pf_9m26_npa, 2),
        "pf_9m26_incl_chifeng_mi_share_pct": rf(pf_mi_share, 2),
        "chifeng_new_profit_to_mi_pct": rf(pct(cf_new_mi_for_zijin, cf_9m26_np), 2),
        "longking_placement_9m_mi_save_yi": rf(lk_mi_save_9m, 2),
    },
    "kamoa_deep_dive": {
        "h125_rev_yi": rf(km_h125_rev, 2),
        "h126_rev_yi": rf(km_h126_rev, 2),
        "h125_np_yi": rf(km_h125_np, 2),
        "h126_np_yi": rf(km_h126_np, 2),
        "h126_np_yoy_pct": rf((km_h126_np/km_h125_np-D("1"))*D("100"), 2),
        "h126_fin_exp_yoy_pct": rf((km_h126_fin/km_h125_fin-D("1"))*D("100"), 2),
        "h126_etr_pct": rf(pct(km_h126_tax, km_h126_np + km_h126_tax), 2),
        "h126_cash_yi": 8.82,
        "h125ye_cash_yi": 21.66,
        "h126_current_ratio": rf(D("11641145227")/D("15191317763"), 2),
        "fy24_actual_np_per_attr_t_wan": rf(km_fy24_margin_wan, 2),
        "recovery_sensitivity_matrix": km_matrix,
    },
    "listed_platforms_interface_for_ch4": {
        "zgi_02259": {
            "stake_pct": 85.00, "mv_attr_cny_yi": rf(mv_zgi_attr, 2),
            "26h1_npa_usd_m": rf(zgi_npa_usd_m, 2), "26h1_net_cash_usd_m": rf(zgi_net_cash_usd_m, 2),
            "26h1_net_cash_cny_yi": rf(zgi_net_cash_usd_m * fx_usd / D("100"), 2),
            "26h1_attr_np_to_zijin_cny_yi": rf(zgi_attr_h1_cny, 2),
            "planned_expansion_capex_usd_m": 3180,
        },
        "zangge_000408": {
            "stake_pct": 26.20, "mv_attr_cny_yi": rf(mv_zg_attr, 2),
            "overlap_warning": "含巨龙铜业 30.78% 股权（9M26 占藏格归母净利 77.06%），第4章SOTP严禁双计！",
            "26q3_net_cash_cny_yi": rf(zg_net_cash_q3, 2),
            "9m26_ex_julong_npa_est_yi": rf(zg_ex_jl_9m26, 2),
            "26h1_ex_julong_attr_to_zijin_yi": rf(zg_ex_jl_h1_attr, 2),
        },
        "chifeng_600988_06693": {
            "stake_pct": 25.85, "mv_attr_a_ref_cny_yi": rf(mv_cf_attr, 2),
            "delivery_date": "2026-10-22 (尚未进入 9M26 合并报表)",
            "total_cost_cny_yi": 182.58,
            "paper_loss_cny_yi_20261224": rf((cf_buy_a_mv + cf_buy_h_mv) - (cf_buy_a_cost + cf_buy_h_cost), 2),
            "26q3_net_cash_pre_cny_yi": rf(cf_net_cash_pre, 2),
            "pf_net_cash_post_h_placement_cny_yi": rf(cf_net_cash_pf, 2),
            "9m26_npa_yi": rf(cf_9m26_npa, 2),
        },
        "longking_600388": {
            "stake_pct_26h1": 25.00, "stake_pct_26q3_post_placement": 32.55,
            "mv_attr_3255_cny_yi": rf(mv_lk_attr_new, 2),
            "26q3_net_debt_cny_yi": rf(lk_net_debt_q3, 2),
            "9m26_npa_yi": rf(lk_9m26_npa, 2),
        },
        "zhaojin_01818_assoc": {
            "stake_pct": 18.20, "mv_attr_cny_yi": rf(mv_zj_attr, 2),
            "overlap_warning": "含山东瑞海(海域金矿) 70% 股权，紫金另直接持 30%，穿透总权益 42.74%！第4章SOTP严禁双计！",
            "26h1_npa_yi": rf(zj_npa_h1, 2), "26h1_perp_debt_yi": rf(zj_perp_h1, 2), "26h1_net_debt_ex_perp_yi": rf(zj_net_debt_h1, 2),
        },
        "gross_sum_attr_mv_cny_yi_WARNING_OVERLAP": rf(gross_sum_new, 2),
        "gross_sum_pct_of_a_mv": rf(pct(gross_sum_new, mv_a_yi), 2),
        "gross_sum_pct_of_h_mv": rf(pct(gross_sum_new, mv_h_yi), 2),
        "unlisted_core_26h1_npa_yi": rf(zijin_core_unlisted_npa_h1, 2),
        "unlisted_core_26h1_share_pct": rf(pct(zijin_core_unlisted_npa_h1, D("391.70")), 2),
    },
    "checks": checks,
}

out_path = Path(__file__).parent / "紫金矿业_第一章资源地图卡莫阿与嵌套拆壳复算_20261224.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"PASSED: {passed} | FAILED: {failed} | OUTPUT: {out_path.name}")
assert failed == 0, f"{failed} checks failed!"
