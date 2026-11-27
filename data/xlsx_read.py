# -*- coding: utf-8 -*-
"""轻量 xlsx 读取：仅用标准库 zipfile + xml，返回 sheet 行列表。"""
import zipfile, re, xml.etree.ElementTree as ET

NS='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
RNS='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'

def col_idx(ref):
    m=re.match(r'([A-Z]+)',ref or '')
    if not m: return 0
    n=0
    for c in m.group(1): n=n*26+(ord(c)-64)
    return n-1

def read(path):
    with zipfile.ZipFile(path) as z:
        shared=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            root=ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in root.findall(NS+'si'):
                shared.append(''.join(t.text or '' for t in si.iter(NS+'t')))
        # 找 sheet 文件
        sheets=[n for n in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$',n)]
        sheets.sort(key=lambda n:int(re.search(r'(\d+)',n.split('/')[-1]).group(1)))
        out=[]
        for sh in sheets:
            root=ET.fromstring(z.read(sh))
            rows=[]
            for row in root.iter(NS+'row'):
                cells={}
                for c in row.findall(NS+'c'):
                    idx=col_idx(c.get('r'))
                    t=c.get('t')
                    v=c.find(NS+'v')
                    isel=c.find(NS+'is')
                    if t=='s' and v is not None:
                        val=shared[int(v.text)] if v.text else ''
                    elif t=='inlineStr' and isel is not None:
                        val=''.join(x.text or '' for x in isel.iter(NS+'t'))
                    elif v is not None:
                        val=v.text
                    else:
                        val=''
                    cells[idx]=val
                if cells:
                    width=max(cells)+1
                    rows.append([cells.get(i,'') for i in range(width)])
            out.append((sh,rows))
        return out

if __name__=='__main__':
    import sys
    for p in sys.argv[1:]:
        print('===',p)
        for sh,rows in read(p):
            print(' sheet',sh,'rows',len(rows))
            if rows: print('  hdr',rows[0][:25])
