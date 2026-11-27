# -*- coding: utf-8 -*-
import sys, os, re, json
sys.path.insert(0,os.path.dirname(__file__))
from xlsx_read import read
base=r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
# 1) 历史数据精华液表字段
for rel in ['历史数据/面部精华液-卖家精灵.xlsx','当前综合数据/面部精华液当前-卖家精灵.xlsx']:
    fp=os.path.join(base,rel)
    print('===',rel, os.path.exists(fp))
    if os.path.exists(fp):
        rows=read(fp)[0][1]
        print('  hdr',rows[0][:20] if rows else 'EMPTY')
# 2) 八爪鱼 brandurl 覆盖 9 个缺失品牌
bj=json.load(open(os.path.join(os.path.dirname(__file__),'bazhuayu_titles_brandurls.json'),encoding='utf-8'))
bu=bj['brandurls']
brands=set()
for v in bu.values(): brands.add(v.get('brand',''))
print('\n八爪鱼 brandurls 品牌集合:', sorted(brands))
target=['medicube','The Ordinary','SKIN1004','Arencia','Good Molecules','EQQUALBERRY','MEDITHERAPY','ANUA','COSRX']
for t in target:
    hit=[ (a,v['brand_url'][:80]) for a,v in bu.items() if t.lower() in v.get('brand','').lower()]
    print(' ',t,'->', 'YES' if hit else 'NO', hit[:1])
