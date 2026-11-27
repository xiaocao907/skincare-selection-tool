# -*- coding: utf-8 -*-
"""账号头像菜单：显示完整手机号、删除旧密码改密、重置入口改名。"""
import io

# 每条：(说明, old, new, 是否需要命中)
RULES = [
    # 1) 菜单项改名：忘记密码 / 重置 -> 修改密码 / 忘记密码
    ("菜单项改名",
     '<button class="acctItem" id="acctForgotPwd" type="button">忘记密码 / 重置</button>',
     '<button class="acctItem" id="acctForgotPwd" type="button">修改密码 / 忘记密码</button>'),
    # 2) 删除"修改密码"菜单项
    ("删除改密菜单项",
     '    <button class="acctItem" id="acctChangePwd" type="button">修改密码</button>\n',
     ''),
    # 3) 当前账号显示完整登录手机号（不再脱敏）
    ("显示完整手机号",
     "if(v)v.textContent=ph?acctMaskPhone(ph):'已登录账号';",
     "if(v)v.textContent=ph||'已登录账号';"),
    # 4) 删除脱敏函数
    ("删除脱敏函数",
     "function acctMaskPhone(p){p=String(p||'');return p.length===11?(p.slice(0,3)+'****'+p.slice(7)):p;}\n",
     ''),
    # 5) 删除 cpCancel 绑定
    ("删除cpCancel",
     "  const cpCancel=document.getElementById('cpCancel');if(cpCancel)cpCancel.onclick=()=>{acctDlg('acctDlgChange',false);acctMsg('cpMsg','');};\n",
     ''),
    # 6) 删除 cpSubmit 整块
    ("删除cpSubmit逻辑",
     """  const cpSubmit=document.getElementById('cpSubmit');
  if(cpSubmit)cpSubmit.onclick=async()=>{
    const oldP=document.getElementById('cpOld').value;
    const newP=document.getElementById('cpNew').value;
    const newP2=document.getElementById('cpNew2').value;
    if(!oldP){acctMsg('cpMsg','请输入当前密码');return;}
    if(!acctValidPwd(newP)){acctMsg('cpMsg','新密码至少 6 位');return;}
    if(newP!==newP2){acctMsg('cpMsg','两次输入的新密码不一致');return;}
    cpSubmit.disabled=true;acctMsg('cpMsg','正在修改…');
    try{
      const r=await cloud.auth.resetPasswordForOld({oldPassword:oldP,newPassword:newP});
      if(r&&r.error){acctMsg('cpMsg','修改失败：'+(r.error.message||'当前密码不正确或网络错误'));cpSubmit.disabled=false;return;}
      acctMsg('cpMsg','密码修改成功',true);
      document.getElementById('cpOld').value='';document.getElementById('cpNew').value='';document.getElementById('cpNew2').value='';
      setTimeout(()=>{acctDlg('acctDlgChange',false);acctMsg('cpMsg','');},1200);
    }catch(err){acctMsg('cpMsg','修改失败：'+(err.message||'网络错误'));}
    cpSubmit.disabled=false;
  };

""",
     ''),
    # 7) 删除 chPwd 绑定
    ("删除改密入口绑定",
     "  const chPwd=document.getElementById('acctChangePwd');if(chPwd)chPwd.onclick=()=>{acctToggleMenu(false);acctMsg('cpMsg','');acctDlg('acctDlgChange',true);};\n",
     ''),
    # 8) 删除整个"修改密码"弹窗
    ("删除改密弹窗",
     """<div class="acctDlg" id="acctDlgChange">
  <div class="box">
    <h3>修改密码</h3>
    <div class="dsub">需验证当前密码后设置新密码（至少 6 位）。</div>
    <label>当前密码</label>
    <input id="cpOld" type="password" autocomplete="current-password" placeholder="请输入当前密码">
    <label>新密码</label>
    <input id="cpNew" type="password" autocomplete="new-password" placeholder="至少 6 位">
    <label>确认新密码</label>
    <input id="cpNew2" type="password" autocomplete="new-password" placeholder="再次输入新密码">
    <div class="msg" id="cpMsg"></div>
    <div class="row"><button class="cancel" id="cpCancel" type="button">取消</button><button class="primary" id="cpSubmit" type="button">确认修改</button></div>
  </div>
</div>
""",
     ''),
    # 9) 重置弹窗标题同步为新名称
    ("重置弹窗标题改名",
     '<h3>重置密码</h3>',
     '<h3>修改密码 / 忘记密码</h3>'),
]

FILES = [
    'data/account_module_html.txt',
    'data/account_module_js.txt',
    'data/generate_secure_app.py',
    'publish/admin.html',
    'data/admin-demo.html',
]

for path in FILES:
    s = io.open(path, encoding='utf-8').read()
    orig = s
    applied = []
    for name, old, new in RULES:
        if old in s:
            s = s.replace(old, new)
            applied.append(name)
    if s != orig:
        io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    print(path, '->', ', '.join(applied) if applied else '（无命中）')

# 校验：所有文件不应再有旧改密残留
print('\n=== 残留校验 ===')
for path in FILES + ['publish/index.html']:
    s = io.open(path, encoding='utf-8').read()
    leftovers = [k for k in ['acctChangePwd', 'acctDlgChange', 'cpOld', 'cpSubmit', 'acctMaskPhone'] if k in s]
    print(path, '->', '干净' if not leftovers else ('残留: ' + ', '.join(leftovers)))
