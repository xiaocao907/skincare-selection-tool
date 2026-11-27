# -*- coding: utf-8 -*-
"""V14: 在 V13 基础上合并评分扩样与差评扩样，并同步更新全部口径文案。"""
import io, json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
SRC = os.path.join(ROOT, 'overseas-selection-v13.html')
OUT = os.path.join(ROOT, 'overseas-selection-v14.html')

s = io.open(SRC, encoding='utf-8').read()
m = re.search(r'const DATA = (\{.*?\});\nconst ORDER = ', s, re.S)
if not m:
    raise SystemExit('DATA block not found')
DATA = json.loads(m.group(1))

# ---------- 1. 合并评分扩样 ----------
for cat, obj in DATA.items():
    items = obj['items']
    fp = os.path.join(BASE, 'score_expand_%s.json' % cat)
    if not os.path.exists(fp):
        continue
    scores = json.load(open(fp, encoding='utf-8'))
    hit = 0
    for x in items:
        v = scores.get(x.get('asin'))
        if not v:
            continue
        x['stars'] = v.get('stars')
        x['reviews'] = v.get('reviews')
        x['buy'] = v.get('buy')
        hit += 1
    print('score', cat, 'file', len(scores), 'matched', hit)

# ---------- 2. 合并差评扩样 ----------
pain_all = json.load(open(os.path.join(BASE, 'pain_expand.json'), encoding='utf-8'))
for cat, items in DATA.items():
    p = pain_all.get(cat)
    if not p:
        continue
    p = dict(p)
    p.setdefault('coveredAsins', len({r['asin'] for r in p.get('allNegative', []) if r.get('asin')}))
    DATA[cat]['pain'] = p

# ---------- 3. 重写 judge 中的差评主题句 ----------
def pain_sentence(cat, p):
    total = p.get('negativeCount', 0)
    cover = p.get('coveredAsins', 0)
    counts = p.get('themeCounts', {})
    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    parts = []
    for th, n in top:
        if th == '其他':
            parts.append('「其他」%d 条（规则未归类）' % n)
        else:
            parts.append('「%s」%d 条' % (th, n))
    small = '，样本偏小' if total < 20 else ''
    return '差评主题（多标签计数，%d 条负评、覆盖 %d 个 ASIN%s）以%s为主。' % (
        total, cover, small, '、'.join(parts))

for cat, o in DATA.items():
    text = o.get('judge', {}).get('text', '')
    p = o.get('pain')
    if not text or not p:
        continue
    new_sentence = pain_sentence(cat, p)
    text2, n = re.subn(r'差评主题（[^）]*）[^。]*。', new_sentence, text, count=1)
    if n != 1:
        print('WARN judge replacement failed', cat)
    else:
        o['judge']['text'] = text2

# ---------- 4. 生成新版 DATA 常量 ----------
data_js = 'const DATA = ' + json.dumps(DATA, ensure_ascii=False, separators=(',', ':')) + ';\nconst ORDER = '
s = s[:m.start()] + data_js + s[m.end():]

# ---------- 5. 版本号与说明 ----------
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit('REP FAILED count=%d for %r' % (n, old[:140]))
    s = s.replace(old, new, 1)

rep('<title>跨境护肤品选品决策看板 V13</title>', '<title>跨境护肤品选品决策看板 V14</title>')
rep('<span class="badge b-purple">V13 手填毛利率版</span>',
    '<span class="badge b-purple">V14 评分差评扩样版</span>')
rep('<b style="color:#dcc9ff">V13 调整：</b>利润相关仅保留<b>你手动填写的供货毛利率</b>，系统不做任何推算；未填显示 —。',
    '<b style="color:#dcc9ff">V13/V14 调整：</b>利润相关仅保留<b>你手动填写的供货毛利率</b>，系统不做任何推算；未填显示 —。V14 完成评分与差评扩样。')

# 评分覆盖文案
order_note = ['depilatory', 'toner', 'bodylotion', 'serum', 'porestrip', 'cleanser', 'lipmask', 'waxstrip']
cov = {}
for cat in order_note:
    total = len(DATA[cat]['items'])
    filled = sum(1 for x in DATA[cat]['items'] if x.get('stars'))
    cov[cat] = '%s %d/%d' % (DATA[cat]['label'], filled, total)
old_cov = '评分为 Amazon 页面真实抓取值，但覆盖不全（脱毛膏 15/15、爽肤水 9/15、身体乳 7/15、精华液 14/58、鼻贴 4/15、洁面乳 2/15、唇膜 2/12、脱毛贴 0/15；未显示即未采到）；差评痛点已覆盖 8 类（脱毛膏、身体乳为早期采集，其余 6 类为本次新增）'
new_cov = '评分为 Amazon 页面真实抓取值（%s；未显示即未采到）；差评痛点已覆盖 8 类，V14 对评分与评论 ASIN 做了扩样' % '、'.join(cov.values())
rep(old_cov, new_cov)

rep('Amazon 商品链接、脱毛膏类目页面评分/评论数、脱毛膏与身体乳的真实评论原文。',
    'Amazon 商品链接、各类目页面评分/评论数、8 类真实评论原文。')
rep('<b>差评补充：</b>6 类差评原文（鼻贴、脱毛贴、精华液、洁面乳、爽肤水、唇膜）已采集并接入；',
    '<b>差评补充：</b>8 类差评原文均已采集并扩样接入；')

# 差评面板显示覆盖 ASIN 数
rep("' 条 1–3 星差评，剔除 '+p.dropped.length+' 条噪声；主题为多标签计数，同一评论可重复计入",
    "' 条 1–3 星差评，覆盖 '+p.coveredAsins+' 个 ASIN，剔除 '+p.dropped.length+' 条噪声；主题为多标签计数，同一评论可重复计入；「其他」为规则无法明确归类者（含西语），点开原文判断")

io.open(OUT, 'w', encoding='utf-8').write(s)
print('written', OUT)
for cat in order_note:
    p = DATA[cat]['pain']
    print(cat, 'score', cov[cat], 'neg', p['negativeCount'], 'asins', p['coveredAsins'], 'raw', p['totalReviews'])
