# -*- coding: utf-8 -*-
"""V11 -> V12: 加入「我的供货利润」可填写/可测算面板。
参数由用户填写并存 localStorage；测算值明确标注为用户假设，不与卖家精灵估算混同。
"""
import re, io, os

BASE = r'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46'
SRC = os.path.join(BASE, 'overseas-selection-v11.html')
OUT = os.path.join(BASE, 'overseas-selection-v12.html')

s = io.open(SRC, encoding='utf-8').read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, 'replace count mismatch (%d!=%d): %s' % (n, cnt, old[:90])
    s = s.replace(old, new)

# ---------- 1. 标题 / 徽标 / 副标题 ----------
rep('<title>跨境护肤品选品决策看板 V11</title>', '<title>跨境护肤品选品决策看板 V12</title>')
rep('<span class="badge b-green">V11 精华液重建+真实详情页</span>',
    '<span class="badge b-purple">V12 我的供货利润测算版</span>')
rep(' <div class="sub">8 大品类 · 严格同剂型过滤 + ASIN 去重 · 精华液 58 款(新表重建+10款真实详情) · 卖家精灵估算值 + 27 月历史趋势 + 关键词搜索量 · 数据截至 2026-11</div>',
    ' <div class="sub">8 大品类 · 严格同剂型过滤 + ASIN 去重 · 精华液 58 款 · 卖家精灵估算值 + 27 月历史趋势 + 关键词搜索量 + <b style="color:var(--purple)">我的供货利润(可填参数测算)</b> · 数据截至 2026-11</div>')

# b-purple 样式
rep('.b-blue{background:rgba(91,156,248,.15);color:var(--blue);border:1px solid rgba(91,156,248,.3)}',
    '.b-blue{background:rgba(91,156,248,.15);color:var(--blue);border:1px solid rgba(91,156,248,.3)}\n'
    '.b-purple{background:rgba(167,124,240,.15);color:var(--purple);border:1px solid rgba(167,124,240,.3)}')

# ---------- 2. 新增 CSS ----------
CSS = '''
/* ==== V12 我的供货利润测算 ==== */
.pfcard{background:linear-gradient(135deg,rgba(167,124,240,.08),rgba(24,27,33,1) 55%);border:1px solid rgba(167,124,240,.32)}
.pfcard h3 .hint{color:var(--purple)}
.pfnote{font-size:11.5px;color:#c3b6dc;background:rgba(167,124,240,.07);border:1px solid rgba(167,124,240,.18);border-radius:7px;padding:9px 11px;margin-bottom:12px;line-height:1.7}
.pfnote b{color:#e0d3ff}
.pfgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.pfitem label{display:block;color:var(--mut);font-size:11px;margin-bottom:4px}
.pfitem input,.pfitem select{width:100%;background:var(--panel2);border:1px solid var(--line);color:var(--txt);padding:7px 9px;border-radius:6px;font-size:12.5px;outline:none;font-variant-numeric:tabular-nums}
.pfitem input:focus,.pfitem select:focus{border-color:var(--purple)}
.pfitem input::placeholder{color:var(--dim)}
.pfsec{color:var(--txt);font-size:12px;font-weight:600;margin:14px 0 8px;padding-top:12px;border-top:1px solid var(--line)}
.pfsec:first-of-type{border-top:none;margin-top:0;padding-top:0}
.pfbtnrow{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:14px}
.btn-pf{background:rgba(167,124,240,.14);border-color:rgba(167,124,240,.4);color:#dcc9ff}
.btn-pf:hover{border-color:var(--purple)}
.pfmsg{color:var(--dim);font-size:11px;margin-left:4px}
.selfval{color:var(--purple);font-weight:600}
.selfhint{color:var(--dim);font-size:10px}
.selfedit{width:64px;background:var(--panel2);border:1px solid rgba(167,124,240,.35);color:var(--purple);border-radius:5px;padding:4px 6px;font-size:11.5px;text-align:right;outline:none;font-variant-numeric:tabular-nums}
.selfedit:focus{border-color:var(--purple)}
.selfedit::placeholder{color:var(--dim)}
'''
rep('</style></head><body>', CSS + '</style></head><body>')

