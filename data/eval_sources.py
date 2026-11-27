# -*- coding: utf-8 -*-
import sys, os, re, json, glob
sys.path.insert(0,os.path.dirname(__file__))
from xlsx_read import read
base=r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
cn=re.compile(r'[\u4e00-\u9fa5]')
# 品类 -> Excel 文件（当前综合数据优先）
catfile={
 'depilatory':'脱毛膏','porestrip':'鼻贴','bodylotion':'身体乳','waxstrip':'脱毛贴',
 'serum':'面部精华液当前','cleanser':'洁面乳','toner':'爽肤水','lipmask':'唇膜',
}
out={}
for cat,name in catfile.items():
    fp=os.path.join(base,'当前综合数据',name+'-卖家精灵.xlsx')
    if not os.path.exists(fp):
        print('MISSING',fp); continue
    sheets=read(fp)
    rows=sheets[0][1]
    hdr=rows[0]
    def find(*names):
        for nm in names:
            if nm in hdr: return hdr.index(nm)
        return -1
    iA=find('ASIN'); iT=find('商品标题','标题'); iB=find('品牌')
    iBL=find('品牌链接')
    if iA<0 or iT<0:
        print('  skip',cat,'hdr',hdr[:12]); out[cat]={'titles':{},'brandlinks':{}}; continue
    titles={}; brandlinks={}
    for r in rows[1:]:
        if len(r)<=iA: continue
        asin=str(r[iA]).strip()
        if not re.match(r'^[A-Z0-9]{10}$',asin): continue
        t=str(r[iT]) if len(r)>iT else ''
        brand=str(r[iB]) if len(r)>iB else ''
        if t and not cn.search(t) and len(t)>20:
            titles.setdefault(asin,t)
        if iBL is not None and len(r)>iBL and r[iBL]:
            brandlinks.setdefault(brand,str(r[iBL]))
    out[cat]={'titles':titles,'brandlinks':brandlinks}
    print(f'[{cat}] 英文标题ASIN {len(titles)}, 品牌链接品牌 {len(brandlinks)}')

# 对照 V15 DATA：中文标题能否被英文覆盖 + 品牌链接覆盖
h=open(os.path.join(base,'overseas-selection-v16.html'),encoding='utf-8').read()
a=h.index('const DATA = '); b=h.index('\nconst ORDER = ',a)
ctx={}; import subprocess
# 用 node 导出 DATA 到 json
jf=os.path.join(os.path.dirname(__file__),'dump_data.js')
raw=subprocess.check_output(['node',jf,os.path.join(base,'overseas-selection-v16.html')]).decode('utf-8')
D=json.loads(raw)

print('\n=== 中文标题覆盖评估 ===')
cnfix=0; cnmiss=[]
for cat,o in D.items():
    src=out.get(cat,{}).get('titles',{})
    for x in o['items']:
        if cn.search(x.get('title','')):
            if x['asin'] in src: cnfix+=1
            else: cnmiss.append((cat,x['asin'],x.get('brand','')))
print('可自动修复(Excel有英文原版):',cnfix)
print('需补采:',len(cnmiss))
for m in cnmiss: print('  ',m)

print('\n=== 品牌链接覆盖评估 ===')
tot=0; hit=0; miss=[]
for cat,o in D.items():
    src=out.get(cat,{}).get('brandlinks',{})
    for bd in o.get('brands',[]):
        tot+=1
        nm=bd['name']
        if nm in src: hit+=1
        else: miss.append((cat,nm))
print('品牌总数',tot,'Excel有品牌链接',hit,'缺',len(miss))
# 打印部分缺失
for m in miss[:40]: print('  ',m)
json.dump(out,open(os.path.join(os.path.dirname(__file__),'source_titles_brandlinks.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('\nsaved source_titles_brandlinks.json')
