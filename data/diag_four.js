const fs=require('fs'),vm=require('vm');
const s=fs.readFileSync('overseas-selection-v16.html','utf8');
const a=s.indexOf('const DATA = '), b=s.indexOf('\nconst ORDER = ',a);
const D=vm.runInContext('('+s.slice(a,b).replace(/^const DATA = /,'').replace(/;\s*$/,'')+')',vm.createContext({}));
const cn=/[\u4e00-\u9fa5]/;
console.log('=== 品类 keys ===', Object.keys(D).join(', '));
for(const k of Object.keys(D)){
  const o=D[k];
  // 品牌结构
  const b=o.brands||o.brand||{};
  const bk=Object.keys(b);
  const sampleB=bk[0];
  // 标题中文
  const cnTitles=(o.items||[]).filter(x=>cn.test(x.title||''));
  // 关键词
  const kw=o.kw||o.keywords||[];
  console.log('\n['+k+']');
  console.log('  brands:', bk.length, 'keys sample:', bk.slice(0,5).join(' | '));
  console.log('  brand[0] value:', JSON.stringify(sampleB!==undefined?b[sampleB]:null).slice(0,300));
  console.log('  items:', (o.items||[]).length, '中文标题数:', cnTitles.length);
  if(cnTitles.length) console.log('    例:', cnTitles.slice(0,3).map(x=>x.asin+' '+String(x.title).slice(0,90)).join('\n        '));
  console.log('  kw:', kw.length, 'sample:', JSON.stringify(kw[0]||null).slice(0,200));
}
