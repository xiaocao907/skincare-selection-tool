# -*- coding: utf-8 -*-
"""V9: 把新采集的 6 类差评痛点并入 V8，更新证据覆盖说明。"""
import os, re, json
BASE = r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'

pain_new = json.load(open(os.path.join(BASE,'data','pain_new.json'),encoding='utf-8'))
p = os.path.join(BASE,'overseas-selection-v8.html')
html = open(p,encoding='utf-8').read()

m = re.search(r'const DATA = (\{.*?\});\s*const ORDER', html, re.S)
assert m, 'DATA not found'
DATA = json.loads(m.group(1))

# 注入 6 类新痛点
for cat, pd in pain_new.items():
    assert cat in DATA, cat
    DATA[cat]['pain'] = pd

# 更新 judge 文案：把"未采集差评原文"替换为真实采集结论
for cat, pd in pain_new.items():
    j = DATA[cat]['judge']
    th = sorted(pd['themeCounts'].items(), key=lambda kv:-kv[1])
    top = th[0][0] if th else '—'
    n = pd['negativeCount']
    txt = j['text']
    if '未采集差评原文' in txt:
        txt = txt.replace('该品类未采集差评原文。',
            '已采集 %d 条 Amazon 真实评论原文，筛出 %d 条 1–3 星差评（多标签主题），以「%s」为主。' % (pd['totalReviews'], n, top))
    elif txt.endswith('。'):
        txt += ' 另采集 %d 条评论、筛出 %d 条差评，以「%s」为主。' % (pd['totalReviews'], n, top)
    j['text'] = txt

new_data_js = 'const DATA = ' + json.dumps(DATA, ensure_ascii=False, separators=(',',':')) + ';\nconst ORDER'
html = html[:m.start()] + new_data_js + html[m.end():]

# 文案替换
html = html.replace('<title>跨境护肤品选品决策看板 V8</title>','<title>跨境护肤品选品决策看板 V9</title>',1)
html = html.replace('V8 严格核验+精华扩充版','V9 全品类差评版',1)
html = html.replace(
 '<b>评分/评论数仅脱毛膏类目有值，其余类目为空；差评痛点仅覆盖脱毛膏、身体乳</b>',
 '<b>评分/评论数仅脱毛膏类目有值，其余类目为空；差评痛点已覆盖 8 类（脱毛膏、身体乳为早期采集，其余 6 类为本次新增）</b>',1)
html = html.replace('差评痛点仅覆盖脱毛膏、身体乳','差评痛点已覆盖全部 8 类',1)
html = html.replace('<b>V8 扩充：</b>','<b>V9 新增：</b>6 类差评原文（鼻贴、脱毛贴、精华液、洁面乳、爽肤水、唇膜）已采集并接入；',1)
html = html.replace('<b>差评：</b>主题计数为多标签次数',
 '<b>差评：</b>全部 8 类均有真实评论原文；主题计数为多标签次数',1)
html = html.replace('睡眠面膜、颈部护理、欧洲/东南亚、1688 询盘数据均未纳入',
 '睡眠面膜、颈部护理为旧类目已移出；欧洲/东南亚、1688 询盘数据未纳入',1)

out = os.path.join(BASE,'overseas-selection-v9.html')
open(out,'w',encoding='utf-8').write(html)
print('V9 written', len(html.encode('utf-8')))
for cat in pain_new:
    print(cat,'pain neg',pain_new[cat]['negativeCount'],'of',pain_new[cat]['totalReviews'])
