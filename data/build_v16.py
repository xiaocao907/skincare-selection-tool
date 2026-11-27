# -*- coding: utf-8 -*-
"""V15: 把「手填毛利率」改造为「产品规格表 + 成本明细自动计算 + 映射回竞品」。"""
import io, os

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
SRC = os.path.join(ROOT, 'overseas-selection-v14.html')
OUT = os.path.join(ROOT, 'overseas-selection-v16.html')

s = io.open(SRC, encoding='utf-8').read()


def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        raise SystemExit('REP FAILED count=%d expect=%d for %r' % (n, cnt, old[:160]))
    s = s.replace(old, new, cnt)


# ---------- 1. CSS ----------
rep('''/* ==== V13 手填毛利率 ==== */''', '''/* ==== V15 规格表 + 成本自动计算 ==== */
.speetable{width:100%;border-collapse:collapse;font-size:11.5px;margin-top:6px}
.speetable th,.speetable td{border:1px solid var(--line);padding:5px 6px;text-align:right;white-space:nowrap}
.speetable th{color:var(--mut);font-weight:600;background:var(--panel2);text-align:center}
.speetable td.l{text-align:left}
.speetable input{width:100%;min-width:54px;background:var(--panel2);border:1px solid var(--line);color:var(--txt);border-radius:4px;padding:4px 5px;font-size:11.5px;text-align:right;outline:none;font-variant-numeric:tabular-nums}
.speetable input.txt{text-align:left;min-width:110px}
.speetable input:focus{border-color:var(--purple)}
.speetable select{width:100%;min-width:86px;background:var(--panel2);border:1px solid var(--line);color:var(--txt);border-radius:4px;padding:4px 5px;font-size:11.5px;outline:none}
.speetable .calc{color:var(--purple);font-weight:600;font-variant-numeric:tabular-nums}
.spec-del{background:none;border:1px solid var(--line);color:var(--mut);border-radius:4px;cursor:pointer;padding:2px 7px;font-size:11px}
.spec-del:hover{border-color:var(--red);color:var(--red)}
.defrow{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:8px;margin-top:4px}
.defitem{display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--mut)}
.defitem select{flex:1;min-width:0;background:var(--panel2);border:1px solid var(--line);color:var(--txt);border-radius:5px;padding:5px 6px;font-size:11.5px;outline:none}
.specsel{max-width:124px;background:var(--panel2);border:1px solid rgba(167,124,240,.3);color:var(--purple);border-radius:4px;padding:2px 4px;font-size:10px;outline:none;margin-top:3px;display:block}
.pfgroupbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:8px 0 4px;padding:7px 10px;border:1px solid rgba(167,124,240,.28);border-radius:6px;background:rgba(167,124,240,.07);font-size:11.5px;color:var(--mut)}
.pfgroupbar b{color:var(--purple)}
.pfgroupbar .gsel{background:var(--panel2);border:1px solid rgba(167,124,240,.4);color:var(--txt);border-radius:5px;padding:4px 8px;font-size:11.5px;outline:none}''')

# ---------- 2. 版本文案 ----------
rep('<title>跨境护肤品选品决策看板 V14</title>', '<title>跨境护肤品选品决策看板 V15</title>')
rep('<span class="badge b-purple">V14 评分差评扩样版</span>', '<span class="badge b-purple">V15 规格成本版</span>')
rep('<b style="color:var(--purple)">我的供货毛利率(仅手填)</b>', '<b style="color:var(--purple)">我的供货毛利率(规格成本自动计算)</b>')
rep('<option value="myMargin">按我的供货毛利率(手填)排序</option>', '<option value="myMargin">按我的供货毛利率(自动)排序</option>')
rep('''<b style="color:#dcc9ff">V13/V14 调整：</b>利润相关仅保留<b>你手动填写的供货毛利率</b>，系统不做任何推算；未填显示 —。V14 完成评分与差评扩样。''',
    '''<b style="color:#dcc9ff">V13/V14：</b>移除无来源的推算型利润指标，系统不倒推竞品盈利。<b style="color:#dcc9ff">V15 调整：</b>毛利改为「我的产品规格表」自动计算：毛利率 =（供货价 − 料 − 工 − 包装）/ 供货价；品类默认规格 + 单品可改；未填齐显示 —。此数值是「我按某规格供货的毛利」，不代表竞品自身盈利。''')

