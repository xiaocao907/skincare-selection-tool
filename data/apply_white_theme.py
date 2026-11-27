# -*- coding: utf-8 -*-
"""一次性换肤：看板 / 后台 / 说明文档 / 生成器登录框 → 白色明亮专业主题。
只改颜色，不动任何结构、文案、数据与脚本逻辑。"""
import re

ROOT = 'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46/'

# ---------- 看板主样式（overseas-selection-v15.html） ----------
BOARD_CSS = """
:root{--bg:#f4f6f9;--panel:#ffffff;--panel2:#f0f3f8;--line:#dfe4ec;--txt:#1f2733;--mut:#57606e;--dim:#8b95a5;
--red:#d92d20;--green:#087443;--amber:#a15c00;--blue:#1f5fd6;--purple:#6d28d9}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--txt);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;font-size:13px;line-height:1.5;padding:0 0 60px}
.wrap{max-width:1480px;margin:0 auto;padding:0 24px}
header{padding:28px 0 20px;border-bottom:1px solid var(--line);margin-bottom:20px}
h1{font-size:22px;font-weight:600;letter-spacing:.3px}
.sub{color:var(--mut);margin-top:8px;font-size:13px}
.badge{display:inline-block;padding:2px 9px;border-radius:20px;font-size:11px;font-weight:500;margin-left:8px;vertical-align:middle}
.b-green{background:rgba(8,116,67,.1);color:var(--green);border:1px solid rgba(8,116,67,.28)}
.b-amber{background:rgba(161,92,0,.1);color:var(--amber);border:1px solid rgba(161,92,0,.28)}
.b-red{background:rgba(217,45,32,.1);color:var(--red);border:1px solid rgba(217,45,32,.28)}
.b-blue{background:rgba(31,95,214,.1);color:var(--blue);border:1px solid rgba(31,95,214,.28)}
.b-purple{background:rgba(109,40,217,.1);color:var(--purple);border:1px solid rgba(109,40,217,.28)}
.statline{display:flex;gap:24px;flex-wrap:wrap;margin-top:16px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 18px;min-width:120px;box-shadow:0 1px 3px rgba(15,23,42,.05)}
.stat .n{font-size:20px;font-weight:600;color:var(--blue)}
.stat .l{color:var(--mut);font-size:11px;margin-top:3px}
.dataver{align-self:center;font-size:11px;color:var(--purple);border:1px solid rgba(109,40,217,.35);background:rgba(109,40,217,.07);border-radius:20px;padding:5px 12px;margin-left:6px}
.notice{background:rgba(31,95,214,.07);border:1px solid rgba(31,95,214,.25);border-radius:8px;padding:12px 16px;color:#1e40af;font-size:12px;margin:16px 0}
.notice b{color:#1e3a8a}
.tabs{display:flex;gap:6px;flex-wrap:wrap;margin:20px 0 16px;border-bottom:1px solid var(--line);padding-bottom:12px}
.tab{background:var(--panel);border:1px solid var(--line);color:var(--mut);padding:8px 14px;border-radius:8px;cursor:pointer;font-size:12.5px;transition:.15s}
.tab:hover{border-color:var(--dim);color:var(--txt)}
.tab.on{background:var(--blue);color:#fff;border-color:var(--blue)}
.judge{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--dim);border-radius:8px;padding:14px 18px;margin-bottom:18px;box-shadow:0 1px 3px rgba(15,23,42,.04)}
.judge.green{border-left-color:var(--green)}.judge.amber{border-left-color:var(--amber)}.judge.red{border-left-color:var(--red)}
.judge h2{font-size:15px;font-weight:600;margin-bottom:6px;display:flex;align-items:center;gap:10px}
.judge p{color:var(--mut);font-size:12.5px}
.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:14px}
.controls input,.controls select{background:var(--panel);border:1px solid #cfd8e6;color:var(--txt);padding:8px 12px;border-radius:8px;font-size:12.5px;outline:none}
.controls input:focus,.controls select:focus{border-color:var(--blue)}
.btn{background:var(--panel);border:1px solid var(--line);color:var(--txt);padding:8px 14px;border-radius:8px;cursor:pointer;font-size:12.5px}
.btn:hover{border-color:var(--blue);color:var(--blue)}
.grid2{display:grid;grid-template-columns:1fr 340px;gap:18px;align-items:start}
@media(max-width:1100px){.grid2{grid-template-columns:1fr}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;margin-bottom:16px;box-shadow:0 1px 3px rgba(15,23,42,.05)}
.card h3{font-size:13px;font-weight:600;margin-bottom:12px;color:var(--txt);display:flex;align-items:center;gap:8px}
.card h3 .hint{color:var(--dim);font-weight:400;font-size:11px}
table{width:100%;border-collapse:collapse;font-size:12px}
th{text-align:left;color:var(--mut);font-weight:500;padding:8px 6px;border-bottom:1px solid var(--line);white-space:nowrap;cursor:pointer;user-select:none}
th:hover{color:var(--blue)}
th .arrow{color:var(--blue);font-size:10px}
td{padding:9px 6px;border-bottom:1px solid rgba(95,105,120,.16);vertical-align:top}
tr:hover td{background:rgba(31,95,214,.04)}
.pname{color:var(--txt);line-height:1.35;display:block;max-width:320px}
.pmeta{color:var(--dim);font-size:10.5px;margin-top:3px}
a{color:var(--blue);text-decoration:none}
a:hover{text-decoration:underline}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.hi{color:var(--green);font-weight:500}
.tag{display:inline-block;padding:1px 6px;border-radius:4px;font-size:10px;margin:1px 2px 1px 0}
.t-up{background:rgba(8,116,67,.1);color:var(--green)}
.t-down{background:rgba(217,45,32,.1);color:var(--red)}
.t-stable{background:rgba(87,96,110,.1);color:var(--mut)}
.t-new{background:rgba(109,40,217,.1);color:var(--purple)}
.t-na{background:rgba(139,149,165,.12);color:var(--dim)}
.spark{display:inline-block;vertical-align:middle}
.brandrow{display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid rgba(95,105,120,.16);font-size:12px}
.brandrow:last-child{border:none}
.bar{height:4px;background:var(--panel2);border-radius:2px;margin-top:4px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--blue);border-radius:2px}
.kwrow{padding:7px 0;border-bottom:1px solid rgba(95,105,120,.16)}
.kwrow:last-child{border:none}
.kwtop{display:flex;justify-content:space-between;gap:8px}
.kwname{color:var(--txt)}
.kwsearch{color:var(--green);font-variant-numeric:tabular-nums;white-space:nowrap}
.kwmeta{color:var(--dim);font-size:10.5px;margin-top:2px}
.painth{display:flex;justify-content:space-between;align-items:center;padding:7px 0;font-size:12px}
.painbar{height:5px;background:var(--panel2);border-radius:3px;overflow:hidden;margin:3px 0 6px}
.painbar i{display:block;height:100%;background:var(--red)}
.quote{background:var(--panel2);border-radius:6px;padding:8px 10px;margin:6px 0;font-size:11.5px;color:#374151;border-left:2px solid var(--red)}
.quote .qm{color:var(--dim);font-size:10px;margin-top:4px}
details{margin:6px 0}
summary{cursor:pointer;color:var(--mut);font-size:12px;padding:4px 0}
summary:hover{color:var(--blue)}
.empty{color:var(--dim);padding:16px;text-align:center;font-size:12px}
.grouprow td{background:rgba(109,40,217,.06);border-bottom:1px solid rgba(109,40,217,.2);color:var(--purple);font-weight:600;cursor:pointer;font-size:12px;padding:10px 6px}
.grouprow:hover td{background:rgba(109,40,217,.11)}
.legend{font-size:11px;color:var(--dim);line-height:1.7}
.legend b{color:var(--mut)}
.pill{display:inline-block;background:var(--panel2);border:1px solid var(--line);border-radius:5px;padding:1px 7px;margin:2px;font-size:11px;color:var(--mut)}
/* ==== 全部商品视图：空分析卡默认折叠 ==== */
.foldhead{cursor:pointer;user-select:none}
.foldhead:hover{color:var(--blue)}
.foldhead .foldhint{color:var(--dim);font-weight:400;font-size:11px;margin-left:6px}
.foldhead .foldhint::after{content:'（点标题折叠）'}
.fcard.folded .foldhead .foldhint::after{content:'（已折叠·点标题展开，分析请切到具体品类）'}
.fcard.folded .foldbody{display:none}
#fcDataNote.folded .foldhead .foldhint::after{content:'（已折叠·点标题展开）'}
.pri{white-space:nowrap;font-variant-numeric:tabular-nums}
.pri .badge{font-size:10px;padding:1px 5px;margin-right:2px}
.pri .badge.dim{background:rgba(139,149,165,.12);color:var(--dim);border-color:rgba(139,149,165,.25)}
"""

