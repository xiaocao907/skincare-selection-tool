# -*- coding: utf-8 -*-
"""演示版：加角色筛选下拉、补全手机号、示例行加 data-role 并默认显示用户。"""
import io
p = 'data/admin-demo.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, label):
    global s
    assert old in s, '未找到: ' + label
    s = s.replace(old, new, 1)
    print('已改:', label)

# 1) 邀请码 card-head 加角色筛选
rep('<div class="head-actions">\n        <span id="delHint"',
    '<div class="head-actions">\n        <label for="inviteRoleFilter" style="color:#57606e;font-size:12px">角色</label>\n'
    '        <select id="inviteRoleFilter"><option value="user">用户</option><option value="admin">管理员</option></select>\n'
    '        <span id="delHint"',
    '邀请码筛选下拉')

# 2) 注册用户 card 改 card-head 加筛选
rep('<div class="card">\n    <h2>注册用户</h2>\n    <table><thead><tr><th>用户ID</th>',
    '<div class="card">\n    <div class="card-head">\n      <h2>注册用户</h2>\n      <div class="head-actions">\n'
    '        <label for="userRoleFilter" style="color:#57606e;font-size:12px">角色</label>\n'
    '        <select id="userRoleFilter"><option value="user">用户</option><option value="admin">管理员</option></select>\n'
    '      </div>\n    </div>\n    <table><thead><tr><th>用户ID</th>',
    '用户筛选下拉')

# 3) 手机号补全（演示示例：138/139/186 各补成完整示例号）
rep('138****6621', '13800136621', '手机号补全1')
rep('139****3388', '13900113388', '手机号补全2')
rep('186****9012', '18600119012', '手机号补全3')

# 4) 邀请码示例行加 data-role（按管理员/用户）
rep('<tr><td class="mono">SK-DEMO-ADMIN01</td>', '<tr data-role="admin"><td class="mono">SK-DEMO-ADMIN01</td>', '邀请码行admin标记')
s = s.replace('<tr><td class="mono">SK-DEMO-USER002</td>', '<tr data-role="user"><td class="mono">SK-DEMO-USER002</td>')
s = s.replace('<tr><td class="mono">SK-DEMO-USER003</td>', '<tr data-role="user"><td class="mono">SK-DEMO-USER003</td>')
s = s.replace('<tr><td class="mono">SK-DEMO-USER004</td>', '<tr data-role="user"><td class="mono">SK-DEMO-USER004</td>')
print('已改: 邀请码行user标记')

# 5) 用户示例行加 data-role（第一行管理员，其余用户）
rep('<tr><td class="mono" style="font-size:11px">2125831217419911168</td>',
    '<tr data-role="admin"><td class="mono" style="font-size:11px">2125831217419911168</td>', '用户行admin标记')
s = s.replace('<tr><td class="mono" style="font-size:11px">2125910011223344556</td>',
              '<tr data-role="user"><td class="mono" style="font-size:11px">2125910011223344556</td>')
s = s.replace('<tr><td class="mono" style="font-size:11px">2125910099887766554</td>',
              '<tr data-role="user"><td class="mono" style="font-size:11px">2125910099887766554</td>')
s = s.replace('<tr><td class="mono" style="font-size:11px">2125900077665544332</td>',
              '<tr data-role="user"><td class="mono" style="font-size:11px">2125900077665544332</td>')
print('已改: 用户行user标记')

# 6) 末尾追加筛选脚本（默认显示用户）
rep('</body></html>',
    '<script>\n'
    '(function(){\n'
    '  function apply(kind){\n'
    '    var sel=document.getElementById(kind==="invite"?"inviteRoleFilter":"userRoleFilter");\n'
    '    var v=sel&&sel.value||"user";\n'
    '    var body=document.getElementById(kind==="invite"?"inviteBody":"userBody");\n'
    '    if(!body)return;\n'
    '    Array.prototype.forEach.call(body.querySelectorAll("tr"),function(tr){\n'
    '      tr.style.display=(tr.getAttribute("data-role")===v)?"":"none";\n'
    '    });\n'
    '  }\n'
    '  var i=document.getElementById("inviteRoleFilter"),u=document.getElementById("userRoleFilter");\n'
    '  if(i)i.onchange=function(){apply("invite");};\n'
    '  if(u)u.onchange=function(){apply("user");};\n'
    '  apply("invite");apply("user");\n'
    '})();\n'
    '</script>\n</body></html>',
    '筛选脚本')

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('\n演示版更新完成')
