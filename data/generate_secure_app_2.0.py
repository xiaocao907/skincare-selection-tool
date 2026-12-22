# -*- coding: utf-8 -*-
"""把 V15 看板改造成登录门禁版：数据加密内嵌，密钥存云端，登录后解密。"""
import re, json, io, os
from pathlib import Path

ROOT = str(Path(__file__).resolve().parent.parent) + '/'
src = open(ROOT + 'overseas-selection-2.0.html', encoding='utf-8').read()  # 含 1.4 前端改动
# 仓库按版本保留规则只带 _blob_1.4.b64；本地另有 _blob_all_formal_20261201.b64（同哈希）。
# 两者内容一致，优先读仓库版本文件名，保证从仓库导出也能独立重建发布页。
_blob_path = ROOT + 'data/_blob_2.0.b64'
if not os.path.exists(_blob_path):
    _blob_path = ROOT + 'data/_blob_2.0.b64'
blob_b64 = open(_blob_path, encoding='utf-8').read().strip()

PUBLIC_CONFIG = {
    "endpoint": "https://skincare-selection-tool.app.workbuddy.host",
    "oauthRelayBaseUrl": "https://www.workbuddy.cn/v2/as/genie-baas/oauth",
    "publishableKey": "wbpk_OK1pOKZQpnYkB2ReDizUks_97l8QGu0k5Ltz36MfC6CZVC6HSHvSmI0",
}

# ---------- 1. 替换内嵌明文数据为密文常量 ----------
# 原第254-256行：const DATA = {...}; const ORDER = [...]; const LABEL = {...};
pat = re.compile(r'const DATA = \{.*?\};\nconst ORDER = \[.*?\];\nconst LABEL = \{.*?\};', re.S)
assert pat.search(src), '未找到内嵌数据块'
secure_block = (
    "const __CIPHER__ = '" + blob_b64 + "';\n"
    "let DATA = null, ORDER = null, LABEL = null;\n"
    "const PUB = " + json.dumps(PUBLIC_CONFIG, ensure_ascii=False) + ";"
)
src2 = pat.sub(secure_block, src)

