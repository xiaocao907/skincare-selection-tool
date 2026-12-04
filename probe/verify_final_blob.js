// 从最终发布页提取密文并解密核验（含 payload 外层结构校验）
const fs=require('fs'),crypto=require('crypto');
const KEY=Buffer.from('d46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e','hex');
const html=fs.readFileSync('E:/QY/publish/index.html','utf8');
const m=html.match(/const __CIPHER__ = '([^']+)'/);
if(!m){console.log('提取密文: FAIL');process.exit(1);}
const b64=m[1];
const blob=Buffer.from(b64,'base64');
const dec=crypto.createDecipheriv('aes-256-gcm',KEY,blob.slice(0,12),{authTagLength:16});
dec.setAuthTag(blob.slice(12,28));
const plain=Buffer.concat([dec.update(blob.slice(28)),dec.final()]).toString('utf8');
const payload=JSON.parse(plain);
console.log('解密成功: PASS');
console.log('payload 顶层键:',Object.keys(payload).join(', '));
const shapeOk=!!(payload.DATA&&payload.ORDER&&payload.LABEL);
console.log('DATA/ORDER/LABEL 结构完整:',shapeOk?'PASS':'FAIL');
if(!shapeOk)process.exit(1);
const data=payload.DATA;
const n=Object.values(data).reduce((s,v)=>s+v.items.length,0);
console.log('类目数:',Object.keys(data).length,'| 商品数:',n);
console.log('脱毛膏款数:',data.depilatory.items.length,'| 爽肤水款数:',data.toner.items.length);
const local=JSON.parse(fs.readFileSync('E:/QY/data/all_formal_20261203.json','utf8'));
console.log('DATA 与本地正式数据一致:',JSON.stringify(data)===JSON.stringify(local.DATA)?'PASS':'FAIL');
console.log('ORDER 一致:',JSON.stringify(payload.ORDER)===JSON.stringify(local.ORDER)?'PASS':'FAIL');
console.log('LABEL 一致:',JSON.stringify(payload.LABEL)===JSON.stringify(local.LABEL)?'PASS':'FAIL');
