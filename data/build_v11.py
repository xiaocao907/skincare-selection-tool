# -*- coding: utf-8 -*-
"""V11: 用新导出的历史数据文件重建精华液样本(58款Serums, 51款带价格+27月趋势),
叠加八爪鱼采集的 Amazon 页面真实详情(价格/评分/评论数/BSR) 10 款。"""
import os, re, json
from openpyxl import load_workbook
BASE = r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'

KNOWN_BRANDS = ['The Ordinary','La Roche-Posay','CeraVe','COSRX','medicube','ANUA','Anua',
 'MEDITHERAPY','Good Molecules','Arencia','Olay','Garnier','Maybelline','L\'Oreal','Neutrogena',
 'Vichy','SkinCeuticals','Paula\'s Choice','Naturium','Beauty of Joseon','Round Lab','Torriden',
 'Some By Mi','Differin','Nivea','Eucerin','Aveeno','Cetaphil','Vanicream','JUMISO','iUNIK',
 'SKIN1004','Drunk Elephant','Tatcha','Summer Fridays','Rhode','Glow Recipe','Prequel','Necessaire']
def brand_of(title):
    t=(title or '').strip()
    for b in KNOWN_BRANDS:
        if t.lower().startswith(b.lower()): return b
    return t.split()[0] if t else '—'

def num(v):
    try: return float(str(v).replace(',','').replace('$','').strip())
    except: return None

def trend_of(vals):
    # vals: 最近->最旧 (2026-11 first)
    recent=[v for v in vals[:3] if v is not None]
    prior=[v for v in vals[3:6] if v is not None]
    if len(recent)<2 or len(prior)<2:
        return {'tag':'新品' if sum(1 for v in vals if v)>=2 else '数据不足','pts':list(reversed(vals[:12]))}
    a=sum(recent)/len(recent); b=sum(prior)/len(prior)
    if b==0: tag='新品'
    elif a>=b*1.3: tag='起量'
    elif a<=b*0.7: tag='下滑'
    else: tag='稳定'
    return {'tag':tag,'pts':list(reversed(vals[:12]))}

# ---- 读新导出文件 ----
fp = os.path.join(BASE,'当前综合数据','面部精华液当前-卖家精灵.xlsx')
wb = load_workbook(fp, read_only=True, data_only=True)
rows=list(wb['产品历史月销量'].iter_rows(values_only=True))
pr=list(wb['历史月价格'].iter_rows(values_only=True))
wb.close()
h=list(rows[0]); idx={x:i for i,x in enumerate(h) if x}
months=[x for x in h if isinstance(x,str) and re.match(r'^\d{4}-\d{2}$',x)]
hp=list(pr[0]); ip={x:i for i,x in enumerate(hp) if x}
price_col = '2026-11($)' if '2026-11($)' in ip else '2026-11'
pmap={}
for x in pr[1:]:
    a=str(x[ip.get('ASIN',1)] or '').strip()
    if a: pmap[a]=num(x[ip[price_col]]) if price_col in ip else None

seen=set(); items=[]
for r in rows[1:]:
    a=str(r[idx['ASIN']] or '').strip()
    cat=str(r[idx['所属类目']] or ''); title=str(r[idx['商品标题']] or '').strip()
    tl=title.lower()
    if not a or a in seen: continue
    if 'Serums' not in cat or 'eye' in cat.lower(): continue
    if not any(k in tl for k in ('serum','ampoule')): continue
    if any(k in tl for k in ('mist','spray','toner')): continue
    seen.add(a)
    vals=[num(r[idx[m]]) for m in months]
    sales=int(vals[0] or 0)
    if sales<=0: continue
    items.append({
        'asin':a,'brand':brand_of(title),'title':title,'sales':sales,
        'grow':None,'growFlag':None,'rev':None,
        'bsrBig':None,'bsrSmall':None,'price':pmap.get(a),'margin':None,'fba':None,'days':None,
        'best':False,'ac':False,'seller':'—','url':'https://www.amazon.com/dp/'+a,
        'trend':trend_of(vals),'stars':None,'reviews':'','buy':'',
    })
items.sort(key=lambda x:-x['sales'])

# ---- 叠加八爪鱼真实详情 ----
det=json.load(open(os.path.join(BASE,'data','detail_serum.json'),encoding='utf-8'))
dmap={r['ASIN']:r for r in det}
def bsr_of(s):
    m=re.search(r'#([\d,]+)\s+in\s+Facial Serums', s or '')
    return int(m.group(1).replace(',','')) if m else None
def bsr_big(s):
    m=re.search(r'#([\d,]+)\s+in\s+Beauty', s or '')
    return int(m.group(1).replace(',','')) if m else None
