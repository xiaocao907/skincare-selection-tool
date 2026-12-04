#!/usr/bin/env python3
"""合并后重算类目派生字段 brands/sellers/judge（本地产物，不发布）。

- brands/sellers：按 items 的 sales 重新聚合，share=品牌sales/类目sales合计。
- judge.text：保留原历史描述骨架，但更新随合并变化的事实（款数/Top品牌/趋势/差评），
  并明确标注 2026-12-03 加款重算。原始行数等历史采集信息保留（是事实）。
- 不编造：新增商品无来源字段的项不参与相应统计。
"""
import json, os, re
from collections import defaultdict, Counter

D = 'E:/QY/data'
FN = os.path.join(D, 'all_formal_20261203.json')
d = json.load(open(FN, encoding='utf-8'))

for cat, obj in d['DATA'].items():
    items = obj['items']
    total_sales = sum((x.get('sales') or 0) for x in items)
    # brands
    bs = defaultdict(float)
    for x in items:
        bs[x.get('brand') or '未标注'] += (x.get('sales') or 0)
    old_links = {b['name']: (b.get('link'), b.get('linkType')) for b in obj.get('brands', [])}
    # 每个品牌销量最高的商品 URL，作为新品牌链接 fallback（真实可点开，非编造）
    rep_url = {}
    for x in items:
        n = x.get('brand') or '未标注'
        if x.get('url') and (n not in rep_url or (x.get('sales') or 0) > rep_url[n][1]):
            rep_url[n] = (x['url'], x.get('sales') or 0)
    brands = []
    for name, sales in sorted(bs.items(), key=lambda kv: -kv[1]):
        link, lt = old_links.get(name, (None, None))
        row = {'name': name, 'sales': round(sales, 2), 'share': round(sales / total_sales, 4) if total_sales else 0}
        if link:
            row['link'] = link; row['linkType'] = lt
        elif name in rep_url:
            row['link'] = rep_url[name][0]; row['linkType'] = '代表商品'
        brands.append(row)
    obj['brands'] = brands
    # sellers
    ss = defaultdict(float)
    for x in items:
        ss[x.get('seller') or '未标注'] += (x.get('sales') or 0)
    obj['sellers'] = [{'name': n, 'sales': round(v, 2),
                       'share': round(v / total_sales, 4) if total_sales else 0}
                      for n, v in sorted(ss.items(), key=lambda kv: -kv[1])]
    # judge text
    old = obj['judge']['text']
    # 趋势分布
    tags = Counter((x.get('trend') or {}).get('tag') or '—' for x in items)
    tag_str = '、'.join(f'{t} {tags[t]}' for t in ['起量','稳定','下滑','新品','数据不足'] if tags[t])
    # 品牌 Top2
    b1 = brands[0] if brands else {'name':'—','share':0}
    b2 = brands[1] if len(brands)>1 else {'name':'—','share':0}
    # 差评
    pain = obj['pain']
    neg = pain['allNegative']
    # totalReviews 是旧批次采集总量（历史事实，保留）；negativeCount 与本类 allNegative 同步
    pain['negativeCount'] = len(neg)
    tc = Counter()
    for r in neg:
        for t in r.get('themes', []): tc[t] += 1
    covered = len({r.get('asin') for r in neg if r.get('asin')})
    top3 = '、'.join(f'「{t}」{c} 条' for t, c in tc.most_common(3))
    pain_str = f'差评主题（多标签计数，{len(neg)} 条负评、覆盖 {covered} 个 ASIN）以 {top3} 为主'
    # 替换旧文本中的事实数字（正则，只改第一处）
    text = old
    text = re.sub(r'保留 \d+ 个商品', f'保留 {len(items)} 个商品', text, count=1)
    text = re.sub(r'Top1 品牌 [^占]+ 占 [\d.]+%、Top2 [^占]+ 占 [\d.]+%',
                  f'Top1 品牌 {b1["name"]} 占 {b1["share"]*100:.1f}%、Top2 {b2["name"]} 占 {b2["share"]*100:.1f}%', text, count=1)
    text = re.sub(r'趋势：[^。]+。', f'趋势：{tag_str}。', text, count=1)
    text = re.sub(r'差评主题（多标签计数，[^）]+）以 [^。]+为主', pain_str, text, count=1)
    text += f'（2026-12-03 加款重算：新增商品并入后上述款数、品牌份额、趋势分布与差评统计按当前 {len(items)} 款重新计算；原始采集行数为历史事实）'
    obj['judge']['text'] = text
    print(f'{obj["label"]}: {len(items)} 款, Top1 {b1["name"]} {b1["share"]*100:.1f}%, 差评 {len(neg)}/{covered}')

json.dump(d, open(FN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('已重算派生字段并写回', FN)
