# -*- coding: utf-8 -*-
"""V10: 增长率口径已确认(90=90%,43.88=43.88%)→去待核并恢复排序；
用评论原始数据里的 Amazon 页面评分/评分数补齐 6 类评分字段。"""
import os, re, json, glob
BASE = r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'

p = os.path.join(BASE, 'overseas-selection-v9.html')
html = open(p, encoding='utf-8').read()
m = re.search(r'const DATA = (\{.*?\});\s*const ORDER', html, re.S)
assert m, 'DATA not found'
DATA = json.loads(m.group(1))

# ---------- 1. 增长率：口径已确认，去掉待核标记 ----------
grow_cells = 0
for cat, obj in DATA.items():
    for x in obj['items']:
        if x.get('growFlag'):
            x['growFlag'] = None       # 客服已确认百分比点口径，归一化正确
            grow_cells += 1

# ---------- 2. 用评论原始数据的页面评分/评分数补齐 stars/reviews ----------
# 各品类对应的评论原始文件
MAP = {
    'porestrip':'reviews_raw_porestrip.json', 'waxstrip':'reviews_raw_waxstrip.json',
    'serum':'reviews_raw_serum.json', 'cleanser':'reviews_raw_cleanser.json',
    'toner':'reviews_raw_toner.json', 'lipmask':'reviews_raw_lipmask.json',
}
RAW = os.path.join(BASE, 'data', 'reviews_raw')
def parse_stars(s):
    mm = re.search(r'([\d.]+)\s*out of 5', str(s or ''))
    if mm: return float(mm.group(1))
    try: return float(str(s).strip()) if s else None
    except: return None
def parse_cnt(s):
    t = re.sub(r'[^0-9]', '', str(s or ''))
    return int(t) if t else None

page_evidence = {}
for cat, fn in MAP.items():
    fp = os.path.join(RAW, fn)
    if not os.path.exists(fp): continue
    rows = json.load(open(fp, encoding='utf-8'))
    page = {}
    for r in rows:
        a = str(r.get('ASIN') or '').strip()
        if not a or a in page: continue
        st = parse_stars(r.get('Product_stars'))
        rc = parse_cnt(r.get('Rating_count'))
        if st or rc:
            page[a] = {'stars': st, 'reviews': rc,
                       'brand': r.get('Brand') or '', 'pname': r.get('Product_name') or ''}
    page_evidence[cat] = page
    filled = 0
    for x in DATA[cat]['items']:
        pv = page.get(x['asin'])
        if pv:
            if pv['stars'] and x.get('stars') in (None, ''):
                x['stars'] = pv['stars']; filled += 1
            if pv['reviews'] and x.get('reviews') in (None, '', 0, '0'):
                x['reviews'] = str(pv['reviews'])
    print(cat, 'page evidence ASINs', len(page), 'filled stars', filled)

# ---------- 3. 注入 DATA ----------
new_data_js = 'const DATA = ' + json.dumps(DATA, ensure_ascii=False, separators=(',',':')) + ';\nconst ORDER'
html = html[:m.start()] + new_data_js + html[m.end():]

# ---------- 4. 恢复增长率排序 ----------
html = html.replace(
    '    <option value="rev">按月销额排序</option>\n    <option value="margin">按毛利率排序</option>',
    '    <option value="grow">按增长率排序</option>\n    <option value="rev">按月销额排序</option>\n    <option value="margin">按毛利率排序</option>', 1)
html = html.replace(
    '<th>增长 <span class="pmeta" style="color:var(--dim)">不排序</span></th>',
    '<th data-k="grow">增长</th>', 1)

# ---------- 5. 文案：去掉待核，改口径已确认 ----------
html = html.replace('增长率原值含异常百分比点，已归一化并标记“待核”，不参与排序。',
                    '增长率原值 &gt;5 的已按百分比点归一化（卖家精灵已确认 90 表示 90%、43.88 表示 43.88%），可参与排序。', 1)
html = html.replace('增长率原值 &gt;5 的按百分比点归一化并标“待核”，不参与排序。',
                    '增长率原值 &gt;5 的按百分比点归一化（口径已确认），可参与排序。', 1)
html = html.replace('    [flags,\'增长率待核行\']\n', '', 1)
html = html.replace('  const flags=ORDER.reduce((s,k)=>s+DATA[k].items.filter(x=>x.growFlag).length,0);\n','',1)
html = html.replace('+(x.growFlag?\'<div class="pmeta" style="color:var(--amber)">待核</div>\':\'\')','',1)
html = html.replace('标记“待核”，不参与排序','（口径已确认），可参与排序')
html = html.replace('标记待核，不参与排序','（口径已确认），可参与排序')

# ---------- 6. 证据说明：评分覆盖更新 ----------
html = html.replace('<b>评分/评论数仅脱毛膏类目有值，其余类目为空；差评痛点已覆盖 8 类',
    '<b>评分/评论数为 Amazon 页面真实抓取值（脱毛膏来自早期采集，其余 6 类来自本次评论采集，精华液部分匹配）；差评痛点已覆盖 8 类',1)

html = html.replace('<title>跨境护肤品选品决策看板 V9</title>','<title>跨境护肤品选品决策看板 V10</title>',1)
html = html.replace('V9 全品类差评版','V10 增长率确认+评分补齐版',1)

out = os.path.join(BASE, 'overseas-selection-v10.html')
open(out,'w',encoding='utf-8').write(html)
print('V10 written', len(html.encode('utf-8')), 'grow cells cleared', grow_cells)
