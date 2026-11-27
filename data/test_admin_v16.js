const fs = require('fs');
const vm = require('vm');

const html = fs.readFileSync('publish/admin.html', 'utf8');
let pass = 0, total = 0;
function ck(name, v) { total++; if (v) { pass++; console.log('OK  ', name); } else console.log('FAIL', name); }

// 1) 静态结构检查
ck('批量删除按钮存在', /id="delUnused"/.test(html));
ck('按钮位于标题栏右侧', /card-head[\s\S]*?head-actions[\s\S]*?id="delUnused"/.test(html));
ck('自定义确认弹窗 DOM', /id="confirmMask"/.test(html) && /id="confirmOk"/.test(html) && /id="confirmCancel"/.test(html));
ck('不再使用原生 confirm', !/if\(!confirm\(/.test(html));
ck('邀请码列表头', /<th>已使用邀请码<\/th><th>手机号<\/th><th>状态<\/th><th>修改密码<\/th><th>操作<\/th>/.test(html) && !/<th>用户ID<\/th>/.test(html) && !/<th>密码状态<\/th>/.test(html));
ck('改密函数与弹窗', /admin_reset_user_password/.test(html) && /id="resetPwdMask"/.test(html));
ck('用户列表不再调用密码状态RPC', !/rpc\('admin_users_pwd_status'/.test(html));
ck('rpc admin_delete_unused_invites', /rpc\('admin_delete_unused_invites'/.test(html));
ck('前端无哈希字段暴露', !/u\.password|select\([^)]*password/i.test(html));

// 1b) 邀请码分享链接 + 固定单次使用
ck('已移除使用次数选项框', !/id="maxUses"/.test(html) && /单次使用<\/span>/.test(html));
ck('生成结果含分享链接区', /id="shareBox"/.test(html) && /id="shareLink"/.test(html) && /id="copyShare"/.test(html));
ck('分享链接函数解析 invite 参数', /searchParams\.set\('invite',code\)/.test(html));
ck('分享链接保留平台 sharecode', /new URL\(location\.href\)/.test(html));
ck('邀请码列表含分享按钮', /button class="share"[^>]*>分享链接<\/button>/i.test(html));
ck('复制分享链接函数存在', /async function copyShareLink\(code\)/.test(html));
ck('生成固定单次使用', /p_max_uses:mu/.test(html) && /,mu=1;/.test(html));

// 2) vm 运行脚本，模拟云端与 DOM
const m = html.match(/<script>([\s\S]*?)<\/script>/);
let code = m[1].replace(/init\(\)\.catch\([\s\S]*?\);/, '');
code = code.replace(/let cloud=null,pending=null,isAdmin=false,loginMethod='password';/, '');
code = code.replace(/let pwdMap=\{\};/, '');
code = code.replace(/let confirmResolve=null;/, '');

const els = {};
function mkEl(id) {
  return els[id] || (els[id] = {
    id, innerHTML: '', textContent: '', disabled: false, style: {}, value: '',
    onclick: null, className: '', addEventListener() {}
  });
}
global.document = {
  getElementById: mkEl,
  createElement: () => ({ set src(v) {}, onload: null, onerror: null }),
  head: { appendChild() {} }
};
global.window = { __myUid: 'U1' };
global.setInterval = () => 0;
global.WorkBuddyCloud = null;
global.__rpc = [];
global.__rpcArgs = [];
global.__copied = '';
global.location = { href: 'https://skincare-selection-tool.app.workbuddy.host/admin.html?sharecode=CMNEES6IX4' };
global.navigator = { clipboard: { writeText: async t => { global.__copied = t; } } };
const ctx = vm.createContext(global);
vm.runInContext(`cloud={database:{rpc:async(name,p)=>{
  globalThis.__rpc.push(name);
  globalThis.__rpcArgs.push({name,p});
  if(name==='admin_users_pwd_status') return {data:{U1:true,U2:false}};
  if(name==='admin_delete_unused_invites') return {data:3};
  if(name==='admin_create_invite') return {data:'SK-NEW-001'};
  return {data:null};
},from:()=>({select:()=>({order:async()=>({data:[]})})})}};`, ctx);
vm.runInContext(code, ctx);
vm.runInContext(`Object.defineProperty(globalThis,'navigator',{value:{clipboard:{writeText:async t=>{globalThis.__copied=t}}},configurable:true,writable:true});`, ctx);

(async () => {
  // 邀请码：未使用统计与按钮状态
  const invites = [
    { code: 'A', role: 'user', used_count: 0, max_uses: 1, active: true, note: '' },
    { code: 'B', role: 'admin', used_count: 1, max_uses: 1, active: true, note: '' }
  ];
  vm.runInContext(`globalThis.renderInvites(${JSON.stringify(invites)})`, ctx);
  ck('未使用计数提示', mkEl('delHint').textContent === '当前未使用：1 个');
  ck('有未使用时按钮可用', mkEl('delUnused').disabled === false);
  vm.runInContext(`globalThis.renderInvites([${JSON.stringify(invites[1])}])`, ctx);
  ck('无未使用时按钮禁用', mkEl('delUnused').disabled === true);

  // 用户：邀请码渲染（含历史推断标注）
  vm.runInContext(`globalThis.renderUsers([${JSON.stringify({ uid: 'U1', phone: '138', role: 'admin', status: 'active', used_code: 'SK-ADMIN-2026', code_inferred: true })},${JSON.stringify({ uid: 'U2', phone: '139', role: 'user', status: 'active', used_code: 'SK-USER-001', code_inferred: false })}])`, ctx);
  const uh = mkEl('userBody').innerHTML;
  ck('邀请码与推断标注渲染', uh.includes('SK-ADMIN-2026') && uh.includes('推断') && uh.includes('SK-USER-001'));

  // 确认弹窗：点确定 -> 执行删除
  global.__rpc = [];
  const pending = vm.runInContext('globalThis.deleteUnused()', ctx);
  ck('弹窗显示', mkEl('confirmMask').style.display === 'flex');
  ck('弹窗提示文案', mkEl('confirmText').textContent.includes('删除所有未使用'));
  vm.runInContext('globalThis.closeConfirm(true)', ctx);
  await pending;
  ck('确定后调用rpc', global.__rpc.includes('admin_delete_unused_invites'));
  ck('删除成功提示', mkEl('pmsg').textContent.includes('已删除 3 个'));
  ck('弹窗关闭', mkEl('confirmMask').style.display === 'none');

  // 点取消 -> 不执行删除
  global.__rpc = [];
  const pending2 = vm.runInContext('globalThis.deleteUnused()', ctx);
  vm.runInContext('globalThis.closeConfirm(false)', ctx);
  await pending2;
  ck('取消不调用rpc', !global.__rpc.includes('admin_delete_unused_invites'));

  // 生成邀请码 -> 固定单次 + 展示分享链接
  global.__rpcArgs = [];
  mkEl('role').value = 'user'; mkEl('note').value = '发给测试用户';
  await vm.runInContext('globalThis.gen()', ctx);
  const ca = global.__rpcArgs.find(x => x.name === 'admin_create_invite');
  ck('生成邀请码固定单次使用', !!ca && ca.p.p_max_uses === 1 && ca.p.p_role === 'user');
  ck('生成结果显示分享框', mkEl('shareBox').style.display === '');
  const sl = mkEl('shareLink').value;
  ck('分享链接指向注册页', /index\.html/.test(sl) && !/admin\.html/.test(sl));
  ck('分享链接保留 sharecode', /sharecode=CMNEES6IX4/.test(sl));
  ck('分享链接带 invite 参数', /[?&]invite=SK-NEW-001/.test(sl));
  ck('分享框显示邀请码', mkEl('shareCode').textContent === 'SK-NEW-001');
  ck('生成提示注明单次使用', /单次使用/.test(mkEl('genResult').textContent));

  // 列表复制分享链接
  global.__copied = '';
  await vm.runInContext('globalThis.copyShareLink("SK-LIST-002")', ctx);
  const copied = vm.runInContext('globalThis.__copied', ctx);
  ck('列表复制的链接带指定邀请码', /[?&]invite=SK-LIST-002/.test(copied));
  ck('复制成功提示', /分享链接已复制/.test(mkEl('pmsg').textContent));

  console.log('\n通过 ' + pass + '/' + total);
  process.exit(pass === total ? 0 : 1);
})();
