// ============ 种草图文生成器（朋友圈单图/三图/九图） ============
// 依赖：window.RECOMMEND_PAYLOAD（推荐页数据）、window.PROMO_LOGO_MAP（logo 坐标）
// 纯前端：Canvas 绘制 + toDataURL + JSZip 打包，无后端、无 AI
var PROMO = (function(){
  'use strict';
  var FONT = '"Microsoft YaHei","PingFang SC","Hiragino Sans GB",sans-serif';
  var C = {navy:'#0f2c59', blue:'#1f5fd6', ink:'#18233a', muted:'#61708a',
           white:'#ffffff', pale:'#f7f9fd', gold:'#e6b85c', green:'#137a4a', red:'#c0392b'};
  var BANNED = ['防脱','生发','祛痘','美白','治疗','根治','药效','特效'];

  function isBanned(t){ return BANNED.some(function(w){ return String(t).indexOf(w)>=0; }); }

  // 品牌词过滤：把brand、title、why里出现的品牌名替换成通用词，杜绝品牌露出
  function stripBrand(text, brand){
    var s = String(text==null?'':text);
    if(brand){
      var b = String(brand).trim();
      if(b){
        // 大小写不敏感替换品牌词 → 「本品」
        try{ s = s.replace(new RegExp(b.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi'),'本品'); }
        catch(e){ s = s.split(b).join('本品'); }
      }
    }
    return s;
  }

  // 圆角矩形
  function rr(ctx,x,y,w,h,r){
    r = Math.min(r, w/2, h/2);
    ctx.beginPath();
    ctx.moveTo(x+r,y); ctx.lineTo(x+w-r,y); ctx.quadraticCurveTo(x+w,y,x+w,y+r);
    ctx.lineTo(x+w,y+h-r); ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);
    ctx.lineTo(x+r,y+h); ctx.quadraticCurveTo(x,y+h,x,y+h-r);
    ctx.lineTo(x,y+r); ctx.quadraticCurveTo(x,y,x+r,y); ctx.closePath();
  }

  function text(ctx, str, x, y, maxW, size, color, weight){
    ctx.fillStyle = color||C.ink;
    ctx.font = (weight||'')+' '+size+'px '+FONT;
    var s=String(str==null?'':str);
    // 按宽度截断，避免溢出和乱码
    while(ctx.measureText(s).width>maxW && s.length>1){ s=s.slice(0,-1); }
    if(s!==String(str)) s=s.slice(0,-1)+'…';
    ctx.fillText(s,x,y);
  }

  function wrapText(ctx, str, x, y, maxW, size, lineH, color, maxLines){
    ctx.fillStyle=color||C.ink; ctx.font=size+'px '+FONT;
    var chars=String(str==null?'':str).split('');
    var line='', lines=[];
    for(var i=0;i<chars.length;i++){
      var t=line+chars[i];
      if(ctx.measureText(t).width>maxW && line){ lines.push(line); line=chars[i]; }
      else line=t;
    }
    if(line) lines.push(line);
    if(maxLines && lines.length>maxLines){ lines=lines.slice(0,maxLines); lines[maxLines-1]=lines[maxLines-1].slice(0,-1)+'…'; }
    lines.forEach(function(l,i){ ctx.fillText(l,x,y+i*lineH); });
    return lines.length;
  }

  // 画商品图（底图已由 AI 擦除品牌字）+ 按原样式写回 LOGO
  var FONT_FAMILY = {sans:'"Microsoft YaHei","PingFang SC",sans-serif',
                     serif:'Georgia,"Times New Roman",serif',
                     script:'Georgia,"Brush Script MT",serif'};
  function drawProduct(ctx, img, asin, x, y, w, h){
    // 等比居中绘制
    var iw=img.naturalWidth||img.width, ih=img.naturalHeight||img.height;
    var scale=Math.min(w/iw,h/ih), dw=iw*scale, dh=ih*scale;
    var dx=x+(w-dw)/2, dy=y+(h-dh)/2;
    ctx.drawImage(img,dx,dy,dw,dh);
    // 成品图（AI 已替换好 LOGO）无需再写回；仅回退 CDN 原图时才按坐标写 LOGO
    if(img && img.__promoFinal) return;
    var map=(window.PROMO_LOGO_MAP&&window.PROMO_LOGO_MAP.items[asin]);
    var style=(window.PROMO_LOGO_STYLE&&window.PROMO_LOGO_STYLE[asin]);
    if(!map||!map.regions) return;
    ctx.save();
    map.regions.forEach(function(rg,i){
      var rx=dx+rg[0]/100*dw, ry=dy+rg[1]/100*dh;
      var rw=rg[2]/100*dw, rh=rg[3]/100*dh;
      // 颜色：用采样到的原品牌字笔画色
      var col=(style&&style.colors&&style.colors[i])||[255,255,255];
      var color='rgb('+col[0]+','+col[1]+','+col[2]+')';
      // 字体：按原品牌字风格选最接近的系统字体
      var fam=FONT_FAMILY[(style&&style.font)||'sans'];
      var weight=(style&&style.weight==='bold'?'bold ':'');
      var size=Math.max(12,Math.min(rh*0.86,Math.max(14,rw/5.4)));
      ctx.font=weight+size+'px '+fam;
      // 按实际文字宽度自适应缩小，确保不超出擦除框
      var tw=ctx.measureText('LOGO').width;
      if(tw>rw*0.92){ size=Math.max(10,size*(rw*0.92)/tw); ctx.font=weight+size+'px '+fam; }
      ctx.fillStyle=color;
      ctx.textAlign='center'; ctx.textBaseline='middle';
      // 直接用采样色书写，不加描边（描边会在浅底上形成难看的白圈/黑圈）
      ctx.fillText('LOGO', rx+rw/2, ry+rh/2);
    });
    ctx.restore();
    ctx.textAlign='left'; ctx.textBaseline='alphabetic';
  }

  function bg(ctx,W,H,top,bottom){
    var g=ctx.createLinearGradient(0,0,0,H);
    g.addColorStop(0,top||C.navy); g.addColorStop(1,bottom||'#1b3a6b');
    ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
  }

  // 角标（合规免责）
  function disclaimer(ctx,W,H){
    ctx.fillStyle='rgba(255,255,255,.72)'; ctx.font='15px '+FONT;
    ctx.fillText('数据整理 2026-12-04 · 销量/搜索量为估算 · 选品推荐非事实承诺',36,H-28);
  }

  // 加载图片：优先用固化在页面里的 AI 成品图（品牌字已替换为 LOGO），
  // 其次用旧的 AI 擦除底图（无品牌字，需写回 LOGO），最后回退 CDN 原图
  function loadImg(item){
    return new Promise(function(res,rej){
      var finalB64=window.PROMO_FINAL_IMGS&&window.PROMO_FINAL_IMGS[item.asin];
      var erasedB64=window.PROMO_ERASED_IMGS&&window.PROMO_ERASED_IMGS[item.asin];
      if(!finalB64 && !erasedB64){ return rej(new Error('该款暂无可生成的 Logo 图')); }
      var im=new Image();
      im.onload=function(){ im.__promoFinal=!!finalB64; res(im); };
      im.onerror=function(){
        // 成品图加载失败时降级到擦除底图，再失败回退 CDN
        var im2=new Image();
        im2.onload=function(){ im2.__promoFinal=false; res(im2); };
        im2.onerror=function(){
          var im3=new Image(); im3.crossOrigin='anonymous';
          im3.onload=function(){ im3.__promoFinal=false; res(im3); };
          im3.onerror=function(){rej(new Error('商品图加载失败'));};
          var u=item.img||'';
          im3.src=u.indexOf('._SS200_.')>=0?u.replace('._SS200_.','._SL500_.'):u;
        };
        im2.src=erasedB64?('data:image/png;base64,'+erasedB64):'data:,';
      };
      im.src=finalB64?('data:image/png;base64,'+finalB64)
                     :(erasedB64?('data:image/png;base64,'+erasedB64):'data:,');
    });
  }

  // 生成单页 Canvas
  function drawPage(item,mode,idx,total,img,water){
    var W = (mode==='9')?1080:1080;
    var H = (mode==='9')?1080:1440;
    var cv=document.createElement('canvas'); cv.width=W; cv.height=H;
    var ctx=cv.getContext('2d');
    ctx.textBaseline='top';

    var brand=item.brand||'', cat=item.catLabel||'';
    var sales=item.sales, grow=item.grow, stars=item.stars, reviews=item.reviews;
    var why=stripBrand(item.why||'',brand);
    if(isBanned(why)) why='（含受限词，文案已跳过）';
    var themes=Object.keys((item.pain&&item.pain.catThemeCounts)||{}).filter(function(k){return k!=='其他';});
    themes.sort(function(a,b){return item.pain.catThemeCounts[b]-item.pain.catThemeCounts[a];});
    var words=(item.words||[]).slice(0,3);

    // 页码模式内容分配
    if(mode==='1'){
      // 单图：封面构图
      bg(ctx,W,H);
      ctx.fillStyle=C.gold; ctx.font='bold 30px '+FONT; ctx.fillText('选品推荐 · '+cat,48,60);
      text(ctx,cat+' 爆款潜力品',48,110,W-96,66,C.white,'bold');
      ctx.fillStyle='rgba(255,255,255,.14)'; rr(ctx,48,210,W-96,700,28); ctx.fill();
      drawProduct(ctx,img,item.asin,120,240,W-240,640);
      var y=950;
      ctx.fillStyle=C.gold; ctx.font='bold 34px '+FONT; ctx.fillText('核心数据',48,y); y+=56;
      ctx.fillStyle=C.white; ctx.font='28px '+FONT;
      ctx.fillText('月销 '+(sales!=null?Number(sales).toLocaleString('en-US'):'—')+' · 评分 '+stars+' · 评论 '+Number(reviews||0).toLocaleString('en-US'),48,y); y+=50;
      ctx.fillText('趋势 '+(item.trend||'—')+' · 增长 '+((grow!=null)?(grow*100).toFixed(0)+'%':'—'),48,y); y+=70;
      wrapText(ctx,why,48,y,W-96,26,38,'rgba(255,255,255,.86)',3);
      ctx.fillStyle='rgba(255,255,255,.55)'; ctx.font='22px '+FONT;
      ctx.fillText(water||'',48,H-72);
      disclaimer(ctx,W,H);
    }else if(mode==='3'){
      var titles=['封面','核心数据','卖点与建议'];
      bg(ctx,W,H);
      ctx.fillStyle=C.gold; ctx.font='bold 28px '+FONT; ctx.fillText(titles[idx]+' · '+(idx+1)+'/3',48,54);
      text(ctx,cat+' 选品分析',48,100,W-96,58,C.white,'bold');
      if(idx===0){
        ctx.fillStyle='rgba(255,255,255,.14)'; rr(ctx,48,190,W-96,880,28); ctx.fill();
        drawProduct(ctx,img,item.asin,110,215,W-220,830);
        ctx.fillStyle=C.white; ctx.font='30px '+FONT; ctx.fillText('朋友圈选品推荐 · 数据驱动',48,H-140);
      }else if(idx===1){
        var stats=[['月销量',sales!=null?Number(sales).toLocaleString('en-US'):'—'],['评分',stars||'—'],['评论数',Number(reviews||0).toLocaleString('en-US')],['增长',grow!=null?(grow*100).toFixed(0)+'%':'—'],['趋势',item.trend||'—'],['类目BSR',item.bsrSmall||'—']];
        stats.forEach(function(s,i){
          var col=i%2, row=Math.floor(i/2), x=48+col*510, y=220+row*220;
          ctx.fillStyle='rgba(255,255,255,.10)'; rr(ctx,x,y,480,190,20); ctx.fill();
          ctx.fillStyle=C.gold; ctx.font='24px '+FONT; ctx.fillText(s[0],x+24,y+24);
          ctx.fillStyle=C.white; ctx.font='bold 52px '+FONT; ctx.fillText(String(s[1]),x+24,y+66);
        });
      }else{
        ctx.fillStyle=C.gold; ctx.font='bold 30px '+FONT; ctx.fillText('推荐理由',48,200);
        wrapText(ctx,why,48,250,W-96,30,44,C.white,6);
        var py=520;
        ctx.fillStyle=C.gold; ctx.font='bold 30px '+FONT; ctx.fillText('使用场景提示',48,py); py+=56;
        var pm=PAIN_MAP||{};
        themes.slice(0,3).forEach(function(t,i){
          ctx.fillStyle=C.white; ctx.font='bold 26px '+FONT; ctx.fillText('· '+t,48,py+i*90);
          ctx.fillStyle='rgba(255,255,255,.7)'; ctx.font='22px '+FONT;
          wrapText(ctx,pm[t]||'需人工核对',72,py+i*90+32,W-140,20,28,'rgba(255,255,255,.7)',2);
        });
      }
      ctx.fillStyle='rgba(255,255,255,.55)'; ctx.font='22px '+FONT; ctx.fillText(water||'',48,H-72);
      disclaimer(ctx,W,H);
    }else{
      // 九图：9 张方图
      var nine=[
        function(){ // 1 封面
          ctx.fillStyle='rgba(255,255,255,.14)'; rr(ctx,48,150,W-96,560,28); ctx.fill();
          drawProduct(ctx,img,item.asin,110,175,W-220,510);
          ctx.fillStyle=C.white; ctx.font='bold 40px '+FONT; ctx.fillText(cat+' 选品推荐',48,760);
          ctx.fillStyle='rgba(255,255,255,.7)'; ctx.font='24px '+FONT; ctx.fillText('数据驱动 · 理性选品',48,820);
        },
        function(){ // 2 商品图特写
          ctx.fillStyle='rgba(255,255,255,.14)'; rr(ctx,48,150,W-96,700,28); ctx.fill();
          drawProduct(ctx,img,item.asin,100,180,W-200,640);
          ctx.fillStyle=C.white; ctx.font='26px '+FONT; ctx.fillText('实拍图 · 品牌名已替换',48,900);
        },
        function(){ // 3 月销
          bigNum('月销量',sales!=null?Number(sales).toLocaleString('en-US'):'—','件/月');
        },
        function(){ // 4 评分评论
          bigNum('用户评分',stars||'—','分');
          ctx.fillStyle=C.white; ctx.font='26px '+FONT; ctx.fillText('评论数 '+(Number(reviews||0).toLocaleString('en-US')),48,760);
        },
        function(){ // 5 增长趋势
          bigNum('近3月增长',grow!=null?(grow*100).toFixed(0)+'%':'—',item.trend||'');
        },
        function(){ // 6 痛点1
          painCard(themes[0],0);
        },
        function(){ // 7 痛点2
          painCard(themes[1],1);
        },
        function(){ // 8 关键词
          ctx.fillStyle=C.gold; ctx.font='bold 34px '+FONT; ctx.fillText('核心关键词 Top3',48,180);
          words.forEach(function(w,i){
            ctx.fillStyle='rgba(255,255,255,.10)'; rr(ctx,48,250+i*160,W-96,130,18); ctx.fill();
            ctx.fillStyle=C.white; ctx.font='bold 30px '+FONT; ctx.fillText((i+1)+'. '+(w.kw||''),72,275+i*160);
            ctx.fillStyle='rgba(255,255,255,.6)'; ctx.font='22px '+FONT;
            ctx.fillText('月搜索 '+(w.search!=null?Number(w.search).toLocaleString('en-US'):'—'),72,315+i*160);
          });
        },
        function(){ // 9 结尾
          ctx.fillStyle=C.gold; ctx.font='bold 36px '+FONT; ctx.fillText('为什么推荐这款',48,180);
          wrapText(ctx,why,48,240,W-96,28,40,C.white,7);
          ctx.fillStyle='rgba(255,255,255,.6)'; ctx.font='22px '+FONT;
          ctx.fillText((water||'')+'　ASIN '+item.asin,48,H-90);
        }
      ];
      bg(ctx,W,H);
      ctx.fillStyle=C.gold; ctx.font='bold 24px '+FONT; ctx.fillText((idx+1)+'/9 · '+cat,48,48);
      text(ctx,cat+' 选品分析',48,86,W-96,44,C.white,'bold');
      nine[idx]();
      function bigNum(label,val,sub){
        ctx.fillStyle=C.gold; ctx.font='28px '+FONT; ctx.fillText(label,48,200);
        ctx.fillStyle=C.white; ctx.font='bold 120px '+FONT; ctx.fillText(String(val),48,280);
        ctx.fillStyle='rgba(255,255,255,.7)'; ctx.font='30px '+FONT; ctx.fillText(sub||'',48,430);
      }
      function painCard(th,i){
        ctx.fillStyle=C.gold; ctx.font='28px '+FONT; ctx.fillText('差评痛点 '+(i+1),48,200);
        ctx.fillStyle=C.white; ctx.font='bold 44px '+FONT; ctx.fillText(th||'本款暂无差评样本',48,250);
        var pm=PAIN_MAP||{};
        wrapText(ctx,th?(pm[th]||'需人工核对'):'该品差评样本不足，不给自动建议',48,360,W-96,28,42,C.white,6);
      }
      ctx.fillStyle='rgba(255,255,255,.55)'; ctx.font='20px '+FONT; ctx.fillText(water||'',48,H-70);
      disclaimer(ctx,W,H);
    }
    return cv;
  }

  // 生成并打包
  async function generate(item,modes,water){
    var mode = modes.length===1?modes[0]:'mixed';
    var count = modes[0]==='1'?1:modes[0]==='3'?3:9;
    if(mode==='mixed') count=1+3+9; // 理论上不会，UI 单选
    var img=await loadImg(item);
    var zip=new JSZip();
    var pages=[];
    for(var i=0;i<count;i++){
      var m=modes[0];
      var cv=drawPage(item,m,i,count,img,water);
      var data=cv.toDataURL('image/png').split(',')[1];
      zip.file('种草图文_'+item.asin+'_'+(i+1)+'.png',data,{base64:true});
      pages.push(cv.toDataURL('image/png'));
    }
    var blob=await zip.generateAsync({type:'blob'});
    return {blob:blob, pages:pages, name:'种草图文-'+item.asin+'-'+(modes[0]==='1'?'单图':modes[0]==='3'?'三图':'九图')+'.zip'};
  }

  function download(res){
    var a=document.createElement('a');
    a.href=URL.createObjectURL(res.blob); a.download=res.name;
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(function(){URL.revokeObjectURL(a.href);},2000);
  }

  return {generate:generate, download:download, stripBrand:stripBrand, drawPage:drawPage, loadImg:loadImg, isBanned:isBanned};
})();
