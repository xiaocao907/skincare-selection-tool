// 构建「会议推荐页」数据包：入榜商品 + 类目分位 + 差评主题 + 关键词 + 全库商品索引。
// 筛选逻辑与 overseas-selection-2.0.html 的 blueItems()/hotItems() 保持一致，不另设口径。
// 注意：重建会重置 pain 到主数据全量口径；当前发布版 pain 含后续补采结果，
//       如需保留请先备份 recommend_payload.json，或用 data/patch_recommend_allindex.js 做增量补丁。
// 用法：node data/build_recommend_payload.js  →  data/recommend_payload.json
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const SRC = path.join(ROOT, 'data', 'all_formal_20261210.json');
const OUT = path.join(ROOT, 'data', 'recommend_payload.json');

const d = JSON.parse(fs.readFileSync(SRC, 'utf8'));
const DATA = d.DATA;
const ORDER = d.ORDER;
const LABEL = d.LABEL;
const PACK_DATE = '2026-12-10';
const BLUE_GATE = { maxDays: 90, minGrow: 0.2 };

function pctile(arr, p) {
  const a = (arr || []).filter(v => v !== null && v !== undefined && isFinite(v));
  if (!a.length) return null;
  const s = a.slice().sort((x, y) => x - y), i = (s.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i);
  return s[lo] + (s[hi] - s[lo]) * (i - lo);
}
function parseReviews(v) {
  if (v === null || v === undefined) return null;
  const m = String(v).replace(/,/g, '').match(/^([0-9.]+)([KM]?)/i);
  if (!m) return null;
  const n = parseFloat(m[1]), u = m[2].toUpperCase();
  return n * (u === 'K' ? 1000 : u === 'M' ? 1000000 : 1);
}
function catPct() {
  const out = {};
  ORDER.forEach(k => {
    const items = (DATA[k] && DATA[k].items) || [];
    out[k] = {
      n: items.length,
      sales50: pctile(items.map(x => x.sales), .5),
      sales75: pctile(items.map(x => x.sales), .75),
      rev50: pctile(items.map(x => parseReviews(x.reviews)), .5),
      bsr25: pctile(items.map(x => x.bsrSmall), .25)
    };
  });
  return out;
}
function blueQualify(r, st) {
  if (!st) return false;
  if (r.days === null || !isFinite(r.days) || r.days > BLUE_GATE.maxDays) return false;
  if (r.reviews === null || !isFinite(r.reviews) || st.rev50 === null || r.reviews > st.rev50) return false;
  if (r.sales === null || !isFinite(r.sales) || st.sales50 === null || r.sales < st.sales50) return false;
  if (r.trend === '下滑') return false;
  const hasGrow = r.grow !== null && r.grow !== undefined && isFinite(r.grow);
  if (r.trend !== '起量' && r.trend !== '新品' && !(hasGrow && r.grow >= BLUE_GATE.minGrow)) return false;
  return true;
}
function pctRank(v, lo, hi) {
  if (v === null || !isFinite(v) || hi === lo) return 0.5;
  return Math.max(0, Math.min(1, (v - lo) / (hi - lo)));
}
function blueItems(stats) {
  const all = [];
  ORDER.forEach(k => {
    const dd = DATA[k]; if (!dd) return;
    const asins = {}; (dd.items || []).forEach(x => asins[x.asin] = 1);
    const cov = {};
    (dd.words || []).forEach(w => String(w.topAsin || '').split(',').forEach(a => { if (asins[a]) cov[a] = (cov[a] || 0) + 1; }));
    (dd.items || []).forEach(x => {
      all.push({
        asin: x.asin, cat: k, catLabel: dd.label, title: x.title, brand: x.brand, url: x.url, img: x.img || '',
        days: (x.days !== null && x.days !== undefined) ? x.days : null,
        reviews: parseReviews(x.reviews), source: x.source, asOf: x.asOf,
        sales: x.sales !== null && x.sales !== undefined ? x.sales : null,
        grow: x.grow, trend: (x.trend && x.trend.tag) || '', kw: cov[x.asin] || 0,
        stars: x.stars, price: x.price, bsrSmall: x.bsrSmall, rev: x.rev
      });
    });
  });
  const q = all.filter(r => blueQualify(r, stats[r.cat]));
  q.forEach(r => {
    const st = stats[r.cat] || {};
    const dayScore = r.days === null ? 0.5 : (1 - pctRank(r.days, 0, BLUE_GATE.maxDays));
    const revScore = r.reviews === null ? 0.5 : ((st.rev50 ? st.rev50 * 2 : 1) === 1 ? 0.5 : 1 - pctRank(r.reviews, 0, st.rev50 * 2));
    const trendScore = ({ 起量: 1, 稳定: 0.5, 新品: 0.2, 数据不足: 0.2, 历史未匹配: 0.2, 下滑: 0 })[r.trend];
    const tScore = trendScore === undefined ? 0.2 : trendScore;
    const growScore = r.grow === null || r.grow === undefined ? 0 : pctRank(r.grow, -0.2, 1);
    const kwScore = pctRank(r.kw, 0, 12);
    const salesScore = r.sales === null ? 0.5 : pctRank(r.sales, 0, (st.sales50 || 1) * 2);
    r.score = dayScore * 0.25 + revScore * 0.2 + Math.max(growScore, tScore) * 0.25 + kwScore * 0.2 + salesScore * 0.1;
    const bits = [];
    bits.push('上架仅 ' + Math.round(r.days) + ' 天');
    bits.push('评论仅 ' + Number(r.reviews).toLocaleString('en-US') + ' 条（本类中位 ' + (st.rev50 === null ? '—' : Math.round(st.rev50).toLocaleString('en-US')) + '）');
    if (r.trend === '起量') bits.push('月度趋势起量（近3月均值÷前3月均值≥1.3）');
    else if (r.trend === '新品') bits.push('上架新品（无历史基期，按新品标签作起量证据；需自行核对真实销量）');
    else if (r.grow !== null && isFinite(r.grow) && r.grow >= BLUE_GATE.minGrow) bits.push('增长 ' + (r.grow * 100).toFixed(1) + '%');
    if (r.kw >= 1) bits.push('命中 ' + r.kw + ' 个核心词 Top10');
    if (r.sales !== null) bits.push('月销 ' + Number(r.sales).toLocaleString('en-US'));
    r.why = bits.join('、');
  });
  q.sort((a, b) => b.score - a.score);
  return q;
}
function hotQualify(r, st) {
  if (!st) return false;
  if (r.sales === null || !isFinite(r.sales) || st.sales75 === null || r.sales < st.sales75) return false;
  if (r.trend !== '起量' && r.trend !== '稳定') return false;
  if (r.grow === null || !isFinite(r.grow) || r.grow < 0) return false;
  if (r.bsrSmall === null || !isFinite(r.bsrSmall) || st.bsr25 === null || r.bsrSmall > st.bsr25) return false;
  return true;
}
function hotItems(stats) {
  const all = [];
  ORDER.forEach(k => {
    const dd = DATA[k]; if (!dd) return;
    (dd.items || []).forEach(x => {
      const r = {
        asin: x.asin, cat: k, catLabel: dd.label, title: x.title, brand: x.brand, url: x.url, img: x.img || '',
        sales: x.sales, grow: x.grow, trend: (x.trend && x.trend.tag) || '', bsrSmall: x.bsrSmall,
        stars: x.stars, reviews: parseReviews(x.reviews), price: x.price, days: x.days,
        source: x.source, asOf: x.asOf, rev: x.rev
      };
      if (hotQualify(r, stats[k])) all.push(r);
    });
  });
  all.sort((a, b) => b.sales - a.sales);
  const seen = {}, out = [];
  all.forEach(r => { if (!seen[r.cat]) { seen[r.cat] = 1; out.push(r); } });
  out.forEach(r => {
    const st = stats[r.cat] || {}, bits = [];
    bits.push('月销 ' + Number(r.sales).toLocaleString('en-US') + '（估算，本类 P75 ' + (st.sales75 === null ? '—' : Math.round(st.sales75).toLocaleString('en-US')) + '）');
    if (r.bsrSmall !== null) bits.push('二级类目第 ' + r.bsrSmall + ' 名（本类 P25 ' + (st.bsr25 === null ? '—' : (Math.round(st.bsr25 * 10) / 10)) + '）');
    bits.push('趋势' + r.trend);
    if (r.grow !== null && r.grow > 0) bits.push('增长 ' + (r.grow * 100).toFixed(1) + '%');
    r.why = bits.join('、') + '，本类目相对靠前';
  });
  return { out, total: all.length };
}

