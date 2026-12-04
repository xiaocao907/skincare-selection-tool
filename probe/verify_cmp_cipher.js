// 验证【密文发布页】里新品类对比功能可用：解密后 catCompareRows 出8行、渲染出表格、开关覆盖层。
// 复用 verify_cipher_render.js 的 stub 结构。
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const crypto = require('crypto');
const ROOT = path.join(__dirname, '..');

const html = fs.readFileSync(path.join(ROOT, 'publish/index.html'), 'utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const KEY_HEX = 'd46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e';

const store = {}, els = {};
function el(id) {
  if (!els[id]) els[id] = {
    id, innerHTML: '', textContent: '', className: '', value: '', dataset: {},
    onclick: null, onchange: null, oninput: null, style: {}, scrollTop: 0,
    addEventListener() {}, removeEventListener() {}, focus() {}, blur() {}, select() {}, closest() { return null; },
    classList: { _s: new Set(), add(c){this._s.add(c);}, remove(c){this._s.delete(c);}, toggle(c){this._s.has(c)?this._s.delete(c):this._s.add(c);}, contains(c){return this._s.has(c);} },
    querySelectorAll(sel) {
      if (sel === '.blueOpen') return [];
      return [];
    },
    offsetTop: 0, getBoundingClientRect(){ return {top:0,height:0}; }
  };
  return els[id];
}
class BlobStub { constructor(parts) { this.parts = parts; } }
const cloudMock = {
  createWorkBuddyCloud() {
    return {
      database: {
        from(table) {
          return { select() { return {
            eq(field, val) { return {
              async single() {
                if (val === 'secret') return { data: { payload: { k: KEY_HEX } }, error: null };
                if (val === 'dataset') return { data: { payload: { blob: '', version: 0, updated_at: '' } }, error: null };
                return { data: null, error: null };
              }
            }; }
          }; } };
        },
        rpc() { return Promise.resolve({ data: { ok: true }, error: null }); }
      },
      auth: { getSession() { return Promise.resolve({ data: { user: { phone: '13800000000' } }, error: null }); }, sendOtp() { return Promise.resolve({ data: {}, error: null }); } }
    };
  }
};
const subtleMock = {
  importKey: async (f, k) => ({ __key: Buffer.from(k) }),
  decrypt: async (params, key, data) => {
    const b = Buffer.from(data);
    const d = crypto.createDecipheriv('aes-256-gcm', key.__key, Buffer.from(params.iv), { authTagLength: 16 });
    const tagLen = (params.tagLength || 128) / 8;
    d.setAuthTag(b.slice(b.length - tagLen));
    return Buffer.concat([d.update(b.slice(0, b.length - tagLen)), d.final()]).buffer;
  }
};
const ctx = {
  console,
  setTimeout: (fn) => { if (typeof fn === 'function') fn(); return 0; },
  setInterval: () => 0, clearInterval: () => {},
  localStorage: { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } },
  document: {
    addEventListener() {}, removeEventListener() {},
    getElementById: el,
    querySelector(sel) { return el('qs_' + sel); },
    querySelectorAll(sel) {
      if (sel === '.tab') return Array.from(el('tabs').innerHTML.matchAll(/data-c="([^"]+)"/g)).map(m => { const o = el('tab_' + m[1]); o.dataset = { c: m[1] }; return o; });
      if (sel === '#mainTable th') return Array.from(el('headRow').innerHTML.matchAll(/<th[^>]*data-k="([^"]+)"/g)).map(m => { const o = el('th_' + m[1]); o.dataset = { k: m[1] }; return o; });
      if (sel === '#cmpTable th') return Array.from(el('cmpTable').innerHTML.matchAll(/<th[^>]*data-k="([^"]+)"/g)).map(m => { const o = el('cmpth_' + m[1]); o.dataset = { k: m[1] }; return o; });
      if (sel === '.grouprow') return Array.from(el('tbody').innerHTML.matchAll(/class="grouprow" data-toggle="([^"]+)"/g)).map(m => { const o = el('grp_' + m[1]); o.dataset = { toggle: m[1] }; return o; });
      if (sel === '.grid2') return [el('grid2_0'), el('grid2_1')];
      if (sel === '.blueOpen') return [];
      if (sel === '.foldhead') return [];
      return [];
    },
    createElement(tag) { return { tag, href: '', download: '', click() {}, style: {}, setAttribute(){} }; },
    head: { appendChild() {} }
  },
  window: { scrollTo: () => {}, __datasetInfo: null, WorkBuddyCloud: cloudMock },
  WorkBuddyCloud: cloudMock,
  crypto: { subtle: subtleMock },
  atob: s => Buffer.from(s, 'base64').toString('binary'),
  TextDecoder, Blob: BlobStub,
  URL: { createObjectURL: b => 'blob:test', searchParams: new URLSearchParams() },
  URLSearchParams, location: { search: '' }, confirm: () => true,
  FileReader: function () { this.readAsText = () => {}; },
  Number, String, JSON, Math, Object, Array, isFinite, Date, parseInt, parseFloat, encodeURIComponent, decodeURIComponent
};
ctx.globalThis = ctx;

(async () => {
  try {
    vm.createContext(ctx);
    vm.runInContext(code, ctx, { timeout: 30000 });
    for (let i = 0; i < 20; i++) await new Promise(r => setTimeout(r, 5));
    const run = expr => vm.runInContext(expr, ctx);
    let pass = true;
    function ck(name, cond, detail){ console.log((cond?'PASS ':'FAIL ')+name+(detail!==undefined?' | '+detail:'')); if(!cond)pass=false; }
    // 入口按钮存在且绑定
    ck('密文页 品类对比按钮存在', /id="cmpOpen"/.test(el('tabs').innerHTML));
    ck('密文页 cmpOpen已绑定点击', typeof el('cmpOpen').onclick==='function');
    // 解密后计算：8行、商品数286
    const rows = run('catCompareRows()');
    ck('密文页 对比数据8行', Array.isArray(rows)&&rows.length===8, rows&&rows.length);
    ck('密文页 商品数合计286', rows.reduce((s,r)=>s+r.n,0)===286, rows.reduce((s,r)=>s+r.n,0));
    // 打开覆盖层 → 表格有8列头 + 8行数据
    run('openCmp()');
    const tbl = el('cmpTable').innerHTML;
    const tbody = (tbl.match(/<tbody>([\s\S]*?)<\/tbody>/)||[])[1]||'';
    ck('密文页 表头8列', (tbl.match(/<th /g)||[]).length===8, (tbl.match(/<th /g)||[]).length);
    ck('密文页 表体8行', (tbody.match(/<tr>/g)||[]).length===8, (tbody.match(/<tr>/g)||[]).length);
    ck('密文页 覆盖层打开', el('cmpPanel').classList.contains('open'));
    run('closeCmp()');
    ck('密文页 覆盖层关闭', !el('cmpPanel').classList.contains('open'));
    console.log('品类对比密文页验证:', pass?'PASS':'FAIL');
    process.exit(pass?0:1);
  } catch (e) {
    console.error('运行时异常:', e.message);
    console.error(e.stack && e.stack.split('\n').slice(0, 5).join('\n'));
    process.exit(1);
  }
})();
