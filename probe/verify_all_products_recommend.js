// 运行时验证：推荐页放开全部商品生成会议材料（单品 + 多品 + 数据字段 + 口吻）
// 真跑 recommend-1.9.html 的 payload 块与业务脚本块，不依赖浏览器。
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(ROOT, 'recommend-1.9.html'), 'utf8');
const blocks = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);

const payloadBlock = blocks.find(b => b.includes('window.RECOMMEND_PAYLOAD'));
const bizBlock = blocks.find(b => b.includes('function lookup') && b.includes('function generate'));
if (!payloadBlock || !bizBlock) { console.log('FAIL 找不到 payload/业务脚本块'); process.exit(1); }

let pass = 0, fail = 0;
function ok(name, cond, detail) {
  if (cond) { pass++; console.log('PASS', name); }
  else { fail++; console.log('FAIL', name, detail === undefined ? '' : detail); }
}

function makeSandbox(search) {
  const els = {};
  function el(id) {
    if (!els[id]) els[id] = {
      id, innerHTML: '', textContent: '', className: '', value: '', dataset: {}, style: {}, disabled: false,
      classList: { _s: new Set(), add(c){this._s.add(c);}, remove(c){this._s.delete(c);}, toggle(c){return this._s.has(c)?this._s.delete(c):this._s.add(c);}, contains(c){return this._s.has(c);} },
      querySelectorAll(){ return []; }, insertAdjacentHTML(pos, s){ this.innerHTML = s + this.innerHTML; },
      addEventListener(){}, getBoundingClientRect(){ return { top: 0, height: 0 }; }
    };
    return els[id];
  }
  const sb = {
    window: { addEventListener(){} },
    document: { getElementById: el, querySelector: el, querySelectorAll(){ return []; }, createElement(){ return el('_tmp'); } },
    console: { log(){}, error(){}, warn(){} },
    URLSearchParams, Date, Number, String, JSON, Math, Object, Array, isFinite,
    PptxGenJS: function(){}, confirm(){ return true; },
    alert(){}, setTimeout(){}, fitStage(){},
    location: { protocol: 'file:', search: search || '' }
  };
  sb.window.document = sb.document;
  sb.window.location = sb.location;
  vm.createContext(sb);
  vm.runInContext(payloadBlock, sb);
  vm.runInContext(bizBlock, sb);
  return { sb, els };
}

const P = (() => { const { sb } = makeSandbox(''); return sb.P; })();
const blueAsin = P.blue[0].asin;
const hotAsin = P.hot[0].asin;
const notListed = P.allIndex.find(x => !P.blue.some(b => b.asin === x.asin) && !P.hot.some(h => h.asin === x.asin));
// 用一个确定不在 allIndex 的 ASIN（B0B7VSL515 实际在数据集内，是合法非入榜品）
const outside = 'B0ZZZZZZZZ';

console.log('--- lookup 四类场景 ---');
{
  const { sb } = makeSandbox('');
  const blue = vm.runInContext('lookup(' + JSON.stringify(blueAsin) + ')', sb);
  const hot = vm.runInContext('lookup(' + JSON.stringify(hotAsin) + ')', sb);
  const all = vm.runInContext('lookup(' + JSON.stringify(notListed.asin) + ')', sb);
  const out = vm.runInContext('lookup(' + JSON.stringify(outside) + ')', sb);
  ok('蓝海品 ok/blue', blue.ok && blue.board === 'blue');
  ok('热卖品 ok/hot', hot.ok && hot.board === 'hot');
  ok('非入榜品 ok/all（本次放开）', all.ok && all.board === 'all', JSON.stringify(all).slice(0, 160));
  ok('数据集外 ASIN 仍拒绝', !out.ok && out.kind === 'outside');
  ok('非入榜品带真实门槛原因', all.reasons && all.reasons.length > 0, all.reasons);
  ok('非入榜品 pain/words 不编造', all.item.pain === null && Array.isArray(all.item.words) && all.item.words.length === 0);
  ok('非入榜品已补齐价格/评分/链接', all.item.price !== undefined && all.item.stars !== undefined && !!all.item.url);
}

