# -*- coding: utf-8 -*-
"""从会话 jsonl 提取所有 export_data 结果，按 taskId 合并多页并按 Review_URL 去重，保存为 reviews_raw_<cat>.json"""
import json, os, re

BASE = r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
TRANS = r'C:/Users/cg003/.workbuddy/projects/c-Users-cg003-WorkBuddy-2026-11-23-13-36-46/959cbb4b-60df-4be1-9369-6e9926e85679.jsonl'
OUT = os.path.join(BASE,'data','reviews_raw')
os.makedirs(OUT, exist_ok=True)

TASKS = {
 '35a06e55-d3e1-4ee5-9cc5-e9778b15666b':'toner',
 '4bc5cea3-4131-42f2-8253-d95c9e85bf70':'serum',
 'b73ad784-c072-41a8-8b67-47070bf6861c':'waxstrip',
 'bb79e9d1-2df1-468b-a8ed-78c0710831e6':'cleanser',
 '2a0a470e-84d0-4013-a081-54c4202e3d22':'cleanser',
 '900db890-a7e1-47df-b7f4-889b23da086c':'lipmask',
 'b5c52bab-154f-4b16-bfa8-f6d42afc8a18':'porestrip',
 '2b95ba2e-ea9b-4462-920e-40f77609e9ec':'porestrip',
}

text = open(TRANS,encoding='utf-8').read()

def json_blocks_near(tid):
    out=[]
    for m in re.finditer(re.escape(tid), text):
        pos=m.start()
        s=text.rfind('{',0,pos)
        if s<0: continue
        depth=0; end=-1; in_str=False; esc=False
        for i in range(s, min(s+2_000_000,len(text))):
            c=text[i]
            if in_str:
                if esc: esc=False
                elif c=='\\': esc=True
                elif c=='"': in_str=False
                continue
            if c=='"': in_str=True
            elif c=='{': depth+=1
            elif c=='}':
                depth-=1
                if depth==0: end=i+1; break
        if end<0: continue
        try: obj=json.loads(text[s:end])
        except Exception: continue
        if isinstance(obj,dict) and obj.get('taskId')==tid and isinstance(obj.get('data'),list):
            out.append(obj['data'])
    return out

# 按品类合并（porestrip 有多个任务，全部合并）
bycat={}
for tid,cat in TASKS.items():
    for rows in json_blocks_near(tid):
        if cat not in bycat: bycat[cat]={}
        for r in rows:
            key=r.get('Review_URL') or (str(r.get('ASIN'))+str(r.get('Date'))+str(r.get('Review_content'))[:40])
            bycat[cat][key]=r

for cat, mp in bycat.items():
    rows=list(mp.values())
    out=os.path.join(OUT,'reviews_raw_%s.json'%cat)
    json.dump(rows,open(out,'w',encoding='utf-8'),ensure_ascii=False)
    print(cat,len(rows))

# 也扫描 tool-results 目录里的大结果文件（补充）
TR = r'C:/Users/cg003/.workbuddy/projects/c-Users-cg003-WorkBuddy-2026-11-23-13-36-46/959cbb4b-60df-4be1-9369-6e9926e85679/tool-results'
import glob
for fp in glob.glob(os.path.join(TR,'mcp-bazhuayu-export_data-*.txt')):
    try: obj=json.loads(open(fp,encoding='utf-8').read().strip())
    except Exception: continue
    tid=obj.get('taskId'); cat=TASKS.get(tid); rows=obj.get('data')
    if not cat or not isinstance(rows,list): continue
    for r in rows:
        key=r.get('Review_URL') or (str(r.get('ASIN'))+str(r.get('Date'))+str(r.get('Review_content'))[:40])
        bycat.setdefault(cat,{})[key]=r

for cat, mp in bycat.items():
    rows=list(mp.values())
    out=os.path.join(OUT,'reviews_raw_%s.json'%cat)
    json.dump(rows,open(out,'w',encoding='utf-8'),ensure_ascii=False)
    print('final',cat,len(rows))
print('DONE',sorted(bycat))
