# -*- coding: utf-8 -*-
"""V13: 从 V12 移除「供货价上限」「竞品毛利率」，我的供货毛利率改为纯手填。"""
import io, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'overseas-selection-v12.html')
OUT = os.path.join(ROOT, 'overseas-selection-v13.html')
s = io.open(SRC, encoding='utf-8').read()

def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit('REP FAILED count=%d for: %r' % (n, old[:160]))
    s = s.replace(old, new, 1)

# ---------- 1. 版本号与头部 ----------
rep('<title>跨境护肤品选品决策看板 V12</title>', '<title>跨境护肤品选品决策看板 V13</title>')
rep('<span class="badge b-purple">V12 我的供货利润测算版</span>',
    '<span class="badge b-purple">V13 手填毛利率版</span>')
rep('+ <b style="color:var(--purple)">我的供货利润(可填参数测算)</b>',
    '+ <b style="color:var(--purple)">我的供货毛利率(仅手填)</b>')

# ---------- 2. 口径通知 ----------
rep('销量/销额/BSR/毛利率/份额/关键词搜索量均来自卖家精灵',
    '销量/销额/BSR/份额/关键词搜索量均来自卖家精灵')
rep('<b style="color:#dcc9ff">V12 新增「我的供货利润」：</b>原「毛利率」为卖家精灵对竞品的算法估算，并非你的利润；新面板中的供货利润由<b>你填写的费率与单位成本</b>按 Amazon 售价倒推测算，属“用户假设测算”，未填时留空，不与 A / A- 级证据混同。',
    '<b style="color:#dcc9ff">V13 调整：</b>利润相关仅保留<b>你手动填写的供货毛利率</b>，系统不做任何推算；未填显示 —。')

# ---------- 3. 排序下拉 ----------
rep('    <option value="margin">按竞品毛利率(估)排序</option>\n'
    '    <option value="myMargin">按我的供货毛利率排序</option>\n'
    '    <option value="supplyCap">按供货价上限排序</option>\n',
    '    <option value="myMargin">按我的供货毛利率(手填)排序</option>\n')

# ---------- 4. 利润面板 ----------
OLD_PANEL = '''<div class="card pfcard" id="pfPanel">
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
NEW_PANEL = '''<div class="card pfcard" id="pfPanel">
  <h3>我的供货毛利率 <span class="hint">仅手动填写 · 系统不推算 · 留空显示 —</span></h3>
  <div class="pfnote">
    <b>口径：</b>这里只记录你自己的判断。系统<b>不读取任何成本或费率、不按 Amazon 售价倒推、不填默认值</b>，因此不存在任何测算结果或假设费率。表格「手填%」输入框即为唯一数据来源，可随时修改或清空。
  </div>
  <div class="pfbtnrow">
    <button class="btn btn-pf" id="pfSave">保存设置</button>
    <button class="btn" id="pfExport">导出手填 JSON</button>
    <button class="btn" id="pfImportBtn">导入手填 JSON</button>
    <input type="file" id="pfImportFile" accept=".json,application/json" style="display:none">
    <button class="btn" id="pfResetRow">清空当前品类手填</button>
    <button class="btn" id="pfResetAll">全部重置</button>
    <span class="pfmsg" id="pfMsg"></span>
  </div>
