/* 品类数据导入核心逻辑（纯函数，可在浏览器与 Node 复用）
 * 输入：卖家精灵导出的 xlsx sheet（二维数组，第一行表头），由 SheetJS 解析后传入
 * 输出：与看板 DATA[cat] 同构的品类块
 * 口径严格复刻 build 脚本：趋势算法=build_v11.trend_of；份额=过滤后样本聚合
 */
(function (root) {
  'use strict';

  function num(v) {
    if (v === null || v === undefined || v === '') return null;
    const n = Number(String(v).replace(/[,$\s]/g, ''));
    return isFinite(n) ? n : null;
  }
  function str(v) { return v === null || v === undefined ? '' : String(v).trim(); }

  // sheet 二维数组 -> { rows: [对象], cols: 表头数组 }
  function sheetToObjects(grid) {
    if (!Array.isArray(grid) || !grid.length) return { rows: [], cols: [] };
    const cols = (grid[0] || []).map(x => str(x));
    const rows = [];
    for (let i = 1; i < grid.length; i++) {
      const arr = grid[i] || [];
      const o = {};
      cols.forEach((c, j) => { if (c) o[c] = arr[j]; });
      rows.push(o);
    }
    return { rows, cols };
  }

  // 品牌推断：优先用导出表的"品牌"列，缺则取标题首词
  function brandOf(title, brandCol) {
    if (brandCol) return brandCol;
    const t = str(title);
    return t ? t.split(/\s+/)[0] : '—';
  }

  // 趋势：复刻 build_v11.trend_of；vals 为最近->最旧的月销量
  function trendOf(vals) {
    const recent = vals.slice(0, 3).filter(v => v !== null);
    const prior = vals.slice(3, 6).filter(v => v !== null);
    if (recent.length < 2 || prior.length < 2) {
      const nonEmpty = vals.filter(v => v).length;
      return { tag: nonEmpty >= 2 ? '新品' : '数据不足', pts: vals.slice(0, 12).slice().reverse() };
    }
    const a = recent.reduce((s, v) => s + v, 0) / recent.length;
    const b = prior.reduce((s, v) => s + v, 0) / prior.length;
    let tag;
    if (b === 0) tag = '新品';
    else if (a >= b * 1.3) tag = '起量';
    else if (a <= b * 0.7) tag = '下滑';
    else tag = '稳定';
    return { tag, pts: vals.slice(0, 12).slice().reverse() };
  }

  // 从"产品历史月销量"sheet 提取 ASIN -> {vals, months}
  function parseHistory(histGrid) {
    const { rows, cols } = sheetToObjects(histGrid);
    const months = cols.filter(c => /^\d{4}-\d{2}$/.test(c)); // 表头已是 最近->最旧
    const map = {};
    rows.forEach(r => {
      const asin = str(r['ASIN']);
      if (!asin) return;
      const vals = months.map(m => num(r[m]));
      map[asin] = { vals, months };
    });
    return map;
  }

  // 主图表 -> {ASIN: 主图URL}（只收真实 Amazon CDN 图片链接，不编造、不猜 URL）
  const IMG_PREFIXES = ['https://images-na.ssl-images-amazon.com/images/', 'https://m.media-amazon.com/images/'];
  function parseImages(imgGrid) {
    const { rows } = sheetToObjects(imgGrid);
    const map = {};
    rows.forEach(r => {
      const asin = str(r['ASIN']);
      const url = str(r['商品主图']) || str(r['主图']) || str(r['图片链接']);
      if (!asin || !url) return;
      if (!IMG_PREFIXES.some(p => url.startsWith(p))) return;
      if (!/\.(jpg|jpeg|png)/i.test(url)) return;
      map[asin] = url;
    });
    return map;
  }

  // 综合表 US sheet -> 候选商品（未过滤）
  function parseCandidates(usGrid, histMap, imgMap) {
    const { rows } = sheetToObjects(usGrid);
    const out = [];
    rows.forEach(r => {
      const asin = str(r['ASIN']);
      if (!asin) return;
      const title = str(r['商品标题']) || str(r['商品名称']) || '';
      const brand = brandOf(title, str(r['品牌']));
      const h = histMap[asin] && histMap[asin].vals;
      out.push({
        asin,
        brand,
        title,
        sales: num(r['月销量']),
        grow: num(r['月销量增长率']),
        growFlag: null,
        rev: num(r['月销售额($)']) || num(r['月销售额']),
        bsrBig: num(r['大类BSR']),
        bsrSmall: num(r['小类BSR']),
        price: num(r['价格($)']) || num(r['价格']),
        margin: null,
        fba: num(r['FBA($)']) || num(r['FBA']),
        days: num(r['上架天数']),
        best: /best/i.test(str(r['Best Seller标识'])),
        ac: /yes|是|Y/i.test(str(r["Amazon's Choice"])),
        seller: str(r['Buybox卖家']) || '—',
        url: 'https://www.amazon.com/dp/' + asin,
        img: (imgMap && imgMap[asin]) || '',
        trend: h ? trendOf(h) : { tag: '历史未匹配', pts: [] },
        stars: num(r['评分']) || null,
        reviews: str(r['评分数']) || '',
        buy: ''
      });
    });
    return out;
  }

  // 关键词表 -> words TOP N（按月搜索量降序）
  function parseWords(kwGrid, src, limit) {
    const { rows } = sheetToObjects(kwGrid);
    const words = rows.map(r => ({
      kw: str(r['关键词']),
      search: num(r['月搜索量']),
      rel: num(r['相关度']),
      ratio: num(r['需供比']),
      supply: num(r['商品数']),
      ppc: num(r['PPC价格']),
      ac: /^Y$/i.test(str(r['AC推荐词'])),
      topAsin: str(r['前十ASIN']),
      src: str(r['关键词翻译']) || src || ''
    })).filter(w => w.kw && w.search !== null);
    words.sort((a, b) => (b.search || 0) - (a.search || 0));
    return words.slice(0, limit || 20);
  }

  // 导入前预览摘要：只统计真实解析结果，不推算、不补数据
  function buildPreviewStats(usGrid, kwGrid, cands, histMap, imgMap) {
    const cols = (Array.isArray(usGrid) && usGrid[0] ? usGrid[0] : []).map(str).filter(Boolean);
    const kwCols = (Array.isArray(kwGrid) && kwGrid[0] ? kwGrid[0] : []).map(str).filter(Boolean);
    const missingColumns = [];
    if (!cols.includes('ASIN')) missingColumns.push('综合表:ASIN');
    if (!cols.includes('商品标题') && !cols.includes('商品名称')) missingColumns.push('综合表:商品标题');
    if (!cols.includes('月销量')) missingColumns.push('综合表:月销量');
    if (!kwCols.includes('关键词') || !kwCols.includes('月搜索量')) missingColumns.push('关键词表:关键词/月搜索量');
    const valid = (cands || []).filter(x => x.sales !== null && x.sales > 0 && x.title);
    const miss = f => valid.filter(x => x[f] === null || x[f] === undefined || x[f] === '').length;
    const words = parseWords(kwGrid || [], '', 20);
    return {
      candidateCount: (cands || []).length,
      validCount: valid.length,
      wordCount: words.length,
      imgHit: valid.filter(x => x.img).length,
      histHit: valid.filter(x => x.trend && x.trend.pts && x.trend.pts.length).length,
      missing: {
        sales: miss('sales'), grow: miss('grow'), days: miss('days'), price: miss('price'),
        stars: miss('stars'), reviews: miss('reviews'), img: valid.filter(x => !x.img).length
      },
      missingColumns
    };
  }

  // 从过滤后商品聚合品牌/卖家份额
  function aggregateShares(items) {
    const total = items.reduce((s, x) => s + (x.sales || 0), 0);
    function agg(key) {
      const m = {};
      items.forEach(x => { const k = str(x[key]) || '—'; m[k] = (m[k] || 0) + (x.sales || 0); });
      return Object.keys(m).map(k => ({ name: k, sales: m[k], share: total ? +(m[k] / total).toFixed(4) : 0 }))
        .sort((a, b) => b.sales - a.sales);
    }
    return { brands: agg('brand'), sellers: agg('seller'), total };
  }

  // 生成品类判断文案（规则驱动，不引入新数据）
  function buildJudge(label, items, brands, trendMap, kwTop) {
    const top = brands.slice(0, 2);
    const t1 = top[0] ? (top[0].name + ' 占 ' + (top[0].share * 100).toFixed(1) + '%') : '—';
    const t2 = top[1] ? (top[1].name + ' 占 ' + (top[1].share * 100).toFixed(1) + '%') : '—';
    const tc = {};
    items.forEach(x => { const t = (x.trend && x.trend.tag) || '数据不足'; tc[t] = (tc[t] || 0) + 1; });
    const trendTxt = Object.keys(tc).map(k => k + ' ' + tc[k]).join('、');
    const kw = kwTop && kwTop[0] ? kwTop[0].kw : '—';
    return '本次导入 ' + items.length + ' 款商品（按勾选保留）。Top1 品牌 ' + t1 + '、Top2 ' + t2 +
      '（分母=过滤后样本月销量）。趋势：' + trendTxt + '。首位关键词「' + kw + '」。' +
      '本期仅导入卖家精灵可产出的竞品销量/份额/关键词/趋势，评分、评论数与差评原文未导入。';
  }

  // 构建完整品类块
  function buildCategory(opt) {
    const { label, items, kwGrid, kwSrc, kwLimit } = opt;
    const src = opt.sourceFile || '来源未记录';
    const asOf = opt.asOf || '日期未记录';
    const clean = items.filter(x => x.sales !== null && x.sales > 0).map(x => ({ ...x, img: x.img || '', source: x.source || src, asOf: x.asOf || asOf }));
    const shares = aggregateShares(clean);
    const words = parseWords(kwGrid || [], kwSrc || label, kwLimit || 20).map(w => ({ ...w, source: w.source || (opt.kwSourceFile || src), asOf: w.asOf || asOf }));
    const judge = {
      tag: '本次导入',
      cls: 'blue',
      text: buildJudge(label, clean, shares.brands, null, words)
    };
    const imported_at = opt.importedAt || (new Date().toISOString());
    return {
      label,
      imported_at,
      judge,
      items: clean,
      brands: shares.brands,
      sellers: shares.sellers,
      words,
      pain: { label, totalReviews: 0, negativeCount: 0, coveredAsins: 0, dropped: [], themeCounts: {}, examples: {}, allNegative: [], themeIsMultiLabel: false }
    };
  }

  const api = { num, str, sheetToObjects, brandOf, trendOf, parseHistory, parseImages, IMG_PREFIXES, parseCandidates, parseWords, buildPreviewStats, aggregateShares, buildJudge, buildCategory };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.ImportCore = api;
})(typeof window !== 'undefined' ? window : globalThis);
