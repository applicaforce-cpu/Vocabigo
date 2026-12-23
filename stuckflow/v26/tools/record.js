// v26: Kriz anı. Today > Quick Reset > "I'm overwhelmed and can't do anything" > "Everything piled up at once" > "Calming down a bit" > Neuro-Resonance > Start now
const REL={over:1.50,pile:2.36,calm:3.60,start:6.30,go:7.45,hold:8.25};
const {chromium}=require('playwright');const fs=require('fs');
const R=process.argv[2],O='/home/user/Vocabigo/stuckflow/v26/rec/';
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:780,height:1688},deviceScaleFactor:1});const p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+R+'/app/index.html');await p.waitForTimeout(600);
await p.evaluate(()=>{const st=fresh('en');st.onb=true;st.pal='gece';localStorage.setItem('dehb-asistani-v1',JSON.stringify(st))});
await p.reload();
await p.addStyleTag({content:'#splash{display:none!important} html{zoom:2} #view .rv{opacity:1!important;transform:none!important;transition:none!important} #sheet p.note,#sheet .kzlink,#kzPill,#view > p.note,#view p.note.sci,.gneuro,.gpill{display:none!important}'});
await p.waitForTimeout(1200);
const cdp=await c.newCDPSession(p);const fr=[];let t0=null;const W0=Date.now();const mark={};
cdp.on('Page.screencastFrame',async e=>{const ts=e.metadata.timestamp;if(t0===null)t0=ts;const n=fr.length;fs.writeFileSync(O+'x'+String(n).padStart(4,'0')+'.jpg',Buffer.from(e.data,'base64'));fr.push(ts-t0);cdp.send('Page.screencastFrameAck',{sessionId:e.sessionId}).catch(()=>{})});
const M=k=>{mark[k]=(Date.now()-W0)/1000};const bb=async l=>{const r=await l.boundingBox();return r&&[Math.round(r.x+r.width/2),Math.round(r.y+r.height/2)]};
await cdp.send('Page.startScreencast',{format:'jpeg',quality:92,maxWidth:780,maxHeight:1688,everyNthFrame:1});
await p.waitForTimeout(1300);
const qr=p.locator('[data-a=kz_open]').first();console.log('qr',await bb(qr));M('qr');const T0=Date.now();const at=async k=>{const w=T0+REL[k]*1000-Date.now();if(w>0)await p.waitForTimeout(w)};
await qr.click();
const opt=t=>p.locator('#sheet').getByText(t,{exact:false}).first();
for(const [k,t] of [['over','overwhelmed and can'],['pile','piled up at once'],['calm','Calming down a bit'],['start','Start now']]){await p.waitForTimeout(150);const l=opt(t);console.log(k,await bb(l));await at(k);M(k);await l.click();}
const go=p.getByRole('button',{name:'Start',exact:true}).last();await p.waitForTimeout(400);console.log('go',await bb(go));await at('go');M('go');await go.click();
await p.mouse.move(390,525);await at('hold');M('hold');await p.mouse.down();await p.waitForTimeout(3600);await p.screenshot({path:'r38_go.png'});M('end');await p.mouse.up();
console.log(await p.evaluate(()=>(document.querySelector('#sheet')||document.body).innerText.replace(/\n+/g,' / ').slice(0,300)));
await cdp.send('Page.stopScreencast');await p.waitForTimeout(300);
fs.writeFileSync(O+'frames.json',JSON.stringify({fr,mark}));console.log(fr.length,'frames',JSON.stringify(mark));
await b.close()})();
