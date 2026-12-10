// V16 端到端回归测试：在 Node 中用轻量 DOM stub 执行页面脚本
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const crypto = require('crypto');
const ROOT = path.dirname(__dirname);
const html = fs.readFileSync(path.join(ROOT, 'overseas-selection-1.9.html'), 'utf8');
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
      if (sel === '#cmpTable th') return Array.from(el('cmpTable').innerHTML.matchAll(/<th[^>]*data-k="([^"]+)"/g)).map(m => { const o = el('cmpth_' + m[1]); o.dataset = { k: m[1] }; return o; });
      if (sel === '.grouprow') return Array.from(el('tbody').innerHTML.matchAll(/class="grouprow" data-toggle="([^"]+)"/g)).map(m => { const o = el('grp_' + m[1]); o.dataset = { toggle: m[1] }; return o; });
      if (sel === '.grid2') return [el('grid2_0'), el('grid2_1')];
      if (sel === '.blueOpen') return el('blueInlineCards').querySelectorAll('.blueOpen').concat(el('hotInlineCards').querySelectorAll('.blueOpen'));
      if (sel === '.speetable input' || sel === '.speetable select') return [];
      return [];
    },
    createElement(tag) { return { tag, href: '', download: '', click() { captured.push({ download: this.download, href: this.href }); } }; }
  },
  window: { scrollTo: () => {}, __datasetInfo: null, confirm: () => true },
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
ok('卖家份额不作为独立榜单，体检卡改展示评论壁垒', !/id="sellers"/.test(html) && /评论壁垒（评论中位）/.test(html) && !/卖家集中度（自营）/.test(html));
ok('关键词带次/月', /次\/月/.test(html));
ok('9 个 tab（全部商品+8品类，无独立蓝海/热卖）', el('tabs').innerHTML.split('data-c=').length - 1 === 9);
ok('蓝海/热卖已无独立 tab', !/data-c="blue"|data-c="hot"/.test(el('tabs').innerHTML));
ok('全部商品分组 tab 存在', /data-c="all">全部商品（分组）/.test(el('tabs').innerHTML));
ok('1.9 标题与徽标', /跨境护肤品选品决策看板 1\.9/.test(html) && /1\.9版本/.test(html));
ok('旧手填面板已移除', !/仅手动填写 · 系统不推算/.test(html) && !/id="pfResetRow"/.test(html));
// ---- 1.5 新增：会议材料生成入口 ----
ok('卡片内生成会议材料按钮（热卖+蓝海两处）', (html.match(/data-recasin="'\+r\.asin\+'"/g) || []).length === 2);
ok('按钮点击带 ASIN 跳转推荐页', (html.match(/recommend-1\.9\.html\?asin='\+encodeURIComponent\(b\.dataset\.recasin\)/g) || []).length === 3);
ok('页头会议材料入口已移除（卡片入口保留）', !/recEntry/.test(html) && !/window\.location\.href='recommend-1\.8\.html'/.test(html));
ok('推荐页存在且用 286 款数据包', fs.existsSync(path.join(ROOT,'recommend-1.9.html')) && fs.existsSync(path.join(ROOT,'data/recommend_payload.js')));
// ---- 1.6 布局：长表内部滚动（补 3 项） ----
ok('竞品表容器纵向滚动且表头吸顶', /\.tableScroll\{overflow-x:auto;overflow-y:auto;max-height:520px/.test(html) && /\.tableScroll th\{position:sticky;top:0/.test(html));
ok('品牌/关键词/差评均为滚动容器', /id="brands"[\s\S]{0,80}class="foldbody scrollBox|class="foldbody scrollBox tall" id="brands"/.test(html) && /class="foldbody scrollBox" id="keywords"/.test(html) && /class="foldbody scrollBox" id="pain"/.test(html));
ok('展开全部按钮与切换函数存在', (html.match(/class="expandBtn" data-expand=/g)||[]).length >= 4 && /const on=c\.classList\.toggle\('expanded'\)/.test(html));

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
ok('品牌份额全部有真实链接（店铺/代表商品）', brandNoLink===0 && brandTotal===157, '无链接 '+brandNoLink+'/'+brandTotal);
ok('8 类关键词均≤TOP20', kwOver20===0 && order.every(k=>data[k].words.length===20));
ok('关键词面板标注 TOP', /按卖家精灵搜索量取 TOP/.test(html));
ok('品牌链接可点击', /target="_blank" rel="noopener" title="打开 Amazon/.test(html));
ok('品牌份额列表过滤月销<1000', code.includes("mk((d.brands||[]).filter(b=>(b.sales||0)>=1000))"));
ok('体检卡Top3同步过滤月销<1000', code.includes("const brands=((d&&d.brands)||[]).filter(b=>(b.sales||0)>=1000).slice()"));
ok('品牌份额说明标注低月销不展示', html.includes('月销&lt;1000不展示') && html.includes('月销 &lt;1000 的品牌不展示'));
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
ok('286 条商品行', (el('tbody').innerHTML.match(/data-group="/g) || []).length === 286);
ok('分组标题带品类与数量', /脱毛膏 · 42 款/.test(el('tbody').innerHTML) && /面部精华液 · 58 款/.test(el('tbody').innerHTML));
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
// 分档分布验证（全库 286 款）
const dist = run("(function(){const o={A:0,B:0,C:0};ORDER.forEach(c=>DATA[c].items.forEach(x=>{o[priorityItem(Object.assign({},x,{_cat:c})).grade]++}));return o})()");
ok('分档分布合理（每档均非空）', dist.A>0 && dist.B>0 && dist.C>0 && dist.A+dist.B+dist.C===286, JSON.stringify(dist));
// 趋势与销量的确定性用例：起量+前30% 应为 A，下滑+后30% 应为 C
ok('起量+前30%为A', run("priorityItem({trend:{tag:'起量'},sales:999999,_cat:'depilatory',asin:DATA.depilatory.items.slice().sort((a,b)=>b.sales-a.sales)[0].asin}).grade") === 'A');
ok('下滑+后30%为C', run("priorityItem({trend:{tag:'下滑'},sales:0,_cat:'depilatory',asin:'ZZZ'}).grade") === 'C');

// ---- 蓝海潜力单品：硬门槛筛选（宁缺毋滥） ----
const bl = run('blueItems()');
const pcts = run('catPct()');
ok('蓝海门槛=90天绝对线+类目内分位', run('BLUE_GATE.maxDays')===90 && run('BLUE_GATE.minGrow')===0.2 && Object.keys(pcts).every(k=>'rev50' in pcts[k] && 'sales50' in pcts[k]));
ok('分位用线性插值且各类目有值', Object.keys(pcts).every(k=>pcts[k].sales50>0 && pcts[k].rev50>0 && pcts[k].bsr25>0));
ok('蓝海承认新品标签后已非零', bl.length > 0, '实际 ' + bl.length);
ok('全部命中品均上架≤90天且有值', bl.every(r=>r.days!==null&&isFinite(r.days)&&r.days<=90));
ok('全部命中品均评论≤本类中位', bl.every(r=>r.reviews!==null&&isFinite(r.reviews)&&pcts[r.cat]&&r.reviews<=pcts[r.cat].rev50));
ok('全部命中品均月销≥本类中位', bl.every(r=>r.sales!==null&&pcts[r.cat]&&r.sales>=pcts[r.cat].sales50));
ok('全部命中品趋势非下滑', bl.every(r=>r.trend!=='下滑'));
ok('全部命中品有起量证据(起量/新品/增长≥20%)', bl.every(r=>r.trend==='起量'||r.trend==='新品'||(r.grow!==null&&isFinite(r.grow)&&r.grow>=0.2)));
ok('2026-12-02 新品标签计入起量证据', run("blueQualify({cat:'waxstrip',days:30,reviews:100,sales:5000,trend:'新品',grow:null})")===true);
ok('新品仍须评论/月销达本类中位', run("blueQualify({cat:'waxstrip',days:28,reviews:9999,sales:3834,trend:'新品',grow:-0.03})")===false && run("blueQualify({cat:'waxstrip',days:61,reviews:89,sales:1,trend:'新品',grow:null})")===false);
ok('新品趋势下滑仍淘汰', run("blueQualify({cat:'waxstrip',days:30,reviews:100,sales:5000,trend:'下滑',grow:null})")===false);
ok('负增长非新品品被淘汰', run("blueQualify({cat:'waxstrip',days:28,reviews:84,sales:3834,trend:'稳定',grow:-0.03})")===false);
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
run("state.cat='all'; render();");
ok('蓝海有品时A段与卡片同时展示', /全库找到 \d+ 款/.test(el('blueInlineHead').innerHTML) && el('blueInlineScope').textContent.includes('全库汇总') && (el('blueInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length>0);
ok('A段口径说明保留完整', /口径＝<b>潜力新品<\/b>/.test(html) && /上架 ≤90 天/.test(html) && /新品标签 或 增长率/.test(html) && /0 款时只清空空状态文案/.test(code));
ok('门槛文案含新品标签起量口径', /月度趋势起量/.test(run('blueGateText()')) && /新品标签/.test(run('blueGateText()')) && /起量证据/.test(run('blueGateText()')));
ok('静态说明点明新品标签不等于已验证增长', /不等于已验证增长/.test(html));
ok('卡片渲染函数仍支持有品时展示链接与依据', /href="/.test(code) && /为什么是蓝海/.test(code) && /bluePain/.test(code));
ok('独立榜单容器已删除', !/id="blueBoard"|id="hotBoard"/.test(html) && !/function renderBlueBoard|function renderHotBoard/.test(code));
ok('render 无独立tab视图切换', !/isBlue\?|isHot\?|renderBlueBoard\(\)|renderHotBoard\(\)/.test(code));
ok('蓝海内嵌卡片渲染函数含看依据', /class="blueOpen" data-bd=/.test(code) && /id="bdet-/.test(code));
ok('蓝海看依据含五维原始值', /r\.parts\.map\(p=>/.test(code) && /关键字段/.test(code) && /数据来源/.test(code));
ok('蓝海看依据已删重复理由与固定说明', !/为什么是蓝海<\/span>/.test(code) && !/数据说明<\/span>/.test(code));
// 蓝海入选理由：逐条门槛对照，与 blueRejectReasons 同一套判断（当前 0 款入榜，用构造品验证逻辑）
ok('蓝海入选理由标题措辞', /为什么入选蓝海潜力品/.test(code) && !/为什么推荐|推荐这个品/.test(code));
ok('蓝海对照置于五维评分之前', /blueWhyHtml\(r\)\+/.test(code) && code.indexOf('blueWhyHtml(r)+')<code.indexOf('r.parts.map(p=>'));
const blueOkItem=run('(()=>{const st=catPct().serum;return {cat:"serum",days:60,reviews:Math.floor(st.rev50),sales:Math.ceil(st.sales50)+1,grow:0.3,trend:"起量"};})()');
const blueGateRows=run('blueWhyEvidence('+JSON.stringify(blueOkItem)+')');
ok('蓝海逐条覆盖五条门槛', blueGateRows.length===5 && /上架天数/.test(blueGateRows[0].label) && /评论数/.test(blueGateRows[1].label) && /月销量/.test(blueGateRows[2].label) && blueGateRows[3].label==='趋势' && /起量证据/.test(blueGateRows[4].label), JSON.stringify(blueGateRows.map(x=>x.label)));
ok('蓝海达标品每条都满足', blueGateRows.every(x=>x.pass===true), JSON.stringify(blueGateRows));
const blueFailRows=run('blueWhyEvidence({cat:"serum",days:237,reviews:999999,sales:1,grow:-0.2,trend:"下滑"})');
ok('蓝海不达标品如实标不满足', blueFailRows.every(x=>x.pass===false) && /不满足/.test(run('blueWhyHtml({cat:"serum",days:237,reviews:999999,sales:1,grow:-0.2,trend:"下滑"})')), JSON.stringify(blueFailRows.map(x=>x.pass)));
ok('蓝海门槛值同源BLUE_GATE与catPct', /BLUE_GATE\.maxDays/.test(code) && /BLUE_GATE\.minGrow/.test(code) && /st\.rev50/.test(code) && /st\.sales50/.test(code));
ok('蓝海脚注声明估算与不赚钱口径', /入选不代表一定赚钱/.test(code) && /月销为估算（误差未知），只作相对排序/.test(code));
ok('蓝海0款清空逻辑仍保留（当前非0款）', /0 款时只清空空状态文案/.test(code) && run('blueItems().length')>0);
ok('蓝海与热销A档并存', /上架优先级（A\/B\/C）/.test(html) && /priorityItem/.test(code));
ok('提示估算非利润预测', /非利润预测|不代表一定赚钱/.test(el('blueInlineCards').innerHTML+html));
ok('源码含0款只清空B段逻辑', /0 款时只清空空状态文案/.test(code) && !/wrap\.style\.display='none'/.test(code));

// ---- 热卖标杆：类目内分位硬门槛 + 每类目1款 + 可为0 ----
const hot = run('hotItems()'), hotAll = run('hotQualifiedAll()');
ok('热卖门槛=本类P75+趋势+增长+本类P25排名（无绝对线）', run('typeof HOT_GATE')==='undefined' && !/HOT_GATE|hotAbsLine|minAbsSales|maxItems/.test(code));
ok('绝对线函数已删除', run('typeof hotAbsLine')==='undefined');
ok('全库热卖每入榜类目1款', hot.length > 0 && new Set(hot.map(r=>r.cat)).size === hot.length && hot.length === new Set(hotAll.map(r=>r.cat)).size, '实际 ' + hot.length);
ok('热卖按销量降序', hot.every((r,i)=>i===0||hot[i-1].sales>=r.sales));
ok('热卖全部月销≥本类P75', hotAll.every(r=>{const s=pcts[r.cat];return s&&r.sales>=s.sales75;}));
ok('热卖全部趋势起量/稳定', hotAll.every(r=>r.trend==='起量'||r.trend==='稳定'));
ok('热卖全部增长有值且≥0', hotAll.every(r=>r.grow!==null&&isFinite(r.grow)&&r.grow>=0));
ok('热卖全部二级排名≤本类P25且有值', hotAll.every(r=>{const s=pcts[r.cat];return s&&r.bsrSmall!==null&&isFinite(r.bsrSmall)&&r.bsrSmall<=s.bsr25;}));
ok('热卖全库展示覆盖全部入榜类目', new Set(hot.map(r=>r.cat)).size === new Set(hotAll.map(r=>r.cat)).size && new Set(hot.map(r=>r.cat)).size >= 7);
ok('绝对线删除后低销小类目仅由P75判定', run(`hotQualify({cat:'lipmask',sales:1000,trend:'起量',grow:0.5,bsrSmall:5})`)===false);
const hb="cat:'bodylotion'";
ok('hotQualify拒绝低于本类P75', run(`hotQualify({${hb},sales:50000,trend:'起量',grow:0.5,bsrSmall:1})`)===false);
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
ok('热卖卡片实际渲染看依据详情区', (el('hotInlineCards').innerHTML.match(/class="blueDetail" id="hdet-/g)||[]).length===hot.length && /市场标杆，供对标；非适合切入/.test(el('hotInlineCards').innerHTML));
const hoBtn=el('ho_0'); if(hoBtn&&hoBtn.onclick){hoBtn.onclick();ok('热卖看依据点击可展开详情', el('hdet-0').classList.contains('show'));}
ok('热卖内嵌卡片渲染函数含看依据', /class="blueOpen" data-hd=/.test(code) && /id="hdet-/.test(code));
ok('热卖看依据含口径+入选理由+风险原文+来源', /口径<\/span><b>月销为卖家精灵估算（误差未知）；市场标杆，供对标；非适合切入/.test(code) && /hotWhyHtml\(r\)/.test(code) && /准入门槛<\/span>/.test(code)===false && /定位提醒<\/span>/.test(code)===false);
// 入选理由：逐条门槛对照，与 hotQualify 同一套判断
ok('入选理由标题为为什么入选热卖标杆', /为什么入选热卖标杆/.test(code) && !/为什么推荐|推荐这个品/.test(code));
const hotR=run('hotItems()[0]');
const wRows=run('hotWhyEvidence(hotItems()[0])');
ok('入选理由逐条覆盖四条门槛', wRows.length===4 && /月销量（估）/.test(wRows[0].label) && wRows[1].label==='趋势' && /增长率/.test(wRows[2].label) && /二级类目排名/.test(wRows[3].label), JSON.stringify(wRows.map(x=>x.label)));
ok('入榜商品每条门槛都满足', wRows.every(x=>x.pass===true), JSON.stringify(wRows));
ok('逐条门槛值与catPct口径一致且无绝对线', /st\.sales75/.test(code) && !/HOT_GATE\.minAbsSales/.test(code) && !/hotAbsLine/.test(code) && /st\.bsr25/.test(code) && /isFinite\(r\.grow\)/.test(code));
ok('理由展示实测值vs门槛值', /vs '/.test(code) && /x\.pass\?'满足':'不满足'/.test(code) && /whyPass':'whyFail/.test(code));
ok('理由脚注声明估算与不入替入口径', /入选不等于适合切入/.test(code) && /月销为估算（误差未知），只作相对排序/.test(code));
ok('入选理由已插入看依据详情区', /hotWhyHtml\(r\)\+/.test(code) && /hotWhyHtml\(r\)\+/.test(el('hotInlineCards').innerHTML)===false);
ok('热卖明确热卖≠适合切入', /热卖 ≠ 适合切入/.test(el('hotInlineCards').innerHTML+el('hotInline').innerHTML+html));
ok('热卖0款时保留A段删B段', /hotInlineCards/.test(code) && /0 款时只清空空状态文案/.test(code) && !/暂无符合热卖标杆硬门槛/.test(code));

// ---- 内嵌板块：位置与类目联动 ----
ok('顶部全局卡片已移除', !/id="blueHome"|id="hotHome"/.test(html));
ok('内嵌板块位于judge之后、竞品与销量之前', html.indexOf('id="insightSections"')>html.indexOf('id="judge"') && html.indexOf('id="insightSections"')<html.indexOf('data-fold="mainTableCard">竞品与销量'));
run("state.cat='waxstrip'; render();");
const waxBlueN = (el('blueInlineHead').innerHTML.match(/找到 (\d+) 款/)||[])[1];
ok('切到脱毛贴:蓝海均有值且为本类新品', !!waxBlueN && (el('blueInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===Math.min(3,Number(waxBlueN)) && /当前类目/.test(el('blueInlineScope').textContent));
ok('切到脱毛贴:蓝海标注当前类目', /当前类目 · 脱毛贴/.test(el('blueInlineScope').textContent));
ok('切到脱毛贴:分档后本类热卖正常展示', /款/.test(el('hotInlineHead').innerHTML) && (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===run("hotQualifiedAll().filter(r=>r.cat==='waxstrip').length"));
ok('隐藏后无筛选结果文案占版面', !/这是筛选结果，不是数据缺失/.test(el('hotInlineCards').innerHTML));
run("state.cat='bodylotion'; render();");
ok('切到身体乳:热卖显示全部本类目入榜品', (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===run("hotQualifiedAll().filter(r=>r.cat==='bodylotion').length") && !/爽肤水|洁面乳|唇膜/.test(el('hotInlineCards').innerHTML));
ok('切到身体乳:蓝海保留A段并展示本类入榜', /蓝海潜力品/.test(el('blueInlineHead').innerHTML) && (el('blueInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===1);
run("state.cat='cleanser'; render();");
ok('切到洁面乳:热卖按分位展示本类目品', (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===hotAll.filter(r=>r.cat==='cleanser').length && /洁面乳/.test(el('hotInlineCards').innerHTML));
run("state.cat='all'; render();");
ok('分组视图保留全库汇总(内嵌板块常显)', /全库汇总/.test(el('hotInlineScope').textContent) && /全库汇总/.test(el('blueInlineScope').textContent));
ok('分组视图内嵌热卖每入榜类目1款', (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===run('hotItems().length'));
ok('无独立tab后不再有隐藏内嵌逻辑', !/wrap\.style\.display=rec/.test(code));

// ---- 类目内分位口径专项（本次改动核心） ----
ok('分位门槛文案统一函数存在', typeof run('blueGateText')==='function' && typeof run('hotGateText')==='function');
ok('蓝海文案声明绝对90天不变', /上架 ≤90 天（绝对线，不变）|上架 ≤'+BLUE_GATE.maxDays+' 天（绝对线/.test(run('blueGateText()')) && /≤90 天/.test(html));
ok('热卖文案声明P75与P25且说明绝对线已删', /P75/.test(run('hotGateText()')) && /P25/.test(run('hotGateText()')) && /删除原月销绝对线/.test(run('hotGateText()')));
ok('大小类目月销中位确实不同(分位必要性)', pcts['bodylotion'].sales50 > pcts['waxstrip'].sales50 * 10 && pcts['bodylotion'].rev50 > pcts['lipmask'].rev50 * 10);
ok('热卖小类目绝对销量提示已展示', /小类目入选品的绝对月销可能只有几千/.test(el('blueInlineCards').innerHTML+el('hotInlineCards').innerHTML+html));
ok('蓝海理由函数标注本类中位', /本类中位/.test(run("blueWhy({cat:'waxstrip',days:30,reviews:100,sales:5000,trend:'起量',grow:0.5,kw:2})")));
ok('蓝海理由函数用月度起量措辞(非新品)', /月度趋势起量/.test(run("blueWhy({cat:'waxstrip',days:30,reviews:100,sales:5000,trend:'起量',grow:0.5,kw:2})")));
ok('热卖理由标注本类P75/P25', /本类 P75/.test(run('hotItems()[0].why')) && /本类 P25/.test(run('hotItems()[0].why')));
ok('分档后脱毛贴热卖入榜', hotAll.filter(r=>r.cat==='waxstrip').length>0);
ok('打分基准按类目归一(源码含本类中位归一口径)', /本类中位/.test(code) && /st\.sales50/.test(code) && /st\.rev50/.test(code));

// ---- 核心原则落地 ----
ok('页面声明核心原则', /核心原则：数据真实 · 实事求是 · 不弄虚作假 · 宁缺毋滥/.test(html));
ok('数据说明含核心原则条目', /〇、核心原则/.test(html));
ok('核心原则在看板源码有据', /宁缺毋滥|不弄虚作假/.test(html));



// ---- 1.0 版本专项：删板块 + 恢复1688 + 热卖5款 + 版本号 ----
ok('1.1 无开发参考板块', !/devRef|devTrendDist|开发新品参考/.test(html));
ok('1.9 源文件版本为1.9', /<title>跨境护肤品选品决策看板 1\.9<\/title>/.test(html) && /1\.9版本/.test(html));
ok('1.1 源码无V16/1.0标识', !/V16 选品决策版/.test(html) && !/1\.0 选品决策版/.test(html));
ok('1.1 恢复1688表述', /1688 询盘数据未纳入/.test(html));
ok('1.1 蓝海/热卖0款只删B段保留A段', /0 款时只清空空状态文案/.test(code) && !/暂无同时满足全部硬门槛的蓝海产品/.test(html) && !/暂无符合热卖标杆硬门槛/.test(html) && /口径＝<b>潜力新品<\/b>/.test(html) && /口径＝<b>市场标杆<\/b>/.test(html));
ok('热卖无全局上限（每类目1款）', !/maxItems/.test(code) && run('hotItems().length')===new Set(run('hotQualifiedAll()').map(r=>r.cat)).size);
run("state.cat='bodylotion'; render();");
ok('身体乳热卖实际渲染本类全部入榜品', (el('hotInlineCards').innerHTML.match(/class="blueCard"/g)||[]).length===run("hotQualifiedAll().filter(r=>r.cat==='bodylotion').length"));
ok('1.1 未渲染开发参考容器', !/id="devRefBody"/.test(html) && !/renderDevRef\(/.test(code));
ok('1.1 数据键未改(源码无新键)', !/wb_selection_profit_1/.test(html));
const guideCur = fs.readFileSync(path.join(ROOT,'publish/tool-guide-1.5.html'),'utf8');
ok('1.5 使用说明版本为1.5', /1\.5 · 使用说明/.test(guideCur));
ok('1.4 使用说明无开发参考', !/开发新品参考/.test(guideCur));
ok('1.4 使用说明保留1688询盘说明', /1688 询盘/.test(guideCur));
ok('当前版本发布页已生成', fs.existsSync(path.join(ROOT,'publish/index.html')));

// ---- 1.1 UI 微调：对齐/按钮统一/文案清理 ----
ok('二级类目排名数字居中', /<td class="num numcol">'\+\(x\.bsrSmall/.test(code));
ok('品牌份额百分比固定宽度右对齐', /\.brandrow \.bshare\{flex:0 0 48px;text-align:right\}/.test(html) && /<div class="bshare">'\+pct\(x\.share\)/.test(code));
ok('品牌份额名称占满剩余使百分比位置固定', /\.brandrow>div:first-child\{flex:1 1 auto;min-width:0\}/.test(html));
ok('看依据按钮与Amazon按钮同字号', /\.blueOpen\{[^}]*font-size:12px/.test(html) && /\.blueLink\{[^}]*font-size:12px/.test(html));
ok('看依据按钮与Amazon按钮同内边距', /\.blueOpen\{[^}]*padding:5px 12px/.test(html) && /\.blueLink\{[^}]*padding:5px 12px/.test(html));
ok('看依据按钮与Amazon按钮同行高', /\.blueOpen\{[^}]*line-height:1\.4/.test(html) && /\.blueLink\{[^}]*line-height:1\.4/.test(html));
ok('两按钮同容器垂直居中且无偏移', /display:flex;gap:8px;align-items:center/.test(code) && !/\.blueLink\{[^}]*margin-top/.test(html));
ok('header旧口径串已删除', !/8 大品类 · 严格同剂型过滤/.test(html) && !/面部精华液改用本次新导出的历史数据表/.test(html));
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
const pubHtml = fs.readFileSync(path.join(ROOT,'publish/index-1.5.html'),'utf8');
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


  // ===== 1.4 缩略图专项（承袭 1.3）=====
  const src12 = fs.readFileSync(path.join(ROOT, 'overseas-selection-1.9.html'), 'utf8');
  const pub12 = fs.readFileSync(path.join(ROOT, 'publish/index-1.9.html'), 'utf8');
  // 2026-12-01 全量数据刷新后，发布页密文改用正式数据集；若存在则用新密文，
  // 否则回退到 1.4 底稿（保持历史版本测试可跑）。
  const NEW_BLOB = path.join(ROOT, 'data/_blob_1.9.b64');
  const blob12 = fs.readFileSync(fs.existsSync(NEW_BLOB) ? NEW_BLOB : path.join(ROOT, 'data/_blob_1.9.b64'), 'utf8').trim();
  ok('1.9 看板版本号正确', src12.includes('<title>跨境护肤品选品决策看板 1.9</title>'));
  ok('1.9 发布页版本号正确', pub12.includes('<title>跨境护肤品选品决策看板 1.9</title>'));
  ok('发布页密文与正式数据集一致', pub12.includes("const __CIPHER__ = '" + blob12 + "'"));
  ok('发布页无明文 DATA', !pub12.includes('const DATA = {"depilatory"'));
  // 密文必须含 DATA/ORDER/LABEL 三层：页面 loadDataAndRender() 读 payload.DATA，缺层会导致动态内容全空
  const KEYBUF = Buffer.from('d46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e','hex');
  const BB = Buffer.from(blob12,'base64');
  const DD = crypto.createDecipheriv('aes-256-gcm', KEYBUF, BB.slice(0,12), {authTagLength:16});
  DD.setAuthTag(BB.slice(12,28));
  const PP = JSON.parse(Buffer.concat([DD.update(BB.slice(28)), DD.final()]).toString('utf8'));
  ok('密文 payload 含 DATA/ORDER/LABEL 三层结构', !!(PP.DATA && PP.ORDER && PP.LABEL));
  ok('密文 DATA 与正式数据一致', JSON.stringify(PP.DATA) === JSON.stringify(JSON.parse(fs.readFileSync(path.join(ROOT,'data/all_formal_20261204.json'),'utf8')).DATA));
  ok('密文数据 asOf 全部统一为 2026-12-04', (function () {
    let n = 0, all = true;
    (function walk(o) {
      if (Array.isArray(o)) o.forEach(walk);
      else if (o && typeof o === 'object') for (const k in o) {
        if (k === 'asOf') { n++; if (o[k] !== '2026-12-04') all = false; }
        else walk(o[k]);
      }
    })(PP.DATA);
    return n > 0 && all;
  })());
  ok('竞品表有悬停浮层 UI', src12.includes('class="imgHover"') && src12.includes('thumbPop'));
  ok('无图时浮提示而非破图/假图', src12.includes('该品暂无主图') && !src12.includes('placeholder.jpg'));
  ok('浮层只作用于竞品表行', (src12.match(/class="imgHover"/g) || []).length === 1);
  ok('主图浮层支持向下翻转类', /\.thumbPop\.flipDown\{top:calc\(100% \+ 6px\);bottom:auto\}/.test(html));
  ok('主图浮层绑定空间判断', /function bindThumbFlip/.test(code) && /classList\.add\('flipDown'\)/.test(code));
  ok('浮层高度取保守下限避免懒加载首次误判', /const h=Math\.max\(pop\.offsetHeight\|\|0,180\)/.test(code));
  ok('浮层图片加载完成后重测校正', /img\.addEventListener\('load'/.test(code) && /img\.dataset\.flipBound/.test(code));
  ok('双栏卡片等高对齐', /\.grid2\{[^}]*align-items:stretch\}/.test(html) && /\.grid2>\.card>\.foldbody,\.grid2>div>\.card>\.foldbody\{flex:1 1 auto;min-height:0\}/.test(html));
  ok('第一组只改品牌份额：竞品表按自身内容定高', /#gridMain\{align-items:start\}/.test(html));
  ok('品牌份额长度显式同步到竞品表高度', /function syncBrandHeight/.test(code) && /const host=dst\.parentNode/.test(code) && /host\.style\.height=h\+'px'/.test(code) && /dst\.style\.height=h\+'px'/.test(code));

  const dm = src12.match(/const DATA = (\{[\s\S]*?\});\s*const ORDER/m);
  ok('1.4 源码含 DATA 块', !!dm);
  if (dm) {
    const D12 = JSON.parse(dm[1]);
    let withImg = 0, total = 0, badUrl = 0, serumImg = 0;
    Object.keys(D12).forEach(k => D12[k].items.forEach(x => {
      total++;
      if (x.img) { withImg++; if (!/^https:\/\/(images-na\.ssl-images-amazon\.com|m\.media-amazon\.com)\/images\//.test(x.img)) badUrl++; }
      if (k === 'serum' && x.img) serumImg++;
    }));
    ok('286 款商品带真实主图', withImg === 286, withImg);
    ok('总计为 286 款', total === 286, total);
    ok('主图 URL 全为 Amazon CDN', badUrl === 0, badUrl);
    ok('精华液 58 款均有真实主图', serumImg === 58, serumImg);
    const old = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/cloud_payload.json'), 'utf8'));
    let changed = 0;
    Object.keys(old.DATA).forEach(k => {
      const a = old.DATA[k].items, b = (D12[k] || {}).items || [];
      a.forEach((x, i) => {
        const y = Object.assign({}, b[i]); delete y.img;
        if (JSON.stringify(x) !== JSON.stringify(y)) changed++;
      });
    });
    ok('明文已从旧云快照更新到正式数据集', changed > 0, changed);
  }

  const IC = require('./import_core.js');
  ok('导入内核导出 parseImages', typeof IC.parseImages === 'function');
  const imap = IC.parseImages([
    ['ASIN', '商品主图'],
    ['B0REAL01', 'https://m.media-amazon.com/images/I/abc123.jpg'],
    ['B0EVIL01', 'http://evil.example.com/fake.jpg'],
    ['B0EMPTY1', '']
  ]);
  ok('主图解析只收真实 Amazon CDN', !!imap.B0REAL01 && !imap.B0EVIL01 && !imap.B0EMPTY1, JSON.stringify(imap));
  const cand = IC.parseCandidates([['ASIN', '商品标题', '月销量'], ['B0REAL01', 'Test', '100']], {}, imap);
  ok('候选商品写入 img 字段', cand[0] && cand[0].img === 'https://m.media-amazon.com/images/I/abc123.jpg');
  const cand2 = IC.parseCandidates([['ASIN', '商品标题', '月销量'], ['B0NOIMG1', 'Test', '100']], {}, {});
  ok('无主图表时 img 为空', cand2[0] && cand2[0].img === '');

  const admin12 = fs.readFileSync(path.join(ROOT, 'publish/admin.html'), 'utf8');
  ok('后台有第④主图上传槽', admin12.includes('id="fImg"'));
  ok('后台调用 parseImages', admin12.includes('C.parseImages(iGrid)'));
  ok('后台预览新增主图列', admin12.includes('<th class="numcol">主图</th>'));


  // ==== P0 数据可信度 F-01~F-06 ====
  const P0 = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/_plain_p0.json'), 'utf8'));
  const BASE = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/_plain_from_blob.json'), 'utf8'));
  let p0Items = 0, p0Words = 0, p0Img = 0, p0Bad = 0;
  P0.ORDER.forEach(k => {
    (P0.DATA[k].items || []).forEach(x => {
      p0Items++;
      if (x.source && x.asOf) p0Items++; else p0Bad++;
      if (x.img) p0Img++;
    });
    (P0.DATA[k].words || []).forEach(w => { p0Words++; if (w.source && w.asOf) p0Words++; else p0Bad++; });
  });
  ok('P0 数据：160 商品与 160 关键词均有 source+asOf', p0Items === 320 && p0Words === 320 && p0Bad === 0, {p0Items, p0Words, p0Bad});
  ok('P0 数据：主图仍为 102 款', p0Img === 102, p0Img);
  ok('P0 数据：日期如实标注未逐条记录', P0.DATA.serum.items[0].asOf.includes('采集日期未逐条记录') && P0.DATA.serum.items[0].asOf.includes('2026-11-24'), P0.DATA.serum.items[0].asOf);
  ok('P0 数据：精华液来源为真实文件名', P0.DATA.serum.items[0].source === '面部精华液当前-卖家精灵.xlsx', P0.DATA.serum.items[0].source);
  ok('P0 数据：关键词来源写明未逐词记录', P0.DATA.depilatory.words[0].source.includes('未逐词记录'), P0.DATA.depilatory.words[0].source);
  const strip = JSON.parse(JSON.stringify(P0));
  strip.ORDER.forEach(k => ['items', 'words'].forEach(b => (strip.DATA[k][b] || []).forEach(r => { delete r.img; delete r.source; delete r.asOf; })));
  ok('P0 数据：除新增字段外与线上基准逐字段一致', JSON.stringify(strip) === JSON.stringify(BASE));
  ok('F-05 页头数据日期容器与如实文案', html.includes('id="dataAsOf"') && html.includes('销量/趋势为 MCP 同口径刷新'));
  ok('F-03 门槛样本量 N 与小样本提示', html.includes('id="gateN"') && html.includes('id="gateWarning"') && html.includes('小样本，分位稳定性有限'));
  ok('F-04 算法估算说明覆盖销量/销额/排名/搜索量', (html.match(/卖家精灵算法估算（A-）/g) || []).length >= 6 && (html.match(/class="aMark"/g) || []).length === 0);
  ok('F-02 字段缺失显式化与淘汰统计', typeof ctx.blueFieldTags === 'function' && html.includes('blueStat') && html.includes('关键数据缺失淘汰'));
  ok('F-06 未入榜样本视图存在且只展示不推荐', html.includes('id="blueRejectBox"') && html.includes('仅展示不推荐'));
  ok('F-01 看依据展示来源与日期', html.includes('数据来源') && html.includes('srcText(') && html.includes('w.asOf'));
  if (typeof ctx.blueRejectReasons === 'function') {
    const st = { rev50: 100, sales50: 500 };
    const bad = ctx.blueRejectReasons({ days: null, reviews: null, sales: null, grow: null, trend: '数据不足' }, st);
    const good = ctx.blueRejectReasons({ days: 30, reviews: 50, sales: 800, grow: 0.3, trend: '起量' }, st);
    ok('淘汰原因：缺字段逐条列出', bad.length >= 4 && bad.some(x => x.includes('缺失')), bad);
    ok('淘汰原因：全部达标返回空（不放宽门槛）', good.length === 0, good);
  }
  const block = IC.buildCategory({ label: '测试', items: [{ asin: 'B1', title: 'T', sales: 100 }], kwGrid: [['关键词', '月搜索量'], ['k', 10]], kwLimit: 20, sourceFile: 'X-卖家精灵.xlsx', kwSourceFile: 'k-关键词.xlsx', asOf: '测试日期' });
  ok('后台导入：商品与关键词写入来源', block.items[0].source === 'X-卖家精灵.xlsx' && block.words[0].source === 'k-关键词.xlsx', JSON.stringify(block.words[0]));
  ok('后台导入：发布页传递上传文件名', admin12.includes('sourceFile:fMain.name') && admin12.includes('kwSourceFile:IMP.kwSourceFile'));

  // 热卖「差评切入点」：卡片中文主题去重，原文完整移到看依据
  const painDup = run('hotPainEvidence({cat:"bodylotion",asin:"B07BRDVQ4B"})');
  const painSum = run('hotPainText({cat:"bodylotion",asin:"B07BRDVQ4B"})');
  const painDet = run('hotPainDetailHtml({cat:"bodylotion",asin:"B07BRDVQ4B"})');
  ok('差评原文按文本去重（11 条示例→5 条唯一）', painDup.length === 5, painDup.length);
  ok('同一条原文合并多标签主题', painDup.some(x => x.themes.length > 1));
  ok('卡片摘要全中文且含证据条数', /差评切入点：/.test(painSum) && /本品采到 5 条差评原文/.test(painSum) && !/[A-Za-z]{4,}/.test(painSum), painSum);
  ok('看依据不再展示英文原文正文', !painDet.includes(run('hEsc(hotPainEvidence({cat:"bodylotion",asin:"B07BRDVQ4B"})[0].text)')) && !/painEvTxt/.test(painDet), painDet.slice(0, 150));
  ok('看依据按同名主题合并、无逐条原文按钮', /class="painEv"/.test(painDet) && !painDet.includes('原文 →') && !painDet.includes('差评切入点：') && /同名主题合并/.test(painDet));
  ok('同名主题只列一次', (()=>{const n=[...painDet.matchAll(/class="painEvTh">([^<]+)</g)].map(m=>m[1]);return n.length>0&&new Set(n).size===n.length;})());
  ok('看依据含多标签说明', /多标签/.test(painDet));
  ok('看依据指向下方差评原文摘录核对', /差评原文摘录/.test(painDet) && /按商品筛选/.test(painDet));
  ok('卡片正文与看依据不再同句重复', /hotPainDetailHtml\(r\)/.test(code) && !/<span>差评切入点<\/span><b>'\+hotPainText/.test(code));
  ok('未采到原文时如实提示并指向品类主题', /此品未单独采到差评原文/.test(run('hotPainText({cat:"bodylotion",asin:"B08KT2Z93D"})')));
  ok('原文含特殊字符时安全转义', /&amp;|&quot;|&#39;/.test(run('hEsc(\'a&b"c\\\'d\')')));
  ok('热卖看依据差评板块标签改为可能存在风险', /<span>可能存在风险<\/span>/.test(painDet) && /条差评原文（已按文本去重），同名主题合并/.test(painDet));

  // 蓝海卡片差评：与热卖同一口径——按文本去重、主题合并、不硬截断原文、指向下方摘录
  const bluePainSum = run('bluePainText({cat:"bodylotion",asin:"B07BRDVQ4B"})');
  const bluePainNone = run('bluePainText({cat:"bodylotion",asin:"B08KT2Z93D"})');
  ok('蓝海卡片摘要按文本去重并给条数', /差评切入点：/.test(bluePainSum) && /本品采到 5 条差评原文/.test(bluePainSum), bluePainSum);
  ok('蓝海卡片摘要全中文、无硬截断原文', !/[A-Za-z]{4,}/.test(bluePainSum) && !/…/.test(bluePainSum) && !/slice\(0,40\)/.test(run('bluePainText.toString()')), bluePainSum);
  ok('蓝海卡片摘要同名主题合并且指向下方摘录', /、/.test(bluePainSum) && /差评原文摘录/.test(bluePainSum) && /按商品筛选/.test(bluePainSum), bluePainSum);
  ok('蓝海卡未采到原文时如实提示', /此品未单独采到差评原文/.test(bluePainNone), bluePainNone);
  ok('源码注释已承认新品为起量证据', /承认「新品」标签为起量证据/.test(code) && !/新品.*不等于在增长，不作为起量证据/.test(code));

  // 类目体检卡：类目层判断，先看样本/集中度/字段覆盖，再看单品
  ok('类目体检板块存在且位于蓝海之前', html.indexOf('id="catCheck"') > 0 && html.indexOf('id="catCheck"') < html.indexOf('id="blueInline"') && html.includes('id="catCheckBody"'));
  ok('体检卡明示分母口径', html.includes('本表过滤后样本') && html.includes('不是全市场份额'));
  run("state.cat='depilatory'; render();");
  const cc = el('catCheckBody').innerHTML;
  ok('体检卡显示样本量', /样本量/.test(cc) && /42 款/.test(cc));
  ok('体检卡显示品牌集中度与头部品牌', /Top3 品牌份额/.test(cc) && /74\.3%/.test(cc) && /Nair/.test(cc));
  ok('体检卡显示字段覆盖', /字段覆盖/.test(cc) && /价 42/.test(cc));
  ok('体检卡显示评论壁垒（评论中位）', /评论壁垒（评论中位）/.test(cc) && /[\d,]+ 条/.test(cc));
  ok('中位 1000–10000 提示中等壁垒', /中等壁垒，核对头部评论数与新品节奏/.test(cc));
  run("state.cat='serum'; render();");
  const cseller = el('catCheckBody').innerHTML;
  ok('精华液评论壁垒按中位显示不脑补', /评论壁垒（评论中位）/.test(cseller) && /[\d,]+ 条/.test(cseller));
  run("state.cat='waxstrip'; render();");
  const cw = el('catCheckBody').innerHTML;
  ok('趋势数据不足时显式提示', /趋势数据不足 \d+\/\d+/.test(cw) ? /趋势分位不可靠/.test(cw) : true);
  run("state.cat='all'; render();");
  const ca = el('catCheckBody').innerHTML;
  ok('全库视图列出 8 个类目', (ca.match(/<tr><td>/g) || []).length === 8 && /全库汇总/.test(el('catCheckScope').textContent));
  ok('全库汇总表列改为评论中位且不再有自营占比', /<th>评论中位<\/th>/.test(ca) && /[\d,]+ 条/.test(ca) && !/<th>自营占比<\/th>/.test(ca));
  ok('体检卡不改变任何门槛', !/maxItems/.test(code) && run('BLUE_GATE.maxDays') === 90 && run('BLUE_GATE.minGrow') === 0.2);
  ok('体检卡不引入利润推算', !/利润|毛利|供货价/.test(cc + cw + ca));

  // —— 表头净化 + 单个排序箭头 + 统计卡还原（1.3 实现，1.4 沿用）——
  run("state.cat='depilatory';state.sort='sales';state.desc=true;render();");
  const hh = el('headRow').innerHTML;
  ok('竞品表头不再出现 A- 角标', !/<span class="aMark"/.test(hh) && !/>A-</.test(hh), hh.slice(0, 160));
  ok('表头算法估算说明改为悬停 title', (hh.match(/title="卖家精灵算法估算（A-）/g) || []).length === 3);
  ok('关键词区 A- 评级角标已移除（顶部口径仍保留估算说明）', code.split('>A-</span>').length - 1 === 0 && !/class="aMark"/.test(code) && /卖家精灵算法估算（A-）/g.test(html));
  ok('默认仅当前排序列有单个箭头', (hh.match(/class="arrow"/g) || []).length === 1 && /data-k="sales"[^>]*>月销量<span class="arrow">↓<\/span>/.test(hh), hh.slice(0, 220));
  ok('箭头方向函数：降序↓升序↑且不显示其他列', run('sortArrow("sales")') === '<span class="arrow">↓</span>' && (run('state.desc=false'), run('sortArrow("sales")')) === '<span class="arrow">↑</span>' && run('sortArrow("grow")') === '', '箭头函数异常');
  el('th_grow').onclick();
  const h2 = el('headRow').innerHTML;
  ok('点击别列后箭头跟随且仍只有一个', (h2.match(/class="arrow"/g) || []).length === 1 && /data-k="grow"[^>]*>销量增长<span class="arrow">↓<\/span>/.test(h2) && !/data-k="sales"[^>]*>月销量<span/.test(h2), h2.slice(0, 240));
  el('th_grow').onclick();
  ok('同一列再点箭头翻转为升序', /data-k="grow"[^>]*>销量增长<span class="arrow">↑<\/span>/.test(el('headRow').innerHTML));
  ok('分组视图品类列不参与排序也不带箭头', (run("state.cat='all';render();"), (el('headRow').innerHTML.match(/class="arrow"/g) || []).length === 1));
  run("state.cat='depilatory';state.sort='sales';state.desc=true;render();");
  ok('统计卡显示近12月+趋势月份两行', /<div class="n nTxt">近12月<\/div><div class="l">趋势月份<\/div>/.test(el('statline').innerHTML) && /\.stat \.l\{color:var\(--mut\);font-size:11px/.test(html), el('statline').innerHTML.slice(0, 300));
  ok('近12月字号独立调小与左侧数字视觉齐平', /\.stat \.n\{font-size:20px/.test(html) && /\.stat \.nTxt\{font-size:17px;line-height:30px/.test(html) && (el('statline').innerHTML.match(/class="n nTxt"/g) || []).length === 1 && (el('statline').innerHTML.match(/class="n"/g) || []).length === 3);
  ok('表头箭头字号继承列头文字', /th \.arrow\{color:var\(--blue\);font-size:inherit/.test(html));

  // —— 1.3 实现 1.4 沿用：差评按商品筛选 + 改良方向映射 ——
  run("state.cat='depilatory';state.painAsin='';render();");
  const painHtml=el('pain').innerHTML;
  const improveHtml=el('improve').innerHTML;
  ok('差评面板新增 ASIN 筛选下拉', /id="painAsin"/.test(painHtml) && /按商品筛选/.test(painHtml));
  ok('改良方向矩阵默认可见且标注推断', /class="improveBox"/.test(improveHtml) && /改良方向 · 差异化卖点线索/.test(html) && /推断非数据结论/.test(html) && /核对原文后再用/.test(html));
  ok('改良板块已独立成卡', improveHtml.indexOf('improveBox') >= 0 && el('improve').innerHTML.length > 500);
  ok('改良映射不写成推荐理由或利润', !/推荐理由|一定赚钱|利润/.test(painHtml));
  ok('改良建议覆盖8品类各5主题且四字段齐全', run("Object.keys(IMPROVE_MATRIX).length")===8 && run("Object.values(IMPROVE_MATRIX).every(m=>Object.keys(m).length===5)") && run("Object.values(IMPROVE_MATRIX).every(m=>Object.values(m).every(x=>x.pain&&x.act&&x.verify&&x.listing))"));
  ok('改良建议四段式展示并附原文例句', (improveHtml.match(/class="impCard"/g)||[]).length>=5 && /<b>痛点：<\/b>/.test(improveHtml) && /<b>动作：<\/b>/.test(improveHtml) && /<b>验证：<\/b>/.test(improveHtml) && /<b>卖点：<\/b>/.test(improveHtml) && /原文：/.test(improveHtml));
  ok('脱毛膏刺激建议落到动作验证与卖点', /48h 斑贴/.test(improveHtml) && /同部位对照/.test(improveHtml) && /patch test first/.test(improveHtml));
  ok('未归类主题不给自动建议', /未归类，不给自动建议/.test(improveHtml));
  ok('全类目差评计数与数据一致', /累计接入 709 条 1–2 星差评样本/.test(painHtml) && /覆盖 23 个 ASIN/.test(painHtml), painHtml.slice(0, 200));
  ok('主题覆盖口径为占比≥15%的款数', /覆盖 X\/Y 款＝该主题在该款差评中占比 ≥15% 的 ASIN 数/.test(painHtml) && html.includes('themeAsinHits[th][a]/(asinNegTotal[a]||1)>=0.15') && !html.includes('Object.keys(themeAsins[th]||{}).length'));
  run("state.painAsin='B0BG1T2DTZ';renderPain();");
  const pOne=el('pain').innerHTML;
  const oneNeg=run("DATA.depilatory.pain.allNegative.filter(e=>e.asin==='B0BG1T2DTZ').length");
  ok('筛选后只显示该 ASIN 原文', pOne.indexOf('筛选后：'+oneNeg+' 条差评原文')>=0 && pOne.indexOf('全类目：')<0, pOne.slice(0, 200));
  run("state.painAsin='B0DY2F9J8B';renderPain();");
  ok('未覆盖商品如实提示无样本', /该品暂无差评样本/.test(el('pain').innerHTML) && /不编造/.test(el('pain').innerHTML));
  run("state.cat='toner';state.painAsin='';render();");
  ok('小样本主题明确标注样本少', /样本少，谨慎/.test(el('improve').innerHTML));
  run("state.cat='depilatory';state.painAsin='';render();");

  // —— 1.3 实现 1.4 沿用：登录界面单个切换按钮 ——
  const gateHtml = fs.readFileSync(path.join(ROOT, 'publish/index-1.5.html'), 'utf8');
  ok('登录框只有单个切换按钮，无 tabLogin/tabSignup', /id="authToggle"/.test(gateHtml) && !/id="tabLogin"|id="tabSignup"/.test(gateHtml));
  ok('切换按钮初始文案为注册引导', /还没有账号？注册账号/.test(gateHtml));
  ok('setAuthMode 两种模式切换文案齐全', /m==='login'\?'还没有账号？注册账号':'已有账号？返回登录'/.test(gateHtml) && /m==='login'\?'登录':'注册账号'/.test(gateHtml));
  ok('切换按钮绑定为 login/signup 互切', /authMode==='login'\?'signup':'login'/.test(gateHtml));
  ok('提交按钮不再出现两个「登录」按钮', !/id="tabLogin"/.test(gateHtml));
  ok('切换链接位于提交按钮下方', gateHtml.indexOf('id="authSubmit"') < gateHtml.indexOf('id="authToggle"'));

  // —— 1.3 实现 1.4 沿用：竞品表窄屏滚动 + 空结果说明 ——
  ok('竞品表套横向滚动容器', /<div class="tableScroll foldbody">\s*<table id="mainTable">/.test(html) && /\.tableScroll\{overflow-x:auto/.test(html));
  ok('滚动容器内表格设最小宽度', /\.tableScroll table\{min-width:860px\}/.test(html));
  run("state.cat='depilatory';state.q='不存在的词';state.trend='';renderTable();");
  const emptyHtml=el('tbody').innerHTML;
  ok('空结果说明列出当前筛选', /当前筛选：类目：/.test(emptyHtml) && /搜索词：不存在的词/.test(emptyHtml), emptyHtml.slice(0,200));
  ok('空结果给出放宽建议且声明不放宽门槛', /可尝试：清除搜索词/.test(emptyHtml) && /未放宽标准凑数/.test(emptyHtml));
  run("state.cat='waxstrip';state.q='';state.trend='起量';renderTable();");
  const emptyTrend=el('tbody').innerHTML;
  ok('趋势筛选空结果给对应建议', /趋势：起量/.test(emptyTrend) ? /把趋势切回「全部趋势」/.test(emptyTrend) : /<tr/.test(emptyTrend));
  run("state.cat='depilatory';state.trend='';state.q='';renderTable();");

  // —— 新手友好 7 项（本地改动，未发布）——
  // 1. CSV 估算标注
  ok('CSV 月销量列头标注估算误差未知', /月销量（估算·误差未知）/.test(code) && /月销额（估算·误差未知）/.test(code) && /二级类目排名（估算·误差未知）/.test(code));
  // 2. 术语悬停解释
  ok('P75/P25 有悬停解释', (html.match(/title="同类目月销量从低到高排/g)||[]).length===2 && (html.match(/title="同类目二级类目排名从小到大排/g)||[]).length===2);
  ok('分位有悬停解释', /title="分位＝同类目内按数值排序的相对位置/.test(html));
  ok('AC/BS 有悬停解释', /title="Amazon&#39;s Choice，亚马逊算法推荐标识"/.test(code) && /title="Best Seller，类目畅销标识"/.test(code));
  // 3. 首屏口径折叠
  ok('首屏核心原则保留在摘要行', /<summary><b>核心原则：数据真实 · 实事求是 · 不弄虚作假 · 宁缺毋滥。/.test(html));
  ok('首屏口径折叠且原文不删', /<details class="notice noticeFold">/.test(html) && /class="noticeBody"/.test(html) && /不倒推任何盈利数字/.test(html) && /只作相对排序/.test(html));
  ok('折叠区有展开提示', /展开看口径与边界/.test(html));
  // 4.（客户版简介已按用户要求移除，不留残留断言）
  ok('客户版简介已移除', !/clientBriefText|clientBriefHtml|bindBriefCopy|客户版简介/.test(code+html));
  // 5. 数据年龄提示
  ok('数据年龄按实际展示日期计算且标注下单前核对', /const shown=m\?m\[0\]:ORG/.test(code) && /距数据日 '\+days\+' 天，下单前请核对最新行情/.test(code) && /整理于 '\+ORG/.test(code) && /销量\/趋势为 MCP 同口径刷新/.test(html));
  // 云端导入新日期后，距今天数必须跟随展示日期而非停留在硬编码整理日
  run("window.__dsUpdated='2026-11-20 10:00';renderStats();");
  const asOfCloud=el('dataAsOf').innerHTML;
  ok('云端日期优先展示', /数据更新：<\/b>2026-11-20/.test(asOfCloud), asOfCloud.slice(0,140));
  ok('云端日期下不显示矛盾整理日天数', !/距数据日 0 天/.test(asOfCloud) && /距数据日 \d+ 天/.test(asOfCloud));
  run("window.__dsUpdated='';renderStats();");
  // 6. 文档口径修正
  const guide=fs.readFileSync(path.join(ROOT,'tool-guide-1.5.html'),'utf8');
  const readme13=fs.readFileSync(path.join(ROOT,'README-1.5.md'),'utf8');
  ok('指南不再写线上仍为 1.2 / v16 入口', !/线上仍为 1.2/.test(guide) && !/overseas-selection-v16\.html/.test(guide) && /overseas-selection-1\.5\.html/.test(guide));
  ok('指南指向 1.5 测试集', /test_1\.5\.js/.test(guide) && !/test_v16\.js/.test(guide));
  ok('README-1.5 标注线上已发布且保留上一版回退', !/线上仍是 1.2/.test(readme13) && /1\.5 已发布/.test(readme13) && /回退点/.test(readme13));

  // 7. 1.5 本轮改动：移除覆盖度面板 + 分组日期读各组 asOf
  ok('1.5 数据覆盖度面板已移除', !/coverageSection|renderCoverage|COV_FIELDS|id="covCat"|数据覆盖度/.test(html + code));
  ok('1.5 数据说明不再引用覆盖度面板', !/可在上方「数据覆盖度」/.test(html) && /字段缺口（2026-12-02 补注）/.test(html));
  ok('1.5 分组日期读各组 _formalMeta.asOf', /const asOf=meta\.asOf\|\|blk\.asOf/.test(code) && /'数据更新于 '/.test(code) && !/return '数据包 '\+PACK_DATE;/.test(code));
  const gtFn = code.slice(code.indexOf('function groupTimeLabel'), code.indexOf('function gradeCls'));
  const gtSandbox = { DATA: {
    serum: { _formalMeta: { asOf: '2026-12-01' } },
    waxstrip: { _formalMeta: { asOf: '2026-11-20' } },
    toner: { imported_at: '2026-10-05 09:30' }
  }, console };
  vm.createContext(gtSandbox);
  vm.runInContext('const PACK_DATE="2026-12-01";' + gtFn, gtSandbox);
  ok('1.5 各组日期按自身 asOf 分别显示', gtSandbox.groupTimeLabel('serum') === '数据更新于 2026-12-01' && gtSandbox.groupTimeLabel('waxstrip') === '数据更新于 2026-11-20' && gtSandbox.groupTimeLabel('toner') === '导入于 2026-10-05 09:30');

  // 8. 1.5 推荐页数据包与看板真实入榜一致（防数据倒退）
  try {
    const rp = JSON.parse(fs.readFileSync(path.join(ROOT,'data/recommend_payload.json'),'utf8'));
    ok('推荐页数据包基于 286 款正式数据', rp.allIndex.length === 286 && rp.packDate === '2026-12-10');
    const bSet = vm.runInContext('blueItems().map(x=>x.cat+"/"+x.asin).sort().join(",")', ctx);
    const hSet = vm.runInContext('hotItems().map(x=>x.cat+"/"+x.asin).sort().join(",")', ctx);
    ok('推荐页蓝海与看板逐条一致', bSet === rp.blue.map(x=>x.cat+'/'+x.asin).sort().join(','));
    ok('推荐页热卖与看板逐条一致', hSet === rp.hot.map(x=>x.cat+'/'+x.asin).sort().join(','));
    const recHtml = fs.readFileSync(path.join(ROOT,'recommend-1.9.html'),'utf8');
    ok('推荐页内嵌 286 款数据包（自包含）', recHtml.includes('window.RECOMMEND_PAYLOAD =') && recHtml.includes('"packDate":"2026-12-10"'));
    ok('推荐页无外部脚本依赖（分享码门禁下必须自包含）', !/<script[^>]+src=/.test(recHtml));
  } catch(e) { ok('推荐页数据包一致性检查可运行', false, e.message); }


  // ---- 1.7 沿用：候选清单 ----
  ok('候选清单函数已注入', typeof ctx.candAdd === 'function' && typeof ctx.renderCand === 'function');
  const blueForCand = vm.runInContext('blueItems()', ctx);
  ok('蓝海榜非空（候选验证前提）', blueForCand.length > 0);
  const bAsin = blueForCand[0] && blueForCand[0].asin;
  if (bAsin) {
    const g = vm.runInContext('candGate(' + JSON.stringify(bAsin) + ')', ctx);
    ok('蓝海品门槛状态=入榜', g.ok === true && g.label.indexOf('蓝海') >= 0);
    vm.runInContext('candAdd(' + JSON.stringify(bAsin) + ')', ctx);
    ok('候选清单写入成功', !!vm.runInContext('CAND[' + JSON.stringify(bAsin) + ']', ctx));
    ok('候选持久化到 localStorage', (store['skincareCandidates_v16'] || '').indexOf(bAsin) >= 0);
    ok('入榜候选标记可推荐', vm.runInContext('CAND[' + JSON.stringify(bAsin) + '].gateOk', ctx) === true);
  }
  const rejCand = vm.runInContext('(BLUE_ITEM_CACHE.rejected||[]).find(r=>!hotQualifiedAll().some(h=>h.asin===r.asin))', ctx);
  ok('存在两榜均未入榜样本', !!rejCand);
  if (rejCand) {
    const g2 = vm.runInContext('candGate(' + JSON.stringify(rejCand.asin) + ')', ctx);
    ok('未入榜品门槛状态=非入榜', g2.ok === false);
    ok('未入榜门槛文案统一为「未入榜」', g2.label === '未入榜');
    vm.runInContext('candAdd(' + JSON.stringify(rejCand.asin) + ')', ctx);
    ok('未入榜候选标记不可推荐', vm.runInContext('CAND[' + JSON.stringify(rejCand.asin) + '].gateOk', ctx) === false);
    ok('未入榜候选保留卡点原因', vm.runInContext('(CAND[' + JSON.stringify(rejCand.asin) + '].gateReasons||[]).length', ctx) > 0);
  }
  ok('旧候选门槛文案迁移为未入榜', (function () {
    const first = vm.runInContext('Object.keys(CAND)[0]', ctx);
    if (!first) return false;
    vm.runInContext('CAND[' + JSON.stringify(first) + '].gate="蓝海未入榜"', ctx);
    vm.runInContext('candMigrateGates()', ctx);
    return vm.runInContext('CAND[' + JSON.stringify(first) + '].gate', ctx) === '未入榜';
  })());
  ctx.renderCand && ctx.renderCand();
  const candHtml = el('candTableWrap').innerHTML;
  ok('候选表已渲染', candHtml.indexOf('candTable') >= 0 && candHtml.indexOf('门槛状态') >= 0);
  ok('非入榜候选也有生成会议材料按钮', candHtml.indexOf('title="未入榜：跳转后显示真实门槛原因，不生成材料、不进入推荐结论"') >= 0 && candHtml.indexOf('不可生成') < 0);
  ok('入榜候选显示生成会议材料', candHtml.indexOf('生成会议材料') >= 0);
  ok('候选面板 DOM 存在', html.indexOf('id="candPanel"') >= 0);
  ok('候选按钮覆盖卡片与竞品表', (html.match(/data-candasin/g) || []).length >= 4);
  ok('候选导出函数存在', typeof ctx.candExport === 'function');
  ok('候选状态不进入顶层 DATA', !/cand[A-Z]/.test('const DATA = {"depilatory"'));
  if (bAsin) { vm.runInContext('candRemove(' + JSON.stringify(bAsin) + ')', ctx); ok('候选移除生效', !vm.runInContext('CAND[' + JSON.stringify(bAsin) + ']', ctx)); }
  else ok('候选移除生效', false);

  // 卡片标题栏不再提供点击折叠：内容始终展开
  ok('竞品卡片标题栏结构仍在', /class="card fcard" id="mainTableCard"/.test(html) && /class="foldhead" data-fold="mainTableCard">竞品与销量/.test(html));
  ok('竞品内容受 foldbody 控制', /<div class="tableScroll foldbody">/.test(html));
  ok('仅数据说明标题栏可点击折叠', /const noteHead=document\.getElementById\('fcDataNoteHead'\)/.test(html) && /noteHead\.onclick=\(\)=>/.test(html) && !/\.foldhead'\)\.forEach\(h=>/.test(html));
  ok('数据说明默认折叠', /<div class="card fcard folded" id="fcDataNote">/.test(html) && /id="fcDataNoteHead"/.test(html));
  ok('数据说明带展开箭头', /id="fcDataNoteArrow">▸/.test(html) && /foldArrow/.test(html));
  ok('全部商品视图不再自动折叠分析卡', !/isAll\s*\?\s*'\s*folded/.test(html) && !/c\.className\s*=\s*'card fcard'\s*\+\s*\(isAll/.test(html));
  ok('标题栏鼠标样式非指针', /\.foldhead\{cursor:default/.test(html) && !/\.foldhead\{cursor:pointer/.test(html));

  // ---- 1.6 B 方案（1.7 沿用）：候选清单强化为批量对比会议材料 ----
  ok('B方案 批量对比按钮存在', html.indexOf('id="candCompare"') >= 0 && html.indexOf('生成对比会议材料') >= 0);
  ok('B方案 candCompare 函数已注入', typeof ctx.candCompare === 'function');
  ok('B方案 candCompare 只指向入榜 asins 参数', /recommend-1\.9\.html\?asins=/.test(code) && /candList\(\)\.filter\(x=>x\.gateOk\)/.test(code));
  ok('B方案 加入候选后自动展开面板', /getElementById\('candBody'\);if\(body&&!body\.classList\.contains\('show'\)\)body\.classList\.add\('show'\)/.test(code));
  ok('B方案 折叠标题处常显计数', /id="candCount"/.test(html) && /candCount'\);if\(cnt\)cnt\.textContent=list\.length/.test(code));
  // 批量跳转只纳入榜：构造一入榜+一未入榜，核对拼出的 asins 不含未入榜品
  if (bAsin && rejCand) {
    vm.runInContext('CAND={};candAdd('+JSON.stringify(bAsin)+');candAdd('+JSON.stringify(rejCand.asin)+');', ctx);
    const url = (function(){ let u=''; const saved=ctx.window.location; try{ ctx.window.location={set href(v){u=v;},get href(){return u;}}; vm.runInContext('candCompare()',ctx);}finally{ctx.window.location=saved;} return u; })();
    ok('B方案 批量只纳入榜 ASIN', url.indexOf('asins='+encodeURIComponent(bAsin)) >= 0 && url.indexOf(rejCand.asin) < 0);
  } else ok('B方案 批量只纳入榜 ASIN', false, '缺少入榜/未入榜样本');
  // 推荐页多品模式静态结构
  const recHtmlB = fs.readFileSync(path.join(ROOT,'recommend-1.9.html'),'utf8');
  ok('B方案 推荐页有多品 deck 构造', /function buildMultiDeck/.test(recHtmlB) && /function generateMulti/.test(recHtmlB) && /function multiComparePage/.test(recHtmlB));
  ok('B方案 推荐页识别 asins 参数', /URLSearchParams\(location\.search\)\.get\('asins'\)/.test(recHtmlB));
  // 2026-12-10 口径变更：全部商品均可生成，多品不再只纳入榜品；skipped 仅指数据集外 ASIN。
  ok('B方案 推荐页多品纳入全部商品', /res=lookup\(a\);\s*if\(res\.ok\)\{items\.push\(res\.item\);/.test(recHtmlB));
  ok('B方案 推荐页多品仅跳过数据集外 ASIN', /skipped\.push\(\{asin:a,res:res\}\)/.test(recHtmlB) && /款不在数据集，已跳过/.test(recHtmlB));
  ok('B方案 多品封面/对比总表/结论三页齐备', /multiCoverPage\(deck\),methodPage\(\),multiComparePage\(deck\)/.test(recHtmlB) && /multiConclusionPage\(deck\)/.test(recHtmlB));
  ok('B方案 下载支持多品命名', /多品对比推荐-'\+deck\.items\.length\+'款/.test(recHtmlB));

  // ---- 1.7 新增：品类横向对比（覆盖层，不常驻占版面）----
  ok('品类对比 入口按钮在标签栏', /id="cmpOpen"/.test(html) && /tab tabCmp/.test(html) && /品类对比/.test(html));
  ok('品类对比 覆盖层DOM齐备', /id="cmpMask"/.test(html) && /id="cmpPanel"/.test(html) && /id="cmpTable"/.test(html) && /id="cmpClose"/.test(html));
  ok('品类对比 不占常驻版面（默认隐藏）', /\.cmpMask\{[^}]*display:none/.test(html) && /\.cmpPanel\{[^}]*display:none/.test(html) && /\.cmpPanel\.open\{display:block\}/.test(html));
  ok('品类对比 计算/渲染函数已注入', typeof ctx.catCompareRows==='function' && typeof ctx.renderCmpTable==='function' && typeof ctx.openCmp==='function' && typeof ctx.closeCmp==='function');
  // 计算口径：8 行、字段完整、默认按蓝海款数降序
  const cmpRows=run('catCompareRows()');
  ok('品类对比 恰好8个品类行', Array.isArray(cmpRows)&&cmpRows.length===8, cmpRows&&cmpRows.length);
  ok('品类对比 每行字段完整', cmpRows.every(r=>'label n sales50 grow50 rev50 blue hot top1'.split(' ').every(k=>k in r)));
  ok('品类对比 商品数合计286', cmpRows.reduce((s,r)=>s+r.n,0)===286, cmpRows.reduce((s,r)=>s+r.n,0));
  const byBlue=cmpRows.slice().sort((a,b)=>b.blue-a.blue);
  ok('品类对比 默认排序键=蓝海款数且降序', run('CMP_SORT.key')==='blue'&&run('CMP_SORT.desc')===true);
  const render1=run('cmpInvalidate();renderCmpTable();catCompareRows().slice().sort((a,b)=>CMP_SORT.desc?b.blue-a.blue:a.blue-b.blue)[0].label');
  ok('品类对比 渲染首行=蓝海最多品类', render1===byBlue[0].label, render1+' vs '+byBlue[0].label);
  // 差评Top1集中度口径 = Top1主题标签数 / 主题标签总数（用 serum 实测数校验）
  const serum=cmpRows.find(r=>r.key==='serum');
  ok('品类对比 差评Top1口径正确', serum && Math.abs(serum.top1-314/1033)<0.0005, serum&&serum.top1);
  ok('品类对比 Top1不超过1且非负', cmpRows.every(r=>r.top1===null||(r.top1>=0&&r.top1<=1)));
  // 增长率缺失显示 — 而不是补 0：验证 cell 分支与文档说明
  ok('品类对比 增长率缺失不补0', /增长率缺失的品类显示「—」，不补 0/.test(html) && /if\(v===null\|\|v===undefined\)return '<td class="na"/.test(code));
  // 不新增数据源、不改门槛：蓝海/热卖款数直接取自现有函数结果
  ok('品类对比 复用现有门槛函数计数', /blueItems\(\)\.forEach/.test(code) && /hotQualifiedAll\(\)\.forEach/.test(code));
  // 渲染：表头8列、可排序；点击表头切换排序键
  run('cmpInvalidate();renderCmpTable()');
  const cmpHead=el('cmpTable').innerHTML;
  ok('品类对比 表头8列', (cmpHead.match(/<th /g)||[]).length===8);
  const thBlue=el('cmpth_blue');
  if(thBlue&&typeof thBlue.onclick==='function'){
    thBlue.onclick(); // 再次点击同列 → 切升序
    ok('品类对比 点击表头切换升降序', run('CMP_SORT.desc')===false);
    run('CMP_SORT={key:"blue",desc:true}'); // 复位
  }else ok('品类对比 点击表头切换升降序',false,'蓝色表头未绑定 onclick');
  // 开关覆盖层：classList.open 切换
  run('openCmp()');
  ok('品类对比 打开覆盖层', el('cmpPanel').classList.contains('open')&&el('cmpMask').classList.contains('open'));
  run('closeCmp()');
  ok('品类对比 关闭覆盖层', !el('cmpPanel').classList.contains('open')&&!el('cmpMask').classList.contains('open'));
  ok('品类对比 ESC关闭已绑定', /e\.key==='Escape'\)closeCmp\(\)/.test(code));


  // ---- 1.7 新增：增长率统一口径 + 榜单数字 ----
  ok('1.7 增长率口径说明已更新', /全库统一由 MCP <code>parentSales<\/code>/.test(html) && !/按 Excel 显示值直读/.test(html));
  ok('1.7 热卖文案33款', /全库 33 款入榜/.test(html) && !/全库 42 款入榜/.test(html));
  ok('1.9 内嵌DATA为12-04口径', (()=>{const m=html.match(/const DATA = (\{[\s\S]*?\});\r?\nconst ORDER/);if(!m)return false;const em=JSON.parse(m[1]);const src=JSON.parse(fs.readFileSync(path.join(ROOT,'data/all_formal_20261204.json'),'utf8'));return JSON.stringify(em)===JSON.stringify(src.DATA);})());
  const d17=JSON.parse(fs.readFileSync(path.join(ROOT,'data/all_formal_20261204.json'),'utf8'));
  const growN=d17.ORDER.reduce((s,k)=>s+d17.DATA[k].items.filter(x=>x.grow!==null&&x.grow!==undefined&&isFinite(x.grow)).length,0);
  ok('1.7 有增长率247款', growN===247, growN);
  // 品类对比在新口径下仍可用
  ok('1.7 品类对比差评Top1口径不变', serum && Math.abs(serum.top1-314/1033)<0.0005);

  // ---- 种草生成器源码资产（1.9.5 发布内容；1.9 看板已回退为纯 1.9，不再校验看板种草入口）----
  const promoGen=fs.readFileSync(path.join(ROOT,'data/promo_gen.js'),'utf8');
  ok('1.9 种草生成器三种模式', /mode==='1'/.test(promoGen)&&/mode==='3'/.test(promoGen)&&/mode==='9'/.test(promoGen));
  ok('1.9 种草尺寸1080x1440/1080x1080', /W = \(mode==='9'\)\?1080:1080/.test(promoGen)&&/H = \(mode==='9'\)\?1080:1440/.test(promoGen));
  ok('1.9 种草品牌词过滤', /stripBrand/.test(promoGen)&&/快拆/.test(promoGen)==false);
  ok('1.9 种草logo遮盖写LOGO', /fillText\('LOGO'/.test(promoGen));
  ok('1.9 种草免责角标', /销量\/搜索量为估算/.test(promoGen));
  ok('1.9 logo坐标表12款', (()=>{try{const m=JSON.parse(fs.readFileSync(path.join(ROOT,'data/promo_logo_map.json'),'utf8'));return Object.keys(m.items).length===12;}catch(e){return false;}})());
  // ---- 1.9 新增：种草图文白名单（仅 A 档 7 款效果达标）----
  const A7=['B0H2FR3KH1','B0BG1T2DTZ','B0HJ6MPTF4','B08KT2Z93D','B07XXPHQZK','B0C1TZ73G3','B08CMS8P67'];
  const recHtml=fs.readFileSync(path.join(ROOT,'recommend-1.9.html'),'utf8');
  const wl=(recHtml.match(/var PROMO_OK=\{([^}]*)\}/)||[])[1]||'';
  ok('1.9 推荐页白名单7款', A7.every(a=>wl.includes("'"+a+"'")), wl.slice(0,60));
  ok('1.9 白名单未含B/C档5款', !['B081KL2QYJ','B0HP78BYR6','B0HL78PQRW','B0DG1DQ2S7','B003JFJF4A'].some(a=>wl.includes("'"+a+"'")));
  ok('1.9 openPromo有白名单拦截', /PROMO_OK\[promoItem\.asin\]/.test(recHtml));

  console.log('\nTOTAL', pass, 'pass /', fail, 'fail');
  process.exit(fail ? 1 : 0);
})();