console.log('--- 单品生成：入榜 vs 非入榜口吻 ---');
{
  const { sb, els } = makeSandbox('?asin=' + notListed.asin);
  const deck = vm.runInContext('window.__deck', sb);
  ok('非入榜品自动生成 deck', !!deck && deck.board === 'all');
  ok('页数 5 页', deck && deck.pages.length === 5, deck && deck.pages.length);
  const allText = JSON.stringify(deck.pages);
  ok('非入榜材料含不构成推荐', allText.includes('不构成推荐') || allText.includes('仅供数据核对'));
  ok('非入榜材料无 undefined 文本', !/"text":"[^\"]*undefined/.test(allText));
  ok('非入榜材料标题为数据简报', allText.includes('护肤单品数据简报'));
  ok('下载按钮已启用', els.download && els.download.disabled === false);
  ok('状态显示全库单品', (els.status.textContent || '').includes('全库单品'), els.status.textContent);
}
{
  const { sb, els } = makeSandbox('?asin=' + blueAsin);
  const deck = vm.runInContext('window.__deck', sb);
  ok('蓝海品自动生成 deck', !!deck && deck.board === 'blue');
  const allText = JSON.stringify(deck.pages);
  ok('蓝海材料保留推荐口吻', allText.includes('护肤单品推荐') && allText.includes('唯一候选'));
  ok('蓝海材料无 undefined 文本', !/"text":"[^\"]*undefined/.test(allText));
}
{
  const { sb, els } = makeSandbox('?asin=' + hotAsin);
  const deck = vm.runInContext('window.__deck', sb);
  ok('热卖品自动生成 deck', !!deck && deck.board === 'hot');
  ok('热卖材料保留推荐口吻', JSON.stringify(deck.pages).includes('唯一候选'));
}

console.log('--- 数据集外 ASIN：不生成 ---');
{
  const { sb, els } = makeSandbox('?asin=' + outside);
  const deck = vm.runInContext('window.__deck', sb);
  ok('数据集外 ASIN 不生成 deck', !deck);
  ok('数据集外 ASIN 下载按钮禁用', els.download.disabled === true);
  ok('提示不在数据集', (els.deck.innerHTML || '').includes('不在当前数据集中'));
}

console.log('--- 多品对比：全部纳入 ---');
{
  const asins = [blueAsin, hotAsin, notListed.asin].join(',');
  const { sb, els } = makeSandbox('?asins=' + asins);
  const deck = vm.runInContext('window.__deck', sb);
  ok('多品 deck 生成', !!deck && deck.multi === true);
  ok('三款全部纳入（含非入榜）', deck && deck.items.length === 3, deck && deck.items.length);
  ok('无 skipped', deck && deck.skipped.length === 0, deck && deck.skipped.length);
  ok('多品页数 = 封面+方法+对比+逐款+结论', deck && deck.pages.length === 3 + 3 + 1, deck && deck.pages.length);
  ok('多品材料无 undefined 文本', !/"text":"[^\"]*undefined/.test(JSON.stringify(deck.pages)));
  ok('多品材料标注含未入榜', JSON.stringify(deck.pages).includes('含未入榜'));
}

console.log('--- 多品含数据集外 ASIN：跳过并提示 ---');
{
  const asins = [blueAsin, outside].join(',');
  const { sb, els } = makeSandbox('?asins=' + asins);
  const deck = vm.runInContext('window.__deck', sb);
  ok('数据集内 1 款仍生成', !!deck && deck.items.length === 1);
  ok('数据集外 1 款被跳过', deck && deck.skipped.length === 1 && deck.skipped[0].asin === outside);
  ok('跳过说明为不在数据集', (els.deck.innerHTML || '').includes('不在数据集'));
}

console.log('TOTAL ' + pass + ' pass / ' + fail + ' fail');
process.exit(fail ? 1 : 0);