# ---------- 2. 注入登录 UI 的 CSS ----------
login_css = """
/* ==== 登录门禁 ==== */
#authGate{position:fixed;inset:0;z-index:9999;background:rgba(241,245,249,.95);backdrop-filter:blur(6px);display:flex;align-items:center;justify-content:center}
#authGate.hidden{display:none}
#authChecking{position:fixed;inset:0;z-index:10000;background:#f4f6f9;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:14px;color:#57606e;font-size:13px}
#authChecking.hidden{display:none}
/* ==== 窄屏提示：看板按桌面版排版，窄屏仅提示建议电脑端，不改布局 ==== */
#narrowTip{display:none;position:sticky;top:0;z-index:9998;background:#fff7e6;border-bottom:1px solid #ffd591;color:#8a6100;padding:9px 14px;font-size:13px;line-height:1.5;text-align:center}
@media (max-width:820px){#narrowTip{display:block}}
.spin{width:26px;height:26px;border:3px solid #dfe4ec;border-top-color:#1f5fd6;border-radius:50%;animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.authbox{width:min(420px,92vw);background:#ffffff;border:1px solid #dfe4ec;border-radius:14px;padding:26px 24px;box-shadow:0 20px 60px rgba(15,23,42,.14)}
.authbox h1{font-size:19px;margin:0 0 6px;color:#1f2733}
.authbox .sub{font-size:12px;color:#57606e;margin-bottom:20px;line-height:1.6}
.authbox label{display:block;font-size:12px;color:#374151;margin:12px 0 5px}
.authbox input{width:100%;box-sizing:border-box;background:#ffffff;border:1px solid #cfd8e6;color:#1f2733;border-radius:8px;padding:10px 12px;font-size:14px;outline:none}
.authbox input:focus{border-color:#1f5fd6}
.authbox button{width:100%;margin-top:16px;background:#1f5fd6;color:#fff;border:0;border-radius:8px;padding:11px;font-size:14px;font-weight:600;cursor:pointer}
.authbox button:disabled{opacity:.5;cursor:not-allowed}
.authbox .linkbtn{background:transparent;color:#1f5fd6;padding:6px;margin-top:8px;font-weight:400}
.authbox .msg{font-size:12px;margin-top:10px;min-height:16px;color:#d92d20}
.authbox .msg.ok{color:#087443}
.authbox .switchmode{display:block;width:100%;text-align:center;margin:10px 0 4px;background:transparent;color:#1f5fd6;padding:6px;font-size:12.5px;font-weight:400}
.authbox .switchmode:hover{text-decoration:underline}
.authbox .code-row{display:flex;gap:8px}
.authbox .code-row input{flex:1}
.authbox .code-row button{width:auto;margin:0;white-space:nowrap;padding:0 12px;background:#eef1f5;color:#374151;font-size:12px}
#appRoot.blurred{filter:blur(8px);pointer-events:none;user-select:none}
/* ==== 账号管理头像 ==== */
.acctWrap{position:fixed;top:16px;right:22px;z-index:500}
.acctBtn{width:38px;height:38px;border-radius:50%;background:#ffffff;border:1px solid #dfe4ec;box-shadow:0 2px 8px rgba(15,23,42,.10);display:flex;align-items:center;justify-content:center;cursor:pointer;transition:.15s;padding:0}
.acctBtn:hover{border-color:#1f5fd6;box-shadow:0 3px 12px rgba(31,95,214,.18)}
.acctBtn svg{width:20px;height:20px;fill:#57606e}
.acctBtn:hover svg{fill:#1f5fd6}
.acctMenu{position:absolute;top:46px;right:0;width:210px;background:#ffffff;border:1px solid #dfe4ec;border-radius:10px;box-shadow:0 12px 32px rgba(15,23,42,.16);padding:6px;display:none}
.acctMenu.open{display:block}
.acctPhone{padding:9px 10px;font-size:12px;color:#1f2733;border-bottom:1px solid #eef1f5;margin-bottom:4px;line-height:1.5}
.acctPhone .lbl{display:block;color:#8b95a5;font-size:10.5px;margin-bottom:2px}
.acctPhone .val{font-weight:600;font-variant-numeric:tabular-nums;word-break:break-all}
.acctItem{display:block;width:100%;text-align:left;background:transparent;border:0;color:#374151;padding:9px 10px;border-radius:7px;font-size:12.5px;cursor:pointer;margin:0}
.acctItem:hover{background:#f0f3f8;color:#1f5fd6}

.acctDivider{height:1px;background:#eef1f5;margin:4px 0}
.acctMask{position:fixed;inset:0;z-index:998;display:none}
.acctDlg{position:fixed;inset:0;z-index:999;background:rgba(15,23,42,.42);display:none;align-items:center;justify-content:center}
.acctDlg.open{display:flex}
.acctDlg .box{width:min(400px,92vw);background:#ffffff;border:1px solid #dfe4ec;border-radius:14px;padding:22px 22px 20px;box-shadow:0 20px 60px rgba(15,23,42,.2)}
.acctDlg h3{margin:0 0 4px;font-size:16px;color:#1f2733}
.acctDlg .dsub{font-size:12px;color:#57606e;margin-bottom:16px;line-height:1.6}
.acctDlg label{display:block;font-size:12px;color:#374151;margin:12px 0 5px}
.acctDlg input{width:100%;box-sizing:border-box;background:#ffffff;border:1px solid #cfd8e6;color:#1f2733;border-radius:8px;padding:10px 12px;font-size:14px;outline:none}
.acctDlg input:focus{border-color:#1f5fd6}
.acctDlg .row{display:flex;gap:10px;margin-top:18px}
.acctDlg .row button{flex:1;margin:0;padding:10px;font-size:13px}
.acctDlg button.primary{background:#1f5fd6;color:#fff;border:0;border-radius:8px;cursor:pointer;font-weight:600}
.acctDlg button.primary:disabled{opacity:.5;cursor:not-allowed}
.acctDlg button.cancel{background:#eef1f5;color:#374151;border:0;border-radius:8px;cursor:pointer}
.acctDlg .msg{font-size:12px;margin-top:10px;min-height:16px;color:#d92d20}
.acctDlg .msg.ok{color:#087443}
.acctDlg .code-row{display:flex;gap:8px;align-items:flex-end}
.acctDlg .code-row input{flex:1}
.acctDlg .code-row button{width:auto;white-space:nowrap;background:#eef1f5;color:#374151;border:0;border-radius:8px;padding:10px 12px;font-size:12px;cursor:pointer;margin:0}
"""
src2 = src2.replace('</style>', login_css + '\n</style>', 1)

