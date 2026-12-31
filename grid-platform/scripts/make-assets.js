/* Simgeler, özellik grafiği ve mağaza ekran görüntülerini üretir.  Kullanım: node scripts/make-assets.js */
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
const root=path.resolve(__dirname,'..'); const url='file://'+path.join(root,'index.html');
const ICON_JS=`
function drawIcon(S,pad,bg,fgOnly){
  const c=document.createElement('canvas'); c.width=c.height=S; const x=c.getContext('2d');
  if(!fgOnly){ const g=x.createLinearGradient(0,0,0,S); g.addColorStop(0,'#14306b'); g.addColorStop(1,'#050a14'); x.fillStyle=g; x.fillRect(0,0,S,S);
    x.strokeStyle='rgba(120,170,255,.12)'; x.lineWidth=S/256; for(let i=1;i<16;i++){ x.beginPath(); x.moveTo(i*S/16,0); x.lineTo(i*S/16,S); x.stroke(); x.beginPath(); x.moveTo(0,i*S/16); x.lineTo(S,i*S/16); x.stroke(); } }
  if(bg==='plain') return c;
  const A=S*(1-2*pad), X0=S*pad, cols=6, rows=3, cell=A/cols*0.92, gap=A/cols*0.08, left=X0+(A-cols*cell-(cols-1)*gap)/2, top=X0+A*0.08;
  const hues=[[350,60],[20,60],[45,60],[150,55],[200,60],[270,60]];
  for(let r=0;r<rows;r++) for(let k=0;k<cols;k++){ const h=hues[(k+r)%6][0]; const bx=left+k*(cell+gap), by=top+r*(cell+gap);
    x.shadowColor='hsl('+h+',100%,60%)'; x.shadowBlur=S*0.025; const gr=x.createLinearGradient(0,by,0,by+cell); gr.addColorStop(0,'hsl('+h+',95%,68%)'); gr.addColorStop(1,'hsl('+h+',90%,42%)'); x.fillStyle=gr; x.fillRect(bx,by,cell,cell); x.shadowBlur=0; x.fillStyle='rgba(255,255,255,.35)'; x.fillRect(bx,by,cell,cell*0.18); }
  // top
  const bx=S*0.5, by=X0+A*0.62, br=A*0.075; x.shadowColor='#ffd54f'; x.shadowBlur=S*0.06; const bg2=x.createRadialGradient(bx-br*.3,by-br*.3,br*.1,bx,by,br); bg2.addColorStop(0,'#fff'); bg2.addColorStop(.6,'#ffd54f'); bg2.addColorStop(1,'#ff9a3c'); x.fillStyle=bg2; x.beginPath(); x.arc(bx,by,br,0,7); x.fill();
  x.strokeStyle='rgba(255,213,79,.35)'; x.lineWidth=br*.5; x.lineCap='round'; x.beginPath(); x.moveTo(bx-A*.12,by+A*.12); x.lineTo(bx-br*.4,by+br*.4); x.stroke();
  // boru
  const pw=A*0.46, ph=A*0.1, px=(S-pw)/2, py=X0+A*0.86; x.shadowColor='#4aa3ff'; x.shadowBlur=S*0.05; const pg=x.createLinearGradient(0,py,0,py+ph); pg.addColorStop(0,'#e3ecff'); pg.addColorStop(.5,'#8aa0c8'); pg.addColorStop(1,'#46577a'); x.fillStyle=pg; x.beginPath(); x.roundRect(px,py,pw,ph,ph/2); x.fill(); x.shadowBlur=0; x.fillStyle='#ff9a3c'; for(let i=0;i<3;i++){ x.fillRect(px+pw*.18+i*ph*.5,py+ph*.42,ph*.25,ph*.16); x.fillRect(px+pw*.64+i*ph*.5,py+ph*.42,ph*.25,ph*.16); }
  return c; }`;
