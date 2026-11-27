# -*- coding: utf-8 -*-
"""从原始 Excel 重建 V7：严格同剂型过滤 + ASIN 去重 + 增长率归一化 + 证据口径修正。"""
import os, re, json, statistics
from openpyxl import load_workbook

BASE = r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
NAMES = {
    'depilatory':'脱毛膏','porestrip':'鼻贴','bodylotion':'身体乳','waxstrip':'脱毛贴',
    'serum':'面部精华液','cleanser':'洁面乳','toner':'爽肤水','lipmask':'唇膜'
}
LABEL = {
    'depilatory':'脱毛膏','porestrip':'去黑头鼻贴','bodylotion':'身体乳','waxstrip':'脱毛贴',
    'serum':'面部精华液','cleanser':'洁面乳','toner':'爽肤水','lipmask':'唇膜'
}
ORDER = list(NAMES.keys())

# 严格同剂型规则：小类目白名单（主）+ 标题白/黑名单（辅）
RULES = {
 'depilatory': dict(
   subs=['Face & Body Hair Depilatories'],
   white=['hair removal','depilatory'],
   black=['spray','wax','tweezer','razor','gel','ipl','laser','body oil','shaving cream']),
 'porestrip': dict(
   subs=['Pore Cleansing Strips','Blemish & Blackhead Removal Tools\nPore Cleansing Strips',
         'Pore Cleansing Strips\nFacial Cleansing Products'],
   white=['pore strip','blackhead','nose strip','black head','鼻贴','黑头'],
   black=['nasal','pimple patch','acne patch','blemish patch','snore','sleeping','祛痘贴','通气鼻贴']),
 'bodylotion': dict(
   subs=['Body Lotions','Body Lotions\nFacial Creams & Moisturizers'],
   white=['lotion','润肤乳','身体乳'],
   black=['body wash','shower gel','body cream','moisturizing cream','lip balm','body butter']),
 'waxstrip': dict(
   subs=['Hair Removal Waxing Strips','Hair Waxing Kits'],
   white=['wax strip','waxing strip','wax kit'],
   black=['tweezer','razorless','hair removal cream','laser','ipl','epilator']),
 'serum': dict(
   subs=['Facial Serums'],
   white=['serum'],
   black=['toner','pad','cream','spray','mist','exfoliating','bha']),
 'cleanser': dict(
   subs=['Facial Cleansing Washes','Facial Cleansing Gels','Facial Cleansing Products'],
   white=['cleanser','face wash','facial wash','foaming wash','cleansing'],
   black=['toner','pad','makeup remover','wipes','cleansing oil','exfoliating']),
 'toner': dict(
   subs=['Facial Toners & Astringents'],
   white=['toner','astringent'],
   black=['serum','pad','cream','pdrn','collagen','bha']),
 'lipmask': dict(
   subs=['Lip Care Products','Lip Balms & Moisturizers'],
   white=['lip mask','lip sleeping mask','overnight lip mask'],
   black=['lip stain','lip gloss','glowy balm','plumping','scrub','lip balm']),
}

def num(v, default=None):
    try:
        if v is None or v == '': return default
        return float(v)
    except (TypeError, ValueError):
        return default

def truthy(v):
    if v is None: return False
    if isinstance(v, bool): return v
    s = str(v).strip().lower()
    return s not in ('', '0', 'false', 'no', 'none', 'nan')

def read_excel(fp, sheet='US'):
    wb = load_workbook(fp, read_only=True, data_only=True)
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    hdr = list(rows[0])
    return hdr, rows[1:]

def read_history(fp):
    wb = load_workbook(fp, read_only=True, data_only=True)
    ws = wb['产品历史月销量']
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    hdr = list(rows[0])
    months = [h for h in hdr if isinstance(h, str) and re.match(r'^\d{4}-\d{2}$', h)]
    mi = {h: hdr.index(h) for h in months}
    out = {}
    for r in rows[1:]:
        asin = r[1] if len(r) > 1 else None
        if not asin or asin in out: continue
        out[asin] = [num(r[mi[h]]) for h in months]
    return out

