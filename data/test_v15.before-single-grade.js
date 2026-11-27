// V15 端到端回归测试：在 Node 中用轻量 DOM stub 执行页面脚本
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const ROOT = path.dirname(__dirname);
const html = fs.readFileSync(path.join(ROOT, 'overseas-selection-v15.html'), 'utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];

let pass = 0, fail = 0;
function ok(name, cond, detail) {
  if (cond) { pass++; console.log('PASS', name); }
  else { fail++; console.log('FAIL', name, detail === undefined ? '' : detail); }
}

const store = {};
const els = {};
function el(id) {
  if (!els[id]) els[id] = { id, innerHTML: '', textContent: '', className: '', value: '', dataset: {}, onclick: null, onchange: null, oninput: null };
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
      if (sel === '.speetable input' || sel === '.speetable select') return [];
      return [];
    },
    createElement(tag) { return { tag, href: '', download: '', click() { captured.push({ download: this.download, href: this.href }); } }; }
  },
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
ok('页面无被删除指标字样', !/供货价上限|竞品毛利率|supplyCap|capCell|单件毛利/.test(html));
// ---- 防回退：V13/V14 遗留文案不得重现 ----
ok('P0 顶部无「毛利率仍无」', !/毛利率仍无/.test(html));
ok('P0 无 V13 手填口径段', !/我的供货毛利率（V13）|「手填%」输入框是唯一数据来源|沿用旧版 v12/.test(html));
ok('P0 精华液 judge 无「仍留空」', !/毛利率历史表无此列，仍留空/.test(html));
ok('P1 无「小类 BSR」旧命名', !/小类 BSR/.test(html));
ok('P1 顶部 BSR 已改二级类目排名', /评论数\/二级类目排名（11-24 采集）/.test(html));
ok('「其他」主题口径有说明', /规则无法明确归类|关键词无法明确归类/.test(html));
ok('默认视图表头 9 列', (el('headRow').innerHTML.match(/<th /g) || []).length === 9);
ok('表头为自动毛利率', /<th data-k="myMargin"/.test(html) && /我的供货毛利率\(自动\)/.test(el('headRow').innerHTML));
ok('排序下拉为自动', /按我的供货毛利率\(自动\)排序/.test(html) && !/按我的供货毛利率\(手填\)排序/.test(html));
ok('卖家份额已移除', !/卖家份额|id="sellers"/.test(html));
ok('关键词带次/月', /次\/月/.test(html));
ok('9 个 tab', el('tabs').innerHTML.split('data-c=').length - 1 === 9);
ok('V15 标题与徽标', /跨境护肤品选品决策看板 V15/.test(html) && /V15 规格成本版/.test(html));
ok('旧手填面板已移除', !/仅手动填写 · 系统不推算/.test(html) && !/id="pfResetRow"/.test(html));

// ---- 新面板结构 ----
ok('规格表 DOM 存在', /id="specBody"/.test(html) && /id="defRow"/.test(html) && /id="pfBackupLegacy"/.test(html));
ok('口径说明为供货价公式', /供货价 − 料 − 工 − 包装/.test(html) && /我给跨境卖家的报价/.test(html));
ok('初始 8 个品类规格', run('PF.specs.length') === 8, run('PF.specs.length'));
ok('初始每品类一个默认规格', run('ORDER.every(c=>PF.specs.some(s=>s.id===PF.defaults[c]&&s.cat===c))'));
ok('规格表按产品分组只渲染当前1组', (el('specBody').innerHTML.match(/class="specrow"/g) || []).length === 1);
ok('品类默认下拉按分组只渲染1个', (el('defRow').innerHTML.match(/data-cat=/g) || []).length === 1);
ok('产品分组选择器已渲染8组', (el('specGroup').innerHTML.match(/<option/g) || []).length === 8);
ok('已删除针对痛点列', !/<th>针对痛点<\/th>/.test(html) && !/thchip|painThemes|toggleSpecTheme|个规格覆盖/.test(html));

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
const first = data[order[0]].items[0];
const sid = run('PF.specs[0].id');
ok('未填成本 → 空值', run(`myMargin(DATA.${order[0]}.items[0])`).v === null);
ok('未填单元格显示 — 与规格下拉', /—/.test(run(`pfCell(DATA.${order[0]}.items[0])`)) && /specsel/.test(run(`pfCell(DATA.${order[0]}.items[0])`)));
run(`setSpecVal({dataset:{id:'${sid}',field:'supply'},value:'100'})`);
run(`setSpecVal({dataset:{id:'${sid}',field:'material'},value:'40'})`);
ok('缺成本项仍为空', run(`myMargin(DATA.${order[0]}.items[0])`).v === null);
run(`setSpecVal({dataset:{id:'${sid}',field:'labor'},value:'20'})`);
run(`setSpecVal({dataset:{id:'${sid}',field:'pack'},value:'10'})`);
ok('公式 (100-40-20-10)/100=30%', Math.abs(run(`myMargin(DATA.${order[0]}.items[0])`).v - 0.3) < 1e-9, run(`myMargin(DATA.${order[0]}.items[0])`).v);
ok('单元格显示 30% 与规格名', /30\.0%/.test(run(`pfCell(DATA.${order[0]}.items[0])`)) && /specsel/.test(run(`pfCell(DATA.${order[0]}.items[0])`)));
ok('规格表毛利率列显示 30%', /30\.0%/.test(el('specBody').innerHTML));
run(`setSpecVal({dataset:{id:'${sid}',field:'supply'},value:'0'})`);
ok('供货价为 0 → 空值（不除零）', run(`myMargin(DATA.${order[0]}.items[0])`).v === null);
run(`setSpecVal({dataset:{id:'${sid}',field:'supply'},value:'100'})`);

