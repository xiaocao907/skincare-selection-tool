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
const ctx = vm.createContext(global);
vm.runInContext(`cloud={database:{rpc:async(name)=>{
  globalThis.__rpc.push(name);
  if(name==='admin_users_pwd_status') return {data:{U1:true,U2:false}};
  if(name==='admin_delete_unused_invites') return {data:3};
  return {data:null};
},from:()=>({select:()=>({order:async()=>({data:[]})})})}};`, ctx);
vm.runInContext(code, ctx);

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

  console.log('\n通过 ' + pass + '/' + total);
  process.exit(pass === total ? 0 : 1);
})();