def passes(cat, sub, title):
    rule = RULES[cat]
    t = (title or '').lower()
    if sub not in rule['subs']: return False
    if not t: return False
    if any(b in t for b in rule['black']): return False
    if rule['white'] and not any(w in t for w in rule['white']): return False
    return True

def norm_growth(raw):
    v = num(raw, None)
    if v is None: return None, False
    if abs(v) > 5:      # 单元格格式为百分比，原值为百分比点：90 => 90% => 0.9
        return round(v/100, 4), True
    return round(v, 4), False

def trend_of(hist_vals):
    vals = [v for v in (hist_vals or [])[:12] if v is not None]
    if not vals: return {'tag':'数据不足','pts':[]}
    pts = list(reversed(vals))
    if len(vals) < 6:
        return {'tag':'新品','recent':None,'prev':None,'ratio':None,'pts':pts}
    recent = sum(vals[:3])/3
    prev = sum(vals[3:6])/3
    ratio = recent/prev if prev else None
    tag = '起量' if ratio is not None and ratio >= 1.3 else ('下滑' if ratio is not None and ratio <= 0.7 else '稳定')
    return {'tag':tag,'recent':round(recent),'prev':round(prev),'ratio':round(ratio,2) if ratio else None,'pts':pts}

# ---- 差评主题复核：从 allNegative 重建，修正误标 ----
pain = json.load(open(os.path.join(BASE,'data','pain_points.json'), encoding='utf-8'))
FIX = {
 ('bodylotion','R1NNVICC4XTK4W'): ['贴合/使用不便','包装/分量不足'],   # 泵头故障，不是无效
 ('bodylotion','R1NXZFQOWTXAP4'): ['气味难闻'],                       # 气味投诉，不是刺激
}
clean_pain = {}
for cat, p in pain.items():
    q = dict(p)
    neg = []
    for r in p['allNegative']:
        rid = r['url'].rsplit('/',1)[-1]
        themes = FIX.get((cat, rid), r.get('themes', []))
        rr = dict(r); rr['themes'] = themes
        neg.append(rr)
    counts, examples = {}, {}
    for r in neg:
        for th in r['themes']:
            counts[th] = counts.get(th,0)+1
            examples.setdefault(th,[]).append({
                'text': r['content'], 'rating': r['rating'], 'date': r['date'],
                'asin': r['asin'], 'url': r['url']
            })
    q['allNegative'] = neg
    q['negativeCount'] = len(neg)
    q['themeCounts'] = counts
    q['examples'] = examples
    q['themeIsMultiLabel'] = True
    clean_pain[cat] = q

amz = json.load(open(os.path.join(BASE,'data','amazon_scores.json'), encoding='utf-8'))
kw = json.load(open(os.path.join(BASE,'data','kw_clean.json'), encoding='utf-8'))

