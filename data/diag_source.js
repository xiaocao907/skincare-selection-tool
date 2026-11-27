const fs=require('fs'),vm=require('vm');
const s=fs.readFileSync('overseas-selection-v15.html','utf8');
const a=s.indexOf('const DATA = '), b=s.indexOf('\nconst ORDER = ',a);
const D=vm.runInContext('('+s.slice(a,b).replace(/^const DATA = /,'').replace(/;\s*$/,'')+')',vm.createContext({}));
const cn=/[\u4e00-\u9fa5]/;
for(const k of ['porestrip','bodylotion']){
  console.log('\n=== ['+k+'] 中文标题商品完整字段 ===');
  (D[k].items||[]).filter(x=>cn.test(x.title||'')).forEach(x=>console.log(JSON.stringify(x)));
  console.log('\n--- 品牌样例（含可能的链接字段） ---');
  (D[k].brands||[]).slice(0,3).forEach(x=>console.log(JSON.stringify(x)));
}
console.log('\n=== 全部 item 字段名 ===');
const fields=new Set();
for(const k of Object.keys(D)) (D[k].items||[]).forEach(x=>Object.keys(x).forEach(f=>fields.add(f)));
console.log([...fields].join(', '));
