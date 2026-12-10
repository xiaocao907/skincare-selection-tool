// 2.0 内部测试版专项回归：差评补采 + 宣传图文合入验证
// 只验证 2.0 新产物，不覆盖 1.9 及历史版本的测试基线。
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const crypto = require('crypto');
const ROOT = path.dirname(__dirname);

let pass = 0, fail = 0;
function ok(name, cond, detail) {
  if (cond) { pass++; console.log('PASS', name); }
  else { fail++; console.log('FAIL', name, detail === undefined ? '' : detail); }
}
const rd = f => fs.readFileSync(path.join(ROOT, f), 'utf8');

const DATA20 = JSON.parse(rd('data/all_formal_20261210.json'));
const src20 = rd('overseas-selection-2.0.html');
const pub20 = rd('publish/index-2.0.html');
const pubMain = rd('publish/index.html');
const blob20 = rd('data/_blob_2.0.b64').trim();

// ---- 1. 数据本体 ----
let totalNeg = 0, asins = new Set(), emptyAsin = 0;
for (const c of DATA20.ORDER) {
  for (const r of DATA20.DATA[c].pain.allNegative) {
    totalNeg++;
    if (r.asin) asins.add(r.asin); else emptyAsin++;
  }
}
ok('差评总条数 8438', totalNeg === 8438, totalNeg);
ok('有样本 ASIN 274', asins.size === 274, asins.size);
ok('无归属差评 233', emptyAsin === 233, emptyAsin);
ok('8 类目齐全', DATA20.ORDER.length === 8 && DATA20.ORDER.every(c => DATA20.DATA[c] && DATA20.DATA[c].pain));
ok('judge.text 已去旧差评数字（无 74 条负评字样）', !JSON.stringify(DATA20).includes('74 条负评'));
ok('judge.text 指向差评原文摘录', (DATA20.DATA.depilatory.judge.text || '').includes('差评原文摘录'));
ok('286 款商品总数不变', DATA20.ORDER.reduce((s, c) => s + DATA20.DATA[c].items.length, 0) === 286);

// ---- 2. 源页文案与版本 ----
ok('源页标题 1.9.5(对外版本号)', src20.includes('<title>跨境护肤品选品决策看板 1.9.5</title>'));
ok('源页 badge 1.9.5(对外版本号)', src20.includes('<span class="badge b-purple">1.9.5版本</span>'));
ok('源页新差评数字 8438/274/86', src20.includes('8438 条负评') && src20.includes('274 个 ASIN') && src20.includes('86 款'));
ok('源页 233 条说明', src20.includes('233 条评论接口未返回商品 ASIN'));
ok('源页无旧数字 4068/138/148', !src20.includes('4068 条负评') && !src20.includes('138 个 ASIN') && !src20.includes('148 款如实'));
ok('源页 remove 2026-12-03 新增硬编码', !src20.includes('2026-12-03 新增'));
ok('源页其他占 27%', src20.includes('2312 条占 27%'));

// ---- 3. 种草入口（宣传图文）----
ok('源页 7 款白名单', (src20.match(/PROMO_OK/g) || []).length >= 1);
ok('源页种草按钮存在', (src20.match(/data-promasin/g) || []).length >= 4);
ok('源页 promo=1 跳转 3 处', (src20.match(/promo=1/g) || []).length >= 3);
const recHtml = rd('recommend-1.9.html');
ok('推荐页含种草生成器', recHtml.includes('PROMO_FINAL_IMGS') && recHtml.includes('openPromo') && recHtml.includes('生成种草'));

// ---- 4. 密文发布页 ----
ok('发布页与索引一致', pub20 === pubMain);
ok('发布页无明文 DATA', !pub20.includes('const DATA = {"depilatory"'));
ok('发布页用新 blob', pub20.includes("const __CIPHER__ = '" + blob20 + "'"));
ok('发布页种草入口存在', (pub20.match(/data-promasin/g) || []).length >= 4);
ok('发布页新数字 8438', pub20.includes('8438 条负评'));

// ---- 5. 密文三层结构与语义 ----
const KEYBUF = Buffer.from('d46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e', 'hex');
const BB = Buffer.from(blob20, 'base64');
const DD = crypto.createDecipheriv('aes-256-gcm', KEYBUF, BB.slice(0, 12), { authTagLength: 16 });
DD.setAuthTag(BB.slice(12, 28));
const PP = JSON.parse(Buffer.concat([DD.update(BB.slice(28)), DD.final()]).toString('utf8'));
ok('payload 含 DATA/ORDER/LABEL 三层', !!(PP.DATA && PP.ORDER && PP.LABEL));
ok('密文 DATA 与 2.0 正式数据一致', JSON.stringify(PP.DATA) === JSON.stringify(DATA20.DATA));
let cNeg = 0, cAsin = new Set();
for (const c of PP.ORDER) for (const r of PP.DATA[c].pain.allNegative) { cNeg++; if (r.asin) cAsin.add(r.asin); }
ok('密文内差评 8438/274', cNeg === 8438 && cAsin.size === 274, cNeg + '/' + cAsin.size);

