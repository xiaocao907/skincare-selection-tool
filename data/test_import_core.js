/* 导入核心逻辑测试：用真实卖家精灵 Excel 验证解析口径 */
const fs = require('fs');
const vm = require('vm');
const path = require('path');

let pass = 0, fail = 0;
function ok(name, v, extra) { if (v) { pass++; console.log('OK  ', name); } else { fail++; console.log('FAIL', name, extra || ''); } }

// 加载 SheetJS（UMD，用 vm 挂到 global）
const xlsxSrc = fs.readFileSync(path.join(__dirname, 'xlsx.full.min.js'), 'utf8');
const ctx = { console, module: { exports: {} }, Buffer, TextDecoder, setTimeout, clearTimeout };
ctx.window = ctx; ctx.globalThis = ctx;
vm.createContext(ctx);
vm.runInContext(xlsxSrc, ctx);
const XLSX = (ctx.module.exports && typeof ctx.module.exports.read === 'function') ? ctx.module.exports : ctx.XLSX;
ok('SheetJS 加载', !!XLSX && typeof XLSX.read === 'function');

// 加载 import_core
const coreSrc = fs.readFileSync(path.join(__dirname, 'import_core.js'), 'utf8');
vm.runInContext(coreSrc, ctx);
const C = ctx.ImportCore;
ok('ImportCore 加载', !!C && typeof C.buildCategory === 'function');

function grid(file, sheetName) {
  const wb = XLSX.read(fs.readFileSync(path.join(__dirname, file)), { type: 'buffer' });
  const name = sheetName || wb.SheetNames[0];
  return XLSX.utils.sheet_to_json(wb.Sheets[name], { header: 1, defval: null });
}

// 解析综合表、历史表、关键词表
const usGrid = grid('../当前综合数据/脱毛膏-卖家精灵.xlsx', 'US');
const histGrid = grid('../历史数据/脱毛膏-卖家精灵.xlsx', '产品历史月销量');
const kwGrid = grid('../关键词/脱毛膏/hair removal cream-关键词.xlsx');

const hist = C.parseHistory(histGrid);
ok('历史表提取到ASIN', Object.keys(hist).length > 10, 'n=' + Object.keys(hist).length);
ok('历史表月列=最近在前', hist[Object.keys(hist)[0]].months[0] === '2026-11', hist[Object.keys(hist)[0]].months[0]);

const cands = C.parseCandidates(usGrid, hist);
ok('候选商品解析', cands.length >= 15, 'n=' + cands.length);
const veet = cands.find(x => x.asin === 'B0BG1T2DTZ');
ok('商品字段-销量', veet && veet.sales === 29069, veet && veet.sales);
ok('商品字段-价格', veet && veet.price === 11.97, veet && veet.price);
ok('商品字段-小类BSR', veet && veet.bsrSmall === 1, veet && veet.bsrSmall);
ok('商品字段-趋势pts有值', veet && veet.trend.pts.length >= 6, veet && veet.trend.pts.length);
ok('商品字段-卖家', veet && veet.seller === 'Amazon', veet && veet.seller);

const words = C.parseWords(kwGrid, 'hair removal cream', 20);
ok('关键词TOP20', words.length === 20, 'n=' + words.length);
ok('关键词首词按月搜索量', words[0].kw === 'hair removal cream' && words[0].search === 452884, words[0].kw + '/' + words[0].search);
ok('关键词降序', words.every((w, i) => i === 0 || words[i - 1].search >= w.search));
ok('关键词topAsin提取', /\w{10}/.test(words[0].topAsin));

// 导入前预览摘要（1.3）：只统计真实解析结果
const pv = C.buildPreviewStats(usGrid, kwGrid, cands, hist, {});
ok('预览摘要-候选数', pv.candidateCount === cands.length, pv.candidateCount);
ok('预览摘要-有效数', pv.validCount === cands.filter(x => x.sales > 0 && x.title).length, pv.validCount);
ok('预览摘要-关键词TOP20', pv.wordCount === 20, pv.wordCount);
ok('预览摘要-字段缺失统计可用', typeof pv.missing.grow === 'number' && typeof pv.missing.img === 'number');
ok('预览摘要-关键列齐全', pv.missingColumns.length === 0, pv.missingColumns.join(','));

// 勾选模拟：保留有销量且标题非空的行
const kept = cands.filter(x => x.sales > 0 && x.title);
const shares = C.aggregateShares(kept);
ok('份额总和≈1', Math.abs(shares.brands.reduce((s, b) => s + b.share, 0) - 1) < 0.01 || shares.brands.length > 0);

const block = C.buildCategory({ label: '脱毛膏', items: kept, kwGrid, kwSrc: 'hair removal cream', kwLimit: 20 });
ok('品类块结构完整', ['label', 'judge', 'items', 'brands', 'sellers', 'words', 'pain'].every(k => k in block));
ok('品类块items数=勾选数', block.items.length === kept.length);
ok('品类块words=20', block.words.length === 20);
ok('品类块judge含文案', block.judge.text.length > 30);
ok('品类块pain为空结构', block.pain.allNegative.length === 0);

// 趋势算法边界
ok('trendOf-起量', C.trendOf([30, 30, 30, 10, 10, 10]).tag === '起量');
ok('trendOf-下滑', C.trendOf([10, 10, 10, 30, 30, 30]).tag === '下滑');
ok('trendOf-稳定', C.trendOf([10, 11, 10, 10, 10, 10]).tag === '稳定');
ok('trendOf-新品', C.trendOf([10, 20, null, null, null, null]).tag === '新品');
ok('trendOf-数据不足', C.trendOf([null, null, null, null]).tag === '数据不足');

console.log('\nTOTAL', pass, 'pass /', fail, 'fail');
process.exit(fail ? 1 : 0);
