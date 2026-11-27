# -*- coding: utf-8 -*-
"""为前端生成器与后台页面注入账号管理头像模块。"""
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

css = io.open(os.path.join(ROOT, 'data/account_module_css.txt'), encoding='utf-8').read()
html = io.open(os.path.join(ROOT, 'data/account_module_html.txt'), encoding='utf-8').read()
js = io.open(os.path.join(ROOT, 'data/account_module_js.txt'), encoding='utf-8').read()

# ============ 1. 前端：改生成器 ============
gen = os.path.join(ROOT, 'data/generate_secure_app.py')
s = io.open(gen, encoding='utf-8').read()

# 1a) CSS 注入到 login_css 末尾（在 #appRoot.blurred 之后、三引号结束前）
anchor = "#appRoot.blurred{filter:blur(8px);pointer-events:none;user-select:none}\n\"\"\""
assert anchor in s, '生成器CSS锚点未找到'
s = s.replace(anchor, "#appRoot.blurred{filter:blur(8px);pointer-events:none;user-select:none}\n" + css + "\"\"\"", 1)

# 1b) HTML 注入到 auth_html 内（在 authGate 结束 </div> 之后的三引号前）
anchor = "    <div class=\"msg\" id=\"authMsg\"></div>\n  </div>\n</div>\n\"\"\""
assert anchor in s, '生成器HTML锚点未找到'
s = s.replace(anchor, "    <div class=\"msg\" id=\"authMsg\"></div>\n  </div>\n</div>\n" + html + "\"\"\"", 1)

# 1c) JS 注入到 auth_js 内（bootstrap 函数之前）
anchor = "async function bootstrap(){\n  try{\n    await initCloud();bindAuth();"
assert anchor in s, '生成器JS锚点未找到'
s = s.replace(anchor, js + "\nasync function bootstrap(){\n  try{\n    await initCloud();bindAuth();", 1)

# 1d) 登录成功后初始化头像菜单：bootstrap 的 else 分支
anchor = "else{document.getElementById('authLogout').style.display='';}"
assert anchor in s, '生成器bootstrap else锚点未找到'
s = s.replace(anchor, "else{document.getElementById('authLogout').style.display='';initAccountMenu();}", 1)

io.open(gen, 'w', encoding='utf-8', newline='\n').write(s)
print('生成器已注入账号头像模块')

# ============ 2. 后台 admin.html ============
adm = os.path.join(ROOT, 'publish/admin.html')
a = io.open(adm, encoding='utf-8').read()

# 2a) CSS 注入到 </style> 前
anchor = "</style></head><body>"
assert anchor in a, '后台CSS锚点未找到'
a = a.replace(anchor, css + "\n</style></head><body>", 1)

# 2b) HTML 注入到 <body> 后（gate 之前）
anchor = "<body>\n<div id=\"gateChecking\">"
assert anchor in a, '后台body锚点未找到'
a = a.replace(anchor, "<body>\n" + html + "\n<div id=\"gateChecking\">", 1)

# 2c) JS：注入 logout + 账号模块，放到 script 内 const $ 定义之后
anchor = "const msg=(id,t,ok)=>{const e=$(id);if(e){e.textContent=t||'';e.className='msg'+(ok?' ok':'');}};"
assert anchor in a, '后台script锚点未找到'
# 后端 logout：signOut + 回登录页
backend_logout = """
async function logout(){
  try{await cloud.auth.signOut();}catch(_){}
  isAdmin=false;
  $('gate').style.display='';$('panel').style.display='';
  const w=document.getElementById('acctWrap');if(w)w.style.display='none';
  msg('gmsg','已退出登录',true);
}
"""
a = a.replace(anchor, anchor + "\n" + backend_logout + js, 1)

# 2d) 头像模块 acctCurrentPhone 优先读 window.__myPhone（后台无 session 变量）
a = a.replace("function acctCurrentPhone(){\n  try{", "function acctCurrentPhone(){\n  try{if(window.__myPhone)return window.__myPhone;}catch(_){}\n  try{", 1)

# 2e) checkAdmin 成功后存手机号并显示头像
anchor = "window.__myUid=s.user.id;$('gate').style.display='none';$('panel').style.display='';$('gateChecking').className='hidden';$('who').textContent=(s.user.phone||s.user.id||'管理员');"
assert anchor in a, '后台checkAdmin锚点未找到'
a = a.replace(anchor, "window.__myUid=s.user.id;window.__myPhone=(s.user.phone||'').replace(/\\D/g,'');$('gate').style.display='none';$('panel').style.display='';$('gateChecking').className='hidden';$('who').textContent=(s.user.phone||s.user.id||'管理员');try{initAccountMenu();}catch(_){}", 1)

io.open(adm, 'w', encoding='utf-8', newline='\n').write(a)
print('后台 admin.html 已注入账号头像模块')

# ============ 3. 同步演示版（供本地查看）============
demo = os.path.join(ROOT, 'data/admin-demo.html')
if os.path.exists(demo):
    d = io.open(demo, encoding='utf-8').read()
    if 'id="acctWrap"' not in d:
        # CSS
        d = d.replace("</style></head><body>", css + "\n</style></head><body>", 1)
        # HTML
        d = d.replace("<body>\n<div id=\"gateChecking\"", "<body>\n" + html + "\n<div id=\"gateChecking\">", 1)
        # JS（演示版直接显示头像）
        d = d.replace("const msg=(id,t,ok)=>{const e=$(id);if(e){e.textContent=t||'';e.className='msg'+(ok?' ok':'');}};",
                      "const msg=(id,t,ok)=>{const e=$(id);if(e){e.textContent=t||'';e.className='msg'+(ok?' ok':'');}};\n" + backend_logout + js, 1)
        d = d.replace("function acctCurrentPhone(){\n  try{", "function acctCurrentPhone(){\n  try{if(window.__myPhone)return window.__myPhone;}catch(_){}\n  try{", 1)
        # 演示版面板默认显示，头像默认展示
        d = d.replace("initAccountMenu();", "window.__myPhone='17520087360';initAccountMenu();", 1) if 'initAccountMenu();' in d else d
        # 演示版：在 </body> 前强制显示并初始化
        d = d.replace("</body>", "<script>window.__myPhone='17520087360';try{initAccountMenu();}catch(e){}</script>\n</body>", 1)
        io.open(demo, 'w', encoding='utf-8', newline='\n').write(d)
        print('演示版 admin-demo.html 已同步')
