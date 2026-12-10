// 2.0 内部测试版真实浏览器验证：
// 注入 mock 云端 SDK（密钥 + 空 dataset），让页面用内嵌 blob 真正解密渲染，
// 再核对页面上差评数字 8438/274/86、种草入口、无 pageerror。
const { chromium } = require('playwright');
const path = require('path');

const KEY_HEX = 'd46d26df683a8370f50287ffbac3843d2c1786a5d9ac5b11d2a0e405e6686a7e';

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const page = await browser.newPage();
  const errs = [];
  page.on('pageerror', e => errs.push(e.message));

  // 页面脚本执行前注入 mock WorkBuddyCloud
  await page.addInitScript((keyHex) => {
    function makeDB() {
      return {
        select() {
          return {
            eq(field, val) {
              return {
                single: async function () {
                  if (val === 'secret') return { data: { payload: { k: keyHex } }, error: null };
                  if (val === 'dataset') return { data: { payload: { blob: '', version: 0 } }, error: null };
                  return { data: null, error: null };
                }
              };
            }
          };
        }
      };
    }
    const cloudMock = {
      createWorkBuddyCloud: function () {
        return {
          database: { from: function () { return makeDB(); }, rpc: function () { return Promise.resolve({ data: { ok: true }, error: null }); } },
          auth: {
            getSession: function () { return Promise.resolve({ data: { user: { phone: '13800000000' } }, error: null }); },
            getUser: function () { return Promise.resolve({ data: { id: 'u1' }, error: null }); },
            sendOtp: function () { return Promise.resolve({ data: {}, error: null }); }
          }
        };
      }
    };
    Object.defineProperty(window, 'WorkBuddyCloud', { value: cloudMock, writable: true, configurable: true });
  }, KEY_HEX);

  const url = 'file:///' + path.resolve('publish/index.html').replace(/\\/g, '/');
  await page.goto(url, { waitUntil: 'load', timeout: 60000 });
  await page.waitForTimeout(1500);

  const bodyText = await page.evaluate(() => document.body.innerText || '');
  const html = await page.content();

  const checks = {
    '标题1.9.5(对外版本号)': html.includes('决策看板 1.9.5') || html.includes('1.9.5版本'),
    '差评8438': bodyText.includes('8438 条负评') || html.includes('8438 条负评'),
    'ASIN274': bodyText.includes('274 个 ASIN') || html.includes('274 个 ASIN'),
    '无样本86': bodyText.includes('86 款') || html.includes('86 款'),
    '233说明': html.includes('233 条评论接口未返回商品 ASIN'),
    '其他27%': html.includes('2312 条占 27%'),
    '旧4068残留': html.includes('4068 条负评'),
    '种草按钮标记': (html.match(/data-promasin/g) || []).length >= 4,
    'promo=1跳转': html.includes('&promo=1'),
    '白名单7款': (html.match(/PROMO_OK/g) || []).length >= 1,
  };
  const rowCount = await page.evaluate(() => document.querySelectorAll('#tbody tr').length);
  checks['表格渲染行>0'] = rowCount > 0;

  console.log('=== 2.0 浏览器实测 ===');
  for (const [k, v] of Object.entries(checks)) {
    const wantFalse = k === '旧4068残留';
    const good = wantFalse ? !v : !!v;
    console.log((good ? 'PASS' : 'FAIL') + ' ' + k + (k === '表格渲染行>0' ? ' (' + rowCount + ' 行)' : ''));
  }
  console.log('pageerror:', errs.length ? errs.join(' | ') : 'NONE');

  const pass = Object.entries(checks).every(([k, v]) => (k === '旧4068残留' ? !v : !!v)) && errs.length === 0;
  console.log('2.0 浏览器实测:', pass ? 'PASS' : 'FAIL');
  await browser.close();
  process.exit(pass ? 0 : 1);
})();
