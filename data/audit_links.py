# -*- coding: utf-8 -*-
"""交付文件证据一致性审计：链接、ASIN、examples 与 allNegative 对应。"""
import re, json
from pathlib import Path

h = Path('overseas-selection-v15.html').read_text(encoding='utf-8')
m = re.search(r'const DATA = (\{.*?\});\nconst ORDER = ', h, re.S)
D = json.loads(m.group(1))
ASIN = re.compile(r'^[A-Z0-9]{10}$')
DP = re.compile(r'^https://www\.amazon\.com/dp/')

bad_url = no_url = bad_asin = neg_no_url = neg_bad_asin = 0
examples_mismatch = 0
for cat, o in D.items():
    for x in o['items']:
        u = x.get('url') or ''
        if not u:
            no_url += 1
        elif not DP.match(u):
            bad_url += 1
        if not ASIN.match(x.get('asin') or ''):
            bad_asin += 1
    p = o['pain']
    negs = p.get('allNegative', [])
    for n in negs:
        if not n.get('url'):
            neg_no_url += 1
        if not ASIN.match(n.get('asin') or ''):
            neg_bad_asin += 1
    for th, exs in (p.get('examples') or {}).items():
        for e in exs:
            if not any(n.get('url') == e.get('url') and n.get('content') == e.get('text') for n in negs):
                examples_mismatch += 1
                print('  MISMATCH', cat, th, e.get('url'))

print('商品无链接', no_url, '非标准dp链接', bad_url, 'ASIN格式异常', bad_asin)
print('差评无链接', neg_no_url, 'ASIN格式异常', neg_bad_asin)
print('examples与allNegative不一致', examples_mismatch)