# ---------- 3. 注入登录 UI DOM（body 开始处）----------
auth_html = """
<div id="narrowTip">当前屏幕较窄，看板按桌面版排版后整体缩小。为便于查看选品数据，建议使用电脑端打开。</div>
<div id="authChecking"><div class="spin"></div><div id="authCheckingText">正在验证登录状态…</div></div>
<div id="authGate" class="hidden">
  <div class="authbox">
    <h1>跨境护肤品开品系统</h1>
    <div class="sub">本看板含专有选品数据，请登录后查看。<br>注册需邀请码，注册时请设置密码。</div>
    <label>手机号</label>
    <input id="authPhone" type="tel" inputmode="numeric" pattern="[0-9]*" placeholder="11 位手机号" maxlength="11">

    <div id="loginFields">
      <div id="pwdField">
        <label>密码</label>
        <input id="authPassword" type="password" placeholder="登录密码" autocomplete="current-password">
      </div>
      <div id="otpFields" style="display:none">
        <label>验证码</label>
        <div class="code-row">
          <input id="authCode" type="text" inputmode="numeric" pattern="[0-9]*" placeholder="6 位验证码" maxlength="6">
          <button id="sendCode" type="button">获取验证码</button>
        </div>
      </div>
      <button id="switchLoginMethod" class="linkbtn" type="button">用验证码登录</button>
    </div>

    <div id="signupFields" style="display:none">
      <label>邀请码</label>
      <input id="authInvite" type="text" placeholder="请输入邀请码" autocomplete="off">
      <label>验证码</label>
      <div class="code-row">
        <input id="signupCode" type="text" inputmode="numeric" pattern="[0-9]*" placeholder="6 位验证码" maxlength="6">
        <button id="sendSignupCode" type="button">获取验证码</button>
      </div>
      <label>设置密码（至少 6 位）</label>
      <input id="authNewPassword" type="password" placeholder="设置登录密码" autocomplete="new-password">
    </div>

    <button id="authSubmit" type="button">登录</button>
    <button id="authToggle" class="switchmode" type="button">还没有账号？注册账号</button>
    <button id="authLogout" class="linkbtn" type="button" style="display:none">退出登录</button>
    <div class="msg" id="authMsg"></div>
  </div>
</div>
<div class="acctWrap" id="acctWrap" style="display:none">
  <button class="acctBtn" id="acctBtn" type="button" title="账号管理" aria-label="账号管理">
    <svg viewBox="0 0 24 24"><path d="M12 12c2.7 0 4.9-2.2 4.9-4.9S14.7 2.2 12 2.2 7.1 4.4 7.1 7.1 9.3 12 12 12zm0 2.2c-3.3 0-9.8 1.7-9.8 4.9v2.7h19.6v-2.7c0-3.2-6.5-4.9-9.8-4.9z"/></svg>
  </button>
  <div class="acctMenu" id="acctMenu">
    <div class="acctPhone"><span class="lbl">当前账号</span><span class="val" id="acctPhoneVal">—</span></div>
    <button class="acctItem" id="acctForgotPwd" type="button">修改密码 / 忘记密码</button>
    <div class="acctDivider"></div>
    <button class="acctItem" id="acctLogout" type="button">退出登录</button>
  </div>
</div>
<div class="acctDlg" id="acctDlgForgot">
  <div class="box">
    <h3>修改密码 / 忘记密码</h3>
    <div class="dsub">当前账号手机号将收到验证码，验证后可直接设置新密码（适用于忘记原密码）。</div>
    <label>手机号</label>
    <div class="code-row"><input id="fpPhone" type="tel" inputmode="numeric" pattern="[0-9]*" maxlength="11" placeholder="当前账号手机号"><button id="fpSend" type="button">获取验证码</button></div>
    <label>验证码</label>
    <input id="fpCode" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="6" placeholder="6 位验证码">
    <label>新密码</label>
    <input id="fpNew" type="password" autocomplete="new-password" placeholder="至少 6 位">
    <div class="msg" id="fpMsg"></div>
    <div class="row"><button class="cancel" id="fpCancel" type="button">取消</button><button class="primary" id="fpSubmit" type="button">确认重置</button></div>
  </div>
</div>
"""
src2 = src2.replace('<body>', '<body>' + auth_html, 1)
# 把原主体内容（<div class="wrap">... 到 <script> 前）包进 appRoot 以便登录时模糊
wrap_start = src2.find('<div class="wrap">', src2.find(auth_html))
script_pos = src2.find('<script>', wrap_start)
assert wrap_start > 0 and script_pos > wrap_start, '未找到主体内容边界'
src2 = src2[:wrap_start] + '<div id="appRoot" style="display:none">' + src2[wrap_start:script_pos] + '</div>\n' + src2[script_pos:]

