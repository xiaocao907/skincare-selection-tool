// V16 登录改造功能测试桩：抽取 index.html 里的鉴权 JS，用假 SDK/DOM 跑一遍关键流程
const fs = require('fs');
const vm = require('vm');

const html = fs.readFileSync('publish/index.html', 'utf8');
const start = html.indexOf('const CDN_URL=');
const end = html.indexOf('async function bootstrap()');
if (start < 0 || end < 0) throw new Error('未找到鉴权代码块');
let code = html.slice(start, end);
// 用桩替换 initCloud 与 loadDataAndRender，避免真实 SDK/解密
code = code.replace(/async function initCloud\(\)\{[\s\S]*?\n\}/, 'async function initCloud(){ cloud=mockCloud; }');
code = code.replace(/async function loadDataAndRender\(\)\{[\s\S]*?\n\}/, 'async function loadDataAndRender(){ globalThis.__rendered++; }');

let pass = 0, fail = 0;
function ok(name, cond) { if (cond) { pass++; console.log('OK  ', name); } else { fail++; console.log('FAIL', name); } }

function mkEl(id) {
  return { id, value: '', textContent: '', className: '', style: {}, readOnly: false, addEventListener() {}, onclick: null };
}
const els = {};
['authMsg', 'authGate', 'appRoot', 'tabLogin', 'tabSignup', 'loginFields', 'signupFields',
 'authSubmit', 'pwdField', 'otpFields', 'switchLoginMethod', 'authPhone', 'authPassword',
 'authNewPassword', 'authCode', 'signupCode', 'sendCode', 'sendSignupCode', 'authInvite', 'authLogout', 'unlockInvite']
  .forEach(id => els[id] = mkEl(id));
const document = {
  getElementById: id => els[id] || null,
  createElement: () => ({ set src(v) {}, onload: null, onerror: null }),
  head: { appendChild() {} },
};

let sendOtpExisting = false;
let verifyOtpPwdSeen = undefined;
let signInPwdSeen = null;
let inviteResult = { valid: true };
let completeSignupResult = { data: { ok: true } };
let rendered = 0;
const mockCloud = {
  auth: {
    async sendOtp() { return { data: { verificationId: 'V1', isExistingUser: sendOtpExisting } }; },
    async verifyOtp(o) { verifyOtpPwdSeen = o.password; return { data: { session: { user: { id: 'U1' } } } }; },
    async signInWithPassword(o) { signInPwdSeen = o.password; return { data: { session: { user: { id: 'U1' } } } }; },
    async signOut() {},
  },
  database: {
    async rpc(name) {
      if (name === 'check_invite') return { data: inviteResult };
      if (name === 'complete_signup') return completeSignupResult;
      return { data: {} };
    },
  },
};

const patch = code + '\n globalThis.__api={setAuthMode,setLoginMethod,sendCode,submitAuth,initCloud,applyInviteFromUrl,inviteFromUrl,getAuthMode:()=>authMode};';
const ctx = {
  document, console, mockCloud,
  atob: s => Buffer.from(s, 'base64').toString('binary'),
  crypto: { subtle: {} }, TextDecoder: function () {}, Uint8Array, URLSearchParams,
  __CIPHER__: '', PUB: {},
  window: {},
  location: { search: '?sharecode=CMNEES6IX4&invite=sk-test-2026' },
  setInterval: () => 0, clearInterval: () => 0,
  __rendered: 0,
};
ctx.globalThis = ctx;
vm.createContext(ctx);
vm.runInContext(patch, ctx);
const api = ctx.globalThis.__api;