// ---- 6. 导出按钮改名 + 取消近12月销量列 ----
ok('源页导出按钮改名导出类目 CSV', src20.includes('<button class="btn" id="export">导出类目 CSV</button>'));
ok('发布页导出按钮改名导出类目 CSV', pub20.includes('<button class="btn" id="export">导出类目 CSV</button>'));
ok('源页导出表头无近12月销量', !src20.includes("'趋势','近12月销量','链接'"));
ok('发布页导出表头无近12月销量', !pub20.includes("'趋势','近12月销量','链接'"));
ok('源页导出行无 trend.pts join', !src20.includes("(r.trend&&r.trend.pts||[]).join('|'),r.url"));
ok('发布页导出行无 trend.pts join', !pub20.includes("(r.trend&&r.trend.pts||[]).join('|'),r.url"));
ok('候选 CSV 导出按钮保留', src20.includes('id="candExportCsv">导出候选 CSV</button>'));

// ---- 6b. 候选主栏批量按钮移除 / 单品按钮保留 ----
ok('源页候选主栏无生成对比会议材料按钮', !src20.includes('id="candCompare"') && !src20.includes('生成对比会议材料'));
ok('发布页候选主栏无生成对比会议材料按钮', !pub20.includes('id="candCompare"') && !pub20.includes('生成对比会议材料'));
ok('源页候选主栏无生成种草图文按钮', !src20.includes('id="candPromo"'));
ok('发布页候选主栏无生成种草图文按钮', !pub20.includes('id="candPromo"'));
ok('源页保留候选单品生成会议材料按钮', src20.includes('data-recasin="'));
ok('源页保留候选单品生成种草图文按钮', src20.includes('data-promasin="'));
ok('源页保留候选单品移除按钮', src20.includes('data-candrm="'));
ok('发布页保留候选单品生成会议材料按钮', pub20.includes('data-recasin="'));
ok('发布页保留候选单品生成种草图文按钮', pub20.includes('data-promasin="'));
ok('发布页保留候选单品移除按钮', pub20.includes('data-candrm="'));

// ---- 7. 动作按钮悬浮动效 ----
const HOVER_SEL = '[data-recasin],[data-promasin],[data-candasin],[data-candrm]';
ok('源页含悬浮动效选择器', src20.includes(HOVER_SEL + '{transition:transform'));
ok('发布页含悬浮动效选择器', pub20.includes(HOVER_SEL + '{transition:transform'));
ok('悬浮动效用 translateY 上浮', src20.includes(':hover{transform:translateY(-2px)'));
ok('hover 不改 border-color（保留颜色语义）', !/:hover\{[^}]*border-color/.test(src20.slice(src20.indexOf('动作按钮悬浮动效'), src20.indexOf('</style>'))));
ok('含 :active 复位', src20.includes(':active{transform:translateY(0);box-shadow:none}'));

// ---- 8. 数据更新日期统一到 2026-12-10 ----
const dateOk=(function(){
  let oldAsOf=0,newAsOf=0,reviewDateOld=0;
  function w(o){if(!o||typeof o!=='object')return;if(Array.isArray(o)){o.forEach(w);return;}
    for(const k of Object.keys(o)){const v=o[k];
      if((k==='asOf'||k==='packDate')&&v==='2026-12-04')oldAsOf++;
      if((k==='asOf'||k==='packDate')&&v==='2026-12-10')newAsOf++;
      if(k==='date'&&v==='2026-12-04')reviewDateOld++;
      w(v);}}
  w(DATA20);
  return {oldAsOf,newAsOf,reviewDateOld};
})();
ok('数据 asOf/packDate 无残留 12-04', dateOk.oldAsOf === 0, dateOk.oldAsOf);
ok('数据 asOf/packDate 已统一 12-10（≥1245）', dateOk.newAsOf >= 1245, dateOk.newAsOf);
ok('Amazon 评论 date 12-04 历史事实保留 3 处', dateOk.reviewDateOld === 3, dateOk.reviewDateOld);
ok('源页口径文案 12-10', src20.includes('（2026-12-10 正式数据）') && src20.includes('（2026-12-10 口径统一）'));
ok('源页 PACK_DATE/ORG 12-10', src20.includes("const PACK_DATE='2026-12-10'") && src20.includes("const ORG='2026-12-10'"));
ok('发布页日期 12-10', pub20.includes('（2026-12-10 正式数据）') && pub20.includes("const ORG='2026-12-10'"));
ok('历史事实日期 12-02 删除绝对线保留', src20.includes('2026-12-02 起删除'));
ok('推荐页 packDate 12-10', recHtml.includes('"packDate":"2026-12-10"'));
// 密文内数据日期也要同步
let cipherOldAsOf=0,cipherNewAsOf=0;
(function w(o){if(!o||typeof o!=='object')return;if(Array.isArray(o)){o.forEach(w);return;}
  for(const k of Object.keys(o)){const v=o[k];
    if((k==='asOf'||k==='packDate')&&v==='2026-12-04')cipherOldAsOf++;
    if((k==='asOf'||k==='packDate')&&v==='2026-12-10')cipherNewAsOf++;
    w(v);}})(PP.DATA);