# ---------- 3. 通知栏补充 ----------
rep('<b>无 1688 询盘数据，按现有卖家精灵数据做相对比较，不做“海外热度×国内询盘”交叉判断。</b>',
    '<b>无 1688 询盘数据，按现有卖家精灵数据做相对比较，不做“海外热度×国内询盘”交叉判断。</b>'
    '<b style="color:#dcc9ff">V12 新增「我的供货利润」：</b>原「毛利率」为卖家精灵对竞品的算法估算，并非你的利润；'
    '新面板中的供货利润由<b>你填写的费率与单位成本</b>按 Amazon 售价倒推测算，属“用户假设测算”，未填时留空，不与 A / A- 级证据混同。')

# ---------- 4. 插入面板 HTML（放在 controls 之后、grid2 之前） ----------
PANEL = '''<div class="card pfcard" id="pfPanel">
  <h3>我的供货利润测算 <span class="hint">填写你的成本与费率 · 自动按每个商品售价倒推 · 留空则不显示</span></h3>
  <div class="pfnote">
    <b>测算口径（工厂视角 · 供货给跨境卖家）：</b><br>
    ① 供货价上限 = Amazon 售价 ×(1 − 平台佣金 − 广告费 − 头程/关税 − 卖家目标利润) − FBA 运费；<br>
    ② 我的毛利 = 供货价上限 − 我的单位成本；③ 我的毛利率 = 我的毛利 ÷ 供货价上限。<br>
    <b>这些费率是你自己的经营假设，不是实测数据，也不会被当作事实。</b>“竞品毛利率”列仍是卖家精灵对竞品的估算（A-），两者分开显示。
  </div>
  <div class="pfsec">A. 卖家端费用率（用于从售价倒推供货价上限，全部可改）</div>
  <div class="pfgrid" id="pfRateGrid"></div>
  <div class="pfsec">B. 我的单位成本（USD / 件，按品类填；留空则该品类不测算）</div>
  <div class="pfgrid" id="pfCostGrid"></div>
  <div class="pfbtnrow">
    <button class="btn btn-pf" id="pfSave">保存设置</button>
    <button class="btn" id="pfExport">导出参数 JSON</button>
    <button class="btn" id="pfImportBtn">导入参数 JSON</button>
    <input type="file" id="pfImportFile" accept=".json,application/json" style="display:none">
    <button class="btn" id="pfResetRow">清空当前品类成本</button>
    <button class="btn" id="pfResetAll">全部重置</button>
    <span class="pfmsg" id="pfMsg"></span>
  </div>
</div>
'''
rep('<div class="grid2">\n  <div class="card">\n    <h3>竞品与销量', PANEL + '<div class="grid2">\n  <div class="card">\n    <h3>竞品与销量')

# ---------- 5. 表格表头增加两列 ----------
rep('        <th data-k="margin">毛利率</th>\n        <th data-k="trend">趋势(近12月)</th>',
    '        <th data-k="margin" title="卖家精灵对竞品的算法估算，非实测">竞品毛利率(估)</th>\n'
    '        <th data-k="myMargin" title="基于你填写的参数测算，非实测">我的供货毛利率</th>\n'
    '        <th data-k="supplyCap" title="从Amazon售价倒推的供货价上限">供货价上限</th>\n'
    '        <th data-k="trend">趋势(近12月)</th>')