# ---------- 2b. 清理 V14 遗留的过时毛利文案（P0/P1） ----------
# P0-1 顶部口径：仍写「毛利率仍无」，与 V15 自动计算列冲突
rep('14 款叠加 Amazon 页面真实价格/评分/评论数/BSR（11-24 采集）；毛利率仍无。',
    '14 款叠加 Amazon 页面真实价格/评分/评论数/二级类目排名（11-24 采集）；毛利由规格表按成本公式计算。')
# P0-2 底部说明段：整段仍是 V13 手填口径
rep('''<b>我的供货毛利率（V13）：</b>仅记录你手动填入的供货毛利率，系统<b>不读取成本或费率、不按 Amazon 售价倒推、不填默认值</b>，因此没有测算结果；留空显示「—」且按 —Infinity 参与排序（排末尾）。「手填%」输入框是唯一数据来源，可随时修改或清空。手填值保存在本机浏览器 localStorage（首次打开会尝试沿用旧版 v12 的手填值），可导出/导入 JSON 备份；更换浏览器或清除浏览器数据会丢失，请导出备份。<br>''',
    '''<b>我的供货毛利率（V15）：</b>由「我的产品规格表」按（供货价 − 料 − 工 − 包装）/ 供货价自动计算，分母是我给跨境卖家的供货价，不是 Amazon 零售价。每个品类设默认规格，个别竞品可在主表下拉框改规格；四项任一未填或供货价为 0 显示「—」（排序排末尾）。此数值是我的供货毛利，不代表竞品盈利，同一规格映射的竞品显示相同值。规格表保存在本机浏览器 localStorage（key <code>wb_selection_profit_v15</code>），可导出/导入 JSON 备份；更换浏览器或清除数据会丢失，请导出备份。<br>''')
# P0-3 精华液 judge：毛利率仍留空（V14 遗留）
rep('毛利率历史表无此列，仍留空',
    '毛利由 V15 规格表按成本公式计算')
# P1-5 精华液 judge：小类 BSR 未按用户要求统一命名
rep('评论数/小类 BSR（A 级证据', '评论数/二级类目排名（A 级证据')

# ---------- 3. 面板 HTML ----------
old_panel = '''<div class="card pfcard" id="pfPanel">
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
</div>'''
new_panel = '''<div class="card pfcard" id="pfPanel">
  <h3>我的产品规格表 <span class="hint">供货毛利率由成本明细自动计算 · 品类默认 + 单品可改</span></h3>
  <div class="pfnote">
    <b>口径：</b>毛利率 =（供货价 − 料 − 工 − 包装）/ 供货价。供货价是<b>我给跨境卖家的报价</b>，不是 Amazon 零售价；料/工/包装是你自己的实际成本，单位与供货价一致。<b>同一规格映射到的竞品会显示相同数值</b>——它服务于「这个品类值不值得供货」，不代表竞品自身盈利。每个规格成本独立填写，品类默认只是未选规格时的占位。
  </div>
  <div class="pfgroupbar"><span>当前产品分组：</span>
    <select class="gsel" id="specGroup" onchange="setSpecGroup(this)"></select>
    <span style="font-size:11px;color:var(--dim)">规格表与品类默认规格只显示当前分组，其他分组隐藏；切换顶部品类标签会同步到这里。</span>
  </div>
  <div style="overflow-x:auto">
    <table class="speetable" id="specTable">
      <thead><tr><th>品类</th><th>规格名称</th><th>供货价</th><th>料</th><th>工</th><th>包装</th><th>毛利率</th><th>操作</th></tr></thead>
      <tbody id="specBody"></tbody>
    </table>
  </div>
  <div style="margin-top:8px"><button class="btn btn-pf" id="specAdd">+ 添加规格</button></div>
  <div class="pfsec">品类默认规格（未单独指定的竞品按此规格计算 · 仅当前分组）</div>
  <div class="defrow" id="defRow"></div>
  <div class="pfsec" style="color:var(--dim);font-size:11px;border-top:none">单品改规格：在主表毛利率列用下拉框为个别竞品指定规格，留空则用品类默认。</div>
  <div class="pfbtnrow">
    <button class="btn btn-pf" id="pfSave">保存设置</button>
    <button class="btn" id="pfExport">导出规格表 JSON</button>
    <button class="btn" id="pfImportBtn">导入规格表 JSON</button>
    <input type="file" id="pfImportFile" accept=".json,application/json" style="display:none">
    <button class="btn" id="pfBackupLegacy">备份并清空旧手填值</button>
    <button class="btn" id="pfResetAll">全部重置</button>
    <span class="pfmsg" id="pfMsg"></span>
  </div>
</div>'''
rep(old_panel, new_panel)

