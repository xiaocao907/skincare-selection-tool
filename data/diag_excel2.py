# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,os.path.dirname(__file__))
from xlsx_read import read
base=r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
CN=None
import re
cn=re.compile(r'[\u4e00-\u9fa5]')
cases={
 '当前综合数据/鼻贴-卖家精灵.xlsx':['B0009EILKS','B0C1TZ73G3','B0BBSPCH3J','B0F3ZDDR42','B084T7622L'],
 '当前综合数据/身体乳-卖家精灵.xlsx':['B08KT2Z93D','B003QXZWYW','B07BRDVQ4B','B00DG8EZKO','B00DG8F04Y'],
}
for rel,asins in cases.items():
    print('\n===',rel)
    sheets=read(os.path.join(base,rel))
    rows=sheets[0][1]
    hdr=rows[0]
    iASIN=hdr.index('ASIN'); iT=hdr.index('商品标题'); iB=hdr.index('品牌'); iBL=hdr.index('品牌链接')
    for r in rows[1:]:
        if len(r)>iASIN and r[iASIN] in asins:
            t=r[iT] if len(r)>iT else ''
            bl=r[iBL] if len(r)>iBL else ''
            print(' ASIN',r[iASIN],'品牌',r[iB] if len(r)>iB else '')
            print('   标题:',str(t)[:200],'[含中文]' if cn.search(str(t)) else '[纯英文]')
            print('   品牌链接:',str(bl)[:120])
    # sheet2 品牌份额前3
    if len(sheets)>1:
        s2=sheets[1][1]
        print(' 品牌份额表前4:',[ [c for c in row[:3]] for row in s2[:5]])