DATA = {}
audit = {}
for cat, cn in NAMES.items():
    hdr, raw = read_excel(os.path.join(BASE,'当前综合数据',cn+'-卖家精灵.xlsx'))
    idx = {h:i for i,h in enumerate(hdr)}
    def g(r, name):
        i = idx.get(name)
        return r[i] if i is not None and i < len(r) else None
    hist = read_history(os.path.join(BASE,'历史数据',cn+'-卖家精灵.xlsx'))
    kept, seen = [], {}
    dropped_sub, dropped_title, dedup = 0, 0, 0
    for r in raw:
        asin = g(r,'ASIN'); sub = g(r,'小类目'); title = g(r,'商品标题')
        if not asin: continue
        if sub not in RULES[cat]['subs']:
            dropped_sub += 1; continue
        if not passes(cat, sub, title):
            dropped_title += 1; continue
        parent = str(g(r,'父ASIN') or '').strip() or asin
        sales = num(g(r,'月销量'), 0) or 0
        # SellerSprite 把父体月销量复制到每个子 ASIN：同品牌+同月销量+同变体数视为同一父体，只留 1 行
        variants = int(num(g(r,'变体数'), 0) or 0)
        if variants > 1:
            dkey = ('V', str(g(r,'品牌') or '').strip().lower(), int(sales), variants)
        else:
            dkey = ('A', parent)
        if dkey in seen:
            dedup += 1; continue
        grow, growFlag = norm_growth(g(r,'月销量增长率'))
        ainfo = (amz.get(cat) or {}).get(asin) or {}
        item = {
            'asin': asin,
            'brand': str(g(r,'品牌') or '—').strip(),
            'title': str(title or '').strip(),
            'sales': int(sales),
            'grow': grow,
            'growFlag': '原值 %s 已按百分比点归一化，待 SellerSprite 复核' % g(r,'月销量增长率') if growFlag else None,
            'rev': num(g(r,'月销售额($)'), 0),
            'bsrBig': num(g(r,'大类BSR')),
            'bsrSmall': num(g(r,'小类BSR')),
            'price': num(g(r,'价格($)')),
            'margin': num(g(r,'毛利率')),
            'fba': num(g(r,'FBA($)')),
            'days': num(g(r,'上架天数')),
            'best': truthy(g(r,'Best Seller标识')),
            'ac': truthy(g(r,"Amazon's Choice")),
            'seller': str(g(r,'Buybox卖家') or '—').strip(),
            'url': 'https://www.amazon.com/dp/%s' % asin,
            'trend': trend_of(hist.get(asin)),
            'stars': num(ainfo.get('amzStars') or ainfo.get('stars')),
            'reviews': ainfo.get('amzReviews') or ainfo.get('reviews') or '',
            'buy': ainfo.get('amzBuy') or ainfo.get('buy') or '',
        }
        seen[dkey] = item
        kept.append(item)
    kept.sort(key=lambda x: x['sales'] or 0, reverse=True)
    kept = kept[:15]

    total = sum(x['sales'] or 0 for x in kept)
    bmap, smap = {}, {}
    for x in kept:
        bmap[x['brand']] = bmap.get(x['brand'],0) + (x['sales'] or 0)
        smap[x['seller']] = smap.get(x['seller'],0) + (x['sales'] or 0)
    brands = [{'name':k,'sales':v,'share':round(v/total,4)} for k,v in sorted(bmap.items(), key=lambda kv:-kv[1])]
    sellers = [{'name':k,'sales':v,'share':round(v/total,4)} for k,v in sorted(smap.items(), key=lambda kv:-kv[1])]

    tags = [x['trend']['tag'] for x in kept]
    n_up = tags.count('起量'); n_st = tags.count('稳定'); n_dn = tags.count('下滑')
    n_new = tags.count('新品'); n_na = tags.count('数据不足')
    topb = brands[0] if brands else {'name':'—','share':0}
    top2 = brands[1] if len(brands)>1 else {'name':'—','share':0}
    pdata = clean_pain.get(cat)
    pain_txt = ''
    if pdata:
        th = sorted(pdata['themeCounts'].items(), key=lambda kv:-kv[1])[:2]
        pain_txt = '差评主题（多标签计数）以「%s」%d 条、「%s」%d 条为主。' % (th[0][0],th[0][1],th[1][0],th[1][1]) if len(th)>1 else '差评主题以「%s」%d 条为主。' % (th[0][0],th[0][1])
    else:
        pain_txt = '该品类尚未采集差评原文。'
    grow_flags = sum(1 for x in kept if x['growFlag'])
    if n_up >= max(3, len(kept)*0.4): tag, cls = '起量信号', 'green'
    elif n_na >= len(kept)*0.5: tag, cls = '趋势数据不足', 'red'
    else: tag, cls = '严格核验', 'amber'
    judge_text = (
        '按同剂型严格过滤并去重后保留 %d 个商品（原始 %d 行，跨剂型剔除 %d 行、标题不符剔除 %d 行、同父体/ASIN 去重 %d 行）。'
        'Top1 品牌 %s 占 %.1f%%、Top2 %s 占 %.1f%%（分母=过滤后样本月销量）。'
        '趋势：起量 %d、稳定 %d、下滑 %d、新品 %d、历史未匹配 %d。%s%s'
    ) % (len(kept), len(raw), dropped_sub, dropped_title, dedup,
         topb['name'], topb['share']*100, top2['name'], top2['share']*100,
         n_up, n_st, n_dn, n_new, n_na, pain_txt,
         ('增长率有 %d 行原值异常，已归一化并标记待核，不参与排序。' % grow_flags) if grow_flags else '')
    DATA[cat] = {
        'label': LABEL[cat],
        'judge': {'tag':tag,'cls':cls,'text':judge_text},
        'items': kept, 'brands': brands, 'sellers': sellers,
        'words': kw.get(cat,{}).get('words',[]),
        'pain': clean_pain.get(cat)
    }
    audit[cat] = {'raw':len(raw),'kept':len(kept),'sub_drop':dropped_sub,'title_drop':dropped_title,
                  'dedup':dedup,'grow_flags':grow_flags,'tags':{t:tags.count(t) for t in set(tags)}}