// ---- 产品分组 ↔ 规格表筛选联动 ----
run("setSpecGroup({value:'lipmask'})");
ok('切换分组后规格表只显示该组规格', run("PF.specs.filter(s=>s.cat==='lipmask').length") === (el('specBody').innerHTML.match(/class="specrow"/g) || []).length);
ok('切换分组后默认规格区为该组', /唇膜/.test(el('defRow').innerHTML) && !/脱毛膏/.test(el('defRow').innerHTML));
run("addSpec()");
ok('添加规格归属当前分组', run('PF.specs[PF.specs.length-1].cat') === 'lipmask');
const sidT = run('PF.specs[PF.specs.length-1].id');
run(`delSpec('${sidT}')`);
run("setSpecGroup({value:'depilatory'})");
ok('切回脱毛膏分组规格表恢复该组', (el('specBody').innerHTML.match(/class="specrow"/g) || []).length === 1);

// ---- 品类默认 + 单品覆盖 ----
run("state.cat='depilatory';addSpec()");
ok('添加规格后为 9 个', run('PF.specs.length') === 9);
const sid2 = run('PF.specs[8].id');
run(`setSpecVal({dataset:{id:'${sid2}',field:'cat'},value:'depilatory'})`);
['supply:200', 'material:100', 'labor:50', 'pack:10'].forEach(p => {
  const [f, v] = p.split(':');
  run(`setSpecVal({dataset:{id:'${sid2}',field:'${f}'},value:'${v}'})`);
});
run(`setDefaultSpec({dataset:{cat:'depilatory'},value:'${sid}'})`);
ok('品类默认规格生效（30%）', Math.abs(run(`myMargin(DATA.depilatory.items[0])`).v - 0.3) < 1e-9);
run(`setOverride({dataset:{asin:'${first.asin}'},value:'${sid2}'})`);
ok('单品覆盖生效（20%）', Math.abs(run(`myMargin(DATA.depilatory.items[0])`).v - 0.2) < 1e-9, run(`myMargin(DATA.depilatory.items[0])`).v);
ok('覆盖写入 override', run(`PF.override['${first.asin}']`) === sid2);
run(`setOverride({dataset:{asin:'${first.asin}'},value:''})`);
ok('清除覆盖回退品类默认（30%）', Math.abs(run(`myMargin(DATA.depilatory.items[0])`).v - 0.3) < 1e-9);
run(`delSpec('${sid2}')`);
ok('删除规格后回到 8 个', run('PF.specs.length') === 8);