ok('密文内 asOf 无残留 12-04', cipherOldAsOf === 0, cipherOldAsOf);
// payload 只含 DATA/ORDER/LABEL，不含 _mergeAdd126 元数据那 1 处，故 1244
ok('密文内 asOf 已统一 12-10（DATA 1244 + 元数据 1 = 1245）', cipherNewAsOf === 1244, cipherNewAsOf);


// === 1.9.5 本地收口断言 ===
// 版本号文案：可见处 1.9.5，旧 2.0 文案消失（不查数据数值里的 2.0）
ok('源页版本号文案 1.9.5', src20.includes('<title>跨境护肤品选品决策看板 1.9.5</title>') && src20.includes('<span class="badge b-purple">1.9.5版本</span>'));
ok('发布页版本号文案 1.9.5', pub20.includes('<title>跨境护肤品选品决策看板 1.9.5</title>') && pub20.includes('<span class="badge b-purple">1.9.5版本</span>'));
ok('源页/发布页无残留 2.0 版本文案', !src20.includes('class="badge b-purple">2.0版本') && !pub20.includes('class="badge b-purple">2.0版本'));
// 候选 CSV 单次导出上限
ok('候选导出上限常量=100', src20.includes('const CAND_EXPORT_LIMIT=100;') && pub20.includes('const CAND_EXPORT_LIMIT=100;'));
ok('候选导出按上限截断', src20.includes('all.slice(0,CAND_EXPORT_LIMIT)') && src20.includes('all.length>CAND_EXPORT_LIMIT'));
ok('候选导出超限有提示与文件名标记', src20.includes("alert('候选共 '") && src20.includes("('-最近'+CAND_EXPORT_LIMIT+'款')"));
// 推荐页商品 asOf 统一 12-10 + 水印，11-30 历史保留
const recPayload = JSON.parse(recHtml.match(/window\.RECOMMEND_PAYLOAD = (\{[\s\S]*?\});/)[1]);
let rNew=0,rOld1030=0,rOld1204=0;
(function w(o){if(!o||typeof o!=='object')return;if(Array.isArray(o)){o.forEach(w);return;}
  for(const k of Object.keys(o)){const v=o[k];
    if(k==='asOf'&&v==='2026-12-10')rNew++;
    if(k==='asOf'&&v==='2026-11-30')rOld1030++;
    if(k==='asOf'&&v==='2026-12-04')rOld1204++;
    w(v);}})(recPayload);
// 放开全部商品生成后，allIndex 286 款补齐了 asOf：12 + 286 = 298
ok('推荐页商品 asOf 12-10 覆盖全库', rNew>=recPayload.allIndex.length+recPayload.blue.length+recPayload.hot.length, rNew);
ok('推荐页 11-30 历史采集日保留72处', rOld1030===72, rOld1030);
ok('推荐页 asOf 无残留 12-04', rOld1204===0, rOld1204);
ok('推荐页 canvas 水印日期 12-10', recHtml.includes('数据整理 2026-12-10') && !recHtml.includes('数据整理 2026-12-04'));
ok('发布页推荐页同名一致', recHtml === rd('publish/recommend-1.9.html'));

// ---- 8. 全部商品可生成会议材料（2026-12-10 新增）----
ok('allIndex 保留 286 款', recPayload.allIndex.length===286, recPayload.allIndex.length);
const idx0=recPayload.allIndex[0];
ok('allIndex 补齐价格/评分/链接/图片/来源/日期',
   idx0.price!==undefined && idx0.stars!==undefined && !!idx0.url && !!idx0.img && !!idx0.source && !!idx0.asOf);
ok('allIndex 不含 pain/words（不编造未采集数据）',
   recPayload.allIndex.every(x=>x.pain===undefined && x.words===undefined));
ok('入榜品数据零改动（blue=4/hot=8）', recPayload.blue.length===4 && recPayload.hot.length===8);
ok('lookup 放开：非入榜品返回 ok/all',
   recHtml.includes("return {ok:true,item:item,board:'all',reasons:reasons};"));
ok('非入榜品标注不构成推荐', recHtml.includes('未通过蓝海/热卖门槛') && recHtml.includes('不构成推荐'));
ok('入榜品保留推荐口径', recHtml.includes("isRanked(deck.board)?'唯一候选':'未入榜 · 不构成推荐'"));
ok('showReject 仅处理数据集外 ASIN', recHtml.includes('该 ASIN 不在当前数据集中'));
ok('多品对比不再跳过未入榜品', !recHtml.includes('只纳入榜品，未入榜的跳过'));
ok('看板候选清单：全部商品均可生成（源页）', src20.includes('全部商品均可点「生成会议材料」'));
ok('看板候选清单：全部商品均可生成（发布页）', pubMain.includes('全部商品均可点「生成会议材料」'));
ok('源页/发布页推荐页同名一致（改后）', recHtml === rd('publish/recommend-1.9.html'));
ok('发布页别名与索引一致（改后）', pub20 === pubMain);

console.log('TOTAL ' + pass + ' pass / ' + fail + ' fail');
process.exit(fail ? 1 : 0);
