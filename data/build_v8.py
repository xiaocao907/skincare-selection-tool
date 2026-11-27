# -*- coding: utf-8 -*-
"""V8: 用历史数据表的 51 款真精华扩充面部精华液（当前综合表导错类目只剩 1 款）。"""
import os, re, json
from openpyxl import load_workbook

BASE = r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'

def num(v, default=None):
    try:
        if v is None or v == '': return default
        return float(v)
    except (TypeError, ValueError):
        return default

def trend_of(vals):
    vs = [v for v in (vals or [])[:12] if v is not None]
    if not vs: return {'tag':'数据不足','pts':[]}
    pts = list(reversed(vs))
    if len(vs) < 6:
        return {'tag':'新品','recent':None,'prev':None,'ratio':None,'pts':pts}
    recent = sum(vs[:3])/3; prev = sum(vs[3:6])/3
    ratio = recent/prev if prev else None
    tag = '起量' if ratio is not None and ratio>=1.3 else ('下滑' if ratio is not None and ratio<=0.7 else '稳定')
    return {'tag':tag,'recent':round(recent),'prev':round(prev),'ratio':round(ratio,2) if ratio else None,'pts':pts}

KNOWN_BRANDS = ['La Roche-Posay','The Ordinary','Good Molecules','COSRX','MEDITHERAPY','Anua',
    'Obagi','CeraVe','Drunk Elephant','TruSkin',"L'Oreal Paris",'medicube','Vibriance','Olay',
    "PURA D'OR",'EQQUALBERRY','No7','celimax','Cetaphil','SKIN1004','Torriden',"Paula's Choice",
    'Estée Lauder','Arencia','SKIN1004']

def brand_of(title):
    t = (title or '').strip()
    for b in KNOWN_BRANDS:
        if t.lower().startswith(b.lower()): return b
    if re.match(r'^(3 Pack|Vitamin C Serum For Face)', t, re.I): return '—'
    return t.split()[0] if t else '—'

# ---- 读历史表面部精华液 ----
fp = os.path.join(BASE,'历史数据','面部精华液-卖家精灵.xlsx')
wb = load_workbook(fp, read_only=True, data_only=True)
ws = wb['产品历史月销量']
rows = list(ws.iter_rows(values_only=True))
wb.close()
hdr = list(rows[0]); idx = {x:i for i,x in enumerate(hdr)}
months = [h for h in hdr if isinstance(h,str) and re.match(r'^\d{4}-\d{2}$',h)]
assert months and months[0]=='2026-11', months[:3]

seen = set(); items = []
for r in rows[1:]:
    asin = str(r[idx['ASIN']] or '').strip()
    cat  = str(r[idx['所属类目']] or '')
    title = str(r[idx['商品标题']] or '').strip()
    tl = title.lower()
    if not asin or asin in seen: continue
    if 'serum' not in cat.lower() or 'eye' in cat.lower(): continue
    if not any(k in tl for k in ('serum','ampoule')): continue
    if any(k in tl for k in ('mist','spray','toner')): continue
    seen.add(asin)
    vals = [num(r[idx[m]]) for m in months]
    sales = num(vals[0], 0) or 0          # 2026-11 月销量
    items.append({
        'asin': asin,
        'brand': brand_of(title),
        'title': title,
        'sales': int(sales),
        'grow': None, 'growFlag': None,
        'rev': None, 'bsrBig': None, 'bsrSmall': None,
        'price': None, 'margin': None, 'fba': None, 'days': None,
        'best': False, 'ac': False, 'seller': '—',
        'url': 'https://www.amazon.com/dp/%s' % asin,
        'trend': trend_of(vals),
        'stars': None, 'reviews': '', 'buy': '',
    })

items.sort(key=lambda x: x['sales'], reverse=True)
total = sum(x['sales'] for x in items) or 1
bmap = {}
for x in items:
    bmap[x['brand']] = bmap.get(x['brand'],0) + x['sales']
brands = [{'name':k,'sales':v,'share':round(v/total,4)} for k,v in sorted(bmap.items(),key=lambda kv:-kv[1])]
tags = [x['trend']['tag'] for x in items]
n_up = tags.count('起量'); n_st = tags.count('稳定'); n_dn = tags.count('下滑'); n_na = tags.count('新品')+tags.count('数据不足')
topb = brands[0] if brands else {'name':'—','share':0}
top2 = brands[1] if len(brands)>1 else {'name':'—','share':0}

