// 生成 2.0 加密 blob：nonce(12) + tag(16) + ciphertext，base64
// 逻辑与 make_blob_1.4.3.js 完全一致，仅输入改为 12-10 ready 数据、输出 _blob_2.0.b64
const fs = require('fs');
const crypto = require('crypto');

const KEY = Buffer.from('d46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e', 'hex');
const data = JSON.parse(fs.readFileSync('E:/QY/data/all_formal_20261210.json', 'utf8'));
// 必须与页面 loadDataAndRender() 的 payload 结构一致：DATA/ORDER/LABEL 三层齐全
const payload = Buffer.from(JSON.stringify({ DATA: data.DATA, ORDER: data.ORDER, LABEL: data.LABEL }), 'utf8');

const nonce = crypto.randomBytes(12);
const cipher = crypto.createCipheriv('aes-256-gcm', KEY, nonce, { authTagLength: 16 });
const enc = Buffer.concat([cipher.update(payload, 'utf8'), cipher.final()]);
const tag = cipher.getAuthTag();
const blob = Buffer.concat([nonce, tag, enc]);
fs.writeFileSync('E:/QY/data/_blob_2.0.b64', blob.toString('base64'), 'utf8');

// roundtrip 校验
const d = crypto.createDecipheriv('aes-256-gcm', KEY, blob.slice(0, 12), { authTagLength: 16 });
d.setAuthTag(blob.slice(12, 28));
const plain = Buffer.concat([d.update(blob.slice(28)), d.final()]).toString('utf8');
const restored = JSON.parse(plain);
const ok = JSON.stringify(restored.DATA) === JSON.stringify(data.DATA)
  && JSON.stringify(restored.ORDER) === JSON.stringify(data.ORDER)
  && JSON.stringify(restored.LABEL) === JSON.stringify(data.LABEL);
// 顶层数字
let total = 0, asins = new Set();
for (const c of restored.ORDER) {
  for (const r of restored.DATA[c].pain.allNegative) { total++; if (r.asin) asins.add(r.asin); }
}
console.log('blob 写出: E:/QY/data/_blob_2.0.b64');
console.log('roundtrip 三层一致:', ok);
console.log('差评总条数:', total, '| 有样本 ASIN:', asins.size);
process.exit(ok ? 0 : 1);