// 按 ASIN 取去重后的差评原文（同一条原文常挂多个主题，按 content 去重后合并 themes）
function painFor(cat, asin) {
  const p = (DATA[cat] && DATA[cat].pain) || {};
  const rows = (p.allNegative || []).filter(x => x.asin === asin);
  const seen = {}, out = [];
  rows.forEach(x => {
    const key = String(x.content || '').trim();
    if (!key || seen[key]) return;
    seen[key] = 1;
    out.push({ text: String(x.content).trim(), rating: x.rating, date: x.date, url: x.url, themes: x.themes || [] });
  });
  const counts = {};
  out.forEach(x => x.themes.forEach(t => counts[t] = (counts[t] || 0) + 1));
  return {
    count: out.length,
    themeCounts: counts,
    catThemeCounts: p.themeCounts || {},
    catNegativeCount: p.negativeCount || 0,
    catCoveredAsins: p.coveredAsins || 0,
    examples: out.slice(0, 8)
  };
}
function wordsFor(cat, asins) {
  const ws = (DATA[cat] && DATA[cat].words) || [];
  return ws.slice().sort((a, b) => (b.search || 0) - (a.search || 0)).slice(0, 6).map(w => ({
    kw: w.kw, search: w.search, supply: w.supply, ratio: w.ratio,
    source: w.source || '', asOf: w._refreshAsOf || w.asOf || ''
  }));
}

