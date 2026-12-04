#!/usr/bin/env python3
"""把 126 款新增商品合并进看板正式数据（本地产物，不发布）。

决策口径（用户 2026-12-03 确认）：
- 剔除 12 款：高疑似3 + 中疑似2 + 低疑似3 + 无销量4 → 138-12=126 款纳入。
- margin/fba/bsrBig/bsrSmall/buy/best/ac：从原始 72 列 Excel 同源回填（候选清单导出时漏带）。
- grow/rev：保持 MCP 口径不补（同类目统一，与精华液正式口径一致）。
- pain：附加 add126_pain_20261203.json；无样本的款 pain 留空并标注。
- 未采差评的 24 款：正常纳入商品表，只 pain 为空。
"""
import json, os, re
from collections import defaultdict

ROOT = r"E:/QY"
D = os.path.join(ROOT, "data")
BASE = os.path.join(D, "all_formal_20261201.json")
ADD38 = os.path.join(D, "add38_collected_20261202.json")
ADD100 = os.path.join(D, "add100_collected_20261202.json")
PAIN = os.path.join(D, "add126_pain_20261203.json")
OUT = os.path.join(D, "all_formal_20261203.json")
REPORT = os.path.join(D, "merge_add126_report_20261203.json")

DROP = {
    'B0CPDBW579','B0D8Q8BVGP','B0HD6JF1FF',   # 高疑似跨类
    'B07MC8NJ4F','B0F6NYKXDV',                 # 中疑似
    'B01MT6ISVU','B08DD6BFFM','B0FPGGKFCH',   # 低疑似
    'B09HH9777M','B09HHBKK15','B0CCTN6HDW','B0BTX34KG3',  # 无销量
}
CATMAP = {'depilatory':'脱毛膏','porestrip':'鼻贴','bodylotion':'身体乳',
          'waxstrip':'脱毛贴','cleanser':'洁面乳','toner':'爽肤水','lipmask':'唇膜'}
# Excel 列索引（72 列原表，与看板现有 160 款同源）
COL = {'bsrBig':16,'bsrSmall':20,'fba':35,'margin':36,'buy':46,'best':51,'ac':52}

def excel_fill(cat, asins):
    import openpyxl
    fn = os.path.join(ROOT, "当前综合数据", f"{CATMAP[cat]}-卖家精灵.xlsx")
    wb = openpyxl.load_workbook(fn, read_only=True, data_only=True)
    rows = list(wb.active.iter_rows(values_only=True))
    hdr = list(rows[0]); idx = hdr.index('ASIN')
    dat = {}
    for r in rows[1:]:
        if len(r) > idx and r[idx]: dat[r[idx]] = r
    wb.close()
    filled = defaultdict(int)
    out = {}
    for asin in asins:
        r = dat.get(asin)
        if not r: continue
        vals = {}
        for k, i in COL.items():
            v = r[i] if len(r) > i else None
            if v in (None, '', 0, '否', 'No', False): continue
            if k == 'best': vals[k] = str(v).strip().lower() in ('yes','true','1','是')
            elif k == 'ac': vals[k] = str(v).strip().lower() in ('yes','true','1','是')
            elif k == 'margin':
                try: vals[k] = float(v) if v < 1 else float(v)/100
                except (TypeError, ValueError): continue
            elif k in ('fba','bsrBig','bsrSmall'):
                try: vals[k] = float(v)
                except (TypeError, ValueError): continue
            else: vals[k] = str(v)
            filled[k] += 1
        out[asin] = vals
    return out, dict(filled)

