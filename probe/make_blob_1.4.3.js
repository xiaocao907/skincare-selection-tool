// 生成 1.4.3 加密 blob：nonce(12) + tag(16) + ciphertext，base64
const fs = require('fs');
const crypto = require('crypto');

const KEY = Buffer.from('d46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e', 'hex');
const data = JSON.parse(fs.readFileSync('E:/QY/data/all_formal_20261203.json', 'utf8'));
// 必须与页面 loadDataAndRender() 的 payload 结构一致：DATA/ORDER/LABEL 三层齐全
const payload = Buffer.from(JSON.stringify({ DATA: data.DATA, ORDER: data.ORDER, LABEL: data.LABEL }), 'utf8');

const nonce = crypto.randomBytes(12);
const cipher = crypto.createCipheriv('aes-256-gcm', KEY, nonce, { authTagLength: 16 });
const enc = Buffer.concat([cipher.update(payload, 'utf8'), cipher.final()]);
const tag = cipher.getAuthTag();

const blob = Buffer.concat([nonce, tag, enc]);
const b64 = blob.toString('base64');
fs.writeFileSync('E:/QY/data/_blob_1.4.3.b64', b64, 'utf8');

// roundtrip 自检
const dec = crypto.createDecipheriv('aes-256-gcm', KEY, blob.slice(0, 12), { authTagLength: 16 });
dec.setAuthTag(blob.slice(12, 28));
const plain = Buffer.concat([dec.update(blob.slice(28)), dec.final()]).toString('utf8');
const restored = JSON.parse(plain);
const shapeOk = !!(restored.DATA && restored.ORDER && restored.LABEL);
const ok = shapeOk && JSON.stringify(restored.DATA) === JSON.stringify(data.DATA)
  && JSON.stringify(restored.ORDER) === JSON.stringify(data.ORDER)
  && JSON.stringify(restored.LABEL) === JSON.stringify(data.LABEL);
console.log('blob 字节:', blob.length, '| base64 字符:', b64.length);
console.log('payload 顶层:', Object.keys(restored).join(', '));
console.log('roundtrip:', ok ? 'PASS' : 'FAIL');
console.log('商品数:', Object.values(restored.DATA).reduce((s, v) => s + v.items.length, 0));