# 只保留 V7 实际有差评的两类
DATA['depilatory']['pain'] = clean_pain.get('depilatory')
DATA['bodylotion']['pain'] = clean_pain.get('bodylotion')

# ---- 替换 V6 静态文案与函数 ----
html = open(os.path.join(BASE,'overseas-selection-v6.html'), encoding='utf-8').read()
new_data_js = 'const DATA = ' + json.dumps(DATA, ensure_ascii=False, separators=(',',':')) + ';\nconst ORDER'
html, n = re.subn(r'const DATA = \{.*?\};\s*const ORDER', new_data_js, html, count=1, flags=re.S)
assert n == 1, 'DATA replace failed'

repls = [
 ('<title>跨境护肤品选品决策看板 V6</title>', '<title>跨境护肤品选品决策看板 V7</title>'),
 ('跨境护肤品选品决策看板 <span class="badge b-blue">V6 精确销量版</span>',
  '跨境护肤品选品决策看板 <span class="badge b-green">V7 严格核验版</span>'),
 ('<div class="sub">8 大品类 · 卖家精灵精确销量/BSR/毛利率/份额 + 27 月历史趋势 + 关键词搜索量 + 真实差评痛点 · 数据截至 2026-11</div>',
  '<div class="sub">8 大品类 · 严格同剂型过滤 + ASIN 去重 · 卖家精灵估算值 + 27 月历史趋势 + 关键词搜索量 · 数据截至 2026-11</div>'),
 ('''<div class="notice">
  <b>数据口径与边界：</b>月销量/销额/BSR/毛利率/市场份额来自卖家精灵（<b>算法估算，非后台精确值</b>，标注 A- 级）；评分与评论数沿用 Amazon 页面抓取值（A 级，因卖家精灵评分数口径冲突已剔除）；关键词搜索量/需供比/PPC 来自卖家精灵关键词挖掘（A- 级）；差评为 Amazon 真实评论原文（A 级）。销量可点开 ASIN 链接核对商品，但估算值无法逐笔验证。<b>无 1688 询盘数据，暂不做"海外热度×国内询盘"交叉判断。</b>
</div>''',
  '''<div class="notice">
  <b>数据口径与边界：</b>销量/销额/BSR/毛利率/份额/关键词搜索量均来自卖家精灵，属<b>算法估算（A-），误差未知</b>，只用于相对排序，不作为财务报表。商品链接、Amazon 页面评分/评论数、差评原文为可点开核对的 A 级证据；<b>评分/评论数仅脱毛膏类目有值，其余类目为空；差评痛点仅覆盖脱毛膏、身体乳</b>。增长率原值含异常百分比点，已归一化并标记“待核”，不参与排序。<b>无 1688 询盘数据，暂不做“海外热度×国内询盘”交叉判断。</b>
</div>'''),
    ('    <option value="grow">按增长率排序</option>\n', ''),
  ('        <th data-k="grow">增长</th>', '        <th>增长 <span class="pmeta" style="color:var(--dim)">不排序</span></th>'),
  ('<h3>竞品与销量 <span class="hint">点击表头可排序 · 共 15 条/类</span></h3>',
  '<h3>竞品与销量 <span class="hint">点击表头可排序 · 已按同剂型过滤并按父体/ASIN 去重</span></h3>'),
 ('<div class="card"><h3>品牌份额 <span class="hint">按月销量</span></h3><div id="brands"></div></div>',
  '<div class="card"><h3>品牌份额 <span class="hint">分母=过滤后样本月销量</span></h3><div id="brands"></div></div>'),
 ('<h3>关键词布局 <span class="hint">月搜索量 · 需供比=需求/供给，越高越蓝海</span></h3>',
  '<h3>关键词布局 <span class="hint">月搜索量 · 需供比=搜索量/商品数 · 品牌词不代表蓝海</span></h3>'),
 ('<h3>差评痛点证据 <span class="hint">Amazon 真实评论原文</span></h3>',
  '<h3>差评痛点证据 <span class="hint">Amazon 真实评论原文 · 主题为多标签计数</span></h3>'),
]
for a,b in repls:
    assert a in html, 'missing text: '+a[:60]
    html = html.replace(a,b,1)

