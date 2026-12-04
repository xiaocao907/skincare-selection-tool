#!/usr/bin/env python3
"""对比合并前后各类目门槛（sales50/P75、rev50、bsr25）与蓝海/热卖榜变化。

算法与 HTML 1.4.2 完全一致：pctile 线性插值、blueParseReviews、门槛判定。
"""
import json, os
from collections import defaultdict

ROOT = r"E:/QY"
OLD = os.path.join(ROOT, "data", "all_formal_20261201.json")
NEW = os.path.join(ROOT, "data", "all_formal_20261203.json")
OUT = os.path.join(ROOT, "data", "merge_add126_compare_20261203.md")

def pctile(arr, p):
    a = [v for v in (arr or []) if v is not None and isinstance(v,(int,float))]
    if not a: return None
    s = sorted(a); i = (len(s)-1)*p; lo=int(i); hi=min(lo+1,len(s)-1)
    return s[lo]+(s[hi]-s[lo])*(i-lo)

def parse_reviews(v):
    if v is None: return None
    import re
    m = re.match(r'^([0-9.]+)([KM]?)$', str(v).replace(',',''), re.I)
    if not m: return None
    n = float(m.group(1)); u = m.group(2).upper()
    return n*(1000 if u=='K' else 1000000 if u=='M' else 1)

def stats(items):
    return {"n":len(items),
            "sales50":pctile([x.get('sales') for x in items],.5),
            "sales75":pctile([x.get('sales') for x in items],.75),
            "rev50":pctile([parse_reviews(x.get('reviews')) for x in items],.5),
            "bsr25":pctile([x.get('bsrSmall') for x in items],.25)}

def blue_qualify(r, st):
    if not st: return False
    if r.get('days') is None or r['days']>90: return False
    rev = parse_reviews(r.get('reviews'))
    if rev is None or st['rev50'] is None or rev>st['rev50']: return False
    if r.get('sales') is None or st['sales50'] is None or r['sales']<st['sales50']: return False
    if (r.get('trend') or {}).get('tag')=='下滑': return False
    tag=(r.get('trend') or {}).get('tag')
    g=r.get('grow')
    if tag not in ('起量','新品') and not (g is not None and g>=0.2): return False
    return True

def hot_qualify(r, st):
    if not st: return False
    if r.get('sales') is None or st['sales75'] is None or r['sales']<st['sales75']: return False
    if (r.get('trend') or {}).get('tag') not in ('起量','稳定'): return False
    g=r.get('grow')
    if g is None or g<0: return False
    if r.get('bsrSmall') is None or st['bsr25'] is None or r['bsrSmall']>st['bsr25']: return False
    return True

def fmt(v, pct=False):
    if v is None: return '—'
    return f"{v:.1%}" if pct else f"{v:,.0f}"

def main():
    o = json.load(open(OLD, encoding='utf-8'))['DATA']
    n = json.load(open(NEW, encoding='utf-8'))['DATA']
    cats = list(n.keys())
    lines = ["# 126 款合并 · 门槛重排前后对比（2026-12-03）", "",
             "算法与看板 1.4.2 完全一致（线性插值分位）；**本地产物，未发布**。",
             "合并：160 款 → 286 款（新增 126 款；12 款疑似/无销量已剔除）。", ""]
    lines.append("## 一、类目门槛变化")
    lines.append("")
    lines.append("| 类目 | 款数 | 销量中位 | 销量P75 | 评论中位 | BSR P25 |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for c in cats:
        so, sn = stats(o[c]['items']), stats(n[c]['items'])
        lines.append(f"| {n[c]['label']} | {so['n']}→{sn['n']} | "
                     f"{fmt(so['sales50'])}→{fmt(sn['sales50'])} | "
                     f"{fmt(so['sales75'])}→{fmt(sn['sales75'])} | "
                     f"{fmt(so['rev50'])}→{fmt(sn['rev50'])} | "
                     f"{fmt(so['bsr25'])}→{fmt(sn['bsr25'])} |")
    lines.append("")
    lines.append("## 二、榜单变化")
    lines.append("")
    lines.append("| 类目 | 蓝海（前→后） | 热卖（前→后） | 新增入榜款 |")
    lines.append("|---|---:|---:|---|")
    total_blue_o = total_blue_n = total_hot_o = total_hot_n = 0
    detail = []
    for c in cats:
        so, sn = stats(o[c]['items']), stats(n[c]['items'])
        bo = [x for x in o[c]['items'] if blue_qualify(x, so)]
        bn = [x for x in n[c]['items'] if blue_qualify(x, sn)]
        ho = [x for x in o[c]['items'] if hot_qualify(x, so)]
        hn = [x for x in n[c]['items'] if hot_qualify(x, sn)]
        total_blue_o+=len(bo);total_blue_n+=len(bn);total_hot_o+=len(ho);total_hot_n+=len(hn)
        before = {x['asin'] for x in bo+ho}
        newly = [x for x in bn+hn if x['asin'] not in before]
        lines.append(f"| {n[c]['label']} | {len(bo)}→{len(bn)} | {len(ho)}→{len(hn)} | {len(newly)} |")
        if newly:
            for x in newly:
                typ = '蓝海' if x in bn else '热卖'
                detail.append(f"- [{n[c]['label']}][{typ}] {x['asin']} {x.get('brand','')} | 月销 {fmt(x.get('sales'))} | {x.get('title','')[:70]}")
    lines.append(f"| **合计** | **{total_blue_o}→{total_blue_n}** | **{total_hot_o}→{total_hot_n}** | — |")
    lines.append("")
    lines.append("## 三、新入榜商品明细")
    lines.append("")
    lines += detail if detail else ["（无新增入榜款）"]
    lines.append("")
    lines.append("## 四、注意事项")
    lines.append("")
    lines.append("- 新增 126 款会改变类目内分位，原有商品的入榜资格也会重算（可能新增、也可能掉出）。")
    lines.append("- 4 款无销量商品已剔除，不参与门槛计算；无差评样本的 24 款正常入表但 pain 为空。")
    lines.append("- grow/rev 保持 MCP 口径；margin/fba/bsr/buy/best/ac 从原始 Excel 同源回填。")
    lines.append("- 以上为确定性计算，非估算；规则答案仍须点开商品页核对。")
    open(OUT,'w',encoding='utf-8').write("\n".join(lines))
    print("\n".join(lines))
    print("输出:", OUT)

if __name__ == "__main__":
    main()