</div>
'''
rep(OLD_PANEL, NEW_PANEL)

# ---------- 5. 表头 ----------
rep('        <th data-k="margin" title="卖家精灵对竞品的算法估算，非实测">竞品毛利率(估)</th>\n'
    '        <th data-k="myMargin" title="基于你填写的参数测算，非实测">我的供货毛利率</th>\n'
    '        <th data-k="supplyCap" title="从Amazon售价倒推的供货价上限">供货价上限</th>\n',
    '        <th data-k="myMargin" title="仅你手动填写，系统不推算">我的供货毛利率(手填)</th>\n')

# ---------- 6. JS 状态块 ----------
OLD_STATE = '''// ==== V12 我的供货利润参数 ====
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
'''
NEW_STATE = '''// ==== V13 我的供货毛利率（仅手填） ====
const PF_KEY='wb_selection_profit_v13';
const OLD_KEY='wb_selection_profit_v12';
const PF_DEFAULT={manual:{}};
function pfLoad(){
  try{ const raw=localStorage.getItem(PF_KEY)||localStorage.getItem(OLD_KEY);
    if(raw){ const o=JSON.parse(raw); return {manual:(o&&o.manual&&typeof o.manual==='object')?o.manual:{}}; }
  }catch(e){}
  return {manual:{}};
}
let PF=pfLoad();
function pfSave(){ try{ localStorage.setItem(PF_KEY,JSON.stringify(PF)); return true;}catch(e){return false;} }
function pfMsg(t){ const e=document.getElementById('pfMsg'); if(e){ e.textContent=t; setTimeout(()=>{if(e.textContent===t)e.textContent='';},3500);} }
'''
rep(OLD_STATE, NEW_STATE)

OLD_RENDER_INPUTS = '''function pfRenderInputs(){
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
'''
NEW_RENDER_INPUTS = '''function pfRenderInputs(){}
function myMargin(x){
  const mk=PF.manual[x.asin];
  return (typeof mk==='number'&&isFinite(mk))?{v:mk,src:'manual'}:{v:null,src:'none'};
}
'''
rep(OLD_RENDER_INPUTS, NEW_RENDER_INPUTS)

OLD_BIND = '''  const exp=document.getElementById('pfExport');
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
'''
NEW_BIND = '''  const exp=document.getElementById('pfExport');
  if(exp) exp.onclick=()=>{
    const blob=new Blob([JSON.stringify(PF,null,2)],{type:'application/json'});
    const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='选品毛利率手填-v13.json'; a.click();
    pfMsg('已导出手填文件');
  };
  const impBtn=document.getElementById('pfImportBtn'), impFile=document.getElementById('pfImportFile');
  if(impBtn&&impFile){ impBtn.onclick=()=>impFile.click();
    impFile.onchange=e=>{ const f=e.target.files[0]; if(!f)return; const r=new FileReader();
      r.onload=()=>{ try{ const o=JSON.parse(r.result);
        PF={manual:(o&&o.manual&&typeof o.manual==='object')?o.manual:{}};
        pfSave(); renderTable(); pfMsg('手填值已导入并生效');
      }catch(err){ pfMsg('导入失败：文件格式不正确'); } };
      r.readAsText(f); e.target.value='';
    };
  }
  const rr=document.getElementById('pfResetRow');
  if(rr) rr.onclick=()=>{ Object.keys(PF.manual).forEach(a=>{
    const it=DATA[state.cat].items.find(z=>z.asin===a); if(it) delete PF.manual[a];
  }); pfSave(); renderTable(); pfMsg('已清空 '+LABEL[state.cat]+' 的手填值'); };
  const ra=document.getElementById('pfResetAll');
  if(ra) ra.onclick=()=>{ if(!confirm('确定清空全部手填毛利率？'))return;
    PF=JSON.parse(JSON.stringify(PF_DEFAULT)); pfSave(); renderTable(); pfMsg('已全部重置'); };
'''
rep(OLD_BIND, NEW_BIND)

# ---------- 7. 单元格函数 ----------
OLD_CELL = '''function capCell(x){
  const c=supplyCap(x);
  if(c===null) return '<span class="selfhint">售价不足/无价</span>';
  const px=x.price;
  if(px&&c/px<0.12) return '<span style="color:var(--red)">$'+c.toFixed(2)+'</span><div class="selfhint" style="color:var(--red)">空间极薄(占售价'+(c/px*100).toFixed(0)+'%)</div>';
  if(px&&c/px<0.25) return '<span style="color:var(--amber)">$'+c.toFixed(2)+'</span><div class="selfhint">占售价'+(c/px*100).toFixed(0)+'%</div>';
  return '$'+c.toFixed(2)+(px?'<div class="selfhint">占售价'+(c/px*100).toFixed(0)+'%</div>':'');
}
function pfCell(x){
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
NEW_CELL = '''function pfCell(x){
  const m=myMargin(x);
  const mv=m.src==='manual'?(m.v*100).toFixed(1):'';
  const shown=m.src==='manual'
    ? '<div class="selfval" style="font-variant-numeric:tabular-nums">'+(m.v>=0?'+':'')+(m.v*100).toFixed(1)+'% <span class="selfhint">· 手填</span></div>'
    : '<span class="selfhint">—</span>';
  return shown+'<input class="selfedit" type="number" step="1" min="-99" max="99" placeholder="手填%" title="只填写你自己的供货毛利率(%)，系统不推算" data-asin="'+x.asin+'" value="'+mv+'" onchange="setManualMargin(this)">';
}
'''
rep(OLD_CELL, NEW_CELL)

# ---------- 8. 排序与渲染 ----------
rep("    if(state.sort==='myMargin'){va=myMargin(a).v;vb=myMargin(b).v;}\n"
    "    if(state.sort==='supplyCap'){va=supplyCap(a);vb=supplyCap(b);}\n",
    "    if(state.sort==='myMargin'){va=myMargin(a).v;vb=myMargin(b).v;}\n")
rep("    '<td class=\"num\">'+(x.margin!==null?pct(x.margin):'—')+'</td>'+\n"
    "    '<td class=\"num\">'+pfCell(x)+'</td>'+\n"
    "    '<td class=\"num\">'+capCell(x)+'</td>'+\n",
    "    '<td class=\"num\">'+pfCell(x)+'</td>'+\n")
rep("'</tr>').join(''):'<tr><td colspan=\"10\" class=\"empty\">没有符合条件的商品</td></tr>';",
    "'</tr>').join(''):'<tr><td colspan=\"8\" class=\"empty\">没有符合条件的商品</td></tr>';")
rep("document.getElementById('sortBy').value=['sales','grow','rev','price','margin','myMargin','supplyCap','bsrSmall'].includes(k)?k:'sales';",
    "document.getElementById('sortBy').value=['sales','grow','rev','price','myMargin','bsrSmall'].includes(k)?k:'sales';")

# ---------- 9. CSV ----------
rep("  const hdr=['商品名','品牌','ASIN','月销量','增长率(已归一化)','增长率备注','月销额','小类BSR','价格','竞品毛利率(估)','我的供货毛利率','毛利来源','供货价上限($)','我的单位成本($)','单件毛利($)','趋势','近12月销量','链接'];",
    "  const hdr=['商品名','品牌','ASIN','月销量','增长率(已归一化)','增长率备注','月销额','小类BSR','价格','我的供货毛利率(%)','手填标记','趋势','近12月销量','链接'];")
rep("  const line=r=>{ const mm=myMargin(r),cap=supplyCap(r),cost=PF.costs[state.cat];\n"
    "    return [r.title,r.brand,r.asin,r.sales,pct(r.grow),r.growFlag||'',r.rev,r.bsrSmall,r.price,pct(r.margin),\n"
    "      mm.v===null?'':(mm.v*100).toFixed(1)+'%',mm.src,cap===null?'':cap.toFixed(2),cost===undefined?'':cost,\n"
    "      (cap===null||cost===undefined)?'':(cap-cost).toFixed(2),\n"
    "      r.trend&&r.trend.tag,(r.trend&&r.trend.pts||[]).join('|'),r.url].map(x=>'\"'+String(x===null||x===undefined?'':x).replace(/\"/g,'\"\"')+'\"').join(','); };",
    "  const line=r=>{ const mm=myMargin(r);\n"
    "    return [r.title,r.brand,r.asin,r.sales,pct(r.grow),r.growFlag||'',r.rev,r.bsrSmall,r.price,\n"
    "      mm.v===null?'':(mm.v*100).toFixed(1)+'%',mm.src==='manual'?'手填':'',\n"
    "      r.trend&&r.trend.tag,(r.trend&&r.trend.pts||[]).join('|'),r.url].map(x=>'\"'+String(x===null||x===undefined?'':x).replace(/\"/g,'\"\"')+'\"').join(','); };")

# ---------- 10. 数据说明 ----------
rep('卖家精灵月销量/销额/BSR/毛利率/份额/关键词搜索量，误差未知',
    '卖家精灵月销量/销额/BSR/份额/关键词搜索量，误差未知')
rep('<b>销额、增长率、毛利率、卖家份额历史表无此列，留空</b>',
    '<b>销额、增长率、卖家份额历史表无此列，留空</b>')
OLD_NOTE = '''    <b>我的供货利润（V12）：</b>由用户自行填写的平台佣金/广告/头程关税/卖家目标利润/FBA缺省费与<b>按品类填写的单位成本</b>测算，公式：供货价上限=售价×(1−佣金−广告−头程关税−卖家目标利润)−FBA费；我的毛利率=(供货价上限−单位成本)÷供货价上限。该结果为<b style="color:#dcc9ff">用户假设测算</b>，不是实测、不属于 A / A- 证据；未填成本时显示“填成本后测算”，不参与利润排序。每个商品的「手填%」输入框可覆盖测算值并标注“手填”，手填后以手填值为准；参数与手填值保存在本机浏览器 localStorage，可导出/导入 JSON 备份。更换浏览器或清除浏览器数据会丢失，请导出备份。<br>
'''
NEW_NOTE = '''    <b>我的供货毛利率（V13）：</b>仅记录你手动填入的供货毛利率，系统<b>不读取成本或费率、不按 Amazon 售价倒推、不填默认值</b>，因此没有测算结果；留空显示「—」且按 —Infinity 参与排序（排末尾）。「手填%」输入框是唯一数据来源，可随时修改或清空。手填值保存在本机浏览器 localStorage（首次打开会尝试沿用旧版 v12 的手填值），可导出/导入 JSON 备份；更换浏览器或清除浏览器数据会丢失，请导出备份。<br>
'''
rep(OLD_NOTE, NEW_NOTE)

# ---------- 11. 注释版本号 ----------
rep('/* ==== V12 我的供货利润测算 ==== */', '/* ==== V13 手填毛利率 ==== */')

# ---------- 12. 显示名称：小类BSR → 二级类目排名（内部字段 bsrSmall 不变） ----------
rep('<option value="bsrSmall">按小类BSR排序</option>',
    '<option value="bsrSmall">按二级类目排名排序</option>')
rep('<th data-k="bsrSmall">小类BSR</th>',
    '<th data-k="bsrSmall">二级类目排名</th>')
rep("'月销额','小类BSR','价格','我的供货毛利率(%)'",
    "'月销额','二级类目排名','价格','我的供货毛利率(%)'")

# ---------- 13. 删除「卖家份额」卡片与相关文案 ----------
rep('    <div class="card"><h3>卖家份额</h3><div id="sellers"></div></div>\n', '')
rep("  document.getElementById('sellers').innerHTML=mk(d.sellers);\n", '')
rep('销量/销额/BSR/份额/关键词搜索量均来自卖家精灵',
    '销量/销额/BSR/品牌份额/关键词搜索量均来自卖家精灵')
rep('卖家精灵月销量/销额/BSR/份额/关键词搜索量，误差未知',
    '卖家精灵月销量/销额/BSR/品牌份额/关键词搜索量，误差未知')
rep('<b>销额、增长率、卖家份额历史表无此列，留空</b>',
    '<b>销额、增长率历史表无此列，留空</b>')
rep('<b>份额与关键词：</b>品牌/卖家份额分母为过滤后样本月销量',
    '<b>份额与关键词：</b>品牌份额分母为过滤后样本月销量')
rep('份额分母为本表 58 款精华销量之和；卖家份额因历史表无卖家字段，显示「无数据」。',
    '品牌份额分母为本表 58 款精华销量之和。')

# ---------- 14. 关键词搜索量单位：xxx /月 → xxx 次/月 ----------
rep("'+fmt(w.search)+' /月</span></div>'", "'+fmt(w.search)+' 次/月</span></div>'")

# ---------- 15. 新增「全部商品」合并分组视图 ----------
rep("let state = {cat:'depilatory', sort:'sales', desc:true, q:'', trend:''};",
    "let state = {cat:'depilatory', sort:'sales', desc:true, q:'', trend:'', collapsed:{}};")
rep('.empty{color:var(--dim);padding:16px;text-align:center;font-size:12px}',
    '.empty{color:var(--dim);padding:16px;text-align:center;font-size:12px}\n'
    '.grouprow td{background:rgba(167,124,240,.08);border-bottom:1px solid rgba(167,124,240,.25);color:var(--purple);font-weight:600;cursor:pointer;font-size:12px;padding:10px 6px}\n'
    '.grouprow:hover td{background:rgba(167,124,240,.14)}')
rep('<thead><tr>\n        <th data-k="title">商品</th>',
    '<thead><tr id="headRow">\n        <th data-k="title">商品</th>')

rep('''function renderTabs(){
  document.getElementById('tabs').innerHTML=ORDER.map(k=>
    '<div class="tab'+(k===state.cat?' on':'')+'" data-c="'+k+'">'+LABEL[k]+'</div>').join('');
  document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>{state.cat=t.dataset.c;render();});
}
function renderJudge(){
  const j=DATA[state.cat].judge;
  document.getElementById('judge').className='judge '+j.cls;
  document.getElementById('judge').innerHTML='<h2>'+DATA[state.cat].label+' <span class="badge b-'+j.cls+'">'+j.tag+'</span></h2><p>'+j.text+'</p>';
}
''', '''function renderTabs(){
  const keys=['all'].concat(ORDER);
  document.getElementById('tabs').innerHTML=keys.map(k=>
    '<div class="tab'+(k===state.cat?' on':'')+'" data-c="'+k+'">'+(k==='all'?'全部商品（分组）':LABEL[k])+'</div>').join('');
  document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>{state.cat=t.dataset.c;render();});
}
function renderJudge(){
  const e=document.getElementById('judge');
  if(state.cat==='all'){
    const n=ORDER.reduce((s,k)=>s+DATA[k].items.length,0);
    e.className='judge';
    e.innerHTML='<h2>全部商品 <span class="badge b-purple">合并分组视图</span></h2><p>8 个品类共 '+n+' 款商品按品类分组展示，点击组标题可折叠/展开；组内按当前排序字段排序。品牌份额、关键词与差评分析请切换到具体品类查看。</p>';
    return;
  }
  const j=DATA[state.cat].judge;
  e.className='judge '+j.cls;
  e.innerHTML='<h2>'+DATA[state.cat].label+' <span class="badge b-'+j.cls+'">'+j.tag+'</span></h2><p>'+j.text+'</p>';
}
''')

rep("function getRows(){\n  let rows=DATA[state.cat].items.slice();",
    "function getRows(){\n"
    "  let rows=(state.cat==='all')\n"
    "    ? ORDER.reduce((arr,k)=>arr.concat(DATA[k].items.map(x=>Object.assign({},x,{_cat:k,_catLabel:LABEL[k]}))),[])\n"
    "    : DATA[state.cat].items.slice();")
rep("    if(state.sort==='myMargin'){va=myMargin(a).v;vb=myMargin(b).v;}\n",
    "    if(state.sort==='myMargin'){va=myMargin(a).v;vb=myMargin(b).v;}\n"
    "    if(state.sort==='cat'){va=ORDER.indexOf(a._cat);vb=ORDER.indexOf(b._cat);}\n")

rep('''function renderTable(){
  const rows=getRows();
  document.getElementById('tbody').innerHTML=rows.length?rows.map(x=>'<tr>'+
    '<td><span class="pname">'+(x.title||'（标题缺失）')+'</span><span class="pmeta">'+(x.brand||'—')+' · ASIN '+x.asin+(x.ac?' · AC':'')+(x.best?' · BS':'')+' · <a href="'+x.url+'" target="_blank" rel="noopener">查看商品</a></span></td>'+
    '<td class="num hi">'+fmt(x.sales)+'</td>'+
    '<td class="num">'+(x.grow!==null&&x.grow!==undefined?(x.grow>=0?'<span style="color:var(--green)">+':'<span style="color:var(--red)">')+pct(x.grow)+'</span>':'—')+'</td>'+
    '<td class="num">'+money(x.rev)+'</td>'+
    '<td class="num">'+(x.bsrSmall?fmt(x.bsrSmall):'—')+'</td>'+
    '<td class="num">'+(x.price!==null?'$'+x.price:'—')+'</td>'+
    '<td class="num">'+pfCell(x)+'</td>'+
    '<td>'+trendTag(x.trend)+' '+spark(x.trend&&x.trend.pts)+'</td>'+
  '</tr>').join(''):'<tr><td colspan="8" class="empty">没有符合条件的商品</td></tr>';
}
''', '''function renderHead(isAll){
  const ths=['<th data-k="title">商品</th>']
    .concat(isAll?['<th title="分组视图按品类固定分组，此列不参与排序">品类</th>']:[])
    .concat(['<th data-k="sales">月销量</th>','<th data-k="grow">增长</th>','<th data-k="rev">月销额</th>','<th data-k="bsrSmall">二级类目排名</th>','<th data-k="price">价格</th>','<th data-k="myMargin" title="仅你手动填写，系统不推算">我的供货毛利率(手填)</th>','<th data-k="trend">趋势(近12月)</th>']);
  document.getElementById('headRow').innerHTML=ths.join('');
  bindHeadClicks();
}
function bindHeadClicks(){
  document.querySelectorAll('#mainTable th').forEach(th=>th.onclick=()=>{
    const k=th.dataset.k; if(!k)return;
    if(state.sort===k)state.desc=!state.desc;else{state.sort=k;state.desc=true;}
    document.getElementById('sortBy').value=['sales','grow','rev','price','myMargin','bsrSmall'].includes(k)?k:'sales';
    renderTable();
  });
}
function rowHtml(x,isAll){
  return '<tr'+(isAll?' data-group="'+x._cat+'"':'')+'>'+
    (isAll?'<td><span class="pmeta">'+x._catLabel+'</span></td>':'')+
    '<td><span class="pname">'+(x.title||'（标题缺失）')+'</span><span class="pmeta">'+(x.brand||'—')+' · ASIN '+x.asin+(x.ac?' · AC':'')+(x.best?' · BS':'')+' · <a href="'+x.url+'" target="_blank" rel="noopener">查看商品</a></span></td>'+
    '<td class="num hi">'+fmt(x.sales)+'</td>'+
    '<td class="num">'+(x.grow!==null&&x.grow!==undefined?(x.grow>=0?'<span style="color:var(--green)">+':'<span style="color:var(--red)">')+pct(x.grow)+'</span>':'—')+'</td>'+
    '<td class="num">'+money(x.rev)+'</td>'+
    '<td class="num">'+(x.bsrSmall?fmt(x.bsrSmall):'—')+'</td>'+
    '<td class="num">'+(x.price!==null?'$'+x.price:'—')+'</td>'+
    '<td class="num">'+pfCell(x)+'</td>'+
    '<td>'+trendTag(x.trend)+' '+spark(x.trend&&x.trend.pts)+'</td>'+
  '</tr>';
}
function renderTable(){
  const rows=getRows(), isAll=state.cat==='all';
  renderHead(isAll);
  const nc=isAll?9:8;
  if(!rows.length){document.getElementById('tbody').innerHTML='<tr><td colspan="'+nc+'" class="empty">没有符合条件的商品</td></tr>';return;}
  if(!isAll){document.getElementById('tbody').innerHTML=rows.map(x=>rowHtml(x,false)).join('');return;}
  let h='';
  ORDER.forEach(k=>{
    const g=rows.filter(x=>x._cat===k);
    if(!g.length)return;
    const col=state.collapsed[k]?'▶':'▼';
    h+='<tr class="grouprow" data-toggle="'+k+'"><td colspan="'+nc+'">'+col+' '+LABEL[k]+' · '+g.length+' 款（点击折叠/展开）</td></tr>';
    g.forEach(x=>{h+=rowHtml(x,true).replace('<tr','<tr'+(state.collapsed[k]?' style="display:none"':''));});
  });
  document.getElementById('tbody').innerHTML=h;
  document.querySelectorAll('.grouprow').forEach(g=>g.onclick=()=>{
    const k=g.dataset.toggle; state.collapsed[k]=!state.collapsed[k]; renderTable();
  });
}
''')

rep('''document.querySelectorAll('#mainTable th').forEach(th=>th.onclick=()=>{
  const k=th.dataset.k; if(state.sort===k)state.desc=!state.desc;else{state.sort=k;state.desc=true;}
  document.getElementById('sortBy').value=['sales','grow','rev','price','myMargin','bsrSmall'].includes(k)?k:'sales';
  renderTable();
});
''', '')

rep("function renderShares(){\n  const d=DATA[state.cat];",
    "function renderShares(){\n"
    "  if(state.cat==='all'){document.getElementById('brands').innerHTML='<div class=\"empty\">合并视图不合并品牌份额（各品类分母不同），请切换到具体品类查看</div>';return;}\n"
    "  const d=DATA[state.cat];")
rep("function renderKeywords(){\n  const ws=DATA[state.cat].words;",
    "function renderKeywords(){\n"
    "  if(state.cat==='all'){document.getElementById('keywords').innerHTML='<div class=\"empty\">关键词按品类独立挖掘，合并视图不展示；请切换到具体品类查看</div>';return;}\n"
    "  const ws=DATA[state.cat].words;")
rep("function renderPain(){\n  const p=DATA[state.cat].pain;",
    "function renderPain(){\n"
    "  if(state.cat==='all'){document.getElementById('pain').innerHTML='<div class=\"empty\">差评按品类采集，合并视图不展示；请切换到具体品类查看原文证据</div>';return;}\n"
    "  const p=DATA[state.cat].pain;")

rep('''  const hdr=['商品名','品牌','ASIN','月销量','增长率(已归一化)','增长率备注','月销额','二级类目排名','价格','我的供货毛利率(%)','手填标记','趋势','近12月销量','链接'];
  const line=r=>{ const mm=myMargin(r);
    return [r.title,r.brand,r.asin,r.sales,pct(r.grow),r.growFlag||'',r.rev,r.bsrSmall,r.price,
      mm.v===null?'':(mm.v*100).toFixed(1)+'%',mm.src==='manual'?'手填':'',
      r.trend&&r.trend.tag,(r.trend&&r.trend.pts||[]).join('|'),r.url].map(x=>'"'+String(x===null||x===undefined?'':x).replace(/"/g,'""')+'"').join(','); };
''', '''  const isAll=state.cat==='all';
  const hdr=(isAll?['品类']:[]).concat(['商品名','品牌','ASIN','月销量','增长率(已归一化)','增长率备注','月销额','二级类目排名','价格','我的供货毛利率(%)','手填标记','趋势','近12月销量','链接']);
  const line=r=>{ const mm=myMargin(r);
    return (isAll?[r._catLabel]:[]).concat([r.title,r.brand,r.asin,r.sales,pct(r.grow),r.growFlag||'',r.rev,r.bsrSmall,r.price,
      mm.v===null?'':(mm.v*100).toFixed(1)+'%',mm.src==='manual'?'手填':'',
      r.trend&&r.trend.tag,(r.trend&&r.trend.pts||[]).join('|'),r.url]).map(x=>'"'+String(x===null||x===undefined?'':x).replace(/"/g,'""')+'"').join(','); };
''')
rep("a.download=LABEL[state.cat]+'-竞品.csv';",
    "a.download=(state.cat==='all'?'全部商品':LABEL[state.cat])+'-竞品.csv';")

# ---------- 16. 审计修复：判断卡文案与差评数据对齐 ----------
rep('Top1 品牌 Bioré 占 61.1%、Top2 Peach Slices 占 8.9%（分母=过滤后样本月销量）。趋势：起量 4、稳定 9、下滑 2、新品 0、历史未匹配 0。该品类尚未采集差评原文。',
    'Top1 品牌 Bioré 占 61.1%、Top2 Peach Slices 占 8.9%（分母=过滤后样本月销量）。趋势：起量 4、稳定 9、下滑 2、新品 0、历史未匹配 0。差评主题（多标签计数，46 条负评）以「其他」20 条（规则未归类）、「效果不明显/无效」17 条为主，另有「贴合/使用不便」5 条。')
rep('Top1 品牌 hoyesch 占 23.5%、Top2 Sally Hansen 占 22.4%（分母=过滤后样本月销量）。趋势：起量 0、稳定 4、下滑 0、新品 3、历史未匹配 8。该品类尚未采集差评原文。',
    'Top1 品牌 hoyesch 占 23.5%、Top2 Sally Hansen 占 22.4%（分母=过滤后样本月销量）。趋势：起量 0、稳定 4、下滑 0、新品 3、历史未匹配 8。差评主题（多标签计数，15 条负评，样本偏少且集中在少数 ASIN）以「刺激/灼伤/过敏」8 条、「贴合/使用不便」4 条为主。')
rep('Top1 品牌 CeraVe 占 25.9%、Top2 La Roche-Posay 占 22.7%（分母=过滤后样本月销量）。趋势：起量 1、稳定 14、下滑 0、新品 0、历史未匹配 0。该品类尚未采集差评原文。',
    'Top1 品牌 CeraVe 占 25.9%、Top2 La Roche-Posay 占 22.7%（分母=过滤后样本月销量）。趋势：起量 1、稳定 14、下滑 0、新品 0、历史未匹配 0。差评主题（多标签计数，仅 3 条负评，样本很小）以「包装/分量不足」2 条为主，「刺激/灼伤/过敏」「效果不明显/无效」各 1 条。')
rep('Top1 品牌 The Ordinary 占 43.8%、Top2 THAYERS 占 14.3%（分母=过滤后样本月销量）。趋势：起量 2、稳定 12、下滑 0、新品 0、历史未匹配 1。该品类尚未采集差评原文。',
    'Top1 品牌 The Ordinary 占 43.8%、Top2 THAYERS 占 14.3%（分母=过滤后样本月销量）。趋势：起量 2、稳定 12、下滑 0、新品 0、历史未匹配 1。差评主题（多标签计数，20 条负评）以「其他」10 条（规则未归类）、「刺激/灼伤/过敏」8 条为主。')
rep('Top1 品牌 LANEIGE 占 75.1%、Top2 Mario Badescu 占 5.6%（分母=过滤后样本月销量）。趋势：起量 3、稳定 8、下滑 1、新品 0、历史未匹配 0。该品类尚未采集差评原文。',
    'Top1 品牌 LANEIGE 占 75.1%、Top2 Mario Badescu 占 5.6%（分母=过滤后样本月销量）。趋势：起量 3、稳定 8、下滑 1、新品 0、历史未匹配 0。差评主题（多标签计数，31 条负评）以「其他」14 条（规则未归类）、「效果不明显/无效」12 条为主。')
rep('趋势：起量 3、稳定 43、下滑 2、其他 10。',
    '趋势：起量 3、稳定 43、下滑 2、新品 9、数据不足 1。差评主题（多标签计数，13 条负评）以「刺激/灼伤/过敏」6 条为主，另有「其他」5 条未归类。')
rep('已归一化并（口径已确认）', '已归一化，口径已确认')
rep('唇膜 2/15', '唇膜 2/12')

io.open(OUT, 'w', encoding='utf-8').write(s)
print('written:', OUT, len(s), 'chars')