# ---------- 4. 注入 SDK + 鉴权 + 解密逻辑（script 开头）----------
auth_js = r"""
// ==== 云端鉴权与数据解密 ====
const CDN_URL='https://cdn.jsdelivr.net/npm/@tencent-ai/workbuddy-cloud-sdk@dev/lib/index.global.js';
let cloud=null, session=null, authMode='login', loginMethod='password', pendingOtp=null, pendingSignup=null;

// ==== 首屏加载提示：验证耗时过长时给出可感知反馈与重试入口（不改单文件架构）====
let _authSlowTimers=[];
function startAuthSlowHint(){
  if(typeof setTimeout!=='function'||typeof clearTimeout!=='function')return; // 测试沙箱无定时器，跳过
  _authSlowTimers.forEach(clearTimeout);_authSlowTimers=[];
  const txt=document.getElementById('authCheckingText');
  _authSlowTimers.push(setTimeout(()=>{if(txt)txt.textContent='仍在验证登录状态，网络较慢请稍候…';},5000));
  _authSlowTimers.push(setTimeout(()=>{
    if(txt)txt.textContent='加载时间较长，可能是网络或云端服务响应慢。';
    let box=document.getElementById('authRetryBox');
    if(!box){box=document.createElement('div');box.id='authRetryBox';box.style.cssText='margin-top:6px;display:flex;flex-direction:column;align-items:center;gap:8px';
      const b=document.createElement('button');b.textContent='刷新重试';b.style.cssText='background:#1f5fd6;color:#fff;border:0;border-radius:8px;padding:8px 18px;font-size:13px;cursor:pointer';b.onclick=()=>location.reload();
      box.appendChild(b);const c=document.getElementById('authChecking');if(c)c.appendChild(box);}
  },12000));
}
function stopAuthSlowHint(){if(typeof clearTimeout!=='function')return;_authSlowTimers.forEach(clearTimeout);_authSlowTimers=[];}

function authMsg(t,ok){const e=document.getElementById('authMsg');if(e){e.textContent=t||'';e.className='msg'+(ok?' ok':'');}}
function showGate(show){stopAuthSlowHint();const g=document.getElementById('authGate');const r=document.getElementById('appRoot');const c=document.getElementById('authChecking');if(g)g.className=show?'':'hidden';if(r){r.className=show?'blurred':'';r.style.display='';}if(c)c.className='hidden';}
function setAuthMode(m){
  authMode=m;
  const tg=document.getElementById('authToggle'),lf=document.getElementById('loginFields'),sf=document.getElementById('signupFields'),su=document.getElementById('authSubmit');
  if(tg)tg.textContent=m==='login'?'还没有账号？注册账号':'已有账号？返回登录';
  if(lf)lf.style.display=m==='login'?'':'none';
  if(sf)sf.style.display=m==='signup'?'':'none';
  if(su)su.textContent=m==='login'?'登录':'注册账号';
  authMsg('');
}
function setLoginMethod(mm){
  loginMethod=mm;
  const pf=document.getElementById('pwdField'),of=document.getElementById('otpFields'),sw=document.getElementById('switchLoginMethod');
  if(pf)pf.style.display=mm==='password'?'':'none';
  if(of)of.style.display=mm==='otp'?'':'none';
  if(sw)sw.textContent=mm==='password'?'用验证码登录':'用密码登录';
  authMsg('');
}
function validPhone(p){return /^1\d{10}$/.test(p);}
function validPwd(p){return typeof p==='string'&&p.length>=6;}
function inviteReason(r){return ({no_session:'登录状态未就绪，请重试',not_found:'邀请码不存在',disabled:'邀请码已停用',used:'邀请码已使用完'})[r]||('注册失败（'+r+'）');}

// 分享注册链接：?invite=CODE（兼容 code / invitecode）打开即切到注册页并自动填码
function inviteFromUrl(){
  try{
    const q=new URLSearchParams(location.search);
    return String(q.get('invite')||q.get('code')||q.get('invitecode')||'').trim().toUpperCase();
  }catch(_){return '';}
}
function applyInviteFromUrl(){
  const code=inviteFromUrl();
  if(!code)return;
  setAuthMode('signup');
  const el=document.getElementById('authInvite');
  if(el){
    el.value=code;el.readOnly=true;
    el.style.background='#f4f6f9';el.style.color='#57606e';
  }
  window.__inviteFromLink=code;
  authMsg('已通过分享链接自动填入邀请码 '+code+'，请填写手机号、设置密码并获取短信验证码完成注册',true);
}

async function initCloud(){
  await new Promise((resolve,reject)=>{
    if(window.WorkBuddyCloud)return resolve();
    const s=document.createElement('script');s.src=CDN_URL;
    s.onload=()=>window.WorkBuddyCloud?resolve():reject(new Error('SDK 加载失败'));
    s.onerror=()=>reject(new Error('SDK 加载失败，请检查网络'));
    document.head.appendChild(s);
  });
  cloud=window.WorkBuddyCloud.createWorkBuddyCloud({
    endpoint:PUB.endpoint,
    oauthRelayBaseUrl:PUB.oauthRelayBaseUrl,
    publishableKey:PUB.publishableKey
  });
}

async function b64ToBytes(b64){
  const bin=atob(b64);const out=new Uint8Array(bin.length);
  for(let i=0;i<bin.length;i++)out[i]=bin.charCodeAt(i);
  return out;
}

async function decryptData(keyHex,b64){
  const kb=new Uint8Array(keyHex.match(/../g).map(x=>parseInt(x,16)));
  const ck=await crypto.subtle.importKey('raw',kb,{name:'AES-GCM'},false,['decrypt']);
  const blob=await b64ToBytes(b64||__CIPHER__);
  const iv=blob.slice(0,12), tag=blob.slice(12,28), enc=blob.slice(28);
  const combined=new Uint8Array(enc.length+tag.length);
  combined.set(enc,0);combined.set(tag,enc.length);
  const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv:iv,tagLength:128},ck,combined);
  return JSON.parse(new TextDecoder().decode(plain));
}

async function loadDataAndRender(){
  const {data:sec,error:se}=await cloud.database.from('app_data').select('payload').eq('key','secret').single();
  if(se||!sec)throw new Error('无法读取解密密钥，请确认权限');
  const keyHex=sec.payload.k;
  let payload=null, usedCloud=false;
  // 优先读云端数据集（管理员导入后全局生效），无密文或解密失败则回退内嵌初始数据
  try{
    const {data:ds,error:de}=await cloud.database.from('app_data').select('payload').eq('key','dataset').single();
    if(!de&&ds&&ds.payload&&ds.payload.blob){
      try{payload=await decryptData(keyHex,ds.payload.blob);usedCloud=true;window.__dsVersion=ds.payload.version||0;window.__dsUpdated=ds.payload.updated_at||'';window.__dsSources=(ds.payload.sources)||null;window.__dsAsOf=ds.payload.asOf||'';}catch(_){}
    }
  }catch(_){}
  if(!payload)payload=await decryptData(keyHex);
  DATA=payload.DATA;ORDER=payload.ORDER;LABEL=payload.LABEL;
  window.__datasetInfo={version:(usedCloud&&window.__dsVersion)||0,usedCloud:usedCloud};
  showGate(false);
  renderStats();bindFoldHeads();render();
}

async function restoreSession(){
  const {data:s,error:e}=await cloud.auth.getSession();
  if(!e&&s){session=s;await loadDataAndRender();if(typeof acctFetchPhone==='function')acctFetchPhone();return true;}
  return false;
}

async function sendCode(){
  const isSignup=authMode==='signup';
  const phone=document.getElementById('authPhone').value.trim();
  if(!validPhone(phone)){authMsg('请输入正确的 11 位手机号');return;}
  const btn=document.getElementById(isSignup?'sendSignupCode':'sendCode');btn.disabled=true;authMsg('发送中…');
  try{
    const p={phone,mode:isSignup?'signup':'login'};
    if(isSignup){
      const inv=document.getElementById('authInvite').value.trim();
      if(!inv){authMsg('请先填写邀请码');btn.disabled=false;return;}
      const {data:chk,error:ce}=await cloud.database.rpc('check_invite',{p_code:inv});
      if(ce||!chk||!chk.valid){
        authMsg('邀请码不可用：'+({not_found:'邀请码不存在',disabled:'邀请码已停用',used:'邀请码已使用完'})[(chk&&chk.reason)||'']||'请核对后重试');btn.disabled=false;return;
      }
      p.invite=inv;
    }
    const sent=await cloud.auth.sendOtp({phone});
    if(sent.error){authMsg(sent.error.message||'验证码发送失败');btn.disabled=false;return;}
    p.verificationId=sent.data.verificationId;
    p.isExistingUser=sent.data.isExistingUser;
    if(isSignup&&sent.data.isExistingUser){pendingSignup=null;authMsg('该手机号已注册，请直接用密码或验证码登录；如需重设密码请联系管理员');btn.disabled=false;return;}
    if(isSignup)pendingSignup=p;else pendingOtp=p;
    authMsg('验证码已发送，请查收短信',true);
    let n=60;const t=setInterval(()=>{btn.textContent=n+'s 后重发';if(--n<=0){clearInterval(t);btn.disabled=false;btn.textContent='重新获取';}},1000);
  }catch(err){authMsg('发送失败：'+(err.message||'网络错误'));btn.disabled=false;}
}

async function afterAuth(r,isSignup,invite,phone){
  if(r.error){authMsg(r.error.message||'操作失败');return false;}
  session=r.data.session||r.data;
  if(isSignup){
    const c=await cloud.database.rpc('complete_signup',{p_code:invite,p_phone:phone});
    if(c.error||!c.data||!c.data.ok){
      authMsg(inviteReason((c.data&&c.data.reason)||(c.error&&c.error.message)||'unknown'));
      return false;
    }
  }
  if(typeof acctFetchPhone==='function')acctFetchPhone();
  syncAccountUI();
  return true;
}

// 登录态 UI 统一同步：表单登录与刷新恢复走同一条路径，避免只在一处显示账号入口
function syncAccountUI(){
  const al=document.getElementById('authLogout');if(al)al.style.display='';
  if(typeof initAccountMenu==='function')initAccountMenu();
  authMsg('');
}

async function submitAuth(){
  const phone=document.getElementById('authPhone').value.trim();
  const btn=document.getElementById('authSubmit');btn.disabled=true;
  try{
    if(authMode==='signup'){
      const pwdEl=document.getElementById('authNewPassword');
      const codeEl=document.getElementById('signupCode');
      const code=(codeEl?codeEl.value:'').trim(),pwd=pwdEl?pwdEl.value:'';
      if(!pendingSignup||pendingSignup.phone!==phone){authMsg('请先获取验证码');btn.disabled=false;return;}
      if(!/^\d{6}$/.test(code)){authMsg('请输入 6 位验证码');btn.disabled=false;return;}
      if(!validPwd(pwd)){authMsg('请设置至少 6 位的登录密码');btn.disabled=false;return;}
      authMsg('注册中…');
      // 带密码注册：把 password 传给 verifyOtp，由云端为账号设置密码
      const r=await cloud.auth.verifyOtp({
        phone:pendingSignup.phone,
        verificationId:pendingSignup.verificationId,
        isExistingUser:pendingSignup.isExistingUser,
        token:code,
        password:pwd
      });
      const ok=await afterAuth(r,true,pendingSignup.invite,phone);
      if(!ok){btn.disabled=false;return;}
      pendingSignup=null;
      await loadDataAndRender();
    }else if(loginMethod==='password'){
      const pwdEl=document.getElementById('authPassword');
      const pwd=pwdEl?pwdEl.value:'';
      if(!validPhone(phone)){authMsg('请输入正确的 11 位手机号');btn.disabled=false;return;}
      if(!pwd){authMsg('请输入登录密码');btn.disabled=false;return;}
      authMsg('登录中…');
      const r=await cloud.auth.signInWithPassword({phone,password:pwd});
      const ok=await afterAuth(r,false,null,phone);
      if(!ok){btn.disabled=false;return;}
      await loadDataAndRender();
    }else{
      const codeEl=document.getElementById('authCode');
      const code=(codeEl?codeEl.value:'').trim();
      if(!pendingOtp||pendingOtp.phone!==phone){authMsg('请先获取验证码');btn.disabled=false;return;}
      if(!/^\d{6}$/.test(code)){authMsg('请输入 6 位验证码');btn.disabled=false;return;}
      authMsg('验证中…');
      const r=await cloud.auth.verifyOtp({
        phone:pendingOtp.phone,
        verificationId:pendingOtp.verificationId,
        isExistingUser:pendingOtp.isExistingUser,
        token:code
      });
      const ok=await afterAuth(r,false,null,phone);
      if(!ok){btn.disabled=false;return;}
      pendingOtp=null;
      await loadDataAndRender();
    }
  }catch(err){authMsg('操作失败：'+(err.message||'网络错误'));btn.disabled=false;}
}

async function logout(){
  await cloud.auth.signOut();session=null;pendingOtp=null;pendingSignup=null;
  document.getElementById('authLogout').style.display='none';
  showGate(true);setAuthMode('login');setLoginMethod('password');authMsg('已退出登录',true);
}

function bindAuth(){
  const tg=document.getElementById('authToggle');
  if(tg)tg.onclick=()=>setAuthMode(authMode==='login'?'signup':'login');
  const sw=document.getElementById('switchLoginMethod');if(sw)sw.onclick=()=>setLoginMethod(loginMethod==='password'?'otp':'password');
  const sc=document.getElementById('sendCode');if(sc)sc.onclick=sendCode;
  const ss=document.getElementById('sendSignupCode');if(ss)ss.onclick=sendCode;
  const su=document.getElementById('authSubmit');if(su)su.onclick=submitAuth;
  const lo=document.getElementById('authLogout');if(lo)lo.onclick=logout;
  const ph=document.getElementById('authPhone');if(ph)ph.addEventListener('input',()=>authMsg(''));
  ['authPhone','authCode','signupCode'].forEach(id=>{
    const el=document.getElementById(id);if(!el)return;
    el.addEventListener('input',()=>{
      const raw=el.value, clean=raw.replace(/[^0-9]/g,'');
      if(clean!==raw){
        const p=el.selectionStart||0;
        const kept=raw.slice(0,p).replace(/[^0-9]/g,'').length;
        el.value=clean;
        try{el.setSelectionRange(kept,kept);}catch(_){}
      }
    });
  });
}


// ==== 账号管理头像模块 ====
function acctValidPwd(p){return typeof p==='string'&&p.length>=6;}
function acctNormalizePhone(p){let t=String(p||'').replace(/\D/g,'');if(t.startsWith('0086'))t=t.slice(4);else if(t.startsWith('86')&&t.length===13)t=t.slice(2);return /^1\d{10}$/.test(t)?('+86 '+t):null;}
function acctCurrentPhone(){
  try{
    const s=(typeof session!=='undefined'&&session)||null;
    if(s){const u=s.user||s;const raw=u.raw||{};
      const ph=u.phone||u.phone_number||(u.user_metadata&&u.user_metadata.phone)||raw.phone_number||raw.phone||(raw.user_metadata&&raw.user_metadata.phone)||'';
      if(ph)return String(ph).replace(/^\+?86\s*/,'').replace(/\D/g,'');
    }
  }catch(_){}
  try{if(window.__acctPhone)return String(window.__acctPhone).replace(/\D/g,'');}catch(_){}
  try{const p=document.getElementById('authPhone');if(p&&p.value)return p.value.replace(/\D/g,'');}catch(_){}
  return '';
}
// 用 getUser() 取权威手机号并缓存（getSession 的 user 不含 phone，只有 raw 可能带）
async function acctFetchPhone(){
  try{
    if(!cloud||typeof cloud.auth.getUser!=='function')return;
    const r=await cloud.auth.getUser();
    const u=(r&&r.data)||null;
    // 1) userMe 直接带 phone 时取之
    let ph=u&&(u.phone||u.phone_number||(u.raw&&(u.raw.phone_number||u.raw.phone)))||'';
    // 2) userMe 常不带 phone：用用户 id 按 uid 查 profiles 表取权威手机号
    if(!ph&&u){
      const uid=u.id||u.sub||(u.raw&&(u.raw.sub||u.raw.uid))||'';
      if(uid){
        const q=await cloud.database.from('profiles').select('phone').eq('uid',String(uid)).single();
        ph=(q&&!q.error&&q.data&&q.data.phone)||'';
      }
    }
    if(ph){window.__acctPhone=String(ph).replace(/^\+?86\s*/,'').replace(/\D/g,'');
      const v=document.getElementById('acctPhoneVal');if(v)v.textContent=window.__acctPhone;}
  }catch(_){} // 取不到时保留原值，不编造
}
function acctMsg(id,t,ok){const e=document.getElementById(id);if(e){e.textContent=t||'';e.className='msg'+(ok?' ok':'');}}
function acctDlg(id,open){const e=document.getElementById(id);if(e)e.classList.toggle('open',!!open);}
function acctToggleMenu(force){
  const m=document.getElementById('acctMenu');if(!m)return;
  const willOpen=force===undefined?!m.classList.contains('open'):!!force;
  m.classList.toggle('open',willOpen);
  if(willOpen){const ph=acctCurrentPhone();const v=document.getElementById('acctPhoneVal');if(v)v.textContent=ph||'已登录账号';if(typeof acctFetchPhone==='function')acctFetchPhone();}
}

function initAccountMenu(){
  const wrap=document.getElementById('acctWrap');if(!wrap)return;
  if(window.__acctMenuBound)return; // 避免重复绑定 document 点击与菜单事件
  window.__acctMenuBound=true;
  const btn=document.getElementById('acctBtn');
  if(btn)btn.onclick=(e)=>{e.stopPropagation();acctToggleMenu();};
  document.addEventListener('click',(e)=>{const m=document.getElementById('acctMenu'),w=document.getElementById('acctWrap');if(m&&w&&!w.contains(e.target))m.classList.remove('open');});

  const fpCancel=document.getElementById('fpCancel');if(fpCancel)fpCancel.onclick=()=>{acctDlg('acctDlgForgot',false);acctMsg('fpMsg','');};

  const fpSend=document.getElementById('fpSend');
  if(fpSend)fpSend.onclick=async()=>{
    const raw=document.getElementById('fpPhone').value.trim();
    if(!/^1\d{10}$/.test(raw)){acctMsg('fpMsg','请输入正确的 11 位手机号');return;}
    const norm=acctNormalizePhone(raw);if(!norm){acctMsg('fpMsg','手机号格式错误');return;}
    fpSend.disabled=true;acctMsg('fpMsg','验证码发送中…');
    try{
      // 底层 verification 接口：手机号 PASSWORD_RESET，已验证 is_user 可用
      const r=await cloud.auth.request('/v1/verification',{method:'POST',body:{phone_number:norm,usage:'PASSWORD_RESET',target:'USER'}});
      if(r&&r.error){acctMsg('fpMsg','发送失败：'+(r.error.message||'请稍后重试'));fpSend.disabled=false;return;}
      window.__fpVerifyId=(r.data&&r.data.verification_id)||'';
      if(!window.__fpVerifyId){acctMsg('fpMsg','发送失败：未获取到验证码');fpSend.disabled=false;return;}
      acctMsg('fpMsg','验证码已发送，请查收短信',true);
      let n=60;const t=setInterval(()=>{fpSend.textContent=n+'s 后重发';if(--n<=0){clearInterval(t);fpSend.disabled=false;fpSend.textContent='重新获取';}},1000);
    }catch(err){acctMsg('fpMsg','发送失败：'+(err.message||'网络错误'));fpSend.disabled=false;}
  };

  const fpSubmit=document.getElementById('fpSubmit');
  if(fpSubmit)fpSubmit.onclick=async()=>{
    const raw=document.getElementById('fpPhone').value.trim();
    const code=(document.getElementById('fpCode').value||'').trim();
    const newP=document.getElementById('fpNew').value;
    if(!/^1\d{10}$/.test(raw)){acctMsg('fpMsg','请输入正确的 11 位手机号');return;}
    if(!/^\d{6}$/.test(code)){acctMsg('fpMsg','请输入 6 位验证码');return;}
    if(!acctValidPwd(newP)){acctMsg('fpMsg','新密码至少 6 位');return;}
    if(!window.__fpVerifyId){acctMsg('fpMsg','请先获取验证码');return;}
    const norm=acctNormalizePhone(raw);if(!norm){acctMsg('fpMsg','手机号格式错误');return;}
    fpSubmit.disabled=true;acctMsg('fpMsg','正在重置…');
    try{
      // 1) 校验验证码，拿 verification_token
      const v=await cloud.auth.request('/v1/verification/verify',{method:'POST',body:{verification_id:window.__fpVerifyId,verification_code:code}});
      if(v&&v.error){acctMsg('fpMsg','验证码错误或已过期');fpSubmit.disabled=false;return;}
      const vtoken=(v.data&&v.data.verification_token)||'';
      if(!vtoken){acctMsg('fpMsg','验证失败，请重新获取验证码');fpSubmit.disabled=false;return;}
      // 2) 重置密码
      const rp=await cloud.auth.request('/v1/reset',{method:'POST',body:{phone_number:norm,new_password:newP,verification_token:vtoken}});
      if(rp&&rp.error){acctMsg('fpMsg','重置失败：'+(rp.error.message||'请重新获取验证码'));fpSubmit.disabled=false;return;}
      acctMsg('fpMsg','密码重置成功，请用新密码登录',true);
      document.getElementById('fpCode').value='';document.getElementById('fpNew').value='';window.__fpVerifyId='';
      setTimeout(()=>{acctDlg('acctDlgForgot',false);acctMsg('fpMsg','');if(typeof logout==='function')logout();},1500);
    }catch(err){acctMsg('fpMsg','重置失败：'+(err.message||'网络错误'));}
    fpSubmit.disabled=false;
  };

  const foPwd=document.getElementById('acctForgotPwd');if(foPwd)foPwd.onclick=()=>{acctToggleMenu(false);acctMsg('fpMsg','');const ph=acctCurrentPhone();const el=document.getElementById('fpPhone');if(el&&ph)el.value=ph;acctDlg('acctDlgForgot',true);};
  const lo=document.getElementById('acctLogout');if(lo)lo.onclick=()=>{acctToggleMenu(false);if(typeof logout==='function')logout();else if(typeof doLogout==='function')doLogout();};

  wrap.style.display='';
}

async function bootstrap(){
  startAuthSlowHint();
  try{
    await initCloud();bindAuth();
    const ok=await restoreSession();
    if(!ok){showGate(true);authMsg('');applyInviteFromUrl();}
    else{syncAccountUI();}
  }catch(err){
    showGate(true);authMsg('初始化失败：'+(err.message||'网络错误'));
  }
}
"""
# 插到 script 开头（<script> 之后）
src2 = src2.replace('<script>', '<script>\n' + auth_js, 1)

# ---------- 5/6. 规格表已移除，无需 pfDefault 容错与 PF 重新初始化 ----------

# ---------- 7. 替换初始化调用行（替换最后一次出现，避开 auth_js 内的字符串）----------
old_init = "renderStats();bindFoldHeads();render();"
pos = src2.rfind(old_init)
assert pos > 0, '未找到初始化调用'
src2 = src2[:pos] + "bootstrap();" + src2[pos+len(old_init):]

open(ROOT + 'publish/index-2.0.html', 'w', encoding='utf-8').write(src2)
print('生成 publish/index-2.0.html 成功')
print('大小', len(src2), '字符')
print('明文 DATA 残留:', 'const DATA = {"depilatory"' in src2)
print('密文常量存在:', '__CIPHER__' in src2)
print('bootstrap 调用:', 'bootstrap();' in src2)
