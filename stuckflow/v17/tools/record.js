// v17: sabah rutini. Kendi "My morning" rutinin: hatırlatma saatini 07:30 yap, kaydet; 07:30'da hatırlatma gelir; üç adımı işaretle.
const {chromium}=require('playwright');const fs=require('fs');
const R=process.argv[2],O='/home/user/Vocabigo/stuckflow/v17/rec/';
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:780,height:1688},deviceScaleFactor:1});const p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',e.message));
await p.addInitScript(()=>{const RD=Date,rn=RD.now.bind(RD);window.__off=0;class FD extends RD{constructor(...a){if(a.length===0)super(rn()+window.__off);else super(...a)}static now(){return rn()+window.__off}};window.Date=FD});
await p.goto('file://'+R+'/app/index.html');await p.waitForTimeout(600);
await p.evaluate(()=>{const st=fresh('en');st.onb=true;st.pal='gece';st.rem=true;st.rlk=true;st.routines=st.routines.filter(r=>r.kind!=='quick'&&!/Morning/.test(r.name));st.routines.forEach(r=>r.lock=true);st.routines.unshift({id:'my1',kind:'daily',name:'My morning',time:'08:00',last:st.routines[0].last,lock:false,steps:['Drink a glass of water','Open the curtains',"Pick today's one important task"].map(t=>({t,done:false}))});localStorage.setItem('dehb-asistani-v1',JSON.stringify(st))});
await p.reload();await p.addStyleTag({content:'#splash{display:none!important} html{zoom:2} [data-a=rnew],#view .note{display:none!important} #rF > h3,#rF > .row{display:none!important} #view h2:last-of-type{visibility:hidden!important}'});await p.waitForTimeout(1200);
await p.click('nav [data-a=tab]:nth-child(3)');await p.waitForTimeout(900);
const cdp=await c.newCDPSession(p);const fr=[];let t0=null;const W0=Date.now();const mark={};
cdp.on('Page.screencastFrame',async e=>{const ts=e.metadata.timestamp;if(t0===null)t0=ts;const n=fr.length;fs.writeFileSync(O+'x'+String(n).padStart(4,'0')+'.jpg',Buffer.from(e.data,'base64'));fr.push(ts-t0);cdp.send('Page.screencastFrameAck',{sessionId:e.sessionId}).catch(()=>{})});
const M=k=>{mark[k]=(Date.now()-W0)/1000};const bb=async l=>JSON.stringify(await l.boundingBox());
await cdp.send('Page.startScreencast',{format:'jpeg',quality:92,maxWidth:780,maxHeight:1688,everyNthFrame:1});
await p.waitForTimeout(1200);
const card=()=>p.locator('section.rcard',{hasText:'My morning'}).first();
console.log('edit',await bb(card().locator('[data-a=redit]')));M('edit');await card().locator('[data-a=redit]').click();await p.waitForTimeout(1400);
console.log('time',await bb(p.locator('#rTime')));M('time');await p.locator('#rTime').evaluate(e=>{e.value='07:30';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))});await p.waitForTimeout(1300);
const sv=p.locator('#rF button[type=submit]');console.log('save',await bb(sv));M('save');await sv.click();await p.waitForTimeout(1200);
await p.evaluate(()=>{const n=new Date();const t=new Date(n.getFullYear(),n.getMonth(),n.getDate(),7,29,59,300);window.__off+=t.getTime()-n.getTime()});M('jump');
for(let i=0;i<40;i++){const v=await p.evaluate(()=>{const t=document.querySelector('#toast,.toast');return t&&t.textContent&&/Routine time/.test(t.textContent)&&getComputedStyle(t).opacity>0.1});if(v){M('toast');break}await p.waitForTimeout(100)}
await p.waitForTimeout(1800);
for(let i=0;i<3;i++){const s=card().locator(`[data-a=rstep][data-i="${i}"]`);console.log('step'+i,await bb(s));M('step'+i);await s.click();await p.waitForTimeout(750)}
await p.waitForTimeout(3500);M('end');
await cdp.send('Page.stopScreencast');await p.waitForTimeout(300);
fs.writeFileSync(O+'frames.json',JSON.stringify({fr,mark}));console.log(fr.length,'frames',JSON.stringify(mark));
await b.close()})();