judge = (
    '当前综合表导出类目有误（原始 67 行中 59 行是爽肤水/Facial Toners & Astringents），严格同剂型后仅剩 1 款真精华，'
    '不足以判断市场。本次扩充改用<b>历史数据表</b>：按「所属类目含 Serums + 排除眼部精华 + 标题含 serum/ampoule + 排除喷雾/爽肤水」筛选并去重，'
    '得到 %d 款真精华。销量取历史表 2026-11 月列（卖家精灵估算，与当前表口径可能略有差异），保留 27 个月趋势；'
    '历史表不含价格/BSR/毛利率/评分字段，故这些列显示 —，品牌由商品标题识别。'
    'Top1 品牌 %s 占 %.1f%%、Top2 %s 占 %.1f%%（分母=本表 %d 款精华 2026-11 月销量之和）。'
    '趋势：起量 %d、稳定 %d、下滑 %d、数据不足 %d。该品类未采集差评原文。'
) % (len(items), topb['name'], topb['share']*100, top2['name'], top2['share']*100,
     len(items), n_up, n_st, n_dn, n_na)

# ---- 从 V7 提取 DATA 并替换 serum ----
p = os.path.join(BASE,'overseas-selection-v7.html')
html = open(p,encoding='utf-8').read()
m = re.search(r'const DATA = (\{.*?\});\s*const ORDER', html, re.S)
assert m, 'DATA not found in V7'
DATA = json.loads(m.group(1))
DATA['serum']['items'] = items
DATA['serum']['brands'] = brands
DATA['serum']['sellers'] = []
DATA['serum']['judge'] = {'tag':'历史表扩充','cls':'amber','text':judge}

new_data_js = 'const DATA = ' + json.dumps(DATA, ensure_ascii=False, separators=(',',':')) + ';\nconst ORDER'
html = html[:m.start()] + new_data_js + html[m.end():]

# ---- 文案替换 ----
html = html.replace('<title>跨境护肤品选品决策看板 V7</title>','<title>跨境护肤品选品决策看板 V8</title>',1)
html = html.replace('跨境护肤品选品决策看板 <span class="badge b-green">V7 严格核验版</span>',
                    '跨境护肤品选品决策看板 <span class="badge b-green">V8 严格核验+精华扩充版</span>',1)
html = html.replace('严格同剂型过滤 + ASIN 去重 · 卖家精灵估算值','严格同剂型过滤 + ASIN 去重 · 精华液由历史表扩充 51 款 · 卖家精灵估算值',1)
html = html.replace('<b>无 1688 询盘数据，暂不做“海外热度×国内询盘”交叉判断。</b>',
    '<b>面部精华液：</b>当前综合表导错类目，改用历史数据表扩充至 51 款真精华（仅 2026-11 月销量 + 27 月趋势，无价格/BSR/毛利率/评分）。<b>无 1688 询盘数据，按现有卖家精灵数据做相对比较，不做“海外热度×国内询盘”交叉判断。</b>',1)
html = html.replace('<b>本版修复：</b>8 类商品均按',
    '<b>V8 扩充：</b>面部精华液从 1 款扩充到 %d 款（历史表 Serums 类目，品牌由标题识别，价格/BSR/毛利率等字段因历史表无此列而留空）。<b>V7 修复：</b>8 类商品均按' % len(items),1)
html = html.replace('<b>差评：</b>主题计数为多标签次数',
    '<b>精华液口径：</b>销量取历史表 2026-11 月列（非当前综合表），仅用于相对排序；份额分母为本表 51 款精华销量之和。<b>差评：</b>主题计数为多标签次数',1)

out = os.path.join(BASE,'overseas-selection-v8.html')
open(out,'w',encoding='utf-8').write(html)
print('V8 written:',out,'bytes',len(html.encode('utf-8')))
print('serum items',len(items),'brands',len(brands))
print('tags',{t:tags.count(t) for t in set(tags)})
print('top5:',[(x['brand'],x['sales']) for x in items[:5]])
print('judge:',judge[:200])