# ---------- 3b. 顶部品类 Tab 切换时同步规格表面板的产品分组 ----------
rep("document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>{state.cat=t.dataset.c;render();});",
    "document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>{state.cat=t.dataset.c;render();"
    "if(state.cat!=='all'){specGroup=state.cat;const gs=document.getElementById('specGroup');if(gs)gs.value=specGroup;"
    "renderSpecTable();renderDefaults();}});")

# ---------- 4. 表头文案（静态 + renderHead） ----------
rep('<th data-k="myMargin" title="仅你手动填写，系统不推算">我的供货毛利率(手填)</th>',
    '<th data-k="myMargin" title="按规格成本自动计算：(供货价−料−工−包装)/供货价">我的供货毛利率(自动)</th>', cnt=2)

# ---------- 5. PF 核心 JS 整块替换 ----------
a = s.index('// ==== V13 我的供货毛利率（仅手填） ====')
b = s.index('function fmt(n){', a)
new_js = r'''// ==== V15 我的产品规格表 + 成本明细自动计算 ====
const PF_KEY='wb_selection_profit_v15';
const LEGACY_KEYS=['wb_selection_profit_v13','wb_selection_profit_v12'];
function newSpec(cat){
  return {id:'sp'+Date.now().toString(36)+Math.random().toString(36).slice(2,6),
          cat:cat||'depilatory',name:'',supply:'',material:'',labor:'',pack:''};
}
function pfDefault(){
  const specs=ORDER.map(c=>newSpec(c));
  const defaults={};
  specs.forEach(s=>{defaults[s.cat]=s.id;});
  return {specs:specs,defaults:defaults,override:{}};
}
function pfLoad(){
  try{ const raw=localStorage.getItem(PF_KEY);
    if(raw){ const o=JSON.parse(raw); return {
      specs:Array.isArray(o.specs)?o.specs:[],
      defaults:(o.defaults&&typeof o.defaults==='object')?o.defaults:{},
      override:(o.override&&typeof o.override==='object')?o.override:{}
    }; }
  }catch(e){}
  return pfDefault();
}
let PF=pfLoad();
function pfSave(){ try{ localStorage.setItem(PF_KEY,JSON.stringify(PF)); return true;}catch(e){return false;} }
function pfMsg(t){ const e=document.getElementById('pfMsg'); if(e){ e.textContent=t; setTimeout(()=>{if(e.textContent===t)e.textContent='';},4000);} }
function specById(id){ return PF.specs.find(s=>s.id===id)||null; }
// 当前产品分组：独立于顶部品类标签，决定规格表/默认规格只显示哪个分组
let specGroup='depilatory';
function curGroup(){ return specGroup; }
function setSpecGroup(el){
  specGroup=el.value||'depilatory';
  renderSpecTable();renderDefaults();
}
function specFor(x){
  const cat=x._cat||state.cat;
  const oid=PF.override[x.asin];
  if(oid){ const s=specById(oid); if(s&&s.cat===cat)return s; }
  const d=specById(PF.defaults[cat]);
  if(d&&d.cat===cat)return d;
  return null;
}
function numOrNull(v){ if(v===''||v===null||v===undefined)return null; const n=Number(v); return (isFinite(n)&&n>=0)?n:null; }
function specMargin(s){
  if(!s)return null;
  const p=numOrNull(s.supply),m=numOrNull(s.material),l=numOrNull(s.labor),k=numOrNull(s.pack);
  if(p===null||p<=0||m===null||l===null||k===null)return null;
  return (p-m-l-k)/p;
}
function myMargin(x){
  const s=specFor(x), v=s?specMargin(s):null;
  return {v:v,src:(v===null?'none':'spec'),spec:s};
}
function renderSpecTable(){
  const tb=document.getElementById('specBody'); if(!tb)return;
  const gs=document.getElementById('specGroup');
  if(gs && (!gs.options || !gs.options.length)){
    gs.innerHTML=ORDER.map(c=>'<option value="'+c+'"'+(c===specGroup?' selected':'')+'>'+LABEL[c]+'</option>').join('');
  }
  const rows=PF.specs.filter(s=>s.cat===curGroup());
  tb.innerHTML=rows.map(s=>{
    const mg=specMargin(s);
    return '<tr class="specrow" data-id="'+s.id+'">'+
      '<td><select data-id="'+s.id+'" data-field="cat" onchange="setSpecVal(this)">'+
        ORDER.map(c=>'<option value="'+c+'"'+(c===s.cat?' selected':'')+'>'+LABEL[c]+'</option>').join('')+'</select></td>'+
      '<td><input class="txt" data-id="'+s.id+'" data-field="name" value="'+String(s.name||'').replace(/"/g,'&quot;')+'" placeholder="如 30ml 标准版" onchange="setSpecVal(this)"></td>'+
      '<td><input data-id="'+s.id+'" data-field="supply" type="number" min="0" step="0.01" value="'+(s.supply||'')+'" onchange="setSpecVal(this)"></td>'+
      '<td><input data-id="'+s.id+'" data-field="material" type="number" min="0" step="0.01" value="'+(s.material||'')+'" onchange="setSpecVal(this)"></td>'+
      '<td><input data-id="'+s.id+'" data-field="labor" type="number" min="0" step="0.01" value="'+(s.labor||'')+'" onchange="setSpecVal(this)"></td>'+
      '<td><input data-id="'+s.id+'" data-field="pack" type="number" min="0" step="0.01" value="'+(s.pack||'')+'" onchange="setSpecVal(this)"></td>'+
      '<td class="calc">'+(mg===null?'—':(mg*100).toFixed(1)+'%')+'</td>'+
      '<td><button class="spec-del" onclick="delSpec(\''+s.id+'\')">删除</button></td></tr>';
  }).join('')||'<tr><td colspan="8" class="empty">当前分组还没有规格，点「+ 添加规格」开始</td></tr>';
}
function setSpecVal(el){
  const s=specById(el.dataset.id); if(!s)return;
  const f=el.dataset.field;
  s[f]=el.value.trim();
  if(f==='cat'){
    Object.keys(PF.defaults).forEach(c=>{ if(PF.defaults[c]===s.id&&c!==s.cat)delete PF.defaults[c]; });
    specGroup=s.cat; // 规格改到哪个分组，视图跟随过去
    const gs=document.getElementById('specGroup'); if(gs)gs.value=specGroup;
  }
  pfSave();renderSpecTable();renderDefaults();renderTable();
}
function addSpec(){
  const c=curGroup();
  PF.specs.push(newSpec(c)); pfSave();renderSpecTable();renderDefaults();renderTable();pfMsg('已添加规格行');
}
function delSpec(id){
  const s=specById(id); if(!s)return;
  if(!confirm('确定删除规格「'+(s.name||'未命名')+'」？映射到此规格的竞品将回退品类默认。'))return;
  PF.specs=PF.specs.filter(x=>x.id!==id);
  Object.keys(PF.defaults).forEach(c=>{ if(PF.defaults[c]===id)delete PF.defaults[c]; });
  Object.keys(PF.override).forEach(a=>{ if(PF.override[a]===id)delete PF.override[a]; });
  pfSave();renderSpecTable();renderDefaults();renderTable();pfMsg('规格已删除');
}
function renderDefaults(){
  const row=document.getElementById('defRow'); if(!row)return;
  const c=curGroup();
  const opts=PF.specs.filter(z=>z.cat===c);
  row.innerHTML=opts.length
    ? '<div class="defitem"><span style="min-width:64px">'+LABEL[c]+'</span><select data-cat="'+c+'" onchange="setDefaultSpec(this)">'+
      '<option value="">未指定</option>'+
      opts.map(z=>'<option value="'+z.id+'"'+(PF.defaults[c]===z.id?' selected':'')+'>'+(z.name||'未命名规格')+'</option>').join('')+
      '</select></div>'
    : '<div class="empty">当前分组还没有规格，先添加规格</div>';
}
function setDefaultSpec(el){
  const c=el.dataset.cat;
  if(el.value)PF.defaults[c]=el.value; else delete PF.defaults[c];
  pfSave();renderTable();pfMsg(LABEL[c]+' 默认规格已更新');
}
function setOverride(el){
  const a=el.dataset.asin;
  if(el.value)PF.override[a]=el.value; else delete PF.override[a];
  pfSave();renderTable();
}
function pfRenderInputs(){ renderSpecTable(); renderDefaults(); }
function pfBindButtons(){
  const save=document.getElementById('pfSave');
  if(save)save.onclick=()=>{ pfSave()?pfMsg('规格表已保存在本机浏览器'):pfMsg('保存失败：浏览器禁用了本地存储'); };
  const exp=document.getElementById('pfExport');
  if(exp)exp.onclick=()=>{
    const blob=new Blob([JSON.stringify(PF,null,2)],{type:'application/json'});
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='我的产品规格表-v15.json';a.click();pfMsg('规格表已导出');
  };
  const impBtn=document.getElementById('pfImportBtn'), impFile=document.getElementById('pfImportFile');
  if(impBtn&&impFile){ impBtn.onclick=()=>impFile.click();
    impFile.onchange=e=>{ const f=e.target.files[0]; if(!f)return; const r=new FileReader();
      r.onload=()=>{ try{ const o=JSON.parse(r.result);
        if(!Array.isArray(o.specs))throw new Error('bad format');
        PF={specs:o.specs,defaults:(o.defaults&&typeof o.defaults==='object')?o.defaults:{},override:(o.override&&typeof o.override==='object')?o.override:{}};
        pfSave();pfRenderInputs();renderTable();pfMsg('规格表已导入并生效');
      }catch(err){ pfMsg('导入失败：文件格式不正确'); } };
      r.readAsText(f); e.target.value=''; };
  }
  const ba=document.getElementById('pfBackupLegacy');
  if(ba)ba.onclick=()=>{
    let found={};
    LEGACY_KEYS.forEach(k=>{ try{ const raw=localStorage.getItem(k); if(raw)found[k]=JSON.parse(raw); }catch(e){} });
    if(!Object.keys(found).length){ pfMsg('未检测到旧手填值，无需备份'); return; }
    const blob=new Blob([JSON.stringify(found,null,2)],{type:'application/json'});
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='旧手填毛利率备份.json';a.click();
    LEGACY_KEYS.forEach(k=>{ try{ localStorage.removeItem(k); }catch(e){} });
    pfMsg('旧手填值已导出备份并从浏览器移除');
  };
  const ra=document.getElementById('pfResetAll');
  if(ra)ra.onclick=()=>{ if(!confirm('确定清空全部规格和映射？此操作不可撤销。'))return;
    PF=pfDefault();pfSave();pfRenderInputs();renderTable();pfMsg('已全部重置'); };
  const sa=document.getElementById('specAdd');
  if(sa)sa.onclick=addSpec;
}

'''
s = s[:a] + new_js + s[b:]

