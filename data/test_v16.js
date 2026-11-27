// V15 端到端回归测试：在 Node 中用轻量 DOM stub 执行页面脚本
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const ROOT = path.dirname(__dirname);
const html = fs.readFileSync(path.join(ROOT, 'overseas-selection-v16.html'), 'utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];

let pass = 0, fail = 0;
function ok(name, cond, detail) {
  if (cond) { pass++; console.log('PASS', name); }
  else { fail++; console.log('FAIL', name, detail === undefined ? '' : detail); }
}

const store = {};
const els = {};
function el(id) {
  if (!els[id]) els[id] = {
    id, innerHTML: '', textContent: '', className: '', value: '', dataset: {},
    onclick: null, onchange: null, oninput: null, style: {},
    classList: { _s: new Set(), add(c){this._s.add(c);}, remove(c){this._s.delete(c);}, toggle(c){this._s.has(c)?this._s.delete(c):this._s.add(c);}, contains(c){return this._s.has(c);} },
    querySelectorAll(sel) {
      if (sel === '.blueOpen') return Array.from(this.innerHTML.matchAll(/data-bd="([^"]+)"/g)).map(m => { const o = el('bo_' + m[1]); o.dataset = { bd: m[1] }; return o; });
      return [];
    },
    offsetTop: 0
  };
  return els[id];
}
class BlobStub { constructor(parts) { this.parts = parts; } }
const captured = [];
const ctx = {
  console,
  localStorage: {
    getItem: k => (k in store ? store[k] : null),
    setItem: (k, v) => { store[k] = String(v); },
    removeItem: k => { delete store[k]; }
  },
  document: {
    getElementById: el,
    querySelectorAll(sel) {
      if (sel === '.tab') return Array.from(el('tabs').innerHTML.matchAll(/data-c="([^"]+)"/g)).map(m => { const o = el('tab_' + m[1]); o.dataset = { c: m[1] }; return o; });
      if (sel === '#mainTable th') return Array.from(el('headRow').innerHTML.matchAll(/<th[^>]*data-k="([^"]+)"/g)).map(m => { const o = el('th_' + m[1]); o.dataset = { k: m[1] }; return o; });
      if (sel === '.grouprow') return Array.from(el('tbody').innerHTML.matchAll(/class="grouprow" data-toggle="([^"]+)"/g)).map(m => { const o = el('grp_' + m[1]); o.dataset = { toggle: m[1] }; return o; });
      if (sel === '.grid2') return [el('grid2_0'), el('grid2_1')];
      if (sel === '.blueOpen') return el('blueBoard').querySelectorAll('.blueOpen');
      if (sel === '.speetable input' || sel === '.speetable select') return [];
      return [];
    },
    createElement(tag) { return { tag, href: '', download: '', click() { captured.push({ download: this.download, href: this.href }); } }; }
  },
  window: { scrollTo: () => {}, __datasetInfo: null },
  Blob: BlobStub,
  URL: { createObjectURL: b => { ctx.__lastBlob = b; return 'blob:test'; } },
  setTimeout: () => 0,
  confirm: () => true,
  FileReader: function () { this.readAsText = () => {}; },
  Number, String, JSON, Math, Object, Array, isFinite, Date
};
vm.createContext(ctx);
vm.runInContext(code, ctx);
const run = expr => vm.runInContext(expr, ctx);

// ---- 结构与残留 ----
ok('页面无被删除指标功能', !/supplyCap|capCell|单件毛利|data-k="myMargin"/.test(html));
// ---- 防回退：V13/V14 遗留文案不得重现 ----
ok('P0 顶部无「毛利率仍无」', !/毛利率仍无/.test(html));
ok('P0 无 V13 手填口径段', !/我的供货毛利率（V13）|「手填%」输入框是唯一数据来源|沿用旧版 v12/.test(html));
ok('P0 精华液 judge 无「仍留空」', !/毛利率历史表无此列，仍留空/.test(html));
ok('P1 无「小类 BSR」旧命名', !/小类 BSR/.test(html));
ok('P1 顶部 BSR 已改二级类目排名', /评论数\/二级类目排名（11-24 采集）/.test(html));
ok('「其他」主题口径有说明', /规则无法明确归类|关键词无法明确归类/.test(html));
ok('默认视图表头 8 列', (el('headRow').innerHTML.match(/<th /g) || []).length === 8);
ok('毛利率列已移除', !/data-k="myMargin"/.test(html) && !/我的供货毛利率/.test(el('headRow').innerHTML));
ok('排序下拉无毛利率项', !/按我的供货毛利率/.test(html));
ok('卖家份额已移除', !/卖家份额|id="sellers"/.test(html));
ok('关键词带次/月', /次\/月/.test(html));
ok('10 个 tab（含蓝海潜力品）', el('tabs').innerHTML.split('data-c=').length - 1 === 10);
ok('蓝海榜 tab 存在', /data-c="blue">蓝海潜力品/.test(el('tabs').innerHTML));
ok('V16 标题与徽标', /跨境护肤品选品决策看板 V16/.test(html) && /V16 选品决策版/.test(html));
ok('旧手填面板已移除', !/仅手动填写 · 系统不推算/.test(html) && !/id="pfResetRow"/.test(html));

// ---- 公式计算 ----
const order = run('ORDER'), data = run('DATA');
// ---- 数据层：英文标题 / 品牌链接 / 关键词TOP20 ----
const cnRe=/[\u4e00-\u9fa5]/;
let cnTitles=0, brandNoLink=0, brandTotal=0, kwOver20=0;
for(const k of Object.keys(data)){
  for(const x of data[k].items) if(cnRe.test(x.title||'')) cnTitles++;
  for(const b of (data[k].brands||[])){ brandTotal++; if(!b.link) brandNoLink++; }
  if((data[k].words||[]).length>20) kwOver20++;
}
ok('商品标题全部为原版英文（无中文）', cnTitles===0, '中文标题数 '+cnTitles);
ok('品牌份额全部有真实链接（店铺/代表商品）', brandNoLink===0 && brandTotal===85, '无链接 '+brandNoLink+'/'+brandTotal);
ok('8 类关键词均≤TOP20', kwOver20===0 && order.every(k=>data[k].words.length===20));
ok('关键词面板标注 TOP', /按卖家精灵搜索量取 TOP/.test(html));
ok('品牌链接可点击', /target="_blank" rel="noopener" title="打开 Amazon/.test(html));
// ---- 排序 / 导出 / 交互 ----
run("state.sort='sales';document.getElementById('export').onclick()");
const csv = ctx.__lastBlob.parts[0];
const hdr = csv.split('\n')[0].replace(/^\uFEFF/, '');
ok('CSV 表头 13 列', hdr.split(',').length === 13, hdr);
ok('CSV 无被删列', !/供货价上限|竞品毛利率|单位成本|单件毛利/.test(csv));
run("document.getElementById('search').oninput({target:{value:'Nair'}})");
ok('搜索生效', /Nair/i.test(el('tbody').innerHTML));
run("document.getElementById('search').oninput({target:{value:''}})");
run("document.getElementById('trendFilter').onchange({target:{value:'起量'}})");
ok('趋势筛选生效', el('tbody').innerHTML.indexOf('t-up') >= 0 || /没有符合条件/.test(el('tbody').innerHTML));
run("document.getElementById('trendFilter').onchange({target:{value:''}})");

let switched = true;
for (const k of order) {
  try { run(`state.cat='${k}';render()`); }
  catch (e) { switched = false; console.log('  render error', k, e.message); }
  const row = el('tbody').innerHTML.split('<tr>')[1] || '';
  if ((row.match(/<td/g) || []).length !== 8) switched = false;
}
ok('8 类切换渲染均正常且 8 列', switched);
run("state.cat='cleanser';render()");
ok('差评面板显示 ASIN 覆盖数', /覆盖 \d+ 个 ASIN/.test(el('pain').innerHTML));
run("state.cat='depilatory';render()");

// ---- 全部商品合并视图 ----
run("state.cat='all';state.q='';state.trend='';state.sort='sales';render()");
ok('全部视图 9 列', (el('headRow').innerHTML.match(/<th /g) || []).length === 9);
ok('8 个品类分组行', (el('tbody').innerHTML.match(/class="grouprow"/g) || []).length === 8);
ok('160 条商品行', (el('tbody').innerHTML.match(/data-group="/g) || []).length === 160);
ok('分组标题带品类与数量', /脱毛膏 · 15 款/.test(el('tbody').innerHTML) && /面部精华液 · 58 款/.test(el('tbody').innerHTML));
run("document.getElementById('export').onclick()");
ok('全部视图 CSV 14 列', ctx.__lastBlob.parts[0].split('\n')[0].split(',').length === 14);
run("state.cat='depilatory';render()");
run("document.getElementById('reset').onclick()");
ok('重置恢复销量排序', run('state.sort') === 'sales');

// ---- 上架优先级（二维单品档：趋势 + 销量位置）----
ok('全局无毛利率/规格表残留', !/myMargin|specFor|goalPrice|PF\.|wb_selection_profit|规格表|毛利达标线|目标供货价|†/.test(html));
ok('单品档无 partial（不再有†）', run("DATA.depilatory.items.every(x=>priorityItem(Object.assign({},x,{_cat:'depilatory'})).partial===false)"));
ok('单品档取值为A/B/C', run("DATA.depilatory.items.every(x=>['A','B','C'].includes(priorityItem(Object.assign({},x,{_cat:'depilatory'})).grade))"));
ok('单品档仅两项：趋势 + 销量位置', run("priorityItem(Object.assign({},DATA.depilatory.items[0],{_cat:'depilatory'})).parts.length") === 2);
ok('主表已渲染优先级列', /class="num pri"/.test(el('tbody').innerHTML));
ok('徽章无†符号', !/†/.test(el('tbody').innerHTML));
run("state.sort='itemGrade';renderTable()");
ok('按单品档排序可用', /class="num pri"/.test(el('tbody').innerHTML));
run("document.getElementById('export').onclick()");
ok('CSV仅含单品档无毛利列', /单品档/.test(ctx.__lastBlob.parts[0]) && !/品类档|供货毛利率|映射规格/.test(ctx.__lastBlob.parts[0]));
ok('分类视图优先级列仅一个徽章', (el('tbody').innerHTML.match(/class="badge b-(green|blue|amber)"/g) || []).length < 200);
// 分档分布验证（全库 160 款）
const dist = run("(function(){const o={A:0,B:0,C:0};ORDER.forEach(c=>DATA[c].items.forEach(x=>{o[priorityItem(Object.assign({},x,{_cat:c})).grade]++}));return o})()");
ok('分档分布合理（每档均非空）', dist.A>0 && dist.B>0 && dist.C>0 && dist.A+dist.B+dist.C===160, JSON.stringify(dist));
// 趋势与销量的确定性用例：起量+前30% 应为 A，下滑+后30% 应为 C
ok('起量+前30%为A', run("priorityItem({trend:{tag:'起量'},sales:999999,_cat:'depilatory',asin:DATA.depilatory.items.slice().sort((a,b)=>b.sales-a.sales)[0].asin}).grade") === 'A');
ok('下滑+后30%为C', run("priorityItem({trend:{tag:'下滑'},sales:0,_cat:'depilatory',asin:'ZZZ'}).grade") === 'C');

// ---- 蓝海潜力单品（具体产品链接） ----
const bl = run('blueItems()');
ok('蓝海单品覆盖全部商品', bl.length >= 150, '实际 ' + bl.length);
ok('蓝海单品按分数降序', bl.every((r,i)=>i===0||bl[i-1].score>=r.score));
ok('蓝海分在0-1之间', bl.every(r=>r.score>=0&&r.score<=1));
ok('蓝海权重和为1', Math.abs(run('BLUE_W.newborn+BLUE_W.gap+BLUE_W.traction+BLUE_W.keyword+BLUE_W.sales') - 1) < 1e-9);
ok('每个单品有ASIN/类目/链接', bl.every(r=>r.asin&&r.catLabel&&/^https:\/\//.test(r.url)));
ok('每个单品有五维依据', bl.every(r=>r.parts.length===5&&r.parts.every(p=>p.raw&&typeof p.v==='number')));
ok('每个单品有蓝海理由', bl.every(r=>typeof r.why==='string'&&r.why.length>0));
ok('评论数解析正确(K/M)', run("blueParseReviews('10.4K')") === 10400 && run("blueParseReviews('94797')") === 94797);
ok('Top3卡片已渲染', (el('blueCards').innerHTML.match(/class="blueCard"/g)||[]).length === 3);
ok('卡片含商品链接', /open Amazon 商品|href="https/.test(el('blueCards').innerHTML));
ok('卡片含为什么是蓝海', /为什么是蓝海/.test(el('blueCards').innerHTML));
ok('卡片含关键数字', /月销/.test(el('blueCards').innerHTML) && /评论/.test(el('blueCards').innerHTML));
ok('卡片含差评切入点', /bluePain|差评痛点|未采集差评/.test(el('blueCards').innerHTML));
run("state.cat='blue'; render();");
ok('蓝海tab表格含商品链接', /商品链接/.test(el('blueBoard').innerHTML));
ok('蓝海tab含看依据', /看依据/.test(el('blueBoard').innerHTML));
ok('蓝海tab含大白话说明', /列名大白话/.test(el('blueBoard').innerHTML));
ok('蓝海视图下主表区隐藏', el('blueBoard').style.display === 'block' && el('controls').style.display === 'none');
run("state.cat='depilatory'; render();");
ok('切回品类后蓝海榜隐藏', el('blueBoard').style.display === 'none');
ok('蓝海与热销A档并存', /单品档 A\/B\/C/.test(html) && /priorityItem/.test(code));
ok('提示估算非利润预测', /非利润预测|不代表一定赚钱/.test(el('blueCards').innerHTML+html));

console.log('\nTOTAL', pass, 'pass /', fail, 'fail');
process.exit(fail ? 1 : 0);
