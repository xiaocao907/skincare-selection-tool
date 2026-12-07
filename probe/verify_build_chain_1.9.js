// 1.9 生成链探针：源码 → 注入密文 → 发布页 全链自动校验
// 在临时目录复跑 generate_secure_app_1.9.py，验证产物功能与源码一致、密文可解密且与源码数据同源。
// 当前发布页与源码的差异仅作 WARN（属预期未发布改动），不判 FAIL。
const fs = require('fs'), path = require('path'), os = require('os'), crypto = require('crypto');
const { execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..') + path.sep;
const KEY = Buffer.from('d46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e', 'hex');
const SRC = ROOT + 'overseas-selection-1.9.html';
const GEN = ROOT + 'data/generate_secure_app_1.9.py';
const BLOB = ROOT + 'data/_blob_1.9.b64';
const LIVE = ROOT + 'publish/index.html';

let pass = 0, fail = 0;
const ok = (label, cond, detail) => {
  if (cond) { pass++; console.log('PASS ' + label + (detail ? ' | ' + detail : '')); }
  else { fail++; console.log('FAIL ' + label + (detail ? ' | ' + detail : '')); }
};
const warn = (label, detail) => console.log('WARN ' + label + (detail ? ' | ' + detail : ''));

// 0. 源文件存在
[SRC, GEN, BLOB].forEach(f => ok('源文件存在 ' + path.basename(f), fs.existsSync(f)));
if (![SRC, GEN, BLOB].every(fs.existsSync)) process.exit(1);

const src = fs.readFileSync(SRC, 'utf8');

// 1. 源码明文数据块可解析
const dm = src.match(/const DATA = (\{[\s\S]*?\});\nconst ORDER = (\[[\s\S]*?\]);\nconst LABEL = (\{[\s\S]*?\});/);
ok('源码明文 DATA/ORDER/LABEL 可提取', !!dm);
if (!dm) process.exit(1);
const sData = JSON.parse(dm[1]), sOrder = JSON.parse(dm[2]), sLabel = JSON.parse(dm[3]);

// 2. 功能标记：从源码动态提取全部函数、大写常量 + 关键文案
const marks = [];
const fns = [...new Set([...src.matchAll(/function\s+([\w$]+)\s*\(/g)].map(m => m[1]))];
fns.forEach(f => marks.push(['函数', f, 'function ' + f + '(']));
const consts = [...new Set([...src.matchAll(/const\s+([A-Z][A-Z0-9_]+)\s*=/g)].map(m => m[1]))]
  .filter(c => !['DATA', 'ORDER', 'LABEL'].includes(c));
consts.forEach(c => marks.push(['常量', c, 'const ' + c + '=']));
const texts = ['改良方向 · 差异化卖点线索', '推断建议，不是数据结论', '距数据日', '下单前请核对最新行情', 'impCard', 'improveBox'];
texts.forEach(t => marks.push(['文案', t, t]));

// 3. 临时目录复跑生成脚本
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'buildchain-'));
fs.mkdirSync(path.join(tmp, 'data'));
fs.mkdirSync(path.join(tmp, 'publish'));
fs.copyFileSync(SRC, path.join(tmp, 'overseas-selection-1.9.html'));
fs.copyFileSync(BLOB, path.join(tmp, 'data', '_blob_1.9.b64'));
fs.copyFileSync(GEN, path.join(tmp, 'data', 'generate_secure_app_1.9.py'));
let genOut = '';
try {
  genOut = execFileSync('python', [path.join(tmp, 'data', 'generate_secure_app_1.9.py')], { encoding: 'utf8' });
} catch (e) {
  genOut = (e.stdout || '') + (e.stderr || '');
}
const genKeys = genOut.split('\n').filter(x => /成功|残留|密文|bootstrap/.test(x)).join(' ');
ok('生成脚本执行成功', /生成 publish\/index-1\.9\.html 成功/.test(genOut), genKeys);
const builtPath = path.join(tmp, 'publish', 'index-1.9.html');
ok('产物文件已生成', fs.existsSync(builtPath));
if (!fs.existsSync(builtPath)) { fs.rmSync(tmp, { recursive: true, force: true }); process.exit(1); }
const built = fs.readFileSync(builtPath, 'utf8');

// 4. 产物功能标记完整性
const missing = marks.filter(x => !built.includes(x[2]));
ok('产物完整继承源码功能标记', missing.length === 0,
  '检查 ' + marks.length + ' 项，缺失:' + (missing.slice(0, 8).map(x => x[1]).join(',') || '无'));
ok('产物无明文 DATA 残留', !/const DATA = \{"depilatory"/.test(built));
ok('产物含密文常量', built.includes('const __CIPHER__ = '));
ok('产物含登录门禁 bootstrap', built.includes('bootstrap();'));

// 5. 密文三层 + 与源码数据同源
const cm = built.match(/const __CIPHER__ = '([^']+)'/);
if (cm) {
  const blob = Buffer.from(cm[1], 'base64');
  let payload = null;
  try {
    const dec = crypto.createDecipheriv('aes-256-gcm', KEY, blob.slice(0, 12), { authTagLength: 16 });
    dec.setAuthTag(blob.slice(12, 28));
    payload = JSON.parse(Buffer.concat([dec.update(blob.slice(28)), dec.final()]).toString('utf8'));
    ok('密文可解密且为合法 JSON', true);
  } catch (e) { ok('密文可解密且为合法 JSON', false, e.message); }
  if (payload) {
    ok('payload 三层结构 DATA/ORDER/LABEL 完整', !!(payload.DATA && payload.ORDER && payload.LABEL));
    const norm = v => Array.isArray(v) ? v.map(norm)
      : (v && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map(k => [k, norm(v[k])])) : v);
    ok('密文 DATA 与源码明文同源', JSON.stringify(norm(payload.DATA)) === JSON.stringify(norm(sData)));
    ok('密文 ORDER 与源码明文同源', JSON.stringify(payload.ORDER) === JSON.stringify(sOrder));
    ok('密文 LABEL 与源码明文同源', JSON.stringify(norm(payload.LABEL)) === JSON.stringify(norm(sLabel)));
    const n = Object.values(payload.DATA).reduce((s, v) => s + v.items.length, 0);
    ok('密文商品数 286', n === 286, '实际 ' + n);
  }
} else { ok('产物密文可提取', false); }

// 6. 当前发布页状态（信息项：落后仅 WARN）
const live = fs.readFileSync(LIVE, 'utf8');
const liveKey = marks.filter(x => ['文案', '常量'].includes(x[0]) || ['impCard', 'improveBox'].includes(x[1]));
const liveMissing = liveKey.filter(x => !live.includes(x[2]));
if (liveMissing.length) warn('当前发布页落后于源码（预期未发布改动）', '缺:' + liveMissing.map(x => x[1]).join(','));
else ok('当前发布页已包含源码全部关键标记', true);

// 7. 清理临时目录
fs.rmSync(tmp, { recursive: true, force: true });

console.log('TOTAL ' + pass + ' pass, ' + fail + ' fail');
console.log('说明：本探针校验「源码→注入密文→发布页」产物正确性；当前发布页与源码差异仅作 WARN，不判 FAIL。');
process.exit(fail ? 1 : 0);
