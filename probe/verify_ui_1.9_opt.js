// 1.9 优化项（2026-12-07）运行时验证：直接跑当前源码，验证 14 项改动的真实渲染与交互
const fs = require('fs'), vm = require('vm'), path = require('path');
const ROOT = 'E:/QY';
const html = fs.readFileSync(path.join(ROOT, 'overseas-selection-1.9.html'), 'utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];
let pass = 0, fail = 0;
const ok = (n, c, d) => { if (c) { pass++; console.log('PASS', n); } else { fail++; console.log('FAIL', n, d === undefined ? '' : d); } };

const store = {}, els = {};
function el(id) {
  if (!els[id]) els[id] = {
    id, innerHTML: '', textContent: '', className: '', value: '', dataset: {},
    onclick: null, onchange: null, oninput: null, style: {},
    classList: { _s: new Set(), add(c){this._s.add(c);}, remove(c){this._s.delete(c);}, toggle(c){this._s.has(c)?this._s.delete(c):this._s.add(c);}, contains(c){return this._s.has(c);} },
    querySelectorAll(sel) { return []; }, offsetTop: 0, files: []
  };
  return els[id];
}
const captured = [];
class BlobStub { constructor(parts) { this.parts = parts; } }
const ctx = {
  console,
  localStorage: { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } },
  document: {
    getElementById: el,
    querySelector: s => el('qs_' + s),
    querySelectorAll: s => [],
    createElement: tag => ({ tag, href: '', download: '', click() { captured.push({ download: this.download, href: this.href }); } })
  },
  window: { scrollTo: () => {}, __datasetInfo: null, confirm: () => true },
  Blob: BlobStub, URL: { createObjectURL: b => { ctx.__lastBlob = b; return 'blob:test'; } },
  setTimeout: () => 0, confirm: () => true, alert: m => { ctx.__lastAlert = m; },
  FileReader: function () { this.readAsText = () => {}; },
  Number, String, JSON, Math, Object, Array, isFinite, Date
};
vm.createContext(ctx);
vm.runInContext(code, ctx);
const run = e => vm.runInContext(e, ctx);

console.log('--- A 组文案 ---');
ok('1 体检分母文案已纠正', html.includes('分母＝<b>当前类目全部样本</b>（不随搜索 / 趋势筛选变化）') && !html.includes('分母＝<b>本表过滤后样本'));
ok('2 分字段日期含 MCP 原句', html.includes('销量/趋势为 MCP 同口径刷新（按上方数据集日）') && html.includes('页面评分/主图 12-03') && html.includes('差评原文评论日期见原文、采集日未记录'));
ok('2 数据更新前缀保留', html.includes("<b>数据更新：</b>'+shown"));
ok('4 章节编号连续', html.includes('四、2026-12-03 加款说明') && html.includes('五、推荐榜判定') && html.includes('六、边界'));
ok('5 改良提示文案已改', html.includes('条数＝当前筛选命中次数（多标签）'));
ok('6 搜索框标注仅过滤竞品表', html.includes('（仅过滤竞品表）'));
ok('补 采样上限说明已写入', html.includes('单个 ASIN 样本量差异大（本库 3–100 条）') && html.includes('主题「其他」1235 条占 30%'));

console.log('--- B 组逻辑 ---');
ok('10 备份/恢复按钮与函数', html.includes('id="candBackup"') && html.includes('id="candRestoreFile"') && run('typeof candBackup') === 'function' && run('typeof candRestore') === 'function');
ok('10 localStorage key 未变', html.includes("const CAND_KEY='skincareCandidates_v16'"));
const backupClick = el('candBackup').onclick;
ok('10 备份按钮可点击', typeof backupClick === 'function');
ok('11 候选CSV含卡点原因列', html.includes("'卡点原因'") && html.includes('(x.gateReasons||[]).join'));
ok('11 主表CSV表头仍13列', html.includes("'月销量（估算·误差未知）','增长率(已归一化)'"));
ok('12 榜单开关变量存在', run('typeof showAllBlue') === 'boolean' && run('typeof showAllHot') === 'boolean');
ok('12 默认蓝海仅3款/热卖每类1款', run('hotItems().length') === run('new Set(hotQualifiedAll().map(r=>r.cat)).size'));
ok('13 关键词排序切换器存在', html.includes('id="kwSort"') && run('typeof kwSort') === 'string');
run("kwSort='ratio';renderKeywords();");
ok('13 需供比排序生效', el('keywords').innerHTML.includes('当前 需供比降序'));
run("kwSort='search';renderKeywords();");