def price_of(s):
    m=re.search(r'\$([\d,.]+)', s or '')
    return float(m.group(1).replace(',','')) if m else None
enriched=0
for x in items:
    d=dmap.get(x['asin'])
    if not d: continue
    p=price_of(d.get('Price'))
    if p: x['price']=p
    try: x['stars']=float(d['Rating']) if d.get('Rating') else x['stars']
    except: pass
    rc=re.sub(r'[^0-9]','',str(d.get('Review_Count') or ''))
    if rc: x['reviews']=rc
    bs=bsr_of(d.get('Best_Sellers_Rank'))
    if bs: x['bsrSmall']=bs
    bb=bsr_big(d.get('Best_Sellers_Rank'))
    if bb: x['bsrBig']=bb
    enriched+=1

# ---- 重算份额 ----
total=sum(x['sales'] for x in items) or 1
bmap={}
for x in items: bmap[x['brand']]=bmap.get(x['brand'],0)+x['sales']
brands=[{'name':k,'sales':v,'share':round(v/total,4)} for k,v in sorted(bmap.items(),key=lambda kv:-kv[1])]
tags=[x['trend']['tag'] for x in items]
topb=brands[0] if brands else {'name':'—','share':0}
top2=brands[1] if len(brands)>1 else {'name':'—','share':0}
judge=('面部精华液改用本次新导出的历史数据表：按 Serums 类目 + 标题含 serum/ampoule 筛选去重，'
 '得到 %d 款真精华（%d 款有 2026-11 价格）。销量取历史表 2026-11 月列（卖家精灵估算），保留 27 个月趋势；'
 '其中 %d 款叠加了 2026-11-24 采集的 Amazon 页面真实价格/评分/评论数/小类 BSR（A 级证据，价格与评分为变体实时值）。'
 '毛利率历史表无此列，仍留空。Top1 品牌 %s 占 %.1f%%、Top2 %s 占 %.1f%%（分母=本表 %d 款精华销量之和）。'
 '趋势：起量 %d、稳定 %d、下滑 %d、其他 %d。'
) % (len(items),sum(1 for x in items if x['price']),enriched,topb['name'],topb['share']*100,
     top2['name'],top2['share']*100,len(items),tags.count('起量'),tags.count('稳定'),
     tags.count('下滑'),len(tags)-tags.count('起量')-tags.count('稳定')-tags.count('下滑'))

# ---- 注入 V10 ----
p=os.path.join(BASE,'overseas-selection-v10.html')
html=open(p,encoding='utf-8').read()
m=re.search(r'const DATA = (\{.*?\});\s*const ORDER',html,re.S)
DATA=json.loads(m.group(1))
DATA['serum']['items']=items
DATA['serum']['brands']=brands
DATA['serum']['judge']={'tag':'新表重建+真实详情','cls':'green','text':judge}
new_js='const DATA = '+json.dumps(DATA,ensure_ascii=False,separators=(',',':'))+';\nconst ORDER'
html=html[:m.start()]+new_js+html[m.end():]

html=html.replace('<title>跨境护肤品选品决策看板 V10</title>','<title>跨境护肤品选品决策看板 V11</title>',1)
html=html.replace('V10 增长率确认+评分补齐版','V11 精华液重建+真实详情页',1)
html=html.replace('精华液由历史表扩充 51 款 · 卖家精灵估算值','精华液 58 款(新表重建+10款真实详情) · 卖家精灵估算值',1)
html=html.replace('<b>面部精华液：</b>当前综合表导错类目，改用历史数据表扩充至 51 款真精华（仅 2026-11 月销量 + 27 月趋势，无价格/BSR/毛利率/评分）。',
    '<b>面部精华液：</b>改用本次新导出历史表重建至 %d 款真精华，其中 %d 款有 2026-11 价格，%d 款叠加 Amazon 页面真实价格/评分/评论数/BSR（11-24 采集）；毛利率仍无。' % (len(items),sum(1 for x in items if x['price']),enriched),1)
html=html.replace('<b>精华液口径：</b>销量取历史表 2026-11 月列（非当前综合表），仅用于相对排序；份额分母为本表 51 款精华销量之和。',
    '<b>精华液口径：</b>销量/销额取历史表 2026-11 月列，价格部分为新表历史价格、部分为 Amazon 页面实时价，份额分母为本表 %d 款精华销量之和。' % len(items),1)

out=os.path.join(BASE,'overseas-selection-v11.html')
open(out,'w',encoding='utf-8').write(html)
print('V11 written',len(html.encode('utf-8')))
print('serum items',len(items),'with price',sum(1 for x in items if x['price']),'enriched',enriched)
print('tags',{t:tags.count(t) for t in set(tags)})
print('top5',[(x['brand'],x['sales'],x['price'],x['stars']) for x in items[:5]])
