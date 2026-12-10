// 给 recommend_payload.json 的 allIndex 补齐主数据已有字段（价格/评分/链接/图片/来源/日期等）。
// 背景：allIndex 原本只存精简索引，供「入榜判断」用；放开全部商品生成会议材料后，
//       页面构造需要 price/stars/url/img/source/asOf 等字段。
// 安全约束：
//   1) 只补当前 allIndex 缺失的字段，不改任何已有值（含 5 处 trend 手工修正）。
//   2) 不动 blue / hot（含后续补采的 pain），不动 stats / order / label / fitMap。
//   3) pain / words 不补：不是每款都有采集，材料里显示「未采集/需人工补充」，不编造。
// 用法：node data/patch_recommend_allindex.js
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const MASTER = path.join(ROOT, 'data', 'all_formal_20261210.json');
const PAYLOAD = path.join(ROOT, 'data', 'recommend_payload.json');
const PAYLOAD_JS = path.join(ROOT, 'data', 'recommend_payload.js');

const master = JSON.parse(fs.readFileSync(MASTER, 'utf8'));
const payload = JSON.parse(fs.readFileSync(PAYLOAD, 'utf8'));

// 按 ASIN 建主数据索引（跨类目）
const byAsin = {};
Object.keys(master.DATA).forEach(cat => {
  ((master.DATA[cat] && master.DATA[cat].items) || []).forEach(x => {
    if (x.asin) byAsin[x.asin] = { cat: cat, item: x };
  });
});

const ADD_KEYS = ['catLabel', 'url', 'img', 'price', 'stars', 'source', 'asOf', 'rev'];
let filled = 0, missingMaster = 0, addedFields = 0;
const missList = [];

payload.allIndex.forEach(row => {
  const hit = byAsin[row.asin];
  if (!hit) { missingMaster++; missList.push(row.asin); return; }
  const x = hit.item;
  const src = {
    catLabel: master.LABEL && master.LABEL[hit.cat] || hit.cat,
    url: x.url || '',
    img: x.img || '',
    price: (x.price !== undefined && x.price !== null) ? x.price : null,
    stars: (x.stars !== undefined && x.stars !== null) ? x.stars : null,
    source: x.source || '',
    asOf: x.asOf || '',
    rev: (x.rev !== undefined && x.rev !== null) ? x.rev : null
  };
  let changed = false;
  ADD_KEYS.forEach(k => {
    if (row[k] === undefined) { row[k] = src[k]; addedFields++; changed = true; }
  });
  if (changed) filled++;
});

// 只写回 allIndex；其余字段原样保留
fs.writeFileSync(PAYLOAD, JSON.stringify(payload, null, 2), 'utf8');
fs.writeFileSync(PAYLOAD_JS, 'window.RECOMMEND_PAYLOAD = ' + JSON.stringify(payload) + ';\n', 'utf8');

console.log('allIndex 总数:', payload.allIndex.length);
console.log('补齐字段的款数:', filled, '| 新增字段值次数:', addedFields);
console.log('主数据未命中:', missingMaster, missList.join(','));
console.log('补齐字段:', ADD_KEYS.join(', '));
console.log('blue/hot/trend 等原有值: 未改动');