(async () => {
  await api.initCloud();

  // 1) 注册：设置密码应传给 verifyOtp
  api.setAuthMode('signup');
  els.authPhone.value = '13800138000';
  els.authInvite.value = 'SK-ADMIN-2026';
  els.authNewPassword.value = 'mypassword123';
  els.signupCode.value = '123456';
  sendOtpExisting = false; rendered = 0;
  await api.sendCode();
  await api.submitAuth();
  ok('注册时密码传给 verifyOtp', verifyOtpPwdSeen === 'mypassword123');
  ok('注册成功后触发数据渲染', ctx.__rendered === 1);

  // 2) 弱密码被拦截
  verifyOtpPwdSeen = undefined; ctx.__rendered = 0;
  api.setAuthMode('signup');
  els.authNewPassword.value = '12345';
  els.signupCode.value = '123456';
  sendOtpExisting = false;
  await api.sendCode();
  await api.submitAuth();
  ok('弱密码被拦截，不调用 verifyOtp', verifyOtpPwdSeen === undefined && ctx.__rendered === 0);

  // 3) 半成品账号（已存在）注册被拦截
  ctx.__rendered = 0;
  api.setAuthMode('signup');
  els.authNewPassword.value = 'abcdef';
  els.signupCode.value = '123456';
  sendOtpExisting = true;
  await api.sendCode();
  ok('已存在手机号注册被拦截', /已注册/.test(els.authMsg.textContent));
  await api.submitAuth();
  ok('半成品账号不会误注册', ctx.__rendered === 0);

  // 4) 密码登录
  ctx.__rendered = 0; signInPwdSeen = null;
  api.setAuthMode('login'); api.setLoginMethod('password');
  els.authPhone.value = '13900139000';
  els.authPassword.value = 'loginpwd';
  await api.submitAuth();
  ok('密码登录传入正确密码', signInPwdSeen === 'loginpwd');
  ok('密码登录成功后渲染', ctx.__rendered === 1);

  // 5) 验证码备用登录
  ctx.__rendered = 0;
  api.setAuthMode('login'); api.setLoginMethod('otp');
  els.authPhone.value = '13700137000';
  els.authCode.value = '654321';
  sendOtpExisting = true;
  await api.sendCode();
  await api.submitAuth();
  ok('验证码备用登录成功', ctx.__rendered === 1);

  // 6) 邀请码失效提示精确化
  api.setAuthMode('signup');
  inviteResult = { valid: false, reason: 'used' };
  els.authPhone.value = '13600136000';
  els.authInvite.value = 'SK-OLD';
  await api.sendCode();
  ok('邀请码已用提示精确', /已使用完/.test(els.authMsg.textContent));

  // 7) 注册失败原因精确化（complete_signup 返回 used）
  ctx.__rendered = 0;
  inviteResult = { valid: true };
  completeSignupResult = { data: { ok: false, reason: 'used' } };
  api.setAuthMode('signup');
  els.authNewPassword.value = 'abcdef';
  els.signupCode.value = '123456';
  sendOtpExisting = false;
  await api.sendCode();
  await api.submitAuth();
  ok('complete_signup 失败提示精确', /已使用完/.test(els.authMsg.textContent));

  // 8) 分享注册链接自动填码
  ctx.location.search = '?sharecode=CMNEES6IX4&invite=sk-test-2026';
  api.setAuthMode('login');
  ok('URL 邀请码解析并大写化', api.inviteFromUrl() === 'SK-TEST-2026');
  api.applyInviteFromUrl();
  ok('分享链接自动切到注册页', api.getAuthMode() === 'signup');
  ok('邀请码自动填入输入框', els.authInvite.value === 'SK-TEST-2026');
  ok('自动填入后邀请码只读', els.authInvite.readOnly === true);
  ok('提示用户填写手机号密码验证码', /填写手机号.*密码.*验证码/.test(els.authMsg.textContent));
  ok('显示更换邀请码入口', els.unlockInvite.style.display !== 'none' && typeof els.unlockInvite.onclick === 'function');
  els.unlockInvite.onclick();
  ok('更换后邀请码可编辑并清空', els.authInvite.readOnly === false && els.authInvite.value === '');
  ok('更换入口点击后隐藏', els.unlockInvite.style.display === 'none');
  ctx.location.search = '';
  ok('无 invite 参数时不自动填码', api.inviteFromUrl() === '');

  console.log('\n结果:', pass, '通过 /', fail, '失败');
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error('测试异常:', e); process.exit(2); });
