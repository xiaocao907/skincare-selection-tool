// 用与 test_1.4.3.js 相同的 DOM stub 跑【密文发布页】真实脚本，
// 模拟云端 SDK：secret 返回密钥、dataset 返回空、session 有效、crypto.subtle 用 node crypto 实现。
// 目的：复现并验证「DATA=payload.DATA 后 render 是否真的产出商品行」。
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const crypto = require('crypto');
const ROOT = 'E:/QY';

const html = fs.readFileSync(path.join(ROOT, 'publish/index.html'), 'utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const KEY_HEX = 'd46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e';

const store = {};
const els = {};
function el(id) {
  if (!els[id]) els[id] = {
    id, innerHTML: '', textContent: '', className: '', value: '', dataset: {},
    onclick: null, onchange: null, oninput: null, style: {}, scrollTop: 0,
    addEventListener() {}, removeEventListener() {}, focus() {}, blur() {}, select() {}, closest() { return null; },
    classList: { _s: new Set(), add(c){this._s.add(c);}, remove(c){this._s.delete(c);}, toggle(c){this._s.has(c)?this._s.delete(c):this._s.add(c);}, contains(c){return this._s.has(c);} },
    querySelectorAll(sel) {
      if (sel === '.blueOpen') return Array.from(this.innerHTML.matchAll(/data-bd="([^"]+)"/g)).map(m => { const o = el('bo_' + m[1]); o.dataset = { bd: m[1] }; return o; }).concat(Array.from(this.innerHTML.matchAll(/data-hd="([^"]+)"/g)).map(m => { const o = el('ho_' + m[1]); o.dataset = { hd: m[1] }; return o; }));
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
          return {
            select() { return {
              eq(field, val) { return {
                async single() {
                  if (val === 'secret') return { data: { payload: { k: KEY_HEX } }, error: null };
                  if (val === 'dataset') return { data: { payload: { blob: '', version: 0, updated_at: '' } }, error: null };
                  return { data: null, error: null };
                }
              }; }
            }; }
          };
        },
        rpc() { return Promise.resolve({ data: { ok: true }, error: null }); }
      },
      auth: {
        getSession() { return Promise.resolve({ data: { user: { phone: '13800000000' } }, error: null }); },
        sendOtp() { return Promise.resolve({ data: {}, error: null }); }
      }
    };
  }
};

const subtleMock = {
  importKey: async (fmt, keyData, alg, extractable, usages) => ({ __key: Buffer.from(keyData) }),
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
  setInterval: () => 0,
  clearInterval: () => {},
  localStorage: {
    getItem: k => (k in store ? store[k] : null),
    setItem: (k, v) => { store[k] = String(v); },
    removeItem: k => { delete store[k]; }
  },
  document: {
    addEventListener() {}, removeEventListener() {},
    getElementById: el,
    querySelector(sel) { return el('qs_' + sel); },
    querySelectorAll(sel) {
      if (sel === '.tab') return Array.from(el('tabs').innerHTML.matchAll(/data-c="([^"]+)"/g)).map(m => { const o = el('tab_' + m[1]); o.dataset = { c: m[1] }; return o; });
      if (sel === '#mainTable th') return Array.from(el('headRow').innerHTML.matchAll(/<th[^>]*data-k="([^"]+)"/g)).map(m => { const o = el('th_' + m[1]); o.dataset = { k: m[1] }; return o; });
      if (sel === '.grouprow') return Array.from(el('tbody').innerHTML.matchAll(/class="grouprow" data-toggle="([^"]+)"/g)).map(m => { const o = el('grp_' + m[1]); o.dataset = { toggle: m[1] }; return o; });
      if (sel === '.grid2') return [el('grid2_0'), el('grid2_1')];
      if (sel === '.blueOpen') return el('blueInlineCards').querySelectorAll('.blueOpen').concat(el('hotInlineCards').querySelectorAll('.blueOpen'));
      if (sel === '.foldhead') return [];
      if (sel === '.speetable input' || sel === '.speetable select') return [];
      return [];
    },
    createElement(tag) { return { tag, href: '', download: '', click() {}, style: {}, setAttribute(){} }; },
    head: { appendChild() {} }
  },
  window: { scrollTo: () => {}, __datasetInfo: null, WorkBuddyCloud: cloudMock },
  WorkBuddyCloud: cloudMock,
  crypto: { subtle: subtleMock },
  atob: s => Buffer.from(s, 'base64').toString('binary'),
  TextDecoder,
  Blob: BlobStub,
  URL: { createObjectURL: b => 'blob:test', searchParams: new URLSearchParams() },
  URLSearchParams,
  location: { search: '' },
  confirm: () => true,
  FileReader: function () { this.readAsText = () => {}; },
  Number, String, JSON, Math, Object, Array, isFinite, Date, parseInt, parseFloat, encodeURIComponent, decodeURIComponent
};
ctx.globalThis = ctx;

(async () => {
  try {
    vm.createContext(ctx);
    vm.runInContext(code, ctx, { timeout: 30000 });
    // 等待所有 async bootstrap 链完成
    for (let i = 0; i < 20; i++) await new Promise(r => setTimeout(r, 5));
    console.log('authMsg:', el('authMsg').textContent || '(空)');
    const rows = (el('tbody').innerHTML.match(/<tr/g) || []).length;
    const groupRows = (el('tbody').innerHTML.match(/class="grouprow"/g) || []).length;
    const tabs = (el('tabs').innerHTML.match(/data-c="/g) || []).length;
    const brands = el('brands').innerHTML.length;
    const keywords = el('keywords').innerHTML.length;
    const pain = el('pain').innerHTML.length;
    // vm 中 let DATA 不挂到 ctx，用渲染产物判断
    console.log('tab 按钮数:', tabs);
    console.log('表格 <tr> 数:', rows, '| 分组行:', groupRows);
    console.log('品牌份额 HTML 长度:', brands);
    console.log('关键词布局 HTML 长度:', keywords);
    console.log('差评痛点 HTML 长度:', pain);
    const candPanel = el('candPanel').innerHTML.length || el('candCount').textContent;
    const quadPts = (el('quadSvg').innerHTML.match(/<circle/g)||[]).length;
    console.log('候选面板计数:', el('candCount').textContent || '(stub未渲染)');
    console.log('四象限散点数:', quadPts);
    const pass = rows > 0 && tabs > 0 && brands > 0 && keywords > 0 && pain > 0
      && !el('authMsg').textContent.includes('初始化失败');
    console.log('渲染验证:', pass ? 'PASS' : 'FAIL');
    process.exit(pass ? 0 : 1);
  } catch (e) {
    console.error('运行时异常:', e.message);
    console.error(e.stack && e.stack.split('\n').slice(0, 5).join('\n'));
    process.exit(1);
  }
})();
