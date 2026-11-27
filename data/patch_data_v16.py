# -*- coding: utf-8 -*-
"""V15 数据层修补（在 build_v16.py 之后运行）：
1) 品牌份额每个品牌补真实店铺链接（Excel 品牌链接 / 八爪鱼 Brand_URL）；
2) 竞品/销量标题改为原版英文（Excel 同 ASIN 英文行 / 八爪鱼补采 Title）；
3) 关键词布局只保留 TOP20（按搜索量降序，数据层裁剪 + 渲染标注）。
所有填入值均来自本地真实来源文件，不编造；无来源则保持原值/留空。
"""
import io, os, re, json, sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
HTML = os.path.join(ROOT, 'overseas-selection-v16.html')
sys.path.insert(0, BASE)
from xlsx_read import read

CN = re.compile(r'[\u4e00-\u9fa5]')
s = io.open(HTML, encoding='utf-8').read()

# ---------- 解析 DATA ----------
m = re.search(r'const DATA = (\{.*?\});\nconst ORDER = ', s, re.S)
if not m:
    raise SystemExit('DATA not found')
DATA = json.loads(m.group(1))

# ---------- 收集真实来源 ----------
# Excel：每个品类 -> {asin: 英文标题}, {brand: 品牌链接}
catfile = {
    'depilatory':'脱毛膏','porestrip':'鼻贴','bodylotion':'身体乳','waxstrip':'脱毛贴',
    'serum':'面部精华液当前','cleanser':'洁面乳','toner':'爽肤水','lipmask':'唇膜',
}
src_titles = {}   # cat -> {asin: title}
src_brandurl = {} # cat -> {brand_lower: url}
for cat, name in catfile.items():
    src_titles[cat] = {}
    src_brandurl[cat] = {}
    # 当前综合数据为主，历史数据补充（部分商品的英文原版标题只保留在历史导出）
    for folder in ('当前综合数据', '历史数据'):
        fp = os.path.join(ROOT, folder, name + '-卖家精灵.xlsx')
        if not os.path.exists(fp):
            continue
        rows = read(fp)[0][1]
        if not rows:
            continue
        hdr = rows[0]
        def find(*names):
            for nm in names:
                if nm in hdr: return hdr.index(nm)
            return -1
        iA, iT, iB, iBL = find('ASIN'), find('商品标题','标题'), find('品牌'), find('品牌链接')
        if iA < 0 or iT < 0:
            continue
        for r in rows[1:]:
            if len(r) <= iA:
                continue
            asin = str(r[iA]).strip()
            if not re.match(r'^[A-Z0-9]{10}$', asin):
                continue
            t = str(r[iT]) if len(r) > iT else ''
            if t and not CN.search(t) and len(t) > 20:
                src_titles[cat].setdefault(asin, t)
            if iBL >= 0 and len(r) > iBL and r[iBL]:
                brand = str(r[iB]) if iB >= 0 and len(r) > iB else ''
                if brand:
                    src_brandurl[cat].setdefault(brand.strip().lower(), str(r[iBL]).strip())

# 八爪鱼：补采标题 + 历史采集 Brand_URL
fix_bz = json.load(open(os.path.join(BASE, 'title_fix_bazhuayu.json'), encoding='utf-8'))
bz_titles = {a: v['title'] for a, v in fix_bz.items()}
try:
    bz_all = json.load(open(os.path.join(BASE, 'bazhuayu_titles_brandurls.json'), encoding='utf-8'))
except Exception:
    bz_all = {'titles': {}, 'brandurls': {}}
bz_brandurls = {}
for v in bz_all.get('brandurls', {}).values():
    b = (v.get('brand') or '').strip().lower()
    u = v.get('brand_url') or ''
    if b and u:
        bz_brandurls.setdefault(b, u)
# 补采批次里的品牌链接（按品牌名）
for v in fix_bz.values():
    if v.get('brand_url'):
        # 品牌名从 URL 取不到，下面用商品所在 brand 匹配
        pass

# ---------- 1) 标题改英文原版 ----------
stat_title = {'excel':0, 'bz':0, 'already':0, 'unresolved':[]}
for cat, o in DATA.items():
    for x in o.get('items', []):
        t = x.get('title', '')
        if not CN.search(t):
            stat_title['already'] += 1
            continue
        a = x['asin']
        new = None
        if a in bz_titles:
            new = bz_titles[a]; stat_title['bz'] += 1
        elif a in src_titles.get(cat, {}):
            new = src_titles[cat][a]; stat_title['excel'] += 1
        if new:
            x['title'] = new
        else:
            stat_title['unresolved'].append((cat, a, x.get('brand','')))

# ---------- 2) 品牌份额加真实链接（优先店铺链接，兜底代表性商品链接） ----------
# 每个品类：品牌名(lower) -> 该品牌销量最高的真实商品 dp 链接
brand_product = {}
for cat, o in DATA.items():
    bp = {}
    for x in o.get('items', []):
        nm = (x.get('brand') or '').strip().lower()
        if not nm or not x.get('url'):
            continue
        if nm not in bp or (x.get('sales') or 0) > bp[nm][0]:
            bp[nm] = ((x.get('sales') or 0), x['url'])
    brand_product[cat] = {k: v[1] for k, v in bp.items()}