# ---------- 6. JS：参数状态与函数（插在 state 之后） ----------
JS_STATE = '''
// ==== V12 我的供货利润参数 ====
const PF_KEY='wb_selection_profit_v12';
const PF_DEFAULT={
  comm:0.15, ad:0.10, log:0.12, seller:0.15, fbaDefault:5.0,
  costs:{}, manual:{}
};
const RATE_FIELDS=[
  ['comm','平台佣金率 (%)',15,'卖家交给 Amazon 的佣金比例'],
  ['ad','广告费率 (%)',10,'PPC / 站内广告占售价比例'],
  ['log','头程+关税率 (%)',12,'物流头程与进口关税占售价比例'],
  ['seller','卖家目标净利率 (%)',15,'留给跨境卖家的利润，越低你可拿的供货价越高'],
  ['fbaDefault','FBA费缺省值 ($)',5,'当商品无实测 FBA 费时使用；有实测则优先用实测']
];
const COST_FIELDS=[['depilatory','脱毛膏'],['porestrip','去黑头鼻贴'],['bodylotion','身体乳'],['waxstrip','脱毛贴'],['serum','面部精华液'],['cleanser','洁面乳'],['toner','爽肤水'],['lipmask','唇膜']];
function pfLoad(){
  try{ const raw=localStorage.getItem(PF_KEY); if(raw){ const o=JSON.parse(raw);
    return {comm:numOr(o.comm,PF_DEFAULT.comm),ad:numOr(o.ad,PF_DEFAULT.ad),log:numOr(o.log,PF_DEFAULT.log),
      seller:numOr(o.seller,PF_DEFAULT.seller),fbaDefault:numOr(o.fbaDefault,PF_DEFAULT.fbaDefault),
      costs:(o.costs&&typeof o.costs==='object')?o.costs:{}, manual:(o.manual&&typeof o.manual==='object')?o.manual:{}};
  }}catch(e){}
  return JSON.parse(JSON.stringify(PF_DEFAULT));
}
function numOr(v,d){ return (typeof v==='number'&&isFinite(v))?v:d; }
let PF=pfLoad();
function pfSave(){ try{ localStorage.setItem(PF_KEY,JSON.stringify(PF)); return true;}catch(e){return false;} }
function pfMsg(t){ const e=document.getElementById('pfMsg'); if(e){ e.textContent=t; setTimeout(()=>{if(e.textContent===t)e.textContent='';},3500);} }
function pfRenderInputs(){
  const rg=document.getElementById('pfRateGrid');
  if(rg) rg.innerHTML=RATE_FIELDS.map(f=>'<div class="pfitem"><label title="'+f[3]+'">'+f[1]+'</label><input type="number" step="0.5" min="0" data-rate="'+f[0]+'" value="'+(f[0]==='fbaDefault'?PF[f[0]]:(PF[f[0]]*100).toFixed(1))+'"></div>').join('');
  const cg=document.getElementById('pfCostGrid');
  if(cg) cg.innerHTML=COST_FIELDS.map(f=>'<div class="pfitem"><label>'+f[1]+'</label><input type="number" step="0.01" min="0" placeholder="未填" data-cost="'+f[0]+'" value="'+(PF.costs[f[0]]!==undefined?PF.costs[f[0]]:'')+'"></div>').join('');
  if(rg) rg.querySelectorAll('input').forEach(i=>{ i.onchange=()=>{
    const k=i.dataset.rate, v=Number(i.value); if(!isFinite(v)||v<0){pfMsg('请输入不小于 0 的数字');pfRenderInputs();return;}
    PF[k]=(k==='fbaDefault')?v:v/100; pfSave(); pfMsg('已保存，表格已重算'); renderTable();
  };});
  if(cg) cg.querySelectorAll('input').forEach(i=>{ i.onchange=()=>{
    const k=i.dataset.cost, t=i.value.trim();
    if(t===''){ delete PF.costs[k]; }
    else { const v=Number(t); if(!isFinite(v)||v<0){pfMsg('成本不能为负');pfRenderInputs();return;} PF.costs[k]=v; }
    pfSave(); pfMsg('已保存，表格已重算'); renderTable();
  };});
}
function supplyCap(x){
  if(x.price===null||x.price===undefined||x.price==='') return null;
  const fee=PF.comm+PF.ad+PF.log+PF.seller;
  if(fee>=1) return null;
  const fba=(x.fba!==null&&x.fba!==undefined&&x.fba!=='')?x.fba:PF.fbaDefault;
  const cap=x.price*(1-fee)-fba;
  return cap>0?cap:null;
}
function myMargin(x){
  const mk=PF.manual[x.asin];
  if(typeof mk==='number') return {v:mk,src:'manual'};
  const cap=supplyCap(x), cost=PF.costs[state.cat];
  if(cap===null) return {v:null,src:'nocap'};
  if(cost===undefined) return {v:null,src:'auto'};
  return {v:(cap-cost)/cap,src:'auto'};
}
function pfBindButtons(){
  const save=document.getElementById('pfSave');
  if(save) save.onclick=()=>{ pfSave()?pfMsg('设置已保存在本机浏览器'):pfMsg('保存失败：浏览器禁用了本地存储'); };
  const exp=document.getElementById('pfExport');
  if(exp) exp.onclick=()=>{
    const blob=new Blob([JSON.stringify(PF,null,2)],{type:'application/json'});
    const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='选品利润参数-v12.json'; a.click();
    pfMsg('已导出参数文件');
  };
  const impBtn=document.getElementById('pfImportBtn'), impFile=document.getElementById('pfImportFile');
  if(impBtn&&impFile){ impBtn.onclick=()=>impFile.click();
    impFile.onchange=e=>{ const f=e.target.files[0]; if(!f)return; const r=new FileReader();
      r.onload=()=>{ try{ const o=JSON.parse(r.result);
        PF={comm:numOr(o.comm,PF_DEFAULT.comm),ad:numOr(o.ad,PF_DEFAULT.ad),log:numOr(o.log,PF_DEFAULT.log),
          seller:numOr(o.seller,PF_DEFAULT.seller),fbaDefault:numOr(o.fbaDefault,PF_DEFAULT.fbaDefault),
          costs:(o.costs&&typeof o.costs==='object')?o.costs:{},manual:(o.manual&&typeof o.manual==='object')?o.manual:{}};
        pfSave(); pfRenderInputs(); renderTable(); pfMsg('参数已导入并生效');
      }catch(err){ pfMsg('导入失败：文件格式不正确'); } };
      r.readAsText(f); e.target.value='';
    };
  }
  const rr=document.getElementById('pfResetRow');
  if(rr) rr.onclick=()=>{ delete PF.costs[state.cat]; Object.keys(PF.manual).forEach(a=>{
    const it=DATA[state.cat].items.find(z=>z.asin===a); if(it) delete PF.manual[a];
  }); pfSave(); pfRenderInputs(); renderTable(); pfMsg('已清空 '+LABEL[state.cat]+' 的成本与手填值'); };
  const ra=document.getElementById('pfResetAll');
  if(ra) ra.onclick=()=>{ if(!confirm('确定清空全部利润参数与手填值？'))return;
    PF=JSON.parse(JSON.stringify(PF_DEFAULT)); pfSave(); pfRenderInputs(); renderTable(); pfMsg('已全部重置'); };
}
function setManualMargin(el){
  const asin=el.dataset.asin, t=el.value.trim();
  if(t===''){ delete PF.manual[asin]; }
  else { const v=Number(t); if(!isFinite(v)||v<-99||v>99){ pfMsg('手填毛利率需在 -99 ~ 99 之间'); pfRenderTableValuesOnly(); return; } PF.manual[asin]=v/100; }
  pfSave(); renderTable();
}
function pfRenderTableValuesOnly(){ renderTable(); }
'''
rep("let state = {cat:'depilatory', sort:'sales', desc:true, q:'', trend:''};",
    "let state = {cat:'depilatory', sort:'sales', desc:true, q:'', trend:''};\n" + JS_STATE)

