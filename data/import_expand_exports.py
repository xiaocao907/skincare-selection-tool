# -*- coding: utf-8 -*-
"""从会话记录/工具结果文件还原八爪鱼原始导出，避免人工转写污染证据。"""
import json, os, glob, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = r'C:/Users/cg003/.workbuddy/projects/c-Users-cg003-WorkBuddy-2026-11-23-13-36-46/959cbb4b-60df-4be1-9369-6e9926e85679/tool-results'
TRANSCRIPT = r'C:/Users/cg003/.workbuddy/projects/c-Users-cg003-WorkBuddy-2026-11-23-13-36-46/959cbb4b-60df-4be1-9369-6e9926e85679.jsonl'

SCORE_TASKS = {
    'score_expand_lipmask.json': ('4145c1f1-f2d4-4833-a82c-b3108008856b', '939311306300943436'),
    'score_expand_serum.json': [
        ('7721921c-67ee-4e42-8a4a-b6196e0adf2d', '939311310297971004'),
        ('96112db9-9b11-4371-9562-3edbfaa4dd9a', '939311310375539159'),
    ],
}

FALLBACK_URLS = {
    ('269d49a4-549d-4091-9c5e-933e14e151b1', '939311313105562676', 2):
        'https://mcp.bazhuayu.com/export?sign=75a38a7a9cf1bb817c8cdf5e1bf48fbbf5abc3409f848a24&page=2&size=100',
    ('d6ab2194-f21f-489a-ae7b-e1cfcb7773b6', '939311313199444266', 1):
        'https://mcp.bazhuayu.com/export?sign=c2681e9e6af680ea7ff4dbe876e3684172ad7720d27bd8b2&page=1&size=100',
    ('6aa882db-c7cc-4992-88fc-6ada2271c423', '939311313302268961', 1):
        'https://mcp.bazhuayu.com/export?sign=69682a39f4dfb65bc4d48057e7251a0c217b57707cc9cb7a&page=1&size=100',
    ('bb48c73f-2838-43ee-a1a9-372dfda65a45', '939311313251908752', 2):
        'https://mcp.bazhuayu.com/export?sign=8ef4746d63aa5c49dad3c52694520067566fc75d9feeb50e&page=2&size=100',
}

REVIEW_TASKS = {
    'depilatory': [('bb48c73f-2838-43ee-a1a9-372dfda65a45', '939311313251908752', 1),
                   ('bb48c73f-2838-43ee-a1a9-372dfda65a45', '939311313251908752', 2)],
    'porestrip': [('dadec634-9827-4a6b-b299-a093a59be5fc', '939311313377479727', 1)],
    'toner': [('303f3c5f-1e81-4e95-b85e-51237a890912', '939311313428745197', 1)],
    'serum': [('6aa882db-c7cc-4992-88fc-6ada2271c423', '939311313302268961', 1)],
    'lipmask': [('9cb3c79c-d933-489d-80a1-8502cfc2aa65', '939311311053762164', 1)],
    'cleanser': [('269d49a4-549d-4091-9c5e-933e14e151b1', '939311313105562676', 1),
                 ('269d49a4-549d-4091-9c5e-933e14e151b1', '939311313105562676', 2)],
    'waxstrip': [('53785a14-48a2-4086-b439-f8e999254eb0', '939311313056360819', 1),
                 ('53785a14-48a2-4086-b439-f8e999254eb0', '939311313056360819', 2)],
    'bodylotion': [('d6ab2194-f21f-489a-ae7b-e1cfcb7773b6', '939311313199444266', 1)],
}


def load_json_text(text):
    try:
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


def index_result_files():
    idx = {}
    for fp in sorted(glob.glob(os.path.join(RESULTS_DIR, 'mcp-bazhuayu-export_data-*.txt'))):
        try:
            obj = json.load(open(fp, encoding='utf-8'))
        except Exception:
            continue
        if not isinstance(obj, dict) or 'data' not in obj:
            continue
        key = (obj.get('taskId'), obj.get('lotNo'), obj.get('page'))
        idx[key] = obj
    return idx


def index_transcript():
    idx = {}
    if not os.path.exists(TRANSCRIPT):
        return idx
    with open(TRANSCRIPT, encoding='utf-8') as f:
        for line in f:
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec.get('type') != 'function_call_result':
                continue
            out = rec.get('output') or {}
            text = out.get('text') if isinstance(out, dict) else str(out)
            if not isinstance(text, str):
                continue
            obj = load_json_text(text)
            if not obj or 'data' not in obj:
                continue
            key = (obj.get('taskId'), obj.get('lotNo'), obj.get('page', 1))
            idx[key] = obj  # 后出现的覆盖先出现的
    return idx


file_idx = index_result_files()
tr_idx = index_transcript()


def get_export(task_id, lot_no, page=1):
    key = (task_id, lot_no, page)
    obj = file_idx.get(key) or tr_idx.get(key)
    if obj:
        return obj
    url = FALLBACK_URLS.get(key)
    if not url:
        return None
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode('utf-8'))
        if isinstance(payload, list):
            rows = payload
        else:
            inner = payload.get('data')
            rows = inner.get('data') if isinstance(inner, dict) else (inner or [])
        print('downloaded fallback', key, len(rows))
        return {'taskId': task_id, 'lotNo': lot_no, 'page': page, 'data': rows}
    except Exception as e:
        print('fallback failed', key, repr(e))
        return None


def compact_score(rows):
    out = {}
    for r in rows:
        asin = str(r.get('ASIN') or '').strip()
        if not asin:
            continue
        out[asin] = {
            'stars': float(str(r.get('Rating') or '0').replace('out of 5 stars', '').strip()),
            'reviews': str(r.get('Review_Count') or '').strip().replace(',', ''),
            'buy': str(r.get('Recent_Purchase') or '').strip(),
        }
    return out


# 评分：单任务文件
for fn, spec in SCORE_TASKS.items():
    if isinstance(spec, tuple):
        exp = get_export(spec[0], spec[1])
        if not exp:
            print('MISSING score', fn, spec)
            continue
        obj = compact_score(exp['data'])
    else:
        obj = {}
        for task_id, lot_no in spec:
            exp = get_export(task_id, lot_no)
            if not exp:
                print('MISSING score part', task_id)
                continue
            obj.update(compact_score(exp['data']))
    json.dump(obj, open(os.path.join(BASE, fn), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(fn, len(obj))

# 评论：按品类合并分页原始数据
for cat, parts in REVIEW_TASKS.items():
    rows = []
    for task_id, lot_no, page in parts:
        exp = get_export(task_id, lot_no, page)
        if not exp:
            print('MISSING review', cat, task_id, lot_no, page)
            continue
        rows.extend(exp['data'])
    fp = os.path.join(BASE, 'reviews_expand_%s.json' % cat)
    json.dump(rows, open(fp, 'w', encoding='utf-8'), ensure_ascii=False)
    asins = sorted({str(r.get('ASIN') or '') for r in rows if r.get('ASIN')})
    print('reviews_expand_%s.json' % cat, len(rows), 'asins', len(asins), asins[:12])
