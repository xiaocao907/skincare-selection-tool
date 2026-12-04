#!/usr/bin/env python3
"""全库 grow 统一为 MCP parentSales 派生口径（用户 2026-12-04 拍板）。

统一口径：
- 来源：trend.pts（mcp.asin_sales_trend.parentSales，12 个月，旧→新）
- 算法：近3月均 pts[9:12] / 前3月均 pts[6:9] - 1
- 留空：近3/前3任一有效点 <2 → null；前3月均<1000 且增长>6倍 → null（残缺基数）
- 与页面趋势标签同源（趋势取 pts 反转后近3 vs 前3）

改动范围：仅 grow 字段 + 其留空原因标注 _growNullReason；其余字段逐字段不动。
零额度：本地重算，不调用卖家精灵接口。
"""
import json
import os

ROOT = r"E:/QY"
SRC = os.path.join(ROOT, "data", "all_formal_20261203.json")
DST = os.path.join(ROOT, "data", "all_formal_20261204.json")
REPORT = os.path.join(ROOT, "data", "grow_unify_report_20261204.json")

R_SHORT = "近3月或前3月有效点不足 2 个，留空"
R_BASE = "前3月基数异常（疑似系统未收录残缺值），留空不编造"


def calc_grow(pts):
    v = [None if (x == 0 or x is None) else x for x in pts]
    rec = [x for x in v[9:12] if x is not None]
    pri = [x for x in v[6:9] if x is not None]
    if len(rec) < 2 or len(pri) < 2:
        return None, R_SHORT
    a = sum(rec) / len(rec)
    b = sum(pri) / len(pri)
    if b < 1000 and b > 0 and a / b > 6:
        return None, R_BASE
    return round(a / b - 1, 4), None


def main():
    data = json.load(open(SRC, encoding="utf-8"))
    stat = {"total": 0, "changed": 0, "same": 0, "toNull": 0,
            "nullReasonUpdated": 0, "nullReasonAdded": 0,
            "cross20": 0, "cross0": 0}
    for k in data["ORDER"]:
        for it in data["DATA"][k].get("items", []):
            stat["total"] += 1
            old = it.get("grow")
            new, reason = calc_grow(it["trend"]["pts"])
            stat["changed" if (old != new) else "same"] += 1
            if old is not None and new is None:
                stat["toNull"] += 1
            if old is not None and new is not None:
                if (old >= 0.2) != (new >= 0.2):
                    stat["cross20"] += 1
                if (old >= 0) != (new >= 0):
                    stat["cross0"] += 1

            it["grow"] = new
            if reason:
                if "_growNullReason" in it:
                    if it["_growNullReason"] != reason:
                        stat["nullReasonUpdated"] += 1
                else:
                    stat["nullReasonAdded"] += 1
                it["_growNullReason"] = reason
            else:
                it.pop("_growNullReason", None)

    with open(DST, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    stat["growNonNull"] = sum(
        1 for k in data["ORDER"] for it in data["DATA"][k].get("items", [])
        if it.get("grow") is not None)
    report = {
        "asOf": "2026-12-04",
        "source": SRC,
        "output": DST,
        "method": "trend.pts(mcp.asin_sales_trend.parentSales) 近3月均(pts[9:12])/前3月均(pts[6:9])-1",
        "zeroQuota": True,
        "stat": stat,
    }
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