# ---------- 说明文档主样式 ----------
GUIDE_CSS = """
:root{--bg:#f4f6f9;--panel:#ffffff;--panel2:#f0f3f8;--line:#dfe4ec;--txt:#1f2733;--mut:#57606e;--dim:#8b95a5;--red:#d92d20;--green:#087443;--amber:#a15c00;--blue:#1f5fd6;--purple:#6d28d9}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--txt);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;font-size:14px;line-height:1.75;padding:0 0 60px}
.wrap{max-width:1080px;margin:0 auto;padding:0 26px}
header{padding:34px 0 22px;border-bottom:1px solid var(--line);margin-bottom:26px}
h1{font-size:24px;font-weight:600;letter-spacing:.3px}
.sub{color:var(--mut);margin-top:8px;font-size:13px}
h2{font-size:17px;font-weight:600;margin:32px 0 14px;padding-left:11px;border-left:3px solid var(--purple)}
h3{font-size:14px;font-weight:600;color:var(--txt);margin:20px 0 8px}
p{color:#374151;margin:9px 0}
ul,ol{margin:9px 0 9px 22px;color:#374151}
li{margin:5px 0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:17px 20px;margin:14px 0;box-shadow:0 1px 3px rgba(15,23,42,.05)}
.note{background:rgba(31,95,214,.07);border:1px solid rgba(31,95,214,.25);border-radius:8px;padding:12px 16px;color:#1e40af;font-size:12.5px;margin:14px 0}
.warn{background:rgba(161,92,0,.07);border:1px solid rgba(161,92,0,.3);border-radius:8px;padding:12px 16px;color:#92400e;font-size:12.5px;margin:14px 0}
b,strong{color:var(--txt)}
code{background:var(--panel2);border:1px solid var(--line);border-radius:4px;padding:1px 6px;color:#6d28d9;font-size:12.5px;font-family:ui-monospace,Consolas,monospace}
table{width:100%;border-collapse:collapse;margin:10px 0;font-size:12.5px}
th{text-align:left;color:var(--mut);font-weight:500;padding:8px 10px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:8px 10px;border-bottom:1px solid rgba(95,105,120,.16);color:#374151;vertical-align:top}
.pill{display:inline-block;background:var(--panel2);border:1px solid var(--line);border-radius:5px;padding:1px 8px;margin:2px;font-size:11.5px;color:var(--mut)}
.pill-a{border-color:rgba(8,116,67,.4);color:var(--green)}
.pill-a2{border-color:rgba(161,92,0,.4);color:var(--amber)}
.step{display:flex;gap:12px;align-items:flex-start;margin:12px 0}
.step .n{flex:none;width:26px;height:26px;border-radius:50%;background:rgba(109,40,217,.1);border:1px solid rgba(109,40,217,.35);color:#6d28d9;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:600}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0}
.toc a{color:var(--blue);text-decoration:none;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:5px 11px;font-size:12px}
.toc a:hover{border-color:var(--blue)}
.small{font-size:12px;color:var(--dim)}
a{color:var(--blue)}
"""

