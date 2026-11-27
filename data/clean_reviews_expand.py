# -*- coding: utf-8 -*-
"""扩样评论清洗：合并原始 reviews_raw + 新采集 reviews_expand_<cat>.json，
重新清洗成 pain_expand.json。字段映射兼容 3388/3389 两种导出。"""
import json, os, re

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)))
CATS = {'depilatory':'脱毛膏','porestrip':'去黑头鼻贴','bodylotion':'身体乳',
        'waxstrip':'脱毛贴','serum':'面部精华液','cleanser':'洁面乳','toner':'爽肤水','lipmask':'唇膜'}

# 归类规则 v2：修正撇号归一化后的匹配（原 'didn t work' 与归一化后的 'didnt work' 永不匹配），
# 补入西语高频否定/无效表述与常见形变。只增补明确指向既有的主题的词，避免过度归类。
THEMES = {
 '刺激/灼伤/过敏': ['irritat','burn','allerg','rash','redness','sensitiv','itch','sting','break out','broke out','broken out','reaction','swollen','hives','ripped my skin','tore my skin','sore','dry out','dried out','too drying','very drying','dries the face','pulling','painful','broke me out','broken me out','made my face','made my skin','rush','killing me','peel away','irritacion','sensibles','atopicas','erupcion'],
 '效果不明显/无效': ['no effect','did not work','does not work','didn t work','don t work','doesn t work','didnt work','dont work','doesnt work','not work','useless','no result','get the results','got the results','nothing happen','not effective','ineffective','waste','no difference','did nothing','zero effect','not as good','underwhelming','not as advertise','no change','no improvement','not visible','didn t do','didnt do','does not hydrate','doesn t hydrate','doesnt hydrate','nothing','not worth','unimpressed','haven t noticed','havent noticed','no luck','not remove','didn t remove','doesn t remove','didnt remove','doesnt remove','not even','never work','no results','did not do','does not do','didnt do anything','doesnt do anything','not do anything','no ayuda','no funciona','no sirve','pésimo','no hace nada','no noté','no note','sin resultados','no effecto'],
 '气味难闻': ['smell','odor','stink','fragrance','scent','perfume','olor','hedor'],
 '贴合/使用不便': ['hard to','difficult','stuck','messy','slip','fall off','stay on','won t stay','doesn t stay','not stay','applicator','uneven','inconvenient','tricky','awkward','hard time getting','gooey','gummy','thick like glue','not sticky','no sticky','wont stay','doesnt stay','dificil'],
 '包装/分量不足': ['packag','bottle','container','small','size','amount','quantity','leak','pump','cap','shipping','arrived broken','box','too small','envase','pequeño','pequeno'],
}

def norm_rating(v):
    m = re.search(r'(\d)', str(v) or '')
    return int(m.group(1)) if m else None

def label(text):
    t = (text or '').lower()
    # 撇号/弯引号直接删除：使 "didn't work" → "didnt work" 命中新增的 didnt 规则；
    # 原 "didn t work"（已带空格）由旧规则保留覆盖
    t = re.sub(r"['’`]", '', t)
    t = re.sub(r'\s+', ' ', t)
    out = [th for th,kws in THEMES.items() if any(k in t for k in kws)]
    return out or ['其他']

def is_noise(text):
    t = (text or '').strip().lower()
    if len(t) < 8: return True
    if any(k in t for k in ['phone case','charger','headphone','shipping box','socks','not the product','wrong item']):
        return True
    return False

def norm_row(r):
    """统一 3388(综合)/3389(美国站)/旧清洗 字段到标准名"""
    return {
        'asin': str(r.get('ASIN') or r.get('asin') or '').strip(),
        'brand': str(r.get('Brand') or r.get('brand') or ''),
        'prod': str(r.get('Product_name') or r.get('prod') or '')[:80],
        'rating': norm_rating(r.get('Review_rating') or r.get('rating')),
        'title': str(r.get('Review_title') or r.get('title') or '')[:80],
        'content': str(r.get('Review_content') or r.get('content') or '').strip(),
        'date': str(r.get('Date') or r.get('date') or '')[:10],
        'url': str(r.get('Review_URL') or r.get('url') or '').strip(),
        'verified': str(r.get('Is_verified') or '').lower() in ('true','1','yes') or bool(r.get('verified')),
    }

out = {}
for cat, label_cn in CATS.items():
    raws = []
    # 旧数据：pain_new.json 的 allNegative（已是清洗后的负评）
    old_pain = os.path.join(BASE,'pain_new.json')
    if os.path.exists(old_pain):
        pdata = json.load(open(old_pain,encoding='utf-8'))
        if cat in pdata:
            for r in pdata[cat].get('allNegative',[]):
                raws.append(norm_row(r))
    # 原始 reviews_raw（若有，重新清洗以免漏）
    fp = os.path.join(BASE,'reviews_raw','reviews_raw_%s.json'%cat)
    if os.path.exists(fp):
        for r in json.load(open(fp,encoding='utf-8')):
            raws.append(norm_row(r))
    for legacy in ['reviews_%s.json'%cat]:
        lp = os.path.join(BASE,legacy)
        if os.path.exists(lp):
            data = json.load(open(lp,encoding='utf-8'))
            arr = data if isinstance(data,list) else (data.get('data') or data.get('items') or [])
            for r in arr: raws.append(norm_row(r))
    # 新扩样
    ep = os.path.join(BASE,'reviews_expand_%s.json'%cat)
    if os.path.exists(ep):
        data = json.load(open(ep,encoding='utf-8'))
        arr = data if isinstance(data,list) else (data.get('data') or data.get('items') or [])
        for r in arr: raws.append(norm_row(r))
    # 去重：按 url 或 (asin, content)
    seen, neg, dropped = set(), [], []
    total_raw = len(raws)
    for r in raws:
        key = r['url'] or (r['asin']+'|'+r['content'][:80])
        if key in seen: continue
        seen.add(key)
        if r['rating'] is None or r['rating']>3 or not r['content']: continue
        if is_noise(r['content']):
            dropped.append({'asin':r['asin'],'content':r['content'][:120]}); continue
        rid = r['url'].rsplit('/',1)[-1] if r['url'] else ''
        neg.append({
            'asin':r['asin'],'brand':r['brand'],'prod':r['prod'],'rating':r['rating'],
            'title':r['title'],'content':r['content'],'date':r['date'],
            'url':r['url'] or ('https://www.amazon.com/gp/customer-reviews/'+rid),
            'verified':r['verified'],'themes':label(r['content']),
        })
    counts, examples = {}, {}
    asins = set()
    for r in neg:
        asins.add(r['asin'])
        for th in r['themes']:
            counts[th] = counts.get(th,0)+1
            examples.setdefault(th,[]).append({'text':r['content'],'rating':r['rating'],
                'date':r['date'],'asin':r['asin'],'url':r['url']})
    out[cat] = {'label':label_cn,'totalReviews':total_raw,'negativeCount':len(neg),
        'coveredAsins':len(asins),'dropped':dropped,'themeCounts':counts,
        'examples':examples,'allNegative':neg,'themeIsMultiLabel':True}
    print(cat,'raw',total_raw,'neg',len(neg),'asins',len(asins),'themes',counts)

json.dump(out, open(os.path.join(BASE,'pain_expand.json'),'w',encoding='utf-8'), ensure_ascii=False)
print('written pain_expand.json')
