# -*- coding: utf-8 -*-
"""登录态记忆：已登录时刷新/前后台切换不再闪出登录框。
方案：门禁 DOM 初始隐藏 + 显示"正在验证"占位，异步检查会话后再决定显示内容还是登录框。
同时覆盖前端生成器（重生成 index.html）与后台 admin.html。"""
import io

ROOT = 'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46/'

# ============ 前端生成器 ============
g = ROOT + 'data/generate_secure_app.py'
s = io.open(g, encoding='utf-8').read()

# 1) CSS：给 authGate 初始隐藏，加验证中提示样式
old = "#authGate{position:fixed;inset:0;z-index:9999;background:rgba(241,245,249,.95);backdrop-filter:blur(6px);display:flex;align-items:center;justify-content:center}\n#authGate.hidden{display:none}"
new = ("#authGate{position:fixed;inset:0;z-index:9999;background:rgba(241,245,249,.95);backdrop-filter:blur(6px);display:flex;align-items:center;justify-content:center}\n"
       "#authGate.hidden{display:none}\n"
       "#authChecking{position:fixed;inset:0;z-index:10000;background:#f4f6f9;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:14px;color:#57606e;font-size:13px}\n"
       "#authChecking.hidden{display:none}\n"
       ".spin{width:26px;height:26px;border:3px solid #dfe4ec;border-top-color:#1f5fd6;border-radius:50%;animation:spin .8s linear infinite}\n"
       "@keyframes spin{to{transform:rotate(360deg)}}")
assert old in s, '生成器: 未找到 authGate CSS'
s = s.replace(old, new, 1)

# 2) DOM：authGate 初始为 hidden，前面加验证中占位
old = '<div id="authGate">\n  <div class="authbox">'
new = ('<div id="authChecking"><div class="spin"></div><div>正在验证登录状态…</div></div>\n'
       '<div id="authGate" class="hidden">\n  <div class="authbox">')
assert old in s, '生成器: 未找到 authGate DOM'
s = s.replace(old, new, 1)

# 3) 前端 appRoot 初始也隐藏，避免登录态未确认前明文内容闪现
old = "src2 = src2[:wrap_start] + '<div id=\"appRoot\">' + src2[wrap_start:script_pos] + '</div>\\n' + src2[script_pos:]"
new = "src2 = src2[:wrap_start] + '<div id=\"appRoot\" class=\"hidden\">' + src2[wrap_start:script_pos] + '</div>\\n' + src2[script_pos:]"
assert old in s, '生成器: 未找到 appRoot 包装'
s = s.replace(old, new, 1)

# 4) showGate：同步切换 authChecking 显示
old = "function showGate(show){const g=document.getElementById('authGate');const r=document.getElementById('appRoot');if(g)g.className=show?'':'hidden';if(r)r.className=show?'blurred':'';}"
new = ("function showGate(show){const g=document.getElementById('authGate');const r=document.getElementById('appRoot');const c=document.getElementById('authChecking');"
       "if(g)g.className=show?'':'hidden';if(r){r.className=show?'blurred':'';r.style.display=show?'':'none';}if(c)c.className='hidden';}")
assert old in s, '生成器: 未找到 showGate'
s = s.replace(old, new, 1)

# 5) bootstrap catch 分支也确保隐藏验证中占位（showGate 已处理，但初始化异常前段需兜底）
io.open(g, 'w', encoding='utf-8', newline='\n').write(s)
print('生成器已更新:', g)

# ============ 后台 admin.html ============
a = ROOT + 'publish/admin.html'
s = io.open(a, encoding='utf-8').read()

# 1) CSS：新增验证中占位样式
old = '.msg{font-size:12px;min-height:16px;margin-top:8px;color:#d92d20}.msg.ok{color:#087443}'
new = ('.msg{font-size:12px;min-height:16px;margin-top:8px;color:#d92d20}.msg.ok{color:#087443}\n'
       '#gateChecking{position:fixed;inset:0;z-index:200;background:#f4f6f9;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:14px;color:#57606e;font-size:13px}\n'
       '#gateChecking.hidden{display:none}\n'
       '.spin{width:26px;height:26px;border:3px solid #dfe4ec;border-top-color:#1f5fd6;border-radius:50%;animation:spin .8s linear infinite}\n'
       '@keyframes spin{to{transform:rotate(360deg)}}')
assert old in s, '后台: 未找到 .msg CSS'
s = s.replace(old, new, 1)

# 2) DOM：gate 初始隐藏，加验证中占位；panel 继续隐藏
old = '<div id="gate"><div class="box">'
new = ('<div id="gateChecking"><div class="spin"></div><div>正在验证登录状态…</div></div>\n'
       '<div id="gate" style="display:none"><div class="box">')
assert old in s, '后台: 未找到 gate DOM'
s = s.replace(old, new, 1)

# 3) checkAdmin：显示面板时隐藏验证占位；显示登录框时也隐藏
old = ("if(isAdmin){window.__myUid=s.user.id;$('gate').style.display='none';$('panel').style.display='';$('who').textContent=(s.user.phone||s.user.id||'管理员');await loadAll();loadCurrentDataset().catch(()=>{$('dsInfo').textContent='读取失败';});}\n"
       "  else{$('gate').style.display='';$('panel').style.display='none';msg('gmsg','此账号不是管理员，无法进入后台');}")
new = ("if(isAdmin){window.__myUid=s.user.id;$('gate').style.display='none';$('panel').style.display='';$('gateChecking').className='hidden';$('who').textContent=(s.user.phone||s.user.id||'管理员');await loadAll();loadCurrentDataset().catch(()=>{$('dsInfo').textContent='读取失败';});}\n"
       "  else{$('gate').style.display='';$('panel').style.display='none';$('gateChecking').className='hidden';msg('gmsg','此账号不是管理员，无法进入后台');}")
assert old in s, '后台: 未找到 checkAdmin 分支'
s = s.replace(old, new, 1)

# 4) init 的 else（无会话）分支隐藏验证占位
old = "if(s){await checkAdmin(s);}else{$('gate').style.display='';$('panel').style.display='none';}"
new = "if(s){await checkAdmin(s);}else{$('gate').style.display='';$('panel').style.display='none';$('gateChecking').className='hidden';}"
assert old in s, '后台: 未找到 init 无会话分支'
s = s.replace(old, new, 1)

# 5) 初始化异常兜底：catch 里隐藏验证占位并显示登录框
old = "init().catch(e=>msg('gmsg',e.message||'初始化失败'));"
new = "init().catch(e=>{const c=document.getElementById('gateChecking');if(c)c.className='hidden';document.getElementById('gate').style.display='';msg('gmsg',e.message||'初始化失败');});"
assert old in s, '后台: 未找到 init catch'
s = s.replace(old, new, 1)

io.open(a, 'w', encoding='utf-8', newline='\n').write(s)
print('后台已更新:', a)
print('全部完成')