// ---- 存储与备份 ----
ok('新 key 为 v15', /wb_selection_profit_v15/.test(Object.keys(store).join(',')));
ok('新结构含 specs/defaults/override/target', ['specs','defaults','override','target'].every(k => k in JSON.parse(store.wb_selection_profit_v15)));
store['wb_selection_profit_v13'] = JSON.stringify({ manual: { [first.asin]: 0.42 } });
run("document.getElementById('pfBackupLegacy').onclick()");
const backup = JSON.parse(ctx.__lastBlob.parts[0]);
ok('旧值备份含 v13 manual', !!backup.wb_selection_profit_v13 && backup.wb_selection_profit_v13.manual[first.asin] === 0.42);
ok('备份后旧 key 已移除', !('wb_selection_profit_v13' in store));
run("document.getElementById('pfExport').onclick()");
const exp = JSON.parse(ctx.__lastBlob.parts[0]);
ok('规格表导出结构正确', Array.isArray(exp.specs) && exp.specs.length === 8 && !!exp.defaults && !!exp.override);

// ---- 排序 / 导出 / 交互 ----
run("state.sort='myMargin';state.desc=true;renderTable()");
ok('按自动毛利率排序不报错', /<tr/.test(el('tbody').innerHTML));
run("state.sort='sales';document.getElementById('export').onclick()");
const csv = ctx.__lastBlob.parts[0];
const hdr = csv.split('\n')[0].replace(/^\uFEFF/, '');
ok('CSV 表头 16 列', hdr.split(',').length === 16, hdr);
ok('CSV 无被删列', !/供货价上限|竞品毛利率|单位成本|单件毛利/.test(csv));
ok('CSV 含映射规格列非手填标记', /映射规格/.test(csv) && !/手填标记/.test(csv));
ok('CSV 毛利率为 30.0%', /30\.0%/.test(csv));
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
  if ((row.match(/<td/g) || []).length !== 9) switched = false;
}
ok('8 类切换渲染均正常且 9 列', switched);
run("state.cat='cleanser';render()");
ok('差评面板显示 ASIN 覆盖数', /覆盖 \d+ 个 ASIN/.test(el('pain').innerHTML));
run("state.cat='depilatory';render()");

// ---- 全部商品合并视图 ----
run("state.cat='all';state.q='';state.trend='';state.sort='sales';render()");
ok('全部视图 10 列', (el('headRow').innerHTML.match(/<th /g) || []).length === 10);
ok('8 个品类分组行', (el('tbody').innerHTML.match(/class="grouprow"/g) || []).length === 8);
ok('160 条商品行', (el('tbody').innerHTML.match(/data-group="/g) || []).length === 160);
ok('分组标题带品类与数量', /脱毛膏 · 15 款/.test(el('tbody').innerHTML) && /面部精华液 · 58 款/.test(el('tbody').innerHTML));
run("document.getElementById('export').onclick()");
ok('全部视图 CSV 17 列', ctx.__lastBlob.parts[0].split('\n')[0].split(',').length === 17);
run("state.cat='depilatory';render()");
run("document.getElementById('reset').onclick()");
ok('重置恢复销量排序', run('state.sort') === 'sales');

// ---- 上架优先级（双层档位）----
ok('未填达标线时品类档全带†', run('ORDER.every(k=>priorityCat(k).partial)'));
ok('主表已渲染优先级列', /class="num pri"/.test(el('tbody').innerHTML));
run("setTargetMargin({value:'30',trim(){return this.value}})");
ok('达标线写入并持久化', run('PF.target') === '30' && JSON.parse(store['wb_selection_profit_v15']).target === '30');
run("PF.specs.forEach(s=>{s.supply='100';s.material='40';s.labor='20';s.pack='10'})");
ok('成本填齐后品类档无†', run('ORDER.every(k=>!priorityCat(k).partial)'));
ok('单品档取值为A/B/C', run("DATA.depilatory.items.every(x=>['A','B','C'].includes(priorityItem(Object.assign({},x,{_cat:'depilatory'})).grade))"));
run("state.sort='itemGrade';renderTable()");
ok('按单品档排序可用', /class="num pri"/.test(el('tbody').innerHTML));
run("document.getElementById('export').onclick()");
ok('CSV含品类档与单品档', /品类档/.test(ctx.__lastBlob.parts[0]) && /单品档/.test(ctx.__lastBlob.parts[0]));
run("setTargetMargin({value:'',trim(){return this.value}})");
ok('清空达标线后档位恢复†', run('ORDER.every(k=>priorityCat(k).partial)'));

console.log('\nTOTAL', pass, 'pass /', fail, 'fail');
process.exit(fail ? 1 : 0);
