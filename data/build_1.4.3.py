# -*- coding: utf-8 -*-
"""1.4.3 构建：把 286 款（160+126）合并数据注入明文 DATA，同步所有日期与硬编码文案。

基于 1.4.2，输出 overseas-selection-1.4.3.html。
- 明文 DATA 换成 all_formal_20261203.json 的 DATA（286 款）
- 版本号 1.4.2 -> 1.4.3
- 日期：PACK_DATE / ORG / 页面文案 2026-12-01 -> 2026-12-03（历史口径说明保留原日期）
- 覆盖文案：160/160 -> 286/286；pain 1194/86/74 -> 4068/138/148
- 榜单文案：蓝海 3 款 -> 4 款；热卖 23 款 -> 42 款
- 保留全部 THAYERS 变体（用户选 A）
可重复运行。
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'overseas-selection-1.4.2.html'
OUT = ROOT / 'overseas-selection-1.4.3.html'
FORMAL = ROOT / 'data' / 'all_formal_20261203.json'

src = SRC.read_text(encoding='utf-8')
formal = json.loads(FORMAL.read_text(encoding='utf-8'))

# ---------- 1. 明文 DATA 换成 286 款 ----------
m = re.search(r'(const DATA = )(\{.*?\})(;\nconst ORDER)', src, re.S)
assert m, '未找到明文 DATA 块'
old = json.loads(m.group(2))
assert sum(len(v['items']) for v in old.values()) == 160, '源文件应为 160 款'
new_data = json.dumps(formal['DATA'], ensure_ascii=False, separators=(',', ':'))
src = src[:m.start(2)] + new_data + src[m.end(2):]
print('明文 DATA 已换成', sum(len(v['items']) for v in formal['DATA'].values()), '款')

# ---------- 2. 版本号 ----------
for a, b in [('<title>跨境护肤品选品决策看板 1.4.2</title>', '<title>跨境护肤品选品决策看板 1.4.3</title>'),
             ('<span class="badge b-purple">1.4.2 选品决策版</span>', '<span class="badge b-purple">1.4.3 选品决策版</span>')]:
    assert src.count(a) == 1, f'版本锚点异常: {a}'
    src = src.replace(a, b, 1)
print('版本号已升 1.4.3')

# ---------- 3. 日期：PACK_DATE / ORG ----------
assert src.count("const PACK_DATE='2026-12-01'") == 1
src = src.replace("const PACK_DATE='2026-12-01'", "const PACK_DATE='2026-12-03'", 1)
assert src.count("const ORG='2026-12-01'") == 1
src = src.replace("const ORG='2026-12-01'", "const ORG='2026-12-03'", 1)
print('PACK_DATE / ORG 已同步 2026-12-03')

# ---------- 4. 覆盖文案 ----------
old_cov = '页面评分/评论数抓取覆盖（2026-12-01 正式数据）：脱毛膏 15/15、爽肤水 15/15、身体乳 15/15、面部精华液 58/58、去黑头鼻贴 15/15、洁面乳 15/15、唇膜 12/12、脱毛贴 15/15，合计 160/160；未显示即未采到。8 类差评原文均已采集接入（共 1194 条负评、86 个 ASIN 有样本，另 74 款如实显示无样本）。'
new_cov = '页面评分/评论数抓取覆盖（2026-12-03 正式数据）：脱毛膏 42/42、爽肤水 37/37、身体乳 41/41、面部精华液 58/58、去黑头鼻贴 23/23、洁面乳 31/31、唇膜 19/19、脱毛贴 35/35，合计 286/286；未显示即未采到。8 类差评原文均已采集接入（共 4068 条负评、138 个 ASIN 有样本，另 148 款如实显示无样本）。'
assert src.count(old_cov) == 1, '覆盖文案锚点异常'
src = src.replace(old_cov, new_cov, 1)
print('覆盖文案已同步 286 款')

# ---------- 5. 蓝海/热卖硬编码数字 ----------
old_blue = '<b>按此口径当前全库 3 款通过</b>（均为脱毛贴新品）。'
new_blue = '<b>按此口径当前全库 4 款通过</b>（脱毛贴 3 款、身体乳 1 款）。'
assert src.count(old_blue) == 1, '蓝海数字锚点异常'
src = src.replace(old_blue, new_blue, 1)

# 热卖文案：把"实测有无该线入榜都是 23 款"改成历史说明 + 当前数字
old_hot = '实测有无该线入榜都是 23 款，它已不起门槛作用；'
new_hot = '当时实测有无该线入榜都是 23 款，它已不起门槛作用；当前 286 款样本下全库 42 款入榜；'
assert src.count(old_hot) == 1, '热卖数字锚点异常'
src = src.replace(old_hot, new_hot, 1)
print('蓝海/热卖硬编码数字已同步')

# ---------- 6. 数据说明新增 1.4.3 版本注记 ----------
anchor = '<b>四、推荐榜判定（蓝海与热卖，均按类目内分位）</b><br>'
note = ('<b>五、2026-12-03 加款说明：</b>本次新增 126 款（160→286 款），同类目分位门槛随样本变化重排；'
        '脱毛膏销量中位 4,253→1,205、洁面乳 81,656→38,800、身体乳 51,202→30,733。'
        '新增款 6 字段（毛利率/FBA/BSR/Buybox/Best Seller/Amazon’s Choice）从原始 72 列导出表同源回填；'
        '增长率与月销额保持 MCP 口径。爽肤水热卖榜含 6 款 THAYERS 不同香型独立 ASIN，按同父体去重口径均纳入，'
        '同品牌变体集中属忠实口径结果。<br><br>')
assert src.count(anchor) == 1
src = src.replace(anchor, note + anchor, 1)
print('已加 1.4.3 版本注记')

# ---------- 6b. pain 文案适配合并场景 ----------
old_pain_line = "let h='<div class=\"kwmeta\" style=\"margin-bottom:8px\">采集 '+p.totalReviews+' 条评论，筛出 '+p.negativeCount+' 条 1–3 星差评，覆盖 '+p.coveredAsins+' 个 ASIN，剔除 '+(p.dropped||[]).length+' 条噪声；主题为多标签计数，同一评论可重复计入；「其他」为规则无法明确归类者（含西语），点开原文判断</div>';"
new_pain_line = ("let h='<div class=\"kwmeta\" style=\"margin-bottom:8px\">'"
                 "+(p.totalReviews<p.negativeCount"
                 "? '累计接入 '+p.negativeCount+' 条 1–2 星差评样本（含 2026-12-03 新增），覆盖 '+p.coveredAsins+' 个 ASIN'"
                 ": '采集 '+p.totalReviews+' 条评论，筛出 '+p.negativeCount+' 条 1–3 星差评，覆盖 '+p.coveredAsins+' 个 ASIN，剔除 '+(p.dropped||[]).length+' 条噪声'"
                 ")+'；主题为多标签计数，同一评论可重复计入；「其他」为规则无法明确归类者（含西语），点开原文判断</div>';")
assert src.count(old_pain_line) == 1, 'pain 文案锚点异常'
src = src.replace(old_pain_line, new_pain_line, 1)
print('pain 文案已适配合并场景')

# ---------- 7. 自检 ----------
mm = re.search(r'const DATA = (\{.*?\});\nconst ORDER', src, re.S)
assert mm, '自检：未找到 DATA'
assert json.loads(mm.group(1)) == formal['DATA'], '自检：明文 DATA 与正式数据不一致'
assert src.count('1.4.2') == 0, f'自检：仍有 1.4.2 残留 {src.count("1.4.2")} 处'
assert "const PACK_DATE='2026-12-03'" in src and "const ORG='2026-12-03'" in src
OUT.write_text(src, encoding='utf-8')
print('生成', OUT.name, len(src), '字符；自检通过')
