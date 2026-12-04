#!/usr/bin/env python3
"""把新增126款差评（卖家精灵38 + 八爪鱼40，去重后按类目）转换为看板 pain 结构。

本地产物，不合并、不发布。
- 卖家精灵：probe/out/add126_review.jsonl（star=[1,2] 已服务端筛）
- 八爪鱼：probe/out/add40_bazhuayu_reviews.jsonl（全量评论，本地过滤 1-2 星）
- 按 reviewId 全局去重；共享父体返回同批评论只计一次。
- 6 主题关键词多标签归类（推断），评论直链用真实 reviewId 拼接。
"""
import json, os, re
from collections import Counter, defaultdict

ROOT = r"E:/QY"
D = os.path.join(ROOT, "data")
OUT = os.path.join(D, "add126_pain_20261203.json")
SS = os.path.join(ROOT, "probe", "out", "add126_review.jsonl")
BZY = os.path.join(ROOT, "probe", "out", "add40_bazhuayu_reviews.jsonl")
MANIFEST = os.path.join(D, "add126_review_manifest_20261203.json")

THEMES = ["刺激/灼伤/过敏", "效果不明显/无效", "贴合/使用不便", "气味难闻", "包装/分量不足", "其他"]
RULES = {
    "刺激/灼伤/过敏": r"irritat|burn|allerg|break ?out|rash|redness|sensitiv|itch|sting|hives|swell|react|peel|inflam",
    "效果不明显/无效": r"no (result|effect|difference|improvement)|didn'?t work|doesn'?t work|useless|waste|not work|no change|nothing|zero effect|ineffective|no good|without results|haven'?t seen",
    "贴合/使用不便": r"hard to (apply|use)|applicator|dropper|pump|sticky|messy|absorb|greasy|too thick|texture|pilling|under makeup",
    "气味难闻": r"smell|odor|scent|stink|fragrance",
    "包装/分量不足": r"packag|box|bottle|leak|broken|small|size|amount|quantity|shipping|deliver|arrived",
}

def classify(text):
    t = (text or "").lower()
    tags = [n for n, pat in RULES.items() if re.search(pat, t)]
    return tags or ["其他"]

def main():
    # asin -> cat 映射（代表ASIN）
    manifest = json.load(open(MANIFEST, encoding="utf-8"))["manifest"]
    rep2cat = {x["rep"]: x["cat"] for x in manifest}
    # 新增单品完整信息（取子体品牌/标题）
    a = json.load(open(os.path.join(D, "add38_collected_20261202.json"), encoding="utf-8"))
    b = json.load(open(os.path.join(D, "add100_collected_20261202.json"), encoding="utf-8"))
    items = {}
    for d in (a, b):
        for cat, arr in d["DATA"].items():
            for it in arr:
                items[it["asin"]] = it

    raw = []  # {asin, cat, source, rating, ...}
    # 卖家精灵
    if os.path.exists(SS):
        for line in open(SS, encoding="utf-8"):
            try: r = json.loads(line)
            except json.JSONDecodeError: continue
            if "error" in r: continue
            asin = r["args"]["asin"]
            cat = rep2cat.get(asin)
            if not cat: continue
            for rev in r.get("data", {}).get("reviews", []):
                if rev.get("star") not in (1, 2): continue
                content = (rev.get("content") or "").strip()
                if len(content) < 12: continue
                rid = rev.get("reviewId")
                raw.append({
                    "asin": asin, "cat": cat, "source": "sellersprite",
                    "rating": rev["star"], "title": rev.get("title") or "",
                    "content": content, "date": rev.get("date"),
                    "reviewId": rid,
                    "url": f"https://www.amazon.com/gp/customer-reviews/{rid}" if rid else "",
                    "verified": bool(rev.get("purchased")),
                })
    # 八爪鱼
    if os.path.exists(BZY):
        for line in open(BZY, encoding="utf-8"):
            try: r = json.loads(line)
            except json.JSONDecodeError: continue
            asin = r.get("ASIN")
            cat = rep2cat.get(asin)
            if not cat: continue
            try: rating = int(r.get("Review_rating") or 0)
            except ValueError: continue
            if rating not in (1, 2): continue
            content = (r.get("Review_content") or "").strip()
            if len(content) < 12: continue
            rid = r.get("Review_ID")
            raw.append({
                "asin": asin, "cat": cat, "source": "bazhuayu",
                "rating": rating, "title": r.get("Review_title") or "",
                "content": content, "date": (r.get("Date") or "")[:10] or None,
                "reviewId": rid,
                "url": r.get("Review_URL") or (f"https://www.amazon.com/gp/customer-reviews/{rid}" if rid else ""),
                "verified": str(r.get("Is_verified", "")).lower() == "true",
            })

    # 去重（reviewId 全局）
    seen = set()
    dedup = []
    dropped = 0
    for r in raw:
        key = r["reviewId"] or f"{r['asin']}|{r['content'][:80]}"
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        dedup.append(r)

    bycat = defaultdict(list)
    for r in dedup:
        bycat[r["cat"]].append(r)

    result = {"asOf": "2026-12-03", "note": "新增126款差评（卖家精灵38 + 八爪鱼40），按reviewId去重；主题为关键词规则多标签归类（推断）；未合并进看板", "DATA": {}}
    for cat, rows in bycat.items():
        tc = Counter()
        for r in rows:
            r["themes"] = classify(r["content"])
            for t in r["themes"]: tc[t] += 1
        result["DATA"][cat] = {
            "totalReviews": len(rows),
            "negativeCount": len(rows),
            "coveredAsins": len({r["asin"] for r in rows}),
            "themeCounts": {t: tc[t] for t in THEMES if tc[t]},
            "allNegative": rows,
            "themeIsMultiLabel": True,
            "classifyMethod": "关键词规则多标签归类（推断，需点开原文自行判断）",
            "sources": sorted({r["source"] for r in rows}),
        }

    json.dump(result, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("原始记录:", len(raw), "去重丢弃:", dropped, "保留:", len(dedup))
    for cat, obj in result["DATA"].items():
        src = dict(Counter(r["source"] for r in obj["allNegative"]))
        print(f"  {cat:12s} {obj['totalReviews']:4d}条 / {obj['coveredAsins']:2d}ASIN | {src} | {obj['themeCounts']}")
    print("输出:", OUT)

if __name__ == "__main__":
    main()