const stats = catPct();
const blue = blueItems(stats);
const hotAll = hotItems(stats);

const payload = {
  packDate: PACK_DATE,
  order: ORDER,
  label: LABEL,
  stats: stats,
  blue: blue.map(r => Object.assign({}, r, { board: 'blue', pain: painFor(r.cat, r.asin), words: wordsFor(r.cat) })),
  hot: hotAll.out.map(r => Object.assign({}, r, { board: 'hot', pain: painFor(r.cat, r.asin), words: wordsFor(r.cat) })),
  hotTotalQualified: hotAll.total,
  // 全库字段索引：既用于入榜判断，也供「全部商品生成会议材料」时构造页面。
  // 补齐主数据已有字段（价格/评分/链接/图片/来源/日期）；pain / words 不补，
  // 非每款都有采集，材料里显示「未采集/需人工补充」，不编造。
  allIndex: ORDER.reduce(function(arr, k) {
    ((DATA[k] && DATA[k].items) || []).forEach(function(x) {
      arr.push({
        asin: x.asin, cat: k, catLabel: LABEL[k], title: x.title, brand: x.brand,
        url: x.url || '', img: x.img || '',
        price: (x.price === undefined || x.price === null) ? null : x.price,
        stars: (x.stars === undefined || x.stars === null) ? null : x.stars,
        sales: x.sales, reviews: parseReviews(x.reviews), days: x.days,
        grow: x.grow, trend: (x.trend && x.trend.tag) || '', bsrSmall: x.bsrSmall,
        rev: (x.rev === undefined || x.rev === null) ? null : x.rev,
        source: x.source || '', asOf: x.asOf || ''
      });
    });
    return arr;
  }, []),
  // 契合度映射：人工规则，非看板数据
  fitMap: { depilatory: '高', porestrip: '高', bodylotion: '中', waxstrip: '高', serum: '中高', cleanser: '中', toner: '中', lipmask: '中' }
};

const json = JSON.stringify(payload, null, 2);
fs.writeFileSync(OUT, json, 'utf8');
// 独立 HTML 用 <script src> 载入（file:// 下可正常加载，fetch JSON 会被 CORS 拦截）
const OUT_JS = path.join(ROOT, 'data', 'recommend_payload.js');
fs.writeFileSync(OUT_JS, 'window.RECOMMEND_PAYLOAD = ' + JSON.stringify(payload) + ';\n', 'utf8');
console.log('written', OUT, 'and', OUT_JS);
console.log('blue', payload.blue.length, payload.blue.map(x => x.cat + '/' + x.asin).join(', '));
console.log('hot', payload.hot.length, '/ qualified', payload.hotTotalQualified, payload.hot.map(x => x.cat + '/' + x.asin).join(', '));
console.log('size', (fs.statSync(OUT).size / 1024).toFixed(1) + ' KB');
