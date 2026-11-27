# -*- coding: utf-8 -*-
"""把八爪鱼 Amazon 美国站评论模板(3389)导出的原始评论清洗成 pain_points 格式。
用法: python clean_reviews.py  (读取 data/reviews_raw_<cat>.json, 输出 data/pain_new.json)
"""
import json, os, re

BASE = r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
DATA = os.path.join(BASE,'data','reviews_raw')
PAIN_OUT = os.path.join(BASE,'data')
CATS = {'porestrip':'去黑头鼻贴','waxstrip':'脱毛贴','serum':'面部精华液',
        'cleanser':'洁面乳','toner':'爽肤水','lipmask':'唇膜'}

# 主题关键词（多标签：一条评论可命中多个主题）
THEMES = {
 '刺激/灼伤/过敏': ['irritat','burn','allerg','rash','redness','sensitiv','itch','sting','break out','broke out','broken out','reaction','swollen','hives','ripped my skin','tore my skin','sore','dry out','dried out','too drying','dries the face'],
 '效果不明显/无效': ['no effect','did not work','does not work','didn t work','don t work','doesn t work','not work','useless','no result','nothing happen','not effective','ineffective','waste','no difference','did nothing','zero effect','not as good','underwhelming','not as advertise','no change','no improvement','not visible','didn t do','does not hydrate','doesn t hydrate','nothing','not worth','unimpressed','haven t noticed','no luck'],
 '气味难闻': ['smell','odor','stink','fragrance','scent','perfume'],
 '贴合/使用不便': ['hard to','difficult','stuck','messy','slip','fall off','stay on','won t stay','doesn t stay','not stay','applicator','uneven','inconvenient','tricky','awkward','hard time getting','gooey','gummy','thick like glue','not sticky','no sticky'],
 '包装/分量不足': ['packag','bottle','container','small','size','amount','quantity','leak','pump','cap','shipping','arrived broken','box','too small'],
}

def norm_rating(v):
    try:
        m = re.search(r'(\d)', str(v))
        return int(m.group(1)) if m else None
    except Exception:
        return None

def label(text):
    t = (text or '').lower()
    out = []
    for th, kws in THEMES.items():
        if any(k in t for k in kws): out.append(th)
    return out or ['其他']

def is_noise(text):
    t = (text or '').strip().lower()
    if len(t) < 8: return True
    # 明显跨品类噪声
    if any(k in t for k in ['phone case','charger','headphone','shipping box','socks','not the product','wrong item']):
        return True
    return False

out = {}
for cat, label_cn in CATS.items():
    fp = os.path.join(DATA, 'reviews_raw_%s.json' % cat)
    if not os.path.exists(fp):
        print('skip', cat, 'no raw file'); continue
    raw = json.load(open(fp, encoding='utf-8'))
    total = len(raw)
    neg, dropped = [], []
    for r in raw:
        rating = norm_rating(r.get('Review_rating'))
        content = str(r.get('Review_content') or '').strip()
        url = str(r.get('Review_URL') or '').strip()
        asin = str(r.get('ASIN') or '').strip()
        if rating is None or rating > 3 or not content:
            continue
        if is_noise(content):
            dropped.append({'asin':asin,'content':content[:120]}); continue
        rid = url.rsplit('/',1)[-1] if url else ''
        neg.append({
            'asin': asin, 'brand': str(r.get('Brand') or ''), 'prod': str(r.get('Product_name') or '')[:80],
            'rating': rating, 'title': str(r.get('Review_title') or '')[:80],
            'content': content, 'date': str(r.get('Date') or '')[:10],
            'url': url or ('https://www.amazon.com/gp/customer-reviews/'+rid),
            'verified': str(r.get('Is_verified') or '').lower() in ('true','1','yes'),
            'themes': label(content),
        })
    counts, examples = {}, {}
    for r in neg:
        for th in r['themes']:
            counts[th] = counts.get(th,0)+1
            examples.setdefault(th,[]).append({
                'text':r['content'],'rating':r['rating'],'date':r['date'],
                'asin':r['asin'],'url':r['url']})
    out[cat] = {
        'label': label_cn, 'totalReviews': total, 'negativeCount': len(neg),
        'dropped': dropped, 'themeCounts': counts, 'examples': examples,
        'allNegative': neg, 'themeIsMultiLabel': True,
    }
    print(cat,'total',total,'neg',len(neg),'dropped',len(dropped),'themes',counts)

json.dump(out, open(os.path.join(PAIN_OUT,'pain_new.json'),'w',encoding='utf-8'), ensure_ascii=False)
print('written pain_new.json', list(out.keys()))