# ---------- 7. renderTable 增加两列 ----------
OLD_ROW = """    '<td class="num">'+(x.margin!==null?pct(x.margin):'—')+'</td>'+
    '<td>'+trendTag(x.trend)+' '+spark(x.trend&&x.trend.pts)+'</td>'+
  '</tr>').join(''):'<tr><td colspan="8" class="empty">没有符合条件的商品</td></tr>';"""
NEW_ROW = """    '<td class="num">'+(x.margin!==null?pct(x.margin):'—')+'</td>'+
    '<td class="num">'+pfCell(x)+'</td>'+
    '<td class="num">'+capCell(x)+'</td>'+
    '<td>'+trendTag(x.trend)+' '+spark(x.trend&&x.trend.pts)+'</td>'+
  '</tr>').join(''):'<tr><td colspan="10" class="empty">没有符合条件的商品</td></tr>';"""
rep(OLD_ROW, NEW_ROW)

# 插入 pfCell 函数（放在 renderTable 之前）
PF_CELL = '''function pfCell(x){
  const m=myMargin(x);
  if(m.src==='nocap'){
    const mv=typeof PF.manual[x.asin]==='number'?(PF.manual[x.asin]*100).toFixed(1):'';
    return '<span class="selfhint" style="color:var(--red)">售价不足以覆盖费用</span><div class="selfhint">按当前费率无可供货空间；若你的实际成本更低可手填</div>'+
      '<input class="selfedit" type="number" step="1" min="-99" max="99" placeholder="手填%" title="填写你自己的供货毛利率(%)覆盖测算" data-asin="'+x.asin+'" value="'+mv+'" onchange="setManualMargin(this)">';
  }
  if(m.v===null) return '<span class="selfhint">填成本后测算</span>';
  const cls=m.src==='manual'?'selfval':'';
  const tag=m.src==='manual'?'手填':'测算';
  const cap=supplyCap(x), cost=PF.costs[state.cat];
  let amt='';
  if(m.src==='auto'&&cap!==null&&cost!==undefined){ const g=cap-cost;
    amt='<div class="selfhint" style="font-variant-numeric:tabular-nums">单件毛利 $'+g.toFixed(2)+(g<0?' · 亏':'')+'</div>'; }
  const mv=typeof PF.manual[x.asin]==='number'?(PF.manual[x.asin]*100).toFixed(1):'';
  return '<div class="'+cls+'" style="font-variant-numeric:tabular-nums">'+(m.v>=0?'+':'')+(m.v*100).toFixed(1)+'% <span class="selfhint">· '+tag+'</span></div>'+amt+
    '<input class="selfedit" type="number" step="1" min="-99" max="99" placeholder="手填%" title="直接填写你自己的供货毛利率(%)，留空恢复自动测算" data-asin="'+x.asin+'" value="'+mv+'" onchange="setManualMargin(this)">';
}
'''
CAP_CELL = '''function capCell(x){
  const c=supplyCap(x);
  if(c===null) return '<span class="selfhint">售价不足/无价</span>';
  const px=x.price;
  if(px&&c/px<0.12) return '<span style="color:var(--red)">$'+c.toFixed(2)+'</span><div class="selfhint" style="color:var(--red)">空间极薄(占售价'+(c/px*100).toFixed(0)+'%)</div>';
  if(px&&c/px<0.25) return '<span style="color:var(--amber)">$'+c.toFixed(2)+'</span><div class="selfhint">占售价'+(c/px*100).toFixed(0)+'%</div>';
  return '$'+c.toFixed(2)+(px?'<div class="selfhint">占售价'+(c/px*100).toFixed(0)+'%</div>':'');
}
'''
rep('function renderTable(){', CAP_CELL + PF_CELL + 'function renderTable(){')