# ---------- 后台管理样式 ----------
ADMIN_CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f4f6f9;color:#1f2733;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-size:14px}
.wrap{max-width:960px;margin:0 auto;padding:24px 18px 60px}
h1{font-size:20px;margin:0 0 4px}
.sub{color:#57606e;font-size:12px;margin-bottom:20px}
.card{background:#ffffff;border:1px solid #dfe4ec;border-radius:12px;padding:18px;margin-bottom:16px;box-shadow:0 1px 3px rgba(15,23,42,.05)}
.card h2{font-size:15px;margin:0 0 14px;color:#1f5fd6}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid #e5eaf1;vertical-align:top}
th{color:#57606e;font-weight:500;font-size:12px}
td .mono{font-family:ui-monospace,monospace;color:#a15c00}
.tag{display:inline-block;padding:2px 7px;border-radius:5px;font-size:11px}
.tag.admin{background:#dbeafe;color:#1e40af}.tag.user{background:#eef1f5;color:#475569}
.tag.on{background:#dcfce7;color:#087443}.tag.off{background:#fee2e2;color:#b91c1c}
button{background:#1f5fd6;color:#fff;border:0;border-radius:7px;padding:8px 13px;font-size:13px;cursor:pointer}
button:disabled{opacity:.5;cursor:not-allowed}
button.ghost{background:#eef1f5;color:#374151}
button.danger{background:#d92d20;color:#fff}
input,select{background:#ffffff;border:1px solid #cfd8e6;color:#1f2733;border-radius:7px;padding:8px 10px;font-size:13px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
.card-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;gap:12px}
.card-head h2{margin:0}
.head-actions{display:flex;gap:10px;align-items:center}
#confirmMask{position:fixed;inset:0;background:rgba(15,23,42,.4);z-index:99;display:none;align-items:center;justify-content:center}
#confirmMask .dlg{background:#ffffff;border:1px solid #dfe4ec;border-radius:12px;padding:22px;max-width:420px;width:90%;box-shadow:0 20px 60px rgba(15,23,42,.18)}
#confirmMask h3{margin:0 0 10px;color:#1f5fd6;font-size:15px}
#confirmMask .txt{color:#374151;font-size:13px;line-height:1.6}
#confirmMask .row{margin-top:18px;justify-content:flex-end}
.msg{font-size:12px;min-height:16px;margin-top:8px;color:#d92d20}.msg.ok{color:#087443}
#gate{max-width:420px;margin:80px auto}
#gate .box{background:#ffffff;border:1px solid #dfe4ec;border-radius:14px;padding:26px;box-shadow:0 12px 40px rgba(15,23,42,.1)}
#gate label{display:block;font-size:12px;color:#374151;margin:12px 0 5px}
#gate input{width:100%}
#gate button{width:100%;margin-top:16px;padding:11px}
.back{display:inline-block;color:#1f5fd6;text-decoration:none;font-size:12px;margin-bottom:14px}
.import-card{border-color:#d8c7f5}
.import-card h2{color:#6d28d9}
.filedrop{display:flex;flex-wrap:wrap;gap:10px;margin:8px 0}
.filedrop label{display:flex;flex-direction:column;gap:5px;font-size:12px;color:#57606e;flex:1;min-width:200px}
.filedrop input[type=file]{font-size:12px;padding:7px;background:#ffffff;border:1px dashed #b6c2d2;border-radius:7px}
.preview-wrap{max-height:420px;overflow:auto;border:1px solid #dfe4ec;border-radius:8px;margin-top:10px}
.preview-wrap table{font-size:12px}
.preview-wrap th{position:sticky;top:0;background:#f0f3f8;z-index:1}
.preview-wrap td{padding:6px 8px}
.preview-wrap .ck{width:auto}
.hintline{font-size:12px;color:#57606e;line-height:1.7}
.hintline b{color:#6d28d9}
.chip{display:inline-block;background:#eef2ff;color:#1f5fd6;border-radius:5px;padding:2px 7px;font-size:11px;margin:2px 4px 2px 0}
.stepbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:10px 0;font-size:12px;color:#57606e}
.stepbar b{color:#6d28d9}
"""

# ---------- 生成器注入的登录门禁样式 ----------
LOGIN_CSS = """
/* ==== 登录门禁 ==== */
#authGate{position:fixed;inset:0;z-index:9999;background:rgba(241,245,249,.95);backdrop-filter:blur(6px);display:flex;align-items:center;justify-content:center}
#authGate.hidden{display:none}
.authbox{width:min(420px,92vw);background:#ffffff;border:1px solid #dfe4ec;border-radius:14px;padding:26px 24px;box-shadow:0 20px 60px rgba(15,23,42,.14)}
.authbox h1{font-size:19px;margin:0 0 6px;color:#1f2733}
.authbox .sub{font-size:12px;color:#57606e;margin-bottom:20px;line-height:1.6}
.authbox label{display:block;font-size:12px;color:#374151;margin:12px 0 5px}
.authbox input{width:100%;box-sizing:border-box;background:#ffffff;border:1px solid #cfd8e6;color:#1f2733;border-radius:8px;padding:10px 12px;font-size:14px;outline:none}
.authbox input:focus{border-color:#1f5fd6}
.authbox button{width:100%;margin-top:16px;background:#1f5fd6;color:#fff;border:0;border-radius:8px;padding:11px;font-size:14px;font-weight:600;cursor:pointer}
.authbox button:disabled{opacity:.5;cursor:not-allowed}
.authbox .linkbtn{background:transparent;color:#1f5fd6;padding:6px;margin-top:8px;font-weight:400}
.authbox .msg{font-size:12px;margin-top:10px;min-height:16px;color:#d92d20}
.authbox .msg.ok{color:#087443}
.authbox .tabs{display:flex;gap:8px;margin-bottom:4px}
.authbox .tabs button{margin:0;background:#f0f3f8;color:#57606e;padding:8px;font-size:13px}
.authbox .tabs button.on{background:#1f5fd6;color:#fff}
.authbox .code-row{display:flex;gap:8px}
.authbox .code-row input{flex:1}
.authbox .code-row button{width:auto;margin:0;white-space:nowrap;padding:0 12px;background:#eef1f5;color:#374151;font-size:12px}
#appRoot.blurred{filter:blur(8px);pointer-events:none;user-select:none}
"""


def replace_style_block(path, new_css):
    s = open(path, encoding='utf-8').read()
    pat = re.compile(r'<style>.*?</style>', re.S)
    assert pat.search(s), '未找到 style 块: ' + path
    s2 = pat.sub('<style>\n' + new_css.strip() + '\n</style>', s, count=1)
    open(path, 'w', encoding='utf-8', newline='\n').write(s2)
    print('已换肤:', path)


replace_style_block(ROOT + 'overseas-selection-v15.html', BOARD_CSS)
replace_style_block(ROOT + 'publish/tool-guide-v15.html', GUIDE_CSS)
replace_style_block(ROOT + 'publish/admin.html', ADMIN_CSS)

# 生成器 login_css 整体替换
gpath = ROOT + 'data/generate_secure_app.py'
g = open(gpath, encoding='utf-8').read()
pat = re.compile(r'(login_css = """)(.*?)(""")', re.S)
assert pat.search(g), '未找到 login_css'
g = pat.sub(lambda m: m.group(1) + LOGIN_CSS + m.group(3), g, count=1)
open(gpath, 'w', encoding='utf-8', newline='\n').write(g)
print('已换肤:', gpath)

# 正文内联颜色残留（style 块已整体替换，这里只处理 body 里的 inline style）
for p, mapping in [
    (ROOT + 'overseas-selection-v15.html', {'#dcc9ff': '#6d28d9'}),
    (ROOT + 'publish/tool-guide-v15.html', {'#dcc9ff': '#6d28d9'}),
    (ROOT + 'publish/admin.html', {'color:#94a3b8': 'color:#57606e'}),
]:
    s = open(p, encoding='utf-8').read()
    for old, new in mapping.items():
        if old in s:
            s = s.replace(old, new)
            print('  内联修正 %s: %s -> %s' % (p.split('/')[-1], old, new))
    open(p, 'w', encoding='utf-8', newline='\n').write(s)

print('换肤完成')
