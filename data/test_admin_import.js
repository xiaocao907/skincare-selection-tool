/* admin.html 导入流程测试：mock cloud/DOM，用真实 webcrypto 验证加密 roundtrip 与写入 */
const fs = require('fs');
const vm = require('vm');
const { webcrypto } = require('crypto');

let pass = 0, fail = 0;
function ok(name, v, extra) { if (v) { pass++; console.log('OK  ', name); } else { fail++; console.log('FAIL', name, extra === undefined ? '' : extra); } }

const html = fs.readFileSync('publish/admin.html', 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

// ---- mock DOM ----
const els = {};
function mkEl(id) {
  return els[id] || (els[id] = {
    id, innerHTML: '', textContent: '', value: '', disabled: false, style: {},
    files: [], className: '', checked: false, dataset: {}, _cks: [],
    querySelectorAll(sel) {
      if (sel === '.rowck') return this._cks;
      if (sel === '.rowck:checked') return this._cks.filter(c => c.checked);
      return [];
    },
    addEventListener() {}, onclick: null, onchange: null
  });
}
mkEl('fMain').files = [{}];
mkEl('fKw').files = [{}];
mkEl('impMode').value = 'new';
mkEl('impCatKey').value = 'bodyoil';
mkEl('impCatLabel').value = '身体油';
const mockDoc = {
  getElementById: mkEl,
  createElement: () => ({ set src(v) {}, onload: null, onerror: null }),
  head: { appendChild() {} }
};

// ---- mock cloud ----
const KEY = 'd46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e';
let savedBlob = null, savedVersion = null;
let datasetPayload = { blob: '', version: 0 };
const mockCloud = {
  auth: { getSession: async () => ({ data: null }) },
  database: {
    from: () => ({
      select: () => ({
        eq: (k, v) => ({
          single: async () => {
            if (v === 'secret') return { data: { payload: { k: KEY } }, error: null };
            if (v === 'dataset') return { data: { payload: datasetPayload }, error: null };
            return { data: null, error: null };
          }
        })
      }),
      order: () => ({ ascending: () => Promise.resolve({ data: [], error: null }) })
    }),
    rpc: async (name, args) => {
      if (name === 'admin_save_dataset') { savedBlob = args.p_blob; savedVersion = args.p_version; datasetPayload = { blob: args.p_blob, version: args.p_version }; return { data: { ok: true }, error: null }; }
      if (name === 'admin_users_pwd_status') return { data: {}, error: null };
      if (name === 'is_admin') return { data: true, error: null };
      return { data: null, error: null };
    }
  }
};

// ---- libraries ----
const xlsxSrc = fs.readFileSync('data/xlsx.full.min.js', 'utf8');
const coreSrc = fs.readFileSync('data/import_core.js', 'utf8');
const blobB64 = fs.readFileSync('data/_blob.b64', 'utf8').trim();
const fakeIndexHtml = "<script>const __CIPHER__ = '" + blobB64 + "';</script>";

const ctx = {
  console, TextDecoder, TextEncoder, Buffer, Uint8Array, atob, btoa,
  crypto: webcrypto, setTimeout, clearTimeout,
  document: mockDoc, window: null,
  fetch: async () => ({ text: async () => fakeIndexHtml }),
  FileReader: function () {}, setInterval: () => 0, clearInterval: () => {},
  WorkBuddyCloud: { createWorkBuddyCloud: () => mockCloud }
};
ctx.window = ctx; ctx.globalThis = ctx;
vm.createContext(ctx);
const libCtx = { module: { exports: {} }, exports: {}, console, Buffer, TextDecoder, setTimeout, clearTimeout };
libCtx.window = ctx; libCtx.globalThis = libCtx; libCtx.self = libCtx;
vm.createContext(libCtx);
vm.runInContext(xlsxSrc, libCtx);
ctx.XLSX = (libCtx.module.exports && typeof libCtx.module.exports.read === 'function') ? libCtx.module.exports : libCtx.XLSX;
vm.runInContext(coreSrc, ctx);
ok('ImportCore/XLSX 就绪', !!ctx.ImportCore && !!ctx.XLSX);

let scriptRun = script.replace(/init\(\)\.catch\([^;]*\);?/, '');
scriptRun = scriptRun.replace('let cloud=null,pending=null', 'let cloud=globalThis.__mockCloud,pending=null');
ctx.__mockCloud = mockCloud;
vm.runInContext(scriptRun, ctx);
const ev = (e) => vm.runInContext(e, ctx);
ok('admin 脚本执行无异常', typeof ev('saveImport') === 'function');
async function runSave(){
  const p=ev('saveImport()');
  await new Promise(r=>setTimeout(r,0));
  ev('closeConfirm(true)');
  await p;
}

(async () => {
  // 1) 首次加载：云端空 -> fetch 回退内嵌
  await ev('loadCurrentDataset()');
  ok('首次加载合并现有品类', ev('CORDERS&&CORDERS.length') === 8, ev('CORDERS&&CORDERS.length'));
  ok('现有商品数=160', ev('CORDERS.reduce((s,k)=>s+CURDATA[k].items.length,0)') === 160);

  // 2) 构造候选 + 预览勾选
  const cands = [
    { asin: 'B0TEST0001', brand: 'TestBrand', title: 'Test Body Oil 100ml', sales: 5000, price: 12.5, seller: 'Amazon', trend: { tag: '起量', pts: [1, 2, 3, 4, 5, 6] } },
    { asin: 'B0TEST0002', brand: 'TestBrand', title: 'Test Body Oil 200ml', sales: 3000, price: 15, seller: 'SellerX', trend: { tag: '稳定', pts: [3, 3, 3, 3, 3, 3] } }
  ];
  const kwGrid = [['关键词', '月搜索量', '相关度', '需供比', '商品数', 'PPC价格', 'AC推荐词', '前十ASIN', '关键词翻译'], ['body oil', 100000, 100, 30, 5000, 1.2, 'Y', 'B0TEST0001,B0TEST0002', '身体油']];
  ctx.__cands = cands; ctx.__kwGrid = kwGrid;
  ctx.__stats = {candidateCount:2,validCount:2,wordCount:1,imgHit:0,histHit:2,missing:{sales:0,grow:2,days:2,price:0,stars:2,reviews:2,img:2},missingColumns:[]};
  ev('IMP={candidates:__cands,kwGrid:__kwGrid,kwSrc:"身体油",mode:"new",catKey:"bodyoil",catLabel:"身体油",histMap:{},stats:__stats}');
  ev('renderPreview(__cands)');
  ok('导入预览摘要显示字段缺失', /解析摘要/.test(mkEl('impSummary').innerHTML) && /字段缺失/.test(mkEl('impSummary').innerHTML));
  ok('摘要明确确认前不写入', /确认前不会写入云端/.test(mkEl('impSummary').innerHTML));
  mkEl('impPreview')._cks = cands.map((x, i) => ({ checked: true, dataset: { i: String(i) } }));

  // 3) 新增品类写入
  await runSave();
  ok('写入云端调用成功', !!savedBlob && savedVersion > 0);
  ok('写入前二次确认按钮文案', /确认写入/.test(mkEl('confirmOk').textContent));
  ok('新增后品类数=9', ev('CORDERS.length') === 9, ev('CORDERS.length'));
  ok('新品类数据正确', ev('CURDATA.bodyoil&&CURDATA.bodyoil.items.length') === 2);

  // 4) 解密 savedBlob 验证 roundtrip
  const kb = new Uint8Array(KEY.match(/../g).map(x => parseInt(x, 16)));
  const ck = await webcrypto.subtle.importKey('raw', kb, { name: 'AES-GCM' }, false, ['decrypt']);
  function b64ToBytes(b64) { const bin = atob(b64); const o = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) o[i] = bin.charCodeAt(i); return o; }
  const blob = b64ToBytes(savedBlob);
  const iv = blob.slice(0, 12), tag = blob.slice(12, 28), enc = blob.slice(28);
  const combined = new Uint8Array(enc.length + tag.length); combined.set(enc, 0); combined.set(tag, enc.length);
  const plain = await webcrypto.subtle.decrypt({ name: 'AES-GCM', iv, tagLength: 128 }, ck, combined);
  const payload = JSON.parse(new TextDecoder().decode(plain));
  ok('blob解密 ORDER=9', payload.ORDER.length === 9, payload.ORDER.length);
  ok('blob解密含新品类', payload.DATA.bodyoil && payload.DATA.bodyoil.label === '身体油');
  ok('blob解密保留原品类', payload.DATA.depilatory && payload.DATA.depilatory.items.length === 15);

  // 5) 更新现有品类
  datasetPayload = { blob: savedBlob, version: savedVersion };
  ev('CURDATA=null;CORDERS=null;CLABEL=null');
  await ev('loadCurrentDataset()');
  ok('二次加载从云端读(9品类)', ev('CORDERS.length') === 9, ev('CORDERS.length'));
  mkEl('impMode').value = 'update';
  ev('updateModeUI()');
  ev('IMP={candidates:[__cands[0]],kwGrid:__kwGrid,kwSrc:"身体油",mode:"update",catKey:"bodyoil",catLabel:"身体油",histMap:{}}');
  mkEl('impPreview')._cks = [{ checked: true, dataset: { i: '0' } }];
  savedBlob = null;
  await runSave();
  ok('更新写入成功', !!savedBlob);
  ok('更新后仍9品类', ev('CORDERS.length') === 9, ev('CORDERS.length'));
  ok('更新后bodyoil=1款', ev('CURDATA.bodyoil.items.length') === 1);

  console.log('\nTOTAL', pass, 'pass /', fail, 'fail');
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error('TEST ERROR', e); process.exit(1); });