# ---------- 8. 排序：我的毛利率 / 供货价上限 ----------
rep("    if(state.sort==='trend'){va=(a.trend&&a.trend.tag==='起量')?1:0;vb=(b.trend&&b.trend.tag==='起量')?1:0;}",
    "    if(state.sort==='trend'){va=(a.trend&&a.trend.tag==='起量')?1:0;vb=(b.trend&&b.trend.tag==='起量')?1:0;}\n"
    "    if(state.sort==='myMargin'){va=myMargin(a).v;vb=myMargin(b).v;}\n"
    "    if(state.sort==='supplyCap'){va=supplyCap(a);vb=supplyCap(b);}")
rep("    va=va||0;vb=vb||0;\n    return state.desc?vb-va:va-vb;",
    "    if(va===null||va===undefined)va=-Infinity; if(vb===null||vb===undefined)vb=-Infinity;\n"
    "    return state.desc?vb-va:va-vb;")

# 排序下拉 + 表头点击白名单
rep('    <option value="margin">按毛利率排序</option>',
    '    <option value="margin">按竞品毛利率(估)排序</option>\n'
    '    <option value="myMargin">按我的供货毛利率排序</option>\n'
    '    <option value="supplyCap">按供货价上限排序</option>')
rep("document.getElementById('sortBy').value=['sales','grow','rev','price','margin','bsrSmall'].includes(k)?k:'sales';",
    "document.getElementById('sortBy').value=['sales','grow','rev','price','margin','myMargin','supplyCap','bsrSmall'].includes(k)?k:'sales';")

# ---------- 9. CSV 导出增加列 ----------
rep("  const hdr=['商品名','品牌','ASIN','月销量','增长率(已归一化)','增长率备注','月销额','小类BSR','价格','毛利率','趋势','近12月销量','链接'];",
    "  const hdr=['商品名','品牌','ASIN','月销量','增长率(已归一化)','增长率备注','月销额','小类BSR','价格','竞品毛利率(估)','我的供货毛利率','毛利来源','供货价上限($)','我的单位成本($)','单件毛利($)','趋势','近12月销量','链接'];")