old_legend = html[html.index('<div class="legend">'):html.index('</div>\n</div>\n</div>\n<script>')]
new_legend = '''<div class="legend">
    <b>证据分级：</b><span class="pill">A 级 · 可点开核对</span>Amazon 商品链接、脱毛膏类目页面评分/评论数、脱毛膏与身体乳的真实评论原文。<span class="pill">A- 级 · 算法估算</span>卖家精灵月销量/销额/BSR/毛利率/份额/关键词搜索量，误差未知，只做相对排序。<br>
    <b>本版修复：</b>8 类商品均按 Amazon 小类目白名单 + 标题黑白名单重筛，剔除通气鼻贴、祛痘贴、爽肤棉片、面霜、唇彩、镊子、脱毛仪等非同剂型商品；同一 ASIN 只保留 1 行；增长率原值 &gt;5 的按百分比点归一化并标“待核”，不参与排序。<br>
    <b>趋势判断：</b>基于 27 个月历史表，近 3 月均值 vs 前 3 月均值，≥1.3 倍为“起量”、≤0.7 倍为“下滑”；匹配不足 6 个月标“新品”，完全未匹配标“历史未匹配”。小图仅画最近 12 个月，按各商品自身峰值归一化，<b>不可跨商品比较斜率</b>。<br>
    <b>份额与关键词：</b>品牌/卖家份额分母为过滤后样本月销量，页面展示全部分组而非 Top 8；需供比=搜索量/商品数，仅类目通用词适合判断机会，品牌词（如 laneige lip mask）高需供比不代表蓝海。<br>
    <b>差评：</b>主题计数为多标签次数，同一条评论可计入多个主题，故主题数之和大于独立差评数；泵头故障、气味投诉等误标已复核修正。<b>睡眠面膜、颈部护理、欧洲/东南亚、1688 询盘数据均未纳入。</b>
  '''
html = html.replace(old_legend, new_legend, 1)

old_stats = html[html.index('function renderStats(){'):html.index('function renderTabs(){')]
new_stats = '''function renderStats(){
  const items=ORDER.reduce((s,k)=>s+DATA[k].items.length,0);
  const words=ORDER.reduce((s,k)=>s+DATA[k].words.length,0);
  const raw=ORDER.reduce((s,k)=>s+0,0);
  const flags=ORDER.reduce((s,k)=>s+DATA[k].items.filter(x=>x.growFlag).length,0);
  const html=[
    [ORDER.length,'严格过滤品类'],
    [items,'去重后竞品行'],
    [words,'核心关键词'],
    ['27','历史月份'],
    [flags,'增长率待核行']
  ].map(x=>'<div class="stat"><div class="n">'+x[0]+'</div><div class="l">'+x[1]+'</div></div>').join('');
  document.getElementById('statline').innerHTML=html;
}
'''
html = html.replace(old_stats, new_stats, 1)