def main():
    base = json.load(open(BASE, encoding="utf-8"))
    a = json.load(open(ADD38, encoding="utf-8"))
    b = json.load(open(ADD100, encoding="utf-8"))
    pain_data = json.load(open(PAIN, encoding="utf-8"))["DATA"]

    # 收集 126 款
    add = defaultdict(list)
    for d in (a, b):
        for cat, arr in d["DATA"].items():
            for it in arr:
                if it['asin'] in DROP: continue
                add[cat].append(dict(it))

    # 清洗字段：新增款保留看板字段集，去掉采集辅助字段中不宜展示的
    AUX_DROP = {'_source','_addedBatch','_candidatePriority','_noSource','_sameParentInBoard'}
    stats = {}
    for cat, arr in add.items():
        # Excel 回填
        excel_vals, filled = excel_fill(cat, [x['asin'] for x in arr])
        # pain 覆盖映射（代表ASIN -> 有样本的父体ASIN集合）
        catpain = pain_data.get(cat)
        pain_asins = {r['asin'] for r in catpain['allNegative']} if catpain else set()

        for it in arr:
            for k in AUX_DROP: it.pop(k, None)
            # 清掉采集空字段（看板字段本来就没有这些）
            it.pop('growFlag', None)
            # Excel 回填 6 字段（只在 MCP 空值时补）
            ev = excel_vals.get(it['asin'], {})
            for k, v in ev.items():
                if it.get(k) in (None, '', 0, False):
                    it[k] = v
            it['_backfill'] = {"source": "原始卖家精灵Excel（72列同源）",
                               "fields": sorted(ev.keys()), "asOf": "2026-11-24 整理日"}
            # pain 标记
            has = it['asin'] in pain_asins
            it['_painStatus'] = 'sampled' if has else 'noSample'

        # 合并进看板
        board = base['DATA'][cat]
        existing = {x['asin'] for x in board['items']}
        dup = [x['asin'] for x in arr if x['asin'] in existing]
        assert not dup, f"{cat} 重复ASIN: {dup[:5]}"
        board['items'].extend(arr)
        # pain 合并：看板原 pain + 新增 pain（按 reviewId 全局去重）
        if catpain:
            old = board['pain']
            seen = {r.get('url') or r.get('content','')[:80] for r in old['allNegative']}
            merged = list(old['allNegative'])
            added = 0
            for r in catpain['allNegative']:
                key = r.get('url') or r['content'][:80]
                if key in seen: continue
                seen.add(key); merged.append(r); added += 1
            # 重算 themeCounts / coveredAsins
            tc = defaultdict(int)
            for r in merged:
                for t in r.get('themes', []): tc[t] += 1
            old['allNegative'] = merged
            old['negativeCount'] = len(merged)
            old['themeCounts'] = dict(tc)
            old['coveredAsins'] = len({r.get('asin') for r in merged if r.get('asin')})
            old['_newPainAdded'] = added
        # 元数据
        bp = board.get('_formalMeta', {})
        bp['add126'] = {"asOf": "2026-12-03", "count": len(arr),
                        "excelBackfill": filled,
                        "painNew": catpain['totalReviews'] if catpain else 0,
                        "decision": "6字段Excel回填；grow/rev保持MCP；12款剔除；24款无差评样本"}
        board['_formalMeta'] = bp
        stats[cat] = {"old": len(existing), "add": len(arr), "new": len(board['items']),
                      "excelBackfill": filled, "painNew": catpain['totalReviews'] if catpain else 0}

    base['_mergeAdd126'] = {
        "asOf": "2026-12-03", "notPublished": True,
        "dropped": sorted(DROP), "stats": stats,
        "note": "本地产物，未重排门槛、未发布；门槛对比见 merge_add126_compare_20261203.md"
    }
    json.dump(base, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(base['_mergeAdd126'], open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print("合并完成，各类目:")
    for c, s in stats.items(): print(f"  {c:12s} {s['old']:3d} + {s['add']:3d} = {s['new']:3d} | Excel回填 {s['excelBackfill']} | 新pain {s['painNew']}")
    print("总商品:", sum(len(v['items']) for v in base['DATA'].values()))
    print("输出:", OUT)

if __name__ == "__main__":
    main()
