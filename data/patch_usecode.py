# -*- coding: utf-8 -*-
"""注册用户列表：删角色/密码状态列，加邀请码列；保留角色筛选。"""
import io

def edit(path, pairs, label):
    s = io.open(path, encoding='utf-8').read()
    for old, new in pairs:
        if old not in s:
            print('  [%s] 未找到: %s' % (label, old[:60]))
            continue
        s = s.replace(old, new)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    print('已更新:', path)

# ---------- 正式版 ----------
old_head = '<table><thead><tr><th>用户ID</th><th>手机号</th><th>角色</th><th>状态</th><th>密码状态</th><th>操作</th></tr></thead>'
new_head = '<table><thead><tr><th>用户ID</th><th>手机号</th><th>状态</th><th>邀请码</th><th>操作</th></tr></thead>'

old_row_apply = """    $('userBody').innerHTML=rows.map(r=>{
      const hasPwd=pwdMap[r.uid]===true;
      return '<tr>'+
      '<td class="mono" style="font-size:11px">'+r.uid+'</td><td>'+(r.phone||'—')+'</td>'+
      '<td><span class="tag '+r.role+'">'+(r.role==='admin'?'管理员':'用户')+'</span></td>'+
      '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
      '<td><span class="tag '+(hasPwd?'on':'off')+'">'+(hasPwd?'已设置':'未设置')+'</span></td>'+
      '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';
    }).join('')||'<tr><td colspan="6">该角色下暂无用户</td></tr>';"""

new_row_apply = """    $('userBody').innerHTML=rows.map(r=>{
      const uc=r.used_code?('<span class="mono">'+r.used_code+'</span>'+(r.code_inferred?' <span class="tag off" style="font-size:10px">推断</span>':'')):'—';
      return '<tr>'+
      '<td class="mono" style="font-size:11px">'+r.uid+'</td><td>'+(r.phone||'—')+'</td>'+
      '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
      '<td>'+uc+'</td>'+
      '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';
    }).join('')||'<tr><td colspan="5">该角色下暂无用户</td></tr>';"""

old_row_render = """function renderUsers(rows){
  $('userBody').innerHTML=rows.map(r=>{
    const hasPwd=pwdMap[r.uid]===true;
    return '<tr>'+
    '<td class="mono" style="font-size:11px">'+r.uid+'</td><td>'+(r.phone||'—')+'</td>'+
    '<td><span class="tag '+r.role+'">'+(r.role==='admin'?'管理员':'用户')+'</span></td>'+
    '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
    '<td><span class="tag '+(hasPwd?'on':'off')+'">'+(hasPwd?'已设置':'未设置')+'</span></td>'+
    '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';
  }).join('')||'<tr><td colspan="6">暂无用户</td></tr>';
}"""

new_row_render = """function renderUsers(rows){
  $('userBody').innerHTML=rows.map(r=>{
    const uc=r.used_code?('<span class="mono">'+r.used_code+'</span>'+(r.code_inferred?' <span class="tag off" style="font-size:10px">推断</span>':'')):'—';
    return '<tr>'+
    '<td class="mono" style="font-size:11px">'+r.uid+'</td><td>'+(r.phone||'—')+'</td>'+
    '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
    '<td>'+uc+'</td>'+
    '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';
  }).join('')||'<tr><td colspan="5">暂无用户</td></tr>';
}"""

edit('publish/admin.html', [
    (old_head, new_head),
    (old_row_apply, new_row_apply),
    (old_row_render, new_row_render),
], '正式版')

# ---------- 演示版 ----------
demo_old_head = '<table><thead><tr><th>用户ID</th><th>手机号</th><th>角色</th><th>状态</th><th>密码状态</th><th>操作</th></tr></thead>'
demo_new_head = '<table><thead><tr><th>用户ID</th><th>手机号</th><th>状态</th><th>邀请码</th><th>操作</th></tr></thead>'

demo_old_rows = [
    ('<tr data-role="admin"><td class="mono" style="font-size:11px">2125831217419911168</td><td>17520087360</td><td><span class="tag admin">管理员</span></td><td><span class="tag on">正常</span></td><td><span class="tag on">已设置</span></td><td>—</td></tr>',
     '<tr data-role="admin"><td class="mono" style="font-size:11px">2125831217419911168</td><td>17520087360</td><td><span class="tag on">正常</span></td><td><span class="mono">SK-ADMIN-2026</span> <span class="tag off" style="font-size:10px">推断</span></td><td>—</td></tr>'),
    ('<tr data-role="user"><td class="mono" style="font-size:11px">2125910011223344556</td><td>13800136621</td><td><span class="tag user">用户</span></td><td><span class="tag on">正常</span></td><td><span class="tag on">已设置</span></td><td><button class="danger" type="button">停用</button></td></tr>',
     '<tr data-role="user"><td class="mono" style="font-size:11px">2125910011223344556</td><td>13800136621</td><td><span class="tag on">正常</span></td><td><span class="mono">SK-USER-2601</span></td><td><button class="danger" type="button">停用</button></td></tr>'),
    ('<tr data-role="user"><td class="mono" style="font-size:11px">2125910099887766554</td><td>13900113388</td><td><span class="tag user">用户</span></td><td><span class="tag on">正常</span></td><td><span class="tag off">未设置</span></td><td><button class="danger" type="button">停用</button></td></tr>',
     '<tr data-role="user"><td class="mono" style="font-size:11px">2125910099887766554</td><td>13900113388</td><td><span class="tag on">正常</span></td><td><span class="mono">SK-USER-2602</span></td><td><button class="danger" type="button">停用</button></td></tr>'),
    ('<tr data-role="user"><td class="mono" style="font-size:11px">2125900077665544332</td><td>18600119012</td><td><span class="tag user">用户</span></td><td><span class="tag off">已停用</span></td><td><span class="tag on">已设置</span></td><td><button class="ok" type="button">恢复</button></td></tr>',
     '<tr data-role="user"><td class="mono" style="font-size:11px">2125900077665544332</td><td>18600119012</td><td><span class="tag off">已停用</span></td><td><span class="mono">SK-USER-2603</span></td><td><button class="ok" type="button">恢复</button></td></tr>'),
]

# 演示版的动态渲染函数（如果有 renderUsers 副本）同样改
demo_row_apply = """  $('userBody').innerHTML=rows.map(r=>{
    const hasPwd=pwdMap[r.uid]===true;
    return '<tr>'+
    '<td class="mono" style="font-size:11px">'+r.uid+'</td><td>'+(r.phone||'—')+'</td>'+
    '<td><span class="tag '+r.role+'">'+(r.role==='admin'?'管理员':'用户')+'</span></td>'+
    '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
    '<td><span class="tag '+(hasPwd?'on':'off')+'">'+(hasPwd?'已设置':'未设置')+'</span></td>'+
    '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';
  }).join('')||'<tr><td colspan="6">该角色下暂无用户</td></tr>';"""
demo_row_new = """  $('userBody').innerHTML=rows.map(r=>{
    const uc=r.used_code?('<span class="mono">'+r.used_code+'</span>'+(r.code_inferred?' <span class="tag off" style="font-size:10px">推断</span>':'')):'—';
    return '<tr>'+
    '<td class="mono" style="font-size:11px">'+r.uid+'</td><td>'+(r.phone||'—')+'</td>'+
    '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
    '<td>'+uc+'</td>'+
    '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';
  }).join('')||'<tr><td colspan="5">该角色下暂无用户</td></tr>';"""

edit('data/admin-demo.html',
    [(demo_old_head, demo_new_head)] + demo_old_rows + [(demo_row_apply, demo_row_new)],
    '演示版')