old_grow = """'<td class=\"num\">'+(x.grow!==null&&x.grow!==undefined?(x.grow>=0?'<span style=\"color:var(--green)\">+':'<span style=\"color:var(--red)\">')+pct(x.grow)+'</span>':'—')+'</td>'+"""
new_grow = """'<td class=\"num\">'+(x.grow!==null&&x.grow!==undefined?(x.grow>=0?'<span style=\"color:var(--green)\">+':'<span style=\"color:var(--red)\">')+pct(x.grow)+'</span>':'—')+(x.growFlag?'<div class=\"pmeta\" style=\"color:var(--amber)\">待核</div>':'')+'</td>'+"""
assert old_grow in html, 'grow cell not found'
html = html.replace(old_grow, new_grow, 1)

old_shares = """  const mk=(arr,nf)=>arr.length?arr.map(x=>'<div class=\"brandrow\"><div><b>'+x.name+'</b> <span style=\"color:var(--dim)\">'+(x.sales?'月销 '+fmt(x.sales):'')+'</span></div><div>'+pct(x.share)+'</div><div class=\"bar\"><i style=\"width:'+Math.min(100,(x.share||0)*100*2.5)+'%\"></i></div></div>').join(''):'<div class=\"empty\">无数据</div>';"""
new_shares = """  const mk=(arr,nf)=>{const mx=Math.max(...arr.map(x=>x.share||0),0.0001);return arr.length?arr.map(x=>'<div class=\"brandrow\"><div><b>'+x.name+'</b> <span style=\"color:var(--dim)\">'+(x.sales?'月销 '+fmt(x.sales):'')+'</span></div><div>'+pct(x.share)+'</div><div class=\"bar\"><i style=\"width:'+((x.share||0)/mx*100)+'%\"></i></div></div>').join(''):'<div class=\"empty\">无数据</div>';};"""
assert old_shares in html, 'shares fn not found'
html = html.replace(old_shares, new_shares, 1)

old_pain_note = """  let h='<div class=\"kwmeta\" style=\"margin-bottom:8px\">采集 '+p.totalReviews+' 条评论，筛出 '+p.negativeCount+' 条 1–3 星差评，剔除 '+p.dropped.length+' 条噪声</div>';"""
new_pain_note = """  let h='<div class=\"kwmeta\" style=\"margin-bottom:8px\">采集 '+p.totalReviews+' 条评论，筛出 '+p.negativeCount+' 条 1–3 星差评，剔除 '+p.dropped.length+' 条噪声；主题为多标签计数，同一评论可重复计入</div>';"""
assert old_pain_note in html, 'pain note not found'
html = html.replace(old_pain_note, new_pain_note, 1)

old_hdr = """  const hdr=['商品名','品牌','ASIN','月销量','增长率','月销额','小类BSR','价格','毛利率','趋势','近12月销量','链接'];"""
new_hdr = """  const hdr=['商品名','品牌','ASIN','月销量','增长率(已归一化)','增长率备注','月销额','小类BSR','价格','毛利率','趋势','近12月销量','链接'];"""
assert old_hdr in html
html = html.replace(old_hdr, new_hdr, 1)
old_line = """  const line=r=>[r.title,r.brand,r.asin,r.sales,pct(r.grow),r.rev,r.bsrSmall,r.price,pct(r.margin),r.trend&&r.trend.tag,(r.trend&&r.trend.pts||[]).join('|'),r.url].map(x=>'\"'+String(x===null||x===undefined?'':x).replace(/\"/g,'\"\"')+'\"').join(',');"""
new_line = """  const line=r=>[r.title,r.brand,r.asin,r.sales,pct(r.grow),r.growFlag||'',r.rev,r.bsrSmall,r.price,pct(r.margin),r.trend&&r.trend.tag,(r.trend&&r.trend.pts||[]).join('|'),r.url].map(x=>'\"'+String(x===null||x===undefined?'':x).replace(/\"/g,'\"\"')+'\"').join(',');"""
assert old_line in html, 'csv line not found'
html = html.replace(old_line, new_line, 1)

open(os.path.join(BASE,'overseas-selection-v7.html'),'w',encoding='utf-8').write(html)
print(json.dumps(audit, ensure_ascii=False, indent=1))
print('V7 written, bytes', len(html.encode('utf-8')))
