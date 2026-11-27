# -*- coding: utf-8 -*-
import os
try:
    import openpyxl
except ImportError:
    print('NO_OPENPYXL'); raise SystemExit
base=r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
files=[
 '当前综合数据/鼻贴-卖家精灵.xlsx',
 '当前综合数据/身体乳-卖家精灵.xlsx',
]
asins={
 '鼻贴':['B0009EILKS','B0C1TZ73G3','B0BBSPCH3J','B0F3ZDDR42','B084T7622L'],
 '身体乳':['B08KT2Z93D','B003QXZWYW','B07BRDVQ4B','B00DG8EZKO','B00DG8F04Y'],
}
for rel in files:
    p=os.path.join(base,rel)
    print('\n===',rel,'===')
    wb=openpyxl.load_workbook(p,read_only=True,data_only=True)
    for ws in wb.worksheets:
        print(' sheet',ws.title,'dims',ws.max_row,ws.max_column)
        rows=ws.iter_rows(values_only=True)
        hdr=next(rows,None)
        if not hdr: continue
        hdr=[str(x) if x is not None else '' for x in hdr]
        print('  列头:',hdr[:30])
        # 找标题/ASIN列
        ti=[i for i,h in enumerate(hdr) if any(k in h.lower() for k in ['title','标题','商品名称','名称'])]
        ai=[i for i,h in enumerate(hdr) if 'asin' in h.lower()]
        print('  标题列idx',ti,'ASIN列idx',ai)
        cat='鼻贴' if '鼻贴' in rel else '身体乳'
        wanted=asins[cat]
        found=0
        for row in rows:
            astr=str(row[ai[0]]) if ai and row[ai[0]] is not None else ''
            if astr in wanted:
                t=str(row[ti[0]]) if ti and row[ti[0]] is not None else ''
                print('   ',astr,'=>',t[:160])
                found+=1
        print('  命中',found,'/',len(wanted))
    wb.close()