stat_brand = {'excel':0, 'bz':0, 'product':0, 'none':0, 'none_list':[]}
for cat, o in DATA.items():
    for bd in o.get('brands', []):
        nm = bd.get('name', '')
        key = nm.strip().lower()
        link = ''
        ltype = ''
        if key in src_brandurl.get(cat, {}):
            link = src_brandurl[cat][key]; ltype='店铺'; stat_brand['excel'] += 1
        elif key in bz_brandurls:
            link = bz_brandurls[key]; ltype='店铺'; stat_brand['bz'] += 1
        elif key in brand_product.get(cat, {}):
            link = brand_product[cat][key]; ltype='代表商品'; stat_brand['product'] += 1
        else:
            stat_brand['none'] += 1
            stat_brand['none_list'].append((cat, nm))
        bd['link'] = link
        bd['linkType'] = ltype

# ---------- 3) 关键词 TOP20（按 search 降序裁剪） ----------
stat_kw = {}
for cat, o in DATA.items():
    ws = o.get('words', [])
    ws_sorted = sorted(ws, key=lambda w: -(w.get('search') or 0))
    kept = ws_sorted[:20]
    stat_kw[cat] = {'before': len(ws), 'after': len(kept)}
    o['words'] = kept

# ---------- 写回 DATA ----------
new_data_js = json.dumps(DATA, ensure_ascii=False, separators=(',', ':'))
s = s[:m.start(1)] + new_data_js + s[m.end(1):]

# ---------- 渲染：品牌名加可点店铺链接 ----------
old_brand = """const mk=(arr,nf)=>{const mx=Math.max(...arr.map(x=>x.share||0),0.0001);return arr.length?arr.map(x=>'<div class="brandrow"><div><b>'+x.name+'</b> <span style="color:var(--dim)">'+(x.sales?'月销 '+fmt(x.sales):'')+'</span></div><div>'+pct(x.share)+'</div><div class="bar"><i style="width:'+((x.share||0)/mx*100)+'%"></i></div></div>').join(''):'<div class="empty">无数据</div>';};"""
new_brand = """const mk=(arr,nf)=>{const mx=Math.max(...arr.map(x=>x.share||0),0.0001);return arr.length?arr.map(x=>'<div class="brandrow"><div>'+(x.link?'<a href="'+x.link+'" target="_blank" rel="noopener" title="打开 Amazon '+(x.linkType||'链接')+'">'+x.name+' ↗</a>':'<b>'+x.name+'</b>')+' <span style="color:var(--dim)">'+(x.sales?'月销 '+fmt(x.sales):'')+(x.linkType?' · '+(x.linkType==='店铺'?'店铺':'代表品'):'')+'</span></div><div>'+pct(x.share)+'</div><div class="bar"><i style="width:'+((x.share||0)/mx*100)+'%"></i></div></div>').join(''):'<div class="empty">无数据</div>';};"""
if s.count(old_brand) != 1:
    raise SystemExit('brand render rep failed count=%d' % s.count(old_brand))
s = s.replace(old_brand, new_brand)

# ---------- 渲染：关键词面板标注 TOP20 ----------
old_kw_head = """  const ws=DATA[state.cat].words;
  document.getElementById('keywords').innerHTML=ws.length?"""
new_kw_head = """  const ws=DATA[state.cat].words;
  document.getElementById('keywords').innerHTML='<div style="font-size:11px;color:var(--dim);margin-bottom:6px">按卖家精灵搜索量取 TOP '+ws.length+'（已按搜索量降序）</div>'+(ws.length?"""
if s.count(old_kw_head) != 1:
    raise SystemExit('kw head rep failed count=%d' % s.count(old_kw_head))
s = s.replace(old_kw_head, new_kw_head)
# 收尾补一个右括号：原句 ...:'<div class="empty">无关键词数据</div>';
old_kw_tail = """(w.ac?' · AC词':'')+' · 来源 '+w.src+'</div></div>').join(''):'<div class="empty">无关键词数据</div>';"""
new_kw_tail = """(w.ac?' · AC词':'')+' · 来源 '+w.src+'</div></div>').join(''):'<div class="empty">无关键词数据</div>');"""
if s.count(old_kw_tail) != 1:
    raise SystemExit('kw tail rep failed count=%d' % s.count(old_kw_tail))
s = s.replace(old_kw_tail, new_kw_tail)

io.open(HTML, 'w', encoding='utf-8').write(s)

print('标题修复:', 'Excel', stat_title['excel'], '八爪鱼', stat_title['bz'], '原本英文', stat_title['already'], '未解决', len(stat_title['unresolved']))
for u in stat_title['unresolved']:
    print('   未解决:', u)
print('品牌链接:', '店铺-Excel', stat_brand['excel'], '店铺-八爪鱼', stat_brand['bz'], '代表性商品兜底', stat_brand['product'], '无链接', stat_brand['none'])
for u in stat_brand['none_list']:
    print('   无链接:', u)
print('关键词 TOP20:', stat_kw)
print('patched', HTML)
