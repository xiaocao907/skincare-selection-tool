# -*- coding: utf-8 -*-
import sys, os, re, glob
sys.path.insert(0,os.path.dirname(__file__))
from xlsx_read import read
base=r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
cn=re.compile(r'[\u4e00-\u9fa5]')
targets={
 'B0009EILKS':'鼻贴','B0C1TZ73G3':'鼻贴','B0BBSPCH3J':'鼻贴','B0F3ZDDR42':'鼻贴','B084T7622L':'鼻贴',
 'B08KT2Z93D':'身体乳','B003QXZWYW':'身体乳','B07BRDVQ4B':'身体乳','B00DG8EZKO':'身体乳','B00DG8F04Y':'身体乳',
}
# 扫描所有商品 Excel（当前+历史），收集每个 ASIN 的所有标题
found={a:[] for a in targets}
for rel in glob.glob('当前综合数据/*卖家精灵*.xlsx')+glob.glob('历史数据/*卖家精灵*.xlsx'):
    try:
        sheets=read(os.path.join(base,rel))
    except Exception as e:
        print('ERR',rel,e); continue
    if not sheets: continue
    rows=sheets[0][1]
    if not rows: continue
    hdr=rows[0]
    try:
        iA=hdr.index('ASIN'); iT=hdr.index('商品标题'); iBL=hdr.index('品牌链接') if '品牌链接' in hdr else None
    except ValueError:
        continue
    for r in rows[1:]:
        if len(r)>iA and r[iA] in targets:
            t=str(r[iT]) if len(r)>iT else ''
            bl=str(r[iBL]) if (iBL is not None and len(r)>iBL) else ''
            found[r[iA]].append((os.path.dirname(rel),t,bl))
print('=== 10 条中文标题 ASIN 的英文原版可得性 ===')
for a,cat in targets.items():
    hits=found.get(a,[])
    eng=[h for h in hits if not cn.search(h[1]) and len(h[1])>20]
    print('\n',a,cat,'总行',len(hits),'纯英文行',len(eng))
    if eng:
        print('   英文:',eng[0][1][:180])
    else:
        for h in hits[:3]: print('   仅:',h[0],h[1][:100])
