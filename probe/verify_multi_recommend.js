// 推荐页多品对比模式运行时验证：真跑 recommend-1.6.html 的三段脚本。
// 校验：只纳入榜品、未入榜跳过并说明、deck 页数与页型、下载按钮可用。
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const ROOT = 'E:/QY';
const html = fs.readFileSync(path.join(ROOT, 'recommend-1.6.html'), 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
if (scripts.length !== 3) { console.log('FAIL 推荐页 script 块数异常:', scripts.length); process.exit(1); }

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
// B0B7VSL515 为两榜均未入榜样本；前两款为真实入榜
const ASINS = 'B0H2FR3KH1,B0HP78BYR6,B0B7VSL515';
const sandbox = {
  window: { RECOMMEND_PAYLOAD: null, addEventListener(){} },
  document: { getElementById: el, querySelector: el, querySelectorAll(){ return []; }, createElement(){ return el('_tmp'); } },
  console: { log(){}, error(){}, warn(){} },
  URLSearchParams, Date, Number, String, JSON, Math, Object, Array, isFinite,
  PptxGenJS: function(){}, confirm(){ return true; }, fitStage(){},
  location: { protocol: 'file:', search: '?asins=' + ASINS }
};
sandbox.window.document = sandbox.document;
sandbox.window.location = sandbox.location;
vm.createContext(sandbox);
vm.runInContext(scripts[0], sandbox); // payload
vm.runInContext(scripts[2], sandbox); // 业务逻辑（含初始化自动 generateMulti）

const deck = vm.runInContext('window.__deck', sandbox);
let fail = 0;
function ok(name, cond) { if (cond) console.log('PASS', name); else { fail++; console.log('FAIL', name); } }

ok('多品 deck 已生成', !!deck);
if (deck) {
  ok('只纳入榜品（2 款）', deck.items.length === 2);
  ok('未入榜被跳过（1 款）', deck.skipped.length === 1 && deck.skipped[0].asin === 'B0B7VSL515');
  const types = deck.pages.map(p => p.type).join(',');
  ok('页序 cover,method,compare,×2 product,conclusion', types === 'cover,method,compare,product,product,conclusion');
  ok('对比总表含月销与契合度列', /月销/.test(deck.pages[2].blocks.map(b => b.text || '').join('')) && /契合度/.test(deck.pages[2].blocks.map(b => b.text || '').join('')));
  ok('状态栏说明跳过未入榜', /未入榜已跳过/.test(el('status').textContent));
  ok('跳过提示不混入材料（deck.items 无该 ASIN）', !deck.items.some(it => it.item.asin === 'B0B7VSL515'));
  ok('下载按钮可用', el('download').disabled === false);
  ok('deck 标记 multi', deck.multi === true);
}
console.log('\nMULTI_RENDER', fail ? ('FAIL ' + fail) : 'PASS');
process.exit(fail ? 1 : 0);
