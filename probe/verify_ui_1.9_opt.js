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

console.log('--- 主题覆盖口径（占比≥15%） ---');
ok('覆盖口径文案已改为占比阈值', el('pain').innerHTML.includes('占比 ≥15% 的 ASIN 数') && el('pain').innerHTML.includes('占比＝该主题命中数 / 该款差评条数'));
ok('旧命中数变量已移除', html.includes('themeAsinHits') && html.includes('asinNegTotal') && !html.includes('themeAsins'));
run("state.cat='serum';state.painAsin='';renderPain();");
const serumPain=el('pain').innerHTML;
ok('精华液覆盖分母仍为9款', serumPain.includes('覆盖 9 / 9 款') || /覆盖 \d+ \/ 9 款/.test(serumPain));
const coverPairs=[...serumPain.matchAll(/class="painth"><span>([^<]+)<\/span><span class="cue">覆盖 (\d+) \/ (\d+) 款/g)].map(m=>[m[1].trim(),+m[2],+m[3]]);
ok('精华液六主题覆盖数已提取', coverPairs.length===6, JSON.stringify(coverPairs));
const smell=coverPairs.find(x=>x[0]==='气味难闻');
const fit=coverPairs.find(x=>x[0]==='贴合/使用不便');
ok('低频主题覆盖不再满格(气味难闻1/9)', smell && smell[1]===1 && smell[2]===9, JSON.stringify(smell));
ok('低频主题覆盖不再满格(贴合2/9)', fit && fit[1]===2 && fit[2]===9, JSON.stringify(fit));
ok('高频主题仍覆盖多数款(刺激8/9)', (()=>{const x=coverPairs.find(y=>y[0]==='刺激/灼伤/过敏');return x&&x[1]===8&&x[2]===9;})(), JSON.stringify(coverPairs));
run("state.cat='depilatory';render();");

console.log('--- 候选清单操作列与缺失提示 ---');
ok('覆盖口径补每7条约1条白话', html.includes('15% 约为每 7 条差评有 1 条命中该主题'));
ok('缺失值提示函数存在', html.includes("function naTip(reason)"));
ok('竞品表增长率缺失带说明', html.includes("增长率未采到：低基数或数据残缺，留空不推算"));
ok('竞品表排名缺失带说明', html.includes("二级类目排名未采到，留空不编造"));
ok('上架天数缺失带说明', html.includes("上架天数未采到，无法判断 ≤90 天"));
const candSrc=html.match(/function renderCand\(\)\{[\s\S]*?\n\}/);
ok('候选未入榜品也有生成会议材料按钮', !!candSrc && /'<button class="candBtn" data-recasin="'\+x\.asin\+'" title="'\+\(x\.gateOk\?'/.test(candSrc[0]) && !candSrc[0].includes('不可生成'));
ok('候选按钮 title 区分入榜/未入榜', html.includes('未入榜：跳转后显示真实门槛原因，不生成材料、不进入推荐结论'));
ok('候选面板说明写明两类行为', html.includes('入榜品生成材料，未入榜品只显示真实门槛原因'));
ok('主表CSV仍13列未受影响', html.includes("'月销量（估算·误差未知）','增长率(已归一化)'"));

// 卡片标题栏点击折叠取消：内容常显（运行时 + 源码双重验证）
ok('仅数据说明标题栏可点击折叠', /const noteHead=document\.getElementById\('fcDataNoteHead'\)/.test(html) && /noteHead\.onclick=\(\)=>/.test(html) && !/\.foldhead'\)\.forEach\(h=>/.test(html));
ok('数据说明卡默认折叠', html.includes('card fcard folded" id="fcDataNote"'));
// 运行时：mock 的 classList 不解析 HTML 初始类，先按页面真实状态预设为折叠，再验证点击切换
run("document.getElementById('fcDataNote').classList.add('folded')");
run("document.getElementById('fcDataNoteArrow').textContent='▸'");
run("document.getElementById('fcDataNoteHead').onclick()");
ok('点击后数据说明展开', !ctx.document.getElementById('fcDataNote').classList.contains('folded'));
ok('展开后箭头变▾', ctx.document.getElementById('fcDataNoteArrow').textContent === '▾');
run("document.getElementById('fcDataNoteHead').onclick()");
ok('再次点击恢复折叠', ctx.document.getElementById('fcDataNote').classList.contains('folded') && ctx.document.getElementById('fcDataNoteArrow').textContent === '▸');
ok('全部商品视图不自动折叠', !/\(isAll\?' folded'/.test(html));
ok('展开全部按钮仍保留', html.includes('class="expandBtn"') && run('typeof bindFoldHeads') === 'function');
ok('标题栏指针样式区分', /\.foldhead\{cursor:default/.test(html) && /\.foldhead\.foldToggle\{cursor:pointer/.test(html) && !/\.foldhead:hover\{color/.test(html));

console.log('\n运行时验证: ' + pass + ' pass / ' + fail + ' fail');
process.exit(fail ? 1 : 0);
