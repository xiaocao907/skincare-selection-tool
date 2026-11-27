# -*- coding: utf-8 -*-
"""为品类分组添加导入时间字段与前端分组行时间显示。"""
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ===== 1. buildCategory 增加 imported_at（源文件 + 后台内联）=====
old_bc = """    return {
      label,
      judge,
      items: clean,
      brands: shares.brands,
      sellers: shares.sellers,
      words,
      pain: { label, totalReviews: 0, negativeCount: 0, coveredAsins: 0, dropped: [], themeCounts: {}, examples: {}, allNegative: [], themeIsMultiLabel: false }
    };"""
new_bc = """    const imported_at = opt.importedAt || (new Date().toISOString());
    return {
      label,
      imported_at,
      judge,
      items: clean,
      brands: shares.brands,
      sellers: shares.sellers,
      words,
      pain: { label, totalReviews: 0, negativeCount: 0, coveredAsins: 0, dropped: [], themeCounts: {}, examples: {}, allNegative: [], themeIsMultiLabel: false }
    };"""

# 源 import_core.js
p = os.path.join(ROOT, 'data/import_core.js')
s = io.open(p, encoding='utf-8').read()
assert old_bc in s, '源import_core buildCategory锚点未找到'
s = s.replace(old_bc, new_bc, 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('import_core.js 已加 imported_at')

# 后台内联
p = os.path.join(ROOT, 'publish/admin.html')
a = io.open(p, encoding='utf-8').read()
assert old_bc in a, '后台内联buildCategory锚点未找到'
a = a.replace(old_bc, new_bc, 1)

# 后台 saveImport 传精确导入时间（本地时间字符串，避免时区歧义）
old_call = "const block=C.buildCategory({label:IMP.catLabel,items:checked,kwGrid:IMP.kwGrid,kwSrc:IMP.kwSrc,kwLimit:20});"
new_call = "const now=new Date();const p2=x=>String(x).padStart(2,'0');const impAt=now.getFullYear()+'-'+p2(now.getMonth()+1)+'-'+p2(now.getDate())+' '+p2(now.getHours())+':'+p2(now.getMinutes());const block=C.buildCategory({label:IMP.catLabel,items:checked,kwGrid:IMP.kwGrid,kwSrc:IMP.kwSrc,kwLimit:20,importedAt:impAt});"
assert old_call in a, '后台saveImport调用锚点未找到'
a = a.replace(old_call, new_call, 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(a)
print('admin.html 已加 imported_at 与写入时间')

# ===== 2. 前端生成器：分组行显示导入时间 =====
p = os.path.join(ROOT, 'data/generate_secure_app.py')
g = io.open(p, encoding='utf-8').read()

# 2a) 加辅助函数（在 renderTable 之前的 auth_js 之后不方便，改为注入到看板主脚本的 gradeA 附近）
# 找一个稳定的看板主脚本锚点
anchor = "function gradeA(score){ const a=0.75, b=0.5; return score>=a?'A':score>=b?'B':'C'; }"
assert anchor in g, '生成器gradeA锚点未找到'
helper = """
// ==== 分组导入时间显示 ====
const PACK_DATE='2026-11-24'; // 内置初始数据包日期（说明文档记录的最近采集日）
function groupTimeLabel(k){
  try{
    const blk=DATA&&DATA[k];
    const t=blk&&blk.imported_at;
    if(!t)return '数据包 '+PACK_DATE;
    // 支持 'YYYY-MM-DD HH:mm' 与 ISO 两种格式
    let s=String(t);
    if(/^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}$/.test(s))return '导入于 '+s;
    const d=new Date(s);
    if(!isNaN(d.getTime())){
      const p2=x=>String(x).padStart(2,'0');
      return '导入于 '+d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate())+' '+p2(d.getHours())+':'+p2(d.getMinutes());
    }
    return '数据包 '+PACK_DATE;
  }catch(_){return '数据包 '+PACK_DATE;}
}
"""
g = g.replace(anchor, anchor + helper, 1)

# 2b) 分组行 HTML 追加时间徽标
old_row = """h+='<tr class="grouprow" data-toggle="'+k+'"><td colspan="'+nc+'">'+col+' '+LABEL[k]+' · '+g.length+' 款（点击折叠/展开）</td></tr>';"""
new_row = """h+='<tr class="grouprow" data-toggle="'+k+'"><td colspan="'+nc+'">'+col+' '+LABEL[k]+' · '+g.length+' 款（点击折叠/展开）<span class="gtime">'+groupTimeLabel(k)+'</span></td></tr>';"""
assert old_row in g, '生成器分组行锚点未找到'
g = g.replace(old_row, new_row, 1)

# 2c) 加 .gtime 样式到 login_css（生成器内的 CSS 块）
anchor = "#appRoot.blurred{filter:blur(8px);pointer-events:none;user-select:none}\n"
gtime_css = ".gtime{float:right;font-size:10.5px;font-weight:400;color:var(--mut);background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:2px 9px;margin-left:10px}\n"
assert anchor in g, '生成器CSS锚点未找到'
g = g.replace(anchor, anchor + gtime_css, 1)

io.open(p, 'w', encoding='utf-8', newline='\n').write(g)
print('生成器已加 groupTimeLabel + 分组行时间显示 + .gtime 样式')
