# -*- coding: utf-8 -*-
"""注册用户列表：改为 已使用邀请码/手机号/状态/修改密码/操作；新增管理员改密弹窗。"""
import io

# 新增 CSS：改密弹窗
CSS = """
#resetPwdMask{position:fixed;inset:0;background:rgba(15,23,42,.4);z-index:100;display:none;align-items:center;justify-content:center}
#resetPwdMask .dlg{background:#ffffff;border:1px solid #dfe4ec;border-radius:12px;padding:22px;max-width:420px;width:90%;box-shadow:0 20px 60px rgba(15,23,42,.18)}
#resetPwdMask h3{margin:0 0 6px;color:#1f5fd6;font-size:15px}
#resetPwdMask .sub{color:#57606e;font-size:12px;margin-bottom:14px}
#resetPwdMask label{display:block;font-size:12px;color:#374151;margin:10px 0 5px}
#resetPwdMask input{width:100%;box-sizing:border-box;padding:9px 11px;border:1px solid #d0d7e2;border-radius:8px;font-size:13px;background:#fff;color:#1f2937}
#resetPwdMask .row{margin-top:18px;display:flex;justify-content:flex-end;gap:8px}
"""

# 新增 HTML：改密弹窗（放在 confirmMask 之后）
HTML = """
<div id="resetPwdMask">
  <div class="dlg">
    <h3>重置账号密码</h3>
    <div class="sub" id="resetPwdTarget">—</div>
    <label for="resetPwdNew">新密码（至少 6 位）</label>
    <input id="resetPwdNew" type="password" autocomplete="off" placeholder="请输入新密码">
    <label for="resetPwdConfirm">确认新密码</label>
    <input id="resetPwdConfirm" type="password" autocomplete="off" placeholder="请再次输入新密码">
    <div class="row">
      <button id="resetPwdCancel" type="button" class="ghost">取消</button>
      <button id="resetPwdOk" type="button" class="danger">确认重置</button>
    </div>
  </div>
</div>
"""

# 新增 JS：改密逻辑
JS = """
let resetTarget=null;
function openResetPwd(uid,phone){
  if(uid===window.__myUid){msg('pmsg','不能重置自己的密码，请在右上角头像中修改');return;}
  resetTarget={uid:uid,phone:phone};
  $('resetPwdTarget').textContent='目标账号：'+(phone||uid);
  $('resetPwdNew').value='';$('resetPwdConfirm').value='';
  $('resetPwdMask').style.display='flex';
}
function closeResetPwd(){$('resetPwdMask').style.display='none';resetTarget=null;}
async function doResetPwd(){
  if(!resetTarget)return;
  const p1=$('resetPwdNew').value,p2=$('resetPwdConfirm').value;
  if(p1.length<6){msg('pmsg','新密码至少需要 6 位');return;}
  if(p1!==p2){msg('pmsg','两次输入的密码不一致');return;}
  const ok=await askConfirm('确定将该账号密码重置为新密码？此操作会立即生效并记录在操作日志中。');
  if(!ok)return;
  const btn=$('resetPwdOk');btn.disabled=true;
  const r=await cloud.database.rpc('admin_reset_user_password',{p_uid:resetTarget.uid,p_newpwd:p1});
  btn.disabled=false;
  if(r.error){msg('pmsg','重置失败：'+r.error.message);return;}
  closeResetPwd();
  msg('pmsg','密码已重置（'+r.data.changed_at+'）',true);
}
"""

