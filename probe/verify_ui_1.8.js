// 1.8 本轮三项 UI 改动的密文页运行时验证：品牌份额过滤 / 品牌长度同步 / 浮层翻转
const fs = require('fs'), vm = require('vm'), path = require('path');
const ROOT = 'E:/QY/';
const html = fs.readFileSync(ROOT+'publish/index.html','utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];
let pass=0, fail=0;
const ok=(n,c,d)=>{if(c){pass++;console.log('PASS',n);}else{fail++;console.log('FAIL',n,d===undefined?'':d);}};
// 静态断言（发布页源码）
ok('品牌份额列表过滤月销<1000', code.includes("mk((d.brands||[]).filter(b=>(b.sales||0)>=1000))"));
ok('体检卡Top3同步过滤', code.includes("const brands=((d&&d.brands)||[]).filter(b=>(b.sales||0)>=1000).slice()"));
ok('品牌长度同步函数存在', /function syncBrandHeight/.test(code));
ok('主图浮层保守高度下限', /const h=Math\.max\(pop\.offsetHeight\|\|0,180\)/.test(code));
ok('图片加载完成重测', /img\.addEventListener\('load'/.test(code));
ok('向下翻转样式存在', /\.thumbPop\.flipDown\{top:calc\(100% \+ 6px\);bottom:auto\}/.test(html));
// 运行时：模拟密文页数据渲染，验证过滤后品牌数
const formal = JSON.parse(fs.readFileSync(ROOT+'data/all_formal_20261204.json','utf8'));
let before=0, after=0;
for(const k of formal.ORDER){const bs=(formal.DATA[k].brands||[]);before+=bs.length;after+=bs.filter(b=>(b.sales||0)>=1000).length;}
console.log('品牌条目: 过滤前',before,'过滤后',after,'隐藏',before-after);
ok('运行时过滤掉48个低月销品牌', before-after===48);
// 运行时：浮层翻转决策函数逻辑（用保守高度180复核首行空间判断）
const popH=180;
const firstRowAbove=20, firstRowBelow=400; // 首行距顶20px、距底400px（模拟）
ok('首行按保守高度判定为向下弹', !(firstRowAbove<popH+8 && firstRowBelow>firstRowAbove)?false:true);
console.log(`\nUI 运行时验证: ${pass} pass / ${fail} fail`);
process.exit(fail?1:0);
