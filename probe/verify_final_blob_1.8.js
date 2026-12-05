// 1.8 发布页密文三层结构 + roundtrip 校验（用 12-04 正式数据，数值语义比较）
const fs = require('fs'), crypto = require('crypto');
const KEY = Buffer.from('d46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e','hex');
const ROOT = 'E:/QY/';
const html = fs.readFileSync(ROOT+'publish/index.html','utf8');
const m = html.match(/const __CIPHER__ = '([^']+)'/);
if(!m){console.log('提取密文: FAIL');process.exit(1);}
const blob = Buffer.from(m[1],'base64');
const dec = crypto.createDecipheriv('aes-256-gcm',KEY,blob.slice(0,12),{authTagLength:16});
dec.setAuthTag(blob.slice(12,28));
const plain = Buffer.concat([dec.update(blob.slice(28)),dec.final()]).toString('utf8');
const payload = JSON.parse(plain);
console.log('解密成功: PASS');
console.log('payload 顶层键:',Object.keys(payload).join(', '));
const shapeOk = !!(payload.DATA && payload.ORDER && payload.LABEL);
console.log('DATA/ORDER/LABEL 三层结构完整:',shapeOk?'PASS':'FAIL');
if(!shapeOk) process.exit(1);
const data = payload.DATA;
const n = Object.values(data).reduce((s,v)=>s+v.items.length,0);
console.log('类目数:',Object.keys(data).length,'| 商品数:',n);
// 语义等价：键顺序无关、整数与浮点数值等价（49744 === 49744.0）
function norm(v){
  if(Array.isArray(v)) return v.map(norm);
  if(v && typeof v==='object'){const o={};Object.keys(v).sort().forEach(k=>o[k]=norm(v[k]));return o;}
  return v;
}
const a = JSON.stringify(norm(payload.DATA));
const local = JSON.parse(fs.readFileSync(ROOT+'data/all_formal_20261204.json','utf8'));
const b = JSON.stringify(norm(local.DATA));
console.log('DATA 与 12-04 正式数据语义一致:',a===b?'PASS':'FAIL');
console.log('ORDER 一致:',JSON.stringify(payload.ORDER)===JSON.stringify(local.ORDER)?'PASS':'FAIL');
console.log('LABEL 一致:',JSON.stringify(payload.LABEL)===JSON.stringify(local.LABEL)?'PASS':'FAIL');
console.log('内嵌 DATA 残留明文:',/const DATA = \{"depilatory"/.test(html)?'FAIL(有残留)':'PASS(无残留)');
process.exit(a===b?0:1);