console.log('--- C 组增强 ---');
ok('16 差评主题覆盖 X/Y 款', el('pain').innerHTML.includes('覆盖 ') && el('pain').innerHTML.includes('/ '));
ok('16 覆盖分母变量存在', html.includes('const coverDen=sel?1:asinsInPain.length'));
ok('17 价格带板块已渲染', el('priceBand').innerHTML.includes('价格覆盖') && el('priceBand').innerHTML.includes('$10–20'));
ok('17 增长率缺失留空不补0', el('priceBand').innerHTML.includes('增长率缺失') && el('priceBand').innerHTML.includes('显示「—」，不补 0'));
ok('19 蓝海卡点分布已渲染', el('blueRejectBody').innerHTML.includes('卡点分布（多标签，可重叠）') && el('blueRejectBody').innerHTML.includes('仅诊断，不放宽门槛'));

console.log('--- 布局重构 ---');
ok('改良独立卡已渲染', html.includes('data-fold="fcImprove"') && /改良方向 · 差异化卖点线索/.test(html) && el('improve').innerHTML.includes('impCard'));
ok('内层重复头部已删除', !el('improve').innerHTML.includes('improveHead') && !el('improve').innerHTML.includes('人工归纳的推断方向'));
ok('外层卡片已挂精简说明', html.includes('推断非数据结论') && html.includes('核对原文后再用'));
ok('改良框仿关键词行样式', html.includes('.improveBox{padding:2px 0}') && html.includes('.impCard{padding:12px 2px 14px;border-bottom:1px solid rgba(95,105,120,.16)}') && html.includes('.impCard:last-child{border-bottom:none}') && !html.includes('.improveBox{border:'));
ok('四段标签蓝色带冒号', html.includes('.impLine b{flex:0 0 42px;color:var(--blue);font-weight:600}') && html.includes('<b>痛点：</b>') && html.includes('<b>动作：</b>') && html.includes('<b>验证：</b>') && html.includes('<b>卖点：</b>'));
ok('痛点具体内容红字', html.includes('.impLine.painLine span{color:var(--red)}') && html.includes('class="impLine painLine"'));
ok('主题标题红字加粗', html.includes('.impTitle .impThName{color:var(--red);font-weight:700}') && el('improve').innerHTML.includes('class="impThName"'));
ok('条数改右上角徽章', html.includes('.impBadge{flex:0 0 auto') && html.includes('class="impBadge'));
ok('原文独立引用行', html.includes('.impQuote{margin:6px 0 2px 40px') && html.includes('<div class="impQuote"><b>原文：</b>'));
ok('痛点行不再拼原文', !html.includes('hEsc(m.pain)+(qt?'));
ok('改良卡跟随差评筛选', html.includes('painCtx={sorted:sorted,mx:mx,neg:neg};renderImprove()') && html.includes('state.painAsin=e.target.value;renderPain();'));
ok('差评卡已移除改良块', !el('pain').innerHTML.includes('improveBox'));
ok('同尺度趋势已彻底删除', !html.includes('renderTrendCompare') && !html.includes('trendPick') && !html.includes('trendCompare') && !html.includes('同尺度趋势'));
ok('顶部速览已删除', !html.includes('improveTeaser') && !html.includes('teaserJump'));
ok('价格带已换到关键词右侧', html.indexOf('id="fcKeywords"') < html.indexOf('id="fcPriceBand"') && html.indexOf('id="fcPriceBand"') < html.indexOf('id="extraAnalysis"'));
ok('改良在左宽栏、差评在右窄栏且同组', html.indexOf('id="extraAnalysis"') < html.indexOf('id="fcImprove"') && html.indexOf('id="fcImprove"') < html.indexOf('id="fcPain"'));
run("state.cat='all';render();");
ok('all视图改良卡提示切换', el('improve').innerHTML.includes('请切换到具体品类'));
run("state.cat='depilatory';render();");
ok('切回品类改良卡恢复', el('improve').innerHTML.includes('impCard'));

console.log('--- 「其他」固定最末 ---');
const impTitles=[...el('improve').innerHTML.matchAll(/class="impTitle"><span class="impThName">([^<]+)<\/span>/g)].map(m=>m[1].trim());
const painTitles=[...el('pain').innerHTML.matchAll(/class="painth"><span>([^<]+)<\/span>/g)].map(m=>m[1].trim());
ok('改良卡主题含「其他」', impTitles.includes('其他'));
ok('改良卡「其他」排最末', impTitles.length>0 && impTitles[impTitles.length-1]==='其他');
ok('差评卡主题计数含「其他」', painTitles.includes('其他'));
ok('差评卡「其他」排最末', painTitles.length>0 && painTitles[painTitles.length-1]==='其他');
ok('排序差异不影响条数', impTitles.length===painTitles.length);

console.log('\n运行时验证: ' + pass + ' pass / ' + fail + ' fail');
process.exit(fail ? 1 : 0);