(async()=>{
  const b=await chromium.launch(); const pg=await b.newPage(); await pg.goto('about:blank'); await pg.addScriptTag({content:ICON_JS});
  const save=async(file,S,pad,bg,fg,w,h)=>{ const d=await pg.evaluate(([S,pad,bg,fg,w,h])=>{ const c=drawIcon(S,pad,bg,fg); if(w&&h){ const o=document.createElement('canvas'); o.width=w;o.height=h; const x=o.getContext('2d'); const g=x.createLinearGradient(0,0,w,h); g.addColorStop(0,'#14306b'); g.addColorStop(1,'#050a14'); x.fillStyle=g; x.fillRect(0,0,w,h); x.drawImage(c,w*0.04,(h-S*0.9)/2,S*0.9,S*0.9); x.fillStyle='#fff'; x.font='800 '+Math.round(h*0.16)+'px system-ui,sans-serif'; x.textAlign='left'; x.textBaseline='middle'; x.shadowColor='#4aa3ff'; x.shadowBlur=24; x.fillText('Pipe & Ball',w*0.04+S*0.95,h*0.42); x.shadowBlur=0; x.fillStyle='#ffb55c'; x.font='600 '+Math.round(h*0.075)+'px system-ui,sans-serif'; x.fillText('100 levels · neon brick breaker',w*0.04+S*0.95,h*0.62); return o.toDataURL('image/png'); } return c.toDataURL('image/png'); },[S,pad,bg,fg,w,h]); fs.writeFileSync(path.join(root,file),Buffer.from(d.split(',')[1],'base64')); console.log('✓',file); };
  fs.mkdirSync(path.join(root,'icons'),{recursive:true}); fs.mkdirSync(path.join(root,'resources'),{recursive:true}); fs.mkdirSync(path.join(root,'store/screenshots'),{recursive:true});
  for(const S of [48,72,96,144,180,192,256,512]) await save('icons/icon-'+S+'.png',S,0.07);
  await save('icons/maskable-512.png',512,0.17);
  await save('resources/icon-only.png',1024,0.07);          // iOS 1024 (alfa yok, tam kenar) / Play 512 kaynağı
  await save('resources/icon-foreground.png',1024,0.2,'x',true); // adaptive ön plan (güvenli alan)
  await save('resources/icon-background.png',1024,0,'plain');    // adaptive arka plan
  await save('store/feature-graphic-1024x500.png',420,0.06,undefined,false,1024,500);
  await b.close();
  // ---- ekran görüntüleri
  const sizes=[['android-phone',360,640,3],['android-7in-tablet',600,960,2],['android-10in-tablet',800,1280,2],['iphone-6.7',430,932,3],['iphone-6.5',414,896,3],['ipad-12.9',1024,1366,2]];
  const br=await chromium.launch();
  for(const [name,w,h,dsf] of sizes){
    const ctx=await br.newContext({viewport:{width:w,height:h},deviceScaleFactor:dsf,hasTouch:true,isMobile:true}); const p=await ctx.newPage(); await p.goto(url); await p.waitForTimeout(400);
    const shot=async(n)=>{ await p.waitForTimeout(250); await p.screenshot({path:path.join(root,'store/screenshots',name+'-'+n+'.png')}); };
    const play=async(i,secs)=>p.evaluate(([i,secs])=>{ loadLevel(i); launch(); for(let k=0;k<secs*120;k++){ if(state!=='play') break; if(orbs.some(o=>o.on)) launch(); freezeUntil=0; const tg=orbs.filter(o=>!o.on).sort((a,b)=>b.y-a.y)[0]; if(tg) dragTarget=tg.x-PIPE.w/2; step(1/120);} },[i,secs]);
    await play(0,5); await shot('1-play');
    await play(7,3); await shot('2-shapes');
    await play(41,4); await shot('3-lava');
    await p.evaluate(()=>{ loadLevel(9); }); await shot('4-boss');
    await p.evaluate(()=>{ try{ localStorage.setItem('bz_st',JSON.stringify({0:3,1:3,2:2,3:3,4:1,5:3,6:2,7:3,8:3})); }catch(e){} stars={0:3,1:3,2:2,3:3,4:1,5:3,6:2,7:3,8:3}; buildLevels(); lvEl.style.display='flex'; }); await shot('5-levels');
    await ctx.close();
  }
  await br.close(); console.log('bitti');
})();
