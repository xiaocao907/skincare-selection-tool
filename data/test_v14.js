// V14 端到端回归测试：在 Node 中用轻量 DOM stub 执行页面脚本
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const ROOT = path.dirname(__dirname);
const html = fs.readFileSync(path.join(ROOT, 'overseas-selection-v14.html'), 'utf8');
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
  localStorage: { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); } },
  document: {
    getElementById: el,
    querySelectorAll(sel) {
      if (sel === '.tab') {
        return Array.from(el('tabs').innerHTML.matchAll(/data-c="([^"]+)"/g)).map(m => { const o = el('tab_' + m[1]); o.dataset = { c: m[1] }; return o; });
      }
      if (sel === '#mainTable th') {
        return Array.from(el('headRow').innerHTML.matchAll(/<th[^>]*data-k="([^"]+)"/g)).map(m => { const o = el('th_' + m[1]); o.dataset = { k: m[1] }; return o; });
      }
      if (sel === '.grouprow') {
        return Array.from(el('tbody').innerHTML.matchAll(/class="grouprow" data-toggle="([^"]+)"/g)).map(m => { const o = el('grp_' + m[1]); o.dataset = { toggle: m[1] }; return o; });
      }
      return [];
    },
    createElement(tag) {
      return { tag, href: '', download: '', click() { captured.push({ download: this.download, href: this.href }); } };
    }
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
ok('页面无被删除指标字样', !/供货价上限|竞品毛利率|supplyCap|capCell|单件毛利|PF\.costs/.test(html));
ok('默认视图表头 8 列', (el('headRow').innerHTML.match(/<th /g) || []).length === 8, el('headRow').innerHTML);
ok('表头含 myMargin 且无 margin/supplyCap',
  /<th data-k="myMargin"/.test(html) && !/<th data-k="margin"/.test(html) && !/<th data-k="supplyCap"/.test(html));
ok('排序下拉无被删选项', !/option value="margin"|option value="supplyCap"/.test(html));
ok('卖家份额卡片与文案已移除', !/卖家份额|id="sellers"/.test(html));
ok('关键词搜索量带「次/月」单位', /次\/月/.test(html) && !/\d+ \/月/.test(html));
ok('9 个 tab（全部商品 + 8 品类）', el('tabs').innerHTML.split('data-c=').length - 1 === 9);

// ---- 审计修复文案 ----
ok('判断卡不再声称未采集差评', !/该品类尚未采集差评原文/.test(html));
ok('精华液趋势改为新品9+数据不足1', /新品 9、数据不足 1/.test(html) && !/其他 10/.test(html));
ok('身体乳残缺句已修复', !/已归一化并（/.test(html) && /已归一化，口径已确认/.test(html));
ok('V14 评分覆盖文案已更新', /唇膜 12\/12/.test(html) && /精华液 58\/58/.test(html) && !/脱毛贴 0\/15/.test(html));
ok('V14 标题与徽标已更新', /跨境护肤品选品决策看板 V14/.test(html) && /V14 评分差评扩样版/.test(html));

// ---- 数据完整性 ----
const data = run('DATA'), order = run('ORDER');
const items = order.reduce((s, k) => s + data[k].items.length, 0);
const words = order.reduce((s, k) => s + data[k].words.length, 0);
ok('商品数 160（7类102 + 精华液58）', items === 160, items);
ok('关键词数 442', words === 442, words);
ok('8 类均有差评', order.every(k => data[k].pain && data[k].pain.negativeCount > 0));
ok('8 类差评均含 ASIN 覆盖字段', order.every(k => Number.isFinite(data[k].pain.coveredAsins) && data[k].pain.coveredAsins > 0));
ok('评分覆盖显著提升', data.serum.items.filter(x => x.stars).length === 58 && data.lipmask.items.filter(x => x.stars).length === 12 && data.waxstrip.items.filter(x => x.stars).length === 13);
ok('全部链接为 amazon.com', order.every(k => data[k].items.every(x => /^https:\/\/www\.amazon\.com\//.test(x.url))));

// ---- 表格渲染 ----
const firstRow = el('tbody').innerHTML.split('<tr>')[1] || '';
ok('数据行 8 个单元格', (firstRow.match(/<td/g) || []).length === 8, (firstRow.match(/<td/g) || []).length);
run("state.q='zzzznotexist';renderTable()");
ok('空结果 colspan=8', /colspan="8"/.test(el('tbody').innerHTML));
run("state.q='';renderTable()");

// ---- 手填毛利率 ----
const first = data[order[0]].items[0];
ok('初始无手填 → 空值', run(`myMargin(DATA.${order[0]}.items[0])`).v === null);
ok('初始单元格显示 — 与输入框', /—/.test(run(`pfCell(DATA.${order[0]}.items[0])`)) && /selfedit/.test(run(`pfCell(DATA.${order[0]}.items[0])`)));
run(`setManualMargin({dataset:{asin:'${first.asin}'},value:'25'})`);
ok('手填 25% 生效', Math.abs(run(`myMargin(DATA.${order[0]}.items[0])`).v - 0.25) < 1e-9);
ok('手填后标注「手填」', /手填/.test(run(`pfCell(DATA.${order[0]}.items[0])`)));
ok('手填值写入 localStorage v13', /wb_selection_profit_v13/.test(Object.keys(store).join(',')));
ok('手填对象只含 manual', Object.keys(JSON.parse(store.wb_selection_profit_v13)).join(',') === 'manual');
run("state.sort='myMargin';renderTable()");
ok('按手填毛利率排序生效', el('tbody').innerHTML.indexOf(first.asin) < el('tbody').innerHTML.indexOf(data[order[0]].items[1].asin));
run(`setManualMargin({dataset:{asin:'${first.asin}'},value:''})`);
ok('清空手填恢复空值', run(`myMargin(DATA.${order[0]}.items[0])`).v === null);

// ---- 导出 ----
run("state.sort='sales';document.getElementById('export').onclick()");
const csv = ctx.__lastBlob.parts[0];
const hdr = csv.split('\n')[0].replace(/^\uFEFF/, '');
ok('CSV 表头 14 列', hdr.split(',').length === 14, hdr);
ok('CSV 无被删列', !/供货价上限|竞品毛利率|单位成本|单件毛利/.test(csv));
ok('CSV 含手填标记列', /手填标记/.test(csv));
run("document.getElementById('pfExport').onclick()");
const exp = JSON.parse(ctx.__lastBlob.parts[0]);
ok('JSON 导出仅 manual', Object.keys(exp).join(',') === 'manual');

// ---- 交互 ----
run("document.getElementById('search').value='Nair';document.getElementById('search').oninput({target:{value:'Nair'}})");
ok('搜索生效', el('tbody').innerHTML.split('<tr>').length - 1 > 0 && /Nair/i.test(el('tbody').innerHTML));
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

// ---- 全部商品合并分组视图 ----
run("state.cat='all';state.q='';state.trend='';state.sort='sales';render()");
ok('全部商品视图提示已显示', /合并分组视图/.test(el('judge').innerHTML) && /160/.test(el('judge').innerHTML));
ok('全部视图表头 9 列含品类且品类列不可排序', (el('headRow').innerHTML.match(/<th /g) || []).length === 9 && /<th title="分组视图按品类固定分组，此列不参与排序">品类<\/th>/.test(el('headRow').innerHTML) && !/data-k="cat"/.test(el('headRow').innerHTML));
ok('8 类判断卡都概述了差评主题', order.every(k => /差评主题/.test(data[k].judge.text)));
const tb = el('tbody').innerHTML;
ok('8 个品类分组行', (tb.match(/class="grouprow"/g) || []).length === 8);
ok('160 条商品行', (tb.match(/data-group="/g) || []).length === 160);
ok('分组标题带品类与数量', /脱毛膏 · 15 款/.test(tb) && /面部精华液 · 58 款/.test(tb));
ok('非表格卡片在合并视图给出提示', /不合并品牌份额/.test(el('brands').innerHTML) && /关键词按品类独立挖掘/.test(el('keywords').innerHTML) && /差评按品类采集/.test(el('pain').innerHTML));
const grp0 = el('grp_' + order[0]);
ok('分组标题可点击折叠', typeof grp0.onclick === 'function');
grp0.onclick();
ok('折叠后该组 15 行隐藏', (el('tbody').innerHTML.match(/style="display:none" data-group="depilatory"/g) || []).length === 15);
grp0.onclick();
ok('再次点击恢复展开', (el('tbody').innerHTML.match(/style="display:none"/g) || []).length === 0);
run("document.getElementById('export').onclick()");
const csvAll = ctx.__lastBlob.parts[0];
ok('全部视图 CSV 15 列含品类', csvAll.split('\n')[0].split(',').length === 15 && csvAll.split('\n')[0].replace(/^\uFEFF/, '').startsWith('品类,'), csvAll.split('\n')[0]);
ok('全部视图 CSV 160 行', csvAll.split('\n').length - 1 === 160);
run("document.getElementById('search').oninput({target:{value:'Nair'}})");
ok('全部视图搜索生效', /Nair/i.test(el('tbody').innerHTML) && (el('tbody').innerHTML.match(/data-group="/g) || []).length < 160);
run("document.getElementById('search').oninput({target:{value:''}})");
run("state.cat='depilatory';render()");

run("document.getElementById('reset').onclick()");
ok('重置恢复销量排序', run('state.sort') === 'sales');

console.log('\nTOTAL', pass, 'pass /', fail, 'fail');
process.exit(fail ? 1 : 0);
