# -*- coding: utf-8 -*-
"""在 1.2 缩略图数据基础上叠加 P0 可信度元数据（F-01）。
基准：_plain_from_blob.json（线上 1.1 解密基准）+ image_map_1.2.json（主图映射）
产出：_plain_p0.json（加密前明文）
纪律：只新增 img/source/asOf 三个字段，其他字段逐字节语义不变。
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent
ROOT = DATA.parent

payload = json.loads((DATA / '_plain_from_blob.json').read_text(encoding='utf-8'))
image_map = json.loads((DATA / 'image_map_1.2.json').read_text(encoding='utf-8'))

# 商品来源主表：以当前综合数据目录的真实文件名为准
SOURCE_XLSX = {
    'depilatory': '脱毛膏-卖家精灵.xlsx',
    'porestrip': '鼻贴-卖家精灵.xlsx',
    'bodylotion': '身体乳-卖家精灵.xlsx',
    'waxstrip': '脱毛贴-卖家精灵.xlsx',
    'serum': '面部精华液当前-卖家精灵.xlsx',
    'cleanser': '洁面乳-卖家精灵.xlsx',
    'toner': '爽肤水-卖家精灵.xlsx',
    'lipmask': '唇膜-卖家精灵.xlsx',
}
# 采集日期无逐条可靠记录；11-24 工作日志可查数据整理动作。二者严格分开表述。
AS_OF = '采集日期未逐条记录；整理于 2026-11-24（据工作日志）'

before = json.dumps(payload, ensure_ascii=False, sort_keys=True)
stat = {'img': 0, 'items': 0, 'words': 0}

for cat in payload['ORDER']:
    cat_data = payload['DATA'][cat]
    label = payload['LABEL'][cat]
    kw_dir = ROOT / '关键词' / label
    kw_count = len(list(kw_dir.glob('*-关键词.xlsx'))) if kw_dir.exists() else 0
    kw_source = ('关键词/%s/（卖家精灵导出 %d 份；未逐词记录具体文件）' % (label, kw_count)
                 if kw_count else '关键词/%s/（导出文件未记录）' % label)

    for item in cat_data.get('items', []):
        img = image_map.get(cat, {}).get(item.get('asin'))
        if img:
            item['img'] = img
            stat['img'] += 1
        item['source'] = SOURCE_XLSX[cat]
        item['asOf'] = AS_OF
        stat['items'] += 1

    for word in cat_data.get('words', []):
        # 不覆盖现有 src（其值为搜索词），新增 source 字段承载来源文件
        word['source'] = kw_source
        word['asOf'] = AS_OF
        stat['words'] += 1

# 校验：把新增字段剥离后，必须与基准完全一致
check = json.loads(json.dumps(payload, ensure_ascii=False))
for cat in check['ORDER']:
    for block in ('items', 'words'):
        for row in check['DATA'][cat].get(block, []):
            row.pop('img', None)
            row.pop('source', None)
            row.pop('asOf', None)
assert json.dumps(check, ensure_ascii=False, sort_keys=True) == before, '基准字段被意外改动'
assert stat['img'] == 102, '主图命中数异常: %d' % stat['img']

out = DATA / '_plain_p0.json'
out.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print('明文产出:', out.name, out.stat().st_size, 'bytes')
print('统计:', json.dumps(stat, ensure_ascii=False))
print('基准校验: 除 img/source/asOf 外逐字段一致')
