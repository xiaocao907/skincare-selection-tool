const fs=require('fs'),vm=require('vm');
const s=fs.readFileSync('overseas-selection-v15.html','utf8');
// 列顶层常量
const re=/^const ([A-Za-z0-9_]+)\s*=/gm; let m;
console.log('=== 顶层 const ===');
while((m=re.exec(s))) console.log(s.slice(0,m.index).split('\n').length, m[1], 'at', m.index);
// 关键词相关全局
for(const name of ['KEYWORDS','KW','keywords','kwData']){
  const idx=s.indexOf('const '+name);
  if(idx>=0) console.log('\nfound',name,'at',idx, s.slice(idx,idx+300));
}
// 搜 '次/月' 上下文
const k=s.indexOf('次/月');
console.log('\n=== 次/月 context ===');
console.log(s.slice(k-500,k+300));
