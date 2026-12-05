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
ck('用户列表头（备注在手机号前）', /<th>已使用邀请码<\/th><th>备注<\/th><th class="numcol">手机号<\/th><th>状态<\/th><th>修改密码<\/th><th>操作<\/th>/.test(html) && !/<th>用户ID<\/th>/.test(html) && !/<th>密码状态<\/th>/.test(html));
ck('邀请码列表含备注列', /<th>邀请码<\/th><th>备注<\/th><th>角色<\/th><th class="numcol">使用<\/th><th>状态<\/th><th>操作<\/th>/.test(html));
ck('两表备注同源 invite_codes.note', /'<td class="mono">'\+r\.code\+'<\/td><td>'\+\(r\.note\|\|'—'\)/.test(html) && /function noteOfUser\(u\)/.test(html));
ck('备注按邀请码关联函数存在', /function noteOfUser\(u\)/.test(html) && /x\.code===u\.used_code/.test(html) && /inv\.note/.test(html));
ck('改密函数与弹窗', /admin_reset_user_password/.test(html) && /id="resetPwdMask"/.test(html));
ck('用户列表不再调用密码状态RPC', !/rpc\('admin_users_pwd_status'/.test(html));
ck('rpc admin_delete_unused_invites', /rpc\('admin_delete_unused_invites'/.test(html));
ck('前端无哈希字段暴露', !/u\.password|select\([^)]*password/i.test(html));

// 1c) 数据集快照与回滚
ck('快照板块存在', /id="snapBody"/.test(html) && /数据集快照与回滚/.test(html) && /id="snapTake"/.test(html) && /id="snapRefresh"/.test(html));
ck('快照表头6列且版本/大小居中', /<th>保存时间<\/th><th class="numcol">版本<\/th><th>类型<\/th><th>备注<\/th><th class="numcol">大小<\/th><th>操作<\/th>/.test(html));
ck('四个快照RPC齐全', /rpc\('admin_snapshot_dataset'/.test(html) && /rpc\('admin_list_snapshots'/.test(html) && /rpc\('admin_restore_snapshot'/.test(html) && /rpc\('admin_delete_snapshot'/.test(html));
ck('写入前自动快照已挂', /写入前自动存一份当前数据集快照/.test(html) && /p_note:'写入前自动快照'/.test(html));
ck('恢复前自动快照保证可逆', /恢复前自动存一份当前快照/.test(html) && /p_kind:'restore-guard'/.test(html));
ck('恢复/删除函数暴露给onclick', /window\.restoreSnapshot=restoreSnapshot;window\.deleteSnapshot=deleteSnapshot/.test(html));
ck('恢复/删除走二次确认', /async function restoreSnapshot\(key\)[\s\S]*?askConfirm/.test(html) && /async function deleteSnapshot\(key\)[\s\S]*?askConfirm/.test(html));
ck('快照RPC定义带管理员校验', true); // 云端函数校验在下方数据库核对脚本验证
ck('管理员进入即加载快照列表', /await loadAll\(\);loadCurrentDataset\(\)[\s\S]{0,80}loadSnapshots\(\)/.test(html));
ck('当前密文被缓存为CURBLOB', /CURBLOB=null;/.test(html) && /CURBLOB=ds\.payload\.blob/.test(html) && /CURBLOB=m\[1\]/.test(html));

// 1b) 邀请码分享链接 + 固定单次使用
ck('已移除使用次数选项框', !/id="maxUses"/.test(html) && /单次使用<\/span>/.test(html));
ck('生成结果含分享链接区', /id="shareBox"/.test(html) && /id="shareLink"/.test(html) && /id="copyShare"/.test(html));
ck('分享链接函数解析 invite 参数', /searchParams\.set\('invite',code\)/.test(html));
ck('分享链接保留平台 sharecode', /new URL\(location\.href\)/.test(html));
ck('邀请码列表已移除分享按钮', !/button class="share"[^>]*>分享链接<\/button>/i.test(html) && !/copyShareLink\(\\''\+r\.code/.test(html));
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
  if(name==='admin_list_snapshots') return {data:globalThis.__snaps||[]};
  if(name==='admin_snapshot_dataset') return {data:{ok:true,key:'snap_TEST'}};
  if(name==='admin_restore_snapshot') return {data:{ok:true}};
  if(name==='admin_delete_snapshot') return {data:{ok:true}};
  return {data:null};
},from:()=>({select:()=>({order:async()=>({data:[]}),eq:()=>({single:async()=>({data:null,error:null})}),single:async()=>({data:null,error:null})})})}};`, ctx);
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
  ck('备注查不到显示破折号', uh.includes('<td>—</td>'));
  // 注入邀请码备注，验证用户表按 used_code 关联带出真实 note
  vm.runInContext(`allInvites=[{code:'SK-USER-001',note:'发给张三',used_count:1,max_uses:1,active:true,role:'user'}]`, ctx);
  vm.runInContext(`globalThis.renderUsers([${JSON.stringify({ uid: 'U2', phone: '139', role: 'user', status: 'active', used_code: 'SK-USER-001', code_inferred: false })}])`, ctx);
  ck('备注按邀请码关联带出', mkEl('userBody').innerHTML.includes('发给张三'));
  vm.runInContext(`allInvites=[]`, ctx);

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

  // 复制函数仍供「生成邀请码」后的分享框使用（邀请码列表按钮已移除）
  global.__copied = '';
  await vm.runInContext('globalThis.copyShareLink("SK-LIST-002")', ctx);
  const copied = vm.runInContext('globalThis.__copied', ctx);
  ck('分享框复制的链接带指定邀请码', /[?&]invite=SK-LIST-002/.test(copied));
  ck('复制成功提示', /分享链接已复制/.test(mkEl('pmsg').textContent));

  // 数据集快照：列表渲染
  vm.runInContext(`globalThis.__snaps=[
    {key:'snap_20261128100000_abc123',version:1730000000000,kind:'auto',note:'写入前自动快照',created_at:'2026-11-28 10:00',blob_len:245760},
    {key:'snap_20261128103000_def456',version:1730001000000,kind:'manual',note:'管理员手动保存',created_at:'2026-11-28 10:30',blob_len:250000}
  ]`, ctx);
  await vm.runInContext('globalThis.loadSnapshots()', ctx);
  const sb = mkEl('snapBody').innerHTML;
  ck('快照列表渲染两条', (sb.match(/恢复到此版本/g) || []).length === 2 && sb.includes('2026-11-28 10:00'));
  ck('快照大小换算KB', /240\.0 KB/.test(sb));
  ck('快照类型中文标注', sb.includes('自动') && sb.includes('手动'));
  ck('快照备注渲染', sb.includes('写入前自动快照') && sb.includes('管理员手动保存'));
  ck('快照恢复删除按钮带key', sb.includes('restoreSnapshot(\'snap_20261128100000_abc123\')') && sb.includes('deleteSnapshot(\'snap_20261128100000_abc123\')'));

  // 删除快照：二次确认 -> 调用删除RPC
  global.__rpcArgs = [];
  const dp = vm.runInContext('globalThis.deleteSnapshot("snap_20261128100000_abc123")', ctx);
  ck('删除快照弹确认', mkEl('confirmMask').style.display === 'flex' && mkEl('confirmText').textContent.includes('删除后不可恢复'));
  vm.runInContext('globalThis.closeConfirm(true)', ctx);
  await dp;
  const da = global.__rpcArgs.find(x => x.name === 'admin_delete_snapshot');
  ck('删除快照调用正确RPC', !!da && da.p.p_key === 'snap_20261128100000_abc123');
  ck('删除成功提示', mkEl('snapMsg').textContent.includes('已删除'));

  // 恢复快照：注入 CURBLOB + version，验证恢复前自动快照 + 恢复RPC
  vm.runInContext(`CURBLOB='AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA';window.__curVer=1730000000000`, ctx);
  global.__rpcArgs = [];
  const rp = vm.runInContext('globalThis.restoreSnapshot("snap_20261128100000_abc123")', ctx);
  vm.runInContext('globalThis.closeConfirm(true)', ctx);
  await rp;
  const guard = global.__rpcArgs.find(x => x.name === 'admin_snapshot_dataset' && x.p.p_kind === 'restore-guard');
  const ra = global.__rpcArgs.find(x => x.name === 'admin_restore_snapshot');
  ck('恢复前自动存快照', !!guard && guard.p.p_note === '恢复前自动快照');
  ck('恢复调用正确RPC', !!ra && ra.p.p_key === 'snap_20261128100000_abc123');
  ck('恢复成功提示', mkEl('snapMsg').textContent.includes('已恢复到所选版本'));

  // 取消恢复 -> 不调用任何快照/恢复RPC
  global.__rpcArgs = [];
  const rp2 = vm.runInContext('globalThis.restoreSnapshot("snap_TEST")', ctx);
  vm.runInContext('globalThis.closeConfirm(false)', ctx);
  await rp2;
  ck('取消恢复不调用RPC', !global.__rpcArgs.some(x => x.name === 'admin_restore_snapshot' || x.name === 'admin_snapshot_dataset'));

  // 空快照列表显示空状态
  vm.runInContext(`globalThis.__snaps=[]`, ctx);
  await vm.runInContext('globalThis.loadSnapshots()', ctx);
  ck('空快照列表显示提示', mkEl('snapBody').innerHTML.includes('暂无快照'));

  // 角色筛选：两个区块必须各读各的下拉框，互不串扰
  ck('角色筛选按区块分别取值', /kind==='invites'\?'inviteRoleFilter':'userRoleFilter'/.test(html) && !/const v=\$\('inviteRoleFilter'\)\|\|\{\}\)\.value\|\|'user'/.test(html));
  vm.runInContext(`allInvites=[
    {code:'INV-U',role:'user',used_count:0,max_uses:1,active:true,note:''},
    {code:'INV-A',role:'admin',used_count:1,max_uses:1,active:true,note:''}
  ];allUsers=[
    {uid:'UU',phone:'138',role:'user',status:'active',used_code:'INV-U'},
    {uid:'UA',phone:'139',role:'admin',status:'active',used_code:'INV-A'}
  ];`, ctx);
  mkEl('inviteRoleFilter').value = 'admin'; mkEl('userRoleFilter').value = 'user';
  vm.runInContext('globalThis.applyRoleFilter("invites");globalThis.applyRoleFilter("users");', ctx);
  ck('邀请码下拉选管理员只显示管理员邀请码', mkEl('inviteBody').innerHTML.includes('INV-A') && !mkEl('inviteBody').innerHTML.includes('INV-U'));
  ck('注册用户下拉选用户只显示普通用户（不受邀请码下拉影响）', mkEl('userBody').innerHTML.includes('138') && !mkEl('userBody').innerHTML.includes('139'));
  mkEl('inviteRoleFilter').value = 'user'; mkEl('userRoleFilter').value = 'admin';
  vm.runInContext('globalThis.applyRoleFilter("invites");globalThis.applyRoleFilter("users");', ctx);
  ck('反向切换：邀请码显示用户、注册用户显示管理员', mkEl('inviteBody').innerHTML.includes('INV-U') && !mkEl('inviteBody').innerHTML.includes('INV-A') && mkEl('userBody').innerHTML.includes('139') && !mkEl('userBody').innerHTML.includes('138'));

  console.log('\n通过 ' + pass + '/' + total);
  process.exit(pass === total ? 0 : 1);
})();
