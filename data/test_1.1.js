// V15 端到端回归测试：在 Node 中用轻量 DOM stub 执行页面脚本
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const ROOT = path.dirname(__dirname);
const html = fs.readFileSync(path.join(ROOT, 'overseas-selection-1.1.html'), 'utf8');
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
      if (sel === '.blueOpen') return Array.from(this.innerHTML.matchAll(/data-bd="([^"]+)"/g)).map(m => { const o = el('bo_' + m[1]); o.dataset = { bd: m[1] }; return o; }).concat(Array.from(this.innerHTML.matchAll(/data-hd="([^"]+)"/g)).map(m => { const o = el('ho_' + m[1]); o.dataset = { hd: m[1] }; return o; }));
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
    querySelector(sel) { return el('qs_' + sel); },
    querySelectorAll(sel) {
      if (sel === '.tab') return Array.from(el('tabs').innerHTML.matchAll(/data-c="([^"]+)"/g)).map(m => { const o = el('tab_' + m[1]); o.dataset = { c: m[1] }; return o; });
      if (sel === '#mainTable th') return Array.from(el('headRow').innerHTML.matchAll(/<th[^>]*data-k="([^"]+)"/g)).map(m => { const o = el('th_' + m[1]); o.dataset = { k: m[1] }; return o; });
      if (sel === '.grouprow') return Array.from(el('tbody').innerHTML.matchAll(/class="grouprow" data-toggle="([^"]+)"/g)).map(m => { const o = el('grp_' + m[1]); o.dataset = { toggle: m[1] }; return o; });
      if (sel === '.grid2') return [el('grid2_0'), el('grid2_1')];
      if (sel === '.blueOpen') return el('blueInlineCards').querySelectorAll('.blueOpen').concat(el('hotInlineCards').querySelectorAll('.blueOpen'));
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
ok('9 个 tab（全部商品+8品类，无独立蓝海/热卖）', el('tabs').innerHTML.split('data-c=').length - 1 === 9);
ok('蓝海/热卖已无独立 tab', !/data-c="blue"|data-c="hot"/.test(el('tabs').innerHTML));
ok('全部商品分组 tab 存在', /data-c="all">全部商品（分组）/.test(el('tabs').innerHTML));
ok('1.1 标题与徽标', /跨境护肤品选品决策看板 1\.1/.test(html) && /1\.1 选品决策版/.test(html));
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
ok('主表已渲染优先级列', /class="num pri numcol"/.test(el('tbody').innerHTML));
ok('徽章无†符号', !/†/.test(el('tbody').innerHTML));
run("state.sort='itemGrade';renderTable()");
ok('按单品档排序可用', /class="num pri numcol"/.test(el('tbody').innerHTML));
run("document.getElementById('export').onclick()");
ok('CSV仅含单品档无毛利列', /单品档/.test(ctx.__lastBlob.parts[0]) && !/品类档|供货毛利率|映射规格/.test(ctx.__lastBlob.parts[0]));
ok('分类视图优先级列仅一个徽章', (el('tbody').innerHTML.match(/class="badge b-(green|blue|amber)"/g) || []).length < 200);
// 分档分布验证（全库 160 款）
const dist = run("(function(){const o={A:0,B:0,C:0};ORDER.forEach(c=>DATA[c].items.forEach(x=>{o[priorityItem(Object.assign({},x,{_cat:c})).grade]++}));return o})()");
ok('分档分布合理（每档均非空）', dist.A>0 && dist.B>0 && dist.C>0 && dist.A+dist.B+dist.C===160, JSON.stringify(dist));
// 趋势与销量的确定性用例：起量+前30% 应为 A，下滑+后30% 应为 C
ok('起量+前30%为A', run("priorityItem({trend:{tag:'起量'},sales:999999,_cat:'depilatory',asin:DATA.depilatory.items.slice().sort((a,b)=>b.sales-a.sales)[0].asin}).grade") === 'A');
ok('下滑+后30%为C', run("priorityItem({trend:{tag:'下滑'},sales:0,_cat:'depilatory',asin:'ZZZ'}).grade") === 'C');

// ---- 蓝海潜力单品：硬门槛筛选（宁缺毋滥） ----
const bl = run('blueItems()');
const pcts = run('catPct()');
ok('蓝海门槛=90天绝对线+类目内分位', run('BLUE_GATE.maxDays')===90 && run('BLUE_GATE.minGrow')===0.2 && Object.keys(pcts).every(k=>'rev50' in pcts[k] && 'sales50' in pcts[k]));
ok('分位用线性插值且各类目有值', Object.keys(pcts).every(k=>pcts[k].sales50>0 && pcts[k].rev50>0 && pcts[k].bsr25>0));
ok('蓝海收紧后全库归零（宁缺毋滥，实测）', bl.length === 0, '实际 ' + bl.length);
ok('全部命中品均上架≤90天且有值', bl.every(r=>r.days!==null&&isFinite(r.days)&&r.days<=90));
ok('全部命中品均评论≤本类中位', bl.every(r=>r.reviews!==null&&isFinite(r.reviews)&&pcts[r.cat]&&r.reviews<=pcts[r.cat].rev50));
ok('全部命中品均月销≥本类中位', bl.every(r=>r.sales!==null&&pcts[r.cat]&&r.sales>=pcts[r.cat].sales50));
ok('全部命中品趋势非下滑', bl.every(r=>r.trend!=='下滑'));
ok('全部命中品有真实起量证据(起量或增长≥20%)', bl.every(r=>r.trend==='起量'||(r.grow!==null&&isFinite(r.grow)&&r.grow>=0.2)));
ok('新品标签不再作为起量证据', run("blueQualify({cat:'waxstrip',days:30,reviews:100,sales:5000,trend:'新品',grow:null})")===false);
ok('负增长品被淘汰(原B0HP78BYR6 -0.03)', run("blueQualify({cat:'waxstrip',days:28,reviews:84,sales:3834,trend:'新品',grow:-0.03})")===false);
ok('增长缺失品被淘汰(原B0HJ6MPTF4)', run("blueQualify({cat:'waxstrip',days:61,reviews:89,sales:2741,trend:'新品',grow:null})")===false);
ok('未过门槛的老品被排除(Veet 1522天)', !bl.some(r=>r.asin==='B0BG1T2DTZ'));
ok('blueQualify正确拒绝缺失天数', run("blueQualify({cat:'waxstrip',days:null,reviews:100,sales:5000,trend:'起量',grow:0.5})")===false);
ok('blueQualify正确拒绝高评论', run("blueQualify({cat:'waxstrip',days:30,reviews:9000,sales:5000,trend:'起量',grow:0.5})")===false);
ok('blueQualify正确拒绝低销量', run("blueQualify({cat:'waxstrip',days:30,reviews:100,sales:200,trend:'起量',grow:0.5})")===false);
ok('blueQualify正确拒绝下滑', run("blueQualify({cat:'waxstrip',days:30,reviews:100,sales:5000,trend:'下滑',grow:0.5})")===false);
ok('blueQualify拒绝无分位类目', run("blueQualify({cat:'__none__',days:30,reviews:100,sales:5000,trend:'起量',grow:0.5})")===false);
ok('blueQualify通过合格品', run("blueQualify({cat:'waxstrip',days:30,reviews:100,sales:5000,trend:'起量',grow:0.5})")===true);
ok('蓝海单品按分数降序', bl.every((r,i)=>i===0||bl[i-1].score>=r.score));
ok('蓝海分在0-1之间', bl.every(r=>r.score>=0&&r.score<=1));
ok('蓝海权重和为1', Math.abs(run('BLUE_W.newborn+BLUE_W.gap+BLUE_W.traction+BLUE_W.keyword+BLUE_W.sales') - 1) < 1e-9);
ok('每个单品有ASIN/类目/链接', bl.every(r=>r.asin&&r.catLabel&&/^https:\/\//.test(r.url)));
ok('每个单品有五维依据', bl.every(r=>r.parts.length===5&&r.parts.every(p=>p.raw&&typeof p.v==='number')));
ok('每个单品有蓝海理由且非兜底编造', bl.every(r=>typeof r.why==='string'&&r.why.length>0&&!/综合各维度靠前/.test(r.why)));
ok('评论数解析正确(K/M)', run("blueParseReviews('10.4K')") === 10400 && run("blueParseReviews('94797')") === 94797);
run("state.cat='all'; render();");
ok('分组视图内嵌蓝海为全库汇总', (el('blueInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length === Math.min(3,bl.length));
ok('分组视图蓝海标注全库汇总', /全库汇总/.test(el('blueInlineScope').textContent));
ok('蓝海归零时保留A段只删B段', el('blueInlineHead').innerHTML.includes('找到 0 款') && el('blueInlineScope').textContent.includes('全库汇总') && el('blueInlineCards').innerHTML==='' && !/class=\"blueCard\"/.test(el('blueInlineCards').innerHTML));
ok('A段口径说明保留完整', /口径＝<b>潜力新品<\/b>/.test(html) && /上架 ≤90 天/.test(html) && /标签不算增长证据/.test(html) && /0 款时只清空空状态文案/.test(code));
ok('隐藏逻辑仍保留月度趋势口径', /月度趋势起量/.test(run('blueGateText()')) && /真实起量证据/.test(run('blueGateText()')));
ok('静态说明点明新品不算增长证据', /"新品"标签不算增长证据/.test(html));
ok('卡片渲染函数仍支持有品时展示链接与依据', /href="/.test(code) && /为什么是蓝海/.test(code) && /bluePain/.test(code));
ok('独立榜单容器已删除', !/id="blueBoard"|id="hotBoard"/.test(html) && !/function renderBlueBoard|function renderHotBoard/.test(code));
ok('render 无独立tab视图切换', !/isBlue\?|isHot\?|renderBlueBoard\(\)|renderHotBoard\(\)/.test(code));
ok('蓝海内嵌卡片渲染函数含看依据', /class="blueOpen" data-bd=/.test(code) && /id="bdet-/.test(code));
ok('蓝海看依据含五维原始值与误差标注', /r\.parts\.map\(p=>/.test(code) && /卖家精灵 A- 估算，误差未知/.test(code));
ok('蓝海与热销A档并存', /上架优先级（A\/B\/C）/.test(html) && /priorityItem/.test(code));
ok('提示估算非利润预测', /非利润预测|不代表一定赚钱/.test(el('blueInlineCards').innerHTML+html));
ok('源码含0款只清空B段逻辑', /0 款时只清空空状态文案/.test(code) && !/wrap\.style\.display='none'/.test(code));

// ---- 热卖标杆：类目内分位硬门槛 + 最多3款 + 可为0 ----
const hot = run('hotItems()'), hotAll = run('hotQualifiedAll()');
ok('热卖门槛=本类P75+1万底线+本类P25排名+最多5', run('HOT_GATE.minAbsSales')===10000 && run('HOT_GATE.maxItems')===5 && !('minSales' in run('HOT_GATE')) && !('maxBsr' in run('HOT_GATE')));
ok('热卖数量≤5（宁缺毋滥）', hot.length >= 1 && hot.length <= 5, '实际 ' + hot.length);
ok('热卖按销量降序', hot.every((r,i)=>i===0||hot[i-1].sales>=r.sales));
ok('热卖全部月销≥本类P75且≥1万', hotAll.every(r=>{const s=pcts[r.cat];return s&&r.sales>=s.sales75&&r.sales>=10000;}));
ok('热卖全部趋势起量/稳定', hotAll.every(r=>r.trend==='起量'||r.trend==='稳定'));
ok('热卖全部增长有值且≥0', hotAll.every(r=>r.grow!==null&&isFinite(r.grow)&&r.grow>=0));
ok('热卖全部二级排名≤本类P25且有值', hotAll.every(r=>{const s=pcts[r.cat];return s&&r.bsrSmall!==null&&isFinite(r.bsrSmall)&&r.bsrSmall<=s.bsr25;}));
ok('热卖覆盖多类目(市场标杆参考)', new Set(hotAll.map(r=>r.cat)).size >= 5);
ok('绝对底线淘汰小市场低销量品', !hotAll.some(r=>r.sales<10000));
const hb="cat:'bodylotion'";
ok('hotQualify拒绝低于本类P75', run(`hotQualify({${hb},sales:50000,trend:'起量',grow:0.5,bsrSmall:1})`)===false);
ok('hotQualify拒绝低于1万绝对底线', run(`hotQualify({cat:'lipmask',sales:5000,trend:'起量',grow:0.5,bsrSmall:5})`)===false);
ok('hotQualify拒绝下滑趋势', run(`hotQualify({${hb},sales:99999,trend:'下滑',grow:0.5,bsrSmall:1})`)===false);
ok('hotQualify拒绝增长缺失', run(`hotQualify({${hb},sales:99999,trend:'起量',grow:null,bsrSmall:1})`)===false);
ok('hotQualify拒绝负增长', run(`hotQualify({${hb},sales:99999,trend:'起量',grow:-0.1,bsrSmall:1})`)===false);
ok('hotQualify拒绝BSR缺失', run(`hotQualify({${hb},sales:99999,trend:'起量',grow:0.5,bsrSmall:null})`)===false);
ok('hotQualify拒绝BSR超本类P25', run(`hotQualify({${hb},sales:99999,trend:'起量',grow:0.5,bsrSmall:20})`)===false);
ok('hotQualify拒绝无分位类目', run("hotQualify({cat:'__none__',sales:99999,trend:'起量',grow:0.5,bsrSmall:1})")===false);
ok('hotQualify通过合格品', run(`hotQualify({${hb},sales:99999,trend:'起量',grow:0.5,bsrSmall:1})`)===true);
ok('每个热卖有真实依据理由', hot.every(r=>typeof r.why==='string'&&/月销/.test(r.why)&&/本类目相对靠前/.test(r.why)));
run("state.cat='all'; render();");
ok('热卖卡片已渲染', (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length === hot.length);
ok('热卖卡片有市场标杆徽章', /市场标杆/.test(el('hotInlineCards').innerHTML));
ok('热卖卡片有为什么是热卖', /为什么是热卖/.test(el('hotInlineCards').innerHTML));
ok('热卖卡片有商品链接', /href="https/.test(el('hotInlineCards').innerHTML));
ok('热卖卡片标注销量估算', /（估）/.test(el('hotInlineCards').innerHTML));
ok('热卖卡片实际渲染看依据按钮', (el('hotInlineCards').innerHTML.match(/class="blueOpen" data-hd=/g)||[]).length===hot.length);
ok('热卖卡片实际渲染看依据详情区', (el('hotInlineCards').innerHTML.match(/class="blueDetail" id="hdet-/g)||[]).length===hot.length && /卖家精灵 A-，误差未知/.test(el('hotInlineCards').innerHTML));
const hoBtn=el('ho_0'); if(hoBtn&&hoBtn.onclick){hoBtn.onclick();ok('热卖看依据点击可展开详情', el('hdet-0').classList.contains('show'));}
ok('热卖内嵌卡片渲染函数含看依据', /class="blueOpen" data-hd=/.test(code) && /id="hdet-/.test(code));
ok('热卖看依据含月销误差标注与准入门槛', /卖家精灵 A-，误差未知/.test(code) && /准入门槛<\/span><b>'\+hotGateText\(\)/.test(code));
ok('热卖明确热卖≠适合切入', /热卖 ≠ 适合切入/.test(el('hotInlineCards').innerHTML+el('hotInline').innerHTML+html));
ok('热卖0款时保留A段删B段', /hotInlineCards/.test(code) && /0 款时只清空空状态文案/.test(code) && !/暂无符合热卖标杆硬门槛/.test(code));

// ---- 内嵌板块：位置与类目联动 ----
ok('顶部全局卡片已移除', !/id="blueHome"|id="hotHome"/.test(html));
ok('内嵌板块位于judge之后、竞品与销量之前', html.indexOf('id="insightSections"')>html.indexOf('id="judge"') && html.indexOf('id="insightSections"')<html.indexOf('<h3>竞品与销量'));
run("state.cat='waxstrip'; render();");
ok('切到脱毛贴:蓝海归零保留A段删B段(原2款因无增长证据被淘汰)', el('blueInlineHead').innerHTML.includes('找到 0 款') && el('blueInlineCards').innerHTML==='' && !/class=\"blueCard\"/.test(el('blueInlineCards').innerHTML));
ok('切到脱毛贴:蓝海标注当前类目', /当前类目 · 脱毛贴/.test(el('blueInlineScope').textContent));
ok('切到脱毛贴:热卖保留A段删B段', el('hotInlineHead').innerHTML.includes('0 款') && el('hotInlineCards').innerHTML==='');
ok('隐藏后无筛选结果文案占版面', !/这是筛选结果，不是数据缺失/.test(el('hotInlineCards').innerHTML));
run("state.cat='bodylotion'; render();");
ok('切到身体乳:热卖最多5款且均为本类目', (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===Math.min(5,run("hotQualifiedAll().filter(r=>r.cat==='bodylotion').length")) && !/爽肤水|洁面乳|唇膜/.test(el('hotInlineCards').innerHTML));
ok('切到身体乳:蓝海保留A段删B段', /蓝海潜力品/.test(el('blueInlineHead').innerHTML) && el('blueInlineCards').innerHTML==='');
run("state.cat='cleanser'; render();");
ok('切到洁面乳:热卖按分位展示本类目品', (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===hotAll.filter(r=>r.cat==='cleanser').length && /洁面乳/.test(el('hotInlineCards').innerHTML));
run("state.cat='all'; render();");
ok('分组视图保留全库汇总(内嵌板块常显)', /全库汇总/.test(el('hotInlineScope').textContent) && /全库汇总/.test(el('blueInlineScope').textContent));
ok('分组视图内嵌热卖取全库前5', (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===Math.min(5,run('hotQualifiedAll().length')));
ok('无独立tab后不再有隐藏内嵌逻辑', !/wrap\.style\.display=rec/.test(code));

// ---- 类目内分位口径专项（本次改动核心） ----
ok('分位门槛文案统一函数存在', typeof run('blueGateText')==='function' && typeof run('hotGateText')==='function');
ok('蓝海文案声明绝对90天不变', /上架 ≤90 天（绝对线，不变）|上架 ≤'+BLUE_GATE.maxDays+' 天（绝对线/.test(run('blueGateText()')) && /≤90 天/.test(html));
ok('热卖文案声明P75与1万底线与P25', /P75/.test(run('hotGateText()')) && /1万|10,000/.test(run('hotGateText()')) && /P25/.test(run('hotGateText()')));
ok('大小类目月销中位确实不同(分位必要性)', pcts['bodylotion'].sales50 > pcts['waxstrip'].sales50 * 10 && pcts['bodylotion'].rev50 > pcts['lipmask'].rev50 * 10);
ok('热卖小类目绝对销量提示已展示', /小类目入选品的绝对月销可能只有几千/.test(el('blueInlineCards').innerHTML+el('hotInlineCards').innerHTML+html));
ok('蓝海理由函数标注本类中位', /本类中位/.test(run("blueWhy({cat:'waxstrip',days:30,reviews:100,sales:5000,trend:'起量',grow:0.5,kw:2})")));
ok('蓝海理由函数用月度起量措辞(非新品)', /月度趋势起量/.test(run("blueWhy({cat:'waxstrip',days:30,reviews:100,sales:5000,trend:'起量',grow:0.5,kw:2})")));
ok('热卖理由标注本类P75/P25', /本类 P75/.test(run('hotItems()[0].why')) && /本类 P25/.test(run('hotItems()[0].why')));
ok('脱毛贴与精华液热卖为空(宁缺毋滥)', ['waxstrip','serum'].every(k=>hotAll.filter(r=>r.cat===k).length===0));
ok('打分基准按类目归一(源码含本类中位归一口径)', /本类中位/.test(code) && /st\.sales50/.test(code) && /st\.rev50/.test(code));

// ---- 核心原则落地 ----
ok('页面声明核心原则', /核心原则：数据真实 · 实事求是 · 不弄虚作假 · 宁缺毋滥/.test(html));
ok('数据说明含核心原则条目', /〇、核心原则/.test(html));
ok('核心原则写入项目记忆', fs.existsSync(path.join(ROOT,'.workbuddy/memory/MEMORY.md')) && /宁缺毋滥/.test(fs.readFileSync(path.join(ROOT,'.workbuddy/memory/MEMORY.md'),'utf8')));



// ---- 1.0 版本专项：删板块 + 恢复1688 + 热卖5款 + 版本号 ----
ok('1.1 无开发参考板块', !/devRef|devTrendDist|开发新品参考/.test(html));
ok('1.1 源文件版本为1.1', /<title>跨境护肤品选品决策看板 1\.1<\/title>/.test(html) && /1\.1 选品决策版/.test(html));
ok('1.1 源码无V16/1.0标识', !/V16/.test(html) && !/1\\.0 选品决策版/.test(html));
ok('1.1 恢复1688表述', /1688 询盘数据未纳入/.test(html));
ok('1.1 蓝海/热卖0款只删B段保留A段', /0 款时只清空空状态文案/.test(code) && !/暂无同时满足全部硬门槛的蓝海产品/.test(html) && !/暂无符合热卖标杆硬门槛/.test(html) && /口径＝<b>潜力新品<\/b>/.test(html) && /口径＝<b>市场标杆<\/b>/.test(html));
ok('1.1 热卖上限=5', run('HOT_GATE.maxItems')===5);
run("state.cat='bodylotion'; render();");
ok('1.1 身体乳热卖最多5款实际渲染', (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===Math.min(5,run("hotQualifiedAll().filter(r=>r.cat==='bodylotion').length")));
ok('1.1 未渲染开发参考容器', !/id="devRefBody"/.test(html) && !/renderDevRef\(/.test(code));
ok('1.1 数据键未改(源码无新键)', !/wb_selection_profit_1/.test(html));
const g10 = fs.readFileSync(path.join(ROOT,'publish/tool-guide-1.1.html'),'utf8');
ok('1.1 使用说明版本为1.1', /1\.1 · 使用说明/.test(g10) && !/1\.0 · 使用说明/.test(g10));
ok('1.1 使用说明无开发参考', !/开发新品参考/.test(g10));
ok('1.1 使用说明恢复1688', /1688 询盘/.test(g10));
ok('1.1 发布页已生成', fs.existsSync(path.join(ROOT,'publish/index-1.1.html')));

// ---- 1.1 UI 微调：对齐/按钮统一/文案清理 ----
ok('二级类目排名数字居中', /<td class="num numcol">'\+\(x\.bsrSmall/.test(code));
ok('品牌份额百分比固定宽度右对齐', /\.brandrow \.bshare\{flex:0 0 48px;text-align:right\}/.test(html) && /<div class="bshare">'\+pct\(x\.share\)/.test(code));
ok('品牌份额名称占满剩余使百分比位置固定', /\.brandrow>div:first-child\{flex:1 1 auto;min-width:0\}/.test(html));
ok('看依据按钮与Amazon按钮同字号', /\.blueOpen\{[^}]*font-size:12px/.test(html) && /\.blueLink\{[^}]*font-size:12px/.test(html));
ok('看依据按钮与Amazon按钮同内边距', /\.blueOpen\{[^}]*padding:5px 12px/.test(html) && /\.blueLink\{[^}]*padding:5px 12px/.test(html));
ok('看依据按钮与Amazon按钮同行高', /\.blueOpen\{[^}]*line-height:1\.4/.test(html) && /\.blueLink\{[^}]*line-height:1\.4/.test(html));
ok('两按钮同容器垂直居中且无偏移', /display:flex;gap:8px;align-items:center/.test(code) && !/\.blueLink\{[^}]*margin-top/.test(html));
ok('header旧口径串已删除', !/8 大品类 · 严格同剂型过滤/.test(html) && !/精华液 58 款/.test(html));
ok('不倒推盈利数字独立成行', /相对排序。<br><b>不倒推任何盈利数字<\/b>/.test(html));
ok('不倒推盈利数字标注待后续更新', /不倒推任何盈利数字<\/b>（待后续更新）/.test(html));


// ---- 表格排版：数值列统一居中 + 垂直居中 ----
ok('全部7列表头统一居中类', (code.match(/<th class="numcol" data-k=/g)||[]).length===7);
ok('趋势列表头与单元格均居中', /<th class="numcol" data-k="trend">趋势/.test(code) && /<td class="numcol">'\+trendTag/.test(code));
ok('数值列数据单元格统一居中类', /<td class="num numcol hi">/.test(code) && /<td class="num numcol">/.test(code) && /<td class="num pri numcol"/.test(code));
ok('二级排名改用numcol而非内联style', !/text-align:center/.test(code) && /th\.numcol,td\.numcol\{text-align:center\}/.test(html));
ok('表格单元格垂直居中', /td\{padding:9px 6px[^}]*vertical-align:middle\}/.test(html));
ok('趋势标签与迷你图垂直居中', /\.tag\{display:inline-block;vertical-align:middle/.test(html) && /\.spark\{display:inline-block;vertical-align:middle/.test(html));
ok('商品列保持左对齐', /<th data-k="title">商品<\/th>/.test(code) && /<span class="pname">/.test(code));

// ---- 当前账号显示登录手机号（账号模块在发布页 index-1.1.html，非源码）----
const pubHtml = fs.readFileSync(path.join(ROOT,'publish/index-1.1.html'),'utf8');
const pubCode = pubHtml.match(/<script>([\s\S]*?)<\/script>/)[1];
ok('手机号取数含 raw 兜底', /raw\.phone_number\|\|raw\.phone/.test(pubCode));
ok('手机号取数含 getUser 权威兜底', /async function acctFetchPhone/.test(pubCode) && /cloud\.auth\.getUser\(\)/.test(pubCode));
ok('userMe 无 phone 时按 uid 查 profiles 兜底', /cloud\.database\.from\('profiles'\)\.select\('phone'\)\.eq\('uid',String\(uid\)\)\.single\(\)/.test(pubCode));
ok('兜底取 uid 兼容 id/sub/raw', /u\.id\|\|u\.sub\|\|\(u\.raw&&\(u\.raw\.sub\|\|u\.raw\.uid\)\)/.test(pubCode));
ok('会话恢复后补取手机号', /if\(!e&&s\)\{session=s;await loadDataAndRender\(\);if\(typeof acctFetchPhone/.test(pubCode));
ok('打开账号菜单时补取手机号', /v\.textContent=ph\|\|'已登录账号';if\(typeof acctFetchPhone/.test(pubCode));
// 运行时：把账号模块函数注入测试 ctx，验证三种取数路径
try{
  const acctSrc = pubCode.match(/function acctValidPwd[\s\S]*?function acctToggleMenu\(force\)\{[\s\S]*?\n\}/)[0];
  vm.runInContext(acctSrc, ctx);
  vm.runInContext("session={user:{raw:{phone_number:'+86 13812345678'}}};window.__acctPhone='';", ctx);
  ok('从 session.user.raw 取手机号', run('acctCurrentPhone()') === '13812345678', run('acctCurrentPhone()'));
  vm.runInContext("session={user:{phone:'13900001111'}};", ctx);
  ok('session.user.phone 优先', run('acctCurrentPhone()') === '13900001111');
  vm.runInContext("session=null;window.__acctPhone='13700002222';", ctx);
  ok('缓存手机号兜底', run('acctCurrentPhone()') === '13700002222');
  vm.runInContext("session=null;window.__acctPhone='';document.getElementById('authPhone').value='';", ctx);
  ok('无手机号时返回空（不编造）', run('acctCurrentPhone()') === '');
}catch(err){ ok('手机号取数运行时测试', false, String(err)); }

// 异步：userMe 无 phone 时按 uid 查 profiles 兜底取号（线上真实路径）
(async () => {
  try {
    const capturedEq = [];
    ctx.__cloudMock = {
      auth: { getUser: async () => ({ data: { id: '2126206681216974848' }, error: null }) },
      database: { from: (t) => ({ select: () => ({
        eq: (f, v) => { capturedEq.push([f, v]); return { single: async () => ({ data: { phone: '13800138000' }, error: null }) }; }
      }) }) }
    };
    vm.runInContext("cloud=__cloudMock;session=null;window.__acctPhone='';document.getElementById('acctPhoneVal').textContent='';", ctx);
    await run('acctFetchPhone()');
    ok('userMe 无 phone 时按 uid 查 profiles 补取手机号', run("window.__acctPhone") === '13800138000', run("window.__acctPhone"));
    ok('profiles 查询按 uid 字段且用 getUser 的 id', capturedEq.length === 1 && capturedEq[0][0] === 'uid' && capturedEq[0][1] === '2126206681216974848', JSON.stringify(capturedEq));
    ok('补取手机号后写回账号菜单元素', run("document.getElementById('acctPhoneVal').textContent") === '13800138000', run("document.getElementById('acctPhoneVal').textContent"));
  } catch (err) { ok('profiles 兜底运行时测试', false, String(err)); }

  console.log('\nTOTAL', pass, 'pass /', fail, 'fail');
  process.exit(fail ? 1 : 0);
})();
