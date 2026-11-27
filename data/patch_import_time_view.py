# -*- coding: utf-8 -*-
"""源看板：分组行显示导入时间。前端由生成器读取源看板生成。"""
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, 'overseas-selection-v15.html')
s = io.open(p, encoding='utf-8').read()

# 1) 样式：在 CSS 末尾（</style> 前）加 .gtime
css_anchor = "</style>"
if '.gtime{' not in s:
    gtime_css = ".gtime{float:right;font-size:10.5px;font-weight:400;color:var(--mut);background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:2px 9px;margin-left:10px}\n"
    assert css_anchor in s
    s = s.replace(css_anchor, gtime_css + css_anchor, 1)
    print('源看板已加 .gtime 样式')

# 2) 辅助函数：在 gradeA 后插入
anchor = "function gradeA(score){ const a=0.75, b=0.5; return score>=a?'A':score>=b?'B':'C'; }"
assert anchor in s, 'gradeA锚点未找到'
if 'function groupTimeLabel' not in s:
    helper = """
// ==== 分组导入时间显示 ====
const PACK_DATE='2026-11-24'; // 内置初始数据包日期（说明文档记录的最近采集日）
function groupTimeLabel(k){
  try{
    const blk=DATA&&DATA[k];
    const t=blk&&blk.imported_at;
    if(!t)return '数据包 '+PACK_DATE;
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
    s = s.replace(anchor, anchor + helper, 1)
    print('源看板已加 groupTimeLabel 函数')

# 3) 分组行 HTML 追加时间
old_row = """h+='<tr class="grouprow" data-toggle="'+k+'"><td colspan="'+nc+'">'+col+' '+LABEL[k]+' · '+g.length+' 款（点击折叠/展开）</td></tr>';"""
new_row = """h+='<tr class="grouprow" data-toggle="'+k+'"><td colspan="'+nc+'">'+col+' '+LABEL[k]+' · '+g.length+' 款（点击折叠/展开）<span class="gtime">'+groupTimeLabel(k)+'</span></td></tr>';"""
assert old_row in s, '分组行锚点未找到'
if 'groupTimeLabel(k)' in s and 'class="gtime"' in s:
    # 可能上次已改，检查
    pass
s = s.replace(old_row, new_row, 1)
print('源看板分组行已加时间显示')

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('源看板保存完成')
