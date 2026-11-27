# -*- coding: utf-8 -*-
"""把 V15 看板改造成登录门禁版：数据加密内嵌，密钥存云端，登录后解密。"""
import re, json, io

ROOT = 'C:/Users/cg003/WorkBuddy/2026-11-23-13-36-46/'
src = open(ROOT + 'overseas-selection-v15.html', encoding='utf-8').read()
blob_b64 = open(ROOT + 'data/_blob.b64', encoding='utf-8').read().strip()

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
#authGate{position:fixed;inset:0;z-index:9999;background:rgba(8,12,20,.96);display:flex;align-items:center;justify-content:center}
#authGate.hidden{display:none}
.authbox{width:min(420px,92vw);background:#111827;border:1px solid #243044;border-radius:14px;padding:26px 24px;box-shadow:0 20px 60px rgba(0,0,0,.5)}
.authbox h1{font-size:19px;margin:0 0 6px;color:#e5e7eb}
.authbox .sub{font-size:12px;color:#9ca3af;margin-bottom:20px;line-height:1.6}
.authbox label{display:block;font-size:12px;color:#cbd5e1;margin:12px 0 5px}
.authbox input{width:100%;box-sizing:border-box;background:#0b1220;border:1px solid #334155;color:#e5e7eb;border-radius:8px;padding:10px 12px;font-size:14px;outline:none}
.authbox input:focus{border-color:#60a5fa}
.authbox button{width:100%;margin-top:16px;background:#2563eb;color:#fff;border:0;border-radius:8px;padding:11px;font-size:14px;font-weight:600;cursor:pointer}
.authbox button:disabled{opacity:.5;cursor:not-allowed}
.authbox .linkbtn{background:transparent;color:#93c5fd;padding:6px;margin-top:8px;font-weight:400}
.authbox .msg{font-size:12px;margin-top:10px;min-height:16px;color:#fca5a5}
.authbox .msg.ok{color:#86efac}
.authbox .tabs{display:flex;gap:8px;margin-bottom:4px}
.authbox .tabs button{margin:0;background:#1e293b;color:#94a3b8;padding:8px;font-size:13px}
.authbox .tabs button.on{background:#2563eb;color:#fff}
.authbox .code-row{display:flex;gap:8px}
.authbox .code-row input{flex:1}
.authbox .code-row button{width:auto;margin:0;white-space:nowrap;padding:0 12px;background:#334155;font-size:12px}
#appRoot.blurred{filter:blur(8px);pointer-events:none;user-select:none}
"""
src2 = src2.replace('</style>', login_css + '\n</style>', 1)

# ---------- 3. 注入登录 UI DOM（body 开始处）----------
auth_html = """
<div id="authGate">
  <div class="authbox">
    <h1>跨境护肤品开品系统</h1>
    <div class="sub">本看板含专有选品数据，请登录后查看。<br>注册需邀请码，注册时请设置密码。</div>
    <div class="tabs">
      <button id="tabLogin" class="on" type="button">登录</button>
      <button id="tabSignup" type="button">注册（需邀请码）</button>
    </div>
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
    <button id="authLogout" class="linkbtn" type="button" style="display:none">退出登录</button>
    <div class="msg" id="authMsg"></div>
  </div>
</div>
"""
src2 = src2.replace('<body>', '<body>' + auth_html, 1)
# 把原主体内容（<div class="wrap">... 到 <script> 前）包进 appRoot 以便登录时模糊
wrap_start = src2.find('<div class="wrap">', src2.find(auth_html))
script_pos = src2.find('<script>', wrap_start)
assert wrap_start > 0 and script_pos > wrap_start, '未找到主体内容边界'
src2 = src2[:wrap_start] + '<div id="appRoot">' + src2[wrap_start:script_pos] + '</div>\n' + src2[script_pos:]

# ---------- 4. 注入 SDK + 鉴权 + 解密逻辑（script 开头）----------
auth_js = r"""
// ==== 云端鉴权与数据解密 ====
const CDN_URL='https://cdn.jsdelivr.net/npm/@tencent-ai/workbuddy-cloud-sdk@dev/lib/index.global.js';
let cloud=null, session=null, authMode='login', loginMethod='password', pendingOtp=null, pendingSignup=null;

function authMsg(t,ok){const e=document.getElementById('authMsg');if(e){e.textContent=t||'';e.className='msg'+(ok?' ok':'');}}
function showGate(show){const g=document.getElementById('authGate');const r=document.getElementById('appRoot');if(g)g.className=show?'':'hidden';if(r)r.className=show?'blurred':'';}
function setAuthMode(m){
  authMode=m;
  const tl=document.getElementById('tabLogin'),ts=document.getElementById('tabSignup'),lf=document.getElementById('loginFields'),sf=document.getElementById('signupFields'),su=document.getElementById('authSubmit');
  if(tl)tl.className=m==='login'?'on':'';
  if(ts)ts.className=m==='signup'?'on':'';
  if(lf)lf.style.display=m==='login'?'':'none';
  if(sf)sf.style.display=m==='signup'?'':'none';
  if(su)su.textContent=m==='login'?'登录':'注册';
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

async function decryptData(keyHex){
  const kb=new Uint8Array(keyHex.match(/../g).map(x=>parseInt(x,16)));
  const ck=await crypto.subtle.importKey('raw',kb,{name:'AES-GCM'},false,['decrypt']);
  const blob=await b64ToBytes(__CIPHER__);
  const iv=blob.slice(0,12), tag=blob.slice(12,28), enc=blob.slice(28);
  const combined=new Uint8Array(enc.length+tag.length);
  combined.set(enc,0);combined.set(tag,enc.length);
  const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv:iv,tagLength:128},ck,combined);
  return JSON.parse(new TextDecoder().decode(plain));
}

async function loadDataAndRender(){
  const {data:sec,error:se}=await cloud.database.from('app_data').select('payload').eq('key','secret').single();
  if(se||!sec)throw new Error('无法读取解密密钥，请确认权限');
  const payload=await decryptData(sec.payload.k);
  DATA=payload.DATA;ORDER=payload.ORDER;LABEL=payload.LABEL;
  showGate(false);
  renderStats();pfRenderInputs();pfBindButtons();bindFoldHeads();render();
}

async function restoreSession(){
  const {data:s,error:e}=await cloud.auth.getSession();
  if(!e&&s){session=s;await loadDataAndRender();return true;}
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
  return true;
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
  const t1=document.getElementById('tabLogin'),t2=document.getElementById('tabSignup');
  if(t1)t1.onclick=()=>setAuthMode('login');
  if(t2)t2.onclick=()=>setAuthMode('signup');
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

async function bootstrap(){
  try{
    await initCloud();bindAuth();
    const ok=await restoreSession();
    if(!ok){showGate(true);authMsg('');}
    else{document.getElementById('authLogout').style.display='';}
  }catch(err){
    showGate(true);authMsg('初始化失败：'+(err.message||'网络错误'));
  }
}
"""
# 插到 script 开头（<script> 之后）
src2 = src2.replace('<script>', '<script>\n' + auth_js, 1)

# ---------- 5. 让 pfDefault 在 ORDER 尚未解密时容错 ----------
old_default = "function pfDefault(){\n  const specs=ORDER.map(c=>newSpec(c));"
new_default = "function pfDefault(){\n  const specs=(ORDER||[]).map(c=>newSpec(c));"
assert old_default in src2, '未找到 pfDefault'
src2 = src2.replace(old_default, new_default, 1)

# ---------- 6. 数据加载后重新初始化 PF（品类档已移除，无需 DEMAND_RANK）----------
old_load = "  DATA=payload.DATA;ORDER=payload.ORDER;LABEL=payload.LABEL;\n  showGate(false);"
new_load = ("  DATA=payload.DATA;ORDER=payload.ORDER;LABEL=payload.LABEL;\n"
            "  PF=pfLoad();\n"
            "  showGate(false);")
assert old_load in src2, '未找到 loadDataAndRender 数据赋值'
src2 = src2.replace(old_load, new_load, 1)

# ---------- 7. 替换初始化调用行（替换最后一次出现，避开 auth_js 内的字符串）----------
old_init = "renderStats();pfRenderInputs();pfBindButtons();bindFoldHeads();render();"
pos = src2.rfind(old_init)
assert pos > 0, '未找到初始化调用'
src2 = src2[:pos] + "bootstrap();" + src2[pos+len(old_init):]

open(ROOT + 'publish/index.html', 'w', encoding='utf-8').write(src2)
print('生成 publish/index.html 成功')
print('大小', len(src2), '字符')
print('明文 DATA 残留:', 'const DATA = {"depilatory"' in src2)
print('密文常量存在:', '__CIPHER__' in src2)
print('bootstrap 调用:', 'bootstrap();' in src2)