def patch(path, is_demo):
    s = io.open(path, encoding='utf-8').read()

    # 1) CSS：在 </style> 前插入
    assert '</style>' in s, path + ' 无 </style>'
    s = s.replace('</style>', CSS + '</style>', 1)

    # 2) 表头：用户ID/手机号/状态/邀请码/操作 -> 已使用邀请码/手机号/状态/修改密码/操作
    old_head = '<table><thead><tr><th>用户ID</th><th>手机号</th><th>状态</th><th>邀请码</th><th>操作</th></tr></thead>'
    new_head = '<table><thead><tr><th>已使用邀请码</th><th>手机号</th><th>状态</th><th>修改密码</th><th>操作</th></tr></thead>'
    assert old_head in s, path + ' 表头未找到'
    s = s.replace(old_head, new_head, 1)

    # 3) 两处用户行渲染（applyRoleFilter + renderUsers）
    old_row = """    return '<tr>'+
      '<td class="mono" style="font-size:11px">'+r.uid+'</td><td>'+(r.phone||'—')+'</td>'+
      '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
      '<td>'+uc+'</td>'+
      '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';"""
    new_row = """    return '<tr>'+
      '<td>'+uc+'</td><td>'+(r.phone||'—')+'</td>'+
      '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
      '<td>'+(r.uid!==window.__myUid?'<button class="ghost" onclick="openResetPwd(\\''+r.uid+'\\',\\''+(r.phone||'')+'\\')">重置密码</button>':'—')+'</td>'+
      '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';"""
    count_a = s.count(old_row)
    if count_a:
        s = s.replace(old_row, new_row)

    # renderUsers 版本（缩进2空格）
    old_row2 = """    return '<tr>'+
    '<td class="mono" style="font-size:11px">'+r.uid+'</td><td>'+(r.phone||'—')+'</td>'+
    '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
    '<td>'+uc+'</td>'+
    '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';"""
    new_row2 = """    return '<tr>'+
    '<td>'+uc+'</td><td>'+(r.phone||'—')+'</td>'+
    '<td><span class="tag '+(r.status==='active'?'on':'off')+'">'+(r.status==='active'?'正常':'已停用')+'</span></td>'+
    '<td>'+(r.uid!==window.__myUid?'<button class="ghost" onclick="openResetPwd(\\''+r.uid+'\\',\\''+(r.phone||'')+'\\')">重置密码</button>':'—')+'</td>'+
    '<td>'+(r.uid!==window.__myUid?'<button class="'+(r.status==='active'?'danger':'ok')+'" onclick="setUser(\\''+r.uid+'\\',\\''+(r.status==='active'?'disabled':'active')+'\\')">'+(r.status==='active'?'停用':'恢复')+'</button>':'—')+'</td></tr>';"""
    count_b = s.count(old_row2)
    if count_b:
        s = s.replace(old_row2, new_row2)

    # 空表 colspan 5 保持不变（仍是5列）
    # 4) HTML：改密弹窗插到 confirmMask 之后
    anchor = '<div id="confirmMask">'
    idx = s.find(anchor)
    assert idx >= 0, path + ' confirmMask 未找到'
    # 找到 confirmMask 块结束（</div> 三层）— 简单起见插到 confirmMask 之前也可以
    s = s.replace(anchor, HTML + '\n' + anchor, 1)

    # 5) JS：插入到 askConfirm 定义之前
    js_anchor = 'let confirmResolve=null;'
    assert js_anchor in s, path + ' JS 锚点未找到'
    s = s.replace(js_anchor, JS + '\n' + js_anchor, 1)

    # 6) 演示版：静态行也要改成新列顺序（去UID，加改密按钮）
    if is_demo:
        import re
        def fix_row(m):
            role = m.group(1)
            uid = m.group(2)
            phone = m.group(3)
            status = m.group(4)   # 原第4格：角色tag -> 现在改动需重新构造
            rest = m.group(5)
            return m.group(0)  # 占位，静态行单独处理
        # 直接逐行替换（演示版4行）
        demo_rows = [
          ('<tr data-role="admin"><td class="mono" style="font-size:11px">2125831217419911168</td><td>17520087360</td><td><span class="tag on">正常</span></td><td><span class="mono">SK-ADMIN-2026</span> <span class="tag off" style="font-size:10px">推断</span></td><td>—</td></tr>',
           '<tr data-role="admin"><td><span class="mono">SK-ADMIN-2026</span> <span class="tag off" style="font-size:10px">推断</span></td><td>17520087360</td><td><span class="tag on">正常</span></td><td>—</td><td>—</td></tr>'),
          ('<tr data-role="user"><td class="mono" style="font-size:11px">2125910011223344556</td><td>13800136621</td><td><span class="tag on">正常</span></td><td><span class="mono">SK-USER-2601</span></td><td><button class="danger" type="button">停用</button></td></tr>',
           '<tr data-role="user"><td><span class="mono">SK-USER-2601</span></td><td>13800136621</td><td><span class="tag on">正常</span></td><td><button class="ghost" type="button">重置密码</button></td><td><button class="danger" type="button">停用</button></td></tr>'),
          ('<tr data-role="user"><td class="mono" style="font-size:11px">2125910099887766554</td><td>13900113388</td><td><span class="tag on">正常</span></td><td><span class="mono">SK-USER-2602</span></td><td><button class="danger" type="button">停用</button></td></tr>',
           '<tr data-role="user"><td><span class="mono">SK-USER-2602</span></td><td>13900113388</td><td><span class="tag on">正常</span></td><td><button class="ghost" type="button">重置密码</button></td><td><button class="danger" type="button">停用</button></td></tr>'),
          ('<tr data-role="user"><td class="mono" style="font-size:11px">2125900077665544332</td><td>18600119012</td><td><span class="tag off">已停用</span></td><td><span class="mono">SK-USER-2603</span></td><td><button class="ok" type="button">恢复</button></td></tr>',
           '<tr data-role="user"><td><span class="mono">SK-USER-2603</span></td><td>18600119012</td><td><span class="tag off">已停用</span></td><td><button class="ghost" type="button">重置密码</button></td><td><button class="ok" type="button">恢复</button></td></tr>'),
        ]
        for o,n in demo_rows:
            if o in s: s=s.replace(o,n,1)

    # 7) 绑定按钮事件（正式版）
    if not is_demo:
        old_bind = "$('confirmOk').onclick=()=>closeConfirm(true);$('confirmCancel').onclick=()=>closeConfirm(false);"
        new_bind = old_bind + "\n$('resetPwdCancel').onclick=closeResetPwd;$('resetPwdOk').onclick=doResetPwd;"
        assert old_bind in s, path + ' 绑定锚点未找到'
        s = s.replace(old_bind, new_bind, 1)

    io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    print('已更新:', path, '| applyRow:', count_a, 'renderRow:', count_b)

patch('publish/admin.html', False)
patch('data/admin-demo.html', True)
