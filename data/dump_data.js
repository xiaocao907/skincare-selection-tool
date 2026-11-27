const fs=require('fs'),vm=require('vm');
const p=process.argv[2];
const s=fs.readFileSync(p,'utf8');
const a=s.indexOf('const DATA = '), b=s.indexOf('\nconst ORDER = ',a);
const code=s.slice(a,b).replace(/^const DATA = /,'').replace(/;\s*$/,'');
const D=vm.runInContext('('+code+')',vm.createContext({}));
process.stdout.write(JSON.stringify(D));
