/* 前端 loadDataAndRender 云优先读取测试 */
const fs = require('fs');
const vm = require('vm');
const { webcrypto } = require('crypto');

let pass = 0, fail = 0;
function ok(n, v, e) { if (v) { pass++; console.log('OK  ', n); } else { fail++; console.log('FAIL', n, e === undefined ? '' : e); } }

const html = fs.readFileSync('publish/index.html', 'utf8');
const start = html.indexOf('const CDN_URL=');
const end = html.indexOf('async function bootstrap()');
let code = html.slice(start, end);
// 保留真实 decryptData/loadDataAndRender，替换 initCloud
code = code.replace(/async function initCloud\(\)\{[\s\S]*?\n\}/, 'async function initCloud(){ cloud=mockCloud; }');
code = code.replace('let cloud=null, session=null', 'let cloud=mockCloud, session=null');
// __CIPHER__ 在文件末尾、不在本 slice；直接在 ctx 注入测试密文

const KEY = 'd46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e';
function b64ToBytes(b64) { const bin = Buffer.from(b64, 'base64').toString('binary'); const o = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) o[i] = bin.charCodeAt(i); return o; }
function bytesToB64(bytes) { return Buffer.from(bytes).toString('base64'); }
async function encryptObj(obj) {
  const kb = new Uint8Array(KEY.match(/../g).map(x => parseInt(x, 16)));
  const ck = await webcrypto.subtle.importKey('raw', kb, { name: 'AES-GCM' }, false, ['encrypt']);
  const iv = webcrypto.getRandomValues(new Uint8Array(12));
  const enc = new Uint8Array(await webcrypto.subtle.encrypt({ name: 'AES-GCM', iv, tagLength: 128 }, ck, new TextEncoder().encode(JSON.stringify(obj))));
  const tag = enc.slice(-16), cipher = enc.slice(0, -16);
  const blob = new Uint8Array(12 + 16 + cipher.length); blob.set(iv, 0); blob.set(tag, 12); blob.set(cipher, 28);
  return bytesToB64(blob);
}

const els = {};
function mkEl(id) { return els[id] || (els[id] = { id, className: '', style: {}, value: '', textContent: '', addEventListener() {} }); }
['authGate', 'appRoot', 'statline'].forEach(id => mkEl(id));
const document = { getElementById: id => els[id] || null, createElement: () => ({ set src(v) {}, onload: null, onerror: null }), head: { appendChild() {} } };

let dsPayload = { blob: '', version: 0 };
const mockCloud = {
  database: {
    from: () => ({ select: () => ({ eq: (k, v) => ({ single: async () => {
      if (v === 'secret') return { data: { payload: { k: KEY } }, error: null };
      if (v === 'dataset') return { data: { payload: dsPayload }, error: null };
      return { data: null, error: null };
    } }) }) })
  }
};

const ctx = {
  document, console, atob: s => Buffer.from(s, 'base64').toString('binary'),
  crypto: webcrypto, TextDecoder, TextEncoder, Uint8Array,
  PUB: {}, mockCloud,
  __CIPHER_B64: '', __CIPHER__: '', DATA: null, ORDER: null, LABEL: null,
  renderStats() {}, bindFoldHeads() {}, render() {}, showGate() {}, bootstrap() {},
  setInterval: () => 0, clearInterval: () => 0
};
ctx.window = ctx; ctx.globalThis = ctx;
vm.createContext(ctx);
vm.runInContext(code, ctx);
const ev = e => vm.runInContext(e, ctx);

(async () => {
  // 内嵌初始数据（8品类）
  const base = { DATA: {}, ORDER: ['catA'], LABEL: { catA: '甲' } };
  base.DATA.catA = { label: '甲', items: [{ asin: 'AAA' }], words: [] };
  ctx.__CIPHER__ = await encryptObj(base);

  // 场景1：云端空 -> 回退内嵌
  dsPayload = { blob: '', version: 0 };
  await ev('loadDataAndRender()');
  ok('云端空回退内嵌', ev('ORDER.length') === 1, ev('ORDER.length'));
  ok('回退时版本=0', ev('window.__datasetInfo.version') === 0);

  // 场景2：云端有9品类密文 -> 用云端
  const cloud = { DATA: {}, ORDER: ['catA', 'catB'], LABEL: { catA: '甲', catB: '乙' } };
  cloud.DATA.catA = base.DATA.catA; cloud.DATA.catB = { label: '乙', items: [{ asin: 'BBB' }], words: [] };
  dsPayload = { blob: await encryptObj(cloud), version: 42 };
  await ev('loadDataAndRender()');
  ok('云端有密文用云端', ev('ORDER.length') === 2, ev('ORDER.length'));
  ok('云端版本写入提示', ev('window.__datasetInfo.version') === 42, ev('window.__datasetInfo.version'));
  ok('usedCloud标记', ev('window.__datasetInfo.usedCloud') === true);

  // 场景3：云端密文损坏 -> 回退内嵌
  dsPayload = { blob: 'invalid!!!', version: 99 };
  await ev('loadDataAndRender()');
  ok('损坏密文回退内嵌', ev('ORDER.length') === 1, ev('ORDER.length'));
  ok('回退后版本=0', ev('window.__datasetInfo.version') === 0);

  console.log('\nTOTAL', pass, 'pass /', fail, 'fail');
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error('TEST ERROR', e); process.exit(1); });
