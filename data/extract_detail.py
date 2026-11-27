# -*- coding: utf-8 -*-
"""从会话 jsonl 提取商品详情采集结果(detail-serum-all + test)，存为 detail_serum.json"""
import json, os, re
BASE = r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
TRANS = r'C:/Users/cg003/.workbuddy/projects/c-Users-cg003-WorkBuddy-2026-11-23-13-36-46/959cbb4b-60df-4be1-9369-6e9926e85679.jsonl'
TASKS = {
 '84a62b31-a469-40b3-8828-f6fcacc149f9',  # detail-serum-all
 '4e1cd76d-2976-4185-a8c2-c7093336a978',  # test
}
text = open(TRANS, encoding='utf-8').read()

def blocks_near(tid):
    out=[]
    for m in re.finditer(re.escape(tid), text):
        pos=m.start(); s=text.rfind('{',0,pos)
        if s<0: continue
        depth=0; end=-1; instr=False; esc=False
        for i in range(s, min(s+3_000_000,len(text))):
            c=text[i]
            if instr:
                if esc: esc=False
                elif c=='\\': esc=True
                elif c=='"': instr=False
                continue
            if c=='"': instr=True
            elif c=='{': depth+=1
            elif c=='}':
                depth-=1
                if depth==0: end=i+1; break
        if end<0: continue
        try: obj=json.loads(text[s:end])
        except Exception: continue
        if isinstance(obj,dict) and obj.get('taskId')==tid and isinstance(obj.get('data'),list):
            out.extend(obj['data'])
    return out

rows={}
for tid in TASKS:
    for r in blocks_near(tid):
        a=str(r.get('ASIN') or '').strip()
        if a: rows[a]=r

out=os.path.join(BASE,'data','detail_serum.json')
json.dump(list(rows.values()),open(out,'w',encoding='utf-8'),ensure_ascii=False)
print('detail serum ASINs',len(rows))
for a,r in list(rows.items())[:5]:
    print(a,'price',r.get('Price'),'rating',r.get('Rating'),'reviews',r.get('Review_Count'),'bsr',str(r.get('Best_Sellers_Rank'))[:50])
