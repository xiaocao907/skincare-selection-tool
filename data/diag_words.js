const fs=require('fs'),vm=require('vm');
const s=fs.readFileSync('overseas-selection-v15.html','utf8');
const a=s.indexOf('const DATA = '), b=s.indexOf('\nconst ORDER = ',a);
const D=vm.runInContext('('+s.slice(a,b).replace(/^const DATA = /,'').replace(/;\s*$/,'')+')',vm.createContext({}));
for(const k of Object.keys(D)){
  const w=D[k].words||[];
  console.log('\n['+k+'] words='+w.length, 'first=',JSON.stringify(w[0]||null).slice(0,180));
  const sorted=w.every((x,i)=>i===0||w[i-1].search>=x.search);
  console.log('  按search降序?',sorted,'前3搜索量:',w.slice(0,3).map(x=>x.search).join(','),'第20:',w[19]?w[19].search:'N/A','第21:',w[20]?w[20].search:'N/A');
}