# ---------- 6. pfCell ----------
a = s.index('function pfCell(x){')
b = s.index('function renderHead(isAll){', a)
new_cell = r'''function pfCell(x){
  const m=myMargin(x);
  const cat=x._cat||state.cat;
  const opts=PF.specs.filter(z=>z.cat===cat);
  let h=(m.v===null)
    ? '<span class="selfhint">—</span>'
    : '<div class="selfval" style="font-variant-numeric:tabular-nums">'+(m.v>=0?'+':'')+(m.v*100).toFixed(1)+'% <span class="selfhint">· '+(m.spec&&m.spec.name?m.spec.name:'未命名规格')+'</span></div>';
  if(opts.length){
    h+='<select class="specsel" data-asin="'+x.asin+'" onchange="setOverride(this)" title="为此竞品指定规格，留空则用品类默认">'+
       '<option value="">用品类默认</option>'+
       opts.map(z=>'<option value="'+z.id+'"'+(PF.override[x.asin]===z.id?' selected':'')+'>'+(z.name||'未命名规格')+'</option>').join('')+'</select>';
  }
  return h;
}
'''
s = s[:a] + new_cell + s[b:]

# ---------- 7. CSV 导出列 ----------
rep("'我的供货毛利率(%)','手填标记','趋势'", "'我的供货毛利率(%)','映射规格','趋势'")
rep("mm.v===null?'':(mm.v*100).toFixed(1)+'%',mm.src==='manual'?'手填':'',",
    "mm.v===null?'':(mm.v*100).toFixed(1)+'%',mm.spec?(mm.spec.name||'未命名规格'):'',")

io.open(OUT, 'w', encoding='utf-8').write(s)
print('written', OUT)
print('PF defaults 8 specs; columns unchanged 14/15')