rep("  const line=r=>[r.title,r.brand,r.asin,r.sales,pct(r.grow),r.growFlag||'',r.rev,r.bsrSmall,r.price,pct(r.margin),r.trend&&r.trend.tag,(r.trend&&r.trend.pts||[]).join('|'),r.url].map(x=>'\"'+String(x===null||x===undefined?'':x).replace(/\"/g,'\"\"')+'\"').join(',');",
    "  const line=r=>{ const mm=myMargin(r),cap=supplyCap(r),cost=PF.costs[state.cat];\n"
    "    return [r.title,r.brand,r.asin,r.sales,pct(r.grow),r.growFlag||'',r.rev,r.bsrSmall,r.price,pct(r.margin),\n"
    "      mm.v===null?'':(mm.v*100).toFixed(1)+'%',mm.src,cap===null?'':cap.toFixed(2),cost===undefined?'':cost,\n"
    "      (cap===null||cost===undefined)?'':(cap-cost).toFixed(2),\n"
    "      r.trend&&r.trend.tag,(r.trend&&r.trend.pts||[]).join('|'),r.url].map(x=>'\"'+String(x===null||x===undefined?'':x).replace(/\"/g,'\"\"')+'\"').join(','); };")

# ---------- 9b. 清理死代码 ----------
rep("  const raw=ORDER.reduce((s,k)=>s+0,0);\n", "")

# ---------- 10. 初始化 ----------
rep('renderStats();render();', 'renderStats();pfRenderInputs();pfBindButtons();render();')

# ---------- 11. 数据说明增加利润段落 ----------
rep('<b>评分/评论数为 Amazon 页面真实抓取值（脱毛膏来自早期采集，其余 6 类来自本次评论采集，精华液部分匹配）；差评痛点已覆盖 8 类（脱毛膏、身体乳为早期采集，其余 6 类为本次新增）</b>',
    '<b>评分为 Amazon 页面真实抓取值，但覆盖不全（脱毛膏 15/15、爽肤水 9/15、身体乳 7/15、精华液 14/58、鼻贴 4/15、洁面乳 2/15、唇膜 2/15、脱毛贴 0/15；未显示即未采到）；差评痛点已覆盖 8 类（脱毛膏、身体乳为早期采集，其余 6 类为本次新增）</b>')

rep('<b>V9 新增：</b>6 类差评原文（鼻贴、脱毛贴、精华液、洁面乳、爽肤水、唇膜）已采集并接入；面部精华液从 1 款扩充到 51 款（历史表 Serums 类目，品牌由标题识别，价格/BSR/毛利率等字段因历史表无此列而留空）。',
    '<b>差评补充：</b>6 类差评原文（鼻贴、脱毛贴、精华液、洁面乳、爽肤水、唇膜）已采集并接入；面部精华液经 V11 重建为 <b>58 款真精华</b>（历史表 Serums 类目，品牌由标题识别；52 款有 2026-11 历史价格，14 款叠加 Amazon 页面真实价格/评分/BSR；<b>销额、增长率、毛利率、卖家份额历史表无此列，留空</b>）。')

rep('    <b>精华液口径：</b>销量/销额取历史表 2026-11 月列，价格部分为新表历史价格、部分为 Amazon 页面实时价，份额分母为本表 58 款精华销量之和。',
    '    <b>精华液口径：</b><b>销量</b>取历史表 2026-11 月列，<b>销额无数据（历史表无销额列，页面显示 —）</b>，价格部分为新表历史价格、部分为 Amazon 页面实时价，份额分母为本表 58 款精华销量之和；卖家份额因历史表无卖家字段，显示「无数据」。')

rep('    <b>精华液口径：</b>',
    '    <b>我的供货利润（V12）：</b>由用户自行填写的平台佣金/广告/头程关税/卖家目标利润/FBA缺省费与<b>按品类填写的单位成本</b>测算，'
    '公式：供货价上限=售价×(1−佣金−广告−头程关税−卖家目标利润)−FBA费；我的毛利率=(供货价上限−单位成本)÷供货价上限。'
    '该结果为<b style="color:#dcc9ff">用户假设测算</b>，不是实测、不属于 A / A- 证据；未填成本时显示“填成本后测算”，不参与利润排序。'
    '每个商品的「手填%」输入框可覆盖测算值并标注“手填”，手填后以手填值为准；参数与手填值保存在本机浏览器 localStorage，可导出/导入 JSON 备份。'
    '更换浏览器或清除浏览器数据会丢失，请导出备份。<br>\n'
    '    <b>精华液口径：</b>')

io.open(OUT, 'w', encoding='utf-8').write(s)
print('WROTE', OUT, len(s.encode('utf-8')), 'bytes')
