const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async()=>{
  const browser = await chromium.launch({channel:'chrome', headless:true});
  const page = await browser.newPage();
  const errors=[]; page.on('pageerror',e=>errors.push('PAGEERROR '+e.message));
  const fileUrl = 'file:///' + path.resolve('recommend-1.9.html').replace(/\\/g,'/');
  await page.goto(fileUrl, {waitUntil:'load', timeout:60000});
  const asins=['B0H2FR3KH1','B0BG1T2DTZ','B0HJ6MPTF4','B08KT2Z93D','B07XXPHQZK','B0C1TZ73G3','B08CMS8P67'];
  console.log('=== 1) PROMO/成品图数据就绪 ===');
  const ready = await page.evaluate(()=>({
    promo:typeof PROMO,
    finalCount:Object.keys(window.PROMO_FINAL_IMGS||{}).length,
    gen:(typeof PROMO!=='undefined')&&typeof PROMO.loadImg==='function'
  }));
  console.log(JSON.stringify(ready));
  console.log('=== 2) 7款 loadImg 均加载成品图(__promoFinal=true) ===');
  let allFinal=true;
  for(const a of asins){
    const r = await page.evaluate(async(asin)=>{
      try{ const im=await PROMO.loadImg({asin:asin, img:''}); return {final:!!im.__promoFinal, w:im.naturalWidth, h:im.naturalHeight}; }
      catch(e){ return {err:e.message}; }
    }, a);
    console.log(a, JSON.stringify(r));
    if(!r.final) allFinal=false;
  }
  console.log('allFinal=',allFinal);
  console.log('=== 3) 实际生成单图/三图/九图 ===');
  const item={asin:'B08KT2Z93D',brand:'eos',catLabel:'身体乳',sales:12345,grow:0.12,stars:'4.6',reviews:3200,trend:'上升',why:'保湿效果好，肤感清爽不油腻',pain:{catThemeCounts:{}},words:[],img:''};
  for(const mode of ['1','3','9']){
    const r=await page.evaluate(async(arg)=>{
      try{
        const res=await PROMO.generate(arg.item,[arg.mode],'测试水印');
        return {ok:true, pages:res.pages.length, first:res.pages[0], name:res.name};
      }catch(e){ return {ok:false,err:e.message}; }
    },{item,mode});
    console.log('mode',mode,JSON.stringify({ok:r.ok,pages:r.pages,firstLen:(r.first||'').length,name:r.name,err:r.err}));
    if(r.ok && r.pages){
      fs.mkdirSync('probe/out/promo_final_verify',{recursive:true});
      const dataUrl = r.first.indexOf(',')>=0 ? r.first : ('data:image/png;base64,'+r.first);
      const buf=Buffer.from(dataUrl.split(',')[1],'base64');
      fs.writeFileSync('probe/out/promo_final_verify/mode'+mode+'_page1.png',buf);
    }
  }
  console.log('=== 4) pageerror ===');
  console.log(errors.length?errors.join('\n'):'NONE');
  await browser.close();
})().catch(e=>{console.error('FATAL',e);process.exit(1);});
