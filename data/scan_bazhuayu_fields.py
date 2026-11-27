# -*- coding: utf-8 -*-
import os, json, glob, re
res=r'C:/Users/cg003/.workbuddy/projects/c-Users-cg003-WorkBuddy-2026-11-23-13-36-46/959cbb4b-60df-4be1-9369-6e9926e85679/tool-results'
files=glob.glob(os.path.join(res,'mcp-bazhuayu-export_data-*.txt'))
title_rows={}; brandurl_rows={}
for fp in files:
    try:
        o=json.load(open(fp,encoding='utf-8'))
    except Exception:
        continue
    data=o.get('data') if isinstance(o,dict) else o
    if not isinstance(data,list): continue
    for r in data:
        if not isinstance(r,dict): continue
        asin=str(r.get('Input','') or r.get('ASIN','') or '')
        asin=asin.replace('-US','').strip()
        if not re.match(r'^[A-Z0-9]{10}$',asin): continue
        if r.get('Title'): title_rows[asin]={'title':r['Title'],'brand':r.get('Brand',''),'url':r.get('Product_URL','')}
        if r.get('Brand_URL'): brandurl_rows[asin]={'brand':r.get('Brand',''),'brand_url':r['Brand_URL']}
print('含英文Title的ASIN数:',len(title_rows))
print('含Brand_URL的ASIN数:',len(brandurl_rows))
targets=['B0009EILKS','B0C1TZ73G3','B0BBSPCH3J','B0F3ZDDR42','B084T7622L','B08KT2Z93D','B003QXZWYW','B07BRDVQ4B','B00DG8EZKO','B00DG8F04Y']
print('\n=== 10条中文标题在八爪鱼采集中的覆盖 ===')
for a in targets:
    t=title_rows.get(a)
    print(a, 'YES '+t['title'][:120] if t else 'NO')
json.dump({'titles':title_rows,'brandurls':brandurl_rows},open(r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46/data/bazhuayu_titles_brandurls.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('\nsaved bazhuayu_titles_brandurls.json')
