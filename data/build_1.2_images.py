# -*- coding: utf-8 -*-
"""1.2 缩略图数据构建：从原始卖家精灵 Excel 提取真实主图 URL，合并进 DATA。
只新增商品 img 字段，不改动任何销量/增长/趋势/份额字段。
精华液当前表无「商品主图」列，58 款留空，不编造 URL。
"""
import json, re, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / 'data'
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ALLOWED = ('https://images-na.ssl-images-amazon.com/images/', 'https://m.media-amazon.com/images/')

# 看板类目 -> 含主图的当前综合表
CAT_FILE = {
    'depilatory': '脱毛膏-卖家精灵.xlsx',
    'porestrip': '鼻贴-卖家精灵.xlsx',
    'bodylotion': '身体乳-卖家精灵.xlsx',
    'waxstrip': '脱毛贴-卖家精灵.xlsx',
    'cleanser': '洁面乳-卖家精灵.xlsx',
    'toner': '爽肤水-卖家精灵.xlsx',
    'lipmask': '唇膜-卖家精灵.xlsx',
}

def _shared(z):
    if 'xl/sharedStrings.xml' not in z.namelist():
        return []
    root = ET.fromstring(z.read('xl/sharedStrings.xml'))
    return [''.join(t.text or '' for t in si.findall('.//m:t', NS)) for si in root.findall('m:si', NS)]

def _grid(z, path, ss):
    root = ET.fromstring(z.read(path))
    out = []
    for row in root.findall('.//m:sheetData/m:row', NS):
        cells = {}
        for c in row.findall('m:c', NS):
            ref = c.get('r') or ''
            m = re.match(r'[A-Z]+', ref)
            if not m:
                continue
            col = m.group()
            t = c.get('t')
            v = c.find('m:v', NS)
            val = '' if v is None else (v.text or '')
            if t == 's' and val.isdigit():
                val = ss[int(val)] if int(val) < len(ss) else ''
            elif t == 'inlineStr':
                val = ''.join(x.text or '' for x in c.findall('.//m:t', NS))
            cells[col] = val
        out.append(cells)
    return out

def image_map(path):
    """返回 {ASIN: 主图URL}，只收真实 Amazon CDN 图片链接。"""
    z = zipfile.ZipFile(path)
    ss = _shared(z)
    sheets = [n for n in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$', n)]
    for sp in sheets:
        g = _grid(z, sp, ss)
        if not g:
            continue
        cols = {str(v): k for k, v in g[0].items() if v}
        if 'ASIN' not in cols or '商品主图' not in cols:
            continue
        out = {}
        for r in g[1:]:
            asin = str(r.get(cols['ASIN'], '')).strip()
            url = str(r.get(cols['商品主图'], '')).strip()
            if asin and url.startswith(ALLOWED) and re.search(r'\.(jpg|jpeg|png)', url, re.I):
                out[asin] = url
        return out
    return {}

def main():
    payload = json.loads((DATA_DIR / '_plain_from_blob.json').read_text(encoding='utf-8'))
    old = json.loads(json.dumps(payload, ensure_ascii=False))
    maps = {}
    for cat, fn in CAT_FILE.items():
        p = ROOT / '当前综合数据' / fn
        maps[cat] = image_map(p) if p.exists() else {}
    stats = {}
    for cat, blk in payload['DATA'].items():
        m = maps.get(cat, {})
        hit = 0
        for x in blk.get('items', []):
            url = m.get(str(x.get('asin', '')).strip(), '')
            x['img'] = url
            if url:
                hit += 1
        n = len(blk.get('items', []))
        stats[cat] = {'items': n, 'withImage': hit, 'rate': f'{hit/n:.0%}' if n else '-'}

    # 校验：除新增 img 外，其他字段逐字节不变
    def strip_img(obj):
        o = json.loads(json.dumps(obj, ensure_ascii=False))
        for blk in o.get('DATA', {}).values():
            for x in blk.get('items', []):
                x.pop('img', None)
        return o
    assert strip_img(payload) == old, '除 img 外的数据发生变化，终止'

    (DATA_DIR / '_plain_new.json').write_text(
        json.dumps(payload, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (DATA_DIR / 'image_map_1.2.json').write_text(
        json.dumps(maps, ensure_ascii=False, indent=1), encoding='utf-8')
    print('主图统计:', json.dumps(stats, ensure_ascii=False))
    print('总计有图:', sum(v['withImage'] for v in stats.values()), '/', sum(v['items'] for v in stats.values()))
    print('已写出 _plain_new.json / image_map_1.2.json')

if __name__ == '__main__':
    main()
